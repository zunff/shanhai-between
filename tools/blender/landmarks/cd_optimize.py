# -*- coding: utf-8 -*-
"""GLB optimizer for Chengdu landmarks: re-encode/downsize embedded textures to JPEG <= MAX px, dedupe identical images.
Usage: python tools/blender/landmarks/cd_optimize.py <raw.glb> <out.glb> [max_px=1024] [quality=82]
Also writes <out>.stats.json with bbox / tris / bytes.
"""
import sys, os, io, json, struct, hashlib
from PIL import Image

def read_glb(path):
    b = open(path, 'rb').read()
    magic, ver, ln = struct.unpack('<4sII', b[:12])
    assert magic == b'glTF' and ver == 2, 'not GLB v2'
    off = 12; j = None; binc = b''
    while off < ln:
        cl, ct = struct.unpack('<I4s', b[off:off + 8])
        data = b[off + 8:off + 8 + cl]
        if ct == b'JSON': j = json.loads(data)
        elif ct == b'BIN\x00': binc = data
        off += 8 + cl
    return j, binc

def write_glb(path, j, binc):
    jb = json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode('utf-8')
    jb += b' ' * ((4 - len(jb) % 4) % 4)
    binc += b'\x00' * ((4 - len(binc) % 4) % 4)
    total = 12 + 8 + len(jb) + 8 + len(binc)
    with open(path, 'wb') as f:
        f.write(struct.pack('<4sII', b'glTF', 2, total))
        f.write(struct.pack('<I4s', len(jb), b'JSON')); f.write(jb)
        f.write(struct.pack('<I4s', len(binc), b'BIN\x00')); f.write(binc)

def main():
    src, dst = sys.argv[1], sys.argv[2]
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    size = int(sys.argv[3]) if len(sys.argv) > 3 else 1024
    quality = int(sys.argv[4]) if len(sys.argv) > 4 else 82
    j, binc = read_glb(src)
    imgs = j.get('images', [])
    bvs = j.get('bufferViews', [])
    img_bv = {im['bufferView'] for im in imgs if 'bufferView' in im}
    new_bin = bytearray()
    new_off = {}
    for i, bv in enumerate(bvs):
        if i in img_bv: continue
        o = bv.get('byteOffset', 0); n = bv['byteLength']
        new_bin += b'\x00' * ((4 - len(new_bin) % 4) % 4)
        new_off[i] = len(new_bin)
        new_bin += binc[o:o + n]
    # cache encoded bytes by (hash of source, w, h) -> (bytes, w, h)
    cache = {}
    before = after = 0
    n_orig = len(imgs)
    for im in imgs:
        bv = bvs[im['bufferView']]
        o = bv.get('byteOffset', 0); n = bv['byteLength']
        raw = binc[o:o + n]; before += n
        hsh = hashlib.md5(raw).hexdigest()
        if hsh in cache:
            nb, nw, nh = cache[hsh]
        else:
            pil = Image.open(io.BytesIO(raw))
            if pil.mode not in ('RGB', 'L'):
                # flatten alpha on dark for JPEG
                if pil.mode == 'RGBA':
                    bg = Image.new('RGB', pil.size, (16, 16, 16)); bg.paste(pil, mask=pil.split()[3]); pil = bg
                else:
                    pil = pil.convert('RGB')
            w, h = pil.size
            if max(w, h) > size:
                s = size / float(max(w, h))
                pil = pil.resize((max(1, int(w * s)), max(1, int(h * s))), Image.LANCZOS)
            buf = io.BytesIO()
            pil.save(buf, format='JPEG', quality=quality, optimize=True, subsampling=1)
            nb = buf.getvalue(); nw, nh = pil.size
            cache[hsh] = (nb, nw, nh)
        new_bin += b'\x00' * ((4 - len(new_bin) % 4) % 4)
        bv['byteOffset'] = len(new_bin); bv['byteLength'] = len(nb)
        new_bin += nb
        im['mimeType'] = 'image/jpeg'
        after += len(nb)
    # release unused bufferViews that were exclusively images (their entries now point into new_bin)
    for i, bv in enumerate(bvs):
        if i not in new_off and i not in img_bv:
            bv['byteOffset'] = 0; bv['byteLength'] = 0
        elif i in new_off:
            bv['byteOffset'] = new_off[i]
    j['buffers'] = [{'byteLength': len(new_bin)}]
    # strip EXT_texture_webp (unsupported by UE / some engines): every image is already re-encoded as JPEG above,
    # so promote the webp source to the core texture.source and drop the extension declaration entirely.
    for t in j.get('textures', []):
        e = t.get('extensions', {})
        if 'EXT_texture_webp' in e:
            src = e['EXT_texture_webp'].get('source')
            if src is not None:
                t['source'] = src
            e.pop('EXT_texture_webp', None)
            if not e:
                t.pop('extensions', None)
    for k in ('extensionsUsed', 'extensionsRequired'):
        if k in j:
            j[k] = [x for x in j[k] if x != 'EXT_texture_webp']
            if not j[k]:
                j.pop(k, None)
    write_glb(dst, j, bytes(new_bin))
    # stats
    mn = [1e9] * 3; mx = [-1e9] * 3
    for a in j.get('accessors', []):
        if a.get('type') == 'VEC3' and 'min' in a and 'max' in a and a.get('componentType') == 5126:
            # only POSITION accessors
            pass
    # compute bbox from POSITION accessors of meshes
    pos_acc = set()
    for m in j.get('meshes', []):
        for p in m.get('primitives', []):
            if 'POSITION' in p.get('attributes', {}):
                pos_acc.add(p['attributes']['POSITION'])
    tris = 0
    for m in j.get('meshes', []):
        for p in m.get('primitives', []):
            if 'indices' in p:
                tris += j['accessors'][p['indices']]['count'] // 3
            else:
                tris += j['accessors'][p['attributes']['POSITION']]['count'] // 3
    for ai in pos_acc:
        a = j['accessors'][ai]
        for i in range(3):
            mn[i] = min(mn[i], a['min'][i]); mx[i] = max(mx[i], a['max'][i])
    stats = {'bytes': os.path.getsize(dst), 'tris_unique': tris, 'nodes': len(j.get('nodes', [])), 'meshes': len(j.get('meshes', [])),
             'materials': len(j.get('materials', [])), 'images': len(imgs), 'images_before': n_orig,
             'tex_bytes_before': before, 'tex_bytes_after': after,
             'bbox_gltf_min': [round(v, 3) for v in mn], 'bbox_gltf_max': [round(v, 3) for v in mx],
             'dims_m': [round(mx[i] - mn[i], 3) for i in range(3)]}
    with open(os.path.splitext(dst)[0] + '.stats.json', 'w', encoding='utf-8') as f:
        json.dump(stats, f, ensure_ascii=False, indent=1)
    try:
        print('OPT %-22s %6.1f MB -> %5.1f MB | imgs %d->%d (dedup %d) tex %.1f->%.1f MB | tris %d | dims %s' % (
            os.path.basename(dst), stats['bytes'] / 1e6, stats['bytes'] / 1e6, n_orig, len(imgs), len(cache),
            before / 1e6, after / 1e6, tris, stats['dims_m']))
    except Exception as e:
        print('OPT done (size print skipped: %r)' % (e,))

if __name__ == '__main__':
    main()
