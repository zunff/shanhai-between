"""
wh_props.py — life & craft on the chart desk: green leather writing pad with CC0-inspired
tooled border, nautical chart of the Fengqiao reach, logbook, magnifier, pencil, inkwell,
enamel mug, rolled charts, celadon vase with plum blossom, and the red silk lantern.
"""
import math
from math import pi, sin, cos, radians
from mathutils import Vector, Matrix
from wh_core import Builder, frame_facing, catmull
from wh_cabin_mod import module
from wh_console import basis_matrix


def top_frame(cx, cy, z, W, H, yaw=0.0):
    """Frame on a horizontal surface as seen by a viewer standing at the helm looking forward.
    u = viewer's right, v = away from viewer (toward the bow), w = up.  Returns origin (lower-left)."""
    a = radians(yaw)
    R = Matrix.Rotation(a, 3, 'Z')
    u = R @ Vector((-1, 0, 0)); v = R @ Vector((0, -1, 0))
    o = Vector((cx, cy, z)) - u * (W * 0.5) - v * (H * 0.5)
    return o, u, v


def top_panel(B, cx, cy, z, W, H, mat, yaw=0.0, **kw):
    o, u, v = top_frame(cx, cy, z, W, H, yaw)
    B.panel(o, u, v, mat, w=W, h=H, **kw)


def build_props(coll, root):
    out = []
    # ------------------------------------------------ green leather writing pad ----
    with module(coll, root, "WH_Desk_Pad_Green", 401, (0.35, 2.635, 3.72), out) as B:
        B.box((0.35, 2.635, 3.7212), (0.446, 0.336, 0.0045), "WH_LeatherBrown", bevel=0.003, grain="x")
        top_panel(B, 0.35, 2.635, 3.7240, 0.432, 0.322, "WH_DeskPad")
        for sx in (-1, 1):
            for sy in (-1, 1):
                B.box((0.35 + sx * 0.214, 2.635 + sy * 0.160, 3.7230), (0.022, 0.022, 0.0048), "WH_Brass", bevel=0.003)
    # ------------------------------------------------ chart of the Fengqiao reach ----
    with module(coll, root, "WH_Chart_Nautical", 402, (0.31, 2.62, 3.728), out) as B:
        # under-sheet slightly rotated for a casual layered look
        top_panel(B, 0.315, 2.618, 3.7262, 0.318, 0.236, "WH_Paper", yaw=4.0)
        top_panel(B, 0.31, 2.62, 3.7280, 0.310, 0.226, "WH_Chart", yaw=-7.0)
        # curled corner of the chart
        B.box((0.418, 2.535, 3.7335), (0.050, 0.050, 0.0016), "WH_Paper", bevel=0.0006, rot=(0, 0, 28))
        B.box((0.414, 2.532, 3.7360), (0.042, 0.042, 0.0012), "WH_Chart", bevel=0.0005, rot=(20, 0, 28))
    # ------------------------------------------------ logbook ----
    with module(coll, root, "WH_Logbook", 403, (0.485, 2.615, 3.724), out) as B:
        yaw = 11.0
        R = Matrix.Rotation(radians(yaw), 3, 'Z')
        # page block + covers
        B.box((0.485, 2.615, 3.7355), (0.154, 0.104, 0.017), "WH_PaperEdge", bevel=0.003, rot=(0, 0, yaw))
        B.box((0.485, 2.615, 3.7275), (0.164, 0.112, 0.005), "WH_EnamelBlue", bevel=0.003, rot=(0, 0, yaw))
        B.box((0.485, 2.615, 3.7462), (0.164, 0.112, 0.005), "WH_EnamelBlue", bevel=0.003, rot=(0, 0, yaw))
        # rounded spine on the viewer's-left edge
        sp = R @ Vector((0.079, 0, 0))
        B.cyl((0.485 + sp.x, 2.615 + sp.y, 3.7272), (0.485 + sp.x, 2.615 + sp.y, 3.7468), 0.0075, 0.0075, "WH_EnamelBlue", seg=12)
        # cover art (top)
        top_panel(B, 0.484, 2.614, 3.7492, 0.160, 0.108, "WH_LogCover", yaw=yaw)
        # brass corner protectors
        for (dx, dy) in ((-0.076, -0.050), (0.076, -0.050), (0.076, 0.050)):
            p = R @ Vector((dx, dy, 0))
            B.box((0.485 + p.x, 2.615 + p.y, 3.7488), (0.016, 0.016, 0.003), "WH_Brass", bevel=0.003, rot=(0, 0, yaw + 45))
        # ribbon bookmark hanging out
        B.box((0.548, 2.566, 3.730), (0.010, 0.085, 0.002), "WH_RopeRed", bevel=0.0008, rot=(0, 0, -24))
    # ------------------------------------------------ magnifier ----
    with module(coll, root, "WH_Magnifier", 404, (0.465, 2.755, 3.744), out) as B:
        lc = Vector((0.445, 2.762, 3.7445))
        B.torus(lc, (0, 0, 1), 0.033, 0.0052, "WH_BrassBright", major=36, minor=10)
        B.disc(lc + Vector((0, 0, 0.001)), Vector((-1, 0, 0)), Vector((0, -1, 0)), 0.032, "WH_Glass", seg=36)
        B.torus(lc + Vector((0, 0, 0.002)), (0, 0, 1), 0.0298, 0.0022, "WH_Brass", major=36, minor=6)
        # handle pointing to the lower-right
        d = Vector((-0.62, 0.78, 0)).normalized()
        p0 = lc + d * 0.036; p1 = lc + d * 0.060; p2 = lc + d * 0.145
        B.cyl(p0 + Vector((0, 0, -0.002)), p1 + Vector((0, 0, -0.002)), 0.0075, 0.0085, "WH_Brass", seg=14)
        B.lathe([(0.0, 0.0), (0.0, 0.0105), (0.008, 0.0135), (0.020, 0.0145), (0.036, 0.0125), (0.054, 0.0135), (0.072, 0.0155),
                 (0.086, 0.0145), (0.095, 0.010), (0.100, 0.0)], p1 + Vector((0, 0, -0.002)), d, "WH_Mahogany", seg=18, caps=False, uv_k=1.2)
        B.torus(p1 + Vector((0, 0, -0.002)) + d * 0.008, d, 0.0125, 0.0032, "WH_Brass", major=18, minor=7)
    # ------------------------------------------------ pencil + inkwell ----
    with module(coll, root, "WH_Pencil", 405, (0.31, 2.545, 3.734), out) as B:
        p0 = Vector((0.265, 2.545, 3.7335)); p1 = Vector((0.395, 2.588, 3.7335))
        d = (p1 - p0).normalized(); L = (p1 - p0).length
        B.cyl(p0, p1, 0.0045, 0.0045, "WH_Pencil", seg=6, smooth=False)
        B.cyl(p1, p1 + d * 0.010, 0.0045, 0.0040, "WH_Wax", seg=12)
        B.cyl(p1 + d * 0.010, p1 + d * 0.017, 0.0040, 0.0040, "WH_Brass", seg=12)
        B.cyl(p0, p0 - d * 0.010, 0.0045, 0.0038, "WH_Wax", seg=12)
        B.cyl(p0 - d * 0.010, p0 - d * 0.016, 0.0038, 0.0008, "WH_Soot", seg=12)
    with module(coll, root, "WH_Inkwell", 406, (0.165, 2.74, 3.72), out) as B:
        B.lathe([(0.0, 0.0), (0.0, 0.027), (0.004, 0.031), (0.012, 0.031), (0.028, 0.025), (0.040, 0.017), (0.046, 0.016), (0.050, 0.020),
                 (0.056, 0.021), (0.058, 0.018), (0.058, 0.012), (0.050, 0.010), (0.030, 0.010), (0.020, 0.0)], (0.165, 2.74, 3.72), (0, 0, 1), "WH_EnamelBlue", seg=28, caps=False)
        B.torus((0.165, 2.74, 3.768), (0, 0, 1), 0.020, 0.0045, "WH_BrassBright", major=24, minor=8)
        B.lathe([(0.0, 0.0), (0.0, 0.014), (0.006, 0.013), (0.011, 0.008), (0.014, 0.0)], (0.165, 2.74, 3.764), (0, 0, 1), "WH_Brass", seg=20, caps=True)

    # ------------------------------------------------ enamel mug ----
    with module(coll, root, "WH_Mug_Enamel", 407, (-1.045, 2.805, 3.72), out) as B:
        mx, my = -1.045, 2.805
        cup = [(0.0, 0.0), (0.0, 0.040), (0.004, 0.045), (0.010, 0.046), (0.016, 0.042), (0.080, 0.043), (0.090, 0.046), (0.095, 0.0475),
               (0.097, 0.044), (0.090, 0.040), (0.020, 0.037), (0.012, 0.030), (0.010, 0.0)]
        B.lathe(cup, (mx, my, 3.72), (0, 0, 1), "WH_Enamel", seg=32, caps=False)
        B.torus((mx, my, 3.72 + 0.095), (0, 0, 1), 0.0468, 0.0042, "WH_EnamelBlue", major=32, minor=8)
        B.torus((mx, my, 3.72 + 0.020), (0, 0, 1), 0.0435, 0.0022, "WH_EnamelBlue", major=32, minor=6)
        # tea surface
        B.disc((mx, my, 3.72 + 0.076), Vector((-1, 0, 0)), Vector((0, -1, 0)), 0.0395, "WH_Tea", seg=28)
        # handle
        hpts = catmull([(mx + 0.044, my, 3.72 + 0.086), (mx + 0.070, my, 3.72 + 0.082), (mx + 0.083, my, 3.72 + 0.062),
                        (mx + 0.078, my, 3.72 + 0.040), (mx + 0.060, my, 3.72 + 0.026), (mx + 0.044, my, 3.72 + 0.024)], 6)
        B.tube(hpts, 0.0065, "WH_EnamelBlue", seg=10)
        # little red maker's dot on the front
        B.lathe([(0, 0.0), (0, 0.013), (0.002, 0.013), (0.0035, 0.009), (0.0045, 0.0)], (mx + 0.02, my - 0.041, 3.72 + 0.058), (0, -1, 0), "WH_LifeRed", seg=16, caps=False)
    # ------------------------------------------------ rolled charts ----
    with module(coll, root, "WH_Chart_Rolls", 408, (-1.11, 2.50, 3.74), out) as B:
        rolls = [((-1.27, 2.485, 3.742), (-0.965, 2.520, 3.744), 0.0205), ((-1.25, 2.522, 3.738), (-0.985, 2.548, 3.739), 0.0175), ((-1.235, 2.500, 3.782), (-1.00, 2.530, 3.780), 0.0160)]
        for i, (a, b, r) in enumerate(rolls):
            a = Vector(a); b = Vector(b)
            B.cyl(a, b, r, r, "WH_Paper", seg=18)
            dv = (b - a).normalized()
            B.cyl(a - dv * 0.002, a + dv * 0.004, r * 0.55, r * 0.55, "WH_PaperEdge", seg=16)
            B.cyl(b - dv * 0.004, b + dv * 0.002, r * 0.55, r * 0.55, "WH_PaperEdge", seg=16)
            # brass end caps / rings (one roll) and a red ribbon on another
            if i == 0:
                for t in (0.06, 0.14):
                    c = a + (b - a) * t
                    B.torus(c, dv, r + 0.001, 0.0040, "WH_RopeRed", major=20, minor=7)
            if i == 1:
                B.torus(a + (b - a) * 0.80, dv, r + 0.0012, 0.0035, "WH_Brass", major=20, minor=7)
        # narrow wooden tray under the rolls
        B.box((-1.11, 2.514, 3.7245), (0.36, 0.105, 0.009), "WH_Walnut", bevel=0.004, rot=(0, 0, 4), grain="x")

    # ------------------------------------------------ celadon vase + plum blossom ----
    with module(coll, root, "WH_Vase_Plum", 409, (1.075, 2.475, 3.72), out) as B:
        vx, vy = 1.075, 2.475
        vase = [(0.0, 0.0), (0.0, 0.040), (0.007, 0.046), (0.016, 0.044), (0.028, 0.052), (0.050, 0.070), (0.078, 0.080), (0.105, 0.074),
                (0.130, 0.054), (0.148, 0.036), (0.158, 0.028), (0.168, 0.028), (0.176, 0.034), (0.182, 0.040), (0.186, 0.039),
                (0.190, 0.032), (0.191, 0.024), (0.184, 0.016), (0.180, 0.0)]
        B.lathe(vase, (vx, vy, 3.72), (0, 0, 1), "WH_Celadon", seg=36, caps=False)
        B.torus((vx, vy, 3.72 + 0.030), (0, 0, 1), 0.053, 0.0038, "WH_CeladonDeep", major=32, minor=8)
        B.torus((vx, vy, 3.72 + 0.168), (0, 0, 1), 0.0295, 0.0032, "WH_CeladonDeep", major=28, minor=8)
        # little celadon saucer
        B.lathe([(0.0, 0.0), (0.0, 0.078), (0.004, 0.084), (0.008, 0.086), (0.011, 0.083), (0.010, 0.072), (0.006, 0.060), (0.004, 0.0)], (vx, vy, 3.72), (0, 0, 1), "WH_CeladonDeep", seg=36, caps=False)
        # branches
        z0 = 3.72 + 0.178
        stems = [
            ([(vx, vy, z0), (vx - 0.005, vy - 0.006, z0 + 0.055), (vx - 0.040, vy - 0.016, z0 + 0.110), (vx - 0.070, vy - 0.024, z0 + 0.165), (vx - 0.064, vy - 0.028, z0 + 0.218), (vx - 0.034, vy - 0.026, z0 + 0.252)], [0.0078, 0.0070, 0.0060, 0.0050, 0.0040, 0.0025]),
            ([(vx - 0.030, vy - 0.014, z0 + 0.098), (vx + 0.012, vy - 0.022, z0 + 0.134), (vx + 0.052, vy - 0.028, z0 + 0.164), (vx + 0.082, vy - 0.032, z0 + 0.202), (vx + 0.078, vy - 0.034, z0 + 0.238)], [0.0056, 0.0050, 0.0042, 0.0034, 0.0022]),
            ([(vx - 0.055, vy - 0.018, z0 + 0.120), (vx - 0.100, vy - 0.026, z0 + 0.146), (vx - 0.136, vy - 0.030, z0 + 0.170), (vx - 0.158, vy - 0.030, z0 + 0.192)], [0.0046, 0.0040, 0.0032, 0.0020]),
            ([(vx - 0.002, vy - 0.006, z0 + 0.046), (vx + 0.044, vy - 0.016, z0 + 0.072), (vx + 0.070, vy - 0.020, z0 + 0.102), (vx + 0.098, vy - 0.022, z0 + 0.114)], [0.0050, 0.0042, 0.0032, 0.0020]),
            ([(vx - 0.070, vy - 0.024, z0 + 0.165), (vx - 0.086, vy - 0.040, z0 + 0.196), (vx - 0.102, vy - 0.050, z0 + 0.216)], [0.0034, 0.0028, 0.0018]),
        ]
        for pts, radii in stems:
            cp = catmull(pts, 6)
            rr = []
            for i in range(len(cp)):
                t = i / (len(cp) - 1) * (len(radii) - 1)
                i0 = int(t); f = t - i0; i1 = min(i0 + 1, len(radii) - 1)
                rr.append(radii[i0] * (1 - f) + radii[i1] * f)
            B.tube(cp, rr, "WH_Branch", seg=8)
        # blossoms & buds: (x, y, z, radius, material, tilt_x, tilt_y, tilt_z)
        blos = [
            (vx - 0.034, vy - 0.028, z0 + 0.252, 0.0190, "WH_Plum", 0.10, 1.0, 0.30),
            (vx - 0.066, vy - 0.028, z0 + 0.224, 0.0165, "WH_PlumLight", -0.25, 1.0, 0.35),
            (vx - 0.086, vy - 0.034, z0 + 0.186, 0.0170, "WH_Plum", 0.20, 1.0, 0.25),
            (vx - 0.100, vy - 0.050, z0 + 0.216, 0.0155, "WH_PlumLight", 0.15, 1.0, 0.45),
            (vx - 0.044, vy - 0.030, z0 + 0.172, 0.0150, "WH_PlumLight", 0.1, 1.0, 0.2),
            (vx + 0.078, vy - 0.034, z0 + 0.240, 0.0180, "WH_Plum", -0.25, 1.0, 0.3),
            (vx + 0.082, vy - 0.034, z0 + 0.200, 0.0160, "WH_PlumLight", 0.2, 1.0, 0.4),
            (vx + 0.050, vy - 0.036, z0 + 0.152, 0.0160, "WH_Plum", 0.1, 1.0, 0.25),
            (vx - 0.158, vy - 0.032, z0 + 0.194, 0.0175, "WH_Plum", 0.15, 1.0, 0.35),
            (vx - 0.132, vy - 0.034, z0 + 0.162, 0.0150, "WH_PlumLight", 0.05, 1.0, 0.3),
            (vx - 0.096, vy - 0.032, z0 + 0.142, 0.0145, "WH_PlumLight", 0.15, 1.0, 0.4),
            (vx + 0.098, vy - 0.024, z0 + 0.116, 0.0170, "WH_PlumLight", 0.1, 1.0, 0.3),
            (vx + 0.072, vy - 0.024, z0 + 0.098, 0.0145, "WH_Plum", -0.1, 1.0, 0.35),
            (vx + 0.030, vy - 0.022, z0 + 0.128, 0.0150, "WH_PlumLight", 0.15, 1.0, 0.5),
            (vx - 0.026, vy - 0.030, z0 + 0.058, 0.0155, "WH_Plum", 0.15, 1.0, 0.2),
        ]
        for (bx, by, bz, r, mat, tx, ty, tz) in blos:
            blossom(B, Vector((bx, by, bz)), r, mat, (tx, ty, tz))
        buds = [(vx - 0.014, vy - 0.034, z0 + 0.072, 0.0085), (vx - 0.060, vy - 0.030, z0 + 0.140, 0.0080),
                (vx + 0.048, vy - 0.028, z0 + 0.180, 0.0085), (vx + 0.094, vy - 0.032, z0 + 0.218, 0.0080),
                (vx - 0.148, vy - 0.030, z0 + 0.180, 0.0080), (vx + 0.058, vy - 0.026, z0 + 0.086, 0.0075),
                (vx - 0.018, vy - 0.032, z0 + 0.126, 0.0075), (vx + 0.036, vy - 0.024, z0 + 0.146, 0.0075),
                (vx - 0.104, vy - 0.050, z0 + 0.206, 0.0070), (vx + 0.028, vy - 0.030, z0 + 0.220, 0.0070)]
        for (bx, by, bz, r) in buds:
            B.sphere((bx, by, bz), (r, r * 0.9, r * 1.15), "WH_Plum", seg_u=12, seg_v=8)
            B.sphere((bx, by, bz - r * 0.85), (r * 0.55, r * 0.55, r * 0.45), "WH_Branch", seg_u=10, seg_v=6)

    # ------------------------------------------------ red silk lantern ----
    with module(coll, root, "WH_Lantern_Red", 410, (-1.085, 2.72, 4.17), out) as B:
        build_lantern(B, -1.085, 2.72)
    return out


def blossom(B, c, r, mat, tilt=(0.0, 1.0, 0.3)):
    fr = frame_facing(c, tilt)
    o, u, v, w = fr
    for k in range(5):
        a = k * 2 * pi / 5 + 0.35
        dirv = (u * cos(a) + v * sin(a)).normalized()
        pc = o + dirv * (r * 0.92) + w * (0.0015)
        M = basis_matrix(dirv, w)
        B.sphere(pc, (r * 0.98, r * 0.64, r * 0.34), mat, seg_u=10, seg_v=5, rot=M)
    B.sphere(o + w * 0.003, (r * 0.32, r * 0.32, r * 0.24), "WH_GoldThread", seg_u=10, seg_v=6)
    for k in range(5):
        a = k * 2 * pi / 5 + 0.95
        dirv = (u * cos(a) + v * sin(a)).normalized()
        B.sphere(o + dirv * (r * 0.62) + w * 0.004, 0.0022, "WH_GoldThread", seg_u=6, seg_v=4)


def build_lantern(B, lx, ly, zc=0.0):
    """Hexagonal-style red silk lantern hanging from the ceiling hook: silk body (emissive),
    6 aged-brass ribs, brass caps, hanger loop, gold bead & tassel."""
    # silk body (bottom -> top so the texture's v=0 is the bottom)
    silk = [(4.020, 0.0), (4.020, 0.060), (4.030, 0.074), (4.052, 0.100), (4.085, 0.130), (4.130, 0.148), (4.180, 0.150),
            (4.230, 0.130), (4.270, 0.104), (4.296, 0.078), (4.306, 0.060), (4.306, 0.0)]
    B.lathe(silk, (lx, ly, 0.0), (0, 0, 1), "WH_LanternSilk", seg=48, caps=False, unit_uv=True, u_off=-0.25)
    # silk bulge ribs (six seams) and bead lines
    zr = [4.040, 4.070, 4.100, 4.135, 4.170, 4.205, 4.238, 4.266, 4.288, 4.302]
    rr = [0.082, 0.104, 0.126, 0.145, 0.151, 0.145, 0.128, 0.106, 0.084, 0.066]
    for k in range(6):
        th = k * pi / 3.0 + pi / 2.0
        pts = [Vector((lx - (r + 0.003) * sin(th), ly + (r + 0.003) * cos(th), z)) for (z, r) in zip(zr, rr)]
        B.tube(pts, 0.0040, "WH_BrassAged", seg=7)
        # tiny bamboo/brass studs at the belly
        B.sphere(pts[4], 0.0072, "WH_Brass", seg_u=10, seg_v=6)
    # top cap
    cap_t = [(4.298, 0.0), (4.298, 0.086), (4.304, 0.092), (4.314, 0.093), (4.322, 0.086), (4.330, 0.066), (4.337, 0.052),
             (4.344, 0.040), (4.351, 0.028), (4.358, 0.020), (4.365, 0.012), (4.370, 0.0)]
    B.lathe(cap_t, (lx, ly, 0.0), (0, 0, 1), "WH_Brass", seg=36, caps=False)
    B.torus((lx, ly, 4.302), (0, 0, 1), 0.088, 0.0068, "WH_BrassBright", major=36, minor=10)
    for k in range(6):
        a = k * pi / 3.0 + pi / 2.0
        B.sphere((lx + 0.094 * sin(a) * -1, ly + 0.094 * cos(a), 4.309), 0.006, "WH_BrassBright", seg_u=10, seg_v=6)
    B.torus((lx, ly, 4.378), (0, 1, 0), 0.018, 0.005, "WH_BrassAged", major=20, minor=8)
    # bottom cap
    cap_b = [(3.962, 0.0), (3.962, 0.020), (3.968, 0.034), (3.976, 0.048), (3.986, 0.060), (3.996, 0.076), (4.004, 0.086),
             (4.010, 0.088), (4.016, 0.086), (4.022, 0.080), (4.024, 0.070), (4.024, 0.0)]
    B.lathe(cap_b, (lx, ly, 0.0), (0, 0, 1), "WH_Brass", seg=36, caps=False)
    B.torus((lx, ly, 4.021), (0, 0, 1), 0.089, 0.0065, "WH_BrassBright", major=36, minor=10)
    # tassel: gold bead, knot cap, red fringe with individual threads
    B.sphere((lx, ly, 3.951), 0.018, "WH_Brass", seg_u=18, seg_v=10)
    B.lathe([(3.902, 0.0), (3.902, 0.018), (3.910, 0.023), (3.918, 0.0245), (3.928, 0.022), (3.938, 0.014), (3.944, 0.0)], (lx, ly, 0.0), (0, 0, 1), "WH_BrassAged", seg=24, caps=False)
    for k in range(3):
        B.torus((lx, ly, 3.906 + k * 0.006), (0, 0, 1), 0.023 + k * 0.0005, 0.0022, "WH_BrassBright", major=24, minor=6)
    for k in range(14):
        a = k * 2 * pi / 14
        r0 = 0.017; r1 = 0.029
        pts = [Vector((lx + r0 * cos(a), ly + r0 * sin(a), 3.898)), Vector((lx + (r1 - 0.002) * cos(a), ly + (r1 - 0.002) * sin(a), 3.870)),
               Vector((lx + r1 * cos(a * 1.15), ly + r1 * sin(a * 1.15), 3.838))]
        B.tube(pts, [0.0042, 0.0038, 0.0018], "WH_RopeRed", seg=6)
    B.lathe([(3.848, 0.0), (3.848, 0.010), (3.860, 0.016), (3.878, 0.020), (3.894, 0.022), (3.900, 0.020), (3.900, 0.0)], (lx, ly, 0.0), (0, 0, 1), "WH_RopeRed", seg=24, caps=False)
