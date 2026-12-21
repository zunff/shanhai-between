# -*- coding: utf-8 -*-
# landmark-xian: compose "reference photo vs replica preview" comparison cards for docs/landmark_refs/xian/<slug>_compare.png
# Run: python tools/blender/landmarks/xa_compare.py [slug ...]
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
REF = os.path.join(ROOT, 'docs', 'landmark_refs', 'xian')
PREV = os.path.join(ROOT, 'public', 'models', 'landmarks', 'xian', 'previews')
FONT_T = r'C:\Windows\Fonts\msyhbd.ttc'
FONT_S = r'C:\Windows\Fonts\msyh.ttc'
FONT_K = r'C:\Windows\Fonts\simkai.ttf'

CARDS = {
 'xa_giant_pagoda': dict(ref=('xa_giant_pagoda_ref.jpg', 'xa_giant_pagoda_ref_1.jpg'), preview='xa_giant_pagoda_f34.png',
     title='大雁塔（Giant Wild Goose Pagoda）· 参考图 vs 复刻',
     ref_cap='参考：Wikimedia Commons《Giant Wild Goose Pagoda.jpg》(Alex Kwok) + Trip.com 实拍（详见 SOURCES.md）',
     rep_cap='复刻：7 层方形收分砖塔 65.98 m · 叠涩砖檐 + 券门 + 鎏金塔刹 + 唐灯石碑广场（Blender 预览）'),
 'xa_citywall': dict(ref=('xa_citywall_ref_aerial.jpg', 'xa_citywall_ref_night.jpg', 'xa_citywall_ref_night2.jpg'), preview='xa_citywall_f34.png',
     title='西安城墙 · 永宁门（Xi\'an City Wall / Yongning Gate）· 参考图 vs 复刻',
     ref_cap='参考：Klook 永宁门航拍（瓮城/护城河）+ Pexels 夜拍永宁门城楼/砖券洞实拍',
     rep_cap='复刻：灰砖城墙 300 m + 永宁门重檐城楼/瓮城箭楼 + 穿行券洞 + 护城河（扫描件拼装预览）'),
 'xa_bell_drum_tower': dict(ref=('xa_bell_drum_tower_ref.jpg', 'xa_bell_drum_tower_ref_night.jpg'), preview='xa_bell_drum_tower_f34.png',
     title='西安钟楼 · 鼓楼（Bell & Drum Tower）· 参考图 vs 复刻',
     ref_cap='参考：intoTravelChina 钟楼日景 + Odynovo 钟楼夜景',
     rep_cap='复刻：35 m 灰砖台基四面券洞 + 重檐楼阁（灰绿琉璃瓦/红柱/金宝顶）+ 环岛（Blender 预览）'),
 'xa_muslim_street': dict(ref=('xa_muslim_street_ref_night_market.jpg', 'xa_muslim_street_ref.jpg'), preview='xa_muslim_street_f34.png',
     title='回民街 · 钟鼓楼夜市（Muslim Quarter Night Market）· 参考图 vs 复刻',
     ref_cap='参考：TripAdvisor 旅行者夜市实拍 + Alamy 摊位预览（仅构图/灯光参考）',
     rep_cap='复刻：110 m 青石板街 + 扫描 S1–S3 铺面 + 中文店招图集 + 红灯笼/灯串 + 小吃摊（Blender 夜景）'),
 'xa_terracotta': dict(ref=('xa_terracotta_ref.jpg', 'xa_terracotta_ref_1.jpg'), preview='xa_terracotta_f34.png',
     title='兵马俑 · 秦始皇帝陵博物院（Terracotta Army, Lintong）· 参考图 vs 复刻',
     ref_cap='参考：Wikimedia Commons《51714-Terracota-Army.jpg》一号坑 + National Geographic 陶俑面部特写',
     rep_cap='复刻：大跨度钢木桁架展厅 + 夯土坑道隔梁 + 陶俑军阵 + 入口石碑（Blender 预览）'),
}


def fit_cover(im, w, h, focus=(0.5, 0.5)):
    return ImageOps.fit(im.convert('RGB'), (w, h), Image.LANCZOS, centering=focus)


def build(slug):
    c = CARDS[slug]
    W, H = 1800, 1010
    HEAD = 92; CAP = 78; PAD = 26; GAP = 22
    img_w = (W - PAD * 2 - GAP) // 2; img_h = H - HEAD - CAP - 26
    card = Image.new('RGB', (W, H), (16, 18, 22)); d = ImageDraw.Draw(card)
    # header
    d.rectangle([0, 0, W, HEAD], fill=(22, 26, 34))
    d.rectangle([0, HEAD - 4, W, HEAD], fill=(196, 152, 70))
    tag_txt = '地标复刻对照 · 西安'; ftag = ImageFont.truetype(FONT_S, 22)
    tag_w = d.textlength(tag_txt, font=ftag)
    avail = W - PAD * 2 - tag_w - 36
    fs_title = 46
    while fs_title > 26:
        ft = ImageFont.truetype(FONT_K, fs_title)
        if d.textlength(c['title'], font=ft) <= avail: break
        fs_title -= 2
    d.text((PAD + 4, (HEAD - fs_title) // 2 - 6), c['title'], font=ft, fill=(244, 226, 186))
    d.text((W - PAD - tag_w, 36), tag_txt, font=ftag, fill=(160, 168, 180))
    # left reference: two refs stacked (hero) or single
    refs = [Image.open(os.path.join(REF, f)).convert('RGB') for f in c['ref']]
    if len(refs) == 1:
        left = fit_cover(refs[0], img_w, img_h)
    else:
        top_h = int(img_h * 0.56); bot_h = img_h - top_h - 8
        left = Image.new('RGB', (img_w, img_h), (16, 18, 22))
        left.paste(fit_cover(refs[0], img_w, top_h, (0.5, 0.45)), (0, 0))
        if len(refs) == 3:
            w3 = (img_w - 8) // 2
            left.paste(fit_cover(refs[1], w3, bot_h), (0, top_h + 8)); left.paste(fit_cover(refs[2], img_w - w3 - 8, bot_h), (w3 + 8, top_h + 8))
        else:
            left.paste(fit_cover(refs[1], img_w, bot_h, (0.5, 0.45)), (0, top_h + 8))
    x0 = PAD; y0 = HEAD + 18
    card.paste(left, (x0, y0))
    # right replica
    rep = Image.open(os.path.join(PREV, c['preview'])).convert('RGB')
    right = fit_cover(rep, img_w, img_h, (0.5, 0.5))
    x1 = PAD + img_w + GAP
    card.paste(right, (x1, y0))
    # frames
    d.rectangle([x0 - 2, y0 - 2, x0 + img_w + 1, y0 + img_h + 1], outline=(196, 152, 70), width=2)
    d.rectangle([x1 - 2, y0 - 2, x1 + img_w + 1, y0 + img_h + 1], outline=(196, 152, 70), width=2)
    # corner tags
    fg = ImageFont.truetype(FONT_S, 22)
    for xx, tag, col in ((x0, '参考图 · REFERENCE', (30, 30, 34)), (x1, '复刻预览 · REPLICA (Blender)', (30, 30, 34))):
        tw = d.textlength(tag, font=fg); d.rectangle([xx + 10, y0 + 10, xx + 10 + tw + 20, y0 + 44], fill=col); d.text((xx + 20, y0 + 14), tag, font=fg, fill=(244, 226, 186))
    # captions
    def fitfont(txt, maxw, start=20):
        fs = start
        while fs > 12:
            f = ImageFont.truetype(FONT_S, fs)
            if d.textlength(txt, font=f) <= maxw: return f
            fs -= 1
        return ImageFont.truetype(FONT_S, fs)
    fL = fitfont(c['ref_cap'], img_w - 6); fR = fitfont(c['rep_cap'], img_w - 6)
    d.text((PAD, y0 + img_h + 12), c['ref_cap'], font=fL, fill=(196, 202, 212))
    d.text((x1, y0 + img_h + 12), c['rep_cap'], font=fR, fill=(215, 205, 182))
    d.text((PAD, H - 26), '仅作原型内部对照；参考照片版权归原作者/图库所有（详见 docs/landmark_refs/xian/SOURCES.md）。', font=ImageFont.truetype(FONT_S, 15), fill=(120, 126, 138))
    out = os.path.join(REF, slug + '_compare.png')
    card.save(out)
    print('COMPARE', out, card.size)


if __name__ == '__main__':
    slugs = sys.argv[1:] or list(CARDS)
    for s in slugs:
        if not os.path.exists(os.path.join(PREV, CARDS[s]['preview'])):
            print('SKIP (no preview yet)', s); continue
        build(s)
