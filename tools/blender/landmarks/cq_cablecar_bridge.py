# -*- coding: utf-8 -*-
"""长江索道 / 东水门大桥 (cq_cablecar_bridge) -- 180 m double-deck cable-stayed bridge segment:
two white A-shaped pylons (56 m), red-orange Warren truss, 4-lane deck + lower rail deck, fan stay cables;
in front: Yangtze River cableway with two lattice towers, twin catenary cables and two mint.gg CC0 red gondolas.
Run: blender -b --factory-startup -P tools/blender/landmarks/cq_cablecar_bridge.py
Bridge axis = X; river/front = -Y; bottom z=0; centred.
"""
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cq_kit as K

K.reset()
k = K.kit_mats()
check = k
concrete = k['concrete']; stone = k['stone']; white = k['white_gloss']; steel = k['steel']; steel_d = k['steel_dark']
red = k['steel_red']
pylon_m = K.pbr('CQ_BridgePylonWhite', base_color=(0.76, 0.77, 0.76), rough=0.52, metal=0.05)
cable_m = K.pbr('CQ_StayCable', base_color=(0.80, 0.82, 0.84), rough=0.35, metal=0.7)
truss_red = K.pbr('CQ_TrussRed', base_color=(0.55, 0.105, 0.055), rough=0.45, metal=0.4)
warm = K.emat('CQ_BridgeWarm', (1.0, 0.42, 0.12), 2.8)
warm_soft = K.emat('CQ_BridgeWarmSoft', (1.0, 0.66, 0.34), 2.2)
av_red = K.emat('CQ_AviationRed', (1.0, 0.04, 0.015), 7.0)
lamp_warm = K.emat('CQ_LampWarm', (1.0, 0.76, 0.42), 8.0)
GONDOLA = K.source(os.path.join(K.MINT, 'red-cable-car-gondola.glb'), key='gondola', decimate=0.8, rename='CableCar')
road_m = K.pbr('CQ_RoadHwy', base='road_hwy.jpg', rough=0.86)

# ---- helper: rectangular bar between two 3D points --------------------------------------------
def strut(name, p0, p1, w, mat, h=None):
    p0 = Vector(p0); p1 = Vector(p1); h = h or w
    t = p1 - p0; L = t.length
    if L < 1e-6:
        return
    t.normalize()
    up = Vector((0, 0, 1)) if abs(t.z) < 0.95 else Vector((1, 0, 0))
    n1 = t.cross(up).normalized(); n2 = t.cross(n1).normalized()
    cs = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    V = []
    for p in (p0, p1):
        for (a, b) in cs:
            V.append(tuple(p + n1 * (a * w / 2) + n2 * (b * h / 2)))
    F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    uv = [[(0, 0), (0, 1), (1, 1), (1, 0)], [(0, 0), (0, 1), (1, 1), (1, 0)], [(0, 0), (0, 1), (1, 1), (1, 0)],
          [(0, 0), (0, 1), (1, 1), (1, 0)], [(0, 0), (0, 1), (1, 1), (1, 0)], [(0, 0), (0, 1), (1, 1), (1, 0)]]
    K.add_mesh(name, V, F, uv, mat)


# =========================================================================== 1. bridge deck + truss
DECK_Z = 24.0
DECK_W = 16.4
BR_HALF = 90.0
K.road_deck('BridgeRoad', [(-91.0, 0, DECK_Z), (91.0, 0, DECK_Z)], DECK_W, k, road_m, thickness=0.85, lane_v=24.0,
            parapet=0.95, parapet_w=0.34, concrete=concrete, bottom=True, rail=steel)
# lower rail deck (z 15.5) with twin rails
K.box('RailDeck', 0, 0, 15.72, 182.0, 11.0, 0.50, concrete, uvm=0.22)
for sy in (-1.6, 1.6):
    K.box('Rail_%d' % int(sy * 10), 0, sy, 16.06, 181.0, 0.14, 0.16, steel, uvm=0.6)
    K.box('RailWeb_%d' % int(sy * 10), 0, sy, 15.92, 181.0, 0.06, 0.18, steel_d, uvm=0.6)
# transverse floor beams (connect truss planes under/above decks)
for i in range(31):
    x = -90.0 + i * 6.0
    K.box('FloorBeamT%d' % i, x, 0, 23.55, 0.42, 17.2, 0.55, truss_red, uvm=0.5)
    K.box('FloorBeamB%d' % i, x, 0, 16.05, 0.40, 16.6, 0.45, truss_red, uvm=0.5)
# red-orange Warren truss planes at y = +-8.05 (z 16.5 .. 24.35)
TY = 8.05
TZ0, TZ1 = 16.55, 24.45
for sy in (-1, 1):
    y = sy * TY
    K.box('TrussTop_%d' % sy, 0, y, TZ1, 182.0, 0.72, 0.72, truss_red, uvm=0.35)
    K.box('TrussBot_%d' % sy, 0, y, TZ0, 182.0, 0.78, 0.78, truss_red, uvm=0.35)
    for i in range(31):
        x = -90.0 + i * 6.0
        K.box('TrussVert_%d_%d' % (sy, i), x, y, (TZ0 + TZ1) / 2, 0.52, 0.52, TZ1 - TZ0 - 0.5, truss_red, uvm=0.4)
        if i < 30:
            x2 = x + 6.0
            if i % 2 == 0:
                strut('TrussDiag_%d_%d' % (sy, i), (x, y, TZ1 - 0.25), (x2, y, TZ0 + 0.25), 0.44, truss_red)
            else:
                strut('TrussDiag_%d_%d' % (sy, i), (x, y, TZ0 + 0.25), (x2, y, TZ1 - 0.25), 0.44, truss_red)
    # warm LED strips along outer faces of the truss chords (night signature)
    K.box('TrussGlowTop_%d' % sy, 0, sy * (TY + 0.46), TZ1, 180.0, 0.10, 0.18, warm, uvm=1)
    K.box('TrussGlowBot_%d' % sy, 0, sy * (TY + 0.46), TZ0, 180.0, 0.10, 0.18, warm, uvm=1)
    # red-orange vertical accents at panel points (lit)
    for i in range(0, 31, 3):
        K.box('TrussGlowV_%d_%d' % (sy, i), -90.0 + i * 6.0, sy * (TY + 0.32), (TZ0 + TZ1) / 2, 0.16, 0.08, 6.4, warm_soft, uvm=1)

# =========================================================================== 2. white A-shaped pylons (56 m) + fan stay cables
PYL = [-38.0, 38.0]
PYL_H = 56.0
for px in PYL:
    # pile cap + leg feet
    K.box('PylonCap_%d' % int(px), px, 0, 1.15, 8.0, 15.0, 2.3, concrete, uvm=0.25)
    leg_pts = []
    for sgn in (-1, 1):
        secs = []
        rings = 13
        for r in range(rings + 1):
            t = r / rings
            z = t * PYL_H
            yy = sgn * (6.4 * (1 - 0.80 * t) + 0.9)
            xx = px + 0.9 * math.sin(math.pi * t) + 0.35 * t
            hx = 1.55 * (1 - 0.30 * t); hy = 1.45 * (1 - 0.35 * t)
            ring = []
            for j in range(12):
                a = 2 * math.pi * j / 12
                ct, st = math.cos(a), math.sin(a)
                ring.append((xx + hx * math.copysign(abs(ct) ** 0.72, ct), yy + hy * math.copysign(abs(st) ** 0.72, st), z))
            secs.append(ring)
        K.loft('PylonLeg_%d_%d' % (int(px), sgn), secs, pylon_m, cap_start=False, cap_end=True, u_repeat=2.0,
               v_coords=[s / rings * (PYL_H / 8.0) for s in range(rings + 1)], smooth=True)
        # foot block
        K.box('PylonFoot_%d_%d' % (int(px), sgn), px, sgn * 6.4, 2.6, 3.8, 3.8, 0.8, concrete, uvm=0.3)
        # white edge light strip along the outer face of each leg
        pts = [(px + 0.9 * math.sin(math.pi * t) + 0.35 * t, sgn * (6.4 * (1 - 0.80 * t) + 0.9) + sgn * (1.45 * (1 - 0.35 * t) + 0.12), t * PYL_H) for t in [i / 10 for i in range(1, 11)]]
        K.tube('PylonGlow_%d_%d' % (int(px), sgn), pts, 0.11, warm_soft, sides=5)
    # cross beams between the legs
    for (zz, ww, hh) in [(33.0, 2.4, 1.8), (47.5, 2.2, 1.6)]:
        t = zz / PYL_H
        gap = 2 * (6.4 * (1 - 0.80 * t) + 0.9)
        K.box('PylonBeam_%d_%d' % (int(px), int(zz)), px + 0.9 * math.sin(math.pi * t) + 0.35 * t, 0, zz, ww, gap + 1.4, hh, pylon_m, uvm=0.25)
    # saddle / anchor block at the top
    K.box('PylonSaddle_%d' % int(px), px + 0.35, 0, PYL_H - 1.2, 3.4, 5.2, 2.2, pylon_m, uvm=0.25)
    K.box('PylonSaddleGlow_%d' % int(px), px + 0.35, 0, PYL_H - 2.5, 3.6, 5.4, 0.16, warm, uvm=1)
    # aviation light
    K.cyl('PylonAv_%d' % int(px), (px + 0.35, 0, PYL_H - 0.2), (px + 0.35, 0, PYL_H + 1.6), 0.16, 0.10, av_red, sides=6)
    # fan stay cables: 8 per side per plane (two planes at y=+-6.6)
    for sgn in (-1, 1):
        for pl in (-1, 1):
            for i in range(8):
                ax = px + sgn * (11.0 + i * 5.6)
                ax = max(-88.0, min(88.0, ax))
                az = DECK_Z + 1.05
                ty = pl * 1.55; tz = PYL_H - 3.0 - i * 0.42
                top = (px + 0.35 + sgn * 0.4, ty, tz)
                bot = (ax, pl * (DECK_W / 2 - 0.1), az)
                K.cyl('Stay_%d_%d_%d_%d' % (int(px), sgn, pl, i), top, bot, 0.13, 0.13, cable_m, sides=5)
                # cable anchor glow at deck
                K.box('StayAnchor_%d_%d_%d_%d' % (int(px), sgn, pl, i), ax, pl * (DECK_W / 2 + 0.25), az - 0.1, 0.55, 0.34, 0.34, warm_soft, uvm=1)

# =========================================================================== 3. piers, abutments, approach embankments
for i, x in enumerate([-72.0, 72.0]):
    K.box('PierCol_%d' % i, x, 0, 7.2, 2.3, 9.0, 14.4, concrete, uvm=0.22)
    K.box('PierCap_%d' % i, x, 0, 14.9, 3.0, 13.6, 1.2, concrete, uvm=0.25)
    K.box('PierFoot_%d' % i, x, 0, 0.8, 4.2, 12.5, 1.6, stone, uvm=0.3)
for sgn in (-1, 1):
    K.box('Abutment_%d' % sgn, sgn * 92.0, 0, 7.6, 3.6, 19.0, 15.2, concrete, uvm=0.22)
    K.box('AbutmentCap_%d' % sgn, sgn * 92.0, 0, 15.4, 4.2, 19.6, 0.9, stone, uvm=0.3)

# =========================================================================== 4. bridge deck lamps (both sides)
K.lamps_along('BridgeLampL', [(-86.0 + i * 6.0, -TY - 0.55, DECK_Z + 0.95) for i in range(29)], 16.0, 0.0, z_extra=0.0, h=7.6, k=k, mat_glow=lamp_warm, arm=1.3)
K.lamps_along('BridgeLampR', [(-86.0 + i * 6.0, TY + 0.55, DECK_Z + 0.95) for i in range(29)], 16.0, 0.0, z_extra=0.0, h=7.6, k=k, mat_glow=lamp_warm, arm=1.3)
# =========================================================================== 5. Yangtze River cableway (in front of the bridge, y = -13.5)
CW_Y1, CW_Y2 = -12.4, -14.6
CW_X = 84.0
CW_H = 42.5
for sgn in (-1, 1):
    x = sgn * CW_X
    K.box('CwBase_%d' % sgn, x, (CW_Y1 + CW_Y2) / 2, 0.9, 4.6, 6.4, 1.8, concrete, uvm=0.3)
    for yy in (CW_Y1, CW_Y2):
        # lattice leg: two column chords + cross bracing
        for dx in (-0.55, 0.55):
            K.box('CwLeg_%d_%d_%d' % (sgn, int(yy * 10), int(dx * 10)), x + dx, yy, CW_H / 2 + 0.6, 0.34, 0.34, CW_H - 1.2, steel_d, uvm=0.5)
        for zz in range(4, 42, 5):
            strut('CwBrace_%d_%d_%dA' % (sgn, int(yy * 10), zz), (x - 0.55, yy, zz), (x + 0.55, yy, zz + 4.4), 0.16, steel)
            strut('CwBrace_%d_%d_%dB' % (sgn, int(yy * 10), zz), (x + 0.55, yy, zz), (x - 0.55, yy, zz + 4.4), 0.16, steel)
    # cross portal beams between the two legs
    for zz in (8.0, 18.0, 28.0, 38.0):
        K.box('CwPortal_%d_%d' % (sgn, int(zz)), x, (CW_Y1 + CW_Y2) / 2, zz, 0.5, 3.4, 0.5, steel_d, uvm=0.5)
    # top sheave beam + red beacon
    K.box('CwTopBeam_%d' % sgn, x, (CW_Y1 + CW_Y2) / 2, CW_H + 0.3, 1.7, 4.8, 1.2, steel_d, uvm=0.4)
    K.cyl('CwBeacon_%d' % sgn, (x, (CW_Y1 + CW_Y2) / 2, CW_H + 0.9), (x, (CW_Y1 + CW_Y2) / 2, CW_H + 2.1), 0.12, 0.07, av_red, sides=6)
    K.box('CwFoot_%d' % sgn, x, CW_Y1, 3.2, 2.2, 2.2, 2.8, concrete, uvm=0.3)
    K.box('CwFoot2_%d' % sgn, x, CW_Y2, 3.2, 2.2, 2.2, 2.8, concrete, uvm=0.3)


def cable_z(x, y):
    t = (x + CW_X) / (2 * CW_X)
    t = max(0.0, min(1.0, t))
    return CW_H - 0.1 - 8.0 * 4 * t * (1 - t)


for yy in (CW_Y1, CW_Y2):
    pts = [(x, yy, cable_z(x, yy)) for x in [-CW_X + i * 4.2 for i in range(41)]]
    K.tube('CwCable_%d' % int(yy * 10), pts, 0.075, steel_d, sides=5)
    pts2 = [(p[0], p[1], p[2] + 0.55) for p in pts]
    K.tube('CwHaul_%d' % int(yy * 10), pts2, 0.035, steel, sides=4)

# two red gondolas hanging from the cables (mint.gg CC0 red-cable-car-gondola, scaled ~2x)
GOND = [(-21.0, CW_Y1), (27.0, CW_Y2)]
for i, (gx, gy) in enumerate(GOND):
    cz = cable_z(gx, gy)
    gz = cz - 6.35
    K.place(GONDOLA, gx, gy, gz, 2.7, 2.7, 2.7, name='Gondola%d' % i)
    # carriage + hanger arm/rods
    K.box('GondCarriage%d' % i, gx, gy, cz + 0.18, 1.5, 0.42, 0.42, steel_d, uvm=0.4)
    K.box('GondArm%d' % i, gx, gy, cz - 0.55, 0.25, 0.25, 1.2, steel_d, uvm=0.4)
    for sx in (-0.55, 0.55):
        K.cyl('GondRod_%d_%d' % (i, int(sx * 10)), (gx + sx * 1.2, gy, gz + 4.9), (gx + sx * 0.75, gy, cz - 0.4), 0.07, 0.07, steel_d, sides=5)
    # warm lit cabin windows (front + sides)
    for (sx, face) in [(-0.62, 'L'), (0.62, 'R')]:
        pass
    gw = K.emat('CQ_GondWarm', (1.0, 0.72, 0.36), 2.6)
    K.front_quad('GondWinF%d' % i, gx - 0.78, gx + 0.78, gz + 2.0, gz + 3.35, gy - 1.28, gw)
    K.quad('GondWinL%d' % i, [(gx - 1.10, gy + 0.55, gz + 2.0), (gx - 1.10, gy - 0.55, gz + 2.0), (gx - 1.10, gy - 0.55, gz + 3.35), (gx - 1.10, gy + 0.55, gz + 3.35)], gw)
    K.quad('GondWinR%d' % i, [(gx + 1.10, gy - 0.55, gz + 2.0), (gx + 1.10, gy + 0.55, gz + 2.0), (gx + 1.10, gy + 0.55, gz + 3.35), (gx + 1.10, gy - 0.55, gz + 3.35)], gw)

# =========================================================================== 6. export
rec = K.finalize('cq_cablecar_bridge', extra='Dongshuimen Bridge segment (180 m): 2 white A pylons 56 m, 64 fan stay cables, red-orange double-deck Warren truss, 4-lane deck; Yangtze cableway: 2 lattice towers 42.5 m, twin catenary cables, 2 mint.gg CC0 red gondolas')
