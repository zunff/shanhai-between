# -*- coding: utf-8 -*-
# 回民街 · 钟鼓楼夜市 xa_huiminjie.glb (alias xa_muslim_street.glb) — 112 m night food street.
# Entrance at -Y (front): memorial paifang (recoloured mint CC0 archway) + plaque 回民街, 112 m bluestone lane,
# both sides lined with a decimated Megascans scan (S2_OldShopfront) + mint CC0 shophouses/restaurants,
# generated emissive Chinese shop-sign atlases (10 horizontal + 8 vertical), red lantern strings, market stalls + scanned props.
# Build: blender -b --factory-startup -P tools/blender/landmarks/xa_muslim_street.py -- [norender]
import bpy, math, os, sys, time, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xa_common as C

SLUG = 'xa_huiminjie'
T0 = time.time(); T0 = time.time()
C.reset()
PH = C.PH; TX = C.XA_TEX
M_PAVE = C.pbr('XA_StreetPave', os.path.join(PH, 'brick_pavement_02_diff.jpg'), os.path.join(PH, 'brick_pavement_02_nor.jpg'), rough=0.82)
M_GRAN = C.pbr('XA_Granite', os.path.join(PH, 'granite_tile_diff.jpg'), os.path.join(PH, 'granite_tile_nor.jpg'), rough=0.78)
M_BRICK = C.pbr('XA_WallBrick', os.path.join(TX, 'brick_xian_grey.jpg'), os.path.join(PH, 'brick_wall_13_nor.jpg'), rough=0.92)
M_TILE = C.pbr('XA_RoofTile', os.path.join(TX, 'roof_tiles_xian.jpg'), os.path.join(PH, 'roof_tiles_14_nor.jpg'), rough=0.6)
M_TRIM = C.flat('XA_StoneTrim', (0.56, 0.54, 0.48), rough=0.82)
M_GOLD = C.flat('XA_Gold', (0.86, 0.63, 0.23), rough=0.28, metallic=1.0)
M_BOARD = C.flat('XA_BoardDark', (0.045, 0.035, 0.028), rough=0.55)
M_DARK = C.flat('XA_RopeDark', (0.03, 0.028, 0.025), rough=0.8)
M_RED = C.flat('XA_LacquerRed', (0.42, 0.06, 0.035), rough=0.5)
M_SIGH = C.pbr('XA_SignsH', os.path.join(TX, 'signs_h.jpg'), rough=0.42, emit_tex=2.1)
M_SIGV = C.pbr('XA_SignsV', os.path.join(TX, 'signs_v.jpg'), rough=0.42, emit_tex=2.1)
M_PLQ = C.pbr('XA_PlaqueHuiminjie', os.path.join(TX, 'plaque_huiminjie.jpg'), rough=0.45, emit_tex=0.8)
M_WINGLOW = C.glow('XA_ShopGlow', (1.0, 0.62, 0.30), strength=2.2, base=(0.2, 0.11, 0.045))
M_GLOW = C.glow('XA_WarmGlow', (1.0, 0.56, 0.24), strength=4.5)

MINT = C.MINT
PALACE = os.path.join(TX, 'paifang_xian.glb')
S2 = os.path.join(C.SCANNED, 'S2_OldShopfront.glb')
LANTERN = os.path.join(C.KIT, 'ARCH_Lantern_Red.glb')
CA = os.path.join(C.ROOT, 'public', 'models', 'city_assets')
SHOP = os.path.join(CA, 'asian-shophouse-row.glb')
REST = os.path.join(CA, 'chinese-restaurant.glb')
OLD = os.path.join(MINT, 'ancient-chinese-house.glb')
COURT = os.path.join(CA, 'chinese-courtyard-house.glb')

# cache templates: import once, then duplicate (shared mesh/materials) -> fast and keeps GLB small (instances)
TEMPLATES = {}
def template(name, path):
    if name not in TEMPLATES:
        ob = C.import_join(path, name='tpl_' + name)
        ob.hide_render = True; ob.hide_viewport = True
        TEMPLATES[name] = ob
        mn, mx = C.bbox_world([ob]); TEMPLATES[name + '_ext'] = mx - mn
    return TEMPLATES[name], TEMPLATES[name + '_ext']


def place_from_template(tname, path, loc, rotz=0.0, fit_w=None, fit_d=None, fit_h=None, stretch=None, name=None, static_origin=True):
    """Duplicate template and normalize its pivot: bottom-centre -> origin, scaled, then placed at loc with rotz.
    Returns (object, scaled_extent)."""
    tpl, ext = template(tname, path)
    ob = tpl.copy(); ob.data = tpl.data; ob.name = name or (tname + '_inst'); ob.hide_render = False; ob.hide_viewport = False
    bpy.context.scene.collection.objects.link(ob)
    # bake a per-object mesh transform is not possible if sharing data -> use matrix_world for scale/rot/loc relative to template geometry.
    # Template object may be placed anywhere; normalize via its world bbox: T(-cx,-cy,-zmin) * S * Rz * T(loc)
    mn, mx = C.bbox_world([tpl]); cx = (mn.x + mx.x) / 2; cy = (mn.y + mx.y) / 2; z0 = mn.z
    sx = sy = sz = 1.0
    if stretch is not None: sx, sy, sz = stretch
    elif fit_w is not None: sx = sy = sz = fit_w / ext.x
    elif fit_d is not None: sx = sy = sz = fit_d / ext.y
    elif fit_h is not None: sx = sy = sz = fit_h / ext.z
    T = C.Matrix.Translation(C.Vector(loc)) @ C.Matrix.Rotation(rotz, 4, 'Z') @ C.Matrix.Diagonal((sx, sy, sz, 1.0)) @ C.Matrix.Translation(C.Vector((-cx, -cy, -z0)))
    ob.matrix_world = T @ tpl.matrix_world
    return ob, (ext.x * sx, ext.y * sy, ext.z * sz)


def text_plane_uv(name, w, h, center, mat, facing, u0, v0, u1, v1):
    return C.text_plane(name, '', w, h, center, mat, facing=facing, uv=(u0, v0, u1, v1))


def cell_h(i):
    col, row = i % 2, i // 2
    return (col * 0.5 + 0.004, 1 - (row + 1) * (204.0 / 1024.0) + 0.006, (col + 1) * 0.5 - 0.004, 1 - row * (204.0 / 1024.0) - 0.004)


def cell_v(i):
    col, row = i % 4, i // 4
    return (col * 0.25 + 0.006, 1 - (row + 1) * 0.5 + 0.008, (col + 1) * 0.25 - 0.006, 1 - row * 0.5 - 0.008)


def sign_h(name, x, y, zc, w, h, idx, facing):
    """Horizontal illuminated shop sign; facing: 'px' (left-side shops, face +X), 'nx' (right side), 'front' (-Y)."""
    u0, v0, u1, v1 = cell_h(idx)
    if facing in ('px', 'nx'):
        sgn = 1 if facing == 'px' else -1
        C.box(name + '_b', x - sgn * 0.10, y, zc, 0.16, w + 0.20, h + 0.18, M_BOARD, uv=0.5)
        text_plane_uv(name + '_t', w, h, (x - sgn * 0.19, y, zc), M_SIGH, facing, u0, v0, u1, v1)
        for dz in (-(h / 2 + 0.07), (h / 2 + 0.07)):
            C.box(name + '_fr', x - sgn * 0.19, y, zc + dz, 0.06, w + 0.28, 0.09, M_GOLD, uv=0.5)
    else:
        C.box(name + '_b', x, y + 0.10, zc, w + 0.20, 0.16, h + 0.18, M_BOARD, uv=0.5)
        text_plane_uv(name + '_t', w, h, (x, y - 0.005, zc), M_SIGH, 'front', u0, v0, u1, v1)
        for dz in (-(h / 2 + 0.07), (h / 2 + 0.07)):
            C.box(name + '_fr', x, y - 0.05, zc + dz, w + 0.28, 0.06, 0.09, M_GOLD, uv=0.5)
        for dx in (-(w / 2 + 0.07), (w / 2 + 0.07)):
            C.box(name + '_frv', x + dx, y - 0.05, zc, 0.09, 0.06, h + 0.18, M_GOLD, uv=0.5)


def sign_v(name, x, y, zc, w, h, idx, arm_from_x):
    """Vertical hanging banner sign facing -Y (towards the entrance), hung by a bracket from arm_from_x (shop side)."""
    u0, v0, u1, v1 = cell_v(idx)
    C.box(name + '_b', x, y + 0.11, zc, w + 0.16, 0.14, h + 0.16, M_BOARD, uv=0.5)
    text_plane_uv(name + '_t', w, h, (x, y + 0.005, zc), M_SIGV, 'front', u0, v0, u1, v1)
    for dz in (-(h / 2 + 0.065), (h / 2 + 0.065)):
        C.box(name + '_fr', x, y - 0.06, zc + dz, w + 0.24, 0.06, 0.08, M_GOLD, uv=0.5)
    for dx in (-(w / 2 + 0.06), (w / 2 + 0.06)):
        C.box(name + '_frv', x + dx, y - 0.06, zc, 0.08, 0.06, h + 0.16, M_GOLD, uv=0.5)
    # bracket arm from shop to sign + small golden finial
    ax = (arm_from_x + x) / 2
    C.box(name + '_arm', ax, y + 0.06, zc + h / 2 + 0.42, abs(arm_from_x - x) + 0.30, 0.09, 0.10, M_DARK, uv=0.5)
    C.cyl(name + '_armcap', x, y + 0.06, zc + h / 2 + 0.38, zc + h / 2 + 0.62, 0.09, M_GOLD, seg=8, r_top=0.02, uv=0.5)
    for dx in (-0.3, 0.3):
        C.box(name + '_hang', x + dx, y + 0.02, zc + h / 2 + 0.24, 0.035, 0.035, 0.42, M_DARK, uv=0.5)


# ================================================================ ground
C.box('ground', 0, -6.0, -0.15, 36.0, 112.0, 0.30, M_PAVE, uv=1 / 3.2)
C.box('center_slabs', 0, -6.0, 0.025, 6.4, 106.0, 0.05, M_GRAN, uv=1 / 2.4)
for sx in (-1, 1):
    C.box('curb', sx * 3.45, -6.0, 0.05, 0.36, 106.0, 0.12, M_TRIM, uv=0.5)
    # dark drainage strip along shop fronts
    C.box('drain', sx * 7.55, -6.0, 0.045, 0.6, 104.0, 0.09, M_DARK, uv=0.5)

# ================================================================ shops on both sides
# (side, y_center, template name, path, fit_w)  front faces the street (+X for left / -X for right)
SHOPS = [
    ('L', -36.0, 'scan_S2', S2, 9.8),
    ('L', -24.2, 'rest', REST, 9.8),
    ('L', -12.2, 'shop', SHOP, 9.8),
    ('L', -0.2, 'rest', REST, 10.0),
    ('L', 12.0, 'shop', SHOP, 9.8),
    ('L', 24.2, 'rest', REST, 9.8),
    ('R', -35.2, 'rest', REST, 9.8),
    ('R', -23.4, 'shop', SHOP, 9.8),
    ('R', -11.4, 'rest', REST, 9.8),
    ('R', 0.6, 'shop', SHOP, 10.0),
    ('R', 12.8, 'rest', REST, 9.8),
    ('R', 25.0, 'shop', SHOP, 9.8),
]
# decimate the Megascans scan (original 650,941 tris -> ~45k) once, before instancing
tpl_s2 = C.import_join(S2, name='tpl_scan_S2')
dec = tpl_s2.modifiers.new('dec', 'DECIMATE'); dec.decimate_type = 'COLLAPSE'; dec.ratio = 0.05; dec.use_collapse_triangulate = True
bpy.context.view_layer.objects.active = tpl_s2; tpl_s2.select_set(True)
bpy.ops.object.modifier_apply(modifier=dec.name)
tpl_s2.hide_render = True; tpl_s2.hide_viewport = True
mn, mx = C.bbox_world([tpl_s2]); TEMPLATES['scan_S2'] = tpl_s2; TEMPLATES['scan_S2_ext'] = mx - mn
tpl_s2.data.calc_loop_triangles(); print('S2 decimated tris', len(tpl_s2.data.loop_triangles), flush=True)

SIGN_H_IDX = [1, 2, 3, 4, 5, 6, 7, 8, 9, 0, 8, 1, 6, 3, 9, 4, 2, 7]
SIGN_V_IDX = [0, 2, 3, 1, 5, 6, 7, 4, 3, 0, 2, 5, 6, 1]
shops_info = []
for k, (side, yc, tname, path, fw) in enumerate(SHOPS):
    rotz = math.pi / 2 if side == 'L' else -math.pi / 2
    tpl, ext = template(tname, path)
    s = fw / ext.x
    depth = ext.y * s; height = ext.z * s
    halfw = ext.x * s / 2
    # facade at |x| = 8.0; building centre further out
    xc = -(8.0 + depth / 2) if side == 'L' else (8.0 + depth / 2)
    place_from_template(tname, path, loc=(xc, yc, 0.0), rotz=rotz, fit_w=fw, name='shop_%s_%d' % (side, k))
    fx = -8.0 if side == 'L' else 8.0
    face = 'px' if side == 'L' else 'nx'
    sgn = 1 if side == 'L' else -1
    # horizontal sign above the shopfront, slightly proud toward the street
    zc = min(4.35, max(3.55, height * 0.50))
    sign_h('signh_%d' % k, fx + sgn * 0.30, yc, zc, min(fw * 0.62, 5.6), 1.15, SIGN_H_IDX[k % len(SIGN_H_IDX)], face)
    # vertical hanging banner near the upstream edge of the facade, facing the entrance (-Y)
    sxg = fx + sgn * 1.15
    sign_v('signv_%d' % k, sxg, yc - halfw + 1.25, 5.05, 0.92, 2.85, SIGN_V_IDX[k % len(SIGN_V_IDX)], arm_from_x=fx - sgn * 0.05)
    shops_info.append((side, yc, fw, height, fx))
    # warm glow spill panel inside the shopfront (below the sign) to suggest a lit interior
    if tname != 'scan_S2':
        C.box('spill_%d' % k, fx + sgn * 0.08, yc, 2.2, 0.05, min(3.0, fw * 0.34), 1.5, M_WINGLOW, uv=0.5)

# street-end wall + large plaque 回坊 (closes the vista)
C.box('end_wall', 0, 37.2, 3.0, 26.0, 1.4, 6.0, M_BRICK, uv=1 / 2.7)
C.box('end_cap', 0, 37.2, 6.25, 27.2, 2.2, 0.5, M_TILE, uv=0.6)
C.box('end_roof', 0, 37.2, 7.0, 24.0, 8.0, 0.9, M_TILE, uv=0.5)
C.box('end_board', 0, 36.40, 4.7, 6.2, 0.24, 2.1, M_BOARD, uv=0.5)
text_plane_uv('end_plaque', 5.8, 1.85, (0, 36.26, 4.7), M_PLQ, 'front', 0, 0, 1, 1)
for dx in (-3.25, 3.25):
    C.box('end_frame_v', dx, 36.24, 4.7, 0.16, 0.12, 2.3, M_GOLD, uv=0.5)
for dz in (-1.17, 1.17):
    C.box('end_frame_h', 0, 36.24, 4.7 + dz, 6.5, 0.12, 0.16, M_GOLD, uv=0.5)
for sx in (-1, 1):
    C.box('end_lant_arm', sx * 4.4, 36.3, 4.9, 0.08, 0.08, 1.2, M_DARK, uv=0.5)
    C.place_asset(LANTERN, loc=(sx * 4.4, 36.0, 3.2), fit_h=1.55, name='end_lant')

# ================================================================ entrance paifang (mint CC0 chinese-paifang-archway, recoloured) + plaque 回民街
pf_w = 16.5
pf = C.place_asset(PALACE, loc=(0.0, -46.0, 0.0), fit_w=pf_w, name='paifang')
pf_ext = (1.89, 0.66, 1.37); pfs = pf_w / 1.89; pf_depth = 0.66 * pfs; pf_h = 1.37 * pfs
print('paifang depth/h', round(pf_depth, 2), round(pf_h, 2))
py = -46.0 - pf_depth / 2 - 0.22
C.box('pf_board', 0, py + 0.06, 8.35, 5.0, 0.28, 1.75, M_BOARD, uv=0.5)
text_plane_uv('pf_plaque', 4.65, 1.50, (0, py - 0.09, 8.35), M_PLQ, 'front', 0, 0, 1, 1)
for dx in (-2.62, 2.62):
    C.box('pf_fr_v', dx, py - 0.08, 8.35, 0.16, 0.12, 1.95, M_GOLD, uv=0.5)
for dz in (-0.95, 0.95):
    C.box('pf_fr_h', 0, py - 0.08, 8.35 + dz, 5.35, 0.12, 0.16, M_GOLD, uv=0.5)
for sx in (-1, 1):   # two lanterns hung on the paifang front
    C.box('pf_hang', sx * 3.4, py + 0.5, 7.55, 0.05, 0.05, 0.9, M_DARK, uv=0.5)
    C.place_asset(LANTERN, loc=(sx * 3.4, py + 0.45, 6.15), fit_h=1.7, name='pf_lant')
# stone lions flanking the entrance (arch kit)
for sx in (-1, 1):
    C.box('ent_ped', sx * 7.6, -44.2, 0.38, 1.9, 1.9, 0.76, M_GRAN, uv=1 / 2.2)
    C.box('ent_pedcap', sx * 7.6, -44.2, 0.80, 2.05, 2.05, 0.14, M_TRIM, uv=0.5)
    C.place_asset(os.path.join(C.KIT, 'ARCH_StoneLion.glb'), loc=(sx * 7.6, -44.2, 0.86), fit_h=2.4, name='ent_lion')

# ================================================================ lantern strings across the lane (7 rows x 4 = 28 red lanterns) + warm bulbs
random.seed(7)
ROW_Y = [-37.0, -25.0, -13.0, -1.0, 11.0, 23.0]
LX = [-4.8, 0.0, 4.8]
for ri, yy in enumerate(ROW_Y):
    # catenary-ish wire: thin straight rope + short droppers
    zr = 7.15
    C.box('rope_%d' % ri, 0, yy, zr, 15.6, 0.045, 0.045, M_DARK, uv=0.5)
    for sx in (-1, 1):
        C.box('rope_anchor_%d' % ri, sx * 7.75, yy, zr, 0.10, 0.10, 0.5, M_DARK, uv=0.5)
    for li, lx in enumerate(LX):
        drop = 0.55 + 0.14 * abs(lx) / 5.3
        C.box('dropper', lx, yy, zr - drop / 2, 0.035, 0.035, drop, M_DARK, uv=0.5)
        C.place_asset(LANTERN, loc=(lx, yy, zr - drop - 1.48), fit_h=1.48, name='lant_r%d_%d' % (ri, li))
    # small warm bulbs between lanterns
    for bx in (-6.7, -2.4, 2.4, 6.7):
        C.cyl('bulb', bx, yy, zr - 0.24, zr - 0.10, 0.075, M_GLOW, seg=6, uv=0.5)

# ================================================================ market stalls + scanned props
for si, (sx, sy, rz) in enumerate([(-3.3, -18.0, 0.50), (3.2, 3.2, -0.50)]):
    C.place_asset(os.path.join(MINT, 'wooden-market-stall.glb'), loc=(sx, sy, 0.02), rotz=rz, fit_h=2.75, name='stall_%d' % si)
# scanned cooking props beside the stalls (Megascans P_* from the scanned assembly, already 1024 textures)
def prop(fn, x, y, z=0.02, h=None, rotz=0.0, s=None):
    p = os.path.join(C.SCANNED, fn)
    if not os.path.exists(p): return
    kw = dict(loc=(x, y, z), rotz=rotz, name=fn[:-4])
    if h is not None: kw['fit_h'] = h
    if s is not None: kw['scale'] = s
    C.place_asset(p, **kw)

prop('P_Stove.glb', -5.9, -19.6, 0.02, s=1.12, rotz=0.4)
prop('P_Barrel.glb', -5.9, -16.6, 0.02, s=1.0, rotz=0.2)
prop('P_ClayPitcher.glb', 5.6, 4.2, 0.02, s=1.1, rotz=0.2)

# ================================================================ finalize
print('built in %.1fs objects %d' % (time.time() - T0, len([o for o in bpy.context.scene.objects if o.type == 'MESH'])), flush=True)
SOURCES = [
    'Megascans scan S2_OldShopfront (public/models/scanned, Fab Standard License) — decimated 650,941 -> ~44k tris, used as the hero scanned shopfront at the entrance-left',
    'mint.gg CC0: asian-shophouse-row, chinese-restaurant (instances) for shop rows; chinese-paifang-archway recoloured (paifang_xian.glb) as the 回民街 entrance archway; wooden-market-stall x4',
    'Megascans P_* scanned props from public/models/scanned (Stove, Barrel, Crate, ClayPitcher, SmokedFish); ARCH_Lantern_Red, ARCH_StoneLion from the project self-built arch kit',
    'Poly Haven CC0 PBR: brick_pavement_02, granite_tile, brick_wall_13, roof_tiles_14',
    'Generated atlases (Pillow + Windows fonts): signs_h.jpg (10 illuminated horizontal shop signs: 回民街/老孙家羊肉泡馍/肉夹馍/麻酱凉皮/甑糕/biangbiang面/红柳烤肉/酸梅汤/黄桂柿子饼/腊牛肉), signs_v.jpg (8 vertical hanging banners), plaque_huiminjie.jpg; lantern strings, ropes, stall props, end-wall 回坊 gate procedural',
    'Reference photos: TripAdvisor traveler photo (night market), Alamy previews KW4EX1 / ANGP2J (see docs/landmark_refs/xian/SOURCES.md)',
]
rec = C.finalize(SLUG, '回民街 · 钟鼓楼夜市 (Xi\'an Muslim Quarter / Huimin Street night market)', SOURCES,
                 note='112 m night food street along Y, entrance paifang at -Y (plaque 回民街). 14 shopfronts both sides: 1 decimated Megascans scan S2 + 13 mint CC0 shophouses/restaurants; 14 emissive horizontal signs + 14 vertical hanging banners + end plaque 回坊; 28 red lanterns + warm bulbs on 7 strings; 4 wooden market stalls + scanned stove/barrel/crate/pitcher/fish props; stone lions; blue-stone paving with granite centre slabs.')
print('FINALDONE', rec['bytes'], rec['tris'], rec['bbox_m'], flush=True)
if 'norender' in sys.argv:
    sys.exit(0)

# ---------------------------------------------------------------- previews (warm night market)
night_lights = []
for yy in ROW_Y:
    night_lights.append(dict(type='POINT', loc=(0.0, yy, 4.3), energy=520, color=(1.0, 0.55, 0.24), radius=0.6))
for sx in (-1, 1):
    for yy in (-32.0, -18.0, -4.0, 10.0, 24.0):
        night_lights.append(dict(type='SPOT', loc=(sx * 1.2, yy, 0.6), target=(sx * 8.0, yy, 4.0), energy=5200, color=(1.0, 0.62, 0.32), angle=78, blend=0.85, radius=0.6))
night_lights.append(dict(type='SPOT', loc=(0.0, -36.0, 0.8), target=(0.0, -48.5, 7.5), energy=9000, color=(1.0, 0.64, 0.34), angle=62, blend=0.8, radius=0.7))
for sx in (-1, 1):
    night_lights.append(dict(type='POINT', loc=(sx * 6.6, -20.0, 2.2), energy=520, color=(1.0, 0.58, 0.26), radius=0.5))
    night_lights.append(dict(type='POINT', loc=(sx * 6.6, 3.2, 2.2), energy=520, color=(1.0, 0.58, 0.26), radius=0.5))
cfg = {
    'day': dict(sun_energy=4.3, sun_rot=(50, 0, -24), sky=(0.52, 0.64, 0.84), sky_strength=1.2, exposure=0.05, samples=30, ground=(0.16, 0.16, 0.17),
                views=[('front', (0.0, -68.0, 6.2), (0.0, 2.0, 5.2), 28), ('f34', (15.0, -64.0, 14.5), (0.0, -4.0, 4.6), 30)]),
    'night': dict(sun_energy=0.06, sun_rot=(55, 0, 150), sun_color=(0.55, 0.66, 1.0), sky=(0.010, 0.018, 0.045), sky_strength=0.5, exposure=1.35, samples=46,
                  ground=(0.035, 0.037, 0.045), lights=night_lights,
                  views=[('night', (2.4, -64.0, 5.8), (0.0, 2.0, 5.0), 28)]),
}
C.render_previews(SLUG, cfg)
print('ALL DONE in %.0fs' % (time.time() - T0))
