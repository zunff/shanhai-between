"""
wh_cabin_mod.py — modular kit-of-parts assembly of the wheelhouse envelope.
Every reusable piece is its own named mesh object with a natural pivot, parented to the
identity root empty "Wheelhouse".  All geometry is authored in world coordinates and
re-based around each module's pivot at finish time.
"""
from contextlib import contextmanager
from math import pi, sin, cos, radians, sqrt
import random
from mathutils import Vector, Matrix

from wh_cabin import *          # helpers & constants (also brings the legacy builder; overridden below)
from wh_cabin import _frame_matrix
from wh_core import Builder, frame_facing, catmull


@contextmanager
def module(coll, root, name, seed, pivot, out, rot=None):
    b = Builder(name, coll, seed)
    yield b
    ob = b.finish(pivot=pivot, parent=root, rot=rot)
    out.append(ob)


def build_bulkhead_instrument(B, cx_, cz_, dial, yw=Y_B - 0.012, scale=1.0):
    """Brass bulkhead clock / barometer: lathe bezel + dial disc + glass + brass retaining ring."""
    fr = frame_facing((cx_, yw, cz_), (0, -1, 0))
    o, u, v, w = fr
    B.lathe([(0, 0.0), (0, 0.124), (0.010, 0.124), (0.018, 0.118), (0.026, 0.112), (0.034, 0.108), (0.038, 0.100)], o, w, "WH_Brass", seg=40, caps=False)
    B.lathe([(0.030, 0.0), (0.030, 0.104), (0.036, 0.100), (0.044, 0.094), (0.050, 0.088), (0.052, 0.080)], o, w, "WH_BrassAged", seg=40, caps=False)
    B.disc(o + w * 0.047, u, v, 0.084, dial, seg=44)
    B.disc(o + w * 0.060, u, v, 0.083, "WH_Glass", seg=36)
    B.torus(o + w * 0.058, w, 0.086, 0.006, "WH_BrassBright", major=40, minor=8)
    # four little bezel screws
    for k in range(4):
        a = pi / 4 + k * pi / 2
        p = o + w * 0.036 + u * (cos(a) * 0.111) + v * (sin(a) * 0.111)
        B.lathe([(0, 0.0), (0, 0.006), (0.0025, 0.006), (0.0045, 0.003), (0.0055, 0.0)], p, w, "WH_BrassBright", seg=10, caps=False)


def build_bench(B, s):
    """Corner bench along the rear wall. s=+1 port (x>0), s=-1 starboard."""
    x0, x1 = 0.47, 1.37
    xc = s * (x0 + x1) * 0.5
    y0, y1 = 4.58, 4.95
    B.box((xc, (y0 + y1) * 0.5 - 0.02, Z_FLOOR + 0.19), (x1 - x0 - 0.02, y1 - y0 - 0.02, 0.38), "WH_Walnut", bevel=0.014, grain="x")
    for k in (-1, 1):
        B.box((xc + k * 0.20, y0 + 0.02, Z_FLOOR + 0.19), (0.30, 0.024, 0.25), "WH_Mahogany", bevel=0.010, grain="x")
        B.lathe([(0, 0.0), (0, 0.028), (0.008, 0.026), (0.014, 0.018), (0.020, 0.010), (0.026, 0.0)], (xc + k * 0.20, y0 + 0.03, Z_FLOOR + 0.20), (0, -1, 0), "WH_Brass", seg=18, caps=False)
    # seat board + crimson jacquard cushion
    B.box((xc, (y0 + y1) * 0.5 - 0.01, 3.655), (x1 - x0 + 0.02, y1 - y0 + 0.02, 0.050), "WH_Teak", bevel=0.012, grain="x")
    B.box((xc, (y0 + y1) * 0.5 - 0.015, 3.705), (x1 - x0 - 0.035, y1 - y0 - 0.055, 0.070), "WH_CrimsonJacquard", bevel=0.024, grain="x", uv_k=1.5)
    # piping roll at the front edge
    B.tube([(xc - 0.39, y0 + 0.015, 3.700), (xc, y0 + 0.004, 3.700), (xc + 0.39, y0 + 0.015, 3.700)], 0.013, "WH_GoldThread", seg=10)
    for k in range(9):
        xx = xc - 0.37 + k * 0.0925
        B.lathe([(0, 0.0), (0, 0.009), (0.004, 0.009), (0.007, 0.005), (0.008, 0.0)], (xx, y0 + 0.005, 3.675), (0, -1, 0), "WH_Brass", seg=10, caps=False)
    if s > 0:
        B.box((xc - 0.30, 4.82, 3.80), (0.34, 0.24, 0.105), "WH_LeatherBrown", bevel=0.042, rot=(18, 0, -10), grain="x", uv_k=1.8)
        B.box((xc + 0.31, 4.80, 3.795), (0.23, 0.22, 0.10), "WH_Brocade", bevel=0.040, rot=(24, 8, 14), grain="x", uv_k=1.4)
    else:
        B.box((xc + 0.30, 4.82, 3.80), (0.32, 0.24, 0.105), "WH_LeatherBrown", bevel=0.042, rot=(20, 0, 8), grain="x", uv_k=1.8)
        for k, (m, zz) in enumerate((("WH_Mustard", 3.765), ("WH_Teak", 3.797), ("WH_Mustard", 3.827))):
            B.box((xc - 0.30, 4.76, zz), (0.26 - k * 0.012, 0.28 - k * 0.02, 0.036), m, bevel=0.012, rot=(0, 0, 5), grain="x", uv_k=0.9)


def build_cabin(coll, root):
    objs = []
    # ================================================================ shell =====
    with module(coll, root, "WH_Shell_Front", 11, (0, (Y_F + Y_FO) * 0.5, (Z_BOT + 4.62) * 0.5), objs) as B:
        B.box((0, (Y_F + Y_FO) * 0.5, (Z_BOT + WIN_Z0) * 0.5), (X_OUT * 2, Y_F - Y_FO, WIN_Z0 - Z_BOT), "WH_Walnut", grain="x")
        B.box((0, (Y_F + Y_FO) * 0.5, (WIN_Z1 + 4.62) * 0.5), (X_OUT * 2, Y_F - Y_FO, 4.62 - WIN_Z1), "WH_Walnut", grain="x")
        for (xa, xb) in ((-1.50, -1.26), (1.26, 1.50), (-0.52, -0.45), (0.45, 0.52)):
            B.box(((xa + xb) * 0.5, (Y_F + Y_FO) * 0.5, (WIN_Z0 + WIN_Z1) * 0.5), (xb - xa, Y_F - Y_FO, WIN_Z1 - WIN_Z0), "WH_Teak", grain="z")
    for s, nm in ((1, "L"), (-1, "R")):
        with module(coll, root, "WH_Shell_Side_" + nm, 12, (s * (X_IN + X_OUT) * 0.5, 3.65, (Z_BOT + 4.62) * 0.5), objs) as B:
            x = s * (X_IN + X_OUT) * 0.5
            B.box((x, (Y_F + Y_B) * 0.5, (Z_BOT + WIN_Z0) * 0.5), (X_OUT - X_IN, Y_B - Y_F, WIN_Z0 - Z_BOT), "WH_Walnut", grain="y")
            B.box((x, (Y_F + Y_B) * 0.5, (WIN_Z1 + 4.62) * 0.5), (X_OUT - X_IN, Y_B - Y_F, 4.62 - WIN_Z1), "WH_Walnut", grain="y")
            for (ya, yb) in ((Y_F - 0.02, SIDE_PANES[0][0]), (SIDE_PANES[0][1], SIDE_PANES[1][0]), (SIDE_PANES[1][1], Y_B + 0.02)):
                B.box((x, (ya + yb) * 0.5, (WIN_Z0 + WIN_Z1) * 0.5), (X_OUT - X_IN, yb - ya, WIN_Z1 - WIN_Z0), "WH_Teak", grain="z")
    with module(coll, root, "WH_Shell_Rear", 13, (0, (Y_B + Y_BO) * 0.5, (Z_BOT + 4.62) * 0.5), objs) as B:
        xr = (Y_B + Y_BO) * 0.5; tw = Y_BO - Y_B
        B.box((0, xr, (Z_BOT + 3.22) * 0.5), (X_OUT * 2, tw, 3.22 - Z_BOT), "WH_Walnut", grain="x")
        B.box((0, xr, (4.24 + 4.62) * 0.5), (X_OUT * 2, tw, 4.62 - 4.24), "WH_Walnut", grain="x")
        for s in (-1, 1):
            B.box((s * 0.48, xr, (Z_BOT + 4.62) * 0.5), (0.16, tw, 4.62 - Z_BOT), "WH_Walnut", grain="z")
            B.box((s * 1.37, xr, (Z_BOT + 4.62) * 0.5), (0.26, tw, 4.62 - Z_BOT), "WH_Walnut", grain="z")
            B.box((s * 0.91, xr, (Z_BOT + 3.94) * 0.5), (0.66, tw, 3.94 - Z_BOT), "WH_Walnut", grain="x")
            B.box((s * 0.91, xr, (4.42 + 4.62) * 0.5), (0.66, tw, 4.62 - 4.42), "WH_Walnut", grain="x")
    with module(coll, root, "WH_Floor_Slab", 14, (0, (Y_FO + Y_BO) * 0.5, Z_BOT + 0.04), objs) as B:
        B.box((0, (Y_FO + Y_BO) * 0.5, Z_BOT + 0.04), (X_OUT * 2, Y_BO - Y_FO, 0.08), "WH_Walnut", grain="y")
    with module(coll, root, "WH_Roof_Slab", 15, (0, (Y_FO + Y_BO) * 0.5, Z_TOP - 0.04), objs) as B:
        B.box((0, (Y_FO + Y_BO) * 0.5, Z_TOP - 0.04), (X_OUT * 2, Y_BO - Y_FO, 0.08), "WH_Walnut", grain="y")

    # ================================================================ sills =====
    with module(coll, root, "WH_Sill_Front", 20, (0, Y_F + 0.07, SILL_Z1), objs) as B:
        B.box((0, Y_F + 0.072, (SILL_Z0 + SILL_Z1) * 0.5), (2.80, 0.142, SILL_Z1 - SILL_Z0), "WH_Teak", bevel=0.012, grain="x", uv_k=0.60)
        B.box((0, Y_F + 0.147, SILL_Z0 + 0.014), (2.80, 0.018, 0.020), "WH_Walnut", bevel=0.005, grain="x")
        for s in (-1, 1):
            B.box((s * 1.385, Y_F + 0.072, (SILL_Z0 + SILL_Z1) * 0.5 + 0.001), (0.026, 0.148, 0.030), "WH_Brass", bevel=0.006)
    for s, nm in ((1, "L"), (-1, "R")):
        with module(coll, root, "WH_Sill_Side_" + nm, 21, (s * (X_IN - 0.07), 3.60, SILL_Z1), objs) as B:
            B.box((s * (X_IN - 0.07), 3.60, (SILL_Z0 + SILL_Z1) * 0.5), (0.140, 2.52, SILL_Z1 - SILL_Z0), "WH_Teak", bevel=0.012, grain="y", uv_k=0.60)
            B.box((s * (X_IN - 0.148), 3.60, SILL_Z0 + 0.014), (0.018, 2.52, 0.020), "WH_Walnut", bevel=0.005, grain="y")

    # ============================================================ pilasters =====
    br = [(0.0, 0.0), (0.215, 0.0), (0.236, -0.022), (0.232, -0.042), (0.212, -0.052), (0.170, -0.058),
          (0.138, -0.080), (0.115, -0.114), (0.096, -0.150), (0.078, -0.166), (0.068, -0.196), (0.050, -0.212),
          (0.036, -0.240), (0.018, -0.262), (0.0, -0.272)]
    for s, nm in ((1, "L"), (-1, "R")):
        with module(coll, root, "WH_Pilaster_Front_" + nm, 25 + s, (s * 1.392, Y_F + 0.040, Z_FLOOR), objs) as B:
            B.box((s * 1.365, Y_F + 0.030, (Z_FLOOR + 4.47) * 0.5), (0.105, 0.060, 4.47 - Z_FLOOR), "WH_Walnut", bevel=0.010, grain="z")
            B.lathe([(Z_FLOOR, 0.0), (Z_FLOOR, 0.060), (Z_FLOOR + 0.02, 0.064), (Z_FLOOR + 0.06, 0.058), (Z_FLOOR + 0.10, 0.050),
                     (Z_FLOOR + 0.16, 0.052), (Z_FLOOR + 0.20, 0.044), (Z_FLOOR + 0.26, 0.042), (4.10, 0.040), (4.20, 0.045),
                     (4.24, 0.052), (4.28, 0.048), (4.30, 0.058), (4.34, 0.064), (4.38, 0.070), (4.38, 0.0)],
                    (s * 1.392, Y_F + 0.040, 0.0), (0, 0, 1), "WH_Teak", seg=20, caps=True, uv_k=0.60)
            for zz, rr in ((Z_FLOOR + 0.135, 0.055), (4.215, 0.053)):
                B.torus((s * 1.392, Y_F + 0.040, zz), (0, 0, 1), rr, 0.008, "WH_Brass", major=24, minor=8)
            if s > 0:
                fr = frame_facing((1.300, Y_F + 0.004, 4.462), (0, 1, 0)); poly = [(px_, py_) for (px_, py_) in br]
            else:
                fr = frame_facing((-1.300, Y_F + 0.004, 4.462), (0, 1, 0)); poly = [(-px_, py_) for (px_, py_) in br]
            B.extrude(poly, fr, 0.060, "WH_Walnut")
            B.sphere((s * (1.300 - 0.088), Y_F + 0.066, 4.462 - 0.118), 0.016, "WH_Brass", seg_u=14, seg_v=8)
            B.torus((s * (1.300 - 0.088), Y_F + 0.062, 4.462 - 0.118), (0, 1, 0), 0.024, 0.005, "WH_BrassAged", major=18, minor=6)
            # corbel scroll volute under the bracket tip
            B.lathe([(0.0, 0.0), (0.0, 0.030), (0.006, 0.032), (0.011, 0.024), (0.015, 0.012), (0.017, 0.0)], (s * (1.300 - 0.036), Y_F + 0.035, 4.462 - 0.220), (0, 1, 0), "WH_BrassAged", seg=18, caps=True)

    # ============================================================== cornices ====
    with module(coll, root, "WH_Cornice_Front", 30, (0, Y_F + 0.085, 4.51), objs) as B:
        B.box((0, Y_F + 0.045, 4.492), (2.88, 0.090, 0.068), "WH_Teak", bevel=0.012, grain="x")
        B.box((0, Y_F + 0.072, 4.520), (2.88, 0.144, 0.036), "WH_Teak", bevel=0.010, grain="x")
        B.box((0, Y_F + 0.090, 4.545), (2.88, 0.180, 0.026), "WH_Walnut", bevel=0.008, grain="x")
        n_d = 41
        for i in range(n_d):
            xx = -1.40 + i * (2.80 / (n_d - 1))
            B.box((xx, Y_F + 0.118, 4.503), (0.022, 0.016, 0.020), "WH_Brass", bevel=0.004)
        B.box((0, Y_F + 0.118, 4.514), (2.82, 0.012, 0.006), "WH_BrassAged", bevel=0.002, grain="x")
    for s, nm in ((1, "L"), (-1, "R")):
        with module(coll, root, "WH_Cornice_Side_" + nm, 31, (s * (X_IN - 0.06), 3.635, 4.51), objs) as B:
            B.box((s * (X_IN - 0.045), 3.635, 4.505), (0.090, 2.66, 0.094), "WH_Teak", bevel=0.012, grain="y")
            B.box((s * (X_IN - 0.072), 3.635, 4.535), (0.144, 2.66, 0.034), "WH_Teak", bevel=0.009, grain="y")
            B.box((s * (X_IN - 0.032), 3.635, (Z_FLOOR + 4.46) * 0.5), (0.062, 0.085, 4.46 - Z_FLOOR), "WH_Walnut", bevel=0.010, grain="z")
            B.box((s * (X_IN - 0.030), 4.95, (Z_FLOOR + 4.46) * 0.5), (0.066, 0.075, 4.46 - Z_FLOOR), "WH_Walnut", bevel=0.010, grain="z")
    with module(coll, root, "WH_Cornice_Rear", 32, (0, Y_B - 0.06, 4.51), objs) as B:
        B.box((0, Y_B - 0.045, 4.505), (2.88, 0.090, 0.094), "WH_Teak", bevel=0.012, grain="x")
        B.box((0, Y_B - 0.072, 4.535), (2.88, 0.144, 0.034), "WH_Teak", bevel=0.009, grain="x")

    # ============================================================== windows =====
    wnames = ("L", "C", "R")
    for i, (xa, xb) in enumerate(FRONT_PANES):
        with module(coll, root, "WH_Window_Front_" + wnames[i], 40 + i, ((xa + xb) * 0.5, Y_F + 0.03, WIN_Z0), objs) as B:
            window_casing_front(B, xa, xb, y=Y_F, seed=31 + i)
    for s, sn in ((1, "L"), (-1, "R")):
        for i, (ya, yb) in enumerate(SIDE_PANES):
            with module(coll, root, "WH_Window_Side_%s%d" % (sn, i + 1), 50 + i + (0 if s > 0 else 5), (s * (X_IN - 0.03), (ya + yb) * 0.5, WIN_Z0), objs) as B:
                window_casing_side(B, s, ya, yb, s * X_IN, -s, seed=41 + i + (0 if s > 0 else 5))
    for s, sn in ((-1, "L"), (1, "R")):
        with module(coll, root, "WH_Window_Rear_" + sn, 60 + s, (s * 0.91, Y_B - 0.03, 3.94), objs) as B:
            window_casing_front(B, s * 0.91 - 0.33, s * 0.91 + 0.33, y=Y_B, z0=3.94, z1=4.42, seed=55 + s)
    # latches (separate reusable brass hardware modules)
    with module(coll, root, "WH_Latch_Front_L", 65, (0.485, Y_F + 0.004, 4.02), objs) as B:
        window_latch(B, frame_facing((0.485, Y_F + 0.004, 4.02), (0, 1, 0)), flip=1.0)
    with module(coll, root, "WH_Latch_Front_R", 66, (-0.485, Y_F + 0.004, 4.02), objs) as B:
        window_latch(B, frame_facing((-0.485, Y_F + 0.004, 4.02), (0, 1, 0)), flip=1.0)
    for s, sn in ((1, "L"), (-1, "R")):
        with module(coll, root, "WH_Latch_Side_" + sn, 67, (s * (X_IN - 0.002), 3.61, 4.02), objs) as B:
            window_latch(B, frame_facing((s * (X_IN - 0.002), 3.61, 4.02), (-s, 0, 0)), flip=1.0)

    # ============================================================= wainscot =====
    with module(coll, root, "WH_Wainscot_Front", 70, (-1.44, Y_F + 0.02, Z_FLOOR), objs) as B:
        wainscot(B, (-1.44, Y_F + 0.004, 0), (1, 0, 0), (0, 1, 0), 2.88, z_top=3.63, n_panels=5, seed=25)
    for s, nm in ((1, "L"), (-1, "R")):
        with module(coll, root, "WH_Wainscot_" + nm, 71, (s * X_IN, 2.46, Z_FLOOR), objs) as B:
            wainscot(B, (s * X_IN, 2.46, 0), (0, 1, 0), (-s, 0, 0), 2.48, z_top=3.63, n_panels=4, seed=21 if s > 0 else 22)
    with module(coll, root, "WH_Wainscot_Rear_L", 72, (-1.42, Y_B - 0.016, Z_FLOOR), objs) as B:
        wainscot(B, (-X_IN + 0.02, Y_B - 0.016, 0), (1, 0, 0), (0, -1, 0), 1.02, z_top=3.63, n_panels=2, seed=23)
    with module(coll, root, "WH_Wainscot_Rear_R", 73, (0.42, Y_B - 0.016, Z_FLOOR), objs) as B:
        wainscot(B, (0.42, Y_B - 0.016, 0), (1, 0, 0), (0, -1, 0), 1.02, z_top=3.63, n_panels=2, seed=24)
    with module(coll, root, "WH_WallPanels_Rear", 74, (0, Y_B - 0.03, 3.78), objs) as B:
        fabric_panel(B, (-1.42, Y_B - 0.008, 3.652), (1, 0, 0), (0, 0, 1), (0, -1, 0), 0.47, 0.255)
        fabric_panel(B, (-0.91, Y_B - 0.008, 3.652), (1, 0, 0), (0, 0, 1), (0, -1, 0), 0.47, 0.255)
        fabric_panel(B, (0.48, Y_B - 0.008, 3.652), (1, 0, 0), (0, 0, 1), (0, -1, 0), 0.46, 0.255)
        fabric_panel(B, (0.96, Y_B - 0.008, 3.652), (1, 0, 0), (0, 0, 1), (0, -1, 0), 0.46, 0.255)
        B.box((0, Y_B - 0.032, 3.922), (2.84, 0.064, 0.030), "WH_Teak", bevel=0.008, grain="x")

    # ============================================================= ship's bell ==
    with module(coll, root, "WH_Bell_Port", 80, (1.360, Y_F + 0.002, 4.155), objs) as B:
        build_bell(B)

    # ================================================================ floor =====
    with module(coll, root, "WH_Floor_Planks", 90, (0, 3.67, Z_FLOOR + 0.012), objs) as B:
        x0 = -1.42; n_pl = 26; pw = 2.84 / n_pl
        rng = random.Random(77)
        for i in range(n_pl):
            cx = x0 + (i + 0.5) * pw
            joints = sorted([rng.uniform(-0.5, 0.5) for _ in range(2)])
            cuts = [2.37] + [3.67 + j for j in joints] + [4.97]
            for k in range(len(cuts) - 1):
                ya, yb = cuts[k] + 0.003, cuts[k + 1] - 0.003
                B.box((cx + rng.uniform(-0.001, 0.001), (ya + yb) * 0.5, Z_FLOOR + 0.003), (pw - 0.004, yb - ya, 0.018), "WH_FloorWood", bevel=0.004, grain="y", uv_k=0.55)
    with module(coll, root, "WH_Floor_BrassStrips", 91, (0, 3.62, Z_FLOOR + 0.02), objs) as B:
        for yy in (3.04, 4.20):
            B.box((0, yy, Z_FLOOR + 0.018), (2.80, 0.028, 0.006), "WH_BrassAged", bevel=0.002, grain="x")
            for k in range(12):
                xx = -1.28 + k * (2.56 / 11)
                B.lathe([(0, 0.0), (0, 0.0055), (0.002, 0.006), (0.0032, 0.003), (0.004, 0.0)], (xx, yy, Z_FLOOR + 0.021), (0, 0, 1), "WH_Brass", seg=10, caps=False)
    with module(coll, root, "WH_Carpet_Runner", 92, (0, 3.91, Z_FLOOR + 0.02), objs) as B:
        cy0, cy1 = 3.12, 4.70; ch = cy1 - cy0; cw = 0.84
        B.box((0, (cy0 + cy1) * 0.5, Z_FLOOR + 0.018 + 0.006), (cw, ch, 0.012), "WH_LeatherRed", bevel=0.004, grain="y")
        segs = 5
        for k in range(segs):
            ya = cy0 + ch * k / segs; yb2 = ya + ch / segs
            B.panel((-cw * 0.5 + 0.010, ya, Z_FLOOR + 0.0308), (1, 0, 0), (0, 1, 0), "WH_Carpet", w=cw - 0.020, h=yb2 - ya + 0.002, uv_rect=(0.01, k / segs, 0.99, (k + 1) / segs))
        for ye in (cy0 - 0.004, cy1 + 0.004):
            for k in range(40):
                xx = -cw * 0.5 + 0.02 + k * ((cw - 0.04) / 39)
                B.box((xx, ye + (0.012 if ye < 4 else -0.012), Z_FLOOR + 0.025), (0.010, 0.030, 0.006), "WH_GoldThread", bevel=0.002)

    # =============================================================== ceiling ====
    with module(coll, root, "WH_Ceiling_Beams", 100, (0, 3.65, 4.54), objs) as B:
        for x in BEAM_X:
            B.box((x, (Y_F + Y_B) * 0.5, (BEAM_Z0 + 4.61) * 0.5), (BEAM_XW, Y_B - Y_F + 0.02, 4.61 - BEAM_Z0), "WH_Teak", bevel=0.010, grain="y")
            for sx in (-1, 1):
                B.box((x + sx * (BEAM_XW * 0.5 + 0.006), (Y_F + Y_B) * 0.5, BEAM_Z0 + 0.014), (0.016, Y_B - Y_F, 0.024), "WH_Walnut", bevel=0.005, grain="y")
            for i in range(9):
                yy = 2.50 + i * 0.30
                if abs(x) < 1e-6 and abs(yy - 3.70) < 1e-6:
                    continue   # omit the stud that sits exactly on the top frame edge of the first-person view
                B.lathe([(0, 0.0), (0, 0.016), (0.006, 0.016), (0.010, 0.011), (0.011, 0.004), (0.012, 0.0)], (x, yy, BEAM_Z0), (0, 0, -1), "WH_Brass", seg=14, caps=False)
        for y in BEAM_Y:
            B.box((0, y, (BEAM_Z0 + 4.61) * 0.5), (2.88, BEAM_YW, 4.61 - BEAM_Z0), "WH_Teak", bevel=0.010, grain="x")
            for sy in (-1, 1):
                B.box((0, y + sy * (BEAM_YW * 0.5 + 0.006), BEAM_Z0 + 0.014), (2.88, 0.016, 0.024), "WH_Walnut", bevel=0.005, grain="x")
        for x in BEAM_X:
            for y in BEAM_Y:
                B.lathe([(0, 0.0), (0, 0.048), (0.008, 0.044), (0.012, 0.034), (0.018, 0.026), (0.024, 0.020), (0.030, 0.010), (0.034, 0.0)], (x, y, BEAM_Z0), (0, 0, -1), "WH_Brass", seg=20, caps=False)
                B.torus((x, y, BEAM_Z0 - 0.002), (0, 0, 1), 0.052, 0.006, "WH_BrassAged", major=24, minor=8)
    with module(coll, root, "WH_Ceiling_Coffers", 101, (0, 3.65, Z_CEIL), objs) as B:
        for xi, (xa, xb) in enumerate(X_CELLS):
            for yi, (ya, yb) in enumerate(Y_CELLS):
                uvs = [(0, 0), (xb - xa, 0), (xb - xa, yb - ya), (0, yb - ya)]
                B.quad((xa, yb, 4.556), (xb, yb, 4.556), (xb, ya, 4.556), (xa, ya, 4.556), "WH_Brocade", uvs=uvs)
                fw = 0.034; zc = 4.540; hh = 0.036
                for yy in (ya + fw * 0.5, yb - fw * 0.5):
                    B.box(((xa + xb) * 0.5, yy, zc), (xb - xa, fw, hh), "WH_Teak", bevel=0.007, grain="x")
                for xx in (xa + fw * 0.5, xb - fw * 0.5):
                    B.box((xx, (ya + yb) * 0.5, zc - 0.002), (fw, yb - ya - 2 * fw + 0.01, hh - 0.004), "WH_Teak", bevel=0.007, grain="y")
                gi = 0.012
                for yy in (ya + fw + gi * 0.5, yb - fw - gi * 0.5):
                    B.box(((xa + xb) * 0.5, yy, 4.528), (xb - xa - 2 * fw - 0.02, gi, 0.008), "WH_BrassAged", bevel=0.002, grain="x")
                for xx in (xa + fw + gi * 0.5, xb - fw - gi * 0.5):
                    B.box((xx, (ya + yb) * 0.5, 4.528), (gi, yb - ya - 2 * fw - 0.02, 0.008), "WH_BrassAged", bevel=0.002, grain="y")
                mx = (xa + xb) * 0.5; my = (ya + yb) * 0.5
                B.lathe([(0, 0.0), (0, 0.040), (0.006, 0.036), (0.010, 0.028), (0.015, 0.022), (0.020, 0.018), (0.024, 0.009), (0.028, 0.0)], (mx, my, 4.556), (0, 0, -1), "WH_BrassAged", seg=20, caps=False)
                B.torus((mx, my, 4.555), (0, 0, 1), 0.050, 0.0065, "WH_Brass", major=24, minor=8)
                for k in range(8):
                    a = k * pi / 4
                    B.sphere((mx + cos(a) * 0.034, my + sin(a) * 0.034, 4.531), (0.010, 0.010, 0.006), "WH_Brass", seg_u=10, seg_v=6)
    for (lx, ly, nm) in ((0.43, 2.62, "FL"), (-0.43, 2.62, "FR"), (0.43, 4.36, "RL"), (-0.43, 4.36, "RR")):
        with module(coll, root, "WH_Lamp_Ceiling_" + nm, 102, (lx, ly, 4.560), objs) as B:
            ceiling_lamp(B, lx, ly, 4.560)
    with module(coll, root, "WH_Ceiling_LanternHook", 103, (-1.085, 2.72, 4.560), objs) as B:
        lx, ly = -1.085, 2.72
        B.lathe([(0, 0.0), (0, 0.052), (0.008, 0.050), (0.014, 0.036), (0.022, 0.026), (0.030, 0.012), (0.036, 0.0)], (lx, ly, 4.556), (0, 0, -1), "WH_Brass", seg=24, caps=False)
        B.torus((lx, ly, 4.532), (0, 0, 1), 0.034, 0.007, "WH_BrassBright", major=24, minor=8)
        for k in range(5):
            zc2 = 4.520 - k * 0.030
            axis = (1, 0, 0) if k % 2 == 0 else (0, 1, 0)
            B.torus((lx, ly, zc2), axis, 0.019, 0.0048, "WH_BrassAged", major=16, minor=6, squash=0.55)
        B.torus((lx, ly, 4.378), (0, 1, 0), 0.018, 0.005, "WH_BrassBright", major=16, minor=6)

    # ================================================================ rear ======
    with module(coll, root, "WH_Door_Casing", 110, (0, Y_B - 0.02, Z_FLOOR), objs) as B:
        build_door_casing(B)
    with module(coll, root, "WH_Door_Leaf", 111, (-0.38, Y_B - 0.012, 3.235), objs) as B:
        build_door_leaf(B)
    with module(coll, root, "WH_Door_Plaque", 112, (0, Y_B - 0.05, 4.395), objs) as B:
        build_door_plaque(B)
    with module(coll, root, "WH_Bench_Port", 113, (0.92, 4.76, Z_FLOOR), objs) as B:
        build_bench(B, 1)
    with module(coll, root, "WH_Bench_Starboard", 114, (-0.92, 4.76, Z_FLOOR), objs) as B:
        build_bench(B, -1)
    with module(coll, root, "WH_Clock_Bulkhead", 115, (0.91, Y_B - 0.012, 3.787), objs) as B:
        build_bulkhead_instrument(B, 0.91, 3.787, "WH_DialClock")
    with module(coll, root, "WH_Barometer_Bulkhead", 116, (-0.91, Y_B - 0.012, 3.787), objs) as B:
        build_bulkhead_instrument(B, -0.91, 3.787, "WH_DialGauge")
    with module(coll, root, "WH_Lifebuoy", 117, (-X_IN + 0.075, 4.70, 4.03), objs) as B:
        build_lifebuoy(B)
    with module(coll, root, "WH_CoatRack_Port", 118, (X_IN - 0.010, 4.74, 4.22), objs) as B:
        build_coat_rack(B)
    return objs


def build_door_casing(B):
    yb = Y_B - 0.006
    for s in (-1, 1):
        B.box((s * 0.425, yb - 0.020, (3.20 + 4.25) * 0.5), (0.070, 0.070, 4.25 - 3.20), "WH_Teak", bevel=0.012, grain="z")
        B.box((s * 0.393, yb - 0.036, (3.22 + 4.24) * 0.5), (0.020, 0.030, 4.22 - 3.24), "WH_Walnut", bevel=0.005, grain="z")
    B.box((0, yb - 0.022, 4.262), (0.97, 0.082, 0.078), "WH_Teak", bevel=0.014, grain="x")
    B.box((0, yb - 0.038, 4.303), (0.86, 0.056, 0.030), "WH_Walnut", bevel=0.008, grain="x")
    poly = [(0.0, 0.0), (0.10, 0.0), (0.105, -0.018), (0.086, -0.032), (0.064, -0.042), (0.050, -0.062), (0.034, -0.072), (0.022, -0.094), (0.0, -0.108)]
    for s in (-1, 1):
        if s > 0:
            fr = frame_facing((-0.385, yb - 0.045, 4.255), (0, -1, 0)); B.extrude([(px_, py_) for (px_, py_) in poly], fr, 0.052, "WH_Walnut")
        else:
            fr = frame_facing((0.385, yb - 0.045, 4.255), (0, -1, 0)); B.extrude([(-px_, py_) for (px_, py_) in poly], fr, 0.052, "WH_Walnut")
    B.box((0, yb - 0.030, Z_FLOOR + 0.008), (0.84, 0.12, 0.022), "WH_BrassAged", bevel=0.006, grain="x")


def build_door_leaf(B):
    """Panelled mahogany door leaf with brass kick plate, lever handle, keyhole escutcheon and ring knocker."""
    yb = Y_B - 0.006
    zl0, zl1 = 3.235, 4.225
    yl = yb - 0.006
    B.box((0, yl + 0.018, (zl0 + zl1) * 0.5), (0.76, 0.040, zl1 - zl0), "WH_MahoganyMatte", bevel=0.008, grain="z", uv_k=0.66)
    for s in (-1, 1):
        B.box((s * 0.345, yl - 0.008, (zl0 + zl1) * 0.5), (0.070, 0.024, zl1 - zl0 - 0.01), "WH_Mahogany", bevel=0.008, grain="z")
    B.box((0, yl - 0.008, 3.325), (0.76, 0.024, 0.13), "WH_Mahogany", bevel=0.008, grain="x")
    B.box((0, yl - 0.008, 4.175), (0.76, 0.024, 0.10), "WH_Mahogany", bevel=0.008, grain="x")
    B.box((0, yl - 0.010, 3.90), (0.76, 0.026, 0.085), "WH_Mahogany", bevel=0.008, grain="x")
    B.box((0, yl - 0.008, 3.63), (0.045, 0.024, 0.46), "WH_Mahogany", bevel=0.007, grain="z")
    B.box((0, yl - 0.008, 4.035), (0.045, 0.024, 0.185), "WH_Mahogany", bevel=0.007, grain="z")
    for s in (-1, 1):
        px = s * 0.168
        B.box((px, yl - 0.010, 3.63), (0.278, 0.022, 0.44), "WH_Walnut", bevel=0.016, grain="z")
        B.box((px, yl - 0.022, 3.63), (0.204, 0.012, 0.36), "WH_Mahogany", bevel=0.010, grain="z")
        B.box((px, yl - 0.010, 4.034), (0.278, 0.022, 0.172), "WH_Walnut", bevel=0.016, grain="z")
        B.box((px, yl - 0.022, 4.034), (0.204, 0.012, 0.108), "WH_Mahogany", bevel=0.010, grain="z")
        B.lathe([(0, 0.0), (0, 0.036), (0.006, 0.032), (0.010, 0.022), (0.016, 0.014), (0.022, 0.008), (0.026, 0.0)], (px, yl - 0.028, 4.034), (0, -1, 0), "WH_Brass", seg=20, caps=False)
        B.torus((px, yl - 0.029, 4.034), (0, 1, 0), 0.043, 0.0055, "WH_BrassAged", major=22, minor=7)
        for cs in (-1, 1):
            B.box((px + cs * 0.088, yl - 0.030, 3.63 + cs * 0.166), (0.028, 0.008, 0.028), "WH_Brass", bevel=0.005, rot=(0, 45, 0))
    B.box((0, yl - 0.023, 3.315), (0.58, 0.010, 0.085), "WH_BrassAged", bevel=0.004, grain="x")
    for k in range(6):
        B.lathe([(0, 0), (0, 0.008), (0.004, 0.008), (0.006, 0.004), (0.007, 0)], (-0.25 + k * 0.10, yl - 0.028, 3.338), (0, -1, 0), "WH_BrassBright", seg=10, caps=False)
    hz = 3.86
    B.box((0.27, yl - 0.032, hz + 0.03), (0.046, 0.014, 0.20), "WH_Brass", bevel=0.006, grain="z")
    B.box((0.27, yl - 0.040, hz + 0.03), (0.028, 0.008, 0.165), "WH_BrassAged", bevel=0.004)
    B.lathe([(0, 0.0), (0, 0.020), (0.012, 0.022), (0.022, 0.018), (0.030, 0.012), (0.036, 0.0)], (0.27, yl - 0.038, hz + 0.075), (0, -1, 0), "WH_BrassBright", seg=18, caps=False)
    pts = [(0.27, yl - 0.076, hz + 0.075), (0.245, yl - 0.086, hz + 0.070), (0.205, yl - 0.088, hz + 0.058),
           (0.160, yl - 0.088, hz + 0.040), (0.115, yl - 0.086, hz + 0.028), (0.085, yl - 0.084, hz + 0.024)]
    B.tube(catmull(pts, 6), 0.0125, "WH_BrassBright", seg=12)
    B.sphere(pts[-1], 0.018, "WH_BrassBright", seg_u=16, seg_v=10)
    B.lathe([(0, 0.0), (0, 0.026), (0.006, 0.024), (0.012, 0.016), (0.016, 0.008), (0.018, 0.0)], (0.27, yl - 0.024, hz - 0.04), (0, -1, 0), "WH_Brass", seg=18, caps=False)
    B.box((0.27, yl - 0.044, hz - 0.04), (0.008, 0.006, 0.024), "WH_Soot", bevel=0.003)
    kz = 4.035
    B.lathe([(0, 0.0), (0, 0.056), (0.008, 0.054), (0.014, 0.040), (0.020, 0.032), (0.028, 0.026), (0.034, 0.016), (0.040, 0.008), (0.044, 0.0)], (0, yl - 0.026, kz), (0, -1, 0), "WH_Brass", seg=24, caps=False)
    B.torus((0, yl - 0.090, kz - 0.078), (0, 1, 0), 0.046, 0.0085, "WH_BrassBright", major=36, minor=10)
    B.torus((0, yl - 0.070, kz - 0.030), (1, 0, 0), 0.016, 0.006, "WH_Brass", major=18, minor=7)


def build_door_plaque(B):
    """Carved '枫桥号' name plaque hung above the rear door, tucked under the rear tie beam."""
    pw, ph = 0.600, 0.182
    center = Vector((0.0, Y_B - 0.090, 4.360))
    fr = frame_facing(center, (0, -1.0, 0.12))
    o, u, v, w = fr
    Mb = _frame_matrix(u, v, w)
    # mahogany board with moulded edge
    B.box(o - w * 0.022, (pw + 0.036, ph + 0.030, 0.036), "WH_Mahogany", bevel=0.011, rot=Mb, grain="x")
    # brass inlay frame
    B.box(o - w * 0.006, (pw + 0.004, ph - 0.006, 0.012), "WH_BrassAged", bevel=0.004, rot=Mb, grain="x")
    # printed / gilded face
    B.panel(o + w * 0.002 - u * (pw * 0.5) - v * (ph * 0.5), u, v, "WH_PlaqueFengqiao", w=pw, h=ph)
    # little brass rosettes at the board corners
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = o + w * 0.002 + u * (pw * 0.5 + 0.011) + v * (ph * 0.5 + 0.008)
            B.lathe([(0, 0.0), (0, 0.010), (0.005, 0.010), (0.008, 0.005), (0.010, 0.0)], p, w, "WH_Brass", seg=12, caps=False)
    # two small brass hanging loops on top
    for sx in (-1, 1):
        p = o + w * 0.002 + u * (sx * 0.20) + v * (ph * 0.5 + 0.014)
        B.torus(p, w, 0.013, 0.004, "WH_Brass", major=16, minor=6)


def build_lifebuoy(B):
    c = Vector((-X_IN + 0.075, 4.70, 4.03)); axis = (1, 0, 0)
    R = 0.165; r = 0.047
    for k in range(8):
        mat = "WH_LifeRed" if k % 2 == 0 else "WH_LifeWhite"
        B.torus(c, axis, R, r, mat, major=10, minor=12, arc=pi / 4 + 0.012, phase=k * pi / 4 - 0.006, squash=1.0)
    for k in range(4):
        a = k * pi / 2 + pi / 4
        pts = []
        for t in range(9):
            th = a - 0.42 + 0.84 * t / 8
            pts.append(c + Vector((0.0, cos(th) * (R + r + 0.010), sin(th) * (R + r + 0.010))))
        B.tube(pts, 0.0085, "WH_Rope", seg=7)
    B.box((-X_IN + 0.026, 4.70, 4.03), (0.052, 0.045, 0.30), "WH_Teak", bevel=0.010, grain="z")
    B.torus((-X_IN + 0.066, 4.70, 4.03 + R + 0.055), (1, 0, 0), 0.026, 0.007, "WH_Brass", major=18, minor=7)
    B.lathe([(0, 0.0), (0, 0.03), (0.01, 0.028), (0.018, 0.018), (0.024, 0.008), (0.028, 0.0)], (-X_IN + 0.062, 4.70, 4.03 + R + 0.055), (1, 0, 0), "WH_BrassAged", seg=14, caps=False)
    # stencil name plate on the top of the ring
    B.box((-X_IN + 0.122, 4.70, 4.03 + R + 0.049), (0.012, 0.10, 0.042), "WH_Enamel", bevel=0.006)
    B.box((-X_IN + 0.129, 4.70, 4.03 + R + 0.049), (0.004, 0.074, 0.012), "WH_EnamelBlue", bevel=0.002)


def build_coat_rack(B):
    xw = X_IN - 0.010
    B.box((xw - 0.018, 4.74, 4.22), (0.030, 0.34, 0.070), "WH_Teak", bevel=0.010, grain="y")
    B.box((xw - 0.036, 4.74, 4.252), (0.012, 0.30, 0.014), "WH_BrassAged", bevel=0.003, grain="y")
    for yy in (4.61, 4.74, 4.87):
        pts = [(xw - 0.030, yy, 4.225), (xw - 0.060, yy, 4.225), (xw - 0.076, yy, 4.205), (xw - 0.070, yy, 4.180), (xw - 0.052, yy, 4.176)]
        B.tube(catmull(pts, 5), 0.0075, "WH_Brass", seg=8)
        B.sphere((xw - 0.052, yy, 4.176), 0.012, "WH_BrassBright", seg_u=12, seg_v=8)
    # woven conical bamboo hat (斗笠) on the middle hook
    hc = Vector((xw - 0.060, 4.74, 4.115))
    B.lathe([(0.0, 0.0), (0.004, 0.020), (0.018, 0.060), (0.045, 0.125), (0.075, 0.195), (0.082, 0.215), (0.080, 0.220), (0.070, 0.213),
             (0.040, 0.140), (0.012, 0.070), (0.0, 0.035)], hc, (-1, 0, 0), "WH_Straw", seg=36, caps=False, uv_k=2.0)
    B.lathe([(0.0, 0.0), (0.002, 0.018), (0.006, 0.028), (0.012, 0.036)], hc, (-1, 0, 0), "WH_Walnut", seg=24, caps=False)
    for rad, tt in ((0.10, 0.048), (0.20, 0.074)):
        B.torus(hc + Vector((-tt - 0.003, 0, 0)), (1, 0, 0), rad, 0.005, "WH_Branch", major=36, minor=6)
    # folded linen drape on the third hook
    top = Vector((xw - 0.070, 4.87, 4.172))
    rows = 7; cols = 5
    verts = []; faces = []; uvs = []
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
            uvs.append([(j * 0.12, i * 0.12), ((j + 1) * 0.12, i * 0.12), ((j + 1) * 0.12, (i + 1) * 0.12), (j * 0.12, (i + 1) * 0.12)])
    B.add(verts, faces, "WH_WhiteCloth", uvs, smooth=True, uv_k=1.5)
