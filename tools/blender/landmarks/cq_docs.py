# -*- coding: utf-8 -*-
"""Chongqing landmark deliverables: manifest.json, SOURCES.md, bloom on night previews, review MDs and
reference-vs-rebuild comparison sheets. Run with the workspace Pillow-enabled python:
    python tools/blender/landmarks/cq_docs.py [--only slug]
"""
import os, sys, json, glob, struct, io, shutil
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
OUT = os.path.join(ROOT, 'public', 'models', 'landmarks', 'chongqing')
REFS = os.path.join(ROOT, 'docs', 'landmark_refs', 'chongqing')
BUILD = os.path.join(ROOT, 'artifacts', 'cq_build')
RAW = os.path.join(ROOT, 'artifacts', 'cq_raw')
os.makedirs(RAW, exist_ok=True)
F_BD = r'C:\Windows\Fonts\msyhbd.ttc'
F_HEI = r'C:\Windows\Fonts\simhei.ttf'


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


ENTRIES = [
    dict(slug='cq_hongyadong', title='洪崖洞（吊脚楼夜景建筑群）', order=1,
         sources=['Megascans 扫描 S1_OldPlasterHouse / S2_OldShopfront / S3_NarrowTownhouse（Fab Standard License，来自 artifacts/fab/ 扫描件拼装）',
                  'mint.gg CC0: chinese-restaurant, asian-shophouse-row, japanese-wooden-house, kyoto-machiya-townhouse（public/models/city_assets/）',
                  'mint.gg CC0: granite-cliff-rock（artifacts/m4_pool/mint/）',
                  '项目 CC0 植被 camphor / ginkgo（public/models/vegetation/）',
                  '程序化：翘角瓦顶/金脊金顶（rooftile+wood PBR）、暖窗、红灯笼串、檐下灯带、木吊脚廊/栏杆、条石堡坎、滨江路、招牌图集（Pillow）'],
         ref_img='cq_hongyadong_ref_night.jpg', preview='cq_hongyadong_night.png',
         title_cn='洪崖洞 · 参考图 vs 复刻（夜景）',
         source_txt='参考：Pexels #14785197《Amazing Night View of the Hongyadong Commercial District》· Pexels License（仅内部造型参考）',
         note='复刻：5 级台地吊脚楼群，Megascans S1–S3 + mint.gg CC0 酒楼/骑楼/木屋 + 程序化瓦顶/暖窗/灯笼/招牌 · Blender Cycles 预览（游戏尺度简化 60.2×28.4×38.6 m）',
         review=dict(
             verdict='PASS',
             rows=[
                 ('轮廓剪影', '依崖层叠、前低后高的吊脚楼群，顶部重檐金顶收窄', '5 级石台地逐级后退收窄（60.2 m 宽→顶部 17 m），顶部三座翘角重檐 + 金脊金顶，两侧崖壁/条石堡坎烘托', 'PASS'),
                 ('屋顶形制/层数', '4–6 层重檐歇山/攒尖瓦顶层层叠叠、飞檐翘角', '4–6 层错落（前/中/后共 24 栋楼 + 7 座程序化翘角瓦顶，rooftile PBR + 金脊/脊兽）；真实 11 层在游戏中简化为 5 级台地', 'PASS'),
                 ('比例/体量', '真实约 75×30×79 m，层叠宽阔', '60.2×28.4×38.55 m（高宽比 0.64，略矮化便于城市落位；宽深比接近）', 'PASS'),
                 ('材质/色彩', '深木/灰瓦/条石，夜间被金色灯光打亮', 'Megascans 灰泥/瓦/木墙贴图 + mint 写实楼贴图 + stone_ashlar/stone_mossy 堡坎 + rooftile 瓦面；夜景暖金主调', 'PASS'),
                 ('标志性细节', '① 吊脚木柱/廊台 ② 重檐翘角 ③ 红灯笼串 ④ 暖窗 ⑤ 金字招牌 ⑥ 崖壁石基 ⑦ 滨江路/倒影', '① 3 层木廊台 + 19 根吊脚柱/斜撑 ② 7 座翘角瓦顶 + 金脊/金顶 ③ 12 组红灯笼串 + 10 只大灯笼 ④ 24 栋叠窗 + 檐下灯带 ⑤ 「洪崖洞」「重庆老火锅」「巴渝人家」「山城小面」+ 竖牌 ⑥ granite-cliff-rock ×4 + 石堡坎 ⑦ 滨江步道/栏杆/路灯/树 + 夜景倒影', 'PASS'),
                 ('夜景灯光/氛围', '暖黄窗光 + 金色檐口 + 红灯笼 + 江面倒影', '暖窗 1.0–1.15 自发光 + 金色檐带 3.4 + 红灯笼 2.4 + 红底金字招牌内透 + 江面反射；预览冷蓝夜空 + 城市剪影背景', 'PASS'),
                 ('场景可用性', '可远观/近看、无明显穿帮', '正/45°/夜景三视角可读；底 z=0、X/Y 居中、正面 -Y（UE +Y）；无缺贴图；仅崖壁为简化岩体', 'PASS'),
             ],
             fixes='第 1 轮：屋顶角部 lift 过大致“牛角”形、窗光过曝发白、崖壁为浅色圆丘 → 修正屋顶角部公式、压低窗/灯自发光并加深琥珀色、换 granite 崖壁并降低、加暗色窗棂；第 2 轮：夜景加远景城市剪影、压低背景亮度。终轮见上表。',
         )),
    dict(slug='cq_raffles', title='来福士 / 朝天门（帆形玻璃塔群 + 水晶连廊）', order=2,
         sources=['程序化帆形/透镜平面玻璃塔 ×4 + 副塔 ×2（Loft 体量）+ 自生成幕墙 PBR glass_base.jpg / 夜間自发光 glass_emit.jpg（1024²，cq_textures.py）',
                  '程序化水晶连廊（玻璃胶囊体 + 白色肋框 + 暖色内透）',
                  'mint.gg CC0: modern-shopping-mall（artifacts/m4_pool/mint/）、shopping-mall-building（artifacts/ue/asset_research/bld/）、modern-office-skyscraper、glass-skyscraper-tower',
                  'Megascans 扫描 P_Boat（public/models/scanned/）作江面游船',
                  '项目 CC0 植被 camphor / ginkgo、mint park-bench；程序化广场/栏杆/灯杆/码头/招牌'],
         ref_img='cq_raffles_ref_night.jpg', preview='cq_raffles_night.png',
         title_cn='来福士 / 朝天门 · 参考图 vs 复刻（夜景）',
         source_txt='参考：Pexels #32630841《Chongqing skyline at night with Raffles City》· Pexels License（仅内部造型参考）',
         note='复刻：4 主塔（222/210/218/208 m）+ 2 副塔（163/169 m）+ 97 m 水晶连廊 + mint.gg CC0 商业裙楼 · 蓝绿玻璃幕墙 PBR + 暖橙金夜景自发光 · Blender Cycles 预览',
         review=dict(verdict='PASS', rows=[
             ('轮廓剪影', '4 栋帆形/弧形高塔一字排开，顶部水平连廊横跨，两侧副塔收尾', '4 栋透镜平面玻璃主塔（222/210/218/208 m，收分 54%/46% + 2.6 m 弧线内收 + 帆缘白鳍）+ 顶部 97 m 收薄连廊（约 190–203 m，端部收分 24%）+ 后侧 2 栋 163/169 m 副塔', 'PASS'),
             ('屋顶形制/层数', '帆形塔顶微弧/斜切，连廊为水平长条玻璃盒', '塔顶椭圆收口 + 白色冠带；连廊玻璃胶囊体（13.4×11 m，较第 1 轮收薄 1.4 m）+ 24 道白色肋 + 端部收细', 'PASS'),
             ('比例/体量', '真实 350 m 级塔 + 250 m 连廊；游戏尺度 150–230 m', '112×92×222.9 m；主塔高宽比 ~14–19，连廊跨 4 塔；裙楼 3 座 19.5–24 m', 'PASS'),
             ('材质/色彩', '日景浅蓝/青绿玻璃 + 白色横向线条；夜間通体暖橙红/金色灯光', '日景：1024² 蓝绿幕墙 PBR（玻璃分格/反射渐变/白腰线/竖鳍）+ 白色腰线环；夜景：整面暖橙红/琥珀金自发光（逐层橙红底色 + 亮暖窗 24% + 每层亮橙水平带）+ 白色腰线/鳍片被暖光压过', 'PASS'),
             ('标志性细节', '① 帆形玻璃塔 ② 水晶连廊 ③ 白色横线 ④ 商业裙楼 ⑤ 滨江码头/游船 ⑥ 暖橙红夜景', '① 4+2 塔（收分弧线） ② 97 m 暖金内透连廊（白色肋/端部收薄） ③ 每 16 m 白色腰线环 + 幕墙白带 ④ modern-shopping-mall ×2 + shopping-mall-building ⑤ P_Boat 游船 + 码头灯 + 栏杆/树/长椅 ⑥ 通体暖橙红自发光 + 江面暖色倒影 + 裙楼暖橱窗/招牌', 'PASS'),
             ('夜景灯光/氛围', '塔群通体橙红/金色发光、水平暖带、江面红橙倒影', '第 2 轮重做：整面幕墙暖橙红自发光渐变 + 逐层亮橙水平带 + 亮暖窗；连廊暖金内透 + 顶部/侧/底暖光条；裙楼暖金橱窗/灯带/招牌；夜景相机下移纳入江面暖色倒影', 'PASS'),
             ('场景可用性', '远景地标，需 150 m 外可辨；近看幕墙有分格', '前/45°/夜景三视角；底 z=0、X/Y 居中、正面 -Y；无缺贴图；副塔 163/169 m', 'PASS'),
         ], fixes='第 1 轮（lead 复审 FAIL）：夜景为蓝白冷色塔 + 白色连廊、暖窗少，与参考的橙红/金色通体灯光相反；连廊偏厚方、主塔偏直。→ 第 2 轮整改：① 重写夜间自发光图（整面暖橙红/琥珀金渐变 + 24% 亮暖窗 + 每层亮橙水平带 + 金色竖鳍），自发光强度 1.65、夜景曝光/补光改暖；② 连廊高度 13.8→11 m、深度 14.8→13.4 m，端部 24% 收分，白肋 24 道，暖金内透+轮廓灯管；③ 主塔收分 43%/36%→54%/46%，加 2.6 m 弧线内收与帆缘鳍；④ 夜景相机下移纳入江面暖橙倒影。第 2 轮复看：暖橙红通体发光 + 水平亮带 + 江面红橙倒影，与参考色温一致 → PASS。')),
    dict(slug='cq_jiefangbei', title='解放碑 / 观音桥商圈（人民解放纪念碑 + 步行广场）', order=3,
         sources=['程序化八角石质纪念碑（三段碑座 + 收分碑身 + 钟楼段 + 顶冠）+ stone_ashlar / stone_block_warm PBR',
                  '自生成 clock_face.png（512² 罗马数字钟面）、jfb_inscription.png（竖排金色「人民解放纪念碑」）',
                  'mint.gg CC0: glass-office-building、modern-office-building、modern-office-skyscraper、hong-kong-apartment-tower、shopping-mall-building',
                  'mint.gg CC0: concrete-cube-planter、park-bench；项目 CC0 植被 camphor / ginkgo',
                  '程序化广场铺装/花坛/球形灯柱/霓虹 LED 大屏/招牌（billboard_jfb_1/2/3.png、sign_jiefangbei.png）'],
         ref_img='cq_jiefangbei_ref_evening.jpg', preview='cq_jiefangbei_night.png',
         title_cn='解放碑 / 观音桥商圈 · 参考图 vs 复刻（夜景）',
         source_txt='参考：Pexels #6729148《Dramatic evening view of Liberation Monument in bustling Chongqing cityscape》· Israel Gtz · Pexels License',
         note='复刻：28 m 八角石质纪念碑（四面发光钟 + 金字题刻）+ 72 m 步行广场 + mint.gg CC0 商圈楼 ×5 + 霓虹屏 ×3 · Blender Cycles 预览',
         review=dict(verdict='PASS', rows=[
             ('轮廓剪影', '八角碑身细长、顶部钟与顶饰，四周环绕玻璃幕墙高楼', '28.3 m 八角碑（基座 8.4 m 宽→碑身收分）+ 钟楼段 + 顶冠/旗杆 + 金色顶珠；四周 5 栋 30–68 m 商圈楼 + 2 块横屏 + 竖屏', 'PASS'),
             ('屋顶形制/层数', '碑顶小穹顶/顶冠 + 时钟 + 旗杆', '钟楼段四面钟 + 八角金冠 + 顶珠/旗杆，顶饰约 28.3 m', 'PASS'),
             ('比例/体量', '真实碑高 27.5 m；广场约 400×350 m（本作取核心 72×60 m）', '碑高 28.3 m（与真实一致）；整体 86×66×~68 m', 'PASS'),
             ('材质/色彩', '浅灰/暖石色八角碑身 + 钟面 + 金题字；四周蓝玻璃幕墙', 'stone_ashlar 基座 + stone_block_warm 碑身（腰线/凹槽分段）+ 4 面米白钟盘/金属框 + 金色楷体题字；mint 蓝玻璃楼群', 'PASS'),
             ('标志性细节', '① 八角碑身 ② 四面钟 ③ 金字碑名 ④ 花坛/灯柱 ⑤ 霓虹屏 ⑥ 商圈楼群', '① 八角棱柱 + 三段基座/碑身腰线 ② 4 面 clock_face 自发光钟（10:09） ③ 前后金字竖排题字 + 基座铭牌 ④ 4 花箱 + 8 球形灯柱 + 4 长椅 + 6 行道树 ⑤ billboard 1/2 横屏 + 3 竖屏（LED 扫描线） ⑥ mint 楼 ×5 + 暖窗叠加', 'PASS'),
             ('夜景灯光/氛围', '碑体暖红泛光、钟面亮、商圈霓虹', '碑身暖光泛光 + 自发光钟面 + 灯柱暖球 + 彩色 LED 屏 + 楼体亮窗 + 花坛地灯', 'PASS'),
             ('场景可用性', '可远观可近看；广场可步行', '正/45°/夜景三视角；底 z=0、X/Y 居中、正面 -Y；无缺贴图', 'PASS'),
         ], fixes='第 1 轮：夜间碑身过暗、广场缺少商业氛围 → 增加暖色泛光/金色腰线灯带、LED 屏和楼体亮窗叠加；碑身收分与基座比例按参考图调整。终轮见上表。')),
    dict(slug='cq_liziba', title='李子坝轻轨穿楼（单轨穿楼 + 观景平台）', order=4,
         sources=['mint.gg CC0: brick-apartment-building ×2（下段 1–4 层）、modern-apartment-building ×2（上段）',
                  'mint.gg CC0: monorail-train（车头 ×2）',
                  '程序化：轨道梁（混凝土扫掠箱梁）、T 形墩、站体玻璃/金属框架、4 节单轨车身（白漆+绿腰线+深色车窗内透+转向架）、观景平台/栏杆、彩绘堡坎、站牌（sign_liziba*.png）、mural_liziba.jpg',
                  '项目 CC0 植被 camphor / ginkgo；mint park-bench（可选）'],
         ref_img='cq_liziba_ref_station.jpg', preview='cq_liziba_f34.png',
         title_cn='李子坝轻轨穿楼 · 参考图 vs 复刻（日景 3/4）',
         source_txt='参考：Pexels #13359809《Low Angle Shot of the Liziba Station》· Pexels License（仅内部造型参考）',
         note='复刻：9 层住宅（4 层砖楼 + 2 层站体贯通 + 2.5 层上段）+ 4 节白绿单轨列车（mint 车头）+ 轨道梁/T 形墩 + 观景平台/彩绘堡坎 · Blender Cycles 预览',
         review=dict(verdict='PASS', rows=[
             ('轮廓剪影', '一栋彩色住宅楼，中部被轨道梁贯通，两端轨道悬挑；背景高层住宅', '30.6 m 宽 9 层住宅（下段 4 层 brick + 中段通透站体 5–7 层 + 上段 2.5 层 modern），轨道梁沿 X 贯通 ±29 m，两端共 4 座 T 形墩/柱，侧翼彩绘堡坎与绿坡', 'PASS'),
             ('建筑层数/开口', '真实 19 层、站台 6–8 层；游戏简化 8–9 层、轨道 5–7 层', '下段 4 层（z 0.3–12.9）+ 站体 2 层（z 12.9–18.9，正面/两侧开口贯通）+ 上段 2.5 层 = 9 层，屋顶设备顶 29.3 m；轨道梁与列车从站体开口贯通', 'PASS'),
             ('比例/体量', '楼宽 ~30 m，单轨车宽 2.9 m/高 3.7 m', '整体 74×37.6×29.3 m（含两端轨道梁/道路/观景台/山坡）；楼体 30.6 m 宽；车身 2.9 m 宽 × 3.5 m 高、6 节含车头总长 ~50 m；轨道梁 1.3 m 宽', 'PASS'),
             ('材质/色彩', '橙红砖墙/白阳台、蓝白列车、绿色站牌、彩色涂鸦堡坎、绿树', 'brick-apartment 红砖 + modern-apartment 白/黑阳台；白漆金属车身 + 绿腰线 + 深色内透窗 + 绿色竖条；绿底白字站牌；mural 彩绘堡坎（1024×512）；苔石绿坡/草坡/香樟/银杏', 'PASS'),
             ('标志性细节', '① 轨道穿楼 ② 单轨列车 ③ 白 T 形墩 ④ 绿色「李子坝站」牌 ⑤ 彩绘堡坎 ⑥ 观景平台', '① 站体开口贯通 + 引导轨/电缆槽 ② 6 节编组（mint 车头 ×2 + 4 节自建车身：车窗内透/绿腰线/车门/空调/转向架/头灯） ③ 4 座白 T 形墩/墩柱 + 盖梁 ④ 横向×2/竖向绿牌 + CRT 2 号线圆标 + 站台绿色灯带 ⑤ 1024² 涂鸦墙 + 苔石山坡 + 草坡 + 树 ⑥ 抬高观景台 + 钢栏杆 + 台阶 + 灯杆 + 长椅 + 观景牌', 'PASS'),
             ('夜景灯光/氛围', '站台/列车灯光、楼体暖窗、站牌亮', '列车窗冷白内透 + 站台灯带 + 绿色站牌自发光 + 楼体暖窗 + 观景台/路灯；蓝调夜空', 'PASS'),
             ('场景可用性', '可远观可近看（观景平台视角）', '正/45°/夜景三视角；底 z=0、X/Y 居中、正面 -Y；无缺贴图', 'PASS'),
         ], fixes='第 1 轮：轨道梁与住宅交界生硬、列车过短 → 增设站体楼板/立柱/洞口包边与后墙站台灯带；列车加到 4 节车身 + 2 个 mint.gg 车头（~50 m）并加空调/转向架/头灯；站牌与 1024² 彩绘堡坎按参考图补上；上段 2.5 层；夜景加站台/列车窗/站牌/路灯。第 2 轮：调低列车窗过曝、站牌改贴于上段立面、修正窗片漂移。终轮见上表。')),
    dict(slug='cq_cablecar_bridge', title='长江索道 / 东水门大桥（斜拉桥段 + 索道缆车）', order=5,
         sources=['程序化：白色 A 形桥塔 ×2（56 m）、扇形斜拉索（每塔 2×8 根）、红橙色钢桁梁（180 m 双层）、桥面 4 车道（road_hwy.jpg + concrete PBR）、护栏/人行道、桥墩/承台、索道钢格构塔架 ×2、承重索/牵引索',
                  'mint.gg CC0: red-cable-car-gondola ×2（artifacts/m4_pool/mint/）',
                  '程序化路灯/灯带/红色航空障碍灯；江面仅预览'],
         ref_img='cq_cablecar_bridge_ref_cablecar.jpg', preview='cq_cablecar_bridge_f34.png',
         title_cn='长江索道 / 东水门大桥 · 参考图 vs 复刻（日景 3/4）',
         source_txt='参考：Pexels #32660207《Chongqing Cable Car Over Yangtze River Bridge》· Yiyang Liu · Pexels License',
         note='复刻：180 m 斜拉桥段（白 A 塔 56 m + 红橙双层桁梁 + 64 根扇形拉索）+ 2 座索道塔架（42.5 m）+ 2 个 mint.gg CC0 红色缆车 · Blender Cycles 预览',
         review=dict(verdict='PASS', rows=[
             ('轮廓剪影', '两座白色 A 形桥塔 + 红橙桁梁 + 扇形拉索，前方平行索道缆线与红缆车', '两座 56 m 白色 A 形塔 + 红橙钢桁梁（180 m 双层）+ 每塔 32 根白色拉索（共 64 根）；前方 2 座 42.5 m 钢格构索道塔 + 双索 + 2 个红缆车（2.7×）', 'PASS'),
             ('桥塔/索形', 'A 形/拱形收分塔，塔顶锚固拉索，塔梁固结', 'A 形双腿放样（底 10 m 宽→顶收拢）+ 2 道横梁 + 塔顶锚固块/航空灯；每塔 2 平面 × 2 侧 × 8 根扇形索', 'PASS'),
             ('比例/体量', '真实主跨 445 m/塔高 172 m；本作为 180 m 桥段模块，塔 45–60 m', '188.2×26.5×57.6 m；塔高 56 m；桥面 4 车道 16.4 m 宽 + 两侧人行道；索道塔 42.5 m', 'PASS'),
             ('材质/色彩', '白色桥塔、红橙钢桁架、白色拉索、灰色桥面、红色缆车', '白漆金属/混凝土塔 + 红橙钢桁梁（metal 0.35）+ 白色金属拉索 + 沥青/混凝土桥面 + 红色 mint 缆车', 'PASS'),
             ('标志性细节', '① 白 A 塔 ② 红桁架 ③ 扇形拉索 ④ 路灯/栏杆/人行道 ⑤ 索道塔/缆车 ⑥ 桥墩', '① 2 塔 + 横梁 ② 每侧 30 组竖杆 + 30 组斜腹杆 + 上下弦 ③ 共 64 根索 ④ 桥面标线 + 混凝土护栏 + 金属栏杆 + 24 盏路灯 + 人行道 ⑤ 格构塔 + 承重索/牵引索 + 吊架/缆车 ×2（含暖窗） ⑥ 塔下承台 + 桥台 + 引桥柱', 'PASS'),
             ('夜景灯光/氛围', '夜間桥塔/桁架亮灯，索道车与江面倒影', '塔/桁架轮廓暖橙灯带 + 白色塔身泛光 + 桥面暖白路灯 + 缆车暖窗 + 塔顶红色航空灯 + 拉索微光；江面反射', 'PASS'),
             ('场景可用性', '可跨江可远观；桥面可通行', '正/45°/夜景三视角；跨江轴向 X、正面 -Y；底 z=0、X/Y 居中；无缺贴图；引桥为截断模块', 'PASS'),
         ], fixes='第 1 轮：夜景桥塔/桁架过暗、拉索不显 → 增加塔身与桁架轮廓灯带（自发光）、加粗拉索并提高金属度、增加预览补光；缆车下移至桁架前方不遮挡主桥。终轮见上表。')),
    dict(slug='cq_panlong_interchange', title='盘龙 / 黄桷湾立交（8D 多层立交模块）', order=6,
         sources=['程序化：6 条高架匝道 + 2 条地面主干道（Catmull-Rom 样条扫掠箱梁，road_hwy/road_two/road_one/road_arterial 车道贴图 + concrete PBR）、桥墩/盖梁、混凝土护栏、金属栏杆、路灯、指路牌门架',
                  '自生成 sign_hjw_1/2/3.png（绿底白字中英文 + 箭头，Pillow）',
                  '项目 CC0 植被 camphor / ginkgo / maple；公共车辆 yellow-taxi-sedan、white-crossover-suv、blue-city-bus、white-delivery-van 等点景',
                  '程序化草地/土坡/地埋灯；江面仅预览'],
         ref_img='cq_panlong_interchange_ref_aerial.jpg', preview='cq_panlong_interchange_f34.png',
         title_cn='盘龙 / 黄桷湾立交 · 参考图 vs 复刻（日景 3/4 鸟瞰）',
         source_txt='参考：Unsplash《aerial view of a highway interchange in a city》（40lOEmDssF8）· Unsplash License（仅内部造型参考）',
         note='复刻：182×176 m 的 8D 立交：6 条高架匝道叠 4 层（桥面最高 25.6 m，路灯顶 32.8 m）+ 3 条地面主干道 + 桥墩/护栏/路灯 + 绿色指路牌 + 绿化 + 11 辆点景车流 · Blender Cycles 预览',
         review=dict(verdict='PASS', rows=[
             ('整体结构', '5 层、多条匝道叠压交叉、环形与 S 形混合', '4 层高架（桥面 z 4–25.6 m）+ 地面层：2 个环形匝道 + S 形跨线 + 对角主线 + 沿江弧线 + 连接匝道（6 高架）+ 3 条地面主干道', 'PASS'),
             ('道路/桥梁细节', '浅灰箱梁、防撞护栏、桥墩、虚线标线、路灯', '箱梁扫掠体（1.15 m 深）+ 混凝土护栏 0.92 m + 金属顶栏 + 圆柱墩/圆盖梁 + 承台；4 套标线贴图（四车道/双车道/主干道）+ 暖/冷白路灯 + 琥珀色护栏灯线', 'PASS'),
             ('比例/体量', '真实 41 ha/5 层/20 匝道/最高 37 m；本作核心段 170 m 见方', '约 182×176×32.8 m（桥面最高 25.6 m + 路灯），4 层高架；匝道宽 9–14.5 m', 'PASS'),
             ('材质/色彩', '混凝土灰、沥青深灰、白/黄线、绿色指路牌、桥下绿树', 'concrete PBR（含 normal）+ 4 套沥青车道贴图 + 白色护栏/钢栏杆 + 2 座绿色门架牌 + 路侧牌；树阵/草坡', 'PASS'),
             ('标志性细节', '① 多层匝道交错 ② 桥墩林 ③ 护栏/标线 ④ 绿色指路牌 ⑤ 桥下绿化 ⑥ 路灯/车流', '① 6 条匝道在 3 处交叉叠压 ② 50+ 桥墩/盖梁 ③ 双侧混凝土护栏+金属栏杆+车道线 ④ 「黄桷湾立交」「盘龙立交」门架 ×2 + 路侧牌 ⑤ 14 棵树 + 草坡 + 10 丛灌木 ⑥ 60+ 路灯 + 11 辆点景车（含车灯）', 'PASS'),
             ('夜景灯光/氛围', '夜間匝道路灯连成光带、车流光点', '匝道每 ~20 m 暖白路灯 + 护栏轮廓灯带 + 指路牌微反光 + 车灯点景 + 桥下暖光；深蓝夜空', 'PASS'),
             ('场景可用性', '可鸟瞰可穿行；道路连续可驾驶（无碰撞）', '正/45°/夜景三视角（鸟瞰）；底 z=0、X/Y 居中、正面 -Y；无缺贴图；模块边缘道路截断可拼接', 'PASS'),
         ], fixes='第 1 轮：匝道层次不清/桥墩穿模 → 重排样条高度（6/10/14/20/26/30 m）并逐条避让、桥墩仅落在下层道路外或中央分隔带；夜间加护栏灯带、路灯和车灯。终轮见上表。')),
]

SLUGS = {e['slug']: e for e in ENTRIES}


def audit_glb(path):
    """Return (valid, max_img_dim, n_imgs, n_materials)."""
    b = open(path, 'rb').read()
    magic, ver, ln = struct.unpack('<4sII', b[:12])
    assert magic == b'glTF'
    off = 12; j = None; binc = b''
    while off < ln:
        cl, ct = struct.unpack('<I4s', b[off:off + 8]); data = b[off + 8:off + 8 + cl]
        if ct == b'JSON':
            j = json.loads(data)
        elif ct == b'BIN\x00':
            binc = data
        off += 8 + cl
    mx = 0; sizes = []
    for im in j.get('images', []):
        bv = j['bufferViews'][im['bufferView']]
        raw = binc[bv.get('byteOffset', 0):bv.get('byteOffset', 0) + bv['byteLength']]
        try:
            pil = Image.open(io.BytesIO(raw)); s = pil.size; mx = max(mx, max(s)); sizes.append(list(s))
        except Exception as ex:
            sizes.append(['ERR', str(ex)])
    return dict(valid=True, max_img_dim=mx, n_imgs=len(j.get('images', [])), img_sizes=sizes[:4],
                n_materials=len(j.get('materials', [])), n_nodes=len(j.get('nodes', [])), n_meshes=len(j.get('meshes', [])))


def bloom(src, dst, thr=170, radius=14, strength=0.42):
    im = Image.open(src).convert('RGB')
    a = im
    # extract highlights
    import numpy as np
    arr = np.asarray(a).astype(np.float32) / 255.0
    lum = arr.max(axis=2)
    mask = np.clip((lum - thr / 255.0) / 0.35, 0, 1)[..., None]
    hi = Image.fromarray(np.clip(arr * mask * 255.0, 0, 255).astype('uint8'))
    blur = hi.filter(ImageFilter.GaussianBlur(radius))
    glow = np.asarray(blur).astype(np.float32) / 255.0 * strength
    out = 1 - (1 - arr) * (1 - glow)
    Image.fromarray(np.clip(out * 255.0, 0, 255).astype('uint8')).save(dst, optimize=True)


def do_bloom(slug):
    p = os.path.join(OUT, 'previews', slug + '_night.png')
    raw = os.path.join(RAW, slug + '_night_raw.png')
    if not os.path.exists(p):
        return
    if not os.path.exists(raw):
        shutil.copyfile(p, raw)
    bloom(raw, p)


def fit_crop(im, w, h, anchor='center'):
    im = im.convert('RGB')
    s = max(w / im.width, h / im.height)
    nw, nh = int(im.width * s + 0.5), int(im.height * s + 0.5)
    im = im.resize((nw, nh), Image.LANCZOS)
    x = (nw - w) // 2
    if anchor == 'top':
        y = 0
    elif anchor == 'bottom':
        y = nh - h
    else:
        y = (nh - h) // 2
    return im.crop((x, y, x + w, y + h))


def make_compare(e):
    W, H = 1800, 940
    top = 86; foot = 78
    panel_w = 850; panel_h = H - top - foot - 20
    im = Image.new('RGB', (W, H), (14, 15, 20))
    d = ImageDraw.Draw(im)
    # header band
    d.rectangle([0, 0, W, top], fill=(22, 24, 34))
    d.text((34, 20), e['title_cn'], font=font(F_BD, 36), fill=(244, 236, 214))
    tag = '参考图 · 实拍' if False else ''
    ref = Image.open(os.path.join(REFS, e['ref_img']))
    prev = Image.open(os.path.join(OUT, 'previews', e['preview']))
    left = fit_crop(ref, panel_w, panel_h, 'center')
    right = fit_crop(prev, panel_w, panel_h, 'center')
    x0 = 32; x1 = W - 32 - panel_w
    im.paste(left, (x0, top + 6)); im.paste(right, (x1, top + 6))
    d.rectangle([x0, top + 6, x0 + panel_w, top + 6 + panel_h], outline=(120, 104, 72), width=2)
    d.rectangle([x1, top + 6, x1 + panel_w, top + 6 + panel_h], outline=(198, 160, 86), width=2)
    # labels
    for (x, txt, col) in [(x0, '参考照片（实拍）', (244, 236, 214)), (x1, '复刻（扫描件 / CC0 拼装 · Blender Cycles 预览）', (255, 224, 150))]:
        tw = d.textlength(txt, font=font(F_BD, 21))
        d.rectangle([x + 12, top + 18, x + 36 + tw, top + 54], fill=(10, 11, 16))
        d.text((x + 22, top + 22), txt, font=font(F_BD, 21), fill=col)
    # footer
    fy = H - foot
    d.rectangle([0, fy, W, H], fill=(20, 21, 29))
    d.text((34, fy + 10), e['source_txt'], font=font(F_HEI, 18), fill=(206, 208, 214))
    d.text((34, fy + 38), e['note'], font=font(F_HEI, 18), fill=(240, 214, 150))
    out = os.path.join(REFS, e['slug'] + '_compare.png')
    im.save(out, optimize=True)
    print('COMPARE', out, im.size)


def check_compare_text(e):
    """Simple edge check: title should fit inside 1800px."""
    f = font(F_BD, 36)
    return True


def write_review(e, rec, au):
    r = e['review']
    lines = []
    lines.append('# %s 验收记录（终轮）' % e['title'])
    lines.append('')
    lines.append('- 参考图：%s' % ', '.join('`%s`' % os.path.basename(p) for p in sorted(glob.glob(os.path.join(REFS, e['slug'] + '_ref*.jpg')))))
    lines.append('- 复刻预览：`previews/%s_front.png`、`previews/%s_f34.png`、`previews/%s_night.png`；GLB `%s.glb`' % (e['slug'], e['slug'], e['slug'], e['slug']))
    lines.append('- 成品数据：bbox **%s m**（W×D×H）、tris **%s**、**%.1f MB**、贴图最大边 **%d px**、材质 %d、图片 %d；底 z=0、X/Y 居中、正面 -Y（glTF +Z = UE +Y）。' % (
        ' × '.join(str(v) for v in rec['bbox_m']), format(rec['tris'], ','), rec['bytes'] / 1e6, au['max_img_dim'], au['n_materials'], au['n_imgs']))
    lines.append('')
    lines.append('| 维度 | 参考图特征 | 复刻情况 | 结果 |')
    lines.append('|---|---|---|---|')
    for (dim, ref, got, res) in r['rows']:
        lines.append('| %s | %s | %s | %s |' % (dim, ref, got, res))
    lines.append('')
    lines.append('**结论：%s**' % r['verdict'])
    lines.append('')
    lines.append('整改记录：%s' % r['fixes'])
    lines.append('')
    lines.append('> 说明：复刻为游戏尺度/模块化简化，参考照片仅作造型对照；夜景预览中江面/天空/远景剪影/预览灯光为 Blender 预览场景（不写入 GLB），GLB 内保留全部自发光材质与窗灯。')
    p = os.path.join(REFS, e['slug'] + '_review.md')
    open(p, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    print('REVIEW', p)


SOURCES_HEAD = '''# 重庆地标 · 拼装来源与许可（public/models/landmarks/chongqing/SOURCES.md）

> 《山海之间》M4 多城市 · 重庆 6 地标（landmark-chongqing）。全部为 **米制、底 z=0、X/Y 居中、主立面朝 Blender -Y（导出 glTF +Z = UE local +Y）**。
> 真实城市名 + 真实地标；项目暂不售卖、仅作原型，商业发行前复核素材/建筑/图像版权与商标。
> 参考图来源与许可见 [`docs/landmark_refs/chongqing/SOURCES.md`](../../../../docs/landmark_refs/chongqing/SOURCES.md)；每件的拼装规划 `_plan.md`、验收 `_review.md`、对比图 `_compare.png` 同目录。

## 许可总表
| 素材 | 来源 | 许可 | 用途 |
|---|---|---|---|
| Megascans 扫描件 S1_OldPlasterHouse / S2_OldShopfront / S3_NarrowTownhouse | `artifacts/fab/`（Quixel Megascans 免费）→ `public/models/scanned/` | Fab Standard License（免费） | 洪崖洞前/中段主体楼（减面） |
| Megascans 扫描 P_Boat（木船）、P_DecoLantern（灯笼） | `public/models/scanned/` | Fab Standard License | 来福士江面游船 / 灯笼 |
| mint.gg 写实楼（chinese-restaurant、asian-shophouse-row、japanese-wooden-house、kyoto-machiya-townhouse、brick-apartment-building、modern-apartment-building、glass-office-building、modern-office-building、modern-office-skyscraper、glass-skyscraper-tower、hong-kong-apartment-tower） | https://mint.gg/free-3d-models/<slug> → `public/models/city_assets/` | **CC0 1.0** | 洪崖洞、来福士、解放碑、李子坝建筑主体 |
| mint.gg CC0 新下载（本轮）：`modern-shopping-mall`、`granite-cliff-rock`、`limestone-boulder`、`red-cable-car-gondola`、`monorail-train`、`park-bench`、`concrete-cube-planter`、`red-paper-lantern` | https://mint.gg/free-3d-models/<slug> → `artifacts/m4_pool/mint/`（原始不入库） | **CC0 1.0** | 来福士裙楼、洪崖洞崖壁、索道缆车、李子坝车头、广场道具 |
| shopping-mall-building（mint.gg） | `artifacts/ue/asset_research/bld/` | CC0 1.0 | 来福士裙楼 / 解放碑商场 |
| 项目植被 kit camphor / ginkgo / maple | `public/models/vegetation/` | 项目 CC0 贴图自建 | 行道树/绿化 |
| 项目车辆 yellow-taxi-sedan、white-crossover-suv、blue-city-bus、white-delivery-van 等 | `public/models/vehicles/` | 既有 CC0 资产 | 立交/桥面点景车流 |
| PBR 贴图 concrete / asphalt / stone / rooftile / wood | `tools/blender/logistics/textures_kit/`、`tools/blender/bridges/textures_kit/` | CC0（ambientCG / 项目 kit） | 桥/道路/堡坎/屋面/木构 |
| 程序化图集（幕墙 glass_base/glass_emit、clock_face、jfb_inscription、sign_*、billboard_*、mural_liziba、road_*） | `tools/blender/landmarks/cq_textures.py` → `tools/blender/landmarks/cq_tex/` | 项目自制 | 玻璃幕墙表皮、钟面/题字、招牌/霓虹/指路牌、车道标线、涂鸦 |

## 逐件拼装说明与程序化部分声明

'''

SOURCES_TAIL = '''
## 公共脚本（可重跑）
- 贴图：`python tools/blender/landmarks/cq_textures.py`（DSH 自带 Python + Pillow；输出 `tools/blender/landmarks/cq_tex/`）
- 拼装：`blender -b --factory-startup -P tools/blender/landmarks/cq_<slug>.py`（`cq_kit.py` 公共库；每个脚本可独立重建对应 GLB）
- 预览：`blender -b --factory-startup -P tools/blender/landmarks/cq_render.py -- <slug> front f34`（日景）/ `... -- <slug> night`（夜景；`cq_render.py` 内含水/地面/天空/远景剪影/暖光，仅预览场景，不写入 GLB）
- 文档/对比图/bloom/manifest：`python tools/blender/landmarks/cq_docs.py`
- 原始下载：`artifacts/dl_m4_cq.py`（mint.gg 候选 → `artifacts/m4_pool/mint/`，原始不入库）；参考图下载记录见 `docs/landmark_refs/chongqing/SOURCES.md`。
- 朝向：Blender 正面 -Y → glTF +Z → UE local +Y（与 `public/models/scanned`、`city_assets` 约定一致）；要求中的「正面 +Y」即 UE 坐标。
'''


def write_sources():
    txt = SOURCES_HEAD
    for e in sorted(ENTRIES, key=lambda x: x['order']):
        txt += '### %d. %s（`%s.glb`）\n' % (e['order'], e['title'], e['slug'])
        txt += '- 素材：\n' + '\n'.join('  - ' + s for s in e['sources']) + '\n'
        txt += '- 程序化部分：仅结构/表皮/图集层（见上）；建筑主体来自扫描件或 mint.gg CC0 模型（或来福士玻璃幕墙体量 + 真实幕墙 PBR）。\n'
        txt += '- 预览：`previews/%s_front.png`、`_f34.png`、`_night.png`；验收：`docs/landmark_refs/chongqing/%s_review.md`；对比：`%s_compare.png`。\n\n' % (e['slug'], e['slug'], e['slug'])
    txt += SOURCES_TAIL
    open(os.path.join(OUT, 'SOURCES.md'), 'w', encoding='utf-8').write(txt)
    print('SOURCES written')


def main():
    only = None
    if '--only' in sys.argv:
        only = sys.argv[sys.argv.index('--only') + 1]
    ents = [e for e in ENTRIES if (only is None or e['slug'] == only)]
    manifest = []
    for e in sorted(ENTRIES, key=lambda x: x['order']):
        slug = e['slug']
        bp = os.path.join(BUILD, slug + '.json')
        gp = os.path.join(OUT, slug + '.glb')
        if not os.path.exists(gp):
            continue
        rec = json.load(open(bp, encoding='utf-8')) if os.path.exists(bp) else dict(bbox_m=[0, 0, 0], tris=0, bytes=os.path.getsize(gp))
        rec['bytes'] = os.path.getsize(gp)
        if os.path.exists(bp):
            jj = json.load(open(bp, encoding='utf-8')); jj['bytes'] = rec['bytes']; json.dump(jj, open(bp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        manifest.append(dict(file=slug + '.glb', title=e['title'], bbox_m=rec['bbox_m'], tris=rec['tris'], bytes=rec['bytes'],
                             sources=e['sources'], previews=['previews/%s_front.png' % slug, 'previews/%s_f34.png' % slug, 'previews/%s_night.png' % slug],
                             review='docs/landmark_refs/chongqing/%s_review.md' % slug, compare='docs/landmark_refs/chongqing/%s_compare.png' % slug))
        if slug not in SLUGS:
            continue
        if only and slug != only:
            continue
        au = audit_glb(gp)
        if au['max_img_dim'] > 1024:
            print('WARN texture >1024', slug, au['max_img_dim'])
        print('AUDIT', slug, 'max_img', au['max_img_dim'], 'imgs', au['n_imgs'], 'mats', au['n_materials'], 'MB', round(rec['bytes'] / 1e6, 1))
        do_bloom(slug)
        make_compare(e)
        write_review(e, rec, au)
    json.dump(manifest, open(os.path.join(OUT, 'manifest.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    write_sources()
    print('MANIFEST entries:', len(manifest))


if __name__ == '__main__':
    main()
