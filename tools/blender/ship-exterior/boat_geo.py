# -*- coding: utf-8 -*-
"""
boat_geo.py — procedural kit-of-parts geometry for the canal flagship 「枫桥号」 (exterior).

All coordinates in this module are glTF space: +X = port, +Y = up, +Z = bow (metres, waterline y=0).
build_boat_exterior.py converts to Blender Z-up (x, -z, y) when realizing meshes.

The boat is assembled from independently named KIT_* parts (see build_boat() at the bottom);
every prop generator writes LOCAL coordinates around its own pivot so pieces can be reused,
re-instanced or swapped in-engine.
"""
import math
import random
from mathutils import Vector, Matrix, Euler

TAU = math.tau
PI = math.pi


# =============================================================================
#  small math helpers
# =============================================================================
def V(x, y, z):
    return Vector((x, y, z))


def lerp(a, b, t):
    return a + (b - a) * t


def clamp(x, a=0.0, b=1.0):
    return a if x < a else (b if x > b else x)


def smoothstep(a, b, x):
    t = clamp((x - a) / (b - a + 1e-12))
    return t * t * (3.0 - 2.0 * t)


def catmull(points, per=8, closed=False):
    pts = [Vector(p) for p in points]
    n = len(pts)
    out = []

    def get(i):
        if closed:
            return pts[i % n]
        return pts[max(0, min(n - 1, i))]

    segs = n if closed else n - 1
    for i in range(segs):
        p0, p1, p2, p3 = get(i - 1), get(i), get(i + 1), get(i + 2)
        for k in range(per):
            t = k / per
            t2 = t * t
            t3 = t2 * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    if not closed:
        out.append(pts[-1].copy())
    return out


def rot_vec(p, rot):
    if rot is None or (rot[0] == 0 and rot[1] == 0 and rot[2] == 0):
        return Vector(p)
    return Euler(rot, "XYZ").to_matrix() @ Vector(p)


# =============================================================================
#  Mesh builder (stores glTF-space vertices + per-corner UVs + per-face material)
# =============================================================================
class MB:
    def __init__(self, name):
        self.name = name
        self.verts = []
        self.faces = []
        self.mats = []
        self.smooth = []
        self.uvs = []

    def vert(self, p):
        self.verts.append((float(p[0]), float(p[1]), float(p[2])))
        return len(self.verts) - 1

    def addv(self, pts):
        return [self.vert(p) for p in pts]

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
        ids = self.addv(pts)
        self.face(ids, mat, uv, smooth)
        return ids

    def quad(self, p0, p1, p2, p3, mat, uv=None, smooth=False):
        return self.poly([p0, p1, p2, p3], mat, uv, smooth)

    def tri(self, p0, p1, p2, mat, uv=None, smooth=False):
        return self.poly([p0, p1, p2], mat, uv, smooth)

    def empty(self):
        return len(self.faces) == 0


# =============================================================================
#  Primitive builders
# =============================================================================
def prof_roundrect(hw, hh, r=0.02, n=2):
    """Rounded rectangle profile (lateral, vertical), CCW, centred on origin."""
    r = min(r, hw * 0.98, hh * 0.98)
    pts = []
    corners = [(hw - r, hh - r, 0.0), (-(hw - r), hh - r, PI / 2), (-(hw - r), -(hh - r), PI), (hw - r, -(hh - r), 3 * PI / 2)]
    for (cx, cy, a0) in corners:
        if r <= 1e-6:
            pts.append((cx, cy))
            continue
        for k in range(n + 1):
            a = a0 + (PI / 2) * k / n
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def prof_circle(r=1.0, seg=10, ry=None, phase=0.0):
    ry = r if ry is None else ry
    return [(r * math.cos(phase + TAU * k / seg), ry * math.sin(phase + TAU * k / seg)) for k in range(seg)]


def prof_halfround(hw, hh_up, hh_down=0.0, n=6):
    """Dome-like half-round profile sitting on the origin line (for ridges / strakes)."""
    pts = [(-hw, -hh_down), (hw, -hh_down), (hw, 0.0)]
    for k in range(1, n):
        a = (PI / 2) * k / n
        pts.append((hw * math.cos(a), hh_up * math.sin(a) + hh_down * (math.cos(a) ** 2) * 0.0))
    pts += [(-hw, 0.0)]
    return pts


def make_frames(path, up_hint=(0, 1, 0), closed=False):
    n = len(path)
    pts = [Vector(p) for p in path]
    out = []
    up0 = Vector(up_hint)
    for i in range(n):
        if closed:
            t = pts[(i + 1) % n] - pts[(i - 1) % n]
        else:
            t = pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]
        if t.length < 1e-9:
            t = Vector((0, 0, 1))
        t.normalize()
        u = up0 - t * up0.dot(t)
        if u.length < 1e-4:
            alt = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
            u = alt - t * alt.dot(t)
        u.normalize()
        l = u.cross(t)  # for t=+Z, u=+Y -> l=+X
        out.append((pts[i].copy(), t, u, l))
    return out


def sweep(mb, path, profile, mat, closed=False, up_hint=(0, 1, 0), caps=True, smooth=False,
          u_scale=1.0, v_scale=1.0, scale_list=None, u0=0.0, v0=0.0, cap_mat=None, frames=None, normals=None,
          swap_uv=False):
    """Sweep a 2D profile along a 3D path. profile = [(lateral, up), ...]."""
    fr = frames if frames is not None else make_frames(path, up_hint, closed)
    n = len(fr)
    m = len(profile)
    rings = []
    cum = [0.0]
    for i in range(1, n):
        cum.append(cum[-1] + (fr[i][0] - fr[i - 1][0]).length)
    for i, (p, t, u, l) in enumerate(fr):
        sc = 1.0 if scale_list is None else scale_list[i]
        ring = []
        for (px, py) in profile:
            q = p + l * (px * sc) + u * (py * sc) if normals is None else p + Vector(normals[i]) * (py * sc) + l * (px * sc)
            ring.append(mb.vert(q))
        rings.append(ring)
    segs = n if closed else n - 1
    for i in range(segs):
        a, b = rings[i], rings[(i + 1) % n]
        ua = u0 + cum[i] * u_scale
        ub = u0 + (cum[(i + 1) % n] if (i + 1) < n else cum[-1] + (fr[0][0] - fr[-1][0]).length) * u_scale
        for k in range(m):
            k2 = (k + 1) % m
            va = v0 + (k / m) * v_scale
            vb = v0 + ((k + 1) / m) * v_scale
            if swap_uv:
                mb.face([a[k], a[k2], b[k2], b[k]], mat, [(va, ua), (vb, ua), (vb, ub), (va, ub)], smooth)
            else:
                mb.face([a[k], a[k2], b[k2], b[k]], mat, [(ua, va), (ua, vb), (ub, vb), (ub, va)], smooth)
    cm = cap_mat or mat
    if caps and not closed:
        mb.face(list(reversed(rings[0])), cm, None, False)
        mb.face(rings[-1], cm, None, False)
    return rings


def tube(mb, path, radius, mat, seg=8, caps=True, closed=False, up_hint=(0, 1, 0), u_scale=1.0, v_tiles=1.0,
         radii=None, squash=1.0, smooth=True, frames=None):
    """Round tube along a path; radius scalar or list (per point) or (r0, r1) tuple."""
    pts = [Vector(p) for p in path]
    n = len(pts)
    if isinstance(radius, (tuple, list)) and len(radius) == 2 and not isinstance(radius[0], (tuple, list)):
        rlist = [lerp(radius[0], radius[1], i / max(1, n - 1)) for i in range(n)]
    elif isinstance(radius, (list, tuple)):
        rlist = list(radius)
    else:
        rlist = [radius] * n
    fr = frames if frames is not None else make_frames(pts, up_hint, closed)
    rings = []
    for i, (p, t, u, l) in enumerate(fr):
        r = rlist[i]
        ring = []
        for k in range(seg):
            a = TAU * k / seg
            ring.append(mb.vert(p + l * (math.cos(a) * r) + u * (math.sin(a) * r * squash)))
        rings.append(ring)
    cum = [0.0]
    for i in range(1, n):
        cum.append(cum[-1] + (pts[i] - pts[i - 1]).length)
    segs = n if closed else n - 1
    for i in range(segs):
        a, b = rings[i], rings[(i + 1) % n]
        ua = cum[i] * u_scale
        ub = (cum[i + 1] if i + 1 < n else cum[-1] + (pts[0] - pts[-1]).length) * u_scale
        for k in range(seg):
            k2 = (k + 1) % seg
            va = (k / seg) * v_tiles
            vb = ((k + 1) / seg) * v_tiles
            mb.face([a[k], a[k2], b[k2], b[k]], mat, [(ua, va), (ua, vb), (ub, vb), (ub, va)], smooth)
    if caps and not closed:
        mb.face(list(reversed(rings[0])), mat, None, False)
        mb.face(rings[-1], mat, None, False)
    return rings


def lathe(mb, profile, origin=(0, 0, 0), axis=(0, 1, 0), seg=20, mat="M_Brass", u_tiles=1.0, v_scale=1.0,
          smooth=True, cap_top=True, cap_bottom=True, ex=None, phase=0.0, cap_mat=None, closed_profile=False):
    """Revolve profile [(radius, height), ...] around an arbitrary axis."""
    org = Vector(origin)
    ez = Vector(axis).normalized()
    if ex is None:
        ex = Vector((1, 0, 0)) if abs(ez.x) < 0.9 else Vector((0, 0, 1))
        ex = (ex - ez * ex.dot(ez)).normalized()
    ex = Vector(ex)
    ex = (ex - ez * ex.dot(ez)).normalized()
    ey = ez.cross(ex)
    rings = []
    for (r, h) in profile:
        ring = []
        for k in range(seg):
            a = phase + TAU * k / seg
            ring.append(mb.vert(org + ex * (r * math.cos(a)) + ey * (r * math.sin(a)) + ez * h))
        rings.append(ring)
    cum = [0.0]
    for i in range(1, len(profile)):
        cum.append(cum[-1] + math.hypot(profile[i][0] - profile[i - 1][0], profile[i][1] - profile[i - 1][1]))
    n = len(profile)
    segs = n if closed_profile else n - 1
    for i in range(segs):
        a, b = rings[i], rings[(i + 1) % n]
        va = cum[i] * v_scale
        vb = (cum[i + 1] if i + 1 < n else cum[-1] + 0.01) * v_scale
        for k in range(seg):
            k2 = (k + 1) % seg
            ua = (k / seg) * u_tiles
            ub = ((k + 1) / seg) * u_tiles
            mb.face([a[k], a[k2], b[k2], b[k]], mat, [(ua, va), (ub, va), (ub, vb), (ua, vb)], smooth)
    cm = cap_mat or mat
    if not closed_profile:
        if cap_bottom and profile[0][0] > 1e-4:
            mb.face(list(reversed(rings[0])), cm, None, False)
        if cap_top and profile[-1][0] > 1e-4:
            mb.face(rings[-1], cm, None, False)
    return rings


def disc(mb, center, right, up, r, mat, seg=24, smooth=False, uv_scale=1.0, uv_center=(0.5, 0.5)):
    c = Vector(center)
    R = Vector(right).normalized()
    U = Vector(up).normalized()
    ring = [mb.vert(c + R * (r * math.cos(TAU * k / seg)) + U * (r * math.sin(TAU * k / seg))) for k in range(seg)]
    uvs = [(uv_center[0] + uv_scale * 0.5 * math.cos(TAU * k / seg), uv_center[1] + uv_scale * 0.5 * math.sin(TAU * k / seg)) for k in range(seg)]
    mb.face(ring, mat, uvs, smooth)
    return ring


def xform_pts(pts, origin=(0, 0, 0), rot=(0, 0, 0)):
    o = Vector(origin)
    return [o + rot_vec(p, rot) for p in pts]


def flat_box(mb, center, size, mat, rot=(0, 0, 0), uv_scale=1.0, uv_axes=None):
    """Cheap box with 24 verts, box-projected UVs (world-based, grain along Z by default)."""
    sx, sy, sz = size[0] * 0.5, size[1] * 0.5, size[2] * 0.5
    c = Vector(center)
    # faces defined as (normal, right, up) in local space; corners c - r - u etc.
    defs = [
        ((1, 0, 0), (0, 0, -1), (0, 1, 0)),   # +X : u along -Z? keep u along Z
        ((-1, 0, 0), (0, 0, 1), (0, 1, 0)),
        ((0, 1, 0), (1, 0, 0), (0, 0, -1)),
        ((0, -1, 0), (1, 0, 0), (0, 0, 1)),
        ((0, 0, 1), (1, 0, 0), (0, 1, 0)),
        ((0, 0, -1), (-1, 0, 0), (0, 1, 0)),
    ]
    for (n, r, u) in defs:
        nv, rv, uv_ = Vector(n), Vector(r), Vector(u)
        # half extents along r and u
        hr = abs(rv.x) * sx + abs(rv.y) * sy + abs(rv.z) * sz
        hu = abs(uv_.x) * sx + abs(uv_.y) * sy + abs(uv_.z) * sz
        hn = abs(nv.x) * sx + abs(nv.y) * sy + abs(nv.z) * sz
        cc = c + nv * hn
        pts = [cc - rv * hr - uv_ * hu, cc + rv * hr - uv_ * hu, cc + rv * hr + uv_ * hu, cc - rv * hr + uv_ * hu]
        if rot and any(rot):
            pts = [c + rot_vec(p - c, rot) for p in pts]
        if uv_axes is None:
            # u = along Z for side faces, along X for top/bottom & ends
            if abs(nv.x) > 0.5:
                uvl = [(p.z * uv_scale, p.y * uv_scale) for p in pts]
            elif abs(nv.y) > 0.5:
                uvl = [(p.x * uv_scale, p.z * uv_scale) for p in pts]
            else:
                uvl = [(p.x * uv_scale, p.y * uv_scale) for p in pts]
        else:
            uvl = uv_axes(pts)
        mb.poly(pts, mat, uvl, False)


def bevel_box(mb, center, size, mat, bevel=0.02, seg=1, rot=(0, 0, 0), uv_scale=1.0, smooth=False, uv_axes=None):
    """Chamfered / bevelled box built with bmesh, appended to mb with box-projected UVs."""
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    sx, sy, sz = size
    for v in bm.verts:
        v.co.x *= sx
        v.co.y *= sy
        v.co.z *= sz
    if bevel and bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bevel, min(size) * 0.45), segments=seg, affect="EDGES", profile=0.5, clamp_overlap=True)
    R = Euler(rot, "XYZ").to_matrix() if rot and any(rot) else None
    C = Vector(center)
    bm.normal_update()
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    vmap = {}
    for v in bm.verts:
        p = (R @ v.co if R is not None else v.co) + C
        vmap[v.index] = mb.vert(p)
    for f in bm.faces:
        n = f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        pts, uvl = [], []
        for l in f.loops:
            p = (R @ l.vert.co if R is not None else l.vert.co) + C
            pts.append(p)
            if uv_axes is not None:
                uvl.append(uv_axes(p))
            elif ax == 0:
                uvl.append((p.z * uv_scale, p.y * uv_scale))
            elif ax == 1:
                uvl.append((p.z * uv_scale, p.x * uv_scale))
            else:
                uvl.append((p.x * uv_scale, p.y * uv_scale))
        mb.face([vmap[l.vert.index] for l in f.loops], mat, uvl, smooth)
    bm.free()


def add_plane(mb, center, facing, w, h, mat, uv_rect=(0.0, 0.0, 1.0, 1.0), rot=(0, 0, 0), nx=1, ny=1, offset_dir=None):
    """Upright textured plane facing '+x','-x','+z','-z','+y'. u runs left->right as seen from the front, v bottom->top."""
    dirs = {
        "+x": (Vector((0, 0, -1)), Vector((0, 1, 0)), Vector((1, 0, 0))),
        "-x": (Vector((0, 0, 1)), Vector((0, 1, 0)), Vector((-1, 0, 0))),
        "+z": (Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))),
        "-z": (Vector((-1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, -1))),
        "+y": (Vector((1, 0, 0)), Vector((0, 0, -1)), Vector((0, 1, 0))),
    }
    right, up, nrm = dirs[facing]
    c = Vector(center)
    u0, v0, u1, v1 = uv_rect
    ids = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            fx = i / nx
            fy = j / ny
            p = c + right * ((fx - 0.5) * w) + up * ((fy - 0.5) * h)
            if rot and any(rot):
                p = c + rot_vec(p - c, rot)
            ids.append((mb.vert(p), (lerp(u0, u1, fx), lerp(v0, v1, fy))))
    for j in range(ny):
        for i in range(nx):
            a = ids[j * (nx + 1) + i]
            b = ids[j * (nx + 1) + i + 1]
            cc = ids[(j + 1) * (nx + 1) + i + 1]
            d = ids[(j + 1) * (nx + 1) + i]
            mb.face([a[0], b[0], cc[0], d[0]], mat, [a[1], b[1], cc[1], d[1]], False)


# =============================================================================
#  Hull definition (glTF space: +Z bow, +X port, +Y up; waterline y=0)
# =============================================================================
HULL_CTRL = [
    (-11.10, 1.42, 1.62, 0.05),
    (-10.55, 2.10, 1.42, -0.18),
    (-9.40, 2.46, 1.26, -0.38),
    (-7.00, 2.60, 1.17, -0.52),
    (-3.50, 2.62, 1.13, -0.55),
    (0.20, 2.62, 1.12, -0.55),
    (3.50, 2.58, 1.16, -0.55),
    (6.30, 2.42, 1.26, -0.50),
    (8.30, 1.98, 1.45, -0.38),
    (9.60, 1.36, 1.70, -0.20),
    (10.45, 0.70, 1.96, 0.08),
    (10.95, 0.18, 2.22, 0.42),
    (11.25, 0.04, 2.46, 0.74),
]
HULL_DENSE = sorted([(p.x, p.y, p.z, p.w) for p in catmull(HULL_CTRL, per=10)], key=lambda r: r[0])
BOW_Z = 11.25
STERN_Z = -11.10
HULL_C = 0.62  # bilge exponent (smaller -> fuller, more vertical topsides)


def hull_at(z):
    rows = HULL_DENSE
    if z <= rows[0][0]:
        return rows[0][1:]
    if z >= rows[-1][0]:
        return rows[-1][1:]
    lo, hi = 0, len(rows) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if rows[mid][0] <= z:
            lo = mid
        else:
            hi = mid
    a, b = rows[lo], rows[hi]
    t = (z - a[0]) / (b[0] - a[0] + 1e-12)
    return (lerp(a[1], b[1], t), lerp(a[2], b[2], t), lerp(a[3], b[3], t))


def theta_for_y(z, y, _at=None):
    w, s, b = _at if _at is not None else hull_at(z)
    if y <= b:
        return 0.0
    if y >= s:
        return PI / 2
    t = (y - b) / (s - b)
    cth = (1.0 - t) ** (1.0 / HULL_C)
    return math.acos(clamp(cth, 0.0, 1.0))


def hull_pt(z, th, side=1, _at=None):
    w, s, b = _at if _at is not None else hull_at(z)
    x = side * w * math.sin(th)
    y = b + (s - b) * (1.0 - math.cos(th) ** HULL_C)
    return Vector((x, y, z))


def hull_x_at_y(z, y, side=1):
    at = hull_at(z)
    th = theta_for_y(z, y, at)
    return side * at[0] * math.sin(th)


def sheer_at(z):
    return hull_at(z)[1]


def deck_y(z, x=0.0):
    """Deck surface height (glTF y) at station z with camber."""
    w, s, b = hull_at(z)
    y = s - 0.105
    xd = max(0.25, hull_x_at_y(z, y) + 0.02)
    return y + 0.045 * (1.0 - clamp(abs(x) / xd) ** 2)


def gunwale_x(z):
    w, s, b = hull_at(z)
    return hull_x_at_y(z, s - 0.03) + 0.025


def deck_halfwidth(z):
    return hull_x_at_y(z, sheer_at(z) - 0.105) + 0.02


# =============================================================================
#  PARTS registry
# =============================================================================
PARTS = []
NODE_META = {}


def register(name, mb, pivot=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0), role="kit", parent="FengqiaoHao"):
    if mb.empty():
        print("[geo] WARN empty part", name)
    PARTS.append({"name": name, "mb": mb, "pivot": tuple(float(v) for v in pivot), "rot": tuple(float(v) for v in rot)})
    NODE_META[name] = {"role": role, "pivot": [round(float(v), 4) for v in pivot], "rot": [round(float(v), 4) for v in rot], "parent": parent}
    return mb


def new_part(name, pivot=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0), role="kit", parent="FengqiaoHao"):
    mb = MB(name)
    register(name, mb, pivot, rot, role=role, parent=parent)
    return mb


def add_grid(mb, pts, uvs, mat, flip=False, smooth=True):
    """Shared-vertex (nr x nc) grid; pts[i][j] = Vector, uvs[i][j] = (u, v)."""
    nr, nc = len(pts), len(pts[0])
    ids = [[mb.vert(pts[i][j]) for j in range(nc)] for i in range(nr)]
    for i in range(nr - 1):
        for j in range(nc - 1):
            q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
            if flip:
                q = q[::-1]
            mb.face([ids[a][b] for a, b in q], mat, [uvs[a][b] for a, b in q], smooth)
    return ids


# =============================================================================
#  HULL
# =============================================================================
def build_hull():
    mb = new_part("KIT_Hull", role="hull")
    rows = HULL_DENSE
    # (material, lower Y bound, upper Y bound, theta segments); bounds may be absolute or ('S', offset below sheer)
    bands = [
        ("M_HullRed", None, 0.075, 9),      # None = start at the keel centreline (theta=0); covers the underwater body
        ("M_Cream", 0.075, 0.205, 3),
        ("M_BrassTrim", 0.205, 0.245, 1),
        ("M_HullTeal", 0.245, ("S", -0.215), 12),
        ("M_Cream", ("S", -0.215), None, 3),
    ]
    for (mat, y0, y1, K) in bands:
        pts_all, uv_all = [], []
        for (z, w, s, b) in rows:
            at = (w, s, b)
            ta = 0.0 if y0 is None else (theta_for_y(z, y0, at) if not isinstance(y0, tuple) else theta_for_y(z, s + y0[1], at))
            tb = PI / 2 if y1 is None else (theta_for_y(z, y1, at) if not isinstance(y1, tuple) else theta_for_y(z, s + y1[1], at))
            if tb - ta < 1e-4:
                continue
            row_pts = []
            row_uv = []
            for k in range(K + 1):
                th = lerp(ta, tb, k / K)
                x = w * math.sin(th)
                y = b + (s - b) * (1.0 - math.cos(th) ** HULL_C)
                row_pts.append((x, y, z))
                row_uv.append((z * 0.22 + 0.11, th * 0.72))
            pts_all.append(row_pts)
            uv_all.append(row_uv)
        add_grid(mb, pts_all, uv_all, mat, flip=False, smooth=True)
        add_grid(mb, [[(-p[0], p[1], p[2]) for p in r] for r in pts_all], uv_all, mat, flip=True, smooth=True)
    build_transom(mb)
    return mb


def _hull_band_mat(y, sheer):
    if y < 0.075:
        return "M_HullRed"
    if y < 0.205:
        return "M_Cream"
    if y < 0.245:
        return "M_BrassTrim"
    if y > sheer - 0.215:
        return "M_Cream"
    return "M_HullTeal"


def build_transom(mb):
    z_end = STERN_Z
    at = hull_at(z_end)
    w, s, b = at
    C = Vector((0.0, (s + b) * 0.5, z_end - 0.065))
    ns, nr = 16, 9
    rs = [0.03 + 0.97 * (i / nr) for i in range(nr + 1)]
    # boundary points from starboard sheer -> keel -> port sheer
    bnd = []
    for k in range(2 * ns + 1):
        if k <= ns:
            side = -1
            th = (PI / 2) * (1.0 - k / ns)
        else:
            side = 1
            th = (PI / 2) * ((k - ns) / ns)
        q = hull_pt(z_end, th, side, at)
        bnd.append(Vector((q.x, q.y, z_end)))
    for i in range(nr):
        r0, r1 = rs[i], rs[i + 1]
        for k in range(2 * ns):
            p00 = C + (bnd[k] - C) * r0
            p01 = C + (bnd[k + 1] - C) * r0
            p11 = C + (bnd[k + 1] - C) * r1
            p10 = C + (bnd[k] - C) * r1
            yc = (p00.y + p01.y + p10.y + p11.y) / 4.0
            mat = _hull_band_mat(yc, s)
            def uv(p):
                return (p.x * 0.26 + 0.5, p.y * 0.42 + 0.30)
            mb.face(mb.addv([p00, p01, p11, p10]), mat, [uv(p00), uv(p01), uv(p11), uv(p10)], True)
    # tiny centre cap
    ring = []
    for k in range(0, 2 * ns + 1, 2):
        ring.append(mb.vert(C + (bnd[k] - C) * rs[0]))
    mb.face(list(reversed(ring)), _hull_band_mat(C.y, s), [(0.5, 0.5)] * len(ring), False)


def build_deck():
    mb = new_part("KIT_Deck", role="hull")
    nz, nx = 86, 16
    z0, z1 = -11.06, 11.10
    pts, uvs = [], []
    for i in range(nz):
        z = lerp(z0, z1, i / (nz - 1))
        hw = deck_halfwidth(z)
        row, row_uv = [], []
        for j in range(nx + 1):
            x = hw * (2.0 * j / nx - 1.0)
            y = deck_y(z, x) + 0.004
            row.append((x, y, z))
            row_uv.append((x * 0.30 + 0.5, z * 0.20 + 0.5))
        pts.append(row)
        uvs.append(row_uv)
    add_grid(mb, pts, uvs, "M_Deck", flip=True, smooth=True)
    # teak margin planks along both deck edges
    for side in (1, -1):
        path = []
        for i in range(70):
            z = lerp(-11.03, 11.02, i / 69)
            x = side * (deck_halfwidth(z) - 0.06)
            path.append((x, deck_y(z, x) + 0.018, z))
        sweep(mb, path, prof_roundrect(0.068, 0.024, 0.014, 1), "M_Teak", up_hint=(0, 1, 0), caps=True,
              u_scale=0.55, v_scale=1.0, smooth=False)
    # centre king plank on foredeck & aft deck (accent)
    for (za, zb) in [(-10.9, -8.9), (6.9, 9.6)]:
        path = []
        for i in range(14):
            z = lerp(za, zb, i / 13)
            path.append((0.0, deck_y(z, 0.0) + 0.02, z))
        sweep(mb, path, prof_roundrect(0.10, 0.022, 0.012, 1), "M_Teak", up_hint=(0, 1, 0), caps=True,
              u_scale=0.55, v_scale=1.0, smooth=False)
    return mb


def build_gunwale_and_trim():
    mb = new_part("KIT_Hull_Trim", role="hull")
    # ---- gunwale cap (teak) following the sheer on both sides
    for side in (1, -1):
        path = []
        zs = [lerp(-11.08, 11.16, i / 74) for i in range(75)]
        for z in zs:
            path.append((side * gunwale_x(z), sheer_at(z) + 0.015, z))
        sweep(mb, path, prof_roundrect(0.135, 0.052, 0.028, 2), "M_Teak", up_hint=(0, 1, 0), caps=True,
              u_scale=0.55, v_scale=1.0, smooth=False)
        # outer rubbing strake (teak belting) at y ~ 0.43 with rounded profile and tapered ends
        z_r = [lerp(-10.86, 10.78, i / 58) for i in range(59)]
        rp = []
        for z in z_r:
            y = 0.43 + 0.045 * (z / 11.0) ** 2 * 2.0
            x = side * (hull_x_at_y(z, y) + 0.035)
            rp.append((x, y, z))
        sc = []
        for i in range(len(rp)):
            t = min(i, len(rp) - 1 - i) / 6.0
            sc.append(0.35 + 0.65 * smoothstep(0.0, 1.0, t))
        sweep(mb, rp, prof_roundrect(0.058, 0.078, 0.045, 2), "M_Teak", up_hint=(0, 1, 0), caps=True,
              u_scale=0.6, v_scale=1.0, smooth=True, scale_list=sc)
        # brass finials at both ends of the rub rail
        for end in (rp[0], rp[-1]):
            lathe(mb, [(0.0, -0.03), (0.05, -0.02), (0.062, 0.02), (0.05, 0.065), (0.02, 0.085), (0.0, 0.09)],
                  origin=end, axis=(0, 0, 1 if end is rp[-1] else -1), seg=10, mat="M_Brass", smooth=True, cap_top=False, cap_bottom=False)
        # brass bolt heads along the rubbing strake
        n = 46
        for i in range(n):
            z = lerp(-10.35, 10.3, i / (n - 1))
            y = 0.43 + 0.045 * (z / 11.0) ** 2
            x = side * (hull_x_at_y(z, y) + 0.058 + 0.035 * 0.0)
            c = Vector((side * (hull_x_at_y(z, y) + 0.030), y, z))
            lathe(mb, [(0.031, 0.0), (0.030, 0.010), (0.023, 0.020), (0.012, 0.028), (0.0, 0.031)],
                  origin=c, axis=(side, 0, 0), seg=8, mat="M_BrassAged", smooth=True, cap_bottom=False, cap_top=False)
        # thin gilded moulding below the gunwale cap
        mp = []
        for z in zs[2:-2]:
            y = sheer_at(z) - 0.255
            mp.append((side * (hull_x_at_y(z, y) + 0.012), y, z))
        sweep(mb, mp, prof_roundrect(0.018, 0.022, 0.012, 1), "M_BrassTrim", up_hint=(0, 1, 0), caps=True,
              u_scale=0.5, v_scale=1.0, smooth=True)
    return mb


# =============================================================================
#  CHINESE HIP ROOF (庑殿顶) with curved slopes, upturned corners, real tube tiles
# =============================================================================
class HipRoof:
    """Parametric hip roof: ridge along Z at x=0, four curved slopes with flying-eave corners."""

    def __init__(self, cz, hw, hl, rl, y_eave, y_ridge, lift=0.42, ext=0.24, cs=0.58, power=1.55, tilt=0.86):
        self.cz, self.hw, self.hl, self.rl = cz, hw, hl, rl
        self.y_eave, self.y_ridge = y_eave, y_ridge
        self.lift, self.ext, self.cs, self.power, self.tilt = lift, ext, cs, power, tilt

    def base(self, face, v, u):
        c = smoothstep(self.cs, 1.0, abs(v)) * u ** 3
        sv = 1.0 if v >= 0 else -1.0
        if face in ("port", "stbd"):
            sx = 1.0 if face == "port" else -1.0
            x = sx * (u * self.hw + self.ext * c)
            z = self.cz + v * (self.rl * (1 - u) + self.hl * u) + sv * self.ext * self.tilt * c
        else:
            sz = 1.0 if face == "fore" else -1.0
            x = v * (self.hw * u) + sv * self.ext * c
            z = self.cz + sz * (self.rl + (self.hl - self.rl) * u + self.ext * self.tilt * c)
        y = self.y_eave + (self.y_ridge - self.y_eave) * (max(0.0, 1.0 - u) ** self.power) + self.lift * c
        return Vector((x, y, z))

    def normal(self, face, v, u, eps=0.004):
        u0, u1 = max(0.0, u - eps), min(1.09, u + eps)
        du = self.base(face, v, u1) - self.base(face, v, u0)
        v0, v1 = max(-1.02, v - eps), min(1.02, v + eps)
        dv = self.base(face, v1, u) - self.base(face, v0, u)
        n = du.cross(dv)
        if n.length < 1e-12:
            return Vector((0, 1, 0))
        n.normalize()
        if n.y < 0:
            n = -n
        return n

    def tangent_u(self, face, v, u, eps=0.004):
        u0, u1 = max(0.0, u - eps), u + eps
        t = self.base(face, v, u1) - self.base(face, v, u0)
        return t.normalized() if t.length > 1e-12 else Vector((0, 0, 1))

    def eave_loop(self, per=26):
        """Dense eave loop ordered port(aft->fore), fore(port->stbd), stbd(fore->aft), aft(stbd->port)."""
        loop = []
        spec = [("port", -1, 1), ("fore", 1, -1), ("stbd", 1, -1), ("aft", -1, 1)]
        for (face, va, vb) in spec:
            for i in range(per):
                v = lerp(va, vb, i / per)
                p = self.base(face, v, 1.0)
                o = Vector((p.x, 0.0, p.z - self.cz))
                o = o.normalized() if o.length > 1e-9 else Vector((0, 0, 1))
                loop.append((p, o))
        return loop


def _roof_ridge_profile():
    return [(-0.165, -0.06), (0.165, -0.06), (0.165, 0.025), (0.125, 0.055), (0.125, 0.105), (0.088, 0.135),
            (0.078, 0.185), (0.042, 0.222), (0.0, 0.236), (-0.042, 0.222), (-0.078, 0.185), (-0.088, 0.135),
            (-0.125, 0.105), (-0.125, 0.055), (-0.165, 0.025)]


def _hip_ridge_profile():
    return [(-0.080, -0.030), (0.080, -0.030), (0.080, 0.030), (0.055, 0.078), (0.0, 0.098), (-0.055, 0.078), (-0.080, 0.030)]


def build_roof(tag, roof, role_prefix="KIT_Roof", tile_pitch=0.235, wall_x=1.82, wall_z0=-8.62, wall_z1=-2.60,
               finial="gourd", dougong_positions=None):
    """Build 3 modular parts: KIT_Roof_<tag>_Tiles / _Ridge / _Eaves."""
    R = roof
    cz, hw, hl, rl = R.cz, R.hw, R.hl, R.rl
    yE, yR = R.y_eave, R.y_ridge

    # ------------------------------------------------------------------ TILES
    mt = new_part(f"{role_prefix}_{tag}_Tiles", role="roof_tiles")
    # 1) continuous pan-tile bed over the 4 curved slopes
    for (face, sgn_x, off) in (("port", 1, 0.0), ("stbd", -1, 0.37), ("fore", 1, 0.61), ("aft", -1, 0.19)):
        nu, nv = 14, 28
        pts, uvs = [], []
        for iu in range(nu + 1):
            u = iu / nu
            row, ruv = [], []
            for iv in range(nv + 1):
                v = -1.0 + 2.0 * iv / nv
                p = R.base(face, v, u)
                row.append(p)
                along = (v * hl) if face in ("port", "stbd") else (v * hw)
                ruv.append((along / 1.75 + off + 0.5, 1.0 - u * 1.0))
            pts.append(row)
            uvs.append(ruv)
        add_grid(mt, pts, uvs, "M_RoofTile", flip=(face in ("stbd", "aft", "fore")), smooth=True)

    # 2) half-round tube tile rows (筒瓦垄) running ridge -> eave, four slopes
    seg = 8
    for (face, along_eave, is_side) in (("port", hl, True), ("stbd", hl, True), ("fore", hw, False), ("aft", hw, False)):
        vmax = 0.935
        ncol = max(3, int(round(2.0 * along_eave * vmax / tile_pitch)) + 1)
        us = [0.030, 0.085, 0.155, 0.235, 0.325, 0.415, 0.505, 0.595, 0.685, 0.765, 0.84, 0.905, 0.955, 0.995, 1.035]
        for j in range(ncol):
            v = lerp(-vmax, vmax, j / (ncol - 1))
            cs, ns, ts, ls = [], [], [], []
            for u in us:
                p = R.base(face, v, u)
                n = R.normal(face, v, min(u, 1.02))
                t = R.tangent_u(face, v, min(u, 1.01))
                cs.append(p + n * 0.022)
                ns.append(n)
                ts.append(t)
                ls.append(n.cross(t).normalized())
            rings = []
            cum = [0.0]
            for i in range(1, len(us)):
                cum.append(cum[-1] + (cs[i] - cs[i - 1]).length)
            for i in range(len(us)):
                r = 0.050 + 0.011 * us[i]
                ring = []
                for k in range(seg):
                    a = TAU * k / seg
                    ring.append(mt.vert(cs[i] + ls[i] * (r * 1.06 * math.cos(a)) + ns[i] * (r * 0.98 * math.sin(a))))
                rings.append(ring)
            for i in range(len(us) - 1):
                for k in range(seg):
                    k2 = (k + 1) % seg
                    ua = (k / seg)
                    ub = ((k + 1) / seg)
                    va, vb = cum[i] * 3.35, cum[i + 1] * 3.35
                    mt.face([rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]], "M_TileGlaze",
                            [(ua, va), (ub, va), (ub, vb), (ua, vb)], True)
            # eave-end cap (瓦当): collar + decorated disc
            cend = cs[-1]
            tend = ts[-1]
            lend = ls[-1]
            lathe(mt, [(0.060, -0.012), (0.069, 0.004), (0.069, 0.026), (0.061, 0.038)], origin=cend, axis=tend, ex=lend,
                  seg=10, mat="M_TileGlaze", cap_top=False, cap_bottom=False, smooth=True, u_tiles=1.0, v_scale=1.0)
            disc(mt, cend + tend * 0.040, lend, tend.cross(lend), 0.058, "M_TileEnd", seg=14, smooth=True, uv_scale=0.96)
        # 3) drip tiles (滴水) between tube rows at the eave
        for j in range(ncol - 1):
            v = lerp(-vmax, vmax, (j + 0.5) / (ncol - 1))
            pe = R.base(face, v, 1.0)
            ne = R.normal(face, v, 1.0)
            te = R.tangent_u(face, v, 1.0)
            le = ne.cross(te).normalized()
            D = (te * 0.55 + Vector((0, -0.85, 0))).normalized()
            c0 = pe + ne * 0.03
            pts = [c0 + le * 0.085 + D * (-0.02), c0 - le * 0.085 + D * (-0.02), c0 - le * 0.105 + D * 0.05,
                   c0 + D * 0.135, c0 + le * 0.105 + D * 0.05]
            mt.poly(pts, "M_TileGlaze", [(0.1, 0.9), (0.9, 0.9), (0.95, 0.45), (0.5, 0.05), (0.05, 0.45)], False)
            # small raised bead on the drip tile
            mt.poly([c0 + le * 0.025 + D * 0.02 + ne * 0.008, c0 - le * 0.025 + D * 0.02 + ne * 0.008,
                     c0 - le * 0.03 + D * 0.06 + ne * 0.008, c0 + D * 0.10 + ne * 0.008, c0 + le * 0.03 + D * 0.06 + ne * 0.008],
                    "M_BrassAged", None, False)

    # ------------------------------------------------------------------ RIDGE
    mr = new_part(f"{role_prefix}_{tag}_Ridge", role="roof_ridge")
    # main ridge (正脊) as stacked sweep, sitting on the ridge line
    z0, z1 = cz - rl - 0.03, cz + rl + 0.03
    rpath = [Vector((0, yR, z0 + (z1 - z0) * i / 10.0)) for i in range(11)]
    sweep(mr, rpath, _roof_ridge_profile(), "M_TileGlaze", up_hint=(0, 1, 0), caps=True, smooth=True,
          u_scale=1.3, v_scale=1.0, swap_uv=True)
    # brass banding at the ridge ends + centre
    for zz in (z0 + 0.10, z1 - 0.10, cz - 0.16, cz + 0.16):
        flat_box(mr, (0, yR + 0.10, zz), (0.30, 0.20, 0.055), "M_BrassAged", uv_scale=1.0)
    # ridge-end ornaments: curling 鸱吻 horns (ridged ceramic body, gilded tip)
    for sz in (1.0, -1.0):
        zR = cz + sz * (rl + 0.01)
        rel = [(0.0, yR + 0.05, -sz * 0.10), (0.0, yR + 0.16, sz * 0.015), (0.0, yR + 0.29, sz * 0.075),
               (0.0, yR + 0.43, sz * 0.035), (0.0, yR + 0.53, -sz * 0.07), (0.0, yR + 0.55, -sz * 0.18),
               (0.0, yR + 0.49, -sz * 0.255), (0.0, yR + 0.41, -sz * 0.235)]
        hpath = catmull([(0, r[1], zR + r[2]) for r in rel], per=3)
        radii = [lerp(0.105, 0.026, (i / (len(hpath) - 1)) ** 0.85) for i in range(len(hpath))]
        tube(mr, hpath, radii, "M_CeramicDark", seg=9, caps=True, up_hint=(1, 0, 0), u_scale=0.8, v_tiles=1.0)
        tip = hpath[-1]
        lathe(mr, [(0.0, -0.02), (0.03, 0.0), (0.045, 0.035), (0.034, 0.07), (0.0, 0.10)], origin=tip, axis=(0, 1, 0), seg=10,
              mat="M_Brass", smooth=True, cap_top=False, cap_bottom=False)
        # gilded throat band where the horn grows out of the ridge
        flat_box(mr, (0, yR + 0.15, zR - sz * 0.035), (0.23, 0.07, 0.075), "M_Brass", uv_scale=1.0)
    # centre finial (宝顶 / gourd)
    fz = cz
    if finial == "gourd":
        prof = [(0.0, 0.0), (0.17, 0.0), (0.185, 0.035), (0.13, 0.065), (0.085, 0.09), (0.11, 0.13), (0.165, 0.19),
                (0.195, 0.275), (0.18, 0.35), (0.115, 0.405), (0.062, 0.43), (0.095, 0.47), (0.09, 0.52), (0.055, 0.555),
                (0.04, 0.61), (0.022, 0.66), (0.012, 0.71), (0.0, 0.78)]
        lathe(mr, prof, origin=(0, yR + 0.19, fz), axis=(0, 1, 0), seg=20, mat="M_Brass", smooth=True, cap_top=False, cap_bottom=False, v_scale=1.0)
        lathe(mr, [(0.0, 0.0), (0.21, 0.0), (0.215, 0.03), (0.17, 0.055), (0.0, 0.06)], origin=(0, yR + 0.165, fz), axis=(0, 1, 0),
              seg=20, mat="M_CeramicDark", smooth=True, cap_top=False, cap_bottom=False)
    else:  # small pagoda spire for the bridge roof
        prof = [(0.0, 0.0), (0.13, 0.0), (0.14, 0.03), (0.085, 0.06), (0.06, 0.085), (0.085, 0.115), (0.105, 0.16),
                (0.085, 0.21), (0.05, 0.25), (0.068, 0.285), (0.052, 0.33), (0.028, 0.38), (0.012, 0.46), (0.0, 0.55)]
        lathe(mr, prof, origin=(0, yR + 0.19, fz), axis=(0, 1, 0), seg=16, mat="M_Brass", smooth=True, cap_top=False, cap_bottom=False)

    # hip ridges (垂脊) + ridge beasts + gilded flying-eave horns
    hips = [("port", 1), ("port", -1), ("stbd", 1), ("stbd", -1)]
    for (face, sgn) in hips:
        us_h = [0.0, 0.06, 0.13, 0.21, 0.30, 0.39, 0.48, 0.57, 0.66, 0.74, 0.81, 0.87, 0.92, 0.96, 1.0]
        hpts, hn = [], []
        for u in us_h:
            p = R.base(face, sgn * 1.0, u)
            n = R.normal(face, sgn * 1.0, min(u, 1.0))
            hpts.append(p + n * 0.035 + Vector((0, 0.012, 0)))
            hn.append(n)
        # taper toward the corner
        sc = [0.96 - 0.20 * (i / (len(hpts) - 1)) for i in range(len(hpts))]
        sweep(mr, hpts, _hip_ridge_profile(), "M_TileGlaze", up_hint=(0, 1, 0), caps=True, smooth=True,
              u_scale=1.25, v_scale=1.0, scale_list=sc, swap_uv=True)
        # small ridge beasts
        for (u, s) in ((0.70, 0.9), (0.80, 0.82), (0.89, 0.74)):
            idx = min(range(len(us_h)), key=lambda i: abs(us_h[i] - u))
            pb = hpts[idx] + Vector((0, 0.085 * s, 0))
            prof = [(0.0, 0.0), (0.052 * s, 0.0), (0.060 * s, 0.030), (0.050 * s, 0.068), (0.030 * s, 0.098),
                    (0.020 * s, 0.128), (0.030 * s, 0.155), (0.018 * s, 0.185), (0.0, 0.215 * s)]
            lathe(mr, prof, origin=pb, axis=(0, 1, 0), seg=9, mat="M_BrassAged", smooth=True, cap_top=False, cap_bottom=False)
            lathe(mr, [(0.0, 0.0), (0.02 * s, 0.0), (0.028 * s, 0.02), (0.016 * s, 0.045), (0.0, 0.062)], origin=pb + Vector((0, 0.20 * s, 0)),
                  axis=(0, 1, 0), seg=8, mat="M_Brass", smooth=True, cap_top=False, cap_bottom=False)
        # flying-eave horn: continues past the corner, sweeping outward and up, gilded
        P1 = hpts[-1]
        out = Vector((P1.x, 0.0, P1.z - cz)).normalized()
        horn_rel = [(0.0, 0.015, 0.0), (0.055, 0.09, 0.0), (0.105, 0.185, 0.0), (0.135, 0.29, 0.0), (0.125, 0.38, 0.0), (0.08, 0.445, 0.0)]
        hp = catmull([P1 + out * r[0] + Vector((0, r[1], 0)) for r in horn_rel], per=3)
        hr = [lerp(0.070, 0.016, (i / (len(hp) - 1)) ** 0.9) for i in range(len(hp))]
        tube(mr, hp, hr, "M_Brass", seg=8, caps=True, up_hint=(0, 0, 1), u_scale=0.8, v_tiles=1.0)
        lathe(mr, [(0.0, -0.03), (0.062, -0.02), (0.078, 0.02), (0.066, 0.07), (0.03, 0.10), (0.0, 0.115)], origin=P1 + Vector((0, 0.0, 0)),
              axis=out, seg=10, mat="M_BrassAged", smooth=True, cap_top=False, cap_bottom=False)

    # ------------------------------------------------------------------ EAVES
    me = new_part(f"{role_prefix}_{tag}_Eaves", role="roof_eaves")
    # 1) eave fascia boards (封檐板) around the whole perimeter
    loop = R.eave_loop(per=20)
    lpath = [p for (p, o) in loop]
    lout = [o for (p, o) in loop]
    # sweep with lateral = outward: use custom loop (lateral from o, up from +Y)
    prof = [(-0.022, 0.012), (0.052, 0.004), (0.064, -0.055), (0.050, -0.145), (-0.022, -0.150), (-0.040, -0.060)]
    frames_f = []
    for i, p in enumerate(lpath):
        t = (lpath[(i + 1) % len(lpath)] - lpath[(i - 1) % len(lpath)]).normalized()
        up = Vector((0, 1, 0))
        l = lout[i]
        # re-orthogonalise lateral against tangent
        l = (l - t * l.dot(t)).normalized()
        u2 = t.cross(l).normalized()
        if u2.y < 0:
            u2 = -u2
        frames_f.append((p, t, u2, l))
    sweep(me, lpath, prof, "M_RedLacquer", closed=True, up_hint=(0, 1, 0), caps=False, smooth=False,
          u_scale=0.62, v_scale=1.0, frames=frames_f)
    # thin brass bead along the fascia lower edge
    bead = [p + o * 0.064 + Vector((0, -0.058, 0)) for (p, o) in loop]
    tube(me, bead, 0.014, "M_Brass", seg=6, caps=False, closed=True, up_hint=(0, 1, 0), u_scale=0.8, v_tiles=1.0)
    # 2) rafters (椽子) under the eaves
    for (face, along_eave) in (("port", hl), ("stbd", hl), ("fore", hw), ("aft", hw)):
        n = int(round(2.0 * along_eave * 0.94 / tile_pitch))
        for j in range(n + 1):
            v = lerp(-0.94, 0.94, j / n)
            p0 = R.base(face, v, 0.83)
            n0 = R.normal(face, v, 0.86)
            p1 = R.base(face, v, 0.985) + n0 * (-0.050)
            p2 = R.base(face, v, 1.0) + n0 * (-0.046)
            t2 = R.tangent_u(face, v, 1.0)
            p3 = p2 + t2 * 0.085
            # keep the tip below the rising tile edge
            p3.y -= 0.022
            path = catmull([p0 + n0 * (-0.046), (p0 + p1) * 0.5 + n0 * (-0.046), p1, p2, p3], per=2)
            sweep(me, path, prof_roundrect(0.030, 0.036, 0.010, 1), "M_RedLacquer", up_hint=(0, 1, 0), caps=True,
                  u_scale=0.8, v_scale=1.0, smooth=False)
            # gilded rafter tip cap
            flat_box(me, p3 + Vector((0, -0.002, 0)), (0.064, 0.074, 0.030), "M_BrassAged", rot=(0, 0, 0), uv_scale=1.0)
    # 3) corner support beams from wall corners to the flying eave corners
    sgns_x = (1, -1)
    for sx in sgns_x:
        for (face, sgn) in (("port", 1), ("port", -1), ("stbd", 1), ("stbd", -1)):
            if (face == "port") != (sx > 0):
                continue
            C = R.base(face, sgn * 1.0, 1.0) + R.normal(face, sgn * 1.0, 1.0) * 0.05
            z_wall = wall_z1 if sgn > 0 else wall_z0
            S = Vector((sx * wall_x, yE - 0.04, z_wall))
            path = catmull([S, (sx * (wall_x + 0.10), yE - 0.01, lerp(z_wall, C.z, 0.36)),
                            (sx * lerp(wall_x, abs(C.x), 0.72), lerp(yE, C.y, 0.42), lerp(z_wall, C.z, 0.76)),
                            C + Vector((0, -0.075, 0))], per=4)
            sc = [lerp(1.05, 0.55, i / (len(path) - 1)) for i in range(len(path))]
            sweep(me, path, prof_roundrect(0.058, 0.072, 0.024, 2), "M_RedLacquer", up_hint=(0, 1, 0), caps=True,
                  u_scale=0.7, v_scale=1.0, smooth=True, scale_list=sc)
            lathe(me, [(0.0, -0.04), (0.055, -0.02), (0.072, 0.02), (0.060, 0.065), (0.03, 0.10), (0.0, 0.12)], origin=C + Vector((0, -0.11, 0)),
                  axis=(0, 1, 0), seg=10, mat="M_BrassAged", smooth=True, cap_top=False, cap_bottom=False)
    # 4) simplified dougong bracket sets (斗拱) along the wall head
    if dougong_positions is None:
        dougong_positions = []
    for (x, y, z, ox, oz) in dougong_positions:
        o = Vector((ox, 0, oz)).normalized()
        perp = Vector((-o.z, 0, o.x))
        top = y
        # base block (斗)
        yaw = math.atan2(o.x, o.z)
        def pbox(off_o, off_perp, dy, so, sp, sh, mat):
            c = Vector((x, top + dy, z)) + o * off_o + perp * off_perp
            flat_box(me, c, (sp, sh, so), mat, rot=(0, yaw, 0), uv_scale=1.0)
        pbox(0.045, 0.0, -0.075, 0.11, 0.17, 0.085, "M_RedLacquer")
        pbox(0.115, 0.0, -0.030, 0.30, 0.075, 0.075, "M_RedLacquer")
        pbox(0.115, 0.0, -0.108, 0.085, 0.115, 0.070, "M_BrassAged")
        pbox(0.265, 0.0, -0.030, 0.085, 0.13, 0.085, "M_RedLacquer")
        pbox(0.265, 0.0, 0.012, 0.26, 0.068, 0.070, "M_RedLacquer")
        pbox(0.265, 0.0, 0.060, 0.070, 0.29, 0.052, "M_BrassAged")
    return mt, mr, me


def obox(mb, c, ax, ay, az, sx, sy, sz, mat, uv_scale=1.0):
    """Oriented box: centre c, orthonormal right-handed axes (ax, ay, az), full sizes sx, sy, sz."""
    c = Vector(c)
    ax, ay, az = Vector(ax), Vector(ay), Vector(az)
    hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5

    def P(a, b, d):
        return c + ax * (a * hx) + ay * (b * hy) + az * (d * hz)

    faces = [
        ([P(1, -1, -1), P(1, 1, -1), P(1, 1, 1), P(1, -1, 1)], ax),
        ([P(-1, 1, -1), P(-1, -1, -1), P(-1, -1, 1), P(-1, 1, 1)], -ax),
        ([P(1, 1, -1), P(-1, 1, -1), P(-1, 1, 1), P(1, 1, 1)], ay),
        ([P(-1, -1, -1), P(1, -1, -1), P(1, -1, 1), P(-1, -1, 1)], -ay),
        ([P(-1, -1, 1), P(1, -1, 1), P(1, 1, 1), P(-1, 1, 1)], az),
        ([P(1, -1, -1), P(-1, -1, -1), P(-1, 1, -1), P(1, 1, -1)], -az),
    ]
    for pts, n in faces:
        # pick projection plane from dominant world axis of the normal
        dom = max(range(3), key=lambda i: abs(n[i]))
        uvl = []
        for p in pts:
            if dom == 0:
                uvl.append((p.z * uv_scale, p.y * uv_scale))
            elif dom == 1:
                uvl.append((p.x * uv_scale, p.z * uv_scale))
            else:
                uvl.append((p.x * uv_scale, p.y * uv_scale))
        mb.poly(pts, mat, uvl, False)


def finish_part(mb, pivot=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0), role="kit", parent="FengqiaoHao"):
    """Register a world-built MB as a part whose node origin sits at `pivot` (verts become local)."""
    px, py, pz = pivot
    mb.verts = [(x - px, y - py, z - pz) for (x, y, z) in mb.verts]
    register(mb.name, mb, pivot, rot, role=role, parent=parent)
    return mb


def _face_axes(facing):
    return {
        "+x": (Vector((0, 0, -1)), Vector((0, 1, 0)), Vector((1, 0, 0))),
        "-x": (Vector((0, 0, 1)), Vector((0, 1, 0)), Vector((-1, 0, 0))),
        "+z": (Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))),
        "-z": (Vector((-1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, -1))),
    }[facing]


def add_decal(mb, c, facing, w, h, mat, uv_rect=(0.0, 0.0, 1.0, 1.0), off=0.0, nx=2, ny=2, curve_fn=None):
    """Textured upright decal plane (or curved patch if curve_fn(world p) provided)."""
    right, up, nrm = _face_axes(facing)
    c = Vector(c)
    u0, v0, u1, v1 = uv_rect
    ids = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            fx, fy = i / nx, j / ny
            p = c + right * ((fx - 0.5) * w) + up * ((fy - 0.5) * h) + nrm * off
            if curve_fn is not None:
                p = curve_fn(p, fx, fy, nrm)
            ids.append((mb.vert(p), (lerp(u0, u1, fx), lerp(v0, v1, fy))))
    for j in range(ny):
        for i in range(nx):
            a = ids[j * (nx + 1) + i]
            b = ids[j * (nx + 1) + i + 1]
            cc = ids[(j + 1) * (nx + 1) + i + 1]
            d = ids[(j + 1) * (nx + 1) + i]
            mb.face([a[0], b[0], cc[0], d[0]], mat, [a[1], b[1], cc[1], d[1]], False)


def add_lattice_window(mb, c, facing, w, h, seed=0, apron=True, style=0):
    """Applied Chinese lattice window: timber casing, glowing paper backing, real geometric lattice bars."""
    right, up, nrm = _face_axes(facing)
    c = Vector(c)

    def P(r, u, n):
        return c + right * r + up * u + nrm * n

    # glowing paper backing (recessed)
    add_decal(mb, c + nrm * 0.012, facing, w - 0.012, h - 0.012, "M_WindowGlow",
              uv_rect=(0.02, 0.02, 0.98, 0.98) if seed % 2 == 0 else (0.98, 0.02, 0.02, 0.98), nx=1, ny=1)
    # dark recess reveal around backing
    for sgn in (-1, 1):
        obox(mb, P(sgn * (w / 2 - 0.008), 0, 0.03), right, up, nrm, 0.03, h, 0.075, "M_DarkWood")
        obox(mb, P(0, sgn * (h / 2 - 0.008), 0.03), right, up, nrm, w, 0.03, 0.075, "M_DarkWood")
    # outer casing: dark wood with a red-lacquer inner bead
    cw = 0.085
    for sgn in (-1, 1):
        obox(mb, P(sgn * (w / 2 + cw * 0.42), 0, 0.038), right, up, nrm, cw, h + 2 * cw + 0.03, 0.105, "M_DarkWood")
        obox(mb, P(0, sgn * (h / 2 + cw * 0.42), 0, ), right, up, nrm, w + 2 * cw + 0.03, cw, 0.115, "M_DarkWood")
    for sgn in (-1, 1):
        obox(mb, P(sgn * (w / 2 + 0.028), 0, 0.082), right, up, nrm, 0.028, h + 0.08, 0.030, "M_RedLacquer")
        obox(mb, P(0, sgn * (h / 2 + 0.028), 0.088), right, up, nrm, w + 0.08, 0.028, 0.030, "M_RedLacquer")
    # geometric lattice (步步锦-inspired grid): 3 verticals x 3 horizontals + central raised square
    bw = 0.030
    lat_n = 0.040
    xs = [-w * 0.285, 0.0, w * 0.285]
    ys = [-h * 0.285, 0.0, h * 0.285]
    for x in xs:
        obox(mb, P(x, 0, lat_n), right, up, nrm, bw * 1.15, h, 0.034, "M_DarkWood")
    for y in ys:
        obox(mb, P(0, y, lat_n), right, up, nrm, w, bw, 0.036, "M_DarkWood")
    # accent fret: small square in the centre cell + short corner ticks
    sq = 0.085
    for sgn in (-1, 1):
        obox(mb, P(sgn * sq, 0, lat_n + 0.012), right, up, nrm, 0.022, 2 * sq + 0.022, 0.024, "M_RedLacquer")
        obox(mb, P(0, sgn * sq, lat_n + 0.012), right, up, nrm, 2 * sq + 0.022, 0.022, 0.024, "M_RedLacquer")
    # brass studs at outer intersections
    for x in (xs[0], xs[2]):
        for y in (ys[0], ys[2]):
            lathe(mb, [(0.022, 0.0), (0.020, 0.012), (0.012, 0.020), (0.0, 0.023)], origin=P(x, y, lat_n + 0.014),
                  axis=nrm, seg=8, mat="M_BrassAged", smooth=True, cap_bottom=False, cap_top=False)
    # sill board (窗台板) + apron panel
    obox(mb, P(0, -h / 2 - cw - 0.045, 0.055), right, up, nrm, w + 2 * cw + 0.24, 0.062, 0.19, "M_Teak")
    obox(mb, P(0, -h / 2 - cw - 0.086, 0.115), right, up, nrm, w + 2 * cw + 0.16, 0.022, 0.055, "M_BrassAged")
    if apron:
        # carved apron below the sill (绦环板) with red lacquer lozenge and brass boss
        ay = -h / 2 - cw - 0.20
        obox(mb, P(0, ay, 0.020), right, up, nrm, w * 0.78, 0.16, 0.045, "M_Teak")
        obox(mb, P(0, ay, 0.046), right, up, nrm, w * 0.62, 0.105, 0.018, "M_RedLacquer")
        lathe(mb, [(0.040, 0.0), (0.038, 0.012), (0.026, 0.022), (0.012, 0.028), (0.0, 0.030)], origin=P(0, ay, 0.054),
              axis=nrm, seg=10, mat="M_Brass", smooth=True, cap_bottom=False, cap_top=False)


# =============================================================================
#  DECKHOUSE (船尾舱房)
# =============================================================================
DS_Z0, DS_Z1 = -8.68, -2.55
DS_HW = 1.84
DS_ZC = (DS_Z0 + DS_Z1) / 2.0
DS_WALL_Y0, DS_WALL_Y1 = 1.46, 3.00
DS_PLINTH_Y0, DS_PLINTH_Y1 = 1.02, 1.50

ROOF_A = HipRoof(cz=-6.70, hw=2.34, hl=2.44, rl=1.06, y_eave=2.98, y_ridge=3.68, lift=0.42, ext=0.24)
ROOF_B = HipRoof(cz=-3.28, hw=1.98, hl=1.64, rl=0.58, y_eave=4.56, y_ridge=5.06, lift=0.34, ext=0.22)


def build_deckhouse():
    # ---------------- shell: plinth, plaster walls, roof plate
    ms = MB("KIT_Deckhouse_Shell")
    zlen = DS_Z1 - DS_Z0
    # teak wainscot plinth
    bevel_box(ms, (0, 1.265, DS_ZC), (3.80, 0.44, zlen + 0.05), "M_Teak", bevel=0.03, seg=2, uv_scale=0.55)
    bevel_box(ms, (0, 1.045, DS_ZC), (3.88, 0.07, zlen + 0.13), "M_DarkWood", bevel=0.02, seg=1, uv_scale=0.6)
    bevel_box(ms, (0, 1.492, DS_ZC), (3.89, 0.065, zlen + 0.14), "M_DarkWood", bevel=0.022, seg=1, uv_scale=0.6)
    # raised and fielded panel strips on the wainscot (sides, rear, front)
    for sx in (1, -1):
        for k in range(10):
            z = lerp(DS_Z0 + 0.30, DS_Z1 - 0.30, k / 9)
            bevel_box(ms, (sx * 1.905, 1.27, z), (0.045, 0.30, 0.50), "M_Teak", bevel=0.018, seg=1, uv_scale=0.6)
        for k in range(2):
            x = lerp(0.72, 1.30, k)
            bevel_box(ms, (sx * x, 1.27, DS_Z0 - 0.028), (0.48, 0.30, 0.045), "M_Teak", bevel=0.018, seg=1, uv_scale=0.6)
            bevel_box(ms, (sx * x, 1.27, DS_Z1 + 0.028), (0.48, 0.30, 0.045), "M_Teak", bevel=0.018, seg=1, uv_scale=0.6)
    # plaster wall body (slightly inset from plinth)
    bevel_box(ms, (0, 2.25, DS_ZC), (3.66, 1.50, zlen - 0.02), "M_Plaster", bevel=0.035, seg=2, uv_scale=0.62)
    # teak roof plate on top (visible flat roof ahead of Roof A, below wheelhouse)
    bevel_box(ms, (0, 2.975, -3.42), (3.72, 0.065, 1.78), "M_Teak", bevel=0.02, seg=1, uv_scale=0.55)
    bevel_box(ms, (0, 2.955, DS_ZC), (3.75, 0.06, zlen + 0.02), "M_DarkWood", bevel=0.018, seg=1, uv_scale=0.6)
    finish_part(ms, role="architecture")

    # ---------------- timber frame, beams, fretwork
    mf = MB("KIT_Deckhouse_Frame")
    # corner & bay posts on the sides
    for sx in (1, -1):
        for z in (DS_Z0 - 0.015, -7.16, -5.66, -4.16, DS_Z1 + 0.015):
            bevel_box(mf, (sx * 1.855, 2.22, z), (0.13, 1.52, 0.135), "M_DarkWood", bevel=0.022, seg=1, uv_scale=0.6)
        # top plate (额枋) + red-lacquer inlay strip
        bevel_box(mf, (sx * 1.875, 2.925, DS_ZC), (0.085, 0.155, zlen + 0.20), "M_DarkWood", bevel=0.022, seg=1, uv_scale=0.6)
        bevel_box(mf, (sx * 1.915, 2.842, DS_ZC), (0.045, 0.036, zlen + 0.08), "M_RedLacquer", bevel=0.012, seg=1, uv_scale=0.7)
        # window sill & head rails
        bevel_box(mf, (sx * 1.86, 1.585, DS_ZC), (0.085, 0.085, zlen - 0.06), "M_DarkWood", bevel=0.02, seg=1, uv_scale=0.6)
        bevel_box(mf, (sx * 1.86, 2.665, DS_ZC), (0.075, 0.075, zlen - 0.06), "M_DarkWood", bevel=0.018, seg=1, uv_scale=0.6)
    # rear wall posts & rails
    for x in (-1.855, 0.50, 1.855):
        bevel_box(mf, (x, 2.22, DS_Z0 - 0.015), (0.13, 1.52, 0.13), "M_DarkWood", bevel=0.022, seg=1, uv_scale=0.6)
    for (x0, x1) in ((-1.78, -0.54), (0.54, 1.78)):
        xc, ln = (x0 + x1) / 2, (x1 - x0)
        bevel_box(mf, (xc, 1.585, DS_Z0 - 0.02), (ln, 0.085, 0.09), "M_DarkWood", bevel=0.02, seg=1, uv_scale=0.6)
        bevel_box(mf, (xc, 2.665, DS_Z0 - 0.02), (ln, 0.075, 0.085), "M_DarkWood", bevel=0.018, seg=1, uv_scale=0.6)
    bevel_box(mf, (0, 2.93, DS_Z0 - 0.02), (3.90, 0.155, 0.085), "M_DarkWood", bevel=0.022, seg=1, uv_scale=0.6)
    bevel_box(mf, (0, 2.845, DS_Z0 - 0.058), (3.72, 0.036, 0.04), "M_RedLacquer", bevel=0.012, seg=1, uv_scale=0.7)
    # front wall posts & rails
    for x in (-1.855, 0.0, 1.855):
        bevel_box(mf, (x, 2.22, DS_Z1 + 0.015), (0.13, 1.52, 0.13), "M_DarkWood", bevel=0.022, seg=1, uv_scale=0.6)
    for (x0, x1) in ((-1.78, -0.07), (0.07, 1.78)):
        xc, ln = (x0 + x1) / 2, (x1 - x0)
        bevel_box(mf, (xc, 1.585, DS_Z1 + 0.02), (ln, 0.085, 0.09), "M_DarkWood", bevel=0.02, seg=1, uv_scale=0.6)
        bevel_box(mf, (xc, 2.665, DS_Z1 + 0.02), (ln, 0.075, 0.085), "M_DarkWood", bevel=0.018, seg=1, uv_scale=0.6)
    bevel_box(mf, (0, 2.93, DS_Z1 + 0.02), (3.90, 0.155, 0.085), "M_DarkWood", bevel=0.022, seg=1, uv_scale=0.6)
    bevel_box(mf, (0, 2.845, DS_Z1 + 0.058), (3.72, 0.036, 0.04), "M_RedLacquer", bevel=0.012, seg=1, uv_scale=0.7)

    # 挂落 fretwork valance hanging under the top plate (rear, sides & front)
    def fret_row(mb, origin, along, out, count, mod=0.335, y0=2.845, y1=2.995, bar=0.026):
        al = Vector(along).normalized()
        o = Vector(out).normalized()
        org = Vector(origin)
        UP = Vector((0, 1, 0))
        for i in range(count):
            cx = org + al * ((i + 0.5) * mod) + o * 0.070
            w = mod - 0.050
            # outer frame
            obox(mb, cx + Vector((0, (y1 - y0) / 2 - bar / 2, 0)), al, UP, o, w, bar, 0.040, "M_RedLacquer")
            obox(mb, cx + Vector((0, -(y1 - y0) / 2 + bar / 2, 0)), al, UP, o, w, bar, 0.040, "M_RedLacquer")
            # inner stepped square (回纹)
            s = 0.046
            for sgn in (-1, 1):
                obox(mb, cx + Vector((0, sgn * s, 0)), al, UP, o, w * 0.54, bar * 0.8, 0.032, "M_RedLacquer")
                obox(mb, cx + al * (sgn * w * 0.27), al, UP, o, bar * 0.8, 2 * s, 0.032, "M_RedLacquer")
            obox(mb, cx, al, UP, o, 0.030, 0.030, 0.048, "M_BrassAged")

    fret_row(mf, (-1.69, 0, DS_Z0 - 0.075), (1, 0, 0), (0, 0, -1), 10)
    fret_row(mf, (-1.69, 0, DS_Z1 + 0.075), (1, 0, 0), (0, 0, 1), 10)
    fret_row(mf, (1.92, 0, DS_Z0 + 0.115), (0, 0, 1), (1, 0, 0), 17)
    fret_row(mf, (-1.92, 0, DS_Z0 + 0.115), (0, 0, 1), (-1, 0, 0), 17)
    finish_part(mf, role="architecture")

    # ---------------- glowing lattice windows
    mw = MB("KIT_WindowSet_Deckhouse")
    # rear (facing aft -Z)
    for k, x in enumerate((-1.13, 1.13)):
        add_lattice_window(mw, (x, 2.12, DS_Z0 + 0.005), "-z", 0.86, 0.98, seed=k, apron=True)
    # sides
    for sx in (1, -1):
        for k, (z, w) in enumerate(((-7.91, 1.02), (-6.41, 1.02), (-4.91, 1.02), (-3.36, 1.04))):
            add_lattice_window(mw, (sx * (DS_HW + 0.005), 2.12, z), "+x" if sx > 0 else "-x", w, 1.00, seed=k + sx, apron=True)
    # front (facing bow +Z)
    for k, x in enumerate((-1.05, 1.05)):
        add_lattice_window(mw, (x, 2.12, DS_Z1 - 0.005), "+z", 0.88, 0.98, seed=k + 2, apron=True)
    finish_part(mw, role="windows")

    # ---------------- rear door (separate reusable part, pivot at threshold centre)
    md = MB("KIT_Door_Rear")
    dz = DS_Z0 - 0.005  # outer wall plane
    # architrave (red lacquer) & brass studs
    for sx in (-1, 1):
        bevel_box(md, (sx * 0.465, 1.86, dz - 0.035), (0.10, 1.50, 0.085), "M_RedLacquer", bevel=0.022, seg=2, uv_scale=0.8)
        for k in range(5):
            lathe(md, [(0.026, 0.0), (0.024, 0.014), (0.014, 0.024), (0.0, 0.027)], origin=(sx * 0.465, 1.26 + k * 0.28, dz - 0.080),
                  axis=(0, 0, -1), seg=8, mat="M_Brass", smooth=True, cap_bottom=False, cap_top=False)
    bevel_box(md, (0, 2.615, dz - 0.04), (1.13, 0.115, 0.10), "M_RedLacquer", bevel=0.024, seg=2, uv_scale=0.8)
    for sx in (-0.26, 0.26):
        lathe(md, [(0.052, 0.0), (0.054, 0.035), (0.046, 0.060), (0.030, 0.068), (0.0, 0.070)], origin=(sx, 2.615, dz - 0.095),
              axis=(0, 0, -1), seg=14, mat="M_Brass", smooth=True, cap_bottom=False, cap_top=False)
    # threshold step
    bevel_box(md, (0, 1.075, dz - 0.11), (1.12, 0.10, 0.34), "M_Teak", bevel=0.025, seg=2, uv_scale=0.6)
    bevel_box(md, (0, 1.020, dz - 0.19), (0.92, 0.06, 0.18), "M_DarkWood", bevel=0.02, seg=1, uv_scale=0.6)
    # two door leaves
    for sx in (-1, 1):
        xc = sx * 0.208
        bevel_box(md, (xc, 1.86, dz - 0.050), (0.405, 1.46, 0.062), "M_RedLacquer", bevel=0.016, seg=2, uv_scale=0.85)
        # raised stiles/rails (dark wood) for a panelled look
        for xx in (xc - 0.155, xc + 0.155):
            obox(md, (xx, 1.86, dz - 0.086), (1, 0, 0), (0, 1, 0), (0, 0, -1), 0.045, 1.38, 0.028, "M_DarkWood")
        for yy in (1.16, 2.13, 2.54):
            obox(md, (xc, yy, dz - 0.086), (1, 0, 0), (0, 1, 0), (0, 0, -1), 0.36, 0.050, 0.028, "M_DarkWood")
        # top lattice light
        lc = Vector((xc, 2.34, dz - 0.082))
        for gx in (-0.11, 0.0, 0.11):
            obox(md, lc + Vector((gx, 0, 0)), (1, 0, 0), (0, 1, 0), (0, 0, -1), 0.022, 0.36, 0.030, "M_DarkWood")
        for gy in (-0.12, 0.0, 0.12):
            obox(md, lc + Vector((0, gy, 0)), (1, 0, 0), (0, 1, 0), (0, 0, -1), 0.24, 0.022, 0.032, "M_DarkWood")
        add_decal(md, (xc, 2.34, dz - 0.066), "-z", 0.235, 0.37, "M_WindowGlow", uv_rect=(0.12, 0.05, 0.88, 0.95), nx=1, ny=1)
        # middle & lower panels with lacquer inset + brass boss
        for (py, ph) in ((1.72, 0.46),):
            obox(md, (xc, py, dz - 0.088), (1, 0, 0), (0, 1, 0), (0, 0, -1), 0.27, ph - 0.04, 0.022, "M_DarkWood")
            obox(md, (xc, py, dz - 0.102), (1, 0, 0), (0, 1, 0), (0, 0, -1), 0.20, ph - 0.10, 0.018, "M_RedLacquer")
        lathe(md, [(0.040, 0.0), (0.036, 0.014), (0.024, 0.026), (0.012, 0.032), (0.0, 0.034)], origin=(xc, 1.73, dz - 0.110),
              axis=(0, 0, -1), seg=10, mat="M_Brass", smooth=True, cap_bottom=False, cap_top=False)
        # brass ring handle + backplate
        hx = sx * 0.068
        lathe(md, [(0.045, 0.0), (0.050, 0.012), (0.036, 0.024), (0.016, 0.032)], origin=(hx, 1.97, dz - 0.115), axis=(0, 0, -1),
              seg=12, mat="M_BrassAged", smooth=True, cap_bottom=False, cap_top=False)
        ring_c = Vector((hx, 1.925, dz - 0.152))
        rp = [ring_c + Vector((0.048 * math.cos(TAU * i / 18), 0.052 * math.sin(TAU * i / 18), 0.0)) for i in range(18)]
        tube(md, rp, 0.011, "M_Brass", seg=7, caps=False, closed=True, up_hint=(0, 0, 1), u_scale=4.0, v_tiles=1.0)
        # brass kick strip
        obox(md, (xc, 1.175, dz - 0.095), (1, 0, 0), (0, 1, 0), (0, 0, -1), 0.33, 0.075, 0.018, "M_BrassAged")
    finish_part(md, pivot=(0.0, 1.02, DS_Z0 - 0.05), role="door")

    # ---------------- hanging plaque 「枫桥号」 (separate reusable part)
    mp = MB("KIT_Plaque")
    bevel_box(mp, (0, 0, 0.0), (1.46, 0.60, 0.065), "M_RedLacquer", bevel=0.018, seg=2, uv_scale=0.8)
    add_decal(mp, (0, 0, -0.035), "-z", 1.30, 0.4875, "M_Plaque", nx=1, ny=1)
    # frame bars (dark wood with gold pinstripe) - viewer is at -Z, so -Z is outward front
    for sgn in (-1, 1):
        obox(mp, (0, sgn * 0.29, -0.028), (1, 0, 0), (0, 1, 0), (0, 0, 1), 1.54, 0.055, 0.095, "M_DarkWood")
        obox(mp, (sgn * 0.725, 0, -0.028), (1, 0, 0), (0, 1, 0), (0, 0, 1), 0.060, 0.63, 0.095, "M_DarkWood")
        obox(mp, (0, sgn * 0.256, -0.076), (1, 0, 0), (0, 1, 0), (0, 0, 1), 1.34, 0.018, 0.016, "M_Brass")
        for sgnx in (-1, 1):
            lathe(mp, [(0.035, 0.0), (0.033, 0.012), (0.022, 0.024), (0.010, 0.030), (0.0, 0.032)], origin=(sgnx * 0.70, sgn * 0.283, -0.074),
                  axis=(0, 0, -1), seg=10, mat="M_Brass", smooth=True, cap_bottom=False, cap_top=False)
    # suspension rods up to the eave beam
    for sx in (-0.56, 0.56):
        tube(mp, [(sx, 0.31, -0.02), (sx, 0.42, -0.035), (sx, 0.52, -0.045)], 0.013, "M_BrassAged", seg=6, caps=True, up_hint=(1, 0, 0))
    # NOTE: mp was modelled in local space around its own pivot -> shrink to 0.92 and register directly.
    # Hung in front of the door head / frieze, tilted outwards so it reads from the follow & hub cameras.
    mp.verts = [(x * 0.92, y * 0.92, z * 0.92) for (x, y, z) in mp.verts]
    register(mp.name, mp, (0.0, 2.60, -8.83), (-0.24, 0.0, 0.0), role="signage")


# =============================================================================
#  WHEELHOUSE (上层驾驶室)
# =============================================================================
WH_X, WH_Z0, WH_Z1 = 1.53, -4.50, -2.06
WH_ZC = (WH_Z0 + WH_Z1) / 2.0
WH_Y0, WH_Y1 = 3.00, 4.52


def build_wheelhouse():
    mb = MB("KIT_Wheelhouse")
    # floor slab (overhangs the foredeck slightly)
    bevel_box(mb, (0, 2.995, WH_ZC), (3.16, 0.10, 2.56), "M_Teak", bevel=0.028, seg=2, uv_scale=0.55)
    bevel_box(mb, (0, 3.06, WH_ZC), (3.10, 0.075, 2.50), "M_DarkWood", bevel=0.02, seg=1, uv_scale=0.6)
    # corner posts
    for sx in (1, -1):
        for z in (WH_Z0 + 0.035, WH_Z1 - 0.035):
            bevel_box(mb, (sx * (WH_X - 0.040), 3.78, z), (0.135, 1.50, 0.135), "M_DarkWood", bevel=0.024, seg=2, uv_scale=0.6)
        # sill + header + lower side panels
        bevel_box(mb, (sx * (WH_X - 0.03), 3.30, WH_ZC), (0.085, 0.46, 2.40), "M_Cream", bevel=0.02, seg=1, uv_scale=0.6)
        bevel_box(mb, (sx * (WH_X - 0.005), 3.095, WH_ZC), (0.13, 0.085, 2.50), "M_Teak", bevel=0.022, seg=1, uv_scale=0.6)
        bevel_box(mb, (sx * (WH_X - 0.005), 3.535, WH_ZC), (0.135, 0.075, 2.50), "M_Teak", bevel=0.022, seg=1, uv_scale=0.6)
        bevel_box(mb, (sx * (WH_X - 0.015), 4.30, WH_ZC), (0.125, 0.085, 2.50), "M_Teak", bevel=0.022, seg=1, uv_scale=0.6)
        bevel_box(mb, (sx * (WH_X - 0.04), 4.41, WH_ZC), (0.10, 0.22, 2.46), "M_Cream", bevel=0.02, seg=1, uv_scale=0.6)
        bevel_box(mb, (sx * (WH_X - 0.005), 4.505, WH_ZC), (0.14, 0.075, 2.56), "M_Teak", bevel=0.024, seg=1, uv_scale=0.6)
        bevel_box(mb, (sx * (WH_X + 0.02), 4.36, WH_ZC), (0.05, 0.045, 2.40), "M_RedLacquer", bevel=0.012, seg=1, uv_scale=0.7)
        # lower side panel trim: red-lacquer lozenge + brass vent ring
        for zc in (-3.92, -2.64):
            bevel_box(mb, (sx * (WH_X + 0.006), 3.30, zc), (0.03, 0.26, 0.78), "M_Teak", bevel=0.015, seg=1, uv_scale=0.6)
            lathe(mb, [(0.095, 0.0), (0.10, 0.012), (0.085, 0.026), (0.06, 0.028), (0.055, 0.02), (0.0, 0.02)], origin=(sx * (WH_X + 0.02), 3.30, zc),
                  axis=(sx, 0, 0), seg=16, mat="M_BrassAged", smooth=True, cap_bottom=False, cap_top=False)
            for k in range(3):
                flat_box(mb, (sx * (WH_X + 0.043), 3.30, zc + (k - 1) * 0.026), (0.012, 0.12, 0.010), "M_DarkWood")
        # side mullion in the window band
        bevel_box(mb, (sx * (WH_X - 0.025), 3.92, WH_ZC), (0.10, 0.80, 0.095), "M_DarkWood", bevel=0.02, seg=1, uv_scale=0.6)
        # glass panes (recessed)
        for zc, gw in ((-3.905, 0.96), (-2.655, 0.94)):
            add_decal(mb, (sx * (WH_X - 0.055), 3.92, zc), "+x" if sx > 0 else "-x", gw, 0.715, "M_Glass", nx=1, ny=1)
        # glass gasket bars (thin dark wood) framing each side pane
        for zc, gw in ((-3.905, 0.96), (-2.655, 0.94)):
            for sg in (-1, 1):
                bevel_box(mb, (sx * (WH_X - 0.035), 3.92 + sg * 0.375, zc), (0.07, 0.035, gw + 0.03), "M_DarkWood", bevel=0.01, seg=1, uv_scale=0.7)
    # ---- front (facing bow +Z)
    bevel_box(mb, (0, 3.30, WH_Z1 - 0.035), (3.02, 0.46, 0.085), "M_Teak", bevel=0.02, seg=1, uv_scale=0.6)
    bevel_box(mb, (0, 3.10, WH_Z1 - 0.02), (3.08, 0.09, 0.12), "M_Teak", bevel=0.022, seg=1, uv_scale=0.6)
    bevel_box(mb, (0, 3.535, WH_Z1 - 0.02), (3.08, 0.075, 0.125), "M_Teak", bevel=0.022, seg=1, uv_scale=0.6)
    bevel_box(mb, (0, 4.30, WH_Z1 - 0.02), (3.08, 0.085, 0.12), "M_Teak", bevel=0.022, seg=1, uv_scale=0.6)
    bevel_box(mb, (0, 4.41, WH_Z1 - 0.035), (3.04, 0.22, 0.085), "M_Cream", bevel=0.02, seg=1, uv_scale=0.6)
    bevel_box(mb, (0, 4.505, WH_Z1 - 0.02), (3.14, 0.075, 0.12), "M_Teak", bevel=0.024, seg=1, uv_scale=0.6)
    bevel_box(mb, (0, 4.36, WH_Z1 + 0.015), (3.0, 0.045, 0.05), "M_RedLacquer", bevel=0.012, seg=1, uv_scale=0.7)
    for sx in (-1, 1):
        bevel_box(mb, (sx * 0.975, 3.30, WH_Z1 + 0.005), (0.78, 0.28, 0.04), "M_RedLacquer", bevel=0.02, seg=2, uv_scale=0.7)
        bevel_box(mb, (sx * 0.975, 3.30, WH_Z1 + 0.028), (0.86, 0.34, 0.025), "M_BrassAged", bevel=0.016, seg=1, uv_scale=0.7)
        bevel_box(mb, (sx * 0.975, 3.30, WH_Z1 + 0.045), (0.74, 0.24, 0.03), "M_RedLacquer", bevel=0.02, seg=2, uv_scale=0.7)
        # front mullions
        bevel_box(mb, (sx * 0.485, 3.92, WH_Z1 - 0.03), (0.095, 0.80, 0.11), "M_DarkWood", bevel=0.02, seg=1, uv_scale=0.6)
        # front panes (wide, recessed)
        add_decal(mb, (sx * 0.975, 3.92, WH_Z1 - 0.062), "+z", 0.80, 0.715, "M_Glass", nx=1, ny=1)
        bevel_box(mb, (sx * 0.975, 4.29, WH_Z1 - 0.04), (0.84, 0.035, 0.075), "M_DarkWood", bevel=0.01, seg=1, uv_scale=0.7)
        bevel_box(mb, (sx * 0.975, 3.555, WH_Z1 - 0.04), (0.84, 0.035, 0.075), "M_DarkWood", bevel=0.01, seg=1, uv_scale=0.7)
    # centre front pane flanked by twin slim mullions
    add_decal(mb, (0, 3.92, WH_Z1 - 0.062), "+z", 0.80, 0.715, "M_Glass", nx=1, ny=1)
    bevel_box(mb, (0, 4.29, WH_Z1 - 0.04), (0.84, 0.035, 0.075), "M_DarkWood", bevel=0.01, seg=1, uv_scale=0.7)
    bevel_box(mb, (0, 3.555, WH_Z1 - 0.04), (0.84, 0.035, 0.075), "M_DarkWood", bevel=0.01, seg=1, uv_scale=0.7)
    # front cornice crest: small carved cloud boss + brass ship's bell under the header
    lathe(mb, [(0.0, 0.0), (0.09, 0.0), (0.095, 0.03), (0.07, 0.06), (0.04, 0.09), (0.03, 0.14), (0.0, 0.17)], origin=(0, 4.54, WH_Z1 + 0.035),
          axis=(0, 1, 0), seg=14, mat="M_Brass", smooth=True, cap_top=False, cap_bottom=False)
    # ---- rear (facing stern -Z), lower cream panel with two panes
    bevel_box(mb, (0, 3.30, WH_Z0 + 0.035), (3.02, 0.46, 0.085), "M_Cream", bevel=0.02, seg=1, uv_scale=0.6)
    bevel_box(mb, (0, 3.10, WH_Z0 + 0.02), (3.08, 0.09, 0.12), "M_Teak", bevel=0.022, seg=1, uv_scale=0.6)
    bevel_box(mb, (0, 3.535, WH_Z0 + 0.02), (3.08, 0.075, 0.125), "M_Teak", bevel=0.022, seg=1, uv_scale=0.6)
    bevel_box(mb, (0, 4.30, WH_Z0 + 0.02), (3.08, 0.085, 0.12), "M_Teak", bevel=0.022, seg=1, uv_scale=0.6)
    bevel_box(mb, (0, 4.41, WH_Z0 + 0.035), (3.04, 0.22, 0.085), "M_Cream", bevel=0.02, seg=1, uv_scale=0.6)
    bevel_box(mb, (0, 4.505, WH_Z0 + 0.02), (3.14, 0.075, 0.12), "M_Teak", bevel=0.024, seg=1, uv_scale=0.6)
    bevel_box(mb, (0, 4.36, WH_Z0 - 0.015), (3.0, 0.045, 0.05), "M_RedLacquer", bevel=0.012, seg=1, uv_scale=0.7)
    bevel_box(mb, (0, 3.92, WH_Z0 + 0.03), (0.095, 0.80, 0.11), "M_DarkWood", bevel=0.02, seg=1, uv_scale=0.6)
    for sx in (-1, 1):
        add_decal(mb, (sx * 0.63, 3.92, WH_Z0 + 0.062), "-z", 0.76, 0.715, "M_Glass", nx=1, ny=1)
        bevel_box(mb, (sx * 0.63, 4.29, WH_Z0 + 0.04), (0.80, 0.035, 0.075), "M_DarkWood", bevel=0.01, seg=1, uv_scale=0.7)
        bevel_box(mb, (sx * 0.63, 3.555, WH_Z0 + 0.04), (0.80, 0.035, 0.075), "M_DarkWood", bevel=0.01, seg=1, uv_scale=0.7)
        bevel_box(mb, (sx * 1.04, 4.22, WH_Z0 - 0.005), (0.56, 0.05, 0.018), "M_Brass", bevel=0.008, seg=1, uv_scale=0.8)
    # curved support corbels under the forward overhang
    for x in (-1.26, -0.44, 0.44, 1.26):
        path = catmull([(x, 2.52, -2.56), (x, 2.66, -2.51), (x, 2.83, -2.37), (x, 2.95, -2.10)], per=5)
        sc = [lerp(1.10, 0.62, i / (len(path) - 1)) for i in range(len(path))]
        sweep(mb, path, prof_roundrect(0.052, 0.060, 0.022, 2), "M_DarkWood", up_hint=(0, 1, 0), caps=True, u_scale=0.7, v_scale=1.0,
              smooth=True, scale_list=sc)
        lathe(mb, [(0.0, -0.02), (0.060, 0.0), (0.072, 0.035), (0.058, 0.075), (0.028, 0.10), (0.0, 0.11)], origin=(x, 2.82, -2.40),
              axis=(0, 0.5, -0.86), seg=10, mat="M_BrassAged", smooth=True, cap_top=False, cap_bottom=False)
    finish_part(mb, role="architecture")


def build_bridge_interior():
    mb = MB("KIT_Bridge_Interior")
    # floor & rear bulkhead (slight self-illumination so the cabin reads warm behind tinted glass)
    bevel_box(mb, (0, 3.115, WH_ZC), (2.92, 0.03, 2.38), "M_Teak", bevel=0.01, seg=1, uv_scale=0.6)
    bevel_box(mb, (0, 3.80, WH_Z0 + 0.10), (2.92, 1.34, 0.04), "M_InteriorWarm", bevel=0.01, seg=1)
    for x in (-0.65, 0.65):
        bevel_box(mb, (x, 3.85, WH_Z0 + 0.13), (0.78, 0.70, 0.035), "M_DarkWood", bevel=0.02, seg=1, uv_scale=0.6)
        bevel_box(mb, (x, 3.85, WH_Z0 + 0.155), (0.64, 0.56, 0.03), "M_RedLacquer", bevel=0.02, seg=1, uv_scale=0.6)
    # ceiling + beams + warm ceiling lamp
    bevel_box(mb, (0, 4.36, WH_ZC), (2.94, 0.035, 2.40), "M_Cream", bevel=0.01, seg=1, uv_scale=0.6)
    for z in (-4.22, -3.52, -2.80, -2.28):
        bevel_box(mb, (0, 4.328, z), (2.92, 0.055, 0.07), "M_DarkWood", bevel=0.015, seg=1, uv_scale=0.6)
    # ceiling lamp
    lathe(mb, [(0.0, 0.0), (0.18, 0.0), (0.20, 0.025), (0.145, 0.05), (0.13, 0.09), (0.15, 0.115), (0.12, 0.14), (0.0, 0.15)], origin=(0, 4.19, -3.30),
          axis=(0, -1, 0), seg=18, mat="M_Brass", smooth=True, cap_top=False, cap_bottom=False)
    lathe(mb, [(0.0, 0.0), (0.10, 0.0), (0.125, 0.03), (0.10, 0.075), (0.05, 0.10), (0.0, 0.11)], origin=(0, 4.20, -3.30), axis=(0, -1, 0), seg=16,
          mat="M_LampGlow", smooth=True, cap_top=False, cap_bottom=False)
    # console cabinet, desktop & raked instrument board
    bevel_box(mb, (0, 3.425, -2.44), (2.24, 0.61, 0.46), "M_DarkWood", bevel=0.035, seg=2, uv_scale=0.6)
    for sx in (-1, 1):
        bevel_box(mb, (sx * 0.80, 3.425, -2.675), (0.46, 0.42, 0.03), "M_RedLacquer", bevel=0.02, seg=2, uv_scale=0.7)
        lathe(mb, [(0.028, 0.0), (0.03, 0.012), (0.022, 0.024), (0.0, 0.028)], origin=(sx * 0.66, 3.425, -2.70), axis=(0, 0, +1), seg=10, mat="M_Brass", smooth=True,
              cap_bottom=False, cap_top=False)
    bevel_box(mb, (0, 3.775, -2.43), (2.36, 0.07, 0.64), "M_RedLacquer", bevel=0.025, seg=2, uv_scale=0.7)
    bevel_box(mb, (0, 3.905, -2.27), (1.66, 0.34, 0.055), "M_DarkWood", bevel=0.025, seg=2, rot=(-0.62, 0, 0), uv_scale=0.6)
    # brass-rimmed gauges on the raked board
    for k, gx in enumerate((-0.56, -0.28, 0.0, 0.28, 0.56)):
        c = Vector((gx, 3.965, -2.295))
        lathe(mb, [(0.0, 0.0), (0.072, 0.0), (0.078, 0.012), (0.070, 0.026), (0.058, 0.028), (0.0, 0.028)], origin=c, axis=(0, 0.86, 0.50), seg=16,
              mat="M_Brass", smooth=True, cap_bottom=False, cap_top=False)
        disc(mb, c + Vector((0, 0.86, 0.50)) * 0.029, (1, 0, 0), (0.0, -0.50, 0.86), 0.060, "M_Cream", seg=16, smooth=False)
        lathe(mb, [(0.012, 0.0), (0.010, 0.03), (0.0, 0.034)], origin=c + Vector((0, 0.86, 0.50)) * 0.030, axis=(0, 0.86, 0.50), seg=6, mat="M_Iron", smooth=True,
              cap_bottom=False, cap_top=False)
    # compass binnacle (port) & engine telegraph (starboard)
    lathe(mb, [(0.0, 0.0), (0.15, 0.0), (0.16, 0.04), (0.11, 0.09), (0.105, 0.15), (0.14, 0.19), (0.14, 0.22), (0.10, 0.25), (0.0, 0.25)], origin=(-0.86, 3.81, -2.44),
          axis=(0, 1, 0), seg=18, mat="M_Brass", smooth=True, cap_top=False, cap_bottom=False)
    lathe(mb, [(0.0, 0.0), (0.115, 0.0), (0.12, 0.03), (0.11, 0.11), (0.07, 0.16), (0.0, 0.185)], origin=(-0.86, 4.055, -2.44), axis=(0, 1, 0), seg=18,
          mat="M_Brass", smooth=True, cap_top=False, cap_bottom=False)
    bevel_box(mb, (0.86, 3.90, -2.44), (0.18, 0.21, 0.20), "M_Iron", bevel=0.03, seg=1)
    bevel_box(mb, (0.86, 4.015, -2.44), (0.26, 0.05, 0.24), "M_Brass", bevel=0.02, seg=1)
    flat_box(mb, (0.86, 4.12, -2.42), (0.035, 0.30, 0.035), "M_Brass", rot=(0.35, 0, 0))
    lathe(mb, [(0.0, 0.0), (0.05, 0.0), (0.055, 0.03), (0.04, 0.06), (0.0, 0.072)], origin=(0.86, 3.76, -2.34), axis=(0, 1, 0), seg=12, mat="M_RedLacquer", smooth=True,
          cap_top=False, cap_bottom=False)
    # a folded chart & brass parallel ruler on the desktop
    flat_box(mb, (0.16, 3.816, -2.36), (0.52, 0.010, 0.34), "M_Cream", rot=(0, 0.16, 0), uv_scale=1.0)
    flat_box(mb, (-0.42, 3.822, -2.34), (0.34, 0.014, 0.035), "M_Brass", rot=(0, -0.35, 0))
    finish_part(mb, role="interior")

    # ---------------- HELM: ship's wheel (animated by JS around its local Z axis; tilted 0.20 rad)
    mh = MB("HELM")
    # rim, inner ring
    for (R, r, mat) in ((0.275, 0.030, "M_DarkWood"), (0.135, 0.022, "M_DarkWood"), (0.205, 0.012, "M_RedLacquer")):
        pts = [Vector((R * math.cos(TAU * i / 40), R * math.sin(TAU * i / 40), 0.0)) for i in range(40)]
        tube(mh, pts, r, mat, seg=8, caps=False, closed=True, up_hint=(0, 0, 1), u_scale=1.0, v_tiles=1.0)
    # hub + spokes + turned handles
    lathe(mh, [(0.0, -0.085), (0.070, -0.085), (0.078, -0.05), (0.066, -0.02), (0.075, 0.0), (0.066, 0.02), (0.078, 0.05), (0.070, 0.085), (0.0, 0.085)],
          origin=(0, 0, 0), axis=(0, 0, 1), seg=18, mat="M_Brass", smooth=True, cap_top=False, cap_bottom=False)
    for k in range(8):
        a = TAU * k / 8 + TAU / 16
        dx, dy = math.cos(a), math.sin(a)
        tube(mh, [(dx * 0.06, dy * 0.06, 0), (dx * 0.28, dy * 0.28, 0)], 0.019, "M_DarkWood", seg=7, caps=False, up_hint=(0, 0, 1), u_scale=0.6, v_tiles=1.0)
        # brass ferrule + turned handle sticking out of the rim
        lathe(mh, [(0.0, 0.0), (0.030, 0.0), (0.032, 0.03), (0.022, 0.055), (0.030, 0.075), (0.026, 0.13), (0.036, 0.155), (0.030, 0.185), (0.0, 0.205)],
              origin=(dx * 0.275, dy * 0.275, 0.0), axis=(dx, dy, 0.0), seg=10, mat="M_Brass", smooth=True, cap_top=False, cap_bottom=False)
    # steering axle towards the console (local -Z)
    tube(mh, [(0, 0, -0.02), (0, 0, -0.34)], 0.034, "M_BrassAged", seg=10, caps=True, up_hint=(1, 0, 0))
    # mh was modelled in local space around the wheel hub -> register directly
    register(mh.name, mh, (0.0, 4.02, -2.95), (0.20, 0.0, 0.0), role="animated:HELM")


# =============================================================================
#  RAILINGS, BOW, FUNNEL, MAST / RADAR, FLAGPOLE / FLAG
# =============================================================================
POST_PROFILE = [(0.060, 0.0), (0.064, 0.022), (0.050, 0.040), (0.044, 0.062), (0.040, 0.20), (0.035, 0.30),
                (0.047, 0.332), (0.047, 0.366), (0.034, 0.398), (0.030, 0.50), (0.042, 0.532), (0.042, 0.572),
                (0.032, 0.612), (0.034, 0.642), (0.024, 0.662), (0.0, 0.665)]


def turned_post(mb, base, mat="M_Teak", radial=1.0, seg=10, face=1.0):
    prof = [(r * radial, h) for (r, h) in POST_PROFILE]
    lathe(mb, prof, origin=base, axis=(0, 1, 0), seg=seg, mat=mat, smooth=True, cap_top=True, cap_bottom=False)
    lathe(mb, [(0.048 * radial, 0.326), (0.052 * radial, 0.342), (0.052 * radial, 0.360), (0.048 * radial, 0.374)],
          origin=base, axis=(0, 1, 0), seg=seg, mat="M_BrassAged", smooth=True, cap_top=False, cap_bottom=False)


def build_rail_side(side, name):
    mb = new_part(name, role="kit:railing")
    z0, z1 = -10.78, 10.32

    def gx(z):
        return side * gunwale_x(z)

    zs = [lerp(z0, z1, i / 68) for i in range(69)]
    ytop = 0.075 + 0.655
    top = [(gx(z), sheer_at(z) + ytop, z) for z in zs]
    top += [(side * 0.56, sheer_at(10.40) + 0.715, 10.42), (side * 0.30, 2.795, 10.50), (0.0, 2.83, 10.545)]
    sweep(mb, top, prof_roundrect(0.050, 0.038, 0.028, 2), "M_Teak", up_hint=(0, 1, 0), caps=True, u_scale=0.55, v_scale=1.0, smooth=True)
    mid = [(gx(z), sheer_at(z) + 0.075 + 0.335, z) for z in zs]
    mid += [(side * 0.56, sheer_at(10.40) + 0.395, 10.42), (side * 0.30, 2.50, 10.50), (0.0, 2.535, 10.545)]
    sweep(mb, mid, prof_roundrect(0.024, 0.026, 0.015, 1), "M_Teak", up_hint=(0, 1, 0), caps=True, u_scale=0.55, v_scale=1.0, smooth=True)
    np = 24
    for i in range(np):
        z = lerp(-10.65, 10.28, i / (np - 1))
        base = Vector((gx(z), sheer_at(z) + 0.068, z))
        turned_post(mb, base, "M_Teak", radial=1.0)
        lathe(mb, [(0.030, 0.0), (0.043, 0.012), (0.043, 0.036), (0.0, 0.052)], origin=base + Vector((0, 0.648, 0)), axis=(0, 1, 0), seg=10,
              mat="M_BrassAged", smooth=True, cap_bottom=False, cap_top=False)
    # turned newel post at the rail's aft end
    base = Vector((gx(z0), sheer_at(z0) + 0.065, z0))
    turned_post(mb, base, "M_DarkWood", radial=1.22, seg=12)
    lathe(mb, [(0.0, 0.0), (0.052, 0.0), (0.066, 0.03), (0.058, 0.07), (0.032, 0.115), (0.0, 0.15)], origin=base + Vector((0, 0.815, 0)), axis=(0, 1, 0), seg=12,
          mat="M_Brass", smooth=True, cap_top=False, cap_bottom=False)
    return mb


def build_rail_aft():
    mb = new_part("KIT_Rail_Aft", role="kit:railing")
    # transom cap beam
    bevel_box(mb, (0, 1.555, -11.07), (2.62, 0.115, 0.26), "M_Teak", bevel=0.03, seg=2, uv_scale=0.6)
    # top rail across the stern; y ~ 2.21
    xs = [lerp(-1.47, 1.47, i / 24) for i in range(25)]
    top = []
    for x in xs:
        z = -10.93 - 0.055 * (x / 1.47) ** 2
        top.append((x, 2.225 - 0.035 * (x / 1.47) ** 2, z))
    top = [(-1.60, 2.13, -10.74)] + top + [(1.60, 2.13, -10.74)]
    sweep(mb, top, prof_roundrect(0.050, 0.038, 0.028, 2), "M_Teak", up_hint=(0, 1, 0), caps=True, u_scale=0.55, v_scale=1.0, smooth=True)
    mid = [(x, 1.93 - 0.02 * (x / 1.47) ** 2, -10.93 - 0.055 * (x / 1.47) ** 2) for x in xs]
    mid = [(-1.60, 1.87, -10.74)] + mid + [(1.60, 1.87, -10.74)]
    sweep(mb, mid, prof_roundrect(0.024, 0.026, 0.015, 1), "M_Teak", up_hint=(0, 1, 0), caps=True, u_scale=0.55, v_scale=1.0, smooth=True)
    for x in (-1.32, -0.66, 0.0, 0.66, 1.32):
        z = -10.93 - 0.055 * (x / 1.47) ** 2
        base = Vector((x, deck_y(z, x) + 0.012, z))
        turned_post(mb, base, "M_Teak", radial=1.02)
        lathe(mb, [(0.030, 0.0), (0.043, 0.012), (0.043, 0.036), (0.0, 0.052)], origin=Vector((x, 2.175 - 0.03 * (x / 1.47) ** 2, z)), axis=(0, 1, 0),
              seg=10, mat="M_BrassAged", smooth=True, cap_bottom=False, cap_top=False)
    # mortised corner blocks joining aft rail to side rails
    for sx in (-1, 1):
        bevel_box(mb, (sx * 1.548, 2.06, -10.775), (0.15, 0.36, 0.15), "M_DarkWood", bevel=0.025, seg=2, uv_scale=0.6)
        lathe(mb, [(0.0, 0.0), (0.060, 0.0), (0.078, 0.03), (0.066, 0.075), (0.036, 0.12), (0.0, 0.155)], origin=(sx * 1.548, 2.24, -10.775),
              axis=(0, 1, 0), seg=12, mat="M_Brass", smooth=True, cap_top=False, cap_bottom=False)
    return mb


def build_bow_stem():
    mb = new_part("KIT_Bow_Stem", role="hull")
    ctrl = [(0, 0.26, 10.98), (0, 0.62, 11.11), (0, 1.05, 11.22), (0, 1.50, 11.27), (0, 1.95, 11.30), (0, 2.35, 11.34),
            (0, 2.66, 11.44), (0, 2.86, 11.57), (0, 2.94, 11.69), (0, 2.88, 11.78), (0, 2.78, 11.80), (0, 2.71, 11.73)]
    path = catmull(ctrl, per=4)
    n = len(path)
    sc = []
    for i in range(n):
        t = i / (n - 1)
        if t < 0.16:
            sc.append(lerp(0.45, 1.0, t / 0.16))
        elif t < 0.55:
            sc.append(1.04)
        else:
            sc.append(lerp(1.02, 0.36, ((t - 0.55) / 0.45) ** 0.9))
    sweep(mb, path, prof_roundrect(0.082, 0.135, 0.05, 2), "M_DarkWood", up_hint=(0, 0, 1), caps=True, u_scale=0.6, v_scale=1.0, smooth=True, scale_list=sc)
    # gilded cutwater strip along the leading edge of the stem
    lead = []
    for i in range(n):
        t = i / (n - 1)
        p = path[i]
        if t < 0.72:
            off = 0.13 * (sc[i] if t > 0.16 else lerp(0.45, 1.0, t / 0.16)) + 0.022
            lead.append(Vector((0, p.y + 0.02, p.z + off)))
    tube(mb, lead, 0.026, "M_Brass", seg=8, caps=True, up_hint=(1, 0, 0), u_scale=0.8, v_tiles=1.0)
    # cloud-scroll volute at the prow tip (brass discs + spiral)
    c = Vector((0, 2.86, 11.69))
    for sx in (-1, 1):
        lathe(mb, [(0.0, 0.0), (0.115, 0.0), (0.125, 0.02), (0.115, 0.04), (0.085, 0.05), (0.075, 0.075), (0.045, 0.09), (0.0, 0.095)],
              origin=(sx * 0.090, 2.865, 11.69), axis=(sx, 0, 0), seg=18, mat="M_Brass", smooth=True, cap_bottom=False, cap_top=False)
        tube(mb, [(sx * 0.135, 2.865 + 0.085 * math.cos(a), 11.69 + 0.085 * math.sin(a)) for a in [TAU * k / 20 for k in range(20)]], 0.020, "M_BrassAged",
             seg=6, caps=False, closed=True, up_hint=(sx, 0, 0), u_scale=2.0, v_tiles=1.0)
    # keel strip under the forefoot blending the stem into the hull bottom
    kp = [(0, 0.16, 8.6), (0, 0.23, 9.4), (0, 0.34, 10.1), (0, 0.48, 10.6), (0, 0.62, 10.95), (0, 0.72, 11.14)]
    sweep(mb, kp, prof_roundrect(0.055, 0.10, 0.035, 2), "M_HullRed", up_hint=(0, 0, 1), caps=True, u_scale=0.5, v_scale=1.0, smooth=True,
          scale_list=[0.6, 0.8, 0.92, 1.0, 1.0, 0.85])
    return mb


def build_bow_post():
    mb = MB("KIT_Bow_Post")
    by = deck_y(10.52, 0.0) - 0.02
    zc = 10.52
    # base step + pole (red lacquer with brass bands)
    lathe(mb, [(0.0, 0.0), (0.185, 0.0), (0.19, 0.035), (0.15, 0.07), (0.115, 0.10), (0.095, 0.15), (0.082, 0.22)], origin=(0, by, zc), axis=(0, 1, 0), seg=18,
          mat="M_Teak", smooth=True, cap_top=False, cap_bottom=False)
    lathe(mb, [(0.082, 0.12), (0.072, 0.28), (0.064, 0.64), (0.056, 1.05), (0.048, 1.45), (0.042, 1.72), (0.040, 1.82), (0.052, 1.86), (0.058, 1.91),
               (0.045, 1.95), (0.030, 1.98), (0.0, 2.00)], origin=(0, by, zc), axis=(0, 1, 0), seg=14, mat="M_RedLacquer", smooth=True, cap_top=False, cap_bottom=False)
    for h in (0.16, 0.62, 1.02, 1.42, 1.80):
        rr = 0.072 + (0.040 - 0.072) * clamp((h - 0.12) / 1.7)
        lathe(mb, [(rr - 0.004, h - 0.032), (rr + 0.014, h - 0.022), (rr + 0.016, h + 0.022), (rr - 0.004, h + 0.032)], origin=(0, by, zc), axis=(0, 1, 0),
              seg=16, mat="M_Brass", smooth=True, cap_top=False, cap_bottom=False)
    # gilded cloud finial (rúyì scroll) crowning the post
    lathe(mb, [(0.0, 0.0), (0.055, 0.0), (0.085, 0.035), (0.095, 0.085), (0.070, 0.13), (0.040, 0.16), (0.030, 0.22), (0.045, 0.26), (0.030, 0.31), (0.0, 0.36)],
          origin=(0, by + 1.97, zc), axis=(0, 1, 0), seg=14, mat="M_Brass", smooth=True, cap_top=False, cap_bottom=False)
    for sx in (-1, 1):
        tube(mb, [(sx * 0.03, by + 2.22 + 0.075 * math.cos(a), zc + 0.02 + 0.075 * math.sin(a)) for a in [TAU * k / 18 for k in range(18)]], 0.018, "M_BrassAged",
             seg=6, caps=False, closed=True, up_hint=(sx, 0, 0), u_scale=2.0, v_tiles=1.0)
    # forward bracket arm for the bow lantern
    arm = catmull([(0, by + 1.58, zc + 0.03), (0, by + 1.76, zc + 0.16), (0, by + 1.80, zc + 0.34), (0, by + 1.74, zc + 0.48), (0, by + 1.60, zc + 0.53),
                   (0, by + 1.52, zc + 0.48)], per=4)
    sweep(mb, arm, prof_roundrect(0.032, 0.030, 0.02, 2), "M_Teak", up_hint=(1, 0, 0), caps=True, u_scale=0.6, v_scale=1.0, smooth=True,
          scale_list=[lerp(1.15, 0.62, i / (len(arm) - 1)) for i in range(len(arm))])
    lathe(mb, [(0.0, -0.03), (0.036, -0.02), (0.050, 0.01), (0.040, 0.045), (0.022, 0.07), (0.0, 0.085)], origin=(0, by + 1.52, zc + 0.49), axis=(0, -1, 0), seg=10,
          mat="M_Brass", smooth=True, cap_top=False, cap_bottom=False)
    # brass searchlight on yoke, facing forward
    sy = by + 1.38
    sz = zc + 0.17
    lathe(mb, [(0.0, -0.135), (0.105, -0.14), (0.13, -0.10), (0.142, -0.03), (0.146, 0.04), (0.16, 0.085), (0.16, 0.11), (0.14, 0.125), (0.12, 0.10), (0.0, 0.095)],
          origin=(0, sy, sz), axis=(0, 0, 1), seg=20, mat="M_Brass", smooth=True, cap_top=False, cap_bottom=False)
    disc(mb, (0, sy, sz + 0.104), (1, 0, 0), (0, 1, 0), 0.118, "M_LampGlow", seg=20, smooth=True)
    # yoke arms + pivot bolts
    for sx in (-1, 1):
        tube(mb, [(sx * 0.165, sy - 0.02, sz - 0.06), (sx * 0.19, sy + 0.01, sz - 0.06), (sx * 0.19, sy + 0.04, sz)], 0.022, "M_BrassAged", seg=8, caps=True, up_hint=(0, 1, 0))
        lathe(mb, [(0.0, 0.0), (0.036, 0.0), (0.04, 0.02), (0.028, 0.045), (0.0, 0.055)], origin=(sx * 0.185, sy, sz), axis=(sx, 0, 0), seg=10, mat="M_Brass",
              smooth=True, cap_top=False, cap_bottom=False)
    finish_part(mb, pivot=(0.0, by, zc), role="kit:bow")


def build_funnel():
    mb = new_part("KIT_Funnel", pivot=(0.0, 3.36, -5.50), rot=(-0.049, 0.0, 0.0), role="kit:funnel")
    # base collar (teal, with brass bands)
    lathe(mb, [(0.0, 0.02), (0.58, 0.02), (0.60, 0.07), (0.60, 0.26), (0.575, 0.32), (0.53, 0.38), (0.48, 0.46), (0.462, 0.52)], seg=26, mat="M_TealPaint",
          smooth=True, cap_top=False, cap_bottom=False)
    for h, rr in ((0.33, 0.588), (0.46, 0.50)):
        lathe(mb, [(rr - 0.01, h - 0.035), (rr + 0.018, h - 0.024), (rr + 0.020, h + 0.024), (rr - 0.01, h + 0.035)], seg=26, mat="M_Brass", smooth=True,
              cap_top=False, cap_bottom=False)
    # cream body
    lathe(mb, [(0.462, 0.48), (0.452, 0.56), (0.425, 0.78), (0.395, 1.02), (0.376, 1.28), (0.365, 1.58), (0.364, 1.72), (0.382, 1.79), (0.42, 1.82), (0.42, 1.86)],
          seg=28, mat="M_Cream", smooth=True, cap_top=False, cap_bottom=False)
    # fluted ribs on the cream sections
    for a_i in range(20):
        a = TAU * a_i / 20
        ca, sa = math.cos(a), math.sin(a)
        for rs in (((0.56, 0.452), (0.70, 0.435), (0.86, 0.414), (1.00, 0.398)), ((1.64, 0.366), (1.72, 0.365), (1.78, 0.378))):
            pts = [Vector(((r + 0.006) * ca, h, (r + 0.006) * sa)) for (h, r) in rs]
            tube(mb, pts, 0.018, "M_CreamDark", seg=6, caps=True, up_hint=(0, 1, 0), u_scale=0.5, v_tiles=1.0)
    # deep teal waist band
    lathe(mb, [(0.408, 1.00), (0.422, 1.035), (0.408, 1.09), (0.392, 1.28), (0.384, 1.45), (0.392, 1.54), (0.41, 1.59), (0.418, 1.61)], seg=28,
          mat="M_TealPaint", smooth=True, cap_top=False, cap_bottom=False)
    # brass hoops
    for h, rr in ((0.52, 0.468), (0.97, 0.405), (1.64, 0.376), (1.80, 0.43)):
        lathe(mb, [(rr - 0.008, h - 0.034), (rr + 0.017, h - 0.022), (rr + 0.019, h + 0.022), (rr - 0.008, h + 0.034)], seg=28, mat="M_Brass", smooth=True,
              cap_top=False, cap_bottom=False)
    # builder's plate on the port side of the waist band
    obox(mb, (0.408, 1.29, 0.0), (0, 0, -1), (0, 1, 0), (1, 0, 0), 0.26, 0.125, 0.022, "M_Brass")
    for dz in (-0.10, 0.10):
        lathe(mb, [(0.014, 0.0), (0.012, 0.008), (0.0, 0.012)], origin=(0.426, 1.29, dz), axis=(1, 0, 0), seg=8, mat="M_BrassAged", smooth=True, cap_bottom=False, cap_top=False)
    # black crown + inner bore
    lathe(mb, [(0.425, 1.84), (0.455, 1.88), (0.465, 1.96), (0.462, 2.03), (0.452, 2.085), (0.40, 2.105), (0.355, 2.105), (0.342, 2.04), (0.34, 1.95), (0.33, 1.88),
               (0.25, 1.84)], seg=28, mat="M_Soot", smooth=True, cap_top=False, cap_bottom=False)
    disc(mb, (0, 1.875, 0), (1, 0, 0), (0, 0, -1), 0.325, "M_Soot", seg=24, smooth=False)
    # brass steam pipes on the aft side with curved gooseneck ends
    for (px, pr, top_h) in ((-0.26, 0.034, 2.11), (0.24, 0.028, 2.02), (-0.10, 0.022, 1.92)):
        pipe = catmull([(px, 0.62, -0.36), (px, 1.10, -0.375), (px, 1.60, -0.37), (px, top_h - 0.16, -0.35), (px * 0.96, top_h - 0.04, -0.30),
                        (px * 0.86, top_h + 0.03, -0.21), (px * 0.74, top_h + 0.04, -0.13)], per=4)
        tube(mb, pipe, pr, "M_Brass", seg=8, caps=True, up_hint=(1, 0, 0), u_scale=0.8, v_tiles=1.0)
        lathe(mb, [(pr + 0.004, 0.80), (pr + 0.020, 0.815), (pr + 0.022, 0.86), (pr + 0.004, 0.875)], origin=(px, 0, -0.37), axis=(0, 1, 0), seg=12, mat="M_BrassAged",
              smooth=True, cap_top=False, cap_bottom=False)
    # brass steam whistle beside the funnel top
    lathe(mb, [(0.0, 0.0), (0.045, 0.0), (0.06, 0.025), (0.05, 0.06), (0.062, 0.10), (0.058, 0.20), (0.040, 0.235), (0.055, 0.255), (0.0, 0.29)], origin=(0.36, 1.56, -0.02),
          axis=(0.18, 1, 0), seg=14, mat="M_Brass", smooth=True, cap_top=False, cap_bottom=False)
    tube(mb, [(0.34, 1.55, -0.02), (0.36, 1.46, -0.04), (0.37, 1.38, -0.10)], 0.022, "M_BrassAged", seg=7, caps=True, up_hint=(1, 0, 0))
    return mb


def build_mast_and_radar():
    # ---------------- static mast (pivot at roof ridge top)
    mb = new_part("KIT_Mast", pivot=(0.0, 5.04, -3.28), role="kit:mast")
    lathe(mb, [(0.0, 0.0), (0.175, 0.0), (0.18, 0.035), (0.13, 0.06), (0.105, 0.09), (0.08, 0.13)], seg=18, mat="M_BrassAged", smooth=True, cap_top=False, cap_bottom=False)
    lathe(mb, [(0.074, 0.08), (0.068, 0.25), (0.060, 0.52), (0.052, 0.74), (0.050, 0.80), (0.056, 0.84)], seg=14, mat="M_DarkWood", smooth=True, cap_top=True, cap_bottom=False)
    for h, rr in ((0.20, 0.071), (0.50, 0.061), (0.76, 0.053)):
        lathe(mb, [(rr - 0.004, h - 0.026), (rr + 0.013, h - 0.018), (rr + 0.015, h + 0.018), (rr - 0.004, h + 0.026)], seg=16, mat="M_Brass", smooth=True, cap_top=False, cap_bottom=False)
    # yard arm (cross-tree) for lamps & antennas
    tube(mb, [(-0.42, 0.50, 0.0), (0.0, 0.545, 0.0), (0.42, 0.50, 0.0)], 0.026, "M_Teak", seg=8, caps=True, up_hint=(0, 1, 0), u_scale=0.6, v_tiles=1.0)
    for sx in (-1, 1):
        lathe(mb, [(0.0, 0.0), (0.03, 0.0), (0.042, 0.02), (0.036, 0.055), (0.0, 0.07)], origin=(sx * 0.43, 0.495, 0.0), axis=(0, 1, 0), seg=10, mat="M_Brass", smooth=True,
              cap_top=False, cap_bottom=False)
    # stays
    for tgt in ((0.0, 0.02, -0.64), (0.0, 0.02, 0.64), (-1.24, -0.36, 0.0), (1.24, -0.36, 0.0)):
        t = Vector(tgt)
        pts = catmull([(0, 0.70, 0.0), (t.x * 0.35, 0.70 + (t.y - 0.70) * 0.18, t.z * 0.35), t], per=5)
        tube(mb, pts, 0.011, "M_Rope", seg=6, caps=True, up_hint=(0, 1, 0), u_scale=3.0, v_tiles=1.0)
        lathe(mb, [(0.0, 0.0), (0.028, 0.0), (0.032, 0.018), (0.02, 0.04), (0.0, 0.05)], origin=t + Vector((0, -0.005, 0)), axis=(0, 1, 0), seg=8, mat="M_BrassAged",
              smooth=True, cap_top=False, cap_bottom=False)
    # small masthead navigation lamp on a side arm
    tube(mb, [(0.06, 0.72, 0.0), (0.17, 0.76, 0.0), (0.22, 0.72, 0.0)], 0.016, "M_BrassAged", seg=7, caps=True, up_hint=(0, 1, 0))
    lathe(mb, [(0.0, 0.0), (0.04, 0.0), (0.048, 0.02), (0.044, 0.05), (0.0, 0.055)], origin=(0.22, 0.725, 0.0), axis=(0, 1, 0), seg=10, mat="M_Brass", smooth=True,
          cap_top=False, cap_bottom=False)
    lathe(mb, [(0.0, 0.0), (0.036, 0.0), (0.042, 0.02), (0.032, 0.06), (0.0, 0.075)], origin=(0.22, 0.755, 0.0), axis=(0, 1, 0), seg=10, mat="M_LampGlow", smooth=True,
          cap_top=False, cap_bottom=False)
    # ---------------- RADAR rotating assembly (origin = yaw axis at mast head)
    mr = new_part("RADAR", pivot=(0.0, 5.90, -3.28), role="animated:RADAR")
    lathe(mr, [(0.0, -0.02), (0.115, -0.02), (0.12, 0.02), (0.108, 0.055), (0.10, 0.11), (0.11, 0.14), (0.09, 0.155)], seg=18, mat="M_DarkWood", smooth=True,
          cap_top=False, cap_bottom=False)
    lathe(mr, [(0.106, 0.115), (0.135, 0.128), (0.138, 0.158), (0.12, 0.176), (0.095, 0.17)], seg=18, mat="M_Brass", smooth=True, cap_top=False, cap_bottom=False)
    # scanner bar along X (1.22 m) with teal waist stripes and brass end caps
    bevel_box(mr, (0, 0.255, 0), (1.22, 0.155, 0.215), "M_Cream", bevel=0.06, seg=3, uv_scale=1.0)
    for sz in (-1, 1):
        bevel_box(mr, (0, 0.255, sz * 0.098), (0.96, 0.048, 0.03), "M_TealPaint", bevel=0.012, seg=1)
        bevel_box(mr, (0, 0.255, sz * 0.092), (0.34, 0.024, 0.036), "M_Brass", bevel=0.008, seg=1)
    for sx in (-1, 1):
        lathe(mr, [(0.0, 0.0), (0.055, 0.0), (0.066, 0.03), (0.058, 0.07), (0.036, 0.085), (0.0, 0.085)], origin=(sx * 0.61, 0.255, 0.0), axis=(sx, 0, 0), seg=14,
              mat="M_Brass", smooth=True, cap_top=False, cap_bottom=False)
        # whip antennas
        tube(mr, [(sx * 0.36, 0.33, 0.0), (sx * 0.38, 0.62, 0.0), (sx * 0.41, 0.96, 0.0)], 0.008, "M_Steel", seg=6, caps=True, up_hint=(0, 1, 0), u_scale=1.0, v_tiles=1.0)
        lathe(mr, [(0.0, 0.0), (0.014, 0.0), (0.018, 0.025), (0.0, 0.045)], origin=(sx * 0.41, 0.955, 0.0), axis=(0, 1, 0), seg=8, mat="M_Brass", smooth=True,
              cap_top=False, cap_bottom=False)
    # top beacon
    lathe(mr, [(0.0, 0.0), (0.058, 0.0), (0.062, 0.02), (0.048, 0.04), (0.030, 0.055), (0.036, 0.085), (0.030, 0.105)], origin=(0, 0.33, 0), axis=(0, 1, 0), seg=12,
          mat="M_BrassAged", smooth=True, cap_top=False, cap_bottom=False)
    lathe(mr, [(0.0, 0.0), (0.04, 0.0), (0.048, 0.022), (0.040, 0.058), (0.022, 0.078), (0.0, 0.086)], origin=(0, 0.43, 0), axis=(0, 1, 0), seg=12, mat="M_Beacon", smooth=True,
          cap_top=False, cap_bottom=False)
    return mb, mr


def build_flagpole_and_flag():
    by = deck_y(-10.35, 0.0) - 0.01
    zc = -10.35
    mb = new_part("KIT_Flagpole", pivot=(0.0, by, zc), role="kit:flagpole")
    lathe(mb, [(0.0, 0.0), (0.17, 0.0), (0.175, 0.035), (0.14, 0.07), (0.10, 0.10), (0.085, 0.15), (0.075, 0.22)], origin=(0, 0, 0), axis=(0, 1, 0), seg=18, mat="M_Teak",
          smooth=True, cap_top=False, cap_bottom=False)
    lathe(mb, [(0.060, 0.10), (0.054, 0.50), (0.046, 1.40), (0.040, 2.40), (0.035, 3.30), (0.030, 3.90), (0.032, 3.98), (0.040, 4.02)], origin=(0, 0, 0), axis=(0, 1, 0),
          seg=12, mat="M_RedLacquer", smooth=True, cap_top=False, cap_bottom=False)
    for h, rr in ((0.26, 0.070), (0.92, 0.054), (1.54, 0.046), (3.62, 0.032), (3.96, 0.040)):
        lathe(mb, [(rr - 0.004, h - 0.03), (rr + 0.013, h - 0.02), (rr + 0.015, h + 0.02), (rr - 0.004, h + 0.03)], origin=(0, 0, 0), axis=(0, 1, 0), seg=14, mat="M_Brass",
              smooth=True, cap_top=False, cap_bottom=False)
    # finial: gilded ball + spear tip
    lathe(mb, [(0.0, 0.0), (0.042, 0.0), (0.062, 0.022), (0.075, 0.06), (0.062, 0.10), (0.035, 0.125), (0.022, 0.16), (0.030, 0.19), (0.014, 0.24), (0.0, 0.30)],
          origin=(0, 4.00, 0), axis=(0, 1, 0), seg=14, mat="M_Brass", smooth=True, cap_top=False, cap_bottom=False)
    # halyard + cleat
    hal = catmull([(0.075, 3.94, 0.02), (0.085, 3.0, 0.035), (0.078, 2.2, 0.045), (0.088, 1.55, 0.035), (0.072, 1.30, 0.02)], per=5)
    tube(mb, hal, 0.011, "M_Rope", seg=6, caps=True, up_hint=(0, 0, 1), u_scale=3.0, v_tiles=1.0)
    tube(mb, [(-0.08, 1.26, 0.03), (0.08, 1.26, 0.03)], 0.019, "M_Brass", seg=8, caps=True, up_hint=(0, 0, 1))
    for sx in (-1, 1):
        lathe(mb, [(0.0, 0.0), (0.03, 0.0), (0.036, 0.02), (0.024, 0.04), (0.0, 0.048)], origin=(sx * 0.075, 1.26, 0.03), axis=(sx, 0, 0), seg=8, mat="M_BrassAged", smooth=True,
              cap_top=False, cap_bottom=False)

    # ---------------- FLAG (swallow-tail, wavy; origin at the hoist on the pole; extends -X)
    mf = MB("FLAG")
    L, H = 1.28, 0.72
    nu, nv = 26, 10
    pts, uvs = [], []
    for i in range(nu + 1):
        u = i / nu
        row, ruv = [], []
        for j in range(nv + 1):
            v = j / nv
            notch = 1.0 - 0.26 * (1.0 - abs(2.0 * v - 1.0))  # V cut at the fly
            # flies toward port-bow (+X,+Z) so the front face reads from the follow / hub cameras at port-aft
            w = 0.105 * (0.18 + 0.82 * u) * math.sin(u * TAU * 1.45 + 0.7) + 0.030 * u * math.sin(u * TAU * 3.0 + (v - 0.5) * 2.6)
            x = 0.80 * u * L * notch + 0.60 * w
            y = (v - 0.5) * H - 0.10 * u * u + 0.035 * u * math.sin(u * TAU * 1.7 + 0.5)
            z = 0.60 * u * L * notch - 0.80 * w
            row.append(Vector((x, y, z)))
            ruv.append((0.015 + 0.97 * u, 0.012 + 0.976 * v))
        pts.append(row)
        uvs.append(ruv)
    # rows = hoist->fly, cols = bottom->top; normal = up x fly = (0.6, 0, -0.8) pointing aft-port (towards the rear 3/4 camera)
    add_grid(mf, pts, uvs, "M_Flag", flip=False, smooth=True)
    # mf was modelled in local space around the hoist -> register directly
    register(mf.name, mf, (0.0, by + 3.56, zc), (0.0, 0.0, 0.0), role="animated:FLAG")
    return mb


# =============================================================================
#  HULL DECALS & TRANSOM NAME BOARD
# =============================================================================
def build_hull_decals():
    mb = new_part("KIT_Hull_Decals", role="decals")
    for side, facing in ((1, "+x"), (-1, "-x")):
        # ship's name on the bow quarters
        def curve_name(p, fx, fy, nrm, side=side):
            return Vector((side * (hull_x_at_y(p.z, p.y) + 0.016), p.y, p.z))
        add_decal(mb, (0, 0.875, 7.95), facing, 1.76, 0.33, "M_SideName", nx=12, ny=2, curve_fn=curve_name)
        # draft marks near the bow
        def curve_draft(p, fx, fy, nrm, side=side):
            return Vector((side * (hull_x_at_y(p.z, p.y) + 0.016), p.y, p.z))
        add_decal(mb, (0, 0.56, 9.42), facing, 0.24, 0.80, "M_Draft", nx=2, ny=6, curve_fn=curve_draft)
        # ship's eye (船眼) on the bow
        def curve_eye(p, fx, fy, nrm, side=side):
            return Vector((side * (hull_x_at_y(p.z, p.y) + 0.020), p.y, p.z))
        add_decal(mb, (0, 1.16, 9.98), facing, 0.44, 0.44, "M_Eye", nx=6, ny=6, curve_fn=curve_eye)
        # gilded eyebrow arc above the eye
        arc = []
        for i in range(15):
            t = i / 14
            z = 9.74 + 0.48 * t
            y = 1.40 + 0.075 * math.sin(t * PI)
            arc.append((side * (hull_x_at_y(z, y) + 0.028), y, z))
        sweep(mb, arc, prof_roundrect(0.024, 0.022, 0.014, 1), "M_Brass", up_hint=(side, 0, 0), caps=True, u_scale=0.6, v_scale=1.0, smooth=True,
              scale_list=[0.25 + 0.75 * math.sin(PI * (i / 14)) ** 0.6 for i in range(15)])
        lathe(mb, [(0.0, 0.0), (0.035, 0.0), (0.042, 0.02), (0.030, 0.05), (0.0, 0.065)], origin=(side * (hull_x_at_y(9.74, 1.40) + 0.028), 1.40, 9.74),
              axis=(side, 0, 0.3), seg=10, mat="M_Brass", smooth=True, cap_bottom=False, cap_top=False)

    # ---- transom name board (船尾名牌)
    yc = 1.035
    bevel_box(mb, (0, yc, -11.155), (2.26, 0.83, 0.10), "M_Teak", bevel=0.035, seg=2, uv_scale=0.6)
    bevel_box(mb, (0, yc, -11.205), (2.06, 0.66, 0.035), "M_RedLacquer", bevel=0.02, seg=1, uv_scale=0.7)
    add_decal(mb, (0, yc, -11.226), "-z", 1.96, 0.6125, "M_TransomName", nx=1, ny=1)
    # gilded frame beads + corner bosses
    for sgn in (-1, 1):
        obox(mb, (0, yc + sgn * 0.372, -11.222), (1, 0, 0), (0, 1, 0), (0, 0, 1), 2.14, 0.042, 0.036, "M_Brass")
        obox(mb, (sgn * 1.062, yc, -11.222), (1, 0, 0), (0, 1, 0), (0, 0, 1), 0.042, 0.73, 0.036, "M_Brass")
        for sgny in (-1, 1):
            lathe(mb, [(0.0, 0.0), (0.050, 0.0), (0.056, 0.022), (0.040, 0.05), (0.020, 0.062), (0.0, 0.065)], origin=(sgn * 1.085, yc + sgny * 0.405, -11.238),
                  axis=(0, 0, -1), seg=14, mat="M_Brass", smooth=True, cap_top=False, cap_bottom=False)
    # small supporting cloud brackets under the board
    for sx in (-0.82, 0.82):
        tube(mb, [(sx, 0.62, -11.20), (sx * 1.04, 0.53, -11.17), (sx * 1.10, 0.44, -11.11)], 0.042, "M_Teak", seg=8, caps=True, up_hint=(0, 0, 1), u_scale=0.8, v_tiles=1.0)
    return mb


# =============================================================================
#  ROOF ASSEMBLY
# =============================================================================
def build_roofs():
    dg_main = []
    for sx in (1, -1):
        for z in (-8.12, -7.25, -6.38, -5.51, -4.64, -3.86, -3.08):
            dg_main.append((sx * 1.855, 2.925, z, sx, 0.0))
    for zc_, sgn in ((-8.68, -1), (-2.55, 1)):
        for x in (-1.38, -0.46, 0.46, 1.38):
            dg_main.append((x, 2.925, zc_ + 0.075 * sgn, 0.0, sgn))
    build_roof("Main", ROOF_A, tile_pitch=0.232, wall_x=1.84, wall_z0=-8.62, wall_z1=-2.60, finial="gourd", dougong_positions=dg_main)
    dg_bridge = []
    for sx in (1, -1):
        for z in (-4.20, -3.72, -3.28, -2.84, -2.36):
            dg_bridge.append((sx * 1.50, 4.505, z, sx, 0.0))
    for zc_, sgn in ((-4.48, -1), (-2.08, 1)):
        for x in (-1.02, -0.34, 0.34, 1.02):
            dg_bridge.append((x, 4.505, zc_ + 0.085 * sgn, 0.0, sgn))
    build_roof("Bridge", ROOF_B, tile_pitch=0.202, wall_x=1.49, wall_z0=-4.44, wall_z1=-2.12, finial="spire", dougong_positions=dg_bridge)


# =============================================================================
#  KIT: LANTERNS
# =============================================================================
LANTERN_POS = [
    # (x, y, z, scale) pivot = hanging point under eave / arm
    (-1.93, 2.965, -9.03, 0.98), (1.93, 2.965, -9.03, 0.98),
    (-2.05, 2.955, -7.05, 0.86), (2.05, 2.955, -7.05, 0.86),
    (-2.05, 2.955, -4.45, 0.86), (2.05, 2.955, -4.45, 0.86),
    (-1.72, 4.54, -1.77, 0.72), (1.72, 4.54, -1.77, 0.72),
    (0.0, 3.435, 11.01, 0.94),
]


def make_lantern(idx, pivot, s=1.0):
    mb = new_part("KIT_Lantern_%02d" % idx, pivot=pivot, role="kit:lantern")
    # hanging cord
    tube(mb, [(0, 0, 0), (0, -0.10 * s, 0), (0, -0.19 * s, 0)], 0.011 * s, "M_ClothRed", seg=6, caps=True, up_hint=(1, 0, 0), u_scale=2.0)
    # upper brass cap
    cy = -0.185 * s
    lathe(mb, [(0.0, 0.0), (0.040, 0.0), (0.050, 0.018), (0.105, 0.032), (0.122, 0.058), (0.112, 0.080), (0.090, 0.092)], origin=(0, cy, 0), axis=(0, -1, 0), seg=20,
          mat="M_Brass", smooth=True, cap_top=False, cap_bottom=False)
    # glowing paper body (pumpkin profile)
    by = cy - 0.085 * s
    prof = [(0.0, 0.0), (0.070, 0.008), (0.125, 0.040), (0.178, 0.105), (0.214, 0.195), (0.226, 0.285), (0.214, 0.365), (0.176, 0.435), (0.118, 0.492),
            (0.072, 0.522), (0.060, 0.540)]
    prof = [(r * s, h * s) for (r, h) in prof]
    lathe(mb, prof, origin=(0, by, 0), axis=(0, -1, 0), seg=24, mat="M_Lantern", smooth=True, cap_top=False, cap_bottom=False, u_tiles=1.0, v_scale=1.72 / s)
    # subtle vertical bamboo ribs (16) as very shallow raised strips
    for k in range(16):
        a = TAU * k / 16
        pts = []
        for (r, h) in prof[1:-1]:
            pts.append(Vector(((r + 0.0035) * math.cos(a), by - h, (r + 0.0035) * math.sin(a))))
        tube(mb, pts, 0.0055 * s, "M_BrassAged", seg=5, caps=False, up_hint=(0, 1, 0), u_scale=1.0, v_tiles=1.0)
    # lower brass cap + tassel
    ly = by - 0.545 * s
    lathe(mb, [(0.0, 0.0), (0.078, 0.0), (0.098, 0.015), (0.092, 0.040), (0.062, 0.055), (0.040, 0.062), (0.030, 0.085)], origin=(0, ly, 0), axis=(0, -1, 0), seg=20,
          mat="M_Brass", smooth=True, cap_top=False, cap_bottom=False)
    ty = ly - 0.085 * s
    lathe(mb, [(0.0, 0.0), (0.032, 0.0), (0.040, 0.022), (0.034, 0.048), (0.022, 0.062), (0.0, 0.068)], origin=(0, ty, 0), axis=(0, -1, 0), seg=12, mat="M_Brass", smooth=True,
          cap_top=False, cap_bottom=False)
    for k in range(9):
        a = TAU * k / 9
        rr = 0.022 if k else 0.0
        p0 = Vector((rr * math.cos(a), ty - 0.06 * s, rr * math.sin(a)))
        p1 = Vector(((rr + 0.030) * math.cos(a), ty - 0.15 * s, (rr + 0.030) * math.sin(a)))
        p2 = Vector(((rr + 0.038) * math.cos(a), ty - 0.245 * s, (rr + 0.038) * math.sin(a)))
        tube(mb, [p0, p1, p2], 0.012 * s, "M_ClothRed", seg=5, caps=True, up_hint=(0, 1, 0), u_scale=2.0, v_tiles=1.0)
    return mb


def build_lanterns():
    for i, (x, y, z, s) in enumerate(LANTERN_POS):
        make_lantern(i + 1, (x, y, z), s)


# =============================================================================
#  KIT: LIFEBUOYS, BOLLARDS, FENDERS, HATCHES, CRATES, JARS, ROPES, BUCKET
# =============================================================================
def make_lifebuoy(idx, pivot, rot=(0, 0, 0)):
    mb = new_part("KIT_Lifebuoy_%02d" % idx, pivot=pivot, rot=rot, role="kit:lifebuoy")
    R, r = 0.265, 0.068
    for k in range(8):
        a0, a1 = TAU * k / 8 + 0.02, TAU * (k + 1) / 8 - 0.02
        arc = [Vector((R * math.cos(lerp(a0, a1, t / 7)), R * math.sin(lerp(a0, a1, t / 7)), 0.0)) for t in range(8)]
        tube(mb, arc, r, "M_LifeOrange" if k % 2 == 0 else "M_LifeCream", seg=10, caps=True, up_hint=(0, 0, 1), u_scale=2.0, v_tiles=1.0)
    # rope lashings at 4 points + grab line around the outside
    for k in range(4):
        a = TAU * k / 4 + TAU / 8
        cen = Vector((R * math.cos(a), R * math.sin(a), 0.0))
        tan = Vector((-math.sin(a), math.cos(a), 0.0))
        rad = Vector((math.cos(a), math.sin(a), 0.0))
        for off in (-0.022, 0.022):
            ring = [cen + tan * off + rad * ((r + 0.008) * math.cos(b)) + Vector((0, 0, (r + 0.008) * math.sin(b))) for b in [TAU * j / 14 for j in range(14)]]
            tube(mb, ring, 0.011, "M_Rope", seg=6, caps=False, closed=True, up_hint=(0, 1, 0), u_scale=4.0, v_tiles=1.0)
        # big grab-rope loop bulging outward from each lashing
        loop = [cen + rad * 0.02 + tan * 0.02, cen + rad * 0.11 + tan * 0.055, cen + rad * (r + 0.085) + tan * 0.035, cen + rad * (r + 0.085) - tan * 0.035,
                cen + rad * 0.11 - tan * 0.055, cen - rad * 0.02 - tan * 0.02]
        tube(mb, loop, 0.014, "M_Rope", seg=6, caps=True, up_hint=(0, 0, 1), u_scale=4.0, v_tiles=1.0)
    # brass hanging bracket/hook
    lathe(mb, [(0.0, 0.0), (0.032, 0.0), (0.038, 0.022), (0.026, 0.055), (0.0, 0.07)], origin=(0, R + 0.07, 0), axis=(0, -1, 0), seg=10, mat="M_Brass", smooth=True,
          cap_top=False, cap_bottom=False)
    return mb


def make_bollard(idx, pivot, rot=(0, 0, 0), scale=1.0):
    mb = new_part("KIT_Bollard_%02d" % idx, pivot=pivot, rot=rot, role="kit:bollard")
    s = scale
    bevel_box(mb, (0, 0.035 * s, 0), (0.46 * s, 0.07 * s, 0.26 * s), "M_Iron", bevel=0.025 * s, seg=2)
    for sx in (-1, 1):
        lathe(mb, [(0.0, 0.06 * s), (0.092 * s, 0.06 * s), (0.086 * s, 0.095 * s), (0.066 * s, 0.125 * s), (0.060 * s, 0.21 * s), (0.068 * s, 0.245 * s), (0.086 * s, 0.27 * s),
                   (0.092 * s, 0.305 * s), (0.080 * s, 0.345 * s), (0.050 * s, 0.365 * s), (0.0, 0.37 * s)], origin=(sx * 0.115 * s, 0, 0), axis=(0, 1, 0), seg=14, mat="M_Iron",
              smooth=True, cap_top=False, cap_bottom=False)
        for sy in (-1, 1):
            lathe(mb, [(0.0, 0.0), (0.022 * s, 0.0), (0.026 * s, 0.012 * s), (0.012 * s, 0.024 * s), (0.0, 0.026 * s)], origin=(sx * 0.115 * s, 0.035 * s, sy * 0.09 * s),
                  axis=(0, 1, 0), seg=8, mat="M_BrassAged", smooth=True, cap_top=False, cap_bottom=False)
    # top cross-piece with brass caps
    tube(mb, [(-0.235 * s, 0.285 * s, 0), (0.0, 0.305 * s, 0), (0.235 * s, 0.285 * s, 0)], 0.036 * s, "M_Iron", seg=10, caps=True, up_hint=(0, 1, 0), u_scale=1.0, v_tiles=1.0)
    for sx in (-1, 1):
        lathe(mb, [(0.0, 0.0), (0.044 * s, 0.0), (0.050 * s, 0.022 * s), (0.038 * s, 0.050 * s), (0.016 * s, 0.064 * s), (0.0, 0.068 * s)], origin=(sx * 0.238 * s, 0.285 * s, 0), axis=(sx, 0, 0),
              seg=12, mat="M_Brass", smooth=True, cap_top=False, cap_bottom=False)
    # rope turns around the cross-piece
    for k in range(4):
        xk = (-0.045 + k * 0.030) * s
        ring = [Vector((xk, 0.305 * s + 0.052 * s * math.cos(b), 0.052 * s * math.sin(b))) for b in [TAU * j / 14 for j in range(14)]]
        tube(mb, ring, 0.018 * s, "M_Rope", seg=7, caps=False, closed=True, up_hint=(1, 0, 0), u_scale=5.0, v_tiles=1.0)
    # rope tail leading over the gunwale (toward +X in local space; caller rotates)
    tail = catmull([(0.05 * s, 0.30 * s, 0.02), (0.20 * s, 0.28 * s, 0.06), (0.36 * s, 0.33 * s, 0.10), (0.50 * s, 0.48 * s, 0.12), (0.56 * s, 0.62 * s, 0.10)], per=5)
    tube(mb, tail, 0.021 * s, "M_Rope", seg=7, caps=True, up_hint=(0, 1, 0), u_scale=4.0, v_tiles=1.0)
    return mb


def make_fender(idx, pivot, kind="rope", side=1, drop=0.62, lat=0.10):
    mb = new_part("KIT_Fender_%02d" % idx, pivot=pivot, role="kit:fender")
    lat = abs(lat)
    # gooseneck line from the rail to the fender head
    line = catmull([(0, 0, 0), (side * 0.03, -0.03, 0), (side * lat * 0.55, -0.12, 0), (side * lat, -0.26, 0), (side * lat, -drop, 0)], per=5)
    tube(mb, line, 0.016, "M_Rope", seg=6, caps=True, up_hint=(0, 0, 1), u_scale=4.0, v_tiles=1.0)
    if kind == "rope":
        org = Vector((side * lat, -drop, 0))
        prof = [(0.0, 0.0), (0.075, 0.0), (0.100, 0.035), (0.112, 0.12), (0.108, 0.23), (0.085, 0.32), (0.050, 0.38), (0.0, 0.40)]
        lathe(mb, prof, origin=org, axis=(0, -1, 0), seg=14, mat="M_Rope", smooth=True, cap_top=False, cap_bottom=False, u_tiles=1.0, v_scale=2.2)
        for hh in (0.10, 0.19, 0.28):
            lathe(mb, [(0.106, hh), (0.114, hh + 0.018), (0.11, hh + 0.04)], origin=org, axis=(0, -1, 0), seg=14, mat="M_Rope", smooth=True, cap_top=False, cap_bottom=False, u_tiles=1.0, v_scale=2.5)
        lathe(mb, [(0.0, 0.0), (0.050, 0.0), (0.060, 0.03), (0.050, 0.065), (0.0, 0.08)], origin=org + Vector((0, 0.01, 0)), axis=(0, 1, 0), seg=12, mat="M_Rope", smooth=True,
              cap_top=False, cap_bottom=False)
    else:
        org = Vector((side * lat, -drop - 0.20, 0))
        ring = [org + Vector((0.205 * math.cos(a), 0.205 * math.sin(a), 0.0)) for a in [TAU * j / 22 for j in range(22)]]
        tube(mb, ring, 0.088, "M_Tire", seg=12, caps=False, closed=True, up_hint=(0, 0, 1), u_scale=0.9, v_tiles=1.0)
        # tire tread grooves
        for k in range(12):
            a = TAU * k / 12
            c = Vector((org.x, org.y, 0)) + Vector((0.205 * math.cos(a), 0.205 * math.sin(a), 0))
            tan = Vector((-math.sin(a), math.cos(a), 0))
            rad = Vector((math.cos(a), math.sin(a), 0))
            pt = [c + rad * 0.086 + tan * (-0.018) + Vector((0, 0, 0.02 * (j - 1))) for j in range(3)]
            tube(mb, [c + rad * 0.086 + tan * (-0.02), c + rad * 0.086, c + rad * 0.086 + tan * 0.02], 0.012, "M_Tire", seg=5, caps=False, up_hint=(0, 0, 1))
        # rope lash around the tire
        for a in (TAU * 0.25, TAU * 0.75):
            c = Vector((org.x, org.y, 0)) + Vector((0.205 * math.cos(a), 0.205 * math.sin(a), 0))
            tang = Vector((-math.sin(a), math.cos(a), 0))
            rad = Vector((math.cos(a), math.sin(a), 0))
            for off in (-0.03, 0.03):
                rr = [c + rad * (0.09 * math.cos(b) + 0.02) + tang * off + Vector((0, 0, 0.10 * math.sin(b))) for b in [TAU * j / 14 for j in range(14)]]
                tube(mb, rr, 0.014, "M_Rope", seg=6, caps=False, closed=True, up_hint=(0, 1, 0), u_scale=4.0, v_tiles=1.0)
    return mb


def make_hatch(name, pivot, w, l, tarp_mat, seed=1):
    mb = new_part(name, pivot=pivot, role="kit:cargo_hatch")
    rng = random.Random(seed)
    # wooden coaming frame
    for sz in (-1, 1):
        zc = sz * (l / 2 + 0.07)
        bevel_box(mb, (0, 0.15, zc), (w + 0.34, 0.30, 0.14), "M_DarkWood", bevel=0.03, seg=2, uv_scale=0.6)
        bevel_box(mb, (0, 0.312, zc), (w + 0.42, 0.055, 0.19), "M_Teak", bevel=0.022, seg=1, uv_scale=0.6)
        bevel_box(mb, (0, 0.045, zc), (w + 0.44, 0.08, 0.21), "M_Teak", bevel=0.025, seg=1, uv_scale=0.6)
        # corner irons
        for sx in (-1, 1):
            bevel_box(mb, (sx * (w / 2 + 0.165), 0.17, zc), (0.075, 0.34, 0.175), "M_BrassAged", bevel=0.018, seg=1, uv_scale=0.8)
            for hh in (0.10, 0.24):
                lathe(mb, [(0.0, 0.0), (0.017, 0.0), (0.02, 0.01), (0.0, 0.017)], origin=(sx * (w / 2 + 0.205), hh, zc + sz * 0.0), axis=(sx, 0, 0), seg=7, mat="M_Brass",
                      smooth=True, cap_bottom=False, cap_top=False)
    for sx in (-1, 1):
        xc = sx * (w / 2 + 0.07)
        bevel_box(mb, (xc, 0.15, 0), (0.14, 0.30, l + 0.02), "M_DarkWood", bevel=0.03, seg=2, uv_scale=0.6)
        bevel_box(mb, (xc, 0.312, 0), (0.19, 0.055, l + 0.04), "M_Teak", bevel=0.022, seg=1, uv_scale=0.6)
        bevel_box(mb, (xc, 0.045, 0), (0.21, 0.08, l + 0.06), "M_Teak", bevel=0.025, seg=1, uv_scale=0.6)
        # raised side stiles on the coaming
        n = int(l / 0.55)
        for k in range(n + 1):
            zz = lerp(-l / 2 + 0.12, l / 2 - 0.12, k / n)
            bevel_box(mb, (sx * (w / 2 + 0.146), 0.155, zz), (0.035, 0.26, 0.085), "M_Teak", bevel=0.015, seg=1, uv_scale=0.6)
    # ---- canvas tarp (draped, with folds; CC0 Fabric028-derived PBR)
    ex, ez = w / 2 + 0.21, l / 2 + 0.21

    def tarp_h(x, z):
        rx, rz = min(1.0, abs(x) / ex), min(1.0, abs(z) / ez)
        fx = 1.0 - smoothstep(0.72, 1.0, rx) ** 1.5
        fz = 1.0 - smoothstep(0.72, 1.0, rz) ** 1.5
        y = 0.335 + 0.31 * fx * fz + 0.045 * (1 - rx * rx) * (1 - rz * rz)
        drx = smoothstep(0.72, 1.0, rx) ** 1.25
        drz = smoothstep(0.72, 1.0, rz) ** 1.25
        y -= 0.40 * drx * (1 - 0.45 * drz) + 0.40 * drz * (1 - 0.45 * drx) + 0.10 * drx * drz
        y += 0.032 * math.sin(x * 5.1 + 0.9 * math.sin(z * 2.3 + seed)) * (0.35 + 0.65 * fz)
        y += 0.028 * math.sin(z * 4.6 + 1.2 * math.sin(x * 1.9 + seed * 0.7)) * (0.30 + 0.70 * fx)
        y += 0.022 * math.sin((x * 0.9 + z) * 6.8 + seed * 1.3) * (1 - 0.55 * drx) * (1 - 0.55 * drz)
        skirt = max(drx * (1 - drz), drz * (1 - drx))
        y += 0.034 * math.sin((x if drx > drz else z) * 16.0 + seed * 1.7) * skirt
        y += 0.012 * math.sin(x * 3.1 + 2.0) * math.sin(z * 2.7 + seed)
        return max(y, 0.018 + 0.010 * math.sin(x * 8.0 + z * 6.0 + seed))

    nx, nz = 40, 40
    pts, uvs = [], []
    for i in range(nx + 1):
        x = lerp(-ex, ex, i / nx)
        row, ruv = [], []
        for j in range(nz + 1):
            z = lerp(-ez, ez, j / nz)
            row.append(Vector((x, tarp_h(x, z), z)))
            ruv.append((x * 0.56 + 0.5 + seed * 0.07, z * 0.56 + 0.5 + seed * 0.09))
        pts.append(row)
        uvs.append(ruv)
    add_grid(mb, pts, uvs, tarp_mat, flip=True, smooth=True)
    # tie-down ropes across and along the tarp
    z_ropes = [-l * 0.27, 0.03 * l, l * 0.27]
    x_ropes = [-w * 0.30, w * 0.30]
    for zr in z_ropes:
        rp = [Vector((x, tarp_h(x, zr) + 0.030, zr)) for x in [lerp(-ex - 0.045, ex + 0.045, k / 34) for k in range(35)]]
        tube(mb, rp, 0.021, "M_Rope", seg=7, caps=True, up_hint=(0, 1, 0), u_scale=3.6, v_tiles=1.0)
    for xr in x_ropes:
        rp = [Vector((xr, tarp_h(xr, z) + 0.036, z)) for z in [lerp(-ez - 0.04, ez + 0.04, k / 32) for k in range(33)]]
        tube(mb, rp, 0.021, "M_Rope", seg=7, caps=True, up_hint=(0, 1, 0), u_scale=3.6, v_tiles=1.0)
    for zr in z_ropes:
        for xr in x_ropes:
            lathe(mb, [(0.0, 0.0), (0.040, 0.0), (0.050, 0.032), (0.040, 0.066), (0.0, 0.075)], origin=(xr, tarp_h(xr, zr) + 0.046, zr), axis=(0, 1, 0), seg=10,
                  mat="M_Rope", smooth=True, cap_top=False, cap_bottom=False)
    # brass grommets + short lashing tails around the skirt edge
    for k in range(8):
        zz = lerp(-ez + 0.06, ez - 0.06, k / 7)
        for sx in (-1, 1):
            c = Vector((sx * (ex - 0.012), tarp_h(sx * (ex - 0.012), zz) + 0.012, zz))
            ring = [c + Vector((0.0, 0.030 * math.cos(a), 0.030 * math.sin(a))) for a in [TAU * j / 12 for j in range(12)]]
            tube(mb, ring, 0.008, "M_Brass", seg=5, caps=False, closed=True, up_hint=(1, 0, 0), u_scale=3.0, v_tiles=1.0)
            tail = catmull([c, c + Vector((sx * 0.035, -0.03, 0)), c + Vector((sx * 0.075, -0.09, 0)), Vector((sx * (w / 2 + 0.21), 0.05, zz))], per=4)
            tube(mb, tail, 0.013, "M_Rope", seg=6, caps=True, up_hint=(0, 1, 0), u_scale=3.6, v_tiles=1.0)
    for k in range(6):
        xx = lerp(-w * 0.36, w * 0.36, k / 5)
        for sz in (-1, 1):
            c = Vector((xx, tarp_h(xx, sz * (ez - 0.012)) + 0.012, sz * (ez - 0.012)))
            ring = [c + Vector((0.030 * math.cos(a), 0.030 * math.sin(a), 0.0)) for a in [TAU * j / 12 for j in range(12)]]
            tube(mb, ring, 0.008, "M_Brass", seg=5, caps=False, closed=True, up_hint=(0, 0, 1), u_scale=3.0, v_tiles=1.0)
    return mb


# =============================================================================
#  KIT: CRATES, JARS, ROPE COILS, BUCKET, PUNT POLE, MOORING LINES
# =============================================================================
def make_crate(idx, pivot, size=(0.66, 0.56, 0.64), rot=(0, 0, 0), plate=True):
    mb = new_part("KIT_Crate_%02d" % idx, pivot=pivot, rot=rot, role="kit:crate")
    w, h, d = size
    bevel_box(mb, (0, h / 2, 0), (w - 0.055, h - 0.05, d - 0.055), "M_Teak", bevel=0.02, seg=1, uv_scale=0.75)
    # corner battens
    for sx in (-1, 1):
        for sz in (-1, 1):
            bevel_box(mb, (sx * (w / 2 - 0.028), h / 2, sz * (d / 2 - 0.028)), (0.068, h, 0.068), "M_DarkWood", bevel=0.014, seg=1, uv_scale=0.7)
            for yy in (0.055, h - 0.055):
                bevel_box(mb, (sx * (w / 2 - 0.012), yy, sz * (d / 2 - 0.012)), (0.085, 0.085, 0.085), "M_BrassAged", bevel=0.02, seg=1, uv_scale=0.9)
    # top & bottom rails + mid rails
    for yy in (0.05, h - 0.05, h * 0.5):
        for sz in (-1, 1):
            flat_box(mb, (0, yy, sz * (d / 2 - 0.018)), (w, 0.072, 0.042), "M_DarkWood", uv_scale=0.75)
        for sx in (-1, 1):
            flat_box(mb, (sx * (w / 2 - 0.018), yy, 0), (0.042, 0.072, d), "M_DarkWood", uv_scale=0.75)
    # diagonal braces on all four faces
    ang = math.atan2(h * 0.72, w * 0.72)
    ln = math.hypot(w * 0.66, h * 0.66)
    for sz in (-1, 1):
        flat_box(mb, (0, h / 2, sz * (d / 2 - 0.002)), (ln, 0.060, 0.034), "M_RedLacquer", rot=(0, 0, ang if sz > 0 else -ang), uv_scale=0.75)
    for sx in (-1, 1):
        flat_box(mb, (sx * (w / 2 - 0.002), h / 2, 0), (0.034, ln, 0.060), "M_RedLacquer", rot=(ang if sx > 0 else -ang, 0, 0), uv_scale=0.75)
    if plate:
        flat_box(mb, (0.02, h * 0.70, d / 2 + 0.022), (0.24, 0.10, 0.018), "M_BrassAged", rot=(0, 0, 0))
        for sx in (-0.09, 0.09):
            lathe(mb, [(0.0, 0.0), (0.012, 0.0), (0.014, 0.008), (0.0, 0.014)], origin=(0.02 + sx, h * 0.70, d / 2 + 0.032), axis=(0, 0, 1), seg=7, mat="M_Brass",
                  smooth=True, cap_bottom=False, cap_top=False)
    return mb


def make_jar(idx, pivot, h=0.54, mat="M_CeramicBrown", rot=0.0, lid="M_ClothRed"):
    mb = new_part("KIT_Jar_%02d" % idx, pivot=pivot, rot=(0, rot, 0), role="kit:jar")
    k = h / 0.52
    prof = [(0.0, 0.0), (0.135, 0.0), (0.160, 0.030), (0.215, 0.140), (0.240, 0.260), (0.228, 0.360), (0.165, 0.430), (0.115, 0.465), (0.128, 0.490), (0.142, 0.512)]
    lathe(mb, [(r * k, y * k) for (r, y) in prof], seg=24, mat=mat, smooth=True, cap_top=True, cap_bottom=False)
    lathe(mb, [(0.232 * k, 0.345 * k), (0.244 * k, 0.358 * k), (0.240 * k, 0.388 * k), (0.226 * k, 0.400 * k)], seg=24, mat="M_CeramicCream", smooth=True,
          cap_top=False, cap_bottom=False)
    # a painted 「酒」 label lozenge on the front (diamond-shaped paper patch)
    ang0 = rot + 0.3
    c = Vector((0.234 * k * math.sin(ang0) * 0.0 + 0.240 * k * math.cos(0.0) * 0.0, 0.27 * k, 0.0))
    for (a, col) in ((0.0, "M_ClothRed"),):
        cen = Vector((0.236 * k * math.sin(a + 0.2), 0.27 * k, 0.236 * k * math.cos(a + 0.2)))
        n = Vector((math.sin(a + 0.2), 0, math.cos(a + 0.2)))
        rgt = Vector((math.cos(a + 0.2), 0, -math.sin(a + 0.2)))
        pts = [cen + Vector((0, 0.085 * k, 0)) + n * 0.006, cen + rgt * 0.085 * k + n * 0.006, cen + Vector((0, -0.085 * k, 0)) + n * 0.006,
               cen - rgt * 0.085 * k + n * 0.006]
        mb.poly(pts, col, [(0.5, 1.0), (1.0, 0.5), (0.5, 0.0), (0.0, 0.5)], False)
        rgt2 = rgt
        pts2 = [cen + Vector((0, 0.058 * k, 0)) + n * 0.010, cen + rgt2 * 0.058 * k + n * 0.010, cen + Vector((0, -0.058 * k, 0)) + n * 0.010,
                cen - rgt2 * 0.058 * k + n * 0.010]
        mb.poly(pts2, "M_BrassTrim", [(0.5, 1.0), (1.0, 0.5), (0.5, 0.0), (0.0, 0.5)], False)
    # cloth cover + rope tie
    cloth = [(0.150, 0.0), (0.172, 0.022), (0.168, 0.052), (0.110, 0.072), (0.055, 0.082), (0.0, 0.084)]
    lathe(mb, [(r * k, y * k) for (r, y) in cloth], origin=(0, 0.505 * k, 0), seg=24, mat=lid, smooth=True, cap_top=False, cap_bottom=False)
    tie = [Vector((0.160 * k * math.cos(a), 0.520 * k, 0.160 * k * math.sin(a))) for a in [TAU * j / 24 for j in range(24)]]
    tube(mb, tie, 0.013 * k, "M_Rope", seg=6, caps=False, closed=True, up_hint=(0, 1, 0), u_scale=4.0, v_tiles=1.0)
    return mb


def make_rope_coil(idx, pivot, R=0.25, turns=5.0, rot=(0, 0, 0)):
    mb = new_part("KIT_RopeCoil_%02d" % idx, pivot=pivot, rot=rot, role="kit:rope_coil")
    N = int(turns * 26)
    pts = []
    for i in range(N + 1):
        t = i / N
        a = TAU * turns * t
        r = lerp(0.070, R, t ** 0.82) * (1 - 0.05 * smoothstep(0.9, 1.0, t))
        y = 0.028 + 0.050 * turns * t
        pts.append(Vector((r * math.cos(a), y, r * math.sin(a) * 0.88)))
    tube(mb, pts, 0.026, "M_Rope", seg=8, caps=True, up_hint=(0, 1, 0), u_scale=3.2, v_tiles=1.0)
    last = pts[-1]
    tail = catmull([last, last + Vector((0.10, -0.008, 0.08)), last + Vector((0.24, -0.026, 0.10)), last + Vector((0.36, -0.036, 0.20)), last + Vector((0.40, -0.04, 0.34))], per=5)
    tube(mb, tail, 0.025, "M_Rope", seg=8, caps=True, up_hint=(0, 1, 0), u_scale=3.2, v_tiles=1.0)
    return mb


def make_bucket(pivot, rot=(0, 0, 0)):
    mb = new_part("KIT_Bucket_01", pivot=pivot, rot=rot, role="kit:bucket")
    prof = [(0.0, 0.0), (0.128, 0.0), (0.138, 0.012), (0.156, 0.14), (0.172, 0.275), (0.180, 0.30), (0.162, 0.30), (0.156, 0.27), (0.140, 0.14), (0.122, 0.028), (0.0, 0.022)]
    lathe(mb, prof, seg=22, mat="M_Teak", smooth=True, cap_top=False, cap_bottom=False)
    for hh, rr in ((0.06, 0.145), (0.215, 0.164)):
        lathe(mb, [(rr, hh), (rr + 0.008, hh + 0.006), (rr + 0.008, hh + 0.040), (rr, hh + 0.046)], seg=22, mat="M_Iron", smooth=True, cap_top=False, cap_bottom=False)
    disc(mb, (0, 0.255, 0), (1, 0, 0), (0, 0, -1), 0.155, "M_Soot", seg=22, smooth=False)
    handle = catmull([(-0.178, 0.295, 0), (-0.16, 0.42, 0.02), (0.0, 0.52, 0.03), (0.16, 0.42, 0.02), (0.178, 0.295, 0)], per=6)
    tube(mb, handle, 0.015, "M_Rope", seg=7, caps=True, up_hint=(0, 0, 1), u_scale=4.0, v_tiles=1.0)
    return mb


def make_punt_pole():
    bx, bz = 2.14, 0.55
    by = deck_y(bz, bx) + 0.050
    mb = new_part("KIT_Punt_Pole_01", pivot=(bx, by, bz), rot=(0, 0.035, 0), role="kit:pole")
    L = 6.35
    pts = [Vector((0.035 * math.sin(t * PI * 1.15) * 3.0, 0.012 * math.sin(t * PI) + 0.02, t * L)) for t in [i / 22 for i in range(23)]]
    tube(mb, pts, [lerp(0.036, 0.030, i / 22) for i in range(23)], "M_Bamboo", seg=10, caps=True, up_hint=(0, 1, 0), u_scale=0.75, v_tiles=1.0)
    for t in (0.01, 0.985):
        i = int(round(t * 22))
        p = pts[i]
        lathe(mb, [(0.0, -0.02), (0.038, -0.02), (0.042, 0.0), (0.038, 0.025), (0.0, 0.03)], origin=p, axis=(0.012, 0, 1), seg=10, mat="M_BrassAged", smooth=True, cap_top=False, cap_bottom=False)
    return mb


def build_mooring_lines():
    zb = 8.72
    for side, tag, sag in ((1, "01", 0.0), (-1, "02", 0.06)):
        pts = [
            (side * 1.30, deck_y(zb, side * 1.30) + 0.33, zb),
            (side * 1.42, sheer_at(8.40) + 0.25, 8.42),
            (side * (hull_x_at_y(8.05, 1.20) + 0.11), 1.22, 8.05),
            (side * (hull_x_at_y(7.40, 0.86) + 0.13), 0.86, 7.40),
            (side * (hull_x_at_y(6.40, 0.66 + sag) + 0.13), 0.66 + sag, 6.40),
            (side * (hull_x_at_y(5.10, 0.58 + sag) + 0.14), 0.58 + sag, 5.10),
            (side * (hull_x_at_y(3.60, 0.66 + sag * 0.5) + 0.14), 0.66 + sag * 0.5, 3.60),
            (side * (hull_x_at_y(2.00, 0.86) + 0.13), 0.86, 2.00),
            (side * (hull_x_at_y(0.60, 1.06) + 0.12), 1.06, 0.60),
            (side * 2.50, 1.22, -0.35),
            (side * 2.33, deck_y(-0.95, side * 2.33) + 0.34, -0.86),
        ]
        path = catmull(pts, per=7)
        mb = MB("KIT_MooringLine_%s" % tag)
        tube(mb, path, 0.024, "M_Rope", seg=8, caps=True, up_hint=(0, 1, 0), u_scale=3.2, v_tiles=1.0)
        # a couple of coiled turns hanging near the midship bollard end
        finish_part(mb, pivot=pts[0], role="kit:rope")


# =============================================================================
#  ASSEMBLY
# =============================================================================
def build_cargo():
    make_hatch("KIT_Hatch_01", (0.0, deck_y(2.35, 0.0) - 0.005, 2.35), 2.30, 2.65, "M_TarpOlive", seed=1)
    make_hatch("KIT_Hatch_02", (0.0, deck_y(5.15, 0.0) - 0.005, 5.15), 2.12, 2.30, "M_TarpBrown", seed=2)
    # crates on the foredeck / quarterdeck
    x, z = -1.07, 7.02
    y = deck_y(z, x)
    make_crate(1, (x, y, z), (0.70, 0.58, 0.66), rot=(0, 0.18, 0))
    make_crate(2, (x + 0.02, y + 0.585, z + 0.03), (0.56, 0.44, 0.52), rot=(0, -0.22, 0), plate=True)
    x, z = 1.22, 7.22
    make_crate(3, (x, deck_y(z, x), z), (0.62, 0.50, 0.60), rot=(0, -0.32, 0))
    x, z = -1.22, -9.02
    make_crate(4, (x, deck_y(z, x), z), (0.52, 0.44, 0.52), rot=(0, 0.14, 0))
    # wine jars (酒坛)
    make_jar(1, (1.02, deck_y(8.62, 1.02), 8.62), 0.56, "M_CeramicBrown", rot=0.2)
    make_jar(2, (1.34, deck_y(8.27, 1.34), 8.27), 0.46, "M_CeramicCream", rot=-0.4, lid="M_ClothBlue")
    make_jar(3, (-1.16, deck_y(8.68, -1.16), 8.68), 0.50, "M_CeramicTeal", rot=0.6)
    make_jar(4, (1.38, deck_y(-8.95, 1.38), -8.95), 0.46, "M_CeramicBrown", rot=0.9)
    # rope coils
    make_rope_coil(1, (0.66, deck_y(7.82, 0.66) + 0.004, 7.82), R=0.25, turns=5.0, rot=(0, 0.3, 0))
    make_rope_coil(2, (-0.60, deck_y(8.98, -0.60) + 0.004, 8.98), R=0.22, turns=4.0, rot=(0, 1.1, 0))
    make_rope_coil(3, (0.70, deck_y(-9.42, 0.70) + 0.004, -9.42), R=0.24, turns=4.5, rot=(0, -0.6, 0))
    # bucket & bamboo punt pole
    make_bucket((-0.94, deck_y(-9.36, -0.94) + 0.004, -9.36), rot=(0, 0.5, 0))
    make_punt_pole()


def build_props():
    build_lanterns()
    # lifebuoys: two on the deckhouse sides, one on the aft rail
    make_lifebuoy(1, (1.972, 2.24, -5.66), rot=(0, PI / 2, 0))
    make_lifebuoy(2, (-1.972, 2.24, -5.66), rot=(0, -PI / 2, 0))
    make_lifebuoy(3, (0.88, 1.955, -11.065), rot=(0, PI, 0))
    # mooring bollards (kit pieces, individual pivots on deck)
    boll = [
        ((1.17, -9.98), (0, 0.0, 0)),
        ((-1.17, -9.98), (0, PI, 0)),
        ((2.33, -0.95), (0, -0.10, 0)),
        ((-2.33, -0.95), (0, PI + 0.10, 0)),
        ((2.08, 6.62), (0, -0.12, 0)),
        ((-2.08, 6.62), (0, PI + 0.12, 0)),
        ((1.30, 8.78), (0, -0.28, 0)),
        ((-1.30, 8.78), (0, -(PI - 0.28), 0)),
    ]
    for i, ((x, z), rot) in enumerate(boll):
        make_bollard(i + 1, (x, deck_y(z, x) + 0.003, z), rot=rot)
    # fenders hanging over the sides
    fenders = [
        (1, -2.25, "tire"), (1, 0.85, "rope"), (1, 3.95, "rope"),
        (-1, -1.55, "rope"), (-1, 1.65, "tire"), (-1, 4.55, "rope"),
    ]
    for i, (side, z, kind) in enumerate(fenders):
        px = side * (gunwale_x(z) + 0.035)
        py = sheer_at(z) + 0.075 + 0.335
        lat = side * (hull_x_at_y(z, 0.52) + 0.118) - px
        drop = py - 0.71
        make_fender(i + 1, (px, py, z), kind=kind, side=side, drop=drop, lat=lat)
    build_mooring_lines()


def build_boat():
    PARTS.clear()
    NODE_META.clear()
    build_hull()
    build_deck()
    build_gunwale_and_trim()
    build_rail_side(1, "KIT_Rail_Side_Port")
    build_rail_side(-1, "KIT_Rail_Side_Stbd")
    build_rail_aft()
    build_bow_stem()
    build_bow_post()
    build_deckhouse()
    build_wheelhouse()
    build_bridge_interior()
    build_roofs()
    build_funnel()
    build_mast_and_radar()
    build_flagpole_and_flag()
    build_hull_decals()
    build_cargo()
    build_props()
    print("[geo] %d parts registered" % len(PARTS))
    return None, PARTS, {"nodes": NODE_META}
