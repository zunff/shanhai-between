# -*- coding: utf-8 -*-
"""
glb_tex_patch.py — 纯 Python：把 GLB 内嵌贴图降到 max_side 以内（默认 1024），重建 bufferViews（保持全部引用一致）。

用法：
  python glb_tex_patch.py in.glb [out.glb] [--max 1024] [--jpg 90]
  （可用 Blender 自带 python + artifacts/m5_assets/_pylibs 的 Pillow）
"""
import os, sys, json, struct, io

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
_LIBS = os.path.join(ROOT, 'artifacts', 'm5_assets', '_pylibs')
if os.path.isdir(_LIBS) and _LIBS not in sys.path:
    sys.path.insert(0, _LIBS)

from PIL import Image


def read_glb(path):
    with open(path, 'rb') as f:
        data = f.read()
    magic, ver, length = struct.unpack_from('<III', data, 0)
    assert magic == 0x46546C67, 'not a GLB'
    off = 12
    j = None
    binc = b''
    while off < length:
        clen, ctype = struct.unpack_from('<II', data, off)
        chunk = data[off + 8: off + 8 + clen]
        if ctype == 0x4E4F534A:
            j = json.loads(chunk.decode('utf-8'))
        elif ctype == 0x004E4942:
            binc = chunk
        off += 8 + clen
    return j, binc


def write_glb(path, j, binc):
    js = json.dumps(j, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    while len(js) % 4:
        js += b' '
    if len(binc) % 4:
        binc += b'\x00' * (4 - len(binc) % 4)
    total = 12 + 8 + len(js) + 8 + len(binc)
    with open(path, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, total))
        f.write(struct.pack('<II', len(js), 0x4E4F534A))
        f.write(js)
        f.write(struct.pack('<II', len(binc), 0x004E4942))
        f.write(binc)


def _has_alpha(im):
    if im.mode in ('RGBA', 'LA'):
        a = im.getchannel('A')
        return a.getextrema()[0] < 250
    return 'transparency' in im.info


def downscale_glb_images(path, out_path=None, max_side=1024, jpg_quality=90, verbose=True):
    out_path = out_path or path
    j, binc = read_glb(path)
    views = j.get('bufferViews', [])
    images = j.get('images', [])
    img_view_to_idx = {}
    for ii, im in enumerate(images):
        if 'bufferView' in im:
            img_view_to_idx.setdefault(im['bufferView'], []).append(ii)

    report = []
    new_views = [None] * len(views)
    new_img_data = {}
    old_to_new = {}

    def align():
        while len(new_bin) % 4:
            new_bin.append(0)

    new_bin = bytearray()

    # 先按原顺序为每个旧 view 分配新 view；贴图 view 的内容在第二轮覆盖
    for vi, v in enumerate(views):
        if vi in img_view_to_idx:
            align()
            nv = {'buffer': 0, 'byteOffset': len(new_bin), 'byteLength': 0}
            new_views[vi] = nv
            # 暂存；下面按 image 重写
            old_to_new[vi] = vi
        else:
            b = binc[v.get('byteOffset', 0): v.get('byteOffset', 0) + v['byteLength']]
            align()
            nv = dict(v)
            nv['buffer'] = 0
            nv['byteOffset'] = len(new_bin)
            new_bin.extend(b)
            new_views[vi] = nv
            old_to_new[vi] = vi

    # 贴图：解码/缩放/重编码 → 写入对应 view（每个 image 一个 bufferView）
    for ii, im in enumerate(images):
        vi = im.get('bufferView')
        if vi is None:
            continue
        v = views[vi]
        raw = binc[v.get('byteOffset', 0): v.get('byteOffset', 0) + v['byteLength']]
        pim = Image.open(io.BytesIO(raw))
        w, h = pim.size
        alpha = _has_alpha(pim)
        changed = False
        if max(w, h) > max_side:
            k = max_side / float(max(w, h))
            pim = pim.resize((max(1, int(round(w * k))), max(1, int(round(h * k)))), Image.Resampling.LANCZOS)
            changed = True
        if changed or alpha:
            if alpha:
                if pim.mode != 'RGBA':
                    pim = pim.convert('RGBA')
                bio = io.BytesIO()
                pim.save(bio, format='PNG', optimize=True)
                buf = bio.getvalue()
                mime = 'image/png'
            else:
                if pim.mode != 'RGB':
                    pim = pim.convert('RGB')
                bio = io.BytesIO()
                pim.save(bio, format='JPEG', quality=jpg_quality, subsampling=1, optimize=True)
                buf = bio.getvalue()
                mime = 'image/jpeg'
        else:
            buf = raw
            mime = im.get('mimeType', 'image/png')
        align()
        nv = {'buffer': 0, 'byteOffset': len(new_bin), 'byteLength': len(buf)}
        new_bin.extend(buf)
        new_views[vi] = nv
        im['mimeType'] = mime
        im.pop('uri', None)
        report.append((ii, im.get('name', ''), w, h, len(buf)))

    # 重新映射所有 bufferView 引用（accessor + sparse + image）
    j['bufferViews'] = new_views
    for a in j.get('accessors', []):
        if 'bufferView' in a:
            a['bufferView'] = old_to_new[a['bufferView']]
        sp = a.get('sparse')
        if sp:
            if 'indices' in sp and 'bufferView' in sp['indices']:
                sp['indices']['bufferView'] = old_to_new[sp['indices']['bufferView']]
            if 'values' in sp and 'bufferView' in sp['values']:
                sp['values']['bufferView'] = old_to_new[sp['values']['bufferView']]
    for im in images:
        if 'bufferView' in im:
            im['bufferView'] = old_to_new[im['bufferView']]
    j['buffers'] = [{'byteLength': len(new_bin)}]
    write_glb(out_path, j, bytes(new_bin))
    if verbose:
        for r in report:
            print('  img[%02d] %-28s %sx%s -> %.1f KB' % (r[0], str(r[1])[:28], r[2], r[3], r[4] / 1024))
        print('  -> %s  %.2f MiB' % (out_path, os.path.getsize(out_path) / 1048576))
    return report


if __name__ == '__main__':
    args = sys.argv[1:]
    inp = args[0]
    outp = args[1] if len(args) > 1 and not args[1].startswith('--') else inp
    maxs = int(args[args.index('--max') + 1]) if '--max' in args else 1024
    q = int(args[args.index('--jpg') + 1]) if '--jpg' in args else 90
    downscale_glb_images(inp, outp, maxs, q)
