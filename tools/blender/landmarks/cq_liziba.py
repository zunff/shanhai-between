# -*- coding: utf-8 -*-
"""李子坝轻轨穿楼 (cq_liziba) -- 9-storey residential block (mint.gg CC0 brick + modern apartments) pierced
through floors 5-7 by a straddle-beam monorail track + 4-car train, with viewing platform, mural embankment
and green CRT Line-2 station signs.
Run: blender -b --factory-startup -P tools/blender/landmarks/cq_liziba.py
"""
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cq_kit as K

K.reset()
k = K.kit_mats()
rng = random.Random(20261222)
stone = k['stone']; stone_w = k['stone_warm']; concrete = k['concrete']
white = k['white_gloss']; steel = k['steel']; steel_d = k['steel_dark']; dark = k['dark']; wood = k['wood']
eave = K.emat('CQ_LizGold', (1.0, 0.60, 0.24), 2.4)
green = K.pbr('CQ_TrainGreen', base_color=(0.035, 0.42, 0.20), rough=0.38, metal=0.25)
train_white = K.pbr('CQ_TrainWhite', base_color=(0.82, 0.84, 0.85), rough=0.34, metal=0.25)
train_dark = K.pbr('CQ_TrainGlass', base_color=(0.025, 0.05, 0.08), rough=0.10, metal=0.55)
pier_white = K.pbr('CQ_LizPier', base_color=(0.63, 0.64, 0.63), rough=0.72)
grass = K.pbr('CQ_Grass', base_color=(0.075, 0.155, 0.05), rough=0.95)
train_win = K.emat('CQ_TrainWin', (0.82, 0.92, 1.0), 1.35)
train_win_warm = K.emat('CQ_TrainWinWarm', (1.0, 0.78, 0.46), 1.25)
station_glow = K.emat('CQ_LizStationGlow', (1.0, 0.70, 0.40), 2.4)
red_shop = K.pbr('CQ_ShopAwningRed', base_color=(0.55, 0.10, 0.06), rough=0.6)
blue_shop = K.pbr('CQ_ShopAwningBlue', base_color=(0.06, 0.20, 0.44), rough=0.6)

# ---- sources -------------------------------------------------------------------------------
BRICK = K.source(os.path.join(K.CITY, 'brick-apartment-building.glb'), key='lz_brick', decimate=0.74, rename='BrickApt')
MODERN = K.source(os.path.join(K.CITY, 'modern-apartment-building.glb'), key='lz_modern', decimate=0.74, rename='ModernApt')
MONO = K.source(os.path.join(K.MINT, 'monorail-train.glb'), key='lz_mono', decimate=0.72, rename='MonorailNose')
ROCK = K.source(os.path.join(K.MINT, 'mossy-boulder.glb'), key='lz_rock', decimate=0.36, rename='MossyBoulder')
CAMPHOR = K.source(os.path.join(K.VEG, 'camphor.glb'), key='camphor')
GINKGO = K.source(os.path.join(K.VEG, 'ginkgo.glb'), key='ginkgo')

# =========================================================================== 1. ground: road, sidewalks, platform
K.box('GroundBase', 0, 4.0, 0.03, 74.0, 34.0, 0.10, concrete, uvm=0.12)
K.road_deck('FrontRoad', [(-36, -7.9, 0.10), (36, -7.9, 0.10)], 6.0, k, K.pbr('CQ_RoadTwo', base='road_two.jpg', rough=0.88),
            thickness=0.10, lane_v=20.0, barrier=False, bottom=False)
K.box('SidewalkNear', 0, -4.4, 0.17, 64.0, 2.4, 0.34, stone_w, uvm=0.35)
K.box('KerbNear', 0, -5.66, 0.20, 64.0, 0.24, 0.40, stone, uvm=0.5)
K.box('KerbFar', 0, -10.14, 0.20, 64.0, 0.24, 0.40, stone, uvm=0.5)
K.box('SidewalkFar', 0, -10.9, 0.16, 64.0, 1.4, 0.32, stone_w, uvm=0.35)

# raised viewing platform (across the road) y -16.2 .. -11.5, top z=1.15
K.box('ViewPlatform', 0.0, -13.9, 0.56, 38.0, 4.8, 1.12, concrete, uvm=0.3)
K.box('ViewPlatformTop', 0.0, -13.9, 1.15, 38.3, 5.0, 0.12, stone_w, uvm=0.35)
for i in range(4):
    K.box('ViewStep%d' % i, 0.0, -11.35 - i * 0.30, 1.02 - i * 0.25, 7.0, 0.34, 0.24, stone, uvm=0.4)
# platform railings (steel posts + top/mid rails) on three sides
for (xa, xb, yy) in [(-19.0, 19.0, -16.35), (-19.0, -19.0, -13.9), (19.0, 19.0, -13.9)]:
    K.box('ViewRailTop_%d_%d' % (int(xa), int(yy * 10)), (xa + xb) / 2, yy, 2.40, abs(xb - xa) + 0.12, 0.10, 0.10, steel, uvm=0.4)
    K.box('ViewRailMid_%d_%d' % (int(xa), int(yy * 10)), (xa + xb) / 2, yy, 1.92, abs(xb - xa) + 0.12, 0.07, 0.07, steel, uvm=0.4)
    n = max(2, int(abs(xb - xa) / 2.0) + 1)
    for i in range(n):
        p = xa + (xb - xa) * i / (n - 1)
        K.cyl('ViewRailPost_%d_%d_%d' % (int(xa), int(yy * 10), i), (p, yy, 1.21), (p, yy, 2.42), 0.045, 0.045, steel, sides=6)
# platform sign + lamps + trees + bench
K.sign_quad('ViewSign', 'sign_liziba.png', -10.5, 2.55, -16.52, 5.2, 1.30, strength=1.5)
K.box('ViewSignPillarL', -13.0, -16.5, 1.75, 0.16, 0.16, 1.9, steel_d, uvm=0.6)
K.box('ViewSignPillarR', -8.0, -16.5, 1.75, 0.16, 0.16, 1.9, steel_d, uvm=0.6)
for i, x in enumerate([-15.6, -2.0, 15.6]):
    K.lamp_post('PlatLamp%d' % i, x, -15.7, 1.21, 4.0, k, arm=0.7, dirx=(1 if x < 0 else -1))
K.tree(CAMPHOR, -17.0, -14.2, 1.21, 0.42, 20, name='PlatTreeL')
K.tree(GINKGO, 17.2, -14.2, 1.21, 0.38, 80, name='PlatTreeR')
K.box('PlatBenchSeat', 11.0, -14.9, 1.66, 2.2, 0.55, 0.13, wood, uvm=0.7)
K.box('PlatBenchBack', 11.0, -15.2, 2.04, 2.2, 0.10, 0.68, wood, uvm=0.7)
for sx in (10.1, 11.9):
    K.box('PlatBenchLeg%d' % int(sx * 10), sx, -14.9, 1.40, 0.10, 0.5, 0.42, steel_d, uvm=0.6)
# road lamps
for i, x in enumerate([-26.0, -7.0, 13.0, 28.0]):
    K.lamp_post('RoadLamp%d' % i, x, -10.45, 0.36, 6.4, k, arm=0.9, dirx=(1 if x < 0 else -1))

# =========================================================================== 2. main residential block: lower 4 floors (mint brick), station 5-7 (z 12.8..18.6), upper 2.5 floors
BZ0 = 0.32
LOW_H = 12.6
K.box('BldgBase', 0, 2.3, 0.45, 31.0, 12.0, 0.5, concrete, uvm=0.3)
K.place_mm(BRICK, -7.35, 2.35 + 10.9 / 2, BZ0, width=14.5, depth=10.9, height=LOW_H, name='LowerWest')
K.place_mm(BRICK, 7.35, 2.35 + 10.9 / 2, BZ0, width=14.5, depth=10.9, height=LOW_H, name='LowerEast')
LOW_TOP = BZ0 + LOW_H  # 12.92

# station / through-building structure
ST0 = LOW_TOP           # floor slab top ~13.2
K.box('StationSlab', 0, 2.35, ST0 + 0.16, 30.6, 11.4, 0.42, concrete, uvm=0.3)
SLAB_TOP = ST0 + 0.37
ST_TOP = SLAB_TOP + 5.15   # roof underside ~18.44
K.box('StationRoof', 0, 2.35, ST_TOP + 0.25, 30.6, 11.4, 0.50, concrete, uvm=0.3)
ROOF_TOP = ST_TOP + 0.50

# station side walls: leave a train-portal opening in the middle (z 14.35..17.55)
for sx in (-1, 1):
    x = sx * 14.95
    K.box('StSideLow%d' % sx, x, 2.35, (SLAB_TOP + 14.35) / 2, 0.55, 11.0, 14.35 - SLAB_TOP, concrete, uvm=0.3)
    K.box('StSideHigh%d' % sx, x, 2.35, (17.55 + ST_TOP) / 2, 0.55, 11.0, ST_TOP - 17.55, concrete, uvm=0.3)
    # portal trim frame
    K.box('StPortalFrameT%d' % sx, x + sx * 0.05, 2.35, 17.62, 0.8, 4.6, 0.28, steel, uvm=0.5)
    K.box('StPortalFrameB%d' % sx, x + sx * 0.05, 2.35, 14.28, 0.8, 4.6, 0.28, steel, uvm=0.5)
    # side glazing strips near the portal corners
    for yy in (-2.3, 0.4, 6.9):
        K.box('StSideGlow%d_%d' % (sx, int(yy * 10)), x + sx * 0.31, yy, 15.98, 0.06, 1.5, 1.25, station_glow, uvm=1)

# front facade of the station: open central bay for the train + piers + glass panels + backlit interior
for i, x in enumerate([-14.6, -7.4, 0.0, 7.4, 14.6]):
    K.box('StCol%d' % i, x, -2.95, (SLAB_TOP + ST_TOP) / 2, 0.72, 0.72, ST_TOP - SLAB_TOP, concrete, uvm=0.4)
    K.box('StColTrim%d' % i, x, -2.95, 18.2, 0.86, 0.86, 0.30, steel, uvm=0.5)
# glass balustrade panels in the central bay at the platform edge (above the track, y=-2.6, z 16.3..17.4)
for x0 in (-7.0, 0.4, 7.8):
    K.box('StGlassPanel_%d' % int(x0 * 10), x0 + 3.0, -2.72, 16.85, 6.0, 0.08, 1.05, train_dark, uvm=1)
    K.box('StGlassRail_%d' % int(x0 * 10), x0 + 3.0, -2.72, 17.42, 6.1, 0.10, 0.08, steel, uvm=0.5)
# interior: back wall, floor/ceiling light bands, platform edge
K.box('StBackWall', 0, 7.2, 15.95, 30.0, 0.25, 4.9, k['glass_dark'], uvm=0.3)
for zz in (SLAB_TOP + 0.22, ST_TOP - 0.22):
    K.box('StLightBand_%d' % int(zz * 10), 0, 2.35, zz, 28.6, 0.20, 0.16, station_glow, uvm=1)
# warm interior windows on the back wall (visible between train cars / through gaps)
K.window_grid('StInteriorWin', -12.0, 12.0, 14.9, 17.2, 7.02, 8, 2, rng, lit=0.75, wfrac=0.68, hfrac=0.56, warm_bias=0.8, dark_back=False)

# upper block (mint modern apartments) 2.5 floors, z ROOF_TOP .. +7.0
UP_Z = ROOF_TOP
UP_H = 7.0
K.place_mm(MODERN, -7.35, 2.35 + 10.7 / 2, UP_Z, width=14.5, depth=10.7, height=UP_H, name='UpperWest')
K.place_mm(MODERN, 7.35, 2.35 + 10.7 / 2, UP_Z, width=14.5, depth=10.7, height=UP_H, name='UpperEast')
TOP_Z = UP_Z + UP_H
# transfer columns at the corners under the upper block
for x in (-14.9, -7.5, 7.5, 14.9):
    for y in (-2.85, 7.45):
        K.box('TransCol_%d_%d' % (int(x * 10), int(y * 10)), x, y, (SLAB_TOP + UP_Z) / 2, 0.62, 0.62, UP_Z - SLAB_TOP, concrete, uvm=0.35)
# roof clutter: penthouse, water tank, AC boxes, parapet
K.box('RoofParapet', 0, 2.35, TOP_Z + 0.22, 30.9, 11.9, 0.45, concrete, uvm=0.3)
K.box('RoofPenthouse', -5.0, 4.6, TOP_Z + 1.35, 5.0, 3.6, 2.2, k['white'], uvm=0.3)
K.box('RoofPenthouseRoof', -5.0, 4.6, TOP_Z + 2.55, 5.5, 4.1, 0.22, concrete, uvm=0.3)
K.cyl('RoofTank', (5.5, 5.0, TOP_Z + 0.45), (5.5, 5.0, TOP_Z + 2.55), 1.15, 1.15, k['steel'], sides=12)
K.box('RoofAC1', 9.5, 5.4, TOP_Z + 0.82, 1.8, 1.1, 0.8, k['steel'], uvm=0.5)
K.box('RoofAC2', 2.8, 6.2, TOP_Z + 0.75, 1.4, 0.95, 0.65, k['steel'], uvm=0.5)
K.lamp_post('RoofLamp', -11.5, 6.8, TOP_Z + 0.42, 2.6, k, arm=0.5, dirx=1)

# =========================================================================== 3. straddle monorail beam + T piers
BEAM_Y = -0.55
BEAM_TOP = 14.02
BEAM_BOT = 12.52
K.box('TrackBeam', 0, BEAM_Y, (BEAM_TOP + BEAM_BOT) / 2, 58.0, 1.30, BEAM_TOP - BEAM_BOT, pier_white, uvm=0.28)
K.box('BeamSoffit', 0, BEAM_Y, BEAM_BOT - 0.10, 58.2, 0.80, 0.20, concrete, uvm=0.4)
# guide rails on top of the beam
for sy in (-0.48, 0.48):
    K.box('GuideRail_%d' % int(sy * 100), 0, BEAM_Y + sy, BEAM_TOP + 0.08, 57.6, 0.14, 0.16, steel, uvm=0.6)
# side running/check rails + cable trough
for sy in (-0.72, 0.72):
    K.box('BeamSideRail_%d' % int(sy * 100), 0, BEAM_Y + sy, BEAM_TOP - 0.30, 57.6, 0.12, 0.18, steel, uvm=0.6)
K.box('CableTrough', 0, BEAM_Y + 0.82, BEAM_TOP - 0.35, 56.0, 0.30, 0.28, k['steel_dark'], uvm=0.5)
K.lamp_post('TrackLampL', -24.5, BEAM_Y + 0.85, BEAM_TOP, 2.2, k, arm=0.6, dirx=-1)
K.lamp_post('TrackLampR', 24.5, BEAM_Y + 0.85, BEAM_TOP, 2.2, k, arm=0.6, dirx=1)

# T-shaped concrete piers outside the building (x = +-17.2, +-25.4)
for i, x in enumerate([-25.4, -17.2, 17.2, 25.4]):
    K.box('PierCol%d' % i, x, BEAM_Y, 6.0, 1.5, 1.5, 12.0, pier_white, uvm=0.25)
    K.box('PierFoot%d' % i, x, BEAM_Y, 0.45, 2.6, 2.8, 0.9, concrete, uvm=0.3)
    # flared cap beam (T) under the track beam
    K.box('PierCap%d' % i, x, BEAM_Y, 12.1, 1.65, 4.0, 0.85, pier_white, uvm=0.3)
    K.box('PierCapTaper%d' % i, x, BEAM_Y, 12.62, 1.35, 3.2, 0.25, pier_white, uvm=0.3)
    # green-stripe accent on pier
    K.box('PierStripe%d' % i, x, BEAM_Y - 0.76, 8.6, 0.55, 0.06, 1.1, green, uvm=0.6)

# =========================================================================== 4. 4-car monorail train (mint.gg CC0 nose x2 + procedural car bodies)
TRAIN_Z0 = BEAM_TOP + 0.42
CAR_H = 3.55
CAR_HALF_W = 1.44
NOSE_LEN = 4.5
CAR_LEN = 10.3


def rounded_ring(x, zc, half_w, half_h, n=24, power=0.62, scale=1.0):
    ring = []
    for j in range(n):
        th = 2 * math.pi * j / n
        ct, st = math.cos(th), math.sin(th)
        ring.append((x, BEAM_Y + half_w * scale * math.copysign(abs(ct) ** power, ct), zc + half_h * scale * math.copysign(abs(st) ** power, st)))
    return ring


def car(xc, idx, warm=False):
    zc = TRAIN_Z0 + CAR_H / 2
    xs = [xc - CAR_LEN / 2, xc - CAR_LEN * 0.44, xc - CAR_LEN * 0.2, xc + CAR_LEN * 0.2, xc + CAR_LEN * 0.44, xc + CAR_LEN / 2]
    scs = [0.82, 0.97, 1.0, 1.0, 0.97, 0.82]
    secs = [rounded_ring(x, zc, CAR_HALF_W, CAR_H / 2, scale=sc) for x, sc in zip(xs, scs)]
    K.loft('Car%d_Body' % idx, secs, train_white, cap_start=True, cap_end=True, u_repeat=1.0, v_coords=[0, 0.2, 0.4, 0.6, 0.8, 1.0], smooth=True)
    # green waist stripe (both sides) + lower skirt stripe
    for sy in (-1, 1):
        K.box('Car%d_Stripe%d' % (idx, sy), xc, BEAM_Y + sy * (CAR_HALF_W + 0.015), TRAIN_Z0 + 1.28, CAR_LEN * 0.90, 0.05, 0.34, green, uvm=0.8)
        K.box('Car%d_Skirt%d' % (idx, sy), xc, BEAM_Y + sy * (CAR_HALF_W - 0.10), TRAIN_Z0 + 0.30, CAR_LEN * 0.86, 0.22, 0.38, dark, uvm=0.5)
        # dark window band
        K.box('Car%d_WinBand%d' % (idx, sy), xc, BEAM_Y + sy * (CAR_HALF_W + 0.02), zc + 0.38, CAR_LEN * 0.84, 0.045, 0.98, train_dark, uvm=1)
        # lit windows (5 per side)
        for wi in range(5):
            wx = xc - CAR_LEN * 0.34 + wi * CAR_LEN * 0.17
            m = train_win if (not warm or wi % 2) else train_win_warm
            for (ya, yb) in [(BEAM_Y - CAR_HALF_W - 0.05, BEAM_Y - CAR_HALF_W - 0.06), (BEAM_Y + CAR_HALF_W + 0.05, BEAM_Y + CAR_HALF_W + 0.06)]:
                pass
            # outward-facing quad, both sides (y slightly outside the band)
            K.quad('Car%d_Win%d_%dA' % (idx, wi, sy), [(wx - 0.62, BEAM_Y + sy * (CAR_HALF_W + 0.062), zc - 0.02), (wx + 0.62, BEAM_Y + sy * (CAR_HALF_W + 0.062), zc - 0.02), (wx + 0.62, BEAM_Y + sy * (CAR_HALF_W + 0.062), zc + 0.74), (wx - 0.62, BEAM_Y + sy * (CAR_HALF_W + 0.062), zc + 0.74)] if sy < 0 else [(wx + 0.62, BEAM_Y + sy * (CAR_HALF_W + 0.062), zc - 0.02), (wx - 0.62, BEAM_Y + sy * (CAR_HALF_W + 0.062), zc - 0.02), (wx - 0.62, BEAM_Y + sy * (CAR_HALF_W + 0.062), zc + 0.74), (wx + 0.62, BEAM_Y + sy * (CAR_HALF_W + 0.062), zc + 0.74)], m, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
        # doors (dark seams + green edge)
        for dx in (-CAR_LEN * 0.27, CAR_LEN * 0.27):
            K.box('Car%d_Door%d_%d' % (idx, int(dx * 10), sy), xc + dx, BEAM_Y + sy * (CAR_HALF_W + 0.03), TRAIN_Z0 + 1.42, 0.95, 0.05, 2.35, train_dark, uvm=0.8)
    # roof AC units
    for dx in (-2.6, 0.2, 2.4):
        K.box('Car%d_AC%d' % (idx, int(dx * 10)), xc + dx, BEAM_Y, TRAIN_Z0 + CAR_H + 0.10, 1.6, 1.55, 0.30, k['white'], uvm=0.4)
    # underframe / straddle skirts & bogies
    K.box('Car%d_Under' % idx, xc, BEAM_Y, TRAIN_Z0 - 0.12, CAR_LEN * 0.84, 1.9, 0.34, dark, uvm=0.5)
    for dx in (-3.3, 3.3):
        K.box('Car%d_Bogie%d' % (idx, int(dx * 10)), xc + dx, BEAM_Y, TRAIN_Z0 - 0.22, 2.6, 2.2, 0.42, k['steel_dark'], uvm=0.5)
    # gangway at both ends
    for sx in (-1, 1):
        K.box('Car%d_Gang%d' % (idx, sx), xc + sx * (CAR_LEN / 2 - 0.06), BEAM_Y, zc, 0.20, 2.1, 2.7, dark, uvm=0.6)


# 4 cars + 2 mint.gg CC0 noses; nose spans 4.5 m each, train total ~50 m
car(-15.2, 0)
car(-4.85, 1, warm=True)
car(5.5, 2)
car(15.85, 3, warm=True)
# noses: model front is -Y, length along Y (1.68), width X (1.05), height Z (1.89)
for (xc, rz) in [(-22.75, -90), (23.35, 90)]:
    sx = 2.92 / 1.05
    sy = NOSE_LEN / 1.68
    sz = CAR_H / 1.89
    K.place(MONO, xc, BEAM_Y, TRAIN_Z0 - 0.04, sx, sy, sz, rz=rz, name='TrainNose_%d' % int(xc))
# headlights: warm-white glowing lamps on the noses (front tips)
for (xc, sx) in [(-24.85, -1), (25.45, 1)]:
    for sy in (-0.78, 0.78):
        K.box('HeadLamp_%d_%d' % (int(xc), int(sy * 10)), xc - sx * 0.10, BEAM_Y + sy, TRAIN_Z0 + 0.95, 0.16, 0.38, 0.22, K.emat('CQ_HeadLamp', (1.0, 0.90, 0.70), 5.0), uvm=1)

# =========================================================================== 5. facade dressing: shop signs, awnings, ground-floor lights, station signs
K.sign_quad('SignXiaomian', 'sign_xiaomian.png', -8.2, 4.7, -3.12, 5.2, 1.62, strength=1.7)
K.sign_quad('SignHotpot', 'sign_hotpot.png', 7.0, 4.85, -3.12, 5.6, 1.85, strength=1.7)
K.sign_quad('SignLizibaH', 'sign_liziba.png', 0.0, 21.55, -2.98, 8.6, 2.15, strength=1.55)
K.sign_quad('SignLizibaV', 'sign_liziba_vertical.png', 12.75, 21.0, -2.98, 1.72, 6.9, strength=1.6)
K.sign_quad('SignLizibaStation', 'sign_liziba.png', 0.0, 12.55, -3.25, 6.0, 1.5, strength=1.4)
# shop awnings
for i, (x, w, mat) in enumerate([(-9.0, 6.6, red_shop), (-1.5, 4.4, blue_shop), (7.2, 7.4, red_shop)]):
    K.box('Awning%d' % i, x, -3.55, 3.62, w, 1.35, 0.16, mat, uvm=0.6)
    K.box('AwningEdge%d' % i, x, -4.22, 3.52, w, 0.12, 0.26, eave, uvm=1)
# ground-floor shop glow (warm windows on the brick facade at z 1.0..3.1)
K.window_grid('GroundShops', -13.4, 13.4, 0.95, 3.15, -3.06, 9, 1, rng, lit=0.82, wfrac=0.72, hfrac=0.60, warm_bias=0.88)
# warm windows overlays on the lower/upper mint facades (sparser, warm) + balconies glow
K.window_grid('LowerWins', -13.6, 13.6, 5.4, 12.0, -3.10, 10, 3, rng, lit=0.42, wfrac=0.52, hfrac=0.48, warm_bias=0.78)
K.window_grid('UpperWins', -13.6, 13.6, UP_Z + 0.9, TOP_Z - 0.8, -3.08, 10, 2, rng, lit=0.40, wfrac=0.50, hfrac=0.46, warm_bias=0.78)

# =========================================================================== 6. mural embankment, hillside, greenery
# retaining wall + mural on the left side (in front/left of the building)
K.box('MuralWall', -20.8, 0.4, 3.1, 1.0, 8.6, 5.8, stone, uvm=0.3)
# mural quad faces -Y on a wall front at y=-3.9 (x -25.4 .. -16.2)
K.box('MuralBacking', -20.8, -3.75, 3.1, 9.4, 0.25, 5.9, concrete, uvm=0.3)
mural_m = K.pbr('CQ_Mural', base='mural_liziba.jpg', rough=0.72, emit='mural_liziba.jpg', emit_strength=0.12)
K.front_quad('MuralArt', -25.2, -16.4, 0.55, 5.55, -3.90, mural_m)
# right-side smaller retaining wall + greenery slope
K.box('RightWall', 20.8, 0.4, 2.6, 1.0, 8.6, 4.8, stone, uvm=0.3)
# hillside mounds (mossy boulders) and grass beds behind the side walls
K.place_mm(ROCK, -21.5, 4.8, 0.0, width=10.0, depth=9.0, height=7.0, rz=10, name='HillRockL')
K.place_mm(ROCK, 21.2, 5.2, 0.0, width=9.0, depth=8.5, height=6.4, rz=170, name='HillRockR')
K.place_mm(ROCK, -24.5, 9.5, 0.0, width=9.0, depth=7.0, height=8.5, rz=60, name='HillRockL2')
K.box('GrassBedL', -24.2, -1.3, 0.55, 5.0, 5.2, 1.0, grass, uvm=0.2)
K.box('GrassBedR', 22.8, -1.2, 0.50, 4.6, 5.0, 0.9, grass, uvm=0.2)
for i, (x, y, sc, src, rz) in enumerate([(-24.8, 2.0, 0.50, CAMPHOR, 20), (-22.2, 7.6, 0.62, CAMPHOR, 70), (-25.0, 7.0, 0.55, GINKGO, 130), (22.6, 2.0, 0.48, GINKGO, 40), (24.2, 7.4, 0.58, CAMPHOR, 210)]):
    K.tree(src, x, y, 0.9 if i in (1, 2, 4) else 0.15, sc, rz, name='HillTree%d' % i)
# shrubs at road-side beds / under the mural
for i, (x, y) in enumerate([(-24.2, -4.2), (-22.4, -4.8), (-19.8, -4.4), (22.5, -4.3), (24.4, -4.6)]):
    rings = []
    rr0 = 0.62
    for kk in range(5):
        aa = math.pi * kk / 4
        rad = rr0 * math.sin(aa); dz = -rr0 * 0.72 * math.cos(aa)
        rings.append([(x + rad * math.cos(2 * math.pi * j / 7), y + rad * math.sin(2 * math.pi * j / 7), 0.35 + rr0 * 0.7 + dz) for j in range(7)])
    K.loft('Shrub%d' % i, rings, K.pbr('CQ_BushGreen', base_color=(0.07, 0.16, 0.05), rough=0.9))

# export
rec = K.finalize('cq_liziba', extra='Liziba monorail-through-building: mint.gg CC0 brick+modern apartment block pierced at floors 5-7 by straddle beam + 4-car train (mint.gg CC0 noses), viewing platform, mural, CRT Line-2 signs')
