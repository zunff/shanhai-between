# -*- coding: utf-8 -*-
"""Shared helpers for Chengdu landmark assembly scripts (tools/blender/landmarks/cd_*.py).

Conventions: metric (1 unit = 1 m), front = Blender -Y (= glTF/UE +Y), bottom z = 0,
X/Y centred on the assembled bbox, exported as GLB with embedded JPEG textures.
Run inside Blender:  blender -b --factory-startup -P tools/blender/landmarks/cd_<slug>.py
"""
import bpy, bmesh, os, math, json, random, time
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
MINT = os.path.join(ROOT, 'artifacts', 'm4_pool', 'mint_cd')
MINT_X = os.path.join(ROOT, 'artifacts', 'm4_pool', 'mint_xian')
CITY = os.path.join(ROOT, 'public', 'models', 'city_assets')
SCAN = os.path.join(ROOT, 'public', 'models', 'scanned')
TEX = os.path.join(ROOT, 'artifacts', 'm4_pool', 'tex')
SIGNS = os.path.join(ROOT, 'artifacts', 'm4_pool', 'signs')
OUT = os.path.join(ROOT, 'public', 'models', 'landmarks', 'chengdu')
PREV = os.path.join(OUT, 'previews')
RAW = os.path.join(ROOT, 'artifacts', 'landmarks_cd', 'raw')
os.makedirs(RAW, exist_ok=True)

RNG = random.Random(20261222)


def reset(seed=20261222):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    global RNG
    RNG = random.Random(seed)


# ----------------------------------------------------------------------------------------------
# materials
# ----------------------------------------------------------------------------------------------
def simple_mat(name, color, rough=0.6, metal=0.0, emission=None, em_strength=0.0, spec=0.5):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (color[0], color[1], color[2], 1.0)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if 'Specular IOR Level' in b.inputs:
        b.inputs['Specular IOR Level'].default_value = spec
    if emission is not None:
        b.inputs['Emission Color'].default_value = (emission[0], emission[1], emission[2], 1.0)
        b.inputs['Emission Strength'].default_value = em_strength
    return m


def glow_mat(name, color, strength=6.0, rough=0.4):
    return simple_mat(name, (color[0] * 0.35, color[1] * 0.35, color[2] * 0.35), rough=rough,
                      emission=color, em_strength=strength)


def tex_mat(name, asset, tint=None, normal_strength=1.0, rough_scale=1.0, uv_tile=1.0):
    """PBR material from artifacts/m4_pool/tex/<asset>_{diff,nor,rough}.jpg (CC0 Poly Haven).
    Mesh UVs are expected in tile units (add_mesh(..., tile=<meters per repeat>))."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get('Principled BSDF')

    def img(short, noncolor):
        p = os.path.join(TEX, '%s_%s.jpg' % (asset, short))
        im = bpy.data.images.load(p, check_existing=True)
        im.colorspace_settings.name = 'Non-Color' if noncolor else 'sRGB'
        n = nt.nodes.new('ShaderNodeTexImage')
        n.image = im
        n.interpolation = 'Linear'
        return n

    td = img('diff', False)
    if tint is not None:
        mix = nt.nodes.new('ShaderNodeMixRGB')
        mix.blend_type = 'MULTIPLY'
        mix.inputs[0].default_value = 1.0
        nt.links.new(td.outputs['Color'], mix.inputs[1])
        mix.inputs[2].default_value = (tint[0], tint[1], tint[2], 1.0)
        nt.links.new(mix.outputs['Color'], b.inputs['Base Color'])
    else:
        nt.links.new(td.outputs['Color'], b.inputs['Base Color'])
    tn = img('nor', True)
    nm = nt.nodes.new('ShaderNodeNormalMap')
    nm.inputs['Strength'].default_value = normal_strength
    nt.links.new(tn.outputs['Color'], nm.inputs['Color'])
    nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
    tr = img('rough', True)
    if rough_scale != 1.0:
        mm = nt.nodes.new('ShaderNodeMath')
        mm.operation = 'MULTIPLY'
        mm.inputs[1].default_value = rough_scale
        nt.links.new(tr.outputs['Color'], mm.inputs[0])
        nt.links.new(mm.outputs['Value'], b.inputs['Roughness'])
    else:
        nt.links.new(tr.outputs['Color'], b.inputs['Roughness'])
    return m


def sign_mat(name, key, emission=2.2, base=0.55):
    """Sign / plaque material from artifacts/m4_pool/signs/<key>.png (UV 0..1)."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    p = os.path.join(SIGNS, key + '.png')
    if not os.path.exists(p):
        print('WARN missing sign', p)
        return simple_mat('MissingSign', (0.3, 0.1, 0.1), rough=0.5)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get('Principled BSDF')
    im = bpy.data.images.load(p, check_existing=True)
    n = nt.nodes.new('ShaderNodeTexImage')
    n.image = im
    n.extension = 'EXTEND'
    nt.links.new(n.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.45
    if emission > 0:
        nt.links.new(n.outputs['Color'], b.inputs['Emission Color'])
        b.inputs['Emission Strength'].default_value = emission
    return m


# ----------------------------------------------------------------------------------------------
# asset import / instancing
# ----------------------------------------------------------------------------------------------
class Asset:
    """Imported GLB normalized to: baked transform, bottom-centre pivot, metric, unlinked template."""

    def __init__(self, path, decimate=None, name=None, smooth=False):
        if not os.path.exists(path):
            raise FileNotFoundError(path)
        before = set(bpy.context.scene.objects)
        bpy.ops.import_scene.gltf(filepath=path)
        objs = [o for o in bpy.context.scene.objects if o not in before and o.type == 'MESH']
        if not objs:
            raise RuntimeError('no mesh in ' + path)
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        if len(objs) > 1:
            bpy.ops.object.join()
        o = bpy.context.view_layer.objects.active
        o.select_set(False)
        self.obj = o
        o.name = name or os.path.splitext(os.path.basename(path))[0]
        me = o.data
        me.transform(o.matrix_world)
        o.matrix_world = Matrix.Identity(4)
        if decimate and decimate < 1.0:
            md = o.modifiers.new('dec', 'DECIMATE')
            md.decimate_type = 'COLLAPSE'
            md.ratio = decimate
            md.use_collapse_triangulate = True
            bpy.ops.object.select_all(action='DESELECT')
            o.select_set(True)
            bpy.context.view_layer.objects.active = o
            bpy.ops.object.modifier_apply(modifier=md.name)
            o.select_set(False)
        if smooth:
            for p in me.polygons:
                p.use_smooth = True
        xs = [v.co.x for v in me.vertices]
        ys = [v.co.y for v in me.vertices]
        zs = [v.co.z for v in me.vertices]
        cx = (min(xs) + max(xs)) * 0.5
        cy = (min(ys) + max(ys)) * 0.5
        me.transform(Matrix.Translation((-cx, -cy, -min(zs))))
        self.w = max(xs) - min(xs)
        self.d = max(ys) - min(ys)
        self.h = max(zs) - min(zs)
        self.tris = sum(len(p.vertices) - 2 for p in me.polygons)
        # keep material double sided (scanned/foliage)
        # unlink template from scene so it is never exported/rendered
        bpy.context.scene.collection.objects.unlink(o)


_ASSETS = {}


def A(key, path=None, decimate=None, smooth=False):
    """Cached Asset loader: A('panda') -> artifacts/m4_pool/mint_cd/giant-panda.glb etc."""
    ck = (key, decimate)
    if ck not in _ASSETS:
        if path is None:
            for base in (MINT, MINT_X, CITY, SCAN):
                p = os.path.join(base, key + '.glb')
                if os.path.exists(p):
                    path = p
                    break
        _ASSETS[ck] = Asset(path, decimate=decimate, name=key, smooth=smooth)
    return _ASSETS[ck]


def clone(asset, x=0.0, y=0.0, z=0.0, rotz=0.0, s=None, sx=None, sy=None, sz=None,
          target_h=None, target_w=None, target_d=None, target_len=None, rotx=0.0, roty=0.0, name=None):
    """Instance an Asset at (x, y, z) with rotation (deg) and scale (uniform or per-axis / fitted)."""
    if s is None:
        s = 1.0
    if target_h is not None:
        s = target_h / asset.h
    elif target_len is not None:
        s = target_len / max(asset.w, asset.d)
    elif target_w is not None:
        s = target_w / asset.w
    elif target_d is not None:
        s = target_d / asset.d
    fx = sx if sx is not None else s
    fy = sy if sy is not None else s
    fz = sz if sz is not None else s
    c = asset.obj.copy()
    c.data = asset.obj.data
    c.name = name or (asset.obj.name + '_i')
    bpy.context.scene.collection.objects.link(c)
    R = Matrix.Rotation(math.radians(rotz), 4, 'Z')
    if rotx:
        R = R @ Matrix.Rotation(math.radians(rotx), 4, 'X')
    if roty:
        R = R @ Matrix.Rotation(math.radians(roty), 4, 'Y')
    c.matrix_world = Matrix.Translation((x, y, z)) @ R @ Matrix.Diagonal((fx, fy, fz, 1.0))
    return c


# ----------------------------------------------------------------------------------------------
# procedural structures (roads / paving / plinths / railings / lanterns / signs / water) with PBR
# ----------------------------------------------------------------------------------------------
def add_mesh(name, verts, faces, mat=None, uv=None, tile=1.0, smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    if mat is not None:
        me.materials.append(mat)
    uvl = me.uv_layers.new(name='UVMap')
    if uv is not None:
        for li, u in enumerate(uv):
            uvl.data[li].uv = u
    else:
        for poly in me.polygons:
            n = poly.normal
            ax = max(range(3), key=lambda i: abs(n[i]))
            for li in poly.loop_indices:
                co = me.vertices[me.loops[li].vertex_index].co
                if ax == 0:
                    u, v = co.y, co.z
                elif ax == 1:
                    u, v = co.x, co.z
                else:
                    u, v = co.x, co.y
                uvl.data[li].uv = (u / tile, v / tile)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def box(name, x0, x1, y0, y1, z0, z1, mat, tile=1.0, bottom=False):
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
         (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    f = [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    if bottom:
        f.append((0, 3, 2, 1))
    return add_mesh(name, v, f, mat, tile=tile)


def plane(name, x0, x1, y0, y1, z, mat, tile=1.0, uv_shift=(0.0, 0.0)):
    v = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
    uv = [((x0 + uv_shift[0]) / tile, (y0 + uv_shift[1]) / tile), ((x1 + uv_shift[0]) / tile, (y0 + uv_shift[1]) / tile),
          ((x1 + uv_shift[0]) / tile, (y1 + uv_shift[1]) / tile), ((x0 + uv_shift[0]) / tile, (y1 + uv_shift[1]) / tile)]
    return add_mesh(name, v, [(0, 1, 2, 3)], mat, uv=uv)


def sign_quad(name, key, x, y, z, w, h, rotz=0.0, emission=2.2, base=0.55, name_mat=None, double=False, tilt=0.0):
    """Vertical sign plane (UV 0..1) centred at (x, z), facing -Y by default; rotz rotates about Z around centre."""
    mat = sign_mat(name_mat or ('Sign_' + key), key, emission=emission, base=base)
    hw, hh = w * 0.5, h * 0.5
    loc = [(-hw, 0, -hh), (hw, 0, -hh), (hw, 0, hh), (-hw, 0, hh)]
    R = Matrix.Rotation(math.radians(rotz), 3, 'Z')
    if tilt:
        R = R @ Matrix.Rotation(math.radians(tilt), 3, 'X')
    vs = [tuple(R @ Vector(p) + Vector((x, y, z))) for p in loc]
    uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
    ob = add_mesh(name, vs, [(0, 1, 2, 3)], mat, uv=uv)
    if double:
        # back face (mirrored UV so it reads from behind too)
        vs2 = [tuple(R @ Vector(p) + Vector((x, y, z + 0.012))) for p in [(-hw, 0, -hh), (hw, 0, -hh), (hw, 0, hh), (-hw, 0, hh)]]
        b = add_mesh(name + '_back', vs2, [(3, 2, 1, 0)], mat, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
        return [ob, b]
    return ob


def sign_box(name, key, x, y, z, w, h, depth=0.12, rotz=0.0, emission=2.2, frame_mat=None, frame_pad=0.06, name_mat=None):
    """Sign board (procedural box with dark frame + textured front facing -Y), centred at (x, y_front, z)."""
    frame = frame_mat or simple_mat('Mat_SignFrame', (0.07, 0.045, 0.028), rough=0.6)
    R = Matrix.Rotation(math.radians(rotz), 4, 'Z')

    def W(dx, dy, dz):
        p = R @ Vector((dx, dy, dz)) + Vector((x, y, z))
        return (p.x, p.y, p.z)

    # frame box (behind the face)
    hw, hh = w * 0.5 + frame_pad, h * 0.5 + frame_pad
    vs = [W(-hw, 0.0, -hh), W(hw, 0.0, -hh), W(hw, depth, -hh), W(-hw, depth, -hh),
          W(-hw, 0.0, hh), W(hw, 0.0, hh), W(hw, depth, hh), W(-hw, depth, hh)]
    f = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (0, 3, 2, 1)]
    add_mesh(name + '_frame', vs, f, frame, tile=1.0)
    mat = sign_mat(name_mat or ('Sign_' + key), key, emission=emission)
    loc = [(-w * 0.5, -0.006, -h * 0.5), (w * 0.5, -0.006, -h * 0.5), (w * 0.5, -0.006, h * 0.5), (-w * 0.5, -0.006, h * 0.5)]
    vs2 = [W(*p) for p in loc]
    return add_mesh(name, vs2, [(0, 1, 2, 3)], mat, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])


def cylinder(name, x, y, z0, z1, r0, r1=None, mat=None, seg=12, tile=1.0, caps=True, roty=0.0, rotx=0.0, sx=1.0, sy=1.0):
    """Vertical (or rotated) tapered cylinder around (x, y); UVs in metres/tile."""
    if r1 is None:
        r1 = r0
    vs = []
    for zz, rr in ((z0, r0), (z1, r1)):
        for i in range(seg):
            a = 2 * math.pi * i / seg
            vs.append((math.cos(a) * rr, math.sin(a) * rr, zz))
    faces = []
    for i in range(seg):
        j = (i + 1) % seg
        faces.append((i, j, seg + j, seg + i))
    if caps:
        faces.append(tuple(reversed(range(seg))))
        faces.append(tuple(range(seg, 2 * seg)))
    if rotx or roty:
        R = Matrix.Rotation(math.radians(roty), 4, 'Y') @ Matrix.Rotation(math.radians(rotx), 4, 'X')
        vs = [tuple(R @ Vector(v)) for v in vs]
    vs = [(v[0] * sx + x, v[1] * sy + y, v[2]) for v in vs]
    # uv: u around circumference, v along z, both in tile units
    uv = []
    for fi, f in enumerate(faces):
        if fi < seg:
            i = fi
            for vi, (u, vv) in zip(f, [(i / seg, 0.0), ((i + 1) / seg, 0.0), ((i + 1) / seg, (z1 - z0)), (i / seg, (z1 - z0))]):
                uv.append((u, vv / tile))
        else:
            uv += [(0.0, 0.0), (0.0, 0.0), (0.0, 0.0), (0.0, 0.0), (0.0, 0.0), (0.0, 0.0), (0.0, 0.0), (0.0, 0.0)] if seg != 3 else []
    uv = []
    for fi, f in enumerate(faces):
        if fi < seg:
            i = fi
            uv += [(i / seg, 0.0), ((i + 1) / seg, 0.0), ((i + 1) / seg, (z1 - z0) / tile), (i / seg, (z1 - z0) / tile)]
        elif fi == seg:
            uv += [(0.0, 0.0)] * seg
        else:
            uv += [(0.5, 0.5)] * seg
    return add_mesh(name, vs, faces, mat, uv=uv, smooth=True)


def sphere(name, x, y, z, r, mat, seg=12, rings=8, sx=1.0, sy=1.0, sz=1.0):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    vs = [((v.co.x * sx) + x, (v.co.y * sy) + y, (v.co.z * sz) + z) for v in me.vertices]
    for i, v in enumerate(me.vertices):
        v.co = Vector(vs[i])
    if mat is not None:
        me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def lantern(x, y, z, r=0.26, tassel=True, cap_mat=None, glow=None, name='Lantern'):
    """Low-poly glowing red lantern (emissive ellipsoid + gold caps + optional tassel) - procedural prop."""
    gm = glow or glow_mat('Mat_LanternGlow', (1.0, 0.20, 0.06), 5.0, rough=0.35)
    cm = cap_mat or simple_mat('Mat_LanternCap', (0.36, 0.22, 0.06), rough=0.45, metal=0.6)
    sphere(name + '_body', x, y, z, r, gm, seg=12, rings=8, sz=1.15)
    cylinder(name + '_capT', x, y, z + r * 1.08, z + r * 1.24, r * 0.34, r * 0.24, cm, seg=10, caps=True)
    cylinder(name + '_capB', x, y, z - r * 1.24, z - r * 1.08, r * 0.24, r * 0.34, cm, seg=10, caps=True)
    if tassel:
        cylinder(name + '_tas', x, y, z - r * 1.9, z - r * 1.24, 0.025, 0.04, simple_mat('Mat_Tassel', (0.72, 0.10, 0.05), rough=0.7), seg=6, caps=False)


def string_lights(name, p0, p1, n=12, sag=0.5, color=(1.0, 0.72, 0.38), strength=7.0, r=0.055, wire=True):
    """Catenary-ish light string between two 3D points p0, p1 (Blender coords); small emissive bulbs."""
    gm = glow_mat(name + '_glow', color, strength, rough=0.4)
    wm = simple_mat('Mat_Wire', (0.03, 0.03, 0.03), rough=0.6)
    p0 = Vector(p0)
    p1 = Vector(p1)
    pts = []
    for i in range(n):
        t = i / (n - 1)
        p = p0.lerp(p1, t)
        p.z -= sag * 4 * t * (1 - t)
        pts.append(p)
    for i in range(n):
        sphere('%s_b%d' % (name, i), pts[i].x, pts[i].y, pts[i].z, r, gm, seg=8, rings=5)
    if wire:
        for i in range(n - 1):
            a, b = pts[i], pts[i + 1]
            mid = (a + b) * 0.5
            ln = (b - a).length
            ob = cylinder('%s_w%d' % (name, i), 0, 0, -ln * 0.5, ln * 0.5, 0.008, 0.008, wm, seg=4, caps=False)
            # orient local Z along (b-a)
            d = (b - a).normalized()
            q = Vector((0, 0, 1)).rotation_difference(d)
            ob.matrix_world = Matrix.Translation(mid) @ q.to_matrix().to_4x4()


def water_plane(name, x0, x1, y0, y1, z, color=(0.012, 0.04, 0.055), rough=0.06):
    m = simple_mat('Mat_Water_' + name, color, rough=rough, metal=0.0, spec=0.9)
    nt = m.node_tree
    b = nt.nodes.get('Principled BSDF')
    if not b.inputs['Normal'].is_linked:
        tc = nt.nodes.new('ShaderNodeTexCoord')
        mp = nt.nodes.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (1.6, 1.6, 1.6)
        nz = nt.nodes.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = 9.0
        nz.inputs['Detail'].default_value = 3.0
        nz.inputs['Roughness'].default_value = 0.55
        bp = nt.nodes.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value = 0.12
        bp.inputs['Distance'].default_value = 0.08
        nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
        nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
        nt.links.new(nz.outputs['Fac'], bp.inputs['Height'])
        nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return plane(name, x0, x1, y0, y1, z, m, tile=1.0)


def pool_water(name, x, y, z, r, color=(0.012, 0.04, 0.055), rough=0.06, seg=24):
    """Round water surface (procedural ring/pond) with reflective water material."""
    m = simple_mat('Mat_Water_' + name, color, rough=rough, metal=0.0, spec=0.9)
    vs = [(x, y, z)] + [(x + math.cos(2 * math.pi * i / seg) * r, y + math.sin(2 * math.pi * i / seg) * r, z) for i in range(seg)]
    fs = [(0, 1 + i, 1 + (i + 1) % seg) for i in range(seg)]
    return add_mesh(name, vs, fs, m, tile=2.0)


# ----------------------------------------------------------------------------------------------
# placement helpers
# ----------------------------------------------------------------------------------------------
def objs_bbox(objs):
    mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
    for o in objs:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            for i in range(3):
                mn[i] = min(mn[i], w[i]); mx[i] = max(mx[i], w[i])
    return mn, mx


def place_front(asset, x, front_y, z=0.0, target_h=None, target_w=None, s=None, rotz=0.0, name=None, depth_off=0.0):
    """Place an asset so its (possibly rotated) bbox front-most face sits at front_y, X-centred at x, bottom at z."""
    if s is None:
        s = target_h / asset.h if target_h is not None else (target_w / asset.w if target_w is not None else 1.0)
    c = clone(asset, x, 0.0, z, rotz=rotz, s=s, name=name)
    mn, mx = objs_bbox([c])
    c.matrix_world = Matrix.Translation((x - (mn.x + mx.x) * 0.5, (front_y + depth_off) - mn.y, z - mn.z)) @ c.matrix_world
    return c


def place_center(asset, x, y, z=0.0, target_h=None, target_w=None, target_len=None, s=None, rotz=0.0, name=None,
                 sx=None, sy=None, sz=None, rotx=0.0, roty=0.0):
    """Place an asset with X/Y bbox centre at (x, y) and bottom at z."""
    c = clone(asset, 0.0, 0.0, 0.0, rotz=rotz, s=s, sx=sx, sy=sy, sz=sz, target_h=target_h, target_w=target_w,
              target_len=target_len, name=name, rotx=rotx, roty=roty)
    mn, mx = objs_bbox([c])
    c.matrix_world = Matrix.Translation((x - (mn.x + mx.x) * 0.5, y - (mn.y + mx.y) * 0.5, z - mn.z)) @ c.matrix_world
    return c


# ----------------------------------------------------------------------------------------------
# finish / export
# ----------------------------------------------------------------------------------------------
def scene_stats():
    objs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    tris_u = 0
    tris_i = 0
    seen = set()
    for o in objs:
        me = o.data
        nt = sum(len(p.vertices) - 2 for p in me.polygons)
        tris_i += nt
        if me.name not in seen:
            seen.add(me.name)
            tris_u += nt
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            for i in range(3):
                mn[i] = min(mn[i], w[i])
                mx[i] = max(mx[i], w[i])
    return {'objects': len(objs), 'unique_meshes': len(seen), 'tris_unique': tris_u, 'tris_instanced': tris_i,
            'bbox_min': [round(v, 3) for v in mn], 'bbox_max': [round(v, 3) for v in mx],
            'dims': [round(mx[i] - mn[i], 3) for i in range(3)]}


def finish(slug, center=True, z0=0.0, log=True):
    """Center assembled scene on X/Y (optional, req: X/Y centred), ground at z0, export raw GLB + stats."""
    objs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    if center:
        mn = Vector((1e9, 1e9, 1e9))
        mx = Vector((-1e9, -1e9, -1e9))
        for o in objs:
            for c in o.bound_box:
                w = o.matrix_world @ Vector(c)
                for i in range(3):
                    mn[i] = min(mn[i], w[i])
                    mx[i] = max(mx[i], w[i])
        dx = -(mn.x + mx.x) * 0.5
        dy = -(mn.y + mx.y) * 0.5
        dz = z0 - mn.z
        M = Matrix.Translation((dx, dy, dz))
        for o in objs:
            o.matrix_world = M @ o.matrix_world
    bpy.context.view_layer.update()
    st = scene_stats()
    os.makedirs(RAW, exist_ok=True)
    raw = os.path.join(RAW, slug + '_raw.glb')
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.export_scene.gltf(filepath=raw, export_format='GLB', use_selection=False, export_apply=True,
                              export_yup=True, export_texcoords=True, export_normals=True,
                              export_materials='EXPORT', export_image_format='JPEG', export_jpeg_quality=86,
                              export_cameras=False, export_lights=False, export_extras=False, export_animations=False)
    st['raw_bytes'] = os.path.getsize(raw)
    with open(os.path.join(RAW, slug + '_build.json'), 'w', encoding='utf-8') as f:
        json.dump(st, f, ensure_ascii=False, indent=1)
    print('FINISH', slug, json.dumps(st))
    return st
