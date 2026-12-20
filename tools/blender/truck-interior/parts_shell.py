# -*- coding: utf-8 -*-
"""SHANHAI heavy-truck cab interior — shell, roof, pillars, doors, mirrors, seats, floor.
Design coordinates = glTF frame: +X vehicle left, +Y up, +Z forward (metres).
"""
import math
import random
from cabkit import *

# shared design constants (glTF frame)
EYE = (0.58, 2.76, 1.72)
WHEEL_C = (0.58, 2.485, 2.71)
WHEEL_TILT = math.radians(28.0)
WHEEL_R = 0.232
SQ2 = 1.41421356


def linspace(a, b, n):
    return [a + (b - a) * i / (n - 1) for i in range(n)]


# ============================================================================ roof liner
def roof_y(x, z):
    u = min(1.0, abs(x) / 1.25)
    y = 3.268 - 0.045 * u * u
    if u > 0.80:
        y -= ((u - 0.80) / 0.20) ** 2 * 0.215
    if z > 2.24:
        y -= ((z - 2.24) / 0.48) ** 2 * 0.030
    return y


def build_roof(g):
    xs = linspace(-1.25, 1.25, 25)
    zs = linspace(0.86, 2.68, 26)
    pts = [[(x, roof_y(x, z), z) for z in zs] for x in xs]
    # roof liner fabric (grid)
    g.grid(pts, "Fabric_Headliner", smooth=True)
    # soft perimeter binding along the sides and rear (visual finish)
    for sx in (1, -1):
        path = [(sx * 1.248, roof_y(sx * 1.25, z) - 0.006, z) for z in linspace(0.9, 2.62, 18)]
        g.tube(path, 0.018, "Leather_Charcoal", seg=8, caps=True)
    path = [(x, roof_y(x, 0.875) - 0.008, 0.875) for x in linspace(-1.24, 1.24, 18)]
    g.tube(path, 0.018, "Leather_Charcoal", seg=8, caps=True)
    # stitched longitudinal seams (subtle)
    for sx in (1, -1):
        spts = [(sx * 0.66, roof_y(sx * 0.66, z) - 0.0015, z) for z in linspace(0.92, 2.52, 40)]
        g.tube(spts, 0.0022, "Alcantara_Dark", seg=5, caps=True)
    # sunroof shade / overhead storage recess outline (behind the front view)
    hw, hz0, hz1, r = 0.44, 1.38, 2.20, 0.07
    outline = []
    for (cx, cz, a0) in [(hw - r, hz1 - r, 0), (-(hw - r), hz1 - r, 90), (-(hw - r), hz0 + r, 180), (hw - r, hz0 + r, 270)]:
        for k in range(7):
            a = math.radians(a0 + 90 * k / 6)
            x, z = cx + r * math.cos(a), cz + r * math.sin(a)
            outline.append((x, roof_y(x, z) - 0.006, z))
    g.tube(outline + [outline[0]], 0.007, "Alcantara_Dark", seg=6, caps=False)
    inset = [(p[0] * 0.955, roof_y(p[0] * 0.955, 1.79 + (p[2] - 1.79) * 0.94) - 0.010, 1.79 + (p[2] - 1.79) * 0.94) for p in outline]
    g.add(inset, [tuple(range(len(inset)))], "Fabric_Headliner", smooth=False)
    # centre grab rail on headliner front
    g.tube([(x, roof_y(x, 2.34) - 0.035, 2.34) for x in linspace(-0.26, 0.26, 9)][0:1] + [(0, roof_y(0, 2.34) - 0.045, 2.34)], 0.012, "Leather_Charcoal", seg=8)


def build_header(g):
    """Padded front header / roof eyebrow above the windscreen + overhead console."""
    nx = 21
    xs = linspace(-1.17, 1.17, nx)
    rings = []
    for i, x in enumerate(xs):
        t = x / 1.17
        # ends wrap back toward A-pillars
        cz = 2.705 - 0.030 * t * t - 0.05 * (abs(t) ** 6)
        cy = 3.148 - 0.020 * t * t
        hw_z = 0.074 - 0.010 * (abs(t) ** 4)
        hh_y = 0.088 - 0.010 * (abs(t) ** 4)
        prof = superellipse_pts(hw_z, hh_y, n=20, e=3.0)
        ring = [(x, cy + p[1], cz + p[0]) for p in prof]
        rings.append(ring)
    g.loft(rings, "Leather_Charcoal", closed=True, caps=(True, True), smooth=True)
    # brushed alu eyebrow inlay along lower front edge of the header
    path = [(x, 3.071 - 0.020 * (x / 1.17) ** 2, 2.648 - 0.03 * (x / 1.17) ** 2) for x in linspace(-1.1, 1.1, 19)]
    g.tube(path, 0.0065, "Alu_Brushed", seg=6, caps=True)
    # cream stitches along the header lower lip
    sp = [(x, 3.090 - 0.020 * (x / 1.17) ** 2, 2.640 - 0.03 * (x / 1.17) ** 2) for x in linspace(-1.06, 1.06, 46)]
    stitch_polyline(g, sp, "Thread_Cream", radius=0.0017, dash=0.014, gap=0.008)


def build_visor(g, x0, x1, mat="Fabric_Visor", label=False, logo=False):
    cx = (x0 + x1) * 0.5
    w = (x1 - x0)
    # main padded slab, tilted so the front edge hangs slightly lower
    tilt = 0.085
    ca, sa = math.cos(tilt), math.sin(tilt)
    rot = ((1, 0, 0), (0, ca, -sa), (0, sa, ca))
    c = (cx, 3.118, 2.565)
    g.rbox(c, (w, 0.030, 0.255), mat, rot=rot, bevel=0.014, seg=3)
    # raised centre pad (two-tone)
    g.rbox((cx, 3.118 - 0.017, 2.575), (w - 0.075, 0.014, 0.195), "Fabric_Pillow", rot=rot, bevel=0.010, seg=2)
    # edge binding
    def rotp(p):
        return (cx + p[0], 3.118 + ca * p[1] - sa * p[2], 2.565 + sa * p[1] + ca * p[2])
    for zz in (-0.128, 0.128):
        path = [rotp((x, 0.0, zz)) for x in linspace(-w * 0.5 + 0.01, w * 0.5 - 0.01, 10)]
        g.tube(path, 0.008, "Leather_Charcoal", seg=7, caps=True)
    # hinge arms at the rear edge
    for hx in (cx - w * 0.30, cx + w * 0.30):
        g.rbox((hx, 3.150, 2.435), (0.05, 0.03, 0.05), "Plastic_Charcoal", bevel=0.008)
        g.cyl((hx, 3.152, 2.425), (hx, 3.152, 2.40), 0.011, 0.011, "Chrome_Dark", seg=10)
    # clip / ticket holder
    g.rbox((cx + w * 0.28, 3.126, 2.69), (0.07, 0.016, 0.022), "Plastic_Charcoal", rot=rot, bevel=0.006)
    if label:
        # label on the underside, reading left->right for the viewer looking forward
        ctr = (cx, 3.118 - 0.026, 2.565)
        r = (-1, 0, 0)
        u = (0, 0, 1)
        decal(g, ctr, r, u, 0.255, 0.096, "Label_Visor")
    if logo:
        ctr = (cx, 3.118 - 0.026, 2.555)
        g.text("SHANHAI", (cx, 3.118 - 0.026, 2.530), (-1, 0, 0), (0, 0, -1), "Thread_Cream", size=0.034, font="bold", spacing=1.35,
               extrude=0.0012, normal=(0, 1, 0))
        g.text("山海物流", (cx, 3.118 - 0.026, 2.585), (-1, 0, 0), (0, 0, -1), "Thread_Orange", size=0.024, font="cn",
               spacing=1.5, extrude=0.0010, normal=(0, 1, 0))


def build_overhead_console(g):
    """SHANHAI PILOT overhead console between the visors: reading lamps, SOS, sunroof switch."""
    ox, oy, oz = 0.0, 3.160, 2.605
    tilt = 0.20
    ca, sa = math.cos(tilt), math.sin(tilt)
    rot = ((1, 0, 0), (0, ca, -sa), (0, sa, ca))
    g.rbox((ox, oy, oz), (0.275, 0.078, 0.205), "SoftTouch", rot=rot, bevel=0.028, seg=3)
    # glossy underside fascia
    cy = oy - 0.040
    g.rbox((ox, cy, oz - 0.004), (0.245, 0.012, 0.178), "Piano_Navy", rot=rot, bevel=0.010, seg=2)
    cy2 = cy - 0.008
    # reading lamps (two warm lenses in chrome bezels)
    for sx in (-1, 1):
        lx = ox + sx * 0.072
        g.rbox((lx, cy2, oz - 0.040), (0.062, 0.008, 0.032), "Chrome", rot=rot, bevel=0.004)
        g.rbox((lx, cy2 - 0.004, oz - 0.040), (0.050, 0.008, 0.022), "Em_AmberDim", rot=rot, bevel=0.004)
        # spot lamp lens on the forward half (darker, off)
        g.rbox((lx, cy2, oz + 0.022), (0.062, 0.008, 0.032), "Chrome_Dark", rot=rot, bevel=0.004)
        g.rbox((lx, cy2 - 0.003, oz + 0.022), (0.048, 0.008, 0.020), "Piano_Black", rot=rot, bevel=0.004)
    # centre: SHANHAI PILOT wordmark, backlit
    g.text("SHANHAI", (ox, cy2 - 0.003, oz + 0.002), (-1, 0, 0), (0, 0, -1), "Em_WarmWhite", size=0.0185, font="bold",
           spacing=1.25, extrude=0.0008, normal=(0, -1, 0))
    g.text("PILOT", (ox, cy2 - 0.003, oz + 0.020), (-1, 0, 0), (0, 0, -1), "Em_Amber", size=0.0135, font="bold",
           spacing=1.35, extrude=0.0007, normal=(0, -1, 0))
    # small SOS / sunroof rocker switches along the front edge
    for k, lx in enumerate((-0.045, 0.0, 0.045)):
        g.rbox((ox + lx, cy2 - 0.002, oz + 0.068), (0.034, 0.010, 0.018), "Plastic_Satin", rot=rot, bevel=0.004)
        g.rbox((ox + lx, cy2 - 0.008, oz + 0.068), (0.010, 0.004, 0.004), "Em_Amber" if k == 1 else "Em_White", rot=rot, bevel=0.0015)
    # small microphone / sensor pinholes
    for lx in (-0.012, 0.0, 0.012):
        g.cyl((ox + lx - 0.14, cy2 - 0.002, oz - 0.045), (ox + lx - 0.14, cy2 + 0.004, oz - 0.045), 0.0045, 0.0045, "Plastic_Charcoal", seg=8)


# ============================================================================ A pillars
def pillar_center(side, t):
    # t: 0 base (dash/windscreen corner) -> 1 top (header)
    pts = [(1.140, 2.495, 3.045), (1.120, 2.64, 3.000), (1.088, 2.80, 2.925),
           (1.050, 2.97, 2.838), (1.012, 3.10, 2.770), (0.985, 3.165, 2.725)]
    # catmull sample at t
    seg = t * (len(pts) - 1)
    i = min(int(seg), len(pts) - 2)
    f = seg - i
    p0 = pts[max(i - 1, 0)]
    p1, p2 = pts[i], pts[i + 1]
    p3 = pts[min(i + 2, len(pts) - 1)]
    out = []
    for j in range(3):
        out.append(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * f + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * f * f
                          + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * f * f * f))
    return (side * out[0], out[1], out[2])


def pillar_frame(side, t):
    c = pillar_center(side, t)
    dt = 0.004
    a = pillar_center(side, max(0.0, t - dt))
    b = pillar_center(side, min(1.0, t + dt))
    T = vnorm(vsub(b, a))
    ax = vnorm(vcross(T, (0, 0, 1)))  # ~ +X for the left pillar
    if ax[0] * side < 0:
        ax = vmul(ax, -1)
    bx = vnorm(vcross(ax, T))
    if bx[2] < 0:
        bx = vmul(bx, -1)
    return c, T, ax, bx


def build_pillar(g, side, handle=True):
    ts = linspace(0.0, 1.0, 17)
    rings = []
    for t in ts:
        c, T, ax, bx = pillar_frame(side, t)
        # slight taper to the top, slightly fatter at the base
        hw = lerp(0.066, 0.050, t) + 0.008 * math.exp(-((t - 0.18) / 0.22) ** 2)
        hd = lerp(0.098, 0.074, t) + 0.012 * math.exp(-((t - 0.10) / 0.18) ** 2)
        prof = superellipse_pts(hw, hd, n=28, e=3.0)
        ring = []
        for p in prof:
            q = vadd(c, vadd(vmul(ax, p[0]), vmul(bx, p[1])))
            ring.append(q)
        rings.append(ring)
    g.loft(rings, "Leather_Navy", closed=True, caps=(True, True), smooth=True)

    # satin-aluminium inlay strip along the cabin-facing front ridge + cream stitching either side
    def ridge(t, off_a=0.0, off_b=0.0, extra=0.0):
        c, T, ax, bx = pillar_frame(side, t)
        # ax points outward on either side; cabin-facing ridge = inward + slightly forward
        return vadd(c, vadd(vmul(ax, -(0.060 + extra) + off_a), vmul(bx, 0.030 + off_b)))

    # inlay: a narrow flat ribbon on the inward-front face
    ra = [ridge(t, extra=0.004) for t in linspace(0.10, 0.86, 14)]
    g.tube(ra, 0.0068, "Alu_Brushed", seg=6, caps=True)
    for sgn in (-1, 1):
        sp = [ridge(t, off_a=sgn * 0.017, off_b=0.006, extra=0.004) for t in linspace(0.11, 0.85, 40)]
        stitch_polyline(g, sp, "Thread_Cream", radius=0.0017, dash=0.014, gap=0.008)
    # orange pinstripe near the top of the pillar
    sp2 = [ridge(t, off_b=-0.020, extra=0.004) for t in linspace(0.64, 0.96, 18)]
    g.tube(sp2, 0.0042, "Accent_Orange", seg=6, caps=True)
    # base collar where pillar meets the dash
    c0, T0, ax0, bx0 = pillar_frame(side, 0.02)
    ring = []
    for p in superellipse_pts(0.076, 0.108, n=28, e=3.0):
        ring.append(vadd(c0, vadd(vmul(ax0, p[0]), vmul(bx0, p[1]))))
    rings2 = [ring, [vadd(q, (0, -0.035, 0.012)) for q in ring]]
    g.loft(rings2, "SoftTouch", closed=True, caps=(True, False), smooth=True)

    if handle:
        # leather-wrapped assist handle on the cabin side of the pillar
        def hp(t, inset):
            c, T, ax, bx = pillar_frame(side, t)
            return vadd(c, vadd(vmul(ax, -inset), vmul(bx, -0.030)))
        path = [hp(t, 0.080 + 0.050 * math.sin(math.pi * clamp((t - 0.24) / 0.56))) for t in linspace(0.28, 0.80, 13)]
        g.tube(path, 0.0185, "Leather_Charcoal", seg=12, caps=True)
        # orange stitch hint (thin line along the top of the grip)
        sput = [vadd(p, (0, 0.010, -0.006)) for p in path[2:-2]]
        g.tube(sput, 0.0022, "Thread_Orange", seg=5, caps=True)
        # metal ferrules back to the pillar
        for idx, tt in ((0, 0.28), (len(path) - 1, 0.80)):
            p = path[idx]
            c, T, ax, bx = pillar_frame(side, tt)
            g.cyl(p, vadd(p, vmul(ax, 0.046)), 0.021, 0.025, "Alu_Brushed", seg=16)
        # airbag tag
        g.rbox(hp(0.47, 0.070), (0.016, 0.036, 0.070), "Piano_Black", bevel=0.004)


# ============================================================================ windscreen gasket + side frames + B pillar + rear wall
def windscreen_loop():
    """Closed loop of points along the windscreen aperture (for the rubber gasket)."""
    pts = []
    # bottom edge: left -> right (windscreen base, just above the cowl)
    for x in linspace(1.055, -1.055, 15):
        pts.append((x, 2.503 + 0.012 * (x / 1.055) ** 2, 3.075 - 0.020 * (x / 1.055) ** 2))
    # right pillar side: bottom -> top (x negative)
    for t in linspace(0.05, 0.96, 10):
        c, T, ax, bx = pillar_frame(-1, t)
        pts.append(vadd(c, vadd(vmul(ax, -0.058), vmul(bx, 0.048))))
    # top edge: right -> left
    for x in linspace(-0.93, 0.93, 13):
        pts.append((x, 3.072 + 0.028 * (1 - (x / 0.93) ** 2), 2.700 - 0.03 * (x / 0.93) ** 2))
    for t in linspace(0.96, 0.05, 10):
        c, T, ax, bx = pillar_frame(1, t)
        pts.append(vadd(c, vadd(vmul(ax, -0.058), vmul(bx, 0.048))))
    return pts


def build_windscreen_gasket(g):
    pts = windscreen_loop()
    # smooth-ish closed loop tube
    g.tube(pts, 0.016, "Rubber", seg=8, closed=True)
    # thin satin trim inside the rubber
    pts2 = []
    for p in pts:
        pts2.append((p[0] * 0.985, p[1] - 0.014 * (1 if p[1] < 2.9 else 0.4), p[2] - 0.014))
    g.tube(pts2, 0.0045, "Alu_Satin", seg=6, closed=True)


def build_side_frames(g):
    for side in (1, -1):
        # top rail above the door window, blending the roof edge down to the window opening
        path = [(side * 1.238, 3.045 - 0.02 * ((z - 1.8) / 0.9) ** 2, z) for z in linspace(0.86, 2.70, 16)]
        # rounded beam via loft
        rings = []
        for i, p in enumerate(path):
            z = p[2]
            t = (z - 0.86) / 1.84
            prof = superellipse_pts(0.036, 0.058 - 0.012 * abs(t - 0.5), n=16, e=2.6)
            rings.append([(p[0] + q[0] * 0.9, p[1] + q[1], p[2]) for q in prof])
        g.loft(rings, "Leather_Charcoal", closed=True, caps=(True, True), smooth=True)
        # B pillar (between door window and rear cab wall)
        g.rbox((side * 1.19, 2.76, 0.925), (0.09, 0.68, 0.10), "Plastic_Charcoal", bevel=0.02, seg=2)
        g.rbox((side * 1.155, 2.70, 0.885), (0.10, 0.44, 0.05), "Leather_Navy", bevel=0.018, seg=2)
        # seat belt height adjuster + belt
        g.rbox((side * 1.148, 2.93, 0.875), (0.06, 0.11, 0.028), "Plastic_Satin", bevel=0.008)
        g.rbox((side * 1.158, 2.86, 0.868), (0.044, 0.018, 0.012), "Chrome", bevel=0.004)
        g.rbox((side * 1.150, 2.52, 0.862), (0.008, 0.66, 0.046), "Alcantara_Dark", bevel=0.002)
        # small coat hook on B pillar
        g.tube([(side * 1.14, 3.0, 0.93), (side * 1.10, 3.0, 0.93), (side * 1.10, 2.97, 0.93)], 0.007, "Chrome_Dark", seg=8)


def build_rear_wall(g):
    # rear cab bulkhead (shifted back to z~0.84..0.88 so it clears the seat headrests)
    g.rbox((0, 1.72, 0.850), (2.34, 1.30, 0.06), "Leather_Navy", bevel=0.03, seg=2)
    # padded centre panel
    g.rbox((0, 1.86, 0.888), (1.10, 0.92, 0.04), "Leather_Charcoal", bevel=0.035, seg=3)
    # horizontal cream band + orange piping
    g.rbox((0, 2.24, 0.912), (1.06, 0.26, 0.03), "Leather_Cream", bevel=0.02, seg=2)
    for yy in (2.30, 2.19):
        pts = [(x, yy, 0.931) for x in linspace(-0.48, 0.48, 30)]
        stitch_polyline(g, pts, "Thread_Orange", radius=0.0018, dash=0.012, gap=0.007)
    # upper rear wall + storage shelves
    g.rbox((0, 2.86, 0.835), (2.36, 0.86, 0.035), "Fabric_Headliner", bevel=0.02, seg=2)
    for sx in (-1, 1):
        g.rbox((sx * 0.60, 2.96, 0.875), (0.86, 0.36, 0.11), "Plastic_Charcoal", bevel=0.03, seg=2)
        g.rbox((sx * 0.60, 3.01, 0.935), (0.80, 0.26, 0.018), "Piano_Navy", bevel=0.02, seg=2)
        g.tube([(sx * 0.60 + x, 3.07, 0.935) for x in linspace(-0.34, 0.34, 8)], 0.008, "Chrome", seg=8)
    # centre rear ambient strip
    g.tube([(x, 2.58, 0.868) for x in linspace(-0.9, 0.9, 24)], 0.008, "Em_AmberDim", seg=6, caps=True)
    # rear floor step / engine cover hump
    g.rbox((0, 1.02, 0.98), (2.30, 0.10, 0.32), "Plastic_Charcoal", bevel=0.03)
    g.rbox((0, 1.075, 0.98), (2.20, 0.02, 0.26), "Rubber_Soft", bevel=0.008)


# ============================================================================ exterior cowl, hood, wipers
def build_cowl_hood(g, gw=None):
    # wiper cowl (matte dark plastic) at the base of the windscreen
    nx = 17
    rings = []
    for x in linspace(-1.14, 1.14, nx):
        t = x / 1.14
        # top surface follows the dash top edge in front of the screen
        pts = [(3.06, 2.468), (3.14, 2.474), (3.24, 2.486), (3.44, 2.505)]
        prof = [(z, y - 0.03 * t * t) for z, y in pts]
        ring = [(x, y, z) for z, y in prof]
        rings.append(ring)
    # create as a thin grid sheet with a front lip
    grid = [[(x, 2.474 + (z - 3.14) * 0.095 - 0.03 * (x / 1.14) ** 2, z) for z in linspace(3.06, 3.46, 6)] for x in linspace(-1.14, 1.14, nx)]
    g.grid(grid, "Plastic_Charcoal", smooth=True)
    # blue hood panel, rising ahead of the cowl
    hz = linspace(3.43, 4.15, 7)
    hx = linspace(-1.17, 1.17, 15)
    hood = []
    for x in hx:
        t = x / 1.17
        row = []
        for z in hz:
            u = (z - 3.43) / 0.72
            y = 2.497 + 0.080 * u - 0.040 * t * t - 0.035 * u * u + 0.02 * math.exp(-((abs(t) - 0.62) / 0.10) ** 2) * (1 - u)
            row.append((x, y, z))
        hood.append(row)
    g.grid(hood, "Paint_Blue", smooth=True)
    # hood centre spine + shut line
    g.tube([(0, 2.497 + 0.080 * ((z - 3.43) / 0.72) - 0.035 * ((z - 3.43) / 0.72) ** 2 + 0.004, z) for z in linspace(3.44, 4.12, 10)], 0.007, "Paint_DeepNavy", seg=6, caps=True)
    # cowl grille slats (defroster intake)
    for k in range(3):
        zz = 3.17 + k * 0.035
        g.rbox((0.0, 2.484 + (zz - 3.14) * 0.10, zz), (1.9, 0.006, 0.016), "Rubber", bevel=0.002, rot=((1, 0, 0), (0, 1, 0), (0, 0, 1)))
    # wiper arms + blades (parked at the bottom of the windscreen) -> separate module
    w = gw if gw is not None else g
    for (px, ang, length) in [(0.20, 0.20, 0.60), (0.93, 0.20, 0.60)]:
        # pivot
        py, pz = 2.532, 3.20
        w.cyl((px, 2.492, pz - 0.04), (px, py + 0.004, pz), 0.020, 0.016, "Plastic_Charcoal", seg=12)
        # arm from pivot toward -X (screen left), angled slightly up along the glass
        ex, ez = px - length * math.cos(ang) * 0.94, pz - 0.02 - 0.035
        pts = [vlerp((px, py + 0.006, pz), (ex, 2.560, ez), t) for t in linspace(0, 1, 7)]
        for i in range(len(pts)):
            t = i / (len(pts) - 1)
            pts[i] = (pts[i][0], pts[i][1] + 0.008 * math.sin(math.pi * t), pts[i][2] - 0.02 * math.sin(math.pi * t))
        w.tube(pts, 0.009, "Plastic_Charcoal", seg=8, caps=True)
        # blade: long rubber strip with a small spoiler
        b0 = (ex - 0.02, 2.572, ez - 0.008)
        b1 = (ex - 0.50, 2.566, ez - 0.036)
        w.tube([b0, vlerp(b0, b1, 0.5), b1], 0.010, "Rubber", seg=8, caps=True)
        w.rbox(vlerp(b0, b1, 0.5), (0.46, 0.020, 0.026), "Plastic_Charcoal", bevel=0.006,
               rot=((math.cos(0.07), 0, -math.sin(0.07)), (0, 1, 0), (math.sin(0.07), 0, math.cos(0.07))))
        # clip
        w.rbox(vlerp(b0, b1, 0.45), (0.04, 0.03, 0.038), "Plastic_Charcoal", bevel=0.006)


# ============================================================================ doors
def build_door(g, side):
    """Door card, armrest, switches, speaker, pull handle, tweeter, ambient strip, pockets."""
    S = side

    def X(v):
        return S * v

    def inward(d):
        return -S * d

    # ---- main upper panel (navy leather) from y 2.06..2.40
    zs = linspace(0.965, 2.695, 26)

    def panel_x(y):
        return 1.208 - 0.018 * math.sin(math.pi * clamp((y - 1.06) / 1.36))

    for (y0, y1, mat, nx, ny) in [(2.05, 2.405, "Leather_Navy", 26, 8), (1.07, 2.05, "SoftTouch", 26, 9)]:
        ys = linspace(y0, y1, ny)
        grid = [[(X(panel_x(y)), y, z) for y in ys] for z in zs]
        g.grid(grid, mat, smooth=True)

    # ---- padded top roll along the beltline
    rings = []
    for z in linspace(0.975, 2.675, 26):
        t = (z - 0.975) / 1.70
        end = min(1.0, min(t, 1 - t) / 0.035)
        scale = 0.55 + 0.45 * smoothstep(end)
        c = (X(1.172), 2.408 - 0.006 * ((z - 1.8) / 0.9) ** 2, z)
        prof = superellipse_pts(0.050 * scale, 0.041 * scale, n=20, e=2.5)
        rings.append([(c[0] + inward(p[0]) * -1.0 if False else c[0] + (-S) * p[0], c[1] + p[1], c[2]) for p in prof])
    g.loft(rings, "Leather_Charcoal", closed=True, caps=(True, True), smooth=True)
    # cream double stitch lines along the roll (cabin-facing)
    for th in (-0.55, 0.55):
        sp = []
        for z in linspace(1.01, 2.64, 60):
            c = (X(1.172), 2.408 - 0.006 * ((z - 1.8) / 0.9) ** 2, z)
            r = 0.050 * math.cos(th) + 0.002
            sp.append((c[0] + inward(r) * -1.0 if False else c[0] + (-S) * r, c[1] + 0.041 * math.sin(th), c[2]))
        stitch_polyline(g, sp, "Thread_Cream", radius=0.0019, dash=0.014, gap=0.008)
    # beltline weatherstrip
    g.tube([(X(1.183), 2.456, z) for z in linspace(0.975, 2.68, 14)], 0.013, "Rubber", seg=8, caps=True)

    # ---- warm ambient light strip tucked under the top roll
    g.rbox((X(1.155), 2.352, 1.82), (0.02, 0.030, 1.56), "Piano_Black", bevel=0.006, seg=1)
    g.tube([(X(1.147), 2.356, z) for z in linspace(1.06, 2.58, 20)], 0.0065, "Em_Amber", seg=7, caps=True)

    # ---- cream leather insert pad with quilting
    qy0, qy1, qz0, qz1 = 1.60, 2.27, 1.24, 2.20

    def inset_pt(u, v, bulge=0.020):
        z = lerp(qz0, qz1, u)
        y = lerp(qy0, qy1, v)
        edge = min(1.0, min(u, 1 - u) / 0.06, min(v, 1 - v) / 0.12)
        b = bulge * smoothstep(edge)
        return (X(1.203 - b), y, z)
    nu, nv = 16, 10
    grid = [[inset_pt(i / (nu - 1), j / (nv - 1)) for j in range(nv)] for i in range(nu)]
    g.grid(grid, "Leather_Cream", smooth=True)
    # orange piping around the insert
    border = []
    for u in linspace(0, 1, 9):
        border.append(inset_pt(u, 0.0, 0.006))
    for v in linspace(0, 1, 7):
        border.append(inset_pt(1.0, v, 0.006))
    for u in linspace(1, 0, 9):
        border.append(inset_pt(u, 1.0, 0.006))
    for v in linspace(1, 0, 7):
        border.append(inset_pt(0.0, v, 0.006))
    g.tube(border + [border[0]], 0.0042, "Accent_Orange", seg=6, caps=False)
    # vertical quilt stitching in orange
    for k in range(1, 8):
        u = k / 8.0
        sp = [vadd(inset_pt(u, v, 0.0205), (inward(0.0015), 0, 0)) for v in linspace(0.08, 0.92, 16)]
        stitch_polyline(g, sp, "Thread_Orange", radius=0.0017, dash=0.012, gap=0.008)

    # ---- orange leather accent band above the insert
    g.rbox((X(1.186), 2.325, 1.61), (0.022, 0.048, 1.26), "Accent_Orange", bevel=0.010, seg=2)
    sp = [(X(1.173), 2.336, z) for z in linspace(1.0, 2.22, 42)]
    stitch_polyline(g, sp, "Thread_Cream", radius=0.0018, dash=0.013, gap=0.008)

    # ---- armrest (sculpted, navy leather with orange piping)
    rings = []
    for z in linspace(1.16, 2.38, 22):
        t = (z - 1.16) / 1.22
        end = min(1.0, min(t, 1 - t) / 0.10)
        sc = 0.45 + 0.55 * smoothstep(end)
        cx = X(1.102 - 0.012 * math.sin(math.pi * t))
        cy = 1.915 - 0.020 * smoothstep((t - 0.45) / 0.55) * 0.0
        # rounded rectangular section (wider than tall), slightly sloping down to the front
        prof = superellipse_pts(0.074 * sc, 0.050 * sc, n=24, e=2.8)
        rings.append([(cx + inward(p[0]) * -1.0 if False else cx + (-S) * p[0], cy + p[1], z) for p in prof])
    g.loft(rings, "Leather_Charcoal", closed=True, caps=(True, True), smooth=True)
    # armrest top stitching + orange piping along its outer seam
    for off in (-0.032, 0.032):
        sp = [(X(1.088 + 0.006 * math.sin(math.pi * (z - 1.16) / 1.22)), 1.960 - 0.001, z + off) for z in linspace(1.24, 2.30, 34)]
        stitch_polyline(g, sp, "Thread_Cream", radius=0.0018, dash=0.013, gap=0.008)
    g.tube([(X(1.030 + 0.004 * math.sin(math.pi * (z - 1.16) / 1.22)), 1.918, z) for z in linspace(1.20, 2.34, 16)], 0.0040, "Accent_Orange", seg=6, caps=True)
    # armrest end caps in satin dark metal
    g.rbox((X(1.085), 1.915, 2.385), (0.10, 0.075, 0.022), "Alu_Satin", bevel=0.008, seg=2)

    # ---- window switch pod on the armrest top
    g.rbox((X(1.070), 1.972, 2.06), (0.064, 0.018, 0.20), "Piano_Black", rot=((1, 0, 0), (0, 1, 0), (0, 0, 1)), bevel=0.008, seg=2)
    for k in range(4):
        zz = 1.985 + k * 0.043
        g.rbox((X(1.064), 1.986, zz), (0.034, 0.010, 0.028), "Plastic_Satin", bevel=0.004)
        g.rbox((X(1.061), 1.993, zz - 0.004), (0.018, 0.004, 0.006), "Em_AmberDim" if k == 0 else "Plastic_Charcoal", bevel=0.0015)
    # window-lock button
    g.rbox((X(1.096), 1.982, 2.13), (0.018, 0.008, 0.026), "Plastic_Satin", bevel=0.003)
    # ---- door pull handle (satin chrome lever in a dark recess) near the front top of the card
    g.rbox((X(1.192), 2.262, 2.545), (0.030, 0.105, 0.20), "Piano_Black", bevel=0.018, seg=2)
    g.rbox((X(1.186), 2.300, 2.545), (0.026, 0.030, 0.135), "Alu_Brushed", bevel=0.010, seg=2)
    g.rbox((X(1.170), 2.300, 2.472), (0.030, 0.040, 0.030), "Chrome", bevel=0.010, seg=2)
    g.rbox((X(1.170), 2.240, 2.548), (0.020, 0.026, 0.060), "Plastic_Satin", bevel=0.006)
    g.rbox((X(1.160), 2.240, 2.548), (0.008, 0.010, 0.032), "Em_AmberDim", bevel=0.002)

    # ---- tweeter pod on the sail corner (front-top of the door, under the mirror)
    tc = (X(1.168), 2.318, 2.648)
    tn = vnorm((-S * 0.90, 0.16, -0.42))
    tu = vnorm(vcross((0, 0, 1), tn))
    tv = vnorm(vcross(tn, tu))
    # housing (flattened ellipsoid-ish via loft)
    rings = []
    for k, rr in enumerate([0.064, 0.062, 0.054, 0.044]):
        dd = [0.0, 0.012, 0.022, 0.028][k]
        cc = vadd(tc, vmul(tn, dd))
        ring = []
        for a in range(24):
            ang = 2 * math.pi * a / 24
            ring.append(vadd(cc, vadd(vmul(tu, rr * math.cos(ang)), vmul(tv, rr * math.sin(ang)))))
        rings.append(ring)
    g.loft(rings, "Piano_Navy", closed=True, caps=(False, True), smooth=True)
    # chrome bezel ring
    g.torus_ring if False else None
    torus_ring(g, vadd(tc, vmul(tn, 0.028)), tu, tv, tn, 0.045, 0.0055, "Chrome", seg_major=28, seg_minor=7)
    # grille disc: concentric perforated rings
    gc = vadd(tc, vmul(tn, 0.027))
    g.disc(gc, tn, 0.042, "Knurl_Dark", seg=28, up=tv)
    for rr in (0.014, 0.024, 0.034):
        torus_ring(g, vadd(gc, vmul(tn, 0.0015)), tu, tv, tn, rr, 0.0022, "Plastic_Charcoal", seg_major=24, seg_minor=5)
    g.disc(vadd(gc, vmul(tn, 0.004)), tn, 0.010, "Accent_Orange", seg=18, up=tv)

    # ---- lower door speaker grille
    sc_ = (X(1.185), 1.43, 1.66)
    sn = (-S, 0, 0)
    su = (0, 0, 1)
    sv = (0, 1, 0)
    torus_ring(g, vadd(sc_, vmul(sn, 0.008)), su, sv, sn, 0.118, 0.009, "Chrome_Dark", seg_major=40, seg_minor=8)
    g.disc(vadd(sc_, vmul(sn, 0.006)), sn, 0.112, "Piano_Black", seg=36, up=sv)
    for rr in (0.030, 0.052, 0.074, 0.094):
        torus_ring(g, vadd(sc_, vmul(sn, 0.009)), su, sv, sn, rr, 0.0036, "Chrome_Dark", seg_major=36, seg_minor=5)
    g.disc(vadd(sc_, vmul(sn, 0.012)), sn, 0.024, "Alu_Satin", seg=24, up=sv)

    # ---- lower map pocket (bulging leather pocket)
    rings = []
    for z in linspace(1.10, 2.30, 18):
        t = (z - 1.10) / 1.20
        sc = 0.55 + 0.45 * smoothstep(min(1.0, min(t, 1 - t) / 0.08))
        c = (X(1.148), 1.235 + 0.015 * math.sin(math.pi * t), z)
        prof = superellipse_pts(0.045 * sc, 0.115 * sc, n=20, e=2.6)
        rings.append([(c[0] + (-S) * p[0], c[1] + p[1], c[2]) for p in prof])
    g.loft(rings, "Leather_Navy", closed=True, caps=(True, True), smooth=True)
    # pocket lip with orange piping
    g.tube([(X(1.108 + 0.012 * math.sin(math.pi * (z - 1.10) / 1.2)), 1.325 + 0.012 * math.sin(math.pi * (z - 1.10) / 1.2), z) for z in linspace(1.16, 2.24, 16)], 0.0055, "Accent_Orange", seg=7, caps=True)
    # bottle net suggestion: 3 vertical straps
    for zz in (1.46, 1.62, 1.78):
        g.rbox((X(1.104), 1.235, zz), (0.010, 0.15, 0.030), "Alcantara_Dark", bevel=0.004)
    # door sill light under the card
    g.tube([(X(1.196), 1.085, z) for z in linspace(1.05, 2.2, 10)], 0.006, "Em_AmberDim", seg=6, caps=True)

    # ---- bottom sill (brushed aluminium kick plate)
    g.rbox((X(1.204), 1.070, 1.80), (0.07, 0.026, 1.66), "Alu_Brushed", bevel=0.006, seg=2)
    g.text("SHANHAI", (X(1.166), 1.071, 1.60), (0, 0, 1 if S > 0 else -1), (0, 1, 0), "Piano_Black", size=0.022, font="bold",
           spacing=1.3, extrude=0.0006, normal=(-S, 0, 0))


# ============================================================================ exterior mirrors
def mirror_rect_pts(hw, hh, r, n=4):
    return rrect_pts(hw, hh, r, n)


def build_mirror(g, side):
    """Big truck mirror head outside the side window; mirror face angled toward the driver."""
    S = side
    cx, cy, cz = S * 1.435, 2.405, 2.705
    # housing: loft of rounded rectangles along X (thin in X, facing back)
    # local frame: right = toward vehicle rear (-Z) is the mirror's main face plane; face normal toward driver (-Z, -X)
    # Build the head as a rounded slab in the Y-Z plane with thickness along X.
    hw, hh = 0.088, 0.168   # half-size in Z (width) and Y (height)
    def head_ring(scale, dx):
        pts = rrect_pts(hw * scale, hh * scale, 0.045 * scale, n=5)
        out = []
        for (u, v) in pts:
            # u along Z (rear-front), v along Y. Face front of housing is at smaller x (toward cab)
            z = cz + u
            y = cy + v
            # slight forward sweep: top leans forward
            z += (v / hh) * 0.035 + dx * 0.0
            out.append((cx + dx - S * 0.0 + (-S) * (-dx) * 0.0 + dx, y, z))
        return out
    # rings along X from outer back (away from cab, +X*S) to front rim (toward cab, -X*S)
    rings = []
    for (sc, dx) in [(0.80, 0.050), (0.96, 0.036), (1.0, 0.010), (1.0, -0.028), (0.94, -0.045), (0.84, -0.040)]:
        ring = []
        for (u, v) in rrect_pts(hw * sc, hh * sc, 0.050 * sc, n=5):
            z = cz + u + (v / hh) * 0.030
            # the housing's cab-facing rim is closer to the cab: shift x by -S*0.02 at the rim
            ring.append((cx + S * dx, cy + v, z))
        rings.append(ring)
    g.loft(rings, "Paint_DeepNavy", closed=True, caps=(True, True), smooth=True)
    # chrome belt line on housing
    for vv in (-0.088,):
        g.tube([(cx - S * 0.046, cy + vv, cz + u + (vv / hh) * 0.03) for u in linspace(-hw * 0.78, hw * 0.78, 9)], 0.005, "Chrome", seg=6, caps=True)
    # orange indicator strip on outer edge (front)
    g.rbox((cx - S * 0.020, cy - 0.118, cz + hw + 0.002), (0.052, 0.040, 0.010), "Lens_Amber", bevel=0.005, seg=2)
    # mirror glass (large main mirror), on cab-facing side, slightly yawed toward driver
    face_c = (cx - S * 0.050, cy + 0.030, cz - 0.004)
    # normal points back toward the driver: (-S*0.35, 0.06, -0.93) -> right/up for reading
    n = vnorm((-S * 0.52, 0.16, -0.84))
    r = vnorm(vcross((0, 1, 0), n))   # screen right as seen by the driver
    if r[0] * (-1) < 0:
        r = vmul(r, -1)
    up = vnorm(vcross(n, r))
    # make sure up points up
    if up[1] < 0:
        up = vmul(up, -1)
        r = vmul(r, -1)
    # main glass 0.205 wide x 0.255 tall
    decal(g, vadd(face_c, vmul(n, 0.004)), r, up, 0.205, 0.255, "Mirror_Glass")
    # bezel around glass
    for (cc, ww, hh2, rr) in [(vadd(face_c, vmul(n, 0.002)), 0.225, 0.275, 0.025)]:
        pts = rrect_pts(ww / 2, hh2 / 2, rr, n=5)
        g.tube([vadd(cc, vadd(vmul(r, p[0]), vmul(up, p[1]))) for p in pts] + [vadd(cc, vadd(vmul(r, pts[0][0]), vmul(up, pts[0][1])))], 0.0085, "Plastic_Charcoal", seg=8, caps=False)
    # wide-angle mirror below
    face2 = (cx - S * 0.052, cy - 0.150, cz - 0.004)
    decal(g, vadd(face2, vmul(n, 0.004)), r, up, 0.170, 0.070, "Mirror_Glass",
          uv=((0.05, 0.25), (0.95, 0.25), (0.95, 0.75), (0.05, 0.75)))
    pts = rrect_pts(0.094, 0.044, 0.02, n=4)
    g.tube([vadd(face2, vadd(vmul(r, p[0]), vmul(up, p[1]))) for p in pts] + [vadd(face2, vadd(vmul(r, pts[0][0]), vmul(up, pts[0][1])))], 0.006, "Plastic_Charcoal", seg=8, caps=False)
    # mirror arm: from the head toward the cab A-pillar / door corner
    arm = [(cx + S * 0.04, cy + 0.03, cz + 0.03), (S * 1.495, cy + 0.01, cz + 0.01), (S * 1.37, cy - 0.03, 2.84), (S * 1.262, cy - 0.04, 2.80)]
    g.tube(arm, 0.026, "Plastic_Charcoal", seg=12, caps=True)
    g.rbox((S * 1.248, cy - 0.045, 2.79), (0.070, 0.20, 0.10), "Plastic_Charcoal", bevel=0.022, seg=2)
    g.rbox((S * 1.214, cy - 0.045, 2.79), (0.012, 0.15, 0.065), "Plastic_Satin", bevel=0.006)
    # small lower support arm
    g.tube([(cx + S * 0.02, cy - 0.12, cz - 0.02), (S * 1.49, cy - 0.16, cz - 0.04), (S * 1.38, cy - 0.17, 2.72), (S * 1.262, cy - 0.15, 2.67)], 0.016, "Plastic_Charcoal", seg=10, caps=True)
    g.rbox((S * 1.246, cy - 0.155, 2.66), (0.060, 0.085, 0.075), "Plastic_Charcoal", bevel=0.018, seg=2)


# ============================================================================ seats
def build_seat(g, side, cx=0.58, style=0):
    """Flagship truck seat: cushion, bolsters, backrest with side wings, integrated headrest, piping."""
    # pedestal / base
    g.rbox((cx, 1.28, 1.46), (0.40, 0.42, 0.44), "Plastic_Charcoal", bevel=0.04, seg=2)
    g.rbox((cx, 1.12, 1.46), (0.50, 0.08, 0.54), "Plastic_Charcoal", bevel=0.03, seg=2)
    # seat cushion: shaped loft along z (from front z=1.72 to rear z=1.10)
    rings = []
    for z in linspace(1.08, 1.74, 16):
        t = (z - 1.08) / 0.66
        # cushion base surface: top at y ~1.70, rising toward front slightly
        cy = 1.575 + 0.055 * (1 - t) ** 2 - 0.015 * t
        hw = 0.255 + 0.022 * math.sin(math.pi * t)
        prof = []
        for p in superellipse_pts(hw, 0.105, n=28, e=3.2):
            # side bolsters rise at edges for y>0
            lift = 0.045 * smoothstep((abs(p[0]) - 0.13) / 0.12) if p[1] > 0 else 0.0
            prof.append((cx + p[0], cy + p[1] + lift, z))
        rings.append(prof)
    g.loft(rings, "Leather_Navy", closed=True, caps=(True, True), smooth=True)
    # cushion centre insert (cream alcantara-ish) slightly raised
    grid = []
    for z in linspace(1.15, 1.68, 14):
        t = (z - 1.15) / 0.53
        row = []
        for u in linspace(-1, 1, 9):
            x = cx + u * 0.135
            y = 1.685 + 0.020 * (1 - u * u) - 0.012 * (t - 0.4) ** 2 * 4 + 0.010 * math.sin(math.pi * t)
            row.append((x, y, z))
        grid.append(row)
    g.grid(grid, "Alcantara_Dark", smooth=True)
    # pattern stitching on cushion insert
    for k in range(1, 6):
        z = lerp(1.17, 1.66, k / 6.0)
        sp = [(cx + u * 0.125, 1.695 + 0.018 * (1 - u * u) - 0.010 * ((z - 1.15) / 0.53 - 0.4) ** 2 * 4 + 0.008, z) for u in linspace(-1, 1, 12)]
        g.tube(sp, 0.0030, "Thread_Orange", seg=5, caps=True)
    # side piping along cushion top edges
    for sx in (-1, 1):
        sp = [(cx + sx * 0.235, 1.655 + 0.04 * (0.5 + 0.5 * math.cos((z - 1.08) / 0.66 * 2 * math.pi)), z) for z in linspace(1.12, 1.72, 25)]
        g.tube(sp, 0.0055, "Leather_Cream", seg=6, caps=True)

    # seat backrest: reclined; the occupant side is +Z (toward the windscreen), rear shell faces the cab rear
    def back_cz(t):
        return 1.170 - 0.115 * t - 0.025 * t * t

    rings = []
    for y in linspace(1.66, 2.56, 20):
        t = (y - 1.66) / 0.89
        cz = back_cz(t)
        hw = 0.250 + 0.028 * math.sin(math.pi * clamp(t * 1.25)) - 0.020 * t
        depth = 0.105 - 0.02 * t
        prof = superellipse_pts(hw, depth, n=28, e=3.0)
        ring = []
        for (u, v) in prof:
            # side wings wrap forward around the occupant (+Z)
            wrap = 0.055 * smoothstep((abs(u) - 0.12) / 0.13) * (1 if v > 0 else 0.35)
            ring.append((cx + u, y, cz + v + wrap))
        rings.append(ring)
    g.loft(rings, "Leather_Navy", closed=True, caps=(True, True), smooth=True)
    # backrest centre insert with vertical channel quilting (cream leather, occupant side)
    grid = []
    for y in linspace(1.80, 2.43, 14):
        t = (y - 1.66) / 0.89
        cz = back_cz(t)
        row = []
        for u in linspace(-1, 1, 11):
            x = cx + u * 0.135
            z = cz + 0.094 + 0.012 * (1 - u * u) + 0.005 * math.sin(u * 3.0)
            row.append((x, y, z))
        grid.append(row)
    g.grid(grid, "Leather_Cream", smooth=True)
    for k in range(1, 6):
        u = -1 + 2 * k / 6.0
        sp = [(cx + u * 0.128, y, back_cz((y - 1.66) / 0.89) + 0.109 + 0.008 * (1 - u * u) + 0.002) for y in linspace(1.83, 2.41, 14)]
        g.tube(sp, 0.0028, "Thread_Orange", seg=5, caps=True)
    # side bolster piping (on the wing shoulders toward the occupant)
    for sx in (-1, 1):
        sp = []
        for y in linspace(1.70, 2.51, 24):
            t = (y - 1.66) / 0.89
            sp.append((cx + sx * (0.262 + 0.02 * math.sin(math.pi * clamp(t * 1.2)) - 0.02 * t), y, back_cz(t) + 0.060))
        g.tube(sp, 0.0058, "Leather_Cream", seg=6, caps=True)
    # orange accent band on the outer side of each wing (visible from front and rear)
    for sx in (-1, 1):
        t0 = (2.37 - 1.66) / 0.89
        g.rbox((cx + sx * 0.262, 2.37, back_cz(t0) + 0.010), (0.016, 0.15, 0.072), "Accent_Orange", rot=((1, 0, 0), (0, 0.985, 0.17), (0, -0.17, 0.985)), bevel=0.008, seg=2)

    # integrated headrest with adjustable side wings (occupant side +Z)
    rings = []
    for y in linspace(2.47, 2.79, 11):
        t = (y - 2.47) / 0.32
        w = 0.150 - 0.030 * max(0.0, t - 0.55) ** 1.4 * 4.0 + 0.018 * math.sin(math.pi * clamp(t * 1.1))
        cz = 1.048 - 0.030 * t
        d = 0.082 - 0.012 * t
        prof = superellipse_pts(max(0.05, w), d, n=24, e=2.9)
        rings.append([(cx + u, y, cz + v + 0.028 * smoothstep((abs(u) - 0.08) / 0.08) * (1 if v > 0 else 0)) for (u, v) in prof])
    g.loft(rings, "Leather_Navy", closed=True, caps=(True, True), smooth=True)
    # cream headrest insert on the occupant side, hugging the front surface
    hrot = ((1, 0, 0), (0, 0.994, -0.11), (0, 0.11, 0.994))
    hc_z = 1.048 - 0.030 * 0.5 + 0.076 + 0.010
    g.rbox((cx, 2.622, hc_z), (0.190, 0.170, 0.050), "Leather_Cream", rot=hrot, bevel=0.030, seg=3)
    loop = [(cx + u, 2.622 + v * 0.985, hc_z + 0.022 - v * 0.17) for (u, v) in rrect_pts(0.090, 0.078, 0.032, n=5)]
    for i in range(len(loop)):
        g.tube([loop[i], loop[(i + 1) % len(loop)]], 0.0028, "Accent_Orange", seg=6, caps=True)
    g.text("SHANHAI", (cx, 2.638, hc_z + 0.0285), (-1, 0, 0), (0, 0.985, -0.17), "Thread_Orange", size=0.022, font="bold", spacing=1.35, extrude=0.0009, normal=(0, 0.17, 0.985))
    g.text("山海物流", (cx, 2.598, hc_z + 0.0215), (-1, 0, 0), (0, 0.985, -0.17), "Leather_Navy", size=0.015, font="cn", spacing=1.4, extrude=0.0007, normal=(0, 0.17, 0.985))
    # embroidered wordmark on the rear of the headrest (seen in the rear overview)
    hrear = 1.048 - 0.030 * 0.52 - (0.082 - 0.012 * 0.52) - 0.004
    g.text("SHANHAI", (cx, 2.635, hrear), (-1, 0, 0), (0, 1, 0), "Alu_Satin", size=0.024, font="bold", spacing=1.38, extrude=0.0010, normal=(0, 0, -1))
    g.text("山海物流", (cx, 2.600, hrear - 0.003), (-1, 0, 0), (0, 1, 0), "Thread_Orange", size=0.015, font="cn", spacing=1.4, extrude=0.0007, normal=(0, 0, -1))
    # headrest adjust buttons on the sides
    for sx in (-1, 1):
        g.rbox((cx + sx * 0.155, 2.53, 1.030), (0.024, 0.055, 0.036), "Piano_Black", bevel=0.008, seg=2)
        g.rbox((cx + sx * 0.168, 2.53, 1.030), (0.006, 0.030, 0.016), "Chrome", bevel=0.002)

    # rear hard-shell panel with brushed inlay, wordmark and leather map pocket (seen from the rear overview)
    srot = ((1, 0, 0), (0, 0.985, 0.17), (0, -0.17, 0.985))
    # plane: P(u,v) = (cx+u, 2.095 + 0.985 v, 0.992 - 0.17 v); outward normal = (0, -0.17, -0.985)
    g.rbox((cx, 2.095, 0.992), (0.436, 0.70, 0.046), "Leather_Charcoal", rot=srot, bevel=0.034, seg=3)
    g.rbox((cx, 2.095 + 0.985 * 0.11 - 0.005, 0.992 - 0.17 * 0.11 - 0.028), (0.016, 0.42, 0.007), "Alu_Brushed", rot=srot, bevel=0.003, seg=1)
    sloop = [(cx + u, 2.095 + 0.985 * v - 0.005, 0.992 - 0.17 * v - 0.026) for (u, v) in rrect_pts(0.202, 0.330, 0.030, n=5)]
    for i in range(len(sloop)):
        g.tube([sloop[i], sloop[(i + 1) % len(sloop)]], 0.0028, "Accent_Orange", seg=6, caps=True)
    g.text("SHANHAI", (cx, 2.095 + 0.985 * 0.245 - 0.006, 0.992 - 0.17 * 0.245 - 0.028), (-1, 0, 0), (0, 0.985, -0.17), "Alu_Satin", size=0.030, font="bold", spacing=1.35, extrude=0.0012, normal=(0, -0.17, -0.985))
    g.text("山海物流", (cx, 2.095 + 0.985 * 0.205 - 0.006, 0.992 - 0.17 * 0.205 - 0.028), (-1, 0, 0), (0, 0.985, -0.17), "Thread_Orange", size=0.019, font="cn", spacing=1.4, extrude=0.0009, normal=(0, -0.17, -0.985))
    # leather map pocket lower on the shell
    g.rbox((cx, 1.930, 0.984), (0.300, 0.170, 0.048), "Leather_Navy", rot=srot, bevel=0.030, seg=3)
    g.tube([(cx + u, 2.010, 0.960) for u in linspace(-0.125, 0.125, 9)], 0.0042, "Accent_Orange", seg=6, caps=True)
    sp_p = [(cx + u, 2.000, 0.958) for u in linspace(-0.115, 0.115, 30)]
    stitch_polyline(g, sp_p, "Thread_Cream", radius=0.0016, dash=0.012, gap=0.008)

    # inner armrest on the console side (only if requested)
    if style == 1:
        g.rbox((cx - side * 0.262, 1.90, 1.44), (0.075, 0.09, 0.42), "Leather_Charcoal", bevel=0.03, seg=2)


# ============================================================================ floor, mats, pedals, sills
def build_floor(g):
    # main floor carpet (slightly raised centre tunnel is handled by console)
    grid = []
    for z in linspace(0.86, 3.02, 9):
        row = []
        for x in linspace(-1.20, 1.20, 11):
            y = 1.045 + 0.035 * smoothstep((abs(x) - 0.55) / 0.65) * 0 + 0.018 * ((z - 1.9) / 1.1) ** 2
            row.append((x, y, z))
        grid.append(row)
    g.grid(grid, "Carpet_Floor", smooth=True)
    # rubber floor mats (driver & passenger) with raised edges
    for cx in (0.58, -0.58):
        g.rbox((cx, 1.080, 2.06), (0.78, 0.028, 1.10), "Rubber_Soft", bevel=0.022, seg=2)
        # raised border + heel pad
        g.rbox((cx, 1.098, 2.10), (0.68, 0.010, 0.98), "Alcantara_Dark", bevel=0.03, seg=1)
        g.rbox((cx, 1.102, 2.30), (0.34, 0.010, 0.24), "Rubber", bevel=0.012, seg=2)
        # embossed logo strip
        g.text("SHANHAI", (cx, 1.110, 1.68), (-1, 0, 0), (0, 0, 1), "Alu_Satin", size=0.026, font="bold", spacing=1.3,
               extrude=0.0008, normal=(0, 1, 0))
    # step sills under doors
    for side in (1, -1):
        g.rbox((side * 1.185, 1.10, 1.82), (0.10, 0.07, 1.72), "Plastic_Charcoal", bevel=0.02, seg=2)
        g.rbox((side * 1.165, 1.145, 1.82), (0.055, 0.012, 1.56), "Alu_Brushed", bevel=0.004, seg=2)
        g.text("SHANHAI  ·  山海物流", (side * 1.16, 1.153, 1.82), (-1 if side > 0 else 1, 0, 0), (0, 0, 1 if side > 0 else -1),
               "Piano_Black", size=0.022, font="cn", spacing=1.15, extrude=0.0005, normal=(0, 1, 0))
    # pedals: organ-type accelerator + wide brake
    # brake pedal
    g.rbox((0.46, 1.32, 2.84), (0.13, 0.20, 0.028), "Rubber", rot=((1, 0, 0), (0, 0.94, -0.34), (0, 0.34, 0.94)), bevel=0.008, seg=2)
    g.rbox((0.46, 1.32, 2.855), (0.115, 0.175, 0.010), "Alu_Brushed", rot=((1, 0, 0), (0, 0.94, -0.34), (0, 0.34, 0.94)), bevel=0.004, seg=1)
    for k in range(5):
        g.rbox((0.46 + (k - 2) * 0.022, 1.32, 2.864), (0.008, 0.15, 0.006), "Rubber", rot=((1, 0, 0), (0, 0.94, -0.34), (0, 0.34, 0.94)), bevel=0.002)
    g.tube([(0.46, 1.42, 2.80), (0.46, 1.56, 2.70), (0.46, 1.68, 2.62)], 0.014, "Plastic_Charcoal", seg=8)
    # accelerator pedal (tall organ pedal)
    rot_a = ((1, 0, 0), (0, 0.88, -0.48), (0, 0.48, 0.88))
    g.rbox((0.70, 1.30, 2.86), (0.075, 0.24, 0.026), "Rubber", rot=rot_a, bevel=0.008, seg=2)
    g.rbox((0.70, 1.30, 2.878), (0.062, 0.215, 0.012), "Alu_Brushed", rot=rot_a, bevel=0.004, seg=1)
    for k in range(6):
        g.rbox((0.70 + (k - 2.5) * 0.0105, 1.30, 2.886), (0.005, 0.19, 0.005), "Rubber", rot=rot_a, bevel=0.001)
    g.tube([(0.70, 1.46, 2.80), (0.70, 1.58, 2.72)], 0.012, "Plastic_Charcoal", seg=8)
    # dead pedal / footrest
    g.rbox((0.95, 1.30, 2.82), (0.11, 0.26, 0.03), "Alu_Brushed", rot=((1, 0, 0), (0, 0.86, -0.50), (0, 0.50, 0.86)), bevel=0.008, seg=2)
    # firewall / lower bulkhead under the dash (closes footwell)
    g.rbox((0.02, 1.62, 2.98), (2.36, 1.16, 0.08), "Plastic_Charcoal", bevel=0.03, seg=1)
    g.rbox((0.02, 1.36, 2.94), (2.20, 0.30, 0.06), "SoftTouch", bevel=0.03, seg=2)
