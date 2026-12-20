"""
gen_textures.py — procedural textures for the Fengqiao wheelhouse interior.
Run with any Python that has numpy + Pillow (bundled DSH python works):
    python tools/blender/ship-interior/gen_textures.py
Writes into tools/blender/ship-interior/textures/ ; build_wheelhouse.py embeds them in the GLB.
"""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "textures")
os.makedirs(OUT, exist_ok=True)

FONT_KAI = r"C:\Windows\Fonts\simkai.ttf"
FONT_HEI = r"C:\Windows\Fonts\simhei.ttf"
FONT_SONG = r"C:\Windows\Fonts\simsun.ttc"
FONT_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"
FONT_GEO = r"C:\Windows\Fonts\georgia.ttf"
FONT_GEBI = r"C:\Windows\Fonts\georgiab.ttf"
FONT_GEOI = r"C:\Windows\Fonts\georgiai.ttf"
FONT_CONSTAN = r"C:\Windows\Fonts\constan.ttf"
FONT_CONSTANB = r"C:\Windows\Fonts\constanb.ttf"


def font(path, size, index=0):
    try:
        return ImageFont.truetype(path, size, index=index)
    except Exception:
        return ImageFont.truetype(FONT_SONG, size)


def save_jpg(arr, name, quality=88):
    """arr: float sRGB 0..1 [H,W,3] or uint8"""
    if arr.dtype != np.uint8:
        a = (np.clip(arr, 0, 1) * 255.0 + 0.5).astype(np.uint8)
    else:
        a = arr
    im = Image.fromarray(a, "RGB")
    im.save(os.path.join(OUT, name), quality=quality, subsampling=1, optimize=True)
    return im


def save_png(im, name):
    if isinstance(im, np.ndarray):
        im = Image.fromarray(im, "RGB" if im.shape[-1] == 3 else "RGBA")
    im.save(os.path.join(OUT, name), optimize=True)
    return im


# ------------------------------------------------------------------ noise ----
def perlin(shape, nx, ny, seed):
    """Periodic 2D gradient noise on [H,W], nx/ny lattice cells, output ~[-1,1]."""
    H, W = shape
    rng = np.random.default_rng(seed)
    ang = rng.uniform(0, 2 * math.pi, (ny, nx))
    gx = np.cos(ang); gy = np.sin(ang)
    x = np.linspace(0, nx, W, endpoint=False); y = np.linspace(0, ny, H, endpoint=False)
    ix = np.floor(x).astype(int); iy = np.floor(y).astype(int)
    fx = (x - ix)[None, :]; fy = (y - iy)[:, None]
    ix0 = ix % nx; ix1 = (ix + 1) % nx; iy0 = iy % ny; iy1 = (iy + 1) % ny
    ux = fx * fx * (3 - 2 * fx); uy = fy * fy * (3 - 2 * fy)
    n00 = gx[np.ix_(iy0, ix0)] * fx + gy[np.ix_(iy0, ix0)] * fy
    n10 = gx[np.ix_(iy0, ix1)] * (fx - 1) + gy[np.ix_(iy0, ix1)] * fy
    n01 = gx[np.ix_(iy1, ix0)] * fx + gy[np.ix_(iy1, ix0)] * (fy - 1)
    n11 = gx[np.ix_(iy1, ix1)] * (fx - 1) + gy[np.ix_(iy1, ix1)] * (fy - 1)
    a = n00 * (1 - ux) + n10 * ux
    b = n01 * (1 - ux) + n11 * ux
    return (a * (1 - uy) + b * uy) * 1.55


def fbm(shape, nx, ny, octaves=4, seed=0, persistence=0.5):
    total = np.zeros(shape); amp = 1.0; norm = 0.0
    for o in range(octaves):
        total += amp * perlin(shape, max(1, int(round(nx * 2 ** o))), max(1, int(round(ny * 2 ** o))), seed + 131 * o)
        norm += amp; amp *= persistence
    return total / norm


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def rgb(c):
    return np.array(c, dtype=np.float64) / 255.0


# ------------------------------------------------------------------- wood ----
def make_wood(name, dark, mid, light, rings=9, seed=1, contrast=1.0, size=1024,
              warp=0.42, fibres=1.0, quality=88):
    shape = (size, size)
    v = np.linspace(0, 1, size)[:, None]; u = np.linspace(0, 1, size)[None, :]
    w1 = fbm(shape, 2, 3, 4, seed)
    w2 = fbm(shape, 4, 10, 3, seed + 7)
    r = v * rings + warp * w1 + 0.15 * w2 + 0.035 * np.sin(2 * math.pi * (u * 1.0 + w1))
    band = 0.5 + 0.5 * np.sin(2 * math.pi * r)
    band = band ** 2.3
    band2 = 0.5 + 0.5 * np.sin(2 * math.pi * r * 2.7 + 1.3)
    fine = fbm(shape, 3, 96, 2, seed + 21)
    pores = fbm(shape, 14, 230, 2, seed + 33)
    blotch = fbm(shape, 2, 4, 3, seed + 51)
    # occasional darker mineral streak
    streak = smoothstep(0.15, 0.55, fbm(shape, 2, 16, 2, seed + 77))
    t = 0.20 + 0.54 * band + 0.14 * band2 + fibres * (0.26 * fine + 0.14 * pores) + 0.24 * blotch
    t = t - 0.14 * streak * band
    t = np.clip((t - 0.52) * contrast + 0.52, 0, 1)
    c = rgb(dark)[None, None, :] * (1 - t[..., None]) + rgb(light)[None, None, :] * t[..., None]
    c = c * 0.78 + rgb(mid)[None, None, :] * 0.22
    # faint warm hue shift along grain
    hue = fbm(shape, 2, 2, 2, seed + 99)[..., None] * 0.035
    c = c + hue * np.array([1.0, 0.55, 0.2])[None, None, :]
    return save_jpg(np.clip(c, 0, 1), name, quality=quality)


# ---------------------------------------------------------------- fabrics ----
def make_fabric(name, base, seed, size=512, weave=110, contrast=0.07, slub=0.05):
    shape = (size, size)
    v = np.linspace(0, 1, size)[:, None]; u = np.linspace(0, 1, size)[None, :]
    a = np.sin(2 * math.pi * u * weave); b = np.sin(2 * math.pi * v * weave)
    chk = a * b
    n1 = fbm(shape, 3, 60, 2, seed)
    n2 = fbm(shape, 24, 140, 2, seed + 17)
    n3 = fbm(shape, 2, 3, 3, seed + 29)
    f = 1.0 + contrast * (0.65 * chk + 0.5 * n1 + 0.35 * n2) + slub * n3
    c = rgb(base)[None, None, :] * f[..., None]
    # gentle warm/cool variation
    c = c + (fbm(shape, 3, 3, 2, seed + 41)[..., None] * np.array([0.025, 0.014, 0.0]))
    return save_jpg(np.clip(c, 0, 1), name, quality=90)


def make_brocade(name, size=512, seed=3):
    # 4x4 lattice of ruyi-cloud roundels
    S = size
    v = np.linspace(0, 1, S)[:, None]; u = np.linspace(0, 1, S)[None, :]
    cells = 4
    fu = (u * cells) % 1.0 - 0.5; fv = (v * cells) % 1.0 - 0.5
    r = np.sqrt(fu * fu + fv * fv)
    m = np.zeros((S, S))
    # ring
    m = np.maximum(m, 1 - smoothstep(0.015, 0.05, np.abs(r - 0.335)))
    # four lobes (ruyi head)
    for sx, sy in ((0.13, 0.0), (-0.13, 0.0), (0.0, 0.13), (0.0, -0.13)):
        rr = np.sqrt((fu - sx) ** 2 + (fv - sy) ** 2)
        m = np.maximum(m, np.exp(-((rr - 0.10) / 0.024) ** 2) * 0.95)
    # centre boss
    m = np.maximum(m, np.exp(-(r / 0.055) ** 2))
    # corner diamonds / little flowers between roundels
    du = (u * cells + 0.5) % 1.0 - 0.5; dv = (v * cells + 0.5) % 1.0 - 0.5
    dia = np.abs(du) + np.abs(dv)
    m = np.maximum(m, np.exp(-((dia - 0.16) / 0.022) ** 2) * 0.8 * (dia < 0.22))
    m = np.maximum(m, np.exp(-((dia - 0.075) / 0.022) ** 2) * 0.6 * (dia < 0.12))
    # faint connecting scroll arcs
    arcs = np.exp(-((r - 0.47) / 0.018) ** 2) * 0.35
    m = np.maximum(m, arcs)
    m = np.clip(m, 0, 1)
    dark = rgb((142, 112, 72)); light = rgb((230, 202, 150)); deep = rgb((96, 76, 48))
    # pattern sits on a woven ground
    g = fbm((S, S), 3, 3, 3, seed) * 0.5 + 0.5
    base = deep[None, None, :] * (1 - g[..., None]) + dark[None, None, :] * g[..., None]
    c = base * (1 - m[..., None]) + light[None, None, :] * m[..., None]
    weave = 1.0 + 0.07 * np.sin(2 * math.pi * u * 150) * np.sin(2 * math.pi * v * 150) + 0.05 * fbm((S, S), 20, 120, 2, seed + 9)
    c = c * weave[..., None]
    return save_jpg(np.clip(c, 0, 1), name, quality=90)


def make_lantern_silk(name, W=1024, H=512):
    """U wraps around the lantern (front panel at u=0.25 and 0.75)."""
    u = np.linspace(0, 1, W)[None, :]; v = np.linspace(0, 1, H)[:, None]  # v: 0 bottom .. 1 top
    # radial-ish glow: brighter at the belly (v~0.5)
    belly = np.exp(-((v - 0.5) / 0.36) ** 2)
    base_dark = rgb((112, 12, 8)); base_hot = rgb((224, 44, 18)); gold = rgb((246, 194, 100))
    c = base_dark[None, None, :] * (1 - belly[..., None] * 0.9) + base_hot[None, None, :] * belly[..., None] * 0.9
    c = np.broadcast_to(c, (H, W, 3)).copy()
    # silk threads
    weave = 1.0 + 0.07 * np.sin(2 * math.pi * u * 260) + 0.055 * np.sin(2 * math.pi * v * 170)
    c *= weave[..., None]
    # gold bands top/bottom with fret dashes
    def band_mask(center, half):
        return np.exp(-((v - center) / half) ** 6)
    bm = np.maximum(band_mask(0.065, 0.028), band_mask(0.935, 0.028))
    bm2 = np.maximum(band_mask(0.115, 0.008), band_mask(0.885, 0.008))
    # dashes along the bands
    dash = (np.sin(2 * math.pi * u * 36) > 0.15).astype(float)
    gm = np.clip(np.maximum(bm * (0.55 + 0.45 * dash), bm2 * 0.8), 0, 1)
    c = c * (1 - gm[..., None] * 0.9) + gold[None, None, :] * gm[..., None] * 0.9
    im = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8), "RGB").convert("RGBA")
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    # 6 panels, centres at u = (k+0.5)/6 -> 0.0833, 0.25, 0.4167, ...
    def px(uu, vv):
        return (uu * W, (1 - vv) * H)
    # subtle scroll clouds on every panel
    for k in range(6):
        cu = (k + 0.5) / 6.0
        col = (255, 204, 112, 120)
        for s in (-1, 1):
            cu2 = cu + s * 0.026
            for rad, a0, a1 in ((0.030, 200, 350), (0.020, 20, 170)):
                x0, y0 = px(cu2, 0.50); rr = rad * W
                d.arc([x0 - rr, y0 - rr * 0.9, x0 + rr, y0 + rr * 0.9], a0, a1, fill=col, width=6)
        d.ellipse([px(cu, 0.50)[0] - 14, px(cu, 0.50)[1] - 14, px(cu, 0.50)[0] + 14, px(cu, 0.50)[1] + 14], outline=(255, 210, 120, 150), width=5)
    # front & back panels: 枫桥 in gold
    fnt = font(FONT_KAI, 150)
    for cu in (0.25, 0.75):
        for ch, vv in (("枫", 0.69), ("桥", 0.33)):
            x, y = px(cu, vv)
            d.text((x, y), ch, font=fnt, fill=(255, 214, 128, 235), anchor="mm", stroke_width=2, stroke_fill=(120, 24, 8, 180))
    # small seal
    x, y = px(0.25, 0.19); d.rectangle([x - 17, y - 17, x + 17, y + 17], outline=(255, 214, 128, 200), width=4)
    lay = lay.resize((W, H), Image.LANCZOS)
    # blur slightly so the gold prints into the silk
    lay = lay.filter(ImageFilter.GaussianBlur(0.6))
    im.alpha_composite(lay)
    out = im.convert("RGB")
    out.save(os.path.join(OUT, name), optimize=True)
    return out


# ------------------------------------------------------------------- paper ----
def paper_bg(W, H, seed=5, base=(214, 192, 148), stain=0.10, edge=0.22, folds=True):
    shape = (H, W)
    n = fbm(shape, 3, 3, 4, seed)
    n2 = fbm(shape, 22, 22, 2, seed + 3)
    g = 0.5 + 0.5 * n
    c = rgb(base)[None, None, :] * (0.90 + 0.16 * g[..., None]) + n2[..., None] * 0.025
    v = np.linspace(-1, 1, H)[:, None]; u = np.linspace(-1, 1, W)[None, :]
    r = np.sqrt(u * u + v * v) / 1.414
    e = smoothstep(0.55, 1.0, r) * edge
    c = c * (1 - e[..., None]) + rgb((96, 66, 34))[None, None, :] * e[..., None] * 0.9
    # stains
    st = smoothstep(0.62, 0.9, fbm(shape, 4, 4, 3, seed + 19) * 0.5 + 0.5) * stain
    c = c * (1 - st[..., None]) + rgb((132, 86, 40))[None, None, :] * st[..., None]
    if folds:
        for fx in (0.33, 0.67):
            x = int(W * fx)
            c[:, x - 1:x + 2] *= 0.93
        c[int(H * 0.5) - 1:int(H * 0.5) + 2, :] *= 0.95
    return c


def make_chart(name="chart.png"):
    SS = 2
    W, H = 768 * SS, 560 * SS
    c = paper_bg(W, H, seed=11, base=(218, 196, 150))
    im = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8), "RGB").convert("RGBA")
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    sepia = (86, 54, 28, 235); faded = (112, 78, 44, 190); gold = (154, 108, 44, 230); red = (158, 46, 32, 235)

    def S(*v):
        if len(v) == 1:
            return int(v[0] * SS)
        return tuple(int(x * SS) for x in v)

    # borders
    d.rectangle([S(16), S(16), W - S(16), H - S(16)], outline=sepia, width=S(3))
    d.rectangle([S(24), S(24), W - S(24), H - S(24)], outline=sepia, width=S(1))
    for cx, cy in ((16, 16), (W // SS - 16, 16), (16, H // SS - 16), (W // SS - 16, H // SS - 16)):
        d.rectangle([S(cx - 6), S(cy - 6), S(cx + 6), S(cy + 6)], fill=red)
    # soft land tint patches
    rng = random.Random(7)
    for _ in range(26):
        x = rng.randint(60, 700); y = rng.randint(120, 500); w = rng.randint(40, 110); h = rng.randint(26, 70)
        col = rng.choice([(172, 160, 110), (190, 170, 118), (160, 150, 116), (196, 174, 126)])
        d.rounded_rectangle([S(x), S(y), S(x + w), S(y + h)], radius=S(8), fill=col + (95,), outline=faded, width=S(1))
        for k in range(0, w, 9):
            d.line([S(x + k + 4), S(y + h - 4), S(x + k + 12), S(y + 5)], fill=(116, 92, 52, 70), width=S(1))
    # canal: a broad meandering blue-green band
    pts = [(20, 470), (110, 445), (170, 400), (230, 408), (300, 360), (360, 330), (430, 322), (490, 280),
           (540, 250), (600, 228), (650, 180), (700, 150), (760, 142)]
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        x2, y2 = pts[min(i + 1, len(pts) - 1)]; x0, y0 = pts[max(i - 1, 0)]
        dx, dy = x2 - x0, y2 - y0; L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L, dx / L
        w = 15 + 5 * math.sin(i * 0.9)
        left.append((S(x + nx * w), S(y + ny * w))); right.append((S(x - nx * w), S(y - ny * w)))
    poly = left + right[::-1]
    d.polygon(poly, fill=(128, 160, 150, 210))
    d.line(left, fill=(58, 92, 92, 235), width=S(2)); d.line(right, fill=(58, 92, 92, 235), width=S(2))
    # tributaries
    for py in ((170, 400), (360, 330), (490, 280), (600, 228)):
        ex = 720 if py[0] < 400 else 60
        yy = py[1] + rng.randint(-40, 40)
        d.line([S(py[0]), S(py[1]), S((py[0] + ex) // 2), S(yy + 14), S(ex), S(yy)], fill=(86, 128, 128, 200), width=S(8), joint="curve")
        d.line([S(py[0]), S(py[1]), S((py[0] + ex) // 2), S(yy + 14), S(ex), S(yy)], fill=(62, 98, 98, 230), width=S(2), joint="curve")
    # little waves in the canal
    for k in range(22):
        i = rng.randint(2, len(pts) - 2); t = rng.random()
        x = pts[i][0] * (1 - t) + pts[i + 1][0] * t + rng.randint(-5, 5); y = pts[i][1] * (1 - t) + pts[i + 1][1] * t + rng.randint(-6, 6)
        d.arc([S(x - 8), S(y - 5), S(x + 8), S(y + 5)], 190, 350, fill=(70, 104, 104, 200), width=S(1))
    # town blocks
    def town(cx, cy, n, seed):
        rr = random.Random(seed)
        for _ in range(n):
            bx = cx + rr.randint(-48, 40); by = cy + rr.randint(-26, 26); bw = rr.randint(10, 24); bh = rr.randint(8, 14)
            d.rectangle([S(bx), S(by), S(bx + bw), S(by + bh)], fill=(112, 76, 48, 200), outline=sepia, width=S(1))
            d.line([S(bx - 2), S(by + bh // 2), S(bx + bw + 2), S(by + bh // 2)], fill=(70, 44, 26, 230), width=S(2))
    town(250, 418, 22, 3); town(610, 168, 16, 4); town(430, 250, 10, 5)
    # small stone bridges
    for (bx, by, rr) in ((305, 350, 0.2), (545, 258, -0.35)):
        lay2 = Image.new("RGBA", (110 * SS, 60 * SS), (0, 0, 0, 0)); d2 = ImageDraw.Draw(lay2)
        d2.arc([S(5), S(4), S(85), S(76)], 180, 360, fill=sepia, width=S(5))
        d2.line([S(5), S(20), S(5), S(44)], fill=sepia, width=S(4)); d2.line([S(85), S(20), S(85), S(44)], fill=sepia, width=S(4))
        lay2 = lay2.rotate(math.degrees(rr), resample=Image.BICUBIC)
        lay.alpha_composite(lay2, (S(bx - 55), S(by - 30)))
    # fields hatches bottom right
    for fx in range(560, 730, 38):
        for fy in range(430, 520, 26):
            d.rectangle([S(fx), S(fy), S(fx + 32), S(fy + 20)], outline=faded, width=S(1))
            for k in range(0, 32, 6):
                d.line([S(fx + k), S(fy + 20), S(fx + k + 10), S(fy)], fill=(120, 94, 54, 120), width=S(1))

    # compass rose (bottom right)
    cx, cy = 672, 468; R = 50
    for k in range(16):
        a = k * math.pi / 8
        rr = R if k % 4 == 0 else (R * 0.72 if k % 2 == 0 else R * 0.46)
        tip = (cx + math.sin(a) * rr, cy - math.cos(a) * rr)
        l = (cx + math.sin(a + math.pi / 2) * 7, cy - math.cos(a + math.pi / 2) * 7)
        r = (cx + math.sin(a - math.pi / 2) * 7, cy - math.cos(a - math.pi / 2) * 7)
        d.polygon([S(cx), S(cy), S(*l), S(*tip)], fill=(sepia if k % 2 == 0 else gold))
        d.polygon([S(cx), S(cy), S(*r), S(*tip)], fill=(gold if k % 2 == 0 else (236, 214, 170, 255)))
        d.line([S(l[0]), S(l[1]), S(tip[0]), S(tip[1]), S(r[0]), S(r[1]), S(cx), S(cy)], fill=sepia, width=S(1))
    d.ellipse([S(cx - 6), S(cy - 6), S(cx + 6), S(cy + 6)], fill=(246, 226, 178, 255), outline=sepia, width=S(2))
    d.ellipse([S(cx - R), S(cy - R), S(cx + R), S(cy + R)], outline=faded, width=S(1))
    f_small = font(FONT_KAI, S(17))
    d.text((S(cx), S(cy - R - 14)), "北", font=f_small, fill=red, anchor="mm")

    # scale bar
    bx, by = 560, 52
    for k in range(4):
        d.rectangle([S(bx + k * 26), S(by), S(bx + k * 26 + 26), S(by + 5)], fill=(sepia if k % 2 == 0 else (236, 220, 186, 255)))
    d.rectangle([S(bx), S(by), S(bx + 104), S(by + 5)], outline=sepia, width=S(1))
    d.text((S(bx), S(by - 24)), "十里", font=font(FONT_KAI, S(19)), fill=sepia)
    d.text((S(bx + 112), S(by - 24)), "官尺二千丈", font=font(FONT_KAI, S(17)), fill=faded)

    # title cartouche
    d.rounded_rectangle([S(36), S(32), S(312), S(100)], radius=S(8), fill=(228, 208, 166, 228), outline=sepia, width=S(2))
    d.rounded_rectangle([S(42), S(38), S(306), S(94)], radius=S(6), outline=faded, width=S(1))
    d.text((S(170), S(66)), "枫桥漕运图", font=font(FONT_KAI, S(42)), fill=(66, 38, 20), anchor="mm")
    d.rounded_rectangle([S(268), S(46), S(298), S(76)], radius=S(3), fill=red)
    d.text((S(283), S(61)), "漕", font=font(FONT_KAI, S(22)), fill=(246, 224, 184), anchor="mm")
    # labels
    d.text((S(205), S(462)), "枫桥镇", font=font(FONT_KAI, S(27)), fill=(60, 34, 18), anchor="mm")
    d.ellipse([S(260), S(452), S(270), S(462)], fill=red)
    d.text((S(350), S(128)), "寒山寺", font=font(FONT_KAI, S(27)), fill=(60, 34, 18), anchor="mm")
    d.text((S(632), S(116)), "姑苏城", font=font(FONT_KAI, S(29)), fill=(60, 34, 18), anchor="mm")
    d.text((S(420), S(296)), "运  河", font=font(FONT_KAI, S(24)), fill=(232, 244, 236, 235), anchor="mm")
    d.text((S(92), S(512)), "阊门", font=font(FONT_KAI, S(21)), fill=sepia)
    d.text((S(535), S(390)), "木渎", font=font(FONT_KAI, S(21)), fill=sepia)
    d.text((S(590), S(352)), "横塘", font=font(FONT_KAI, S(21)), fill=sepia)
    d.text((S(80), S(148)), "舟行自枫桥至阊门", font=font(FONT_KAI, S(20)), fill=faded)
    d.text((S(80), S(174)), "水路三十里 风顺半日可达", font=font(FONT_KAI, S(20)), fill=faded)
    d.text((S(470), S(524)), "丙午年仲夏 枫桥船坞绘", font=font(FONT_KAI, S(18)), fill=faded)
    # tiny junk boats
    for (px_, py_) in ((200, 396), (372, 334), (575, 224)):
        d.polygon([S(px_ - 13), S(py_), S(px_ + 13), S(py_), S(px_ + 9), S(py_ + 7), S(px_ - 9), S(py_ + 7)], fill=(84, 52, 30, 235))
        d.line([S(px_), S(py_), S(px_), S(py_ - 18)], fill=sepia, width=S(2))
        d.polygon([S(px_), S(py_ - 17), S(px_ + 13), S(py_ - 4), S(px_), S(py_ - 4)], fill=(234, 222, 194, 235), outline=sepia)
    out = Image.alpha_composite(im, lay).convert("RGB").resize((768, 560), Image.LANCZOS)
    out.save(os.path.join(OUT, name), optimize=True)
    return out


def make_log_cover(name="log_cover.jpg"):
    SS = 2; W, H = 384 * SS, 256 * SS
    shape = (H, W)
    n = fbm(shape, 30, 20, 3, 17); n2 = fbm(shape, 150, 100, 2, 18)
    c = rgb((22, 44, 56))[None, None, :] * (1 + 0.25 * n[..., None] + 0.06 * n2[..., None])
    im = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8), "RGB").convert("RGBA")
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    gold = (204, 164, 88, 235); gold2 = (232, 200, 130, 245)
    d.rectangle([18 * SS, 18 * SS, W - 18 * SS, H - 18 * SS], outline=gold, width=3 * SS)
    d.rectangle([28 * SS, 28 * SS, W - 28 * SS, H - 28 * SS], outline=gold, width=1 * SS)
    # corner ornaments
    for cx, cy in ((36, 36), (384 - 36, 36), (36, 256 - 36), (384 - 36, 256 - 36)):
        d.ellipse([(cx - 7) * SS, (cy - 7) * SS, (cx + 7) * SS, (cy + 7) * SS], outline=gold, width=2 * SS)
    # title slip
    d.rounded_rectangle([246 * SS, 54 * SS, 322 * SS, 204 * SS], radius=4 * SS, fill=(236, 224, 196, 245), outline=(128, 96, 54, 245), width=2 * SS)
    fnt = font(FONT_KAI, 46 * SS)
    for i, ch in enumerate("航海日志"):
        d.text((284 * SS, (84 + i * 44) * SS), ch, font=fnt, fill=(34, 28, 22, 245), anchor="mm")
    fnt2 = font(FONT_GEBI, 26 * SS)
    d.text((136 * SS, 104 * SS), "FENGQIAO", font=fnt2, fill=gold2, anchor="mm")
    fnt3 = font(FONT_GEOI, 19 * SS)
    d.text((136 * SS, 138 * SS), "Log of the Canal", font=fnt3, fill=gold, anchor="mm")
    d.line([88 * SS, 158 * SS, 190 * SS, 158 * SS], fill=gold, width=2 * SS)
    d.text((136 * SS, 178 * SS), "枫桥号 · 第一册", font=font(FONT_KAI, 21 * SS), fill=gold2, anchor="mm")
    out = Image.alpha_composite(im, lay).convert("RGB").resize((384, 256), Image.LANCZOS)
    out.save(os.path.join(OUT, name), quality=92)
    return out


def make_plaque(name, title, W=768, H=256, seal="漕运", sub="FENGQIAO CANAL FREIGHTER", font_size=150,
                bg=(28, 20, 15), accent=(226, 184, 104), red_seal=True, sub_font=20):
    SS = 2
    shape = (H * SS, W * SS)
    n = fbm(shape, 3, 26, 3, 23); n2 = fbm(shape, 2, 60, 2, 27)
    c = rgb(bg)[None, None, :] * (1 + 0.5 * n[..., None] + 0.12 * n2[..., None])
    im = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8), "RGB").convert("RGBA")
    lay = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    gold = accent + (245,); goldd = (150, 108, 48, 245)
    # double border with meander corners
    m = 16 * SS
    d.rounded_rectangle([m, m, W * SS - m, H * SS - m], radius=10 * SS, outline=gold, width=4 * SS)
    d.rounded_rectangle([m + 12 * SS, m + 12 * SS, W * SS - m - 12 * SS, H * SS - m - 12 * SS], radius=5 * SS, outline=goldd, width=2 * SS)
    # corner frets
    for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        ox = (m + 30 * SS) if sx > 0 else (W * SS - m - 30 * SS)
        oy = (m + 30 * SS) if sy > 0 else (H * SS - m - 30 * SS)
        for k in range(3):
            x0 = ox + sx * k * 14 * SS; y0 = oy
            d.line([(x0, y0 - sy * 0), (x0, y0 + sy * 20 * SS)], fill=gold, width=3 * SS)
            d.line([(x0, y0 + sy * 20 * SS), (x0 + sx * 14 * SS, y0 + sy * 20 * SS)], fill=gold, width=3 * SS)
    # title text with slight embossed shadow
    fnt = font(FONT_KAI, font_size * SS)
    cx, cy = W * SS // 2, int(H * SS * 0.47)
    spacing = int(font_size * SS * 1.08)
    chars = [ch for ch in title]
    total = spacing * (len(chars) - 1)
    for i, ch in enumerate(chars):
        x = cx - total // 2 + i * spacing
        d.text((x + 3 * SS, cy + 4 * SS), ch, font=fnt, fill=(8, 5, 3, 230), anchor="mm")
        d.text((x, cy), ch, font=fnt, fill=gold, anchor="mm")
    # subtitle
    if sub:
        fnt2 = font(FONT_CONSTAN, sub_font * SS)
        d.text((cx, int(H * SS * 0.845)), sub, font=fnt2, fill=(196, 152, 82, 235), anchor="mm")
        # little diamonds either side
        yy = int(H * SS * 0.845)
        tw = d.textlength(sub, font=fnt2)
        for s in (-1, 1):
            xx = cx + s * (tw / 2 + 26 * SS)
            d.polygon([(xx, yy - 7 * SS), (xx + 7 * SS, yy), (xx, yy + 7 * SS), (xx - 7 * SS, yy)], fill=gold)
    if red_seal and seal:
        sx_ = W * SS - 74 * SS; sy_ = H * SS // 2
        d.rounded_rectangle([sx_ - 24 * SS, sy_ - 38 * SS, sx_ + 24 * SS, sy_ + 38 * SS], radius=4 * SS, fill=(158, 38, 28, 250), outline=(226, 184, 104, 230), width=2 * SS)
        fs = font(FONT_KAI, 28 * SS)
        d.text((sx_, sy_ - 18 * SS), seal[0], font=fs, fill=(250, 228, 190), anchor="mm")
        d.text((sx_, sy_ + 18 * SS), seal[-1], font=fs, fill=(250, 228, 190), anchor="mm")
    out = Image.alpha_composite(im, lay).convert("RGB").resize((W, H), Image.LANCZOS)
    out.save(os.path.join(OUT, name), optimize=True)
    return out


# ------------------------------------------------------------------ dials ----
def make_compass_face(name="compass_face.png", S=512):
    SS = 2; W = S * SS
    im = Image.new("RGB", (W, W), (16, 19, 22)); d = ImageDraw.Draw(im, "RGBA")
    cx = cy = W // 2
    ivory = (232, 216, 178, 255); gold = (222, 176, 96, 255); goldd = (160, 118, 56, 255); red = (204, 56, 40, 255); ink = (18, 22, 28, 255)
    # background vignette
    yy, xx = np.mgrid[0:W, 0:W]
    rr = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / (W * 0.5)
    bg = np.stack([20 + 16 * (1 - rr ** 2), 24 + 18 * (1 - rr ** 2), 28 + 20 * (1 - rr ** 2)], -1)
    im = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8), "RGB"); d = ImageDraw.Draw(im, "RGBA")

    def R(r):
        return r * W * 0.5

    # outer ivory ring
    d.ellipse([cx - R(0.955), cy - R(0.955), cx + R(0.955), cy + R(0.955)], fill=(226, 210, 172, 255), outline=(112, 82, 40, 255), width=SS * 4)
    d.ellipse([cx - R(0.86), cy - R(0.86), cx + R(0.86), cy + R(0.86)], fill=(16, 19, 22, 255), outline=(126, 92, 46, 255), width=SS * 3)
    # degree ticks on ivory ring
    for k in range(72):
        a = k * 5 * math.pi / 180
        r0 = R(0.885) if k % 6 == 0 else R(0.925)
        r1 = R(0.952) if k % 6 == 0 else R(0.945)
        d.line([cx + math.sin(a) * r0, cy - math.cos(a) * r0, cx + math.sin(a) * r1, cy - math.cos(a) * r1], fill=ink, width=SS * (3 if k % 6 == 0 else 2))
    for k in range(0, 360, 30):
        if k % 90 == 0:
            continue
        a = math.radians(k)
        d.text((cx + math.sin(a) * R(0.905), cy - math.cos(a) * R(0.905)), str(k), font=font(FONT_GEO, SS * 17), fill=(32, 32, 32, 255), anchor="mm")
    # inner gold ring
    d.ellipse([cx - R(0.84), cy - R(0.84), cx + R(0.84), cy + R(0.84)], outline=gold, width=SS * 3)
    d.ellipse([cx - R(0.80), cy - R(0.80), cx + R(0.80), cy + R(0.80)], outline=goldd, width=SS * 2)

    # 32-point compass rose
    pts = []
    for k in range(32):
        a = k * math.pi / 16
        if k % 8 == 0:
            rr_ = 0.78; kind = 4
        elif k % 4 == 0:
            rr_ = 0.58; kind = 3
        elif k % 2 == 0:
            rr_ = 0.44; kind = 2
        else:
            rr_ = 0.28; kind = 1
        pts.append((a, rr_, kind))
    for a, rr_, kind in pts:
        col = gold if kind >= 3 else (188, 146, 78, 255)
        if kind == 4:
            col = ivory
        # left half dark, right half bright
        for side in (-1, 1):
            a2 = a + side * math.pi / 2 * 0.36
            tip = (cx + math.sin(a) * R(rr_), cy - math.cos(a) * R(rr_))
            base = (cx + math.sin(a2) * R(0.105), cy - math.cos(a2) * R(0.105))
            c2 = col if side > 0 else (col[0] // 2 + 8, col[1] // 2 + 6, col[2] // 2 + 2, 255)
            d.polygon([(cx, cy), base, tip], fill=c2, outline=goldd if kind >= 3 else None)
    # N pointer red accent
    a = 0.0
    d.polygon([(cx, cy), (cx - R(0.085), cy + R(0.04)), (cx, cy - R(0.60))], fill=red)
    d.polygon([(cx, cy), (cx + R(0.085), cy + R(0.04)), (cx, cy - R(0.60))], fill=(236, 86, 56, 255))
    # cardinal letters
    for lab, deg_ in (("N", 0), ("E", 90), ("S", 180), ("W", 270)):
        a = math.radians(deg_)
        x = cx + math.sin(a) * R(0.685); y = cy - math.cos(a) * R(0.685)
        d.text((x, y), lab, font=font(FONT_GEBI, SS * 52), fill=(red if lab == "N" else ivory), anchor="mm", stroke_width=SS * 2, stroke_fill=(12, 14, 16, 255))
    for lab, deg_ in (("北", 0), ("东", 90), ("南", 180), ("西", 270)):
        a = math.radians(deg_ + 45 if lab in ("北", "南") else deg_)
    # intercardinals chinese
    for lab, deg_ in (("东北", 45), ("东南", 135), ("西南", 225), ("西北", 315)):
        a = math.radians(deg_)
        x = cx + math.sin(a) * R(0.67); y = cy - math.cos(a) * R(0.67)
        d.text((x, y), lab, font=font(FONT_KAI, SS * 22), fill=gold, anchor="mm", stroke_width=SS, stroke_fill=(12, 14, 16, 255))
    # centre rosette
    d.ellipse([cx - R(0.075), cy - R(0.075), cx + R(0.075), cy + R(0.075)], fill=(22, 26, 30, 255), outline=gold, width=SS * 3)
    d.ellipse([cx - R(0.026), cy - R(0.026), cx + R(0.026), cy + R(0.026)], fill=gold)
    # maker line
    d.text((cx, cy + R(0.915)), "枫桥船坞", font=font(FONT_KAI, SS * 20), fill=(38, 30, 22, 255), anchor="mm")
    out = im.resize((S, S), Image.LANCZOS)
    out.save(os.path.join(OUT, name), optimize=True)
    return out


def polar_xy(cx, cy, r, deg):
    a = math.radians(deg)
    return (cx + math.sin(a) * r, cy - math.cos(a) * r)


def make_telegraph_face(name="telegraph_face.png", S=512):
    SS = 2; W = S * SS
    yy, xx = np.mgrid[0:W, 0:W]; cx = cy = W // 2
    rr = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / (W * 0.5)
    bg = np.stack([16 + 16 * (1 - rr ** 2), 17 + 15 * (1 - rr ** 2), 19 + 16 * (1 - rr ** 2)], -1)
    im = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8), "RGB"); d = ImageDraw.Draw(im, "RGBA")
    ivory = (238, 224, 190, 255); gold = (232, 186, 104, 255); red = (224, 78, 50, 255); green = (104, 190, 116, 255); ink = (12, 14, 16, 255)

    def R(r):
        return r * W * 0.5
    # bezel-backed outer ring
    d.ellipse([cx - R(0.975), cy - R(0.975), cx + R(0.975), cy + R(0.975)], fill=(22, 22, 22, 255), outline=gold, width=SS * 7)
    d.ellipse([cx - R(0.90), cy - R(0.90), cx + R(0.90), cy + R(0.90)], outline=gold, width=SS * 3)
    # coloured arcs (ahead green on right, astern red on left)
    def arc(deg0, deg1, rad, col, width):
        d.arc([cx - R(rad), cy - R(rad), cx + R(rad), cy + R(rad)], deg0 - 90, deg1 - 90, fill=col, width=width)
    arc(26, 150, 0.885, green, SS * 13)
    arc(210, 334, 0.885, red, SS * 13)
    arc(-12, 12, 0.885, (240, 200, 112, 255), SS * 13)
    # ticks
    for k in range(0, 360, 5):
        a = math.radians(k)
        major = (k % 15 == 0)
        r0 = R(0.765) if major else R(0.80); r1 = R(0.84)
        d.line([cx + math.sin(a) * r0, cy - math.cos(a) * r0, cx + math.sin(a) * r1, cy - math.cos(a) * r1], fill=ivory if major else (176, 160, 128, 255), width=SS * (4 if major else 2))
    # labels around dial at 30-degree positions: 0 stop; to right (+deg, clockwise) ahead speeds; to left (-deg) astern
    labels = [(0, "停车", "STOP", ivory), (30, "微速", "SLOW", ivory), (60, "半速", "HALF", ivory), (90, "全速", "FULL", ivory),
              (-30, "微退", "SLOW", ivory), (-60, "半退", "HALF", ivory), (-90, "全退", "FULL", ivory)]
    for deg, zh, en, col in labels:
        a = math.radians(deg)
        x = cx + math.sin(a) * R(0.60); y = cy - math.cos(a) * R(0.60)
        # rotate label by drawing on tile
        tile = Image.new("RGBA", (SS * 124, SS * 84), (0, 0, 0, 0)); td = ImageDraw.Draw(tile)
        td.text((SS * 62, SS * 30), zh, font=font(FONT_KAI, SS * 28), fill=col, anchor="mm")
        td.text((SS * 62, SS * 64), en, font=font(FONT_CONSTANB, SS * 15), fill=(222, 180, 104, 255), anchor="mm")
        tile = tile.rotate(-deg, resample=Image.BICUBIC, expand=True)
        im.paste(tile, (int(x - tile.width / 2), int(y - tile.height / 2)), tile)
    # centre
    d.ellipse([cx - R(0.20), cy - R(0.20), cx + R(0.20), cy + R(0.20)], fill=(20, 20, 20, 255), outline=gold, width=SS * 4)
    d.text((cx, cy - R(0.075)), "车 钟", font=font(FONT_KAI, SS * 34), fill=ivory, anchor="mm")
    d.text((cx, cy + R(0.085)), "ENGINE ORDER", font=font(FONT_CONSTANB, SS * 15), fill=gold, anchor="mm")
    d.text((cx, cy + R(0.855)), "枫桥船坞 · 甲辰年造", font=font(FONT_KAI, SS * 21), fill=(206, 170, 104, 255), anchor="mm")
    out = im.resize((S, S), Image.LANCZOS)
    out.save(os.path.join(OUT, name), optimize=True)
    return out


def make_clock_face(name="clock_face.png", S=256):
    SS = 3; W = S * SS
    yy, xx = np.mgrid[0:W, 0:W]; cx = cy = W // 2
    rr = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / (W * 0.5)
    c = np.stack([236 - 22 * rr ** 2, 222 - 26 * rr ** 2, 190 - 34 * rr ** 2], -1)
    im = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8), "RGB").convert("RGBA"); d = ImageDraw.Draw(im, "RGBA")
    ink = (34, 28, 22, 255); red = (156, 42, 30, 255); gold = (156, 116, 52, 255)

    def R(r):
        return r * W * 0.5
    d.ellipse([cx - R(0.92), cy - R(0.92), cx + R(0.92), cy + R(0.92)], outline=ink, width=SS * 4)
    d.ellipse([cx - R(0.86), cy - R(0.86), cx + R(0.86), cy + R(0.86)], outline=gold, width=SS * 2)
    for k in range(60):
        a = math.radians(k * 6)
        r0 = 0.70 if k % 5 == 0 else 0.76; r1 = 0.82
        d.line([cx + math.sin(a) * R(r0), cy - math.cos(a) * R(r0), cx + math.sin(a) * R(r1), cy - math.cos(a) * R(r1)], fill=ink, width=SS * (5 if k % 5 == 0 else 2))
    romans = ["XII", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI"]
    for i, lab in enumerate(romans):
        a = math.radians(i * 30)
        x = cx + math.sin(a) * R(0.575); y = cy - math.cos(a) * R(0.575)
        d.text((x, y), lab, font=font(FONT_GEBI, SS * 29), fill=ink, anchor="mm")
    # inner track + 24h ring
    d.ellipse([cx - R(0.42), cy - R(0.42), cx + R(0.42), cy + R(0.42)], outline=(170, 138, 86, 230), width=SS * 2)
    d.text((cx, cy - R(0.25)), "枫桥船坞", font=font(FONT_KAI, SS * 20), fill=(78, 56, 34, 255), anchor="mm")
    d.text((cx, cy + R(0.26)), "MARINE CLOCK", font=font(FONT_CONSTANB, SS * 11), fill=(110, 82, 48, 255), anchor="mm")
    d.ellipse([cx - R(0.045), cy - R(0.045), cx + R(0.045), cy + R(0.045)], outline=red, width=SS * 2)
    # hands at 10:09
    def hand(deg, length, tail, width, col):
        a = math.radians(deg)
        dx, dy = math.sin(a), -math.cos(a)
        px_, py_ = math.cos(a), math.sin(a)
        pts = [(cx + dx * R(length), cy + dy * R(length)), (cx + px_ * R(width) - dx * R(tail), cy + py_ * R(width) - dy * R(tail)),
               (cx - dx * R(tail), cy - dy * R(tail)), (cx - px_ * R(width) - dx * R(tail), cy - py_ * R(width) - dy * R(tail))]
        d.polygon(pts, fill=col)
    hand(304, 0.50, 0.10, 0.045, ink)      # hour ~10:09
    hand(54, 0.72, 0.12, 0.032, ink)       # minute
    hand(150, 0.76, 0.18, 0.014, red)      # second
    d.ellipse([cx - R(0.055), cy - R(0.055), cx + R(0.055), cy + R(0.055)], fill=gold, outline=ink, width=SS * 2)
    out = im.convert("RGB").resize((S, S), Image.LANCZOS)
    out.save(os.path.join(OUT, name), optimize=True)
    return out


def make_gauge_face(name="gauge_face.png", S=256, title="炉 压", unit="kg/cm²", vmax=2.0, value=1.12, major=0.5, red_from=1.6, accent=(204, 78, 48)):
    SS = 3; W = S * SS; cx, cy = W // 2, W // 2
    yy, xx = np.mgrid[0:W, 0:W]; rr = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / (W * 0.5)
    c = np.stack([22 + 14 * (1 - rr ** 2), 22 + 14 * (1 - rr ** 2), 24 + 14 * (1 - rr ** 2)], -1)
    im = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8), "RGB").convert("RGBA"); d = ImageDraw.Draw(im, "RGBA")
    ivory = (236, 222, 190, 255); gold = (222, 178, 98, 255)

    def R(r):
        return r * W * 0.5
    d.ellipse([cx - R(0.965), cy - R(0.965), cx + R(0.965), cy + R(0.965)], outline=gold, width=SS * 6)
    d.ellipse([cx - R(0.86), cy - R(0.86), cx + R(0.86), cy + R(0.86)], outline=(176, 138, 72, 255), width=SS * 2)
    # sweep from -120 to +120 deg
    a0, a1 = -120.0, 120.0
    def val_deg(v):
        return a0 + (a1 - a0) * (v / vmax)
    # coloured red zone arc
    d.arc([cx - R(0.78), cy - R(0.78), cx + R(0.78), cy + R(0.78)], 90 + val_deg(red_from), 90 + a1, fill=accent + (255,), width=SS * 10)
    d.arc([cx - R(0.78), cy - R(0.78), cx + R(0.78), cy + R(0.78)], 90 + a0, 90 + val_deg(red_from), fill=(228, 196, 128, 220), width=SS * 4)
    v = 0.0
    while v <= vmax + 1e-6:
        deg = val_deg(v); a = math.radians(deg)
        r0 = 0.64 if abs(v / major - round(v / major)) < 1e-6 else 0.70; r1 = 0.78
        d.line([cx + math.sin(a) * R(r0), cy - math.cos(a) * R(r0), cx + math.sin(a) * R(r1), cy - math.cos(a) * R(r1)], fill=ivory, width=SS * (4 if r0 == 0.64 else 2))
        if r0 == 0.64:
            x = cx + math.sin(a) * R(0.555); y = cy - math.cos(a) * R(0.555)
            d.text((x, y), ("%.1f" % v), font=font(FONT_CONSTANB, SS * 22), fill=ivory, anchor="mm")
        v += 0.1
    d.text((cx, cy - R(0.20)), title, font=font(FONT_KAI, SS * 32), fill=ivory, anchor="mm")
    d.text((cx, cy + R(0.34)), unit, font=font(FONT_CONSTAN, SS * 20), fill=gold, anchor="mm")
    d.text((cx, cy + R(0.52)), "枫桥船坞", font=font(FONT_KAI, SS * 19), fill=(190, 158, 100, 255), anchor="mm")
    # needle
    deg = val_deg(value); a = math.radians(deg)
    dx, dy = math.sin(a), -math.cos(a); px_, py_ = math.cos(a), math.sin(a)
    tip = (cx + dx * R(0.70), cy + dy * R(0.70)); tail = (cx - dx * R(0.16), cy - dy * R(0.16))
    d.polygon([tip, (cx + px_ * R(0.035), cy + py_ * R(0.035)), tail, (cx - px_ * R(0.035), cy - py_ * R(0.035))], fill=(226, 92, 54, 255))
    d.ellipse([cx - R(0.085), cy - R(0.085), cx + R(0.085), cy + R(0.085)], fill=(28, 26, 24, 255), outline=gold, width=SS * 4)
    d.ellipse([cx - R(0.03), cy - R(0.03), cx + R(0.03), cy + R(0.03)], fill=gold)
    out = im.convert("RGB").resize((S, S), Image.LANCZOS)
    out.save(os.path.join(OUT, name), optimize=True)
    return out


def make_hub_badge(name="hub_badge.png", S=256):
    SS = 3; W = S * SS; cx = cy = W // 2
    yy, xx = np.mgrid[0:W, 0:W]; rr = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / (W * 0.5)
    # brass disc: raised rim, inner brushed field
    ramp = np.clip(1.1 - 0.55 * rr, 0.35, 1.1)
    base = np.array([206, 158, 78], dtype=float)
    c = base[None, None, :] * ramp[..., None] + np.array([32, 22, 8])[None, None, :] * (1 - ramp[..., None]) * 0.5
    # radial brushed streaks
    ang = np.arctan2(yy - cy, xx - cx)
    brush = 0.06 * np.sin(ang * 38 + rr * 30) * (0.4 + 0.6 * rr)
    c = c * (1 + brush[..., None])
    # rings
    ringval = np.exp(-((rr - 0.88) / 0.035) ** 2) + 0.7 * np.exp(-((rr - 0.70) / 0.018) ** 2)
    c = c * (1 - 0.45 * ringval[..., None])
    im = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    lay = Image.new("RGBA", (W, W), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ink = (52, 32, 12, 250); hi = (252, 222, 150, 220)

    def R(r):
        return r * W * 0.5
    d.ellipse([cx - R(0.70), cy - R(0.70), cx + R(0.70), cy + R(0.70)], outline=ink, width=SS * 4)
    d.ellipse([cx - R(0.665), cy - R(0.665), cx + R(0.665), cy + R(0.665)], outline=hi, width=SS * 2)
    # rope / laurel dashes around the ring
    for k in range(40):
        a = k * 2 * math.pi / 40
        x0 = cx + math.cos(a) * R(0.765); y0 = cy + math.sin(a) * R(0.765)
        d.ellipse([x0 - R(0.028), y0 - R(0.028), x0 + R(0.028), y0 + R(0.028)], fill=ink)
    fnt = font(FONT_KAI, int(SS * 74))
    for ch, dx_ in (("枫", -SS * 35), ("桥", SS * 35)):
        d.text((cx + dx_ + SS * 3, cy - SS * 4 + SS * 4), ch, font=fnt, fill=hi, anchor="mm")
        d.text((cx + dx_, cy - SS * 4), ch, font=fnt, fill=ink, anchor="mm")
    # small scrolls
    for sx in (-1, 1):
        d.arc([cx + sx * R(0.52) - R(0.12), cy + R(0.18), cx + sx * R(0.52) + R(0.12), cy + R(0.42)], 190, 350, fill=ink, width=SS * 5)
    d.text((cx, cy + R(0.56)), "FENGQIAO", font=font(FONT_CONSTANB, SS * 15), fill=ink, anchor="mm")
    out = Image.alpha_composite(im, lay).convert("RGB").resize((S, S), Image.LANCZOS)
    out.save(os.path.join(OUT, name), optimize=True)
    return out


def make_maker_plate(name="maker_plate.png", W=512, H=96, text="枫桥船坞 · 甲辰年造"):
    SS = 2
    shape = (H * SS, W * SS)
    n = fbm(shape, 2, 30, 3, 5); n2 = fbm(shape, 3, 8, 2, 9)
    c = np.array([212, 166, 86], dtype=float)[None, None, :] * (0.8 + 0.25 * n[..., None] + 0.1 * n2[..., None])
    im = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    lay = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ink = (58, 36, 14, 250); hi = (252, 226, 160, 230)
    d.rounded_rectangle([6 * SS, 6 * SS, W * SS - 6 * SS, H * SS - 6 * SS], radius=8 * SS, outline=ink, width=3 * SS)
    d.rounded_rectangle([13 * SS, 13 * SS, W * SS - 13 * SS, H * SS - 13 * SS], radius=5 * SS, outline=hi, width=1 * SS)
    ft = font(FONT_KAI, 46 * SS)
    d.text((W * SS // 2 + 2 * SS, H * SS // 2 + 2 * SS), text, font=ft, fill=hi, anchor="mm")
    d.text((W * SS // 2, H * SS // 2), text, font=ft, fill=ink, anchor="mm")
    for sx in (-1, 1):
        x = W * SS // 2 + sx * (d.textlength(text, font=ft) / 2 + 36 * SS)
        d.ellipse([x - 6 * SS, H * SS // 2 - 6 * SS, x + 6 * SS, H * SS // 2 + 6 * SS], fill=ink)
    out = Image.alpha_composite(im, lay).convert("RGB").resize((W, H), Image.LANCZOS)
    out.save(os.path.join(OUT, name), optimize=True)
    return out


def make_carpet(name="carpet_red.jpg", W=512, H=1024):
    # woven palace runner, border + field medallions
    u = np.linspace(0, 1, W)[None, :]; v = np.linspace(0, 1, H)[:, None]
    deep = rgb((74, 16, 16)); red = rgb((128, 30, 24)); warm = rgb((158, 52, 32)); gold = rgb((202, 160, 88)); cream = rgb((228, 206, 164)); teal = rgb((28, 68, 66))
    c = np.zeros((H, W, 3)) + red[None, None, :] * 0.9
    # border bands
    def band(d, inner, outer):
        return (np.minimum(d - inner, outer - d) > 0).astype(float)
    mind = np.minimum(np.minimum(u, 1 - u) * W / H, np.minimum(v, 1 - v))  # normalized by height
    b_outer = np.where(mind < 0.075, 1.0, 0.0)
    # field
    field = np.where(mind > 0.115, 1.0, 0.0)
    c = c * (1 - b_outer[..., None]) + deep[None, None, :] * b_outer[..., None]
    # border gold line
    for pos, wd, col in ((0.075, 0.006, gold), (0.115, 0.008, gold), (0.012, 0.006, warm), (0.095, 0.004, teal)):
        line = np.exp(-((mind - pos) / wd) ** 2)
        c = c * (1 - line[..., None]) + col[None, None, :] * line[..., None]
    # border meander: repeating little hooks along top/bottom and sides
    inb = ((mind > 0.035) & (mind < 0.06)).astype(float)
    meander = ((np.sin(2 * math.pi * u * 18 + np.sin(2 * math.pi * v * 30)) > 0.3)).astype(float)
    m = inb * meander
    c = c * (1 - m[..., None] * 0.85) + gold[None, None, :] * m[..., None] * 0.85
    # field: repeated lozenge medallions along v
    fu = (u - 0.5) / 0.30; fv = ((v * 5.0 + 0.5) % 1.0) - 0.5
    d1 = np.abs(fu) * 1.0 + np.abs(fv) * 1.15
    dia = np.where(field > 0, 1.0, 0.0)
    def ring(d, r, w):
        return np.exp(-((d - r) / w) ** 2) * dia
    c = c * (1 - ring(d1, 0.88, 0.045)[..., None]) + gold[None, None, :] * ring(d1, 0.88, 0.045)[..., None]
    c = c * (1 - ring(d1, 0.66, 0.03)[..., None]) + cream[None, None, :] * ring(d1, 0.66, 0.03)[..., None] * 0.85
    c = c * (1 - ring(d1, 0.36, 0.06)[..., None]) + teal[None, None, :] * ring(d1, 0.36, 0.06)[..., None]
    c = c * (1 - (d1 < 0.36)[..., None] * 0.5) + gold[None, None, :] * (d1 < 0.20)[..., None] * 0.65
    # small corner flowers between medallions
    fu2 = ((u * 2.0 + 0.5) % 1.0) - 0.5; fv2 = ((v * 5.0) % 1.0) - 0.5
    d2 = np.sqrt(fu2 ** 2 + fv2 ** 2)
    fl = np.exp(-((d2 - 0.15) / 0.035) ** 2) * dia
    c = c * (1 - fl[..., None] * 0.8) + gold[None, None, :] * fl[..., None] * 0.8
    # pile noise
    pile = fbm((H, W), 80, 160, 2, 31) * 0.12 + fbm((H, W), 4, 8, 3, 41) * 0.08
    wear = smoothstep(0.1, 0.7, fbm((H, W), 3, 6, 3, 43)) * 0.12
    c = c * (1 + pile[..., None]) * (1 - wear[..., None] * 0.5) + warm[None, None, :] * wear[..., None] * 0.5
    return save_jpg(np.clip(c, 0, 1), name, quality=90)


def make_desk_pad(name="desk_green.jpg", W=512, H=384):
    SS = 2; W2, H2 = W * SS, H * SS
    shape = (H2, W2)
    n = fbm(shape, 40, 30, 3, 13); n2 = fbm(shape, 140, 100, 2, 15); n3 = fbm(shape, 3, 3, 3, 19)
    base = np.array([30, 78, 62], dtype=float)
    c = base[None, None, :] * (1 + 0.30 * n[..., None] + 0.08 * n2[..., None] + 0.20 * n3[..., None])
    # worn lighter centre
    yy, xx = np.mgrid[0:H2, 0:W2]; rr = np.sqrt(((xx - W2 / 2) / (W2 / 2)) ** 2 + ((yy - H2 / 2) / (H2 / 2)) ** 2)
    c = c + np.array([20, 22, 10])[None, None, :] * np.clip(1 - rr, 0, 1)[..., None] * 0.35
    im = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8), "RGB").convert("RGBA"); d = ImageDraw.Draw(im, "RGBA")
    gold = (204, 166, 92, 235); goldd = (150, 116, 58, 230); red = (150, 42, 30, 230)
    for inset, wd in ((22, 3), (32, 1)):
        d.rounded_rectangle([inset * SS, inset * SS, W2 - inset * SS, H2 - inset * SS], radius=12 * SS, outline=gold if inset == 22 else goldd, width=wd * SS)
    # corner ruyi scrolls
    for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        ox = (46 * SS) if sx > 0 else (W2 - 46 * SS); oy = (46 * SS) if sy > 0 else (H2 - 46 * SS)
        for k, rad in enumerate((11, 7)):
            rr_ = rad * SS
            d.arc([ox - rr_ + sx * k * 8 * SS, oy - rr_ + sy * k * 8 * SS, ox + rr_ + sx * k * 8 * SS, oy + rr_ + sy * k * 8 * SS], 0, 360, fill=gold, width=SS * 2)
        d.ellipse([ox - 3 * SS, oy - 3 * SS, ox + 3 * SS, oy + 3 * SS], fill=gold)
    # central compass rose (subtle, embossed)
    cx, cy = W2 // 2, H2 // 2
    for k in range(8):
        a = k * math.pi / 4
        rr_ = (34 if k % 2 == 0 else 20) * SS
        tip = (cx + math.sin(a) * rr_, cy - math.cos(a) * rr_)
        l = (cx + math.sin(a + math.pi / 2) * 5 * SS, cy - math.cos(a + math.pi / 2) * 5 * SS)
        r = (cx + math.sin(a - math.pi / 2) * 5 * SS, cy - math.cos(a - math.pi / 2) * 5 * SS)
        d.polygon([(cx, cy), l, tip, r], outline=goldd, fill=(46, 100, 78, 160))
    # gold tooled title in the middle
    d.rounded_rectangle([cx - 86 * SS, cy - 22 * SS, cx + 86 * SS, cy + 22 * SS], radius=6 * SS, fill=(28, 70, 56, 235), outline=goldd, width=2 * SS)
    d.text((cx, cy - 1 * SS), "枫 桥 号", font=font(FONT_KAI, 30 * SS), fill=gold, anchor="mm")
    out = Image.alpha_composite(im, Image.new("RGBA", (W2, H2), (0, 0, 0, 0))).convert("RGB")
    # emboss the tooling slightly (the alpha composite above replaced pixel alpha, keep RGB only)
    out = out.resize((W, H), Image.LANCZOS)
    out.save(os.path.join(OUT, name), quality=92)
    return out


def make_screen_painting(name="plaque_poem.png"):
    return make_plaque(name, "夜半钟声到客船", W=960, H=230, seal="枫桥", sub="A LEAFY BOAT RETURNS · FENGQIAO", font_size=100, bg=(18, 34, 36), red_seal=True, sub_font=18)


def contact_sheet():
    names = ["wood_teak.jpg", "wood_walnut.jpg", "wood_mahogany.jpg", "wood_lacquer.jpg", "wood_floor.jpg",
             "fabric_cream.jpg", "brocade_gold.jpg", "carpet_red.jpg", "desk_green.jpg", "lantern_silk.png",
             "compass_face.png", "telegraph_face.png", "clock_face.png", "gauge_face.png", "hub_badge.png",
             "plaque_fengqiao.png", "plaque_poem.png", "chart.png", "log_cover.jpg", "maker_plate.png"]
    cols = 4; cell = 300
    rows = (len(names) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell, rows * cell), (24, 24, 28))
    for i, n in enumerate(names):
        p = os.path.join(OUT, n)
        if not os.path.exists(p):
            continue
        im = Image.open(p).convert("RGB"); im.thumbnail((cell - 12, cell - 30), Image.LANCZOS)
        x = (i % cols) * cell + (cell - im.width) // 2; y = (i // cols) * cell + 6
        sheet.paste(im, (x, y))
        dd = ImageDraw.Draw(sheet); dd.text(((i % cols) * cell + 8, (i // cols) * cell + cell - 20), n, fill=(220, 210, 190))
    sheet.save(os.path.join(OUT, "_contact_sheet.jpg"), quality=88)


def main():
    print("generating wood ...")
    make_wood("wood_teak.jpg", (92, 52, 24), (150, 96, 48), (200, 142, 80), rings=9, seed=101, contrast=1.08)
    make_wood("wood_walnut.jpg", (64, 32, 18), (116, 66, 36), (170, 108, 62), rings=10, seed=202, contrast=1.08)
    make_wood("wood_mahogany.jpg", (66, 22, 12), (128, 46, 22), (186, 90, 44), rings=8, seed=303, contrast=1.10)
    make_wood("wood_lacquer.jpg", (84, 16, 10), (148, 32, 22), (198, 64, 34), rings=7, seed=404, contrast=1.06)
    make_wood("wood_floor.jpg", (44, 24, 14), (86, 48, 28), (132, 78, 42), rings=13, seed=505, contrast=1.10)
    print("generating fabrics ...")
    make_fabric("fabric_cream.jpg", (206, 190, 160), seed=11, weave=96, contrast=0.065)
    make_brocade("brocade_gold.jpg", size=512, seed=3)
    make_carpet("carpet_red.jpg")
    make_desk_pad("desk_green.jpg")
    print("generating lantern ...")
    make_lantern_silk("lantern_silk.png")
    print("generating dials ...")
    make_compass_face()
    make_telegraph_face()
    make_clock_face()
    make_gauge_face("gauge_face.png", title="炉 压", unit="kg/cm²", vmax=2.0, value=1.12, major=0.5, red_from=1.6)
    make_gauge_face("gauge_oil.png", title="滑 油", unit="kg/cm²", vmax=1.0, value=0.42, major=0.25, red_from=0.8, accent=(204, 120, 48))
    make_hub_badge()
    make_maker_plate()
    print("generating paper / plaques ...")
    make_plaque("plaque_fengqiao.png", "枫桥号", W=768, H=256, seal="漕运", sub="FENGQIAO · CANAL FREIGHTER · JIANGNAN", font_size=150)
    make_screen_painting()
    make_chart()
    make_log_cover()
    contact_sheet()
    print("textures done ->", OUT)


if __name__ == "__main__":
    main()
