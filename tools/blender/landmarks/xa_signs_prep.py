# -*- coding: utf-8 -*-
# landmark-xian: generate shop-sign atlases for xa_huiminjie (night market street): signs_h.jpg (10 horizontal boards) + signs_v.jpg (8 vertical hanging banners).
# Run: python tools/blender/landmarks/xa_signs_prep.py
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT = r'C:\code\driver'
OUT = os.path.join(ROOT, 'artifacts', 'm4_pool', 'xa_tex')
os.makedirs(OUT, exist_ok=True)
F_HEI = r'C:\Windows\Fonts\simhei.ttf'; F_BD = r'C:\Windows\Fonts\msyhbd.ttc'; F_KAI = r'C:\Windows\Fonts\simkai.ttf'

H_SIGNS = [
    ('回民街', (126, 14, 12), (255, 214, 96), (255, 230, 150), F_KAI, '西安·回坊'),
    ('老孙家羊肉泡馍', (72, 10, 10), (252, 206, 104), (255, 220, 160), F_KAI, '百年老字号'),
    ('肉夹馍', (18, 15, 13), (252, 236, 200), (240, 170, 70), F_BD, '腊汁肉 白吉馍'),
    ('麻酱凉皮', (152, 22, 16), (255, 228, 110), (255, 240, 200), F_HEI, '秘制麻酱'),
    ('甑糕', (16, 14, 12), (250, 200, 90), (235, 160, 70), F_KAI, '糯米 红枣 蜜豆'),
    ('biangbiang面', (240, 188, 56), (142, 20, 14), (255, 236, 170), F_BD, '手工裤带面'),
    ('红柳烤肉', (20, 17, 14), (255, 146, 56), (255, 214, 160), F_HEI, '炭火现烤'),
    ('酸梅汤', (10, 52, 50), (240, 240, 214), (255, 220, 130), F_KAI, '冰镇 消暑'),
    ('黄桂柿子饼', (112, 18, 12), (255, 212, 100), (255, 232, 170), F_KAI, '临潼火晶柿'),
    ('腊牛肉', (60, 16, 12), (255, 214, 96), (240, 160, 80), F_HEI, '清真 老店'),
]
V_SIGNS = [
    ('回民街', (126, 14, 12), (255, 214, 96), F_KAI),
    ('羊肉泡馍', (72, 10, 10), (252, 206, 104), F_KAI),
    ('肉夹馍', (18, 15, 13), (252, 236, 200), F_BD),
    ('麻酱凉皮', (152, 22, 16), (255, 228, 110), F_HEI),
    ('甑糕', (16, 14, 12), (250, 200, 90), F_KAI),
    ('酸梅汤', (10, 52, 50), (240, 240, 214), F_KAI),
    ('红柳烤肉', (20, 17, 14), (255, 146, 56), F_HEI),
    ('biang面', (240, 188, 56), (142, 20, 14), F_BD),
]


def sign_cell(text, bg, fg, sub, fpath, w, h, border=(190, 146, 62)):
    im = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(im)
    # subtle vertical gradient
    for y in range(h):
        k = 0.86 + 0.22 * (1 - y / h)
        c = tuple(int(min(255, v * k)) for v in bg)
        d.line([(0, y), (w, y)], fill=c)
    # border
    d.rectangle([5, 5, w - 6, h - 6], outline=border, width=5)
    d.rectangle([13, 13, w - 14, h - 14], outline=tuple(int(v * 0.72) for v in border), width=2)
    # fit main text
    size = int(h * 0.56)
    avail = w - 48 - (d.textlength(sub, font=ImageFont.truetype(F_HEI, max(12, int(h * 0.15)))) + 22 if sub else 0)
    while size > 16:
        f = ImageFont.truetype(fpath, size)
        if d.textlength(text, font=f) <= avail: break
        size -= 2
    f = ImageFont.truetype(fpath, size)
    bb = d.textbbox((0, 0), text, font=f)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    tx = 26 - bb[0]
    ty = (h - th) // 2 - bb[1] - (4 if sub else 0)
    d.text((tx + 3, ty + 3), text, font=f, fill=(0, 0, 0))
    d.text((tx, ty), text, font=f, fill=fg, stroke_width=1, stroke_fill=tuple(int(v * 0.55) for v in fg))
    if sub:
        sf = ImageFont.truetype(F_HEI, max(12, int(h * 0.145)))
        sw = d.textlength(sub, font=sf)
        d.rounded_rectangle([w - sw - 34, h - 46, w - 20, h - 16], radius=8, fill=tuple(int(v * 0.55) for v in bg), outline=border, width=1)
        d.text((w - sw - 27, h - 43), sub, font=sf, fill=(250, 222, 150))
    # little warm bulb dots at corners
    for (bx, by) in ((22, 22), (w - 24, 22), (22, h - 24), (w - 24, h - 24)):
        d.ellipse([bx - 4, by - 4, bx + 4, by + 4], fill=(255, 224, 150))
    return im


def main():
    W = H = 1024
    ah = Image.new('RGB', (W, H), (10, 10, 10))
    for i, (t, bg, fg, sub, fp, s) in enumerate(H_SIGNS):
        col, row = i % 2, i // 2
        cell = sign_cell(t, bg, fg, s, fp, 506, 196)
        ah.paste(cell, (col * 512 + 3, row * 204 + 4))
    ah.save(os.path.join(OUT, 'signs_h.jpg'), quality=93)
    av = Image.new('RGB', (W, H), (10, 10, 10))
    for i, (t, bg, fg, fp) in enumerate(V_SIGNS):
        col, row = i % 4, i // 4
        w, h = 250, 506
        im = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(im)
        for y in range(h):
            k = 0.86 + 0.22 * (1 - y / h); c = tuple(int(min(255, v * k)) for v in bg); d.line([(0, y), (w, y)], fill=c)
        d.rectangle([4, 4, w - 5, h - 5], outline=(196, 150, 64), width=5); d.rectangle([11, 11, w - 12, h - 12], outline=(110, 84, 36), width=2)
        n = len(t); fs = int(min(90, (h - 90) / n * 0.92))
        f = ImageFont.truetype(fp, fs)
        # per-char vertical layout; ascii chars get half height
        units = []
        for ch in t:
            bb = d.textbbox((0, 0), ch, font=f); units.append((ch, bb[2] - bb[0], bb[3] - bb[1], bb[0], bb[1], 0.62 if ord(ch) < 128 else 1.0))
        total = sum(u[2] + 12 for u in units); cy = (h - total) / 2
        for ch, cw, chh, bx, by, k in units:
            d.text((w / 2 - cw / 2 - bx + 2, cy - by + 2), ch, font=f, fill=(0, 0, 0))
            d.text((w / 2 - cw / 2 - bx, cy - by), ch, font=f, fill=fg)
            cy += (chh + 12) * k
        for (bx, by) in ((20, 20), (w - 22, 20), (20, h - 22), (w - 22, h - 22)):
            d.ellipse([bx - 4, by - 4, bx + 4, by + 4], fill=(255, 224, 150))
        av.paste(im, (col * 256 + 3, row * 512 + 3))
    av.save(os.path.join(OUT, 'signs_v.jpg'), quality=93)
    print('SIGNS DONE')


if __name__ == '__main__':
    main()
