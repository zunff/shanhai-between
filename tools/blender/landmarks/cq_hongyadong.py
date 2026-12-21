# -*- coding: utf-8 -*-
"""洪崖洞 (cq_hongyadong) -- 5-tier stilted-house night complex on a cliff, built from Megascans scans
(S1-S3) + mint.gg CC0 houses + procedural tile roofs / stilts / warm windows / lantern strings / signs.
Run: blender -b --factory-startup -P tools/blender/landmarks/cq_hongyadong.py
Coordinates: front = -Y (exports glTF +Z / UE +Y); bottom z=0; X/Y centred.
"""
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cq_kit as K

K.reset()
k = K.kit_mats()
rng = random.Random(20261222)

# ---- extra emissive shades -----------------------------------------------------------------
win_warm = K.emat('CQ_Win_Warm', (1.0, 0.50, 0.17), 2.4)
win_amber = K.emat('CQ_Win_Amber', (1.0, 0.36, 0.09), 2.0)
win_pale = K.emat('CQ_Win_Pale', (1.0, 0.72, 0.36), 2.8)
eave = K.emat('CQ_EaveGold', (1.0, 0.55, 0.16), 3.4)
lantern = K.emat('CQ_LanternRed', (1.0, 0.07, 0.015), 2.4, 0.4)
rail_wood = k['wood_teak']
stone = k['stone']
stone_m = k['stone_mossy']
wood = k['wood']
concrete = k['concrete']

# ---- sources -------------------------------------------------------------------------------
S1 = K.source(os.path.join(K.SCAN, 'S1_OldPlasterHouse.glb'), key='S1', decimate=0.050, rename='S1OldPlaster')
S2 = K.source(os.path.join(K.SCAN, 'S2_OldShopfront.glb'), key='S2', decimate=0.050, rename='S2OldShopfront')
S3 = K.source(os.path.join(K.SCAN, 'S3_NarrowTownhouse.glb'), key='S3', decimate=0.040, rename='S3NarrowTown')
REST = K.source(os.path.join(K.CITY, 'chinese-restaurant.glb'), key='rest_hi', decimate=0.66, rename='Restaurant')
ASIAN = K.source(os.path.join(K.CITY, 'asian-shophouse-row.glb'), key='asian_hi', decimate=0.62, rename='Shophouse')
WOODH = K.source(os.path.join(K.CITY, 'japanese-wooden-house.glb'), key='woodh_hi', decimate=0.62, rename='WoodHouse')
KYOTO = K.source(os.path.join(K.CITY, 'kyoto-machiya-townhouse.glb'), key='kyoto_hi', decimate=0.62, rename='Machiya')
REST_L = K.source(os.path.join(K.CITY, 'chinese-restaurant.glb'), key='rest_lo', decimate=0.45, rename='RestaurantL')
ASIAN_L = K.source(os.path.join(K.CITY, 'asian-shophouse-row.glb'), key='asian_lo', decimate=0.45, rename='ShophouseL')
WOODH_L = K.source(os.path.join(K.CITY, 'japanese-wooden-house.glb'), key='woodh_lo', decimate=0.45, rename='WoodHouseL')
KYOTO_L = K.source(os.path.join(K.CITY, 'kyoto-machiya-townhouse.glb'), key='kyoto_lo', decimate=0.45, rename='MachiyaL')
CLIFF1 = K.source(os.path.join(K.MINT, 'granite-cliff-rock.glb'), key='cliff', decimate=0.42, rename='CliffRock')
CLIFF2 = K.source(os.path.join(K.MINT, 'limestone-boulder.glb'), key='boulder', decimate=0.34, rename='Limestone')
CAMPHOR = K.source(os.path.join(K.VEG, 'camphor.glb'), key='camphor')
GINKGO = K.source(os.path.join(K.VEG, 'ginkgo.glb'), key='ginkgo')

parts_report = []


def unit(src, x, y, z, w, h, d, name, cols=None, rows=None, lit=0.9, wins=True):
    K.place_mm(src, x, y + d / 2, z, width=w, depth=d, height=h, name=name)
    if wins:
        cols = cols or max(2, int(round(w / 1.75)))
        rows = rows or max(2, int(round(h / 2.9)))
        fy = y - 0.08
        K.window_grid(name, x - w * 0.40, x + w * 0.40, z + h * 0.16, z + h - h * 0.16, fy, cols, rows, rng,
                      lit=lit, wfrac=0.46, hfrac=0.44, warm_bias=0.93)
    parts_report.append((name, round(x, 1), round(y, 1), round(z, 1), w, h))


def railing(name, x0, x1, y, z, h=1.05, spacing=1.6, mat=None, thick=0.09):
    mat = mat or wood
    n = max(2, int(round((x1 - x0) / spacing)) + 1)
    for i in range(n):
        x = x0 + (x1 - x0) * i / (n - 1)
        K.box(name + '_p', x, y, z + h / 2, thick, thick, h, mat, uvm=0.8)
    K.box(name + '_top', (x0 + x1) / 2, y, z + h, abs(x1 - x0), thick * 1.5, thick, mat, uvm=0.8)
    K.box(name + '_mid', (x0 + x1) / 2, y, z + h * 0.45, abs(x1 - x0), thick * 0.7, thick * 0.7, mat, uvm=0.8)


def light_strip(name, x0, x1, y, z, thick=0.12, height=0.11, mat=None):
    K.box(name, (x0 + x1) / 2, y, z, abs(x1 - x0), thick, height, mat or eave, uvm=1.0)


# =========================================================================== 1. ground / waterfront
# promenade (stone) y -13 .. -9.2 ; road strip y -9.2 .. -6.6 ; terrace base front y = -6.6
K.box('PromenadeDeck', 0, -10.9, 0.07, 60, 3.5, 0.14, k['stone_warm'], uvm=0.30)
K.box('PromenadeCurb', 0, -9.25, 0.13, 60, 0.30, 0.26, stone, uvm=0.5)
K.road_deck('PromenadeRoad', [(-30, -7.9, 0.10), (30, -7.9, 0.10)], 2.6, k, K.pbr('CQ_RoadOne', base='road_one.jpg', rough=0.88),
            thickness=0.10, lane_v=16.0, barrier=False, bottom=False)
K.box('RoadCurb', 0, -6.55, 0.16, 60, 0.32, 0.32, stone, uvm=0.5)
# waterfront balustrade along the river side
K.box('RiverRailTop', 0, -12.68, 1.14, 59, 0.16, 0.14, wood, uvm=0.7)
K.box('RiverRailMid', 0, -12.68, 0.66, 59, 0.10, 0.10, k['steel_dark'], uvm=0.7)
for i in range(30):
    x = -29 + i * 2.0
    K.box('RiverPost_%d' % i, x, -12.68, 0.62, 0.16, 0.16, 1.1, stone, uvm=0.6)
# lamps + trees on promenade
for i, x in enumerate([-26.2, -17.4, -8.6, 8.6, 17.4, 26.2]):
    K.lamp_post('HydLamp%d' % i, x, -12.05, 0.14, 4.3, k, arm=0.7, dirx=(1 if x < 0 else -1))
for i, (x, sc, src, rz) in enumerate([(-26.6, 0.46, CAMPHOR, 20), (-19.6, 0.42, GINKGO, 80), (20.2, 0.44, CAMPHOR, 150), (26.9, 0.46, GINKGO, 30)]):
    K.tree(src, x, -11.05, 0.14, sc, rz, name='HydTree%d' % i)

# =========================================================================== 2. terraces (stone embankment)
# main base terrace y -6.6 .. +12.2, top z=1.2
K.box('BaseTerrace', 0, 2.8, 0.6, 60, 18.8, 1.2, stone, uvm=0.20)
K.box('BaseTerraceCap', 0, 2.8, 1.24, 60.2, 19.0, 0.12, k['stone_warm'], uvm=0.3)
# centre steps from promenade up to terrace
for s in range(4):
    K.box('FrontStep%d' % s, 0, -6.62 - s * 0.30, 1.14 - s * 0.28, 16.0, 0.34, 0.26, stone, uvm=0.45)
# side cliff retaining walls
K.box('RetWallL', -29.0, 2.6, 5.0, 1.4, 17.6, 10.0, stone_m, uvm=0.22)
K.box('RetWallR', 29.0, 2.6, 5.0, 1.4, 17.6, 10.0, stone_m, uvm=0.22)

# upper terrace platforms (stone box + cap); front face = y_center - d/2
TERR = [
    ('TerraceB', 0, 3.0, 7.55, 48.0, 6.6, 1.3, 0.9),     # top z 8.2
    ('TerraceC', 0, 5.8, 14.65, 38.0, 6.4, 1.3, 0.8),
    ('TerraceD', 0, 8.0, 21.15, 28.0, 6.2, 1.3, 0.8),
    ('TerraceE', 0, 8.8, 27.55, 17.0, 6.0, 1.3, 0.8),
]


def terrace(name, x, y, z_top, w, d, h):
    K.box(name, x, y, z_top - h / 2, w, d, h, stone, uvm=0.22)
    K.box(name + '_cap', x, y, z_top + 0.05, w + 0.25, d + 0.25, 0.14, k['stone_warm'], uvm=0.30)


for (nm, x, y, zt, w, d, h, _pad) in TERR:
    terrace(nm, x, y, zt, w, d, h)

# =========================================================================== 3. buildings
ZA = 1.2
FRONT_A = -5.0
# front row (hero): 3 Megascans scans + 4 mint houses (front y ~ -5 .. -4.6)
unit(S2, -23.4, -5.0, ZA, 7.2, 7.3, 6.6, 'TierA_S2')
unit(REST, -15.0, -4.9, ZA, 9.2, 8.4, 7.6, 'TierA_Restaurant', cols=5, rows=3)
unit(ASIAN, -6.0, -4.9, ZA, 8.6, 6.0, 6.8, 'TierA_Shophouse', cols=5, rows=2)
unit(S1, 2.6, -5.0, ZA, 7.2, 8.3, 7.2, 'TierA_S1')
unit(WOODH, 10.7, -4.8, ZA, 8.4, 6.6, 7.6, 'TierA_WoodHouse', cols=4, rows=3)
unit(S3, 18.4, -5.0, ZA, 5.6, 9.4, 6.4, 'TierA_S3')
unit(KYOTO, 24.4, -4.9, ZA, 5.2, 8.2, 5.8, 'TierA_Machiya', cols=3, rows=3)

# Tier B on TerraceB (top 8.2)
ZB = 7.67; YB = 0.6
unit(ASIAN_L, -16.4, YB + 0.4, ZB, 9.0, 6.2, 7.2, 'TierB_Shophouse', cols=5, rows=2, lit=0.9)
unit(KYOTO_L, -9.0, YB + 0.5, ZB, 5.6, 9.0, 6.0, 'TierB_Machiya', cols=3, rows=3)
unit(REST_L, -1.4, YB, ZB, 9.6, 8.8, 7.8, 'TierB_Restaurant', cols=5, rows=3)
unit(ASIAN_L, 7.8, YB + 0.4, ZB, 8.8, 6.4, 7.0, 'TierB_Shophouse2', cols=5, rows=2)
unit(WOODH_L, 16.0, YB + 0.5, ZB, 8.6, 6.8, 8.0, 'TierB_WoodHouse', cols=4, rows=3)
unit(KYOTO_L, 22.2, YB + 0.5, ZB, 5.4, 8.6, 5.8, 'TierB_Machiya2', cols=3, rows=3)

# Tier C on TerraceC (top 15.3)
ZC = 14.77; YC = 4.4
unit(KYOTO_L, -13.6, YC + 0.5, ZC, 5.6, 9.0, 6.0, 'TierC_Machiya', cols=3, rows=3)
unit(WOODH_L, -6.8, YC + 0.4, ZC, 8.4, 7.0, 7.6, 'TierC_WoodHouse', cols=4, rows=3)
unit(REST, 1.2, YC, ZC, 10.4, 9.2, 8.4, 'TierC_Restaurant', cols=6, rows=3)
unit(ASIAN_L, 9.4, YC + 0.4, ZC, 8.6, 6.4, 7.0, 'TierC_Shophouse', cols=5, rows=2)
unit(KYOTO_L, 16.0, YC + 0.5, ZC, 5.4, 8.6, 6.0, 'TierC_Machiya2', cols=3, rows=3)

# Tier D on TerraceD (top 21.8)
ZD = 21.27; YD = 6.4
unit(KYOTO_L, -8.4, YD + 0.5, ZD, 5.8, 9.2, 6.2, 'TierD_Machiya', cols=3, rows=3)
unit(REST, -0.6, YD, ZD, 10.2, 9.2, 8.0, 'TierD_Restaurant', cols=6, rows=3)
unit(WOODH_L, 8.2, YD + 0.4, ZD, 8.4, 7.0, 7.6, 'TierD_WoodHouse', cols=4, rows=3)

# Tier E crown on TerraceE (top 28.2)
ZE = 27.67; YE = 7.4
unit(REST, 0.0, YE, ZE, 10.8, 8.6, 8.0, 'TierE_Restaurant', cols=6, rows=3)
unit(KYOTO_L, -8.8, YE + 0.6, ZE, 5.0, 8.4, 5.6, 'TierE_MachiyaL', cols=2, rows=3)
unit(KYOTO_L, 8.8, YE + 0.6, ZE, 5.0, 8.4, 5.6, 'TierE_MachiyaR', cols=2, rows=3)

# =========================================================================== 4. custom upturned tile roofs + gold crown
# top crown roof over Tier E restaurant (ridge top ~ 39 -> keep <= 38: base 36.0, h 2.6)
K.chinese_roof('CrownRoof', 0.0, 9.8, 35.0, 13.4, 8.6, 1.95, k, lift=1.15, u_repeat=6.2, v_tile=2.2, sides=44, rings=8, glow_strip=eave)
# flanking pavilion roofs on Tier E side machiya
K.chinese_roof('CrownRoofL', -8.8, 10.0, 32.75, 6.6, 5.6, 1.9, k, lift=0.95, u_repeat=3.2, v_tile=2.0, sides=36, rings=7, glow_strip=eave)
K.chinese_roof('CrownRoofR', 8.8, 10.0, 32.75, 6.6, 5.6, 1.9, k, lift=0.95, u_repeat=3.2, v_tile=2.0, sides=36, rings=7, glow_strip=eave)
# mid-tier roofs (placed on the flat tops of the rear rows to create cascading eaves)
K.chinese_roof('RoofC', 1.0, 8.2, 23.0, 11.4, 6.8, 2.0, k, lift=1.0, u_repeat=5.2, v_tile=2.2, sides=40, rings=7, glow_strip=eave)
K.chinese_roof('RoofD', 0.0, 11.0, 29.05, 11.0, 6.2, 1.95, k, lift=1.0, u_repeat=5.0, v_tile=2.2, sides=40, rings=7, glow_strip=eave)
K.chinese_roof('RoofB', -1.4, 5.8, 16.35, 10.2, 6.2, 1.95, k, lift=0.95, u_repeat=4.6, v_tile=2.1, sides=36, rings=7, glow_strip=eave)
K.chinese_roof('RoofA', -15.0, 1.2, 9.35, 10.4, 5.8, 1.8, k, lift=0.95, u_repeat=4.8, v_tile=2.1, sides=36, rings=7, glow_strip=eave)

# golden finial / 金顶 spire on the crown
K.cyl('CrownSpireBase', (0, 9.8, 37.35), (0, 9.8, 37.95), 0.42, 0.24, k['gold'], sides=8)
K.cyl('CrownSpire', (0, 9.8, 37.95), (0, 9.8, 38.55), 0.20, 0.025, k['gold'], sides=8)
K.box('CrownTopGlow', 0, 9.8, 37.30, 2.4, 0.32, 0.16, eave, uvm=1)

# =========================================================================== 5. stilt galleries / balconies / posts / stairs / lanterns
# front gallery at z=4.7 along Tier A (wooden deck + posts + railing + lanterns)
GY = -5.55; GZ = 4.65
K.box('GalleryA_D', 0, GY, GZ, 57.0, 1.9, 0.20, wood, uvm=0.55)
K.box('GalleryA_Beam', 0, GY - 0.9, GZ - 0.18, 57.0, 0.16, 0.24, wood, uvm=0.7)
for i in range(19):
    x = -27.0 + i * 3.0
    K.cyl('GalleryA_Post_%d' % i, (x, GY - 0.65, 0.25), (x, GY - 0.65, GZ + 0.1), 0.13, 0.11, wood, sides=6, uvm=0.6)
    # diagonal braces every other post
    if i % 2 == 0:
        K.cyl('GalleryA_Brace_%d' % i, (x, GY - 0.65, 2.9), (x + 1.1, GY - 0.65, GZ - 0.1), 0.065, 0.065, wood, sides=5)
railing('GalleryA_Rail', -28.2, 28.2, GY - 0.9, GZ + 0.1, h=1.0, spacing=1.55, mat=wood)
light_strip('GalleryA_Light', -27.5, 27.5, GY - 0.94, GZ - 0.14, thick=0.09, height=0.10)

# second gallery in front of Tier B at z=11.2
GY2 = -0.5; GZ2 = 11.15
K.box('GalleryB_D', 0, GY2, GZ2, 46.0, 1.7, 0.2, wood, uvm=0.55)
for i in range(13):
    x = -22.0 + i * 3.6
    K.cyl('GalleryB_Post_%d' % i, (x, GY2 - 0.55, 7.75), (x, GY2 - 0.55, GZ2 + 0.1), 0.12, 0.10, wood, sides=6, uvm=0.6)
railing('GalleryB_Rail', -23.2, 23.2, GY2 - 0.8, GZ2 + 0.1, h=0.98, spacing=1.5, mat=wood)
light_strip('GalleryB_Light', -22.6, 22.6, GY2 - 0.84, GZ2 - 0.13, thick=0.09, height=0.10)

# third gallery in front of Tier C at z=18.2
GY3 = 3.3; GZ3 = 18.15
K.box('GalleryC_D', 0, GY3, GZ3, 36.0, 1.6, 0.2, wood, uvm=0.55)
for i in range(11):
    x = -17.0 + i * 3.4
    K.cyl('GalleryC_Post_%d' % i, (x, GY3 - 0.5, 14.85), (x, GY3 - 0.5, GZ3 + 0.1), 0.11, 0.10, wood, sides=6, uvm=0.6)
railing('GalleryC_Rail', -18.2, 18.2, GY3 - 0.75, GZ3 + 0.1, h=0.95, spacing=1.45, mat=wood)
light_strip('GalleryC_Light', -17.6, 17.6, GY3 - 0.8, GZ3 - 0.13, thick=0.09, height=0.10)

# terrace front edge light strips (warm golden lines defining each tier)
for nm, x, y, zt, w, d, h, _p in TERR:
    light_strip(nm + '_EdgeGlow', x - w / 2 + 0.8, x + w / 2 - 0.8, y - d / 2 - 0.10, zt - 0.10, thick=0.08, height=0.10)

# wooden stairs on the left flank: from base terrace (z 1.3) up to TerraceB (z 8.2)
for i in range(16):
    t = i / 15.0
    yy = -4.2 + t * 5.6
    zz = 1.35 + t * (8.2 - 1.35)
    K.box('StairL_%02d' % i, -27.6, yy, zz, 2.0, 0.42, 0.22, wood, uvm=0.6)
    K.box('StairL_side_%02d' % i, -28.55, yy, zz - 0.25, 0.12, 0.95, 0.9, wood, uvm=0.6)
K.tube('StairL_Handrail', [(-28.55, -4.2, 2.45), (-28.55, 0.0, 5.85), (-28.55, 1.4, 8.95)], 0.07, wood, sides=5)
for i in range(5):
    K.box('StairL_Post%d' % i, -28.55, -4.2 + i * 1.35, 2.2 + i * 1.55 + 0.5, 0.10, 0.10, 1.1, wood, uvm=0.6)

# red lantern strings along all three galleries + entrance columns
ls_rng = random.Random(77)
for j, (y, z, x0, x1, nstring) in enumerate([
        (-6.55, 4.55, -27.0, -16.0, 3), (-6.55, 4.55, -15.0, -4.5, 3), (-6.55, 4.55, -3.8, 7.2, 3),
        (-6.55, 4.55, 8.2, 18.0, 3), (-6.55, 4.55, 19.0, 27.8, 2),
        (-1.62, 11.05, -22.0, -11.0, 3), (-1.62, 11.05, -10.0, 2.0, 3), (-1.62, 11.05, 3.0, 14.0, 3), (-1.62, 11.05, 15.0, 24.0, 2),
        (2.2, 18.05, -17.0, -3.0, 3), (2.2, 18.05, -2.0, 12.0, 3), (2.2, 18.05, 13.0, 19.0, 2)]):
    for s in range(nstring):
        xa = x0 + (x1 - x0) * s / nstring
        xb = x0 + (x1 - x0) * (s + 1) / nstring
        n = max(3, int((xb - xa) / 0.9))
        K.lantern_string('LanternStr%02d_%d' % (j, s), (xa, y, z), (xb, y, z), n, size=0.30, sag=0.55, rng=ls_rng, mat=lantern)

# big red lanterns at the front entrance posts
for i, x in enumerate([-21.6, -9.2, 3.4, 14.9, 22.2]):
    for zz in (3.6, 6.4):
        rings = []
        s = 0.46
        for kk in range(7):
            a = math.pi * kk / 6
            rr = s * math.sin(a); dz = -s * 0.78 * math.cos(a)
            rings.append([(x + rr * math.cos(2 * math.pi * jj / 10), -5.85 + rr * math.sin(2 * math.pi * jj / 10), zz + dz) for jj in range(10)])
        K.loft('BigLantern_%d_%d' % (i, int(zz * 10)), rings, lantern)
        K.cyl('BigLanternCap_%d_%d' % (i, int(zz * 10)), (x, -5.85, zz + s * 0.76), (x, -5.85, zz + s * 0.95), 0.20, 0.05, k['gold'], sides=8)
        K.cyl('BigLanternTass_%d_%d' % (i, int(zz * 10)), (x, -5.85, zz - s * 0.76), (x, -5.85, zz - s * 1.35), 0.05, 0.02, lantern, sides=5)

# =========================================================================== 6. signs
K.sign_quad('SignMain', 'sign_hongyadong.png', 0.0, 15.5, -0.92, 11.2, 2.8, strength=1.8)
K.sign_quad('SignHotpot', 'sign_hotpot.png', 10.7, 6.6, -5.16, 5.2, 1.75, strength=1.8)
K.sign_quad('SignBayu', 'sign_bayu.png', -6.0, 6.15, -5.08, 4.9, 1.65, strength=1.8)
K.sign_quad('SignNoodle', 'sign_xiaomian.png', -23.4, 6.1, -5.06, 4.4, 1.32, strength=1.6)
K.sign_quad('SignHydVert', 'sign_hyd_vertical.png', 27.0, 7.4, -5.25, 1.55, 6.2, strength=1.9)
K.sign_quad('SignHotpot2', 'sign_hotpot.png', 1.2, 22.2, 3.05, 6.2, 2.1, strength=1.8)
K.sign_quad('SignBayu2', 'sign_bayu.png', -16.4, 13.2, 0.05, 5.0, 1.7, strength=1.7)

# entrance board at promenade (freestanding)
K.sign_quad('SignEntrance', 'sign_hongyadong.png', 0.0, 2.0, -12.55, 7.0, 1.75, strength=1.6)
K.box('SignEntrancePostL', -3.2, -12.62, 1.05, 0.22, 0.22, 2.1, wood, uvm=0.6)
K.box('SignEntrancePostR', 3.2, -12.62, 1.05, 0.22, 0.22, 2.1, wood, uvm=0.6)

# =========================================================================== 7. cliff rocks (behind / flanking)
def rock(src, x, y, z, w, h, d, rz, nam):
    K.place_mm(src, x, y, z, width=w, depth=d, height=h, rz=rz, name=nam)


rock(CLIFF1, -25.2, 6.6, 0.0, 9.0, 18.0, 9.0, 12, 'CliffL')
rock(CLIFF1, 25.4, 6.8, 0.0, 9.0, 20.0, 9.0, 190, 'CliffR')
rock(CLIFF1, -11.5, 10.4, 0.0, 12.5, 25.0, 8.0, 0, 'CliffBackL')
rock(CLIFF1, 12.0, 10.6, 0.0, 12.5, 27.0, 8.0, 180, 'CliffBackR')
# small rocks at the foot of the embankment flanks
rock(CLIFF2, -26.3, -4.2, 0.0, 3.8, 3.2, 3.8, 30, 'CliffFootL')
rock(CLIFF2, 26.2, -4.4, 0.0, 3.6, 2.9, 3.6, 210, 'CliffFootR')

# a few mossy boulder bits tucked beside the terraces
rock(CLIFF1, -22.8, 3.6, 1.2, 3.6, 4.8, 3.6, 140, 'CliffMidL')
rock(CLIFF1, 23.0, 3.4, 1.2, 3.6, 5.0, 3.6, 40, 'CliffMidR')

# =========================================================================== 8. extra small details: ornamental lanterns on terraces, AC units / pipes skipped
# warm spot accents under the main eave line
light_strip('BaseGlowLine', -28.5, 28.5, -6.56, 1.22, thick=0.10, height=0.13)
for x in (-19.5, -10.6, -1.4, 7.6, 14.6, 21.6):
    K.lantern_string('MiniGarland_%d' % int(x), (x - 2.4, -5.65, 9.2), (x + 2.4, -5.65, 9.2), 5, size=0.22, sag=0.35, rng=ls_rng, mat=lantern)

# =========================================================================== 9. export
rec = K.finalize('cq_hongyadong', extra='Hongyadong 5-tier stilted-house complex: Megascans S1-S3 + mint.gg CC0 houses + procedural tile roofs/windows/lanterns')
print('UNITS', len(parts_report))
