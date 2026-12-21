# -*- coding: utf-8 -*-
"""cd_tianfu.glb (round 2) — 天府广场 / 双子塔: warm red-orange-gold LED media-facade twin towers (Sichuan opera-mask
& sunbird patterns from self-drawn LED atlas), taller/wider towers with tapered glowing crowns, circular plaza with
gold-ring Sunbird sculpture, bigger musical fountain, 12 bronze culture columns, classical halls, a ring of lit city
towers and camphor trees; warm night look (no cold white/cyan strips).
Run: blender -b --factory-startup -P tools/blender/landmarks/cd_tianfu.py
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cd_common import *

reset()
SLUG = 'cd_tianfu'

m_plaza = tex_mat('Mat_PlazaGranite', 'granite_tile', tint=(0.92, 0.86, 0.78))
m_dark = tex_mat('Mat_DarkStone', 'cobblestone_floor_08', tint=(0.52, 0.50, 0.48))
m_band = tex_mat('Mat_GoldStoneBand', 'stone_tiles_02', tint=(1.28, 0.96, 0.62))
m_stone = simple_mat('Mat_Stone', (0.33, 0.31, 0.28), rough=0.8)
m_stone_d = simple_mat('Mat_StoneDark', (0.10, 0.095, 0.09), rough=0.82)
m_cream = tex_mat('Mat_CreamFacade', 'stone_tiles_02', tint=(1.42, 1.28, 1.02))
m_redtile = tex_mat('Mat_RedRoof', 'roof_tiles_14', tint=(1.15, 0.72, 0.52))
m_metal = simple_mat('Mat_DarkMetal', (0.05, 0.05, 0.058), rough=0.42, metal=0.82)
m_silver = simple_mat('Mat_Silver', (0.56, 0.56, 0.58), rough=0.34, metal=0.8)
m_glass = simple_mat('Mat_CanopyGlass', (0.055, 0.09, 0.14), rough=0.1, metal=0.74)
m_bronze = simple_mat('Mat_Bronze', (0.26, 0.15, 0.065), rough=0.42, metal=0.82)
m_gold = simple_mat('Mat_Gold', (0.95, 0.66, 0.22), rough=0.24, metal=0.95)
m_warm = glow_mat('Mat_WarmStrip', (1.0, 0.66, 0.32), 5.0)
m_goldglow = glow_mat('Mat_GoldGlow', (1.0, 0.74, 0.32), 7.0)
m_redglow = glow_mat('Mat_RedGlow', (1.0, 0.30, 0.10), 7.0)
m_jet = glow_mat('Mat_FountainJet', (0.86, 0.88, 1.0), 2.8)
m_win = glow_mat('Mat_CityWindow', (1.0, 0.74, 0.44), 3.4)
m_win2 = glow_mat('Mat_CityWindowCool', (1.0, 0.86, 0.68), 2.8)


def disc(name, cx, cy, z, r, mat, tile=2.0, seg=72, r0=0.0):
    verts = []; uvs = []
    if r0 <= 0:
        verts.append((cx, cy, z)); uvs.append((cx / tile, cy / tile))
        for i in range(seg):
            a = 2 * math.pi * i / seg
            x, y = cx + r * math.cos(a), cy + r * math.sin(a)
            verts.append((x, y, z)); uvs.append((x / tile, y / tile))
        faces = [(0, 1 + i, 1 + (i + 1) % seg) for i in range(seg)]
    else:
        for rr in (r0, r):
            for i in range(seg):
                a = 2 * math.pi * i / seg
                x, y = cx + rr * math.cos(a), cy + rr * math.sin(a)
                verts.append((x, y, z)); uvs.append((x / tile, y / tile))
        faces = [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)]
    return add_mesh(name, verts, faces, mat, uv=uvs)


def ring_wall(name, cx, cy, r0, r1, z0, z1, mat, tile=1.4, seg=64):
    verts = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        ca, sa = math.cos(a), math.sin(a)
        verts += [(cx + r0 * ca, cy + r0 * sa, z0), (cx + r1 * ca, cy + r1 * sa, z0), (cx + r1 * ca, cy + r1 * sa, z1), (cx + r0 * ca, cy + r0 * sa, z1)]
    faces = []
    for i in range(seg):
        j = (i + 1) % seg
        a, b = i * 4, j * 4
        faces += [(a + 1, b + 1, b + 2, a + 2), (a + 3, b + 3, b + 0, a + 0), (a + 2, b + 2, b + 3, a + 3), (a + 0, b + 0, b + 1, a + 1)]
    return add_mesh(name, verts, faces, mat, tile=tile)


def torus_xz(name, cx, cy, cz, R, r, mat, sm=44, sn=8, ry=1.0):
    verts = []; faces = []
    for i in range(sm):
        a = 2 * math.pi * i / sm
        for j in range(sn):
            b = 2 * math.pi * j / sn
            rr = R + r * math.cos(b)
            verts.append((cx + rr * math.cos(a), cy + r * math.sin(b) * ry, cz + rr * math.sin(a)))
    for i in range(sm):
        for j in range(sn):
            a0 = i * sn + j; a1 = i * sn + (j + 1) % sn
            b0 = ((i + 1) % sm) * sn + j; b1 = ((i + 1) % sm) * sn + (j + 1) % sn
            faces.append((a0, b0, b1, a1))
    return add_mesh(name, verts, faces, mat, tile=0.8, smooth=True)


# ---- circular plaza ground --------------------------------------------------------------------
box('Ground_Base', -74, 74, -74, 74, -0.12, 0.0, m_dark, tile=4.0)
disc('Plaza_Disc', 0, 0, 0.04, 44.0, m_plaza, tile=2.8, seg=72)
disc('Plaza_OuterRing', 0, 0, 0.035, 54.0, m_dark, tile=2.8, seg=72, r0=44.0)
for i, (r0, r1) in enumerate([(18.4, 19.6), (26.6, 27.6), (34.0, 35.0)]):
    disc('Plaza_Band_%d' % i, 0, 0, 0.055, r1, m_band, tile=2.0, seg=72, r0=r0)
for i, (r0, r1) in enumerate([(20.2, 20.5), (27.9, 28.2), (35.3, 35.6), (43.2, 43.7)]):
    disc('Plaza_GlowRing_%d' % i, 0, 0, 0.062, r1, m_goldglow, tile=2.0, seg=72, r0=r0)

# ---- musical fountain: pool ring + water + 16 tall jets + gold ring lights -------------------
disc('Fountain_Water', 0, 0, 0.38, 15.6, simple_mat('Mat_FountainWater', (0.012, 0.030, 0.045), rough=0.05, spec=0.95), tile=2.0, seg=72)
ring_wall('Fountain_Rim', 0, 0, 15.4, 16.4, 0.0, 0.82, m_stone, tile=1.6, seg=64)
disc('Fountain_RimTop', 0, 0, 0.84, 16.55, m_stone_d, tile=1.6, seg=64, r0=15.3)
disc('Fountain_RimGlow', 0, 0, 0.86, 16.2, m_goldglow, tile=2.0, seg=64, r0=16.0)
for i in range(16):
    a = 2 * math.pi * (i + 0.5) / 16
    jx, jy = 11.2 * math.cos(a), 11.2 * math.sin(a)
    h = 6.4 + 3.4 * (0.5 + 0.5 * math.sin(i * 1.7 + 0.4))
    cylinder('FountainJet_%d' % i, jx, jy, 0.38, h, 0.22, 0.07, m_jet, seg=8, tile=1.0, caps=True)
    sphere('FountainSpray_%d' % i, jx, jy, h + 0.16, 0.36, m_jet, seg=8, rings=6)
for i in range(32):
    a = 2 * math.pi * i / 32
    sphere('RimLight_%d' % i, 15.9 * math.cos(a), 15.9 * math.sin(a), 0.92, 0.11, m_goldglow, seg=8, rings=5)
# small sub-pool ring lights inside the pool
for i in range(12):
    a = 2 * math.pi * i / 12 + 0.25
    sphere('PoolLight_%d' % i, 7.2 * math.cos(a), 7.2 * math.sin(a), 0.52, 0.12, m_redglow if i % 2 else m_goldglow, seg=8, rings=5)

# ---- Sun & Immortal Bird sculpture (larger, golden, glowing ring + 4 birds + 12 rays) --------
cylinder('Sunbird_Pedestal', 0, 0, 0.38, 1.45, 5.6, 5.0, m_stone, seg=24, tile=1.8)
cylinder('Sunbird_Stele', 0, 0, 1.45, 5.8, 1.8, 1.25, tex_mat('Mat_RedGranite', 'stone_tiles_02', tint=(1.2, 0.62, 0.46)), seg=16, tile=1.5)
cylinder('Sunbird_Capital', 0, 0, 5.7, 6.4, 2.5, 1.6, m_gold, seg=16, tile=1.0)
torus_xz('Sunbird_Ring', 0, 0, 9.4, 4.15, 0.30, m_gold, sm=56, sn=10)
torus_xz('Sunbird_RingGlow', 0, 0, 9.4, 4.15, 0.10, m_goldglow, sm=56, sn=6, ry=2.4)
torus_xz('Sunbird_InnerGlow', 0, 0, 9.4, 2.55, 0.07, m_redglow, sm=40, sn=6, ry=1.6)
for i in range(12):
    a = 2 * math.pi * i / 12
    rr0, rr1 = 4.55, 6.05
    ax, az = rr0 * math.cos(a), 9.4 + rr0 * math.sin(a)
    bx, bz = rr1 * math.cos(a), 9.4 + rr1 * math.sin(a)
    v = Vector((bx - ax, 0, bz - az)); ln = v.length; mid = Vector(((ax + bx) / 2, -0.02, (az + bz) / 2))
    ob = cylinder('SunRay_%d' % i, 0, 0, -ln * 0.5, ln * 0.5, 0.14, 0.05, m_gold, seg=6, tile=0.6)
    q = Vector((0, 0, 1)).rotation_difference(v.normalized())
    ob.matrix_world = Matrix.Translation(mid) @ q.to_matrix().to_4x4()
for i in range(4):
    a = math.pi / 4 + i * math.pi / 2
    bx, bz = 4.15 * math.cos(a), 9.4 + 4.15 * math.sin(a)
    b = sphere('SunBird_%d' % i, bx, -0.14, bz, 0.68, m_gold, seg=10, rings=6, sx=1.85, sy=0.45, sz=0.58)
    b.rotation_euler = (0, -(a + math.pi / 2), 0); b.location = (bx, -0.14, bz)
for i in range(8):
    a = 2 * math.pi * i / 8
    sphere('SunUplight_%d' % i, 6.1 * math.cos(a), 6.1 * math.sin(a), 0.50, 0.14, m_goldglow, seg=8, rings=5)

# ---- 12 culture columns (bronze shafts, red-gold orb capitals) --------------------------------
for k in range(12):
    a = math.radians(15 + 30 * k)
    x, y = 32.0 * math.cos(a), 32.0 * math.sin(a)
    box('CultureBase_%d' % k, x - 0.78, x + 0.78, y - 0.78, y + 0.78, 0.0, 0.95, m_stone_d, tile=1.2)
    cylinder('CultureShaft_%d' % k, x, y, 0.95, 14.6, 0.44, 0.37, m_bronze, seg=12, tile=1.2)
    cylinder('CultureCollar_%d' % k, x, y, 6.4, 6.9, 0.55, 0.52, m_gold, seg=12, tile=0.8)
    cylinder('CultureCollar2_%d' % k, x, y, 11.2, 11.8, 0.60, 0.54, m_gold, seg=12, tile=0.8)
    cylinder('CultureCap_%d' % k, x, y, 14.6, 15.3, 0.64, 0.98, m_bronze, seg=12, tile=0.8)
    sphere('CultureOrb_%d' % k, x, y, 16.15, 0.76, m_goldglow, seg=14, rings=8)
    torus_xz('CultureHalo_%d' % k, x, y, 16.15, 0.98, 0.07, m_gold, sm=18, sn=6)

# ---- twin towers: wider, taller, red-orange-gold LED media facade on front + sides ------------
TOWER = A('glass-skyscraper-tower'); TOWER_M = A('modern-office-skyscraper'); TOWER_G = A('glass-office-building'); TOWER_R = A('mid-rise-office-building')
TOWER_H = A('hong-kong-apartment-tower')
TOWER_CS = A('chinese-garden-pavilion')
tint_asset(TOWER, (0.55, 0.60, 0.72))
PLANTER = A('topiary-ball-tree-planter'); CPLANTER = A('concrete-street-planter'); BENCH = A('wooden-park-bench'); LAMP = A('modern-led-street-light')
HAMMER = A('hanging-basket-planter')
CAMPHOR = A('camphor'); GINKGO = A('ginkgo'); SHRUB = A('shrub'); FLOWERS = A('flowers'); BAMBOO = A('bamboo')
tint_asset(CAMPHOR, (0.74, 0.86, 0.64)); tint_asset(GINKGO, (0.96, 0.86, 0.62)); tint_asset(SHRUB, (0.70, 0.84, 0.60)); tint_asset(BAMBOO, (0.66, 0.80, 0.58))

TW, TD, TH = 28.0, 28.0, 220.0
for ci, cx in enumerate((-16.0, 16.0)):
    cy = 54.0
    place_center(TOWER, cx, cy, z=0.0, sx=TW / 0.475, sy=TD / 0.48, sz=TH / 1.891, name='TwinTower_Core_%d' % ci)
    fx0, fx1 = cx - TW * 0.5, cx + TW * 0.5
    fy = cy - TD * 0.5
    # LED media facade: front + left + right
    led_panel('LED_Front_%d' % ci, 'led_tianfu', cx, fy - 0.55, 15.0, TH + 2.0, TW - 1.6, emission=2.0, tile_v=2.0)
    led_panel('LED_Left_%d' % ci, 'led_tianfu', fx0 - 0.55, cy, 15.0, TH + 2.0, TD - 1.6, emission=1.8, tile_v=2.0, rotz=-90)
    led_panel('LED_Right_%d' % ci, 'led_tianfu', fx1 + 0.55, cy, 15.0, TH + 2.0, TD - 1.6, emission=1.8, tile_v=2.0, rotz=90)
    # silver corner + edge frames + horizontal gold light bands
    for ex in (fx0 - 0.7, fx1 + 0.7):
        box('TowerEdge_%d_%d' % (ci, int(ex * 10)), ex - 0.28, ex + 0.28, fy - 0.9, fy - 0.2, 8.0, TH + 3.5, m_silver, tile=2.6)
    for k, zz in enumerate((28.0, 68.0, 108.0, 148.0, 188.0)):
        box('TowerBand_%d_%d' % (ci, k), fx0 - 0.9, fx1 + 0.9, fy - 1.02, fy - 0.5, zz, zz + 1.1, m_goldglow if k % 2 == 0 else m_silver)
    # tapered glowing crown (narrower stacked silver/glass boxes + gold spire)
    box('Crown1_%d' % ci, fx0 + 2.6, fx1 - 2.6, fy + 2.0, cy + TD * 0.5 - 2.0, TH, TH + 5.0, m_silver, tile=2.6)
    box('Crown2_%d' % ci, fx0 + 5.4, fx1 - 5.4, fy + 5.0, cy + TD * 0.5 - 5.0, TH + 5.0, TH + 10.0, m_glass, tile=2.2)
    box('CrownGlow_%d' % ci, fx0 + 2.4, fx1 - 2.4, fy + 1.82, fy + 1.98, TH + 0.2, TH + 1.4, m_goldglow)
    box('CrownGlow2_%d' % ci, fx0 + 5.2, fx1 - 5.2, fy + 4.82, fy + 4.98, TH + 5.2, TH + 6.2, m_goldglow)
    cylinder('Spire_%d' % ci, cx, cy, TH + 10.0, TH + 20.0, 0.42, 0.12, m_gold, seg=10, tile=1.0)
    sphere('SpireGlow_%d' % ci, cx, cy, TH + 20.4, 0.55, m_redglow, seg=10, rings=6)
    # warm base lobby glow
    box('TowerBaseGlow_%d' % ci, fx0 + 1.5, fx1 - 1.5, fy - 1.1, fy - 0.9, 1.4, 5.4, m_warm)
    # gold vertical accent strips at outer thirds of the front
    for dx in (-TW * 0.36, TW * 0.36):
        box('LEDAccent_%d_%d' % (ci, int(dx)), cx + dx - 0.28, cx + dx + 0.28, fy - 1.06, fy - 0.86, 20.0, TH + 1.0, m_goldglow)

# connecting financial-centre podium + big warm sign
box('Podium_Block', -29.0, 29.0, 42.0, 66.0, 0.0, 14.5, simple_mat('Mat_PodiumGlass', (0.05, 0.06, 0.085), rough=0.12, metal=0.72), tile=2.0)
box('Podium_GlowBand', -29.0, 29.0, 41.8, 41.96, 13.4, 14.6, m_goldglow)
for k in range(8):
    box('Podium_Win_%d' % k, -26.0 + k * 6.6, -21.0 + k * 6.6, 41.86, 41.96, 2.2, 11.5, m_win if k % 3 else m_win2)
sign_auto('tf_towers', 0.0, 41.74, 8.0, 21.0, emission=3.2, name='Neon_TianfuTowers')
box('Podium_CanopyGlow', -20.0, 20.0, 41.62, 41.82, 13.9, 14.5, m_warm)

# ---- classical halls (四川科技馆 left / 锦城艺术宫 right) -------------------------------------
def classical_hall(name, cx, front_y, w, h, depth, signkey, sw):
    x0, x1 = cx - w * 0.5, cx + w * 0.5; y0, y1 = front_y, front_y + depth
    box(name + '_Body', x0, x1, y0, y1, 0.0, h, m_cream, tile=2.2)
    box(name + '_Plinth', x0 - 0.4, x1 + 0.4, y0 - 0.5, y1 + 0.4, 0.0, 1.4, m_stone, tile=1.6)
    n = max(6, int(w / 4.2))
    for i in range(n):
        cxx = x0 + 2.4 + i * (w - 4.8) / (n - 1)
        cylinder('%s_Col_%d' % (name, i), cxx, y0 - 0.35, 1.4, h - 5.6, 0.50, 0.46, m_cream, seg=12, tile=1.2)
        cylinder('%s_ColCap_%d' % (name, i), cxx, y0 - 0.35, h - 5.9, h - 5.4, 0.66, 0.58, m_stone, seg=12, tile=1.0)
    box(name + '_Entablature', x0 - 0.2, x1 + 0.2, y0 - 0.8, y0 + 0.3, h - 5.5, h - 4.3, m_cream, tile=2.0)
    rz0 = h - 0.2; rz1 = h + 4.8; ex, ey = 1.8, 1.8; ridge_x = w * 0.28
    v = [(x0 - ex, y0 - ey, rz0), (x1 + ex, y0 - ey, rz0), (x1 + ex, y1 + ey, rz0), (x0 - ex, y1 + ey, rz0),
         (x0 + w * 0.5 - ridge_x, (y0 + y1) * 0.5, rz1), (x0 + w * 0.5 + ridge_x, (y0 + y1) * 0.5, rz1)]
    add_mesh(name + '_HipRoof', v, [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)], m_redtile, tile=2.4)
    box(name + '_Ridge', x0 + w * 0.5 - ridge_x - 0.4, x0 + w * 0.5 + ridge_x + 0.4, (y0 + y1) * 0.5 - 0.28, (y0 + y1) * 0.5 + 0.28, rz1 - 0.1, rz1 + 0.45, m_redtile, tile=1.6)
    # warm facade wash + lit windows
    for k in range(4):
        wx0 = x0 + 3.0 + k * (w - 8.0) / 3.0
        box('%s_Win_%d' % (name, k), wx0 - 1.6, wx0 + 1.6, y0 - 0.10, y0 - 0.02, 2.6, 7.8, m_win if k % 2 else m_win2)
    sign_auto(signkey, cx, y0 - 0.04, h - 7.4, sw, emission=2.8, name='Sign_' + name)
    box(name + '_Glow', cx - sw * 0.55, cx + sw * 0.55, y0 - 0.12, y0 - 0.06, h - 9.4, h - 9.25, m_warm)
    # warm floodlights at the columns
    for k in range(n):
        cxx = x0 + 2.4 + k * (w - 4.8) / (n - 1)
        sphere('%s_Flood_%d' % (name, k), cxx, y0 - 1.0, 0.35, 0.13, m_goldglow, seg=8, rings=5)


classical_hall('ScienceMuseum', -43.0, 44.0, 32.0, 21.0, 18.0, 'tf_science', 5.8)
classical_hall('ArtPalace', 43.0, 45.0, 30.0, 19.5, 17.0, 'tf_art', 6.4)

# ---- surrounding city block ring (lit windows), so the night skyline is not empty -------------
CITY_RING = [(-64.0, 58.0, 46.0, TOWER_M, 6), (-54.0, 70.0, 34.0, TOWER_R, -4), (58.0, 60.0, 52.0, TOWER_M, 8), (54.0, 72.0, 36.0, TOWER_G, 4),
             (-36.0, 76.0, 44.0, TOWER_H, 0), (36.0, 78.0, 48.0, TOWER_H, 0), (0.0, 82.0, 40.0, TOWER_M, 0), (-70.0, 36.0, 38.0, TOWER_R, -8),
             (70.0, 38.0, 40.0, TOWER_G, 8), (-70.0, 12.0, 30.0, TOWER_R, -6), (70.0, 14.0, 32.0, TOWER_R, 6)]
for i, (tx, ty, th, ast, rz) in enumerate(CITY_RING):
    place_center(ast, tx, ty, z=0.0, target_h=th, rotz=rz, name='CityTower_%d' % i)
    # lit window bands on the tower face toward the plaza
    ww = 10.0 + (i % 3) * 3.0
    for k in range(4):
        zz = 6.0 + k * th * 0.20 + (i % 2) * 3.0
        box('CityWin_%d_%d' % (i, k), tx - ww * 0.7, tx + ww * 0.7, ty - ww - 0.55, ty - ww - 0.40, zz, zz + 1.5, m_win if (i + k) % 3 else m_win2)
    box('CityCrown_%d' % i, tx - ww * 0.55, tx + ww * 0.55, ty - ww - 0.55, ty - ww - 0.40, th - 2.4, th - 0.8, m_goldglow if i % 2 else m_warm)

# ---- name stone 「天府广场」 + metro entrance ---------------------------------------------------
box('NameStone_Base', -7.0, 0.6, -38.2, -35.8, 0.0, 0.48, m_stone_d, tile=1.4)
box('NameStone_Body', -6.4, 0.0, -37.5, -36.3, 0.48, 2.95, tex_mat('Mat_NameStone', 'stone_tiles_02', tint=(0.88, 0.84, 0.78)), tile=1.8)
box('NameStone_Cap', -6.7, 0.3, -37.75, -36.05, 2.95, 3.22, m_stone_d, tile=1.4)
sign_auto('tf_plaza', -3.2, -37.54, 1.78, 5.6, emission=1.7, name='Sign_TianfuSquare')
MX, MY = 26.0, -29.0
box('Metro_Glass', MX - 3.6, MX + 3.6, MY - 2.0, MY + 2.0, 0.06, 3.25, m_glass, tile=1.5)
for dx in (-3.6, 3.6):
    for dy in (-2.0, 2.0):
        box('Metro_Post_%d_%d' % (int(dx * 10), int(dy * 10)), MX + dx - 0.12, MX + dx + 0.12, MY + dy - 0.12, MY + dy + 0.12, 0.0, 3.3, m_metal, tile=1.0)
box('Metro_Roof', MX - 4.3, MX + 4.3, MY - 2.7, MY + 2.7, 3.25, 3.62, m_metal, tile=1.6)
box('Metro_RoofGlow', MX - 4.0, MX + 4.0, MY - 2.45, MY - 2.30, 3.02, 3.22, m_warm)
box('Metro_InnerWarm', MX - 3.2, MX + 3.2, MY - 0.15, MY - 0.02, 0.2, 2.9, m_warm)
sign_auto('tf_metro', MX, MY - 2.03, 2.15, 3.3, emission=2.8, name='Sign_Metro')
box('Metro_MarkerPost', MX - 5.2, MX - 4.7, MY - 2.0, MY - 1.5, 0.0, 4.4, m_metal, tile=1.0)
box('Metro_Marker', MX - 5.55, MX - 4.35, MY - 2.12, MY - 2.0, 3.9, 5.3, m_redglow, tile=1.0)
sign_auto('tf_exit', MX + 5.4, MY - 2.05, 2.2, 1.8, emission=2.6, name='Sign_Exit')

# ---- trees, planters, warm lamps, benches around the rings -----------------------------------
for i, ang in enumerate([20, 50, 78, 102, 130, 160, 200, 225, 318, 340]):
    a = math.radians(ang)
    rad = 39.5
    place_center(CAMPHOR if i % 4 else GINKGO, rad * math.cos(a), rad * math.sin(a), z=0.03, target_h=9.4 + (i % 3) * 0.9, rotz=i * 47, name='PlazaTree_%d' % i)
for i, ang in enumerate([30, 60, 120, 150, 210, 240, 300, 330]):
    a = math.radians(ang)
    place_center(PLANTER, 22.0 * math.cos(a), 22.0 * math.sin(a), z=0.055, target_h=1.75, name='Topiary_%d' % i)
for i, ang in enumerate([20, 55, 125, 160, 200, 235, 305, 340]):
    a = math.radians(ang)
    place_center(CPLANTER, 31.0 * math.cos(a), 31.0 * math.sin(a), z=0.06, target_h=1.05, name='CPlanter_%d' % i)
for i, ang in enumerate([168, 192, 200, 214, 326, 334, 8, 24]):
    a = math.radians(ang)
    place_center(BENCH, 36.6 * math.cos(a), 36.6 * math.sin(a), z=0.06, target_w=1.9, rotz=math.degrees(a) - 90, name='Bench_%d' % i)
for i, ang in enumerate([12, 44, 88, 132, 164, 196, 228, 272, 316, 348]):
    a = math.radians(ang)
    lx, ly = 42.6 * math.cos(a), 42.6 * math.sin(a)
    place_center(LAMP, lx, ly, z=0.06, target_h=6.4, rotz=math.degrees(a) + 90, name='Lamp_%d' % i)
    sphere('LampGlow_%d' % i, lx, ly - 0.55, 6.42, 0.24, m_warm, seg=8, rings=6)
for i, (hx, hy) in enumerate([(-19.0, -23.0), (19.0, -23.0), (-38.0, -18.0), (38.0, -18.0)]):
    place_center(HAMMER, hx, hy, z=0.06, target_h=3.6, name='BasketTree_%d' % i)
for i, (fx, fy) in enumerate([(-30.0, -22.0), (30.0, -22.0), (-46.0, 6.0), (46.0, 8.0), (-25.0, -38.0), (25.0, -38.0)]):
    place_center(SHRUB, fx, fy, z=0.05, target_h=1.1, rotz=i * 40, name='Shrub_%d' % i)
    place_center(FLOWERS, fx + 1.3, fy + 0.5, z=0.05, target_h=0.42, rotz=i * 30, name='Flowers_%d' % i)

finish(SLUG)
