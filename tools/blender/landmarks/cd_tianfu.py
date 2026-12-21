# -*- coding: utf-8 -*-
"""cd_tianfu.glb — 天府广场 / 双子塔 (Tianfu Square & Twin Towers, Chengdu).
mint.gg CC0 twin glass towers + office backdrop + planters/lights/benches + Poly Haven CC0 stone PBR
+ procedural circular plaza, Sun-and-Immortal-Bird sculpture, musical fountain, 12 culture columns, metro entrance, LED strips.
Run: blender -b --factory-startup -P tools/blender/landmarks/cd_tianfu.py
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cd_common import *

reset()
SLUG = 'cd_tianfu'

m_plaza = tex_mat('Mat_PlazaGranite', 'stone_tiles_02', tint=(0.94, 0.91, 0.86))
m_dark = tex_mat('Mat_DarkStone', 'cobblestone_floor_08', tint=(0.55, 0.55, 0.56))
m_band = tex_mat('Mat_GoldStoneBand', 'stone_tiles_02', tint=(1.25, 0.98, 0.66))
m_stone = simple_mat('Mat_Stone', (0.36, 0.35, 0.33), rough=0.8)
m_stone_d = simple_mat('Mat_StoneDark', (0.12, 0.12, 0.13), rough=0.8)
m_cream = tex_mat('Mat_CreamFacade', 'stone_tiles_02', tint=(1.55, 1.42, 1.18))
m_redtile = tex_mat('Mat_RedRoof', 'grey_roof_tiles', tint=(1.9, 0.62, 0.42))
m_metal = simple_mat('Mat_DarkMetal', (0.05, 0.055, 0.065), rough=0.4, metal=0.8)
m_glass = simple_mat('Mat_CanopyGlass', (0.06, 0.11, 0.17), rough=0.1, metal=0.72)
m_bronze = simple_mat('Mat_Bronze', (0.25, 0.15, 0.07), rough=0.42, metal=0.8)
m_gold = simple_mat('Mat_Gold', (0.95, 0.66, 0.22), rough=0.24, metal=0.95)
m_warm = glow_mat('Mat_WarmStrip', (1.0, 0.68, 0.34), 6.5)
m_goldglow = glow_mat('Mat_GoldGlow', (1.0, 0.76, 0.34), 7.0)
m_cyan = glow_mat('Mat_CyanLED', (0.18, 0.80, 1.0), 8.0)
m_mag = glow_mat('Mat_MagentaLED', (1.0, 0.22, 0.62), 8.0)
m_white = glow_mat('Mat_WhiteLED', (0.92, 0.95, 1.0), 8.0)
m_jet = glow_mat('Mat_FountainJet', (0.72, 0.86, 1.0), 2.2)

# ---- mesh helpers -----------------------------------------------------------------------------
def disc(name, cx, cy, z, r, mat, tile=2.0, seg=64, r0=0.0):
    verts = []
    uvs = []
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
        faces = []
        for i in range(seg):
            j = (i + 1) % seg
            faces.append((i, j, seg + j, seg + i))
    return add_mesh(name, verts, faces, mat, uv=uvs)


def ring_wall(name, cx, cy, r0, r1, z0, z1, mat, tile=1.4, seg=56):
    verts = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        ca, sa = math.cos(a), math.sin(a)
        verts += [(cx + r0 * ca, cy + r0 * sa, z0), (cx + r1 * ca, cy + r1 * sa, z0),
                  (cx + r1 * ca, cy + r1 * sa, z1), (cx + r0 * ca, cy + r0 * sa, z1)]
    faces = []
    for i in range(seg):
        j = (i + 1) % seg
        a, b = i * 4, j * 4
        faces += [(a + 1, b + 1, b + 2, a + 2), (a + 3, b + 3, b + 0, a + 0), (a + 2, b + 2, b + 3, a + 3), (a + 0, b + 0, b + 1, a + 1)]
    return add_mesh(name, verts, faces, mat, tile=tile)


def torus_xz(name, cx, cy, cz, R, r, mat, sm=40, sn=8, ry=1.0):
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
for i, (r0, r1) in enumerate([(18.6, 19.4), (24.4, 25.2), (30.4, 31.2), (39.0, 39.8)]):
    disc('Plaza_Band_%d' % i, 0, 0, 0.055, r1, m_band, tile=2.0, seg=72, r0=r0)
disc('Plaza_GlowRing', 0, 0, 0.062, 43.9, m_goldglow, tile=2.0, seg=72, r0=43.55)
disc('Plaza_GlowRing2', 0, 0, 0.062, 19.1, m_goldglow, tile=2.0, seg=72, r0=18.85)

# ---- fountain pool ring + water + jets --------------------------------------------------------
disc('Fountain_Water', 0, 0, 0.36, 14.5, simple_mat('Mat_FountainWater', (0.012, 0.036, 0.055), rough=0.06, spec=0.95), tile=2.0, seg=72)
ring_wall('Fountain_Rim', 0, 0, 14.3, 15.2, 0.0, 0.78, m_stone, tile=1.6, seg=64)
disc('Fountain_RimTop', 0, 0, 0.80, 15.35, m_stone_d, tile=1.6, seg=64, r0=14.2)
for i in range(12):
    a = 2 * math.pi * (i + 0.5) / 12
    jx, jy = 10.6 * math.cos(a), 10.6 * math.sin(a)
    h = 5.4 + 2.6 * (0.5 + 0.5 * math.sin(i * 1.9))
    cylinder('FountainJet_%d' % i, jx, jy, 0.36, h, 0.20, 0.07, m_jet, seg=8, tile=1.0, caps=True)
    sphere('FountainSpray_%d' % i, jx, jy, h + 0.15, 0.34, m_jet, seg=8, rings=6)
# little rim uplights
for i in range(24):
    a = 2 * math.pi * i / 24
    sphere('RimLight_%d' % i, 15.0 * math.cos(a), 15.0 * math.sin(a), 0.86, 0.10, m_goldglow, seg=8, rings=5)

# ---- Sun & Immortal Bird sculpture ------------------------------------------------------------
cylinder('Sunbird_Pedestal', 0, 0, 0.36, 1.35, 5.2, 4.6, m_stone, seg=24, tile=1.8)
cylinder('Sunbird_Stele', 0, 0, 1.35, 5.4, 1.7, 1.15, tex_mat('Mat_RedGranite', 'stone_tiles_02', tint=(1.2, 0.68, 0.52)), seg=16, tile=1.5)
cylinder('Sunbird_Capital', 0, 0, 5.3, 5.9, 2.2, 1.4, m_gold, seg=16, tile=1.0)
torus_xz('Sunbird_Ring', 0, 0, 8.6, 3.7, 0.26, m_gold, sm=48, sn=10)
torus_xz('Sunbird_RingGlow', 0, 0, 8.6, 3.7, 0.085, m_goldglow, sm=48, sn=6, ry=2.6)
# 12 sun rays around the ring
for i in range(12):
    a = 2 * math.pi * i / 12
    rr0, rr1 = 4.05, 5.35
    ax, az = rr0 * math.cos(a), 8.6 + rr0 * math.sin(a)
    bx, bz = rr1 * math.cos(a), 8.6 + rr1 * math.sin(a)
    v = Vector((bx - ax, 0, bz - az)); ln = v.length; mid = Vector(((ax + bx) / 2, -0.02, (az + bz) / 2))
    ob = cylinder('SunRay_%d' % i, 0, 0, -ln * 0.5, ln * 0.5, 0.12, 0.045, m_gold, seg=6, tile=0.6)
    q = Vector((0, 0, 1)).rotation_difference(v.normalized())
    ob.matrix_world = Matrix.Translation(mid) @ q.to_matrix().to_4x4()
# 4 immortal birds chasing the sun around the ring (flattened gold ellipsoids, tangent aligned)
for i in range(4):
    a = math.pi / 4 + i * math.pi / 2
    bx, bz = 3.7 * math.cos(a), 8.6 + 3.7 * math.sin(a)
    b = sphere('SunBird_%d' % i, bx, -0.12, bz, 0.62, m_gold, seg=10, rings=6, sx=1.75, sy=0.45, sz=0.55)
    b.rotation_euler = (0, -(a + math.pi / 2), 0)
    b.location = (bx, -0.12, bz)
# soft warm uplights at the pedestal base
for i in range(6):
    a = 2 * math.pi * i / 6
    sphere('SunUplight_%d' % i, 5.7 * math.cos(a), 5.7 * math.sin(a), 0.46, 0.13, m_goldglow, seg=8, rings=5)

# ---- 12 culture columns (bronze columns with glowing orb capitals) ----------------------------
for k in range(12):
    a = math.radians(15 + 30 * k)
    x, y = 32.0 * math.cos(a), 32.0 * math.sin(a)
    box('CultureBase_%d' % k, x - 0.72, x + 0.72, y - 0.72, y + 0.72, 0.0, 0.9, m_stone_d, tile=1.2)
    cylinder('CultureShaft_%d' % k, x, y, 0.9, 14.2, 0.42, 0.36, m_bronze, seg=12, tile=1.2)
    cylinder('CultureCollar_%d' % k, x, y, 10.5, 11.1, 0.62, 0.56, m_gold, seg=12, tile=0.8)
    cylinder('CultureCap_%d' % k, x, y, 14.2, 14.9, 0.62, 0.95, m_bronze, seg=12, tile=0.8)
    sphere('CultureOrb_%d' % k, x, y, 15.75, 0.74, m_goldglow, seg=14, rings=8)
    torus_xz('CultureHalo_%d' % k, x, y, 15.75, 0.95, 0.07, m_gold, sm=18, sn=6)

# ---- assets: twin towers, backdrop, halls, furniture ------------------------------------------
TOWER = A('glass-skyscraper-tower')
TOWER_M = A('modern-office-skyscraper')
TOWER_G = A('glass-office-building')
PLANTER = A('topiary-ball-tree-planter')
CPLANTER = A('concrete-street-planter')
BENCH = A('wooden-park-bench')
LAMP = A('modern-led-street-light')
HANG = A('hanging-basket-planter')

for ci, cx in enumerate((-15.0, 15.0)):
    place_center(TOWER, cx, 54.0, z=0.0, sx=44.0, sy=44.0, sz=116.3, name='TwinTower_%d' % ci)
    fy = 54.0 - 10.55
    # vertical LED facade strips (cyan / gold / magenta) + horizontal floor bands
    for k, dx in enumerate((-8.0, -4.0, 0.0, 4.0, 8.0)):
        mat = [m_cyan, m_goldglow, m_mag, m_goldglow, m_cyan][k]
        box('TowerLED_%d_%d' % (ci, k), cx + dx - 0.28, cx + dx + 0.28, fy - 0.28, fy + 0.08, 12.0, 216.0, mat)
    for k, zz in enumerate((36.0, 72.0, 108.0, 144.0, 180.0, 208.0)):
        box('TowerBand_%d_%d' % (ci, k), cx - 10.6, cx + 10.6, fy - 0.20, fy + 0.10, zz, zz + 0.55, m_white if k % 2 else m_goldglow)
    box('TowerCrown_%d' % ci, cx - 10.9, cx + 10.9, fy - 0.35, fy + 0.10, 216.4, 218.2, m_goldglow)
    box('TowerBaseGlow_%d' % ci, cx - 10.6, cx + 10.6, fy - 0.3, fy + 0.1, 2.0, 3.0, m_warm)

# connecting financial-centre podium + sign
box('Podium_Block', -27.0, 27.0, 42.0, 64.0, 0.0, 13.5, simple_mat('Mat_PodiumGlass', (0.045, 0.07, 0.10), rough=0.12, metal=0.7), tile=2.0)
box('Podium_GlowBand', -27.0, 27.0, 41.85, 41.96, 12.6, 13.4, m_goldglow)
sign_auto('tf_towers', 0.0, 41.80, 8.2, 17.0, emission=3.0, name='Neon_TianfuTowers')
box('Podium_WarmLobby', -18.0, 18.0, 41.82, 41.90, 0.5, 3.6, m_warm)

# background office towers
for i, (tx, ty, th, tw, rzz) in enumerate([(-54.0, 56.0, 52.0, 0, -8), (56.0, 58.0, 60.0, 0, 8), (-36.0, 70.0, 44.0, 0, 0), (38.0, 72.0, 48.0, 0, 0)]):
    place_center(TOWER_M if i % 2 == 0 else TOWER_G, tx, ty, z=0.0, target_h=th, rotz=rzz, name='BackOffice_%d' % i)

# classical halls flanking the square (四川科技馆 / 锦城艺术宫)
def classical_hall(name, cx, front_y, w, h, depth, signkey, sw):
    x0, x1 = cx - w * 0.5, cx + w * 0.5
    y0, y1 = front_y, front_y + depth
    box(name + '_Body', x0, x1, y0, y1, 0.0, h, m_cream, tile=2.2)
    box(name + '_Plinth', x0 - 0.4, x1 + 0.4, y0 - 0.5, y1 + 0.4, 0.0, 1.4, m_stone, tile=1.6)
    # colonnade
    n = max(6, int(w / 4.2))
    for i in range(n):
        cxx = x0 + 2.4 + i * (w - 4.8) / (n - 1)
        cylinder('%s_Col_%d' % (name, i), cxx, y0 - 0.35, 1.4, h - 5.6, 0.50, 0.46, m_cream, seg=12, tile=1.2)
        cylinder('%s_ColCap_%d' % (name, i), cxx, y0 - 0.35, h - 5.9, h - 5.4, 0.66, 0.58, m_stone, seg=12, tile=1.0)
    box(name + '_Entablature', x0 - 0.2, x1 + 0.2, y0 - 0.8, y0 + 0.3, h - 5.5, h - 4.3, m_cream, tile=2.0)
    # red hip roof
    rz0 = h - 0.2; rz1 = h + 4.6
    ex, ey = 1.8, 1.8
    ridge_x = w * 0.28
    v = [(x0 - ex, y0 - ey, rz0), (x1 + ex, y0 - ey, rz0), (x1 + ex, y1 + ey, rz0), (x0 - ex, y1 + ey, rz0),
         (x0 + w * 0.5 - ridge_x, (y0 + y1) * 0.5, rz1), (x0 + w * 0.5 + ridge_x, (y0 + y1) * 0.5, rz1)]
    f = [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)]
    add_mesh(name + '_HipRoof', v, f, m_redtile, tile=2.4)
    box(name + '_Ridge', x0 + w * 0.5 - ridge_x - 0.4, x0 + w * 0.5 + ridge_x + 0.4, (y0 + y1) * 0.5 - 0.28, (y0 + y1) * 0.5 + 0.28, rz1 - 0.1, rz1 + 0.45, m_redtile, tile=1.6)
    sign_auto(signkey, cx, y0 - 0.04, h - 7.4, sw, emission=2.6, name='Sign_' + name)
    box(name + '_Glow', cx - sw * 0.55, cx + sw * 0.55, y0 - 0.12, y0 - 0.06, h - 9.4, h - 9.25, m_warm)


classical_hall('ScienceMuseum', -46.0, 46.0, 32.0, 21.0, 18.0, 'tf_science', 5.8)
classical_hall('ArtPalace', 46.0, 47.0, 30.0, 19.0, 17.0, 'tf_art', 6.4)

# ---- name stone 「天府广场」 on the left front -------------------------------------------------
box('NameStone_Base', -33.0, -25.4, -36.2, -33.8, 0.0, 0.48, m_stone_d, tile=1.4)
box('NameStone_Body', -32.4, -26.0, -35.5, -34.3, 0.48, 2.95, tex_mat('Mat_NameStone', 'stone_tiles_02', tint=(0.88, 0.86, 0.82)), tile=1.8)
box('NameStone_Cap', -32.7, -25.7, -35.75, -34.05, 2.95, 3.22, m_stone_d, tile=1.4)
sign_auto('tf_plaza', -29.2, -35.53, 1.78, 5.6, emission=1.6, name='Sign_TianfuSquare')

# ---- metro entrance (glass canopy + signage) ---------------------------------------------------
mx, my = 27.0, -31.0
box('Metro_Glass', mx - 3.6, mx + 3.6, my - 2.0, my + 2.0, 0.06, 3.25, m_glass, tile=1.5)
for dx in (-3.6, 3.6):
    for dy in (-2.0, 2.0):
        box('Metro_Post_%d_%d' % (int(dx * 10), int(dy * 10)), mx + dx - 0.12, mx + dx + 0.12, my + dy - 0.12, my + dy + 0.12, 0.0, 3.3, m_metal, tile=1.0)
box('Metro_Roof', mx - 4.3, mx + 4.3, my - 2.7, my + 2.7, 3.25, 3.62, m_metal, tile=1.6)
box('Metro_RoofGlow', mx - 4.0, mx + 4.0, my - 2.45, my - 2.30, 3.02, 3.22, m_warm)
box('Metro_InnerWarm', mx - 3.2, mx + 3.2, my - 0.15, my - 0.02, 0.2, 2.9, m_warm)
sign_auto('tf_metro', mx, my - 2.03, 2.15, 3.3, emission=2.8, name='Sign_Metro')
box('Metro_MarkerPost', mx - 5.2, mx - 4.7, my - 2.0, my - 1.5, 0.0, 4.4, m_metal, tile=1.0)
box('Metro_Marker', mx - 5.55, mx - 4.35, my - 2.12, my - 2.0, 3.9, 5.3, m_cyan, tile=1.0)
sign_auto('tf_exit', mx + 5.4, my - 2.05, 2.2, 1.8, emission=2.6, name='Sign_Exit')

# ---- street furniture around the rings --------------------------------------------------------
for i, ang in enumerate([30, 60, 120, 150, 210, 240, 300, 330]):
    a = math.radians(ang)
    place_center(PLANTER, 23.5 * math.cos(a), 23.5 * math.sin(a), z=0.055, target_h=1.75, name='Topiary_%d' % i)
for i, ang in enumerate([20, 55, 125, 160, 200, 235, 305, 340]):
    a = math.radians(ang)
    place_center(CPLANTER, 36.5 * math.cos(a), 36.5 * math.sin(a), z=0.06, target_h=1.05, name='CPlanter_%d' % i)
for i, ang in enumerate([168, 192, 200, 213, 334, 346, 14, 28]):
    a = math.radians(ang)
    place_center(BENCH, 37.6 * math.cos(a), 37.6 * math.sin(a), z=0.06, target_w=1.9, rotz=math.degrees(a) - 90, name='Bench_%d' % i)
for i, ang in enumerate([18, 50, 130, 162, 198, 230, 310, 342]):
    a = math.radians(ang)
    place_center(LAMP, 42.2 * math.cos(a), 42.2 * math.sin(a), z=0.06, target_h=6.2, rotz=math.degrees(a) + 90, name='Lamp_%d' % i)
    sphere('LampGlow_%d' % i, 42.2 * math.cos(a), 42.2 * math.sin(a) - 0.55, 6.25, 0.22, m_warm, seg=8, rings=6)
for i, (hx, hy) in enumerate([(-19.0, -25.0), (19.0, -25.0), (-42.0, -18.0), (42.0, -18.0)]):
    place_center(HANG, hx, hy, z=0.06, target_h=3.6, name='BasketTree_%d' % i)

finish(SLUG)
