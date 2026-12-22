# -*- coding: utf-8 -*-
"""
make_m5_textures.py — M5 挂车 Plan B 贴图生成（≤1024²；Pillow）。

用法（Blender 自带 Python + 本地 pillow，仓库外依赖不入库）：
  $py = 'C:\\Program Files\\Blender Foundation\\Blender 4.5\\4.5\\python\\bin\\python.exe'
  & $py tools/blender/m5_truck/make_m5_textures.py

产出到 artifacts/m5_assets/textures/ :
  livery_box_side.jpg      1024x220  厢式半挂侧板（青绿波浪带 · BOX EXPRESS）
  livery_reefer_side.jpg   1024x220  冷藏半挂侧板（原 4096x880 降采样 · COLD CHAIN EXPRESS）
  rear_brand_box.png       1024x192  厢式尾门品牌字标（RGBA）
  rear_brand_reefer.png    1024x192  冷藏尾门品牌字标（原 1280x240 降采样）
  flatbed_headboard.png    1024x160  平板前挡板字标（RGBA）
  flatbed_side_decal.png   1024x96   平板侧梁字标（RGBA）
  wood_deck.jpg            1024x1024 平板木地板底色（CC0 Poly Haven brown_planks_03 再调色）
  wood_deck_normal.jpg     1024x1024 平板木地板法线（同上）
"""
import os, sys, math

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
# 本地 pillow（pip --target artifacts/m5_assets/_pylibs）；若系统 python 已有 PIL 则忽略
_LIBS = os.path.join(ROOT, 'artifacts', 'm5_assets', '_pylibs')
if os.path.isdir(_LIBS) and _LIBS not in sys.path:
    sys.path.insert(0, _LIBS)

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = os.path.join(ROOT, 'artifacts', 'm5_assets', 'textures')
os.makedirs(OUT, exist_ok=True)
TEX_EXT = os.path.join(ROOT, 'tools', 'blender', 'truck-exterior', 'tex')
ARCH_TEX = os.path.join(ROOT, 'tools', 'blender', 'architecture', 'textures', '1024')
FONT_DIR = r'C:\Windows\Fonts'

NAVY = (15, 51, 80)
CREAM = (242, 234, 217)
ORANGE = (240, 106, 40)
WHITE = (252, 250, 245)
INK = (18, 22, 27)
TEAL = (13, 92, 96)          # 厢式：青绿波浪带
TEAL_DARK = (8, 66, 72)
F_ARIBLK = 'ariblk.ttf'
F_CJK = 'msyhbd.ttc'
F_CJK_R = 'msyh.ttc'


def F(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), max(1, int(round(size))))


def tw(d, s, f, tracking=0):
    if not s:
        return 0.0
    if tracking == 0:
        return d.textlength(s, font=f)
    return sum(d.textlength(ch, font=f) + tracking for ch in s) - tracking


def tracked(d, x, y, s, f, fill, tracking=0, anchor='ls'):
    if tracking == 0:
        d.text((x, y), s, font=f, fill=fill, anchor=anchor)
        return d.textlength(s, font=f)
    w = tw(d, s, f, tracking)
    if anchor[0] == 'r':
        x -= w
    elif anchor[0] == 'm':
        x -= w * 0.5
    for ch in s:
        d.text((x, y), ch, font=f, fill=fill, anchor='l' + anchor[1])
        x += d.textlength(ch, font=f) + tracking
    return w


def logo(size, bg=ORANGE, fg=CREAM, wave=NAVY):
    s = int(size) * 3
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    r = int(s * 0.20)
    d.rounded_rectangle((0, 0, s - 1, s - 1), radius=r, fill=bg + (255,))
    d.ellipse((s * .60, s * .19, s * .78, s * .37), fill=fg + (255,))
    d.polygon([(s * .13, s * .70), (s * .40, s * .27), (s * .52, s * .44), (s * .60, s * .36), (s * .88, s * .70)], fill=fg + (255,))
    d.polygon([(s * .40, s * .27), (s * .365, s * .335), (s * .405, s * .345), (s * .425, s * .315),
               (s * .45, s * .35), (s * .475, s * .325), (s * .52, s * .44)], fill=bg + (255,))
    d.polygon([(s * .55, s * .70), (s * .68, s * .50), (s * .78, s * .60), (s * .85, s * .54), (s * .93, s * .70)], fill=fg + (255,))
    d.rectangle((s * .10, s * .705, s * .92, s * .92), fill=bg + (255,))
    for k, yy in enumerate((.755, .825, .885)):
        pts = []
        n = 40
        for i in range(n + 1):
            t = i / n
            pts.append((s * (.13 + .76 * t), s * (yy + .028 * math.sin(t * math.pi * 3.0 + k * 0.8) - .035 * t)))
        d.line(pts, fill=fg + (255,), width=int(s * .034), joint='curve')
    return im.resize((size, size), Image.Resampling.LANCZOS)


def cargo_icon(size, color=ORANGE):
    """厢式快运图标：立方体货箱（描边）。"""
    s = int(size) * 4
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    w = int(s * .085)
    c = s * .5
    R = s * .42
    top = (c, c - R)
    ur = (c + R * .86, c - R * .5)
    lr = (c + R * .86, c + R * .5)
    bot = (c, c + R)
    ll = (c - R * .86, c + R * .5)
    ul = (c - R * .86, c - R * .5)
    for a, b in ((top, ur), (ur, lr), (lr, bot), (bot, ll), (ll, ul), (ul, top)):
        d.line((a, b), fill=color + (255,), width=w, joint='curve')
    d.line((c, c + R * .02, c, c + R * .98), fill=color + (255,), width=w)
    d.line((ul, (c, c + R * .02), ur), fill=color + (255,), width=w)
    return im.resize((int(size), int(size)), Image.Resampling.LANCZOS)


def add_noise(img, amount=2.0, seed=7):
    arr = np.asarray(img).astype(np.float32)
    rng = np.random.default_rng(seed)
    arr = np.clip(arr + rng.normal(0, amount, arr.shape[:2] + (1,)).astype(np.float32), 0, 255)
    return Image.fromarray(arr.astype(np.uint8), img.mode)


def vgrad(w, h, top, bottom):
    t = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    a = np.array(top, dtype=np.float32)[None, None, :]
    b = np.array(bottom, dtype=np.float32)[None, None, :]
    arr = np.broadcast_to(a * (1 - t) + b * t, (h, w, 3)).astype(np.uint8)
    return Image.fromarray(arr, 'RGB')


# ============================================================================
# 1) 侧板：box（自绘 1024x220） / reefer（原 4096x880 降采样） / flatbed 无侧板
# ============================================================================
SIDE_W, SIDE_H = 1024, 220


def make_livery_box():
    W, H = SIDE_W, SIDE_H
    base = vgrad(W, H, (247, 241, 229), (236, 227, 209)).convert('RGBA')
    d = ImageDraw.Draw(base)
    # faint contour arcs (right of text block) — 与原版同语言
    gd = ImageDraw.Draw(base)
    for i, rr in enumerate((280, 330, 380)):
        gd.ellipse((690 - rr, 150 - rr * .62, 690 + rr, 150 + rr * .62), outline=(196, 186, 166, 55), width=1)
    # panel seams (10 bays)
    for k in range(1, 10):
        x = W * k / 10
        d.line((x - 1, 0, x - 1, H), fill=(214, 204, 184, 255), width=1)
        d.line((x + 1, 0, x + 1, H), fill=(252, 248, 238, 255), width=1)

    def wave_y(x):
        t = x / W
        return 169.5 - 6.0 * math.sin(t * math.pi) + 3.0 * math.sin(t * 2 * math.pi * 1.7 + 0.7)

    xs = list(range(0, W + 1, 4))
    d.polygon([(x, wave_y(x)) for x in xs] + [(W, H), (0, H)], fill=TEAL + (255,))
    d.polygon([(x, wave_y(x) - 11.5) for x in xs] + [(x, wave_y(x) - 3) for x in xs][::-1], fill=ORANGE + (255,))
    d.line([(x, wave_y(x) - 15.0) for x in xs], fill=CREAM + (255,), width=2)
    for k, off in enumerate((9, 15.5, 23)):
        d.line([(x, wave_y(x) + off + 2.0 * math.sin(x / 45.0 + k * 1.3)) for x in xs], fill=(30, 118, 120, 210), width=2 if k else 2)
    for ix in range(14):
        for iy in range(2):
            cx = 900 + ix * 7
            cy = 192 + iy * 7
            d.ellipse((cx - 1, cy - 1, cx + 1, cy + 1), fill=(70, 140, 140, 220))
    # accent bar
    d.rounded_rectangle((14, 37, 20, 140), radius=3, fill=ORANGE + (255,))
    d.rounded_rectangle((14, 145, 20, 160), radius=3, fill=TEAL + (255,))

    # brand block
    base.alpha_composite(logo(44), (32, 35))
    d = ImageDraw.Draw(base)
    f_brand = F(F_ARIBLK, 71)
    bw = tracked(d, 88, 92, 'SHANHAI', f_brand, NAVY + (255,), tracking=1)
    f_cn = F(F_CJK, 59)
    cx = 88 + bw + 15
    tracked(d, cx, 90, '山海物流', f_cn, ORANGE + (255,), tracking=2.5)
    d.rectangle((88, 104, 101, 107), fill=ORANGE + (255,))
    sx = 106
    f_sub = F(F_ARIBLK, 10)
    for i, item in enumerate(('LOGISTICS', 'BOX FREIGHT', 'SINCE 2008')):
        sx += tracked(d, sx, 110, item, f_sub, NAVY + (255,), tracking=2.5) + 6
        if i < 2:
            d.ellipse((sx, 105.5, sx + 3.2, 108.7), fill=ORANGE + (255,))
            sx += 10
    tracked(d, 90, 124, '山海快运 · 全封闭防雨 · 准时必达', F(F_CJK, 9), (86, 98, 108, 255), tracking=2)

    # right info block
    d.line((770, 34, 770, 140), fill=(188, 178, 158, 255), width=1)
    base.alpha_composite(cargo_icon(25, TEAL), (779, 37))
    d = ImageDraw.Draw(base)
    tracked(d, 810, 58, 'SH-BOX 01', F(F_ARIBLK, 33), NAVY + (255,), tracking=0.5)
    y2 = 84
    x = 782
    x += tracked(d, x, y2, '13.6', F(F_ARIBLK, 24), NAVY + (255,))
    x += tracked(d, x + 1.5, y2, 'm', F(F_ARIBLK, 15.5), TEAL + (255,))
    x += 7
    d.ellipse((x, y2 - 12, x + 4.5, y2 - 7.5), fill=ORANGE + (255,))
    x += 11
    x += tracked(d, x, y2, '32', F(F_ARIBLK, 24), TEAL + (255,))
    x += tracked(d, x + 1.5, y2, 't', F(F_ARIBLK, 15.5), TEAL + (255,))
    d.line((782, 94, 1007, 94), fill=NAVY + (255,), width=1)
    tracked(d, 782, 107, 'BOX EXPRESS', F(F_ARIBLK, 10), NAVY + (255,), tracking=2.2)
    tracked(d, 782, 120, '厢式快运 · 全封闭防雨', F(F_CJK, 9), (86, 98, 108, 255), tracking=1.5)
    tracked(d, 1007, 146, '外廓 13600×2550×4000 mm · 最大总质量 40000 kg · 载质量 32000 kg',
            F(F_CJK_R, 6), (112, 122, 130, 255), tracking=0.2, anchor='rs')

    # band text
    tracked(d, 50, 198, 'SHANHAI LOGISTICS', F(F_ARIBLK, 11), CREAM + (255,), tracking=2)
    xb = 50 + tw(d, 'SHANHAI LOGISTICS', F(F_ARIBLK, 11), 2) + 9
    d.ellipse((xb, 194.5, xb + 3.2, 197.7), fill=ORANGE + (255,))
    tracked(d, xb + 9, 198, '山海物流 · 快运专线', F(F_CJK, 10), CREAM + (255,), tracking=1.5)
    items = [('SH-BOX 01', F(F_ARIBLK, 9), CREAM + (255,), 1.2), ('32 t', F(F_ARIBLK, 9), CREAM + (255,), 1.2),
             ('DRY VAN', F(F_ARIBLK, 9), CREAM + (255,), 1.2), ('KEEP DRY', F(F_ARIBLK, 9), CREAM + (255,), 1.2)]
    xr = 1007
    for s, f, col, tr in reversed(items):
        w = tw(d, s, f, tr)
        tracked(d, xr - w, 198, s, f, col, tracking=tr)
        xr -= w + 8
        if xr > 640:
            d.ellipse((xr - 3, 194.5, xr, 197.7), fill=ORANGE + (255,))
            xr -= 8
    tracked(d, 50, 212, 'MODEL SH-BOX DRY VAN SEMI-TRAILER   |   3 AXLES   |   AIR SUSPENSION   |   13.6 m BOX BODY',
            F(F_ARIBLK, 5.5), (140, 176, 196, 255), tracking=0.7)

    out = add_noise(base.convert('RGB'), 2.0, 21)
    out.save(os.path.join(OUT, 'livery_box_side.jpg'), quality=92, subsampling=0, optimize=True)
    print('livery_box_side.jpg', out.size, os.path.getsize(os.path.join(OUT, 'livery_box_side.jpg')))


def make_livery_reefer():
    src = Image.open(os.path.join(TEX_EXT, 'livery_side.jpg')).convert('RGB')
    out = src.resize((SIDE_W, SIDE_H), Image.Resampling.LANCZOS)
    out = out.filter(ImageFilter.UnsharpMask(radius=0.8, percent=45, threshold=2))
    out.save(os.path.join(OUT, 'livery_reefer_side.jpg'), quality=92, subsampling=0, optimize=True)
    print('livery_reefer_side.jpg', out.size, os.path.getsize(os.path.join(OUT, 'livery_reefer_side.jpg')))


# ============================================================================
# 2) 尾门品牌字标 1024x192（RGBA）
# ============================================================================
def make_rear_brand():
    # reefer：原 1280x240 降采样
    src = Image.open(os.path.join(TEX_EXT, 'trailer_rear_brand.png')).convert('RGBA')
    src.resize((1024, 192), Image.Resampling.LANCZOS).save(os.path.join(OUT, 'rear_brand_reefer.png'), optimize=True)
    print('rear_brand_reefer.png 1024x192')

    # box：同版式，文案改为 BOX FREIGHT
    W, H = 1024, 192
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    im.alpha_composite(logo(84), (18, 30))
    d = ImageDraw.Draw(im)
    f_b = F(F_ARIBLK, 82)
    tracked(d, 118, 112, 'SHANHAI', f_b, NAVY + (255,), tracking=2.5)
    bw = tw(d, 'SHANHAI', f_b, 2.5)
    f_cn = F(F_CJK, 82)
    tracked(d, 118 + bw + 20, 110, '山海物流', f_cn, ORANGE + (255,), tracking=3)
    sub = 'BOX FREIGHT LOGISTICS  ·  山海快运  ·  SH-BOX 01  ·  KEEP DRY'
    f3 = F(F_CJK, 21.5)
    tracked(d, 122, 166, sub, f3, NAVY + (255,), tracking=2.4)
    im.save(os.path.join(OUT, 'rear_brand_box.png'), optimize=True)
    print('rear_brand_box.png', im.size)


# ============================================================================
# 3) 平板字标（RGBA）
# ============================================================================
def make_flatbed_decals():
    # 前挡板（透明底，奶油字 + 橙字；贴于深钢前挡板横梁）
    W, H = 1024, 160
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    im.alpha_composite(logo(64), (10, 44))
    d = ImageDraw.Draw(im)
    f_b = F(F_ARIBLK, 74)
    tracked(d, 92, 94, 'SHANHAI', f_b, CREAM + (255,), tracking=2)
    bw = tw(d, 'SHANHAI', f_b, 2)
    tracked(d, 92 + bw + 18, 92, '山海物流', F(F_CJK, 70), ORANGE + (255,), tracking=3)
    tracked(d, 94, 128, 'FLATBED FREIGHT  ·  平板货运  ·  13.0 m  ·  32 t', F(F_CJK, 24), CREAM + (255,), tracking=2)
    im.save(os.path.join(OUT, 'flatbed_headboard.png'), optimize=True)
    print('flatbed_headboard.png', im.size)

    # 侧梁字标（透明底）
    W, H = 1024, 96
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    im.alpha_composite(logo(46), (8, 25))
    d = ImageDraw.Draw(im)
    tracked(d, 66, 60, 'SHANHAI', F(F_ARIBLK, 42), CREAM + (255,), tracking=1.5)
    bw = tw(d, 'SHANHAI', F(F_ARIBLK, 42), 1.5)
    tracked(d, 66 + bw + 12, 58, '山海物流', F(F_CJK, 40), ORANGE + (255,), tracking=2)
    tracked(d, 68, 80, 'FLATBED FREIGHT · 平板运输 · SH-13F', F(F_CJK, 15), CREAM + (255,), tracking=2.2)
    im.save(os.path.join(OUT, 'flatbed_side_decal.png'), optimize=True)
    print('flatbed_side_decal.png', im.size)


# ============================================================================
# 4) 平板木地板：CC0 Poly Haven brown_planks_03 再调色（更浅、更旧、略去饱和）+ 法线
# ============================================================================
def make_wood():
    for src, dst in ((os.path.join(ARCH_TEX, 'plank_base.jpg'), 'wood_deck.jpg'),
                     (os.path.join(ARCH_TEX, 'plank_normal.jpg'), 'wood_deck_normal.jpg')):
        im = Image.open(src).convert('RGB')
        if dst == 'wood_deck.jpg':
            a = np.asarray(im).astype(np.float32) / 255.0
            # 提亮 + 去饱和一点 + 轻微暖色，像风吹日晒的平板木
            lum = a @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
            a = lum[..., None] * 0.28 + a * 0.72
            a = np.clip(a * 1.42 + 0.045, 0, 1)
            a[..., 0] *= 1.03
            a[..., 2] *= 0.93
            # 细颗粒磨损
            rng = np.random.default_rng(77)
            n = rng.normal(0, 0.028, a.shape[:2] + (1,)).astype(np.float32)
            a = np.clip(a + n, 0, 1)
            out = Image.fromarray((a * 255).astype(np.uint8), 'RGB')
            out.save(os.path.join(OUT, dst), quality=86, subsampling=1, optimize=True)
        else:
            im.save(os.path.join(OUT, dst), quality=88, subsampling=1, optimize=True)
        print(dst, im.size, os.path.getsize(os.path.join(OUT, dst)))


if __name__ == '__main__':
    make_livery_box()
    make_livery_reefer()
    make_rear_brand()
    make_flatbed_decals()
    make_wood()
    print('done ->', OUT)
