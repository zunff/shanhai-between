#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
make_textures.py — 运河三桥套件贴图准备（CC0 裁切/调色 + 自绘石券、匾额、石碑）。

Run:  <bundled python> tools/blender/bridges/make_textures.py
Outputs:
  tools/blender/bridges/textures/       full-res working maps embedded in assembly GLBs
  tools/blender/bridges/textures_kit/   512px working maps for the standalone kit GLBs
  tools/blender/bridges/texture_sources.json
CC0 sources (Poly Haven, CC0 1.0) are read from assets/external/textures/.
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

sources = {}


def font(path, size):
    return ImageFont.truetype(path, size)


# --------------------------------------------------------------------------- io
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


def luminance(a):
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


def crop_square(a, size):
    h, w = a.shape[:2]
    s = min(h, w)
    y0, x0 = (h - s) // 2, (w - s) // 2
    a = a[y0:y0 + s, x0:x0 + s]
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8), "RGB").resize((size, size), Image.LANCZOS)
    return np.asarray(im).astype(np.float32) / 255.0


def prepare_pbr(prefix, tex, size=1024, tint=None, desat=0.0, bright=1.0, contrast=1.0,
                flip_dx=True, rough_bias=0.0, extra_rough=None):
    """Read a CC0 Poly Haven set (diff / nor_dx / rough [/ao]) -> base/normal/orm."""
    folder = SRC / tex
    sfx = "2k" if (folder / f"{tex}_diff_2k.jpg").exists() else "1k"
    diff = read_rgb(folder / f"{tex}_diff_{sfx}.jpg", size)
    nor = read_rgb(folder / f"{tex}_nor_dx_{sfx}.jpg", size)
    rough = read_rgb(folder / f"{tex}_rough_{sfx}.jpg", size)
    if flip_dx:
        nor[..., 1] = 1.0 - nor[..., 1]              # DirectX -> OpenGL (glTF / Blender)
    if desat > 0:
        l = luminance(diff)[..., None]
        diff = diff * (1 - desat) + l * desat
    if tint is not None:
        diff = diff * np.array(tint, dtype=np.float32)
    diff = (diff - 0.5) * contrast + 0.5
    diff = np.clip(diff * bright, 0, 1)
    if rough_bias:
        rough = np.clip(rough + rough_bias, 0.05, 1.0)
    # ORM at 512 (R=AO, G=roughness, B=metallic=0)
    g = np.asarray(Image.fromarray((np.clip(rough, 0, 1) * 255).astype(np.uint8), "RGB").resize((512, 512), Image.LANCZOS)).astype(np.float32)[..., 0] / 255.0
    ao_path = folder / f"{tex}_ao_{sfx}.jpg"
    if ao_path.exists():
        ao = np.asarray(Image.open(ao_path).convert("RGB").resize((512, 512), Image.LANCZOS)).astype(np.float32)[..., 0] / 255.0
        ao = 0.45 + 0.55 * ao
    else:
        ao = np.ones((512, 512), np.float32)
    if extra_rough is not None:
        g = np.clip(g + extra_rough, 0, 1)
    orm = np.stack([ao, g, np.zeros_like(ao)], axis=-1)
    write_rgb(diff, f"{prefix}_base.jpg", 86)
    write_rgb(nor, f"{prefix}_normal.jpg", 84)
    write_rgb(orm, f"{prefix}_orm.jpg", 82, kit_size=256)
    sources[prefix] = {"kind": "CC0 Poly Haven", "set": tex,
                       "license": "CC0 1.0", "url": f"https://polyhaven.com/a/{tex}"}
    print("pbr", prefix, tex)


# --------------------------------------------------------------------------- procedural helpers
def vnoise(size, cells, seed, octaves=4, persistence=0.5):
    rng = np.random.default_rng(seed)
    out = np.zeros((size, size), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        c = max(2, cells * (2 ** o))
        g = rng.random((c + 1, c + 1)).astype(np.float32)
        # tileable bilinear upsample
        xs = np.linspace(0, c, size, endpoint=False)
        ys = np.linspace(0, c, size, endpoint=False)
        xi = xs.astype(int); yi = ys.astype(int)
        xf = (xs - xi)[None, :]; yf = (ys - yi)[:, None]
        xf = xf * xf * (3 - 2 * xf); yf = yf * yf * (3 - 2 * yf)
        a = g[yi][:, xi]; b = g[yi][:, (xi + 1) % c]; c2 = g[(yi + 1) % c][:, xi]; d = g[(yi + 1) % c][:, (xi + 1) % c]
        v = (a * (1 - xf) + b * xf) * (1 - yf) + (c2 * (1 - xf) + d * xf) * yf
        out += amp * v; tot += amp; amp *= persistence
    return out / tot


def height_to_normal(h, strength=2.0):
    """h in [0,1], tileable; image-space gradient -> OpenGL-ish normal map."""
    dx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * 0.5
    dy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * 0.5
    nx = -dx * strength
    ny = dy * strength
    nz = np.ones_like(h)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    n = np.stack([nx / ln, ny / ln, nz / ln], axis=-1)
    return n * 0.5 + 0.5


def make_stone_block(prefix, size=1024, rows=6, cols=4, base=(0.66, 0.655, 0.63), warm=0.02, seed=7):
    """Dressed granite ashlar: staggered courses with joints, bevels, speckle, moss flecks."""
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    u = xx / size; v = yy / size
    row_h = 1.0 / rows
    row = np.floor(v / row_h).astype(int)
    vv = (v / row_h) % 1.0
    # staggered columns per row
    offs = rng.random(rows) * 0.5
    col_f = (u * cols + offs[row % rows]) % cols
    col = np.floor(col_f).astype(int)
    uu = col_f % 1.0
    edge = np.minimum(np.minimum(uu, 1 - uu) * (size / cols), np.minimum(vv, 1 - vv) * (size / rows))
    joint = np.clip(edge / 5.0, 0, 1)                # 0 at mortar line, 1 inside block
    # bevel: slightly darker near joints
    h = joint ** 0.55
    n1 = vnoise(size, 24, seed + 1, 4)[..., None]
    n2 = vnoise(size, 96, seed + 2, 3)[..., None]
    speck = rng.normal(0, 1, (size, size, 1)).astype(np.float32)
    speck = np.asarray(Image.fromarray(((speck[..., 0] * 0.5 + 0.5).clip(0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))).astype(np.float32)[..., None] / 255.0 - 0.5
    # per-block tint
    block_id = row * 37 + col
    rnd = np.random.default_rng(seed + 100).random(rows * 64)
    btint = rnd[(block_id % (rows * 64))][..., None]
    basec = np.array(base, dtype=np.float32)[None, None, :]
    tint = 0.86 + 0.24 * btint + 0.05 * (rng.random((1, 1, 3)).astype(np.float32) - 0.5)
    colr = basec * (0.72 + 0.30 * n1) * (0.92 + 0.16 * n2) * (0.95 + 0.10 * speck) * tint
    colr = colr * (1.0 + warm * 0.5)
    colr[..., 0] += warm * 0.04
    colr = colr * (0.55 + 0.45 * joint[..., None] ** 0.5)
    # mortar
    mortar = np.array([0.28, 0.27, 0.25], np.float32)
    m = (joint < 0.12)[..., None]
    colr = np.where(m, mortar * (0.8 + 0.4 * n2), colr)
    # moss/damp near some joints
    mossmask = np.clip((vnoise(size, 6, seed + 5, 3)[..., None] - 0.55) * 3.0, 0, 1) * (1 - joint[..., None] * 0.7)
    colr = colr * (1 - 0.45 * mossmask) + np.array([0.23, 0.30, 0.13], np.float32) * 0.45 * mossmask
    colr = np.clip(colr, 0, 1)
    write_rgb(colr, f"{prefix}_base.jpg", 86)
    nor = height_to_normal(h * 0.7 + (n1[..., 0] - 0.5) * 0.08 + (n2[..., 0] - 0.5) * 0.03, 7.0)
    write_rgb(nor, f"{prefix}_normal.jpg", 84)
    rough = np.clip(0.62 + 0.22 * (1 - joint) + 0.18 * (n1[..., 0] - 0.5) + 0.15 * mossmask[..., 0], 0.25, 1)
    ao = np.clip(0.55 + 0.45 * joint, 0, 1)
    orm = np.stack([ao, rough, np.zeros_like(rough)], axis=-1).astype(np.float32)
    write_rgb(orm, f"{prefix}_orm.jpg", 82, kit_size=256)
    sources[prefix] = {"kind": "procedural (numpy/Pillow)", "seed": seed, "license": "project original"}


def make_hazard(name, size=512, a=(0.95, 0.72, 0.05), b=(0.05, 0.055, 0.06)):
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    s = ((xx + yy) / 64.0) % 1.0
    mask = (s < 0.5)[..., None]
    col = np.where(mask, np.array(a, np.float32), np.array(b, np.float32))
    n = vnoise(size, 40, 5, 3)[..., None]
    col = np.clip(col * (0.82 + 0.32 * n), 0, 1)
    write_rgb(col, name, 84, kit_size=256)
    sources["hazard"] = {"kind": "procedural (numpy/Pillow)", "license": "project original"}


# --------------------------------------------------------------------------- typography helpers
def text_size(draw, txt, f):
    bb = draw.textbbox((0, 0), txt, font=f)
    return bb[2] - bb[0], bb[3] - bb[1], bb[0], bb[1]


def center_text(draw, cx, cy, txt, f, fill, shadow=None, shadow_off=3, spacing=0):
    if spacing:
        # draw char by char with extra tracking
        widths = [text_size(draw, ch, f)[0] for ch in txt]
        total = sum(widths) + spacing * (len(txt) - 1)
        x = cx - total / 2
        for ch, w in zip(txt, widths):
            bb = draw.textbbox((0, 0), ch, font=f)
            h = bb[3] - bb[1]
            if shadow:
                draw.text((x - bb[0] + shadow_off, cy - h / 2 - bb[1] + shadow_off), ch, font=f, fill=shadow)
            draw.text((x - bb[0], cy - h / 2 - bb[1]), ch, font=f, fill=fill)
            x += w + spacing
        return
    w, h, ox, oy = text_size(draw, txt, f)
    if shadow:
        draw.text((cx - w / 2 - ox + shadow_off, cy - h / 2 - oy + shadow_off), txt, font=f, fill=shadow)
    draw.text((cx - w / 2 - ox, cy - h / 2 - oy), txt, font=f, fill=fill)


def grain_overlay(im, amount=10, seed=3):
    rng = np.random.default_rng(seed)
    a = np.asarray(im.convert("RGB")).astype(np.float32)
    n = rng.normal(0, amount, (a.shape[0], a.shape[1], 1)).astype(np.float32)
    a = np.clip(a + n, 0, 255)
    return Image.fromarray(a.astype(np.uint8), "RGB")


def make_plaque(name, W, H, ch, en, sub=None, bg1=(26, 31, 34), bg2=(15, 18, 20), gold=(232, 198, 120),
                seal=(158, 38, 28), font_ratio=0.62, kit_max=512, frame=True):
    im = Image.new("RGB", (W, H), bg1)
    d = ImageDraw.Draw(im)
    # gradient
    for y in range(H):
        t = y / (H - 1)
        c = tuple(int(bg1[k] * (1 - t) + bg2[k] * t) for k in range(3))
        d.line([(0, y), (W, y)], fill=c)
    # subtle grain streaks
    rng = np.random.default_rng(11)
    for _ in range(70):
        y = int(rng.integers(0, H)); x = int(rng.integers(0, W)); ln = int(rng.integers(W // 8, W // 2))
        d.line([(x, y), (min(W, x + ln), y)], fill=tuple(int(c * (0.9 + 0.2 * rng.random())) for c in bg1), width=1)
    if frame:
        m = int(H * 0.075)
        d.rectangle([m, m, W - m, H - m], outline=gold, width=max(2, H // 70))
        d.rectangle([m + 8, m + 8, W - m - 8, H - m - 8], outline=tuple(int(c * 0.62) for c in gold), width=max(1, H // 150))
    fs = int(H * font_ratio)
    f = font(FONT_KAI, fs)
    txt = ch
    # if text too wide, shrink
    while text_size(d, txt, f)[0] > W * 0.78:
        fs = int(fs * 0.92); f = font(FONT_KAI, fs)
    cy = H * (0.45 if en else 0.5)
    center_text(d, W / 2, cy, txt, f, gold, shadow=(0, 0, 0), shadow_off=max(2, H // 90), spacing=int(fs * 0.10))
    if en:
        fe = font(FONT_BOLD, int(H * 0.095))
        center_text(d, W / 2, H * 0.83, en, fe, tuple(min(255, int(c * 0.82)) for c in gold), spacing=int(H * 0.022))
    if sub:
        fsub = font(FONT_SONG, int(H * 0.075))
        center_text(d, W * 0.16, H * 0.70, sub, fsub, (190, 175, 142))
    # red seal
    ss = int(H * 0.16)
    sx, sy = W - int(H * 0.22) - ss, H - int(H * 0.22) - ss
    d.rounded_rectangle([sx, sy, sx + ss, sy + ss], radius=max(3, ss // 8), fill=seal)
    center_text(d, sx + ss / 2, sy + ss / 2, "山", font(FONT_KAI, int(ss * 0.60)), (250, 232, 198))
    im = grain_overlay(im, 7, 5)
    im.save(OUT / name, quality=90, subsampling=1, optimize=True)
    s = kit_max / float(max(W, H))
    im.resize((int(W * s), int(H * s)), Image.LANCZOS).save(OUT_KIT / name, quality=84, optimize=True)
    sources[name] = {"kind": "project original typography (Blender/Pillow)", "fonts": "KaiTi simkai.ttf + Microsoft YaHei Bold",
                     "license": "project original (fonts: Microsoft system fonts, not redistributed)"}
    print("plaque", name)


def make_roundel(name, size=1024, ch="虹桥", en="HONGQIAO", small="运河人行桥 · STEEL ARCH FOOTBRIDGE"):
    im = Image.new("RGB", (size, size), (110, 22, 18))
    d = ImageDraw.Draw(im)
    cx = cy = size // 2
    # radial-ish lacquer gradient
    for r in range(size // 2, 0, -2):
        t = r / (size / 2)
        c = (int(160 - 55 * t), int(34 - 14 * t), int(26 - 10 * t))
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)
    gold = (236, 200, 118)
    for rr, w in [(0.482, 16), (0.452, 5), (0.425, 3)]:
        r = int(size * rr)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=gold, width=w)
    # decorative notch ticks
    for i in range(48):
        a = i * 2 * np.pi / 48
        x0 = cx + np.cos(a) * size * 0.452; y0 = cy + np.sin(a) * size * 0.452
        x1 = cx + np.cos(a) * size * 0.468; y1 = cy + np.sin(a) * size * 0.468
        d.line([(x0, y0), (x1, y1)], fill=gold, width=3)
    f = font(FONT_KAI, int(size * 0.33))
    center_text(d, cx, cy - size * 0.055, ch, f, gold, shadow=(0, 0, 0), shadow_off=5, spacing=int(size * 0.045))
    fe = font(FONT_BOLD, int(size * 0.080))
    center_text(d, cx, cy + size * 0.20, en, fe, (240, 214, 160), spacing=int(size * 0.020))
    fs = font(FONT_SONG, int(size * 0.048))
    center_text(d, cx, cy + size * 0.315, small, fs, (220, 190, 140))
    # seal dots
    for sx in (-1, 1):
        d.ellipse([cx + sx * size * 0.27 - 7, cy - size * 0.30 - 7, cx + sx * size * 0.27 + 7, cy - size * 0.30 + 7], fill=gold)
    im = grain_overlay(im, 6, 8)
    im.save(OUT / name, quality=90, optimize=True)
    s = 512 / size
    im.resize((512, 512), Image.LANCZOS).save(OUT_KIT / name, quality=84, optimize=True)
    sources[name] = {"kind": "project original typography (Pillow)", "license": "project original"}
    print("roundel", name)


def make_stele(name, W=640, H=1024):
    im = Image.new("RGB", (W, H), (176, 172, 160))
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(4)
    # mottled granite
    arr = np.asarray(im).astype(np.float32)
    n = vnoise(max(W, H), 8, 21, 4)[:H, :W][..., None]
    n2 = vnoise(max(W, H), 60, 22, 2)[:H, :W][..., None]
    arr = arr * (0.78 + 0.28 * n) * (0.94 + 0.12 * n2)
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(im)
    d.rectangle([26, 26, W - 26, H - 26], outline=(92, 86, 76), width=4)
    d.rectangle([38, 38, W - 38, H - 38], outline=(126, 118, 104), width=2)
    ink = (42, 38, 34)
    red = (140, 34, 26)
    f = font(FONT_KAI, 150)
    center_text(d, W / 2, 150, "通济桥", f, ink, shadow=(205, 200, 188), shadow_off=3, spacing=12)
    d.line([(110, 248), (W - 110, 248)], fill=(110, 102, 90), width=3)
    # vertical columns
    col1 = "单孔高拱横跨运河"
    col2 = "青石望柱行人往来"
    fv = font(FONT_KAI, 58)
    for ci, (txt, x) in enumerate([(col1, W * 0.68), (col2, W * 0.34)]):
        for i, ch in enumerate(txt):
            center_text(d, x, 320 + i * 74, ch, fv, ink)
    d.line([(W * 0.51, 300), (W * 0.51, 780)], fill=(120, 112, 98), width=2)
    # seal
    d.rounded_rectangle([W * 0.68 - 30, 870, W * 0.68 + 30, 930], radius=6, fill=red)
    center_text(d, W * 0.68, 900, "桥", font(FONT_KAI, 42), (245, 232, 210))
    fe = font(FONT_BOLD, 34)
    center_text(d, W / 2, 950, "TONGJI BRIDGE", fe, ink, spacing=6)
    im = grain_overlay(im, 6, 2)
    im.save(OUT / name, quality=88, optimize=True)
    im.resize((320, 512), Image.LANCZOS).save(OUT_KIT / name, quality=82, optimize=True)
    sources[name] = {"kind": "project original typography (Pillow)", "license": "project original"}
    print("stele", name)


# --------------------------------------------------------------------------- main
def main():
    # ---- CC0-derived PBR sets
    prepare_pbr("stone_ashlar", "castle_wall_slates", tint=(1.04, 1.0, 0.94), desat=0.18, bright=1.0, contrast=1.04)
    prepare_pbr("stone_mossy", "mossy_stone_wall", tint=(0.98, 1.0, 0.92), bright=0.96, contrast=1.03)
    prepare_pbr("paving", "cobblestone_pavement", tint=(0.98, 1.0, 0.95), desat=0.10, bright=1.0)
    prepare_pbr("rooftile", "grey_roof_tiles", tint=(0.82, 0.90, 1.0), desat=0.28, bright=0.94, contrast=1.05)
    prepare_pbr("wood_teak", "brown_planks_03", tint=(1.10, 0.86, 0.66), desat=0.15, bright=1.04, contrast=1.05)
    prepare_pbr("wood_dark", "dark_planks", tint=(0.96, 0.66, 0.50), desat=0.10, bright=0.92, contrast=1.06)

    # ---- procedural dressed stone blocks
    make_stone_block("stone_block", 1024, rows=6, cols=4, base=(0.575, 0.555, 0.505), warm=0.02, seed=7)
    make_stone_block("stone_block_warm", 1024, rows=6, cols=4, base=(0.60, 0.535, 0.43), warm=0.06, seed=13)
    make_hazard("hazard.jpg")

    # ---- plaques / stele
    make_plaque("plaque_tongji.jpg", 1280, 400, "通济桥", "TONGJI BRIDGE · 单孔石拱", sub="江南运河",
                bg1=(24, 30, 34), bg2=(12, 15, 18), gold=(236, 203, 128))
    make_plaque("plaque_yanyu.jpg", 1536, 420, "烟雨廊桥", "YANYU COVERED BRIDGE", sub="风雨廊",
                bg1=(58, 27, 18), bg2=(30, 14, 10), gold=(240, 207, 132), seal=(170, 44, 30))
    make_roundel("roundel_hongqiao.jpg")
    make_stele("stele_tongji.jpg")

    # ---- copy the manifest of sources
    (HERE / "texture_sources.json").write_text(json.dumps(sources, ensure_ascii=False, indent=2), encoding="utf-8")
    sizes = {p.name: p.stat().st_size for p in sorted(OUT.glob("*"))}
    sizes_kit = {p.name: p.stat().st_size for p in sorted(OUT_KIT.glob("*"))}
    print("full textures:", len(sizes), round(sum(sizes.values()) / 1024, 1), "KB")
    print("kit textures:", len(sizes_kit), round(sum(sizes_kit.values()) / 1024, 1), "KB")


if __name__ == "__main__":
    main()
