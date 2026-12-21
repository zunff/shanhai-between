# -*- coding: utf-8 -*-
"""cd_jinli.glb — 锦里 / 武侯祠 (Jinli ancient street & Wuhou Shrine, Chengdu).
Scanned Megascans S1/S2 shop-houses + mint.gg CC0 paifang / Wuhou temple restaurant / courtyard / pavilion / pagoda
+ Poly Haven CC0 red-plaster & grey-tile red walls + procedural lanterns, light strings, food stalls & signs.
Run: blender -b --factory-startup -P tools/blender/landmarks/cd_jinli.py
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cd_common import *

reset()
SLUG = 'cd_jinli'
Z = 0.04

m_cobble = tex_mat('Mat_PaveCobble', 'cobblestone_floor_08', tint=(0.86, 0.84, 0.80))
m_slab = tex_mat('Mat_PaveSlab', 'stone_tiles_02', tint=(0.82, 0.80, 0.77))
m_redw = tex_mat('Mat_RedWall', 'red_plaster_weathered', tint=(2.1, 1.55, 1.35))
m_tile = tex_mat('Mat_GreyRoof', 'grey_roof_tiles')
m_stone = simple_mat('Mat_Stone', (0.28, 0.27, 0.25), rough=0.88)
m_stone_d = simple_mat('Mat_StoneDark', (0.13, 0.13, 0.12), rough=0.85)
m_dark = simple_mat('Mat_DarkTimber', (0.10, 0.06, 0.035), rough=0.7)
m_warm = glow_mat('Mat_WarmStrip', (1.0, 0.60, 0.27), 6.5)
m_gold = glow_mat('Mat_GoldStrip', (1.0, 0.74, 0.36), 7.5)

# ---- ground & lane ----------------------------------------------------------------------------
plane('Ground_Cobble', -58, 58, -26, 34, 0.0, m_cobble, tile=2.6)
plane('Lane_Slab', -54, 54, -7.2, 8.3, 0.03, m_slab, tile=2.0)
box('Kerb_Front', -54, 54, -7.55, -7.2, 0.0, 0.12, m_stone, tile=1.2)
box('Kerb_Front2', -54, 54, -7.2, -7.02, 0.0, 0.07, m_stone_d, tile=1.2)

# ---- assets -----------------------------------------------------------------------------------
S2 = A('S2_OldShopfront', decimate=0.065)
S1 = A('S1_OldPlasterHouse', decimate=0.07)
COURT = A('chinese-courtyard-house')
REST = A('chinese-restaurant')
ANCH = A('ancient-chinese-house')
PAIFANG = A('chinese-paifang-archway')
TEMPLE = A('chinese-buddhist-temple')
PAGODA = A('chinese-pagoda')
PALACE = A('chinese-palace-hall')
PAV = A('chinese-temple-pavilion')
BAMBOO = A('bamboo-grove-cluster')
PINE = A('japanese-black-pine-tree')
STALL = A('wooden-market-stall')
CART = A('street-food-cart')
BENCH = A('wooden-park-bench')
PLANTER = A('potted-chinese-evergreen')
LION = A('stone-lion-garden-statue')
STONEL = A('stone-pagoda-lantern')


def pf(asset, x, front_y, z=Z, target_h=None, target_w=None, sz_mul=1.0, rotz=0.0, name=None):
    s = (target_h / asset.h) if target_h is not None else (target_w / asset.w)
    c = clone(asset, 0, 0, 0, rotz=rotz, sx=s, sy=s, sz=s * sz_mul, name=name)
    mn, mx = objs_bbox([c])
    c.matrix_world = Matrix.Translation((x - (mn.x + mx.x) * 0.5, front_y - mn.y, z - mn.z)) @ c.matrix_world
    return c


# ---- Jinli entrance paifang -------------------------------------------------------------------
pf(PAIFANG, -35.0, -9.0, z=0.12, target_h=8.8, name='Paifang_Jinli')
sign_auto('jl_jinli', -35.0, -9.06, 7.95, 3.6, emission=3.0, name='PaifangPlaque_Jinli')
sign_auto('jl_xishu', -35.0, -9.06, 5.75, 4.6, emission=2.4, name='PaifangPlaque_Xishu')
for dx in (-4.4, 4.4):
    place_center(LION, -35.0 + dx, -10.2, z=0.04, target_h=1.95, name='JinliLion_%d' % int(dx))
    lantern(-35.0 + dx * 0.62, -9.3, 5.15, r=0.34, name='PaifangLantern_%d' % int(dx))

# ---- main street row (front faces y≈8.3) ------------------------------------------------------
ROW = [
    ('S2', -47.3, 8.3, dict(target_h=7.0), 'jl_tangyou', 2.9, 3.25),
    ('S1', -39.8, 8.5, dict(target_h=6.8), 'jl_zhangfei', 3.0, 3.05),
    ('COURT', -32.0, 8.2, dict(target_w=10.6, sz_mul=1.42), 'jl_bobo', 2.8, 2.95),
    ('S2', -23.6, 8.3, dict(target_h=7.0), 'jl_liangfen', 2.9, 3.25),
    ('ANCH', -15.8, 8.1, dict(target_w=8.8, sz_mul=1.6), 'jl_chaguan', 3.1, 3.10),
    ('REST', -3.0, 8.4, dict(target_h=12.4), None, 0, 0),
    ('S1', 20.2, 8.5, dict(target_h=6.8), 'jl_sandapao', 2.9, 3.05),
    ('COURT', 27.6, 8.2, dict(target_w=10.8, sz_mul=1.42), 'jl_fushou', 2.8, 2.95),
    ('S2', 35.6, 8.3, dict(target_h=7.0), 'jl_chaguan', 3.0, 3.25),
    ('S1', 43.4, 8.5, dict(target_h=6.9), 'jl_zhangfei', 3.0, 3.05),
    ('S2', 50.2, 8.3, dict(target_h=6.8), 'jl_tangyou', 2.9, 3.25),
]
ASSET = {'S2': S2, 'S1': S1, 'COURT': COURT, 'ANCH': ANCH, 'REST': REST}
for kind, x, fy, kw, skey, sw, sz in ROW:
    pf(ASSET[kind], x, fy, **kw, name='Row_%s_%d' % (kind, int(x)))
    if skey:
        sign_auto(skey, x, fy - 0.02, sz, sw, emission=2.2, name='ShopSign_%s_%d' % (skey, int(x)))
        box('EaveGlow_%d' % int(x), x - sw * 0.52, x + sw * 0.52, fy - 0.09, fy - 0.04, sz - sw / 3.0 * 0.5 - 0.13, sz - sw / 3.0 * 0.5 - 0.06, m_warm)
# Wuhou Shrine plaque pair on the green-roof hall
sign_auto('jl_wuhou', -3.0, 8.36, 5.75, 4.7, emission=2.8, name='Plaque_Wuhou')
sign_auto('jl_hanzhao', -3.0, 8.36, 3.35, 4.1, emission=2.4, name='Plaque_Hanzhao')
box('WuhouGlow_L', -7.4, -5.6, 8.26, 8.32, 0.35, 0.47, m_warm)
box('WuhouGlow_R', -0.4, 1.4, 8.26, 8.32, 0.35, 0.47, m_warm)
for dx in (-5.2, 5.2):
    lantern(-3.0 + dx, 8.25, 4.6, r=0.38, name='WuhouLantern_%d' % int(dx))
    cylinder('WuhouLampPost_%d' % int(dx), -3.0 + dx, 7.6, 0.0, 4.4, 0.10, 0.08, m_dark, seg=8, tile=0.8)

# ---- red wall / 红墙夹道 + 武侯祠 side hall & pagoda backdrop -----------------------------------
# red wall with grey tile coping (left front, 红墙夹道)
def red_wall(name, x0, x1, y, h=3.3, t=0.5):
    box(name, x0, x1, y - t * 0.5, y + t * 0.5, 0.0, h, m_redw, tile=1.6)
    box(name + '_Plinth', x0 - 0.04, x1 + 0.04, y - t * 0.5 - 0.06, y + t * 0.5 + 0.06, 0.0, 0.42, m_stone, tile=1.2)
    box(name + '_Cap', x0 - 0.25, x1 + 0.25, y - t * 0.5 - 0.35, y + t * 0.5 + 0.35, h, h + 0.16, m_tile, tile=1.2)
    box(name + '_Ridge', x0 - 0.28, x1 + 0.28, y - 0.09, y + 0.09, h + 0.16, h + 0.34, m_tile, tile=1.0)
    # low gable caps at both ends
    for ex in (x0 - 0.25, x1 + 0.25):
        box(name + '_End_%d' % int(ex * 10), ex - 0.05, ex + 0.05, y - t * 0.5 - 0.42, y + t * 0.5 + 0.42, h + 0.02, h + 0.24, m_tile, tile=1.2)


red_wall('RedWall_Lane', -52.0, -38.0, -17.4, h=3.2)
sign_auto('jl_sanguo', -45.0, -17.68, 2.05, 3.2, emission=2.2, name='Plaque_Sanguo')
# red wall linking temple to the street on the right of Wuhou hall
red_wall('RedWall_Temple', 5.8, 16.2, 8.25, h=3.6)
sign_auto('jl_sanguo', 11.0, 7.96, 2.2, 3.4, emission=2.0, name='Plaque_Sanguo2')
# temple + pagoda rising behind the red wall
pf(TEMPLE, 11.5, 14.5, target_w=12.0, name='Temple_Hall')
sign_auto('jl_wuhou', 11.5, 14.44, 6.2, 4.0, emission=2.2, name='Plaque_Temple')
pf(PAGODA, 15.0, 24.5, z=Z, target_h=19.5, name='Pagoda_Backdrop')
pf(PALACE, 41.5, 17.0, z=Z + 0.3, target_w=13.0, name='Palace_Rear')
# bamboo / pines peeking above roofs
for i, (bx, by, th) in enumerate([(-52.0, 12.5, 9.0), (-36.5, 13.0, 9.2), (-20.0, 13.5, 9.0), (-9.5, 14.0, 9.5), (3.0, 27.0, 10.5),
                                  (25.0, 14.0, 9.2), (50.5, 13.5, 9.4), (55.0, 2.0, 9.0), (-55.0, -2.0, 8.8), (57.0, 20.0, 10.0)]):
    place_center(BAMBOO, bx, by, z=0.0, target_h=th, rotz=31 * i, name='Bamboo_%d' % i)
for i, (px, py, th) in enumerate([(-20.5, -19.5, 4.6), (25.0, -19.0, 4.8), (51.5, 24.0, 5.5)]):
    place_center(PINE, px, py, z=0.04, target_h=th, rotz=40 * i, name='Pine_%d' % i)

# ---- 古戏台 (operating stage / pavilion) on the right front -----------------------------------
box('OperaStage', 31.5, 39.5, -13.6, -8.2, 0.0, 1.15, m_stone, tile=1.4)
box('OperaStage_Skirt', 31.2, 39.8, -13.9, -8.0, 1.05, 1.22, m_redw, tile=1.4)
pf(PAV, 35.5, -8.4, z=1.2, target_h=7.8, name='OperaPavilion')
sign_auto('jl_xitai', 35.5, -8.34, 5.25, 3.3, emission=2.8, name='Plaque_Xitai')
for dx in (-3.4, 3.4):
    lantern(35.5 + dx, -8.8, 3.6, r=0.33, name='OperaLantern_%d' % int(dx))
    cylinder('OperaPost_%d' % int(dx), 35.5 + dx, -9.0, 0.0, 5.2, 0.12, 0.10, m_redw, seg=8, tile=0.8)
# steps
box('OperaStep', 33.0, 38.0, -14.3, -13.6, 0.0, 0.57, m_stone, tile=1.2)

# ---- snack stalls / benches / planters / stone lanterns ----------------------------------------
place_center(STALL, -28.8, -10.6, z=0.04, target_h=2.6, rotz=8, name='Stall_Bobo')
sign_auto('jl_bobo', -28.8, -11.7, 3.08, 2.6, emission=2.3, name='StallSign_Bobo')
place_center(STALL, 22.2, -11.4, z=0.04, target_h=2.6, rotz=-8, name='Stall_Zhangfei')
sign_auto('jl_zhangfei', 22.2, -12.5, 3.08, 2.7, emission=2.3, name='StallSign_Zhangfei')
place_center(CART, -20.6, -12.4, z=0.04, target_h=2.15, rotz=10, name='Cart_Sandapao')
sign_auto('jl_sandapao', -20.6, -13.35, 2.72, 2.0, emission=2.2, name='CartSign_Sandapao')
place_center(CART, 14.0, -11.0, z=0.04, target_h=2.15, rotz=-14, name='Cart_Tangyou')
sign_auto('jl_tangyou', 14.0, -11.95, 2.72, 2.0, emission=2.2, name='CartSign_Tangyou')
for i, (bx, by) in enumerate([(-43.0, -11.5), (-8.0, -12.0), (5.5, -12.5), (46.0, -12.0)]):
    place_center(BENCH, bx, by, z=0.04, target_w=1.85, rotz=180, name='Bench_%d' % i)
for i, (px, py, th) in enumerate([(-33.5, -7.6, 1.6), (-17.0, -7.6, 1.5), (6.2, -7.6, 1.6), (44.5, -7.6, 1.55), (-51.0, -14.0, 1.5), (2.5, -18.5, 1.5)]):
    place_center(PLANTER, px, py, z=0.04, target_h=th, name='Planter_%d' % i)
for i, (sx, sy, th) in enumerate([(-39.5, -6.0, 2.4), (-30.5, -6.0, 2.4), (4.6, -5.8, 2.3), (26.0, -6.2, 2.3), (43.6, -6.0, 2.3), (-52.0, -8.5, 2.3)]):
    place_center(STONEL, sx, sy, z=0.04, target_h=th, name='StoneLantern_%d' % i)

# ---- lanterns, strings, glow ------------------------------------------------------------------
for i in range(30):
    x = -50.0 + i * 3.4
    if -10.0 < x < 4.5:
        continue
    lantern(x, 7.55, 4.45 + 0.16 * math.sin(i * 1.6), r=0.25, name='EaveLantern_%d' % i)
# lanterns strung along the red-wall lane
for i in range(6):
    lantern(-51.0 + i * 2.2, -16.95, 3.55, r=0.24, name='RedWallLantern_%d' % i)
# strings across the lane (roof -> plaza posts)
for i, (x0, x1) in enumerate([(-47.0, -44.0), (-38.5, -35.8), (-28.0, -25.2), (-19.0, -16.2), (7.0, 9.5), (17.2, 19.8), (24.2, 27.0), (32.5, 29.5), (41.2, 39.0), (48.6, 46.4)]):
    string_lights('LaneString_%d' % i, (x0, 7.2, 6.15), (x1, -13.0, 4.35), n=13, sag=0.95, color=(1.0, 0.68, 0.34), strength=8.5, r=0.055, wire=True)
# strings along the eaves between houses
for i in range(9):
    xa = -50.0 + i * 10.6
    if -10 < xa < 4:
        continue
    string_lights('EaveString_%d' % i, (xa, 7.35, 5.45), (xa + 9.6, 7.35, 5.45), n=10, sag=0.5, color=(1.0, 0.66, 0.32), strength=8.0, r=0.05, wire=True)
# up-lights at facade bases
for x in [-47.3, -39.8, -32.0, -23.6, -15.8, 20.2, 27.6, 35.6, 43.4, 50.2]:
    box('UpLight_%d' % int(x), x - 1.5, x + 1.5, 8.0, 8.07, 0.08, 0.16, m_warm)
# stage / wall wash strips
box('StageGlow', 31.0, 40.0, -14.02, -13.94, 1.28, 1.38, m_gold)
box('WuhouBaseGlow', -8.6, 2.6, 8.34, 8.40, 0.30, 0.42, m_warm)

finish(SLUG)
