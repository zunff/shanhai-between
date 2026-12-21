# -*- coding: utf-8 -*-
# 西安城墙 · 永宁门 xa_citywall.glb — 300 m grey-brick city wall (12 m high, 14 m thick, crenellations, bastions)
# + Yongning Gate complex: 72 m brick platform with 3 arched tunnels (walk-through), double-eave gate tower (grey-green glazed roofs,
# red columns), barbican (U-wall) with arrow tower, plaque "永宁门", red lanterns, stone lions, stairs, moat + bridge.
# Build: blender -b --factory-startup -P tools/blender/landmarks/xa_citywall.py -- [norender]
import bpy, math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xa_common as C

SLUG = 'xa_citywall'
T0 = time.time()
C.reset()

M_BRICK = C.pbr('XA_WallBrick', os.path.join(C.XA_TEX, 'brick_xian_grey.jpg'), os.path.join(C.PH, 'brick_wall_13_nor.jpg'), rough=0.93, normal_strength=1.15)
M_PAVE = C.pbr('XA_Paving', os.path.join(C.PH, 'brick_pavement_02_diff.jpg'), os.path.join(C.PH, 'brick_pavement_02_nor.jpg'), rough=0.86)
M_GRAN = C.pbr('XA_Granite', os.path.join(C.PH, 'granite_tile_diff.jpg'), os.path.join(C.PH, 'granite_tile_nor.jpg'), rough=0.8)
M_TRIM = C.flat('XA_StoneTrim', (0.55, 0.54, 0.50), rough=0.82)
M_TILE = C.pbr('XA_RoofTile', os.path.join(C.XA_TEX, 'roof_tiles_xian.jpg'), os.path.join(C.PH, 'roof_tiles_14_nor.jpg'), rough=0.6)
M_GOLD = C.flat('XA_Gold', (0.86, 0.63, 0.23), rough=0.28, metallic=1.0)
M_BOARD = C.flat('XA_BoardDark', (0.04, 0.035, 0.03), rough=0.55)
M_PLQ = C.pbr('XA_PlaqueYongningmen', os.path.join(C.XA_TEX, 'plaque_yongningmen.jpg'), rough=0.45)
M_WATER = C.flat('XA_MoatWater', (0.025, 0.06, 0.07), rough=0.06, metallic=0.0)
M_DARK = C.flat('XA_TunnelDark', (0.03, 0.028, 0.025), rough=0.95)
M_GLOW = C.glow('XA_WarmGlow', (1.0, 0.58, 0.26), strength=5.0)
M_PALACE = os.path.join(C.XA_TEX, 'palace_hall_xian.glb')
M_LION = os.path.join(C.KIT, 'ARCH_StoneLion.glb')
M_LANTERN = os.path.join(C.KIT, 'ARCH_Lantern_Red.glb')
M_LPOST = os.path.join(C.KIT, 'ARCH_LanternPost.glb')


def merlons(name, a0, a1, fixed, along, z_base, gaps=(), h=1.72, step=2.35, mw=1.62, thick=0.52, mat=M_BRICK, mat_cap=M_TILE):
    """Row of crenellations (merlons) along X (along='x', fixed = y) or along Y (along='y', fixed = x)."""
    span = a1 - a0
    n = max(1, int(round(span / step)))
    st = span / n
    for i in range(n):
        c = a0 + (i + 0.5) * st
        if any(g0 < c < g1 for g0, g1 in gaps): continue
        if along == 'x':
            C.box(name, c, fixed, z_base + h / 2, mw, thick, h, mat, uv=1 / 2.7, uv_off=(0.13 * i, 0.07))
            C.box(name + '_cap', c, fixed, z_base + h + 0.07, mw + 0.10, thick + 0.10, 0.15, mat_cap, uv=0.6)
        else:
            C.box(name, fixed, c, z_base + h / 2, thick, mw, h, mat, uv=1 / 2.7, uv_off=(0.13 * i, 0.07))
            C.box(name + '_cap', fixed, c, z_base + h + 0.07, thick + 0.10, mw + 0.10, 0.15, mat_cap, uv=0.6)


def parapet(name, x0, x1, y0, y1, z0, h=0.92, thick=0.44, mat=M_BRICK, cap=True):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    C.box(name, cx, cy, z0 + h / 2, x1 - x0, y1 - y0, h, mat, uv=1 / 2.7)
    if cap:
        C.box(name + '_cap', cx, cy, z0 + h + 0.06, (x1 - x0) + 0.10, (y1 - y0) + 0.10, 0.13, M_TRIM, uv=0.6)


def lantern(x, y, z_bottom, h=1.8, name='lant'):
    return C.place_asset(M_LANTERN, loc=(x, y, z_bottom), fit_h=h, name=name)


# ================================================================ ground, moat, bridge
C.box('ground', 0, -8, -0.15, 340, 150, 0.30, M_PAVE, uv=1 / 3.6)
# moat: z top 0.12, strip y in [-60,-48]
C.box('moat_water', 0, -54.0, 0.0, 324, 11.4, 0.24, M_WATER, uv=0.05)
for yy in (-47.9, -60.1):
    C.box('moat_curb', 0, yy, 0.36, 326, 1.0, 0.72, M_GRAN, uv=1 / 2.2)
    C.box('moat_cap', 0, yy, 0.78, 326, 1.2, 0.14, M_TRIM, uv=0.5)
# bridge in front of the barbican gate
C.box('bridge_deck', 0, -54.0, 0.30, 17.5, 14.4, 0.36, M_GRAN, uv=1 / 2.2)
for sx in (-1, 1):
    C.box('bridge_curb', sx * 8.35, -54.0, 0.60, 0.55, 14.4, 0.60, M_TRIM, uv=0.6)
    for yy in (-60.4, -54.0, -47.6):
        C.box('bridge_post', sx * 8.35, yy, 1.20, 0.42, 0.42, 1.0, M_TRIM, uv=0.6)
        C.box('bridge_postcap', sx * 8.35, yy, 1.80, 0.52, 0.52, 0.16, M_GRAN, uv=0.6)

# ================================================================ main wall (300 m)
C.box('wall_plinth', 0, 0, 0.90, 300, 15.6, 1.80, M_BRICK, uv=1 / 3.4)
C.box('wall_body', 0, 0, 5.50, 300, 14.0, 9.40, M_BRICK, uv=1 / 3.4)
C.box('wall_cornice', 0, 0, 10.72, 300, 14.7, 0.44, M_BRICK, uv=1 / 3.4)
C.box('wall_walk', 0, 0, 10.95, 300, 12.4, 0.14, M_PAVE, uv=1 / 2.6)   # top at 11.02
ZW = 11.02
# outer crenellations (skip the gate platform span)
merlons('cren_outer', -149.0, 149.0, -6.50, 'x', ZW, gaps=((-39, 39),))
# inner low parapet (女墙)
parapet('inner_parapet', -150, 150, 6.38, 6.88, ZW, h=0.98)
# drainage spouts along outer wall
for x in list(range(-138, -40, 18)) + list(range(48, 142, 18)):
    C.box('spout', x, -7.55, 10.45, 0.34, 1.25, 0.30, M_TRIM, uv=0.6)
    C.box('spout_tip', x, -8.22, 10.30, 0.40, 0.30, 0.50, M_TRIM, uv=0.6)

# 马面 / bastions protruding on the outer (south) side
for xc in (-124.0, -70.0, 70.0, 124.0):
    C.box('bastion_plinth', xc, -12.6, 0.85, 13.8, 12.4, 1.70, M_BRICK, uv=1 / 3.4)
    C.box('bastion', xc, -12.5, 5.80, 13.0, 11.0, 11.6, M_BRICK, uv=1 / 3.4)
    C.box('bastion_top', xc, -12.5, 11.66, 13.0, 11.0, 0.14, M_PAVE, uv=1 / 2.6)  # top 11.73
    merlons('bstn_cren_f', xc - 6.3, xc + 6.3, -17.72, 'x', 11.73, step=2.1, mw=1.55, thick=0.5)
    for sx in (-1, 1):
        merlons('bstn_cren_s', -17.4, -7.2, xc + sx * 6.22, 'y', 11.73, step=2.1, mw=1.55, thick=0.5)
    C.box('bstn_cornice', xc, -12.5, 11.42, 13.6, 11.6, 0.40, M_BRICK, uv=1 / 3.4)

# ================================================================ Yongning Gate platform (72 x 20 x 13 m, 3 tunnels)
PX, PY, PZ = 36.0, 10.0, 13.0
C.box('plat_plinth', 0, 0, 0.55, 74.0, 22.4, 1.10, M_BRICK, uv=1 / 3.4)
C.wall_arch('platform', -PX, PX, 0, PZ, -PY, PY, [(-19.0, 4.6, 5.2), (0.0, 6.6, 6.8), (19.0, 4.6, 5.2)], M_BRICK, uv=1 / 3.4, uv_off=(0.07, 0.11), seg=14)
# stone arch rings (voussoirs) on both faces of each tunnel
def arch_ring(name, cx, r, spring, y_face, band=0.55, depth=0.28, front=True, N=14):
    verts, faces, uvs = [], [], []
    def P(x, z, yy): verts.append((x, yy, z)); return len(verts) - 1
    y = y_face - (depth if front else -depth)
    for k in range(N):
        a0 = math.pi - math.pi * k / N; a1 = math.pi - math.pi * (k + 1) / N
        p = lambda a, rr: (cx + rr * math.cos(a), spring + rr * math.sin(a))
        i0 = P(*p(a0, r), y); i1 = P(*p(a1, r), y); o1 = P(*p(a1, r + band), y); o0 = P(*p(a0, r + band), y)
        faces.append((i0, i1, o1, o0) if front else (i0, o0, o1, i1))
        uvs.append([(0, 0), (1, 0), (1, 1), (0, 1)])
    ob = C.new_obj(name, verts, faces, uvs, M_TRIM)
    for sgn in (-1, 1):
        C.box(name + '_jamb', cx + sgn * (r + band / 2), y_face - (depth / 2 if front else -depth / 2), spring / 2, band, depth, spring, M_TRIM, uv=0.5)
    return ob

for cx, aw, sp in [(-19.0, 4.6, 5.2), (0.0, 6.6, 6.8), (19.0, 4.6, 5.2)]:
    arch_ring('ring_f', cx, aw / 2, sp, -PY, band=0.55, front=True)
    arch_ring('ring_b', cx, aw / 2, sp, PY, band=0.55, front=False)
# tunnel paving strips
for cx, w in [(-19.0, 4.6), (0.0, 6.6), (19.0, 4.6)]:
    C.box('tunnel_pave', cx, 0, 0.06, w, 20.2, 0.12, M_PAVE, uv=1 / 2.4)
# warm inner lamps in the central tunnel (night)
for yy in (-6.0, 0.0, 6.0):
    C.box('tunnel_lamp', 0, yy, 6.6, 0.34, 0.34, 0.42, M_GLOW, uv=0.5)
# platform cornice + top paving
C.box('plat_cornice_f', 0, -PY - 0.22, 12.86, 73.4, 0.62, 0.44, M_BRICK, uv=1 / 3.4)
C.box('plat_cornice_b', 0, PY + 0.22, 12.86, 73.4, 0.62, 0.44, M_BRICK, uv=1 / 3.4)
for sx in (-1, 1):
    C.box('plat_cornice_s', sx * (PX + 0.22), 0, 12.86, 0.62, 2 * PY + 1.0, 0.44, M_BRICK, uv=1 / 3.4)
C.box('plat_walk', 0, 0, 13.06, 72.2, 20.2, 0.12, M_PAVE, uv=1 / 2.6)
ZT = 13.12
# platform parapet with merlons (front & sides) and low back parapet
parapet('plat_par_front', -36.0, 36.0, -10.0, -9.56, ZT, h=0.92)
merlons('plat_cren_f', -35.4, 35.4, -9.78, 'x', ZT + 0.92, step=2.4, mw=1.6, thick=0.5, h=0.72)
for sx in (-1, 1):
    parapet('plat_par_s', sx * 35.78 - 0.22, sx * 35.78 + 0.22, -9.6, 9.6, ZT, h=0.92)
    merlons('plat_cren_s', -9.2, 9.2, sx * 35.78, 'y', ZT + 0.92, step=2.4, mw=1.6, thick=0.5, h=0.72)
parapet('plat_par_back', -36.0, 36.0, 9.56, 10.0, ZT, h=0.82)

# ---- gate tower (double-eave hall, recoloured mint.cc palace hall) on the platform
TOWER_H = 22.4
C.place_asset(M_PALACE, loc=(0.0, 1.0, ZT), stretch=(44.0 / 1.85, 21.5 / 1.89, TOWER_H / 1.14), name='gate_tower')

# plaque "永宁门" on platform front, above central arch
plq_y, plq_z = -10.14, 11.68
C.box('plaque_board', 0, plq_y, plq_z, 5.6, 0.30, 2.06, M_BOARD, uv=0.6)
for dz in (-0.97, 0.97):
    C.box('plaque_frame_h', 0, plq_y - 0.13, plq_z + dz, 5.9, 0.12, 0.14, M_GOLD, uv=0.5)
for dx in (-2.86, 2.86):
    C.box('plaque_frame_v', dx, plq_y - 0.13, plq_z, 0.14, 0.12, 2.06, M_GOLD, uv=0.5)
C.text_plane('plaque_text', '', 5.1, 1.78, (0, plq_y - 0.165, plq_z), M_PLQ)

# ================================================================ barbican (瓮城): U-wall in front of the platform, arrow tower on its south wall
BX, BY0, BY1, BH, BT = 32.0, -45.0, -10.0, 9.6, 5.5
# side walls
SY0, SY1 = BY0 + BT + 0.25, BY1 - 0.10
for sx in (-1, 1):
    xa, xb = (BX - BT, BX) if sx > 0 else (-BX, -BX + BT)
    xc = (xa + xb) / 2
    C.box('barb_side_plinth', xc, (SY0 + SY1) / 2, 0.50, BT + 0.8, SY1 - SY0, 1.0, M_BRICK, uv=1 / 3.4)
    C.box('barb_side', xc, (SY0 + SY1) / 2, 1.0 + (BH - 1.0) / 2, BT, SY1 - SY0, BH - 1.0, M_BRICK, uv=1 / 3.4)
    C.box('barb_side_cornice', xc, (SY0 + SY1) / 2, BH - 0.18, BT + 0.5, SY1 - SY0, 0.36, M_BRICK, uv=1 / 3.4)
    C.box('barb_side_walk', xc, (SY0 + SY1) / 2, BH + 0.02, BT - 0.6, SY1 - SY0 - 0.2, 0.12, M_PAVE, uv=1 / 2.6)
    merlons('barb_cren_s', BY0 + BT + 1.3, BY1 - 1.2, sx * (BX - 0.30), 'y', BH + 0.08, step=2.3, mw=1.55, thick=0.48)
    merlons('barb_cren_in', BY0 + BT + 1.3, BY1 - 1.2, sx * (BX - BT + 0.30), 'y', BH + 0.08, step=3.2, mw=1.2, thick=0.42, h=0.9)
# south wall with arched gate
C.box('barb_front_plinth', 0, BY0 + 0.25, 0.50, 2 * BX + 0.6, BT + 0.8, 1.0, M_BRICK, uv=1 / 3.4)
C.wall_arch('barb_front', -BX, BX, 0, BH, BY0, BY0 + BT, [(0.0, 5.8, 4.4)], M_BRICK, uv=1 / 3.4, uv_off=(0.15, 0.07), seg=14)
C.box('barb_front_cornice', 0, BY0 + BT / 2, BH - 0.18, 2 * BX + 0.9, BT + 0.5, 0.36, M_BRICK, uv=1 / 3.4)
C.box('barb_front_walk', 0, BY0 + BT / 2, BH + 0.02, 2 * BX - 0.3, BT - 0.6, 0.12, M_PAVE, uv=1 / 2.6)
merlons('barb_cren_front', -BX + 0.9, BX - 0.9, BY0 + 0.32, 'x', BH + 0.08, gaps=((-19.4, 19.4),), step=2.3, mw=1.55, thick=0.48)
arch_ring('barb_ring_f', 0.0, 2.9, 4.4, BY0, band=0.5, depth=0.26, front=True)
arch_ring('barb_ring_b', 0.0, 2.9, 4.4, BY0 + BT, band=0.5, depth=0.26, front=False)
C.box('barb_gate_pave', 0, BY0 + BT / 2, 0.05, 5.8, BT + 0.2, 0.10, M_PAVE, uv=1 / 2.4)

# arrow tower pedestal + tower on the barbican south wall
C.box('arrow_pedestal', 0, BY0 + 2.4, BH + 0.86, 37.0, 10.6, 1.64, M_BRICK, uv=1 / 3.4)
C.box('arrow_ped_cornice', 0, BY0 + 2.4, BH + 1.62, 38.0, 11.4, 0.30, M_BRICK, uv=1 / 3.4)
C.place_asset(M_PALACE, loc=(0.0, BY0 + 2.1, BH + 1.76), stretch=(35.0 / 1.85, 14.4 / 1.89, 16.2 / 1.14), name='arrow_tower')

# ================================================================ stairs up the wall (inner/north side, both flanks)
def wall_stairs(sx):
    """Stepped stair from inner ground (x=±58) up to wall top at x=±39, along X, width 4.4 m at y 7.3..11.7."""
    x_start, x_end = 58.0, 39.0
    N = 34; rise = ZW / N; run = (x_start - x_end) / N
    for i in range(1, N + 1):
        zi = i * rise
        x_out = x_start - (i - 1) * run  # outer (ground) edge of this step
        x_in = x_end
        cxx = (x_out + x_in) / 2
        C.box('stair_step', sx * cxx, 9.5, zi / 2, abs(x_out - x_in), 4.4, zi, M_GRAN, uv=1 / 2.2)
        # stepped brick cheek wall on the outer side (y = 11.9)
        C.box('stair_cheek', sx * cxx, 11.95, (zi + 0.78) / 2, abs(x_out - x_in), 0.52, zi + 0.78, M_BRICK, uv=1 / 2.7)
        if i % 5 == 0 or i == N:
            C.box('stair_post', sx * (x_out - 0.1), 11.95, zi + 0.78 + 0.36, 0.42, 0.42, 0.72, M_TRIM, uv=0.6)
            C.box('stair_postcap', sx * (x_out - 0.1), 11.95, zi + 0.78 + 0.80, 0.52, 0.52, 0.16, M_GRAN, uv=0.6)

wall_stairs(1); wall_stairs(-1)

# stone lions + pedestals at the barbican gate
for sx in (-1, 1):
    C.box('lion_ped', sx * 9.6, -46.6, 0.34, 1.9, 1.9, 0.68, M_GRAN, uv=1 / 2.2)
    C.box('lion_pedcap', sx * 9.6, -46.6, 0.76, 2.05, 2.05, 0.18, M_TRIM, uv=0.6)
    C.place_asset(M_LION, loc=(sx * 9.6, -46.6, 0.85), fit_h=2.55, name='lion')

# red lanterns: platform front, barbican front, wall outer near gate
for x in (-30.0, -24.5, -8.6, 8.6, 24.5, 30.0):
    lantern(x, -10.55, 12.55, 1.75, 'lant_plat')
for x in (-26.0, -14.0, 14.0, 26.0):
    lantern(x, BY0 - 0.55, BH - 0.75, 1.65, 'lant_barb')
for x in (-52.0, -44.0, 44.0, 52.0, -86.0, 86.0):
    C.box('lant_bracket', x, -7.75, 9.75, 0.10, 1.1, 0.10, M_DARK, uv=0.5)
    lantern(x, -8.15, 7.65, 1.55, 'lant_wall')
# lantern posts on the wall top
for x, y in [(-30.0, -3.6), (30.0, -3.6), (-62.0, -3.6), (62.0, -3.6)]:
    C.place_asset(M_LPOST, loc=(x, y, ZW), fit_h=3.5, name='lpost')

print('built in %.1fs objects %d' % (time.time() - T0, len([o for o in bpy.context.scene.objects if o.type == 'MESH'])), flush=True)

SOURCES = [
    'mint.gg CC0 chinese-palace-hall (recoloured: yellow glazed roofs -> dark grey-green Xi\'an tiles, marble -> grey stone) for Yongning gate tower + barbican arrow tower',
    'Poly Haven CC0 PBR: brick_wall_13 (cool grey Xi\'an wall brick), brick_pavement_02, granite_tile, roof_tiles_14',
    'ARCH_StoneLion.glb, ARCH_Lantern_Red.glb, ARCH_LanternPost.glb (project self-built arch kit)',
    'Generated: plaque "永宁门" (Pillow + KaiTi);像 walls / crenellations / bastions / gate platform + arched tunnels / barbican / stairs / bridge / moat procedural with scanned PBR brick & stone',
    'Reference photos: Klook aerial Yongning Gate; Dreamstime night thumbnails (see docs/landmark_refs/xian/SOURCES.md)',
]
rec = C.finalize(SLUG, '西安城墙 · 永宁门 (Xi\'an City Wall & Yongning Gate)', SOURCES,
                 note='300 m grey-brick wall 12 m high / 14 m thick with crenellations, inner parapet, 4 bastions, drainage spouts; 72x20x13 m Yongning Gate platform with 3 arched walk-through tunnels (6.6 m central), double-eave gate tower 44 m wide (grey-green glazed roofs, red columns), U-shaped barbican 64x35 m with arrow tower, plaque 永宁门, red lanterns, stone lions, stairs up the wall, moat + bridge.')
if 'norender' in sys.argv:
    sys.exit(0)

# ---------------------------------------------------------------- previews
night_lights = [
    # gate tower wash
    dict(type='SPOT', loc=(0.0, -30.0, 1.6), target=(0.0, 2.0, 29.0), energy=150000, color=(1.0, 0.72, 0.38), angle=58, blend=0.85, radius=0.8),
    dict(type='SPOT', loc=(-24.0, -26.0, 1.6), target=(-6.0, 2.0, 27.0), energy=90000, color=(1.0, 0.72, 0.38), angle=54, blend=0.85, radius=0.8),
    dict(type='SPOT', loc=(24.0, -26.0, 1.6), target=(6.0, 2.0, 27.0), energy=90000, color=(1.0, 0.72, 0.38), angle=54, blend=0.85, radius=0.8),
    # arrow tower wash
    dict(type='SPOT', loc=(0.0, -67.0, 1.6), target=(0.0, -43.0, 21.0), energy=90000, color=(1.0, 0.74, 0.42), angle=50, blend=0.85, radius=0.8),
    dict(type='SPOT', loc=(-24.0, -61.0, 1.6), target=(-8.0, -43.0, 18.0), energy=55000, color=(1.0, 0.74, 0.42), angle=50, blend=0.85, radius=0.8),
    dict(type='SPOT', loc=(24.0, -61.0, 1.6), target=(8.0, -43.0, 18.0), energy=55000, color=(1.0, 0.74, 0.42), angle=50, blend=0.85, radius=0.8),
    # platform / barbican wall wash
    dict(type='SPOT', loc=(-34.0, -18.0, 1.2), target=(-32.0, -10.0, 9.0), energy=30000, color=(1.0, 0.74, 0.42), angle=62, blend=0.9, radius=0.6),
    dict(type='SPOT', loc=(34.0, -18.0, 1.2), target=(32.0, -10.0, 9.0), energy=30000, color=(1.0, 0.74, 0.42), angle=62, blend=0.9, radius=0.6),
    # wall washes (outer face)
    dict(type='SPOT', loc=(-52.0, -17.0, 1.4), target=(-52.0, -6.5, 9.0), energy=30000, color=(1.0, 0.72, 0.40), angle=64, blend=0.9, radius=0.6),
    dict(type='SPOT', loc=(52.0, -17.0, 1.4), target=(52.0, -6.5, 9.0), energy=30000, color=(1.0, 0.72, 0.40), angle=64, blend=0.9, radius=0.6),
    dict(type='SPOT', loc=(-90.0, -16.0, 1.4), target=(-80.0, -6.5, 9.0), energy=32000, color=(1.0, 0.72, 0.40), angle=68, blend=0.9, radius=0.6),
    dict(type='SPOT', loc=(90.0, -16.0, 1.4), target=(80.0, -6.5, 9.0), energy=32000, color=(1.0, 0.72, 0.40), angle=68, blend=0.9, radius=0.6),
    dict(type='SPOT', loc=(-134.0, -16.0, 1.4), target=(-124.0, -8.0, 9.0), energy=30000, color=(1.0, 0.72, 0.40), angle=66, blend=0.9, radius=0.6),
    dict(type='SPOT', loc=(134.0, -16.0, 1.4), target=(124.0, -8.0, 9.0), energy=30000, color=(1.0, 0.72, 0.40), angle=66, blend=0.9, radius=0.6),
    # tunnels + lantern pools
    dict(type='POINT', loc=(0.0, 0.0, 5.0), energy=2200, color=(1.0, 0.60, 0.28), radius=0.5),
    dict(type='POINT', loc=(-19.0, 0.0, 4.2), energy=900, color=(1.0, 0.60, 0.28), radius=0.4),
    dict(type='POINT', loc=(19.0, 0.0, 4.2), energy=900, color=(1.0, 0.60, 0.28), radius=0.4),
    dict(type='POINT', loc=(0.0, -52.0, 4.0), energy=1800, color=(1.0, 0.58, 0.26), radius=0.7),
]
for x in (-30.0, -24.5, -8.6, 8.6, 24.5, 30.0):
    night_lights.append(dict(type='POINT', loc=(x, -11.6, 13.1), energy=380, color=(1.0, 0.5, 0.22), radius=0.4))
for x in (-50.0, 50.0):
    night_lights.append(dict(type='POINT', loc=(x, -9.6, 9.1), energy=300, color=(1.0, 0.5, 0.22), radius=0.4))

cfg = {
    'day': dict(sun_energy=4.8, sun_rot=(44, 0, -40), sky=(0.52, 0.64, 0.84), sky_strength=1.10, exposure=0.0, samples=32, ground=(0.19, 0.18, 0.16),
                views=[('front', (4.0, -132.0, 30.0), (0.0, -10.0, 16.5), 34), ('f34', (92.0, -100.0, 36.0), (0.0, -12.0, 14.0), 38)]),
    'night': dict(sun_energy=0.18, sun_rot=(55, 0, 150), sun_color=(0.6, 0.72, 1.0), sky=(0.012, 0.026, 0.065), sky_strength=0.55, exposure=1.05, samples=44,
                  ground=(0.045, 0.05, 0.06), lights=night_lights,
                  views=[('night', (44.0, -100.0, 15.0), (0.0, -12.0, 16.5), 32)]),
}
C.render_previews(SLUG, cfg)
print('ALL DONE in %.0fs' % (time.time() - T0))
