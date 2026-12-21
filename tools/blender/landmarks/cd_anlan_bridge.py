# -*- coding: utf-8 -*-
"""cd_anlan_bridge.glb — 安顺廊桥 / 九眼桥 (Anshun covered bridge over Jinjiang, Chengdu).
mint.gg CC0 stone arch bridge (stretched to 96 m) + covered wooden corridor + temple pavilion + paifang + city towers
+ Poly Haven CC0 PBR stone/timber + procedural water, embankments, red colonnade, bar-street boardwalk, lanterns & light strings.
Run: blender -b --factory-startup -P tools/blender/landmarks/cd_anlan_bridge.py
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cd_common import *

reset()
SLUG = 'cd_anlan_bridge'
BANK = 2.2      # bank / promenade top z
DECK = 8.55     # bridge deck top z

m_stone = tex_mat('Mat_BankStone', 'stone_tiles_02', tint=(0.82, 0.80, 0.76))
m_stone_d = tex_mat('Mat_StoneDark', 'stone_tiles_02', tint=(0.46, 0.46, 0.46))
m_deck = tex_mat('Mat_DeckWood', 'wood_floor_deck')
m_dark = tex_mat('Mat_DarkTimber', 'dark_wooden_planks', tint=(0.70, 0.62, 0.55))
m_red = simple_mat('Mat_RedColumn', (0.42, 0.055, 0.035), rough=0.55)
m_redtrim = simple_mat('Mat_RedLacquer', (0.55, 0.09, 0.05), rough=0.45)
m_warm = glow_mat('Mat_WarmStrip', (1.0, 0.64, 0.30), 6.5)
m_gold = glow_mat('Mat_GoldStrip', (1.0, 0.76, 0.38), 7.5)
m_white = glow_mat('Mat_WhiteStrip', (0.85, 0.90, 1.0), 6.0)
m_grass = simple_mat('Mat_BankGreen', (0.07, 0.10, 0.05), rough=0.9)

# ---- river & banks ----------------------------------------------------------------------------
water_plane('Jinjiang_Water', -43.2, 43.2, -42.0, 48.0, 0.02, color=(0.010, 0.030, 0.045), rough=0.055)
# embankment walls + promenade decks on both banks
box('Embankment_L', -47.0, -43.3, -32.0, 48.0, 0.0, BANK, m_stone, tile=2.4)
box('Embankment_R', 43.3, 47.0, -32.0, 48.0, 0.0, BANK, m_stone, tile=2.4)
box('BankCap_L', -47.4, -42.9, -32.0, 48.0, BANK, BANK + 0.16, m_stone_d, tile=1.6)
box('BankCap_R', 42.9, 47.4, -32.0, 48.0, BANK, BANK + 0.16, m_stone_d, tile=1.6)
plane('Promenade_L', -74.0, -47.0, -32.0, 48.0, BANK, m_stone, tile=2.8)
plane('Promenade_R', 47.0, 74.0, -32.0, 48.0, BANK, m_stone, tile=2.8)
plane('FarGround', -74.0, 74.0, 48.0, 66.0, BANK, m_stone_d, tile=4.0)

# ---- assets -----------------------------------------------------------------------------------
ARCH = A('stone-arch-bridge')
COV = A('covered-wooden-bridge')
PAV = A('chinese-temple-pavilion')
PAIFANG = A('chinese-paifang-archway')
UMB = A('patio-umbrella')
STALL = A('wooden-market-stall')
CART = A('street-food-cart')
BENCH = A('wooden-park-bench')
LAMP = A('cast-iron-street-lamp')
LION = A('stone-lion-garden-statue')
BAMBOO = A('bamboo-grove-cluster')
PINE = A('japanese-black-pine-tree')
PLANTER = A('potted-chinese-evergreen')
TEA_TABLE = A('chinese-tea-table')
STOOL = A('chinese-wooden-stool')
TOWER1 = A('glass-office-building')
TOWER2 = A('modern-office-building')
TOWER3 = A('mid-rise-office-building')
TOWER4 = A('glass-skyscraper-tower')

# ---- stone arch bridge body (stretched along X to span the river) -----------------------------
c = clone(ARCH, 0, 0, 0, sx=50.5, sy=8.4, sz=15.2, name='StoneArchBridge_Body')
mn, mx = objs_bbox([c])
c.matrix_world = Matrix.Translation((-(mn.x + mx.x) * 0.5, 8.0 - (mn.y + mx.y) * 0.5, -0.35 - mn.z)) @ c.matrix_world
# bridge deck surface (timber/stone) laid on top at DECK
box('BridgeDeck', -47.6, 47.6, 1.6, 14.4, DECK - 0.16, DECK, m_deck, tile=1.8)

# deck parapets: red-lacquer top rail + posts along both sides
for side, yy in (('S', 1.35), ('N', 14.55)):
    for i in range(20):
        x = -45.5 + i * 4.8
        box('ParapetPost_%s_%d' % (side, i), x - 0.16, x + 0.16, yy - 0.16, yy + 0.16, DECK, DECK + 1.15, m_redtrim, tile=0.8)
    box('ParapetRail_%s' % side, -46.0, 46.0, yy - 0.11, yy + 0.11, DECK + 0.95, DECK + 1.12, m_redtrim, tile=1.4)
    box('ParapetMid_%s' % side, -46.0, 46.0, yy - 0.07, yy + 0.07, DECK + 0.50, DECK + 0.60, m_redtrim, tile=1.4)

# ---- covered corridor: 3 roofed sections + central double-eave pavilion + end pavilions -------
for i, (cx, ln, wd, ht, rz) in enumerate([(-31.0, 31.0, 7.0, 7.6, 90), (0.0, 33.0, 7.4, 8.0, 90), (31.0, 31.0, 7.0, 7.6, 90)]):
    # rotated 90 deg: local Y (asset long axis) -> world X; local X -> world -Y
    c = clone(COV, 0, 0, 0, rotz=rz, sx=wd / COV.w, sy=ln / COV.d, sz=ht / COV.h, name='Corridor_%d' % i)
    mn, mx = objs_bbox([c])
    c.matrix_world = Matrix.Translation((cx - (mn.x + mx.x) * 0.5, 8.0 - (mn.y + mx.y) * 0.5, DECK - 0.35 - mn.z)) @ c.matrix_world

# red outer colonnade carrying the eaves (10 columns per side)
for side, yy in (('S', 4.15), ('N', 11.85)):
    for i in range(10):
        x = -42.0 + i * 9.3
        cylinder('RedColumn_%s_%d' % (side, i), x, yy, DECK, DECK + 4.6, 0.24, 0.21, m_red, seg=12, tile=0.8)
        cylinder('ColumnBase_%s_%d' % (side, i), x, yy, DECK, DECK + 0.32, 0.36, 0.34, m_stone_d, seg=12, tile=0.8)
        box('ColumnBeam_%s_%d' % (side, i), x - 0.32, x + 0.32, yy - 0.32, yy + 0.32, DECK + 4.35, DECK + 4.75, m_redtrim, tile=0.8)
    box('ColonnadeBeam_%s' % side, -42.6, 41.2, yy - 0.16, yy + 0.16, DECK + 4.50, DECK + 4.92, m_redtrim, tile=1.2)
# red lanterns between colonnade columns (all along the bridge)
for i in range(14):
    x = -39.5 + i * 6.05
    if abs(x) < 7.5:
        continue
    lantern(x, 4.15, DECK + 3.85 + 0.10 * math.sin(i * 2.1), r=0.30, name='BridgeLantern_%d' % i)

# central double-eave pavilion (tallest point)
c = clone(PAV, 0, 0, 0, target_h=13.6, name='CentralPavilion')
mn, mx = objs_bbox([c])
c.matrix_world = Matrix.Translation((-(mn.x + mx.x) * 0.5, 8.0 - (mn.y + mx.y) * 0.5, DECK + 5.2 - mn.z)) @ c.matrix_world
for i, (lx, ly) in enumerate([(-6.0, 2.4), (6.0, 2.4), (-6.0, 13.6), (6.0, 13.6)]):
    lantern(lx, ly, DECK + 7.6, r=0.36, name='PavilionLantern_%d' % i)
# stone base under the pavilion
box('PavilionBase', -6.6, 6.6, 1.8, 14.2, DECK, DECK + 0.55, m_stone, tile=1.4)

# end pavilions (smaller, gate-tower feel) at both ends of the corridor
for i, ex in enumerate((-44.0, 44.0)):
    c = clone(PAV, 0, 0, 0, target_h=9.4, name='EndPavilion_%d' % i)
    mn, mx = objs_bbox([c])
    c.matrix_world = Matrix.Translation((ex - (mn.x + mx.x) * 0.5, 8.0 - (mn.y + mx.y) * 0.5, DECK - 0.2 - mn.z)) @ c.matrix_world

# ---- bridgehead paifang on both banks (facing camera) + lions --------------------------------
for i, px in enumerate((-50.5, 50.5)):
    c = clone(PAIFANG, 0, 0, 0, target_h=8.4, name='BridgeheadPaifang_%d' % i)
    mn, mx = objs_bbox([c])
    c.matrix_world = Matrix.Translation((px - (mn.x + mx.x) * 0.5, -4.2 - mn.y, BANK + 0.16 - mn.z)) @ c.matrix_world
    sign_auto('an_bridge', px, -4.28, BANK + 7.35, 4.2, emission=2.6, name='PaifangPlaque_%d' % i)
    place_center(LION, px - 4.6, -5.0, z=BANK + 0.16, target_h=1.95, rotz=0, name='BridgeLion_L_%d' % i)
    place_center(LION, px + 4.6, -5.0, z=BANK + 0.16, target_h=1.95, rotz=0, name='BridgeLion_R_%d' % i)
    lantern(px - 3.2, -4.35, BANK + 5.6, r=0.32, name='PaifangLantern_L_%d' % i)
    lantern(px + 3.2, -4.35, BANK + 5.6, r=0.32, name='PaifangLantern_R_%d' % i)

# ---- 九眼桥酒吧街 on the right bank: timber boardwalk + umbrellas + stalls + lights -----------
box('BarDeck', 47.6, 61.0, -35.0, 16.0, BANK + 0.16, BANK + 0.34, m_deck, tile=1.8)
box('BarDeck_Edge', 47.4, 47.62, -35.0, 16.0, BANK + 0.16, BANK + 0.42, m_dark, tile=1.2)
for i in range(22):
    y = -34.0 + i * 2.35
    box('BarRailPost_%d' % i, 47.55, 47.69, y - 0.07, y + 0.07, BANK + 0.34, BANK + 1.28, m_dark, tile=0.8)
box('BarRailTop', 47.56, 47.68, -35.0, 16.0, BANK + 1.16, BANK + 1.27, m_dark, tile=1.2)
box('BarRailMid', 47.58, 47.66, -35.0, 16.0, BANK + 0.70, BANK + 0.78, m_dark, tile=1.2)
for i, (ux, uy) in enumerate([(52.6, -27.0), (53.4, -17.5), (52.8, -8.0), (53.2, 2.0), (54.0, 10.5)]):
    place_center(UMB, ux, uy, z=BANK + 0.34, target_h=2.7, rotz=15 * i, name='BarUmbrella_%d' % i)
    place_center(TEA_TABLE, ux, uy, z=BANK + 0.34, s=1.25, rotz=20 * i, name='BarTable_%d' % i)
    for j, (dx, dy) in enumerate([(-0.72, 0.0), (0.72, 0.05)]):
        place_center(STOOL, ux + dx, uy + dy, z=BANK + 0.34, s=0.7, rotz=30 * j, name='BarStool_%d_%d' % (i, j))
place_center(STALL, 55.5, -22.0, z=BANK + 0.34, target_h=2.7, rotz=-10, name='BarStall_A')
place_center(STALL, 56.2, -4.5, z=BANK + 0.34, target_h=2.7, rotz=8, name='BarStall_B')
place_center(CART, 52.2, -32.0, z=BANK + 0.34, target_h=2.15, rotz=10, name='BarCart')
for i, (bx, by) in enumerate([(49.6, -24.0), (49.5, -11.0), (49.8, 6.0)]):
    place_center(BENCH, bx, by, z=BANK + 0.34, target_w=1.85, rotz=-90, name='BarBench_%d' % i)
for i, (lx, ly) in enumerate([(48.6, -31.0), (48.6, -19.0), (48.6, -7.0), (48.6, 6.0)]):
    place_center(LAMP, lx, ly, z=BANK + 0.34, target_h=4.6, rotz=0, name='BarLamp_%d' % i)

# bar street signs (mounted on posts / stall fronts, facing camera/-Y or angled)
# big neon sign on a dark frame at the boardwalk front
for px in (50.4, 58.8):
    cylinder('BarSignPost_%d' % int(px), px, -14.6, BANK + 0.34, 6.2, 0.10, 0.09, m_dark, seg=8, tile=0.8)
box('BarSignBoard', 50.4, 58.8, -14.68, -14.56, 5.0, 6.6, m_dark, tile=1.2)
sign_auto('an_bar', 54.6, -14.72, 5.95, 7.6, emission=2.8, name='Sign_BarStreet')
box('BarSignGlow', 50.0, 59.2, -14.78, -14.70, 6.70, 6.82, m_gold)
sign_auto('an_wine', 55.8, -23.35, BANK + 2.85, 2.7, emission=2.5, name='Sign_BarWine')
sign_auto('an_tea', 53.0, -11.0, 4.55, 2.7, emission=2.4, name='Sign_RiverTea')
# cruise ticket kiosk sign at left promenade
for px in (-59.0, -51.4):
    cylinder('CruisePost_%d' % int(px), px, -13.4, BANK + 0.16, 5.2, 0.09, 0.08, m_dark, seg=8, tile=0.8)
sign_auto('an_cruise', -55.2, -13.52, 4.35, 5.6, emission=2.6, name='Sign_NightCruise')
box('CruiseBoard', -55.2 - 3.0, -55.2 + 3.0, -13.46, -13.34, 3.35, 4.6, m_dark, tile=1.0)

# left bank: small pavilion + trees + lanterns
c = clone(PAV, 0, 0, 0, target_h=7.6, name='LeftBankPavilion')
mn, mx = objs_bbox([c])
c.matrix_world = Matrix.Translation((-60.0 - (mn.x + mx.x) * 0.5, 6.0 - (mn.y + mx.y) * 0.5, BANK + 0.16 - mn.z)) @ c.matrix_world
sign_auto('an_hejiang', -60.0, 2.9, BANK + 4.9, 2.7, emission=2.4, name='Sign_HejiangTing')
for i, (bx, by, th) in enumerate([(-55.0, -3.0, 8.0), (-66.0, 1.0, 9.0), (-52.0, 14.0, 8.5), (-68.0, 16.0, 9.0), (-52.5, 26.0, 8.0), (-64.0, 34.0, 9.0)]):
    place_center(BAMBOO, bx, by, z=BANK + 0.16, target_h=th, rotz=40 * i, name='LeftBamboo_%d' % i)
for i, (px, py, th) in enumerate([(-56.0, 22.0, 5.0), (-68.0, 30.0, 5.5), (-56.0, 40.0, 5.2)]):
    place_center(PINE, px, py, z=BANK + 0.16, target_h=th, rotz=25 * i, name='LeftPine_%d' % i)
for i, (px, py) in enumerate([(-50.0, 0.0), (-47.6, 10.0), (-47.6, 22.0), (-47.6, 34.0)]):
    place_center(PLANTER, px, py, z=BANK + 0.16, target_h=1.35, name='LeftPlanter_%d' % i)
for i, (lx, ly) in enumerate([(-49.0, -8.0), (-49.0, 8.0), (-49.0, 24.0), (49.4, 20.0)]):
    lantern(lx, ly, BANK + 4.2, r=0.32, name='PromenadeLantern_%d' % i)
    cylinder('PromLanternPole_%d' % i, lx, ly + 0.5, BANK + 0.16, BANK + 4.55, 0.06, 0.05, m_dark, seg=8, tile=0.8)

# ---- far-bank backdrop: two slim towers + bamboo belt (kept low so the bridge stays the hero) ----
for i, (tx, ty, th, ast) in enumerate([(-30.0, 54.0, 38.0, TOWER4), (32.0, 55.0, 32.0, TOWER2), (-52.0, 52.0, 26.0, TOWER3)]):
    place_center(ast, tx, ty, z=BANK, target_h=th, rotz=6 * i, name='Skyline_%d' % i)
for i, (bx, by, bh) in enumerate([(-40.0, 45.0, 9.0), (-18.0, 46.0, 9.5), (4.0, 46.5, 9.0), (22.0, 45.5, 9.5), (46.0, 45.0, 9.0), (62.0, 40.0, 9.5)]):
    place_center(BAMBOO, bx, by, z=BANK, target_h=bh, rotz=30 * i, name='FarBamboo_%d' % i)

# ---- light system -----------------------------------------------------------------------------
# 1) warm bulbs along the bridge deck edge / arches (two catenary strings per span side)
for side, yy in (('S', 1.25), ('N', 14.75)):
    for (xa, xb) in [(-46.0, -23.0), (-23.0, 0.0), (0.0, 23.0), (23.0, 46.0)]:
        string_lights('ArchString_%s_%d' % (side, int(xa)), (xa, yy, DECK + 0.55), (xb, yy, DECK + 0.55), n=13, sag=1.15, color=(1.0, 0.72, 0.36), strength=9.0, r=0.075, wire=True)
# 2) golden eave outline along the corridor roof (strings at eave height, front side)
for (xa, xb, zz) in [(-45.5, -16.5, DECK + 6.9), (-16.5, 16.5, DECK + 7.3), (16.5, 45.5, DECK + 6.9)]:
    string_lights('EaveString_%d' % int(xa + 50), (xa, 3.6, zz), (xb, 3.6, zz), n=22, sag=0.35, color=(1.0, 0.66, 0.30), strength=9.0, r=0.065, wire=False)
# 3) warm glow strips on the deck fascia + pavilion base
box('DeckGlow_S', -46.0, 46.0, 1.24, 1.30, DECK - 0.22, DECK - 0.12, m_gold)
box('DeckGlow_N', -46.0, 46.0, 14.70, 14.76, DECK - 0.22, DECK - 0.12, m_gold)
for sx, ex in [(-9.0, 9.0)]:
    box('PavilionBaseGlow', sx, ex, 1.55, 1.62, DECK + 0.58, DECK + 0.68, m_gold)
# 4) vertical pier / arch accent lights in the water at x = -31, -15.5, 15.5, 31 (bridge underside glints)
for i, lx in enumerate([-34.0, -19.0, 0.0, 19.0, 34.0]):
    box('PierGlow_%d' % i, lx - 0.9, lx + 0.9, 1.15, 1.22, 0.35, 7.9, m_warm)
# 5) bar-street string lights: zig-zag between posts along the boardwalk
for i in range(7):
    y0 = -34.0 + i * 7.0
    string_lights('BarString_%d' % i, (49.0, y0, 4.9 + BANK), (56.5, y0 + 3.5, 5.1 + BANK), n=11, sag=0.6, color=(1.0, 0.74, 0.42), strength=9.0, r=0.06, wire=True)
# festoon along the boardwalk rail
string_lights('BarRailString', (47.7, -34.0, BANK + 1.55), (47.7, 15.0, BANK + 1.55), n=34, sag=0.22, color=(1.0, 0.76, 0.44), strength=8.5, r=0.055, wire=True)
# 6) promenade path lights
for i in range(10):
    for sx in (-49.6, 49.6):
        yy = -34.0 + i * 6.5
        sphere('PathLight_%d_%d' % (int(sx), i), sx, yy, BANK + 0.55, 0.11, m_gold, seg=8, rings=6)
# 7) skyline window/roof bands: warm strips at tower crowns (simple emissive bands added at 60-90% height)
for i, (tx, ty, th, tw) in enumerate([(-30.0, 54.0, 38.0, 12.0), (32.0, 55.0, 32.0, 34.0), (-52.0, 52.0, 26.0, 24.0)]):
    for k in range(3):
        box('SkylineGlow_%d_%d' % (i, k), tx - tw * 0.34, tx + tw * 0.34, ty - 0.6 + 0.4 * k, ty - 0.48 + 0.4 * k, BANK + th * (0.55 + 0.13 * k), BANK + th * (0.55 + 0.13 * k) + 0.4, m_gold if k != 1 else m_white)

finish(SLUG)
