# Downsample every embedded texture in a GLB to 1024x1024 JPEG and repack (GLB structure preserved).
# Usage: python tools/blender/scanned/downsample_glb.py <in.glb> <out.glb> [size=1024] [quality=88]
# (run with the workspace Pillow-enabled python; see artifacts/scanned/build_all.ps1)
import sys, os, io, json, struct
from PIL import Image

def read_glb(path):
    b = open(path, 'rb').read()
    magic, ver, ln = struct.unpack('<4sII', b[:12])
    assert magic == b'glTF' and ver == 2, 'not a GLB v2'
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
    size = int(sys.argv[3]) if len(sys.argv) > 3 else 1024
    quality = int(sys.argv[4]) if len(sys.argv) > 4 else 88
    j, binc = read_glb(src)
    imgs = j.get('images', [])
    bvs = j.get('bufferViews', [])
    img_bv = {im['bufferView'] for im in imgs if 'bufferView' in im}
    # copy every non-image bufferView into a fresh BIN in original order
    new_bin = bytearray()
    new_off = {}
    for i, bv in enumerate(bvs):
        if i in img_bv: continue
        o = bv.get('byteOffset', 0); n = bv['byteLength']
        new_bin += b'\x00' * ((4 - len(new_bin) % 4) % 4)
        new_off[i] = len(new_bin)
        new_bin += binc[o:o + n]
    before = after = 0
    details = []
    for k, im in enumerate(imgs):
        bv = bvs[im['bufferView']]
        o = bv.get('byteOffset', 0); n = bv['byteLength']
        raw = binc[o:o + n]; before += n
        pil = Image.open(io.BytesIO(raw)); osz = pil.size
        if pil.mode not in ('RGB', 'L'):
            pil = pil.convert('RGB')
        if max(pil.size) > size:
            pil = pil.resize((size, size), Image.LANCZOS)
        buf = io.BytesIO()
        pil.save(buf, format='JPEG', quality=quality, optimize=True, subsampling=1)
        nb = buf.getvalue(); after += len(nb)
        new_bin += b'\x00' * ((4 - len(new_bin) % 4) % 4)
        bv['byteOffset'] = len(new_bin); bv['byteLength'] = len(nb)
        new_bin += nb
        im['mimeType'] = 'image/jpeg'
        details.append((osz, pil.size, n, len(nb)))
    # bufferViews that are not referenced at all keep their slots; make sure every bufferView has valid offsets
    for i, bv in enumerate(bvs):
        if i not in new_off and i not in img_bv:
            bv['byteOffset'] = 0; bv['byteLength'] = 0
        elif i in new_off:
            bv['byteOffset'] = new_off[i]
    j['buffers'] = [{'byteLength': len(new_bin)}]
    write_glb(dst, j, bytes(new_bin))
    print('SHRINK %-32s %7.1f MB -> %6.1f MB | imgs=%d  %s -> %s' % (
        os.path.basename(dst), os.path.getsize(src) / 1e6, os.path.getsize(dst) / 1e6, len(imgs),
        [d[0] for d in details][:1], [d[1] for d in details][:1]))

if __name__ == '__main__':
    main()
