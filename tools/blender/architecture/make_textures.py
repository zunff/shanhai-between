#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
make_textures.py - derive the architecture kit PBR / calligraphy textures from CC0 sources.

    python tools/blender/architecture/make_textures.py

Reads CC0 maps from assets/external/textures/<slug>/ (Poly Haven, ambientCG) and writes
right-sized JPEG maps to tools/blender/architecture/textures/{1024,512}/.
No network access is required; every derived file is documented in REPORT.md / sources.json.

Normal maps are written in OpenGL (+Y up) convention because glTF 2.0 / Blender expect that;
the Poly Haven source maps are DirectX (-Y) so their green channel is flipped here.
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SRC = os.path.join(ROOT, "assets", "external", "textures")
OUT = os.path.join(HERE, "textures")
OUT_1024 = os.path.join(OUT, "1024")
OUT_512 = os.path.join(OUT, "512")
FONT_KAI = r"C:\Windows\Fonts\simkai.ttf"
FONT_HEI = r"C:\Windows\Fonts\simhei.ttf"

os.makedirs(OUT_1024, exist_ok=True)
os.makedirs(OUT_512, exist_ok=True)

SOURCES = {
    "worn_mossy_plasterwall": dict(title="Worn Mossy Plasterwall", author="Amal Kumar", source="Poly Haven", license="CC0 1.0",
                                   url="https://polyhaven.com/a/worn_mossy_plasterwall"),
    "white_plaster_02": dict(title="White Plaster 02", author="Rob Tuytel", source="Poly Haven", license="CC0 1.0",
                              url="https://polyhaven.com/a/white_plaster_02"),
    "grey_roof_tiles": dict(title="Grey Roof Tiles", author="Rob Tuytel", source="Poly Haven", license="CC0 1.0",
                            url="https://polyhaven.com/a/grey_roof_tiles"),
    "brown_planks_03": dict(title="Brown Planks 03", author="Rob Tuytel", source="Poly Haven", license="CC0 1.0",
                            url="https://polyhaven.com/a/brown_planks_03"),
    "castle_wall_slates": dict(title="Castle Wall Slates", author="Rob Tuytel", source="Poly Haven", license="CC0 1.0",
                               url="https://polyhaven.com/a/castle_wall_slates"),
    "quatrefoil_jacquard_fabric": dict(title="Quatrefoil Jacquard Fabric", author="colormass, Rico Cilliers", source="Poly Haven",
                                        license="CC0 1.0", url="https://polyhaven.com/a/quatrefoil_jacquard_fabric"),
    "cotton_jersey": dict(title="Cotton Jersey", author="colormass, Rico Cilliers", source="Poly Haven", license="CC0 1.0",
                          url="https://polyhaven.com/a/cotton_jersey"),
    "bamboo_wall": dict(title="Bamboo Wall", author="Amal Kumar", source="Poly Haven", license="CC0 1.0",
                        url="https://polyhaven.com/a/bamboo_wall"),
}


# ----------------------------------------------------------------------------- helpers
def _find(slug, *keys):
    d = os.path.join(SRC, slug)
    for fn in sorted(os.listdir(d)):
        low = fn.lower()
        if all(k in low for k in keys):
            return os.path.join(d, fn)
    raise FileNotFoundError((slug, keys))


def load_rgb(path, size=1024):
    im = Image.open(path).convert("RGB")
    im = im.resize((size, size), Image.LANCZOS)
    return np.asarray(im).astype(np.float32) / 255.0


def lum(a):
    return a[..., 0] * 0.2126 + a[..., 1] * 0.7152 + a[..., 2] * 0.0722


def norm01(a, lo=None, hi=None):
    lo = np.percentile(a, 1) if lo is None else lo
    hi = np.percentile(a, 99) if hi is None else hi
    return np.clip((a - lo) / (hi - lo + 1e-8), 0.0, 1.0)


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a + 1e-9), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def fft_noise(n, beta=2.0, seed=0):
    """Periodic multi-octave noise in [0,1] generated in the frequency domain (tileable)."""
    rng = np.random.default_rng(seed)
    white = rng.normal(size=(n, n)).astype(np.float32)
    f = np.fft.fft2(white)
    fy = np.fft.fftfreq(n)[:, None]
    fx = np.fft.fftfreq(n)[None, :]
    r = np.sqrt(fx * fx + fy * fy)
    r[0, 0] = 1.0
    f = f / (r ** beta)
    f[0, 0] = 0.0
    out = np.real(np.fft.ifft2(f)).astype(np.float32)
    return norm01(out)


def save_rgb(arr, name, quality=89):
    arr = np.clip(arr, 0.0, 1.0)
    im = Image.fromarray((arr * 255.0 + 0.5).astype(np.uint8), "RGB")
    p = os.path.join(OUT_1024, name)
    im.save(p, quality=quality, subsampling=1, optimize=True)
    # right-sized 512 variant for the kit GLBs
    w, h = im.size
    s = 512.0 / max(w, h)
    if s < 1.0:
        im2 = im.resize((max(1, int(round(w * s))), max(1, int(round(h * s)))), Image.LANCZOS)
    else:
        im2 = im
    im2.save(os.path.join(OUT_512, name), quality=quality, subsampling=1, optimize=True)
    return p


def save_from_img(im, name, quality=89, base_dir=None, also_512=True):
    p = os.path.join(OUT_1024 if base_dir is None else base_dir, name)
    im.save(p, quality=quality, subsampling=1, optimize=True)
    return p


def normal_from_height(h, strength=2.0):
    """OpenGL-convention tangent normal from a height field (image row 0 = top)."""
    gx = np.gradient(h, axis=1)
    gy = np.gradient(h, axis=0)
    nx = -gx * strength
    ny = gy * strength
    nz = np.ones_like(h)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    n = np.stack([nx / ln, ny / ln, nz / ln], axis=-1)
    return n * 0.5 + 0.5


def dx_to_gl(n):
    out = n.copy()
    out[..., 1] = 1.0 - out[..., 1]
    return out


def load_normal_gl(slug, size=1024, keys=("nor_dx",)):
    p = _find(slug, *keys)
    n = load_rgb(p, size)
    return dx_to_gl(n)


def fit_normal(n, strength=1.0, blend_flat=0.0):
    v = n * 2.0 - 1.0
    v[..., 0] *= strength
    v[..., 1] *= strength
    if blend_flat > 0:
        v = v * (1 - blend_flat)
        v[..., 2] = v[..., 2] * (1 - blend_flat) + blend_flat
    v /= np.sqrt((v * v).sum(-1, keepdims=True)) + 1e-8
    return v * 0.5 + 0.5


# ----------------------------------------------------------------------------- plaster wall
def make_plaster():
    S = 1024
    white = load_rgb(_find("white_plaster_02", "diff"), S)
    worn = load_rgb(_find("worn_mossy_plasterwall", "diff"), S)
    wl = lum(white); wl = (wl - wl.mean()) / (wl.std() + 1e-6)
    wr = lum(worn); wr = (wr - wr.mean()) / (wr.std() + 1e-6)
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / S

    target = np.array([0.835, 0.808, 0.748], dtype=np.float32)
    mott = np.clip(1.0 + 0.030 * wl + 0.050 * wr, 0.72, 1.28)
    col = target[None, None, :] * mott[..., None]
    col += 0.020 * (fft_noise(S, 0.8, 3) - 0.5)[..., None]

    # soft damp wash falling from the eave
    col *= (1.0 - 0.11 * np.exp(-yy * 3.0))[..., None]

    # vertical rain streaks from the top (sparse, restrained)
    rng = np.random.default_rng(17)
    streak = np.zeros((S, S), dtype=np.float32)
    ys = np.linspace(0, 1, S)[:, None]
    xs = np.arange(S, dtype=np.float32)[None, :]
    for _ in range(30):
        x0 = rng.uniform(0, S); w = rng.uniform(3, 22)
        y_end = rng.uniform(0.35, 0.95)
        wob = rng.uniform(0, 6) * np.sin(np.linspace(0, rng.uniform(2, 7), S) + rng.uniform(0, 6))
        prof = np.exp(-((xs - x0 - wob[:, None] * 0.0) / w) ** 2).astype(np.float32)
        fade = np.clip(ys / rng.uniform(0.04, 0.14), 0, 1) * np.clip((y_end - ys) / 0.22, 0, 1)
        streak += (fade * prof).astype(np.float32)
    streak = np.clip(streak * 0.55, 0, 1)
    streak *= 0.55 + 0.45 * fft_noise(S, 1.6, 18)
    st_col = np.array([0.36, 0.345, 0.30], dtype=np.float32)
    a = (streak * 0.46)[..., None]
    col = col * (1 - a) + st_col[None, None, :] * a

    # mould / algae creeping up from the base and corners
    moss_n = fft_noise(S, 2.2, 23)
    spring = smoothstep(0.62, 1.0, yy) ** 1.6
    mm = smoothstep(0.56, 0.82, moss_n * 0.62 + 0.50 * spring) * np.clip(spring * 1.5, 0, 1)
    mm *= smoothstep(0.12, 0.44, yy * 0.7 + (xx - 0.5) ** 2 * 1.2 + 0.18)
    mcol = np.array([0.37, 0.43, 0.32], dtype=np.float32) * (0.82 + 0.36 * fft_noise(S, 1.0, 24))[..., None]
    ma = (mm * 0.62)[..., None]
    col = col * (1 - ma) + mcol * ma

    # flaking plaster patches exposing the grey lime render (mostly low on the wall)
    fn = fft_noise(S, 2.0, 29)
    peel = smoothstep(0.70, 0.76, fn * 0.72 + 0.42 * smoothstep(0.60, 1.0, yy))
    peel *= smoothstep(0.66, 0.88, yy)
    pcol = np.array([0.50, 0.47, 0.415], dtype=np.float32) * (0.82 + 0.38 * fft_noise(S, 0.9, 30))[..., None]
    pa = (peel * 0.80)[..., None]
    col = col * (1 - pa) + pcol * pa
    # dark edge around flakes
    edge = np.clip(np.abs(np.gradient(peel, axis=0)) + np.abs(np.gradient(peel, axis=1)), 0, 1) * 2.2
    col *= (1 - 0.28 * edge)[..., None]

    # subtle tie-beam waterline band
    wl_y = 0.865 + 0.010 * np.sin(xx[0] * 17.0) + 0.006 * np.sin(xx[0] * 41.0)
    band = np.exp(-((yy - wl_y[None, :]) / 0.010) ** 2) * (0.5 + 0.5 * fft_noise(S, 1.8, 33))
    col = col * (1 - 0.16 * band[..., None]) + np.array([0.46, 0.45, 0.39])[None, None, :] * (0.16 * band[..., None])

    # very bottom damp darkening
    col *= (1.0 - 0.24 * smoothstep(0.80, 1.0, yy))[..., None]
    save_rgb(col, "plaster_base.jpg", 90)

    n = load_normal_gl("worn_mossy_plasterwall", S)
    n = fit_normal(n, 0.95, 0.18)
    save_rgb(n, "plaster_normal.jpg", 90)
    print("[tex] plaster done")


# ----------------------------------------------------------------------------- wood
def _largest_board_crop(lum_img, size=1024):
    """Find the widest single board between the dark plank gaps of brown_planks_03."""
    col = lum_img.mean(axis=0)
    sm = np.convolve(col, np.ones(15) / 15.0, mode="same")
    th = sm.mean() - 0.55 * sm.std()
    gap = sm < th
    # spans of non-gap
    best = (0, size)
    i = 0
    while i < size:
        if not gap[i]:
            j = i
            while j < size and not gap[j]:
                j += 1
            if (j - i) > (best[1] - best[0]):
                best = (i, j)
            i = j
        else:
            i += 1
    a, b = best
    pad = 8
    return max(0, a + pad), min(size, b - pad)


def make_wood():
    S = 1024
    src = load_rgb(_find("brown_planks_03", "diff"), 2048)
    src = np.asarray(Image.fromarray((src * 255).astype(np.uint8)).resize((S, S), Image.LANCZOS)).astype(np.float32) / 255.0
    l = lum(src)
    ln = (l - l.mean()) / (l.std() + 1e-6)

    # ---- plank sheet (keeps the board gaps): doors, floors, shutters, gate
    k = np.clip(0.5 + 0.24 * ln, 0.02, 1.0)[..., None]
    c_dark = np.array([0.115, 0.068, 0.038], dtype=np.float32)
    c_light = np.array([0.535, 0.365, 0.225], dtype=np.float32)
    plank = c_dark + (c_light - c_dark) * (k ** 1.15)
    # gentle warm stain / variation
    stain = 0.92 + 0.16 * fft_noise(S, 2.4, 51)
    plank *= stain[..., None]
    save_rgb(plank, "plank_base.jpg", 88)
    pn = load_normal_gl("brown_planks_03", S)
    save_rgb(fit_normal(pn, 0.85, 0.05), "plank_normal.jpg", 88)

    # ---- continuous walnut grain for columns / beams / rafters (single-board crop, gaps removed)
    src_l = lum(load_rgb(_find("brown_planks_03", "diff"), S))
    a, b = _largest_board_crop(src_l, S)
    if (b - a) < 170:  # gap detector missed: use the verified clean board between the 1st/2nd gaps
        a, b = 112, 306
    crop = Image.open(_find("brown_planks_03", "diff")).convert("RGB").resize((S, S), Image.LANCZOS).crop((a, 0, b, S)).resize((S, S), Image.LANCZOS)
    cr = np.asarray(crop).astype(np.float32) / 255.0
    cl = lum(cr); cln = (cl - cl.mean()) / (cl.std() + 1e-6)
    # add long harmonious grain so stretched crop stays alive
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / S
    grain = fft_noise(S, 1.9, 55)
    grain = np.asarray(Image.fromarray((grain * 255).astype(np.uint8)).resize((S // 6, S), Image.BICUBIC).resize((S, S), Image.BICUBIC)).astype(np.float32) / 255.0
    gl = cln * 0.72 + (grain - 0.5) * 1.5
    k2 = np.clip(0.5 + 0.22 * gl, 0.03, 1.0)[..., None]
    c_dark = np.array([0.135, 0.070, 0.033], dtype=np.float32)
    c_light = np.array([0.545, 0.335, 0.185], dtype=np.float32)
    wood = c_dark + (c_light - c_dark) * (k2 ** 1.2)
    save_rgb(np.clip(wood, 0, 1), "wood_base.jpg", 88)
    # normal from grain height
    h = 0.55 * norm01(cln) + 0.45 * grain
    h = np.asarray(Image.fromarray((h * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.4))).astype(np.float32) / 255.0
    save_rgb(normal_from_height(h, 4.0), "wood_normal.jpg", 88)
    print("[tex] wood done, board crop =", a, b)


# ----------------------------------------------------------------------------- stone
def make_stone():
    S = 1024
    src = load_rgb(_find("castle_wall_slates", "diff"), S)
    l = lum(src); ln = (l - l.mean()) / (l.std() + 1e-6)
    target = np.array([0.525, 0.545, 0.535], dtype=np.float32)
    col = target[None, None, :] * np.clip(1.0 + 0.30 * ln, 0.35, 1.7)[..., None]
    # keep a little of the warm/cool variation of the original
    chroma = src - l[..., None]
    col = col + 0.30 * chroma
    col *= (0.94 + 0.12 * fft_noise(S, 1.1, 61))[..., None]
    save_rgb(col, "stone_base.jpg", 88)
    n = load_normal_gl("castle_wall_slates", S)
    save_rgb(fit_normal(n, 0.95, 0.04), "stone_normal.jpg", 88)

    # wet, algae-stained stone for the waterline / quay foot
    wet = col * np.array([0.54, 0.62, 0.58], dtype=np.float32)
    shapes = fft_noise(S, 2.0, 63)
    wet = wet * (0.78 + 0.36 * shapes)[..., None]
    save_rgb(wet, "stone_wet_base.jpg", 88)
    print("[tex] stone done")


# ----------------------------------------------------------------------------- roof tile ceramic
def make_roof():
    S = 1024
    n1 = fft_noise(S, 2.6, 71)
    n2 = fft_noise(S, 1.4, 72)
    n3 = fft_noise(S, 0.6, 73)
    base = np.array([0.185, 0.222, 0.245], dtype=np.float32)
    col = base[None, None, :] * (0.80 + 0.36 * n1 + 0.14 * n2)[..., None]
    # aged, lighter weathered patches
    patch = smoothstep(0.60, 0.82, fft_noise(S, 2.7, 74))
    pcol = np.array([0.33, 0.35, 0.345], dtype=np.float32)
    col = col * (1 - 0.42 * patch[..., None]) + pcol * (0.42 * patch[..., None])
    # green-grey lichen flecks
    lich = smoothstep(0.68, 0.84, fft_noise(S, 1.6, 75)) * smoothstep(0.32, 0.62, fft_noise(S, 2.8, 76))
    lcol = np.array([0.30, 0.34, 0.24], dtype=np.float32)
    col = col * (1 - 0.46 * lich[..., None]) + lcol * (0.46 * lich[..., None])
    col += (n3[..., None] - 0.5) * 0.05
    save_rgb(col, "roof_base.jpg", 88)
    h = n2 * 0.55 + n3 * 0.45
    h = np.asarray(Image.fromarray((h * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))).astype(np.float32) / 255.0
    save_rgb(normal_from_height(h, 2.6), "roof_normal.jpg", 88)

    # 瓦当 (round eave tile end): embossed motifs on the same slate ceramic.  Planar UV on the disc.
    W = 384
    yy, xx = np.mgrid[0:W, 0:W].astype(np.float32)
    u = (xx + 0.5) / W - 0.5
    v = (yy + 0.5) / W - 0.5
    r = np.sqrt(u * u + v * v)
    ang = np.arctan2(v, u)
    relief = np.zeros((W, W), dtype=np.float32)
    relief += 0.55 * np.exp(-((r - 0.425) / 0.028) ** 2)
    relief += 0.35 * np.exp(-((r - 0.365) / 0.018) ** 2)
    petals = 0.5 + 0.5 * np.cos(ang * 8.0 + 0.4)
    relief += 0.48 * np.clip(petals - 0.25, 0, 1) * np.exp(-((r - 0.225) / 0.070) ** 2)
    relief += 0.55 * np.exp(-(r / 0.085) ** 2)
    relief += 0.20 * np.cos(ang * 8.0) * np.exp(-((r - 0.30) / 0.025) ** 2)
    relief *= smoothstep(0.475, 0.445, r)
    # fall back to base ceramic colour, embossed areas lighter (worn)
    tile = np.asarray(Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).resize((W, W), Image.LANCZOS)).astype(np.float32) / 255.0
    shade = 0.62 + 0.75 * relief
    wad = tile * shade[..., None]
    wad += (np.array([0.36, 0.37, 0.36], dtype=np.float32) - tile) * (0.35 * relief[..., None])
    edge = smoothstep(0.47, 0.50, r)
    bg = np.array([0.105, 0.13, 0.145], dtype=np.float32)
    wad = wad * (1 - edge[..., None]) + bg * edge[..., None]
    save_rgb(wad, "wadang_base.jpg", 90)
    print("[tex] roof tile + wadang done")


# ----------------------------------------------------------------------------- lantern / paper / fabric
def make_lantern_paper():
    S = 512
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / (S - 1)
    # silk lantern: red with woven jacquard pattern, hot candle glow mid-height
    fab = load_rgb(_find("quatrefoil_jacquard_fabric", "diff"), S)
    fl = lum(fab); fl = norm01(fl, np.percentile(fl, 3), np.percentile(fl, 97))
    bright = 0.50 + 0.50 * np.clip(np.sin(np.pi * np.clip(yy, 0, 1)), 0.0, 1.0) ** 0.8
    bright *= 0.86 + 0.14 * np.cos((xx - 0.5) * 2 * np.pi * 12)  # subtle rib falloff
    c_deep = np.array([0.50, 0.045, 0.020], dtype=np.float32)
    c_hot = np.array([1.00, 0.42, 0.13], dtype=np.float32)
    col = c_deep[None, None, :] + (c_hot - c_deep)[None, None, :] * (bright[..., None] ** 2.1)
    col *= 0.80 + 0.34 * fl[..., None]
    # vertical gold ribs as thin darker lines at 12 u divisions
    rib = np.exp(-((np.abs(((xx * 12.0) % 1.0) - 0.5)) / 0.035) ** 2)
    col *= (1 - 0.22 * rib)[..., None]
    # horizontal gold bands near top/bottom
    band = np.exp(-((yy - 0.055) / 0.022) ** 2) + np.exp(-((yy - 0.945) / 0.022) ** 2)
    gold = np.array([0.86, 0.62, 0.25], dtype=np.float32)
    col = col * (1 - 0.85 * np.clip(band, 0, 1)[..., None]) + gold * (0.85 * np.clip(band, 0, 1)[..., None])
    save_rgb(col, "lantern_base.jpg", 90)

    # lit paper window (emissive), warm amber centre with paper fibre
    warm = 1.0 - 0.46 * ((xx - 0.5) ** 2 * 2.2 + (yy - 0.48) ** 2 * 2.0)
    warm = np.clip(warm, 0.25, 1.0)
    fibre = fft_noise(S, 1.0, 91)
    fibre = np.asarray(Image.fromarray((fibre * 255).astype(np.uint8)).resize((S // 8, S), Image.BICUBIC).resize((S, S), Image.BICUBIC)).astype(np.float32) / 255.0
    c0 = np.array([0.72, 0.37, 0.16], dtype=np.float32)
    c1 = np.array([1.0, 0.86, 0.58], dtype=np.float32)
    glow = c0[None, None, :] + (c1 - c0)[None, None, :] * (warm[..., None] ** 1.4)
    glow *= 0.90 + 0.18 * fibre[..., None] + 0.06 * (fft_noise(S, 0.6, 92) - 0.5)[..., None]
    save_rgb(np.clip(glow, 0, 1), "window_glow.jpg", 90)

    # unlit rice-paper backing
    paper = np.array([0.745, 0.675, 0.545], dtype=np.float32)
    paper = paper[None, None, :] * (0.86 + 0.22 * fibre + 0.10 * fft_noise(S, 1.8, 93))[..., None]
    paper *= (1 - 0.16 * smoothstep(0.72, 1.0, yy) * (0.6 + 0.4 * fft_noise(S, 1.5, 94)))[..., None]
    save_rgb(np.clip(paper, 0, 1), "window_paper.jpg", 90)

    # bamboo weave for baskets / trays
    bam = load_rgb(_find("bamboo_wall", "diff"), S)
    bl = lum(bam); bln = np.clip(1.0 + 0.42 * (bl - bl.mean()) / (bl.std() + 1e-6), 0.3, 1.8)
    bcol = np.array([0.62, 0.50, 0.31], dtype=np.float32)[None, None, :] * bln[..., None]
    bcol = bcol * np.array([1.0, 0.94, 0.84])[None, None, :]
    save_rgb(bcol, "bamboo_base.jpg", 88)
    print("[tex] lantern/paper/bamboo done")


# ----------------------------------------------------------------------------- calligraphy helpers
def _font(path, size):
    return ImageFont.truetype(path, size)


def _text_layer(size, text, font, fill, stroke=0, stroke_fill=None, pos=None, spacing=0):
    im = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    bb = d.textbbox((0, 0), text, font=font, stroke_width=stroke)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x = (size[0] - tw) // 2 - bb[0] if pos is None else pos[0] - bb[0]
    y = (size[1] - th) // 2 - bb[1] if pos is None else pos[1] - bb[1]
    d.text((x, y), text, font=font, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill or fill)
    return im


def _lacquer_board(w, h, seed=0):
    """Dark aged lacquer board with subtle grain + double gold border."""
    S = max(w, h)
    n = fft_noise(S, 2.0, 120 + seed)
    l = fft_noise(S, 1.0, 121 + seed)
    grain = 0.82 + 0.30 * (n * 0.5 + 0.5) + 0.08 * l
    grain = np.asarray(Image.fromarray((grain * 120).astype(np.uint8)).resize((w, h), Image.LANCZOS)).astype(np.float32) / 120.0
    base = np.array([0.115, 0.060, 0.034], dtype=np.float32)
    col = base[None, None, :] * grain[..., None]
    # vignette
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    v = 1 - 0.28 * (((xx / w - 0.5) * 2) ** 2 + ((yy / h - 0.525) * 2) ** 2) * 0.55
    col *= v[..., None]
    im = Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8), "RGB").convert("RGBA")
    d = ImageDraw.Draw(im)
    gold = (196, 153, 78, 255)
    darkgold = (92, 62, 26, 255)
    m = max(7, int(h * 0.048))
    d.rounded_rectangle((m, m, w - m, h - m), radius=int(h * 0.055), outline=darkgold, width=max(3, int(h * 0.020)))
    d.rounded_rectangle((m + 2, m + 2, w - m - 2, h - m - 2), radius=int(h * 0.05), outline=gold, width=max(2, int(h * 0.011)))
    m2 = int(h * 0.082)
    d.rounded_rectangle((m2, m2, w - m2, h - m2), radius=int(h * 0.035), outline=(128, 94, 42, 255), width=max(1, int(h * 0.006)))
    # corner bosses
    for cx, cy in [(m2 + 4, m2 + 4), (w - m2 - 4, m2 + 4), (m2 + 4, h - m2 - 4), (w - m2 - 4, h - m2 - 4)]:
        d.ellipse((cx - 5, cy - 5, cx + 5, cy + 5), fill=gold)
    return im


def make_plaque(name, text, w=896, h=256, seal="枫桥", seed=0, font_size=None):
    im = _lacquer_board(w, h, seed)
    n = len(text)
    seal_w = int(h * 0.24) if seal else 0
    usable = w - int(h * 0.36) - (seal_w + int(h * 0.14) if seal else 0)
    fs = font_size or int(min(h * 0.66, usable / n * 0.93))
    font = _font(FONT_KAI, fs)
    # manual per-character placement for even spacing
    chars = list(text)
    cw = usable / n
    x_cursor = int(h * 0.18)
    # carved shadow
    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ds = ImageDraw.Draw(shadow)
    for i, ch in enumerate(chars):
        bb = ds.textbbox((0, 0), ch, font=font)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        cx = x_cursor + cw * (i + 0.5)
        cy = h * 0.50
        ds.text((cx - tw / 2 - bb[0] + 3, cy - th / 2 - bb[1] + 4), ch, font=font, fill=(18, 10, 4, 220),
                stroke_width=2, stroke_fill=(18, 10, 4, 220))
    im = Image.alpha_composite(im, shadow.filter(ImageFilter.GaussianBlur(1.2)))
    # gold fill with vertical gradient
    mask = Image.new("L", (w, h), 0)
    dm = ImageDraw.Draw(mask)
    for i, ch in enumerate(chars):
        bb = dm.textbbox((0, 0), ch, font=font)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        cx = x_cursor + cw * (i + 0.5)
        cy = h * 0.50
        dm.text((cx - tw / 2 - bb[0], cy - th / 2 - bb[1]), ch, font=font, fill=255, stroke_width=2, stroke_fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(0.5))
    yy = np.linspace(0, 1, h)[:, None]
    t = np.clip(0.5 + 0.5 * np.sin((yy - 0.5) * np.pi * 1.4), 0, 1)
    c_hi = np.array([246, 219, 148], dtype=np.float32)
    c_lo = np.array([168, 121, 51], dtype=np.float32)
    gold = c_hi[None, None, :] * (1 - t[..., None]) + c_lo[None, None, :] * t[..., None]
    gold = np.broadcast_to(gold, (h, w, 3)).copy()
    tex_n = fft_noise(max(w, h), 0.8, 131 + seed)[:h, :w]
    gold *= (0.82 + 0.30 * tex_n)[..., None]
    gold_im = Image.fromarray(np.clip(gold, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    gold_im.putalpha(mask)
    im = Image.alpha_composite(im, gold_im)

    # highlight along the upper-left edge of strokes
    shifted = Image.new("L", (w, h), 0)
    shifted.paste(mask, (1, 1))
    hi = Image.fromarray(np.clip((np.asarray(mask).astype(np.int16) - np.asarray(shifted).astype(np.int16)), 0, 255).astype(np.uint8))
    hi_im = Image.new("RGBA", (w, h), (255, 242, 196, 255))
    hi_im.putalpha(hi.point(lambda v: int(v * 0.55)))
    im = Image.alpha_composite(im, hi_im)

    if seal:
        from PIL import ImageOps
        ss = int(h * 0.235)
        seal_im = Image.new("RGBA", (ss, ss), (0, 0, 0, 0))
        ds2 = ImageDraw.Draw(seal_im)
        ds2.rounded_rectangle((2, 2, ss - 2, ss - 2), radius=4, fill=(156, 36, 26, 240))
        sf = _font(FONT_KAI, int(ss * 0.62))
        dtext = ImageDraw.Draw(seal_im)
        b = dtext.textbbox((0, 0), seal[0], font=sf)
        dtext.text(((ss - (b[2] - b[0])) / 2 - b[0], (ss - (b[3] - b[1])) / 2 - b[1]), seal[0], font=sf,
                   fill=(240, 224, 190, 240))
        sx = w - int(h * 0.16) - ss
        sy = (h - ss) // 2
        im.alpha_composite(seal_im, (sx, sy))
    rgb = Image.new("RGB", (w, h), (20, 12, 8))
    rgb.paste(im, (0, 0), im)
    save_from_img(rgb, name + ".jpg", 90, base_dir=OUT_1024)
    # 512 variant
    s = 512.0 / max(w, h)
    if s < 1:
        rgb2 = rgb.resize((int(w * s), int(h * s)), Image.LANCZOS)
    else:
        rgb2 = rgb
    save_from_img(rgb2, name + ".jpg", 90, base_dir=OUT_512)
    print("[tex] plaque", name, rgb.size)


def make_flag(name, ch, small, cloth_rgb, text_rgb, seed=0):
    w, h = 384, 576
    # woven cloth base from cotton jersey + noise
    S = 512
    base = fft_noise(S, 1.8, 140 + seed)
    weave = np.asarray(Image.open(_find("cotton_jersey", "diff")).convert("L").resize((S, S), Image.LANCZOS)).astype(np.float32) / 255.0
    weave = norm01(weave)
    tex = 0.80 + 0.28 * base + 0.16 * weave
    tex = np.asarray(Image.fromarray(np.clip(tex * 120, 0, 255).astype(np.uint8)).resize((w, h), Image.LANCZOS)).astype(np.float32) / 120.0
    col = np.array(cloth_rgb, dtype=np.float32)[None, None, :] * tex[..., None]
    # gentle vertical shading & stains
    yy = np.linspace(0, 1, h)[:, None, None]
    col *= (0.84 + 0.22 * np.sin(np.pi * np.clip(yy, 0, 1) * 0.9 + 0.2))
    col = np.clip(col, 0, 1)
    im = Image.fromarray((col * 255).astype(np.uint8), "RGB").convert("RGBA")
    d = ImageDraw.Draw(im)
    tr = tuple(int(v * 255) for v in text_rgb) + (255,)
    # border line
    d.rectangle((18, 22, w - 18, h - 22), outline=tr, width=4)
    d.rectangle((27, 31, w - 27, h - 31), outline=tr[:3] + (150,), width=2)
    # big character
    f1 = _font(FONT_KAI, 286)
    bb = d.textbbox((0, 0), ch, font=f1)
    bx = int(w * 0.43 - (bb[2] - bb[0]) / 2 - bb[0])
    d.text((bx + 3, 118 - bb[1] + 4), ch, font=f1, fill=(20, 10, 6, 150))
    d.text((bx, 118 - bb[1]), ch, font=f1, fill=tr)
    # small vertical text
    f2 = _font(FONT_KAI, 50)
    for i, c in enumerate(small):
        bb = d.textbbox((0, 0), c, font=f2)
        d.text((w - 80, 76 + i * 56), c, font=f2, fill=tr)
    # ragged bottom edge alpha (swallow-tail cloth geometry exists, keep alpha opaque; add worn darkness)
    rgb = Image.new("RGB", (w, h), (40, 20, 12))
    rgb.paste(im, (0, 0), im)
    save_from_img(rgb, name + ".jpg", 91, base_dir=OUT_1024)
    rgb2 = rgb.resize((int(w * 512 / h), 512), Image.LANCZOS)
    save_from_img(rgb2, name + ".jpg", 91, base_dir=OUT_512)
    print("[tex] flag", name, rgb.size)


def make_graphics():
    make_plaque("plaque_tea", "枫桥茶肆", 896, 256, "枫桥", seed=1)
    make_plaque("plaque_wine", "柳浪酒家", 896, 256, "柳浪", seed=2)
    make_plaque("plaque_zhenhe", "枕河人家", 896, 256, "枕河", seed=3)
    make_plaque("plaque_dock", "枫桥码头", 896, 256, "枫桥", seed=4)
    make_plaque("plaque_tongji", "通济", 512, 256, "通济", seed=5)
    make_plaque("plaque_fengqiao", "枫桥", 512, 256, "枫桥", seed=6)

    make_flag("flag_wine", "酒", "柳浪", (0.50, 0.145, 0.085), (0.95, 0.88, 0.70), seed=1)
    make_flag("flag_tea", "茶", "枫桥", (0.10, 0.235, 0.19), (0.95, 0.88, 0.70), seed=2)


def write_sources():
    derived = {
        "plaster_base.jpg / plaster_normal.jpg": ["worn_mossy_plasterwall (diff, nor_dx)", "white_plaster_02 (diff)"],
        "plank_base.jpg / plank_normal.jpg": ["brown_planks_03 (diff, nor_dx)"],
        "wood_base.jpg / wood_normal.jpg": ["brown_planks_03 (diff), procedurally regraded + grain added"],
        "stone_base.jpg / stone_normal.jpg / stone_wet_base.jpg": ["castle_wall_slates (diff, nor_dx)"],
        "roof_base.jpg / roof_normal.jpg": ["ambientCG RoofingTiles015A palette reference only; procedurally generated tileable noise"],
        "wadang_base.jpg": ["procedural emboss motif over roof_base palette"],
        "lantern_base.jpg": ["quatrefoil_jacquard_fabric (diff) + procedural glow/ribs"],
        "window_glow.jpg / window_paper.jpg": ["procedural paper + fibre noise"],
        "bamboo_base.jpg": ["bamboo_wall (diff)"],
        "plaque_*.jpg": ["procedural lacquer + simkai.ttf calligraphy; text original"],
        "flag_*.jpg": ["cotton_jersey (diff) weave + simkai.ttf calligraphy; original artwork"],
    }
    doc = {
        "generated_by": "tools/blender/architecture/make_textures.py",
        "cc0_sources": SOURCES,
        "fonts": {"simkai.ttf": "Windows KaiTi (system font; used only to rasterise original plaque/flag art, not redistributed as font files)"},
        "derived_files": derived,
        "normal_convention": "OpenGL +Y (glTF/Blender native). Poly Haven DirectX nor_dx maps have green flipped on load.",
    }
    with open(os.path.join(HERE, "sources.json"), "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)


def main():
    make_plaster()
    make_wood()
    make_stone()
    make_roof()
    make_lantern_paper()
    make_graphics()
    write_sources()
    # ---- "glb" texture set: key albedo maps at 1024, everything else at 512 (keeps each example GLB compact;
    #      Cycles previews still use the full 1024 maps from textures/1024).
    import shutil
    dg = os.path.join(OUT, "glb"); os.makedirs(dg, exist_ok=True)
    keep_full = {"plaster_base.jpg", "stone_base.jpg", "wood_base.jpg", "roof_base.jpg"}
    for f in sorted(os.listdir(OUT_1024)):
        src = os.path.join(OUT_1024, f); dst = os.path.join(dg, f)
        if f in keep_full or f.startswith("plaque_"):
            shutil.copyfile(src, dst)
        else:
            im = Image.open(src).convert("RGB")
            w, h = im.size
            sc = 512.0 / max(w, h)
            if sc < 1.0:
                im = im.resize((max(1, int(round(w * sc))), max(1, int(round(h * sc)))), Image.LANCZOS)
            im.save(dst, quality=86, subsampling=1, optimize=True)
    total = sum(os.path.getsize(os.path.join(OUT_1024, f)) for f in os.listdir(OUT_1024))
    total5 = sum(os.path.getsize(os.path.join(OUT_512, f)) for f in os.listdir(OUT_512))
    print("[tex] 1024 dir: %.1f MB ; 512 dir: %.1f MB" % (total / 1e6, total5 / 1e6))


if __name__ == "__main__":
    main()
