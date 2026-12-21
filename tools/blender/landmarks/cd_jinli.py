# -*- coding: utf-8 -*-
"""cd_jinli.glb (round 2) — 锦里 / 武侯祠: big 「锦里」 paifang as the hero subject, behind it a narrow lantern-lit
old street (two rows of 2-storey shop-houses along Y) leading to the green-roofed Wuhou Shrine hall, red walls, pagoda,
big camphor canopies, hanging shop signs, red lanterns everywhere. No open plaza display, no neon.
Run: blender -b --factory-startup -P tools/blender/landmarks/cd_jinli.py
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cd_common import *

reset()
SLUG = 'cd_jinli'
FX_L, FX_R = -5.0, 4.9
RY0, RY1 = -19.0, 51.0
COL_L, COL_R = -3.2, 3.15

m_cobble = tex_mat('Mat_PaveCobble', 'cobblestone_floor_08', tint=(0.72, 0.70, 0.66), rough_scale=0.80)
m_slab = tex_mat('Mat_PaveSlab', 'stone_tiles_02', tint=(0.60, 0.59, 0.56), rough_scale=0.84)
m_redw = tex_mat('Mat_RedWall', 'red_plaster_weathered', tint=(2.0, 1.38, 1.18))
m_tile = tex_mat('Mat_GreyRoof', 'grey_roof_tiles', tint=(0.72, 0.73, 0.76))
m_roof2 = tex_mat('Mat_RoofTile14', 'roof_tiles_14', tint=(0.78, 0.76, 0.72))
m_darkwood = tex_mat('Mat_DarkWood', 'dark_wood', tint=(0.72, 0.60, 0.46))
m_stone = tex_mat('Mat_Stone', 'stone_tiles_02', tint=(0.58, 0.57, 0.53))
m_stone_d = simple_mat('Mat_StoneDark', (0.13, 0.13, 0.12), rough=0.86)
m_red = simple_mat('Mat_RedLacquer', (0.40, 0.055, 0.035), rough=0.55)
m_warm = glow_mat('Mat_WarmStrip', (1.0, 0.58, 0.26), 3.2)
m_eave = glow_mat('Mat_EaveWarm', (1.0, 0.56, 0.22), 2.1)
m_leaf = simple_mat('Mat_BambooLeaf', (0.075, 0.165, 0.040), rough=0.58)
m_ferns = simple_mat('Mat_FernLeaf', (0.065, 0.15, 0.042), rough=0.62)

# ---- ground -----------------------------------------------------------------------------------
plane('Ground_Outer', -27, 27, -50, 78, -0.02, m_slab, tile=4.0)
plane('Lane_Paving', -5.2, 5.2, -27, 64, 0.02, m_cobble, tile=1.7)
plane('Lane_CenterSlab', -1.3, 1.3, -24, 60, 0.035, m_slab, tile=1.5)
box('GateSteps', -7.2, 7.2, -24.2, -21.6, 0.0, 0.14, m_stone, tile=1.4)

# ---- assets -----------------------------------------------------------------------------------
S2 = A('S2_OldShopfront', decimate=0.05)
S1 = A('S1_OldPlasterHouse', decimate=0.05)
KYOTO = A('kyoto-machiya-townhouse'); JHOUSE = A('japanese-wooden-house'); COURT = A('chinese-courtyard-house')
REST = A('chinese-restaurant'); TEMPLE = A('chinese-buddhist-temple'); PAGODA = A('chinese-pagoda'); PAV = A('chinese-temple-pavilion')
PAIFANG = A('chinese-paifang-archway')
TEA_TABLE = A('chinese-tea-table'); STOOL = A('chinese-wooden-stool'); ARMCHAIR = A('chinese-wooden-armchair')
BENCH = A('wooden-park-bench'); STALL = A('wooden-market-stall'); CART = A('street-food-cart')
EVER = A('potted-chinese-evergreen'); LION = A('stone-lion-garden-statue'); STONEL = A('stone-pagoda-lantern')
CAMPHOR = A('camphor'); GINKGO = A('ginkgo'); WILLOW = A('willow'); BAMBOO = A('bamboo'); SHRUB = A('shrub'); ROCK = A('rock'); REEDS = A('reeds'); FLOWERS = A('flowers')
tint_asset(CAMPHOR, (0.72, 0.84, 0.64)); tint_asset(GINKGO, (0.92, 0.84, 0.64)); tint_asset(BAMBOO, (0.70, 0.84, 0.62)); tint_asset(WILLOW, (0.78, 0.90, 0.70))
tint_asset(SHRUB, (0.68, 0.82, 0.60)); tint_asset(REEDS, (0.62, 0.74, 0.48))
m_porcelain = simple_mat('Mat_Porcelain', (0.84, 0.84, 0.80), rough=0.18)
m_clay = simple_mat('Mat_ClayBrown', (0.18, 0.08, 0.045), rough=0.36)


def ssign(key, x, y, z, w, emission=2.3, rotz=0.0, name=None, depth=0.10):
    w2, h2 = sign_size(key, w)
    return sign_box(name or ('Sign_' + key), key, x, y, z, w2, h2, depth=depth, rotz=rotz, emission=emission)


def pside(asset, side, front_x, cy, z=0.04, target_h=None, target_w=None, sz_mul=1.0, rotz=None, name=None):
    s = (target_h / asset.h) if target_h is not None else (target_w / asset.w)
    rz = rotz if rotz is not None else (90 if side < 0 else -90)
    c = clone(asset, 0, 0, 0, rotz=rz, sx=s, sy=s, sz=s * sz_mul, name=name)
    mn, mx = objs_bbox([c])
    tx = (front_x - mx.x) if side < 0 else (front_x - mn.x)
    c.matrix_world = Matrix.Translation((tx, cy - (mn.y + mx.y) * 0.5, z - mn.z)) @ c.matrix_world
    return c, (mx.y - mn.y)


# ---- 锦里 paifang (hero) + flanking red walls + stone lions + lanterns ------------------------
c = clone(PAIFANG, 0, 0, 0, target_h=10.4, name='Paifang_Jinli')
mn, mx = objs_bbox([c])
c.matrix_world = Matrix.Translation((0.0 - (mn.x + mx.x) * 0.5, -22.4 - mn.y, 0.14 - mn.z)) @ c.matrix_world
ssign('jl_jinli', 0.0, -22.52, 8.62, 4.5, emission=3.0, name='Plaque_Jinli', depth=0.16)
ssign('jl_xishu', 0.0, -22.50, 6.15, 6.4, emission=2.4, name='Plaque_Xishu', depth=0.12)
# hanging lantern rows on the paifang beams
for i, lx in enumerate([-5.6, -4.0, -2.4, 2.4, 4.0, 5.6]):
    lantern(lx, -22.15, 5.35 + 0.30 * (abs(lx) > 3), r=0.34 if abs(lx) < 3.5 else 0.40, name='GateLantern_%d' % i)
lantern(-6.35, -22.0, 6.55, r=0.46, name='GateBigLantern_L')
lantern(6.35, -22.0, 6.55, r=0.46, name='GateBigLantern_R')
# flanking red walls with tile caps + carved plaques
for side in (-1, 1):
    x0, x1 = (side * 13.4, side * 6.9) if side < 0 else (side * 6.9, side * 13.4)
    box('GateWall_%d' % side, x0, x1, -22.5, -21.9, 0.0, 3.55, m_redw, tile=1.7)
    box('GateWallPlinth_%d' % side, x0 - 0.04, x1 + 0.04, -22.56, -21.84, 0.0, 0.42, m_stone, tile=1.1)
    box('GateWallCap_%d' % side, x0 - 0.25, x1 + 0.25, -22.85, -21.55, 3.55, 3.72, m_tile, tile=1.2)
    box('GateWallRidge_%d' % side, x0 - 0.28, x1 + 0.28, -22.3, -22.1, 3.72, 3.92, m_tile, tile=1.0)
    place_center(LION, side * 6.5, -24.9, z=0.14, target_h=2.15, rotz=0, name='GateLion_%d' % side)
    place_center(STONEL, side * 9.8, -24.2, z=0.12, target_h=2.5, name='GateStoneLamp_%d' % side)
    place_center(BAMBOO, side * 12.2, -25.5, z=0.0, target_h=7.5, rotz=30 * side, name='GateBamboo_%d' % side)
    leaf_spray('GateBambooLeaves_%d' % side, side * 12.2, -25.5, 2.4, 7.5, n=70, spread=2.2, size=0.95, seed=500 + side, leaf_mat=m_leaf)
ssign('jl_xishu', -10.0, -22.56, 2.25, 5.0, emission=1.8, name='WallPlaque_Xishu')
ssign('jl_sanguo', 10.0, -22.56, 2.25, 3.0, emission=1.8, name='WallPlaque_Sanguo')

# ---- street rows (two 2-storey rows facing the lane, eave galleries, hanging signs) ----------
ASSET = {'S2': S2, 'S1': S1, 'KYOTO': KYOTO, 'JHOUSE': JHOUSE, 'COURT': COURT}
ROW_L = [('S2', 7.1), ('S1', 7.0), ('KYOTO', 6.7), ('S2', 7.2), ('COURT', 8.8), ('S1', 7.0), ('JHOUSE', 6.9), ('S2', 7.1), ('S1', 7.0), ('S2', 7.2)]
ROW_R = [('S1', 7.0), ('S2', 7.1), ('JHOUSE', 6.9), ('S1', 7.0), ('STAGE', 6.6), ('S2', 7.1), ('KYOTO', 6.8), ('S1', 7.0), ('S2', 7.2), ('COURT', 8.6)]
SIGNS_L = ['jl_zhangfei', 'jl_bobo', 'jl_liangfen', 'jl_sandapao', 'jl_tangyou', 'jl_chaguan', 'jl_fushou', 'jl_zhangfei', 'jl_bobo', 'jl_tangyou']
SIGNS_R = ['jl_sandapao', 'jl_tangyou', 'jl_chaguan', 'jl_bobo', 'jl_xitai', 'jl_liangfen', 'jl_zhangfei', 'jl_fushou', 'jl_sandapao', 'jl_sandapao']
PLAQ_L = [None, 'jl_bobo', None, None, 'jl_tangyou', None, None, None, None, None]
PLAQ_R = [None, None, None, None, None, None, None, None, None, 'jl_jinli']


def eave_span(side, y0, y1):
    colx = COL_L if side < 0 else COL_R
    wallx = FX_L if side < 0 else FX_R
    outx = colx - side * 0.22
    vs = [(wallx, y0, 3.82), (outx, y0, 3.34), (outx, y1, 3.34), (wallx, y1, 3.82)]
    L = y1 - y0
    add_mesh('EaveRoof_%d_%d' % (side, int(y0)), vs, [(0, 1, 2, 3)], m_tile, uv=[(0, 0), (-1.8, 0), (-1.8, L / 1.2), (0, L / 1.2)])
    box('EaveFascia_%d_%d' % (side, int(y0)), min(outx, outx + side * 0.16), max(outx, outx + side * 0.16), y0, y1, 3.25, 3.44, m_darkwood, tile=1.2)
    box('EavePlate_%d_%d' % (side, int(y0)), min(wallx - side * 0.02, wallx - side * 0.14), max(wallx - side * 0.02, wallx - side * 0.14), y0, y1, 3.62, 3.86, m_darkwood, tile=1.2)
    yy = y0 + 0.7
    k = 0
    while yy < y1 - 0.3:
        box('Rafter_%d_%d_%d' % (side, int(y0), k), min(outx, wallx), max(outx, wallx), yy - 0.05, yy + 0.05, 3.36, 3.44, m_darkwood, tile=1.0)
        yy += 1.85; k += 1
    yy = y0 + 0.5
    k = 0
    while yy < y1 - 0.2:
        cylinder('EaveCol_%d_%d_%d' % (side, int(y0), k), colx, yy, 0.24, 3.36, 0.14, 0.125, m_red, seg=12, tile=0.8)
        cylinder('EaveColBase_%d_%d_%d' % (side, int(y0), k), colx, yy, 0.04, 0.26, 0.24, 0.20, m_stone, seg=12, tile=0.7)
        box('EaveBracket_%d_%d_%d' % (side, int(y0), k), colx - 0.46, colx + 0.46, yy - 0.07, yy + 0.07, 3.28, 3.40, m_darkwood, tile=0.9)
        yy += 4.6; k += 1


def build_row(side, spec, signs, plaques):
    cy = RY0
    spans = []
    for i, (kind, val) in enumerate(spec):
        if kind == 'STAGE':
            w = val
            stage_y = cy + w * 0.5
            box('OperaStage', 4.85, 12.6, stage_y - w * 0.5, stage_y + w * 0.5, 0.0, 0.62, m_stone, tile=1.4)
            box('OperaStageSkirt', 4.86, 5.02, stage_y - w * 0.5, stage_y + w * 0.5, 0.0, 0.66, m_redw, tile=1.2)
            c = clone(PAV, 0, 0, 0, rotz=-90, target_h=8.2, name='OperaPavilion')
            mn, mx = objs_bbox([c])
            c.matrix_world = Matrix.Translation((5.15 - mn.x, stage_y - (mn.y + mx.y) * 0.5, 0.62 - mn.z)) @ c.matrix_world
            ssign('jl_xitai', 5.06, stage_y, 4.85, 3.4, emission=2.8, rotz=-90, name='Plaque_Xitai')
            lantern(4.75, stage_y - 2.3, 3.55, r=0.32, name='StageLantern_L')
            lantern(4.75, stage_y + 2.3, 3.55, r=0.32, name='StageLantern_R')
            cy += w + 0.10
            continue
        a = ASSET[kind]
        kw = dict(target_w=val, sz_mul=1.95) if kind == 'COURT' else dict(target_h=val)
        c, width = pside(a, side, FX_L if side < 0 else FX_R, 0.0, name='Row%s_%s_%02d' % ('L' if side < 0 else 'R', kind, i), **kw)
        by = cy + width * 0.5
        c.matrix_world = Matrix.Translation((0, by, 0)) @ c.matrix_world
        spans.append((cy, cy + width))
        sk = signs[i % len(signs)]
        hx = side * 3.9
        ssign(sk, hx, by - 0.14, 3.04, 1.86, emission=2.5, name='HangSign_%s_%02d' % ('L' if side < 0 else 'R', i))
        box('HangRod_%s_%02d' % ('L' if side < 0 else 'R', i), min(side * 4.95, side * 2.86), max(side * 4.95, side * 2.86), by - 0.19, by - 0.11, 3.33, 3.39, m_darkwood, tile=0.7)
        if plaques[i]:
            ssign(plaques[i], side * 4.86, by, 5.25, 2.8, emission=2.3, rotz=(90 if side < 0 else -90), name='Plaque_%s_%02d' % ('L' if side < 0 else 'R', i))
        box('BaseWash_%s_%02d' % ('L' if side < 0 else 'R', i), side * 4.62, side * 4.70, by - width * 0.34, by + width * 0.34, 0.10, 0.17, m_warm)
        cy += width + 0.10
    # merge contiguous spans for eave construction
    merged = []
    for a0, a1 in spans:
        if merged and a0 - merged[-1][1] < 0.3:
            merged[-1] = (merged[-1][0], a1)
        else:
            merged.append((a0, a1))
    for (a0, a1) in merged:
        eave_span(side, a0 - 0.6, a1 + 0.6)
    return spans


build_row(-1, ROW_L, SIGNS_L, PLAQ_L)
build_row(1, ROW_R, SIGNS_R, PLAQ_R)
# eave-edge warm strips (subtle)
for side, xw in ((-1, -3.02), (1, 3.02)):
    box('EaveEdgeLED_%s' % ('L' if side < 0 else 'R'), xw - 0.03, xw + 0.03, RY0 - 0.8, RY1 + 0.8, 3.22, 3.275, m_eave)

# ---- far end: 武侯祠 green-roofed hall + red walls + pagoda + temple + trees -----------------
c = clone(REST, 0, 0, 0, target_h=14.2, name='Wuhou_ShrineHall')
mn, mx = objs_bbox([c])
c.matrix_world = Matrix.Translation((0.0 - (mn.x + mx.x) * 0.5, 55.0 - mn.y, 0.10 - mn.z)) @ c.matrix_world
ssign('jl_wuhou', 0.0, 54.92, 6.55, 5.4, emission=3.0, name='Plaque_Wuhou', depth=0.16)
ssign('jl_hanzhao', 0.0, 54.90, 4.35, 4.6, emission=2.5, name='Plaque_Hanzhao')
for dx in (-5.6, 5.6):
    lantern(dx, 54.7, 5.2, r=0.45, name='HallLantern_%d' % int(dx))
for side in (-1, 1):
    x0, x1 = side * 15.5, side * 8.2
    box('HallRedWall_%d' % side, min(x0, x1), max(x0, x1), 53.7, 54.3, 0.0, 3.9, m_redw, tile=1.7)
    box('HallRedWallCap_%d' % side, min(x0, x1) - 0.25, max(x0, x1) + 0.25, 53.4, 54.6, 3.9, 4.08, m_tile, tile=1.2)
    box('HallRedWallPlinth_%d' % side, min(x0, x1) - 0.04, max(x0, x1) + 0.04, 53.64, 54.36, 0.0, 0.42, m_stone, tile=1.1)
c = clone(TEMPLE, 0, 0, 0, target_w=11.5, name='Backdrop_Temple')
mn, mx = objs_bbox([c])
c.matrix_world = Matrix.Translation((-11.0 - (mn.x + mx.x) * 0.5, 69.0 - (mn.y + mx.y) * 0.5, 0.0 - mn.z)) @ c.matrix_world
c = clone(PAGODA, 0, 0, 0, target_h=23.5, name='Backdrop_Pagoda')
mn, mx = objs_bbox([c])
c.matrix_world = Matrix.Translation((7.5 - (mn.x + mx.x) * 0.5, 70.0 - (mn.y + mx.y) * 0.5, 0.0 - mn.z)) @ c.matrix_world

# ---- big canopies behind both rows + far-end trees -------------------------------------------
TREES = [('CAMPHOR', -9.8, -13.0, 14.2), ('CAMPHOR', 9.9, -9.0, 14.5), ('CAMPHOR', -9.9, 3.0, 14.8), ('GINKGO', 9.7, 8.0, 13.8),
         ('CAMPHOR', -9.8, 18.0, 14.4), ('CAMPHOR', 9.9, 24.0, 14.6), ('CAMPHOR', -9.8, 33.0, 14.4), ('GINKGO', 9.8, 39.0, 13.6),
         ('CAMPHOR', -9.9, 46.0, 14.8), ('CAMPHOR', 9.8, 50.0, 15.0), ('CAMPHOR', -8.6, 61.0, 15.0), ('CAMPHOR', 15.0, 62.0, 14.6)]
LEAF_G = [simple_mat('Mat_LeafDark', (0.032, 0.080, 0.022), rough=0.66), simple_mat('Mat_LeafMid', (0.062, 0.135, 0.032), rough=0.62), simple_mat('Mat_LeafLight', (0.110, 0.205, 0.052), rough=0.58)]
LEAF_GOLD = [simple_mat('Mat_LeafDark', (0.110, 0.105, 0.022), rough=0.66), simple_mat('Mat_LeafMid', (0.250, 0.200, 0.035), rough=0.62), simple_mat('Mat_LeafLight', (0.400, 0.310, 0.060), rough=0.58)]
for i, (kind, tx, ty, th) in enumerate(TREES):
    canopy_tree('CanopyTree_%02d' % i, tx, ty, h=th, spread=th * 0.44, seed=21 + i * 5, mats=(LEAF_G if kind == 'CAMPHOR' else LEAF_GOLD), n=270, leaf_size=0.74)
for i, (bx, by, bh) in enumerate([(-12.5, -16.5, 7.5), (12.6, -15.5, 7.8), (-12.0, 24.0, 8.2), (12.2, 46.0, 8.0), (-6.4, 59.5, 8.4), (6.4, 61.5, 8.6), (-14.0, 44.0, 8.6), (14.2, 33.0, 8.4)]):
    place_center(BAMBOO, bx, by, z=0.0, target_h=bh, rotz=33 * i, name='BambooClump_%02d' % i)
    leaf_spray('BambooLeaves_%02d' % i, bx, by, bh * 0.30, bh * 1.0, n=72, spread=2.0, size=0.9, seed=600 + i, leaf_mat=m_leaf)

# ---- lane life: snack stalls, tea tables, benches, planters, shrubs, ferns -------------------
def tea_set(tx, ty, i):
    place_center(TEA_TABLE, tx, ty, z=0.04, s=1.22, rotz=10 * i, name='TeaTable_%d' % i)
    for j, (dx, dy, rz) in enumerate([(-0.70, 0.0, 20), (0.70, 0.04, 200), (0.02, -0.66, 100)]):
        if j == 2 and i == 0:
            place_center(ARMCHAIR, tx + dx, ty + dy, z=0.04, s=0.56, rotz=rz, name='Chair_%d' % i)
        else:
            place_center(STOOL, tx + dx, ty + dy, z=0.04, s=0.70, rotz=rz, name='Stool_%d_%d' % (i, j))
    for k, (dx, dy) in enumerate([(-0.14, 0.10), (0.20, -0.12)]):
        cylinder('GaiwanSaucer_%d_%d' % (i, k), tx + dx, ty + dy, 0.655, 0.667, 0.075, 0.062, m_porcelain, seg=12, tile=0.2)
        cylinder('GaiwanBowl_%d_%d' % (i, k), tx + dx, ty + dy, 0.667, 0.72, 0.038, 0.06, m_porcelain, seg=12, tile=0.2)


tea_set(-2.65, -10.5, 0)
tea_set(-2.55, -5.0, 1)
tea_set(2.45, 21.0, 2)
place_center(STALL, 2.85, -15.5, z=0.04, target_h=2.6, rotz=6, name='Stall_A')
ssign('jl_sandapao', 2.85, -16.6, 3.15, 2.5, emission=2.4, name='StallSign_Sandapao')
place_center(STALL, -2.9, 9.5, z=0.04, target_h=2.6, rotz=-8, name='Stall_B')
ssign('jl_tangyou', -2.9, 10.6, 3.15, 2.5, emission=2.4, name='StallSign_Tangyou')
place_center(CART, 2.7, 3.0, z=0.04, target_h=2.15, rotz=12, name='Cart_A')
ssign('jl_bobo', 2.7, 2.05, 2.72, 2.0, emission=2.3, name='CartSign_Bobo')
place_center(CART, -2.85, 28.0, z=0.04, target_h=2.15, rotz=-10, name='Cart_B')
ssign('jl_liangfen', -2.85, 29.05, 2.72, 2.0, emission=2.3, name='CartSign_Liangfen')
for i, (bx, by, rz) in enumerate([(4.1, -7.5, 90), (4.1, 27.0, 90), (4.1, 42.0, 90)]):
    place_center(BENCH, bx, by, z=0.04, target_w=1.75, rotz=rz, name='LaneBench_%d' % i)
for i, (px, py) in enumerate([(-4.25, -17.0), (-4.25, -2.0), (-4.25, 14.0), (-4.25, 36.0), (4.2, 11.5), (4.2, 46.0), (2.6, -20.5), (-4.2, 0.0)]):
    place_center(EVER, px, py, z=0.04, target_h=1.35 + 0.1 * (i % 2), rotz=i * 20, name='Evergreen_%d' % i)
for i, (fx, fy) in enumerate([(-4.35, -13.0), (-4.35, 6.0), (4.35, -3.0), (4.35, 17.0), (-4.35, 24.0), (4.35, 34.0)]):
    cylinder('FlowerPot_%d' % i, fx, fy, 0.04, 0.36, 0.16, 0.20, m_clay, seg=10, tile=0.5)
    place_center(FLOWERS, fx, fy, z=0.34, target_h=0.40, rotz=i * 40, name='PotFlowers_%d' % i)
# ferns & shrubs & rocks along the walls and at the gate base
for i, (fx, fy) in enumerate([(-4.5, -22.8), (4.6, -23.2), (-4.45, -18.6), (4.45, -19.2), (-4.5, 30.5), (4.5, 39.5), (-4.45, 47.5), (4.45, 49.0), (-11.8, -23.6), (11.8, -23.8)]):
    leaf_spray('Fern_%02d' % i, fx, fy, 0.05, 0.52, n=28, spread=0.72, size=0.78, seed=700 + i, leaf_mat=m_ferns)
for i, (sx_, sy_, sh) in enumerate([(-11.5, -24.8, 1.2), (11.6, -25.2, 1.25), (-13.2, -20.0, 1.3), (13.4, -19.5, 1.25), (-6.2, -24.5, 0.9), (6.2, -24.6, 0.9)]):
    place_center(SHRUB, sx_, sy_, z=0.02, target_h=sh, rotz=30 * i, name='Shrub_%d' % i)
for i, (rx, ry, rh) in enumerate([(-11.8, -22.2, 0.7), (11.9, -22.4, 0.72), (-6.6, -24.9, 0.42), (6.7, -24.8, 0.45)]):
    place_center(ROCK, rx, ry, z=0.02, target_h=rh, rotz=40 * i, name='Rock_%d' % i)
for i, (px, py) in enumerate([(-10.4, -26.6), (-14.0, -25.8), (10.6, -27.0), (14.2, -25.4)]):
    place_center(REEDS, px, py, z=0.0, target_h=0.8 + 0.15 * (i % 2), rotz=25 * i, name='Reed_%d' % i)

# ---- lanterns & light strings (warm red) -----------------------------------------------------
for side, colx in ((-1, -3.5), (1, 3.5)):
    yy = RY0 + 1.6
    k = 0
    while yy < RY1 - 0.5:
        if not (8.2 < yy < 15.4 and side > 0):
            lantern(colx, yy, 2.95 + 0.06 * math.sin(k * 1.7), r=0.23, name='EaveLantern_%s_%02d' % ('L' if side < 0 else 'R', k))
        yy += 4.5; k += 1
for i, sy_ in enumerate([-17.0, -11.0, -5.0, 1.0, 7.0, 13.0, 19.0, 25.0, 31.0, 37.0, 43.0, 49.0]):
    string_lights('LaneString_%02d' % i, (-3.15, sy_, 5.86), (3.15, sy_ + 0.9, 5.86), n=11, sag=0.74, color=(1.0, 0.66, 0.32), strength=8.5, r=0.055, wire=True)
    t = 0.31 if i % 2 == 0 else 0.69
    px = -3.15 + 6.3 * t
    lantern(px, sy_ + 0.9 * t, 5.86 - 0.74 * 4 * t * (1 - t) - 0.44, r=0.28, name='StringLantern_%02d' % i)

# forecourt life: visitors + potted evergreens / planters between camera and the gate
MAN1 = A('chinese-man-in-casual-clothes'); WOMAN1 = A('chinese-woman-in-casual-clothes'); COUPLE = A('couple-holding-hands')
for i, (px, py, th, rz, a) in enumerate([(-2.6, -26.4, 1.74, 160, MAN1), (2.9, -26.0, 1.66, 200, WOMAN1), (1.0, -27.6, 1.74, 175, COUPLE), (-0.6, -24.9, 1.70, 20, MAN1),
                                          (3.8, -24.2, 1.64, 190, WOMAN1), (-4.0, -25.4, 1.72, 30, WOMAN1), (-5.4, -23.4, 1.70, 90, MAN1), (5.2, -26.8, 1.63, 250, WOMAN1)]):
    place_center(a, px, py, z=0.04, target_h=th, rotz=rz, name='Pedestrian_%d' % i)
for i, (px, py) in enumerate([(-5.8, -28.4), (-7.2, -30.8), (6.0, -28.0), (7.3, -30.6), (-6.4, -25.2), (6.6, -25.0)]):
    place_center(EVER, px, py, z=0.04, target_h=1.45 + 0.1 * (i % 2), rotz=10 * i, name='ForecourtEver_%d' % i)

finish(SLUG)
