# -*- coding: utf-8 -*-
"""盘龙 / 黄桷湾立交 (cq_panlong_interchange) -- 8D multi-level interchange module (172 m square, 30 m high):
6 elevated ramps (2 loops, S-sweep, diagonal express, front arc, connector) stacked over ground arterials,
box-girder decks with asphalt lane paint, concrete parapets, piers, lamps, green guide gantries, trees and
light CC0 vehicle traffic.
Run: blender -b --factory-startup -P tools/blender/landmarks/cq_panlong_interchange.py
"""
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cq_kit as K

K.reset()
k = K.kit_mats()
rng = random.Random(20261222)
concrete = k['concrete']; stone = k['stone']; steel = k['steel']; steel_d = k['steel_dark']; white = k['white']
road_hwy = K.pbr('CQ_RoadHwy', base='road_hwy.jpg', rough=0.86)
road_two = K.pbr('CQ_RoadTwo', base='road_two.jpg', rough=0.87)
road_art = K.pbr('CQ_RoadArt', base='road_arterial.jpg', rough=0.87)
edge_glow = K.emat('CQ_RoadEdgeGlow', (1.0, 0.58, 0.28), 1.3)
lamp_warm = K.emat('CQ_LampWarm', (1.0, 0.76, 0.42), 8.0)
lamp_cool = K.emat('CQ_LampCool', (0.90, 0.94, 1.0), 7.0)
head_lamp = K.emat('CQ_CarHead', (1.0, 0.90, 0.70), 5.0)
tail_lamp = K.emat('CQ_CarTail', (1.0, 0.06, 0.03), 4.0)
grass = K.pbr('CQ_InterGrass', base_color=(0.070, 0.105, 0.050), rough=0.95)
CAMPHOR = K.source(os.path.join(K.VEG, 'camphor.glb'), key='camphor')
GINKGO = K.source(os.path.join(K.VEG, 'ginkgo.glb'), key='ginkgo')
MAPLE = K.source(os.path.join(K.VEG, 'maple.glb'), key='maple')
TAXI = K.source(os.path.join(K.VEH, 'white-taxi-sedan.glb'), key='taxi')
SUV = K.source(os.path.join(K.VEH, 'white-crossover-suv.glb'), key='suv')
SEDAN = K.source(os.path.join(K.VEH, 'blue-sedan-car.glb'), key='sedan')
BUS = K.source(os.path.join(K.VEH, 'blue-city-bus.glb'), key='bus')
VAN = K.source(os.path.join(K.VEH, 'white-delivery-van.glb'), key='van')
RAMP_PTS = {}


def ramp(name, ctrl, width, tex, lane_v=24.0, thickness=1.15, parapet=0.92, light_step=21.0, pier_step=15.5):
    pts = K.catmull(ctrl, step=3.0)
    K.road_deck(name, pts, width, k, tex, thickness=thickness, lane_v=lane_v, parapet=parapet, parapet_w=0.32,
                concrete=concrete, bottom=True, rail=steel)
    # continuous amber edge-light lines on both parapets (night)
    for sgn in (-1, 1):
        K.sweep_strip(name + '_edge%d' % sgn, pts, [(sgn * (width / 2 + 0.17), parapet + 0.05), (sgn * (width / 2 + 0.27), parapet + 0.05)], edge_glow, u_coords=[0, 1], v_scale=0.2)
    L = K.arc_lengths(pts)
    RAMP_PTS[name] = (pts, L)
    # piers + cap beams
    s = pier_step * 0.55
    while s < L[-1] - 3.0:
        j = 0
        while j < len(L) - 2 and L[j + 1] < s:
            j += 1
        t = (s - L[j]) / max(1e-6, L[j + 1] - L[j])
        p = pts[j].lerp(pts[j + 1], t)
        d = pts[j + 1] - pts[j]; d.z = 0
        if d.length < 1e-6:
            s += pier_step; continue
        d.normalize(); nr = Vector((d.y, -d.x, 0))
        top = p.z - thickness - 0.55
        if top > 1.0:
            K.cyl(name + '_pier%d' % int(s), (p.x, p.y, 0.25), (p.x, p.y, top - 0.35), 1.02, 1.02, concrete, sides=10, uvm=0.25)
            K.box(name + '_pierFoot%d' % int(s), p.x, p.y, 0.3, 2.8, 2.8, 0.6, concrete, uvm=0.3)
            c0 = p - nr * (width * 0.30); c1 = p + nr * (width * 0.30)
            K.cyl(name + '_cap%d' % int(s), (c0.x, c0.y, top), (c1.x, c1.y, top), 0.62, 0.62, concrete, sides=10, uvm=0.25)
        s += pier_step
    # lamp posts on both parapets alternating (both sides, staggered)
    for sgn, off in [(-1, 0.0), (1, 0.5)]:
        ss = light_step * (0.45 + off)
        while ss < L[-1] - 1.0:
            j = 0
            while j < len(L) - 2 and L[j + 1] < ss:
                j += 1
            t = (ss - L[j]) / max(1e-6, L[j + 1] - L[j])
            p = pts[j].lerp(pts[j + 1], t)
            d = pts[j + 1] - pts[j]; d.z = 0
            if d.length < 1e-6:
                ss += light_step; continue
            d.normalize(); nr = Vector((d.y, -d.x, 0))
            pos = p + nr * (sgn * (width / 2 + 0.34))
            K.lamp_post(name + '_lamp%d_%d' % (sgn, int(ss)), pos.x, pos.y, p.z + parapet * 0.9, 5.8, k,
                        mat_glow=lamp_warm if (sgn > 0) else lamp_cool, arm=1.25, dirx=(-1 if sgn > 0 else 1))
            ss += light_step
    return pts


# =========================================================================== 1. ground plane + ground arterials
K.box('TerrainBase', 0, 0, -0.10, 176.0, 176.0, 0.20, grass, uvm=0.03)
# ground mainline along X at y=+62, along X at y=-44, and along Y at x=-70
K.road_deck('GroundBack', [(-88, 62, 0.10), (88, 62, 0.10)], 16.0, k, road_art, thickness=0.30, lane_v=24.0, parapet=0.0,
            concrete=concrete, bottom=False, barrier=False)
K.road_deck('GroundFront', [(-88, -44, 0.10), (88, -44, 0.10)], 13.0, k, road_art, thickness=0.30, lane_v=24.0, parapet=0.0,
            concrete=concrete, bottom=False, barrier=False)
K.road_deck('GroundLeft', [(-70, -86, 0.10), (-70, 86, 0.10)], 12.0, k, road_art, thickness=0.30, lane_v=24.0, parapet=0.0,
            concrete=concrete, bottom=False, barrier=False)
# curbs + warm ground lamps on the back arterial
for sy in (54.2, 69.8):
    K.box('GroundBackCurb%d' % int(sy * 10), 0, sy, 0.22, 176.0, 0.35, 0.30, stone, uvm=0.4)
for i in range(8):
    x = -80 + i * 23.0
    K.lamp_post('GndLampB%d' % i, x, 70.8, 0.12, 8.2, k, mat_glow=lamp_warm, arm=1.4, dirx=-1)
    K.lamp_post('GndLampF%d' % i, x, -50.6, 0.12, 8.2, k, mat_glow=lamp_warm, arm=1.4, dirx=1)
# zebra-ish stop bars on ground roads
for x in (-6, 0, 6):
    K.box('LaneMark%d' % x, x, 62, 0.13, 0.45, 2.2, 0.01, white, uvm=1)

# =========================================================================== 2. six elevated ramps (levels 1-4, z 4 .. 29.6)

def circle_ctrl(cx, cy, r, a0, a1, z0, z1):
    n = 12
    out = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        rr = r * (1 - 0.10 * i / n)
        out.append((cx + rr * math.cos(a), cy + rr * math.sin(a), z0 + (z1 - z0) * i / n))
    return out


# R1 loop A: left, big climbing loop (z 4.4 -> 15.2), entry from front-left, exit to the right/back
loopA = [(8, -44, 3.6), (-8, -40, 4.2), (-26, -34, 4.8)] + circle_ctrl(-34, -12, 24.5, -72, 286, 5.4, 14.8) + [(-2, 14, 15.4), (14, 24, 15.9)]
ramp('LoopA', loopA, 10.5, road_two, lane_v=22.0)
# R2 loop B: right-back climbing loop (z 8 -> 19.5)
loopB = [(-6, 36, 6.4), (12, 37, 7.2), (26, 37.5, 7.8)] + circle_ctrl(36, 18, 19.5, 100, 458, 8.2, 18.6) + [(52, 30, 19.2), (64, 24, 19.8)]
ramp('LoopB', loopB, 9.5, road_two, lane_v=22.0)
# R3 S-sweep crossing the middle at level 3 (z 8.4 -> 21.5)
sweepA = [(-88, 26, 8.4), (-66, 24, 9.6), (-46, 14, 11.4), (-26, 2, 13.6), (-4, -8, 16.4), (20, -10, 18.6), (44, 0, 20.1), (64, 16, 20.6), (88, 28, 20.2)]
ramp('SweepA', sweepA, 13.0, road_hwy, lane_v=24.0)
# R4 diagonal express at level 4 (z 16 -> 28.6)
diag = [(-88, -56, 15.6), (-64, -46, 17.8), (-42, -34, 20.2), (-18, -18, 22.6), (8, 0, 24.4), (32, 20, 25.6), (56, 38, 25.3), (88, 54, 24.4)]
ramp('Diag', diag, 14.5, road_hwy, lane_v=24.0)
# R5 front arc along the river side (z 5.6 -> 9.4)
front_arc = [(-88, -66, 6.0), (-62, -74, 7.4), (-32, -72, 8.6), (0, -68, 9.2), (32, -72, 8.8), (62, -74, 7.6), (88, -66, 6.2)]
ramp('FrontArc', front_arc, 10.0, road_two, lane_v=22.0, parapet=0.88)
# R6 connector between the loops, level ~3.5
conn = [(-20, 6, 14.0), (-8, 14, 14.8), (8, 18, 15.8), (26, 18, 16.6), (42, 22, 17.6), (52, 30, 19.0)]
ramp('Connector', conn, 9.0, road_two, lane_v=22.0)

# =========================================================================== 3. green guide gantries + roadside sign
K.pbr('CQ_SignGreen', base='sign_hjw_1.png', rough=0.5)
# Gantry A over the back ground arterial, facing the camera (-Y)
for px in (-44.0, -12.0):
    K.box('GantryA_Post_%d' % int(px), px, 61.5, 5.9, 0.62, 0.62, 11.8, steel, uvm=0.4)
    K.box('GantryA_Foot_%d' % int(px), px, 61.5, 0.45, 1.5, 1.5, 0.9, concrete, uvm=0.4)
K.box('GantryA_Beam', -28.0, 61.5, 11.2, 33.4, 0.55, 0.62, steel, uvm=0.4)
K.box('GantryA_Beam2', -28.0, 61.5, 10.6, 33.4, 0.36, 0.36, steel, uvm=0.4)
K.sign_quad('GantryA_Sign', 'sign_hjw_1.png', -28.0, 8.9, 61.12, 15.6, 7.6, strength=1.15)
# Gantry B over the front ground arterial, facing -Y (closer to camera)
for px in (46.0, 76.0):
    K.box('GantryB_Post_%d' % int(px), px, -43.6, 5.7, 0.60, 0.60, 11.4, steel, uvm=0.4)
    K.box('GantryB_Foot_%d' % int(px), px, -43.6, 0.42, 1.4, 1.4, 0.85, concrete, uvm=0.4)
K.box('GantryB_Beam', 61.0, -43.6, 10.8, 32.0, 0.55, 0.62, steel, uvm=0.4)
K.sign_quad('GantryB_Sign', 'sign_hjw_2.png', 61.0, 8.6, -43.95, 15.4, 7.5, strength=1.15)
# roadside sign sign_hjw_3 on two posts at the right-front corner
for sx in (-3.6, 3.6):
    K.box('SideSignPost%d' % int(sx * 10), 66.0 + sx, -61.0, 2.7, 0.22, 0.22, 5.4, steel_d, uvm=0.5)
K.sign_quad('SideSign', 'sign_hjw_3.png', 66.0, 4.4, -61.15, 9.6, 4.8, strength=1.1)

# =========================================================================== 4. landscaping: trees + green beds
K.box('GreenBedA', -62.0, -60.0, 0.22, 24.0, 14.0, 0.40, grass, uvm=0.15)
K.box('GreenBedB', 58.0, 58.0, 0.22, 26.0, 12.0, 0.40, grass, uvm=0.15)
K.box('GreenBedC', -64.0, 36.0, 0.22, 12.0, 20.0, 0.40, grass, uvm=0.15)
trees = [(-74, -72, 0.85, CAMPHOR), (-62, -68, 0.70, GINKGO), (-52, -64, 0.80, CAMPHOR), (64, -64, 0.80, MAPLE),
         (76, -58, 0.72, CAMPHOR), (68, 60, 0.86, GINKGO), (58, 64, 0.74, CAMPHOR), (50, 54, 0.62, MAPLE),
         (-68, 42, 0.78, CAMPHOR), (-60, 30, 0.66, GINKGO), (-76, 75, 0.84, CAMPHOR), (-20, -58, 0.62, GINKGO),
         (18, 50, 0.68, CAMPHOR), (40, 52, 0.60, MAPLE)]
for i, (x, y, sc, src) in enumerate(trees):
    K.tree(src, x, y, 0.02, sc, 25 + i * 37, name='InterTree%d' % i)
# low shrub clusters under the loops
for i, (x, y) in enumerate([(-30, -28), (-36, -2), (-22, 6), (24, 8), (40, 8), (34, 34), (-12, 30), (6, 46), (-4, -50), (28, -52)]):
    for jj in range(3):
        cx = x + rng.uniform(-1.6, 1.6); cy = y + rng.uniform(-1.6, 1.6); rr0 = rng.uniform(0.7, 1.35)
        rings = []
        for kk in range(5):
            aa = math.pi * kk / 4
            rad = rr0 * math.sin(aa); dz = -rr0 * 0.72 * math.cos(aa)
            rings.append([(cx + rad * math.cos(2 * math.pi * q / 7), cy + rad * math.sin(2 * math.pi * q / 7), 0.3 + rr0 * 0.7 + dz) for q in range(7)])
        K.loft('InterBush%d_%d' % (i, jj), rings, K.pbr('CQ_BushGreen', base_color=(0.07, 0.16, 0.05), rough=0.9))

# =========================================================================== 5. light CC0 traffic (sedan/taxi/SUV/bus/van)

def car_on(ramp_name, frac, src, w, d, h, name, glow=True):
    pts, L = RAMP_PTS[ramp_name]
    s = L[-1] * frac
    j = 0
    while j < len(L) - 2 and L[j + 1] < s:
        j += 1
    t = (s - L[j]) / max(1e-6, L[j + 1] - L[j])
    p = pts[j].lerp(pts[j + 1], t)
    dvec = pts[j + 1] - pts[j]
    ang = math.degrees(math.atan2(dvec.x, -dvec.y)) if dvec.length > 1e-6 else 0
    K.place_mm(src, p.x, p.y, p.z + 0.03, width=w, depth=d, height=h, rz=ang, name=name)
    # headlights / taillights
    tx, ty = dvec.x, dvec.y
    tl = math.hypot(tx, ty) or 1.0
    tx /= tl; ty /= tl
    if glow:
        for sx in (-0.62, 0.62):
            K.box(name + '_hl%d' % int(sx * 10), p.x + tx * d * 0.49 - ty * sx, p.y + ty * d * 0.49 + tx * sx, p.z + 0.72, 0.34, 0.34, 0.18, head_lamp, uvm=1)
            K.box(name + '_tl%d' % int(sx * 10), p.x - tx * d * 0.49 - ty * sx, p.y - ty * d * 0.49 + tx * sx, p.z + 0.78, 0.34, 0.34, 0.16, tail_lamp, uvm=1)


def car_ground(x, y, rz, src, w, d, h, name, glow=True):
    K.place_mm(src, x, y, 0.14, width=w, depth=d, height=h, rz=rz, name=name)
    rad = math.radians(rz)
    fx, fy = math.sin(rad), -math.cos(rad)
    if glow:
        for sx in (-0.62, 0.62):
            px = x + fy * 0 + fx * d * 0.48 - fy * sx
            py = y + fy * d * 0.48 + fx * sx
            K.box(name + '_hl%d' % int(sx * 10), px, py, 0.82, 0.34, 0.34, 0.18, head_lamp, uvm=1)
            K.box(name + '_tl%d' % int(sx * 10), x - fx * d * 0.48 - fy * sx, y - fy * d * 0.48 + fx * sx, 0.88, 0.34, 0.34, 0.16, tail_lamp, uvm=1)


car_on('SweepA', 0.58, TAXI, 1.9, 4.6, 1.5, 'Car_TaxiSweep')
car_on('Diag', 0.42, SUV, 2.0, 4.8, 1.75, 'Car_SuvDiag')
car_on('LoopA', 0.42, SEDAN, 1.9, 4.7, 1.48, 'Car_SedanLoopA')
car_on('LoopB', 0.55, TAXI, 1.9, 4.6, 1.5, 'Car_TaxiLoopB')
car_on('FrontArc', 0.52, VAN, 2.1, 5.6, 2.3, 'Car_VanFront')
car_on('Connector', 0.50, SUV, 2.0, 4.8, 1.75, 'Car_SuvConn')
car_ground(14, 66, 90, TAXI, 1.9, 4.6, 1.5, 'Car_TaxiGroundE')
car_ground(-28, 58.5, -90, SEDAN, 1.9, 4.7, 1.48, 'Car_SedanGroundW')
car_ground(48, 66, 90, BUS, 2.6, 11.0, 3.2, 'Car_BusGround')
car_ground(-52, 58.5, -90, VAN, 2.1, 5.6, 2.3, 'Car_VanGround')
car_ground(-70, -20, 180, SUV, 2.0, 4.8, 1.75, 'Car_SuvLeftRoad')

# =========================================================================== 6. export
rec = K.finalize('cq_panlong_interchange', extra='Panlong / Huangjuewan interchange module: 6 elevated ramps (2 loops, S-sweep, diagonal express, front arc, connector) stacked up to 28.6 m + 3 ground arterials, piers, parapets, lamps, green gantries, trees, CC0 traffic')
