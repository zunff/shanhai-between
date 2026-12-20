"""
wh_cabin.py — wheelhouse envelope: walls with real window openings, casings, ice-crack
lattice transoms, brass window latches, wainscot, floor planks + carpet, coffered ceiling
with brocade panels and flush brass/warm-glass lamps, rear door, plaque, benches, clock,
barometer, lifebuoy, coat hooks, ship's bell bracket.

Blender coordinates: +X = port (screen LEFT from the helm), -Y = bow (forward), +Z = up.
"""
import math
import random
from math import pi, sin, cos, radians, sqrt
from mathutils import Vector, Matrix, Euler
from wh_core import Builder, frame_facing, MATS, catmull
from contextlib import contextmanager

# ---------------------------------------------------------------- dimensions ----
X_IN = 1.44            # inner wall face half width
X_OUT = 1.50
Y_F = 2.33             # inner face of front wall
Y_FO = 2.25            # outer face of front wall
Y_B = 4.98             # inner face of back wall
Y_BO = 5.05
Z_FLOOR = 3.20
Z_CEIL = 4.56
Z_TOP = 4.68
Z_BOT = 3.12
WIN_Z0 = 3.67
WIN_Z1 = 4.48
WIN_T = 0.044          # head casing bar height
LAT_T = 0.096          # ice-crack band height
SILL_RAIL_T = 0.018
SILL_Z0 = 3.635
SILL_Z1 = 3.677
DESK_Z = 3.72
FRONT_PANES = [(-1.26, -0.52), (-0.45, 0.45), (0.52, 1.26)]
SIDE_PANES = [(2.68, 3.56), (3.66, 4.40)]
BEAM_X = [-0.86, 0.0, 0.86]
BEAM_XW = 0.075
BEAM_Y = [2.86, 3.56, 4.26, 4.94]
BEAM_YW = 0.070
BEAM_Z0 = 4.465
X_CELLS = [(-1.44, -0.8975), (-0.8225, -0.0375), (0.0375, 0.8225), (0.8975, 1.44)]
Y_CELLS = [(2.41, 2.825), (2.895, 3.525), (3.595, 4.225), (4.295, 4.905)]


# ---------------------------------------------------------------- helpers ------
def _frame_matrix(u, v, w):
    m = Matrix.Identity(4)
    m.col[0][:3] = u; m.col[1][:3] = v; m.col[2][:3] = w
    return m


def ice_lattice(B, a0, a1, z0, z1, plane, plane_val, seed=1, step=0.083,
                bar_mat="WH_Walnut", pin_mat="WH_Brass", thick=0.013, depth=0.026, pins=True):
    """Irregular zig-zag 'ice-crack' fretwork band.
    plane='xz': bars live in XZ at y=plane_val  (front / rear windows)
    plane='yz': bars live in YZ at x=plane_val  (side windows)
    """
    rng = random.Random(seed)
    xa = a0 + 0.010; xb = a1 - 0.010
    w = xb - xa
    n = max(4, int(round(w / step)))
    sw = w / n
    top = []  # (a, z)
    bot = []
    for i in range(n + 1):
        j = 0.0 if i in (0, n) else rng.uniform(-0.14, 0.14) * sw
        top.append((xa + i * sw + j, z1))
    for i in range(n):
        j = rng.uniform(-0.12, 0.12) * sw
        bot.append((xa + (i + 0.5) * sw + j, z0))
    edges = []
    for i in range(n):
        edges.append((bot[i], top[i]))
        edges.append((bot[i], top[i + 1]))
    # a few extra crack struts for irregularity
    for i in range(0, n, 3):
        k = min(n, i + 2)
        edges.append((bot[i], top[k]))
    nodes = {}
    def add_edge(p, q):
        if abs(p[0] - q[0]) < 1e-5 and abs(p[1] - q[1]) < 1e-5:
            return
        da = q[0] - p[0]; dz = q[1] - p[1]
        L = math.hypot(da, dz); ang = math.degrees(math.atan2(dz, da))
        ma = (p[0] + q[0]) * 0.5; mz = (p[1] + q[1]) * 0.5
        if plane == "xz":
            B.box((ma, plane_val, mz), (L + thick * 0.7, depth, thick), bar_mat, bevel=0.003, rot=(0, -ang, 0), grain="x")
        else:
            B.box((plane_val, ma, mz), (depth, L + thick * 0.7, thick), bar_mat, bevel=0.003, rot=(ang, 0, 0), grain="y")
    for p, q in edges:
        add_edge(p, q)
        for nd in (p, q):
            key = (round(nd[0], 4), round(nd[1], 4))
            if key not in nodes:
                nodes[key] = nd
    if pins:
        for (a, z) in nodes.values():
            if plane == "xz":
                B.sphere((a, plane_val + 0.0, z), (0.0085, 0.0165, 0.0085), pin_mat, seg_u=10, seg_v=6)
            else:
                B.sphere((plane_val, a, z), (0.0165, 0.0085, 0.0085), pin_mat, seg_u=10, seg_v=6)


def window_latch(B, frame, flip=1.0):
    """Brass window fastener with escutcheon plate and curved lever; frame w points into the room."""
    o, u, v, w = frame
    M = _frame_matrix(u, v, w)
    B.box(o + w * 0.006, (0.034, 0.082, 0.012), "WH_Brass", bevel=0.004, rot=M)
    B.box(o + w * 0.012 + v * 0.0, (0.020, 0.060, 0.008), "WH_BrassAged", bevel=0.003, rot=M)
    # pivot boss
    B.lathe([(0.0, 0.0), (0.0, 0.013), (0.008, 0.014), (0.014, 0.010), (0.018, 0.004)], o + w * 0.014 + v * 0.012, w, "WH_BrassBright", seg=16, caps=True)
    # curved lever
    pts = [o + w * 0.030 + v * 0.012 + u * (0.0 * flip),
           o + w * 0.033 + v * 0.010 + u * (0.022 * flip),
           o + w * 0.032 + v * 0.002 + u * (0.052 * flip),
           o + w * 0.030 - v * 0.010 + u * (0.070 * flip),
           o + w * 0.028 - v * 0.016 + u * (0.074 * flip)]
    B.tube([pts[0], pts[1], pts[2], pts[3], pts[4]], [0.0065, 0.007, 0.007, 0.0075, 0.006], "WH_BrassBright", seg=8)
    B.sphere(pts[-1], 0.0095, "WH_BrassBright", seg_u=12, seg_v=8)
    # little screw heads
    for sv in (-0.026, 0.026):
        B.lathe([(0.0, 0.0), (0.0, 0.006), (0.003, 0.0062), (0.0045, 0.004), (0.005, 0.0)], o + w * 0.012 + v * sv, w, "WH_BrassBright", seg=10, caps=True)


def window_casing_front(B, xa, xb, y=Y_F, z0=WIN_Z0, z1=WIN_Z1, seed=1, latch_x=None, pins=True):
    """Timber casing, beads, ice-crack transom and latches for a front/rear window in the XZ plane."""
    w = xb - xa; cx = (xa + xb) * 0.5
    cw = 0.032; dep = 0.048
    # jambs
    for x in (xa + cw * 0.5, xb - cw * 0.5):
        B.box((x, y + dep * 0.5, (z0 + z1) * 0.5), (cw, dep, z1 - z0), "WH_Teak", bevel=0.007, grain="z")
    # head
    B.box((cx, y + dep * 0.5, z1 - WIN_T * 0.5), (w + 0.012, dep + 0.006, WIN_T), "WH_Teak", bevel=0.008, grain="x")
    # bottom rail (deep, rounded)
    B.box((cx, y + (dep + 0.014) * 0.5, z0 + 0.021), (w + 0.014, dep + 0.014, 0.042), "WH_Teak", bevel=0.010, grain="x")
    # inner bead (walnut, slightly proud, slim)
    bd = 0.010; yb = y + dep + 0.004
    for x in (xa + cw + bd * 0.5, xb - cw - bd * 0.5):
        B.box((x, yb, (z0 + z1) * 0.5), (bd, 0.016, z1 - z0 - 0.04), "WH_Walnut", bevel=0.003, grain="z")
    B.box((cx, yb, z1 - WIN_T - bd * 0.5), (w - 2 * cw, 0.016, bd), "WH_Walnut", bevel=0.003, grain="x")
    # lattice band
    lz0 = z1 - WIN_T - LAT_T
    ice_lattice(B, xa + cw, xb - cw, lz0, z1 - WIN_T, "xz", y + 0.026, seed=seed, pins=pins)
    # slim separating rail under lattice
    B.box((cx, y + 0.028, lz0 - SILL_RAIL_T * 0.5), (w - 2 * cw + 0.012, 0.036, SILL_RAIL_T), "WH_Walnut", bevel=0.005, grain="x")
    # tiny brass rosettes at head corners of casing
    for xx in (xa + cw * 0.5, xb - cw * 0.5):
        B.lathe([(0.0, 0.0), (0.0, 0.007), (0.004, 0.0075), (0.007, 0.004), (0.009, 0.0)], (xx, y + dep + 0.002, z1 - WIN_T * 0.5), (0, 1, 0), "WH_Brass", seg=14, caps=True)
    if latch_x is not None:
        window_latch(B, frame_facing((latch_x, y + 0.002, (WIN_Z0 + WIN_Z1) * 0.5 - 0.025), (0, 1, 0)), flip=1.0)


def window_casing_side(B, side, ya, yb, x_face, x_dir, z0=WIN_Z0, z1=WIN_Z1, seed=1, latch_y=None):
    """Window casing on side walls. side=+1 port wall (faces -X), -1 starboard (faces +X)."""
    w = yb - ya; cy = (ya + yb) * 0.5
    cw = 0.032; dep = 0.046
    outx = x_dir * (dep * 0.5)   # x_dir is inward normal (-1 for port wall, +1 for starboard)
    for yy in (ya + cw * 0.5, yb - cw * 0.5):
        B.box((x_face + outx, yy, (z0 + z1) * 0.5), (dep, cw, z1 - z0), "WH_Teak", bevel=0.007, grain="z")
    B.box((x_face + outx, cy, z1 - WIN_T * 0.5), (dep + 0.006, w + 0.012, WIN_T), "WH_Teak", bevel=0.008, grain="y")
    B.box((x_face + x_dir * (dep + 0.014) * 0.5, cy, z0 + 0.021), (dep + 0.014, w + 0.014, 0.042), "WH_Teak", bevel=0.010, grain="y")
    bd = 0.010; xb = x_face + x_dir * (dep + 0.004)
    for yy in (ya + cw + bd * 0.5, yb - cw - bd * 0.5):
        B.box((xb, yy, (z0 + z1) * 0.5), (0.016, bd, z1 - z0 - 0.04), "WH_Walnut", bevel=0.003, grain="z")
    B.box((xb, cy, z1 - WIN_T - bd * 0.5), (0.016, w - 2 * cw, bd), "WH_Walnut", bevel=0.003, grain="y")
    lz0 = z1 - WIN_T - LAT_T
    ice_lattice(B, ya + cw, yb - cw, lz0, z1 - WIN_T, "yz", x_face + x_dir * 0.026, seed=seed, pins=True)
    B.box((x_face + x_dir * 0.028, cy, lz0 - SILL_RAIL_T * 0.5), (0.036, w - 2 * cw + 0.012, SILL_RAIL_T), "WH_Walnut", bevel=0.005, grain="y")
    for yy in (ya + cw * 0.5, yb - cw * 0.5):
        B.lathe([(0.0, 0.0), (0.0, 0.007), (0.004, 0.0075), (0.007, 0.004), (0.009, 0.0)], (x_face + x_dir * (dep + 0.002), yy, z1 - WIN_T * 0.5), (x_dir, 0, 0), "WH_Brass", seg=14, caps=True)
    if latch_y is not None:
        window_latch(B, frame_facing((x_face + x_dir * 0.002, latch_y, (WIN_Z0 + WIN_Z1) * 0.5 - 0.025), (x_dir, 0, 0)), flip=1.0)


def wainscot(B, p0, u, w_out, length, z_top=3.645, seed=1, n_panels=None, mat="WH_Walnut", rail_mat="WH_Teak"):
    """Panelled wainscot from floor to z_top along line from p0 in direction u (u horizontal unit, w_out toward room).
    Box local axes for the rotated frame: x = along wall, y = up, z = out into room."""
    p0 = Vector(p0); u = Vector(u).normalized(); w = Vector(w_out).normalized()
    M = _frame_matrix(u, Vector((0, 0, 1)), w)   # local x = u, y = up, z = w
    def P(s, t, d):   # s along wall, t absolute Z height, d out into room
        return Vector((p0.x, p0.y, 0.0)) + u * s + w * d + Vector((0, 0, t))
    # baseboard (踢脚) and cap rail (chair rail)
    B.box(P(length * 0.5, Z_FLOOR + 0.045, 0.024), (length, 0.090, 0.040), rail_mat, bevel=0.009, rot=M, grain="x")
    B.box(P(length * 0.5, Z_FLOOR + 0.104, 0.030), (length, 0.028, 0.050), rail_mat, bevel=0.008, rot=M, grain="x")
    B.box(P(length * 0.5, z_top - 0.012, 0.026), (length, 0.034, 0.044), rail_mat, bevel=0.008, rot=M, grain="x")
    B.box(P(length * 0.5, z_top - 0.040, 0.034), (length, 0.022, 0.058), rail_mat, bevel=0.007, rot=M, grain="x")
    # panel field background board
    zb = Z_FLOOR + 0.116; zt = z_top - 0.054
    B.box(P(length * 0.5, (zb + zt) * 0.5, 0.012), (length, zt - zb + 0.02, 0.024), mat, bevel=0.004, rot=M, grain="x")
    if n_panels is None:
        n_panels = max(2, int(round(length / 0.62)))
    stile = 0.062
    span = (length - stile) / n_panels
    for i in range(n_panels + 1):
        s = stile * 0.5 + i * span
        if i == n_panels:
            s = length - stile * 0.5
        B.box(P(s, (zb + zt) * 0.5, 0.026), (stile, zt - zb + 0.02, 0.040), rail_mat, bevel=0.008, rot=M, grain="y")
    for i in range(n_panels):
        s0 = stile + i * span + 0.014; s1 = stile + (i + 1) * span - 0.014
        sm = (s0 + s1) * 0.5; pw = s1 - s0
        # outer frame molding around each panel
        for ds in (-0.014, 0.014):
            B.box(P(sm + ds, (zb + zt) * 0.5, 0.032), (0.020, zt - zb - 0.026, 0.018), rail_mat, bevel=0.005, rot=M, grain="y")
        for tz in (zb + 0.042, zt - 0.042):
            B.box(P(sm, tz, 0.032), (pw - 0.008, 0.020, 0.018), rail_mat, bevel=0.005, rot=M, grain="x")
        # raised fielded panel
        B.box(P(sm, (zb + zt) * 0.5, 0.029), (pw - 0.054, zt - zb - 0.112, 0.016), mat, bevel=0.012, rot=M, grain="x", uv_k=0.62)
        # brass diamond inlay in the centre
        zc = (zb + zt) * 0.5
        B.box(P(sm, zc, 0.039), (0.050, 0.050, 0.006), "WH_Brass", bevel=0.004, rot=M, grain="x")
        B.box(P(sm, zc, 0.042), (0.028, 0.028, 0.005), "WH_BrassDark", bevel=0.002, rot=M, grain="x")


def fabric_panel(B, origin, u, v, w_out, pw, ph, mat="WH_CreamFabric", border_mat="WH_Teak"):
    """Framed fabric wall panel. origin = lower-left corner; u along width, v up, w_out toward room."""
    o = Vector(origin); u = Vector(u); v = Vector(v); w = Vector(w_out)
    M = _frame_matrix(u, v, w)
    B.box(o + u * pw * 0.5 + v * ph * 0.5 + w * 0.010, (pw, ph, 0.020), mat, bevel=0.004, rot=M)
    bw = 0.030
    for (cx, cy, sw, sh) in ((bw * 0.5, ph * 0.5, bw, ph + 2 * bw),
                             (pw - bw * 0.5, ph * 0.5, bw, ph + 2 * bw),
                             (pw * 0.5, bw * 0.5, pw, bw),
                             (pw * 0.5, ph - bw * 0.5, pw, bw)):
        B.box(o + u * cx + v * cy + w * 0.028, (sw, sh, 0.028), border_mat, bevel=0.007, rot=M)


# ================================================================== CABIN ======
def _legacy_build_cabin(coll):
    objs = {}
    # ------------------------------------------------------------- shell ------
    Bs = Builder("WH_Shell", coll, seed=11)
    # floor slab & roof slab
    Bs.box((0, (Y_FO + Y_B) * 0.5, Z_BOT + 0.04), (X_OUT * 2, Y_B - Y_FO + 0.07, 0.08), "WH_Walnut", grain="y")
    Bs.box((0, (Y_FO + Y_BO) * 0.5, Z_TOP - 0.04), (X_OUT * 2, Y_BO - Y_FO, 0.08), "WH_Teak", grain="y")
    # front wall pieces: below sill, header, posts, mullions
    Bs.box((0, (Y_F + Y_FO) * 0.5, (Z_BOT + WIN_Z0) * 0.5), (X_OUT * 2, Y_F - Y_FO, WIN_Z0 - Z_BOT), "WH_Walnut", grain="x")
    Bs.box((0, (Y_F + Y_FO) * 0.5, (WIN_Z1 + 4.62) * 0.5), (X_OUT * 2, Y_F - Y_FO, 4.62 - WIN_Z1), "WH_Walnut", grain="x")
    for (xa, xb) in ((-1.50, -1.26), (1.26, 1.50), (-0.52, -0.45), (0.45, 0.52)):
        Bs.box(((xa + xb) * 0.5, (Y_F + Y_FO) * 0.5, (WIN_Z0 + WIN_Z1) * 0.5), (xb - xa, Y_F - Y_FO, WIN_Z1 - WIN_Z0), "WH_Teak", grain="z")
    # side walls: lower, header, piers, mullion, window bands
    for s in (-1, 1):
        x = s * (X_IN + X_OUT) * 0.5
        Bs.box((x, (Y_F + Y_B) * 0.5, (Z_BOT + WIN_Z0) * 0.5), (X_OUT - X_IN, Y_B - Y_F, WIN_Z0 - Z_BOT), "WH_Walnut", grain="y")
        Bs.box((x, (Y_F + Y_B) * 0.5, (WIN_Z1 + 4.62) * 0.5), (X_OUT - X_IN, Y_B - Y_F, 4.62 - WIN_Z1), "WH_Walnut", grain="y")
        for (ya, yb) in ((Y_F - 0.02, SIDE_PANES[0][0]), (SIDE_PANES[0][1], SIDE_PANES[1][0]), (SIDE_PANES[1][1], Y_B + 0.02)):
            Bs.box((x, (ya + yb) * 0.5, (WIN_Z0 + WIN_Z1) * 0.5), (X_OUT - X_IN, yb - ya, WIN_Z1 - WIN_Z0), "WH_Teak", grain="z")
    # rear wall pieces with door (x -0.40..0.40, z 3.22..4.24) & 2 rear windows (x ±0.58..1.24, z 3.94..4.42)
    xr = (Y_B + Y_BO) * 0.5; tw = Y_BO - Y_B
    Bs.box((0, xr, (Z_BOT + 3.22) * 0.5), (X_OUT * 2, tw, 3.22 - Z_BOT), "WH_Walnut", grain="x")
    Bs.box((0, xr, (4.24 + 4.62) * 0.5), (X_OUT * 2, tw, 4.62 - 4.24), "WH_Walnut", grain="x")
    for s in (-1, 1):
        Bs.box((s * 0.48, xr, (Z_BOT + 4.62) * 0.5), (0.16, tw, 4.62 - Z_BOT), "WH_Walnut", grain="z")
        Bs.box((s * 1.37, xr, (Z_BOT + 4.62) * 0.5), (0.26, tw, 4.62 - Z_BOT), "WH_Walnut", grain="z")
        Bs.box((s * 0.91, xr, (Z_BOT + 3.94) * 0.5), (0.66, tw, 3.94 - Z_BOT), "WH_Walnut", grain="x")
        Bs.box((s * 0.91, xr, (4.42 + 4.62) * 0.5), (0.66, tw, 4.62 - 4.42), "WH_Walnut", grain="x")

    # ---- wainscot on side & rear walls ----
    wainscot(Bs, (X_IN, 2.46, 0), (0, 1, 0), (-1, 0, 0), 2.48, z_top=3.63, n_panels=4, seed=21)
    wainscot(Bs, (-X_IN, 2.46, 0), (0, 1, 0), (1, 0, 0), 2.48, z_top=3.63, n_panels=4, seed=22)
    # rear wall: left of door, right of door (short runs)
    wainscot(Bs, (-X_IN + 0.02, Y_B - 0.016, 0), (1, 0, 0), (0, -1, 0), 1.02, z_top=3.63, n_panels=2, seed=23)
    wainscot(Bs, (0.42, Y_B - 0.016, 0), (1, 0, 0), (0, -1, 0), 1.02, z_top=3.63, n_panels=2, seed=24)
    # front wall dado below window (mostly hidden behind console, peeks at the ends)
    wainscot(Bs, (-1.44, Y_F + 0.004, 0), (1, 0, 0), (0, 1, 0), 2.88, z_top=3.63, n_panels=5, seed=25)

    # ---- sills ----
    Bs.box((0, Y_F + 0.072, (SILL_Z0 + SILL_Z1) * 0.5), (2.80, 0.142, SILL_Z1 - SILL_Z0), "WH_Teak", bevel=0.012, grain="x", uv_k=0.72)
    Bs.box((0, Y_F + 0.147, SILL_Z0 + 0.014), (2.80, 0.018, 0.020), "WH_Walnut", bevel=0.005, grain="x")
    for s in (-1, 1):
        Bs.box((s * (X_IN - 0.07), 3.60, (SILL_Z0 + SILL_Z1) * 0.5), (0.140, 2.52, SILL_Z1 - SILL_Z0), "WH_Teak", bevel=0.012, grain="y", uv_k=0.72)
        Bs.box((s * (X_IN - 0.148), 3.60, SILL_Z0 + 0.014), (0.018, 2.52, 0.020), "WH_Walnut", bevel=0.005, grain="y")
    # brass end caps on front sill
    for s in (-1, 1):
        Bs.box((s * 1.385, Y_F + 0.072, (SILL_Z0 + SILL_Z1) * 0.5 + 0.001), (0.024, 0.146, 0.028), "WH_Brass", bevel=0.006)

    # ---- pilasters & cornice (front corners) ----
    for s in (-1, 1):
        # engaged pilaster block on the corner post, beside the window casing
        Bs.box((s * 1.365, Y_F + 0.030, (Z_FLOOR + 4.47) * 0.5), (0.105, 0.060, 4.47 - Z_FLOOR), "WH_Walnut", bevel=0.010, grain="z")
        # teak half column with turned base & capital
        Bs.lathe([(Z_FLOOR, 0.0), (Z_FLOOR, 0.060), (Z_FLOOR + 0.02, 0.064), (Z_FLOOR + 0.06, 0.058), (Z_FLOOR + 0.10, 0.050),
                  (Z_FLOOR + 0.16, 0.052), (Z_FLOOR + 0.20, 0.044), (Z_FLOOR + 0.26, 0.042), (4.10, 0.040), (4.20, 0.045),
                  (4.24, 0.052), (4.28, 0.048), (4.30, 0.058), (4.34, 0.064), (4.38, 0.070), (4.38, 0.0)],
                 (s * 1.392, Y_F + 0.040, 0.0), (0, 0, 1), "WH_Teak", seg=20, caps=True, uv_k=0.72)
        for zz, rr in ((Z_FLOOR + 0.135, 0.055), (4.215, 0.053)):
            Bs.torus((s * 1.392, Y_F + 0.040, zz), (0, 0, 1), rr, 0.008, "WH_Brass", major=24, minor=8)
        # carved corbel bracket (雀替) under the cornice
        br = [(0.0, 0.0), (0.215, 0.0), (0.236, -0.022), (0.232, -0.042), (0.212, -0.052), (0.170, -0.058),
              (0.138, -0.080), (0.115, -0.114), (0.096, -0.150), (0.078, -0.166), (0.068, -0.196), (0.050, -0.212),
              (0.036, -0.240), (0.018, -0.262), (0.0, -0.272)]
        if s > 0:
            fr = frame_facing((1.300, Y_F + 0.004, 4.462), (0, 1, 0))
            poly = [(px_, py_) for (px_, py_) in br]
        else:
            fr = frame_facing((-1.300, Y_F + 0.004, 4.462), (0, 1, 0))
            poly = [(-px_, py_) for (px_, py_) in br]
        Bs.extrude(poly, fr, 0.060, "WH_Walnut", bevel=0)
        # gilded rosette bead on the bracket scroll
        Bs.sphere((s * (1.300 - 0.088), Y_F + 0.066, 4.462 - 0.118), 0.016, "WH_Brass", seg_u=14, seg_v=8)
        Bs.torus((s * (1.300 - 0.088), Y_F + 0.062, 4.462 - 0.118), (0, 1, 0), 0.024, 0.005, "WH_BrassAged", major=18, minor=6)

    # front cornice (stepped, runs full width)
    Bs.box((0, Y_F + 0.045, 4.492), (2.88, 0.090, 0.068), "WH_Teak", bevel=0.012, grain="x")
    Bs.box((0, Y_F + 0.072, 4.520), (2.88, 0.144, 0.036), "WH_Teak", bevel=0.010, grain="x")
    Bs.box((0, Y_F + 0.090, 4.545), (2.88, 0.180, 0.026), "WH_Walnut", bevel=0.008, grain="x")
    # gilded dentil / fret band on the cornice face
    n_d = 41
    for i in range(n_d):
        xx = -1.40 + i * (2.80 / (n_d - 1))
        Bs.box((xx, Y_F + 0.118, 4.503), (0.022, 0.016, 0.020), "WH_Brass", bevel=0.004)
    Bs.box((0, Y_F + 0.118, 4.514), (2.82, 0.012, 0.006), "WH_BrassAged", bevel=0.002, grain="x")
    # side & rear cornices
    for s in (-1, 1):
        Bs.box((s * (X_IN - 0.045), 3.635, 4.505), (0.090, 2.66, 0.094), "WH_Teak", bevel=0.012, grain="y")
        Bs.box((s * (X_IN - 0.072), 3.635, 4.535), (0.144, 2.66, 0.034), "WH_Teak", bevel=0.009, grain="y")
        Bs.box((s * (X_IN - 0.032), 3.635, (Z_FLOOR + 4.46) * 0.5), (0.062, 0.085, 4.46 - Z_FLOOR), "WH_Walnut", bevel=0.010, grain="z")
    Bs.box((0, Y_B - 0.045, 4.505), (2.88, 0.090, 0.094), "WH_Teak", bevel=0.012, grain="x")
    Bs.box((0, Y_B - 0.072, 4.535), (2.88, 0.144, 0.034), "WH_Teak", bevel=0.009, grain="x")
    for s in (-1, 1):
        # rear corner pilasters
        Bs.box((s * 1.385, Y_B - 0.034, (Z_FLOOR + 4.46) * 0.5), (0.11, 0.068, 4.46 - Z_FLOOR), "WH_Walnut", bevel=0.010, grain="z")

    # ---- window casings + lattices + latches ----
    for i, (xa, xb) in enumerate(FRONT_PANES):
        window_casing_front(Bs, xa, xb, y=Y_F, seed=31 + i, latch_x=None)
    # brass fasteners on the two mullions (front faces at y = Y_F), levers swing toward the outer panes
    window_latch(Bs, frame_facing((0.485, Y_F + 0.004, 4.02), (0, 1, 0)), flip=1.0)
    window_latch(Bs, frame_facing((-0.485, Y_F + 0.004, 4.02), (0, 1, 0)), flip=1.0)
    for s in (-1, 1):
        xf = s * X_IN
        xd = -s     # inward normal
        for i, (ya, yb) in enumerate(SIDE_PANES):
            window_casing_side(Bs, s, ya, yb, xf, xd, seed=41 + i + (0 if s > 0 else 5))
        window_latch(Bs, frame_facing((s * (X_IN - 0.002), 3.61, 4.02), (xd, 0, 0)), flip=1.0)
    # rear small windows (no latch needed, simple)
    for s in (-1, 1):
        window_casing_front(Bs, s * 0.91 - 0.33, s * 0.91 + 0.33, y=Y_B, z0=3.94, z1=4.42, seed=55 + s, pins=True)

    # ---- fabric panels on rear wall band between wainscot and rear windows ----
    # left as seen from inside (looking +Y): x from -1.42..-0.42 ; right 0.42..1.42
    fabric_panel(Bs, (-1.42, Y_B - 0.008, 3.652), (1, 0, 0), (0, 0, 1), (0, -1, 0), 0.47, 0.255)
    fabric_panel(Bs, (-0.91, Y_B - 0.008, 3.652), (1, 0, 0), (0, 0, 1), (0, -1, 0), 0.47, 0.255)
    fabric_panel(Bs, (0.48, Y_B - 0.008, 3.652), (1, 0, 0), (0, 0, 1), (0, -1, 0), 0.46, 0.255)
    fabric_panel(Bs, (0.96, Y_B - 0.008, 3.652), (1, 0, 0), (0, 0, 1), (0, -1, 0), 0.46, 0.255)
    # small cornice / crown over rear fabric panels
    Bs.box((0, Y_B - 0.032, 3.922), (2.84, 0.064, 0.030), "WH_Teak", bevel=0.008, grain="x")

    # ---- ship's bell bracket on front port post (visible left of the left pane) ----
    build_bell(Bs)

    objs["WH_Shell"] = Bs.finish()

    # ------------------------------------------------------------- floor ------
    Bf = Builder("WH_Floor", coll, seed=12)
    x0 = -1.42; n_pl = 26; pw = 2.84 / n_pl
    rng = random.Random(77)
    for i in range(n_pl):
        cx = x0 + (i + 0.5) * pw
        # each row split into 2-3 planks with staggered butt joints
        joints = sorted([rng.uniform(-0.5, 0.5) for _ in range(2)])
        cuts = [2.37] + [3.67 + j for j in joints] + [4.97]
        for k in range(len(cuts) - 1):
            ya, yb = cuts[k] + 0.003, cuts[k + 1] - 0.003
            Bf.box((cx + rng.uniform(-0.001, 0.001), (ya + yb) * 0.5, Z_FLOOR + 0.003), (pw - 0.004, yb - ya, 0.018), "WH_FloorWood", bevel=0.004, grain="y", uv_k=0.62)
    # brass anti-slip strips across the floor
    for yy in (3.04, 4.20):
        Bf.box((0, yy, Z_FLOOR + 0.018), (2.80, 0.028, 0.006), "WH_BrassAged", bevel=0.002, grain="x")
        for k in range(12):
            xx = -1.28 + k * (2.56 / 11)
            Bf.lathe([(0, 0.0), (0, 0.0055), (0.002, 0.006), (0.0032, 0.003), (0.004, 0.0)], (xx, yy, Z_FLOOR + 0.021), (0, 0, 1), "WH_Brass", seg=10, caps=False)
    # carpet runner (x -0.42..0.42, y 3.10..4.72)
    cy0, cy1 = 3.12, 4.70; ch = cy1 - cy0; cw = 0.84
    Bf.box((0, (cy0 + cy1) * 0.5, Z_FLOOR + 0.018 + 0.006), (cw, ch, 0.012), "WH_LeatherRed", bevel=0.004, grain="y")
    # top panel: mapped U across x, V along y
    ystep = 0.05
    segs = 5
    for k in range(segs):
        ya = cy0 - ch * 0.5 + ch * k / segs; yb2 = ya + ch / segs
        v0 = k / segs; v1 = (k + 1) / segs
        Bf.panel((-cw * 0.5 + 0.012, ya, Z_FLOOR + 0.0248), (1, 0, 0), (0, 1, 0), "WH_Carpet", w=cw - 0.024, h=yb2 - ya, uv_rect=(0.01, v0, 0.99, v1))
    # gold fringe at both ends (short tassel strips)
    for ye in (cy0 - 0.004, cy1 + 0.004):
        for k in range(40):
            xx = -cw * 0.5 + 0.02 + k * ((cw - 0.04) / 39)
            Bf.box((xx, ye + (0.012 if ye < 4 else -0.012), Z_FLOOR + 0.024), (0.010, 0.030, 0.006), "WH_GoldThread", bevel=0.002)
    objs["WH_Floor"] = Bf.finish()

    # ------------------------------------------------------------ ceiling -----
    Bc = Builder("WH_Ceiling", coll, seed=13)
    # longitudinal beams
    for x in BEAM_X:
        Bc.box((x, (Y_F + Y_B) * 0.5, (BEAM_Z0 + 4.61) * 0.5), (BEAM_XW, Y_B - Y_F + 0.02, 4.61 - BEAM_Z0), "WH_Teak", bevel=0.010, grain="y")
        # slim walnut chamfer strips along beam bottom edges
        for sx in (-1, 1):
            Bc.box((x + sx * (BEAM_XW * 0.5 + 0.006), (Y_F + Y_B) * 0.5, BEAM_Z0 + 0.014), (0.016, Y_B - Y_F, 0.024), "WH_Walnut", bevel=0.005, grain="y")
        # brass studs
        for i in range(9):
            yy = 2.50 + i * 0.30
            Bc.lathe([(0, 0.0), (0, 0.016), (0.006, 0.016), (0.010, 0.011), (0.011, 0.004), (0.012, 0.0)], (x, yy, BEAM_Z0), (0, 0, -1), "WH_Brass", seg=14, caps=False)
    # cross beams
    for y in BEAM_Y:
        Bc.box((0, y, (BEAM_Z0 + 4.61) * 0.5), (2.88, BEAM_YW, 4.61 - BEAM_Z0), "WH_Teak", bevel=0.010, grain="x")
        for sy in (-1, 1):
            Bc.box((0, y + sy * (BEAM_YW * 0.5 + 0.006), BEAM_Z0 + 0.014), (2.88, 0.016, 0.024), "WH_Walnut", bevel=0.005, grain="x")
    # beam intersection bosses (brass rosettes)
    for x in BEAM_X:
        for y in BEAM_Y:
            Bc.lathe([(0, 0.0), (0, 0.048), (0.008, 0.044), (0.012, 0.034), (0.018, 0.026), (0.024, 0.020), (0.030, 0.010), (0.034, 0.0)], (x, y, BEAM_Z0), (0, 0, -1), "WH_Brass", seg=20, caps=False)
            Bc.torus((x, y, BEAM_Z0 - 0.002), (0, 0, 1), 0.052, 0.006, "WH_BrassAged", major=24, minor=8)
    # coffers
    for xi, (xa, xb) in enumerate(X_CELLS):
        for yi, (ya, yb) in enumerate(Y_CELLS):
            # brocade field panel facing down
            uvs = [(0, 0), (xb - xa, 0), (xb - xa, yb - ya), (0, yb - ya)]
            Bc.quad((xa, yb, 4.556), (xb, yb, 4.556), (xb, ya, 4.556), (xa, ya, 4.556), "WH_Brocade", uvs=uvs)
            # wood fillet frame just inside cell
            fw = 0.034; zc = 4.540; hh = 0.036
            for yy in (ya + fw * 0.5, yb - fw * 0.5):
                Bc.box(((xa + xb) * 0.5, yy, zc), (xb - xa, fw, hh), "WH_Teak", bevel=0.007, grain="x")
            for xx in (xa + fw * 0.5, xb - fw * 0.5):
                Bc.box((xx, (ya + yb) * 0.5, zc - 0.002), (fw, yb - ya - 2 * fw + 0.01, hh - 0.004), "WH_Teak", bevel=0.007, grain="y")
            # thin brass inner line
            gi = 0.012
            for yy in (ya + fw + gi * 0.5, yb - fw - gi * 0.5):
                Bc.box(((xa + xb) * 0.5, yy, 4.528), (xb - xa - 2 * fw - 0.02, gi, 0.008), "WH_BrassAged", bevel=0.002, grain="x")
            for xx in (xa + fw + gi * 0.5, xb - fw - gi * 0.5):
                Bc.box((xx, (ya + yb) * 0.5, 4.528), (gi, yb - ya - 2 * fw - 0.02, 0.008), "WH_BrassAged", bevel=0.002, grain="y")
            # brass rosette boss in the centre
            mx = (xa + xb) * 0.5; my = (ya + yb) * 0.5
            Bc.lathe([(0, 0.0), (0, 0.040), (0.006, 0.036), (0.010, 0.028), (0.015, 0.022), (0.020, 0.018), (0.024, 0.009), (0.028, 0.0)], (mx, my, 4.556), (0, 0, -1), "WH_BrassAged", seg=20, caps=False)
            Bc.torus((mx, my, 4.555), (0, 0, 1), 0.050, 0.0065, "WH_Brass", major=24, minor=8)
            for k in range(8):
                a = k * pi / 4
                Bc.sphere((mx + cos(a) * 0.034, my + sin(a) * 0.034, 4.531), (0.010, 0.010, 0.006), "WH_Brass", seg_u=10, seg_v=6)
    # flush ceiling lamps: two at front row (main camera), two in rear row
    for (lx, ly) in ((0.43, 2.62), (-0.43, 2.62), (0.43, 4.02), (-0.43, 4.02)):
        ceiling_lamp(Bc, lx, ly, 4.560)
    # ceiling rose + chain hook for the red lantern at starboard-front (x=-1.04, y=2.66)
    lx, ly = -1.04, 2.66
    Bc.lathe([(0, 0.0), (0, 0.052), (0.008, 0.050), (0.014, 0.036), (0.022, 0.026), (0.030, 0.012), (0.036, 0.0)], (lx, ly, 4.556), (0, 0, -1), "WH_Brass", seg=24, caps=False)
    Bc.torus((lx, ly, 4.532), (0, 0, 1), 0.034, 0.007, "WH_BrassBright", major=24, minor=8)
    # short chain (alternating link tori) from ceiling rose down to lantern cap (z 4.38)
    for k in range(5):
        zc2 = 4.520 - k * 0.030
        axis = (1, 0, 0) if k % 2 == 0 else (0, 1, 0)
        Bc.torus((lx, ly, zc2), axis, 0.019, 0.0048, "WH_BrassAged", major=16, minor=6, squash=0.55)
    Bc.torus((lx, ly, 4.378), (0, 1, 0), 0.018, 0.005, "WH_BrassBright", major=16, minor=6)
    objs["WH_Ceiling"] = Bc.finish()

    # ------------------------------------------------------------ rear stuff ---
    Br = Builder("WH_RearDoor", coll, seed=14)
    build_rear_door(Br)
    build_benches(Br)
    objs["WH_RearDoor"] = Br.finish()
    return objs


def ceiling_lamp(B, x, y, z):
    c = Vector((x, y, z))
    # brass canopy ring
    B.lathe([(0.0, 0.0), (0.0, 0.132), (0.006, 0.134), (0.012, 0.124), (0.020, 0.118), (0.026, 0.104), (0.034, 0.096), (0.040, 0.092)],
            c, (0, 0, -1), "WH_Brass", seg=32, caps=False)
    # frosted warm glass dome
    B.sphere(c + Vector((0, 0, -0.016)), (0.092, 0.092, 0.088), "WH_LampGlow", seg_u=32, seg_v=10, lat0=-pi / 2, lat1=0.0)
    # inner brighter core hint
    B.sphere(c + Vector((0, 0, -0.020)), (0.060, 0.060, 0.060), "WH_Flame", seg_u=20, seg_v=8, lat0=-pi / 2, lat1=0.0)
    # brass ribs
    for az in (0, 90, 180, 270):
        a = radians(az)
        pts = []
        for k in range(9):
            lat = -pi / 2 + (pi / 2) * k / 8
            rr = 0.097 * cos(lat); zz = -0.016 + 0.094 * sin(lat)
            pts.append(c + Vector((rr * cos(a), rr * sin(a), zz)))
        B.tube(pts, 0.0065, "WH_Brass", seg=8)
    # finial
    B.lathe([(0.0, 0.0), (0.006, 0.018), (0.014, 0.018), (0.022, 0.012), (0.030, 0.010), (0.040, 0.004), (0.046, 0.0)], c + Vector((0, 0, -0.104)), (0, 0, -1), "WH_BrassBright", seg=18, caps=False)


def build_bell(B):
    """Small brass ship's bell on a carved bracket, hung on the port corner post (visible from the helm, left edge)."""
    ox, oz = 1.360, 4.155
    y0 = Y_F + 0.002
    # carved teak/beech bracket arm reaching toward the centre from the post
    arm = [(0.0, 0.0), (0.150, 0.0), (0.166, -0.014), (0.160, -0.034), (0.142, -0.046), (0.120, -0.050),
           (0.100, -0.064), (0.082, -0.076), (0.064, -0.070), (0.050, -0.058), (0.032, -0.046), (0.014, -0.038), (0.0, -0.032)]
    fr = frame_facing((ox, y0, oz), (0, 1, 0))
    B.extrude(arm, fr, 0.046, "WH_Walnut", bevel=0)
    B.lathe([(0.0, 0.0), (0.0, 0.020), (0.008, 0.019), (0.016, 0.016), (0.022, 0.010), (0.026, 0.0)], (ox, y0, oz - 0.012), (0, 1, 0), "WH_BrassAged", seg=18, caps=True)
    B.box((ox - 0.004, y0 + 0.050, oz - 0.022), (0.035, 0.008, 0.035), "WH_Brass", bevel=0.005, rot=(0, 45, 0))
    # bell & fittings
    hx, hy = ox - 0.104, y0 + 0.046
    hook_z = oz - 0.062
    B.torus((hx, hy, hook_z), (0, 1, 0), 0.017, 0.0055, "WH_BrassAged", major=18, minor=7)
    top_z = hook_z - 0.036
    # crown ring & bell body
    B.torus((hx, hy, top_z - 0.020), (0, 1, 0), 0.016, 0.006, "WH_BrassBright", major=18, minor=7)
    prof = [(top_z, 0.0), (top_z, 0.020), (top_z - 0.004, 0.026), (top_z - 0.014, 0.031), (top_z - 0.026, 0.038), (top_z - 0.038, 0.044),
            (top_z - 0.054, 0.049), (top_z - 0.072, 0.054), (top_z - 0.088, 0.062), (top_z - 0.096, 0.070), (top_z - 0.102, 0.074),
            (top_z - 0.105, 0.070), (top_z - 0.101, 0.064), (top_z - 0.080, 0.056), (top_z - 0.056, 0.046), (top_z - 0.034, 0.036), (top_z - 0.022, 0.026)]
    B.lathe(prof, (hx, hy, 0), (0, 0, 1), "WH_BrassBright", seg=32, caps=False)
    # engraved rings on the bell skirt
    B.torus((hx, hy, top_z - 0.082), (0, 0, 1), 0.0585, 0.0035, "WH_BrassAged", major=32, minor=6)
    B.torus((hx, hy, top_z - 0.030), (0, 0, 1), 0.0415, 0.003, "WH_BrassAged", major=32, minor=6)
    # clapper & red pull cord with wooden bead
    B.cyl((hx, hy, top_z - 0.06), (hx, hy, top_z - 0.110), 0.007, 0.007, "WH_BrassDark", seg=10)
    B.sphere((hx, hy, top_z - 0.112), 0.016, "WH_BrassAged", seg_u=14, seg_v=8)
    cord = [(hx, hy, top_z - 0.114), (hx + 0.004, hy + 0.012, top_z - 0.150), (hx + 0.002, hy + 0.006, top_z - 0.205)]
    B.tube(catmull(cord, 6), 0.005, "WH_RopeRed", seg=7)
    B.sphere((hx + 0.002, hy + 0.006, top_z - 0.212), 0.014, "WH_Mahogany", seg_u=14, seg_v=8)


def build_rear_door(B):
    yb = Y_B - 0.006        # door leaf face plane (towards room, -Y)
    w = YB = Y_B
    # --- door casing ---
    for s in (-1, 1):
        B.box((s * 0.425, yb - 0.020, (3.20 + 4.25) * 0.5), (0.070, 0.070, 4.25 - 3.20), "WH_Teak", bevel=0.012, grain="z")
        B.box((s * 0.393, yb - 0.036, (3.22 + 4.24) * 0.5), (0.020, 0.030, 4.22 - 3.24), "WH_Walnut", bevel=0.005, grain="z")
    B.box((0, yb - 0.022, 4.262), (0.97, 0.082, 0.078), "WH_Teak", bevel=0.014, grain="x")
    B.box((0, yb - 0.038, 4.303), (0.86, 0.056, 0.030), "WH_Walnut", bevel=0.008, grain="x")
    # corbel brackets at door lintel (small)
    for s in (-1, 1):
        poly = [(0.0, 0.0), (0.10, 0.0), (0.105, -0.018), (0.086, -0.032), (0.064, -0.042), (0.050, -0.062), (0.034, -0.072), (0.022, -0.094), (0.0, -0.108)]
        if s > 0:
            fr = frame_facing((-0.385, yb - 0.045, 4.255), (0, -1, 0))
            B.extrude([(px_, py_) for (px_, py_) in poly], fr, 0.052, "WH_Walnut")
        else:
            fr = frame_facing((0.385, yb - 0.045, 4.255), (0, -1, 0))
            B.extrude([(-px_, py_) for (px_, py_) in poly], fr, 0.052, "WH_Walnut")
    # threshold
    B.box((0, yb - 0.030, Z_FLOOR + 0.008), (0.84, 0.12, 0.022), "WH_BrassAged", bevel=0.006, grain="x")
    # --- door leaf (x -0.38..0.38, z 3.235..4.225) ---
    zl0, zl1 = 3.235, 4.225
    yl = yb - 0.006
    B.box((0, yl + 0.018, (zl0 + zl1) * 0.5), (0.76, 0.040, zl1 - zl0), "WH_Mahogany", bevel=0.008, grain="z", uv_k=0.85)
    # stiles & rails, slightly proud
    for s in (-1, 1):
        B.box((s * 0.345, yl - 0.008, (zl0 + zl1) * 0.5), (0.070, 0.024, zl1 - zl0 - 0.01), "WH_Mahogany", bevel=0.008, grain="z")
    B.box((0, yl - 0.008, 3.325), (0.76, 0.024, 0.13), "WH_Mahogany", bevel=0.008, grain="x")        # bottom rail
    B.box((0, yl - 0.008, 4.175), (0.76, 0.024, 0.10), "WH_Mahogany", bevel=0.008, grain="x")        # top rail
    B.box((0, yl - 0.010, 3.90), (0.76, 0.026, 0.085), "WH_Mahogany", bevel=0.008, grain="x")        # lock rail
    B.box((0, yl - 0.008, (33.3 + 3.90) * 0.5 + 0.2), (0.045, 0.024, 0.49), "WH_Mahogany", bevel=0.007, grain="z")  # centre stile lower
    # panels: lower pair & upper pair
    for s in (-1, 1):
        px = s * 0.178
        # lower raised panel
        B.box((px, yl - 0.010, 3.615), (0.262, 0.022, 0.49), "WH_Walnut", bevel=0.016, grain="z")
        B.box((px, yl - 0.022, 3.615), (0.190, 0.012, 0.41), "WH_Mahogany", bevel=0.010, grain="z")
        # upper raised panel with carved cloud medallion
        B.box((px, yl - 0.010, 4.030), (0.262, 0.022, 0.19), "WH_Walnut", bevel=0.016, grain="z")
        B.box((px, yl - 0.022, 4.030), (0.190, 0.012, 0.125), "WH_Mahogany", bevel=0.010, grain="z")
        # gilt ruyi cloud boss
        B.lathe([(0, 0.0), (0, 0.036), (0.006, 0.032), (0.010, 0.022), (0.016, 0.014), (0.022, 0.008), (0.026, 0.0)], (px, yl - 0.028, 4.03), (0, -1, 0), "WH_Brass", seg=20, caps=False)
        B.torus((px, yl - 0.029, 4.03), (0, 1, 0), 0.042, 0.0055, "WH_BrassAged", major=22, minor=7)
        # corner ruyi plates
        for cs in (-1, 1):
            B.box((px + cs * 0.086, yl - 0.030, 3.615 + cs * 0.188), (0.028, 0.008, 0.028), "WH_Brass", bevel=0.005, rot=(0, 45, 0))
    # brass kick plate
    B.box((0, yl - 0.023, 3.315), (0.58, 0.010, 0.085), "WH_BrassAged", bevel=0.004, grain="x")
    for k in range(6):
        B.lathe([(0, 0), (0, 0.008), (0.004, 0.008), (0.006, 0.004), (0.007, 0)], (-0.25 + k * 0.10, yl - 0.028, 3.338), (0, -1, 0), "WH_BrassBright", seg=10, caps=False)
    # brass lever handle on the right side (x=+0.27)
    hz = 3.86
    B.box((0.27, yl - 0.032, hz + 0.03), (0.046, 0.014, 0.20), "WH_Brass", bevel=0.006, grain="z")
    B.box((0.27, yl - 0.040, hz + 0.03), (0.028, 0.008, 0.165), "WH_BrassAged", bevel=0.004)
    # spindle
    B.lathe([(0, 0.0), (0, 0.020), (0.012, 0.022), (0.022, 0.018), (0.030, 0.012), (0.036, 0.0)], (0.27, yl - 0.038, hz + 0.075), (0, -1, 0), "WH_BrassBright", seg=18, caps=False)
    # lever: from spindle curving toward the door centre and down
    pts = [(0.27, yl - 0.076, hz + 0.075), (0.245, yl - 0.086, hz + 0.070), (0.205, yl - 0.088, hz + 0.058),
           (0.160, yl - 0.088, hz + 0.040), (0.115, yl - 0.086, hz + 0.028), (0.085, yl - 0.084, hz + 0.024)]
    B.tube(catmull(pts, 6), [0.0125, 0.012, 0.0115, 0.011, 0.011, 0.0115, 0.012, 0.012, 0.012, 0.011, 0.011, 0.011, 0.012, 0.012, 0.012, 0.012, 0.012, 0.011, 0.010, 0.009, 0.008, 0.008, 0.009, 0.010, 0.011, 0.012, 0.013, 0.014, 0.015, 0.016, 0.016], "WH_BrassBright", seg=12)
    B.sphere(pts[-1], 0.018, "WH_BrassBright", seg_u=16, seg_v=10)
    # keyhole escutcheon
    B.lathe([(0, 0.0), (0, 0.026), (0.006, 0.024), (0.012, 0.016), (0.016, 0.008), (0.018, 0.0)], (0.27, yl - 0.024, hz - 0.04), (0, -1, 0), "WH_Brass", seg=18, caps=False)
    B.box((0.27, yl - 0.044, hz - 0.04), (0.008, 0.006, 0.024), "WH_Soot", bevel=0.003)
    # ring knocker at centre top (x=0, z=4.03) on a brass boss shaped like a ruyi cloud
    kz = 4.035
    B.lathe([(0, 0.0), (0, 0.056), (0.008, 0.054), (0.014, 0.040), (0.020, 0.032), (0.028, 0.026), (0.034, 0.016), (0.040, 0.008), (0.044, 0.0)], (0, yl - 0.026, kz), (0, -1, 0), "WH_Brass", seg=24, caps=False)
    # ring hangs from pivot at (0, yl-0.072, kz-0.030) tilted slightly out
    ring_c = Vector((0, yl - 0.086, kz - 0.076))
    B.torus(ring_c, (0, 1, 0), 0.046, 0.0085, "WH_BrassBright", major=36, minor=10)
    B.torus((0, yl - 0.068, kz - 0.030), (1, 0, 0), 0.016, 0.006, "WH_Brass", major=18, minor=7)
    # plaque above door: board + texture face
    pw, ph = 0.64, 0.205
    pc = Vector((0, Y_B - 0.038, 4.395))
    # tilted slightly forward at top
    tilt = radians(-7)
    pn = Vector((0, -cos(tilt), sin(tilt))).normalized()     # facing room and a touch up
    pu = Vector((-1, 0, 0))                                   # viewer's right when looking at rear wall from inside? w=-Y, v=+Z, u=v×w = (0,0,1)×(0,-1,0)=(1,0,0) wait
    # use frame_facing: toward = (0,-1,0.12) -> w points into room toward viewer, v up, u = v×w
    fr = frame_facing(pc - Vector((0, 0, 0.012)), (0, -1.0, 0.14))
    o, u, v, w = fr
    # board (walnut), 0.032 thick, from w=-0.012..+0.020
    Mb = _frame_matrix(u, v, w)
    B.box(o - w * 0.004 + v * (ph * 0.5), (pw + 0.030, ph + 0.026, 0.034), "WH_Mahogany", bevel=0.010, rot=Mb, grain="x")
    B.box(o + w * 0.014 + v * (ph * 0.5), (pw - 0.008, ph - 0.008, 0.010), "WH_BrassAged", bevel=0.003, rot=Mb, grain="x")
    B.panel(o + w * 0.020 + u * (pw * 0.5), u, v, "WH_PlaqueFengqiao", w=pw, h=ph)
    # little brass rosettes at plaque corners
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = o + w * 0.020 + u * (pw * 0.5 + sx * (pw * 0.5 + 0.006)) + v * (ph * 0.5 + sy * (ph * 0.5 + 0.004))
            B.lathe([(0, 0.0), (0, 0.010), (0.005, 0.010), (0.008, 0.005), (0.010, 0.0)], p, w, "WH_Brass", seg=12, caps=False)


def build_benches(B):
    """Two corner benches flanking the rear door with cushions & pillows."""
    for s in (-1, 1):
        x0, x1 = 0.47, 1.37
        xc = s * (x0 + x1) * 0.5
        y0, y1 = 4.58, 4.95
        # base box
        B.box((xc, (y0 + y1) * 0.5 - 0.02, Z_FLOOR + 0.19), (x1 - x0 - 0.02, y1 - y0 - 0.02, 0.38), "WH_Walnut", bevel=0.014, grain="x")
        # front apron panel with two raised insets
        for k in (-1, 1):
            B.box((xc + k * 0.20, y0 + 0.02, Z_FLOOR + 0.19), (0.30, 0.024, 0.25), "WH_Mahogany", bevel=0.010, grain="x")
            B.lathe([(0, 0.0), (0, 0.028), (0.008, 0.026), (0.014, 0.018), (0.020, 0.010), (0.026, 0.0)], (xc + k * 0.20, y0 + 0.03, Z_FLOOR + 0.20), (0, -1, 0), "WH_Brass", seg=18, caps=False)
        # seat board + leather cushion with piped edge
        B.box((xc, (y0 + y1) * 0.5 - 0.01, 3.655), (x1 - x0 + 0.02, y1 - y0 + 0.02, 0.050), "WH_Teak", bevel=0.012, grain="x")
        B.box((xc, (y0 + y1) * 0.5 - 0.015, 3.705), (x1 - x0 - 0.035, y1 - y0 - 0.055, 0.070), "WH_LeatherRed", bevel=0.024, grain="x")
        # brass nails along cushion front
        for k in range(9):
            xx = xc - 0.37 + k * 0.0925
            B.lathe([(0, 0.0), (0, 0.009), (0.004, 0.009), (0.007, 0.005), (0.008, 0.0)], (xx, y0 + 0.005, 3.675), (0, -1, 0), "WH_Brass", seg=10, caps=False)
        # pillows
        if s > 0:   # port bench: gold brocade bolster + crimson square pillow
            B.box((xc - 0.10, 4.82, 3.80), (0.36, 0.24, 0.105), "WH_LeatherRed", bevel=0.042, rot=(18, 0, -10), grain="x")
            B.box((xc + 0.26, 4.80, 3.795), (0.24, 0.21, 0.10), "WH_Brocade", bevel=0.040, rot=(24, 8, 14), grain="x")
        else:
            B.box((xc + 0.12, 4.82, 3.80), (0.34, 0.24, 0.105), "WH_LeatherBrown", bevel=0.042, rot=(20, 0, 8), grain="x")
            # folded blanket
            for k, (m, zz) in enumerate((("WH_Mustard", 3.765), ("WH_Teak", 3.797), ("WH_Mustard", 3.827))):
                B.box((xc - 0.24, 4.74, zz), (0.29 - k * 0.012, 0.30 - k * 0.02, 0.036), m, bevel=0.012, rot=(0, 0, 5), grain="x")
    # bulkhead clock (left-rear, x=+0.91) and barometer (right-rear, x=-0.91) above benches
    for (cx_, cz_, dial) in ((0.91, 3.790, "WH_DialClock"), (-0.91, 3.790, "WH_DialGauge")):
        yw = Y_B - 0.012
        fr = frame_facing((cx_, yw, cz_), (0, -1, 0))
        o, u, v, w = fr
        B.lathe([(0, 0.0), (0, 0.124), (0.010, 0.124), (0.018, 0.118), (0.026, 0.112), (0.034, 0.108), (0.038, 0.100)], o, w, "WH_Brass", seg=36, caps=False)
        B.lathe([(0.030, 0.0), (0.030, 0.104), (0.036, 0.100), (0.044, 0.094), (0.050, 0.088), (0.052, 0.080)], o, w, "WH_BrassAged", seg=36, caps=False)
        B.disc(o + w * 0.047, u, v, 0.084, dial, seg=40)
        # glass (very light alpha)
        B.disc(o + w * 0.060, u, v, 0.083, "WH_Glass", seg=32)
        B.torus(o + w * 0.058, w, 0.086, 0.006, "WH_BrassBright", major=36, minor=8)
    # lifebuoy on starboard side wall near rear (y=4.68, z=4.03)
    c = Vector((-X_IN + 0.075, 4.70, 4.03)); axis = (1, 0, 0)
    R = 0.165; r = 0.047
    for k in range(8):
        mat = "WH_LifeRed" if k % 2 == 0 else "WH_LifeWhite"
        B.torus(c, axis, R, r, mat, major=10, minor=12, arc=pi / 4 + 0.012, phase=k * pi / 4 - 0.006, squash=1.0)
    # rope grab loops around the ring (4 arcs)
    for k in range(4):
        a = k * pi / 2 + pi / 4
        pts = []
        for t in range(9):
            th = a - 0.42 + 0.84 * t / 8
            pts.append(c + Vector((0.0, cos(th) * (R + r + 0.010), sin(th) * (R + r + 0.010))))
        B.tube(pts, 0.0085, "WH_Rope", seg=7)
    # mount bracket & brass hook
    B.box((-X_IN + 0.026, 4.70, 4.03), (0.052, 0.045, 0.30), "WH_Teak", bevel=0.010, grain="z")
    B.torus((-X_IN + 0.066, 4.70, 4.03 + R + 0.055), (1, 0, 0), 0.026, 0.007, "WH_Brass", major=18, minor=7)
    B.lathe([(0, 0.0), (0, 0.03), (0.01, 0.028), (0.018, 0.018), (0.024, 0.008), (0.028, 0.0)], (-X_IN + 0.062, 4.70, 4.03 + R + 0.055), (1, 0, 0), "WH_BrassAged", seg=14, caps=False)
    # ---- coat hooks + straw hat on port wall rear (y 4.62..4.90, z 4.20) ----
    xw = X_IN - 0.010
    B.box((xw - 0.018, 4.74, 4.22), (0.030, 0.34, 0.070), "WH_Teak", bevel=0.010, grain="y")
    for yy in (4.61, 4.74, 4.87):
        pts = [(xw - 0.030, yy, 4.225), (xw - 0.060, yy, 4.225), (xw - 0.076, yy, 4.205), (xw - 0.070, yy, 4.180), (xw - 0.052, yy, 4.176)]
        B.tube(catmull(pts, 5), 0.0075, "WH_Brass", seg=8)
        B.sphere((xw - 0.052, yy, 4.176), 0.012, "WH_BrassBright", seg_u=12, seg_v=8)
    # conical bamboo hat hanging on the middle hook
    hc = Vector((xw - 0.060, 4.74, 4.115))
    ax = (1, 0, 0)
    B.lathe([(0.0, 0.0), (0.004, 0.020), (0.018, 0.060), (0.045, 0.125), (0.075, 0.195), (0.082, 0.215), (0.080, 0.220), (0.070, 0.213),
             (0.040, 0.140), (0.012, 0.070), (0.0, 0.035)], hc, (-1, 0, 0), "WH_Rope", seg=36, caps=False, uv_k=1.0)
    # hat bands
    B.lathe([(0.0, 0.0), (0.002, 0.018), (0.006, 0.028), (0.012, 0.036)], hc, (-1, 0, 0), "WH_Walnut", seg=24, caps=False)
    for rad, tt in ((0.10, 0.048), (0.20, 0.074)):
        B.torus(hc + Vector((-tt - 0.003, 0, 0)), (1, 0, 0), rad, 0.005, "WH_Branch", major=36, minor=6)
    # scarf / muslin cloth hanging on the third hook (simple folded drape)
    top = Vector((xw - 0.070, 4.87, 4.172))
    rows = 7; cols = 5
    verts = []; faces = []
    for i in range(rows + 1):
        t = i / rows
        for j in range(cols + 1):
            s = j / cols - 0.5
            wdt = 0.10 + 0.10 * t
            x = top.x - 0.028 - 0.032 * sin(t * 2.4) * (0.4 + 0.6 * (1 - abs(s))) - 0.030 * t
            y = top.y + s * wdt * 2 + 0.018 * sin(t * 5.0 + s * 3.0)
            z = top.z - 0.02 - t * 0.46
            verts.append(Vector((x, y, z)))
    for i in range(rows):
        for j in range(cols):
            a = i * (cols + 1) + j
            faces.append([a, a + 1, a + cols + 2, a + cols + 1])
    B.add(verts, faces, "WH_WhiteCloth", [[(j * 0.1, i * 0.1) for (i, j) in f] for f in faces], smooth=True)
