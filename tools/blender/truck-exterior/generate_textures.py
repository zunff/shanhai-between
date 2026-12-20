#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
generate_textures.py — 《山海之间》重卡外观贴图生成器 (truck-exterior)

用带 Pillow + numpy 的 Python 运行（不是 Blender 内置 Python）:

    "C:\\Users\\zunff\\.dsh\\dsh-runtimes\\dsh-primary-runtime\\dependencies\\python\\python.exe" ^
        tools/blender/truck-exterior/generate_textures.py

输出到 tools/blender/truck-exterior/tex/ ，之后由 build_truck_exterior.py 打包进 GLB。
所有贴图均为程序化生成，可复现；字体使用 Windows 自带微软雅黑粗体 / Arial Black /
Bahnschrift / Impact（仅栅格化为像素，不嵌入字体文件）。

贴图清单见文件末尾 TEX_SPEC。
"""
import os
import math
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
TEX_DIR = os.path.join(HERE, "tex")
os.makedirs(TEX_DIR, exist_ok=True)
FONT_DIR = r"C:\Windows\Fonts"

# ----------------------------------------------------------------------------
# palette (sRGB 0-255)
# ----------------------------------------------------------------------------
NAVY = (15, 51, 80)          # deep sea blue  #0F3350
NAVY_DARK = (9, 31, 50)      # #091F32
NAVY_LIGHT = (26, 74, 110)
CREAM = (242, 234, 217)      # #F2EAD9
CREAM_DIM = (226, 216, 196)
ORANGE = (240, 106, 40)      # #F06A28
ORANGE_DEEP = (210, 82, 24)
WHITE = (252, 250, 245)
INK = (18, 22, 27)
STEEL = (110, 118, 126)
SLATE = (92, 104, 114)
GOLD = (242, 196, 70)
PLATE_YELLOW = (247, 198, 48)

F_ARIBLK = "ariblk.ttf"
F_BAHN = "bahnschrift.ttf"
F_ARIALBD = "arialbd.ttf"
F_IMPACT = "impact.ttf"
F_CJK = "msyhbd.ttc"
F_CJK_R = "msyh.ttc"
F_CONSOLA = "consolab.ttf"


def F(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), int(size))


def text_w(d, s, f, tracking=0):
    if not s:
        return 0
    if tracking == 0:
        return d.textlength(s, font=f)
    w = 0
    for ch in s:
        w += d.textlength(ch, font=f) + tracking
    return w - tracking


def draw_tracked(d, x, y, s, f, fill, tracking=0, anchor="ls"):
    """Draw text with letter-spacing. y is baseline. anchor: l/m/r + s (baseline)."""
    total = text_w(d, s, f, tracking)
    if anchor[0] == "m":
        x -= total / 2
    elif anchor[0] == "r":
        x -= total
    for ch in s:
        d.text((x, y), ch, font=f, fill=fill, anchor="ls")
        x += d.textlength(ch, font=f) + tracking
    return total


def fit_font(name, size, text, max_w, tracking=0, d=None):
    f = F(name, size)
    if d is None:
        return f
    while text_w(d, text, f, tracking) > max_w and size > 8:
        size -= 2
        f = F(name, size)
    return f


def draw_right_items(d, xr, y, items, gap=26, dot=None):
    """Draw a row of (text, font, fill, tracking) items right-aligned ending at xr, baseline y."""
    widths = [text_w(d, t, f, tr) for (t, f, c, tr) in items]
    total = sum(widths) + gap * (len(items) - 1)
    x = xr - total
    for i, ((t, f, c, tr), w) in enumerate(zip(items, widths)):
        draw_tracked(d, x, y, t, f, c, tracking=tr)
        x += w + gap
        if dot is not None and i < len(items) - 1:
            dx = x - gap / 2
            d.ellipse((dx - 5, y - 17, dx + 5, y - 7), fill=dot)
    return total


def rounded_rect(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


def add_noise(img, amount=5.0, seed=7, blur=0.0):
    """Subtle luminance grain over an RGB/RGBA image."""
    arr = np.asarray(img).astype(np.float32)
    rng = np.random.default_rng(seed)
    if img.mode == "RGBA":
        n = rng.normal(0, amount, arr.shape[:2]).astype(np.float32)
        arr[..., :3] = np.clip(arr[..., :3] + n[..., None], 0, 255)
    else:
        n = rng.normal(0, amount, arr.shape[:2] + (1,)).astype(np.float32)
        arr = np.clip(arr + n, 0, 255)
    out = Image.fromarray(arr.astype(np.uint8), img.mode)
    if blur > 0:
        out = out.filter(ImageFilter.GaussianBlur(blur))
    return out


def vgradient(w, h, top, bottom):
    """Vertical RGB gradient image."""
    t = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    a = np.array(top, dtype=np.float32)[None, None, :]
    b = np.array(bottom, dtype=np.float32)[None, None, :]
    arr = a * (1 - t) + b * t
    arr = np.broadcast_to(arr, (h, w, 3)).astype(np.uint8)
    return Image.fromarray(arr, "RGB")


def paste_alpha(base, overlay, xy):
    """Alpha-composite RGBA overlay onto base (RGB or RGBA) at integer xy."""
    if base.mode != "RGBA":
        base = base.convert("RGBA")
    base.alpha_composite(overlay, (int(xy[0]), int(xy[1])))
    return base


# ----------------------------------------------------------------------------
# brand mark: mountain + wave inside a rounded square
# ----------------------------------------------------------------------------
def draw_logo(size, bg=ORANGE, fg=CREAM, wave=NAVY, radius=None, transparent=False):
    """Return RGBA image of the SHANHAI mountain/wave emblem."""
    s = size * 3  # supersample
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    r = int(s * (0.20 if radius is None else radius))
    if not transparent:
        d.rounded_rectangle((0, 0, s - 1, s - 1), radius=r, fill=bg + (255,))
    else:
        d.rounded_rectangle((int(s * .03), int(s * .03), s - int(s * .03), s - int(s * .03)), radius=r,
                            outline=bg + (255,), width=int(s * .07))
    # sun / moon disc
    d.ellipse((s * .60, s * .19, s * .78, s * .37), fill=fg + (255,))
    # main peak
    d.polygon([(s * .13, s * .70), (s * .40, s * .27), (s * .52, s * .44), (s * .60, s * .36), (s * .88, s * .70)],
              fill=fg + (255,))
    # snow cap cut (bg color notch)
    d.polygon([(s * .40, s * .27), (s * .365, s * .335), (s * .405, s * .345), (s * .425, s * .315),
               (s * .45, s * .35), (s * .475, s * .325), (s * .52, s * .44)], fill=bg + (255,))
    # second ridge
    d.polygon([(s * .55, s * .70), (s * .68, s * .50), (s * .78, s * .60), (s * .85, s * .54), (s * .93, s * .70)],
              fill=fg + (255,))
    # wave band (bg-colored cut + curved wave lines)
    d.rectangle((s * .10, s * .705, s * .92, s * .92), fill=bg + (255,))
    for k, yy in enumerate((.755, .825, .885)):
        pts = []
        n = 40
        for i in range(n + 1):
            t = i / n
            x = s * (.13 + .76 * t)
            y = s * (yy + .028 * math.sin(t * math.pi * 3.0 + k * 0.8) - .035 * t)
            pts.append((x, y))
        d.line(pts, fill=fg + (255,), width=int(s * .034), joint="curve")
    return im.resize((size, size), Image.LANCZOS)


def snowflake(size, color=ORANGE):
    s = size * 3
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = s / 2
    w = int(s * 0.085)
    for k in range(6):
        a = math.radians(k * 60)
        ex, ey = c + math.cos(a) * s * .44, c + math.sin(a) * s * .44
        d.line((c, c, ex, ey), fill=color + (255,), width=w)
        for frac, blen in ((0.56, 0.17), (0.80, 0.12)):
            bx, by = c + math.cos(a) * s * .44 * frac, c + math.sin(a) * s * .44 * frac
            for side in (-1, 1):
                b = a + side * math.radians(52)
                d.line((bx, by, bx + math.cos(b) * s * blen, by + math.sin(b) * s * blen),
                       fill=color + (255,), width=w)
    d.ellipse((c - s * .075, c - s * .075, c + s * .075, c + s * .075), fill=color + (255,))
    return im.resize((size, size), Image.LANCZOS)


# ----------------------------------------------------------------------------
# 1. TRAILER SIDE LIVERY  (4096 x 880, maps 13.2 m x 2.8 m)
# ----------------------------------------------------------------------------
SIDE_W, SIDE_H = 4096, 880


def wave_y(x):
    t = x / SIDE_W
    return 678 - 24 * math.sin(t * math.pi * 1.0) + 12 * math.sin(t * 2 * math.pi * 1.7 + 0.7)


def make_livery_side():
    W, H = SIDE_W, SIDE_H
    base = vgradient(W, H, (247, 241, 229), (236, 227, 209)).convert("RGBA")
    d = ImageDraw.Draw(base)

    # faint large ghost arcs / mountain contour for depth
    ghost = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(ghost)
    for i, rr in enumerate((1150, 1300, 1450)):
        gd.ellipse((2740 - rr, 620 - rr * 0.62, 2740 + rr, 620 + rr * 0.62),
                   outline=(196, 186, 166, 60), width=4)
    # stylised contour mountain lines bottom-right of text block
    for k in range(4):
        pts = []
        for i in range(61):
            t = i / 60
            x = 2860 + 1200 * t
            y = 560 - 130 * math.exp(-((t - 0.42 - 0.08 * k) ** 2) / 0.018) - 45 * math.exp(-((t - 0.74) ** 2) / 0.01) + k * 30
            pts.append((x, y))
        gd.line(pts, fill=(206, 196, 176, 75), width=4)
    base.alpha_composite(ghost)
    d = ImageDraw.Draw(base)

    # vertical panel seams (10 bays / 9 seams) — subtle double line + rivets
    n_bays = 10
    for k in range(1, n_bays):
        x = W * k / n_bays
        d.line((x - 2, 0, x - 2, H), fill=(214, 204, 184, 255), width=3)
        d.line((x + 2, 0, x + 2, H), fill=(252, 248, 238, 255), width=2)
        for yy in range(58, H, 74):
            d.ellipse((x - 5, yy - 5, x + 5, yy + 5), fill=(208, 198, 178, 255))
            d.ellipse((x - 5, yy - 6, x + 4, yy + 3), fill=(252, 249, 241, 160))

    # subtle horizontal sheet joint around 30% height
    d.line((0, 262, W, 262), fill=(222, 213, 196, 130), width=2)

    # ---- flowing bottom band: navy body + orange ribbon + cream pinline
    xs = list(range(0, W + 1, 8))
    top_navy = [(x, wave_y(x)) for x in xs]
    navy_poly = top_navy + [(W, H), (0, H)]
    d.polygon(navy_poly, fill=NAVY + (255,))
    # orange ribbon riding the wave
    orange_top = [(x, wave_y(x) - 46) for x in xs]
    orange_bot = [(x, wave_y(x) - 12) for x in xs]
    d.polygon(orange_top + orange_bot[::-1], fill=ORANGE + (255,))
    # cream pinline above
    d.line([(x, y - 60) for x, y in zip(xs, [wave_y(x) for x in xs])], fill=CREAM + (255,), width=5)
    # lighter blue wave lines inside navy band
    for k, off in enumerate((36, 62, 92)):
        pts = [(x, wave_y(x) + off + 8 * math.sin(x / 180.0 + k * 1.3)) for x in xs]
        d.line(pts, fill=(28, 74, 108, 200), width=4 if k else 5)
    # dot grid texture at the right end of the band
    for ix in range(34):
        for iy in range(2):
            cx = 3560 + ix * 14
            cy = 760 + iy * 14
            d.ellipse((cx - 2, cy - 2, cx + 2, cy + 2), fill=(70, 110, 140, 220))

    # orange accent bar far left (vertical) + small tick marks
    d.rounded_rectangle((58, 150, 80, 560), radius=11, fill=ORANGE + (255,))
    d.rounded_rectangle((58, 580, 80, 640), radius=11, fill=NAVY + (255,))

    # ---- brand block (left / centre)
    logo = draw_logo(176, bg=ORANGE, fg=CREAM)
    base.alpha_composite(logo, (128, 140))
    d = ImageDraw.Draw(base)

    f_brand = F(F_ARIBLK, 286)
    brand = "SHANHAI"
    draw_tracked(d, 352, 366, brand, f_brand, NAVY + (255,), tracking=4)
    bw = text_w(d, brand, f_brand, 4)
    # Chinese wordmark
    f_cn = F(F_CJK, 238)
    cn = "山海物流"
    cx = 352 + bw + 62
    draw_tracked(d, cx, 356, cn, f_cn, ORANGE + (255,), tracking=10)

    # subline (dynamically laid out so the separators never collide)
    d.rectangle((356, 418, 356 + 54, 430), fill=ORANGE + (255,))
    sx = 430
    f_sub = F(F_ARIBLK, 40)
    for i, item in enumerate(("LOGISTICS", "COLD CHAIN EXPRESS", "SINCE 2008")):
        sx += draw_tracked(d, sx, 438, item, f_sub, NAVY + (255,), tracking=10)
        sx += 26
        if i < 2:
            d.ellipse((sx, 421, sx + 13, 434), fill=ORANGE + (255,))
            sx += 42
    # chinese subline
    draw_tracked(d, 360, 492, "让每一程，都新鲜抵达", F(F_CJK, 36), (86, 98, 108, 255), tracking=8)

    # ---- right info block
    d.line((3082, 138, 3082, 560), fill=(188, 178, 158, 255), width=3)
    sf = snowflake(84, ORANGE)
    base.alpha_composite(sf, (3120, 152))
    d = ImageDraw.Draw(base)
    fm = F(F_ARIBLK, 132)
    draw_tracked(d, 3240, 222, "SH-0427", fm, NAVY + (255,), tracking=2)
    # cold chain data line
    y2 = 338
    x = 3152
    x += draw_tracked(d, x, y2, "12.4", F(F_ARIBLK, 96), NAVY + (255,), tracking=0)
    x += draw_tracked(d, x + 6, y2, "t", F(F_ARIBLK, 62), ORANGE + (255,), tracking=0)
    x += 26
    d.ellipse((x, y2 - 48, x + 18, y2 - 30), fill=ORANGE + (255,))
    x += 44
    x += draw_tracked(d, x, y2, "−18", F(F_ARIBLK, 96), ORANGE + (255,), tracking=0)
    x += draw_tracked(d, x + 4, y2 - 16, "℃", F(F_CJK, 66), ORANGE + (255,), tracking=0)
    d.line((3152, 376, 4028, 376), fill=NAVY + (255,), width=4)
    draw_tracked(d, 3152, 428, "COLD CHAIN EXPRESS", F(F_ARIBLK, 38), NAVY + (255,), tracking=9)
    draw_tracked(d, 3152, 478, "冷藏专线 · 全程温控", F(F_CJK, 34), (86, 98, 108, 255), tracking=6)
    # spec microcopy above the band
    draw_tracked(d, 4028, 584, "外廓尺寸 13600 × 2550 × 4000 mm   ·   最大总质量 40000 kg   ·   载质量 12400 kg",
                 F(F_CJK_R, 25), (112, 122, 130, 255), tracking=1, anchor="rs")

    # ---- text inside the navy band
    draw_tracked(d, 200, 792, "SHANHAI LOGISTICS", F(F_ARIBLK, 42), CREAM + (255,), tracking=8)
    xb = 200 + text_w(d, "SHANHAI LOGISTICS", F(F_ARIBLK, 42), 8) + 36
    d.ellipse((xb, 778, xb + 12, 790), fill=ORANGE + (255,))
    draw_tracked(d, xb + 34, 792, "山海物流 · 冷链专线", F(F_CJK, 38), CREAM + (255,), tracking=6)
    draw_right_items(d, 4028, 792, [
        ("SH-0427", F(F_ARIBLK, 34), CREAM + (255,), 5),
        ("12.4 t", F(F_ARIBLK, 34), CREAM + (255,), 5),
        ("−18℃", F(F_CJK, 32), CREAM + (255,), 4),
        ("KEEP FROZEN", F(F_ARIBLK, 34), CREAM + (255,), 5),
    ], gap=34, dot=ORANGE + (255,))
    draw_tracked(d, 200, 848, "MODEL SH-0427 REFRIGERATED SEMI-TRAILER    |    3 AXLES    |    AIR SUSPENSION    |    THERMO KING-STYLE REEFER",
                 F(F_ARIBLK, 21), (130, 160, 186, 255), tracking=4)

    out = add_noise(base.convert("RGB"), amount=2.2, seed=11)
    out.save(os.path.join(TEX_DIR, "livery_side.jpg"), quality=92, subsampling=0, optimize=True)
    print("livery_side.jpg", out.size)


# ----------------------------------------------------------------------------
# 2. CAB DOOR DECAL  (1440 x 560 RGBA, physical 2.16 m x 0.84 m)
# ----------------------------------------------------------------------------
def make_cab_decal():
    W, H = 1440, 560
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    # swoosh bands (cream + orange) rising toward the right, kept in the lower third
    def band(y0_left, y0_right, th, color, curve=26):
        top = [(x, y0_left + (y0_right - y0_left) * (x / W) - curve * math.sin(math.pi * x / W)) for x in range(0, W + 1, 8)]
        bot = [(x, y + th) for x, y in top]
        d.polygon(top + bot[::-1], fill=color)

    band(388, 368, 6, ORANGE + (255,), curve=6)
    band(410, 388, 50, CREAM + (255,), curve=8)
    band(464, 442, 18, ORANGE + (255,), curve=8)
    band(492, 470, 4, CREAM + (230,), curve=6)
    band(504, 482, 3, ORANGE + (200,), curve=6)

    # top-left small lockup
    lg = draw_logo(64, bg=ORANGE, fg=CREAM)
    im.alpha_composite(lg, (40, 34))
    d = ImageDraw.Draw(im)
    draw_tracked(d, 120, 72, "SHANHAI", F(F_ARIBLK, 38), CREAM + (255,), tracking=5)
    draw_tracked(d, 120, 100, "山海物流 · 冷链专线", F(F_CJK, 21), (224, 216, 202, 235), tracking=4)
    draw_tracked(d, 1400, 92, "SH-0427", F(F_ARIBLK, 38), CREAM + (215,), tracking=4, anchor="rs")

    # wordmark — auto-fit so it never clips
    f_brand = F(F_ARIBLK, 146)
    while text_w(d, "SHANHAI", f_brand, 2) > 820:
        f_brand = F(F_ARIBLK, f_brand.size - 2)
    draw_tracked(d, 40, 300, "SHANHAI", f_brand, CREAM + (255,), tracking=2)
    bw = text_w(d, "SHANHAI", f_brand, 2)
    f_cn = F(F_CJK, 124)
    cn_x = 40 + bw + 38
    draw_tracked(d, cn_x, 294, "山海物流", f_cn, ORANGE + (255,), tracking=8)

    # caption under wordmark
    draw_tracked(d, 46, 352, "COLD CHAIN LOGISTICS", F(F_ARIBLK, 28), CREAM + (240,), tracking=9)
    x2 = 46 + text_w(d, "COLD CHAIN LOGISTICS", F(F_ARIBLK, 28), 9) + 22
    d.ellipse((x2, 328, x2 + 11, 339), fill=ORANGE + (255,))
    draw_tracked(d, x2 + 32, 352, "山海干线 · 全程冷链", F(F_CJK, 26), CREAM + (240,), tracking=5)

    # tag on cream band: SH-0427 (band at right edge spans ~387..437)
    draw_tracked(d, 1398, 424, "SH-0427", F(F_ARIBLK, 30), NAVY + (255,), tracking=4, anchor="rs")
    draw_tracked(d, 56, 444, "SHANHAI LOGISTICS", F(F_ARIBLK, 27), NAVY + (255,), tracking=6)

    im.save(os.path.join(TEX_DIR, "cab_decal.png"), optimize=True)
    print("cab_decal.png", im.size)


# ----------------------------------------------------------------------------
# 3. FRONT BADGE (768 x 256 RGBA)
# ----------------------------------------------------------------------------
def make_badge():
    W, H = 768, 256
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lg = draw_logo(140, bg=ORANGE, fg=CREAM)
    im.alpha_composite(lg, (20, 58))
    d = ImageDraw.Draw(im)
    f_b = fit_font(F_ARIBLK, 112, "SHANHAI", 560, 5, d)
    draw_tracked(d, 184, 146, "SHANHAI", f_b, CREAM + (255,), tracking=5)
    draw_tracked(d, 190, 204, "山海物流", F(F_CJK, 44), ORANGE + (255,), tracking=12)
    draw_tracked(d, 412, 202, "LOGISTICS", F(F_ARIBLK, 26), (210, 214, 218, 240), tracking=7)
    im.save(os.path.join(TEX_DIR, "badge_front.png"), optimize=True)
    print("badge_front.png", im.size)


# ----------------------------------------------------------------------------
# 4. LICENSE PLATES (600 x 190)
# ----------------------------------------------------------------------------
def make_plate(text, fname, sub="", seed=3):
    W, H = 600, 190
    im = Image.new("RGB", (W, H), PLATE_YELLOW)
    d = ImageDraw.Draw(im)
    # subtle gradient + border
    grad = vgradient(W, H, (252, 208, 62), (236, 180, 32))
    im = grad
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((3, 3, W - 4, H - 4), radius=16, outline=(24, 26, 28), width=7)
    d.rounded_rectangle((14, 14, W - 15, H - 15), radius=9, outline=(24, 26, 28), width=2)
    # main text: "鲁B" + dot + serial, auto-fitted inside the inner border
    if "·" in text:
        a, b = text.split("·")
        fa, fb = F(F_CJK, 88), F(F_CJK, 100)
        while text_w(d, a, fa, 2) + 34 + text_w(d, b, fb, 2) > 512:
            fa = F(F_CJK, fa.size - 2)
            fb = F(F_CJK, int(fb.size * 0.985))
        wa = text_w(d, a, fa, 2)
        wb = text_w(d, b, fb, 2)
        total = wa + 34 + wb
        x0 = (W - total) / 2 + 4
        draw_tracked(d, x0, 140, a, fa, INK + (255,), tracking=2)
        d.ellipse((x0 + wa + 10, 88, x0 + wa + 26, 104), fill=INK)
        draw_tracked(d, x0 + wa + 34, 144, b, fb, INK + (255,), tracking=2)
    else:
        f = fit_font(F_CJK, 100, text, 500, 8, d)
        draw_tracked(d, W / 2, 140, text, f, INK + (255,), tracking=8, anchor="ms")
    # tiny top label & bolts
    draw_tracked(d, W / 2, 40, sub or "中华人民共和国机动车号牌", F(F_CJK, 20), (40, 44, 48), tracking=5, anchor="ms")
    for bx in (30, W - 30):
        d.ellipse((bx - 8, H / 2 - 8, bx + 8, H / 2 + 8), fill=(196, 160, 36))
        d.ellipse((bx - 5, H / 2 - 6, bx + 3, H / 2 + 2), fill=(246, 222, 130))
        d.line((bx - 5, H / 2 - 3, bx + 5, H / 2 + 3), fill=(70, 62, 36), width=3)
    # light reflections
    refl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(refl)
    rd.polygon([(120, 0), (210, 0), (150, H), (60, H)], fill=(255, 255, 255, 26))
    im = Image.alpha_composite(im.convert("RGBA"), refl).convert("RGB")
    im = add_noise(im, 1.5, seed=seed)
    im.save(os.path.join(TEX_DIR, fname), quality=93, subsampling=0)
    print(fname, im.size)


# ----------------------------------------------------------------------------
# 5. GRILLE MESH (256 x 256 tileable, metallic diamond mesh)
# ----------------------------------------------------------------------------
def make_grille_mesh():
    S = 256
    im = Image.new("RGB", (S, S), (13, 16, 20))
    d = ImageDraw.Draw(im)
    step = 32
    for i in range(-S, S * 2, step):
        d.line((i, 0, i + S, S), fill=(74, 82, 90), width=5)
        d.line((i, 0, i - S, S), fill=(64, 72, 80), width=5)
        d.line((i, 0, i + S, S), fill=(132, 140, 148), width=1)
    # cover the crossing points with dark rivets to suggest woven mesh
    for y in range(0, S, 32):
        for x in range(0, S, 32):
            if (x // 32 + y // 32) % 2 == 0:
                d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(18, 22, 26))
    im.save(os.path.join(TEX_DIR, "grille_mesh.jpg"), quality=90)
    print("grille_mesh.jpg")


# ----------------------------------------------------------------------------
# 6. RIM FACE (1024 x 1024) — planar mapped onto wheel disc (r 0..0.30m)
# ----------------------------------------------------------------------------
def make_rim_face():
    S = 1024
    c = S / 2
    rng = np.random.default_rng(21)
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    dx, dy = xx - c, yy - c
    r = np.sqrt(dx * dx + dy * dy) / c  # 0..1 at face edge
    ang = np.arctan2(dy, dx)
    # radial brushed aluminium
    base_l = 0.70 + 0.12 * r + 0.035 * rng.normal(size=(S, S))
    swirl = 0.035 * np.sin(ang * 90 + r * 14) + 0.02 * np.sin(ang * 37 - r * 30)
    v = np.clip(base_l + swirl + 0.04 * np.cos(ang * 2 + 0.6), 0, 1)
    rgb = np.stack([v * 0.86 + 0.07, v * 0.88 + 0.075, v * 0.90 + 0.08], axis=-1)
    im = Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8), "RGB").convert("RGBA")
    d = ImageDraw.Draw(im)

    # outer lip ring
    for rr, col, wd in ((0.995, (216, 221, 226), 14), (0.955, (86, 92, 99), 10), (0.925, (190, 197, 204), 8)):
        d.ellipse((c - rr * c, c - rr * c, c + rr * c, c + rr * c), outline=col + (255,), width=wd)

    # dish shading: darker ring near hub
    for rr, alpha in ((0.80, 28), (0.72, 34), (0.63, 40)):
        ov = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        od.ellipse((c - rr * c, c - rr * c, c + rr * c, c + rr * c), outline=(40, 46, 52, alpha), width=20)
        im.alpha_composite(ov)
    d = ImageDraw.Draw(im)

    # 10 oval ventilation slots between bolt circle and rim
    nslot = 10
    for k in range(nslot):
        a = (k + 0.5) * 2 * math.pi / nslot
        cx, cy = c + math.cos(a) * 0.665 * c, c + math.sin(a) * 0.665 * c
        # create a rotated oval layer
        ow, oh = 132, 74
        ov = Image.new("RGBA", (ow + 24, oh + 24), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        od.ellipse((12, 12, 12 + ow, 12 + oh), fill=(12, 15, 18, 255))
        od.ellipse((12, 12, 12 + ow, 12 + oh), outline=(60, 66, 72, 255), width=6)
        od.ellipse((20, 18, 20 + ow - 14, 18 + oh - 22), fill=(25, 30, 36, 255))
        ovr = ov.rotate(-math.degrees(a) + 90, resample=Image.BICUBIC, expand=True)
        im.alpha_composite(ovr, (int(cx - ovr.width / 2), int(cy - ovr.height / 2)))
    d = ImageDraw.Draw(im)

    # hub recess + bolt circle
    for rr, col, wd in ((0.47, (58, 64, 70), 10), (0.44, (206, 212, 218), 5), (0.385, (54, 60, 66), 12)):
        d.ellipse((c - rr * c, c - rr * c, c + rr * c, c + rr * c), outline=col + (255,), width=wd)
    # centre boss (behind 3D hub cap)
    d.ellipse((c - 0.30 * c, c - 0.30 * c, c + 0.30 * c, c + 0.30 * c), fill=(166, 172, 178, 255),
              outline=(88, 94, 100, 255), width=10)
    d.ellipse((c - 0.23 * c, c - 0.23 * c, c + 0.23 * c, c + 0.23 * c), fill=(64, 70, 76, 255))
    # tiny embossed brand on disc
    f = F(F_ARIBLK, 30)
    for txt, yy0 in (("SHANHAI", 0.535), ("FORGED AL", 0.575)):
        layer = Image.new("RGBA", (360, 44), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        draw_tracked(ld, 180, 32, txt, f, (72, 78, 84, 220), tracking=6, anchor="ms")
        layer = layer.rotate(180)
        im.alpha_composite(layer, (int(c - 180), int(c - yy0 * c)))
    # darken circle corners (not sampled by UV-mapped disc)
    arr = np.asarray(im).astype(np.float32)
    rr = np.sqrt(dx * dx + dy * dy) / c
    arr[rr > 1.01, :3] *= 0.25
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")
    im.convert("RGB").save(os.path.join(TEX_DIR, "rim_face.jpg"), quality=93, subsampling=0)
    print("rim_face.jpg")


# ----------------------------------------------------------------------------
# 7. TIRE SIDEWALL DECAL (1024 x 1024 RGBA) — physical 1.04 m x 1.04 m
# ----------------------------------------------------------------------------
def _arc_text(dst, text, center, radius, font, fill, span_deg, bottom=False, tracking=0.0):
    """Place text along a circle. Top arc reads clockwise; bottom arc reads left->right upright."""
    c = center
    widths = [font.getlength(ch) for ch in text]
    total = sum(widths) + tracking * (len(text) - 1)
    # angular width in radians (use chord approximation at radius)
    ang_total = total / radius
    if bottom:
        a_mid = math.radians(90)
        a = a_mid + ang_total / 2
        for ch, w in zip(text, widths):
            a_step = (w + tracking) / radius
            ac = a - a_step / 2
            rot = ac - math.pi / 2
            px, py = c[0] + radius * math.cos(ac), c[1] + radius * math.sin(ac)
            glyph = Image.new("RGBA", (int(w + 60), int(font.size * 1.6)), (0, 0, 0, 0))
            gd = ImageDraw.Draw(glyph)
            gd.text((glyph.width / 2, glyph.height * 0.60), ch, font=font, fill=fill, anchor="mm")
            glyph = glyph.rotate(-math.degrees(rot), resample=Image.BICUBIC, expand=True)
            dst.alpha_composite(glyph, (int(px - glyph.width / 2), int(py - glyph.height / 2)))
            a -= a_step
    else:
        a_mid = math.radians(-90)
        a = a_mid - ang_total / 2
        for ch, w in zip(text, widths):
            a_step = (w + tracking) / radius
            ac = a + a_step / 2
            rot = ac + math.pi / 2
            px, py = c[0] + radius * math.cos(ac), c[1] + radius * math.sin(ac)
            glyph = Image.new("RGBA", (int(w + 60), int(font.size * 1.6)), (0, 0, 0, 0))
            gd = ImageDraw.Draw(glyph)
            gd.text((glyph.width / 2, glyph.height * 0.60), ch, font=font, fill=fill, anchor="mm")
            glyph = glyph.rotate(-math.degrees(rot), resample=Image.BICUBIC, expand=True)
            dst.alpha_composite(glyph, (int(px - glyph.width / 2), int(py - glyph.height / 2)))
            a += a_step


def make_tire_decal():
    S = 1024
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = (S / 2, S / 2)
    R = 404  # ring radius -> 0.41 m on a 0.52 m radius tire (texture maps +-0.52 m)
    col = (212, 216, 220, 205)
    col_dim = (176, 181, 186, 170)
    # thin decorative rings
    d.ellipse((c[0] - 478, c[1] - 478, c[0] + 478, c[1] + 478), outline=(190, 195, 200, 110), width=4)
    d.ellipse((c[0] - 470, c[1] - 470, c[0] + 470, c[1] + 470), outline=(190, 195, 200, 80), width=2)
    d.ellipse((c[0] - 330, c[1] - 330, c[0] + 330, c[1] + 330), outline=(190, 195, 200, 80), width=3)

    _arc_text(im, "SHANHAI", c, R, F(F_ARIBLK, 98), col, 110, bottom=False, tracking=16)
    _arc_text(im, "ROADMASTER 315/80R22.5", c, R - 2, F(F_ARIBLK, 50), col_dim, 150, bottom=True, tracking=4)
    # left marking (rotated to read along the sidewall)
    f_small = F(F_ARIBLK, 32)
    glyph = Image.new("RGBA", (360, 70), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glyph)
    gd.text((180, 36), "156/150L", font=f_small, fill=col_dim, anchor="mm")
    glyph = glyph.rotate(90, resample=Image.BICUBIC, expand=True)
    im.alpha_composite(glyph, (int(c[0] - R - glyph.width / 2), int(c[1] - glyph.height / 2)))
    # small orange mountain emblem on the right side of the sidewall
    lg = draw_logo(92, bg=ORANGE, fg=CREAM)
    im.alpha_composite(lg, (int(c[0] + R - 46), int(c[1] - 46)))
    im.save(os.path.join(TEX_DIR, "tire_decal.png"), optimize=True)
    print("tire_decal.png")


# ----------------------------------------------------------------------------
# 8. DIESEL LABEL (512 x 256 RGBA)
# ----------------------------------------------------------------------------
def make_diesel_label():
    W, H = 512, 256
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, W - 5, H - 5), radius=20, fill=CREAM + (255,), outline=NAVY + (255,), width=6)
    d.rounded_rectangle((4, 4, W - 5, 84), radius=20, fill=ORANGE + (255,))
    d.rectangle((4, 60, W - 5, 84), fill=ORANGE + (255,))
    draw_tracked(d, 26, 62, "DIESEL", F(F_ARIBLK, 50), WHITE + (255,), tracking=4)
    draw_tracked(d, W - 26, 62, "车用柴油 0#", F(F_CJK, 34), WHITE + (255,), tracking=2, anchor="rs")
    draw_tracked(d, 28, 154, "柴油", F(F_CJK, 66), NAVY + (255,), tracking=4)
    draw_tracked(d, 206, 150, "DIESEL FUEL", F(F_ARIBLK, 36), NAVY + (255,), tracking=2)
    draw_tracked(d, 28, 202, "SHANHAI LOGISTICS · 山海物流", F(F_CJK, 25), (70, 82, 94, 255), tracking=2)
    draw_tracked(d, 28, 238, "ONLY · 请使用合格车用柴油", F(F_CJK_R, 20), (110, 118, 126, 255), tracking=3)
    im.save(os.path.join(TEX_DIR, "diesel_label.png"), optimize=True)
    print("diesel_label.png")


# ----------------------------------------------------------------------------
# 9. TRAILER REAR BRAND (1280 x 240 RGBA)
# ----------------------------------------------------------------------------
def make_rear_brand():
    W, H = 1280, 240
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lg = draw_logo(132, bg=ORANGE, fg=CREAM)
    im.alpha_composite(lg, (18, 40))
    d = ImageDraw.Draw(im)
    f_b = fit_font(F_ARIBLK, 116, "SHANHAI", 500, 4, d)
    draw_tracked(d, 174, 140, "SHANHAI", f_b, NAVY + (255,), tracking=4)
    bw = text_w(d, "SHANHAI", f_b, 4)
    f_cn = F(F_CJK, 102)
    cx = 174 + bw + 36
    while cx + text_w(d, "山海物流", f_cn, 6) > 1266:
        f_cn = F(F_CJK, f_cn.size - 2)
    draw_tracked(d, cx, 136, "山海物流", f_cn, ORANGE + (255,), tracking=6)
    sub = "COLD CHAIN LOGISTICS  ·  山海冷链  ·  SH-0427  ·  KEEP FROZEN −18℃"
    f3 = fit_font(F_CJK, 28, sub, 1070, 3, d)
    draw_tracked(d, 178, 204, sub, f3, NAVY + (255,), tracking=3)
    im.save(os.path.join(TEX_DIR, "trailer_rear_brand.png"), optimize=True)
    print("trailer_rear_brand.png")


# ----------------------------------------------------------------------------
# 10. REFLECTIVE TAPE (512 x 64, tileable red/white blocks)
# ----------------------------------------------------------------------------
def make_reflective():
    W, H = 512, 64
    im = Image.new("RGB", (W, H), (236, 232, 224))
    d = ImageDraw.Draw(im)
    n = 8
    for k in range(n):
        x0 = int(W * k / n)
        col = (196, 28, 26) if k % 2 == 0 else (240, 236, 228)
        d.rectangle((x0, 0, x0 + W // n, H), fill=col)
    # diagonal shine + fine cell texture
    arr = np.asarray(im).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    sheen = 0.90 + 0.12 * np.exp(-((yy - H * 0.28) / (H * 0.22)) ** 2)
    arr = np.clip(arr * sheen[..., None], 0, 255)
    im = Image.fromarray(arr.astype(np.uint8), "RGB")
    d = ImageDraw.Draw(im)
    for y in (3, H - 4):
        d.line((0, y, W, y), fill=(120, 120, 118), width=2)
    im.save(os.path.join(TEX_DIR, "reflective.jpg"), quality=92)
    print("reflective.jpg")


# ----------------------------------------------------------------------------
# 11. BRUSHED ALUMINIUM (512 x 512 tileable)
# ----------------------------------------------------------------------------
def make_brushed():
    S = 512
    rng = np.random.default_rng(33)
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    # horizontal streaks: noise per row, smoothed along x
    row = rng.normal(0, 1, (S, 1))
    streak = np.repeat(row, S, axis=1)
    fine = rng.normal(0, 1, (S, S))
    # horizontal blur of fine noise
    kern = np.ones(15, dtype=np.float32) / 15.0
    fine_h = np.apply_along_axis(lambda r: np.convolve(r, kern, mode="same"), 1, fine)
    val = 0.73 + 0.055 * streak + 0.09 * fine_h + 0.02 * np.sin(yy / 23.0)
    val = np.clip(val, 0, 1)
    rgb = np.stack([val * 0.93 + 0.045, val * 0.94 + 0.05, val * 0.96 + 0.055], axis=-1)
    im = Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8), "RGB")
    im.save(os.path.join(TEX_DIR, "brushed.jpg"), quality=90)
    print("brushed.jpg")


# ----------------------------------------------------------------------------
# 12. PERFORATED HEAT SHIELD (256 x 256 tileable)
# ----------------------------------------------------------------------------
def make_perf():
    S = 256
    im = Image.new("RGB", (S, S), (52, 56, 60))
    d = ImageDraw.Draw(im)
    step = 32
    for row in range(-1, S // step + 2):
        for col in range(-1, S // step + 2):
            cx = col * step + (step / 2 if row % 2 else 0)
            cy = row * step
            d.ellipse((cx - 8, cy - 8, cx + 8, cy + 8), fill=(6, 8, 10))
            d.arc((cx - 8, cy - 8, cx + 8, cy + 8), 200, 330, fill=(104, 110, 116), width=2)
    for y in range(0, S, 4):
        d.line((0, y, S, y), fill=(58, 62, 67), width=1)
    im.save(os.path.join(TEX_DIR, "perf.jpg"), quality=90)
    print("perf.jpg")


# ----------------------------------------------------------------------------
# 13. MUD FLAP (512 x 512 opaque rubber with logo)
# ----------------------------------------------------------------------------
def make_mudflap():
    S = 512
    im = Image.new("RGB", (S, S), (17, 18, 20))
    arr = np.asarray(im).astype(np.float32) + np.random.default_rng(5).normal(0, 3.0, (S, S, 1))
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, S, 26), fill=(28, 30, 33))
    d.rectangle((0, S - 26, S, S), fill=(28, 30, 33))
    lg = draw_logo(104, bg=ORANGE, fg=CREAM)
    im.paste(lg, (34, 74), lg)
    d = ImageDraw.Draw(im)
    f_b = fit_font(F_ARIBLK, 56, "SHANHAI", 512 - 162, 2, d)
    draw_tracked(d, 160, 146, "SHANHAI", f_b, CREAM + (255,), tracking=2)
    draw_tracked(d, 164, 196, "山海物流", F(F_CJK, 42), ORANGE + (255,), tracking=8)
    d.rectangle((36, 250, 476, 256), fill=ORANGE)
    draw_tracked(d, 36, 312, "COLD CHAIN", F(F_ARIBLK, 42), CREAM + (255,), tracking=5)
    draw_tracked(d, 36, 362, "LOGISTICS", F(F_ARIBLK, 42), CREAM + (255,), tracking=5)
    draw_tracked(d, 36, 442, "SH-0427  ·  KEEP FROZEN", F(F_ARIBLK, 23), (170, 176, 182), tracking=4)
    im.save(os.path.join(TEX_DIR, "mudflap.jpg"), quality=90)
    print("mudflap.jpg")


# ----------------------------------------------------------------------------
# 14. REEFER FRONT FASCIA (1024 x 1024) — "COLD KING"-style refrigeration unit
# ----------------------------------------------------------------------------
def make_reefer_front():
    S = 1024
    im = Image.new("RGB", (S, S), (232, 228, 218))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, S - 1, S - 1), radius=34, fill=(232, 228, 218))
    # dark header
    d.rounded_rectangle((22, 22, S - 23, 172), radius=22, fill=(13, 24, 36))
    x = 56
    x += draw_tracked(d, x, 98, "SHANHAI", F(F_ARIBLK, 54), CREAM + (255,), tracking=3)
    x += 24
    draw_tracked(d, x, 96, "COLD CHAIN", F(F_ARIBLK, 42), ORANGE + (255,), tracking=3)
    draw_tracked(d, 58, 144, "山海冷链  ·  REEFER UNIT  ·  COLD KING CR-450", F(F_CJK, 26), (198, 208, 216), tracking=4)
    draw_tracked(d, S - 58, 96, "SH-0427", F(F_ARIBLK, 40), CREAM + (255,), tracking=2, anchor="rs")
    for i, col in enumerate(((80, 232, 140), (255, 176, 56), (60, 160, 255))):
        d.ellipse((S - 66 - i * 26, 128, S - 50 - i * 26, 144), fill=col)

    # grille recess
    GX0, GY0, GX1, GY1 = 44, 196, S - 44, 812
    d.rounded_rectangle((GX0, GY0, GX1, GY1), radius=24, fill=(9, 11, 14), outline=(58, 62, 66), width=6)
    for y in range(GY0 + 22, GY1 - 8, 24):
        d.rounded_rectangle((GX0 + 20, y, GX1 - 20, y + 9), radius=4, fill=(31, 36, 41))
        d.line((GX0 + 26, y + 1, GX1 - 26, y + 1), fill=(58, 64, 70), width=2)
    # two fans with wire guards
    for cx in (290, 734):
        cy = 504
        R = 214
        d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(6, 7, 9), outline=(70, 76, 82), width=8)
        for k in range(7):
            a0 = k * 2 * math.pi / 7
            pts = []
            for t in np.linspace(0, 1, 12):
                rr = 40 + 162 * t
                aa = a0 + 0.55 * t
                pts.append((cx + rr * math.cos(aa), cy + rr * math.sin(aa)))
            pts2 = []
            for t in np.linspace(1, 0, 12):
                rr = 40 + 162 * t
                aa = a0 + 0.55 * t + 0.36 + 0.28 * (1 - t)
                pts2.append((cx + rr * math.cos(aa), cy + rr * math.sin(aa)))
            d.polygon(pts + pts2, fill=(30, 34, 39))
        d.ellipse((cx - 62, cy - 62, cx + 62, cy + 62), fill=(26, 30, 35), outline=(86, 92, 98), width=5)
        for rr in (72, 100, 128, 156, 184, 206):
            d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=(126, 134, 142), width=4)
        for k in range(16):
            a = k * math.pi / 8
            d.line((cx + 58 * math.cos(a), cy + 58 * math.sin(a), cx + 210 * math.cos(a), cy + 210 * math.sin(a)),
                   fill=(132, 140, 148), width=4)
        d.ellipse((cx - 50, cy - 50, cx + 50, cy + 50), fill=(34, 39, 44), outline=(150, 156, 162), width=4)
        lg = draw_logo(62, bg=(34, 39, 44), fg=ORANGE, transparent=False)
        im.paste(lg, (cx - 31, cy - 31))
        d = ImageDraw.Draw(im)
    d.rounded_rectangle((S // 2 - 8, GY0 + 30, S // 2 + 8, GY1 - 24), radius=7, fill=(40, 45, 50))

    # lower fascia strip
    d.rounded_rectangle((22, 834, S - 23, S - 22), radius=22, fill=(13, 24, 36))
    # control panel with green LCD
    PX0, PY0, PX1, PY1 = 44, 850, 372, 984
    d.rounded_rectangle((PX0, PY0, PX1, PY1), radius=14, fill=(22, 30, 38), outline=(76, 86, 96), width=4)
    d.rounded_rectangle((PX0 + 16, PY0 + 16, PX0 + 222, PY1 - 16), radius=8, fill=(8, 22, 20))
    tx = PX0 + 28
    tx += draw_tracked(d, tx, PY0 + 92, "-18.0", F(F_CONSOLA, 55), (112, 248, 188) + (255,), tracking=1)
    draw_tracked(d, tx + 4, PY0 + 78, "℃", F(F_CJK, 24), (112, 248, 188), tracking=0)
    for i in range(4):
        bx = PX0 + 240 + i * 20
        d.rounded_rectangle((bx, PY0 + 26, bx + 13, PY0 + 40), radius=3, fill=(90, 100, 110))
        d.rounded_rectangle((bx, PY0 + 46, bx + 13, PY0 + 60), radius=3, fill=(40, 130, 100) if i == 0 else (46, 54, 62))
    draw_tracked(d, PX0 + 244, PY0 + 94, "SET", F(F_ARIBLK, 20), (150, 160, 170), tracking=2)
    draw_tracked(d, PX0 + 296, PY0 + 70, "°C", F(F_CJK, 22), (150, 160, 170), tracking=1)

    # middle spec block (auto-fitted to its 200 px column)
    draw_tracked(d, 398, 890, "COLD KING", fit_font(F_ARIBLK, 28, "COLD KING", 208, 2, d), CREAM + (255,), tracking=2)
    draw_tracked(d, 398, 928, "CR-450 · R404A", fit_font(F_ARIBLK, 20, "CR-450 · R404A", 208, 1, d), ORANGE + (255,), tracking=1)
    draw_tracked(d, 398, 964, "380V 3~ 50Hz", fit_font(F_ARIBLK, 18, "380V 3~ 50Hz", 190, 2, d), (152, 164, 176), tracking=2)

    # right brand (auto-fitted to its own column)
    draw_tracked(d, S - 48, 904, "SHANHAI", fit_font(F_ARIBLK, 56, "SHANHAI", 300, 3, d), CREAM + (255,), tracking=3, anchor="rs")
    draw_tracked(d, S - 48, 960, "COLD CHAIN · 山海冷链", fit_font(F_CJK, 26, "COLD CHAIN · 山海冷链", 300, 2, d), ORANGE + (255,), tracking=2, anchor="rs")

    # orange corner accents under the header
    d.rounded_rectangle((22, 182, 130, 190), radius=4, fill=ORANGE)
    d.rounded_rectangle((S - 130, 182, S - 22, 190), radius=4, fill=ORANGE)

    im = add_noise(im, 3.0, seed=12)
    im.save(os.path.join(TEX_DIR, "reefer_front.jpg"), quality=91, subsampling=0, optimize=True)
    print("reefer_front.jpg")


# ----------------------------------------------------------------------------
# 15. REEFER SIDE BRAND (640 x 160 RGBA) for housing side / front wall
# ----------------------------------------------------------------------------
def make_reefer_side():
    W, H = 720, 160
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f1 = F(F_ARIBLK, 62)
    draw_tracked(d, 8, 74, "SHANHAI", f1, NAVY + (255,), tracking=3)
    bw = text_w(d, "SHANHAI", f1, 3)
    f2 = fit_font(F_ARIBLK, 40, "COLD CHAIN", 700 - (8 + bw + 24), 3, d)
    draw_tracked(d, 8 + bw + 24, 72, "COLD CHAIN", f2, ORANGE + (255,), tracking=3)
    draw_tracked(d, 10, 128, "山海冷链  ·  SH-0427  ·  REEFER UNIT", F(F_CJK, 26), SLATE + (255,), tracking=3)
    im.save(os.path.join(TEX_DIR, "reefer_side.png"), optimize=True)
    print("reefer_side.png")


# ----------------------------------------------------------------------------
# 16. GRILLE CENTRE EMBLEM / small "SHANHAI" chrome wordmark decal for air intake? (skip)
# 17. HUB CAP centre badge (256 x 256 RGBA) — circular chrome logo for wheel hub
# ----------------------------------------------------------------------------
def make_hubcap():
    S = 256
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((2, 2, S - 3, S - 3), fill=(26, 30, 35, 255), outline=(190, 196, 202, 255), width=10)
    d.ellipse((26, 26, S - 27, S - 27), fill=(18, 22, 27, 255), outline=(120, 126, 132, 255), width=4)
    lg = draw_logo(112, bg=(18, 22, 27), fg=CREAM, transparent=False)
    im.alpha_composite(lg, (72, 60))
    d = ImageDraw.Draw(im)
    draw_tracked(d, S / 2, 212, "SHANHAI", F(F_ARIBLK, 24), CREAM + (255,), tracking=3, anchor="ms")
    im.save(os.path.join(TEX_DIR, "hubcap.png"), optimize=True)
    print("hubcap.png")


# ----------------------------------------------------------------------------
# 18. AXLE / brake drum detail? (not needed)
# ----------------------------------------------------------------------------

def main():
    make_cc0_derived()
    make_livery_side()
    make_cab_decal()
    make_badge()
    make_plate("鲁B·8K521", "plate_tractor.png", seed=3)
    make_plate("鲁B·8K5挂", "plate_trailer.png", seed=9)
    make_grille_mesh()
    make_rim_face()
    make_tire_decal()
    make_diesel_label()
    make_rear_brand()
    make_reflective()
    make_brushed()
    make_perf()
    make_mudflap()
    make_reefer_front()
    make_reefer_side()
    make_hubcap()
    print("TEXTURES DONE ->", TEX_DIR)


# ----------------------------------------------------------------------------
# 19. CC0 EXTERNAL TEXTURE DERIVATIVES (ambientCG, CC0 1.0)
#     sources in tex_cc0/ (downloaded from ambientcg.com, see tex_cc0/SOURCES.md)
#     - Metal009   -> brushed_cc0.jpg      (brushed aluminium for tanks / toolbox / reefer tank)
#     - Rubber004  -> rubber_cc0.jpg       (tyre carcass micro-grain)
#     - Asphalt033 -> asphalt_cc0.jpg + asphalt_cc0_rough.jpg  (Cycles preview ground only)
# ----------------------------------------------------------------------------
def make_cc0_derived():
    cc = os.path.join(HERE, "tex_cc0")
    mpath = os.path.join(cc, "Metal009_1K-JPG", "Metal009_1K-JPG_Color.jpg")
    rpath = os.path.join(cc, "Rubber004_1K-JPG", "Rubber004_1K-JPG_Color.jpg")
    apath = os.path.join(cc, "Asphalt033_1K-JPG", "Asphalt033_1K-JPG_Color.jpg")
    arpath = os.path.join(cc, "Asphalt033_1K-JPG", "Asphalt033_1K-JPG_Roughness.jpg")
    if not (os.path.exists(mpath) and os.path.exists(rpath) and os.path.exists(apath)):
        print("!! CC0 source textures missing in tex_cc0/ — keeping built-in procedural textures")
        return
    # --- brushed aluminium: cool tint, gentle contrast
    im = Image.open(mpath).convert("RGB").resize((1024, 1024), Image.LANCZOS)
    arr = np.asarray(im).astype(np.float32)
    mean = arr.mean()
    arr = (arr - mean) * 1.10 + mean * 1.02
    arr[..., 0] *= 0.955
    arr[..., 1] *= 0.975
    arr[..., 2] *= 1.03
    out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    out.save(os.path.join(TEX_DIR, "brushed_cc0.jpg"), quality=90)
    # --- tyre rubber: darken / neutralise to near-black with subtle grain
    im = Image.open(rpath).convert("RGB").resize((1024, 1024), Image.LANCZOS)
    arr = np.asarray(im).astype(np.float32)
    lum = arr.mean()
    arr = (arr - lum) * 0.55 + 15.0
    arr[..., 0] *= 0.98
    arr[..., 2] *= 1.04
    out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    out.save(os.path.join(TEX_DIR, "rubber_cc0.jpg"), quality=88)
    # --- asphalt (preview ground only)
    im = Image.open(apath).convert("RGB").resize((1024, 1024), Image.LANCZOS)
    arr = np.asarray(im).astype(np.float32)
    arr = (arr - arr.mean()) * 0.85 + arr.mean() * 0.78
    arr[..., 0] *= 1.03
    arr[..., 2] *= 0.98
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB").save(os.path.join(TEX_DIR, "asphalt_cc0.jpg"), quality=88)
    Image.open(arpath).convert("L").resize((1024, 1024), Image.LANCZOS).save(os.path.join(TEX_DIR, "asphalt_cc0_rough.jpg"), quality=88)
    print("CC0-derived: brushed_cc0.jpg, rubber_cc0.jpg, asphalt_cc0.jpg, asphalt_cc0_rough.jpg")


if __name__ == "__main__":
    main()
