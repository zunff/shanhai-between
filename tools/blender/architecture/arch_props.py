# -*- coding: utf-8 -*-
"""
arch_props.py - PART 2 of the Jiangnan architecture kit: signage / lanterns / flags, awning frame,
pagoda finial, ridge beast, stone lion & drum, dock props, water vat, bamboo tray, laundry rack, wupeng boat.
"""
import math

from mathutils import Vector, Matrix

from arch_core import (MB, V, T, RX, RY, RZ, S, basis, clamp, lerp, smoothstep, _n,
                       add_quad, add_box, add_box_local, add_beam, add_cylinder, add_lathe, add_ellipsoid,
                       add_torus, add_disc, add_swept, sweep_path, roof_patch, roof_ridge_line, ridge_end_tail)
from arch_parts import wall_face, bar2d, _coping_roof, column_round_mb, column_base_mb

TAU = math.tau
PI = math.pi


# =============================================================================
#  awning frame (廊棚架) — 3 m bay, lean-to; the builder also exposes the roof numbers to the assembler
# =============================================================================
AWNING = dict(width=3.0, depth=2.2, eave_z=2.15, eave_y=2.52, pitch=12.8, slope=2.20,
              post_x=1.36, post_z=1.80)


def awning_frame_mb(name="ARCH_Awning_Frame"):
    """廊棚架: one 3.0 m lean-to bay — 2 round posts on stone bases, beam, purlin, braces, 8 rafters,
    bracket blocks and an eave fascia.  Pivot bottom centre at the wall line (z=0); outer edge at +Z 2.15.
    Add the tile slope with roof_patch: eave at (0, 2.52, 2.15), upslope = -Z, slope 2.20, pitch 12.8."""
    A = AWNING
    w, d, ez, ey, pz, px = A["width"], A["depth"], A["eave_z"], A["eave_y"], A["post_z"], A["post_x"]
    mb = MB(name)
    # posts on stone bases
    for sgn in (-1, 1):
        add_box_local(mb, None, sgn * px - 0.19, sgn * px + 0.19, 0.0, 0.16, pz - 0.19, pz + 0.19, "M_Stone", uvscale=1.6)
        add_lathe(mb, [(0.15, 0.16), (0.165, 0.20), (0.15, 0.25)], sgn * px, pz, "M_Stone", seg=12, smooth=True, close_bottom=False, close_top=False)
        add_cylinder(mb, (sgn * px, 0.24, pz), (sgn * px, 2.42, pz), 0.092, 0.076, "M_Wood", seg=12, cap0=False, cap1=True, smooth=True)
        # little stone drum collar at 0.9m
        add_lathe(mb, [(0.085, 0.94), (0.115, 0.98), (0.115, 1.03), (0.085, 1.07)], sgn * px, pz, "M_WoodFlat", seg=12, smooth=True, close_bottom=False, close_top=False)
        # curved brace from post up to beam
        sweep_path(mb, [(sgn * px, 1.92, pz + 0.03), (sgn * px, 2.10, pz + 0.17), (sgn * px, 2.26, pz + 0.36), (sgn * px, 2.36, pz + 0.52)],
                   0.045, 0.055, "M_Wood", up_hint=(0, 1, 0), n=8, smooth=True, hw_end=0.04, hh_end=0.05)
        # carved bracket block (雀替) under the beam
        add_box_local(mb, None, sgn * px - 0.085, sgn * px + 0.085, 2.16, 2.35, pz - 0.06, pz + 0.24, "M_WoodFlat", None)
        add_ellipsoid(mb, (sgn * px, 2.20, pz + 0.27), (0.05, 0.065, 0.045), "M_Brass", seg=8, rings=4)
    # main beam + tie beam at the posts
    add_beam(mb, (-w / 2 - 0.05, 2.42, pz), (w / 2 + 0.05, 2.42, pz), 0.16, 0.21, "M_Wood", up_hint=(0, 1, 0), chamfer=0.024)
    add_beam(mb, (-w / 2, 2.345, pz), (w / 2, 2.345, pz), 0.11, 0.12, "M_Wood", up_hint=(0, 1, 0), chamfer=0.018)
    # back wall plate
    add_beam(mb, (-w / 2, 2.99, 0.04), (w / 2, 2.99, 0.04), 0.14, 0.16, "M_Wood", up_hint=(0, 1, 0), chamfer=0.018)
    # purlin under the rafters at the post line
    add_cylinder(mb, (-w / 2, 2.585, pz), (w / 2, 2.585, pz), 0.068, 0.068, "M_Wood", seg=10, cap0=True, cap1=True, smooth=True)
    # rafters following the 12.8 deg slope: from eave (z=2.15, y=2.52-0.1) to wall (z=-0.02, y=3.02-0.1)
    nr = 8
    slope_ang = math.radians(A["pitch"])
    for j in range(nr):
        x = -w / 2 + 0.14 + (w - 0.28) * j / (nr - 1)
        z0, z1 = ez - 0.02, 0.0
        y0 = ey - 0.105 - 0.0
        y1 = ey - 0.105 + math.tan(slope_ang) * (ez - 0.0)
        add_beam(mb, (x, y0, z0), (x, y1, z1), 0.068, 0.082, "M_Wood", up_hint=(0, 1, 0), chamfer=0.012)
        add_cylinder(mb, (x, y0 - 0.005, z0), (x, y0 - 0.008, z0 - 0.035), 0.034, 0.034, "M_Brass", seg=8, cap0=False, cap1=True, smooth=True)
    # eave fascia board
    add_beam(mb, (-w / 2, ey - 0.14, ez - 0.03), (w / 2, ey - 0.14, ez - 0.03), 0.06, 0.15, "M_Wood", up_hint=(0, 1, 0), chamfer=0.012)
    return mb


def awning_roof(mb, M, detail=2, corner_scale=0.72):
    """Add the tiled lean-to slope matching AWNING, in the local frame of the awning (M translates/rotates it).
    Returns nothing.  Uses roof_patch + 4 small upturned corners (front) only when detail == 1."""
    A = AWNING
    w = A["width"]
    base = M @ basis((0, A["eave_y"], A["eave_z"]), (1, 0, 0), (0, 1, 0), (0, 0, -1))
    roof_patch(mb, base, width=w, slope_len=A["slope"], pitch_deg=A["pitch"], module=0.46, detail=detail,
               eave_detail=True, rafters=False, tube_edges=True)


# =============================================================================
#  ridge beast / pagoda finial
# =============================================================================
def wenshou_mb(name="ARCH_Ridge_Wenshou"):
    """屋脊吻兽 / 鸱吻: stylised fish-dragon ridge beast with curled tail, fins, horns, brass eyes.
    Pivot bottom centre; local +X = outward (points away from the ridge centre); faces -X toward the ridge."""
    mb = MB(name)
    S_ = 1.0
    # base block
    add_box_local(mb, None, -0.26, 0.26, 0.0, 0.15, -0.15, 0.15, "M_RoofDark", None)
    for sgn in (-1, 1):
        add_ellipsoid(mb, (0.0, 0.09, sgn * 0.155), (0.055, 0.055, 0.02), "M_TileEnd", seg=10, rings=4)
    # S-curved fish-dragon body rising and curling outwards
    body = [(-0.20, 0.20, 0), (-0.08, 0.36, 0), (0.03, 0.54, 0), (0.14, 0.70, 0), (0.25, 0.84, 0), (0.36, 0.93, 0), (0.42, 1.02, 0), (0.36, 1.09, 0)]
    sweep_path(mb, body, 0.145, 0.155, "M_RoofDark", up_hint=(0, 0, 1), n=10, smooth=True,
               hw_end=0.022, hh_end=0.026, power=1.1)
    # belly scale ribs (3 lighter arcs across the body)
    for i, (c, w) in enumerate(((0.0, 0.12), (0.14, 0.11), (0.29, 0.09))):
        add_ellipsoid(mb, (c, 0.55 + i * 0.13, 0.02), (w * 0.55, 0.05, 0.135 - i * 0.015), "M_RoofTile", seg=10, rings=4)
    # dragon head at the ridge-side end (faces -X)
    add_ellipsoid(mb, (-0.125, 0.45, 0.0), (0.175, 0.155, 0.15), "M_RoofDark", seg=12, rings=7)
    sweep_path(mb, [(-0.22, 0.47, 0), (-0.37, 0.44, 0), (-0.50, 0.49, 0), (-0.58, 0.56, 0)], 0.105, 0.085,
               "M_RoofDark", up_hint=(0, 0, 1), n=10, smooth=True, hw_end=0.045, hh_end=0.035)
    sweep_path(mb, [(-0.25, 0.375, 0), (-0.40, 0.335, 0), (-0.52, 0.36, 0), (-0.57, 0.43, 0)], 0.075, 0.045,
               "M_RoofDark", up_hint=(0, 0, 1), n=8, smooth=True, hw_end=0.028, hh_end=0.022)
    for sgn in (-1, 1):
        add_ellipsoid(mb, (-0.34, 0.565, sgn * 0.10), (0.055, 0.045, 0.045), "M_RoofDark", seg=8, rings=5)  # brow bumps
        add_ellipsoid(mb, (-0.36, 0.535, sgn * 0.115), (0.036, 0.036, 0.034), "M_Brass", seg=10, rings=5)       # eyes
        add_ellipsoid(mb, (-0.36, 0.535, sgn * 0.135), (0.016, 0.016, 0.014), "M_Iron", seg=8, rings=4)
        # horns sweeping back/up
        sweep_path(mb, [(-0.16, 0.58, sgn * 0.085), (-0.07, 0.70, sgn * 0.12), (0.02, 0.80, sgn * 0.13), (0.12, 0.86, sgn * 0.14)],
                   0.038, 0.042, "M_Brass", up_hint=(0, 0, 1), n=7, smooth=True, hw_end=0.010, hh_end=0.012)
        # whiskers
        sweep_path(mb, [(-0.50, 0.50, sgn * 0.05), (-0.60, 0.46, sgn * 0.14), (-0.66, 0.54, sgn * 0.20), (-0.64, 0.62, sgn * 0.22)],
                   0.022, 0.018, "M_Brass", up_hint=(0, 0, 1), n=6, smooth=True, hw_end=0.006, hh_end=0.006)
        # teeth
        for k in range(2):
            add_ellipsoid(mb, (-0.52 - k * 0.035, 0.40 - k * 0.01, sgn * 0.045), (0.024, 0.034, 0.024), "M_Brass", seg=7, rings=4)
    # dorsal fins (3 flame feathers off the back of the body)
    for i, (bx, by, ang, ll) in enumerate(((0.08, 0.62, 22, 0.34), (0.18, 0.76, 8, 0.38), (0.27, 0.88, -8, 0.30))):
        a = math.radians(ang)
        pts = [(bx, by, 0), (bx + math.cos(a) * ll * 0.45, by + math.sin(a) * ll * 0.5, 0),
               (bx + math.cos(a) * ll * 0.85, by + math.sin(a) * ll * 0.92, 0),
               (bx + math.cos(a) * ll * 1.12, by + math.sin(a) * ll * 1.22, 0)]
        sweep_path(mb, pts, 0.075, 0.03, "M_RoofTile", up_hint=(0, 0, 1), n=6, smooth=True, hw_end=0.015, hh_end=0.012)
    # tail tip curl + brass pearl
    add_ellipsoid(mb, (0.35, 1.12, 0), (0.075, 0.06, 0.07), "M_Brass", seg=10, rings=5)
    sweep_path(mb, [(0.38, 1.10, 0), (0.47, 1.15, 0), (0.53, 1.24, 0), (0.49, 1.32, 0)],
               0.045, 0.038, "M_RoofDark", up_hint=(0, 0, 1), n=7, smooth=True, hw_end=0.012, hh_end=0.012)
    return mb


def pagoda_finial_mb(name="ARCH_Pagoda_Finial"):
    """塔刹 / 宝顶: dark lotus base, brass mast with 6 diminishing canopy rings, jewel orb and spire.  H ~ 2.5 m.
    Pivot bottom centre."""
    mb = MB(name)
    # lotus base drum
    add_lathe(mb, [(0.34, 0.0), (0.40, 0.06), (0.39, 0.15), (0.30, 0.24), (0.22, 0.28), (0.15, 0.30)], 0, 0, "M_RoofDark", seg=16, smooth=True, close_bottom=False, close_top=False)
    for k in range(12):
        a = TAU * k / 12
        add_ellipsoid(mb, (0.355 * math.cos(a), 0.15, 0.355 * math.sin(a)), (0.085, 0.155, 0.055), "M_RoofTile", seg=8, rings=5)
    add_lathe(mb, [(0.17, 0.29), (0.15, 0.36), (0.11, 0.42), (0.06, 0.46)], 0, 0, "M_Brass", seg=14, smooth=True, close_bottom=False, close_top=False)
    # mast
    add_cylinder(mb, (0, 0.40, 0), (0, 2.32, 0), 0.055, 0.022, "M_Brass", seg=10, cap0=False, cap1=True, smooth=True)
    # 6 canopy rings (轮相) — saucer-shaped lathes with upturned edge
    for i, (y, rr) in enumerate(((0.60, 0.29), (0.83, 0.26), (1.05, 0.225), (1.25, 0.19), (1.43, 0.155), (1.59, 0.12))):
        add_lathe(mb, [(rr * 0.55, y - 0.035), (rr * 0.86, y - 0.015), (rr, y + 0.025), (rr * 0.93, y + 0.055), (rr * 0.58, y + 0.045), (0.04, y + 0.05)],
                  0, 0, "M_Brass", seg=16, smooth=True, close_bottom=False, close_top=False)
    # jewel orb with lotus collar + flame-like spire
    add_torus(mb, (0, 1.79, 0), 0.115, 0.045, "M_Brass", axis="y", seg=16, sides=7)
    add_ellipsoid(mb, (0, 1.93, 0), (0.145, 0.155, 0.145), "M_Brass", seg=16, rings=10)
    add_lathe(mb, [(0.09, 2.07), (0.075, 2.14), (0.045, 2.22), (0.025, 2.34), (0.004, 2.52)], 0, 0, "M_Brass", seg=10, smooth=True, close_bottom=False, close_top=False)
    add_ellipsoid(mb, (0, 2.24, 0), (0.045, 0.045, 0.045), "M_Brass", seg=10, rings=5)
    return mb


# =============================================================================
#  lanterns
# =============================================================================
def lantern_red_mb(name="ARCH_Lantern_Red", lite=False):
    """红灯笼: oval silk lantern with woven fabric texture + emission, 8 brass ribs, gold caps, tassel.
    Pivot at the TOP hanging hook (y=0); hangs down to y≈-1.18; max radius 0.235 m.
    lite=True builds a reduced-detail copy for instancing in assembled examples."""
    mb = MB(name)
    SL = 12 if lite else 24
    SC = 12 if lite else 18
    NR = 6 if lite else 8
    NT = 5 if lite else 7
    ES = 8 if lite else 12
    ER = 4 if lite else 6
    # hanging hook + chain
    add_torus(mb, (0, -0.028, 0), 0.034, 0.010, "M_Brass", axis="z", seg=10 if lite else 12, sides=5 if lite else 6)
    add_cylinder(mb, (0, -0.055, 0), (0, -0.155, 0), 0.009, 0.009, "M_Brass", seg=6, cap0=False, cap1=False, smooth=True)
    # top cap (gold)
    add_lathe(mb, [(0.085, -0.245), (0.125, -0.225), (0.135, -0.195), (0.11, -0.165), (0.07, -0.15), (0.035, -0.135), (0.03, -0.12)],
              0, 0, "M_Brass", seg=SC, smooth=True, close_bottom=False, close_top=True)
    # silk body  (v runs bottom -> top: texture hot centre, gold bands near ends)
    prof = [(0.080, -0.80), (0.15, -0.785), (0.205, -0.70), (0.232, -0.60), (0.24, -0.52), (0.232, -0.44), (0.205, -0.34), (0.15, -0.255), (0.08, -0.24)]
    add_lathe(mb, prof, 0, 0, "M_Lantern", seg=SL, smooth=True, close_bottom=False, close_top=False)
    # slim brass ribs following the profile
    for k in range(NR):
        a = TAU * k / NR + PI / 8
        pts = [(0.086 * math.cos(a), -0.80, 0.086 * math.sin(a)), (0.208 * math.cos(a), -0.70, 0.208 * math.sin(a)),
               (0.243 * math.cos(a), -0.52, 0.243 * math.sin(a)), (0.208 * math.cos(a), -0.34, 0.208 * math.sin(a)),
               (0.09 * math.cos(a), -0.24, 0.09 * math.sin(a))]
        if lite:
            pts = [pts[0], pts[1], pts[2], pts[3], pts[4]]
        sweep_path(mb, pts, 0.008, 0.008, "M_Brass", up_hint=(0, 1, 0), n=4 if lite else 5, smooth=True)
    # bottom cap
    add_lathe(mb, [(0.04, -0.885), (0.10, -0.86), (0.135, -0.83), (0.125, -0.805), (0.085, -0.795)], 0, 0, "M_Brass", seg=SC, smooth=True, close_bottom=True, close_top=False)
    # tassel: brass bead + red cords flaring slightly
    add_ellipsoid(mb, (0, -0.915, 0), (0.052, 0.062, 0.052), "M_Brass", seg=ES, rings=ER)
    for k in range(NT):
        a = TAU * k / NT
        r0 = 0.028; r1 = 0.075
        pts = [(r0 * math.cos(a), -0.96, r0 * math.sin(a)), ((r0 + r1) * 0.5 * math.cos(a), -1.06, (r0 + r1) * 0.5 * math.sin(a)),
               (r1 * math.cos(a), -1.19, r1 * math.sin(a))]
        sweep_path(mb, pts, 0.020, 0.020, "M_FabricRed", up_hint=(0, 1, 0), n=4 if lite else 5, smooth=True, hw_end=0.028, hh_end=0.028)
    if not lite:
        add_torus(mb, (0, -0.985, 0), 0.045, 0.014, "M_Brass", axis="y", seg=12, sides=5)
    return mb


def lantern_post_mb(name="ARCH_LanternPost", lite=False):
    """灯笼柱: stone base + square timber post with small pyramidal cap + curved bracket arm + hanging red lantern.
    Pivot bottom centre; arm & lantern overhang +Z (toward the water); total height ≈ 3.15 m + lantern."""
    mb = MB(name)
    add_box_local(mb, None, -0.30, 0.30, 0.0, 0.20, -0.30, 0.30, "M_Stone", uvscale=1.4)
    add_box_local(mb, None, -0.24, 0.24, 0.20, 0.34, -0.24, 0.24, "M_Stone", uvscale=1.4)
    add_box_local(mb, None, -0.085, 0.085, 0.34, 2.86, -0.085, 0.085, "M_Wood", None)
    # carved bands
    for y in (0.62, 2.42):
        add_box_local(mb, None, -0.105, 0.105, y, y + 0.075, -0.105, 0.105, "M_WoodFlat", None)
    # curved bracket arm (sweeps from the post toward +Z)
    pts = [(0, 2.62, 0.06), (0, 2.72, 0.24), (0, 2.82, 0.42), (0, 2.86, 0.60), (0, 2.82, 0.72)]
    sweep_path(mb, pts, 0.046, 0.060, "M_Wood", up_hint=(0, 1, 0), n=8, smooth=True, hw_end=0.032, hh_end=0.036)
    # scroll brace under the arm
    sweep_path(mb, [(0, 2.42, 0.075), (0, 2.52, 0.20), (0, 2.66, 0.33), (0, 2.75, 0.43)], 0.035, 0.042, "M_WoodFlat",
               up_hint=(0, 1, 0), n=7, smooth=True, hw_end=0.022, hh_end=0.026)
    # small pyramid cap + brass bead
    cap = [(-0.19, 2.86, -0.19), (0.19, 2.86, -0.19), (0.19, 2.86, 0.19), (-0.19, 2.86, 0.19)]
    apex = (0, 3.12, 0)
    for i in range(4):
        p, q = cap[i], cap[(i + 1) % 4]
        mb.poly([p, q, apex], "M_RoofDark", [(0, 0), (1, 0), (0.5, 1)])
    add_box_local(mb, None, -0.22, 0.22, 2.82, 2.87, -0.22, 0.22, "M_RoofDark", None)
    add_ellipsoid(mb, (0, 3.16, 0), (0.055, 0.07, 0.055), "M_Brass", seg=10, rings=5)
    # lantern hung from the arm tip
    mb.add(lantern_red_mb("ARCH_Lantern_Red", lite=lite), T(0, 2.80, 0.70))
    return mb


# =============================================================================
#  plaques / signs / flags
# =============================================================================
def plaque_mb(tex_key, L=1.96, H=0.56, depth=0.085, name=None):
    """匾额 / 招牌: carved lacquer board with calligraphy (original KaiTi art), raised walnut frame, brass rosettes and
    hanging rings.  tex_key in {Tea, Wine, Zhenhe, Dock, Tongji}.  Pivot bottom centre at the back plane (z=0); +Z front."""
    mb = MB(name or ("ARCH_Plaque_" + tex_key))
    mat = "M_Plaque_" + tex_key
    # board body
    add_box_local(mb, None, -L / 2, L / 2, 0.0, H, 0.0, depth, "M_Wood", None)
    # calligraphy face
    wall_face(mb, -L / 2 + 0.004, L / 2 - 0.004, 0.004, H - 0.004, depth + 0.003, "front", mat)
    # raised frame
    fw = 0.065
    zf0, zf1 = -0.018, depth + 0.050
    add_box_local(mb, None, -L / 2 - fw, L / 2 + fw, H - 0.02, H + fw, zf0, zf1, "M_WoodFlat", None)
    add_box_local(mb, None, -L / 2 - fw, L / 2 + fw, -fw, 0.02, zf0, zf1, "M_WoodFlat", None)
    add_box_local(mb, None, -L / 2 - fw, -L / 2 + 0.02, 0.02, H - 0.02, zf0, zf1, "M_WoodFlat", None)
    add_box_local(mb, None, L / 2 - 0.02, L / 2 + fw, 0.02, H - 0.02, zf0, zf1, "M_WoodFlat", None)
    # thin brass fillet inside the frame
    for (x0, x1, y0, y1) in ((-L / 2 + 0.015, L / 2 - 0.015, H - 0.03, H - 0.014), (-L / 2 + 0.015, L / 2 - 0.015, 0.014, 0.03),
                              (-L / 2 + 0.014, -L / 2 + 0.03, 0.03, H - 0.03), (L / 2 - 0.03, L / 2 - 0.014, 0.03, H - 0.03)):
        add_box_local(mb, None, x0, x1, y0, y1, depth + 0.003, depth + 0.014, "M_Brass", None)
    # corner rosettes
    for sx in (-1, 1):
        for sy in (0.0, 1.0):
            add_ellipsoid(mb, (sx * (L / 2 + 0.028), (H + 0.012) * sy + (0.04 if sy == 0 else -0.04), depth + 0.055),
                          (0.045, 0.045, 0.024), "M_Brass", seg=10, rings=5)
    # hanging rings on top edge
    for sx in (-1, 1):
        add_torus(mb, (sx * L * 0.30, H + 0.095, depth * 0.5), 0.036, 0.010, "M_Brass", axis="z", seg=12, sides=6)
    return mb


def flag_mb(tex_key="Wine", name=None):
    """酒旗 / 布招: swallow-tail woven pennant with original calligraphy ('酒'/'茶'), hanging rod, brass finials,
    red tassels.  Pivot at the centre of the hanging rod (y=0); cloth hangs to y=-1.30; rod spans x ±0.42."""
    if name is None:
        name = "ARCH_Flag_" + tex_key
    mat = "M_Flag_" + tex_key
    mb = MB(name)
    # rod
    add_cylinder(mb, (-0.44, 0.0, 0), (0.44, 0.0, 0), 0.024, 0.024, "M_Wood", seg=10, cap0=True, cap1=True, smooth=True)
    for sgn in (-1, 1):
        add_ellipsoid(mb, (sgn * 0.47, 0.0, 0), (0.045, 0.045, 0.045), "M_Brass", seg=10, rings=5)
        # small red tassel hanging from each rod tip
        sweep_path(mb, [(sgn * 0.43, -0.03, 0), (sgn * 0.435, -0.16, 0), (sgn * 0.44, -0.30, 0)], 0.02, 0.02, "M_FabricRed",
                   up_hint=(0, 1, 0), n=5, smooth=True, hw_end=0.03, hh_end=0.03)
    # cloth: 2 columns x 4 rows + V-cut bottom
    hw = 0.31
    y_top, y_row = -0.035, -0.955
    xs = [-hw, 0.0, hw]
    levels = [0.0, -0.30, -0.60, -0.90, -1.24]
    # ys at each level for 3 columns: bottom row centre is V-notched
    grid = []
    for li, ly in enumerate(levels):
        row = []
        for ci, x in enumerate(xs):
            yy = ly + (0.0 if li < 4 else 0.0)
            if li == 4 and ci == 1:
                yy = ly + 0.24
            row.append((x, y_top + yy, 0.0))
        grid.append(row)

    def quad_front(p0, p1, p2, p3, u0, u1, v0, v1, mat_, z):
        pts = [(p[0], p[1], z) for p in (p0, p1, p2, p3)]
        mb.poly(pts, mat_, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    for li in range(4):
        for ci in range(2):
            p00 = grid[li][ci]; p10 = grid[li][ci + 1]; p11 = grid[li + 1][ci + 1]; p01 = grid[li + 1][ci]
            u0 = ci / 2.0; u1 = (ci + 1) / 2.0
            v0 = 1.0 - (0.0 + (li) * 0.25); v1 = 1.0 - (0.0 + (li + 1) * 0.25)
            # front +Z
            quad_front(p00, p10, p11, p01, u0, u1, v0, v1, mat, 0.008)
            # back -Z (reversed, mirrored u)
            quad_front(p10, p00, p01, p11, u1, u0, v0, v1, mat, -0.008)
    # bottom centre triangle-ish (between li=3 row and V-notch row)
    for ci in range(2):
        a = grid[3][ci]; b = grid[3][ci + 1]; c = grid[4][ci + 1]
        u0 = ci / 2.0; u1 = (ci + 1) / 2.0
        v_top = 1.0 - 0.75
        v_bot = 0.0
        # front
        mb.poly([(a[0], a[1], 0.008), (b[0], b[1], 0.008), (c[0], c[1], 0.008)], mat, [(u0, v_top), (u1, v_top), (u1 if ci else 0.5, v_bot)])
        # back
        mb.poly([(b[0], b[1], -0.008), (a[0], a[1], -0.008), (c[0], c[1], -0.008)], mat, [(u1, v_top), (u0, v_top), (u1 if ci else 0.5, v_bot)])
    # thin dark edge strips left/right to hide the sandwich gap
    for sgn in (-1, 1):
        add_box_local(mb, None, sgn * hw - 0.008, sgn * hw + 0.008, y_top - 0.0, y_top - 1.24, -0.010, 0.010, "M_FabricRed", None)
    # hanging loops at the rod
    for xx in (-0.20, 0.20):
        add_torus(mb, (xx, 0.0, 0.0), 0.030, 0.008, "M_Brass", axis="z", seg=10, sides=5)
    return mb


# =============================================================================
#  stone sculpture: lion, drum, bollard
# =============================================================================
def stone_lion_mb(name="ARCH_StoneLion", lite=False):
    """石狮: stylised seated guardian lion on carved pedestal, facing +Z.  Pivot bottom centre; ~0.78w x 1.05d x 1.36h.
    lite=True (used by assembled examples) is accepted for API symmetry; resolution is governed by global ellipsoid LOD."""
    mb = MB(name)
    # pedestal
    add_box_local(mb, None, -0.36, 0.36, 0.0, 0.27, -0.44, 0.44, "M_Stone", uvscale=1.7)
    add_box_local(mb, None, -0.41, 0.41, 0.24, 0.36, -0.48, 0.48, "M_Stone", uvscale=1.7)
    add_box_local(mb, None, -0.31, 0.31, 0.06, 0.21, 0.44, 0.47, "M_Stone", uvscale=1.7)
    for sgn in (-1, 1):
        add_box_local(mb, None, sgn * 0.40 - 0.025, sgn * 0.40 + 0.025, 0.05, 0.22, -0.42, 0.42, "M_Stone", uvscale=1.7)
    # body masses
    add_ellipsoid(mb, (0, 0.62, -0.11), (0.27, 0.30, 0.30), "M_StoneSculpt", seg=14, rings=9)       # haunches
    add_ellipsoid(mb, (0, 0.76, 0.02), (0.235, 0.32, 0.26), "M_StoneSculpt", seg=14, rings=9)       # torso
    add_ellipsoid(mb, (0, 0.80, 0.16), (0.245, 0.29, 0.22), "M_StoneSculpt", seg=14, rings=9)       # chest
    add_ellipsoid(mb, (0, 1.07, 0.15), (0.265, 0.245, 0.24), "M_StoneSculpt", seg=16, rings=10)     # head
    # mane: ring of curls around the back of the head + top curls
    for k in range(11):
        a = math.radians(-160 + 320 * k / 10)
        add_ellipsoid(mb, (0.265 * math.sin(a), 1.075 + 0.06 * math.cos(a), 0.15 - 0.18 * math.cos(a) - 0.03),
                      (0.09, 0.10, 0.095), "M_StoneSculpt", seg=9, rings=6)
    for k in range(5):
        a = TAU * k / 5
        add_ellipsoid(mb, (0.12 * math.cos(a), 1.29, 0.02 + 0.10 * math.sin(a)), (0.085, 0.075, 0.085), "M_StoneSculpt", seg=9, rings=6)
    # ears
    for sgn in (-1, 1):
        add_ellipsoid(mb, (sgn * 0.20, 1.265, 0.045), (0.065, 0.075, 0.045), "M_StoneSculpt", seg=9, rings=6)
    # brows, eyes, muzzle, nose, jaw
    for sgn in (-1, 1):
        add_ellipsoid(mb, (sgn * 0.105, 1.16, 0.335), (0.095, 0.04, 0.055), "M_StoneSculpt", seg=10, rings=5)
        add_ellipsoid(mb, (sgn * 0.103, 1.115, 0.365), (0.038, 0.036, 0.030), "M_RoofDark", seg=10, rings=5)
        add_ellipsoid(mb, (sgn * 0.075, 1.075, 0.365), (0.052, 0.045, 0.040), "M_StoneSculpt", seg=9, rings=5)  # cheek
    add_ellipsoid(mb, (0, 1.005, 0.36), (0.135, 0.10, 0.115), "M_StoneSculpt", seg=12, rings=7)      # muzzle
    add_ellipsoid(mb, (0, 1.045, 0.455), (0.056, 0.05, 0.042), "M_StoneSculpt", seg=10, rings=5)     # nose
    add_ellipsoid(mb, (0, 0.925, 0.365), (0.10, 0.06, 0.095), "M_StoneSculpt", seg=12, rings=6)      # lower jaw
    for sgn in (-1, 1):
        add_ellipsoid(mb, (sgn * 0.045, 0.965, 0.445), (0.020, 0.034, 0.020), "M_StoneSculpt", seg=7, rings=4)  # fangs
    # collar + bell
    add_torus(mb, (0, 0.875, 0.135), 0.235, 0.030, "M_StoneSculpt", axis="y", seg=18, sides=7)
    add_ellipsoid(mb, (0, 0.79, 0.365), (0.055, 0.060, 0.050), "M_Brass", seg=10, rings=5)
    # front legs & paws
    for sgn in (-1, 1):
        add_cylinder(mb, (sgn * 0.135, 0.37, 0.215), (sgn * 0.14, 0.74, 0.25), 0.082, 0.088, "M_StoneSculpt", seg=10, cap0=False, cap1=False, smooth=True)
        add_ellipsoid(mb, (sgn * 0.145, 0.435, 0.30), (0.10, 0.072, 0.145), "M_StoneSculpt", seg=12, rings=6)
        for k in (-1, 0, 1):
            add_ellipsoid(mb, (sgn * 0.145 + k * 0.05, 0.405, 0.425), (0.032, 0.038, 0.042), "M_StoneSculpt", seg=7, rings=4)
        # rear paws tucked at the side
        add_ellipsoid(mb, (sgn * 0.19, 0.415, -0.075), (0.105, 0.070, 0.17), "M_StoneSculpt", seg=10, rings=6)
    # tail curl behind
    sweep_path(mb, [(0, 0.66, -0.37), (0.05, 0.84, -0.40), (0.12, 0.99, -0.365), (0.13, 1.10, -0.30), (0.06, 1.14, -0.245)],
               0.065, 0.065, "M_StoneSculpt", up_hint=(0, 1, 0), n=8, smooth=True, hw_end=0.035, hh_end=0.035)
    add_ellipsoid(mb, (0.06, 1.14, -0.245), (0.085, 0.085, 0.075), "M_StoneSculpt", seg=10, rings=6)
    return mb


def stone_drum_mb(name="ARCH_StoneDrum", lite=False):
    """抱鼓石 / 石鼓: carved drum on scroll plinth, both faces embossed.  Pivot bottom centre, faces +Z; ~0.55w x 0.62d x 0.94h."""
    mb = MB(name)
    add_box_local(mb, None, -0.20, 0.20, 0.0, 0.16, -0.28, 0.28, "M_Stone", uvscale=1.8)
    add_box_local(mb, None, -0.25, 0.25, 0.10, 0.20, -0.32, 0.32, "M_Stone", uvscale=1.8)
    # drum body
    add_cylinder(mb, (0, 0.56, -0.11), (0, 0.56, 0.11), 0.265, 0.265, "M_StoneSculpt", seg=24, cap0=True, cap1=True, smooth=True)
    add_torus(mb, (0, 0.56, 0.118), 0.225, 0.028, "M_StoneSculpt", axis="z", seg=22, sides=7)
    add_torus(mb, (0, 0.56, 0.122), 0.12, 0.024, "M_StoneSculpt", axis="z", seg=18, sides=6)
    add_ellipsoid(mb, (0, 0.56, 0.125), (0.052, 0.052, 0.030), "M_StoneSculpt", seg=12, rings=5)
    add_torus(mb, (0, 0.56, -0.118), 0.225, 0.028, "M_StoneSculpt", axis="z", seg=22, sides=7)
    add_ellipsoid(mb, (0, 0.56, -0.125), (0.06, 0.06, 0.03), "M_StoneSculpt", seg=12, rings=5)
    # scrolls under the drum
    for sgn in (-1, 1):
        sweep_path(mb, [(sgn * 0.30, 0.20, 0.0), (sgn * 0.30, 0.30, 0.0), (sgn * 0.22, 0.38, 0.0), (sgn * 0.11, 0.36, 0.0), (sgn * 0.09, 0.28, 0.0)],
                   0.105, 0.115, "M_StoneSculpt", up_hint=(0, 1, 0), n=9, smooth=True, hw_end=0.045, hh_end=0.05)
        add_ellipsoid(mb, (sgn * 0.30, 0.225, 0.0), (0.115, 0.075, 0.12), "M_StoneSculpt", seg=10, rings=5)
    # saddle piece between drum and scrolls
    add_ellipsoid(mb, (0, 0.30, 0.0), (0.20, 0.12, 0.13), "M_StoneSculpt", seg=12, rings=6)
    return mb


def bollard_mb(name="ARCH_Bollard", rope=True):
    """系缆桩: carved round stone mooring post (0.85 m) wrapped with a coiled hemp rope + trailing tail.  Pivot bottom centre."""
    mb = MB(name)
    prof = [(0.22, 0.0), (0.235, 0.07), (0.185, 0.18), (0.155, 0.42), (0.160, 0.58), (0.215, 0.665), (0.225, 0.72), (0.155, 0.79), (0.06, 0.84), (0.012, 0.855)]
    add_lathe(mb, prof, 0, 0, "M_StoneSculpt", seg=18, smooth=True, close_bottom=True, close_top=True)
    add_torus(mb, (0, 0.30, 0), 0.172, 0.022, "M_StoneSculpt", axis="y", seg=18, sides=5)
    if rope:
        for k, yy in enumerate((0.44, 0.495, 0.55)):
            add_torus(mb, (0, yy, 0), 0.195 + 0.004 * k, 0.040, "M_Rope", axis="y", seg=18, sides=6)
        sweep_path(mb, [(0.17, 0.50, 0.12), (0.27, 0.38, 0.20), (0.36, 0.20, 0.27), (0.43, 0.06, 0.32), (0.52, 0.035, 0.30), (0.62, 0.04, 0.22)],
                   0.040, 0.040, "M_Rope", up_hint=(0, 1, 0), n=7, smooth=True)
    return mb


# =============================================================================
#  dock steps, water vat, bamboo tray, flower pot, laundry rack
# =============================================================================
def dock_steps_mb(name="ARCH_DockSteps", w=2.2, n=6, rise=0.18, run=0.32):
    """码头踏步: broad 6-step quay stair with cheek stones (垂带石).  Pivot ground centre; low front at +Z; ascends -Z."""
    mb = MB(name)
    for i in range(n):
        y = (i + 1) * rise
        z1 = n * run / 2
        z0 = z1 - (i + 1) * run
        add_box_local(mb, None, -w / 2, w / 2, 0.0, y - 0.04, z0, z1, "M_Stone", uvscale=0.72)
        add_box_local(mb, None, -w / 2 - 0.015, w / 2 + 0.015, y - 0.045, y, z0, z1 + 0.045, "M_Stone", uvscale=0.8)
        # mossy riser strip at the bottom of each step
        add_box_local(mb, None, -w / 2 + 0.02, w / 2 - 0.02, y - 0.10, y - 0.075, z1 - 0.025, z1 + 0.01, "M_StoneWet", uvscale=0.8)
    for sgn in (-1, 1):
        xc = sgn * (w / 2 + 0.14)
        add_beam(mb, (xc, 0.16, n * run / 2 + 0.10), (xc, n * rise + 0.15, -n * run / 2 - 0.06), 0.26, 0.50, "M_Stone", up_hint=(0, 1, 0), chamfer=0.035, uvmode="unit")
        add_box_local(mb, None, xc - 0.15, xc + 0.15, 0.0, 0.14, n * run / 2 - 0.02, n * run / 2 + 0.26, "M_Stone", uvscale=1.0)
    return mb


def water_vat_mb(name="ARCH_WaterVat"):
    """水缸: dark glazed ceramic water vat with water surface, three lotus leaves + a bud; 0.74 dia x 0.80 h.  Pivot bottom centre."""
    mb = MB(name)
    prof = [(0.245, 0.0), (0.30, 0.06), (0.35, 0.22), (0.368, 0.40), (0.345, 0.56), (0.305, 0.685), (0.335, 0.735), (0.35, 0.78), (0.325, 0.795), (0.30, 0.775)]
    add_lathe(mb, prof, 0, 0, "M_Vat", seg=22, smooth=True, close_bottom=True, close_top=False)
    add_torus(mb, (0, 0.785, 0), 0.325, 0.032, "M_Vat", axis="y", seg=22, sides=7)
    # water surface
    add_disc(mb, (0, 0.705, 0), 0.295, "M_Water", facing=(0, 1, 0), seg=22, thickness=0.0, uv_planar=False)
    # lotus leaves
    for (cx, cz, r, ph) in ((-0.11, 0.06, 0.155, 0.3), (0.13, -0.05, 0.135, 1.2), (0.02, 0.15, 0.095, 2.1)):
        lean = 0.03
        add_disc(mb, (cx, 0.725 + lean * 0.4, cz), r, "M_Leaf", facing=(0.08 * math.cos(ph), 1, 0.08 * math.sin(ph)), seg=18, thickness=0.0, uv_planar=False)
    # stalk + pink bud
    add_cylinder(mb, (0.02, 0.70, 0.04), (0.04, 0.90, 0.07), 0.010, 0.008, "M_Leaf", seg=6, cap0=False, cap1=False, smooth=True)
    add_ellipsoid(mb, (0.04, 0.945, 0.07), (0.038, 0.075, 0.038), "M_Lotus", seg=10, rings=6)
    return mb


def bamboo_tray_mb(name="ARCH_BambooTray"):
    """竹匾: large round woven bamboo tray leaning against a wall (pivot bottom centre, y 0..0.95, facing +Z)."""
    mb = MB(name)
    dish = MB("dish")
    # shallow woven dish: bottom -> rim, around Y
    prof = [(0.03, 0.0), (0.22, 0.012), (0.34, 0.042), (0.385, 0.078), (0.39, 0.105), (0.36, 0.112), (0.335, 0.088), (0.30, 0.060), (0.22, 0.032), (0.0, 0.028)]
    add_lathe(dish, prof, 0, 0, "M_Bamboo", seg=28, smooth=True, close_bottom=False, close_top=False, u_repeat=2.0)
    add_torus(dish, (0, 0.108, 0), 0.378, 0.022, "M_Bamboo", axis="y", seg=28, sides=6)
    # woven cross ribs on the back (visible side from the viewer is the underside)
    for k in range(-1, 2):
        add_cylinder(dish, (-0.36, 0.035 + 0.03 * abs(k), k * 0.16), (0.36, 0.035 + 0.03 * abs(k), k * 0.16), 0.015, 0.015, "M_WoodFlat", seg=6, cap0=True, cap1=True, smooth=True)
    # lean the dish: local Y axis -> world (0, cos, sin) facing the viewer from +Z
    M = T(0, 0.46, 0.16) @ RX(78) @ RZ(0)
    mb.add(dish, M)
    # two little bamboo feet at the bottom so it rests
    for sgn in (-1, 1):
        add_cylinder(mb, (sgn * 0.20, 0.015, 0.20), (sgn * 0.20, 0.06, -0.02), 0.018, 0.018, "M_Bamboo", seg=7, cap0=True, cap1=True, smooth=True)
    return mb


def flower_pot_mb(name="ARCH_FlowerPot"):
    """花盆: terracotta pot with a clipped boxwood ball (three leaf-lobed masses) on a trunk.  Pivot bottom centre."""
    mb = MB(name)
    add_lathe(mb, [(0.16, 0.0), (0.185, 0.035), (0.25, 0.20), (0.275, 0.34), (0.295, 0.39), (0.285, 0.415), (0.255, 0.40), (0.235, 0.36)],
              0, 0, "M_Clay", seg=18, smooth=True, close_bottom=True, close_top=False)
    add_torus(mb, (0, 0.40, 0), 0.285, 0.028, "M_Clay", axis="y", seg=18, sides=6)
    add_disc(mb, (0, 0.375, 0), 0.235, "M_Soil", facing=(0, 1, 0), seg=16, thickness=0.0, uv_planar=False)
    add_cylinder(mb, (0, 0.36, 0), (0.02, 0.62, 0.01), 0.026, 0.018, "M_Wood", seg=7, cap0=False, cap1=False, smooth=True)
    for (c, r) in (((0.0, 0.72, 0.01), 0.20), ((-0.13, 0.63, 0.05), 0.14), ((0.13, 0.64, -0.03), 0.145), ((0.02, 0.84, -0.03), 0.135)):
        add_ellipsoid(mb, c, (r, r * 0.88, r), "M_Leaf", seg=12, rings=7)
    return mb


def laundry_rack_mb(name="ARCH_LaundryRack"):
    """晾衣杆: two crossed bamboo A-frames with a long top pole and three hanging cloths.  Pivot bottom centre; pole along X, 2.3 m."""
    mb = MB(name)
    for sgn in (-1, 1):
        x = sgn * 0.86
        add_cylinder(mb, (x, 0.0, -0.40), (x, 1.76, 0.06), 0.030, 0.024, "M_Bamboo", seg=7, cap0=True, cap1=True, smooth=True)
        add_cylinder(mb, (x, 0.0, 0.40), (x, 1.76, -0.05), 0.030, 0.024, "M_Bamboo", seg=7, cap0=True, cap1=True, smooth=True)
        # tie wrap at the crossing
        add_torus(mb, (x, 1.54, 0.0), 0.050, 0.016, "M_Rope", axis="x", seg=12, sides=5)
    add_cylinder(mb, (-1.16, 1.68, 0.03), (1.16, 1.68, 0.03), 0.036, 0.030, "M_Bamboo", seg=8, cap0=True, cap1=True, smooth=True)
    # cloths (3), double-layer with gentle waviness
    cloths = [(-0.62, 0.42, 0.74, "M_FabricCream"), (-0.02, 0.34, 0.86, "M_FabricBlue"), (0.57, 0.46, 0.66, "M_FabricRed")]
    for (xc, hw, cl, mat) in cloths:
        nx, ny = 4, 5
        pts = []
        for j in range(ny + 1):
            t = j / ny
            row = []
            for i in range(nx + 1):
                u = i / nx
                xx = xc + (u - 0.5) * 2 * hw
                yy = 1.66 - t * cl
                zz = 0.03 + 0.055 * math.sin(u * math.pi * 1.6 + 0.4 + xc * 3) * (0.3 + 0.7 * t)
                row.append((xx, yy, zz))
            pts.append(row)
        for j in range(ny):
            for i in range(nx):
                a, b, c, d = pts[j][i], pts[j][i + 1], pts[j + 1][i + 1], pts[j + 1][i]
                mb.poly([(a[0], a[1], a[2] + 0.007), (b[0], b[1], b[2] + 0.007), (c[0], c[1], c[2] + 0.007), (d[0], d[1], d[2] + 0.007)], mat,
                        [(i / nx, 1 - j / ny), ((i + 1) / nx, 1 - j / ny), ((i + 1) / nx, 1 - (j + 1) / ny), (i / nx, 1 - (j + 1) / ny)])
                mb.poly([(b[0], b[1], b[2] - 0.007), (a[0], a[1], a[2] - 0.007), (d[0], d[1], d[2] - 0.007), (c[0], c[1], c[2] - 0.007)], mat,
                        [(i / nx, 1 - (j + 1) / ny), (i / nx, 1 - j / ny), ((i + 1) / nx, 1 - j / ny), ((i + 1) / nx, 1 - (j + 1) / ny)])
        # hanging pegs
        for sx in (-1, 1):
            add_cylinder(mb, (xc + sx * hw * 0.86, 1.70, 0.03), (xc + sx * hw * 0.86, 1.60, 0.045), 0.012, 0.010, "M_Bamboo", seg=5, cap0=True, cap1=True, smooth=True)
    return mb


# =============================================================================
#  wupeng boat
# =============================================================================
def wupeng_boat_mb(name="ARCH_WupengBoat"):
    """乌篷小船: 4.2 m loitering boat with lofted hull, bamboo mats gunwale, black arched canopy with ribs, oar.
    Pivot at the waterline centre (y=0 = waterline; keel at -0.29); length along X; bow +X."""
    mb = MB(name)
    xs = [-2.05, -1.72, -1.30, -0.80, -0.30, 0.30, 0.80, 1.30, 1.72, 2.05]
    bs = [0.03, 0.17, 0.34, 0.48, 0.55, 0.55, 0.48, 0.34, 0.17, 0.03]
    top = [0.36, 0.31, 0.27, 0.245, 0.235, 0.235, 0.245, 0.27, 0.31, 0.36]
    bot = [-0.05, -0.16, -0.23, -0.275, -0.29, -0.29, -0.275, -0.23, -0.16, -0.05]
    us = [-1.0, -0.86, -0.62, -0.30, 0.0, 0.30, 0.62, 0.86, 1.0]
    stations = []
    for si in range(len(xs)):
        row = []
        for u in us:
            a = abs(u)
            y = bot[si] + (top[si] - bot[si]) * (a ** 2.4)
            row.append((xs[si], y, u * bs[si]))
        stations.append(row)
    nP = len(us)
    for si in range(len(xs) - 1):
        a, b = stations[si], stations[si + 1]
        for k in range(nP - 1):
            # outer hull, normal outward/down: points order left-top -> ... ; check with double-side materials
            mb.poly([a[k], b[k], b[k + 1], a[k + 1]], "M_Wood", [(si / 9, k / 8), ((si + 1) / 9, k / 8), ((si + 1) / 9, (k + 1) / 8), (si / 9, (k + 1) / 8)], smooth=True)
        # inner side (slightly inset) for a hollow look from above
        for k in range(nP - 1):
            ai = (a[k][0], a[k][1] - 0.035, a[k][2] * 0.90)
            aj = (a[k + 1][0], a[k + 1][1] - 0.035, a[k + 1][2] * 0.90)
            bi = (b[k][0], b[k][1] - 0.035, b[k][2] * 0.90)
            bj = (b[k + 1][0], b[k + 1][1] - 0.035, b[k + 1][2] * 0.90)
            mb.poly([aj, ai, bi, bj], "M_WoodFlat", None, smooth=True)
    # gunwale rails
    for sgn in (-1, 1):
        for si in range(len(xs) - 1):
            p0 = (xs[si], top[si] + 0.01, sgn * bs[si])
            p1 = (xs[si + 1], top[si + 1] + 0.01, sgn * bs[si + 1])
            add_beam(mb, p0, p1, 0.065, 0.075, "M_Wood", up_hint=(0, 1, 0), chamfer=0.014)
    # deck boards (floor)
    add_box_local(mb, None, -1.36, 1.38, 0.035, 0.065, -0.36, 0.36, "M_Plank", uvscale=0.8)
    # thwart seats
    for xc in (-1.18, 1.28):
        add_box_local(mb, None, xc - 0.11, xc + 0.11, 0.16, 0.21, -0.46, 0.46, "M_Plank", uvscale=1.0)
    # arched black canopy (乌篷) from x=-0.72..1.02
    cx0, cx1 = -0.72, 1.02
    narch = 10
    nsegx = 5
    rr = 0.50
    base_y = 0.225
    for j in range(nsegx):
        xa = cx0 + (cx1 - cx0) * j / nsegx
        xb = cx0 + (cx1 - cx0) * (j + 1) / nsegx
        for k in range(narch):
            a0 = PI * k / narch
            a1 = PI * (k + 1) / narch
            p0 = (xa, base_y + rr * math.sin(a0), rr * 0.94 * math.cos(a0))
            p1 = (xa, base_y + rr * math.sin(a1), rr * 0.94 * math.cos(a1))
            p2 = (xb, base_y + rr * math.sin(a1), rr * 0.94 * math.cos(a1))
            p3 = (xb, base_y + rr * math.sin(a0), rr * 0.94 * math.cos(a0))
            mb.poly([p0, p1, p2, p3], "M_BlackCanopy", [(j / nsegx, k / narch), (j / nsegx, (k + 1) / narch), ((j + 1) / nsegx, (k + 1) / narch), ((j + 1) / nsegx, k / narch)], smooth=True)
            # inner face
            mb.poly([(p1[0], p1[1] - 0.02, p1[2] * 0.985), (p0[0], p0[1] - 0.02, p0[2] * 0.985), (p3[0], p3[1] - 0.02, p3[2] * 0.985), (p2[0], p2[1] - 0.02, p2[2] * 0.985)], "M_BlackCanopy", None, smooth=True)
    # canopy bamboo ribs (arcs at 5 stations) + two longitudinal battens
    for j in range(5):
        xa = cx0 + (cx1 - cx0) * j / 4
        pts = [(xa, base_y + (rr + 0.022) * math.sin(PI * k / 12), (rr + 0.022) * 0.94 * math.cos(PI * k / 12)) for k in range(13)]
        sweep_path(mb, pts, 0.022, 0.022, "M_Bamboo", up_hint=(1, 0, 0), n=6, smooth=True)
    for k in (3, 9):
        a = PI * k / 12
        add_cylinder(mb, (cx0 - 0.02, base_y + (rr + 0.024) * math.sin(a), (rr + 0.024) * 0.94 * math.cos(a)),
                     (cx1 + 0.02, base_y + (rr + 0.024) * math.sin(a), (rr + 0.024) * 0.94 * math.cos(a)), 0.018, 0.018, "M_Bamboo", seg=6, cap0=True, cap1=True, smooth=True)
    # rolled mat flap at the bow end of the canopy
    add_cylinder(mb, (cx1 + 0.045, 0.245, 0.0), (cx1 + 0.045, 0.50, 0.44), 0.06, 0.06, "M_Bamboo", seg=8, cap0=True, cap1=True, smooth=True)
    # oar (橹) trailing from the stern into the water
    add_cylinder(mb, (-1.35, 0.63, 0.30), (-2.62, 0.10, 0.58), 0.030, 0.026, "M_Bamboo", seg=8, cap0=True, cap1=True, smooth=True)
    oar_end = (-2.62, 0.10, 0.58)
    add_box_local(mb, T(-2.78, 0.06, 0.61) @ RY(8), -0.075, 0.075, -0.012, 0.012, -0.24, 0.20, "M_Wood", None)
    # rope + small mooring ring at the bow
    add_torus(mb, (2.02, 0.36, 0.0), 0.055, 0.014, "M_Iron", axis="z", seg=12, sides=5)
    # a small warm bow lantern (tiny, adds charm on the evening water)
    add_cylinder(mb, (1.86, 0.36, 0.0), (1.86, 0.74, 0.0), 0.012, 0.012, "M_WoodFlat", seg=5, cap0=False, cap1=False, smooth=True)
    add_ellipsoid(mb, (1.86, 0.80, 0.0), (0.10, 0.13, 0.10), "M_Lantern", seg=12, rings=7)
    add_cylinder(mb, (1.86, 0.93, 0.0), (1.86, 0.98, 0.0), 0.035, 0.015, "M_Brass", seg=8, cap0=True, cap1=True, smooth=True)
    return mb
