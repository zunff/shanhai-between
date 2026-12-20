# -*- coding: utf-8 -*-
"""
truck_tractor.py — 6x4 cab-over tractor ("SHANHAI GALAXY" style) for 《山海之间》.

Blender coordinates: +X = truck LEFT (driver side), -Y = FRONT, +Z = up, metres.
Wheel centres (Blender, x, y, z) == glTF (x, z, -y):
    steer L/R  (+-1.09, -1.80, 0.52)    R=0.52  single
    drive L1/R1(+-1.07, +1.00, 0.52)    R=0.52  dual
    drive L2/R2(+-1.07, +2.10, 0.52)    R=0.52  dual
Fifth wheel top: z=1.352 at y=+1.05 (glTF y=1.35, z=-1.05).
"""
import math
from math import pi, sin, cos, sqrt, radians, atan2
from mathutils import Vector, Matrix
from truck_common import (MB, T, rot_x, rot_y, rot_z, rounded_rect_loop, side_plane, front_plane,
                          rear_plane, frame_matrix, round_panel_y, rounded_strip_y, strip_yz,
                          arc_fender, uv_cylinder_y, smoothstep)

# ----------------------------------------------------------------------------
# cab shell stations: (y, z_bottom, z_top, half_width, r_top, r_bottom), rear -> front
# ----------------------------------------------------------------------------
CAB_STATIONS = [
    (-0.38, 1.22, 3.16, 1.02, 0.18, 0.10),
    (-0.42, 1.12, 3.30, 1.14, 0.22, 0.12),
    (-0.48, 1.05, 3.46, 1.205, 0.24, 0.14),
    (-0.58, 1.01, 3.66, 1.235, 0.26, 0.14),
    (-0.85, 0.98, 3.88, 1.235, 0.28, 0.14),
    (-1.25, 0.96, 4.02, 1.235, 0.30, 0.14),
    (-1.70, 0.95, 4.07, 1.235, 0.32, 0.14),
    (-2.15, 0.95, 4.05, 1.235, 0.32, 0.14),
    (-2.55, 0.96, 3.94, 1.235, 0.30, 0.14),
    (-2.85, 0.97, 3.77, 1.235, 0.29, 0.14),
    (-3.10, 0.98, 3.55, 1.235, 0.28, 0.14),
    (-3.30, 0.99, 3.32, 1.232, 0.27, 0.14),
    (-3.44, 1.00, 3.12, 1.222, 0.26, 0.14),
    (-3.54, 1.02, 2.88, 1.20, 0.24, 0.14),
    (-3.60, 1.05, 2.64, 1.172, 0.21, 0.14),
    (-3.64, 1.09, 2.45, 1.13, 0.18, 0.14),
    (-3.655, 1.17, 2.31, 1.06, 0.14, 0.13),
]

STEER_Y = -1.80
STEER_ARCH_HALF = 0.84
STEER_ARCH_H = 0.125


def cab_base_bottom(y):
    """nominal cab lower edge (before wheel arch cut-out) by interpolating stations"""
    for i in range(len(CAB_STATIONS) - 1):
        y0 = CAB_STATIONS[i][0]
        y1 = CAB_STATIONS[i + 1][0]
        if y1 <= y <= y0:
            t = (y - y0) / (y1 - y0)
            return CAB_STATIONS[i][1] * (1 - t) + CAB_STATIONS[i + 1][1] * t
    return CAB_STATIONS[-1][1] if y < CAB_STATIONS[-1][0] else CAB_STATIONS[0][1]


def cab_top(y):
    for i in range(len(CAB_STATIONS) - 1):
        y0 = CAB_STATIONS[i][0]
        y1 = CAB_STATIONS[i + 1][0]
        if y1 <= y <= y0:
            t = (y - y0) / (y1 - y0)
            return CAB_STATIONS[i][2] * (1 - t) + CAB_STATIONS[i + 1][2] * t
    return CAB_STATIONS[-1][2] if y < CAB_STATIONS[-1][0] else CAB_STATIONS[0][2]


def arch_add(y):
    d = (y - STEER_Y) / STEER_ARCH_HALF
    if abs(d) < 1.0:
        return STEER_ARCH_H * sqrt(1 - d * d)
    return 0.0


def undercut(y):
    """Raised cab lower edge between front wheel and drive bogie so the tanks/side gear read clearly."""
    return 0.115 * smoothstep(-1.10, -0.94, y) * (1.0 - smoothstep(-0.62, -0.42, y))


def flat_poly_yz(mb, x, pts_yz, facing, mat):
    """Flat convex polygon on a cab flank at x (points are (y,z)); fan from centroid."""
    pts = [(x, y, z) for (y, z) in pts_yz]
    n = len(pts)
    cy = sum(p[1] for p in pts) / n
    cz = sum(p[2] for p in pts) / n
    verts = [(x, cy, cz)] + pts
    faces = []
    for j in range(n):
        j2 = (j + 1) % n
        a = (pts[j][1] - cy, pts[j][2] - cz)
        b = (pts[j2][1] - cy, pts[j2][2] - cz)
        s = a[0] * b[1] - a[1] * b[0]  # +X component of cross
        if (s > 0 and facing < 0) or (s < 0 and facing > 0):
            faces.append((0, 1 + j2, 1 + j))
        else:
            faces.append((0, 1 + j, 1 + j2))
    mb.add(verts, faces, mat)


def uv_pipe(mb, p0, p1, r, mat, segs=20, u_tile=1.0, v_tile=2.0, caps=True):
    """Vertical-ish textured pipe (UV around x length)."""
    a = Vector(p0)
    b = Vector(p1)
    w = b - a
    L = w.length
    w.normalize()
    u = w.cross(Vector((0, 1, 0)) if abs(w.y) < 0.9 else Vector((1, 0, 0))).normalized()
    v = w.cross(u).normalized()
    verts = []
    uvs = []
    for k in range(segs):
        th = 2 * pi * k / segs
        d = u * cos(th) + v * sin(th)
        verts.append(tuple(a + d * r))
        uvs.append((k / segs * u_tile, 0.0))
    for k in range(segs):
        th = 2 * pi * k / segs
        d = u * cos(th) + v * sin(th)
        verts.append(tuple(b + d * r))
        uvs.append((k / segs * u_tile, L / v_tile))
    faces = []
    fuvs = []
    for k in range(segs):
        k2 = (k + 1) % segs
        faces.append((k, k2, segs + k2, segs + k))
        fuvs.append((uvs[k], uvs[k2], uvs[segs + k2], uvs[segs + k]))
    mb.add(verts, faces, mat, fuvs)
    if caps:
        mb.cyl(p0, p1, r, r, mat, segs=segs, caps=True)


# ============================================================================
def build_tractor(mbs):
    """Fill the mbs dict (name -> MB) with all static tractor nodes. Wheels are built separately."""
    def M(n):
        if n not in mbs:
            mbs[n] = MB(n)
        return mbs[n]

    # ------------------------------------------------------------------ CAB SHELL
    cab = M("tractor_cab")
    rings = []
    for (y, zb, zt, a, rt, rb) in CAB_STATIONS:
        loop = rounded_rect_loop(a, zb + arch_add(y) + undercut(y), zt, rt, rb, n_arc=4, n_side=3, n_top=6)
        rings.append([(px, y, pz) for (px, pz) in loop])

    def cab_mat(c, quad):
        x, y, z = c
        if y < -3.265 and z > 2.43:
            if abs(x) < 0.985:
                return "M_Glass"
            return "M_BlackPlastic"
        return "M_PaintSeaBlue"

    cab.loft(rings, cab_mat, cap_start="M_PaintSeaBlue", cap_end="M_PaintSeaBlue")

    # ------------------------------------------------------------------ CAB TRIM / WINDOWS / DOORS
    trim = M("tractor_cab_trim")
    for s in (1, -1):
        # side window gasket + glass
        gasket = [(-3.16, 2.485), (-1.20, 2.485), (-1.16, 2.525), (-1.16, 3.27), (-1.205, 3.325),
                  (-2.67, 3.325), (-2.74, 3.265), (-3.12, 2.58), (-3.16, 2.535)]
        glass = [(-3.105, 2.53), (-1.245, 2.53), (-1.215, 2.565), (-1.215, 3.245), (-1.25, 3.285),
                 (-2.655, 3.285), (-2.70, 3.25), (-3.065, 2.61), (-3.105, 2.575)]
        flat_poly_yz(trim, s * 1.2375, gasket, s, "M_BlackPlastic")
        flat_poly_yz(trim, s * 1.2425, glass, s, "M_Glass")
        # chrome window sill
        trim.box((s * 1.246, -2.16, 2.487), (0.012, 1.86, 0.018), "M_Chrome", bevel=0.004, segs=1)
        # door seams
        xs = s * 1.2372
        strip_yz(trim, xs, -1.02, 1.13, -1.02, 3.31, 0.011, 0.008, "M_BlackPlastic")
        strip_yz(trim, xs, -1.02, 3.31, -2.70, 3.31, 0.011, 0.008, "M_BlackPlastic")
        strip_yz(trim, xs, -2.70, 3.31, -3.14, 2.56, 0.011, 0.008, "M_BlackPlastic")
        strip_yz(trim, xs, -3.14, 2.56, -3.14, 1.13, 0.011, 0.008, "M_BlackPlastic")
        strip_yz(trim, xs, -3.14, 1.13, -1.02, 1.13, 0.011, 0.008, "M_BlackPlastic")
        # door handle (dark cup + chrome pull)
        trim.box((s * 1.244, -1.16, 2.255), (0.018, 0.27, 0.085), "M_BlackPlastic", bevel=0.025, segs=2)
        trim.box((s * 1.256, -1.14, 2.255), (0.026, 0.20, 0.034), "M_Chrome", bevel=0.012, segs=2)
        # vertical grab handle in front of the rear seam
        trim.cyl((s * 1.253, -1.075, 1.52), (s * 1.253, -1.075, 2.02), 0.014, 0.014, "M_Chrome", segs=10)
        for zz in (1.55, 1.99):
            trim.box((s * 1.246, -1.075, zz), (0.022, 0.045, 0.03), "M_Chrome", bevel=0.006, segs=1)
        # wheel arch eyebrow moulding following the cut-out + inner wheel-well liner
        ys = [-2.62 + i * (1.64 / 26.0) for i in range(27)]
        prev = None
        for yy in ys:
            zb = cab_base_bottom(yy) + arch_add(yy) + undercut(yy)
            cur = (yy, zb)
            if prev is not None:
                y0, z0 = prev
                y1, z1 = cur
                # outer face strip
                trim.add([(s * 1.264, y0, z0 - 0.025), (s * 1.264, y1, z1 - 0.025),
                          (s * 1.264, y1, z1 + 0.048), (s * 1.264, y0, z0 + 0.048)],
                         [(0, 1, 2, 3)], "M_BlackPlastic")
                # underside lip connecting to the cab
                trim.add([(s * 1.238, y0, z0 - 0.025), (s * 1.238, y1, z1 - 0.025),
                          (s * 1.264, y1, z1 - 0.025), (s * 1.264, y0, z0 - 0.025)],
                         [(0, 1, 2, 3)], "M_BlackPlastic")
            prev = cur
        arc_fender(trim, s * 1.00, STEER_Y, 0.52, 0.64, 96, 0.50, 0.022, "M_BlackPlastic",
                   segs=18, nw=4, crown=0.0, z_edge_drop=0.0)
        # small amber side marker near the front corner
        trim.box((s * 1.241, -3.42, 1.62), (0.016, 0.13, 0.038), "M_AmberEmit", bevel=0.006, segs=1)
        trim.box((s * 1.240, -3.42, 1.62), (0.012, 0.16, 0.058), "M_BlackPlastic", bevel=0.006, segs=1)

    # windscreen wiper cowl + two parked wipers
    trim.box((0, -3.628, 2.372), (2.10, 0.088, 0.060), "M_BlackPlastic", bevel=0.02, segs=2)
    nvec = Vector((0.0, -0.894, 0.447)).normalized()  # outward normal of the windscreen

    def glass_y(z):
        return -3.30 + 0.4 * (z - 3.30)

    for (px, pz, tx, tz) in ((0.34, 2.61, 0.97, 2.83), (-0.30, 2.61, -0.97, 2.83)):
        P0 = Vector((px, glass_y(pz), pz)) + nvec * 0.014
        P1 = Vector((tx, glass_y(tz), tz)) + nvec * 0.014
        L = (P1 - P0).length
        d = (P1 - P0).normalized()
        M4 = frame_matrix(P0 + d * (L * 0.52), Vector((1, 0, 0)), d, nvec)
        trim.box((0, 0, 0), (0.024, L * 0.94, 0.018), "M_BlackPlastic", bevel=0.006, segs=2, matrix=M4)
        Mb = frame_matrix(P0 + d * (L * 0.70) + nvec * 0.012, Vector((1, 0, 0)), d, nvec)
        trim.box((0, 0, 0), (0.036, L * 0.74, 0.024), "M_RubberTrim", bevel=0.008, segs=2, matrix=Mb)
        trim.cyl(tuple(P0 - nvec * 0.012), tuple(P0 + nvec * 0.030), 0.024, 0.019, "M_BlackPlastic", segs=12)

    # ---- rear cab wall dressing (visible when the tractor is shown solo / in the gap) ----
    # engine access hatch
    trim.box((0, -0.367, 1.95), (1.66, 0.032, 1.34), "M_PaintDeep", bevel=0.045, segs=2)
    for s in (1, -1):
        for zz in (1.44, 2.46):
            trim.box((s * 0.72, -0.344, zz), (0.10, 0.030, 0.07), "M_Chrome", bevel=0.012, segs=2)
        for zz in (2.56,):
            trim.box((s * 0.52, -0.342, zz), (0.12, 0.036, 0.055), "M_Steel", bevel=0.012, segs=2)
        # cooling louvre panels
        trim.box((s * 0.46, -0.346, 2.14), (0.64, 0.022, 0.40), "M_DarkPlastic", bevel=0.028, segs=2)
        for k in range(5):
            trim.box((s * 0.46, -0.333, 1.99 + k * 0.075), (0.56, 0.020, 0.030), "M_BlackPlastic", bevel=0.010, segs=2)
        # rear work lamps at the top corners
        trim.cyl((s * 0.80, -0.360, 3.03), (s * 0.80, -0.330, 3.03), 0.056, 0.050, "M_BlackPlastic", segs=18, caps=True)
        trim.cyl((s * 0.80, -0.329, 3.03), (s * 0.80, -0.322, 3.03), 0.040, 0.040, "M_WhiteEmit", segs=18, caps=True)
    # rear cab window
    trim.box((0, -0.366, 2.89), (1.14, 0.036, 0.52), "M_BlackPlastic", bevel=0.045, segs=2)
    rounded_strip_y(trim, -0.50, 0.50, -0.343, 2.71, 3.07, 0.055, "M_Glass", facing=1)

    # ------------------------------------------------------------------ CAB DECALS
    dec = M("tractor_cab_decals")
    for s in (1, -1):
        side_plane(dec, s * 1.2388, -3.12, -1.04, 1.30, 2.10, s, "M_CabDecal")

    # ------------------------------------------------------------------ FRONT GRILLE
    gr = M("tractor_front_grille")
    gr.box((0, -3.667, 1.93), (1.45, 0.035, 0.77), "M_BlackPlastic", bevel=0.02, segs=2)
    front_plane(gr, 0, -3.691, 1.565, 2.295, 1.41, "M_GrilleMesh", uv_rect=(0.0, 0.0, 2.4, 1.3))
    # chrome frame
    gr.box((0, -3.700, 2.297), (1.50, 0.030, 0.028), "M_Chrome", bevel=0.010, segs=2)
    gr.box((0, -3.700, 1.553), (1.50, 0.030, 0.028), "M_Chrome", bevel=0.010, segs=2)
    for s in (1, -1):
        gr.box((s * 0.737, -3.700, 1.925), (0.028, 0.030, 0.772), "M_Chrome", bevel=0.010, segs=2)
    # 5 horizontal chrome slats
    for zz in (1.665, 1.772, 1.879, 1.986, 2.090):
        gr.box((0, -3.713, zz), (1.40, 0.034, 0.032), "M_Chrome", bevel=0.012, segs=2)
        gr.box((0, -3.712, zz - 0.026), (1.36, 0.020, 0.010), "M_BlackPlastic", bevel=0.003, segs=1)
    # badge backing + badge
    gr.box((0, -3.706, 2.20), (0.76, 0.030, 0.27), "M_BlackPlastic", bevel=0.045, segs=3)
    front_plane(gr, 0, -3.726, 2.086, 2.306, 0.66, "M_Badge")

    # ------------------------------------------------------------------ FRONT BUMPER
    bump = M("tractor_front_bumper")
    bump.box((0, -3.58, 0.84), (2.47, 0.28, 0.50), "M_PaintDeep", bevel=0.075, segs=3)
    bump.box((0, -3.62, 0.535), (2.16, 0.18, 0.13), "M_BlackPlastic", bevel=0.045, segs=2)
    bump.box((0, -3.655, 0.452), (1.46, 0.10, 0.032), "M_Aluminum", bevel=0.012, segs=2)
    bump.box((0, -3.729, 0.632), (1.62, 0.014, 0.022), "M_Chrome", bevel=0.007, segs=2)
    # lower corner air intakes (mesh)
    for s in (1, -1):
        bump.box((s * 0.98, -3.705, 0.72), (0.26, 0.03, 0.12), "M_BlackPlastic", bevel=0.02, segs=2)
    # tow hooks
    for s in (1, -1):
        bump.box((s * 0.56, -3.722, 0.50), (0.09, 0.06, 0.10), "M_RedPaint", bevel=0.02, segs=2)
        bump.cyl((s * 0.56 - s * 0.03, -3.76, 0.47), (s * 0.56 + s * 0.03, -3.76, 0.47), 0.028, 0.028, "M_RedPaint", segs=12)

    # ------------------------------------------------------------------ HEADLIGHTS + FOG LAMPS
    hl = M("tractor_headlights")
    for s in (1, -1):
        xc = s * 0.93
        # housing
        hl.box((xc, -3.695, 1.35), (0.46, 0.075, 0.40), "M_BlackPlastic", bevel=0.045, segs=3)
        hl.box((xc, -3.737, 1.35), (0.405, 0.022, 0.345), "M_DarkSteel", bevel=0.035, segs=3)
        hl.box((xc, -3.751, 1.35), (0.375, 0.016, 0.315), "M_BlackPlastic", bevel=0.028, segs=3)
        # LED daytime running strip
        hl.box((xc, -3.766, 1.468), (0.33, 0.012, 0.028), "M_DRLEmit", bevel=0.007, segs=2)
        hl.box((xc, -3.763, 1.468), (0.36, 0.012, 0.045), "M_BlackPlastic", bevel=0.009, segs=2)
        # twin projectors
        for dx in (-0.088, 0.088):
            cx = xc + dx
            cz = 1.375
            hl.cyl((cx, -3.758, cz), (cx, -3.778, cz), 0.074, 0.070, "M_Chrome", segs=22, caps=True)
            hl.cyl((cx, -3.779, cz), (cx, -3.786, cz), 0.052, 0.050, "M_HeadEmit", segs=22, caps=True)
            hl.cyl((cx, -3.787, cz), (cx, -3.793, cz), 0.068, 0.060, "M_Lens", segs=22, caps=True)
        # amber indicator bar (two segments)
        for dx in (-0.092, 0.092):
            hl.box((xc + dx, -3.768, 1.238), (0.15, 0.012, 0.032), "M_AmberEmit", bevel=0.008, segs=2)
        hl.box((xc, -3.764, 1.238), (0.36, 0.014, 0.050), "M_BlackPlastic", bevel=0.01, segs=2)
        # clear outer lens
        round_panel_y(hl, xc, 1.35, 0.398, 0.336, 0.055, -3.799, "M_Lens", facing=-1)

        # fog lamp in bumper
        fx = s * 0.86
        hl.cyl((fx, -3.700, 0.825), (fx, -3.742, 0.825), 0.076, 0.076, "M_BlackPlastic", segs=24, caps=True)
        hl.cyl((fx, -3.743, 0.825), (fx, -3.755, 0.825), 0.066, 0.060, "M_Chrome", segs=24, caps=True)
        hl.cyl((fx, -3.756, 0.825), (fx, -3.762, 0.825), 0.050, 0.050, "M_HeadEmit", segs=22, caps=True)
        hl.cyl((fx, -3.763, 0.825), (fx, -3.769, 0.825), 0.060, 0.054, "M_Lens", segs=22, caps=True)

    # ------------------------------------------------------------------ PLATES
    pl = M("tractor_plates")
    # front plate on bumper
    pl.box((0, -3.730, 0.857), (0.63, 0.022, 0.215), "M_BlackPlastic", bevel=0.02, segs=2)
    front_plane(pl, 0, -3.744, 0.768, 0.947, 0.56, "M_PlateTractor")
    for (bx, bz) in ((-0.285, 0.79), (0.285, 0.79), (-0.285, 0.925), (0.285, 0.925)):
        pl.cyl((bx, -3.746, bz), (bx, -3.754, bz), 0.011, 0.011, "M_Chrome", segs=10)
    # rear plate on light bar
    pl.box((0, 3.332, 0.868), (0.63, 0.022, 0.215), "M_BlackPlastic", bevel=0.02, segs=2)
    rear_plane(pl, 0, 3.346, 0.779, 0.958, 0.56, "M_PlateTractor")
    for (bx, bz) in ((-0.285, 0.80), (0.285, 0.80), (-0.285, 0.936), (0.285, 0.936)):
        pl.cyl((bx, 3.349, bz), (bx, 3.357, bz), 0.011, 0.011, "M_Chrome", segs=10)

    # ------------------------------------------------------------------ MIRRORS
    mir = M("tractor_mirrors")
    for s in (1, -1):
        # main mirror housing
        mir.box((s * 1.525, -3.35, 2.80), (0.185, 0.085, 0.54), "M_BlackPlastic", bevel=0.045, segs=3)
        rounded_strip_y(mir, s * 1.525 - 0.072, s * 1.525 + 0.072, -3.304, 2.60, 3.02, 0.022, "M_Mirror", facing=1)
        mir.box((s * 1.525, -3.35, 3.085), (0.17, 0.08, 0.022), "M_Orange", bevel=0.008, segs=2)
        # wide-angle mirror
        mir.box((s * 1.50, -3.37, 2.34), (0.17, 0.075, 0.26), "M_BlackPlastic", bevel=0.04, segs=3)
        rounded_strip_y(mir, s * 1.50 - 0.064, s * 1.50 + 0.064, -3.329, 2.235, 2.445, 0.022, "M_Mirror", facing=1)
        # connector
        mir.box((s * 1.515, -3.36, 2.53), (0.06, 0.06, 0.12), "M_BlackPlastic", bevel=0.02, segs=2)
        # arms
        mir.tube([(s * 1.232, -3.16, 3.06), (s * 1.32, -3.28, 3.08), (s * 1.44, -3.34, 3.05), (s * 1.53, -3.35, 3.04)],
                 0.024, "M_BlackPlastic", segs=10)
        mir.tube([(s * 1.232, -3.20, 2.28), (s * 1.34, -3.33, 2.27), (s * 1.46, -3.36, 2.31), (s * 1.51, -3.37, 2.36)],
                 0.022, "M_BlackPlastic", segs=10)
        # mounts
        mir.box((s * 1.243, -3.16, 3.06), (0.03, 0.10, 0.12), "M_BlackPlastic", bevel=0.012, segs=2)
        mir.box((s * 1.243, -3.20, 2.28), (0.03, 0.10, 0.12), "M_BlackPlastic", bevel=0.012, segs=2)
        # front under-view mirror
        mir.cyl((s * 1.36, -3.55, 3.32), (s * 1.36, -3.63, 3.32), 0.095, 0.088, "M_BlackPlastic", segs=24, caps=True)
        mir.cyl((s * 1.36, -3.632, 3.32), (s * 1.36, -3.638, 3.32), 0.080, 0.078, "M_Mirror", segs=24, caps=True)
        mir.tube([(s * 1.20, -3.40, 3.32), (s * 1.29, -3.50, 3.32), (s * 1.36, -3.54, 3.32)], 0.018, "M_BlackPlastic", segs=8)

    # ------------------------------------------------------------------ ROOF EQUIPMENT
    roof = M("tractor_roof_equipment")
    # sun visor over the windscreen
    roof.box((0, -3.335, 3.365), (2.18, 0.25, 0.062), "M_PaintSeaBlue", bevel=0.028, segs=3, rot=(0.10, 0, 0))
    for xx in (-0.72, -0.36, 0.0, 0.36, 0.72):
        roof.box((xx, -3.468, 3.368), (0.135, 0.020, 0.032), "M_BlackPlastic", bevel=0.008, segs=2)
        roof.box((xx, -3.479, 3.368), (0.10, 0.012, 0.020), "M_AmberEmit", bevel=0.005, segs=2)
    # roof clearance lamps on the brow (follow the roof slope)
    for xx in (-0.64, -0.32, 0.0, 0.32, 0.64):
        yb = -3.045
        zb = cab_top(yb)
        roof.box((xx, yb, zb + 0.014), (0.115, 0.085, 0.034), "M_BlackPlastic", bevel=0.011, segs=2, rot=(0.62, 0, 0))
        roof.box((xx, yb - 0.006, zb + 0.036), (0.088, 0.046, 0.018), "M_AmberEmit", bevel=0.006, segs=2, rot=(0.62, 0, 0))
    # twin air horns
    for s in (1, -1):
        roof.cyl((s * 0.44, -2.36, 4.075), (s * 0.44, -2.93, 4.005), 0.022, 0.072, "M_Chrome", segs=20, caps=True)
        roof.cyl((s * 0.44, -2.93, 4.005), (s * 0.44, -2.945, 4.003), 0.060, 0.060, "M_BlackPlastic", segs=20, caps=True)
        roof.box((s * 0.44, -2.42, 3.995), (0.06, 0.20, 0.11), "M_DarkSteel", bevel=0.015, segs=2)
    # amber beacon
    yb = -0.80
    zb = cab_top(yb)
    roof.cyl((0.56, yb, zb - 0.01), (0.56, yb, zb + 0.05), 0.09, 0.085, "M_BlackPlastic", segs=24)
    roof.cyl((0.56, yb, zb + 0.05), (0.56, yb, zb + 0.16), 0.072, 0.078, "M_AmberEmit", segs=24, caps=True)
    roof.cyl((0.56, yb, zb + 0.16), (0.56, yb, zb + 0.175), 0.080, 0.070, "M_Chrome", segs=24)
    # antenna
    roof.cyl((-0.88, -0.76, zb - 0.02), (-0.88, -0.76, 3.93), 0.022, 0.018, "M_BlackPlastic", segs=12)
    roof.cyl((-0.88, -0.76, 3.93), (-0.88, -0.76, 4.86), 0.007, 0.004, "M_DarkSteel", segs=8)
    # roof livery stripes (cream + orange) across the fairing
    for (yy, ww, col) in ((-1.60, 0.11, "M_Cream"), (-1.45, 0.03, "M_Orange"), (-1.37, 0.03, "M_Cream")):
        zz = cab_top(yy) + 0.004
        roof.box((0, yy, zz), (1.62, ww, 0.010), col, bevel=0.003, segs=1)
    # upper side air-deflector fins at the rear roof corners
    for s in (1, -1):
        roof.box((s * 1.20, -0.34, 3.60), (0.05, 0.46, 0.56), "M_PaintSeaBlue", bevel=0.022, segs=2, rot=(0, 0, -s * 0.12))
        roof.box((s * 1.226, -0.34, 3.895), (0.058, 0.42, 0.035), "M_Orange", bevel=0.012, segs=2, rot=(0, 0, -s * 0.12))

    # ------------------------------------------------------------------ STEPS
    st = M("tractor_steps")
    for s in (1, -1):
        for zz in (0.63, 0.37):
            st.box((s * 1.27, -1.05, zz), (0.27, 0.44, 0.045), "M_BlackPlastic", bevel=0.015, segs=2)
            st.box((s * 1.27, -1.05, zz + 0.026), (0.205, 0.35, 0.010), "M_Aluminum", bevel=0.004, segs=1)
        for yy in (-1.23, -0.87):
            st.box((s * 1.17, yy, 0.50), (0.06, 0.06, 0.42), "M_DarkSteel", bevel=0.012, segs=2)
        st.box((s * 1.24, -1.27, 0.80), (0.05, 0.05, 0.36), "M_DarkSteel", bevel=0.01, segs=2)

    # ------------------------------------------------------------------ CHASSIS
    ch = M("tractor_chassis")
    for s in (1, -1):
        ch.box((s * 0.42, 0.50, 0.95), (0.10, 5.70, 0.22), "M_DarkSteel", bevel=0.02, segs=2)
    for yy in (-1.90, -0.90, 0.20, 1.55, 2.72):
        ch.box((0, yy, 0.95), (0.84, 0.08, 0.14), "M_DarkSteel", bevel=0.015, segs=2)
    # under-cab engine / gearbox mass
    ch.box((0, -1.65, 0.78), (1.10, 2.10, 0.34), "M_BlackPlastic", bevel=0.08, segs=3)
    ch.box((0, 0.42, 0.88), (0.36, 0.70, 0.30), "M_DarkSteel", bevel=0.06, segs=2)
    # rear light-bar housing + lower underrun bar
    ch.box((0, 3.285, 0.875), (2.32, 0.085, 0.225), "M_DarkPlastic", bevel=0.03, segs=2)
    ch.box((0, 3.305, 0.56), (2.05, 0.075, 0.09), "M_DarkSteel", bevel=0.022, segs=2)
    for s in (1, -1):
        ch.box((s * 0.62, 3.30, 0.70), (0.06, 0.07, 0.24), "M_DarkSteel", bevel=0.015, segs=2)

    # ------------------------------------------------------------------ FIFTH WHEEL
    fw = M("tractor_fifth_wheel")
    cy = 1.05
    R = 0.655
    poly = [(-0.052, cy + 0.17)]
    a0, a1 = radians(104), radians(360 + 78)
    for i in range(41):
        a = a0 + (a1 - a0) * i / 40
        poly.append((0.02 + R * cos(a), cy + R * sin(a)))
    poly.append((0.052, cy + 0.17))
    fw.prism(poly, 1.255, 1.325, "M_CastSteel", bevel=0.018, segs=2)
    # polished top wear plate
    R2 = 0.585
    poly2 = [(-0.045, cy + 0.17)]
    for i in range(41):
        a = a0 + (a1 - a0) * i / 40
        poly2.append((0.02 + R2 * cos(a), cy + R2 * sin(a)))
    poly2.append((0.045, cy + 0.17))
    fw.prism(poly2, 1.325, 1.352, "M_Steel", bevel=0.010, segs=2)
    # pivot boss underneath
    fw.cyl((0, cy, 1.16), (0, cy, 1.257), 0.24, 0.30, "M_CastSteel", segs=28, caps=True)
    # rear ramps (kingpin guides)
    for s in (1, -1):
        fw.box((s * 0.145, cy + 0.66, 1.235), (0.10, 0.42, 0.032), "M_CastSteel", bevel=0.012, segs=2, rot=(-0.30, 0, 0))
        fw.box((s * 0.42, cy - 0.02, 1.16), (0.085, 0.26, 0.24), "M_DarkSteel", bevel=0.02, segs=2)
    fw.cyl((-0.50, cy + 0.16, 1.15), (0.50, cy + 0.16, 1.15), 0.062, 0.062, "M_DarkSteel", segs=20)

    # ------------------------------------------------------------------ FUEL TANK (left)
    tank = M("tractor_fuel_tank_L")
    TZ, TR = 0.68, 0.335
    uv_cylinder_y(tank, 0.985, TZ, -0.84, 0.40, TR, "M_Brushed", segs=36, round_frac=0.24, u_tile=0.42, v_tile=2.0)
    for yy in (-0.62, 0.18):
        tank.cyl((0.985, yy - 0.036, TZ), (0.985, yy + 0.036, TZ), TR + 0.008, TR + 0.008, "M_DarkSteel", segs=36, caps=False)
        tank.box((1.333, yy, TZ + 0.165), (0.038, 0.065, 0.095), "M_Chrome", bevel=0.012, segs=2)
        tank.box((0.70, yy, TZ + 0.055), (0.46, 0.07, 0.10), "M_DarkSteel", bevel=0.015, segs=2)
    # filler neck + cap
    tank.cyl((0.985, 0.31, 0.995), (0.985, 0.31, 1.045), 0.055, 0.058, "M_BlackPlastic", segs=20)
    tank.cyl((0.985, 0.31, 1.045), (0.985, 0.31, 1.080), 0.070, 0.064, "M_Chrome", segs=20, caps=True)
    # DIESEL label wrapped onto the tank cylinder
    y0, y1 = -0.44, -0.02
    th0, th1 = -0.36, 0.36
    nu, nv = 6, 2
    gverts, gfaces, guvs = [], [], []
    for i in range(nu + 1):
        uu = i / nu
        yy = y0 + (y1 - y0) * uu
        for k in range(nv + 1):
            vv = k / nv
            th = th0 + (th1 - th0) * vv
            gverts.append((0.985 + (TR + 0.0035) * cos(th), yy, TZ + (TR + 0.0035) * sin(th)))
            guvs.append((uu, vv))
    for i in range(nu):
        for k in range(nv):
            a = i * (nv + 1) + k
            b = (i + 1) * (nv + 1) + k
            c = (i + 1) * (nv + 1) + k + 1
            d = i * (nv + 1) + k + 1
            gfaces.append((a, b, c, d))
            guvs_idx = (guvs[a], guvs[b], guvs[c], guvs[d])
            tank.add([gverts[a], gverts[b], gverts[c], gverts[d]], [(0, 1, 2, 3)], "M_DieselLabel", [guvs_idx])

    # ------------------------------------------------------------------ RIGHT SIDE GEAR: battery box, urea tank, air tanks
    gear = M("tractor_side_gear_R")
    # battery box
    gear.box((-1.04, -0.50, 0.76), (0.42, 0.56, 0.48), "M_DarkPlastic", bevel=0.035, segs=3)
    gear.box((-1.04, -0.50, 1.005), (0.44, 0.58, 0.035), "M_BlackPlastic", bevel=0.014, segs=2)
    for yy in (-0.67, -0.33):
        gear.box((-1.263, yy, 0.93), (0.025, 0.07, 0.11), "M_Chrome", bevel=0.010, segs=2)
    gear.box((-1.262, -0.50, 0.66), (0.020, 0.34, 0.12), "M_Aluminum", bevel=0.010, segs=2)
    gear.box((-0.80, -0.50, 0.80), (0.10, 0.10, 0.14), "M_DarkSteel", bevel=0.015, segs=2)
    # urea / AdBlue tank
    uv_cylinder_y(gear, -1.00, 0.74, -0.18, 0.36, 0.20, "M_Aluminum", segs=28, round_frac=0.28)
    for yy in (-0.05, 0.23):
        gear.cyl((-1.00, yy - 0.025, 0.74), (-1.00, yy + 0.025, 0.74), 0.206, 0.206, "M_DarkSteel", segs=28, caps=False)
    gear.cyl((-1.00, 0.30, 0.91), (-1.00, 0.30, 0.975), 0.048, 0.055, "M_CoolantBlue", segs=18, caps=True)
    gear.box((-0.80, 0.08, 0.74), (0.10, 0.07, 0.10), "M_DarkSteel", bevel=0.015, segs=2)
    # air tanks behind the drive bogie (two horizontal cylinders across the frame)
    for zz in (0.585, 0.835):
        gear.cyl((-0.56, 2.95, zz), (0.56, 2.95, zz), 0.105, 0.105, "M_Aluminum", segs=24, caps=True)
        for xx in (-0.34, 0.34):
            gear.cyl((xx - 0.025, 2.95, zz), (xx + 0.025, 2.95, zz), 0.114, 0.114, "M_DarkSteel", segs=24, caps=False)
    for xx in (-0.34, 0.34):
        gear.box((xx, 2.95, 0.72), (0.055, 0.25, 0.62), "M_DarkSteel", bevel=0.012, segs=2)

    # ------------------------------------------------------------------ EXHAUST STACK (right) + AIR INTAKE (left)
    ex = M("tractor_exhaust_stack_R")
    ex.cyl((-1.36, -0.26, 0.70), (-1.36, -0.26, 3.34), 0.070, 0.070, "M_Chrome", segs=20, caps=True)
    ex.cyl((-1.36, -0.26, 3.33), (-1.36, -0.17, 3.45), 0.080, 0.088, "M_Chrome", segs=20, caps=True)
    ex.cyl((-1.36, -0.17, 3.452), (-1.36, -0.155, 3.468), 0.074, 0.074, "M_BlackPlastic", segs=20, caps=True)
    # perforated heat shield + clamps
    uv_pipe(ex, (-1.36, -0.26, 1.18), (-1.36, -0.26, 2.34), 0.104, "M_Perf", segs=28, u_tile=2.0, v_tile=0.35, caps=False)
    for zz in (1.18, 2.34):
        ex.cyl((-1.36, -0.26, zz - 0.018), (-1.36, -0.26, zz + 0.018), 0.110, 0.110, "M_Chrome", segs=24, caps=False)
        ex.box((-1.30, -0.375, zz), (0.06, 0.035, 0.045), "M_Chrome", bevel=0.01, segs=2)
    ex.cyl((-1.36, -0.26, 2.52), (-1.36, -0.26, 2.56), 0.079, 0.079, "M_Steel", segs=20, caps=False)
    for zz in (1.30, 2.92):
        ex.box((-1.21, -0.42, zz), (0.30, 0.10, 0.06), "M_DarkSteel", bevel=0.015, segs=2)
    # under-floor exhaust run
    ex.tube([(-1.36, -0.26, 0.72), (-1.36, -0.10, 0.64), (-1.19, 0.08, 0.51), (-0.88, 0.28, 0.50),
             (-0.62, 0.46, 0.70)], 0.055, "M_Steel", segs=12)

    ai = M("tractor_air_intake_L")
    ai.cyl((1.36, -0.26, 0.74), (1.36, -0.26, 3.16), 0.066, 0.066, "M_Chrome", segs=20, caps=True)
    ai.cyl((1.36, -0.26, 3.15), (1.36, -0.26, 3.22), 0.070, 0.112, "M_BlackPlastic", segs=24, caps=True)
    ai.cyl((1.36, -0.26, 3.22), (1.36, -0.26, 3.245), 0.088, 0.088, "M_Chrome", segs=24, caps=True)
    ai.cyl((1.36, -0.26, 3.252), (1.36, -0.26, 3.265), 0.060, 0.060, "M_BlackPlastic", segs=20, caps=True)
    for zz in (1.30, 2.30, 2.95):
        ai.cyl((1.36, -0.26, zz), (1.36, -0.26, zz + 0.036), 0.076, 0.076, "M_Steel", segs=20, caps=False)
    for zz in (1.30, 2.92):
        ai.box((1.21, -0.42, zz), (0.30, 0.10, 0.06), "M_DarkSteel", bevel=0.015, segs=2)
    ai.tube([(1.36, -0.26, 0.76), (1.36, -0.12, 0.50), (1.24, 0.02, 0.30), (0.92, 0.32, 0.27), (0.62, 0.52, 0.55)],
            0.050, "M_Steel", segs=12)

    # ------------------------------------------------------------------ DRIVE FENDERS + MUDFLAPS
    fen = M("tractor_fenders")
    for s in (1, -1):
        for yy in (1.00, 2.10):
            arc_fender(fen, s * 1.07, yy, 0.52, 0.60, 106, 0.68, 0.028, "M_Fender", segs=24, nw=6, crown=0.022, z_edge_drop=0.008)
            fen.box((s * 0.70, yy, 0.99), (0.06, 0.10, 0.24), "M_DarkSteel", bevel=0.012, segs=2)
        # rear mud flap (textured both... rear face textured, body black)
        fen.box((s * 1.07, 2.775, 0.70), (0.60, 0.032, 0.74), "M_RubberTrim", bevel=0.008, segs=1)
        rear_plane(fen, s * 1.07, 2.794, 0.33, 1.07, 0.60, "M_Mudflap")
        fen.box((s * 0.86, 2.735, 1.035), (0.03, 0.09, 0.16), "M_DarkSteel", bevel=0.008, segs=1)
        # reflective tape on the fender trailing lip
        fen.box((s * 1.07, 2.690, 0.61), (0.52, 0.012, 0.05), "M_Reflective", bevel=0.004, segs=1)

    # ------------------------------------------------------------------ REAR LIGHTS
    rl = M("tractor_rear_lights")
    for s in (1, -1):
        xc = s * 0.88
        rl.box((xc - s * 0.11, 3.334, 0.875), (0.33, 0.022, 0.10), "M_RedEmit", bevel=0.022, segs=2)
        rl.box((xc + s * 0.14, 3.334, 0.875), (0.11, 0.022, 0.10), "M_AmberEmit", bevel=0.022, segs=2)
        rl.box((xc + s * 0.27, 3.334, 0.875), (0.10, 0.022, 0.10), "M_WhiteEmit", bevel=0.02, segs=2)
        # round red reflectors
        rl.cyl((s * 1.065, 3.318, 0.875), (s * 1.065, 3.342, 0.875), 0.045, 0.045, "M_ReflectRed", segs=16)
    # white reverse lamps beside plate
    for s in (1, -1):
        rl.box((s * 0.42, 3.334, 0.775), (0.08, 0.018, 0.055), "M_WhiteEmit", bevel=0.012, segs=2)

    return list(mbs.keys())
