# -*- coding: utf-8 -*-
"""make_sheets.py — 预览联络表（Pillow）：Plan B 三挂车 / 驾驶室内饰对照 / 候选缩略图 / prepared CC-BY。"""
import os, sys, math

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
_LIBS = os.path.join(ROOT, 'artifacts', 'm5_assets', '_pylibs')
if os.path.isdir(_LIBS) and _LIBS not in sys.path:
    sys.path.insert(0, _LIBS)

from PIL import Image, ImageDraw, ImageFont

PREV = os.path.join(ROOT, 'artifacts', 'm5_assets', 'previews')
RES = os.path.join(ROOT, 'artifacts', 'm5_assets', 'research')
FD = r'C:\Windows\Fonts'
F_T = os.path.join(FD, 'msyhbd.ttc')
F_B = os.path.join(FD, 'msyh.ttc')
F_E = os.path.join(FD, 'bahnschrift.ttf')

NAVY = (15, 34, 52)
CREAM = (244, 240, 232)
ORANGE = (240, 106, 40)
TEAL = (13, 92, 96)
GREY = (176, 184, 190)


def font(path, size):
    return ImageFont.truetype(path, size)


def fit(img, w, h):
    im = Image.open(img).convert('RGB')
    r = min(w / im.width, h / im.height)
    nw, nh = int(im.width * r), int(im.height * r)
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    out = Image.new('RGB', (w, h), (28, 30, 32))
    out.paste(im, ((w - nw) // 2, (h - nh) // 2))
    return out


def sheet(out, title, sub, cards, cols, cw, ch, footer=''):
    """cards: list of (image, label, line2)"""
    rows = int(math.ceil(len(cards) / cols))
    pad = 22
    top = 86
    lab = 64
    foot = 38 if footer else 0
    W = pad + cols * (cw + pad)
    H = top + rows * (ch + lab + pad) + foot + 10
    im = Image.new('RGB', (W, H), NAVY)
    d = ImageDraw.Draw(im)
    # header
    d.rectangle((0, 0, W, top - 12), fill=(10, 23, 36))
    d.rectangle((pad, 22, pad + 7, 58), fill=ORANGE)
    d.text((pad + 18, 16), title, font=font(F_T, 30), fill=CREAM)
    d.text((pad + 18, 54), sub, font=font(F_B, 15), fill=GREY)
    y = top
    for i, c in enumerate(cards):
        img, l1, l2 = c
        x = pad + (i % cols) * (cw + pad)
        if i and i % cols == 0:
            y += ch + lab + pad
        try:
            im.paste(fit(img, cw, ch), (x, y))
        except Exception as e:
            d.rectangle((x, y, x + cw, y + ch), outline=(120, 120, 120))
            d.text((x + 10, y + 10), 'missing: ' + os.path.basename(img), font=font(F_B, 15), fill=(220, 120, 100))
        d.text((x + 2, y + ch + 8), l1, font=font(F_T, 19), fill=CREAM)
        d.text((x + 2, y + ch + 34), l2, font=font(F_B, 13), fill=GREY)
    if footer:
        d.text((pad, H - foot - 6), footer, font=font(F_B, 13), fill=GREY)
    im.save(out, quality=92)
    print('sheet ->', out, im.size)


def main():
    # 1) Plan B trailers (with current tractor)
    sheet(os.path.join(PREV, 'sheet_planB_trailers.png'),
          'M5 Plan B · 三类可区分山海挂车（现 tractor + 变体 GLB）',
          '所有挂车：root=牵引销、地面 y=-1.36、前 +Z、WHEEL_trailer_L1..R3 可转；贴图≤1024；3.3–3.9 MiB · 54–64k tris',
          [(os.path.join(PREV, 'box_combo.png'), 'BOX 厢式 · SH-BOX 01', '青绿波浪「厢式快运」· 无冷机 · 60,910 tris · 3.33 MiB'),
           (os.path.join(PREV, 'reefer_combo.png'), 'REEFER 冷藏 · SH-0427', '藏蓝波浪「冷链专线 −18℃」· 冷机/油箱 · 63,744 tris · 3.87 MiB'),
           (os.path.join(PREV, 'flatbed_combo.png'), 'FLATBED 平板 · SH-13F', '深蓝边梁+木地板+栏栅+前挡板 · 54,274 tris · 3.37 MiB')],
          cols=3, cw=760, ch=428,
          footer='来源：项目原创 trailer.glb 派生（tools/blender/m5_truck/build_m5_trailers.py）；木纹 CC0 Poly Haven brown_planks_03 (Rob Tuytel)；字体光栅化自 Windows 系统字体。')

    # 2) cockpit comparison
    sheet(os.path.join(PREV, 'sheet_cab_interior_compare.png'),
          'M5 驾驶室：自建 cab_interior vs Scania 内饰（只读渲染）',
          'A 自建设计眼位 (58,172,276)cm 最佳；B 当前 WIP 眼位 (40,150,290)cm 偏高偏后；Scania 内饰仅低模白塑料方向盘+黑仪表 → 不能做第一人称',
          [(os.path.join(PREV, 'cabcheck_A_authored.png'), 'A · 自建 cab_interior @ 设计眼位 (58,172,276)', '215,796 tris · 36 模块 · 数字仪表/中控屏/Console/氛围灯 · 推荐默认'),
           (os.path.join(PREV, 'cabcheck_B_m5wip.png'), 'B · 自建 cab_interior @ 当前 WIP 眼位 (40,150,290)', '可用但偏高偏后：顶棚/天窗多、方向盘显小、Console 被裁'),
           (os.path.join(PREV, 'prep_scania_interior.png'), 'Scania R440 自带内饰（prepared，只读探测）', '低模方向盘/黑仪表/门板；无发光屏/Console/顶置控制台 → 只当外观，内饰保自建')],
          cols=3, cw=760, ch=475,
          footer='结论：采纳 Option A —— 外观可用 Scania（去标+山海涂装），第一人称继续用自建 cab_interior.glb（第一人称隐藏 TruckExtGroup，不自带内饰穿帮）。')

    # 3) candidates shortlist
    th = os.path.join(RES, 'thumbs')
    sheet(os.path.join(PREV, 'sheet_candidates_sketchfab.png'),
          'M5 车头/挂车候选（Sketchfab · 全部 CC BY 4.0 · API 核实 2026-12-22）',
          '国产优先：未找到「国产平头+完整内饰+贴图齐全」；回落到 Scania/Volvo + 三挂车；CC0 卡车/挂车在检索集中为 0',
          [(os.path.join(th, '61fb8e30.jpg'), 'Scania Truck+Interior · r34maxpro', 'CC BY 4.0 · 204,840 tris · GLB 13.3 MiB · 贴图 2K · 已下 → prepared（外观级）'),
           (os.path.join(th, '5da23008.jpg'), 'VOLVO-FH12 Intercooler · Alien1974555', 'CC BY 4.0 · 1,485,069 tris · GLB 107 MiB · 4K · 未下（过重，不追）'),
           (os.path.join(th, '86b9646f.jpg'), 'shacman x6000 Highpoly · mormphy', 'CC BY 4.0 · 211,667 tris · 7.7 MiB · 零贴图 · 国产 6×4 外观备选（Plan C）'),
           (os.path.join(th, 'f507a422.jpg'), 'Semi Trailer · NoblecatSoft', 'CC BY 4.0 · 184,236 tris · 8.6 MiB · 2K→1K · 冷藏 · 已下 → prepared'),
           (os.path.join(th, '76998b4d.jpg'), 'Flatbed Trailer · Arsen Ismailov', 'CC BY 4.0 · 13,994 tris · 23.6 MiB · 2K→1K · 平板 2 轴 · 已下 → prepared'),
           (os.path.join(th, '575958a5.jpg'), 'Truck Trailer FREE · NLM', 'CC BY 4.0 · 637,301 tris · 33.2 MiB · 2K→1K · 干厢 · 已下 → prepared（减面 89k）')],
          cols=3, cw=560, ch=315,
          footer='下载：GET /v3/models/<uid>/download 未认证返回 401；Sketchfab 页面下载需登录（lead 用 Edge 完成）。来源 URL/作者/许可/署名见 docs/M5_TRUCK_ASSET_PLAN.md §2/§9。')

    # 4) prepared CC-BY (if renders exist)
    c = os.path.join(PREV, 'prep_combo_reefer.png')
    if os.path.isfile(c):
        cards = [(c, 'CC-BY REEFER · NoblecatSoft', 'prepared/trailer_reefer.glb · 184,236 tris · 6.58 MiB · 三轴 · 轮组烘焙（静态）'),
                 (os.path.join(PREV, 'prep_combo_flatbed.png'), 'CC-BY FLATBED · Arsen Ismailov', 'prepared/trailer_flatbed.glb · 13,994 tris · 3.20 MiB · 2 轴木地板 · 无栏栅 · 静态轮'),
                 (os.path.join(PREV, 'prep_combo_box.png'), 'CC-BY BOX · NLM', 'prepared/trailer_box.glb · 89,180 tris（原 637k 减面）· 6.26 MiB · 素灰 · 静态轮')]
        if not os.path.isfile(cards[2][0]):
            cards[2] = (os.path.join(PREV, 'prep_box_fl.png'), 'CC-BY BOX · NLM', 'prepared/trailer_box.glb · 89,180 tris · 6.26 MiB · 素灰 · 静态轮')
        sheet(os.path.join(PREV, 'sheet_prepared_ccby.png'),
              'M5 CC-BY 写实候选（prepared + Scania 外观；与 Scania 鞍座 z=-1.05 / 高 1.356 合体）',
              '全部贴图≤1024、root=牵引销@1.36m、前 +Z、米制；注意：轮子烘焙在网格中（无 WHEEL_ 节点→静态），品牌涂装未换',
              cards, cols=3, cw=760, ch=428,
              footer='CC BY 4.0：r34maxpro / NoblecatSoft / Arsen Ismailov / NLM —— 署名 + 注明改动；商业发行前换标。细节见 prepared/README.md 与计划 §9。')
    # 5) Shacman recommended path (国产车头 + 自建内饰 + Plan B 挂车)
    c = os.path.join(PREV, 'prep_shacman_fl.png')
    if os.path.isfile(c) and os.path.isfile(os.path.join(PREV, 'prep_combo_shacman_box.png')):
        sheet(os.path.join(PREV, 'sheet_shacman_choice.png'),
              'M5 推荐组合 A · 国产陕汽 Shacman X6000 外观 + 自建驾驶室内饰 + Plan B 三挂车',
              'prepared/shacman_tractor.glb：藏蓝山海涂装 · 去原厂 SHACMAN/X6000 字标 · 拆 4 轮（WHEEL_steer_L/R + WHEEL_drive_L/R）· 4×2 · 车底 y=0 · 鞍座 (0,1.36,-1.05) · 6.72 MiB / 207,261 tris / 贴图≤1024',
              [(os.path.join(PREV, 'prep_shacman_fl.png'), 'Shacman X6000 · 山海藏蓝（外观）', '角色 4 款共用；第一人称仍用自建 cab_interior（36 模块/215,796 tris）'),
               (os.path.join(PREV, 'prep_combo_shacman_box.png'), 'Shacman + BOX 厢式（Plan B）', '箱体 60,910 tris · 3.33 MiB · 青绿「BOX EXPRESS」· WHEEL_trailer_L1..R3 可转'),
               (os.path.join(PREV, 'prep_combo_shacman_reefer.png'), 'Shacman + CC-BY REEFER（可选升级）', 'Noblecat 冷藏 184,236 tris · 6.58 MiB · 冷机+NOBLECAT 标 · 静态轮（未拆）'),
               (os.path.join(PREV, 'prep_combo_shacman_flatbed.png'), 'Shacman + CC-BY FLATBED（可选升级）', 'Arsen 平板 13,994 tris · 3.20 MiB · 2 轴无栏栅 · 静态轮（未拆）')],
              cols=2, cw=780, ch=439,
              footer='CC BY 4.0 署名：shacman x6000 Highpoly by mormphy（已改：转轴/缩放/鞍座对齐/拆轮/藏蓝漆/门贴/徽标/删原厂字标）；Plan B 挂车为项目原创派生（木纹 CC0 Poly Haven brown_planks_03, Rob Tuytel）。集成：truck-visual 4 轮表 + TrailerRoot +136cm。')
    print('done')


if __name__ == '__main__':
    main()
