# -*- coding: utf-8 -*-
"""来福士 / 朝天门 (cq_raffles) -- 4 sail-shaped glass towers + 2 shorter towers + Crystal skybridge
over a mint.gg CC0 shopping podium on the Chaotianmen waterfront.
Run: blender -b --factory-startup -P tools/blender/landmarks/cq_raffles.py
Coordinates: front (river) = -Y -> glTF +Z / UE +Y; bottom z=0; X/Y centred.
"""
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cq_kit as K

K.reset()
k = K.kit_mats()
rng = random.Random(20261222)

glass = K.pbr('CQ_RafflesCurtain', base='glass_base.jpg', rough=0.13, metal=0.50, emit='glass_emit.jpg', emit_strength=1.65)
white = k['white_gloss']
concrete = k['concrete']
stone = k['stone_warm']
warm = K.emat('CQ_RafflesWarm', (1.0, 0.56, 0.22), 2.8)
warm_soft = K.emat('CQ_RafflesWarmSoft', (1.0, 0.72, 0.42), 1.3)
cool = K.emat('CQ_RafflesCool', (0.72, 0.86, 1.0), 1.6)

# ---- sources -------------------------------------------------------------------------------
MALL = K.source(os.path.join(K.MINT, 'modern-shopping-mall.glb'), key='malls', decimate=0.72, rename='ModernMall')
MALL2 = K.source(os.path.join(K.ROOT, 'artifacts', 'ue', 'asset_research', 'bld', 'shopping-mall-building.glb'), key='mallb', decimate=0.72, rename='MallBlock')
BOAT = K.source(os.path.join(K.SCAN, 'P_Boat.glb'), key='boat')
CAMPHOR = K.source(os.path.join(K.VEG, 'camphor.glb'), key='camphor')
GINKGO = K.source(os.path.join(K.VEG, 'ginkgo.glb'), key='ginkgo')

# =========================================================================== 1. glass towers
def lens_ring(cx, cy, zf, H, ax0, by0, n=40, peak=3.0, u_scale=1.0):
    """Ring of a sail/lens tower at height fraction zf. Returns list of (x,y,z)."""
    ring = []
    for j in range(n):
        th = 2 * math.pi * j / n
        ct, st = math.cos(th), math.sin(th)
        ax = ax0 * (1 - 0.54 * zf)
        by = by0 * (1 - 0.46 * zf)
        px = math.copysign(abs(ct) ** 1.32, ct)
        py = st
        # sail crest: top rises toward the two pointed ends
        z = (H - peak) * zf + (zf ** 9) * peak * (0.35 + 0.65 * abs(ct) ** 1.6)
        # subtle twist / lean
        x = cx + 2.6 * math.sin(math.pi * zf) + ax * px * u_scale
        y = cy - 1.2 * math.sin(math.pi * zf) + by * py * (0.90 + 0.10 * abs(ct)) * u_scale
        ring.append((x, y, z))
    return ring


def ngon_cap(name, ring, mat, flip=False):
    V = list(ring)
    if flip:
        V = list(reversed(V))
    uv = [(0.5 + 0.5 * math.cos(2 * math.pi * i / len(V)), 0.5 + 0.5 * math.sin(2 * math.pi * i / len(V))) for i in range(len(V))]
    return K.add_mesh(name, V, [tuple(range(len(V)))], [uv], mat)


def tower(name, cx, cy, H, ax0, by0, n=40, rings=15, u_repeat=2.0, peak=3.0, bands=True, band_step=16.0):
    secs = []
    vc = []
    for s in range(rings + 1):
        zf = s / rings
        ring = lens_ring(cx, cy, zf, H, ax0, by0, n=n, peak=peak)
        secs.append(ring)
        vc.append(((H - peak) * zf + (zf ** 9) * peak * 0.8) / 36.0)
    K.loft(name + '_glass', secs, glass, u_repeat=u_repeat, v_coords=vc, smooth=True, cap_start=False, cap_end=False)
    # top cap + base cap
    ngon_cap(name + '_top', secs[-1], white)
    ngon_cap(name + '_bot', secs[0], concrete, flip=True)
    if bands:
        zb = 22.0
        while zb < H - 16:
            t = zb / (H - peak)
            r1 = lens_ring(cx, cy, t, H, ax0, by0, n=n, peak=peak, u_scale=1.016)
            r2 = lens_ring(cx, cy, t, H, ax0, by0, n=n, peak=peak, u_scale=1.016)
            # horizontal band = ring at z=zb and z=zb+1.0 (by adding dz carefully: scale in xy + z offset)
            r1 = [(p[0], p[1], p[2]) for p in r1]
            r2 = [(p[0], p[1], p[2] + 1.05) for p in r2]
            K.loft(name + '_band%d' % int(zb), [r1, r2], white, u_repeat=1.0, v_coords=[0.0, 0.08], smooth=True)
            zb += band_step
        # crown collar near the top
        for (zz, hh) in [(H - 15.0, 1.6), (H - 11.0, 0.8)]:
            t = zz / (H - peak)
            r1 = lens_ring(cx, cy, t, H, ax0, by0, n=n, peak=peak, u_scale=1.024)
            r2 = [(p[0], p[1], p[2] + hh) for p in r1]
            K.loft(name + '_crown%d' % int(zz), [r1, r2], white, u_repeat=1.0, v_coords=[0.0, 0.08], smooth=True)
    # vertical white fins along the two pointed tips (sail edges)
    for sgn in (-1, 1):
        pts = []
        for s in range(2, 15):
            t = s / 14.0
            ax = ax0 * (1 - 0.54 * t)
            pts.append((cx + 2.6 * math.sin(math.pi * t) + sgn * ax * 1.012, cy - 1.2 * math.sin(math.pi * t), (H - peak) * t + (t ** 9) * peak * 0.98))
        K.tube(name + '_fin%d' % sgn, pts, 0.46, white, sides=6)
    # warm vertical accent light strip on the front face (subtle, night)
    return secs


# four main sail towers along the waterfront + two shorter rear towers
tower('T1', -36.0, 2.0, 219.0, 12.4, 8.4)     # top ~222
tower('T2', -12.2, 1.0, 207.0, 12.6, 8.6)     # ~210
tower('T3', 12.2, 1.0, 215.0, 12.6, 8.6)      # ~218
tower('T4', 36.0, 2.0, 205.0, 12.4, 8.4)      # ~208
tower('T5', -23.0, 23.5, 160.0, 10.0, 7.2, n=36, rings=13, u_repeat=1.7, peak=2.5)
tower('T6', 23.0, 23.5, 166.0, 10.0, 7.2, n=36, rings=13, u_repeat=1.7, peak=2.5)

# =========================================================================== 2. Crystal skybridge (glass, 96 m, spanning all 4 main towers)
def capsule_ring(x, yc, zc, ry, rz, n=28, power=0.58):
    ring = []
    for j in range(n):
        th = 2 * math.pi * j / n
        ct, st = math.cos(th), math.sin(th)
        ring.append((x, yc + ry * math.copysign(abs(ct) ** power, ct), zc + rz * math.copysign(abs(st) ** power, st)))
    return ring


BR_X0, BR_X1 = -48.5, 48.5
BR_RY, BR_RZ = 6.7, 5.5
def bridge_zc(x):
    return 195.0 + 3.2 * math.cos(math.pi * x / (2 * 48.5))


def bridge_ring(x, scale=1.0):
    end_taper = 1.0 - 0.24 * (max(0.0, abs(x) - 34.0) / 14.5) ** 1.7
    return capsule_ring(x, 2.0, bridge_zc(x), BR_RY * scale * end_taper, BR_RZ * scale * end_taper, n=28)


br_secs = []
br_v = []
for i in range(29):
    x = BR_X0 + (BR_X1 - BR_X0) * i / 28
    br_secs.append(bridge_ring(x))
    br_v.append((x - BR_X0) / 22.0)
K.loft('SkybridgeGlass', br_secs, glass, u_repeat=2.0, v_coords=br_v, smooth=True)
ngon_cap('SkybridgeCapL', br_secs[0], glass, flip=True)
ngon_cap('SkybridgeCapR', br_secs[-1], glass)
# white ribs every 4.05 m
for i in range(25):
    x = BR_X0 + 0.7 + i * 4.0
    r1 = bridge_ring(x - 0.22, 1.03); r2 = bridge_ring(x + 0.22, 1.03)
    K.loft('SkyRib%d' % i, [r1, r2], white, u_repeat=1.0, v_coords=[0.0, 1.0], smooth=True)
# end rims
for x in (BR_X0, BR_X1):
    r1 = bridge_ring(x - (0.5 if x > 0 else -0.5), 1.035); r2 = bridge_ring(x + (0.5 if x > 0 else -0.5), 1.035)
    K.loft('SkyRim%d' % int(x), [r1, r2], white, u_repeat=1.0, v_coords=[0.0, 1.0], smooth=True)
# warm interior light strips along both sides + roof ridge + belly
for sgn in (-1, 1):
    K.tube('SkyGlowSide%d' % sgn, [(x, 2.0 + sgn * (BR_RY + 0.12), bridge_zc(x) - 0.4) for x in (-47.5 + i * 3.2 for i in range(30))], 0.20, warm, sides=6)
K.tube('SkyGlowTop', [(x, 2.0, bridge_zc(x) + BR_RZ + 0.12) for x in (-47.5 + i * 3.2 for i in range(30))], 0.22, warm_soft, sides=6)
K.tube('SkyGlowBelly', [(x, 2.0, bridge_zc(x) - BR_RZ - 0.10) for x in (-46.0 + i * 3.2 for i in range(29))], 0.20, warm, sides=6)

# =========================================================================== 3. podium (mint.gg CC0 malls) + plaza + quay
K.place_mm(MALL, 0.0, 4.0 + 40.0 / 2, 0.0, width=46.0, depth=40.0, height=24.0, name='PodiumCentre')
K.place_mm(MALL2, -27.5, -9.0 + 30.0 / 2, 0.0, width=49.0, depth=30.0, height=19.5, name='PodiumWest')
K.place_mm(MALL2, 27.5, -9.0 + 30.0 / 2, 0.0, width=49.0, depth=30.0, height=19.5, name='PodiumEast')
# base podium plinth so the malls sit on one continuous stone/concrete deck
K.box('PodiumBase', 0, -1.0, 1.0, 106.0, 46.0, 2.0, concrete, uvm=0.16)
K.box('PodiumBaseTrim', 0, -24.1, 2.05, 106.4, 0.5, 0.35, white, uvm=0.3)
# lit shop-window overlays on the two front malls + centre mall front
for (nm, xa, xb) in [('MallW', -51.0, -3.8), ('MallE', 3.8, 51.0)]:
    K.window_grid(nm, xa, xb, 5.2, 18.2, -24.12, 16, 3, rng, lit=0.62, wfrac=0.74, hfrac=0.52, warm_bias=0.78, dark_back=False)
K.window_grid('MallC', -18.0, 18.0, 9.0, 22.0, -16.15, 10, 3, rng, lit=0.5, wfrac=0.70, hfrac=0.50, warm_bias=0.75, dark_back=False)
# podium warm light bands (entrance canopy line, roof edge, mid band)
for (zz, yy, ww, mat) in [(4.4, -24.3, 102.0, warm), (9.55, -24.3, 102.0, warm_soft), (19.1, -24.3, 102.0, warm)]:
    K.box('PodiumBand%d' % int(zz * 10), 0, yy, zz, ww, 0.22, 0.24, mat, uvm=1)
# entrance canopies
for x in (-27.5, 27.5):
    K.box('Canopy_%d' % int(x), x, -25.6, 4.2, 14.0, 2.8, 0.30, white, uvm=0.3)
    K.box('CanopyGlow_%d' % int(x), x, -26.6, 3.95, 13.4, 0.16, 0.12, warm, uvm=1)
# signs
K.sign_quad('SignRaffles', 'sign_raffles.png', 0.0, 16.3, -24.42, 17.0, 4.25, strength=1.5)
K.sign_quad('SignChaotianmen', 'sign_chaotianmen.png', -34.0, 15.6, -24.42, 11.0, 3.65, strength=1.4)
K.sign_quad('SignRafflesVert', 'sign_raffles_vertical.png', 51.8, 10.4, -24.45, 2.7, 10.8, strength=1.6)

# plaza deck from y=-40 .. -24 (top z=0.9), quay wall, steps at centre
K.box('PlazaDeck', 0, -32.0, 0.45, 112.0, 16.0, 0.90, stone, uvm=0.22)
K.box('QuayWall', 0, -39.8, 0.3, 112.0, 0.8, 0.9, k['stone'], uvm=0.28)
for i in range(3):
    K.box('QuayStep%d' % i, -4.0, -40.2 - i * 0.36, 0.62 - i * 0.22, 10.0, 0.38, 0.24, stone, uvm=0.35)
# waterfront balustrade
K.box('PlazaRailTop', 0, -39.25, 2.0, 110.0, 0.16, 0.14, white, uvm=0.4)
K.box('PlazaRailMid', 0, -39.25, 1.55, 110.0, 0.08, 0.08, k['steel'], uvm=0.4)
for i in range(38):
    x = -54.0 + i * 2.92
    K.box('PlazaRailPost%d' % i, x, -39.25, 1.48, 0.10, 0.10, 1.15, white, uvm=0.5)
# lamp posts + trees + benches along the promenade
for i, x in enumerate([-48.0, -35.0, -22.0, -9.0, 9.0, 22.0, 35.0, 48.0]):
    K.lamp_post('RaffLamp%d' % i, x, -37.4, 0.9, 6.8, k, mat_glow=K.emat('CQ_LampWarm', (1.0, 0.76, 0.42), 8.0), arm=1.0, dirx=(1 if x < 0 else -1))
for i, (x, sc, src, rz) in enumerate([(-42.0, 0.62, CAMPHOR, 20), (-29.0, 0.50, GINKGO, 70), (-16.0, 0.58, CAMPHOR, 140), (16.0, 0.55, GINKGO, 30), (29.0, 0.62, CAMPHOR, 200), (42.0, 0.5, GINKGO, 110)]):
    K.tree(src, x, -34.8, 0.9, sc, rz, name='RaffTree%d' % i)
for i, x in enumerate([-20.0, -6.0, 8.0, 20.0]):
    K.box('RaffBenchSeat%d' % i, x, -36.6, 1.38, 2.2, 0.6, 0.14, k['wood'], uvm=0.7)
    K.box('RaffBenchBack%d' % i, x, -36.9, 1.78, 2.2, 0.12, 0.7, k['wood'], uvm=0.7)
    for sx in (-0.9, 0.9):
        K.box('RaffBenchLeg%d_%d' % (i, int(sx * 10)), x + sx, -36.6, 1.12, 0.12, 0.5, 0.42, k['steel_dark'], uvm=0.6)

# jetty + P_Boat (Megascans scanned wooden boat) on the river in front
K.box('Jetty', 0.0, -41.8, 0.52, 4.0, 7.6, 0.35, k['wood'], uvm=0.5)
for sx in (-1.6, 1.6):
    for sy in (-44.8, -41.8, -38.8):
        K.cyl('JettyPost_%d_%d' % (int(sx), int(sy)), (sx, sy, 0.0), (sx, sy, 1.1), 0.12, 0.10, k['wood'], sides=6)
K.place(BOAT, 11.5, -46.6, 0.02, 3.0, 3.0, 3.0, rz=90, name='RiverBoat')
# small warm lanterns on the jetty
for i in range(3):
    K.lantern_string('JettyLantern%d' % i, (-1.6, -44.6 + i * 2.4, 2.2), (1.6, -44.6 + i * 2.4, 2.2), 3, size=0.20, sag=0.25, rng=rng, mat=K.emat('CQ_LanternRed', (1.0, 0.07, 0.015), 2.4, 0.4))

# small rooftop crown lights on the towers (red aviation lights)
for (x, y, z) in [(-36, 2, 222.7), (-12.2, 1, 210.7), (12.2, 1, 218.7), (36, 2, 208.7), (-23, 23.5, 162.8), (23, 23.5, 168.8)]:
    K.cyl('AvLight_%d_%d' % (int(x), int(z)), (x, y, z - 1.2), (x, y, z), 0.16, 0.12, K.emat('CQ_AviationRed', (1.0, 0.05, 0.02), 6.0), sides=6)

# =========================================================================== 4. export
rec = K.finalize('cq_raffles', extra='Raffles City Chongqing: 4 sail glass towers + 2 rear towers + 96 m Crystal skybridge over mint.gg CC0 shopping podium; procedural curtain-wall PBR')
