# -*- coding: utf-8 -*-
"""cd_chunxi.glb — 春熙路 / 太古里 (Chunxi Road · IFS climbing panda · Taikoo Li, Chengdu).
mint.gg CC0 glass tower + giant panda (15 m, climbing pose) + modern shopping mall + Chinese courtyard low-rise + paifang
+ Poly Haven CC0 stone PBR + procedural LED screen, neon gateway/signs, street furniture & lights.
Run: blender -b --factory-startup -P tools/blender/landmarks/cd_chunxi.py
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cd_common import *

reset()
SLUG = 'cd_chunxi'

m_pave = tex_mat('Mat_PaveStone', 'stone_tiles_02', tint=(0.92, 0.90, 0.87))
m_dark = tex_mat('Mat_DarkPave', 'cobblestone_floor_08', tint=(0.58, 0.58, 0.62))
m_metal = simple_mat('Mat_DarkMetal', (0.045, 0.05, 0.058), rough=0.38, metal=0.8)
m_glass = simple_mat('Mat_CanopyGlass', (0.07, 0.12, 0.18), rough=0.10, metal=0.7)
m_warm = glow_mat('Mat_WarmStrip', (1.0, 0.66, 0.34), 6.0)
m_cyan = glow_mat('Mat_CyanLED', (0.18, 0.82, 1.0), 8.0)
m_mag = glow_mat('Mat_MagentaLED', (1.0, 0.22, 0.66), 8.0)
m_gold = glow_mat('Mat_GoldLED', (1.0, 0.74, 0.34), 8.0)
m_white = glow_mat('Mat_WhiteLED', (0.92, 0.95, 1.0), 8.0)

# ---- ground ------------------------------------------------------------------------------------
plane('Ground_DarkPave', -62, 62, -44, 44, 0.0, m_dark, tile=3.0)
plane('Plaza_Main', -52, 52, -34, 12, 0.03, m_pave, tile=2.6)
plane('Plaza_Front', -52, 52, -44, -34, 0.03, m_pave, tile=2.4)

# ---- assets ------------------------------------------------------------------------------------
TOWER = A('glass-skyscraper-tower')
PANDA = A('giant-panda')
MALL = A('modern-shopping-mall')
MALL2 = A('shopping-mall-building')
CITY = A('chinese-courtyard-house')
REST = A('chinese-restaurant')
PAIFANG = A('chinese-paifang-archway')
PAV = A('chinese-garden-pavilion')
TOWER_M = A('modern-office-skyscraper')
TOWER_F = A('futuristic-skyscraper')
TOWER_H = A('hong-kong-apartment-tower')
LAMP = A('modern-led-street-light')
PLANTER = A('concrete-street-planter')
BALL = A('topiary-ball-tree-planter')
BENCH = A('wooden-park-bench')
CART = A('street-food-cart')
UMB = A('patio-umbrella')
EVER = A('potted-chinese-evergreen')
tint_asset(TOWER_M, (0.72, 0.80, 0.95))

# ---- IFS tower + podium + climbing panda ------------------------------------------------------
# slim glass tower (22 m sq, 96 m tall) at the plaza back
place_center(TOWER, 4.0, 22.0, z=0.0, sx=45.0, sy=44.0, sz=50.8, name='IFS_GlassTower')
# podium mall (curved white-shell shopping mall, 46 m wide x 22 m high) in front of the tower
place_center(MALL, 4.0, 10.5, z=0.0, sx=24.0, sy=15.0, sz=21.5, name='IFS_PodiumMall')
# curtain-wall mullions / white bands on the tower front for scale
for k in range(6):
    xx = 4.0 - 10.0 + k * 4.0
    box('IFS_Mullion_%d' % k, xx - 0.14, xx + 0.14, 4.25, 4.55, 22.0, 96.0, m_metal, tile=2.0)
for k, zz in enumerate([46.0, 66.0, 86.0]):
    box('IFS_Band_%d' % k, -8.4, 16.4, 4.26, 4.56, zz, zz + 0.55, simple_mat('Mat_WhiteBand', (0.72, 0.75, 0.78), rough=0.45, metal=0.4), tile=2.0)
# --- 15 m giant panda clambering on the IFS facade (mint giant-panda, tilted to hug the wall) ---
p = clone(PANDA, 0, 0, 0, target_h=16.5, rotz=6, roty=-16, rotx=-8, name='IFS_ClimbingPanda')
mn, mx = objs_bbox([p])
p.matrix_world = Matrix.Translation((1.6 - (mn.x + mx.x) * 0.5, 3.4 - (mn.y + mx.y) * 0.5, 29.5 - mn.z)) @ p.matrix_world
# warm-white wash lights around the panda (as at IFS at night)
for i, (lx, lz) in enumerate([(-5.2, 30.0), (8.0, 30.0), (-5.2, 44.0), (8.0, 44.0)]):
    box('PandaWash_%d' % i, lx - 0.9, lx + 0.9, 3.15, 3.25, lz, lz + 0.28, m_white)
sign_auto('cx_ifs', 4.0, 4.05, 62.5, 10.5, emission=3.0, name='Neon_IFS')
# vertical LED strips either side of the tower
for i, (xx, mat) in enumerate([(-8.5, m_cyan), (16.5, m_mag)]):
    box('TowerLED_%d' % i, xx - 0.22, xx + 0.22, 4.10, 4.40, 24.0, 94.0, mat)

# ---- 3D naked-eye screen + second mall block at right ------------------------------------------
place_center(MALL2, 32.0, 10.0, z=0.0, sx=16.5, sy=12.5, sz=17.0, name='Mall_Right')
# L-shaped LED screen: big front face + side return, emissive painted atlas
box('Screen_Frame', 23.6, 41.4, -2.9, -2.2, 3.6, 22.4, m_metal, tile=2.0)
sign_auto('cx_3d', 30.6, -2.98, 12.6, 15.0, emission=3.6, name='LED_3D_Screen')
box('Screen_ReturnFrame', 41.4, 42.2, -2.9, 4.6, 3.6, 22.4, m_metal, tile=2.0)
sign_auto('cx_china', 42.28, 0.8, 12.0, 7.2, emission=3.2, rotz=90, name='LED_3D_Return')
box('ScreenTopLED', 23.4, 41.6, -3.02, -2.86, 22.6, 23.0, m_cyan)
box('ScreenBotLED', 23.4, 41.6, -3.02, -2.86, 3.1, 3.5, m_mag)

# ---- Taikoo Li low-rise Sichuan block on the left + paifang -----------------------------------
for i, (cx, fy, tw, sk, sw) in enumerate([(-46.5, 8.5, 9.8, 'cx_longchaoshou', 3.0), (-35.6, 8.2, 10.2, 'cx_hotpot', 3.3), (-24.6, 8.5, 9.6, 'cx_coffee', 2.8)]):
    c = clone(CITY, 0, 0, 0, sx=tw / CITY.w, sy=tw / CITY.w, sz=(tw / CITY.w) * 1.55, name='Taikoo_Courtyard_%d' % i)
    mn, mx = objs_bbox([c])
    c.matrix_world = Matrix.Translation((cx - (mn.x + mx.x) * 0.5, fy - mn.y, 0.04 - mn.z)) @ c.matrix_world
    sign_auto(sk, cx, fy - 0.04, 3.15, sw, emission=2.6, name='Neon_%s' % sk)
    box('TaikooEaveGlow_%d' % i, cx - sw * 0.55, cx + sw * 0.55, fy - 0.10, fy - 0.04, 2.42, 2.52, m_warm)
# second row of Taikoo Li roofs behind
for i, (cx, fy) in enumerate([(-42.0, 21.0), (-29.0, 22.0), (-16.5, 21.0)]):
    c = clone(CITY, 0, 0, 0, sx=5.6, sy=5.6, sz=8.6, name='Taikoo_Rear_%d' % i)
    mn, mx = objs_bbox([c])
    c.matrix_world = Matrix.Translation((cx - (mn.x + mx.x) * 0.5, fy - mn.y, 0.04 - mn.z)) @ c.matrix_world
# Taikoo Li paifang gate
c = clone(PAIFANG, 0, 0, 0, target_h=8.6, name='Taikoo_Paifang')
mn, mx = objs_bbox([c])
c.matrix_world = Matrix.Translation((-36.0 - (mn.x + mx.x) * 0.5, -10.5 - mn.y, 0.1 - mn.z)) @ c.matrix_world
sign_auto('cx_taikoo', -36.0, -10.58, 7.35, 4.4, emission=3.0, name='Plaque_Taikoo')

# ---- 春熙路 neon gateway (steel frame + big glowing road sign) --------------------------------
for k, gx in enumerate((-12.5, -2.5)):
    cylinder('ChunxiGate_Post_%d' % k, gx, -20.0, 0.0, 9.6, 0.26, 0.22, m_metal, seg=10, tile=0.8)
box('ChunxiGate_Beam', -13.1, -1.9, -20.24, -19.86, 8.6, 10.4, m_metal, tile=1.5)
sign_auto('cx_chunxi', -7.5, -20.28, 8.3, 9.4, emission=3.2, name='Neon_ChunxiRoad')
box('GateUnderLED', -12.6, -2.4, -20.12, -19.98, 8.46, 8.62, m_mag)
box('GateUnderLED2', -12.6, -2.4, -20.12, -19.98, 10.38, 10.52, m_cyan)

# ---- background towers -------------------------------------------------------------------------
place_center(TOWER_M, -43.0, 44.0, z=0.0, target_h=66.0, rotz=-6, name='BG_Tower_L')
place_center(TOWER_M, 50.0, 50.0, z=0.0, target_h=72.0, rotz=8, name='BG_Tower_R')
place_center(TOWER_F, 26.0, 52.0, z=0.0, target_h=58.0, rotz=10, name='BG_Futuristic')
place_center(TOWER_H, -26.0, 46.0, z=0.0, target_h=54.0, name='BG_Apartment')
place_center(TOWER_H, 74.0, 38.0, z=0.0, target_h=48.0, name='BG_Apartment2')

# ---- street furniture --------------------------------------------------------------------------
for i, (lx, ly) in enumerate([(-44.0, -30.0), (-28.0, -30.0), (-13.0, -30.0), (12.0, -30.0), (26.0, -30.0), (40.0, -30.0), (48.0, -18.0)]):
    place_center(LAMP, lx, ly, z=0.04, target_h=5.6, rotz=0, name='Lamp_%d' % i)
    sphere('LampGlow_%d' % i, lx, ly - 0.62, 5.45, 0.20, m_warm, seg=8, rings=6)
for i, (px, py) in enumerate([(-47.0, -22.0), (-20.0, -22.0), (4.0, -24.0), (22.0, -22.0), (44.0, -22.0), (-33.0, 13.2), (16.5, 14.5)]):
    place_center(PLANTER, px, py, z=0.04, target_h=1.05, name='Planter_%d' % i)
for i, (px, py) in enumerate([(-38.0, -25.0), (-4.0, -25.5), (34.0, -25.0), (-22.0, -27.0)]):
    place_center(BALL, px, py, z=0.04, target_h=1.75, name='Topiary_%d' % i)
for i, (bx, by) in enumerate([(-16.0, -13.5), (8.0, -16.5), (30.0, -17.0), (44.0, -12.0)]):
    place_center(BENCH, bx, by, z=0.04, target_w=1.9, rotz=180, name='Bench_%d' % i)
place_center(CART, 16.5, -13.0, z=0.04, target_h=2.15, rotz=10, name='Cart_Longchaoshou')
place_center(CART, 44.5, -8.5, z=0.04, target_h=2.15, rotz=-12, name='Cart_Coffee')
place_center(UMB, 48.5, -13.5, z=0.04, target_h=2.65, name='Umbrella_cafe')
place_center(UMB, 43.0, -14.8, z=0.04, target_h=2.65, name='Umbrella_cafe2')
for i, (ex, ey) in enumerate([(-43.5, 4.2), (-32.6, 4.0), (-21.6, 4.2), (44.0, 4.0)]):
    place_center(EVER, ex, ey, z=0.04, target_h=1.35, name='Evergreen_%d' % i)

# ---- lights: plaza strings, LED bands, up-lights ----------------------------------------------
# festoon strings across the plaza between light poles
for i in range(5):
    xa = -46.0 + i * 13.0
    string_lights('PlazaString_%d' % i, (xa, -27.0, 5.4), (xa + 10.0, -4.0, 6.6), n=14, sag=1.1, color=(1.0, 0.76, 0.46), strength=8.0, r=0.065, wire=True)
for i, (xa, xb) in enumerate([(-40.0, -22.0), (-22.0, -6.0), (-6.0, 10.0), (12.0, 28.0)]):
    string_lights('FrontString_%d' % i, (xa, -32.0, 5.2), (xb, -32.4, 5.3), n=12, sag=0.8, color=(1.0, 0.74, 0.42), strength=8.0, r=0.06, wire=True)
# LED trims: podium base, mall base, roof crown
box('PodiumGlow', -19.5, 27.5, -6.35, -6.2, 0.35, 0.62, m_gold)
box('MallRightGlow', 15.2, 48.8, -2.7, -2.55, 0.35, 0.60, m_cyan)
box('TowerCrownGlow', -8.2, 16.2, 4.15, 4.45, 95.8, 96.6, m_white)
box('MallRightRoofGlow', 15.2, 48.8, -2.72, -2.56, 21.4, 21.9, m_mag)
box('TaikooWallWash', -50.0, -18.0, 7.9, 8.0, 0.3, 0.42, m_warm)
for i, lx in enumerate([-50.0, -33.0, -16.0]):
    box('PlazaUpLight_%d' % i, lx - 1.2, lx + 1.2, -8.0, -7.6, 0.05, 0.12, m_warm)

finish(SLUG)
