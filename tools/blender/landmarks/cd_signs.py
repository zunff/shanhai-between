# -*- coding: utf-8 -*-
"""Signboard / plaque / neon sign atlas generator for Chengdu landmarks (PIL, run with workspace python).
Outputs PNGs to artifacts/m4_pool/signs/<key>.png (embedded later into GLB by cd_*.py via cd_common.sign_mat).
Run:  python tools/blender/landmarks/cd_signs.py
"""
import os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
OUT = os.path.join(ROOT, 'artifacts', 'm4_pool', 'signs')
os.makedirs(OUT, exist_ok=True)
FONTS = {
    'kai': r'C:\Windows\Fonts\simkai.ttf',
    'hei': r'C:\Windows\Fonts\simhei.ttf',
    'yahei': r'C:\Windows\Fonts\msyhbd.ttc',
    'song': r'C:\Windows\Fonts\simsun.ttc',
    'deng': r'C:\Windows\Fonts\Deng.ttf',
}
GOLD = (242, 198, 108)
GOLD_HI = (255, 232, 160)
RED = (178, 28, 20)
RED_BRIGHT = (255, 70, 48)
CYAN = (80, 225, 255)
MAGENTA = (255, 80, 190)
WHITE = (248, 244, 232)

# key: (text, style, font, aspect_group, sub)
SPECS = {
    # ---- Kuanzhai ----
    'kz_kuan': ('宽巷子', 'wood', 'kai', 3),
    'kz_zhai': ('窄巷子', 'wood', 'kai', 3),
    'kz_jing': ('井巷子', 'wood', 'kai', 3),
    'kz_kailu': ('恺庐', 'black', 'kai', 2),
    'kz_kuanzhai': ('宽窄巷子', 'black', 'kai', 3),
    'kz_tea': ('盖碗茶', 'wood', 'kai', 3),
    'kz_ear': ('掏耳朵', 'wood_red', 'kai', 3),
    'kz_jiaozi': ('钟水饺', 'wood_red', 'kai', 3),
    'kz_tangyuan': ('赖汤圆', 'wood', 'kai', 3),
    'kz_huoguo': ('老成都火锅', 'wood_red', 'kai', 4),
    'kz_chaguan': ('少城茶馆', 'wood', 'kai', 4),
    'kz_xiaochi': ('成都小吃', 'wood_red', 'kai', 3),
    'kz_sandapao': ('三大炮', 'wood', 'kai', 3),
    'kz_dandan': ('担担面', 'wood', 'kai', 3),
    'kz_chuanchuan': ('串串香', 'wood_red', 'kai', 3),
    'kz_shaocheng': ('少城', 'black', 'kai', 2),
    'kz_longchaoshou': ('龙抄手', 'wood_red', 'kai', 3),
    # ---- Panda ----
    'pd_stele': ('成都大熊猫繁育研究基地', 'stone', 'kai', 4),
    'pd_base': ('熊猫基地', 'wood', 'kai', 3),
    'pd_villa': ('大熊猫别墅', 'wood', 'kai', 4),
    'pd_red': ('小熊猫馆', 'wood', 'kai', 3),
    'pd_center': ('游客中心', 'wood', 'kai', 3),
    'pd_guide': ('导览图', 'stone', 'hei', 2),
    'pd_in': ('入口', 'red', 'kai', 2),
    'pd_out': ('出口', 'red', 'kai', 2),
    'pd_bamboo': ('竹韵', 'black', 'kai', 2),
    'pd_tower': ('熊猫塔', 'wood', 'kai', 3),
    # ---- Anlan bridge ----
    'an_bridge': ('安顺廊桥', 'black', 'kai', 3),
    'an_bridge2': ('安顺桥', 'black', 'kai', 2),
    'an_jiuyan': ('九眼桥', 'wood', 'kai', 3),
    'an_hejiang': ('合江亭', 'wood', 'kai', 3),
    'an_bar': ('锦江酒吧街', 'neon', 'yahei', 4, 'JINJIANG BAR STREET'),
    'an_tea': ('江畔茶舍', 'wood', 'kai', 3),
    'an_wine': ('九眼桥酒馆', 'wood_red', 'kai', 4),
    'an_cruise': ('夜游锦江', 'neon', 'yahei', 3, 'NIGHT CRUISE'),
    'an_lantern': ('廊桥夜月', 'black', 'kai', 3),
    # ---- Jinli ----
    'jl_jinli': ('锦里', 'black', 'kai', 2),
    'jl_wuhou': ('武侯祠', 'black', 'kai', 3),
    'jl_xishu': ('西蜀第一街', 'black', 'kai', 4),
    'jl_hanzhao': ('汉昭烈庙', 'black', 'kai', 3),
    'jl_sanguo': ('三国圣地', 'wood', 'kai', 3),
    'jl_zhangfei': ('张飞牛肉', 'wood_red', 'kai', 3),
    'jl_bobo': ('钵钵鸡', 'wood', 'kai', 3),
    'jl_liangfen': ('伤心凉粉', 'wood_red', 'kai', 3),
    'jl_sandapao': ('三大炮', 'wood', 'kai', 3),
    'jl_tangyou': ('糖油果子', 'wood_red', 'kai', 3),
    'jl_chaguan': ('锦里茶馆', 'wood', 'kai', 3),
    'jl_xitai': ('古戏台', 'black', 'kai', 3),
    'jl_fushou': ('福寿巷', 'wood', 'kai', 3),
    # ---- Chunxi ----
    'cx_chunxi': ('春熙路', 'neon_gold', 'yahei', 3, 'CHUNXI ROAD'),
    'cx_taikoo': ('太古里', 'black', 'kai', 3, 'TAIKOO LI'),
    'cx_ifs': ('IFS', 'neon', 'yahei', 2, '国际金融中心'),
    'cx_panda': ('I AM HERE', 'neon', 'yahei', 3, '爬墙熊猫'),
    'cx_3d': ('裸眼3D', 'neon', 'yahei', 2, 'CHENGDU 3D SCREEN'),
    'cx_mall': ('春熙商圈', 'neon_gold', 'yahei', 3, 'SHOPPING DISTRICT'),
    'cx_china': ('中国成都', 'neon', 'yahei', 3, 'CHENGDU CHINA'),
    'cx_longchaoshou': ('龙抄手', 'neon_gold', 'kai', 3),
    'cx_hotpot': ('蜀大侠火锅', 'neon', 'kai', 4),
    'cx_coffee': ('熊猫咖啡', 'neon_gold', 'yahei', 3, 'PANDA COFFEE'),
    # ---- Tianfu ----
    'tf_plaza': ('天府广场', 'stone', 'kai', 4),
    'tf_sunbird': ('太阳神鸟', 'black', 'kai', 4),
    'tf_chengdu': ('成都', 'red', 'kai', 2),
    'tf_towers': ('天府国际金融中心', 'neon_gold', 'yahei', 4, 'TIANFU TWIN TOWERS'),
    'tf_metro': ('地铁', 'white', 'yahei', 2, 'METRO  天府广场站'),
    'tf_dadao': ('天府大道', 'white', 'hei', 3),
    'tf_science': ('四川科技馆', 'black', 'kai', 4),
    'tf_art': ('锦城艺术宫', 'black', 'kai', 4),
    'tf_exit': ('出口', 'white', 'yahei', 2, 'EXIT'),
    # ---- Dufu ----
    'df_caotang': ('杜甫草堂', 'black', 'kai', 4),
    'df_maowu': ('茅屋故居', 'wood', 'kai', 4),
    'df_shaoling': ('少陵草堂', 'black', 'kai', 4),
    'df_huajing': ('花径', 'black', 'kai', 2),
    'df_huanhua': ('浣花溪', 'wood', 'kai', 3),
    'df_chaimen': ('柴门', 'wood', 'kai', 2),
    'df_shishi': ('诗史堂', 'black', 'kai', 3),
    'df_gongbu': ('工部祠', 'black', 'kai', 3),
    'df_daya': ('大雅堂', 'black', 'kai', 3),
    'df_ting': ('喜雨亭', 'wood', 'kai', 3),
    # ---- Global Center ----
    'gc_global': ('环球中心', 'neon_gold', 'yahei', 4, 'GLOBAL CENTER'),
    'gc_new': ('新世纪环球中心', 'black', 'kai', 4),
    'gc_global_en': ('GLOBAL CENTER', 'neon_gold', 'yahei', 4),
    'gc_mall': ('购物中心', 'neon', 'yahei', 4, 'SHOPPING MALL'),
    'gc_water': ('天堂岛海洋乐园', 'neon', 'yahei', 4, 'PARADISE ISLAND'),
    'gc_in': ('入口', 'neon_gold', 'yahei', 2, 'ENTRANCE'),
    'gc_park': ('P', 'white', 'yahei', 2, '停车场'),
}


def font(name, size):
    return ImageFont.truetype(FONTS[name], size)


def text_size(draw, txt, f, spacing=0):
    if spacing:
        ws = [draw.textbbox((0, 0), ch, font=f) for ch in txt]
        w = sum(b[2] - b[0] for b in ws) + spacing * (len(txt) - 1)
        h = max(b[3] - b[1] for b in ws)
        return w, h
    b = draw.textbbox((0, 0), txt, font=f)
    return b[2] - b[0], b[3] - b[1]


def fit_size(draw, txt, fnt, base, sratio, maxw, minsize=16):
    fs = int(base)
    while fs > minsize:
        f = font(fnt, fs)
        w, _ = text_size(draw, txt, f, int(fs * sratio))
        if w <= maxw:
            break
        fs = int(fs * 0.92)
    return fs, int(fs * sratio)


def draw_text_spaced(img, txt, cx, cy, f, fill, spacing=0, glow=None, glow_r=10, glow_gain=1.0):
    W, H = img.size
    layer = Image.new('RGB', img.size, (0, 0, 0))
    d = ImageDraw.Draw(layer)
    if spacing:
        ws = [d.textbbox((0, 0), ch, font=f) for ch in txt]
        total = sum(b[2] - b[0] for b in ws) + spacing * (len(txt) - 1)
        x = cx - total / 2.0
        for ch, b in zip(txt, ws):
            d.text((x - b[0], cy - (b[1] + b[3]) / 2.0), ch, font=f, fill=fill)
            x += (b[2] - b[0]) + spacing
    else:
        b = d.textbbox((0, 0), txt, font=f)
        d.text((cx - (b[0] + b[2]) / 2.0, cy - (b[1] + b[3]) / 2.0), txt, font=f, fill=fill)
    out = img.convert('RGB')
    if glow is not None:
        g = layer.filter(ImageFilter.GaussianBlur(glow_r))
        if glow_gain != 1.0:
            g = Image.eval(g, lambda v: min(255, int(v * glow_gain)))
        out = ImageChops.add(out, g)
    out = ImageChops.add(out, layer)
    return out


def base_bg(W, H, style, rng):
    im = Image.new('RGB', (W, H), (10, 10, 12))
    px = im.load()
    if style in ('wood', 'wood_red', 'black'):
        if style == 'wood':
            c0, c1, c2 = (34, 17, 8), (78, 42, 18), (120, 72, 34)
        elif style == 'wood_red':
            c0, c1, c2 = (66, 14, 8), (128, 30, 16), (168, 52, 24)
        else:
            c0, c1, c2 = (10, 9, 9), (30, 25, 22), (54, 44, 36)
        sub = Image.new('RGB', (W, H))
        sp = sub.load()
        for y in range(H):
            t = y / (H - 1)
            for x in range(W):
                n = rng.random() * 0.10 - 0.05
                k = 0.5 + 0.5 * math.sin((y * 0.8 + math.sin(x * 0.012 + y * 0.05) * 6.0))
                r = c0[0] + (c1[0] - c0[0]) * t + (c2[0] - c0[0]) * 0.18 * k
                g = c0[1] + (c1[1] - c0[1]) * t + (c2[1] - c0[1]) * 0.18 * k
                b = c0[2] + (c1[2] - c0[2]) * t + (c2[2] - c0[2]) * 0.18 * k
                sp[x, y] = (max(0, min(255, int(r * (1 + n)))), max(0, min(255, int(g * (1 + n)))), max(0, min(255, int(b * (1 + n)))))
        if style in ('black', 'wood_red', 'wood'):
            im = sub
    elif style == 'stone':
        sp = im.load()
        for y in range(H):
            for x in range(W):
                v = 118 + int(rng.random() * 34) + int(10 * math.sin(x * 0.02) * math.sin(y * 0.03))
                sp[x, y] = (v, v, int(v * 0.94))
        # darker border frame
    elif style == 'red':
        sp = im.load()
        for y in range(H):
            t = y / (H - 1)
            for x in range(W):
                n = int(rng.random() * 14) - 7
                sp[x, y] = (max(0, min(255, int(170 - 40 * t + n))), max(0, min(255, int(34 - 8 * t + n))), max(0, min(255, int(26 + n))))
    elif style in ('neon', 'neon_gold'):
        sp = im.load()
        for y in range(H):
            for x in range(W):
                v = int(8 + 10 * y / H + rng.random() * 4)
                sp[x, y] = (v, v + 2, v + 8)
    elif style == 'white':
        sp = im.load()
        for y in range(H):
            for x in range(W):
                n = int(rng.random() * 10) - 5
                sp[x, y] = (max(0, min(255, 236 + n)), max(0, min(255, 232 + n)), max(0, min(255, 220 + n)))
    return im


def make(key, text, style, fnt, group, sub=None):
    W, H = {2: (512, 320), 3: (768, 256), 4: (1024, 256)}[group]
    rng = random.Random(sum(ord(c) for c in key))
    im = base_bg(W, H, style, rng)
    d = ImageDraw.Draw(im)
    # border frames
    if style in ('wood', 'wood_red', 'black'):
        for off, col in ((14, (150, 104, 44)), (24, (86, 58, 24))):
            d.rectangle([off, off, W - 1 - off, H - 1 - off], outline=col, width=3 if off == 14 else 2)
        # corner studs
        for cx in (off + 16, W - off - 16) if False else (40, W - 40):
            for cy in (40, H - 40):
                d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(186, 142, 62))
    elif style == 'stone':
        d.rectangle([10, 10, W - 11, H - 11], outline=(60, 60, 58), width=5)
    elif style == 'red':
        d.rectangle([10, 10, W - 11, H - 11], outline=GOLD, width=4)

    # main text
    if style in ('wood', 'wood_red', 'black', 'stone', 'red', 'white'):
        fsize, spacing = fit_size(d, text, fnt, H * (0.62 if group == 2 else 0.60), (0.10 if group == 2 else 0.12), W * 0.82)
        f = font(fnt, fsize)
        color = GOLD_HI if style in ('wood', 'wood_red', 'black') else ((244, 240, 228) if style == 'stone' else GOLD)
        if style == 'white':
            color = (24, 32, 48)
        if style == 'stone':
            # engraved: dark shadow offset + lighter fill
            draw_text_spaced(im, text, W / 2 + 3, H / 2 + 4, f, (30, 30, 28), spacing=spacing)
            draw_text_spaced(im, text, W / 2, H / 2, f, (232, 226, 210), spacing=spacing)
        elif style == 'white':
            draw_text_spaced(im, text, W / 2, H / 2, f, color, spacing=spacing)
        else:
            # soft shadow then fill
            draw_text_spaced(im, text, W / 2 + 4, H / 2 + 5, f, (22, 12, 6), spacing=spacing)
            im = draw_text_spaced(im, text, W / 2, H / 2, f, color, spacing=spacing)
        if sub:
            fs2 = max(16, int(H * 0.15))
            f2 = font('yahei', fs2)
            subcol = (24, 32, 48) if style == 'white' else (GOLD if style != 'red' else (255, 236, 190))
            draw_text_spaced(im, sub, W / 2, H * 0.845, f2, subcol, spacing=4)
    else:
        # neon styles
        neon_cols = {'neon': CYAN, 'neon_gold': (255, 206, 96)}
        col = neon_cols[style]
        fsize, spacing = fit_size(d, text, fnt, H * (0.58 if group == 2 else 0.56), (0.10 if group == 2 else 0.13), W * 0.84)
        f = font(fnt, fsize)
        # glow layers
        layer = Image.new('RGB', (W, H), (0, 0, 0))
        ld = ImageDraw.Draw(layer)
        # draw into temporary using draw_text_spaced on black
        tmp = Image.new('RGB', (W, H), (0, 0, 0))
        tmp = draw_text_spaced(tmp, text, W / 2, H / 2, f, col, spacing=spacing)
        g1 = tmp.filter(ImageFilter.GaussianBlur(22))
        g2 = tmp.filter(ImageFilter.GaussianBlur(6))
        im = ImageChops.add(im, Image.eval(g1, lambda v: int(v * 0.85)))
        im = ImageChops.add(im, Image.eval(g2, lambda v: int(v * 0.8)))
        im = ImageChops.add(im, tmp)
        # hot core: add whitened text
        core = Image.new('RGB', (W, H), (0, 0, 0))
        core = draw_text_spaced(core, text, W / 2, H / 2, f, (255, 250, 235), spacing=spacing)
        im = ImageChops.add(im, Image.eval(core, lambda v: int(v * 0.55)))
        if sub:
            fs2 = max(16, int(H * 0.15))
            f2 = font('yahei', fs2)
            tmp2 = Image.new('RGB', (W, H), (0, 0, 0))
            tmp2 = draw_text_spaced(tmp2, sub, W / 2, H * 0.86, f2, (250, 240, 220), spacing=5)
            g = tmp2.filter(ImageFilter.GaussianBlur(5))
            im = ImageChops.add(im, Image.eval(g, lambda v: int(v * 0.8)))
            im = ImageChops.add(im, tmp2)
        d = ImageDraw.Draw(im)
        d.rectangle([8, 8, W - 9, H - 9], outline=(50, 56, 72), width=2)
    im.save(os.path.join(OUT, key + '.png'), optimize=True)


def main():
    for key, spec in SPECS.items():
        text, style, fnt, group = spec[:4]
        sub = spec[4] if len(spec) > 4 else None
        make(key, text, style, fnt, group, sub)
    print('SIGNS', len(SPECS), '->', OUT)


if __name__ == '__main__':
    main()
