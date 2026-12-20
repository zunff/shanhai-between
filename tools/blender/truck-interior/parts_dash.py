# -*- coding: utf-8 -*-
"""SHANHAI heavy-truck cab interior — dashboard, binnacle, centre stack, console, steering wheel.
Design coordinates = glTF frame: +X vehicle left, +Y up, +Z forward (metres).
The steering wheel is built in its own local frame (x = vehicle left, y = wheel-up, z = along
the steering column AWAY from the driver); see build_steering_wheel().
"""
import math
from cabkit import *
from parts_shell import EYE, WHEEL_C, WHEEL_TILT, WHEEL_R, linspace


def norm(v):
    return vnorm(v)


def frame_rot(right, up, normal):
    """Rotation matrix for Geo.box(rot=...): p_world = rot @ p_local, so the COLUMNS are the
    local axes (right, up, normal) expressed in design space."""
    return ((right[0], up[0], normal[0]),
            (right[1], up[1], normal[1]),
            (right[2], up[2], normal[2]))


def sp_frame(normal, hint=(0, 1, 0)):
    n = vnorm(normal)
    up = vnorm(vsub(hint, vmul(n, vdot(hint, n))))
    right = vnorm(vcross(up, n))
    return right, up, n


def face_toward_eye(center, eye=EYE):
    return vnorm(vsub(eye, center))


# ============================================================================ dashboard pad
def dash_zr(x):
    """z of the rear edge of the dash top as a function of x."""
    if x >= 0.30:
        return 2.80
    if x >= -0.07:
        return 2.71 + 0.09 * smoothstep((x + 0.07) / 0.37)
    return 2.71 - 0.03 * smoothstep((-0.07 - x) / 0.35)


ROLL_PROF = [(0.000, 2.452), (-0.011, 2.436), (-0.021, 2.402), (-0.025, 2.355), (-0.022, 2.305),
             (-0.010, 2.258), (0.010, 2.214), (0.038, 2.178), (0.075, 2.152), (0.125, 2.132)]


def dash_face_z(x, y):
    """z of the dash roll / rear face at height y (front surface of the pad)."""
    zr = dash_zr(x)
    for i in range(len(ROLL_PROF) - 1):
        y0, y1 = ROLL_PROF[i][1], ROLL_PROF[i + 1][1]
        if y1 <= y <= y0:
            t = (y - y0) / (y1 - y0)
            return zr + lerp(ROLL_PROF[i][0], ROLL_PROF[i + 1][0], t)
    return zr - 0.02


def build_dashboard(g):
    xs = linspace(-1.165, 1.165, 31)

    # ---------------- top pad (SoftTouch, matte anti-glare)
    rings = []
    for x in xs:
        zr = dash_zr(x)
        t = (x / 1.165)
        drop = 0.020 * (abs(t) ** 6)
        ring = []
        for k in range(13):
            u = k / 12.0
            z = lerp(3.088, zr - 0.004, u)
            y = 2.476 + 0.011 * math.sin(math.pi * u * 0.92) - 0.024 * (u ** 3) - drop
            ring.append((x, y, z))
        rings.append(ring)
    g.grid(rings, "SoftTouch", smooth=True)

    # ---------------- navy leather roll + rear face
    roll_prof = ROLL_PROF
    def roll_ring(x, off=0.0):
        zr = dash_zr(x)
        t = x / 1.165
        drop = 0.020 * (abs(t) ** 6)
        out = []
        for (dz, y) in roll_prof:
            # slight outward offset from the centre for stitching/inlays
            out.append((x, y - drop + off * 0.4, zr + dz - off))
        return out
    rings = [roll_ring(x) for x in xs]
    g.loft(rings, "Leather_Navy", closed=False, caps=(False, False), smooth=True)
    # the ribbon is open at the top/bottom; add a closing underside toward the firewall
    low_rings = []
    for x in xs:
        zr = dash_zr(x)
        t = x / 1.165
        drop = 0.020 * (abs(t) ** 6)
        ring = [(x, 2.132 - drop, zr + 0.125), (x, 2.085 - 0.3 * drop, zr + 0.20), (x, 2.040, zr + 0.30), (x, 1.995, zr + 0.42)]
        low_rings.append(ring)
    g.grid(low_rings, "SoftTouch", smooth=True)

    # rounded end caps at both ends of the dash (blend into doors / A-pillar bases)
    for side in (1, -1):
        x0 = side * 1.165
        ring_pts = []
        # sample the roll outline at the end and pull a cap forward/outward
        zr = dash_zr(side * 1.16)
        prof = [(3.088, 2.476 - 0.02)] + [(zr + dz, y - 0.02) for dz, y in roll_prof] + [(zr + 0.42, 1.995)]
        for k in range(5):
            u = k / 4.0
            s = 0.30 + 0.70 * math.sin(u * math.pi * 0.5)
            pts = [(x0 + side * 0.055 * math.sin(u * math.pi * 0.5), 2.26 + (y - 2.26) * s, 2.86 + (z - 2.86) * s - 0.015 * u) for (z, y) in prof]
            ring_pts.append(pts)
        g.loft(ring_pts, "Leather_Navy", closed=True, caps=(False, True), smooth=True)

    # ---------------- brushed-aluminium inlay band along the dash face
    xs_band = linspace(-1.10, 1.10, 45)
    for (yc, hh, mat, zoff, thick) in [(2.338, 0.0065, "Alu_Brushed", -0.0045, 0.004),
                                       (2.286, 0.0028, "Em_AmberDim", -0.0035, 0.003)]:
        pts_top = [(x, yc + hh, dash_face_z(x, yc) + zoff) for x in xs_band]
        pts_bot = [(x, yc - hh, dash_face_z(x, yc) + zoff) for x in xs_band]
        grid = [[p, q] for p, q in zip(pts_top, pts_bot)]
        g.grid(grid, mat, smooth=True)

    # ---------------- cream double stitching along the roll
    for (yy, mat, rad, dash, gap) in [(2.418, "Thread_Cream", 0.0018, 0.013, 0.008), (2.386, "Thread_Cream", 0.0018, 0.013, 0.008)]:
        sp = [(x, yy, dash_face_z(x, yy) - 0.003) for x in linspace(-1.09, 1.09, 130)]
        stitch_polyline(g, sp, mat, radius=rad, dash=dash, gap=gap)
    # orange accent stitch row lower on the roll
    sp = [(x, 2.242, dash_face_z(x, 2.242) - 0.003) for x in linspace(-1.06, 1.06, 120)]
    stitch_polyline(g, sp, "Thread_Orange", radius=0.0018, dash=0.013, gap=0.008)

    # ---------------- ambient light line tucked under the roll lip
    xs_amb = linspace(-1.08, 1.08, 60)
    # dark recess strip
    grid = []
    for x in xs_amb:
        y0, y1 = 2.196, 2.176
        grid.append([(x, y1, dash_face_z(x, 2.19) + 0.010), (x, y0, dash_face_z(x, 2.19) + 0.004)])
    g.grid(grid, "Piano_Black", smooth=True)
    path = [(x, 2.187, dash_face_z(x, 2.19) + 0.011) for x in xs_amb]
    g.tube(path, 0.0058, "Em_Amber", seg=7, caps=True)

    # ---------------- defroster grille along the windscreen base
    g.rbox((0.02, 2.489, 3.045), (1.92, 0.010, 0.036), "Plastic_Charcoal", rot=((1, 0, 0), (0, 1, 0.0), (0, 0, 1)), bevel=0.004, seg=1)
    for k in range(46):
        xx = -0.92 + k * 0.041
        g.rbox((xx, 2.494, 3.045), (0.018, 0.006, 0.030), "Rubber", bevel=0.002, seg=1)
    # passenger-side speaker grille on the top pad
    for (xx, rr) in [(-0.72, 0.085), (-0.95, 0.060)]:
        c = (xx, 2.4805, 2.86)
        torus_ring(g, c, (1, 0, 0), (0, 0, 1), (0, 1, 0), rr, 0.0035, "Chrome_Dark", seg_major=32, seg_minor=5)
        g.disc((c[0], c[1] + 0.001, c[2]), (0, 1, 0), rr - 0.004, "Alcantara_Dark", seg=32, up=(0, 0, 1))
        for frac in (0.35, 0.65, 0.9):
            torus_ring(g, (c[0], c[1] + 0.0025, c[2]), (1, 0, 0), (0, 0, 1), (0, 1, 0), rr * frac, 0.0016, "Plastic_Charcoal", seg_major=28, seg_minor=4)

    # ---------------- soft-touch knee pads under the dash (driver + passenger)
    for xx in (0.58, -0.58):
        g.rbox((xx, 2.085, 2.93), (0.56, 0.10, 0.06), "Leather_Navy", bevel=0.028, seg=2)
        # small footwell lamp
        g.rbox((xx + 0.22, 2.032, 2.90), (0.07, 0.010, 0.016), "Em_AmberDim", bevel=0.004, seg=1)


def build_dash_extras(geos):
    """Separately pivoted dash accessories: round vents, start button, passenger grab handle and wordmark.
    geos: dict with keys vent_dl, vent_r, vent_pl, vent_pr, start, pax."""
    # driver-left vent
    c = (0.975, 2.345, dash_face_z(0.975, 2.345) - 0.012)
    build_round_vent(geos["vent_dl"], c, face_toward_eye(c), 0.050)
    # vent right of the binnacle
    c = (0.205, 2.385, dash_face_z(0.205, 2.385) - 0.010)
    build_round_vent(geos["vent_r"], c, face_toward_eye(c), 0.044)
    # start / stop button left of the binnacle
    c = (0.900, 2.430, dash_face_z(0.900, 2.430) - 0.005)
    build_start_button(geos["start"], c, face_toward_eye(c), 0.023)
    # passenger vents
    for xx, key in ((-0.50, "vent_pl"), (-0.97, "vent_pr")):
        c = (xx, 2.345, dash_face_z(xx, 2.345) - 0.010)
        build_round_vent(geos[key], c, face_toward_eye(c), 0.052 if xx < -0.7 else 0.050)
    # passenger grab handle + wordmark
    g = geos["pax"]
    hc = (-0.73, 2.34, dash_face_z(-0.73, 2.34) - 0.052)
    hp = [(hc[0] - 0.17, hc[1] - 0.004, hc[2] + 0.010), (hc[0] - 0.11, hc[1], hc[2] - 0.010), (hc[0], hc[1] + 0.002, hc[2] - 0.016),
          (hc[0] + 0.11, hc[1], hc[2] - 0.010), (hc[0] + 0.17, hc[1] - 0.004, hc[2] + 0.010)]
    g.tube(hp, 0.018, "Leather_Charcoal", seg=12, caps=True)
    for e in (hp[0], hp[-1]):
        g.cyl((e[0], e[1], e[2] + 0.03), e, 0.022, 0.026, "Alu_Brushed", seg=14)
    wm_c = (-0.40, 2.395, dash_face_z(-0.40, 2.395) - 0.006)
    g.text("SHANHAI", wm_c, (-1, 0, 0.0), (0, 1, 0), "Alu_Satin", size=0.030, font="bold", spacing=1.35, extrude=0.0014, normal=(0, 0, -1))
    g.text("山海物流", (wm_c[0], wm_c[1] - 0.038, wm_c[2] - 0.001), (-1, 0, 0), (0, 1, 0), "Thread_Orange", size=0.023,
           font="cn", spacing=1.45, extrude=0.0010, normal=(0, 0, -1))


# ============================================================================ vents & buttons
def build_round_vent(g, center, normal, r=0.05, depth=0.030, vanes=6):
    n = vnorm(normal)
    up = vnorm(vsub((0, 1, 0), vmul(n, n[1])))
    right = vnorm(vcross(up, n))
    # recessed dark barrel (from rim backwards)
    rings = []
    for (rr, dd) in [(r - 0.006, 0.012), (r - 0.011, 0.000), (r - 0.014, -0.012), (r - 0.018, -depth), (r * 0.55, -depth - 0.006)]:
        c = vadd(center, vmul(n, dd))
        rings.append([vadd(c, vadd(vmul(right, rr * math.cos(2 * math.pi * k / 28)), vmul(up, rr * math.sin(2 * math.pi * k / 28)))) for k in range(28)])
    g.loft(rings, "Alcantara_Dark", closed=True, caps=(False, True), smooth=True)
    # chrome bezel ring
    torus_ring(g, vadd(center, vmul(n, 0.010)), right, up, n, r - 0.007, 0.0075, "Alu_Brushed", seg_major=36, seg_minor=8)
    torus_ring(g, vadd(center, vmul(n, 0.016)), right, up, n, r - 0.012, 0.0022, "Chrome", seg_major=36, seg_minor=6)
    # vanes: slightly twisted radial fins
    for k in range(vanes):
        ang = 2 * math.pi * k / vanes + 0.25
        radial = vadd(vmul(right, math.cos(ang)), vmul(up, math.sin(ang)))
        tang = vadd(vmul(right, -math.sin(ang)), vmul(up, math.cos(ang)))
        r0, r1 = r * 0.20, r - 0.020
        pts = []
        for j in range(4):
            rr = lerp(r0, r1, j / 3.0)
            sweep = 0.010 * (j / 3.0 - 0.5)
            c = vadd(vadd(center, vmul(radial, rr)), vadd(vmul(tang, sweep), vmul(n, 0.004 - 0.006 * (rr / r1))))
            pts.append(c)
        g.tube(pts, 0.0032, "Alu_Satin", seg=5, caps=True)
    # centre hub
    hubc = vadd(center, vmul(n, -0.004))
    g.cyl(hubc, vadd(hubc, vmul(n, 0.014)), 0.011, 0.009, "Chrome", seg=14)
    g.disc(vadd(hubc, vmul(n, 0.0142)), n, 0.008, "Piano_Black", seg=14, up=up)
    # thumb tab on the rim
    tabc = vadd(center, vadd(vmul(up, r - 0.010), vmul(n, 0.011)))
    g.rbox(tabc, (0.018, 0.008, 0.012), "Chrome", rot=frame_rot(right, up, n), bevel=0.003, seg=1)


def build_start_button(g, center, normal, r=0.024):
    n = vnorm(normal)
    up = vnorm(vsub((0, 1, 0), vmul(n, n[1])))
    right = vnorm(vcross(up, n))
    rot = frame_rot(right, up, n)
    g.cyl(vadd(center, vmul(n, -0.004)), vadd(center, vmul(n, 0.006)), r + 0.008, r + 0.006, "Alu_Brushed", seg=24)
    torus_ring(g, vadd(center, vmul(n, 0.008)), right, up, n, r + 0.004, 0.0025, "Chrome", seg_major=28, seg_minor=6)
    # glowing ring
    torus_ring(g, vadd(center, vmul(n, 0.008)), right, up, n, r - 0.001, 0.0022, "Em_Amber", seg_major=28, seg_minor=6)
    # inner button
    g.cyl(vadd(center, vmul(n, 0.003)), vadd(center, vmul(n, 0.008)), r - 0.003, r - 0.005, "Piano_Black", seg=24)
    # power icon (arc + bar) on the face
    pc = vadd(center, vmul(n, 0.0086))
    for k in range(20):
        a = math.radians(120 + k * 12)
        p = vadd(pc, vadd(vmul(right, (r - 0.010) * math.cos(a)), vmul(up, (r - 0.010) * math.sin(a))))
        if k == 0:
            prev = p
        g.tube([prev, p], 0.0017, "Em_WarmWhite", seg=5, caps=False)
        prev = p
    g.tube([vadd(pc, vmul(up, 0.002)), vadd(pc, vmul(up, r - 0.008))], 0.0017, "Em_WarmWhite", seg=5, caps=True)
    # label above
    g.text("START", vadd(center, vadd(vmul(up, r + 0.016), vmul(n, 0.0015))), right, up, "Alu_Satin", size=0.0105, font="bold",
           spacing=1.25, extrude=0.0006, normal=n)
    g.text("STOP", vadd(center, vadd(vmul(up, -r - 0.016), vmul(n, 0.0015))), right, up, "Alu_Satin", size=0.0105, font="bold",
           spacing=1.25, extrude=0.0006, normal=n)


# ============================================================================ instrument binnacle
def build_binnacle(g, gd):
    n = vnorm((0.0, 0.13, -0.9915))
    up = vnorm((0.0, 0.9915, 0.13))
    right = (-1.0, 0.0, 0.0)
    cb = (0.58, 2.606, 2.946)
    rot = frame_rot(right, up, n)

    def ring(a, b, d, e=3.5, nn=60):
        c = vadd(cb, vmul(n, d))
        out = []
        for (u, v) in superellipse_pts(a, b, n=nn, e=e):
            out.append(vadd(c, vadd(vmul(right, u), vmul(up, v))))
        return out

    # inner well (matte black): back -> front lip
    g.loft([ring(0.246, 0.112, -0.060), ring(0.248, 0.114, 0.000), ring(0.252, 0.118, 0.028)], "Alcantara_Dark",
           closed=True, caps=(True, False), smooth=True)
    # soft leather front bezel: inner -> mid -> outer
    g.loft([ring(0.252, 0.118, 0.028), ring(0.262, 0.127, 0.034), ring(0.286, 0.147, 0.030)], "Leather_Cream",
           closed=True, caps=(False, False), smooth=True)
    # brushed alu inlay ring
    g.loft([ring(0.287, 0.148, 0.0315), ring(0.295, 0.155, 0.0295)], "Alu_Brushed", closed=True, caps=(False, False), smooth=True)
    # outer navy hood, rolling back into the dash top
    g.loft([ring(0.295, 0.155, 0.0295), ring(0.310, 0.168, 0.018), ring(0.330, 0.187, -0.015),
            ring(0.348, 0.204, -0.075), ring(0.352, 0.208, -0.110)], "Leather_Navy", closed=True, caps=(False, False), smooth=True)
    # cream stitching around the bezel front (closed loop)
    loop = ring(0.279, 0.141, 0.0355, nn=72)
    stitch_polyline(g, loop + [loop[0]], "Thread_Cream", radius=0.0018, dash=0.013, gap=0.008)
    # orange pinstripe on the hood outer
    loop2 = ring(0.303, 0.161, 0.0215, nn=64)
    g.tube(loop2 + [loop2[0]], 0.0024, "Accent_Orange", seg=5, caps=False)

    # screen glass surround (inside the well) and the emissive display
    sc_c = vadd(cb, vmul(n, -0.042))
    # dark glass plate slightly larger than the active area
    gd.rbox(sc_c, (0.478, 0.206, 0.008), "Piano_Black", rot=rot, bevel=0.006, seg=2)
    # active emissive area 0.452 x 0.180
    decal(gd, vadd(cb, vmul(n, -0.0365)), right, up, 0.452, 0.180, "UI_Cluster")
    # thin silver line under screen (telltale bar)
    gd.rbox(vadd(cb, vadd(vmul(up, -0.104), vmul(n, -0.004))), (0.30, 0.004, 0.006), "Chrome_Dark", rot=rot, bevel=0.0015, seg=1)
    for k in range(5):
        col = "Em_Green" if k < 3 else "Plastic_Satin"
        gd.rbox(vadd(cb, vadd(vadd(vmul(up, -0.104), vmul(right, (k - 2) * 0.018)), vmul(n, -0.0005))), (0.008, 0.0035, 0.003), col, rot=rot, bevel=0.001, seg=1)


# ============================================================================ centre stack
class StackFrame:
    def __init__(self):
        self.o = (-0.07, 2.40, 2.67)
        self.n = vnorm((0.542, 0.172, -0.822))
        self.up = vnorm(vsub((0, 1, 0), vmul(self.n, self.n[1])))
        self.right = vnorm(vcross(self.up, self.n))
        self.rot = frame_rot(self.right, self.up, self.n)

    def p(self, u, v, w):
        return vadd(self.o, vadd(vadd(vmul(self.right, u), vmul(self.up, v)), vmul(self.n, w)))


def build_stack(g, gdisp, sf, vent_l, vent_r):
    p = sf.p
    rot = sf.rot
    right, up, n = sf.right, sf.up, sf.n

    # ---------------- tower body (rounded slab that ends just below the toggle row)
    prof = [(-0.172, 0.110, 0.022), (-0.162, 0.160, 0.046), (-0.140, 0.186, 0.064), (-0.075, 0.197, 0.074),
            (0.02, 0.198, 0.076), (0.14, 0.198, 0.076), (0.26, 0.198, 0.076), (0.34, 0.196, 0.073),
            (0.390, 0.188, 0.064), (0.412, 0.170, 0.048), (0.422, 0.138, 0.026)]
    rings = []
    for (v, a, b) in prof:
        ring = []
        for (uu, ww) in superellipse_pts(a, b, n=40, e=4.0):
            ring.append(p(uu, v, ww - b))
        rings.append(ring)
    g.loft(rings, "Leather_Charcoal", closed=True, caps=(True, True), smooth=True)

    # ---------------- piano-navy front face plate
    g.rbox(p(0, -0.022, 0.006), (0.352, 0.286, 0.010), "Piano_Navy", rot=rot, bevel=0.012, seg=3)
    # brushed-aluminium hairline under the vents
    g.rbox(p(0, 0.076, 0.012), (0.318, 0.004, 0.006), "Alu_Brushed", rot=rot, bevel=0.0015, seg=1)

    # ---------------- floating display housing (separate MOD_Center_Display geo)
    gd = gdisp
    su, sv = 0.0, 0.255
    gd.rbox(p(su, sv, 0.006), (0.372, 0.252, 0.050), "Piano_Black", rot=rot, bevel=0.034, seg=4)
    loop = [p(su + uu, sv + vv, 0.046) for (uu, vv) in superellipse_pts(0.186, 0.126, n=72, e=4.2)]
    gd.tube(loop + [loop[0]], 0.0032, "Alu_Brushed", seg=6, closed=False)

    def rring(a, b, w, nn=64, e=4.2):
        return [p(su + uu, sv + vv, w) for (uu, vv) in superellipse_pts(a, b, n=nn, e=e)]
    gd.loft([rring(0.184, 0.124, 0.044), rring(0.176, 0.117, 0.048), rring(0.160, 0.100, 0.047), rring(0.156, 0.095, 0.037)],
            "Piano_Black", closed=True, caps=(False, False), smooth=True)
    loop_o = [p(su + uu, sv + vv, 0.0488) for (uu, vv) in superellipse_pts(0.169, 0.109, n=64, e=4.2) if vv < -0.092]
    loop_o.sort(key=lambda q: q[0])
    gd.tube(loop_o, 0.0014, "Accent_Orange", seg=5, caps=True)
    decal(gd, p(su, sv, 0.045), right, up, 0.310, 0.194, "UI_Center")
    gd.text("SHANHAI", p(su, sv - 0.1105, 0.0492), right, up, "Alu_Satin", size=0.0175, font="bold", spacing=1.5,
            extrude=0.0008, normal=n)

    # ---------------- slim centre vents (separate modules)
    build_slim_vent(vent_l, sf, -0.085, 0.100, 0.142, 0.034)
    build_slim_vent(vent_r, sf, 0.085, 0.100, 0.142, 0.034)

    # ---------------- piano-key row (5 backlit keys from the switches atlas)
    key_w, key_h, key_gap = 0.056, 0.042, 0.0045
    for i in range(5):
        ucen = (i - 2) * (key_w + key_gap)
        vcen = 0.050
        g.rbox(p(ucen, vcen, 0.016), (key_w, key_h, 0.016), "Plastic_Charcoal", rot=rot, bevel=0.0045, seg=2)
        g.rbox(p(ucen, vcen, 0.0255), (key_w - 0.003, key_h - 0.003, 0.004), "Piano_Black", rot=rot, bevel=0.0025, seg=2)
        uv = g.sub_uv(i * 128, 0, (i + 1) * 128, 160, 1024, 160, margin=0.004)
        decal(g, p(ucen, vcen, 0.0282), right, up, key_w - 0.005, key_h - 0.005, "UI_Switches", uv=uv)

    # ---------------- climate strip (wider so both temp read-outs stay legible)
    g.rbox(p(0, 0.004, 0.016), (0.264, 0.046, 0.008), "Piano_Black", rot=rot, bevel=0.006, seg=2)
    decal(g, p(0, 0.004, 0.0208), right, up, 0.250, 0.0365, "UI_Climate")
    for sx in (-1, 1):
        g.tube([p(sx * 0.136, 0.004, 0.017), p(sx * 0.136, 0.032, 0.017)], 0.0014, "Alu_Satin", seg=5, caps=True)

    # ---------------- twin rotary knobs + centre shortcut buttons
    for ucen in (-0.126, 0.126):
        build_knob(g, sf, ucen, -0.090, 0.0225, depth=0.020)
    for k, ucen in enumerate((-0.038, 0.0, 0.038)):
        g.rbox(p(ucen, -0.088, 0.016), (0.026, 0.022, 0.010), "Plastic_Satin", rot=rot, bevel=0.004, seg=2)
        g.rbox(p(ucen, -0.095, 0.0215), (0.010, 0.0032, 0.002), "Em_Amber" if k == 1 else "Em_WarmWhite", rot=rot, bevel=0.001, seg=1)
        g.rbox(p(ucen, -0.074, 0.0128), (0.016, 0.0022, 0.001), "Alu_Satin", rot=rot, bevel=0.0008, seg=1)

    # ---------------- rocker switch row (6 aircraft-style toggles) at the foot of the stack
    for k in range(6):
        ucen = (k - 2.5) * 0.050
        vcen = -0.136
        g.rbox(p(ucen, vcen, 0.013), (0.038, 0.028, 0.008), "Piano_Black", rot=rot, bevel=0.005, seg=2)
        tilt = 0.22 if k % 2 == 0 else -0.22
        a = math.cos(tilt)
        s_ = math.sin(tilt)
        rrot = frame_rot(right, vadd(vmul(up, a), vmul(n, s_)), vadd(vmul(n, a), vmul(up, -s_)))
        g.rbox(p(ucen, vcen, 0.023), (0.020, 0.026, 0.014), "Alu_Satin", rot=rrot, bevel=0.004, seg=2)
        g.rbox(p(ucen, vcen + 0.005, 0.0315), (0.014, 0.009, 0.003), "Piano_Black", rot=rrot, bevel=0.0015, seg=1)
        led = "Em_Amber" if k in (0, 2, 4) else "Plastic_Satin"
        g.rbox(p(ucen, vcen + 0.0225, 0.0115), (0.010, 0.003, 0.002), led, rot=rot, bevel=0.001, seg=1)
    g.text("EXH BRAKE", p(-0.095, -0.158, 0.0112), right, up, "Alu_Satin", size=0.0074, font="bold", spacing=1.3, extrude=0.0004, normal=n)
    g.text("HILL DESCENT", p(0.090, -0.158, 0.0112), right, up, "Alu_Satin", size=0.0074, font="bold", spacing=1.3, extrude=0.0004, normal=n)

    # ---------------- bottom lip with satin inlay and amber under-glow (bridges onto the console deck)
    g.rbox(p(0, -0.170, 0.008), (0.250, 0.007, 0.016), "Alu_Brushed", rot=rot, bevel=0.003, seg=2)
    g.tube([p(uu, -0.166, 0.016) for uu in linspace(-0.14, 0.14, 9)], 0.0036, "Em_Amber", seg=6, caps=True)


def build_slim_vent(g, sf, ucen, vcen, width, height):
    p = sf.p
    rot = sf.rot
    right, up, n = sf.right, sf.up, sf.n
    # chrome outer frame (superellipse loft into a rim)
    def rr(a, b, w):
        return [p(ucen + u, vcen + v, w) for (u, v) in superellipse_pts(a, b, n=36, e=4.5)]
    g.loft([rr(width / 2 - 0.006, height / 2, 0.006), rr(width / 2, height / 2 + 0.002, 0.010), rr(width / 2, height / 2 + 0.002, 0.014),
            rr(width / 2 - 0.004, height / 2 - 0.002, 0.015), rr(width / 2 - 0.008, height / 2 - 0.005, 0.011)], "Alu_Brushed",
           closed=True, caps=(False, False), smooth=True)
    # dark cavity
    g.rbox(p(ucen, vcen, 0.005), (width - 0.010, height - 0.008, 0.008), "Alcantara_Dark", rot=rot, bevel=0.006, seg=2)
    # horizontal slats
    for k in range(4):
        dv = vcen + (k - 1.5) * (height - 0.012) / 4.2
        g.rbox(p(ucen, dv, 0.011), (width - 0.018, 0.0028, 0.009), "Piano_Black" if k % 2 else "Plastic_Satin", rot=rot, bevel=0.0012, seg=1)
    # chrome thumb tab
    g.rbox(p(ucen + 0.028, vcen - 0.002, 0.016), (0.012, height - 0.006, 0.009), "Alu_Satin", rot=rot, bevel=0.004, seg=2)
    g.rbox(p(ucen + 0.028, vcen - 0.002, 0.0208), (0.003, height - 0.018, 0.002), "Chrome", rot=rot, bevel=0.0008, seg=1)
    # tiny orange indicator at the left
    g.rbox(p(ucen - width / 2 + 0.010, vcen + height / 2 - 0.006, 0.014), (0.004, 0.004, 0.002), "Em_AmberDim", rot=rot, bevel=0.001, seg=1)


def build_knob(g, sf, ucen, vcen, r, depth=0.026, mat_body="Alu_Satin", mat_cap="Piano_Black"):
    p = sf.p
    right, up, n = sf.right, sf.up, sf.n
    rot = sf.rot
    # base chrome ring
    torus_ring(g, p(ucen, vcen, 0.016), right, up, n, r + 0.0025, 0.0028, "Chrome", seg_major=28, seg_minor=7)
    # knurled barrel (corrugated loft)
    rings = []
    for (ww, rr, off) in [(0.012, r, 0), (0.016, r + 0.0015, 0), (0.024, r + 0.0015, 0), (0.026, r, 0)]:
        ring = []
        nn = 48
        for k in range(nn):
            a = 2 * math.pi * k / nn
            rr2 = rr + (0.0013 if (k % 2 == 0 and ww > 0.015 and ww < 0.025) else 0.0)
            ring.append(p(ucen + rr2 * math.cos(a), vcen + rr2 * math.sin(a), ww))
        rings.append(ring)
    g.loft(rings, mat_body, closed=True, caps=(False, False), smooth=True)
    # cap
    g.cyl(p(ucen, vcen, 0.0255), p(ucen, vcen, 0.0295), r - 0.002, r - 0.004, mat_cap, seg=32, cap_mat=mat_cap)
    torus_ring(g, p(ucen, vcen, 0.0300), right, up, n, r - 0.0065, 0.0013, "Chrome", seg_major=28, seg_minor=5)
    # illuminated index tick
    g.rbox(p(ucen, vcen + r - 0.0075, 0.0302), (0.0035, 0.008, 0.002), "Em_Amber", rot=rot, bevel=0.0008, seg=1)


# ============================================================================ centre console
def build_console(g, gphone):
    """Centre console bridge between the seats, rising to the foot of the stack.
    The visible deck carries the rotary gear selector, EPB / AutoHold keys, wireless-charging
    phone tray and twin cupholders; USB-C + 12V sit on the driver-side flank."""
    xc = -0.015
    zs = linspace(2.36, 2.79, 16)
    rings = []
    for z in zs:
        if z < 2.56:
            top = lerp(1.98, 2.238, smoothstep((z - 2.36) / 0.20))
        else:
            top = 2.238 + 0.010 * math.sin(math.pi * clamp((z - 2.56) / 0.23))
        hw = 0.298
        bot = 1.40
        cy = (top + bot) * 0.5 - 0.02
        prof = superellipse_pts(hw, (top - bot) * 0.5 - 0.02, n=40, e=4.6)
        ring = []
        for (u, v) in prof:
            ring.append((xc + u, cy + v + 0.02, z))
        rings.append(ring)
    g.loft(rings, "Leather_Navy", closed=True, caps=(True, True), smooth=True)

    # ---------------- rear finishing panel (faces the seats; visible in the rear overview)
    rrot = ((1, 0, 0), (0, 0.99, 0.14), (0, -0.14, 0.99))
    g.rbox((xc, 2.045, 2.436), (0.46, 0.34, 0.05), "Leather_Charcoal", rot=rrot, bevel=0.036, seg=3)
    g.rbox((xc, 2.10, 2.466), (0.34, 0.018, 0.010), "Alu_Brushed", rot=rrot, bevel=0.003, seg=1)
    g.text("SHANHAI", (xc, 2.045, 2.468), (-1, 0, 0), (0, 0.99, 0.14), "Alu_Satin", size=0.030, font="bold", spacing=1.4, extrude=0.0012, normal=(0, 0.14, -0.99))
    g.text("山海物流 · 智享座舱", (xc, 2.000, 2.462), (-1, 0, 0), (0, 0.99, 0.14), "Thread_Orange", size=0.016, font="cn", spacing=1.25, extrude=0.0008, normal=(0, 0.14, -0.99))
    # slim rear air vents under the wordmark
    for sx in (-1, 1):
        g.rbox((xc + sx * 0.105, 1.935, 2.452), (0.13, 0.046, 0.012), "Piano_Black", rot=rrot, bevel=0.012, seg=2)
        for kk in range(3):
            g.rbox((xc + sx * 0.105, 1.935 + (kk - 1) * 0.011, 2.459), (0.11, 0.004, 0.006), "Alu_Satin", rot=rrot, bevel=0.0015, seg=1)

    # ---- padded charcoal leather deck on top
    deck = []
    for z in linspace(2.545, 2.765, 9):
        row = []
        for u in linspace(-1, 1, 15):
            xx = xc + u * 0.286
            yy = 2.242 + 0.007 * (1 - u * u) - 0.010 * (abs((z - 2.65) / 0.115) ** 4) - 0.010 * (abs(u) ** 8)
            row.append((xx, yy, z))
        deck.append(row)
    g.grid(deck, "Leather_Charcoal", smooth=True)
    # orange piping + cream double stitch along the deck perimeter
    border = []
    for u in linspace(-0.965, 0.965, 11):
        border.append((xc + u * 0.286, 2.240 - 0.010 * (abs(u) ** 8), 2.546))
    for z in linspace(2.546, 2.762, 6):
        border.append((xc - 0.276, 2.240 - 0.010 * (abs((z - 2.65) / 0.115) ** 4), z))
    for u in linspace(0.965, -0.965, 11):
        border.append((xc + u * 0.286, 2.240 - 0.010 * (abs(u) ** 8), 2.764))
    for z in linspace(2.762, 2.546, 6):
        border.append((xc + 0.276, 2.240 - 0.010 * (abs((z - 2.65) / 0.115) ** 4), z))
    g.tube(border + [border[0]], 0.0034, "Accent_Orange", seg=6, caps=False)
    sp = [(x * 0.0 + xc + (x - xc) * 0.955, y + 0.0035, z + (0.006 if z < 2.65 else -0.006)) for (x, y, z) in border]
    stitch_polyline(g, sp + [sp[0]], "Thread_Cream", radius=0.0016, dash=0.012, gap=0.007)

    # ---- piano-black control plate
    y_plate = 2.248
    zc_ = 2.632
    g.rbox((xc, y_plate + 0.002, zc_), (0.560, 0.012, 0.186), "Piano_Black", rot=((1, 0, 0), (0, 1, 0), (0, 0, 1)), bevel=0.016, seg=3)
    ytop = y_plate + 0.010          # working surface of the plate
    y0 = ytop

    # ---------------- rotary gear selector (driver-side end of the plate)
    gx, gz = 0.196, 2.628
    torus_ring(g, (gx, y0 + 0.004, gz), (1, 0, 0), (0, 0, 1), (0, 1, 0), 0.047, 0.0042, "Chrome", seg_major=40, seg_minor=8)
    g.cyl((gx, y0, gz), (gx, y0 + 0.007, gz), 0.049, 0.047, "Piano_Black", seg=40)
    rings = []
    for (yy, rr, kn) in [(0.0, 0.040, 0.0), (0.006, 0.042, 0.0), (0.022, 0.042, 0.0022), (0.038, 0.040, 0.0022), (0.044, 0.037, 0.0)]:
        ring = []
        for k in range(48):
            a = 2 * math.pi * k / 48
            rr2 = rr + (kn if (k % 2 == 0 and 0.004 < yy < 0.040) else 0.0)
            ring.append((gx + rr2 * math.cos(a), y0 + 0.004 + yy, gz + rr2 * math.sin(a)))
        rings.append(ring)
    g.loft(rings, "Alu_Satin", closed=True, caps=(False, False), smooth=True)
    g.cyl((gx, y0 + 0.048, gz), (gx, y0 + 0.054, gz), 0.036, 0.033, "Piano_Black", seg=40, cap_mat="Piano_Black")
    torus_ring(g, (gx, y0 + 0.0555, gz), (1, 0, 0), (0, 0, 1), (0, 1, 0), 0.028, 0.0016, "Chrome", seg_major=36, seg_minor=5)
    # glowing D on the cap + tiny R/N/D legend on the plate in front of the dial
    g.text("D", (gx, y0 + 0.057, gz + 0.004), (-1, 0, 0), (0, 0, 1), "Em_Amber", size=0.036, font="bold", extrude=0.0006, normal=(0, 1, 0))
    for ch, dx, mat in (("R", 0.140, "Alu_Satin"), ("N", 0.172, "Alu_Satin"), ("D", 0.204, "Em_Amber")):
        g.text(ch, (dx, y0 + 0.002, gz - 0.064), (-1, 0, 0), (0, 0, 1), mat, size=0.014 if ch != "D" else 0.016, font="bold", extrude=0.0005, normal=(0, 1, 0))
    g.text("P", (gx + 0.060, y0 + 0.002, gz + 0.036), (-1, 0, 0), (0, 0, 1), "Alu_Satin", size=0.012, font="bold", extrude=0.0005, normal=(0, 1, 0))

    # ---------------- EPB + AutoHold keys
    for k, (px_, pz_, lab, led) in enumerate([(0.098, 2.618, "P", "Em_Amber"), (0.060, 2.618, "A", "Em_WarmWhite")]):
        g.rbox((px_, y0 + 0.006, pz_), (0.034, 0.012, 0.040), "Piano_Black", bevel=0.006, seg=2)
        g.rbox((px_, y0 + 0.015, pz_ - 0.006), (0.025, 0.010, 0.021), "Alu_Satin", rot=((1, 0, 0), (0.0, 0.985, -0.17), (0.0, 0.17, 0.985)), bevel=0.005, seg=2)
        g.text(lab, (px_, y0 + 0.022, pz_ - 0.006), (-1, 0, 0), (0, 0, 1), "Piano_Black", size=0.013, font="bold", extrude=0.0005, normal=(0, 1, 0))
        g.rbox((px_, y0 + 0.004, pz_ + 0.014), (0.014, 0.003, 0.004), led, bevel=0.001, seg=1)

    # ---------------- USB-C ports + 12V socket on the left flank of the plate
    g.text("USB-C", (0.266, y0 + 0.002, 2.690), (-1, 0, 0), (0, 0, 1), "Alu_Satin", size=0.0085, font="bold", spacing=1.2, extrude=0.0004, normal=(0, 1, 0))
    for k in range(2):
        g.rbox((0.262 - k * 0.021, y0 + 0.004, 2.668), (0.016, 0.005, 0.008), "Piano_Black", rot=((1, 0, 0), (0, 1, 0), (0, 0, 1)), bevel=0.0025, seg=2)
        g.rbox((0.262 - k * 0.021, y0 + 0.007, 2.668), (0.011, 0.002, 0.0035), "Em_White", bevel=0.001, seg=1)
    # 12V round socket
    g.cyl((0.268, y0 - 0.002, 2.603), (0.268, y0 + 0.007, 2.603), 0.013, 0.012, "Chrome_Dark", seg=20, cap_mat="Piano_Black")
    torus_ring(g, (0.268, y0 + 0.0075, 2.603), (1, 0, 0), (0, 0, 1), (0, 1, 0), 0.0105, 0.0018, "Chrome", seg_major=20, seg_minor=5)
    g.text("12V", (0.268, y0 + 0.002, 2.580), (-1, 0, 0), (0, 0, 1), "Alu_Satin", size=0.0085, font="bold", spacing=1.2, extrude=0.0004, normal=(0, 1, 0))

    # ---------------- wireless charging tray + phone (separate MOD_Phone_Charger geo)
    pxp, pzp = 0.012, 2.605
    gp = gphone
    # tray rim + rubber pad (sits on the plate)
    gp.rbox((pxp, y0 + 0.006, pzp), (0.118, 0.014, 0.168), "Piano_Black", bevel=0.014, seg=3)
    gp.rbox((pxp, y0 + 0.0135, pzp), (0.098, 0.005, 0.148), "Rubber_Soft", bevel=0.010, seg=2)
    # amber charge indicator ring around the pad
    torus_ring(gp, (pxp, y0 + 0.011, pzp), (1, 0, 0), (0, 0, 1), (0, 1, 0), 0.050, 0.0022, "Em_AmberDim", seg_major=32, seg_minor=5)
    # phone lying in the tray, slight tilt toward the driver
    ph_c = (pxp, y0 + 0.024, pzp - 0.004)
    ph_rot = ((1.0, 0.0, 0.0), (0.0, 0.996, 0.09), (0.0, -0.09, 0.996))
    gp.rbox((ph_c[0], ph_c[1] - 0.0045, ph_c[2]), (0.076, 0.004, 0.152), "Alu_Satin", rot=ph_rot, bevel=0.010, seg=3)
    gp.rbox(ph_c, (0.073, 0.007, 0.148), "Piano_Black", rot=ph_rot, bevel=0.009, seg=3)
    # phone screen faces up toward the driver (screen-up = +Z)
    decal(gp, (ph_c[0], ph_c[1] + 0.0042, ph_c[2] + 0.0018), (-1.0, 0.0, 0.0), (0.0, 0.09, 0.996), 0.060, 0.120, "UI_Phone")

    # ---------------- twin cupholders (right-hand side of the plate)
    for cxp, czp in [(-0.040, 2.620), (-0.128, 2.620)]:
        torus_ring(g, (cxp, y0 + 0.006, czp), (1, 0, 0), (0, 0, 1), (0, 1, 0), 0.038, 0.0042, "Chrome", seg_major=34, seg_minor=7)
        rings = []
        for (rr, dy) in [(0.036, 0.004), (0.033, -0.004), (0.030, -0.045), (0.028, -0.058), (0.0, -0.058)]:
            rings.append([(cxp + rr * math.cos(2 * math.pi * k / 28), y0 + dy, czp + rr * math.sin(2 * math.pi * k / 28)) for k in range(28)])
        g.loft(rings, "Piano_Black", closed=True, caps=(False, True), smooth=True)
        for k in range(4):
            a = k * math.pi / 2 + 0.4
            g.rbox((cxp + 0.026 * math.cos(a), y0 - 0.024, czp + 0.026 * math.sin(a)), (0.007, 0.030, 0.007), "Rubber", bevel=0.002, seg=1)
        # orange spring clip at the back of each cup holder
        g.rbox((cxp, y0 - 0.012, czp - 0.030), (0.014, 0.024, 0.006), "Accent_Orange", bevel=0.003, seg=1)

    # ---------------- navy flank detailing: orange piping, cream stitch rows, metal wordmark, small map pocket
    for sgn in (1, -1):
        fx = xc + sgn * 0.286
        sp = [(xc + sgn * (0.292 - 0.012 * ((z - 2.66) / 0.12) ** 2), 2.165 - 0.03 * ((z - 2.66) / 0.12) ** 2, z) for z in linspace(2.50, 2.775, 16)]
        g.tube(sp, 0.0040, "Accent_Orange", seg=6, caps=True)
        for dy in (0.028, 0.046):
            sp2 = [(xc + sgn * (0.296 - 0.014 * ((z - 2.66) / 0.12) ** 2), 2.165 + dy - 0.03 * ((z - 2.66) / 0.12) ** 2, z) for z in linspace(2.51, 2.765, 44)]
            stitch_polyline(g, sp2, "Thread_Cream", radius=0.0017, dash=0.013, gap=0.008)
    # padded leather side pocket on the driver-facing flank
    g.rbox((xc + 0.285, 2.06, 2.60), (0.045, 0.135, 0.19), "Leather_Navy", bevel=0.020, seg=3)
    g.tube([(xc + 0.309, 2.085 + 0.010 * math.sin(math.pi * (z - 2.51) / 0.18), z) for z in linspace(2.515, 2.685, 12)], 0.0032, "Accent_Orange", seg=6, caps=True)
    # SHANHAI wordmark on the flank (faces +X, the driver side)
    g.text("SHANHAI", (xc + 0.311, 2.102, 2.60), (0, 0, 1), (0, 1, 0), "Alu_Satin", size=0.024, font="bold", spacing=1.35, extrude=0.0010, normal=(1, 0, 0))
    g.text("山海物流", (xc + 0.311, 2.072, 2.60), (0, 0, 1), (0, 1, 0), "Thread_Orange", size=0.016, font="cn", spacing=1.3, extrude=0.0008, normal=(1, 0, 0))

    # ---------------- amber ambient strip under the deck lip + driver flank USB / 12V
    g.tube([(x, 2.228, 2.548) for x in linspace(xc - 0.26, xc + 0.26, 14)], 0.0048, "Em_Amber", seg=7, caps=True)
    # driver-facing flank: small USB-C ports (visible low-left of the console)
    for k, zz in enumerate((2.600, 2.628)):
        # flank x at y ~ 2.165
        g.rbox((0.268, 2.168, zz), (0.014, 0.011, 0.018), "Piano_Black", bevel=0.004, seg=2)
        g.rbox((0.274, 2.168, zz), (0.004, 0.005, 0.012), "Em_White", bevel=0.001, seg=1)
    g.text("USB-C", (0.272, 2.150, 2.614), (0, 0, 1), (0, 1, 0), "Alu_Satin", size=0.009, font="bold", spacing=1.2, extrude=0.0005, normal=(1, 0, 0))
    # brushed trim strip along the flank
    g.rbox((0.276, 2.205, 2.655), (0.010, 0.008, 0.19), "Alu_Brushed", bevel=0.003, seg=1)


# ============================================================================ steering wheel (node STEER_WHEEL, local frame)
def build_steering_wheel(g):
    """Wheel-local design frame: x = +vehicle-left, y = wheel-up, z = away from driver (down the column).
    Driver-facing surfaces have negative z."""
    R = WHEEL_R
    # ---------------- rim (variable section leather grip, 3/9 o'clock bulges, orange 12 o'clock band)
    MA = 72
    MN = 16
    rings = []
    orange_idx = []
    for i in range(MA):
        a = 2 * math.pi * i / MA
        ca, sa = math.cos(a), math.sin(a)
        bulge = abs(ca) ** 2.4
        rr = 0.0185 + 0.0056 * bulge + 0.0012 * (sa * sa)
        ra = 0.0200 + 0.0078 * bulge
        cx_, cy_ = R * ca, R * sa
        # orange 12 o'clock band: a in [86.5, 93.5] deg
        is_orange = (math.radians(86.0) <= a <= math.radians(94.0))
        ring = []
        for k in range(MN):
            ph = 2 * math.pi * k / MN
            # superellipse-ish section (slightly squared grip)
            cc, ss = math.cos(ph), math.sin(ph)
            pr = (1 if cc >= 0 else -1) * abs(cc) ** 0.85
            pz = (1 if ss >= 0 else -1) * abs(ss) ** 0.85
            rad = R + (rr * pr) * 1.0
            ring.append((rad * ca, rad * sa, ra * pz))
        rings.append(ring)
        orange_idx.append(is_orange)
    # assign material per ring segment: build twice as separate lofts for orange band & main leather
    # main rim: indices excluding orange band
    main_idx = [i for i in range(MA) if not orange_idx[i]]
    # split main into contiguous runs
    runs = []
    cur = [main_idx[0]]
    for i in main_idx[1:]:
        if i == cur[-1] + 1:
            cur.append(i)
        else:
            runs.append(cur)
            cur = [i]
    runs.append(cur)
    for run in runs:
        rr_rings = [rings[i] for i in run]
        g.loft(rr_rings, "Leather_Navy", closed=True, caps=(True, True), smooth=True)
    o_idx = [i for i in range(MA) if orange_idx[i]]
    g.loft([rings[i] for i in o_idx], "Accent_Orange", closed=True, caps=(True, True), smooth=True)
    # orange band is 8 degrees wide; make it a touch wider using neighbour interpolation: fine.

    # ---------------- rim stitching (two cream rows on the driver-facing half)
    for phi_deg in (44.0, 70.0):
        phi = math.radians(phi_deg)
        pts = []
        for i in range(MA * 3):
            a = 2 * math.pi * i / (MA * 3)
            if math.radians(85.0) <= a <= math.radians(95.0):
                pts.append(None)
                continue
            ca, sa = math.cos(a), math.sin(a)
            bulge = abs(ca) ** 2.4
            rr = 0.0185 + 0.0056 * bulge + 0.0012 * (sa * sa) + 0.0009
            ra = 0.0200 + 0.0078 * bulge + 0.0009
            rc = R - rr * math.cos(phi)
            zc = -ra * math.sin(phi)
            pts.append((rc * ca, rc * sa, zc))
        # split into segments at None
        seg = []
        for pnt in pts + [None]:
            if pnt is None:
                if len(seg) > 2:
                    stitch_polyline(g, seg, "Thread_Cream", radius=0.00145, dash=0.0105, gap=0.0065, seg=5)
                seg = []
            else:
                seg.append(pnt)

    # ---------------- hub boss (airbag cover): sculpted superellipse loft along z
    def boss_ring(a, b, z, n=44, e=3.0):
        return [(u, v, z) for (u, v) in superellipse_pts(a, b, n=n, e=e)]

    g.loft([boss_ring(0.072, 0.056, 0.014), boss_ring(0.086, 0.068, 0.004), boss_ring(0.092, 0.073, -0.020),
            boss_ring(0.090, 0.071, -0.040), boss_ring(0.082, 0.064, -0.052), boss_ring(0.068, 0.051, -0.058)],
           "Leather_Charcoal", closed=True, caps=(True, True), smooth=True)
    # chrome surround ring on the boss face
    loop = [(u, v, -0.0585) for (u, v) in superellipse_pts(0.074, 0.056, n=56, e=3.0)]
    g.tube(loop + [loop[0]], 0.0032, "Alu_Brushed", seg=6, caps=False)
    # cream stitch ring inside the boss edge
    loop2 = [(u, v, -0.0565) for (u, v) in superellipse_pts(0.083, 0.0645, n=64, e=3.0)]
    stitch_polyline(g, loop2 + [loop2[0]], "Thread_Cream", radius=0.0015, dash=0.011, gap=0.007, seg=5)
    # SHANHAI badge
    bc = (0.0, 0.004, -0.0595)
    decal(g, bc, (-1, 0, 0), (0, 1, 0), 0.114, 0.0356, "Badge_Steer")
    # AIRBAG embossing
    g.text("AIRBAG", (0.0, -0.043, -0.0578), (-1, 0, 0), (0, 1, 0), "Alu_Satin", size=0.0078, font="bold", spacing=1.5,
           extrude=0.0006, normal=(0, 0, -1))
    # back cover
    g.cyl((0.0, 0.0, 0.012), (0.0, 0.0, 0.028), 0.070, 0.052, "Piano_Black", seg=32)

    # ---------------- spokes
    def build_spoke(path, half_h, half_t, mat="Knurl_Dark", e=3.0):
        """path: list of (x,y,z) along the spoke; half_h = half-size in-plane (perpendicular to path in xy),
        half_t = half-thickness along z."""
        n = len(path)
        rr = []
        for i, (px_, py_, pz_) in enumerate(path):
            if i == 0:
                tx, ty = path[1][0] - px_, path[1][1] - py_
            elif i == n - 1:
                tx, ty = px_ - path[-2][0], py_ - path[-2][1]
            else:
                tx, ty = path[i + 1][0] - path[i - 1][0], path[i + 1][1] - path[i - 1][1]
            ln = math.hypot(tx, ty) or 1.0
            ux, uy = -ty / ln, tx / ln   # in-plane perpendicular
            ring = []
            for (u, v) in superellipse_pts(half_h[i], half_t[i], n=24, e=e):
                ring.append((px_ + ux * u, py_ + uy * u, pz_ + v))
            rr.append(ring)
        g.loft(rr, mat, closed=True, caps=(True, True), smooth=True)

    # left spoke (+x)
    for side in (1, -1):
        path = [(side * 0.066, 0.002, -0.004), (side * 0.095, 0.003, -0.007), (side * 0.130, 0.001, -0.004),
                (side * 0.165, -0.002, 0.002), (side * 0.190, -0.003, 0.006), (side * 0.212, -0.004, 0.010)]
        hh = [0.035, 0.034, 0.032, 0.030, 0.027, 0.024]
        ht = [0.022, 0.021, 0.019, 0.017, 0.015, 0.013]
        build_spoke(path, hh, ht, "Knurl_Dark", e=3.2)
        # brushed inlay strip on the lower half of the spoke front
        g.tube([(side * 0.085, -0.017, -0.024), (side * 0.120, -0.019, -0.023), (side * 0.160, -0.021, -0.017), (side * 0.192, -0.020, -0.010)],
               0.0036, "Alu_Brushed", seg=6, caps=True)
        # orange pinstripe on the upper front edge
        g.tube([(side * 0.082, 0.021, -0.022), (side * 0.120, 0.017, -0.021), (side * 0.160, 0.012, -0.014), (side * 0.196, 0.006, -0.006)],
               0.0019, "Accent_Orange", seg=5, caps=True)
        # multifunction button pod
        pc = (side * 0.137, 0.000, -0.0205)
        g.rbox(pc, (0.092, 0.050, 0.016), "Piano_Black", rot=((1, 0, 0), (0, 1, 0), (0, 0, 1)), bevel=0.012, seg=3)
        # chrome rim around pod
        pts = [(side * 0.137 + u, 0.0 + v, -0.0288) for (u, v) in rrect_pts(0.046, 0.025, 0.013, n=4)]
        g.tube(pts + [pts[0]], 0.0018, "Alu_Brushed", seg=5, caps=False)
        icons = (0, 1, 2, 7) if side > 0 else (3, 4, 5, 6)
        for k in range(4):
            dx = (-0.021 if k in (0, 2) else 0.021)
            dy = (0.011 if k in (0, 1) else -0.011)
            bx, by = side * 0.137 + dx, dy
            g.cyl((bx, by, -0.027), (bx, by, -0.0335), 0.0102, 0.0096, "Plastic_Satin", seg=18, cap_mat="Piano_Black")
            torus_ring(g, (bx, by, -0.0338), (1, 0, 0), (0, 1, 0), (0, 0, -1), 0.0102, 0.0013, "Chrome_Dark", seg_major=18, seg_minor=5)
            uv = g.sub_uv(icons[k] * 64, 0, (icons[k] + 1) * 64, 64, 512, 64, margin=0.02)
            decal(g, (bx, by, -0.0346), (-1, 0, 0), (0, 1, 0), 0.0165, 0.0165, "UI_WheelIcons", uv=uv)

    # bottom spoke (6 o'clock)
    path = [(0.0, -0.058, 0.000), (0.0, -0.090, -0.005), (0.0, -0.130, -0.004), (0.0, -0.172, 0.002), (0.0, -0.200, 0.007), (0.0, -0.222, 0.010)]
    hh = [0.044, 0.040, 0.035, 0.030, 0.026, 0.022]
    ht = [0.022, 0.021, 0.019, 0.017, 0.015, 0.013]
    build_spoke(path, hh, ht, "Piano_Black", e=3.2)
    # brushed aluminium inlay + orange stripe down the bottom spoke front
    g.rbox((0.0, -0.132, -0.0222), (0.040, 0.118, 0.010), "Alu_Brushed", rot=((1, 0, 0), (0, 1, 0), (0, 0, 1)), bevel=0.006, seg=2)
    g.rbox((0.0, -0.132, -0.0280), (0.010, 0.100, 0.004), "Accent_Orange", rot=((1, 0, 0), (0, 1, 0), (0, 0, 1)), bevel=0.002, seg=1)
    g.text("SHANHAI", (0.0, -0.098, -0.0278), (-1, 0, 0), (0, 1, 0), "Piano_Black", size=0.012, font="bold", spacing=1.45, extrude=0.0006,
           normal=(0, 0, -1))

    # ---------------- back cover ring behind the hub (closes the view from behind)
    g.loft([boss_ring(0.060, 0.046, 0.016), boss_ring(0.070, 0.054, 0.022), boss_ring(0.064, 0.048, 0.030), boss_ring(0.030, 0.024, 0.034)],
           "Plastic_Charcoal", closed=True, caps=(True, True), smooth=True)


# ============================================================================ steering column + stalks (static)
def build_column(g):
    C = WHEEL_C
    th = WHEEL_TILT
    # direction from wheel centre down the column toward the dash
    d = (0.0, -math.sin(th), math.cos(th))
    X = (1.0, 0.0, 0.0)
    U = (0.0, math.cos(th), math.sin(th))

    def cp(t, a=0.0, b=0.0):
        return (C[0] + d[0] * t + X[0] * a + U[0] * b, C[1] + d[1] * t + X[1] * a + U[1] * b, C[2] + d[2] * t + X[2] * a + U[2] * b)

    # column shroud (grows toward the dash)
    rings = []
    for (t, ha, hb) in [(0.030, 0.036, 0.030), (0.038, 0.054, 0.044), (0.060, 0.068, 0.054), (0.095, 0.082, 0.066),
                        (0.150, 0.094, 0.078), (0.220, 0.100, 0.084)]:
        ring = []
        for (u, v) in superellipse_pts(ha, hb, n=28, e=2.8):
            ring.append(cp(t, u, v))
        rings.append(ring)
    g.loft(rings, "Leather_Charcoal", closed=True, caps=(True, True), smooth=True)
    # satin collar ring at the wheel end of the shroud
    ring = []
    for k in range(32):
        a = 2 * math.pi * k / 32
        ring.append(cp(0.040, 0.058 * math.cos(a), 0.048 * math.sin(a)))
    ring2 = []
    for k in range(32):
        a = 2 * math.pi * k / 32
        ring2.append(cp(0.049, 0.060 * math.cos(a), 0.050 * math.sin(a)))
    g.loft([ring, ring2, ring], "Alu_Brushed", closed=True, caps=(False, False), smooth=True)
    # cream stitch along the top of the shroud
    sp = [cp(t, 0.0, 0.062 + 0.012 * smoothstep((t - 0.05) / 0.09)) for t in linspace(0.062, 0.14, 14)]
    stitch_polyline(g, sp, "Thread_Cream", radius=0.0012, dash=0.010, gap=0.006, seg=4)

    # ---- stalks
    def stalk(base, tip, style):
        base = tuple(base)
        tip = tuple(tip)
        mid = vlerp(base, tip, 0.5)
        pth = [base, vlerp(base, tip, 0.22), mid, vlerp(base, tip, 0.80), tip]
        g.tube(pth, [0.019, 0.018, 0.0165, 0.015, 0.0135], "Plastic_Charcoal", seg=14, caps=True)
        # rotating collar
        cd = vnorm(vsub(tip, base))
        torus_ring(g, vlerp(base, tip, 0.17), (0, 1, 0), vnorm(vcross(cd, (0, 1, 0))), cd, 0.0205, 0.0042, "Piano_Black", seg_major=20, seg_minor=6)
        # tip cap + chrome ring
        torus_ring(g, vlerp(base, tip, 0.88), (0, 1, 0), vnorm(vcross(cd, (0, 1, 0))), cd, 0.0155, 0.003, "Alu_Satin", seg_major=20, seg_minor=6)
        # icons near the tip on the upper face
        ic_c = vadd(vlerp(base, tip, 0.74), (0, 0.014, 0.004))
        if style == "signal":
            # left/right arrows
            for sx in (-1, 1):
                g.rbox(vadd(ic_c, (sx * 0.010, 0.0, 0.0)), (0.012, 0.0025, 0.006), "Em_Amber", bevel=0.001, seg=1)
        elif style == "wiper":
            for k in range(3):
                g.rbox(vadd(ic_c, (0.0, 0.0, (k - 1) * 0.007)), (0.012, 0.0025, 0.0035), "Em_WarmWhite", bevel=0.0008, seg=1)

    base_l = cp(0.055, 0.056, 0.0)
    stalk(base_l, (base_l[0] + 0.150, base_l[1] - 0.060, base_l[2] - 0.030), "signal")
    base_r = cp(0.055, -0.056, 0.0)
    stalk(base_r, (base_r[0] - 0.150, base_r[1] - 0.055, base_r[2] - 0.028), "wiper")
    # wiper twist ring at the right stalk base
    torus_ring(g, vlerp(base_r, (base_r[0] - 0.150, base_r[1] - 0.055, base_r[2] - 0.028), 0.30), (0, 1, 0), (0.2, 0.0, 0.98), vnorm((0.2, 0.0, 0.98)), 0.0185, 0.0048, "Piano_Black", seg_major=20, seg_minor=6)
