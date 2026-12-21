# -*- coding: utf-8 -*-
# 兵马俑 · 秦始皇帝陵博物院（临潼）xa_bingmayong.glb (alias xa_terracotta.glb) — Pit 1 inspired exhibition hall.
# Big-span steel truss hall (~90 x 44 x 17.5 m on a 2.4 m terrace), glowing ridge skylight monitor + ceiling light bands,
# open brick entrance portal with plaque 秦始皇帝陵博物院, stepped forecourt/stele/ticket gates/stone lions,
# excavated loess pit (76 x 32 m) with rammed-earth partition walls (隔梁) and a terracotta warrior array:
# Fab CC0/CC-BY Pixol3d standing warrior x5 + Fab Qin kneeling-archer scan x2 + 52 recoloured clay CC0 warriors (decimated).
# Build: blender -b --factory-startup -P tools/blender/landmarks/xa_terracotta.py -- [norender]
import bpy, math, os, sys, time, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xa_common as C

SLUG = 'xa_bingmayong'
T0 = time.time()
C.reset()
PH = C.PH; TX = C.XA_TEX; FABM = os.path.join(C.ROOT, 'artifacts', 'fab_m4')
M_BRICK = C.pbr('XA_HallBrick', os.path.join(TX, 'brick_xian_grey.jpg'), os.path.join(PH, 'brick_wall_13_nor.jpg'), rough=0.9)
M_PAVE = C.pbr('XA_PlazaPave', os.path.join(PH, 'granite_tile_diff.jpg'), os.path.join(PH, 'granite_tile_nor.jpg'), rough=0.82)
M_STONEP = C.pbr('XA_Paving', os.path.join(PH, 'brick_pavement_02_diff.jpg'), os.path.join(PH, 'brick_pavement_02_nor.jpg'), rough=0.86)
M_EARTH = C.pbr('XA_LoessEarth', os.path.join(TX, 'loess_rammed_earth.jpg'), os.path.join(PH, 'brown_mud_dry_nor.jpg'), rough=0.95, normal_strength=1.2)
M_EARTH2 = C.pbr('XA_LoessWall', os.path.join(PH, 'brown_mud_02_diff.jpg'), os.path.join(PH, 'brown_mud_02_nor.jpg'), rough=0.95, normal_strength=1.1)
M_GRAN = C.pbr('XA_Granite', os.path.join(PH, 'granite_tile_diff.jpg'), os.path.join(PH, 'granite_tile_nor.jpg'), rough=0.8)
M_WOOD = C.pbr('XA_DarkWood', os.path.join(PH, 'dark_wooden_planks_diff.jpg'), os.path.join(PH, 'dark_wooden_planks_nor.jpg'), rough=0.75)
M_TRIM = C.flat('XA_StoneTrim', (0.58, 0.56, 0.52), rough=0.8)
M_STEEL = C.flat('XA_SteelTruss', (0.20, 0.215, 0.23), rough=0.42, metallic=0.75)
M_STEELD = C.flat('XA_SteelDark', (0.055, 0.06, 0.068), rough=0.5, metallic=0.5)
M_ROOF = C.flat('XA_RoofMetal', (0.21, 0.225, 0.24), rough=0.52, metallic=0.25)
M_DARK = C.flat('XA_InteriorDark', (0.032, 0.03, 0.028), rough=0.92)
M_GOLD = C.flat('XA_Gold', (0.86, 0.63, 0.23), rough=0.28, metallic=1.0)
M_BOARD = C.flat('XA_BoardDark', (0.035, 0.035, 0.042), rough=0.5)
M_SKY = C.glow('XA_SkyGlow', (0.78, 0.88, 1.0), strength=1.45, base=(0.22, 0.28, 0.36))
M_SKYW = C.glow('XA_SkyGlowWarm', (1.0, 0.86, 0.66), strength=1.6, base=(0.3, 0.24, 0.16))
M_WARM = C.glow('XA_WarmGlow', (1.0, 0.62, 0.30), strength=5.0)
M_GREEN = C.glow('XA_SignGreen', (0.25, 1.0, 0.55), strength=3.5, base=(0.02, 0.1, 0.05))
M_WIN = C.glow('XA_BoothWindow', (1.0, 0.78, 0.46), strength=1.5, base=(0.3, 0.2, 0.1))
M_PLQ = C.pbr('XA_PlaqueMuseum', os.path.join(TX, 'plaque_museum.jpg'), rough=0.45, emit_tex=1.4)
M_STELE = C.pbr('XA_SteleMuseum', os.path.join(TX, 'stele_museum.jpg'), rough=0.82)
M_GLASS = C.flat('XA_PortalDark', (0.02, 0.03, 0.04), rough=0.12, metallic=0.4)

EARTH = M_EARTH
M_TILE = C.pbr('XA_RoofTile', os.path.join(TX, 'roof_tiles_xian.jpg'), os.path.join(PH, 'roof_tiles_14_nor.jpg'), rough=0.6)

# ---------------- helpers
def slab(name, x0, x1, y0, y1, z0, z1, mat, uv=0.5, uv_off=(0, 0)):
    C.box(name, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, x1 - x0, y1 - y0, z1 - z0, mat, uv=uv, uv_off=uv_off)


def prune(name, p0, p1, w, h, mat, uv=0.5):
    """Prism beam between two points in the XZ plane (for roof-plane ribs): p=(x,z)."""
    (x0, z0), (x1, z1) = p0, p1
    dx, dz = x1 - x0, z1 - z0; L = math.hypot(dx, dz); tx, tz = dx / L, dz / L
    nx, nz = -tz, tx
    pts = [(x0 + nx * w / 2, z0 + nz * w / 2), (x1 + nx * w / 2, z1 + nz * w / 2), (x1 - nx * w / 2, z1 - nz * w / 2), (x0 - nx * w / 2, z0 - nz * w / 2)]
    return pts


def roof_slope(name, xa, za, xb, zb, y0, y1, mat, uv=0.35, th=0.22):
    """Sloped roof slab in XZ from (xa,za) -> (xb,zb), spanning y0..y1, with thickness th (vertical)."""
    top = [(xa, y0, za), (xb, y0, zb), (xb, y1, zb), (xa, y1, za)]
    bot = [(xa, y1, za - th), (xb, y1, zb - th), (xb, y0, zb - th), (xa, y0, za - th)]
    verts = top + bot
    faces = [(0, 1, 2, 3), (4, 5, 6, 7), (3, 2, 6, 5), (1, 0, 4, 5), (0, 3, 7, 4), (2, 1, 5, 6)]
    # winding: fix normals by orienting; material double sided anyway
    def uvp(li):
        out = []
        for i in li:
            x, y, z = verts[i]; out.append(((x + y * 0.35) * uv, (y + z * 0.3) * uv))
        return out
    uvs = [uvp(f) for f in faces]
    return C.new_obj(name, verts, faces, uvs, mat)


def truss(name, y, x_span=43.0, z_bot=10.75, z_rise=1.35, panels=14, chord=0.22, web=0.13):
    """Steel Warren truss spanning X at given y: straight bottom chord z_bot, gabled top chord rising to centre."""
    hx = x_span
    def ztop(x): return z_bot + z_rise + 0.55 - 0.55 * abs(x) / hx * 0.25 - 0.30 * (1 - abs(x) / hx)
    # simpler: top chord = z_bot + z_rise*(1 - (abs(x)/hx)**1.0*0.25)
    def zt(x): return z_bot + z_rise * (1.0 - 0.28 * abs(x) / hx)
    xs = [-hx + 2 * hx * i / panels for i in range(panels + 1)]
    for i in range(panels):
        a, b = xs[i], xs[i + 1]
        for (p0, p1, zz, ww) in (((a, z_bot), (b, z_bot), 0, chord), ((a, zt(a)), (b, zt(b)), 0, chord)):
            C.box(name + '_ch', (a + b) / 2, y, (p0[1] + p1[1]) / 2, abs(b - a) + 0.12, ww * 2.2, ww * 2.4, M_STEEL, uv=0.4)
        # vertical post at a (skip last) + diagonal alternating
        if i < panels:
            C.box(name + '_v', a, y, (z_bot + zt(a)) / 2, web, web * 2.0, max(0.1, zt(a) - z_bot), M_STEEL, uv=0.4)
        if i % 2 == 0:
            x0, z0, x1, z1 = a, z_bot, b, zt(b)
        else:
            x0, z0, x1, z1 = a, zt(a), b, z_bot
        dx, dz = x1 - x0, z1 - z0; L = math.hypot(dx, dz); ang = math.atan2(dz, dx)
        ob = C.box(name + '_d', (x0 + x1) / 2, y, (z0 + z1) / 2, L, web * 1.8, web * 2.4, M_STEEL, uv=0.4)
        # rotate about Y: (x,z) around beam centre
        ca, sa = math.cos(ang), math.sin(ang); cx0, cz0 = (x0 + x1) / 2, (z0 + z1) / 2
        for v in ob.data.vertices:
            dxv, dzv = v.co.x - cx0, v.co.z - cz0
            v.co.x = cx0 + dxv * ca + dzv * sa; v.co.z = cz0 - dxv * sa + dzv * ca
        ob.data.update()
    C.box(name + '_vlast', hx, y, (z_bot + zt(hx)) / 2, web, web * 2.0, zt(hx) - z_bot, M_STEEL, uv=0.4)


def steel_col(name, x, y, z0, z1=10.75, w=0.62):
    C.box(name, x, y, (z0 + z1) / 2, w, w, z1 - z0, M_STEEL, uv=0.4)
    C.box(name + '_base', x, y, z0 + 0.14, w + 0.45, w + 0.45, 0.28, M_GRID if False else M_TRIM, uv=0.5)
    C.box(name + '_cap', x, y, z1 - 0.12, w + 0.42, w + 0.42, 0.22, M_STEEL, uv=0.4)


# ================================================================ ground & forecourt
C.box('ground', 0, -7.0, -0.16, 116.0, 82.0, 0.32, M_PAVE, uv=1 / 3.0)      # top z=0, x -58..58, y -48..34
# central approach walkway
slab('walkway', -7.5, 7.5, -48.0, -24.0, -0.02, 0.035, M_PAVE, uv=1 / 2.4)
for sx in (-1, 1):
    slab('walk_edge', sx * 7.8 - 0.25, sx * 7.8 + 0.25, -48.0, -24.0, -0.02, 0.07, M_GRAN, uv=0.5)

# terrace (podium) 96 x 48 x 2.42 m under the hall; front at y=-20, back y=+28
TX0, TX1, TY0, TY1 = -48.0, 48.0, -20.0, 28.0
ZT = 2.42
# outer skirt walls (visible brick base) + stone cap
slab('terrace_front_wall', TX0, TX1, TY0 - 0.35, TY0 + 0.25, 0.0, ZT - 0.16, M_BRICK, uv=1 / 2.7)
slab('terrace_front_cap', TX0 - 0.15, TX1 + 0.15, TY0 - 0.5, TY0 + 0.35, ZT - 0.20, ZT - 0.02, M_TRIM, uv=0.5)
for sx in (-1, 1):
    slab('terrace_side%d' % sx, sx * (TX1 - 0.3) - 0.32, sx * (TX1 - 0.3) + 0.32, TY0, TY1, 0.0, ZT - 0.16, M_BRICK, uv=1 / 2.7)
    slab('terrace_sidecap%d' % sx, sx * (TX1 - 0.3) - 0.44, sx * (TX1 - 0.3) + 0.44, TY0, TY1 + 0.25, ZT - 0.20, ZT - 0.02, M_TRIM, uv=0.5)
    # dark brick pilasters on skirt
    for yy in (-14.0, -6.0, 2.0, 10.0, 18.0, 25.0):
        C.box('skirt_pil', sx * (TX1 - 0.10), yy, 1.15, 0.30, 1.3, 2.30, M_BRICK, uv=1 / 2.7, uv_off=(0.2, 0.1))
slab('terrace_back_wall', TX0, TX1, TY1 - 0.3, TY1 + 0.3, 0.0, ZT - 0.16, M_BRICK, uv=1 / 2.7)
slab('terrace_back_cap', TX0 - 0.15, TX1 + 0.15, TY1 - 0.45, TY1 + 0.45, ZT - 0.20, ZT - 0.02, M_TRIM, uv=0.5)

# front steps (18 m wide) + side cheek walls + handrails
STEPW = 10
for i in range(1, STEPW + 1):
    zi = ZT * i / STEPW
    yf = TY0 - 0.35 - (STEPW - i + 1) * 0.46
    yi = TY0 - 0.35 - (STEPW - i) * 0.46
    slab('step%d' % i, -9.6, 9.6, yf, yi + 0.02, 0.0, zi, M_GRAN, uv=1 / 2.2)
for sx in (-1, 1):
    slab('cheek', sx * 9.85 - 0.35, sx * 9.85 + 0.35, TY0 - 0.35 - STEPW * 0.46 - 0.1, TY0 + 0.35, 0.0, ZT + 0.15, M_GRAN, uv=1 / 2.4)
    C.box('cheek_newel', sx * 9.85, TY0 - 0.35 - STEPW * 0.46 - 0.15, ZT + 0.52, 0.85, 0.85, 0.95, M_TRIM, uv=0.6)
    C.box('cheek_newelcap', sx * 9.85, TY0 - 0.35 - STEPW * 0.46 - 0.15, ZT + 1.07, 1.0, 1.0, 0.18, M_GRAN, uv=0.6)
    C.cyl('cheek_ball', sx * 9.85, TY0 - 0.35 - STEPW * 0.46 - 0.15, ZT + 1.14, ZT + 1.40, 0.24, M_TRIM, seg=10, r_top=0.06, uv=0.6)

# gallery floor ring around the pit (top at ZT) + pit floor at ZPIT
PITX0, PITX1, PITY0, PITY1 = -31.0, 31.0, -10.0, 22.0
ZPIT = 0.30
GAL0, GAL1 = 0.24, ZT           # gallery slab thickness
for nm, x0, x1, y0, y1 in [('gal_f', -48, 48, -20, PITY0), ('gal_b', -48, 48, PITY1, 28), ('gal_l', -48, PITX0, PITY0, PITY1), ('gal_r', PITX1, 48, PITY0, PITY1)]:
    slab(nm, x0, x1, y0, y1, GAL0, GAL1, M_GRAN, uv=1 / 2.5)
    slab(nm + '_under', x0 + 0.2, x1 - 0.2, y0 + 0.2, y1 - 0.2, -0.02, GAL0, M_EARTH2, uv=1 / 3.0) if False else None
slab('pit_floor', PITX0, PITX1, PITY0, PITY1, 0.02, ZPIT, M_PAVE, uv=1 / 2.6)
# pit perimeter retaining walls (loess) + stone kerb at gallery edge
for nm, x0, x1, y0, y1 in [('pitw_f', PITX0, PITX1, PITY0, PITY0 + 0.55), ('pitw_b', PITX0, PITX1, PITY1 - 0.55, PITY1), ('pitw_l', PITX0, PITX0 + 0.55, PITY0, PITY1), ('pitw_r', PITX1 - 0.55, PITX1, PITY0, PITY1)]:
    slab(nm, x0, x1, y0, y1, ZPIT - 0.04, ZT - 0.04, M_EARTH2, uv=1 / 2.4)
for nm, x0, x1, y0, y1 in [('kerb_f', PITX0 - 0.25, PITX1 + 0.25, PITY0 - 0.22, PITY0 + 0.45), ('kerb_b', PITX0 - 0.25, PITX1 + 0.25, PITY1 - 0.45, PITY1 + 0.22),
                           ('kerb_l', PITX0 - 0.22, PITX0 + 0.45, PITY0, PITY1), ('kerb_r', PITX1 - 0.45, PITX1 + 0.22, PITY0, PITY1)]:
    slab(nm, x0, x1, y0, y1, ZT - 0.18, ZT + 0.02, M_TRIM, uv=0.6)
# viewing rail: steel posts + two rails around the pit (3 sides: front, left, right; back open for service)
def viewing_rail(name, pts, z0=ZT, h=1.02, step=3.0):
    # pts: polyline of (x,y)
    for (ax, ay), (bx, by) in zip(pts[:-1], pts[1:]):
        L = math.hypot(bx - ax, by - ay); n = max(1, int(round(L / step)))
        for i in range(n + 1):
            x = ax + (bx - ax) * i / n; y = ay + (by - ay) * i / n
            C.box(name + '_p', x, y, z0 + h / 2, 0.065, 0.065, h, M_STEELD, uv=0.5)
        ang = math.atan2(by - ay, bx - ax)
        for zz in (z0 + h, z0 + h * 0.55): C.box(name + '_r', (ax + bx) / 2, (ay + by) / 2, zz, L, 0.055, 0.055, M_STEELD, uv=0.5, rotz=ang)
viewing_rail('pit_rail', [(PITX0 - 0.18, PITY0 - 0.18), (PITX1 + 0.18, PITY0 - 0.18), (PITX1 + 0.18, PITY1 + 0.18), (PITX0 - 0.18, PITY1 + 0.18), (PITX0 - 0.18, PITY0 - 0.18)])
# terrace-edge railing (front, either side of the stairs) + sides
viewing_rail('terr_rail', [(-47.6, TY0 + 0.55), (-10.4, TY0 + 0.55)], z0=ZT, h=1.0)
viewing_rail('terr_rail2', [(10.4, TY0 + 0.55), (47.6, TY0 + 0.55)], z0=ZT, h=1.0)

# ================================================================ hall shell: brick/steel walls on terrace
WX = 44.6; WY0, WY1 = -18.0, 26.0
ZW = ZT; ZWALL = 12.15
# side walls (x=±44.6, thickness 0.8)
for sx in (-1, 1):
    slab('side_wall%d' % sx, sx * WX - 0.42, sx * WX + 0.42, WY0, WY1, ZW - 0.06, ZWALL, M_BRICK, uv=1 / 2.8)
    # stone base course + pilasters + clerestory glow strip
    slab('side_base%d' % sx, sx * WX - 0.52, sx * WX + 0.52, WY0 - 0.1, WY1 + 0.1, ZW - 0.06, ZW + 0.9, M_GRAN, uv=1 / 2.4)
    for yy in [-16.0 + i * 6.0 for i in range(8)]:
        C.box('side_pil%d' % sx, sx * (WX + 0.22), yy, (ZW + 1.0 + ZWALL - 0.5) / 2, 0.40, 0.62, ZWALL - ZW - 1.5, M_TRIM, uv=0.5)
    C.box('side_sky%d' % sx, sx * (WX + 0.45), (WY0 + WY1) / 2, 10.55, 0.10, 38.0, 0.85, M_SKY, uv=0.5)
    C.box('side_band%d' % sx, sx * (WX + 0.48), (WY0 + WY1) / 2, 10.02, 0.16, 40.5, 0.26, M_STEEL, uv=0.5)
# back wall
slab('back_wall', -WX, WX, WY1 - 0.8, WY1, ZW - 0.06, ZWALL, M_BRICK, uv=1 / 2.8)
slab('back_base', -WX - 0.1, WX + 0.1, WY1 - 0.9, WY1 + 0.12, ZW - 0.06, ZW + 0.9, M_GRAN, uv=1 / 2.4)
# front wall with big entrance portal (opening 26 m wide x 7.3 m high)
DOOR_HW, DOOR_H = 13.0, 6.4
for sx in (-1, 1):
    xa, xb = (DOOR_HW, WX) if sx > 0 else (-WX, -DOOR_HW)
    slab('front_pier%d' % sx, xa, xb, WY0 - 0.42, WY0 + 0.42, ZW - 0.06, ZWALL, M_BRICK, uv=1 / 2.8)
    slab('front_base%d' % sx, xa - 0.06, xb + 0.06, WY0 - 0.56, WY0 + 0.48, ZW - 0.06, ZW + 0.9, M_GRAN, uv=1 / 2.4)
slab('front_lintel', -DOOR_HW, DOOR_HW, WY0 - 0.42, WY0 + 0.42, ZW + DOOR_H, ZWALL, M_BRICK, uv=1 / 2.8)
# portal frame (granite) + dark recess revealing the pit hall
for sx in (-1, 1):
    C.box('portal_jamb', sx * (DOOR_HW + 0.30), WY0 - 0.50, ZW + DOOR_H / 2, 0.85, 0.85, DOOR_H, M_TRIM, uv=0.5)
    C.box('portal_jamb_in', sx * (DOOR_HW - 0.18), WY0 - 0.46, ZW + DOOR_H / 2, 0.32, 0.9, DOOR_H, M_GRAN, uv=0.5)
C.box('portal_lintel', 0, WY0 - 0.52, ZW + DOOR_H + 0.34, 2 * DOOR_HW + 2.0, 0.95, 0.68, M_TRIM, uv=0.5)
C.box('portal_lintel2', 0, WY0 - 0.52, ZW + DOOR_H + 0.86, 2 * DOOR_HW + 2.6, 1.05, 0.38, M_GRAN, uv=0.5)
# front-wall articulation: steel/brick pilasters, stone datum band, high glow slits
for px in (-42.0, -36.0, -30.0, -24.0, -19.0, 19.0, 24.0, 30.0, 36.0, 42.0):
    C.box('front_pil', px, WY0 - 0.50, ZW + 4.9, 0.62, 0.34, 9.0, M_TRIM, uv=0.5)
    C.box('front_fin', px, WY0 - 0.60, ZW + 9.5, 0.26, 0.30, 5.0, M_STEELD, uv=0.4)
slab('front_band', -WX - 0.2, WX + 0.2, WY0 - 0.56, WY0 - 0.38, ZW + 3.05, ZW + 3.45, M_GRAN, uv=1 / 2.4)
slab('front_band2', -WX - 0.2, WX + 0.2, WY0 - 0.54, WY0 - 0.38, ZW + 8.65, ZW + 8.95, M_GRAN, uv=1 / 2.4)
for sx in (-1, 1):
    C.box('front_sky', sx * 30.0, WY0 - 0.47, ZW + 8.05, 18.0, 0.10, 0.55, M_SKY, uv=0.5)
# entrance canopy (steel slab + tie rods)
ZCAN = ZW + DOOR_H + 2.32
C.box('canopy', 0, WY0 - 2.1, ZCAN, 31.0, 5.0, 0.24, M_STEELD, uv=0.4)
C.box('canopy_top', 0, WY0 - 2.1, ZCAN + 0.16, 30.4, 4.4, 0.10, M_STEEL, uv=0.4)
C.box('canopy_edge', 0, WY0 - 4.56, ZCAN, 31.2, 0.16, 0.36, M_GOLD, uv=0.5)
for sx in (-11.0, -5.5, 0.0, 5.5, 11.0):
    for sy in (-3.7, -0.9): C.cyl('tie', sx, WY0 + sy, ZCAN + 0.12, ZCAN + 1.35, 0.045, M_STEELD, seg=6, uv=0.5)
# plaque "秦始皇帝陵博物院" above the stone lintel, below the canopy
PLQZ = ZW + DOOR_H + 1.36
C.box('plq_board', 0, WY0 - 0.56, PLQZ, 12.6, 0.22, 1.44, M_BOARD, uv=0.5)
C.text_plane('plq_text', '', 12.1, 1.10, (0, WY0 - 0.68, PLQZ), M_PLQ, facing='front')
for dz in (-0.66, 0.66): C.box('plq_fr_h', 0, WY0 - 0.68, PLQZ + dz, 12.8, 0.08, 0.10, M_GOLD, uv=0.5)
for dx in (-6.25, 6.25): C.box('plq_fr_v', dx, WY0 - 0.68, PLQZ, 0.10, 0.08, 1.44, M_GOLD, uv=0.5)
# tiny glowing door indicators / warm interior light box behind portal
C.box('portal_glow', 0, WY0 + 0.5, ZW + DOOR_H + 0.35, 2 * DOOR_HW - 1.0, 0.08, 0.34, M_WARM, uv=0.5)

# ================================================================ interior: ceiling, skylight bands, steel trusses & columns
# flat dark ceiling at z=12.02 (under the gable roof), spanning inside the walls
slab('ceiling', -WX + 0.6, WX - 0.6, WY0 + 0.6, WY1 - 0.6, 11.90, 12.06, M_STEELD, uv=0.2)
# glowing ceiling light bands (采光带) — 4 long strips, cool white + warm center
for xx, w, mat in [(-27.0, 1.5, M_SKY), (-9.0, 1.5, M_SKY), (9.0, 1.5, M_SKY), (27.0, 1.5, M_SKY)]:
    C.box('band_%d' % int(xx), xx, 4.0, 11.86, w, 33.0, 0.10, mat, uv=0.5)
    C.box('bandframe_%d' % int(xx), xx, 4.0, 11.88, w + 0.4, 33.6, 0.10, M_STEELD, uv=0.5)
# gable roof (outside)
RX0, RX1 = -46.8, 46.8; RY0, RY1 = -20.4, 28.2; ZE, ZRIDGE = 12.05, 16.55
roof_slope('roof_l', RX0, ZE, 0.0, ZRIDGE, RY0, RY1, M_ROOF, uv=0.35)
roof_slope('roof_r', 0.0, ZRIDGE, RX1, ZE, RY0, RY1, M_ROOF, uv=0.35)
# roof ribs (standing seam) every 2.6 m on both slopes
for k in range(26):
    yy = RY0 + 1.0 + k * 1.86
    for (xa, za, xb, zb, rng) in ((RX0, ZE, 0.0, ZRIDGE, (-1, 1)), (0.0, ZRIDGE, RX1, ZE, (-1, 1))):
        xm, zm = (xa + xb) / 2, (za + zb) / 2
        ang = math.atan2(zb - za, xb - xa)
        ob = C.box('rib', xm, yy, zm + 0.07, math.hypot(xb - xa, zb - za), 0.10, 0.10, M_STEELD, uv=0.4)
        # no rotation support about Y in C.box; skip rotation -> use flat ridge strips instead (cheap ribs omitted)
        bpy.data.objects.remove(ob, do_unlink=True)
# ridge monitor skylight (采光带) + ridge cap + eaves fascia / gutter
C.box('ridge_mon', 0, (RY0 + RY1) / 2, ZRIDGE + 0.62, 5.6, RY1 - RY0 - 2.0, 1.25, M_SKY, uv=0.5)
C.box('ridge_cap', 0, (RY0 + RY1) / 2, ZRIDGE + 1.34, 6.6, RY1 - RY0, 0.24, M_STEELD, uv=0.4)
C.box('ridge_cap2', 0, (RY0 + RY1) / 2, ZRIDGE + 1.52, 4.2, RY1 - RY0, 0.14, M_ROOF, uv=0.4)
for k in range(12):
    yy = RY0 + 1.9 + k * 3.9
    C.box('mon_mullion', 0, yy, ZRIDGE + 0.66, 5.75, 0.16, 1.28, M_STEELD, uv=0.4)
for sx, xa, za in ((-1, RX0, ZE), (1, RX1, ZE)):
    C.box('eave_fascia', sx * (abs(xa) - 0.02), (RY0 + RY1) / 2, za - 0.12, 0.26, RY1 - RY0 + 0.3, 0.44, M_STEELD, uv=0.4)
    C.cyl('gutter', sx * (abs(xa) + 0.14), (RY0 + RY1) / 2, za - 0.24, za - 0.04, 0.14, M_STEELD, seg=8, uv=0.4) if False else None
# trusses + columns (6 trusses at y = -14,-7,0,7,14,21)
TRUSS_Y = [-14.0, -7.0, 0.0, 7.0, 14.0, 21.0]
for ty in TRUSS_Y:
    truss('tr_%d' % int(ty), ty, x_span=43.6, z_bot=10.62, z_rise=1.28, panels=14)
    for sx in (-1, 1):
        steel_col('col_%d_%d' % (int(ty), sx), sx * 43.4, ty, ZT, 10.75, w=0.66)
# longitudinal purlins / tie beams between trusses
for sx in (-1, 1):
    C.box('purlin_low', sx * 43.4, 3.5, 10.55, 0.30, 38.0, 0.34, M_STEEL, uv=0.4)
    C.box('purlin_top', sx * 36.0, 3.5, 11.45, 0.22, 38.0, 0.26, M_STEEL, uv=0.4)
    C.box('purlin_mid', sx * 22.0, 3.5, 12.35, 0.22, 38.0, 0.26, M_STEEL, uv=0.4)
    C.box('purlin_mid2', sx * 8.0, 3.5, 12.75, 0.22, 38.0, 0.26, M_STEEL, uv=0.4)

# ================================================================ excavated pit: lower/thinner rammed-earth partition walls + dense front array
XL = [-25.0, -15.0, -5.0, 5.0, 15.0, 25.0]      # 6 longitudinal partition walls -> 7 lanes (5 inner lanes ~9 m wide)
YT = [9.0, 18.2]                                 # transverse partition walls (front dense section | rear sparse section)
PIT_Y0, PIT_Y1 = PITY0 + 0.55, PITY1 - 0.55
for i, xw in enumerate(XL):
    zt_ = 2.02 - 0.04 * (i % 2)                  # partition walls ~1.7 m above pit floor; 1.9 m figures stand proud (heads/shoulders above)
    slab('lwall_%d' % i, xw - 0.50, xw + 0.50, PIT_Y0, PIT_Y1, ZPIT, zt_, M_EARTH, uv=1 / 2.2, uv_off=(0.13 * i, 0.07))
    slab('lwall_cap_%d' % i, xw - 0.61, xw + 0.61, PIT_Y0, PIT_Y1, zt_, zt_ + 0.09, M_EARTH2, uv=1 / 2.2)
for j, yw in enumerate(YT):
    zt_ = 1.96 - 0.04 * (j % 2)
    slab('twall_%d' % j, PITX0 + 0.55, PITX1 - 0.55, yw - 0.50, yw + 0.50, ZPIT, zt_, M_EARTH, uv=1 / 2.2, uv_off=(0.21, 0.11 * j))
    slab('twall_cap_%d' % j, PITX0 + 0.55, PITX1 - 0.55, yw - 0.61, yw + 0.61, zt_, zt_ + 0.09, M_EARTH2, uv=1 / 2.2)
# loose earthen floor patches (mostly in the gaps / side lanes)
for (dx, dy, w, d) in [(-27.8, -8.2, 2.2, 1.6), (12.6, 9.8, 5.0, 1.4), (0.0, 20.6, 10.0, 1.3), (-20.0, 12.2, 3.6, 1.4), (26.8, -3.0, 2.0, 2.6)]:
    slab('dust', dx - w / 2, dx + w / 2, dy - d / 2, dy + d / 2, ZPIT, ZPIT + 0.03, M_EARTH, uv=1 / 2.2)

# ================================================================ terracotta array (instanced, decimated templates): dense front formation
TEMPLATES = {}
def asset_template(key, path, dec_ratio=None):
    if key in TEMPLATES: return TEMPLATES[key]
    ob = C.import_join(path, name='tpl_' + key)
    if dec_ratio:
        m = ob.modifiers.new('dec', 'DECIMATE'); m.decimate_type = 'COLLAPSE'; m.ratio = dec_ratio; m.use_collapse_triangulate = True
        bpy.context.view_layer.objects.active = ob; bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True)
        bpy.ops.object.modifier_apply(modifier=m.name)
    mn, mx = C.bbox_world([ob]); ext = mx - mn
    cx, cy = (mn.x + mx.x) / 2, (mn.y + mx.y) / 2
    for v in ob.data.vertices:
        v.co.x -= cx; v.co.y -= cy; v.co.z -= mn.z
    ob.data.update(); ob.matrix_world = C.Matrix.Identity(4)
    ob['_tpl'] = 1; ob.hide_render = True; ob.hide_viewport = True
    ob.data.calc_loop_triangles()
    print('TPL', key, 'tris', len(ob.data.loop_triangles), 'ext', [round(v, 2) for v in ext], flush=True)
    TEMPLATES[key] = (ob, ext)
    return TEMPLATES[key]


def put(key, path, dec_ratio, x, y, z, fit_h, rotz=0.0, name=None, lean=0.0):
    tpl, ext = asset_template(key, path, dec_ratio)
    ob = tpl.copy(); ob.data = tpl.data; ob.name = name or key
    if '_tpl' in ob: del ob['_tpl']
    ob.hide_render = False; ob.hide_viewport = False
    bpy.context.scene.collection.objects.link(ob)
    s = fit_h / ext.z
    R = C.Matrix.Rotation(rotz, 4, 'Z') @ C.Matrix.Rotation(lean, 4, 'X')
    ob.matrix_world = C.Matrix.Translation(C.Vector((x, y, z))) @ R @ C.Matrix.Diagonal((s, s, s, 1.0))
    return ob

FAB_STAND = os.path.join(FABM, 'terracotta_warrior_pixol3d.glb')
FAB_ARCHER = os.path.join(FABM, 'chinese_kneeling_archer_qin_raw_scan.glb')
CLAY = os.path.join(TX, 'ancient_warrior_clay.glb')
random.seed(20261222)
ZARR = ZPIT + 0.02
LANES = [-28.0, -22.2, -17.8, -12.2, -7.8, -2.2, 2.2, 7.8, 12.2, 17.8, 22.2, 28.0]   # 12 columns: 5 inner lanes (pairs) + 2 end lanes (singles)
ROWS_FRONT = [-6.4, -4.2, -2.0, 0.2, 2.4, 4.6, 6.8]                                  # 7 dense rows (13.2 m) in the front section
ROWS_REAR = [11.4, 14.2, 17.0]                                                       # 3 sparse rows behind the transverse wall
# hero figures (Fab): standing warriors flanking the camera lane + centre lane; kneeling archers inside the camera lane
HERO_STAND = [(-12.2, -6.4, 0.08)]
HERO_ARCH = [(-7.65, -1.2, -0.35), (-12.35, 2.6, 0.35)]
HEROES = [(x, y) for x, y, _ in HERO_STAND] + [(x, y) for x, y, _ in HERO_ARCH]
# Fab standing warrior: the GLB is built from 7 overlapping partial shells (148k tris); any decimation below ~0.8 breaks it,
# so keep it at full resolution and use it ONCE as the central hero (foreground-left). Front-row escorts are clay-recoloured mint warriors.
TEMPLATES.pop('fab_stand', None)
put('fab_stand', FAB_STAND, None, HERO_STAND[0][0], HERO_STAND[0][1], ZARR, 1.92, rotz=HERO_STAND[0][2], name='hero_stand_0')
for i, (hx, hy, rz) in enumerate(HERO_ARCH):
    put('fab_arch', FAB_ARCHER, 0.42, hx, hy, ZARR, 1.24, rotz=math.pi + rz, name='hero_archer_%d' % i)

n_clay = 0; n_front = 0
def place_clay(x, y, z=ZARR, h=1.88, rz=None):
    global n_clay
    put('clay_warrior', CLAY, 0.085, x + random.uniform(-0.10, 0.10), y + random.uniform(-0.10, 0.10), z,
        h + random.uniform(-0.035, 0.035), rotz=random.uniform(-0.07, 0.07) if rz is None else rz,
        name='arr_%d' % n_clay, lean=random.uniform(-0.025, 0.025))
    n_clay += 1

for ri, ry in enumerate(ROWS_FRONT):
    for ci, cx in enumerate(LANES):
        if any(abs(cx - hx) < 0.9 and abs(ry - hy) < 0.9 for hx, hy in HEROES): continue
        place_clay(cx, ry); n_front += 1
for ri, ry in enumerate(ROWS_REAR):
    for ci, cx in enumerate(LANES):
        if ri == 2 and abs(cx) < 10: continue             # the very back row: side lanes only
        place_clay(cx, ry, h=1.86)
    if ri < 2:
        place_clay(-28.0, ry + 0.55, h=1.62)              # one fallen / shorter figure as variety
print('clay warriors placed', n_clay, 'front', n_front, 'heroes', len(HEROES), flush=True)

# ================================================================ forecourt: stele, lions, ticket gates, lamps
# big stone stele "秦始皇帝陵博物院" left of the walkway
sx0, sy0 = -17.5, -35.0
slab('stele_base', sx0 - 1.8, sx0 + 1.8, sy0 - 0.9, sy0 + 0.9, 0.0, 0.62, M_GRAN, uv=1 / 2.2)
slab('stele_base2', sx0 - 1.5, sx0 + 1.5, sy0 - 0.65, sy0 + 0.65, 0.62, 0.98, M_TRIM, uv=0.5)
slab('stele_slab', sx0 - 1.28, sx0 + 1.28, sy0 - 0.26, sy0 + 0.26, 0.98, 4.75, M_GRAN, uv=1 / 2.2)
slab('stele_cap', sx0 - 1.48, sx0 + 1.48, sy0 - 0.38, sy0 + 0.38, 4.75, 5.05, M_TRIM, uv=0.5)
slab('stele_cap2', sx0 - 0.9, sx0 + 0.9, sy0 - 0.34, sy0 + 0.34, 5.05, 5.22, M_TRIM, uv=0.5)
C.text_plane('stele_face', '', 2.25, 3.55, (sx0, sy0 - 0.275, 2.86), M_STELE, facing='front')
C.cyl('stele_finial', sx0, sy0, 5.22, 5.62, 0.28, M_TRIM, seg=10, r_top=0.05, uv=0.5)
# right side: low orientation board + ticket booth
slab('booth', 15.0, 19.0, -35.5, -32.7, 0.0, 2.7, M_STEELD, uv=0.4)
slab('booth_roof', 14.4, 19.6, -36.1, -32.1, 2.7, 2.92, M_STEEL, uv=0.4)
slab('booth_win', 15.5, 18.5, -35.62, -35.5, 1.15, 2.2, M_WIN, uv=0.5)
slab('booth_base', 14.6, 19.4, -36.0, -32.2, 0.0, 0.32, M_GRAN, uv=0.5)
C.box('booth_sign', 17.0, -36.25, 2.86, 3.6, 0.12, 0.46, M_GOLD, uv=0.5)
# ticket gates across the walkway at y=-29.0: 4 posts + 3 lanes with glass/flap leaves, lit indicators
GATE_Y = -29.0
for k in range(5):
    gx = -6.0 + k * 3.0
    C.box('gate_post', gx, GATE_Y, 0.60, 0.34, 0.92, 1.20, M_STEEL, uv=0.4)
    C.box('gate_top', gx, GATE_Y, 1.25, 0.42, 1.0, 0.12, M_STEELD, uv=0.4)
    C.box('gate_led', gx, GATE_Y - 0.47, 1.10, 0.30, 0.05, 0.12, M_GREEN, uv=0.5)
for k in range(4):
    gx = -4.5 + k * 3.0
    C.box('gate_leaf', gx, GATE_Y + 0.30, 0.66, 0.06, 0.55, 0.86, M_GLASS, uv=0.4)
    C.box('gate_leaf2', gx + 0.55, GATE_Y - 0.30, 0.66, 0.06, 0.55, 0.86, M_GLASS, uv=0.4)
for sx in (-1, 1):
    viewing_rail('gate_rail%d' % sx, [(sx * 6.4, GATE_Y), (sx * 7.9, GATE_Y)], z0=0.0, h=1.02, step=1.5)
    C.place_asset(os.path.join(C.KIT, 'ARCH_StoneLion.glb'), loc=(sx * 10.6, -28.0, 0.0), fit_h=2.6, name='lion_%d' % sx)
    slab('lion_ped', sx * 10.6 - 1.0, sx * 10.6 + 1.0, -29.0, -27.0, 0.0, 0.42, M_GRAN, uv=1 / 2.2)
# plaza bollard lamps (stone plinth + dark steel pole + glowing lantern box)
for (lx, ly, hh) in [(-11.0, -40.0, 3.8), (11.0, -40.0, 3.8), (-23.0, -30.0, 3.6), (23.0, -30.0, 3.6), (-34.0, -38.0, 3.6), (34.0, -38.0, 3.6)]:
    C.box('lamp_pl', lx, ly, 0.24, 0.8, 0.8, 0.48, M_GRAN, uv=0.6)
    C.cyl('lamp_pole', lx, ly, 0.48, hh - 0.45, 0.085, M_STEELD, seg=8, uv=0.5)
    C.box('lamp_head', lx, ly, hh - 0.22, 0.40, 0.40, 0.50, M_WARM, uv=0.5)
    C.box('lamp_cap', lx, ly, hh + 0.12, 0.56, 0.56, 0.16, M_STEELD, uv=0.5)

print('built in %.1fs objects %d' % (time.time() - T0, len([o for o in bpy.context.scene.objects if o.type == 'MESH' and not o.get('_tpl')])), flush=True)

SOURCES = [
    'Fab / Pixol3d "terracotta_warrior_pixol3d.glb" (CC-BY per lead; see docs/FAB_SCANS.md) — standing terracotta warrior, decimated 148,080 -> ~12k tris, instanced x5 at the pit front',
    'Fab "chinese_kneeling_archer_qin_raw_scan.glb" (free Fab scan, lead download) — kneeling Qin archer scan, decimated 29,842 -> ~12k tris x2',
    'mint.gg CC0 ancient-chinese-warrior (recoloured to fired clay: ancient_warrior_clay.glb), decimated 19.6k -> ~3.5k tris, 52 instances in the corridor array',
    'ARCH_StoneLion.glb (project self-built arch kit); Poly Haven CC0 PBR: brick_wall_13, granite_tile, brick_pavement_02, brown_mud_dry / brown_mud_02 (loess rammed earth), dark_wooden_planks, roof_tiles_14',
    'Generated: plaques/stele "秦始皇帝陵博物院" (plaque_museum.jpg, stele_museum.jpg via Pillow + KaiTi). Procedural structure: 96x48 m brick terrace + 10-step stair, 90x44 m steel-truss hall (6 Warren trusses, 12 columns, purlins, gable metal roof, glowing ridge skylight monitor + 4 ceiling light bands, brick walls with steel pilasters/clerestory glow), 76x32 m loess excavation with 5 longitudinal + 4 transverse rammed-earth partition walls, viewing rails, ticket gates/booth, stele, lamps, stone lions',
    'Reference photos: Wikimedia Commons 51714-Terracota-Army.jpg (Pit 1), National Geographic 02face-molds, Alamy 3EM25P3 (see docs/landmark_refs/xian/SOURCES.md)',
]
rec = C.finalize(SLUG, '兵马俑 · 秦始皇帝陵博物院（Terracotta Army, Lintong）', SOURCES, origin='front',
                 note='Pit-1 inspired exhibition hall: 90x44x17.9 m steel Warren-truss hall on a 96x48x2.42 m brick terrace; glowing ridge skylight monitor + ceiling light bands; open brick portal 26x7.3 m with canopy + plaque 秦始皇帝陵博物院; forecourt stele, ticket gates/booth, stone lions, lamp bollards; 76x32 m loess excavation with rammed-earth partition walls (5 longitudinal + 4 transverse) and 65 terracotta figures (5 Fab standing + 2 Fab kneeling archers + 58 clay-CC0 instanced).')
print('FINALDONE', rec['bytes'], rec['tris'], rec['bbox_m'], flush=True)
if 'norender' in sys.argv:
    sys.exit(0)

# ================================================================ previews
# interior daylight fill (area lights under the ceiling) + exterior sun; night: warm interior + cool skylight + facade wash
DAY_IN = [dict(type='AREA', name='inA', loc=(-24.0, 4.0, 11.5), target=(-24.0, 4.0, 0.3), energy=20000, color=(1.0, 0.86, 0.70), size=30, size_y=18),
          dict(type='AREA', name='inB', loc=(0.0, 4.0, 11.5), target=(0.0, 4.0, 0.3), energy=25000, color=(1.0, 0.87, 0.72), size=32, size_y=18),
          dict(type='AREA', name='inC', loc=(24.0, 4.0, 11.5), target=(24.0, 4.0, 0.3), energy=20000, color=(1.0, 0.86, 0.70), size=30, size_y=18),
          dict(type='AREA', name='inGate', loc=(0.0, -22.0, 11.4), target=(0.0, -6.0, 2.0), energy=4500, color=(1.0, 0.90, 0.76), size=18, size_y=5)]
NIGHT_L = [dict(type='AREA', name='ninA', loc=(-24.0, 4.0, 11.6), target=(-24.0, 4.0, 0.3), energy=8000, color=(1.0, 0.56, 0.28), size=26, size_y=14),
           dict(type='AREA', name='ninB', loc=(0.0, 4.0, 11.6), target=(0.0, 4.0, 0.3), energy=9500, color=(1.0, 0.56, 0.28), size=28, size_y=14),
           dict(type='AREA', name='ninC', loc=(24.0, 4.0, 11.6), target=(24.0, 4.0, 0.3), energy=8000, color=(1.0, 0.56, 0.28), size=26, size_y=14),
           dict(type='AREA', name='ninGate', loc=(0.0, -19.0, 10.8), target=(0.0, -9.0, 2.0), energy=4500, color=(1.0, 0.74, 0.48), size=22, size_y=4),
           dict(type='SPOT', loc=(0.0, -34.0, 1.0), target=(0.0, -18.5, 8.0), energy=22000, color=(1.0, 0.78, 0.52), angle=70, blend=0.85, radius=0.8),
           dict(type='SPOT', loc=(-20.0, -32.0, 1.0), target=(-22.0, -19.0, 5.0), energy=11000, color=(1.0, 0.78, 0.52), angle=72, blend=0.85, radius=0.8),
           dict(type='SPOT', loc=(20.0, -32.0, 1.0), target=(22.0, -19.0, 5.0), energy=11000, color=(1.0, 0.78, 0.52), angle=72, blend=0.85, radius=0.8),
           dict(type='SPOT', loc=(-17.0, -29.0, 1.0), target=(-17.5, -35.0, 3.0), energy=5000, color=(1.0, 0.82, 0.60), angle=42, blend=0.8, radius=0.5),
           dict(type='POINT', loc=(0.0, -30.0, 3.2), energy=900, color=(1.0, 0.72, 0.42), radius=0.6),
           dict(type='POINT', loc=(-11.0, -40.0, 3.6), energy=380, color=(1.0, 0.66, 0.36), radius=0.5),
           dict(type='POINT', loc=(11.0, -40.0, 3.6), energy=380, color=(1.0, 0.66, 0.36), radius=0.5)]
cfg = {
    'day': dict(sun_energy=4.4, sun_rot=(48, 0, -36), sky=(0.52, 0.65, 0.86), sky_strength=1.15, exposure=0.34, samples=36, ground=(0.19, 0.185, 0.175), lights=DAY_IN,
                views=[('front', (0.0, -84.0, 9.6), (0.0, -8.0, 7.6), 24), ('f34', (58.0, -80.0, 24.0), (0.0, -6.0, 7.0), 29),
                       ('interior', (-10.0, -2.35, 1.98), (-10.0, 10.6, 1.58), 19)]),
    'night': dict(sun_energy=0.08, sun_rot=(55, 0, 150), sun_color=(0.55, 0.68, 1.0), sky=(0.010, 0.018, 0.050), sky_strength=0.45, exposure=1.02, samples=46,
                  ground=(0.035, 0.037, 0.045), lights=NIGHT_L,
                  views=[('night', (32.0, -76.0, 11.5), (0.0, -8.0, 8.6), 29), ('interior_night', (-10.0, -2.35, 1.98), (-10.0, 10.6, 1.58), 19)]),
}
C.render_previews(SLUG, cfg)
print('ALL DONE in %.0fs' % (time.time() - T0))
