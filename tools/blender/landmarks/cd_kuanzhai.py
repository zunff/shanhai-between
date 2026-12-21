# -*- coding: utf-8 -*-
"""cd_kuanzhai.glb (round 2) — 宽窄巷子 narrow-lane reconstruction.
A 9.8 m wide, ~110 m long Qing-era lane (along Y) with two continuous rows of 2-storey plaster/timber shop-houses
(Megascans S1/S2 + mint kyoto-machiya / wooden house / courtyard / restaurant), timber eave galleries with columns,
hanging shop signs & facade plaques, strings of red lanterns across the lane, a side water rill with stone bridge,
and large camphor/ginkgo/bamboo canopies overhanging the roofs; paifang gate at the lane mouth.
Run: blender -b --factory-startup -P tools/blender/landmarks/cd_kuanzhai.py
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cd_common import *

reset()
SLUG = 'cd_kuanzhai'
FX_L, FX_R = -5.0, 4.9       # front wall planes of the two rows
RY0, RY1 = -50.0, 54.0       # row extent along the lane
COL_L, COL_R = -3.15, 3.15   # eave gallery column lines
RILL_X0, RILL_X1 = -4.8, -3.6

# ---- materials (aged, darker) -----------------------------------------------------------------
m_cobble = tex_mat('Mat_PaveCobble', 'cobblestone_floor_08', tint=(0.74, 0.72, 0.68), rough_scale=0.78)
m_slab = tex_mat('Mat_PaveSlab', 'stone_tiles_02', tint=(0.62, 0.61, 0.58), rough_scale=0.82)
m_brick = tex_mat('Mat_GreyBrick', 'brick_wall_13', tint=(0.78, 0.80, 0.84))
m_plaster = tex_mat('Mat_OldPlaster', 'clay_plaster', tint=(0.86, 0.82, 0.74))
m_darkwood = tex_mat('Mat_DarkWood', 'dark_wood', tint=(0.78, 0.66, 0.52))
m_roof = tex_mat('Mat_GreyRoof', 'grey_roof_tiles', tint=(0.72, 0.73, 0.76))
m_roof2 = tex_mat('Mat_RoofTile14', 'roof_tiles_14', tint=(0.80, 0.78, 0.74))
m_stone = tex_mat('Mat_Stone', 'stone_tiles_02', tint=(0.60, 0.59, 0.55))
m_rock = tex_mat('Mat_RockMoss', 'stone_tiles_02', tint=(0.52, 0.55, 0.46))
m_warm = glow_mat('Mat_WarmStrip', (1.0, 0.60, 0.28), 3.2)
m_eave = glow_mat('Mat_EaveWarm', (1.0, 0.58, 0.24), 2.0)
m_red = simple_mat('Mat_RedLacquer', (0.36, 0.055, 0.035), rough=0.56)
m_porcelain = simple_mat('Mat_Porcelain', (0.84, 0.84, 0.80), rough=0.18)
m_clay = simple_mat('Mat_ClayBrown', (0.18, 0.08, 0.045), rough=0.36)
m_leaf = simple_mat('Mat_BambooLeaf', (0.07, 0.17, 0.045), rough=0.6)

# ---- ground: lane paving + rill + outer ground ------------------------------------------------
plane('Ground_Outer', -28, 28, -72, 80, -0.02, m_slab, tile=4.0)
plane('Lane_Paving', -5.2, 5.2, -68, 66, 0.02, m_cobble, tile=1.7)
plane('Lane_CenterSlab', -1.35, 1.35, -58, 62, 0.035, m_slab, tile=1.5)
# rill (side stream) on the left under the eave
box('Rill_Bed', RILL_X0, RILL_X1, -38, 42, -0.22, -0.14, simple_mat('Mat_RillBed', (0.03, 0.045, 0.035), rough=0.8), tile=1.0)
water_plane('Rill_Water', RILL_X0 + 0.05, RILL_X1 - 0.05, -38, 42, -0.075, color=(0.010, 0.038, 0.032), rough=0.045)
box('Rill_KerbOuter', RILL_X0 - 0.22, RILL_X0, -38.3, 42.3, 0.0, 0.17, m_stone, tile=1.0)
box('Rill_KerbInner', RILL_X1, RILL_X1 + 0.24, -38.3, 42.3, 0.0, 0.17, m_stone, tile=1.0)
# arched stone slab bridge over the rill at y=-22
for nm, x0, x1, zt in [('BrStepA', -5.05, -4.62, 0.16), ('BrStepB', -4.62, -4.12, 0.26), ('BrTop', -4.12, -3.62, 0.34), ('BrStepC', -3.62, -3.18, 0.26), ('BrStepD', -3.18, -2.75, 0.16)]:
    box('StoneBridge_' + nm, x0, x1, -23.8, -20.2, 0.0, zt, m_stone, tile=1.0)
for yy in (-23.8, -20.45):
    box('StoneBridge_Rail_%d' % int(yy * 10), -4.55, -3.2, yy, yy + 0.16, 0.34, 0.80, m_rock, tile=0.8)
    box('StoneBridge_RailCap_%d' % int(yy * 10), -4.62, -3.13, yy - 0.05, yy + 0.21, 0.80, 0.90, m_stone, tile=0.8)

# ---- assets -----------------------------------------------------------------------------------
S2 = A('S2_OldShopfront', decimate=0.05)
S1 = A('S1_OldPlasterHouse', decimate=0.05)
KYOTO = A('kyoto-machiya-townhouse')
JHOUSE = A('japanese-wooden-house')
COURT = A('chinese-courtyard-house')
REST = A('chinese-restaurant')
ANCH = A('ancient-chinese-house')
PAIFANG = A('chinese-paifang-archway')
PAGODA = A('chinese-pagoda')
TEA_TABLE = A('chinese-tea-table')
STOOL = A('chinese-wooden-stool')
ARMCHAIR = A('chinese-wooden-armchair')
BENCH = A('wooden-park-bench')
EVER = A('potted-chinese-evergreen')
STONEL = A('stone-pagoda-lantern')
CART = A('street-food-cart')
WGB = A('wooden-garden-bridge')
# vegetation kit (public/models/vegetation, old CC0/self-built kit with leaf-card textures; cheap & dense)
CAMPHOR = A('camphor'); GINKGO = A('ginkgo'); MAPLE = A('maple'); WILLOW = A('willow'); BAMBOO = A('bamboo')
SHRUB = A('shrub'); ROCK = A('rock'); REEDS = A('reeds'); FLOWERS = A('flowers')
tint_asset(CAMPHOR, (0.78, 0.88, 0.72)); tint_asset(GINKGO, (0.95, 0.86, 0.66)); tint_asset(BAMBOO, (0.72, 0.86, 0.66))
tint_asset(WILLOW, (0.82, 0.92, 0.74)); tint_asset(SHRUB, (0.74, 0.86, 0.66))

SIGN_GROUP = {'kz_kailu': 2, 'kz_shaocheng': 2, 'kz_huoguo': 4, 'kz_kuanzhai': 3}


def ssign(key, x, y, z, w, emission=2.3, rotz=0.0, name=None):
    w2, h2 = sign_size(key, w)
    return sign_box(name or ('Sign_' + key), key, x, y, z, w2, h2, depth=0.10, rotz=rotz, emission=emission)


# ---- row houses (two continuous rows facing the lane) -----------------------------------------
def pside(asset, side, front_x, cy, z=0.04, target_h=None, target_w=None, sz_mul=1.0, name=None):
    if target_h is not None:
        s = target_h / asset.h
    else:
        s = target_w / asset.w
    c = clone(asset, 0, 0, 0, rotz=(90 if side < 0 else -90), sx=s, sy=s, sz=s * sz_mul, name=name)
    mn, mx = objs_bbox([c])
    tx = (front_x - mx.x) if side < 0 else (front_x - mn.x)
    c.matrix_world = Matrix.Translation((tx, cy - (mn.y + mx.y) * 0.5, z - mn.z)) @ c.matrix_world
    return c, (mx.y - mn.y)


ROW_L = [('S2', 7.1), ('S1', 7.0), ('KYOTO', 6.7), ('S2', 7.2), ('JHOUSE', 7.0), ('S1', 7.0), ('COURT', 9.2), ('S2', 7.1), ('KYOTO', 6.8),
         ('S1', 7.0), ('JHOUSE', 6.9), ('S2', 7.2), ('COURT', 8.8), ('S1', 7.0), ('S2', 7.0)]
ROW_R = [('S1', 7.0), ('S2', 7.1), ('JHOUSE', 7.0), ('S1', 7.0), ('KYOTO', 6.8), ('S2', 7.2), ('COURT', 9.0), ('S1', 7.0), ('S2', 7.1),
         ('JHOUSE', 6.9), ('S1', 7.0), ('KYOTO', 6.8), ('S2', 7.2), ('S1', 7.0), ('S2', 7.0)]
ASSET = {'S2': S2, 'S1': S1, 'KYOTO': KYOTO, 'JHOUSE': JHOUSE, 'COURT': COURT}
SIGNS_L = ['kz_kuan', 'kz_tangyuan', 'kz_chaguan', 'kz_huoguo', 'kz_ear', 'kz_dandan', 'kz_shaocheng', 'kz_longchaoshou', 'kz_chuanchuan',
           'kz_jiaozi', 'kz_kuanzhai', 'kz_tea', 'kz_xiaochi', 'kz_sandapao', 'kz_kuan']
SIGNS_R = ['kz_zhai', 'kz_sandapao', 'kz_longchaoshou', 'kz_tea', 'kz_kailu', 'kz_tangyuan', 'kz_dandan', 'kz_huoguo', 'kz_xiaochi',
           'kz_ear', 'kz_chuanchuan', 'kz_jiaozi', 'kz_chaguan', 'kz_shaocheng', 'kz_jing']
PLAQUES_L = [None, 'kz_kuan', None, None, None, None, 'kz_kuanzhai', None, None, None, None, None, 'kz_shaocheng', None, None]
PLAQUES_R = [None, None, None, None, None, 'kz_kuan', None, None, None, None, 'kz_kuan', None, None, None, 'kz_jing']


def build_row(side, spec, signs, plaques):
    cy = RY0
    n = 0
    for i, (kind, val) in enumerate(spec):
        a = ASSET[kind]
        kw = dict(target_w=val, sz_mul=1.95) if kind == 'COURT' else dict(target_h=val)
        c, width = pside(a, side, FX_L if side < 0 else FX_R, 0.0, name='Row%s_%s_%02d' % ('L' if side < 0 else 'R', kind, i), **kw)
        c.matrix_world = Matrix.Translation((0, cy + width * 0.5 - (objs_bbox([c])[0].y + objs_bbox([c])[1].y) * 0.5, 0)) @ c.matrix_world
        by = cy + width * 0.5
        n += 1
        # hanging shop sign projecting over the lane (faces down-lane toward the entrance camera)
        sk = signs[i % len(signs)]
        hx = side * 3.85
        ssign(sk, hx, by - 0.15 + (0.12 if side > 0 else 0.0), 3.02, 1.82, emission=2.4, name='HangSign_%s_%02d' % ('L' if side < 0 else 'R', i))
        box('HangRod_%s_%02d' % ('L' if side < 0 else 'R', i), min(side * 4.95, side * 2.86), max(side * 4.95, side * 2.86), by - 0.19, by - 0.11, 3.31, 3.37, m_darkwood, tile=0.7)
        for dxr in (-0.62, 0.62):
            box('HangWire_%s_%02d_%d' % ('L' if side < 0 else 'R', i, int(dxr * 10)), hx + dxr - 0.015, hx + dxr + 0.015, by - 0.17, by - 0.14, 3.37, 3.52, m_darkwood, tile=0.5)
        # facade plaque above the eave on selected bays, facing into the lane
        pkey = plaques[i]
        if pkey:
            ssign(pkey, side * 4.86, by, 5.05, 2.7, emission=2.2, rotz=(90 if side < 0 else -90), name='FacadePlaque_%s_%02d' % ('L' if side < 0 else 'R', i))
        # eave up-light strip at the base of the facade
        box('BaseWash_%s_%02d' % ('L' if side < 0 else 'R', i), side * 4.62, side * 4.7, by - width * 0.34, by + width * 0.34, 0.10, 0.17, m_warm)
        cy += width + 0.10


build_row(-1, ROW_L, SIGNS_L, PLAQUES_L)
build_row(1, ROW_R, SIGNS_R, PLAQUES_R)

# ---- timber eave galleries (continuous lean-to roofs + rafters + fascia + round columns) -------
def eave_gallery(side):
    colx = COL_L if side < 0 else COL_R
    wallx = FX_L if side < 0 else FX_R
    outx = colx - side * 0.22          # outer eave edge
    # sloped tile roof quad (double-sided material), wall side high 3.74 -> eave low 3.30
    vs = [(wallx, RY0 - 1.5, 3.80), (outx, RY0 - 1.5, 3.30), (outx, RY1 + 1.5, 3.30), (wallx, RY1 + 1.5, 3.80)]
    uv = [(0, 0), (-1.9, 0), (-1.9, 76), (0, 76)]
    add_mesh('EaveRoof_%s' % ('L' if side < 0 else 'R'), vs, [(0, 1, 2, 3)], m_roof, uv=uv)
    vs2 = [(wallx, RY0 - 1.5, 3.84), (outx, RY0 - 1.5, 3.34), (outx, RY1 + 1.5, 3.34), (wallx, RY1 + 1.5, 3.84)]
    add_mesh('EaveRoofTop_%s' % ('L' if side < 0 else 'R'), vs2, [(3, 2, 1, 0)], m_roof2, uv=[(0, 76), (-1.9, 76), (-1.9, 0), (0, 0)])
    # fascia beam + wall plate
    box('EaveFascia_%s' % ('L' if side < 0 else 'R'), min(outx, outx + side * 0.16), max(outx, outx + side * 0.16), RY0 - 1.5, RY1 + 1.5, 3.22, 3.42, m_darkwood, tile=1.2)
    box('EaveWallPlate_%s' % ('L' if side < 0 else 'R'), min(wallx - side * 0.02, wallx - side * 0.14), max(wallx - side * 0.02, wallx - side * 0.14), RY0 - 1.5, RY1 + 1.5, 3.60, 3.84, m_darkwood, tile=1.2)
    # rafters under the roof every 1.9 m
    yy = RY0 - 1.2
    k = 0
    while yy < RY1 + 1.2:
        box('Rafter_%s_%02d' % ('L' if side < 0 else 'R', k), min(outx, wallx), max(outx, wallx), yy - 0.055, yy + 0.055, 3.34, 3.42, m_darkwood, tile=1.0)
        yy += 1.9; k += 1
    # round columns on stone bases
    yy = RY0 - 0.4
    k = 0
    while yy < RY1 + 0.6:
        cylinder('EaveCol_%s_%02d' % ('L' if side < 0 else 'R', k), colx, yy, 0.24, 3.34, 0.145, 0.13, m_red, seg=12, tile=0.8)
        cylinder('EaveColBase_%s_%02d' % ('L' if side < 0 else 'R', k), colx, yy, 0.04, 0.26, 0.24, 0.20, m_stone, seg=12, tile=0.7)
        box('EaveBracket_%s_%02d' % ('L' if side < 0 else 'R', k), colx - 0.48, colx + 0.48, yy - 0.07, yy + 0.07, 3.26, 3.38, m_darkwood, tile=0.9)
        yy += 4.85; k += 1


eave_gallery(-1)
eave_gallery(1)

# ---- lane-mouth paifang + far-end landmark house + pagoda + backdrop roofs --------------------
c = clone(PAIFANG, 0, 0, 0, target_h=7.1, name='Paifang_Kuanzhai')
mn, mx = objs_bbox([c])
c.matrix_world = Matrix.Translation((0.0 - (mn.x + mx.x) * 0.5, -53.2 - mn.y, 0.06 - mn.z)) @ c.matrix_world
ssign('kz_kuanzhai', 0.0, -53.26, 6.28, 3.6, emission=3.0, name='Paifang_Plaque')
lantern(-3.35, -53.0, 4.2, r=0.42, name='PaifangLantern_L')
lantern(3.35, -53.0, 4.2, r=0.42, name='PaifangLantern_R')
# far end of the lane: 2-storey green-roof tea/restaurant house + pagoda + trees to close the vista
c = clone(REST, 0, 0, 0, target_h=10.6, name='LaneEnd_TeaHouse')
mn, mx = objs_bbox([c])
c.matrix_world = Matrix.Translation((0.4 - (mn.x + mx.x) * 0.5, 57.5 - mn.y, 0.05 - mn.z)) @ c.matrix_world
ssign('kz_chaguan', 0.4, 57.43, 5.3, 4.6, emission=2.8, name='LaneEnd_Plaque')
for dx in (-4.6, 4.6):
    lantern(0.4 + dx, 57.0, 4.6, r=0.38, name='LaneEndLantern_%d' % int(dx))
c = clone(PAGODA, 0, 0, 0, target_h=23.0, name='Backdrop_Pagoda')
mn, mx = objs_bbox([c])
c.matrix_world = Matrix.Translation((8.0 - (mn.x + mx.x) * 0.5, 70.0 - (mn.y + mx.y) * 0.5, 0.0 - mn.z)) @ c.matrix_world
# back-row roofs behind both rows (layered roofscape above the street wall)
for i, (bx, by) in enumerate([(-14.5, -34.0), (14.8, -28.0), (-14.8, -8.0), (14.5, 0.0), (-14.5, 18.0), (14.8, 26.0), (-14.8, 42.0), (14.5, 46.0)]):
    c = clone(COURT, 0, 0, 0, sx=6.4, sy=6.4, sz=10.6, rotz=(12 if i % 2 else -10), name='BackRoof_%d' % i)
    mn, mx = objs_bbox([c])
    c.matrix_world = Matrix.Translation((bx - (mn.x + mx.x) * 0.5, by - (mn.y + mx.y) * 0.5, 0.02 - mn.z)) @ c.matrix_world

# ---- vegetation: big camphor canopies over the lane, ginkgo/maple colour, bamboo, shrubs ---------
TREES = [('CAMPHOR', -9.8, -33.0, 14.6), ('CAMPHOR', 9.9, -29.0, 14.9), ('CAMPHOR', -9.9, -16.0, 14.2), ('CAMPHOR', 9.9, -10.0, 14.6),
         ('CAMPHOR', -9.7, 1.0, 14.8), ('CAMPHOR', 9.8, 5.0, 14.4), ('GINKGO', -9.5, 17.0, 13.8), ('MAPLE', 9.9, 20.0, 13.6),
         ('CAMPHOR', -9.8, 32.0, 14.6), ('CAMPHOR', 9.9, 36.0, 14.5), ('GINKGO', -9.5, 46.0, 13.8), ('CAMPHOR', 9.6, 54.0, 14.8),
         ('CAMPHOR', -8.6, 60.0, 15.0), ('CAMPHOR', 0.0, 69.0, 15.2), ('CAMPHOR', -8.8, -60.0, 12.0), ('CAMPHOR', 9.2, -61.0, 12.4)]
LEAF_G = [simple_mat('Mat_LeafDark', (0.032, 0.080, 0.022), rough=0.66), simple_mat('Mat_LeafMid', (0.062, 0.135, 0.032), rough=0.62), simple_mat('Mat_LeafLight', (0.110, 0.205, 0.052), rough=0.58)]
LEAF_GOLD = [simple_mat('Mat_LeafDark', (0.110, 0.105, 0.022), rough=0.66), simple_mat('Mat_LeafMid', (0.250, 0.200, 0.035), rough=0.62), simple_mat('Mat_LeafLight', (0.400, 0.310, 0.060), rough=0.58)]
for i, (kind, tx, ty, th) in enumerate(TREES):
    canopy_tree('CanopyTree_%02d' % i, tx, ty, h=th, spread=th * 0.44, seed=11 + i * 5, mats=(LEAF_G if kind == 'CAMPHOR' else LEAF_GOLD), n=270, leaf_size=0.74)
# bamboo clumps at the rill & lane ends, behind rows
for i, (bx, by, bh) in enumerate([(-5.6, -39.5, 7.2), (-5.4, 43.5, 7.8), (5.9, 56.5, 8.2), (-6.0, 56.0, 8.4), (-12.0, -52.0, 8.8), (12.2, 12.0, 8.2), (-12.6, 10.0, 8.4),
                                  (-15.0, -18.0, 9.0), (15.2, -10.0, 9.0), (-15.2, 30.0, 9.2), (15.0, 36.0, 9.0)]):
    place_center(BAMBOO, bx, by, z=0.0, target_h=bh, rotz=30 * i, name='BambooClump_%02d' % i)
    leaf_spray('BambooLeaves_%02d' % i, bx, by, bh * 0.30, bh * 1.0, n=64, spread=1.9, size=0.85, seed=300 + i, leaf_mat=m_leaf)

# rill-side detail: rocks, reeds, shrubs, flowers, small bamboo
for i, yy in enumerate([-36, -31, -26, -18, -11, -5, 1, 8, 17, 24, 30, 35, 40]):
    place_center(ROCK, RILL_X0 - 0.25 + 0.3 * math.sin(i * 2.1), yy, z=0.14, target_h=0.36 + 0.12 * (i % 3), rotz=i * 37, name='RillRock_%02d' % i)
for i, yy in enumerate([-34.5, -28, -16, -3, 11, 21, 33]):
    place_center(REEDS, RILL_X1 + 0.1, yy, z=0.12, target_h=0.9 + 0.2 * (i % 2), rotz=i * 53, name='Reeds_%02d' % i)
for i, (sx_, sy_, sh) in enumerate([(-5.6, -44.0, 0.95), (-5.5, 46.0, 1.0), (5.6, -48.0, 0.9), (-12.0, -24.0, 1.2), (12.2, 2.0, 1.15), (-12.2, 20.0, 1.2), (12.4, 30.0, 1.15), (-12.0, 44.0, 1.2), (12.2, 50.0, 1.1)]):
    place_center(SHRUB, sx_, sy_, z=0.02, target_h=sh, rotz=25 * i, name='Shrub_%02d' % i)
for i, (fx, fy) in enumerate([(-4.55, -48.0), (-4.55, -40.0), (-4.55, -14.0), (-4.55, -6.0), (-4.55, 20.0), (-4.55, 32.0)]):
    # flowers in stone pots on the inner kerb of the rill
    cylinder('FlowerPot_%d' % i, fx, fy, 0.2, 0.48, 0.18, 0.22, m_clay, seg=10, tile=0.5)
    place_center(FLOWERS, fx, fy, z=0.46, target_h=0.42, rotz=i * 40, name='RillFlowers_%d' % i)

# ---- lane furniture: tea sets, snack cart, benches, stone lantern, potted evergreens -------------
for i, (tx, ty) in enumerate([(2.35, -19.0), (2.3, -14.2)]):
    place_center(TEA_TABLE, tx, ty, z=0.04, s=1.22, rotz=10 * i, name='TeaTable_%d' % i)
    for j, (dx, dy, rz) in enumerate([(-0.70, 0.0, 20), (0.70, 0.04, 200), (0.02, -0.66, 100)]):
        if j == 2 and i == 0:
            place_center(ARMCHAIR, tx + dx, ty + dy, z=0.04, s=0.56, rotz=rz, name='Chair_%d' % i)
        else:
            place_center(STOOL, tx + dx, ty + dy, z=0.04, s=0.70, rotz=rz, name='Stool_%d_%d' % (i, j))
    for k, (dx, dy) in enumerate([(-0.14, 0.10), (0.20, -0.12)]):
        cylinder('GaiwanSaucer_%d_%d' % (i, k), tx + dx, ty + dy, 0.655, 0.667, 0.075, 0.062, m_porcelain, seg=12, tile=0.2)
        cylinder('GaiwanBowl_%d_%d' % (i, k), tx + dx, ty + dy, 0.667, 0.72, 0.038, 0.06, m_porcelain, seg=12, tile=0.2)
    sphere('ClayPot_%d' % i, tx + 0.02, ty - 0.04, 0.76, 0.095, m_clay, seg=12, rings=8, sz=0.82)
place_center(CART, 2.25, -32.5, z=0.04, target_h=2.15, rotz=8, name='SnackCart')
ssign('kz_sandapao', 2.25, -33.45, 2.72, 2.0, emission=2.3, name='CartSign_Sandapao')
place_center(WGB, -4.25, 14.0, z=0.0, sx=1.18, sy=1.9, sz=0.78, name='WoodBridge_Rill')
for i, (bx, by, rz) in enumerate([(3.95, 4.0, 90), (3.95, 32.0, 90)]):
    place_center(BENCH, bx, by, z=0.04, target_w=1.75, rotz=rz, name='LaneBench_%d' % i)
for i, (px, py) in enumerate([(4.25, -44.0), (4.2, -26.0), (4.25, -6.0), (4.2, 12.0), (4.25, 24.0), (4.2, 40.0), (4.25, 50.0), (-2.55, -44.5), (-2.55, 8.0)]):
    place_center(EVER, px, py, z=0.04, target_h=1.35 + 0.1 * (i % 2), rotz=i * 20, name='Evergreen_%d' % i)
for i, (sx_, sy_, th) in enumerate([(-2.72, -36.0, 2.2), (2.8, -33.2, 2.3), (-2.72, 44.5, 2.3)]):
    place_center(STONEL, sx_, sy_, z=0.04, target_h=th, name='StoneLantern_%d' % i)

# ---- lanterns, strings, lights -----------------------------------------------------------------
# red lanterns under both eaves
for side, colx in ((-1, -3.45), (1, 3.45)):
    yy = RY0 + 2.0
    k = 0
    while yy < RY1 - 1.0:
        lantern(colx, yy, 2.92 + 0.06 * math.sin(k * 1.7), r=0.22, name='EaveLantern_%s_%02d' % ('L' if side < 0 else 'R', k))
        yy += 5.0; k += 1
# strings of warm bulbs + red lanterns across the lane
for i, sy_ in enumerate([-48.0, -41.0, -34.0, -27.0, -20.0, -13.0, -6.0, 1.0, 8.0, 15.0, 22.0, 29.0, 36.0, 43.0, 49.0]):
    string_lights('LaneString_%02d' % i, (-3.1, sy_, 5.72), (3.1, sy_ + 0.9, 5.72), n=11, sag=0.72, color=(1.0, 0.68, 0.34), strength=8.5, r=0.055, wire=True)
    t = 0.30 if i % 2 == 0 else 0.68
    px = -3.1 + 6.2 * t
    lantern(px, sy_ + 0.9 * t, 5.72 - 0.72 * 4 * t * (1 - t) - 0.42, r=0.27, name='StringLantern_%02d' % i)
# warm wash strips along the eave fascia over selected bays
for side, xw in ((-1, -3.02), (1, 3.02)):
    box('EaveEdgeLED_%s' % ('L' if side < 0 else 'R'), xw - 0.03, xw + 0.03, RY0 - 1.2, RY1 + 1.2, 3.20, 3.255, m_eave)

finish(SLUG)
