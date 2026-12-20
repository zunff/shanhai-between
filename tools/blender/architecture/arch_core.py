# -*- coding: utf-8 -*-
"""
arch_core.py - pure geometry core for the Jiangnan architecture PCG kit.

All coordinates are glTF space: +X = right, +Y = up, +Z = front (towards the canal / viewer), metres.
`build_architecture.realize()` maps glTF (x, y, z) -> Blender (x, -z, y) and the glTF exporter brings it
back to Y-up, so the shipped GLBs are in the documented space directly.

Nothing here imports bpy except mathutils (Vector / Matrix), so this module can be unit-tested with any
Python that has mathutils available (the Blender python).
"""
import math
import random

from mathutils import Vector, Matrix

PI = math.pi
TAU = math.tau


# =============================================================================
#  small math helpers
# =============================================================================
def clamp(x, a=0.0, b=1.0):
    return a if x < a else (b if x > b else x)


def lerp(a, b, t):
    return a + (b - a) * t


def smoothstep(a, b, x):
    t = clamp((x - a) / (b - a + 1e-12))
    return t * t * (3.0 - 2.0 * t)


def V(x, y, z):
    return Vector((x, y, z))


def _n(v):
    v = Vector(v)
    l = v.length
    return v / l if l > 1e-9 else Vector((0.0, 1.0, 0.0))


def T(x, y, z):
    return Matrix.Translation((x, y, z))


def RX(deg):
    return Matrix.Rotation(math.radians(deg), 4, "X")


def RY(deg):
    return Matrix.Rotation(math.radians(deg), 4, "Y")


def RZ(deg):
    return Matrix.Rotation(math.radians(deg), 4, "Z")


def S(x, y=None, z=None):
    if y is None:
        y = x
    if z is None:
        z = x
    return Matrix.Diagonal((float(x), float(y), float(z), 1.0))


def basis(origin, X, Y, Z):
    """4x4 matrix mapping local (x,y,z) -> origin + x*X + y*Y + z*Z."""
    o = Vector(origin)
    X = Vector(X); Y = Vector(Y); Z = Vector(Z)
    m = Matrix.Identity(4)
    for r in range(3):
        m[r][0] = X[r]; m[r][1] = Y[r]; m[r][2] = Z[r]; m[r][3] = o[r]
    return m


# =============================================================================
#  Mesh builder.  A face is a tuple of vertex indices, CCW when viewed from the front.
# =============================================================================
class MB:
    def __init__(self, name):
        self.name = name
        self.verts = []
        self.faces = []
        self.mats = []
        self.smooth = []
        self.uvs = []

    # -- low level
    def vert(self, p):
        self.verts.append((float(p[0]), float(p[1]), float(p[2])))
        return len(self.verts) - 1

    def face(self, idxs, mat, uv=None, smooth=False):
        idxs = tuple(int(i) for i in idxs)
        self.faces.append(idxs)
        self.mats.append(mat)
        self.smooth.append(bool(smooth))
        if uv is None:
            self.uvs.append([(0.0, 0.0)] * len(idxs))
        else:
            self.uvs.append([(float(u), float(v)) for (u, v) in uv])

    def poly(self, pts, mat, uv=None, smooth=False):
        ids = [self.vert(p) for p in pts]
        self.face(ids, mat, uv, smooth)
        return ids

    def quad(self, p0, p1, p2, p3, mat, uv=None, smooth=False):
        return self.poly([p0, p1, p2, p3], mat, uv, smooth)

    def tri(self, p0, p1, p2, mat, uv=None, smooth=False):
        return self.poly([p0, p1, p2], mat, uv, smooth)

    # -- merging
    def add(self, other, M=None, name=None):
        """Append `other` transformed by 4x4 `M`. Mirrored transforms flip winding + UV order."""
        if M is None:
            M = Matrix.Identity(4)
        det = M.to_3x3().determinant()
        off = len(self.verts)
        for v in other.verts:
            p = M @ Vector(v)
            self.verts.append((p.x, p.y, p.z))
        for i, f in enumerate(other.faces):
            if det < 0.0:
                self.faces.append(tuple(off + j for j in reversed(f)))
                self.uvs.append(list(reversed(other.uvs[i])))
            else:
                self.faces.append(tuple(off + j for j in f))
                self.uvs.append(list(other.uvs[i]))
            self.mats.append(other.mats[i])
            self.smooth.append(other.smooth[i])
        return self

    def merged(self, other, M=None):
        self.add(other, M)
        return self

    # -- stats
    def bounds(self, M=None):
        if not self.verts:
            return [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]
        if M is None:
            pts = [Vector(v) for v in self.verts]
        else:
            pts = [M @ Vector(v) for v in self.verts]
        lo = [min(p[k] for p in pts) for k in range(3)]
        hi = [max(p[k] for p in pts) for k in range(3)]
        return lo, hi

    def tri_count(self):
        return sum(max(0, len(f) - 2) for f in self.faces)

    def empty(self):
        return len(self.faces) == 0


# =============================================================================
#  basic primitives
# =============================================================================
def add_quad(mb, p0, p1, p2, p3, mat, uv=None, smooth=False):
    if uv is None:
        uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
    mb.poly([p0, p1, p2, p3], mat, uv, smooth)


def add_box(mb, M, c, size, mat, uvscale=None, uvoff=(0.0, 0.0), smooth=False, face_mats=None):
    """Axis-aligned box in local space (centre c, size), transformed by M."""
    cx, cy, cz = c
    sx, sy, sz = size
    x0, x1 = cx - sx / 2, cx + sx / 2
    y0, y1 = cy - sy / 2, cy + sy / 2
    z0, z1 = cz - sz / 2, cz + sz / 2
    add_box_local(mb, M, x0, x1, y0, y1, z0, z1, mat, uvscale, uvoff, smooth, face_mats)


def _uvs_for(a0, a1, b0, b1, uvscale, uvoff):
    if uvscale is None:
        return None
    s = uvscale
    uo, vo = uvoff
    return [(a0 * s + uo, b0 * s + vo), (a1 * s + uo, b0 * s + vo), (a1 * s + uo, b1 * s + vo), (a0 * s + uo, b1 * s + vo)]


def add_box_local(mb, M, x0, x1, y0, y1, z0, z1, mat, uvscale=None, uvoff=(0.0, 0.0), smooth=False, face_mats=None):
    """Box from min/max corners in local space, transformed by M (may be None).
    Textures: if uvscale is given, UVs are world-metre * uvscale for each face."""
    if M is None:
        M = Matrix.Identity(4)
    fm = face_mats or {}

    def P(x, y, z):
        p = M @ Vector((x, y, z))
        return (p.x, p.y, p.z)

    faces = [
        ("x-", [P(x0, y0, z0), P(x0, y0, z1), P(x0, y1, z1), P(x0, y1, z0)], (z0, z1, y0, y1)),
        ("x+", [P(x1, y0, z1), P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1)], (z0, z1, y0, y1)),
        ("y-", [P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1)], (x0, x1, z0, z1)),
        ("y+", [P(x0, y1, z1), P(x1, y1, z1), P(x1, y1, z0), P(x0, y1, z0)], (x0, x1, z0, z1)),
        ("z-", [P(x1, y0, z0), P(x0, y0, z0), P(x0, y1, z0), P(x1, y1, z0)], (x0, x1, y0, y1)),
        ("z+", [P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)], (x0, x1, y0, y1)),
    ]
    for key, pts, (a0, a1, b0, b1) in faces:
        m = fm.get(key, mat)
        uv = _uvs_for(a0, a1, b0, b1, uvscale, uvoff)
        mb.poly(pts, m, uv, smooth)


def add_beam(mb, p0, p1, w, h, mat, up_hint=(0, 1, 0), chamfer=0.018, uvmode="wood", taper=1.0, uvoff=(0.0, 0.0)):
    """Chamfered rectangular timber between p0 and p1.  w = side width, h = up-down height.
    UVs: u around the profile 0..1, v along the length 0..1 (full grain of the wood texture)."""
    p0 = Vector(p0); p1 = Vector(p1)
    d = p1 - p0
    L = d.length
    if L < 1e-6:
        return
    t = d / L
    up = Vector(up_hint)
    if abs(up.normalized().dot(t)) > 0.97:
        up = Vector((0, 0, 1))
    side = _n(up.cross(t))          # up x t
    up2 = _n(t.cross(side))          # t x side  (points roughly +up)
    c = min(chamfer, w * 0.3, h * 0.3)
    hw, hh = w / 2.0, h / 2.0
    prof = [(hw, -hh + c), (hw, hh - c), (hw - c, hh), (-hw + c, hh),
            (-hw, hh - c), (-hw, -hh + c), (-hw + c, -hh), (hw - c, -hh)]
    per = 2 * (w + h)
    us = [0.0]
    for i in range(1, len(prof) + 1):
        a = prof[i - 1]; b = prof[i % len(prof)]
        us.append(us[-1] + math.hypot(b[0] - a[0], b[1] - a[1]) / per)
    rings = []
    for (P, s) in ((p0, 0.0), (p1, 1.0)):
        ring = []
        for (a, b) in prof:
            q = P + side * (a * (taper if s > 0.5 else 1.0)) + up2 * (b * (taper if s > 0.5 else 1.0))
            ring.append(q)
        rings.append(ring)
    a, b = rings
    for k in range(len(prof)):
        k1 = (k + 1) % len(prof)
        if uvmode == "wood":
            uv = [(uvoff[0] + us[k], uvoff[1]), (uvoff[0] + us[k], uvoff[1] + 1.0), (uvoff[0] + us[k1], uvoff[1] + 1.0), (uvoff[0] + us[k1], uvoff[1])]
        elif uvmode == "unit":
            uv = [(0, 0), (0, 1), (1, 1), (1, 0)]
        else:
            uv = None
        mb.poly([a[k], b[k], b[k1], a[k1]], mat, uv, smooth=False)
    # caps (convex ngons)
    if uvmode == "wood":
        cva = [(uvoff[0] + 0.5, uvoff[1] + 0.05)] * len(prof)
        cvb = [(uvoff[0] + 0.5, uvoff[1] + 0.95)] * len(prof)
    else:
        cva = cvb = None
    mb.poly(list(reversed(a)), mat, uv=cva, smooth=False)
    mb.poly(b, mat, uv=cvb, smooth=False)


def add_cylinder(mb, p0, p1, r0, r1, mat, seg=12, cap0=False, cap1=False, smooth=True, u0=0.0, u1=1.0, v0=0.0, v1=1.0, phase=0.0):
    """Tapered cylinder between p0 and p1.  UV: u around 0..1, v along 0..1."""
    p0 = Vector(p0); p1 = Vector(p1)
    d = p1 - p0
    L = d.length
    if L < 1e-7:
        return
    t = d / L
    ref = Vector((0, 1, 0)) if abs(t.y) < 0.9 else Vector((1, 0, 0))
    e1 = _n(ref - t * ref.dot(t))
    e2 = t.cross(e1)
    rings = []
    for (P, r) in ((p0, r0), (p1, r1)):
        ring = []
        for k in range(seg):
            a = phase + TAU * k / seg
            ring.append(P + e1 * (r * math.cos(a)) + e2 * (r * math.sin(a)))
        rings.append(ring)
    a, b = rings
    for k in range(seg):
        k1 = (k + 1) % seg
        uv = [(u0 + (u1 - u0) * k / seg, v0), (u0 + (u1 - u0) * k / seg, v1),
              (u0 + (u1 - u0) * (k + 1) / seg, v1), (u0 + (u1 - u0) * (k + 1) / seg, v0)]
        mb.poly([a[k], a[k1], b[k1], b[k]], mat, uv, smooth=smooth)
    if cap0:
        c = p0
        for k in range(seg):
            k1 = (k + 1) % seg
            mb.poly([c, a[k1], a[k]], mat, [(0.5, 0.5), (0.57, 0.5), (0.5, 0.57)], smooth=False)
    if cap1:
        c = p1
        for k in range(seg):
            k1 = (k + 1) % seg
            mb.poly([c, b[k], b[k1]], mat, [(0.5, 0.5), (0.57, 0.5), (0.5, 0.57)], smooth=False)


def add_lathe(mb, profile, cx=0.0, cz=0.0, mat="M_Wood", seg=16, smooth=True, u_repeat=1.0,
              close_bottom=True, close_top=True, phase=0.0, v_uv=None):
    """Surface of revolution around a vertical axis at (cx, cz).  profile = [(r, y), ...] bottom -> top.
    UV: u around 0..u_repeat, v from 0 (first profile point) to 1 (last), or custom v_uv."""
    n = len(profile)
    if v_uv is None:
        ymin = min(p[1] for p in profile); ymax = max(p[1] for p in profile)
        v_uv = [((p[1] - ymin) / (ymax - ymin + 1e-9)) for p in profile]
    rings = []
    for (r, y) in profile:
        ring = []
        for k in range(seg):
            a = phase + TAU * k / seg
            ring.append((cx + r * math.cos(a), y, cz + r * math.sin(a)))
        rings.append(ring)
    for i in range(n - 1):
        a, b = rings[i], rings[i + 1]
        for k in range(seg):
            k1 = (k + 1) % seg
            uv = [(u_repeat * k / seg, v_uv[i]), (u_repeat * k / seg, v_uv[i + 1]),
                  (u_repeat * (k + 1) / seg, v_uv[i + 1]), (u_repeat * (k + 1) / seg, v_uv[i])]
            mb.poly([a[k], b[k], b[k1], a[k1]], mat, uv, smooth=smooth)
    if close_bottom and profile[0][0] > 1e-4:
        c = (cx, profile[0][1], cz)
        for k in range(seg):
            k1 = (k + 1) % seg
            mb.poly([c, rings[0][k], rings[0][k1]], mat, [(0.5, 0.0)] * 3, smooth=False)
    if close_top and profile[-1][0] > 1e-4:
        c = (cx, profile[-1][1], cz)
        for k in range(seg):
            k1 = (k + 1) % seg
            mb.poly([c, rings[-1][k], rings[-1][k1]], mat, [(0.5, 1.0)] * 3, smooth=False)


def add_ellipsoid(mb, c, rad, mat, seg=12, rings=8, smooth=True, y_rot=0.0):
    """Ellipsoid centred at c with radii rad=(rx, ry, rz).  Small decorative ellipsoids are auto-simplified
    (seg*rings <= 96) to keep the kit/examples within their triangle budgets; large forms (lion body etc.) keep full res."""
    cx, cy, cz = c
    rx, ry, rz = rad
    if seg * rings <= 96:
        seg = max(6, int(round(seg * 0.68)))
        rings = max(3, int(round(rings * 0.62)))
    pts = []
    for j in range(rings + 1):
        ph = -PI / 2 + PI * (0.04 + 0.92 * j / rings)
        rr = math.cos(ph)
        yy = math.sin(ph)
        ring = []
        for k in range(seg):
            a = TAU * k / seg
            ring.append((cx + rx * rr * math.cos(a), cy + ry * yy, cz + rz * rr * math.sin(a)))
        pts.append(ring)
    for j in range(rings):
        a, b = pts[j], pts[j + 1]
        for k in range(seg):
            k1 = (k + 1) % seg
            uv = [(k / seg, j / rings), (k / seg, (j + 1) / rings), ((k + 1) / seg, (j + 1) / rings), ((k + 1) / seg, j / rings)]
            mb.poly([a[k], b[k], b[k1], a[k1]], mat, uv, smooth=smooth)
    # poles
    top_c = (cx, cy + ry, cz); bot_c = (cx, cy - ry, cz)
    for k in range(seg):
        k1 = (k + 1) % seg
        mb.poly([bot_c, pts[0][k], pts[0][k1]], mat, None, smooth=smooth)
        mb.poly([top_c, pts[-1][k1], pts[-1][k]], mat, None, smooth=smooth)


def add_torus(mb, center, R, r, mat, axis="z", seg=20, sides=6, smooth=True, arc=(0.0, TAU)):
    cx, cy, cz = center
    if seg * sides > 140:
        seg = max(12, int(round(seg * 0.68))); sides = max(5, int(round(sides * 0.7)))
    n = seg if abs((arc[1] - arc[0]) - TAU) < 1e-6 else seg + 1
    rings = []
    for i in range(n):
        a = arc[0] + (arc[1] - arc[0]) * i / seg
        ca, sa = math.cos(a), math.sin(a)
        ring = []
        for k in range(sides):
            b = TAU * k / sides
            cr, sr = math.cos(b) * r, math.sin(b) * r
            if axis == "z":
                ring.append((cx + (R + cr) * ca, cy + (R + cr) * sa, cz + sr))
            elif axis == "y":
                ring.append((cx + (R + cr) * ca, cy + sr, cz + (R + cr) * sa))
            else:  # x
                ring.append((cx + sr, cy + (R + cr) * ca, cz + (R + cr) * sa))
        rings.append(ring)
    closed = abs((arc[1] - arc[0]) - TAU) < 1e-6
    for i in range(seg if closed else seg):
        a = rings[i]; b = rings[(i + 1) % n]
        for k in range(sides):
            k1 = (k + 1) % sides
            uv = [(i / seg, k / sides), ((i + 1) / seg, k / sides), ((i + 1) / seg, (k + 1) / sides), (i / seg, (k + 1) / sides)]
            mb.poly([a[k], b[k], b[k1], a[k1]], mat, uv, smooth=smooth)


def add_disc(mb, center, radius, mat, facing=(0, 0, 1), seg=18, thickness=0.03, uv_planar=True, smooth=False, back_mat=None, rim_mat=None):
    """Round tile end / medallion: a flat textured disc with a rim ring, facing `facing`."""
    c = Vector(center); n = _n(facing)
    ref = Vector((0, 1, 0)) if abs(n.y) < 0.9 else Vector((1, 0, 0))
    e1 = _n(ref - n * ref.dot(n))
    e2 = n.cross(e1)
    rim_mat = rim_mat or mat
    # front face
    for k in range(seg):
        a0 = TAU * k / seg; a1 = TAU * (k + 1) / seg
        p0 = c + e1 * (radius * math.cos(a0)) + e2 * (radius * math.sin(a0))
        p1 = c + e1 * (radius * math.cos(a1)) + e2 * (radius * math.sin(a1))
        if uv_planar:
            u0 = 0.5 + 0.5 * math.sin(a0); v0 = 0.5 + 0.5 * math.cos(a0)
            u1 = 0.5 + 0.5 * math.sin(a1); v1 = 0.5 + 0.5 * math.cos(a1)
            uv = [(0.5, 0.5), (u0, v0), (u1, v1)]
        else:
            uv = None
        if uv_planar:
            # centre at 1.0 radius? the wadang texture is full-square; map disc inside 0.5 +/- 0.5 -> circle
            pass
        mb.poly([c, p0, p1], mat, uv, smooth=False)
    if thickness > 1e-6:
        # rim / short cylinder body facing -n
        a_ring = [c + e1 * (radius * math.cos(TAU * k / seg)) + e2 * (radius * math.sin(TAU * k / seg)) for k in range(seg)]
        b_ring = [p - n * thickness for p in a_ring]
        for k in range(seg):
            k1 = (k + 1) % seg
            mb.poly([a_ring[k1], a_ring[k], b_ring[k], b_ring[k1]], rim_mat, None, smooth=True)


def add_swept(mb, frames, mat, n=8, smooth=True, caps=True, uvscale_v=1.0):
    """Sweep an elliptical section along explicit frames.
    frames: list of (center, side, up, hw, hh) where side x up == tangent direction.
    """
    rings = []
    for (c, side, up, hw, hh) in frames:
        c = Vector(c); side = Vector(side); up = Vector(up)
        ring = [c + side * (hw * math.cos(TAU * k / n)) + up * (hh * math.sin(TAU * k / n)) for k in range(n)]
        rings.append(ring)
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]
        for k in range(n):
            k1 = (k + 1) % n
            uv = [(k / n, i / max(1, len(rings) - 1)), (k / n, (i + 1) / max(1, len(rings) - 1)),
                  ((k + 1) / n, (i + 1) / max(1, len(rings) - 1)), ((k + 1) / n, i / max(1, len(rings) - 1))]
            mb.poly([a[k], a[k1], b[k1], b[k]], mat, uv, smooth=smooth)
    if caps:
        c0 = Vector(frames[0][0]); c1 = Vector(frames[-1][0])
        for k in range(n):
            k1 = (k + 1) % n
            mb.poly([c0, rings[0][k1], rings[0][k]], mat, None, smooth=False)
            mb.poly([c1, rings[-1][k], rings[-1][k1]], mat, None, smooth=False)


def sweep_path(mb, pts, hw, hh, mat, up_hint=(0, 1, 0), n=8, smooth=True, caps=True, hw_end=None, hh_end=None, power=1.0):
    """Sweep an elliptical section along a polyline path. hw/hh are start values, optional *_end."""
    pts = [Vector(p) for p in pts]
    m = len(pts)
    hw_end = hw if hw_end is None else hw_end
    hh_end = hh if hh_end is None else hh_end
    frames = []
    up_h = Vector(up_hint)
    for i, p in enumerate(pts):
        if i == 0:
            t = pts[1] - pts[0]
        elif i == m - 1:
            t = pts[-1] - pts[-2]
        else:
            t = pts[i + 1] - pts[i - 1]
        t = _n(t)
        side = up_h.cross(t)
        if side.length < 1e-5:
            side = Vector((1, 0, 0)).cross(t)
        side = _n(side)
        up2 = _n(t.cross(side))
        u = i / max(1, m - 1)
        k = u ** power
        frames.append((p, side, up2, lerp(hw, hw_end, k), lerp(hh, hh_end, k)))
    add_swept(mb, frames, mat, n=n, smooth=smooth, caps=caps)


def mirror_mb(mb, axis="x"):
    """Return a mirrored copy along local X / Z."""
    out = MB(mb.name + "_mirror")
    M = S(-1, 1, 1) if axis == "x" else S(1, 1, -1)
    out.add(mb, M)
    return out


# =============================================================================
#  face-placement helpers for assembled buildings
# =============================================================================
FACE_NORMALS = {"front": (0, 0, 1), "back": (0, 0, -1), "right": (1, 0, 0), "left": (-1, 0, 0)}


def face_matrix(face, W, D, a=0.0, y=0.0, out=0.0):
    """Matrix whose local +X is 'to the right when facing this wall from outside', +Y up, +Z outward.
    (a, y) is the world point on the wall plane: a = x for front/back, a = z for left/right."""
    if face == "front":
        return basis((a, y, D / 2 + out), (1, 0, 0), (0, 1, 0), (0, 0, 1))
    if face == "back":
        return basis((-a, y, -D / 2 - out), (-1, 0, 0), (0, 1, 0), (0, 0, -1))
    if face == "right":
        return basis((W / 2 + out, y, -a), (0, 0, -1), (0, 1, 0), (1, 0, 0))
    if face == "left":
        return basis((-W / 2 - out, y, a), (0, 0, 1), (0, 1, 0), (-1, 0, 0))
    raise ValueError(face)


def face_point(face, W, D, a, y, out=0.0):
    return face_matrix(face, W, D, a, y, out).to_translation()


# =============================================================================
#  Roof tile patch  (local: x across eave, y up, z = upslope from eave 0 -> slope_len)
#  The patch bed lies on the plane y = z*tan(pitch).  Outward at the eave is local -Z.
# =============================================================================
def roof_patch(mb, M, width, slope_len, pitch_deg=28.0, top_width=None, module=0.46, detail=1,
               eave_detail=True, rafters=False, bed=True, tube_edges=True, tubes=True):
    """Tiled roof slope with real 筒瓦 tube rows over 板瓦 pan channels and 瓦当/滴水 at the eave.
    `detail`: 1 = hero (6-seg tube arcs, 4-across pans), 2 = medium (4-seg arcs, 3-across pans),
              3 = light (3-seg arcs, 2-across pans) for pagoda tiers."""
    # All geometry below is authored in the patch-local frame (x across the eave, y = up-normal relief,
    # z = upslope from the eave).  It is built into `_local` and transformed by `M` at the end — that is what
    # places the slope on the gable / octagon face with the right pitch & origin.
    _dst = mb
    mb = MB("roof_patch_local")
    tw = math.tan(math.radians(pitch_deg))
    if top_width is None:
        top_width = width
    n = max(2, int(round(width / module)))
    Wm = width / n
    half = width / 2.0
    t_half = top_width / 2.0
    L = slope_len

    def yplane(z):
        return z * tw

    def zmax_at(xc, row_half):
        """upslope length for a row centred at xc (trapezoid clip)."""
        edge = abs(xc) + row_half
        if edge <= t_half + 1e-6 or abs(width - top_width) < 1e-5:
            return L
        if edge >= half:
            return 0.0
        # linear boundary half width at z: half - (half-t_half)*z/L = edge  ->  z = L*(half-edge)/(half-t_half)
        return clamp(L * (half - edge) / (half - t_half), 0.0, L)

    # 1) bed plane (dark) — large single quad
    if bed:
        p = [(x, y, z) for x, z in ((-half, 0.0), (half, 0.0), (half, L), (-half, L)) for y in (yplane(z) - 0.075,)]
        # yplane evaluated per point because z varies
        p = [(-half, yplane(0) - 0.075, 0), (half, yplane(0) - 0.075, 0), (half, yplane(L) - 0.075, L), (-half, yplane(L) - 0.075, L)]
        # local normal should point up -> order gives CCW seen from above: x right, z away -> normal? (p1-p0)=+x, (p3-p0)=+z => x cross z = -y. reverse:
        add_quad(mb, p[1], p[0], p[3], p[2], "M_RoofDark", None, smooth=False)

    r_tube = 0.105 if detail == 1 else (0.095 if detail == 2 else 0.085)
    pan_gap = 0.05
    seg_len_p = 0.38 if detail == 1 else (0.42 if detail == 2 else 0.50)
    seg_len_t = 0.42 if detail == 1 else (0.46 if detail == 2 else 0.52)
    arc_n = 5 if detail == 1 else (4 if detail == 2 else 3)
    pan_across = 4 if detail == 1 else (3 if detail == 2 else 3)
    tube_arc_deg = 96.0

    # 2) pan channels (板瓦): separate overlapping curved strips, each with a visible step at the overlap
    for k in range(n):
        xc = -half + (k + 0.5) * Wm
        zmax = zmax_at(xc, Wm * 0.5)
        if zmax < 0.08:
            continue
        p_half = Wm * 0.5 - r_tube * 0.55
        nseg = max(1, int(math.ceil(zmax / seg_len_p)))
        for i in range(nseg):
            z0 = max(0.0, zmax - (i + 1) * seg_len_p)
            z1 = zmax - i * seg_len_p
            if z1 - z0 < 0.02:
                continue
            for a in range(pan_across - 1):
                u0 = -1.0 + 2.0 * a / (pan_across - 1)
                u1 = -1.0 + 2.0 * (a + 1) / (pan_across - 1)
                # cross-section: low at centre, lifts toward the tube seams
                def yy(u):
                    return 0.062 * (u * u) - 0.038 + 0.010
                x_a0 = xc + u0 * p_half; x_a1 = xc + u1 * p_half
                q = [(x_a0, yplane(z0) + yy(u0) + 0.008, z0), (x_a1, yplane(z0) + yy(u1) + 0.008, z0),
                     (x_a1, yplane(z1) + yy(u1) - 0.010, z1), (x_a0, yplane(z1) + yy(u0) - 0.010, z1)]
                # roof-projected UVs (the M_RoofTile texture is a mottled, tileable ceramic)
                uvq = [(q[1][0] / 0.9, q[1][2] / 0.9), (q[0][0] / 0.9, q[0][2] / 0.9),
                       (q[3][0] / 0.9, q[3][2] / 0.9), (q[2][0] / 0.9, q[2][2] / 0.9)]
                add_quad(mb, q[1], q[0], q[3], q[2], "M_RoofTile", uvq, smooth=True)

    # 3) tube rows (筒瓦) — one row at every seam incl. both edges
    ks = (range(n + 1) if tube_edges else range(1, n)) if tubes else []
    for k in ks:
        xc = -half + k * Wm
        zmax = zmax_at(xc, r_tube)
        if zmax < 0.10:
            continue
        nseg = max(1, int(math.ceil(zmax / seg_len_t)))
        for i in range(nseg):
            z0 = max(0.0, zmax - (i + 1) * seg_len_t)
            z1 = zmax - i * seg_len_t
            if z1 - z0 < 0.02:
                continue
            rr0 = r_tube * 1.035
            rr1 = r_tube * 0.965
            base0 = yplane(z0) + 0.060 + 0.010
            base1 = yplane(z1) + 0.060 - 0.008
            ring0 = []
            ring1 = []
            for a_i in range(arc_n + 1):
                ang = math.radians(-tube_arc_deg + 2.0 * tube_arc_deg * a_i / arc_n)
                ring0.append((xc + rr0 * math.sin(ang), base0 + rr0 * math.cos(ang), z0))
                ring1.append((xc + rr1 * math.sin(ang), base1 + rr1 * math.cos(ang), z1))
            for a_i in range(arc_n):
                uv = [(a_i / arc_n, 0.0), (a_i / arc_n, 1.0), ((a_i + 1) / arc_n, 1.0), ((a_i + 1) / arc_n, 0.0)]
                # seen from above/eave: x right, z upslope -> quad (ring0[a], ring1[a], ring1[a+1], ring0[a+1])
                mb.poly([ring0[a_i], ring1[a_i], ring1[a_i + 1], ring0[a_i + 1]], "M_RoofTile", uv, smooth=True)

    # 4) eave ends: 瓦当 discs at each tube, 滴水 pendants in each pan
    if eave_detail:
        for k in ks:
            xc = -half + k * Wm
            cy = 0.060 + r_tube * 0.60 + 0.012
            # disc centre pushed slightly out of the eave
            _dseg = 12 if detail == 1 else (10 if detail == 2 else 8)
            add_disc(mb, (xc, cy, -0.018), r_tube * 1.10, "M_TileEnd", facing=(0, 0, -1), seg=_dseg, thickness=0.035,
                     rim_mat="M_RoofDark")
            # a short collar behind the disc
            add_cylinder(mb, (xc, cy, 0.035), (xc, cy, -0.015), r_tube * 0.99, r_tube * 1.04, "M_RoofDark", seg=(8 if detail <= 2 else 6), smooth=True)
        for k in range(n):
            xc = -half + (k + 0.5) * Wm
            pts = [(xc, 0.030, 0.012), (xc, -0.020, -0.050), (xc, -0.085, -0.090), (xc, -0.150, -0.085)]
            sweep_path(mb, pts, Wm * 0.30, 0.016, "M_RoofTile", up_hint=(0, 0.2, -1), n=6, smooth=True,
                       hw_end=Wm * 0.035, hh_end=0.008, power=1.25)

    # 5) under-eave timber: rafters tails, eave fascia board
    if rafters:
        nr = max(3, int(round(width / 0.34)))
        for j in range(nr + 1):
            xc = -half + 0.10 + (width - 0.20) * j / nr
            # rafter runs along the slope from z=0.70 down to z=-0.16, under the tile bed
            p_start = (xc, yplane(0.70) - 0.155, 0.70)
            p_end = (xc, yplane(-0.18) - 0.150, -0.18)
            add_beam(mb, p_start, p_end, 0.075, 0.085, "M_Wood", up_hint=(0, 1, 0), chamfer=0.012)
        # fascia board along the eave
        add_beam(mb, (-half, yplane(0) - 0.185, -0.045), (half, yplane(0) - 0.185, -0.045), 0.055, 0.16, "M_Wood",
                 up_hint=(0, 1, 0), chamfer=0.01)

    # 6) place the patch: transform the whole local frame (across / up / upslope) onto the roof face.
    #    For reflected bases (gable back slope, octagon faces) MB.add flips winding + UV order automatically.
    _dst.add(mb, M)


def roof_ridge_line(mb, p0, p1, width=0.24, height=0.24, top_tube=0.075, mat="M_RoofTile", base_mat="M_RoofDark",
                    seg_len=0.40, cap="both", ornaments=True, studs=True, tile_seg=9):
    """Stacked ridge (正脊/垂脊) along the 3D segment p0 -> p1, sitting ON the roof surface at p0/p1.
    Built from a stepped base + repeating short round top tiles + studs; adds upturned ends only if asked."""
    p0 = Vector(p0); p1 = Vector(p1)
    d = p1 - p0
    L = d.length
    if L < 1e-5:
        return
    t = _n(d)
    up = Vector((0, 1, 0))
    if abs(t.dot(up)) > 0.98:
        up = Vector((0, 0, 1))
    side = _n(up.cross(t))
    upp = _n(t.cross(side))  # approx up, perpendicular to t
    # base course
    add_beam(mb, p0 + upp * (0.045), p1 + upp * (0.045), width, 0.09, base_mat, up_hint=tuple(upp), chamfer=0.02, uvmode="unit")
    # middle course (slightly narrower)
    add_beam(mb, p0 + upp * (0.14), p1 + upp * (0.14), width * 0.60, height * 0.56, base_mat, up_hint=tuple(upp), chamfer=0.02, uvmode="unit")
    # repeating corbel blocks + round studs along the middle course
    ns = max(2, int(round(L / 0.30)))
    for i in range(ns):
        s = (i + 0.5) / ns
        c = p0 + d * s + upp * (height * 0.42)
        # small protruding blocks to either side
        if studs:
            for sgn in (-1, 1):
                bp = c + side * (sgn * (width * 0.31))
                if i % 2 == 0:
                    add_ellipsoid(mb, (bp.x, bp.y + height * 0.08, bp.z), (0.035, 0.035, 0.035), "M_TileEnd", seg=8, rings=4)
    # top row of overlapping half-round ridge tiles
    nt = max(2, int(math.ceil(L / seg_len)))
    for i in range(nt):
        frac_a = i / nt
        frac_b = min(1.0, (i + 1) / nt + 0.035 / L)
        a = p0 + d * frac_a + upp * (height * 0.82 + top_tube * 0.35)
        b = p0 + d * frac_b + upp * (height * 0.82 + top_tube * 0.30)
        add_cylinder(mb, a, b, top_tube, top_tube * 0.92, mat, seg=tile_seg, cap0=False, cap1=True, smooth=True)
    # end caps (small half disc / rounded end)
    for (p, sgn) in ((p0, -1), (p1, 1)):
        if cap == "both" or (cap == "start" and sgn < 0) or (cap == "end" and sgn > 0):
            if ornaments:
                add_disc(mb, p + upp * (height * 0.82 + top_tube * 0.30) + t * (sgn * 0.012), top_tube * 1.05, "M_TileEnd",
                         facing=tuple(t * sgn), seg=12, thickness=0.03, rim_mat=base_mat)


def ridge_end_tail(mb, origin, direction=1.0, scale=1.0, mat="M_RoofDark", gold="M_Brass"):
    """Upturned ridge end (脊端起翘): a curled tail rising and sweeping outward. Local +X = outward."""
    o = Vector(origin)
    def P(x, y, z=0.0):
        return o + Vector((direction * x * scale, y * scale, z * scale))
    # base block
    add_box(mb, None, (o.x + direction * 0.18 * scale, o.y + 0.14 * scale, o.z), (0.52 * scale, 0.30 * scale, 0.24 * scale), mat)
    # curled body sweep: rises and curls back slightly
    pts = [P(0.05, 0.20), P(0.28, 0.34), P(0.50, 0.55), P(0.68, 0.80), P(0.78, 1.02), P(0.72, 1.20), P(0.58, 1.28)]
    sweep_path(mb, pts, 0.125 * scale, 0.105 * scale, mat, up_hint=(0, 0, 1), n=8, smooth=True,
               hw_end=0.03 * scale, hh_end=0.028 * scale, power=1.15)
    # fan of 3 small feather blades off the tail
    for j, (ang, ll) in enumerate(((-28, 0.50), (0, 0.62), (28, 0.50))):
        a = math.radians(ang)
        dx, dy = math.cos(a), math.sin(a)
        base = P(0.36, 0.52)
        pts2 = [base + Vector((direction * dx * ll * scale * t, dy * ll * scale * t, 0.0)) for t in (0.0, 0.35, 0.7, 1.0)]
        sweep_path(mb, pts2, 0.06 * scale, 0.028 * scale, mat, up_hint=(0, 0, 1), n=6, smooth=True, hw_end=0.015 * scale, hh_end=0.012 * scale)
    # gold bead at the tip
    add_ellipsoid(mb, tuple(P(0.58, 1.33)), (0.075 * scale, 0.075 * scale, 0.075 * scale), gold, seg=10, rings=6)


def eave_corner_up(mb, M, scale=1.0, detail=1, mat="M_RoofTile", dark="M_RoofDark", gold="M_Brass", lite=False):
    """翘角 / 飞檐角 — the signature upturned eave corner.
    Local: origin = roof eave corner on the tile bed; the piece fans outward into the +X/+Z quadrant.
    Mirror in X or Z for the other three corners.  Includes a fan of 5 curling tile tips and a swept horn.
    lite=True: 2 feathers + lighter horn for pagoda tiers (48 instances)."""
    local = MB("corner_up")
    # --- fan of curling tile feather ribbons
    n_feather = 2 if lite else (5 if detail == 1 else 3)
    half_span = 50.0 if lite else 62.0
    for fi in range(n_feather):
        u = 0.0 if n_feather == 1 else (-1.0 + 2.0 * fi / (n_feather - 1))
        theta = math.radians(45.0 + u * half_span)
        d = Vector((math.cos(theta), 0.0, math.sin(theta)))
        L = (0.93 - 0.24 * abs(u) ** 1.35) * scale
        nP = 4 if lite else (7 if detail == 1 else 5)
        pts = []
        for j in range(nP):
            t = j / (nP - 1)
            s = 0.10 + 0.90 * t
            y = (0.015 + 0.06 * t + 0.34 * (t ** 2.8) + (0.07 if abs(u) < 0.01 else 0.0) * t) * scale
            pts.append(Vector((d.x * L * s, y, d.z * L * s)))
        side = Vector((math.cos(theta + PI / 2), 0.0, math.sin(theta + PI / 2)))
        frames = []
        for j, p in enumerate(pts):
            t = j / (nP - 1)
            hw = (0.105 * (0.55 + 0.45 * t) * (1.0 - 0.30 * abs(u))) * scale
            hh = (0.030 * (1.0 - 0.45 * t)) * scale
            # side = horizontal perpendicular; up = tilted to stay perpendicular-ish to tangent
            tg = _n(pts[min(j + 1, nP - 1)] - pts[max(j - 1, 0)])
            sd = _n(side - tg * side.dot(tg))
            up2 = _n(tg.cross(sd))
            frames.append((p, sd, up2, hw, hh))
        add_swept(local, frames, mat, n=(5 if lite else (8 if detail == 1 else 6)), smooth=True, caps=True)
    # --- main ridge horn (sweeps up and out along the diagonal)
    nP = 6 if lite else (12 if detail == 1 else 7)
    pts = []
    for j in range(nP):
        t = j / (nP - 1)
        p = Vector((-0.10 * scale + 0.86 * t * scale, (0.03 + 0.045 * t + 0.86 * (t ** 2.9)) * scale, -0.10 * scale + 0.86 * t * scale))
        pts.append(p)
    sweep_path(local, pts, 0.115 * scale, 0.12 * scale, dark, up_hint=(1, 0, -1), n=(5 if lite else (8 if detail == 1 else 6)),
               smooth=True, hw_end=0.028 * scale, hh_end=0.03 * scale, power=1.25)
    # small gold horn bead at the tip
    tip = pts[-1]
    add_ellipsoid(local, (tip.x + 0.015 * scale, tip.y + 0.055 * scale, tip.z + 0.015 * scale),
                  (0.062 * scale, 0.075 * scale, 0.062 * scale), gold, seg=(6 if lite else 10), rings=(4 if lite else 6))
    # a second tiny curl finial, swept upward from the gold bead
    sweep_path(local, [Vector((tip.x + 0.02 * scale, tip.y + 0.09 * scale, tip.z + 0.02 * scale)),
                       Vector((tip.x + 0.04 * scale, tip.y + 0.20 * scale, tip.z + 0.04 * scale)),
                       Vector((tip.x - 0.01 * scale, tip.y + 0.27 * scale, tip.z - 0.01 * scale))],
               0.032 * scale, 0.024 * scale, gold, up_hint=(1, 0, -1), n=(4 if lite else 6), smooth=True, hw_end=0.008 * scale, hh_end=0.008 * scale)
    # --- base collar: a round boss + short tile ring covering the join on the roof corner
    add_lathe(local, [(0.17 * scale, 0.0), (0.20 * scale, 0.05 * scale), (0.16 * scale, 0.13 * scale), (0.09 * scale, 0.18 * scale)],
              0.0, 0.0, dark, seg=(8 if lite else 12), smooth=True, close_bottom=False, close_top=True)
    mb.add(local, M)
