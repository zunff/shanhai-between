"""
gen_textures.py — procedural diffuse / RGBA atlases for the Jiangnan vegetation pack.
Run (plain Python with Pillow + numpy, NOT Blender):
    <deps python> tools/blender/vegetation/gen_textures.py
Outputs into tools/blender/vegetation/textures/:
    leaves_<species>.png   RGBA leaf-cluster atlases (alpha = mask)
    bark_<species>.jpg     tiling bark diffuse
    rock_moss.jpg          tiling mossy stone diffuse
    bamboo_culm.jpg        one-internode bamboo culm strip (v tiles per internode)
All shapes / colours are painted from scratch here (no external images).
"""
import os
import sys
import math
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from texlib import (Cell, bez, bez3, tapered_stroke, blade_outline, draw_blade, leaf_curves,
                    draw_leaf, draw_twig, col_mix, col_shade, col_jitter, lerp, clamp,
                    smoothstep, noise_uv, fbm_uv)

TEX = os.path.join(HERE, "textures")
os.makedirs(TEX, exist_ok=True)
R = math.radians


# ============================================================================
#  generic atlas builder
# ============================================================================
def make_atlas(name, drawers, ncols, nrows, cell_px=(512, 512), logical=(1.0, 1.0), bg=(36, 54, 32), S=2, seed=1):
    W, H = ncols * cell_px[0], nrows * cell_px[1]
    atlas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for i, fn in enumerate(drawers):
        col, row = i % ncols, i // ncols
        c = Cell(cell_px[0], cell_px[1], logical[0], logical[1], bg=bg, S=S, seed=seed * 131 + i * 17 + 3)
        fn(c)
        tile = c.finish()
        atlas.paste(tile, (col * cell_px[0], row * cell_px[1]))
    path = os.path.join(TEX, name)
    atlas.save(path, optimize=True, compress_level=9)
    print("  [atlas] %-24s %dx%d  %6.1f KB" % (name, W, H, os.path.getsize(path) / 1024.0))
    return atlas


def fit_tip(base, ang, length, margin=0.045, x0=0.02, x1=0.98, y0=0.02, y1=0.98):
    """shorten a ray from base at angle ang (image coords, radians) so its tip stays in bounds."""
    dx, dy = math.cos(ang), math.sin(ang)
    L = length
    if dx > 1e-6:
        L = min(L, (x1 - margin - base[0]) / dx)
    if dx < -1e-6:
        L = min(L, (x0 + margin - base[0]) / dx)
    if dy > 1e-6:
        L = min(L, (y1 - margin - base[1]) / dy)
    if dy < -1e-6:
        L = min(L, (y0 + margin - base[1]) / dy)
    return max(0.0, L)


def needle_poly(p0, p1, w0, bend=0.0, n=6):
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy) + 1e-9
    nx, ny = -dy / L, dx / L
    left, right = [], []
    for i in range(n + 1):
        t = i / n
        off = bend * L * math.sin(math.pi * t)
        cx = p0[0] + dx * t + nx * off
        cy = p0[1] + dy * t + ny * off
        w = w0 * (1 - t) ** 0.75 * 0.5 + 0.0006
        left.append((cx + nx * w, cy + ny * w))
        right.append((cx - nx * w, cy - ny * w))
    return left + right[::-1]


def draw_needle(c, p0, p1, w0, bend, col):
    c.poly(needle_poly(p0, p1, w0, bend), col)


# ============================================================================
#  1. PINE — 马尾松 needle spray (2x2 atlas, 1024)
# ============================================================================
PINE_BG = (23, 39, 25)
PINE_COLS = dict(deep=(20, 42, 27), dark=(28, 54, 31), mid=(40, 72, 36), light=(62, 92, 42),
                 tip=(94, 118, 50), bright=(118, 136, 60))


def _pine_twig_needles(c, path, rng, k=3, len_mul=1.0, col_pool=None, back=False):
    """emit needles along a polyline path (random direction tangent + spread)."""
    n = len(path)
    cum = [0.0]
    for i in range(1, n):
        cum.append(cum[-1] + math.hypot(path[i][0] - path[i - 1][0], path[i][1] - path[i - 1][1]))
    Ltot = cum[-1]
    pool = col_pool or ([PINE_COLS["deep"], PINE_COLS["dark"], PINE_COLS["mid"]] if back else
                        [PINE_COLS["mid"], PINE_COLS["light"], PINE_COLS["mid"], PINE_COLS["tip"], PINE_COLS["dark"]])
    s = 0.10 * Ltot
    while s < Ltot:
        # locate segment
        j = 0
        while j < n - 2 and cum[j + 1] < s:
            j += 1
        seg = cum[j + 1] - cum[j] + 1e-9
        t = (s - cum[j]) / seg
        px = lerp(path[j][0], path[j + 1][0], t)
        py = lerp(path[j][1], path[j + 1][1], t)
        tang = math.atan2(path[j + 1][1] - path[j][1], path[j + 1][0] - path[j][0])
        nn = k + (1 if rng.random() < 0.25 else 0)
        for q in range(nn):
            if back:
                ang = tang + rng.uniform(-0.78, 0.78)
                length = rng.uniform(0.075, 0.125) * len_mul
            else:
                ang = tang + rng.uniform(-0.72, 0.72) + (0.16 if q == 0 else (-0.18 if q == 1 else 0.0))
                length = rng.uniform(0.085, 0.150) * len_mul
            L = fit_tip((px, py), ang, length, margin=0.028)
            if L < 0.02:
                continue
            p0 = (px + rng.uniform(-0.006, 0.006), py + rng.uniform(-0.006, 0.006))
            p1 = (p0[0] + math.cos(ang) * L, p0[1] + math.sin(ang) * L)
            col = pool[rng.randrange(len(pool))]
            if rng.random() < 0.22:
                col = col_jitter(col, rng, 8, 4)
            draw_needle(c, p0, p1, rng.uniform(0.0115, 0.0155) * (0.9 if back else 1.0),
                        rng.uniform(-0.10, 0.10), col)
        s += rng.uniform(0.0105, 0.016)


def draw_pine_spray(c):
    rng = c.rng
    # main twig + side twigs
    main_tip = (0.50 + rng.uniform(-0.07, 0.07), 0.09 + rng.uniform(0.0, 0.05))
    main = bez((0.50 + rng.uniform(-0.02, 0.02), 1.02), (0.50 + rng.uniform(-0.06, 0.06), 0.55), main_tip, 22)
    twigs = [(main, 0.023, 0.0065)]
    n_side = 8
    side_sign = rng.choice((-1, 1))
    for k in range(n_side):
        side_sign = -side_sign
        t = 0.13 + 0.80 * (k + rng.uniform(0.15, 0.85)) / n_side
        idx = min(len(main) - 2, int(t * (len(main) - 1)))
        bx, by = main[idx]
        ang_out = R(rng.uniform(40, 68))  # from vertical (up)
        L = (0.24 + 0.17 * math.sin(math.pi * (0.15 + 0.8 * t))) * rng.uniform(0.85, 1.12)
        dx, dy = side_sign * math.sin(ang_out), -math.cos(ang_out)
        tip = (bx + dx * L, by + dy * L)
        tip = (min(0.94, max(0.06, tip[0])), min(0.94, max(0.06, tip[1])))
        ctrl = (bx + dx * L * 0.55, by + dy * L * 0.55 - 0.03)
        twigs.append((bez((bx, by), ctrl, tip, 12), 0.014, 0.004))
    # 1) back layer needles (dark, slightly smaller)
    for i, (path, w0, w1) in enumerate(twigs):
        if i == 0:
            continue
        _pine_twig_needles(c, path[1:], rng, k=2, len_mul=0.95, back=True)
    # 2) twigs
    for path, w0, w1 in twigs:
        tapered_stroke(c, path, w0, w1, (82, 58, 38))
        if w0 > 0.015:
            tapered_stroke(c, [(x - 0.004, y) for x, y in path[:-2]], w0 * 0.42, w1 * 0.4, (118, 86, 54))
    # 3) front needles
    for i, (path, w0, w1) in enumerate(twigs):
        _pine_twig_needles(c, path[1:], rng, k=5 if i == 0 else 3, len_mul=1.0, back=False)
    # 4) bright accents at twig tips + a few bud scales
    for i, (path, w0, w1) in enumerate(twigs[:4]):
        tip = path[-1]
        for q in range(5):
            a = rng.uniform(-1.2, 1.2)
            L = fit_tip(tip, a, rng.uniform(0.05, 0.085), margin=0.025)
            if L > 0.02:
                draw_needle(c, tip, (tip[0] + math.cos(a) * L, tip[1] + math.sin(a) * L), 0.011, 0.1,
                            rng.choice((PINE_COLS["tip"], PINE_COLS["bright"], PINE_COLS["light"])))
        c.circle(tip[0], tip[1], 0.011, 0.010, (120, 96, 58))


def gen_pine():
    make_atlas("leaves_pine.png", [draw_pine_spray] * 4, 2, 2, bg=PINE_BG, seed=11)


# ============================================================================
#  2. FIR — 杉木 feathery frond atlas (2x2, 1024)
# ============================================================================
FIR_BG = (20, 38, 30)
FIR_COLS = dict(deep=(18, 42, 34), dark=(24, 54, 38), mid=(34, 70, 44), light=(54, 90, 50),
                tip=(96, 122, 58), bright=(126, 146, 68), axis=(70, 58, 42))


def draw_fir_frond(c, base, ang, L, rng, cols, depth=0, needle_scale=1.0, axis_w=0.015):
    """feathery frond: curved axis with dense linear needles angled forward both sides."""
    dx, dy = math.sin(ang), -math.cos(ang)  # ang from vertical up
    tip = (base[0] + dx * L, base[1] + dy * L)
    L = fit_tip(base, math.atan2(tip[1] - base[1], tip[0] - base[0]), L, margin=0.03)
    dx, dy = math.sin(ang), -math.cos(ang)
    tip = (base[0] + dx * L, base[1] + dy * L)
    side = rng.choice((-1, 1))
    ctrl = (base[0] + dx * L * 0.5 + side * 0.02 * L * 0.3, base[1] + dy * L * 0.5)
    path = bez(base, ctrl, tip, 18)
    cum = [0.0]
    for i in range(1, len(path)):
        cum.append(cum[-1] + math.hypot(path[i][0] - path[i - 1][0], path[i][1] - path[i - 1][1]))
    Ltot = cum[-1]
    # axis
    tapered_stroke(c, path, axis_w * (0.9 if depth else 1.0), 0.004, cols["axis"])
    s = 0.04 * Ltot
    pool = [cols["mid"], cols["mid"], cols["light"], cols["dark"], cols["tip"]]
    while s < Ltot:
        j = 0
        while j < len(path) - 2 and cum[j + 1] < s:
            j += 1
        seg = cum[j + 1] - cum[j] + 1e-9
        t = (s - cum[j]) / seg
        px = lerp(path[j][0], path[j + 1][0], t)
        py = lerp(path[j][1], path[j + 1][1], t)
        tang = math.atan2(path[j + 1][1] - path[j][1], path[j + 1][0] - path[j][0])
        frac = s / Ltot
        for sd in (-1, 1):
            spread = R(rng.uniform(52, 66))
            nang = tang + sd * spread + R(rng.uniform(-6, 6))
            nl = (0.085 - 0.028 * frac) * needle_scale * rng.uniform(0.85, 1.15) * (0.82 if Ltot < 0.4 else 1.0)
            nl = nl * min(1.0, (1.0 - frac) * 4.5 + 0.35)
            end = (px + math.cos(nang) * nl, py + math.sin(nang) * nl)
            if not (0.025 < end[0] < 0.975 and 0.025 < end[1] < 0.975):
                nl *= 0.6
                end = (px + math.cos(nang) * nl, py + math.sin(nang) * nl)
            col = pool[rng.randrange(len(pool))]
            if frac > 0.86 and rng.random() < 0.6:
                col = rng.choice((cols["tip"], cols["bright"]))
            draw_needle(c, (px + sd * 0.003, py), end, 0.0155 * needle_scale, -sd * 0.14, col)
        s += rng.uniform(0.0105, 0.0135) * (0.9 + 0.35 * min(1.0, Ltot / 0.7))
    # sub-branchlets (make it feathery, 3-4 per frond)
    if depth == 0:
        for k in range(4):
            tt = 0.20 + 0.56 * (k + rng.uniform(0.15, 0.85)) / 4
            idx = min(len(path) - 2, int(tt * (len(path) - 1)))
            bx, by = path[idx]
            sd = -1 if k % 2 == 0 else 1
            if rng.random() < 0.3:
                sd = -sd
            sub_ang = ang + sd * R(rng.uniform(34, 52))
            sub_L = (0.40 + 0.20 * math.sin(math.pi * tt)) * L
            draw_fir_frond(c, (bx, by), sub_ang, sub_L, rng, cols, depth=1, needle_scale=0.86, axis_w=0.009)


def draw_fir_spray(c, variant=0):
    rng = c.rng
    back_cols = dict(FIR_COLS, axis=(54, 46, 36))
    back_cols = {k: col_shade(v, 0.80) for k, v in FIR_COLS.items()}
    cols = FIR_COLS
    # back fronds
    for ang_deg, L in ((-56, 0.74), (58, 0.72), (-30, 0.83), (33, 0.82)):
        base = (0.5 + rng.uniform(-0.03, 0.03), 0.98)
        draw_fir_frond(c, base, R(ang_deg + rng.uniform(-5, 5)), L * rng.uniform(0.9, 1.04), rng, back_cols, 0)
    # front fronds
    for ang_deg, L in ((-13, 0.86), (15, 0.85), (0, 0.93)):
        base = (0.5 + rng.uniform(-0.025, 0.025), 1.0)
        draw_fir_frond(c, base, R(ang_deg + rng.uniform(-4, 4)), L * rng.uniform(0.9, 1.02), rng, cols, 0)


def gen_fir():
    make_atlas("leaves_fir.png", [draw_fir_spray] * 4, 2, 2, bg=FIR_BG, seed=23)


# ============================================================================
#  3. MAPLE — palmate autumn leaves (2x2: orange / crimson / amber / mixed)
# ============================================================================
MAPLE_BG = {"orange": (112, 52, 28), "crimson": (92, 36, 30), "amber": (124, 82, 32), "mixed": (108, 48, 28)}
MAPLE_PALS = {
    "orange": dict(mid=(200, 76, 22), inner=(222, 98, 28), light=(240, 130, 40), dark=(126, 38, 18),
                   vein=(250, 180, 84), edge=(86, 26, 16), bg=(96, 38, 18)),
    "crimson": dict(mid=(158, 30, 28), inner=(182, 42, 30), light=(210, 64, 38), dark=(92, 18, 24),
                    vein=(238, 130, 76), edge=(66, 14, 20), bg=(76, 24, 22)),
    "amber": dict(mid=(212, 122, 26), inner=(230, 146, 36), light=(246, 176, 58), dark=(140, 70, 20),
                  vein=(255, 216, 120), edge=(100, 50, 18), bg=(108, 64, 22)),
    "scarlet": dict(mid=(182, 46, 22), inner=(206, 66, 26), light=(228, 92, 34), dark=(106, 24, 18),
                    vein=(248, 156, 66), edge=(76, 18, 16), bg=(92, 34, 18)),
}
MAPLE_LOBES = [(0, 1.0, 14.0), (42, 0.92, 13.5), (-42, 0.92, 13.5), (86, 0.68, 13.0), (-86, 0.68, 13.0),
               (130, 0.42, 11.0), (-130, 0.42, 11.0)]


def maple_outline(cx, cy, r, rot_deg, seed=0):
    rng = random.Random(seed)
    N = 260
    phase = rng.uniform(0, 6.28)
    pts = []
    for i in range(N):
        th = -180.0 + 360.0 * i / N
        rad = 0.16
        for ang, lr, sig in MAPLE_LOBES:
            d = abs(((th - ang + 180) % 360) - 180)
            v = lr * math.exp(-(d / sig) ** 1.35)
            if v > rad:
                rad = v
        ser = 1.0 + 0.040 * math.sin(R(th) * 0.62 + phase) + 0.018 * math.sin(R(th) * 1.3 + phase * 2.1)
        rr = r * rad * ser
        a = R(th + rot_deg)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


def draw_maple_leaf(c, cx, cy, r, rot_deg, pal, seed, rng=None, veins=True):
    rng = rng or random.Random(seed + 5)
    pts = maple_outline(cx, cy, r, rot_deg, seed)
    c.poly(pts, pal["mid"])
    # inner lighter body (offset toward light: up-left)
    ox, oy = -0.09 * r, -0.11 * r
    c.poly([(cx + ox + (x - cx) * 0.74, cy + oy + (y - cy) * 0.74) for x, y in pts], pal["inner"])
    c.poly([(cx + ox * 1.7 + (x - cx) * 0.42, cy + oy * 1.7 + (y - cy) * 0.42) for x, y in pts], pal["light"])
    # veins
    if veins:
        for ang, lr, sig in MAPLE_LOBES:
            a = R(ang + rot_deg + rng.uniform(-2.5, 2.5))
            tip = (cx + math.cos(a) * r * lr * 0.86, cy + math.sin(a) * r * lr * 0.86)
            mid = (cx + math.cos(a) * r * lr * 0.45 - 0.04 * r, cy + math.sin(a) * r * lr * 0.45 - 0.04 * r)
            tapered_stroke(c, [((cx + tip[0]) / 2, (cy + tip[1]) / 2), (cx * 0.65 + tip[0] * 0.35, cy * 0.65 + tip[1] * 0.35), tip],
                           r * 0.050 + 0.006, 0.005, pal["vein"])
            # side veinlets
            for k in (0.34, 0.52, 0.68):
                px = cx + math.cos(a) * r * lr * k
                py = cy + math.sin(a) * r * lr * k
                for sd in (-1, 1):
                    sa = a + sd * R(34 + rng.uniform(-6, 6))
                    ln = r * lr * (0.27 - 0.18 * k) * rng.uniform(0.8, 1.15)
                    c.line([(px, py), (px + math.cos(sa) * ln, py + math.sin(sa) * ln)], pal["vein"], r * 0.022 + 0.003)
    # outline
    c.line(pts + [pts[0]], pal["edge"], 0.0038, joint="curve")
    # a few warm blotches for organic colour
    for _ in range(3):
        a = rng.uniform(-0.8, 0.8)
        bx = cx + rx_off(r, a, rng)
        by = cy + rx_off(r, a, rng) * 0.5
        c.circle(bx, by, r * rng.uniform(0.06, 0.13), r * rng.uniform(0.05, 0.10), col_jitter(pal["inner"], rng, 10, 5))


def rx_off(r, a, rng):
    return r * rng.uniform(-0.28, 0.28)


def draw_maple_cluster(c, mode):
    rng = c.rng
    names = {"orange": ["orange", "orange", "orange", "scarlet", "amber"],
             "crimson": ["crimson", "crimson", "scarlet", "crimson", "orange"],
             "amber": ["amber", "amber", "amber", "orange", "amber"],
             "mixed": ["orange", "crimson", "amber", "scarlet", "orange", "amber", "crimson"]}[mode]
    # twig skeleton: main twig from bottom centre + two side twigs
    twig_col = (84, 50, 34)
    main = bez((0.50, 1.02), (0.46, 0.72), (0.50, 0.36), 12)
    t1 = bez((0.48, 0.78), (0.32, 0.68), (0.30, 0.52), 8)
    t2 = bez((0.50, 0.72), (0.66, 0.62), (0.70, 0.48), 8)
    for pth, w0 in ((main, 0.024), (t1, 0.013), (t2, 0.013)):
        tapered_stroke(c, pth, w0, 0.006, twig_col)
        c.line([(x - 0.003, y) for x, y in pth[:-1]], col_shade(twig_col, 1.55), 0.004)
    # back leaves (lower, darker) -> front top leaf
    specs = [
        # (base x, base y, rot deg, r, palette index, darken)
        (0.44, 0.90, -146, 0.215, 3, 0.86),
        (0.57, 0.89, 148, 0.21, 4, 0.84),
        (0.40, 0.76, -112, 0.255, 1, 0.90),
        (0.61, 0.76, 114, 0.255, 2, 0.90),
        (0.36, 0.62, -84, 0.275, 0, 0.94),
        (0.65, 0.63, 86, 0.275, 1, 0.94),
        (0.45, 0.62, -42, 0.30, 2, 0.96),
        (0.57, 0.62, 44, 0.295, 0, 0.97),
        (0.50, 0.56, -8, 0.315, 1, 1.0),
        (0.50, 0.50, 10, 0.27, 0, 1.0),
        (0.42, 0.52, -60, 0.24, 3, 1.0),
    ]
    order = sorted(range(len(specs)), key=lambda i: specs[i][5])
    for i in order:
        bx, by, rot, r, pi_, dark = specs[i]
        rot += rng.uniform(-7, 7)
        pal = MAPLE_PALS[names[pi_ % len(names)]]
        if dark < 1.0:
            pal = {k: (col_shade(v, dark) if isinstance(v, tuple) else v) for k, v in pal.items()}
        draw_maple_leaf(c, bx, by, r, rot, pal, seed=i * 13 + 7, rng=rng)


def gen_maple():
    make_atlas("leaves_maple.png",
               [lambda c: draw_maple_cluster(c, "orange"), lambda c: draw_maple_cluster(c, "crimson"),
                lambda c: draw_maple_cluster(c, "amber"), lambda c: draw_maple_cluster(c, "mixed")],
               2, 2, bg=(116, 56, 30), seed=37)


# ============================================================================
#  4. GINKGO — fan leaves (2x2: golden / amber / yellow-green / bright)
# ============================================================================
GINKGO_PALS = {
    "gold": dict(mid=(232, 176, 36), light=(250, 212, 76), dark=(178, 122, 24), vein=(200, 134, 28),
                 edge=(112, 72, 20), inner=(242, 194, 50), pet=(144, 106, 40)),
    "amber": dict(mid=(234, 148, 26), light=(248, 184, 54), dark=(176, 98, 20), vein=(198, 112, 18),
                  edge=(110, 56, 16), inner=(242, 168, 38), pet=(140, 88, 34)),
    "lime": dict(mid=(198, 178, 46), light=(226, 206, 78), dark=(144, 130, 34), vein=(154, 132, 30),
                 edge=(84, 74, 22), inner=(214, 194, 60), pet=(122, 102, 38)),
    "bright": dict(mid=(244, 196, 50), light=(254, 224, 92), dark=(198, 144, 32), vein=(212, 156, 36),
                   edge=(120, 80, 22), inner=(250, 212, 72), pet=(152, 114, 44)),
}


def draw_ginkgo_leaf(c, cx, cy, r, rot_deg, pal, seed=0):
    """fan leaf: base at (cx,cy), fan opens along rot_deg (image coords, -90 = up)."""
    rng = random.Random(seed + 3)
    a0 = R(rot_deg)
    # petiole
    px_, py_ = -math.cos(a0), -math.sin(a0)
    pet_len = r * rng.uniform(0.42, 0.62)
    pet = bez((cx + px_ * pet_len, cy + py_ * pet_len), (cx + px_ * pet_len * 0.5 + 0.02 * r, cy + py_ * pet_len * 0.5),
              (cx, cy), 6)
    c.line(pet, pal["pet"], r * 0.060 + 0.004)
    # fan outline
    N = 52
    arc = []
    ph = rng.uniform(0, 3.14)
    for i in range(N + 1):
        th = -54.0 + 108.0 * i / N
        rr = r * (0.90 + 0.10 * math.cos(R(th) * 1.25))
        notch = 0.26 * math.exp(-(th / 5.2) ** 2) + 0.07 * math.exp(-((abs(th) - 25.0) / 5.0) ** 2)
        rr *= (1.0 - notch)
        rr *= 1.0 + 0.028 * math.sin(R(th) * 4.2 + ph)
        a = a0 + R(th)
        arc.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    outline = [(cx, cy)] + arc
    c.poly(outline, pal["mid"])
    # inner lit fan
    inner = [(cx + (x - cx) * 0.80, cy + (y - cy) * 0.80) for x, y in arc]
    c.poly([(cx, cy)] + inner, pal["inner"])
    # veins (dichotomous fan)
    for k in range(17):
        th = -49.0 + 98.0 * k / 16 + rng.uniform(-1.2, 1.2)
        rr = r * (0.90 + 0.10 * math.cos(R(th) * 1.25))
        notch = 0.26 * math.exp(-(th / 5.2) ** 2)
        rr *= (1.0 - notch) * rng.uniform(0.86, 0.95)
        a = a0 + R(th)
        start = (cx + math.cos(a) * r * 0.10, cy + math.sin(a) * r * 0.10)
        end = (cx + math.cos(a) * rr, cy + math.sin(a) * rr)
        mid = (cx + math.cos(a + R(4)) * rr * 0.55, cy + math.sin(a + R(4)) * rr * 0.55)
        c.line([start, mid, end], pal["vein"], r * 0.022 + 0.0022, joint="curve")
    c.line(outline + [arc[0]], pal["edge"], 0.0038, joint="curve")


def draw_ginkgo_cluster(c, mode):
    rng = c.rng
    pal_names = {"gold": ["gold", "gold", "bright", "amber", "lime"],
                 "amber": ["amber", "amber", "gold", "amber", "bright"],
                 "lime": ["lime", "lime", "gold", "lime", "amber"],
                 "bright": ["bright", "gold", "bright", "amber", "lime"]}[mode]
    twig = (96, 72, 42)
    main = bez((0.50, 1.02), (0.48, 0.78), (0.51, 0.48), 8)
    s1 = bez((0.49, 0.74), (0.34, 0.64), (0.28, 0.50), 6)
    s2 = bez((0.50, 0.72), (0.66, 0.62), (0.73, 0.50), 6)
    s3 = bez((0.50, 0.62), (0.55, 0.44), (0.58, 0.30), 6)
    for pth, w0 in ((main, 0.026), (s1, 0.014), (s2, 0.014), (s3, 0.013)):
        tapered_stroke(c, pth, w0, 0.007, twig)
        c.line([(x - 0.003, y) for x, y in pth[:-1]], col_shade(twig, 1.5), 0.004)
    specs = [
        # base x, base y, rot (deg, -90=up), radius, palette idx, darken
        (0.42, 0.80, 140, 0.150, 3, 0.84),
        (0.58, 0.82, 40, 0.150, 4, 0.84),
        (0.34, 0.66, 168, 0.175, 1, 0.88),
        (0.66, 0.68, 12, 0.175, 2, 0.88),
        (0.30, 0.54, 205, 0.170, 0, 0.90),
        (0.72, 0.56, -28, 0.170, 3, 0.90),
        (0.40, 0.60, 118, 0.185, 2, 0.95),
        (0.62, 0.60, 62, 0.185, 0, 0.95),
        (0.48, 0.55, 175, 0.165, 4, 0.96),
        (0.55, 0.55, 8, 0.160, 1, 0.96),
        (0.47, 0.50, 90, 0.185, 0, 1.0),
        (0.56, 0.52, 70, 0.170, 3, 1.0),
        (0.42, 0.46, 108, 0.180, 2, 1.0),
        (0.52, 0.40, 84, 0.165, 3, 1.0),
        (0.58, 0.38, 62, 0.150, 0, 1.0),
        (0.36, 0.46, 130, 0.150, 4, 1.0),
    ]
    order = sorted(range(len(specs)), key=lambda i: specs[i][5])
    for i in order:
        bx, by, rot, r, pi_, dark = specs[i]
        pal = GINKGO_PALS[pal_names[pi_ % len(pal_names)]]
        if dark < 1.0:
            pal = {k: (col_shade(v, dark) if isinstance(v, tuple) else v) for k, v in pal.items()}
        draw_ginkgo_leaf(c, bx, by, r, rot + rng.uniform(-10, 10), pal, seed=i * 7 + 1)


def gen_ginkgo():
    make_atlas("leaves_ginkgo.png",
               [lambda c: draw_ginkgo_cluster(c, m) for m in ("gold", "amber", "lime", "bright")],
               2, 2, bg=(134, 98, 36), seed=41)


# ============================================================================
#  5. CAMPHOR — glossy evergreen cluster (2x2, 1024)
# ============================================================================
CAMPHOR_PALS = {
    "deep": dict(mid=(34, 72, 38), light=(60, 100, 46), dark=(20, 48, 30), vein=(114, 136, 68), edge=(16, 38, 26),
                 gloss=(112, 138, 66), vein2=(80, 108, 52)),
    "olive": dict(mid=(58, 90, 40), light=(88, 116, 48), dark=(34, 60, 34), vein=(138, 150, 76), edge=(24, 44, 28),
                  gloss=(138, 154, 80), vein2=(96, 114, 54)),
    "young": dict(mid=(96, 120, 48), light=(132, 150, 60), dark=(58, 84, 38), vein=(176, 178, 92), edge=(42, 62, 30),
                  gloss=(158, 168, 86), vein2=(132, 140, 68)),
    "mid": dict(mid=(44, 84, 40), light=(72, 110, 48), dark=(26, 56, 32), vein=(124, 142, 72), edge=(18, 42, 28),
                gloss=(122, 146, 72), vein2=(88, 112, 54)),
}


def camphor_leaf(c, base, ang, length, pal, rng, halfw_ratio=0.215, bend=0.06, tip_ang=None, veins=5, edge_w=0.0038):
    """leaf drawn from base at angle ang (radians, image coords)."""
    L = length
    tip_x = base[0] + math.cos(ang) * L
    tip_y = base[1] + math.sin(ang) * L
    tip = (tip_x, tip_y)
    # keep tip inside
    if not (0.045 < tip_x < 0.955 and 0.04 < tip_y < 0.96):
        L = fit_tip(base, ang, L * 0.98, margin=0.05)
        tip = (base[0] + math.cos(ang) * L, base[1] + math.sin(ang) * L)
    draw_leaf(c, base, tip, L * halfw_ratio, pal, shape="ovate", bend=bend, veins=veins, vein_w=0.0052,
              outline=True, gloss=True, n=24, veinf=0.92, edge_w=edge_w)
    return tip


def draw_camphor_cluster(c, mode):
    rng = c.rng
    # twig skeleton
    twig = (78, 60, 40)
    main = bez((0.46, 1.02), (0.50, 0.70), (0.54, 0.23), 14)
    b1 = bez((0.49, 0.82), (0.36, 0.70), (0.24, 0.56), 8)
    b2 = bez((0.50, 0.74), (0.66, 0.66), (0.78, 0.50), 8)
    b3 = bez((0.52, 0.56), (0.40, 0.44), (0.36, 0.30), 7)
    for pth, w0 in ((main, 0.024), (b1, 0.013), (b2, 0.013), (b3, 0.011)):
        tapered_stroke(c, pth, w0, 0.006, twig)
        c.line([(x - 0.003, y) for x, y in pth[:-1]], col_shade(twig, 1.55), 0.004)
    weights = {"deep": ["deep", "deep", "mid", "deep", "olive"],
               "olive": ["olive", "olive", "mid", "olive", "deep", "young"],
               "young": ["young", "young", "olive", "mid", "young", "olive"],
               "mixed": ["deep", "mid", "olive", "deep", "young", "mid"]}[mode]
    specs = []
    # leaves along twigs
    for pth, cnt, base_len, start_t in ((main, 5, 0.33, 0.30), (b1, 3, 0.29, 0.28), (b2, 3, 0.29, 0.28),
                                         (b3, 2, 0.27, 0.25)):
        for k in range(cnt):
            t = start_t + (1.0 - start_t) * (k + 0.35) / cnt
            idx = min(len(pth) - 1, int(t * (len(pth) - 1)))
            bx, by = pth[idx]
            tang = math.atan2(pth[min(idx + 1, len(pth) - 1)][1] - pth[max(idx - 1, 0)][1],
                              pth[min(idx + 1, len(pth) - 1)][0] - pth[max(idx - 1, 0)][0])
            sd = 1 if k % 2 == 0 else -1
            ang = tang + sd * R(rng.uniform(34, 66)) + R(rng.uniform(-6, 6))
            ln = base_len * rng.uniform(0.84, 1.12) * (1.0 - 0.18 * t)
            dark = 0.82 + 0.18 * (t - 0.3) / 0.7
            specs.append((t + rng.uniform(-0.06, 0.08), (bx, by), ang, ln, dark))
    # a couple of face-on filler leaves
    specs.append((0.62, (0.50, 0.46), R(-88 + rng.uniform(-12, 12)), 0.34, 1.0))
    specs.append((0.40, (0.44, 0.70), R(-60 + rng.uniform(-10, 10)), 0.31, 0.93))
    specs.append((0.40, (0.66, 0.68), R(-126 + rng.uniform(-10, 10)), 0.31, 0.93))
    specs.sort(key=lambda s: s[0])
    for i, (depth, base, ang, ln, dark) in enumerate(specs):
        pname = weights[rng.randrange(len(weights))]
        pal = CAMPHOR_PALS[pname]
        if dark < 0.999:
            pal = {k: (col_shade(v, dark) if isinstance(v, tuple) else v) for k, v in pal.items()}
        camphor_leaf(c, base, ang, ln, pal, rng, halfw_ratio=rng.uniform(0.195, 0.235),
                     bend=0.05 + rng.uniform(-0.03, 0.05))


def gen_camphor():
    make_atlas("leaves_camphor.png",
               [lambda c: draw_camphor_cluster(c, m) for m in ("deep", "olive", "young", "mixed")],
               2, 2, bg=(26, 48, 30), seed=53)


# ============================================================================
#  6. WILLOW — hanging strands; atlas 3 columns (341 px) x 1 row (1024), logical 1 x 3
# ============================================================================
WILLOW_PALS = {
    "spring": dict(mid=(90, 124, 48), light=(130, 152, 62), dark=(52, 86, 40), vein=(162, 172, 88),
                   edge=(40, 70, 32), stem=(112, 120, 60)),
    "fresh": dict(mid=(106, 136, 52), light=(148, 164, 68), dark=(62, 98, 44), vein=(176, 184, 96),
                  edge=(46, 78, 34), stem=(124, 130, 66)),
    "deep": dict(mid=(66, 102, 44), light=(98, 128, 54), dark=(40, 72, 40), vein=(134, 150, 78),
                 edge=(28, 56, 32), stem=(90, 100, 54)),
}
WILLOW_BG = (44, 70, 36)


def draw_willow_strand(c, variant=0):
    rng = c.rng
    pal_names = ["spring", "deep", "fresh"]
    pal = WILLOW_PALS[pal_names[variant % 3]]
    ph = rng.uniform(0, 6.28)
    # main strand centreline
    def stem_at(t):
        return (0.5 + 0.060 * math.sin(t * 2.3 + ph) + 0.022 * math.sin(t * 5.3 + ph * 1.7), 0.02 + 2.95 * t)

    N = 36
    stem = [stem_at(i / N) for i in range(N + 1)]
    # stems: main + 1-2 side shoots that split off in the upper half
    shoots = [(stem, 0.10, 0)]
    for k in range(3 if variant != 1 else 2):
        t0 = 0.10 + 0.16 * k + rng.uniform(0, 0.08)
        sx, sy = stem_at(t0)
        sd = -1 if k % 2 == 0 else 1
        off = sd * rng.uniform(0.16, 0.25)
        s2 = []
        for i in range(24):
            t = i / 23
            s2.append((min(0.93, max(0.07, sx + off * math.sin(min(1.0, t * 2.4) * math.pi * 0.5) + 0.025 * math.sin(t * 7 + ph * 2.2))),
                       0.02 + 2.95 * (t0 + (1.0 - t0) * t)))
        shoots.append((s2, sd * 0.85, 1))
    # stems first
    for pts, sd, layer in shoots:
        tapered_stroke(c, pts, 0.011, 0.005, col_shade(pal["stem"], 0.86 if layer else 1.0))
    # leaves
    pools = [pal["mid"], pal["mid"], pal["light"], pal["dark"], pal["mid"], pal["light"]]
    leaf_n = 0
    for si, (pts, sd, layer) in enumerate(shoots):
        # cumulative length
        cum = [0.0]
        for i in range(1, len(pts)):
            cum.append(cum[-1] + math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]))
        Ltot = cum[-1]
        spacing = 0.016
        s = 0.03
        side = rng.choice((-1, 1))
        while s < Ltot - 0.02:
            j = 0
            while j < len(pts) - 2 and cum[j + 1] < s:
                j += 1
            seg = cum[j + 1] - cum[j] + 1e-9
            t = (s - cum[j]) / seg
            px = lerp(pts[j][0], pts[j + 1][0], t)
            py = lerp(pts[j][1], pts[j + 1][1], t)
            tang = math.atan2(pts[j + 1][1] - pts[j][1], pts[j + 1][0] - pts[j][0])
            frac = s / Ltot
            count = 1 + (1 if rng.random() < 0.55 else 0)
            for q in range(count):
                side = -side if q == 0 else side
                open_ang = R(rng.uniform(26, 56)) * (0.7 + 0.3 * (1 - frac * 0.5))
                ang = tang + side * open_ang + R(rng.uniform(-7, 7))
                ln = rng.uniform(0.15, 0.21) * (0.82 + 0.25 * math.sin(math.pi * min(1.0, frac * 1.15)) )
                bx = px + rng.uniform(-0.004, 0.004)
                by = py + rng.uniform(-0.004, 0.004)
                # clamp leaf length so the leaf tip stays inside the cell (never enlarge!)
                dxl, dyl = math.cos(ang), math.sin(ang)
                if dxl > 1e-3:
                    ln = min(ln, (0.965 - bx) / dxl)
                elif dxl < -1e-3:
                    ln = min(ln, (0.035 - bx) / dxl)
                if dyl > 1e-3:
                    ln = min(ln, (2.975 - by) / dyl)
                elif dyl < -1e-3:
                    ln = min(ln, (0.025 - by) / dyl)
                ln = max(0.045, ln)
                tip = (bx + math.cos(ang) * ln, by + math.sin(ang) * ln)
                col = pools[rng.randrange(len(pools))]
                if frac > 0.85 and rng.random() < 0.5:
                    col = col_mix(col, pal["light"], 0.5)
                p = dict(mid=col, light=col_mix(col, pal["light"], 0.62), dark=col_mix(col, pal["dark"], 0.55),
                         vein=pal["vein"], edge=col_mix(col, pal["edge"], 0.7))
                if layer:
                    p = {k: (col_shade(v, 0.86) if isinstance(v, tuple) else v) for k, v in p.items()}
                draw_leaf(c, (bx, by), tip, ln * rng.uniform(0.046, 0.058), p, shape="willow",
                          bend=side * rng.uniform(0.05, 0.16), veins=0, outline=True, n=12, edge_w=0.0022)
                leaf_n += 1
            s += spacing * rng.uniform(0.8, 1.25)
    # a few tiny buds / catkins at the top
    for k in range(4):
        bx, by = stem_at(0.03 + 0.1 * k)
        c.circle(bx + rng.uniform(-0.02, 0.02), by, 0.010, 0.016, (190, 178, 100))


def gen_willow():
    make_atlas("leaves_willow.png", [lambda c, v=v: draw_willow_strand(c, v) for v in range(3)],
               3, 1, cell_px=(341, 1024), logical=(1.0, 3.0), bg=WILLOW_BG, S=2, seed=61)


# ============================================================================
#  7. BAMBOO — lanceolate leaf sprays (2x2, 1024)
# ============================================================================
BAMBOO_PALS = [
    dict(mid=(60, 106, 50), light=(98, 136, 60), dark=(34, 72, 44), vein=(130, 152, 84), edge=(26, 58, 38)),
    dict(mid=(50, 94, 48), light=(86, 124, 56), dark=(28, 64, 42), vein=(118, 140, 78), edge=(22, 52, 38)),
    dict(mid=(74, 116, 52), light=(114, 144, 64), dark=(44, 80, 44), vein=(146, 160, 90), edge=(32, 64, 40)),
]
BAMBOO_BG = (28, 52, 32)


def draw_bamboo_spray(c):
    rng = c.rng
    twig = (118, 126, 68)
    main = bez((0.08, 0.94), (0.30, 0.74), (0.62, 0.26), 14)
    b1 = bez((0.28, 0.74), (0.34, 0.62), (0.40, 0.50), 6)
    b2 = bez((0.44, 0.52), (0.56, 0.50), (0.70, 0.44), 6)
    for pth, w0 in ((main, 0.016), (b1, 0.010), (b2, 0.010)):
        tapered_stroke(c, pth, w0, 0.004, twig)
    # leaf fan clusters: (base, [angles deg], base_len)
    clusters = [
        ((0.25, 0.77), [-118, -92, -64, -38, -14], 0.36),
        ((0.42, 0.53), [-128, -100, -72, -44, -18], 0.38),
        ((0.60, 0.28), [-142, -112, -84, -56, -28, -2], 0.40),
        ((0.66, 0.47), [16, 40, 62], 0.30),
        ((0.16, 0.90), [-165, -196], 0.26),
    ]
    specs = []
    for ci, (base, angs, blen) in enumerate(clusters):
        for ai, adeg in enumerate(angs):
            ln = blen * rng.uniform(0.82, 1.12) * (0.92 if ai in (0, len(angs) - 1) else 1.0)
            ang = R(adeg + rng.uniform(-5, 5))
            L = fit_tip(base, ang, ln, margin=0.04)
            specs.append((blen * 0.6 + rng.uniform(-0.1, 0.1) + (0.05 if ci == 2 else 0), base, ang, L, ci))
    specs.sort(key=lambda s: s[0])
    for i, (_, base, ang, L, ci) in enumerate(specs):
        pal = BAMBOO_PALS[(ci + rng.randrange(len(BAMBOO_PALS))) % len(BAMBOO_PALS)]
        bx = base[0] + rng.uniform(-0.012, 0.012)
        by = base[1] + rng.uniform(-0.012, 0.012)
        tip = (bx + math.cos(ang) * L, by + math.sin(ang) * L)
        side = 1 if math.cos(ang) >= 0 else -1
        draw_leaf(c, (bx, by), tip, L * rng.uniform(0.105, 0.130), pal, shape="lanceolate",
                  bend=side * rng.uniform(0.05, 0.12), veins=0, outline=True, lit_side="left" if side > 0 else "right",
                  n=16, edge_w=0.003)
        # parallel veins (grass-like, 4-5 lines along blade)
        cl, left, right = leaf_curves((bx, by), tip, L * 0.115, shape="lanceolate", bend=side * 0.08, n=16)
        for f in (0.25, 0.5, 0.75):
            pts = [(lerp(cl[j][0], left[j][0], f), lerp(cl[j][1], left[j][1], f)) for j in range(2, 13)]
            c.line(pts, pal["vein"], 0.0022)
    # node rings on twig
    for pt in ((0.28, 0.74), (0.44, 0.52), (0.60, 0.28)):
        c.circle(pt[0], pt[1], 0.012, 0.008, col_shade(twig, 0.7))


def gen_bamboo():
    make_atlas("leaves_bamboo.png", [draw_bamboo_spray] * 4, 2, 2, bg=BAMBOO_BG, seed=71)


# ============================================================================
#  8. SHRUB — dense glossy small-leaf clusters (2x2, 1024)
# ============================================================================
SHRUB_PALS = {
    "deep": dict(mid=(40, 78, 42), light=(66, 104, 50), dark=(24, 52, 34), vein=(114, 136, 74), edge=(20, 42, 30),
                 gloss=(128, 152, 80)),
    "mid": dict(mid=(56, 96, 46), light=(88, 122, 54), dark=(32, 62, 38), vein=(134, 150, 82), edge=(24, 48, 32),
                gloss=(150, 168, 90)),
    "bright": dict(mid=(84, 118, 50), light=(122, 146, 62), dark=(50, 80, 42), vein=(166, 176, 96), edge=(36, 60, 36),
                   gloss=(182, 192, 106)),
    "olive": dict(mid=(72, 102, 46), light=(104, 130, 56), dark=(42, 68, 38), vein=(150, 158, 86), edge=(30, 52, 34),
                  gloss=(166, 174, 96)),
}


def draw_shrub_cluster(c, mode):
    rng = c.rng
    twig = (74, 58, 40)
    # skeleton twigs
    twigs = [bez((0.50, 0.98), (0.46, 0.76), (0.34, 0.56), 8), bez((0.50, 0.98), (0.50, 0.70), (0.58, 0.36), 8),
             bez((0.50, 0.98), (0.60, 0.78), (0.72, 0.62), 8), bez((0.50, 0.9), (0.40, 0.62), (0.24, 0.46), 7),
             bez((0.50, 0.9), (0.62, 0.6), (0.78, 0.46), 7)]
    for pth in twigs:
        tapered_stroke(c, pth, 0.016, 0.006, col_shade(twig, 0.9 if rng.random() < 0.6 else 0.75))
    weights = {"deep": ["deep", "deep", "mid", "deep", "deep", "mid"],
               "mid": ["mid", "mid", "deep", "mid", "olive", "bright"],
               "bright": ["bright", "bright", "mid", "bright", "olive", "mid"],
               "olive": ["olive", "olive", "mid", "deep", "olive", "bright"]}[mode]
    # leaves sampled in rounded blob, darker/lower first
    specs = []
    for k in range(74):
        rr = 0.435 * math.sqrt(rng.random())
        th = rng.uniform(0, 2 * math.pi)
        x = 0.5 + rr * math.cos(th) * 0.97
        y = 0.52 + rr * math.sin(th) * 0.95
        # keep a ragged rounded silhouette, flatter bottom
        if y > 0.93:
            y = 0.93 - rng.uniform(0, 0.05)
        out_ang = math.atan2(y - 0.55, x - 0.5)
        ang = out_ang + R(rng.uniform(-75, 75))
        ln = rng.uniform(0.155, 0.215) * (1.0 - 0.18 * rr / 0.435)
        depth = rng.random()
        specs.append((depth, (x, y), ang, ln, rr))
    specs.sort(key=lambda s: s[0])
    for i, (depth, base, ang, ln, rr) in enumerate(specs):
        pname = weights[rng.randrange(len(weights))]
        pal = SHRUB_PALS[pname]
        dark = 0.80 + 0.24 * depth
        # outer leaves brighter, inner darker
        dark *= 0.9 + 0.16 * (rr / 0.435)
        pal = {k: (col_shade(v, dark) if isinstance(v, tuple) else v) for k, v in pal.items()}
        tip = (base[0] + math.cos(ang) * ln, base[1] + math.sin(ang) * ln)
        if not (0.035 < tip[0] < 0.965 and 0.035 < tip[1] < 0.965):
            ln = fit_tip(base, ang, ln * 0.96, margin=0.04)
            tip = (base[0] + math.cos(ang) * ln, base[1] + math.sin(ang) * ln)
        draw_leaf(c, base, tip, ln * rng.uniform(0.25, 0.31), pal, shape="ovate", bend=rng.uniform(-0.10, 0.10),
                  veins=4, vein_w=0.0048, outline=True, gloss=True, n=16, edge_w=0.003)
    # centre fillers so the clump never reads as a hollow wreath
    for k in range(30):
        rr0 = 0.24 * math.sqrt(rng.random())
        th = rng.uniform(0, 2 * math.pi)
        x = 0.5 + rr0 * math.cos(th)
        y = 0.52 + rr0 * math.sin(th) * 0.95
        ang = rng.uniform(0, 2 * math.pi)
        ln = rng.uniform(0.15, 0.205)
        pname = weights[rng.randrange(len(weights))]
        dark = rng.uniform(0.86, 1.04)
        pal = SHRUB_PALS[pname]
        pal = {k2: (col_shade(v, dark) if isinstance(v, tuple) else v) for k2, v in pal.items()}
        tip = (x + math.cos(ang) * ln, y + math.sin(ang) * ln)
        if not (0.035 < tip[0] < 0.965 and 0.035 < tip[1] < 0.965):
            ln = fit_tip((x, y), ang, ln * 0.96, margin=0.04)
            tip = (x + math.cos(ang) * ln, y + math.sin(ang) * ln)
        draw_leaf(c, (x, y), tip, ln * rng.uniform(0.26, 0.31), pal, shape="ovate", bend=rng.uniform(-0.10, 0.10),
                  veins=4, vein_w=0.0048, outline=True, gloss=True, n=16, edge_w=0.003)


def gen_shrub():
    make_atlas("leaves_shrub.png", [lambda c: draw_shrub_cluster(c, m) for m in ("deep", "mid", "bright", "olive")],
               2, 2, bg=(28, 50, 31), seed=83)


# ============================================================================
#  9. GRASS — tufts with optional seed heads (2x2, 1024)
# ============================================================================
GRASS_PALS = [
    dict(mid=(92, 124, 54), light=(140, 160, 72), dark=(46, 74, 36), vein=(154, 168, 86)),
    dict(mid=(112, 136, 58), light=(164, 176, 82), dark=(58, 84, 40), vein=(178, 186, 96)),
    dict(mid=(132, 146, 66), light=(182, 186, 92), dark=(72, 94, 44), vein=(198, 196, 108)),
    dict(mid=(156, 150, 84), light=(198, 184, 108), dark=(96, 88, 52), vein=(214, 200, 124)),
]
GRASS_BG = (34, 52, 30)


def _seed_head(c, base, tip, ctrl, rng, pal_seed):
    path = bez(base, ctrl, tip, 16)
    c.line(path, (150, 148, 86), 0.0105, joint="curve")
    # seed cluster along the last 55 % of the path
    for k in range(18):
        t = 0.42 + 0.58 * k / 17
        idx = min(len(path) - 1, int(t * (len(path) - 1)))
        px, py = path[idx]
        tang = math.atan2(path[min(idx + 1, len(path) - 1)][1] - path[idx][1],
                          path[min(idx + 1, len(path) - 1)][0] - path[idx][0])
        for sd in (-1, 1):
            ang = tang + sd * R(rng.uniform(28, 58))
            ln = rng.uniform(0.022, 0.045) * (0.6 + 0.6 * math.sin(math.pi * (0.25 + 0.75 * (k / 17))))
            col = rng.choice(((174, 158, 98), (196, 178, 112), (152, 136, 82), (210, 192, 128)))
            c.line([(px, py), (px + math.cos(ang) * ln, py + math.sin(ang) * ln)], col, 0.0095)
            c.circle(px + math.cos(ang) * ln, py + math.sin(ang) * ln, 0.006, 0.008, col)


def draw_grass_tuft(c, variant):
    rng = c.rng
    n_blades = [66, 56, 76, 50][variant % 4]
    base_y = 1.0
    # blade specs; draw in two passes: back (darker), front (lighter)
    specs = []
    for k in range(n_blades):
        bx = 0.5 + rng.gauss(0, 0.028)
        a = rng.gauss(0, 0.42) + rng.uniform(-0.55, 0.55)
        a = clamp(a, -1.08, 1.08)
        ln = rng.uniform(0.56, 0.94) * (1.0 - 0.22 * abs(a))
        if variant == 3:
            ln *= rng.uniform(0.72, 1.0)
        tip = (bx + math.sin(a) * ln * 0.82, base_y - 0.02 - math.cos(a) * ln)
        tip = (clamp(tip[0], 0.045, 0.955), max(0.035, tip[1]))
        ctrl = (bx + math.sin(a) * ln * 0.26, base_y - 0.03 - math.cos(a) * ln * 0.56)
        w0 = rng.uniform(0.017, 0.027)
        specs.append((rng.random(), (bx, base_y + 0.01), ctrl, tip, w0, a))
    specs.sort(key=lambda s: s[0])
    for i, (_, base, ctrl, tip, w0, a) in enumerate(specs):
        depth = i / len(specs)
        kind = rng.random()
        if kind < 0.62:
            pal = GRASS_PALS[0 if depth < 0.5 else 1]
        elif kind < 0.84:
            pal = GRASS_PALS[1]
        elif kind < 0.95:
            pal = GRASS_PALS[2]
        else:
            pal = GRASS_PALS[3]
        dark = 0.72 + 0.38 * depth
        p = {k: (col_shade(v, dark) if isinstance(v, tuple) else v) for k, v in pal.items()}
        tipcol = col_mix(p["light"], GRASS_PALS[3]["light"], rng.uniform(0.0, 0.35)) if rng.random() < 0.5 else p["light"]
        draw_blade(c, base, ctrl, tip, w0, 0.0022, p, n=14, hl=0.5, tipcol=tipcol)
    # seed stalks
    if variant in (1, 2):
        for k in range(8 if variant == 1 else 4):
            bx = 0.5 + rng.gauss(0, 0.04)
            a = rng.uniform(-0.5, 0.5)
            top_y = rng.uniform(0.05, 0.20)
            tip = (bx + math.sin(a) * 0.42, top_y)
            tip = (clamp(tip[0], 0.08, 0.92), top_y)
            ctrl = (bx + math.sin(a) * 0.10, 0.55)
            _seed_head(c, (bx, 1.0), tip, ctrl, rng, k)
            # draw stalk under cluster
            c.line(bez((bx, 1.0), ctrl, tip, 12), (136, 138, 78), 0.009)


def gen_grass():
    make_atlas("leaves_grass.png", [lambda c, v=v: draw_grass_tuft(c, v) for v in range(4)],
               2, 2, bg=GRASS_BG, seed=97)


# ============================================================================
#  10. REEDS — cattail & plume clumps (2x2, 1024)
# ============================================================================
REED_PALS = [
    dict(mid=(96, 128, 60), light=(142, 160, 76), dark=(50, 82, 44), vein=(166, 174, 94)),
    dict(mid=(120, 142, 66), light=(166, 176, 84), dark=(66, 92, 46), vein=(190, 190, 104)),
    dict(mid=(150, 146, 82), light=(192, 180, 104), dark=(92, 86, 52), vein=(212, 196, 118)),
    dict(mid=(78, 112, 56), light=(116, 142, 68), dark=(42, 72, 44), vein=(140, 154, 86)),
]
REED_BG = (36, 54, 32)


def _reed_blades(c, rng, n=12, y_base=1.02, x_spread=0.07, height=(0.62, 0.95), lean=1.0):
    specs = []
    for k in range(n):
        bx = 0.5 + rng.uniform(-x_spread, x_spread)
        a = rng.gauss(0, 0.34) * lean + rng.uniform(-0.25, 0.25)
        a = clamp(a, -0.95, 0.95)
        ln = rng.uniform(*height) * (1.0 - 0.18 * abs(a))
        tip = (bx + math.sin(a) * ln * 0.88, y_base - 0.02 - math.cos(a) * ln)
        L = fit_tip((bx, y_base), math.atan2(tip[1] - y_base, tip[0] - bx), math.hypot(tip[0] - bx, tip[1] - y_base), margin=0.035)
        ang = math.atan2(tip[1] - y_base, tip[0] - bx)
        tip = (bx + math.cos(ang) * L, y_base + math.sin(ang) * L)
        ctrl = (bx + math.sin(a) * ln * 0.25, y_base - 0.05 - math.cos(a) * ln * 0.58)
        specs.append((rng.random(), (bx, y_base), ctrl, tip, rng.uniform(0.026, 0.040), a))
    specs.sort(key=lambda s: s[0])
    for i, (_, base, ctrl, tip, w0, a) in enumerate(specs):
        depth = i / len(specs)
        kind = rng.random()
        if kind < 0.5:
            pal = REED_PALS[0]
        elif kind < 0.74:
            pal = REED_PALS[1]
        elif kind < 0.9:
            pal = REED_PALS[3]
        else:
            pal = REED_PALS[2]
        dark = 0.74 + 0.34 * depth
        p = {k: (col_shade(v, dark) if isinstance(v, tuple) else v) for k, v in pal.items()}
        tipcol = col_mix(p["light"], (190, 176, 104), rng.uniform(0.15, 0.6)) if rng.random() < 0.65 else p["light"]
        draw_blade(c, base, ctrl, tip, w0, 0.0028, p, n=16, hl=0.42, tipcol=tipcol)


def _cattail(c, rng, x, top_y, slant=0.0, head_y=None):
    base = (0.5 + (x - 0.5) * 0.25, 1.02)
    tip = (x + slant, top_y)
    ctrl = ((base[0] + tip[0]) * 0.5 + slant * 0.15, (base[1] + tip[1]) * 0.5)
    stalk = bez(base, ctrl, tip, 16)
    c.line(stalk, (118, 130, 70), 0.014, joint="curve")
    c.line([(p[0] - 0.003, p[1]) for p in stalk], (164, 166, 92), 0.0045, joint="curve")
    # head position: along the stalk near top
    hy = head_y if head_y is not None else top_y + 0.11
    idx = min(len(stalk) - 2, max(1, int((hy - base[1]) / (tip[1] - base[1]) * (len(stalk) - 1))))
    hx, _ = stalk[idx]
    tang = math.atan2(stalk[idx + 1][1] - stalk[idx - 1][1], stalk[idx + 1][0] - stalk[idx - 1][0])
    # cigar head: rotated ellipse ~ rx 0.030, ry 0.088 in logical units
    rx, ry = 0.031, 0.086
    pts = []
    for i in range(28):
        th = 2 * math.pi * i / 28
        lx = rx * math.cos(th)
        ly = ry * math.sin(th) * (1.0 + 0.06 * math.cos(th * 2))
        pts.append((hx + lx * math.cos(tang) - ly * math.sin(tang), hy + lx * math.sin(tang) + ly * math.cos(tang)))
    c.poly(pts, (104, 66, 40), outline=(66, 40, 26), owidth=0.003)
    # lit side strip
    lit = []
    for i in range(12):
        th = math.pi * 0.55 + math.pi * 0.9 * i / 11
        lx = rx * 0.55 * math.cos(th) - rx * 0.25
        ly = ry * 0.80 * math.sin(th)
        lit.append((hx + lx * math.cos(tang) - ly * math.sin(tang), hy + lx * math.sin(tang) + ly * math.cos(tang)))
    c.line(lit, (148, 96, 56), 0.010, joint="curve")
    # thin spike above the head
    sp0 = (hx + math.sin(tang) * ry * 0.95, hy - math.cos(tang) * ry * 0.95)
    sp1 = (sp0[0] + math.sin(tang) * 0.10 + 0.02, sp0[1] - math.cos(tang) * 0.10)
    c.line([sp0, sp1], (150, 142, 84), 0.008)


def _plume(c, rng, x, top_y, slant=0.0, n=54, hue="tan"):
    base = (0.5 + (x - 0.5) * 0.25, 1.02)
    tip = (x + slant, top_y)
    ctrl = ((base[0] + tip[0]) * 0.5 + slant * 0.3, (base[1] + tip[1]) * 0.5)
    stalk = bez(base, ctrl, tip, 14)
    c.line(stalk, (136, 140, 80), 0.0115, joint="curve")
    palettes = {
        "tan": [(206, 184, 148), (184, 156, 120), (226, 206, 174), (164, 132, 102)],
        "rosy": [(214, 172, 148), (184, 138, 116), (232, 198, 172), (158, 112, 96)],
    }
    pcols = palettes[hue]
    for k in range(n):
        a = rng.uniform(-1.35, 1.35)
        ln = rng.uniform(0.09, 0.21) * (1.0 - 0.3 * abs(a) / 1.35)
        droop = rng.uniform(0.02, 0.09)
        p0 = (tip[0] + rng.uniform(-0.018, 0.018), tip[1] + rng.uniform(-0.01, 0.03))
        p2 = (tip[0] + math.sin(a) * ln, tip[1] - math.cos(a) * ln * 0.75 + droop)
        p1 = (tip[0] + math.sin(a) * ln * 0.5, tip[1] - math.cos(a) * ln * 0.62)
        path = bez(p0, p1, p2, 8)
        col = pcols[rng.randrange(len(pcols))]
        tapered_stroke(c, path, 0.012, 0.003, col)
    # core
    c.circle(tip[0], tip[1] + 0.02, 0.03, 0.07, (190, 165, 128))


def draw_reeds_cell(c, variant):
    rng = c.rng
    # blades in two layers
    _reed_blades(c, rng, n=[11, 9, 14, 10][variant], height=(0.58, 0.84), lean=1.0)
    if variant == 0:  # cattail pair
        _cattail(c, rng, 0.37, 0.10, slant=-0.04)
        _cattail(c, rng, 0.60, 0.17, slant=0.03)
        _cattail(c, rng, 0.50, 0.27, slant=0.05, head_y=0.40)
    elif variant == 1:  # reed plumes
        _plume(c, rng, 0.34, 0.17, slant=-0.05, hue="rosy")
        _plume(c, rng, 0.62, 0.13, slant=0.06, hue="tan")
        _plume(c, rng, 0.50, 0.25, slant=0.02, hue="tan", n=40)
    elif variant == 2:  # leafy reeds, lower front blades
        _reed_blades(c, rng, n=7, height=(0.45, 0.72), lean=1.25)
    else:  # mixed
        _cattail(c, rng, 0.40, 0.12, slant=-0.03)
        _plume(c, rng, 0.64, 0.15, slant=0.06, hue="tan")
        _reed_blades(c, rng, n=6, height=(0.45, 0.70), lean=1.2)


def gen_reeds():
    make_atlas("leaves_reeds.png", [lambda c, v=v: draw_reeds_cell(c, v) for v in range(4)],
               2, 2, bg=REED_BG, seed=101)


# ============================================================================
#  11. WILDFLOWERS — yellow / white / purple / mixed clumps (2x2, 1024)
# ============================================================================
FLOWER_BG = (38, 58, 34)


def draw_flower(c, cx, cy, Rr, n_pet, petal, petal_light, petal_dark, center, center_dark, rng, rot=0.0,
                petal_len=1.0, petal_w=0.42, round_tip=True, veins=False, edge=None):
    for i in range(n_pet):
        a = R(rot + 360.0 * i / n_pet + rng.uniform(-5, 5))
        # petal centre at 0.55 R along a; ellipse semi-axes (0.52R*len, 0.24R*w)
        pcx = cx + math.cos(a) * Rr * 0.56 * petal_len
        pcy = cy + math.sin(a) * Rr * 0.56 * petal_len
        pts = []
        for k in range(18):
            th = 2 * math.pi * k / 18
            lx = Rr * 0.52 * petal_len * math.cos(th)
            ly = Rr * 0.24 * petal_w / 0.42 * math.sin(th)
            # soften outer tip, narrow base
            if round_tip:
                ly *= (0.72 + 0.28 * (0.5 + 0.5 * math.cos(th)))
            pts.append((pcx + lx * math.cos(a) - ly * math.sin(a), pcy + lx * math.sin(a) + ly * math.cos(a)))
        c.poly(pts, petal, outline=petal_dark, owidth=Rr * 0.028)
        # lit inner
        inner = []
        for k in range(14):
            th = 2 * math.pi * k / 14
            lx = Rr * 0.36 * petal_len * math.cos(th)
            ly = Rr * 0.13 * petal_w / 0.42 * math.sin(th)
            inner.append((pcx - 0.06 * Rr * math.cos(a) + lx * math.cos(a) - ly * math.sin(a),
                          pcy - 0.06 * Rr * math.sin(a) + lx * math.sin(a) + ly * math.cos(a)))
        c.poly(inner, petal_light)
        if veins:
            vm = (pcx - 0.30 * Rr * petal_len * math.cos(a), pcy - 0.30 * Rr * petal_len * math.sin(a))
            vt = (pcx + 0.34 * Rr * petal_len * math.cos(a), pcy + 0.34 * Rr * petal_len * math.sin(a))
            c.line([vm, vt], petal_dark, Rr * 0.035)
    # centre disc
    c.circle(cx, cy, Rr * 0.24, Rr * 0.24, center, outline=center_dark, owidth=Rr * 0.035)
    for k in range(10):
        a = rng.uniform(0, 6.28)
        rr = rng.uniform(0, 0.16) * Rr
        c.circle(cx + math.cos(a) * rr, cy + math.sin(a) * rr, Rr * 0.045, Rr * 0.045, center_dark)


def flower_leaf(c, base, ang, ln, rng, dark=1.0):
    pal = SHRUB_PALS["mid" if dark > 0.92 else "deep"]
    p = {k: (col_shade(v, dark) if isinstance(v, tuple) else v) for k, v in pal.items()}
    tip = (base[0] + math.cos(ang) * ln, base[1] + math.sin(ang) * ln)
    L = fit_tip(base, ang, ln, margin=0.04)
    tip = (base[0] + math.cos(ang) * L, base[1] + math.sin(ang) * L)
    draw_leaf(c, base, tip, L * rng.uniform(0.20, 0.26), p, shape="ovate", bend=rng.uniform(-0.1, 0.1),
              veins=3, vein_w=0.004, outline=True, gloss=False, n=14, edge_w=0.003)


def draw_flower_clump(c, mode):
    rng = c.rng
    # 1) basal foliage
    fol = []
    for k in range(24):
        a = rng.uniform(-2.7, -0.45) if k % 2 == 0 else rng.uniform(-2.7, -0.45)
        # directions pointing up/out (image up = -pi/2); spread from -170deg to -10deg
        a = R(rng.uniform(-172, -8))
        bx = 0.5 + rng.gauss(0, 0.06)
        by = 0.94 + rng.uniform(-0.04, 0.05)
        ln = rng.uniform(0.26, 0.46)
        fol.append((rng.random(), (bx, by), a, ln))
    fol.sort(key=lambda s: s[0])
    for i, (_, base, a, ln) in enumerate(fol):
        # keep blade tips inside; leaves radiate from base bottom
        flower_leaf(c, base, a, ln, rng, dark=0.74 + 0.30 * (i / len(fol)))
    # 2) stems + flowers
    schemes = {"yellow": ["yellow"] * 6 + ["yellow2"], "white": ["white"] * 6 + ["white2"],
               "purple": ["purple"] * 4 + ["pink"] * 2, "mixed": ["yellow", "white", "purple", "yellow", "white", "pink", "yellow"]}
    names = schemes[mode]
    spots = [(0.32, 0.36), (0.52, 0.25), (0.70, 0.38), (0.42, 0.50), (0.64, 0.55), (0.50, 0.38), (0.26, 0.56)]
    for i, nm in enumerate(names):
        fx, fy = spots[i]
        fx += rng.uniform(-0.04, 0.04)
        fy += rng.uniform(-0.035, 0.035)
        base = (0.5 + rng.uniform(-0.05, 0.05), 0.95)
        tip = (fx, fy)
        ctrl = ((base[0] + fx) * 0.5 + rng.uniform(-0.06, 0.06), (base[1] + fy) * 0.5)
        stem = bez(base, ctrl, tip, 10)
        c.line(stem, (96, 122, 62), 0.011, joint="curve")
        c.line([(p[0] - 0.002, p[1]) for p in stem[:-1]], (134, 148, 78), 0.0035, joint="curve")
        if i == 1 or i == 4:
            # stem leaf
            tang = math.atan2(stem[-1][1] - stem[-3][1], stem[-1][0] - stem[-3][0])
            flower_leaf(c, (lerp(base[0], fx, 0.55), lerp(base[1], fy, 0.55)), tang + R(rng.choice((-55, 55))), 0.16, rng, 1.0)
        Rr = rng.uniform(0.072, 0.098)
        rot = rng.uniform(0, 360)
        if nm == "yellow" or nm == "yellow2":
            draw_flower(c, fx, fy, Rr, 9, (246, 200, 56), (254, 226, 108), (176, 124, 34), (152, 96, 30), (104, 60, 22),
                        rng, rot=rot, petal_len=1.08, petal_w=0.36, veins=False, edge=(160, 112, 30))
        elif nm == "white" or nm == "white2":
            draw_flower(c, fx, fy, Rr, 12, (242, 238, 224), (255, 252, 242), (196, 190, 172), (232, 180, 56), (150, 104, 30),
                        rng, rot=rot, petal_len=1.05, petal_w=0.30, veins=True, edge=(184, 180, 162))
        elif nm == "purple":
            draw_flower(c, fx, fy, Rr, 5, (150, 120, 196), (184, 158, 222), (96, 72, 144), (232, 198, 84), (152, 112, 34),
                        rng, rot=rot, petal_len=1.0, petal_w=0.60, round_tip=True, veins=True, edge=(88, 64, 132))
        elif nm == "pink":
            draw_flower(c, fx, fy, Rr, 6, (216, 148, 176), (240, 188, 208), (154, 88, 124), (238, 206, 96), (150, 112, 36),
                        rng, rot=rot, petal_len=1.0, petal_w=0.46, veins=True, edge=(144, 82, 116))


def gen_flowers():
    make_atlas("leaves_flowers.png", [lambda c, m=m: draw_flower_clump(c, m) for m in ("yellow", "white", "purple", "mixed")],
               2, 2, bg=FLOWER_BG, seed=113)


# ============================================================================
#  bark / rock / culm diffuse textures (numpy, tiling)
# ============================================================================
def _save_jpg(arr, name, quality=86):
    path = os.path.join(TEX, name)
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB").save(path, quality=quality, optimize=True, subsampling=1)
    print("  [diff ] %-24s %dx%d  %6.1f KB" % (name, arr.shape[1], arr.shape[0], os.path.getsize(path) / 1024.0))


CC0_DIR = os.path.join(TEX, "cc0")


def load_cc0(aid, W, H, rot90=False):
    """load a downloaded CC0 Poly Haven diffuse (textures/cc0/<id>_diff_1k.jpg); None if not fetched."""
    path = os.path.join(CC0_DIR, aid + "_diff_1k.jpg")
    if not os.path.exists(path):
        return None
    im = Image.open(path).convert("RGB")
    if rot90:
        im = im.rotate(90, expand=True)
    im = im.resize((W, H), Image.LANCZOS)
    return np.asarray(im, dtype=np.float32)


def make_bark(name, seed, dark, mid, light, fu=8, fv=2, crack=0.5, moss=0.0, lichen=0.3, micro=0.10, warm=0.0,
              W=512, H=512, contrast=1.0, plates=0.55, cc0=None, photo_w=0.58, photo_mix=0.30, rot90=False,
              detail=1.0):
    """Tiling bark diffuse = CC0 Poly Haven photo albedo (optional) re-graded into our palette
    + procedural fissure ridges / micro-grain / moss / lichen overlays."""
    u = ((np.arange(W, dtype=np.float32) + 0.5) / W)[None, :]
    v = ((np.arange(H, dtype=np.float32) + 0.5) / H)[:, None]
    # domain warp
    wx = fbm_uv(u, v, 3, 2, seed + 11, 3) - 0.5
    wy = fbm_uv(u, v, 2, 3, seed + 12, 3) - 0.5
    uu = (u + 0.085 * wx) % 1.0
    vv = (v + 0.065 * wy) % 1.0
    # main elongated ridges
    n1 = fbm_uv(uu, vv, fu, fv, seed, 4, 0.55)
    ridge = 1.0 - np.abs(2.0 * n1 - 1.0)
    # plate/block layer
    n2 = fbm_uv(uu, vv, max(2, fu // 2), max(2, fv + 1), seed + 31, 3, 0.55)
    n3 = noise_uv(uu, vv, 24, 20, seed + 41)
    n4 = fbm_uv(u, v, 2, 2, seed + 51, 3, 0.5)
    # fine elongated striations
    nf = noise_uv(uu + 0.02 * (n4 - 0.5), vv, max(8, fu * 5), max(4, fv * 6), seed + 61)
    nf2 = noise_uv(uu, vv, 96, 24, seed + 62)
    t = np.clip((ridge - 0.30) / 0.62 + plates * 0.45 * (n2 - 0.5) + 0.20 * (nf - 0.5) + 0.08 * (nf2 - 0.5), 0.0, 1.0)
    t = smoothstep(0.0, 1.0, t)
    dark_a = np.array(dark, np.float32)
    mid_a = np.array(mid, np.float32)
    light_a = np.array(light, np.float32)
    ph = load_cc0(cc0, W, H, rot90) if cc0 else None
    if ph is not None:
        lum = ph @ np.array([0.299, 0.587, 0.114], np.float32)
        ln = (lum - lum.mean()) / (lum.std() + 1e-6)
        g = np.clip(0.5 + 0.205 * ln, 0.0, 1.0)
        d = (1.0 - photo_w) * t + photo_w * g
    else:
        d = t
    c = dark_a + (mid_a - dark_a) * smoothstep(0.05, 0.55, d)[..., None]
    hi = smoothstep(0.60, 1.0, d)[..., None]
    c = c + (light_a - c) * hi * 0.85
    if ph is not None:
        # inject real photographic chroma + grain, palette-balanced
        mean_p = ph.mean(axis=(0, 1), keepdims=True) + 1e-3
        pn = ph * (mid_a / mean_p)
        c = c * (1.0 - photo_mix) + (pn * 0.74 + c * 0.26) * photo_mix
    # micro variation
    var = 1.0 + micro * 2.0 * (n3 - 0.5) + 0.14 * (n4 - 0.5) * contrast + 0.12 * (nf - 0.5) * detail + 0.06 * (nf2 - 0.5) * detail
    c *= var[..., None]
    # warm/cool blotches
    if warm:
        c[..., 0] *= 1.0 + warm * (n4 - 0.5)
        c[..., 2] *= 1.0 - warm * 0.6 * (n4 - 0.5)
    # fissures: narrow dark cracks along low ridge values
    cr = smoothstep(0.30 - 0.16 * crack, 0.08, ridge + 0.18 * (n2 - 0.5))
    c = c * (1.0 - (0.62 * crack) * cr[..., None])
    # moss / algae
    if moss > 0:
        nm = fbm_uv(u, v, 4, 3, seed + 71, 4, 0.55)
        nm2 = noise_uv(u, v, 40, 40, seed + 72)
        mask = np.clip(smoothstep(0.55 - 0.30 * moss, 0.73 - 0.22 * moss, nm + 0.10 * (nm2 - 0.5)) * moss, 0, 1)
        darkm = np.array((38, 56, 34), np.float32)
        litm = np.array((106, 124, 62), np.float32)
        mc = darkm + (litm - darkm) * np.clip(0.32 + 0.95 * (nm2 - 0.2), 0, 1)[..., None]
        c = c * (1.0 - mask[..., None] * 0.82) + mc * mask[..., None] * 0.82
    # lichen: pale crusty spots in clusters
    if lichen > 0:
        nl = fbm_uv(u, v, 6, 5, seed + 81, 3, 0.5)
        nl2 = noise_uv(u, v, 48, 48, seed + 82)
        lmask = np.clip(smoothstep(0.68, 0.78, nl + 0.12 * (nl2 - 0.5)) * lichen, 0, 1)
        lcol = np.array((158, 160, 132), np.float32) * (0.85 + 0.3 * nl2[..., None])
        c = c * (1 - 0.55 * lmask[..., None]) + lcol * 0.55 * lmask[..., None]
    _save_jpg(c, name, quality=86)


def gen_barks():
    # CC0 photo albedos from Poly Haven (see cc0_sources.json): chinese_cedar_bark, bark_willow, chinese_hackberry_bark,
    # bark_brown_02, bark_platanus + mossy_rock / lichen_rock.  The photo supplies macro/micro detail; the palette,
    # fissures, moss and lichen overlays are authored here for a cohesive Jiangnan look.
    make_bark("bark_pine.jpg", 201, dark=(38, 27, 21), mid=(102, 74, 53), light=(158, 122, 92), fu=7, fv=2,
              crack=0.80, moss=0.16, lichen=0.24, warm=0.10, plates=0.70, cc0="bark_platanus", photo_w=0.62, photo_mix=0.25, rot90=True)
    make_bark("bark_fir.jpg", 202, dark=(38, 30, 23), mid=(108, 82, 58), light=(158, 128, 92), fu=14, fv=1,
              crack=0.55, moss=0.10, lichen=0.34, plates=0.32, cc0="chinese_cedar_bark", photo_w=0.66, photo_mix=0.30)
    make_bark("bark_maple.jpg", 203, dark=(48, 42, 35), mid=(104, 92, 74), light=(142, 128, 102), fu=5, fv=1,
              crack=0.32, moss=0.08, lichen=0.46, plates=0.25, micro=0.07, cc0="bark_brown_02", photo_w=0.60, photo_mix=0.26, rot90=True, detail=0.8)
    make_bark("bark_ginkgo.jpg", 204, dark=(40, 35, 29), mid=(98, 86, 66), light=(146, 130, 102), fu=9, fv=2,
              crack=0.72, moss=0.10, lichen=0.32, plates=0.55, cc0="chinese_cedar_bark", photo_w=0.46, photo_mix=0.22, detail=1.25)
    make_bark("bark_camphor.jpg", 205, dark=(36, 31, 26), mid=(92, 82, 65), light=(140, 126, 98), fu=8, fv=2,
              crack=0.58, moss=0.40, lichen=0.34, plates=0.55, cc0="chinese_hackberry_bark", photo_w=0.68, photo_mix=0.34)
    make_bark("bark_willow.jpg", 206, dark=(30, 26, 22), mid=(84, 70, 55), light=(130, 110, 84), fu=8, fv=2,
              crack=0.86, moss=0.22, lichen=0.22, plates=0.55, warm=0.10, cc0="bark_willow", photo_w=0.68, photo_mix=0.30)
    make_bark("bark_shrub.jpg", 207, dark=(42, 32, 24), mid=(92, 72, 50), light=(132, 106, 76), fu=9, fv=3,
              crack=0.50, moss=0.08, lichen=0.12, plates=0.45, W=256, H=256, cc0="bark_brown_02", photo_w=0.60, photo_mix=0.28, rot90=True)


def gen_rock():
    W = H = 512
    u = ((np.arange(W, dtype=np.float32) + 0.5) / W)[None, :]
    v = ((np.arange(H, dtype=np.float32) + 0.5) / H)[:, None]
    big = fbm_uv(u, v, 3, 3, 301, 4, 0.55)
    mid = fbm_uv(u, v, 7, 7, 302, 4, 0.55)
    fine = noise_uv(u, v, 64, 64, 303)
    fine2 = noise_uv(u, v, 128, 128, 304)
    dark = np.array((52, 56, 54), np.float32)
    midc = np.array((112, 116, 108), np.float32)
    light = np.array((170, 170, 158), np.float32)
    warm = np.array((134, 122, 102), np.float32)
    ph = load_cc0("mossy_rock", W, H)
    if ph is not None:
        lum = ph @ np.array([0.299, 0.587, 0.114], np.float32)
        ln = (lum - lum.mean()) / (lum.std() + 1e-6)
        g = np.clip(0.5 + 0.21 * ln + 0.16 * (big - 0.5), 0.0, 1.0)
        c = dark + (midc - dark) * smoothstep(0.08, 0.58, g)[..., None]
        c = c + (light - c) * (smoothstep(0.60, 1.0, g) * 0.82)[..., None]
        mean_p = ph.mean(axis=(0, 1), keepdims=True) + 1e-3
        pn = ph * (midc / mean_p)
        c = c * 0.56 + (pn * 0.70 + c * 0.30) * 0.44
        c *= (0.88 + 0.24 * big + 0.12 * (fine - 0.5) + 0.08 * (fine2 - 0.5))[..., None]
    else:
        t = np.clip(0.45 + 0.55 * (big - 0.5) + 0.35 * (mid - 0.5), 0, 1)
        c = dark + (midc - dark) * smoothstep(0.08, 0.6, t)[..., None]
        c = c + (light - c) * (smoothstep(0.58, 1.0, t) * 0.8)[..., None]
        wmask = smoothstep(0.52, 0.72, fbm_uv(u, v, 4, 4, 305, 3, 0.5))[..., None] * 0.45
        c = c * (1 - wmask) + warm * wmask
        c *= (0.84 + 0.24 * fine + 0.14 * (fine2 - 0.5))[..., None]
    # mineral speckles
    rng = np.random.default_rng(307)
    sp = rng.random((H, W), dtype=np.float32)
    c = c + ((sp > 0.992).astype(np.float32)[..., None] * 40.0) - ((sp < 0.012).astype(np.float32)[..., None] * 28.0)
    # cracks
    n = fbm_uv(u, v, 5, 5, 309, 4, 0.55)
    ridge = 1.0 - np.abs(2.0 * n - 1.0)
    cr = smoothstep(0.060, 0.0, ridge)
    c *= (1.0 - 0.60 * cr[..., None])
    # lichen pale crust patches (photo-accented)
    nl = fbm_uv(u, v, 9, 9, 315, 3, 0.55)
    lmask = np.clip(smoothstep(0.64, 0.76, nl + 0.12 * (fine - 0.5)) * 0.72, 0, 1)
    lcol = np.array((174, 176, 156), np.float32) * (0.82 + 0.36 * fine[..., None])
    lich = load_cc0("lichen_rock", W, H)
    if lich is not None:
        ll = lich @ np.array([0.299, 0.587, 0.114], np.float32)
        lm = np.clip(ll / (ll.mean() + 1e-3), 0.0, 2.2)
        lcol = lcol * (0.62 + 0.36 * lm[..., None])
    c = c * (1 - lmask[..., None] * 0.72) + lcol * lmask[..., None] * 0.72
    # moss: big soft patches
    nm = fbm_uv(u, v, 3, 3, 311, 4, 0.55)
    nm2 = fbm_uv(u, v, 10, 10, 312, 3, 0.55)
    nmf = noise_uv(u, v, 72, 72, 313)
    mask = np.clip(smoothstep(0.50, 0.66, 0.62 * nm + 0.38 * nm2 + 0.10 * (nmf - 0.5)), 0, 1)
    moss_d = np.array((44, 62, 34), np.float32)
    moss_m = np.array((86, 110, 48), np.float32)
    moss_l = np.array((142, 152, 72), np.float32)
    mt = np.clip(0.35 + 0.9 * (nmf - 0.25) + 0.4 * (nm2 - 0.5), 0, 1)
    mc = moss_d + (moss_m - moss_d) * smoothstep(0.0, 0.6, mt)[..., None]
    mc = mc + (moss_l - mc) * (smoothstep(0.62, 1.0, mt) * 0.7)[..., None]
    me = mask
    c = c * (1 - 0.86 * me[..., None]) + mc * 0.86 * me[..., None]
    _save_jpg(c, "rock_moss.jpg", quality=88)


def gen_bamboo_culm():
    W, H = 256, 256
    u = ((np.arange(W, dtype=np.float32) + 0.5) / W)[None, :]
    v = ((np.arange(H, dtype=np.float32) + 0.5) / H)[:, None]
    # v = 0/1 -> node; interior -> internode. base colour green-yellow gradient
    n1 = fbm_uv(u, v, 8, 3, 401, 3, 0.5)
    n2 = noise_uv(u, v, 32, 24, 402)
    base_d = np.array((82, 110, 56), np.float32)
    base_m = np.array((124, 146, 76), np.float32)
    base_l = np.array((168, 176, 100), np.float32)
    t = np.clip(0.35 + 0.7 * (0.6 * n1 + 0.4 * (1 - v)), 0, 1)
    c = base_d + (base_m - base_d) * smoothstep(0.0, 0.55, t)[..., None]
    c = c + (base_l - c) * (smoothstep(0.6, 1.0, t) * 0.65)[..., None]
    # top/bottom node rings (dark brown-olive band at v ~ 0 and 1)
    dv = np.minimum(v, 1.0 - v)
    ring = smoothstep(0.045, 0.012, dv)
    ringc = np.array((70, 68, 42), np.float32)
    c = c * (1 - 0.9 * ring[..., None]) + ringc * 0.9 * ring[..., None]
    # white powdery bloom just below the node (v small 0.03..0.14) and above (0.86..0.97)
    bloom = smoothstep(0.035, 0.08, dv) * smoothstep(0.17, 0.07, dv)
    bc = np.array((214, 214, 186), np.float32)
    c = c * (1 - 0.5 * bloom[..., None]) + bc * 0.5 * bloom[..., None]
    # subtle vertical streak & speckles
    c *= (0.9 + 0.22 * n2)[..., None]
    rng = np.random.default_rng(403)
    sp = rng.random((H, W), dtype=np.float32)
    c[rng.random((H, W)) > 0.992] *= 0.7
    c = c + (sp[..., None] - 0.5) * 8
    _save_jpg(c, "bamboo_culm.jpg", quality=88)


def contact_sheet():
    """debug sheet of all atlases over a neutral mid-grey-green backdrop."""
    names = ["leaves_pine.png", "leaves_fir.png", "leaves_maple.png", "leaves_ginkgo.png", "leaves_camphor.png",
             "leaves_willow.png", "leaves_bamboo.png", "leaves_shrub.png", "leaves_grass.png", "leaves_reeds.png",
             "leaves_flowers.png", "rock_moss.jpg", "bark_pine.jpg", "bark_willow.jpg", "bamboo_culm.jpg"]
    cell = 380
    cols = 3
    rows = (len(names) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell, rows * cell), (118, 122, 112))
    for i, nm in enumerate(names):
        p = os.path.join(TEX, nm)
        if not os.path.exists(p):
            continue
        im = Image.open(p).convert("RGBA")
        im.thumbnail((cell - 12, cell - 12), Image.LANCZOS)
        px = (i % cols) * cell + (cell - im.width) // 2
        py = (i // cols) * cell + (cell - im.height) // 2
        # backdrop checker-ish gradient per cell so alpha is visible
        bg = Image.new("RGBA", (cell, cell), (108, 112, 104, 255) if (i + i // cols) % 2 == 0 else (138, 138, 126, 255))
        sheet.paste(bg, ((i % cols) * cell, (i // cols) * cell))
        sheet.paste(im, (px, py), im)
    out = os.path.join(TEX, "_contact_sheet.png")
    sheet.save(out)
    print("  [sheet]", out)


def gen_preview_grass():
    """preview-only tiling meadow texture (lineup / forest scenes); not packed in any GLB."""
    W = H = 1024
    u = ((np.arange(W, dtype=np.float32) + 0.5) / W)[None, :]
    v = ((np.arange(H, dtype=np.float32) + 0.5) / H)[:, None]
    n1 = fbm_uv(u, v, 4, 4, 501, 4, 0.55)
    n2 = fbm_uv(u, v, 14, 14, 502, 4, 0.6)
    n3 = noise_uv(u, v, 128, 128, 503)
    n4 = fbm_uv(u, v, 3, 3, 504, 3, 0.5)
    n5 = noise_uv(u, v, 256, 256, 505)
    deep = np.array((50, 72, 33), np.float32)
    midc = np.array((90, 110, 52), np.float32)
    light = np.array((134, 138, 76), np.float32)
    soil = np.array((102, 90, 60), np.float32)
    t = np.clip(0.5 + 0.85 * (n2 - 0.5) + 0.6 * (n1 - 0.5) + 0.3 * (n3 - 0.5), 0, 1)
    c = deep + (midc - deep) * smoothstep(0.0, 0.6, t)[..., None]
    c = c + (light - c) * (smoothstep(0.62, 1.0, t) * 0.55)[..., None]
    dm = np.clip(smoothstep(0.56, 0.72, n4 + 0.16 * (n2 - 0.5)) * 0.60, 0, 1)
    c = c * (1 - dm[..., None]) + soil * dm[..., None]
    c *= (0.78 + 0.30 * n3 + 0.18 * (n5 - 0.5))[..., None]
    TAU = 2.0 * np.pi
    streak = 0.5 + 0.5 * np.sin(TAU * u * 34.0 + 0.6 * np.sin(TAU * v * 7.0) + 4.0 * n1)
    c *= (0.90 + 0.18 * streak + 0.10 * np.sin(TAU * v * 31.0 + 3.0 * n2))[..., None]
    prev = os.path.join(TEX, "preview")
    os.makedirs(prev, exist_ok=True)
    out = os.path.join(prev, "preview_lawn.jpg")
    Image.fromarray(np.clip(c, 0, 255).astype(np.uint8), "RGB").save(out, quality=88, optimize=True)
    print("  [prev ] preview_lawn.jpg          1024x1024  %6.1f KB" % (os.path.getsize(out) / 1024.0))


def gen_kit_atlases():
    """384 px down-sampled copies of the RGBA leaf atlases for the modular leaf-card kit GLBs (kit/leafcard_*.glb)."""
    outdir = os.path.join(TEX, "kit384")
    os.makedirs(outdir, exist_ok=True)
    for name in ("pine", "fir", "maple", "ginkgo", "camphor", "willow", "bamboo", "shrub"):
        im = Image.open(os.path.join(TEX, "leaves_%s.png" % name)).convert("RGBA").resize((384, 384), Image.LANCZOS)
        out = os.path.join(outdir, "leaves_%s_384.png" % name)
        im.save(out, optimize=True, compress_level=9)
        print("  [kit ] %-26s 384x384  %6.1f KB" % ("kit384/leaves_%s_384.png" % name, os.path.getsize(out) / 1024.0))


def main():
    import time
    t0 = time.time()
    which = sys.argv[1:] if len(sys.argv) > 1 else ["all"]
    all_ = "all" in which
    print("[gen_textures] onto", TEX)
    if all_ or "pine" in which:
        gen_pine()
    if all_ or "fir" in which:
        gen_fir()
    if all_ or "maple" in which:
        gen_maple()
    if all_ or "ginkgo" in which:
        gen_ginkgo()
    if all_ or "camphor" in which:
        gen_camphor()
    if all_ or "willow" in which:
        gen_willow()
    if all_ or "bamboo" in which:
        gen_bamboo()
    if all_ or "shrub" in which:
        gen_shrub()
    if all_ or "grass" in which:
        gen_grass()
    if all_ or "reeds" in which:
        gen_reeds()
    if all_ or "flowers" in which:
        gen_flowers()
    if all_ or "bark" in which:
        gen_barks()
    if all_ or "rock" in which:
        gen_rock()
    if all_ or "culm" in which:
        gen_bamboo_culm()
    if all_ or "preview" in which:
        gen_preview_grass()
    if all_ or "kit" in which:
        gen_kit_atlases()
    contact_sheet()
    tot = sum(os.path.getsize(os.path.join(TEX, f)) for f in os.listdir(TEX) if not f.startswith("_"))
    print("[gen_textures] done in %.1fs, textures total %.2f MB" % (time.time() - t0, tot / 1048576.0))


if __name__ == "__main__":
    main()
