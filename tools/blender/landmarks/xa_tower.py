# -*- coding: utf-8 -*-
# 西安钟楼 / 鼓楼 (round 2) — xa_bell_drum_tower.glb (= xa_zhonglou.glb, 钟楼) and xa_drum_tower.glb (= xa_gulou.glb, 鼓楼).
# Round-2 rework after lead review: taller timber body (~75% of height), THREE stacked grey-green glazed eave tiers
# (large lower eave on red-column veranda + middle eave + upper hip roof from the recoloured palace hall),
# painted green/blue/gold beams, dougong bracket rows, second-storey glowing lattice windows, 平座 balcony balustrade,
# weathered dark-brick base courses / piers / arch rings, plaque 钟楼 / 鼓楼, red lanterns, stone lions, big drum (鼓楼), roundabout.
# Build: blender -b --factory-startup -P tools/blender/landmarks/xa_tower.py -- [bell|drum|all] [norender]
import bpy, math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xa_common as C

T0 = time.time()
# material handles (assigned inside build_tower after C.reset())
M = {}


def setup_mats():
    M.clear()
    M['BRICK'] = C.pbr('XA_TowerBrick', os.path.join(C.XA_TEX, 'brick_xian_grey.jpg'), os.path.join(C.PH, 'brick_wall_13_nor.jpg'), rough=0.92, normal_strength=1.1)
    M['BRICKD'] = C.pbr('XA_TowerBrickDark', os.path.join(C.XA_TEX, 'brick_xian_dark.jpg'), os.path.join(C.PH, 'brick_wall_13_nor.jpg'), rough=0.94, normal_strength=1.15)
    M['PAVE'] = C.pbr('XA_Paving', os.path.join(C.PH, 'brick_pavement_02_diff.jpg'), os.path.join(C.PH, 'brick_pavement_02_nor.jpg'), rough=0.86)
    M['GRAN'] = C.pbr('XA_Granite', os.path.join(C.PH, 'granite_tile_diff.jpg'), os.path.join(C.PH, 'granite_tile_nor.jpg'), rough=0.8)
    M['TRIM'] = C.flat('XA_StoneTrim', (0.56, 0.55, 0.50), rough=0.82)
    M['TILE'] = C.pbr('XA_RoofTile', os.path.join(C.XA_TEX, 'roof_tiles_xian.jpg'), os.path.join(C.PH, 'roof_tiles_14_nor.jpg'), rough=0.55)
    M['GOLD'] = C.flat('XA_Gold', (0.88, 0.66, 0.25), rough=0.26, metallic=1.0)
    M['BOARD'] = C.flat('XA_BoardDark', (0.035, 0.035, 0.05), rough=0.5)
    M['RED'] = C.pbr('XA_RedLacquer', os.path.join(C.XA_TEX, 'wood_red_lacquer.jpg'), os.path.join(C.PH, 'dark_wood_nor.jpg'), rough=0.5)
    M['GREEN'] = C.flat('XA_PaintedGreen', (0.030, 0.19, 0.15), rough=0.48)
    M['BLUE'] = C.flat('XA_PaintedBlue', (0.025, 0.075, 0.19), rough=0.48)
    M['WIN'] = C.flat('XA_WindowDark', (0.020, 0.032, 0.040), rough=0.3)
    M['WINGLOW'] = C.glow('XA_WindowGlow', (1.0, 0.60, 0.27), strength=3.2, base=(0.22, 0.11, 0.04))
    M['DARK'] = C.flat('XA_Dark', (0.045, 0.04, 0.035), rough=0.9)
    M['ASPH'] = C.flat('XA_Asphalt', (0.045, 0.047, 0.052), rough=0.82)


PALACE = os.path.join(C.XA_TEX, 'palace_hall_xian.glb')
LION = os.path.join(C.KIT, 'ARCH_StoneLion.glb')
LANTERN = os.path.join(C.KIT, 'ARCH_Lantern_Red.glb')
LPOST = os.path.join(C.KIT, 'ARCH_LanternPost.glb')
FINIAL = os.path.join(C.KIT, 'ARCH_Pagoda_Finial.glb')


def frustum_rect(name, cx, cy, z0, hx0, hy0, z1, hx1, hy1, mat, uv=0.5, uv_off=(0, 0), cap_top=False):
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


def ring4(name, hx, hy, thick, z0, z1, mat, uv=0.5, uv_off=(0, 0)):
    """Rectangular ring of 4 boxes: outer half-extents hx,hy; wall thickness 'thick' inward; z0..z1."""
    C.box(name + '_f', 0, -(hy - thick / 2), (z0 + z1) / 2, 2 * hx, thick, z1 - z0, mat, uv=uv, uv_off=(uv_off[0], uv_off[1]))
    C.box(name + '_b', 0, (hy - thick / 2), (z0 + z1) / 2, 2 * hx, thick, z1 - z0, mat, uv=uv, uv_off=(uv_off[0] + 0.17, uv_off[1] + 0.11))
    C.box(name + '_l', -(hx - thick / 2), 0, (z0 + z1) / 2, thick, 2 * (hy - thick), z1 - z0, mat, uv=uv, uv_off=(uv_off[0] + 0.31, uv_off[1] + 0.23))
    C.box(name + '_r', (hx - thick / 2), 0, (z0 + z1) / 2, thick, 2 * (hy - thick), z1 - z0, mat, uv=uv, uv_off=(uv_off[0] + 0.43, uv_off[1] + 0.37))


def arch_ring(name, r, spring, y_face, band=0.56, depth=0.28, front=True, N=14, z_base=0.0):
    verts, faces, uvs = [], [], []
    y = y_face - (depth if front else -depth)
    def P(x, z): verts.append((x, y, z)); return len(verts) - 1
    for k in range(N):
        a0 = math.pi - math.pi * k / N; a1 = math.pi - math.pi * (k + 1) / N
        p = lambda a, rr: (rr * math.cos(a), spring + rr * math.sin(a))
        i0 = P(*p(a0, r)); i1 = P(*p(a1, r)); o1 = P(*p(a1, r + band)); o0 = P(*p(a0, r + band))
        faces.append((i0, i1, o1, o0) if front else (i0, o0, o1, i1)); uvs.append([(0, 0), (1, 0), (1, 1), (0, 1)])
    ob = C.new_obj(name, verts, faces, uvs, M['TRIM'])
    for sgn in (-1, 1):
        C.box(name + '_jamb', sgn * (r + band / 2), y_face - (depth / 2 if front else -depth / 2), z_base + spring / 2, band, depth, spring - z_base, M['TRIM'], uv=0.5)
        C.box(name + '_jambfoot', sgn * (r + band / 2 + 0.05), y_face - (depth / 2 if front else -depth / 2), z_base + 0.30, band + 0.34, depth + 0.16, 0.62, M['GRAN'], uv=1 / 2.0)
    return ob


def balustrade(x0, x1, y0, y1, z):
    def run(side, a0, a1, fixed):
        n = max(1, int(round((a1 - a0) / 2.15)))
        pts = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
        for a in pts:
            aa = min(max(a, a0 + 0.13), a1 - 0.13)
            if side in ('front', 'back'):
                C.box('bpost', aa, fixed, z + 0.58, 0.26, 0.26, 1.16, M['TRIM'], uv=0.6); C.box('bcap', aa, fixed, z + 1.20, 0.36, 0.36, 0.16, M['GRAN'], uv=0.6); C.cyl('bcapg', aa, fixed, z + 1.28, z + 1.50, 0.15, M['TRIM'], seg=8, r_top=0.03)
            else:
                C.box('bpost', fixed, aa, z + 0.58, 0.26, 0.26, 1.16, M['TRIM'], uv=0.6); C.box('bcap', fixed, aa, z + 1.20, 0.36, 0.36, 0.16, M['GRAN'], uv=0.6); C.cyl('bcapg', fixed, aa, z + 1.28, z + 1.50, 0.15, M['TRIM'], seg=8, r_top=0.03)
        for a, b in zip(pts[:-1], pts[1:]):
            if side in ('front', 'back'):
                C.box('brail', (a + b) / 2, fixed, z + 0.98, b - a, 0.17, 0.16, M['TRIM'], uv=0.6); C.box('brail2', (a + b) / 2, fixed, z + 0.52, b - a, 0.12, 0.12, M['TRIM'], uv=0.6)
                for k in range(1, 4):
                    C.box('bbal', a + (b - a) * k / 4, fixed, z + 0.74, 0.10, 0.12, 0.44, M['TRIM'], uv=0.6)
            else:
                C.box('brail', fixed, (a + b) / 2, z + 0.98, 0.17, b - a, 0.16, M['TRIM'], uv=0.6); C.box('brail2', fixed, (a + b) / 2, z + 0.52, 0.12, b - a, 0.12, M['TRIM'], uv=0.6)
                for k in range(1, 4):
                    C.box('bbal', fixed, a + (b - a) * k / 4, z + 0.74, 0.12, 0.10, 0.44, M['TRIM'], uv=0.6)
    for side, a0, a1, fixed in [('front', x0, x1, y0), ('back', x0, x1, y1), ('left', y0, y1, x0), ('right', y0, y1, x1)]:
        run(side, a0, a1, fixed)


def lantern(x, y, z_bottom, h=1.6, name='lant'):
    return C.place_asset(LANTERN, loc=(x, y, z_bottom), fit_h=h, name=name)


def window_panel(cx, cy, zc, face, w=1.5, h=1.75):
    """Glowing lattice window on a 2nd-storey face; (cx,cy) = centre of the face (only the perpendicular coord is used)."""
    g = 0.05
    if face == 'front':
        C.box('win_bg', cx, cy - g, zc, w + 0.30, 0.10, h + 0.30, M['WIN'], uv=0.5)
        C.box('win_glow', cx, cy - g - 0.06, zc, w - 0.16, 0.05, h - 0.14, M['WINGLOW'], uv=0.5)
        for dz in (-(h + 0.36) / 2, (h + 0.36) / 2): C.box('win_fr_h', cx, cy - g - 0.06, zc + dz, w + 0.42, 0.10, 0.11, M['GOLD'], uv=0.5)
        for dx in (-(w + 0.36) / 2, (w + 0.36) / 2): C.box('win_fr_v', cx + dx, cy - g - 0.06, zc, 0.11, 0.10, h + 0.42, M['GOLD'], uv=0.5)
        for dx in (-w / 6, w / 6): C.box('win_mul', cx + dx, cy - g - 0.095, zc, 0.07, 0.05, h - 0.14, M['RED'], uv=0.5)
        for dz in (-h / 6, h / 6): C.box('win_mulh', cx, cy - g - 0.095, zc + dz, w - 0.16, 0.05, 0.07, M['RED'], uv=0.5)
    elif face == 'back':
        C.box('win_bg', cx, cy + g, zc, w + 0.30, 0.10, h + 0.30, M['WIN'], uv=0.5)
        C.box('win_glow', cx, cy + g + 0.06, zc, w - 0.16, 0.05, h - 0.14, M['WINGLOW'], uv=0.5)
        for dz in (-(h + 0.36) / 2, (h + 0.36) / 2): C.box('win_fr_h', cx, cy + g + 0.06, zc + dz, w + 0.42, 0.10, 0.11, M['GOLD'], uv=0.5)
        for dx in (-(w + 0.36) / 2, (w + 0.36) / 2): C.box('win_fr_v', cx + dx, cy + g + 0.06, zc, 0.11, 0.10, h + 0.42, M['GOLD'], uv=0.5)
        for dx in (-w / 6, w / 6): C.box('win_mul', cx + dx, cy + g + 0.095, zc, 0.07, 0.05, h - 0.14, M['RED'], uv=0.5)
        for dz in (-h / 6, h / 6): C.box('win_mulh', cx, cy + g + 0.095, zc + dz, w - 0.16, 0.05, 0.07, M['RED'], uv=0.5)
    elif face == 'left':
        C.box('win_bg', cx - g, cy, zc, 0.10, w + 0.30, h + 0.30, M['WIN'], uv=0.5)
        C.box('win_glow', cx - g - 0.06, cy, zc, 0.05, w - 0.16, h - 0.14, M['WINGLOW'], uv=0.5)
        for dz in (-(h + 0.36) / 2, (h + 0.36) / 2): C.box('win_fr_h', cx - g - 0.06, cy, zc + dz, 0.10, w + 0.42, 0.11, M['GOLD'], uv=0.5)
        for dy in (-(w + 0.36) / 2, (w + 0.36) / 2): C.box('win_fr_v', cx - g - 0.06, cy + dy, zc, 0.10, 0.11, h + 0.42, M['GOLD'], uv=0.5)
        for dy in (-w / 6, w / 6): C.box('win_mul', cx - g - 0.095, cy + dy, zc, 0.05, 0.07, h - 0.14, M['RED'], uv=0.5)
        for dz in (-h / 6, h / 6): C.box('win_mulh', cx - g - 0.095, cy, zc + dz, 0.05, w - 0.16, 0.07, M['RED'], uv=0.5)
    else:
        C.box('win_bg', cx + g, cy, zc, 0.10, w + 0.30, h + 0.30, M['WIN'], uv=0.5)
        C.box('win_glow', cx + g + 0.06, cy, zc, 0.05, w - 0.16, h - 0.14, M['WINGLOW'], uv=0.5)
        for dz in (-(h + 0.36) / 2, (h + 0.36) / 2): C.box('win_fr_h', cx + g + 0.06, cy, zc + dz, 0.10, w + 0.42, 0.11, M['GOLD'], uv=0.5)
        for dy in (-(w + 0.36) / 2, (w + 0.36) / 2): C.box('win_fr_v', cx + g + 0.06, cy + dy, zc, 0.10, 0.11, h + 0.42, M['GOLD'], uv=0.5)
        for dy in (-w / 6, w / 6): C.box('win_mul', cx + g + 0.095, cy + dy, zc, 0.05, 0.07, h - 0.14, M['RED'], uv=0.5)
        for dz in (-h / 6, h / 6): C.box('win_mulh', cx + g + 0.095, cy, zc + dz, 0.05, w - 0.16, 0.07, M['RED'], uv=0.5)


def dougong_row(name, hx, hy, z, spacing=1.45, face_all=True):
    """Row of painted bracket sets (dougong) around a rectangle of outer half extents hx,hy at height z (bottom)."""
    def block(x, y, rot=0.0):
        C.box(name + '_a', x, y, z + 0.16, 0.42, 0.42, 0.32, M['GREEN'], uv=0.6, rotz=rot)
        C.box(name + '_b', x, y, z + 0.38, 0.66, 0.54, 0.14, M['RED'], uv=0.6, rotz=rot)
        C.box(name + '_c', x, y, z + 0.49, 0.84, 0.62, 0.10, M['GOLD'], uv=0.6, rotz=rot)
    nx = max(2, int(round(2 * hx / spacing)))
    for i in range(nx + 1):
        x = -hx + 2 * hx * i / nx
        block(x, -hy); block(x, hy)
    ny = max(2, int(round(2 * (hy - 0.7) / spacing)))
    for i in range(1, ny):
        y = -hy + 2 * hy * i / ny
        if abs(y) < hy - 0.55:
            block(-hx, y); block(hx, y)


def build_tower(kind):
    C.reset(); setup_mats()
    if kind == 'bell':
        slug, title, plaque_tex = 'xa_bell_drum_tower', '西安钟楼 · Bell Tower of Xi\'an', 'plaque_zhonglou.jpg'
        HX, HY, BH, BT = 17.5, 17.5, 8.6, 4.5
        AW, SP, RING = 6.0, 4.0, 0.56
        CORE = (10.3, 10.3); COL = (12.6, 12.6)
        EAVE = (14.9, 14.9, 9.3, 9.3, 3.50)
        S2 = (9.4, 8.6); BAL = (10.5, 9.9)
        HALL = (21.4, 21.4, 12.4)
        PW, PH = 4.4, 1.72
        EXTRA = 23.0
    else:
        slug, title, plaque_tex = 'xa_drum_tower', '西安鼓楼 · Drum Tower of Xi\'an', 'plaque_gulou.jpg'
        HX, HY, BH, BT = 26.0, 19.0, 8.6, 4.6
        AW, SP, RING = 6.4, 4.1, 0.58
        CORE = (15.6, 8.8); COL = (19.6, 12.6)
        EAVE = (21.6, 14.6, 14.2, 9.0, 3.50)
        S2 = (13.0, 8.2); BAL = (14.0, 9.6)
        HALL = (30.0, 21.6, 12.6)
        PW, PH = 4.8, 1.82
        EXTRA = 25.0
    # ---------------- ground
    G = max(HX, HY) + EXTRA
    C.box('asphalt_apron', 0, 0, -0.34, 2 * G + 44, 2 * G + 44, 0.34, M['ASPH'], uv=0.1)   # top -0.17
    C.cyl('roundabout_curb', 0, 0, -0.17, 0.05, max(HX, HY) + 9.6, M['GRAN'], seg=72, uv=0.25)
    C.cyl('roundabout_plaza', 0, 0, -0.02, 0.07, max(HX, HY) + 8.9, M['PAVE'], seg=72, uv=0.25)
    C.cyl('roundabout_inner', 0, 0, 0.07, 3.0, 0.001, M['PAVE'], seg=8, uv=0.25) if False else None
    ZT = BH + 0.30          # terrace walking surface
    # ---------------- podium: arch walls, weathered piers / bands, arch rings, cornice, terrace, balustrade
    for sgn, yy in ((-1, -HY), (1, HY - BT)):
        C.wall_arch('pod_fb%d' % sgn, -HX, HX, 0.0, BH, yy, yy + BT, [(0.0, AW, SP)], M['BRICK'], uv=1 / 3.0, uv_off=(0.11 * sgn, 0.07), seg=16)
        yf = (yy if sgn < 0 else yy + BT)
        arch_ring('ring_fb%d' % sgn, AW / 2, SP, yf, band=RING, depth=0.28, front=(sgn < 0))
    SY = HY - BT - 0.25
    for sgn in (-1, 1):
        ob = C.wall_arch('pod_side%d' % sgn, -SY, SY, 0.0, BH, -BT / 2, BT / 2, [(0.0, AW * 0.94, SP - 0.2)], M['BRICK'], uv=1 / 3.0, uv_off=(0.23, 0.13 + 0.05 * sgn), seg=16)
        C.rot_obj_about(ob, sgn * math.pi / 2)
        dx = sgn * (HX - BT / 2)
        for v in ob.data.vertices: v.co.x += dx
        ob.data.update()
        rg = arch_ring('ring_s%d' % sgn, AW * 0.47, SP - 0.2, 0.0, band=RING * 0.92, depth=0.28, front=True)
        C.rot_obj_about(rg, sgn * math.pi / 2)
        for v in rg.data.vertices: v.co.x += dx
        rg.data.update()
        # rotated jambs / arch ring: fix jambs generated unrotated inside arch_ring (they are children of its name)
        C.rot_obj_about(bpy.data.objects[rg.name], sgn * math.pi / 2) if False else None
    # NOTE: arch_ring's jambs for side walls were created in local space; rotate them too
    for o in list(bpy.context.scene.objects):
        if o.name.startswith('ring_s') and any(t in o.name for t in ('_jamb',)):
            C.rot_obj_about(o, (-1 if o.name.startswith('ring_s-1') else 1) * math.pi / 2)
            for v in o.data.vertices: v.co.x += (-1 if o.name.startswith('ring_s-1') else 1) * (HX - BT / 2)
            o.data.update()
    # paving through the cross tunnels
    C.box('tunnel_pave_ns', 0, 0, 0.055, AW, 2 * HY + 0.4, 0.11, M['PAVE'], uv=1 / 2.4)
    C.box('tunnel_pave_ew', 0, 0, 0.06, 2 * HX + 0.4, AW * 0.9, 0.10, M['GRAN'], uv=1 / 2.4)
    # weathered dark-brick piers (full height, slightly proud) + horizontal bands on the 4 outer faces
    def pier(x, y, z0, z1, w=1.25, d=0.30, mat=None):
        C.box('pier', x, y, (z0 + z1) / 2, w, d, z1 - z0, mat or M['BRICKD'], uv=1 / 2.6)
    for sgn, yy in ((-1, -HY - 0.06), (1, HY + 0.06)):
        for sx in (-1, 1):
            pier(sx * (AW / 2 + 1.05), yy, 0.0, BH, w=1.5)
            pier(sx * (HX - 0.55), yy, 0.0, BH, w=1.4)
        for zz, hh in ((4.35, 0.34), (1.05, 0.34)):
            for sx in (-1, 1):
                xa = sx * (AW / 2 + 1.05 + 0.75); xb = sx * (HX - 0.55 - 0.70)
                C.box('pier_band', (xa + xb) / 2, yy, zz, abs(xb - xa), 0.16, hh, M['BRICKD'], uv=1 / 2.6)
    for sgn, xx in ((-1, -HX - 0.06), (1, HX + 0.06)):
        for sy in (-1, 1):
            pier(xx, sy * (AW * 0.47 + 1.05), 0.0, BH, w=1.5, d=0.30)
            pier(xx, sy * (HY - 0.55), 0.0, BH, w=1.4, d=0.30)
        for zz, hh in ((4.35, 0.34), (1.05, 0.34)):
            for sy in (-1, 1):
                ya = sy * (AW * 0.47 + 1.05 + 0.75); yb = sy * (HY - 0.55 - 0.70)
                C.box('pier_band_s', xx, (ya + yb) / 2, zz, 0.16, abs(yb - ya), hh, M['BRICKD'], uv=1 / 2.6)
    # cornice + stone cap + terrace slab + paving
    C.box('podium_cornice', 0, 0, BH - 0.36, 2 * HX + 0.72, 2 * HY + 0.72, 0.40, M['BRICKD'], uv=1 / 3.0)
    C.box('podium_cap', 0, 0, BH - 0.06, 2 * HX + 0.44, 2 * HY + 0.44, 0.20, M['TRIM'], uv=0.5)
    C.box('terrace_slab', 0, 0, BH + 0.16, 2 * HX - 0.2, 2 * HY - 0.2, 0.22, M['GRAN'], uv=1 / 2.3)
    C.box('terrace_pave', 0, 0, BH + 0.285, 2 * HX - 1.0, 2 * HY - 1.0, 0.05, M['PAVE'], uv=1 / 2.5)
    balustrade(-HX + 0.52, HX - 0.52, -HY + 0.52, HY - 0.52, ZT)

    # ---------------- 1st timber storey: red core + veranda columns + painted beams + dougong + lower eave
    ch = COL[0]; cv = COL[1]
    C.box('core1', 0, 0, ZT + 2.80, 2 * CORE[0], 2 * CORE[1], 5.60, M['RED'], uv=0.42)          # 8.9 .. 14.5
    ring4('core1_dado', CORE[0] + 0.06, CORE[1] + 0.06, 0.16, ZT, ZT + 0.45, M['GRAN'], uv=0.5)   # stone plinth around core
    ring4('core1_frieze', CORE[0] + 0.07, CORE[1] + 0.07, 0.14, ZT + 4.75, ZT + 5.25, M['GREEN'], uv=0.5)
    ring4('core1_gold', CORE[0] + 0.12, CORE[1] + 0.12, 0.10, ZT + 5.22, ZT + 5.34, M['GOLD'], uv=0.5)
    # columns
    nxs = 9 if kind == 'bell' else 11
    xs = [-ch + 2 * ch * i / (nxs - 1) for i in range(nxs)]
    colpts = [(x, -cv) for x in xs] + [(x, cv) for x in xs]
    nys = 5 if kind == 'bell' else 5
    ys = [-cv + 2 * cv * i / (nys + 1) for i in range(1, nys + 1)]
    colpts += [(-ch, y) for y in ys] + [(ch, y) for y in ys]
    COL_TOP = ZT + 5.50
    for (x, y) in colpts:
        C.cyl('col', x, y, ZT, COL_TOP, 0.36, M['RED'], seg=12, r_top=0.31, uv=0.6)
        C.cyl('col_base', x, y, ZT, ZT + 0.30, 0.50, M['TRIM'], seg=12, r_top=0.42, uv=0.6)
        C.cyl('col_cap', x, y, COL_TOP - 0.24, COL_TOP, 0.46, M['GOLD'], seg=12, uv=0.6)
        C.cyl('col_ring', x, y, COL_TOP - 0.62, COL_TOP - 0.50, 0.385, M['GOLD'], seg=12, uv=0.6)
    ZB = COL_TOP
    # ring beams: red main beam, blue thin fillet, green painted band with gold studs
    ring4('beam_red', ch + 0.02, cv + 0.02, 0.42, ZB - 0.14, ZB + 0.44, M['RED'], uv=0.7)
    ring4('beam_blue', ch + 0.08, cv + 0.08, 0.20, ZB + 0.44, ZB + 0.56, M['BLUE'], uv=0.6)
    ring4('beam_green', ch + 0.06, cv + 0.06, 0.34, ZB + 0.56, ZB + 0.90, M['GREEN'], uv=0.6)
    ring4('beam_gold', ch + 0.12, cv + 0.12, 0.12, ZB + 0.88, ZB + 0.99, M['GOLD'], uv=0.5)
    # dougong bracket rows under the eave
    ZDG = ZB + 0.99
    dougong_row('dg1', ch + 0.10, cv + 0.10, ZDG, spacing=1.55)
    ZE = ZDG + 0.56                         # underside of the lower eave roof shell (soffit top)
    # soffit (green painted boards with gold edge, hides the eave underside)
    C.box('soffit', 0, 0, ZE - 0.10, 2 * (EAVE[0] - 0.40), 2 * (EAVE[1] - 0.40), 0.18, M['GREEN'], uv=0.35)
    ring4('soffit_trim', EAVE[0] - 0.40, EAVE[1] - 0.40, 0.16, ZE - 0.18, ZE + 0.0, M['GOLD'], uv=0.5)
    # lower eave roof shell
    ex0, ey0, ex1, ey1, erise = EAVE
    ZE1 = ZE + erise
    frustum_rect('lower_eave', 0, 0, ZE, ex0, ey0, ZE1, ex1, ey1, M['TILE'], uv=0.5)
    # fascia: green painted board + red fillet + gold bead along the outer edge (instead of a thick red band)
    for sgn in (-1, 1):
        C.box('fascia_y', 0, sgn * (ey0 - 0.02), ZE - 0.20, 2 * ex0 + 0.36, 0.16, 0.34, M['GREEN'], uv=0.5)
        C.box('fascia_gold_y', 0, sgn * (ey0 + 0.10), ZE - 0.32, 2 * ex0 + 0.46, 0.10, 0.10, M['GOLD'], uv=0.5)
        C.box('fascia_x', sgn * (ex0 - 0.02), 0, ZE - 0.20, 0.16, 2 * ey0 + 0.36, 0.34, M['GREEN'], uv=0.5)
        C.box('fascia_gold_x', sgn * (ex0 + 0.10), 0, ZE - 0.32, 0.10, 2 * ey0 + 0.46, 0.10, M['GOLD'], uv=0.5)
    # upturned eave corner tips
    for sx in (-1, 1):
        for sy in (-1, 1):
            C.box('eave_tip', sx * (ex0 - 0.32), sy * (ey0 - 0.32), ZE + 0.10, 1.0, 1.0, 0.38, M['TILE'], uv=0.6, rotz=math.pi / 4)
            C.box('eave_tip_g', sx * (ex0 + 0.06), sy * (ey0 + 0.06), ZE + 0.26, 0.26, 0.26, 0.20, M['GOLD'], uv=0.5, rotz=math.pi / 4)

    # ---------------- 2nd storey: red body + glowing lattice windows + painted bands + dougong + balcony (平座) + railing
    Z2A = ZE + 1.95; Z2B = ZE1 + 0.04 + 2.65      # 2nd storey body top a bit above the balcony deck
    C.box('core2', 0, 0, (Z2A + Z2B) / 2, 2 * S2[0], 2 * S2[1], Z2B - Z2A, M['RED'], uv=0.42)
    ring4('core2_dado', S2[0] + 0.05, S2[1] + 0.05, 0.14, Z2A, Z2A + 0.40, M['GRAN'], uv=0.5)
    ring4('core2_frieze', S2[0] + 0.07, S2[1] + 0.07, 0.14, Z2B - 0.62, Z2B - 0.24, M['GREEN'], uv=0.5)
    ring4('core2_frieze2', S2[0] + 0.09, S2[1] + 0.09, 0.12, Z2B - 0.24, Z2B - 0.12, M['BLUE'], uv=0.6)
    ring4('core2_gold', S2[0] + 0.13, S2[1] + 0.13, 0.10, Z2B - 0.12, Z2B, M['GOLD'], uv=0.5)
    # glowing lattice windows (front/back 3 each, sides 2 each)
    wz = Z2A + 2.78
    wpos_x = [-5.5, 0.0, 5.5] if kind == 'bell' else [-9.6, -4.8, 0.0, 4.8, 9.6]
    wpos_y = [-4.0, 0.0, 4.0] if kind == 'bell' else [-4.0, 0.0, 4.0]
    for x in wpos_x:
        window_panel(x, -S2[1], wz, 'front', w=1.65 if kind == 'bell' else 1.8, h=1.42)
        window_panel(x, S2[1], wz, 'back', w=1.65 if kind == 'bell' else 1.8, h=1.42)
    for y in wpos_y:
        window_panel(-S2[0], y, wz, 'left', w=1.65, h=1.42)
        window_panel(S2[0], y, wz, 'right', w=1.65, h=1.42)
    # upper (2nd storey) dougong + balcony deck (平座)
    ZBAL = ZE1 + 0.06 - 0.12   # deck top just above lower eave top; eave top ZE1
    ZDECK = ZE1 + 0.04
    ring4('balcony_deck', BAL[0], BAL[1], BAL[0] - S2[0] + 0.02, ZDECK - 0.18, ZDECK, M['RED'], uv=0.6)
    ring4('balcony_edge', BAL[0] + 0.04, BAL[1] + 0.04, 0.16, ZDECK - 0.20, ZDECK + 0.02, M['GOLD'], uv=0.5)
    # railing on the balcony (red posts with gold caps, green rails, red balusters)
    rxh, ryh = BAL[0] - 0.26, BAL[1] - 0.26
    ZR = ZDECK
    def rail_run(side, a0, a1, fixed):
        n = max(2, int(round((a1 - a0) / 1.15)))
        pts = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
        for i, a in enumerate(pts):
            if side in ('front', 'back'):
                C.box('rpost', a, fixed, ZR + 0.50, 0.13, 0.13, 1.0, M['RED'], uv=0.6); C.box('rcap', a, fixed, ZR + 1.04, 0.20, 0.20, 0.14, M['GOLD'], uv=0.5)
            else:
                C.box('rpost', fixed, a, ZR + 0.50, 0.13, 0.13, 1.0, M['RED'], uv=0.6); C.box('rcap', fixed, a, ZR + 1.04, 0.20, 0.20, 0.14, M['GOLD'], uv=0.5)
        for a, b in zip(pts[:-1], pts[1:]):
            if side in ('front', 'back'):
                C.box('rrail', (a + b) / 2, fixed, ZR + 0.90, b - a, 0.11, 0.10, M['GREEN'], uv=0.6); C.box('rrail2', (a + b) / 2, fixed, ZR + 0.42, b - a, 0.09, 0.08, M['GOLD'], uv=0.6)
                for k in range(1, 4): C.box('rbal', a + (b - a) * k / 4, fixed, ZR + 0.66, 0.055, 0.06, 0.48, M['RED'], uv=0.6)
            else:
                C.box('rrail', fixed, (a + b) / 2, ZR + 0.90, 0.11, b - a, 0.10, M['GREEN'], uv=0.6); C.box('rrail2', fixed, (a + b) / 2, ZR + 0.42, 0.09, b - a, 0.08, M['GOLD'], uv=0.6)
                for k in range(1, 4): C.box('rbal', fixed, a + (b - a) * k / 4, ZR + 0.66, 0.06, 0.055, 0.48, M['RED'], uv=0.6)
    rail_run('front', -rxh, rxh, -ryh); rail_run('back', -rxh, rxh, ryh); rail_run('left', -ryh, ryh, -rxh); rail_run('right', -ryh, ryh, rxh)

    # ---------------- upper hall (recoloured mint palace hall) = middle eave + top hip roof; buried base + red porch bays hide its stairs
    hw, hd, hh = HALL
    Z_HALL = Z2B - 2.30
    C.box('hall_podium', 0, 0, Z2B - 1.21, 2 * S2[0] + 0.3, 2 * S2[1] + 0.3, 0.22, M['TRIM'], uv=0.5)
    C.place_asset(PALACE, loc=(0.0, 0.0, Z_HALL), stretch=(hw / 1.85, hd / 1.89, hh / 1.14), name='tower_hall')
    # projecting porch bays (front/back) covering the hall's stairs (and adding architectural layering)
    PWID = (8.6 if kind == 'bell' else 12.0); PDEP = 3.3; PHGT = Z2B - ZDECK
    for sgn in (-1, 1):
        py = sgn * (S2[1] + 1.55)
        C.box('porch', 0, py, ZDECK + PHGT / 2 + 0.10, PWID, PDEP, PHGT - 0.10, M['RED'], uv=0.45)
        C.box('porch_dado', 0, py, ZDECK + 0.20, PWID + 0.3, PDEP + 0.2, 0.40, M['GRAN'], uv=0.5)
        C.box('porch_green', 0, py + sgn * 0.02, Z2B - 0.36, PWID + 0.16, PDEP + 0.14, 0.32, M['GREEN'], uv=0.5)
        C.box('porch_gold', 0, py + sgn * 0.02, Z2B - 0.12, PWID + 0.30, PDEP + 0.28, 0.12, M['GOLD'], uv=0.5)
        C.box('porch_roof', 0, py, Z2B + 0.05, PWID + 0.7, PDEP + 0.7, 0.18, M['TILE'], uv=0.6)
        C.box('porch_gold_l', -(PWID / 2 + 0.03), py + sgn * (PDEP / 2 - 0.10), ZDECK + 1.45, 0.12, 0.14, PHGT - 0.7, M['GOLD'], uv=0.5)
        C.box('porch_gold_r', (PWID / 2 + 0.03), py + sgn * (PDEP / 2 - 0.10), ZDECK + 1.45, 0.12, 0.14, PHGT - 0.7, M['GOLD'], uv=0.5)
    ZTOP = Z_HALL + hh
    # finial base + gilded finial on the main ridge
    C.cyl('finial_base', 0, 0, ZTOP - 0.78, ZTOP - 0.10, 1.20, M['TILE'], seg=16, r_top=0.80, uv=0.4)
    C.cyl('finial_ring', 0, 0, ZTOP - 0.10, ZTOP + 0.06, 0.74, M['GOLD'], seg=16, uv=0.4)
    C.place_asset(FINIAL, loc=(0.0, 0.0, ZTOP - 0.12), fit_h=3.8, name='finial')

    # ---------------- plaque (blue board, gold KaiTi) hung in front of the veranda beam
    plq_y = -(cv + 0.58); plq_z = ZB - 0.70
    C.box('plaque_board', 0, plq_y, plq_z, PW + 0.26, 0.22, PH + 0.26, M['BOARD'], uv=0.6)
    for dz in (-(PH / 2 + 0.11), (PH / 2 + 0.11)): C.box('plq_fr_h', 0, plq_y - 0.12, plq_z + dz, PW + 0.40, 0.10, 0.13, M['GOLD'], uv=0.5)
    for dx in (-(PW / 2 + 0.12), (PW / 2 + 0.12)): C.box('plq_fr_v', dx, plq_y - 0.12, plq_z, 0.13, 0.10, PH + 0.26, M['GOLD'], uv=0.5)
    for dx in (-(PW * 0.32), (PW * 0.32)):
        C.box('plq_hanger', dx, plq_y + 0.04, plq_z + PH / 2 + 0.62, 0.08, 0.08, 1.0, M['GOLD'], uv=0.5)
    C.text_plane('plaque_text', '', PW, PH, (0, plq_y - 0.145, plq_z), C.pbr('XA_Plaque_' + kind, os.path.join(C.XA_TEX, plaque_tex), rough=0.45))

    # ---------------- red lanterns hanging from the veranda beam between columns
    for i in range(1, len(xs) - 1):
        lx = (xs[i] + xs[i + 1]) / 2
        lantern(lx, -cv - 0.12, ZB - 1.72, 1.55, 'lant_f')
        lantern(lx, cv + 0.12, ZB - 1.72, 1.55, 'lant_b')
    for i in range(len(ys) - 1):
        ly = (ys[i] + ys[i + 1]) / 2
        lantern(-ch - 0.12, ly, ZB - 1.72, 1.55, 'lant_l')
        lantern(ch + 0.12, ly, ZB - 1.72, 1.55, 'lant_r')

    # ---------------- stone lions on the roundabout + lamp posts
    for sx in (-1, 1):
        lx = sx * (5.4 if kind == 'bell' else 8.0); ly = -(HY + 4.8)
        C.box('lion_ped', lx, ly, 0.42, 2.0, 2.0, 0.72, M['GRAN'], uv=1 / 2.2)
        C.box('lion_pedcap', lx, ly, 0.86, 2.16, 2.16, 0.16, M['TRIM'], uv=0.6)
        C.place_asset(LION, loc=(lx, ly, 0.94), fit_h=2.65, name='lion')
    for sx, sy in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
        C.place_asset(LPOST, loc=(sx * (HX * 0.80), sy * (HY + 5.9), 0.06), fit_h=3.7, name='lpost')

    # ---------------- big red drum on the terrace (鼓楼)
    if kind == 'drum':
        dx, dy, dz = -8.8, -cv + 1.0, ZT
        C.box('drum_stand_l', dx - 0.86, dy, dz + 0.36, 0.24, 1.15, 0.72, M['RED'], uv=0.6)
        C.box('drum_stand_r', dx + 0.86, dy, dz + 0.36, 0.24, 1.15, 0.72, M['RED'], uv=0.6)
        C.box('drum_stand_b', dx, dy, dz + 0.74, 2.0, 0.95, 0.22, M['RED'], uv=0.6)
        C.box('drum_stand_g', dx, dy, dz + 0.88, 2.06, 1.0, 0.08, M['GOLD'], uv=0.5)
        C.cyl('big_drum', dx, dy, dz + 0.92, dz + 2.26, 0.98, M['RED'], seg=24, r_top=0.90, uv=0.6)
        for zz, rr in ((dz + 1.04, 1.02), (dz + 2.10, 0.95)):
            C.cyl('drum_band', dx, dy, zz, zz + 0.10, rr, M['GOLD'], seg=24, uv=0.6)
        C.cyl('drum_skin', dx, dy, dz + 2.24, dz + 2.30, 0.88, M['TRIM'], seg=24, uv=0.5)

    # ---------------- finalize
    if kind == 'bell':
        srcs = ['mint.gg CC0 chinese-palace-hall (recoloured: yellow glazed roofs -> grey-green Xi\'an glazed tiles, marble -> grey stone, red columns/beams kept) as the upper double-eave storey (middle eave + top hip roof)',
                'ARCH_Pagoda_Finial.glb, ARCH_StoneLion.glb, ARCH_Lantern_Red.glb, ARCH_LanternPost.glb (project self-built arch kit)',
                'Poly Haven CC0 PBR: brick_wall_13 (grey + dark weathered brick), brick_pavement_02, granite_tile, roof_tiles_14, dark_wood',
                'Generated: plaque "钟楼" (Pillow + KaiTi); painted green/blue/gold bands & dougong are flat painted-wood materials. Procedural structure (with real PBR brick/stone/tile textures): 35 m square x 8.6 m brick podium, 4 arched cross-passages + stone archivolts, weather piers/bands, stone balustrade, 32-column red veranda, green-glazed lower eave 38.6 m wide, 2nd storey with glowing lattice windows, 平座 balcony + railing, roundabout.',
                'Reference photos: intoTravelChina (day), TravelChinaGuide (day street), Odynovo (night), LocationScout (Drum Tower night) — see docs/landmark_refs/xian/SOURCES.md']
        note = 'Xi\'an Bell Tower (round 2): 35 m square grey-brick podium 8.6 m high with 4 arched cross-tunnels; 3 stacked grey-green glazed eave tiers: 38.6 m-wide lower eave over a 32-column red veranda, middle eave + top hip roof from the recoloured palace hall; painted green/blue/gold beams, dougong rows, glowing lattice windows, 平座 balcony railing; gilded finial; blue-gold plaque 钟楼; red lanterns, stone lions, roundabout.'
    else:
        srcs = ['mint.gg CC0 chinese-palace-hall (recoloured) as the upper double-eave storey (middle eave + top roof)',
                'ARCH_Pagoda_Finial.glb, ARCH_StoneLion.glb, ARCH_Lantern_Red.glb, ARCH_LanternPost.glb (project self-built arch kit)',
                'Poly Haven CC0 PBR: brick_wall_13 (grey + dark weathered brick), brick_pavement_02, granite_tile, roof_tiles_14, dark_wood',
                'Generated: plaque "鼓楼" (Pillow + KaiTi), big red drum on lacquer stand. Procedural structure: 52 x 38 m x 8.6 m brick podium, arched passages + archivolts, piers/bands, balustrade, 40-column red veranda, lower eave, 2nd storey windows, balcony railing, roundabout.',
                'Reference photos: LocationScout Drum Tower night photo — see docs/landmark_refs/xian/SOURCES.md']
        note = 'Xi\'an Drum Tower (round 2): 52x38 m grey-brick podium 8.6 m high; 3 stacked grey-green glazed eave tiers: wide lower eave over a 40-column red veranda, middle eave + top roof; painted bands, dougong rows, glowing lattice windows, 平座 balcony railing; gilded finial; plaque 鼓楼; big red drum on lacquer stand; red lanterns, stone lions, roundabout.'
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
    for k in kinds:
        rec = recs[k]
        slug = rec['slug']
        night_lights = []
        if k == 'bell':
            for sx in (-1, 1):
                night_lights.append(dict(type='SPOT', loc=(sx * 15.0, -27.0, 1.2), target=(sx * 4.5, 0.0, 25.5), energy=105000, color=(1.0, 0.72, 0.38), angle=44, blend=0.85, radius=0.7))
                night_lights.append(dict(type='SPOT', loc=(sx * 27.0, 4.0, 1.2), target=(sx * 5.0, 0.0, 24.0), energy=70000, color=(1.0, 0.72, 0.38), angle=44, blend=0.85, radius=0.7))
                night_lights.append(dict(type='SPOT', loc=(sx * 23.0, -18.0, 1.2), target=(sx * 8.0, 0.0, 13.0), energy=42000, color=(1.0, 0.74, 0.42), angle=52, blend=0.85, radius=0.7))
                night_lights.append(dict(type='SPOT', loc=(sx * 10.0, 27.0, 1.2), target=(sx * 2.0, 1.0, 25.0), energy=65000, color=(1.0, 0.74, 0.42), angle=44, blend=0.85, radius=0.7))
            night_lights.append(dict(type='SPOT', loc=(0.0, -38.0, 1.2), target=(0.0, 0.0, 26.0), energy=65000, color=(1.0, 0.74, 0.44), angle=44, blend=0.9, radius=0.8))
            night_lights.append(dict(type='SPOT', loc=(0.0, -29.0, 1.2), target=(0.0, 0.0, 11.0), energy=30000, color=(1.0, 0.74, 0.44), angle=66, blend=0.9, radius=0.8))
            v_front = ((0.0, -56.0, 8.6), (0.0, 0.0, 16.4), 26)
            v_f34 = ((35.0, -46.0, 11.5), (0.0, 0.0, 15.6), 28)
            v_night = ((22.0, -46.0, 8.0), (0.0, 0.0, 16.4), 26)
        else:
            for sx in (-1, 1):
                night_lights.append(dict(type='SPOT', loc=(sx * 19.0, -35.0, 1.2), target=(sx * 5.5, 0.0, 25.5), energy=110000, color=(1.0, 0.72, 0.38), angle=46, blend=0.85, radius=0.7))
                night_lights.append(dict(type='SPOT', loc=(sx * 30.0, 4.0, 1.2), target=(sx * 5.5, 0.0, 24.0), energy=72000, color=(1.0, 0.72, 0.38), angle=46, blend=0.85, radius=0.7))
                night_lights.append(dict(type='SPOT', loc=(sx * 27.0, -19.0, 1.2), target=(sx * 9.0, 0.0, 13.0), energy=46000, color=(1.0, 0.74, 0.42), angle=54, blend=0.85, radius=0.7))
                night_lights.append(dict(type='SPOT', loc=(sx * 11.0, 27.0, 1.2), target=(sx * 2.5, 1.0, 25.0), energy=68000, color=(1.0, 0.74, 0.42), angle=46, blend=0.85, radius=0.7))
            night_lights.append(dict(type='SPOT', loc=(0.0, -46.0, 1.2), target=(0.0, 0.0, 26.0), energy=72000, color=(1.0, 0.74, 0.44), angle=46, blend=0.9, radius=0.8))
            night_lights.append(dict(type='SPOT', loc=(0.0, -33.0, 1.2), target=(0.0, 0.0, 11.0), energy=32000, color=(1.0, 0.74, 0.44), angle=66, blend=0.9, radius=0.8))
            v_front = ((0.0, -66.0, 9.0), (0.0, 0.0, 16.0), 26)
            v_f34 = ((43.0, -52.0, 12.0), (0.0, 0.0, 15.2), 28)
            v_night = ((27.0, -55.0, 8.5), (0.0, 0.0, 16.0), 26)
        for sx in (-1, 1):
            for sy in (-1, 1):
                night_lights.append(dict(type='POINT', loc=(sx * (14.0 if k == 'bell' else 19.0), sy * (19.0 if k == 'bell' else 15.0), 4.8), energy=620, color=(1.0, 0.55, 0.24), radius=0.45))
        cfg = {
            'day': dict(sun_energy=4.7, sun_rot=(45, 0, -36), sky=(0.52, 0.64, 0.84), sky_strength=1.12, exposure=0.03, samples=30, ground=(0.15, 0.15, 0.16),
                        views=[('front', *v_front), ('f34', *v_f34)]),
            'night': dict(sun_energy=0.16, sun_rot=(55, 0, 150), sun_color=(0.6, 0.72, 1.0), sky=(0.012, 0.028, 0.07), sky_strength=0.55, exposure=1.18, samples=44,
                          ground=(0.04, 0.045, 0.055), lights=night_lights, views=[('night', *v_night)]),
        }
        C.render_previews(slug, cfg)
    print('ALL DONE in %.0fs' % (time.time() - T0))
