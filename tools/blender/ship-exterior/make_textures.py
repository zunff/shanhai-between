#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
make_textures.py — procedural PBR texture set for the canal flagship 「枫桥号」 (boat.glb).

Run with a Python that has numpy + Pillow (the DSH bundled runtime works):
    python tools/blender/ship-exterior/make_textures.py
Outputs JPEG/PNG textures into tools/blender/ship-exterior/textures/ which are then
embedded into the GLB by build_boat_exterior.py.  Deterministic (fixed seeds).
"""
import math
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = Path(__file__).resolve().parent
OUT = HERE / "textures"
OUT.mkdir(exist_ok=True)

F_KAI = r"C:\Windows\Fonts\simkai.ttf"
F_HEI = r"C:\Windows\Fonts\simhei.ttf"
F_YH = r"C:\Windows\Fonts\msyhbd.ttc"
F_GEO = r"C:\Windows\Fonts\georgia.ttf"
F_GEOB = r"C:\Windows\Fonts\georgiab.ttf"
F_ARB = r"C:\Windows\Fonts\arialbd.ttf"

T0 = time.time()


# ----------------------------------------------------------------------------- helpers
def pnoise(h, w, seed=0, beta=2.0, ax=1.0, ay=1.0):
    """Periodic fractal noise, mean 0.5, std ~0.21 (clipped 0..1)."""
    rng = np.random.default_rng(seed)
    white = rng.standard_normal((h, w))
    F = np.fft.fft2(white)
    fy = np.fft.fftfreq(h)[:, None] * ay
    fx = np.fft.fftfreq(w)[None, :] * ax
    f = np.sqrt(fx * fx + fy * fy)
    f[0, 0] = 1.0
    filt = f ** (-beta)
    filt[0, 0] = 0.0
    n = np.fft.ifft2(F * filt).real
    n -= n.mean()
    n /= (n.std() + 1e-9)
    return np.clip(0.5 + 0.21 * n, 0.0, 1.0)


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a + 1e-9), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def mixc(c0, c1, t):
    c0 = np.asarray(c0, np.float32)
    c1 = np.asarray(c1, np.float32)
    if c0.ndim == 1:
        c0 = c0[None, None, :]
    if c1.ndim == 1:
        c1 = c1[None, None, :]
    return c0 * (1.0 - t[..., None]) + c1 * t[..., None]


def tint(col, color, amt):
    """Blend rgb image `col` toward constant `color` by amt (HxW)."""
    color = np.array(color, np.float32)
    return col * (1.0 - amt[..., None]) + color[None, None, :] * amt[..., None]


def normal_from_height(hm, strength=2.0, wrap=True):
    if wrap:
        dx = (np.roll(hm, -1, axis=1) - np.roll(hm, 1, axis=1)) * 0.5
        dy = (np.roll(hm, -1, axis=0) - np.roll(hm, 1, axis=0)) * 0.5
    else:
        dy, dx = np.gradient(hm.astype(np.float32))
    nx = -dx * strength
    ny = dy * strength
    nz = np.ones_like(hm, np.float32)
    l = np.sqrt(nx * nx + ny * ny + nz * nz)
    return np.stack([nx / l * 0.5 + 0.5, ny / l * 0.5 + 0.5, nz / l * 0.5 + 0.5], axis=-1)


def save_rgb(name, arr, quality=88):
    a = (np.clip(arr, 0.0, 1.0) * 255.0 + 0.5).astype(np.uint8)
    im = Image.fromarray(a, "RGB")
    p = OUT / name
    if name.lower().endswith((".jpg", ".jpeg")):
        im.save(p, quality=quality, subsampling=0, optimize=True)
    else:
        im.save(p, optimize=True)
    return p


def save_mask(canvas, path, w, h, channel, nch=2):
    """Sample a (w,h) coverage mask onto a w×h PIL L image for text drawing."""
    return canvas


def make_orm(ao, rough, metal):
    ao = np.clip(ao, 0, 1)
    r = np.clip(rough, 0, 1)
    m = np.clip(metal, 0, 1) * np.ones_like(r)
    return np.stack([ao, r, m], axis=-1)


def font(path, size):
    return ImageFont.truetype(path, size)


def draw_spaced(draw, xy, text, fnt, fill, spacing=0, anchor_mid=True):
    """Draw text with extra letter spacing; xy is the centre (or left baseline)."""
    widths = [draw.textlength(ch, font=fnt) for ch in text]
    total = sum(widths) + spacing * (len(text) - 1)
    x = xy[0] - total / 2 if anchor_mid else xy[0]
    for ch, w in zip(text, widths):
        draw.text((x, xy[1]), ch, font=fnt, fill=fill, anchor="lm")
        x += w + spacing
    return total


def text_mask(w, h, text, fpath, size, xy, spacing=0, stroke=0, anchor="mm"):
    im = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(im)
    fnt = font(fpath, size)
    if spacing == 0 and anchor in ("mm", "lm", "rm"):
        d.text(xy, text, font=fnt, fill=255, anchor=anchor, stroke_width=stroke, stroke_fill=255)
    else:
        widths = [d.textlength(ch, font=fnt) for ch in text]
        total = sum(widths) + spacing * (len(text) - 1)
        x = xy[0] - total / 2 if anchor[0] == "m" else xy[0]
        for ch, w in zip(text, widths):
            d.text((x + w / 2, xy[1]), ch, font=fnt, fill=255, anchor="mm", stroke_width=stroke, stroke_fill=255)
            x += w + spacing
    return np.asarray(im, np.float32) / 255.0


def blur_mask(m, r):
    im = Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8), "L")
    im = im.filter(ImageFilter.GaussianBlur(r))
    return np.asarray(im, np.float32) / 255.0


def shift2d(m, dx, dy):
    out = np.zeros_like(m)
    h, w = m.shape
    xs0, xs1 = max(0, dx), min(w, w + dx)
    ys0, ys1 = max(0, dy), min(h, h + dy)
    out[ys0:ys1, xs0:xs1] = m[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx]
    return out


def emboss_text(rgb, mask, color, depth=3, hi=0.55, lo=0.6, blur_r=1.4):
    """Composite gold-coloured text with pseudo bevel into an RGB float array."""
    dm = mask
    bl = blur_mask(dm, blur_r)
    sh = blur_mask(shift2d(dm, depth, depth + 1), blur_r)
    hl = blur_mask(shift2d(dm, -depth, -depth), blur_r)
    col = np.array(color, np.float32)[None, None, :] * np.ones_like(rgb)
    col = col * (1.0 + 0.28 * hl[..., None] - 0.42 * sh[..., None])
    # shadow cast on the background
    rgb = rgb * (1.0 - (1.0 - dm[..., None]) * np.clip(sh * 1.25, 0, 1)[..., None] * lo)
    out = rgb * (1.0 - dm[..., None]) + np.clip(col, 0, 1.3) * dm[..., None]
    # rim highlight along upper-left edge of glyphs
    edge = np.clip(hl - bl * 0.85, 0, 1) * dm
    out = out + edge[..., None] * np.array([0.55, 0.42, 0.2], np.float32) * hi
    return out


def stamp_seal(rgb, cx, cy, size, chars="漕", color=(0.66, 0.11, 0.07), text_color=(1.0, 0.92, 0.8), font_path=F_KAI):
    """Draw a square vermilion seal with carved characters (rounded, slightly worn)."""
    h, w = rgb.shape[:2]
    ss = 2
    im = Image.new("RGBA", (size * ss, size * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = tuple(int(v * 255) for v in color) + (255,)
    d.rounded_rectangle([2, 2, size * ss - 3, size * ss - 3], radius=size * ss // 9, fill=c)
    # inner cut line
    d.rounded_rectangle([int(size * ss * 0.09), int(size * ss * 0.09), int(size * ss * 0.91), int(size * ss * 0.91)],
                        radius=size * ss // 12, outline=(255, 225, 195, 190), width=max(2, size * ss // 48))
    fnt = font(font_path, int(size * ss * 0.68))
    d.text((size * ss / 2, size * ss / 2 - size * ss * 0.015), chars, font=fnt, fill=tuple(int(v * 255) for v in text_color) + (255,), anchor="mm")
    im = im.resize((size, size), Image.LANCZOS)
    a = np.asarray(im, np.float32) / 255.0
    # worn edges
    yy, xx = np.mgrid[0:size, 0:size]
    rn = np.random.default_rng(int(cx * 13 + cy * 7) + size)
    wear = np.clip(0.82 + 0.3 * rn.random((size, size)), 0, 1)
    a[..., 3] *= wear
    x0, y0 = int(cx - size / 2), int(cy - size / 2)
    xa, ya = max(0, x0), max(0, y0)
    xb, yb = min(w, x0 + size), min(h, y0 + size)
    if xb <= xa or yb <= ya:
        return rgb
    sub = a[ya - y0:yb - y0, xa - x0:xb - x0]
    al = sub[..., 3:4]
    rgb[ya:yb, xa:xb, :] = rgb[ya:yb, xa:xb, :] * (1 - al) + sub[..., :3] * al
    return rgb


def paper_grain(h, w, seed=1, amt=0.05):
    n = pnoise(h, w, seed, beta=0.4, ax=1.0, ay=1.0)
    f = pnoise(h, w, seed + 1, beta=0.9, ax=5.0, ay=5.0)
    return 1.0 + (n - 0.5) * amt * 3.0 + (f - 0.5) * amt * 2.0


# =============================================================================
#  WOOD / PAINT / PLASTER
# =============================================================================
def tex_hull_teal():
    W, H = 2048, 1024
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    n_big = pnoise(H, W, 11, beta=2.6)
    n_streak = pnoise(H, W, 12, beta=1.7, ax=5.5, ay=0.2)     # vertical drips
    n_brush = pnoise(H, W, 13, beta=1.4, ax=0.35, ay=6.0)     # horizontal brush
    n_fine = pnoise(H, W, 14, beta=0.5, ax=1.0, ay=1.0)
    n_cloud = pnoise(H, W, 15, beta=2.2, ax=2.2, ay=1.4)

    col = mixc((0.020, 0.125, 0.150), (0.045, 0.235, 0.270), n_big)
    col = tint(col, (0.075, 0.31, 0.34), np.clip((n_brush - 0.5) * 0.55, 0, 1) * 0.55)
    col = tint(col, (0.012, 0.085, 0.105), np.clip((0.5 - n_brush) * 0.6, 0, 1) * 0.45)

    # plate seams: 4 vertical butt seams, 2 horizontal strakes
    vseam = np.zeros((H, W), np.float32)
    for k in range(4):
        sx = W * k / 4.0
        dx = ((xx - sx + W / 2) % W) - W / 2
        vseam = np.maximum(vseam, np.exp(-(dx / 2.2) ** 2))
        vseam = np.maximum(vseam, 0.35 * np.exp(-((dx - 5.0) / 2.4) ** 2))
    hseam = np.zeros((H, W), np.float32)
    for sy in (H * 0.5, 0.0):
        dy = ((yy - sy + H / 2) % H) - H / 2
        hseam = np.maximum(hseam, np.exp(-(dy / 2.2) ** 2))
        hseam = np.maximum(hseam, 0.35 * np.exp(-((dy - 5.0) / 2.4) ** 2))

    # rivets along seams (periodic)
    rv = np.zeros((H, W), np.float32)
    for k in range(4):
        sx = W * k / 4.0
        for off, ph in ((-15, 6), (15, 21)):
            dx = ((xx - (sx + off) + W / 2) % W) - W / 2
            dy = ((yy - ph) % 30) - 15
            rv = np.maximum(rv, np.exp(-(dx * dx + dy * dy) / (2 * 2.6 ** 2)))
    for sy in (H * 0.5, 0.0):
        for off, ph in ((-15, 6), (15, 21)):
            dy = ((yy - (sy + off) + H / 2) % H) - H / 2
            dx = ((xx - ph) % 30) - 15
            rv = np.maximum(rv, np.exp(-(dx * dx + dy * dy) / (2 * 2.6 ** 2)))

    # drips & salt bloom
    drip = np.clip((n_streak - 0.56) * 3.0, 0, 1)
    drip = drip * (0.4 + 0.6 * smoothstep(0.0, 1.0, yy / H))
    col = tint(col, (0.020, 0.070, 0.068), drip * 0.62)
    bloom = np.clip((n_cloud - 0.60) * 3.6, 0, 1)
    col = tint(col, (0.32, 0.48, 0.46), bloom * 0.34)
    # paint wear along seams / rivets (pale undercoat showing)
    wear = np.clip((n_fine - 0.62) * 5.0, 0, 1) * np.clip(vseam + hseam + rv, 0, 1)
    col = tint(col, (0.42, 0.50, 0.46), wear * 0.55)

    col = col * (1.0 - 0.62 * vseam[..., None] * (1 - 0.3 * rv[..., None])) * (1.0 - 0.55 * hseam[..., None] * (1 - 0.3 * rv[..., None]))
    col = col + (rv * 0.07)[..., None] * np.array([0.6, 0.85, 0.85], np.float32)
    col *= (0.94 + 0.12 * n_fine)[..., None]
    save_rgb("hull_teal_base.jpg", col, quality=87)

    hgt = (-1.0 * vseam - 0.9 * hseam + 0.85 * rv + 0.45 * (n_big - 0.5) + 0.16 * (n_brush - 0.5) + 0.08 * (n_fine - 0.5)
           + 0.25 * bloom)
    save_rgb("hull_teal_normal.jpg", normal_from_height(hgt, strength=4.2), quality=90)
    rough = 0.34 + 0.22 * (n_big - 0.5) + 0.20 * drip + 0.10 * (n_fine - 0.5) + 0.16 * bloom - 0.10 * rv + 0.08 * wear
    ao = 1.0 - 0.35 * vseam - 0.3 * hseam - 0.25 * drip
    save_rgb("hull_teal_orm.jpg", make_orm(ao, rough, 0.10), quality=86)


def tex_hull_red():
    W = H = 1024
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    n_big = pnoise(H, W, 31, beta=2.5)
    n_streak = pnoise(H, W, 32, beta=1.8, ax=4.0, ay=0.25)
    n_fine = pnoise(H, W, 33, beta=0.5)
    n_algae = pnoise(H, W, 34, beta=2.0, ax=2.5, ay=2.5)
    col = mixc((0.22, 0.070, 0.045), (0.40, 0.13, 0.075), n_big)
    col = tint(col, (0.50, 0.21, 0.11), np.clip((n_streak - 0.54) * 2.4, 0, 1) * 0.36)
    col = tint(col, (0.065, 0.085, 0.055), np.clip((n_algae - 0.55) * 3.0, 0, 1) * 0.55)
    col = tint(col, (0.55, 0.42, 0.32), np.clip((n_fine - 0.68) * 5.0, 0, 1) * 0.35)
    # barnacle / salt speckles: thresholded high-frequency noise
    sp = pnoise(H, W, 36, beta=0.0, ax=1.0, ay=1.0)
    spk = np.clip((sp - 0.76) * 14.0, 0, 1) * np.clip((n_algae - 0.45) * 2.5, 0, 1)
    col = tint(col, (0.72, 0.66, 0.52), spk * 0.7)
    col *= (0.93 + 0.14 * n_fine)[..., None]
    save_rgb("hull_red_base.jpg", col, quality=86)
    rough = 0.55 + 0.22 * (n_big - 0.5) + 0.18 * n_algae - 0.12 * spk
    ao = 1.0 - 0.25 * np.clip((n_algae - 0.55) * 2.5, 0, 1)
    save_rgb("hull_red_orm.jpg", make_orm(ao, rough, 0.04), quality=85)
    save_rgb("hull_red_normal.jpg", normal_from_height(0.5 * n_algae + 0.35 * n_big + 0.30 * spk, strength=6.0), quality=88)


def wood_grain(H, W, seed, rings=26, stretch=9.0, warp=0.6, fine_amt=0.25):
    """Long-grain wood height field running along the image Y axis (periodic)."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    warp_n = pnoise(H, W, seed, beta=2.2, ax=1.8, ay=1.2)
    fine = pnoise(H, W, seed + 1, beta=1.2, ax=stretch, ay=0.22)
    streaks = pnoise(H, W, seed + 2, beta=0.9, ax=stretch * 2.2, ay=0.12)
    pores = pnoise(H, W, seed + 3, beta=0.3, ax=4.0, ay=0.5)
    # grain lines: periodic in x via sine of x scaled by warp noise + slow y drift
    phase = xx / W * rings * 2 * math.pi + (warp_n - 0.5) * 8.0 * warp + (yy / H) * 2 * math.pi * 1.0
    ridge = 0.5 + 0.5 * np.sin(phase + np.sin(phase * 0.37) * 1.6)
    g = 0.46 * ridge + 0.34 * fine + 0.28 * streaks + 0.16 * pores
    g = np.clip((g - 0.5) * 1.55 + 0.5, 0, 1)
    return g, fine, streaks, pores


def tex_wood(name, dark, mid, light, seed, rings=24, rough_base=0.46, normal_strength=2.6, rough_var=0.16, metal=0.0):
    H = W = 1024
    g, fine, streaks, pores = wood_grain(H, W, seed, rings=rings)
    col = mixc(dark, mid, smoothstep(0.15, 0.62, g))
    col = mixc(col, light, smoothstep(0.62, 0.95, g) * 0.85)
    # occasional darker mineral streaks
    col = tint(col, tuple(np.array(dark) * 0.62), np.clip((streaks - 0.6) * 3.6, 0, 1) * 0.55)
    col = tint(col, tuple(np.minimum(np.array(light) * 1.15, 1.0)), np.clip((pores - 0.63) * 4.0, 0, 1) * 0.28)
    save_rgb(name + "_base.jpg", col, quality=88)
    hgt = 0.75 * g + 0.25 * fine + 0.2 * pores
    save_rgb(name + "_normal.jpg", normal_from_height(hgt, strength=normal_strength), quality=88)
    rough = rough_base + rough_var * (g - 0.5) + 0.12 * (pores - 0.5)
    ao = 0.86 + 0.14 * smoothstep(0.2, 0.7, g)
    save_rgb(name + "_orm.jpg", make_orm(ao, rough, metal), quality=84)


def tex_plaster():
    W = H = 1024
    n_big = pnoise(H, W, 51, beta=2.6, ax=1.0, ay=1.0)
    n_med = pnoise(H, W, 52, beta=1.9, ax=1.8, ay=1.8)
    n_trowel = pnoise(H, W, 53, beta=1.3, ax=0.6, ay=4.5)
    n_fine = pnoise(H, W, 54, beta=0.4)
    n_damp = pnoise(H, W, 55, beta=2.8, ax=1.6, ay=2.6)
    col = mixc((0.80, 0.735, 0.615), (0.93, 0.885, 0.78), n_big)
    col = tint(col, (0.84, 0.80, 0.72), np.clip((n_trowel - 0.52) * 2.2, 0, 1) * 0.35)
    col = tint(col, (0.60, 0.50, 0.36), np.clip((n_damp - 0.56) * 2.6, 0, 1) * 0.40)
    col = tint(col, (0.98, 0.95, 0.86), np.clip((n_med - 0.60) * 2.6, 0, 1) * 0.4)
    col *= (0.955 + 0.09 * n_fine)[..., None]
    # hairline cracks
    rng = np.random.default_rng(56)
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    for _ in range(7):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        pts = [(x, y)]
        ang = rng.uniform(0, 2 * math.pi)
        for _s in range(rng.integers(10, 28)):
            ang += rng.uniform(-0.55, 0.55)
            x += math.cos(ang) * rng.uniform(4, 12)
            y += math.sin(ang) * rng.uniform(4, 12)
            pts.append((x, y))
        d.line(pts, fill=255, width=1)
    cr = np.asarray(im.filter(ImageFilter.GaussianBlur(0.6)), np.float32) / 255.0
    col = tint(col, (0.34, 0.27, 0.20), cr * 0.5)
    save_rgb("plaster_base.jpg", col, quality=88)
    hgt = 0.65 * n_med + 0.55 * n_trowel + 0.12 * n_fine - 0.5 * cr
    save_rgb("plaster_normal.jpg", normal_from_height(hgt, strength=2.2), quality=87)
    rough = 0.80 + 0.12 * (n_big - 0.5) + 0.10 * (n_damp - 0.5) - 0.05 * cr
    ao = 0.9 + 0.1 * n_med
    save_rgb("plaster_orm.jpg", make_orm(ao, rough, 0.0), quality=84)


def tex_deck():
    W, H = 2048, 1024
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nplank = 24
    pw = W / nplank
    idx = np.floor(xx / pw).astype(np.int32) % nplank
    fx = (xx % pw) / pw  # 0..1 across plank
    rng = np.random.default_rng(71)
    pal = np.array([[0.52, 0.345, 0.19], [0.58, 0.395, 0.22], [0.46, 0.30, 0.165], [0.63, 0.44, 0.25],
                    [0.55, 0.37, 0.205], [0.49, 0.32, 0.175], [0.60, 0.41, 0.23], [0.43, 0.275, 0.15]], np.float32)
    pick = rng.integers(0, len(pal), nplank)
    base = pal[pick][idx]  # HxWx3
    # grain: stretched noise + per-plank offset
    g1 = pnoise(H, W, 72, beta=1.5, ax=7.0, ay=0.22)
    g2 = pnoise(H, W, 73, beta=1.0, ax=14.0, ay=0.10)
    g3 = pnoise(H, W, 74, beta=0.45, ax=2.0, ay=2.0)
    g = np.clip(0.55 * g1 + 0.3 * g2 + 0.15 * g3, 0, 1)
    col = base * (0.74 + 0.52 * g[..., None])
    col = tint(col, (0.70, 0.50, 0.29), np.clip((g1 - 0.55) * 2.4, 0, 1) * 0.28)
    col = tint(col, (0.22, 0.13, 0.07), np.clip((0.45 - g2) * 2.6, 0, 1) * 0.35)
    # edge shading of each plank (worn light edges, darker near caulk)
    edge_dark = smoothstep(0.0, 0.09, fx) * smoothstep(0.0, 0.09, 1 - fx)
    col = col * (0.78 + 0.22 * edge_dark[..., None])
    # caulk seams
    seam = 1.0 - smoothstep(0.0, 0.055, np.minimum(fx, 1 - fx))
    col = tint(col, (0.040, 0.032, 0.026), np.clip(seam * 1.15, 0, 1))
    # butt joints (staggered): per-plank 2 joints
    butt = np.zeros((H, W), np.float32)
    nail = np.zeros((H, W), np.float32)
    joint_h = np.zeros((H, W), np.float32)
    for p in range(nplank):
        x0, x1 = p * pw, (p + 1) * pw
        for j in range(2):
            jy = ((p * 0.37 + j * 0.5 + 0.11 * rng.random()) % 1.0) * H
            ph = ((p * 0.21 + j * 0.5 + 0.07 * rng.random()) % 1.0) * H
            for jy_ in (jy, jy + H, jy - H):
                band = np.exp(-((yy - jy_) / 1.9) ** 2) * ((xx >= x0) & (xx < x1))
                butt = np.maximum(butt, band)
                for nx_ in (x0 + pw * 0.28, x0 + pw * 0.72):
                    for dy_ in (-10, 10):
                        d2 = (xx - nx_) ** 2 + (yy - (jy_ + dy_)) ** 2
                        nail = np.maximum(nail, np.exp(-d2 / (2 * 2.3 ** 2)))
    col = tint(col, (0.055, 0.040, 0.03), np.clip(butt * 1.2, 0, 1) * 0.9)
    col = tint(col, (0.10, 0.09, 0.08), np.clip(nail * 1.4, 0, 1))
    # subtle wear: lighter footpath patches, dark damp patches
    nw = pnoise(H, W, 75, beta=2.4, ax=1.2, ay=1.2)
    nd = pnoise(H, W, 76, beta=2.6, ax=2.5, ay=1.0)
    col = tint(col, (0.68, 0.52, 0.34), np.clip((nw - 0.58) * 2.6, 0, 1) * 0.30)
    col = tint(col, (0.16, 0.11, 0.075), np.clip((nd - 0.58) * 2.8, 0, 1) * 0.45)
    col *= (0.94 + 0.12 * g3)[..., None]
    save_rgb("deck_base.jpg", col, quality=87)

    hgt = (-1.2 * np.clip(seam, 0, 1) - 1.0 * np.clip(butt, 0, 1) + 0.8 * nail + 0.38 * (g - 0.5) + 0.10 * (g3 - 0.5)
           + 0.25 * (g2 - 0.5))
    save_rgb("deck_normal.jpg", normal_from_height(hgt, strength=4.0, wrap=False), quality=89)
    rough = 0.74 + 0.12 * (g - 0.5) + 0.10 * seam + 0.14 * np.clip((nd - 0.55) * 2.5, 0, 1) - 0.10 * np.clip((nw - 0.6) * 2.5, 0, 1) + 0.1 * nail
    ao = 1.0 - 0.42 * np.clip(seam, 0, 1) - 0.3 * np.clip(butt, 0, 1) - 0.12 * np.clip((0.45 - g2) * 2.0, 0, 1)
    save_rgb("deck_orm.jpg", make_orm(ao, rough, 0.0), quality=85)


# =============================================================================
#  ROOF CERAMICS
# =============================================================================
def tex_roof_pan():
    """Basalt-grey pan-tile bed seen between the half-round tube tiles."""
    W = H = 1024
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    n_big = pnoise(H, W, 91, beta=2.4, ax=1.2, ay=1.6)
    n_fine = pnoise(H, W, 92, beta=0.6)
    n_moss = pnoise(H, W, 93, beta=2.2, ax=3.0, ay=2.0)
    n_streak = pnoise(H, W, 94, beta=1.6, ax=4.0, ay=0.3)
    ncourse = 8
    course = np.floor(yy / (H / ncourse)).astype(np.int32)
    fy = (yy % (H / ncourse)) / (H / ncourse)
    ncol = 4
    colx = np.floor(xx / (W / ncol)).astype(np.int32)
    rng = np.random.default_rng(95)
    tint_ = rng.uniform(0.84, 1.16, (ncourse, ncol, 3)).astype(np.float32)
    c = tint_[course % ncourse, colx % ncol]
    base = mixc((0.085, 0.105, 0.125), (0.165, 0.195, 0.215), n_big) * c
    # each pan tile is slightly concave in x: darker at its centre, lighter at overlap ridges
    fx = (xx % (W / ncol)) / (W / ncol)
    conc = 0.72 + 0.40 * np.abs(fx - 0.5) * 2.0
    base *= conc[..., None]
    # course overlap: dark groove at the bottom edge of each course (water runs down = +y)
    lip = np.exp(-((fy - 0.0) / 0.035) ** 2) + np.exp(-((fy - 1.0) / 0.05) ** 2) * 0.7
    lipshadow = np.exp(-((fy - 0.10) / 0.10) ** 2)
    base *= (1.0 - 0.55 * np.clip(lip, 0, 1) - 0.25 * lipshadow)[..., None]
    # moss/lichen in grooves + damp streaks
    base = tint(base, (0.11, 0.14, 0.085), np.clip((n_moss - 0.55) * 3.0, 0, 1) * 0.5)
    base = tint(base, (0.36, 0.40, 0.42), np.clip((n_streak - 0.60) * 3.0, 0, 1) * 0.32)
    base *= (0.9 + 0.2 * n_fine)[..., None]
    save_rgb("rooftile_base.jpg", base, quality=87)
    hgt = 0.9 * np.abs(fx - 0.5) * 2.0 * 0.5 - 1.3 * np.clip(lip, 0, 1) + 0.35 * (n_big - 0.5) + 0.14 * (n_fine - 0.5)
    save_rgb("rooftile_normal.jpg", normal_from_height(hgt, strength=4.5, wrap=False), quality=88)
    rough = 0.48 + 0.18 * (n_big - 0.5) + 0.22 * np.clip((n_moss - 0.52) * 2.5, 0, 1) + 0.1 * np.clip(lip, 0, 1)
    ao = 1.0 - 0.45 * np.clip(lip, 0, 1) - 0.2 * np.clip((0.5 - np.abs(fx - 0.5) * 2) * 1.5, 0, 1)
    save_rgb("rooftile_orm.jpg", make_orm(ao, rough, 0.06), quality=85)


def tex_tile_tube():
    """Glazed slate-blue ceramic for half-round tube tiles / ridges. Tiles along +Y."""
    W, H = 256, 1024
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    n_big = pnoise(H, W, 111, beta=2.0, ax=1.0, ay=2.4)
    n_fine = pnoise(H, W, 112, beta=0.5)
    n_worn = pnoise(H, W, 113, beta=1.6, ax=1.0, ay=3.0)
    nseg = 4
    seg = np.floor(yy / (H / nseg)).astype(np.int32) % nseg
    fy = (yy % (H / nseg)) / (H / nseg)
    rng = np.random.default_rng(114)
    tone = rng.uniform(0.82, 1.18, (nseg, 3)).astype(np.float32)
    base = mixc((0.075, 0.098, 0.118), (0.185, 0.220, 0.245), np.clip(0.5 * n_big + 0.5 * n_worn, 0, 1)) * tone[seg]
    # glaze highlight along the crest (u~0.5)
    crest = np.exp(-((xx / W - 0.5) / 0.22) ** 2)
    base = base + (crest * (0.10 + 0.10 * n_worn))[..., None] * np.array([0.7, 0.85, 1.0], np.float32)
    # overlap joint at start of each tile (shadow + worn rim)
    joint = np.exp(-(np.minimum(fy, 1 - fy) / 0.035) ** 2)
    rim = np.exp(-((fy - 0.055) / 0.030) ** 2)
    base *= (1.0 - 0.62 * joint)[..., None]
    base = base + (rim * 0.14 * crest)[..., None] * np.array([0.7, 0.82, 0.95], np.float32)
    # pale lime / lichen worn patches
    base = tint(base, (0.42, 0.46, 0.44), np.clip((n_worn - 0.62) * 3.0, 0, 1) * 0.34 * crest)
    base = tint(base, (0.10, 0.13, 0.08), np.clip((n_big - 0.60) * 3.0, 0, 1) * 0.3 * (1 - crest))
    base *= (0.9 + 0.2 * n_fine)[..., None]
    save_rgb("tileglaze_base.jpg", base, quality=88)
    hgt = -1.2 * joint + 0.5 * rim + 0.3 * (n_big - 0.5) + 0.1 * (n_fine - 0.5)
    save_rgb("tileglaze_normal.jpg", normal_from_height(hgt, strength=3.5, wrap=False), quality=88)
    rough = 0.30 + 0.18 * (n_big - 0.5) + 0.14 * joint + 0.16 * np.clip((n_worn - 0.6) * 3.0, 0, 1)
    ao = 1.0 - 0.5 * joint
    save_rgb("tileglaze_orm.jpg", make_orm(ao, rough, 0.12), quality=85)


def tex_tile_end():
    """Circular eave tile cap (瓦当) with a stylised cloud/coin motif."""
    S = 256
    ss = 2
    n = S * ss
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    cx = cy = n / 2.0
    r = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / (n / 2.0)
    ang = np.arctan2(yy - cy, xx - cx)
    rng = np.random.default_rng(131)
    base = np.zeros((n, n, 3), np.float32) + np.array([0.105, 0.13, 0.15], np.float32)
    # raised outer rim
    rim = smoothstep(0.80, 0.86, r) * (1 - smoothstep(0.96, 1.0, r))
    base = base + rim[..., None] * np.array([0.22, 0.25, 0.26], np.float32)
    base[r > 0.995] = np.array([0.02, 0.025, 0.03], np.float32)
    # inner ring
    ring = np.exp(-((r - 0.56) / 0.045) ** 2)
    base += ring[..., None] * np.array([0.34, 0.28, 0.17], np.float32)
    # four cloud/coin petals (brass tinted), k=4 lobes
    petal = (0.5 + 0.5 * np.cos(4 * ang)) * (1 - smoothstep(0.38, 0.52, r)) * smoothstep(0.16, 0.22, r)
    base = base * (1 - petal[..., None] * 0.85) + petal[..., None] * 0.85 * np.array([0.55, 0.43, 0.22], np.float32)
    boss = 1 - smoothstep(0.13, 0.19, r)
    base = base * (1 - boss[..., None]) + boss[..., None] * np.array([0.72, 0.56, 0.27], np.float32)
    base *= (0.86 + 0.28 * pnoise(n, n, 132, beta=1.2, ax=2.0, ay=2.0))[..., None]
    im = Image.fromarray((np.clip(base, 0, 1) * 255).astype(np.uint8), "RGB").resize((S, S), Image.LANCZOS)
    im.save(OUT / "tileend_base.jpg", quality=90)


# =============================================================================
#  FABRICS: TARPS, ROPE
# =============================================================================
def tex_tarp(name, dark, mid, light, seed, stencil=None, stripe=False):
    """Tarp variants derived from the CC0 ambientCG Fabric028 canvas (base/normal/ORM)."""
    W = H = 1024
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    src = Image.open(OUT / "cc_canvas_base.jpg").convert("RGB").resize((W, H), Image.LANCZOS)
    raw = np.asarray(src, np.float32) / 255.0
    lum = raw.mean(axis=2)
    lum = (lum - lum.mean()) / (lum.std() + 1e-6)
    t = np.clip(0.5 + 0.26 * lum, 0, 1)
    n_big = pnoise(H, W, seed, beta=2.5, ax=1.2, ay=1.2)
    n_med = pnoise(H, W, seed + 1, beta=1.8)
    base = mixc(dark, mid, t)
    base = mixc(base, light, np.clip((t - 0.58) * 2.2, 0, 1) * 0.75)
    base = mixc(base, dark, np.clip((0.42 - t) * 2.4, 0, 1) * 0.6)
    # large-scale fading + damp stains
    base = tint(base, tuple(np.minimum(np.array(light) * 1.12, 1.0)), np.clip((n_big - 0.52) * 2.2, 0, 1) * 0.34)
    stain = np.clip((pnoise(H, W, seed + 3, beta=2.8, ax=2.2, ay=1.4) - 0.56) * 2.8, 0, 1)
    base = tint(base, tuple(np.array(dark) * 0.5), stain * 0.55)
    # tarpaulin panel seam lines + stitch ticks
    for sx in (W * 0.5, 0.0):
        dx = ((xx - sx + W / 2) % W) - W / 2
        base = tint(base, tuple(np.array(dark) * 0.48), np.exp(-(dx / 3.2) ** 2) * 0.65)
        base = tint(base, tuple(np.minimum(np.array(light) * 1.1, 1.0)), np.exp(-((dx - 5.0) / 1.8) ** 2) * 0.35)
    if stencil:
        base = stamp_stencil(base, stencil)
    base *= (0.94 + 0.12 * np.clip(0.5 + 0.24 * n_med, 0, 1))[..., None]
    save_rgb(name + "_base.jpg", base, quality=88)
    Image.open(OUT / "cc_canvas_normal.jpg").convert("RGB").resize((W, H), Image.LANCZOS).save(OUT / "tarp_normal.jpg", quality=90, subsampling=0, optimize=True)
    Image.open(OUT / "cc_canvas_orm.jpg").convert("RGB").resize((W, H), Image.LANCZOS).save(OUT / "tarp_orm.jpg", quality=86, subsampling=0, optimize=True)


def stamp_stencil(rgb, chars):
    """Faded cream stencil characters painted on tarp (e.g. 漕 / 枫桥)."""
    h, w = rgb.shape[:2]
    mask = np.zeros((h, w), np.float32)
    for i, (ch, cx, cy, size, rot) in enumerate(chars):
        im = Image.new("L", (size, size), 0)
        d = ImageDraw.Draw(im)
        fnt = font(F_HEI, int(size * 0.78))
        d.text((size / 2, size / 2), ch, font=fnt, fill=255, anchor="mm")
        im = im.rotate(rot, resample=Image.BICUBIC, expand=False)
        a = np.asarray(im, np.float32) / 255.0
        x0, y0 = int(cx - size / 2), int(cy - size / 2)
        xa, ya, xb, yb = max(0, x0), max(0, y0), min(w, x0 + size), min(h, y0 + size)
        mask[ya:yb, xa:xb] = np.maximum(mask[ya:yb, xa:xb], a[ya - y0:yb - y0, xa - x0:xb - x0])
    # erode / distress
    wear = np.clip((pnoise(h, w, 181, beta=0.9, ax=2.0, ay=2.0) - 0.34) * 3.2, 0, 1)
    m = mask * (0.45 + 0.55 * wear) * 0.82
    return rgb * (1 - m[..., None]) + m[..., None] * np.array([0.86, 0.80, 0.64], np.float32)


def tex_rope():
    W = H = 512
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u = xx / W
    v = yy / H
    n_big = pnoise(H, W, 161, beta=2.0, ax=1.5, ay=3.0)
    n_fiber = pnoise(H, W, 162, beta=0.6, ax=6.0, ay=1.5)
    # three strands twisting diagonally (periodic in both axes)
    strand = np.sin(2 * math.pi * (3.0 * u + 5.0 * v) + 0.7 * np.sin(2 * math.pi * v * 2))
    strand2 = np.sin(2 * math.pi * (3.0 * u + 5.0 * v + 0.33))
    ridge = np.clip(strand * 0.6 + 0.4, 0, 1)
    valley = np.clip(-strand2, 0, 1)
    fiber = 0.5 + 0.5 * np.sin(2 * math.pi * (u * 26 + v * 7 + 0.25 * np.sin(v * 2 * math.pi * 5)))
    base = mixc((0.26, 0.185, 0.10), (0.72, 0.58, 0.38), np.clip(0.35 + 0.5 * ridge + 0.25 * (n_fiber - 0.5) + 0.2 * (n_big - 0.5), 0, 1))
    base = base * (0.72 + 0.28 * fiber)[..., None]
    base = tint(base, (0.09, 0.065, 0.04), valley * 0.72)
    base = tint(base, (0.82, 0.72, 0.52), np.clip((n_big - 0.58) * 2.6, 0, 1) * 0.25 * ridge)
    save_rgb("rope_base.jpg", base, quality=88)
    hgt = 0.9 * ridge + 0.35 * fiber + 0.25 * (n_big - 0.5) - 0.5 * valley
    save_rgb("rope_normal.jpg", normal_from_height(hgt, strength=3.5), quality=88)


# =============================================================================
#  EMISSIVE / DECALS / GRAPHICS
# =============================================================================
def tex_window_glow():
    S = 512
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    u = xx / S
    v = yy / S  # 0 top .. 1 bottom
    g = np.clip(1.0 - 0.55 * ((u - 0.5) ** 2 * 2.2 + (v - 0.56) ** 2 * 2.0), 0.2, 1.0)
    col = mixc((0.78, 0.36, 0.10), (1.0, 0.86, 0.55), smoothstep(0.15, 0.98, g))
    # paper fibre / seams
    n = pnoise(S, S, 201, beta=1.2, ax=1.5, ay=1.5)
    col *= (0.90 + 0.2 * n)[..., None]
    # faint silhouette of interior furniture and window mullions (drawn darker, lower emission)
    yy_i = v * S
    shadow = np.zeros((S, S), np.float32)
    # table/lamp silhouette at the lower part
    shadow += 0.34 * smoothstep(0.70, 0.76, v) * (0.55 + 0.45 * np.cos((u - 0.46) * math.pi * 2.6))
    shadow += 0.25 * np.exp(-((u - 0.30) / 0.09) ** 2) * smoothstep(0.42, 0.6, v) * (1 - smoothstep(0.78, 0.86, v))
    shadow += 0.20 * np.exp(-((u - 0.74) / 0.05) ** 2) * smoothstep(0.36, 0.5, v) * (1 - smoothstep(0.66, 0.74, v))
    # paper panel grid (screens)
    for gx in (0.33, 0.66):
        shadow += 0.30 * np.exp(-((u - gx) / 0.018) ** 2)
    for gy in (0.42,):
        shadow += 0.25 * np.exp(-((v - gy) / 0.022) ** 2)
    col *= (1.0 - 0.55 * np.clip(shadow, 0, 1))[..., None]
    col *= (0.86 + 0.26 * smoothstep(0.0, 0.22, v) * smoothstep(1.0, 0.8, v))[..., None]
    save_rgb("window_glow.jpg", col, quality=90)


def tex_lantern():
    W, H = 512, 256
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u = xx / W
    v = yy / H
    n = pnoise(H, W, 211, beta=1.6, ax=2.0, ay=2.0)
    # base silk gradient: hot centre, deeper red toward top/bottom
    core = np.exp(-((v - 0.52) / 0.34) ** 2)
    col = mixc((0.42, 0.035, 0.02), (0.95, 0.23, 0.06), np.clip(core * 1.05, 0, 1))
    col = mixc(col, (1.0, 0.58, 0.22), np.clip((core - 0.55) * 1.7, 0, 1) * 0.75)
    # bamboo ribs (vertical), 16 around
    rib = np.exp(-((np.abs(((u * 16) % 1.0) - 0.5) - 0.44) / 0.055) ** 2)
    col = col * (0.55 + 0.45 * (1 - rib[..., None] * 0.8))
    # gold bands & cloud scroll
    band = (smoothstep(0.085, 0.11, v) * (1 - smoothstep(0.135, 0.16, v)) + smoothstep(0.84, 0.865, v) * (1 - smoothstep(0.89, 0.915, v)))
    yy_g = np.abs(((v * 8) % 1.0) - 0.5)
    scroll = 0.5 + 0.5 * np.sin(u * 2 * math.pi * 8 + np.sin(v * 2 * math.pi * 8) * 1.2)
    col = tint(col, (1.0, 0.78, 0.36), band * (0.62 + 0.3 * scroll))
    # central gold medallion motif: small coin/character faint
    med = np.exp(-(((u - 0.5) / 0.07) ** 2 + ((v - 0.5) / 0.14) ** 2))
    # draw 福-like char via mask on one side (appears twice around the lantern)
    mask = np.zeros((H, W), np.float32)
    for cx in (0.25, 0.75):
        im = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(im)
        d.text((cx * W, 0.50 * H), "福", font=font(F_KAI, 78), fill=255, anchor="mm")
        mask = np.maximum(mask, np.asarray(im, np.float32) / 255.0)
    col = tint(col, (1.0, 0.82, 0.42), mask * 0.78)
    col *= (0.88 + 0.24 * n)[..., None]
    save_rgb("lantern_base.jpg", col, quality=90)


def tex_flag():
    W, H = 768, 448
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u = xx / W
    v = yy / H
    n = pnoise(H, W, 221, beta=1.6, ax=2.2, ay=2.2)
    n_fine = pnoise(H, W, 222, beta=0.5)
    # vermilion silk field with golden border & teal edge band
    rgb = mixc((0.50, 0.065, 0.035), (0.76, 0.135, 0.065), np.clip(0.35 + 0.65 * n, 0, 1) * 0.9)
    rgb = rgb * (0.88 + 0.24 * n_fine)[..., None]
    # weave
    weave = 0.5 + 0.5 * np.sin(xx * 2 * math.pi / 3.2) * np.sin(yy * 2 * math.pi / 3.2)
    rgb *= (0.94 + 0.10 * weave)[..., None]
    # borders
    def band(coord, a, b):
        return smoothstep(a - 0.008, a + 0.004, coord) * (1 - smoothstep(b - 0.004, b + 0.008, coord))
    outer = np.maximum.reduce([band(u, 0.018, 0.052) * ((v > 0.03) & (v < 0.97)), band(v, 0.06, 0.12), band(v, 0.88, 0.94),
                               (u > 0.012) & (u < 0.04) & (v > 0.03) & (v < 0.97)])
    edge = ((u < 0.022) | (u > 0.978)) | ((v < 0.035) | (v > 0.965))
    rgb = tint(rgb, (0.045, 0.12, 0.135), edge.astype(np.float32) * 0.95)
    gold = (0.93, 0.72, 0.30)
    rgb = tint(rgb, gold, np.clip(outer * 0.95, 0, 1))
    # gold ring with 漕
    cx, cy = 0.40 * W, 0.50 * H
    rr = np.sqrt((xx - cx) ** 2 + ((yy - cy) * 1.0) ** 2)
    ring = np.exp(-((rr - 132) / 6.0) ** 2) + np.exp(-((rr - 108) / 2.6) ** 2) * 0.8
    rgb = tint(rgb, gold, np.clip(ring, 0, 1) * 0.92)
    # clouds at right
    for (cxx, cyy, s) in ((0.80, 0.30, 1.0), (0.84, 0.66, 0.9)):
        X, Y = (xx / W - cxx) / s * 7.2, (yy / H - cyy) / s * 7.2
        cl = np.zeros_like(X)
        for (ox, oy, r) in ((0, 0, 1.25), (-1.15, 0.42, 0.95), (1.2, 0.36, 1.0), (-0.5, -0.75, 0.82), (0.62, -0.72, 0.78), (0.0, 0.82, 0.8)):
            cl = np.maximum(cl, np.exp(-(((X - ox) ** 2 + (Y - oy) ** 2) / (r * r)) ** 1.4 * 1.3))
        swirl = (np.sin(X * 4 + Y * 3) * 0.5 + 0.5) * 0.35 + 0.65
        rgb = tint(rgb, gold, np.clip(cl * (cl > 0.35) * swirl, 0, 1) * 0.72)
    mask = np.zeros((H, W), np.float32)
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    d.text((cx, cy - 4), "漕", font=font(F_KAI, 196), fill=255, anchor="mm")
    rgb = emboss_text(rgb, np.asarray(im, np.float32) / 255.0, (0.97, 0.80, 0.42), depth=3)
    # grime
    rgb = tint(rgb, (0.16, 0.09, 0.05), np.clip((pnoise(H, W, 223, beta=2.4, ax=1.4, ay=1.4) - 0.56) * 2.6, 0, 1) * 0.25)
    save_rgb("flag_base.jpg", rgb, quality=91)


def tex_plaque():
    W, H = 1024, 384
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    n = pnoise(H, W, 231, beta=1.9, ax=3.0, ay=0.8)
    nf = pnoise(H, W, 232, beta=0.6, ax=1.0, ay=1.0)
    # dark rosewood field with grain
    grain = 0.5 + 0.5 * np.sin(xx * 0.025 + 3.0 * pnoise(H, W, 233, beta=2.2, ax=0.6, ay=2.4)) + 0.25 * (n - 0.5)
    rgb = mixc((0.060, 0.030, 0.018), (0.135, 0.070, 0.038), np.clip(grain, 0, 1))
    rgb *= (0.9 + 0.2 * nf)[..., None]
    # gold frame lines
    def frame_lines(rgb, inset, width, col, amt=0.95):
        u = xx / W
        v = yy / H
        i = inset
        dist = np.minimum.reduce([np.abs(u - i), np.abs(u - (1 - i)), np.abs(v - i), np.abs((v - i) * (W / H))])
        m = np.exp(-(dist / (width)) ** 2)
        return tint(rgb, col, np.clip(m, 0, 1) * amt)
    gold = (0.86, 0.65, 0.28)
    rgb = frame_lines(rgb, 0.035, 0.007, gold, 0.9)
    rgb = frame_lines(rgb, 0.072, 0.0032, gold, 0.7)
    # corner fret knots (small gold squares)
    for (ux, uy) in ((0.085, 0.13), (0.915, 0.13), (0.085, 0.87), (0.915, 0.87)):
        d2 = (xx / W - ux) ** 2 + (yy / H - uy) ** 2
        rgb = tint(rgb, gold, np.exp(-d2 / 0.00035) * 0.8)
    # main characters 枫 桥 号
    mask = text_mask(W, H, "枫桥号", F_KAI, 236, (W * 0.44, H * 0.52), spacing=34)
    rgb = emboss_text(rgb, mask, (0.96, 0.80, 0.44), depth=4, hi=0.65, lo=0.7)
    # seal 漕
    rgb = stamp_seal(rgb, W * 0.845, H * 0.52, 112, "漕", color=(0.62, 0.085, 0.055))
    # tiny latin
    m2 = text_mask(W, H, "FENGQIAO  HAO", F_GEOB, 26, (W * 0.44, H * 0.885), spacing=7)
    rgb = tint(rgb, gold, m2 * 0.78)
    rgb = tint(rgb, (0.42, 0.36, 0.22), np.clip((pnoise(H, W, 234, beta=0.8, ax=1.5, ay=1.0) - 0.6) * 3, 0, 1) * 0.12)
    save_rgb("plaque_fengqiao.jpg", rgb, quality=92)


def tex_transom_name():
    W, H = 1024, 320
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    n = pnoise(H, W, 241, beta=1.9, ax=3.0, ay=0.8)
    nf = pnoise(H, W, 242, beta=0.6)
    grain = 0.5 + 0.5 * np.sin(xx * 0.02 + 3.2 * pnoise(H, W, 243, beta=2.0, ax=0.5, ay=2.6)) + 0.25 * (n - 0.5)
    rgb = mixc((0.30, 0.045, 0.028), (0.52, 0.095, 0.050), np.clip(grain, 0, 1)) * (0.88 + 0.24 * nf)[..., None]
    # gold double border
    def line(inset, w, col, amt):
        u = xx / W
        v = yy / H
        dist = np.minimum.reduce([np.abs(u - inset), np.abs(u - (1 - inset)), np.abs(v - inset), np.abs(v - (1 - inset))])
        return tint(rgb, col, np.clip(np.exp(-(dist / w) ** 2), 0, 1) * amt)
    gold = (0.93, 0.72, 0.34)
    rgb = line(0.028, 0.006, gold, 0.92)
    rgb = line(0.060, 0.0028, gold, 0.7)
    # wave / cloud scroll bands near the ends
    for sx in (0.10, 0.90):
        X = (xx / W - sx) / 0.068
        Y = (yy / H - 0.5) / 0.36
        for k in (-1, 0, 1):
            ring = np.abs(np.sqrt((X - 0.0) ** 2 + (Y - k * 0.62) ** 2) - 0.24)
            rgb = tint(rgb, gold, np.exp(-(ring / 0.09) ** 2) * 0.62)
    mask = text_mask(W, H, "枫桥号", F_KAI, 190, (W * 0.50, H * 0.50), spacing=42)
    rgb = emboss_text(rgb, mask, (0.98, 0.83, 0.46), depth=4, hi=0.65, lo=0.72)
    rgb = stamp_seal(rgb, W * 0.885, H * 0.50, 86, "漕", color=(0.60, 0.08, 0.05))
    rgb = tint(rgb, (0.16, 0.09, 0.05), np.clip((pnoise(H, W, 244, beta=2.2, ax=1.6, ay=1.2) - 0.56) * 2.6, 0, 1) * 0.3)
    save_rgb("transom_name.jpg", rgb, quality=92)


def rgba_save(name, rgb, alpha):
    a = np.concatenate([np.clip(rgb, 0, 1), np.clip(alpha, 0, 1)[..., None]], axis=-1)
    im = Image.fromarray((a * 255 + 0.5).astype(np.uint8), "RGBA")
    im.save(OUT / name, optimize=True)


def tex_side_name():
    W, H = 1024, 192
    rgb = np.zeros((H, W, 3), np.float32) + np.array([0.92, 0.85, 0.68], np.float32)
    alpha = np.zeros((H, W), np.float32)
    # main gold-cream characters
    m1 = text_mask(W, H, "枫桥号", F_KAI, 118, (W * 0.27, H * 0.48), spacing=14)
    m2 = text_mask(W, H, "FENGQIAO HAO", F_GEOB, 27, (W * 0.70, H * 0.30), spacing=5)
    m3 = text_mask(W, H, "蘇 州 · 漕 運 017", F_KAI, 40, (W * 0.706, H * 0.56), spacing=3)
    m4 = text_mask(W, H, "SUZHOU CANAL CARGO", F_GEO, 20, (W * 0.70, H * 0.82), spacing=4)
    for m, col in ((m1, (0.95, 0.83, 0.55)), (m2, (0.93, 0.80, 0.50)), (m3, (0.93, 0.82, 0.55)), (m4, (0.86, 0.74, 0.48))):
        a = np.clip(m * 0.92, 0, 1)
        rgb = rgb * (1 - a[..., None]) + np.array(col, np.float32) * a[..., None]
        alpha = np.maximum(alpha, a)
    # red seal at right end
    seal_rgb = np.zeros((H, W, 3), np.float32) + np.array([0.62, 0.09, 0.055], np.float32)
    sm = text_mask(W, H, "漕", F_KAI, 64, (W * 0.935, H * 0.5))
    seal_box = np.zeros((H, W), np.float32)
    seal_box[int(H * 0.22):int(H * 0.78), int(W * 0.895):int(W * 0.975)] = 1.0
    rgb = rgb * (1 - seal_box[..., None]) + seal_rgb * seal_box[..., None]
    rgb = rgb * (1 - sm[..., None] * seal_box[..., None]) + np.array([0.96, 0.86, 0.68], np.float32) * sm[..., None] * seal_box[..., None]
    alpha = np.maximum(alpha, seal_box * 0.92)
    # chipped paint
    wear = np.clip((pnoise(H, W, 251, beta=0.8, ax=2.0, ay=2.0) - 0.30) * 2.8, 0, 1)
    alpha *= (0.55 + 0.45 * wear)
    rgba_save("side_name.png", rgb, alpha)


def tex_draftmarks():
    W, H = 192, 512
    rgb = np.zeros((H, W, 3), np.float32) + np.array([0.93, 0.88, 0.76], np.float32)
    alpha = np.zeros((H, W), np.float32)
    im_a = Image.new("L", (W, H), 0)
    im_rgb = Image.new("RGB", (W, H), (237, 224, 194))
    d = ImageDraw.Draw(im_a)
    dr = ImageDraw.Draw(im_rgb)
    fnt = font(F_ARB, 46)
    labels = ["2.0", "1.8", "1.6", "1.4", "1.2", "1.0"]
    for i, lab in enumerate(labels):
        y = 40 + i * 82
        d.text((96, y), lab, font=fnt, fill=255, anchor="mm")
        dr.text((96, y), lab, font=fnt, fill=(237, 224, 194), anchor="mm")
        # tick mark
        d.rectangle([8, y - 26, 22, y - 19], fill=255)
        d.rectangle([40, y - 34, 152, y - 29], fill=255)
    a = np.asarray(im_a, np.float32) / 255.0
    c = np.asarray(im_rgb, np.float32) / 255.0
    c = c * (0.9 + 0.2 * pnoise(H, W, 261, beta=1.5, ax=2.0, ay=2.0))[..., None]
    wear = np.clip((pnoise(H, W, 262, beta=0.9, ax=2.0, ay=2.0) - 0.32) * 3.0, 0, 1)
    rgba_save("draftmarks.png", c, a * (0.55 + 0.45 * wear))


def tex_eye():
    S = 256
    ss = 3
    n = S * ss
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    cx = cy = n / 2.0
    r = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / (n / 2.0)
    rgb = np.zeros((n, n, 3), np.float32) + np.array([0.86, 0.80, 0.66], np.float32)
    alpha = np.zeros((n, n), np.float32)
    # outer gold ring / red rim
    rgb = np.where((r > 0.80)[..., None], np.array([0.72, 0.52, 0.20], np.float32), rgb)
    rgb = np.where((r > 0.93)[..., None], np.array([0.48, 0.07, 0.04], np.float32), rgb)
    # sclera
    rgb = np.where((r < 0.80)[..., None], np.array([0.93, 0.89, 0.78], np.float32), rgb)
    # almond black pupil (slightly large, centred), with iris ring
    p = np.sqrt(((xx - cx) / (n * 0.19)) ** 2 + ((yy - cy) / (n * 0.205)) ** 2)
    iris = np.where((p < 1.0)[..., None], np.array([0.06, 0.065, 0.07], np.float32), rgb)
    iris = np.where(((p > 0.80) & (p < 0.94))[..., None], np.array([0.36, 0.26, 0.12], np.float32), iris)
    iris = np.where(((p > 0.56) & (p < 0.68))[..., None], np.array([0.16, 0.13, 0.10], np.float32), iris)
    # catchlight
    hl = np.exp(-(((xx - cx + n * 0.055) / (n * 0.035)) ** 2 + ((yy - cy + n * 0.06) / (n * 0.035)) ** 2))
    iris = np.clip(iris + hl[..., None] * 0.85, 0, 1)
    rgb = np.where((r < 0.80)[..., None], iris, rgb)
    # eyebrows / flame-shaped upper lid (red-gold)
    lid = np.exp(-((r - 0.86) / 0.05) ** 2) * (yy < cy - n * 0.05)
    rgb = rgb * (1 - lid[..., None] * 0.6) + lid[..., None] * 0.6 * np.array([0.50, 0.08, 0.045], np.float32)
    alpha = np.where(r < 0.97, 1.0, 0.0).astype(np.float32)
    rgb *= (0.9 + 0.2 * pnoise(n, n, 271, beta=1.2, ax=2.0, ay=2.0))[..., None]
    # downsample
    im_rgb = Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8), "RGB").resize((S, S), Image.LANCZOS)
    im_a = Image.fromarray((np.clip(alpha, 0, 1) * 255).astype(np.uint8), "L").resize((S, S), Image.LANCZOS)
    im = Image.merge("RGBA", (*im_rgb.split(), im_a))
    im.save(OUT / "eye.png", optimize=True)


def tex_bamboo():
    W, H = 256, 512
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u = xx / W
    v = yy / H
    base = mixc((0.42, 0.36, 0.19), (0.66, 0.58, 0.33), pnoise(H, W, 281, beta=1.8, ax=2.0, ay=0.6))
    node = np.exp(-((((v * 4) % 1.0) - 0.5) / 0.035) ** 2)
    base *= (1.0 - 0.55 * node)[..., None]
    base = tint(base, (0.80, 0.74, 0.50), np.exp(-((((v * 4) % 1.0) - 0.57) / 0.03) ** 2) * 0.5)
    save_rgb("bamboo_base.jpg", base, quality=86)


# =============================================================================
def optimize_sizes():
    """Right-size secondary maps so the embedded GLB stays under the 22 MB budget."""
    jobs = [
        ("deck_normal.jpg", (1024, 512), 88), ("hull_teal_normal.jpg", (1024, 512), 88), ("hull_teal_orm.jpg", (1024, 512), 84),
        ("deck_orm.jpg", (1024, 512), 84), ("hull_red_normal.jpg", (512, 512), 86), ("hull_red_orm.jpg", (512, 512), 84),
        ("tarp_normal.jpg", (512, 512), 86), ("tarp_orm.jpg", (512, 512), 84),
        ("cc_plaster_normal.jpg", (512, 512), 86), ("cc_plaster_orm.jpg", (512, 512), 84),
        ("cc_rooftile_orm.jpg", (512, 512), 84), ("cc_darkwood_orm.jpg", (512, 512), 84),
        ("cc_redlacquer_orm.jpg", (512, 512), 84), ("cc_teak_orm.jpg", (512, 512), 84),
        ("cc_redlacquer_normal.jpg", (512, 512), 86), ("hull_red_base.jpg", (512, 512), 86),
    ]
    saved = 0
    for name, size, q in jobs:
        p = OUT / name
        if not p.exists():
            continue
        before = p.stat().st_size
        im = Image.open(p).convert("RGB").resize(size, Image.LANCZOS)
        im.save(p, quality=q, subsampling=0, optimize=True)
        saved += before - p.stat().st_size
    print("  [optimize] secondary maps resized, saved %.2f MB" % (saved / 1048576.0))


def main():
    jobs = [
        ("hull_teal", tex_hull_teal), ("hull_red", tex_hull_red),
        ("deck", tex_deck), ("plaster", tex_plaster), ("rooftile", tex_roof_pan),
        ("tileglaze", tex_tile_tube), ("tileend", tex_tile_end), ("window_glow", tex_window_glow),
        ("lantern", tex_lantern), ("flag", tex_flag), ("plaque", tex_plaque), ("transom", tex_transom_name),
        ("side_name", tex_side_name), ("draftmarks", tex_draftmarks), ("eye", tex_eye), ("rope", tex_rope),
        ("bamboo", tex_bamboo),
        ("teak", lambda: tex_wood("teak", (0.22, 0.115, 0.05), (0.50, 0.305, 0.135), (0.74, 0.51, 0.25), 301, rings=22, rough_base=0.42)),
        ("darkwood", lambda: tex_wood("darkwood", (0.045, 0.024, 0.015), (0.155, 0.080, 0.042), (0.30, 0.165, 0.085), 311, rings=20, rough_base=0.44)),
        ("redlacquer", lambda: tex_wood("redlacquer", (0.20, 0.028, 0.018), (0.46, 0.075, 0.042), (0.62, 0.15, 0.08), 321, rings=17, rough_base=0.36, normal_strength=1.6, rough_var=0.10)),
        ("tarp_olive", lambda: tex_tarp("tarp_olive", (0.075, 0.080, 0.038), (0.26, 0.265, 0.145), (0.46, 0.45, 0.28), 331,
                                        stencil=[("漕", 300, 470, 250, -7), ("枫桥", 760, 250, 130, 6)])),
        ("tarp_brown", lambda: tex_tarp("tarp_brown", (0.11, 0.060, 0.028), (0.33, 0.20, 0.095), (0.54, 0.36, 0.19), 341,
                                        stencil=[("枫桥", 610, 420, 170, 5)])),
    ]
    for name, fn in jobs:
        t = time.time()
        fn()
        print(f"  [{name:12s}] {time.time() - t:5.1f}s")
    optimize_sizes()
    files = sorted(OUT.glob("*"))
    total = sum(f.stat().st_size for f in files)
    print(f"done: {len(files)} files, {total / 1024 / 1024:.2f} MB, {time.time() - T0:.1f}s")


if __name__ == "__main__":
    main()
