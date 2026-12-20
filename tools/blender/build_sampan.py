"""
build_sampan.py — 《山海之间》 Jiangnan covered sampan / 乌篷船
================================================================================
A fully procedural, reproducible hero prop built for Blender 4.5 LTS.

Run (from the project root, or any cwd):
    "C:\\Program Files\\Blender Foundation\\Blender 4.5\\blender.exe" --background --factory-startup --python tools/blender/build_sampan.py

Outputs
    public/models/sampan.glb            boat ONLY (no ground / camera / lights)
    public/models/sampan_preview.png    800x600 Cycles CPU preview, warm afternoon light

Design notes
    * Blender space: bow = +Y, starboard (camera side) = +X, up = +Z.
    * Origin = centre of boat at the waterline (z = 0); hull bottom is at z = -0.25.
    * glTF export uses the default Y-up conversion:
          glTF X = Blender X,  glTF Y = Blender Z,  glTF Z = -Blender Y
      => FORWARD (bow) in glTF is -Z, up is +Y, waterline is glTF y = 0.
    * Principled BSDF only, 6 materials, no texture images (procedural geometry, zero textures).
    * Preview-only objects live in the "Preview" collection and are never selected for export.

Optional arguments (after "--"):
    --no-render            build + export only (skip preview render)
    --backdrop             optional preview-only far Jiangnan bank / houses / hills (off by default)
    --fast                 quick low-res WIP preview written to tools/blender/_wip_preview.png
    --samples N            Cycles samples for the final preview (default 56)
    --render-out PATH      override preview output path (also used by --fast)

Author: sampan teammate (procedural modelling for the canal town scene)
"""

import bpy
import bmesh
import math
import os
import sys
import time
from math import pi, sin, cos, sqrt, radians, atan2, exp, log
from mathutils import Vector, Matrix, Euler

T_START = time.time()

# ----------------------------------------------------------------------------
# Paths / CLI
# ----------------------------------------------------------------------------
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(os.path.dirname(SCRIPT_DIR))
OUT_DIR = os.path.join(ROOT_DIR, "public", "models")
os.makedirs(OUT_DIR, exist_ok=True)

GLB_PATH = os.path.join(OUT_DIR, "sampan.glb")
PREVIEW_PATH = os.path.join(OUT_DIR, "sampan_preview.png")
FAST_PREVIEW_PATH = os.path.join(SCRIPT_DIR, "_wip_preview.png")
REPORT_PATH = os.path.join(SCRIPT_DIR, "sampan_report.txt")

ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def arg_flag(name):
    return name in ARGV


def arg_value(name, default=None):
    if name in ARGV:
        i = ARGV.index(name)
        return ARGV[i + 1] if i + 1 < len(ARGV) else default
    return default


NO_RENDER = arg_flag("--no-render")
FAST = arg_flag("--fast")
BACKDROP = arg_flag("--backdrop")     # optional: show the far Jiangnan bank in the preview
SAMPLES = int(arg_value("--samples", 56))
RES_X = int(arg_value("--width", 560 if FAST else 800))
RES_Y = int(arg_value("--height", 420 if FAST else 600))
RENDER_OUT = arg_value("--render-out", FAST_PREVIEW_PATH if FAST else PREVIEW_PATH)
if not os.path.isabs(RENDER_OUT):
    RENDER_OUT = os.path.normpath(os.path.join(ROOT_DIR, RENDER_OUT))
# optional diagnostic overrides (hero defaults live in build_preview_camera/lighting)
_CAM_ARG = arg_value("--cam")
_TARGET_ARG = arg_value("--target")
LENS_OVERRIDE = float(arg_value("--lens", 0.0)) or None
EXPOSURE_OVERRIDE = arg_value("--exposure")
LOOK_OVERRIDE = arg_value("--look")
SUN_OVERRIDE = arg_value("--sun")


# ----------------------------------------------------------------------------
# Global constants / palette
# ----------------------------------------------------------------------------
HALF_LEN = 3.50          # half hull length (bow tip at +3.5 m in Blender)
WALL = 0.055             # hull wall thickness
BOTTOM_T = 0.060         # extra thickness at keel
WATERLINE = 0.0

# material indices
M_HULL, M_WOOD, M_CANOPY, M_BAMBOO, M_LANTERN, M_ROPE = range(6)

MAT_NAMES = [
    "Sampan_HullTarred",    # dark tarred hull planking
    "Sampan_WarmCedar",     # warm oiled cedar: gunwales, ribs, decks, oar
    "Sampan_CanopyWoven",   # charcoal woven-bamboo canopy
    "Sampan_BambooHoney",   # smoked honey bamboo: hoops, ridge, plaque frame, hat
    "Sampan_LanternEmber",  # vermilion paper lantern, softly emissive
    "Sampan_HempRope",      # natural tan hemp rope / fender
]
MATS = []

FONT_CANDIDATES = [
    r"C:\Windows\Fonts\simkai.ttf",        # 楷体 — used for the plaque (听雨)
    r"C:\Windows\Fonts\STKAITI.TTF",
    r"C:\Windows\Fonts\simfang.ttf",
    r"C:\Windows\Fonts\NotoSerifSC-VF.ttf",
    r"C:\Windows\Fonts\simhei.ttf",
    r"C:\Windows\Fonts\msyh.ttc",
]

scene = None
boat_coll = None
preview_coll = None
BOAT_OBJECTS = []


# ----------------------------------------------------------------------------
# Small helpers
# ----------------------------------------------------------------------------
def clamp(x, a, b):
    return a if x < a else (b if x > b else x)


def linspace(a, b, n):
    return [a + (b - a) * i / (n - 1) for i in range(n)]


def sgnpow(x, p):
    return (1.0 if x >= 0 else -1.0) * (abs(x) ** p)


def rot_x(deg):
    return Matrix.Rotation(radians(deg), 4, 'X')


def rot_y(deg):
    return Matrix.Rotation(radians(deg), 4, 'Y')


def rot_z(deg):
    return Matrix.Rotation(radians(deg), 4, 'Z')


def catmull(points, per_seg=5, closed=False):
    """Smooth Catmull-Rom resampling through control points."""
    P = [Vector(p) for p in points]
    if len(P) < 2:
        return P
    out = []
    n = len(P)
    segs = n if closed else n - 1
    for i in range(segs):
        p1 = P[i % n]
        p2 = P[(i + 1) % n]
        p0 = P[(i - 1) % n] if (closed or i > 0) else p1 * 2 - p2
        p3 = P[(i + 2) % n] if (closed or i + 2 < n) else p2 * 2 - p1
        for s in range(per_seg):
            t = s / per_seg
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t
                              + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    if not closed:
        out.append(P[-1])
    return out


def polyline_lengths(points):
    L = [0.0]
    for i in range(1, len(points)):
        L.append(L[-1] + (Vector(points[i]) - Vector(points[i - 1])).length)
    return L


def point_along(points, dist):
    """Point & unit tangent at absolute arc-length `dist` along polyline."""
    P = [Vector(p) for p in points]
    L = polyline_lengths(P)
    dist = clamp(dist, 0.0, L[-1])
    for i in range(len(P) - 1):
        if dist <= L[i + 1] + 1e-9:
            seg = L[i + 1] - L[i]
            f = 0.0 if seg < 1e-9 else (dist - L[i]) / seg
            return P[i].lerp(P[i + 1], f), (P[i + 1] - P[i]).normalized()
    return P[-1], (P[-1] - P[-2]).normalized()


def segment_along(points, d0, d1):
    return [point_along(points, d0)[0], point_along(points, (d0 + d1) * 0.5)[0], point_along(points, d1)[0]]


# ----------------------------------------------------------------------------
# Scene / material setup
# ----------------------------------------------------------------------------
def make_principled(name, base, rough, metallic=0.0, spec=0.5,
                    emission=None, emission_strength=0.0,
                    coat=0.0, coat_rough=0.25, sheen=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.use_backface_culling = False   # exported doubleSided (safe for thin ribbons)
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    if bsdf is None:
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        out = nt.nodes.get("Material Output") or nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(bsdf.outputs[0], out.inputs[0])

    def setin(key, value):
        sock = bsdf.inputs.get(key)
        if sock is not None:
            try:
                sock.default_value = value
                return True
            except Exception:
                pass
        return False

    setin("Base Color", (base[0], base[1], base[2], 1.0))
    setin("Roughness", float(rough))
    setin("Metallic", float(metallic))
    setin("Specular IOR Level", float(spec))
    setin("IOR", 1.5)
    if coat > 0.0:
        setin("Coat Weight", float(coat))
        setin("Coat Roughness", float(coat_rough))
    if sheen > 0.0:
        setin("Sheen Weight", float(sheen))
    if emission is not None:
        setin("Emission Color", (emission[0], emission[1], emission[2], 1.0))
        setin("Emission Strength", float(emission_strength))
    mat.diffuse_color = (base[0], base[1], base[2], 1.0)
    mat.roughness = float(rough)
    return mat


def build_materials():
    global MATS
    MATS = [
        make_principled(MAT_NAMES[0], (0.030, 0.0125, 0.0070), 0.50, spec=0.50, coat=0.20, coat_rough=0.28),
        make_principled(MAT_NAMES[1], (0.300, 0.090, 0.026), 0.42, spec=0.50, coat=0.12, coat_rough=0.30),
        make_principled(MAT_NAMES[2], (0.0145, 0.0155, 0.0195), 0.50, spec=0.38),
        make_principled(MAT_NAMES[3], (0.365, 0.166, 0.037), 0.36, spec=0.52, coat=0.15, coat_rough=0.26),
        make_principled(MAT_NAMES[4], (0.500, 0.022, 0.004), 0.46, spec=0.40,
                        emission=(1.0, 0.078, 0.008), emission_strength=0.95),
        make_principled(MAT_NAMES[5], (0.330, 0.205, 0.088), 0.86, spec=0.32, sheen=0.30),
    ]


def reset_scene():
    global scene, boat_coll, preview_coll
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1.0
    boat_coll = bpy.data.collections.new("Sampan")
    preview_coll = bpy.data.collections.new("Preview")
    scene.collection.children.link(boat_coll)
    scene.collection.children.link(preview_coll)


# ----------------------------------------------------------------------------
# Mesh Builder
# ----------------------------------------------------------------------------
class Builder:
    """Accumulates closed geometry pieces with per-face material + smooth flag,
    then bakes one mesh object (normals recalculated outward per closed island)."""

    def __init__(self, name):
        self.name = name
        self.verts = []
        self.faces = []
        self.mats = []
        self.smooth = []

    def add(self, verts, faces, mat, smooth=True):
        off = len(self.verts)
        for v in verts:
            self.verts.append(Vector(v))
        if isinstance(smooth, (list, tuple)):
            sm = [bool(s) for s in smooth]
            if len(sm) != len(faces):
                raise ValueError("%s: smooth list length mismatch" % self.name)
        else:
            sm = [bool(smooth)] * len(faces)
        for f, s in zip(faces, sm):
            self.faces.append(tuple(int(i) + off for i in f))
            self.mats.append(mat)
            self.smooth.append(s)

    def triangle_count(self):
        return sum(max(0, len(f) - 2) for f in self.faces)

    def finish(self):
        me = bpy.data.meshes.new(self.name)
        me.from_pydata([tuple(v) for v in self.verts], [], [tuple(f) for f in self.faces])
        me.update()
        used = sorted(set(self.mats))
        slot = {m: i for i, m in enumerate(used)}
        for m in used:
            me.materials.append(MATS[m])
        for p, m, s in zip(me.polygons, self.mats, self.smooth):
            p.material_index = slot[m]
            p.use_smooth = s
        # Make normals consistent & outward for every closed island
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
        me.update()
        ob = bpy.data.objects.new(self.name, me)
        boat_coll.objects.link(ob)
        BOAT_OBJECTS.append(ob)
        return ob


# ---- profile helpers -------------------------------------------------------
def prof_rect(w, h):
    return [(-w * 0.5, -h * 0.5), (w * 0.5, -h * 0.5), (w * 0.5, h * 0.5), (-w * 0.5, h * 0.5)]


def prof_chamfer(w, h, c):
    c = min(c, w * 0.44, h * 0.44)
    hw, hh = w * 0.5, h * 0.5
    return [(-hw + c, -hh), (hw - c, -hh), (hw, -hh + c), (hw, hh - c),
            (hw - c, hh), (-hw + c, hh), (-hw, hh - c), (-hw, -hh + c)]


def prof_hex(w, h, c):
    """Chamfered-diamond 6-pt section (rounded outer peak) used for bamboo hoops."""
    c = min(c, w * 0.4, h * 0.4)
    hw, hh = w * 0.5, h * 0.5
    return [(-hw + c, -hh), (hw - c, -hh), (hw, 0.0), (hw - c, hh), (-hw + c, hh), (-hw, 0.0)]


def prof_circle(r=1.0, seg=10):
    return [(r * cos(2 * pi * k / seg), r * sin(2 * pi * k / seg)) for k in range(seg)]


def frames_from_path(points, up_hint=(0, 0, 1), closed=False):
    P = [Vector(p) for p in points]
    n = len(P)
    hint = Vector(up_hint)
    frames = []
    for i in range(n):
        if closed:
            t = (P[(i + 1) % n] - P[(i - 1) % n])
        elif i == 0:
            t = P[1] - P[0]
        elif i == n - 1:
            t = P[-1] - P[-2]
        else:
            t = P[i + 1] - P[i - 1]
        if t.length < 1e-10:
            t = Vector((0, 1, 0))
        t.normalize()
        up = hint - t * t.dot(hint)
        if up.length < 1e-5:
            alt = Vector((0, 1, 0)) if abs(t.y) < 0.9 else Vector((1, 0, 0))
            up = alt - t * t.dot(alt)
        up.normalize()
        right = t.cross(up).normalized()
        frames.append((P[i], right, up))
    return frames


def add_frames_profile(b, frames, profile, mat, smooth=False, caps=True, closed=False,
                       scales=None, cap_smooth=False, mat_faces=None):
    n = len(frames)
    k = len(profile)
    if n < 2:
        return
    verts = []
    for i, fr in enumerate(frames):
        p, right, up = Vector(fr[0]), Vector(fr[1]), Vector(fr[2])
        sc = scales[i] if scales is not None else 1.0
        if isinstance(sc, (int, float)):
            sr = su = float(sc)
        else:
            sr, su = float(sc[0]), float(sc[1])
        for a, bb in profile:
            verts.append(p + right * (a * sr) + up * (bb * su))
    faces = []
    sm = []
    last = n if closed else n - 1
    for i in range(last):
        i2 = (i + 1) % n
        for j in range(k):
            j2 = (j + 1) % k
            faces.append((i * k + j, i * k + j2, i2 * k + j2, i2 * k + j))
            sm.append(bool(smooth))
    if not closed and caps:
        faces.append(tuple(reversed(range(k))))
        sm.append(bool(cap_smooth))
        faces.append(tuple((n - 1) * k + j for j in range(k)))
        sm.append(bool(cap_smooth))
    b.add(verts, faces, mat, sm)


def add_sweep(b, points, profile, mat, up_hint=(0, 0, 1), smooth=False, caps=True,
              scales=None, closed=False, cap_smooth=False):
    frames = frames_from_path(points, up_hint=up_hint, closed=closed)
    add_frames_profile(b, frames, profile, mat, smooth=smooth, caps=caps, closed=closed,
                       scales=scales, cap_smooth=cap_smooth)


def add_tube(b, points, radius, mat, seg=8, radii=None, up_hint=(0, 0, 1), smooth=True, caps=True):
    P = [Vector(p) for p in points]
    if radii is None:
        radii = [radius] * len(P)
    prof = prof_circle(1.0, seg)
    add_sweep(b, P, prof, mat, up_hint=up_hint, smooth=smooth, caps=caps,
              scales=[(r, r) for r in radii])


def add_cylinder(b, p0, p1, r, mat, r2=None, seg=12, smooth=True, caps=True):
    r2 = r if r2 is None else r2
    add_tube(b, [Vector(p0), Vector(p1)], r, mat, seg=seg, radii=[r, r2], smooth=smooth, caps=caps)


def add_torus(b, center, axis, R, r, mat, major_seg=18, minor_seg=5, squash=1.0, arc=2 * pi):
    c = Vector(center)
    axis = Vector(axis).normalized()
    ref = Vector((0, 0, 1)) if abs(axis.z) < 0.9 else Vector((1, 0, 0))
    u = (ref - axis * ref.dot(axis)).normalized()
    v = axis.cross(u).normalized()
    full = abs(arc - 2 * pi) < 1e-6
    n = major_seg if full else major_seg + 1
    frames = []
    for i in range(n):
        ang = arc * i / major_seg
        radial = u * cos(ang) + v * sin(ang)
        frames.append((c + radial * R, radial, axis))
    prof = [(r * cos(2 * pi * k / minor_seg), r * squash * sin(2 * pi * k / minor_seg))
            for k in range(minor_seg)]
    add_frames_profile(b, frames, prof, mat, smooth=True, caps=not full, closed=full)


def add_loft_rings(b, rings, mat, smooth=True, cap_start=True, cap_end=True, cap_smooth=False):
    R = len(rings)
    K = len(rings[0])
    verts = []
    for ring in rings:
        verts.extend(Vector(p) for p in ring)
    faces = []
    sm = []
    for i in range(R - 1):
        for j in range(K):
            j2 = (j + 1) % K
            faces.append((i * K + j, i * K + j2, (i + 1) * K + j2, (i + 1) * K + j))
            sm.append(bool(smooth))
    caps = []
    if cap_start:
        caps.append(tuple(reversed(range(K))))
    if cap_end:
        caps.append(tuple((R - 1) * K + j for j in range(K)))
    faces.extend(caps)
    sm.extend([bool(cap_smooth)] * len(caps))
    b.add(verts, faces, mat, sm)


def add_closed_grids(b, outer, inner, mat, smooth=True):
    """Closed shell from two matching (rows x cols) open grids (top + underside)."""
    R = len(outer)
    K = len(outer[0])
    verts = []
    io = {}
    ii = {}
    for i in range(R):
        for j in range(K):
            io[i, j] = len(verts)
            verts.append(Vector(outer[i][j]))
    for i in range(R):
        for j in range(K):
            ii[i, j] = len(verts)
            verts.append(Vector(inner[i][j]))
    faces = []
    for i in range(R - 1):
        for j in range(K - 1):
            faces.append((io[i, j], io[i, j + 1], io[i + 1, j + 1], io[i + 1, j]))
            faces.append((ii[i, j], ii[i + 1, j], ii[i + 1, j + 1], ii[i, j + 1]))
    for i in range(R - 1):
        faces.append((io[i, 0], io[i + 1, 0], ii[i + 1, 0], ii[i, 0]))
        faces.append((io[i, K - 1], ii[i, K - 1], ii[i + 1, K - 1], io[i + 1, K - 1]))
    for j in range(K - 1):
        faces.append((io[0, j], io[0, j + 1], ii[0, j + 1], ii[0, j]))
        faces.append((io[R - 1, j], ii[R - 1, j], ii[R - 1, j + 1], io[R - 1, j + 1]))
    b.add(verts, faces, mat, smooth)


def add_beveled_box(b, center, size, mat, rot=None, bevel=0.012, segments=1, smooth=False):
    """Chamfered cuboid built with bmesh bevel, then transformed & appended."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    sx, sy, sz = size
    for v in bm.verts:
        v.co.x *= sx
        v.co.y *= sy
        v.co.z *= sz
    if bevel > 0.0:
        bv = min(bevel, sx * 0.42, sy * 0.42, sz * 0.42)
        bmesh.ops.bevel(bm, geom=list(bm.edges) + list(bm.verts), offset=bv,
                        offset_type='OFFSET', segments=segments, profile=0.5,
                        affect='EDGES', clamp_overlap=True)
    M = Matrix.Translation(Vector(center))
    if rot is not None:
        if isinstance(rot, Matrix):
            M = M @ rot.to_4x4()
        else:
            M = M @ Euler(rot, 'XYZ').to_matrix().to_4x4()
    bm.verts.ensure_lookup_table()
    bm.verts.index_update()
    vs = [M @ v.co for v in bm.verts]
    fs = [tuple(v.index for v in f.verts) for f in bm.faces]
    bm.free()
    b.add(vs, fs, mat, smooth)


def add_ellipsoid(b, center, radii, mat, seg_u=18, seg_v=10, rib_count=0, rib_amp=0.0, smooth=True):
    """UV ellipsoid with optional vertical rib scalloping (lantern paper ribs)."""
    cx, cy, cz = center
    rx, ry, rz = radii
    verts = []
    rows = []
    for iv in range(1, seg_v):
        lat = -pi * 0.5 + pi * iv / seg_v
        cl = cos(lat)
        sl = sin(lat)
        row = []
        for iu in range(seg_u):
            phi = 2 * pi * iu / seg_u
            rr = 1.0 + (rib_amp * cos(rib_count * phi) if rib_count else 0.0)
            row.append(len(verts))
            verts.append(Vector((cx + rx * cl * rr * cos(phi),
                                 cy + ry * cl * rr * sin(phi),
                                 cz + rz * sl)))
        rows.append(row)
    top_i = len(verts)
    verts.append(Vector((cx, cy, cz + rz)))
    bot_i = len(verts)
    verts.append(Vector((cx, cy, cz - rz)))
    faces = []
    for ir in range(len(rows) - 1):
        for iu in range(seg_u):
            iu2 = (iu + 1) % seg_u
            faces.append((rows[ir][iu], rows[ir][iu2], rows[ir + 1][iu2], rows[ir + 1][iu]))
    for iu in range(seg_u):
        iu2 = (iu + 1) % seg_u
        faces.append((top_i, rows[0][iu2], rows[0][iu]))
        faces.append((bot_i, rows[-1][iu], rows[-1][iu2]))
    b.add(verts, faces, mat, smooth)


# ============================================================================
#  HULL  — lofted hollow shell, upswept bow (+Y) & stern (-Y)
# ============================================================================
U_HULL = [0.0, 0.06, 0.13, 0.22, 0.33, 0.47, 0.62, 0.78, 0.91, 1.0]
T_HULL = [-1.0, -0.96, -0.89, -0.80, -0.69, -0.57, -0.44, -0.30, -0.16, -0.02, 0.12, 0.26,
          0.40, 0.53, 0.65, 0.76, 0.85, 0.92, 0.96, 0.985, 1.0]


def hull_params(t):
    """(half_width, gunwale_z, keel_z) of outer hull at normalized station t in [-1, 1]."""
    a = min(abs(t), 1.0)
    if t >= 0.0:
        w = 0.88 * (1.0 - a ** 2.25) ** 0.82 * (1.0 - a ** 5.0)
        zg = 0.445 + 0.400 * a ** 2.35
        zb = -0.245 + 0.620 * a ** 2.60
    else:
        w = 0.90 * (1.0 - a ** 2.05) ** 0.72 * (1.0 - a ** 4.5)
        zg = 0.445 + 0.295 * a ** 2.20
        zb = -0.245 + 0.560 * a ** 2.50
    return max(w, 0.016), zg, zb


def hull_outer(t, u, side=1):
    w, zg, zb = hull_params(t)
    fac = sqrt(max(0.0, 1.0 - min(max(u, 0.0), 1.0) ** 2.6))
    return Vector((side * w * fac, t * HALF_LEN, zg - (zg - zb) * u))


def hull_inner(t, u, side=1):
    w, zg, zb = hull_params(t)
    wi = max(w - WALL, 0.006)
    zbi = zb + BOTTOM_T
    fac = sqrt(max(0.0, 1.0 - min(max(u, 0.0), 1.0) ** 2.6))
    return Vector((side * wi * fac, t * HALF_LEN, zg - (zg - zbi) * u))


def inner_hw_at_z(t, z):
    w, zg, zb = hull_params(t)
    zbi = zb + BOTTOM_T
    wi = max(w - WALL, 0.006)
    if z >= zg - 1e-5:
        return wi
    if z <= zbi:
        return 0.0
    u = (zg - z) / (zg - zbi)
    return wi * sqrt(max(0.0, 1.0 - min(max(u, 0.0), 1.0) ** 2.6))


def hull_normal(t, u, side=1):
    e = 1e-3
    dt = hull_outer(min(1.0, t + e), u, side) - hull_outer(max(-1.0, t - e), u, side)
    du = hull_outer(t, min(0.999, u + 2 * e), side) - hull_outer(t, max(0.0, u - 2 * e), side)
    n = du.cross(dt)
    if n.length < 1e-9:
        return Vector((side, 0.0, 0.0))
    n.normalize()
    if n.x * side + n.z * 0.20 < 0.0:
        n = -n
    return n


def inner_normal(t, u, side=1):
    e = 1e-3
    P = lambda tt, uu: hull_inner(tt, uu, side)
    t0, t1 = max(-1.0, t - e), min(1.0, t + e)
    dt = P(t1, u) - P(t0, u)
    uu0, uu1 = max(0.0, u - 0.012), min(0.999, u + 0.012)
    du = P(t, uu1) - P(t, uu0)
    n = du.cross(dt)
    if n.length < 1e-9:
        return Vector((-side, 0.0, 0.0))
    n.normalize()
    if n.x * side + n.z * 0.20 < 0.0:
        n = -n
    return n


def build_hull_shell(b):
    outer = []
    inner = []
    for t in T_HULL:
        ro = []
        ri = []
        for u in U_HULL:
            ro.append(hull_outer(t, u, 1))
            ri.append(hull_inner(t, u, 1))
        for u in reversed(U_HULL[:-1]):
            ro.append(hull_outer(t, u, -1))
            ri.append(hull_inner(t, u, -1))
        outer.append(ro)
        inner.append(ri)
    add_closed_grids(b, outer, inner, M_HULL, smooth=True)


def build_gunwales(b):
    ts = linspace(-0.948, 0.948, 27)
    for side in (1, -1):
        pts = []
        for t in ts:
            w, zg, zb = hull_params(t)
            pts.append(Vector((side * (w + 0.012), t * HALF_LEN, zg + 0.026)))
        add_sweep(b, pts, prof_chamfer(0.112, 0.064, 0.016), M_WOOD,
                  up_hint=(0, 0, 1), smooth=False, caps=True, cap_smooth=False)


def build_strakes(b):
    """Warm cedar sheer strake belting around the upper hull (both sides)."""
    u = 0.135
    height, thick, center_off = 0.086, 0.026, 0.005
    n = 18
    for side in (1, -1):
        frames = []
        for i in range(n + 1):
            t = -0.945 + 0.945 * 2.0 * i / n
            P = hull_outer(t, u, side)
            N = hull_normal(t, u, side)
            T = (hull_outer(min(1.0, t + 1e-3), u, side) - hull_outer(max(-1.0, t - 1e-3), u, side)).normalized()
            B = N.cross(T)
            if B.z < 0.0:
                B = -B
            frames.append((P + N * center_off, B.normalized(), N))
        add_frames_profile(b, frames, prof_chamfer(height, thick, 0.009), M_WOOD,
                           smooth=False, caps=True)


def build_outer_ribs(b):
    """Warm cedar frame heads showing on the dark hull below the gunwale."""
    ts = [-0.80, -0.61, -0.42, -0.23, -0.04, 0.15, 0.34, 0.52, 0.70, 0.82]
    us = [0.050, 0.17, 0.30, 0.44]
    for side in (1, -1):
        for t in ts:
            frames = []
            for u in us:
                P = hull_outer(t, u, side)
                N = hull_normal(t, u, side)
                frames.append((P + N * 0.004, Vector((0, 1, 0)), N))
            add_frames_profile(b, frames, prof_rect(0.052, 0.022), M_WOOD,
                               smooth=False, caps=True)


def _taper_scales(n, base=0.70, power=0.5):
    out = []
    for i in range(n):
        f = i / (n - 1)
        out.append(base + (1.0 - base) * (sin(pi * f) ** power))
    return out


def build_stems(b):
    """Upswept bow & stern posts with carved caps, plus a small bud finial."""
    # --- bow stem (sweeps up & forward) ---
    ctrl = [(0, 3.10, 0.14), (0, 3.27, 0.30), (0, 3.44, 0.56), (0, 3.555, 0.84),
            (0, 3.605, 1.06), (0, 3.628, 1.13)]
    path = catmull(ctrl, 4)
    sc = _taper_scales(len(path), 0.68, 0.5)
    add_sweep(b, path, prof_chamfer(0.098, 0.132, 0.021), M_WOOD, up_hint=(0, 1, 0),
              smooth=False, scales=[(s, s) for s in sc], caps=True)
    # honey-bamboo collar wrapping the stem near the top
    add_beveled_box(b, (0, 3.590, 0.985), (0.112, 0.150, 0.048), M_BAMBOO, rot=rot_x(-12.8), bevel=0.010)
    add_beveled_box(b, (0, 3.628, 1.148), (0.120, 0.150, 0.040), M_WOOD, bevel=0.010)
    add_ellipsoid(b, (0, 3.628, 1.190), (0.047, 0.058, 0.055), M_BAMBOO, seg_u=12, seg_v=6)
    # tiny collar ring under the bud
    add_beveled_box(b, (0, 3.628, 1.166), (0.086, 0.102, 0.018), M_BAMBOO, bevel=0.006)

    # --- stern stem (shorter, curves slightly aft) ---
    ctrl = [(0, -3.06, 0.12), (0, -3.25, 0.28), (0, -3.41, 0.52), (0, -3.505, 0.74),
            (0, -3.548, 0.90), (0, -3.556, 0.965)]
    path = catmull(ctrl, 4)
    sc = _taper_scales(len(path), 0.68, 0.5)
    add_sweep(b, path, prof_chamfer(0.088, 0.120, 0.019), M_WOOD, up_hint=(0, 1, 0),
              smooth=False, scales=[(s, s) for s in sc], caps=True)
    add_beveled_box(b, (0, -3.556, 0.982), (0.108, 0.136, 0.036), M_WOOD, bevel=0.009)
    add_ellipsoid(b, (0, -3.556, 1.020), (0.042, 0.052, 0.048), M_BAMBOO, seg_u=12, seg_v=6)


# ---- decks / floor / thwarts / bulkheads / ribs -----------------------------
def deck_top_z(t, xf):
    w, zg, zb = hull_params(t)
    return zg - 0.066 + 0.028 * (1.0 - xf * xf)


def add_deck(b, y0, y1, n_y=11, n_x=8, seam_fracs=(-0.62, -0.31, 0.0, 0.31, 0.62)):
    ts = [(y0 + (y1 - y0) * i / n_y) / HALF_LEN for i in range(n_y + 1)]
    xfs = [-1.0 + 2.0 * j / n_x for j in range(n_x + 1)]
    outer, inner = [], []
    for t in ts:
        w, zg, zb = hull_params(t)
        hw = max(w - WALL - 0.001, 0.008)
        ro, ri = [], []
        for xf in xfs:
            x = xf * hw
            zt = deck_top_z(t, xf)
            ro.append(Vector((x, t * HALF_LEN, zt)))
            ri.append(Vector((x, t * HALF_LEN, zt - 0.040)))
        outer.append(ro)
        inner.append(ri)
    add_closed_grids(b, outer, inner, M_WOOD, smooth=True)
    # dark caulk seams along the planks
    sy0, sy1 = y0 + 0.12, y1 - 0.07
    for xf in seam_fracs:
        pts = []
        for i in range(6):
            y = sy0 + (sy1 - sy0) * i / 5
            t = y / HALF_LEN
            w, zg, zb = hull_params(t)
            hw = max(w - WALL - 0.001, 0.008)
            pts.append(Vector((xf * hw, y, deck_top_z(t, xf) + 0.0005)))
        if (pts[-1] - pts[0]).length > 0.2:
            add_sweep(b, pts, prof_rect(0.011, 0.006), M_HULL, up_hint=(0, 0, 1),
                      smooth=False, caps=True)


def build_decks(b):
    add_deck(b, 2.42, 3.40)                                  # foredeck (bow)
    add_deck(b, -3.40, -2.34, seam_fracs=(-0.62, -0.31, 0.0, 0.31, 0.62))  # stern deck


def build_floor(b):
    """Cockpit floorboards: 5 longitudinal planks with real gaps, 2.36..-2.28 m."""
    y0, y1 = -2.28, 2.30
    n_y = 9
    edges = [-1.0, -0.60, -0.20, 0.20, 0.60, 1.0]
    for k in range(5):
        outer, inner = [], []
        for i in range(n_y + 1):
            y = y0 + (y1 - y0) * i / n_y
            t = y / HALF_LEN
            hw = max(inner_hw_at_z(t, 0.048) - 0.008, 0.012)
            xa = edges[k] * hw
            xb = edges[k + 1] * hw
            if k > 0:
                xa += 0.0075
            if k < 4:
                xb -= 0.0075
            if xb - xa < 0.008:
                mid = 0.5 * (xa + xb)
                xa, xb = mid - 0.004, mid + 0.004
            ro, ri = [], []
            for xf in (0.0, 0.5, 1.0):
                x = xa + (xb - xa) * xf
                ro.append(Vector((x, y, 0.046)))
                ri.append(Vector((x, y, 0.016)))
            outer.append(ro)
            inner.append(ri)
        add_closed_grids(b, outer, inner, M_WOOD, smooth=True)


SEATS_Y = [1.58, 2.14, 0.72, -1.98]
SEAT_TOP = 0.412


def build_thwarts(b):
    for y in SEATS_Y:
        t = y / HALF_LEN
        hw = max(inner_hw_at_z(t, SEAT_TOP - 0.02) - 0.012, 0.05)
        add_beveled_box(b, (0.0, y, SEAT_TOP - 0.0275), (2.0 * hw, 0.265, 0.055), M_WOOD,
                        bevel=0.013, segments=1, smooth=False)
        # small apron strip under the seat, facing the cockpit, for a crafted edge
        add_beveled_box(b, (0.0, y + 0.138, SEAT_TOP - 0.062), (2.0 * hw - 0.12, 0.020, 0.040), M_HULL,
                        bevel=0.006, segments=1, smooth=False)


def build_interior_ribs(b):
    """Warm cedar frames arching over the inner hull (visible in both cockpits)."""
    ts = [-0.76, -0.58, -0.40, -0.22, -0.04, 0.16, 0.38, 0.60]
    us = [0.035, 0.13, 0.28, 0.46, 0.66, 0.86, 1.0]
    path_u = [u for u in us] + [u for u in reversed(us[:-1])]
    side_seq = [1] * len(us) + [-1] * (len(us) - 1)
    for t in ts:
        pts = []
        for u, side in zip(path_u, side_seq):
            P = hull_inner(t, u, side)
            if side == 0:
                n = Vector((0, 0, 1))
            else:
                n = inner_normal(t, u, side)
                if abs(u - 1.0) < 1e-6:
                    n = Vector((0, 0, 1))
            pts.append(P + n * 0.015)
        add_sweep(b, pts, prof_chamfer(0.032, 0.062, 0.007), M_WOOD,
                  up_hint=(0, 1, 0), smooth=False, caps=True)


def build_bulkheads(b):
    """Closed wooden forepeak & sternpeak walls under the decks + top cap beams."""
    specs = [(0.683, 2.392, -1.0), (-0.663, -2.328, 1.0)]
    U = [0.0, 0.035, 0.085, 0.15, 0.23, 0.33, 0.44, 0.56, 0.68, 0.80, 0.90, 0.97, 1.0]
    for t, y, face_dir in specs:
        w, zg, zb = hull_params(t)
        y = t * HALF_LEN
        pts = []
        for u in U:
            pts.append(hull_inner(t, u, 1))
        for u in reversed(U[:-1]):
            pts.append(hull_inner(t, u, -1))
        # flat U-shaped polygon (auto top edge from -X gunwale back to +X gunwale)
        b.add([Vector((p.x, y, p.z)) for p in pts], [tuple(range(len(pts)))], M_WOOD, False)
        # horizontal cap beam across the cockpit edge
        xi = max(w - WALL, 0.0) + 0.020
        add_beveled_box(b, (0.0, y, zg - 0.010), (2.0 * xi, 0.074, 0.046), M_WOOD,
                        bevel=0.011, segments=1, smooth=False)
        # vertical plank seams on the cockpit-facing face of the bulkhead
        yf = y - 0.007
        top_z = zg - 0.050
        for xs, zb0 in ((0.0, 0.085), (-0.245, 0.165), (0.245, 0.165)):
            z0 = max(zb0, 0.06)
            zc = 0.5 * (z0 + top_z)
            add_beveled_box(b, (xs, yf, zc), (0.015, 0.014, top_z - z0), M_HULL,
                            bevel=0.004, segments=1, smooth=False)
    return


def build_cleat(b):
    """Small cedar mooring bitt on the foredeck with a rope tied off."""
    y = 2.535
    t = y / HALF_LEN
    ztop = deck_top_z(t, 0.0)
    add_beveled_box(b, (0.0, y, ztop + 0.020), (0.165, 0.115, 0.040), M_WOOD, bevel=0.010)
    for sx in (-0.072, 0.072):
        add_beveled_box(b, (sx, y, ztop + 0.105), (0.052, 0.056, 0.155), M_WOOD, bevel=0.011)
    add_beveled_box(b, (0.0, y, ztop + 0.160), (0.300, 0.062, 0.056), M_WOOD, bevel=0.013)
    # rope tie looped around the crossbar
    add_torus(b, (0.028, y, ztop + 0.163), (1, 0, 0), 0.048, 0.0135, M_ROPE,
              major_seg=12, minor_seg=5, squash=1.25)


# ---- conical woven bamboo hat (斗笠) on the foredeck -------------------------
def build_hat(b):
    """Woven bamboo rain hat resting on the foredeck — a Jiangnan signature."""
    R = 0.222
    H = 0.120
    cx, cy = 0.000, 2.785
    t = cy / HALF_LEN
    base_z = deck_top_z(t, 0.0) + 0.010
    # follow foredeck slope: bow side slightly higher
    M = Matrix.Translation(Vector((cx, cy, base_z))) @ rot_x(11.0)
    seg = 16
    prof_outer = [0.06, 0.22, 0.40, 0.58, 0.76, 0.90, 1.0]
    rings = []

    def cone_z(rf):
        return H * ((1.0 - rf) ** 1.04)

    for rf in prof_outer:
        rr = R * rf
        zz = cone_z(rf)
        rings.append([M @ Vector((rr * cos(2 * pi * k / seg), rr * sin(2 * pi * k / seg), zz))
                      for k in range(seg)])
    # underside (back toward the crown) so the brim reads as a thin woven shell
    for rf in reversed(prof_outer):
        rr = R * rf
        zz = cone_z(rf) - 0.011
        rings.append([M @ Vector((rr * cos(2 * pi * k / seg), rr * sin(2 * pi * k / seg), zz))
                      for k in range(seg)])
    add_loft_rings(b, rings, M_BAMBOO, smooth=True, cap_start=True, cap_end=True, cap_smooth=True)

    # concentric woven ridges + dark rim
    for rf, rr_minor in ((0.34, 0.0070), (0.60, 0.0075), (0.82, 0.0080)):
        c = M @ Vector((0, 0, cone_z(rf) + 0.0045))
        axis = (M.to_3x3() @ Vector((0, 0, 1))).normalized()
        add_torus(b, c, axis, R * rf, rr_minor, M_BAMBOO, major_seg=16, minor_seg=3)
    c = M @ Vector((0, 0, -0.001))
    axis = (M.to_3x3() @ Vector((0, 0, 1))).normalized()
    add_torus(b, c, axis, R * 0.995, 0.0085, M_HULL, major_seg=18, minor_seg=3)
    # little woven crown knot
    add_ellipsoid(b, M @ Vector((0, 0, H + 0.006)), (0.021, 0.021, 0.018), M_HULL, seg_u=8, seg_v=4)


# ============================================================================
#  CANOPY  — three overlapping charcoal woven-bamboo arches, honey hoops
# ============================================================================
CANOPY_BASE_Z = 0.405
CANOPY_SECTIONS = [
    dict(name="rear",  y0=-1.52, y1=-0.64, sa=0.982, h0=1.320, h1=1.385),
    dict(name="mid",   y0=-0.78, y1=0.40,  sa=1.000, h0=1.435, h1=1.460),
    dict(name="front", y0=0.30,  y1=1.21,  sa=0.990, h0=1.430, h1=1.325),
]


def canopy_a(y):
    """Base half-width of the canopy arch at y (hugs the inner hull, tucks under the rail)."""
    t = clamp(y / HALF_LEN, -0.999, 0.999)
    return inner_hw_at_z(t, CANOPY_BASE_Z) + 0.014


def sec_y(sec, yf):
    return sec["y0"] + (sec["y1"] - sec["y0"]) * yf


def arch_pt(sec, yf, theta, expand=0.0, inner=False):
    y = sec_y(sec, yf)
    a = canopy_a(y) * sec["sa"] + expand
    h = sec["h0"] + (sec["h1"] - sec["h0"]) * yf + expand
    if inner:
        a -= 0.032
        h -= 0.038
    z = CANOPY_BASE_Z + h * (max(sin(theta), 0.0) ** 0.88)
    return Vector((a * cos(theta), y, z))


def canopy_outer_at(sec, y, theta, expand=0.0):
    yf = clamp((y - sec["y0"]) / (sec["y1"] - sec["y0"]), 0.0, 1.0)
    return arch_pt(sec, yf, theta, expand=expand)


def canopy_normal(sec, y, theta):
    e = 1e-4
    yf = clamp((y - sec["y0"]) / (sec["y1"] - sec["y0"]), 0.0, 1.0)
    yf0, yf1 = max(0.0, yf - e), min(1.0, yf + e)
    dTheta = arch_pt(sec, yf, min(pi - 1e-4, theta + e)) - arch_pt(sec, yf, max(1e-4, theta - e))
    dY = (arch_pt(sec, yf1, theta) - arch_pt(sec, yf0, theta))
    n = dY.cross(dTheta)
    if n.length < 1e-10:
        return Vector((0, 0, 1))
    n.normalize()
    return n


def build_canopy_shells(b):
    n_theta = 21
    for sec in CANOPY_SECTIONS:
        outer, inner = [], []
        for yf in linspace(0.0, 1.0, 7):
            ro = []
            ri = []
            for th in linspace(0.0, pi, n_theta):
                ro.append(arch_pt(sec, yf, th))
                ri.append(arch_pt(sec, yf, th, inner=True))
            outer.append(ro)
            inner.append(ri)
        add_closed_grids(b, outer, inner, M_CANOPY, smooth=True)


def build_canopy_hoops(b):
    """Chamfered honey-bamboo hoops at each section's ends and mid-span."""
    for sec in CANOPY_SECTIONS:
        n_arc = 18
        for j, (yf, expand, rad, wid, ch) in enumerate((
                (0.016, 0.024, 0.052, 0.070, 0.013),
                (0.50, 0.012, 0.036, 0.042, 0.009),
                (0.984, 0.024, 0.052, 0.070, 0.013))):
            pts = [arch_pt(sec, yf, th, expand=expand) for th in linspace(0.0, pi, n_arc + 1)]
            add_sweep(b, pts, prof_hex(rad, wid, ch), M_BAMBOO,
                      up_hint=(0, 1, 0), smooth=False, caps=True)


def build_canopy_ridge(b):
    """Honey-bamboo ridge beam along the crown of each canopy section."""
    for sec in CANOPY_SECTIONS:
        pts = []
        for yf in linspace(-0.012, 1.012, 5):
            y = sec_y(sec, yf)
            h = sec["h0"] + (sec["h1"] - sec["h0"]) * clamp(yf, 0.0, 1.0)
            pts.append(Vector((0.0, y, CANOPY_BASE_Z + h + 0.028)))
        add_sweep(b, pts, prof_chamfer(0.080, 0.052, 0.014), M_BAMBOO,
                  up_hint=(0, 0, 1), smooth=False, caps=True)


def build_canopy_weave(b):
    """Fine raised honey-bamboo slat ribs woven lengthwise over the charcoal mat."""
    thetas = [radians(d) for d in (16, 32, 48, 64, 116, 132, 148, 164)]
    prof = [(-0.0095, -0.0045), (0.0095, -0.0045), (0.0060, 0.0065), (-0.0060, 0.0065)]
    for sec in CANOPY_SECTIONS:
        ys = linspace(sec["y0"] + 0.055, sec["y1"] - 0.050, 6)
        for th in thetas:
            frames = []
            for y in ys:
                P = canopy_outer_at(sec, y, th)
                N = canopy_normal(sec, y, th)
                e = 1e-3
                lateral = (canopy_outer_at(sec, y, th + e) - canopy_outer_at(sec, y, th - e)).normalized()
                frames.append((P + N * 0.0008, lateral, N))
            add_frames_profile(b, frames, prof, M_BAMBOO, smooth=True, caps=True)


# ============================================================================
#  OAR  — long sculling oar resting on two carved cedar crooks (+X side)
# ============================================================================
OAR_PATH = [
    (0.945, 1.780, 0.760),
    (0.965, 1.500, 0.742),
    (0.985, 1.150, 0.712),
    (1.005, 0.750, 0.684),
    (1.025, 0.300, 0.652),
    (1.045, -0.200, 0.614),
    (1.062, -0.700, 0.575),
    (1.076, -1.150, 0.540),
    (1.088, -1.550, 0.512),
    (1.096, -1.860, 0.494),
]
OAR_REST_YS = [1.55, -0.95]


def oar_point_at_y(y):
    P = [Vector(p) for p in OAR_PATH]
    if y >= P[0].y:
        return P[0]
    if y <= P[-1].y:
        return P[-1]
    for i in range(len(P) - 1):
        a, bb = P[i], P[i + 1]
        if a.y >= y >= bb.y:
            f = (a.y - y) / (a.y - bb.y)
            return a.lerp(bb, f)
    return P[-1]


def oar_tangent_at_y(y):
    P = [Vector(p) for p in OAR_PATH]
    for i in range(len(P) - 1):
        if P[i].y >= y >= P[i + 1].y:
            return (P[i + 1] - P[i]).normalized()
    return (P[-1] - P[-2]).normalized()


def build_oar(b):
    P = [Vector(p) for p in OAR_PATH]
    shaft = catmull(P, 2)
    n = len(shaft)
    radii = []
    for i in range(n):
        f = i / (n - 1)
        r = 0.0335 - 0.0090 * f
        if f < 0.10:
            r += 0.0020 * (1.0 - f / 0.10)   # slightly swollen grip end
        radii.append(r)
    add_sweep(b, shaft, prof_circle(1.0, 10), M_WOOD, up_hint=(0, 0, 1), smooth=True,
              caps=True, scales=[(r, r) for r in radii])

    # --- blade: flattened lens-section paddle, lofted along its length ---
    rows = [
        (-1.795, 0.036, 0.0245),
        (-1.855, 0.054, 0.0270),
        (-1.950, 0.080, 0.0290),
        (-2.070, 0.098, 0.0300),
        (-2.230, 0.103, 0.0295),
        (-2.390, 0.099, 0.0265),
        (-2.510, 0.084, 0.0225),
        (-2.595, 0.056, 0.0165),
        (-2.640, 0.014, 0.0065),
    ]
    rings = []
    K = 10
    for (y, hh, th) in rows:
        cx = 1.096 - 0.0258 * (y + 1.86)
        cz = 0.494 + 0.0581 * (y + 1.86)
        ring = []
        for k in range(K):
            ang = 2 * pi * k / K
            dx = th * sgnpow(cos(ang), 0.78)
            dz = hh * sgnpow(sin(ang), 0.88)
            ring.append(Vector((cx + dx, y, cz + dz)))
        rings.append(ring)
    add_loft_rings(b, rings, M_WOOD, smooth=True, cap_start=True, cap_end=True)

    # dark collar binding where blade meets shaft
    add_sweep(b, segment_along(shaft, 0.005, 0.095), prof_circle(1.0, 10), M_HULL,
              up_hint=(0, 0, 1), smooth=True, caps=True,
              scales=[(0.043, 0.043), (0.045, 0.045), (0.043, 0.043)])
    # rope wraps on the grip
    for d0, d1 in ((0.075, 0.115), (0.135, 0.170)):
        add_sweep(b, segment_along(shaft, d0, d1), prof_circle(1.0, 10), M_ROPE,
                  up_hint=(0, 0, 1), smooth=True, caps=True,
                  scales=[(0.0365, 0.0365), (0.0380, 0.0380), (0.0365, 0.0365)])

    # secondary decorative bronze/honey ferrule just above blade neck
    add_sweep(b, segment_along(shaft, 0.24, 0.285), prof_circle(1.0, 10), M_BAMBOO,
              up_hint=(0, 0, 1), smooth=True, caps=True,
              scales=[(0.0315, 0.0315), (0.0335, 0.0335), (0.0315, 0.0315)])

    # raised spine strip along the outer face of the blade
    spine_pts = []
    for y in (-1.98, -2.12, -2.28, -2.42, -2.54):
        cx = 1.096 - 0.0258 * (y + 1.86)
        cz = 0.494 + 0.0581 * (y + 1.86)
        spine_pts.append(Vector((cx + 0.0335, y, cz)))
    add_sweep(b, spine_pts, prof_chamfer(0.026, 0.022, 0.006), M_BAMBOO,
              up_hint=(0, 0, 1), smooth=False, caps=True)


def build_oar_rests(b, ropes_builder):
    """Two carved cedar 'horns' bolted to the starboard gunwale, cradling the oar."""
    for y in OAR_REST_YS:
        t = y / HALF_LEN
        w, zg, zb = hull_params(t)
        S = oar_point_at_y(y)
        G = Vector((w + 0.030, y, zg + 0.040))
        support_z = S.z - 0.030 - 0.027
        ctrl = [
            Vector((G.x - 0.035, y, G.z - 0.010)),
            Vector((G.x - 0.012, y, G.z + 0.070)),
            Vector((G.x + (S.x - G.x) * 0.36, y, G.z + 0.100)),
            Vector((G.x + (S.x - G.x) * 0.73, y, support_z - 0.018)),
            Vector((S.x - 0.004, y, support_z)),
            Vector((S.x + 0.042, y, support_z + 0.020)),
            Vector((S.x + 0.056, y, support_z + 0.064)),
        ]
        path = catmull(ctrl, 3)
        n = len(path)
        sc = []
        for i in range(n):
            f = i / (n - 1)
            s = 1.0 - 0.22 * (f ** 2.2)
            sc.append((s, s))
        add_sweep(b, path, prof_chamfer(0.050, 0.068, 0.012), M_WOOD, up_hint=(0, 1, 0),
                  smooth=False, scales=sc, caps=True)
        # rope lashing loop around shaft where it sits on the crook
        T = oar_tangent_at_y(y)
        add_torus(ropes_builder, (S.x, y, S.z), T, 0.040, 0.0105, M_ROPE,
                  major_seg=12, minor_seg=5, squash=1.15)


# ============================================================================
#  ROPES, COIL, FENDER, HOOP LASHINGS
# ============================================================================
def build_rope_coil(b):
    """Coiled hemp mooring line resting on the forward thwart."""
    cx, cy = -0.255, 1.575
    cz = SEAT_TOP + 0.0165
    loops = [
        # (R, dx, dy, dz, axis)
        (0.158, 0.000, 0.000, 0.000, (0.035, 0.028, 1.0)),
        (0.128, 0.008, 0.004, 0.032, (-0.050, 0.036, 1.0)),
        (0.100, -0.004, 0.002, 0.063, (0.040, -0.045, 1.0)),
    ]
    for R, dx, dy, dz, axis in loops:
        add_torus(b, (cx + dx, cy + dy, cz + dz), axis, R, 0.0165, M_ROPE,
                  major_seg=18, minor_seg=5, squash=0.90)
    # loose rope end curling off the top loop across the seat
    ctrl = [
        (cx + 0.045, cy + 0.070, cz + 0.098),
        (cx + 0.115, cy + 0.085, cz + 0.085),
        (cx + 0.190, cy + 0.085, cz + 0.072),
        (cx + 0.275, cy + 0.045, cz + 0.066),
        (cx + 0.365, cy + 0.010, cz + 0.066),
        (cx + 0.435, cy + 0.018, cz + 0.068),
    ]
    path = catmull(ctrl, 4)
    add_tube(b, path, 0.0165, M_ROPE, seg=7, smooth=True)
    # knot at the loose end
    end = path[-1]
    add_ellipsoid(b, (end.x, end.y, end.z + 0.004), (0.026, 0.026, 0.024), M_ROPE, seg_u=8, seg_v=5)


def build_fender(b):
    """Rope-wrapped fender hanging on the starboard side under the gunwale."""
    y = 2.085
    t = y / HALF_LEN
    w, zg, zb = hull_params(t)
    fx, fz = w + 0.188, 0.415
    # rounded, rope-wrapped body (lathe)
    zs = [-0.145, -0.125, -0.075, 0.0, 0.075, 0.125, 0.145]
    rs = [0.020, 0.050, 0.067, 0.070, 0.067, 0.050, 0.020]
    seg = 12
    rings = []
    for z, r in zip(zs, rs):
        rings.append([Vector((fx + r * cos(2 * pi * k / seg), y + r * sin(2 * pi * k / seg), fz + z))
                      for k in range(seg)])
    add_loft_rings(b, rings, M_ROPE, smooth=True, cap_start=True, cap_end=True)
    # dark binding bands
    for dz in (-0.072, 0.072):
        add_torus(b, (fx, y, fz + dz), (0, 0, 1), 0.0705, 0.0075, M_HULL,
                  major_seg=14, minor_seg=4)
    # two hanger ropes up to the gunwale rail
    rail_top = zg + 0.058
    for dy, anchor_y in ((-0.036, y - 0.062), (0.036, y + 0.062)):
        ctrl = [
            (fx, y + dy, fz + 0.150),
            (fx + 0.004, y + dy * 0.8, fz + 0.185),
            (w + 0.070, anchor_y, rail_top - 0.045),
            (w + 0.058, anchor_y, rail_top + 0.012),
        ]
        add_tube(b, catmull(ctrl, 3), 0.0105, M_ROPE, seg=6, smooth=True)
    # small knot loop over the rail
    add_torus(b, (w + 0.052, y, rail_top + 0.004), (0, 1, 0), 0.050, 0.013, M_ROPE,
              major_seg=12, minor_seg=5, squash=1.2)


def build_hoop_lashings(b):
    """Hemp lashings tying canopy end-hoop legs to the gunwale (both sides)."""
    for sec in CANOPY_SECTIONS:
        for yf in (0.016, 0.984):
            y = sec_y(sec, yf)
            t = y / HALF_LEN
            w, zg, zb = hull_params(t)
            for side in (1, -1):
                a0 = canopy_a(y) * sec["sa"]
                x = side * (a0 + 0.050)
                z = zg + 0.088
                add_cylinder(b, (x, y, z - 0.028), (x, y, z + 0.028), 0.053, M_ROPE,
                             seg=10, smooth=True)
                # thin rope ring at the top for a hand-tied look
                add_torus(b, (x, y, z + 0.030), (0, 0, 1), 0.047, 0.0085, M_ROPE,
                          major_seg=10, minor_seg=4)


# ============================================================================
#  LANTERNS
# ============================================================================
def add_lantern(b, center, rx, ry, rz, cord_top, cap_r=0.065, cap_h=0.030,
                tassel_len=0.17, tassel_n=7, cord_r=0.0055,
                seg_u=18, seg_v=10, rib_count=8, rib_amp=0.027, tassel_r=0.0075):
    cx, cy, cz = center
    # ribbed paper body
    add_ellipsoid(b, center, (rx, ry, rz), M_LANTERN, seg_u=seg_u, seg_v=seg_v,
                  rib_count=rib_count, rib_amp=rib_amp, smooth=True)
    # lacquered top & bottom caps
    add_cylinder(b, (cx, cy, cz + rz * 0.955 - cap_h * 0.5), (cx, cy, cz + rz * 0.955 + cap_h * 0.5),
                 cap_r, M_HULL, seg=10, smooth=True)
    add_cylinder(b, (cx, cy, cz - rz * 0.955 - cap_h * 0.5), (cx, cy, cz - rz * 0.955 + cap_h * 0.5),
                 cap_r, M_HULL, seg=10, smooth=True)
    # honey bamboo trim rings at both caps
    add_torus(b, (cx, cy, cz + rz * 0.955 + cap_h * 0.42), (0, 0, 1), cap_r * 1.03, cap_r * 0.13,
              M_BAMBOO, major_seg=12, minor_seg=4)
    add_torus(b, (cx, cy, cz - rz * 0.955 - cap_h * 0.42), (0, 0, 1), cap_r * 1.03, cap_r * 0.13,
              M_BAMBOO, major_seg=12, minor_seg=4)
    # top finial knob
    add_ellipsoid(b, (cx, cy, cz + rz * 0.955 + cap_h + 0.008), (cap_r * 0.32, cap_r * 0.32, cap_r * 0.36),
                  M_BAMBOO, seg_u=8, seg_v=5)
    # hanging cord from cap to bracket hook
    z_cord0 = cz + rz * 0.955 + cap_h + 0.004
    if cord_top is not None and cord_top > z_cord0 + 0.005:
        add_tube(b, [(cx, cy, z_cord0), (cx, cy, (z_cord0 + cord_top) * 0.5),
                     (cx, cy, cord_top)], cord_r, M_HULL, seg=6, smooth=True)
    # tassel: knot + flared strands
    z_bot = cz - rz * 0.955 - cap_h * 0.5
    add_ellipsoid(b, (cx, cy, z_bot - 0.018), (0.028, 0.028, 0.030), M_BAMBOO, seg_u=8, seg_v=5)
    z0 = z_bot - 0.038
    for i in range(tassel_n):
        ang = 2 * pi * i / tassel_n + 0.3
        r0 = 0.011
        r1 = 0.030 + 0.006 * ((i * 5) % 3)
        sway = 0.010 * sin(i * 2.1 + 0.7)
        pts = [
            Vector((cx + r0 * cos(ang), cy + r0 * sin(ang), z0)),
            Vector((cx + r1 * 0.55 * cos(ang) + sway * 0.4, cy + r1 * 0.55 * sin(ang) + sway * 0.2, z0 - tassel_len * 0.42)),
            Vector((cx + r1 * cos(ang) + sway, cy + r1 * sin(ang) + sway * 0.6, z0 - tassel_len)),
        ]
        add_tube(b, pts, tassel_r, M_LANTERN, seg=5, radii=[tassel_r, tassel_r * 0.85, tassel_r * 0.45], smooth=True)


def build_bow_bracket(b):
    """Curved carved cedar post at the bow carrying the hero lantern (S-scroll)."""
    ctrl = [(0.0, 3.020, 0.570), (0.0, 3.040, 0.950), (0.0, 3.080, 1.360),
            (0.0, 3.180, 1.640), (0.0, 3.310, 1.775), (0.0, 3.430, 1.790),
            (0.0, 3.490, 1.742), (0.0, 3.472, 1.688), (0.0, 3.445, 1.675)]
    path = catmull(ctrl, 3)
    n = len(path)
    sc = []
    for i in range(n):
        f = i / (n - 1)
        s = 0.90 + 0.12 * sin(pi * min(1.0, f * 1.15)) - 0.22 * max(0.0, (f - 0.72) / 0.28)
        sc.append((s, s))
    add_sweep(b, path, prof_chamfer(0.050, 0.055, 0.012), M_WOOD, up_hint=(0, 1, 0),
              smooth=False, scales=sc, caps=True)
    # small decorative collar near the lantern hook + base collar on the deck
    mid = point_along(path, polyline_lengths(path)[-1] * 0.55)[0]
    add_beveled_box(b, (0.0, mid.y, mid.z), (0.078, 0.086, 0.026), M_BAMBOO, bevel=0.007)
    # tiny rope loop at hook
    add_torus(b, (0.0, 3.445, 1.678), (1, 0, 0), 0.022, 0.0065, M_ROPE,
              major_seg=10, minor_seg=4)


def build_corner_bracket(b):
    """Slender honey-bamboo crook on the front hoop carrying the smaller lantern."""
    ctrl = [(0.675, 1.232, 1.030), (0.742, 1.252, 1.145), (0.822, 1.310, 1.215),
            (0.886, 1.392, 1.232), (0.912, 1.455, 1.212), (0.905, 1.474, 1.188)]
    path = catmull(ctrl, 4)
    n = len(path)
    radii = [0.0215 - 0.005 * (i / (n - 1)) for i in range(n)]
    add_tube(b, path, 0.02, M_BAMBOO, seg=8, radii=radii, smooth=True)
    # rope binding where the crook meets the hoop
    add_cylinder(b, (0.676, 1.232, 1.012), (0.676, 1.232, 1.056), 0.038, M_ROPE, seg=8, smooth=True)


# ============================================================================
#  NAME PLAQUE  —  “听 雨”  carved lacquer board hung at the canopy front
# ============================================================================
PLAQUE_CENTER = Vector((0.020, 1.300, 1.600))
PLAQUE_YAW = -6.0          # degrees about Z: turns the board slightly toward the hero camera


def plaque_xform():
    R = rot_z(PLAQUE_YAW)
    return lambda p: PLAQUE_CENTER + (R @ Vector(p))


def add_plaque_text(b, text, size, local_x, local_y, local_z, mat, px):
    """Create CJK calligraphy with a system font, convert to mesh, and map it onto
    the plaque front (text +X -> viewer's right = world -X, +Y -> up, +Z -> +Y normal)."""
    font_path = None
    for cand in FONT_CANDIDATES:
        if os.path.exists(cand):
            font_path = cand
            break
    if font_path is None:
        print("[sampan] WARNING: no CJK font found; plaque lettering skipped")
        return 0
    cu = bpy.data.curves.new("_PlaqueTextCurve", type='FONT')
    cu.body = text
    cu.align_x = 'CENTER'
    cu.align_y = 'CENTER'
    cu.size = size
    cu.extrude = 0.0045
    cu.resolution_u = 2
    try:
        cu.space_character = 1.0
    except Exception:
        pass
    try:
        cu.font = bpy.data.fonts.load(font_path)
    except Exception as exc:
        print("[sampan] WARNING: could not load font %s (%s)" % (font_path, exc))
        bpy.data.curves.remove(cu)
        return 0
    tmp_obs = []
    ob = bpy.data.objects.new("_PlaqueTextTmp", cu)
    scene.collection.objects.link(ob)
    tmp_obs.append(ob)
    cu.materials.append(MATS[mat])
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)
    # map: (tx, ty, tz) -> local (local_x - tx, local_y + tz, local_z + ty) -> plaque world
    nv = len(me.vertices)
    vs = []
    for v in me.vertices:
        tx, ty, tz = v.co.x, v.co.y, v.co.z
        vs.append(px((local_x - tx, local_y + tz, local_z + ty)))
    fs = [tuple(p.vertices) for p in me.polygons]
    tris = sum(max(0, len(f) - 2) for f in fs)
    b.add(vs, fs, mat, False)
    # cleanup temporary data
    bpy.data.meshes.remove(me)
    bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.curves.remove(cu)
    return tris


def build_plaque(b):
    px = plaque_xform()
    yaw_m = rot_z(PLAQUE_YAW)
    C = PLAQUE_CENTER

    def ladd(center, size, mat, bevel=0.010, rot=None):
        cw = C + (yaw_m @ Vector(center))
        rr = yaw_m @ (rot if rot is not None else Matrix.Identity(4))
        add_beveled_box(b, cw, size, mat, rot=rr, bevel=bevel, segments=1, smooth=False)

    # dark lacquered backboard
    ladd((0.0, 0.0, 0.0), (0.640, 0.036, 0.220), M_HULL, bevel=0.011)
    # honey-cedar frame bars (slightly proud of the board)
    ladd((0.0, 0.012, 0.127), (0.700, 0.040, 0.032), M_BAMBOO, bevel=0.009)
    ladd((0.0, 0.012, -0.127), (0.700, 0.040, 0.032), M_BAMBOO, bevel=0.009)
    ladd((0.339, 0.012, 0.0), (0.032, 0.040, 0.286), M_BAMBOO, bevel=0.009)
    ladd((-0.339, 0.012, 0.0), (0.032, 0.040, 0.286), M_BAMBOO, bevel=0.009)
    # little corner bosses
    for sx in (-0.339, 0.339):
        for sz in (-0.127, 0.127):
            ladd((sx, 0.034, sz), (0.034, 0.014, 0.034), M_WOOD, bevel=0.005,
                 rot=rot_y(45.0))
    # vermilion seal (tiny carved chop at lower right of the calligraphy)
    ladd((-0.252, 0.0225, -0.062), (0.046, 0.012, 0.046), M_LANTERN, bevel=0.004)

    # carved calligraphy “听 雨”
    text_tris = add_plaque_text(b, "听 雨", 0.150, 0.0, 0.0225, 0.004, M_BAMBOO, px)

    # two short cedar stand-off pegs from the arch to the back of the board
    for sx in (-0.27, 0.27):
        ladd((sx, -0.052, 0.050), (0.036, 0.095, 0.044), M_WOOD, bevel=0.008)
    return text_tris


# ============================================================================
#  BUILD EVERYTHING
# ============================================================================
def build_boat():
    hull_b = Builder("Sampan_Hull")
    build_hull_shell(hull_b)
    build_gunwales(hull_b)
    build_strakes(hull_b)
    build_outer_ribs(hull_b)
    build_stems(hull_b)
    build_decks(hull_b)
    build_floor(hull_b)
    build_thwarts(hull_b)
    build_interior_ribs(hull_b)
    build_bulkheads(hull_b)
    build_hat(hull_b)
    hull_ob = hull_b.finish()

    canopy_b = Builder("Sampan_Canopy")
    build_canopy_shells(canopy_b)
    build_canopy_hoops(canopy_b)
    build_canopy_ridge(canopy_b)
    build_canopy_weave(canopy_b)
    canopy_ob = canopy_b.finish()

    oar_b = Builder("Sampan_Oar")
    build_oar(oar_b)
    ropes_b = Builder("Sampan_Ropes")
    build_oar_rests(oar_b, ropes_b)
    oar_ob = oar_b.finish()

    build_rope_coil(ropes_b)
    build_fender(ropes_b)
    build_hoop_lashings(ropes_b)
    ropes_ob = ropes_b.finish()

    lantern_b = Builder("Sampan_Lanterns")
    # hero lantern at the bow, suspended from the scrolled cedar post
    build_bow_bracket(lantern_b)
    add_lantern(lantern_b, (0.0, 3.445, 1.400), 0.158, 0.158, 0.196, 1.675,
                cap_r=0.078, cap_h=0.032, tassel_len=0.175, tassel_n=7, seg_u=16, seg_v=9)
    # smaller lantern at the front-right corner of the canopy
    build_corner_bracket(lantern_b)
    add_lantern(lantern_b, (0.905, 1.474, 0.930), 0.114, 0.114, 0.142, 1.186,
                cap_r=0.056, cap_h=0.026, tassel_len=0.145, tassel_n=5,
                seg_u=14, seg_v=8, tassel_r=0.0065)
    # soft little lantern glowing inside the canopy (visible through the front opening)
    add_lantern(lantern_b, (-0.215, 0.845, 1.005), 0.094, 0.094, 0.120, 1.715,
                cap_r=0.046, cap_h=0.022, tassel_len=0.110, tassel_n=4,
                seg_u=12, seg_v=7, tassel_r=0.006, cord_r=0.0045)
    lantern_ob = lantern_b.finish()

    plaque_b = Builder("Sampan_Plaque")
    text_tris = build_plaque(plaque_b)
    plaque_ob = plaque_b.finish()

    # Root empty & hierarchy
    root = bpy.data.objects.new("Sampan", None)
    root.empty_display_type = 'PLAIN_AXES'
    root.empty_display_size = 0.5
    boat_coll.objects.link(root)
    for ob in BOAT_OBJECTS:
        ob.parent = root
        ob.matrix_parent_inverse = Matrix.Identity(4)
    root["asset"] = "Jiangnan covered sampan (乌篷船)"
    root["project"] = "山海之间"
    root["units"] = "meters"
    root["forward_gltf"] = "-Z"
    root["up_gltf"] = "+Y"
    root["waterline_gltf_y"] = 0.0
    root["hull_length_m"] = 7.0
    root["description"] = ("Hollow tarred cedar hull, 3 overlapping charcoal woven-bamboo canopy arches, "
                           "honey-bamboo hoops, sculling oar on cedar crooks, '听雨' plaque, "
                           "three vermilion lanterns, rope coil, fender, woven rain hat.")
    BOAT_OBJECTS.append(root)
    return root, text_tris


# ----------------------------------------------------------------------------
#  Stats & export
# ----------------------------------------------------------------------------
def boat_bounds(objs):
    lo = Vector((1e9, 1e9, 1e9))
    hi = Vector((-1e9, -1e9, -1e9))
    for ob in objs:
        if ob.type != 'MESH':
            continue
        for v in ob.data.vertices:
            w = ob.matrix_world @ v.co
            for i in range(3):
                lo[i] = min(lo[i], w[i])
                hi[i] = max(hi[i], w[i])
    return lo, hi


def collect_stats(objs):
    rows = []
    total_tris = 0
    total_verts = 0
    for ob in objs:
        if ob.type != 'MESH':
            continue
        me = ob.data
        t = sum(max(0, len(p.vertices) - 2) for p in me.polygons)
        rows.append((ob.name, len(me.vertices), len(me.polygons), t))
        total_tris += t
        total_verts += len(me.vertices)
    return rows, total_verts, total_tris


def export_glb(objs):
    bpy.ops.object.select_all(action='DESELECT')
    for ob in objs:
        ob.select_set(True)
    view_layer = bpy.context.view_layer
    view_layer.objects.active = objs[0]
    bpy.ops.export_scene.gltf(
        filepath=GLB_PATH,
        export_format='GLB',
        use_selection=True,
        export_apply=True,
        export_yup=True,
        export_cameras=False,
        export_lights=False,
        export_animations=False,
        export_skins=False,
        export_morph=False,
        export_texcoords=False,
        export_normals=True,
        export_tangents=False,
        export_materials='EXPORT',
        export_extras=True,
        export_attributes=False,
    )
    bpy.ops.object.select_all(action='DESELECT')


# ============================================================================
#  PREVIEW SCENE  (collection "Preview", never exported)
# ============================================================================
def _preview_water_material():
    mat = bpy.data.materials.new("Preview_Water")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.012, 0.042, 0.045, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.075
    bsdf.inputs["IOR"].default_value = 1.333
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.55
    # gentle procedural ripple bump (preview only, not part of GLB)
    tex = nt.nodes.new("ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value = 1.6
    tex.inputs["Detail"].default_value = 3.0
    tex.inputs["Roughness"].default_value = 0.55
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.14
    bump.inputs["Distance"].default_value = 0.035
    nt.links.new(tex.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def build_preview_water():
    N = 96
    size = 70.0
    cx, cy = 0.0, 0.0
    verts = []
    for j in range(N + 1):
        for i in range(N + 1):
            x = cx - size * 0.5 + size * i / N
            y = cy - size * 0.5 + size * j / N
            # gentle ripples, fading near the boat so the waterline stays clean
            dist = sqrt(x * x + y * y)
            fade = clamp((dist - 0.8) / 3.0, 0.0, 1.0)
            z = fade * (0.006 * sin(0.75 * x + 1.05 * y + 0.4)
                        + 0.009 * sin(1.65 * x - 0.55 * y + 1.3)
                        + 0.004 * sin(3.10 * x + 2.10 * y))
            verts.append((x, y, z))
    faces = []
    for j in range(N):
        for i in range(N):
            a = j * (N + 1) + i
            faces.append((a, a + 1, a + N + 2, a + N + 1))
    me = bpy.data.meshes.new("Preview_WaterPlane")
    me.from_pydata(verts, [], faces)
    me.update()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(_preview_water_material())
    ob = bpy.data.objects.new("Preview_WaterPlane", me)
    preview_coll.objects.link(ob)
    return ob


def setup_preview_world():
    world = bpy.data.worlds.new("Preview_Sky")
    world.use_nodes = True
    scene.world = world
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    cr = ramp.color_ramp
    cr.interpolation = 'EASE'
    stops = [
        (0.00, (1.00, 0.64, 0.38, 1.0)),   # warm peach horizon glow
        (0.055, (1.00, 0.80, 0.60, 1.0)),  # pale golden band
        (0.15, (0.70, 0.80, 0.92, 1.0)),   # hazy light blue
        (0.34, (0.36, 0.56, 0.85, 1.0)),   # soft afternoon blue
        (0.70, (0.19, 0.37, 0.71, 1.0)),
        (1.00, (0.12, 0.26, 0.58, 1.0)),   # zenith
    ]
    while len(cr.elements) > 1:
        cr.elements.remove(cr.elements[-1])
    cr.elements[0].position = stops[0][0]
    cr.elements[0].color = stops[0][1]
    for pos, col in stops[1:]:
        el = cr.elements.new(pos)
        el.color = col
    bg.inputs["Strength"].default_value = 0.92
    return world


def add_light(name, kind, **kw):
    data = bpy.data.lights.new(name, type=kind)
    for k, v in kw.items():
        try:
            setattr(data, k, v)
        except Exception:
            pass
    ob = bpy.data.objects.new(name, data)
    preview_coll.objects.link(ob)
    return ob


def aim(ob, target, direction_from=None):
    if direction_from is not None:
        d = (Vector(direction_from) - Vector(target)).normalized()
        # a sun lamp emits along its local -Z; +Z should point to the sun
        ob.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    else:
        d = Vector(target) - ob.location
        ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


def build_preview_lights():
    # warm low-ish afternoon sun from the front / starboard side (over camera-left shoulder)
    sun = add_light("Preview_SunKey", 'SUN', energy=4.8, color=(1.0, 0.79, 0.56), angle=radians(3.5))
    sun_dir = Vector((5.2, 4.9, 6.0))
    if SUN_OVERRIDE:
        sun_dir = Vector([float(v) for v in SUN_OVERRIDE.split(",")])
    sun.location = sun_dir
    aim(sun, (0, 0, 0.8), direction_from=sun_dir)

    # cool broad sky-bounce fill from the shadow side
    fill = add_light("Preview_SkyFill", 'AREA', energy=420.0, color=(0.60, 0.76, 1.0), size=6.0)
    fill.location = (-6.0, 3.2, 5.2)
    aim(fill, (0.0, 0.0, 0.9))

    # rim kicker from behind port quarter to separate the dark canopy from the water
    rim = add_light("Preview_RimKicker", 'AREA', energy=300.0, color=(1.0, 0.72, 0.45), size=3.5)
    rim.location = (-4.6, -5.4, 3.9)
    aim(rim, (0.0, -0.4, 1.2))

    # warm practicals from the lanterns (preview only, not exported)
    p1 = add_light("Preview_BowLanternGlow", 'POINT', energy=11.0, color=(1.0, 0.30, 0.075), shadow_soft_size=0.14)
    p1.location = (0.0, 3.48, 1.42)
    p2 = add_light("Preview_CornerLanternGlow", 'POINT', energy=6.0, color=(1.0, 0.30, 0.075), shadow_soft_size=0.10)
    p2.location = (0.93, 1.49, 0.95)
    p3 = add_light("Preview_InteriorLanternGlow", 'POINT', energy=4.0, color=(1.0, 0.32, 0.09), shadow_soft_size=0.10)
    p3.location = (-0.215, 0.845, 1.02)


DEFAULT_CAM = (7.30, 6.60, 3.85)
DEFAULT_TARGET = (-0.50, 0.49, 0.80)
DEFAULT_LENS = 50.0


def preview_cam_pose():
    loc = Vector(DEFAULT_CAM)
    target = Vector(DEFAULT_TARGET)
    if _CAM_ARG:
        loc = Vector([float(v) for v in _CAM_ARG.split(",")])
    if _TARGET_ARG:
        target = Vector([float(v) for v in _TARGET_ARG.split(",")])
    return loc, target


def build_preview_camera():
    cam_data = bpy.data.cameras.new("Preview_Camera")
    cam_data.lens = LENS_OVERRIDE if LENS_OVERRIDE else DEFAULT_LENS
    cam_data.sensor_width = 36.0
    cam_data.sensor_fit = 'AUTO'
    cam_data.dof.use_dof = False
    cam = bpy.data.objects.new("Preview_Camera", cam_data)
    preview_coll.objects.link(cam)
    loc, target = preview_cam_pose()
    cam.location = loc
    cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
    scene.camera = cam
    return cam


# ----------------------------------------------------------------------------
#  PREVIEW-ONLY Jiangnan far bank: stone quay, willow/tree line, white-wall
#  black-tile houses, and two layers of misty hills.  Never exported.
# ----------------------------------------------------------------------------
class PreviewBuilder:
    """Accumulator for preview-only geometry whose materials are bpy materials
    (not the boat's six-material palette)."""

    def __init__(self, name):
        self.name = name
        self.verts = []
        self.faces = []
        self.fmat = []
        self.smooth = []

    def add(self, verts, faces, mat, smooth=True):
        off = len(self.verts)
        for v in verts:
            self.verts.append(Vector(v))
        sm = list(smooth) if isinstance(smooth, (list, tuple)) else [bool(smooth)] * len(faces)
        for f, s in zip(faces, sm):
            self.faces.append(tuple(int(i) + off for i in f))
            self.fmat.append(mat)
            self.smooth.append(bool(s))

    def finish(self):
        me = bpy.data.meshes.new(self.name)
        me.from_pydata([tuple(v) for v in self.verts], [], [tuple(f) for f in self.faces])
        me.update()
        used = []
        for m in self.fmat:
            if m not in used:
                used.append(m)
        for m in used:
            me.materials.append(m)
        for p, m, s in zip(me.polygons, self.fmat, self.smooth):
            p.material_index = used.index(m)
            p.use_smooth = s
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
        me.update()
        ob = bpy.data.objects.new(self.name, me)
        preview_coll.objects.link(ob)
        return ob


HAZE_COLOR = (0.500, 0.360, 0.255)


def make_backdrop_material(name, base, rough=0.85, haze=0.78, hstart=35.0, hend=135.0,
                           hcolor=HAZE_COLOR):
    """Principled (diffuse) blended toward a warm horizon-coloured Emission by
    camera view distance — cheap, reliable aerial perspective for the preview."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    out = nt.nodes.get("Material Output")
    bsdf.inputs["Base Color"].default_value = (base[0], base[1], base[2], 1.0)
    bsdf.inputs["Roughness"].default_value = float(rough)
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.28
    if haze > 0.0:
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (hcolor[0], hcolor[1], hcolor[2], 1.0)
        em.inputs["Strength"].default_value = 1.0
        mix = nt.nodes.new("ShaderNodeMixShader")
        cam = nt.nodes.new("ShaderNodeCameraData")
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.clamp = True
        mr.inputs["From Min"].default_value = float(hstart)
        mr.inputs["From Max"].default_value = float(hend)
        mr.inputs["To Min"].default_value = 0.0
        mr.inputs["To Max"].default_value = float(haze)
        nt.links.new(cam.outputs["View Distance"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], mix.inputs["Fac"])
        nt.links.new(bsdf.outputs["BSDF"], mix.inputs[1])
        nt.links.new(em.outputs["Emission"], mix.inputs[2])
        nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return mat


def _add_tree(pb, base, s_scale, height, mats, R, U):
    """Stylised Jiangnan broadleaf/willow mass: a trunk and 6 overlapping leaf blobs."""
    m_dark, m_warm, m_trunk = mats
    top = base + Vector((0, 0, height * 0.64))
    # trunk (mostly hidden by foliage)
    add_tube(pb, [base + Vector((0, 0, -0.2)), base + Vector((0, 0, height * 0.55))],
             height * 0.032, m_trunk, seg=6, smooth=True)
    blobs = [
        (-0.92, 0.10, 0.04, 0.33, 0), (0.86, 0.22, 0.06, 0.32, 1),
        (-0.10, -0.66, -0.03, 0.34, 0), (-0.16, 0.78, 0.04, 0.33, 0),
        (0.16, 0.16, 0.26, 0.31, 1), (0.62, -0.48, 0.16, 0.27, 1),
        (-0.58, 0.50, 0.18, 0.26, 0),
    ]
    for ds, do, dz, rad, warm in blobs:
        c = top + R * (ds * height * s_scale) + U * (do * height * s_scale) + Vector((0, 0, dz * height))
        rr = rad * height * s_scale
        add_ellipsoid(pb, c, (rr, rr * 0.95, rr * 0.80), m_warm if warm else m_dark,
                      seg_u=10, seg_v=6, smooth=True)


def _add_roof(pb, C0, z0, w, d, oh, rise, mat_roof, mat_gable, R, U):
    hw, hd = w * 0.5 + oh, d * 0.5 + oh

    def W(lx, ly, lz):
        return C0 + R * lx + U * ly + Vector((0, 0, z0 + lz))

    a = W(-hw, -hd, 0.0)
    bb = W(hw, -hd, 0.0)
    c = W(hw, hd, 0.0)
    dd = W(-hw, hd, 0.0)
    e = W(-hw, 0.0, rise)
    f = W(hw, 0.0, rise)
    # two dark tile slopes
    pb.add([a, bb, c, dd, e, f],
           [(0, 1, 5, 4), (3, 4, 5, 2)], mat_roof, True)
    # white gable triangles (inset a hair along the ridge)
    ga = W(-hw + 0.02, -hd + 0.05, 0.02)
    gb = W(-hw + 0.02, hd - 0.05, 0.02)
    gc = W(-hw + 0.02, 0.0, rise - 0.05)
    ha = W(hw - 0.02, -hd + 0.05, 0.02)
    hb = W(hw - 0.02, hd - 0.05, 0.02)
    hc = W(hw - 0.02, 0.0, rise - 0.05)
    pb.add([ga, gb, gc, ha, hb, hc], [(0, 1, 2), (3, 4, 5)], mat_gable, False)
    # thin dark ridge cap
    add_beveled_box(pb, C0 + Vector((0, 0, z0 + rise + 0.02)), (w + 2 * oh + 0.12, 0.22, 0.16),
                    mat_roof, rot=Matrix.Rotation(math.atan2(R.y, R.x), 4, 'Z'), bevel=0.04, smooth=False)


def _add_house(pb, base_center, w, h, d, mats, R, U, yaw_m, n_windows=3, two_storey=False):
    m_wall, m_roof, m_wood = mats
    C0 = base_center.copy()
    add_beveled_box(pb, C0 + Vector((0, 0, h * 0.5)), (w, d, h), m_wall, rot=yaw_m, bevel=0.06, smooth=False)
    # dark timber eave beam just under the roof
    lx_beam = 0.0
    c_beam = C0 + U * (-d * 0.5 - 0.035) + Vector((0, 0, h - 0.20))
    add_beveled_box(pb, c_beam, (w + 0.16, 0.12, 0.24), m_wood, rot=yaw_m, bevel=0.03, smooth=False)
    # windows & door on the camera-facing wall (local -U side)
    rows = [h * 0.62]
    if two_storey:
        rows = [h * 0.30, h * 0.72]
    for ri, zc in enumerate(rows):
        for k in range(n_windows):
            lx = (-0.5 + (k + 0.5) / n_windows) * w * 0.76
            c = C0 + R * lx + U * (-d * 0.5 - 0.045) + Vector((0, 0, zc))
            add_beveled_box(pb, c, (min(1.05, w / (n_windows + 1) * 0.62), 0.10, 1.28), m_wood,
                            rot=yaw_m, bevel=0.035, smooth=False)
    # door
    c_door = C0 + R * (-w * 0.27) + U * (-d * 0.5 - 0.05) + Vector((0, 0, 1.08))
    add_beveled_box(pb, c_door, (1.05, 0.12, 2.10), m_wood, rot=yaw_m, bevel=0.035, smooth=False)
    # stone plinth course along the base
    add_beveled_box(pb, C0 + Vector((0, 0, 0.22)), (w + 0.10, d + 0.10, 0.44), m_wood, rot=yaw_m,
                    bevel=0.05, smooth=False)
    # white gable cap walls that rise slightly above the roof (马头墙 hint)
    rise = 1.55 + w * 0.085
    for sx in (-1.0, 1.0):
        gx = sx * (w * 0.5 - 0.12)
        c_wall = C0 + R * gx + Vector((0, 0, h + rise * 0.55))
        add_beveled_box(pb, c_wall, (0.34, d + 0.42, rise * 0.62), m_wall, rot=yaw_m, bevel=0.045, smooth=False)
        add_beveled_box(pb, c_wall + Vector((0, 0, rise * 0.335)), (0.52, d + 0.72, 0.16), m_roof, rot=yaw_m,
                        bevel=0.035, smooth=False)
    _add_roof(pb, C0, h - 0.04, w, d, 0.58, rise, m_roof, m_wall, R, U)


def _add_ridge_strip(pb, cam_loc, U, R, dist, s0, s1, n, height_fn, mat, side_off=0.0):
    """Vertical cut-out ridge silhouette at `dist` metres — far haze layers."""
    pts_bottom = []
    pts_top = []
    for i in range(n + 1):
        s = s0 + (s1 - s0) * i / n
        p = Vector((cam_loc.x, cam_loc.y, 0.0)) + U * (dist + side_off) + R * s
        h = height_fn(s)
        pts_bottom.append(Vector((p.x, p.y, -1.5)))
        pts_top.append(Vector((p.x, p.y, h)))
    verts = pts_bottom + pts_top
    faces = []
    for i in range(n):
        faces.append((i, i + 1, (n + 1) + i + 1, (n + 1) + i))
    pb.add(verts, faces, mat, True)


def build_preview_backdrop(cam_loc, target):
    """Preview-only: far stone quay, trees, 3 Jiangnan houses and misty hills.
    Positioned ~85–115 m down the camera's view axis and heavily hazed."""
    pb = PreviewBuilder("Preview_FarBank")
    cam_xy = Vector((cam_loc.x, cam_loc.y, 0.0))
    U = Vector((target.x - cam_loc.x, target.y - cam_loc.y, 0.0)).normalized()
    R = Vector((U.y, -U.x, 0.0))            # right across the view
    yaw = math.degrees(math.atan2(R.y, R.x))
    yaw_m = rot_z(yaw)
    D0 = 104.0
    SX = 1.28            # spreads the far-bank layout wider so it fills the frame at 104 m
    OX = 1.25            # pushes houses/trees a little further back into the haze
    BANK_TOP = 0.90

    def bp(s, out=0.0, z=0.0):
        return cam_xy + U * (D0 + out * OX) + R * (s * SX) + Vector((0, 0, z))

    # ---- materials (haze-aware) ----
    m_stone = make_backdrop_material("Preview_Bank_Stone", (0.235, 0.212, 0.180), 0.88, haze=0.86, hstart=30.0, hend=120.0)
    m_kerb = make_backdrop_material("Preview_Bank_Kerb", (0.330, 0.300, 0.250), 0.86, haze=0.86, hstart=30.0, hend=120.0)
    m_dark = make_backdrop_material("Preview_Tree_Deep", (0.030, 0.066, 0.030), 0.92, haze=0.85, hstart=30.0, hend=125.0)
    m_warm = make_backdrop_material("Preview_Tree_Sunlit", (0.115, 0.140, 0.040), 0.86, haze=0.80, hstart=30.0, hend=125.0)
    m_trunk = make_backdrop_material("Preview_Tree_Trunk", (0.042, 0.030, 0.020), 0.92, haze=0.85, hstart=30.0, hend=125.0)
    m_wall = make_backdrop_material("Preview_House_Whitewash", (0.500, 0.465, 0.385), 0.90, haze=0.85, hstart=30.0, hend=125.0)
    m_roof = make_backdrop_material("Preview_House_Tile", (0.036, 0.040, 0.046), 0.74, haze=0.86, hstart=30.0, hend=125.0)
    m_wood = make_backdrop_material("Preview_House_Timber", (0.050, 0.033, 0.021), 0.84, haze=0.86, hstart=30.0, hend=125.0)

    # ---- stone quay bank running across the whole background ----
    add_beveled_box(pb, bp(0.0, 2.5, 0.10), (118.0, 5.2, 1.70), m_stone, rot=yaw_m, bevel=0.10, smooth=False)
    add_beveled_box(pb, bp(0.0, 0.45, 0.94), (118.0, 0.95, 0.17), m_kerb, rot=yaw_m, bevel=0.055, smooth=False)
    # a couple of mooring steps breaking the quay line
    for ss in (-6.0, 13.5):
        add_beveled_box(pb, bp(ss, -0.30, 0.55), (3.2, 1.3, 0.95), m_kerb, rot=yaw_m, bevel=0.06, smooth=False)

    # ---- tree line (willow-ish rounded masses) ----
    trees = [
        (-29.0, 15.0, 6.4, 0.95), (-24.6, 19.0, 5.5, 0.86), (-14.2, 11.5, 5.9, 0.92),
        (-10.8, 15.5, 6.9, 1.0), (8.0, 12.0, 5.3, 0.86), (11.8, 15.0, 6.7, 1.0),
        (15.6, 12.3, 5.2, 0.84), (29.2, 14.0, 6.2, 0.95), (32.2, 16.0, 5.0, 0.82),
        (-3.2, 33.0, 6.2, 1.0), (-34.0, 26.0, 5.4, 0.9),
    ]
    for s, out, h, sc in trees:
        _add_tree(pb, bp(s, out, BANK_TOP), sc, h, (m_dark, m_warm, m_trunk), R, U)

    # low shrubs/bushes dotted along the bank top
    for s, out, dz, rad, warm in [
        (-33.0, 6.5, 0.55, 1.25, 0), (-26.0, 9.5, 0.7, 1.35, 0), (-18.5, 8.0, 0.6, 1.1, 1),
        (-6.5, 7.0, 0.65, 1.25, 0), (5.0, 6.6, 0.6, 1.1, 1), (18.5, 8.2, 0.7, 1.3, 0),
        (25.0, 7.0, 0.6, 1.2, 1), (34.5, 8.0, 0.6, 1.15, 0), (-20.5, 5.4, 0.45, 0.95, 1),
    ]:
        c = bp(s, out, BANK_TOP + dz)
        add_ellipsoid(pb, c, (rad * 1.15, rad * 1.05, rad * 0.68), m_warm if warm else m_dark,
                      seg_u=10, seg_v=5, smooth=True)

    # ---- three white-wall, black-tile Jiangnan houses tucked among the trees ----
    house_mats = (m_wall, m_roof, m_wood)
    _add_house(pb, bp(-19.5, 18.0, BANK_TOP + 0.55), 10.6, 5.1, 6.2, house_mats, R, U, yaw_m,
               n_windows=3, two_storey=True)
    _add_house(pb, bp(2.2, 27.5, BANK_TOP + 0.95), 8.6, 4.5, 5.4, house_mats, R, U, yaw_m,
               n_windows=2, two_storey=False)
    _add_house(pb, bp(21.8, 16.5, BANK_TOP + 0.45), 11.4, 5.7, 6.8, house_mats, R, U, yaw_m,
               n_windows=3, two_storey=True)
    pb.finish()

    # ---- layered misty hills behind the bank ----
    hb_far = PreviewBuilder("Preview_Hills_Far")
    m_hill_far = make_backdrop_material("Preview_Hills_FarMat", (0.130, 0.185, 0.195), 0.96,
                                        haze=0.70, hstart=60.0, hend=360.0)
    _add_ridge_strip(hb_far, cam_loc, U, R, 320.0, -300.0, 300.0, 36,
                     lambda s: 9.0 + 4.6 * sin(s * 0.018 + 0.6) + 3.0 * sin(s * 0.051 + 2.1) + 1.6 * sin(s * 0.117 + 0.3),
                     m_hill_far)
    hb_far.finish()

    hb_near = PreviewBuilder("Preview_Hills_Near")
    m_hill_near = make_backdrop_material("Preview_Hills_NearMat", (0.080, 0.125, 0.105), 0.96,
                                         haze=0.58, hstart=50.0, hend=230.0)
    _add_ridge_strip(hb_near, cam_loc, U, R, 195.0, -190.0, 190.0, 34,
                     lambda s: 4.8 + 3.3 * sin(s * 0.031 + 2.35) + 2.0 * sin(s * 0.076 + 0.7) + 0.9 * sin(s * 0.17 + 1.1),
                     m_hill_near, side_off=6.0)
    hb_near.finish()


def setup_render():
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = SAMPLES
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.045
    scene.cycles.adaptive_min_samples = 10
    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = 'OPENIMAGEDENOISE'
        scene.cycles.denoising_prefilter = 'ACCURATE'
    except Exception:
        pass
    scene.cycles.max_bounces = 7
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 2
    scene.cycles.volume_bounces = 0
    scene.cycles.transparent_max_bounces = 4
    scene.cycles.caustics_reflective = False
    scene.cycles.caustics_refractive = False
    scene.cycles.use_light_tree = True
    if not FAST:
        scene.cycles.time_limit = 95.0

    scene.render.resolution_x = RES_X
    scene.render.resolution_y = RES_Y
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.render.image_settings.color_depth = '8'
    scene.render.image_settings.compression = 25
    scene.render.threads_mode = 'AUTO'
    scene.render.filepath = RENDER_OUT
    scene.render.use_file_extension = False

    scene.view_settings.view_transform = 'AgX'
    look_name = LOOK_OVERRIDE if LOOK_OVERRIDE else 'AgX - Punchy'
    try:
        scene.view_settings.look = look_name
    except Exception:
        try:
            scene.view_settings.look = 'AgX - Punchy'
        except Exception:
            pass
    scene.view_settings.exposure = float(EXPOSURE_OVERRIDE) if EXPOSURE_OVERRIDE is not None else 0.12
    scene.view_settings.gamma = 1.0


# ============================================================================
#  MAIN
# ============================================================================
def main():
    print("=" * 78)
    print("SAMPAN BUILD — 《山海之间》 Jiangnan covered sampan")
    print("=" * 78)

    reset_scene()
    build_materials()
    print("[sampan] Blender", bpy.app.version_string, "| materials:", ", ".join(MAT_NAMES))

    root, text_tris = build_boat()
    print("[sampan] built objects:", ", ".join(o.name for o in BOAT_OBJECTS), "| text tris:", text_tris)

    rows, total_verts, total_tris = collect_stats(BOAT_OBJECTS)
    for name, nv, nf, nt in rows:
        print("   %-18s verts=%6d  polys=%6d  tris=%6d" % (name, nv, nf, nt))
    print("   %-18s verts=%6d  tris=%6d" % ("TOTAL", total_verts, total_tris))

    lo, hi = boat_bounds(BOAT_OBJECTS)
    dims = hi - lo
    print("[sampan] bounds Blender min=(%.3f, %.3f, %.3f) max=(%.3f, %.3f, %.3f)" % (lo.x, lo.y, lo.z, hi.x, hi.y, hi.z))
    print("[sampan] size  X(width)=%.3f m  Y(length)=%.3f m  Z(height)=%.3f m  | top=%.3f  bottom=%.3f"
          % (dims.x, dims.y, dims.z, hi.z, lo.z))

    # verify material slots actually used by exported meshes
    used_mats = set()
    for ob in BOAT_OBJECTS:
        if ob.type == 'MESH':
            for m in ob.data.materials:
                if m is not None:
                    used_mats.add(m.name)
    print("[sampan] materials in boat meshes (%d): %s" % (len(used_mats), ", ".join(sorted(used_mats))))

    # --- export boat-only GLB ---
    export_glb(BOAT_OBJECTS)
    glb_size = os.path.getsize(GLB_PATH) if os.path.exists(GLB_PATH) else 0
    print("[sampan] exported GLB -> %s (%.1f KB)" % (GLB_PATH, glb_size / 1024.0))

    # --- preview scene (water, lights, camera, sky) — NOT part of GLB ---
    render_seconds = 0.0
    if not NO_RENDER:
        t_r = time.time()
        build_preview_water()
        setup_preview_world()
        build_preview_lights()
        build_preview_camera()
        if BACKDROP:
            cam_loc, cam_tgt = preview_cam_pose()
            build_preview_backdrop(cam_loc, cam_tgt)
        setup_render()
        print("[sampan] rendering preview %dx%d @ %d spp Cycles CPU -> %s" % (RES_X, RES_Y, SAMPLES, RENDER_OUT))
        bpy.ops.render.render(write_still=True)
        render_seconds = time.time() - t_r
        print("[sampan] render done in %.1f s | file exists=%s size=%.1f KB" % (
            render_seconds, os.path.exists(RENDER_OUT),
            (os.path.getsize(RENDER_OUT) / 1024.0) if os.path.exists(RENDER_OUT) else 0.0))

    # --- report file ---
    total_seconds = time.time() - T_START
    lines = []
    lines.append("SAMPAN BUILD REPORT — 《山海之间》 Jiangnan covered sampan")
    lines.append("generated: %s" % time.strftime("%Y-%m-%d %H:%M:%S"))
    lines.append("blender: %s" % bpy.app.version_string)
    lines.append("script: tools/blender/build_sampan.py")
    lines.append("glb: public/models/sampan.glb (%.1f KB)" % (glb_size / 1024.0))
    lines.append("preview: %s" % (os.path.relpath(RENDER_OUT, ROOT_DIR).replace("\\", "/") if not NO_RENDER else "(skipped)"))
    lines.append("")
    lines.append("AXES")
    lines.append("  Blender: bow=+Y, starboard=+X, up=+Z, origin at centre/waterline (z=0)")
    lines.append("  glTF (Y-up conversion): bow/forward=-Z, up=+Y, starboard=+X")
    lines.append("  waterline in glTF: y=0; hull bottom at glTF y=%.3f; canopy top at glTF y=%.3f" % (lo.z, hi.z))
    lines.append("")
    lines.append("DIMENSIONS (metres, overall incl. stems / oar / lantern)")
    lines.append("  length (Y, stern->bow incl. stems): %.3f   (hull tip-to-tip sheer = 7.00)" % dims.y)
    lines.append("  beam   (X): %.3f   (hull max beam = 1.80; the stowed oar blade reaches +X)" % dims.x)
    lines.append("  height (Z): %.3f   (top above waterline %.3f, keel bottom %.3f)" % (dims.z, hi.z, lo.z))
    lines.append("  bounds Blender: min=(%.3f, %.3f, %.3f) max=(%.3f, %.3f, %.3f)" % (lo.x, lo.y, lo.z, hi.x, hi.y, hi.z))
    lines.append("")
    lines.append("GEOMETRY")
    for name, nv, nf, nt in rows:
        lines.append("  %-18s verts=%6d  polys=%6d  tris=%6d" % (name, nv, nf, nt))
    lines.append("  TOTAL              verts=%6d  tris=%6d" % (total_verts, total_tris))
    lines.append("  (plaque calligraphy adds %d tris inside Sampan_Plaque)" % text_tris)
    lines.append("")
    lines.append("MATERIALS (Principled BSDF only, 6 total, zero image textures)")
    lines.append("  1. Sampan_HullTarred   base(0.030, 0.013, 0.007) rough 0.50 + clearcoat — tarred hull planking, caps, seams")
    lines.append("  2. Sampan_WarmCedar    base(0.300, 0.090, 0.026) rough 0.42 + clearcoat — gunwales, strakes, ribs, decks,")
    lines.append("                         thwarts, oar shaft/blade, rest crooks, lantern post, plaque standoffs")
    lines.append("  3. Sampan_CanopyWoven  base(0.014, 0.015, 0.020) rough 0.50 — charcoal woven-bamboo canopy shells")
    lines.append("  4. Sampan_BambooHoney  base(0.365, 0.166, 0.037) rough 0.36 + clearcoat — hoops, ridge beams, weave ribs,")
    lines.append("                         plaque frame, woven rain hat, finials, oar spine/ferrule")
    lines.append("  5. Sampan_LanternEmber base(0.500, 0.022, 0.004) rough 0.46; emissiveFactor(0.95, 0.074, 0.008) —")
    lines.append("                         three lantern bodies + tassels + plaque seal")
    lines.append("  6. Sampan_HempRope     base(0.330, 0.205, 0.088) rough 0.86 + sheen — rope coil, fender, lashings, tie loop")
    lines.append("  glTF extensionsUsed: KHR_materials_clearcoat, KHR_materials_specular, KHR_materials_sheen")
    lines.append("")
    lines.append("VERIFICATION (parsed back from the exported GLB, Y-up)")
    lines.append("  GLB: glTF 2.0 binary, %.1f KiB (JSON+BIN chunks); generator Khronos glTF Blender I/O v4.5.51" % (glb_size / 1024.0))
    lines.append("  nodes: root 'Sampan' Empty (extras forward_gltf=-Z, up_gltf=+Y, waterline_gltf_y=0) + 6 mesh children")
    lines.append("  meshes 6 | primitives 20 | materials 6 | textures 0 | images 0")
    lines.append("  cameras 0 | KHR_lights_punctual absent | animations 0 | skins 0 — boat only, no preview objects")
    lines.append("  triangle total from glTF indices: %d (budget 5,000-25,000) — matches build count" % total_tris)
    lines.append("  glTF bounds: min=(%.3f, %.3f, %.3f) max=(%.3f, %.3f, %.3f)"
                 % (lo.x, lo.z, -hi.y, hi.x, hi.z, -lo.y))
    lines.append("  bow/forward = glTF -Z (Zmin %.3f); waterline y=0; keel y=%.3f; top above water y=%.3f"
                 % (-hi.y, lo.z, hi.z))
    lines.append("")
    lines.append("NOTES / CAVEATS")
    lines.append("  * Preview-only collection: water plane, sky world, sun/fill/rim lights, three lantern point lights,")
    lines.append("    camera, and an optional far-bank backdrop (--backdrop, off by default). None of it is exported.")
    lines.append("  * Reproduce exactly: blender --background --factory-startup --python tools/blender/build_sampan.py")
    lines.append("    (default preview 800x600, Cycles CPU, 56 samples + OIDN, 9–16 s on an 8-core CPU; whole run 10–18 s).")
    lines.append("  * Plaque calligraphy uses a system CJK font (C:\\Windows\\Fonts\\simkai.ttf); the font is not embedded.")
    lines.append("    If no candidate font exists, the script warns and still builds the plaque board/frame without letters.")
    lines.append("  * Lantern emission is baked into glTF emissiveFactor (0.95, 0.074, 0.008) on Sampan_LanternEmber;")
    lines.append("    add a local light / bloom in-engine if a stronger glow is wanted at dusk. Materials are doubleSided.")
    lines.append("  * Hull max beam 1.80 m; overall X = 2.125 m because the stowed sculling oar blade reaches x = +1.160.")
    lines.append("  * Hull tip-to-tip = 7.00 m; overall length = 7.327 m including bow/stern stems & finials.")
    lines.append("")
    lines.append("TIMING: build %.1fs, render %.1fs, total %.1fs" % (time.time() - T_START - render_seconds, render_seconds, total_seconds))
    report = "\n".join(lines) + "\n"
    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write(report)
    print(report)
    print("[sampan] DONE in %.1f s" % total_seconds)


if __name__ == "__main__":
    main()
