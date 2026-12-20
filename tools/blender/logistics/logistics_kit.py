# -*- coding: utf-8 -*-
"""
logistics_kit.py — 《山海之间》公路篇物流园 PCG kit + scripted assembly examples.

Part A  KIT_BUILDERS : canonical LOG_* components (one reusable mesh each, documented pivot).
Part B  build_coldchain() / build_yunling() / build_gantry() / build_containers() : scripted
        assemblies. Repeating elements (doors, seals, canopy bays, dock lights, bollards,
        bumpers, condensers, pallets, light poles, columns, containers) are instances of
        the kit generators; the long cladding / roof / apron surfaces are assembled from
        rules (bay pitch 7.2 m, dock platform 1.2 m, band heights, etc.).

Coordinate contract (Blender): origin at ground centre; FRONT (dock / entry) faces -Y,
which is glTF +Z; X right; Z up. Building footprints exclude the apron (documented in meta).
"""
import math
from math import cos, sin, pi, atan2, sqrt

from mathutils import Matrix, Vector
import meshkit as mk
from meshkit import Geo, basis, mat4, rot_y, rot_z

# ============================================================================ materials
MAT_SPECS = {
    # CC0 / re-tinted corrugated
    "M_ColdPanel": dict(base="cold_panel_base.jpg", normal="cold_panel_normal.jpg", orm="cold_panel_orm.jpg", normal_strength=1.0),
    "M_ColdPanelGrey": dict(base="cold_panel_grey_base.jpg", normal="cold_panel_grey_normal.jpg", orm="cold_panel_grey_orm.jpg", normal_strength=1.0),
    "M_RoofMetal": dict(base="roof_metal_base.jpg", normal="roof_metal_normal.jpg", orm="roof_metal_orm.jpg", normal_strength=1.0),
    "M_WhitePanel": dict(base="white_panel_base.jpg", normal="white_panel_normal.jpg", orm="white_panel_orm.jpg", normal_strength=0.9),
    "M_Concrete": dict(base="concrete_base.jpg", normal="concrete_normal.jpg", orm="concrete_orm.jpg", normal_strength=1.0),
    "M_Asphalt": dict(base="asphalt_base.jpg", normal="asphalt_normal.jpg", orm="asphalt_orm.jpg", normal_strength=1.0),
    "M_WoodPallet": dict(base="wood_pallet_base.jpg", normal="wood_pallet_normal.jpg", orm="wood_pallet_orm.jpg", normal_strength=0.8),
    "M_Hazard": dict(base="hazard.jpg", rough=0.6, metal=0.0),
    # paints / metals
    "M_NavyPaint": dict(color=(0.022, 0.058, 0.13), rough=0.36, metal=0.28, coat=0.25, coat_rough=0.15),
    "M_NavyDark": dict(color=(0.011, 0.026, 0.058), rough=0.46, metal=0.2),
    "M_OrangePaint": dict(color=(0.82, 0.21, 0.028), rough=0.36, metal=0.18, coat=0.3, coat_rough=0.12),
    "M_TealSolid": dict(color=(0.016, 0.105, 0.12), rough=0.42, metal=0.24, coat=0.15),
    "M_WhitePaint": dict(color=(0.74, 0.76, 0.77), rough=0.40, metal=0.1, coat=0.15),
    "M_SteelGalv": dict(color=(0.52, 0.55, 0.58), rough=0.32, metal=0.9),
    "M_SteelBlue": dict(color=(0.055, 0.105, 0.185), rough=0.36, metal=0.5, coat=0.25),
    "M_SteelDark": dict(color=(0.036, 0.042, 0.05), rough=0.44, metal=0.78),
    "M_Rubber": dict(color=(0.010, 0.011, 0.013), rough=0.88, metal=0.0),
    "M_RollerBlue": dict(color=(0.035, 0.09, 0.19), rough=0.36, metal=0.42, coat=0.2),
    "M_RollerLight": dict(color=(0.55, 0.61, 0.66), rough=0.36, metal=0.36, coat=0.2),
    "M_YellowPaint": dict(color=(0.82, 0.50, 0.022), rough=0.48, metal=0.05),
    "M_Cardboard": dict(color=(0.50, 0.355, 0.21), rough=0.86, metal=0.0),
    "M_Tape": dict(color=(0.62, 0.48, 0.28), rough=0.42, metal=0.0),
    "M_Hedge": dict(color=(0.032, 0.075, 0.026), rough=0.82, metal=0.0),
    "M_Solar": dict(color=(0.012, 0.025, 0.06), rough=0.12, metal=0.7, coat=0.5, coat_rough=0.03),
    # glass & emissives
    "M_GlassBlue": dict(color=(0.018, 0.048, 0.085), rough=0.05, metal=0.62, coat=0.7, coat_rough=0.02),
    "M_GlassWarm": dict(color=(0.72, 0.48, 0.26), emis=(1.0, 0.56, 0.26), emis_strength=3.4, rough=0.22, metal=0.0),
    "M_GlassWarm2": dict(color=(0.80, 0.58, 0.36), emis=(1.0, 0.68, 0.40), emis_strength=2.1, rough=0.22, metal=0.0),
    "M_LightWarm": dict(color=(1.0, 0.86, 0.64), emis=(1.0, 0.76, 0.48), emis_strength=14.0, rough=0.4, metal=0.0),
    "M_LightRed": dict(color=(0.85, 0.05, 0.03), emis=(1.0, 0.07, 0.03), emis_strength=9.0, rough=0.4, metal=0.0),
    # typography
    "M_SignColdMain": dict(base="sign_cold_main.jpg", rough=0.42, metal=0.05, coat=0.35),
    "M_SignColdSide": dict(base="sign_cold_side.jpg", rough=0.42, metal=0.05, coat=0.35),
    "M_SignYunlingMain": dict(base="sign_yunling_main.jpg", rough=0.42, metal=0.05, coat=0.35),
    "M_SignYunlingTotem": dict(base="sign_yunling_totem.jpg", rough=0.40, metal=0.05, coat=0.4),
    "M_SignYunlingCanopy": dict(base="sign_yunling_canopy.jpg", rough=0.42, metal=0.05, coat=0.35),
    "M_SignGantry": dict(base="sign_gantry.jpg", rough=0.45, metal=0.05, coat=0.3),
    "M_DockNumbers": dict(base="dock_numbers.jpg", rough=0.42, metal=0.05, coat=0.35),
    "M_LogoShanhai": dict(base="logo_shanhai.jpg", rough=0.38, metal=0.08, coat=0.4),
    # containers
    "M_ContNavy": dict(base="container_navy.jpg", rough=0.44, metal=0.22, coat=0.15),
    "M_ContOrange": dict(base="container_orange.jpg", rough=0.44, metal=0.22, coat=0.15),
    "M_ContTeal": dict(base="container_teal.jpg", rough=0.44, metal=0.22, coat=0.15),
    "M_ContWhite": dict(base="container_white.jpg", rough=0.44, metal=0.22, coat=0.15),
}

mk.UV_SCALES.update({
    "M_ColdPanel": 2.1, "M_ColdPanelGrey": 2.1, "M_RoofMetal": 2.1, "M_WhitePanel": 3.0, "M_Concrete": 2.2,
    "M_Asphalt": 4.0, "M_WoodPallet": 1.0, "M_Hazard": 0.9, "M_Cardboard": 1.0, "M_Hedge": 1.0,
})


# ============================================================================ kit: structure
def geo_steel_column(h=4.2, s=0.30):
    """LOG_SteelColumn — H-section steel column with base plate & anchor bolts. Pivot bottom centre."""
    g = Geo("LOG_SteelColumn")
    g.box((0, 0, 0.028), (0.58, 0.58, 0.056), "M_SteelBlue")
    for sx in (-1, 1):
        for sy in (-1, 1):
            g.cyl((sx * 0.21, sy * 0.21, 0.05), (sx * 0.21, sy * 0.21, 0.13), 0.035, "M_SteelGalv", seg=6)
    g.box((-s / 2 + 0.028, 0, 0.06 + (h - 0.06) / 2), (0.056, s, h - 0.06), "M_SteelBlue")
    g.box((s / 2 - 0.028, 0, 0.06 + (h - 0.06) / 2), (0.056, s, h - 0.06), "M_SteelBlue")
    g.box((0, 0, 0.06 + (h - 0.06) / 2), (s - 0.11, 0.05, h - 0.06), "M_SteelBlue")
    g.box((0, 0, h - 0.02), (0.42, 0.42, 0.04), "M_SteelBlue")
    # stiffener brackets at top
    for sx in (-1, 1):
        g.box((sx * 0.13, 0, h - 0.22), (0.20, 0.24, 0.28), "M_SteelBlue")
    return g


def geo_box_girder(L=6.0, depth=0.46, width=0.26):
    """LOG_BoxGirder — I-section steel beam (portal rafter / gantry girder), pivot centre, along X."""
    g = Geo("LOG_BoxGirder")
    g.box((0, 0, depth / 2 - 0.028), (L, width, 0.056), "M_SteelBlue")
    g.box((0, 0, -depth / 2 + 0.028), (L, width, 0.056), "M_SteelBlue")
    g.box((0, 0, 0), (L, 0.055, depth - 0.11), "M_SteelBlue")
    for sx in (-1, 1):
        g.box((sx * (L / 2 - 0.035), 0, 0), (0.07, width + 0.07, depth + 0.07), "M_SteelBlue")
        for zz in (-depth * 0.27, depth * 0.27):
            g.cyl((sx * (L / 2 - 0.07), 0, zz), (sx * (L / 2 - 0.105), 0, zz), 0.028, "M_SteelGalv", seg=6)
    return g


def geo_corrugated_panel(w=3.0, h=3.0):
    """LOG_CorrugatedPanel — insulated corrugated metal wall cassette with edge channels. Pivot bottom centre."""
    g = Geo("LOG_CorrugatedPanel")
    g.box((0, 0, h / 2), (w, 0.10, h), "M_ColdPanel")
    for sx in (-1, 1):
        g.box((sx * (w / 2 - 0.05), -0.03, h / 2), (0.11, 0.17, h), "M_SteelGalv")
    g.box((0, -0.03, 0.05), (w, 0.16, 0.10), "M_SteelGalv")
    g.box((0, -0.03, h - 0.05), (w, 0.16, 0.10), "M_SteelGalv")
    return g


def geo_roof_panel(L=4.0, w=1.0):
    """LOG_RoofPanel — standing-seam roof sheet, pivot centre."""
    g = Geo("LOG_RoofPanel")
    g.box((0, 0, 0), (L, w, 0.075), "M_RoofMetal")
    for sy in (-0.30, 0.30):
        g.box((0, sy, 0.055), (L, 0.05, 0.055), "M_SteelGalv")
    return g


def geo_roof_purlin(L=3.0):
    """LOG_RoofPurlin — cold-formed Z purlin, pivot centre, along X."""
    g = Geo("LOG_RoofPurlin")
    g.box((0, 0, 0.065), (L, 0.10, 0.026), "M_SteelGalv")
    g.box((0, 0, -0.065), (L, 0.10, 0.026), "M_SteelGalv")
    g.box((0, -0.04, 0), (L, 0.026, 0.13), "M_SteelGalv")
    return g


def geo_dock_canopy(W=7.2, D=4.6, H=5.72):
    """LOG_DockCanopy — 7.2 m dock canopy bay: insulated roof, navy fascia with orange stripe,
    gutter, two LED bars and a steel post on its LEFT edge (x=-W/2+0.22) only. Pivot at wall
    line ground centre; canopy projects -Y."""
    g = Geo("LOG_DockCanopy")
    # roof slab (slight fall toward front)
    g.box((0, -D / 2, H - 0.12), (W, D, 0.20), "M_ColdPanelGrey")
    g.box((0, -D / 2, H - 0.01), (W, D + 0.08, 0.055), "M_RoofMetal")
    for k in range(8):
        xx = -W / 2 + 0.45 + k * (W - 0.9) / 7.0
        g.box((xx, -D / 2, H + 0.035), (0.055, D + 0.06, 0.045), "M_SteelGalv")
    # fascia
    g.box((0, -D - 0.02, H - 0.19), (W + 0.02, 0.14, 0.66), "M_NavyPaint")
    g.box((0, -D - 0.085, H - 0.40), (W, 0.035, 0.10), "M_OrangePaint")
    g.box((0, -D - 0.08, H + 0.06), (W, 0.10, 0.16), "M_SteelGalv")           # gutter
    # LED bars under roof
    for xx in (-1.8, 1.8):
        g.box((xx, -D * 0.52, H - 0.26), (1.75, 0.20, 0.07), "M_SteelDark")
        g.box((xx, -D * 0.52, H - 0.31), (1.58, 0.13, 0.03), "M_LightWarm")
    # post at left edge
    px = -W / 2 + 0.22
    g.box((px, -D + 0.48, 0.025), (0.45, 0.45, 0.05), "M_SteelGalv")
    g.box((px, -D + 0.48, (H - 0.20) / 2), (0.19, 0.19, H - 0.20), "M_SteelBlue")
    g.box((px, -D + 0.48, 0.42), (0.235, 0.235, 0.75), "M_OrangePaint")
    # knee brace
    g.cyl((px, -D + 0.48, H - 0.95), (px + 0.02, -D + 1.35, H - 0.22), 0.045, "M_SteelBlue", seg=8)
    # wall flashing
    g.box((0, 0.05, H + 0.02), (W, 0.16, 0.34), "M_NavyPaint")
    return g


def geo_dock_platform(L=6.0, D=3.2, H=1.2):
    """LOG_DockPlatform — 6 m concrete dock platform module with hazard nosing, 2 rubber bumpers."""
    g = Geo("LOG_DockPlatform")
    g.box((0, 0, H / 2 - 0.04), (L, D, H - 0.08), "M_Concrete")
    g.box((0, 0, H - 0.04), (L, D + 0.04, 0.09), "M_Concrete")
    g.box((0, -D / 2 - 0.012, H - 0.10), (L, 0.03, 0.17), "M_Hazard")
    g.box((0, -D / 2 + 0.16, H + 0.012), (L, 0.30, 0.03), "M_Hazard")
    for sx in (-1, 1):
        g.cyl((sx * (L / 2 - 0.9), -D / 2 - 0.11, H - 0.23), (sx * (L / 2 - 0.9), -D / 2 - 0.37, H - 0.23), 0.18, "M_Rubber", seg=12)
        g.box((sx * (L / 2 - 0.9), -D / 2 - 0.02, H - 0.23), (0.62, 0.04, 0.48), "M_SteelDark")
    return g


def geo_roller_door(W=3.2, H=3.9, slat="M_RollerLight"):
    """LOG_RollerDoor — insulated roll-up door with slats, guide rails, header & rubber drop seal.
    Pivot bottom centre at opening; faces -Y."""
    g = Geo("LOG_RollerDoor")
    n = 12
    sh = (H - 0.16) / n
    for i in range(n):
        zz = 0.14 + sh * (i + 0.5)
        g.box((0, -0.035, zz), (W - 0.06, 0.085, sh - 0.017), slat)
        g.box((0, -0.082, zz + sh * 0.42), (W - 0.12, 0.018, 0.026), "M_SteelDark" if i % 3 == 0 else slat)
    g.box((0, -0.04, 0.065), (W, 0.13, 0.13), "M_Rubber")
    for sx in (-1, 1):
        g.box((sx * (W / 2 + 0.075), -0.06, H / 2 + 0.07), (0.15, 0.20, H + 0.14), "M_NavyPaint")
    g.box((0, -0.08, H + 0.17), (W + 0.46, 0.30, 0.36), "M_NavyPaint")
    g.box((0, -0.235, H + 0.17), (W + 0.30, 0.02, 0.07), "M_OrangePaint")
    # vision strip (small dark windows) on one slat? keep clean
    return g


def geo_dock_seal(W=3.45, H=4.1):
    """LOG_DockSeal — foam dock shelter (门封): side & head cushions with hi-vis strips. Pivot at
    opening bottom centre; opening faces -Y."""
    g = Geo("LOG_DockSeal")
    for sx in (-1, 1):
        g.box((sx * (W / 2 + 0.24), -0.32, (H + 0.25) / 2), (0.46, 0.60, H + 0.25), "M_Rubber")
        g.box((sx * (W / 2 + 0.24), -0.14, (H + 0.25) / 2), (0.54, 0.10, H + 0.35), "M_NavyPaint")
        g.box((sx * (W / 2 + 0.06), -0.63, 0.35), (0.09, 0.03, 0.52), "M_YellowPaint")
        g.box((sx * (W / 2 + 0.06), -0.63, H - 0.35), (0.09, 0.03, 0.52), "M_YellowPaint")
    g.box((0, -0.32, H + 0.24), (W + 0.94, 0.60, 0.46), "M_Rubber")
    g.box((0, -0.14, H + 0.46), (W + 1.02, 0.10, 0.12), "M_NavyPaint")
    g.box((0, -0.55, H + 0.02), (W + 0.2, 0.16, 0.30), "M_NavyPaint")
    return g


def geo_dock_light():
    """LOG_DockLight — 1.6 m LED dock light bar with housing. Pivot centre, faces -Y."""
    g = Geo("LOG_DockLight")
    g.box((0, 0.03, 0), (1.74, 0.20, 0.09), "M_SteelDark")
    g.box((0, -0.075, 0), (1.60, 0.035, 0.075), "M_LightWarm")
    g.box((0, 0.03, 0.09), (0.5, 0.26, 0.05), "M_SteelGalv")
    return g


def geo_bollard():
    """LOG_Bollard — yellow steel safety bollard with black bands. Pivot bottom centre."""
    g = Geo("LOG_Bollard")
    g.cyl((0, 0, 0), (0, 0, 0.05), 0.20, "M_SteelGalv", seg=12)
    g.cyl((0, 0, 0.05), (0, 0, 1.04), 0.086, "M_YellowPaint", seg=12)
    for zz in (0.32, 0.60, 0.88):
        g.cyl((0, 0, zz - 0.06), (0, 0, zz + 0.06), 0.091, "M_Rubber", seg=12)
    g.sphere((0, 0, 1.055), 0.086, "M_YellowPaint", seg=12, rings=6)
    return g


def geo_dock_bumper():
    """LOG_DockBumper — rubber dock bumper on steel face plate. Pivot at centre of mounting face."""
    g = Geo("LOG_DockBumper")
    g.box((0, 0.0, 0), (0.98, 0.05, 0.50), "M_SteelDark")
    g.box((0, -0.15, 0), (0.86, 0.26, 0.40), "M_Rubber")
    g.box((0, -0.285, 0), (0.56, 0.025, 0.11), "M_YellowPaint")
    for sx in (-1, 1):
        g.cyl((sx * 0.36, 0.02, 0.16), (sx * 0.36, -0.06, 0.16), 0.034, "M_SteelGalv", seg=6)
    return g


# ============================================================================ kit: facade / signage
def geo_glass_curtain(W=2.0, H=4.0):
    """LOG_GlassCurtain — 2 m alu curtain-wall module: dark mullions, reflective pane, transom.
    Pivot bottom centre; faces -Y."""
    g = Geo("LOG_GlassCurtain")
    g.box((0, 0, H / 2), (W - 0.10, 0.035, H - 0.10), "M_GlassBlue")
    for sx in (-1, 1):
        g.box((sx * (W / 2 - 0.045), -0.02, H / 2), (0.09, 0.17, H), "M_SteelDark")
    g.box((0, -0.02, 0.05), (W, 0.17, 0.10), "M_SteelDark")
    g.box((0, -0.02, H - 0.05), (W, 0.17, 0.10), "M_SteelDark")
    g.box((0, -0.02, H * 0.52), (W - 0.12, 0.12, 0.07), "M_SteelDark")
    return g


def geo_white_panel(w=3.0, h=3.0):
    """LOG_WhitePanel — white ACM wall cassette with edge trim. Pivot bottom centre."""
    g = Geo("LOG_WhitePanel")
    g.box((0, 0, h / 2), (w, 0.08, h), "M_WhitePanel")
    for sx in (-1, 1):
        g.box((sx * (w / 2 - 0.03), -0.02, h / 2), (0.06, 0.12, h), "M_SteelDark")
    g.box((0, -0.02, 0.035), (w, 0.12, 0.07), "M_SteelDark")
    g.box((0, -0.02, h - 0.035), (w, 0.12, 0.07), "M_SteelDark")
    return g


def geo_trim_band(L=3.0, h=0.62, mat="M_NavyPaint", d=0.16):
    """LOG_BlueBand / LOG_OrangeBand — projecting colour band module, pivot centre, along X."""
    g = Geo("LOG_TrimBand")
    g.box((0, 0, 0), (L, d, h), mat)
    g.box((0, -d / 2 - 0.015, h / 2 - 0.035), (L, 0.035, 0.07), mat)
    g.box((0, -d / 2 - 0.015, -h / 2 + 0.035), (L, 0.035, 0.07), mat)
    return g


def geo_coldroom_door():
    """LOG_ColdRoomDoor — insulated cold-store door with stainless frame, gasket, porthole & handle.
    Pivot bottom centre; faces -Y."""
    g = Geo("LOG_ColdRoomDoor")
    g.box((0, 0, 1.35), (1.70, 0.20, 2.50), "M_SteelGalv")
    g.box((0, -0.085, 1.33), (1.42, 0.12, 2.26), "M_WhitePaint")
    g.box((0, -0.15, 0.10), (1.46, 0.045, 0.20), "M_SteelGalv")
    g.box((0, -0.155, 1.30), (1.22, 0.025, 1.86), "M_ColdPanelGrey")
    # porthole
    g.cyl((0, -0.155, 1.95), (0, -0.20, 1.95), 0.20, "M_SteelGalv", seg=20)
    g.cyl((0, -0.20, 1.95), (0, -0.21, 1.95), 0.15, "M_GlassBlue", seg=20)
    # handle & hinges
    g.cyl((0.53, -0.19, 1.05), (0.53, -0.19, 1.55), 0.035, "M_SteelGalv", seg=10)
    for zz in (0.55, 1.30, 2.05):
        g.box((0.70, -0.17, zz), (0.10, 0.16, 0.30), "M_SteelGalv")
    g.box((0, -0.20, 0.55), (0.36, 0.02, 0.22), "M_YellowPaint")
    g.box((0, -0.212, 0.55), (0.20, 0.01, 0.05), "M_SteelDark")
    return g


def geo_sign_rect(w, h, face_mat, back_mat="M_NavyDark", border=0.11, th=0.14):
    """LOG_Sign_* — rectangular signboard, pivot centre, face -Y."""
    g = Geo("LOG_Sign")
    g.box((0, th * 0.5, 0), (w + border * 2, th, h + border * 2), back_mat)
    g.box((0, -0.01, h / 2 + border * 0.55), (w + border * 2 + 0.02, 0.05, 0.045), "M_SteelGalv")
    g.box((0, -0.01, -h / 2 - border * 0.55), (w + border * 2 + 0.02, 0.05, 0.045), "M_SteelGalv")
    g.text_quad((0, -0.024, 0), w, h, face_mat, facing="-Y")
    # hidden mounting cleats
    for sx in (-1, 1):
        g.box((sx * w * 0.36, th + 0.03, 0), (0.12, 0.08, h * 0.7), "M_SteelDark")
    return g


def geo_logo(size=1.5):
    """LOG_Logo — illuminated-style Shanhai emblem panel. Pivot centre, faces -Y."""
    g = Geo("LOG_Logo")
    g.box((0, 0.04, 0), (size + 0.10, 0.12, size + 0.10), "M_NavyDark")
    g.text_quad((0, -0.024, 0), size, size, "M_LogoShanhai", facing="-Y")
    g.box((0, -0.035, size / 2 + 0.04), (size + 0.16, 0.05, 0.05), "M_SteelGalv")
    g.box((0, -0.035, -size / 2 - 0.04), (size + 0.16, 0.05, 0.05), "M_SteelGalv")
    return g


def geo_sign_totem():
    """LOG_Sign_Totem — 2.0 m pylon sign with orange cap, concrete plinth. Pivot bottom centre, faces -Y."""
    g = Geo("LOG_Sign_Totem")
    g.box((0, 0, 0.17), (2.55, 0.86, 0.34), "M_Concrete")
    g.box((0, 0, 0.36), (2.30, 0.52, 0.10), "M_NavyDark")
    g.box((0, 0, 2.72), (2.04, 0.30, 4.42), "M_NavyPaint")
    g.box((0, 0, 4.95), (2.10, 0.36, 0.12), "M_OrangePaint")
    g.text_quad((0, -0.156, 2.72), 1.90, 3.80, "M_SignYunlingTotem", facing="-Y")
    for sx in (-1, 1):
        g.box((sx * 0.93, -0.17, 2.80), (0.05, 0.05, 3.9), "M_SteelGalv")
    return g


def geo_pallet_stack():
    """LOG_PalletStack — timber pallet + stacked cartons & blue totes. Pivot bottom centre."""
    g = Geo("LOG_PalletStack")
    # pallet
    for sx in (-0.52, 0.0, 0.52):
        g.box((sx, 0, 0.055), (0.12, 1.0, 0.11), "M_WoodPallet")
    for k in range(5):
        g.box((0, -0.42 + k * 0.21, 0.13), (1.18, 0.16, 0.035), "M_WoodPallet")
    # cartons layer 1 (3 x 2) & layer 2 (3 x 2)
    for layer, zc in enumerate((0.37, 0.78)):
        for ix in range(3):
            for iy in range(2):
                xx = -0.38 + ix * 0.38
                yy = -0.22 + iy * 0.44
                g.box((xx, yy, zc), (0.35, 0.40, 0.39), "M_Cardboard")
                g.box((xx, yy, zc + 0.198), (0.07, 0.405, 0.012), "M_Tape")
    # 2 blue plastic crates on top
    for sx in (-0.2, 0.22):
        g.box((sx, 0.0, 1.075), (0.38, 0.56, 0.20), "M_SteelBlue")
        g.box((sx, 0.0, 1.18), (0.40, 0.58, 0.03), "M_NavyDark")
    return g


def geo_condenser():
    """LOG_Condenser — rooftop refrigeration condenser (3.2 x 1.8 x 2.0 m) with twin fans, coils, pipes.
    Pivot bottom centre."""
    g = Geo("LOG_Condenser")
    # skid & casing
    for sx in (-1, 1):
        g.box((sx * 1.25, 0, 0.09), (0.16, 1.86, 0.18), "M_SteelGalv")
    g.box((0, 0, 1.02), (3.16, 1.78, 1.68), "M_WhitePaint")
    g.box((0, 0, 1.89), (3.24, 1.86, 0.12), "M_ColdPanelGrey")
    g.box((0, -0.905, 1.02), (3.04, 0.05, 1.50), "M_ColdPanelGrey")
    # twin top fans
    for sx in (-0.74, 0.74):
        g.cyl((sx, 0, 1.95), (sx, 0, 2.08), 0.68, "M_SteelDark", seg=20)
        g.cyl((sx, 0, 1.955), (sx, 0, 1.975), 0.60, "M_ColdPanelGrey", seg=20)
        for k in range(5):
            a = 2 * pi * k / 5
            g.box((sx + cos(a) * 0.30, sin(a) * 0.30, 2.02), (0.58, 0.13, 0.025), "M_SteelGalv", rot=(0, 0, a))
        g.cyl((sx, 0, 2.05), (sx, 0, 2.13), 0.10, "M_SteelGalv", seg=10)
    # coil louvres on both sides
    for sx in (-1, 1):
        for k in range(9):
            g.box((sx * 1.595, 0, 0.40 + k * 0.145), (0.04, 1.45, 0.075), "M_ColdPanelGrey")
    # pipes & control box
    for k in range(2):
        g.cyl((1.55, -0.55 + k * 0.22, 0.55), (1.78, -0.55 + k * 0.22, 0.55), 0.055, "M_SteelGalv", seg=10)
        g.cyl((1.78, -0.55 + k * 0.22, 0.55), (1.78, -0.55 + k * 0.22, 1.35), 0.055, "M_SteelGalv", seg=10)
    g.box((-1.50, -0.82, 1.15), (0.28, 0.24, 0.42), "M_SteelDark")
    g.box((1.40, -0.82, 1.35), (0.36, 0.18, 0.26), "M_NavyPaint")
    return g


def geo_light_pole(H=9.0):
    """LOG_LightPole — 9 m galvanised high-mast LED light pole (4 heads, crossarm). Pivot bottom centre."""
    g = Geo("LOG_LightPole")
    g.box((0, 0, 0.10), (0.62, 0.62, 0.20), "M_Concrete")
    g.box((0, 0, 0.24), (0.46, 0.46, 0.08), "M_SteelGalv")
    g.cyl((0, 0, 0.28), (0, 0, 0.72), 0.18, "M_SteelGalv", seg=12, r2=0.145)
    g.cyl((0, 0, 0.66), (0, 0, H), 0.135, "M_SteelGalv", seg=12, r2=0.07)
    g.box((0, 0, H - 0.10), (3.0, 0.11, 0.12), "M_SteelGalv")
    for k, xx in enumerate((-1.20, -0.42, 0.42, 1.20)):
        g.box((xx, 0, H - 0.17), (0.58, 0.34, 0.10), "M_SteelDark")
        g.box((xx, 0, H - 0.225), (0.47, 0.26, 0.03), "M_LightWarm")
    g.sphere((0, 0, H + 0.06), 0.09, "M_SteelGalv", seg=10, rings=6)
    return g


def geo_louver(w=2.0, h=1.2):
    """LOG_Louver — wall louver intake grille with angled slats. Pivot centre, faces -Y."""
    g = Geo("LOG_Louver")
    g.box((0, 0.02, 0), (w, 0.08, h), "M_ColdPanelGrey")
    for sx in (-1, 1):
        g.box((sx * (w / 2 - 0.04), -0.03, 0), (0.08, 0.13, h), "M_NavyPaint")
    for sz in (-1, 1):
        g.box((0, -0.03, sz * (h / 2 - 0.04)), (w, 0.13, 0.08), "M_NavyPaint")
    for k in range(10):
        zz = -h / 2 + 0.11 + k * (h - 0.22) / 9.0
        g.box((0, -0.04, zz), (w - 0.10, 0.10, 0.075), "M_SteelDark", rot=(-0.55, 0, 0))
    return g


def geo_guardrail(L=3.0):
    """LOG_GuardRail — 3 m galvanised W-beam guardrail with 2 posts. Pivot bottom centre, along X."""
    g = Geo("LOG_GuardRail")
    for sx in (-1, 1):
        g.box((sx * (L / 2 - 0.25), 0, 0.42), (0.11, 0.11, 0.84), "M_SteelGalv")
        g.box((sx * (L / 2 - 0.25), 0, 0.02), (0.30, 0.26, 0.04), "M_SteelGalv")
        g.cyl((sx * (L / 2 - 0.25), -0.045, 0.74), (sx * (L / 2 - 0.25), -0.075, 0.74), 0.05, "M_SteelGalv", seg=8)
    g.box((0, -0.085, 0.64), (L, 0.055, 0.14), "M_SteelGalv")
    g.box((0, -0.07, 0.52), (L, 0.05, 0.10), "M_SteelGalv")
    g.box((0, -0.055, 0.76), (L, 0.05, 0.12), "M_SteelGalv")
    return g


def geo_container(L=12.19, W=2.44, H=2.59, side_mat="M_ContNavy", solid="M_NavyPaint", doors=True):
    """LOG_Container — 40 ft HC shipping container: corrugated livery sides, corner posts, roof ribs,
    door lock rods & handles. Pivot bottom centre; long axis X; livery side faces +/-Y."""
    g = Geo("LOG_Container")
    g.box((0, 0, H / 2), (L - 0.12, W - 0.05, H - 0.12), solid)
    # livery sides (explicit 0..1 UV so text is never mirrored)
    g.text_quad((0, -W / 2 - 0.008, H / 2), L, H, side_mat, facing="-Y")
    g.text_quad((0, W / 2 + 0.008, H / 2), L, H, side_mat, facing="+Y")
    # corner posts, top/bottom rails
    for sx in (-1, 1):
        for sy in (-1, 1):
            g.box((sx * (L / 2 - 0.085), sy * (W / 2 - 0.08), H / 2), (0.17, 0.17, H), solid)
        g.box((sx * (L / 2 - 0.05), 0, H - 0.085), (0.10, W - 0.2, 0.15), solid)
        g.box((sx * (L / 2 - 0.05), 0, 0.085), (0.10, W - 0.2, 0.15), solid)
    for sy in (-1, 1):
        g.box((0, sy * (W / 2 - 0.065), H - 0.075), (L - 0.2, 0.13, 0.13), solid)
        g.box((0, sy * (W / 2 - 0.065), 0.075), (L - 0.2, 0.13, 0.13), solid)
    # roof ribs
    for k in range(6):
        g.box((-L / 2 + 1.0 + k * (L - 2.0) / 5.0, 0, H - 0.035), (0.10, W - 0.32, 0.07), solid)
    if doors:
        for sx in (-1, 1):
            xd = sx * (L / 2 + 0.035)
            g.box((xd, 0, H / 2), (0.06, W - 0.16, H - 0.34), solid)
            for yy in (-0.78, -0.26, 0.26, 0.78):
                g.cyl((xd + sx * 0.045, yy, 0.22), (xd + sx * 0.045, yy, H - 0.22), 0.028, "M_SteelGalv", seg=8)
                g.box((xd + sx * 0.07, yy, 0.62), (0.04, 0.24, 0.06), "M_SteelGalv")
            g.box((xd + sx * 0.08, 0, H - 0.42), (0.05, W - 0.26, 0.10), "M_SteelGalv")
    return g


# ============================================================================ kit registry
KIT_BUILDERS = [
    ("LOG_SteelColumn", lambda: geo_steel_column()),
    ("LOG_BoxGirder", lambda: geo_box_girder()),
    ("LOG_CorrugatedPanel", lambda: geo_corrugated_panel()),
    ("LOG_RoofPanel", lambda: geo_roof_panel()),
    ("LOG_RoofPurlin", lambda: geo_roof_purlin()),
    ("LOG_DockPlatform", lambda: geo_dock_platform()),
    ("LOG_DockCanopy", lambda: geo_dock_canopy()),
    ("LOG_RollerDoor", lambda: geo_roller_door()),
    ("LOG_DockSeal", lambda: geo_dock_seal()),
    ("LOG_DockLight", lambda: geo_dock_light()),
    ("LOG_Bollard", lambda: geo_bollard()),
    ("LOG_DockBumper", lambda: geo_dock_bumper()),
    ("LOG_GlassCurtain", lambda: geo_glass_curtain()),
    ("LOG_WhitePanel", lambda: geo_white_panel()),
    ("LOG_BlueBand", lambda: geo_trim_band(mat="M_NavyPaint")),
    ("LOG_OrangeBand", lambda: geo_trim_band(h=0.16, mat="M_OrangePaint")),
    ("LOG_ColdRoomDoor", lambda: geo_coldroom_door()),
    ("LOG_Logo", lambda: geo_logo()),
    ("LOG_PalletStack", lambda: geo_pallet_stack()),
    ("LOG_Condenser", lambda: geo_condenser()),
    ("LOG_LightPole", lambda: geo_light_pole()),
    ("LOG_Louver", lambda: geo_louver()),
    ("LOG_GuardRail", lambda: geo_guardrail()),
    ("LOG_Container", lambda: geo_container()),
    ("LOG_Sign_ColdMain", lambda: geo_sign_rect(21.6, 2.7, "M_SignColdMain")),
    ("LOG_Sign_ColdSide", lambda: geo_sign_rect(14.4, 4.8, "M_SignColdSide")),
    ("LOG_Sign_YunlingMain", lambda: geo_sign_rect(15.6, 3.4, "M_SignYunlingMain")),
    ("LOG_Sign_YunlingCanopy", lambda: geo_sign_rect(11.2, 0.93, "M_SignYunlingCanopy", border=0.05, th=0.08)),
    ("LOG_Sign_Totem", lambda: geo_sign_totem()),
    ("LOG_Sign_Gantry", lambda: geo_sign_rect(7.0, 1.75, "M_SignGantry", border=0.08, th=0.10)),
]

KIT_NOTES = {
    "LOG_SteelColumn": ("bottom centre", "H-section 0.30 x 0.30 x 4.2 m column, base plate + 4 anchor bolts", "steel_blue + galv"),
    "LOG_BoxGirder": ("centre; along X", "6.0 m I-beam, depth 0.46 m, end plates + bolts (scale X for other spans)", "steel_blue"),
    "LOG_CorrugatedPanel": ("bottom centre; faces -Y", "3.0 x 3.0 m insulated cold-white corrugated wall cassette", "cold_panel + galv"),
    "LOG_RoofPanel": ("centre", "4.0 x 1.0 m standing-seam roof sheet", "roof_metal + galv"),
    "LOG_RoofPurlin": ("centre; along X", "3.0 m Z-purlin 0.13 m", "galv"),
    "LOG_DockPlatform": ("bottom centre", "6.0 x 3.2 x 1.2 m concrete platform module, hazard nosing, 2 bumpers", "concrete + hazard + rubber"),
    "LOG_DockCanopy": ("wall-line ground centre; projects -Y", "7.2 x 4.6 m canopy bay, underside 5.50 m, navy fascia, orange stripe, LED bars, 1 left post", "cold_panel_grey + navy + orange + steel"),
    "LOG_RollerDoor": ("opening bottom centre; faces -Y", "3.2 x 3.9 m insulated roll-up door, 12 slats, guide rails, header, seal", "roller_light + navy + rubber"),
    "LOG_DockSeal": ("opening bottom centre; faces -Y", "3.45 x 4.1 m foam dock shelter with hi-vis strips", "rubber + navy + yellow"),
    "LOG_DockLight": ("centre; faces -Y", "1.6 m LED dock light bar, warm emissive strip", "steel_dark + light_warm"),
    "LOG_Bollard": ("bottom centre", "1.1 m yellow steel bollard with black bands", "yellow + rubber + galv"),
    "LOG_DockBumper": ("mounting face centre", "0.86 x 0.26 x 0.40 m rubber bumper on steel plate", "rubber + yellow"),
    "LOG_GlassCurtain": ("bottom centre; faces -Y", "2.0 x 4.0 m alu curtain-wall module, reflective blue glass", "glass_blue + steel_dark"),
    "LOG_WhitePanel": ("bottom centre; faces -Y", "3.0 x 3.0 m white ACM cassette with edge trim", "white_panel + steel_dark"),
    "LOG_BlueBand": ("centre; along X", "3.0 x 0.62 m projecting navy fascia band module", "navy_paint"),
    "LOG_OrangeBand": ("centre; along X", "3.0 x 0.16 m projecting orange accent band module", "orange_paint"),
    "LOG_ColdRoomDoor": ("bottom centre; faces -Y", "1.7 x 2.5 m insulated cold-store door, porthole, handle, hinges", "white + galv + glass"),
    "LOG_Logo": ("centre; faces -Y", "1.5 m Shanhai 'mountain-sun-wave' emblem panel", "logo_shanhai + navy"),
    "LOG_PalletStack": ("bottom centre", "1.2 x 1.0 x 1.23 m pallet with cartons + blue totes", "wood + cardboard + steel_blue"),
    "LOG_Condenser": ("bottom centre", "3.2 x 1.8 x 2.0 m rooftop refrigeration condenser, twin fans, coils, pipes", "white + cold_panel_grey + steel"),
    "LOG_LightPole": ("bottom centre", "9.0 m high-mast pole, crossarm with 4 warm LED heads", "galv + concrete + light_warm"),
    "LOG_Louver": ("centre; faces -Y", "2.0 x 1.2 m intake louver with 10 angled slats", "cold_panel_grey + navy"),
    "LOG_GuardRail": ("bottom centre; along X", "3.0 m W-beam guardrail with 2 posts", "galv"),
    "LOG_Container": ("bottom centre; long axis X", "12.19 x 2.44 x 2.59 m 40 ft HC container, navy SHANHAI livery, lock rods", "container_navy + navy + galv"),
    "LOG_Sign_ColdMain": ("centre; faces -Y", "21.6 x 2.7 m main sign 「山海物流 SHANHAI LOGISTICS · 海港冷链仓」", "sign_cold_main"),
    "LOG_Sign_ColdSide": ("centre; faces -Y", "14.4 x 4.8 m gable sign 「山海物流 · 海港冷链仓」", "sign_cold_side"),
    "LOG_Sign_YunlingMain": ("centre; faces -Y", "15.6 x 3.4 m main sign 「云岭配送中心 YUNLING DISTRIBUTION」", "sign_yunling_main"),
    "LOG_Sign_YunlingCanopy": ("centre; faces -Y", "11.2 x 0.93 m canopy fascia sign 「卸货区 DOCK 01–03」", "sign_yunling_canopy"),
    "LOG_Sign_Totem": ("bottom centre; faces -Y", "2.0 x 5.0 m pylon/totem sign 「云岭配送中心」", "sign_yunling_totem + navy + concrete"),
    "LOG_Sign_Gantry": ("centre; faces -Y", "7.0 x 1.75 m gantry sign 「SHANHAI 山海物流」", "sign_gantry"),
}


# ============================================================================ assembler & helpers
class Assembler:
    def __init__(self, name, mats, collection):
        self.name = name
        self.mats = mats
        self.col = collection
        self.root = mk.make_empty(name, collection)
        self.cache = {}
        self.mesh_count = 0
        self.inst_count = 0

    def add(self, geo, name=None, matrix=None):
        nm = name or geo.name
        obj = mk.realize(geo, self.mats, self.col, name=nm)
        obj.parent = self.root
        obj.matrix_local = matrix if matrix is not None else Matrix.Identity(4)
        self.mesh_count += 1
        self.inst_count += 1
        return obj

    def inst(self, key, geo_fn, name, matrix):
        if key not in self.cache:
            geo = geo_fn()
            obj = mk.realize(geo, self.mats, self.col, name=key)
            obj.parent = self.root
            obj.matrix_local = matrix
            self.cache[key] = obj
            self.mesh_count += 1
            self.inst_count += 1
            return obj
        obj = mk.instance(self.cache[key], name, matrix, parent=self.root, collection=self.col)
        self.inst_count += 1
        return obj

    def stats(self):
        objs = [o for o in self.col.objects if o is not self.root]
        return {"objects": len(objs), "unique_meshes": self.mesh_count,
                "tris": sum(sum(max(0, len(p.vertices) - 2) for p in o.data.polygons) for o in objs)}


UV_FACING = {"-Y": Vector((1, 0, 0)), "+Y": Vector((-1, 0, 0)), "+X": Vector((0, 1, 0)), "-X": Vector((0, -1, 0))}


def uv_quad(g, c, w, h, facing, mat, u0=0.0, v0=0.0, u1=1.0, v1=1.0):
    """Sub-rectangle UV sign quad (for the dock-number atlas)."""
    c = Vector(c); up = Vector((0, 0, 1)); u = UV_FACING[facing]
    bl = c - u * (w / 2) - up * (h / 2); br = c + u * (w / 2) - up * (h / 2)
    tr = c + u * (w / 2) + up * (h / 2); tl = c - u * (w / 2) + up * (h / 2)
    g.add_quad(bl, br, tr, tl, mat, uvs=[(u0, v0), (u1, v0), (u1, v1), (u0, v1)])


def _bal_rect(g, c, w, h, facing, mat, u_inset=0.0):
    g.text_quad(c, w, h, mat, facing=facing)


# ============================================================================ COLD CHAIN WAREHOUSE
def build_coldchain(mats, collection):
    asm = Assembler("ColdChainWarehouse", mats, collection)
    X0, X1 = -26.0, 26.0
    Y0, Y1 = -13.0, 13.0
    EAVE, RIDGE = 10.6, 12.8
    OV = 0.65
    BAYS = [-18.0, -10.8, -3.6, 3.6, 10.8, 18.0]
    PLAT_Z = 1.2
    DOOR_W, DOOR_H = 3.2, 3.9
    PLAT_X = 23.8
    PLAT_FRONT = -16.4
    CANOPY_H = 5.72

    # ---------- 1. shell: walls, gable ends, roof
    g = Geo("ColdChain_Shell")
    # front wall (corrugated white) full face at y=-13, split bands are overlay boxes
    g.add_quad((X0, Y0, 0.9), (X1, Y0, 0.9), (X1, Y0, EAVE), (X0, Y0, EAVE), "M_ColdPanel") if False else None
    # front (facing -Y): CCW seen from -Y -> (x0,z0),(x1,z0),(x1,z1),(x0,z1)
    g.add_quad((X0, Y0, 0.0), (X1, Y0, 0.0), (X1, Y0, EAVE), (X0, Y0, EAVE), "M_ColdPanel")
    # back (facing +Y)
    g.add_quad((X1, Y1, 0.0), (X0, Y1, 0.0), (X0, Y1, EAVE), (X1, Y1, EAVE), "M_ColdPanel")
    # west (-X) and east (+X)
    g.add_quad((X0, Y1, 0.0), (X0, Y0, 0.0), (X0, Y0, EAVE), (X0, Y1, EAVE), "M_ColdPanel")
    g.add_quad((X1, Y0, 0.0), (X1, Y1, 0.0), (X1, Y1, EAVE), (X1, Y0, EAVE), "M_ColdPanel")
    # gable triangles at both ends (z EAVE -> RIDGE at y=0)
    for sx in (-1, 1):
        x = sx * X1
        tri = [(x, -Y1, EAVE), (x, Y1, EAVE), (x, 0, RIDGE)]
        if sx < 0:
            tri = [tri[0], tri[2], tri[1]]
        g.add_poly(tri, "M_ColdPanel")
    # roof: two slopes, eave at |y|=Y1+OV, z=EAVE-0.06; ridge z=RIDGE+0.02
    hw = X1 + OV
    hd = Y1 + OV
    for sy in (-1, 1):
        ys = sy * hd
        for i in range(8):
            xa, xb = -hw + 2 * hw * i / 8, -hw + 2 * hw * (i + 1) / 8
            if sy > 0:
                # +Y slope: normal up & +Y
                g.add_quad((xa, 0, RIDGE + 0.02), (xa, ys, EAVE - 0.05), (xb, ys, EAVE - 0.05), (xb, 0, RIDGE + 0.02), "M_RoofMetal")
            else:
                g.add_quad((xa, 0, RIDGE + 0.02), (xb, 0, RIDGE + 0.02), (xb, ys, EAVE - 0.05), (xa, ys, EAVE - 0.05), "M_RoofMetal")
        # eave gutter
        g.cyl((-hw, ys - sy * 0.02, EAVE - 0.12), (hw, ys - sy * 0.02, EAVE - 0.12), 0.115, "M_SteelGalv", seg=10)
    # standing seam ribs along slope
    for i in range(44):
        xx = -hw + 0.55 + i * (2 * hw - 1.1) / 43.0
        for sy in (-1, 1):
            ln = sqrt(hd * hd + (RIDGE - EAVE) ** 2)
            m = basis((xx, sy * hd / 2, (RIDGE + EAVE) / 2 + 0.07), (1, 0, 0), (0, sy * hd / ln, -(RIDGE - EAVE) / ln), (0, 0, 1))
            g.pushm(m)
            g.box((0, 0, 0), (0.055, ln, 0.055), "M_RoofMetal")
            g.pop()
    # ridge cap
    g.box((0, 0, RIDGE + 0.09), (2 * hw, 0.52, 0.14), "M_SteelGalv")
    # concrete plinth band wrapping the walls
    for sx, yy, ww, dd in [(0, Y0 - 0.05, 2 * X1 + 0.2, 0.11), (0, Y1 + 0.05, 2 * X1 + 0.2, 0.11)]:
        g.box((0, yy, 0.46), (ww, dd, 0.92), "M_Concrete")
    for sx in (-1, 1):
        g.box((sx * (X1 + 0.05), 0, 0.46), (0.11, 2 * Y1 + 0.2, 0.92), "M_Concrete")
        # corner pilasters
        for sy in (-1, 1):
            g.box((sx * (X1 - 0.16), sy * (Y1 - 0.16), EAVE / 2 + 0.15), (0.46, 0.46, EAVE - 0.3), "M_NavyPaint")
    # navy + orange bands: front fascia (tall) and wrap-around sides/back
    g.box((0, Y0 - 0.07, (7.35 + 10.38) / 2), (2 * X1 + 0.16, 0.16, 10.38 - 7.35), "M_NavyPaint")
    g.box((0, Y0 - 0.10, 7.30), (2 * X1 + 0.16, 0.12, 0.11), "M_OrangePaint")
    g.box((0, Y0 - 0.08, 10.46), (2 * X1 + 0.20, 0.18, 0.16), "M_WhitePaint")
    for sx in (-1, 1):
        g.box((sx * (X1 + 0.07), 0, (8.70 + 10.05) / 2), (0.16, 2 * Y1 + 0.16, 10.05 - 8.70), "M_NavyPaint")
        g.box((sx * (X1 + 0.10), 0, 8.62), (0.12, 2 * Y1 + 0.16, 0.12), "M_OrangePaint")
        g.box((sx * (X1 + 0.08), 0, 10.48), (0.18, 2 * Y1 + 0.20, 0.16), "M_WhitePaint")
    g.box((0, Y1 + 0.07, (8.70 + 10.05) / 2), (2 * X1 + 0.16, 0.16, 10.05 - 8.70), "M_NavyPaint")
    g.box((0, Y1 + 0.10, 8.62), (2 * X1 + 0.16, 0.12, 0.12), "M_OrangePaint")
    g.box((0, Y1 + 0.08, 10.48), (2 * X1 + 0.20, 0.18, 0.16), "M_WhitePaint")
    asm.add(g, "ColdChain_ShellWallsRoof")

    # ---------- 2. signage (kit panels)
    asm.inst("LOG_Sign_ColdMain", lambda: geo_sign_rect(21.6, 2.7, "M_SignColdMain"), "Sign_ColdMain",
             mat4((0, Y0 - 0.16, 8.86)))
    # east gable sign, facing +X
    asm.inst("LOG_Sign_ColdSide", lambda: geo_sign_rect(14.4, 4.8, "M_SignColdSide"), "Sign_ColdSide",
             mat4((X1 + 0.17, 0, 7.05), (0, 0, pi / 2)))
    # west gable small logo
    asm.inst("LOG_Logo", geo_logo, "Logo_WestGable", mat4((X0 - 0.17, 0, 8.0), (0, 0, -pi / 2), (2.6, 2.6, 2.6)))

    # ---------- 3. dock platform, apron & markings
    g = Geo("ColdChain_ApronPlatform")
    # platform: x -23.8..23.8, y -16.4..-13.0, z 0..1.2
    g.box((0, (PLAT_FRONT + Y0) / 2, 0.58), (2 * PLAT_X, Y0 - PLAT_FRONT, 1.16), "M_Concrete")
    g.box((0, (PLAT_FRONT + Y0) / 2, 1.16), (2 * PLAT_X + 0.06, (Y0 - PLAT_FRONT) + 0.06, 0.09), "M_Concrete")
    # hazard nosing strip (front face + top front edge)
    g.box((0, PLAT_FRONT - 0.012, 1.10), (2 * PLAT_X, 0.028, 0.165), "M_Hazard")
    g.box((0, PLAT_FRONT + 0.16, 1.215), (2 * PLAT_X, 0.30, 0.032), "M_Hazard")
    # apron asphalt x -30..30, y -28..-13, top 0.06
    g.box((0, -20.5, 0.03), (60.0, 15.0, 0.06), "M_Asphalt")
    # concrete pad in front of docks
    g.box((0, -17.6, 0.062), (49.2, 2.6, 0.012), "M_Concrete")
    # bay guide lines (yellow) & stop bars
    for bx in BAYS:
        for sx in (-1, 1):
            g.box((bx + sx * 1.86, -21.0, 0.073), (0.12, 8.4, 0.012), "M_YellowPaint")
        g.box((bx, -24.9, 0.073), (3.84, 0.14, 0.012), "M_YellowPaint")
    # apron edge kerb
    g.box((0, -28.08, 0.10), (60.1, 0.22, 0.20), "M_Concrete")
    for sx in (-1, 1):
        g.box((sx * 30.08, -20.5, 0.10), (0.22, 15.2, 0.20), "M_Concrete")
    # platform access steps at east end
    for k in range(4):
        zt = 1.2 - 0.30 * (k + 1)
        g.box((24.55 + 0.17 * k + 0.17, -14.6, zt - 0.15), (0.34, 2.2, 0.30), "M_SteelGalv")
    for sy in (-1, 1):
        # handrail stair side (high at the platform end, low at the apron end)
        yy = -14.6 + sy * 1.12
        g.cyl((24.50, yy, 1.78), (25.80, yy, 0.98), 0.035, "M_SteelGalv", seg=8)
        g.cyl((24.50, yy, 0.02), (24.50, yy, 0.80), 0.035, "M_SteelGalv", seg=8)
        g.cyl((25.80, yy, 0.02), (25.80, yy, 0.98), 0.035, "M_SteelGalv", seg=8)
        g.cyl((24.50, yy, 0.80), (25.80, yy, 0.02), 0.050, "M_SteelGalv", seg=8)
    # personnel door + wall lamp on front east
    g.box((25.0, Y0 - 0.07, 2.25), (1.22, 0.12, 2.30), "M_NavyPaint")
    g.box((25.0, Y0 - 0.12, 2.20), (1.02, 0.06, 2.06), "M_SteelBlue")
    g.box((25.0, Y0 - 0.155, 2.62), (0.56, 0.02, 0.42), "M_GlassBlue")
    g.box((25.34, Y0 - 0.17, 2.15), (0.035, 0.05, 0.34), "M_SteelGalv")
    g.box((25.0, Y0 - 0.22, 3.62), (0.56, 0.16, 0.14), "M_SteelDark")
    g.box((25.0, Y0 - 0.26, 3.51), (0.42, 0.10, 0.035), "M_LightWarm")
    g.box((25.0, Y0 - 0.55, 3.72), (1.3, 0.72, 0.08), "M_NavyPaint")
    asm.add(g, "ColdChain_PlatformApronMarkings")

    # ---------- 4. dock doors, seals, canopy bays, lights, dock numbers, bumpers, bollards
    for i, bx in enumerate(BAYS):
        # roller door at wall, bottom at platform top
        asm.inst("ColdChainDoorLight", lambda: geo_roller_door(3.2, 3.9, "M_RollerLight"), "RollerDoor_%02d" % (i + 1),
                 mat4((bx, Y0 - 0.02, PLAT_Z)))
        asm.inst("ColdChainSeal", lambda: geo_dock_seal(3.45, 4.1), "DockSeal_%02d" % (i + 1),
                 mat4((bx, Y0, PLAT_Z)))
        # dock number plate (atlas cell)
        gnum = Geo("ColdChain_DockNum_%d" % (i + 1))
        gnum.box((bx, Y0 - 0.10, PLAT_Z + 3.9 + 0.63), (0.74, 0.08, 0.74), "M_NavyDark")
        uv_quad(gnum, (bx, Y0 - 0.145, PLAT_Z + 3.9 + 0.63), 0.64, 0.64, "-Y", "M_DockNumbers", i / 6.0, 0.0, (i + 1) / 6.0, 1.0)
        asm.add(gnum, "DockNumber_%02d" % (i + 1))
        # canopy bay (one post per bay on left edge) at each bay centre
        asm.inst("ColdChainCanopy", lambda: geo_dock_canopy(7.2, 4.6, CANOPY_H), "DockCanopy_%02d" % (i + 1),
                 mat4((bx, Y0, 0)))
        # two extra LED bars under the canopy at bay centre (kit instances)
        for j, yy in enumerate((-15.1, -14.2)):
            asm.inst("ColdChainDockLight", geo_dock_light, "DockLight_%02d_%d" % (i + 1, j + 1),
                     mat4((bx, Y0 - 2.2, CANOPY_H - 0.32)))
        # rubber bumpers on platform front edge (2 per bay)
        for sx in (-1, 1):
            asm.inst("ColdChainBumper", geo_dock_bumper, "DockBumper_%02d_%s" % (i + 1, "L" if sx < 0 else "R"),
                     mat4((bx + sx * 1.35, PLAT_FRONT, 0.84)))
        # bollards: at bay boundaries alternating (protect canopy posts)
    # end post for canopy run (right of last bay)
    asm.inst("ColdChainEndPost", lambda: geo_steel_column(5.52, 0.24), "CanopyEndPost",
             mat4((21.42, Y0 - 4.12 + 0.0, 0)))
    for xx in (-21.38, -14.18, -6.98, 0.22, 7.42, 14.62):
        pass  # posts are part of each canopy bay kit (left edge)
    for k, xx in enumerate([-23.2, -14.4, -7.2, 0.0, 7.2, 14.4, 23.2]):
        asm.inst("ColdChainBollard", geo_bollard, "Bollard_%02d" % (k + 1), mat4((xx, -16.95, 0.07)))
    # pallets near first and last bays (on platform)
    asm.inst("ColdChainPallet", geo_pallet_stack, "PalletStack_01", mat4((-22.2, -15.3, PLAT_Z), (0, 0, 0.10)))
    asm.inst("ColdChainPallet", geo_pallet_stack, "PalletStack_02", mat4((21.9, -15.2, PLAT_Z), (0, 0, -0.12)))
    asm.inst("ColdChainPallet", geo_pallet_stack, "PalletStack_03", mat4((20.8, -15.65, PLAT_Z), (0, 0, 0.05), (0.9, 0.9, 0.9)))

    # ---------- 5. side & back details: cold room door, louvers, downpipes, wall lights
    # west wall cold-room door on a concrete pad
    asm.inst("ColdChain_ColdRoomDoor", geo_coldroom_door, "ColdRoomDoor", mat4((X0 - 0.13, 5.2, 0.30), (0, 0, -pi / 2)))
    g2 = Geo("ColdChain_SideDetails")
    g2.box((X0 - 0.75, 5.2, 0.15), (1.5, 3.4, 0.30), "M_Concrete")
    # small canopy over cold room door
    g2.box((X0 - 0.55, 5.2, 3.25), (1.1, 3.2, 0.12), "M_NavyPaint")
    g2.box((X0 - 1.05, 5.2, 3.17), (0.10, 2.8, 0.05), "M_LightWarm")
    # louver vents on east / west / back walls
    for (lx, ly, lz, rz) in [(X0 - 0.10, -4.0, 6.0, -pi / 2), (X1 + 0.10, -4.0, 6.0, pi / 2), (X1 + 0.10, 5.5, 6.0, pi / 2),
                              (-11.0, Y1 + 0.10, 6.0, pi), (11.0, Y1 + 0.10, 6.0, pi)]:
        asm.inst("ColdChainLouver", geo_louver, "Louver_%+05.1f_%+05.1f" % (lx, ly), mat4((lx, ly, lz), (0, 0, rz)))
    # downpipes at front corners + back
    for xx, yy in [(X0 + 0.9, Y0 - 0.18), (X1 - 0.9, Y0 - 0.18), (X0 + 0.9, Y1 + 0.18), (X1 - 0.9, Y1 + 0.18), (X0 - 0.18, -7.5), (X1 + 0.18, 7.5)]:
        g2.cyl((xx, yy, 0.15), (xx, yy, 10.25), 0.075, "M_SteelGalv", seg=8)
        for zz in (2.5, 5.2, 8.0):
            g2.box((xx, yy, zz), (0.24, 0.24, 0.09), "M_SteelGalv")
        g2.cyl((xx, yy, 10.25), (xx, yy - 0.0, 10.55), 0.075, "M_SteelGalv", seg=8)
    # wall lights along side/back
    for xx, yy in [(X0 - 0.16, -8.5), (X0 - 0.16, 0.0), (X1 + 0.16, -8.5), (X1 + 0.16, 8.0), (-15.0, Y1 + 0.16), (15.0, Y1 + 0.16)]:
        g2.box((xx, yy, 4.6), (0.20, 0.90, 0.12), "M_SteelDark")
        g2.box((xx, yy, 4.50), (0.12, 0.78, 0.035), "M_LightWarm")
    # roof edge safety rail (back)
    for xx in range(-22, 23, 4):
        g2.cyl((xx, Y1 - 0.4, RIDGE - 2.0), (xx, Y1 - 0.4, RIDGE - 1.0), 0.03, "M_SteelGalv", seg=6)
    asm.add(g2, "ColdChain_SideDetailsAndPipes")

    # ---------- 6. rooftop plant: condensers, skylight strips, vents
    for k, (xx, yy) in enumerate([(-17.0, -3.8), (-6.5, -3.8), (4.0, -3.8), (-11.5, 3.9), (8.5, 3.9)]):
        zr = RIDGE - (RIDGE - EAVE) * abs(yy) / Y1
        M = mat4((xx, yy, zr + 0.02), (0, 0, 0), (1.0, 1.0, 1.0))
        asm.inst("ColdChainCondenser", geo_condenser, "RoofCondenser_%02d" % (k + 1), M)
    g3 = Geo("ColdChain_RoofPlant")
    # roof frames under condensers
    for (xx, yy) in [(-17.0, -3.8), (-6.5, -3.8), (4.0, -3.8), (-11.5, 3.9), (8.5, 3.9)]:
        zr = RIDGE - (RIDGE - EAVE) * abs(yy) / Y1
        g3.box((xx, yy, zr + 0.0), (3.5, 2.1, 0.16), "M_SteelGalv")
    # vent stacks
    for (xx, yy) in [(20.0, -4.5), (20.0, 4.5), (-21.0, 4.0), (13.0, -6.5)]:
        zr = RIDGE - (RIDGE - EAVE) * abs(yy) / Y1
        g3.cyl((xx, yy, zr - 0.2), (xx, yy, zr + 1.25), 0.26, "M_SteelGalv", seg=12)
        g3.cyl((xx, yy, zr + 1.25), (xx, yy, zr + 1.50), 0.42, "M_SteelGalv", seg=12, r2=0.10)
    # roof skylight strips on the front slope
    for xx in (-21.5, 21.5):
        zr = RIDGE - (RIDGE - EAVE) * 7.6 / Y1
        g3.box((xx, -7.6, zr + 0.14), (5.2, 0.95, 0.22), "M_SteelGalv")
        g3.box((xx, -7.6, zr + 0.26), (4.8, 0.72, 0.05), "M_GlassWarm2")
    # roof access hatch & rail near condenser cluster
    g3.box((-22.0, 2.0, RIDGE - 0.55), (1.6, 1.6, 0.35), "M_ColdPanelGrey")
    g3.box((-22.0, 2.0, RIDGE - 0.34), (1.75, 1.75, 0.08), "M_NavyPaint")
    for k in range(5):
        xx = -22.0 + k * 2.3
        g3.cyl((xx, -8.2, RIDGE - 1.2), (xx, -8.2, RIDGE - 0.35), 0.032, "M_SteelGalv", seg=6)
    g3.cyl((-22.0, 6.0, RIDGE - 0.6), (-22.0, 6.0, RIDGE + 0.9), 0.035, "M_SteelGalv", seg=6)
    g3.sphere((-22.0, 6.0, RIDGE + 0.95), 0.075, "M_LightRed", seg=8, rings=5)
    asm.add(g3, "ColdChain_RoofPlant")

    # site light poles on the apron corners
    for k, (xx, yy) in enumerate([(-28.6, -26.4), (28.6, -26.4)]):
        asm.inst("ColdChainLightPole", geo_light_pole, "ApronLightPole_%d" % (k + 1), mat4((xx, yy, 0.06)))

    meta = {
        "root": "ColdChainWarehouse", "style": "large-span cold-chain warehouse, corrugated cold-white + navy/orange bands",
        "axis": "origin at ground centre of building footprint; FRONT (docks/sign) faces glTF +Z (Blender -Y); +X right",
        "building_footprint_m": [52.0, 26.0], "eave_height_m": EAVE, "ridge_height_m": RIDGE,
        "overall_incl_roof_plant_m": round(RIDGE + 2.1, 2),
        "apron_extent_m": {"x": [-30.0, 30.0], "y": [-28.0, -13.0], "top_z": 0.06},
        "dock_platform": {"top_z_m": 1.2, "x": [-23.8, 23.8], "y": [-16.4, -13.0], "depth_m": 3.4},
        "dock_bays": [{"id": "%02d" % (i + 1), "x_m": bx, "door_w_m": DOOR_W, "door_h_m": DOOR_H,
                       "door_bottom_z_m": PLAT_Z, "truck_rear_y_m": -16.4, "dock_point_m": [bx, -20.0, 0.07],
                       "dock_point_gltf": [bx, 0.07, 20.0]} for i, bx in enumerate(BAYS)],
        "canopy": {"underside_m": round(CANOPY_H - 0.22, 2), "projection_m": 4.6, "bay_pitch_m": 7.2},
        "signage": ["front main sign 21.6 x 2.7 m at z=8.86 (pivot x=0)", "east gable sign 14.4 x 4.8 m facing +X",
                    "roof plant: 5 condensers (3.2 x 1.8 x 2.0 m), 4 vent stacks, 2 skylight strips; apron light poles 9 m x2"],
        "tris_breakdown_note": "46 shell/roof/wall/band meshes built from rules + 30 kit instances (6 doors, 6 seals, 6 canopy bays, 12 dock lights, 12 bumpers, 7 bollards, 5 condensers, 3 pallets, 2 light poles, etc.)",
        "clear_heights_m": {"under_canopy_above_apron": round(CANOPY_H - 0.22, 2), "under_canopy_above_platform": round(CANOPY_H - 0.22 - PLAT_Z, 2)},
    }
    return asm, meta


# ============================================================================ YUNLING DEPOT
def build_yunling(mats, collection):
    asm = Assembler("YunlingDepot", mats, collection)
    X0, X1 = -19.0, 19.0
    Y0, Y1 = -11.0, 11.0
    H = 10.2
    PLAT_Z = 1.2
    BAYS = [9.2, 12.8, 16.4]
    DOOR_W, DOOR_H = 3.2, 3.8
    PLAT_X0, PLAT_X1 = 6.4, 18.95
    PLAT_FRONT = -14.4

    # ---------- 1. shell (white panel walls, flat roof w/ parapet)
    g = Geo("Yunling_Shell")
    g.add_quad((X0, Y0, 0.0), (X1, Y0, 0.0), (X1, Y0, H), (X0, Y0, H), "M_WhitePanel")
    g.add_quad((X1, Y1, 0.0), (X0, Y1, 0.0), (X0, Y1, H), (X1, Y1, H), "M_WhitePanel")
    g.add_quad((X0, Y1, 0.0), (X0, Y0, 0.0), (X0, Y0, H), (X0, Y1, H), "M_WhitePanel")
    g.add_quad((X1, Y0, 0.0), (X1, Y1, 0.0), (X1, Y1, H), (X1, Y0, H), "M_WhitePanel")
    # roof slab + parapet
    g.box((0, 0, H + 0.10), (2 * X1 + 0.36, 2 * Y1 + 0.36, 0.22), "M_ColdPanelGrey")
    for yy in (Y0 - 0.19, Y1 + 0.19):
        g.box((0, yy, H + 0.44), (2 * X1 + 0.5, 0.38, 0.62), "M_WhitePaint")
        g.box((0, yy, H + 0.80), (2 * X1 + 0.58, 0.48, 0.10), "M_NavyPaint")
    for sx in (-1, 1):
        g.box((sx * (X1 + 0.19), 0, H + 0.44), (0.38, 2 * Y1 + 0.46, 0.62), "M_WhitePaint")
        g.box((sx * (X1 + 0.19), 0, H + 0.80), (0.48, 2 * Y1 + 0.56, 0.10), "M_NavyPaint")
    # base plinth
    for yy, sy in ((Y0 - 0.05, -1), (Y1 + 0.05, 1)):
        g.box((0, yy, 0.40), (2 * X1 + 0.16, 0.12, 0.80), "M_Concrete")
    for sx in (-1, 1):
        g.box((sx * (X1 + 0.05), 0, 0.40), (0.12, 2 * Y1 + 0.16, 0.80), "M_Concrete")
    # navy band wrapping (front, sides, back) + orange pinstripe
    g.box((0, Y0 - 0.07, (8.55 + 10.15) / 2), (2 * X1 + 0.20, 0.16, 10.15 - 8.55), "M_NavyPaint")
    g.box((0, Y0 - 0.10, 8.46), (2 * X1 + 0.20, 0.12, 0.13), "M_OrangePaint")
    for sx in (-1, 1):
        g.box((sx * (X1 + 0.07), 0, (8.55 + 10.15) / 2), (0.16, 2 * Y1 + 0.18, 10.15 - 8.55), "M_NavyPaint")
        g.box((sx * (X1 + 0.10), 0, 8.46), (0.12, 2 * Y1 + 0.18, 0.13), "M_OrangePaint")
    g.box((0, Y1 + 0.07, (8.55 + 10.15) / 2), (2 * X1 + 0.18, 0.16, 10.15 - 8.55), "M_NavyPaint")
    g.box((0, Y1 + 0.10, 8.46), (2 * X1 + 0.18, 0.12, 0.13), "M_OrangePaint")
    # white corner pilasters (hide band joints) + thin orange fins
    for sx in (-1, 1):
        for sy in (-1, 1):
            g.box((sx * (X1 - 0.20), sy * (Y1 - 0.20), H / 2 + 0.2), (0.56, 0.56, H - 0.4), "M_WhitePaint")
            g.box((sx * (X1 - 0.20), sy * (Y1 - 0.20), 8.9), (0.60, 0.60, 0.56), "M_NavyPaint")
    # horizontal reveal line on white wall at z=3.55 (front right of lobby)
    g.box(((5.3 + X1) / 2, Y0 - 0.03, 3.55), (X1 - 5.3 - 0.4, 0.06, 0.06), "M_SteelDark")
    g.box(((5.3 + X1) / 2, Y0 - 0.025, 7.02), (X1 - 5.3 - 0.4, 0.05, 0.05), "M_OrangePaint")
    # office strip windows (front, between lobby and docks)
    for k, wx in enumerate((-3.4, 0.0, 3.4)):
        g.box((wx, Y0 - 0.06, 2.02), (2.55, 0.12, 1.58), "M_SteelDark")
        g.box((wx, Y0 - 0.13, 2.02), (2.34, 0.04, 1.36), "M_GlassWarm2" if k != 1 else "M_GlassBlue")
        for dx in (-0.78, 0.0, 0.78):
            g.box((wx + dx, Y0 - 0.155, 2.02), (0.05, 0.025, 1.38), "M_SteelDark")
        g.box((wx, Y0 - 0.155, 2.02), (2.36, 0.025, 0.045), "M_SteelDark")
    # small personnel entrance right of windows
    g.box((5.02, Y0 - 0.06, 1.34), (1.24, 0.12, 2.48), "M_OrangePaint")
    g.box((5.02, Y0 - 0.125, 1.34), (0.98, 0.05, 2.22), "M_SteelBlue")
    g.box((5.02, Y0 - 0.16, 1.78), (0.56, 0.02, 0.74), "M_GlassWarm")
    g.box((5.36, Y0 - 0.17, 1.30), (0.035, 0.05, 0.36), "M_SteelGalv")
    # small canopy over staff door
    g.box((5.02, Y0 - 0.52, 2.86), (1.9, 1.12, 0.10), "M_NavyPaint")
    g.box((5.02, Y0 - 1.04, 2.81), (1.6, 0.07, 0.035), "M_LightWarm")
    # roof membrane
    g.box((0, 0, H + 0.225), (2 * X1 - 0.3, 2 * Y1 - 0.3, 0.02), "M_ColdPanelGrey")
    asm.add(g, "Yunling_ShellWallsRoofParapet")

    # ---------- 2. lobby glass curtain wall (double-height) with warm ground floor & doors
    g = Geo("Yunling_LobbyGlass")
    LX0, LX1 = -17.4, -5.8
    LZ0, LZ1 = 0.20, 7.00
    GY = Y0 - 0.075
    nbay = 6
    bw = (LX1 - LX0) / nbay
    # backing/interior: warm glow planes behind panes for depth
    g.add_quad((LX0 + 0.08, Y0 + 0.02, LZ0), (LX0 + 0.08, Y0 + 0.02, LZ0), (LX0 + 0.08, Y0 + 0.02, LZ0), (LX0 + 0.08, Y0 + 0.02, LZ0), "M_NavyDark") if False else None
    # central entrance recess: dark navy portal
    for i in range(nbay):
        xa, xb = LX0 + i * bw, LX0 + (i + 1) * bw
        xc = (xa + xb) / 2
        # ground-floor pane
        pmat = "M_GlassWarm2" if i in (2, 3) else "M_GlassWarm"
        g.box((xc, GY, 0.34 + (3.42 - 0.34) / 2), (bw - 0.16, 0.035, 3.42 - 0.34), pmat)
        # upper-floor pane
        umat = "M_GlassWarm2" if i in (0, 2, 4) else "M_GlassBlue"
        g.box((xc, GY, 3.68 + (6.86 - 3.68) / 2), (bw - 0.16, 0.035, 6.86 - 3.68), umat)
    # mullions
    for i in range(nbay + 1):
        xx = LX0 + i * bw
        g.box((xx, GY - 0.05, (LZ0 + LZ1) / 2), (0.13, 0.22, LZ1 - LZ0 + 0.06), "M_SteelDark")
    # transoms: sill, floor line, head, top & 1 intermediate each storey
    for zz, hh, dd in [(LZ0 + 0.06, 0.16, 0.24), (3.55, 0.20, 0.26), (LZ1 - 0.07, 0.18, 0.24), (1.86, 0.07, 0.16), (5.30, 0.07, 0.16)]:
        g.box(((LX0 + LX1) / 2, GY - 0.05, zz), (LX1 - LX0 + 0.16, dd, hh), "M_SteelDark")
    # entrance double door: frames, pull handles, step
    for dxx in (-12.66, -11.58):
        # door frame inset
        g.box((dxx, GY - 0.075, 1.62), (0.08, 0.12, 2.42), "M_SteelDark")
    g.box((-11.58, GY - 0.075, 2.86), (1.20, 0.12, 0.09), "M_SteelDark")
    for hxx in (-12.34, -11.90):
        g.cyl((hxx, GY - 0.15, 1.18), (hxx, GY - 0.15, 2.06), 0.032, "M_SteelGalv", seg=8)
        for zz in (1.24, 2.0):
            g.cyl((hxx, GY - 0.15, zz), (hxx, GY - 0.08, zz), 0.022, "M_SteelGalv", seg=6)
    # warm strip above door
    g.box((-11.6, GY - 0.17, 3.05), (2.6, 0.06, 0.07), "M_LightWarm")
    # entrance steps (2) + paving
    for k, (zz, ww, dd) in enumerate([(0.09, 6.4, 1.6), (0.18, 5.6, 1.0)]):
        g.box((-11.6, Y0 - 0.85 - 0.02 * k, zz / 2), (ww, dd, zz), "M_Concrete")
    # entrance canopy
    g.box((-11.6, Y0 - 2.05, 3.72), (7.6, 4.4, 0.24), "M_NavyPaint")
    g.box((-11.6, Y0 - 2.05, 3.855), (7.6, 4.4, 0.035), "M_RoofMetal")
    g.box((-11.6, Y0 - 4.27, 3.70), (7.66, 0.10, 0.32), "M_OrangePaint")
    g.box((-11.6, Y0 - 4.20, 3.53), (6.8, 0.10, 0.035), "M_LightWarm")
    for sx in (-1, 1):
        g.cyl((-11.6 + sx * 3.45, Y0 - 4.05, 0.0), (-11.6 + sx * 3.45, Y0 - 4.05, 3.60), 0.065, "M_NavyPaint", seg=10)
        g.cyl((-11.6 + sx * 3.45, Y0 - 4.05, 0.0), (-11.6 + sx * 3.45, Y0 - 4.05, 0.08), 0.15, "M_SteelGalv", seg=10)
    # white portal columns around lobby
    for sx, xx in [(-1, LX0 - 0.26), (1, LX1 + 0.26)]:
        g.box((xx, Y0 - 0.16, 3.60), (0.52, 0.36, 6.84), "M_WhitePaint")
    asm.add(g, "Yunling_LobbyGlassCurtainWall")

    # ---------- 3. sign fascia + main sign + logo + canopy sign
    g = Geo("Yunling_SignFascia")
    g.box((-2.6, Y0 - 0.20, 8.55), (16.3, 0.34, 3.50), "M_NavyPaint")
    g.box((-2.6, Y0 - 0.385, 10.31), (16.34, 0.06, 0.08), "M_SteelGalv")
    g.box((-2.6, Y0 - 0.385, 6.80), (16.34, 0.06, 0.08), "M_OrangePaint")
    asm.add(g, "Yunling_SignFascia")
    asm.inst("LOG_Sign_YunlingMain", lambda: geo_sign_rect(15.6, 3.4, "M_SignYunlingMain"), "Sign_YunlingMain",
             mat4((-2.6, Y0 - 0.42, 8.57)))
    asm.inst("LOG_Logo", geo_logo, "Logo_EastWall", mat4((X1 + 0.17, 0.0, 6.35), (0, 0, pi / 2), (2.1, 2.1, 2.1)))

    # ---------- 4. right-side loading zone: platform, doors, seals, canopy, lights, signage
    g = Geo("Yunling_DockPlatformApron")
    # dock platform x 6.4..18.95, y -14.4..-11, top 1.2
    g.box(((PLAT_X0 + PLAT_X1) / 2, (PLAT_FRONT + Y0) / 2, 0.58), (PLAT_X1 - PLAT_X0, Y0 - PLAT_FRONT, 1.16), "M_Concrete")
    g.box(((PLAT_X0 + PLAT_X1) / 2, (PLAT_FRONT + Y0) / 2, 1.16), (PLAT_X1 - PLAT_X0 + 0.06, Y0 - PLAT_FRONT + 0.06, 0.09), "M_Concrete")
    g.box(((PLAT_X0 + PLAT_X1) / 2, PLAT_FRONT - 0.012, 1.10), (PLAT_X1 - PLAT_X0, 0.028, 0.165), "M_Hazard")
    g.box(((PLAT_X0 + PLAT_X1) / 2, PLAT_FRONT + 0.16, 1.215), (PLAT_X1 - PLAT_X0, 0.30, 0.032), "M_Hazard")
    # apron: asphalt x -26..24, y -24..-11, top 0.06; concrete pads
    g.box((-1.0, -17.5, 0.03), (50.0, 13.0, 0.06), "M_Asphalt")
    g.box(((PLAT_X0 + PLAT_X1) / 2, -17.2, 0.061), (PLAT_X1 - PLAT_X0 + 0.6, 5.2, 0.012), "M_Concrete")
    # forecourt walkway
    g.box((-11.6, -15.4, 0.066), (4.8, 7.2, 0.012), "M_Concrete")
    g.box((-11.6, -19.2, 0.061), (8.0, 1.6, 0.012), "M_Concrete")
    # bay guide lines
    for bx in BAYS:
        for sx in (-1, 1):
            g.box((bx + sx * 1.90, -19.2, 0.072), (0.12, 6.0, 0.012), "M_YellowPaint")
        g.box((bx, -22.0, 0.072), (3.92, 0.14, 0.012), "M_YellowPaint")
    # kerbs around apron outer edge
    g.box((-1.0, -24.10, 0.10), (50.0, 0.22, 0.20), "M_Concrete")
    g.box((-26.10, -17.5, 0.10), (0.22, 13.2, 0.20), "M_Concrete")
    g.box((24.10, -17.5, 0.10), (0.22, 13.2, 0.20), "M_Concrete")
    # platform access steps at left end (x 6.4 -> 5.0), y -14.0..-12.2
    for k in range(4):
        zt = 1.2 - 0.30 * (k + 1)
        g.box((6.40 - 0.17 - 0.34 * k, -13.1, zt - 0.15), (0.34, 1.8, 0.30), "M_SteelGalv")
    for sy in (-1, 1):
        yy = -13.1 + sy * 0.95
        g.cyl((5.02, yy, 0.02), (5.02, yy, 0.98), 0.036, "M_SteelGalv", seg=8)
        g.cyl((6.30, yy, 0.02), (6.30, yy, 2.10), 0.036, "M_SteelGalv", seg=8)
        g.cyl((5.02, yy, 0.98), (6.30, yy, 2.10), 0.036, "M_SteelGalv", seg=8)
        g.cyl((5.02, yy, 0.40), (6.30, yy, 1.52), 0.028, "M_SteelGalv", seg=8)
    asm.add(g, "Yunling_DockPlatformApronSteps")

    # canopy over the 3 bays: x 6.0..19.3, y -15.18..-11.0, underside z = CAN_H (6.22)
    CAN_H = 6.22        # underside of canopy
    g = Geo("Yunling_DockCanopy")
    g.box((12.68, (Y0 - 15.18) / 2, CAN_H + 0.11), (13.36, abs(Y0 - 15.18), 0.22), "M_ColdPanelGrey")
    g.box((12.68, (Y0 - 15.18) / 2, CAN_H + 0.235), (13.44, abs(Y0 - 15.18) + 0.08, 0.045), "M_RoofMetal")
    g.box((12.68, -15.24, CAN_H - 0.10), (13.42, 0.14, 0.68), "M_NavyPaint")
    g.box((12.68, -15.32, CAN_H + 0.275), (13.50, 0.12, 0.16), "M_SteelGalv")
    # orange pinstripes on fascia ends
    for sx in (-1, 1):
        g.box((12.68 + sx * 6.66, -15.32, CAN_H - 0.08), (0.12, 0.035, 0.64), "M_OrangePaint")
    # posts (steel columns, with orange guards)
    for px in (6.62, 12.80, 19.12):
        g.box((px, -14.92, 0.03), (0.42, 0.42, 0.06), "M_SteelGalv")
        g.box((px, -14.92, (CAN_H + 0.0) / 2), (0.20, 0.20, CAN_H), "M_SteelBlue")
        g.box((px, -14.92, 0.62), (0.25, 0.25, 0.85), "M_OrangePaint")
        g.cyl((px, -14.92, CAN_H - 0.95), (px, -14.35, CAN_H - 0.14), 0.045, "M_SteelBlue", seg=8)
    # LED bars under canopy
    for bx in BAYS:
        g.box((bx, -13.1, CAN_H - 0.05), (1.9, 0.11, 0.06), "M_LightWarm")
        g.box((bx, -13.1, CAN_H - 0.002), (2.02, 0.20, 0.05), "M_SteelDark")
    asm.add(g, "Yunling_DockCanopyFasciaPosts")
    # canopy fascia sign (kit panel, faces -Y)
    asm.inst("LOG_Sign_YunlingCanopy", lambda: geo_sign_rect(11.2, 0.93, "M_SignYunlingCanopy", border=0.05, th=0.08),
             "Sign_YunlingCanopy", mat4((12.68, -15.37, CAN_H - 0.10)))

    # doors, seals, numbers, bumpers, bollards, dock lights
    for i, bx in enumerate(BAYS):
        asm.inst("YunlingDoorBlue", lambda: geo_roller_door(3.2, 3.8, "M_RollerBlue"), "RollerDoor_%02d" % (i + 1),
                 mat4((bx, Y0 - 0.02, PLAT_Z)))
        asm.inst("YunlingSeal", lambda: geo_dock_seal(3.45, 4.0), "DockSeal_%02d" % (i + 1),
                 mat4((bx, Y0, PLAT_Z)))
        gn = Geo("Yunling_DockNum_%d" % (i + 1))
        gn.box((bx, Y0 - 0.10, PLAT_Z + 3.8 + 0.62), (0.72, 0.08, 0.72), "M_NavyDark")
        uv_quad(gn, (bx, Y0 - 0.145, PLAT_Z + 3.8 + 0.62), 0.62, 0.62, "-Y", "M_DockNumbers", i / 6.0, 0.0, (i + 1) / 6.0, 1.0)
        asm.add(gn, "DockNumber_%02d" % (i + 1))
        for sx in (-1, 1):
            asm.inst("YunlingBumper", geo_dock_bumper, "DockBumper_%02d_%s" % (i + 1, "L" if sx < 0 else "R"),
                     mat4((bx + sx * 1.35, PLAT_FRONT, 0.86)))
        asm.inst("YunlingDockLight", geo_dock_light, "DockLight_%02d" % (i + 1), mat4((bx, -14.55, CAN_H - 0.18)))
    for k, xx in enumerate([6.72, 11.0, 14.6, 18.55]):
        asm.inst("YunlingBollard", geo_bollard, "Bollard_%02d" % (k + 1), mat4((xx, -14.80, 0.065)))
    # pallets at dock
    asm.inst("YunlingPallet", geo_pallet_stack, "PalletStack_01", mat4((17.95, -13.25, PLAT_Z), (0, 0, -0.08), (0.92, 0.92, 0.92)))
    asm.inst("YunlingPallet", geo_pallet_stack, "PalletStack_02", mat4((6.95, -13.35, PLAT_Z), (0, 0, 0.12), (0.88, 0.88, 0.88)))

    # ---------- 5. roof plant: HVAC units (condensers scaled), solar array, vents, skylight
    for k, (xx, yy, sc) in enumerate([(-12.5, 4.6, 0.72), (-1.0, 4.8, 0.72), (10.5, 4.6, 0.72)]):
        asm.inst("YunlingCondenser", geo_condenser, "RoofHVAC_%02d" % (k + 1), mat4((xx, yy, H + 0.25), (0, 0, 0), (sc, sc, sc)))
    g = Geo("Yunling_RoofPlant")
    for (xx, yy) in [(-12.5, 4.6), (-1.0, 4.8), (10.5, 4.6)]:
        g.box((xx, yy, H + 0.275), (2.7, 1.6, 0.10), "M_SteelGalv")
    # solar array on the right-front roof quadrant
    for row in range(2):
        for k in range(5):
            xx = 4.4 + k * 1.5
            yy = 0.2 + row * 2.3
            g.pushm(mat4((xx, yy, H + 0.70), (-0.42, 0, 0)))
            g.box((0, 0, 0), (1.34, 1.94, 0.06), "M_Solar")
            g.box((0, 0, 0.035), (1.38, 0.06, 0.05), "M_SteelGalv")
            g.pop()
            g.box((xx, yy, H + 0.36), (0.10, 0.10, 0.42), "M_SteelGalv")
    # roof hatch, vents, small dish
    g.box((-15.6, -5.0, H + 0.48), (1.5, 1.5, 0.34), "M_ColdPanelGrey")
    g.box((-15.6, -5.0, H + 0.66), (1.66, 1.66, 0.07), "M_NavyPaint")
    for (xx, yy, hh) in [(-5.0, -6.5, 1.0), (15.6, 6.3, 1.4), (0.0, 7.2, 0.9)]:
        g.cyl((xx, yy, H + 0.24), (xx, yy, H + 0.24 + hh), 0.20, "M_SteelGalv", seg=12)
        g.cyl((xx, yy, H + 0.24 + hh), (xx, yy, H + 0.24 + hh + 0.20), 0.34, "M_SteelGalv", seg=12, r2=0.08)
    # red aviation beacons on parapet corners (front)
    for sx in (-1, 1):
        g.sphere((sx * (X1 - 0.4), Y0 - 0.05, H + 1.02), 0.09, "M_LightRed", seg=10, rings=6)
        g.cyl((sx * (X1 - 0.4), Y0 - 0.05, H + 0.82), (sx * (X1 - 0.4), Y0 - 0.05, H + 0.95), 0.03, "M_SteelDark", seg=6)
    asm.add(g, "Yunling_RoofPlant")

    # ---------- 6. side / back details: louvers, downpipes, service doors, logo
    for (lx, ly, lz, rz) in [(X0 - 0.10, -3.8, 5.6, -pi / 2), (X0 - 0.10, 4.6, 5.6, -pi / 2), (X1 + 0.10, -5.2, 5.6, pi / 2),
                              (-10.0, Y1 + 0.10, 5.6, pi), (9.0, Y1 + 0.10, 5.6, pi)]:
        asm.inst("YunlingLouver", geo_louver, "Louver_%+05.1f_%+05.1f" % (lx, ly), mat4((lx, ly, lz), (0, 0, rz)))
    g = Geo("Yunling_SideDetails")
    # back service doors
    for xx in (-5.5, 13.5):
        g.box((xx, Y1 + 0.07, 1.40), (1.35, 0.12, 2.55), "M_NavyPaint")
        g.box((xx, Y1 + 0.125, 1.36), (1.08, 0.045, 2.28), "M_SteelBlue")
        g.box((xx, Y1 + 0.15, 2.55), (0.10, 0.05, 0.36), "M_SteelGalv")
        g.box((xx, Y1 + 0.25, 3.05), (0.62, 0.20, 0.14), "M_SteelDark")
        g.box((xx, Y1 + 0.29, 2.95), (0.46, 0.12, 0.035), "M_LightWarm")
        g.box((xx, Y1 + 0.6, 3.12), (1.5, 0.75, 0.08), "M_NavyPaint")
    # downpipes
    for xx, yy in [(X0 + 0.7, Y0 - 0.16), (X1 - 0.7, Y0 - 0.16), (X0 + 0.7, Y1 + 0.16), (X1 - 0.7, Y1 + 0.16), (X0 - 0.16, 7.8), (X1 + 0.16, 7.8)]:
        g.cyl((xx, yy, 0.15), (xx, yy, H - 0.15), 0.065, "M_NavyPaint", seg=8)
        for zz in (2.4, 5.0, 8.0):
            g.box((xx, yy, zz), (0.21, 0.21, 0.08), "M_SteelGalv")
    # wall-wash lights on sides/back
    for xx, yy, rz in [(X0 - 0.16, 1.0, 0), (X1 + 0.16, 1.0, pi), (-12.0, Y1 + 0.16, pi), (12.0, Y1 + 0.16, pi)]:
        g.box((xx, yy, 4.4), (0.55, 0.16, 0.12), "M_SteelDark")
        g.box((xx, yy - 0.085, 4.32), (0.45, 0.05, 0.035), "M_LightWarm")
    asm.add(g, "Yunling_SideDetailsDoorsPipes")

    # ---------- 7. forecourt furniture: totem, planters, light poles
    asm.inst("LOG_Sign_Totem", geo_sign_totem, "Sign_YunlingTotem", mat4((-22.4, -17.4, 0.06), (0, 0, 0.10)))
    g = Geo("Yunling_Forecourt")
    # entrance steps/kerb & planters
    for k, px in enumerate((-16.4, -7.2)):
        g.box((px, -15.6, 0.33), (2.5, 0.86, 0.56), "M_Concrete")
        g.box((px, -15.6, 0.62), (2.36, 0.72, 0.06), "M_NavyPaint")
        for j in range(3):
            g.sphere((px - 0.72 + j * 0.72, -15.6, 0.96), 0.44, "M_Hedge", seg=12, rings=8, scale=(0.95, 0.9, 0.9))
        # small accent tree trunk
        g.cyl((px, -15.6, 0.6), (px, -15.6, 2.1), 0.07, "M_WoodPallet", seg=8)
        g.sphere((px, -15.6, 2.55), 0.62, "M_Hedge", seg=14, rings=9, scale=(0.9, 0.9, 1.15))
    # painted entrance chevrons on walkway
    for k in range(3):
        g.box((-11.6, -17.2 - k * 0.7, 0.074), (3.2 - k * 0.6, 0.16, 0.012), "M_OrangePaint")
    # lane marking for the truck route in front of the docks
    g.box((12.68, -23.3, 0.072), (12.6, 0.12, 0.012), "M_YellowPaint")
    asm.add(g, "Yunling_ForecourtPlantersMarkings")
    for k, (xx, yy) in enumerate([(-24.2, -22.6), (-1.5, -23.0), (21.8, -22.4)]):
        asm.inst("YunlingLightPole", geo_light_pole, "ApronLightPole_%d" % (k + 1), mat4((xx, yy, 0.06)))

    meta = {
        "root": "YunlingDepot", "style": "modern white/grey distribution depot with double-height glass lobby, navy/orange bands",
        "axis": "origin at ground centre of building footprint; FRONT (lobby/docks/sign) faces glTF +Z (Blender -Y); +X right",
        "building_footprint_m": [38.0, 22.0], "parapet_height_m": round(H + 0.85, 2), "main_roof_m": H,
        "apron_extent_m": {"x": [-26.0, 24.0], "y": [-24.0, -11.0], "top_z": 0.06},
        "lobby": {"x": [-17.4, -5.8], "glass_height_m": 7.0, "double_height": True, "entrance_x_m": -11.6, "canopy_z_m": 3.72},
        "dock_side": "RIGHT of the front elevation (+X): platform x 6.4..18.95, y -14.4..-11.0",
        "dock_platform": {"top_z_m": 1.2, "x": [6.4, 18.95], "y": [-14.4, -11.0], "depth_m": 3.4},
        "dock_bays": [{"id": "%02d" % (i + 1), "x_m": bx, "door_w_m": DOOR_W, "door_h_m": DOOR_H,
                       "door_bottom_z_m": PLAT_Z, "truck_rear_y_m": -14.4, "dock_point_m": [bx, -17.4, 0.07],
                       "dock_point_gltf": [bx, 0.07, 17.4]} for i, bx in enumerate(BAYS)],
        "canopy": {"underside_m": 6.22, "projection_to_y_m": -15.18, "fascia_sign": "11.2 x 0.93 m 「卸货区 DOCK 01–03」"},
        "signage": ["main sign 15.6 x 3.4 m 「云岭配送中心 YUNLING DISTRIBUTION」 centred x=-2.6, z=8.57",
                    "pylon totem 2.0 x 5.0 m at x=-22.4, y=-17.4", "canopy fascia sign 11.2 x 0.93 m", "east wall LOG_Logo 2.1 m"],
        "clear_heights_m": {"under_canopy_above_apron": 6.22, "under_canopy_above_platform": round(6.22 - PLAT_Z, 2), "under_lobby_canopy": 3.72 - 0.12},
    }
    return asm, meta


# ============================================================================ GANTRY CRANE (optional port prop)
def build_gantry(mats, collection):
    asm = Assembler("GantryCrane", mats, collection)
    OX, OY = 9.6, 4.2
    H = 22.4
    OR, NV, GY = "M_OrangePaint", "M_NavyPaint", "M_SteelGalv"
    g = Geo("Gantry_Frame")
    # ground rails
    for sy in (-1, 1):
        g.box((0, sy * OY, 0.18), (30.0, 0.50, 0.36), "M_Concrete")
        g.box((0, sy * OY, 0.42), (29.4, 0.16, 0.16), "M_SteelGalv")
    # legs (4) + bogies
    for sx in (-1, 1):
        for sy in (-1, 1):
            xx, yy = sx * OX, sy * OY
            g.box((xx, yy, 0.72), (1.15, 1.15, 0.45), "M_SteelDark")
            g.box((xx, yy, H / 2 + 0.4), (0.82, 0.82, H - 0.8), OR)
            g.box((xx, yy, 4.2), (0.95, 0.95, 0.5), NV)
            g.box((xx, yy, H - 0.35), (1.0, 1.0, 0.85), NV)
            for k in range(2):
                g.cyl((xx + (k - 0.5) * 0.62, yy - 0.42, 0.52), (xx + (k - 0.5) * 0.62, yy + 0.42, 0.52), 0.33, "M_SteelDark", seg=12)
    # side X-braces (in XZ plane at y=±OY, between legs)
    for sy in (-1, 1):
        for sx in (-1, 1):
            # lower & upper X on the outer side spans
            for (z0, z1) in [(5.0, 11.2), (12.6, 19.8)]:
                xin = sx * (OX - 0.55)
                g.cyl((xin, sy * OY, z0), (sx * 2.2, sy * OY, z1), 0.10, OR, seg=8)
                g.cyl((xin, sy * OY, z1), (sx * 2.2, sy * OY, z0), 0.10, OR, seg=8)
        # horizontal tie at mid height
        g.box((0, sy * OY, 11.9), (2 * OX, 0.32, 0.45), NV)
    # cross braces in YZ plane at x=±OX (between front/back legs) at 2 levels
    for sx in (-1, 1):
        for (z0, z1) in [(4.9, 10.4), (12.6, 18.8)]:
            g.cyl((sx * OX, -OY, z0), (sx * OX, OY, z1), 0.10, OR, seg=8)
            g.cyl((sx * OX, -OY, z1), (sx * OX, OY, z0), 0.10, OR, seg=8)
        g.box((sx * OX, 0, 11.9), (0.34, 2 * OY, 0.45), NV)
    # top main girders along X (box) at y=±OY
    for sy in (-1, 1):
        g.box((0, sy * OY, H + 0.95), (2 * OX + 4.6, 0.95, 1.55), OR)
        g.box((0, sy * OY, H + 1.80), (2 * OX + 4.7, 0.80, 0.14), NV)
        # girder stiffeners
        for i in range(9):
            xx = -OX - 2.2 + i * (2 * OX + 4.4) / 8.0
            g.box((xx, sy * OY, H + 0.95), (0.10, 0.99, 1.45), NV)
    # portal end beams
    for sx in (-1, 1):
        g.box((sx * (OX + 1.6), 0, H + 0.95), (0.8, 2 * OY + 1.2, 1.35), OR)
    # trolley cross beams (along Y at x=1.6) + trolley
    TX = 1.4
    for dx in (-1.0, 1.0):
        g.box((TX + dx, 0, H + 2.05), (0.55, 2 * OY + 1.6, 0.62), NV)
    g.box((TX, 0, H + 2.55), (3.0, 5.2, 0.75), NV)
    g.box((TX, -2.2, H + 2.95), (1.5, 1.1, 0.42), OR)
    g.box((TX, 2.2, H + 2.95), (2.0, 1.4, 0.55), "M_ColdPanelGrey")
    g.sphere((TX - 1.1, 0, H + 3.05), 0.11, "M_LightRed", seg=8, rings=5)
    # hoist ropes to spreader
    SPZ = 13.8
    for sx in (-1, 1):
        for sy in (-1, 1):
            g.cyl((TX + sx * 0.95, sy * 0.95, H + 2.18), (TX + sx * 0.95, sy * 0.95, SPZ + 0.15), 0.035, "M_SteelDark", seg=6)
    g.box((TX, 0, SPZ), (6.3, 2.55, 0.34), OR)
    g.box((TX, 0, SPZ + 0.25), (2.2, 1.3, 0.20), NV)
    # hanging container (uses kit container generator, navy livery)
    g.pushm(mat4((TX, 0, SPZ - 0.30 - 2.59), (0, 0, 0)))
    cont = geo_container(12.19, 2.44, 2.59, "M_ContNavy", "M_NavyPaint")
    _stamp_geo(g, cont)
    g.pop()
    # operator cabin hanging under the trolley on the -Y side
    cx, cy, cz = TX + 1.7, -2.7, H - 0.6
    g.box((cx, cy, cz), (1.75, 1.95, 2.15), OR)
    g.box((cx, cy, cz + 1.13), (1.9, 2.1, 0.14), NV)
    g.box((cx, cy - 0.99, cz + 0.45), (1.42, 0.05, 1.0), "M_GlassBlue")
    g.box((cx + 0.89, cy, cz + 0.45), (1.42, 0.05, 1.0), "M_GlassBlue")
    g.box((cx, cy, cz - 0.2), (1.5, 1.6, 0.12), "M_SteelDark")
    g.box((cx, cy, cz - 0.35), (0.5, 0.5, 0.08), "M_LightWarm")
    # ladder cage on front-left leg
    for k in range(14):
        zz = 1.6 + k * 1.45
        g.cyl((-OX - 0.55, -OY - 0.55, zz), (-OX - 0.55, -OY - 0.55, zz + 0.9), 0.04, GY, seg=6)
    for zz in (2.0, 8.0, 14.0, 20.0):
        g.box((-OX - 0.55, -OY - 0.55, zz), (0.55, 0.55, 0.07), OR)
    # floodlights under the girder ends + corner beacons
    for sx in (-1, 1):
        for sy in (-1, 1):
            g.box((sx * (OX + 1.7), sy * OY, H - 0.32), (0.55, 0.40, 0.16), "M_SteelDark")
            g.box((sx * (OX + 1.7), sy * OY, H - 0.41), (0.46, 0.32, 0.035), "M_LightWarm")
            g.sphere((sx * (OX + 1.7), sy * OY, H + 1.95), 0.115, "M_LightRed", seg=8, rings=5)
    asm.add(g, "GantryCrane_Structure")
    # gantry name signs on both main girders, facing -Y and +Y
    asm.inst("LOG_Sign_Gantry", lambda: geo_sign_rect(7.0, 1.75, "M_SignGantry", border=0.08, th=0.10), "GantrySign_Front",
             mat4((-4.6, -OY - 0.53, H + 0.96)))
    asm.inst("LOG_Sign_Gantry", lambda: geo_sign_rect(7.0, 1.75, "M_SignGantry", border=0.08, th=0.10), "GantrySign_Back",
             mat4((4.6, OY + 0.53, H + 0.96), (0, 0, pi)))

    meta = {
        "root": "GantryCrane", "style": "RTG-style ship-to-shore gantry crane (orange/navy), 19.2 m gauge, lifting a 40 ft container",
        "axis": "origin ground centre; long axis X; sign faces -Y (glTF +Z); travelling direction X",
        "bbox_approx_m": [30.0, 10.05, 25.63],
        "gauge_x_m": 2 * OX, "wheelbase_y_m": 2 * OY, "girder_top_m": round(H + 1.9, 2),
        "hoisted_container_bottom_m": round(SPZ - 0.30 - 2.59, 2), "trolley_x_m": TX,
        "usage": "harbour background prop; place on apron/yards clear of the 7.2 m truck route",
    }
    return asm, meta


def _stamp_geo(dst, src):
    for fi, (f, mi, sm) in enumerate(zip(src.faces, src.fmat, src.fsmooth)):
        dst.add_poly([src.verts[i] for i in f], src.mats[mi], uvs=src.fuvs[fi], smooth=sm)
    return dst


# ============================================================================ CONTAINERS (yard stack)
def build_containers(mats, collection):
    asm = Assembler("Containers", mats, collection)
    L, W, H = 12.19, 2.44, 2.59
    specs = [
        # (row_y, x, tier, colour, yaw)
        (-3.0, -12.8, 0, "Navy", 0.0), (-3.0, 0.2, 0, "Orange", 0.0), (-3.0, 13.1, 0, "Teal", 0.0), (-3.0, -6.4, 1, "White", 0.03), (-3.0, 6.6, 1, "Navy", -0.02),
        (0.0, -9.6, 0, "White", 0.0), (0.0, 3.0, 0, "Navy", 0.0), (0.0, -3.4, 1, "Orange", 0.02), (0.0, 9.4, 1, "Teal", 0.0),
        (3.0, -12.6, 0, "Teal", 0.0), (3.0, 0.4, 0, "Navy", 0.0), (3.0, 13.0, 0, "Orange", 0.0), (3.0, -6.2, 1, "Navy", -0.02), (3.0, 6.8, 1, "White", 0.02),
    ]
    colmap = {"Navy": ("M_ContNavy", "M_NavyPaint"), "Orange": ("M_ContOrange", "M_OrangePaint"),
              "Teal": ("M_ContTeal", "M_TealSolid"), "White": ("M_ContWhite", "M_SteelBlue")}
    for i, (yy, xx, tier, col, yaw) in enumerate(specs):
        side, solid = colmap[col]
        z = tier * (H + 0.02) + 0.02
        asm.inst("Cont_%s" % col, lambda s=side, so=solid: geo_container(L, W, H, s, so), "Container_%02d_%s" % (i + 1, col),
                 mat4((xx, yy, z), (0, 0, yaw)))
    meta = {
        "root": "Containers", "style": "container yard stack: 3 rows, 14 x 40 ft HC boxes (navy SHANHAI / orange HARBOR COLD CHAIN / teal YUNLING / white SHANHAI)",
        "axis": "origin ground centre; long axis X; livery sides face +/-Y; boxes stacked in Z",
        "bbox_approx_m": [38.4, 8.8, 5.2], "containers": len(specs), "tiers": 2,
        "placement": "harbour / depot yard background; leave 3.5 m aisle around",
    }
    return asm, meta


def build_logistics(kind, mats, collection):
    if kind == "coldchain":
        return build_coldchain(mats, collection)
    if kind == "yunling":
        return build_yunling(mats, collection)
    if kind == "gantry":
        return build_gantry(mats, collection)
    if kind == "containers":
        return build_containers(mats, collection)
    raise ValueError(kind)
