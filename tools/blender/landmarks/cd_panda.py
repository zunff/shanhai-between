# -*- coding: utf-8 -*-
"""cd_panda.glb (round 2) — 成都大熊猫繁育研究基地 hero: dense bamboo grove + timber climbing platform + aged pandas.
Round-2 changes: veterans are aged/tinted (cream, rough, no glossy toy look); 3 hero pandas close to the camera on the
timber platform (adult eating bamboo + cub + one on the raised frame), extra pandas tucked behind bamboo; bamboo density
roughly x2.5 with leaf sprays; big camphor/willow canopies, shrubs, ferns, mossy rocks, fallen logs; wet-earth/moss floor.
Run: blender -b --factory-startup -P tools/blender/landmarks/cd_panda.py
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cd_common import *

reset()
SLUG = 'cd_panda'

# ---- materials: mossy earth, weathered timber, aged stone ------------------------------------
m_ground = tex_mat('Mat_MossEarth', 'brown_mud_leaves_01', tint=(0.56, 0.62, 0.42), normal_strength=1.0)
m_moss = simple_mat('Mat_Moss', (0.030, 0.050, 0.021), rough=0.95)
m_stone = tex_mat('Mat_PlazaStone', 'stone_tiles_02', tint=(0.72, 0.70, 0.66))
m_deck = tex_mat('Mat_OldDeck', 'wood_floor_deck', tint=(0.62, 0.55, 0.46), normal_strength=1.3)
m_dark = tex_mat('Mat_AgedLog', 'dark_wood', tint=(0.62, 0.52, 0.42))
m_bark = tex_mat('Mat_FallenLog', 'dark_wooden_planks', tint=(0.50, 0.42, 0.33))
m_stone_g = tex_mat('Mat_SteleStone', 'stone_tiles_02', tint=(0.78, 0.77, 0.73))
m_stone_d = simple_mat('Mat_StoneDark', (0.13, 0.13, 0.12), rough=0.86)
m_warm = glow_mat('Mat_WarmStrip', (1.0, 0.62, 0.30), 6.0)
m_bamboo_leaf = simple_mat('Mat_BambooLeaf', (0.040, 0.098, 0.026), rough=0.58)
m_fern = simple_mat('Mat_FernLeaf', (0.038, 0.092, 0.024), rough=0.62)

# ---- terrain: mossy earth bowl, stone entry plaza, timber boardwalk --------------------------
plane('Ground_Forest', -54, 54, -42, 46, -0.02, m_ground, tile=3.6)
# mossy earthen ground only (no flat lawn): the brown_mud_leaves_01 PBR with moss-green tint covers the enclosure
for i, (mx_, my_, mrx, mry) in enumerate([(-8.0, 1.5, 1.9, 1.0), (-1.0, 10.5, 2.6, 1.4), (8.5, 6.0, 2.2, 1.2), (-12.0, 8.0, 2.4, 1.3), (11.5, 12.5, 2.6, 1.5),
                                          (-1.5, 17.0, 3.0, 1.6), (-17.5, 2.0, 2.2, 1.2), (16.0, 1.5, 2.4, 1.2), (3.0, 3.5, 1.8, 1.0)]):
    verts = [(mx_, my_, 0.006)]; uvs = [(mx_ / 2.0, my_ / 2.0)]; faces = []
    for k in range(20):
        a = 2 * math.pi * k / 20; kk = 0.82 + 0.30 * ((k * 7 + i * 3) % 5) / 5.0
        x, y = mx_ + mrx * kk * math.cos(a), my_ + mry * kk * math.sin(a)
        verts.append((x, y, 0.006)); uvs.append((x / 2.0, y / 2.0))
    faces = [(0, 1 + k, 1 + (k + 1) % 20) for k in range(20)]
    add_mesh('MossPatch_%d' % i, verts, faces, m_moss, uv=uvs)
plane('Entrance_Plaza', -29, 29, -40, -19.4, 0.035, m_stone, tile=2.2)
box('Boardwalk', -32, 32, -19.2, -10.6, 0.0, 0.26, m_deck, tile=1.5)
box('Boardwalk_Edge', -32, 32, -19.32, -19.2, 0.0, 0.31, m_dark, tile=1.2)
box('Step_L', -32, -4.2, -19.75, -19.2, 0.0, 0.13, m_deck, tile=1.4)
box('Step_R', 4.2, 32, -19.75, -19.2, 0.0, 0.13, m_deck, tile=1.4)
# old timber railing along the boardwalk
for x in [(-32 + i * 2.65) for i in range(12)] + [(4.3 + i * 2.65) for i in range(11)]:
    if x > 32:
        continue
    box('RailPost_%d' % int(x * 10), x - 0.075, x + 0.075, -19.62, -19.48, 0.26, 1.26, m_dark, tile=0.8)
for x0, x1 in [(-32, -4.0), (4.0, 32)]:
    box('RailTop_%d' % int(x0), x0, x1, -19.60, -19.50, 1.15, 1.25, m_dark, tile=1.1)
    box('RailMid_%d' % int(x0), x0, x1, -19.59, -19.51, 0.68, 0.75, m_dark, tile=1.1)
for sx in (-32.1, 32.0):
    box('SideRail_%d' % int(sx), sx, sx + 0.1, -19.3, -10.6, 1.15, 1.25, m_dark, tile=1.1)
    for yy in (-16.0, -13.2, -10.8):
        box('SideRailPost_%d_%d' % (int(sx), int(yy * 10)), sx - 0.02, sx + 0.12, yy - 0.06, yy + 0.06, 0.26, 1.27, m_dark, tile=0.8)

# ---- assets -----------------------------------------------------------------------------------
PANDA = A('giant-panda'); CUB = A('giant-panda-cub'); REDP = A('red-panda')
BAMBOO = A('bamboo-grove-cluster'); STALKS = A('green-bamboo-stalks'); FENCE = A('bamboo-fence-panel')
HUT = A('bamboo-hut'); PAIFANG = A('chinese-paifang-archway'); B2 = A('B2_FishingShed', decimate=0.14)
BENCH = A('wooden-park-bench'); CART = A('street-food-cart'); UMBRELLA = A('patio-umbrella'); PAV = A('chinese-garden-pavilion')
PLANTER = A('concrete-street-planter'); BALLTREE = A('topiary-ball-tree-planter'); LAMP = A('modern-led-street-light')
STONELANTERN = A('stone-pagoda-lantern')
CAMPHOR = A('camphor'); WILLOW = A('willow'); SHRUB = A('shrub'); ROCK = A('rock'); REEDS = A('reeds'); FLOWERS = A('flowers'); BAMBOO_V = A('bamboo')
# age the pandas: cream/grey-yellow fur, matte (no glossy toy highlight)
tint_asset(PANDA, (0.80, 0.74, 0.60)); roughen_asset(PANDA, 0.72, 0.22)
tint_asset(CUB, (0.80, 0.74, 0.60)); roughen_asset(CUB, 0.72, 0.22)
tint_asset(REDP, (0.84, 0.70, 0.52)); roughen_asset(REDP, 0.72, 0.22)
tint_asset(BAMBOO, (0.14, 0.21, 0.10)); tint_asset(STALKS, (0.15, 0.22, 0.11)); tint_asset(FENCE, (0.72, 0.62, 0.42))
tint_asset(CAMPHOR, (0.70, 0.82, 0.64)); tint_asset(WILLOW, (0.76, 0.88, 0.68)); tint_asset(SHRUB, (0.66, 0.80, 0.58)); tint_asset(REEDS, (0.60, 0.72, 0.46))
tint_asset(BAMBOO_V, (0.26, 0.38, 0.18))
tint_asset(B2, (0.76, 0.66, 0.54))
roughen_asset(B2, 0.8, 0.2)


def pf(asset, x, front_y, z=0.05, target_h=None, target_w=None, sz_mul=1.0, name=None):
    s = target_h / asset.h if target_h is not None else target_w / asset.w
    c = clone(asset, 0, 0, 0, sx=s, sy=s, sz=s * sz_mul, name=name)
    mn, mx = objs_bbox([c])
    c.matrix_world = Matrix.Translation((x - (mn.x + mx.x) * 0.5, front_y - mn.y, z - mn.z)) @ c.matrix_world
    return c


def band_sign(key, x, y, z, w, emission=2.0, name=None):
    w2, h2 = sign_size(key, w)
    return sign_box(name or ('Sign_' + key), key, x, y, z, w2, h2, depth=0.10, rotz=0.0, emission=emission)


# ---- visitor centre (aged B2 timber shed) + entrance paifang + stele + guide board -----------
pf(B2, -16.0, -23.4, z=0.06, target_w=11.0, name='VisitorCentre_B2')
band_sign('pd_center', -16.0, -23.47, 3.05, 3.1, emission=2.3, name='Sign_VisitorCentre')
box('VisitorGlow', -18.6, -13.4, -23.53, -23.48, 2.62, 2.70, m_warm)
c = clone(PAIFANG, 0, 0, 0, target_h=7.3, name='EntrancePaifang')
mn, mx = objs_bbox([c])
c.matrix_world = Matrix.Translation((17.0 - (mn.x + mx.x) * 0.5, -23.0 - mn.y, 0.08 - mn.z)) @ c.matrix_world
band_sign('pd_base', 17.0, -23.06, 6.42, 3.9, emission=2.6, name='Sign_Entrance_PandaBase')
# stele 「成都大熊猫繁育研究基地」
box('Stele_Base', 28.0, 38.6, -27.6, -25.8, 0.0, 0.45, m_stone_d, tile=1.2)
box('Stele_Body', 28.6, 38.0, -27.05, -26.45, 0.45, 3.15, m_stone_g, tile=1.6)
box('Stele_Cap', 28.3, 38.3, -27.25, -26.25, 3.15, 3.42, m_stone_d, tile=1.2)
band_sign('pd_stele', 33.3, -27.08, 1.92, 8.3, emission=1.3, name='Sign_Stele')
box('Stele_Plinth', 30.6, 36.0, -28.1, -27.5, 0.0, 0.5, m_stone_d, tile=1.0)
# guide board
for dx in (-0.85, 0.85):
    box('GuidePost_%d' % int(dx * 100), 2.0 + dx - 0.06, 2.0 + dx + 0.06, -32.0, -31.88, 0.0, 2.55, m_dark, tile=0.7)
box('GuideBoard', 0.9, 3.1, -32.06, -31.94, 0.95, 2.55, m_dark, tile=0.8)
band_sign('pd_guide', 2.0, -32.10, 1.72, 1.95, emission=1.3, name='Sign_Guide')
box('GuideGlow', 0.7, 3.3, -32.14, -32.10, 2.58, 2.64, m_warm)
# direction posts
post_sign('pd_villa', 20.0, -19.9, 2.2, 3.0, emission=1.8, name='PostSign_Villa')
post_sign('pd_red', -26.0, -14.2, 2.1, 2.6, emission=1.8, name='PostSign_RedPanda')
post_sign('pd_bamboo', -6.0, -20.6, 1.9, 1.5, emission=1.6, name='PostSign_Bamboo')
post_sign('pd_in', 7.2, -26.0, 2.0, 1.5, emission=1.8, name='PostSign_GateIn')

# ---- panda enclosure front: bamboo fence panels + viewing rail --------------------------------
for side in (-1, 1):
    for i in range(6):
        xx = side * (9.2 + i * 3.1)
        place_center(FENCE, xx, -10.85, z=0.02, target_h=1.9, rotz=0, name='Fence_%d_%d' % (side, i))
for x in (-9.0, -4.2, 4.2, 9.0, 27.0, -27.0):
    cylinder('FencePost_%d' % int(x * 10), x, -10.9, 0.0, 1.55, 0.10, 0.085, m_dark, seg=8, tile=0.8)
box('ViewRail_Top', -9.0, 9.0, -10.93, -10.86, 0.90, 0.98, m_dark, tile=1.2)
box('ViewRail_Mid', -9.0, 9.0, -10.93, -10.86, 0.48, 0.54, m_dark, tile=1.2)
for x in (-7.5, -6.0, -3.0, -1.5, 0.0, 1.5, 3.0, 6.0, 7.5):
    box('ViewBaluster_%d' % int(x * 100), x - 0.035, x + 0.035, -10.93, -10.86, 0.02, 0.94, m_dark, tile=1.0)

# ---- hero timber platform (aged logs + thick deck) with pandas, closer to the boardwalk -------
PX0, PX1, PY0, PY1, PZ = -8.6, 4.8, 0.6, 8.6, 1.02
box('PandaDeck', PX0, PX1, PY0, PY1, PZ - 0.16, PZ, m_deck, tile=1.3)
# thick log edge beams + railing logs along the deck
for yy in (PY0 + 0.14, PY1 - 0.14):
    cylinder('DeckEdgeLog_%d' % int(yy * 10), (PX0 + PX1) * 0.5, yy, 0.0, PZ + 0.16, 0.20, 0.18, m_bark, seg=10, tile=0.9, roty=90, sx=(PX1 - PX0) * 0.5)
for i, (px, py) in enumerate([(PX0 + 0.3, PY0 + 0.3), (PX1 - 0.3, PY0 + 0.3), (PX0 + 0.3, PY1 - 0.3), (PX1 - 0.3, PY1 - 0.3), (-1.8, PY0 + 0.3), (-1.8, PY1 - 0.3), (PX0 + 0.3, 4.6), (PX1 - 0.3, 4.6)]):
    cylinder('DeckPost_%d' % i, px, py, 0.0, PZ + 0.08, 0.19, 0.17, m_bark, seg=10, tile=0.9)
# log ramp on the right side up to the deck
for i in range(5):
    z = 0.16 + i * 0.19
    box('DeckRamp_%d' % i, 4.85, 7.4, 3.2, 5.4, z, z + 0.10, m_deck, tile=1.1)
for i, yy in enumerate([2.4, 5.0]):
    cylinder('RampLog_%d' % i, 6.0, yy, 0.0, 1.08, 0.16, 0.14, m_bark, seg=10, tile=0.9)
# back log fence on the deck edge (3 horizontal logs) for depth
for k, zz in enumerate((1.35, 1.70)):
    cylinder('DeckRailLog_%d' % k, (PX0 + PX1) * 0.5, PY1 + 0.02, zz, zz + 0.14, 0.075, 0.075, m_bark, seg=8, tile=0.8, roty=90, sx=(PX1 - PX0) * 0.48)
for px in (-6.4, -1.8, 2.8):
    cylinder('DeckRailPost_%d' % int(px * 10), px, PY1 + 0.02, PZ, PZ + 1.75, 0.085, 0.075, m_bark, seg=8, tile=0.8)

# raised log climbing frame at right (upper platform 2.0 m)
FX0, FX1, FY0, FY1, FZ = 8.6, 15.8, 2.4, 8.6, 2.0
box('ClimbDeck', FX0, FX1, FY0, FY1, FZ - 0.15, FZ, m_deck, tile=1.3)
for i, (px, py) in enumerate([(FX0 + 0.3, FY0 + 0.3), (FX1 - 0.3, FY0 + 0.3), (FX0 + 0.3, FY1 - 0.3), (FX1 - 0.3, FY1 - 0.3), ((FX0 + FX1) / 2, FY0 + 0.3), ((FX0 + FX1) / 2, FY1 - 0.3)]):
    cylinder('ClimbPost_%d' % i, px, py, 0.0, FZ + 0.6, 0.20, 0.17, m_bark, seg=10, tile=0.9)
for i, (ax, ay, bx, by, az, bz, rr) in enumerate([(7.6, 1.6, 10.2, 2.8, 0.1, 2.5, 0.17), (9.0, 3.6, 17.8, 3.9, 1.4, 1.4, 0.15), (13.2, 5.6, 19.6, 6.4, 2.5, 2.5, 0.14), (10.6, 8.0, 12.4, 10.6, 2.5, 2.5, 0.14), (14.2, 8.8, 15.6, 10.8, 2.8, 2.8, 0.13)]):
    v = Vector((bx - ax, by - ay, bz - az)); ln = v.length; mid = Vector(((ax + bx) / 2, (ay + by) / 2, (az + bz) / 2))
    ob = cylinder('ClimbLog_%d' % i, 0, 0, -ln * 0.5, ln * 0.5, rr, rr * 0.88, m_bark, seg=10, tile=0.9)
    q = Vector((0, 0, 1)).rotation_difference(v.normalized())
    ob.matrix_world = Matrix.Translation(mid) @ q.to_matrix().to_4x4()
# fallen logs / stumps on the ground
for i, (ax, ay, bx, by, z, rr) in enumerate([(-22.0, 3.2, -15.6, 5.2, 0.30, 0.26), (-19.0, 14.5, -13.2, 13.4, 0.28, 0.23), (5.0, 14.8, 11.0, 13.8, 0.30, 0.22), (19.5, 13.0, 25.0, 15.2, 0.28, 0.24), (-25.0, -2.0, -21.5, -5.5, 0.26, 0.22)]):
    v = Vector((bx - ax, by - ay, 0)); ln = v.length; mid = Vector(((ax + bx) / 2, (ay + by) / 2, z))
    ob = cylinder('GroundLog_%d' % i, 0, 0, -ln * 0.5, ln * 0.5, rr, rr * 0.9, m_bark, seg=12, tile=0.9)
    q = Vector((0, 0, 1)).rotation_difference(v.normalized())
    ob.matrix_world = Matrix.Translation(mid) @ q.to_matrix().to_4x4()

# ---- pandas: hero group on the platform + one on the climbing frame + hidden ones -------------
# hero 1: adult sitting & eating bamboo on the platform — profile/back-quarter toward the camera (no cartoon face)
place_center(PANDA, -2.3, 4.25, z=PZ, target_h=2.20, rotz=112, name='Panda_Hero_Platform')
for i, (dx, dy, tilt) in enumerate([(0.95, 0.36, -16), (1.12, 0.50, -24), (0.86, 0.62, -9), (1.20, 0.24, -30)]):
    cylinder('FeedBamboo_%d' % i, -2.3 + dx, 4.25 + dy, PZ + 0.04, PZ + 2.05, 0.040, 0.025, simple_mat('Mat_Culm', (0.26, 0.34, 0.11), rough=0.62), seg=6, tile=0.5, rotx=-12, roty=tilt)
    leaf_spray('FeedLeaves_%d' % i, -2.3 + dx * 1.16, 4.25 + dy * 1.16, PZ + 1.30, PZ + 2.02, n=26, spread=0.34, size=0.26, seed=30 + i, leaf_mat=m_bamboo_leaf)
# hero 2: cub sitting beside the adult, turned away toward the adult
place_center(CUB, -4.75, 3.05, z=PZ, target_h=1.22, rotz=148, name='Panda_Hero_Cub')
# hero 3: adult on the raised climbing frame at right (back/side, partly behind logs)
place_center(PANDA, 12.2, 5.4, z=FZ, target_h=2.08, rotz=68, name='Panda_ClimbFrame')
# tucked-away pandas: one half hidden among bamboo at back-left, one red panda on a log at left
place_center(PANDA, -17.6, 11.8, z=0.02, target_h=2.05, rotz=38, name='Panda_Bamboo_Back')
place_center(PANDA, 5.6, 13.4, z=0.02, target_h=2.02, rotz=-48, name='Panda_Back_Lawn')
place_center(REDP, -22.6, 6.4, z=0.40, target_h=0.98, rotz=-24, name='RedPanda_Log')

# ---- dense bamboo grove: back wall, side belts, framing clumps inside/near the fence ---------
GROVES = [(-25.5, 1.6, 9.4), (-25.0, 15.0, 10.4), (-21.2, 19.5, 10.8), (-16.0, 9.0, 9.8), (-12.4, 18.6, 10.4), (-6.8, 15.6, 9.2),
          (0.2, 19.6, 10.8), (6.4, 17.8, 9.8), (10.6, 15.2, 10.2), (18.8, 15.8, 10.2), (22.6, 20.0, 10.8), (25.6, 10.8, 9.8), (25.2, 1.4, 9.2),
          (-34.5, 2.0, 9.8), (-35.0, 12.0, 10.8), (-33.0, 22.0, 11.2), (35.5, 2.4, 9.8), (36.0, 13.0, 10.8), (33.5, 23.0, 11.2),
          (-43.0, 25.0, 11.6), (-29.0, 27.0, 11.6), (-19.0, 25.0, 11.2), (-10.0, 28.0, 11.8), (0.0, 27.0, 11.4), (10.0, 28.5, 12.0),
          (20.0, 26.0, 11.4), (30.0, 28.0, 11.6), (42.0, 26.0, 11.4), (44.5, 16.0, 10.8), (44.0, 6.0, 10.0), (-44.0, 8.0, 10.0),
          (-38.0, 30.0, 12.0), (-24.0, 32.0, 12.2), (-8.0, 33.0, 12.4), (8.0, 33.5, 12.4), (24.0, 32.0, 12.2), (38.0, 31.0, 12.0),
          (-9.6, 8.2, 8.6), (-11.8, 3.4, 8.2), (7.2, 10.6, 8.8), (16.8, 10.4, 9.2), (-13.4, -4.6, 8.0), (13.8, -4.8, 8.2),
          (-22.0, 22.0, 10.8), (-13.0, 24.5, 11.0), (-3.0, 25.0, 11.2), (7.0, 25.5, 11.0), (16.0, 24.0, 10.8), (26.0, 23.0, 11.0),
          (-28.0, 6.0, 9.6), (-30.0, 14.0, 10.4), (28.5, 6.4, 9.8), (30.5, 14.6, 10.4), (-36.0, -2.0, 9.4), (36.0, -2.4, 9.4), (-13.8, 8.6, 9.4), (18.0, 8.2, 9.0)]
for i, (bx, by, bh) in enumerate(GROVES):
    place_center(BAMBOO, bx, by, z=0.0, target_h=bh, rotz=(i * 37) % 360, name='Bamboo_%02d' % i)
    leaf_spray('BambooLeaves_%02d' % i, bx, by, bh * 0.28, bh * 1.02, n=132, spread=1.9 + 0.085 * bh, size=0.44, seed=100 + i, leaf_mat=m_bamboo_leaf)
# young culms near the fence corners / undergrowth (kept away from the hero camera)
for i, (sx, sy, sh) in enumerate([(-28.8, -8.4, 3.8), (-29.2, -7.0, 4.4), (29.0, -8.6, 4.0), (29.3, -7.2, 4.6), (-16.4, -9.2, 3.6), (16.6, -9.4, 3.8), (-25.4, -3.6, 3.2), (25.6, -3.4, 3.4)]):
    place_center(STALKS, sx, sy, z=0.0, target_h=sh, rotz=20 * i, name='Culm_%d' % i)
# big tree canopies (camphor / willow) behind the bamboo to seal the skyline
LEAF_G = [simple_mat('Mat_LeafDark', (0.032, 0.080, 0.022), rough=0.66), simple_mat('Mat_LeafMid', (0.062, 0.135, 0.032), rough=0.62), simple_mat('Mat_LeafLight', (0.110, 0.205, 0.052), rough=0.58)]
for i, (kind, tx, ty, th) in enumerate([('C', -20.0, 21.0, 14.0), ('C', 20.5, 22.0, 14.5), ('C', 0.0, 30.0, 15.0), ('C', -36.0, 18.0, 13.5), ('C', 36.5, 19.0, 13.8),
                                        ('W', -19.5, 8.0, 7.6), ('W', 20.0, 9.4, 7.4), ('C', -30.0, -12.0, 12.0), ('C', 31.0, -11.0, 12.2)]):
    canopy_tree('CanopyTree_%d' % i, tx, ty, h=th, spread=th * (0.42 if kind == 'C' else 0.52), seed=71 + i * 7, mats=LEAF_G, n=260, leaf_size=0.72)

# ---- undergrowth: shrubs, ferns, mossy rocks, reeds, flowers -----------------------------------
def fern(name, x, y, n=26, spread=0.75, size=0.72, seed=1, z0=0.04, z1=0.42):
    leaf_spray(name, x, y, z0, z1, n=n, spread=spread, size=size, seed=seed, leaf_mat=m_fern)


FERNS = [(-9.5, -8.8), (-11.6, -2.2), (9.8, -8.6), (11.8, -1.6), (8.6, 9.8), (-10.6, 9.6), (-15.5, -6.2), (14.5, -6.4), (-6.2, 10.2), (4.8, 10.4),
         (-18.8, 1.0), (19.0, 1.2), (-17.0, 16.5), (16.2, 16.8), (-24.5, 8.8), (24.0, 8.2), (0.5, 13.2), (-12.6, 9.0), (13.6, 9.2), (22.6, 17.0),
         (-5.9, -0.3), (-0.4, -0.5), (-6.8, 0.5), (-0.2, 0.6), (-7.6, 1.2), (0.9, 1.0)]
for i, (fx, fy) in enumerate(FERNS):
    fern('Fern_%02d' % i, fx, fy, n=28, spread=0.78 + 0.12 * (i % 3), size=0.78, seed=400 + i)
for i, (sx_, sy_, sh) in enumerate([(-19.0, -6.0, 1.2), (19.6, -5.2, 1.3), (-27.5, 3.8, 1.2), (27.0, 4.6, 1.25), (-14.0, 17.5, 1.35), (14.2, 17.8, 1.3),
                                    (-22.0, 15.5, 1.15), (22.4, 15.0, 1.2), (-6.8, -8.2, 0.95), (6.8, -8.4, 1.0), (-4.8, 12.2, 1.2), (4.4, 12.0, 1.15)]):
    place_center(SHRUB, sx_, sy_, z=0.0, target_h=sh, rotz=35 * i, name='Shrub_%02d' % i)
for i, (rx, ry, rh) in enumerate([(-21.5, 10.2, 0.75), (-13.5, 12.2, 0.55), (9.6, 11.8, 0.62), (17.2, 11.0, 0.78), (23.0, 4.4, 0.66), (-24.5, 1.0, 0.70),
                                  (-18.2, -3.2, 0.62), (19.4, -2.4, 0.58), (-11.0, 14.8, 0.52), (13.2, 13.8, 0.6), (-6.5, 0.7, 0.34), (-0.9, 0.9, 0.28), (-7.9, 2.3, 0.42), (0.6, 2.0, 0.36)]):
    place_center(ROCK, rx, ry, z=0.02, target_h=rh, rotz=i * 53, name='MossRock_%02d' % i)
for i, (rx, ry, rh) in enumerate([(-15.8, 7.6, 0.7), (16.0, 7.8, 0.74), (-8.2, 11.4, 0.52), (8.4, 12.0, 0.55)]):
    place_center(REEDS, rx, ry, z=0.0, target_h=rh, rotz=20 * i, name='Reed_%d' % i)
for i, (fx, fy) in enumerate([(-19.0, 6.0), (18.6, 6.4), (-13.0, 16.0), (13.4, 16.4), (-27.0, 11.0), (26.6, 12.0)]):
    place_center(FLOWERS, fx, fy, z=0.02, target_h=0.40, rotz=i * 40, name='Flowers_%d' % i)

# ---- front-of-house props (visitor centre, plaza, pavilion, boardwalk) -----------------------
c = clone(PAV, 0, 0, 0, target_h=5.4, name='RestPavilion')
mn, mx = objs_bbox([c])
c.matrix_world = Matrix.Translation((40.0 - (mn.x + mx.x) * 0.5, -30.5 - (mn.y + mx.y) * 0.5, 0.05 - mn.z)) @ c.matrix_world
c = clone(HUT, 0, 0, 0, target_h=4.2, name='BambooHut_Info')
mn, mx = objs_bbox([c])
c.matrix_world = Matrix.Translation((-39.5 - (mn.x + mx.x) * 0.5, -30.5 - (mn.y + mx.y) * 0.5, 0.05 - mn.z)) @ c.matrix_world
tint_asset(HUT, (0.80, 0.70, 0.56))
for i, (bx, by, rz) in enumerate([(-8.5, -17.1, 180), (11.5, -17.1, 180), (-24.5, -18.3, 180), (28.5, -18.5, 180)]):
    place_center(BENCH, bx, by, z=0.03, target_w=1.85, rotz=rz, name='Bench_%d' % i)
place_center(CART, 27.5, -25.6, z=0.03, target_h=2.1, rotz=-12, name='SnackCart')
band_sign('pd_center', 27.5, -26.6, 2.72, 2.0, emission=2.0, name='CartSign_Tea')
place_center(UMBRELLA, 32.5, -27.8, z=0.03, target_h=2.55, name='Umbrella_a')
place_center(UMBRELLA, 23.5, -28.5, z=0.03, target_h=2.55, name='Umbrella_b')
for i, (px, py) in enumerate([(-30.0, -20.6), (-9.5, -21.2), (8.0, -21.2), (38.5, -22.0), (-37.0, -22.5), (0.5, -38.6), (-28.5, -38.6), (30.5, -38.6)]):
    place_center(PLANTER, px, py, z=0.03, target_h=1.15, name='Planter_%d' % i)
for i, (px, py, th) in enumerate([(-21.0, -26.0, 1.5), (-10.5, -26.0, 1.5), (6.0, -35.6, 1.5), (30.0, -36.2, 1.5)]):
    place_center(BALLTREE, px, py, z=0.03, target_h=th, name='Topiary_%d' % i)
for i, (px, py) in enumerate([(-27.5, -22.6), (2.5, -22.8), (24.5, -20.6), (-38.5, -25.5), (37.0, -33.6), (-14.0, -34.2)]):
    place_center(LAMP, px, py, z=0.03, target_h=5.2, rotz=0, name='Lamp_%d' % i)
for i, (px, py, th) in enumerate([(-5.8, -22.4, 2.3), (6.4, -22.4, 2.3), (34.2, -28.4, 2.2)]):
    place_center(STONELANTERN, px, py, z=0.03, target_h=th, name='StoneLantern_%d' % i)

# ---- lanterns & light strings (warm; fewer, warmer, no neon) ---------------------------------
for i, lx in enumerate([-20.5, -17.6, -14.8, -12.4, 12.8, 15.4, 18.0, 20.4]):
    lantern(lx, -23.45, 3.95, r=0.22, name='EaveLantern_%d' % i)
for i, lx in enumerate([13.2, 15.0, 17.0, 19.0, 20.8]):
    lantern(lx, -22.98, 4.55 + 0.2 * math.cos((lx - 17.0) * 1.3), r=0.24, name='GateLantern_%d' % i)
for i, (lx, ly, lz) in enumerate([(-32.4, -21.2, 3.2), (-40.6, -27.0, 3.0), (39.2, -26.6, 3.4), (42.2, -26.6, 3.4)]):
    lantern(lx, ly, lz, r=0.28, name='FeatureLantern_%d' % i)
for i, (xa, xb) in enumerate([(-23.0, -11.0), (-11.0, 1.0), (1.0, 11.5), (11.5, 23.0), (24.0, 33.0)]):
    string_lights('PlazaString_%d' % i, (xa, -14.6, 4.4), (xb, -14.3, 4.2), n=12, sag=0.85, color=(1.0, 0.70, 0.36), strength=8.0, r=0.055, wire=True)
# deck step lights (subtle warm strips) + ground uplights under the big bamboo / trees
for i in range(15):
    x = -31.0 + i * 4.4
    if -4.6 < x < 4.6:
        continue
    box('DeckGlow_%d' % i, x - 0.65, x + 0.65, -19.36, -19.30, 0.34, 0.40, m_warm)
for i, (ux, uy) in enumerate([(-15.6, 12.6), (-4.8, 15.4), (5.6, 14.4), (15.2, 13.6), (23.4, 12.6), (-23.0, 12.0), (-31.0, 16.0), (31.4, 16.4)]):
    sphere('GroveUplight_%d' % i, ux, uy, 0.14, 0.10, glow_mat('Mat_GroveWarm', (1.0, 0.66, 0.34), 6.0), seg=8, rings=5)

finish(SLUG)
