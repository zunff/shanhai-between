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
M_WOOD = C.pbr('XA_CartWood', os.path.join(PH, 'dark_wooden_planks_diff.jpg'), os.path.join(PH, 'dark_wooden_planks_nor.jpg'), rough=0.72)
M_BAMBOO = C.flat('XA_BambooSteamer', (0.58, 0.45, 0.26), rough=0.72)
M_AWN = C.flat('XA_AwningGold', (0.80, 0.60, 0.24), rough=0.6)
M_IRON = C.flat('XA_CartIron', (0.06, 0.06, 0.065), rough=0.55, metallic=0.4)
M_MEAT = C.flat('XA_RoastMeat', (0.34, 0.10, 0.045), rough=0.55)
M_STEAM = C.flat('XA_Steam', (0.92, 0.88, 0.82), rough=1.0)
M_STEAM.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.14
try: M_STEAM.blend_method = 'BLEND'
except Exception: pass
M_STEAM.use_backface_culling = False
PEOPLE = os.path.join(C.ROOT, 'public', 'models', 'people')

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
C.box('ground', 0, -0.6, -0.15, 36.0, 98.0, 0.30, M_PAVE, uv=1 / 3.2)
C.box('center_slabs', 0, 0.6, 0.025, 6.4, 92.0, 0.05, M_GRAN, uv=1 / 2.4)
for sx in (-1, 1):
    C.box('curb', sx * 3.45, 0.6, 0.05, 0.36, 92.0, 0.12, M_TRIM, uv=0.5)
    # dark drainage strip along shop fronts
    C.box('drain', sx * 7.55, 0.6, 0.045, 0.6, 90.0, 0.09, M_DARK, uv=0.5)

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

# ---- extra dense signage: second projecting vertical banner + a pair of small red lanterns for the near shopfronts
EXTRA_BANNERS = {0: 5, 1: 6, 2: 4, 3: 7, 6: 1, 7: 0, 8: 3, 9: 2, 10: 5, 11: 6}
for k, (side, yc, fw, height, fx) in enumerate(shops_info):
    sgn = 1 if side == 'L' else -1
    if k in EXTRA_BANNERS:
        sign_v('signv2_%d' % k, fx + sgn * 1.05, yc + fw * 0.28, 4.25, 0.78, 2.35, EXTRA_BANNERS[k], arm_from_x=fx - sgn * 0.05)
    # small lanterns under the horizontal sign (two per near shop)
    if k <= 1 or 6 <= k <= 7:
        for dy in (-fw * 0.30, fw * 0.30):
            C.box('shoplant_hook', fx + sgn * 0.42, yc + dy, 3.72, 0.035, 0.035, 0.46, M_DARK, uv=0.5)
            C.place_asset(LANTERN, loc=(fx + sgn * 0.42, yc + dy, 3.10), fit_h=0.86, name='shoplant_%d' % k)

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
ROW_Y = [-37.0, -25.0, -13.0, -1.0, 11.0]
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

# ================================================================ street food: custom carts (skewer/roujiamo/steamers/teapots) + steam + one mint stall + scanned props
def steam(name, x, y, z0, h=1.0, w=0.75):
    """Crossed translucent quads (steam plume) — alpha-blended quads, no collision."""
    for ang in (0.0, math.pi / 2):
        ca, sa = math.cos(ang), math.sin(ang)
        pts = [(-w / 2, 0, 0), (w / 2, 0, 0), (w * 0.36, 0, h * 0.55), (0.0, 0, h), (-w * 0.36, 0, h * 0.55)]
        vs = [(x + px * ca, y + px * sa, z0 + pz) for px, py, pz in pts]
        fs = [(0, 1, 2), (0, 2, 4), (4, 2, 3)]
        uvs = [[(0, 0), (1, 0), (0.8, 0.55)], [(0, 0), (0.8, 0.55), (0.2, 0.55)], [(0.2, 0.55), (0.8, 0.55), (0.5, 1)]]
        C.new_obj(name, vs, fs, uvs, M_STEAM)


def food_cart(x, y, cell, kind, sign_idx=0):
    """Street food cart: wood/dark-iron counter, gold-red awning on 4 posts, emissive sign, warm bulb, food props by kind."""
    zt = 1.08
    # counter body + countertop + lower shelf / wheels
    C.box('cart_body', x, y, 0.62, 2.7, 1.12, 0.92, M_WOOD, uv=0.8)
    C.box('cart_top', x, y, zt + 0.03, 2.92, 1.30, 0.08, M_AWN, uv=0.5)
    C.box('cart_trim', x, y - 0.57, 0.94, 2.76, 0.07, 0.09, M_RED, uv=0.6)
    C.box('cart_trim2', x, y - 0.57, 0.34, 2.76, 0.07, 0.09, M_RED, uv=0.6)
    for sx in (-1, 1):
        C.cyl('cart_wheel', x + sx * 1.18, y - 0.50, 0.16, 0.26, 0.36, M_IRON, seg=14, uv=0.5)
        C.cyl('cart_wheel_hub', x + sx * 1.18, y - 0.52, 0.27, 0.31, 0.12, M_AWN, seg=10, uv=0.5)
    # 4 canopy posts + striped awning + valance
    for sx in (-1, 1):
        for sy in (-1, 1):
            C.box('cart_post', x + sx * 1.36, y + sy * 0.58, 2.22, 0.07, 0.07, 2.30, M_RED, uv=0.6)
    for i in range(5):
        aa = -1.58 + i * 0.632
        C.box('cart_awn', x + aa, y - 0.05, 3.46, 0.63, 2.05, 0.09, M_RED if i % 2 == 0 else M_AWN, uv=0.5)
        C.box('cart_val', x + aa, y - 1.09, 3.33, 0.63, 0.05, 0.24, M_RED if i % 2 == 1 else M_AWN, uv=0.5)
    C.box('cart_awn_bar', x, y - 1.11, 3.46, 3.3, 0.07, 0.09, M_GOLD, uv=0.5)
    C.cyl('cart_bulb', x, y - 0.35, 3.12, 3.30, 0.09, M_GLOW, seg=8, uv=0.5)
    # illuminated sign hung on the awning front
    sign_h('cart_sign', x, y - 0.94, 2.74, 2.25, 0.74, sign_idx, 'front')
    # food props on counter
    if kind in ('steamer', 'mix'):
        for k in range(3):
            C.cyl('steamer%d' % k, x - 0.72, y + 0.05, zt + 0.07 + k * 0.17, zt + 0.23 + k * 0.17, 0.36, M_BAMBOO, seg=14, r_top=0.34, uv=0.6)
        C.cyl('steamer_lid', x - 0.72, y + 0.05, zt + 0.58, zt + 0.70, 0.35, M_BAMBOO, seg=14, r_top=0.10, uv=0.6)
        steam('steam_a', x - 0.72, y + 0.05, zt + 0.70, h=1.05, w=0.8)
    if kind in ('skewer', 'mix'):
        C.box('grill', x + 0.36, y + 0.02, zt + 0.17, 1.25, 0.46, 0.26, M_IRON, uv=0.5)
        C.box('grill_glow', x + 0.36, y + 0.02, zt + 0.26, 1.05, 0.34, 0.06, M_GLOW, uv=0.5)
        for k in range(9):
            xx = x - 0.12 + k * 0.12
            C.box('skewer_stick', xx, y + 0.02, zt + 0.38, 0.022, 0.62, 0.022, M_AWN, uv=0.5)
            for j, dy in enumerate((-0.16, -0.04, 0.08, 0.20)):
                C.box('meat', xx, y + 0.02 + dy, zt + 0.42, 0.075, 0.085, 0.07, M_MEAT, uv=0.5)
        steam('steam_b', x + 0.36, y + 0.05, zt + 0.42, h=0.8, w=0.9)
    if kind in ('pot', 'mix'):
        C.cyl('cart_pot', x + 0.86, y - 0.12, zt + 0.07, zt + 0.44, 0.24, M_IRON, seg=14, r_top=0.27, uv=0.5)
        C.cyl('cart_pot_soup', x + 0.86, y - 0.12, zt + 0.40, zt + 0.43, 0.24, M_AWN, seg=14, uv=0.5)
        C.cyl('cart_pot_lid', x + 0.86 + 0.20, y - 0.12, zt + 0.44, zt + 0.50, 0.27, M_IRON, seg=14, uv=0.5)
        steam('steam_c', x + 0.86, y - 0.12, zt + 0.46, h=0.9, w=0.7)
    if kind in ('skewer',):
        C.cyl('cart_pot', x + 0.86, y - 0.12, zt + 0.07, zt + 0.44, 0.24, M_IRON, seg=14, r_top=0.27, uv=0.5)
        steam('steam_d', x + 0.86, y - 0.12, zt + 0.46, h=0.85, w=0.65)


# carts near the entrance (right of the paifang), then four in the lane
food_cart(9.6, -42.4, 1, 'skewer', sign_idx=6)       # 红柳烤肉 — in front-right of the paifang
food_cart(-4.15, -31.6, 2, 'mix', sign_idx=2)        # 肉夹馍 + 蒸笼/热汤
food_cart(4.0, -20.2, 3, 'pot', sign_idx=3)          # 麻酱凉皮
food_cart(-3.9, -8.2, 4, 'steamer', sign_idx=4)      # 甑糕 (蒸笼)
food_cart(3.8, 3.2, 5, 'mix', sign_idx=5)            # biangbiang面
C.place_asset(os.path.join(MINT, 'wooden-market-stall.glb'), loc=(-3.2, 14.5, 0.02), rotz=0.45, fit_h=2.75, name='stall_0')
steam('steam_stall', -3.2, 14.5, 2.0, h=1.1, w=0.9)

# scanned cooking props beside the carts / stalls (Megascans P_* from public/models/scanned; originals 12k-25k tris -> decimated ~1.5-2k)
PROP_TPL = {}
def prop(fn, x, y, z=0.02, s=1.0, rotz=0.0, ratio=0.075):
    path = os.path.join(C.SCANNED, fn)
    if not os.path.exists(path): return
    if fn not in PROP_TPL:
        ob = C.import_join(path, name='tpl_' + fn[:-4])
        m = ob.modifiers.new('dec', 'DECIMATE'); m.decimate_type = 'COLLAPSE'; m.ratio = ratio; m.use_collapse_triangulate = True
        bpy.context.view_layer.objects.active = ob; bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True)
        bpy.ops.object.modifier_apply(modifier=m.name)
        mn, mx = C.bbox_world([ob])
        for v in ob.data.vertices:
            v.co.x -= (mn.x + mx.x) / 2; v.co.y -= (mn.y + mx.y) / 2; v.co.z -= mn.z
        ob.data.update(); ob.matrix_world = C.Matrix.Identity(4); ob['_tpl'] = 1; ob.hide_render = True; ob.hide_viewport = True
        ob.data.calc_loop_triangles(); print('PROP', fn, len(ob.data.loop_triangles), flush=True)
        PROP_TPL[fn] = ob
    tpl = PROP_TPL[fn]
    ob = tpl.copy(); ob.data = tpl.data; ob.name = fn[:-4] + '_inst'
    if '_tpl' in ob: del ob['_tpl']
    ob.hide_render = False; ob.hide_viewport = False
    bpy.context.scene.collection.objects.link(ob)
    ob.matrix_world = C.Matrix.Translation(C.Vector((x, y, z))) @ C.Matrix.Rotation(rotz, 4, 'Z') @ C.Matrix.Scale(s, 4)

prop('P_Stove.glb', -5.5, -31.4, s=1.05, rotz=0.4, ratio=0.10)
prop('P_Barrel.glb', -5.7, -29.4, s=1.0, rotz=0.2, ratio=0.07)
prop('P_ClayPitcher.glb', 5.45, -19.2, s=1.05, rotz=0.2, ratio=0.06)
prop('P_Barrel.glb', 5.5, 4.2, s=1.0, rotz=0.5, ratio=0.07)
prop('P_Crate.glb', 5.3, 16.5, s=1.0, rotz=0.3, ratio=0.10)

# ================================================================ night-market crowd: 19 mint.gg CC0 pedestrians / diners (decimated, instanced)
PEOPLE_TPL = {}
def person(key, fn, dec=0.085):
    if key in PEOPLE_TPL: return PEOPLE_TPL[key]
    ob = C.import_join(os.path.join(PEOPLE, fn), name='tpl_p_' + key)
    m = ob.modifiers.new('dec', 'DECIMATE'); m.decimate_type = 'COLLAPSE'; m.ratio = dec; m.use_collapse_triangulate = True
    bpy.context.view_layer.objects.active = ob; bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True)
    bpy.ops.object.modifier_apply(modifier=m.name)
    mn, mx = C.bbox_world([ob]); ext = mx - mn
    cx, cy = (mn.x + mx.x) / 2, (mn.y + mx.y) / 2
    for v in ob.data.vertices:
        v.co.x -= cx; v.co.y -= cy; v.co.z -= mn.z
    ob.data.update(); ob.matrix_world = C.Matrix.Identity(4); ob['_tpl'] = 1; ob.hide_render = True; ob.hide_viewport = True
    ob.data.calc_loop_triangles(); print('PERSON', key, len(ob.data.loop_triangles), flush=True)
    PEOPLE_TPL[key] = (ob, ext)
    return PEOPLE_TPL[key]


def put_person(pk, fn, x, y, rotz=0.0, h=1.72, lean=0.0):
    tpl, ext = person(pk, fn)
    ob = tpl.copy(); ob.data = tpl.data; ob.name = 'person_' + pk
    if '_tpl' in ob: del ob['_tpl']
    ob.hide_render = False; ob.hide_viewport = False
    bpy.context.scene.collection.objects.link(ob)
    s = h / ext.z
    ob.matrix_world = C.Matrix.Translation(C.Vector((x, y, 0.03))) @ C.Matrix.Rotation(rotz, 4, 'Z') @ C.Matrix.Rotation(lean, 4, 'X') @ C.Matrix.Diagonal((s, s, s, 1.0))


PEOPLE_LIST = [
    # model key, file, x, y, rotz, height
    ('tourist', 'tourist-with-camera.glb', -3.6, -43.1, 2.65, 1.72), ('student', 'student-with-backpack.glb', 2.4, -43.9, -2.85, 1.76),
    ('elderman', 'elderly-asian-man.glb', 7.6, -41.2, 1.55, 1.68), ('woman', 'chinese-woman-in-casual-clothes.glb', -8.4, -40.9, -1.25, 1.62),
    ('chinaman', 'chinese-man-in-casual-clothes.glb', 0.7, -40.3, 0.15, 1.74), ('shopkeeper', 'shopkeeper-in-apron.glb', -5.8, -32.4, 1.15, 1.66),
    ('tourist', 'tourist-with-camera.glb', 3.2, -34.2, -1.35, 1.74), ('walkwoman', 'walking-pedestrian-woman.glb', -1.6, -27.2, 0.05, 1.64),
    ('walkman', 'walking-pedestrian-man.glb', 2.3, -25.0, 2.95, 1.78), ('student', 'student-with-backpack.glb', -2.2, -21.4, 0.4, 1.74),
    ('woman', 'chinese-woman-in-casual-clothes.glb', 5.6, -16.0, -1.45, 1.6), ('chinaman', 'chinese-man-in-casual-clothes.glb', -0.9, -12.2, 0.25, 1.73),
    ('tourist', 'tourist-with-camera.glb', 2.4, -7.2, 0.1, 1.7), ('walkman', 'walking-pedestrian-man.glb', -5.0, -3.2, 1.2, 1.78),
    ('walkwoman', 'walking-pedestrian-woman.glb', 4.7, 4.4, -1.15, 1.64), ('elderman', 'elderly-asian-man.glb', -1.2, 9.0, 0.2, 1.68),
    ('woman', 'chinese-woman-in-casual-clothes.glb', -4.6, 17.0, 0.95, 1.62),
]
for i, (pk, fn, px, py, pr, ph) in enumerate(PEOPLE_LIST):
    put_person(pk, fn, px, py, pr, ph)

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
rec = C.finalize(SLUG, '回民街 · 钟鼓楼夜市 (Xi\'an Muslim Quarter / Huimin Street night market)', SOURCES, origin='front',
                 note='112 m night food street along Y, entrance paifang at -Y (plaque 回民街). 14 shopfronts both sides: 1 decimated Megascans scan S2 + 13 mint CC0 shophouses/restaurants; 14 emissive horizontal signs + 14 vertical hanging banners + end plaque 回坊; 28 red lanterns + warm bulbs on 7 strings; 4 wooden market stalls + scanned stove/barrel/crate/pitcher/fish props; stone lions; blue-stone paving with granite centre slabs.')
print('FINALDONE', rec['bytes'], rec['tris'], rec['bbox_m'], flush=True)
if 'norender' in sys.argv:
    sys.exit(0)

# ---------------------------------------------------------------- previews (all night: warm lanterns / signs / steam / crowd)
night_lights = []
for yy in ROW_Y:
    night_lights.append(dict(type='POINT', loc=(0.0, yy, 4.1), energy=700, color=(1.0, 0.56, 0.25), radius=0.6))
for sx in (-1, 1):
    for yy in (-33.0, -21.0, -9.0, 3.0, 15.0):
        night_lights.append(dict(type='SPOT', loc=(sx * 1.3, yy, 0.9), target=(sx * 8.0, yy, 4.2), energy=7500, color=(1.0, 0.60, 0.30), angle=80, blend=0.85, radius=0.7))
    for yy in (-25.0, -34.0, -36.0, 18.0):
        night_lights.append(dict(type='POINT', loc=(sx * 5.0, yy, 2.5), energy=650, color=(1.0, 0.58, 0.28), radius=0.55))
# cart / stall warm cooking lights
for (cx_, cy_, cz_, ce) in [(9.6, -42.4, 2.0, 700), (-4.15, -31.6, 2.2, 650), (4.0, -20.2, 2.2, 600), (-3.9, -8.2, 2.2, 600), (3.8, 3.2, 2.2, 500), (-3.2, 14.5, 2.2, 500)]:
    night_lights.append(dict(type='POINT', loc=(cx_, cy_, cz_), energy=ce, color=(1.0, 0.52, 0.22), radius=0.5))
# paifang / entrance key lights + foreground fill
night_lights.append(dict(type='SPOT', loc=(0.0, -52.5, 1.0), target=(0.0, -46.0, 7.8), energy=16000, color=(1.0, 0.70, 0.40), angle=72, blend=0.85, radius=0.8))
for sx in (-1, 1):
    night_lights.append(dict(type='SPOT', loc=(sx * 7.0, -51.0, 1.0), target=(sx * 6.8, -44.0, 4.5), energy=6500, color=(1.0, 0.68, 0.38), angle=70, blend=0.85, radius=0.7))
night_lights.append(dict(type='SPOT', loc=(-2.0, -55.0, 1.0), target=(-6.0, -44.5, 3.0), energy=5000, color=(1.0, 0.66, 0.36), angle=75, blend=0.9, radius=0.8))
cfg = {
    'night': dict(sun_energy=0.05, sun_rot=(55, 0, 150), sun_color=(0.55, 0.66, 1.0), sky=(0.010, 0.020, 0.052), sky_strength=0.6, exposure=1.45, samples=40,
                  ground=(0.032, 0.033, 0.04), lights=night_lights,
                  views=[('front', (2.2, -60.5, 5.7), (0.0, -13.0, 4.7), 24),
                         ('f34', (15.0, -55.5, 12.8), (0.0, -8.0, 4.0), 25),
                         ('night', (1.2, -58.6, 4.9), (0.0, -12.0, 4.3), 23)]),
}
C.render_previews(SLUG, cfg)
print('ALL DONE in %.0fs' % (time.time() - T0))
