#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
make_textures.py — 公路物流园套件贴图准备（CC0 裁切/调色 + 自绘招牌/卷帘门/集装箱涂装/面板）。

Run:  <bundled python> tools/blender/logistics/make_textures.py
Outputs: tools/blender/logistics/textures/  (full maps for assemblies)
         tools/blender/logistics/textures_kit/ (512px maps for standalone kit GLBs)
         tools/blender/logistics/texture_sources.json
CC0 sources: Poly Haven castle..., corrugated_iron_02, concrete_wall_007, asphalt_04,
brown_planks_03, ambientCG — all CC0 1.0, read from assets/external/textures/.
"""
import json
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SRC = ROOT / "assets" / "external" / "textures"
OUT = HERE / "textures"
OUT_KIT = HERE / "textures_kit"
OUT.mkdir(exist_ok=True)
OUT_KIT.mkdir(exist_ok=True)

FONT_KAI = r"C:\Windows\Fonts\simkai.ttf"
FONT_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"
FONT_HEI = r"C:\Windows\Fonts\simhei.ttf"
FONT_SONG = r"C:\Windows\Fonts\simsun.ttc"
FONT_IMPACT = r"C:\Windows\Fonts\impact.ttf"

NAVY = (14, 38, 70)
NAVY_D = (9, 24, 46)
ORANGE = (238, 118, 34)
ORANGE_L = (255, 150, 62)
WHITE = (245, 247, 250)
LBLUE = (158, 196, 228)

sources = {}


def font(path, size):
    return ImageFont.truetype(path, size)


def read_rgb(path, size=None):
    im = Image.open(path).convert("RGB")
    if size and im.size != (size, size):
        im = im.resize((size, size), Image.LANCZOS)
    return np.asarray(im).astype(np.float32) / 255.0


def write_rgb(arr, name, quality=86, kit=True, kit_size=512):
    a = np.clip(arr, 0.0, 1.0)
    im = Image.fromarray((a * 255.0 + 0.5).astype(np.uint8), "RGB")
    im.save(OUT / name, quality=quality, subsampling=1, optimize=True)
    if kit:
        w, h = im.size
        if max(w, h) > kit_size:
            s = kit_size / float(max(w, h))
            im2 = im.resize((max(1, int(round(w * s))), max(1, int(round(h * s)))), Image.LANCZOS)
        else:
            im2 = im
        im2.save(OUT_KIT / name, quality=min(quality, 82), subsampling=1, optimize=True)
    return im.size


def write_pil(im, name, quality=88, kit=True, kit_size=512):
    im.save(OUT / name, quality=quality, subsampling=1, optimize=True)
    if kit:
        w, h = im.size
        if max(w, h) > kit_size:
            s = kit_size / float(max(w, h))
            im2 = im.resize((max(1, int(round(w * s))), max(1, int(round(h * s)))), Image.LANCZOS)
        else:
            im2 = im
        im2.save(OUT_KIT / name, quality=min(quality, 84), subsampling=1, optimize=True)


def luminance(a):
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


def vnoise(size, cells, seed, octaves=4, persistence=0.5):
    rng = np.random.default_rng(seed)
    out = np.zeros((size, size), np.float32); amp, tot = 1.0, 0.0
    for o in range(octaves):
        c = max(2, cells * (2 ** o))
        g = rng.random((c + 1, c + 1)).astype(np.float32)
        xs = np.linspace(0, c, size, endpoint=False); ys = np.linspace(0, c, size, endpoint=False)
        xi = xs.astype(int); yi = ys.astype(int)
        xf = (xs - xi)[None, :]; yf = (ys - yi)[:, None]
        xf = xf * xf * (3 - 2 * xf); yf = yf * yf * (3 - 2 * yf)
        a = g[yi][:, xi]; b = g[yi][:, (xi + 1) % c]; c2 = g[(yi + 1) % c][:, xi]; d = g[(yi + 1) % c][:, (xi + 1) % c]
        v = (a * (1 - xf) + b * xf) * (1 - yf) + (c2 * (1 - xf) + d * xf) * yf
        out += amp * v; tot += amp; amp *= persistence
    return out / tot


def height_to_normal(h, strength=2.0):
    dx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * 0.5
    dy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * 0.5
    nx = -dx * strength; ny = dy * strength; nz = np.ones_like(h)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    n = np.stack([nx / ln, ny / ln, nz / ln], axis=-1)
    return n * 0.5 + 0.5


def grain_overlay(im, amount=5, seed=3):
    rng = np.random.default_rng(seed)
    a = np.asarray(im.convert("RGB")).astype(np.float32)
    n = rng.normal(0, amount, (a.shape[0], a.shape[1], 1)).astype(np.float32)
    return Image.fromarray(np.clip(a + n, 0, 255).astype(np.uint8), "RGB")


# --------------------------------------------------------------------------- CC0 / corrugated derivatives
def load_corrugated(size=1024):
    folder = SRC / "corrugated_iron_02"
    diff = read_rgb(folder / "corrugated_iron_02_diff_2k.jpg", size)
    nor = read_rgb(folder / "corrugated_iron_02_nor_dx_2k.jpg", size)
    rough = read_rgb(folder / "corrugated_iron_02_rough_2k.jpg", size)
    nor[..., 1] = 1.0 - nor[..., 1]
    l = luminance(diff)
    ln = np.clip((l - float(l.mean())) / (float(l.std()) + 1e-6) * 0.20 + 0.54, 0.0, 1.0)
    return ln, nor, rough


def write_corr_set(prefix, tint, ln, nor, rough, bright=1.0, metal=0.12, size=1024, rough_mul=0.8):
    col = np.array(tint, np.float32)[None, None, :] * (0.60 + 0.55 * ln[..., None]) * bright
    col = np.clip(col, 0, 1)
    write_rgb(col, f"{prefix}_base.jpg", 86)
    write_rgb(nor, f"{prefix}_normal.jpg", 82)
    r = np.asarray(Image.fromarray((np.clip(rough[..., 0] * rough_mul + 0.12, 0, 1) * 255).astype(np.uint8)).resize((512, 512), Image.LANCZOS)).astype(np.float32) / 255.0
    orm = np.stack([np.ones_like(r) * 0.9, r, np.full_like(r, metal)], axis=-1)
    write_rgb(orm, f"{prefix}_orm.jpg", 80, kit_size=256)
    sources[prefix] = {"kind": "CC0 Poly Haven corrugated_iron_02 (luminance re-tinted)", "set": "corrugated_iron_02",
                       "license": "CC0 1.0", "url": "https://polyhaven.com/a/corrugated_iron_02"}


def prepare_pbr(prefix, tex, size=1024, tint=None, desat=0.0, bright=1.0, contrast=1.0, metal=0.0, rough_bias=0.0):
    folder = SRC / tex
    sfx = "2k" if (folder / f"{tex}_diff_2k.jpg").exists() else "1k"
    diff = read_rgb(folder / f"{tex}_diff_{sfx}.jpg", size)
    nor = read_rgb(folder / f"{tex}_nor_dx_{sfx}.jpg", size)
    rough = read_rgb(folder / f"{tex}_rough_{sfx}.jpg", size)
    nor[..., 1] = 1.0 - nor[..., 1]
    if desat > 0:
        l = luminance(diff)[..., None]
        diff = diff * (1 - desat) + l * desat
    if tint is not None:
        diff = diff * np.array(tint, np.float32)
    diff = np.clip(((diff - 0.5) * contrast + 0.5) * bright, 0, 1)
    if rough_bias:
        rough = np.clip(rough + rough_bias, 0.05, 1)
    g = np.asarray(Image.fromarray((np.clip(rough[..., 0], 0, 1) * 255).astype(np.uint8)).resize((512, 512), Image.LANCZOS)).astype(np.float32) / 255.0
    ao_path = folder / f"{tex}_ao_{sfx}.jpg"
    if ao_path.exists():
        ao = np.asarray(Image.open(ao_path).convert("RGB").resize((512, 512), Image.LANCZOS)).astype(np.float32)[..., 0] / 255.0
        ao = 0.45 + 0.55 * ao
    else:
        ao = np.ones((512, 512), np.float32)
    orm = np.stack([ao, g, np.full_like(ao, metal)], axis=-1)
    write_rgb(diff, f"{prefix}_base.jpg", 86)
    write_rgb(nor, f"{prefix}_normal.jpg", 82)
    write_rgb(orm, f"{prefix}_orm.jpg", 80, kit_size=256)
    sources[prefix] = {"kind": "CC0 Poly Haven", "set": tex, "license": "CC0 1.0", "url": f"https://polyhaven.com/a/{tex}"}


def make_white_panel(size=1024):
    """White ACM / insulated metal wall panel: 3 vertical panels per tile, seams + light grime."""
    rng = np.random.default_rng(31)
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    u = xx / size; v = yy / size
    seams = np.zeros((size, size), np.float32)
    for k in range(1, 3):
        seams += np.exp(-((u - k / 3.0) * size / 2.2) ** 2)
    seams += 0.55 * np.exp(-((v - 0.5) * size / 2.4) ** 2)        # horizontal panel joint
    seams += 0.8 * np.exp(-((v - 0.004) * size / 2.6) ** 2)
    n1 = vnoise(size, 5, 32, 4); n2 = vnoise(size, 44, 33, 3)
    streak = np.asarray(Image.fromarray((vnoise(size, 18, 35, 2) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.5))).astype(np.float32) / 255.0
    streak = np.clip((streak - 0.52) * 3.0, 0, 1)
    base = np.array([0.775, 0.785, 0.79], np.float32)[None, None, :] * (0.93 + 0.10 * n1[..., None]) * (0.965 + 0.05 * n2[..., None])
    base = base * (1 - 0.075 * streak[..., None] * (0.5 + 0.5 * v[..., None]))
    base = base * (1 - 0.30 * np.clip(seams, 0, 1)[..., None])
    write_rgb(np.clip(base, 0, 1), "white_panel_base.jpg", 86)
    h = 1.0 - np.clip(seams, 0, 1) * 0.95 - 0.08 * n2
    write_rgb(height_to_normal(h, 5.0), "white_panel_normal.jpg", 82)
    rough = np.clip(0.42 + 0.16 * streak + 0.18 * np.clip(seams, 0, 1) + 0.08 * (n1 - 0.5), 0.2, 0.9)
    ao = np.clip(1.0 - 0.45 * np.clip(seams, 0, 1), 0, 1)
    orm = np.stack([ao, rough, np.full_like(rough, 0.15)], axis=-1)
    write_rgb(orm, "white_panel_orm.jpg", 80, kit_size=256)
    sources["white_panel"] = {"kind": "procedural (numpy/Pillow): ACM panel with seams, grime", "license": "project original"}


def make_hazard(name="hazard.jpg", size=512, a=(0.95, 0.70, 0.04), b=(0.045, 0.05, 0.055)):
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    s = ((xx + yy) / 64.0) % 1.0
    col = np.where((s < 0.5)[..., None], np.array(a, np.float32), np.array(b, np.float32))
    n = vnoise(size, 40, 5, 3)[..., None]
    write_rgb(np.clip(col * (0.82 + 0.32 * n), 0, 1), name, 84, kit_size=256)
    sources["hazard"] = {"kind": "procedural (numpy/Pillow)", "license": "project original"}


# --------------------------------------------------------------------------- typography helpers
def tsize(draw, txt, f):
    bb = draw.textbbox((0, 0), txt, font=f)
    return bb[2] - bb[0], bb[3] - bb[1], bb[0], bb[1]


def text_at(draw, x, y, txt, f, fill, anchor="la", shadow=None, s_off=3):
    """anchor: l/m/r + a/m/s/b (PIL anchor) -> draw text with optional shadow."""
    if shadow:
        draw.text((x + s_off, y + s_off), txt, font=f, fill=shadow, anchor=anchor)
    draw.text((x, y), txt, font=f, fill=fill, anchor=anchor)


def fit_font(draw, txt, path, max_w, start, min_size=18):
    s = start
    while s > min_size:
        f = font(path, s)
        if tsize(draw, txt, f)[0] <= max_w:
            return f, s
        s -= 2
    return font(path, min_size), min_size


def draw_logo(d, cx, cy, size, navy=False, orange=ORANGE):
    """Shanhai 'mountain + sun + waves' emblem."""
    s = size / 2.0
    # sun
    d.ellipse([cx + s * 0.12, cy - s * 0.80, cx + s * 0.62, cy - s * 0.30], fill=orange)
    # mountains
    mcol = WHITE if navy else NAVY
    d.polygon([(cx - s * 0.86, cy + s * 0.30), (cx - s * 0.34, cy - s * 0.48), (cx + s * 0.02, cy + s * 0.12), (cx + s * 0.22, cy - s * 0.14), (cx + s * 0.84, cy + s * 0.30)], fill=mcol)
    # snow cut on main peak
    d.polygon([(cx - s * 0.34, cy - s * 0.48), (cx - s * 0.18, cy - s * 0.22), (cx - s * 0.28, cy - s * 0.14), (cx - s * 0.40, cy - s * 0.26)], fill=ORANGE if navy else LBLUE)
    # waves
    wcol = (70, 150, 205) if navy else (24, 92, 150)
    for k in range(3):
        yy = cy + s * (0.44 + 0.17 * k)
        pts = []
        for i in range(41):
            xx = cx - s * 0.86 + 1.72 * s * i / 40.0
            pts.append((xx, yy + 0.075 * s * (1 if (i // 5 + k) % 2 == 0 else -1) * (0.5 + 0.5 * np.sin(i / 5.0 * np.pi))))
        d.line(pts, fill=wcol if k else orange, width=max(3, int(size * 0.045)), joint="curve")


def navy_canvas(W, H, top=(17, 42, 78), bot=(8, 22, 42), accent=True, seed=1):
    im = Image.new("RGB", (W, H), top)
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / (H - 1)
        c = tuple(int(top[k] * (1 - t) + bot[k] * t) for k in range(3))
        d.line([(0, y), (W, y)], fill=c)
    # faint diagonal sheen bands
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ds = ImageDraw.Draw(sh)
    rng = np.random.default_rng(seed)
    for _ in range(5):
        x0 = int(rng.integers(-W // 4, W))
        wd = int(rng.integers(W // 30, W // 10))
        ds.polygon([(x0, 0), (x0 + wd, 0), (x0 + wd - H // 2, H), (x0 - H // 2, H)], fill=(255, 255, 255, 8))
    im = Image.alpha_composite(im.convert("RGBA"), sh).convert("RGB")
    d = ImageDraw.Draw(im)
    if accent:
        d.rectangle([0, H - max(4, H // 34), W, H], fill=ORANGE)
    return im, d


# --------------------------------------------------------------------------- signs
def sign_cold_main(W=3072, H=384):
    im, d = navy_canvas(W, H, seed=2)
    # thin top light rule + orange corner blocks
    d.rectangle([0, 0, W, 5], fill=(80, 130, 180))
    for x0 in (0, W - 26):
        d.rectangle([x0, 0, x0 + 26, H * 0.55], fill=ORANGE)
    draw_logo(d, 162, H * 0.47, 236, navy=True)
    f = font(FONT_BOLD, 152)
    text_at(d, 336, H * 0.40, "山海物流", f, WHITE, anchor="lm", shadow=(4, 12, 24), s_off=5)
    fe = font(FONT_IMPACT, 60)
    text_at(d, 344, H * 0.79, "SHANHAI LOGISTICS", fe, ORANGE_L, anchor="lm")
    # divider
    d.rectangle([1210, H * 0.20, 1216, H * 0.82], fill=(72, 112, 154))
    f2 = font(FONT_BOLD, 136)
    text_at(d, 1262, H * 0.40, "海港冷链仓", f2, WHITE, anchor="lm", shadow=(4, 12, 24), s_off=5)
    fe2 = font(FONT_IMPACT, 46)
    text_at(d, 1268, H * 0.79, "HARBOR COLD CHAIN HUB", fe2, LBLUE, anchor="lm")
    # right: temperature badge
    d.rectangle([2206, H * 0.22, 2214, H * 0.80], fill=(72, 112, 154))
    ft = font(FONT_IMPACT, 166)
    text_at(d, 2530, H * 0.43, "−18°C", ft, ORANGE_L, anchor="mm", shadow=(2, 8, 16), s_off=4)
    fs = font(FONT_BOLD, 34)
    text_at(d, 2530, H * 0.80, "COLD STORAGE  ·  冷链仓储", fs, WHITE, anchor="mm")
    im = grain_overlay(im, 3, 4)
    write_pil(im, "sign_cold_main.jpg", 90, kit_size=1024)
    sources["sign_cold_main"] = {"kind": "project original typography (Pillow); system fonts KaiTi/YaHei Bold/Impact", "license": "project original"}


def sign_cold_side(W=1536, H=512):
    im, d = navy_canvas(W, H, seed=5)
    d.rectangle([0, 0, W, 6], fill=(80, 130, 180))
    draw_logo(d, 196, H * 0.44, 250, navy=True)
    f = font(FONT_BOLD, 156)
    text_at(d, 372, H * 0.27, "山海物流", f, WHITE, anchor="lm", shadow=(4, 12, 24), s_off=5)
    fe = font(FONT_IMPACT, 64)
    text_at(d, 380, H * 0.53, "SHANHAI LOGISTICS", fe, ORANGE_L, anchor="lm")
    d.rectangle([378, H * 0.655, W - 56, H * 0.662], fill=(72, 112, 154))
    f2 = font(FONT_BOLD, 104)
    text_at(d, 376, H * 0.80, "海港冷链仓", f2, WHITE, anchor="lm", shadow=(4, 12, 24), s_off=4)
    fe2 = font(FONT_IMPACT, 40)
    text_at(d, W - 58, H * 0.84, "HARBOR COLD CHAIN HUB", fe2, LBLUE, anchor="rm")
    im = grain_overlay(im, 3, 6)
    write_pil(im, "sign_cold_side.jpg", 90, kit_size=768)
    sources["sign_cold_side"] = {"kind": "project original typography (Pillow)", "license": "project original"}


def sign_yunling_main(W=2048, H=448):
    im, d = navy_canvas(W, H, seed=8)
    d.rectangle([0, 0, W, 5], fill=(80, 130, 180))
    draw_logo(d, 142, H * 0.46, 196, navy=True)
    f = font(FONT_BOLD, 160)
    text_at(d, 272, H * 0.38, "云岭配送中心", f, WHITE, anchor="lm", shadow=(4, 12, 24), s_off=5)
    fe = font(FONT_IMPACT, 70)
    text_at(d, 280, H * 0.765, "YUNLING DISTRIBUTION", fe, ORANGE_L, anchor="lm")
    d.rectangle([1322, H * 0.18, 1330, H * 0.84], fill=(72, 112, 154))
    f3 = font(FONT_BOLD, 74)
    text_at(d, 1376, H * 0.30, "山海物流", f3, LBLUE, anchor="lm")
    fe3 = font(FONT_IMPACT, 44)
    text_at(d, 1380, H * 0.50, "SHANHAI LOGISTICS", fe3, ORANGE_L, anchor="lm")
    d.rectangle([1378, H * 0.62, 1502, H * 0.637], fill=ORANGE)
    f4 = font(FONT_BOLD, 46)
    text_at(d, 1378, H * 0.78, "云岭站 · 24H 城配专线", f4, WHITE, anchor="lm")
    im = grain_overlay(im, 3, 9)
    write_pil(im, "sign_yunling_main.jpg", 90, kit_size=768)
    sources["sign_yunling_main"] = {"kind": "project original typography (Pillow)", "license": "project original"}


def sign_yunling_totem(W=512, H=1024):
    im, d = navy_canvas(W, H, seed=12, accent=False)
    d.rectangle([0, 0, W, 5], fill=(80, 130, 180))
    draw_logo(d, W // 2, 150, 210, navy=True)
    f = font(FONT_BOLD, 148)
    text_at(d, W // 2, 350, "云岭", f, WHITE, anchor="mm", shadow=(3, 8, 16), s_off=4)
    f2 = font(FONT_BOLD, 94)
    text_at(d, W // 2, 486, "配送中心", f2, WHITE, anchor="mm", shadow=(3, 8, 16), s_off=4)
    d.rectangle([W // 2 - 100, 564, W // 2 + 100, 570], fill=ORANGE)
    fe = font(FONT_IMPACT, 66)
    text_at(d, W // 2, 632, "YUNLING", fe, ORANGE_L, anchor="mm")
    fe2 = font(FONT_IMPACT, 46)
    text_at(d, W // 2, 702, "DISTRIBUTION", fe2, LBLUE, anchor="mm")
    # orange footer
    d.rectangle([0, 806, W, H], fill=ORANGE)
    f3 = font(FONT_BOLD, 58)
    text_at(d, W // 2, 856, "山海物流", f3, WHITE, anchor="mm")
    fe3 = font(FONT_IMPACT, 36)
    text_at(d, W // 2, 922, "SHANHAI LOGISTICS", fe3, NAVY_D, anchor="mm")
    f4 = font(FONT_BOLD, 30)
    text_at(d, W // 2, 976, "24H 城配 · 干线 · 冷链", f4, NAVY_D, anchor="mm")
    im = grain_overlay(im, 3, 13)
    write_pil(im, "sign_yunling_totem.jpg", 90, kit_size=512)
    sources["sign_yunling_totem"] = {"kind": "project original typography (Pillow)", "license": "project original"}


def sign_yunling_canopy(W=1536, H=128):
    im = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 26, H], fill=ORANGE)
    d.rectangle([W - 26, 0, W, H], fill=ORANGE)
    f = font(FONT_BOLD, 64)
    text_at(d, 70, H * 0.52, "卸货区", f, WHITE, anchor="lm")
    fe = font(FONT_IMPACT, 54)
    text_at(d, 302, H * 0.54, "DOCK 01–03", fe, ORANGE_L, anchor="lm")
    fe2 = font(FONT_IMPACT, 42)
    text_at(d, W - 64, H * 0.54, "YUNLING DISTRIBUTION", fe2, LBLUE, anchor="rm")
    im = grain_overlay(im, 3, 14)
    write_pil(im, "sign_yunling_canopy.jpg", 90, kit_size=768)
    sources["sign_yunling_canopy"] = {"kind": "project original typography (Pillow)", "license": "project original"}


def sign_gantry(W=1024, H=256):
    im = Image.new("RGB", (W, H), ORANGE)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 10], fill=NAVY)
    d.rectangle([0, H - 10, W, H], fill=NAVY)
    draw_logo(d, 128, H // 2, 150, navy=False, orange=NAVY)
    fe = font(FONT_IMPACT, 118)
    text_at(d, 220, H * 0.47, "SHANHAI", fe, WHITE, anchor="lm", shadow=(3, 8, 14), s_off=4)
    f = font(FONT_BOLD, 58)
    text_at(d, W - 34, H * 0.53, "山海物流", f, NAVY_D, anchor="rm")
    write_pil(im, "sign_gantry.jpg", 90, kit_size=512)
    sources["sign_gantry"] = {"kind": "project original typography (Pillow)", "license": "project original"}


def dock_numbers(W=768, H=128):
    im = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(im)
    for k in range(6):
        x0 = k * 128
        d.rectangle([x0 + 3, 3, x0 + 125, H - 3], fill=ORANGE)
        d.rectangle([x0 + 9, 9, x0 + 119, H - 9], outline=NAVY, width=3)
        txt = "%02d" % (k + 1)
        f = font(FONT_IMPACT, 76)
        text_at(d, x0 + 64, 52, txt, f, WHITE, anchor="mm", shadow=(2, 4, 8), s_off=2)
        f2 = font(FONT_IMPACT, 20)
        text_at(d, x0 + 64, 105, "DOCK", f2, NAVY_D, anchor="mm")
    write_pil(im, "dock_numbers.jpg", 90, kit_size=384)
    sources["dock_numbers"] = {"kind": "project original typography (Pillow)", "license": "project original"}


def sign_logo(S=512):
    im = Image.new("RGB", (S, S), NAVY)
    d = ImageDraw.Draw(im)
    for y in range(S):
        t = y / (S - 1)
        d.line([(0, y), (S, y)], fill=tuple(int(NAVY[k] * (1 - t) + NAVY_D[k] * t) for k in range(3)))
    d.rectangle([14, 14, S - 14, S - 14], outline=ORANGE, width=8)
    draw_logo(d, S // 2, S * 0.44, S * 0.52, navy=True)
    fe = font(FONT_IMPACT, 84)
    text_at(d, S // 2, S * 0.79, "SHANHAI", fe, WHITE, anchor="mm")
    f2 = font(FONT_BOLD, 36)
    text_at(d, S // 2, S * 0.905, "山海物流", f2, ORANGE_L, anchor="mm")
    write_pil(grain_overlay(im, 3, 17), "logo_shanhai.jpg", 90, kit_size=384)
    sources["logo_shanhai"] = {"kind": "project original emblem + typography (Pillow)", "license": "project original"}


# --------------------------------------------------------------------------- container liveries
def container_tex(name, tint, cn, en, fg=WHITE, sub="SHSU", seed=1, size=(1024, 512)):
    W, H = size
    ln, nor, rough = load_corrugated(1024)
    ln = np.asarray(Image.fromarray((ln * 255).astype(np.uint8)).resize((W, H), Image.LANCZOS)).astype(np.float32) / 255.0
    col = np.array(tint, np.float32)[None, None, :] * (0.56 + 0.62 * ln[..., None])
    # subtle vertical streaks / rust at bottom
    n = vnoise(1024, 8, seed, 4)
    n = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((W, H), Image.LANCZOS)).astype(np.float32) / 255.0
    col = np.clip(col * (0.86 + 0.24 * n[..., None]), 0, 1)
    im = Image.fromarray((col * 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(im)
    # top & bottom rails
    d.rectangle([0, 0, W, 16], fill=tuple(int(c * 0.55) for c in np.array(tint) * 255))
    d.rectangle([0, H - 18, W, H], fill=tuple(int(c * 0.45) for c in np.array(tint) * 255))
    # logo + brand
    draw_logo(d, 96, H * 0.46, 112, navy=False, orange=ORANGE)
    f = font(FONT_IMPACT, 74)
    text_at(d, 176, H * 0.40, en, f, fg, anchor="lm", shadow=(0, 0, 0), s_off=3)
    f2 = font(FONT_BOLD, 70)
    text_at(d, 180, H * 0.68, cn, f2, fg, anchor="lm", shadow=(0, 0, 0), s_off=3)
    # stencil serial
    f3 = font(FONT_IMPACT, 30)
    text_at(d, 30, H - 48, sub + " 402617 %d" % (seed % 10), f3, fg, anchor="lm")
    text_at(d, W - 30, H - 48, "22G1 · 30,480 KG", f3, fg, anchor="rm")
    im = grain_overlay(im, 4, seed + 2)
    write_pil(im, name, 88, kit_size=512)
    sources[name] = {"kind": "project original livery over CC0 corrugated_iron_02 luminance", "license": "CC0 + project original"}


def main():
    ln, nor, rough = load_corrugated(1024)
    write_corr_set("cold_panel", (0.80, 0.825, 0.85), ln, nor, rough, bright=1.05, metal=0.10, rough_mul=0.75)
    write_corr_set("cold_panel_grey", (0.50, 0.54, 0.58), ln, nor, rough, bright=1.0, metal=0.12, rough_mul=0.8)
    write_corr_set("roof_metal", (0.55, 0.62, 0.69), ln, nor, rough, bright=1.0, metal=0.25, rough_mul=0.74)
    make_white_panel()
    make_hazard()
    prepare_pbr("concrete", "concrete_wall_007", tint=(0.94, 0.95, 0.96), desat=0.25, bright=1.0, contrast=1.03)
    prepare_pbr("asphalt", "asphalt_04", tint=(0.86, 0.89, 0.93), desat=0.0, bright=0.92, contrast=1.05)
    prepare_pbr("wood_pallet", "brown_planks_03", tint=(1.10, 0.98, 0.80), desat=0.25, bright=1.08)

    sign_cold_main()
    sign_cold_side()
    sign_yunling_main()
    sign_yunling_totem()
    sign_yunling_canopy()
    sign_gantry()
    dock_numbers()
    sign_logo()

    container_tex("container_navy.jpg", (0.085, 0.18, 0.34), "山海物流", "SHANHAI LOGISTICS", fg=WHITE, sub="SHSU", seed=3)
    container_tex("container_orange.jpg", (0.82, 0.33, 0.075), "海港冷链", "HARBOR COLD CHAIN", fg=(250, 244, 235), sub="SHCC", seed=5)
    container_tex("container_teal.jpg", (0.055, 0.31, 0.33), "云岭配送", "YUNLING DISTRIBUTION", fg=WHITE, sub="SHYL", seed=7)
    container_tex("container_white.jpg", (0.66, 0.69, 0.72), "山海物流", "SHANHAI LOGISTICS", fg=NAVY, sub="SHSU", seed=9)

    (HERE / "texture_sources.json").write_text(json.dumps(sources, ensure_ascii=False, indent=2), encoding="utf-8")
    sizes = [p.stat().st_size for p in OUT.glob("*")]
    sizes_k = [p.stat().st_size for p in OUT_KIT.glob("*")]
    print("full textures:", len(sizes), round(sum(sizes) / 1024, 1), "KB; kit:", len(sizes_k), round(sum(sizes_k) / 1024, 1), "KB")


if __name__ == "__main__":
    main()
