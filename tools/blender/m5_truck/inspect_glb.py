# -*- coding: utf-8 -*-
"""
inspect_glb.py — M5 truck/trailer GLB inspector (pure Python, no Blender needed).

Usage (bundled Blender Python):
  "C:\\Program Files\\Blender Foundation\\Blender 4.5\\4.5\\python\\bin\\python.exe" ^
      tools/blender/m5_truck/inspect_glb.py <file.glb> [--json out.json] [--nodes]

Reports: file bytes/sha256, node/mesh/material counts, triangle count (per node + total,
instanced + unique), POSITION bbox (glTF Y-up), textures (dimensions from PNG/JPEG headers),
materials with baseColor factors/textures, extensions, animations/skins/cameras/lights.
"""
import sys, os, json, struct, hashlib, io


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
    return data, j, binc


def img_dims(buf):
    try:
        if buf[:8] == b'\x89PNG\r\n\x1a\n':
            w, h = struct.unpack('>II', buf[16:24])
            return 'png', w, h
        if buf[:2] == b'\xff\xd8':
            i = 2
            while i < len(buf) - 9:
                if buf[i] != 0xFF:
                    i += 1
                    continue
                m = buf[i + 1]
                if m in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                    h, w = struct.unpack('>HH', buf[i + 5:i + 9])
                    return 'jpeg', w, h
                seg = struct.unpack('>H', buf[i + 2:i + 4])[0]
                i += 2 + seg
            return 'jpeg', None, None
        if buf[:4] == b'RIFF' and buf[8:12] == b'WEBP':
            return 'webp', None, None
    except Exception:
        pass
    return 'unknown', None, None


def analyze(path, want_nodes=False):
    data, j, binc = read_glb(path)
    acc = j.get('accessors', [])
    meshes = j.get('meshes', [])
    nodes = j.get('nodes', [])
    mats = j.get('materials', [])
    images = j.get('images', [])
    textures = j.get('textures', [])
    views = j.get('bufferViews', [])
    scene_nodes = j.get('scenes', [{}])[j.get('scene', 0)].get('nodes', [])

    mesh_tris = []
    mesh_verts = []
    mesh_bbox = []
    for m in meshes:
        tris = 0
        verts = 0
        mn = [1e9, 1e9, 1e9]
        mx = [-1e9, -1e9, -1e9]
        for p in m.get('primitives', []):
            if p.get('mode', 4) == 4:
                if 'indices' in p:
                    tris += acc[p['indices']]['count'] // 3
                else:
                    tris += acc[p['attributes']['POSITION']]['count'] // 3
            pa = acc[p['attributes']['POSITION']]
            verts += pa['count']
            if 'min' in pa:
                for k in range(3):
                    mn[k] = min(mn[k], pa['min'][k])
                    mx[k] = max(mx[k], pa['max'][k])
        mesh_tris.append(tris)
        mesh_verts.append(verts)
        mesh_bbox.append((mn, mx))

    # world transforms (node hierarchy, TRS only)
    def mat_mul(a, b):
        return [[sum(a[i][k] * b[k][c] for k in range(4)) for c in range(4)] for i in range(4)]

    def node_mat(n):
        if 'matrix' in n:
            m = n['matrix']
            return [[m[c * 4 + r] for c in range(4)] for r in range(4)]
        t = n.get('translation', [0, 0, 0])
        r = n.get('rotation', [0, 0, 0, 1])
        s = n.get('scale', [1, 1, 1])
        x, y, z, w = r
        R = [
            [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
            [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
            [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
        ]
        M = [[0] * 4 for _ in range(4)]
        for i in range(3):
            for c in range(3):
                M[i][c] = R[i][c] * s[c]
            M[i][3] = t[i]
        M[3][3] = 1.0
        return M

    def xform(M, p):
        return [M[i][0] * p[0] + M[i][1] * p[1] + M[i][2] * p[2] + M[i][3] for i in range(3)]

    root = scene_nodes[0] if len(scene_nodes) == 1 else None
    children = {i: n.get('children', []) for i, n in enumerate(nodes)}
    parents = {}
    for i, ch in children.items():
        for c in ch:
            parents[c] = i

    world = {}
    order = []
    stack = list(scene_nodes)
    while stack:
        n = stack.pop(0)
        order.append(n)
        stack.extend(children.get(n, []))

    def world_mat(n):
        M = node_mat(nodes[n])
        p = parents.get(n)
        while p is not None:
            M = mat_mul(node_mat(nodes[p]), M)
            p = parents.get(p)
        return M

    rows = []
    world_mn = [1e9, 1e9, 1e9]
    world_mx = [-1e9, -1e9, -1e9]
    total_inst = 0
    for n in order:
        nd = nodes[n]
        W = world_mat(n)
        row = {'node': nd.get('name', ''), 'mesh': None, 'tris': 0, 'world_center': None, 'world_min': None, 'world_max': None,
               'translation': nd.get('translation'), 'rotation': nd.get('rotation'), 'scale': nd.get('scale'), 'children': children.get(n, [])}
        if 'mesh' in nd:
            mi = nd['mesh']
            row['mesh'] = meshes[mi].get('name', 'mesh_%d' % mi)
            row['tris'] = mesh_tris[mi]
            mn, mx = mesh_bbox[mi]
            if mn[0] < 1e8:
                corners = [[(mn[0] if i & 1 else mx[0]), (mn[1] if i & 2 else mx[1]), (mn[2] if i & 4 else mx[2])] for i in range(8)]
                wc = [xform(W, c) for c in corners]
                wmn = [min(c[k] for c in wc) for k in range(3)]
                wmx = [max(c[k] for c in wc) for k in range(3)]
                row['world_min'] = [round(v, 3) for v in wmn]
                row['world_max'] = [round(v, 3) for v in wmx]
                row['world_center'] = [round((wmn[k] + wmx[k]) * 0.5, 3) for k in range(3)]
                for k in range(3):
                    world_mn[k] = min(world_mn[k], wmn[k])
                    world_mx[k] = max(world_mx[k], wmx[k])
                total_inst += mesh_tris[mi]
        rows.append(row)

    # textures
    tex_rows = []
    for ti, t in enumerate(textures):
        src = t.get('source')
        tex_rows.append({'index': ti, 'name': t.get('name', ''), 'image': src})
    imgs = []
    for ii, im in enumerate(images):
        bv = im.get('bufferView')
        raw = b''
        if bv is not None and binc:
            v = views[bv]
            o = v.get('byteOffset', 0)
            raw = binc[o:o + v.get('byteLength', 0)]
        fmt, w, h = img_dims(raw) if raw else (im.get('mimeType', '?'), None, None)
        imgs.append({'index': ii, 'name': im.get('name', ''), 'mime': im.get('mimeType', ''), 'bytes': len(raw), 'format': fmt, 'width': w, 'height': h,
                     'uri': im.get('uri')})

    def tex_ref(ref):
        if not ref:
            return None
        ti = ref.get('index')
        src = textures[ti].get('source') if ti is not None and ti < len(textures) else None
        nm = images[src].get('name', '') if src is not None and src < len(images) else ''
        return {'texture': ti, 'image': src, 'name': nm}

    mrows = []
    for m in mats:
        pbr = m.get('pbrMetallicRoughness', {})
        mrows.append({
            'name': m.get('name', ''), 'alphaMode': m.get('alphaMode', 'OPAQUE'), 'doubleSided': m.get('doubleSided', False),
            'baseColorFactor': pbr.get('baseColorFactor'), 'metallicFactor': pbr.get('metallicFactor'),
            'roughnessFactor': pbr.get('roughnessFactor'),
            'baseColorTexture': tex_ref(pbr.get('baseColorTexture')),
            'metalRoughTexture': tex_ref(pbr.get('metallicRoughnessTexture')),
            'normalTexture': tex_ref(m.get('normalTexture')),
            'emissive': m.get('emissiveFactor'), 'emissiveTexture': tex_ref(m.get('emissiveTexture')),
            'extensions': list((m.get('extensions') or {}).keys()),
        })

    used_mats = set()
    for m in meshes:
        for p in m.get('primitives', []):
            if 'material' in p:
                used_mats.add(p['material'])

    info = {
        'file': os.path.abspath(path), 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest(),
        'generator': j.get('asset', {}).get('generator'), 'version': j.get('asset', {}).get('version'),
        'scenes': len(j.get('scenes', [])), 'scene_nodes': len(scene_nodes), 'nodes': len(nodes),
        'meshes': len(meshes), 'mesh_nodes': sum(1 for r in rows if r['mesh']),
        'materials': len(mats), 'used_materials': len(used_mats), 'textures': len(textures), 'images': len(imgs),
        'animations': len(j.get('animations', [])), 'skins': len(j.get('skins', [])),
        'cameras': len(j.get('cameras', [])), 'lights': len((j.get('extensions') or {}).get('KHR_lights_punctual', {}).get('lights', [])),
        'extensionsUsed': j.get('extensionsUsed', []), 'extensionsRequired': j.get('extensionsRequired', []),
        'tris_total_instanced': total_inst, 'tris_unique': sum(mesh_tris), 'verts_unique': sum(mesh_verts),
        'bbox_min': [round(v, 3) for v in world_mn], 'bbox_max': [round(v, 3) for v in world_mx],
        'bbox_size': [round(world_mx[k] - world_mn[k], 3) for k in range(3)],
        'images_detail': imgs, 'materials_detail': mrows, 'nodes_detail': rows,
    }
    return info


def summarize(info):
    L = []
    L.append('FILE   %s' % info['file'])
    L.append('SIZE   %.2f MiB (%d B)  sha256=%s' % (info['bytes'] / 1048576, info['bytes'], info['sha256'][:16]))
    L.append('GLB    gen=%s  nodes=%d (%d mesh)  meshes=%d  mats=%d  tex=%d  imgs=%d  anim=%d skins=%d cams=%d lights=%d' % (
        info['generator'], info['nodes'], info['mesh_nodes'], info['meshes'], info['materials'], info['textures'], info['images'],
        info['animations'], info['skins'], info['cameras'], info['lights']))
    L.append('TRIS   instanced=%s  unique=%s  verts=%s' % (f"{info['tris_total_instanced']:,}", f"{info['tris_unique']:,}", f"{info['verts_unique']:,}"))
    L.append('BBOX   min=%s max=%s size=%s (glTF X,Y-up,Z-forward; m)' % (info['bbox_min'], info['bbox_max'], info['bbox_size']))
    L.append('EXT    used=%s required=%s' % (info['extensionsUsed'], info['extensionsRequired']))
    if info['images_detail']:
        L.append('IMAGES')
        for im in info['images_detail']:
            L.append('  [%02d] %-28s %-5s %4sx%-4s %8.1f KB' % (im['index'], im['name'][:28], im['format'], im['width'], im['height'], im['bytes'] / 1024))
    if info['materials_detail']:
        L.append('MATERIALS (%d listed, %d used)' % (len(info['materials_detail']), info['used_materials']))
        for i, m in enumerate(info['materials_detail']):
            bt = m['baseColorTexture']
            L.append('  [%02d] %-26s base=%s tex=%s alpha=%s ds=%s ext=%s' % (
                i, m['name'][:26], (m['baseColorFactor'] or [1, 1, 1, 1])[:3], (bt['name'] if bt else '-'), m['alphaMode'], m['doubleSided'], ','.join(m['extensions'])))
    return '\n'.join(L)


if __name__ == '__main__':
    args = [a for a in sys.argv[1:]]
    want_nodes = '--nodes' in args
    out_json = None
    if '--json' in args:
        out_json = args[args.index('--json') + 1]
    paths = [a for a in args if not a.startswith('--') and (out_json is None or a != out_json)]
    for p in paths:
        info = analyze(p)
        print(summarize(info))
        if want_nodes:
            print('NODES')
            for r in info['nodes_detail']:
                if r['mesh']:
                    print('  %-34s tris=%-7d center=%s  min=%s max=%s' % (r['node'][:34], r['tris'], r['world_center'], r['world_min'], r['world_max']))
                else:
                    print('  %-34s (group) children=%d' % (r['node'][:34], len(r['children'])))
        if out_json:
            os.makedirs(os.path.dirname(os.path.abspath(out_json)), exist_ok=True)
            with open(out_json, 'w', encoding='utf-8') as f:
                json.dump(info, f, ensure_ascii=False, indent=1)
            print('JSON ->', out_json)
        print()
