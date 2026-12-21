# -*- coding: utf-8 -*-
"""解放碑 / 观音桥商圈 (cq_jiefangbei) -- octagonal stone People's Liberation Monument (28 m, 4 lit clocks,
gold inscriptions) on a paved pedestrian plaza, ringed by mint.gg CC0 CBD towers and LED billboards.
Run: blender -b --factory-startup -P tools/blender/landmarks/cq_jiefangbei.py
"""
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cq_kit as K

K.reset()
k = K.kit_mats()
rng = random.Random(20261222)
stone = k['stone']; stone_w = k['stone_warm']; concrete = k['concrete']; gold = k['gold']
eave = K.emat('CQ_JfbGold', (1.0, 0.58, 0.20), 2.6)
clock_m = K.pbr('CQ_JfbClock', base='clock_face.png', rough=0.42, emit='clock_face.png', emit_strength=1.3)
plaque_m = K.pbr('CQ_JfbPlaque', base='jfb_inscription.png', rough=0.40, metal=0.25, emit='jfb_inscription.png', emit_strength=0.28)
orb = K.emat('CQ_JfbOrbWarm', (1.0, 0.70, 0.36), 6.0)
lamp_red = K.emat('CQ_JfbRedGlow', (1.0, 0.20, 0.06), 3.5)

# ---- sources -------------------------------------------------------------------------------
GLASS_OFF = K.source(os.path.join(K.CITY, 'glass-office-building.glb'), key='jf_glass', decimate=0.72, rename='GlassOffice')
MOD_OFF = K.source(os.path.join(K.CITY, 'modern-office-building.glb'), key='jf_modoff', decimate=0.72, rename='ModernOffice')
SKYSCR = K.source(os.path.join(K.MINT, 'modern-office-skyscraper.glb'), key='jf_sky', decimate=0.6, rename='OfficeSkyscraper')
HKT = K.source(os.path.join(K.CITY, 'hong-kong-apartment-tower.glb'), key='jf_hkt', decimate=0.72, rename='HKApartment')
MALL = K.source(os.path.join(K.ROOT, 'artifacts', 'ue', 'asset_research', 'bld', 'shopping-mall-building.glb'), key='jf_mall', decimate=0.72, rename='ShoppingMall')
PLANTER = K.source(os.path.join(K.MINT, 'concrete-cube-planter.glb'), key='jf_planter', decimate=0.32, rename='Planter')
BENCH = K.source(os.path.join(K.MINT, 'park-bench.glb'), key='jf_bench', decimate=0.30, rename='ParkBench')
CAMPHOR = K.source(os.path.join(K.VEG, 'camphor.glb'), key='camphor')
GINKGO = K.source(os.path.join(K.VEG, 'ginkgo.glb'), key='ginkgo')


def prism(name, r0, r1, z0, z1, mat, uvm=0.22, rot=math.pi / 8, n=8):
    a = [(r0 * math.cos(rot + 2 * math.pi * j / n), r0 * math.sin(rot + 2 * math.pi * j / n), z0) for j in range(n)]
    b = [(r1 * math.cos(rot + 2 * math.pi * j / n), r1 * math.sin(rot + 2 * math.pi * j / n), z1) for j in range(n)]
    return K.loft(name, [a, b], mat, cap_start=False, cap_end=True, u_repeat=1.0, v_coords=[0.0, (z1 - z0) * uvm], smooth=False,
                  closed_ring=True) if False else _prism(name, a, b, mat, uvm)


def _prism(name, a, b, mat, uvm):
    n = len(a)
    V = a + b
    faces = []; uvs = []
    seg = 0.0
    # side quads
    for j in range(n):
        j2 = (j + 1) % n
        faces.append((j, j2, n + j2, n + j))
        u0 = j / n * 4.0; u1 = (j + 1) / n * 4.0
        h = (b[0][2] - a[0][2]) * uvm
        uvs.append([(u0, 0), (u1, 0), (u1, h), (u0, h)])
    # top + bottom n-gon caps
    faces.append(tuple(n + j for j in range(n)))
    uvs.append([(math.cos(2 * math.pi * j / n) * 0.5 + 0.5, math.sin(2 * math.pi * j / n) * 0.5 + 0.5) for j in range(n)])
    faces.append(tuple(reversed(range(n))))
    uvs.append([(math.cos(2 * math.pi * j / n) * 0.5 + 0.5, math.sin(2 * math.pi * j / n) * 0.5 + 0.5) for j in reversed(range(n))])
    return K.add_mesh(name, V, faces, uvs, mat)


def flat_disc(name, r, z, mat, n=48):
    ring = [(r * math.cos(2 * math.pi * j / n), r * math.sin(2 * math.pi * j / n), z) for j in range(n)]
    return K.add_mesh(name, ring, [tuple(range(n))], [[(0.5 + 0.5 * math.cos(2 * math.pi * j / n), 0.5 + 0.5 * math.sin(2 * math.pi * j / n)) for j in range(n)]], mat)


def orb_lamp(x, y, z0, h=4.7, r=0.34):
    K.cyl('OrbPole_%d_%d' % (int(x), int(y)), (x, y, z0), (x, y, z0 + h), 0.11, 0.075, k['steel_dark'], sides=8)
    for (dx, dz, rr) in [(0, h + 0.30, r), (0.55, h - 0.25, r * 0.70), (-0.55, h - 0.25, r * 0.70), (0, h - 0.62, r * 0.72)]:
        cx, cz = x + dx, z0 + dz
        rings = []
        for kk in range(7):
            a = math.pi * kk / 6
            rad = rr * math.sin(a); dz2 = -rr * math.cos(a)
            rings.append([(cx + rad * math.cos(2 * math.pi * j / 8), y + rad * math.sin(2 * math.pi * j / 8), cz + dz2) for j in range(8)])
        K.loft('Orb_%d_%d_%d' % (int(x), int(y), int(dz * 10)), rings, orb)
    K.tube('OrbArm_%d_%d' % (int(x), int(y)), [(x, y, z0 + h - 0.25), (x + 0.55, y, z0 + h - 0.25)], 0.05, k['steel_dark'], sides=5)
    K.tube('OrbArm2_%d_%d' % (int(x), int(y)), [(x, y, z0 + h - 0.25), (x - 0.55, y, z0 + h - 0.25)], 0.05, k['steel_dark'], sides=5)


def bush(name, x, y, z, r=0.7, mat=None):
    mat = mat or K.pbr('CQ_BushGreen', base_color=(0.075, 0.17, 0.055), rough=0.9)
    rr = random.Random(int(x * 100 + y * 10))
    for i in range(4):
        cx = x + rr.uniform(-0.45, 0.45); cy = y + rr.uniform(-0.45, 0.45); rr0 = r * rr.uniform(0.55, 0.95)
        rings = []
        for kk in range(5):
            a = math.pi * kk / 4
            rad = rr0 * math.sin(a); dz = -rr0 * 0.72 * math.cos(a)
            rings.append([(cx + rad * math.cos(2 * math.pi * j / 7), cy + rad * math.sin(2 * math.pi * j / 7), z + rr0 * 0.7 + dz) for j in range(7)])
        K.loft(name + '_%d' % i, rings, mat, cap_start=False, cap_end=False, u_repeat=1.0)


# =========================================================================== 1. plaza ground
K.box('PlazaBase', 0, -2.0, 0.15, 96.0, 68.0, 0.30, stone, uvm=0.10)
# concentric paving bands around the monument
flat_disc('PlazaRingCentre', 7.6, 0.308, stone_w, 48)
flat_disc('PlazaRingMid', 11.2, 0.312, k['stone_mossy'], 48)
flat_disc('PlazaRingOuter', 15.0, 0.308, stone_w, 48)
flat_disc('PlazaRingIn', 8.4, 0.316, k['stone'], 48)
# radial paving strips (8 directions)
for i in range(8):
    a = i * math.pi / 4 + math.pi / 8
    K.box('PaveStrip%d' % i, math.cos(a) * 16.0, -2 + math.sin(a) * 16.0, 0.312, 0.55, 10.0, 0.018, stone_w, uvm=0.25, rotz=math.degrees(a) + 90)

# =========================================================================== 2. monument (0, 0)
# stepped octagonal base
prism('MonStep1', 6.4, 6.4, 0.30, 0.66, stone)
prism('MonStep2', 5.8, 5.8, 0.66, 1.02, stone)
prism('MonStep3', 5.2, 5.2, 1.02, 1.38, stone_w)
# pedestal
prism('MonPedestal', 3.55, 3.35, 1.38, 3.50, stone_w)
prism('MonPedCornice', 3.85, 3.85, 3.50, 3.80, stone)
prism('MonPedNeck', 3.05, 2.95, 3.80, 4.25, stone_w)
# shaft with gentle taper, built from rings to follow the taper
shaft_zs = [4.25, 6.0, 8.5, 11.0, 13.5, 16.0, 18.5, 21.0]
shaft_rs = [2.55, 2.46, 2.36, 2.27, 2.19, 2.11, 2.04, 1.98]
rot = math.pi / 8
for i in range(len(shaft_zs) - 1):
    prism('MonShaft%d' % i, shaft_rs[i], shaft_rs[i + 1], shaft_zs[i], shaft_zs[i + 1], stone_w, uvm=0.18)
# stone string courses
for i, (zz, rr) in enumerate([(6.0, 2.52), (8.5, 2.42), (11.0, 2.33), (13.5, 2.25), (16.0, 2.17), (18.5, 2.10), (21.0, 2.04)]):
    prism('MonBand%d' % i, rr + 0.07, rr + 0.07, zz - 0.09, zz + 0.09, stone)
# clock drum
prism('MonClockDrum', 2.34, 2.34, 21.10, 23.95, stone_w)
prism('MonClockCornice', 2.62, 2.62, 23.95, 24.28, stone)
prism('MonClockGlowBand', 2.66, 2.66, 24.08, 24.20, eave)
prism('MonAboveClock', 2.10, 1.90, 24.28, 25.15, stone_w)
prism('MonCrownBand', 2.30, 2.30, 25.05, 25.22, stone)
# gold octagonal dome + finial + flag
dome_zs = [25.22, 25.50, 25.85, 26.20, 26.55, 26.80]
dome_rs = [1.96, 1.86, 1.62, 1.30, 0.86, 0.42]
for i in range(len(dome_zs) - 1):
    prism('MonDome%d' % i, dome_rs[i], dome_rs[i + 1], dome_zs[i], dome_zs[i + 1], gold)
K.cyl('MonFinialStem', (0, 0, 26.80), (0, 0, 27.55), 0.16, 0.10, gold, sides=8)
rr = 0.30
rings = []
for kk in range(6):
    a = math.pi * kk / 5
    rad = rr * math.sin(a); dz = -rr * math.cos(a)
    rings.append([(rad * math.cos(2 * math.pi * j / 10), rad * math.sin(2 * math.pi * j / 10), 27.60 + dz) for j in range(10)])
K.loft('MonFinialBall', rings, gold)
K.cyl('MonFlagPole', (0, 0, 27.60), (0, 0, 29.10), 0.055, 0.035, k['steel_dark'], sides=6)
K.box('MonFlag', 0.50, 0.0, 28.72, 0.95, 0.04, 0.62, K.emat('CQ_FlagRed', (0.75, 0.03, 0.02), 0.35, 0.7), uvm=1)

# 4 clock faces on the cardinal flat sides of the octagon (flat face distance = r*cos(22.5deg))
face_r = 2.34 * math.cos(math.pi / 8) + 0.05
cz = 22.62; hw = 0.86
K.front_quad('ClockFrameF', -hw - 0.12, hw + 0.12, cz - hw - 0.12, cz + hw + 0.12, -face_r + 0.04, k['dark'])
K.front_quad('ClockFaceF', -hw, hw, cz - hw, cz + hw, -face_r - 0.01, clock_m)
K.back_quad('ClockFrameB', -hw - 0.12, hw + 0.12, cz - hw - 0.12, cz + hw + 0.12, face_r - 0.04, k['dark'])
K.back_quad('ClockFaceB', -hw, hw, cz - hw, cz + hw, face_r + 0.01, clock_m)
# left (-X) and right (+X)
K.quad('ClockFrameL', [(-face_r + 0.04, hw + 0.12, cz - hw - 0.12), (-face_r + 0.04, -hw - 0.12, cz - hw - 0.12), (-face_r + 0.04, -hw - 0.12, cz + hw + 0.12), (-face_r + 0.04, hw + 0.12, cz + hw + 0.12)], k['dark'])
K.quad('ClockFaceL', [(-face_r - 0.01, hw, cz - hw), (-face_r - 0.01, -hw, cz - hw), (-face_r - 0.01, -hw, cz + hw), (-face_r - 0.01, hw, cz + hw)], clock_m)
K.quad('ClockFrameR', [(face_r - 0.04, -hw - 0.12, cz - hw - 0.12), (face_r - 0.04, hw + 0.12, cz - hw - 0.12), (face_r - 0.04, hw + 0.12, cz + hw + 0.12), (face_r - 0.04, -hw - 0.12, cz + hw + 0.12)], k['dark'])
K.quad('ClockFaceR', [(face_r + 0.01, -hw, cz - hw), (face_r + 0.01, hw, cz - hw), (face_r + 0.01, hw, cz + hw), (face_r + 0.01, -hw, cz + hw)], clock_m)

# vertical gold inscription panels on the 4 cardinal sides (tilted to follow the tapering shaft: z 12.4 .. 20.4)
def shaft_face_y(z):
    # interpolate face distance = 0.9239 * r(z)
    for i in range(len(shaft_zs) - 1):
        if shaft_zs[i] <= z <= shaft_zs[i + 1]:
            t = (z - shaft_zs[i]) / (shaft_zs[i + 1] - shaft_zs[i])
            return 0.9239 * (shaft_rs[i] * (1 - t) + shaft_rs[i + 1] * t) + 0.07
    return 0.9239 * shaft_rs[-1] + 0.07


z0, z1 = 12.4, 20.6
w2 = 0.86
y0, y1 = shaft_face_y(z0), shaft_face_y(z1)
K.front_quad('InscrBackF', -w2 - 0.06, w2 + 0.06, z0 - 0.05, z1 + 0.05, y0 + 0.03, k['dark'])
K.quad('InscrF', [(-w2, -y1, z1), (w2, -y1, z1), (w2, -y0, z0), (-w2, -y0, z0)], plaque_m, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
K.quad('InscrB', [(w2, y1, z1), (-w2, y1, z1), (-w2, y0, z0), (w2, y0, z0)], plaque_m, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
K.quad('InscrL', [(-y1, -w2, z0), (-y1, w2, z0), (-y0, w2, z1), (-y0, -w2, z1)], plaque_m, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
K.quad('InscrR', [(y1, w2, z0), (y1, -w2, z0), (y0, -w2, z1), (y0, w2, z1)], plaque_m, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])

# base inscription tablets on the pedestal front/back + warm uplights
K.front_quad('BaseTabF', -1.35, 1.35, 1.80, 3.05, -3.40, plaque_m, u0=0.35, u1=0.65, v0=0.05, v1=0.95)
K.back_quad('BaseTabB', -1.35, 1.35, 1.80, 3.05, 3.40, plaque_m, u0=0.35, u1=0.65, v0=0.05, v1=0.95)
for i in range(8):
    a = math.pi / 8 + i * math.pi / 4
    x, y = 5.55 * math.cos(a), 5.55 * math.sin(a)
    K.box('MonUpLight%d' % i, x, y, 0.72, 0.42, 0.42, 0.16, eave, uvm=1)

# =========================================================================== 3. plaza furniture: lamp posts, planters, benches, trees
for i in range(8):
    a = i * math.pi / 4 + math.pi / 8
    x, y = 13.2 * math.cos(a), 13.2 * math.sin(a)
    orb_lamp(x, y, 0.31, h=4.5, r=0.33)

planters = [(-9.2, -7.2), (9.2, -7.2), (-9.5, 6.5), (9.5, 6.5)]
for i, (x, y) in enumerate(planters):
    K.place_mm(PLANTER, x, y, 0.31, width=2.3, depth=2.3, height=1.05, rz=45 * (i % 2), name='Planter%d' % i)
    for j, (dx, dy, rr) in enumerate([(0.0, 0.0, 0.85), (0.55, 0.25, 0.6), (-0.5, -0.2, 0.62), (-0.15, 0.5, 0.58)]):
        bush('PlanterBush%d_%d' % (i, j), x + dx, y + dy, 1.15, r=rr)
    # a few red flowers: tiny emissive-ish red spheres
    for j in range(5):
        rr2 = 0.10
        rings = []
        for kk in range(4):
            aa = math.pi * kk / 3
            rad = rr2 * math.sin(aa); dz = -rr2 * math.cos(aa)
            rings.append([(x + rr2 * (j - 2) * 0.3 + rad * math.cos(2 * math.pi * q / 6), y + 0.45 * math.sin(j * 1.7) + rad * math.sin(2 * math.pi * q / 6), 1.78 + dz) for q in range(6)])
        K.loft('Flower%d_%d' % (i, j), rings, K.emat('CQ_FlowerRed', (0.8, 0.06, 0.04), 0.25, 0.6))

for i, (x, y, rz) in enumerate([(-12.5, -11.5, 12), (12.5, -11.5, -12), (-16.0, 2.5, 90), (16.0, 2.5, -90)]):
    K.place_mm(BENCH, x, y, 0.31, width=2.4, depth=0.9, height=1.15, rz=rz, name='Bench%d' % i)
for i, (x, y, sc, src) in enumerate([(-22.0, -18.0, 0.68, CAMPHOR), (22.0, -18.0, 0.62, GINKGO), (-24.0, 10.0, 0.60, GINKGO), (24.0, 10.0, 0.66, CAMPHOR), (-17.0, -22.0, 0.54, GINKGO), (17.0, -22.0, 0.56, CAMPHOR)]):
    K.tree(src, x, y, 0.31, sc, 30 + i * 40, name='JfbTree%d' % i)

# =========================================================================== 4. surrounding mint.gg CC0 CBD buildings + LED screens
# left-front glass office (front y = +4.0)
GLASS_OFF_W, GLASS_OFF_H, GLASS_OFF_D = 24.0, 66.0, 22.0
K.place_mm(GLASS_OFF, -35.0, 4.0 + GLASS_OFF_D / 2, 0.30, width=GLASS_OFF_W, depth=GLASS_OFF_D, height=GLASS_OFF_H, name='GlassOffice')
K.window_grid('GlassOfficeWin', -44.2, -25.8, 3.6, 60.0, 3.94, 7, 14, rng, lit=0.40, wfrac=0.58, hfrac=0.50, warm_bias=0.4, dark_back=False)
# right-front modern office (front y = -2.0)
MOD_W, MOD_H, MOD_D = 28.0, 68.0, 26.0
K.place_mm(MOD_OFF, 36.0, -2.0 + MOD_D / 2, 0.30, width=MOD_W, depth=MOD_D, height=MOD_H, name='ModernOffice')
K.window_grid('ModernOfficeWin', 24.6, 47.4, 4.8, 62.0, -2.06, 8, 14, rng, lit=0.38, wfrac=0.58, hfrac=0.50, warm_bias=0.45, dark_back=False)
# rear-left slim skyscraper
K.place_mm(SKYSCR, -36.0, 24.0 + 8.0, 0.30, width=18.0, depth=18.0, height=78.0, name='RearTowerL')
K.window_grid('RearTowerLWin', -42.0, -30.0, 5.0, 58.0, 23.94, 5, 13, rng, lit=0.34, wfrac=0.56, hfrac=0.50, warm_bias=0.35, dark_back=False)
# rear-right HK apartment tower
K.place_mm(HKT, 37.0, 22.0 + 8.0, 0.30, width=18.0, depth=18.0, height=72.0, name='RearTowerR')
K.window_grid('RearTowerRWin', 31.0, 43.0, 5.0, 52.0, 21.94, 5, 12, rng, lit=0.36, wfrac=0.56, hfrac=0.50, warm_bias=0.55, dark_back=False)
# low mall at the back-left corner
K.place_mm(MALL, -30.0, 28.0, 0.30, width=34.0, depth=24.0, height=26.0, name='RearMall')

# LED billboards (framed, self-lit) on the two front tower facades
K.sign_quad('Billboard1', 'billboard_jfb_1.png', -34.0, 22.0, 3.86, 19.0, 9.5, strength=2.2)
K.sign_quad('Billboard2', 'billboard_jfb_2.png', 37.0, 26.0, -2.16, 19.0, 9.5, strength=2.2)
K.sign_quad('Billboard3', 'billboard_jfb_3.png', 41.0, 25.0, 21.86, 5.2, 13.8, strength=2.1)
# plaza entrance sign at the front edge
K.box('EntryPillarL', -5.6, -31.0, 1.55, 0.55, 0.55, 2.5, stone_w, uvm=0.5)
K.box('EntryPillarR', 5.6, -31.0, 1.55, 0.55, 0.55, 2.5, stone_w, uvm=0.5)
K.sign_quad('EntrySign', 'sign_jiefangbei.png', 0.0, 2.55, -31.05, 10.4, 2.6, strength=1.7, frame=True)
K.box('EntryBase', 0, -31.0, 0.55, 13.0, 0.8, 1.0, stone, uvm=0.35)
K.box('EntryGlow', 0, -31.42, 0.72, 12.4, 0.06, 0.10, eave, uvm=1)

# export
rec = K.finalize('cq_jiefangbei', extra="Jiefangbei: 28.5 m octagonal stone Liberation Monument with 4 lit clocks and gold inscriptions, paved plaza, mint.gg CC0 CBD towers + LED screens")
