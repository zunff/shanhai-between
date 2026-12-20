# -*- coding: utf-8 -*-
"""Preview-only exterior backdrop: golden-hour coastal highway seen through the cab glazing.
This is NOT part of the exported GLB — it only gives the Cycles preview a believable outside world.
Output: tools/blender/truck-interior/tex/preview_backdrop.png (2048x1024)
"""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "tex", "preview_backdrop.png")
W, H = 2048, 1024
HOR = 650  # horizon row (63.5 % from top) -> mapped to glTF y ~ +3.3 at the backdrop card


def mix(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def main():
    rng = random.Random(7)
    # ---------- sky gradient
    stops = [(0.0, (14, 26, 58)), (0.28, (36, 52, 96)), (0.50, (86, 78, 116)), (0.70, (176, 110, 112)),
             (0.86, (240, 150, 92)), (0.95, (255, 190, 116)), (1.0, (255, 214, 142))]
    im = Image.new("RGB", (W, H), (0, 0, 0))
    px = im.load()
    for y in range(HOR + 1):
        t = y / HOR
        for k in range(len(stops) - 1):
            if stops[k][0] <= t <= stops[k + 1][0]:
                u = (t - stops[k][0]) / (stops[k + 1][0] - stops[k][0])
                c = mix(stops[k][1], stops[k + 1][1], u)
                break
        for x in range(W):
            px[x, y] = c
    im = im.convert("RGBA")

    # ---------- sun glow
    sunx, suny = 1215, 612
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for r, a, col in [(430, 26, (255, 170, 90)), (280, 42, (255, 190, 110)), (170, 70, (255, 214, 150)),
                      (92, 150, (255, 230, 180)), (44, 255, (255, 246, 220))]:
        gd.ellipse([sunx - r, suny - r * 0.82, sunx + r, suny + r * 0.82], fill=col + (a,))
    glow = glow.filter(ImageFilter.GaussianBlur(34))
    im = Image.alpha_composite(im, glow)

    # ---------- clouds (stretched warm-lit streaks)
    cl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cl)
    for _ in range(46):
        cx = rng.randint(-100, W + 100)
        cy = rng.randint(90, 520)
        cw = rng.randint(90, 420)
        ch = rng.randint(8, 30)
        t = (cy - 90) / 430.0
        col = mix((26, 36, 72), (206, 124, 110), t)
        cd.ellipse([cx - cw, cy - ch, cx + cw, cy + ch], fill=col + (70,))
        # warm rim underneath
        cd.ellipse([cx - cw * 0.7, cy + ch * 0.2, cx + cw * 0.8, cy + ch * 1.4], fill=(255, 170, 110, 42))
    cl = cl.filter(ImageFilter.GaussianBlur(14))
    im = Image.alpha_composite(im, cl)

    d = ImageDraw.Draw(im, "RGBA")

    # ---------- distant mountain ranges (3 layers)
    def ridge(base_y, amp, color, seed, gust=0.5, warm=0.0):
        r2 = random.Random(seed)
        pts = [(-20, HOR + 4)]
        x = -20
        ph = [r2.uniform(0, 6.28) for _ in range(4)]
        fr = [r2.uniform(0.002, 0.009) for _ in range(4)]
        while x <= W + 20:
            y = base_y - amp * (0.55 + 0.25 * math.sin(x * fr[0] + ph[0]) + 0.14 * math.sin(x * fr[1] + ph[1])
                                + 0.07 * math.sin(x * fr[2] + ph[2]) + 0.035 * math.sin(x * fr[3] + ph[3]))
            # larger mountains on the left third, lower toward the sea on the right
            env = 1.25 - 0.65 * (x / W) + 0.25 * math.sin(x * 0.004 + 0.8)
            y = base_y - (base_y - y) * max(0.25, env)
            pts.append((x, y))
            x += 16
        pts += [(W + 20, HOR + 8), (-20, HOR + 8)]
        d.polygon(pts, fill=color)
        return pts

    ridge(HOR - 6, 150, (128, 96, 112, 255), 3)
    ridge(HOR - 4, 104, (86, 76, 104, 255), 11)
    ridge(HOR - 2, 66, (52, 56, 86, 255), 19)
    # haze glow along the horizon
    hz = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hz)
    hd.rectangle([0, HOR - 26, W, HOR + 14], fill=(255, 176, 110, 90))
    hz = hz.filter(ImageFilter.GaussianBlur(18))
    im = Image.alpha_composite(im, hz)
    d = ImageDraw.Draw(im, "RGBA")

    # ---------- ground plane base
    for y in range(HOR, H):
        t = (y - HOR) / float(H - HOR)
        c = mix((92, 88, 76), (30, 34, 38), t ** 0.7)
        d.line([(0, y), (W, y)], fill=c)
    # sea strip on the right horizon
    d.polygon([(1250, HOR - 6), (W, HOR - 8), (W, HOR + 74), (1300, HOR + 18)], fill=(52, 86, 106, 255))
    for k in range(26):
        yy = HOR + 2 + k * 2.6
        xx = rng.randint(1300, W - 60)
        ln = rng.randint(20, 120)
        d.line([(xx, yy), (xx + ln, yy)], fill=(255, 190, 130, rng.randint(30, 100)), width=2)
    # fields / meadows left & right
    d.polygon([(0, HOR + 26), (760, HOR + 12), (560, H), (0, H)], fill=(58, 64, 48, 255))
    d.polygon([(0, HOR + 70), (600, HOR + 30), (300, H), (0, H)], fill=(40, 48, 38, 255))
    d.polygon([(1420, HOR + 34), (W, HOR + 78), (W, H), (1560, H)], fill=(64, 62, 46, 255))
    # warm light wash on fields
    wash = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wash)
    wd.polygon([(0, HOR + 30), (700, HOR + 20), (900, H), (0, H)], fill=(220, 130, 60, 40))
    wash = wash.filter(ImageFilter.GaussianBlur(30))
    im = Image.alpha_composite(im, wash)
    d = ImageDraw.Draw(im, "RGBA")

    # ---------- road (trapezoid toward vanishing point at x=1024)
    vx, vy = 1024, HOR + 2
    def road_edge(y):
        t = (y - vy) / float(H - vy)
        return vx, 8 + t * t * 560 + t * 260

    for y in range(vy, H):
        cxl, hw = road_edge(y)
        c = mix((120, 106, 100), (44, 44, 52), ((y - vy) / float(H - vy)) ** 0.55)
        d.line([(cxl - hw, y), (cxl + hw, y)], fill=c)
    # shoulders
    for sgn in (-1, 1):
        d.polygon([(vx + sgn * 10, vy), (vx + sgn * 16, vy), (vx + sgn * 860, H), (vx + sgn * 640, H)], fill=(150, 126, 104, 255))
        d.polygon([(vx + sgn * 16, vy), (vx + sgn * 19, vy), (vx + sgn * 905, H), (vx + sgn * 860, H)], fill=(205, 190, 168, 255))
    # lane edge lines + dashed centre
    for sgn in (-1, 1):
        d.polygon([(vx + sgn * 9, vy), (vx + sgn * 11, vy), (vx + sgn * 530, H), (vx + sgn * 492, H)], fill=(236, 228, 208, 255))
    for k in range(11):
        t0 = (k / 11.0) ** 2.0
        t1 = ((k + 0.48) / 11.0) ** 2.0
        y0, y1 = vy + t0 * (H - vy) + 6, vy + t1 * (H - vy) + 6
        w0, w1 = 2 + t0 * 20, 2 + t1 * 26
        d.polygon([(vx - w0, y0), (vx + w0, y0), (vx + w1, y1), (vx - w1, y1)], fill=(242, 224, 178, 255))
    # lane sheen reflection under sun
    sheen = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sheen)
    sd.polygon([(vx - 10, vy), (vx + 60, vy), (vx + 240, H), (vx + 20, H)], fill=(255, 190, 130, 60))
    sheen = sheen.filter(ImageFilter.GaussianBlur(22))
    im = Image.alpha_composite(im, sheen)
    d = ImageDraw.Draw(im, "RGBA")

    # ---------- guardrails (W-beam) left & right
    def guardrail(sgn, col=(196, 190, 178, 255), dark=(70, 72, 80, 255)):
        top, bot = [], []
        for k in range(0, 25):
            t = k / 24.0
            y = vy + (t ** 1.9) * (H - vy) + 24
            x = vx + sgn * (52 + (t ** 1.9) * 520 + t * 90)
            hh = 5 + t * 34
            top.append((x, y - hh))
            bot.append((x, y))
        for k in range(len(top) - 1):
            d.polygon([top[k], top[k + 1], bot[k + 1], bot[k]], fill=dark)
            mid0 = (top[k][0], top[k][1] + 3 + k * 0.5)
            mid1 = (top[k + 1][0], top[k + 1][1] + 3 + (k + 1) * 0.5)
            d.line([mid0, mid1], fill=col, width=2 + k // 4)
            d.line([mid0, mid1], fill=(255, 210, 150, 120), width=max(1, k // 6))
        # posts
        for k in range(2, 24, 4):
            x, y = top[k]
            ph = 18 + k * 4
            d.rectangle([x - 2 - k // 8, y, x + 2 + k // 8, y + ph], fill=(34, 36, 44, 255))

    guardrail(1)
    guardrail(-1)

    # ---------- roadside tree / bush silhouettes
    def tree(x, y, w, h, col=(24, 30, 38, 230)):
        d.rectangle([x - w * 0.05, y - h * 0.3, x + w * 0.05, y], fill=col)
        for _ in range(7):
            ex = x + rng.uniform(-w * 0.5, w * 0.5)
            ey = y - h * rng.uniform(0.35, 1.0)
            r = w * rng.uniform(0.22, 0.45)
            d.ellipse([ex - r, ey - r * 0.85, ex + r, ey + r * 0.85], fill=col)

    for x, w, h in [(80, 130, 240), (250, 100, 180), (420, 70, 120), (560, 55, 95), (1620, 70, 120), (1760, 110, 200), (1930, 150, 290)]:
        tree(x, HOR + 44 + (x % 5) * 6, w, h)
    # distant truck ahead in our lane
    tx, ty = 1012, 614
    d.rounded_rectangle([tx - 34, ty - 36, tx + 34, ty + 16], 5, fill=(42, 46, 60, 255))
    d.rectangle([tx - 28, ty - 30, tx + 28, ty - 4], fill=(188, 108, 52, 230))
    d.rectangle([tx - 34, ty + 8, tx + 34, ty + 20], fill=(16, 18, 24, 255))
    for sx in (-26, 26):
        d.ellipse([tx + sx - 6, ty + 2, tx + sx + 6, ty + 14], fill=(255, 70, 40, 255))
        d.ellipse([tx + sx - 12, ty - 2, tx + sx + 12, ty + 18], fill=(255, 80, 40, 60))

    # ---------- warm atmosphere haze toward sun
    at = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ad = ImageDraw.Draw(at)
    ad.ellipse([sunx - 520, HOR - 230, sunx + 520, HOR + 240], fill=(255, 170, 100, 52))
    at = at.filter(ImageFilter.GaussianBlur(90))
    im = Image.alpha_composite(im, at)

    # ---------- subtle vignette / grade
    arr = np.asarray(im.convert("RGB"), dtype=np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H * 0.55) / (H * 0.65)) ** 2)
    vig = np.clip(1.08 - 0.20 * r ** 2, 0.72, 1.08)
    arr = np.clip(arr * vig[..., None] + 6.0, 0, 255).astype(np.uint8)
    Image.fromarray(arr, "RGB").save(OUT, optimize=True)
    print("backdrop ->", OUT, os.path.getsize(OUT) // 1024, "KB")


if __name__ == "__main__":
    main()
