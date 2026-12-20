"""
wh_console.py — red-lacquer chart desk, drawers with brass bail pulls, steering pedestal,
compass binnacle, engine-order telegraph, pressure/oil gauge pods and throttle quadrant.
Each unit is a separately named module (pivot at its natural base / mount point).
"""
import math
from math import pi, sin, cos, radians
from mathutils import Vector, Matrix
from wh_core import Builder, frame_facing, catmull
from wh_cabin_mod import module

YF = 2.846          # console carcass front plane
TOP_Z = 3.72


def basis_matrix(xd, zd):
    x = Vector(xd).normalized(); z = Vector(zd).normalized()
    y = z.cross(x).normalized(); z = x.cross(y).normalized()
    m = Matrix.Identity(4)
    m.col[0][:3] = x; m.col[1][:3] = y; m.col[2][:3] = z
    return m


def build_console(coll, root):
    out = []
    # ---------------------------------------------------------- carcass ------
    with module(coll, root, "WH_Console_Carcass", 301, (0, 2.62, 3.45), out) as B:
        B.box((0, 2.60, 3.445), (2.68, 0.485, 0.385), "WH_MahoganyMatte", bevel=0.012, grain="x", uv_k=0.66)
        B.box((0, 2.60, 3.228), (2.62, 0.44, 0.045), "WH_Walnut", bevel=0.010, grain="x")
        B.box((0, 2.872, 3.268), (2.52, 0.026, 0.034), "WH_Teak", bevel=0.008, grain="x")
        for s in (-1, 1):
            B.box((s * 1.325, 2.868, 3.448), (0.085, 0.075, 0.392), "WH_Walnut", bevel=0.014, grain="z")
            B.box((s * 1.325, 2.872, 3.246), (0.104, 0.088, 0.030), "WH_BrassAged", bevel=0.008)
            B.box((s * 1.325, 2.873, 3.635), (0.098, 0.086, 0.020), "WH_Brass", bevel=0.006)
            # carved bracket foot at the outer ends
            poly = [(0.0, 0.0), (0.085, 0.0), (0.085, -0.022), (0.072, -0.040), (0.050, -0.052), (0.034, -0.078), (0.020, -0.102), (0.0, -0.120)]
            if s > 0:
                fr = frame_facing((1.365, 2.900, 3.256), (0, 1, 0)); pp = [(px_, py_) for (px_, py_) in poly]
            else:
                fr = frame_facing((-1.365, 2.900, 3.256), (0, 1, 0)); pp = [(-px_, py_) for (px_, py_) in poly]
            B.extrude(pp, fr, 0.020, "WH_Teak")
        for x in (-0.8725, -0.37, 0.37, 0.8725):
            B.box((x, 2.862, 3.445), (0.052, 0.034, 0.322), "WH_Walnut", bevel=0.008, grain="z")
            # tiny brass diamond on each stile
            B.box((x, 2.883, 3.445), (0.022, 0.008, 0.022), "WH_Brass", bevel=0.004, rot=(0, 45, 0))

    # ------------------------------------------------------------- top --------
    with module(coll, root, "WH_Console_Top", 302, (0, 2.70, 3.72), out) as B:
        B.box((0, 2.706, 3.676), (2.80, 0.500, 0.088), "WH_LacquerRed", bevel=0.022, grain="x", uv_k=0.55)
        # bullnose mahogany edge along the front
        B.box((0, 2.947, 3.690), (2.77, 0.032, 0.060), "WH_Mahogany", bevel=0.014, grain="x")
        # under-top ogee moldings
        B.box((0, 2.940, 3.626), (2.82, 0.030, 0.020), "WH_Teak", bevel=0.007, grain="x")
        B.box((0, 2.928, 3.613), (2.76, 0.020, 0.014), "WH_Teak", bevel=0.005, grain="x")
        # brass inlay strips on the top surface
        B.box((0, 2.922, 3.7212), (2.72, 0.007, 0.0032), "WH_Brass", bevel=0.0012, grain="x")
        for s in (-1, 1):
            B.box((s * 1.368, 2.699, 3.7212), (0.007, 0.412, 0.0032), "WH_Brass", bevel=0.0012, grain="y")
            # brass corner plates with rivets
            B.box((s * 1.356, 2.910, 3.7215), (0.062, 0.062, 0.0042), "WH_Brass", bevel=0.006)
            for (dx, dy) in ((-0.020, -0.020), (0.020, -0.020), (-0.020, 0.020), (0.020, 0.020)):
                B.lathe([(0, 0.0), (0, 0.0055), (0.0025, 0.0055), (0.004, 0.003), (0.005, 0.0)], (s * 1.356 + dx, 2.910 + dy, 3.7235), (0, 0, 1), "WH_BrassBright", seg=10, caps=False)

    # ---------------------------------------------------------- drawers -------
    specs = [("Port_Outer", 0.900, 1.275, False, True), ("Port_Inner", 0.400, 0.845, True, True),
             ("Center", -0.340, 0.340, True, True), ("Stbd_Inner", -0.845, -0.400, True, True),
             ("Stbd_Outer", -1.275, -0.900, False, True)]
    for i, (nm, x0, x1, keyhole, pull) in enumerate(specs):
        with module(coll, root, "WH_Drawer_" + nm, 303 + i, ((x0 + x1) * 0.5, YF, 3.445), out) as B:
            build_drawer(B, x0, x1, keyhole=keyhole, pull=pull)

    # ---------------------------------------------------------- pedestal ------
    with module(coll, root, "WH_Pedestal", 310, (0, 2.765, 3.72), out) as B:
        B.lathe([(0.0, 0.0), (0.0, 0.118), (0.008, 0.122), (0.016, 0.116), (0.022, 0.104), (0.032, 0.096), (0.044, 0.088),
                 (0.058, 0.072), (0.074, 0.066), (0.090, 0.056), (0.104, 0.062), (0.116, 0.074), (0.128, 0.072),
                 (0.138, 0.060), (0.144, 0.0)], (0, 2.765, 3.72), (0, 0, 1), "WH_Mahogany", seg=40, caps=False, uv_k=0.8)
        B.torus((0, 2.765, 3.746), (0, 0, 1), 0.105, 0.007, "WH_Brass", major=40, minor=10)
        B.torus((0, 2.765, 3.848), (0, 0, 1), 0.073, 0.006, "WH_BrassAged", major=36, minor=8)
        # bearing ring cradling the inclined helm axle
        n = Vector((0, 0.9848, 0.1736)); c = Vector((0, 2.765, 3.848))
        B.torus(c + n * 0.010, n, 0.038, 0.011, "WH_Brass", major=28, minor=10)
        B.lathe([(0.0, 0.0), (0.0, 0.050), (0.008, 0.050), (0.014, 0.040), (0.020, 0.034), (0.026, 0.0)], c - n * 0.036, n, "WH_BrassAged", seg=24, caps=True)
        # small maker's plate on the pedestal foot
        fr = frame_facing((0.0, 2.884, 3.744), (0, 1, 0))
        o, u, v, w = fr
        B.panel(o - u * 0.062, u, v, "WH_MakerPlate", w=0.124, h=0.023)

    # ---------------------------------------------------------- instruments ---
    with module(coll, root, "WH_Compass_Binnacle", 320, (0.78, 2.60, 3.72), out) as B:
        build_compass(B, 0.78, 2.60, 3.72)
    with module(coll, root, "WH_Telegraph", 321, (-0.80, 2.60, 3.72), out) as B:
        build_telegraph(B, -0.80, 2.60, 3.72)
    with module(coll, root, "WH_Gauge_Pressure", 322, (0.215, 2.555, 3.72), out) as B:
        desk_gauge(B, 0.215, 2.555, 3.72, "WH_DialGauge")
    with module(coll, root, "WH_Gauge_Oil", 323, (-0.215, 2.555, 3.72), out) as B:
        desk_gauge(B, -0.215, 2.555, 3.72, "WH_DialOil")
    with module(coll, root, "WH_Throttle_Quadrant", 324, (-1.12, 2.56, 3.72), out) as B:
        build_throttle(B, -1.12, 2.56, 3.72)
    return out


def build_drawer(B, x0, x1, z0=3.283, z1=3.606, keyhole=False, pull=True):
    xc = (x0 + x1) * 0.5; w = x1 - x0; zc = (z0 + z1) * 0.5; h = z1 - z0
    # drawer front
    B.box((xc, YF + 0.016, zc), (w - 0.028, 0.032, h - 0.020), "WH_Mahogany", bevel=0.010, grain="x")
    # raised field with walnut moulding and a cinnabar-lacquer centre
    B.box((xc, YF + 0.035, zc), (w - 0.080, 0.014, h - 0.066), "WH_Walnut", bevel=0.012, grain="x")
    B.box((xc, YF + 0.041, zc), (w - 0.124, 0.012, h - 0.110), "WH_LacquerRed", bevel=0.008, grain="x", uv_k=0.8)
    for dx in (-1, 1):
        B.box((xc + dx * (w * 0.5 - 0.060), YF + 0.041, zc), (0.006, 0.006, h - 0.086), "WH_BrassAged", bevel=0.0015)
    if pull:
        px = xc
        for s in (-1, 1):
            B.lathe([(0, 0.0), (0, 0.010), (0.004, 0.012), (0.008, 0.010), (0.011, 0.006), (0.013, 0.0)], (px + s * 0.070, YF + 0.042, zc + 0.014), (0, 1, 0), "WH_Brass", seg=16, caps=True)
        pts = [(px - 0.070, YF + 0.056, zc + 0.014), (px - 0.066, YF + 0.070, zc + 0.002), (px - 0.042, YF + 0.079, zc - 0.015),
               (px, YF + 0.083, zc - 0.022), (px + 0.042, YF + 0.079, zc - 0.015), (px + 0.066, YF + 0.070, zc + 0.002), (px + 0.070, YF + 0.056, zc + 0.014)]
        B.tube(catmull(pts, 5), 0.0068, "WH_BrassBright", seg=10)
        B.sphere((px, YF + 0.083, zc - 0.022), 0.0105, "WH_BrassBright", seg_u=14, seg_v=8)
    if keyhole:
        kx = xc + (0.0 if not pull else 0.0)
        ky = YF + 0.043; kz = zc - 0.056 if pull else zc
        B.lathe([(0, 0.0), (0, 0.014), (0.004, 0.015), (0.008, 0.011), (0.011, 0.005), (0.012, 0.0)], (kx, ky, kz), (0, 1, 0), "WH_Brass", seg=16, caps=True)
        B.box((kx, ky + 0.010, kz), (0.005, 0.004, 0.015), "WH_Soot", bevel=0.002)


def build_compass(B, cx, cy, base_z):
    # plinth
    B.box((cx, cy, base_z + 0.030), (0.250, 0.250, 0.060), "WH_Mahogany", bevel=0.022, grain="x")
    B.box((cx, cy, base_z + 0.063), (0.224, 0.224, 0.012), "WH_BrassAged", bevel=0.006)
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.sphere((cx + sx * 0.102, cy + sy * 0.102, base_z + 0.008), 0.016, "WH_Brass", seg_u=14, seg_v=8)
    C = Vector((cx, cy, base_z + 0.162))
    th = radians(36.0)
    n = Vector((0, -cos(th), sin(th)))      # dial normal: toward the helmsman and up 36 deg
    # barrel housing (closed thick-wall capsule with recessed dial cavity)
    barrel = [(-0.090, 0.0), (-0.090, 0.040), (-0.082, 0.066), (-0.062, 0.094), (-0.034, 0.110), (-0.004, 0.117), (0.028, 0.119),
              (0.054, 0.115), (0.066, 0.108), (0.071, 0.102), (0.071, 0.097), (0.060, 0.095), (0.042, 0.092), (0.030, 0.090), (0.030, 0.0)]
    B.lathe(barrel, C, n, "WH_Brass", seg=48, caps=False, uv_k=2.2)
    B.torus(C + n * 0.071, n, 0.103, 0.0088, "WH_BrassBright", major=48, minor=10)
    B.torus(C - n * 0.032, n, 0.1180, 0.0070, "WH_BrassAged", major=44, minor=8)
    B.torus(C + n * 0.012, n, 0.1192, 0.0062, "WH_BrassAged", major=44, minor=8)
    # gimbal rings and cradle uprights
    B.torus(C - n * 0.005, n, 0.131, 0.0085, "WH_BrassAged", major=44, minor=8)
    for s in (-1, 1):
        B.box((cx + s * 0.137, cy + 0.016, base_z + 0.100), (0.022, 0.056, 0.118), "WH_Walnut", bevel=0.008, grain="z")
        B.box((cx + s * 0.148, cy + 0.016, base_z + 0.064), (0.036, 0.080, 0.014), "WH_BrassAged", bevel=0.005)
        # corrector ball on a short brass stem
        B.tube([(cx + s * 0.146, cy + 0.006, base_z + 0.122), (cx + s * 0.160, cy - 0.010, base_z + 0.132), (cx + s * 0.168, cy - 0.026, base_z + 0.142)], 0.0075, "WH_Brass", seg=8)
        B.sphere((cx + s * 0.172, cy - 0.032, base_z + 0.146), 0.025, "WH_BrassBright", seg_u=20, seg_v=12)
    # top suspension loop & finial
    B.torus(C - n * 0.093, n, 0.020, 0.0065, "WH_Brass", major=20, minor=8)
    B.sphere(C - n * 0.102, 0.018, "WH_BrassAged", seg_u=16, seg_v=10)
    # dial, compass needle and glass
    fr = frame_facing(C + n * 0.034, n)
    u, v, w = fr[1], fr[2], fr[3]
    B.disc(C + n * 0.034, u, v, 0.0925, "WH_DialCompass", seg=56)
    rn = radians(32.0)
    ud = (u * cos(rn) + v * sin(rn)).normalized()
    Mpn = basis_matrix(ud, n)
    B.box(C + n * 0.044 + ud * 0.040, (0.090, 0.011, 0.0045), "WH_LifeRed", bevel=0.002, rot=Mpn)
    B.box(C + n * 0.044 - ud * 0.042, (0.078, 0.011, 0.0045), "WH_BrassAged", bevel=0.002, rot=Mpn)
    B.lathe([(0, 0.0), (0, 0.016), (0.005, 0.017), (0.010, 0.012), (0.014, 0.006), (0.016, 0.0)], C + n * 0.040, n, "WH_BrassBright", seg=20, caps=True)
    B.disc(C + n * 0.060, u, v, 0.098, "WH_Glass", seg=48)
    # four bezel screws
    for k in range(4):
        a = pi / 4 + k * pi / 2
        p = C + n * 0.073 + u * (cos(a) * 0.106) + v * (sin(a) * 0.106)
        B.sphere(p, 0.005, "WH_BrassBright", seg_u=10, seg_v=6)


def build_telegraph(B, cx, cy, base_z):
    # base plinth
    B.box((cx, cy, base_z + 0.026), (0.250, 0.205, 0.052), "WH_Mahogany", bevel=0.016, grain="x")
    B.box((cx, cy, base_z + 0.055), (0.226, 0.178, 0.012), "WH_BrassAged", bevel=0.006)
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.sphere((cx + sx * 0.100, cy + sy * 0.078, base_z + 0.008), 0.015, "WH_Brass", seg_u=14, seg_v=8)
    y0 = cy - 0.044
    z0 = base_z + 0.061
    W2 = 0.102; Hh = 0.212
    fr = frame_facing((cx, y0, z0), (0, 1, 0))
    poly = [(W2, 0.0), (W2, Hh)] + [(W2 * cos(radians(a)), Hh + W2 * sin(radians(a))) for a in range(10, 180, 10)] + [(-W2, 0.0)]
    B.extrude(poly, fr, 0.092, "WH_BlackLacquer")
    yf = y0 + 0.092
    # brass trim following the arch outline on the front face
    B.tube([(cx - W2, yf + 0.002, z0), (cx - W2, yf + 0.002, z0 + Hh)], 0.0052, "WH_Brass", seg=8)
    B.tube([(cx + W2, yf + 0.002, z0), (cx + W2, yf + 0.002, z0 + Hh)], 0.0052, "WH_Brass", seg=8)
    B.arc_tube((cx, yf + 0.002, z0 + Hh), (0, 1, 0), W2, 180, 360, 0.0052, "WH_Brass", seg=18, tube_seg=8)
    B.box((cx, yf + 0.003, z0 + 0.006), (2 * W2 + 0.014, 0.010, 0.014), "WH_Brass", bevel=0.004, grain="x")
    # dial assembly
    dz = z0 + 0.190
    o = Vector((cx, yf + 0.002, dz)); w = Vector((0, 1, 0)); u = Vector((-1, 0, 0)); v = Vector((0, 0, 1))
    B.lathe([(0.0, 0.0), (0.0, 0.094), (0.006, 0.096), (0.012, 0.091), (0.018, 0.087), (0.026, 0.084), (0.032, 0.079), (0.036, 0.074)],
            o, w, "WH_Brass", seg=48, caps=True)
    B.disc(o + w * 0.027, u, v, 0.0875, "WH_DialTelegraph", seg=56)
    B.disc(o + w * 0.033, u, v, 0.0835, "WH_Glass", seg=48)
    B.torus(o + w * 0.033, w, 0.0855, 0.0048, "WH_BrassBright", major=48, minor=8)
    # maker's plate under the dial
    fr2 = frame_facing((o.x + 0.071, yf + 0.003, z0 + 0.034), (0, 1, 0))
    B.panel(fr2[0], fr2[1], fr2[2], "WH_MakerPlate", w=0.142, h=0.027)
    # lever: brass arm swinging toward the port/centre (half astern on the dial) + turned mahogany grip
    P0 = Vector((cx, yf + 0.048, dz))
    ang = radians(50.0)
    d = Vector((sin(ang), 0.0, cos(ang)))
    M = basis_matrix(d, (0, 1, 0))
    # pivot boss
    B.lathe([(0.0, 0.0), (0.0, 0.028), (0.008, 0.030), (0.016, 0.025), (0.024, 0.019), (0.032, 0.012), (0.038, 0.0)], P0 - Vector((0, 0.004, 0)), w, "WH_BrassBright", seg=24, caps=True)
    # slotted arm (two parallel brass bars with a dark slot between)
    B.box(P0 + d * 0.092, (0.245, 0.011, 0.010), "WH_Brass", bevel=0.004, rot=M)
    for s in (-1, 1):
        B.box(P0 + d * 0.095 + Vector((0, 0.009, 0)) + Vector((-d.z, 0, d.x)) * (s * 0.0095), (0.248, 0.008, 0.008), "WH_BrassBright", bevel=0.003, rot=M)
    B.box(P0 + d * 0.092 + Vector((0, -0.006, 0)), (0.232, 0.006, 0.014), "WH_BrassAged", bevel=0.003, rot=M)
    # grip at the end of the arm
    P1 = P0 + d * 0.214
    grip = [(0.0, 0.0), (0.0, 0.020), (0.008, 0.023), (0.018, 0.023), (0.030, 0.018), (0.046, 0.020), (0.066, 0.025), (0.090, 0.027),
            (0.114, 0.026), (0.134, 0.022), (0.150, 0.018), (0.160, 0.015), (0.168, 0.0)]
    B.lathe(grip, P1, d, "WH_Mahogany", seg=22, caps=False, uv_k=1.0)
    B.torus(P1 + d * 0.014, d, 0.0235, 0.0045, "WH_BrassBright", major=22, minor=8)
    B.torus(P1 + d * 0.152, d, 0.0185, 0.004, "WH_BrassBright", major=22, minor=8)
    B.sphere(P1 + d * 0.170, 0.010, "WH_BrassBright", seg_u=14, seg_v=8)


def desk_gauge(B, cx, cy, base_z, dial):
    # turned wooden foot + brass stem + tilted gauge capsule
    B.lathe([(0.0, 0.0), (0.0, 0.075), (0.007, 0.078), (0.014, 0.070), (0.020, 0.050), (0.028, 0.038), (0.042, 0.035), (0.056, 0.030), (0.068, 0.028), (0.068, 0.0)],
            (cx, cy, base_z), (0, 0, 1), "WH_Mahogany", seg=28, caps=False, uv_k=1.0)
    B.torus((cx, cy, base_z + 0.012), (0, 0, 1), 0.074, 0.0055, "WH_Brass", major=28, minor=8)
    C = Vector((cx, cy - 0.014, base_z + 0.140))
    t = radians(22.0)
    n = Vector((0, cos(t), sin(t)))
    B.tube([(cx, cy, base_z + 0.060), (cx, cy - 0.005, base_z + 0.095), (C - n * 0.030)], 0.018, "WH_Brass", seg=12)
    B.torus(C - n * 0.022, n, 0.037, 0.008, "WH_BrassAged", major=28, minor=8)
    housing = [(-0.052, 0.0), (-0.052, 0.030), (-0.042, 0.050), (-0.026, 0.058), (-0.010, 0.060), (0.008, 0.061), (0.014, 0.064),
               (0.018, 0.067), (0.026, 0.067), (0.031, 0.062), (0.035, 0.060), (0.037, 0.054), (0.037, 0.050)]
    B.lathe(housing, C, n, "WH_Brass", seg=36, caps=False, uv_k=2.2)
    fr = frame_facing(C + n * 0.030, n)
    u, v, w = fr[1], fr[2], fr[3]
    B.disc(C + n * 0.030, u, v, 0.0505, dial, seg=40)
    B.disc(C + n * 0.0345, u, v, 0.0495, "WH_Glass", seg=32)
    B.torus(C + n * 0.036, n, 0.0515, 0.0042, "WH_BrassBright", major=36, minor=8)
    # two tiny bezel rivets
    for s in (-1, 1):
        B.sphere(C + n * 0.016 + u * (s * 0.059), 0.004, "WH_BrassBright", seg_u=10, seg_v=6)


def build_throttle(B, cx, cy, base_z):
    # mahogany block with a brass slotted quadrant and a wooden-handled brass lever
    B.box((cx, cy, base_z + 0.018), (0.130, 0.160, 0.036), "WH_Mahogany", bevel=0.012, grain="y")
    B.box((cx, cy, base_z + 0.038), (0.110, 0.140, 0.008), "WH_BrassAged", bevel=0.004)
    cz = base_z + 0.070
    # slotted quadrant arc in the YZ plane (facing +X? no: pivot axis along X so lever swings fore/aft? keep swing in XZ plane facing driver)
    # here the lever swings left/right in XZ plane, pivot at (cx, cy, cz)
    R = 0.095
    for rr, th_ in ((R, 0.020), (R, 0.012)):
        pass
    # quadrant: a flat brass arc plate lying in XZ at y=cy, extruded along +Y
    fr = frame_facing((cx, cy - 0.012, cz), (0, 1, 0))
    o, u, v, w = fr
    a0, a1 = radians(-62), radians(62)
    outer = [(R * sin(a), R * cos(a)) for a in [a0 + (a1 - a0) * i / 14 for i in range(15)]]
    inner = [((R - 0.024) * sin(a), (R - 0.024) * cos(a)) for a in [a1 - (a1 - a0) * i / 14 for i in range(15)]]
    B.extrude(outer + inner, fr, 0.020, "WH_Brass")
    # arc slot (dark inset) following the quadrant
    for i in range(11):
        a = a0 + 0.06 + (a1 - a0 - 0.12) * i / 10
        B.box(o + w * 0.021 + (u * sin(a) + v * cos(a)) * (R - 0.012), (0.016, 0.007, 0.004), "WH_Soot", bevel=0.0015, rot=(0, -math.degrees(a), 0))
    # lever
    ang = radians(-28.0)
    d = Vector((sin(ang), 0.0, cos(ang)))
    P0 = Vector((cx, cy + 0.020, cz))
    M = basis_matrix(d, (0, 1, 0))
    B.box(P0 + d * 0.085, (0.205, 0.014, 0.010), "WH_BrassBright", bevel=0.004, rot=M)
    B.box(P0 + d * 0.075 + Vector((0, 0.008, 0)), (0.17, 0.007, 0.008), "WH_Brass", bevel=0.003, rot=M)
    B.lathe([(0, 0.0), (0, 0.024), (0.006, 0.026), (0.014, 0.022), (0.022, 0.016), (0.030, 0.008), (0.034, 0.0)], P0, (0, 1, 0), "WH_Brass", seg=20, caps=True)
    P1 = P0 + d * 0.190
    grip = [(0.0, 0.0), (0.0, 0.018), (0.008, 0.021), (0.020, 0.021), (0.032, 0.016), (0.046, 0.018), (0.062, 0.023), (0.080, 0.025),
            (0.096, 0.024), (0.110, 0.020), (0.122, 0.017), (0.132, 0.012), (0.140, 0.0)]
    B.lathe(grip, P1, d, "WH_Mahogany", seg=20, caps=False, uv_k=1.0)
    B.torus(P1 + d * 0.012, d, 0.0215, 0.0042, "WH_BrassBright", major=20, minor=8)
    B.sphere(P1 + d * 0.142, 0.010, "WH_BrassBright", seg_u=14, seg_v=8)
