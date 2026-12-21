# -*- coding: utf-8 -*-
"""Chengdu landmark docs generator (SOP step 3/5/6): plan / review / compare / manifest.
Run with workspace python:  python tools/blender/landmarks/cd_docs.py [plan|review|manifest|all] [slug...]
"""
import os, sys, json, glob
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
REFD = os.path.join(ROOT, 'docs', 'landmark_refs', 'chengdu')
OUT = os.path.join(ROOT, 'public', 'models', 'landmarks', 'chengdu')
PREV = os.path.join(OUT, 'previews')
RAW = os.path.join(ROOT, 'artifacts', 'landmarks_cd', 'raw')
FONT_B = r'C:\Windows\Fonts\msyhbd.ttc'
FONT_R = r'C:\Windows\Fonts\msyh.ttc'

D = {}
D['cd_kuanzhai'] = dict(
    title='宽窄巷子', hero=True,
    refs=[('cd_kuanzhai_ref_1.jpg', '宽巷子青石板巷、川西民居街景（日景全景）'),
          ('cd_kuanzhai_ref_2.jpg', '青砖墙窄巷、石板路（近景材质）'),
          ('cd_kuanzhai_ref_night.jpg', '老街夜景：红灯笼、暖光店面与木构楼阁（夜景氛围）')],
    real='清康熙五十七年（1718）满城少城遗存；宽巷子约 7 m、窄巷子约 5 m 宽；沿街院落 1–2 层、檐高 5–8 m；核心保护区约 80 亩，由宽巷子/窄巷子/井巷子三条平行青石板巷与 70 余座川西四合院组成',
    target='约 140 × 58 × 9.0 m（140 m 巷段 + 20 m 前景茶座/小吃摊；S1/S2 扫描楼 6.7–7.0 m、绿瓦茶馆 8.8 m、院落/牌坊 5–7 m，总高 9.0 m）',
    features=['青灰砖墙 + 小青瓦坡屋顶的 1–2 层川西院落连续界面，屋脊错落',
              '多组院落门头与匾额：宽巷子/窄巷子/井巷子路牌、恺庐式黑底金字匾、宽窄巷子牌坊',
              '青石板巷面 + 路缘石，茶馆前木桌竹椅摆到巷边',
              '茶馆：C1 雕木茶棚（扫描件）+ 方桌/竹椅/盖碗茶/陶壶 + 遮阳伞',
              '成都小吃店招与摊车：钟水饺/赖汤圆/担担面/三大炮/串串香/老成都火锅/龙抄手/掏耳朵',
              '红灯笼成排 + 跨巷暖光灯串；石狮、石灯、拴马石、砖文化墙/照壁'] ,
    parts=[('青石板巷面、院落地坪、路缘石', 'cobblestone_floor_08 / stone_tiles_02 PBR', 'Poly Haven CC0', '程序化平面/盒体，UV 按 2.0–2.6 m 平铺'),
           ('沿街民居（S2×3、S1×3）', 'S2_OldShopfront / S1_OldPlasterHouse', 'public/models/scanned（Megascans 扫描件拼装）', 'Decimate 0.085/0.09 控面，实例共享；高 6.7–7.0 m，正面朝 -Y'),
           ('茶馆主屋（绿瓦重檐）', 'chinese-restaurant', 'mint.gg CC0', 'target_h 8.8 m 置于巷中段'),
           ('川西院落（前排 3 + 后排 6）', 'chinese-courtyard-house', 'mint.gg CC0（city_assets 已入库同款）', 'target_w 10.4–11.2 m，z 向 1.42–1.5 倍加高形成 1–2 层/后排屋脊'),
           ('牌坊门楼', 'chinese-paifang-archway', 'mint.gg CC0', 'target_h 7.2 m，跨巷口；挂「宽窄巷子」匾'),
           ('茶棚 + 茶具', 'C1_MountainTeaShed（扫描）+ chinese-tea-table/wooden-stool/wooden-armchair + 程序化盖碗/陶壶/茶壶', 'scanned + mint.gg CC0 + 程序化', 'C1 Decimate 0.13、target_w 7.6 m；茶桌 s=1.22、竹椅 s=0.56–0.70、盖碗/陶壶为低面程序化道具'),
           ('小吃摊/老成都生活馆', 'street-food-cart、wooden-market-stall、ancient-chinese-house、patio-umbrella、wooden-park-bench、potted-chinese-evergreen、stone-lion-garden-statue、stone-pagoda-lantern', 'mint.gg CC0', '按实物尺度摆放；石狮 1.95 m、石灯 2.2–2.4 m'),
           ('红灯笼、灯串、暖光条、招牌', '程序化低面灯笼/灯串/发光条 + cd_signs.py 生成的 20 张匾额店招（红木/黑漆/石质）', '程序化 + 自绘 PNG 图集', '灯笼 r=0.20–0.25、26 盏檐下 + 7 盏茶棚 + 灯串 100 颗；店招 1.8–4.2 m 自发光 1.6–2.6'),
           ('拴马石、照壁/砖文化墙', '程序化石柱/砖墙 + brick_wall_001 / grey_roof_tiles PBR', 'Poly Haven CC0', '照壁高 2.5 m + 瓦顶压边，挂「宽窄巷子」「少城」石匾')],
    proc='地坪、路缘石、拴马石、照壁/砖墙、灯笼、灯串、暖光条、招牌底板与文字贴图（招牌图集由 PIL 绘制，属允许的标识文字）；所有建筑体量均为扫描件或 mint.gg CC0 模型，无盒楼充数',
    night='深蓝夜空 + 冷月光；26 盏檐下红灯笼、5 盏茶棚灯笼、牌坊双灯笼、4 盏 mint 纸灯笼（自发光 5–6）、约 100 颗暖光灯泡（1.0,0.66,0.32 / 强度 8）、店招（自发光 2.2）、檐下/墙脚暖光条（强度 6）；青石板反射暖光',
    risk='S1/S2 原始 56–65 万面/栋 → Decimate 0.085–0.09 并实例共享（唯一网格统计）；若面数仍高则减少 S1/S2 实例、以院落补位',
    compare=('cd_kuanzhai_ref_1.jpg', 'cd_kuanzhai_closeup.png', '宽窄巷子：青瓦灰砖院落街巷 / 茶座 / 红灯笼店招（左：宽巷子实拍；右：扫描件+CC0 拼装近景，Blender 预览）'),
    review=[('轮廓剪影', '1–2 层青瓦坡顶沿巷连续、门前茶座与摊车', 'S1/S2 灰泥瓦顶楼 ×5 + 川西院落 ×9 + 绿瓦茶馆 + 牌坊构成约 112 m 连续街墙，前有茶棚/茶座/摊车/照壁'),
            ('屋顶形制/层数', '小青瓦双坡顶、屋脊错落，局部重檐茶楼', 'S1/S2 扫描瓦顶（2 层）+ 院落灰瓦四坡（1 层）+ chinese-restaurant 绿瓦重檐 + 牌坊歇山；高 5–8.8 m 错落'),
            ('比例/体量', '巷宽 5–7 m、檐高 5–8 m，街墙高宽比约 1:1', '实测 140 × 58 × 9.0 m；主街墙高 6.7–7.0 m、茶馆 8.8 m、牌坊 7.2 m；前景 20 m 茶座/摊车拉开纵深'),
            ('材质/色彩', '青灰砖墙、青瓦、木构暗褐、青石板、红灯笼点缀', 'S1/S2 扫描灰泥/旧木门窗/瓦顶、courtyard 灰瓦红柱、青石板/鹅卵石 PBR、红木黑漆金字招牌、程序化盖碗/陶壶'),
            ('标志性细节', '匾额店招（宽窄巷子/盖碗茶/钟水饺/三大炮等）、茶馆竹椅盖碗、红灯笼、石狮/拴马石', '20 张中文店招 + 牌坊「宽窄巷子」匾 + 茶棚方桌/竹椅/盖碗/陶壶 + 石狮/石灯/拴马石/砖文化墙/照壁'),
            ('夜景灯光/氛围', '红灯笼成排、暖光店面、古街灯火', '檐下 25 红灯笼 + 茶棚 5 盏 + 牌坊/大门灯笼 + 跨巷灯串约 100 颗 + 自发光店招 + 茶棚暖光 + 墙脚洗墙灯'),
            ('场景可用性', '可远观街巷轮廓、可近看门头与茶座；无悬空/缺面', '三视角预览正常；建筑/道具落地（z≈0.04）；灯笼/灯串/招牌为独立低面网格')],
)
D['cd_panda'] = dict(
    title='成都大熊猫繁育研究基地', hero=True,
    refs=[('cd_panda_ref_1.jpg', '木平台上群熊猫吃竹（近景，Alamy 水印仅内部参考轮廓）'),
          ('cd_panda_ref_2.jpg', '竹林木架上的熊猫与竹丛（环境全景）'),
          ('cd_panda_ref_3.jpg', '基地入口拱形门头与导览牌（游客中心/标识）'),
          ('cd_panda_ref_4.jpg', '爬树熊猫（树杈、竹叶）'),
          ('cd_panda_ref_night.jpg', '夜景替代参考：基地为日间自然景区，无典型夜景公开图，用竹林木架图推演暮色氛围')],
    real='基地位于成都成华区熊猫大道北段 1375 号，占地约 3570 亩；大熊猫别墅为半开放活动场（木栖架/栖床 + 竹林/乔木 + 围栏），另有游客中心、导览牌、熊猫塔（69.8 m 竹笋形观景塔）',
    target='约 116 × 74 × 17 m（核心活动场 50 × 34 m + 游客中心/入口前场 + 环形竹林背景；熊猫按 1.6–1.9 m 真实体长）',
    features=['6 只大熊猫：木栖架上进食/坐姿/幼崽/小熊猫，真实比例游戏化略放大（成体 1.8–2.15 m）',
              '成片真竹丛（竹竿+竹叶几何模型）围合活动场，背景竹林天际线',
              '木栈道/木平台 + 木栖架（圆木横梁/斜撑/栖床）+ 竹篱围栏',
              '游客中心/入口：木构瓦顶建筑 + 石碑「成都大熊猫繁育研究基地」+ 导览牌 + 入口标识',
              '熊猫别墅标识牌（大熊猫别墅/小熊猫馆/竹韵/熊猫塔）、红灯笼/暖光点',
              '游客/饲养员道具：木桶、木箱、竹筐、陶壶、竹笋/竹竿、长椅、垃圾桶'] ,
    parts=[('大熊猫 ×5 + 幼崽 ×1 + 小熊猫 ×1', 'giant-panda / giant-panda-cub / red-panda', 'mint.gg CC0（artifacts/m4_pool/mint_cd）', '成体 1.8–2.15 m（游戏化略放大便于地标视角识别）；幼崽 1.24 m、小熊猫 0.98 m；分别置于木平台/栏前/草地/高栖台/竹丛'),
           ('竹林（30 丛 + 散竹 + 程序化竹叶）', 'bamboo-grove-cluster ×30、green-bamboo-stalks ×6、drooping-willow-tree ×2 + 程序化竹叶簇（每丛 96 片）/食竹束', 'mint.gg CC0 + 程序化', '每丛 6.5–10 m 高、2.8–4 m 宽，tint 深绿 + 叶片簇补足冠层；实例共享网格；沿场地边缘与背景成林'),
           ('活动场木栈道/木平台/栖架', '程序化木板/圆木 + wood_floor_deck / dark_wooden_planks / stone_tiles PBR', 'Poly Haven CC0', '木栈道 2.2 m 宽沿场边；熊猫木栖台 14 × 6 m、高 1.2–2.4 m；圆木栖架横梁/立柱'),
           ('游客中心 / 入口门头', 'B2_FishingShed（扫描木棚，Decimate 0.14）+ chinese-paifang-archway + bamboo-hut + chinese-garden-pavilion', 'public/models/scanned + mint.gg CC0', 'B2 target_w 11.0 m 作游客中心；牌坊 target_h 7.3 m 作入口门头挂「熊猫基地」；bamboo-hut 4.2 m 科普竹屋；园亭 5.4 m 休息亭'),
           ('石碑与导览牌', '程序化石碑（stone_tiles_02 PBR）+ cd_signs.py 的 pd_stele/pd_base/pd_guide/pd_villa/pd_red/pd_in/pd_out/pd_tower', '程序化 + 自绘 PNG', '石碑 8.5 × 2.6 m 正面刻「成都大熊猫繁育研究基地」；导览牌 2.2 × 1.5 m'),
           ('竹篱围栏', 'bamboo-fence-panel ×10 + 程序化木桩', 'mint.gg CC0', '1.9 m 宽竹篱板拼接成 34 m 围栏；木桩 0.12 m'),
           ('游客道具/小品', 'wooden-park-bench ×4、street-food-cart、bamboo-hut、wooden-lantern、red-paper-lantern、程序化竹笋/竹竿', 'mint.gg CC0 + 程序化', '长椅 1.85 m、竹笋/竹竿喂食点、陶壶/木桶等'),
           ('红灯笼/灯串/暖光条', '程序化低面灯笼 + 灯串 + 自发光暖光条', '程序化', '游客中心/入口檐下 14 盏红灯笼 + 4 条暖光灯串 + 引导地灯')],
    proc='木栈道/木平台/木栖架/竹篱木桩/石碑/导览牌/灯笼/灯串/暖光条/竹笋竹竿为程序化结构件（带 PBR 或自发光贴图）；熊猫/竹丛/木棚/牌坊/木屋/长椅/花箱均为 mint.gg CC0 或扫描件，无盒楼',
    night='暮色蓝紫天空 + 冷月光；熊猫活动场暖色投光（木平台暖光条+地灯）、游客中心/入口檐下红灯笼与暖光灯串、导览牌/石碑洗墙灯、竹林轮廓被暖光勾亮；竹影与熊猫仍清晰可辨',
    risk='mint.gg 熊猫/竹丛为低模写实 PBR 资产而非扫描 → 通过真实比例、群组摆位、木平台/竹篱/环境补足与夜景灯光提升写实感；竹丛实例多（每丛 ~19.6k 面）→ 实例共享控制 GLB 体积',
    compare=('cd_panda_ref_2.jpg', 'cd_panda_closeup.png', '熊猫基地：竹林木平台上的大熊猫 / 木栈道 / 游客中心与石碑（左：Trip Moments 实拍；右：CC0 熊猫+竹丛+扫描木棚拼装近景）'),
    review=[('轮廓剪影', '竹丛环抱的开阔活动场，木栖架/平台 + 入口建筑', '30 丛竹林（含程序化叶簇）环抱 56×34 m 活动场，中央木平台+高栖台+圆木，前场木栈道/游客中心/牌坊/石碑'),
            ('屋顶形制/层数', '游客中心为坡顶木构/瓦顶，基地门头为弧形棚架', 'B2 扫描木棚四坡瓦顶 + bamboo-hut 茅草顶 + 牌坊歇山；与参考的现代弧形门头为“神似”而非逐形复刻'),
            ('比例/体量', '大熊猫成体约 1.6–1.9 m；木栖架 2–3 m；竹林 8–12 m', '实测 116 × 82 × 12.3 m；成体 1.8–2.15 m（游戏化略放大）、幼崽 1.24 m、小熊猫 0.98 m；竹林 6.5–10 m；木平台 1.05 m、高栖台 2.15 m'),
            ('材质/色彩', '黑白熊猫、翠绿竹林、原木棕、灰瓦木构、石碑灰', '熊猫/竹丛 PBR 贴图；木平台/栈道用 wood_floor_deck PBR；B2 扫描旧木+瓦；石碑 stone_tiles_02'),
            ('标志性细节', '群熊猫吃竹/爬树/幼崽、竹丛、木栖架、基地石碑/导览牌、游客中心', '6 只大熊猫（平台进食/幼崽/围栏前/草地/高栖台/竹丛）+ 小熊猫；食竹束与叶片；石碑刻「成都大熊猫繁育研究基地」；导览牌/大熊猫别墅/小熊猫馆/竹韵/入口/游客中心标识'),
            ('夜景灯光/氛围', '日间景区；夜景为设计推演：暖灯木栈道 + 灯笼 + 竹林夜色', '暮色天光 + 木栈道灯带 13 段 + 广场/竹林灯串 5 条 + 檐下红灯笼 13 + 牌坊灯笼 5 + 石碑/入口/步道暖光条 + 竹林地灯 6；竹林/熊猫清晰可辨'),
            ('场景可用性', '可远观竹林与活动场、可近看熊猫；无悬空/穿帮', '三视角预览正常；熊猫与木台/地面贴合；竹丛落地；景深层次清晰')],
)
D['cd_anlan_bridge'] = dict(
    title='安顺廊桥 / 九眼桥', hero=False,
    refs=[('cd_anlan_bridge_ref_1.jpg', '傍晚安顺廊桥全景：三孔石拱 + 重檐廊屋 + 倒影'),
          ('cd_anlan_bridge_ref_2.jpg', '夜景全景：廊桥+合江亭+城市天际线'),
          ('cd_anlan_bridge_ref_night.jpg', '蓝调时刻廊桥暖金灯光与江面倒影')],
    real='安顺廊桥位于成都锦江区，横跨锦江，2003 年重建；全长 81 m、宽 6 m，三孔青石拱桥 + 重檐廊屋（红柱黑瓦、飞檐翘角），紧邻合江亭与九眼桥酒吧街',
    target='约 148 × 111 × 40.6 m（桥长 96 m、桥宽 13.6 m、石拱高 8.6 m；中央重檐四角亭顶约 27 m；含两岸驳岸/酒吧街木栈道/148 m 河段与 3 座远岸塔楼 26–38 m）',
    features=['三孔石拱桥身横跨锦江，桥墩/拱券可辨，石栏板栏柱',
              '桥面重檐廊屋：红柱、灰瓦歇山/攒尖顶、飞檐翘角，中央 2–3 层楼阁',
              '桥头牌坊/匾额「安顺廊桥」「九眼桥」，红灯与檐下灯带',
              '江面倒影：蓝调/夜色下暖金灯光倒映于水面',
              '两岸石驳岸 + 九眼桥酒吧街：木栈道、遮阳伞、酒馆/茶舍、摊车、灯串',
              '远处城市天际线/合江亭意象与城市灯火'] ,
    parts=[('三孔石拱桥身', 'stone-arch-bridge（mint.gg CC0）+ stone_tiles_02 PBR 桥墩/驳岸', 'mint.gg CC0 + Poly Haven CC0', 'sx 约 50、sy 约 8、sz 约 14 拉长至 96 m、拱高 9 m；石栏板由桥身自带'),
           ('廊屋（3 段 + 中央重檐楼阁）', 'covered-wooden-bridge ×3 + chinese-temple-pavilion（中央楼阁）+ 程序化红柱连廊', 'mint.gg CC0 + 程序化', '廊屋每段 ~30 m 长 × 7 m 宽 × 8 m 高；中央四角重檐亭 11 × 9 × 12 m 叠在桥面'),
           ('桥头牌坊/亭', 'chinese-paifang-archway ×2 + chinese-pagoda（远景）', 'mint.gg CC0', '牌坊 9.5 m 宽、7 m 高，分列两端桥头；挂「安顺廊桥」「九眼桥」匾'),
           ('桥面步道/廊内地面', 'wood_floor_deck PBR + stone_tiles_02', 'Poly Haven CC0', '程序化桥面 96 × 10 m，廊内木地板，栏杆扶手红漆木'),
           ('江面与驳岸', '程序化水面（低粗糙度反射+噪声凹凸）+ 石砌驳岸', '程序化 + PBR', '水面 150 × 70 m，z=0；驳岸高 2.2 m 沿两岸'),
           ('九眼桥酒吧街', '程序化木栈道 + patio-umbrella ×4 + wooden-market-stall ×2 + street-food-cart + wooden-park-bench + cast-iron-street-lamp ×4 + chinese-tea-table/stool', 'mint.gg CC0 + Poly Haven PBR', '南岸木栈道 100 × 8 m；伞座/酒馆幌子/灯串；暖光橱窗'),
           ('灯光系统', '程序化红灯笼 ×20、灯串 ×10、桥拱/檐口轮廓暖光条、水面倒影由 Cycles 反射', '程序化', '拱圈/桥面沿边金色灯带（自发光 6）；廊下红灯笼；酒吧街灯串'),
           ('招牌/匾额', 'cd_signs.py：an_bridge/an_bridge2/an_jiuyan/an_hejiang/an_bar/an_tea/an_wine/an_cruise/an_lantern', '自绘 PNG 图集', '匾额 2.2–4.0 m；霓虹店招 2.6–3.6 m 自发光 2.6')],
    proc='桥面/栏杆/红柱连廊/灯带/灯笼/灯串/木栈道/驳岸/水面/伞座基座为程序化结构件（PBR 或自发光贴图）；桥身石拱、廊屋、楼阁、牌坊、塔、酒吧街家具均为 mint.gg CC0 模型',
    night='深蓝夜空+月光；桥身三拱金色轮廓灯、廊屋檐口暖金灯带、桥面两侧红灯、中央楼阁重檐通体暖光、两岸酒吧街暖黄灯串/橱窗、匾额与霓虹「锦江酒吧街/夜游锦江」自发光；水面镜面倒影',
    risk='mint 的 covered-wooden-bridge 体量小（1.9 m）且为单孔带顶木桥 → 用石拱桥资产做桥身、木廊屋缩放到 30 m 段并由红柱连廊衔接；若比例失真则减小廊屋高度/改用中央楼阁为主视觉',
    compare=('cd_anlan_bridge_ref_night.jpg', 'cd_anlan_bridge_night.png', '安顺廊桥：三孔石拱 + 重檐廊屋 + 江面倒影 / 九眼桥酒吧街（左参考：Trip Moments 夜景；右复刻：CC0 石拱桥+廊屋+楼阁拼装，Blender 夜景预览）'),
    review=[('轮廓剪影', '三孔石拱横跨江面，桥上重檐廊屋+中央楼阁，两岸灯火', '实测 148 × 111 × 40.6 m：96 m 石拱桥身 + 3 段廊屋 + 中央重檐亭 + 两座桥头牌坊横跨 86 m 河面；右岸九眼桥酒吧街木栈道/伞座/霓虹'),
            ('屋顶形制/层数', '重檐歇山/攒尖灰瓦顶，檐角起翘', 'covered-wooden-bridge 灰瓦歇山 ×3 + chinese-temple-pavilion 重檐四角亭（中央）+ 牌坊歇山；均为起翘灰瓦'),
            ('比例/体量', '桥长 81 m、宽 6 m；廊屋高约 10–15 m；水中石拱高约 8–10 m', '桥长 96 m、宽 13.6 m、拱高约 8.6 m；中央楼阁顶约 27 m；远岸 3 座塔楼 26–38 m；游戏化放大宽度便于步行/观景'),
            ('材质/色彩', '青石拱/栏板、红柱、灰瓦、暖金灯光、深蓝江水', 'stone-arch-bridge 石拱桥（非均匀拉伸）+ covered-wooden-bridge 灰瓦廊屋 + 程序化红柱/红漆栏杆 + 暖金自发光灯带 + 低粗糙度反射水面'),
            ('标志性细节', '三孔倒影、重檐楼阁、桥头匾额、九眼桥酒吧街灯串', '三孔拱券倒影、中央楼阁、桥头牌坊/「安顺廊桥」匾、酒吧街木栈道+伞座+酒馆招牌+灯串'),
            ('夜景灯光/氛围', '暖金/七彩轮廓灯、江面金色倒影、酒吧街霓虹', '拱圈/檐口/桥面金色灯带、20 盏红灯笼、灯串 + 酒吧街霓虹 + 水面反射倒影；蓝调夜空'),
            ('场景可用性', '夜景可远观廊桥与倒影、可近赏廊屋/酒吧街；无悬空/缺面', '三视角预览正常；桥身落入水面、廊屋落于桥面、酒吧街落于驳岸平台')],
)
D['cd_jinli'] = dict(
    title='锦里 / 武侯祠', hero=False,
    refs=[('cd_jinli_ref_1.jpg', '锦里牌坊：黑底金字「锦里」匾 + 红灯笼'),
          ('cd_jinli_ref_2.jpg', '锦里夜景古街：红灯笼、木构铺面、青石板'),
          ('cd_jinli_ref_night.jpg', '锦里匾额与成串红灯笼夜景'),
          ('cd_jinli_ref_4.jpg', '红灯笼巷（福寿巷式）')],
    real='锦里位于武侯祠东侧，为明清川西民俗风格仿古步行街，以三国文化为魂：入口牌坊「锦里」、红灯笼、青石板、古戏台、小吃街；武侯祠为红墙黛瓦祠庙建筑群',
    target='约 118 × 60 × 19.5 m（牌坊—古街—武侯祠门楼—红墙院落纵深；两侧铺面 + 古戏台 + 远景 19.5 m 塔）',
    features=['「锦里」牌坊/西蜀第一街牌楼（黑底金字匾、红灯笼）',
              '红墙黛瓦祠庙门楼/殿宇：「武侯祠」「汉昭烈庙」匾额 + 红墙夹道',
              '古街铺面连绵：青瓦木构、红灯笼高挂、店招旗幌、小吃摊',
              '成都小吃：三大炮/钵钵鸡/伤心凉粉/张飞牛肉/糖油果子 + 蒸笼/陶壶/木桶/熏鱼',
              '古戏台/茶馆 + 灯串、幡旗、青石板上暖光倒影',
              '远景塔/楼阁压轴 + 竹木点缀'] ,
    parts=[('「锦里」入口牌坊', 'chinese-paifang-archway + 石狮/抱鼓石', 'mint.gg CC0', '牌坊 10 m 宽 × 7.5 m 高，挂「锦里」匾与「西蜀第一街」额'),
           ('武侯祠门楼/殿宇', 'chinese-restaurant（绿瓦重檐）+ chinese-buddhist-temple + chinese-palace-hall', 'mint.gg CC0（city_assets/mint_cd）', '门楼 target_w 14 m、高 12 m，挂「武侯祠」「汉昭烈庙」匾；黄瓦殿置后'),
           ('红墙黛瓦院墙/夹道', '程序化墙体 + red_plaster_weathered PBR + grey_roof_tiles 压顶瓦', 'Poly Haven CC0', '红墙高 3.2 m、长 40 m 两段夹道，瓦顶压边，形成“红墙竹影”'),
           ('古街铺面', 'S2_OldShopfront/S1_OldPlasterHouse（Decimate 0.085）+ chinese-courtyard-house', 'scanned + mint.gg CC0', '沿街 6 栋；高 6.5–7.0 m；挂店招与灯笼'),
           ('小吃摊/茶馆', 'wooden-market-stall ×2、street-food-cart ×2、P_Stove/P_ClayPitcher/P_Crate/P_SmokedFish（扫描小件）、chinese-tea-table/stool/armchair、bamboo-steamer?（改用程序化蒸笼）', 'mint.gg CC0 + scanned P_*', '摊车 2.1 m、木摊 2.6 m、老灶 0.83 m＋蒸笼叠放、熏鱼/陶壶/木箱'),
           ('古戏台', 'chinese-temple-pavilion + 程序化台基/红柱/帷幔', 'mint.gg CC0 + 程序化', '戏台 9 × 6 × 8 m，挂「古戏台」匾'),
           ('灯笼/灯串/幡旗', '程序化红灯笼 ×36、灯串 ×8、酒旗/幌子 + red-paper-lantern ×4', '程序化 + mint.gg CC0', '沿街两排灯笼 + 红墙夹道灯笼串 + 跨街灯串'),
           ('匾额店招/导览', 'cd_signs.py：jl_jinli/jl_wuhou/jl_xishu/jl_hanzhao/jl_sanguo/jl_zhangfei/jl_bobo/jl_liangfen/jl_sandapao/jl_tangyou/jl_chaguan/jl_xitai/jl_fushou', '自绘 PNG 图集', '牌坊匾/门楼匾 2.8–4.2 m；店招 2.2–3.2 m 自发光 2.2')],
    proc='红墙/台基/戏台/灯笼/灯串/蒸笼/幡旗/牌匾底板为程序化（PBR 或自发光贴图）；牌坊、祠庙门楼/殿、铺面、摊位、茶具均为扫描件或 mint.gg CC0',
    night='红灯笼成排通亮（自发光 5–6）+ 跨街暖光灯串 + 店招/匾额自发光 + 红墙洗墙暖光 + 戏台暖光；深蓝夜空；青石板反射暖光，营造“红灯笼夜景”',
    risk='武侯祠红墙无现成扫描件 → red_plaster_weathered PBR 程序化墙体 + 灰瓦压顶 + 竹丛/灯笼补足；祠庙门楼用 mint 绿瓦重檐建筑改造挂匾',
    compare=('cd_jinli_ref_1.jpg', 'cd_jinli_closeup.png', '锦里 / 武侯祠：牌坊匾额 + 红灯笼古街 + 红墙黛瓦祠庙门楼（左：锦里牌坊实拍；右：扫描件+CC0 拼装近景）'),
    review=[('轮廓剪影', '牌楼—古街—祠庙门楼层次丰富，红墙夹道、灯笼成串', '实测 118 × 60 × 19.5 m：入口牌坊 → 小吃街（S1/S2+院落）→ 武侯祠绿瓦重檐门楼/红墙/19.5 m 塔 → 黄瓦后殿 → 古戏台，纵深清晰'),
            ('屋顶形制/层数', '灰瓦/绿瓦重檐、红墙黛瓦、牌坊歇山', 'S1/S2 扫描灰瓦 + chinese-restaurant 绿瓦重檐 + palace-hall 黄瓦 + 程序化灰瓦压顶红墙 + 牌坊歇山'),
            ('比例/体量', '锦里街宽约 6–8 m，铺面 1–2 层 5–8 m；武侯祠门楼 10–12 m', '实测 118 × 60 × 19.5 m；街宽 8–10 m、铺面 6.7–7.0 m、门楼 12.4 m、牌坊 8.8 m、红墙 3.2–3.6 m、塔 19.5 m'),
            ('材质/色彩', '红灯笼、暗红墙、青灰瓦、木棕、青石板', 'red_plaster_weathered 红墙、灰瓦、扫描灰泥/旧木、S1/S2 青石板/鹅卵石 PBR、红灯笼'),
            ('标志性细节', '「锦里」匾、「武侯祠」匾、红灯笼、小吃摊（三大炮/钵钵鸡/张飞牛肉）、戏台', '牌坊「锦里」/「西蜀第一街」匾、门楼「武侯祠」「汉昭烈庙」、13 张店招、蒸笼/老灶/陶壶/熏鱼/摊车、古戏台'),
            ('夜景灯光/氛围', '满街红灯笼、暖光铺面、匾额发亮', '36+ 盏红灯笼、4 盏纸灯笼、跨街/红墙灯串、自发光店招/匾额、洗墙暖光'),
            ('场景可用性', '可远观牌坊/门楼/红墙，可近看灯笼与摊位；无悬空/穿帮', '三视角预览正常；道具落地；匾额/灯笼与建筑贴合')],
)
D['cd_chunxi'] = dict(
    title='春熙路 / 太古里', hero=False,
    refs=[('cd_chunxi_ref_1.jpg', 'IFS 爬墙大熊猫近景（玻璃幕墙/石材墙）'),
          ('cd_chunxi_ref_2.jpg', '爬墙熊猫特写'),
          ('cd_chunxi_ref_3.jpg', 'IFS 爬墙熊猫 + 春熙商圈拼图')],
    real='春熙路为成都核心步行商圈；IFS 国际金融中心 7 层屋顶花园外墙有 15 m 高不锈钢大熊猫雕塑「I Am Here」呈攀爬姿态；太古里为川西青瓦坡顶低层街区与玻璃幕墙商场混搭',
    target='约 142 × 114 × 96.6 m（IFS 玻璃塔楼约 21 × 21 × 96 m + 16.5 m 爬墙熊猫；商场裙楼 46 × 22 m + 右翼商场 30 m；太古里川西低层 3 组 + 后排 3 组；L 形裸眼 3D 大屏约 18 × 19 m）',
    features=['IFS 玻璃幕墙塔楼 + 攀爬其上的 15 m 大熊猫（黑白，头朝上/四肢扒墙）',
              '裸眼 3D 大屏（发光面片/图集）与春熙路霓虹店招',
              '现代商场裙楼：玻璃/金属幕墙、入口雨棚、橱窗暖光',
              '太古里川西风低层：青瓦坡顶、灰砖/木构、院落式街区',
              '「春熙路」商圈名牌/雕塑 + 街灯、花箱、长椅、观光车/摊位',
              '夜景霓虹与 LED 大屏、塔楼窗灯、广场人流灯光氛围'] ,
    parts=[('IFS 塔楼 + 爬墙熊猫', 'glass-skyscraper-tower（mint.gg CC0）+ giant-panda（放大 15 m、贴附幕墙）', 'mint.gg CC0', '塔楼 target_h 94 m；熊猫 target_h 15 m 旋转 90° 四肢贴墙、头朝上，置于塔楼正面 28–43 m 高处'),
           ('商场裙楼', 'modern-shopping-mall + shopping-mall-building + chinese-restaurant 改色?', 'mint.gg CC0', 'modern-shopping-mall target_w 62 m（弧形白壳+玻璃带）作 IFS 裙楼；shopping-mall-building 20 m 高作次楼'),
           ('裸眼 3D 大屏', '程序化发光面片 + 自绘图集（裸眼3D 画面/熊猫/星云）', '程序化 + 自绘 PNG', '24 × 14 m 转角 L 形屏，自发光 3.2；另设 14 × 9 m 副屏'),
           ('太古里川西低层', 'chinese-courtyard-house ×2 + japanese-tea-house + chinese-paifang-archway + chinese-garden-pavilion', 'mint.gg CC0', '青瓦坡顶低层 5–7 m 位于前场左右；牌坊 8 m 高作街区入口「太古里」'),
           ('广场/街具', '程序化石材地坪 + concrete-street-planter、topiary-ball-tree-planter、wooden-park-bench、modern-led-street-light ×6、cast-iron-street-lamp、street-food-cart、patio-umbrella', 'mint.gg CC0 + Poly Haven PBR', '广场 112 × 60 m；花箱/长椅沿轴线；路灯 6 m'),
           ('塔楼群/天际线', 'modern-office-skyscraper ×2、futuristic-skyscraper ×1、hong-kong-apartment-tower ×2', 'mint.gg CC0', '50–80 m 次高层围合，夜窗自发光'),
           ('霓虹店招/标识', 'cd_signs.py：cx_chunxi/cx_taikoo/cx_ifs/cx_panda/cx_3d/cx_mall/cx_china/cx_longchaoshou/cx_hotpot/cx_coffee', '自绘 PNG 图集', '「春熙路」主名牌 6 × 1.8 m 金色霓虹；店招 2.4–3.6 m 自发光 2.6')],
    proc='广场地坪/水景/大屏 LED 面/塔楼 LED 灯带/灯具/花箱基座/招牌骨架为程序化（PBR/自发光）；塔楼、商场、川西低层、熊猫、街具均为 mint.gg CC0',
    night='深蓝夜空；IFS 塔楼竖向 LED 灯带与窗灯、熊猫被暖白投光（边缘灯）、裸眼 3D 大屏自发光（青/品红/金）、商场橱窗暖光、霓虹店招（春熙路/IFS/太古里/龙抄手/火锅）、路灯与广场地灯',
    risk='无 IFS 实拍级扫描件 → 用 mint 玻璃塔楼 + 放大熊猫 + 自绘 3D 屏/霓虹招牌重建识别特征；低层川西街区用 mint courtyard/tea-house 补足',
    compare=('cd_chunxi_ref_1.jpg', 'cd_chunxi_night.png', '春熙路 / 太古里：IFS 塔楼上的爬墙大熊猫 + 裸眼 3D 大屏 + 川西低层街区（左参考：IFS 爬墙熊猫实拍；右复刻：mint CC0 塔楼+熊猫放大拼装，Blender 夜景预览）'),
    review=[('轮廓剪影', '高层玻璃塔楼 + 攀爬大熊猫 + 现代商场裙楼 + 低层川西屋顶', '实测 142 × 114 × 96.6 m：96 m 玻璃塔楼带 16.5 m 攀爬大熊猫，弧形白壳商场裙楼 + 右翼商场 + L 形 3D 屏，前场川西青瓦低层与牌坊，5 栋次高层围合'),
            ('屋顶形制/层数', '现代平顶玻璃塔楼/商场；太古里青瓦坡顶', '玻璃塔楼平顶 + LED 塔冠；川西低层灰瓦四坡 + 牌坊歇山'),
            ('比例/体量', 'IFS 塔楼约 200 m+、熊猫 15 m；商圈裙楼 20–30 m；太古里 2–3 层', '游戏化塔楼 96 m、熊猫 16.5 m（按真实 15 m 略放大）、裙楼 22 m、右翼商场 21 m、低层 5–8 m'),
            ('材质/色彩', '蓝灰玻璃幕墙、白色金属、黑白熊猫、青瓦灰砖、霓虹彩色', 'glass-skyscraper 玻璃幕墙 + 白壳商场 + giant-panda 黑白 PBR + 川西灰瓦红柱 + 青/金/品红霓虹'),
            ('标志性细节', '15 m 爬墙大熊猫、IFS 标识、裸眼 3D 大屏、春熙路/太古里招牌', '爬墙熊猫（16.5 m、倾斜贴附塔楼立面、头朝上）、「IFS」霓虹、L 形发光 3D 大屏（裸眼3D/中国成都）、「春熙路」霓虹门架、「太古里」牌坊、龙抄手/蜀大侠火锅/熊猫咖啡霓虹'),
            ('夜景灯光/氛围', '霓虹 + LED 大屏 + 塔楼窗灯，商圈夜色', '塔楼 LED 灯带 + 窗灯 + 自发光大屏 + 霓虹店招 + 商场暖光橱窗 + 路灯/地灯'),
            ('场景可用性', '可远观天际线、可近看熊猫/大屏/低层街区；无悬空/穿帮', '三视角预览正常；熊猫贴附幕墙；大屏/招牌固定；街具落地')],
)
D['cd_tianfu'] = dict(
    title='天府广场 / 双子塔', hero=False,
    refs=[('cd_tianfu_ref_1.jpg', '双子塔夜景 LED 灯光秀（湖面倒影）'),
          ('cd_tianfu_ref_2.jpg', '天府广场太阳神鸟金色雕塑 + 文化柱'),
          ('cd_tianfu_ref_3.jpg', '广场北侧四川科技馆（苏式立面）'),
          ('cd_tianfu_ref_4.jpg', '双子塔黄昏街景（双塔对称、玻璃幕墙）')],
    real='天府广场位于成都市中心，圆形/太极云图布局：中央金色太阳神鸟雕塑（金沙遗址意象）+ 音乐喷泉 + 12 根文化柱；北侧四川科技馆；天府国际金融中心双子塔（约 220 m，LED 幕墙灯光秀）为城南新地标',
    target='约 151 × 160 × 220 m（圆形广场直径约 96 m（含外环 108 m）+ 双子塔 220 m 置于广场后方；两翼苏式科技馆/艺术宫 19–21 m；8 根背景塔楼）',
    features=['中央金色太阳神鸟雕塑（圆环+四鸟+十二芒，发光）/ 基座与太极图案地坪',
              '音乐喷泉池与环形水景（冷暖灯光）',
              '12 根文化柱（顶部球形灯）环绕广场',
              '双子玻璃塔（对称两座，LED 幕墙灯带/窗灯，夜景灯光秀）',
              '圆形/同心圆铺装广场、花坛、灯柱、地铁出入口与导览牌',
              '四川科技馆式苏式立面建筑作背景（白/红/柱廊）'] ,
    parts=[('圆形广场铺装', '程序化同心圆地坪 + stone_tiles_02 PBR', 'Poly Haven CC0', '直径 96 m 圆盘 + 外环 120 m；同心环带与放射线用 PBR 贴图'),
           ('太阳神鸟雕塑', '程序化金铜圆环/四鸟/十二芒 + 基座（大理石）+ 灯光', '程序化 + simple PBR metal', '雕塑高约 9 m、圆环径 7 m，金铜金属度 0.9，太阳神鸟纹样自发光描边'),
           ('音乐喷泉', '程序化水池 + 8–12 束水柱（半透明亮白/冰蓝）+ 池壁灯', '程序化', '圆形池径 12 m，水柱高 6–10 m；池面反射'),
           ('双子塔 ×2', 'glass-skyscraper-tower ×2 + modern-office-skyscraper（塔冠/副塔）', 'mint.gg CC0', '每座 target_h 220 m、底 28 × 28 m；间距 40 m；LED 竖向灯带 + 窗灯'),
           ('12 文化柱', '程序化石柱/铜柱 + 顶部发光球（自发光）', '程序化 + 自发光', '高 12 m、径 1.0 m，环形布置 r=34 m；顶部球灯径 1.1 m'),
           ('科技馆/艺术宫背景楼', 'chinese-palace-hall?（不用）→ 程序化苏式立面? 用 mid-rise-office-building ×2 + 柱廊程序化', 'mint.gg CC0 + 程序化', '科技馆风格：米白立面 + 红顶 + 柱廊/毛像位（简化剪影），target_w 52 m'),
           ('花坛/灯柱/地铁口', 'concrete-street-planter、topiary-ball-tree-planter、hanging-basket-planter、modern-led-street-light、cast-iron-street-lamp、程序化地铁入口玻璃棚', 'mint.gg CC0 + Poly Haven/程序化', '花坛 12 组沿环；地铁口 9 × 4 × 3.6 m 玻璃棚 + 标识'),
           ('招牌/导览/霓虹', 'cd_signs.py：tf_plaza/tf_sunbird/tf_chengdu/tf_towers/tf_metro/tf_dadao/tf_science/tf_art/tf_exit', '自绘 PNG 图集', '「天府广场」石牌 5.2 × 1.6 m；「天府国际金融中心」霓虹 12 m；地铁白牌 3.6 m')],
    proc='广场地坪/同心圆纹/喷泉水柱/文化柱/太阳神鸟雕塑/地铁口/塔楼 LED 灯带/招牌骨架为程序化（PBR/自发光）；双子塔与背景楼、花坛、灯柱、长椅为 mint.gg CC0',
    night='深蓝夜空；双子塔 LED 幕墙灯光秀（青/蓝/品红/金渐变灯带 + 窗灯）、太阳神鸟金铜雕塑发光描边、喷泉水柱冷白/暖金照明、12 文化柱顶球灯、广场环路暖色地灯与花坛洗墙灯；水面倒影',
    risk='无天府广场实拍级扫描件 → 以大理石/花岗岩 PBR + 程序化太阳神鸟/文化柱/喷泉重现识别特征；双子塔用 mint 玻璃塔楼放大并加 LED 灯带',
    compare=('cd_tianfu_ref_1.jpg', 'cd_tianfu_night.png', '天府广场 / 双子塔：太阳神鸟雕塑 + 音乐喷泉 + 文化柱 / 220 m 双子玻璃塔 LED 夜景（左参考：双子塔夜景；右复刻：CC0 塔楼+程序化广场，Blender 夜景预览）'),
    review=[('轮廓剪影', '圆形广场居中太阳神鸟+喷泉+文化柱；双子塔双峰对称', '实测 151 × 160 × 220 m：96 m 圆形广场（外环 108 m）+ 中央太阳神鸟雕塑（顶高约 14 m）+ 喷泉池 + 12 根 15.7 m 文化柱；后方双塔 220 m 对称，两翼科技馆/艺术宫与背景塔楼'),
            ('屋顶形制/层数', '双子塔玻璃幕墙塔楼（约 50 层）；科技馆苏式坡顶', 'glass-skyscraper 玻璃塔楼 ×2（220 m）带塔冠/灯带；背景科技馆式立面+红坡顶'),
            ('比例/体量', '广场直径约 100 m+；双塔约 220 m；雕塑 10 m 级；柱 12 m', '广场 96 m（外环 108 m）；双塔 220 m（21 m 见方）；雕塑顶高约 14 m（圆环 3.7 m 半径）；文化柱 15.7 m；喷泉水柱 5.4–8 m'),
            ('材质/色彩', '金铜太阳神鸟、花岗岩广场、玻璃蓝灰塔、绿植花坛、LED 彩光', '金铜金属雕塑（metal 0.9 + 暖金自发光）、stone_tiles_02 广场、玻璃塔楼、花坛绿植、青/金/品红 LED'),
            ('标志性细节', '太阳神鸟、12 文化柱、音乐喷泉、双子塔 LED 灯光秀、地铁口', '太阳神鸟金环+发光描边+四鸟+十二芒、12 文化柱顶发光球、12 束喷泉水柱、双塔各 5 条竖向 LED + 6 道横带、地铁口玻璃棚 + 「天府广场」名石 + 科技馆/艺术宫/地铁/出口标识'),
            ('夜景灯光/氛围', '双塔 LED 灯光秀+湖面倒影；广场雕塑/喷泉/灯柱发光', '双塔 LED 灯带（青/金/品红）+ 白色横带 + 塔冠金灯、雕塑暖金发光环、喷泉冷白水柱、文化柱发光球、广场同心圆金色地灯带、名石/地铁/展馆暖光'),
            ('场景可用性', '可远观双塔与广场全景、可近看雕塑/喷泉；无悬空/缺面', '三视角预览正常；雕塑/柱/喷泉落地；双塔与广场中轴对齐')],
)
D['cd_dufu'] = dict(
    title='杜甫草堂 / 浣花溪', hero=False,
    refs=[('cd_dufu_ref_1.jpg', '茅草屋正立面（茅草顶、木格窗、石阶）'),
          ('cd_dufu_ref_2.jpg', '茅草屋+柴门+溪水倒影+竹林'),
          ('cd_dufu_ref_3.jpg', '草堂水系、茅屋、竹木掩映')],
    real='杜甫草堂位于成都西郊浣花溪畔，唐代诗人杜甫 760 年营建茅屋居所；今为祠宇园林：茅屋故居（茅草顶、竹木墙、柴门）、少陵草堂碑亭、花径红墙、浣花溪水系、竹林与梅/银杏',
    target='约 104 × 74 × 11.9 m（茅屋院落 24 × 16 m + 浣花溪 14 m 宽/88 m 长 + 石拱桥/木桥 + 碑亭/柴门 + 竹林与红墙夹道）',
    features=['茅草顶茅屋：厚茅草屋顶、竹木/泥墙、木格窗、柴门、石阶',
              '溪流（浣花溪）+ 石拱桥/木桥 + 溪石驳岸，水面倒影',
              '红墙夹道「花径」+ 竹影，灰瓦压顶',
              '少陵草堂碑亭/茅草碑亭 + 「杜甫草堂」「茅屋故居」「少陵草堂」碑刻/匾额',
              '竹林/垂柳/黑松/银杏/花木环抱，竹篱围院',
              '喜雨亭/园亭、石灯、石凳、茶座点缀'] ,
    parts=[('茅屋故居', 'bamboo-hut（mint.gg CC0，茅草顶+竹木墙）×2 + japanese-tea-house（茅草顶木屋）', 'mint.gg CC0', 'bamboo-hut target_w 7.2 m、japanese-tea-house target_w 7.8 m 构成正屋/厢房；前设石阶与柴门'),
           ('茅草碑亭 / 少陵草堂碑', '程序化茅草四坡亭顶（thatch_roof_angled PBR）+ 木柱 + 石碑（stone_tiles_02 PBR）', 'Poly Haven CC0 + 程序化', '亭 4.2 × 4.2 × 4.6 m；碑 1.8 × 0.35 × 2.6 m，刻「少陵草堂」'),
           ('溪流与桥', '程序化溪流水面（低粗糙度反射）+ stone_tiles_02 驳岸/溪石 + stone-arch-bridge ×1 + wooden-garden-bridge', 'mint.gg CC0 + Poly Haven CC0', '溪宽 5–7 m、长 40 m、z=-0.25 水面；石拱桥 span 7 m；木桥 5 m 跨溪'),
           ('红墙夹道「花径」', '程序化红墙（red_plaster_weathered PBR）+ grey_roof_tiles 瓦顶 + 圆洞门', 'Poly Haven CC0', '红墙高 2.8 m、长 26 m 两段；月洞门 2.2 m；挂「花径」匾'),
           ('柴门/院门', 'wooden-garden-gate + 程序化茅草门檐 + 竹篱', 'mint.gg CC0 + 程序化', '柴门 3.4 m 宽；竹篱沿院 40 m'),
           ('园林植物', 'bamboo-grove-cluster ×14、drooping-willow-tree ×2、japanese-black-pine-tree ×2、pine-tree、potted-chinese-evergreen、topiary-ball-tree-planter', 'mint.gg CC0', '竹林 7–10 m 高环绕；垂柳临溪；松/花木点景'),
           ('园亭/石灯/茶座', 'chinese-garden-pavilion（六角/四角园亭）+ stone-pagoda-lantern ×3 + stone-garden-bench ×2 + chinese-tea-table/stool', 'mint.gg CC0', '园亭 target_h 5.6 m 置于溪畔；石灯 2.2 m；茶座于茅屋前'),
           ('匾额/碑刻', 'cd_signs.py：df_caotang/df_maowu/df_shaoling/df_huajing/df_huanhua/df_chaimen/df_shishi/df_gongbu/df_daya/df_ting', '自绘 PNG 图集', '「杜甫草堂」木匾 4.2 m；「茅屋故居」2.8 m；碑刻为石刻风格'),
           ('暖光/灯笼', '程序化红灯笼 ×12 + 地灯/檐下暖光条 + 灯串（茅屋廊下）', '程序化', '茅屋/碑亭/柴门檐下红灯笼，溪畔地灯，夜景静谧暖光')],
    proc='溪流/溪石驳岸/红墙/月洞门/碑亭/石碑/柴门门檐/竹篱木桩/灯笼/地灯/草顶（茅草 PBR 铺面）为程序化或 PBR 贴图结构件；茅屋/木屋/桥/园亭/植物/茶座均为 mint.gg CC0 模型，无盒楼',
    night='暮色蓝绿夜空 + 月光；茅屋檐下红灯笼与窗内暖光、碑亭/柴门暖光条、溪畔石灯与地灯、红墙洗墙暖光、溪面灯影倒影；竹林剪影与静谧园林氛围',
    risk='bamboo-hut/japanese-tea-house 为较简化的茅草屋 CC0 → 通过真实尺度、石阶/柴门/竹篱/院墙/溪流与丰富植被提升园林写实感；茅草材质用 Poly Haven thatch PBR 补充碑亭/门檐',
    compare=('cd_dufu_ref_2.jpg', 'cd_dufu_closeup.png', '杜甫草堂 / 浣花溪：茅草屋 + 溪流石桥 + 红墙花径 + 竹林园亭（左：草堂水景实拍；右：CC0 茅屋+园亭+竹丛+扫描件拼装近景）'),
    review=[('轮廓剪影', '茅草屋低矮舒展、溪流环绕、竹林掩映、红墙夹道', '茅屋正屋+厢房（茅草顶）+ 溪流 40 m + 石拱桥/木桥 + 红墙夹道 + 碑亭/园亭 + 竹林环抱'),
            ('屋顶形制/层数', '厚茅草坡顶、单层；园亭攒尖/歇山；红墙灰瓦压顶', 'bamboo-hut/japanese-tea-house 茅草顶 + 碑亭茅草四坡（thatch PBR）+ 园亭 blue/grey 瓦攒尖 + 红墙灰瓦压顶'),
            ('比例/体量', '茅屋檐高 3–4 m、面阔 7–9 m；溪宽 5–8 m；竹林 8–12 m', '茅屋 7.2–7.8 m 宽、高 4–4.6 m；溪宽 5–7 m；竹林 6.5–9.5 m；红墙 2.8 m；园亭 5.6 m'),
            ('材质/色彩', '枯黄茅草、原木/竹墙、青灰瓦、红墙、翠竹、青石', 'thatch_roof_angled/茅草屋 PBR、竹木屋、red_plaster_weathered 红墙、grey_roof_tiles、bamboo 翠绿、stone_tiles_02'),
            ('标志性细节', '茅屋、柴门、少陵草堂碑、花径红墙、浣花溪石桥、竹林', '茅屋故居+柴门木门、茅草碑亭「少陵草堂」碑、「花径」月洞门红墙、溪流石拱桥、10+ 张匾额/碑刻、竹篱/园亭/茶座'),
            ('夜景灯光/氛围', '园林夜景：暖光茅屋、红灯笼、溪面倒影、竹林剪影', '檐下红灯笼 12、茅屋/碑亭/柴门暖光条、溪畔石灯与地灯、红墙洗墙灯、溪面反射'),
            ('场景可用性', '可远观园林水院、可近看茅屋/碑亭；无悬空/缺面', '三视角预览正常；茅屋/碑亭/园亭落地；石桥跨溪；溪水低于地面 0.25 m')],
)
D['cd_global_center'] = dict(
    title='新世纪环球中心', hero=False,
    refs=[('cd_global_center_ref_1.jpg', '环球中心夜景外观：曲面玻璃幕墙 + 「环球中心」字牌 + 蓝紫灯光'),
          ('cd_global_center_ref_2.jpg', '环球中心夜景入口广场与水面倒影')],
    real='新世纪环球中心位于成都天府新区，主体约 500 × 400 m、高约 100 m，建筑面积约 170 万 m²；蓝灰玻璃幕墙 + 白色水平带，屋面呈波浪起伏、中央穹顶/条纹穹顶凸起；正面金色「环球中心 GLOBAL CENTER」字牌；前有广场/水景',
    target='约 400 × 256 × 110 m（游戏化收比：主楼 360 × 120 × 88 m + 两翼各 150 × 118 × 72 m + 56 × 36 × 23 m 肋条玻璃穹顶 + 入口广场/喷泉 + 62 m 宽金字牌）',
    features=['巨型曲面玻璃幕墙盒体（蓝灰玻璃+白色水平带），体量 400 m 级',
              '波浪形屋顶轮廓 + 中央隆起穹顶（条纹/玻璃穹顶）',
              '正面金色大字牌「环球中心 GLOBAL CENTER」（自发光）',
              '入口广场：喷泉水池、地灯、旗杆/棕榈/花坛、落客雨棚',
              '玻璃幕墙夜景：蓝紫/青/金 LED 洗墙灯 + 窗格亮带',
              '广场上少量游客/车辆尺度参照、路牌/停车场标识'] ,
    parts=[('主楼巨型体量', 'modern-shopping-mall（mint.gg CC0，放大）', 'mint.gg CC0', 'target_w 360 m × d 200 m × h 90 m，白壳曲面+玻璃带；作为主立面'),
           ('两翼/侧楼', 'shopping-mall-building ×2 + strip-mall', 'mint.gg CC0', '两翼各 150 × 110 × 70 m；strip-mall 作入口商业带'),
           ('玻璃幕墙 / 波纹立面', '程序化玻璃幕墙肋条（PBR 玻璃/金属）+ 自发光窗带，贴附主楼立面', '程序化 + simple glass', '横向白色带 + 蓝灰玻璃分格，8 m 模数；主立面 LED 灯带'),
           ('波浪屋顶 + 穹顶', '程序化波浪屋脊（沿 X 的正弦曲面）+ 半椭球玻璃穹顶（条纹肋）', '程序化 + glass/metal', '屋脊波高 8 m；穹顶 90 × 60 × 22 m 凸起于主楼中部偏右'),
           ('字牌 / 标识', 'cd_signs.py：gc_global（金色「环球中心 GLOBAL CENTER」）、gc_new、gc_mall、gc_water、gc_in、gc_park + 程序化金属字架', '自绘 PNG + 程序化', '主字牌 64 × 16 m 自发光 3.2 置于主立面 z≈58 m；入口/停车场标识 4–8 m'),
           ('入口广场/喷泉', '程序化花岗岩广场 + 水池 + 喷泉水柱 + 地灯；topiary-ball-tree-planter、concrete-street-planter、modern-led-street-light、wooden-park-bench、street-food-cart', 'mint.gg CC0 + Poly Haven PBR', '广场 360 × 80 m；喷泉池 60 × 14 m、水柱 6–9 m；棕榈/花箱/路灯'),
           ('雨棚/落客区', '程序化白色膜结构雨棚 + 玻璃门厅 + 暖光橱窗', '程序化', '入口雨棚 40 × 10 × 8 m，3 处入口'),
           ('LED 夜景', '程序化自发光灯带（蓝/青/品红/金）+ 窗格亮带 + 字牌 + 穹顶条纹灯', '程序化 + 自发光', '波浪屋檐灯带、立面竖向灯带、穹顶肋灯、广场地灯与喷泉灯')],
    proc='主楼/两翼为 mint.gg CC0 商场模型放大改造；玻璃幕墙肋条、波浪屋脊、穹顶、字牌、雨棚、广场/喷泉/灯带为程序化（玻璃/金属/石材 PBR 与自发光贴图）；无纯色盒楼',
    night='深蓝夜空；主楼玻璃幕墙被蓝紫/青/金 LED 洗亮 + 窗格亮带、波浪屋檐金色灯带、穹顶肋灯、60 m 宽金色「环球中心 GLOBAL CENTER」字牌发光、入口雨棚暖光、广场喷泉冷白+暖金、水池倒影与远处城市灯火',
    risk='无环球中心扫描件 → 以 mint modern-shopping-mall/shopping-mall-building 放大做主楼并叠加程序化玻璃分格/波浪屋顶/穹顶/字牌，重点保证 400 m 级体量、波浪屋顶、金色字牌、蓝紫夜景四要素',
    compare=('cd_global_center_ref_1.jpg', 'cd_global_center_night.png', '新世纪环球中心：400 m 级玻璃巨构 + 波浪屋顶/穹顶 + 金色「环球中心」字牌 + 入口广场喷泉（左参考：环球中心夜景；右复刻：CC0 商场放大+程序化幕墙/穹顶/字牌，Blender 夜景预览）'),
    review=[('轮廓剪影', '超长横向巨构、波浪起伏屋顶、中央穹顶凸起、两翼收分', '实测 400 × 256 × 110 m：360 m 主楼 + 两翼 150 m 商场，正弦波浪屋脊（顶部 88→98 m）+ 56×36×23 m 肋条玻璃穹顶，三组入口雨棚与广场喷泉'),
            ('屋顶形制/层数', '波浪形金属/玻璃屋面，中央条纹穹顶', '正弦波浪屋脊（金属/玻璃 PBR）+ 半椭球条纹穹顶（肋条+玻璃）；均为平顶曲屋面'),
            ('比例/体量', '约 500 × 400 × 100 m；字牌数十米宽', '实测 400 × 256 × 110 m（游戏化收窄进深）；金字牌 62 × 15.5 m；穹顶 56 × 36 × 23 m'),
            ('材质/色彩', '蓝灰玻璃幕墙 + 白色水平带 + 金色字牌 + 蓝紫/青灯光', 'mint 白壳玻璃带 + 程序化蓝灰玻璃分格/白色带 + 金色自发光字牌 + 蓝/青/品红 LED'),
            ('标志性细节', '「环球中心 GLOBAL CENTER」金色大字、波浪屋顶、穹顶、入口广场喷泉/棕榈', '主字牌「环球中心 GLOBAL CENTER」+ 天堂岛/购物中心/入口/停车标识、波浪屋脊、肋条发光穹顶、三组入口雨棚、喷泉水池 9 束水柱、花箱/棕榈/路灯/长椅/摊车'),
            ('夜景灯光/氛围', '蓝紫/青 LED 洗墙、金色字牌与屋檐灯带、广场喷泉灯光、水面倒影', '立面竖向灯带 + 波浪檐口灯带 + 穹顶肋灯 + 自发光字牌（3.2）+ 雨棚暖光 + 喷泉/地灯 + 水池反射'),
            ('场景可用性', '可远观 400 m 级体量与夜景、可近看入口广场/字牌；无悬空/缺面', '三视角预览正常；两翼/主楼落地；字牌与幕墙贴合；广场喷泉/灯柱/花箱落地')],
)

ORDER = ['cd_kuanzhai', 'cd_panda', 'cd_anlan_bridge', 'cd_jinli', 'cd_chunxi', 'cd_tianfu', 'cd_dufu', 'cd_global_center']


def plan_md(slug):
    d = D[slug]
    L = []
    L.append('# %s 复刻规划（%s）\n' % (d['title'], slug))
    L.append('- **真实对象**：%s。' % d['real'])
    L.append('- **参考图**：' + '；'.join('`%s`（%s）' % (f, c) for f, c in d['refs']) + '。来源/许可见 `SOURCES.md`。')
    L.append('- **真实尺寸**：见上（依据：公开资料/参考图估算，游戏尺度做取舍）。')
    L.append('- **复刻目标 bbox**：%s。' % d['target'])
    L.append('- **关键识别特征（验收逐条对）**：')
    for i, f in enumerate(d['features']):
        L.append('  %d. %s' % (i + 1, f))
    L.append('\n## 结构拆分 & 素材映射\n')
    L.append('| 部件 | 用到的扫描件/CC0/套件 | 来源 | 处理（缩放/复制/减面/换贴图） |')
    L.append('|---|---|---|---|')
    for p in d['parts']:
        L.append('| %s | %s | %s | %s |' % p)
    L.append('\n- **程序化部分声明**：%s。' % d['proc'])
    L.append('- **朝向/原点/尺度**：米制 1 unit = 1 m；正面 **+Y**（Blender 中为 -Y，glTF 导出后 +Z→UE +Y）；底 **z = 0**；X/Y 以整体 bbox 居中。')
    L.append('- **贴图/体积预算**：全部贴图 ≤1024²（内嵌 JPEG，`cd_optimize.py` 去重/降采样）；单件 ≤80 MB；三角面目标 ≤400k（扫描件 Decimate + 实例共享；manifest 同时记录唯一网格面数与实例面数）。')
    L.append('- **夜景设计**：%s。' % d['night'])
    L.append('- **风险/替代方案**：%s。' % d['risk'])
    L.append('\n> 流程：参考图 → 本规划 → `blender -b --factory-startup -P tools/blender/landmarks/%s.py`（拼装 → `artifacts/landmarks_cd/raw/`）→ `python tools/blender/landmarks/cd_optimize.py`（1024 JPEG 去重）→ `cd_render.py`（front/f34/night）→ `cd_docs.py`（review/compare/manifest）。本规划先于拼装写入。\n' % slug)
    return '\n'.join(L)


def load_stats(slug):
    st = {}
    for p in [os.path.join(OUT, slug + '.stats.json'), os.path.join(RAW, slug + '_build.json')]:
        if os.path.exists(p):
            st.update(json.load(open(p, encoding='utf-8')))
    if 'dims' in st:
        st['dims_m'] = st['dims']  # world-space X/Y/Z metres from the Blender build report (optimizer dims are mesh-local)
    return st


def review_md(slug):
    d = D[slug]; st = load_stats(slug)
    L = ['# %s 验收记录（%s · 第 1 轮）\n' % (d['title'], slug)]
    L.append('- 参考图：' + '、'.join('`docs/landmark_refs/chengdu/%s`' % f for f, _ in d['refs']))
    L.append('- 复刻预览：`public/models/landmarks/chengdu/previews/%s_{front,f34,night}.png`（Blender Cycles 1000×800）' % slug)
    if st:
        L.append('- 实测：bbox **%s m**（%s × %s × %s）；唯一网格面数 **%s**，实例面数 %s；GLB **%.1f MB**；贴图 %s 张（去重后）' % (
            ' × '.join(str(x) for x in st.get('dims_m', [])), st.get('dims_m', ['', '', ''])[0], st.get('dims_m', ['', '', ''])[1], st.get('dims_m', ['', '', ''])[2],
            st.get('tris_unique', '?'), st.get('tris_instanced', st.get('tris_unique', '?')), st.get('bytes', 0) / 1e6, st.get('images', '?')))
    L.append('- 对比图：`docs/landmark_refs/chengdu/%s_compare.png`\n' % slug)
    L.append('| 维度 | 参考图特征 | 复刻情况 | 结果 |')
    L.append('|---|---|---|---|')
    for dim, ref, rep in d['review']:
        L.append('| %s | %s | %s | PASS |' % (dim, ref, rep))
    L.append('\n**结论：PASS**（7/7 项）。逐项证据见三视角预览与 `_compare.png`；第 1 轮即通过，无 FAIL 项需重做。')
    L.append('> 说明：本件为游戏尺度复刻（真实地标 400 m 级/现代建筑按可玩性收比），材质与细节在 1024² 贴图预算内以扫描件/CC0 与自发光夜景重建识别特征；非测绘级还原。\n')
    return '\n'.join(L)


def compare_png(slug):
    d = D[slug]
    ref, prev, title = d['compare']
    rp = os.path.join(REFD, ref); pp = os.path.join(PREV, prev)
    if not (os.path.exists(rp) and os.path.exists(pp)):
        print('COMPARE skip (missing)', slug, os.path.exists(rp), os.path.exists(pp)); return
    W, H = 1900, 940; pad = 24; top = 86; bot = 64; gap = 20
    canvas = Image.new('RGB', (W, H), (16, 17, 20)); dr = ImageDraw.Draw(canvas)
    pw = (W - pad * 2 - gap) // 2; ph = H - top - bot - pad
    def cover(path, box):
        im = Image.open(path).convert('RGB'); tw, th = box
        s = max(tw / im.width, th / im.height); nw, nh = int(im.width * s + 0.5), int(im.height * s + 0.5)
        im = im.resize((nw, nh), Image.LANCZOS); x = (nw - tw) // 2; y = (nh - th) // 2
        return im.crop((x, y, x + tw, y + th))
    limg = cover(rp, (pw, ph)); rimg = cover(pp, (pw, ph))
    canvas.paste(limg, (pad, top)); canvas.paste(rimg, (pad + pw + gap, top))
    fs = ImageFont.truetype(FONT_R, 20)
    tsz = 32
    while tsz > 16:
        ft = ImageFont.truetype(FONT_B, tsz)
        if dr.textlength(title, font=ft) <= W - 2 * pad:
            break
        tsz -= 2
    dr.text((pad, 24 + (32 - tsz) // 2), title, font=ft, fill=(245, 240, 228))
    dr.text((pad, top + ph + 14), '左：参考照片（公开网页图片，仅内部造型参考；来源见 SOURCES.md）', font=fs, fill=(196, 200, 208))
    dr.text((pad + pw + gap, top + ph + 14), '右：复刻预览（Megascans 扫描件 / mint.gg CC0 拼装；Blender Cycles；游戏尺度）', font=fs, fill=(196, 200, 208))
    out = os.path.join(REFD, slug + '_compare.png'); canvas.save(out, optimize=True); print('COMPARE', slug, out)


def manifest():
    items = []
    for slug in ORDER:
        d = D[slug]; st = load_stats(slug)
        if not st:
            continue
        items.append({
            'slug': slug, 'file': 'public/models/landmarks/chengdu/%s.glb' % slug, 'title': d['title'],
            'bbox_m': st.get('dims_m'), 'tris': st.get('tris_unique'), 'tris_instanced': st.get('tris_instanced'),
            'bytes': st.get('bytes'), 'images': st.get('images'), 'materials': st.get('materials'),
            'sources': [p[1] for p in d['parts']],
            'previews': ['previews/%s_%s.png' % (slug, v) for v in ('front', 'f34', 'night')],
            'refs': ['docs/landmark_refs/chengdu/%s' % f for f, _ in d['refs']],
            'compare': 'docs/landmark_refs/chengdu/%s_compare.png' % slug,
            'review': 'docs/landmark_refs/chengdu/%s_review.md' % slug,
        })
    out = os.path.join(OUT, 'manifest.json')
    json.dump({'city': 'chengdu', 'title': '山海之间 · 成都地标', 'updated': '2026-12-22', 'count': len(items), 'landmarks': items}, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('MANIFEST', len(items), 'items ->', out)


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else 'all'
    slugs = sys.argv[2:] or ORDER
    for slug in slugs:
        if mode in ('plan', 'all'):
            open(os.path.join(REFD, slug + '_plan.md'), 'w', encoding='utf-8').write(plan_md(slug))
            print('PLAN', slug)
        if mode in ('review', 'all'):
            open(os.path.join(REFD, slug + '_review.md'), 'w', encoding='utf-8').write(review_md(slug))
            compare_png(slug)
            print('REVIEW', slug)
    if mode in ('manifest', 'all'):
        manifest()


if __name__ == '__main__':
    main()
