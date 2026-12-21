# -*- coding: utf-8 -*-
"""cd_global_center.glb — 新世纪环球中心 (New Century Global Center, Chengdu).
mint.gg CC0 modern shopping mall (scaled to a 360 m × 120 m × 88 m mega-mall) + mall wings + office backdrop
+ Poly Haven CC0 stone PBR + procedural glass facade mullions, wave roofline, glowing ribbed dome, golden sign,
entrance canopies, fountain plaza, palm planters & LED lighting.
Run: blender -b --factory-startup -P tools/blender/landmarks/cd_global_center.py
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cd_common import *

reset()
SLUG = 'cd_global_center'

m_dark = tex_mat('Mat_DarkApron', 'cobblestone_floor_08', tint=(0.50, 0.50, 0.54))
m_pave = tex_mat('Mat_PlazaPave', 'stone_tiles_02', tint=(0.94, 0.91, 0.86))
m_stone = simple_mat('Mat_Stone', (0.33, 0.32, 0.30), rough=0.82)
m_silver = simple_mat('Mat_SilverClad', (0.66, 0.69, 0.73), rough=0.34, metal=0.65)
m_metal = simple_mat('Mat_DarkMetal', (0.045, 0.05, 0.06), rough=0.4, metal=0.8)
m_glass = simple_mat('Mat_DomeGlass', (0.055, 0.125, 0.21), rough=0.07, metal=0.78)
m_warm = glow_mat('Mat_WarmStrip', (1.0, 0.68, 0.36), 6.5)
m_gold = glow_mat('Mat_GoldGlow', (1.0, 0.76, 0.34), 8.0)
m_cyan = glow_mat('Mat_CyanLED', (0.16, 0.78, 1.0), 8.0)
m_mag = glow_mat('Mat_MagentaLED', (1.0, 0.22, 0.62), 8.0)
m_white = glow_mat('Mat_WhiteLED', (0.90, 0.94, 1.0), 8.0)
m_jet = glow_mat('Mat_FountainJet', (0.70, 0.86, 1.0), 2.4)
m_palm_leaf = simple_mat('Mat_PalmLeaf', (0.07, 0.16, 0.05), rough=0.6)

# ---- ground / plaza ---------------------------------------------------------------------------
plane('Ground_Base', -200, 200, -95, 150, -0.02, m_dark, tile=5.0)
plane('Plaza_Pave', -84, 84, -80, -13.6, 0.0, m_pave, tile=3.2)
box('Plaza_Kerb', -84.5, 84.5, -14.0, -13.6, 0.0, 0.16, m_stone, tile=1.8)

# ---- assets -----------------------------------------------------------------------------------
MALL = A('modern-shopping-mall')
MALL2 = A('shopping-mall-building')
TOWER = A('glass-office-building')
TOWER2 = A('modern-office-building')
PLANTER = A('concrete-street-planter')
BALL = A('topiary-ball-tree-planter')
BENCH = A('wooden-park-bench')
LAMP = A('modern-led-street-light')
CART = A('street-food-cart')
UMB = A('patio-umbrella')
TEA_TABLE = A('chinese-tea-table')
STOOL = A('chinese-wooden-stool')
tint_asset(MALL, (0.50, 0.66, 0.86))
tint_asset(MALL2, (0.56, 0.70, 0.86))

# ---- mega mall body: 360 x 120 x 88 m main hall + two 150 m wings ------------------------------
FX = -14.0  # front facade y
place_center(MALL, 0.0, FX + 60.0, 0.0, sx=360.0 / MALL.w, sy=120.0 / MALL.d, sz=88.0 / MALL.h, name='MegaMall_MainHall')
for i, sx_ in enumerate((-1, 1)):
    place_center(MALL2, sx_ * 104.0, FX + 62.0, 0.0, sx=150.0 / MALL2.w, sy=118.0 / MALL2.d, sz=72.0 / MALL2.h, name='MegaMall_Wing_%d' % i)

# ---- silver glass-curtain mullions + horizontal bands on the main facade ----------------------
for k in range(28):
    xx = -172.2 + k * 12.75
    box('Mullion_%d' % k, xx - 0.26, xx + 0.26, FX - 0.34, FX - 0.04, 4.5, 88.0, m_silver, tile=2.4)
for k, zz in enumerate((17.5, 35.5, 53.5, 71.5, 84.0)):
    box('FacadeBand_%d' % k, -178.0, 178.0, FX - 0.38, FX - 0.06, zz, zz + 0.95, m_silver, tile=2.4)
# vertical LED accent fins every 4 bays
for k, xx in enumerate((-170.0, -119.0, -68.0, 68.0, 119.0, 170.0)):
    box('FacadeLED_%d' % k, xx - 0.32, xx + 0.32, FX - 0.50, FX - 0.16, 5.0, 88.0, [m_cyan, m_mag, m_gold, m_gold, m_mag, m_cyan][k])
# entrance-level warm lobby glazing bands on both wings
for i, (xa, xb) in enumerate([(-170.0, -36.0), (36.0, 170.0)]):
    box('WingLobbyGlow_%d' % i, xa, xb, FX - 2.25, FX - 2.1, 1.2, 4.6, m_warm)
    box('WingBand_%d' % i, xa, xb, FX - 2.3, FX - 2.0, 62.0, 63.0, m_gold)

# ---- wave roofline (smooth sinusoidal parapet + golden LED crown) -----------------------------
for i in range(72):
    x0 = -180.0 + i * 5.0
    x1 = x0 + 5.0
    zt = 88.0 + 4.8 + 3.8 * math.sin(i * 0.26 + 0.4)
    zt2 = 88.0 + 4.8 + 3.8 * math.sin((i + 1) * 0.26 + 0.4)
    zm = max(zt, zt2) + 0.1
    box('WaveRoof_%d' % i, x0 - 0.06, x1 + 0.06, FX - 0.9, FX + 0.6, 84.0, zm, m_silver, tile=2.4)
    box('WaveGlow_%d' % i, x0 - 0.06, x1 + 0.06, FX - 1.05, FX - 0.86, zt - 0.14, zt + 0.26, m_gold)
for sgn in (-1, 1):
    for i in range(22):
        xa = sgn * (30.0 + i * 5.0)
        xb = xa + sgn * 5.0
        zt = 72.0 + 3.4 + 2.6 * math.sin(i * 0.30 + 0.8)
        zt2 = 72.0 + 3.4 + 2.6 * math.sin((i + 1) * 0.30 + 0.8)
        x0, x1 = min(xa, xb), max(xa, xb)
        box('WingWave_%d_%d' % (sgn, i), x0 - 0.06, x1 + 0.06, FX - 2.35, FX - 1.5, 69.0, max(zt, zt2) + 0.1, m_silver, tile=2.4)
        box('WingWaveGlow_%d_%d' % (sgn, i), x0 - 0.06, x1 + 0.06, FX - 2.50, FX - 2.34, zt - 0.12, zt + 0.22, m_cyan if sgn < 0 else m_mag)

# ---- glowing ribbed glass dome protruding from the roof ---------------------------------------
DCX, DCY, DCZ, DRX, DRY, DRZ = 34.0, FX + 54.0, 86.5, 56.0, 36.0, 23.0
verts = []
seg, rings = 28, 8
verts.append((DCX, DCY, DCZ + DRZ))  # apex
for r in range(1, rings + 1):
    th = (math.pi * 0.5) * r / rings
    for s in range(seg):
        ph = 2 * math.pi * s / seg
        verts.append((DCX + DRX * math.sin(th) * math.cos(ph), DCY + DRY * math.sin(th) * math.sin(ph), DCZ + DRZ * math.cos(th)))
faces = []
for s in range(seg):
    faces.append((0, 1 + s, 1 + (s + 1) % seg))
for r in range(1, rings):
    b0 = 1 + (r - 1) * seg; b1 = 1 + r * seg
    for s in range(seg):
        s2 = (s + 1) % seg
        faces.append((b0 + s, b1 + s, b1 + s2, b0 + s2))
add_mesh('Dome_Glass', verts, faces, m_glass, tile=2.0, smooth=True)
# glowing meridian ribs + base ring
def tube(name, pts, r, mat):
    for j in range(len(pts) - 1):
        a = Vector(pts[j]); b = Vector(pts[j + 1]); v = b - a; ln = v.length; mid = (a + b) * 0.5
        ob = cylinder('%s_%d' % (name, j), 0, 0, -ln * 0.5 - 0.12, ln * 0.5 + 0.12, r, r, mat, seg=6, tile=0.8)
        q = Vector((0, 0, 1)).rotation_difference(v.normalized())
        ob.matrix_world = Matrix.Translation(mid) @ q.to_matrix().to_4x4()

for k in range(7):
    ph = math.radians(-90 + k * 30)
    pts = []
    for r in range(0, rings + 1):
        th = (math.pi * 0.5) * r / rings + 0.04
        pts.append((DCX + DRX * math.sin(th) * math.cos(ph), DCY + DRY * math.sin(th) * math.sin(ph), DCZ + DRZ * math.cos(th) + 0.18))
    tube('DomeRib_%d' % k, pts, 0.30, m_white if k % 2 else m_cyan)
# dome base ring glow
ring_pts = [(DCX + (DRX + 0.2) * math.cos(2 * math.pi * i / 28), DCY + (DRY + 0.2) * math.sin(2 * math.pi * i / 28), DCZ + 0.35) for i in range(29)]
tube('DomeBaseGlow', ring_pts, 0.36, m_gold)

# ---- golden 「环球中心 GLOBAL CENTER」 sign + wing signs ---------------------------------------
box('SignBoard_Frame', -33.5, 33.5, FX - 0.72, FX - 0.2, 53.6, 71.4, m_metal, tile=2.0)
sign_auto('gc_global', 0.0, FX - 0.82, 62.5, 62.0, emission=3.6, name='Sign_GlobalCenter')
box('SignBoard_TopLED', -33.2, 33.2, FX - 0.92, FX - 0.74, 71.4, 71.85, m_gold)
box('SignBoard_BotLED', -33.2, 33.2, FX - 0.92, FX - 0.74, 53.15, 53.6, m_gold)
sign_auto('gc_water', 104.0, FX - 2.36, 47.0, 19.0, emission=3.2, name='Sign_ParadiseIsland')
sign_auto('gc_mall', -104.0, FX - 2.36, 43.0, 17.0, emission=3.0, name='Sign_GlobalMall')
box('WingSignFrame_L', -114.0, -94.0, FX - 2.34, FX - 2.05, 38.6, 47.4, m_metal, tile=2.0)
box('WingSignFrame_R', 93.5, 114.5, FX - 2.34, FX - 2.05, 43.6, 50.4, m_metal, tile=2.0)

# ---- three entrance canopies + warm door glass -------------------------------------------------
for ci, cxx in enumerate((-62.0, 0.0, 62.0)):
    box('Canopy_Roof_%d' % ci, cxx - 15.0, cxx + 15.0, FX - 10.0, FX, 8.3, 8.95, m_silver, tile=2.0)
    box('Canopy_FasciaGlow_%d' % ci, cxx - 15.0, cxx + 15.0, FX - 10.14, FX - 9.98, 8.42, 8.72, m_gold)
    for k, dx in enumerate((-13.8, -4.6, 4.6, 13.8)):
        box('CanopyCol_%d_%d' % (ci, k), cxx + dx - 0.24, cxx + dx + 0.24, FX - 9.6, FX - 9.12, 0.0, 8.32, m_metal, tile=1.4)
    box('CanopyUnderGlow_%d' % ci, cxx - 13.5, cxx + 13.5, FX - 8.4, FX - 6.8, 8.08, 8.26, m_warm)
    box('DoorLobbyGlow_%d' % ci, cxx - 9.0, cxx + 9.0, FX - 0.5, FX - 0.36, 0.25, 6.4, m_warm)
    for k, dx in enumerate((-9.1, 0.0, 9.1)):
        box('DoorMullion_%d_%d' % (ci, k), cxx + dx - 0.11, cxx + dx + 0.11, FX - 0.56, FX - 0.32, 0.2, 6.5, m_metal, tile=1.2)
sign_auto('gc_in', 0.0, FX - 10.2, 8.55, 5.6, emission=2.8, name='Sign_Entrance')
sign_auto('gc_in', -62.0, FX - 10.2, 8.55, 4.6, emission=2.6, name='Sign_Entrance_W')
sign_auto('gc_in', 62.0, FX - 10.2, 8.55, 4.6, emission=2.6, name='Sign_Entrance_E')

# ---- fountain pool in front of the entrance ----------------------------------------------------
PX0, PX1, PY0, PY1 = -27.0, 27.0, -50.0, -36.0
water_plane('PlazaFountain_Water', PX0 + 0.5, PX1 - 0.5, PY0 + 0.5, PY1 - 0.5, 0.10, color=(0.012, 0.034, 0.055), rough=0.05)
for nm, x0, x1, y0, y1 in [('S', PX0, PX1, PY0 - 0.6, PY0), ('N', PX0, PX1, PY1, PY1 + 0.6), ('W', PX0 - 0.6, PX0, PY0 - 0.6, PY1 + 0.6), ('E', PX1, PX1 + 0.6, PY0 - 0.6, PY1 + 0.6)]:
    box('FountainRim_' + nm, x0, x1, y0, y1, 0.0, 0.42, m_stone, tile=1.6)
for i in range(9):
    jx = -23.0 + i * 5.75
    hh = 4.6 + 2.8 * (0.5 + 0.5 * math.sin(i * 1.4 + 0.5))
    cylinder('FountainJet_%d' % i, jx, -43.0, 0.10, hh, 0.22, 0.07, m_jet, seg=8, tile=1.0, caps=True)
    sphere('FountainSpray_%d' % i, jx, -43.0, hh + 0.14, 0.34, m_jet, seg=8, rings=6)
for i in range(10):
    sphere('PoolLight_%d' % i, PX0 + 1.0 + i * (PX1 - PX0 - 2.0) / 9.0, PY1 - 0.9, 0.48, 0.11, m_gold, seg=8, rings=5)
    sphere('PoolLightS_%d' % i, PX0 + 1.0 + i * (PX1 - PX0 - 2.0) / 9.0, PY0 + 0.9, 0.48, 0.11, m_gold, seg=8, rings=5)

# ---- plaza planting, lamps, benches, kiosks ---------------------------------------------------
def palm(name, x, y, h=6.2):
    cylinder(name + '_trunk', x, y, 0.0, h, 0.24, 0.16, tex_mat('Mat_PalmTrunk', 'dark_wooden_planks', tint=(0.9, 0.82, 0.68)), seg=10, tile=0.9)
    for k in range(9):
        a = 2 * math.pi * k / 9 + 0.3
        ln = 2.6 + 0.4 * math.sin(k * 1.7)
        dx, dy = math.cos(a), math.sin(a)
        px, py, pz = x + dx * ln * 0.5, y + dy * ln * 0.5, h + 0.5
        ob = add_mesh('%s_leaf_%d' % (name, k), [(x, y, h), (x + dx * ln - dy * 0.42, y + dy * ln + dx * 0.42, h - 1.3), (x + dx * ln * 1.05, y + dy * ln * 1.05, h - 0.2), (x + dx * ln + dy * 0.42, y + dy * ln - dx * 0.42, h - 1.3)], [(0, 1, 2, 3)], m_palm_leaf, tile=1.0)
    sphere(name + '_crown', x, y, h + 0.1, 0.5, m_palm_leaf, seg=8, rings=5)


for i, (tx, ty) in enumerate([(-76.0, -17.0), (-46.0, -17.0), (-30.0, -17.0), (30.0, -17.0), (46.0, -17.0), (76.0, -17.0)]):
    place_center(BALL, tx, ty, z=0.02, target_h=2.0, name='Topiary_%d' % i)
for i, (tx, ty) in enumerate([(-68.0, -29.0), (-36.0, -29.0), (39.0, -29.0), (68.0, -29.0), (-86.0, -34.0), (86.0, -34.0)]):
    place_center(PLANTER, tx, ty, z=0.02, target_h=1.1, name='Planter_%d' % i)
for i, (px, py, ph) in enumerate([(-74.0, -22.5, 7.2), (74.0, -22.5, 7.2), (-40.0, -34.0, 6.2), (40.0, -34.0, 6.2), (-30.0, -52.5, 6.2), (30.0, -52.5, 6.2), (-58.0, -58.0, 6.2), (58.0, -58.0, 6.2)]):
    palm('Palm_%d' % i, px, py, ph)
for i, (lx, ly) in enumerate([(-78.0, -38.0), (-50.0, -55.0), (-16.0, -63.0), (16.0, -63.0), (50.0, -55.0), (78.0, -38.0), (-62.0, -24.0), (62.0, -24.0)]):
    place_center(LAMP, lx, ly, z=0.02, target_h=6.6, rotz=0, name='Lamp_%d' % i)
    sphere('LampGlow_%d' % i, lx, ly - 0.7, 6.55, 0.24, m_warm, seg=8, rings=6)
for i, (bx, by) in enumerate([(-52.0, -42.0), (-8.0, -58.0), (8.0, -58.0), (52.0, -42.0)]):
    place_center(BENCH, bx, by, z=0.02, target_w=2.0, rotz=180, name='Bench_%d' % i)
for i, (cx, cy) in enumerate([(36.0, -26.0), (52.0, -24.0)]):
    place_center(CART, cx, cy, z=0.02, target_h=2.2, rotz=12 - 24 * i, name='KioskCart_%d' % i)
    place_center(UMB, cx + 3.2, cy - 1.2, z=0.02, target_h=2.7, name='Umbrella_%d' % i)
    place_center(TEA_TABLE, cx + 3.2, cy - 1.2, z=0.02, s=1.25, name='CafeTable_%d' % i)
    place_center(STOOL, cx + 2.4, cy - 1.3, z=0.02, s=0.7, name='CafeStool_%d' % i)
# parking sign post at right-front
cylinder('ParkSignPost', 62.0, -46.0, 0.0, 4.6, 0.10, 0.085, m_metal, seg=8, tile=0.8)
sign_auto('gc_park', 62.0, -46.08, 4.2, 2.0, emission=2.4, name='Sign_Parking')

# ---- backdrop city blocks behind the mall -----------------------------------------------------
for i, (tx, ty, th, ast, rz) in enumerate([(-72.0, 126.0, 62.0, TOWER, -6), (74.0, 128.0, 68.0, TOWER2, 8), (0.0, 138.0, 56.0, TOWER2, 0), (-128.0, 118.0, 48.0, TOWER, 4), (132.0, 116.0, 52.0, TOWER, -4)]):
    place_center(ast, tx, ty, z=0.0, target_h=th, rotz=rz, name='Backdrop_%d' % i)

# ---- LED / glow trims: crown, plaza ground strips, canopy beams --------------------------------
box('CrownGlow_L', -178.0, -100.0, FX - 1.05, FX - 0.9, 87.0, 88.0, m_cyan)
box('CrownGlow_R', 100.0, 178.0, FX - 1.05, FX - 0.9, 87.0, 88.0, m_mag)
for i, (xa, xb) in enumerate([(-80.0, -30.0), (-24.0, -4.0), (4.0, 24.0), (30.0, 80.0)]):
    box('PlazaGroundGlow_%d' % i, xa, xb, -33.0, -32.7, 0.02, 0.07, m_gold)
for i in range(6):
    xa = -75.0 + i * 30.0
    string_lights('ForecourtString_%d' % i, (xa, -16.0, 8.0), (xa + 14.0, -34.0, 4.6), n=12, sag=1.0, color=(1.0, 0.76, 0.44), strength=8.0, r=0.065, wire=True)

finish(SLUG)
