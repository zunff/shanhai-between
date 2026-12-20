# -*- coding: utf-8 -*-
"""
assemble_house.py - rule-based assembly of the Jiangnan architecture examples from the ARCH_* kit parts.

Public API (also imported by build_architecture.py and preview_scene.py):
    build_example(key) -> (MB, meta)
        key in: House_A, House_B, House_C, House_D, TeaHouse, Pagoda, DockGate
    build_house(style, **params) -> MB
        tunable generator for the four house archetypes; all parameters have defaults (see STYLE_DEFAULTS).
        Use `build_house("A", W=8.4, D=6.2, Hp=0.72, Hs=3.0, pitch=28.0, ...)` for batch variation in UE.

Conventions: metres, glTF Y-up; origin at ground centre of the example, front = +Z; roof eave/cornice heights are
absolute y.  Every example is assembled from the same functions that produce the ARCH_* kit GLBs.
"""
import math
import random

from mathutils import Vector, Matrix

from arch_core import (MB, V, T, RX, RY, RZ, S, basis, clamp, lerp, smoothstep, _n,
                       add_quad, add_box, add_box_local, add_beam, add_cylinder, add_lathe, add_ellipsoid,
                       add_torus, add_disc, sweep_path, roof_patch, roof_ridge_line, ridge_end_tail, eave_corner_up)
from arch_parts import (wall_plaster_mb, wall_dado_mb, matou_wall_mb, plinth_mb, quay_wall_mb,
                        column_round_mb, column_base_mb, beam_main_mb, fang_lintel_mb, purlin_mb, rafter_mb,
                        eave_rafter_set_mb, floor_plank_mb, stair_wood_mb, steps_stone_mb, railing_wood_mb,
                        railing_meirenkao_mb, dougong_mb, door_frame_mb, door_board_mb, door_lattice_mb,
                        window_frame_mb, window_lattice_mb, window_shutter_mb, window_glow_mb, gualuo_mb,
                        rainboard_mb, roof_walung_mb, roof_tilebed_mb, roof_eaveend_mb, eave_corner_up_mb,
                        ridge_main_mb, ridge_hip_mb, ridge_end_mb, _coping_roof, wall_face)
from arch_props import (AWNING, awning_frame_mb, awning_roof, wenshou_mb, pagoda_finial_mb, lantern_red_mb,
                        lantern_post_mb, plaque_mb, flag_mb, stone_lion_mb, stone_drum_mb, bollard_mb, dock_steps_mb,
                        water_vat_mb, bamboo_tray_mb, flower_pot_mb, laundry_rack_mb, wupeng_boat_mb)

TAU = math.tau
PI = math.pi
WALL_OUT = -0.135


# =============================================================================
#  shared assembly helpers
# =============================================================================
def add_wall_panel(mb, face, W, D, a0, a1, y0, y1, variant=0, out=WALL_OUT):
    w = a1 - a0; h = y1 - y0
    m = wall_plaster_mb("wp", w, h, variant=variant)
    M = face_matrix(face, W, D, a=(a0 + a1) / 2, y=y0, out=out)
    mb.add(m, M)


def face_matrix(face, W, D, a=0.0, y=0.0, out=0.0):
    """Local +X right (viewed from outside), +Y up, +Z outward.  (a, y) = point on the wall plane."""
    if face == "front":
        return basis((a, y, D / 2 + out), (1, 0, 0), (0, 1, 0), (0, 0, 1))
    if face == "back":
        return basis((-a, y, -D / 2 - out), (-1, 0, 0), (0, 1, 0), (0, 0, -1))
    if face == "right":
        return basis((W / 2 + out, y, -a), (0, 0, -1), (0, 1, 0), (1, 0, 0))
    if face == "left":
        return basis((-W / 2 - out, y, a), (0, 0, 1), (0, 1, 0), (-1, 0, 0))
    raise ValueError(face)


def add_panels(mb, W, D, y0, y1, n_front=3, n_back=3, n_sides=2, faces=("front", "back", "left", "right"), variant=0, out=WALL_OUT):
    for face in faces:
        length = W if face in ("front", "back") else D
        n = {"front": n_front, "back": n_back, "left": n_sides, "right": n_sides}[face]
        if n <= 0:
            continue
        off = 0 if face in ("front", "back") else 1
        for i in range(n):
            a0 = -length / 2 + length * i / n
            a1 = a0 + length / n
            add_wall_panel(mb, face, W, D, a0, a1, y0, y1, variant=(variant + i + off) % 2, out=out)


def add_belt(mb, W, D, y, out=0.02, w=0.15, h=0.21, mat="M_Wood", ext=0.28, corners=True):
    """Timber belt / floor beam ring around a storey (four beams)."""
    for sgn in (-1, 1):
        add_beam(mb, (-W / 2 - ext, y + h / 2, sgn * (D / 2 + out + 0.02)), (W / 2 + ext, y + h / 2, sgn * (D / 2 + out + 0.02)),
                 w, h, mat, up_hint=(0, 1, 0), chamfer=0.022)
        add_beam(mb, (sgn * (W / 2 + out + 0.02), y + h / 2, -D / 2 - ext), (sgn * (W / 2 + out + 0.02), y + h / 2, D / 2 + ext),
                 w, h, mat, up_hint=(0, 1, 0), chamfer=0.022)
    if corners:
        for sx in (-1, 1):
            for sz in (-1, 1):
                add_box_local(mb, None, sx * (W / 2 + 0.02) - 0.085, sx * (W / 2 + 0.02) + 0.085,
                              y - 0.02, y + h + 0.02, sz * (D / 2 + 0.02) - 0.085, sz * (D / 2 + 0.02) + 0.085, "M_WoodFlat", None)


def add_corner_posts(mb, W, D, y0, y1, r_bot=0.135, r_top=0.10, off=0.015, base=True, brass=False):
    for sx in (-1, 1):
        for sz in (-1, 1):
            x = sx * (W / 2 + off); z = sz * (D / 2 + off)
            add_cylinder(mb, (x, y0, z), (x, y1, z), r_bot, r_top, "M_Wood", seg=12, cap0=False, cap1=True, smooth=True)
            if base:
                add_lathe(mb, [(0.19, y0), (0.21, y0 + 0.05), (0.19, y0 + 0.12), (0.155, y0 + 0.17)], x, z, "M_Stone", seg=12, smooth=True, close_bottom=False, close_top=True)
            if brass:
                add_cylinder(mb, (x, y1 - 0.30, z), (x, y1 - 0.25, z), r_top * 1.16, r_top * 1.16, "M_Brass", seg=12, cap0=True, cap1=True, smooth=True)


def add_window(mb, face, W, D, a, y, kind="Ice", glow=False, scale=1.0, out=0.035, detail=1):
    M = face_matrix(face, W, D, a, y, out) @ S(scale)
    mb.add(window_frame_mb(), M)
    if kind == "Shutter":
        if glow:
            mb.add(window_glow_mb(), M @ T(0, 0.16, 0.0))
        mb.add(window_shutter_mb(), M @ T(0, 0.16, 0.02 if not glow else 0.045))
    else:
        mb.add(window_lattice_mb(kind, "wl", glow=glow), M @ T(0, 0.16, 0.012))


def add_door(mb, face, W, D, a, y, kind="lattice", glow=True, scale=1.0, out=0.035, frame=True):
    M = face_matrix(face, W, D, a, y, out) @ S(scale)
    if frame:
        mb.add(door_frame_mb(), M)
    leaf = door_lattice_mb("dl", glow=glow) if kind == "lattice" else door_board_mb()
    mb.add(leaf, M @ T(0, 0.12, 0.012))


def add_plaque(mb, key, x, y, z, scale=1.0, tilt=-5.0, dims=None):
    """Hang a plaque by its top rings: origin pivot is bottom-centre/back; we tilt the top slightly out."""
    import arch_props as _p
    L, H = {"Tea": (1.96, 0.56), "Wine": (1.96, 0.56), "Zhenhe": (1.96, 0.56), "Dock": (2.04, 0.58), "Tongji": (1.24, 0.62)}[key]
    p = plaque_mb(key, L, H)
    # tilt around the top edge: rotate about X by `tilt` (negative = bottom swings out towards +Z)
    M = T(x, y + H * scale, z) @ RX(tilt) @ S(scale) @ T(0, -H, 0)
    mb.add(p, M)


def add_lantern(mb, x, y, z, scale=1.0):
    mb.add(lantern_red_mb("lan", lite=True), T(x, y, z) @ S(scale))


def add_window_frame_only(mb, face, W, D, a, y, scale=1.0, out=0.035):
    mb.add(window_frame_mb(), face_matrix(face, W, D, a, y, out) @ S(scale))


def add_lantern_string(mb, x0, x1, y, z, n=3, scale=0.85):
    """A rope with n small lanterns sagging between x0..x1 at height y (hanging in front of z)."""
    pts = []
    for i in range(13):
        t = i / 12
        pts.append((x0 + (x1 - x0) * t, y - 0.12 * math.sin(PI * t), z))
    for i in range(12):
        add_cylinder(mb, pts[i], pts[i + 1], 0.011, 0.011, "M_Rope", seg=5, cap0=False, cap1=False, smooth=True)
    for i in range(n):
        t = (i + 0.5) / n
        lx = x0 + (x1 - x0) * t
        ly = y - 0.12 * math.sin(PI * t)
        add_lantern(mb, lx, ly - 0.02, z, scale)


# =============================================================================
#  gable roof + gable fill
# =============================================================================
def gable_roof(mb, cx=0.0, cz=0.0, roof_w=8.0, half_d=3.4, eave_y=4.1, pitch=28.0, detail=1, module=0.46,
               ridge=True, wenshou=False, ridge_ends=True, ridge_scale=0.85, wenshou_scale=0.72,
               corners=True, corner_scale=0.92, corner_detail=1, hips=True, rafters=True,
               gable_barge=True, ridge_top=False, ridge_flat=False, hip_scale=1.0):
    """Full gable roof (two tiled slopes + ridge + hip ridges + optional 4 upturned corners & ridge beasts).
    The ridge sits at z=cz, the eaves at z=cz±half_d, width along X = roof_w.  Returns key heights."""
    tw = math.tan(math.radians(pitch))
    ridge_y = eave_y + half_d * tw
    ew = roof_w / 2.0
    # two slopes
    for sgn in (1, -1):
        z_eave = cz + sgn * half_d
        M = basis((cx, eave_y, z_eave), (sgn * 1.0, 0, 0), (0, 1, 0), (0, 0, -sgn * 1.0))
        roof_patch(mb, M, width=roof_w, slope_len=half_d, pitch_deg=pitch, module=module, detail=detail,
                   eave_detail=True, rafters=rafters)
    # hip ridges along the gable edges
    if hips:
        for sx in (-1, 1):
            x = cx + sx * (ew - 0.035)
            for sz in (-1, 1):
                roof_ridge_line(mb, (x, ridge_y + 0.055, cz), (x, eave_y + 0.11, cz + sz * (half_d - 0.055)),
                                width=0.20 * hip_scale, height=0.17 * hip_scale, top_tube=0.060 * hip_scale,
                                seg_len=0.42, cap="both", studs=False, tile_seg=8)
    # gable bargeboards under the tile edge
    if gable_barge:
        for sx in (-1, 1):
            x = cx + sx * (ew + 0.012)
            for sz in (-1, 1):
                add_beam(mb, (x, ridge_y - 0.08, cz), (x, eave_y - 0.075, cz + sz * (half_d - 0.02)), 0.052, 0.21, "M_Wood",
                         up_hint=(0, 1, 0), chamfer=0.012)
                add_cylinder(mb, (x, eave_y - 0.085, cz + sz * (half_d - 0.02)), (x, eave_y - 0.085, cz + sz * (half_d + 0.06)),
                             0.055, 0.050, "M_Wood", seg=10, cap0=False, cap1=True, smooth=True)
    # main ridge
    if ridge:
        rl = roof_w - 0.42 * ridge_scale
        yb = ridge_y + 0.055
        roof_ridge_line(mb, (cx - rl / 2, yb, cz), (cx + rl / 2, yb, cz), width=0.27 * ridge_scale, height=0.24 * ridge_scale,
                        top_tube=0.085 * ridge_scale, seg_len=0.40, cap="none", studs=True, tile_seg=9)
        if wenshou:
            ws = wenshou_scale
            for sx, mir in ((1, 1), (-1, -1)):
                wmb = wenshou_mb()
                M = T(cx + sx * (rl / 2 - 0.10), yb + 0.225 * ridge_scale, cz) @ S(mir * ws, ws, ws)
                mb.add(wmb, M)
        elif ridge_ends:
            for sx in (1, -1):
                ridge_end_tail(mb, (cx + sx * (rl / 2 - 0.03), yb + 0.02, cz), direction=sx, scale=ridge_scale * 0.92)
    # upturned eave corners (4)
    if corners:
        for sx in (1, -1):
            for sz in (1, -1):
                cm = MB("cu")
                eave_corner_up(cm, None, scale=1.0, detail=corner_detail)
                M = T(cx + sx * ew, eave_y + 0.015, cz + sz * half_d) @ S(sx * corner_scale, corner_scale, sz * corner_scale)
                mb.add(cm, M)
    return dict(ridge_y=ridge_y, ridge_top=ridge_y + 0.28 + 0.20 * ridge_scale, eave_y=eave_y, roof_w=roof_w, half_d=half_d)


def add_gable_fill(mb, W, D, y_wall_top, eave_y, ridge_y, pitch, thick=0.15, cz=0.0, side_mats=("M_Plaster",)):
    """Close the triangular gable above the side-wall top, following the roof underside (both gable ends).
    Roof plane y(z) = ridge_y - |z-cz| * tan(pitch)."""
    tw = math.tan(math.radians(pitch))
    zs = [cz - D / 2, cz - D / 2, cz, cz + D / 2, cz + D / 2]
    ys = [y_wall_top, ridge_y - (D / 2) * tw - 0.075, ridge_y - 0.085, ridge_y - (D / 2) * tw - 0.075, y_wall_top]
    for sx in (-1, 1):
        xa = sx * (W / 2 - 0.07)      # inner face of the gable slab
        xb = sx * (W / 2 + 0.07)      # outer face
        for xface, flip in ((xb, sx > 0), (xa, sx < 0)):
            pts = [(xface, ys[i], zs[i]) for i in range(5)]
            uvs = [((zs[i] - cz + D / 2) / D, (ys[i] - y_wall_top) / max(0.2, ridge_y - y_wall_top)) for i in range(5)]
            for i in range(1, 4):
                tri = [pts[0], pts[i], pts[i + 1]] if flip else [pts[0], pts[i + 1], pts[i]]
                uv = [uvs[0], uvs[i], uvs[i + 1]] if flip else [uvs[0], uvs[i + 1], uvs[i]]
                mb.poly(tri, "M_Plaster", uv)
        # top ridge strip (hides the slab thickness under the ridge)
        for i in (1, 2):
            a = (xa, ys[i], zs[i]); b = (xb, ys[i], zs[i]); c = (xb, ys[i + 1], zs[i + 1]); d = (xa, ys[i + 1], zs[i + 1])
            mb.poly([a, b, c, d], "M_Plaster", None)


def add_plinth(mb, W, D, h=0.72, out=0.14, wet=0.16, top_lip=0.045, cx=0.0, cz=0.0):
    """Solid ashlar plinth under a building (textured all around)."""
    add_box_local(mb, T(cx, 0, cz), -(W / 2 + out), W / 2 + out, 0.0, h - 0.10, -(D / 2 + out), D / 2 + out, "M_Stone", uvscale=0.70)
    add_box_local(mb, T(cx, 0, cz), -(W / 2 + out + top_lip), W / 2 + out + top_lip, h - 0.10, h, -(D / 2 + out + top_lip), D / 2 + out + top_lip, "M_Stone", uvscale=0.78)
    add_box_local(mb, T(cx, 0, cz), -(W / 2 + out + 0.02), W / 2 + out + 0.02, 0.0, wet, -(D / 2 + out + 0.02), D / 2 + out + 0.02, "M_StoneWet", uvscale=0.70)


def add_front_steps(mb, z_front, top_y, w=2.2, n=3, run=0.30, cx=0.0, mat="M_Stone"):
    """Stone steps descending from a plinth edge at z_front towards +Z."""
    rise = top_y / n
    s = steps_stone_mb("fs", w=w, n=n, rise=rise, run=run)
    zc = z_front + n * run / 2.0
    mb.add(s, T(cx, 0.0, zc))


def add_deck(mb, x0, x1, z0, z1, y_top, thick=0.10, piers=True, pier_y0=0.0):
    """Timber waterside terrace deck at y_top; planks along X; beams & stone piers below."""
    # deck body (plank texture mapped so boards run along X)
    add_box_local(mb, None, x0, x1, y_top - 0.045, y_top, z0, z1, "M_Plank", uvscale=0.9)
    # joists along X
    for zc in (z0 + 0.14, (z0 + z1) / 2, z1 - 0.14):
        add_beam(mb, (x0 + 0.03, y_top - 0.105, zc), (x1 - 0.03, y_top - 0.105, zc), 0.11, 0.12, "M_Wood", up_hint=(0, 1, 0), chamfer=0.018)
    # trim beam at the outer edge
    add_beam(mb, (x0 + 0.02, y_top - 0.075, z1), (x1 - 0.02, y_top - 0.075, z1), 0.075, 0.16, "M_Wood", up_hint=(0, 1, 0), chamfer=0.014)
    if piers:
        for xc in (x0 + 0.28, (x0 + x1) / 2, x1 - 0.28):
            for zc in (z0 + 0.22, z1 - 0.22):
                add_box_local(mb, None, xc - 0.10, xc + 0.10, 0.0, y_top - 0.10, zc - 0.10, zc + 0.10, "M_Stone", uvscale=1.0)
                add_beam(mb, (xc, y_top - 0.19, z0 + 0.10), (xc, y_top - 0.19, z1 - 0.06), 0.10, 0.14, "M_Wood", up_hint=(0, 1, 0), chamfer=0.016)


def add_meirenkao_run(mb, xs, z, y, scale=1.0, flip=False):
    for x in xs:
        m = railing_meirenkao_mb("mk", 2.2)
        M = T(x, y, z) @ S(-scale if flip else scale, scale, scale)
        mb.add(m, M)


def add_railing_run(mb, xs, z, y, scale=1.0):
    for x in xs:
        mb.add(railing_wood_mb("rw", 2.4), T(x, y, z) @ S(scale))


# =============================================================================
#  ARCADE (廊棚) helper: multi-bay lean-to roof on round posts + tile slope + 4 upturned corners
# =============================================================================
def add_arcade(mb, cx, z_wall, width, bays, base_y, eave_y=2.50, eave_z=2.15, post_z=2.15, pitch=12.8,
               roof=True, corner_scale=0.68, detail=2, corner_detail=2, post_top=None, roof_extra=0.30,
               roof_back=0.06, n_rafters=None, lantern_eave=False, lantern_scale=0.75):
    """Lean-to covered walkway (廊棚) in front of a facade at z = z_wall (facing +Z)."""
    post_top_abs = (base_y + eave_y) if post_top is None else post_top
    pw = width / bays
    post_xs = [cx - width / 2 + i * pw for i in range(bays + 1)]
    for px in post_xs:
        pz = z_wall + post_z
        add_box_local(mb, None, px - 0.20, px + 0.20, base_y, base_y + 0.13, pz - 0.20, pz + 0.20, "M_Stone", uvscale=1.6)
        add_lathe(mb, [(0.16, base_y + 0.13), (0.175, base_y + 0.17), (0.16, base_y + 0.22)], px, pz, "M_Stone", seg=12, smooth=True, close_bottom=False, close_top=False)
        add_cylinder(mb, (px, base_y + 0.20, pz), (px, post_top_abs, pz), 0.092, 0.078, "M_Wood", seg=12, cap0=False, cap1=True, smooth=True)
        # carved bracket brackets at the post head and a diagonal brace
        add_box_local(mb, None, px - 0.065, px + 0.065, base_y + eave_y - 0.28, base_y + eave_y - 0.06, pz - 0.07, pz + 0.28, "M_WoodFlat", None)
        sweep_path(mb, [(px, base_y + eave_y - 0.62, pz + 0.02), (px, base_y + eave_y - 0.42, pz + 0.16), (px, base_y + eave_y - 0.22, pz + 0.34), (px, base_y + eave_y - 0.10, pz + 0.50)],
                   0.043, 0.052, "M_Wood", up_hint=(0, 1, 0), n=8, smooth=True, hw_end=0.038, hh_end=0.048)
    # beams
    add_beam(mb, (cx - width / 2 - 0.10, base_y + eave_y + 0.075, z_wall + post_z), (cx + width / 2 + 0.10, base_y + eave_y + 0.075, z_wall + post_z), 0.16, 0.20, "M_Wood", up_hint=(0, 1, 0), chamfer=0.024)
    add_beam(mb, (cx - width / 2, base_y + eave_y + 0.02, z_wall + post_z), (cx + width / 2, base_y + eave_y + 0.02, z_wall + post_z), 0.10, 0.11, "M_Wood", up_hint=(0, 1, 0), chamfer=0.016)
    # back wall plate
    add_beam(mb, (cx - width / 2 - 0.05, base_y + eave_y + 0.455, z_wall + 0.05), (cx + width / 2 + 0.05, base_y + eave_y + 0.455, z_wall + 0.05), 0.13, 0.15, "M_Wood", up_hint=(0, 1, 0), chamfer=0.018)
    # purlin
    add_cylinder(mb, (cx - width / 2 - 0.04, base_y + eave_y + 0.155, z_wall + post_z), (cx + width / 2 + 0.04, base_y + eave_y + 0.155, z_wall + post_z), 0.065, 0.065, "M_Wood", seg=10, cap0=True, cap1=True, smooth=True)
    # rafters
    tw = math.tan(math.radians(pitch))
    nr = n_rafters or max(6, int(round(width / 0.36)) + 1)
    z_e = z_wall + eave_z
    for j in range(nr):
        x = cx - width / 2 + 0.10 + (width - 0.20) * j / (nr - 1)
        y0 = base_y + eave_y - 0.105
        y1 = eave_y + base_y - 0.105 + tw * (eave_z - 0.0)
        add_beam(mb, (x, y0, z_e - 0.02), (x, y1, z_wall + 0.0), 0.065, 0.08, "M_Wood", up_hint=(0, 1, 0), chamfer=0.012)
        add_cylinder(mb, (x, y0 - 0.004, z_e - 0.03), (x, y0 - 0.008, z_e - 0.065), 0.032, 0.032, "M_Brass", seg=8, cap0=False, cap1=True, smooth=True)
    # eave fascia
    add_beam(mb, (cx - width / 2 - 0.02, base_y + eave_y - 0.135, z_e - 0.03), (cx + width / 2 + 0.02, base_y + eave_y - 0.135, z_e - 0.03), 0.06, 0.15, "M_Wood", up_hint=(0, 1, 0), chamfer=0.012)
    out = dict(eave_y_abs=base_y + eave_y, z_eave=z_e, post_xs=post_xs)
    if roof:
        rw = width + roof_extra
        M = basis((cx, base_y + eave_y, z_e), (1, 0, 0), (0, 1, 0), (0, 0, -1))
        roof_patch(mb, M, width=rw, slope_len=eave_z + roof_back, pitch_deg=pitch, module=0.46, detail=detail,
                   eave_detail=True, rafters=False, tube_edges=True)
        # side hips along the two gable edges + upturned corners
        ridge_back_y = base_y + eave_y + tw * (eave_z + roof_back)
        for sx in (-1, 1):
            x = cx + sx * (rw / 2 - 0.025)
            roof_ridge_line(mb, (x, ridge_back_y + 0.03, z_wall - roof_back + 0.02), (x, base_y + eave_y + 0.10, z_e - 0.05),
                            width=0.17, height=0.13, top_tube=0.050, seg_len=0.55, cap="both", studs=False, tile_seg=7)
        if corner_scale > 0.01:
            for sx in (1, -1):
                for sz in (1, -1):
                    cm = MB("cu")
                    eave_corner_up(cm, None, scale=1.0, detail=corner_detail)
                    pos = (cx + sx * rw / 2, base_y + eave_y + 0.015, z_wall + (eave_z if sz > 0 else -roof_back))
                    mb.add(cm, T(*pos) @ S(sx * corner_scale, corner_scale, sz * corner_scale))
        out["roof_w"] = rw
    return out


# =============================================================================
#  HOUSE A — 单层临水民居
# =============================================================================
def build_house_a(W=8.4, D=6.2, Hp=0.72, Hs=3.0, pitch=28.0, overhang=0.72, seed=3):
    """Single-storey waterside house: stone plinth, plaster panels, central 格子门, timber waterside deck with
    railings & 美人靠, tile roof with 4 upturned corners + 吻兽, plaque 枕河人家."""
    rng = random.Random(seed)
    mb = MB("House_A")
    # --- plinth & steps
    add_plinth(mb, W, D, Hp, out=0.14)
    y0 = Hp
    y_top = Hp + Hs
    eave_y = y_top + 0.34
    half_d = D / 2 + overhang
    roof_w = W + 1.10
    tw = math.tan(math.radians(pitch))
    ridge_y = eave_y + half_d * tw
    # --- walls
    add_panels(mb, W, D, y0, y_top, n_front=3, n_back=3, n_sides=2, variant=0)
    # gable fill
    add_gable_fill(mb, W, D, y_top, eave_y, ridge_y, pitch)
    # --- timber: corner posts, top plate, window sills
    add_corner_posts(mb, W, D, y0, eave_y + 0.04, r_bot=0.135, r_top=0.10, brass=True)
    add_belt(mb, W, D, y_top - 0.06, out=0.05, w=0.14, h=0.19, ext=0.26)
    # --- front facade: door + 2 lattice windows
    add_door(mb, "front", W, D, 0, y0 - 0.02, kind="lattice", glow=True, scale=0.94)
    add_window(mb, "front", W, D, -2.62, y0 + 0.74, kind="Hui", glow=False, scale=1.0)
    add_window(mb, "front", W, D, 2.62, y0 + 0.74, kind="Ice", glow=True, scale=1.0)
    # rainboards above the side windows
    for xx in (-2.62, 2.62):
        mb.add(rainboard_mb("rb", 1.86, 0.62), T(xx, y0 + 2.66, D / 2 + 0.14) @ RX(-4))
    # --- sides & back
    add_window(mb, "right", W, D, 0.0, y0 + 0.82, kind="Wan", glow=True, scale=1.0)
    add_window(mb, "left", W, D, 0.0, y0 + 0.82, kind="Haitang", glow=False, scale=1.0)
    for xx in (-2.1, 2.1):
        add_window(mb, "back", W, D, xx, y0 + 0.82, kind="Shutter" if xx < 0 else "Ice", glow=(xx > 0), scale=0.96)
    add_door(mb, "back", W, D, 0.0, y0, kind="board", glow=False, scale=0.85)
    # exposed tie beam ends & carved brackets under the eave (front)
    for xx in (-3.2, 3.2):
        mb.add(dougong_mb(), T(xx, y_top - 0.02, D / 2 + 0.10) @ S(0.62))
    # --- plaque + lanterns
    add_plaque(mb, "Zhenhe", 0.0, y_top - 0.40, D / 2 + 0.17, scale=0.86, tilt=-6.0)
    for xx in (-1.75, 1.75):
        add_lantern(mb, xx, eave_y - 0.10, D / 2 + overhang - 0.16, 0.95)
    # --- roof
    gable_roof(mb, 0, 0, roof_w, half_d, eave_y, pitch, detail=1, ridge=True, wenshou=True, wenshou_scale=0.74,
               ridge_ends=False, corners=True, corner_scale=0.86, corner_detail=1, hips=True, rafters=True, gable_barge=True)
    # --- waterside timber deck (临水挑台) at plinth level, projecting +Z
    deck_z0 = D / 2 + 0.10
    deck_z1 = D / 2 + 2.35
    deck_x = 2.55
    add_deck(mb, -deck_x, deck_x, deck_z0, deck_z1, Hp, piers=True)
    # railings on both sides of the deck + 美人靠 on the outer edge
    for sx in (-1, 1):
        x = sx * (deck_x - 0.07)
        # side railing (one 2.4m run scaled 0.86, facing outward along the side)
        r = railing_wood_mb("rw", 2.4)
        mb.add(r, T(x, Hp, D / 2 + 1.34) @ RY(90 * sx) @ S(0.86, 0.86, 0.86) @ T(0, 0, 0))
    add_meirenkao_run(mb, [-1.06, 1.06], D / 2 + 2.03, Hp, scale=0.94)
    # small stone steps from deck down to quay at front-left
    add_front_steps(mb, deck_z1 - 0.02, Hp, w=1.15, n=3, run=0.28, cx=2.0 - 1.2)
    # --- props: pots, vat, tray, warm spill of lantern light in the scene
    mb.add(flower_pot_mb(), T(-3.45, 0.0, deck_z1 + 0.42) @ S(0.95))
    mb.add(flower_pot_mb(), T(3.55, 0.0, deck_z1 + 0.42) @ S(0.95))
    mb.add(water_vat_mb(), T(W / 2 + 0.62, 0.0, D / 2 - 0.35))
    mb.add(bamboo_tray_mb(), T(-W / 2 - 0.26, 0.0, D / 2 - 0.55) @ RY(-26))
    meta = dict(zh="单层临水民居", style="single-storey waterside house", storeys=1, horns=4,
                body=dict(W=W, D=D, Hp=Hp, Hs=Hs), ridge_y=round(ridge_y, 2), total_h=round(max(ridge_y + 0.6, 9.0) if False else ridge_y + 0.55, 2),
                deck_depth=round(deck_z1 - D / 2, 2),
                signs=["枕河人家"], desc="粉墙黛瓦单层临水民居：三开间门面、格子门、木挑台+美人靠、四角起翘+吻兽、临水踏步。",
                note="临水挑台自 z=+D/2 外挑 2.35 m，台面 y=0.72；正面朝 +Z；总宽 %.1f m（含屋面出檐），主体 %.1f×%.1f m。" % (roof_w, W, D))
    return mb, meta


# =============================================================================
#  HOUSE B — 二层临水民居 (overhanging upper floor + balcony 美人靠)
# =============================================================================
def build_house_b(W=9.6, D=6.6, Hp=0.72, Hs1=2.95, Hs2=2.62, pitch=27.0, setback=0.90, seed=4):
    """Two-storey waterside house: recessed ground-floor arcade behind round columns, overhanging upper floor with
    balcony + 美人靠, tile roof with 4 upturned corners + 吻兽, plaque 枕河人家.  Lower front z = D/2 - setback."""
    mb = MB("House_B")
    y1 = Hp + Hs1
    belt_y = y1
    y2 = y1 + 0.26 + Hs2
    eave_y = y2 + 0.34
    overhang = 0.86
    half_d = D / 2 + overhang
    roof_w = W + 1.10
    tw = math.tan(math.radians(pitch))
    ridge_y = eave_y + half_d * tw
    # --- full footprint plinth
    add_plinth(mb, W, D, Hp, out=0.14)
    # --- lower storey box: recessed at the front by `setback`, same sides/back
    D1 = D - setback
    # build as a local block then translate so its back is at -D/2 and front at D/2 - setback
    low = MB("low")
    add_panels(low, W, D1, Hp, y1, n_front=3, n_back=3, n_sides=2, variant=1)
    # lower front: two lattice doors + side windows (glow: one door & one window)
    add_door(low, "front", W, D1, -1.15, Hp - 0.02, kind="lattice", glow=True, scale=0.92)
    add_door(low, "front", W, D1, 1.15, Hp - 0.02, kind="lattice", glow=False, scale=0.92)
    add_window(low, "front", W, D1, -3.30, Hp + 0.72, kind="Hui", glow=False, scale=0.95)
    add_window(low, "front", W, D1, 3.30, Hp + 0.72, kind="Ice", glow=True, scale=0.95)
    # back of lower storey + side windows
    add_door(low, "back", W, D1, 0.0, Hp, kind="board", glow=False, scale=0.85)
    for xx in (-2.5, 2.5):
        add_window(low, "back", W, D1, xx, Hp + 0.80, kind="Shutter", glow=False, scale=0.92)
    add_window(low, "right", W, D1, 0.0, Hp + 0.80, kind="Wan", glow=True, scale=0.95)
    add_window(low, "left", W, D1, 0.0, Hp + 0.80, kind="Haitang", glow=False, scale=0.95)
    mb.add(low, T(0, 0, -setback / 2))
    # --- support posts at the arcade line (z = D/2 + 0.40), carrying a beam & the overhanging upper floor
    col_z = D / 2 + 0.38
    for px in (-W / 2 + 0.28, -W / 6, W / 6, W / 2 - 0.28):
        add_box_local(mb, None, px - 0.20, px + 0.20, 0.0, 0.16, col_z - 0.20, col_z + 0.20, "M_Stone", uvscale=1.6)
        add_lathe(mb, [(0.15, 0.16), (0.17, 0.20), (0.155, 0.26)], px, col_z, "M_Stone", seg=12, smooth=True, close_bottom=False, close_top=False)
        add_cylinder(mb, (px, 0.24, col_z), (px, y1 + 0.08, col_z), 0.115, 0.095, "M_Wood", seg=14, cap0=False, cap1=True, smooth=True)
        add_lathe(mb, [(0.09, y1 - 0.34), (0.125, y1 - 0.29), (0.125, y1 - 0.23), (0.09, y1 - 0.18)], px, col_z, "M_WoodFlat", seg=12, smooth=True, close_bottom=False, close_top=False)
        # curved bracket from column to the floor beam
        sweep_path(mb, [(px, y1 - 0.55, col_z + 0.035), (px, y1 - 0.34, col_z + 0.18), (px, y1 - 0.14, col_z + 0.38), (px, y1 + 0.03, col_z + 0.55)],
                   0.05, 0.06, "M_Wood", up_hint=(0, 1, 0), n=8, smooth=True, hw_end=0.042, hh_end=0.055)
    # arcade tie beam along the posts + a carved beam under the overhang
    add_beam(mb, (-W / 2 - 0.12, y1 + 0.08, col_z), (W / 2 + 0.12, y1 + 0.08, col_z), 0.18, 0.25, "M_Wood", up_hint=(0, 1, 0), chamfer=0.026)
    add_beam(mb, (-W / 2 - 0.05, y1 - 0.10, col_z), (W / 2 + 0.05, y1 - 0.10, col_z), 0.11, 0.13, "M_Wood", up_hint=(0, 1, 0), chamfer=0.018)
    # carved 雀替 blocks at the posts
    for px in (-W / 2 + 0.28, -W / 6, W / 6, W / 2 - 0.28):
        for sx in (-1, 1):
            add_box_local(mb, None, px + sx * 0.10, px + sx * 0.42, y1 - 0.28, y1 - 0.05, col_z - 0.045, col_z + 0.045, "M_WoodFlat", None)
            add_ellipsoid(mb, (px + sx * 0.36, y1 - 0.18, col_z + 0.05), (0.055, 0.055, 0.022), "M_Brass", seg=8, rings=4)
    # --- upper storey box
    up = MB("up")
    add_panels(up, W, D, y1 + 0.26, y2, n_front=4, n_back=3, n_sides=2, variant=0)
    add_corner_posts(up, W, D, y1 + 0.26, eave_y + 0.04, r_bot=0.125, r_top=0.095, base=False, brass=True)
    add_belt(up, W, D, y1 + 0.24, out=0.03, w=0.15, h=0.22, ext=0.30, corners=True)
    mb.add(up)
    # --- balcony deck (挑台) over the arcade, at y = y1 + 0.26
    bal_y = y1 + 0.26
    bal_z0 = D / 2 - 0.02
    bal_z1 = col_z + 0.28
    # deck slab: planks along X
    add_box_local(mb, None, -W / 2 - 0.16, W / 2 + 0.16, bal_y - 0.10, bal_y, bal_z0, bal_z1, "M_Plank", uvscale=0.9)
    add_beam(mb, (-W / 2 - 0.18, bal_y - 0.075, bal_z1), (W / 2 + 0.18, bal_y - 0.075, bal_z1), 0.085, 0.18, "M_Wood", up_hint=(0, 1, 0), chamfer=0.016)
    # support brackets from the arcade beam to the balcony edge
    for px in (-W / 2 + 0.28, -W / 6, W / 6, W / 2 - 0.28):
        sweep_path(mb, [(px, y1 + 0.55, col_z - 0.0), (px, y1 + 0.72, col_z + 0.18), (px, y1 + 0.86, col_z + 0.34), (px, y1 + 0.98, col_z + 0.40)],
                   0.045, 0.055, "M_Wood", up_hint=(0, 1, 0), n=8, smooth=True, hw_end=0.04, hh_end=0.05)
    # --- upper facade: door onto balcony + 2 lattice windows
    add_door(mb, "front", W, D, 0.0, y1 + 0.32, kind="lattice", glow=True, scale=0.92)
    add_window(mb, "front", W, D, -2.85, y1 + 0.70, kind="Haitang", glow=False, scale=0.98)
    add_window(mb, "front", W, D, 2.85, y1 + 0.70, kind="Wan", glow=True, scale=0.98)
    # balcony 美人靠 along the outer edge (facing the canal) + side balustrades
    add_meirenkao_run(mb, [-2.25, 0.0, 2.25], bal_z1 - 0.20, bal_y, scale=0.95)
    for sx in (-1, 1):
        x = sx * (W / 2 - 0.07)
        r = railing_wood_mb("rw", 2.4)
        mb.add(r, T(x, bal_y, bal_z1 - 0.28) @ RY(90 * sx) @ S(0.44, 0.85, 0.85))
    # --- back & side windows upper
    for xx in (-2.6, 0.0, 2.6):
        add_window(mb, "back", W, D, xx, y1 + 0.95, kind=("Wan" if xx == 0 else "Shutter"), glow=(xx == 0), scale=0.92)
    add_window(mb, "right", W, D, 0.0, y1 + 0.95, kind="Ice", glow=False, scale=0.92)
    add_window(mb, "left", W, D, 0.0, y1 + 0.95, kind="Hui", glow=True, scale=0.92)
    # --- plaque & lanterns under the upper eave
    add_plaque(mb, "Zhenhe", 0.0, y2 - 0.44, D / 2 + 0.15, scale=0.78, tilt=-6.0)
    for xx in (-1.95, 1.95):
        add_lantern(mb, xx, eave_y - 0.10, D / 2 + overhang - 0.16, 0.95)
    for xx in (-4.25, 4.25):
        add_lantern(mb, xx, y1 + 0.02, col_z + 0.10, 0.72)
    # --- roof
    gable_roof(mb, 0, 0, roof_w, half_d, eave_y, pitch, detail=1, ridge=True, wenshou=True, wenshou_scale=0.74,
               ridge_ends=False, corners=True, corner_scale=0.86, corner_detail=1, hips=True, rafters=True, gable_barge=True)
    # --- steps to the raised ground floor under the arcade (front-left & centre)
    add_front_steps(mb, D / 2 - setback + 0.14, Hp, w=2.0, n=3, run=0.30, cx=0.0)
    # --- props on the quay
    mb.add(flower_pot_mb(), T(-1.72, 0.0, D / 2 + 0.78) @ S(0.95))
    mb.add(flower_pot_mb(), T(1.72, 0.0, D / 2 + 0.78) @ S(0.95))
    mb.add(water_vat_mb(), T(-W / 2 - 0.82, 0.0, D / 2 - 0.30))
    mb.add(bamboo_tray_mb(), T(W / 2 + 0.30, 0.0, D / 2 - 0.80) @ RY(20))
    meta = dict(zh="二层临水民居", style="two-storey waterside house with overhanging balcony", storeys=2, horns=4,
                body=dict(W=W, D=D, Hp=Hp, Hs1=Hs1, Hs2=Hs2), ridge_y=round(ridge_y, 2), total_h=round(ridge_y + 0.9, 2),
                balcony_depth=round(bal_z1 - D / 2, 2),
                signs=["枕河人家"], desc="二层临水民居：底层退廊+圆柱、二层挑台悬挑、美人靠沿河布置、四角飞檐与吻兽。",
                note="底层前墙退进 %.2f m 形成檐廊；二层挑台外挑 %.2f m；上层墙在 z=+D/2；正面朝 +Z。" % (setback, bal_z1 - D / 2))
    return mb, meta


# =============================================================================
#  HOUSE C — 商住两用带廊棚
# =============================================================================
def build_house_c(W=10.4, D=6.8, Hp=0.72, Hs1=2.95, Hs2=2.55, pitch=26.5, seed=5):
    """Shop-house with a full-width 3-bay 廊棚 (tiled lean-to arcade on a raised stone veranda), lattice shopfront,
    wine plaque + flag, upper storey windows & 4+4 upturned corners."""
    mb = MB("House_C")
    aw_base = Hp
    veranda_z1 = D / 2 + 2.42
    y1 = Hp + Hs1
    y2 = y1 + 0.26 + Hs2
    eave_y = y2 + 0.34
    overhang = 0.72
    half_d = D / 2 + overhang
    roof_w = W + 1.10
    tw = math.tan(math.radians(pitch))
    ridge_y = eave_y + half_d * tw
    # --- plinth + raised veranda platform (stone) extending under the arcade
    add_plinth(mb, W, D, Hp, out=0.14)
    add_box_local(mb, None, -W / 2 - 0.22, W / 2 + 0.22, 0.0, Hp - 0.035, D / 2 - 0.1, veranda_z1, "M_Stone", uvscale=0.72)
    add_box_local(mb, None, -W / 2 - 0.27, W / 2 + 0.27, Hp - 0.07, Hp, D / 2 - 0.1, veranda_z1 + 0.05, "M_Stone", uvscale=0.8)
    add_box_local(mb, None, -W / 2 - 0.24, W / 2 + 0.24, 0.0, 0.16, D / 2 - 0.1, veranda_z1 + 0.02, "M_StoneWet", uvscale=0.72)
    # --- main walls (2 storeys)
    add_panels(mb, W, D, Hp, y1, n_front=4, n_back=3, n_sides=2, variant=0)
    add_panels(mb, W, D, y1 + 0.26, y2, n_front=4, n_back=3, n_sides=2, variant=1)
    add_gable_fill(mb, W, D, y2, eave_y, ridge_y, pitch)
    add_corner_posts(mb, W, D, Hp, eave_y + 0.04, r_bot=0.14, r_top=0.095, brass=True)
    add_belt(mb, W, D, y1 + 0.22, out=0.05, w=0.15, h=0.24, ext=0.30)
    add_belt(mb, W, D, y1 - 0.04, out=0.045, w=0.13, h=0.18, ext=0.26)
    # --- shopfront ground floor: 3 lattice doors (glow middle), 2 flanking windows
    add_door(mb, "front", W, D, -1.62, Hp - 0.02, kind="lattice", glow=False, scale=0.94)
    add_door(mb, "front", W, D, 0.0, Hp - 0.02, kind="lattice", glow=True, scale=0.94)
    add_door(mb, "front", W, D, 1.62, Hp - 0.02, kind="lattice", glow=True, scale=0.94)
    add_window(mb, "front", W, D, -3.72, Hp + 0.72, kind="Hui", glow=False, scale=0.95)
    add_window(mb, "front", W, D, 3.72, Hp + 0.72, kind="Haitang", glow=True, scale=0.95)
    # --- upper storey windows + small balcony? (plaque sits on the upper fascia)
    add_window(mb, "front", W, D, -3.15, y1 + 0.78, kind="Hui", glow=False, scale=0.98)
    add_window(mb, "front", W, D, 0.0, y1 + 0.78, kind="Wan", glow=True, scale=0.98)
    add_window(mb, "front", W, D, 3.15, y1 + 0.78, kind="Hui", glow=False, scale=0.98)
    # back & sides
    add_door(mb, "back", W, D, 2.8, Hp, kind="board", glow=False, scale=0.9)
    add_window(mb, "back", W, D, -2.9, Hp + 0.80, kind="Shutter", glow=False, scale=0.92)
    add_window(mb, "back", W, D, 0.0, Hp + 0.80, kind="Ice", glow=False, scale=0.92)
    for yb, kk in ((Hp + 0.84, "Wan"), (y1 + 0.86, "Shutter")):
        add_window(mb, "right", W, D, -1.25, yb, kind=kk, glow=(kk != "Shutter"), scale=0.90)
        add_window(mb, "right", W, D, 1.25, yb, kind="Hui", glow=False, scale=0.90)
        add_window(mb, "left", W, D, -1.25, yb, kind="Ice", glow=False, scale=0.90)
        add_window(mb, "left", W, D, 1.25, yb, kind="Shutter", glow=False, scale=0.90)
    # --- 廊棚: 3 bays (3.0 m each) on the raised veranda, base at Hp
    c = add_arcade(mb, 0.0, D / 2, width=9.9, bays=3, base_y=aw_base, eave_y=2.50, eave_z=2.18, post_z=2.10, pitch=12.8,
                   roof=True, corner_scale=0.68, detail=2, corner_detail=1, roof_extra=0.34)
    # steps from quay up onto the veranda at the two ends and the centre
    add_front_steps(mb, veranda_z1 - 0.02, Hp, w=2.6, n=3, run=0.28, cx=0.0)
    add_front_steps(mb, veranda_z1 - 0.02, Hp, w=1.4, n=3, run=0.28, cx=-4.25)
    add_front_steps(mb, veranda_z1 - 0.02, Hp, w=1.4, n=3, run=0.28, cx=4.25)
    # --- plaque on the upper-storey front beam (between floors), hanging right above the arcade roof
    add_plaque(mb, "Wine", 0.15, y1 + 0.02, D / 2 + 0.17, scale=0.86, tilt=-6.0)
    # --- lanterns along the arcade eave (in front of the posts), flags
    for px in (-3.3, 0.0, 3.3):
        add_lantern(mb, px, aw_base + 2.38, D / 2 + 2.02, 0.78)
    for xx in (-4.62, 4.62):
        add_lantern(mb, xx, eave_y - 0.10, D / 2 + overhang - 0.16, 0.92)
    # wine flag hanging from a bracket pole at the right-hand arcade post
    add_beam(mb, (3.72, aw_base + 3.08, D / 2 + 2.08), (4.78, aw_base + 3.14, D / 2 + 2.22), 0.055, 0.06, "M_Wood", up_hint=(0, 1, 0), chamfer=0.012)
    mb.add(flag_mb("Wine"), T(4.42, aw_base + 3.04, D / 2 + 2.18) @ RY(-8))
    add_beam(mb, (-4.75, aw_base + 3.02, D / 2 + 2.06), (-3.75, aw_base + 3.06, D / 2 + 2.10), 0.05, 0.055, "M_Wood", up_hint=(0, 1, 0), chamfer=0.012)
    add_lantern(mb, -4.30, aw_base + 3.00, D / 2 + 2.10, 0.7)
    # --- roof
    gable_roof(mb, 0, 0, roof_w, half_d, eave_y, pitch, detail=2, ridge=True, wenshou=True, wenshou_scale=0.72,
               ridge_ends=False, corners=True, corner_scale=0.84, corner_detail=1, hips=True, rafters=True, gable_barge=True)
    # --- props
    mb.add(flower_pot_mb(), T(-4.72, 0.0, veranda_z1 + 0.34) @ S(1.0))
    mb.add(flower_pot_mb(), T(4.72, 0.0, veranda_z1 + 0.34) @ S(1.0))
    mb.add(water_vat_mb(), T(-W / 2 - 0.80, 0.0, D / 2 - 0.20))
    mb.add(bamboo_tray_mb(), T(W / 2 + 0.28, 0.0, D / 2 - 0.85) @ RY(22))
    meta = dict(zh="商住两用带廊棚", style="shop-house with full-width covered arcade (廊棚)", storeys=2, horns=8,
                body=dict(W=W, D=D, Hp=Hp, Hs1=Hs1, Hs2=Hs2), ridge_y=round(ridge_y, 2), total_h=round(ridge_y + 0.9, 2),
                veranda_depth=round(veranda_z1 - D / 2, 2),
                signs=["柳浪酒家", "酒旗"],
                desc="商住两用楼：一层三开格子门面、抬高石廊台+三开间瓦顶廊棚（4 翘角）、二层花格窗、主屋顶 4 翘角+吻兽、酒旗灯笼。",
                note="廊棚台面 y=0.72，外挑至 z=D/2+2.42；廊棚瓦顶檐口 y=3.22；正面 +Z；全宽 %.1f m（含出檐）。" % roof_w)
    return mb, meta


# =============================================================================
#  garden wall helper (used in House_D courtyard)
# =============================================================================
def garden_wall_mb(length=4.0, thick=0.30, h=2.95, base_h=0.34, tip_left=True, tip_right=True, uvflip=False, cap=True):
    """Free-standing plaster garden wall, local X centred, z thickness centred, y 0..h (+coping)."""
    mb = MB("gw")
    add_box_local(mb, None, -length / 2, length / 2, 0.0, h, -thick / 2, thick / 2, "M_Plaster", uvscale=0.55)
    for sgn, side in ((1, "front"), (-1, "back")):
        z = sgn * (thick / 2 + 0.004)
        # full plaster texture across the wall face, rain streaks from the top
        pts = [(-length / 2, base_h, z), (length / 2, base_h, z), (length / 2, h - 0.04, z), (-length / 2, h - 0.04, z)] if sgn > 0 else \
              [(length / 2, base_h, z), (-length / 2, base_h, z), (-length / 2, h - 0.04, z), (length / 2, h - 0.04, z)]
        uv = [(0.12, 0.0), (0.88, 0.0), (0.88, 1.0), (0.12, 1.0)] if not uvflip else [(0.88, 0.0), (0.12, 0.0), (0.12, 1.0), (0.88, 1.0)]
        mb.poly(pts, "M_Plaster", uv)
    # stone base, cap
    add_beam(mb, (-length / 2 - 0.02, base_h / 2, 0), (length / 2 + 0.02, base_h / 2, 0), thick + 0.10, base_h, "M_Stone", up_hint=(0, 1, 0), chamfer=0.025, uvmode="unit")
    add_box_local(mb, None, -length / 2 - 0.015, length / 2 + 0.015, base_h, base_h + 0.07, -thick / 2 - 0.06, thick / 2 + 0.06, "M_Stone", uvscale=0.9)
    if cap:
        _coping_roof(mb, -length / 2 - 0.05, length / 2 + 0.05, h, 0.0, thick / 2 + 0.17, ridge_h=0.13, tip_left=tip_left, tip_right=tip_right)
    return mb


# =============================================================================
#  HOUSE D — 白墙黛瓦 · 马头墙大宅 (courtyard + gatehouse + two-storey hall with 走马楼)
# =============================================================================
def build_house_d(W=10.6, D=8.1, Hp=0.72, Hs1=2.85, Hs2=2.45, pitch=28.0, seed=6):
    """Walled courtyard mansion: front garden wall + gatehouse roof (4 upturned corners), stone lions & drums,
    two-storey main hall with stepped 马头墙 on both gables, 走马楼 balcony with 美人靠."""
    hall_D = 5.4
    hall_cz = -1.35           # hall spans z = -4.05 .. +1.35
    wall_z = 4.05             # courtyard front wall plane
    y1 = Hp + Hs1             # 3.57
    y2 = y1 + 0.26 + Hs2      # 6.28
    eave_y = y2 + 0.32        # 6.60
    overhang = 0.70
    half_d = hall_D / 2 + overhang
    tw = math.tan(math.radians(pitch))
    ridge_y = eave_y + half_d * tw
    roof_w = W - 0.32
    mb = MB("House_D")
    # ---------- courtyard paving + hall plinth
    add_box_local(mb, None, -W / 2 - 0.05, W / 2 + 0.05, 0.0, 0.08, 1.30, wall_z, "M_Stone", uvscale=0.75)
    add_plinth(mb, W, hall_D, Hp, out=0.12, cz=hall_cz)
    # ---------- main hall (built local, then shifted)
    hall = MB("hall")
    add_panels(hall, W, hall_D, Hp, y1, n_front=4, n_back=3, n_sides=0, variant=0, faces=("front", "back"))
    add_panels(hall, W, hall_D, y1 + 0.26, y2, n_front=4, n_back=3, n_sides=0, variant=1, faces=("front", "back"))
    add_gable_fill(hall, W, hall_D, y2, eave_y, ridge_y, pitch)
    add_belt(hall, W, hall_D, y1 + 0.21, out=0.05, w=0.15, h=0.24, ext=0.16, corners=False)
    add_belt(hall, W, hall_D, y1 - 0.05, out=0.045, w=0.13, h=0.18, ext=0.14, corners=False)
    # facade (facing courtyard): central door, flanks windows; upper windows + balcony
    add_door(hall, "front", W, hall_D, 0.0, Hp - 0.02, kind="lattice", glow=True, scale=0.88)
    add_window(hall, "front", W, hall_D, -3.35, Hp + 0.82, kind="Hui", glow=False, scale=0.92)
    add_window(hall, "front", W, hall_D, 3.35, Hp + 0.82, kind="Ice", glow=True, scale=0.92)
    # upper floor: one generous central Haitang window opening onto the balcony (side bays stay plain for the 80k budget)
    add_window(hall, "front", W, hall_D, 0.0, y1 + 0.92, kind="Haitang", glow=True, scale=1.04)
    # back: door only (rear facade is not seen from the canal; economy for the 80k budget)
    add_door(hall, "back", W, hall_D, 0.0, Hp, kind="board", glow=False, scale=0.9)
    add_plaque(hall, "Zhenhe", 0.0, 3.16, hall_D / 2 + 0.17, scale=0.72, tilt=-6.0)
    # 走马楼 balcony on the upper floor (overlooking the courtyard)
    bal_y = y1 + 0.26
    add_box_local(hall, None, -4.45, 4.45, bal_y - 0.085, bal_y, hall_D / 2 - 0.01, hall_D / 2 + 0.62, "M_Plank", uvscale=0.9)
    add_beam(hall, (-4.52, bal_y - 0.065, hall_D / 2 + 0.62), (4.52, bal_y - 0.065, hall_D / 2 + 0.62), 0.075, 0.16, "M_Wood", up_hint=(0, 1, 0), chamfer=0.014)
    for xx in (-4.35, -1.45, 1.45, 4.35):
        sweep_path(hall, [(xx, bal_y - 0.55, hall_D / 2 + 0.04), (xx, bal_y - 0.40, hall_D / 2 + 0.22), (xx, bal_y - 0.24, hall_D / 2 + 0.42), (xx, bal_y - 0.10, hall_D / 2 + 0.56)],
                   0.05, 0.06, "M_Wood", up_hint=(0, 1, 0), n=8, smooth=True, hw_end=0.04, hh_end=0.05)
    add_meirenkao_run(hall, [-2.20, 0.0, 2.20], hall_D / 2 + 0.52, bal_y, scale=0.90)
    for sx in (-1, 1):
        r = railing_wood_mb("rw", 2.4)
        hall.add(r, T(sx * 4.42, bal_y, hall_D / 2 + 0.30) @ RY(90 * sx) @ S(0.25, 0.80, 0.80))
    # lanterns under the eave
    for xx in (-4.55, 4.55):
        add_lantern(hall, xx, eave_y - 0.12, hall_D / 2 + overhang - 0.12, 0.86)
    # roof: no corner horns at the gables (the 马头墙 rises past them), wenshou at ridge ends
    gable_roof(hall, 0, 0, roof_w, half_d, eave_y, pitch, detail=3, ridge=True, wenshou=True, wenshou_scale=0.84,
               ridge_ends=False, corners=False, corner_scale=0.0, hips=False, rafters=True, gable_barge=False)
    mb.add(hall, T(0, 0, hall_cz))
    # ---------- 马头墙 on both gables (two mirrored half-walls per side, 3 steps each = 6-step silhouette)
    halfL = hall_D / 2 + 0.13
    sx_s = halfL / 1.6
    hs = [6.32, 7.38, 8.58]
    for sx in (-1, 1):
        for half in ("front", "back"):
            piece = matou_wall_mb("mt", 3.2, 0.30, steps=[(-1.6, -0.95, hs[0]), (-0.95, 0.05, hs[1]), (0.05, 1.6, hs[2])], lite=True)
            if half == "front":
                org = (sx * W / 2, 0.0, hall_cz - halfL); X = (0, 0, sx_s)
            else:
                org = (sx * W / 2, 0.0, hall_cz + halfL); X = (0, 0, -sx_s)
            mb.add(piece, basis(org, X, (0, 1, 0), (sx, 0, 0)))
    # ---------- courtyard side walls (z 1.47 .. 4.05) at x=±W/2
    side_len = wall_z - (hall_cz + halfL) - 0.05
    for sx in (-1, 1):
        gw = garden_wall_mb(side_len, 0.30, 2.85, tip_left=False, tip_right=True)
        z0 = hall_cz + halfL + 0.02
        org = (sx * W / 2, 0.0, z0 + side_len / 2)
        M = basis(org, (0, 0, 1), (0, 1, 0), (sx, 0, 0))
        mb.add(gw, M)
    # ---------- front courtyard wall, split around the gate opening (x ±1.20)
    gate_half = 1.20
    seg_len = W / 2 - gate_half
    seg_c = gate_half + seg_len / 2
    for sx, tip_out in ((-1, True), (1, False)):
        gw = garden_wall_mb(seg_len, 0.30, 2.95, tip_left=tip_out, tip_right=not tip_out, uvflip=(sx > 0))
        mb.add(gw, T(sx * seg_c, 0.0, wall_z))
    # applied 漏窗 on both wall sections: Hui lattice + a plain timber border (lite frame keeps House_D inside 80k)
    for xx in (-3.35, 3.35):
        M = T(xx, 1.00, wall_z + 0.152) @ S(0.84)
        mb.add(window_lattice_mb("Hui", "wl", glow=False), M @ T(0, 0.16, 0.012))
        for (bx0, bx1, by0, by1) in ((-0.68, 0.68, 0.105, 0.155), (-0.68, 0.68, 1.235, 1.285), (-0.705, -0.655, 0.105, 1.285), (0.655, 0.705, 0.105, 1.285)):
            add_box_local(mb, None, xx + bx0, xx + bx1, 1.00 + by0, 1.00 + by1, wall_z + 0.148, wall_z + 0.196, "M_WoodFlat", uvscale=1.0)
    # gate piers, lintel, stone steps, plaque, gatehouse roof
    for sx in (-1, 1):
        add_box_local(mb, None, sx * 1.07 - 0.14, sx * 1.07 + 0.14, 0.22, 3.02, wall_z - 0.24, wall_z + 0.24, "M_Stone", uvscale=0.9)
        add_box_local(mb, None, sx * 1.07 - 0.18, sx * 1.07 + 0.18, 2.94, 3.10, wall_z - 0.28, wall_z + 0.28, "M_Stone", uvscale=0.9)
        add_box_local(mb, None, sx * 1.07 - 0.19, sx * 1.07 + 0.19, 0.22, 0.46, wall_z - 0.30, wall_z + 0.30, "M_Stone", uvscale=0.9)
    add_box_local(mb, None, -1.42, 1.42, 3.02, 3.22, wall_z - 0.25, wall_z + 0.25, "M_Stone", uvscale=0.9)
    # plaster infill above the lintel, behind the plaque
    for sg in (1, -1):
        z = wall_z + sg * 0.155
        pts = [(-1.28, 3.20, z), (1.28, 3.20, z), (1.28, 4.44, z), (-1.28, 4.44, z)]
        uv = [(0.25, 0.0), (0.75, 0.0), (0.75, 1.0), (0.25, 1.0)]
        if sg < 0:
            pts = [(1.28, 3.20, z), (-1.28, 3.20, z), (-1.28, 4.44, z), (1.28, 4.44, z)]
            uv = [(0.75, 0.0), (0.25, 0.0), (0.25, 1.0), (0.75, 1.0)]
        mb.poly(pts, "M_Plaster", uv)
    # gate door: stone threshold, frame + closed board door
    add_box_local(mb, None, -1.55, 1.55, 0.0, 0.22, wall_z - 0.30, wall_z + 0.58, "M_Stone", uvscale=1.0)
    add_box_local(mb, None, -1.75, 1.75, 0.0, 0.11, wall_z + 0.58, wall_z + 1.02, "M_Stone", uvscale=1.0)
    # gate door: distribute placed at the gate plane z=wall_z-0.02 (face_matrix with W=D=0 gives origin z=out)
    add_door(mb, "front", 0.0, 0.0, 0.0, 0.23, kind="board", glow=False, scale=0.985, out=wall_z - 0.02)
    # gatehouse roof: 4 upturned corners + wenshou, centred above the gate
    gz = wall_z + 0.06
    gh = gable_roof(mb, 0, gz, 4.5, 1.30, 3.72, 25.0, detail=3, module=0.46, ridge=True, wenshou=True, wenshou_scale=0.54,
                    ridge_ends=False, corners=True, corner_scale=0.60, corner_detail=1, hips=True, rafters=True, gable_barge=True)
    add_plaque(mb, "Zhenhe", 0.0, 3.30, wall_z + 0.30, scale=0.82, tilt=-6.0)
    # lanterns under the gatehouse eave
    for sx in (-1, 1):
        add_cylinder(mb, (sx * 1.58, 3.68, wall_z + 1.02), (sx * 1.58, 3.56, wall_z + 1.02), 0.012, 0.012, "M_Brass", seg=5, smooth=True)
        add_lantern(mb, sx * 1.58, 3.56, wall_z + 1.02, 0.80)
    # stone lions, drums, flower pots inside the courtyard
    for sx in (-1, 1):
        mb.add(stone_lion_mb(), T(sx * 2.12, 0.0, wall_z + 1.02) @ S(0.86) @ S(sx, 1, 1))
    mb.add(flower_pot_mb(), T(-3.8, 0.08, 2.35) @ S(1.0))
    mb.add(water_vat_mb(), T(-4.1, 0.08, 1.55))
    mb.add(bamboo_tray_mb(), T(4.3, 0.08, 1.62) @ RY(-24) @ S(0.88))
    meta = dict(zh="白墙黛瓦·马头墙大宅", style="walled courtyard mansion with stepped 马头墙 and gatehouse", storeys=2, horns=4,
                body=dict(W=W, D=D, hall_D=hall_D, Hp=Hp, Hs1=Hs1, Hs2=Hs2), ridge_y=round(ridge_y, 2), total_h=round(hs[2] + 0.42, 2),
                signs=["枕河人家"],
                desc="白墙黛瓦马头墙大宅：前院粉墙+门楼（4 翘角/2 吻兽）+石狮，二层正厅两山六级马头墙、走马楼+美人靠、出檐椽与瓦当。",
                note="正厅 W=10.6×D=5.4 m，位于 z=−4.05..+1.35；前院进深约 2.7 m，院墙/门楼在 z=+4.05；总进深 8.3 m。马头墙最高约 9.0 m。")
    return mb, meta


# =============================================================================
#  TEA HOUSE — 枕河茶肆 (two-storey, 外挑廊棚 + 悬挑露台 + 美人靠, 茶旗)
# =============================================================================
def build_teahouse(W=10.2, D=7.0, Hp=0.72, Hs1=2.85, Hs2=2.85, pitch=25.5, seed=7):
    mb = MB("TeaHouse")
    y1 = Hp + Hs1               # 3.57
    bal_y = y1 + 0.26           # 3.83
    y2 = bal_y + Hs2            # 6.68
    eave_y = y2 + 0.32          # 7.00
    overhang = 0.76
    half_d = D / 2 + overhang   # 4.26
    tw = math.tan(math.radians(pitch))
    ridge_y = eave_y + half_d * tw
    roof_w = W + 1.10
    veranda_z1 = D / 2 + 2.46
    # plinth + raised veranda
    add_plinth(mb, W, D, Hp, out=0.14)
    add_box_local(mb, None, -W / 2 - 0.22, W / 2 + 0.22, 0.0, Hp - 0.035, D / 2 - 0.1, veranda_z1, "M_Stone", uvscale=0.72)
    add_box_local(mb, None, -W / 2 - 0.27, W / 2 + 0.27, Hp - 0.07, Hp, D / 2 - 0.1, veranda_z1 + 0.05, "M_Stone", uvscale=0.8)
    add_box_local(mb, None, -W / 2 - 0.24, W / 2 + 0.24, 0.0, 0.16, D / 2 - 0.1, veranda_z1 + 0.02, "M_StoneWet", uvscale=0.72)
    # walls
    add_panels(mb, W, D, Hp, y1, n_front=4, n_back=3, n_sides=2, variant=1)
    add_panels(mb, W, D, bal_y, y2, n_front=4, n_back=3, n_sides=2, variant=0)
    add_gable_fill(mb, W, D, y2, eave_y, ridge_y, pitch)
    # ground shopfront: 3 lattice doors + 2 windows
    add_door(mb, "front", W, D, -1.62, Hp - 0.02, kind="lattice", glow=False, scale=0.94)
    add_door(mb, "front", W, D, 0.0, Hp - 0.02, kind="lattice", glow=True, scale=0.94)
    add_door(mb, "front", W, D, 1.62, Hp - 0.02, kind="lattice", glow=True, scale=0.94)
    add_window(mb, "front", W, D, -3.72, Hp + 0.72, kind="Hui", glow=False, scale=0.95)
    add_window(mb, "front", W, D, 3.72, Hp + 0.72, kind="Ice", glow=False, scale=0.95)
    # upper facade: balcony door + 2 windows
    add_door(mb, "front", W, D, 0.0, bal_y + 0.03, kind="lattice", glow=True, scale=0.92)
    add_window(mb, "front", W, D, -2.95, bal_y + 0.78, kind="Haitang", glow=False, scale=1.0)
    add_window(mb, "front", W, D, 2.95, bal_y + 0.78, kind="Wan", glow=True, scale=1.0)
    # back & sides
    add_door(mb, "back", W, D, 2.9, Hp, kind="board", glow=False, scale=0.9)
    for xx in (-3.0, 0.0):
        add_window(mb, "back", W, D, xx, Hp + 0.80, kind="Shutter", glow=False, scale=0.92)
        add_window(mb, "back", W, D, xx, bal_y + 0.90, kind="Ice", glow=(xx == 0.0), scale=0.92)
    for sg in (-1, 1):
        face = "right" if sg > 0 else "left"
        add_window(mb, face, W, D, 0.0, bal_y + 0.88, kind="Wan" if sg > 0 else "Haitang", glow=False, scale=0.92)
    # --- arcade (廊棚) with posts extended up to carry the cantilevered terrace
    add_arcade(mb, 0.0, D / 2, width=9.9, bays=3, base_y=Hp, eave_y=2.50, eave_z=2.18, post_z=2.18, pitch=12.8,
               roof=True, corner_scale=0.68, detail=2, corner_detail=1, roof_extra=0.34, post_top=bal_y + 0.03)
    # --- cantilevered balcony deck (over the water / veranda), 2.44 m deep
    bz1 = D / 2 + 2.42
    add_box_local(mb, None, -W / 2 - 0.16, W / 2 + 0.16, bal_y - 0.095, bal_y, D / 2 - 0.02, bz1, "M_Plank", uvscale=0.9)
    add_beam(mb, (-W / 2 - 0.18, bal_y - 0.075, bz1), (W / 2 + 0.18, bal_y - 0.075, bz1), 0.085, 0.18, "M_Wood", up_hint=(0, 1, 0), chamfer=0.016)
    for px in (-4.95, -1.65, 1.65, 4.95):
        add_beam(mb, (px, bal_y - 0.17, D / 2 + 0.12), (px, bal_y - 0.17, bz1 - 0.02), 0.11, 0.15, "M_Wood", up_hint=(0, 1, 0), chamfer=0.018)
        sweep_path(mb, [(px, bal_y - 0.72, D / 2 + 0.05), (px, bal_y - 0.52, D / 2 + 0.34), (px, bal_y - 0.32, D / 2 + 0.66), (px, bal_y - 0.16, D / 2 + 0.9)],
                   0.05, 0.06, "M_Wood", up_hint=(0, 1, 0), n=8, smooth=True, hw_end=0.042, hh_end=0.05)
    # 美人靠 along the balcony edge + side railings
    add_meirenkao_run(mb, [-2.25, 0.0, 2.25], bz1 - 0.24, bal_y, scale=0.95)
    for sx in (-1, 1):
        r = railing_wood_mb("rw", 2.4)
        mb.add(r, T(sx * (W / 2 - 0.06), bal_y, bz1 - 0.68) @ RY(90 * sx) @ S(0.62, 0.86, 0.86))
    # --- plaque on the upper fascia, tea flag, lanterns
    add_plaque(mb, "Tea", 0.0, y2 - 0.60, D / 2 + 0.17, scale=0.86, tilt=-6.0)
    # tea flag pole projecting from the balcony edge at the left
    add_beam(mb, (-4.78, bal_y + 0.58, bz1 + 0.04), (-3.62, bal_y + 0.66, bz1 + 0.22), 0.055, 0.06, "M_Wood", up_hint=(0, 1, 0), chamfer=0.012)
    mb.add(flag_mb("Tea"), T(-4.24, bal_y + 0.60, bz1 + 0.17) @ RY(10))
    for px in (-3.45, -0.88, 0.88, 3.45):
        add_lantern(mb, px, bal_y - 0.12, bz1 - 0.03, 0.84)
    for xx in (-4.55, 4.55):
        add_lantern(mb, xx, eave_y - 0.10, D / 2 + overhang - 0.16, 0.92)
    # --- upper corner posts & belt
    add_corner_posts(mb, W, D, bal_y, eave_y + 0.04, r_bot=0.12, r_top=0.095, base=False, brass=True)
    add_belt(mb, W, D, bal_y + 0.03, out=0.04, w=0.14, h=0.22, ext=0.28)
    # --- roof
    gable_roof(mb, 0, 0, roof_w, half_d, eave_y, pitch, detail=3, ridge=True, wenshou=True, wenshou_scale=0.68,
               ridge_ends=False, corners=True, corner_scale=0.86, corner_detail=1, hips=True, rafters=True, gable_barge=True)
    # --- steps up to the veranda
    add_front_steps(mb, veranda_z1 - 0.02, Hp, w=2.6, n=3, run=0.28, cx=0.0)
    add_front_steps(mb, veranda_z1 - 0.02, Hp, w=1.4, n=3, run=0.28, cx=-4.2)
    add_front_steps(mb, veranda_z1 - 0.02, Hp, w=1.4, n=3, run=0.28, cx=4.2)
    # --- props
    mb.add(flower_pot_mb(), T(-4.66, 0.0, veranda_z1 + 0.36) @ S(1.0))
    mb.add(flower_pot_mb(), T(4.66, 0.0, veranda_z1 + 0.36) @ S(1.0))
    mb.add(water_vat_mb(), T(-W / 2 - 0.80, 0.0, D / 2 - 0.20))
    mb.add(bamboo_tray_mb(), T(W / 2 + 0.30, 0.0, D / 2 - 0.90) @ RY(20))
    meta = dict(zh="枕河茶肆", style="two-storey canal-front tea house with arcade + cantilevered terrace", storeys=2, horns=8,
                body=dict(W=W, D=D, Hp=Hp, Hs1=Hs1, Hs2=Hs2), ridge_y=round(ridge_y, 2), total_h=round(ridge_y + 0.9, 2),
                veranda_depth=round(veranda_z1 - D / 2, 2), terrace_depth=round(bz1 - D / 2, 2),
                signs=["枫桥茶肆", "茶旗"],
                desc="枕河茶肆：三开间底层格子门+瓦顶廊棚，二层悬挑露台与美人靠，茶旗灯笼，四角飞檐+吻兽；4+4 翘角。",
                note="廊棚台面 y=0.72，外挑 2.46 m；二层露台 y=3.83，外挑 2.42 m；主屋顶 4 翘角 + 廊棚 4 翘角 = 8 翘角。")
    return mb, meta


# =============================================================================
#  PAGODA — 六层八角砖木宝塔
# =============================================================================
def pface_matrix(theta, a, y=0.0, out=0.0):
    """Face matrix for an octagonal tower face centred at angle theta (radians); +Z local = outward."""
    d = Vector((math.cos(theta), 0.0, math.sin(theta)))
    u = Vector((0, 1, 0)).cross(d)      # right when viewed from outside
    o = d * (a + out) + Vector((0, y, 0))
    return basis(o, u, (0, 1, 0), d)


def build_pagoda(storeys=6, base_h=0.98, pitch=27.0, seed=8):
    mb = MB("Pagoda")
    r_list = [2.70, 2.38, 2.08, 1.80, 1.54, 1.30][:storeys]
    h_list = [3.05, 2.65, 2.45, 2.25, 2.10, 2.00][:storeys]
    tw = math.tan(math.radians(pitch))
    sin225 = math.sin(PI / 8)
    cos225 = math.cos(PI / 8)
    # ---------- stepped octagonal stone terrace
    add_lathe(mb, [(4.55, 0.0), (4.55, 0.28), (4.20, 0.28), (4.20, 0.56), (3.86, 0.56), (3.86, 0.88), (3.50, 0.88), (3.50, base_h), (0.0, base_h)],
              0, 0, "M_Stone", seg=8, smooth=False, close_bottom=False, close_top=False, phase=PI / 8, u_repeat=4.0, v_uv=None)
    # terrace: give the top a square cap? (lathe to r=0 creates the top fan; with 8 seg it's an octagon top)
    add_lathe(mb, [(4.32, 0.0), (4.32, 0.10), (4.20, 0.14)], 0, 0, "M_StoneWet", seg=8, smooth=False, close_bottom=False, close_top=False, phase=PI / 8, u_repeat=4.0)
    # front stone stairs up to the terrace
    st = steps_stone_mb("pgsteps", w=2.6, n=4, rise=base_h / 4.0, run=0.32)
    front_ap = 3.50 * cos225
    mb.add(st, T(0, 0.0, front_ap + 0.06 + 4 * 0.32 / 2.0))
    # ---------- tiers
    y = base_h
    eave_ys = []
    for i in range(storeys):
        r = r_list[i]; h = h_list[i]; w_face = 2 * r * sin225; a_face = r * cos225
        R_e = r + 1.45
        R_t = (r_list[i + 1] + 0.06) if i + 1 < storeys else 0.035
        slope_h = (R_e - R_t) * cos225
        rise = slope_h * tw
        eave_y = y + h
        eave_ys.append(eave_y)
        # drum faces
        for k in range(8):
            theta = PI / 4 * k
            M = pface_matrix(theta, a_face, y, out=0.0)
            # plaster panel (full texture)
            wp = wall_plaster_mb("wp", w_face + 0.06, h, thick=0.13, border=0.045, variant=(k + i) % 2)
            mb.add(wp, M @ T(0, 0, -0.13))
            # stone base band
            add_box_local(mb, M, -w_face / 2, w_face / 2, 0.0, 0.46, 0.0, 0.09, "M_Stone", uvscale=0.85)
            # top frieze beam (wood) and carved bracket blocks
            add_box_local(mb, M, -w_face / 2 - 0.06, w_face / 2 + 0.06, h - 0.24, h - 0.04, -0.02, 0.19, "M_Wood", None)
            add_box_local(mb, M, -w_face / 2 - 0.02, w_face / 2 + 0.02, h - 0.36, h - 0.24, 0.0, 0.14, "M_WoodFlat", None)
            # small corner bracket blocks at both ends
            for sx in (-1, 1):
                add_box_local(mb, M, sx * (w_face / 2 - 0.02) - 0.075, sx * (w_face / 2 - 0.02) + 0.075, h - 0.50, h - 0.05, 0.08, 0.24, "M_WoodFlat", None)
                add_ellipsoid(mb, (pface_matrix(theta, a_face, 0, 0) @ Vector((sx * (w_face / 2 - 0.02), h - 0.30, 0.25))), (0.045, 0.045, 0.03), "M_Brass", seg=8, rings=4)
        # corner columns at the 8 vertices
        for k in range(8):
            th = PI / 8 + PI / 4 * k
            cpos = (r * math.cos(th), 0.0, r * math.sin(th))
            add_cylinder(mb, (cpos[0], y + 0.10, cpos[2]), (cpos[0], y + h - 0.04, cpos[2]), 0.115, 0.09, "M_Wood", seg=10, cap0=False, cap1=True, smooth=True)
            add_lathe(mb, [(0.16, y + 0.0), (0.18, y + 0.07), (0.16, y + 0.16), (0.12, y + 0.22)], cpos[0], cpos[2], "M_Stone", seg=10, smooth=True, close_bottom=False, close_top=False)
        # openings: a restrained set of warm lattice windows per tier; the other faces get a cheap carved 瓦当 medallion
        win_sets = [[2], [0, 2, 4, 6], [0, 2, 4, 6], [0, 2, 4, 6], [2, 6], [2, 6]]
        win_set = win_sets[min(i, len(win_sets) - 1)]
        for k in range(8):
            theta = PI / 4 * k
            is_front = (k == 2)
            Mf = pface_matrix(theta, a_face, 0)
            dvec = (math.cos(theta), 0.0, math.sin(theta))
            if i == 0 and is_front:
                # entrance: door on the front face
                sc = 0.72
                M = Mf @ T(0, y + 0.16, 0.11) @ S(sc)
                mb.add(door_frame_mb(), M)
                mb.add(door_lattice_mb("dl", glow=True), M @ T(0, 0.12, 0.012))
            elif k in win_set:
                if is_front:
                    sc = min(0.74, w_face * 0.62 / 1.68, (h - 0.95) / 1.64)
                    kind = ["Wan", "Haitang", "Hui", "Wan", "Haitang"][(i + 3) % 5]
                    glow = (i in (1, 3))
                else:
                    sc = min(0.56, w_face * 0.48 / 1.68, (h - 1.1) / 1.64)
                    kind = ["Hui", "Haitang", "Wan", "Ice"][(i + k) % 4]
                    glow = False
                Mw = Mf @ T(0, y + h * 0.56 - 0.82 * sc, 0.11) @ S(sc)
                mb.add(window_frame_mb(), Mw)
                mb.add(window_lattice_mb(kind, "wl", glow=glow), Mw @ T(0, 0.16, 0.012))
            else:
                # round carved medallion (瓦当纹) centred on the plaster face
                cpt = Mf @ Vector((0.0, y + h * 0.55, 0.13))
                add_disc(mb, (cpt.x, cpt.y, cpt.z), 0.27, "M_TileEnd", facing=dvec, seg=10, thickness=0.045, rim_mat="M_WoodFlat")
                cpt2 = Mf @ Vector((0.0, y + h * 0.55, 0.165))
                add_ellipsoid(mb, (cpt2.x, cpt2.y, cpt2.z), (0.085, 0.085, 0.03), "M_Brass", seg=7, rings=4)
        # ---------- tier eave roof: 8 trapezoid patches
        for k in range(8):
            theta = PI / 4 * k
            d = Vector((math.cos(theta), 0.0, math.sin(theta)))
            u = Vector((0, 1, 0)).cross(d)
            M = basis(d * R_e + Vector((0, eave_y, 0)), u, (0, 1, 0), -d)
            roof_patch(mb, M, width=2 * R_e * sin225, slope_len=slope_h, pitch_deg=pitch, top_width=2 * max(R_t, 0.03) * sin225,
                       module=0.54, detail=3, eave_detail=True, rafters=(i < 1), tube_edges=True)
        # eaves corners: 8 upturned horns per tier (at the octagon vertices)
        horn_scale = [0.86, 0.84, 0.82, 0.78, 0.74, 0.70][min(i, 5)]
        for k in range(8):
            th = PI / 8 + PI / 4 * k
            dv = Vector((math.cos(th), 0.0, math.sin(th)))
            a1 = th - PI / 4; a2 = th + PI / 4
            B = basis((0, 0, 0), (math.cos(a1), 0, math.sin(a1)), (0, 1, 0), (math.cos(a2), 0, math.sin(a2)))
            cm = MB("cu")
            eave_corner_up(cm, None, scale=1.0, detail=2, lite=True)
            mb.add(cm, T(dv.x * R_e, eave_y + 0.015, dv.z * R_e) @ B @ S(horn_scale, horn_scale, horn_scale))
        # hip ridges from top ring vertex to eave vertex
        for k in range(8):
            th = PI / 8 + PI / 4 * k
            dv = Vector((math.cos(th), 0.0, math.sin(th)))
            p_top = dv * R_t + Vector((0, eave_y + rise + 0.02, 0))
            p_eave = dv * R_e + Vector((0, eave_y + 0.08, 0))
            roof_ridge_line(mb, p_top, p_eave, width=0.17, height=0.125, top_tube=0.050, seg_len=0.7, cap="none", studs=False, tile_seg=7)
        y = eave_y + rise
    # ---------- finial (塔刹)
    fin = pagoda_finial_mb()
    mb.add(fin, T(0, y - 0.42, 0) @ S(1.0))
    apex = y - 0.42 + 2.52
    # ---------- entrance lanterns at the tier-0 eave corners
    for sx in (-1, 1):
        add_lantern(mb, sx * 1.62, eave_ys[0] - 0.06, 3.92, 0.62)
    # two lantern posts flanking the entrance stairs
    for sx in (-1, 1):
        mb.add(lantern_post_mb(lite=True), T(sx * 2.95, 0.0, front_ap + 2.55) @ S(0.92))
    # small stone lions guarding the stairs
    for sx in (-1, 1):
        mb.add(stone_lion_mb(lite=True), T(sx * 1.75, 0.0, front_ap + 2.35) @ S(0.62) @ S(sx, 1, 1))
    meta = dict(zh="六层八角砖木宝塔", style="six-storey octagonal brick-and-timber pagoda", storeys=storeys, horns=storeys * 8,
                body=dict(r0=r_list[0], base_h=base_h, storey_heights=h_list), ridge_y=round(y, 2), total_h=round(apex, 2),
                signs=[], desc="六层八角砖木宝塔：每层八面粉墙+木柱+花格窗（部分暖光），八面筒瓦披檐、每层 8 个翘角共 48 个，逐层收分，莲座塔刹 2.5 m。",
                note="每层 8 面檐口；塔基八角石台高 0.98 m，正面石阶 4 级；总高约 %.1f m（含塔刹），底层外径约 %.1f m（含出檐）。" % (apex, 2 * (r_list[0] + 1.45)))
    return mb, meta


# =============================================================================
#  DOCK GATE — 枫桥码头门楼 (三间牌楼式门楼 + 石阶 + 石狮 + 灯笼柱 + 系缆桩)
# =============================================================================
def build_dockgate(seed=9):
    mb = MB("DockGate")
    plat_h = 1.08
    W_plat = 11.6; D_plat = 3.6
    plat_z0, plat_z1 = -1.60, 2.00
    # ---------- raised stone quay platform
    add_box_local(mb, None, -W_plat / 2, W_plat / 2, 0.0, plat_h - 0.12, plat_z0, plat_z1 - 0.04, "M_Stone", uvscale=0.62)
    add_box_local(mb, None, -W_plat / 2 - 0.05, W_plat / 2 + 0.05, plat_h - 0.12, plat_h, plat_z0 - 0.05, plat_z1 + 0.04, "M_Stone", uvscale=0.72)
    add_box_local(mb, None, -W_plat / 2 - 0.01, W_plat / 2 + 0.01, 0.0, 0.30, plat_z0, plat_z1 + 0.01, "M_StoneWet", uvscale=0.62)
    # front quay step: 6-step stone staircase in the centre
    st = dock_steps_mb("dgsteps", w=2.6, n=6, rise=plat_h / 6.0, run=0.32)
    mb.add(st, T(0, 0.0, plat_z1 + 6 * 0.32 / 2.0))
    # low balustrade blocks along the platform front (left & right of stairs)
    for sx in (-1, 1):
        xc = sx * 3.35
        add_box_local(mb, None, xc - 0.95, xc + 0.95, plat_h, plat_h + 0.46, plat_z1 - 0.18, plat_z1 + 0.06, "M_Stone", uvscale=0.9)
        add_box_local(mb, None, xc - 1.03, xc + 1.03, plat_h + 0.46, plat_h + 0.56, plat_z1 - 0.25, plat_z1 + 0.13, "M_Stone", uvscale=0.9)
        add_ellipsoid(mb, (xc, plat_h + 0.68, plat_z1 - 0.06), (0.15, 0.16, 0.15), "M_Stone", seg=12, rings=6)
    # ---------- four columns (timber on stone bases) standing on the platform
    base_y = plat_h
    cols_x = [-4.25, -1.48, 1.48, 4.25]
    col_z = -0.10
    cent_top = base_y + 4.28    # 5.36
    side_top = base_y + 3.28    # 4.36
    heights = [side_top, cent_top, cent_top, side_top]
    for xc, ht in zip(cols_x, heights):
        add_box_local(mb, None, xc - 0.32, xc + 0.32, base_y, base_y + 0.52, col_z - 0.32, col_z + 0.32, "M_Stone", uvscale=1.1)
        add_box_local(mb, None, xc - 0.38, xc + 0.38, base_y + 0.52, base_y + 0.62, col_z - 0.38, col_z + 0.38, "M_Stone", uvscale=1.1)
        add_lathe(mb, [(0.27, base_y + 0.62), (0.30, base_y + 0.70), (0.27, base_y + 0.83), (0.21, base_y + 0.92)], xc, col_z, "M_Stone", seg=16, smooth=True, close_bottom=False, close_top=False)
        add_cylinder(mb, (xc, base_y + 0.90, col_z), (xc, ht, col_z), 0.165, 0.135, "M_Wood", seg=14, cap0=False, cap1=True, smooth=True)
        # carved collar under the capital
        add_lathe(mb, [(0.135, ht - 0.38), (0.18, ht - 0.32), (0.18, ht - 0.25), (0.135, ht - 0.2)], xc, col_z, "M_WoodFlat", seg=14, smooth=True, close_bottom=False, close_top=False)
        # stone drum at 1.0 m above base
        add_lathe(mb, [(0.165, base_y + 1.52), (0.20, base_y + 1.57), (0.20, base_y + 1.63), (0.165, base_y + 1.68)], xc, col_z, "M_Stone", seg=14, smooth=True, close_bottom=False, close_top=False)
    # ---------- beams
    # centre bay: lower tie beam, upper beam, carved apron
    add_beam(mb, (-2.05, base_y + 3.70, col_z), (2.05, base_y + 3.70, col_z), 0.24, 0.32, "M_Wood", up_hint=(0, 1, 0), chamfer=0.028)
    add_beam(mb, (-2.30, base_y + 4.22, col_z), (2.30, base_y + 4.22, col_z), 0.26, 0.30, "M_Wood", up_hint=(0, 1, 0), chamfer=0.028)
    # side bays: two beams each
    for sx in (-1, 1):
        xa = sx * 1.60; xb = sx * 4.45
        add_beam(mb, (xa, base_y + 2.82, col_z), (xb, base_y + 2.82, col_z), 0.20, 0.26, "M_Wood", up_hint=(0, 1, 0), chamfer=0.024)
        add_beam(mb, (xa, base_y + 3.52, col_z), (xb, base_y + 3.52, col_z), 0.22, 0.28, "M_Wood", up_hint=(0, 1, 0), chamfer=0.024)
    # 雀替 brackets + bracket blocks (斗拱 scaled) at the column heads
    for xc, ht in zip(cols_x, heights):
        for sx in (-1, 1):
            add_box_local(mb, None, xc + sx * 0.18, xc + sx * 0.62, ht - 0.62, ht - 0.20, col_z - 0.06, col_z + 0.06, "M_WoodFlat", None)
            add_ellipsoid(mb, (xc + sx * 0.54, ht - 0.36, col_z + 0.075), (0.065, 0.065, 0.024), "M_Brass", seg=8, rings=4)
        mb.add(dougong_mb(), T(xc, ht - 0.02, col_z) @ S(0.62))
    # ---------- roofs: 3 gable roofs (central higher), 4+4+4 = 12 upturned corners
    c_ridge = gable_roof(mb, 0, col_z, 4.7, 1.34, cent_top + 0.12, 25.0, detail=2, module=0.46, ridge=True, wenshou=True, wenshou_scale=0.62,
                         ridge_ends=False, corners=True, corner_scale=0.66, corner_detail=1, hips=True, rafters=True, gable_barge=True)
    for sx in (-1, 1):
        gable_roof(mb, sx * 2.95, col_z, 2.78, 1.08, side_top + 0.10, 24.0, detail=2, module=0.44, ridge=True, wenshou=False, ridge_ends=True,
                   ridge_scale=0.55, corners=True, corner_scale=0.58, corner_detail=2, hips=True, rafters=True, gable_barge=True)
    # ---------- plaques + 挂落 + lanterns
    add_plaque(mb, "Dock", 0.0, base_y + 3.72, col_z + 0.32, scale=0.92, tilt=-4.0)
    add_plaque(mb, "Tongji", 2.95, base_y + 2.76, col_z + 0.28, scale=0.66, tilt=-4.0)
    for gx, gsc in ((0.0, 0.86), (-2.95, 0.62), (2.95, 0.62)):
        g = gualuo_mb("gl", 2.4, 0.54)
        mb.add(g, T(gx, base_y + (3.58 if gx == 0 else 2.72), col_z + 0.20) @ S(gsc))
    for xx in (-1.18, 0.0, 1.18):
        add_lantern(mb, xx, base_y + 3.55, col_z + 0.48, 0.72)
    for sx in (-1, 1):
        add_lantern(mb, sx * 4.25, side_top - 0.08, col_z + 0.82, 0.86)
    # ---------- props on/around the platform: lantern posts, stone lions, bollards, vats
    for sx in (-1, 1):
        mb.add(lantern_post_mb(lite=True), T(sx * 5.15, plat_h, plat_z1 - 0.42) @ S(0.98))
        mb.add(stone_lion_mb(lite=True), T(sx * 2.05, plat_h, plat_z1 - 0.52) @ S(0.94) @ S(sx, 1, 1))
        mb.add(bollard_mb(), T(sx * 3.35, plat_h, plat_z1 - 0.38))
    mb.add(water_vat_mb(), T(-4.45, plat_h, plat_z1 - 0.78) @ S(0.95))
    mb.add(water_vat_mb(), T(4.45, plat_h, plat_z1 - 0.78) @ S(0.95))
    meta = dict(zh="枫桥码头门楼组合", style="three-bay waterside 牌楼式 gatehouse on a stone quay platform", storeys=1, horns=12,
                body=dict(W=W_plat, D=D_plat, platform_h=plat_h), ridge_y=round(c_ridge["ridge_y"], 2), total_h=round(c_ridge["ridge_y"] + 0.95, 2),
                signs=["枫桥码头", "通济"],
                desc="码头门楼组合：抬高石岸平台+六码头石阶，三间四柱牌楼式木构门楼（中高边低、瓦顶 3 座共 12 翘角、吻兽、挂落、匾额），石狮抱鼓、灯笼柱、系缆桩、水缸。",
                note="石岸平台顶面 y=1.08；中央石阶 2.6 m 宽 6 级自 +Z 上至平台；门楼正面朝 +Z；平台后沿 z=−1.6。")
    return mb, meta


# =============================================================================
#  public registry
# =============================================================================
STYLE_DEFAULTS = {
    "A": dict(W=8.4, D=6.2, Hp=0.72, Hs=3.0, pitch=28.0),
    "B": dict(W=9.6, D=6.6, Hp=0.72, Hs1=2.95, Hs2=2.62, pitch=27.0),
    "C": dict(W=10.4, D=6.8, Hp=0.72, Hs1=2.95, Hs2=2.55, pitch=26.5),
    "D": dict(W=10.6, D=8.1, Hp=0.72, Hs1=2.85, Hs2=2.45, pitch=28.0),
}


def build_house(style="A", **params):
    """Tunable house generator for batch / PCG variation.  style in A|B|C|D; remaining kwargs override defaults."""
    style = str(style).upper()
    kw = dict(STYLE_DEFAULTS[style]); kw.update(params)
    if style == "A":
        return build_house_a(**kw)
    if style == "B":
        return build_house_b(**kw)
    if style == "C":
        return build_house_c(**kw)
    if style == "D":
        # allow slot-machine width/depth variations while keeping the courtyard proportions sane
        W = kw.pop("W", 10.6); D = kw.pop("D", 8.1)
        return build_house_d(W=W, D=D, **kw)
    raise ValueError(style)


EXAMPLES = {
    "House_A": lambda: build_house_a(),
    "House_B": lambda: build_house_b(),
    "House_C": lambda: build_house_c(),
    "House_D": lambda: build_house_d(),
    "TeaHouse": lambda: build_teahouse(),
    "Pagoda": lambda: build_pagoda(),
    "DockGate": lambda: build_dockgate(),
}


def build_example(key):
    if key not in EXAMPLES:
        raise KeyError(key)
    return EXAMPLES[key]()

