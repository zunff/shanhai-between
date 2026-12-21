# -*- coding: utf-8 -*-
# Shared helpers for landmark-xian builds (Xi'an landmarks, M4). Blender 4.5.
# Conventions: metric, front = Blender -Y (-> glTF +Z = UE local +Y), bottom z=0, X/Y bbox centred at export.
import bpy, bmesh, math, os, sys, json, subprocess, time, mathutils
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
PH = os.path.join(ROOT, 'artifacts', 'm4_pool', 'ph')
XA_TEX = os.path.join(ROOT, 'artifacts', 'm4_pool', 'xa_tex')
MINT = os.path.join(ROOT, 'artifacts', 'm4_pool', 'mint_xian')
SCANNED = os.path.join(ROOT, 'public', 'models', 'scanned')
ARCH = os.path.join(ROOT, 'public', 'models', 'architecture')
KIT = os.path.join(ARCH, 'kit')
XA_OUT = os.path.join(ROOT, 'public', 'models', 'landmarks', 'xian')
PREV = os.path.join(XA_OUT, 'previews')
RAW = os.path.join(ROOT, 'artifacts', 'm4_pool', 'xian_raw')
PY_WS = r'C:\Users\zunff\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe'
for d in (XA_OUT, PREV, RAW):
    os.makedirs(d, exist_ok=True)

# ------------------------------------------------------------------ scene / materials

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _MAT_CACHE.clear()
    _ASSET_CACHE.clear()
    bpy.context.scene.unit_settings.system = 'METRIC'
    bpy.context.scene.unit_settings.scale_length = 1.0


_MAT_CACHE = {}

def _principled(m):
    m.use_nodes = True
    return m.node_tree.nodes.get('Principled BSDF')


def pbr(name, diff, nor=None, rough=0.86, metallic=0.0, normal_strength=1.0, emission=None, em_strength=0.0, emit_tex=0.0, double=True):
    """PBR material from image files (base colour + optional tangent normal). Textures loaded from disk."""
    if name in _MAT_CACHE: return _MAT_CACHE[name]
    m = bpy.data.materials.new(name); b = _principled(m)
    nt = m.node_tree
    if diff:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(diff, check_existing=True); t.location = (-420, 260)
        nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
        if emit_tex > 0:
            nt.links.new(t.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emit_tex
    if nor:
        tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = bpy.data.images.load(nor, check_existing=True); tn.image.colorspace_settings.name = 'Non-Color'; tn.location = (-620, -180)
        nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = normal_strength; nm.location = (-280, -180)
        nt.links.new(tn.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metallic
    if emission is not None:
        b.inputs['Emission Color'].default_value = (*emission[:3], 1.0); b.inputs['Emission Strength'].default_value = em_strength
    m.use_backface_culling = False
    _MAT_CACHE[name] = m
    return m


def flat(name, color, rough=0.72, metallic=0.0, emission=None, em_strength=0.0):
    if name in _MAT_CACHE: return _MAT_CACHE[name]
    m = bpy.data.materials.new(name); b = _principled(m)
    b.inputs['Base Color'].default_value = (*color[:3], 1.0); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metallic
    if emission is not None:
        b.inputs['Emission Color'].default_value = (*emission[:3], 1.0); b.inputs['Emission Strength'].default_value = em_strength
    m.use_backface_culling = False
    _MAT_CACHE[name] = m
    return m


def glow(name, color=(1.0, 0.62, 0.28), strength=6.0, base=(0.25, 0.12, 0.04)):
    return flat(name, base, rough=0.4, emission=color, em_strength=strength)


# ------------------------------------------------------------------ low-level mesh helpers

def new_obj(name, verts, faces, uvs, mat, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    uvl = me.uv_layers.new(name='UVMap')
    k = 0
    for fi, f in enumerate(faces):
        for j in range(len(f)):
            uvl.data[k].uv = uvs[fi][j]; k += 1
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    if mat is not None: me.materials.append(mat)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    return ob


def _xform(pts, cx, cy, cz, rotz):
    if not rotz: return [(x + cx, y + cy, z + cz) for (x, y, z) in pts]
    c, s = math.cos(rotz), math.sin(rotz)
    return [(x * c - y * s + cx, x * s + y * c + cy, z + cz) for (x, y, z) in pts]


def box(name, cx, cy, cz, sx, sy, sz, mat, uv=0.5, uv_off=(0, 0), rotz=0.0, uv_swap=False, top=True, bottom=True, sides=True):
    """Axis-aligned box centred at (cx,cy,cz) with world-scale UVs (u,v = local coord * uv + off)."""
    hx, hy, hz = sx / 2.0, sy / 2.0, sz / 2.0
    # local corners
    P = [(-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz), (-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz)]
    verts = [(x + cx, y + cy, z + cz) for x, y, z in P]
    if rotz:
        c, s = math.cos(rotz), math.sin(rotz)
        verts = [(x * c - y * s + cx, x * s + y * c + cy, z) for x, y, z in P]
    uo, vo = uv_off
    def uvq(xa, ya, xb, yb, ua, va, ub, vb, swapped=False):
        if swapped: ua, va, ub, vb = va, ua, vb, ub
        return [(xa * uv + uo, ya * uv + vo), (xb * uv + uo, ya * uv + vo), (xb * uv + uo, yb * uv + vo), (xa * uv + uo, yb * uv + vo)]
    faces, uvs = [], []
    # -Y (front), +Y (back), -X, +X ; winding CCW seen from outside
    F = [((0, 1, 5, 4), (-hx, hz, hx, -hz), True), ((2, 3, 7, 6), (-hx, hz, hx, -hz), False),
         ((3, 0, 4, 7), (-hy, hz, hy, -hz), False), ((1, 2, 6, 5), (-hy, hz, hy, -hz), True)]
    for idx, (xa, ya, xb, yb), swapped in F:
        faces.append(idx); uvs.append(uvq(xa, ya, xb, yb, 0, 0, 0, 0, swapped))
    faces.append((4, 5, 6, 7)); uvs.append(uvq(-hx, -hy, hx, hy, 0, 0, 0, 0, uv_swap))
    faces.append((3, 2, 1, 0)); uvs.append(uvq(-hx, -hy, hx, hy, 0, 0, 0, 0, uv_swap))
    if not top: faces, uvs = faces[:-2] + faces[-1:], uvs[:-2] + uvs[-1:]
    if not bottom: faces, uvs = faces[:-1], uvs[:-1] if not top else uvs[:-1]
    if not sides: faces, uvs = faces[-2:], uvs[-2:]
    return new_obj(name, verts, faces, uvs, mat)


def cyl(name, cx, cy, z0, z1, r, mat, seg=12, r_top=None, uv=0.5, cap=True, rotz=0.0):
    r_top = r if r_top is None else r_top
    verts, faces, uvs = [], [], []
    for i in range(seg):
        a = 2 * math.pi * i / seg + rotz
        verts.append((cx + r * math.cos(a), cy + r * math.sin(a), z0))
    for i in range(seg):
        a = 2 * math.pi * i / seg + rotz
        verts.append((cx + r_top * math.cos(a), cy + r_top * math.sin(a), z1))
    circ = 2 * math.pi * max(r, r_top)
    for i in range(seg):
        j = (i + 1) % seg
        faces.append((i, j, seg + j, seg + i))
        u0 = i / seg * circ * uv; u1 = (i + 1) / seg * circ * uv
        uvs.append([(u0, z0 * uv), (u1, z0 * uv), (u1, z1 * uv), (u0, z1 * uv)])
    if cap:
        faces.append(tuple(reversed(range(seg)))); uvs.append([(verts[k][0] * uv, verts[k][1] * uv) for k in reversed(range(seg))])
        faces.append(tuple(range(seg, 2 * seg))); uvs.append([(verts[k][0] * uv, verts[k][1] * uv) for k in range(seg, 2 * seg)])
    return new_obj(name, verts, faces, uvs, mat, smooth=False)


def wall_arch(name, x0, x1, z0, z1, y0, y1, arches, mat, uv=0.45, uv_off=(0, 0), seg=10):
    """Solid brick wall in XZ plane (thickness y0..y1) with semicircular-arched tunnels cut through along Y.
    arches: list of (cx, width, spring_z). Opening extends from z0 up to spring_z + width/2."""
    uo, vo = uv_off
    ys = (y0, y1)
    verts, faces, uvs = [], [], []
    def V(x, y, z): verts.append((x, y, z)); return len(verts) - 1
    def quad(a, b, c, d, ua, ub=None, uc=None, ud=None):
        # a,b,c,d = vertex indices, consistent winding; uv per corner
        faces.append((a, b, c, d)); uvs.append([(ua[0] * uv + uo, ua[1] * uv + vo), (ub[0] * uv + uo, ub[1] * uv + vo), (uc[0] * uv + uo, uc[1] * uv + vo), (ud[0] * uv + uo, ud[1] * uv + vo)])
    # collect x breakpoints
    cuts = [x0, x1]
    for cx, w, zs in arches:
        r = w / 2.0
        cuts += [cx - r, cx + r]
    cuts = sorted(set(round(c, 5) for c in cuts if x0 - 1e-6 <= c <= x1 + 1e-6))
    def arch_at(x):
        for (cx, w, zs) in arches:
            r = w / 2.0
            if abs(x - cx) < r - 1e-6:
                return zs + math.sqrt(max(r * r - (x - cx) ** 2, 0.0))
        return None
    for a, b in zip(cuts[:-1], cuts[1:]):
        mid = 0.5 * (a + b); za = arch_at(mid)
        if za is None:
            # full-height solid strip; front (-Y) and back (+Y)
            f0, f1, f2, f3 = V(a, y0, z0), V(b, y0, z0), V(b, y0, z1), V(a, y0, z1)
            quad(f0, f1, f2, f3, (a, z0), (b, z0), (b, z1), (a, z1))
            b0, b1, b2, b3 = V(b, y1, z0), V(a, y1, z0), V(a, y1, z1), V(b, y1, z1)
            quad(b0, b1, b2, b3, (b, z0), (a, z0), (a, z1), (b, z1))
        else:
            # subdivide strip into `seg` columns following arch curve
            prev = None
            for k in range(seg + 1):
                x = a + (b - a) * k / seg
                zc = arch_at(min(max(x, a + 1e-5), b - 1e-5)) or arch_at(mid)
                zc = arch_at(min(max(x, a + 1e-5), b - 1e-5)) if arch_at(min(max(x, a + 1e-5), b - 1e-5)) is not None else arch_at(mid)
                cur = (x, zc)
                if prev is not None:
                    px, pz = prev
                    # front
                    f0, f1, f2, f3 = V(px, y0, pz), V(x, y0, zc), V(x, y0, z1), V(px, y0, z1)
                    quad(f0, f1, f2, f3, (px, pz), (x, zc), (x, z1), (px, z1))
                    # back
                    b0, b1, b2, b3 = V(x, y1, zc), V(px, y1, pz), V(px, y1, z1), V(x, y1, z1)
                    quad(b0, b1, b2, b3, (x, zc), (px, pz), (px, z1), (x, z1))
                    # intrados (visible from inside the tunnel): front y0 -> back y1
                    i0, i1, i2, i3 = V(px, y0, pz), V(x, y0, zc), V(x, y1, zc), V(px, y1, pz)
                    quad(i0, i1, i2, i3, (px, pz), (x, zc), (x + 0, zc), (px, pz))
                prev = cur
    # top / bottom / ends
    V(x0, y0, z1); V(x1, y0, z1); V(x1, y1, z1); V(x0, y1, z1)
    faces.append((len(verts) - 4, len(verts) - 3, len(verts) - 2, len(verts) - 1)); uvs.append([(x0 * uv + uo, y0 * uv + vo), (x1 * uv + uo, y0 * uv + vo), (x1 * uv + uo, y1 * uv + vo), (x0 * uv + uo, y1 * uv + vo)])
    # bottom (skip if z0 is ground-ish; keep for solidity)
    V(x0, y0, z0); V(x1, y0, z0); V(x1, y1, z0); V(x0, y1, z0)
    faces.append((len(verts) - 1, len(verts) - 2, len(verts) - 3, len(verts) - 4)); uvs.append([(x0 * uv + uo, y1 * uv + vo), (x1 * uv + uo, y1 * uv + vo), (x1 * uv + uo, y0 * uv + vo), (x0 * uv + uo, y0 * uv + vo)])
    # ends x0 / x1
    for xe, rev in ((x0, False), (x1, True)):
        if rev:
            idx = [V(xe, y0, z0), V(xe, y1, z0), V(xe, y1, z1), V(xe, y0, z1)]
        else:
            idx = [V(xe, y1, z0), V(xe, y0, z0), V(xe, y0, z1), V(xe, y1, z1)]
        faces.append(tuple(idx)); uvs.append([(y0 * uv + uo, z0 * uv + vo), (y1 * uv + uo, z0 * uv + vo), (y1 * uv + uo, z1 * uv + vo), (y0 * uv + uo, z1 * uv + vo)])
    return new_obj(name, verts, faces, uvs, mat)


def frustum(name, cx, cy, z0, h0, z1, h1, mat, uv=0.4, cap_top=True, cap_bot=False, uv_off=(0, 0), rotz=0.0, open_sides=()):
    """Square frustum: half-size h0 at z0 -> h1 at z1. Faces: 4 slopes (+/-Y, +/-X), optional caps."""
    uo, vo = uv_off
    def P(hx, hy, z): return _xform([(hx, hy, z)], cx, cy, 0, rotz)[0]
    b = [P(-h0, -h0, z0), P(h0, -h0, z0), P(h0, h0, z0), P(-h0, h0, z0)]
    t = [P(-h1, -h1, z1), P(h1, -h1, z1), P(h1, h1, z1), P(-h1, h1, z1)]
    verts = b + t; faces = []; uvs = []
    sl = (h0 + h1) * 1.0
    side_quads = [
        (0, 1, 5, 4, [(-sl, z0), (sl, z0), (sl, z1), (-sl, z1)]),
        (2, 3, 7, 6, [(sl, z0), (-sl, z0), (-sl, z1), (sl, z1)]),
        (3, 0, 4, 7, [(sl, z0), (-sl, z0), (-sl, z1), (sl, z1)]),
        (1, 2, 6, 5, [(-sl, z0), (sl, z0), (sl, z1), (-sl, z1)]),
    ]
    for k, (a, bb, c, d, quv) in enumerate(side_quads):
        if k in open_sides: continue
        faces.append((a, bb, c, d)); uvs.append([(u * uv + uo, v * uv + vo) for u, v in quv])
    if cap_top:
        faces.append((4, 5, 6, 7)); uvs.append([(x * uv + uo, y * uv + vo) for x, y, _ in [verts[4], verts[5], verts[6], verts[7]]])
    if cap_bot:
        faces.append((3, 2, 1, 0)); uvs.append([(x * uv + uo, y * uv + vo) for x, y, _ in [verts[3], verts[2], verts[1], verts[0]]])
    return new_obj(name, verts, faces, uvs, mat)


def rot_obj_about(ob, rotz, px=0.0, py=0.0, pz=0.0):
    """Bake a Z rotation about pivot into mesh vertices."""
    c, s = math.cos(rotz), math.sin(rotz)
    for v in ob.data.vertices:
        x, y, z = v.co.x - px, v.co.y - py, v.co.z - pz
        v.co.x = x * c - y * s + px; v.co.y = x * s + y * c + py
    ob.data.update()
    return ob


def set_smooth(ob, flag=True):
    for p in ob.data.polygons: p.use_smooth = flag


def text_plane(name, text, w, h, center, mat, facing='front', rotz=0.0, uv=(0, 0, 1, 1)):
    """Flat quad with full 0..1 UV (for plaques / stele faces). facing 'front' -> normal -Y at y=center[1]."""
    cx, cy, cz = center
    if facing == 'front':          # normal -Y
        loc = [(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)]
    elif facing == 'px':           # normal +X (viewed from +X: +Y is right)
        loc = [(0, -w / 2, -h / 2), (0, w / 2, -h / 2), (0, w / 2, h / 2), (0, -w / 2, h / 2)]
    elif facing == 'nx':           # normal -X (viewed from -X: -Y is right)
        loc = [(0, w / 2, -h / 2), (0, -w / 2, -h / 2), (0, -w / 2, h / 2), (0, w / 2, h / 2)]
    else:                          # back (+Y normal)
        loc = [(w / 2, 0, -h / 2), (-w / 2, 0, -h / 2), (-w / 2, 0, h / 2), (w / 2, 0, h / 2)]
    c, s = math.cos(rotz), math.sin(rotz)
    verts = [(x * c - y * s + cx, x * s + y * c + cy, z + cz) for x, y, z in loc]
    u0, v0, u1, v1 = uv
    uvs = [[(u0, v0), (u1, v0), (u1, v1), (u0, v1)]]
    return new_obj(name, verts, [(0, 1, 2, 3)], uvs, mat)


# ------------------------------------------------------------------ asset import / placement

def bbox_world(objs):
    mn = Vector((1e18, 1e18, 1e18)); mx = Vector((-1e18, -1e18, -1e18))
    for o in objs:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            for i in range(3):
                mn[i] = min(mn[i], w[i]); mx[i] = max(mx[i], w[i])
    return mn, mx


def import_join(path, name=None):
    """Import a GLB, join all its meshes into one, apply transforms; returns object with world-space verts."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == 'MESH']
    if not meshes: raise RuntimeError('no mesh in ' + path)
    bpy.ops.object.select_all(action='DESELECT')
    for o in new: o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1:
        bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if name: ob.name = name
    return ob


_ASSET_CACHE = {}


def _asset_template(path):
    """Import a GLB once; normalise it to bottom-centre at origin, store as hidden template; return (obj, ext)."""
    key = os.path.abspath(path)
    if key not in _ASSET_CACHE:
        ob = import_join(path, name='__tpl_' + os.path.splitext(os.path.basename(path))[0])
        mn, mx = bbox_world([ob]); ext = mx - mn
        cx, cy = (mn.x + mx.x) / 2, (mn.y + mx.y) / 2
        for v in ob.data.vertices:
            v.co.x -= cx; v.co.y -= cy; v.co.z -= mn.z
        ob.data.update()
        ob.matrix_world = Matrix.Identity(4)
        ob['_tpl'] = 1; ob.hide_render = True; ob.hide_viewport = True
        _ASSET_CACHE[key] = (ob, ext)
    return _ASSET_CACHE[key]


def place_asset(path, loc=(0, 0, 0), rotz=0.0, fit_h=None, fit_w=None, fit_d=None, scale=None, stretch=None, name=None, pivot='bottom', share=False):
    """Place an asset instance: imports the source GLB once (cached template, excluded from export), then shares its mesh data.
    Scaled by fit_h / fit_w / fit_d / scale / stretch=(sx,sy,sz); bottom-centre at loc, rotated rotz about Z."""
    tpl, ext = _asset_template(path)
    ob = tpl.copy(); ob.data = tpl.data
    ob.name = name or (os.path.splitext(os.path.basename(path))[0] + '_inst')
    if '_tpl' in ob: del ob['_tpl']
    ob.hide_render = False; ob.hide_viewport = False
    bpy.context.scene.collection.objects.link(ob)
    sx = sy = sz = 1.0
    if stretch is not None: sx, sy, sz = stretch
    elif scale is not None: sx = sy = sz = scale
    elif fit_h is not None: sx = sy = sz = fit_h / ext.z
    elif fit_w is not None and fit_d is not None: sx = fit_w / ext.x; sy = fit_d / ext.y; sz = (sx + sy) / 2
    elif fit_w is not None: sx = sy = sz = fit_w / ext.x
    elif fit_d is not None: sx = sy = sz = fit_d / ext.y
    zoff = 0.0 if pivot == 'bottom' else -(ext.z * sz) / 2
    ob.matrix_world = Matrix.Translation(Vector(loc)) @ Matrix.Rotation(rotz, 4, 'Z') @ Matrix.Diagonal((sx, sy, sz, 1.0)) @ Matrix.Translation(Vector((0, 0, zoff)))
    return ob


def dup_asset(ob, loc, rotz=0.0, scale=1.0, name=None):
    """Duplicate an already placed asset with new location / rotation / uniform scale (shares mesh data -> exporter instancing)."""
    c = ob.copy(); c.data = ob.data
    c.name = name or (ob.name + '_c')
    bpy.context.scene.collection.objects.link(c)
    c.matrix_world = Matrix.Translation(Vector(loc)) @ Matrix.Rotation(rotz, 4, 'Z') @ Matrix.Scale(scale, 4) @ ob.matrix_world
    return c


# ------------------------------------------------------------------ export

def _tri_count(ob):
    ob.data.calc_loop_triangles(); return len(ob.data.loop_triangles)


def finalize(slug, title, sources, note='', do_downsample=True, keep_mats=None, origin='center'):
    """Join all meshes, centre X/Y, set bottom z=0, export raw GLB, downsample textures to <=1024, write manifest entry."""
    bpy.context.view_layer.update()
    meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH' and not o.get('_tpl')]
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes: o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = 'XA_' + slug; ob.data.name = 'XA_' + slug
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    # remove unused slots
    bpy.ops.object.material_slot_remove_unused()
    vs = ob.data.vertices
    xs = [v.co.x for v in vs]; ys = [v.co.y for v in vs]; zs = [v.co.z for v in vs]
    dx = -0.5 * (min(xs) + max(xs)); dy = (-min(ys) if origin == 'front' else -0.5 * (min(ys) + max(ys))); dz = -min(zs)
    for v in vs:
        v.co.x += dx; v.co.y += dy; v.co.z += dz
    ob.data.update(); bpy.context.view_layer.update()
    raw = os.path.join(RAW, slug + '.glb')
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.export_scene.gltf(filepath=raw, export_format='GLB', use_selection=True, export_apply=True, export_yup=True,
                              export_texcoords=True, export_normals=True, export_tangents=False, export_materials='EXPORT',
                              export_image_format='AUTO', export_animations=False, export_cameras=False, export_lights=False, export_extras=False)
    out = os.path.join(XA_OUT, slug + '.glb')
    if do_downsample:
        r = subprocess.run([PY_WS, os.path.join(ROOT, 'tools', 'blender', 'scanned', 'downsample_glb.py'), raw, out, '1024', '88'], capture_output=True, text=True)
        print(r.stdout.strip()); 
        if r.returncode != 0 or not os.path.exists(out): print('DOWNSAMPLE FAIL', r.stderr[-500:]); raise RuntimeError('downsample failed')
    else:
        import shutil; shutil.copyfile(raw, out)
    xs2 = [v.co.x for v in vs]; ys2 = [v.co.y for v in vs]; zs2 = [v.co.z for v in vs]
    bbox = [round(max(xs2) - min(xs2), 3), round(max(ys2) - min(ys2), 3), round(max(zs2) - min(zs2), 3)]
    mats = [m.name for m in ob.data.materials if m]
    rec = dict(file='public/models/landmarks/xian/' + slug + '.glb', key='landmark/xian/' + slug, slug=slug, title=title,
               bbox_m=bbox, tris=_tri_count(ob), verts=len(vs), bytes=os.path.getsize(out), materials=mats, sources=list(sources),
               note=note, origin=('front-edge: front faces UE +Y at Y=0; geometry extends to -Y (Blender +Y)' if origin == 'front' else 'bbox centre'), previews=['previews/%s_front.png' % slug, 'previews/%s_f34.png' % slug, 'previews/%s_night.png' % slug])
    mp = os.path.join(XA_OUT, 'manifest.json')
    old = {}
    if os.path.exists(mp):
        try: old = json.load(open(mp, encoding='utf-8'))
        except Exception: old = {}
    items = old.get('landmarks', []) if isinstance(old, dict) else []
    items = [it for it in items if it.get('slug') != slug] + [rec]
    json.dump(dict(city='xian', generator='tools/blender/landmarks/xa_*.py', landmarks=items), open(mp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('FINAL', json.dumps({k: rec[k] for k in ('file', 'bbox_m', 'tris', 'bytes', 'materials')}, ensure_ascii=False))
    return rec


# ------------------------------------------------------------------ preview rendering

def _look_at(ob, target):
    d = Vector(target) - ob.location
    ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


def _add_light(sc, d):
    ld = bpy.data.lights.new(d.get('name', 'L'), d.get('type', 'SPOT'))
    ld.energy = d.get('energy', 1000.0); ld.color = d.get('color', (1.0, 0.78, 0.5))
    if d.get('type', 'SPOT') == 'SPOT':
        ld.spot_size = math.radians(d.get('angle', 60)); ld.spot_blend = d.get('blend', 0.45); ld.shadow_soft_size = d.get('radius', 0.6)
    elif d.get('type', 'SPOT') == 'POINT':
        ld.shadow_soft_size = d.get('radius', 0.6)
    elif d.get('type', 'SPOT') == 'AREA':
        ld.shape = 'RECTANGLE'; ld.size = d.get('size', 10.0); ld.size_y = d.get('size_y', 6.0)
    ob = bpy.data.objects.new(d.get('name', 'L'), ld); sc.collection.objects.link(ob)
    ob.location = Vector(d['loc'])
    if 'target' in d: _look_at(ob, d['target'])
    elif 'rot' in d: ob.rotation_euler = d['rot']
    return ob


def render_previews(slug, cfg, title=None):
    """Import the final GLB into a fresh scene and render day/night previews per config.
    cfg = {'day': {'views': [(name, loc, target, lens), ...], 'sun_energy': 4.0, 'sun_rot': (deg,0,deg), 'sky': (r,g,b), 'sky_strength': 1.0, 'exposure': 0.0, 'samples': 24},
           'night': {'views': [...], 'lights': [ {...}, ... ], 'sky': (r,g,b), 'sky_strength': 0.4, 'sun_energy': 0.2, 'exposure': 0.0, 'samples': 40, 'ground': (r,g,b)}}
    Each view: (view_name, camera location, target, lens_mm). Renders to previews/<slug>_<view_name>.png at 1000x800."""
    out = []
    glb = os.path.join(XA_OUT, slug + '.glb')
    for mode in ('day', 'night'):
        if mode not in cfg: continue
        c = cfg[mode]
        reset()
        bpy.ops.import_scene.gltf(filepath=glb)
        sc = bpy.context.scene
        objs = [o for o in sc.objects if o.type == 'MESH']
        mn, mx = bbox_world(objs); ext = mx - mn; ctr = (mn + mx) * 0.5
        sc.render.engine = 'CYCLES'
        sc.cycles.samples = c.get('samples', 28 if mode == 'day' else 48)
        sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03
        sc.cycles.use_denoising = True
        try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
        except Exception: pass
        sc.cycles.max_bounces = 5; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transmission_bounces = 2; sc.cycles.transparent_max_bounces = 4
        sc.render.resolution_x = c.get('res_x', 1000); sc.render.resolution_y = c.get('res_y', 800); sc.render.resolution_percentage = 100
        sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'; sc.render.image_settings.compression = 30
        sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = c.get('exposure', 0.0)
        w = bpy.data.worlds.new('W'); w.use_nodes = True
        bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (*c.get('sky', (0.52, 0.64, 0.82)), 1.0); bg.inputs[1].default_value = c.get('sky_strength', 1.0)
        sc.world = w
        if c.get('fog'):
            fg_ = c['fog']; nt_ = w.node_tree
            vs_ = nt_.nodes.new('ShaderNodeVolumeScatter'); vs_.location = (-300, -160)
            vs_.inputs['Color'].default_value = (*fg_.get('color', (0.8, 0.75, 0.7)), 1.0); vs_.inputs['Density'].default_value = fg_.get('density', 0.004); vs_.inputs['Anisotropy'].default_value = fg_.get('anisotropy', 0.45)
            out_ = [n for n in nt_.nodes if n.type == 'OUTPUT_WORLD'][0]
            nt_.links.new(vs_.outputs['Volume'], out_.inputs['Volume'])
        sd = bpy.data.lights.new('Sun', 'SUN'); sd.energy = c.get('sun_energy', 4.0); sd.color = c.get('sun_color', (1.0, 0.9, 0.78)); sd.angle = math.radians(c.get('sun_angle', 2.5))
        so = bpy.data.objects.new('Sun', sd); sc.collection.objects.link(so)
        r = c.get('sun_rot', (50, 0, -35)); so.rotation_euler = tuple(math.radians(a) for a in r)
        # ground plane just below model
        gcol = c.get('ground', (0.16, 0.15, 0.14))
        gm = bpy.data.materials.new('PreviewGround'); gm.use_nodes = True
        b = gm.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*gcol, 1); b.inputs['Roughness'].default_value = c.get('ground_rough', 0.86)
        bpy.ops.mesh.primitive_plane_add(size=1, location=(ctr.x, ctr.y, mn.z - 0.015)); gp = bpy.context.active_object
        gp.scale = (3200, 3200, 1); gp.data.materials.append(gm)
        # anchor helpers: camera / light / target coordinates are given relative to the model's bbox CENTRE in X/Y
        # (z absolute above the model's z=0 base). This keeps specs identical for centred-origin and front-edge-origin GLBs.
        shift = Vector((ctr.x, ctr.y, 0.0))
        for L in c.get('lights', []):
            L2 = dict(L); L2['loc'] = tuple(Vector(L['loc']) + shift)
            if 'target' in L: L2['target'] = tuple(Vector(L['target']) + shift)
            _add_light(sc, L2)
        cd = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', cd); sc.collection.objects.link(cam); sc.camera = cam
        cd.clip_start = 0.2; cd.clip_end = 5000
        for (vn, loc, tgt, lens) in c['views']:
            cam.location = Vector(loc) + shift; _look_at(cam, Vector(tgt) + shift); cd.lens = lens
            fp = os.path.join(PREV, '%s_%s.png' % (slug, vn)); sc.render.filepath = fp
            t0 = time.time(); bpy.ops.render.render(write_still=True)
            print('RENDERED', os.path.basename(fp), '%.0fs' % (time.time() - t0), flush=True)
            out.append(fp)
    return out
