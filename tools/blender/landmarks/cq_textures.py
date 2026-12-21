# -*- coding: utf-8 -*-
"""Chongqing landmark kit -- procedural 2D textures (curtain wall, clock, signs, billboards, road lanes, mural).

Run with the workspace Pillow-enabled python BEFORE the Blender builders:
    python tools/blender/landmarks/cq_textures.py
Outputs -> tools/blender/landmarks/cq_tex/  (embedded into the GLBs by the cq_*.py builders).
Structural / graphic layers only (curtain-wall panes, road markings, sign lettering); all buildings come from
mint.gg CC0 / Megascans scan assets or lofted glass volumes with these PBR maps.
"""
import os, math, random, io
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'cq_tex')
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
os.makedirs(OUT, exist_ok=True)

FONT_HEI = r'C:\Windows\Fonts\simhei.ttf'
FONT_BD = r'C:\Windows\Fonts\msyhbd.ttc'
FONT_KAI = r'C:\Windows\Fonts\simkai.ttf'
FONT_DENG = r'C:\Windows\Fonts\Dengb.ttf'
ASPHALT = os.path.join(ROOT, 'tools', 'blender', 'logistics', 'textures_kit', 'asphalt_base.jpg')


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


def save(im, name, quality=90):
    p = os.path.join(OUT, name)
    if name.endswith('.png'):
        im.save(p)
    else:
        im.convert('RGB').save(p, quality=quality, subsampling=1)
    print('TEX', name, im.size, os.path.getsize(p))


# --------------------------------------------------------------------------- curtain wall (tileable)
def curtain_wall():
    W = 1024
    cols, rows = 14, 10
    px, py = W // cols, W // rows
    rng = random.Random(20261222)
    arr = np.zeros((W, W, 3), np.float32)
    emit = np.zeros((W, W, 3), np.float32)
    # reflection palette: deep teal -> sky cyan; per-pane variation
    for r in range(rows):
        # floor tint: upper floors catch more sky
        for c in range(cols):
            base = np.array([24, 86, 112], np.float32)
            sky = np.array([92, 150, 172], np.float32)
            rv = rng.random()
            t = 0.18 + 0.55 * (r / rows) + 0.22 * rng.random()
            col = base * (1 - t) + sky * t
            col *= (0.82 + 0.36 * rng.random())
            # a few silver reflective panes
            if rng.random() < 0.10:
                col = col * 0.5 + np.array([160, 185, 195], np.float32) * 0.5
            x0, y0 = c * px, r * py
            yy = np.linspace(0, 1, py)[:, None]
            xx = np.linspace(0, 1, px)[None, :]
            pane = np.ones((py, px, 3), np.float32) * col[None, None, :]
            # vertical sky gradient inside pane + soft diagonal sheen
            pane *= (0.78 + 0.46 * (1 - yy))[..., None]
            sheen = np.exp(-((xx * 0.8 + yy * 0.55 - (0.35 + 0.05 * (c % 3))) ** 2) / 0.02)
            pane += sheen[..., None] * np.array([42, 52, 58], np.float32) * (0.4 + 0.5 * rng.random())
            arr[y0:y0 + py, x0:x0 + px] = pane
            # lit windows (emission map)
            lit = rng.random()
            if lit < 0.19:
                warm = rng.random() < 0.84
                if warm:
                    e = np.array([255, 178, 92], np.float32) * (0.55 + 0.65 * rng.random())
                else:
                    e = np.array([205, 228, 255], np.float32) * (0.5 + 0.6 * rng.random())
                em = np.ones((py - 16, px - 10, 3), np.float32) * e[None, None, :]
                # interior gradient / slats
                gy = np.linspace(1.0, 0.55, py - 16)[:, None, None]
                gx = np.linspace(0.7, 1.0, px - 10)[None, :, None]
                if rng.random() < 0.35:
                    # half-drawn blind: top half brighter
                    gy = np.clip(gy * 1.2, 0, 1)
                emit[y0 + 8:y0 + py - 8, x0 + 5:x0 + px - 5] = em * gy * gx
    # spandrel bands (white horizontal lines at each floor)
    for r in range(rows):
        y0 = r * py
        band_h = 11
        shade = 196 + int(16 * math.sin(r * 1.7))
        arr[y0:y0 + band_h, :, :] = np.array([shade, shade + 3, shade + 6], np.float32)
        arr[y0 + band_h:y0 + band_h + 3, :, :] *= 0.42
        # thin warm light band on some floors in the emission map
        if r in (2, 7):
            emit[y0 + 2:y0 + 7, :, :] = np.array([255, 176, 96], np.float32) * 0.72
    # vertical mullions
    for c in range(cols):
        x0 = c * px
        arr[:, x0:x0 + 3, :] *= 0.22
        emit[:, x0:x0 + 3, :] = 0
        if c % 4 == 0:
            arr[:, x0 + 3:x0 + 7, :] = arr[:, x0 + 3:x0 + 7, :] * 0.35 + 150
    # white vertical fin every 4th mullion (subtle)
    # horizontal mullion mid-floor
    for r in range(rows):
        y0 = r * py + py // 2
        arr[y0:y0 + 2, :, :] *= 0.55
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    save(im, 'glass_base.jpg', 90)
    em = Image.fromarray(np.clip(emit, 0, 255).astype(np.uint8))
    save(em, 'glass_emit.jpg', 88)


# --------------------------------------------------------------------------- warm golden night emission for Raffles
def warm_emit():
    """Overwrite glass_emit.jpg with a warm orange/red/gold facade glow (whole curtain wall lit, bright
    horizontal floor bands + hot windows) -- the Raffles night signature seen in the reference photos."""
    W = 1024
    cols, rows = 14, 10
    px, py = W // cols, W // rows
    rng = random.Random(20261223)
    arr = np.zeros((W, W, 3), np.float32)
    pal = [(255, 104, 38), (246, 82, 28), (255, 122, 46), (232, 74, 27), (252, 96, 34)]
    for r in range(rows):
        tint = np.array(pal[r % len(pal)], np.float32)
        fb = 0.62 + 0.30 * math.sin(r * 1.85 + 0.6)
        x0, y0 = 0, r * py
        # full-floor warm wash with vertical gradient (brighter near the top of each floor)
        gy = np.linspace(1.08, 0.78, py)[:, None, None]
        arr[y0:y0 + py, :, :] = (tint[None, None, :] * fb * 0.80) * gy
        # glowing spandrel band at each floor line (reads as the bright horizontal banding)
        bcol = np.array([255, 142, 62], np.float32) * (0.82 + 0.22 * math.sin(r * 2.3))
        arr[y0:y0 + 11, :, :] = bcol[None, None, :]
        arr[y0 + 11:y0 + 15, :, :] = np.array([120, 34, 12], np.float32)
        for c in range(cols):
            xa = c * px
            # panel-level variation inside the warm wash
            v = rng.random()
            fac = 0.55 + 0.65 * rng.random()
            if v < 0.12:
                fac *= 0.34
            elif v > 0.90:
                fac *= 1.30
            arr[y0 + 15:y0 + py - 6, xa + 5:xa + px - 4, :] *= fac
            # hot yellow-amber windows
            if rng.random() < 0.24:
                wy = (255, 196, 112) if rng.random() < 0.7 else (255, 222, 160)
                arr[y0 + 20:y0 + py - 9, xa + 9:xa + px - 8, :] = np.array(wy, np.float32) * (0.80 + 0.25 * rng.random())
                # darker blind stripe at the top of some hot windows
                if rng.random() < 0.4:
                    arr[y0 + 20:y0 + 32, xa + 9:xa + px - 8, :] *= 0.55
    # vertical mullions (dark) + golden structural fins every 4th
    for c in range(cols):
        xa = c * px
        arr[:, xa:xa + 3, :] *= 0.12
        if c % 4 == 0:
            arr[:, xa + 3:xa + 8, :] = np.array([255, 152, 72], np.float32) * 0.82
    # subtle scan/window mullion mid-floor
    for r in range(rows):
        yy = r * py + py // 2
        arr[yy:yy + 2, :, :] *= 0.45
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    save(im, 'glass_emit.jpg', 90)


# --------------------------------------------------------------------------- clock face
def clock_face():
    S = 512
    im = Image.new('RGB', (S, S), (35, 33, 30))
    d = ImageDraw.Draw(im)
    cx = cy = S // 2
    d.ellipse([10, 10, S - 10, S - 10], fill=(208, 190, 150), outline=(74, 62, 42), width=16)
    d.ellipse([38, 38, S - 38, S - 38], fill=(244, 230, 192), outline=(120, 96, 56), width=6)
    d.ellipse([64, 64, S - 64, S - 64], outline=(160, 132, 80), width=2)
    # ticks
    for i in range(60):
        a = math.radians(i * 6 - 90)
        r1 = 206 if i % 5 else 192
        r2 = 222
        w = 4 if i % 15 == 0 else (3 if i % 5 == 0 else 1)
        d.line([cx + r1 * math.cos(a), cy + r1 * math.sin(a), cx + r2 * math.cos(a), cy + r2 * math.sin(a)],
               fill=(38, 34, 28), width=w)
    fnum = font(FONT_KAI, 54)
    for i, s in enumerate(['XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI']):
        a = math.radians(i * 30 - 90)
        tx = cx + 150 * math.cos(a); ty = cy + 150 * math.sin(a)
        bb = d.textbbox((0, 0), s, font=fnum)
        d.text((tx - (bb[2] - bb[0]) / 2 - bb[0], ty - (bb[3] - bb[1]) / 2 - bb[1]), s, font=fnum, fill=(30, 27, 22))
    # hands at 10:09
    for ang, ln, wd, col in [(math.radians(-60), 112, 13, (24, 22, 20)), (math.radians(54), 166, 9, (24, 22, 20)),
                             (math.radians(200), 176, 4, (150, 36, 26))]:
        d.line([cx, cy, cx + ln * math.cos(ang), cy + ln * math.sin(ang)], fill=col, width=wd)
        d.ellipse([cx + ln * math.cos(ang) - 8, cy + ln * math.sin(ang) - 8, cx + ln * math.cos(ang) + 8, cy + ln * math.sin(ang) + 8], fill=col)
    d.ellipse([cx - 17, cy - 17, cx + 17, cy + 17], fill=(158, 116, 48), outline=(60, 46, 22), width=3)
    save(im, 'clock_face.png')


# --------------------------------------------------------------------------- inscription plaque (vertical)
def jfb_inscription():
    W, H = 256, 1024
    rng = random.Random(7)
    arr = np.zeros((H, W, 3), np.float32)
    base = np.array([122, 100, 78], np.float32)
    noise = np.array(Image.effect_noise((W, H), 26)).astype(np.float32)[..., None]
    arr[:] = base[None, None, :] + noise * 0.5
    arr *= (np.linspace(1.08, 0.86, H)[:, None, None])
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    d.rectangle([10, 10, W - 11, H - 11], outline=(190, 158, 88), width=4)
    d.rectangle([20, 20, W - 21, H - 21], outline=(96, 76, 48), width=2)
    f = font(FONT_KAI, 128)
    chars = '人民解放纪念碑'
    for i, ch in enumerate(chars):
        bb = d.textbbox((0, 0), ch, font=f)
        x = (W - (bb[2] - bb[0])) / 2 - bb[0]
        y = 54 + i * 128 + (128 - (bb[3] - bb[1])) / 2 - bb[1]
        for dx, dy in [(-2, 0), (2, 0), (0, -2), (0, 2)]:
            d.text((x + dx, y + dy), ch, font=f, fill=(84, 56, 18))
        d.text((x, y), ch, font=f, fill=(238, 202, 112))
    save(im, 'jfb_inscription.png')


# --------------------------------------------------------------------------- sign helpers
def _grad(w, h, c0, c1, horizontal=False):
    c0 = np.array(c0, np.float32); c1 = np.array(c1, np.float32)
    t = np.linspace(0, 1, w if horizontal else h, dtype=np.float32)
    if horizontal:
        t = t[None, :, None]
    else:
        t = t[:, None, None]
    a = c0 * (1 - t) + c1 * t
    if horizontal:
        a = np.broadcast_to(a, (h, w, 3)).copy()
    else:
        a = np.broadcast_to(a, (h, w, 3)).copy()
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def _glow_text(im, xy, text, f, fill, glow=None, glow_r=10, anchor='mm'):
    layer = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    if glow:
        ld.text(xy, text, font=f, fill=glow + (255,), anchor=anchor)
        layer = layer.filter(ImageFilter.GaussianBlur(glow_r))
        im.paste(Image.alpha_composite(im.convert('RGBA'), layer).convert('RGB'), (0, 0))
    d = ImageDraw.Draw(im)
    d.text(xy, text, font=f, fill=fill, anchor=anchor)


def sign_board(name, text, sub, w=1024, h=256, bg=(46, 14, 10), bg2=(22, 8, 6), fg=(248, 206, 118), accent=(190, 40, 26),
               border=True, glow=None, kai=False, size=None):
    im = _grad(w, h, bg, bg2, horizontal=False)
    d = ImageDraw.Draw(im)
    # subtle wood/brush streaks
    rng = random.Random(sum(map(ord, text)) + w)
    for _ in range(60):
        y = rng.randrange(h); x = rng.randrange(w); ln = rng.randrange(20, 140)
        d.line([x, y, x + ln, y], fill=tuple(min(255, int(c + rng.randrange(-14, 18))) for c in bg), width=1)
    if border:
        d.rectangle([8, 8, w - 9, h - 9], outline=accent, width=6)
        d.rectangle([18, 18, w - 19, h - 19], outline=(222, 172, 88), width=2)
    fs = size or int(h * 0.56)
    f = font(FONT_KAI if kai else FONT_BD, fs)
    tw = d.textbbox((0, 0), text, font=f)
    while tw[2] - tw[0] > w - 90 and fs > 20:
        fs -= 4; f = font(FONT_KAI if kai else FONT_BD, fs); tw = d.textbbox((0, 0), text, font=f)
    ty = int(h * (0.43 if sub else 0.50))
    _glow_text(im, (w // 2, ty), text, f, fg, glow, 12)
    if sub:
        f2 = font(FONT_HEI, int(h * 0.16))
        d = ImageDraw.Draw(im)
        d.text((w // 2, int(h * 0.80)), sub, font=f2, fill=(238, 214, 170), anchor='mm')
    save(im, name)


def sign_liziba():
    # green station sign: white text + line-2 logo dot
    w, h = 1024, 256
    im = _grad(w, h, (18, 122, 78), (6, 92, 58))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, 22], fill=(238, 238, 230))
    d.rectangle([0, h - 20, w, h], fill=(238, 238, 230))
    d.rectangle([12, 32, w - 13, h - 33], outline=(245, 245, 235), width=5)
    d.ellipse([36, 58, 136, 158], fill=(245, 245, 235))
    d.text((86, 108), '2', font=font(FONT_BD, 68), fill=(16, 110, 72), anchor='mm')
    d.text((168, 86), '李子坝站', font=font(FONT_BD, 92), fill=(250, 250, 242), anchor='lm')
    d.text((172, 170), 'LIZIBA  STATION', font=font(FONT_DENG, 48), fill=(250, 250, 242), anchor='lm')
    d.text((868, 92), 'CRT', font=font(FONT_BD, 54), fill=(245, 235, 190), anchor='mm')
    d.text((868, 158), '轨道交通', font=font(FONT_HEI, 38), fill=(230, 240, 232), anchor='mm')
    save(im, 'sign_liziba.png')

    # vertical station blade sign (green with vertical characters)
    im = Image.new('RGB', (256, 1024), (10, 104, 68))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 256, 18], fill=(240, 240, 232)); d.rectangle([0, 1006, 256, 1024], fill=(240, 240, 232))
    d.rectangle([14, 32, 241, 991], outline=(245, 245, 235), width=5)
    d.ellipse([52, 56, 204, 208], fill=(245, 245, 235)); d.text((128, 132), '2', font=font(FONT_BD, 116), fill=(16, 110, 72), anchor='mm')
    for i, ch in enumerate('李子坝站'):
        d.text((128, 300 + i * 152), ch, font=font(FONT_BD, 122), fill=(252, 252, 244), anchor='mm')
    d.text((128, 940), 'LIZIBA', font=font(FONT_DENG, 48), fill=(252, 252, 244), anchor='mm')
    save(im, 'sign_liziba_vertical.png')


def sign_raffles():
    w, h = 1024, 256
    im = _grad(w, h, (10, 22, 36), (4, 10, 18))
    d = ImageDraw.Draw(im)
    d.rectangle([10, 10, w - 11, h - 11], outline=(212, 178, 104), width=4)
    d.text((w // 2, 88), '来福士广场', font=font(FONT_BD, 96), fill=(246, 230, 190), anchor='mm')
    d.text((w // 2, 174), 'RAFFLES  CITY  CHONGQING', font=font(FONT_DENG, 46), fill=(224, 208, 168), anchor='mm')
    d.line([120, 204, w - 120, 204], fill=(196, 160, 86), width=3)
    save(im, 'sign_raffles.png')
    im = _grad(768, 256, (8, 76, 82), (4, 40, 52))
    d = ImageDraw.Draw(im)
    d.rectangle([8, 8, 759, 247], outline=(236, 232, 212), width=5)
    d.text((384, 86), '朝天门码头', font=font(FONT_BD, 92), fill=(248, 244, 226), anchor='mm')
    d.text((384, 170), 'CHAOTIANMEN  PIER', font=font(FONT_DENG, 48), fill=(228, 236, 228), anchor='mm')
    save(im, 'sign_chaotianmen.png')
    # tall vertical blade with gold characters
    im = _grad(200, 800, (128, 26, 20), (58, 12, 10))
    d = ImageDraw.Draw(im)
    d.rectangle([7, 7, 192, 792], outline=(236, 196, 112), width=5)
    for i, ch in enumerate('来福士'):
        d.text((100, 150 + i * 190), ch, font=font(FONT_KAI, 130), fill=(250, 218, 140), anchor='mm')
    d.text((100, 710), 'RAFFLES', font=font(FONT_DENG, 34), fill=(244, 222, 180), anchor='mm')
    save(im, 'sign_raffles_vertical.png')


def sign_hongyadong():
    sign_board('sign_hongyadong.png', '洪崖洞', 'HONGYADONG · 嘉陵江畔', 1024, 256, (96, 20, 12), (38, 8, 6), (255, 220, 130), (214, 154, 62), glow=(255, 140, 40), kai=True)
    sign_board('sign_hotpot.png', '重庆老火锅', 'CHONGQING HOTPOT', 768, 256, (120, 16, 10), (46, 8, 6), (255, 214, 128), (240, 100, 40), glow=(255, 80, 20))
    sign_board('sign_bayu.png', '巴渝人家', 'BAYU  RESTAURANT', 768, 256, (64, 30, 12), (26, 12, 6), (255, 206, 108), (196, 126, 48), glow=(255, 130, 30), kai=True)
    sign_board('sign_xiaomian.png', '山城小面', 'CHONGQING  NOODLES', 640, 192, (108, 60, 14), (42, 22, 8), (255, 232, 172), (210, 150, 60), glow=(255, 150, 40))
    # tall vertical blade "洪崖洞"
    im = _grad(240, 960, (102, 22, 12), (44, 10, 6))
    d = ImageDraw.Draw(im)
    d.rectangle([8, 8, 231, 951], outline=(238, 190, 96), width=6)
    d.rectangle([20, 20, 219, 939], outline=(150, 100, 40), width=2)
    for i, ch in enumerate('洪崖洞'):
        bb = d.textbbox((0, 0), ch, font=font(FONT_KAI, 176))
        d.text((120, 190 + i * 235), ch, font=font(FONT_KAI, 176), fill=(255, 220, 132), anchor='mm')
    d.text((120, 868), 'HONGYADONG', font=font(FONT_DENG, 34), fill=(246, 214, 160), anchor='mm')
    save(im, 'sign_hyd_vertical.png')


def sign_jfb():
    # neon screen 1: Liberation Monument pedestrian street
    w, h = 1024, 512
    im = _grad(w, h, (38, 18, 112), (8, 140, 180), horizontal=True)
    d = ImageDraw.Draw(im)
    # skyline bars
    rng = random.Random(21)
    for i in range(28):
        bw = rng.randrange(16, 44); bh = rng.randrange(40, 190); x = i * 38 - 10
        col = (int(40 + rng.randrange(60)), int(40 + rng.randrange(60)), int(90 + rng.randrange(80)))
        d.rectangle([x, h - bh, x + bw, h], fill=col)
    _glow_text(im, (w // 2, 150), '解放碑步行街', font(FONT_BD, 132), (255, 240, 200), glow=(255, 60, 160), glow_r=18)
    _glow_text(im, (w // 2, 300), 'JIEFANGBEI  ·  CHONGQING', font(FONT_DENG, 58), (180, 248, 255), glow=(0, 200, 255), glow_r=12)
    _glow_text(im, (w // 2, 408), '山城夜景  8D 魔幻之都', font(FONT_BD, 66), (255, 214, 120), glow=(255, 120, 20), glow_r=12)
    # LED scanline overlay
    arr = np.array(im).astype(np.float32)
    arr[::6, :, :] *= 0.72; arr[:, ::5, :] *= 0.86
    save(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), 'billboard_jfb_1.png')

    # billboard 2: hotpot / city neon
    im = _grad(w, h, (148, 14, 22), (52, 6, 40), horizontal=True)
    d = ImageDraw.Draw(im)
    for r in range(6):
        d.ellipse([30 + r * 14, 40 + r * 14, w - 30 - r * 14, h - 40 - r * 14], outline=(255, int(90 + r * 18), 40), width=3)
    _glow_text(im, (w // 2, 150), '重庆火锅', font(FONT_BD, 168), (255, 238, 180), glow=(255, 60, 20), glow_r=20)
    _glow_text(im, (w // 2, 310), '老字号 · 麻辣鲜香', font(FONT_BD, 72), (255, 225, 170), glow=(255, 80, 10), glow_r=10)
    _glow_text(im, (w // 2, 420), 'CHONGQING  HOTPOT  SINCE  1982', font(FONT_DENG, 44), (255, 236, 200))
    arr = np.array(im).astype(np.float32); arr[::6, :, :] *= 0.75; arr[:, ::5, :] *= 0.88
    save(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), 'billboard_jfb_2.png', 88)

    # billboard 3: vertical neon for street
    w2, h2 = 384, 1024
    im = _grad(w2, h2, (10, 56, 96), (8, 16, 44), horizontal=False)
    d = ImageDraw.Draw(im)
    d.rectangle([10, 10, w2 - 11, h2 - 11], outline=(96, 236, 255), width=6)
    for i, ch in enumerate('观音桥'):
        _glow_text(im, (w2 // 2, 210 + i * 220), ch, font(FONT_BD, 190), (250, 250, 255), glow=(0, 190, 255), glow_r=16)
    d.text((w2 // 2, 880), 'GUANYINQIAO', font=font(FONT_DENG, 48), fill=(240, 220, 140), anchor='mm')
    d.text((w2 // 2, 940), '重庆 · 商圈', font=font(FONT_BD, 48), fill=(255, 212, 130), anchor='mm')
    save(im, 'billboard_jfb_3.png')

    # street name board
    sign_board('sign_jiefangbei.png', '解放碑步行街', 'JIEFANGBEI  PEDESTRIAN  STREET', 1024, 256, (24, 34, 52), (10, 16, 28), (244, 236, 210), (190, 160, 86), glow=(120, 180, 255))


def sign_interchange():
    # green highway guide boards
    def board(name, title, en, rows, w=1024, h=512, arrow='up'):
        im = _grad(w, h, (10, 118, 76), (6, 92, 60))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([8, 8, w - 9, h - 9], radius=22, outline=(246, 248, 238), width=8)
        d.text((44, 62), title, font=font(FONT_BD, 88), fill=(252, 252, 246))
        d.text((48, 166), en, font=font(FONT_DENG, 44), fill=(238, 246, 236))
        d.line([36, 232, w - 36, 232], fill=(244, 246, 236), width=4)
        y = 270
        for (cn, en2, ar) in rows:
            if ar == 'up':
                d.polygon([(70, y - 16), (100, y - 66), (130, y - 16)], fill=(250, 250, 244))
                d.rectangle([88, y - 20, 112, y + 46], fill=(250, 250, 244))
            elif ar == 'right':
                d.polygon([(60, y - 16), (118, y - 16), (118, y - 46), (168, y + 6), (118, y + 58), (118, y + 28), (60, y + 28)], fill=(250, 250, 244))
            else:
                d.polygon([(160, y - 16), (102, y - 16), (102, y - 46), (52, y + 6), (102, y + 58), (102, y + 28), (160, y + 28)], fill=(250, 250, 244))
            d.text((190, y - 24), cn, font=font(FONT_BD, 60), fill=(252, 252, 246))
            d.text((190, y + 36), en2, font=font(FONT_DENG, 30), fill=(228, 240, 230))
            y += 104
        save(im, name)

    board('sign_hjw_1.png', '黄桷湾立交', 'HUANGJUEWAN  INTERCHANGE', [
        ('弹子石 · 南岸', 'DANZISHI · NAN’AN', 'up'),
        ('江北机场 · 茶园', 'JIANGbei AIRPORT · CHAYUAN', 'right')], 1024, 512)
    board('sign_hjw_2.png', '盘龙立交', 'PANLONG  INTERCHANGE', [
        ('朝天门 · 解放碑', 'CHAOTIANMEN · JIEFANGBEI', 'up'),
        ('大佛寺大桥 · 广阳岛', 'DAFOSI BRIDGE · GUANGYANG ISLAND', 'left')], 1024, 512)
    board('sign_hjw_3.png', '黄桷湾立交', 'HUANGJUEWAN INTERCHANGE', [
        ('前方 500 m', '500 m AHEAD', 'up')], 768, 384)


def mural_liziba():
    W, H = 1024, 512
    rng = random.Random(44)
    arr = np.zeros((H, W, 3), np.float32)
    # warm multi-color mural background blobs
    cols = [(238, 90, 58), (246, 176, 54), (64, 170, 170), (232, 92, 150), (80, 110, 196), (242, 226, 192), (52, 150, 94)]
    for i in range(34):
        c = cols[i % len(cols)]
        x, y = rng.randrange(W), rng.randrange(H)
        rw, rh = rng.randrange(80, 290), rng.randrange(60, 230)
        yy, xx = np.ogrid[:H, :W]
        m = ((xx - x) / rw) ** 2 + ((yy - y) / rh) ** 2 < 1
        arr[m] = np.array(c, np.float32) * (0.82 + 0.2 * rng.random())
    arr = np.clip(arr, 0, 255)
    im = Image.fromarray(arr.astype(np.uint8)).filter(ImageFilter.GaussianBlur(4))
    d = ImageDraw.Draw(im, 'RGBA')
    # painted wave bands
    for k in range(6):
        pts = [(x, 350 + k * 22 + int(28 * math.sin(x / 70.0 + k)) ) for x in range(0, W + 20, 20)]
        d.line(pts, fill=(20 + k * 14, 30 + k * 8, 66 + k * 10, 210), width=14)
    _glow_text(im, (W // 2, 150), '李子坝', font(FONT_KAI, 200), (255, 250, 232), glow=(20, 20, 40), glow_r=14)
    _glow_text(im, (W // 2, 330), '轻轨穿楼', font(FONT_BD, 140), (255, 228, 100), glow=(150, 30, 10), glow_r=14)
    d = ImageDraw.Draw(im)
    d.text((W // 2, 448), 'LIZIBA  ·  CHONGQING  ·  LIGHT RAIL THROUGH THE BUILDING', font=font(FONT_DENG, 36), fill=(250, 244, 224), anchor='mm')
    arr = np.array(im).astype(np.float32); arr[::5, :, :] *= 0.86
    save(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), 'mural_liziba.jpg', 88)


# --------------------------------------------------------------------------- road lane textures
def _asphalt_base(w, h, seed=3):
    if os.path.exists(ASPHALT):
        a = Image.open(ASPHALT).convert('RGB').resize((512, 512), Image.LANCZOS)
        tile = np.array(a).astype(np.float32)
        reps_y, reps_x = h // 512 + 1, w // 512 + 1
        full = np.tile(tile, (reps_y, reps_x, 1))[:h, :w]
    else:
        full = np.full((h, w, 3), 52, np.float32)
    rng = np.random.default_rng(seed)
    full = full * 0.95 + rng.normal(0, 5, (h, w, 1)).astype(np.float32)
    return full


def road_tex(name, kind):
    """u across the road width (0..1), v along the road (1 tile = 24 m)."""
    W, H = 1024, 1024
    arr = _asphalt_base(W, H)
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    rng = random.Random(11)

    def dashed(x, col, w=12, dash=170, gap=170, off=0):
        y = -off
        while y < H:
            d.rectangle([x - w // 2, y, x + w // 2, y + dash], fill=col)
            y += dash + gap

    def solid(x, col, w=12):
        d.rectangle([x - w // 2, 0, x + w // 2, H], fill=col)

    white = (228, 228, 214); yellow = (236, 190, 44)
    if kind == 'hwy':
        # 4 lanes + hard shoulders (2 each direction): edges, double yellow centre, dashed whites
        solid(int(W * 0.035), white, 12); solid(int(W * 0.965), white, 12)
        solid(int(W * 0.475), yellow, 12); solid(int(W * 0.525), yellow, 12)
        dashed(int(W * 0.245), white, 12); dashed(int(W * 0.755), white, 12)
    elif kind == 'two':
        solid(int(W * 0.06), white, 14); solid(int(W * 0.94), white, 14)
        dashed(int(W * 0.50), white, 14, 190, 190)
    elif kind == 'one':
        solid(int(W * 0.08), white, 14); solid(int(W * 0.92), white, 14)
    elif kind == 'arterial':
        solid(int(W * 0.045), white, 12); solid(int(W * 0.955), white, 12)
        solid(int(W * 0.48), yellow, 10); solid(int(W * 0.52), yellow, 10)
        dashed(int(W * 0.25), white, 12); dashed(int(W * 0.75), white, 12)
    # wear: darken over lines randomly
    a = np.array(im).astype(np.float32)
    wear = np.random.default_rng(9).normal(0, 1, (H, W))
    m = wear < -1.4
    a[m] *= 0.72
    # tyre tracks (subtle darker bands)
    for cx in np.linspace(0.1, 0.9, 6):
        g = np.exp(-((np.arange(W) - cx * W) / 26.0) ** 2)
        a *= (1 - 0.10 * g)[None, :, None]
    save(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), name, 88)


def main():
    curtain_wall()
    warm_emit()
    clock_face()
    jfb_inscription()
    sign_liziba()
    sign_raffles()
    sign_hongyadong()
    sign_jfb()
    sign_interchange()
    mural_liziba()
    road_tex('road_hwy.jpg', 'hwy')
    road_tex('road_two.jpg', 'two')
    road_tex('road_one.jpg', 'one')
    road_tex('road_arterial.jpg', 'arterial')
    print('ALL TEXTURES DONE ->', OUT)


if __name__ == '__main__':
    main()
