# -*- coding: utf-8 -*-
# 大雁塔 xa_giant_pagoda.glb — 7-storey square brick pagoda (64.8 m, tapering, corbelled brick eaves, arched doors, gilded finial)
# + temple forecourt (stone podium, balustrades, stairs, steles, Tang lantern posts, stone lions/lanterns).
# Build: blender -b --factory-startup -P tools/blender/landmarks/xa_pagoda.py -- [norender]
import bpy, math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xa_common as C

SLUG = 'xa_giant_pagoda'
T0 = time.time()
C.reset()

# ---------------------------------------------------------------- materials
M_BRICK = C.pbr('XA_PagodaBrick', os.path.join(C.XA_TEX, 'brick_pagoda.jpg'), os.path.join(C.PH, 'brick_wall_13_nor.jpg'), rough=0.92, normal_strength=1.1)
M_TILE = C.pbr('XA_RoofTile', os.path.join(C.XA_TEX, 'roof_tiles_xian.jpg'), os.path.join(C.PH, 'roof_tiles_14_nor.jpg'), rough=0.58, normal_strength=1.0)
M_PAVE = C.pbr('XA_Paving', os.path.join(C.PH, 'brick_pavement_02_diff.jpg'), os.path.join(C.PH, 'brick_pavement_02_nor.jpg'), rough=0.86)
M_GRAN = C.pbr('XA_Granite', os.path.join(C.PH, 'granite_tile_diff.jpg'), os.path.join(C.PH, 'granite_tile_nor.jpg'), rough=0.8)
M_STONED = C.pbr('XA_StoneDark', os.path.join(C.PH, 'stone_wall_04_diff.jpg'), os.path.join(C.PH, 'stone_wall_04_nor.jpg'), rough=0.9)
M_WOOD = C.pbr('XA_DarkWood', os.path.join(C.PH, 'dark_wood_diff.jpg'), os.path.join(C.PH, 'dark_wood_nor.jpg'), rough=0.7)
M_RED = C.pbr('XA_RedLacquer', os.path.join(C.XA_TEX, 'wood_red_lacquer.jpg'), os.path.join(C.PH, 'dark_wood_nor.jpg'), rough=0.55)
M_TRIM = C.flat('XA_StoneTrim', (0.56, 0.52, 0.44), rough=0.8)
M_GOLD = C.flat('XA_Gold', (0.86, 0.63, 0.23), rough=0.28, metallic=1.0)
M_DARK = C.flat('XA_NicheDark', (0.03, 0.025, 0.02), rough=0.95)
M_GLOW = C.glow('XA_LanternGlow', (1.0, 0.55, 0.20), strength=6.0)
M_NGLOW = C.glow('XA_NicheGlow', (1.0, 0.60, 0.30), strength=1.3, base=(0.16, 0.08, 0.035))
M_BOARD = C.flat('XA_BoardDark', (0.045, 0.035, 0.03), rough=0.55)
M_PLQ = C.pbr('XA_Plaque', os.path.join(C.XA_TEX, 'plaque_dayanta.jpg'), rough=0.45)
M_STELE_A = C.pbr('XA_SteleDayanta', os.path.join(C.XA_TEX, 'stele_dayanta.jpg'), rough=0.82)
M_STELE_B = C.pbr('XA_SteleCiensi', os.path.join(C.XA_TEX, 'stele_ciensi.jpg'), rough=0.82)
M_TASSEL = C.flat('XA_TasselRed', (0.55, 0.06, 0.04), rough=0.8)


def build_wall_side(name, w, z, body_h, t, aw, aspring, rz, uv_off=(0, 0), M=M_BRICK):
    """One tier wall (outer face at local y=-w/2) with central arched tunnel, rotated rz about Z."""
    r = aw / 2.0
    short = abs(rz) < 0.1
    xa = -(w / 2 - t) if short else -w / 2
    xb = (w / 2 - t) if short else w / 2
    ob = C.wall_arch(name, xa, xb, z, z + body_h, -w / 2, -w / 2 + t, [(0.0, aw, z + aspring)], M, uv=1 / 2.7, uv_off=uv_off, seg=12)
    C.rot_obj_about(ob, rz)
    return ob


def arch_band(name, cx, zs, r, z0, band, mat, y=-1.0, depth=0.24, N=12, rotz=0.0):
    """Protruding stone archivolt + jambs on a wall face at local y (facing -Y), rotated rotz."""
    verts, faces, uvs = [], [], []
    def P(x, z): verts.append((x, y - depth / 2, z)); return len(verts) - 1
    # arch band: angles pi..0
    for k in range(N):
        a0 = math.pi - math.pi * k / N; a1 = math.pi - math.pi * (k + 1) / N
        def pt(a, rr): return (cx + rr * math.cos(a), zs + rr * math.sin(a))
        i00 = P(*pt(a0, r)); i01 = P(*pt(a1, r)); o01 = P(*pt(a1, r + band)); o00 = P(*pt(a0, r + band))
        faces.append((i00, i01, o01, o00))
        uvs.append([(pt(a0, r)[0] * 0.8, pt(a0, r)[1] * 0.8), (pt(a1, r)[0] * 0.8, pt(a1, r)[1] * 0.8), (pt(a1, r + band)[0] * 0.8, pt(a1, r + band)[1] * 0.8), (pt(a0, r + band)[0] * 0.8, pt(a0, r + band)[1] * 0.8)])
    ob = C.new_obj(name + '_arc', verts, faces, uvs, mat)
    if rotz: C.rot_obj_about(ob, rotz)
    # jambs (protruding boxes) + keystone
    for sgn in (-1, 1):
        j = C.box(name + '_jamb', sgn * (r + band / 2), 0, 0, band, depth, zs - z0, mat, uv=0.8, uv_off=(0.3, 0.1))
        for v in j.data.vertices:
            v.co.y += y; v.co.z += z0 + (zs - z0) / 2
        j.data.update()
        if rotz: C.rot_obj_about(j, rotz)
    key = C.box(name + '_key', 0, 0, 0, 1.05, depth + 0.10, 0.62, mat, uv=0.8)
    for v in key.data.vertices:
        v.co.y += y; v.co.z += zs + r + band * 0.30
    key.data.update()
    if rotz: C.rot_obj_about(key, rotz)
    return ob, key


def build_tier(i, z, w, body_h, eave_h, proj, t, aw, aspring):
    r = aw / 2.0
    for s, rz in enumerate([0.0, math.pi, -math.pi / 2, math.pi / 2]):
        build_wall_side('t%d_wall%d' % (i, s), w, z, body_h, t, aw, aspring, rz, uv_off=(0.13 * s, 0.09 * i))
        # stone archivolt on outer face
        y = -(w / 2) - 0.05
        arch_band('t%d_band%d' % (i, s), 0, z + aspring, r, z, 0.44 if i < 3 else 0.34, M_TRIM, y=y, depth=0.26, rotz=rz)
    # corner pilasters (brick, slightly proud on both faces)
    for sx in (-1, 1):
        for sy in (-1, 1):
            C.box('t%d_pil' % i, sx * (w / 2 - 0.10), sy * (w / 2 - 0.10), z + body_h / 2, 0.74, 0.74, body_h, M_BRICK, uv=1 / 2.7, uv_off=(sx * 0.2, sy * 0.13))
    # dark interior + warm inner glow panels behind the doors
    iw = w - 2 * t - 0.25
    C.box('t%d_inner' % i, 0, 0, z + body_h / 2, iw, iw, body_h - 0.03, M_DARK, uv=0.5)
    for s, rz in enumerate([0.0, math.pi, -math.pi / 2, math.pi / 2]):
        gp = C.text_plane('t%d_glow%d' % (i, s), '', min(aw * 0.78, 2.6), min(aspring + r * 0.55, body_h * 0.7), (0, -(w / 2 - t - 0.16), z + (aspring + r) * 0.46), M_NGLOW)
        C.rot_obj_about(gp, rz)
    # corbelled brick eaves (4 stepped rings)
    for k in range(4):
        outer = w / 2 + proj * (k + 1) / 4.0
        inner = w / 2 - 0.30
        za = z + body_h + eave_h * k / 4.0; zb = za + eave_h / 4.0
        for sgn in (-1, 1):
            C.box('t%d_ringY%d%d' % (i, k, sgn), 0, sgn * (outer + inner) / 2, (za + zb) / 2, 2 * outer, outer - inner, zb - za, M_BRICK, uv=1 / 2.0, uv_off=(0.21 * k, 0.17 * i))
            C.box('t%d_ringX%d%d' % (i, k, sgn), sgn * (outer + inner) / 2, 0, (za + zb) / 2, outer - inner, 2 * inner, zb - za, M_BRICK, uv=1 / 2.0, uv_off=(0.31 * k, 0.23 * i))
    # dark tile coping on top of the corbels + upturned corner tips
    zc = z + body_h + eave_h
    outer = w / 2 + proj + 0.12
    cap_in = w / 2 - 0.2
    for sgn in (-1, 1):
        C.box('t%d_capY%d' % (i, sgn), 0, sgn * (outer + cap_in) / 2, zc + 0.08, 2 * outer, outer - cap_in, 0.16, M_TILE, uv=0.6)
        C.box('t%d_capX%d' % (i, sgn), sgn * (outer + cap_in) / 2, 0, zc + 0.08, outer - cap_in, 2 * cap_in, 0.16, M_TILE, uv=0.6)
    for sx in (-1, 1):
        for sy in (-1, 1):
            C.box('t%d_tip' % i, sx * (outer - 0.28), sy * (outer - 0.28), zc + 0.28, 0.62, 0.62, 0.38, M_TILE, uv=0.6, rotz=math.pi / 4)
    return z + body_h + eave_h + 0.16


# ================================================================ build
# plaza ground
C.box('plaza', 0, -2, -0.15, 124, 104, 0.3, M_PAVE, uv=1 / 3.4)
# colour-border band around the pagoda court (granite strips)
for d, ln in [(30, 76), (46, 92)]:
    pass
# podium: two-tier stone platform + brick plinth
C.box('podium_low', 0, 0, 0.38, 43, 43, 0.76, M_GRAN, uv=1 / 2.2)
C.box('podium_step', 0, 0, 0.68, 40.5, 40.5, 0.30, M_TRIM, uv=0.4)
C.box('podium_up', 0, 0, 1.65, 38, 38, 1.95, M_GRAN, uv=1 / 2.2)
C.box('podium_cap', 0, 0, 2.68, 39.0, 39.0, 0.16, M_TRIM, uv=0.4)
C.box('plinth', 0, 0, 2.92, 28.2, 28.2, 0.48, M_BRICK, uv=1 / 2.0)

# stairs front (south, -Y) & back
def stairs(name, y_edge, out_dir, width, total_h, steps=13, run=0.46):
    for i in range(1, steps + 1):
        zi = total_h * i / steps
        y_front = y_edge + out_dir * run * i
        y_mid = (y_edge + y_front) / 2
        C.box(name + str(i), 0, y_mid, zi / 2, width, abs(run * i), zi, M_GRAN, uv=1 / 2.2)
    # side cheek walls (sloped stone stringers)
    for sx in (-1, 1):
        x = sx * (width / 2 + 0.28)
        C.box(name + '_cheek', x, y_edge + out_dir * (steps * run) / 2, total_h * 0.36, 0.56, steps * run + 0.5, total_h * 0.72, M_TRIM, uv=0.4)

stairs('stair_f', -19.0, -1, 12.0, 2.6)
stairs('stair_b', 19.0, 1, 9.0, 2.6)

# balustrade on podium top (z=2.68), square half 19.5, opening at front stairs (|x|<6.4) and back (|x|<4.9)
Z0 = 2.68
def post(x, y, h=1.12, w=0.24):
    C.box('bpost', x, y, Z0 + h / 2, w, w, h, M_TRIM, uv=0.6)
    C.box('bcap', x, y, Z0 + h + 0.09, w + 0.10, w + 0.10, 0.18, M_TRIM, uv=0.6)
    C.cyl('bcapg', x, y, Z0 + h + 0.18, Z0 + h + 0.36, w * 0.52, M_TRIM, seg=8, r_top=0.03)

half = 19.5
# front side segments
for seg in [(-half, -6.4), (6.4, half)]:
    xs = [seg[0]] + [seg[0] + k * 2.6 for k in range(1, int((seg[1] - seg[0]) / 2.6) + 1)]
    if abs(xs[-1] - seg[1]) > 0.3: xs.append(seg[1])
    for x in xs: post(x, -half)
    for a, b in zip(xs[:-1], xs[1:]):
        C.box('rail', (a + b) / 2, -half, Z0 + 0.93, b - a, 0.16, 0.15, M_TRIM, uv=0.6)
        C.box('rail2', (a + b) / 2, -half, Z0 + 0.50, b - a, 0.11, 0.11, M_TRIM, uv=0.6)
for y in [-half + k * 2.6 for k in range(1, 15)]:
    for sx in (-1, 1): post(sx * half, y)
for sx in (-1, 1):
    ys = [y for y in [-half + k * 2.6 for k in range(15)]]
    for a, b in zip(ys[:-1], ys[1:]):
        C.box('railX', sx * half, (a + b) / 2, Z0 + 0.93, 0.16, b - a, 0.15, M_TRIM, uv=0.6)
        C.box('railX2', sx * half, (a + b) / 2, Z0 + 0.50, 0.11, b - a, 0.11, M_TRIM, uv=0.6)
# back side
for seg in [(-half, -4.9), (4.9, half)]:
    xs = [seg[0], seg[1]]
    for x in xs: post(x, half)
    C.box('railB', (seg[0] + seg[1]) / 2, half, Z0 + 0.93, seg[1] - seg[0], 0.16, 0.15, M_TRIM, uv=0.6)
    C.box('railB2', (seg[0] + seg[1]) / 2, half, Z0 + 0.50, seg[1] - seg[0], 0.11, 0.11, M_TRIM, uv=0.6)

# pagoda tiers: (w, body_h, eave_h, proj, t, arch_w, spring_below)
TIERS = [
    (25.0, 9.4, 1.45, 1.28, 2.8, 4.8, 3.7),
    (22.4, 7.3, 1.35, 1.22, 2.5, 3.8, 3.1),
    (20.2, 6.6, 1.25, 1.16, 2.2, 3.4, 2.8),
    (18.2, 6.0, 1.20, 1.10, 2.0, 3.2, 2.6),
    (16.3, 5.5, 1.15, 1.05, 1.8, 3.0, 2.4),
    (14.5, 5.2, 1.10, 1.00, 1.6, 2.8, 2.2),
    (12.8, 5.1, 1.20, 1.05, 1.4, 2.6, 2.0),
]
z = 3.16
for i, (w, bh, eh, pr, t, aw, asp) in enumerate(TIERS, start=1):
    z = build_tier(i, z, w, bh, eh, pr, t, aw, asp)
Z_EAVE_TOP = z
print('eaves top z', round(z, 2), flush=True)

# top roof cap: tiled square pyramid frustum + gilded finial
w7 = TIERS[-1][0]; proj7 = TIERS[-1][3]
half_top = w7 / 2 + proj7 - 0.30
C.frustum('top_roof', 0, 0, Z_EAVE_TOP - 0.05, half_top, Z_EAVE_TOP + 1.95, 1.05, M_TILE, uv=0.55, cap_top=True)
C.box('top_roof_band', 0, 0, Z_EAVE_TOP + 0.02, 2 * half_top + 0.30, 2 * half_top + 0.30, 0.22, M_TILE, uv=0.6)
C.cyl('finial_base', 0, 0, Z_EAVE_TOP + 1.90, Z_EAVE_TOP + 2.45, 1.45, M_TILE, seg=16, r_top=1.15, uv=0.4)
C.cyl('finial_ring', 0, 0, Z_EAVE_TOP + 2.45, Z_EAVE_TOP + 2.65, 1.25, M_GOLD, seg=16, uv=0.4)
fin = C.place_asset(os.path.join(C.KIT, 'ARCH_Pagoda_Finial.glb'), loc=(0, 0, Z_EAVE_TOP + 2.60), fit_h=5.0, name='finial')

# ---- plaque "大雁塔" on tier-1 front, above the arch ----
plq_y = -TIERS[0][0] / 2 - 0.34; plq_z = 3.16 + 9.4 - 1.55
C.box('plaque_board', 0, plq_y, plq_z, 3.5, 0.22, 1.42, M_BOARD, uv=0.6)
for dz in (-0.66, 0.66):
    C.box('plaque_frame_h', 0, plq_y - 0.10, plq_z + dz, 3.72, 0.10, 0.11, M_GOLD, uv=0.5)
for dx in (-1.78, 1.78):
    C.box('plaque_frame_v', dx, plq_y - 0.10, plq_z, 0.11, 0.10, 1.42, M_GOLD, uv=0.5)
C.text_plane('plaque_text', '', 3.2, 1.22, (0, plq_y - 0.115, plq_z), M_PLQ)

# ---- forecourt furniture ----
# steles: (x, material, title)
for sx, mat in [(-13.6, M_STELE_B), (13.6, M_STELE_A)]:
    y = -34.5
    C.box('stele_base', sx, y, 0.42, 2.5, 1.05, 0.84, M_GRAN, uv=1 / 2.2)
    C.box('stele_base2', sx, y, 0.98, 2.1, 0.72, 0.28, M_TRIM, uv=0.5)
    C.box('stele_body', sx, y, 2.72, 1.72, 0.32, 3.10, M_STONED, uv=1 / 1.6)
    C.box('stele_cap', sx, y, 4.36, 2.0, 0.52, 0.30, M_TRIM, uv=0.5)
    C.box('stele_cap2', sx, y, 4.58, 1.4, 0.42, 0.16, M_TRIM, uv=0.5)
    C.text_plane('stele_face', '', 1.58, 2.92, (sx, y - 0.165, 2.72), mat)

# stone lions at stair foot
for sx in (-1, 1):
    C.place_asset(os.path.join(C.KIT, 'ARCH_StoneLion.glb'), loc=(sx * 8.2, -26.8, 0), fit_h=2.55, rotz=0.0 if sx > 0 else 0.0, name='lion')

# scanned stone lanterns flanking the stairs (Megascans P_StoneLantern via scanned assembly)
M_PSTONE = C.pbr('XA_ScanStoneLantern', os.path.join(C.ROOT, 'artifacts', 'm4_pool', 'xian_probe', 'tex', 'P_StoneLantern_0.jpg')) if False else None
for sx in (-1, 1):
    C.place_asset(os.path.join(C.SCANNED, 'P_StoneLantern.glb'), loc=(sx * 16.5, -24.2, 0), fit_h=2.35, name='stonelantern')


def tang_lamp(x, y, h=5.1, s=1.0):
    """Tang-style lamp post: stone plinth, red lacquer mast, gilded collars, crossarm with two glowing palace lanterns."""
    C.box('lamp_base', x, y, 0.30 * s, 1.25 * s, 1.25 * s, 0.60 * s, M_GRAN, uv=1 / 2.0)
    C.box('lamp_base2', x, y, 0.74 * s, 0.86 * s, 0.86 * s, 0.30 * s, M_TRIM, uv=0.5)
    C.cyl('lamp_pole', x, y, 0.88 * s, h * s, 0.145 * s, M_RED, seg=10, r_top=0.10 * s, uv=0.6)
    C.cyl('lamp_collar1', x, y, 1.02 * s, 1.22 * s, 0.21 * s, M_GOLD, seg=10, uv=0.5)
    C.cyl('lamp_collar2', x, y, (h - 0.52) * s, (h - 0.30) * s, 0.20 * s, M_GOLD, seg=10, uv=0.5)
    C.cyl('lamp_fin', x, y, h * s, (h + 0.42) * s, 0.12 * s, M_GOLD, seg=8, r_top=0.015 * s, uv=0.5)
    # crossarm along X with upturned gold tips
    C.box('lamp_arm', x, y, (h - 0.20) * s, 2.3 * s, 0.13 * s, 0.14 * s, M_RED, uv=0.7)
    for sx in (-1, 1):
        C.box('lamp_tip', x + sx * 1.24 * s, y, (h - 0.13) * s, 0.24 * s, 0.18 * s, 0.22 * s, M_GOLD, uv=0.6)
        lx = x + sx * 0.86 * s
        C.cyl('lamp_hook', lx, y, (h - 0.72) * s, (h - 0.12) * s, 0.022 * s, M_GOLD, seg=6, uv=0.5)
        # palace lantern: gold caps + 8-sided warm glowing body + red tassel
        C.cyl('lant_top', lx, y, (h - 0.80) * s, (h - 0.66) * s, 0.34 * s, M_GOLD, seg=8, uv=0.5)
        C.cyl('lant_body', lx, y, (h - 1.52) * s, (h - 0.80) * s, 0.30 * s, M_GLOW, seg=8, r_top=0.35 * s, uv=0.4)
        C.cyl('lant_bot', lx, y, (h - 1.66) * s, (h - 1.52) * s, 0.32 * s, M_GOLD, seg=8, r_top=0.24 * s, uv=0.5)
        C.cyl('lant_tassel', lx, y, (h - 2.16) * s, (h - 1.66) * s, 0.055 * s, M_TASSEL, seg=6, r_top=0.03 * s, uv=0.6)
        # vertical frame ribs on the lantern
        for k in range(4):
            a = math.pi * 2 * k / 4 + math.pi / 4
            C.cyl('lant_rib', lx + 0.325 * s * math.cos(a), y + 0.325 * s * math.sin(a), (h - 1.52) * s, (h - 0.80) * s, 0.022 * s, M_RED, seg=5, uv=0.5)


LAMPS = [(-24, -34), (24, -34), (-40, -34), (40, -34), (-24, -45), (24, -45), (-40, -45), (40, -45),
         (-25, -12), (25, -12), (-25, 12), (25, 12), (-44, -8), (44, -8), (-25, 34), (25, 34)]
for (lx, ly) in LAMPS:
    tang_lamp(lx, ly)

# a pair of low stone bollards along the plaza front edge
for x in range(-54, 55, 9):
    C.cyl('bollard', x, -51.0, 0, 0.72, 0.22, M_TRIM, seg=8, r_top=0.17, uv=0.6)
    C.cyl('bollard_top', x, -51.0, 0.72, 0.86, 0.24, M_TRIM, seg=8, r_top=0.10, uv=0.6)

print('built in %.1fs' % (time.time() - T0), 'objects', len([o for o in bpy.context.scene.objects if o.type == 'MESH']), flush=True)

SOURCES = [
    'Poly Haven CC0 PBR: brick_wall_13 (tinted warm grey pagoda brick), roof_tiles_14 (dark green-grey tiles), granite_tile, brick_pavement_02, stone_wall_04, dark_wood',
    'ARCH_Pagoda_Finial.glb (project self-built arch kit): gilded finial spire',
    'ARCH_StoneLion.glb (project self-built arch kit): stone lions at the stair foot',
    'P_StoneLantern.glb (Megascans scan via public/models/scanned): scanned stone lanterns',
    'Generated: stele inscriptions (stele_dayanta/stele_ciensi via Pillow + KaiTi), plaque_dayanta; Tang lamp posts, pagoda tiers/corbels / balustrades / podium procedural with real PBR textures',
    'Reference photos: Wikimedia Commons Giant Wild Goose Pagoda.jpg & Dayan Big Wild Goose Pagoda (9911446125).jpg; Trip.com CDN photos (see docs/landmark_refs/xian/SOURCES.md)',
]
rec = C.finalize(SLUG, '大雁塔 · Giant Wild Goose Pagoda (7-storey square brick pagoda + forecourt)', SOURCES,
                 note='7 tiers 25.0->12.8 m square, 64.8 m incl. gilded finial; corbelled brick eaves, arched doors on four sides, stone archivolts; podium/balustrade/steles/Tang lanterns. Pagoda body procedural with Poly Haven scanned brick PBR (not a box); mint big-wild-goose-pagoda rejected after reference comparison (red timber balconies).')

if 'norender' in sys.argv:
    sys.exit(0)

# ---------------------------------------------------------------- previews
ctr = [0, 0, rec['bbox_m'][2] / 2]
def cam(x, y, z, tx, ty, tz, lens): return ((x, y, z), (tx, ty, tz), lens)
night_lights = []
# ground uplights (warm gold wash on the brick tower, like the real night illumination)
for sx in (-1, 1):
    night_lights.append(dict(type='SPOT', loc=(sx * 13.5, -24.0, 1.0), target=(sx * 2.2, 0.0, 45.0), energy=72000, color=(1.0, 0.72, 0.38), angle=31, blend=0.85, radius=0.6))
    night_lights.append(dict(type='SPOT', loc=(sx * 18.0, 3.0, 1.0), target=(sx * 2.0, 0.0, 40.0), energy=48000, color=(1.0, 0.72, 0.38), angle=31, blend=0.85, radius=0.6))
    night_lights.append(dict(type='SPOT', loc=(sx * 12.0, 24.0, 1.0), target=(sx * 1.0, 2.0, 44.0), energy=52000, color=(1.0, 0.74, 0.42), angle=31, blend=0.85, radius=0.6))
night_lights.append(dict(type='SPOT', loc=(0.0, -40.0, 1.2), target=(0.0, 0.0, 30.0), energy=24000, color=(1.0, 0.74, 0.44), angle=42, blend=0.9, radius=0.8))
for (lx, ly) in LAMPS:
    night_lights.append(dict(type='POINT', loc=(lx, ly, 3.4), energy=650, color=(1.0, 0.56, 0.24), radius=0.45))
cfg = {
    'day': dict(sun_energy=4.2, sun_rot=(46, 0, -34), sky=(0.52, 0.64, 0.84), sky_strength=1.55, exposure=0.15, samples=32, ground=(0.18, 0.17, 0.155),
                views=[('front', *cam(0, -92, 15, 0, 0, 30, 33)), ('f34', *cam(56, -64, 22, 0, 1, 29, 38))]),
    'night': dict(sun_energy=0.16, sun_rot=(55, 0, 150), sun_color=(0.6, 0.72, 1.0), sky=(0.012, 0.028, 0.07), sky_strength=0.55, exposure=1.15, samples=44,
                  ground=(0.05, 0.055, 0.07), lights=night_lights,
                  views=[('night', *cam(20, -82, 9, 0, 0, 30, 33))]),
}
C.render_previews(SLUG, cfg)
print('ALL DONE in %.0fs' % (time.time() - T0))
