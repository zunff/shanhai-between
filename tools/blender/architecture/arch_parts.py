# -*- coding: utf-8 -*-
"""
arch_parts.py - PART 1 of the Jiangnan architecture kit: walls, timber structure, doors/windows,
roof modules and ridges.  Every builder returns an MB whose pivot follows the kit convention
(see KIT_SPECS in arch_kit.py / MANIFEST.md).  These same builders are called by assemble_house.py.
"""
import math
import random

from mathutils import Vector, Matrix

from arch_core import (MB, V, T, RX, RY, RZ, S, basis, clamp, lerp, smoothstep, _n,
                       add_quad, add_box, add_box_local, add_beam, add_cylinder, add_lathe, add_ellipsoid,
                       add_torus, add_disc, add_swept, sweep_path,
                       roof_patch, roof_ridge_line, ridge_end_tail, eave_corner_up)

TAU = math.tau
PI = math.pi


# =============================================================================
#  shared little helpers
# =============================================================================
def wall_face(mb, x0, x1, y0, y1, z, side="front", mat="M_Plaster", uv=(0.0, 1.0, 0.0, 1.0), flip_u=False):
    """Textured plane on a local axis-aligned wall.  side 'front' faces +Z, 'back' faces -Z.
    uv = (u0, u1, v0, v1); u runs left->right as seen from OUTSIDE, v bottom->top."""
    u0, u1, v0, v1 = uv
    if side == "front":
        if flip_u:
            uvq = [(u1, v0), (u0, v0), (u0, v1), (u1, v1)]
        else:
            uvq = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        mb.poly([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], mat, uvq)
    else:
        if flip_u:
            uvq = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        else:
            uvq = [(u1, v0), (u0, v0), (u0, v1), (u1, v1)]
        mb.poly([(x1, y0, z), (x0, y0, z), (x0, y1, z), (x1, y1, z)], mat, uvq)


def side_face(mb, x, y0, y1, z0, z1, side="right", mat="M_Plaster", uv=(0.0, 1.0, 0.0, 1.0), flip_u=False):
    """Textured plane on the local X-facing side of a slab: 'right' faces +X (right = -Z), 'left' faces -X."""
    u0, u1, v0, v1 = uv
    if side == "right":
        if flip_u:
            uvq = [(u1, v0), (u0, v0), (u0, v1), (u1, v1)]
        else:
            uvq = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        mb.poly([(x, y0, z1), (x, y0, z0), (x, y1, z0), (x, y1, z1)], mat, uvq)
    else:
        if flip_u:
            uvq = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        else:
            uvq = [(u1, v0), (u0, v0), (u0, v1), (u1, v1)]
        mb.poly([(x, y0, z0), (x, y0, z1), (x, y1, z1), (x, y1, z0)], mat, uvq)


def bar2d(mb, x0, y0, x1, y1, thick, z0, z1, mat, chamfer=0.0):
    """A flat lattice bar between 2D points (in the local XY plane), extruded in Z."""
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    if L < 1e-5:
        return
    ux, uy = dx / L, dy / L
    nx, ny = -uy * thick / 2.0, ux * thick / 2.0
    # extend the bar by half thickness so joints overlap cleanly
    ex, ey = ux * thick * 0.45, uy * thick * 0.45
    ax0, ay0 = x0 - ex + nx, y0 - ey + ny
    ax1, ay1 = x0 - ex - nx, y0 - ey - ny
    bx0, by0 = x1 + ex + nx, y1 + ey + ny
    bx1, by1 = x1 + ex - nx, y1 + ey - ny
    c = [(ax0, ay0), (ax1, ay1), (bx1, by1), (bx0, by0)]  # CW? we define faces explicitly
    # 4 side faces only (no end caps: bars overlap at every joint) -> 8 tris/bar instead of 12
    cx = (x0 + x1) / 2; cy = (y0 + y1) / 2
    M = basis((cx, cy, (z0 + z1) / 2), (ux, uy, 0), (-uy, ux, 0), (0, 0, 1))
    hl = L / 2 + thick * 0.25; hw = thick / 2; hz = (z1 - z0) / 2

    def P(a, b, c):
        q = M @ Vector((a, b, c))
        return (q.x, q.y, q.z)
    a0 = P(-hl, -hw, -hz); a1 = P(hl, -hw, -hz); a2 = P(hl, hw, -hz); a3 = P(-hl, hw, -hz)
    b0 = P(-hl, -hw, hz); b1 = P(hl, -hw, hz); b2 = P(hl, hw, hz); b3 = P(-hl, hw, hz)
    mb.poly([a0, a3, a2, a1], mat, None)
    mb.poly([b0, b1, b2, b3], mat, None)
    mb.poly([a0, a1, b1, b0], mat, None)
    mb.poly([a2, a3, b3, b2], mat, None)
    mb.poly([a3, a0, b0, b3], mat, None)
    mb.poly([a1, a2, b2, b1], mat, None)


def _rot_rect(mb, cx, cy, w, h, ang, thick, z0, z1, mat):
    """Small rotated bar (for diamond / 卍 / 海棠 accents)."""
    ux, uy = math.cos(ang), math.sin(ang)
    M = basis((cx, cy, (z0 + z1) / 2), (ux, uy, 0), (-uy, ux, 0), (0, 0, 1))
    add_box_local(mb, M, -w / 2, w / 2, -h / 2, h / 2, -(z1 - z0) / 2, (z1 - z0) / 2, mat, None)


# =============================================================================
#  WALLS / STONE BASE
# =============================================================================
def wall_plaster_mb(name="ARCH_Wall_Plaster", w=3.6, h=3.2, thick=0.14, border=0.055, variant=0, uv=(0.0, 1.0, 0.0, 1.0)):
    """Raised, moulded plaster wall panel.  Local: x centred, y 0..h, back z=0, front z=thick+0.035.
    Front face carries the full plaster texture (rain streaks from the top, moss at the base)."""
    mb = MB(name)
    # slab body
    add_box_local(mb, None, -w / 2, w / 2, 0.0, h, 0.0, thick, "M_Plaster", uvscale=0.55)
    # raised moulded border (reads as a distinct reusable panel, gives shadow lines between panels)
    zb = thick
    bh = border
    add_box_local(mb, None, -w / 2, w / 2, h - bh, h, zb, zb + 0.032, "M_Plaster", uvscale=0.55)
    add_box_local(mb, None, -w / 2, w / 2, 0.0, bh, zb, zb + 0.032, "M_Plaster", uvscale=0.55)
    add_box_local(mb, None, -w / 2, -w / 2 + bh, bh, h - bh, zb, zb + 0.032, "M_Plaster", uvscale=0.55)
    add_box_local(mb, None, w / 2 - bh, w / 2, bh, h - bh, zb, zb + 0.032, "M_Plaster", uvscale=0.55)
    # textured front face (inset inside the border)
    wall_face(mb, -w / 2 + bh, w / 2 - bh, bh, h - bh, zb + 0.035, "front", "M_Plaster", uv=(uv[0], uv[1], uv[2], uv[3]), flip_u=(variant % 2 == 1))
    # back face (for freestanding kit display)
    wall_face(mb, -w / 2 + bh, w / 2 - bh, bh, h - bh, 0.0, "back", "M_Plaster", uv=(uv[0], uv[1], uv[2], uv[3]))
    return mb


def wall_dado_mb(name="ARCH_Wall_Dado_Wood", w=2.8, h=1.10, thick=0.075):
    """Wainscot / 木护板: dark planked lower wall with stiles, rails and three raised panels."""
    mb = MB(name)
    add_box_local(mb, None, -w / 2, w / 2, 0.0, h, 0.0, thick - 0.02, "M_Plank", uvscale=None)
    # front plank sheet with texture (6 boards across, grain vertical)
    wall_face(mb, -w / 2 + 0.07, w / 2 - 0.07, 0.10, h - 0.10, thick - 0.018, "front", "M_Plank")
    zf = thick
    # bottom plinth rail, top cap rail, end stiles, intermediate stiles
    for (x0, x1) in ((-w / 2, w / 2),):
        add_box_local(mb, None, x0, x1, 0.0, 0.11, thick - 0.04, zf + 0.03, "M_Wood", uvscale=None)
        add_box_local(mb, None, x0, x1, h - 0.10, h, thick - 0.04, zf + 0.045, "M_Wood", uvscale=None)
    add_box_local(mb, None, -w / 2, -w / 2 + 0.085, 0.11, h - 0.10, thick - 0.02, zf + 0.025, "M_Wood", None)
    add_box_local(mb, None, w / 2 - 0.085, w / 2, 0.11, h - 0.10, thick - 0.02, zf + 0.025, "M_Wood", None)
    for xc in (-w / 6 + 0.0, w / 6 + 0.0):
        add_box_local(mb, None, xc - 0.045, xc + 0.045, 0.11, h - 0.10, thick - 0.02, zf + 0.022, "M_Wood", None)
    # raised panel frames (thin bead) inside the 3 bays
    bay = (w - 0.17 - 0.09) / 3.0
    for i in range(3):
        cx = -w / 2 + 0.085 + bay * (i + 0.5) + 0.02
        hw = bay * 0.5 - 0.055
        for (a0, a1, b0, b1) in ((cx - hw, cx + hw, 0.185, 0.225), (cx - hw, cx + hw, h - 0.215, h - 0.175),
                                  (cx - hw, cx - hw + 0.038, 0.185, h - 0.175), (cx + hw - 0.038, cx + hw, 0.185, h - 0.175)):
            add_box_local(mb, None, a0, a1, b0, b1, thick - 0.025, thick + 0.005, "M_WoodFlat", None)
        add_ellipsoid(mb, (cx, h * 0.53, thick + 0.012), (0.045, 0.045, 0.02), "M_Brass", seg=10, rings=4)
    return mb


def matou_wall_mb(name="ARCH_MaTouQiang", width=3.2, thick=0.30, steps=None, wall_top=None, cap=True, uv_seed=0, lite=False):
    """Stepped 马头墙 (horse-head gable wall).  Local: x from -width/2..+width/2; height increases towards +X.
    Pivot: bottom centre, thickness centred on z=0.  steps = [(x0, x1, top_y), ...] in local x."""
    if steps is None:
        steps = [(-1.6, -0.95, 3.46), (-0.95, 0.05, 3.98), (0.05, 1.6, 4.50)]
    mb = MB(name)
    for si, (x0, x1, ty) in enumerate(steps):
        # wall slab
        add_box_local(mb, None, x0, x1, 0.0, ty, -thick / 2, thick / 2, "M_Plaster", uvscale=0.55)
        # full-face plaster texture (not tiled): scale x range to a 0..1 slice of the 1.8m-wide source
        wall_face(mb, x0 + 0.015, x1 - 0.015, 0.02, ty - 0.10, thick / 2 + 0.004, "front", "M_Plaster",
                  uv=(clamp((x0 + width / 2) / width) * 0.9, clamp((x1 + width / 2) / width) * 0.9 + 0.1, 0.0, 1.0))
        wall_face(mb, x0 + 0.015, x1 - 0.015, 0.02, ty - 0.10, -thick / 2 - 0.004, "back", "M_Plaster",
                  uv=(clamp((x0 + width / 2) / width) * 0.9, clamp((x1 + width / 2) / width) * 0.9 + 0.1, 0.0, 1.0))
        # small stepped bracket / corbel band under the coping
        add_box_local(mb, None, x0 - 0.015, x1 + 0.015, ty - 0.10, ty - 0.04, -thick / 2 - 0.035, thick / 2 + 0.035, "M_Stone", uvscale=1.2)
        if cap:
            _coping_roof(mb, x0 - 0.10, x1 + 0.10, ty, 0.0, thick / 2 + 0.17, tip_left=(si >= 0), tip_right=True, lite=lite)
    return mb


def _coping_roof(mb, x0, x1, y, zc, halfd, ridge_h=0.13, tip_left=True, tip_right=True, tiles=True, mat_ridge="M_RoofDark", lite=False):
    """Little two-slope tiled cap on top of a step (used by 马头墙).  Runs along X, pivot at ridge line."""
    w = x1 - x0
    cx = (x0 + x1) / 2
    slope_len = math.hypot(halfd, ridge_h)
    ang = math.degrees(math.atan2(ridge_h, halfd))
    for sgn in (-1, 1):
        M = T(cx, y + ridge_h / 2, zc + sgn * halfd / 2) @ RX(sgn * ang)
        add_box_local(mb, M, -w / 2, w / 2, -0.035, 0.035, -slope_len / 2, slope_len / 2, "M_RoofTile", uvscale=0.9)
    # ridge roll
    add_cylinder(mb, (x0 + 0.02, y + ridge_h + 0.015, zc), (x1 - 0.02, y + ridge_h + 0.015, zc), 0.070, 0.070, mat_ridge, seg=(7 if lite else 9),
                 cap0=not lite, cap1=True, smooth=True)
    if tiles:
        nr = max(3, int(round(w / (0.32 if lite else 0.19))))
        for i in range(nr):
            xi = x0 + 0.12 + (w - 0.24) * i / max(1, nr - 1)
            for sgn in (-1, 1):
                a = (xi, y + ridge_h - 0.005, zc + sgn * 0.03)
                b = (xi, y + 0.030, zc + sgn * (halfd - 0.015))
                add_cylinder(mb, a, b, 0.045, 0.040, "M_RoofTile", seg=(5 if lite else 6), cap0=False, cap1=True, smooth=True,
                             u0=0.0, u1=0.2, v0=0.0, v1=0.7)
                if not lite:
                    # tiny eave disc
                    add_ellipsoid(mb, (xi, y + 0.022, zc + sgn * (halfd + 0.010)), (0.043, 0.043, 0.018), "M_TileEnd", seg=8, rings=4)
    # upturned "horse-head" tips at both ends
    for (xe, dirn, tip) in ((x0, -1, tip_left), (x1, 1, tip_right)):
        if not tip:
            continue
        pts = [(xe + dirn * 0.00, y + ridge_h * 0.85, zc),
               (xe + dirn * 0.12, y + ridge_h + 0.045, zc),
               (xe + dirn * 0.25, y + ridge_h + 0.12, zc),
               (xe + dirn * 0.36, y + ridge_h + 0.235, zc)]
        sweep_path(mb, pts, 0.085, 0.062, "M_RoofDark", up_hint=(0, 1, 0), n=(5 if lite else 7), smooth=True,
                   hw_end=0.022, hh_end=0.018, power=1.1)
        add_ellipsoid(mb, (xe + dirn * 0.39, y + ridge_h + 0.265, zc), (0.042, 0.048, 0.042), "M_Brass", seg=(8 if lite else 8), rings=(4 if lite else 5))


def plinth_mb(name="ARCH_Plinth_Stone", w=3.0, h=0.72, d=0.56):
    """Stone plinth segment 石基座: ashlar body + projecting weathered cap + chamfered foot, with a carved
    money / cloud boss in the middle.  Pivot bottom centre, front +Z, thickness centred on z=0."""
    mb = MB(name)
    add_box_local(mb, None, -w / 2, w / 2, 0.0, h - 0.10, -d / 2 + 0.04, d / 2 - 0.04, "M_Stone", uvscale=0.72)
    add_box_local(mb, None, -w / 2 - 0.015, w / 2 + 0.015, 0.0, 0.10, -d / 2 + 0.07, d / 2 - 0.07, "M_StoneWet", uvscale=0.72)
    add_box_local(mb, None, -w / 2 - 0.05, w / 2 + 0.05, h - 0.10, h, -d / 2, d / 2, "M_Stone", uvscale=0.72)
    # incised panel recess + brass-less carved boss on both long faces
    for sgn in (-1, 1):
        zf = sgn * (d / 2 - 0.04)
        for i in range(3):
            cx = -w / 2 + w * (i + 0.5) / 3.0
            add_box_local(mb, None, cx - 0.40, cx + 0.40, 0.20, h - 0.20, zf - 0.012, zf + 0.016 * sgn, "M_Stone", uvscale=0.72)
    return mb


def quay_wall_mb(name="ARCH_QuayWall", w=4.0, h=2.30, d=0.70):
    """石驳岸段: mossy ashlar bank wall, darker waterline course and big coping slabs.  Front (+Z) = water side."""
    mb = MB(name)
    add_box_local(mb, None, -w / 2, w / 2, 0.0, h - 0.18, -d / 2, d / 2 - 0.05, "M_Stone", uvscale=0.65)
    add_box_local(mb, None, -w / 2, w / 2, 0.0, 0.55, -d / 2, d / 2 + 0.005, "M_StoneWet", uvscale=0.65)
    # waterline stain band
    add_box_local(mb, None, -w / 2 + 0.02, w / 2 - 0.02, 0.50, 0.66, -d / 2, d / 2 + 0.018, "M_StoneWet", uvscale=0.65)
    # top coping slabs (5 per 4 m)
    n = 5
    for i in range(n):
        x0 = -w / 2 + i * w / n + 0.012
        x1 = -w / 2 + (i + 1) * w / n - 0.012
        add_box_local(mb, None, x0, x1, h - 0.18, h, -d / 2 - 0.06, d / 2 + 0.07, "M_Stone", uvscale=0.9)
    # mooring ring on the water face
    add_torus(mb, (0.7, 1.22, d / 2 + 0.045), 0.085, 0.018, "M_Iron", axis="z", seg=14, sides=6)
    add_box_local(mb, None, 0.62, 0.78, 1.28, 1.42, d / 2, d / 2 + 0.075, "M_Stone", uvscale=1.0)
    # subtle buttress blocks every 2m
    for xc in (-1.0, 1.0):
        add_box_local(mb, None, xc - 0.12, xc + 0.12, 0.0, h - 0.18, d / 2 - 0.06, d / 2 + 0.065, "M_StoneWet", uvscale=0.65)
    return mb


# =============================================================================
#  TIMBER STRUCTURE
# =============================================================================
def column_round_mb(name="ARCH_Column_Round", h=3.0, r_bot=0.175, r_top=0.125):
    """Round timber column with gentle 收分 (taper) + entasis, 14 segments.  Pivot bottom centre."""
    mb = MB(name)
    prof = []
    for i in range(9):
        t = i / 8.0
        y = t * h
        r = lerp(r_bot, r_top, t) + 0.010 * math.sin(PI * t ** 0.8) - 0.010 * t
        prof.append((r, y))
    add_lathe(mb, prof, 0.0, 0.0, "M_Wood", seg=14, smooth=True, close_bottom=True, close_top=True)
    # carved collar band near the top (深栗色 wood, slightly proud)
    add_lathe(mb, [(r_top * 1.02, h - 0.16), (r_top * 1.14, h - 0.145), (r_top * 1.14, h - 0.10), (r_top * 1.02, h - 0.085)],
              0.0, 0.0, "M_WoodFlat", seg=14, smooth=True, close_bottom=False, close_top=False)
    return mb


def column_base_mb(name="ARCH_Column_Base"):
    """Carved stone column base 柱础: square plinth + drum + lotus collar.  Pivot bottom centre, y 0..0.26."""
    mb = MB(name)
    add_box_local(mb, None, -0.23, 0.23, 0.0, 0.075, -0.23, 0.23, "M_Stone", uvscale=1.6)
    add_lathe(mb, [(0.20, 0.075), (0.215, 0.10), (0.225, 0.145), (0.205, 0.19), (0.18, 0.215), (0.185, 0.24), (0.175, 0.255)],
              0.0, 0.0, "M_Stone", seg=18, smooth=True, close_bottom=False, close_top=True)
    # petal bosses around the drum
    for k in range(8):
        a = TAU * k / 8
        add_ellipsoid(mb, (0.222 * math.cos(a), 0.145, 0.222 * math.sin(a)), (0.042, 0.055, 0.042), "M_Stone", seg=8, rings=5)
    return mb


def beam_main_mb(name="ARCH_Beam_Main", L=3.0, w=0.24, h=0.34):
    """主梁: walnut beam with chamfered edges, a raised centre cartouche and brass end studs.  Length along X, pivot bottom centre."""
    mb = MB(name)
    add_beam(mb, (-L / 2, h / 2, 0), (L / 2, h / 2, 0), w, h, "M_Wood", up_hint=(0, 1, 0), chamfer=0.028)
    # centre raised cartouche (a carved rectangular boss on both faces)
    for sgn in (-1, 1):
        zf = sgn * (w / 2)
        add_box_local(mb, None, -0.42, 0.42, h * 0.34, h * 0.78, zf - 0.012, zf + 0.022 * sgn, "M_WoodFlat", None)
        add_box_local(mb, None, -0.36, 0.36, h * 0.40, h * 0.72, zf + 0.022 * sgn - 0.006, zf + 0.032 * sgn, "M_Brass", None)
    for xc in (-L / 2 + 0.10, L / 2 - 0.10):
        for sgn in (-1, 1):
            add_ellipsoid(mb, (xc, h * 0.5, sgn * (w / 2 + 0.004)), (0.036, 0.036, 0.018), "M_Brass", seg=8, rings=4)
    return mb


def fang_lintel_mb(name="ARCH_Fang_Lintel", L=2.4, w=0.15, h=0.20):
    """额枋 / 穿枋: slim tie beam with carved cloud-scroll ends (applied bosses).  Along X, pivot bottom centre."""
    mb = MB(name)
    add_beam(mb, (-L / 2, h / 2, 0), (L / 2, h / 2, 0), w, h, "M_Wood", up_hint=(0, 1, 0), chamfer=0.02)
    for sgn in (-1, 1):
        zf = sgn * (w / 2)
        for xc in (-L / 2 + 0.22, L / 2 - 0.22):
            add_ellipsoid(mb, (xc, h * 0.5, zf + 0.006 * sgn), (0.085, 0.062, 0.018), "M_WoodFlat", seg=10, rings=4)
            add_ellipsoid(mb, (xc, h * 0.5, zf + 0.024 * sgn), (0.026, 0.026, 0.014), "M_Brass", seg=8, rings=4)
        add_box_local(mb, None, -0.24, 0.24, h * 0.3, h * 0.7, zf - 0.006, zf + 0.014 * sgn, "M_WoodFlat", None)
    return mb


def purlin_mb(name="ARCH_Purlin", L=3.0, r=0.095):
    """檩条: round purlin log, slightly waisted, with brass end-band pegs.  Along X, pivot at bottom centre (y=0)."""
    mb = MB(name)
    add_cylinder(mb, (-L / 2, r, 0), (L / 2, r, 0), r, r * 0.95, "M_Wood", seg=12, cap0=True, cap1=True, smooth=True, v0=0.0, v1=1.0)
    for sgn in (-1, 1):
        add_cylinder(mb, (sgn * (L / 2 - 0.06), r, 0), (sgn * (L / 2 - 0.03), r, 0), r * 1.09, r * 1.09, "M_Brass", seg=12, cap0=True, cap1=True, smooth=True)
    return mb


def rafter_mb(name="ARCH_Rafter", L=1.5, w=0.075, h=0.09):
    """椽条: tapered square rafter; pivot at the thick (upper) end, extends +Z (down-slope)."""
    mb = MB(name)
    add_beam(mb, (0, 0, 0), (0, 0, L), w, h, "M_Wood", up_hint=(0, 1, 0), chamfer=0.014, taper=0.68)
    return mb


def eave_rafter_set_mb(name="ARCH_Eave_Rafter_Set", w=1.84):
    """檐下椽木段: 6 rafter tails + eave fascia + tiny warm brass rafter-end caps.
    Local origin at the centre of the eave line on the tile bed (y=0); timber hangs below (y<0), extends +Z upslope."""
    mb = MB(name)
    n = 6
    for j in range(n):
        xc = -w / 2 + 0.10 + (w - 0.20) * j / (n - 1)
        add_beam(mb, (xc, -0.155, 0.66), (xc, -0.145, -0.19), 0.072, 0.085, "M_Wood", up_hint=(0, 1, 0), chamfer=0.012)
        add_cylinder(mb, (xc, -0.145, -0.19), (xc, -0.142, -0.225), 0.036, 0.036, "M_Brass", seg=8, cap0=False, cap1=True, smooth=True)
    add_beam(mb, (-w / 2, -0.115, -0.075), (w / 2, -0.115, -0.075), 0.06, 0.15, "M_Wood", up_hint=(0, 1, 0), chamfer=0.01)
    # a slim carved drip strip
    add_beam(mb, (-w / 2, -0.215, -0.075), (w / 2, -0.215, -0.075), 0.035, 0.045, "M_WoodFlat", up_hint=(0, 1, 0), chamfer=0.008)
    return mb


def floor_plank_mb(name="ARCH_FloorPlank", L=2.4, w=0.18, h=0.05):
    """木板条: single deck board, chamfered.  Along X, pivot bottom centre (y=0)."""
    mb = MB(name)
    add_beam(mb, (-L / 2, h / 2, 0), (L / 2, h / 2, 0), w, h, "M_Wood", up_hint=(0, 1, 0), chamfer=0.012)
    for sgn in (-1, 1):
        add_ellipsoid(mb, (sgn * (L / 2 - 0.09), h + 0.002, 0), (0.022, 0.006, 0.022), "M_Iron", seg=8, rings=3)
    return mb


def stair_wood_mb(name="ARCH_Stair_Wood", w=1.2, n=4, rise=0.205, run=0.28):
    """Wooden stair (楼梯): 4 open treads on twin sloped stringers.  Pivot ground centre; lowest tread at +Z, ascends -Z."""
    mb = MB(name)
    total_run = n * run
    for i in range(n):
        y = (i + 1) * rise
        zc = total_run / 2 - (i + 0.5) * run
        add_box_local(mb, None, -(w / 2 - 0.055), (w / 2 - 0.055), y - 0.05, y, zc - run / 2, zc + run / 2, "M_Plank", uvscale=0.9)
        add_box_local(mb, None, -(w / 2 - 0.055), (w / 2 - 0.055), y - 0.085, y - 0.05, zc - 0.02, zc + 0.02, "M_WoodFlat", None)
    for sgn in (-1, 1):
        x = sgn * (w / 2 - 0.03)
        add_beam(mb, (x, 0.04, total_run / 2 + 0.06), (x, n * rise + 0.14, -total_run / 2 - 0.05), 0.055, 0.26, "M_Wood", up_hint=(0, 1, 0), chamfer=0.014)
        add_beam(mb, (x, 0.14, total_run / 2 + 0.03), (x, 0.14 + n * rise * 0.45, total_run / 2 - total_run * 0.45), 0.07, 0.07, "M_Wood", up_hint=(0, 1, 0))
    return mb


def steps_stone_mb(name="ARCH_Steps_Stone", w=3.0, n=5, rise=0.19, run=0.30):
    """石台阶: 5 solid ashlar steps with projecting nosing slabs + sloped cheek stones.  Pivot ground centre; front at +Z."""
    mb = MB(name)
    for i in range(n):
        y = (i + 1) * rise
        z1 = n * run / 2
        z0 = z1 - (i + 1) * run
        add_box_local(mb, None, -w / 2, w / 2, 0.0, y - 0.035, z0, z1, "M_Stone", uvscale=0.8)
        add_box_local(mb, None, -w / 2 - 0.02, w / 2 + 0.02, y - 0.04, y, z0 - 0.0, z1 + 0.035, "M_Stone", uvscale=0.85)
    # cheek stones
    for sgn in (-1, 1):
        xc = sgn * (w / 2 + 0.07)
        add_beam(mb, (xc, 0.06, n * run / 2 + 0.06), (xc, n * rise + 0.06, -n * run / 2 - 0.04), 0.16, 0.30, "M_Stone", up_hint=(0, 1, 0), chamfer=0.025, uvmode="unit")
    return mb


def railing_wood_mb(name="ARCH_Railing_Wood", L=2.4, h=0.98):
    """Wooden balustrade: 3 capped posts, handrail, mid + foot rails, closely spaced balusters.  Along X, pivot ground centre."""
    mb = MB(name)
    posts = [-L / 2 + 0.045, 0.0, L / 2 - 0.045]
    for xc in posts:
        add_box_local(mb, None, xc - 0.05, xc + 0.05, 0.0, h - 0.10, -0.05, 0.05, "M_Wood", uvscale=None)
        add_box_local(mb, None, xc - 0.065, xc + 0.065, h - 0.11, h - 0.075, -0.065, 0.065, "M_WoodFlat", None)
        add_ellipsoid(mb, (xc, h - 0.045, 0.0), (0.05, 0.062, 0.05), "M_WoodFlat", seg=10, rings=5)
    add_beam(mb, (-L / 2, h - 0.055, 0), (L / 2, h - 0.055, 0), 0.085, 0.075, "M_Wood", up_hint=(0, 1, 0), chamfer=0.022)
    add_beam(mb, (-L / 2 + 0.08, 0.62, 0), (L / 2 - 0.08, 0.62, 0), 0.055, 0.06, "M_Wood", up_hint=(0, 1, 0), chamfer=0.012)
    add_beam(mb, (-L / 2 + 0.08, 0.16, 0), (L / 2 - 0.08, 0.16, 0), 0.06, 0.07, "M_Wood", up_hint=(0, 1, 0), chamfer=0.012)
    for i in range(19):
        xc = -L / 2 + 0.14 + (L - 0.28) * i / 18
        add_box_local(mb, None, xc - 0.017, xc + 0.017, 0.19, h - 0.105, -0.018, 0.018, "M_WoodFlat", None)
    # 回纹-ish corner brackets under the handrail at posts
    for xc in posts[1:2]:
        for sgn in (-1, 1):
            add_box_local(mb, None, xc + sgn * 0.05, xc + sgn * 0.20, h - 0.17, h - 0.10, -0.028, 0.028, "M_Wood", None)
            add_box_local(mb, None, xc + sgn * 0.17, xc + sgn * 0.20, h - 0.26, h - 0.10, -0.028, 0.028, "M_Wood", None)
    return mb


def railing_meirenkao_mb(name="ARCH_Railing_Meirenkao", L=2.2):
    """美人靠 / 鹅颈椅: bench with outward-sweeping curved backrest (the iconic canal-balcony silhouette).
    Pivot ground centre; backrest is at +Z (water side), seat extends towards -Z."""
    mb = MB(name)
    # seat (three boards look) — top UV so the planks run across
    add_box_local(mb, None, -L / 2 + 0.04, L / 2 - 0.04, 0.43, 0.49, -0.30, 0.17, "M_Plank", uvscale=0.7)
    add_beam(mb, (-L / 2 + 0.05, 0.395, -0.275), (L / 2 - 0.05, 0.395, -0.275), 0.075, 0.10, "M_Wood", up_hint=(0, 1, 0), chamfer=0.018)
    add_beam(mb, (-L / 2 + 0.05, 0.395, 0.135), (L / 2 - 0.05, 0.395, 0.135), 0.075, 0.10, "M_Wood", up_hint=(0, 1, 0), chamfer=0.018)
    # legs & arm supports
    for sgn in (-1, 1):
        x = sgn * (L / 2 - 0.10)
        for z in (-0.24, 0.09, 0.28):
            add_beambox = add_box_local(mb, None, x - 0.042, x + 0.042, 0.0, 0.43, z - 0.042, z + 0.042, "M_Wood", None)
        # arm rest (curved-ish, two segments) and its front post
        add_box_local(mb, None, x - 0.038, x + 0.038, 0.43, 0.96, -0.30, -0.24, "M_Wood", None)
        sweep_path(mb, [(x, 0.955, -0.31), (x, 0.99, -0.14), (x, 1.005, 0.05), (x, 0.99, 0.22), (x, 0.955, 0.35)],
                   0.040, 0.048, "M_Wood", up_hint=(0, 1, 0), n=8, smooth=True, hw_end=0.040, hh_end=0.036, power=1.0)
        add_ellipsoid(mb, (x, 0.93, -0.33), (0.058, 0.062, 0.058), "M_WoodFlat", seg=10, rings=5)
        # curved backrest side arm (swan-neck) — wide flat stile
        pts = [(x, 0.44, 0.125), (x, 0.60, 0.195), (x, 0.78, 0.265), (x, 0.95, 0.325), (x, 1.065, 0.375), (x, 1.09, 0.43)]
        sweep_path(mb, pts, 0.052, 0.045, "M_Wood", up_hint=(1, 0, 0), n=8, smooth=True, hw_end=0.042, hh_end=0.040)
    # curved slats — 11 slender vertical ribs following the swan-neck
    n = 11
    for i in range(n):
        x = -L / 2 + 0.24 + (L - 0.48) * i / (n - 1)
        pts = [(x, 0.505, 0.135), (x, 0.63, 0.196), (x, 0.79, 0.257), (x, 0.945, 0.309), (x, 1.045, 0.348), (x, 1.075, 0.385)]
        sweep_path(mb, pts, 0.031, 0.016, "M_WoodFlat", up_hint=(0, 1, 0), n=6, smooth=True, hw_end=0.024, hh_end=0.014)
    # top rail following the crest
    sweep_path(mb, [(-L / 2 + 0.03, 1.085, 0.40), (-L / 2 + 0.4, 1.105, 0.405), (0, 1.11, 0.41), (L / 2 - 0.4, 1.105, 0.405), (L / 2 - 0.03, 1.085, 0.40)],
               0.048, 0.045, "M_Wood", up_hint=(0, 1, 0), n=8, smooth=True, hw_end=0.048, hh_end=0.045)
    # centre brass roundel on the backrest crest
    add_ellipsoid(mb, (0, 1.10, 0.455), (0.06, 0.06, 0.022), "M_Brass", seg=12, rings=5)
    return mb


def dougong_mb(name="ARCH_Bracket_Dougong"):
    """斗拱 bracket set (simplified 3-tier): block, cross arms, small bearing blocks.  Pivot bottom centre."""
    mb = MB(name)
    add_box_local(mb, None, -0.16, 0.16, 0.0, 0.15, -0.16, 0.16, "M_WoodFlat", None)
    add_box_local(mb, None, -0.20, 0.20, 0.0, 0.045, -0.20, 0.20, "M_Stone", uvscale=2.0)
    add_beam(mb, (-0.34, 0.20, 0), (0.34, 0.20, 0), 0.10, 0.11, "M_Wood", up_hint=(0, 1, 0), chamfer=0.018)
    add_beam(mb, (0, 0.20, -0.34), (0, 0.20, 0.34), 0.10, 0.11, "M_Wood", up_hint=(0, 1, 0), chamfer=0.018)
    for xc in (-0.30, 0.30):
        add_box_local(mb, None, xc - 0.065, xc + 0.065, 0.255, 0.335, -0.065, 0.065, "M_WoodFlat", None)
    for zc in (-0.30, 0.30):
        add_box_local(mb, None, -0.065, 0.065, 0.255, 0.335, zc - 0.065, zc + 0.065, "M_WoodFlat", None)
    add_beam(mb, (-0.46, 0.385, 0), (0.46, 0.385, 0), 0.11, 0.10, "M_Wood", up_hint=(0, 1, 0), chamfer=0.018)
    add_beam(mb, (0, 0.385, -0.46), (0, 0.385, 0.46), 0.11, 0.10, "M_Wood", up_hint=(0, 1, 0), chamfer=0.018)
    for xc in (-0.42, 0.0, 0.42):
        add_box_local(mb, None, xc - 0.07, xc + 0.07, 0.435, 0.50, -0.07, 0.07, "M_WoodFlat", None)
    add_box_local(mb, None, -0.12, 0.12, 0.50, 0.56, -0.12, 0.12, "M_Wood", None)
    return mb


# =============================================================================
#  DOORS & WINDOWS
# =============================================================================
def door_frame_mb(name="ARCH_Door_Frame"):
    """门框: heavy timber jambs, carved lintel, projecting hood + stone threshold.  Opening 1.46w x 2.26h.
    Pivot bottom centre at the wall plane; +Z out."""
    mb = MB(name)
    for sgn in (-1, 1):
        add_box_local(mb, None, sgn * 0.795 - 0.065, sgn * 0.795 + 0.065, 0.0, 2.60, -0.10, 0.09, "M_Wood", None)
        add_box_local(mb, None, sgn * 0.795 - 0.085, sgn * 0.795 + 0.085, 2.60, 2.72, -0.12, 0.14, "M_WoodFlat", None)
        # little carved corbel brackets at the top inside corners
        add_box_local(mb, None, sgn * 0.73 - 0.075, sgn * 0.73 + 0.075, 2.28, 2.34, 0.0, 0.12, "M_WoodFlat", None)
        add_ellipsoid(mb, (sgn * 0.795, 1.32, 0.095), (0.042, 0.15, 0.016), "M_Brass", seg=8, rings=4)
    add_box_local(mb, None, -0.86, 0.86, 2.34, 2.60, -0.11, 0.12, "M_Wood", None)
    add_box_local(mb, None, -0.92, 0.92, 2.60, 2.74, -0.14, 0.17, "M_WoodFlat", None)
    # carved centre cartouche on the lintel
    add_box_local(mb, None, -0.32, 0.32, 2.42, 2.55, 0.115, 0.155, "M_WoodFlat", None)
    add_box_local(mb, None, -0.26, 0.26, 2.455, 2.52, 0.15, 0.17, "M_Brass", None)
    # threshold stone
    add_box_local(mb, None, -0.80, 0.80, 0.0, 0.12, -0.12, 0.20, "M_Stone", uvscale=1.6)
    return mb


def door_board_mb(name="ARCH_Door_Board", glow=False):
    """板门: two heavy plank leaves with rails, iron studs and brass ring pulls (铜环). 1.46w x 2.26h.
    Pivot bottom centre at the leaf plane; +Z front."""
    mb = MB(name)
    for leaf in (-1, 1):
        x0 = -0.73 if leaf < 0 else 0.018
        x1 = -0.018 if leaf < 0 else 0.73
        # back board + textured front
        add_box_local(mb, None, x0 + 0.01, x1 - 0.01, 0.02, 2.25, -0.035, 0.02, "M_Plank", None)
        # stiles / rails on the front
        for (a0, a1) in ((x0 + 0.01, x0 + 0.09), (x1 - 0.09, x1 - 0.01)):
            add_box_local(mb, None, a0, a1, 0.0, 2.26, 0.015, 0.062, "M_Wood", None)
        for (b0, b1) in ((0.0, 0.12), (1.00, 1.11), (2.15, 2.26)):
            add_box_local(mb, None, x0 + 0.01, x1 - 0.01, b0, b1, 0.015, 0.062, "M_Wood", None)
        # plank boards (texture, one full u span per leaf)
        u0 = 0.0 if leaf < 0 else 0.5
        u1 = 0.5 if leaf < 0 else 1.0
        wall_face(mb, x0 + 0.105, x1 - 0.105, 0.13, 1.0, 0.020, "front", "M_Plank", uv=(u0, u1, 0.15, 0.55))
        wall_face(mb, x0 + 0.105, x1 - 0.105, 1.12, 2.14, 0.020, "front", "M_Plank", uv=(u0, u1, 0.55, 0.98))
        # iron studs
        for si in range(3):
            for sj in range(4):
                sx = x0 + 0.16 + si * 0.17 + (0.0 if leaf < 0 else 0.0)
                sy = 0.30 + sj * 0.52
                if 0.98 < sy < 1.16:
                    continue
                add_ellipsoid(mb, (sx, sy, 0.071), (0.024, 0.024, 0.014), "M_Iron", seg=8, rings=4)
        # brass ring pull + boss (铜环)
        rx = leaf * -0.135
        ry = 1.22
        add_ellipsoid(mb, (rx, ry + 0.07, 0.075), (0.060, 0.060, 0.026), "M_Brass", seg=12, rings=5)
        add_torus(mb, (rx, ry - 0.015, 0.087), 0.085, 0.014, "M_Brass", axis="z", seg=16, sides=6)
        add_ellipsoid(mb, (rx, ry + 0.07, 0.094), (0.022, 0.022, 0.020), "M_Iron", seg=8, rings=4)
    # centre seam shadow strip
    add_box_local(mb, None, -0.012, 0.012, 0.02, 2.25, -0.03, 0.015, "M_WoodFlat", None)
    return mb


def door_lattice_mb(name="ARCH_Door_Lattice", glow=False):
    """格子门: pair of shop lattice doors — carved waist panel, fine grid lattice with paper, brass ring pulls.
    1.46w x 2.26h; local bottom centre, +Z front; paper uses M_WindowPaper unless glow=True (then M_WindowGlow)."""
    mb = MB(name)
    paper_mat = "M_WindowGlow" if glow else "M_WindowPaper"
    for leaf in (-1, 1):
        xa = -0.73 if leaf < 0 else 0.02
        xb = -0.02 if leaf < 0 else 0.73
        cx = (xa + xb) / 2
        # full leaf slab as dark backing (thin)
        add_box_local(mb, None, xa + 0.015, xb - 0.015, 0.0, 2.26, -0.025, 0.018, "M_WoodFlat", None)
        # stiles
        for (a0, a1) in ((xa, xa + 0.075), (xb - 0.075, xb)):
            add_box_local(mb, None, a0, a1, 0.0, 2.26, -0.045, 0.075, "M_Wood", None)
        # rails
        for (b0, b1) in ((0.0, 0.11), (0.80, 0.89), (0.99, 1.07), (2.185, 2.26)):
            add_box_local(mb, None, xa + 0.02, xb - 0.02, b0, b1, -0.04, 0.068, "M_Wood", None)
        # waist panel (y 0.11..0.80): raised plank panel with a carved diamond boss
        add_box_local(mb, None, xa + 0.085, xb - 0.085, 0.14, 0.78, 0.0, 0.040, "M_Plank", None)
        for (a0, a1, b0, b1) in ((xa + 0.10, xb - 0.10, 0.155, 0.19), (xa + 0.10, xb - 0.10, 0.73, 0.765),
                                  (xa + 0.10, xa + 0.135, 0.155, 0.765), (xb - 0.135, xb - 0.10, 0.155, 0.765)):
            add_box_local(mb, None, a0, a1, b0, b1, 0.035, 0.060, "M_WoodFlat", None)
        add_ellipsoid(mb, (cx, 0.46, 0.066), (0.075, 0.075, 0.022), "M_Brass", seg=10, rings=4)
        # lattice field: x inset 0.10, y 1.10..2.16
        lx0, lx1 = xa + 0.10, xb - 0.10
        ly0, ly1 = 1.105, 2.16
        wall_face(mb, lx0, lx1, ly0, ly1, 0.020, "front", paper_mat, uv=(0.0, 1.0, 0.0, 1.0))
        ncol, nrow = 4, 6
        for c in range(ncol + 1):
            xx = lx0 + (lx1 - lx0) * c / ncol
            bar2d(mb, xx, ly0, xx, ly1, 0.027, 0.038, 0.072, "M_WoodFlat")
        for r in range(nrow + 1):
            yy = ly0 + (ly1 - ly0) * r / nrow
            bar2d(mb, lx0, yy, lx1, yy, 0.027, 0.038, 0.072, "M_WoodFlat")
        # small inner square accents in the 4 centre cells
        for c in (1, 2):
            for r in (2, 3):
                mx = lx0 + (c + 0.5) * (lx1 - lx0) / ncol
                my = ly0 + (r + 0.5) * (ly1 - ly0) / nrow
                hw, hh = 0.050, 0.060
                for (a0, a1, b0, b1) in ((mx - hw, mx + hw, my - hh, my - hh + 0.022), (mx - hw, mx + hw, my + hh - 0.022, my + hh),
                                          (mx - hw, mx - hw + 0.022, my - hh, my + hh), (mx + hw - 0.022, mx + hw, my - hh, my + hh)):
                    add_box_local(mb, None, a0, a1, b0, b1, 0.036, 0.064, "M_WoodFlat", None)
        # brass ring pull at the seam, on the waist panel top rail area
        rx = leaf * -0.13
        ry = 0.94
        add_ellipsoid(mb, (rx, ry + 0.06, 0.085), (0.048, 0.048, 0.022), "M_Brass", seg=10, rings=5)
        add_torus(mb, (rx, ry - 0.01, 0.095), 0.070, 0.012, "M_Brass", axis="z", seg=14, sides=6)
    return mb


def window_frame_mb(name="ARCH_Window_Frame"):
    """窗框: timber window casing with sill, hood strip and a carved apron; opening 1.30w x 1.26h.
    Pivot bottom centre at the wall plane; +Z out.  Total 1.58w x 1.62h."""
    mb = MB(name)
    for sgn in (-1, 1):
        add_box_local(mb, None, sgn * 0.72 - 0.065, sgn * 0.72 + 0.065, 0.14, 1.44, -0.085, 0.095, "M_Wood", None)
    add_box_local(mb, None, -0.785, 0.785, 1.44, 1.56, -0.09, 0.10, "M_Wood", None)
    add_box_local(mb, None, -0.83, 0.83, 1.56, 1.64, -0.12, 0.16, "M_WoodFlat", None)
    add_box_local(mb, None, -0.84, 0.84, 0.0, 0.145, -0.10, 0.22, "M_Wood", None)   # sill
    add_box_local(mb, None, -0.82, 0.82, 0.145, 0.185, 0.02, 0.235, "M_WoodFlat", None)
    # carved apron under the sill
    add_box_local(mb, None, -0.56, 0.56, 0.07, 0.135, 0.20, 0.235, "M_WoodFlat", None)
    add_ellipsoid(mb, (0, 0.10, 0.24), (0.11, 0.038, 0.016), "M_Brass", seg=10, rings=4)
    # small corner bosses
    for sgn in (-1, 1):
        add_ellipsoid(mb, (sgn * 0.72, 1.50, 0.115), (0.032, 0.032, 0.016), "M_Brass", seg=8, rings=4)
    return mb


# ---- window lattice pattern generators (all in opening coords [0,W] x [0,H]) ----
def _seg(x0, y0, x1, y1):
    return (x0, y0, x1, y1)


def pattern_ice(W=1.2, H=1.08, n=11, seed=5):
    """冰裂纹: Voronoi-cell edges of jittered sites clipped to the window rectangle."""
    rng = random.Random(seed)
    pts = [(rng.uniform(0.10, 0.90) * W, rng.uniform(0.10, 0.90) * H) for _ in range(n)]
    # add some edge sites so cells also meet the border irregularly
    for _ in range(5):
        side = rng.randrange(4)
        if side == 0: pts.append((rng.uniform(0.06, 0.94) * W, 0.02))
        elif side == 1: pts.append((rng.uniform(0.06, 0.94) * W, H - 0.02))
        elif side == 2: pts.append((0.02, rng.uniform(0.06, 0.94) * H))
        else: pts.append((W - 0.02, rng.uniform(0.06, 0.94) * H))

    def clip(poly, ax, ay, bx, by):
        # keep the side closer to (ax,ay) than (bx,by): (p-a)^2 <= (p-b)^2  ->  2(b-a).p <= b^2-a^2
        nx, ny = bx - ax, by - ay
        c = (bx * bx + by * by - ax * ax - ay * ay) / 2.0
        out = []
        for i in range(len(poly)):
            p = poly[i]; q = poly[(i + 1) % len(poly)]
            dp = nx * p[0] + ny * p[1] - c
            dq = nx * q[0] + ny * q[1] - c
            if dp <= 1e-9:
                out.append(p)
            if (dp < -1e-9 and dq > 1e-9) or (dp > 1e-9 and dq < -1e-9):
                t = dp / (dp - dq)
                out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
        return out

    edges = set()
    for i, (ax, ay) in enumerate(pts):
        poly = [(0.0, 0.0), (W, 0.0), (W, H), (0.0, H)]
        for j, (bx, by) in enumerate(pts):
            if i == j:
                continue
            poly = clip(poly, ax, ay, bx, by)
            if len(poly) < 3:
                break
        if len(poly) < 3:
            continue
        for k in range(len(poly)):
            p = poly[k]; q = poly[(k + 1) % len(poly)]
            if math.hypot(q[0] - p[0], q[1] - p[1]) < 0.075:
                continue
            key = tuple(sorted([(round(p[0], 2), round(p[1], 2)), (round(q[0], 2), round(q[1], 2))]))
            edges.add(key)
    return [(a[0], a[1], b[0], b[1]) for (a, b) in sorted(edges)]


def pattern_hui(W=1.2, H=1.08, nx=3, ny=3):
    """回纹: nested square key-fret in a 3x3 grid, with cusped connectors."""
    segs = []
    cw, ch = W / nx, H / ny
    for i in range(nx + 1):
        segs.append(_seg(i * cw, 0, i * cw, H))
    for j in range(ny + 1):
        segs.append(_seg(0, j * ch, W, j * ch))
    for i in range(nx):
        for j in range(ny):
            cx, cy = (i + 0.5) * cw, (j + 0.5) * ch
            m = 0.045
            # outer square, inner key square, and a little central post connecting to the mid of the outer square
            hw, hh = cw / 2 - m, ch / 2 - m
            segs += [_seg(cx - hw, cy - hh, cx + hw, cy - hh), _seg(cx + hw, cy - hh, cx + hw, cy + hh),
                     _seg(cx + hw, cy + hh, cx - hw, cy + hh), _seg(cx - hw, cy + hh, cx - hw, cy - hh)]
            hw2, hh2 = hw * 0.52, hh * 0.52
            segs += [_seg(cx - hw2, cy - hh2, cx + hw2, cy - hh2), _seg(cx + hw2, cy - hh2, cx + hw2, cy + hh2),
                     _seg(cx + hw2, cy + hh2, cx - hw2, cy + hh2), _seg(cx - hw2, cy + hh2, cx - hw2, cy - hh2)]
            # central "回" core
            segs += [_seg(cx - 0.04, cy - 0.04, cx + 0.04, cy - 0.04), _seg(cx + 0.04, cy - 0.04, cx + 0.04, cy + 0.04),
                     _seg(cx + 0.04, cy + 0.04, cx - 0.04, cy + 0.04), _seg(cx - 0.04, cy + 0.04, cx - 0.04, cy - 0.04)]
    return segs


def pattern_wan(W=1.2, H=1.08, nx=3, ny=3):
    """万字纹: 3x3 grid of 卍 (wan) glyphs with a framing grid and corner connectors."""
    segs = []
    cw, ch = W / nx, H / ny
    for i in range(nx + 1):
        segs.append(_seg(i * cw, 0, i * cw, H))
    for j in range(ny + 1):
        segs.append(_seg(0, j * ch, W, j * ch))
    for i in range(nx):
        for j in range(ny):
            cx, cy = (i + 0.5) * cw, (j + 0.5) * ch
            a = min(cw, ch) * 0.285
            segs += [_seg(cx, cy - a, cx, cy + a), _seg(cx - a, cy, cx + a, cy),
                     _seg(cx, cy + a, cx + a, cy + a), _seg(cx + a, cy + a, cx + a, cy),
                     _seg(cx + a, cy, cx + a, cy - a), _seg(cx + a, cy - a, cx, cy - a),
                     _seg(cx, cy - a, cx - a, cy - a), _seg(cx - a, cy - a, cx - a, cy),
                     _seg(cx - a, cy, cx - a, cy + a), _seg(cx - a, cy + a, cx, cy + a)]
    return segs


def pattern_haitang(W=1.2, H=1.08, nx=3, ny=3):
    """海棠纹: 3x3 overlapping begonia ring lattice (quatrefoil petals) with diamond joints and a grid."""
    segs = []
    cw, ch = W / nx, H / ny
    r = min(cw, ch) * 0.38
    nseg = 8
    for i in range(nx):
        for j in range(ny):
            cx, cy = (i + 0.5) * cw, (j + 0.5) * ch
            for k in range(nseg):
                a0 = TAU * k / nseg
                a1 = TAU * (k + 1) / nseg
                segs.append(_seg(cx + r * math.cos(a0), cy + r * math.sin(a0), cx + r * math.cos(a1), cy + r * math.sin(a1)))
            # a small diamond in the centre of each blossom
            d = r * 0.24
            for k in range(4):
                a0 = TAU * (k + 0.5) / 4
                a1 = TAU * (k + 1.5) / 4
                segs.append(_seg(cx + d * math.cos(a0), cy + d * math.sin(a0), cx + d * math.cos(a1), cy + d * math.sin(a1)))
    # grid lines + little diamond at each grid intersection
    for i in range(nx + 1):
        segs.append(_seg(i * cw, 0, i * cw, H))
    for j in range(ny + 1):
        segs.append(_seg(0, j * ch, W, j * ch))
    return segs


LATTICE_PATTERNS = {"Ice": pattern_ice, "Hui": pattern_hui, "Haitang": pattern_haitang, "Wan": pattern_wan}


def window_lattice_mb(pattern="Ice", name=None, W=1.30, H=1.26, glow=False, bar_mat="M_WoodFlat"):
    """花格窗棂 panel: slim timber border + geometric fretwork bars over paper backing.
    Pivot bottom centre; +Z front; paper at z=0, bars z=0.014..0.052."""
    if name is None:
        name = "ARCH_Window_Lattice_" + pattern
    mb = MB(name)
    paper_mat = "M_WindowGlow" if glow else "M_WindowPaper"
    # paper backing
    wall_face(mb, -W / 2 + 0.035, W / 2 - 0.035, 0.035, H - 0.035, 0.004, "front", paper_mat)
    # slim outer frame
    b = 0.052
    add_box_local(mb, None, -W / 2, W / 2, H - b, H, -0.012, 0.072, "M_Wood", None)
    add_box_local(mb, None, -W / 2, W / 2, 0.0, b, -0.012, 0.072, "M_Wood", None)
    add_box_local(mb, None, -W / 2, -W / 2 + b, b, H - b, -0.012, 0.072, "M_Wood", None)
    add_box_local(mb, None, W / 2 - b, W / 2, b, H - b, -0.012, 0.072, "M_Wood", None)
    # inner bead
    for (a0, a1, b0, b1) in ((-W / 2 + b, W / 2 - b, H - b - 0.012, H - b), (-W / 2 + b, W / 2 - b, b, b + 0.012),
                              (-W / 2 + b, -W / 2 + b + 0.012, b, H - b), (W / 2 - b - 0.012, W / 2 - b, b, H - b)):
        add_box_local(mb, None, a0, a1, b0, b1, 0.070, 0.086, "M_WoodFlat", None)
    # fretwork field
    fw = W - 2 * b - 0.06
    fh = H - 2 * b - 0.06
    segs = LATTICE_PATTERNS[pattern](fw, fh)
    ox = -fw / 2
    oy = b + 0.03
    thick = 0.026 if pattern != "Ice" else 0.030
    for (x0, y0, x1, y1) in segs:
        bar2d(mb, ox + x0, oy + y0, ox + x1, oy + y1, thick, 0.016, 0.058, bar_mat)
    # corner brass pins
    for sx in (-1, 1):
        for sy in (0.0, 1.0):
            add_ellipsoid(mb, (sx * (W / 2 - b * 0.5), sy * (H - b) + b * 0.5, 0.074), (0.014, 0.014, 0.010), "M_Brass", seg=6, rings=3)
    return mb


def window_shutter_mb(name="ARCH_Window_Shutter", W=1.30, H=1.26):
    """窗板 / 百叶: pair of louvered timber shutters, pivoted like closed casements.  Pivot bottom centre; +Z front."""
    mb = MB(name)
    for leaf in (-1, 1):
        xa = -W / 2 + 0.015 if leaf < 0 else 0.012
        xb = -0.012 if leaf < 0 else W / 2 - 0.015
        cx = (xa + xb) / 2
        lw = xb - xa
        add_box_local(mb, None, xa + 0.03, xb - 0.03, 0.06, H - 0.06, -0.012, 0.012, "M_WoodFlat", None)
        # frame stiles + rails
        for (a0, a1) in ((xa, xa + 0.065), (xb - 0.065, xb)):
            add_box_local(mb, None, a0, a1, 0.0, H, -0.03, 0.055, "M_Wood", None)
        for (b0, b1) in ((0.0, 0.085), (H - 0.085, H), (H * 0.5 - 0.035, H * 0.5 + 0.035)):
            add_box_local(mb, None, xa + 0.03, xb - 0.03, b0, b1, -0.025, 0.05, "M_Wood", None)
        # louver slats (tilted 38 deg)
        ns = 8
        for i in range(ns):
            cy = 0.15 + (H - 0.30) * i / (ns - 1)
            if abs(cy - H * 0.5) < 0.07:
                continue
            M = T(cx, cy, 0.035) @ RX(-38)
            add_box_local(mb, M, -(lw / 2 - 0.075), lw / 2 - 0.075, -0.009, 0.009, -0.052, 0.052, "M_Plank", uvscale=0.9)
        # hinges (brass)
        for hy in (0.24, H - 0.24):
            add_box_local(mb, None, (xa - 0.02) if leaf < 0 else (xb - 0.01), (xa + 0.03) if leaf < 0 else (xb + 0.02), hy - 0.055, hy + 0.055, 0.03, 0.075, "M_Brass", None)
        # ring pull
        add_torus(mb, (cx + leaf * -0.19, H * 0.5, 0.072), 0.050, 0.010, "M_Brass", axis="z", seg=12, sides=6)
    return mb


def window_glow_mb(name="ARCH_Window_Glow", W=1.30, H=1.26):
    """Lit paper window insert (emissive warm rice paper) with a slim timber rim; overlays the dim paper of a
    lattice window from inside (place 8 mm in front of its paper).  Pivot bottom centre; +Z front."""
    mb = MB(name)
    wall_face(mb, -W / 2 + 0.02, W / 2 - 0.02, 0.02, H - 0.02, 0.0, "front", "M_WindowGlow")
    b = 0.034
    add_box_local(mb, None, -W / 2, W / 2, H - b, H, -0.010, 0.018, "M_WoodFlat", None)
    add_box_local(mb, None, -W / 2, W / 2, 0.0, b, -0.010, 0.018, "M_WoodFlat", None)
    add_box_local(mb, None, -W / 2, -W / 2 + b, b, H - b, -0.010, 0.018, "M_WoodFlat", None)
    add_box_local(mb, None, W / 2 - b, W / 2, b, H - b, -0.010, 0.018, "M_WoodFlat", None)
    return mb


def gualuo_mb(name="ARCH_Gualuo", W=2.4, H=0.54):
    """挂落: openwork fretwork valance hung below an eave beam.  Pivot top centre (y=0); hangs down (y<0)."""
    mb = MB(name)
    x0, x1 = -W / 2, W / 2
    # top rail (attaches under beam) and bottom scalloped rail
    add_beam(mb, (x0, -0.045, 0), (x1, -0.045, 0), 0.075, 0.085, "M_Wood", up_hint=(0, 1, 0), chamfer=0.016)
    add_beam(mb, (x0 + 0.04, -H + 0.045, 0), (x1 - 0.04, -H + 0.045, 0), 0.055, 0.065, "M_Wood", up_hint=(0, 1, 0), chamfer=0.012)
    # end posts
    for xe in (x0 + 0.035, x1 - 0.035):
        add_box_local(mb, None, xe - 0.035, xe + 0.035, -H, -0.055, -0.035, 0.035, "M_Wood", None)
    # field
    fx0, fx1 = x0 + 0.085, x1 - 0.085
    fy0, fy1 = -H + 0.085, -0.085
    fw = fx1 - fx0
    # grid of 3 big bays x 2 rows
    nx, ny = 6, 2
    for i in range(1, nx):
        xx = fx0 + fw * i / nx
        add_box_local(mb, None, xx - 0.022, xx + 0.022, fy0, fy1, -0.022, 0.022, "M_WoodFlat", None)
    add_box_local(mb, None, fx0, fx1, (fy0 + fy1) / 2 - 0.020, (fy0 + fy1) / 2 + 0.020, -0.022, 0.022, "M_WoodFlat", None)
    # nested 回 squares in each of the 12 cells
    cw = fw / nx; ch = (fy1 - fy0) / ny
    for i in range(nx):
        for j in range(ny):
            cx = fx0 + (i + 0.5) * cw
            cy = fy0 + (j + 0.5) * ch
            hw, hh = cw * 0.34, ch * 0.30
            for (a0, a1, b0, b1) in ((cx - hw, cx + hw, cy - hh, cy - hh + 0.022), (cx + hw - 0.022, cx + hw, cy - hh, cy + hh),
                                      (cx - hw, cx + hw, cy + hh - 0.022, cy + hh), (cx - hw, cx - hw + 0.022, cy - hh, cy + hh)):
                add_box_local(mb, None, a0, a1, b0, b1, -0.018, 0.018, "M_WoodFlat", None)
    # little carved drops at bay divisions + centre medallion
    for i in range(1, nx, 2):
        xx = fx0 + fw * i / nx
        sweep_path(mb, [(xx, -H + 0.05, 0.0), (xx, -H - 0.04, 0.0), (xx, -H - 0.11, 0.0), (xx, -H - 0.15, 0.0)],
                   0.045, 0.030, "M_Wood", up_hint=(0, 1, 0), n=6, smooth=True, hw_end=0.012, hh_end=0.012)
    add_ellipsoid(mb, (0, -H - 0.02, 0.02), (0.075, 0.085, 0.025), "M_Brass", seg=10, rings=5)
    return mb


def rainboard_mb(name="ARCH_RainBoard", W=1.8, D=0.66):
    """挡雨板 / 雨搭: small shingled timber rain awning for doors & windows.  Pivot at the wall-top centre (y=0);
    plate slopes down & out (+Z) to y=-0.24."""
    mb = MB(name)
    ang = math.degrees(math.atan2(0.24, D))
    M = T(0, -0.12, D / 2) @ RX(ang)
    add_box_local(mb, M, -W / 2, W / 2, -0.024, 0.024, -D * 0.52, D * 0.52, "M_Plank", uvscale=None)
    # timber battens running down the slope
    for xb in (-W / 2 + 0.14, -W / 2 + 0.62, 0.0, W / 2 - 0.62, W / 2 - 0.14):
        add_beam(mb, (xb, 0.030, 0.0 + 0.01), (xb, 0.030 - 0.24, D - 0.02), 0.055, 0.050, "M_Wood", up_hint=(0, 1, 0), chamfer=0.01)
    # eave edge board
    add_beam(mb, (-W / 2 - 0.02, -0.255, D + 0.018), (W / 2 + 0.02, -0.255, D + 0.018), 0.06, 0.09, "M_Wood", up_hint=(0, 1, 0), chamfer=0.012)
    # two carved scroll brackets under the plate
    for xb in (-W / 2 + 0.28, W / 2 - 0.28):
        pts = [(xb, -0.24, 0.10), (xb, -0.22, 0.32), (xb, -0.16, 0.50), (xb, -0.105, 0.62)]
        sweep_path(mb, pts, 0.045, 0.05, "M_Wood", up_hint=(0, 1, 0), n=8, smooth=True, hw_end=0.028, hh_end=0.035)
    return mb


# =============================================================================
#  ROOF KIT MODULES
# =============================================================================
def roof_walung_mb(name="ARCH_Roof_Walung", width=0.92, slope=1.2):
    """瓦垄单元: two 板瓦 pans + three 筒瓦 tube rows + eave 瓦当/滴水, ready to tile at 0.92 m pitch.
    Local: x across, z upslope from the eave (z=0 at the eave), y up; pivot = eave centre on the tile bed."""
    mb = MB(name)
    roof_patch(mb, None, width=width, slope_len=slope, pitch_deg=0.0, module=0.46, detail=1, eave_detail=True, rafters=False)
    return mb


def roof_tilebed_mb(name="ARCH_Roof_TileBed", width=1.84, slope=1.2):
    """板瓦瓦面段: 4 pan-tile channels (1.84 m wide x 1.2 m slope) with overlap lips + hanging 滴水 at the eave."""
    mb = MB(name)
    roof_patch(mb, None, width=width, slope_len=slope, pitch_deg=0.0, module=0.46, detail=1, eave_detail=True, rafters=False, tubes=False)
    return mb


def roof_eaveend_mb(name="ARCH_Roof_EaveEnd", width=0.92, depth=0.24):
    """檐口瓦当/滴水段: 2 pans + 3 筒瓦 ends with embossed 瓦当 discs and pendant 滴水 leaves, 0.92 m wide.
    Local: x across, z upslope from eave, y up; pivot at eave centre on the tile bed."""
    mb = MB(name)
    roof_patch(mb, None, width=width, slope_len=depth, pitch_deg=0.0, module=0.46, detail=1, eave_detail=True, rafters=False)
    return mb


def eave_corner_up_mb(name="ARCH_Eave_Corner_Up", scale=1.0, detail=1):
    """翘角 / 飞檐角: 5 curling tile feather ribbons + swept swan-neck ridge horn + brass bud + collar boss.
    Pivot: roof eave corner on the tile bed; piece fans outward into +X/+Z; mirror X / Z for the 4 corners."""
    mb = MB(name)
    eave_corner_up(mb, None, scale=scale, detail=detail)
    return mb


def ridge_main_mb(name="ARCH_Ridge_Main", L=2.4):
    """正脊段: layered base, corbelled middle course with studs, overlapping half-round ridge tiles, 2.4 m tileable.
    Pivot: bottom centre at y=0, length along X."""
    mb = MB(name)
    roof_ridge_line(mb, (-L / 2, 0, 0), (L / 2, 0, 0), width=0.26, height=0.24, top_tube=0.085, seg_len=0.40, cap="none")
    # end returns (small dark blocks) so the segment tiles read as joined courses
    for sgn in (-1, 1):
        add_box_local(mb, None, sgn * L / 2 - 0.02, sgn * L / 2 + 0.02, 0.0, 0.19, -0.14, 0.14, "M_RoofDark", None)
    return mb


def ridge_hip_mb(name="ARCH_Ridge_Hip", L=1.6):
    """垂脊段: stacked hip ridge 1.6 m long.  Pivot at the start (upper) end bottom centre; extends +Z (down-slope)."""
    mb = MB(name)
    roof_ridge_line(mb, (0, 0, 0), (0, 0, L), width=0.21, height=0.20, top_tube=0.065, seg_len=0.40, cap="both")
    return mb


def ridge_end_mb(name="ARCH_Ridge_End"):
    """脊端起翘: curled ridge-tail finial (0.95 m long, 1.4 m tall) with fan feathers + brass bead.
    Pivot at the inner base; local +X = outward (mirror for the other end)."""
    mb = MB(name)
    ridge_end_tail(mb, (0, 0, 0), direction=1.0, scale=1.0)
    return mb
