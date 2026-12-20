# -*- coding: utf-8 -*-
"""SHANHAI cab interior textures: UI screens, badges, mirror, leather / metal / fabric PBR maps.
Run with the workspace Python (Pillow + numpy):
  python tools/blender/truck-interior/make_textures.py
Outputs -> tools/blender/truck-interior/tex/*.png
"""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "tex")
os.makedirs(OUT, exist_ok=True)
FONTS = r"C:\Windows\Fonts"
F_BOLD = os.path.join(FONTS, "segoeuib.ttf")
F_SEMI = os.path.join(FONTS, "segoeuisl.ttf") if os.path.exists(os.path.join(FONTS, "segoeuisl.ttf")) else F_BOLD
F_REG = os.path.join(FONTS, "segoeui.ttf")
F_DIGIT = os.path.join(FONTS, "bahnschrift.ttf")
F_ARIALB = os.path.join(FONTS, "arialbd.ttf")
F_IMPACT = os.path.join(FONTS, "impact.ttf")
F_CN = os.path.join(FONTS, "msyhbd.ttc")
F_CN_REG = os.path.join(FONTS, "msyh.ttc")

INK = (7, 12, 20)
NAVY = (15, 34, 55)
CREAM = (246, 235, 214)
AMBER = (255, 160, 64)
ORANGE = (255, 122, 36)
CYAN = (126, 208, 236)
MUTED = (134, 157, 181)
GREEN = (112, 224, 156)
RED = (255, 92, 72)


def font(path, size, weight=None):
    f = ImageFont.truetype(path, size)
    if weight is not None:
        try:
            f.set_variation_by_name(weight)
        except Exception:
            pass
    return f


def lerp(a, b, t):
    return a + (b - a) * t


def mix(c1, c2, t):
    return tuple(int(round(lerp(c1[i], c2[i], t))) for i in range(3))


def vgrad(w, h, top, bot):
    im = Image.new("RGB", (w, h), top)
    d = ImageDraw.Draw(im)
    for y in range(h):
        d.line([(0, y), (w, y)], fill=mix(top, bot, y / max(1, h - 1)))
    return im


def vgrad_rgba(w, h, top, bot):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    for y in range(h):
        c = mix(top, bot, y / max(1, h - 1))
        for x in range(w):
            px[x, y] = (c[0], c[1], c[2], 255)
    return im


def rr(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


def text(d, xy, s, f=None, fill=None, anchor="la", spacing=4, font=None):
    if f is None:
        f = font
    if spacing == 0:
        d.text(xy, s, font=f, fill=fill, anchor=anchor)
        return
    # manual letter spacing
    x, y = xy
    total = sum(d.textlength(ch, font=f) + spacing for ch in s) - spacing
    if anchor[0] == "m":
        x -= total / 2
    elif anchor[0] == "r":
        x -= total
    for ch in s:
        d.text((x, y), ch, font=f, fill=fill, anchor="l" + anchor[1])
        x += d.textlength(ch, font=f) + spacing


def glow(im, draw_fn, blur=10, alpha=0.85, passes=2):
    """draw glowing elements on an overlay and composite."""
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(layer))
    if im.mode != "RGBA":
        base = im.convert("RGBA")
    else:
        base = im
    for _ in range(passes):
        g = layer.filter(ImageFilter.GaussianBlur(blur))
        base = Image.alpha_composite(base, _alpha_mul(g, alpha))
    base = Image.alpha_composite(base, layer)
    return base.convert("RGB")


def _alpha_mul(img, k):
    r, g, b, a = img.split()
    a = a.point(lambda v: int(v * k))
    return Image.merge("RGBA", (r, g, b, a))


# --------------------------------------------------------------------------- shared noise
def periodic_noise(n, cells, rng):
    g = rng.random((cells, cells))
    xs = np.linspace(0, cells, n, endpoint=False)
    i0 = np.floor(xs).astype(int) % cells
    i1 = (i0 + 1) % cells
    f = xs - np.floor(xs)
    f = f * f * (3 - 2 * f)
    rows = g[i0] * (1 - f[:, None]) + g[i1] * f[:, None]
    out = rows[:, i0] * (1 - f[None, :]) + rows[:, i1] * f[None, :]
    return out


def fbm(n, cells_list, weights, seed):
    rng = np.random.default_rng(seed)
    out = np.zeros((n, n), dtype=np.float32)
    for c, w in zip(cells_list, weights):
        out += w * periodic_noise(n, c, rng).astype(np.float32)
    out /= sum(weights)
    return out


def height_to_normal(h, strength=1.0):
    dx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * 0.5
    dy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * 0.5
    nx = -dx * strength
    ny = -dy * strength
    nz = np.ones_like(h)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    n = np.stack([nx / ln, ny / ln, nz / ln], axis=-1)
    # OpenGL (Y+) tangent-space normal map, glTF convention
    rgb = np.clip((n * 0.5 + 0.5) * 255.0, 0, 255).astype(np.uint8)
    return rgb, n


def save_normal(rgb, name):
    Image.fromarray(rgb, "RGB").save(os.path.join(OUT, name), optimize=True)


# --------------------------------------------------------------------------- PBR tile textures
def make_leather_normal():
    n = 512
    # pores: fine cellular bumps + leather creases
    rng = np.random.default_rng(7)
    a = periodic_noise(n, 96, rng)
    b = periodic_noise(n, 48, rng)
    c = periodic_noise(n, 192, rng)
    h = 0.34 * a + 0.38 * b + 0.28 * c
    # crease valleys via ridged noise
    ridge = 1.0 - np.abs(periodic_noise(n, 28, np.random.default_rng(21)) * 2 - 1)
    h = h - 0.30 * ridge ** 6
    h = (h - h.min()) / (h.max() - h.min())
    rgb, _ = height_to_normal(h, strength=5.5)
    save_normal(rgb, "leather_normal.png")


def make_brushed_normal():
    n = 256
    rng = np.random.default_rng(33)
    rows = rng.random(n)
    # long horizontal streaks
    streak = np.tile(rows[:, None], (1, n))
    streak = (streak + 0.45 * periodic_noise(n, 64, rng)) / 1.45
    fine = periodic_noise(n, 128, rng)
    h = 0.72 * streak + 0.28 * fine
    rgb, _ = height_to_normal(h, strength=3.0)
    save_normal(rgb, "brushed_normal.png")


def make_fabric_normal():
    n = 256
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    k = 2 * math.pi / 8.0
    weave = 0.5 + 0.25 * np.sin(xx * k) * np.cos(yy * k) + 0.25 * np.sin(xx * k * 0.5 + 1.3) * np.sin(yy * k * 0.5)
    h = 0.8 * weave + 0.2 * fbm(n, [32, 16], [1, 1], 5)
    rgb, _ = height_to_normal(h, strength=4.0)
    save_normal(rgb, "fabric_normal.png")


def tile_albedo(name, base, contrast=0.10, kind="leather", size=256, seed=1):
    n = size
    if kind == "leather":
        n1 = fbm(n, [8, 16, 48, 96], [1.0, 0.8, 0.6, 0.35], seed)
        m = 0.5 + (n1 - 0.5) * 2.0 * contrast
    elif kind == "fabric":
        yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
        w = 0.5 + 0.5 * np.sin(xx * 2 * math.pi / 6.0) * np.cos(yy * 2 * math.pi / 6.0)
        m = 0.5 + (w - 0.5) * contrast * 1.2 + (fbm(n, [16, 32], [1, 1], seed) - 0.5) * contrast
    elif kind == "brushed":
        rng = np.random.default_rng(seed)
        rows = rng.random(n)
        streak = np.tile(rows[:, None], (1, n)) * 0.7 + periodic_noise(n, 128, rng) * 0.3
        m = 0.5 + (streak - 0.5) * contrast * 2.2
    elif kind == "carpet":
        nz = fbm(n, [32, 64, 128], [0.5, 0.8, 1.0], seed)
        m = 0.5 + (nz - 0.5) * contrast * 2.4
    else:
        m = np.full((n, n), 0.5, dtype=np.float32)
    arr = np.zeros((n, n, 3), dtype=np.float32)
    for i in range(3):
        arr[:, :, i] = np.clip(base[i] * (1.0 + (m - 0.5) * 2.0), 0, 255)
    Image.fromarray(arr.astype(np.uint8), "RGB").save(os.path.join(OUT, name), optimize=True)


# --------------------------------------------------------------------------- UI helpers
def mini_mountain(d, x, y, w, h, col):
    """SHANHAI emblem: sun + twin peaks + waves."""
    d.ellipse([x + w * 0.2, y, x + w * 0.8, y + h * 0.6], fill=col)
    d.polygon([(x, y + h * 0.82), (x + w * 0.32, y + h * 0.30), (x + w * 0.58, y + h * 0.82)], fill=col)
    d.polygon([(x + w * 0.36, y + h * 0.82), (x + w * 0.68, y + h * 0.40), (x + w, y + h * 0.82)], fill=col)
    # cut-out wave band
    for k in range(2):
        yy = y + h * (0.84 + 0.09 * k)
        d.arc([x + w * 0.05 + 0.1 * w * k, yy, x + w * 0.55, yy + h * 0.16], 200, 340, fill=INK, width=max(2, int(h * 0.05)))


# --------------------------------------------------------------------------- 1. cluster
def make_cluster():
    W, H = 1024, 400
    im = vgrad(W, H, (8, 15, 25), (4, 8, 14)).convert("RGBA")
    # ambient tints
    tint = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(tint)
    td.ellipse([-160, 40, 470, 430], fill=(255, 140, 50, 26))
    td.ellipse([620, -80, 1180, 280], fill=(60, 140, 210, 24))
    tint = tint.filter(ImageFilter.GaussianBlur(70))
    im = Image.alpha_composite(im, tint)

    # top status strip
    d = ImageDraw.Draw(im)
    mini_mountain(d, 26, 16, 30, 26, ORANGE)
    text(d, (66, 15), "SHANHAI", font(F_BOLD, 23), CREAM, spacing=3)
    text(d, (198, 20), "PILOT", font(F_BOLD, 17), AMBER, spacing=3)
    # lane icon
    d.line([(470, 16), (462, 40)], fill=GREEN, width=3)
    d.line([(494, 16), (502, 40)], fill=GREEN, width=3)
    rr(d, [476, 22, 488, 36], 4, fill=GREEN)
    text(d, (514, 17), "车道保持", font(F_CN, 19), MUTED)
    d.ellipse([612, 21, 622, 31], fill=AMBER)
    text(d, (630, 17), "自动大灯", font(F_CN, 19), MUTED)
    text(d, (858, 10), "17:42", font(F_BOLD, 30), CREAM, anchor="ra")
    text(d, (1000, 16), "18°C", font(F_SEMI, 23), MUTED, anchor="ra")
    # separator
    for x in range(24, 1000):
        a = int(200 * (1 - abs(x - 512) / 512.0) ** 0.6)
        d.point((x, 54), fill=(255, 150, 70, a))

    # rpm strip
    rr(d, [356, 62, 998, 70], 4, fill=(24, 38, 54, 255))
    rr(d, [356, 62, 356 + int(642 * 0.17), 70], 4, fill=AMBER)
    for i in range(0, 9):
        x = 356 + i * 80
        d.line([(x, 74), (x, 79)], fill=MUTED, width=2)
    text(d, (356, 82), "0", font(F_REG, 15), MUTED)
    text(d, (998, 82), "×1000 rpm", font(F_REG, 15), MUTED, anchor="ra")

    # ---- speed cluster
    # glow layer for 33
    def gl_speed(dd):
        dd.text((44, 110), "33", font=font(F_DIGIT, 230, "Bold"), fill=(255, 150, 70, 120))
    im = glow(im, gl_speed, blur=16, alpha=0.8)
    d = ImageDraw.Draw(im)
    text(d, (42, 88), "车速", font(F_CN, 22), MUTED)
    text(d, (42, 108), "33", f=font(F_DIGIT, 228, "Bold"), fill=CREAM)
    text(d, (276, 246), "km/h", font(F_BOLD, 40), MUTED)
    rr(d, [42, 338, 290, 348], 5, fill=(28, 42, 58, 255))
    rr(d, [42, 338, 192, 348], 5, fill=ORANGE)

    # divider
    d.line([(318, 96), (318, 372)], fill=(40, 58, 78), width=2)
    d.line([(326, 96), (326, 372)], fill=(40, 58, 78), width=2)

    # ---- gear
    text(d, (352, 88), "挡位", font(F_CN, 22), MUTED)
    rr(d, [346, 120, 506, 252], 22, fill=(44, 28, 18), outline=(255, 132, 46, 255), width=4)
    text(d, (426, 128), "D4", f=font(F_DIGIT, 104, "Bold"), fill=ORANGE, anchor="ma")
    rr(d, [366, 266, 486, 304], 19, fill=(26, 52, 44), outline=(92, 200, 140, 255), width=2)
    text(d, (426, 273), "经济 ECO", font(F_CN, 21), GREEN, anchor="ma")
    text(d, (352, 316), "6×4 牵引", font(F_CN_REG, 21), MUTED)

    # ---- right side
    text(d, (560, 96), "续航", font(F_CN, 22), MUTED)
    text(d, (556, 118), "618", f=font(F_DIGIT, 86, "Bold"), fill=CREAM)
    text(d, (718, 168), "km", font(F_BOLD, 34), MUTED)
    # fuel gauge
    text(d, (820, 96), "油量", font(F_CN, 22), MUTED)
    rr(d, [820, 130, 990, 146], 8, fill=(26, 40, 56, 255))
    rr(d, [822, 132, 822 + int(166 * 0.72), 144], 6, fill=AMBER)
    text(d, (990, 152), "72%", font(F_BOLD, 24), CREAM, anchor="ra")
    # water temp
    text(d, (820, 196), "水温", font(F_CN, 22), MUTED)
    rr(d, [820, 230, 990, 244], 7, fill=(26, 40, 56, 255))
    rr(d, [822, 232, 822 + int(166 * 0.58), 242], 5, fill=CYAN)
    text(d, (990, 250), "82°C", font(F_BOLD, 24), CREAM, anchor="ra")
    # adblue
    text(d, (560, 230), "尿素", font(F_CN, 22), MUTED)
    rr(d, [560, 262, 700, 274], 6, fill=(26, 40, 56, 255))
    rr(d, [562, 264, 562 + int(136 * 0.86), 272], 4, fill=(120, 186, 236))
    text(d, (710, 256), "86%", font(F_BOLD, 24), CREAM)
    # bottom line
    d.line([(346, 356), (990, 356)], fill=(34, 50, 68), width=2)
    text(d, (348, 364), "ODO  128,436 km", font(F_BOLD, 22), MUTED, spacing=1)
    text(d, (990, 364), "平均油耗 31.6 L/100km", font(F_CN, 20), MUTED, anchor="ra")

    im.convert("RGB").save(os.path.join(OUT, "cluster_ui.png"), optimize=True)


# --------------------------------------------------------------------------- 2. centre display
def make_center():
    W, H = 1024, 640
    im = vgrad(W, H, (8, 17, 29), (5, 10, 18)).convert("RGBA")
    d = ImageDraw.Draw(im)

    # ---- top bar
    mini_mountain(d, 22, 12, 32, 28, ORANGE)
    text(d, (64, 11), "SHANHAI", font(F_BOLD, 25), CREAM, spacing=3)
    text(d, (212, 16), "OS", font(F_BOLD, 18), AMBER, spacing=2)
    text(d, (512, 10), "17:42", font(F_BOLD, 30), CREAM, anchor="ma")
    text(d, (888, 10), "18°C 晴", font(F_CN, 23), CREAM, anchor="ma")
    # signal bars
    for i in range(4):
        d.rectangle([956 + i * 8, 34 - (8 + i * 5), 960 + i * 8, 36], fill=(CREAM if i < 3 else MUTED))
    text(d, (996, 18), "5G", font(F_BOLD, 19), MUTED, anchor="ra")
    d.line([(20, 52), (1004, 52)], fill=(30, 46, 66), width=2)

    # ---- map panel
    MX0, MY0, MX1, MY1 = 18, 64, 660, 566
    map_im = vgrad(MX1 - MX0, MY1 - MY0, (12, 31, 50), (7, 20, 34)).convert("RGBA")
    md = ImageDraw.Draw(map_im)
    rng = random.Random(11)
    # land tint patches
    for _ in range(16):
        cx, cy = rng.randint(0, 640), rng.randint(0, 500)
        r = rng.randint(50, 140)
        md.ellipse([cx - r, cy - r * 0.6, cx + r, cy + r * 0.6], fill=(18, 42, 62, 70))
    # sea on the right / bottom-right
    sea = [(486, 502), (520, 440), (560, 380), (610, 330), (640, 270), (640, 502)]
    md.polygon(sea, fill=(14, 58, 82, 255))
    md.line([(486, 502), (520, 440), (560, 380), (610, 330), (640, 270)], fill=(48, 128, 156, 255), width=4)
    md.arc([560, 420, 720, 560], 180, 300, fill=(90, 170, 190, 80), width=3)
    # secondary roads
    def road(pts, col, w):
        for a, b in zip(pts[:-1], pts[1:]):
            md.line([a, b], fill=col, width=w, joint="curve")
    road([(0, 320), (120, 300), (230, 330), (330, 300), (430, 350), (520, 330)], (34, 62, 88), 10)
    road([(60, 520), (130, 420), (220, 380), (330, 300)], (34, 62, 88), 8)
    road([(330, 300), (380, 220), (480, 190), (560, 150), (660, 140)], (36, 66, 92), 10)
    road([(380, 520), (400, 420), (430, 350)], (32, 58, 82), 8)
    road([(220, 80), (260, 180), (330, 300)], (32, 58, 82), 8)
    # route (amber) with glow
    route = [(132, 494), (168, 436), (230, 386), (300, 350), (342, 300), (368, 230), (430, 196), (530, 160), (632, 148)]
    glow_layer = Image.new("RGBA", map_im.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow_layer)
    gd.line(route, fill=(255, 130, 40, 230), width=18, joint="curve")
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(9))
    map_im = Image.alpha_composite(map_im, glow_layer)
    md = ImageDraw.Draw(map_im)
    md.line(route, fill=(255, 138, 48), width=9, joint="curve")
    md.line(route, fill=(255, 220, 170), width=3, joint="curve")
    # start / position marker
    px_, py_ = 300, 350
    md.ellipse([px_ - 22, py_ - 22, px_ + 22, py_ + 22], fill=(255, 138, 48, 60))
    md.ellipse([px_ - 10, py_ - 10, px_ + 10, py_ + 10], fill=(255, 250, 240), outline=ORANGE, width=4)
    # arrows / chevron showing heading
    md.polygon([(px_, py_ - 26), (px_ - 13, py_ + 12), (px_, py_ + 4), (px_ + 13, py_ + 12)], fill=ORANGE)
    # destination pin
    md.ellipse([628, 132, 652, 156], fill=ORANGE)
    md.ellipse([635, 139, 645, 149], fill=INK)
    md.polygon([(640, 162), (630, 148), (650, 148)], fill=ORANGE)
    # sea label + terrain glyphs
    md.text((560, 438), "胶 州 湾", font=font(F_CN, 22), fill=(96, 152, 176, 255))
    # mini mountain glyphs
    for mx, my, s in [(80, 120, 1.0), (120, 100, 0.7), (480, 90, 0.8)]:
        md.polygon([(mx, my + 26 * s), (mx + 16 * s, my), (mx + 32 * s, my + 26 * s)], outline=(70, 106, 134), fill=(22, 52, 74))
    # road labels
    rr(md, [386, 278, 540, 316], 12, fill=(8, 20, 34, 235), outline=(50, 86, 112), width=2)
    md.text((398, 283), "G15 沈海高速", font=font(F_CN, 21), fill=CREAM)
    rr(md, [64, 388, 182, 424], 12, fill=(8, 20, 34, 235), outline=(50, 86, 112), width=2)
    md.text((76, 392), "山海大道", font=font(F_CN, 21), fill=CREAM)
    # map overlay: destination card
    rr(md, [18, 16, 624, 74], 16, fill=(7, 16, 28, 238), outline=(54, 84, 108), width=2)
    md.ellipse([36, 36, 52, 52], fill=ORANGE)
    md.text((64, 28), "青岛 → 烟台", font=font(F_CN, 27), fill=CREAM)
    md.text((232, 33), "全程 218 km · 19:05 到达", font=font(F_CN, 22), fill=MUTED)
    md.text((604, 30), "88%", font=font(F_BOLD, 26), fill=AMBER, anchor="ra")
    # speed chip bottom-left of map
    rr(md, [18, 434, 202, 494], 16, fill=(7, 16, 28, 238), outline=(54, 84, 108), width=2)
    md.text((32, 440), "33", font=font(F_DIGIT, 46, "Bold"), fill=CREAM)
    md.text((90, 456), "km/h", font=font(F_BOLD, 21), fill=MUTED)
    md.text((144, 440), "D4", font=font(F_DIGIT, 44, "Bold"), fill=ORANGE)
    # scale bar bottom right of map
    md.line([(500, 486), (572, 486)], fill=CREAM, width=3)
    md.line([(500, 480), (500, 492)], fill=CREAM, width=3)
    md.line([(572, 480), (572, 492)], fill=CREAM, width=3)
    md.text((580, 474), "2 km", font=font(F_BOLD, 18), fill=MUTED)
    md.text((636, 470), "N", font=F_BOLD(22) if False else font(F_BOLD, 22), fill=CREAM, anchor="ra")
    md.polygon([(628, 464), (622, 490), (628, 483), (634, 490)], fill=ORANGE)

    mask = Image.new("L", map_im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, map_im.size[0] - 1, map_im.size[1] - 1], 24, fill=255)
    im.paste(map_im, (MX0, MY0), mask)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([MX0, MY0, MX1, MY1], 24, outline=(48, 82, 108), width=2)

    # ---- right cards
    RX0, RX1 = 678, 1004

    def card(y0, y1):
        rr(d, [RX0, y0, RX1, y1], 20, fill=(13, 26, 42, 255), outline=(36, 58, 82), width=2)

    # card A: vehicle state
    card(64, 240)
    text(d, (RX0 + 20, 78), "车辆状态", f=font(F_CN, 26), fill=CREAM)
    d.ellipse([RX1 - 36, 89, RX1 - 24, 101], fill=GREEN)
    # truck silhouette (compact, fits left half)
    ox, oy, sc = RX0 + 14, 152, 0.68
    def R(x0, y0, x1, y1):
        return [ox + x0 * sc, oy + y0 * sc, ox + x1 * sc, oy + y1 * sc]
    d.rounded_rectangle(R(0, -42, 58, 20), 8, fill=(34, 64, 96), outline=(120, 170, 215), width=3)
    d.polygon([(ox + 60 * sc, oy - 8 * sc), (ox + 82 * sc, oy - 8 * sc), (ox + 92 * sc, oy + 4 * sc), (ox + 92 * sc, oy + 20 * sc), (ox + 58 * sc, oy + 20 * sc)], fill=(34, 64, 96), outline=(120, 170, 215))
    d.rounded_rectangle(R(20, -28, 46, -4), 4, fill=(120, 170, 215))
    d.rounded_rectangle(R(96, -36, 172, 16), 7, fill=(28, 54, 82), outline=(120, 170, 215), width=3)
    d.rectangle(R(104, -30, 164, 0), fill=ORANGE)
    for wx in (22, 66, 128, 156):
        d.ellipse([ox + (wx - 11) * sc, oy + (12 - 11) * sc, ox + (wx + 11) * sc, oy + (12 + 11) * sc], fill=(8, 14, 22), outline=(150, 170, 190), width=3)
        d.ellipse([ox + (wx - 4) * sc, oy + (12 - 4) * sc, ox + (wx + 4) * sc, oy + (12 + 4) * sc], fill=(150, 170, 190))
    text(d, (ox + 10, oy + 36), "6×4 牵引车", f=font(F_CN, 17), fill=MUTED)
    # stats right
    sx = RX0 + 164
    text(d, (sx, 136), "载重", f=font(F_CN, 19), fill=MUTED)
    text(d, (sx + 54, 130), "18.6 t", f=font(F_BOLD, 29), fill=CREAM)
    text(d, (sx, 178), "胎压", f=font(F_CN, 19), fill=MUTED)
    text(d, (sx + 54, 175), "正常", f=font(F_CN, 25), fill=GREEN)
    text(d, (sx, 214), "尿素", f=font(F_CN, 19), fill=MUTED)
    text(d, (sx + 54, 211), "86%", f=font(F_BOLD, 24), fill=CREAM)
    text(d, (RX0 + 22, 214), "机油 OK", f=font(F_CN, 18), fill=MUTED)


    # card B: radio
    card(252, 422)
    text(d, (RX0 + 20, 266), "山海电台", font(F_CN, 26), CREAM)
    text(d, (RX1 - 20, 264), "FM 98.6", font(F_BOLD, 24), AMBER, anchor="ra")
    bars = 34
    rng = random.Random(5)
    for i in range(bars):
        hgt = 12 + int(30 * abs(math.sin(i * 0.55)) * (0.55 + 0.45 * rng.random()))
        bx = RX0 + 26 + i * 8.3
        col = mix(ORANGE, AMBER, i / bars) if i < 24 else (58, 82, 106)
        d.rounded_rectangle([bx, 338 - hgt, bx + 4, 338], 2, fill=col)
    text(d, (RX0 + 22, 352), "向海而行", font(F_CN, 26), CREAM)
    text(d, (RX0 + 140, 356), "— 山海乐队", font(F_CN, 21), MUTED)
    # progress
    rr(d, [RX0 + 22, 398, RX1 - 22, 403], 2, fill=(34, 54, 76))
    rr(d, [RX0 + 22, 398, RX0 + 190, 403], 2, fill=ORANGE)
    d.ellipse([RX0 + 184, 394, RX0 + 196, 406], fill=CREAM)

    # card C: pilot
    card(434, 566)
    text(d, (RX0 + 20, 448), "SHANHAI PILOT", f=font(F_BOLD, 20), fill=ORANGE, spacing=3)
    text(d, (RX0 + 20, 476), "智能领航已开启", font(F_CN, 28), CREAM)
    for i, (label, on) in enumerate([("车道保持", True), ("自适应巡航", True)]):
        x0 = RX0 + 20 + i * 142
        rr(d, [x0, 520, x0 + 132, 552], 16, fill=(18, 40, 56), outline=(46, 84, 100), width=2)
        d.ellipse([x0 + 12, 530, x0 + 24, 542], fill=GREEN)
        text(d, (x0 + 32, 522), label, font(F_CN, 19), CREAM)

    # ---- bottom dock
    dock = [("导航", True), ("音乐", False), ("电话", False), ("车辆", False), ("设置", False)]
    x = 18
    widths = [126, 112, 112, 112, 112]
    for (label, active), w in zip(dock, widths):
        if active:
            rr(d, [x, 582, x + w, 628], 16, fill=(255, 126, 40, 255))
            text(d, (x + w / 2, 592), label, font(F_CN, 24), (20, 14, 8), anchor="ma")
        else:
            rr(d, [x, 582, x + w, 628], 16, fill=(14, 28, 44, 255), outline=(34, 56, 78), width=2)
            text(d, (x + w / 2, 592), label, font(F_CN, 24), MUTED, anchor="ma")
        x += w + 10

    im.convert("RGB").save(os.path.join(OUT, "center_ui.png"), optimize=True)


F_BOLD = F_BOLD  # keep name


# --------------------------------------------------------------------------- 3. climate strip
def make_climate():
    W, H = 768, 112
    im = vgrad(W, H, (10, 15, 23), (4, 8, 13)).convert("RGBA")
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 2], fill=(54, 68, 84))
    # left temp (shifted right so the knob bezel never hides the digits from the driver's eye)
    text(d, (52, 16), "主驾", font(F_CN, 21), MUTED)
    text(d, (50, 46), "22.5", f=font(F_DIGIT, 52, "Bold"), fill=CREAM)
    d.ellipse([186, 56, 198, 68], outline=CREAM, width=3)
    d.rectangle([86, 96, 204, 100], fill=(38, 52, 68))
    d.rectangle([86, 96, 152, 100], fill=(96, 168, 222))
    # divider
    d.line([(214, 18), (214, 94)], fill=(36, 50, 66), width=2)
    # centre: fan + AUTO + A/C
    fx, fy = 240, 42
    d.ellipse([fx, fy, fx + 44, fy + 44], outline=AMBER, width=4)
    for k in range(3):
        a = -math.pi / 2 + k * 2 * math.pi / 3
        d.ellipse([fx + 22 + 11 * math.cos(a) - 8, fy + 22 + 11 * math.sin(a) - 8, fx + 22 + 11 * math.cos(a) + 8, fy + 22 + 11 * math.sin(a) + 8], fill=AMBER)
    d.ellipse([fx + 18, fy + 18, fx + 26, fy + 26], fill=(10, 15, 23))
    for k in range(4):
        d.rounded_rectangle([304 + k * 11, 76 - k * 10, 309 + k * 11, 76], 2, fill=(AMBER if k < 3 else (46, 62, 80)))
    text(d, (360, 22), "AUTO", f=font(F_BOLD, 36), fill=CREAM, spacing=2)
    text(d, (362, 68), "A/C  ·  内循环", font(F_CN, 20), MUTED)
    d.ellipse([534, 30, 548, 44], outline=CYAN, width=3)
    d.arc([538, 34, 556, 50], 0, 250, fill=CYAN, width=3)
    # divider
    d.line([(582, 18), (582, 94)], fill=(36, 50, 66), width=2)
    # right temp
    text(d, (746, 16), "副驾", font(F_CN, 21), MUTED, anchor="ra")
    text(d, (746, 44), "22.5", f=font(F_DIGIT, 56, "Bold"), fill=CREAM, anchor="ra")
    d.ellipse([604, 52, 616, 64], outline=CREAM, width=3)
    d.rectangle([642, 96, 716, 100], fill=(38, 52, 68))
    d.rectangle([642, 96, 680, 100], fill=(96, 168, 222))
    im.convert("RGB").save(os.path.join(OUT, "climate_ui.png"), optimize=True)


# --------------------------------------------------------------------------- 4. switch icons atlas
def make_switches():
    TS = 128
    N = 8
    W, H = TS * N, 160
    im = Image.new("RGB", (W, H), (15, 20, 28))
    cream = (238, 230, 214)
    amber = AMBER
    sw = 8

    def arrow(d, p0, p1, col, w=sw, head=14):
        d.line([p0, p1], fill=col, width=w)
        ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
        for s_ in (-1, 1):
            a2 = ang + math.pi + s_ * 0.62
            d.line([p1, (p1[0] + head * math.cos(a2), p1[1] + head * math.sin(a2))], fill=col, width=w)

    def ic0(d):
        d.polygon([(64, 30), (106, 104), (22, 104)], outline=amber)
        d.line([(64, 52), (62, 82)], fill=amber, width=9)
        d.ellipse([57, 88, 69, 100], fill=amber)

    def ic1(d):
        d.polygon([(28, 98), (42, 38), (86, 38), (100, 98)], outline=cream)
        for k in range(3):
            x = 46 + k * 16
            d.arc([x - 8, 50, x + 8, 74], 290, 110, fill=amber, width=7)
            d.arc([x - 8, 68, x + 8, 92], 290, 110, fill=amber, width=7)

    def ic2(d):
        d.line([(28, 104), (48, 36)], fill=cream, width=7)
        d.line([(100, 104), (80, 36)], fill=cream, width=7)
        d.rounded_rectangle([55, 62, 73, 94], 5, fill=amber)
        d.line([(64, 40), (56, 58)], fill=amber, width=7)
        d.line([(64, 40), (72, 58)], fill=amber, width=7)

    def ic3(d):
        d.polygon([(20, 102), (108, 102), (108, 78), (62, 78)], fill=cream)
        d.polygon([(58, 102), (86, 64), (108, 64), (108, 84)], fill=(196, 190, 178))
        arrow(d, (90, 30), (90, 70), amber, 8, 14)

    def ic4(d):
        d.ellipse([28, 32, 100, 104], outline=amber, width=8)
        d.line([(52, 86), (52, 52), (78, 52), (78, 70), (52, 70)], fill=amber, width=8)

    def ic5(d):
        d.polygon([(30, 68), (50, 68), (74, 44), (74, 108), (50, 84), (30, 84)], fill=cream)
        d.arc([66, 44, 104, 108], 300, 60, fill=amber, width=8)
        d.arc([74, 30, 118, 122], 300, 60, fill=amber, width=7)

    def ic6(d):
        d.rounded_rectangle([38, 34, 90, 106], 17, outline=cream, width=8)
        d.line([(54, 88), (74, 88)], fill=amber, width=7)
        d.pieslice([48, 46, 80, 80], 130, 300, fill=amber)

    def ic7(d):
        d.rounded_rectangle([51, 30, 77, 82], 13, fill=cream)
        d.arc([39, 52, 89, 102], 0, 180, fill=cream, width=8)
        d.line([(64, 98), (64, 110)], fill=cream, width=8)
        d.line([(46, 110), (82, 110)], fill=cream, width=8)

    for i, fn in enumerate([ic0, ic1, ic2, ic3, ic4, ic5, ic6, ic7]):
        x0 = i * TS
        g = vgrad(TS, H, (28, 36, 48), (12, 16, 23))
        im.paste(g, (x0, 0))
        td = ImageDraw.Draw(im)
        td.rectangle([x0, 0, x0 + TS - 1, 2], fill=(52, 64, 80))
        td.rectangle([x0, 0, x0 + 2, H - 1], fill=(18, 24, 33))
        td.rectangle([x0 + TS - 3, 0, x0 + TS - 1, H - 1], fill=(18, 24, 33))
        tile = Image.new("RGBA", (TS, H), (0, 0, 0, 0))
        fn(ImageDraw.Draw(tile))
        im.paste(tile, (x0, 0), tile)
        td = ImageDraw.Draw(im)
        td.line([(x0 + 6, 122), (x0 + TS - 6, 122)], fill=(42, 52, 66), width=2)
        on = i in (0, 2, 4)
        td.ellipse([x0 + 58, 132, x0 + 70, 144], fill=(amber if on else (48, 56, 68)))
    im.save(os.path.join(OUT, "switches_ui.png"), optimize=True)


# --------------------------------------------------------------------------- 5. steering wheel icons
def make_wheel_icons():
    TS = 64
    N = 8
    im = Image.new("RGB", (TS * N, TS), (13, 17, 23))
    d = ImageDraw.Draw(im)
    cream = (236, 228, 212)
    amber = (255, 158, 62)

    def ic(i, fn):
        x = i * TS
        fn(x)

    # 0 cruise (speedo)
    def f0(x):
        d.arc([x + 12, 14, x + 52, 54], 150, 30, fill=cream, width=5)
        d.line([(x + 32, 34), (x + 44, 22)], fill=amber, width=5)
        d.ellipse([x + 28, 30, x + 36, 38], fill=amber)
    # 1 set -
    def f1(x):
        d.arc([x + 12, 14, x + 52, 54], 150, 30, fill=cream, width=5)
        d.line([(x + 22, 40), (x + 42, 40)], fill=amber, width=6)
    # 2 resume +
    def f2(x):
        d.arc([x + 12, 14, x + 52, 54], 150, 30, fill=cream, width=5)
        d.line([(x + 22, 40), (x + 42, 40)], fill=amber, width=6)
        d.line([(x + 32, 30), (x + 32, 50)], fill=amber, width=6)
    # 3 phone
    def f3(x):
        d.rounded_rectangle([x + 18, 12, x + 46, 52], 8, outline=cream, width=5)
        d.line([(x + 28, 44), (x + 36, 44)], fill=amber, width=4)
    # 4 voice
    def f4(x):
        d.rounded_rectangle([x + 25, 10, x + 39, 34], 7, fill=cream)
        d.arc([x + 18, 22, x + 46, 44], 0, 180, fill=cream, width=5)
        d.line([(x + 32, 44), (x + 32, 52)], fill=cream, width=5)
    # 5 play/pause
    def f5(x):
        d.polygon([(x + 22, 16), (x + 46, 32), (x + 22, 48)], fill=amber)
    # 6 next
    def f6(x):
        d.polygon([(x + 16, 16), (x + 34, 32), (x + 16, 48)], fill=cream)
        d.polygon([(x + 32, 16), (x + 50, 32), (x + 32, 48)], fill=amber)
    # 7 X / back
    def f7(x):
        d.line([(x + 20, 20), (x + 44, 44)], fill=cream, width=6)
        d.line([(x + 44, 20), (x + 20, 44)], fill=cream, width=6)

    for i, fn in enumerate([f0, f1, f2, f3, f4, f5, f6, f7]):
        ic(i, fn)
    im.save(os.path.join(OUT, "wheel_icons.png"), optimize=True)


# --------------------------------------------------------------------------- 6. steering badge
def make_steer_badge():
    W, H = 512, 160
    im = vgrad(W, H, (24, 41, 62), (12, 23, 38)).convert("RGBA")
    d = ImageDraw.Draw(im)
    # subtle inner border
    d.rounded_rectangle([5, 5, W - 6, H - 6], 22, outline=(64, 88, 110), width=3)
    # emblem
    cx, cy = 86, 82
    d.ellipse([cx - 46, cy - 46, cx + 46, cy + 46], fill=(250, 138, 48))
    d.polygon([(cx - 46, cy + 22), (cx - 12, cy - 18), (cx + 10, cy + 22)], fill=(16, 34, 54))
    d.polygon([(cx - 4, cy + 22), (cx + 22, cy - 6), (cx + 46, cy + 22)], fill=(22, 44, 68))
    # waves
    for k in range(2):
        yy = cy + 24 + k * 9
        d.arc([cx - 34, yy - 6, cx + 6, yy + 12], 200, 340, fill=(244, 232, 210), width=4)
        d.arc([cx - 2, yy - 6, cx + 38, yy + 12], 200, 340, fill=(244, 232, 210), width=4)
    # wordmark
    text(d, (150, 38), "SHANHAI", f=font(F_BOLD, 58), fill=CREAM, spacing=6)
    text(d, (154, 108), "山海物流", f=font(F_CN, 25), fill=AMBER, spacing=10)
    d.line([(356, 126), (486, 126)], fill=(255, 158, 62), width=3)
    im.convert("RGB").save(os.path.join(OUT, "steer_badge.png"), optimize=True)


# --------------------------------------------------------------------------- 7. mirror reflection
def make_mirror():
    W, H = 384, 512
    im = vgrad(W, H, (58, 92, 134), (214, 158, 116)).convert("RGBA")
    # sky glow
    sky = vgrad(W, 250, (52, 84, 126), (240, 176, 108)).convert("RGBA")
    im.paste(sky, (0, 0))
    d = ImageDraw.Draw(im)
    # sun glow near horizon
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(gl)
    gd.ellipse([50, 150, 300, 330], fill=(255, 196, 120, 180))
    gl = gl.filter(ImageFilter.GaussianBlur(46))
    im = Image.alpha_composite(im, gl)
    d = ImageDraw.Draw(im)
    # far mountains
    d.polygon([(0, 250), (40, 222), (85, 240), (130, 208), (178, 238), (230, 216), (290, 240), (340, 224), (384, 242), (384, 268), (0, 268)], fill=(64, 78, 108))
    d.polygon([(0, 258), (60, 244), (120, 254), (190, 238), (260, 256), (330, 244), (384, 254), (384, 280), (0, 280)], fill=(52, 66, 92))
    # horizon haze
    hz = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(hz).rectangle([0, 262, W, 286], fill=(255, 190, 126, 120))
    hz = hz.filter(ImageFilter.GaussianBlur(9))
    im = Image.alpha_composite(im, hz)
    d = ImageDraw.Draw(im)
    # ground
    d.rectangle([0, 276, W, H], fill=(58, 62, 56))
    d.polygon([(0, 300), (120, 276), (384, 276), (384, 330), (0, 380)], fill=(76, 84, 62))
    # road trapezoid vanishing near (192, 268)
    d.polygon([(176, 272), (208, 272), (384, 512), (0, 512)], fill=(62, 64, 72))
    # shoulder lines
    d.polygon([(176, 272), (180, 272), (46, 512), (0, 512)], fill=(212, 205, 192))
    d.polygon([(204, 272), (208, 272), (384, 512), (338, 512)], fill=(212, 205, 192))
    # centre dashes
    for k in range(7):
        t0 = (k / 7.0) ** 2.1
        t1 = ((k + 0.45) / 7.0) ** 2.1
        y0 = 274 + t0 * 238
        y1 = 274 + t1 * 238
        w0 = 1.2 + t0 * 7
        w1 = 1.2 + t1 * 7
        d.polygon([(192 - w0, y0), (192 + w0, y0), (192 + w1, y1), (192 - w1, y1)], fill=(236, 214, 160))
    # distant truck silhouette on road (behind)
    d.rounded_rectangle([172, 240, 212, 272], 4, fill=(38, 58, 88))
    d.rectangle([176, 244, 208, 258], fill=(232, 160, 80))
    d.rectangle([178, 266, 206, 278], fill=(22, 26, 34))
    # rear cab / body hint at right edge (our own truck side in mirror)
    d.polygon([(320, 220), (384, 190), (384, 512), (352, 512)], fill=(28, 62, 104))
    d.line([(320, 220), (352, 512)], fill=(150, 180, 210), width=4)
    # motion streaks
    st = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(st)
    for k in range(5):
        sd.line([(30 + k * 24, 330 + k * 16), (220 + k * 30, 500)], fill=(255, 220, 180, 18), width=10)
    st = st.filter(ImageFilter.GaussianBlur(6))
    im = Image.alpha_composite(im, st)
    # vignette
    vg = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(vg)
    vd.ellipse([-60, -80, W + 60, H + 80], fill=255)
    vg = vg.filter(ImageFilter.GaussianBlur(50))
    dark = Image.new("RGBA", (W, H), (6, 10, 18, 255))
    im = Image.composite(im, dark, vg)
    im.convert("RGB").save(os.path.join(OUT, "mirror_reflect.png"), optimize=True)


# --------------------------------------------------------------------------- 8. visor airbag label
def make_visor_label():
    W, H = 512, 192
    im = Image.new("RGBA", (W, H), (226, 220, 206, 255))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([4, 4, W - 5, H - 5], 14, outline=(34, 36, 40), width=4)
    d.rounded_rectangle([16, 16, W - 17, 54], 8, fill=(232, 120, 34))
    text(d, (30, 20), "警告  WARNING", f=font(F_CN, 30), fill=(18, 18, 20), spacing=3)
    # airbag pictogram
    d.ellipse([30, 72, 118, 160], outline=(30, 32, 36), width=5)
    d.ellipse([62, 104, 86, 128], fill=(30, 32, 36))
    d.arc([40, 82, 108, 150], 200, 340, fill=(232, 120, 34), width=6)
    for k in range(3):
        d.arc([66 + k * 10, 122 - k * 8, 110 + k * 10, 166 - k * 8], 210, 330, fill=(30, 32, 36), width=4)
    text(d, (138, 70), "请勿在安全气囊前方", f=font(F_CN, 30), fill=(24, 26, 30))
    text(d, (138, 110), "安装后向式儿童座椅", f=font(F_CN, 30), fill=(24, 26, 30))
    text(d, (138, 150), "SHANHAI 山海物流 · SRS AIRBAG SYSTEM", f=font(F_BOLD, 14), fill=(72, 76, 84), spacing=1)
    im.convert("RGB").save(os.path.join(OUT, "visor_label.png"), optimize=True)


# --------------------------------------------------------------------------- 9. wireless-charging phone screen
def make_phone_ui():
    W, H = 160, 320
    im = vgrad(W, H, (8, 16, 28), (4, 8, 14)).convert("RGBA")
    d = ImageDraw.Draw(im)
    mini_mountain(d, 58, 22, 44, 38, ORANGE)
    text(d, (80, 72), "SHANHAI", f=font(F_BOLD, 20), fill=CREAM, anchor="ma", spacing=2)
    d.ellipse([38, 118, 122, 202], outline=(255, 134, 44), width=6)
    # lightning bolt
    d.polygon([(84, 138), (64, 164), (78, 164), (72, 186), (98, 156), (82, 156)], fill=AMBER)
    text(d, (80, 216), "无线充电中", f=font(F_CN, 22), fill=CREAM, anchor="ma")
    text(d, (80, 252), "82%", f=font(F_DIGIT, 48, "Bold"), fill=AMBER, anchor="ma")
    text(d, (80, 300), "POWERED BY SHANHAI", f=font(F_BOLD, 10), fill=MUTED, anchor="ma", spacing=1)
    im.convert("RGB").save(os.path.join(OUT, "phone_ui.png"), optimize=True)


# --------------------------------------------------------------------------- main
def main():
    make_cluster()
    make_center()
    make_climate()
    make_switches()
    make_wheel_icons()
    make_steer_badge()
    make_mirror()
    make_visor_label()
    make_phone_ui()
    make_leather_normal()
    make_brushed_normal()
    make_fabric_normal()
    # albedo variation maps (subtle, tileable)
    tile_albedo("albedo_leather_navy.png", (38, 60, 86), contrast=0.10, kind="leather", seed=3)
    tile_albedo("albedo_leather_cream.png", (212, 198, 172), contrast=0.065, kind="leather", seed=4)
    tile_albedo("albedo_charcoal.png", (56, 61, 68), contrast=0.09, kind="leather", seed=5)
    tile_albedo("albedo_fabric.png", (158, 152, 141), contrast=0.11, kind="fabric", seed=6, size=128)
    tile_albedo("albedo_carpet.png", (37, 41, 48), contrast=0.20, kind="carpet", seed=7, size=128)
    tile_albedo("albedo_alu.png", (196, 200, 205), contrast=0.06, kind="brushed", seed=8, size=128)
    print("textures written to", OUT)
    for fn in sorted(os.listdir(OUT)):
        p = os.path.join(OUT, fn)
        print("  %-28s %8.1f KB" % (fn, os.path.getsize(p) / 1024.0))


if __name__ == "__main__":
    main()
