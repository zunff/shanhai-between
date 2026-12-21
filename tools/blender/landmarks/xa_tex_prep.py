# -*- coding: utf-8 -*-
# landmark-xian texture preparation (run with workspace python + Pillow, BEFORE Blender):
#  - tint Poly Haven brick scans into Xi'an grey wall brick / warm pagoda brick
#  - recolour mint.gg CC0 models for Xi'an: palace hall (yellow roofs -> dark grey-green glazed tiles, white marble -> grey stone)
#    and ancient-chinese-warrior (painted colours -> fired terracotta clay)
#  - generated inscription / plaque / shop-sign atlases (Pillow + Windows CJK fonts)
# Run: python tools/blender/landmarks/xa_tex_prep.py
import os, io, sys, json, struct, math
from PIL import Image, ImageEnhance, ImageFilter, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
PH = os.path.join(ROOT, 'artifacts', 'm4_pool', 'ph')
MINT = os.path.join(ROOT, 'artifacts', 'm4_pool', 'mint_xian')
OUT = os.path.join(ROOT, 'artifacts', 'm4_pool', 'xa_tex')
os.makedirs(OUT, exist_ok=True)
FONT_KAI = r'C:\Windows\Fonts\simkai.ttf'
FONT_HEI = r'C:\Windows\Fonts\simhei.ttf'
FONT_BD = r'C:\Windows\Fonts\msyhbd.ttc'
FONT_SONG = r'C:\Windows\Fonts\simsun.ttc'


def font(path, size):
    return ImageFont.truetype(path, size)


def read_glb_py(path):
    b = open(path, 'rb').read()
    magic, ver, ln = struct.unpack('<4sII', b[:12])
    assert magic == b'glTF' and ver == 2
    off = 12; j = None; binc = b''
    while off < ln:
        cl, ct = struct.unpack('<I4s', b[off:off + 8]); data = b[off + 8:off + 8 + cl]
        if ct == b'JSON': j = json.loads(data)
        elif ct == b'BIN\x00': binc = data
        off += 8 + cl
    return j, binc


def rewrite_glb_images(j, binc, fn):
    imgs = j.get('images', []); bvs = j.get('bufferViews', [])
    img_bv = {im['bufferView'] for im in imgs if 'bufferView' in im}
    new_bin = bytearray(); new_off = {}
    for i, bv in enumerate(bvs):
        if i in img_bv: continue
        o = bv.get('byteOffset', 0); n = bv['byteLength']
        new_bin += b'\x00' * ((4 - len(new_bin) % 4) % 4); new_off[i] = len(new_bin); new_bin += binc[o:o + n]
    for k, im in enumerate(imgs):
        bv = bvs[im['bufferView']]; o = bv.get('byteOffset', 0); n = bv['byteLength']
        pil = Image.open(io.BytesIO(binc[o:o + n])); pil.load()
        if im.get('name') != 'diffuse' and fn is not None:
            # keep normal / orm as-is (re-encode JPEG q92 to limit size)
            buf = io.BytesIO(); pil.convert('RGB').save(buf, format='JPEG', quality=92, subsampling=1)
        else:
            rgb = pil.convert('RGB'); rgb = fn(rgb)
            buf = io.BytesIO(); rgb.save(buf, format='JPEG', quality=90, optimize=True, subsampling=1)
        nb = buf.getvalue(); new_bin += b'\x00' * ((4 - len(new_bin) % 4) % 4)
        bv['byteOffset'] = len(new_bin); bv['byteLength'] = len(nb); new_bin += nb
        im['mimeType'] = 'image/jpeg'
    for i, bv in enumerate(bvs):
        if i not in new_off and i not in img_bv:
            bv['byteOffset'] = 0; bv['byteLength'] = 0
        elif i in new_off:
            bv['byteOffset'] = new_off[i]
    j['buffers'] = [{'byteLength': len(new_bin)}]
    jb = json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode('utf-8'); jb += b' ' * ((4 - len(jb) % 4) % 4)
    bb = bytes(new_bin) + b'\x00' * ((4 - len(new_bin) % 4) % 4)
    total = 12 + 8 + len(jb) + 8 + len(bb)
    out = path_out
    with open(out, 'wb') as f:
        f.write(struct.pack('<4sII', b'glTF', 2, total)); f.write(struct.pack('<I4s', len(jb), b'JSON')); f.write(jb)
        f.write(struct.pack('<I4s', len(bb), b'BIN\x00')); f.write(bb)
    return out


# ---------------- 1. tinted brick scans ----------------
def prep_bricks():
    src = Image.open(os.path.join(PH, 'brick_wall_13_diff.jpg')).convert('RGB')
    src = ImageEnhance.Brightness(src).enhance(1.22); src = ImageEnhance.Contrast(src).enhance(1.62)
    # Xi'an city-wall grey-blue brick: desaturate, cool grey-blue, slightly lighter mortar
    grey = ImageEnhance.Color(src).enhance(0.40)
    r, g, b = grey.split()
    r = r.point(lambda v: int(min(255, v * 0.74 + 2)))
    g = g.point(lambda v: int(min(255, v * 0.77 + 3)))
    b = b.point(lambda v: int(min(255, v * 0.80 + 5)))
    grey_rgb = Image.merge('RGB', (r, g, b))
    grey_rgb.save(os.path.join(OUT, 'brick_xian_grey.jpg'), quality=90)
    dr, dg, db = ImageEnhance.Brightness(grey_rgb).enhance(0.66).split()
    Image.merge('RGB', (dr, dg, db)).save(os.path.join(OUT, 'brick_xian_dark.jpg'), quality=90)
    # Big Wild Goose Pagoda: warm weathered grey-tan brick with strong course contrast
    grey2 = ImageEnhance.Color(src).enhance(0.62)
    r, g, b = grey2.split()
    r = r.point(lambda v: int(min(255, v * 1.02 + 6)))
    g = g.point(lambda v: int(min(255, v * 0.95 + 3)))
    b = b.point(lambda v: int(min(255, v * 0.80)))
    Image.merge('RGB', (r, g, b)).save(os.path.join(OUT, 'brick_pagoda.jpg'), quality=90)
    # red glazed timber (for doors / columns) from dark_wood scan: warm cinnabar red
    w = Image.open(os.path.join(PH, 'dark_wood_diff.jpg')).convert('RGB')
    w = ImageEnhance.Brightness(w).enhance(1.5); w = ImageEnhance.Color(w).enhance(1.55)
    r, g, b = w.split()
    r = r.point(lambda v: int(min(255, v * 1.38))); g = g.point(lambda v: int(v * 0.62)); b = b.point(lambda v: int(v * 0.52))
    Image.merge('RGB', (r, g, b)).save(os.path.join(OUT, 'wood_red_lacquer.jpg'), quality=90)
    # rammed earth (yellow-brown loess) for terracotta pits
    m = Image.open(os.path.join(PH, 'brown_mud_dry_diff.jpg')).convert('RGB')
    m = ImageEnhance.Brightness(m).enhance(1.30); m = ImageEnhance.Color(m).enhance(0.72)
    r, g, b = m.split()
    r = r.point(lambda v: int(min(255, v * 1.02 + 8))); g = g.point(lambda v: int(min(255, v * 1.00 + 6))); b = b.point(lambda v: int(v * 0.90 + 2))
    Image.merge('RGB', (r, g, b)).save(os.path.join(OUT, 'loess_rammed_earth.jpg'), quality=90)
    # roof tiles: deepen to Xi'an dark green-grey glazed tile
    t = Image.open(os.path.join(PH, 'roof_tiles_14_diff.jpg')).convert('RGB')
    t = ImageEnhance.Color(t).enhance(0.55); t = ImageEnhance.Brightness(t).enhance(0.72)
    r, g, b = t.split()
    r = r.point(lambda v: int(v * 0.82)); g = g.point(lambda v: int(min(255, v * 1.02 + 3))); b = b.point(lambda v: int(min(255, v * 0.96 + 2)))
    Image.merge('RGB', (r, g, b)).save(os.path.join(OUT, 'roof_tiles_xian.jpg'), quality=90)
    print('bricks done')


# ---------------- 2. recolour helpers ----------------
def rgb_to_hsv_arr(im):
    import numpy as np
    a = np.asarray(im).astype('float32') / 255.0
    mx = a.max(axis=2); mn = a.min(axis=2); d = mx - mn
    h = np.zeros_like(mx); s = np.where(mx > 0, d / np.maximum(mx, 1e-6), 0.0); v = mx
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = d > 1e-6
    hr = np.where(m, ((g - b) / np.maximum(d, 1e-6)) % 6, 0) / 6.0
    hg = np.where(m, ((b - r) / np.maximum(d, 1e-6)) + 2, 0) / 6.0
    hb = np.where(m, ((r - g) / np.maximum(d, 1e-6)) + 4, 0) / 6.0
    h = np.where(mx == r, hr, np.where(mx == g, hg, hb)); h = np.mod(h, 1.0)
    return h, s, v


def hsv_to_rgb_arr(h, s, v):
    import numpy as np
    i = np.floor(h * 6.0).astype('int32'); f = h * 6.0 - i; p = v * (1 - s); q = v * (1 - f * s); t = v * (1 - (1 - f) * s)
    i = i % 6
    r = np.choose(i, [v, q, p, p, t, v]); g = np.choose(i, [t, v, v, q, p, p]); b = np.choose(i, [p, p, t, v, v, q])
    return Image.fromarray((np.clip(np.stack([r, g, b], axis=2), 0, 1) * 255).astype('uint8'), 'RGB')


def recolor_palace(im):
    """Ming palace hall -> Xi'an prefecture style: dark grey-green glazed roofs, grey-white stone base, cinnabar timber kept."""
    import numpy as np
    h, s, v = rgb_to_hsv_arr(im)
    # yellow/gold roof  (h 0.075..0.175, s>0.38) -> deep grey-green glazed tile
    roof = (h > 0.07) & (h < 0.185) & (s > 0.36) & (v > 0.28)
    h[roof] = 0.375 + (h[roof] - 0.11) * 0.5
    s[roof] = np.clip(s[roof] * 0.46, 0.16, 0.40)
    v[roof] = np.clip(v[roof] * 0.40 + 0.015, 0.0, 0.62)
    # marble white (low sat, high value) -> weathered grey stone
    white = (s < 0.16) & (v > 0.72) & (~roof)
    s[white] = np.clip(s[white] + 0.035, 0, 0.2); v[white] = v[white] * 0.84
    # green painted beams: slightly deeper / muted (keep colour)
    green = (h > 0.25) & (h < 0.48) & (s > 0.25) & (~roof)
    s[green] = s[green] * 0.85; v[green] = v[green] * 0.82
    # red walls: deeper cinnabar
    red = ((h < 0.035) | (h > 0.955)) & (s > 0.45)
    v[red] = v[red] * 0.88
    return hsv_to_rgb_arr(h, s, v)


def recolor_clay(im):
    """painted warrior -> fired terracotta clay: desaturate, warm grey-brown, moderate contrast."""
    import numpy as np
    a = np.asarray(im).astype('float32') / 255.0
    lum = a[..., 0] * 0.30 + a[..., 1] * 0.59 + a[..., 2] * 0.11
    lum = np.clip((lum - 0.5) * 0.85 + 0.52, 0.06, 0.96)
    h, s, v = rgb_to_hsv_arr(im)
    h[:] = 0.068 + (h - 0.5) * 0.06          # warm ochre hue with tiny variation
    s[:] = 0.26 + (s - 0.4) * 0.18           # clay, slightly varied by original saturation
    v = np.clip(lum * 1.02 + 0.02, 0.06, 0.95)
    return hsv_to_rgb_arr(h, np.clip(s, 0.12, 0.42), v)


def recolor_paifang(im):
    """paifang archway: red columns + green/orange roofs -> cinnabar + dark grey-green tiles, stone grey."""
    import numpy as np
    h, s, v = rgb_to_hsv_arr(im)
    roof = (h > 0.025) & (h < 0.16) & (s > 0.42) & (v > 0.25)   # orange/red-orange roofs
    h[roof] = 0.36; s[roof] = np.clip(s[roof] * 0.35, 0.12, 0.34); v[roof] = v[roof] * 0.42
    green = (h > 0.2) & (h < 0.48) & (s > 0.3)
    s[green] = s[green] * 0.72; v[green] = v[green] * 0.74
    white = (s < 0.18) & (v > 0.7) & (~roof)
    v[white] = v[white] * 0.84
    return hsv_to_rgb_arr(h, s, v)


def recolor_glb(src, dst, fn, only_diffuse=True):
    global path_out
    j, binc = read_glb_py(os.path.join(MINT, src))
    path_out = os.path.join(OUT, dst)
    rewrite_glb_images(j, binc, fn)
    print('recoloured', dst, os.path.getsize(path_out))


# ---------------- 3. text textures ----------------
def vtext(draw, x, y, text, fnt, fill, spacing=1.08, stroke=0, stroke_fill=None):
    cy = y
    for ch in text:
        bb = draw.textbbox((0, 0), ch, font=fnt, stroke_width=stroke)
        w = bb[2] - bb[0]; h = bb[3] - bb[1]
        draw.text((x - w / 2 - bb[0], cy - bb[1]), ch, font=fnt, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
        cy += int(h * spacing)


def stone_bg(w, h, seed=3):
    import numpy as np
    rng = np.random.default_rng(seed)
    base = np.zeros((h, w, 3), 'float32')
    n = rng.normal(0, 1, (h // 4, w // 4, 1)).astype('float32')
    n = np.asarray(Image.fromarray(((n[..., 0] * 0.5 + 0.5) * 255).clip(0, 255).astype('uint8')).resize((w, h), Image.BICUBIC)).astype('float32') / 255.0
    n2 = rng.normal(0, 1, (h // 16, w // 16, 1)).astype('float32')
    n2 = np.asarray(Image.fromarray(((n2[..., 0] * 0.5 + 0.5) * 255).clip(0, 255).astype('uint8')).resize((w, h), Image.BICUBIC)).astype('float32') / 255.0
    tone = 0.50 + (n - 0.5) * 0.16 + (n2 - 0.5) * 0.24
    base[..., 0] = tone * 0.96; base[..., 1] = tone * 0.93; base[..., 2] = tone * 0.88
    return Image.fromarray((base.clip(0, 1) * 255).astype('uint8'), 'RGB')


def make_plaque(text, fn, w=1024, h=384, bg=(14, 34, 66), fg=(238, 196, 88), border=(196, 150, 52), fsize=260):
    im = Image.new('RGB', (w, h), bg)
    d = ImageDraw.Draw(im)
    # subtle wood/board streaks
    import numpy as np
    rng = np.random.default_rng(7); a = np.asarray(im).astype('float32')
    streak = (rng.normal(0, 1, (h, 1, 1)) * 5 + rng.normal(0, 1, (h // 8 + 1, w // 8 + 1, 1)).repeat(8, 0).repeat(8, 1)[:h, :w] * 6)
    a = np.clip(a + streak, 0, 255); im = Image.fromarray(a.astype('uint8'), 'RGB'); d = ImageDraw.Draw(im)
    for k, col, wid in [(0, border, 14), (22, (90, 62, 24), 5)]:
        d.rectangle([k, k, w - 1 - k, h - 1 - k], outline=col, width=wid)
    fnt = font(FONT_KAI, fsize)
    n = len(text); spacing = min(fsize * 1.08, (w - 150) / max(n, 1))
    total = spacing * n
    x0 = w / 2 - total / 2 + spacing / 2
    for i, ch in enumerate(text):
        bb = d.textbbox((0, 0), ch, font=fnt)
        cw = bb[2] - bb[0]; chh = bb[3] - bb[1]
        d.text((x0 + i * spacing - cw / 2 - bb[0], (h - chh) / 2 - bb[1] - 4), ch, font=fnt, fill=fg, stroke_width=4, stroke_fill=(70, 45, 10))
    im.save(fn, quality=92)


def make_stele(text, fn, w=512, h=1024, seed=5):
    """Carved stone stele face: vertical calligraphy engraved in dark red-brown/gold on weathered stone."""
    im = stone_bg(w, h, seed)
    d = ImageDraw.Draw(im)
    d.rectangle([18, 18, w - 19, h - 19], outline=(92, 78, 62), width=7)
    d.rectangle([32, 32, w - 33, h - 33], outline=(128, 110, 86), width=3)
    fnt = font(FONT_KAI, 150 if len(text) <= 4 else 126)
    n = len(text); sp = min(fnt.size * 1.16, (h - 190) / max(n, 1))
    cy = h / 2 - sp * n / 2
    for ch in text:
        bb = d.textbbox((0, 0), ch, font=fnt)
        cw = bb[2] - bb[0]; chh = bb[3] - bb[1]
        # shadow / chisel highlight then engraved dark-red fill
        d.text((w / 2 - cw / 2 - bb[0] + 4, cy - bb[1] + 4), ch, font=fnt, fill=(214, 198, 168))
        d.text((w / 2 - cw / 2 - bb[0], cy - bb[1]), ch, font=fnt, fill=(112, 34, 24), stroke_width=2, stroke_fill=(70, 22, 16))
        cy += sp
    im.save(fn, quality=92)


if __name__ == '__main__':
    prep_bricks()
    recolor_glb('chinese-palace-hall.glb', 'palace_hall_xian.glb', recolor_palace)
    recolor_glb('ancient-chinese-warrior.glb', 'ancient_warrior_clay.glb', recolor_clay)
    recolor_glb('terracotta-warrior-statue.glb', 'terracotta_clay.glb', recolor_clay)
    recolor_glb('chinese-paifang-archway.glb', 'paifang_xian.glb', recolor_paifang)
    make_plaque('永宁门', os.path.join(OUT, 'plaque_yongningmen.jpg'))
    make_plaque('大雁塔', os.path.join(OUT, 'plaque_dayanta.jpg'), bg=(18, 30, 42), fg=(236, 202, 104), fsize=290)
    make_plaque('钟楼', os.path.join(OUT, 'plaque_zhonglou.jpg'), bg=(12, 40, 80), fg=(244, 204, 96), fsize=300)
    make_plaque('鼓楼', os.path.join(OUT, 'plaque_gulou.jpg'), bg=(12, 40, 80), fg=(244, 204, 96), fsize=300)
    make_plaque('回民街', os.path.join(OUT, 'plaque_huiminjie.jpg'), bg=(120, 18, 14), fg=(250, 214, 92), fsize=270)
    make_plaque('秦始皇帝陵博物院', os.path.join(OUT, 'plaque_museum.jpg'), bg=(30, 26, 22), fg=(222, 190, 110), border=(150, 120, 60), fsize=120, w=1024, h=256)
    make_stele('大雁塔', os.path.join(OUT, 'stele_dayanta.jpg'))
    make_stele('大唐慈恩寺', os.path.join(OUT, 'stele_ciensi.jpg'))
    make_stele('秦始皇帝陵博物院', os.path.join(OUT, 'stele_museum.jpg'), w=420, h=1200)
    print('TEX PREP DONE')
