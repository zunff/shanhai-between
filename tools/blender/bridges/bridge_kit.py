# -*- coding: utf-8 -*-
"""
bridge_kit.py — 《山海之间》运河三桥 PCG kit + scripted assembly examples.

  Part A  KIT_BUILDERS : canonical BR_* components (one reusable mesh each, documented pivot).
  Part B  build_tongji() / build_yanyu() / build_hongqiao() : scripts that place kit
          components by rules (arc length, bay rhythm, camber, clearance) to assemble the
          three whole bridges. Nothing is modelled as a one-off "whole building": every
          repeated element goes through a kit generator below.

Coordinate contract (Blender): X = bridge span / canal crossing axis, Y = ship travel
direction (glTF +Z), Z up. Water surface is z = 0; bridge centre is x = 0, y = 0.
"""
import math
from math import cos, sin, pi, atan2, sqrt

from mathutils import Matrix, Vector
import meshkit as mk
from meshkit import Geo, basis, mat4, rot_y, rot_z

# ============================================================================ materials
MAT_SPECS = {
    # CC0-derived PBR
    "M_StoneAshlar": dict(base="stone_ashlar_base.jpg", normal="stone_ashlar_normal.jpg", orm="stone_ashlar_orm.jpg", normal_strength=1.0),
    "M_StoneMossy": dict(base="stone_mossy_base.jpg", normal="stone_mossy_normal.jpg", orm="stone_mossy_orm.jpg", normal_strength=1.0),
    "M_StoneBlock": dict(base="stone_block_base.jpg", normal="stone_block_normal.jpg", orm="stone_block_orm.jpg", normal_strength=1.0),
    "M_StoneBlockWarm": dict(base="stone_block_warm_base.jpg", normal="stone_block_warm_normal.jpg", orm="stone_block_warm_orm.jpg", normal_strength=1.0),
    "M_Paving": dict(base="paving_base.jpg", normal="paving_normal.jpg", orm="paving_orm.jpg", normal_strength=1.0),
    "M_RoofTile": dict(base="rooftile_base.jpg", normal="rooftile_normal.jpg", orm="rooftile_orm.jpg", normal_strength=1.0),
    "M_WoodTeak": dict(base="wood_teak_base.jpg", normal="wood_teak_normal.jpg", orm="wood_teak_orm.jpg", normal_strength=0.8),
    "M_WoodDark": dict(base="wood_dark_base.jpg", normal="wood_dark_normal.jpg", orm="wood_dark_orm.jpg", normal_strength=0.85),
    # plain PBR
    "M_StoneTrim": dict(color=(0.385, 0.36, 0.315), rough=0.68, metal=0.0),
    "M_GraniteDark": dict(color=(0.24, 0.245, 0.25), rough=0.64, metal=0.0),
    "M_Moss": dict(color=(0.105, 0.155, 0.06), rough=0.95, metal=0.0),
    "M_RedPaint": dict(color=(0.56, 0.045, 0.026), rough=0.30, metal=0.28, coat=0.5, coat_rough=0.08),
    "M_RedPaintDark": dict(color=(0.30, 0.023, 0.015), rough=0.42, metal=0.25, coat=0.2),
    "M_RedGloss": dict(color=(0.50, 0.038, 0.022), rough=0.22, metal=0.35, coat=0.6, coat_rough=0.05),
    "M_SteelDark": dict(color=(0.045, 0.05, 0.055), rough=0.40, metal=0.85),
    "M_SteelGalv": dict(color=(0.55, 0.57, 0.59), rough=0.30, metal=0.92),
    "M_Brass": dict(color=(0.70, 0.46, 0.14), rough=0.28, metal=1.0),
    "M_Gold": dict(color=(0.66, 0.44, 0.13), rough=0.30, metal=0.85),
    "M_CeramicDark": dict(color=(0.052, 0.062, 0.078), rough=0.42, metal=0.12),
    "M_Tassel": dict(color=(0.42, 0.03, 0.02), rough=0.85, metal=0.0),
    "M_DarkIron": dict(color=(0.018, 0.02, 0.023), rough=0.50, metal=0.75),
    "M_BronzePatina": dict(color=(0.09, 0.15, 0.11), rough=0.55, metal=0.6),
    "M_LanternRed": dict(color=(0.55, 0.04, 0.02), emis=(1.0, 0.17, 0.065), emis_strength=2.2, rough=0.55, metal=0.0),
    "M_GlowWarm": dict(color=(1.0, 0.78, 0.50), emis=(1.0, 0.62, 0.32), emis_strength=9.0, rough=0.4, metal=0.0),
    "M_GlowSoft": dict(color=(1.0, 0.80, 0.55), emis=(1.0, 0.68, 0.40), emis_strength=2.6, rough=0.5, metal=0.0),
    # typography / plaques
    "M_PlaqueTongji": dict(base="plaque_tongji.jpg", rough=0.38, metal=0.08, coat=0.4),
    "M_PlaqueYanyu": dict(base="plaque_yanyu.jpg", rough=0.38, metal=0.08, coat=0.4),
    "M_RoundelHongqiao": dict(base="roundel_hongqiao.jpg", rough=0.35, metal=0.10, coat=0.45),
    "M_SteleTongji": dict(base="stele_tongji.jpg", rough=0.72, metal=0.0),
}

mk.UV_SCALES.update({
    "M_StoneAshlar": 2.4, "M_StoneMossy": 1.9, "M_StoneBlock": 1.85, "M_StoneBlockWarm": 1.85,
    "M_Paving": 1.9, "M_RoofTile": 2.35, "M_WoodTeak": 1.15, "M_WoodDark": 1.15,
})

# ============================================================================ kit: stone arch bridge
DECK_HALF_W = 3.2          # Tongji deck walkway half width (m)


def geo_stone_step(run=1.0, width=6.4, rise=0.30):
    """BR_StoneStep — one dressed stone tread + nosing lip. Pivot: bottom centre, top at z=rise."""
    g = Geo("BR_StoneStep")
    g.box((0, 0, rise * 0.5), (run, width, rise), "M_StoneBlock")
    g.box((0, 0, rise - 0.032), (run + 0.07, width + 0.07, 0.075), "M_StoneBlockWarm")
    return g


def geo_voussoir(chord=1.0, radial=0.74, depth=0.70, mat="M_StoneBlock"):
    """BR_ArchVoussoir — wedge-shaped arch ring stone. Pivot: centre of intrados face,
    local +X tangent (towards -theta), local +Z outward radial, local Y ring depth."""
    g = Geo("BR_ArchVoussoir")
    h = chord / 2.0
    poly = [(-h * 0.985, 0.0), (h * 0.985, 0.0), (h * 1.07, radial), (-h * 1.07, radial)]
    g.prism(poly, -depth / 2.0, depth / 2.0, mat)
    return g


def geo_pier_block(sx=1.8, sy=3.2, sz=0.68, mat="M_StoneBlock"):
    """BR_PierBlock — one ashlar pier course. Pivot: bottom centre."""
    g = Geo("BR_PierBlock")
    g.box((0, 0, sz / 2.0), (sx, sy, sz), mat)
    g.box((0, 0, sz - 0.035), (sx + 0.07, sy + 0.07, 0.07), mat)
    return g


def geo_abutment_block(sx=2.0, sy=0.8, sz=0.7, mat="M_StoneAshlar"):
    """BR_AbutmentBlock — large abutment / quay block. Pivot: bottom centre."""
    g = Geo("BR_AbutmentBlock")
    g.box((0, 0, sz / 2.0), (sx, sy, sz), mat)
    return g


def geo_cutwater(L=2.2, W=1.8, hb=2.9, hf=1.1, zb=-0.7):
    """BR_Cutwater — pointed pier cutwater (分水尖). Pivot: bottom at back face (y=0),
    nose points +Y, +Z up."""
    g = Geo("BR_Cutwater")
    n = 6
    rings = []
    for i in range(n + 1):
        t = i / n
        w = W * 0.5 * (1.0 - t) ** 0.92
        y = L * t
        zt = hb + (hf - hb) * t
        rings.append([(-w, y, zt), (w, y, zt), (w, y, zb), (-w, y, zb)])
    for i in range(n):
        a, b = rings[i], rings[i + 1]
        g.add_quad(a[0], a[1], b[1], b[0], "M_StoneMossy")       # top slope
        g.add_quad(a[1], a[2], b[2], b[1], "M_StoneMossy")       # right side
        g.add_quad(a[3], a[0], b[0], b[3], "M_StoneMossy")       # left side
    a = rings[0]
    g.add_quad(a[3], a[2], a[1], a[0], "M_StoneMossy")           # back
    b = rings[-1]
    g.add_quad(b[0], b[1], b[2], b[3], "M_StoneMossy")           # tip
    # cap band
    g.box((0, 0.22, hb + 0.02), (W * 0.95, 0.55, 0.18), "M_StoneBlock")
    g.box((0, 0.22, hb + 0.14), (W * 0.80, 0.42, 0.12), "M_StoneTrim")
    return g


def geo_baluster_panel(length=2.0, height=0.82, mat="M_StoneBlock"):
    """BR_BalusterPanel — stone balustrade slab with rails + carved diamond boss.
    Pivot: bottom centre; spans local X, thickness local Y."""
    g = Geo("BR_BalusterPanel")
    hw = length / 2.0
    # bottom & top rails
    g.box((0, 0, 0.065), (length, 0.19, 0.13), "M_StoneTrim")
    g.box((0, 0, height - 0.065), (length, 0.20, 0.14), "M_StoneTrim")
    # field panel
    g.box((0, 0, height / 2.0), (length - 0.16, 0.105, height - 0.24), mat)
    # raised border frame on both faces
    for sy in (-1, 1):
        yy = sy * 0.058
        g.box((0, yy, 0.20), (length - 0.26, 0.035, 0.055), "M_StoneTrim")
        g.box((0, yy, height - 0.20), (length - 0.26, 0.035, 0.055), "M_StoneTrim")
        g.box((-(length / 2 - 0.17), yy, height / 2.0), (0.06, 0.035, height - 0.34), "M_StoneTrim")
        g.box(((length / 2 - 0.17), yy, height / 2.0), (0.06, 0.035, height - 0.34), "M_StoneTrim")
        # diamond boss
        g.box((0, yy + sy * 0.012, height / 2.0), (0.30, 0.055, 0.30), mat, rot=(0, math.radians(45), 0))
        g.cyl((0, yy + sy * 0.03, height / 2.0), (0, yy + sy * 0.075, height / 2.0), 0.095, "M_StoneTrim", seg=12)
    return g


def geo_post(height=1.46):
    """BR_Post — 望柱: plinth, shaft, collar, lotus-bud finial. Pivot: bottom centre."""
    g = Geo("BR_Post")
    g.box((0, 0, 0.09), (0.38, 0.38, 0.18), "M_StoneTrim")
    g.box((0, 0, 0.22), (0.30, 0.30, 0.10), "M_StoneBlock")
    sh = height - 0.60
    g.box((0, 0, 0.27 + sh / 2.0), (0.25, 0.25, sh), "M_StoneBlock")
    # carved collar
    g.box((0, 0, 0.27 + sh + 0.035), (0.32, 0.32, 0.08), "M_StoneTrim")
    g.box((0, 0, 0.27 + sh + 0.09), (0.27, 0.27, 0.05), "M_StoneTrim")
    # lotus bud cap
    zc = 0.27 + sh + 0.13
    g.sphere((0, 0, zc + 0.14), 0.155, "M_StoneTrim", seg=14, rings=8, scale=(1.0, 1.0, 1.22))
    g.cyl((0, 0, zc + 0.29), (0, 0, zc + 0.43), 0.07, "M_StoneTrim", seg=10, r2=0.015)
    return g


def geo_lion():
    """BR_StoneLion — guardian lion on carved pedestal. Pivot bottom centre; faces -Y."""
    g = Geo("BR_StoneLion")
    # pedestal
    g.box((0, 0, 0.12), (1.02, 1.28, 0.24), "M_StoneBlockWarm")
    g.box((0, 0, 0.52), (0.84, 1.08, 0.56), "M_StoneBlock")
    g.box((0, -0.535, 0.52), (0.58, 0.035, 0.34), "M_StoneTrim")
    g.box((0, 0.535, 0.52), (0.58, 0.035, 0.34), "M_StoneTrim")
    g.box((0, 0, 0.885), (1.04, 1.30, 0.15), "M_StoneTrim")
    # lion body (sits at z ~0.96)
    S = "M_StoneTrim"
    g.sphere((0, 0.16, 1.32), 0.36, S, seg=16, rings=10, scale=(1.0, 1.18, 1.15))
    g.sphere((0, -0.12, 1.58), 0.31, S, seg=16, rings=10, scale=(0.96, 0.95, 1.16))
    g.sphere((0, -0.30, 1.98), 0.285, S, seg=18, rings=12, scale=(1.0, 0.98, 1.0))
    # mane: ring of curls around the head
    for k in range(13):
        ang = 2 * pi * k / 13
        if sin(ang) < -0.72:
            continue
        cx = 0.305 * cos(ang)
        cz = 1.98 + 0.31 * sin(ang)
        g.sphere((cx, -0.175, cz), 0.108, S, seg=10, rings=6)
    g.sphere((0, -0.19, 2.27), 0.125, S, seg=10, rings=6)
    # ears
    g.sphere((0.215, -0.30, 2.225), 0.08, S, seg=8, rings=5)
    g.sphere((-0.215, -0.30, 2.225), 0.08, S, seg=8, rings=5)
    # brow / eyes / muzzle
    g.sphere((0.115, -0.515, 2.065), 0.068, S, seg=8, rings=5)
    g.sphere((-0.115, -0.515, 2.065), 0.068, S, seg=8, rings=5)
    for sx in (-1, 1):
        g.sphere((sx * 0.115, -0.565, 2.02), 0.038, "M_BronzePatina", seg=8, rings=5)
    g.box((0, -0.575, 1.91), (0.27, 0.22, 0.21), S)
    g.sphere((0, -0.70, 1.955), 0.07, "M_BronzePatina", seg=8, rings=5)
    g.box((0, -0.64, 1.845), (0.20, 0.10, 0.05), "M_GraniteDark")
    # collar + bell
    g.torus((0, -0.245, 1.70), 0.27, 0.045, "M_Brass", axis="Z", seg=20, tseg=6)
    g.sphere((0, -0.50, 1.63), 0.085, "M_Brass", seg=10, rings=6)
    # front legs & paws
    for sx in (-1, 1):
        g.box((sx * 0.20, -0.40, 1.25), (0.175, 0.24, 0.60), S)
        g.sphere((sx * 0.20, -0.50, 1.065), 0.16, S, seg=10, rings=6, scale=(1.15, 1.5, 0.62))
        g.sphere((sx * 0.29, 0.15, 1.08), 0.21, S, seg=12, rings=7, scale=(0.95, 1.15, 1.05))
        g.sphere((sx * 0.30, -0.08, 1.03), 0.15, S, seg=10, rings=6, scale=(1.2, 1.65, 0.62))
    # tail curl
    g.sphere((0.30, 0.42, 1.46), 0.125, S, seg=10, rings=6)
    g.sphere((0.28, 0.50, 1.66), 0.105, S, seg=10, rings=6)
    g.sphere((0.19, 0.51, 1.82), 0.09, S, seg=10, rings=6)
    g.sphere((0.09, 0.46, 1.93), 0.095, S, seg=10, rings=6)
    return g


def geo_stone_lantern():
    """BR_StoneLantern — 石灯笼 with warm glowing windows. Pivot bottom centre."""
    g = Geo("BR_StoneLantern")
    g.box((0, 0, 0.09), (0.62, 0.62, 0.18), "M_StoneBlock")
    g.box((0, 0, 0.24), (0.46, 0.46, 0.12), "M_StoneTrim")
    g.box((0, 0, 0.52), (0.30, 0.30, 0.48), "M_StoneBlock")
    g.cyl((0, 0, 0.78), (0, 0, 1.08), 0.115, "M_StoneTrim", seg=12, r2=0.095)
    g.box((0, 0, 1.12), (0.52, 0.52, 0.10), "M_StoneTrim")
    g.box((0, 0, 1.17), (0.40, 0.40, 0.06), "M_StoneBlock")
    # light housing
    for sx, sy in [(-1, -1), (1, -1), (1, 1), (-1, 1)]:
        g.box((sx * 0.165, sy * 0.165, 1.42), (0.075, 0.075, 0.42), "M_StoneTrim")
    for facing, (dx, dy) in {"-Y": (0, -1), "+Y": (0, 1), "+X": (1, 0), "-X": (-1, 0)}.items():
        c = (dx * 0.185, dy * 0.185, 1.42)
        g.text_quad(c, 0.21, 0.28, "M_GlowWarm", facing=facing)
    g.box((0, 0, 1.645), (0.48, 0.48, 0.06), "M_StoneTrim")
    # square pyramid roof
    g.cyl((0, 0, 1.675), (0, 0, 1.96), 0.46, "M_StoneTrim", seg=4, r2=0.10, phase=pi / 4)
    g.sphere((0, 0, 2.03), 0.085, "M_StoneTrim", seg=10, rings=6)
    g.cyl((0, 0, 2.07), (0, 0, 2.22), 0.055, "M_StoneTrim", seg=8, r2=0.012)
    return g


# ============================================================================ kit: covered bridge (Yanyu)
def geo_corridor_column(height=2.9):
    """BR_CorridorColumn — stone drum plinth + timber post + simplified 雀替 brackets.
    Pivot bottom centre; local X = along corridor (bridge span)."""
    g = Geo("BR_CorridorColumn")
    g.box((0, 0, 0.075), (0.60, 0.60, 0.15), "M_StoneTrim")
    g.cyl((0, 0, 0.15), (0, 0, 0.38), 0.235, "M_StoneTrim", seg=16, r2=0.21)
    sh = height - 0.38 - 0.24
    g.box((0, 0, 0.38 + sh / 2.0), (0.275, 0.275, sh), "M_WoodDark")
    # capital block + brackets (雀替) along X and Y
    g.box((0, 0, height - 0.13), (0.48, 0.48, 0.15), "M_WoodDark")
    g.box((0, 0, height - 0.235), (0.56, 0.56, 0.08), "M_WoodDark")
    for sx in (-1, 1):
        g.box((sx * 0.36, 0, height - 0.30), (0.30, 0.15, 0.12), "M_WoodDark")
        g.box((sx * 0.25, 0, height - 0.39), (0.14, 0.13, 0.11), "M_WoodDark")
    for sy in (-1, 1):
        g.box((0, sy * 0.36, height - 0.30), (0.15, 0.30, 0.12), "M_WoodDark")
    return g


def geo_timber_frame(span=2.0, eave_half=4.45, ridge_rise=1.62):
    """BR_TimberFrame — transverse 抬梁/穿斗 hybrid bent: tie beam, top plate, rafters,
    king post, queen struts, collar and 3 purlins. Pivot: centre of column-top line (z=0),
    local X spans the bay, Y across the corridor."""
    g = Geo("BR_TimberFrame")
    # tie beam & top plate
    g.box((0, 0, 0.02), (span + 0.16, 7.20, 0.22), "M_WoodDark")
    g.box((0, 0, 0.24), (span, 7.36, 0.18), "M_WoodDark")
    # rafters from eave to ridge (sloped boxes in YZ)
    ez, rz = 0.43, ridge_rise
    for sy in (-1, 1):
        y_e = sy * eave_half
        dy, dz = -y_e, (rz - ez)
        L = sqrt(dy * dy + dz * dz)
        uy, uz = dy / L, dz / L
        # local X = world X, local Y = slope dir, local Z = up-normal
        m = basis((0, y_e / 2.0, ez + dz / 2.0), (1, 0, 0), (0, uy, uz), (0, -uz, uy))
        g.pushm(m)
        g.box((0, 0, 0.0), (0.17, L, 0.20), "M_WoodDark")
        g.pop()
    # king post, queen struts, collar
    g.box((0, 0, 0.15 + (rz - 0.15) / 2.0), (0.21, 0.21, rz - 0.15), "M_WoodDark")
    g.box((0, 0, 0.15 + (rz - 0.15) * 0.57), (0.15, 3.7, 0.17), "M_WoodDark")
    for sy in (-1, 1):
        yq = sy * 1.75
        zq = ez + (rz - ez) * (1 - abs(yq) / eave_half) - 0.16
        g.box((0, yq, 0.16 + (zq - 0.16) / 2.0), (0.15, 0.15, zq - 0.16), "M_WoodDark")
    # purlins along X
    for yy, zz in [(0.0, rz - 0.02), (2.05, ez + (rz - ez) * 0.46 - 0.02), (3.95, ez + (rz - ez) * 0.085 - 0.02)]:
        g.box((0, yy, zz), (span, 0.13, 0.14), "M_WoodDark")
        g.box((0, -yy, zz), (span, 0.13, 0.14), "M_WoodDark")
    return g


def geo_roof_tile_bay(half_x=1.0, half_y=4.55, ridge_z=1.62, eave_z=0.08):
    """BR_RoofTileBay — 2 m wide bay of the grey-tile gable roof: curved tiled slopes
    (concave), timber soffit, fascia, 筒瓦 rows and eave-end 瓦当. Pivot: z=0 on the top
    plate, x centred; slope drops to +/-Y."""
    g = Geo("BR_RoofTileBay")
    n = 10
    for sy in (-1, 1):
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            y0, y1 = sy * half_y * t0, sy * half_y * t1
            z0 = ridge_z - (ridge_z - eave_z) * (t0 ** 0.82)
            z1 = ridge_z - (ridge_z - eave_z) * (t1 ** 0.82)
            th = 0.13
            if sy > 0:
                g.add_quad((-half_x, y0, z0), (half_x, y0, z0), (half_x, y1, z1), (-half_x, y1, z1), "M_RoofTile")
                g.add_quad((-half_x, y0, z0 - th), (-half_x, y1, z1 - th), (half_x, y1, z1 - th), (half_x, y0, z0 - th), "M_WoodDark")
            else:
                g.add_quad((half_x, y0, z0), (-half_x, y0, z0), (-half_x, y1, z1), (half_x, y1, z1), "M_RoofTile")
                g.add_quad((half_x, y0, z0 - th), (half_x, y1, z1 - th), (-half_x, y1, z1 - th), (-half_x, y0, z0 - th), "M_WoodDark")
        # fascia board at eave
        g.box((0, sy * (half_y + 0.025), eave_z - 0.085), (2 * half_x, 0.075, 0.19), "M_WoodDark")
        # eave end round tiles (瓦当)
        for k in range(7):
            xx = -half_x + (k + 0.5) * (2 * half_x / 7.0)
            y_e = sy * (half_y + 0.05)
            g.cyl((xx, y_e, eave_z + 0.012), (xx, y_e + sy * 0.07, eave_z + 0.012), 0.064, "M_CeramicDark", seg=8)
        # raised half-round tile rows (筒瓦) following the curve
        for k in range(5):
            xx = -half_x + 0.2 + k * (2 * half_x - 0.4) / 4.0
            pts = []
            for i in range(7):
                t = i / 6.0
                y = sy * half_y * t
                z = ridge_z - (ridge_z - eave_z) * (t ** 0.82) + 0.045
                pts.append((xx, y, z))
            g.tube(pts, 0.052, "M_CeramicDark", seg=6, caps=True)
    return g


def geo_roof_ridge(length=2.0):
    """BR_RoofRidge — ridge tile roll (正脊) with crest. Pivot: centre line, z=0 at top of roof."""
    g = Geo("BR_RoofRidge")
    g.cyl((-length / 2, 0, 0.06), (length / 2, 0, 0.06), 0.135, "M_CeramicDark", seg=10)
    g.box((0, 0, 0.19), (length, 0.10, 0.11), "M_CeramicDark")
    g.box((0, 0, 0.27), (length, 0.19, 0.055), "M_CeramicDark")
    for k in range(3):
        xx = (k - 1) * length * 0.31
        g.sphere((xx, 0, 0.335), 0.05, "M_Gold", seg=8, rings=5)
    return g


def geo_roof_finial():
    """BR_RoofFinial — upturned ridge-end / eave-corner horn (翘角). Pivot at base centre,
    curls towards local +X and up."""
    g = Geo("BR_RoofFinial")
    pts = [(0, 0, 0.0), (0.10, 0, 0.16), (0.25, 0, 0.38), (0.42, 0, 0.64), (0.52, 0, 0.90), (0.50, 0, 1.10)]
    radii = [0.125, 0.115, 0.095, 0.075, 0.055, 0.035]
    for i in range(len(pts) - 1):
        g.cyl(pts[i], pts[i + 1], radii[i], "M_CeramicDark", seg=8, r2=radii[i + 1], caps=(i == 0 or i == len(pts) - 2))
    g.sphere((0, 0, 0.0), 0.14, "M_CeramicDark", seg=10, rings=6)
    g.sphere((0.525, 0, 1.14), 0.052, "M_Gold", seg=8, rings=5)
    return g


def geo_gable_panel(width=6.6, height=1.62, thick=0.14):
    """BR_GablePanel — triangular timber gable infill for the corridor ends. Pivot bottom
    centre; plane in YZ, thickness along X, faces +/-X."""
    g = Geo("BR_GablePanel")
    hw = width / 2.0
    for sx, mat in [(1, "M_WoodDark"), (-1, "M_WoodDark")]:
        tri = [(sx * thick / 2, -hw, 0), (sx * thick / 2, hw, 0), (sx * thick / 2, 0, height)]
        if sx < 0:
            tri = [tri[0], tri[2], tri[1]]
        g.add_poly(tri, mat)
    # timber battens on both faces (vertical + horizontal)
    for sx in (1, -1):
        for k in range(-2, 3):
            yk = k * 1.05
            hh = height * (1 - abs(yk) / hw)
            if hh > 0.15:
                g.box((sx * (thick / 2 + 0.025), yk, hh / 2.0), (0.05, 0.13, hh), "M_WoodTeak")
        g.box((sx * (thick / 2 + 0.03), 0, 0.10), (0.055, width - 0.2, 0.16), "M_WoodTeak")
    # bottom chord
    g.box((0, 0, 0.05), (thick + 0.1, 7.0, 0.14), "M_WoodDark")
    return g


def geo_meirenkao(length=1.64):
    """BR_Meirenkao — 美人靠 bench with outward-leaning curved backrest. Pivot: bottom
    centre; seat faces local -Y, backrest at +Y; spans X."""
    g = Geo("BR_Meirenkao")
    # seat planks (4 strips)
    for k in range(4):
        yy = 0.11 - k * 0.115
        g.box((0, yy, 0.465), (length, 0.102, 0.055), "M_WoodTeak")
    # seat frame
    g.box((0, -0.31, 0.415), (length, 0.075, 0.085), "M_WoodDark")
    g.box((0, 0.17, 0.415), (length, 0.075, 0.085), "M_WoodDark")
    for sx in (-1, 1):
        xx = sx * (length / 2 - 0.14)
        g.box((xx, -0.27, 0.21), (0.105, 0.105, 0.42), "M_WoodDark")
        g.box((xx, 0.19, 0.57), (0.105, 0.105, 0.86), "M_WoodDark")
    # leaning backrest rails
    lean = -0.56  # rotate about X: top goes +Y
    for zz, yy, sy, sz in [(0.60, 0.225, 0.065, 0.10), (0.86, 0.345, 0.06, 0.09), (1.085, 0.455, 0.07, 0.105)]:
        g.box((0, yy, zz), (length, sy, sz), "M_WoodTeak", rot=(lean, 0, 0))
    # vertical slender spindles following the lean
    ns = 9
    for k in range(ns):
        xx = -length / 2 + 0.13 + k * (length - 0.26) / (ns - 1)
        g.box((xx, 0.345, 0.845), (0.048, 0.05, 0.60), "M_WoodTeak", rot=(lean, 0, 0))
    # end armrest scrolls
    for sx in (-1, 1):
        xx = sx * (length / 2 - 0.065)
        g.box((xx, 0.30, 0.90), (0.085, 0.44, 0.09), "M_WoodTeak")
        g.sphere((xx, 0.52, 0.94), 0.065, "M_WoodTeak", seg=8, rings=5)
    return g


def geo_lantern():
    """BR_Lantern — red silk lantern, hangs from pivot at top (z=0), drop ~1.12 m."""
    g = Geo("BR_Lantern")
    g.cyl((0, 0, 0.0), (0, 0, -0.17), 0.012, "M_DarkIron", seg=6)
    g.cyl((0, 0, -0.15), (0, 0, -0.245), 0.085, "M_Gold", seg=10, r2=0.115)
    g.sphere((0, 0, -0.46), 0.245, "M_LanternRed", seg=12, rings=8, scale=(1.0, 1.0, 1.12))
    # gold ribs / bands
    for zz in (-0.32, -0.60):
        g.torus((0, 0, zz), 0.175 if zz > -0.4 else 0.145, 0.022, "M_Gold", axis="Z", seg=12, tseg=5)
    # silk segment pleats (thin vertical ribs)
    for k in range(6):
        a = 2 * pi * k / 6
        pts = []
        for i in range(5):
            th = -0.95 + 1.9 * i / 4.0
            rr = 0.247 * cos(th * 0.92)
            pts.append((rr * cos(a), rr * sin(a), -0.46 + 0.275 * sin(th * 0.98)))
        g.tube(pts, 0.008, "M_Tassel", seg=3, caps=False)
    g.cyl((0, 0, -0.66), (0, 0, -0.74), 0.105, "M_Gold", seg=8, r2=0.07)
    g.sphere((0, 0, -0.765), 0.06, "M_Gold", seg=8, rings=5)
    g.cyl((0, 0, -0.80), (0, 0, -1.12), 0.036, "M_Tassel", seg=6, r2=0.014)
    return g


def geo_lantern_post():
    """BR_LanternPost — red steel bridge-head lantern post with two hanging lanterns.
    Pivot bottom centre."""
    g = Geo("BR_LanternPost")
    g.box((0, 0, 0.10), (0.56, 0.56, 0.20), "M_StoneBlock")
    g.box((0, 0, 0.225), (0.42, 0.42, 0.07), "M_StoneTrim")
    g.cyl((0, 0, 0.26), (0, 0, 0.52), 0.17, "M_RedPaintDark", seg=14, r2=0.13)
    g.cyl((0, 0, 0.50), (0, 0, 3.18), 0.07, "M_RedPaint", seg=12, r2=0.05)
    g.sphere((0, 0, 3.22), 0.105, "M_Brass", seg=12, rings=7)
    g.cyl((0, 0, 3.28), (0, 0, 3.46), 0.045, "M_Brass", seg=8, r2=0.012)
    # two scroll arms with lanterns
    for sx in (-1, 1):
        pts = [(0, 0, 3.02), (sx * 0.28, 0, 3.14), (sx * 0.56, 0, 3.17), (sx * 0.80, 0, 3.10)]
        g.tube(pts, 0.042, "M_RedPaint", seg=8)
        g.torus((sx * 0.23, 0, 3.04), 0.085, 0.028, "M_Brass", axis="Y", seg=14, tseg=6, arc=pi * 1.4, start=-pi * 0.2)
        sub = geo_lantern()
        g.pushm(mat4((sx * 0.80, 0, 2.99)))
        _stamp(g, sub, mat_map={"M_DarkIron": "M_DarkIron", "M_Gold": "M_Gold", "M_LanternRed": "M_LanternRed",
                                "M_Tassel": "M_Tassel"})
        g.pop()
    return g


def _stamp(dst, src, mat_map=None):
    """Append all geometry of Geo src into dst's current transform stack."""
    mm = mat_map or {}
    for fi, (f, mi, sm) in enumerate(zip(src.faces, src.fmat, src.fsmooth)):
        mat = mm.get(src.mats[mi], src.mats[mi])
        pts = [src.verts[i] for i in f]
        uvs = src.fuvs[fi]
        dst.add_poly(pts, mat, uvs=uvs, smooth=sm)
    return dst


# ============================================================================ kit: red steel arch bridge (Hongqiao)
def geo_rib_seg(L=2.0, W=0.58, D=0.80):
    """BR_SteelRibSegment — riveted box-section red arch rib segment. Pivot: centre of
    segment (x along rib tangent, z through depth, y across width)."""
    g = Geo("BR_SteelRibSegment")
    # web + flanges
    g.box((0, 0, 0), (L - 0.06, 0.42, D - 0.12), "M_RedPaint")
    g.box((0, 0, D / 2 - 0.04), (L - 0.02, W, 0.08), "M_RedPaint")
    g.box((0, 0, -D / 2 + 0.04), (L - 0.02, W, 0.08), "M_RedPaint")
    # splice cover plates at both ends
    for sx in (-1, 1):
        g.box((sx * (L / 2 - 0.075), 0, 0), (0.14, W + 0.08, D + 0.12), "M_RedPaintDark")
        for zz in (-D / 2 - 0.015, D / 2 + 0.015):
            g.box((sx * (L / 2 - 0.075), 0, zz), (0.17, W + 0.12, 0.035), "M_RedPaintDark")
    # rivets on both faces & flange edges
    for sy in (-1, 1):
        yy = sy * (W / 2 + 0.008)
        for xx in (-0.66, 0.0, 0.66):
            g.cyl((xx, sy * (W / 2 - 0.02), D / 2 - 0.04), (xx, yy + sy * 0.024, D / 2 - 0.04), 0.030, "M_RedPaintDark", seg=6)
            g.cyl((xx, sy * (W / 2 - 0.02), -D / 2 + 0.04), (xx, yy + sy * 0.024, -D / 2 + 0.04), 0.030, "M_RedPaintDark", seg=6)
        # web rivets on the recessed face
        for xx in (-0.75, -0.25, 0.25, 0.75):
            g.cyl((xx, sy * 0.21, -0.10), (xx, sy * 0.245, -0.10), 0.026, "M_RedPaintDark", seg=6)
    return g


def geo_hanger_rod(L=3.0):
    """BR_HangerRod — steel hanger with top/bottom clevis, turnbuckle & pins. Pivot: top
    pin centre at z=0; hangs down to z=-L; local Y is pin axis."""
    g = Geo("BR_HangerRod")
    g.box((0, 0, -0.05), (0.34, 0.13, 0.30), "M_RedPaintDark")
    g.cyl((0, -0.13, -0.05), (0, 0.13, -0.05), 0.05, "M_SteelGalv", seg=10)
    g.cyl((0, 0, -0.18), (0, 0, -L * 0.46), 0.046, "M_RedPaint", seg=10)
    g.cyl((0, 0, -L * 0.46), (0, 0, -L * 0.56), 0.092, "M_SteelDark", seg=12)
    g.cyl((0, 0, -L * 0.56), (0, 0, -L + 0.24), 0.046, "M_RedPaint", seg=10)
    g.box((0, 0, -L + 0.08), (0.30, 0.11, 0.27), "M_RedPaintDark")
    g.cyl((0, -0.12, -L + 0.08), (0, 0.12, -L + 0.08), 0.045, "M_SteelGalv", seg=10)
    # small finial collars
    for zz in (-0.22, -L + 0.27):
        g.cyl((0, 0, zz - 0.03), (0, 0, zz + 0.03), 0.070, "M_SteelDark", seg=10)
    return g


def geo_steel_node():
    """BR_SteelNode — bolted gusset node (or rib-to-deck knuckle). Pivot centre; plates
    face +/-Y."""
    g = Geo("BR_SteelNode")
    g.box((0, 0, 0), (0.76, 0.07, 0.68), "M_RedPaintDark")
    g.box((0, 0.075, 0), (0.52, 0.055, 0.48), "M_RedPaint")
    g.box((0, -0.075, 0), (0.52, 0.055, 0.48), "M_RedPaint")
    # central knuckle
    g.cyl((0, -0.13, 0), (0, 0.13, 0), 0.115, "M_SteelGalv", seg=10)
    g.cyl((0, -0.15, 0), (0, 0.15, 0), 0.06, "M_Brass", seg=8)
    # bolt circle
    for k in range(6):
        a = 2 * pi * k / 6 + pi / 6
        xx, zz = 0.275 * cos(a), 0.25 * sin(a)
        g.cyl((xx, -0.10, zz), (xx, 0.10, zz), 0.036, "M_SteelGalv", seg=5)
    return g


def geo_cross_brace(width=6.0, height=1.15):
    """BR_CrossBrace — K/X lateral bracing between the two arch ribs with brass ring.
    Pivot: midpoint between ribs at rib centreline; spans Y (width)."""
    g = Geo("BR_CrossBrace")
    hw = width / 2.0
    hh = height / 2.0
    g.cyl((0, -hw, hh), (0, hw, hh), 0.062, "M_RedPaint", seg=10)
    g.cyl((0, -hw, -hh), (0, hw, -hh), 0.062, "M_RedPaint", seg=10)
    g.cyl((0, -hw, -hh), (0, hw, hh), 0.050, "M_RedPaint", seg=10)
    g.cyl((0, -hw, hh), (0, hw, -hh), 0.050, "M_RedPaint", seg=10)
    for sy in (-1, 1):
        g.box((0, sy * (hw - 0.02), 0), (0.16, 0.12, height + 0.34), "M_RedPaintDark")
        g.cyl((0, sy * (hw - 0.06), 0), (0, sy * (hw + 0.10), 0), 0.10, "M_SteelGalv", seg=12)
    g.torus((0, 0, 0), 0.30, 0.052, "M_Brass", axis="X", seg=24, tseg=8)
    g.cyl((0, -0.06, 0), (0, 0.06, 0), 0.13, "M_RedGloss", seg=14)
    return g


def geo_rail_bay(L=2.0, height=1.12):
    """BR_RailBay — steel railing infill bay: top/mid/bottom rails, balusters and a warm
    LED strip under the handrail. Pivot bottom centre; spans X."""
    g = Geo("BR_RailBay")
    g.cyl((-L / 2, 0, height), (L / 2, 0, height), 0.050, "M_RedGloss", seg=8)
    g.cyl((-L / 2, 0, 0.80), (L / 2, 0, 0.80), 0.032, "M_RedPaint", seg=6)
    g.cyl((-L / 2, 0, 0.17), (L / 2, 0, 0.17), 0.036, "M_RedPaint", seg=6)
    nb = 7
    for k in range(nb):
        xx = -L / 2 + (k + 0.5) * L / nb
        g.cyl((xx, 0, 0.17), (xx, 0, 0.80), 0.016, "M_RedPaint", seg=5)
    # LED strip under top rail
    g.box((0, 0, height - 0.075), (L - 0.14, 0.036, 0.026), "M_GlowWarm")
    return g


def geo_rail_post(height=1.16):
    """BR_RailPost — railing newel with brass ball finial. Pivot bottom centre."""
    g = Geo("BR_RailPost")
    g.box((0, 0, 0.015), (0.22, 0.22, 0.03), "M_RedPaintDark")
    g.box((0, 0, height / 2.0), (0.095, 0.095, height), "M_RedGloss")
    g.box((0, 0, height - 0.03), (0.14, 0.14, 0.05), "M_RedPaintDark")
    g.sphere((0, 0, height + 0.075), 0.082, "M_Brass", seg=10, rings=5)
    g.cyl((0, 0, height + 0.15), (0, 0, height + 0.24), 0.035, "M_Brass", seg=6, r2=0.01)
    return g


def geo_deck_steel_seg(L=2.0, W=5.2):
    """BR_DeckSegment_Steel — one 2 m deck segment: timber plank deck, red steel edge
    stringers and cross beam. Pivot: centre of deck TOP surface (z=0); structure below."""
    g = Geo("BR_DeckSegment_Steel")
    npk = 8
    pw = (L - 0.10) / npk
    for k in range(npk):
        xx = -(L - 0.10) / 2 + pw * (k + 0.5)
        g.box((xx, 0, -0.045), (pw - 0.018, W - 0.06, 0.075), "M_WoodTeak")
    # red edge stringers
    for sy in (-1, 1):
        g.box((0, sy * (W / 2 + 0.07), -0.20), (L, 0.15, 0.40), "M_RedPaint")
        g.box((0, sy * (W / 2 + 0.07), -0.015), (L, 0.19, 0.04), "M_RedPaintDark")
    # cross beam & under-deck lateral
    g.box((0, 0, -0.29), (0.16, W + 0.34, 0.30), "M_RedPaintDark")
    g.box((0, 0, -0.13), (L, 0.16, 0.15), "M_RedPaintDark")
    # small steel nosing at segment joints
    for sx in (-1, 1):
        g.box((sx * (L / 2 - 0.025), 0, -0.052), (0.05, W - 0.08, 0.03), "M_SteelDark")
    return g


def geo_light_tube(L=2.0):
    """BR_LightTube — warm linear LED tube with two clips. Pivot: centre; runs along X."""
    g = Geo("BR_LightTube")
    g.cyl((-L / 2, 0, 0), (L / 2, 0, 0), 0.030, "M_GlowWarm", seg=8)
    for xx in (-L * 0.28, L * 0.28):
        g.box((xx, 0, -0.025), (0.07, 0.075, 0.05), "M_SteelDark")
    return g


# ============================================================================ kit: plaques / stele
def geo_plaque(W, H, face_mat, frame_mat="M_WoodDark", thick=0.10, border=0.09):
    """Rectangular hanging plaque, pivot at centre, face looks -Y, text reads L->R."""
    g = Geo("BR_Plaque")
    g.box((0, thick / 2.0 + 0.03, 0), (W + border * 2, thick, H + border * 2), frame_mat)
    # raised gold fillet
    for sx, sz, w, h in [(0, H / 2 + 0.035, W + 0.06, 0.045), (0, -H / 2 - 0.035, W + 0.06, 0.045),
                         (W / 2 + 0.03, 0, 0.045, H + 0.07), (-W / 2 - 0.03, 0, 0.045, H + 0.07)]:
        g.box((sx, 0.015, sz), (w, 0.05, h), "M_Gold")
    g.text_quad((0, -0.012, 0), W, H, face_mat, facing="-Y")
    # corner studs
    for sx in (-1, 1):
        for sz in (-1, 1):
            g.sphere((sx * (W / 2 + border * 0.55), -0.02, sz * (H / 2 + border * 0.55)), 0.038, "M_Gold", seg=8, rings=5)
    return g


def geo_roundel_plaque(R=1.05):
    """BR_Plaque_Hongqiao — double-sided roundel (facing -Y and +Y), brass rim."""
    g = Geo("BR_Plaque_Hongqiao")
    g.cyl((0, -0.045, 0), (0, 0.085, 0), R + 0.06, "M_RedPaintDark", seg=40)
    g.disc((0, -0.056, 0), R, "M_RoundelHongqiao", facing="-Y", seg=48, double_back=False)
    g.disc((0, 0.096, 0), R, "M_RoundelHongqiao", facing="+Y", seg=48, double_back=False)
    g.torus((0, 0.02, 0), R + 0.055, 0.052, "M_Brass", axis="Y", seg=48, tseg=8)
    # small back bracket bar to hang from cross brace
    g.box((0, 0.15, R + 0.12), (0.12, 0.10, 0.34), "M_SteelDark")
    return g


def geo_stele():
    """BR_Stele_Tongji — 石碑 on a bixi-style plinth with a tiled cap. Pivot bottom centre;
    inscribed face -Y."""
    g = Geo("BR_Stele_Tongji")
    # stepped base
    g.box((0, 0, 0.10), (1.55, 1.18, 0.20), "M_StoneBlockWarm")
    g.box((0, 0, 0.31), (1.32, 0.98, 0.22), "M_StoneBlock")
    # bixi (turtle) body
    g.sphere((0, 0.02, 0.53), 0.42, "M_StoneTrim", seg=18, rings=9, scale=(1.28, 1.05, 0.62))
    g.sphere((0, -0.47, 0.60), 0.17, "M_StoneTrim", seg=12, rings=7, scale=(0.95, 1.25, 0.95))
    g.sphere((0, -0.63, 0.66), 0.095, "M_StoneTrim", seg=10, rings=6, scale=(1.05, 1.2, 0.85))
    for sx in (-1, 1):
        g.sphere((sx * 0.27, -0.26, 0.435), 0.13, "M_StoneTrim", seg=10, rings=6, scale=(1.0, 1.3, 0.62))
        g.sphere((sx * 0.29, 0.32, 0.435), 0.14, "M_StoneTrim", seg=10, rings=6, scale=(1.0, 1.3, 0.62))
    # tablet
    g.box((0, 0.05, 1.36), (0.98, 0.22, 1.66), "M_StoneBlock")
    g.box((0, 0.05, 0.60), (1.10, 0.32, 0.14), "M_StoneTrim")
    g.text_quad((0, -0.066, 1.40), 0.86, 1.42, "M_SteleTongji", facing="-Y")
    # cap: small stone "roof" + finial
    cap = [(-0.70, 2.20), (0.70, 2.20), (0.34, 2.54), (-0.34, 2.54)]
    g.prism(cap, -0.26, 0.36, "M_StoneTrim")
    g.sphere((0, 0.05, 2.64), 0.11, "M_StoneTrim", seg=10, rings=6)
    g.cyl((0, 0.05, 2.69), (0, 0.05, 2.86), 0.065, "M_StoneTrim", seg=8, r2=0.015)
    return g


def geo_plaque_tongji():
    return geo_plaque(2.52, 0.82, "M_PlaqueTongji")


def geo_plaque_yanyu():
    return geo_plaque(3.10, 0.86, "M_PlaqueYanyu")


# ============================================================================ kit registry
KIT_BUILDERS = [
    ("BR_StoneStep", lambda: geo_stone_step()),
    ("BR_ArchVoussoir", lambda: geo_voussoir()),
    ("BR_PierBlock", lambda: geo_pier_block()),
    ("BR_AbutmentBlock", lambda: geo_abutment_block()),
    ("BR_Cutwater", lambda: geo_cutwater()),
    ("BR_BalusterPanel", lambda: geo_baluster_panel()),
    ("BR_Post", lambda: geo_post()),
    ("BR_StoneLion", lambda: geo_lion()),
    ("BR_StoneLantern", lambda: geo_stone_lantern()),
    ("BR_CorridorColumn", lambda: geo_corridor_column()),
    ("BR_TimberFrame", lambda: geo_timber_frame()),
    ("BR_RoofTileBay", lambda: geo_roof_tile_bay()),
    ("BR_RoofRidge", lambda: geo_roof_ridge()),
    ("BR_RoofFinial", lambda: geo_roof_finial()),
    ("BR_GablePanel", lambda: geo_gable_panel()),
    ("BR_Meirenkao", lambda: geo_meirenkao()),
    ("BR_Lantern", lambda: geo_lantern()),
    ("BR_LanternPost", lambda: geo_lantern_post()),
    ("BR_SteelRibSegment", lambda: geo_rib_seg()),
    ("BR_HangerRod", lambda: geo_hanger_rod()),
    ("BR_SteelNode", lambda: geo_steel_node()),
    ("BR_CrossBrace", lambda: geo_cross_brace()),
    ("BR_RailBay", lambda: geo_rail_bay()),
    ("BR_RailPost", lambda: geo_rail_post()),
    ("BR_DeckSegment_Steel", lambda: geo_deck_steel_seg()),
    ("BR_LightTube", lambda: geo_light_tube()),
    ("BR_Plaque_Tongji", lambda: geo_plaque_tongji()),
    ("BR_Plaque_Yanyu", lambda: geo_plaque_yanyu()),
    ("BR_Plaque_Hongqiao", lambda: geo_roundel_plaque()),
    ("BR_Stele_Tongji", lambda: geo_stele()),
]

# pivot / usage notes for the manifest (exported into kit_index.json)
KIT_NOTES = {
    "BR_StoneStep": ("bottom centre of tread", "1.0 x 6.4 x 0.30 m tread, nosing lip; scale X/Y per stair run", "stone_block / stone_block_warm"),
    "BR_ArchVoussoir": ("centre of intrados face", "chord 1.0, radial 0.74, ring depth 0.70; +X tangent, +Z radial", "stone_block"),
    "BR_PierBlock": ("bottom centre", "1.8 x 3.2 x 0.68 m ashlar course", "stone_block"),
    "BR_AbutmentBlock": ("bottom centre", "2.0 x 0.8 x 0.70 m abutment/quay block", "stone_ashlar"),
    "BR_Cutwater": ("bottom centre of back face; nose +Y", "L 2.2, W 1.8, H 2.9, tip H 1.1", "stone_mossy + stone_block cap"),
    "BR_BalusterPanel": ("bottom centre", "2.0 x 0.82 m panel between posts, diamond boss both faces", "stone_block + stone_trim"),
    "BR_Post": ("bottom centre", "0.38 sq x 1.46 m, lotus-bud finial", "stone_block + stone_trim"),
    "BR_StoneLion": ("bottom centre; faces -Y", "1.04 x 1.30 x ~2.45 m guardian lion on pedestal (1.04 wide)", "stone_block + stone_trim + bronze"),
    "BR_StoneLantern": ("bottom centre", "0.62 sq x 2.22 m, four warm emissive windows", "stone + glow_warm"),
    "BR_CorridorColumn": ("bottom centre of plinth", "2.9 m timber post on stone drum plinth, 雀替 brackets", "wood_dark + stone_trim"),
    "BR_TimberFrame": ("column-top line centre (z=0)", "2.0 m bay bent, 7.36 m wide, rafters + king post + purlins; ridge +1.62", "wood_dark"),
    "BR_RoofTileBay": ("z=0 at top-plate; x centred", "2.0 m wide bay, 9.1 m across eaves, concave grey-tile slope, 筒瓦 rows, 瓦当 ends", "roof tile + ceramic + wood_dark"),
    "BR_RoofRidge": ("centre line, z=0 at roof apex", "2.0 m ridge roll with crest and gold studs", "ceramic_dark + gold"),
    "BR_RoofFinial": ("base centre, curls +X", "~1.1 m upturned horn (翘角)", "ceramic_dark + gold"),
    "BR_GablePanel": ("bottom centre; faces +/-X", "6.6 m x 1.62 m timber gable infill", "wood_dark + wood_teak"),
    "BR_Meirenkao": ("bottom centre; seat faces -Y", "1.64 m bench, leaning spindle backrest", "wood_teak + wood_dark"),
    "BR_Lantern": ("hanging point at top (z=0)", "0.49 m dia x 1.12 m drop red silk lantern", "lantern_red + gold + tassel"),
    "BR_LanternPost": ("bottom centre", "0.56 sq x 3.46 m red steel post with two lanterns", "red paint + stone + brass"),
    "BR_SteelRibSegment": ("segment centre (x tangent, z depth)", "2.0 x 0.58 x 0.80 m box rib, flanges, splice plates, riveted", "red paint + dark red"),
    "BR_HangerRod": ("top pin centre (z=0); hangs -Z", "3.0 m hanger, clevises, turnbuckle, pins; scale Z for chord", "red paint + steel galv"),
    "BR_SteelNode": ("centre; plates face +/-Y", "0.76 x 0.68 m bolted gusset with 6 bolts + knuckle pin", "red paint + steel galv + brass"),
    "BR_CrossBrace": ("midpoint between ribs at rib centreline", "6.0 m wide X-brace with brass ring; spans Y", "red paint + brass"),
    "BR_RailBay": ("bottom centre; spans X", "2.0 m bay: handrail, 2 rails, 7 balusters, warm LED strip", "red gloss + glow_warm"),
    "BR_RailPost": ("bottom centre", "0.22 sq x 1.40 m newel with brass ball", "red gloss + brass"),
    "BR_DeckSegment_Steel": ("deck TOP centre; structure below", "2.0 x 5.2 m teak plank deck on red steel stringers", "wood_teak + red paint + steel"),
    "BR_LightTube": ("centre; runs X", "2.0 m linear warm LED tube with clips", "glow_warm + steel_dark"),
    "BR_Plaque_Tongji": ("centre; face -Y", "2.52 x 0.82 m plaque 「通济桥」", "plaque_tongji + wood_dark + gold"),
    "BR_Plaque_Yanyu": ("centre; face -Y", "3.10 x 0.86 m plaque 「烟雨廊桥」", "plaque_yanyu + wood_dark + gold"),
    "BR_Plaque_Hongqiao": ("centre; double sided", "2.1 m dia roundel 「虹桥」", "roundel_hongqiao + red paint + brass"),
    "BR_Stele_Tongji": ("bottom centre; face -Y", "1.55 x 1.18 x 2.86 m inscribed stele on bixi plinth", "stone_block + stele_tongji"),
}


# ============================================================================ assembler
class Assembler:
    def __init__(self, name, mats, collection):
        self.name = name
        self.mats = mats
        self.col = collection
        self.root = mk.make_empty(name, collection)
        self.cache = {}
        self.mesh_count = 0
        self.inst_count = 0
        self.unique_geo = {}

    def add(self, geo, name=None, matrix=None):
        nm = name or geo.name
        obj = mk.realize(geo, self.mats, self.col, name=nm)
        obj.parent = self.root
        obj.matrix_local = matrix if matrix is not None else Matrix.Identity(4)
        self.mesh_count += 1
        self.inst_count += 1
        self.unique_geo[obj.name] = geo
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
            self.unique_geo[key] = geo
            return obj
        obj = mk.instance(self.cache[key], name, matrix, parent=self.root, collection=self.col)
        self.inst_count += 1
        return obj

    def stats(self):
        """Total tris counted per placed object (instances counted each time)."""
        tris = 0
        per = {}
        for o in self.root.children:
            if o.type == "MESH":
                t = sum(max(0, len(p.vertices) - 2) for p in o.data.polygons)
                tris += t
                grp = o.name.split("_")[0] if "_" in o.name else o.name
                per[grp] = per.get(grp, 0) + t
        return {"objects": self.inst_count, "unique_meshes": self.mesh_count, "tris": tris}


# ============================================================================ helper: profile & matrices
def _xz_matrix(origin, tangent_xz, scale=(1, 1, 1), ydir=(0, 1, 0)):
    """Matrix whose local X follows tangent in XZ plane, local Y = world Y, local Z = up normal."""
    tx, tz = tangent_xz
    ln = sqrt(tx * tx + tz * tz)
    tx, tz = tx / ln, tz / ln
    # xdir x ydir = (-tz, 0, tx) = up normal
    return basis(origin, (tx, 0, tz), ydir, (-tz, 0, tx), scale)


def _sm(x):
    x = max(-1.0, min(1.0, x))
    return x * x * (3 - 2 * x)


# ============================================================================ TONGJI BRIDGE
def tongji_profile(x, A=8.0, B=7.0, zs=0.9, L=12.8, ztop=9.95, zend=1.65):
    """Return (deck_top, intrados_z, extrados_z, opening_half_width_at_z)."""
    ax = abs(x)
    if ax <= L:
        ztop_x = zend + (ztop - zend) * (cos(pi * ax / (2 * L)) ** 1.13)
    else:
        ztop_x = zend
    # intrados ellipse: (x/A)^2 + ((z-zs)/B)^2 = 1
    if ax < A:
        z_int = zs + B * sqrt(max(0.0, 1 - (ax / A) ** 2))
    else:
        z_int = None
    return ztop_x, z_int


def _tongji_arch_ext(x, A=8.0, B=7.0, zs=0.9, ext=0.74):
    """Extrados height at x for the radial-offset ellipse (approx: offset vertically by ext)."""
    ax = abs(x)
    if ax >= A + 0.36:
        return None
    # solve x = (A + ext*cos) cosθ ; z = zs + (B + ext*sin) sinθ  -> approximate by scaling
    # use ellipse with semi-axes A+0.45, B+ext for a clean outer boundary
    a2, b2 = A + 0.50, B + ext
    if ax >= a2:
        return zs
    return zs + b2 * sqrt(max(0.0, 1 - (ax / a2) ** 2))


def build_tongji(mats, collection):
    """Assemble 通济桥 from kit parts: 18 voussoirs per side, graded stone steps,
    balustrade bays, cutwaters, lions, lanterns, side plaques and a stele."""
    asm = Assembler("TongjiBridge", mats, collection)
    A, B, zs, T = 8.0, 7.0, 0.9, 0.74
    L = 12.8               # arch/camber region half length
    ztop, zend = 9.95, 1.65
    HW = 3.2               # walkway half width
    WALL_T = 0.50          # spandrel wall thickness
    Y_OUT = HW             # outer wall face at |y| = 3.2
    Y_IN = HW - WALL_T     # 2.7
    PROF = lambda x: tongji_profile(x, A, B, zs, L, ztop, zend)[0]

    # ---------- 1. arch ring voussoirs + barrel soffit (both faces = 2 rings of 19 stones)
    N_V = 19
    arc_pts = []
    for i in range(241):
        th = pi * i / 240.0
        arc_pts.append((A * cos(th), zs + B * sin(th)))
    # cumulative arc length
    cum = [0.0]
    for i in range(1, len(arc_pts)):
        cum.append(cum[-1] + math.hypot(arc_pts[i][0] - arc_pts[i - 1][0], arc_pts[i][1] - arc_pts[i - 1][1]))
    total_arc = cum[-1]

    def arc_at(s):
        for i in range(1, len(cum)):
            if cum[i] >= s:
                t = (s - cum[i - 1]) / max(1e-9, cum[i] - cum[i - 1])
                x = arc_pts[i - 1][0] * (1 - t) + arc_pts[i][0] * t
                z = arc_pts[i - 1][1] * (1 - t) + arc_pts[i][1] * t
                return x, z
        return arc_pts[-1]

    for k in range(N_V):
        s0, s1 = total_arc * k / N_V, total_arc * (k + 1) / N_V
        sm_ = (s0 + s1) / 2.0
        x0, z0 = arc_at(sm_)
        th = atan2((z0 - zs) / B, x0 / A)
        # outward normal of ellipse
        nx, nz = cos(th) / A, sin(th) / B
        ln = math.hypot(nx, nz); nx /= ln; nz /= ln
        # tangent (theta increasing: x decreases)
        tx, tz = -A * sin(th), B * cos(th)
        ln = math.hypot(tx, tz); tx /= ln; tz /= ln
        chord = (s1 - s0) * 1.035
        radial = T + (0.09 if k == N_V // 2 else (0.035 if k % 2 == 0 else 0.0))
        depth = 0.70
        # intrados face midpoint = P + normal*(-0.02) so ring is slightly proud of wall
        # local X is -tangent (to keep right handed X,Y,Z: X=-T => X x Y = N)
        M = basis((x0, 0, z0), (-tx, 0, -tz), (0, 1, 0), (nx, 0, nz), scale=(chord, 1.0, radial))
        # depth is along Y; scale Y so the block sits at outer face y = -3.40 .. -3.40+depth (protrude 0.20)
        # handle by placing via x/y offset: we use two separate instances per side with translate in local Y
        for sy in (-1, 1):
            # local Y=+1 is world +Y.  outer face is at |y|=Y_OUT+0.20
            # block spans depth=0.78 along local Y: choose centre so outer face protrudes 0.20 beyond wall
            prot = 0.20 if k != N_V // 2 else 0.27
            yc = sy * (Y_OUT + prot - 0.80 / 2.0)
            pos = Vector((x0, yc, z0)) - Vector((nx, 0, nz)) * 0.0
            Mk = basis((x0, yc, z0), (-tx, 0, -tz), (0, 1, 0), (nx, 0, nz), scale=(chord, 0.80, radial))
            tone = "warm" if k % 3 == 0 else ("dark" if k % 3 == 1 else "base")
            geokey = "vous_" + tone
            mat = {"warm": "M_StoneBlockWarm", "dark": "M_StoneBlock", "base": "M_StoneBlock"}[tone]
            asm.inst(geokey, lambda m=mat: geo_voussoir(1.0, T, 1.0, m), "ArchVoussoir_%02d_%s" % (k + 1, "front" if sy < 0 else "back"), Mk)
    # barrel soffit: 7 voussoir courses across the width, slightly stepped, dark-ish stone with joints
    n_course = 7
    for c in range(n_course):
        ya, yb = -HW + c * (2 * HW / n_course), -HW + (c + 1) * (2 * HW / n_course)
        inset = 0.022 if c % 2 == 0 else 0.0
        g = Geo("TongjiSoffit")
        for i in range(64):
            th0, th1 = pi * i / 64.0, pi * (i + 1) / 64.0
            def P(th, dd):
                # offset inwards along normal by dd
                nx, nz = cos(th) / A, sin(th) / B
                ln = math.hypot(nx, nz)
                return (A * cos(th) - dd * nx / ln, zs + B * sin(th) - dd * nz / ln)
            p0 = P(th0, inset + 0.015); p1 = P(th1, inset + 0.015)
            # face looking INTO the opening (downward/inward): normal = +inward
            # theta from 0..pi: x goes +A -> -A. For viewer below looking up, order:
            g.add_quad((p0[0], ya, p0[1]), (p0[0], yb, p0[1]), (p1[0], yb, p1[1]), (p1[0], ya, p1[1]), "M_StoneBlock" if c % 2 else "M_StoneBlockWarm")
        asm.add(g, "ArchSoffit_Course_%d" % (c + 1))
    # small transverse rib bands at ring joints (emphasise voussoir joints from inside)
    for k in range(1, N_V):
        x0, z0 = arc_at(total_arc * k / N_V)
        g = Geo("TongjiSoffitJoint")
        for sy in (-1, 1):
            g.box((x0, sy * (HW - 0.06), z0 - 0.05), (0.10, 0.14, 0.10), "M_GraniteDark", rot=(0, 0, 0))
        asm.add(g, "SoffitJoint_%02d" % k)

    # ---------- 2. spandrel walls (x strips, following extrados -> deck bottom) + abutment masses
    def deck_bottom(x):
        return PROF(x) - 0.42

    n_sp = 42
    g_wall = Geo("TongjiSpandrel")
    for i in range(n_sp):
        xa, xb = -12.8 + 25.6 * i / n_sp, -12.8 + 25.6 * (i + 1) / n_sp
        xm = (xa + xb) / 2
        zt = deck_bottom(xm)
        ext = _tongji_arch_ext(xm, A, B, zs, T)
        zb = ext if (ext is not None and abs(xm) <= A + 0.5) else -1.0
        if ext is not None and abs(xm) > A:
            zb = max(ext, -1.0)
        h = zt - zb
        if h <= 0.01:
            continue
        for sy in (-1, 1):
            g_wall.box((xm, sy * (HW - WALL_T / 2), zb + h / 2), (xb - xa + 0.015, WALL_T, h), "M_StoneAshlar")
    # abutment masses (solid) x 8.05..12.8, z -1.2..deck_bottom
    for sx in (-1, 1):
        nseg = 6
        for i in range(nseg):
            xa = 8.02 + (12.8 - 8.02) * i / nseg
            xb = 8.02 + (12.8 - 8.02) * (i + 1) / nseg
            xm = sx * (xa + xb) / 2
            zt = deck_bottom(abs(xm)) - 0.02
            g_wall.box((xm, 0, (-1.2 + zt) / 2), (xb - xa + 0.02, 2 * HW - 0.02, zt + 1.2), "M_StoneAshlar")
    asm.add(g_wall, "SpandrelAndAbutment")

    # waterline moss plinth + continuous stone string course following the deck profile
    g_base = Geo("TongjiPlinth")
    for sx in (-1, 1):
        g_base.box((sx * (8.02 + 0.14), 0, 0.42), (0.32, 2 * HW + 0.26, 0.90), "M_StoneMossy")
        for sy in (-1, 1):
            g_base.box((sx * 10.7, sy * (HW + 0.12), 0.42), (5.3, 0.32, 0.90), "M_StoneMossy")
    # continuous cornice band just below the balustrade (12 chord segments per side)
    for sy in (-1, 1):
        for i in range(16):
            x0, x1 = -L + 2 * L * i / 16, -L + 2 * L * (i + 1) / 16
            z0, z1 = PROF(x0) - 0.10, PROF(x1) - 0.10
            dx, dz = x1 - x0, z1 - z0
            ln = math.hypot(dx, dz)
            M = _xz_matrix(((x0 + x1) / 2, sy * (HW + 0.05), (z0 + z1) / 2), (dx, dz),
                           scale=(ln / 2.0, 1.0, 1.0))
            g_base.pushm(M)
            g_base.box((0, 0, 0), (2.0, 0.22, 0.17), "M_StoneTrim")
            g_base.pop()
    asm.add(g_base, "PlinthAndStringCourse")

    # ---------- 3. deck fill + graded stone steps (bridge climbs from both banks)
    g_fill = Geo("TongjiDeckFill")
    nseg = 32
    for i in range(nseg):
        xa, xb = -L + 2 * L * i / nseg, -L + 2 * L * (i + 1) / nseg
        za, zb = PROF(xa), PROF(xb)
        g_fill.add_quad((xa, -HW, za - 0.50), (xa, HW, za - 0.50), (xb, HW, zb - 0.50), (xb, -HW, zb - 0.50), "M_StoneTrim")
        g_fill.add_quad((xa, -HW, za - 0.18), (xb, -HW, zb - 0.18), (xb, HW, zb - 0.18), (xa, HW, za - 0.18), "M_StoneTrim")
    asm.add(g_fill, "DeckFill")

    # graded steps: walk from centre outwards, each stair drop ~0.185m; flat centre slabs long
    steps = []  # (x0,x1,ztop)
    x_cur = 0.0
    z_cur = PROF(0.0)
    # centre landing split into 2 gentle slabs
    while x_cur < L - 1e-6:
        target = max(z_cur - 0.185, PROF(L))
        # find next x on profile (monotonic): bisection
        lo, hi = x_cur, L
        if PROF(L) >= target - 1e-6:
            x_next = L
        else:
            for _ in range(40):
                mid = (lo + hi) / 2
                if PROF(mid) > target:
                    lo = mid
                else:
                    hi = mid
            x_next = (lo + hi) / 2
        x_next = max(x_next, x_cur + 0.16)
        x_next = min(x_next, L)
        # make sure top z is the OUTER edge top (no step rises toward centre)
        z_top = PROF(x_next)
        steps.append((x_cur, x_next, max(z_top, z_cur - 0.24)))
        x_cur = x_next
        z_cur = z_top
    for sx in (-1, 1):
        for i, (xa, xb, zt) in enumerate(steps):
            run = xb - xa
            xc = sx * (xa + xb) / 2
            # scale canonical step (run 1.0, width 6.4, rise 0.30) to this tread
            M = mat4((xc, 0, zt - 0.30), scale=(run + 0.02, (2 * HW) / 6.4, 1.0))
            asm.inst("TongjiStep",
                     lambda: geo_stone_step(run=1.0, width=6.4, rise=0.30),
                     "StoneStep_%s_%02d" % ("L" if sx < 0 else "R", i + 1), M)

    def tread_z(x):
        ax = abs(x)
        for (xa, xb, zt) in steps:
            if ax <= xb + 1e-6:
                return zt
        return PROF(L)

    # ---------- 4. bridge-head landing + approach steps + wing walls
    LAND_X0, LAND_X1 = 12.8, 15.0
    LAND_Z = 1.72
    LAND_HW = 4.3
    g_land = Geo("TongjiLanding")
    for sx in (-1, 1):
        xa, xb = sx * LAND_X0, sx * LAND_X1
        xc = (xa + xb) / 2
        g_land.box((xc, 0, LAND_Z - 0.22), (LAND_X1 - LAND_X0, 2 * LAND_HW, 0.44), "M_Paving")          # paving slab
        g_land.box((xc, 0, (LAND_Z - 0.44 - 1.2) / 2), (LAND_X1 - LAND_X0 - 0.1, 2 * LAND_HW - 0.1, LAND_Z - 0.44 + 1.2), "M_StoneAshlar")  # abutment mass
        g_land.box((xc, 0, LAND_Z - 0.50), (LAND_X1 - LAND_X0 + 0.12, 2 * LAND_HW + 0.16, 0.16), "M_StoneTrim")  # cornice
        # wing-wall caps / kerbs
        for sy in (-1, 1):
            g_land.box((xc, sy * (LAND_HW - 0.12), LAND_Z + 0.18), (LAND_X1 - LAND_X0, 0.26, 0.36), "M_StoneBlock")
        # waterline moss band on abutment side faces
        g_land.box((xc, 0, 0.42), (LAND_X1 - LAND_X0 + 0.08, 2 * LAND_HW + 0.08, 0.36), "M_StoneMossy")
    # approach steps (4 steps, landing 1.72 -> bank 1.00), width 5.6
    n_app = 4
    for sx in (-1, 1):
        for i in range(n_app):
            zt = LAND_Z - (LAND_Z - 1.0) * (i + 1) / n_app
            xa = LAND_X1 + i * 0.31
            xc = sx * (xa + 0.31 / 2)
            M = mat4((xc, 0, zt - 0.30), scale=(0.31 + 0.02, 5.8 / 6.4, 1.0))
            asm.inst("TongjiApproachStep", lambda: geo_stone_step(run=1.0, width=6.4, rise=0.30),
                     "ApproachStep_%s_%d" % ("L" if sx < 0 else "R", i + 1), M)
        # flanking cheek walls for approach
        for sy in (-1, 1):
            g_land.box((sx * (LAND_X1 + 0.62), sy * 3.05, 0.82), (1.32, 0.34, 1.64), "M_StoneBlock")
            g_land.box((sx * (LAND_X1 + 0.62), sy * 3.05, 1.68), (1.42, 0.42, 0.12), "M_StoneTrim")
    asm.add(g_land, "LandingAndWingWalls")

    # ---------- 5. balustrade: posts + panels following the stepped deck edge
    NB = 12
    post_x = [-L + 0.28 + i * (2 * L - 0.56) / NB for i in range(NB + 1)]  # 13 posts, 12 bays
    for sy in (-1, 1):
        yy = sy * (HW - 0.26)
        for i, xp in enumerate(post_x):
            zp = tread_z(xp) + 0.02
            asm.inst("TongjiPost", geo_post, "BalusterPost_%s_%02d" % ("F" if sy < 0 else "B", i + 1), mat4((xp, yy, zp)))
        for i in range(NB):
            x0, x1 = post_x[i], post_x[i + 1]
            xm = (x0 + x1) / 2
            z0, z1 = tread_z(x0) + 0.06, tread_z(x1) + 0.06
            dx = x1 - x0
            dz = z1 - z0
            Lb = math.hypot(dx, dz) - 0.30
            c, s = dx / math.hypot(dx, dz), dz / math.hypot(dx, dz)
            M = _xz_matrix((xm, yy, (z0 + z1) / 2 - 0.02), (c, s), scale=(Lb / 2.0, 1.0, 1.0))
            asm.inst("TongjiBaluster", lambda: geo_baluster_panel(), "BalusterPanel_%s_%02d" % ("F" if sy < 0 else "B", i + 1), M)

    # ---------- 6. bridge-head furniture: lions, lanterns, plaque, stele
    for sx in (-1, 1):
        for sy in (-1, 1):
            # guardian lions on the landing (facing the approach: outward along X, turned 45deg)
            rz = 0.62 * sx
            asm.inst("TongjiLion", geo_lion, "StoneLion_%s%s" % ("E" if sx > 0 else "W", "N" if sy > 0 else "S"),
                     mat4((sx * 14.05, sy * 3.62, LAND_Z), (0, 0, rz), (0.82, 0.82, 0.82)))
            # stone lanterns on the outer corners
            asm.inst("TongjiStoneLantern", geo_stone_lantern, "StoneLantern_%s%s" % ("E" if sx > 0 else "W", "N" if sy > 0 else "S"),
                     mat4((sx * 12.95, sy * 3.95, LAND_Z)))
    # side plaques on both spandrels just under the balustrade at x = 0 (face -Y / +Y)
    for sy in (-1, 1):
        asm.inst("BR_Plaque_Tongji", geo_plaque_tongji, "Plaque_Tongji_%s" % ("Front" if sy < 0 else "Back"),
                 mat4((0, sy * (HW + 0.14), 9.06), (0, 0, 0 if sy < 0 else pi), (1.0, 1.0, 1.0)))
    # inscribed stele at the east bridge head, set on the bank beside the steps
    asm.inst("BR_Stele_Tongji", geo_stele, "Stele_Tongji", mat4((13.95, -4.95, 1.0), (0, 0, 0.16)))

    meta = {
        "root": "TongjiBridge", "style": "single-span high stone arch",
        "axis": "spans X, ship travels Y (glTF +Z); water surface z=0",
        "overall_length_m": round(2 * (LAND_X1 + 0.31 * n_app), 3),
        "deck_width_m": 6.4, "landing_width_m": 8.6,
        "arch_opening_width_m": 16.0, "arch_crown_intrados_m": round(zs + B, 3),
        "arch_springing_z_m": zs, "arch_rise_m": B, "deck_crown_top_m": ztop,
        "deck_end_top_m": round(zend, 3), "landing_top_m": LAND_Z,
        "clearance": {
            "opening_half_width_at_waterline_m": 8.0,
            "clear_width_at_ship_top_z6_9_m": round(2 * A * sqrt(max(0, 1 - ((6.9 - zs) / B) ** 2)), 2),
            "crown_intrados_z_m": round(zs + B, 2), "centre_x_m": 0.0,
            "min_vertical_clearance_over_6_9m_ship_m": round(zs + B - 6.9, 2),
            "required_ship_envelope_m": "5.5 wide x 6.9 high above waterline",
        },
        "steps_per_side": len(steps), "baluster_bays": NB, "voussoirs_per_ring": N_V,
    }
    return asm, meta


# ============================================================================ YANYU BRIDGE
def yanyu_profile(x, L=12.15, zc=8.46, ze=8.02):
    return ze + (zc - ze) * (1 - (min(abs(x), L) / L) ** 2)


def build_yanyu(mats, collection):
    """Assemble 烟雨廊桥: 2 stone cutwater piers (11.4 m navigable central span), timber
    deck on a high camber, 11-bay covered corridor (12 column stations, 12 roof bays),
    meirenkao benches, lanterns, long-side plaques and stone bridge-head stairs."""
    asm = Assembler("YanyuBridge", mats, collection)
    XL = 12.15                      # corridor deck half-length
    ZC, ZE = 8.46, 8.02             # deck top at centre / at ends
    PROF = lambda x: yanyu_profile(x, XL, ZC, ZE)
    DW = 3.5                        # deck half-width
    COL_Y = 2.85                    # column centre line
    COL_TOP = 11.20                 # common column-top / frame base height
    PLATE_TOP = COL_TOP + 0.33      # roof bay pivot z
    ROOF_HALF_Y = 4.55
    RIDGE_Z = 1.62
    PIER_X = 6.6

    # ---------- 1. stone piers (2) with cutwaters, cap courses & moss bands
    g_p = Geo("YanyuPiers")
    for sx in (-1, 1):
        px = sx * PIER_X
        ncourse = 11
        z_bot, z_top = -1.15, 6.95
        ch = (z_top - z_bot) / ncourse
        for i in range(ncourse):
            zc = z_bot + ch * (i + 0.5)
            mat = "M_StoneMossy" if i < 5 else ("M_StoneBlock" if i % 2 == 0 else "M_StoneBlockWarm")
            g_p.box((px, 0, zc), (1.84 - 0.012 * i, 3.30, ch - 0.02), mat)
        # pier cap
        g_p.box((px, 0, 7.07), (2.16, 3.72, 0.26), "M_StoneTrim")
        g_p.box((px, 0, 7.25), (2.30, 3.90, 0.16), "M_StoneTrim")
        # cutwaters on both faces (kit instances)
        for sy in (-1, 1):
            asm.inst("YanyuCutwater", lambda: geo_cutwater(L=2.2, W=1.86, hb=2.95, hf=1.1, zb=-0.9),
                     "Cutwater_%s%s" % ("E" if sx > 0 else "W", "N" if sy > 0 else "S"),
                     mat4((px, sy * 1.62, -1.0), (0, 0, 0 if sy > 0 else pi)))
        # timber corbel blocks on the pier top (visible from boat)
        for sy in (-1, 1):
            for k in range(3):
                g_p.box((px + (k - 1) * 0.62, sy * 2.05, 7.42), (0.30, 0.62, 0.26), "M_WoodDark")
        # brass plaque band on pier? skip
    # abutments at both banks (x 11.2..12.6), from -1.2 to deck underside
    for sx in (-1, 1):
        xa, xb = 11.15, 12.65
        xc = sx * (xa + xb) / 2
        g_p.box((xc, 0, 3.35), (xb - xa, 7.0, 9.1), "M_StoneAshlar")
        g_p.box((xc, 0, 7.70), (xb - xa + 0.2, 7.2, 0.35), "M_StoneTrim")
        g_p.box((xc, 0, 0.42), (xb - xa + 0.14, 7.14, 0.5), "M_StoneMossy")
    asm.add(g_p, "PiersCutwatersAndAbutments")

    # ---------- 2. timber under-deck: longitudinal girders, cross beams, deck slab, fascia
    g_d = Geo("YanyuDeck")
    nbay = 12
    xs = [-XL + 2 * XL * i / nbay for i in range(nbay + 1)]  # 13 stations
    for i in range(nbay):
        x0, x1 = xs[i], xs[i + 1]
        xm = (x0 + x1) / 2
        z0, z1 = PROF(x0), PROF(x1)
        dx, dz = x1 - x0, z1 - z0
        ln = math.hypot(dx, dz)
        # top deck surface (teak boards) + underside
        g_d.add_quad((x0, -DW, z0), (x1, -DW, z1), (x1, DW, z1), (x0, DW, z0), "M_WoodTeak")
        g_d.add_quad((x0, -DW, z0 - 0.24), (x0, DW, z0 - 0.24), (x1, DW, z1 - 0.24), (x1, -DW, z1 - 0.24), "M_WoodDark")
        # deck fascia strips (side faces) + cornice moulding
        for sy in (-1, 1):
            g_d.add_quad((x0, sy * DW, z0 - 0.24), (x1, sy * DW, z1 - 0.24), (x1, sy * DW, z1), (x0, sy * DW, z0), "M_WoodDark")
        # longitudinal edge girders + inner stringers under deck
        for yy in (-3.18, -2.72, 2.72, 3.18):
            M = _xz_matrix((xm, yy, (z0 + z1) / 2 - 0.24 - 0.17), (dx, dz), scale=(ln / 2.0, 1.0, 1.0))
            g_d.pushm(M)
            g_d.box((0, 0, 0), (2.0, 0.22, 0.34), "M_WoodDark")
            g_d.pop()
        # cross beams at bay centre (tie under deck)
        g_d.box((xm, 0, (z0 + z1) / 2 - 0.24 - 0.19), (0.24, 6.9, 0.32), "M_WoodDark")
        # white fascia board with a thin red accent? keep wood
    for sx in (-1, 1):
        # end fascia boards at deck ends
        g_d.box((sx * (XL - 0.05), 0, ZE - 0.36), (0.12, 2 * DW + 0.10, 0.46), "M_WoodDark")
    asm.add(g_d, "TimberDeckGirdersAndPlanks")

    # ---------- 3. corridor: 12 column stations (x=-11..11 step 2.0), 11 bays
    col_x = [-11.0 + 2.0 * i for i in range(12)]
    for i, cx in enumerate(col_x):
        zd = PROF(cx)
        for sy in (-1, 1):
            sc = (COL_TOP - zd - 0.02) / 2.9
            asm.inst("YanyuColumn", geo_corridor_column, "CorridorColumn_%s_%02d" % ("F" if sy < 0 else "B", i + 1),
                     basis((cx, sy * COL_Y, zd), (1, 0, 0), (0, 1, 0), (0, 0, 1), scale=(1.0, 1.0, sc)))
    # 12 transverse timber frames at columns + 12 roof bays (roof spans x -12..12)
    frame_x = col_x
    for i, cx in enumerate(frame_x):
        asm.inst("YanyuTimberFrame", geo_timber_frame, "TimberFrame_%02d" % (i + 1), mat4((cx, 0, COL_TOP)))
    roof_x = [-11.0 + 2.0 * i for i in range(12)]
    for i, cx in enumerate(roof_x):
        asm.inst("YanyuRoofBay", geo_roof_tile_bay, "RoofTileBay_%02d" % (i + 1), mat4((cx, 0, PLATE_TOP)))
        asm.inst("YanyuRoofRidge", geo_roof_ridge, "RoofRidge_%02d" % (i + 1), mat4((cx, 0, PLATE_TOP + RIDGE_Z + 0.07)))
    # ridge end finials + eave corner upturns
    for sx in (-1, 1):
        asm.inst("YanyuRoofFinial", geo_roof_finial, "RidgeFinial_%s" % ("E" if sx > 0 else "W"),
                 mat4((sx * 12.08, 0, PLATE_TOP + RIDGE_Z + 0.12), (0, 0, 0 if sx > 0 else pi), (1.05, 1.05, 1.05)))
        for sy in (-1, 1):
            # upturned eave corner horns, pointing outwards diagonally
            rz = math.atan2(sy * 1.0, sx * 1.0)
            asm.inst("YanyuRoofFinial", geo_roof_finial, "EaveCornerHorn_%s%s" % ("E" if sx > 0 else "W", "N" if sy > 0 else "S"),
                     mat4((sx * 11.86, sy * 4.48, PLATE_TOP + 0.12), (0, 0, rz), (0.72, 0.72, 0.72)))
    # gable panels at both ends + end plaques
    for sx in (-1, 1):
        asm.inst("YanyuGable", geo_gable_panel, "GablePanel_%s" % ("E" if sx > 0 else "W"),
                 mat4((sx * 11.06, 0, COL_TOP + 0.26)))
        asm.inst("BR_Plaque_Yanyu", geo_plaque_yanyu, "GablePlaque_%s" % ("E" if sx > 0 else "W"),
                 mat4((sx * 11.22, 0, COL_TOP + 1.34), (0, 0, pi / 2 * sx), (0.72, 0.72, 0.72)))
    # long-side hanging plaques (front = -Y, back = +Y), readable from the canal
    for sy in (-1, 1):
        asm.inst("BR_Plaque_Yanyu", geo_plaque_yanyu, "Plaque_Yanyu_%s" % ("Front" if sy < 0 else "Back"),
                 mat4((0, sy * 3.72, 10.62), (0, 0, 0 if sy < 0 else pi)))

    # ---------- 4. meirenkao benches in every bay, both sides (11 bays x 2)
    for i in range(11):
        xm = (col_x[i] + col_x[i + 1]) / 2
        zd = PROF(xm)
        for sy in (-1, 1):
            M = basis((xm, sy * 2.36, zd + 0.02), (1, 0, 0), (0, 1, 0), (0, 0, 1))
            if sy < 0:
                M = M @ rot_z(pi)
            asm.inst("YanyuMeirenkao", geo_meirenkao, "Meirenkao_%s_%02d" % ("F" if sy < 0 else "B", i + 1), M)

    # ---------- 5. red lanterns under the eaves (2 per column station = 24)
    for i, cx in enumerate(col_x):
        for sy in (-1, 1):
            asm.inst("YanyuLantern", geo_lantern, "RedLantern_%s_%02d" % ("F" if sy < 0 else "B", i + 1),
                     mat4((cx, sy * 3.28, COL_TOP - 0.08)))
    # ---------- 6. railings outside benches (low, between columns) & landing / stairs
    g_rail = Geo("YanyuSideRails")
    for i in range(11):
        x0, x1 = col_x[i], col_x[i + 1]
        z0, z1 = PROF(x0), PROF(x1)
        xm = (x0 + x1) / 2
        dx, dz = x1 - x0, z1 - z0
        ln = math.hypot(dx, dz)
        for sy in (-1, 1):
            yy = sy * 3.12
            M = _xz_matrix((xm, yy, (z0 + z1) / 2 + 0.02), (dx, dz), scale=(ln / 2.0, 1.0, 1.0))
            g_rail.pushm(M)
            g_rail.box((0, 0, 0.92), (2.0, 0.075, 0.085), "M_WoodTeak")
            g_rail.box((0, 0, 0.54), (2.0, 0.045, 0.06), "M_WoodDark")
            for k in range(8):
                g_rail.box((-0.875 + k * 0.25, 0, 0.30), (0.05, 0.05, 0.58), "M_WoodDark")
            g_rail.box((0, 0, 0.05), (2.0, 0.075, 0.09), "M_WoodDark")
            g_rail.pop()
    asm.add(g_rail, "SideRails")

    # ---------- 7. bridge-head landings + grand stone staircases (both sides) + lantern posts
    LZ = ZE
    LAND0, LAND1 = 12.15, 12.95
    STAIR_W = 3.2
    n_st = 32
    RISE = (LZ - 1.0) / n_st
    RUN = 0.21
    stair_end = LAND1 + RUN * n_st
    g_l = Geo("YanyuStairsLanding")
    for sx in (-1, 1):
        # landing slab on abutment
        g_l.box((sx * (LAND0 + LAND1) / 2, 0, LZ - 0.20), (LAND1 - LAND0, 7.0, 0.40), "M_Paving")
        g_l.box((sx * (LAND0 + LAND1) / 2, 0, LZ - 0.47), (LAND1 - LAND0 + 0.06, 7.12, 0.18), "M_StoneTrim")
        # landings side cheek posts (newel posts from kit)
        for sy in (-1, 1):
            asm.inst("YanyuNewel", lambda: geo_post(1.36), "LandingNewel_%s%s" % ("E" if sx > 0 else "W", "N" if sy > 0 else "S"),
                     mat4((sx * 12.52, sy * 3.38, LZ), (0, 0, 0), (0.9, 0.9, 0.9)))
        # stairs steps (stone treads)
        for i in range(n_st):
            zt = LZ - RISE * (i + 1)                 # top of this tread
            xc = sx * (LAND1 + RUN * (i + 0.5))
            M = mat4((xc, 0, zt - 0.30), scale=(RUN + 0.02, STAIR_W / 6.4, 1.0))
            asm.inst("YanyuStairStep", lambda: geo_stone_step(run=1.0, width=6.4, rise=0.30),
                     "StairStep_%s_%02d" % ("E" if sx > 0 else "W", i + 1), M)
        # sloped stone cheek walls + top rail + newel every 8 steps
        run_tot = RUN * n_st
        rise_tot = LZ - 1.0
        slen = math.hypot(run_tot, rise_tot)
        sxdir = sx * run_tot / slen
        szdir = -rise_tot / slen
        for sy in (-1, 1):
            yy = sy * (STAIR_W / 2 + 0.14)
            origin = (sx * (LAND1 + run_tot / 2), yy, (LZ + 1.0) / 2 + 0.42)
            M = _xz_matrix(origin, (sxdir, szdir), scale=(slen / 2.0, 1.0, 1.0))
            g_l.pushm(M)
            g_l.box((0, 0, 0), (2.0, 0.26, 0.74), "M_StoneAshlar")
            g_l.box((0, 0, 0.40), (2.0, 0.34, 0.14), "M_StoneTrim")
            g_l.pop()
            for k in range(5):
                tt = k / 4.0
                xx = sx * (LAND1 + run_tot * tt)
                zz = LZ - rise_tot * tt + 0.40
                g_l.box((xx, yy, zz + 0.10), (0.36, 0.40, 0.95), "M_StoneBlock")
                g_l.sphere((xx, yy, zz + 0.66), 0.135, "M_StoneTrim", seg=10, rings=6)
        # solid stone under-stair wedge base to ground
        for i in range(6):
            tt = i / 6.0
            xx = sx * (LAND1 + run_tot * (tt + 1 / 12.0))
            hh = (LZ - rise_tot * tt) - 0.35
            g_l.box((xx, 0, max(0.3, hh / 2)), (run_tot / 6 - 0.02, STAIR_W - 0.3, max(0.3, hh)), "M_StoneAshlar")
    asm.add(g_l, "LandingAndGrandStairs")
    # red lantern posts on the four landing corners
    for sx in (-1, 1):
        for sy in (-1, 1):
            asm.inst("YanyuLanternPost", geo_lantern_post, "LanternPost_%s%s" % ("E" if sx > 0 else "W", "N" if sy > 0 else "S"),
                     mat4((sx * 13.10, sy * 4.42, 1.0), (0, 0, 0), (1.12, 1.12, 1.12)))

    meta = {
        "root": "YanyuBridge", "style": "stone-pier covered timber bridge (廊桥)",
        "axis": "spans X, ship travels Y (glTF +Z); water surface z=0",
        "corridor_length_m": 22.0, "roof_length_m": 24.0, "deck_length_m": round(2 * XL, 2),
        "deck_width_m": 7.0, "roof_span_m": 9.1, "column_bays": 11, "roof_bays": 12,
        "pier_centres_x_m": [-PIER_X, PIER_X], "pier_width_x_m": 1.84,
        "central_clear_span_m": round(2 * (PIER_X - 0.92), 2),
        "side_spans_m": round(11.15 - (PIER_X + 0.92), 2),
        "deck_top_centre_m": ZC, "deck_top_end_m": ZE, "roof_ridge_top_m": round(PLATE_TOP + RIDGE_Z + 0.37, 2),
        "overall_length_incl_stairs_m": round(2 * stair_end, 2),
        "stair_rise_m": round(RISE, 3), "stair_run_m": RUN, "stair_steps": n_st,
        "clearance": {
            "central_span_between_piers_m": round(2 * (PIER_X - 0.92), 2),
            "centre_x_m": 0.0,
            "deck_soffit_at_centre_z_m": round(ZC - 0.24 - 0.32, 2),
            "clear_height_over_6_9m_ship_m": round(ZC - 0.24 - 0.32 - 6.9, 2),
            "note": "lowest overhead timber = longitudinal edge girder soffit at x~0; central 6.0 m of width is clear above 7.6 m",
            "required_ship_envelope_m": "5.5 wide x 6.9 high above waterline",
        },
    }
    return asm, meta


# ============================================================================ HONGQIAO BRIDGE
def hongqiao_deck(x, L=17.0, zc=9.40, ze=2.50):
    ax = min(abs(x), L)
    return ze + (zc - ze) * (cos(pi * ax / (2 * L)) ** 1.15)


def hongqiao_rib(x, L=17.0, zs=3.0, zc=15.80):
    ax = min(abs(x), L)
    return zs + (zc - zs) * (1 - (ax / L) ** 2)


def hongqiao_rib_slope(x, L=17.0, zs=3.0, zc=15.80):
    ax = min(abs(x), L)
    return -(2 * (zc - zs) * ax / (L * L)) * (1 if x >= 0 else -1)


def build_hongqiao(mats, collection):
    """Assemble 虹桥: through tied-arch, two red riveted box ribs (17 m half-span),
    14 rib segments per side, 13 hanger pairs, 4 cross braces, cambered steel/timber
    deck (17 segments), red railing bays, LED arch tubes, bridge-head lantern posts,
    crown roundel 「虹桥」 and stone stair approaches."""
    asm = Assembler("Hongqiao", mats, collection)
    RL = 17.0                    # rib half span
    ZS, ZRC = 3.0, 15.80         # rib springing / crown centre heights
    RIB_Y = 3.00                 # rib centre y (rib width 0.58)
    RIB_W, RIB_D = 0.58, 0.80
    DECK_W = 5.20
    DECK_HW = DECK_W / 2
    DL = 17.0                    # deck camber half-length
    ZDC, ZDE = 9.40, 2.50
    PROF = lambda x: hongqiao_deck(x, DL, ZDC, ZDE)
    RIB = lambda x: hongqiao_rib(x, RL, ZS, ZRC)

    # ---------- 1. two arch ribs, segmented (NSEG per rib), with kit rib segments
    NSEG = 16
    seg_xs = [-RL + 2 * RL * i / NSEG for i in range(NSEG + 1)]
    for sy in (-1, 1):
        yy = sy * RIB_Y
        for i in range(NSEG):
            x0, x1 = seg_xs[i], seg_xs[i + 1]
            z0, z1 = RIB(x0), RIB(x1)
            xm = (x0 + x1) / 2
            zm = (z0 + z1) / 2
            dx, dz = x1 - x0, z1 - z0
            ln = math.hypot(dx, dz)
            c, s = dx / ln, dz / ln
            M = basis((xm, yy, zm), (c, 0, s), (0, 1, 0), (-s, 0, c), scale=(ln / 2.0, 1.0, 1.0))
            asm.inst("HongqiaoRibSeg_%d" % (i % 4), lambda: geo_rib_seg(2.0, RIB_W, RIB_D),
                     "ArchRib_%s_%02d" % ("F" if sy < 0 else "B", i + 1), M)
        # springing anchor blocks (concrete + red bearing plates) at both ends
        for sx in (-1, 1):
            g_a = Geo("HongqiaoAnchor")
            xa = sx * (RL + 0.05)
            g_a.box((xa, yy, 2.30), (1.85, 1.25, 2.7), "M_GraniteDark")
            g_a.box((xa, yy, 3.62), (1.95, 1.35, 0.22), "M_StoneTrim")
            g_a.box((xa - sx * 0.25, yy, 3.86), (0.95, 0.86, 0.28), "M_RedPaintDark")
            for k in range(4):
                g_a.cyl((xa - sx * 0.25 + (k - 1.5) * 0.22, yy, 3.95), (xa - sx * 0.25 + (k - 1.5) * 0.22, yy, 4.12), 0.045, "M_SteelGalv", seg=8)
            g_a.box((xa, yy, 1.15), (2.05, 1.45, 0.50), "M_StoneMossy")
            asm.add(g_a, "RibAnchor_%s%s" % ("E" if sx > 0 else "W", "N" if sy > 0 else "S"))

    # ---------- 2. hangers: 12 pairs per side between deck and rib (x = -15.4 .. 15.4 step 2.8)
    hanger_xs = [-15.4 + 2.8 * i for i in range(12)]
    for sy in (-1, 1):
        yy = sy * RIB_Y                 # hangers in the rib plane, outboard of the deck edge
        for i, hx in enumerate(hanger_xs):
            zr = RIB(hx) - RIB_D / 2 - 0.04
            zd = PROF(hx) + 0.02
            Lh = zr - zd
            asm.inst("HongqiaoHanger", lambda: geo_hanger_rod(3.0), "Hanger_%s_%02d" % ("F" if sy < 0 else "B", i + 1),
                     basis((hx, yy, zr), (1, 0, 0), (0, 1, 0), (0, 0, 1), scale=(1.0, 1.0, Lh / 3.0)))
            # gusset node at the rib side (outside face) and deck-end fitting (under deck)
            asm.inst("HongqiaoNode", geo_steel_node, "HangerRibNode_%s_%02d" % ("F" if sy < 0 else "B", i + 1),
                     mat4((hx, sy * RIB_Y, RIB(hx) - RIB_D / 2 - 0.26), (0, 0, 0), (0.86, 0.86, 0.86)))
            asm.inst("HongqiaoNode", geo_steel_node, "HangerDeckNode_%s_%02d" % ("F" if sy < 0 else "B", i + 1),
                     mat4((hx, sy * RIB_Y, PROF(hx) - 0.24), (0, 0, 0), (0.66, 0.66, 0.58)))
    # outrigger beams linking the deck edge stringers to the hanger feet
    g_out = Geo("HongqiaoOutriggers")
    for sy in (-1, 1):
        for hx in hanger_xs:
            zd = PROF(hx)
            g_out.box((hx, sy * (DECK_HW + 0.18), zd - 0.23), (0.20, 0.72, 0.28), "M_RedPaint")
            g_out.box((hx, sy * (DECK_HW + 0.10), zd - 0.42), (0.52, 0.22, 0.10), "M_RedPaintDark")
            for k in range(2):
                g_out.cyl((hx + (k - 0.5) * 0.11, sy * (DECK_HW + 0.40), zd - 0.23), (hx + (k - 0.5) * 0.11, sy * (DECK_HW + 0.56), zd - 0.23), 0.035, "M_SteelGalv", seg=6)
    asm.add(g_out, "HangerOutriggers")

    # ---------- 3. lateral cross braces between ribs at 5 stations (crown + pairs)
    for bx in (-13.5, -8.2, 0.0, 8.2, 13.5):
        zr = RIB(bx)
        # tangent & up normal so the brace sits square to the arch
        sl = hongqiao_rib_slope(bx, RL, ZS, ZRC)
        tx, tz = 1.0, sl
        ln = math.hypot(tx, tz); tx /= ln; tz /= ln
        M = basis((bx, 0, zr), (tx, 0, tz), (0, 1, 0), (-tz, 0, tx), scale=(1.0, 1.0, 1.0))
        asm.inst("HongqiaoCrossBrace", lambda: geo_cross_brace(6.0, 1.15), "CrossBrace_%+05.1f" % bx, M)

    # ---------- 4. deck segments (17 bays from x=-17..17 along camber) + edge beams + rail posts/bays
    DSEG = 17
    dxs = [-DL + 2 * DL * i / DSEG for i in range(DSEG + 1)]
    for i in range(DSEG):
        x0, x1 = dxs[i], dxs[i + 1]
        z0, z1 = PROF(x0), PROF(x1)
        xm = (x0 + x1) / 2
        dx, dz = x1 - x0, z1 - z0
        ln = math.hypot(dx, dz)
        c, s = dx / ln, dz / ln
        M = basis((xm, 0, (z0 + z1) / 2), (c, 0, s), (0, 1, 0), (-s, 0, c), scale=(ln / 2.0, 1.0, 1.0))
        asm.inst("HongqiaoDeckSeg", lambda: geo_deck_steel_seg(2.0, DECK_W), "DeckSegment_%02d" % (i + 1), M)
        # rail bay between posts at x0 and x1
        asm.inst("HongqiaoRailBay", lambda: geo_rail_bay(2.0, 1.12), "RailBay_%s_%02d" % ("F", i + 1) if False else "RailBay_%02d" % (i + 1),
                 basis((xm, -(DECK_HW + 0.07), (z0 + z1) / 2 + 0.02), (c, 0, s), (0, 1, 0), (-s, 0, c), scale=(ln / 2.0, 1.0, 1.0)))
        asm.inst("HongqiaoRailBay", lambda: geo_rail_bay(2.0, 1.12), "RailBayBack_%02d" % (i + 1),
                 basis((xm, (DECK_HW + 0.07), (z0 + z1) / 2 + 0.02), (c, 0, s), (0, 1, 0), (-s, 0, c), scale=(ln / 2.0, 1.0, 1.0)))
    # railing newels at all 18 deck stations on both sides (posts at ends & joints)
    for i, dx_ in enumerate(dxs):
        zd = PROF(dx_)
        for sy in (-1, 1):
            asm.inst("HongqiaoRailPost", geo_rail_post, "RailPost_%s_%02d" % ("F" if sy < 0 else "B", i + 1),
                     mat4((dx_, sy * (DECK_HW + 0.07), zd + 0.01)))
    # LED strip under the deck edge (architectural edge lighting) — kit LightTube scaled along camber
    for sy in (-1, 1):
        for i in range(DSEG):
            x0, x1 = dxs[i], dxs[i + 1]
            z0, z1 = PROF(x0) - 0.44, PROF(x1) - 0.44
            xm = (x0 + x1) / 2
            dx, dz = x1 - x0, z1 - z0
            ln = math.hypot(dx, dz)
            c, s = dx / ln, dz / ln
            asm.inst("HongqiaoLightTube", lambda: geo_light_tube(2.0), "DeckEdgeLED_%s_%02d" % ("F" if sy < 0 else "B", i + 1),
                     basis((xm, sy * (DECK_HW + 0.27), (z0 + z1) / 2), (c, 0, s), (0, 1, 0), (-s, 0, c), scale=(ln / 2.0, 1.0, 1.0)))

    # ---------- 5. LED tubes following both ribs' outer top edge
    for sy in (-1, 1):
        for i in range(NSEG):
            x0, x1 = seg_xs[i], seg_xs[i + 1]
            z0, z1 = RIB(x0) + RIB_D / 2 + 0.10, RIB(x1) + RIB_D / 2 + 0.10
            xm = (x0 + x1) / 2
            dx, dz = x1 - x0, z1 - z0
            ln = math.hypot(dx, dz)
            c, s = dx / ln, dz / ln
            asm.inst("HongqiaoLightTube", lambda: geo_light_tube(2.0), "RibLED_%s_%02d" % ("F" if sy < 0 else "B", i + 1),
                     basis((xm, sy * (RIB_Y + 0.02), (z0 + z1) / 2), (c, 0, s), (0, 1, 0), (-s, 0, c), scale=(ln / 2.0, 1.0, 1.0)))

    # ---------- 6. crown roundel 「虹桥」 hung centrally below the crown cross-brace
    asm.inst("BR_Plaque_Hongqiao", geo_roundel_plaque, "Roundel_Hongqiao", mat4((0, 0, RIB(0) - 1.62)))

    # ---------- 7. bridge-head abutments, landings & stone stairs down to bank z=1.0
    LZ = ZDE  # 2.50
    for sx in (-1, 1):
        g_a = Geo("HongqiaoAbutment")
        # abutment body at bank edge x 17.1..18.9, down to -1.2
        g_a.box((sx * 18.05, 0, 0.70), (2.0, 6.4, 3.8), "M_StoneAshlar")
        g_a.box((sx * 18.05, 0, 2.72), (2.2, 6.7, 0.24), "M_StoneTrim")
        g_a.box((sx * 18.05, 0, 0.42), (2.12, 6.52, 0.5), "M_StoneMossy")
        # landing slab
        g_a.box((sx * 17.9, 0, LZ - 0.20), (1.8, 6.6, 0.40), "M_Paving")
        g_a.box((sx * 17.9, 0, LZ - 0.46), (1.9, 6.72, 0.16), "M_StoneTrim")
        # approach steps: 7 steps from 2.50 down to 1.0 (rise 0.214), run 0.36, width 5.2
        n_ap = 7
        for k in range(n_ap - 1):
            zt = LZ - (LZ - 1.0) * (k + 1) / n_ap
            xc = sx * (18.8 + 0.36 * (k + 0.5))
            g_a.box((xc, 0, zt - 0.22), (0.37, 5.4, 0.44), "M_StoneBlock")
        for sy in (-1, 1):
            # low kerb walls flanking approach
            g_a.box((sx * 19.6, sy * 2.85, 1.15), (2.1, 0.30, 1.5), "M_StoneBlock")
            g_a.box((sx * 19.6, sy * 2.85, 1.94), (2.2, 0.38, 0.12), "M_StoneTrim")
        # red lantern posts on the four landing corners (on bank at z=1.0, just outside the landing)
        for sy in (-1, 1):
            asm.inst("HongqiaoLanternPost", geo_lantern_post, "LanternPost_%s%s" % ("E" if sx > 0 else "W", "N" if sy > 0 else "S"),
                     mat4((sx * 18.55, sy * 3.42, 1.0), (0, 0, 0), (0.95, 0.95, 0.95)))
        asm.add(g_a, "AbutmentStairs_%s" % ("E" if sx > 0 else "W"))

    # small safety railing on the landing outer edge (pairs of short posts + rails)
    for sx in (-1, 1):
        for sy in (-1, 1):
            asm.inst("HongqiaoRailPost", geo_rail_post, "LandingRailPost_%s%s" % ("E" if sx > 0 else "W", "N" if sy > 0 else "S"),
                     mat4((sx * 18.55, sy * 3.05, 1.0 + 0.0), (0, 0, 0), (1.0, 1.0, 1.0)))

    meta = {
        "root": "Hongqiao", "style": "red steel through-arch pedestrian bridge (riveted box ribs)",
        "axis": "spans X, ship travels Y (glTF +Z); water surface z=0",
        "arch_rib_half_span_m": RL, "arch_rib_span_m": 2 * RL,
        "rib_crown_centre_z_m": ZRC, "rib_crown_top_z_m": round(ZRC + RIB_D / 2 + 0.05, 2),
        "rib_width_y_m": RIB_W, "rib_depth_z_m": RIB_D, "rib_centres_y_m": [-RIB_Y, RIB_Y],
        "overall_width_m": round(2 * (RIB_Y + RIB_W / 2 + 0.12), 2),
        "deck_width_m": DECK_W, "deck_top_centre_m": ZDC, "deck_top_end_m": ZDE,
        "overall_length_incl_stairs_m": round(2 * (18.8 + 0.36 * 7), 2),
        "rib_segments_per_side": NSEG, "hanger_pairs": len(hanger_xs), "cross_braces": 5,
        "deck_segments": DSEG, "rail_bays_per_side": DSEG,
        "clearance": {
            "navigable_width_between_abutments_m": round(2 * 17.0, 2),
            "centre_x_m": 0.0,
            "deck_soffit_at_centre_z_m": round(ZDC - 0.44, 2),
            "deck_soffit_at_x3_5_m": round(PROF(3.5) - 0.44, 2),
            "minimum_clear_height_over_6_9m_ship_m": round(ZDC - 0.44 - 6.9, 2),
            "hopper_envelope_note": "through-arch: ribs rise from z=3.0 at x=+/-17 above the deck; nothing below deck in the 34 m clear span; ship passes under deck between x=-17..17",
            "required_ship_envelope_m": "5.5 wide x 6.9 high above waterline",
        },
    }
    return asm, meta


# ============================================================================ scene builders & helpers
def build_bridge(kind, mats, collection):
    if kind == "tongji":
        return build_tongji(mats, collection)
    if kind == "yanyu":
        return build_yanyu(mats, collection)
    if kind == "hongqiao":
        return build_hongqiao(mats, collection)
    raise ValueError(kind)
