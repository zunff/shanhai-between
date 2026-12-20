"""
wh_bow.py — static foredeck / bulwark / hatch / bow-lantern kit that lives in front of the
wheelhouse so the helmsman never looks onto empty void when the exterior hull is hidden.
Matching the boat's coordinate contract: bow at glTF +Z (Blender -Y), deck top ~2.42 m above waterline.
Nodes are prefixed BOW_ so the engine can toggle or swap them for the full exterior hull.
"""
import math
from math import pi, sin, cos, radians
from mathutils import Vector, Matrix
from wh_core import Builder, catmull
from wh_cabin_mod import module

Y_STERN = 2.25      # attaches to the wheelhouse front wall
Y_BOW = -10.2       # stem head
Z_DECK = 2.42


def half_width(y):
    if y >= -2.0:
        return 1.52
    t = min(1.0, max(0.0, (-2.0 - y) / 8.2))
    return 1.52 * (max(0.0, 1.0 - t ** 2.2)) ** 0.6 + 0.035 * (1 - t)


def deck_z(y):
    if y >= -2.0:
        return Z_DECK
    t = min(1.0, max(0.0, (-2.0 - y) / 8.2))
    return Z_DECK + 0.11 * (t ** 1.5)


def build_bow(coll, root):
    out = []
    ys = [Y_STERN, 1.6, 0.9, 0.2, -0.4, -1.0, -1.6, -2.0, -2.5, -3.0, -3.5, -4.0, -4.5, -5.0, -5.5, -6.0, -6.5, -7.0, -7.5, -8.0, -8.4, -8.8, -9.2, -9.6, -9.9, Y_BOW]

    # ------------------------------------------------------------ deck ---------
    with module(coll, root, "BOW_Foredeck", 501, (0, 0.0, Z_DECK), out) as B:
        verts = []; faces = []; uvs = []
        for i, y in enumerate(ys):
            w = half_width(y); z = deck_z(y)
            # 8 columns across with slight camber
            for k in range(9):
                s = k / 8.0 * 2 - 1
                x = w * s
                zz = z + 0.028 * (1 - s * s)
                verts.append(Vector((x, y, zz)))
        ncol = 9
        for i in range(len(ys) - 1):
            for k in range(ncol - 1):
                a = i * ncol + k; b = a + 1; c = a + ncol; d = c + 1
                faces.append([a, c, d, b])
                for idx in (a, c, d, b):
                    p = verts[idx]
                    uvs.append((-p.y * 0.62, p.x * 0.62))
        # uvs currently per corner appended in order a,c,d,b
        uvq = [uvs[j:j + 4] for j in range(0, len(uvs), 4)]
        B.add(verts, faces, "WH_FloorWood", uvq, smooth=True, uv_k=1.0, uv_off=(0.13, 0.37))
        # deck edge fascia & dark side shell under the bulwark
        for s in (-1, 1):
            for i in range(len(ys) - 1):
                y0, y1 = ys[i], ys[i + 1]
                w0, w1 = half_width(y0) + 0.075, half_width(y1) + 0.075
                z0, z1 = deck_z(y0), deck_z(y1)
                B.quad((s * w0, y0, z0 + 0.10), (s * w1, y1, z1 + 0.10), (s * w1, y1, 1.75), (s * w0, y0, 1.75), "WH_MahoganyMatte")

    # ------------------------------------------------------------ bulwark ------
    with module(coll, root, "BOW_Bulwark", 502, (0, -4.0, 2.75), out) as B:
        H = 0.56   # bulwark height above deck
        for s in (-1, 1):
            # inner & outer faces
            for i in range(len(ys) - 1):
                y0, y1 = ys[i], ys[i + 1]
                w0, w1 = half_width(y0), half_width(y1)
                z0, z1 = deck_z(y0) + 0.02, deck_z(y1) + 0.02
                # inner (mahogany) with uv along the length
                B.add([Vector((s * w0, y0, z0)), Vector((s * w1, y1, z1)), Vector((s * w1, y1, z1 + H)), Vector((s * w0, y0, z0 + H))],
                      [[0, 1, 2, 3]], "WH_Mahogany", [[(-y0 * 0.6, z0), (-y1 * 0.6, z1), (-y1 * 0.6, z1 + H), (-y0 * 0.6, z0 + H)]], smooth=True, uv_k=1.0, uv_off=(0.3, 0.6))
                # outer (walnut)
                B.add([Vector((s * (w0 + 0.07), y0, z0 - 0.30)), Vector((s * (w1 + 0.07), y1, z1 - 0.30)), Vector((s * (w1 + 0.07), y1, z1 + H)), Vector((s * (w0 + 0.07), y0, z0 + H))],
                      [[0, 1, 2, 3]], "WH_Walnut", [[(-y0 * 0.6, z0), (-y1 * 0.6, z1), (-y1 * 0.6, z1 + H), (-y0 * 0.6, z0 + H)]], smooth=True, uv_k=1.0, uv_off=(0.7, 0.2))
                # top cap board (teak)
                B.quad((s * (w0 - 0.01), y0, z0 + H), (s * (w0 + 0.085), y0, z0 + H), (s * (w1 + 0.085), y1, z1 + H), (s * (w1 - 0.01), y1, z1 + H), "WH_Teak", uvs=[(-y0, 0), (-y0, 0.1), (-y1, 0.1), (-y1, 0)])
            # cap rail: a rounded mahogany rail following the sheer
            pts = [Vector((s * (half_width(y) + 0.045), y, deck_z(y) + H + 0.012)) for y in ys]
            B.tube(pts, 0.048, "WH_Mahogany", seg=10, up_hint=(0, 0, 1))
        # transom / stem post at the bow
        B.lathe([(0.0, 0.0), (0.0, 0.11), (0.08, 0.13), (0.25, 0.12), (0.55, 0.10), (0.85, 0.085), (1.10, 0.07), (1.24, 0.06), (1.32, 0.045), (1.38, 0.0)],
                (0.0, Y_BOW + 0.05, deck_z(Y_BOW) - 0.1), (0, 0, 1), "WH_Mahogany", seg=18, caps=False, uv_k=0.8)
        B.torus((0.0, Y_BOW + 0.05, 3.42), (0, 0, 1), 0.075, 0.016, "WH_Brass", major=24, minor=8)
        B.sphere((0.0, Y_BOW + 0.05, 3.50), (0.055, 0.055, 0.085), "WH_Brass", seg_u=18, seg_v=10)
        # brass stem band
        B.tube([Vector((0, Y_BOW + 0.05, 2.42)), Vector((0, Y_BOW + 0.10, 2.60)), Vector((0, Y_BOW + 0.14, 2.85)), Vector((0, Y_BOW + 0.15, 3.15)), Vector((0, Y_BOW + 0.15, 3.38))], 0.022, "WH_BrassAged", seg=8)

    # ------------------------------------------------------------ hatches ------
    with module(coll, root, "BOW_Hatches", 503, (0, -5.2, 2.55), out) as B:
        for (cy, ln, wd, top) in ((-4.55, 2.35, 1.62, 2.70), (-7.45, 1.75, 1.24, 2.64)):
            dz = deck_z(cy) - Z_DECK
            # teak coaming curb
            B.box((0, cy, Z_DECK + dz + 0.075), (wd, ln, 0.15), "WH_Teak", bevel=0.018, grain="y")
            B.box((0, cy, Z_DECK + dz + 0.158), (wd + 0.06, ln + 0.06, 0.040), "WH_Mahogany", bevel=0.012, grain="y")
            # rounded canvas tarp
            B.box((0, cy, Z_DECK + dz + 0.210), (wd - 0.12, ln - 0.14, 0.12), "WH_Tarp", bevel=0.055, grain="y")
            B.box((0, cy, Z_DECK + dz + 0.262), (wd - 0.34, ln - 0.34, 0.055), "WH_Tarp", bevel=0.026, grain="y")
            # rope lashings
            n = 5 if ln > 2 else 4
            for k in range(n):
                yy = cy - ln * 0.38 + k * (ln * 0.76 / (n - 1))
                pts = [Vector((-wd * 0.5 + 0.02, yy, Z_DECK + dz + 0.165)), Vector((-wd * 0.36, yy, Z_DECK + dz + 0.268)),
                       Vector((0, yy, Z_DECK + dz + 0.298)), Vector((wd * 0.36, yy, Z_DECK + dz + 0.268)), Vector((wd * 0.5 - 0.02, yy, Z_DECK + dz + 0.165))]
                B.tube(catmull(pts, 5), 0.012, "WH_Rope", seg=7)

    # ------------------------------------------------------------ fittings -----
    with module(coll, root, "BOW_Fittings", 504, (0, -5.0, 2.7), out) as B:
        # mooring bollards (turned wood posts with brass caps) along both rails
        for s in (-1, 1):
            for yy in (-3.25, -5.15, -6.85, -8.25):
                w = half_width(yy) - 0.16; z = deck_z(yy)
                B.lathe([(0.0, 0.0), (0.0, 0.085), (0.03, 0.092), (0.07, 0.078), (0.12, 0.060), (0.20, 0.056), (0.26, 0.062), (0.30, 0.078), (0.33, 0.082), (0.35, 0.070), (0.36, 0.050), (0.372, 0.0)],
                        (s * w, yy, z - 0.01), (0, 0, 1), "WH_Mahogany", seg=18, caps=False, uv_k=0.9)
                B.torus((s * w, yy, z + 0.305), (0, 0, 1), 0.083, 0.010, "WH_Brass", major=20, minor=8)
                B.sphere((s * w, yy, z + 0.375), 0.036, "WH_BrassBright", seg_u=14, seg_v=8)
        # rope coil at the port fore bollard
        yy = -5.15; xx = half_width(yy) - 0.34
        for k in range(4):
            B.torus((xx, yy, deck_z(yy) + 0.030 + k * 0.030), (0, 0, 1), 0.155 - k * 0.008, 0.022, "WH_Rope", major=28, minor=8)
        # two small brass deck vents / cleats near the bow
        for s in (-1, 1):
            yy = -8.8; w = half_width(yy) - 0.26
            B.box((s * w, yy, deck_z(yy) + 0.035), (0.09, 0.34, 0.06), "WH_BrassAged", bevel=0.018, grain="y")
            for dy in (-0.10, 0.10):
                B.cyl((s * w, yy + dy, deck_z(yy) + 0.04), (s * w, yy + dy, deck_z(yy) + 0.105), 0.028, 0.024, "WH_Brass", seg=12)
        # low brass guard rail on the bow quarter (port and starboard)
        for s in (-1, 1):
            posts = []
            for yy in (-8.55, -9.15, -9.62):
                w = half_width(yy) - 0.05; z = deck_z(yy)
                B.cyl((s * w, yy, z + 0.02), (s * w, yy, z + 0.44), 0.028, 0.024, "WH_BrassAged", seg=12)
                B.sphere((s * w, yy, z + 0.46), 0.042, "WH_Brass", seg_u=16, seg_v=8)
                B.torus((s * w, yy, z + 0.035), (0, 0, 1), 0.048, 0.012, "WH_BrassAged", major=18, minor=8)
                posts.append(Vector((s * w, yy, z + 0.40)))
            B.tube(catmull(posts, 6), 0.026, "WH_Brass", seg=10)

    # ------------------------------------------------------------ bow lantern --
    with module(coll, root, "BOW_Lantern", 505, (-0.52, -8.6, 3.05), out) as B:
        # carved post with a curved bracket arm reaching over the bow (starboard side, peeks through the wheel)
        px, py = -0.78, -8.35
        zz = deck_z(py)
        B.lathe([(0.0, 0.0), (0.0, 0.060), (0.04, 0.070), (0.10, 0.050), (0.20, 0.040), (0.62, 0.034), (0.72, 0.040), (0.80, 0.052), (0.88, 0.040), (0.95, 0.024), (1.02, 0.0)],
                (px, py, zz), (0, 0, 1), "WH_Mahogany", seg=16, caps=False, uv_k=0.9)
        B.torus((px, py, zz + 0.80), (0, 0, 1), 0.054, 0.010, "WH_Brass", major=20, minor=8)
        sx = 1.0 if px > 0 else -1.0
        arm = catmull([(px, py, zz + 0.98), (px + sx * 0.03, py - 0.06, zz + 1.10), (px + sx * 0.14, py - 0.16, zz + 1.13), (px + sx * 0.28, py - 0.24, zz + 1.08), (px + sx * 0.36, py - 0.26, zz + 1.00)], 8)
        B.tube(arm, 0.026, "WH_Mahogany", seg=10)
        # hanging lantern body
        lx, ly = px + sx * 0.36, py - 0.26
        topz = zz + 0.995
        B.torus((lx, ly, topz), (0, 1, 0), 0.022, 0.006, "WH_Brass", major=18, minor=8)
        body = [(topz - 0.145, 0.0), (topz - 0.145, 0.060), (topz - 0.155, 0.086), (topz - 0.185, 0.120), (topz - 0.230, 0.146), (topz - 0.275, 0.150),
                (topz - 0.315, 0.128), (topz - 0.345, 0.094), (topz - 0.358, 0.070), (topz - 0.372, 0.0)]
        B.lathe(body, (lx, ly, 0.0), (0, 0, 1), "WH_LanternSilkBow", seg=32, caps=False, unit_uv=True, u_off=-0.25)
        B.lathe([(topz - 0.128, 0.0), (topz - 0.128, 0.078), (topz - 0.138, 0.084), (topz - 0.150, 0.074), (topz - 0.160, 0.050), (topz - 0.168, 0.028), (topz - 0.175, 0.0)],
                (lx, ly, 0.0), (0, 0, 1), "WH_Brass", seg=28, caps=False)
        B.lathe([(topz - 0.402, 0.0), (topz - 0.402, 0.022), (topz - 0.392, 0.040), (topz - 0.380, 0.064), (topz - 0.368, 0.074), (topz - 0.359, 0.074), (topz - 0.350, 0.064), (topz - 0.350, 0.0)],
                (lx, ly, 0.0), (0, 0, 1), "WH_Brass", seg=28, caps=False)
        for k in range(6):
            a = k * pi / 3
            B.tube([Vector((lx + 0.084 * sin(a) * -1, ly + 0.084 * cos(a), topz - 0.152)), Vector((lx + 0.151 * sin(a) * -1, ly + 0.151 * cos(a), topz - 0.250)),
                    Vector((lx + 0.094 * sin(a) * -1, ly + 0.094 * cos(a), topz - 0.345))], 0.0044, "WH_BrassAged", seg=6)
        # mini tassel
        B.sphere((lx, ly, topz - 0.420), 0.017, "WH_Brass", seg_u=14, seg_v=8)
        B.lathe([(topz - 0.490, 0.0), (topz - 0.490, 0.010), (topz - 0.466, 0.025), (topz - 0.443, 0.027), (topz - 0.427, 0.024), (topz - 0.422, 0.017), (topz - 0.422, 0.0)],
                (lx, ly, 0.0), (0, 0, 1), "WH_RopeRed", seg=20, caps=False)
    return out
