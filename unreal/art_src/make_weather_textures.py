# -*- coding: utf-8 -*-
# M5 weather-time: generate the procedural textures used by the rain / puddle / windshield materials.
# Run (external Python with Pillow + numpy; NOT inside UE):
#   "C:/Users/zunff/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/python/python.exe" unreal/art_src/make_weather_textures.py
# Outputs (tracked in git, imported by unreal/scripts/make_weather_materials.py):
#   unreal/art_src/puddle_mask.png      tileable fBm cloud -> shallow-puddle mask on the wet road
#   unreal/art_src/rain_streak.png      32x128 RGBA vertical rain streak sprite
#   unreal/art_src/windshield_rain.png  512x512 RGBA tileable droplets + run-off streaks on the cab glass
import math
import os

import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "art_src")
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(20261222)


def tileable_fbm(size, n_freq=48, seed=7):
    """Periodic smooth noise in [0,1]: random integer-frequency sinusoids (periodic on the tile)."""
    r = np.random.default_rng(seed)
    y, x = np.mgrid[0:size, 0:size].astype(np.float32) / float(size)
    acc = np.zeros((size, size), dtype=np.float32)
    for i in range(n_freq):
        fx = int(r.integers(-6, 7))
        fy = int(r.integers(-6, 7))
        if fx == 0 and fy == 0:
            fx = 1
        f = math.sqrt(fx * fx + fy * fy)
        amp = 1.0 / (1.0 + f) ** 1.35
        ph = float(r.uniform(0, 2 * math.pi))
        acc += amp * np.cos(2 * math.pi * (fx * x + fy * y) + ph)
    acc -= acc.min()
    acc /= max(1e-6, acc.max())
    return acc


def make_puddle_mask():
    size = 512
    a = tileable_fbm(size, 40, 11)
    b = tileable_fbm(size, 22, 23)
    c = tileable_fbm(size, 96, 41)
    # large pools + broken edges: keep the mid band, sharpen a little so puddles read as distinct pools.
    m = 0.58 * a + 0.30 * b + 0.12 * c
    m = np.clip((m - 0.5) * 1.9 + 0.5, 0.0, 1.0)
    m = m * m * (3.0 - 2.0 * m)  # smoothstep
    rgb = np.stack([m, m, m], axis=-1)
    img = Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8), "RGB")
    img.save(os.path.join(OUT, "puddle_mask.png"))
    print("puddle_mask.png", img.size)


def make_rain_streak():
    w, h = 32, 128
    y = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
    x = np.linspace(-1.0, 1.0, w, dtype=np.float32)[None, :]
    # narrow bright core + soft halo, fading at both ends
    core = np.exp(-(x * x) / 0.045)
    halo = np.exp(-(x * x) / 0.20) * 0.35
    endfade = np.clip(np.minimum(y, 1.0 - y) / 0.16, 0.0, 1.0)
    endfade = endfade * endfade * (3.0 - 2.0 * endfade)
    # subtle bright head near the bottom (leading droplet)
    head = np.exp(-((y - 0.88) / 0.05) ** 2) * 0.35
    alpha = np.clip((core + halo) * endfade * (0.80 + head), 0.0, 1.0)
    alpha = (alpha * 255).astype(np.uint8)
    col = np.zeros((h, w, 3), dtype=np.float32)
    col[..., 0] = 0.80
    col[..., 1] = 0.87
    col[..., 2] = 0.98
    rgba = np.dstack([(col * 255).astype(np.uint8), alpha])
    img = Image.fromarray(rgba, "RGBA")
    img.save(os.path.join(OUT, "rain_streak.png"))
    print("rain_streak.png", img.size)


def make_windshield_rain():
    """Tileable RGBA: scattered beads (droplets) + a few run-off rivulets. RGB = cool white highlight, A = coverage."""
    size = 512
    alpha = np.zeros((size, size), dtype=np.float32)
    lum = np.zeros((size, size), dtype=np.float32)

    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)

    def wrap_delta(d, n):
        return (d + n * 0.5) % n - n * 0.5

    def add_blob(cx, cy, rx, ry, strength, rim=0.35):
        dx = wrap_delta(xx - cx, size) / rx
        dy = wrap_delta(yy - cy, size) / ry
        d2 = dx * dx + dy * dy
        a = np.exp(-d2 * 1.9) * strength
        # darker edge / brighter centre so beads read as refracting water
        rimv = np.exp(-((np.sqrt(d2) - 0.82) ** 2) / 0.035) * strength * rim
        np.maximum(alpha, a, out=alpha)
        lum[:] = np.maximum(lum, a * 0.80 + rimv * 0.6)

    # ---- scattered beads: many small, a few medium/large
    for _ in range(360):
        cx = rng.uniform(0, size)
        cy = rng.uniform(0, size)
        r = float(rng.uniform(1.2, 4.6))
        if rng.random() < 0.10:
            r = float(rng.uniform(5.0, 9.5))
        add_blob(cx, cy, r * float(rng.uniform(0.75, 1.1)), r * float(rng.uniform(1.0, 1.75)),
                 float(rng.uniform(0.35, 0.85)))
    # ---- run-off rivulets: wavy vertical trails with beads along them
    for _ in range(34):
        x0 = float(rng.uniform(0, size))
        y0 = float(rng.uniform(0, size))
        length = float(rng.uniform(55, 210))
        width = float(rng.uniform(1.4, 3.2))
        amp = float(rng.uniform(2.0, 7.0))
        freq = float(rng.uniform(0.018, 0.040))
        phase = float(rng.uniform(0, 6.28))
        for s in range(int(length)):
            t = s / length
            cy = y0 + s
            cx = x0 + math.sin(s * freq + phase) * amp * (0.35 + t)
            env = math.sin(math.pi * min(1.0, t * 1.05)) ** 0.7
            rr = width * (0.7 + 0.6 * t)
            dx = wrap_delta(xx - cx, size) / rr
            dy = wrap_delta(yy - (cy % size), size) / 1.2
            a = np.exp(-(dx * dx + dy * dy) * 2.4) * 0.38 * env
            np.maximum(alpha, a, out=alpha)
            np.maximum(lum, a * 0.95, out=lum)
        # leading bead at the bottom of the rivulet
        add_blob(x0 + math.sin(length * freq + phase) * amp, (y0 + length) % size,
                 width * 1.9, width * 2.6, 0.75)
    # ---- slight blur so the beads have soft edges, then a mild contrast lift
    aimg = Image.fromarray((np.clip(alpha, 0, 1) * 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(0.7))
    alpha = np.asarray(aimg, dtype=np.float32) / 255.0
    alpha = np.clip(alpha * 1.35, 0.0, 1.0)
    lum = np.clip(lum, 0.0, 1.0)
    # colour: cool glass highlight, slightly brighter where the droplet is denser
    col = np.zeros((size, size, 3), dtype=np.float32)
    col[..., 0] = 0.72 + 0.22 * lum
    col[..., 1] = 0.80 + 0.17 * lum
    col[..., 2] = 0.92 + 0.08 * lum
    rgba = np.dstack([(np.clip(col, 0, 1) * 255).astype(np.uint8), (alpha * 255).astype(np.uint8)])
    img = Image.fromarray(rgba, "RGBA")
    img.save(os.path.join(OUT, "windshield_rain.png"))
    print("windshield_rain.png", img.size, "alpha mean", float(alpha.mean()))


if __name__ == "__main__":
    make_puddle_mask()
    make_rain_streak()
    make_windshield_rain()
    print("weather textures done ->", OUT)
