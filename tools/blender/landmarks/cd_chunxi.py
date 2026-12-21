# -*- coding: utf-8 -*-
"""cd_chunxi.glb (round 2) — 春熙路 / 太古里: IFS glass curtain-wall tower corner with a 16.5 m black-white giant panda
clinging to the wall (reference pose/view, low-angle), blue-glass curtain wall with dense mullions + randomly lit warm
windows, mall podium, Taikoo Li low-rise courtyard block with black-gold plaques (no cyber neon), street trees,
pedestrians and warm street lights. Day / blue-hour look.
Run: blender -b --factory-startup -P tools/blender/landmarks/cd_chunxi.py
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cd_common import *

reset()
SLUG = 'cd_chunxi'
rng = random.Random(88)

# ---- materials --------------------------------------------------------------------------------
m_pave = tex_mat('Mat_PaveStone', 'stone_tiles_02', tint=(0.90, 0.88, 0.85))
m_dark = tex_mat('Mat_DarkPave', 'cobblestone_floor_08', tint=(0.58, 0.58, 0.62))
m_metal = simple_mat('Mat_DarkMetal', (0.055, 0.06, 0.07), rough=0.36, metal=0.82)
m_silver = simple_mat('Mat_SilverFrame', (0.62, 0.65, 0.69), rough=0.32, metal=0.75)
m_glass = simple_mat('Mat_BlueGlass', (0.028, 0.060, 0.105), rough=0.07, metal=0.86, spec=0.9)
m_glass2 = simple_mat('Mat_BlueGlassLt', (0.05, 0.095, 0.15), rough=0.09, metal=0.80, spec=0.9)
m_warm = glow_mat('Mat_WarmLobby', (1.0, 0.68, 0.38), 3.2)
m_win = glow_mat('Mat_WarmWindow', (1.0, 0.74, 0.46), 2.6)
m_win_dim = glow_mat('Mat_WarmWindowDim', (1.0, 0.64, 0.36), 1.3)
m_tree_leaf = simple_mat('Mat_BambooLeaf', (0.075, 0.165, 0.040), rough=0.58)

# ---- ground: street paving + darker carriage strip + tree pits --------------------------------
plane('Ground_City', -62, 62, -44, 58, -0.02, m_dark, tile=4.0)
plane('Plaza_Main', -46, 46, -34, 24, 0.02, m_pave, tile=2.6)
plane('Plaza_Front', -46, 46, -40, -34, 0.018, m_pave, tile=2.4)

# ---- assets -----------------------------------------------------------------------------------
TOWER = A('glass-skyscraper-tower'); PANDA = A('giant-panda')
MALL = A('modern-shopping-mall'); MALL2 = A('shopping-mall-building')
CITY = A('chinese-courtyard-house'); PAIFANG = A('chinese-paifang-archway')
TOWER_M = A('modern-office-skyscraper'); TOWER_F = A('futuristic-skyscraper'); TOWER_H = A('hong-kong-apartment-tower'); TOWER_G = A('glass-office-building')
LAMP = A('modern-led-street-light'); PLANTER = A('concrete-street-planter'); BALL = A('topiary-ball-tree-planter')
BENCH = A('wooden-park-bench'); CART = A('street-food-cart'); UMB = A('patio-umbrella'); EVER = A('potted-chinese-evergreen')
CAMPHOR = A('camphor'); GINKGO = A('ginkgo'); SHRUB = A('shrub'); FLOWERS = A('flowers'); BAMBOO = A('bamboo')
MAN1 = A('chinese-man-in-casual-clothes'); WOMAN1 = A('chinese-woman-in-casual-clothes'); COUPLE = A('couple-holding-hands')
tint_asset(CAMPHOR, (0.74, 0.86, 0.66)); tint_asset(GINKGO, (0.94, 0.85, 0.64)); tint_asset(SHRUB, (0.68, 0.82, 0.60)); tint_asset(BAMBOO, (0.70, 0.84, 0.62))
# panda: aged cream/black, satin (not glossy cartoon toy)
tint_asset(PANDA, (0.82, 0.76, 0.64)); roughen_asset(PANDA, 0.42, 0.32)
# navy-blue tint for skyline towers so they read as blue glass
for a in (TOWER_M, TOWER_F, TOWER_H, TOWER_G):
    tint_asset(a, (0.62, 0.74, 0.92))


def ssign(key, x, y, z, w, emission=2.3, rotz=0.0, name=None, depth=0.12):
    w2, h2 = sign_size(key, w)
    return sign_box(name or ('Sign_' + key), key, x, y, z, w2, h2, depth=depth, rotz=rotz, emission=emission)


# ================= IFS tower: blue glass curtain wall + mullions + random lit windows ==========
TX, TY = 4.0, 22.0
TW, TD = 21.0, 21.0
TX0, TX1, TY0, TY1 = TX - TW / 2, TX + TW / 2, TY - TD / 2, TY + TD / 2      # -6.5..14.5 , 11.5..32.5
Z0, Z1 = 22.0, 99.0
place_center(TOWER, TX, TY, z=0.0, sx=44.0, sy=44.0, sz=50.8, name='IFS_GlassTower_Core')
# glass cladding panels on front + left (corner faces seen from the street)
box('Tower_GlassFront', TX0 - 0.05, TX1 + 0.05, TY0 - 0.62, TY0 - 0.18, Z0 - 0.6, Z1, m_glass, tile=2.0)
box('Tower_GlassLeft', TX0 - 0.62, TX0 - 0.18, TY0 - 0.6, TY1 + 0.05, Z0 - 0.6, Z1, m_glass, tile=2.0)
# dense silver mullion grid on front and left faces
ncol = 10
for k in range(ncol + 1):
    xx = TX0 + k * TW / ncol
    box('MullionF_%02d' % k, xx - 0.085, xx + 0.085, TY0 - 0.78, TY0 - 0.50, Z0 - 0.6, Z1 + 0.4, m_silver, tile=2.0)
nrow = 21
for k in range(nrow + 1):
    zz = Z0 + k * (Z1 - Z0) / nrow
    box('TransomF_%02d' % k, TX0 - 0.1, TX1 + 0.1, TY0 - 0.80, TY0 - 0.54, zz - 0.10, zz + 0.10, m_silver, tile=2.0)
for k in range(ncol + 1):
    yy = TY0 + k * TD / ncol
    box('MullionL_%02d' % k, TX0 - 0.78, TX0 - 0.50, yy - 0.085, yy + 0.085, Z0 - 0.6, Z1 + 0.4, m_silver, tile=2.0)
for k in range(nrow + 1):
    zz = Z0 + k * (Z1 - Z0) / nrow
    box('TransomL_%02d' % k, TX0 - 0.80, TX0 - 0.54, TY0 - 0.1, TY1 + 0.1, zz - 0.10, zz + 0.10, m_silver, tile=2.0)
# corner mullion (vertical) + crown band
box('CornerMullion', TX0 - 0.82, TX0 - 0.42, TY0 - 0.82, TY0 - 0.42, Z0 - 0.6, Z1 + 0.8, m_silver, tile=2.0)
box('Tower_Crown', TX0 - 0.7, TX1 + 0.5, TY0 - 0.8, TY1 + 0.5, Z1, Z1 + 2.4, m_silver, tile=2.4)
box('Tower_CrownGlow', TX0 - 0.55, TX1 + 0.35, TY0 - 0.92, TY0 - 0.80, Z1 - 0.5, Z1 + 0.2, m_warm)
# randomly lit warm windows behind the glass grid (adds life at blue hour / night)
for k in range(46):
    ci = rng.randint(0, ncol - 1); ri = rng.randint(2, nrow - 2)
    if rng.random() < 0.60:
        xx = TX0 + (ci + 0.24) * TW / ncol; zz = Z0 + (ri + 0.28) * (Z1 - Z0) / nrow
        box('LitWinF_%02d' % k, xx, xx + TW / ncol * 0.52, TY0 - 0.49, TY0 - 0.44, zz, zz + (Z1 - Z0) / nrow * 0.46, m_win if rng.random() < 0.65 else m_win_dim, tile=1.0)
for k in range(34):
    ci = rng.randint(0, ncol - 1); ri = rng.randint(3, nrow - 2)
    yy = TY0 + (ci + 0.22) * TD / ncol; zz = Z0 + (ri + 0.30) * (Z1 - Z0) / nrow
    box('LitWinL_%02d' % k, TX0 - 0.49, TX0 - 0.44, yy, yy + TD / ncol * 0.52, zz, zz + (Z1 - Z0) / nrow * 0.46, m_win if rng.random() < 0.55 else m_win_dim, tile=1.0)
ssign('cx_ifs', TX - 1.2, TY0 - 0.86, 66.0, 8.6, emission=2.6, name='Sign_IFS_Crown')

# ================= 16.5 m climbing giant panda on the tower corner ============================
p = clone(PANDA, 0, 0, 0, sx=7.7, sy=4.9, sz=8.75, rotz=-58, roty=-14, rotx=-8, name='IFS_ClimbingPanda')
mn, mx = objs_bbox([p])
p.matrix_world = Matrix.Translation((-2.6 - (mn.x + mx.x) * 0.5, 7.0 - (mn.y + mx.y) * 0.5, 33.4 - mn.z)) @ p.matrix_world
# warm uplights on the panda (subtle, as at IFS at night) + its shadow on the glass
for i, (lx, lz) in enumerate([(-8.2, 30.0), (4.6, 30.0), (-8.2, 49.5), (4.6, 49.5)]):
    box('PandaFlood_%d' % i, lx - 0.35, lx + 0.35, TY0 - 1.02, TY0 - 0.86, lz, lz + 0.5, m_warm)

# ================= mall podium + entrance (warm lobby, silver canopy) =========================
place_center(MALL, 4.0, 8.5, z=0.0, sx=24.0 / MALL.w, sy=13.5 / MALL.d, sz=21.5 / MALL.h, name='IFS_PodiumMall')
# navy glass cladding over the podium front + silver mullions + warm lobby glazing + entrance canopy
box('Podium_FrontGlass', -19.2, 27.2, 0.50, 0.76, 0.30, 21.8, m_glass, tile=2.2)
for k in range(15):
    xx = -18.4 + k * 3.2
    box('Podium_Mullion_%02d' % k, xx - 0.09, xx + 0.09, 0.36, 0.56, 0.28, 21.9, m_silver, tile=2.0)
for k, zz in enumerate((7.8, 14.7)):
    box('Podium_Transom_%d' % k, -19.2, 27.2, 0.34, 0.54, zz - 0.10, zz + 0.10, m_silver, tile=2.0)
box('Podium_LobbyGlow', -11.8, 19.8, 0.0, 0.52, 0.42, 4.9, m_warm)
for k in range(10):
    xx = -11.2 + k * 3.35
    box('Podium_LobbyMullion_%02d' % k, xx - 0.11, xx + 0.11, -0.14, 0.52, 0.36, 5.05, m_metal, tile=1.4)
box('Podium_Canopy', -13.2, 21.2, -2.7, 0.55, 5.35, 5.75, m_silver, tile=2.2)
box('Podium_CanopyGlow', -12.8, 20.8, -2.5, 0.4, 5.22, 5.36, m_warm)
ssign('cx_ifs', 1.0, 0.30, 10.6, 4.8, emission=2.6, name='Sign_IFS_Podium')
# right wing mall (white curved-modern block with glass bands + warm entrance)
place_center(MALL2, 31.0, 12.0, z=0.0, sx=16.0 / MALL2.w, sy=12.0 / MALL2.d, sz=18.0 / MALL2.h, name='Mall_RightWing')
box('RightWing_Glow', 16.5, 45.5, 0.18, 0.30, 0.35, 4.6, m_warm)
for k in range(9):
    xx = 16.2 + k * 3.7
    box('RightWing_Col_%02d' % k, xx - 0.16, xx + 0.16, -0.5, -0.18, 0.0, 18.6, m_silver, tile=1.6)
box('RightWing_Canopy', 17.0, 45.0, -2.8, 0.2, 5.2, 5.75, m_silver, tile=2.0)
ssign('cx_chunxi', 31.0, -0.64, 8.2, 6.4, emission=2.4, name='Sign_ChunxiRoad')

# ================= Taikoo Li low-rise 川西 block on the left + black-gold 太古里 paifang ======
for i, (cx, fy, tw, sk, sw) in enumerate([(-41.5, 6.5, 9.6, 'cx_hotpot', 3.2), (-31.2, 6.2, 9.8, 'cx_longchaoshou', 3.0), (-21.2, 6.5, 9.2, 'cx_coffee', 2.8)]):
    c = clone(CITY, 0, 0, 0, sx=tw / CITY.w, sy=tw / CITY.w, sz=(tw / CITY.w) * 1.6, name='Taikoo_Courtyard_%d' % i)
    mn, mx = objs_bbox([c])
    c.matrix_world = Matrix.Translation((cx - (mn.x + mx.x) * 0.5, fy - mn.y, 0.03 - mn.z)) @ c.matrix_world
    ssign(sk, cx, fy - 0.05, 3.35, sw, emission=2.0, name='Plaque_%s' % sk)
    box('TaikooEaveGlow_%d' % i, cx - sw * 0.6, cx + sw * 0.6, fy - 0.11, fy - 0.05, 2.55, 2.66, m_warm)
for i, (cx, fy) in enumerate([(-39.0, 19.5), (-28.5, 20.5), (-18.0, 19.5)]):
    c = clone(CITY, 0, 0, 0, sx=5.7, sy=5.7, sz=8.8, name='Taikoo_Rear_%d' % i)
    mn, mx = objs_bbox([c])
    c.matrix_world = Matrix.Translation((cx - (mn.x + mx.x) * 0.5, fy - mn.y, 0.03 - mn.z)) @ c.matrix_world
c = clone(PAIFANG, 0, 0, 0, target_h=8.8, name='Taikoo_Paifang')
mn, mx = objs_bbox([c])
c.matrix_world = Matrix.Translation((-31.5 - (mn.x + mx.x) * 0.5, -9.0 - mn.y, 0.08 - mn.z)) @ c.matrix_world
ssign('cx_taikoo', -31.5, -9.08, 7.5, 4.4, emission=2.5, name='Plaque_Taikoo')

# ================= skyline: blue-glass towers around ==========================================
for i, (tx, ty, th, ast, rz) in enumerate([(-40.0, 46.0, 70.0, TOWER_M, -6), (46.0, 52.0, 80.0, TOWER_M, 8), (26.0, 52.0, 62.0, TOWER_F, 10),
                                           (-24.0, 48.0, 58.0, TOWER_H, 0), (62.0, 38.0, 54.0, TOWER_G, -8), (-58.0, 36.0, 50.0, TOWER_G, 6), (38.0, 32.0, 46.0, TOWER_H, 0)]):
    place_center(ast, tx, ty, z=0.0, target_h=th, rotz=rz, name='Skyline_%d' % i)

# ================= street trees, planters, benches, lamps, carts, people ======================
TREES = [('C', -13.5, -3.2, 11.5), ('C', 15.0, -4.2, 12.0), ('C', -32.0, -21.5, 11.5), ('C', 33.0, -22.0, 11.8), ('C', -43.0, -6.0, 11.0),
         ('C', 24.5, -14.5, 10.8), ('G', -20.5, -20.0, 10.2), ('G', 43.0, -9.0, 10.4), ('C', -5.5, -24.5, 11.4), ('C', 7.0, -25.0, 11.2)]
LEAF_G = [simple_mat('Mat_LeafDark', (0.032, 0.080, 0.022), rough=0.66), simple_mat('Mat_LeafMid', (0.062, 0.135, 0.032), rough=0.62), simple_mat('Mat_LeafLight', (0.110, 0.205, 0.052), rough=0.58)]
LEAF_GOLD = [simple_mat('Mat_LeafGoldDark', (0.110, 0.105, 0.022), rough=0.66), simple_mat('Mat_LeafGoldMid', (0.250, 0.200, 0.035), rough=0.62), simple_mat('Mat_LeafGoldLight', (0.400, 0.310, 0.060), rough=0.58)]
for i, (kind, tx, ty, th) in enumerate(TREES):
    canopy_tree('CanopyTree_%02d' % i, tx, ty, h=th, spread=th * 0.44, seed=91 + i * 5, mats=(LEAF_G if kind == 'C' else LEAF_GOLD), n=270, leaf_size=0.74)
for i, (px, py, th) in enumerate([(-11.5, -14.0, 0.95), (-17.5, -14.0, 0.95), (12.0, -15.0, 0.95), (18.0, -15.0, 0.95), (-2.5, -17.0, 1.0), (1.5, -17.0, 1.0), (-38.0, -14.0, 0.9), (38.0, -14.5, 0.9)]):
    place_center(PLANTER, px, py, z=0.03, target_h=th, rotz=0, name='Planter_%d' % i)
for i, (bx, by, rz) in enumerate([(-8.2, -11.5, 170), (10.5, -11.8, 190), (-28.0, -12.8, 180), (27.0, -11.0, 175)]):
    place_center(BENCH, bx, by, z=0.03, target_w=1.95, rotz=rz, name='Bench_%d' % i)
for i, (lx, ly) in enumerate([(-16.0, -9.0), (12.5, -8.6), (-38.0, -12.0), (38.5, -12.0), (0.5, -29.0), (-25.0, -28.0), (24.0, -28.0)]):
    place_center(LAMP, lx, ly, z=0.03, target_h=5.8, rotz=0, name='Lamp_%d' % i)
    sphere('LampGlow_%d' % i, lx, ly - 0.55, 5.68, 0.20, m_warm, seg=8, rings=6)
place_center(CART, 13.5, -24.0, z=0.03, target_h=2.2, rotz=10, name='Cart_A')
place_center(CART, -24.5, -24.5, z=0.03, target_h=2.2, rotz=-12, name='Cart_B')
place_center(UMB, 17.5, -25.5, z=0.03, target_h=2.7, name='Umbrella_A')
place_center(UMB, -20.0, -25.8, z=0.03, target_h=2.7, name='Umbrella_B')
for i, (ex, ey) in enumerate([(-11.0, 1.8), (-23.0, 2.6), (15.6, 1.2), (-5.8, -14.5), (6.4, -14.5), (-32.5, 3.0), (40.0, 2.0)]):
    place_center(EVER, ex, ey, z=0.03, target_h=1.4, name='Evergreen_%d' % i)
for i, (fx, fy) in enumerate([(-12.5, -5.5), (16.5, -6.0), (-36.0, -24.0), (41.0, -24.5), (0.0, -23.0), (-6.0, -23.0)]):
    leaf_spray('Fern_%d' % i, fx, fy, 0.04, 0.48, n=26, spread=0.65, size=0.72, seed=800 + i, leaf_mat=m_tree_leaf)
# pedestrians (mint.gg CC0 people, from public/models/people) for scale & life
for i, (ax, ay, th, rz, a) in enumerate([(3.8, -5.2, 1.74, 5, MAN1), (5.4, -6.0, 1.66, -12, WOMAN1), (-4.5, -9.2, 1.72, 158, MAN1), (-5.8, -9.8, 1.64, 172, WOMAN1),
                                         (1.2, -11.8, 1.74, 20, COUPLE), (-14.5, -10.5, 1.70, 70, MAN1), (-16.0, -11.0, 1.63, 95, WOMAN1), (10.2, -9.5, 1.70, -35, WOMAN1)]):
    place_center(a, ax, ay, z=0.03, target_h=th, rotz=rz, name='Pedestrian_%d' % i)

finish(SLUG)
