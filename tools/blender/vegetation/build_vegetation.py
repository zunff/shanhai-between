"""
build_vegetation.py — Jiangnan vegetation pack for 《山海之间》 (Blender 4.5 LTS, headless)

Run:
    "C:\\Program Files\\Blender Foundation\\Blender 4.5\\blender.exe" --background --factory-startup --python tools/blender/vegetation/build_vegetation.py -- [--only pine,maple] [--no-patch]

Outputs:
    public/models/vegetation/<species>.glb      (12 species, textures embedded)
    tools/blender/vegetation/build_stats.json    (tris / verts / cards / bbox / size)

Conventions:
    * Blender Z-up, metres. Origin = ground centre of the plant (z = 0 at the base).
    * glTF exported Y-up: glTF x = Blender x, glTF y = Blender z, glTF z = -Blender y.
    * Materials: Principled BSDF. Foliage uses RGBA leaf-cluster atlases: Image.Alpha -> Math(GREATER_THAN, cutoff) -> Alpha
      so the glTF exporter detects alphaMode MASK; patch_glb() additionally enforces alphaMode=MASK, alphaCutoff and
      doubleSided=true in the final JSON so the result does not depend on exporter heuristics.
    * Foliage is made of curved / folded alpha-mask leaf-cluster cards (real geometry, multi-tri) arranged in 3D
      around real trunks / limbs / twigs; no billboard-only trees.
"""
import bpy
import bmesh
import math
import os
import sys
import json
import time
import random
import struct
from math import pi, sin, cos, sqrt, radians, atan2, exp
from mathutils import Vector, Matrix, Quaternion
from mathutils import noise as mnoise

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))  # project root (HERE = tools/blender/vegetation)
TEX_DIR = os.path.join(HERE, "textures")
OUT_DIR = os.path.join(ROOT, "public", "models", "vegetation")
STATS_PATH = os.path.join(HERE, "build_stats.json")
os.makedirs(OUT_DIR, exist_ok=True)

ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ONLY = None
if "--only" in ARGV:
    ONLY = ARGV[ARGV.index("--only") + 1].split(",")
NO_PATCH = "--no-patch" in ARGV


# ============================================================================
#  math helpers
# ============================================================================
def clamp(x, a, b):
    return a if x < a else (b if x > b else x)


def lerp(a, b, t):
    return a + (b - a) * t


def smooth01(t):
    t = clamp(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def interp_keys(keys, t):
    if t <= keys[0][0]:
        return keys[0][1]
    for i in range(len(keys) - 1):
        t0, v0 = keys[i]
        t1, v1 = keys[i + 1]
        if t <= t1:
            f = (t - t0) / (t1 - t0 + 1e-9)
            return v0 + (v1 - v0) * f
    return keys[-1][1]


def taper(r0, r1, n, p=0.9):
    return [r1 + (r0 - r1) * (1.0 - i / (n - 1)) ** p for i in range(n)]


def path_cum(pts):
    cum = [0.0]
    for i in range(1, len(pts)):
        cum.append(cum[-1] + (pts[i] - pts[i - 1]).length)
    return cum


def sample_path(pts, t):
    """sample polyline by arc-length fraction t in [0,1]; returns (point, tangent)."""
    cum = path_cum(pts)
    total = cum[-1]
    target = total * clamp(t, 0.0, 1.0)
    for i in range(len(pts) - 1):
        if cum[i + 1] >= target or i == len(pts) - 2:
            seg = cum[i + 1] - cum[i] + 1e-9
            f = clamp((target - cum[i]) / seg, 0.0, 1.0)
            p = pts[i].lerp(pts[i + 1], f)
            dv = pts[i + 1] - pts[i]
            tg = dv.normalized() if dv.length > 1e-9 else Vector((0, 0, 1))
            return p, tg
    return pts[-1], Vector((0, 0, 1))


def grow(start, az, elev_keys, length, segs, wiggle=0.0, rng=None, az_drift=0.0):
    """integrate a branch: az = azimuth (rad), elev_keys = [(t, degrees), ...]."""
    pts = [Vector(start)]
    for i in range(segs):
        tm = (i + 0.5) / segs
        e = radians(interp_keys(elev_keys, tm))
        a = az + az_drift * tm
        d = Vector((cos(a) * cos(e), sin(a) * cos(e), sin(e)))
        if wiggle and rng is not None:
            d += Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * wiggle
            d.normalize()
        pts.append(pts[-1] + d * (length / segs))
    return pts


def catmull(P, n):
    P = [Vector(p) for p in P]
    m = len(P) - 1
    out = []
    for i in range(n + 1):
        u = i / n * m
        k = min(int(u), m - 1)
        t = u - k
        p0 = P[max(0, k - 1)]
        p1 = P[k]
        p2 = P[k + 1]
        p3 = P[min(m, k + 2)]
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t * t * t))
    return out


def basis_from_normal(n, roll=0.0):
    """returns (right, up) with right x up = n; up is a roll-rotated in-plane direction."""
    n = Vector(n).normalized()
    ref = Vector((0, 0, 1)) if abs(n.z) < 0.92 else Vector((1, 0, 0))
    up0 = ref - n * ref.dot(n)
    if up0.length < 1e-5:
        up0 = Vector((1, 0, 0)) - n * n.x
    up0.normalize()
    up = Matrix.Rotation(roll, 3, n) @ up0
    right = up.cross(n).normalized()
    return right, up


def canopy_normal(pos, center, rng, radial_w=0.58, up_bias=0.16, zscale=0.8):
    rad = Vector(pos) - Vector(center)
    rad.z *= zscale
    if rad.length < 1e-4:
        rad = Vector((0, 0, 1))
    rad.normalize()
    r = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)))
    if r.length < 1e-4:
        r = Vector((0, 0, 1))
    r.normalize()
    n = rad * radial_w + r * (1.0 - radial_w) + Vector((0, 0, up_bias))
    return n.normalized()


# ============================================================================
#  MeshBuilder
# ============================================================================
class MB:
    def __init__(self):
        self.verts = []
        self.faces = []
        self.loop_uv = []   # flat per-face list of (u, v)
        self.mats = []
        self.smooth = []
        self.tris = 0
        self.cards = 0
        self.tubes = 0

    def add_face(self, idx, uvs, mat=0, smooth=True):
        self.faces.append(tuple(idx))
        self.loop_uv.append(uvs)
        self.mats.append(mat)
        self.smooth.append(smooth)
        self.tris += len(idx) - 2

    def build(self, name, materials):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.verts, [], self.faces)
        me.update()
        uv = me.uv_layers.new(name="UVMap")
        flat = []
        for uvs in self.loop_uv:
            for (a, b) in uvs:
                flat.append(a)
                flat.append(b)
        uv.data.foreach_set("uv", flat)
        me.polygons.foreach_set("material_index", self.mats)
        me.polygons.foreach_set("use_smooth", self.smooth)
        for m in materials:
            me.materials.append(m)
        me.validate(clean_customdata=False)
        me.update()
        return me


def add_tube(mb, pts, radii, sides=6, mat=0, u_tiles=1.0, v_scale=1.0, v_off=0.0, cap_end=True, cap_start=False,
             tip_len=0.0, lobe=0.0, lobe_n=3, lobe_phase=0.0, twist=0.0, v_list=None, u_off=0.0, smooth=True):
    """swept tube along polyline. u wraps 0..u_tiles around, v along length (or explicit v_list)."""
    pts = [Vector(p) for p in pts]
    n = len(pts)
    tangents = []
    for i in range(n):
        if i == 0:
            t = pts[1] - pts[0]
        elif i == n - 1:
            t = pts[-1] - pts[-2]
        else:
            t = pts[i + 1] - pts[i - 1]
        if t.length < 1e-9:
            t = Vector((0, 0, 1))
        tangents.append(t.normalized())
    t0 = tangents[0]
    ref = Vector((0, 0, 1)) if abs(t0.z) < 0.85 else Vector((1, 0, 0))
    nrm = (ref - t0 * ref.dot(t0)).normalized()
    frames = []
    for i in range(n):
        if i > 0:
            q = tangents[i - 1].rotation_difference(tangents[i])
            nrm = q @ nrm
            nrm = (nrm - tangents[i] * nrm.dot(tangents[i]))
            if nrm.length < 1e-6:
                ref2 = Vector((0, 0, 1)) if abs(tangents[i].z) < 0.85 else Vector((1, 0, 0))
                nrm = ref2 - tangents[i] * ref2.dot(tangents[i])
            nrm.normalize()
        b = tangents[i].cross(nrm).normalized()
        frames.append((nrm.copy(), b))
    base = len(mb.verts)
    vcum = 0.0
    vs = []
    for i in range(n):
        if i > 0:
            vcum += (pts[i] - pts[i - 1]).length
        vs.append(v_list[i] if v_list is not None else v_off + vcum / v_scale)
        N, B = frames[i]
        r = radii[i]
        for j in range(sides):
            a = 2 * pi * j / sides + twist * vcum
            rr = r * (1.0 + lobe * cos(lobe_n * a + lobe_phase + vcum * 0.9))
            mb.verts.append(pts[i] + N * (cos(a) * rr) + B * (sin(a) * rr))
    for i in range(n - 1):
        for j in range(sides):
            j2 = (j + 1) % sides
            a0 = base + i * sides + j
            a1 = base + i * sides + j2
            b1 = base + (i + 1) * sides + j2
            b0 = base + (i + 1) * sides + j
            u0 = u_off + u_tiles * j / sides
            u1 = u_off + u_tiles * (j + 1) / sides
            mb.add_face([a0, a1, b1, b0], [(u0, vs[i]), (u1, vs[i]), (u1, vs[i + 1]), (u0, vs[i + 1])], mat=mat, smooth=smooth)
    if cap_end:
        tip = pts[-1] + tangents[-1] * (radii[-1] * 1.7 + tip_len)
        ti = len(mb.verts)
        mb.verts.append(tip)
        vt = vs[-1] + 0.05
        for j in range(sides):
            j2 = (j + 1) % sides
            a0 = base + (n - 1) * sides + j
            a1 = base + (n - 1) * sides + j2
            u0 = u_off + u_tiles * j / sides
            u1 = u_off + u_tiles * (j + 1) / sides
            mb.add_face([a0, a1, ti], [(u0, vs[-1]), (u1, vs[-1]), ((u0 + u1) * 0.5, vt)], mat=mat, smooth=smooth)
    if cap_start:
        center = pts[0] - tangents[0] * radii[0] * 0.5
        ci = len(mb.verts)
        mb.verts.append(center)
        for j in range(sides):
            j2 = (j + 1) % sides
            a0 = base + j
            a1 = base + j2
            u0 = u_off + u_tiles * j / sides
            u1 = u_off + u_tiles * (j + 1) / sides
            mb.add_face([a1, a0, ci], [(u1, vs[0]), (u0, vs[0]), ((u0 + u1) * 0.5, vs[0] - 0.05)], mat=mat, smooth=smooth)
    mb.tubes += 1


def add_card(mb, center, right, up, w, h, cell, mat=1, cols=2, rows=2, cup=0.0, arch=0.0, sway=0.0, sway_phase=0.0,
             sway_freq=1.7):
    """curved / folded alpha-mask card. normal = right x up. cell = (u0, v_bottom, u1, v_top).
    cols/rows = number of quads across/along; tris = 2*cols*rows."""
    center = Vector(center)
    right = Vector(right).normalized()
    up = Vector(up).normalized()
    nrm = right.cross(up).normalized()
    base = len(mb.verts)
    u0, v0, u1, v1 = cell
    for r in range(rows + 1):
        b = r / rows
        bo = b - 0.5
        for c in range(cols + 1):
            a = c / cols
            ao = a - 0.5
            off = nrm * (cup * (4 * ao * ao - 0.3333) * w + arch * (4 * bo * bo - 0.3333) * h)
            lat = right * (sway * h * sin(pi * b * sway_freq + sway_phase))
            mb.verts.append(center + right * (ao * w) + up * (bo * h) + off + lat)
    for r in range(rows):
        b0 = r / rows
        b1 = (r + 1) / rows
        for c in range(cols):
            a0 = c / cols
            a1 = (c + 1) / cols
            i00 = base + r * (cols + 1) + c
            i10 = i00 + 1
            i01 = i00 + (cols + 1)
            i11 = i01 + 1
            uv = lambda a, b: (u0 + a * (u1 - u0), v0 + b * (v1 - v0))
            mb.add_face([i00, i10, i11, i01], [uv(a0, b0), uv(a1, b0), uv(a1, b1), uv(a0, b1)], mat=mat, smooth=True)
    mb.cards += 1


def leaf_card(mb, rng, pos, normal, w, h, cell, mat=1, cols=2, rows=2, cup=(-0.12, 0.10), arch=(-0.12, 0.10), roll=None):
    roll = rng.uniform(0, 2 * pi) if roll is None else roll
    right, up = basis_from_normal(normal, roll)
    add_card(mb, pos, right, up, w, h, cell, mat=mat, cols=cols, rows=rows, cup=rng.uniform(*cup), arch=rng.uniform(*arch))


class Atlas:
    def __init__(self, ncols, nrows, px_w=1024, px_h=1024):
        self.ncols = ncols
        self.nrows = nrows
        self.px_w = px_w
        self.px_h = px_h

    def cell(self, idx):
        col = idx % self.ncols
        row = idx // self.ncols
        u0 = col / self.ncols
        u1 = (col + 1) / self.ncols
        vtop = 1.0 - row / self.nrows
        vbot = 1.0 - (row + 1) / self.nrows
        return (u0, vbot, u1, vtop)


def add_trunk(mb, ctrl, r_base, r_tip, rings=20, sides=8, p=0.85, flare=0.5, flare_len=0.5, mat=0, u_tiles=2.0,
              v_scale=1.15, lobe=0.03, lobe_n=3, rng=None, taper_p=0.9, tip_len=0.06, cap_end=True):
    pts = catmull(ctrl, rings)
    total = sum((pts[i] - pts[i - 1]).length for i in range(1, len(pts)))
    radii = []
    for i in range(len(pts)):
        t = i / (len(pts) - 1)
        r = r_tip + (r_base - r_tip) * (1.0 - t) ** taper_p
        r *= 1.0 + flare * exp(-(t * total) / flare_len)
        radii.append(r)
    lp = rng.uniform(0, 6.28) if rng is not None else 0.0
    add_tube(mb, pts, radii, sides=sides, mat=mat, u_tiles=u_tiles, v_scale=v_scale, cap_end=cap_end, cap_start=False,
             tip_len=tip_len, lobe=lobe, lobe_n=lobe_n, lobe_phase=lp)
    return pts, radii, total


def add_roots(mb, rng, count=5, length=(0.7, 1.2), r0=0.085, mat=0, sides=5, start_r=0.14, start_z=0.30):
    for k in range(count):
        az = 2 * pi * k / count + rng.uniform(-0.45, 0.45)
        L = rng.uniform(*length)
        pts = []
        radii = []
        nseg = 6
        for i in range(nseg + 1):
            t = i / nseg
            rr = start_r * (1 - t) + (start_r + L) * t
            zz = start_z * (1 - t) ** 2.3 + 0.032 + 0.05 * sin(pi * t) * (1 - t)
            wob = 0.10 * sin(t * 3.1 + az * 2.0) * t
            pts.append(Vector((cos(az) * rr - sin(az) * wob, sin(az) * rr + cos(az) * wob, zz)))
            radii.append(0.016 + r0 * (1 - t) ** 1.3)
        add_tube(mb, pts, radii, sides=sides, mat=mat, u_tiles=1.0, v_scale=1.0, cap_end=True, tip_len=0.03, lobe=0.06, lobe_n=3)
    # a low root collar skirt to hide the trunk/ground seam
    # (trunk flare already reaches below z=0)


# ============================================================================
#  materials
# ============================================================================
def _load_img(fname):
    path = os.path.join(TEX_DIR, fname)
    img = bpy.data.images.load(path, check_existing=True)
    try:
        img.colorspace_settings.name = 'sRGB'
    except Exception:
        pass
    try:
        img.pack()
    except Exception as e:
        print("  [warn] pack failed", fname, e)
    return img


def new_leaf_mat(name, tex_file, cutoff=0.42, rough=0.62, spec=0.30):
    img = _load_img(tex_file)
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = 'Linear'
    tex.extension = 'REPEAT'
    tex.location = (-460, 220)
    nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    gt = nt.nodes.new("ShaderNodeMath")
    gt.operation = 'GREATER_THAN'
    gt.inputs[1].default_value = cutoff
    gt.location = (-160, -80)
    nt.links.new(tex.outputs['Alpha'], gt.inputs[0])
    nt.links.new(gt.outputs[0], bsdf.inputs['Alpha'])
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Specular IOR Level'].default_value = spec
    bsdf.inputs['Metallic'].default_value = 0.0
    mat.use_backface_culling = False
    try:
        mat.blend_method = 'CLIP'
    except Exception:
        pass
    try:
        mat.alpha_threshold = cutoff
    except Exception:
        pass
    try:
        mat.use_transparent_shadow = True
    except Exception:
        pass
    mat.diffuse_color = (0.16, 0.36, 0.10, 1.0)
    return mat


def new_bark_mat(name, tex_file, rough=0.90, spec=0.22):
    img = _load_img(tex_file)
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = 'Linear'
    tex.extension = 'REPEAT'
    tex.location = (-420, 220)
    nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Specular IOR Level'].default_value = spec
    bsdf.inputs['Metallic'].default_value = 0.0
    mat.use_backface_culling = True
    mat.diffuse_color = (0.26, 0.18, 0.12, 1.0)
    return mat


# ============================================================================
#  PINE — 马尾松 / 黄山松 : 10 m, layered horizontal cloud-pads of needle sprays
# ============================================================================
def build_pine(rng, mats):
    mb = MB()
    A = Atlas(2, 2)
    ctrl = [(0, 0, -0.02), (0.01, 0.0, 0.50), (0.16, 0.06, 2.0), (0.30, 0.12, 3.8), (0.14, 0.20, 5.6),
            (-0.04, 0.26, 7.4), (-0.16, 0.20, 8.9), (-0.10, 0.10, 9.95)]
    tpts, trad, tlen = add_trunk(mb, ctrl, r_base=0.30, r_tip=0.052, rings=24, sides=9, taper_p=0.82, flare=0.52,
                                 flare_len=0.55, lobe=0.035, lobe_n=4, u_tiles=2.0, v_scale=1.15, rng=rng, mat=0)

    def trunk_at(z):
        for i in range(len(tpts) - 1):
            if tpts[i].z <= z <= tpts[i + 1].z and tpts[i + 1].z > tpts[i].z + 1e-6:
                f = (z - tpts[i].z) / (tpts[i + 1].z - tpts[i].z)
                return tpts[i].lerp(tpts[i + 1], f), trad[i] * (1 - f) + trad[i + 1] * f
        return tpts[-1], trad[-1]

    add_roots(mb, rng, count=5, length=(0.75, 1.3), r0=0.085)
    tips = []
    zs = [3.45, 4.05, 4.7, 5.35, 6.0, 6.65, 7.25, 7.85, 8.45]
    az0 = rng.uniform(0, 2 * pi)
    for i, z in enumerate(zs):
        f = i / (len(zs) - 1)
        az = az0 + i * 2.39996 + rng.uniform(-0.35, 0.35)
        length = 3.85 * (1 - 0.58 * f ** 1.1) * rng.uniform(0.9, 1.08)
        e0 = 36 - 20 * f + rng.uniform(-5, 5)
        e1 = -4 - 6 * f + rng.uniform(-5, 4)
        start, sr = trunk_at(z)
        limb = grow(start - Vector((0, 0, 0.03)), az, [(0, e0), (0.5, e0 * 0.55 + e1 * 0.30 + 4), (1, e1)], length, segs=8,
                    wiggle=0.05, rng=rng)
        add_tube(mb, limb, taper(0.030 + 0.082 * (1 - f) ** 0.85, 0.020, 9), sides=5, mat=0, u_tiles=1.0, v_scale=1.0,
                 cap_end=True, tip_len=0.05, lobe=0.05, lobe_n=3)
        nsec = 4 if i < 7 else 3
        sec_paths = []
        for s in range(nsec):
            ts = 0.30 + 0.64 * (s + rng.uniform(0.2, 0.8)) / nsec
            base, tg = sample_path(limb, ts)
            sd = 1 if s % 2 == 0 else -1
            saz = az + sd * radians(rng.uniform(26, 56))
            slen = rng.uniform(1.05, 1.7) * (0.72 + 0.36 * sin(pi * ts)) * (0.8 + 0.3 * (1 - f))
            spts = grow(base, saz, [(0, rng.uniform(16, 34)), (0.55, rng.uniform(2, 14)), (1, rng.uniform(-12, 2))], slen,
                        segs=4, wiggle=0.06, rng=rng)
            sr0 = 0.018 + 0.030 * (1 - ts) ** 1.1 * (0.6 + 0.4 * (1 - f))
            add_tube(mb, spts, taper(sr0, 0.008, 5), sides=4, mat=0, u_tiles=1.0, v_scale=0.85, cap_end=True, tip_len=0.03)
            sec_paths.append((spts, saz))
            tips.append((spts[-1] + Vector((0, 0, 0.06)), 3, 0.96))
        for spts, saz in sec_paths:
            for w in range(2):
                tw_t = 0.42 + 0.50 * (w + rng.uniform(0.2, 0.8)) / 2
                tbase, tg2 = sample_path(spts, tw_t)
                taz = saz + rng.choice((-1, 1)) * radians(rng.uniform(28, 62))
                tlen2 = rng.uniform(0.55, 0.95)
                tpts2 = grow(tbase, taz, [(0, rng.uniform(10, 28)), (0.5, rng.uniform(2, 12)), (1, rng.uniform(-14, 0))], tlen2,
                             segs=3, wiggle=0.07, rng=rng)
                add_tube(mb, tpts2, taper(0.0135 + 0.006 * (1 - f), 0.006, 4), sides=3, mat=0, u_tiles=1.0, v_scale=0.7,
                         cap_end=True, tip_len=0.02)
                tips.append((tpts2[-1] + Vector((0, 0, 0.05)), 5, 1.0))
        tips.append((limb[-1] + Vector((0, 0, 0.06)), 3, 1.05))
    # foliage pads: layered, mostly horizontal spiky clouds
    for (tip, base_n, scale) in tips:
        for c in range(base_n):
            if c == 0:
                ctr = tip + Vector((rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12), rng.uniform(0.0, 0.08)))
            else:
                rr = rng.uniform(0.22, 0.50)
                a = rng.uniform(0, 2 * pi)
                ctr = tip + Vector((cos(a) * rr, sin(a) * rr, rng.uniform(-0.10, 0.22)))
            if c == base_n - 1 and base_n >= 3 and rng.random() < 0.6:
                tilt = radians(rng.uniform(40, 68))
            else:
                tilt = radians(rng.uniform(6, 34))
            tdir = rng.uniform(0, 2 * pi)
            nrm = Vector((sin(tilt) * cos(tdir), sin(tilt) * sin(tdir), cos(tilt)))
            w = rng.uniform(0.98, 1.36) * scale
            h = w * rng.uniform(0.84, 1.0)
            leaf_card(mb, rng, ctr, nrm, w, h, A.cell(rng.randrange(4)), mat=1, cols=3, rows=2,
                      cup=(-0.10, 0.16), arch=(-0.12, 0.10))
    return mb


# ============================================================================
#  FIR — 杉木 : 12.4 m, drooping feathery fronds in whorls around a straight leader
# ============================================================================
def build_fir(rng, mats):
    mb = MB()
    A = Atlas(2, 2)
    ctrl = [(0, 0, -0.02), (0.0, 0.0, 0.60), (0.10, 0.06, 3.0), (0.04, 0.10, 6.0), (-0.07, 0.07, 9.0), (-0.03, 0.02, 11.3), (0.0, 0.0, 12.35)]
    tpts, trad, tlen = add_trunk(mb, ctrl, r_base=0.27, r_tip=0.020, rings=28, sides=9, taper_p=0.90, flare=0.50,
                                 flare_len=0.5, lobe=0.02, lobe_n=3, u_tiles=2.0, v_scale=1.1, rng=rng, mat=0)

    def trunk_at(z):
        for i in range(len(tpts) - 1):
            if tpts[i].z <= z <= tpts[i + 1].z and tpts[i + 1].z > tpts[i].z + 1e-6:
                f = (z - tpts[i].z) / (tpts[i + 1].z - tpts[i].z)
                return tpts[i].lerp(tpts[i + 1], f), trad[i] * (1 - f) + trad[i + 1] * f
        return tpts[-1], trad[-1]

    add_roots(mb, rng, count=5, length=(0.55, 1.0), r0=0.075, start_r=0.13, start_z=0.26)
    n_whorls = 14
    az_off = rng.uniform(0, 2 * pi)
    for wi in range(n_whorls):
        f = wi / (n_whorls - 1)
        z = 2.15 + f * (11.75 - 2.15) + rng.uniform(-0.10, 0.10)
        start, sr = trunk_at(z)
        nb = 6 if wi % 2 == 0 else 5
        for b in range(nb):
            az = az_off + wi * 2.1 + b * (2 * pi / nb) + rng.uniform(-0.24, 0.24)
            L = (0.42 + 2.30 * (1 - f) ** 0.92) * rng.uniform(0.86, 1.08)
            e0 = -6 + 16 * f + rng.uniform(-5, 5)
            e1 = -34 + 24 * f + rng.uniform(-6, 5)
            pts = grow(start - Vector((0, 0, 0.04)), az, [(0, e0), (0.55, e0 + (e1 - e0) * 0.42), (1, e1)], L, segs=4, wiggle=0.045, rng=rng)
            r0 = 0.020 + 0.036 * (L / 2.6)
            add_tube(mb, pts, taper(r0, 0.008, 5), sides=4, mat=0, u_tiles=1.0, v_scale=0.9, cap_end=True, tip_len=0.025, lobe=0.03)
            h_card = min(0.98, max(0.55, 0.36 + 0.25 * L))
            w_card = h_card * rng.uniform(0.68, 0.82)
            n_cards = max(4, int(round(L / 0.20)))
            roll0 = rng.choice((-1, 1)) * rng.uniform(14, 34)
            for ci in range(n_cards):
                tc = 0.16 + 0.84 * (ci + 0.35) / n_cards
                p, tg = sample_path(pts, tc)
                sidev = tg.cross(Vector((0, 0, 1)))
                if sidev.length < 1e-4:
                    sidev = Vector((1, 0, 0))
                sidev.normalize()
                roll = radians(roll0 + (1 if ci % 2 == 0 else -1) * rng.uniform(16, 46) + rng.uniform(-12, 12))
                right = (Matrix.Rotation(roll, 3, tg) @ sidev).normalized()
                up = tg
                off = (1 if ci % 2 == 0 else -1) * rng.uniform(0.03, 0.14)
                ctr = p + right * off + up * (h_card * 0.34) + Vector((rng.uniform(-0.04, 0.04), rng.uniform(-0.04, 0.04), 0.0))
                cell = A.cell(rng.randrange(4))
                add_card(mb, ctr, right, up, w_card, h_card, cell, mat=1, cols=2, rows=1,
                         cup=rng.uniform(-0.18, 0.08), arch=rng.uniform(-0.10, 0.04))
    # leader tuft at the very top
    top, _ = trunk_at(11.9)
    for k in range(12):
        a = rng.uniform(0, 2 * pi)
        rr = rng.uniform(0.06, 0.30)
        zz = 11.05 + rng.uniform(0.0, 1.08)
        ctr = Vector((top.x + cos(a) * rr, top.y + sin(a) * rr, zz))
        tilt = radians(rng.uniform(18, 52))
        nrm = Vector((cos(a) * sin(tilt), sin(a) * sin(tilt), cos(tilt)))
        w = rng.uniform(0.50, 0.70)
        h = w * rng.uniform(1.25, 1.5)
        leaf_card(mb, rng, ctr, nrm, w, h, A.cell(rng.randrange(4)), mat=1, cols=2, rows=2, cup=(-0.14, 0.06), arch=(-0.10, 0.06))
    return mb


# ============================================================================
#  MAPLE — 秋枫 / 红枫 : 8.3 m vase-shaped crown, orange / crimson / amber palmate leaves
# ============================================================================
def build_maple(rng, mats):
    mb = MB()
    A = Atlas(2, 2)
    ctrl = [(0, 0, -0.02), (-0.01, 0.0, 0.55), (0.06, -0.02, 1.55), (0.15, 0.05, 2.62)]
    tpts, trad, tlen = add_trunk(mb, ctrl, r_base=0.255, r_tip=0.185, rings=9, sides=9, taper_p=0.9, flare=0.55,
                                 flare_len=0.45, lobe=0.03, u_tiles=2.0, v_scale=1.0, rng=rng, mat=0)
    fork = tpts[-1]
    add_roots(mb, rng, count=5, length=(0.6, 1.05), r0=0.08)
    centre = Vector((0.15, 0.05, 5.1))
    anchors = []
    az0 = rng.uniform(0, 2 * pi)
    for i in range(5):
        az = az0 + i * 2 * pi / 5 + rng.uniform(-0.22, 0.22)
        e0 = 72 + rng.uniform(-5, 6)
        e1 = 36 + rng.uniform(-5, 5)
        L = (3.9 if i < 4 else 3.3) * rng.uniform(0.93, 1.06)
        start = fork + Vector((cos(az) * 0.07, sin(az) * 0.07, 0.0))
        limb = grow(start, az, [(0, e0), (0.5, e0 * 0.50 + e1 * 0.50 + 10), (1, e1)], L, segs=7, wiggle=0.055, rng=rng)
        add_tube(mb, limb, taper(0.125 if i < 4 else 0.095, 0.030, 8), sides=6, mat=0, u_tiles=1.0, v_scale=0.95,
                 cap_end=True, tip_len=0.05, lobe=0.05, lobe_n=3)
        nsec = 3 if i < 4 else 2
        for s in range(nsec):
            ts = 0.30 + 0.62 * (s + rng.uniform(0.25, 0.75)) / nsec
            base, tg = sample_path(limb, ts)
            sd = 1 if s % 2 == 0 else -1
            saz = az + sd * radians(rng.uniform(30, 56))
            se0 = rng.uniform(42, 54)
            slen = rng.uniform(1.8, 2.35) * (0.74 + 0.34 * sin(pi * ts))
            spts = grow(base, saz, [(0, se0), (0.5, se0 - rng.uniform(7, 11)), (1, se0 - rng.uniform(18, 24))], slen,
                        segs=5, wiggle=0.06, rng=rng)
            add_tube(mb, spts, taper(0.024 + 0.030 * (1 - ts), 0.011, 6), sides=5, mat=0, u_tiles=1.0, v_scale=0.9,
                     cap_end=True, tip_len=0.035)
            anchors.append((spts[-1], 4))
            anchors.append((sample_path(spts, 0.5)[0], 1))
            for w in range(2):
                tt = 0.42 + 0.52 * (w + rng.uniform(0.2, 0.8)) / 2
                tbase, tg2 = sample_path(spts, tt)
                taz = saz + sd * (-1 if w == 1 else 1) * radians(rng.uniform(26, 58))
                tlen2 = rng.uniform(0.8, 1.25)
                tpts2 = grow(tbase, taz, [(0, rng.uniform(22, 36)), (0.5, rng.uniform(12, 24)), (1, rng.uniform(-8, 8))], tlen2,
                             segs=4, wiggle=0.07, rng=rng)
                add_tube(mb, tpts2, taper(0.013, 0.005, 5), sides=4, mat=0, u_tiles=1.0, v_scale=0.8, cap_end=True, tip_len=0.025)
                anchors.append((tpts2[-1], 6))
                anchors.append((sample_path(tpts2, 0.55)[0], 2))
        anchors.append((limb[-1], 4))
        anchors.append((sample_path(limb, 0.62)[0], 2))
    for (pos, wt) in anchors:
        for k in range(wt):
            ctr = pos + Vector((rng.uniform(-0.34, 0.34), rng.uniform(-0.34, 0.34), rng.uniform(-0.24, 0.34)))
            if ctr.z < 2.3:
                ctr.z = 2.3 + rng.uniform(0, 0.3)
            nrm = canopy_normal(ctr, centre, rng, radial_w=0.58, up_bias=0.16)
            w = rng.uniform(0.92, 1.24)
            h = w * rng.uniform(0.86, 1.0)
            cell = A.cell(rng.choices([0, 1, 2, 3], weights=[36, 28, 12, 24])[0])
            leaf_card(mb, rng, ctr, nrm, w, h, cell, mat=1, cols=2, rows=2, cup=(-0.14, 0.10), arch=(-0.12, 0.10))
    return mb


# ============================================================================
#  GINKGO — 银杏 : 9.5 m, oval-conical crown of golden fan leaves
# ============================================================================
def build_ginkgo(rng, mats):
    mb = MB()
    A = Atlas(2, 2)
    ctrl = [(0, 0, -0.02), (0.0, 0.0, 0.60), (-0.05, 0.04, 2.4), (0.05, 0.02, 4.8), (0.10, -0.04, 7.0), (0.02, 0.0, 8.8), (0.0, 0.0, 9.55)]
    tpts, trad, tlen = add_trunk(mb, ctrl, r_base=0.25, r_tip=0.026, rings=24, sides=9, taper_p=0.86, flare=0.50,
                                 flare_len=0.5, lobe=0.025, u_tiles=2.0, v_scale=1.05, rng=rng, mat=0)

    def trunk_at(z):
        for i in range(len(tpts) - 1):
            if tpts[i].z <= z <= tpts[i + 1].z and tpts[i + 1].z > tpts[i].z + 1e-6:
                f = (z - tpts[i].z) / (tpts[i + 1].z - tpts[i].z)
                return tpts[i].lerp(tpts[i + 1], f), trad[i] * (1 - f) + trad[i + 1] * f
        return tpts[-1], trad[-1]

    add_roots(mb, rng, count=5, length=(0.6, 1.0), r0=0.075)
    centre = Vector((0.02, 0.0, 5.4))
    anchors = []
    n_limbs = 17
    az0 = rng.uniform(0, 2 * pi)
    for i in range(n_limbs):
        f = i / (n_limbs - 1)
        z = 2.75 + f * 5.7 + rng.uniform(-0.12, 0.12)
        az = az0 + i * 2.39996 + rng.uniform(-0.28, 0.28)
        L = (0.55 + 2.55 * (1 - f) ** 0.85) * rng.uniform(0.9, 1.08)
        e0 = 54 - 10 * f + rng.uniform(-5, 5)
        e1 = 12 + 10 * f + rng.uniform(-6, 6)
        start, sr = trunk_at(z)
        limb = grow(start - Vector((0, 0, 0.03)), az, [(0, e0), (0.55, e0 * 0.45 + e1 * 0.55), (1, e1)], L, segs=5, wiggle=0.045, rng=rng)
        add_tube(mb, limb, taper(0.018 + 0.062 * (1 - f) ** 0.8, 0.011, 6), sides=5, mat=0, u_tiles=1.0, v_scale=0.9,
                 cap_end=True, tip_len=0.035, lobe=0.04)
        sc = 1.0 - f * 0.38
        anchors.append((limb[-1], 2, sc))
        anchors.append((sample_path(limb, 0.6)[0], 1, sc))
        nsp = 5 if L > 1.4 else 4
        for s in range(nsp):
            ts = 0.30 + 0.66 * (s + rng.uniform(0.2, 0.8)) / nsp
            base, tg = sample_path(limb, ts)
            sd = 1 if s % 2 == 0 else -1
            saz = az + sd * radians(rng.uniform(30, 64))
            slen = rng.uniform(0.55, 1.05)
            spts = grow(base, saz, [(0, rng.uniform(18, 40)), (0.52, rng.uniform(8, 24)), (1, rng.uniform(-4, 18))], slen,
                        segs=3, wiggle=0.07, rng=rng)
            add_tube(mb, spts, taper(0.016, 0.007, 4), sides=3, mat=0, u_tiles=1.0, v_scale=0.8, cap_end=True, tip_len=0.02)
            anchors.append((spts[-1], 3, sc))
            anchors.append((spts[len(spts) // 2], 1, sc))
    for k in range(8):
        a = rng.uniform(0, 2 * pi)
        rr = rng.uniform(0.10, 0.42)
        zz = 8.7 + rng.uniform(0.0, 0.75)
        anchors.append((Vector((cos(a) * rr, sin(a) * rr, zz)), 1, 0.68))
    for (pos, wt, sc) in anchors:
        for k in range(wt):
            ctr = pos + Vector((rng.uniform(-0.30, 0.30), rng.uniform(-0.30, 0.30), rng.uniform(-0.20, 0.30)))
            if ctr.z < 2.6:
                ctr.z = 2.6 + rng.uniform(0, 0.2)
            nrm = canopy_normal(ctr, centre, rng, radial_w=0.60, up_bias=0.14)
            w = rng.uniform(0.84, 1.08) * sc
            h = w * rng.uniform(0.9, 1.05)
            cell = A.cell(rng.choices([0, 1, 2, 3], weights=[34, 22, 14, 30])[0])
            leaf_card(mb, rng, ctr, nrm, w, h, cell, mat=1, cols=2, rows=2, cup=(-0.14, 0.10), arch=(-0.12, 0.12))
    # inner shell fillers so the golden crown reads full from every side
    for k in range(30):
        th = rng.uniform(0, 2 * pi)
        v = rng.uniform(-0.75, 0.95)
        ph = math.acos(clamp(v, -1, 1))
        rr = rng.uniform(0.48, 0.86)
        p = centre + Vector((2.55 * rr * sin(ph) * cos(th), 2.55 * rr * sin(ph) * sin(th), 3.05 * rr * math.cos(ph)))
        if p.z < 3.3:
            continue
        nrm = canopy_normal(p, centre, rng, radial_w=0.58, up_bias=0.16)
        w = rng.uniform(0.86, 1.08)
        h = w * rng.uniform(0.9, 1.05)
        cell = A.cell(rng.choices([0, 1, 2, 3], weights=[34, 22, 14, 30])[0])
        leaf_card(mb, rng, p, nrm, w, h, cell, mat=1, cols=2, rows=2, cup=(-0.14, 0.10), arch=(-0.12, 0.12))
    return mb


# ============================================================================
#  CAMPHOR — 香樟 : 8.8 m, broad dense rounded evergreen crown
# ============================================================================
def build_camphor(rng, mats):
    mb = MB()
    A = Atlas(2, 2)
    ctrl = [(0, 0, -0.02), (0.0, 0.0, 0.55), (0.06, 0.05, 1.45), (0.02, 0.02, 2.35)]
    tpts, trad, tlen = add_trunk(mb, ctrl, r_base=0.36, r_tip=0.255, rings=10, sides=10, taper_p=0.9, flare=0.58,
                                 flare_len=0.55, lobe=0.035, lobe_n=4, u_tiles=2.0, v_scale=1.15, rng=rng, mat=0)
    fork = tpts[-1]
    add_roots(mb, rng, count=6, length=(0.7, 1.25), r0=0.10)
    centre = Vector((0.0, 0.0, 5.5))
    anchors = []
    az0 = rng.uniform(0, 2 * pi)
    for i in range(5):
        az = az0 + i * 2 * pi / 5 + rng.uniform(-0.2, 0.2)
        e0 = 76 + rng.uniform(-4, 5)
        e1 = 42 - 5 * (i % 2) + rng.uniform(-5, 4)
        L = rng.uniform(3.7, 4.15)
        start = fork + Vector((cos(az) * 0.09, sin(az) * 0.09, 0.0))
        limb = grow(start, az, [(0, e0), (0.5, e0 * 0.45 + e1 * 0.55 + 6), (1, e1)], L, segs=7, wiggle=0.06, rng=rng)
        add_tube(mb, limb, taper(0.155, 0.045, 8), sides=6, mat=0, u_tiles=1.0, v_scale=1.1, cap_end=True, tip_len=0.06,
                 lobe=0.05, lobe_n=3)
        anchors.append((limb[-1], 3))
        for s in range(4):
            ts = 0.28 + 0.66 * (s + rng.uniform(0.2, 0.8)) / 4
            base, tg = sample_path(limb, ts)
            sd = 1 if s % 2 == 0 else -1
            saz = az + sd * radians(rng.uniform(26, 52))
            slen = rng.uniform(1.7, 2.3) * (0.75 + 0.32 * sin(pi * ts))
            spts = grow(base, saz, [(0, rng.uniform(34, 48)), (0.5, rng.uniform(22, 34)), (1, rng.uniform(8, 20))], slen,
                        segs=5, wiggle=0.07, rng=rng)
            add_tube(mb, spts, taper(0.030 + 0.040 * (1 - ts), 0.014, 6), sides=5, mat=0, u_tiles=1.0, v_scale=1.0,
                     cap_end=True, tip_len=0.04)
            anchors.append((spts[-1], 4))
            for w in range(2):
                tt = 0.36 + 0.60 * (w + rng.uniform(0.2, 0.8)) / 2
                tbase, tg2 = sample_path(spts, tt)
                taz = saz + sd * (1 if w % 2 == 0 else -1) * radians(rng.uniform(26, 56))
                tlen2 = rng.uniform(0.9, 1.35)
                tpts2 = grow(tbase, taz, [(0, rng.uniform(20, 36)), (0.5, rng.uniform(10, 24)), (1, rng.uniform(-6, 12))], tlen2,
                             segs=4, wiggle=0.08, rng=rng)
                add_tube(mb, tpts2, taper(0.020, 0.007, 5), sides=4, mat=0, u_tiles=1.0, v_scale=0.85, cap_end=True, tip_len=0.03)
                anchors.append((tpts2[-1], 5))
                anchors.append((sample_path(tpts2, 0.5)[0], 1))
    # inner upright branches filling the crown top
    for k in range(3):
        az = az0 + 0.9 + k * 2.1 + rng.uniform(-0.3, 0.3)
        start = fork + Vector((cos(az) * 0.05, sin(az) * 0.05, -0.1))
        L = rng.uniform(2.9, 3.4)
        up = grow(start, az, [(0, 80), (0.5, 72), (1, 46)], L, segs=6, wiggle=0.07, rng=rng)
        add_tube(mb, up, taper(0.07, 0.022, 7), sides=5, mat=0, u_tiles=1.0, v_scale=1.0, cap_end=True, tip_len=0.05)
        anchors.append((up[-1], 5))
        for s in range(2):
            b, _ = sample_path(up, 0.55 + 0.3 * s)
            anchors.append((b + Vector((rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4), rng.uniform(0.0, 0.3))), 3))
    for (pos, wt) in anchors:
        for k in range(wt):
            ctr = pos + Vector((rng.uniform(-0.40, 0.40), rng.uniform(-0.40, 0.40), rng.uniform(-0.30, 0.36)))
            if ctr.z < 2.5:
                ctr.z = 2.5 + rng.uniform(0, 0.3)
            nrm = canopy_normal(ctr, centre, rng, radial_w=0.58, up_bias=0.16)
            w = rng.uniform(1.0, 1.34)
            h = w * rng.uniform(0.88, 1.02)
            cell = A.cell(rng.choices([0, 1, 2, 3], weights=[34, 26, 12, 28])[0])
            leaf_card(mb, rng, ctr, nrm, w, h, cell, mat=1, cols=2, rows=2, cup=(-0.16, 0.10), arch=(-0.14, 0.12))
    # outer ellipsoid shell fillers for an opaque, rounded dome (also from above)
    for k in range(62):
        th = rng.uniform(0, 2 * pi)
        v = rng.uniform(-0.55, 1.0)
        ph = math.acos(clamp(v, -1, 1))
        rr = rng.uniform(0.70, 0.97)
        p = centre + Vector((4.15 * rr * sin(ph) * cos(th), 4.15 * rr * sin(ph) * sin(th), 3.0 * rr * math.cos(ph)))
        if p.z < 3.15:
            continue
        nrm = canopy_normal(p, centre, rng, radial_w=0.72, up_bias=0.10)
        w = rng.uniform(1.02, 1.30)
        h = w * rng.uniform(0.88, 1.0)
        cell = A.cell(rng.choices([0, 1, 3], weights=[38, 30, 32])[0])
        leaf_card(mb, rng, p, nrm, w, h, cell, mat=1, cols=2, rows=2, cup=(-0.16, 0.10), arch=(-0.14, 0.12))
    return mb


# ============================================================================
#  WILLOW — 垂柳 : 9 m leaning trunk, arching limbs, long hanging strand curtains
# ============================================================================
def build_willow(rng, mats):
    mb = MB()
    A = Atlas(3, 1)
    ctrl = [(-0.40, 0.06, -0.02), (-0.40, 0.06, 0.55), (-0.10, 0.02, 1.55), (0.26, 0.06, 2.45), (0.55, 0.12, 3.05)]
    tpts, trad, tlen = add_trunk(mb, ctrl, r_base=0.36, r_tip=0.235, rings=14, sides=10, taper_p=0.9, flare=0.60,
                                 flare_len=0.6, lobe=0.055, lobe_n=4, u_tiles=2.0, v_scale=1.15, rng=rng, mat=0)
    fork = tpts[-1]
    add_roots(mb, rng, count=6, length=(0.7, 1.3), r0=0.10)
    centre = Vector((0.4, 0.1, 5.6))
    anchors = []
    azs = [30, 96, 160, 232, 302]
    lens = [5.3, 4.9, 5.2, 4.8, 4.6]
    for i in range(5):
        az = radians(azs[i] + rng.uniform(-10, 10))
        L = lens[i] * rng.uniform(0.95, 1.06)
        limb = grow(fork - Vector((0, 0, 0.05)), az, [(0, 64 + rng.uniform(-3, 4)), (0.42, 58), (0.72, 24), (1, -40)], L,
                    segs=12, wiggle=0.05, rng=rng)
        add_tube(mb, limb, taper(0.15, 0.03, 13), sides=7, mat=0, u_tiles=1.0, v_scale=1.15, cap_end=True, tip_len=0.06,
                 lobe=0.05, lobe_n=3)
        for ts in (0.22, 0.30, 0.38, 0.46, 0.54, 0.62, 0.70, 0.78, 0.86, 0.94, 1.0):
            p, _ = sample_path(limb, ts)
            anchors.append((p, 'hang'))
        # ascending branches that lift the crown and carry the upper curtain
        for s in range(2):
            ts = 0.36 + 0.22 * s + rng.uniform(-0.04, 0.04)
            base, tg = sample_path(limb, ts)
            saz = az + rng.uniform(-0.9, 0.9)
            slen = rng.uniform(2.8, 3.8)
            up = grow(base, saz, [(0, rng.uniform(70, 80)), (0.55, rng.uniform(62, 72)), (1, rng.uniform(34, 48))], slen,
                      segs=6, wiggle=0.06, rng=rng)
            add_tube(mb, up, taper(0.062, 0.022, 7), sides=5, mat=0, u_tiles=1.0, v_scale=1.0, cap_end=True, tip_len=0.05)
            for tt in (0.28, 0.44, 0.60, 0.76, 0.90, 1.0):
                p2, _ = sample_path(up, tt)
                anchors.append((p2, 'high'))
            # one drooping side branch per ascending branch
            p3, _ = sample_path(up, 0.55)
            daz = saz + rng.choice((-1, 1)) * radians(rng.uniform(40, 80))
            dl = rng.uniform(1.4, 2.1)
            dpts = grow(p3, daz, [(0, 22), (0.5, 4), (1, -36)], dl, segs=5, wiggle=0.06, rng=rng)
            add_tube(mb, dpts, taper(0.030, 0.011, 6), sides=4, mat=0, u_tiles=1.0, v_scale=0.9, cap_end=True, tip_len=0.03)
            for tt in (0.45, 0.75, 1.0):
                p4, _ = sample_path(dpts, tt)
                anchors.append((p4, 'hang'))
        # secondary drooping branches along the arching limb
        for s in range(4):
            ts = 0.34 + 0.60 * (s + rng.uniform(0.2, 0.8)) / 4
            base, tg = sample_path(limb, ts)
            sd = 1 if s % 2 == 0 else -1
            saz = az + sd * radians(rng.uniform(30, 58))
            slen = rng.uniform(1.4, 2.1)
            spts = grow(base, saz, [(0, rng.uniform(16, 28)), (0.5, rng.uniform(0, 8)), (1, rng.uniform(-44, -30))], slen,
                        segs=5, wiggle=0.06, rng=rng)
            add_tube(mb, spts, taper(0.034, 0.012, 6), sides=4, mat=0, u_tiles=1.0, v_scale=0.9, cap_end=True, tip_len=0.03)
            for tt in (0.5, 0.8, 1.0):
                p2, _ = sample_path(spts, tt)
                anchors.append((p2, 'hang'))
    for (p, kind) in anchors:
        reps = 2 if kind == 'high' else (2 if rng.random() < 0.30 else 1)
        for rep in range(reps):
            pj = p + Vector((rng.uniform(-0.34, 0.34), rng.uniform(-0.34, 0.34), rng.uniform(-0.22, 0.16))) if rep else p
            z = pj.z
            if kind == 'high':
                bottom = rng.uniform(2.2, 4.1)
                h = clamp(z - bottom, 1.6, 4.2)
                w = rng.uniform(0.66, 0.92)
                nrows = 3
            else:
                if z > 6.4:
                    bottom = rng.uniform(1.9, 3.0)
                elif z > 5.4:
                    bottom = rng.uniform(1.15, 2.0)
                else:
                    bottom = rng.uniform(1.05, 1.8)
                h = clamp(z - bottom, 1.25, 4.6)
                if z < 4.3:  # low drooping tips: shorter wisps so they keep clear of the ground
                    h = clamp(min(h, z - rng.uniform(0.95, 1.45)), 0.9, 2.4)
                w = rng.uniform(0.72, 0.98)
                nrows = 3 if h > 2.0 else 2
            rad = Vector((pj.x - centre.x, pj.y - centre.y, 0.0))
            if rad.length < 1e-3:
                rad = Vector((1, 0, 0))
            rad.normalize()
            tang = Vector((-rad.y, rad.x, 0.0))
            lat = rng.uniform(-0.22, 0.22)
            up = (Vector((0, 0, 1)) + rad * rng.uniform(0.06, 0.18) + tang * lat).normalized()
            n0 = rad * 0.8 + Vector((rng.uniform(-0.8, 0.8), rng.uniform(-0.8, 0.8), rng.uniform(-0.3, 0.3)))
            nrm = n0 - up * n0.dot(up)
            if nrm.length < 1e-3:
                nrm = tang.copy()
            nrm.normalize()
            right = up.cross(nrm).normalized()
            top = pj + up * 0.02 + rad * rng.uniform(0.0, 0.10)
            ctr = top - up * (h * 0.5)
            if ctr.z - h * 0.5 < 0.55:  # safety: never let a strand scrape the ground
                ctr.z = 0.55 + h * 0.5
            cell = A.cell(rng.randrange(3))
            add_card(mb, ctr, right, up, w, h, cell, mat=1, cols=2, rows=nrows, cup=rng.uniform(-0.10, 0.06),
                     arch=rng.uniform(0.03, 0.10), sway=rng.uniform(-0.10, 0.10), sway_phase=rng.uniform(0, 2 * pi))
    # upper-crown mop cards: broader curtains that close the top silhouette seen from above / side
    for k in range(16):
        a = rng.uniform(0, 2 * pi)
        rr = rng.uniform(0.3, 2.6)
        p = Vector((0.4 + cos(a) * rr, 0.12 + sin(a) * rr, rng.uniform(7.2, 8.7)))
        rad = Vector((cos(a), sin(a), 0.15)).normalized()
        n0 = rad * 0.7 + Vector((rng.uniform(-0.8, 0.8), rng.uniform(-0.8, 0.8), rng.uniform(-0.2, 0.4)))
        nrm = n0.normalized()
        w, h = rng.uniform(0.85, 1.15), rng.uniform(1.5, 2.2)
        leaf_card(mb, rng, p - Vector((0, 0, h * 0.42)), nrm, w, h, A.cell(rng.randrange(3)), mat=1, cols=2, rows=2,
                  cup=(-0.10, 0.06), arch=(0.02, 0.08))
    return mb
    return mb


# ============================================================================
#  BAMBOO — 竹丛 : 7 culms, 6.3–7.9 m, jointed culms + leaf sprays
# ============================================================================
def build_bamboo(rng, mats):
    mb = MB()
    A = Atlas(2, 2)
    tips = []   # (pos, outward horizontal dir, n cards, scale)
    n_culms = 7
    for k in range(n_culms):
        ang = k * 2.0 * pi / n_culms + rng.uniform(-0.45, 0.45)
        rad0 = 0.08 + 0.30 * ((k * 0.618) % 1.0)
        bx, by = cos(ang) * rad0, sin(ang) * rad0
        Hc = rng.uniform(6.3, 7.5) - rad0 * 0.5
        lean = rng.uniform(0.22, 0.62)
        laz = ang + rng.uniform(-0.5, 0.5)
        ph = rng.uniform(0, 6.28)

        def center_at(t):
            return Vector((bx + cos(laz) * lean * (t ** 1.9) + 0.04 * sin(t * 5.0 + ph) * t,
                           by + sin(laz) * lean * (t ** 1.9) + 0.04 * cos(t * 4.2 + ph) * t, Hc * t))

        n_int = rng.randint(9, 11)
        wts = [0.72 + 0.35 * sin(pi * (j + 0.5) / n_int) for j in range(n_int)]
        cum = [0.0]
        for w in wts:
            cum.append(cum[-1] + w)
        tfrac = [c / cum[-1] for c in cum]
        pts, radii, vs = [], [], []
        for j in range(n_int):
            t0, t1 = tfrac[j], tfrac[j + 1]
            for fr, rf in ((0.035, 1.17), (0.40, 0.985), (0.955, 1.02)):
                tt = t0 + (t1 - t0) * fr
                pts.append(center_at(tt))
                vs.append(j + fr)
                radii.append((0.058 - 0.036 * tt) * (1.0 + 0.05 * sin(tt * 9 + ph)) * rf)
        pts.append(center_at(1.0))
        vs.append(float(n_int))
        radii.append(0.015)
        add_tube(mb, pts, radii, sides=6, mat=0, u_tiles=1.0, v_list=vs, cap_end=True, tip_len=0.035)
        j0 = int(round(n_int * 0.55))
        for j in range(j0, n_int):
            nbr = 2 if j >= n_int - 2 else 1
            for b in range(nbr):
                tt = tfrac[j] + (tfrac[j + 1] - tfrac[j]) * rng.uniform(0.15, 0.6)
                tbase = center_at(tt)
                baz = ang + rng.uniform(-1.6, 1.6) + b * 2.2
                blen = rng.uniform(0.55, 1.0) * (1.0 - 0.28 * ((j - j0) / max(1, n_int - j0)))
                bpts = grow(tbase, baz, [(0, rng.uniform(38, 58)), (0.55, rng.uniform(14, 30)), (1, rng.uniform(-14, 6))], blen,
                            segs=4, wiggle=0.06, rng=rng)
                add_tube(mb, bpts, taper(0.010, 0.0035, 5), sides=3, mat=0, u_tiles=1.0, v_scale=0.5, v_off=0.2, cap_end=True, tip_len=0.018)
                horiz = Vector((cos(baz), sin(baz), 0.0))
                tips.append((bpts[-1], horiz, 2, 1.0))
                pm, _ = sample_path(bpts, 0.55)
                tips.append((pm, horiz, 1, 0.9))
                p2, _ = sample_path(bpts, 0.45)
                baz2 = baz + rng.choice((-1, 1)) * radians(rng.uniform(35, 60))
                tp = grow(p2, baz2, [(0, rng.uniform(20, 40)), (1, rng.uniform(-10, 10))], rng.uniform(0.35, 0.55), segs=3, wiggle=0.06, rng=rng)
                add_tube(mb, tp, taper(0.007, 0.0028, 4), sides=3, mat=0, u_tiles=1.0, v_scale=0.5, v_off=0.2, cap_end=True, tip_len=0.014)
                tips.append((tp[-1], Vector((cos(baz2), sin(baz2), 0.0)), 2, 0.9))
        ttop = center_at(1.0)
        for b in range(4):
            ba = rng.uniform(0, 2 * pi)
            tips.append((ttop + Vector((cos(ba) * 0.05, sin(ba) * 0.05, rng.uniform(-0.25, 0.05))), Vector((cos(ba), sin(ba), 0.0)), 1, 1.0))
    # foliage sprays: fans pointing up & outward, facing outward from the clump (bamboo signature silhouette)
    for (pos, horiz, wt, sc) in tips:
        for k in range(wt):
            rad = (horiz + Vector((rng.uniform(-0.45, 0.45), rng.uniform(-0.45, 0.45), 0.0))).normalized()
            ctr = pos + rad * rng.uniform(0.06, 0.30) * sc + Vector((0, 0, rng.uniform(-0.10, 0.22)))
            up = (Vector((0, 0, 1)) * rng.uniform(0.55, 0.95) + rad * rng.uniform(0.45, 0.85)).normalized()
            n0 = rad + Vector((rng.uniform(-0.55, 0.55), rng.uniform(-0.55, 0.55), rng.uniform(-0.25, 0.25)))
            nrm = n0 - up * n0.dot(up)
            if nrm.length < 0.05:
                nrm = Vector((-rad.y, rad.x, 0.0))
            nrm.normalize()
            right = up.cross(nrm).normalized()
            ctr = ctr + right * rng.uniform(-0.08, 0.08)
            w = rng.uniform(0.52, 0.74) * sc
            h = w * rng.uniform(0.95, 1.15)
            add_card(mb, ctr, right, up, w, h, A.cell(rng.randrange(4)), mat=1, cols=2, rows=2,
                     cup=rng.uniform(-0.12, 0.06), arch=rng.uniform(-0.10, 0.06))
    return mb


# ============================================================================
#  SHRUB — 灌木丛 : 1.4 m rounded evergreen hedge ball
# ============================================================================
def build_shrub(rng, mats):
    mb = MB()
    A = Atlas(2, 2)
    centre = Vector((0, 0, 0.60))
    anchors = []
    for k in range(9):
        az = k * 2.39996 + rng.uniform(-0.3, 0.3)
        r0 = rng.uniform(0.02, 0.08)
        start = Vector((cos(az) * r0, sin(az) * r0, 0.0))
        L = rng.uniform(0.78, 1.18)
        pts = grow(start, az, [(0, rng.uniform(54, 76)), (0.5, rng.uniform(38, 54)), (1, rng.uniform(8, 26))], L, segs=4, wiggle=0.06, rng=rng)
        add_tube(mb, pts, taper(0.024, 0.006, 5), sides=4, mat=0, u_tiles=1.0, v_scale=0.7, cap_end=True, tip_len=0.02, lobe=0.05)
        for tt in (0.40, 0.62, 0.82, 1.0):
            p, _ = sample_path(pts, tt)
            anchors.append(p)
    for pos in anchors:
        ctr = pos + Vector((rng.uniform(-0.14, 0.14), rng.uniform(-0.14, 0.14), rng.uniform(-0.06, 0.16)))
        nrm = canopy_normal(ctr, centre, rng, radial_w=0.55, up_bias=0.22)
        w = rng.uniform(0.40, 0.54)
        h = w * rng.uniform(0.86, 1.0)
        leaf_card(mb, rng, ctr, nrm, w, h, A.cell(rng.randrange(4)), mat=1, cols=2, rows=2, cup=(-0.16, 0.10), arch=(-0.14, 0.12))
    for k in range(78):
        th = rng.uniform(0, 2 * pi)
        v = rng.uniform(-0.42, 1.0)
        ph = math.acos(clamp(v, -1, 1))
        rr = rng.uniform(0.58, 1.0)
        p = centre + Vector((0.68 * rr * sin(ph) * cos(th), 0.68 * rr * sin(ph) * sin(th), 0.60 * rr * math.cos(ph)))
        if p.z < 0.15:
            continue
        nrm = canopy_normal(p, centre, rng, radial_w=0.68, up_bias=0.16)
        w = rng.uniform(0.40, 0.54)
        h = w * rng.uniform(0.86, 1.0)
        leaf_card(mb, rng, p, nrm, w, h, A.cell(rng.randrange(4)), mat=1, cols=2, rows=2, cup=(-0.16, 0.10), arch=(-0.14, 0.12))
    return mb


# ============================================================================
#  GRASS — 草丛 : ~0.45 m tuft, 6 curved cards -> 96 tris
# ============================================================================
def build_grass(rng, mats):
    mb = MB()
    A = Atlas(2, 2)
    for k in range(6):
        az = k * (pi / 3) + 0.3 + rng.uniform(-0.18, 0.18)
        r = Vector((cos(az), sin(az), 0))
        t = Vector((-sin(az), cos(az), 0))
        lean = rng.uniform(0.10, 0.20) if k < 4 else rng.uniform(0.02, 0.08)
        up = (Vector((0, 0, 1)) + r * lean).normalized()
        nrm = t
        right = up.cross(nrm).normalized()
        w = rng.uniform(0.42, 0.50) if k < 4 else rng.uniform(0.32, 0.38)
        h = rng.uniform(0.38, 0.43) if k < 4 else rng.uniform(0.30, 0.35)
        rr0 = rng.uniform(0.0, 0.05)
        base = Vector((r.x * rr0 + t.x * rng.uniform(-0.03, 0.03), r.y * rr0 + t.y * rng.uniform(-0.03, 0.03), 0.0))
        ctr = base + up * (h * 0.5 - 0.012) + Vector((0, 0, 0.035))
        add_card(mb, ctr, right, up, w, h, A.cell(k % 4), mat=0, cols=2, rows=4, cup=rng.uniform(-0.10, 0.02), arch=rng.uniform(0.04, 0.10))
    return mb


# ============================================================================
#  REEDS — 芦苇 / 菖蒲 : 1.3–1.8 m clump of cattail & plume cards
# ============================================================================
def build_reeds(rng, mats):
    mb = MB()
    A = Atlas(2, 2)
    for k in range(12):
        az = k * 2.39996 + rng.uniform(-0.25, 0.25)
        r = Vector((cos(az), sin(az), 0))
        t = Vector((-sin(az), cos(az), 0))
        rad = rng.uniform(0.05, 0.27)
        lean = rng.uniform(0.05, 0.22)
        up = (Vector((0, 0, 1)) + r * lean).normalized()
        n0 = t + Vector((rng.uniform(-0.75, 0.75), rng.uniform(-0.75, 0.75), rng.uniform(-0.2, 0.2))) + r * rng.uniform(-0.4, 0.3)
        nrm = (n0 - up * n0.dot(up)).normalized()
        right = up.cross(nrm).normalized()
        h = rng.uniform(1.28, 1.74)
        w = h * rng.uniform(0.40, 0.48)
        base = Vector((r.x * rad, r.y * rad, 0.0))
        ctr = base + up * (h * 0.5 - 0.01) + Vector((0, 0, 0.045))
        add_card(mb, ctr, right, up, w, h, A.cell(k % 4), mat=0, cols=3, rows=4, cup=rng.uniform(-0.12, 0.04),
                 arch=rng.uniform(0.02, 0.08), sway=rng.uniform(-0.05, 0.05), sway_phase=rng.uniform(0, 6.28))
    for k in range(3):
        az = rng.uniform(0, 2 * pi)
        r = Vector((cos(az), sin(az), 0))
        t = Vector((-sin(az), cos(az), 0))
        up = (Vector((0, 0, 1)) + r * 0.04).normalized()
        nrm = t
        right = up.cross(nrm).normalized()
        h = rng.uniform(1.55, 1.82)
        w = h * 0.42
        add_card(mb, up * (h * 0.5) + Vector((0, 0, 0.05)), right, up, w, h, A.cell(rng.randrange(4)), mat=0, cols=2, rows=3, cup=0.03, arch=0.04)
    return mb


# ============================================================================
#  WILDFLOWERS — 野花小丛 : ~0.36 m, yellow / white / purple / mixed
# ============================================================================
def build_flowers(rng, mats):
    mb = MB()
    A = Atlas(2, 2)
    for k in range(6):
        az = k * 1.047 + rng.uniform(-0.22, 0.22)
        r = Vector((cos(az), sin(az), 0))
        t = Vector((-sin(az), cos(az), 0))
        rad = rng.uniform(0.015, 0.085)
        lean = rng.uniform(0.18, 0.42)
        up = (Vector((0, 0, 1)) + r * lean).normalized()
        n0 = r + Vector((rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), 0.0))
        nrm = (n0 - up * n0.dot(up)).normalized()
        right = up.cross(nrm).normalized()
        h = rng.uniform(0.31, 0.38)
        w = rng.uniform(0.38, 0.46)
        base = Vector((r.x * rad, r.y * rad, 0.0))
        ctr = base + up * (h * 0.5 - 0.008)
        add_card(mb, ctr, right, up, w, h, A.cell(k % 4), mat=0, cols=3, rows=3, cup=rng.uniform(-0.10, 0.04), arch=rng.uniform(0.02, 0.08))
    return mb


# ============================================================================
#  ROCK — 苔石 : mossy boulder ~1.5 m + two companion stones
# ============================================================================
def add_boulder(mb, center, radii, seed, subdiv=3, uv_scale=1.5, uv_off=(0.0, 0.0), mat=0):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    rng = random.Random(seed)
    off = Vector((rng.uniform(0, 20), rng.uniform(0, 20), rng.uniform(0, 20)))
    pts = []
    for v in bm.verts:
        d = v.co.normalized()
        n1 = mnoise.noise(d * 1.35 + off)
        n2 = mnoise.noise(d * 3.1 + off * 1.7)
        n3 = mnoise.noise(d * 7.3 + off * 0.4)
        f = 1.0 + 0.20 * n1 + 0.10 * n2 + 0.035 * n3
        pts.append(Vector((d.x * radii[0] * f, d.y * radii[1] * f, d.z * radii[2] * f)))
    zmin = min(p.z for p in pts)
    verts = []
    for p in pts:
        z = p.z - zmin
        if z < 0.04:
            z = 0.0
        verts.append(Vector((center.x + p.x, center.y + p.y, center.z + z)))
    base = len(mb.verts)
    mb.verts.extend(verts)

    def uv_for(p, n):
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        if ax >= ay and ax >= az:
            u, v = p.y, p.z
        elif ay >= az:
            u, v = p.x, p.z
        else:
            u, v = p.x, p.y
        return (u / uv_scale + uv_off[0], v / uv_scale + uv_off[1])

    for f in bm.faces:
        idx = [base + v.index for v in f.verts]
        uvs = [uv_for(verts[v.index], v.co.normalized()) for v in f.verts]
        mb.add_face(idx, uvs, mat=mat, smooth=True)
    bm.free()


def build_rock(rng, mats):
    mb = MB()
    add_boulder(mb, Vector((0, 0, 0)), (0.72, 0.60, 0.55), seed=11, subdiv=4, uv_scale=1.45, uv_off=(0.13, 0.21))
    add_boulder(mb, Vector((0.66, 0.30, 0)), (0.34, 0.29, 0.25), seed=23, subdiv=3, uv_scale=1.45, uv_off=(0.52, 0.37))
    add_boulder(mb, Vector((-0.62, 0.34, 0)), (0.24, 0.22, 0.17), seed=37, subdiv=3, uv_scale=1.45, uv_off=(0.77, 0.61))
    return mb


# ============================================================================
#  species table
# ============================================================================
SPECIES = [
    dict(key="pine", root="Pine", leaf_name="Pine_Needles", leaf_tex="leaves_pine.png", wood_name="Pine_Bark", wood_tex="bark_pine.jpg",
         build=build_pine, seed=101, cutoff=0.42, leaf_rough=0.72, leaf_spec=0.14, wood_rough=0.92),
    dict(key="fir", root="Fir", leaf_name="Fir_Fronds", leaf_tex="leaves_fir.png", wood_name="Fir_Bark", wood_tex="bark_fir.jpg",
         build=build_fir, seed=102, cutoff=0.42, leaf_rough=0.70, leaf_spec=0.15, wood_rough=0.90),
    dict(key="maple", root="Maple", leaf_name="Maple_Leaves", leaf_tex="leaves_maple.png", wood_name="Maple_Bark", wood_tex="bark_maple.jpg",
         build=build_maple, seed=103, cutoff=0.40, leaf_rough=0.70, leaf_spec=0.15, wood_rough=0.86),
    dict(key="ginkgo", root="Ginkgo", leaf_name="Ginkgo_Leaves", leaf_tex="leaves_ginkgo.png", wood_name="Ginkgo_Bark", wood_tex="bark_ginkgo.jpg",
         build=build_ginkgo, seed=104, cutoff=0.40, leaf_rough=0.70, leaf_spec=0.15, wood_rough=0.88),
    dict(key="camphor", root="Camphor", leaf_name="Camphor_Leaves", leaf_tex="leaves_camphor.png", wood_name="Camphor_Bark", wood_tex="bark_camphor.jpg",
         build=build_camphor, seed=105, cutoff=0.40, leaf_rough=0.62, leaf_spec=0.22, wood_rough=0.90),
    dict(key="willow", root="Willow", leaf_name="Willow_Strands", leaf_tex="leaves_willow.png", wood_name="Willow_Bark", wood_tex="bark_willow.jpg",
         build=build_willow, seed=106, cutoff=0.38, leaf_rough=0.72, leaf_spec=0.14, wood_rough=0.92),
    dict(key="bamboo", root="BambooClump", leaf_name="Bamboo_Leaves", leaf_tex="leaves_bamboo.png", wood_name="Bamboo_Culm", wood_tex="bamboo_culm.jpg",
         build=build_bamboo, seed=107, cutoff=0.40, leaf_rough=0.64, leaf_spec=0.18, wood_rough=0.45, wood_spec=0.45),
    dict(key="shrub", root="Shrub", leaf_name="Shrub_Leaves", leaf_tex="leaves_shrub.png", wood_name="Shrub_Bark", wood_tex="bark_shrub.jpg",
         build=build_shrub, seed=108, cutoff=0.40, leaf_rough=0.68, leaf_spec=0.16, wood_rough=0.90, wood_spec=0.2),
    dict(key="grass", root="GrassTuft", leaf_name="Grass_Blades", leaf_tex="leaves_grass.png", wood_name=None, wood_tex=None,
         build=build_grass, seed=109, cutoff=0.38, leaf_rough=0.78, leaf_spec=0.12),
    dict(key="reeds", root="ReedClump", leaf_name="Reed_Leaves", leaf_tex="leaves_reeds.png", wood_name=None, wood_tex=None,
         build=build_reeds, seed=110, cutoff=0.38, leaf_rough=0.78, leaf_spec=0.12),
    dict(key="flowers", root="Wildflowers", leaf_name="Wildflower_Clump", leaf_tex="leaves_flowers.png", wood_name=None, wood_tex=None,
         build=build_flowers, seed=111, cutoff=0.38, leaf_rough=0.76, leaf_spec=0.12),
    dict(key="rock", root="MossBoulder", leaf_name=None, leaf_tex=None, wood_name="Rock_Moss", wood_tex="rock_moss.jpg",
         build=build_rock, seed=112, wood_rough=0.88, wood_spec=0.28),
]


# ============================================================================
#  export + GLB patch
# ============================================================================
def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def export_species(mb, mats, root_name, key, out_path):
    me = mb.build(key + "_mesh", mats)
    mesh_ob = bpy.data.objects.new(root_name + "_Mesh", me)
    root = bpy.data.objects.new(root_name, None)
    bpy.context.scene.collection.objects.link(root)
    bpy.context.scene.collection.objects.link(mesh_ob)
    mesh_ob.parent = root
    root.empty_display_size = 0.3
    root["asset"] = "vegetation/" + key
    root["up"] = "+Y (glTF)"
    root["origin"] = "ground centre, y=0"
    root["units"] = "metres"
    bpy.ops.object.select_all(action='DESELECT')
    root.select_set(True)
    mesh_ob.select_set(True)
    bpy.context.view_layer.objects.active = root
    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format='GLB',
        use_selection=True,
        export_apply=True,
        export_yup=True,
        export_cameras=False,
        export_lights=False,
        export_animations=False,
        export_skins=False,
        export_morph=False,
        export_texcoords=True,
        export_normals=True,
        export_tangents=False,
        export_materials='EXPORT',
        export_image_format='AUTO',
        export_extras=True,
        export_attributes=False,
        export_vertex_color='NONE',
    )
    bpy.ops.object.select_all(action='DESELECT')


def patch_glb(path, leaf_cutoffs):
    """enforce alphaMode=MASK / alphaCutoff / doubleSided + REPEAT samplers directly in GLB JSON."""
    with open(path, 'rb') as f:
        data = f.read()
    magic, ver, total = struct.unpack_from('<4sII', data, 0)
    assert magic == b'glTF', "not a GLB"
    off = 12
    chunks = []
    while off < total:
        clen, ctype = struct.unpack_from('<II', data, off)
        chunks.append((ctype, data[off + 8:off + 8 + clen]))
        off += 8 + clen
    js = json.loads(chunks[0][1].decode('utf-8'))
    changed = []
    for m in js.get('materials', []):
        nm = m.get('name', '')
        if nm in leaf_cutoffs:
            m['alphaMode'] = 'MASK'
            m['alphaCutoff'] = leaf_cutoffs[nm]
            m['doubleSided'] = True
            changed.append(nm)
        else:
            m['doubleSided'] = False
    for s in js.get('samplers', []):
        s['wrapS'] = 10497
        s['wrapT'] = 10497
        s['magFilter'] = 9729
        s['minFilter'] = 9987
    jb = json.dumps(js, separators=(',', ':'), ensure_ascii=False).encode('utf-8')
    jb += b' ' * ((4 - len(jb) % 4) % 4)
    out = bytearray(struct.pack('<4sII', b'glTF', 2, 0))
    out += struct.pack('<II', len(jb), 0x4E4F534A) + jb
    for ctype, cdata in chunks[1:]:
        pad = (4 - len(cdata) % 4) % 4
        out += struct.pack('<II', len(cdata), ctype) + cdata + b'\x00' * pad
    struct.pack_into('<I', out, 8, len(out))
    with open(path, 'wb') as f:
        f.write(out)
    return changed


# ============================================================================
#  main
# ============================================================================
def main():
    t0 = time.time()
    print("=" * 78)
    print("VEGETATION BUILD — Jiangnan vegetation pack (Blender %s)" % bpy.app.version_string)
    print("=" * 78)
    stats_all = {}
    if os.path.exists(STATS_PATH):
        try:
            with open(STATS_PATH, 'r', encoding='utf-8') as f:
                stats_all = json.load(f)
        except Exception:
            stats_all = {}
    for sp in SPECIES:
        key = sp['key']
        if ONLY and key not in ONLY:
            continue
        t1 = time.time()
        reset_scene()
        rng = random.Random(sp['seed'])
        mats = []
        if sp.get('wood_tex'):
            mats.append(new_bark_mat(sp['wood_name'], sp['wood_tex'], rough=sp.get('wood_rough', 0.9), spec=sp.get('wood_spec', 0.22)))
        elif sp.get('wood_name'):
            # plain-colour wood (shrub twigs) — no texture needed
            mat = bpy.data.materials.new(sp['wood_name'])
            mat.use_nodes = True
            bsdf = mat.node_tree.nodes.get("Principled BSDF")
            bsdf.inputs['Base Color'].default_value = (0.115, 0.075, 0.045, 1.0)
            bsdf.inputs['Roughness'].default_value = sp.get('wood_rough', 0.9)
            bsdf.inputs['Specular IOR Level'].default_value = 0.2
            mat.use_backface_culling = True
            mats.append(mat)
        leaf_idx = None
        if sp.get('leaf_tex'):
            mats.append(new_leaf_mat(sp['leaf_name'], sp['leaf_tex'], cutoff=sp['cutoff'], rough=sp.get('leaf_rough', 0.62), spec=sp.get('leaf_spec', 0.30)))
            leaf_idx = len(mats) - 1
        mb = sp['build'](rng, mats)
        # rewrite material indices: builders assume foliage = last material
        # (foliage builders already use mat = len(mats)-1 or 1; normalise here)
        if leaf_idx is not None and leaf_idx != 1 and sp.get('wood_tex') is None and sp.get('wood_name') is None:
            # single-material plants use mat 0 -> fine
            pass
        out_path = os.path.join(OUT_DIR, key + ".glb")
        export_species(mb, mats, sp['root'], key, out_path)
        patched = []
        if not NO_PATCH:
            pm = {}
            if sp.get('leaf_name'):
                pm[sp['leaf_name']] = sp['cutoff']
            patched = patch_glb(out_path, pm)
        size = os.path.getsize(out_path)
        # bbox in Blender coordinates
        xs = [v.x for v in mb.verts]
        ys = [v.y for v in mb.verts]
        zs = [v.z for v in mb.verts]
        bbox = [[min(xs), min(ys), min(zs)], [max(xs), max(ys), max(zs)]]
        st = dict(key=key, file=key + ".glb", root=sp['root'], tris=mb.tris, verts=len(mb.verts), cards=mb.cards,
                  tubes=mb.tubes, bbox_blender=[[round(c, 3) for c in bbox[0]], [round(c, 3) for c in bbox[1]]],
                  height=round(zs_max(zs) - min(0.0, min(zs)), 3), bytes=size,
                  materials=[m.name for m in mats], leaf_mats=[sp['leaf_name']] if sp.get('leaf_name') else [],
                  cutoff=sp.get('cutoff'), patched=patched)
        stats_all[key] = st
        with open(STATS_PATH, 'w', encoding='utf-8') as f:
            json.dump(stats_all, f, indent=1)
        print("[build] %-8s tris=%5d verts=%5d cards=%3d tubes=%4d  H=%.2f  W=%.2f  GLB=%7.1f KB  (%.1fs) patched=%s" % (
            key, mb.tris, len(mb.verts), mb.cards, mb.tubes, st['height'], max(xs) - min(xs), size / 1024.0, time.time() - t1, patched))
    keys = [k for k in stats_all if (not ONLY or k in ONLY)]
    tot_tris = sum(stats_all[k]['tris'] for k in keys)
    tot_bytes = sum(stats_all[k]['bytes'] for k in keys)
    print("[build] TOTAL tris=%d  GLB bytes=%.2f MB  (%.1fs)" % (tot_tris, tot_bytes / 1048576.0, time.time() - t0))


def zs_max(zs):
    return max(zs)


if __name__ == "__main__":
    main()
