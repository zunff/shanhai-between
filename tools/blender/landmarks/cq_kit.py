# -*- coding: utf-8 -*-
"""Shared Blender assembly + preview helpers for the Chongqing (M4) landmark kit.

Conventions (same as public/models/scanned & city_assets):
  * metric, 1 unit = 1 m, bottom z = 0, X/Y centred, building front = Blender -Y
    -> exported glTF front = +Z -> UE local +Y (the M4 world's "front +Y").
  * assets come from mint.gg CC0 (artifacts/m4_pool/mint, public/models/city_assets), Megascans scans
    (public/models/scanned), the project's CC0 vegetation/vehicle/props; only structural / graphic layers
    (curtain-wall glazing, road decks + lane paint, cables, trusses, sign lettering, PBR concrete, roofs)
    are generated here.
Run builders with:  blender -b --factory-startup -P tools/blender/landmarks/cq_<slug>.py
"""
import bpy, bmesh, os, sys, math, json, random, mathutils
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
MINT = os.path.join(ROOT, 'artifacts', 'm4_pool', 'mint')
MINT_CQ = os.path.join(ROOT, 'artifacts', 'm4_pool', 'mint_chongqing')
CITY = os.path.join(ROOT, 'public', 'models', 'city_assets')
SCAN = os.path.join(ROOT, 'public', 'models', 'scanned')
VEG = os.path.join(ROOT, 'public', 'models', 'vegetation')
PROPS = os.path.join(ROOT, 'public', 'models', 'props')
VEH = os.path.join(ROOT, 'public', 'models', 'vehicles')
TEX = os.path.join(HERE, 'cq_tex')
KIT = os.path.join(ROOT, 'tools', 'blender', 'logistics', 'textures_kit')
BKIT = os.path.join(ROOT, 'tools', 'blender', 'bridges', 'textures_kit')
OUTDIR = os.path.join(ROOT, 'public', 'models', 'landmarks', 'chongqing')
REPORT = os.path.join(ROOT, 'artifacts', 'cq_build')
os.makedirs(REPORT, exist_ok=True)

PARTS = []
_SRC = {}
_MAT = {}


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    PARTS.clear(); _SRC.clear(); _MAT.clear()


# --------------------------------------------------------------------------- materials
def img(fn, noncolor=False, texdir=None):
    p = fn if os.path.isabs(fn) else os.path.join(texdir or TEX, fn)
    im = bpy.data.images.load(p, check_existing=True)
    if noncolor:
        im.colorspace_settings.name = 'Non-Color'
    return im


def pbr(name, base=None, normal=None, rough=0.8, metal=0.0, emit=None, emit_strength=0.0,
        emission_color=None, base_color=None, base_texdir=None, alpha=None, out=None):
    """glTF-friendly Principled material (image -> Base Color / Normal / Emission directly)."""
    if name in _MAT:
        return _MAT[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes.get('Principled BSDF')
    if base is not None:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = img(base, texdir=base_texdir); t.location = (-420, 260)
        nt.links.new(t.outputs['Color'], bs.inputs['Base Color'])
        if alpha is not None:
            nt.links.new(t.outputs['Alpha'], bs.inputs['Alpha'])
            m.blend_method = 'BLEND'
    elif base_color is not None:
        bs.inputs['Base Color'].default_value = (*base_color, 1.0)
    if normal is not None:
        n = nt.nodes.new('ShaderNodeTexImage'); n.image = img(normal, noncolor=True, texdir=base_texdir); n.location = (-620, -160)
        nm = nt.nodes.new('ShaderNodeNormalMap'); nm.location = (-260, -160)
        nm.inputs['Strength'].default_value = 1.0
        nt.links.new(n.outputs['Color'], nm.inputs['Color'])
        nt.links.new(nm.outputs['Normal'], bs.inputs['Normal'])
    bs.inputs['Roughness'].default_value = rough
    bs.inputs['Metallic'].default_value = metal
    if emit is not None:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = img(emit); t.location = (-420, -460)
        nt.links.new(t.outputs['Color'], bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value = emit_strength
    elif emission_color is not None:
        bs.inputs['Emission Color'].default_value = (*emission_color, 1.0)
        bs.inputs['Emission Strength'].default_value = emit_strength
    _MAT[name] = m
    return m


def emat(name, rgb, strength=4.0, rough=0.45):
    """Pure emissive material for light bands / lit windows / lamps."""
    if name in _MAT:
        return _MAT[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bs = m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value = (*rgb, 1.0)
    bs.inputs['Roughness'].default_value = rough
    bs.inputs['Emission Color'].default_value = (*rgb, 1.0)
    bs.inputs['Emission Strength'].default_value = strength
    _MAT[name] = m
    return m


def kit_mats():
    """Common PBR materials reused from the project kits (512 px, CC0)."""
    return dict(
        concrete=pbr('CQ_Concrete', base=os.path.join(KIT, 'concrete_base.jpg'), normal=os.path.join(KIT, 'concrete_normal.jpg'), rough=0.86, base_texdir='x'),
        concrete_light=pbr('CQ_ConcreteLight', base=os.path.join(KIT, 'concrete_base.jpg'), rough=0.82, base_color=(0.75, 0.75, 0.73), base_texdir='x'),
        asphalt=pbr('CQ_AsphaltPlain', base=os.path.join(KIT, 'asphalt_base.jpg'), rough=0.9, base_texdir='x'),
        stone=pbr('CQ_StoneAshlar', base=os.path.join(BKIT, 'stone_ashlar_base.jpg'), normal=os.path.join(BKIT, 'stone_ashlar_normal.jpg'), rough=0.86, base_texdir='x'),
        stone_warm=pbr('CQ_StoneWarm', base=os.path.join(BKIT, 'stone_block_warm_base.jpg'), normal=os.path.join(BKIT, 'stone_block_warm_normal.jpg'), rough=0.84, base_texdir='x'),
        stone_mossy=pbr('CQ_StoneMossy', base=os.path.join(BKIT, 'stone_mossy_base.jpg'), normal=os.path.join(BKIT, 'stone_mossy_normal.jpg'), rough=0.9, base_texdir='x'),
        wood=pbr('CQ_WoodDark', base=os.path.join(BKIT, 'wood_dark_base.jpg'), normal=os.path.join(BKIT, 'wood_dark_normal.jpg'), rough=0.72, base_texdir='x'),
        wood_teak=pbr('CQ_WoodTeak', base=os.path.join(BKIT, 'wood_teak_base.jpg'), normal=os.path.join(BKIT, 'wood_teak_normal.jpg'), rough=0.66, base_texdir='x'),
        rooftile=pbr('CQ_RoofTile', base=os.path.join(BKIT, 'rooftile_base.jpg'), normal=os.path.join(BKIT, 'rooftile_normal.jpg'), rough=0.62, base_texdir='x'),
        steel=pbr('CQ_Steel', base_color=(0.42, 0.44, 0.46), rough=0.42, metal=0.85),
        steel_dark=pbr('CQ_SteelDark', base_color=(0.10, 0.11, 0.12), rough=0.5, metal=0.7),
        steel_red=pbr('CQ_BridgeRed', base_color=(0.52, 0.105, 0.055), rough=0.42, metal=0.35),
        white=pbr('CQ_WhitePaint', base_color=(0.82, 0.83, 0.82), rough=0.45, metal=0.05),
        white_gloss=pbr('CQ_WhiteGloss', base_color=(0.86, 0.87, 0.86), rough=0.28, metal=0.15),
        gold=pbr('CQ_Gold', base_color=(0.83, 0.60, 0.22), rough=0.32, metal=0.9, emission_color=(0.85, 0.55, 0.18), emit_strength=0.35),
        dark=pbr('CQ_Dark', base_color=(0.045, 0.047, 0.05), rough=0.7),
        glass_dark=pbr('CQ_GlassDark', base_color=(0.03, 0.06, 0.08), rough=0.12, metal=0.5),
        water=pbr('CQ_Water', base_color=(0.012, 0.035, 0.045), rough=0.06, metal=0.3),
    )


# --------------------------------------------------------------------------- raw mesh builders
def _link(o):
    bpy.context.scene.collection.objects.link(o)
    PARTS.append(o)
    return o


def _uvlayer(me, per_face_uvs):
    uvl = me.uv_layers.new(name='UVMap')
    data = uvl.data
    for pi, poly in enumerate(me.polygons):
        uvs = per_face_uvs[pi]
        for k, li in enumerate(poly.loop_indices):
            data[li].uv = uvs[k]


def add_mesh(name, verts, faces, uvs, mat, smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    me.update()
    me.materials.append(mat)
    _uvlayer(me, uvs)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    return _link(o)


def box(name, cx, cy, cz, w, d, h, mat, uvm=0.25, rotz=0.0):
    """Axis-aligned box (centred at cx,cy,cz; optionally rotated about Z). UV in metres * uvm."""
    x0, x1 = cx - w / 2, cx + w / 2
    y0, y1 = cy - d / 2, cy + d / 2
    z0, z1 = cz - h / 2, cz + h / 2
    P = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    # (face indices, uv axes)
    F = [((0, 3, 2, 1), ('x', 'y')), ((4, 5, 6, 7), ('x', 'y')), ((0, 1, 5, 4), ('x', 'z')),
         ((2, 3, 7, 6), ('x', 'z')), ((1, 2, 6, 5), ('y', 'z')), ((3, 0, 4, 7), ('y', 'z'))]
    # face normals: bottom (0,0,-1), top +z, front (0,-1,0), back +y, right +x, left -x
    if rotz:
        c, s = math.cos(math.radians(rotz)), math.sin(math.radians(rotz))
        P = [(cx + (p[0] - cx) * c - (p[1] - cy) * s, cy + (p[0] - cx) * s + (p[1] - cy) * c, p[2]) for p in P]
        F = [((0, 1, 2, 3), ('x', 'y')), ((7, 6, 5, 4), ('x', 'y')), ((4, 5, 1, 0), ('x', 'z')),
             ((6, 7, 3, 2), ('x', 'z')), ((5, 6, 2, 1), ('y', 'z')), ((7, 4, 0, 3), ('y', 'z'))]
    faces = [f[0] for f in F]
    uvs = []
    for (idx, (ua, va)) in [(f[0], f[1]) for f in F]:
        pass
    uvs = []
    for (fi, ab) in F:
        uvs.append([(P[i][0 if ab[0] == 'x' else 1] * uvm, P[i][2 if ab[1] == 'z' else 1] * uvm) for i in fi])
    return add_mesh(name, P, faces, uvs, mat)


def front_quad(name, x0, x1, z0, z1, y, mat, u0=0.0, v0=0.0, u1=1.0, v1=1.0):
    """Single quad facing -Y (front)."""
    V = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]
    return add_mesh(name, V, [(0, 1, 2, 3)], [[(u0, v0), (u1, v0), (u1, v1), (u0, v1)]], mat)


def back_quad(name, x0, x1, z0, z1, y, mat, u0=0.0, v0=0.0, u1=1.0, v1=1.0):
    V = [(x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1)]
    return add_mesh(name, V, [(0, 1, 2, 3)], [[(u0, v0), (u1, v0), (u1, v1), (u0, v1)]], mat)


def quad(name, p, mat, uv=None, double=False):
    """Generic quad; p = 4 points CCW as seen from the visible side. uv=4 pairs or None."""
    V = list(p)
    uv = uv or [(0, 0), (1, 0), (1, 1), (0, 1)]
    if double:
        V += list(reversed(p))
        return add_mesh(name, V, [(0, 1, 2, 3), (4, 5, 6, 7)], [uv, uv], mat)
    return add_mesh(name, V, [(0, 1, 2, 3)], [uv], mat)


def cyl(name, p0, p1, r0, r1, mat, sides=8, caps=True, uvm=0.25):
    p0 = Vector(p0); p1 = Vector(p1)
    t = (p1 - p0)
    L = t.length
    if L < 1e-6:
        return None
    t.normalize()
    up = Vector((0, 0, 1)) if abs(t.z) < 0.95 else Vector((1, 0, 0))
    n1 = t.cross(up).normalized()
    n2 = t.cross(n1).normalized()
    V = []
    for i in range(sides):
        a = 2 * math.pi * i / sides
        d = n1 * math.cos(a) + n2 * math.sin(a)
        V.append(tuple(p0 + d * r0)); V.append(tuple(p1 + d * r1))
    faces = []; uvs = []
    for i in range(sides):
        j = (i + 1) % sides
        faces.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1))
        u0 = i / sides * (2 * math.pi * (r0 + r1) * 0.5) * uvm
        u1 = (i + 1) / sides * (2 * math.pi * (r0 + r1) * 0.5) * uvm
        v1 = L * uvm
        uvs.append([(u0, 0), (u1, 0), (u1, v1), (u0, v1)])
    if caps:
        faces.append(tuple(2 * i for i in reversed(range(sides))))
        uvs.append([(math.cos(2 * math.pi * i / sides) * 0.5 + 0.5, math.sin(2 * math.pi * i / sides) * 0.5 + 0.5) for i in reversed(range(sides))])
        faces.append(tuple(2 * i + 1 for i in range(sides)))
        uvs.append([(math.cos(2 * math.pi * i / sides) * 0.5 + 0.5, math.sin(2 * math.pi * i / sides) * 0.5 + 0.5) for i in range(sides)])
    return add_mesh(name, V, faces, uvs, mat)


def tube(name, pts, r, mat, sides=6, caps=False, uvm=0.5):
    """Continuous tube through 3D points (cables, lamp arms)."""
    P = [Vector(p) for p in pts]
    if len(P) < 2:
        return None
    rings = []
    prev_n1 = None
    for i, p in enumerate(P):
        if i == 0:
            t = (P[1] - P[0])
        elif i == len(P) - 1:
            t = (P[-1] - P[-2])
        else:
            t = (P[i + 1] - P[i - 1])
        if t.length < 1e-8:
            t = Vector((0, 0, 1))
        t.normalize()
        up = Vector((0, 0, 1)) if abs(t.z) < 0.92 else Vector((1, 0, 0))
        n1 = t.cross(up).normalized()
        if prev_n1 is not None and n1.dot(prev_n1) < 0:
            n1 = -n1
        n2 = t.cross(n1).normalized()
        prev_n1 = n1
        rr = r(i / (len(P) - 1)) if callable(r) else r
        ring = [p + (n1 * math.cos(2 * math.pi * k / sides) + n2 * math.sin(2 * math.pi * k / sides)) * rr for k in range(sides)]
        rings.append(ring)
    V = [tuple(v) for ring in rings for v in ring]
    faces = []; uvs = []
    arc = 0.0
    for i in range(len(rings) - 1):
        seg = (P[i + 1] - P[i]).length
        for k in range(sides):
            k2 = (k + 1) % sides
            a = i * sides + k; b = i * sides + k2; c = (i + 1) * sides + k2; d = (i + 1) * sides + k
            faces.append((a, b, c, d))
            uvs.append([(k / sides * 3.0, arc * uvm), ((k + 1) / sides * 3.0, arc * uvm), ((k + 1) / sides * 3.0, (arc + seg) * uvm), (k / sides * 3.0, (arc + seg) * uvm)])
        arc += seg
    if caps:
        faces.append(tuple(reversed(range(sides)))); uvs.append([(0.5, 0.5)] * sides)
        faces.append(tuple((len(rings) - 1) * sides + k for k in range(sides))); uvs.append([(0.5, 0.5)] * sides)
    return add_mesh(name, V, faces, uvs, mat, smooth=True)


def loft(name, sections, mat, cap_start=False, cap_end=False, u_repeat=1.0, v_coords=None, smooth=True,
         closed_ring=True, u_mode='frac'):
    """Loft a list of rings (same vertex count) into a surface. UV: u around ring, v along sections."""
    n = len(sections[0]); m = len(sections)
    V = [tuple(p) for ring in sections for p in ring]
    faces = []; uvs = []
    if v_coords is None:
        v_coords = list(range(m))
    for i in range(m - 1):
        for j in range(n if closed_ring else n - 1):
            j2 = (j + 1) % n
            a = i * n + j; b = i * n + j2; c = (i + 1) * n + j2; d = (i + 1) * n + j
            faces.append((a, b, c, d))
            u0 = j / n * u_repeat; u1 = (j + 1) / n * u_repeat
            uvs.append([(u0, v_coords[i]), (u1, v_coords[i]), (u1, v_coords[i + 1]), (u0, v_coords[i + 1])])
    if cap_start:
        faces.append(tuple(reversed(range(n)))); uvs.append([(j / n, 0.0) for j in reversed(range(n))])
    if cap_end:
        faces.append(tuple((m - 1) * n + j for j in range(n))); uvs.append([(j / n, 1.0) for j in range(n)])
    return add_mesh(name, V, faces, uvs, mat, smooth=smooth)


# --------------------------------------------------------------------------- source asset templates
def _bbox(o):
    mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
    for v in o.data.vertices:
        w = o.matrix_world @ v.co
        for i in range(3):
            mn[i] = min(mn[i], w[i]); mx[i] = max(mx[i], w[i])
    return mn, mx


def source(path, key=None, decimate=None, rename=None):
    """Import a GLB once, bake transforms, normalise to bottom-centre origin, decimate optionally.
    Returns template object (kept out of PARTS)."""
    key = key or path
    if key in _SRC:
        return _SRC[key]
    before = set(bpy.context.scene.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.context.scene.objects if o not in before]
    meshes = [o for o in new if o.type == 'MESH']
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1:
        bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    # delete non-mesh imported leftovers (lights/cameras/empties)
    for x in new:
        if x is not o and x.name in bpy.context.scene.objects:
            try:
                bpy.data.objects.remove(x, do_unlink=True)
            except Exception:
                pass
    if decimate and decimate < 0.999:
        md = o.modifiers.new('cq_decimate', 'DECIMATE')
        md.decimate_type = 'COLLAPSE'
        md.ratio = decimate
        md.use_collapse_triangulate = True
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        bpy.ops.object.modifier_apply(modifier=md.name)
    # normalise bottom-centre
    mn, mx = _bbox(o)
    ox, oy = (mn.x + mx.x) / 2, (mn.y + mx.y) / 2
    for v in o.data.vertices:
        v.co.x -= ox; v.co.y -= oy; v.co.z -= mn.z
    o.data.update()
    for v in o.data.vertices:
        pass
    # rename materials for readability
    pref = rename or os.path.splitext(os.path.basename(path))[0]
    for m in o.data.materials:
        if m is not None and not m.name.startswith('CQ_'):
            try:
                m.name = 'CQ_' + pref + '_' + m.name.replace('Material_0', 'Mat').replace('Mat_Scan', 'Scan')
            except Exception:
                pass
    o['cq_size'] = (mx.x - mn.x, mx.y - mn.y, mx.z - mn.z)
    _SRC[key] = o
    o.hide_render = True
    return o


def size(src):
    s = src.get('cq_size')
    return (float(s[0]), float(s[1]), float(s[2])) if s is not None else _bbox(src)[1] - _bbox(src)[0]


def place(src, x, y, z, sx=1.0, sy=None, sz=None, rz=0.0, rx=0.0, ry=0.0, name='asset', flip_y=False):
    """Instance a source template. z = bottom height. sx/sy/sz are absolute scale factors."""
    if sy is None:
        sy = sx
    if sz is None:
        sz = sx
    o = bpy.data.objects.new(name, src.data)
    bpy.context.scene.collection.objects.link(o)
    S = Matrix.Diagonal((sx, sy, sz, 1.0))
    R = Matrix.Rotation(math.radians(rz), 4, 'Z')
    if rx:
        R = R @ Matrix.Rotation(math.radians(rx), 4, 'X')
    if ry:
        R = R @ Matrix.Rotation(math.radians(ry), 4, 'Y')
    o.matrix_world = Matrix.Translation((x, y, z)) @ R @ S
    PARTS.append(o)
    return o


def place_mm(src, x, y, z, width=None, depth=None, height=None, rz=0.0, name='asset', flip_y=False):
    """Place by desired metric width/depth/height (any omitted keeps aspect)."""
    sw, sd, sh = size(src)
    sx = width / sw if width else (height / sh if height else (depth / sd if depth else 1.0))
    sy = depth / sd if depth else sx
    sz = height / sh if height else sx
    return place(src, x, y, z, sx, sy, sz, rz=rz, name=name)


def source_center_offset(src, x, y, z, width=None, depth=None, height=None, rz=0.0):
    """Return front facade y (approx, -Y side) and total height for a placed source (unrotated)."""
    sw, sd, sh = size(src)
    sx = width / sw if width else (height / sh if height else (depth / sd if depth else 1.0))
    sy = depth / sd if depth else sx
    sz = height / sh if height else sx
    return y - sd * sy / 2, sh * sz


# --------------------------------------------------------------------------- window / sign / lantern helpers
WIN_PALETTE = [
    ('CQ_Win_Warm', (1.0, 0.36, 0.075), 1.0),
    ('CQ_Win_Amber', (1.0, 0.25, 0.045), 0.85),
    ('CQ_Win_Pale', (1.0, 0.56, 0.19), 1.15),
    ('CQ_Win_Orange', (1.0, 0.30, 0.055), 0.9),
    ('CQ_Win_Cool', (0.62, 0.78, 1.0), 0.9),
]


def win_mat(i):
    n, c, s = WIN_PALETTE[i % len(WIN_PALETTE)]
    return emat(n, c, s)


def window_grid(prefix, x0, x1, z0, z1, y, cols, rows, rng, lit=0.86, wfrac=0.62, hfrac=0.58,
                warm_bias=0.85, y_jitter=0.0, dark_back=True):
    """Grid of emissive window panes (with a dark recessed frame quad behind) on a front facade at y."""
    mat_dark = _MAT.get('CQ_WinFrame')
    if mat_dark is None:
        mat_dark = emat('CQ_WinFrame', (0.012, 0.010, 0.008), 0.0, 0.8)
    mat_mull = _MAT.get('CQ_WinMullion')
    if mat_mull is None:
        mat_mull = emat('CQ_WinMullion', (0.020, 0.013, 0.008), 0.0, 0.65)
    cw = (x1 - x0) / cols; ch = (z1 - z0) / rows
    ww = cw * wfrac; wh = ch * hfrac
    for r in range(rows):
        for c in range(cols):
            if rng.random() > lit:
                continue
            cx = x0 + (c + 0.5) * cw
            cz = z0 + (r + 0.5) * ch
            yy = y - 0.04 - rng.random() * y_jitter
            mi = 0 if rng.random() < warm_bias else rng.choice([1, 2, 3, 4])
            if rng.random() < 0.08:
                mi = 4
            if dark_back:
                front_quad(prefix + '_wf', cx - ww / 2 - 0.10, cx + ww / 2 + 0.10, cz - wh / 2 - 0.12, cz + wh / 2 + 0.12, yy + 0.03, mat_dark)
            front_quad(prefix + '_w', cx - ww / 2, cx + ww / 2, cz - wh / 2, cz + wh / 2, yy, win_mat(mi))
            # dark timber mullions (lattice look, breaks up the flat glowing pane)
            mw = max(0.045, ww * 0.065); mh = max(0.04, wh * 0.07)
            front_quad(prefix + '_mv', cx - mw / 2, cx + mw / 2, cz - wh / 2, cz + wh / 2, yy - 0.02, mat_mull)
            front_quad(prefix + '_mh', cx - ww / 2, cx + ww / 2, cz - mh / 2, cz + mh / 2, yy - 0.02, mat_mull)


def sign_quad(name, tex, cx, cz, y, w, h, strength=1.6, frame=True, mat_cache=None):
    """Framed emissive sign board facing -Y. Texture drawn in cq_textures.py."""
    key = 'CQ_Sign_' + tex
    if key in _MAT:
        m = _MAT[key]
    else:
        m = pbr(key, base=tex, rough=0.5, emit=tex, emit_strength=strength)
    if frame:
        box(name + '_frame', cx, y + 0.08, cz, w + 0.36, 0.16, h + 0.36, _MAT['CQ_Dark'], uvm=0.3)
    front_quad(name, cx - w / 2, cx + w / 2, cz - h / 2, cz + h / 2, y, m)
    return m


def lantern_string(name, p0, p1, n, size=0.26, sag=0.9, rng=None, mat=None):
    """Catenary string of small red emissive lanterns between p0 and p1."""
    p0 = Vector(p0); p1 = Vector(p1)
    rng = rng or random.Random(3)
    mat = mat or emat('CQ_LanternRed', (1.0, 0.17, 0.06), 7.0, 0.4)
    gold = _MAT.get('CQ_LanternCap')
    if gold is None:
        gold = pbr('CQ_LanternCap', base_color=(0.55, 0.36, 0.10), rough=0.4, metal=0.8)
    pts = []
    for i in range(n * 2 + 1):
        t = i / (n * 2)
        p = p0.lerp(p1, t)
        p.z -= sag * 4 * t * (1 - t)
        pts.append(p)
    tube(name + '_wire', [tuple(p) for p in pts], 0.012, _MAT['CQ_Dark'], sides=4)
    for i in range(n):
        t = (i + 0.5) / n
        p = p0.lerp(p1, t)
        p.z -= sag * 4 * t * (1 - t) + size * 0.95
        s = size * (0.82 + 0.36 * rng.random())
        # low-poly ellipsoid lantern body
        rings = []
        for k in range(6):
            a = math.pi * k / 5
            rr = s * math.sin(a)
            zz = -s * 0.72 * math.cos(a)
            rings.append([(p.x + rr * math.cos(2 * math.pi * j / 8), p.y + rr * math.sin(2 * math.pi * j / 8), p.z + zz) for j in range(8)])
        loft(name + '_l', rings, mat, cap_start=False, cap_end=False, u_repeat=1.0)
        cyl(name + '_c', (p.x, p.y, p.z - s * 0.74), (p.x, p.y, p.z - s * 0.86), s * 0.28, s * 0.24, gold, sides=6)
        cyl(name + '_t', (p.x, p.y, p.z - s * 0.86), (p.x, p.y, p.z - s * 1.20), s * 0.05, s * 0.03, mat, sides=4)


def lamp_post(name, x, y, z0, h, k, mat_glow=None, arm=0.9, dirx=1.0, pole_mat=None):
    """Street lamp: pole + one arm + glowing head. k = kit mats dict."""
    pole_mat = pole_mat or k['steel_dark']
    mat_glow = mat_glow or emat('CQ_LampWarm', (1.0, 0.76, 0.42), 8.0)
    cyl(name + '_pole', (x, y, z0), (x, y, z0 + h), 0.10, 0.07, pole_mat, sides=6)
    tube(name + '_arm', [(x, y, z0 + h), (x + dirx * arm * 0.5, y, z0 + h + 0.28), (x + dirx * arm, y, z0 + h + 0.22)], 0.05, pole_mat, sides=4)
    box(name + '_head', x + dirx * arm, y, z0 + h + 0.16, 0.52, 0.26, 0.12, mat_glow, uvm=1)
    return name


def tree(src, x, y, z=0.0, scale=1.0, rz=0.0, name='tree'):
    return place(src, x, y, z, scale, scale, scale, rz=rz, name=name)


# --------------------------------------------------------------------------- spline + sweep
def catmull(pts, step=2.5, closed=False):
    P = [Vector(p) for p in pts]
    out = []
    n = len(P)
    segs = n if closed else n - 1
    for i in range(segs):
        p0 = P[(i - 1) % n] if (closed or i > 0) else P[0]
        p1 = P[i % n]; p2 = P[(i + 1) % n]
        p3 = P[(i + 2) % n] if (closed or i + 2 < n) else P[-1]
        L = (p2 - p1).length
        cnt = max(2, int(math.ceil(L / step)))
        for s in range(cnt):
            t = s / cnt
            t2 = t * t; t3 = t2 * t
            q = 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3)
            out.append(q)
    if not closed:
        out.append(P[-1])
    return out


def resample(pts, step=2.5):
    """Resample polyline at roughly even arc length."""
    P = [Vector(p) for p in pts]
    out = [P[0]]
    acc = 0.0
    for a, b in zip(P[:-1], P[1:]):
        seg = (b - a).length
        if seg < 1e-6:
            continue
        n = max(1, int(round(seg / step)))
        for k in range(1, n + 1):
            out.append(a.lerp(b, k / n))
    return out


def arc_lengths(pts):
    L = [0.0]
    for a, b in zip(pts[:-1], pts[1:]):
        L.append(L[-1] + (Vector(b) - Vector(a)).length)
    return L


def sweep_strip(name, pts, profile, mat, u_coords=None, v_scale=1.0, closed=False, smooth=False, start_v=0.0):
    """Sweep a 2D profile [(lateral offset along right-normal, vertical dz)] along a 3D centreline.
    u = u_coords[k] (or k/(n-1)); v = arclength * v_scale. """
    P = [Vector(p) for p in pts]
    n = len(P); m = len(profile)
    if u_coords is None:
        u_coords = [k / (m - 1) for k in range(m)]
    L = arc_lengths(P)
    V = []
    for i in range(n):
        if i == 0:
            t = P[1] - P[0]
        elif i == n - 1:
            t = P[-1] - P[-2]
        else:
            t = P[i + 1] - P[i - 1]
        t.z = 0
        if t.length < 1e-8:
            t = Vector((1, 0, 0))
        t.normalize()
        nrm = Vector((t.y, -t.x, 0))  # right-hand normal (to the right of travel)
        for (lat, dz) in profile:
            V.append((P[i].x + nrm.x * lat, P[i].y + nrm.y * lat, P[i].z + dz))
    faces = []; uvs = []
    for i in range(n - 1):
        for k in range(m if closed else m - 1):
            k2 = (k + 1) % m
            a = i * m + k; b = i * m + k2; c = (i + 1) * m + k2; d = (i + 1) * m + k
            faces.append((a, b, c, d))
            u0, u1 = u_coords[k], u_coords[k2]
            uvs.append([(u0, (L[i] + start_v) * v_scale), (u1, (L[i] + start_v) * v_scale), (u1, (L[i + 1] + start_v) * v_scale), (u0, (L[i + 1] + start_v) * v_scale)])
    return add_mesh(name, V, faces, uvs, mat, smooth=smooth)


def road_deck(name, pts, width, k, tex, thickness=1.1, lane_v=24.0, parapet=0.95, parapet_w=0.34,
              concrete=None, bottom=True, rail=None, barrier=True):
    """Sweep a full box-girder road deck with textured lane surface + concrete sides + barriers."""
    concrete = concrete or k['concrete']
    # top
    sweep_strip(name + '_top', pts, [(-width / 2, 0.0), (width / 2, 0.0)], tex, u_coords=[0.0, 1.0], v_scale=1.0 / lane_v)
    # sides
    sweep_strip(name + '_sd', pts, [(-width / 2, 0.0), (-width / 2, -thickness)], concrete, u_coords=[0.0, thickness * 0.35], v_scale=0.35)
    sweep_strip(name + '_sdR', pts, [(width / 2, 0.0), (width / 2, -thickness)], concrete, u_coords=[0.0, thickness * 0.35], v_scale=0.35)
    if bottom:
        sweep_strip(name + '_bt', pts, [(-width / 2, -thickness), (width / 2, -thickness)], concrete, u_coords=[0.0, width * 0.35], v_scale=0.35)
    if barrier and parapet > 0:
        for sgn in (-1, 1):
            prof = [(sgn * (width / 2 + parapet_w), 0.0), (sgn * (width / 2 + parapet_w), parapet),
                    (sgn * (width / 2), parapet), (sgn * (width / 2), 0.0)]
            sweep_strip(name + '_par' + ('L' if sgn < 0 else 'R'), pts, prof, concrete, u_coords=[0.0, parapet * 0.4, parapet * 0.4 + 0.3, 0.6], v_scale=0.4, closed=True)
            if rail is not None:
                rp = [(sgn * (width / 2 + parapet_w * 0.5), parapet + 0.35), (sgn * (width / 2 + parapet_w * 0.5), parapet + 0.50)]
                sweep_strip(name + '_rail' + ('L' if sgn < 0 else 'R'), pts, rp, rail, u_coords=[0.0, 0.2], v_scale=0.5, closed=True)


def lamps_along(name, pts, spacing, side, z_extra=0.0, h=7.5, k=None, mat_glow=None, arm=1.4, skip_first=True):
    """Place lamp posts at a lateral offset `side` (signed metres from centreline) along sampled pts."""
    P = [Vector(p) for p in pts]
    L = arc_lengths(P)
    n = int(L[-1] // spacing)
    for i in range(0 if not skip_first else 1, n + 1):
        s = i * spacing + (spacing * 0.4 if skip_first else 0)
        if s > L[-1] - 0.5:
            break
        # locate
        j = 0
        while j < len(L) - 2 and L[j + 1] < s:
            j += 1
        t = (s - L[j]) / max(1e-6, L[j + 1] - L[j])
        p = P[j].lerp(P[j + 1], t)
        d = P[j + 1] - P[j]; d.z = 0
        if d.length < 1e-6:
            continue
        d.normalize()
        nrm = Vector((d.y, -d.x, 0))
        pos = p + nrm * side
        lamp_post(name + '_%d' % i, pos.x, pos.y, pos.z + z_extra, h, k, mat_glow=mat_glow, arm=arm, dirx=(-1 if side > 0 else 1))


def chinese_roof(name, cx, cy, z_eave, w, d, h, k, lift=1.15, u_repeat=None, v_tile=2.2, sides=40, rings=8,
                 ridge=True, glow_strip=None):
    """Above: a hipped Chinese tile roof with upturned corners, real rooftile PBR, gold ridge ornaments.
    Returns ridge top z."""
    a0, b0 = w / 2, d / 2
    a1 = max(0.7, (w - d) * 0.42 + 0.6); b1 = 0.12
    secs = []; vc = []
    slope = math.hypot(b0, h) + 0.3
    for s in range(rings + 1):
        t = s / rings
        a = a0 * (1 - t) + a1 * t
        b = b0 * (1 - t) + b1 * t
        ring = []
        for j in range(sides):
            th = 2 * math.pi * j / sides
            ct, st = math.cos(th), math.sin(th)
            # superellipse -> rounded rectangle, corners pull out
            px = math.copysign(abs(ct) ** 0.42, ct); py = math.copysign(abs(st) ** 0.42, st)
            corner = (2 * abs(ct * st)) ** 2.0
            z = z_eave + h * (t ** 0.82) + lift * ((1 - t) ** 2.3) * corner
            ring.append((cx + a * px / 0.90, cy + b * py / 0.90, z))
        secs.append(ring)
        vc.append(t * slope / v_tile)
    ur = u_repeat if u_repeat is not None else max(w, d) / 2.2
    roof = loft(name + '_tile', secs, k['rooftile'], u_repeat=ur, v_coords=vc, smooth=True)
    top_z = z_eave + h
    if ridge:
        rl = max(1.0, (w - d) * 0.42 + 1.0)
        box(name + '_ridge', cx, cy, top_z + 0.14, rl, 0.34, 0.44, k['gold'], uvm=0.4)
        for sx in (-1, 1):
            box(name + '_re', cx + sx * (rl / 2 + 0.1), cy, top_z + 0.36, 0.38, 0.42, 0.85, k['gold'], uvm=0.5)
        # upturned ridge ends
        for sx in (-1, 1):
            tube(name + '_re_tip', [(cx + sx * (rl / 2 + 0.18), cy, top_z + 0.72), (cx + sx * (rl / 2 + 0.45), cy, top_z + 0.95), (cx + sx * (rl / 2 + 0.72), cy, top_z + 1.12)], 0.07, k['gold'], sides=5)
    if glow_strip is not None:
        # warm light strip tucked under the front eave
        sweep_strip(name + '_glow', [(cx - (w * 0.43), cy - b0 * 0.80, z_eave - 0.16), (cx, cy - b0 * 0.98, z_eave - 0.16), (cx + (w * 0.43), cy - b0 * 0.80, z_eave - 0.16)],
                    [(-0.07, 0.0), (0.07, 0.0)], glow_strip, u_coords=[0, 1], v_scale=0.2)
        # glowing eave underside front strip (thin box)
        box(name + '_glow2', cx, cy - b0 * 0.92, z_eave - 0.08, w * 0.74, 0.22, 0.14, glow_strip, uvm=1)
    return top_z


# --------------------------------------------------------------------------- finalize
def finalize(name, out_path=None, extra=None):
    """Join PARTS, apply transforms, recentre X/Y + seat z=0, export GLB, report stats."""
    out_path = out_path or os.path.join(OUTDIR, name + '.glb')
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    parts = [o for o in PARTS if o is not None and o.name in bpy.context.scene.objects]
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    obj = bpy.context.view_layer.objects.active
    obj.name = name; obj.data.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.context.view_layer.update()
    mn, mx = _bbox(obj)
    dx = -0.5 * (mn.x + mx.x); dy = -0.5 * (mn.y + mx.y); dz = -mn.z
    for v in obj.data.vertices:
        v.co.x += dx; v.co.y += dy; v.co.z += dz
    obj.data.update()
    bpy.context.view_layer.update()
    mn, mx = _bbox(obj)
    tris = sum(len(p.vertices) - 2 for p in obj.data.polygons)
    # drop unused material slots / orphan template objects
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.export_scene.gltf(filepath=out_path, export_format='GLB', use_selection=True, export_apply=True,
                              export_yup=True, export_texcoords=True, export_normals=True, export_tangents=False,
                              export_materials='EXPORT', export_image_format='AUTO', export_animations=False,
                              export_cameras=False, export_lights=False, export_extras=False)
    rec = dict(name=name, file=os.path.basename(out_path),
               bbox_m=[round(mx.x - mn.x, 2), round(mx.y - mn.y, 2), round(mx.z - mn.z, 2)],
               min=[round(mn.x, 2), round(mn.y, 2), 0.0], max=[round(mx.x, 2), round(mx.y, 2), round(mx.z, 2)],
               tris=int(tris), verts=len(obj.data.vertices), bytes=os.path.getsize(out_path),
               materials=len([m for m in obj.data.materials if m]), note=(extra or ''))
    with open(os.path.join(REPORT, name + '.json'), 'w', encoding='utf-8') as f:
        json.dump(rec, f, ensure_ascii=False, indent=1)
    print('CQ_BUILT ' + json.dumps(rec, ensure_ascii=False))
    return rec
