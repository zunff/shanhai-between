# -*- coding: utf-8 -*-
"""cd_dufu.glb (round 2) — 杜甫草堂 / 浣花溪: stream-side thatched cottage group (aged thatch, warm interiors, lanterns),
arching stone bridge + wooden bridge over a mossy creek, 少陵草堂 thatched stele pavilion, red wall with moon-gate 花径,
柴门 + bamboo fence, garden pavilion with tea set, and a dense green surround: big willow/camphor canopies, 24 bamboo
groves with leaf sprays, ferns, shrubs, mossy rocks, reeds, flowers; mossy earth instead of lawn. Close reference view.
Run: blender -b --factory-startup -P tools/blender/landmarks/cd_dufu.py
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cd_common import *

reset()
SLUG = 'cd_dufu'
rng = random.Random(202)

m_earth = tex_mat('Mat_MossEarth', 'brown_mud_leaves_01', tint=(0.46, 0.54, 0.32), normal_strength=1.1)
m_moss = simple_mat('Mat_Moss', (0.030, 0.052, 0.021), rough=0.95)
m_path = tex_mat('Mat_GardenPath', 'stone_tiles_02', tint=(0.60, 0.58, 0.52))
m_stone = tex_mat('Mat_OldStone', 'stone_tiles_02', tint=(0.66, 0.65, 0.60))
m_stone_d = simple_mat('Mat_DarkStone', (0.12, 0.12, 0.11), rough=0.86)
m_redwall = tex_mat('Mat_RedWall', 'red_plaster_weathered', tint=(1.95, 1.30, 1.10))
m_tile = tex_mat('Mat_GreyTile', 'grey_roof_tiles', tint=(0.66, 0.67, 0.68))
m_thatch = tex_mat('Mat_AgedThatch', 'thatch_roof_angled', tint=(0.66, 0.54, 0.36), normal_strength=1.3)
m_dark = tex_mat('Mat_DarkTimber', 'dark_wood', tint=(0.60, 0.50, 0.38))
m_bark = tex_mat('Mat_LogBark', 'dark_wooden_planks', tint=(0.48, 0.40, 0.31))
m_bamboo_leaf = simple_mat('Mat_BambooLeaf', (0.060, 0.140, 0.034), rough=0.58)
m_fern = simple_mat('Mat_FernLeaf', (0.050, 0.122, 0.032), rough=0.62)
m_porcelain = simple_mat('Mat_Porcelain', (0.84, 0.84, 0.80), rough=0.18)
m_clay = simple_mat('Mat_ClayBrown', (0.18, 0.08, 0.045), rough=0.36)
m_win = glow_mat('Mat_WarmInterior', (1.0, 0.66, 0.32), 3.4)
m_warm = glow_mat('Mat_WarmStrip', (1.0, 0.62, 0.28), 3.6)
m_leafdark = simple_mat('Mat_MoonGateLeaf', (0.016, 0.036, 0.012), rough=0.8)

# ---- ground, moss blobs, garden path, stream ---------------------------------------------------
CREEK_Y0, CREEK_Y1 = -16.0, -5.6
# ground is split around the creek so the water surface is actually visible (no plane covering it)
for nm, x0, x1, y0, y1, z, mt in [('Ground_Garden_S', -37, 37, -27, CREEK_Y0, -0.02, m_earth), ('Ground_Garden_N', -37, 37, CREEK_Y1, 35, -0.02, m_earth),
                                  ('Ground_Garden_W', -37, -34, CREEK_Y0, CREEK_Y1, -0.02, m_earth), ('Ground_Garden_E', 34, 37, CREEK_Y0, CREEK_Y1, -0.02, m_earth),
                                  ('Ground_OuterS', -44, 44, -34, CREEK_Y0, -0.03, m_path), ('Ground_OuterN', -44, 44, CREEK_Y1, 42, -0.03, m_path),
                                  ('Ground_OuterW', -44, -37, CREEK_Y0, CREEK_Y1, -0.03, m_path), ('Ground_OuterE', 37, 44, CREEK_Y0, CREEK_Y1, -0.03, m_path)]:
    plane(nm, x0, x1, y0, y1, z, mt, tile=3.2 if mt is m_earth else 4.0)


def blob(name, cx, cy, rx, ry, z, mat, tile=2.0, n=22, seed=1):
    r = random.Random(seed); verts = [(cx, cy, z)]; uv = [(cx / tile, cy / tile)]; faces = []
    for i in range(n):
        a = 2 * math.pi * i / n; k = 0.82 + 0.32 * r.random()
        x, y = cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)
        verts.append((x, y, z)); uv.append((x / tile, y / tile))
    for i in range(n):
        faces.append((0, 1 + i, 1 + (i + 1) % n))
    return add_mesh(name, verts, faces, mat, uv=uv)


for i, (cx, cy, rx, ry) in enumerate([(-11, -3.0, 2.5, 1.0), (6.5, -2.8, 2.7, 1.1), (-19, 4.0, 2.5, 1.9), (14.5, 3.5, 2.3, 1.6), (-6.5, 6.5, 2.7, 1.6),
                                      (4.0, 8.5, 2.8, 1.7), (-23, 12.0, 2.5, 1.9), (21, 12.0, 2.7, 2.0), (12, 16.5, 3.1, 2.0), (-12, 17.5, 3.1, 2.1),
                                      (-29, -2.0, 2.3, 1.9), (28, 1.0, 2.3, 2.0), (0.0, 20.0, 3.9, 2.1), (-16, 23.0, 3.5, 1.9), (15, 23.5, 3.5, 1.9)]):
    blob('MossPatch_%02d' % i, cx, cy, rx, ry, 0.005 + 0.001 * i, m_moss, tile=2.0, seed=30 + i)
# stone path from bridge to the cottage door
plane('Path_Main', -2.0, 2.0, -5.5, 4.0, 0.022, m_path, tile=1.6)
plane('Path_Near', -3.2, 1.0, -18.0, -15.8, 0.022, m_path, tile=1.6)
plane('Path_East', 1.8, 12.0, 1.2, 2.4, 0.021, m_path, tile=1.6)
plane('Path_West', -13.0, -2.0, 0.0, 1.4, 0.021, m_path, tile=1.6)

# 浣花溪 creek with dark reflective water
water_plane('Huanhua_Creek', -34, 34, CREEK_Y0, CREEK_Y1, -0.02, color=(0.010, 0.034, 0.026), rough=0.032)
box('Creek_Bed', -34, 34, CREEK_Y0, CREEK_Y1, -0.42, -0.36, simple_mat('Mat_CreekBed', (0.025, 0.03, 0.022), rough=0.9), tile=2.0)

# ---- assets ------------------------------------------------------------------------------------
JHOUSE = A('japanese-tea-house'); HUT = A('bamboo-hut'); REDP = A('red-panda')
PAV = A('chinese-garden-pavilion'); GATE = A('wooden-garden-gate'); FENCE = A('bamboo-fence-panel')
STONEL = A('stone-pagoda-lantern'); TEA_TABLE = A('chinese-tea-table'); STOOL = A('chinese-wooden-stool'); ARMCHAIR = A('chinese-wooden-armchair')
BENCH = A('wooden-park-bench'); EVER = A('potted-chinese-evergreen'); BALL = A('topiary-ball-tree-planter')
BAMBOO = A('bamboo-grove-cluster'); STALKS = A('green-bamboo-stalks')
SHRUB = A('shrub'); ROCK = A('rock'); REEDS = A('reeds'); FLOWERS = A('flowers')
WGB = A('wooden-garden-bridge')
tint_asset(JHOUSE, (0.74, 0.63, 0.47)); roughen_asset(JHOUSE, 0.86, 0.12)
tint_asset(HUT, (0.72, 0.61, 0.44)); roughen_asset(HUT, 0.86, 0.12)
tint_asset(BAMBOO, (0.22, 0.33, 0.15)); tint_asset(STALKS, (0.23, 0.34, 0.16)); tint_asset(FENCE, (0.72, 0.64, 0.46))
tint_asset(SHRUB, (0.66, 0.80, 0.56)); tint_asset(REEDS, (0.60, 0.72, 0.46)); tint_asset(PAV, (0.84, 0.78, 0.64)); tint_asset(GATE, (0.86, 0.76, 0.60))


def pf(asset, x, front_y, z=0.03, target_h=None, target_w=None, sz_mul=1.0, name=None):
    s = (target_h / asset.h) if target_h is not None else (target_w / asset.w)
    c = clone(asset, 0, 0, 0, sx=s, sy=s, sz=s * sz_mul, name=name)
    mn, mx = objs_bbox([c])
    c.matrix_world = Matrix.Translation((x - (mn.x + mx.x) * 0.5, front_y - mn.y, z - mn.z)) @ c.matrix_world
    return c


def ssign(key, x, y, z, w, emission=2.3, rotz=0.0, name=None, depth=0.10):
    w2, h2 = sign_size(key, w)
    return sign_box(name or ('Sign_' + key), key, x, y, z, w2, h2, depth=depth, rotz=rotz, emission=emission)


# ---- thatched cottage group (main hall + 2 side huts + small rear store) ----------------------
pf(JHOUSE, -1.2, 2.2, z=0.04, target_h=5.0, name='Cottage_MainHall')
pf(HUT, -8.6, 3.2, z=0.04, target_h=4.35, name='Cottage_WestWing')
pf(HUT, 5.9, 1.8, z=0.04, target_h=4.5, name='Cottage_EastWing')
pf(HUT, 10.8, 8.4, z=0.04, target_h=3.3, sz_mul=0.9, name='Cottage_RearStore')
# warm interiors glowing through the doorways / lattice
box('MainHall_WarmDoor', -1.95, -0.35, 2.10, 2.18, 0.55, 2.95, m_win)
box('MainHall_WarmSide', 0.35, 1.35, 2.28, 2.34, 1.25, 2.65, glow_mat('Mat_WarmWindow', (1.0, 0.74, 0.42), 2.6))
box('WestWing_Warm', -9.4, -8.0, 3.14, 3.20, 0.6, 2.7, m_win)
box('EastWing_Warm', 5.1, 6.3, 1.72, 1.78, 0.6, 2.6, m_win)
# timber porch posts + thatch eave strip + lanterns for the main hall
for px in (-4.7, 1.6):
    cylinder('MainPorch_Post_%d' % int(px * 10), px, 1.75, 0.04, 2.95, 0.11, 0.095, m_dark, seg=8, tile=0.9)
    box('MainPorch_Bracket_%d' % int(px * 10), px - 0.32, px + 0.32, 1.68, 1.83, 2.78, 2.92, m_dark, tile=0.8)
box('MainPorch_Eave', -5.2, 2.2, 1.05, 2.35, 2.94, 3.10, m_thatch, tile=1.3)
box('MainPorch_EaveGlow', -4.9, 1.9, 1.09, 1.15, 2.90, 2.96, m_warm)
for i, lx in enumerate((-4.3, -1.15, 1.25)):
    lantern(lx, 1.62, 2.52, r=0.24, name='PorchLantern_%d' % i)
for i, lx in enumerate((-10.4, -6.8)):
    lantern(lx, 2.72, 2.42, r=0.20, name='WestLantern_%d' % i)
for i, lx in enumerate((4.3, 6.6)):
    lantern(lx, 1.32, 2.35, r=0.20, name='EastLantern_%d' % i)
ssign('df_caotang', -1.2, 2.12, 2.92, 3.3, emission=2.6, name='Plaque_Caotang')

# ---- 少陵草堂 thatched stele pavilion (left of the main hall) ---------------------------------
SX, SY = -14.2, 5.6
for dx, dy in ((-1.5, -1.25), (1.5, -1.25), (-1.5, 1.25), (1.5, 1.25)):
    cylinder('StelePav_Post_%d_%d' % (int(dx * 10), int(dy * 10)), SX + dx, SY + dy, 0.06, 2.95, 0.10, 0.09, m_bark, seg=8, tile=0.8)
    box('StelePav_PostBase_%d_%d' % (int(dx * 10), int(dy * 10)), SX + dx - 0.2, SX + dx + 0.2, SY + dy - 0.2, SY + dy + 0.2, 0.02, 0.26, m_stone, tile=0.8)
box('StelePav_BeamF', SX - 1.9, SX + 1.9, SY - 1.33, SY - 1.17, 2.72, 2.96, m_bark, tile=1.0)
box('StelePav_BeamB', SX - 1.9, SX + 1.9, SY + 1.17, SY + 1.33, 2.72, 2.96, m_bark, tile=1.0)
box('StelePav_BeamL', SX - 1.58, SX - 1.42, SY - 1.4, SY + 1.4, 2.72, 2.96, m_bark, tile=1.0)
box('StelePav_BeamR', SX + 1.42, SX + 1.58, SY - 1.4, SY + 1.4, 2.72, 2.96, m_bark, tile=1.0)
# thick hipped thatch roof (4-slope pyramid with overhang) + ridge tuft
rv = [(SX - 2.55, SY - 2.25, 2.90), (SX + 2.55, SY - 2.25, 2.90), (SX + 2.55, SY + 2.25, 2.90), (SX - 2.55, SY + 2.25, 2.90), (SX, SY, 4.55)]
add_mesh('StelePav_ThatchRoof', rv, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], m_thatch, tile=1.6)
add_mesh('StelePav_ThatchRon', [(SX - 2.62, SY - 2.32, 2.84), (SX + 2.62, SY - 2.32, 2.84), (SX + 2.62, SY + 2.32, 2.84), (SX - 2.62, SY + 2.32, 2.84), (SX, SY, 4.66)],
         [(4, 1, 0), (4, 2, 1), (4, 3, 2), (4, 0, 3)], m_thatch, tile=1.6)
sphere('StelePav_RidgeTuft', SX, SY, 4.72, 0.24, m_thatch, seg=8, rings=5)
box('Stele_Body', SX - 0.72, SX + 0.72, SY - 0.24, SY + 0.24, 0.30, 2.45, tex_mat('Mat_Stele', 'stone_tiles_02', tint=(0.82, 0.80, 0.74)), tile=1.4)
box('Stele_Plinth', SX - 1.05, SX + 1.05, SY - 0.5, SY + 0.5, 0.04, 0.42, m_stone, tile=1.1)
box('Stele_Cap', SX - 0.88, SX + 0.88, SY - 0.36, SY + 0.36, 2.45, 2.66, m_stone, tile=1.0)
ssign('df_shaoling', SX, SY - 0.265, 1.82, 1.15, emission=1.4, name='Stele_Plaque', depth=0.05)
lantern(SX - 1.5, SY - 1.25, 2.45, r=0.20, name='StelePavLantern_L')
lantern(SX + 1.5, SY - 1.25, 2.45, r=0.20, name='StelePavLantern_R')

# ---- 柴门 + bamboo fence ------------------------------------------------------------------------
GH = clone(GATE, 0, 0, 0, target_h=2.75, name='ChaiMen_Gate')
mn, mx = objs_bbox([GH]); GH.matrix_world = Matrix.Translation((-8.0 - (mn.x + mx.x) * 0.5, -3.7 - mn.y, 0.04 - mn.z)) @ GH.matrix_world
lantern(-9.9, -3.75, 2.65, r=0.22, name='ChaiMenLantern_L'); lantern(-6.1, -3.75, 2.65, r=0.22, name='ChaiMenLantern_R')
# bamboo fence flanks the central open path (x -9.8..2.8 stays open so the cottage porch is visible from the creek)
for i, fx in enumerate(list(range(-12, -9)) + list(range(3, 13))):
    place_center(FENCE, float(fx), -3.72, z=0.03, target_h=1.62, rotz=0, name='BambooFence_%02d' % (i + 20))
for fx in (-12.6, -9.8, 2.8, 12.6):
    cylinder('FencePost_%d' % int(fx * 10), fx, -3.74, 0.0, 1.82, 0.09, 0.08, m_bark, seg=8, tile=0.8)
# low potted evergreens / flowers framing the open path
for i, (px, py) in enumerate([(-3.6, -3.2), (1.2, -3.4), (-2.4, -0.4), (2.2, 0.6)]):
    place_center(EVER, px, py, z=0.03, target_h=1.1 + 0.12 * (i % 2), name='PathPot_%d' % i)

# ---- 红墙 + 月洞门「花径」 (right) and a second red wall (left, behind stele pavilion) -----------
RX0, RX1, RY = 13.6, 27.5, 7.0
for xa, xb in ((RX0, 19.0 - 1.55), (19.0 + 1.55, RX1)):
    box('RedWall_%d' % int(xa * 10), xa, xb, RY - 0.28, RY + 0.28, 0.0, 3.35, m_redwall, tile=1.6)
    box('RedWall_Plinth_%d' % int(xa * 10), xa - 0.05, xb + 0.05, RY - 0.33, RY + 0.33, 0.0, 0.42, m_stone, tile=1.1)
    box('RedWall_Cap_%d' % int(xa * 10), xa - 0.22, xb + 0.22, RY - 0.52, RY + 0.52, 3.35, 3.58, m_tile, tile=1.2)
    box('RedWall_Ridge_%d' % int(xa * 10), xa - 0.26, xb + 0.26, RY - 0.08, RY + 0.08, 3.58, 3.78, m_tile, tile=1.0)
box('MoonGate_Head', 19.0 - 1.55, 19.0 + 1.55, RY - 0.28, RY + 0.28, 3.20, 3.35, m_redwall, tile=1.6)
box('MoonGate_HeadCap', 19.0 - 1.75, 19.0 + 1.75, RY - 0.52, RY + 0.52, 3.35, 3.58, m_tile, tile=1.2)
# circular moon-gate rim (stone ring) + dark foliage seen through the opening
torus_xz('MoonGate_Ring', 19.0, RY - 0.30, 1.80, 1.55, 0.20, m_stone, sm=36, sn=8)
torus_xz('MoonGate_RingInner', 19.0, RY - 0.34, 1.80, 1.38, 0.08, m_stone_d, sm=36, sn=6)
verts = [(19.0, RY + 0.5, 1.80)]; uv = [(0.5, 0.5)]; faces = []
for i in range(28):
    a = 2 * math.pi * i / 28
    verts.append((19.0 + 1.42 * math.cos(a), RY + 0.5, 1.80 + 1.42 * math.sin(a))); uv.append((0.5 + 0.5 * math.cos(a), 0.5 + 0.5 * math.sin(a)))
faces = [(0, 1 + i, 1 + (i + 1) % 28) for i in range(28)]
add_mesh('MoonGate_LeafBackdrop', verts, faces, m_leafdark, uv=uv)
leaf_spray('MoonGate_Foliage', 19.0, RY + 0.15, 0.5, 3.0, n=40, spread=1.35, size=0.62, seed=66, leaf_mat=simple_mat('Mat_MoonLeaf', (0.06, 0.14, 0.032), rough=0.6))
box('MoonGate_Step', 17.2, 20.8, RY - 1.4, RY - 0.3, 0.02, 0.16, m_stone, tile=1.2)
ssign('df_huajing', 15.8, RY - 0.34, 2.25, 1.9, emission=2.0, name='Plaque_Huajing')
lantern(17.1, RY - 0.8, 2.75, r=0.2, name='MoonGateLantern_L'); lantern(20.9, RY - 0.8, 2.75, r=0.2, name='MoonGateLantern_R')
# left red wall section behind the stele pavilion
box('RedWall_Left', -28.0, -20.0, 9.6, 10.16, 0.0, 3.2, m_redwall, tile=1.6)
box('RedWall_LeftPlinth', -28.05, -19.95, 9.55, 10.21, 0.0, 0.4, m_stone, tile=1.1)
box('RedWall_LeftCap', -28.25, -19.75, 9.36, 10.4, 3.2, 3.42, m_tile, tile=1.2)
box('RedWall_LeftRidge', -28.3, -19.7, 9.80, 9.96, 3.42, 3.62, m_tile, tile=1.0)

# ---- garden pavilion + 浣花溪 tablet (left side) ----------------------------------------------
c = clone(PAV, 0, 0, 0, target_h=5.8, name='Huanhua_Pavilion')
mn, mx = objs_bbox([c]); c.matrix_world = Matrix.Translation((-24.0 - (mn.x + mx.x) * 0.5, 1.6 - (mn.y + mx.y) * 0.5, 0.06 - mn.z)) @ c.matrix_world
place_center(TEA_TABLE, -24.0, 1.4, z=0.07, s=1.22, name='PavilionTeaTable')
for j, (dx, dy, rz) in enumerate([(-0.9, 0.2, 20), (0.9, 0.3, 200), (0.0, -0.8, 100), (0.1, 0.9, 10)]):
    place_center(STOOL, -24.0 + dx, 1.4 + dy, z=0.07, s=0.70, rotz=rz, name='PavilionStool_%d' % j)
lantern(-24.0, 0.5, 3.25, r=0.26, name='PavilionLantern')
# 浣花溪 stone tablet near the stream
box('Huanhua_Plinth', -21.4, -19.8, -6.9, -6.0, 0.0, 0.4, m_stone, tile=1.0)
box('Huanhua_Tablet', -21.2, -20.0, -6.68, -6.42, 0.4, 2.7, m_stone, tile=1.3)
ssign('df_huanhua', -20.6, -6.72, 1.75, 1.9, emission=1.2, name='Tablet_Huanhua', depth=0.05)

# ---- creek bridges: arched stone slab bridge (west) + wooden garden bridge (east) -------------
BX0, BX1 = -4.4, -1.8
for i, (ya, yb, zt) in enumerate([(-16.6, -14.6, 0.14), (-14.6, -13.1, 0.30), (-13.1, -12.0, 0.44), (-12.0, -10.4, 0.48), (-10.4, -9.0, 0.42), (-9.0, -7.4, 0.28), (-7.4, -5.2, 0.14)]):
    box('StoneBridge_Slab_%d' % i, BX0, BX1, ya, yb, 0.0, zt, m_stone, tile=1.2)
    box('StoneBridge_Skirt_%d' % i, BX0 + 0.1, BX1 - 0.1, ya - 0.02, yb + 0.02, -0.30, 0.02, m_stone_d, tile=1.2)
for i, (ya, yb, zt) in enumerate([(-16.2, -14.0, 0.55), (-14.0, -11.6, 0.82), (-11.6, -9.2, 0.82), (-9.2, -5.8, 0.55)]):
    for xr in (BX0 - 0.16, BX1 + 0.02):
        box('StoneBridge_Rail_%d_%d' % (i, int(xr * 10)), xr, xr + 0.14, ya, yb, zt, zt + 0.42, m_stone, tile=0.9)
        sphere('StoneBridge_Post_%d_%d' % (i, int(xr * 10)), xr + 0.07, yb, zt + 0.46, 0.11, m_stone, seg=8, rings=5)
place_center(WGB, 9.4, -10.8, z=0.05, sx=5.8, sy=2.0, sz=1.12, rotz=90, name='WoodenBridge')
lantern(-6.4, -4.9, 1.65, r=0.20, name='BridgeLantern')
lantern(9.4, -4.2, 1.85, r=0.20, name='WoodBridgeLantern')

# ---- big canopies (willow-green / camphor-green) all around ------------------------------------
LEAF_W = [simple_mat('Mat_LeafDark', (0.036, 0.086, 0.020), rough=0.66), simple_mat('Mat_LeafMid', (0.074, 0.150, 0.032), rough=0.62), simple_mat('Mat_LeafLight', (0.140, 0.240, 0.050), rough=0.58)]
CANOPIES = [(-11.5, -4.6, 8.8, 5.4), (13.4, -3.2, 8.8, 5.2), (17.8, -3.2, 9.0, 5.2), (-20.4, -2.6, 10.6, 5.8), (-6.6, 8.2, 12.6, 6.2), (3.6, 10.6, 13.0, 6.4),
            (-15.8, 11.6, 13.6, 6.4), (17.6, 11.4, 13.2, 6.2), (-26.0, 9.6, 12.4, 6.0), (25.4, 10.4, 12.4, 6.0), (-27.5, -8.6, 11.2, 5.4), (27.6, -7.4, 11.2, 5.4),
            (-12.0, 15.4, 13.6, 6.2), (10.4, 16.0, 13.6, 6.2), (0.0, 18.6, 14.0, 6.6), (-20.5, 17.4, 13.4, 6.2), (20.0, 18.0, 13.4, 6.2), (-31.0, 1.0, 11.8, 5.4), (31.0, 2.0, 11.8, 5.4)]
for i, (tx, ty, th, sp) in enumerate(CANOPIES):
    canopy_tree('CanopyTree_%02d' % i, tx, ty, h=th, spread=sp, seed=310 + i * 7, mats=LEAF_W, n=440, leaf_size=0.48, trunk_mat=m_bark)

# ---- bamboo groves with leaf sprays (behind cottages, flanks, along walls & stream) ------------
GROVES = [(-13.0, 13.0, 9.4), (-9.6, 19.0, 10.2), (-4.0, 14.6, 9.2), (0.6, 14.0, 9.6), (5.4, 14.6, 10.0), (9.0, 19.4, 10.4), (13.0, 13.6, 9.4), (17.0, 15.0, 9.8),
          (-18.0, 18.4, 10.4), (-22.0, 13.2, 9.6), (-2.0, 23.0, 11.0), (5.0, 23.0, 11.0), (-11.0, 23.0, 10.8), (12.0, 23.0, 10.8), (20.0, 22.0, 11.0), (-20.0, 22.0, 11.0),
          (-27.0, 15.0, 10.2), (-29.0, 5.0, 9.6), (27.8, 15.4, 10.2), (29.0, 6.0, 9.6), (-13.4, -18.0, 8.2), (-18.0, -13.6, 8.6), (15.0, -19.0, 8.4), (20.6, -14.0, 8.8),
          (-23.0, -17.0, 8.8), (24.0, -17.0, 8.8), (-31.0, -10.0, 8.6), (31.0, -10.6, 8.6), (-7.0, 28.0, 11.2), (8.0, 28.0, 11.2)]
for i, (bx, by, bh) in enumerate(GROVES):
    place_center(BAMBOO, bx, by, z=0.0, target_h=bh, rotz=(i * 41) % 360, name='Bamboo_%02d' % i)
    leaf_spray('BambooLeaves_%02d' % i, bx, by, bh * 0.26, bh * 1.02, n=126, spread=1.9 + 0.085 * bh, size=0.44, seed=400 + i, leaf_mat=m_bamboo_leaf)

# ---- undergrowth: ferns, shrubs, mossy rocks, reeds, flowers ----------------------------------
FERNS = [(-7.0, -5.2, 0.85), (-12.4, -5.8, 0.9), (-2.3, -4.7, 0.7), (2.4, -4.4, 0.8), (4.6, -5.0, 0.85), (7.4, -5.2, 0.8), (13.0, -4.6, 0.9), (17.0, -5.0, 0.85),
         (-18.6, -5.8, 0.9), (-24.5, -5.2, 0.85), (21.0, -5.4, 0.9), (25.8, -4.6, 0.85), (-10.6, 0.8, 0.85), (-16.2, -0.6, 0.9), (11.6, 0.4, 0.85), (13.2, 6.2, 0.8),
         (22.4, 6.2, 0.8), (-20.4, 7.6, 0.9), (-7.4, 5.2, 0.78), (2.6, 5.0, 0.8), (-27.0, -4.2, 0.9), (27.8, -4.0, 0.9), (-5.6, -16.6, 0.85), (3.6, -17.0, 0.85),
         (-13.0, -17.2, 0.9), (14.0, -17.2, 0.9), (-22.0, -4.2, 0.85), (23.4, -0.8, 0.86)]
for i, (fx, fy, fs) in enumerate(FERNS):
    leaf_spray('Fern_%02d' % i, fx, fy, 0.04, 0.50 + 0.1 * (i % 3), n=38, spread=0.78 + 0.10 * (i % 3), size=fs, seed=520 + i, leaf_mat=m_fern)
for i, (sx_, sy_, sh) in enumerate([(-16.4, -5.0, 1.2), (12.4, -4.4, 1.15), (-22.6, -6.2, 1.1), (18.4, -6.0, 1.2), (-11.6, 7.4, 1.3), (12.0, 5.6, 1.25), (21.6, 5.6, 1.3),
                                    (-25.2, 8.0, 1.3), (-6.8, -5.0, 0.9), (5.0, -4.8, 0.85), (26.0, -4.8, 1.2), (-30.0, -3.0, 1.3), (30.6, -1.6, 1.3), (-13.8, 12.0, 1.4), (14.4, 12.6, 1.4)]):
    place_center(SHRUB, sx_, sy_, z=0.01, target_h=sh, rotz=37 * i, name='Shrub_%02d' % i)
for i, (rx, ry, rh) in enumerate([(-8.6, -15.6, 0.68), (-5.4, -15.9, 0.48), (1.2, -16.2, 0.55), (4.8, -16.0, 0.74), (9.8, -15.8, 0.6), (13.4, -15.4, 0.72), (-14.2, -15.8, 0.66),
                                  (-19.0, -15.8, 0.6), (19.6, -15.6, 0.7), (24.4, -15.2, 0.62), (-25.6, -15.4, 0.68), (-3.0, -4.9, 0.46), (3.2, -4.6, 0.42), (11.4, -5.1, 0.5),
                                  (16.2, -4.8, 0.44), (-17.8, -5.4, 0.5), (21.6, -5.0, 0.48), (-24.0, 4.6, 0.56), (16.0, 4.2, 0.5)]):
    place_center(ROCK, rx, ry, z=0.01, target_h=rh, rotz=i * 51, name='MossRock_%02d' % i)
for i, (rx, ry, rh) in enumerate([(-10.4, -15.4, 0.95), (-3.2, -15.2, 0.8), (5.2, -15.6, 0.9), (11.4, -15.2, 0.85), (-17.0, -15.4, 0.9), (16.6, -15.2, 0.9), (22.6, -15.0, 0.8), (-21.0, -15.2, 0.85), (30.0, -15.6, 0.9), (-30.0, -15.4, 0.9)]):
    place_center(REEDS, rx, ry, z=-0.06, target_h=rh, rotz=i * 33, name='Reed_%02d' % i)
for i, (fx, fy) in enumerate([(-3.6, 1.3), (0.8, 1.0), (5.0, 0.6), (14.2, 3.2), (24.0, 3.0), (-16.2, 1.2), (-11.8, 3.4), (2.2, -2.6), (-10.6, -2.8), (17.2, 6.4), (9.6, -2.4), (-18.8, 2.8)]):
    place_center(FLOWERS, fx, fy, z=0.03, target_h=0.42 + 0.06 * (i % 2), rotz=i * 40, name='Flowers_%02d' % i)
    if i % 3 == 0:
        place_center(EVER, fx + 0.55, fy + 0.35, z=0.03, target_h=1.2, name='PotPlant_%02d' % i)
for i, (px, py) in enumerate([(-12.8, 3.6), (10.6, 0.9), (-2.5, -22.0), (6.4, -20.6)]):
    place_center(STONEL, px, py, z=0.03, target_h=2.0 + 0.15 * (i % 2), name='StoneLantern_%d' % i)
for i, (bx, by, rz) in enumerate([(6.6, -1.2, 190), (-14.4, -1.6, 175)]):
    place_center(BENCH, bx, by, z=0.03, target_w=1.7, rotz=rz, name='GardenBench_%d' % i)
# tea set by the east wing
place_center(TEA_TABLE, 5.3, -0.6, z=0.04, s=1.22, name='GardenTeaTable')
for j, (dx, dy, rz) in enumerate([(-0.75, 0.0, 20), (0.75, 0.05, 200), (0.0, -0.7, 100)]):
    place_center(STOOL, 5.3 + dx, -0.6 + dy, z=0.04, s=0.70, rotz=rz, name='TeaStool_%d' % j)

# ---- lantern strings across the stream + warm uplights under canopies ------------------------
string_lights('CreekString_A', (-11.0, -6.4, 3.7), (10.5, -6.0, 3.6), n=15, sag=0.75, color=(1.0, 0.68, 0.34), strength=8.0, r=0.055, wire=True)
string_lights('CreekString_B', (-7.5, -15.2, 3.5), (7.0, -15.0, 3.4), n=12, sag=0.65, color=(1.0, 0.66, 0.32), strength=7.5, r=0.05, wire=True)
for i, (lx, ly) in enumerate([(-11.0, -6.4), (10.5, -6.0), (-7.5, -15.2), (7.0, -15.0)]):
    cylinder('StringPole_%d' % i, lx, ly, 0.0, 3.75, 0.075, 0.06, m_bark, seg=8, tile=0.8)
for i, (ux, uy) in enumerate([(-11.4, -4.0), (7.4, -3.2), (-20.0, -2.0), (16.6, -2.6), (-6.6, 9.4), (4.0, 11.4), (-16.0, 12.6), (17.4, 12.2), (-25.6, 10.4), (25.0, 11.0)]):
    sphere('GardenUplight_%d' % i, ux, uy, 0.16, 0.11, glow_mat('Mat_Uplight', (1.0, 0.68, 0.34), 5.0), seg=8, rings=5)

finish(SLUG)
