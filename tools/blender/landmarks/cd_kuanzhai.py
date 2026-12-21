# -*- coding: utf-8 -*-
"""cd_kuanzhai.glb — 宽窄巷子 (Kuanzhai Alley) hero landmark, Chengdu.
Scanned Megascans plaster-townhouses (S1/S2, decimated, 1024 textures) + C1 scanned tea shed
+ mint.gg CC0 Chinese courtyard/restaurant/paifang + Poly Haven CC0 PBR paving + procedural lanterns/signs.
Run: blender -b --factory-startup -P tools/blender/landmarks/cd_kuanzhai.py
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cd_common import *

reset()
SLUG = 'cd_kuanzhai'
Z = 0.04

# ---- PBR ground materials (Poly Haven CC0) ----------------------------------------------------
m_cobble = tex_mat('Mat_PaveCobble', 'cobblestone_floor_08')
m_slab = tex_mat('Mat_PaveSlab', 'stone_tiles_02')
m_brick = tex_mat('Mat_GreyBrick', 'brick_wall_001', tint=(0.68, 0.70, 0.72))
m_stone = simple_mat('Mat_Stone', (0.30, 0.29, 0.27), rough=0.88)
m_stone_d = simple_mat('Mat_StoneDark', (0.14, 0.14, 0.14), rough=0.86)
m_wood = simple_mat('Mat_WoodBeam', (0.16, 0.09, 0.05), rough=0.7)
m_warm = glow_mat('Mat_WarmStrip', (1.0, 0.60, 0.28), 6.0)

# ---- ground / lane ---------------------------------------------------------------------------
plane('Ground_Cobble', -70, 70, -24, 34, 0.0, m_cobble, tile=2.6)
plane('Lane_Slab', -67, 67, -6.6, 7.45, 0.035, m_slab, tile=2.0)
plane('CrossLane', -4.2, 4.2, 7.45, 26.0, 0.036, m_slab, tile=2.0)
# kerb stones around the slab lane
box('Kerb_Front', -67, 67, -6.95, -6.6, 0.0, 0.13, m_stone, tile=1.2)
box('Kerb_Front2', -67, 67, -6.6, -6.4, 0.0, 0.075, m_stone_d, tile=1.2)

# ---- assets ----------------------------------------------------------------------------------
S2 = A('S2_OldShopfront', decimate=0.065)
S1 = A('S1_OldPlasterHouse', decimate=0.07)
C1 = A('C1_MountainTeaShed', decimate=0.13)
COURT = A('chinese-courtyard-house')
REST = A('chinese-restaurant')
ANCH = A('ancient-chinese-house')
PAIFANG = A('chinese-paifang-archway')
BAMBOO = A('bamboo-grove-cluster')
TEA_TABLE = A('chinese-tea-table')
STOOL = A('chinese-wooden-stool')
ARMCHAIR = A('chinese-wooden-armchair')
UMBRELLA = A('patio-umbrella')
BENCH = A('wooden-park-bench')
PLANTER = A('potted-chinese-evergreen')
LION = A('stone-lion-garden-statue')
STONE_LANTERN = A('stone-pagoda-lantern')
CART = A('street-food-cart')
STALL = A('wooden-market-stall')
m_porcelain = simple_mat('Mat_Porcelain', (0.86, 0.87, 0.84), rough=0.16)
m_clay = simple_mat('Mat_ClayBrown', (0.20, 0.09, 0.05), rough=0.34)


def pf(asset, x, front_y, z=Z, target_h=None, target_w=None, sz_mul=1.0, rotz=0.0, name=None):
    s = (target_h / asset.h) if target_h is not None else (target_w / asset.w)
    c = clone(asset, 0, 0, 0, rotz=rotz, sx=s, sy=s, sz=s * sz_mul, name=name)
    mn, mx = objs_bbox([c])
    c.matrix_world = Matrix.Translation((x - (mn.x + mx.x) * 0.5, front_y - mn.y, z - mn.z)) @ c.matrix_world
    return c


SIGN_GROUP = {'kz_kailu': 2, 'kz_shaocheng': 2, 'kz_huoguo': 4, 'kz_kuanzhai': 3}


def sign(key, x, front_y, z, w, emission=2.0, rotz=0.0, name=None):
    grp = SIGN_GROUP.get(key, 3)
    h = {2: w / 1.6, 3: w / 3.0, 4: w / 4.0}[grp]
    return sign_box(name or ('Sign_' + key), key, x, front_y, z, w, h, depth=0.12, rotz=rotz, emission=emission)

# ---- main row (front faces at y≈7.5, facing -Y) ----------------------------------------------
ROW = [
    ('S2', -56.0, 7.55, dict(target_h=7.0), 'kz_kuan', 2.9, 3.35),
    ('S1', -49.9, 7.75, dict(target_h=6.7), 'kz_tangyuan', 2.9, 3.05),
    ('REST', -42.6, 7.10, dict(target_h=8.8), 'kz_huoguo', 3.9, 3.55),
    ('COURT', -33.6, 7.35, dict(target_w=10.2, sz_mul=1.42), 'kz_ear', 2.6, 3.15),
    ('COURT', -27.3, 7.35, dict(target_w=9.8, sz_mul=1.50), 'kz_dandan', 2.7, 3.05),
    ('COURT', -19.6, 7.35, dict(target_w=11.0, sz_mul=1.42), 'kz_kuanzhai', 3.4, 3.15),
    ('COURT', 8.3, 7.35, dict(target_w=10.4, sz_mul=1.42), 'kz_jiaozi', 2.9, 2.95),
    ('S2', 15.4, 7.50, dict(target_h=7.0), 'kz_longchaoshou', 3.1, 3.20),
    ('ANCH', 22.3, 7.20, dict(target_w=8.6, sz_mul=1.55), 'kz_chuanchuan', 2.9, 3.05),
    ('COURT', 29.8, 7.35, dict(target_w=11.2, sz_mul=1.42), 'kz_xiaochi', 3.1, 3.00),
    ('S1', 37.6, 7.70, dict(target_h=6.7), 'kz_sandapao', 2.9, 3.25),
    ('S2', 44.6, 7.50, dict(target_h=7.0), 'kz_chaguan', 3.1, 3.05),
    ('ANCH', 51.8, 7.20, dict(target_w=8.0, sz_mul=1.60), 'kz_tea', 2.9, 3.00),
]
ROW = [r for r in ROW if r[1] != 52.8]
ASSET = {'S2': S2, 'S1': S1, 'REST': REST, 'COURT': COURT, 'ANCH': ANCH}
for kind, x, fy, kw, skey, sw, sz in ROW:
    pf(ASSET[kind], x, fy, **kw, name='Row_%s_%d' % (kind, int(x)))
    if skey:
        sign(skey, x, fy - 0.02, sz, sw, emission=2.2, name='ShopSign_%s' % skey)
        # warm eave strip just under the sign
        box('EaveGlow_%d' % int(x), x - sw * 0.5, x + sw * 0.5, fy - 0.09, fy - 0.04, sz - sw / 3.0 * 0.5 - 0.12, sz - sw / 3.0 * 0.5 - 0.05, m_warm)
# last house placed above in ROW (ANCH at 51.8)

# ---- central paifang + courtyard behind ------------------------------------------------------
pf(PAIFANG, 0.0, 4.6, z=0.12, target_h=7.2, name='Paifang_Kuanzhai')
sign('kz_kuanzhai', 0.0, 4.55, 6.42, 4.2, emission=2.6, name='Paifang_Plaque')
# small hanging bay plaques on the side bays
sign('kz_kuan', -2.75, 4.55, 4.55, 1.55, emission=2.0, name='BaySign_Kuan')
sign('kz_zhai', 2.75, 4.55, 4.55, 1.55, emission=2.0, name='BaySign_Zhai')
sign('kz_jing', -34.0, -13.0, 3.35, 1.75, emission=2.0, name='LaneSign_Jing')  # replaced/removed below if floating

# remove floating lane sign (kept off; signs live on facades)
for o in list(bpy.context.scene.objects):
    if o.name == 'LaneSign_Jing':
        bpy.data.objects.remove(o, do_unlink=True)

pf(COURT, 0.0, 13.2, target_w=11.2, sz_mul=1.42, name='Courtyard_Rear_0')
sign('kz_shaocheng', 0.0, 13.18, 3.0, 2.4, emission=2.0, name='Courtyard_Plaque')

# back-row roof silhouettes (x, front_y)
for x, fy, tw in [(-45.0, 18.0, 11.5), (-30.0, 19.5, 10.5), (28.0, 18.5, 11.0), (42.5, 19.0, 11.5), (54.0, 18.0, 10.0)]:
    pf(COURT, x, fy, target_w=tw, sz_mul=1.5, name='BackRow_%d' % int(x))
# bamboo clumps between / behind roofs
for x, y, th in [(-60.0, 12.0, 8.0), (-38.5, 11.8, 8.8), (-23.5, 12.4, 8.0), (3.5, 20.0, 9.0), (20.5, 12.2, 8.5),
                 (34.0, 12.0, 8.4), (48.0, 12.0, 8.6)]:
    place_center(BAMBOO, x, y, z=0.0, target_h=th, name='Bamboo_%d' % int(x))

# ---- scanned tea shed C1 + tea garden in the plaza -------------------------------------------
pf(C1, -35.2, -11.2, z=0.03, target_w=7.6, name='TeaShed_C1')
sign('kz_tea', -35.2, -11.24, 3.38, 3.1, emission=2.3)
box('TeaShed_Glow', -37.6, -32.8, -11.32, -11.26, 2.72, 2.80, m_warm)

# tea tables / stools / armchairs / cups / teapot
TABLES = [(-40.8, -15.3), (-37.2, -16.2), (-33.2, -15.4), (-30.2, -16.6)]
for i, (tx, ty) in enumerate(TABLES):
    place_center(TEA_TABLE, tx, ty, z=Z, s=1.22, rotz=8 * i, name='TeaTable_%d' % i)
    # stools around the table
    for j, (dx, dy, rz) in enumerate([(-0.72, 0.0, 20), (0.72, 0.05, 200), (0.0, -0.68, 100), (0.05, 0.70, 280)]):
        if i % 2 == 0 and j == 3:
            place_center(ARMCHAIR, tx + dx, ty + dy, z=Z, s=0.56, rotz=rz, name='Chair_%d_%d' % (i, j))
        else:
            place_center(STOOL, tx + dx, ty + dy, z=Z, s=0.70, rotz=rz, name='Stool_%d_%d' % (i, j))
    # gaiwan tea bowls + saucers (procedural porcelain) and a clay teapot on each table
    for k, (dx, dy, rr) in enumerate([(-0.16, 0.10, 0.07), (0.22, -0.12, 0.07), (0.02, 0.28, 0.07)]):
        cylinder('GaiwanSaucer_%d_%d' % (i, k), tx + dx, ty + dy, Z + 0.612, Z + 0.624, rr * 1.25, rr * 1.05, m_porcelain, seg=12, tile=0.2)
        cylinder('GaiwanBowl_%d_%d' % (i, k), tx + dx, ty + dy, Z + 0.624, Z + 0.678, rr * 0.62, rr * 1.0, m_porcelain, seg=12, tile=0.2)
    sphere('ClayPot_%d' % i, tx + 0.02, ty - 0.02, Z + 0.715, 0.095, m_clay, seg=12, rings=8, sz=0.82)
    cylinder('ClayPotLid_%d' % i, tx + 0.02, ty - 0.02, Z + 0.785, Z + 0.80, 0.032, 0.028, m_clay, seg=8, tile=0.2)
    cylinder('ClayPotSpout_%d' % i, tx + 0.115, ty - 0.02, Z + 0.72, Z + 0.76, 0.024, 0.014, m_clay, seg=8, tile=0.2, roty=-38)
# umbrellas
place_center(UMBRELLA, -42.8, -13.2, z=0.02, target_h=2.55, name='Umbrella_a')
place_center(UMBRELLA, -31.2, -18.2, z=0.02, target_h=2.55, name='Umbrella_b')

# ---- street food stalls / benches / planters / stone lions / lanterns ------------------------
place_center(CART, 23.2, -11.4, z=0.02, target_h=2.15, rotz=12, name='SnackCart_Sandapao')
sign('kz_sandapao', 23.2, -12.35, 2.72, 2.0, emission=2.2, name='CartSign_Sandapao')
place_center(STALL, 40.2, -12.0, z=0.02, target_h=2.6, rotz=-8, name='SnackStall_Xiaochi')
sign('kz_xiaochi', 40.2, -13.12, 3.12, 2.6, emission=2.2, name='StallSign_Xiaochi')
place_center(UMBRELLA, 46.8, -15.0, z=0.02, target_h=2.6, name='Umbrella_c')
place_center(UMBRELLA, 17.0, -15.6, z=0.02, target_h=2.6, name='Umbrella_d')

for i, (bx, by) in enumerate([(-13.5, -10.5), (8.5, -11.5), (30.0, -18.0)]):
    place_center(BENCH, bx, by, z=0.02, target_w=1.85, rotz=180, name='Bench_%d' % i)
for i, (px, py, th) in enumerate([(-46.5, -7.4, 1.6), (-12.5, -6.9, 1.5), (7.4, -6.9, 1.6), (49.0, -6.9, 1.55), (-21.0, 5.5, 1.35), (32.5, 5.5, 1.35)]):
    place_center(PLANTER, px, py, z=0.03, target_h=th, name='Planter_%d' % i)

# stone lions flanking the paifang
place_center(LION, -5.7, 2.4, z=0.03, target_h=1.95, name='StoneLion_L')
place_center(LION, 5.7, 2.4, z=0.03, target_h=1.95, name='StoneLion_R')
# stone lanterns
for i, (sx, sy, th) in enumerate([(-8.2, 0.6, 2.4), (8.2, 0.6, 2.4), (-28.0, -8.2, 2.2), (14.2, -8.0, 2.2), (36.0, -8.3, 2.2)]):
    place_center(STONE_LANTERN, sx, sy, z=0.03, target_h=th, name='StoneLantern_%d' % i)

# hitching posts / 拴马石 (procedural stone bollards with ring, PBR stone_tiles)
m_bollard = tex_mat('Mat_BollardStone', 'stone_tiles_02', tint=(0.78, 0.76, 0.72))
for i, bx in enumerate([-6.8, 6.8, -11.5, 11.5]):
    cylinder('HitchPost_%d' % i, bx, -2.2, 0.0, 1.15, 0.17, 0.14, m_bollard, seg=10, tile=0.6)
    cylinder('HitchCap_%d' % i, bx, -2.2, 1.15, 1.28, 0.21, 0.10, m_bollard, seg=10, tile=0.6)
    cylinder('HitchRing_%d' % i, bx + 0.19, -2.2, 0.86, 0.92, 0.13, 0.13, m_stone_d, seg=10, tile=0.6, rotx=0)
# brick-culture wall / 照壁 at the right-front and left-front
box('Zhaobi_Right', 47.0, 61.0, -20.4, -19.8, 0.0, 2.5, m_brick, tile=1.6)
box('Zhaobi_Right_Cap', 46.7, 61.3, -20.65, -19.55, 2.5, 2.72, tex_mat('Mat_GreyRoof', 'grey_roof_tiles'), tile=1.4)
sign('kz_kuanzhai', 54.0, -20.42, 1.55, 3.4, emission=1.6, name='WallPlaque_Kuanzhai')
box('Zhaobi_Left', -62.0, -47.0, -20.4, -19.8, 0.0, 2.5, m_brick, tile=1.6)
box('Zhaobi_Left_Cap', -62.3, -46.7, -20.65, -19.55, 2.5, 2.72, tex_mat('Mat_GreyRoof', 'grey_roof_tiles'), tile=1.4)
sign('kz_shaocheng', -54.5, -20.42, 1.55, 2.7, emission=1.6, name='WallPlaque_Shaocheng')

# ---- lanterns & light strings (procedural, emissive) -----------------------------------------
for i in range(25):
    x = -58.0 + i * 4.6
    if -4.5 < x < 4.5:
        continue
    lantern(x, 6.85, 4.35 + 0.15 * math.sin(i * 1.7), r=0.23, name='EaveLantern_%d' % i)
for i, lx in enumerate([-38.6, -36.6, -34.6, -32.6, -30.8]):
    lantern(lx, -11.25, 3.15, r=0.20, name='ShedLantern_%d' % i)
lantern(-3.35, 4.35, 4.95, r=0.25, name='PaifangLantern_L')
lantern(3.35, 4.35, 4.95, r=0.25, name='PaifangLantern_R')
# larger feature lanterns at the tea garden / gate (procedural, r=0.38)
for i, (lx, ly, lz) in enumerate([(-43.6, -12.6, 3.3), (-27.2, -12.2, 3.3), (2.6, 5.4, 4.1), (-2.6, 5.4, 4.1)]):
    lantern(lx, ly, lz, r=0.38, name='BigLantern_%d' % i)

# strings across the lane from the roofs to the plaza / between roof eaves
for i, (x0, x1) in enumerate([(-48.0, -46.5), (-39.5, -38.5), (-29.5, -28.5), (11.5, 12.5), (24.8, 25.6), (33.8, 34.6), (41.8, 42.6), (51.0, 51.8)]):
    string_lights('RoofString_%d' % i, (x0, 6.95, 5.35), (x1, 6.95, 5.35), n=8, sag=0.55, color=(1.0, 0.66, 0.32), strength=8.0, r=0.05, wire=True)
for i, (xa, xb) in enumerate([(-48.5, -45.0), (-40.0, -36.2), (-30.5, -27.0), (12.0, 15.5), (24.0, 27.6), (41.0, 44.5)]):
    string_lights('LaneString_%d' % i, (xa, 7.05, 6.05), (xb, -12.6, 4.35), n=14, sag=1.0, color=(1.0, 0.70, 0.36), strength=8.0, r=0.055, wire=True)

# warm ground up-light strips along the front row base
for x in [-56.0, -42.6, -33.6, -19.6, 8.3, 15.4, 29.8, 37.6, 44.6, 52.8]:
    box('UpLight_%d' % int(x), x - 1.6, x + 1.6, 7.15, 7.22, 0.08, 0.16, m_warm)

finish(SLUG)
