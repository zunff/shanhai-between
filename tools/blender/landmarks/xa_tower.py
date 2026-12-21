# -*- coding: utf-8 -*-
# 西安钟楼 / 鼓楼 — xa_bell_drum_tower.glb (钟楼) and xa_drum_tower.glb (鼓楼).
# Square/rectangular grey-brick podium with arched cross-tunnels + balustrade, red column veranda + tiled lower eave,
# double-eave timber tower (mint.cc CC0 palace hall recoloured to grey-green glazed tiles / red columns), gilded finial,
# blue-gold plaques 钟楼 / 鼓楼, red lanterns, stone lions, roundabout paving. Drum tower variant: wider base, big red drum.
# Build: blender -b --factory-startup -P tools/blender/landmarks/xa_tower.py -- [bell|drum|all] [norender]
import bpy, math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xa_common as C

T0 = time.time()
M_BRICK = C.pbr('XA_TowerBrick', os.path.join(C.XA_TEX, 'brick_xian_grey.jpg'), os.path.join(C.PH, 'brick_wall_13_nor.jpg'), rough=0.92, normal_strength=1.1)
M_PAVE = C.pbr('XA_Paving', os.path.join(C.PH, 'brick_pavement_02_diff.jpg'), os.path.join(C.PH, 'brick_pavement_02_nor.jpg'), rough=0.86)
M_GRAN = C.pbr('XA_Granite', os.path.join(C.PH, 'granite_tile_diff.jpg'), os.path.join(C.PH, 'granite_tile_nor.jpg'), rough=0.8)
M_TRIM = C.flat('XA_StoneTrim', (0.55, 0.54, 0.50), rough=0.82)
M_TILE = C.pbr('XA_RoofTile', os.path.join(C.XA_TEX, 'roof_tiles_xian.jpg'), os.path.join(C.PH, 'roof_tiles_14_nor.jpg'), rough=0.58)
M_GOLD = C.flat('XA_Gold', (0.86, 0.63, 0.23), rough=0.28, metallic=1.0)
M_BOARD = C.flat('XA_BoardDark', (0.04, 0.035, 0.03), rough=0.55)
M_RED = C.pbr('XA_RedLacquer', os.path.join(C.XA_TEX, 'wood_red_lacquer.jpg'), os.path.join(C.PH, 'dark_wood_nor.jpg'), rough=0.55)
M_DARK = C.flat('XA_Dark', (0.045, 0.04, 0.035), rough=0.9)
M_ASPH = C.flat('XA_Asphalt', (0.045, 0.047, 0.052), rough=0.82)
M_PALACE = os.path.join(C.XA_TEX, 'palace_hall_xian.glb')
M_LION = os.path.join(C.KIT, 'ARCH_StoneLion.glb')
M_LANTERN = os.path.join(C.KIT, 'ARCH_Lantern_Red.glb')
M_LPOST = os.path.join(C.KIT, 'ARCH_LanternPost.glb')
M_FINIAL = os.path.join(C.KIT, 'ARCH_Pagoda_Finial.glb')


def frustum_rect(name, cx, cy, z0, hx0, hy0, z1, hx1, hy1, mat, uv=0.5, uv_off=(0, 0), cap_top=False, thick=0.28):
    """Rectangular hipped eave / roof shell: outer half-extents (hx0,hy0) at z0 -> (hx1,hy1) at z1."""
    uo, vo = uv_off
    b = [(cx - hx0, cy - hy0, z0), (cx + hx0, cy - hy0, z0), (cx + hx0, cy + hy0, z0), (cx - hx0, cy + hy0, z0)]
    t = [(cx - hx1, cy - hy1, z1), (cx + hx1, cy - hy1, z1), (cx + hx1, cy + hy1, z1), (cx - hx1, cy + hy1, z1)]
    verts = b + t; faces = []; uvs = []
    slx = (hx0 + hx1) * 0.5; sly = (hy0 + hy1) * 0.5
    data = [((0, 1, 5, 4), [(-slx, z0), (slx, z0), (slx, z1), (-slx, z1)]),
            ((2, 3, 7, 6), [(slx, z0), (-slx, z0), (-slx, z1), (slx, z1)]),
            ((3, 0, 4, 7), [(sly, z0), (-sly, z0), (-sly, z1), (sly, z1)]),
            ((1, 2, 6, 5), [(-sly, z0), (sly, z0), (sly, z1), (-sly, z1)])]
    for idx, quv in data:
        faces.append(idx); uvs.append([(u * uv + uo, v * uv + vo) for u, v in quv])
    if cap_top:
        faces.append((4, 5, 6, 7)); uvs.append([(x * uv, y * uv) for x, y, _ in t])
    return C.new_obj(name, verts, faces, uvs, mat)


def arch_ring(name, cx, r, spring, y_face, band=0.55, depth=0.26, front=True, N=14, axis='y'):
    """Stone archivolt + jambs on a face at y=y_face (axis 'y': front/back faces at y const), or rotated for x faces."""
    verts, faces, uvs = [], [], []
    y = y_face - (depth if front else -depth)
    def P(x, z): verts.append((x, y, z)); return len(verts) - 1
    for k in range(N):
        a0 = math.pi - math.pi * k / N; a1 = math.pi - math.pi * (k + 1) / N
        p = lambda a, rr: (cx + rr * math.cos(a), spring + rr * math.sin(a))
        i0 = P(*p(a0, r)); i1 = P(*p(a1, r)); o1 = P(*p(a1, r + band)); o0 = P(*p(a0, r + band))
        faces.append((i0, i1, o1, o0) if front else (i0, o0, o1, i1)); uvs.append([(0, 0), (1, 0), (1, 1), (0, 1)])
    ob = C.new_obj(name, verts, faces, uvs, M_TRIM)
    for sgn in (-1, 1):
        C.box(name + '_jamb', cx + sgn * (r + band / 2), y_face - (depth / 2 if front else -depth / 2), spring / 2, band, depth, spring, M_TRIM, uv=0.5)
    return ob


def lantern(x, y, z_bottom, h=1.75, name='lant'):
    return C.place_asset(M_LANTERN, loc=(x, y, z_bottom), fit_h=h, name=name)


def balustrade(x0, x1, y0, y1, z, skip=()):
    """Stone balustrade around rectangle [x0,x1]x[y0,y1] at height z, posts every ~2.3 m with top/mid rails. skip: list of ('front'|'back'|'left'|'right', a0, a1)."""
    def skipped(side, a, b):
        m = (a + b) / 2
        return any(s == side and g0 < m < g1 for s, g0, g1 in skip)
    def run(side, a0, a1, fixed):
        n = max(1, int(round((a1 - a0) / 2.3)))
        pts = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
        for i, a in enumerate(pts):
            aa = min(max(a, a0 + 0.13), a1 - 0.13)
            if side in ('front', 'back'):
                C.box('bpost', aa, fixed, z + 0.58, 0.26, 0.26, 1.16, M_TRIM, uv=0.6); C.box('bcap', aa, fixed, z + 1.20, 0.36, 0.36, 0.16, M_GRAN, uv=0.6); C.cyl('bcapg', aa, fixed, z + 1.28, z + 1.50, 0.15, M_TRIM, seg=8, r_top=0.03)
            else:
                C.box('bpost', fixed, aa, z + 0.58, 0.26, 0.26, 1.16, M_TRIM, uv=0.6); C.box('bcap', fixed, aa, z + 1.20, 0.36, 0.36, 0.16, M_GRAN, uv=0.6); C.cyl('bcapg', fixed, aa, z + 1.28, z + 1.50, 0.15, M_TRIM, seg=8, r_top=0.03)
        for a, b in zip(pts[:-1], pts[1:]):
            if skipped(side, a, b): continue
            if side in ('front', 'back'):
                C.box('brail', (a + b) / 2, fixed, z + 0.98, b - a, 0.17, 0.16, M_TRIM, uv=0.6); C.box('brail2', (a + b) / 2, fixed, z + 0.52, b - a, 0.12, 0.12, M_TRIM, uv=0.6)
                for k in range(1, 4):
                    xx = a + (b - a) * k / 4
                    C.box('bbal', xx, fixed, z + 0.74, 0.10, 0.12, 0.44, M_TRIM, uv=0.6)
            else:
                C.box('brail', fixed, (a + b) / 2, z + 0.98, 0.17, b - a, 0.16, M_TRIM, uv=0.6); C.box('brail2', fixed, (a + b) / 2, z + 0.52, 0.12, b - a, 0.12, M_TRIM, uv=0.6)
                for k in range(1, 4):
                    yy = a + (b - a) * k / 4
                    C.box('bbal', fixed, yy, z + 0.74, 0.12, 0.10, 0.44, M_TRIM, uv=0.6)
    # perimeter segments
    for side, a0, a1, fixed in [('front', x0, x1, y0), ('back', x0, x1, y1), ('left', y0, y1, x0), ('right', y0, y1, x1)]:
        # split runs around skipped intervals
        segs = [(a0, a1)]
        for s, g0, g1 in skip:
            if s != side: continue
            new = []
            for (p, q) in segs:
                if g1 <= p or g0 >= q: new.append((p, q)); continue
                if g0 > p: new.append((p, g0))
                if g1 < q: new.append((g1, q))
            segs = new
        for (p, q) in segs:
            if q - p > 0.3: run(side, p, q, fixed)


def build_tower(kind):
    """kind: 'bell' -> xa_bell_drum_tower.glb (钟楼); 'drum' -> xa_drum_tower.glb (鼓楼)."""
    C.reset()
    for m in list(C._MAT_CACHE.keys()):
        if False: pass
    # NOTE: C.reset() clears _MAT_CACHE; materials defined at module import are invalid -> rebuild them here.
    global M_BRICK, M_PAVE, M_GRAN, M_TRIM, M_TILE, M_GOLD, M_BOARD, M_RED, M_DARK, M_ASPH
    M_BRICK = C.pbr('XA_TowerBrick', os.path.join(C.XA_TEX, 'brick_xian_grey.jpg'), os.path.join(C.PH, 'brick_wall_13_nor.jpg'), rough=0.92, normal_strength=1.1)
    M_PAVE = C.pbr('XA_Paving', os.path.join(C.PH, 'brick_pavement_02_diff.jpg'), os.path.join(C.PH, 'brick_pavement_02_nor.jpg'), rough=0.86)
    M_GRAN = C.pbr('XA_Granite', os.path.join(C.PH, 'granite_tile_diff.jpg'), os.path.join(C.PH, 'granite_tile_nor.jpg'), rough=0.8)
    M_TRIM = C.flat('XA_StoneTrim', (0.55, 0.54, 0.50), rough=0.82)
    M_TILE = C.pbr('XA_RoofTile', os.path.join(C.XA_TEX, 'roof_tiles_xian.jpg'), os.path.join(C.PH, 'roof_tiles_14_nor.jpg'), rough=0.58)
    M_GOLD = C.flat('XA_Gold', (0.86, 0.63, 0.23), rough=0.28, metallic=1.0)
    M_BOARD = C.flat('XA_BoardDark', (0.04, 0.035, 0.03), rough=0.55)
    M_RED = C.pbr('XA_RedLacquer', os.path.join(C.XA_TEX, 'wood_red_lacquer.jpg'), os.path.join(C.PH, 'dark_wood_nor.jpg'), rough=0.55)
    M_DARK = C.flat('XA_Dark', (0.045, 0.04, 0.035), rough=0.9)
    M_ASPH = C.flat('XA_Asphalt', (0.045, 0.047, 0.052), rough=0.82)

    if kind == 'bell':
        slug, title, plaque_tex, chinese = 'xa_bell_drum_tower', '西安钟楼 · Bell Tower of Xi\'an', 'plaque_zhonglou.jpg', '钟楼'
        HX, HY, BH, BT = 17.5, 17.5, 9.2, 4.5           # podium half extents, height, wall thickness
        AW, SP, RING = 6.0, 4.0, 0.56                 # arch width, spring height, ring band
        COLX, COLY = 14.3, 14.3                       # column ring half extents
        EAVE = (19.2, 19.2, 10.9, 10.9, 3.70)         # outer hx,hy -> top hx,hy, rise
        HALL_W, HALL_D, HALL_H = 20.6, 20.6, 13.2
        FIN_H = 4.3
    else:
        slug, title, plaque_tex, chinese = 'xa_drum_tower', '西安鼓楼 · Drum Tower of Xi\'an', 'plaque_gulou.jpg', '鼓楼'
        HX, HY, BH, BT = 26.0, 19.0, 9.2, 4.6
        AW, SP, RING = 6.4, 4.1, 0.58
        COLX, COLY = 19.0, 12.2
        EAVE = (23.6, 16.8, 13.8, 10.0, 3.70)
        HALL_W, HALL_D, HALL_H = 26.4, 17.6, 13.4
        FIN_H = 4.2

    # ---- ground: asphalt apron + granite/paving roundabout
    G = max(HX, HY) + 26.0
    C.box('asphalt_apron', 0, 0, -0.32, 2 * G + 40, 2 * G + 40, 0.34, M_ASPH, uv=0.1)
    C.cyl('roundabout_curb', 0, 0, -0.15, 0.10, max(HX, HY) + 9.0, M_GRAN, seg=64, uv=0.25)
    C.cyl('roundabout_plaza', 0, 0, 0.10, 0.18, max(HX, HY) + 8.4, M_PAVE, seg=64, uv=0.25)
    ZP = 0.18
    # ---- podium: plinth, front/back walls with arched tunnel, side walls with arched tunnel (cross passages)
    C.box('podium_plinth', 0, 0, ZP + 0.55, 2 * HX + 1.8, 2 * HY + 1.8, 1.10, M_BRICK, uv=1 / 3.2)
    for sgn, yy in ((-1, -HY), (1, HY - BT)):
        C.wall_arch('podium_fb%d' % sgn, -HX, HX, ZP, ZP + BH, yy, yy + BT, [(0.0, AW, SP)], M_BRICK, uv=1 / 3.2, uv_off=(0.11 * sgn, 0.07), seg=14)
        yf = (yy if sgn < 0 else yy + BT)
        arch_ring('ring_fb%d' % sgn, 0.0, AW / 2, SP, yf, band=RING, depth=0.26, front=(sgn < 0), N=14)
    # side walls: built along X (thickness in Y) then rotated +-90 deg; shortened so no coplanar ends with front/back walls
    SY = HY - BT - 0.25
    for sgn in (-1, 1):
        ob = C.wall_arch('podium_side%d' % sgn, -SY, SY, ZP, ZP + BH, -BT / 2, BT / 2, [(0.0, AW * 0.94, SP - 0.2)], M_BRICK, uv=1 / 3.2, uv_off=(0.23, 0.13 + 0.05 * sgn), seg=14)
        C.rot_obj_about(ob, sgn * math.pi / 2)
        dx = sgn * (HX - BT / 2)
        for v in ob.data.vertices: v.co.x += dx
        ob.data.update()
        rg = arch_ring('ring_s%d' % sgn, 0.0, AW * 0.47, SP - 0.2, 0.0, band=RING * 0.92, depth=0.26, front=True, N=14)
        C.rot_obj_about(rg, sgn * math.pi / 2)
        for v in rg.data.vertices: v.co.x += dx
        rg.data.update()
        for v in bpy.data.objects[[o.name for o in bpy.data.objects].index([o.name for o in bpy.data.objects if o.name == rg.name][0])].data.vertices: pass
    # pedestrian paving strips through the tunnels
    C.box('tunnel_pave_ns', 0, 0, ZP + 0.05, AW, 2 * HY + 0.3, 0.10, M_PAVE, uv=1 / 2.4)
    C.box('tunnel_pave_ew', 0, 0, ZP + 0.055, 2 * HX + 0.3, AW * 0.9, 0.09, M_GRAN, uv=1 / 2.4)
    # cornice + terrace slab + paving
    C.box('podium_cornice', 0, 0, ZP + BH - 0.20, 2 * HX + 0.9, 2 * HY + 0.9, 0.42, M_BRICK, uv=1 / 3.2)
    C.box('terrace_slab', 0, 0, ZP + BH + 0.12, 2 * HX - 0.2, 2 * HY - 0.2, 0.26, M_GRAN, uv=1 / 2.4)   # top = ZP+BH+0.25
    ZT = ZP + BH + 0.25
    C.box('terrace_pave', 0, 0, ZT + 0.03, 2 * HX - 1.1, 2 * HY - 1.1, 0.08, M_PAVE, uv=1 / 2.6)
    ZT2 = ZT + 0.07
    # balustrade
    balustrade(-HX + 0.55, HX - 0.55, -HY + 0.55, HY - 0.55, ZT2)

    # ---- veranda: red columns + gold capitals + ring beam
    cxs = [COLX - 2 * COLX * i / 6 for i in range(7)] if kind == 'bell' else [COLX - 2 * COLX * i / 6 for i in range(7)]
    cys = [0.0] if kind == 'bell' else [COLY - 2 * COLY * i / 4 for i in range(5)]
    col_pts = [(x, COLY) for x in cxs] + [(x, -COLY) for x in cxs] + [(COLX, y) for y in cys if abs(y) < COLY - 0.1] + [(-COLX, y) for y in cys if abs(y) < COLY - 0.1]
    CH = 6.0
    for (x, y) in col_pts:
        C.cyl('col', x, y, ZT2, ZT2 + CH, 0.34, M_RED, seg=12, r_top=0.30, uv=0.6)
        C.cyl('col_base', x, y, ZT2, ZT2 + 0.28, 0.48, M_TRIM, seg=12, r_top=0.40, uv=0.6)
        C.cyl('col_cap', x, y, ZT2 + CH - 0.26, ZT2 + CH, 0.44, M_GOLD, seg=12, uv=0.6)
    ZB = ZT2 + CH
    # ring beam (red lacquer) under the eave + lower bracket band (gold)
    C.box('beam_f', 0, -COLY, ZB + 0.28, 2 * COLX + 0.7, 0.42, 0.56, M_RED, uv=0.7)
    C.box('beam_b', 0, COLY, ZB + 0.28, 2 * COLX + 0.7, 0.42, 0.56, M_RED, uv=0.7)
    for sx in (-1, 1):
        C.box('beam_s', sx * COLX, 0, ZB + 0.28, 0.42, 2 * COLY + 0.7, 0.56, M_RED, uv=0.7)
    C.box('beam_gold_f', 0, -COLY, ZB + 0.60, 2 * COLX + 0.3, 0.30, 0.10, M_GOLD, uv=0.5)
    C.box('beam_gold_b', 0, COLY, ZB + 0.60, 2 * COLX + 0.3, 0.30, 0.10, M_GOLD, uv=0.5)
    for sx in (-1, 1):
        C.box('beam_gold_s', sx * COLX, 0, ZB + 0.60, 0.30, 2 * COLY + 0.3, 0.10, M_GOLD, uv=0.5)
    # ---- lower eave (tiled skirt) + soffit + hall + finial
    ex0, ey0, ex1, ey1, erise = EAVE
    ze = ZB + 0.62
    # lacquered timber soffit closing the veranda from below (so the eave underside / hall base are hidden)
    C.box('soffit', 0, 0, ze - 0.10, 2 * ex1 + 0.4, 2 * ey1 + 0.4, 0.16, M_RED, uv=0.35)
    for sgn in (-1, 1):
        C.box('soffit_gold_y', 0, sgn * (ey1 + 0.18), ze - 0.20, 2 * ex1 + 0.46, 0.10, 0.10, M_GOLD, uv=0.5)
        C.box('soffit_gold_x', sgn * (ex1 + 0.18), 0, ze - 0.20, 0.10, 2 * ey1 + 0.46, 0.10, M_GOLD, uv=0.5)
    frustum_rect('lower_eave', 0, 0, ze - 0.12, ex0, ey0, ze + erise, ex1, ey1, M_TILE, uv=0.55)
    # eave fascia (dark board + gold bead along the outer edge)
    for sgn in (-1, 1):
        C.box('eave_fascia_y', 0, sgn * (ey0 - 0.03), ze - 0.10, 2 * ex0 + 0.16, 0.16, 0.30, M_RED, uv=0.6)
        C.box('eave_fascia_x', sgn * (ex0 - 0.03), 0, ze - 0.10, 0.16, 2 * ey0, 0.30, M_RED, uv=0.6)
    # corner upturn tips on the lower eave
    for sx in (-1, 1):
        for sy in (-1, 1):
            C.box('eave_tip', sx * (ex0 - 0.25), sy * (ey0 - 0.25), ze + 0.06, 0.85, 0.85, 0.34, M_TILE, uv=0.6, rotz=math.pi / 4)
    ZH = ze + erise - 1.32
    C.box('attic', 0, 0, ZH + 0.08, HALL_W * 0.92, HALL_D * 0.92, 0.42, M_RED, uv=0.5)
    C.place_asset(M_PALACE, loc=(0.0, 0.0, ZH + 0.22), stretch=(HALL_W / 1.85, HALL_D / 1.89, HALL_H / 1.14), name='tower_hall')
    ZTOP = ZH + 0.22 + HALL_H
    # gold finial (kit spire, scaled) on the main ridge
    C.cyl('finial_base', 0, 0, ZTOP - 0.95, ZTOP - 0.28, 1.25, M_TILE, seg=16, r_top=0.82, uv=0.4)
    C.cyl('finial_ring', 0, 0, ZTOP - 0.28, ZTOP - 0.10, 0.78, M_GOLD, seg=16, uv=0.4)
    C.place_asset(M_FINIAL, loc=(0.0, 0.0, ZTOP - 0.34), fit_h=4.0, name='finial')

    # ---- plaque (blue board, gold KaiTi text) hung on the veranda front between the centre columns
    plq_z = ZT2 + 2.75
    plq_y = -COLY - 0.36
    pw, ph = (4.6, 1.75) if kind == 'bell' else (4.9, 1.85)
    C.box('plaque_board', 0, plq_y, plq_z, pw + 0.24, 0.20, ph + 0.24, M_BOARD, uv=0.6)
    for dz in (-(ph / 2 + 0.10), (ph / 2 + 0.10)):
        C.box('plq_fr_h', 0, plq_y - 0.11, plq_z + dz, pw + 0.36, 0.10, 0.12, M_GOLD, uv=0.5)
    for dx in (-(pw / 2 + 0.11), (pw / 2 + 0.11)):
        C.box('plq_fr_v', dx, plq_y - 0.11, plq_z, 0.12, 0.10, ph + 0.24, M_GOLD, uv=0.5)
    C.box('plq_hanger_l', -(pw * 0.32), plq_y, plq_z + ph / 2 + 0.45, 0.08, 0.08, 0.72, M_GOLD, uv=0.5)
    C.box('plq_hanger_r', (pw * 0.32), plq_y, plq_z + ph / 2 + 0.45, 0.08, 0.08, 0.72, M_GOLD, uv=0.5)
    C.text_plane('plaque_text', '', pw, ph, (0, plq_y - 0.135, plq_z), C.pbr('XA_Plaque_' + kind, os.path.join(C.XA_TEX, plaque_tex), rough=0.45))

    # ---- red lanterns hung between the veranda columns (front + sides)
    ncol = len(cxs)
    for i in range(0, ncol - 1, 1):
        if i == 0 or i == ncol - 2:
            lx = (cxs[i] + cxs[i + 1]) / 2
            if abs(lx) > plq_w / 2 + 0.8 if False else True:
                lantern(lx, -COLY - 0.05, ZB - 1.25, 1.65, 'lant_f')
    for i in range(0, len(cys) - 1, 2):
        ly = (cys[i] + cys[i + 1]) / 2
        for sx in (-1, 1): lantern(sx * (COLX + 0.05), ly, ZB - 1.25, 1.65, 'lant_s')

    # ---- stone lions on the roundabout, front-left/right
    for sx in (-1, 1):
        lx = sx * (5.6 if kind == 'bell' else 7.2); ly = -(HY + 4.6)
        C.box('lion_ped', lx, ly, 0.55, 2.0, 2.0, 0.75, M_GRAN, uv=1 / 2.2)
        C.box('lion_pedcap', lx, ly, 1.00, 2.16, 2.16, 0.16, M_TRIM, uv=0.6)
        C.place_asset(M_LION, loc=(lx, ly, 1.08), fit_h=2.65, name='lion')

    # ---- extra kit details: lamp posts around the roundabout (4) + big red drum on the terrace for 鼓楼
    r_l = max(HX, HY) + 6.2
    for sx, sy in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
        C.place_asset(M_LPOST, loc=(sx * (HX * 0.82), sy * (HY + 5.6), 0.18), fit_h=3.6, name='lpost')
    if kind == 'drum':
        # big red drum on a lacquer stand at the front of the terrace (between columns, off-centre left)
        dx, dy, dz = -8.2, -COLY + 1.0, ZT2
        C.box('drum_stand_l', dx - 0.8, dy, dz + 0.35, 0.24, 1.1, 0.70, M_RED, uv=0.6)
        C.box('drum_stand_r', dx + 0.8, dy, dz + 0.35, 0.24, 1.1, 0.70, M_RED, uv=0.6)
        C.box('drum_stand_b', dx, dy, dz + 0.70, 1.9, 0.9, 0.20, M_RED, uv=0.6)
        C.cyl('big_drum', dx, dy, dz + 0.80, dz + 2.10, 0.95, M_RED, seg=24, r_top=0.88, uv=0.6)
        for zz in (dz + 0.92, dz + 1.98):
            C.cyl('drum_band', dx, dy, zz, zz + 0.10, 0.985 if zz < dz + 1.5 else 0.92, M_GOLD, seg=24, uv=0.6)
        C.cyl('drum_skin', dx, dy, dz + 2.10, dz + 2.16, 0.86, M_TRIM, seg=24, uv=0.5)

    # ---------- finalize
    if kind == 'bell':
        srcs = ['mint.gg CC0 chinese-palace-hall (recoloured: grey-green glazed roof tiles, red columns, grey stone base) as the double-eave timber tower',
                'ARCH_Pagoda_Finial.glb, ARCH_StoneLion.glb, ARCH_Lantern_Red.glb, ARCH_LanternPost.glb (project self-built arch kit)',
                'Poly Haven CC0 PBR: brick_wall_13 (grey Xi\'an brick), brick_pavement_02, granite_tile, roof_tiles_14, dark_wood',
                'Generated: plaque "钟楼" (Pillow + KaiTi). Procedural structure: 35x35x9.2 m brick podium + 4 arched cross-tunnels + stone archivolts, stone balustrade, red column veranda, tiled lower eave, roundabout.',
                'Reference photos: intoTravelChina / TravelChinaGuide / Odynovo (see docs/landmark_refs/xian/SOURCES.md)']
        note = 'Xi\'an Bell Tower: 35 m square grey-brick podium, 9.2 m high, four arched passages + stone archivolts, stone balustrade; red-column veranda with tiled lower eave; double-eave tower with grey-green glazed roofs; gilded finial (35.6 m total); blue-gold plaque 钟楼; red lanterns, stone lions, roundabout.'
    else:
        srcs = ['mint.gg CC0 chinese-palace-hall (recoloured) as the double-eave timber tower',
                'ARCH_Pagoda_Finial.glb, ARCH_StoneLion.glb, ARCH_Lantern_Red.glb, ARCH_LanternPost.glb (project self-built arch kit)',
                'Poly Haven CC0 PBR: brick_wall_13, brick_pavement_02, granite_tile, roof_tiles_14, dark_wood',
                'Generated: plaque "鼓楼", procedural big red drum on lacquer stand. Procedural structure: 52x38x9.2 m brick podium + arched passages, balustrade, veranda columns, tiled lower eave, roundabout.',
                'Reference photos: LocationScout drum-tower night photo (see docs/landmark_refs/xian/SOURCES.md)']
        note = 'Xi\'an Drum Tower: 52x38 m grey-brick podium, 9.2 m high, with arched passages, balustrade; red-column veranda + tiled lower eave; double-eave tower with grey-green glazed roofs, gilded finial; blue-gold plaque 鼓楼; big red drum on lacquer stand; red lanterns, stone lions, roundabout.'
    rec = C.finalize(slug, title, srcs, note=note)
    return rec


if __name__ == '__main__':
    which = 'all'
    for a in sys.argv[1:]:
        if a in ('bell', 'drum', 'all'): which = a
    kinds = ['bell', 'drum'] if which == 'all' else [which]
    recs = {}
    for k in kinds:
        recs[k] = build_tower(k)
    if 'norender' in sys.argv:
        sys.exit(0)
    # ---------------- previews
    for k in kinds:
        rec = recs[k]
        slug = rec['slug']; ctr = [0, 0, rec['bbox_m'][2] / 2]
        night_lights = []
        if k == 'bell':
            for sx in (-1, 1):
                night_lights.append(dict(type='SPOT', loc=(sx * 14.0, -28.0, 1.2), target=(sx * 4.0, 0.0, 30.0), energy=90000, color=(1.0, 0.72, 0.38), angle=40, blend=0.85, radius=0.7))
                night_lights.append(dict(type='SPOT', loc=(sx * 26.0, 4.0, 1.2), target=(sx * 5.0, 0.0, 27.0), energy=60000, color=(1.0, 0.72, 0.38), angle=40, blend=0.85, radius=0.7))
                night_lights.append(dict(type='SPOT', loc=(sx * 22.0, -17.0, 1.2), target=(sx * 7.0, 0.0, 14.0), energy=42000, color=(1.0, 0.74, 0.42), angle=50, blend=0.85, radius=0.7))
                night_lights.append(dict(type='SPOT', loc=(sx * 10.0, 26.0, 1.2), target=(sx * 2.0, 1.0, 28.0), energy=52000, color=(1.0, 0.74, 0.42), angle=40, blend=0.85, radius=0.7))
            night_lights.append(dict(type='SPOT', loc=(0.0, -36.0, 1.2), target=(0.0, 0.0, 30.0), energy=55000, color=(1.0, 0.74, 0.44), angle=42, blend=0.9, radius=0.8))
            night_lights.append(dict(type='SPOT', loc=(0.0, -27.0, 1.2), target=(0.0, 0.0, 12.0), energy=30000, color=(1.0, 0.74, 0.44), angle=64, blend=0.9, radius=0.8))
            v_front = ((0.0, -58.0, 8.2), (0.0, 0.0, 17.8), 27)
            v_f34 = ((36.0, -47.0, 11.0), (0.0, 0.0, 16.8), 29)
            v_night = ((22.0, -47.0, 8.0), (0.0, 0.0, 17.8), 27)
            for sx in (-1, 1):
                for sy in (-1, 1):
                    night_lights.append(dict(type='POINT', loc=(sx * 15.5, sy * 20.5, 4.6), energy=560, color=(1.0, 0.55, 0.24), radius=0.45))
        else:
            for sx in (-1, 1):
                night_lights.append(dict(type='SPOT', loc=(sx * 18.0, -36.0, 1.2), target=(sx * 5.0, 0.0, 30.0), energy=95000, color=(1.0, 0.72, 0.38), angle=42, blend=0.85, radius=0.7))
                night_lights.append(dict(type='SPOT', loc=(sx * 29.0, 4.0, 1.2), target=(sx * 5.0, 0.0, 27.0), energy=62000, color=(1.0, 0.72, 0.38), angle=42, blend=0.85, radius=0.7))
                night_lights.append(dict(type='SPOT', loc=(sx * 26.0, -18.0, 1.2), target=(sx * 8.0, 0.0, 14.0), energy=46000, color=(1.0, 0.74, 0.42), angle=52, blend=0.85, radius=0.7))
                night_lights.append(dict(type='SPOT', loc=(sx * 11.0, 26.0, 1.2), target=(sx * 2.0, 1.0, 28.0), energy=56000, color=(1.0, 0.74, 0.42), angle=42, blend=0.85, radius=0.7))
            night_lights.append(dict(type='SPOT', loc=(0.0, -44.0, 1.2), target=(0.0, 0.0, 30.0), energy=62000, color=(1.0, 0.74, 0.44), angle=42, blend=0.9, radius=0.8))
            night_lights.append(dict(type='SPOT', loc=(0.0, -31.0, 1.2), target=(0.0, 0.0, 12.0), energy=32000, color=(1.0, 0.74, 0.44), angle=64, blend=0.9, radius=0.8))
            v_front = ((0.0, -68.0, 9.0), (0.0, 0.0, 17.2), 27)
            v_f34 = ((44.0, -52.0, 12.0), (0.0, 0.0, 16.2), 29)
            v_night = ((27.0, -55.0, 8.5), (0.0, 0.0, 17.2), 27)
            for sx in (-1, 1):
                for sy in (-1, 1):
                    night_lights.append(dict(type='POINT', loc=(sx * 20.0, sy * 17.0, 4.6), energy=580, color=(1.0, 0.55, 0.24), radius=0.45))
        cfg = {
            'day': dict(sun_energy=4.6, sun_rot=(46, 0, -36), sky=(0.52, 0.64, 0.84), sky_strength=1.15, exposure=0.05, samples=30, ground=(0.16, 0.16, 0.17),
                        views=[('front', *v_front), ('f34', *v_f34)]),
            'night': dict(sun_energy=0.16, sun_rot=(55, 0, 150), sun_color=(0.6, 0.72, 1.0), sky=(0.012, 0.028, 0.07), sky_strength=0.55, exposure=1.18, samples=44,
                          ground=(0.04, 0.045, 0.055), lights=night_lights, views=[('night', *v_night)]),
        }
        C.render_previews(slug, cfg)
    print('ALL DONE in %.0fs' % (time.time() - T0))
