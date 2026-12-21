# -*- coding: utf-8 -*-
"""cd_dufu.glb — 杜甫草堂 / 浣花溪 (Du Fu Thatched Cottage & Huanhua Stream, Chengdu).
mint.gg CC0 thatched huts / tea-house / garden pavilion / stone & wooden bridges / bamboo / willow / pines
+ Poly Haven CC0 thatch / red-plaster / grey-tile / stone / earth PBR + procedural stream, red-wall moon gate, stele pavilion, bamboo fence, lanterns.
Run: blender -b --factory-startup -P tools/blender/landmarks/cd_dufu.py
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cd_common import *

reset()
SLUG = 'cd_dufu'

m_grass = simple_mat('Mat_GardenGround', (0.085, 0.125, 0.05), rough=0.93)
m_earth = tex_mat('Mat_Earth', 'brown_mud_leaves_01', tint=(0.95, 0.90, 0.78))
m_path = tex_mat('Mat_PathStone', 'cobblestone_floor_08', tint=(0.86, 0.84, 0.78))
m_slab = tex_mat('Mat_SlabStone', 'stone_tiles_02', tint=(0.80, 0.79, 0.74))
m_red = tex_mat('Mat_RedWall', 'red_plaster_weathered', tint=(2.0, 1.42, 1.22))
m_tile = tex_mat('Mat_GreyRoof', 'grey_roof_tiles')
m_thatch = tex_mat('Mat_Thatch', 'thatch_roof_angled', tint=(1.18, 0.98, 0.68))
m_dark = simple_mat('Mat_DarkTimber', (0.095, 0.058, 0.034), rough=0.72)
m_stone = simple_mat('Mat_Stone', (0.31, 0.30, 0.28), rough=0.86)
m_stone_d = simple_mat('Mat_StoneDark', (0.14, 0.14, 0.13), rough=0.85)
m_rock = tex_mat('Mat_Rock', 'stone_tiles_02', tint=(0.62, 0.62, 0.58))
m_warm = glow_mat('Mat_WarmStrip', (1.0, 0.62, 0.30), 6.0)
m_gold = glow_mat('Mat_GoldStrip', (1.0, 0.74, 0.36), 7.0)
m_water = simple_mat('Mat_StreamWater', (0.012, 0.045, 0.040), rough=0.055, spec=0.95)

# ---- ground / stream / paths ------------------------------------------------------------------
plane('Ground_Garden', -52, 52, -36, 38, 0.0, m_grass, tile=4.0)
plane('Ground_Earth', -46, 46, -20, 30, 0.012, m_earth, tile=3.6)
water_plane('Huanhua_Stream', -44, 44, -9.9, -2.1, -0.16, color=(0.012, 0.042, 0.038), rough=0.05)
# stone stream banks
box('StreamBank_N', -44, 44, -2.35, -1.7, -0.28, 0.10, m_stone, tile=1.4)
box('StreamBank_S', -44, 44, -10.3, -9.65, -0.28, 0.10, m_stone, tile=1.4)
# cobble paths
plane('Path_Front', -2.6, 2.6, -31.0, -10.3, 0.025, m_path, tile=1.6)
plane('Path_Courtyard', -15.0, 9.0, -1.7, 8.6, 0.03, m_slab, tile=2.0)
plane('Path_East', 8.0, 24.0, -1.7, 4.0, 0.028, m_path, tile=1.8)
plane('Path_West', -38.0, -10.3, -14.2, -10.3, 0.028, m_path, tile=1.8)

# ---- helpers ----------------------------------------------------------------------------------
def thatch_pavilion(cx, cy, w=4.8, h_eave=3.2, apex_h=2.0, post_r=0.14):
    hw = w * 0.5
    for sx in (-1, 1):
        for sy in (-1, 1):
            cylinder('StelePav_Post_%d_%d' % (sx, sy), cx + sx * (hw - 0.5), cy + sy * (hw - 0.5), 0.0, h_eave, post_r, post_r * 0.9, m_dark, seg=10, tile=0.8)
            box('StelePav_Beam_%d_%d' % (sx, sy), cx + sx * (hw - 0.5) - 0.7, cx + sx * (hw - 0.5) + 0.7, cy + sy * (hw - 0.5) - 0.14, cy + sy * (hw - 0.5) + 0.14, h_eave - 0.35, h_eave - 0.05, m_dark, tile=0.9)
    # thatch hip roof (frustum to a small ridge)
    e = 0.65
    b = [(cx - hw - e, cy - hw - e, h_eave), (cx + hw + e, cy - hw - e, h_eave), (cx + hw + e, cy + hw + e, h_eave), (cx - hw - e, cy + hw + e, h_eave)]
    t = [(cx - hw * 0.36, cy - 0.22, h_eave + apex_h), (cx + hw * 0.36, cy - 0.22, h_eave + apex_h), (cx + hw * 0.36, cy + 0.22, h_eave + apex_h), (cx - hw * 0.36, cy + 0.22, h_eave + apex_h)]
    add_mesh('StelePav_ThatchRoof', b + t, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], m_thatch, tile=1.3)
    box('StelePav_Ridge', cx - hw * 0.36 - 0.35, cx + hw * 0.36 + 0.35, cy - 0.3, cy + 0.3, h_eave + apex_h - 0.05, h_eave + apex_h + 0.24, m_thatch, tile=0.9)


def red_wall(name, x0, x1, y, h=3.0, t=0.5, cap=True):
    box(name, x0, x1, y - t * 0.5, y + t * 0.5, 0.0, h, m_red, tile=1.7)
    box(name + '_Plinth', x0 - 0.03, x1 + 0.03, y - t * 0.5 - 0.07, y + t * 0.5 + 0.07, 0.0, 0.36, m_stone, tile=1.1)
    if cap:
        box(name + '_Cap', x0 - 0.2, x1 + 0.2, y - t * 0.5 - 0.34, y + t * 0.5 + 0.34, h, h + 0.15, m_tile, tile=1.2)
        box(name + '_Ridge', x0 - 0.24, x1 + 0.24, y - 0.08, y + 0.08, h + 0.15, h + 0.34, m_tile, tile=1.0)


def torus_xz(name, cx, cy, cz, R, r, mat, sm=36, sn=8):
    verts = []; faces = []
    for i in range(sm):
        a = 2 * math.pi * i / sm
        for j in range(sn):
            b = 2 * math.pi * j / sn
            rr = R + r * math.cos(b)
            verts.append((cx + rr * math.cos(a), cy + r * math.sin(b), cz + rr * math.sin(a)))
    for i in range(sm):
        for j in range(sn):
            a0 = i * sn + j; a1 = i * sn + (j + 1) % sn
            b0 = ((i + 1) % sm) * sn + j; b1 = ((i + 1) % sm) * sn + (j + 1) % sn
            faces.append((a0, b0, b1, a1))
    return add_mesh(name, verts, faces, mat, tile=0.8, smooth=True)


# ---- assets -----------------------------------------------------------------------------------
HUT = A('bamboo-hut')
TEA = A('japanese-tea-house')
PAV = A('chinese-garden-pavilion')
ARCH = A('stone-arch-bridge')
WGB = A('wooden-garden-bridge')
GATE = A('wooden-garden-gate')
FENCE = A('bamboo-fence-panel')
BAMBOO = A('bamboo-grove-cluster')
WILLOW = A('drooping-willow-tree')
PINE = A('japanese-black-pine-tree')
EVER = A('potted-chinese-evergreen')
STONEL = A('stone-pagoda-lantern')
SBENCH = A('stone-garden-bench')
TEA_TABLE = A('chinese-tea-table')
STOOL = A('chinese-wooden-stool')
tint_asset(FENCE, (0.84, 0.72, 0.50))
tint_asset(WILLOW, (0.80, 0.92, 0.72))
tint_asset(BAMBOO, (0.52, 0.64, 0.36))
m_leaf = simple_mat('Mat_BambooLeaf', (0.105, 0.225, 0.055), rough=0.58)

# ---- 茅屋故居 compound (behind the stream) ----------------------------------------------------
def pf(asset, x, front_y, z=0.04, target_h=None, target_w=None, sz_mul=1.0, name=None):
    s = target_h / asset.h if target_h is not None else target_w / asset.w
    c = clone(asset, 0, 0, 0, sx=s, sy=s, sz=s * sz_mul, name=name)
    mn, mx = objs_bbox([c])
    c.matrix_world = Matrix.Translation((x - (mn.x + mx.x) * 0.5, front_y - mn.y, z - mn.z)) @ c.matrix_world
    return c


pf(HUT, -4.0, 7.4, target_h=5.5, name='Thatched_MainHut')
sign_auto('df_maowu', -4.0, 7.32, 3.25, 3.0, emission=2.2, name='Plaque_Maowu')
box('MainHut_EaveGlow', -6.4, -1.6, 7.24, 7.30, 2.72, 2.82, m_warm)
for i, lx in enumerate([-7.2, -5.4, -2.6, -0.8]):
    lantern(lx, 7.15, 3.75 + 0.1 * (i % 2), r=0.22, name='HutLantern_%d' % i)
pf(TEA, -12.6, 8.9, target_h=4.8, name='Thatched_WestWing')
sign_auto('df_shishi', -12.6, 8.82, 3.1, 2.6, emission=2.2, name='Plaque_Shishi')
lantern(-15.0, 8.6, 3.15, r=0.21, name='WingLantern_L')
lantern(-10.4, 8.6, 3.15, r=0.21, name='WingLantern_R')
pf(HUT, 5.4, 9.6, z=0.06, target_h=4.9, name='Thatched_EastWing')
sign_auto('df_gongbu', 5.4, 9.52, 2.95, 2.6, emission=2.2, name='Plaque_Gongbu')
lantern(2.6, 9.2, 3.25, r=0.21, name='EastLantern_L')
lantern(8.2, 9.2, 3.25, r=0.21, name='EastLantern_R')

# ---- 少陵草堂碑亭 (thatched stele pavilion) + stele -------------------------------------------
thatch_pavilion(18.5, 8.2, w=4.8, h_eave=3.15, apex_h=2.05)
box('Stele_Base', 16.6, 20.4, 7.6, 8.9, 0.0, 0.45, m_stone, tile=1.2)
box('Shaoling_Stele', 17.35, 19.65, 8.02, 8.46, 0.45, 3.15, m_rock, tile=1.3)
box('Shaoling_SteleCap', 17.15, 19.85, 7.92, 8.56, 3.15, 3.45, m_stone_d, tile=1.0)
sign_auto('df_shaoling', 18.5, 8.00, 2.35, 1.95, emission=1.8, name='Carve_Shaoling')
# 「少陵草堂」 small horizontal plaque above the entrance as well
sign_auto('df_ting', 18.5, 6.95, 4.95, 2.2, emission=2.0, name='Plaque_ShaolingPav')
for i, lx in enumerate([15.9, 17.0, 21.2]):
    lantern(lx, 7.0, 3.0, r=0.2, name='StelePavLantern_%d' % i)

# ---- 喜雨亭 garden pavilion on the west bank + tea table --------------------------------------
c = clone(PAV, 0, 0, 0, target_h=6.2, name='Xiyu_Pavilion')
mn, mx = objs_bbox([c])
c.matrix_world = Matrix.Translation((-31.5 - (mn.x + mx.x) * 0.5, 6.5 - (mn.y + mx.y) * 0.5, 0.04 - mn.z)) @ c.matrix_world
post_sign('df_ting', -31.5, 0.9, 2.55, 2.0, emission=2.0, name='PostSign_Xiyu', glow=True)
place_center(TEA_TABLE, -36.0, 2.6, z=0.04, s=1.2, name='TeaTable_a')
place_center(STOOL, -36.9, 2.4, z=0.04, s=0.7, name='Stool_a')
place_center(STOOL, -35.1, 2.7, z=0.04, s=0.7, name='Stool_b')
place_center(SBENCH, -42.0, -12.6, z=0.04, target_w=1.9, rotz=0, name='StoneBench_a')
place_center(SBENCH, 30.0, -12.4, z=0.04, target_w=1.9, rotz=10, name='StoneBench_b')

# ---- bridges over the stream ------------------------------------------------------------------
mn, mx = None, None
ARCHW = A('stone-arch-bridge')
c = clone(ARCHW, 0, 0, 0, rotz=90, sx=8.4 / ARCHW.w, sy=4.6 / ARCHW.d, sz=3.1 / ARCHW.h, name='StoneArchBridge')
mn, mx = objs_bbox([c])
c.matrix_world = Matrix.Translation((-8.0 - (mn.x + mx.x) * 0.5, -6.0 - (mn.y + mx.y) * 0.5, -0.22 - mn.z)) @ c.matrix_world
for sgn, yy0, yy1 in ((1, -11.9, -9.9), (-1, -2.1, -0.1)):
    for k, (zz, y0, y1) in enumerate([(0.42, 0.0, 0.62), (0.92, 0.0, 0.42)]):
        box('ArchStep_%d_%d' % (sgn, k), -10.2, -5.8, (yy0 + 0.62 if sgn > 0 else yy1 - 0.62 - y0), (yy0 + 0.62 + y0 if sgn > 0 else yy1 - 0.62), 0.0, zz, m_stone, tile=1.1)
lantern(-10.6, -6.0, 2.35, r=0.22, name='ArchBridgeLantern_L')
lantern(-5.4, -6.0, 2.35, r=0.22, name='ArchBridgeLantern_R')
c = clone(WGB, 0, 0, 0, rotz=90, sx=6.8 / WGB.w, sy=2.6 / WGB.d, sz=1.35 / WGB.h, name='WoodenBridge')
mn, mx = objs_bbox([c])
c.matrix_world = Matrix.Translation((17.5 - (mn.x + mx.x) * 0.5, -6.0 - (mn.y + mx.y) * 0.5, -0.14 - mn.z)) @ c.matrix_world

# ---- 花径红墙 with moon gate (west) + red wall (east) + bamboo / willows ------------------------
red_wall('Huajing_RedWall_W', -43.0, -36.3, -14.0, h=3.15)
red_wall('Huajing_RedWall_E', -31.7, -23.0, -14.0, h=3.15)
box('MoonGate_Lintel', -36.3, -31.7, -14.25, -13.75, 2.55, 3.15, m_red, tile=1.7)
box('MoonGate_Cap', -36.6, -31.4, -14.55, -13.45, 3.15, 3.34, m_tile, tile=1.2)
torus_xz('MoonGate_Ring', -34.0, -14.0, 1.32, 1.95, 0.24, m_red, sm=36, sn=8)
sign_auto('df_huajing', -34.0, -14.32, 2.82, 1.55, emission=2.0, name='Plaque_Huajing')
red_wall('Huanhua_RedWall', 25.0, 43.0, -14.0, h=3.0)
sign_auto('df_huanhua', 34.0, -14.32, 1.95, 2.9, emission=1.9, name='Plaque_Huanhua')

# ---- 柴门 + stele 「杜甫草堂」 + bamboo fence --------------------------------------------------
# bamboo fence along the front boundary (y=-28.4)
for x0, x1, n in [(-27.0, -12.5, 5), (-12.0, 3.0, 5), (3.0, 18.0, 5), (18.0, 30.0, 4)]:
    for i in range(n):
        t = (i + 0.5) / n
        place_center(FENCE, x0 + (x1 - x0) * t, -28.4, z=0.02, target_h=1.95, name='BambooFence_%d_%d' % (int(x0), i))
for x in (-27.4, -12.2, 30.2):
    cylinder('FencePost_%d' % int(x * 10), x, -28.4, 0.0, 2.05, 0.08, 0.07, m_dark, seg=8, tile=0.8)
# 柴门 (wooden garden gate + thatch porch)
c = clone(GATE, 0, 0, 0, target_h=4.1, name='Chaimen_Gate')
mn, mx = objs_bbox([c])
c.matrix_world = Matrix.Translation((-(mn.x + mx.x) * 0.5, -28.0 - mn.y, 0.05 - mn.z)) @ c.matrix_world
for sx in (-2.5, 2.5):
    cylinder('GatePost_%d' % int(sx * 10), sx, -28.0, 0.0, 4.1, 0.15, 0.13, m_dark, seg=10, tile=0.8)
    box('GateBeam_%d' % int(sx * 10), sx - 0.9, sx + 0.9, -28.14, -27.86, 3.95, 4.25, m_dark, tile=0.9)
# thatch porch roof over the gate
e, hz = 0.9, 4.15
bv = [(-3.6, -29.2, hz), (3.6, -29.2, hz), (3.6, -27.0, hz), (-3.6, -27.0, hz)]
tv = [(-2.0, -28.55, hz + 1.15), (2.0, -28.55, hz + 1.15), (2.0, -27.65, hz + 1.15), (-2.0, -27.65, hz + 1.15)]
add_mesh('GateThatch', bv + tv, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], m_thatch, tile=1.1)
sign_auto('df_caotang', 0.0, -28.16, 3.55, 3.2, emission=2.6, name='Plaque_Caotang')
sign_auto('df_chaimen', -1.55, -28.18, 2.7, 1.3, emission=2.0, name='Plaque_Chaimen')
lantern(-2.9, -28.15, 3.35, r=0.24, name='GateLantern_L')
lantern(2.9, -28.15, 3.35, r=0.24, name='GateLantern_R')

# 「杜甫草堂」 stone stele at right front
box('CaotangStele_Base', 11.6, 18.4, -26.2, -24.2, 0.0, 0.46, m_stone_d, tile=1.2)
box('CaotangStele_Body', 12.4, 17.6, -25.75, -25.15, 0.46, 2.75, tex_mat('Mat_SteleGranite', 'stone_tiles_02', tint=(0.92, 0.90, 0.86)), tile=1.8)
box('CaotangStele_Cap', 12.1, 17.9, -25.95, -24.95, 2.75, 3.05, m_stone_d, tile=1.2)
sign_auto('df_caotang', 15.0, -25.78, 1.72, 4.9, emission=1.8, name='Carve_Caotang')
for dx in (-3.6, 3.6):
    place_center(STONEL, 15.0 + dx, -25.0, z=0.03, target_h=2.25, name='SteleLantern_%d' % int(dx))

# ---- vegetation: bamboo groves, willows, pines, potted evergreens ------------------------------
GROVES = [(-46, 8, 9.5), (-44, 18, 10), (-38, 26, 10.5), (-28, 20, 10), (-22, 27, 11), (-12, 22, 10), (-2, 26, 11), (8, 24, 10.5),
          (16, 23, 10), (26, 26, 10.5), (34, 20, 10), (44, 10, 9.5), (45, 24, 10.5), (-48, 30, 11), (44, 30, 11), (-44, 0, 7.5), (43, 0, 7.5),
          (28, 12, 9.0), (-20, 12, 8.5), (0, 15, 8.0), (-46, -18, 8.5), (47, -18, 8.5)]
for i, (bx, by, bh) in enumerate(GROVES):
    place_center(BAMBOO, bx, by, z=0.0, target_h=bh, rotz=(i * 41) % 360, name='Bamboo_%02d' % i)
    leaf_spray('BambooLeaves_%02d' % i, bx, by, bh * 0.32, bh * 1.0, n=64, spread=1.7 + 0.10 * bh, size=0.82, seed=200 + i, leaf_mat=m_leaf)
for i, (wx, wy, wh) in enumerate([(-24.5, -1.0, 6.4), (27.5, 0.2, 6.2)]):
    place_center(WILLOW, wx, wy, z=0.0, target_h=wh, rotz=30 * i, name='Willow_%d' % i)
for i, (px, py, ph) in enumerate([(-23.0, 13.0, 5.8), (33.0, 11.0, 5.6), (40.0, 6.0, 5.2)]):
    place_center(PINE, px, py, z=0.03, target_h=ph, rotz=25 * i, name='Pine_%d' % i)
for i, (ex, ey, eh) in enumerate([(-14.0, -25.8, 1.5), (-6.0, 3.6, 1.35), (11.0, 5.0, 1.35), (26.0, -26.0, 1.5), (-38.0, 24.5, 1.45)]):
    place_center(EVER, ex, ey, z=0.03, target_h=eh, name='Evergreen_%d' % i)
# stream boulders (flattened stone spheres along both banks)
for i, (bx, by, br) in enumerate([(-37.5, -10.0, 0.55), (-30.0, -1.8, 0.48), (-20.5, -10.2, 0.62), (-15.0, -1.9, 0.42), (-1.5, -10.1, 0.5),
                                  (3.5, -1.8, 0.55), (10.0, -10.0, 0.48), (24.0, -1.9, 0.6), (27.0, -10.1, 0.52), (33.0, -2.0, 0.45), (39.0, -9.9, 0.55)]):
    sphere('Boulder_%d' % i, bx, by, 0.02, br, m_rock, seg=10, rings=6, sx=1.25, sy=0.9, sz=0.62)
for i, (sx_, sy_, sr) in enumerate([(-36.0, -6.5, 0.55), (-22.0, -4.4, 0.45), (2.0, -8.0, 0.5), (24.0, -4.0, 0.5), (38.0, -8.0, 0.48)]):
    sphere('StreamStone_%d' % i, sx_, sy_, -0.08, sr, m_rock, seg=10, rings=6, sx=1.2, sy=1.0, sz=0.45)

# ---- lights: lanterns, strings, path lights --------------------------------------------------
for i, (lx, ly, lz) in enumerate([(-36.0, -14.3, 3.0), (-32.0, -14.3, 3.0), (27.0, -14.3, 2.9), (31.0, -14.3, 2.9), (39.0, -14.3, 2.9)]):
    lantern(lx, ly, lz, r=0.25, name='RedWallLantern_%d' % i)
# strings along the front path from gate to bridge
for i, (xa, ya, xb, yb, za, zb) in enumerate([(-2.7, -27.7, -2.7, -18.0, 4.0, 3.8), (2.7, -27.7, 2.7, -18.0, 4.0, 3.8), (-2.7, -18.0, -2.7, -10.8, 3.8, 3.6), (2.7, -18.0, 2.7, -10.8, 3.8, 3.6)]):
    box('PathPost_%d' % i, (xa - 0.07), (xa + 0.07), ya - 0.07, ya + 0.07, 0.0, (za + zb) * 0.5 + 0.25, m_dark, tile=0.8)
    string_lights('PathString_%d' % i, (xa, ya, za), (xb, yb, zb), n=11, sag=0.55, color=(1.0, 0.70, 0.36), strength=8.0, r=0.055, wire=True)
# lanterns on the east courtyard string
string_lights('GardenString', (-15.0, 6.4, 4.9), (9.0, 6.8, 4.9), n=16, sag=0.8, color=(1.0, 0.68, 0.34), strength=8.0, r=0.06, wire=True)
# warm path markers along paths and the stream bank
for i, yy in enumerate([-25.0, -21.0, -17.0, -13.0, -11.4]):
    for sx in (-3.0, 3.0):
        sphere('PathLight_%d_%d' % (int(sx), i), sx, yy, 0.16, 0.09, m_gold, seg=8, rings=5)
for i, bx in enumerate([-40.0, -32.0, -24.0, -16.0, -2.0, 6.0, 14.0, 22.0, 30.0, 38.0]):
    sphere('BankLight_%d' % i, bx, -10.55, 0.16, 0.09, m_gold, seg=8, rings=5)
box('GateStepGlow', -3.2, 3.2, -29.4, -29.28, 0.06, 0.14, m_warm)

finish(SLUG)
