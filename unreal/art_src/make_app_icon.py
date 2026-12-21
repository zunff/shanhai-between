# -*- coding: utf-8 -*-
"""山海之间 · application icon generator (reproducible, Pillow + numpy only).

Run:
    python unreal/art_src/make_app_icon.py

Outputs (committed):
    unreal/art_src/app_icon/app.ico          multi-size Windows icon: 16/20/24/32/40/48/64/128/256
                                             (BMP/DIB frames for <=128, PNG-compressed 256 frame)
    unreal/art_src/app_icon/app_256.png      master preview (PNG, RGBA)
    unreal/art_src/app_icon/app_{128,64,48,32,24,20,16}.png   native-size previews
    unreal/art_src/app_icon/preview_sheet.png   contact sheet on dark/light/blue backgrounds

Design: rounded-square, deep navy/ink-teal night (#0E1620 family), amber sun (#F0A24A)
setting behind two layered mountain ridges, warm winding road climbing to the pass.
At >=128 px a small letterspaced "山海之间" wordmark (Noto Sans SC Bold, OFL, shipped in
unreal/ThirdParty/Fonts) sits above the sun; smaller sizes drop the text and use tuned
geometry so the mountain + sun + road emblem stays legible down to 16 px.

The ICO is written by hand (not by Pillow's ICO writer) so every frame is deterministic:
  * 16..128: BITMAPINFOHEADER + 32bpp bottom-up BGRA XOR bitmap + 1bpp AND mask
  * 256:     PNG-encoded RGBA frame
pe_brand.py copies each ICO frame verbatim into RT_ICON (BMP frames as-is, 256 PNG as-is;
Windows Vista+ accepts PNG icon frames), so this split is intentional.

No network, no external assets beyond the OFL fonts already in the repository.
"""
from __future__ import annotations

import argparse
import io
import math
import os
import struct

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DEFAULT_OUT = os.path.join(HERE, "app_icon")
FONT_BOLD = os.path.join(ROOT, "unreal", "ThirdParty", "Fonts", "NotoSansSC-Bold.ttf")
FONT_FALLBACKS = [
    FONT_BOLD,
    r"C:\Windows\Fonts\msyhbd.ttc",
    r"C:\Windows\Fonts\simhei.ttf",
]

ICO_SIZES = [16, 20, 24, 32, 40, 48, 64, 128, 256]
PREVIEW_SIZES = [128, 64, 48, 32, 24, 20, 16]


def rgba(hex_color: str, a: int = 255):
    s = hex_color.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), a)


# Palette: deep navy / ink teal + amber orange (#F0A24A).
BG_TOP = rgba("#13263A")
BG_BOT = rgba("#0A121C")
COOL_GLOW = rgba("#1D4254")
WARM_GLOW = rgba("#F0A24A")
SUN_TOP = rgba("#FFC978")
SUN_BOT = rgba("#E8943B")
BACK_TOP = rgba("#33697B")
BACK_BOT = rgba("#1F4859")
FRONT_TOP = rgba("#18394C")
FRONT_BOT = rgba("#0B1B29")
RIM_WARM = rgba("#F7C583")
RIM_COOL = rgba("#6FA6B8")
ROAD_TOP = rgba("#F8CE8E")
ROAD_BOT = rgba("#F0A24A")
ROAD_EDGE = rgba("#FFE3B8")
DASH_DARK = rgba("#0C1B29")
TEXT_IVORY = rgba("#FBEFD9")


def font_load(px: int):
    for path in FONT_FALLBACKS:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, px)
            except Exception:
                continue
    return None


def _bezier(p0, p1, p2, p3, steps=96):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = mt**3 * p0[0] + 3 * mt * mt * t * p1[0] + 3 * mt * t * t * p2[0] + t**3 * p3[0]
        y = mt**3 * p0[1] + 3 * mt * mt * t * p1[1] + 3 * mt * t * t * p2[1] + t**3 * p3[1]
        pts.append((x, y))
    return pts


def _resample(pts, n):
    """Resample a polyline to n evenly spaced points (arc length)."""
    acc = [0.0]
    for a, b in zip(pts, pts[1:]):
        acc.append(acc[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    total = acc[-1]
    out = []
    j = 0
    for i in range(n):
        target = total * i / (n - 1)
        while j < len(acc) - 2 and acc[j + 1] < target:
            j += 1
        seg = acc[j + 1] - acc[j]
        f = 0.0 if seg <= 1e-12 else (target - acc[j]) / seg
        out.append((pts[j][0] + (pts[j + 1][0] - pts[j][0]) * f,
                    pts[j][1] + (pts[j + 1][1] - pts[j][1]) * f))
    return out


def _rounded_mask(R, radius):
    m = Image.new("L", (R, R), 0)
    # Inset by 1 px so the antialiased edge never clips at the canvas boundary.
    ImageDraw.Draw(m).rounded_rectangle([0, 0, R - 1, R - 1], radius=radius, fill=255)
    return m


def _vertical_gradient(R, y_top, y_bot, top_col, bot_col, alpha=255):
    """R x R RGBA image: vertical interpolation top_col->bot_col between y_top..y_bot (0..1)."""
    yy = (np.arange(R, dtype=np.float32) + 0.5) / R
    t = np.clip((yy - y_top) / max(1e-6, (y_bot - y_top)), 0.0, 1.0)
    cols = np.zeros((R, 4), dtype=np.float32)
    for i in range(3):
        cols[:, i] = top_col[i] + (bot_col[i] - top_col[i]) * t
    cols[:, 3] = alpha
    arr = np.repeat(cols[:, None, :], R, axis=1)
    return Image.fromarray(np.clip(arr + 0.5, 0, 255).astype(np.uint8), "RGBA")


def _comp_mask(img, mask):
    """alpha-composite img through an L mask onto itself (in place)."""
    a = img.getchannel("A")
    img.putalpha(Image.fromarray(np.minimum(np.asarray(a), np.asarray(mask)).astype(np.uint8), "L"))


def _fill_mask(img, mask_img, fill_img, alpha=255):
    """Composite fill_img onto img using mask_img (L)."""
    m = mask_img
    if alpha < 255:
        m = m.point(lambda v: (v * alpha) // 255)
    layer = fill_img.copy()
    layer.putalpha(Image.fromarray(np.minimum(np.asarray(layer.getchannel("A")), np.asarray(m)).astype(np.uint8), "L"))
    img.alpha_composite(layer)


def _poly_mask(R, pts, ss_scale=1.0):
    m = Image.new("L", (R, R), 0)
    ImageDraw.Draw(m).polygon([(x * R, y * R) for x, y in pts], fill=255)
    return m


def _draw_ridge_rim(img, R, ridge_pts, color, width_frac):
    """Thin rim-light stroke along a ridge silhouette (clipped to rounded canvas)."""
    overlay = Image.new("RGBA", (R, R), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    pts = [(x * R, y * R) for x, y in ridge_pts]
    w = max(1, int(round(width_frac * R)))
    d.line(pts, fill=color, width=w, joint="curve")
    r = w / 2.0
    for p in (pts[0], pts[-1]):
        d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=color)
    img.alpha_composite(overlay)


# ---------------------------------------------------------------------------
# Geometry (normalized 0..1 coordinates, y down).  "detail" = large sizes,
# "compact" = 16..40 px where strokes / sun / road are tuned to stay readable.
# ---------------------------------------------------------------------------
def _geometry(size):
    """Per-tier geometry: the small frames drop the tiny zig-zags and the lane dashes
    so the emblem stays readable at 16-24 px."""
    if size >= 64:
        g = {}
        g["sun"] = (0.585, 0.315, 0.150, 0.0)
        g["back"] = [(-0.06, 0.66), (0.07, 0.545), (0.155, 0.435), (0.235, 0.515),
                     (0.325, 0.415), (0.42, 0.515), (0.585, 0.452), (0.72, 0.525),
                     (0.835, 0.445), (0.94, 0.52), (1.06, 0.60)]
        g["front"] = [(-0.06, 0.82), (0.055, 0.735), (0.175, 0.525), (0.275, 0.645),
                      (0.345, 0.625), (0.455, 0.685), (0.555, 0.650), (0.665, 0.635),
                      (0.79, 0.560), (0.885, 0.625), (0.985, 0.685), (1.06, 0.74)]
        g["road"] = ((0.475, 1.075), (0.665, 0.875), (0.315, 0.815), (0.552, 0.648))
        g["road_w"] = (0.092, 0.0085)   # half-width at bottom, at pass
        g["dash"] = True
        g["rim_front"] = 0.0075 if size >= 128 else 0.011
        g["rim_back"] = 0.0045 if size >= 128 else 0.0
        g["text"] = size >= 128
    elif size >= 32:
        g = {}
        g["sun"] = (0.595, 0.305, 0.158, 0.0)
        g["back"] = [(-0.06, 0.64), (0.075, 0.55), (0.175, 0.42), (0.30, 0.535),
                     (0.40, 0.50), (0.585, 0.455), (0.76, 0.525), (0.87, 0.445), (1.06, 0.58)]
        g["front"] = [(-0.06, 0.83), (0.06, 0.735), (0.18, 0.525), (0.31, 0.655),
                      (0.455, 0.685), (0.555, 0.648), (0.70, 0.63), (0.795, 0.558),
                      (0.90, 0.635), (1.06, 0.735)]
        g["road"] = ((0.475, 1.075), (0.665, 0.875), (0.315, 0.815), (0.552, 0.648))
        g["road_w"] = (0.102, 0.012)
        g["dash"] = True
        g["rim_front"] = 0.016
        g["rim_back"] = 0.0
        g["text"] = False
    else:
        # tiny (16/20/24): bold, simple shapes — big sun, two ridges, one smooth road
        g = {}
        g["sun"] = (0.605, 0.285, 0.185, 0.0)
        g["back"] = [(-0.06, 0.63), (0.17, 0.44), (0.36, 0.56), (0.62, 0.47),
                     (0.86, 0.52), (1.06, 0.60)]
        g["front"] = [(-0.06, 0.86), (0.10, 0.72), (0.235, 0.535), (0.42, 0.675),
                      (0.60, 0.67), (0.82, 0.60), (1.06, 0.72)]
        g["road"] = ((0.38, 1.07), (0.72, 0.88), (0.36, 0.80), (0.56, 0.668))
        g["road_w"] = (0.135, 0.024)
        g["dash"] = False
        g["rim_front"] = 0.028
        g["rim_back"] = 0.0
        g["text"] = False
        g["front_top"] = (27, 64, 84, 255)
        g["front_bot"] = (13, 30, 44, 255)
    return g


def _road_polys(g, t_hi=1.0):
    """Return (left_side, right_side) point lists sampled along the road."""
    center = _resample(_bezier(*g["road"], steps=160), 48)
    hw0, hw1 = g["road_w"]
    left, right, centers, widths = [], [], [], []
    n = len(center)
    for i, (x, y) in enumerate(center):
        t = i / (n - 1)
        a = center[max(0, i - 1)]
        b = center[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        hw = hw0 * (1.0 - t) ** 1.32 + hw1
        left.append((x + nx * hw, y + ny * hw))
        right.append((x - nx * hw, y - ny * hw))
        centers.append((x, y, t, hw, nx, ny))
    return left, right, centers


def _draw_road(img, R, g, size):
    left, right, centers = _road_polys(g)
    poly = left + list(reversed(right))
    mask = _poly_mask(R, poly)
    # Warm gradient: deeper amber in the foreground, sunlit gold near the pass.
    grad = _vertical_gradient(R, 0.62, 1.05, ROAD_TOP, ROAD_BOT)
    _fill_mask(img, mask, grad, 255)
    # Soft sunlit edge highlights (large sizes only).
    if size >= 48:
        overlay = Image.new("RGBA", (R, R), (0, 0, 0, 0))
        d = ImageDraw.Draw(overlay)
        w = max(1, int(round(0.006 * R)))
        edge = ROAD_EDGE[:3] + (130,)
        for side in (left, right):
            d.line([(x * R, y * R) for x, y in side], fill=edge, width=w, joint="curve")
        _comp_mask(overlay, mask)
        img.alpha_composite(overlay)
    # Dashed centre line (dark navy, like lane paint) — omitted at tiny sizes.
    if g["dash"]:
        overlay = Image.new("RGBA", (R, R), (0, 0, 0, 0))
        d = ImageDraw.Draw(overlay)
        segments = 6 if size >= 64 else 4
        for k in range(segments):
            t0 = 0.10 + 0.80 * (k / segments)
            t1 = t0 + 0.55 / segments
            sub = []
            for (x, y, t, hw, nx, ny) in centers:
                if t0 <= t <= t1:
                    sub.append((x, y, hw))
            if len(sub) < 2:
                continue
            # Taper the dash with the road width.
            pts_l, pts_r = [], []
            for j, (x, y, hw) in enumerate(sub):
                tt = t0 + (t1 - t0) * j / (len(sub) - 1)
                dw = hw * (0.20 if size >= 128 else 0.26)
                # approximate normal from neighbours
                ax, ay, _ = sub[max(0, j - 1)]
                bx, by, _ = sub[min(len(sub) - 1, j + 1)]
                dx, dy = bx - ax, by - ay
                ln = math.hypot(dx, dy) or 1.0
                nx, ny = -dy / ln, dx / ln
                pts_l.append((x + nx * dw, y + ny * dw))
                pts_r.append((x - nx * dw, y - ny * dw))
            d.polygon([(x * R, y * R) for x, y in (pts_l + list(reversed(pts_r)))], fill=DASH_DARK)
        _comp_mask(overlay, mask)
        img.alpha_composite(overlay)


def _draw_wordmark(img, R, size):
    """Small letterspaced title above the sun (only >=128 px so glyphs stay crisp)."""
    font = font_load(int(round(R * (0.108 if size >= 200 else 0.112))))
    if font is None:
        return
    text = "山海之间"
    tracking = R * 0.028
    widths = [font.getlength(ch) for ch in text]
    total = sum(widths) + tracking * (len(text) - 1)
    x = (R - total) / 2.0
    cy = R * (0.100 if size >= 200 else 0.104)
    layer = Image.new("RGBA", (R, R), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for ch, w in zip(text, widths):
        # soft dark drop shadow for separation from the sky
        d.text((x + w / 2.0, cy + R * 0.008), ch, font=font, fill=(4, 9, 15, 170), anchor="mm")
        x += w
        d.text((x - w / 2.0, cy), ch, font=font, fill=TEXT_IVORY, anchor="mm")
        x += tracking
    img.alpha_composite(layer)


def render_icon(size: int) -> Image.Image:
    """Render one RGBA icon frame at exactly `size` x `size` pixels."""
    R = size * (8 if size <= 48 else (6 if size == 64 else (4 if size == 128 else 3)))
    g = _geometry(size)

    # ---- sky: navy gradient + cool upper-left glow + warm glow around the sun
    yy = (np.arange(R, dtype=np.float32) + 0.5) / R
    xx = (np.arange(R, dtype=np.float32) + 0.5) / R
    X, Y = np.meshgrid(xx, yy)
    t = np.clip(Y, 0.0, 1.0)
    bg = np.zeros((R, R, 3), dtype=np.float32)
    for i in range(3):
        bg[:, :, i] = BG_TOP[i] + (BG_BOT[i] - BG_TOP[i]) * t

    def blend(color, mask):
        nonlocal bg
        a = np.clip(mask, 0.0, 1.0)[:, :, None]
        bg = bg * (1.0 - a) + np.array(color[:3], dtype=np.float32)[None, None, :] * a

    blend(COOL_GLOW, 0.50 * np.exp(-(((X - 0.16) ** 2 + (Y - 0.12) ** 2) / (2 * 0.30 ** 2))))
    sx, sy, sr, _ = g["sun"]
    dist_sun = np.sqrt((X - sx) ** 2 + (Y - sy) ** 2)
    blend(WARM_GLOW, 0.34 * np.clip(1.0 - dist_sun / (sr * 3.1), 0.0, 1.0) ** 2.2)
    # subtle bottom vignette for depth
    bg *= (1.0 - 0.22 * np.clip((Y - 0.55) / 0.45, 0.0, 1.0))[:, :, None]
    bg_rgba = np.dstack([np.clip(bg + 0.5, 0, 255).astype(np.uint8), np.full((R, R), 255, dtype=np.uint8)])
    img = Image.fromarray(bg_rgba, "RGBA")

    # ---- rounded-square clip
    radius = int(round(R * (0.228 if size >= 48 else 0.215)))
    clip = _rounded_mask(R, radius)

    # ---- sun (clipped inside the rounded square so glow never leaks outside)
    sun_mask = Image.new("L", (R, R), 0)
    ImageDraw.Draw(sun_mask).ellipse([(sx - sr) * R, (sy - sr) * R, (sx + sr) * R, (sy + sr) * R], fill=255)
    sun_mask = Image.fromarray(np.minimum(np.asarray(sun_mask), np.asarray(clip)).astype(np.uint8), "L")
    _fill_mask(img, sun_mask, _vertical_gradient(R, sy - sr, sy + sr, SUN_TOP, SUN_BOT), 255)
    # soft warm halo just outside the sun disc
    halo = np.clip(1.0 - dist_sun / (sr * 1.75), 0.0, 1.0) ** 3.0
    halo_layer = Image.new("RGBA", (R, R), (255, 183, 100, 0))
    halo_layer.putalpha(Image.fromarray(np.clip(halo * 120, 0, 255).astype(np.uint8), "L"))
    _comp_mask(halo_layer, clip)
    img.alpha_composite(halo_layer)

    # ---- back ridge (muted teal, slightly lit by the sunset)
    back = g["back"]
    back_poly = back + [(1.06, 1.06), (-0.06, 1.06)]
    m = _poly_mask(R, back_poly)
    _fill_mask(img, m, _vertical_gradient(R, 0.42, 0.74, BACK_TOP, BACK_BOT), 255)
    if g["rim_back"] > 0:
        _draw_ridge_rim(img, R, back, RIM_COOL[:3] + (120,), g["rim_back"])

    # ---- front ridge (deep ink-teal silhouette)
    front = g["front"]
    front_poly = front + [(1.06, 1.06), (-0.06, 1.06)]
    m = _poly_mask(R, front_poly)
    _fill_mask(img, m, _vertical_gradient(R, 0.53, 0.93, g.get("front_top", FRONT_TOP), g.get("front_bot", FRONT_BOT)), 255)
    if g["rim_front"] > 0:
        _draw_ridge_rim(img, R, front, RIM_WARM[:3] + ((150 if size >= 128 else 175),), g["rim_front"])

    # ---- winding road from the foreground up to the pass
    _draw_road(img, R, g, size)

    # ---- wordmark (large frames only)
    if g["text"]:
        _draw_wordmark(img, R, size)

    # ---- apply clip alpha
    _comp_mask(img, clip)

    out = img.resize((size, size), Image.LANCZOS, reducing_gap=3.0)
    # keep fully transparent pixels colour-neutral (smaller PNG and cleaner resampling)
    arr = np.asarray(out).copy()
    arr[arr[:, :, 3] == 0, :3] = 0
    return Image.fromarray(arr, "RGBA")


# ---------------------------------------------------------------------------
# ICO writer: BMP/DIB frames for <=128 px, PNG frame for 256 px.
# ---------------------------------------------------------------------------
def ico_bmp_frame(im: Image.Image) -> bytes:
    """32bpp BGRA bottom-up XOR bitmap + 1bpp AND mask wrapped in BITMAPINFOHEADER (no file header)."""
    im = im.convert("RGBA")
    w, h = im.size
    arr = np.asarray(im)
    bgra = arr[:, :, [2, 1, 0, 3]]
    xor = bgra[::-1].tobytes()                      # bottom-up rows, 4 bytes/px (already DWORD aligned)
    row_bytes = ((w + 31) // 32) * 4                # 1bpp scanlines padded to 32 bits
    alpha = arr[::-1, :, 3]
    bits = (alpha < 128).astype(np.uint8)           # 1 = transparent
    packed = np.packbits(bits, axis=1, bitorder="big")
    and_mask = np.zeros((h, row_bytes), dtype=np.uint8)
    and_mask[:, : packed.shape[1]] = packed
    and_mask = and_mask.tobytes()
    header = struct.pack(
        "<IiiHHIIiiII",
        40,            # biSize
        w,             # biWidth
        h * 2,         # biHeight: XOR + AND stacked
        1,             # biPlanes
        32,            # biBitCount
        0,             # biCompression = BI_RGB
        len(xor) + len(and_mask),  # biSizeImage
        0, 0, 0, 0,    # PelsPerMeter, ClrUsed, ClrImportant
    )
    return header + xor + and_mask


def ico_png_frame(im: Image.Image) -> bytes:
    buf = io.BytesIO()
    im.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def write_ico(path: str, frames: list[tuple[int, Image.Image]]):
    entries, blobs = [], []
    offset = 6 + 16 * len(frames)
    for size, im in frames:
        if size >= 256:
            blob = ico_png_frame(im)
        else:
            blob = ico_bmp_frame(im)
        bw = 0 if size >= 256 else size
        bh = 0 if size >= 256 else size
        entries.append(struct.pack("<BBBBHHII", bw, bh, 0, 0, 1, 32, len(blob), offset))
        blobs.append(blob)
        offset += len(blob)
    with open(path, "wb") as f:
        f.write(struct.pack("<HHH", 0, 1, len(frames)))
        for e in entries:
            f.write(e)
        for b in blobs:
            f.write(b)


def make_preview_sheet(frames: dict[int, Image.Image]) -> Image.Image:
    """Contact sheet: native sizes on dark / light / blue backgrounds + 6x nearest zoom of the small frames."""
    W, TOP, BOT = 1280, 350, 370
    H = TOP + BOT
    sheet = Image.new("RGB", (W, H), "#0B131C")
    d = ImageDraw.Draw(sheet)
    label_font = font_load(14)
    small_font = font_load(12)
    for color, x0, x1 in (("#0E1620", 0, 520), ("#F3F4F5", 520, 900), ("#2B6CB0", 900, 1280)):
        d.rectangle([x0, 0, x1, TOP], fill=color)

    def put(size, x, y):
        im = frames[size]
        sheet.paste(im, (x, y), im)

    # dark panel: 256 master + 128/64/48/40 then a small row 32/24/20/16
    put(256, 22, 22)
    put(128, 300, 22)
    put(64, 300, 166)
    put(48, 378, 166)
    put(40, 438, 166)
    put(32, 300, 250)
    put(24, 344, 250)
    put(20, 380, 250)
    put(16, 412, 250)
    d.text((22, 296), "dark  #0E1620  ·  256 px master (PNG) + 128 / 64 / 48 / 40", font=label_font, fill="#D5DEE7")
    d.text((22, 321), "native sizes 32 / 24 / 20 / 16", font=small_font, fill="#93A7B9")

    # light panel
    put(128, 540, 22)
    put(64, 684, 22)
    put(48, 684, 100)
    put(40, 684, 160)
    put(32, 684, 210)
    put(24, 684, 252)
    put(20, 684, 288)
    put(16, 684, 320)
    d.text((540, 296), "light  #F3F4F5", font=label_font, fill="#5A6674")
    d.text((540, 322), "native pixel sizes", font=small_font, fill="#7A8694")

    # blue panel
    put(128, 920, 22)
    put(64, 1064, 22)
    put(48, 1064, 100)
    put(40, 1064, 160)
    put(32, 1064, 210)
    put(24, 1064, 252)
    put(20, 1064, 288)
    put(16, 1064, 320)
    d.text((920, 296), "blue  #2B6CB0", font=label_font, fill="#E6EEF6")
    d.text((920, 322), "native pixel sizes", font=small_font, fill="#C6D8EA")

    # bottom band: 6x nearest-neighbour zoom of 16..48 for legibility inspection
    z = 6
    x = 24
    y_base = H - 16
    for s in (16, 20, 24, 32, 40, 48):
        im = frames[s].resize((s * z, s * z), Image.NEAREST)
        sheet.paste(im, (x, y_base - s * z), im)
        d.text((x, 388), "%d px ×%d" % (s, z), font=small_font, fill="#8FA2B4")
        x += s * z + 16
    return sheet


def main(argv=None):
    ap = argparse.ArgumentParser(description="Generate Shanhai Between application icon assets")
    ap.add_argument("--out", default=DEFAULT_OUT, help="output directory (default: unreal/art_src/app_icon)")
    args = ap.parse_args(argv)
    out = os.path.abspath(args.out)
    os.makedirs(out, exist_ok=True)

    frames = {s: render_icon(s) for s in ICO_SIZES}
    ico_path = os.path.join(out, "app.ico")
    write_ico(ico_path, [(s, frames[s]) for s in ICO_SIZES])
    for s in ICO_SIZES:
        frames[s].save(os.path.join(out, "app_%d.png" % s), optimize=True)
    sheet = make_preview_sheet(frames)
    sheet_path = os.path.join(out, "preview_sheet.png")
    sheet.save(sheet_path, optimize=True)

    # self-check: re-open the ICO and confirm frame count / sizes
    with Image.open(ico_path) as im:
        sizes = sorted(im.ico.sizes())
    print("wrote %s (%d bytes), frames: %s" % (ico_path, os.path.getsize(ico_path), sizes))
    for s in ICO_SIZES:
        p = os.path.join(out, "app_%d.png" % s)
        print("  %s %d bytes" % (p, os.path.getsize(p)))
    print("wrote %s (%d bytes)" % (sheet_path, os.path.getsize(sheet_path)))


if __name__ == "__main__":
    main()
