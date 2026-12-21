# -*- coding: utf-8 -*-
"""cd_global_center.glb (round 2) — 新世纪环球中心: compact mega-mall (main hall 170 m wide + recessed wings, ~210 m
overall) whose WHOLE front is a red-orange LED media wall (self-drawn `led_global.png`: sunbird medallions, opera
masks, vertical ribbons) under a blue sinusoidal wave crown; big gold 「环球中心 GLOBAL CENTER」 sign; warm-red lit
fountain plaza, banners, trees, lamps and people; dusk-night hero (reference angle, low & wide).
Run: blender -b --factory-startup -P tools/blender/landmarks/cd_global_center.py
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cd_common import *

reset()
SLUG = 'cd_global_center'
rng = random.Random(120)

m_dark = tex_mat('Mat_DarkApron', 'cobblestone_floor_08', tint=(0.46, 0.46, 0.50))
m_pave = tex_mat('Mat_PlazaPave', 'stone_tiles_02', tint=(0.88, 0.85, 0.80))
m_stone = simple_mat('Mat_Stone', (0.32, 0.31, 0.29), rough=0.82)
m_silver = simple_mat('Mat_SilverClad', (0.60, 0.63, 0.67), rough=0.36, metal=0.65)
m_metal = simple_mat('Mat_DarkMetal', (0.035, 0.04, 0.05), rough=0.42, metal=0.8)
m_glass = simple_mat('Mat_DomeGlass', (0.045, 0.10, 0.17), rough=0.07, metal=0.78)
m_warm = glow_mat('Mat_WarmStrip', (1.0, 0.66, 0.32), 4.2)
m_gold = glow_mat('Mat_GoldGlow', (1.0, 0.72, 0.28), 6.5)
m_red = glow_mat('Mat_RedGlow', (1.0, 0.26, 0.08), 6.0)
m_blue = glow_mat('Mat_BlueWave', (0.06, 0.24, 1.0), 7.5)
m_blue2 = glow_mat('Mat_BlueWave2', (0.20, 0.48, 1.0), 5.0)
m_jet = glow_mat('Mat_FountainRed', (1.0, 0.36, 0.14), 3.0)
m_jet2 = glow_mat('Mat_FountainGold', (1.0, 0.70, 0.28), 3.2)
m_water = simple_mat('Mat_PoolWater', (0.045, 0.014, 0.010), rough=0.045, spec=0.95)

# ---- ground / plaza -----------------------------------------------------------------------------
FX = -12.0
plane('Ground_Base', -108, 108, -84, 110, -0.03, m_dark, tile=5.0)
plane('Plaza_Pave', -92, 92, -80, FX + 0.5, 0.0, m_pave, tile=3.0)
box('Plaza_Kerb', -92.5, 92.5, FX + 0.2, FX + 0.7, 0.0, 0.18, m_stone, tile=1.8)
for k in range(9):
    # radiating warm paving inlays in front of the entrances
    box('Plaza_Inlay_%d' % k, -80 + k * 20 - 0.35, -80 + k * 20 + 0.35, -62, FX - 4, 0.012, 0.03, m_gold)

# ---- assets ------------------------------------------------------------------------------------
MALL = A('modern-shopping-mall'); MALL2 = A('shopping-mall-building')
TOWER = A('glass-office-building'); TOWER2 = A('modern-office-building')
PLANTER = A('concrete-street-planter'); BALL = A('topiary-ball-tree-planter'); BENCH = A('wooden-park-bench')
LAMP = A('modern-led-street-light'); CART = A('street-food-cart'); EVER = A('potted-chinese-evergreen'); PALM = A('hanging-basket-planter')
MAN1 = A('chinese-man-in-casual-clothes'); WOMAN1 = A('chinese-woman-in-casual-clothes'); COUPLE = A('couple-holding-hands')
tint_asset(MALL, (0.42, 0.46, 0.56)); tint_asset(MALL2, (0.46, 0.50, 0.60)); tint_asset(TOWER, (0.34, 0.40, 0.52)); tint_asset(TOWER2, (0.36, 0.42, 0.54))

# ---- mega mall body: 170 x 88 x 90 m main hall + recessed 30 m wings (overall ~210 m) -----------
MW, MD, MH = 170.0, 88.0, 90.0
place_center(MALL, 0.0, FX + MD * 0.5, 0.0, sx=MW / MALL.w, sy=MD / MALL.d, sz=MH / MALL.h, name='MegaMall_MainHall')
for i, sgn in enumerate((-1, 1)):
    place_center(MALL2, sgn * 92.0, FX + 52.0, 0.0, sx=32.0 / MALL2.w, sy=76.0 / MALL2.d, sz=68.0 / MALL2.h, name='MegaMall_Wing_%d' % i)
    # wing warm lobby + gold band
    box('WingLobbyGlow_%d' % i, sgn * 80.0 if sgn > 0 else -106.0, 106.0 if sgn > 0 else -80.0, FX + 13.4, FX + 13.7, 1.2, 5.2, m_warm)
    box('WingBandGlow_%d' % i, min(sgn * 76.0, sgn * 108.0), max(sgn * 76.0, sgn * 108.0), FX + 13.2, FX + 13.6, 24.0, 25.4, m_gold)
    box('WingBandGlow2_%d' % i, min(sgn * 76.0, sgn * 108.0), max(sgn * 76.0, sgn * 108.0), FX + 13.2, FX + 13.6, 48.0, 49.4, m_gold)

# ---- red-orange LED media wall filling the whole front, behind a slim silver grid --------------
LW0, LW1, LZ0, LZ1 = -MW * 0.5 + 2.4, MW * 0.5 - 2.4, 9.0, 88.5
led_panel('LED_MediaWall', 'led_global', 0.0, FX - 0.42, LZ0, LZ1, LW1 - LW0, emission=2.15, tile_v=1.0)
# side returns of the LED wrap (main hall left/right)
led_panel('LED_SideL', 'led_global', -MW * 0.5 - 0.42, FX + 20.0, LZ0, LZ1, 36.0, emission=1.6, tile_v=1.0, rotz=-90)
led_panel('LED_SideR', 'led_global', MW * 0.5 + 0.42, FX + 20.0, LZ0, LZ1, 36.0, emission=1.6, tile_v=1.0, rotz=90)
# slim silver curtain-wall grid over the LED wall (vertical mullions + horizontal transoms)
for k in range(29):
    xx = LW0 + k * (LW1 - LW0) / 28.0
    box('LED_Mullion_%02d' % k, xx - 0.14, xx + 0.14, FX - 0.74, FX - 0.50, LZ0 - 0.3, LZ1 + 0.3, simple_mat('Mat_SilverGrid', (0.34, 0.30, 0.26), rough=0.42, metal=0.6), tile=2.0)
for k in range(10):
    zz = LZ0 + k * (LZ1 - LZ0) / 9.0
    box('LED_Transom_%02d' % k, LW0 - 0.2, LW1 + 0.2, FX - 0.78, FX - 0.52, zz - 0.16, zz + 0.16, simple_mat('Mat_SilverGrid', (0.34, 0.30, 0.26), rough=0.42, metal=0.6), tile=2.0)
# dark silver end piers + base plinth with gold door glows
for ex in (LW0 - 1.4, LW1 + 1.4):
    box('LED_EndPier_%d' % int(ex), ex - 1.0, ex + 1.0, FX - 1.05, FX - 0.2, 0.0, MH + 2.0, m_silver, tile=2.4)
    box('LED_EndPierGlow_%d' % int(ex), ex - 0.24, ex + 0.24, FX - 1.12, FX - 1.0, 3.0, MH, m_gold)
box('LED_Plinth', -MW * 0.5, MW * 0.5, FX - 1.2, FX - 0.2, 0.0, 3.2, m_metal, tile=2.4)
for k in range(8):
    xa = -70.0 + k * 20.0
    box('Entrance_Warm_%d' % k, xa - 7.5, xa + 7.5, FX - 1.32, FX - 1.18, 3.2, 7.6, m_warm if k in (2, 5) else m_gold)
    box('Entrance_Canopy_%d' % k, xa - 8.6, xa + 8.6, FX - 4.6, FX - 1.1, 7.9, 8.35, m_silver, tile=2.0)
    box('Entrance_CanopyGlow_%d' % k, xa - 8.2, xa + 8.2, FX - 4.3, FX - 1.2, 7.72, 7.82, m_warm if k not in (2, 5) else m_red)

# ---- golden names + blue sinusoidal wave crown above the LED wall ------------------------------
w2, h2 = sign_size('gc_global', 50.0)
sign_box('Sign_GlobalCenter_CN_EN', 'gc_global', 0.0, FX - 1.38, 73.5, w2, h2, depth=0.22, rotz=0.0, emission=2.9)
box('Sign_BackGlow', -27.5, 27.5, FX - 1.16, FX - 1.08, 65.6, 81.4, glow_mat('Mat_SignBack', (0.55, 0.16, 0.04), 0.9))
w3, h3 = sign_size('gc_new', 30.0)
sign_box('Sign_GlobalCenter_Sub', 'gc_new', 0.0, FX - 1.34, 59.0, w3, h3, depth=0.16, rotz=0.0, emission=2.8)
# silver crown fascia
box('Crown_Fascia', -MW * 0.5 - 1.2, MW * 0.5 + 1.2, FX - 0.7, FX + 6.0, MH - 0.4, MH + 3.2, m_silver, tile=2.6)
# blue sinusoidal wave crown (two offset ribbons + gold hairline)
for i in range(56):
    xa = -MW * 0.5 - 1.0 + i * (MW + 2.0) / 56.0
    xb = xa + (MW + 2.0) / 56.0
    za = MH + 3.6 + 2.9 * math.sin((xa + MW * 0.5) * 0.062 + 0.3)
    zb = MH + 3.6 + 2.9 * math.sin((xb + MW * 0.5) * 0.062 + 0.3)
    zm = max(za, zb)
    box('BlueWave_%02d' % i, xa - 0.05, xb + 0.05, FX - 1.35, FX - 0.55, zm - 1.05, zm, m_blue)
    box('BlueWave2_%02d' % i, xa - 0.05, xb + 0.05, FX - 0.62, FX - 0.2, MH + 0.15, MH + 1.15, m_blue2)
    if i % 2 == 0:
        box('GoldWave_%02d' % i, xa - 0.05, xb + 0.05, FX - 0.85, FX - 0.70, zm + 0.10, zm + 0.34, m_gold)
for sgn in (-1, 1):
    x0, x1 = (76.0, 110.0) if sgn > 0 else (-110.0, -76.0)
    for i in range(9):
        xa = x0 + (x1 - x0) * i / 9.0; xb = x0 + (x1 - x0) * (i + 1) / 9.0
        zm = 69.0 + 2.4 * math.sin((xa + 110.0) * 0.16)
        box('WingBlueWave_%d_%d' % (sgn, i), xa, xb, FX + 13.0, FX + 13.7, zm, zm + 1.0, m_blue2)

# ---- glowing ribbed glass dome behind the wave roof --------------------------------------------
DCX, DCY, DCZ, DRX, DRY, DRZ = -34.0, FX + 56.0, 90.0, 40.0, 24.0, 15.0
for s in range(36):
    a = 2 * math.pi * s / 36
    # meridian ribs of a half ellipsoid
    prev = None
    for r in range(13):
        th = (math.pi * 0.5) * r / 12
        p = (DCX + DRX * math.cos(th) * math.cos(a), DCY + DRY * math.cos(th) * math.sin(a), DCZ + DRZ * math.sin(th))
        if prev:
            mx_ = (p[0] + prev[0]) * 0.5; my_ = (p[1] + prev[1]) * 0.5; mz_ = (p[2] + prev[2]) * 0.5
            box('DomeRib_%02d_%02d' % (s, r), mx_ - 0.32, mx_ + 0.32, my_ - 0.32, my_ + 0.32, mz_ - 0.30, mz_ + 0.30, m_blue2 if r % 2 else m_glass, tile=2.0)
        prev = p
box('Dome_BaseGlow', DCX - DRX * 0.82, DCX + DRX * 0.82, DCY - DRY * 0.5, DCY - DRY * 0.42, DCZ - 0.4, DCZ + 0.5, m_gold)

# ---- backdrop office towers (dim, warm window bits) -------------------------------------------
for i, (tx, ty, th, a, rz) in enumerate([(-70.0, 84.0, 80.0, TOWER, -6), (68.0, 86.0, 88.0, TOWER, 6), (-40.0, 88.0, 72.0, TOWER2, -4), (38.0, 90.0, 76.0, TOWER2, 4),
                                          (0.0, 94.0, 68.0, TOWER, 0), (-86.0, 70.0, 60.0, TOWER2, -8), (86.0, 72.0, 64.0, TOWER2, 8)]):
    place_center(a, tx, ty, z=0.0, target_h=th, rotz=rz, name='BackTower_%d' % i)
    ww = 12.0
    for k in range(3):
        zz = 14.0 + k * th * 0.24
        side = -1 if tx > 0 else 1
        box('BackTowerWin_%d_%d' % (i, k), tx - ww * 0.5, tx + ww * 0.5, ty + side * (ww * 0.55), ty + side * (ww * 0.55 + 0.16), zz, zz + 1.3, m_warm if (i + k) % 2 else m_red)

# ---- fountain pool (red & gold lit jets) + plaza furniture, banners, people -------------------
FCX, FCY, FR = 0.0, -42.0, 12.6
ring_wall('Fountain_Rim', FCX, FCY, FR, FR + 0.9, 0.0, 0.72, m_stone, tile=1.8, seg=56)
disc('Fountain_Pool', FCX, FCY, 0.36, FR, m_water, tile=2.0, seg=56)
disc('Fountain_RimGlow', FCX, FCY, 0.74, FR + 0.6, m_gold, tile=2.0, seg=56, r0=FR + 0.18)
for i in range(16):
    a = 2 * math.pi * (i + 0.5) / 16
    jx, jy = FCX + 7.4 * math.cos(a), FCY + 7.4 * math.sin(a)
    hh = 4.2 + 2.6 * (0.5 + 0.5 * math.sin(i * 1.9 + 0.6))
    cylinder('FountainJet_%02d' % i, jx, jy, 0.36, hh, 0.20, 0.06, m_jet if i % 2 else m_jet2, seg=8, tile=1.0)
    sphere('FountainSpray_%02d' % i, jx, jy, hh + 0.14, 0.32, m_jet if i % 2 else m_jet2, seg=8, rings=6)
for i in range(6):
    a = 2 * math.pi * i / 6 + 0.3
    jx, jy = FCX + 2.6 * math.cos(a), FCY + 2.6 * math.sin(a)
    cylinder('CenterJet_%d' % i, jx, jy, 0.36, 7.8, 0.24, 0.08, m_jet2, seg=8, tile=1.0)
    sphere('CenterSpray_%d' % i, jx, jy, 7.96, 0.40, m_gold, seg=8, rings=6)
for i in range(24):
    a = 2 * math.pi * i / 24
    sphere('PoolLight_%02d' % i, FCX + (FR - 0.4) * math.cos(a), FCY + (FR - 0.4) * math.sin(a), 0.42, 0.13, m_red if i % 2 else m_gold, seg=8, rings=5)

# plaza rows: planters with small canopies, lamps, benches, banners
for i, ang in enumerate([-62, -52, 52, 62, -112, 112, -148, 148]):
    a = math.radians(ang + 90)
    px = 78.0 * math.cos(a) if abs(ang) > 100 else (44.0 if ang > 0 else -44.0)
    py = -58.0 + 0.0
    px = (44.0 if ang > 0 else -44.0) if abs(ang) < 70 else (60.0 if ang > 0 else -60.0)
    py = [-64.0, -30.0, -64.0, -30.0, -22.0, -22.0, -6.0, -6.0][i]
    place_center(PLANTER, px, py, z=0.03, target_h=1.6, name='Planter_%d' % i)
    if i < 4:
        place_center(EVER, px, py + 2.4, z=0.03, target_h=2.3, name='PlazaEver_%d' % i)
    else:
        canopy_tree('PlazaTree_%d' % i, px, py + 2.6, h=8.4, spread=3.6, seed=140 + i, mats=[simple_mat('Mat_PalmDark', (0.035, 0.085, 0.025), rough=0.66), simple_mat('Mat_PalmMid', (0.065, 0.14, 0.035), rough=0.62), simple_mat('Mat_PalmLight', (0.11, 0.20, 0.05), rough=0.58)], n=220, leaf_size=0.64)
for i, (lx, ly) in enumerate([(-36.0, -66.0), (-12.0, -66.0), (12.0, -66.0), (36.0, -66.0), (-58.0, -44.0), (58.0, -44.0), (-84.0, -40.0), (84.0, -40.0)]):
    place_center(LAMP, lx, ly, z=0.03, target_h=6.6, name='PlazaLamp_%d' % i)
    sphere('PlazaLampGlow_%d' % i, lx, ly - 0.5, 6.62, 0.24, m_warm, seg=8, rings=6)
for i, (bx, by, rz) in enumerate([(-26.0, -32.0, 170), (26.0, -32.0, 190), (-50.0, -58.0, 175), (50.0, -58.0, 185)]):
    place_center(BENCH, bx, by, z=0.03, target_w=1.95, rotz=rz, name='PlazaBench_%d' % i)
# red-gold banners on tall poles flanking the approach
for i, (bx, by) in enumerate([(-22.0, -56.0), (22.0, -56.0), (-48.0, -52.0), (48.0, -52.0)]):
    cylinder('BannerPole_%d' % i, bx, by, 0.0, 9.2, 0.10, 0.07, m_metal, seg=8, tile=0.8)
    box('Banner_Red_%d' % i, bx + 0.12, bx + 1.28, by - 0.04, by + 0.04, 4.6, 8.7, glow_mat('Mat_BannerRed', (0.85, 0.12, 0.05), 1.5))
    box('Banner_Gold_%d' % i, bx + 0.46, bx + 0.94, by - 0.07, by - 0.03, 5.2, 8.1, m_gold)
    sphere('BannerLamp_%d' % i, bx, by - 0.2, 9.3, 0.16, m_warm, seg=8, rings=5)
for i, (ax, ay, th, rz, a) in enumerate([(-12.0, -52.0, 1.74, 20, MAN1), (-10.7, -52.6, 1.65, -15, WOMAN1), (8.0, -49.0, 1.72, 160, MAN1), (9.4, -49.6, 1.64, 175, WOMAN1),
                                         (0.6, -32.0, 1.74, 10, COUPLE), (-30.0, -50.0, 1.70, 60, MAN1), (-31.4, -50.6, 1.63, 80, WOMAN1), (34.0, -60.0, 1.70, -40, WOMAN1)]):
    place_center(a, ax, ay, z=0.03, target_h=th, rotz=rz, name='Pedestrian_%d' % i)
place_center(CART, -40.0, -40.0, z=0.03, target_h=2.2, rotz=14, name='PlazaCart_A')
sphere('CartLamp', -40.0, -40.6, 2.72, 0.16, m_warm, seg=8, rings=5)

finish(SLUG)
