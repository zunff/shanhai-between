"""
texlib.py — small procedural-painting toolkit for the Jiangnan vegetation pack.
Pure Pillow + numpy; no Blender needed.

  * Cell          : an anti-aliased RGBA painting cell (logical units -> pixels, supersampled)
  * drawing utils : tapered strokes, blades, leaves
  * noise helpers : tileable value-noise / fbm / fbm_uv, smoothstep
Everything deterministic (explicit seeds).
"""
import math
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

# ----------------------------------------------------------------------------
#  colour helpers
# ----------------------------------------------------------------------------
def lerp(a, b, t):
    return a + (b - a) * t


def clamp(x, a=0.0, b=1.0):
    return a if x < a else (b if x > b else x)


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0 + 1e-9), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def col_mix(c1, c2, t):
    return tuple(int(round(lerp(c1[i], c2[i], t))) for i in range(3))


def col_shade(c, f):
    return tuple(int(max(0, min(255, round(v * f)))) for v in c)


def col_jitter(c, rng, amt=12, hue=6):
    return tuple(int(max(0, min(255, v + rng.uniform(-amt, amt) + rng.uniform(-hue, hue)))) for v in c)


def rgb01(c):
    return (c[0] / 255.0, c[1] / 255.0, c[2] / 255.0)


# ----------------------------------------------------------------------------
#  Cell — anti-aliased logical canvas
# ----------------------------------------------------------------------------
class Cell:
    """Logical coordinate system: x in [0, lw], y in [0, lh] (y grows DOWN like the image).
    Rendered at px_w*S x px_h*S then LANCZOS-downsampled to px_w x px_h RGBA."""

    def __init__(self, px_w, px_h, lw=1.0, lh=1.0, bg=(40, 60, 34), S=2, seed=0):
        self.S = S
        self.pw = int(px_w) * S
        self.ph = int(px_h) * S
        self.lw = float(lw)
        self.lh = float(lh)
        self.k = self.pw / self.lw  # pixels per logical unit (S-scaled)
        self.rgb = Image.new("RGB", (self.pw, self.ph), tuple(bg))
        self.a = Image.new("L", (self.pw, self.ph), 0)
        self.dr = ImageDraw.Draw(self.rgb)
        self.da = ImageDraw.Draw(self.a)
        self.rng = random.Random(seed)

    # -- coordinate mapping ---------------------------------------------------
    def _px(self, pts):
        kx = self.pw / self.lw
        ky = self.ph / self.lh
        return [(x * kx, y * ky) for x, y in pts]

    def _w(self, w):
        return max(1, int(round(w * self.k)))

    # -- primitives -----------------------------------------------------------
    def poly(self, pts, col, outline=None, owidth=0.0, alpha=255):
        P = self._px(pts)
        if len(P) < 3:
            return
        self.dr.polygon(P, fill=tuple(col))
        self.da.polygon(P, fill=alpha)
        if outline is not None and owidth > 0:
            self.dr.line(P + [P[0]], fill=tuple(outline), width=self._w(owidth), joint="curve")
            self.da.line(P + [P[0]], fill=alpha, width=self._w(owidth), joint="curve")

    def line(self, pts, col, width, alpha=255, joint="curve"):
        P = self._px(pts)
        if len(P) < 2:
            return
        w = self._w(width)
        self.dr.line(P, fill=tuple(col), width=w, joint=joint)
        self.da.line(P, fill=alpha, width=w, joint=joint)

    def circle(self, cx, cy, rx, ry, col, alpha=255, outline=None, owidth=0.0):
        """ellipse given centre + radii in logical units."""
        n = 20
        pts = [(cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]
        self.poly(pts, col, outline=outline, owidth=owidth, alpha=alpha)

    def finish(self):
        rgb = self.rgb.resize((self.pw // self.S, self.ph // self.S), Image.LANCZOS)
        a = self.a.resize((self.pw // self.S, self.ph // self.S), Image.LANCZOS)
        arr = np.asarray(a).astype(np.float32)
        arr[arr < 12] = 0.0
        arr = np.clip((arr - 6.0) * (255.0 / 246.0), 0, 255)
        out = rgb.convert("RGBA")
        out.putalpha(Image.fromarray(arr.astype(np.uint8), mode="L"))
        return out


# ----------------------------------------------------------------------------
#  strokes / blades / leaves
# ----------------------------------------------------------------------------
def bez(p0, p1, p2, n=14):
    pts = []
    for i in range(n + 1):
        t = i / n
        a = (1 - t) * (1 - t)
        b = 2 * (1 - t) * t
        c = t * t
        pts.append((a * p0[0] + b * p1[0] + c * p2[0], a * p0[1] + b * p1[1] + c * p2[1]))
    return pts


def bez3(p0, p1, p2, p3, n=16):
    pts = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        pts.append((u * u * u * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t * t * t * p3[0],
                    u * u * u * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t * t * t * p3[1]))
    return pts


def tapered_stroke(cell, pts, w0, w1, col, col_tip=None, outline=None):
    """Draw a tapered ribbon along polyline pts (logical)."""
    if len(pts) < 2:
        return
    n = len(pts)
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        if i == 0:
            dx, dy = pts[1][0] - x, pts[1][1] - y
        elif i == n - 1:
            dx, dy = x - pts[i - 1][0], y - pts[i - 1][1]
        else:
            dx, dy = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
        L = math.hypot(dx, dy) + 1e-9
        nx, ny = -dy / L, dx / L
        t = i / (n - 1)
        w = lerp(w0, w1, t) * 0.5
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
    poly = left + right[::-1]
    cell.poly(poly, col, outline=outline, owidth=0.0025 if outline else 0.0)
    if col_tip is not None:
        # lighter tip overlay on the last 45 %
        k = int(n * 0.55)
        seg = left[k:] + right[k:][::-1]
        if len(seg) >= 3:
            # interpolate can't easily; just solid tip colour
            cell.poly(seg, col_tip)


def blade_outline(base, ctrl, tip, w0, w1, n=14, wpow=0.85):
    """Curved grass/reed blade: quadratic bezier centreline, width tapers w0->w1."""
    cl = bez(base, ctrl, tip, n)
    left, right = [], []
    for i, (x, y) in enumerate(cl):
        if i == 0:
            dx, dy = cl[1][0] - x, cl[1][1] - y
        elif i == n:
            dx, dy = x - cl[i - 1][0], y - cl[i - 1][1]
        else:
            dx, dy = cl[i + 1][0] - cl[i - 1][0], cl[i + 1][1] - cl[i - 1][1]
        L = math.hypot(dx, dy) + 1e-9
        nx, ny = -dy / L, dx / L
        t = i / n
        w = lerp(w0, w1, t ** wpow) * 0.5
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
    return cl, left, right


def draw_blade(cell, base, ctrl, tip, w0, w1, pal, n=14, edge=None, hl=0.55, tipcol=None):
    """Grass / reed blade with gradient segments + highlight + midrib."""
    cl, left, right = blade_outline(base, ctrl, tip, w0, w1, n)
    full = left + right[::-1]
    cell.poly(full, pal["mid"])
    # darker base section (first 38 %)
    k = int(n * 0.38)
    seg = left[:k + 1] + right[:k + 1][::-1]
    cell.poly(seg, pal["dark"])
    # dark-to-mid blend around 30-55 %
    k0, k1 = int(n * 0.22), int(n * 0.6)
    seg = left[k0:k1 + 1] + right[k0:k1 + 1][::-1]
    cell.poly(seg, col_mix(pal["mid"], pal["dark"], 0.45))
    # light upper section
    if tipcol is not None:
        k2 = int(n * 0.62)
        seg = left[k2:] + right[k2:][::-1]
        cell.poly(seg, tipcol)
    # highlight strip along one side
    if hl > 0:
        strip = []
        for i in range(int(n * 0.12), n - 1):
            t = i / n
            strip.append((lerp(cl[i][0], left[i][0], 0.42), lerp(cl[i][1], left[i][1], 0.42)))
        for i in range(n - 2, int(n * 0.12) - 1, -1):
            strip.append((lerp(cl[i][0], left[i][0], 0.08), lerp(cl[i][1], left[i][1], 0.08)))
        if len(strip) >= 3:
            cell.poly(strip, col_mix(pal["mid"], pal["light"], hl))
    # midrib
    cell.line(cl[1:-1], pal.get("vein", col_shade(pal["mid"], 0.72)), w0 * 0.16, joint="curve")
    if edge is not None:
        cell.line(left + right[::-1] + [left[0]], edge, 0.0022, joint="curve")


def leaf_curves(base, tip, half_w, shape="ovate", bend=0.0, n=22, asym=0.0):
    bx, by = base
    tx, ty = tip
    dx, dy = tx - bx, ty - by
    L = math.hypot(dx, dy) + 1e-9
    ux, uy = dx / L, dy / L
    px, py = -uy, ux
    cl, left, right = [], [], []
    for i in range(n + 1):
        t = i / n
        c_x = bx + dx * t + px * bend * L * math.sin(math.pi * t)
        c_y = by + dy * t + py * bend * L * math.sin(math.pi * t)
        if shape == "ovate":
            w = math.sin(math.pi * (t ** 0.80)) ** 0.82
        elif shape == "ovate_tip":
            w = (math.sin(math.pi * (t ** 0.86)) ** 0.82) * (1 - 0.25 * t)
        elif shape == "lanceolate":
            w = math.sin(math.pi * (t ** 0.92)) ** 0.95
        elif shape == "willow":
            w = math.sin(math.pi * (t ** 0.86)) ** 1.0 * (1 - 0.18 * t)
        elif shape == "round":
            w = math.sin(math.pi * (t ** 0.96)) ** 0.68
        else:
            w = math.sin(math.pi * t)
        ww = half_w * w * (1 + asym * (t - 0.5))
        cl.append((c_x, c_y))
        left.append((c_x + px * ww, c_y + py * ww))
        right.append((c_x - px * ww, c_y - py * ww))
    return cl, left, right


def draw_leaf(cell, base, tip, half_w, p, shape="ovate", bend=0.0, veins=4, vein_w=0.0045,
              outline=True, gloss=False, lit_side="left", n=22, veinf=0.9, darkside=False, edge_w=0.0035):
    """Two-tone foliar leaf with veins & gloss streak.
    p keys: mid, light, dark, vein, edge(optional), gloss(optional)."""
    cl, left, right = leaf_curves(base, tip, half_w, shape=shape, bend=bend, n=n)
    lit = left if lit_side == "left" else right
    shd = right if lit_side == "left" else left
    full = left + right[::-1]
    cell.poly(full, p["mid"])
    # lit half
    cell.poly(cl + lit[::-1], p["light"])
    if darkside:
        strip = []
        for i in range(2, n - 1):
            strip.append((lerp(cl[i][0], shd[i][0], 0.55), lerp(cl[i][1], shd[i][1], 0.55)))
        strip += shd[2:n - 1][::-1]
        cell.poly(strip, col_mix(p["mid"], p["dark"], 0.55))
    # gloss streak along the lit side
    if gloss:
        gc = p.get("gloss", col_mix(p["light"], (255, 255, 225), 0.45))
        g = []
        for i in range(int(n * 0.16), int(n * 0.86)):
            t = (i - int(n * 0.16)) / max(1, (int(n * 0.86) - int(n * 0.16)))
            off = 0.18 + 0.46 * math.sin(math.pi * t) ** 0.7
            g.append((lerp(cl[i][0], lit[i][0], off), lerp(cl[i][1], lit[i][1], off)))
        for i in range(int(n * 0.86) - 1, int(n * 0.16) - 1, -1):
            t = (i - int(n * 0.16)) / max(1, (int(n * 0.86) - int(n * 0.16)))
            off = 0.15 + 0.30 * math.sin(math.pi * t) ** 0.7
            g.append((lerp(cl[i][0], lit[i][0], off), lerp(cl[i][1], lit[i][1], off)))
        if len(g) >= 3:
            cell.poly(g, gc)
    # midrib
    cell.line(cl[1:-1], p["vein"], vein_w * 1.35, joint="curve")
    # side veins
    if veins > 0:
        for k in range(veins):
            t = 0.16 + 0.66 * (k / max(1, veins - 1))
            i = int(round(t * n))
            i2 = min(n - 2, i + int(n * 0.16))
            vc = p.get("vein2", col_mix(p["vein"], p["mid"], 0.35))
            for side, tgt in ((lit, lit_side), (shd, "shd")):
                if side is tgt or True:
                    end = (lerp(cl[i2][0], side[i2][0], veinf), lerp(cl[i2][1], side[i2][1], veinf))
                    cell.line([cl[i], cl[i2], end], vc, vein_w * 0.78, joint="curve")
    if outline:
        ec = p.get("edge", p["dark"])
        cell.line(full + [full[0]], ec, edge_w, joint="curve")
    return cl, left, right


def draw_twig(cell, pts, w0, w1, col, col_hi=None):
    tapered_stroke(cell, pts, w0, w1, col)
    if col_hi is not None and len(pts) > 3:
        k = len(pts) // 3
        off = [(x + (w0 * 0.14), y - w0 * 0.14) for x, y in pts[k:]]
        cell.line(off, col_hi, max(0.0025, w0 * 0.22), joint="curve")


# ----------------------------------------------------------------------------
#  tileable noise (numpy)
# ----------------------------------------------------------------------------
def noise_uv(u, v, cx, cy, seed, wrapx=True, wrapy=True):
    """Value noise sampled on u,v grids in [0,1); cx,cy integer cell counts."""
    rng = np.random.default_rng(seed)
    gx, gy = int(cx), int(cy)
    grid = rng.random((gy, gx), dtype=np.float32)
    x = u * gx
    y = v * gy
    x0 = np.floor(x).astype(np.int32)
    y0 = np.floor(y).astype(np.int32)
    fx = x - x0
    fy = y - y0
    fx = fx * fx * (3 - 2 * fx)
    fy = fy * fy * (3 - 2 * fy)
    x1 = x0 + 1
    y1 = y0 + 1
    if wrapx:
        x0 %= gx
        x1 %= gx
    else:
        x0 = np.clip(x0, 0, gx - 1)
        x1 = np.clip(x1, 0, gx - 1)
    if wrapy:
        y0 %= gy
        y1 %= gy
    else:
        y0 = np.clip(y0, 0, gy - 1)
        y1 = np.clip(y1, 0, gy - 1)
    a = grid[y0, x0]
    b = grid[y0, x1]
    c = grid[y1, x0]
    d = grid[y1, x1]
    top = a + (b - a) * fx
    bot = c + (d - c) * fx
    return top + (bot - top) * fy


def fbm_uv(u, v, cx, cy, seed, octaves=4, gain=0.5, lac=2.0, ridged=False):
    shape = np.broadcast_shapes(np.shape(u), np.shape(v))
    total = np.zeros(shape, dtype=np.float32)
    amp = 1.0
    norm = 0.0
    fx, fy = int(cx), int(cy)
    for o in range(octaves):
        n = noise_uv(u, v, max(1, fx), max(1, fy), seed + 101 * o)
        if ridged:
            n = 1.0 - np.abs(2.0 * n - 1.0)
        total += amp * n
        norm += amp
        amp *= gain
        fx = int(round(fx * lac))
        fy = int(round(fy * lac))
    return total / norm
