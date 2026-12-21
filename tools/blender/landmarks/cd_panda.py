# -*- coding: utf-8 -*-
"""cd_panda.glb — 成都大熊猫繁育研究基地 (Chengdu Panda Base) hero landmark, Chengdu.
mint.gg CC0 giant pandas / red panda / bamboo groves + scanned B2 timber shed (visitor centre) + paifang gate
+ Poly Haven CC0 PBR (grass / earth / timber deck / stone) + procedural boardwalk, log climbing frames, bamboo fence, stele & lights.
Run: blender -b --factory-startup -P tools/blender/landmarks/cd_panda.py
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cd_common import *

reset()
SLUG = 'cd_panda'

# ---- materials --------------------------------------------------------------------------------
m_grass = simple_mat('Mat_Lawn', (0.095, 0.145, 0.055), rough=0.93)
m_earth = tex_mat('Mat_EarthLeaves', 'brown_mud_leaves_01', tint=(1.05, 0.98, 0.86))
m_stone = tex_mat('Mat_PlazaStone', 'stone_tiles_02')
m_deck = tex_mat('Mat_DeckWood', 'wood_floor_deck')
m_dark = tex_mat('Mat_DarkTimber', 'dark_wooden_planks', tint=(0.72, 0.64, 0.56))
m_stone_g = simple_mat('Mat_SteleStone', (0.36, 0.36, 0.34), rough=0.8)
m_stone_d = simple_mat('Mat_StoneDark', (0.16, 0.16, 0.15), rough=0.85)
m_warm = glow_mat('Mat_WarmStrip', (1.0, 0.62, 0.30), 6.0)
m_soil = simple_mat('Mat_SoilBed', (0.12, 0.085, 0.055), rough=0.95)

# ---- terrain / plaza / boardwalk --------------------------------------------------------------
plane('Ground_Grass', -58, 58, -42, 40, 0.0, m_grass, tile=7.5)
plane('Ground_Earth', -34, 34, -12, 28, 0.012, m_earth, tile=4.0)
plane('Entrance_Plaza', -30, 30, -40, -19, 0.03, m_stone, tile=2.4)
# raised timber boardwalk in front of the panda enclosure
box('Boardwalk', -33, 33, -19.0, -10.6, 0.0, 0.26, m_deck, tile=1.6)
box('Boardwalk_Edge', -33, 33, -19.12, -19.0, 0.0, 0.30, m_dark, tile=1.2)
# steps at the centre gap
box('Step_L', -33, -4.2, -19.55, -19.0, 0.0, 0.13, m_deck, tile=1.4)
box('Step_R', 4.2, 33, -19.55, -19.0, 0.0, 0.13, m_deck, tile=1.4)

# boardwalk railings (posts + two rails), gap x -4..4 for access
for x in [(-33 + i * 2.75) for i in range(12)] + [(4.3 + i * 2.75) for i in range(11)]:
    if x > 33:
        continue
    box('RailPost_%d' % int(x * 10), x - 0.07, x + 0.07, -19.42, -19.28, 0.26, 1.28, m_dark, tile=0.8)
for x0, x1 in [(-33, -4.0), (4.0, 33)]:
    box('RailTop_%d' % int(x0), x0, x1, -19.40, -19.30, 1.16, 1.26, m_dark, tile=1.2)
    box('RailMid_%d' % int(x0), x0, x1, -19.39, -19.31, 0.70, 0.77, m_dark, tile=1.2)
# side rails along boardwalk ends
for sx in (-33.1, 33.0):
    box('SideRail_%d' % int(sx), sx, sx + 0.1, -19.1, -10.6, 1.16, 1.26, m_dark, tile=1.2)
    for yy in (-16.0, -13.2, -10.8):
        box('SideRailPost_%d_%d' % (int(sx), int(yy * 10)), sx - 0.02, sx + 0.12, yy - 0.06, yy + 0.06, 0.26, 1.28, m_dark, tile=0.8)

# ---- assets -----------------------------------------------------------------------------------
PANDA = A('giant-panda')
CUB = A('giant-panda-cub')
REDP = A('red-panda')
BAMBOO = A('bamboo-grove-cluster')
STALKS = A('green-bamboo-stalks')
FENCE = A('bamboo-fence-panel')
HUT = A('bamboo-hut')
PAIFANG = A('chinese-paifang-archway')
B2 = A('B2_FishingShed', decimate=0.14)
BENCH = A('wooden-park-bench')
CART = A('street-food-cart')
UMBRELLA = A('patio-umbrella')
PAV = A('chinese-garden-pavilion')
PLANTER = A('concrete-street-planter')
BALLTREE = A('topiary-ball-tree-planter')
LAMP = A('modern-led-street-light')
STONELANTERN = A('stone-pagoda-lantern')
WILLOW = A('drooping-willow-tree')
tint_asset(BAMBOO, (0.30, 0.42, 0.21))
tint_asset(FENCE, (0.80, 0.70, 0.50))
tint_asset(STALKS, (0.32, 0.44, 0.22))
m_bamboo_leaf = simple_mat('Mat_BambooLeaf', (0.115, 0.245, 0.055), rough=0.56)

SIGN_GROUP = {'pd_in': 2, 'pd_out': 2, 'pd_guide': 2, 'pd_bamboo': 2}


def sign(key, x, y, z, w, emission=2.0, rotz=0.0, name=None):
    grp = SIGN_GROUP.get(key, 3)
    h = {2: w / 1.6, 3: w / 3.0, 4: w / 4.0}[grp]
    return sign_box(name or ('Sign_' + key), key, x, y, z, w, h, depth=0.10, rotz=rotz, emission=emission)


def post_sign(key, x, y, z_center, w, post_h=None, emission=1.8, rotz=0.0, name=None):
    """Wooden post sign: two posts + sign board."""
    grp = SIGN_GROUP.get(key, 3)
    h = {2: w / 1.6, 3: w / 3.0, 4: w / 4.0}[grp]
    ph = post_h or (z_center + h * 0.5 + 0.15)
    for dx in (-w * 0.36, w * 0.36):
        box('%s_Post_%d' % (name or key, int(dx * 100)), x + dx - 0.06, x + dx + 0.06, y, y + 0.12, 0.0, ph, m_dark, tile=0.7)
    sign(key, x, y - 0.03, z_center, w, emission=emission, rotz=rotz, name=name)


# ---- visitor centre (scanned B2 timber shed) + paifang entrance ------------------------------
s = 11.0 / B2.w
c = clone(B2, 0, 0, 0, sx=s, sy=s, sz=s, name='VisitorCentre_B2')
mn, mx = objs_bbox([c])
c.matrix_world = Matrix.Translation((-17.0 - (mn.x + mx.x) * 0.5, -23.2 - mn.y, 0.06 - mn.z)) @ c.matrix_world
sign('pd_center', -17.0, -23.26, 3.05, 3.1, emission=2.3, name='Sign_VisitorCentre')
box('VisitorGlow', -19.6, -14.4, -23.32, -23.27, 2.62, 2.70, m_warm)

# entrance paifang with 「熊猫基地」 plaque
c = clone(PAIFANG, 0, 0, 0, target_h=7.3, name='EntrancePaifang')
mn, mx = objs_bbox([c])
c.matrix_world = Matrix.Translation((17.5 - (mn.x + mx.x) * 0.5, -22.8 - mn.y, 0.08 - mn.z)) @ c.matrix_world
sign('pd_base', 17.5, -22.86, 6.42, 3.9, emission=2.6, name='Sign_Entrance_PandaBase')

# stone stele 「成都大熊猫繁育研究基地」 at right front
box('Stele_Base', 29.0, 39.4, -27.4, -25.6, 0.0, 0.45, m_stone_d, tile=1.2)
box('Stele_Body', 29.6, 38.8, -26.85, -26.25, 0.45, 3.15, m_stone_g, tile=1.6)
box('Stele_Cap', 29.3, 39.1, -27.05, -26.05, 3.15, 3.42, m_stone_d, tile=1.2)
sign('pd_stele', 34.2, -26.88, 1.92, 8.3, emission=1.5, name='Sign_Stele')
# base name under stele
box('Stele_Plinth', 31.5, 36.9, -27.9, -27.3, 0.0, 0.5, m_stone_d, tile=1.0)

# guide board (导览图) in the plaza
for dx in (-0.85, 0.85):
    box('GuidePost_%d' % int(dx * 100), 2.0 + dx - 0.06, 2.0 + dx + 0.06, -32.0, -31.88, 0.0, 2.55, m_dark, tile=0.7)
box('GuideBoard', 0.9, 3.1, -32.06, -31.94, 0.95, 2.55, m_dark, tile=0.8)
sign('pd_guide', 2.0, -32.10, 1.72, 1.95, emission=1.5, name='Sign_Guide')
box('GuideGlow', 0.7, 3.3, -32.14, -32.10, 2.58, 2.64, m_warm)

# ---- banner posts / direction signs (大熊猫别墅 / 小熊猫馆 / 竹韵) ----------------------------
post_sign('pd_villa', 20.5, -19.6, 2.2, 3.0, emission=1.8, name='PostSign_Villa')
post_sign('pd_red', -27.5, -14.0, 2.1, 2.6, emission=1.8, name='PostSign_RedPanda')
post_sign('pd_bamboo', -6.5, -20.4, 1.9, 1.5, emission=1.6, name='PostSign_Bamboo')
post_sign('pd_in', 7.4, -26.0, 2.0, 1.5, emission=1.8, name='PostSign_GateIn')

# ---- panda enclosure: bamboo fence, climbing frames, platform --------------------------------
# bamboo fence: front sides (panels 1.92 m wide), plus procedural posts
def fence_run(x0, x1, y, n, rotz=0.0, name='Fence'):
    for i in range(n):
        t = (i + 0.5) / n
        place_center(FENCE, x0 + (x1 - x0) * t, y, z=0.02, target_h=1.85, rotz=rotz, name='%s_%d' % (name, i))


fence_run(-28.0, -8.4, -10.8, 5, name='FenceFrontL')
fence_run(8.4, 28.0, -10.8, 5, name='FenceFrontR')
fence_run(-28.0, -28.0, -10.4, 1, rotz=90, name='FenceCornerL')
fence_run(-28.0, -28.0, -5.0, 1, rotz=90, name='FenceCornerL2')
fence_run(28.0, 28.0, -10.4, 1, rotz=90, name='FenceCornerR')
fence_run(28.0, 28.0, -5.0, 1, rotz=90, name='FenceCornerR2')
# dark timber posts finishing the viewing gap
for x in (-8.2, -4.2, 4.2, 8.2, 28.0, -28.0):
    cylinder('FencePost_%d' % int(x * 10), x, -10.9, 0.0, 1.55, 0.10, 0.085, m_dark, seg=8, tile=0.8)
# low rail between the gap posts (see-through viewing rail)
box('ViewRail_Top', -8.2, 8.2, -10.93, -10.86, 0.90, 0.98, m_dark, tile=1.2)
box('ViewRail_Mid', -8.2, 8.2, -10.93, -10.86, 0.48, 0.54, m_dark, tile=1.2)
for x in (-6.9, -5.5, -2.7, -1.35, 0.0, 1.35, 2.7, 5.5, 6.9):
    box('ViewBaluster_%d' % int(x * 100), x - 0.035, x + 0.035, -10.93, -10.86, 0.02, 0.94, m_dark, tile=1.0)

# main panda climbing platform (log posts + deck) at centre-left
PX0, PX1, PY0, PY1, PZ = -10.0, 5.0, 1.0, 9.5, 1.05
box('PandaDeck', PX0, PX1, PY0, PY1, PZ - 0.14, PZ, m_deck, tile=1.4)
for i, (px, py) in enumerate([(PX0 + 0.25, PY0 + 0.25), (PX1 - 0.25, PY0 + 0.25), (PX0 + 0.25, PY1 - 0.25), (PX1 - 0.25, PY1 - 0.25), (0.0, PY0 + 0.25), (0.0, PY1 - 0.25), (PX0 + 0.25, 5.2), (PX1 - 0.25, 5.2)]):
    cylinder('DeckPost_%d' % i, px, py, 0.0, PZ + 0.10, 0.16, 0.15, m_dark, seg=10, tile=0.8)
# log ladder / climbing ramp on the right side of platform
for i in range(5):
    z = 0.18 + i * 0.21
    box('DeckRamp_%d' % i, 5.05, 7.6, 3.6, 5.6, z, z + 0.10, m_dark, tile=1.1)
for i, yy in enumerate([2.6, 5.2]):
    cylinder('RampLog_%d' % i, 6.2, yy, 0.0, 1.15, 0.15, 0.13, m_dark, seg=10, tile=0.8)

# high log climbing frame at right (logs + upper platform 2.2 m)
FX0, FX1, FY0, FY1, FZ = 10.5, 18.5, 2.5, 10.0, 2.15
box('ClimbDeck', FX0, FX1, FY0, FY1, FZ - 0.14, FZ, m_deck, tile=1.4)
for i, (px, py) in enumerate([(FX0 + 0.3, FY0 + 0.3), (FX1 - 0.3, FY0 + 0.3), (FX0 + 0.3, FY1 - 0.3), (FX1 - 0.3, FY1 - 0.3), ((FX0 + FX1) / 2, FY0 + 0.3), ((FX0 + FX1) / 2, FY1 - 0.3)]):
    cylinder('ClimbPost_%d' % i, px, py, 0.0, FZ + 0.55, 0.17, 0.15, m_dark, seg=10, tile=0.8)
# diagonal log + horizontal logs / branch on the frame
for i, (ax, ay, bx, by, az, bz, rr) in enumerate([(9.2, 2.0, 12.0, 3.2, 0.1, 2.6, 0.16), (10.5, 4.0, 19.0, 4.2, 1.5, 1.5, 0.14), (15.0, 6.0, 21.5, 6.8, 2.7, 2.7, 0.13), (12.5, 8.5, 14.5, 11.0, 2.7, 2.7, 0.13), (16.0, 9.5, 17.5, 11.5, 3.0, 3.0, 0.12)]):
    v = Vector((bx - ax, by - ay, bz - az)); ln = v.length; mid = Vector(((ax + bx) / 2, (ay + by) / 2, (az + bz) / 2))
    ob = cylinder('ClimbLog_%d' % i, 0, 0, -ln * 0.5, ln * 0.5, rr, rr * 0.88, m_dark, seg=10, tile=0.9)
    q = Vector((0, 0, 1)).rotation_difference(v.normalized())
    ob.matrix_world = Matrix.Translation(mid) @ q.to_matrix().to_4x4()
# low feeding logs / seesaw logs on the ground
for i, (ax, ay, bx, by, z, rr) in enumerate([(-22.0, 4.0, -15.0, 6.2, 0.32, 0.22), (-18.0, 14.0, -12.0, 13.0, 0.28, 0.20), (6.0, 14.5, 12.0, 13.6, 0.30, 0.20), (20.0, 14.5, 25.0, 16.5, 0.30, 0.20)]):
    v = Vector((bx - ax, by - ay, 0)); ln = v.length; mid = Vector(((ax + bx) / 2, (ay + by) / 2, z))
    ob = cylinder('GroundLog_%d' % i, 0, 0, -ln * 0.5, ln * 0.5, rr, rr * 0.9, m_dark, seg=12, tile=0.9)
    q = Vector((0, 0, 1)).rotation_difference(v.normalized())
    ob.matrix_world = Matrix.Translation(mid) @ q.to_matrix().to_4x4()

# ---- pandas (slightly game-scaled adults ~1.8-1.95 m for readability in landmark view) --------
# 1) adult sitting / eating bamboo on the platform, facing camera-left
place_center(PANDA, -3.2, 4.4, z=PZ, target_h=2.15, rotz=-18, name='Panda_Platform_Adult')
# bamboo bundle next to it (thin stalks leaning on its paws)
for i, (dx, dy, tilt) in enumerate([(0.46, -0.46, 16), (0.70, -0.38, 24), (0.28, -0.55, 8)]):
    cylinder('FeedBamboo_%d' % i, -3.2 + dx, 4.4 + dy, PZ + 0.05, PZ + 1.85, 0.04, 0.025, simple_mat('Mat_Culm', (0.34, 0.42, 0.14), rough=0.6), seg=6, tile=0.5, rotx=tilt)
    leaf_spray('FeedLeaves_%d' % i, -3.2 + dx * 1.5, 4.4 + dy * 1.5, PZ + 1.0, PZ + 1.9, n=18, spread=0.42, size=0.46, seed=30 + i, leaf_mat=m_bamboo_leaf)
# 2) cub sitting on the platform beside the adult
place_center(CUB, -6.6, 3.7, z=PZ, target_h=1.24, rotz=28, name='Panda_Platform_Cub')
# 3) adult on the ground right behind the viewing rail (front focal point)
place_center(PANDA, 1.9, -3.2, z=0.03, target_h=2.12, rotz=-26, name='Panda_Front_Adult')
for i, (dx, dy, tilt) in enumerate([(0.52, -0.52, 14), (0.76, -0.42, 22)]):
    cylinder('FrontBamboo_%d' % i, 1.9 + dx, -3.2 + dy, 0.05, 1.85, 0.042, 0.026, simple_mat('Mat_Culm', (0.34, 0.42, 0.14), rough=0.6), seg=6, tile=0.5, rotx=tilt)
    leaf_spray('FrontLeaves_%d' % i, 1.9 + dx * 1.6, -3.2 + dy * 1.6, 1.05, 1.95, n=20, spread=0.46, size=0.48, seed=40 + i, leaf_mat=m_bamboo_leaf)
# 4) adult in the grass among bamboo (right-centre), facing the boardwalk
place_center(PANDA, 8.0, 13.0, z=0.02, target_h=2.06, rotz=-52, name='Panda_Lawn_Adult')
# 5) adult on top of the climbing frame
place_center(PANDA, 14.8, 6.4, z=FZ, target_h=2.02, rotz=14, name='Panda_ClimbFrame_Adult')
# 6) adult far left near the bamboo grove
place_center(PANDA, -19.2, 11.4, z=0.02, target_h=2.08, rotz=38, name='Panda_Bamboo_Adult')
# 7) red panda on a log at the left corner (小熊猫馆)
place_center(REDP, -23.4, 7.2, z=0.42, target_h=0.98, rotz=-24, name='RedPanda_Log')

# ---- bamboo groves: inside enclosure + dense backdrop + edges ---------------------------------
GROVES = [(-25.5, 2.0, 9.0), (-25.0, 15.5, 10.0), (-21.0, 19.5, 10.5), (-16.0, 9.5, 9.5), (-12.0, 19.0, 10.0), (-6.5, 16.0, 9.0),
          (0.5, 20.0, 10.5), (6.5, 18.0, 9.5), (11.0, 15.5, 10.0), (18.5, 16.0, 10.0), (22.5, 20.5, 10.5), (25.5, 11.0, 9.5),
          (25.0, 1.5, 9.0), (-36.5, 2.0, 9.5), (-37.0, 12.0, 10.5), (-34.0, 22.0, 11.0), (37.5, 2.5, 9.5), (38.0, 13.0, 10.5),
          (34.5, 23.0, 11.0), (-44.0, 26.0, 11.5), (-30.0, 29.0, 11.5), (-12.0, 31.0, 12.0), (4.0, 31.5, 12.0), (20.0, 31.0, 12.0),
          (34.0, 30.0, 11.5), (46.0, 24.0, 11.0), (-47.0, 12.0, 10.0), (48.5, 12.5, 10.0), (-48.0, -6.0, 9.0), (48.5, -5.0, 9.0)]
for i, (bx, by, bh) in enumerate(GROVES):
    place_center(BAMBOO, bx, by, z=0.0, target_h=bh, rotz=(i * 37) % 360, name='Bamboo_%02d' % i)
    leaf_spray('BambooLeaves_%02d' % i, bx, by, bh * 0.30, bh * 1.02, n=96, spread=1.75 + 0.12 * bh, size=0.95, seed=100 + i, leaf_mat=m_bamboo_leaf)
# two weeping willows framing the boardwalk ends
for i, (wx, wy, wh) in enumerate([(-37.5, -13.6, 6.2), (38.5, -14.2, 6.0)]):
    place_center(WILLOW, wx, wy, z=0.0, target_h=wh, rotz=20 * i, name='Willow_%d' % i)
# scattered young culms near the enclosure corners
for i, (sx, sy, sh) in enumerate([(-28.8, -8.2, 3.6), (-29.2, -6.8, 4.2), (29.0, -8.5, 3.8), (29.3, -7.0, 4.4), (8.8, -9.4, 3.2), (-9.4, -9.5, 3.4)]):
    place_center(STALKS, sx, sy, z=0.0, target_h=sh, rotz=20 * i, name='Culm_%d' % i)

# ---- path-side props: shelter pavilion, benches, cart, planters, lamps, lanterns --------------
# garden pavilion rest shelter at right-front
c = clone(PAV, 0, 0, 0, target_h=5.4, name='RestPavilion')
mn, mx = objs_bbox([c])
c.matrix_world = Matrix.Translation((40.0 - (mn.x + mx.x) * 0.5, -30.5 - (mn.y + mx.y) * 0.5, 0.05 - mn.z)) @ c.matrix_world
# bamboo hut (科普竹屋) at left-front
c = clone(HUT, 0, 0, 0, target_h=4.2, name='BambooHut_Info')
mn, mx = objs_bbox([c])
c.matrix_world = Matrix.Translation((-40.0 - (mn.x + mx.x) * 0.5, -30.0 - (mn.y + mx.y) * 0.5, 0.05 - mn.z)) @ c.matrix_world

for i, (bx, by, rz) in enumerate([(-8.5, -17.0, 180), (12.0, -17.0, 180), (-25.0, -18.2, 180), (28.5, -18.4, 180)]):
    place_center(BENCH, bx, by, z=0.03, target_w=1.85, rotz=rz, name='Bench_%d' % i)
place_center(CART, 27.5, -25.5, z=0.03, target_h=2.1, rotz=-12, name='SnackCart')
sign('pd_center', 27.5, -26.55, 2.72, 2.0, emission=2.1, name='CartSign_Tea')
place_center(UMBRELLA, 32.5, -27.8, z=0.03, target_h=2.55, name='Umbrella_a')
place_center(UMBRELLA, 23.5, -28.5, z=0.03, target_h=2.55, name='Umbrella_b')
for i, (px, py) in enumerate([(-30.5, -21.0), (-9.5, -21.2), (8.0, -21.2), (38.5, -22.0), (-38.0, -22.5), (0.5, -39.0), (-30.0, -39.0), (31.0, -39.0)]):
    place_center(PLANTER, px, py, z=0.03, target_h=1.15, name='Planter_%d' % i)
for i, (px, py, th) in enumerate([(-22.0, -26.0, 1.5), (-11.0, -26.0, 1.5), (6.0, -36.0, 1.5), (30.0, -36.5, 1.5)]):
    place_center(BALLTREE, px, py, z=0.03, target_h=th, name='Topiary_%d' % i)
for i, (px, py) in enumerate([(-28.0, -23.0), (2.5, -23.0), (24.5, -20.5), (-38.5, -26.0), (37.0, -34.0), (-14.0, -34.5)]):
    place_center(LAMP, px, py, z=0.03, target_h=5.2, rotz=0, name='Lamp_%d' % i)
for i, (px, py, th) in enumerate([(-6.0, -22.4, 2.3), (6.2, -22.4, 2.3), (34.0, -28.4, 2.2)]):
    place_center(STONELANTERN, px, py, z=0.03, target_h=th, name='StoneLantern_%d' % i)

# ---- lanterns / light strings / path lights ---------------------------------------------------
for i, lx in enumerate([-21.5, -18.6, -15.8, -13.0, 14.2, 16.6, 18.8, 21.0]):
    lantern(lx, -23.25, 3.95, r=0.22, name='EaveLantern_%d' % i)
for i, lx in enumerate([14.2, 15.8, 17.5, 19.2, 20.8]):
    lantern(lx, -22.78, 4.6 + 0.22 * math.cos((lx - 17.5) * 1.3), r=0.23, name='GateLantern_%d' % i)
for i, (lx, ly, lz) in enumerate([(-33.2, -21.2, 3.2), (-41.0, -26.6, 3.0), (39.2, -26.6, 3.4), (42.2, -26.6, 3.4)]):
    lantern(lx, ly, lz, r=0.28, name='FeatureLantern_%d' % i)
for i, (xa, xb) in enumerate([(-23.0, -11.0), (-11.0, 1.0), (1.0, 11.5), (11.5, 23.0), (24.0, 33.0)]):
    string_lights('PlazaString_%d' % i, (xa, -14.5, 4.4), (xb, -14.2, 4.2), n=12, sag=0.85, color=(1.0, 0.70, 0.36), strength=8.0, r=0.055, wire=True)
# warm step/path lights on the boardwalk (small emissive strips under the handrail + at deck edge)
for i in range(14):
    x = -32.0 + i * 4.8
    if -4.5 < x < 4.5:
        continue
    box('DeckGlow_%d' % i, x - 0.7, x + 0.7, -19.16, -19.10, 0.34, 0.40, m_warm)
# uplights on the big bamboo clusters behind the enclosure
for i, (ux, uy) in enumerate([(-22.0, 19.6), (-6.0, 21.5), (10.5, 20.5), (24.0, 21.0), (-35.0, 12.5), (36.0, 13.0)]):
    box('BambooUplight_%d' % i, ux - 0.35, ux + 0.35, uy - 0.2, uy + 0.2, 0.0, 0.16, m_warm)

finish(SLUG)
