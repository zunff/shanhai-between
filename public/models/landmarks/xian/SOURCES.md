# 西安地标（landmark/xian/*）— 素材来源 / 许可 / 拼装说明

> 生成：`tools/blender/landmarks/xa_*.py`（Blender 4.5 + 工作区 Python/Pillow 预处理）。成品 GLB 已内嵌全部贴图（≤1024²，JPEG），不依赖外部文件。参考图与验收见 `docs/landmark_refs/xian/`。
> 口径：真实城市名 + 真实地标；项目暂不售卖、仅作原型，商业发行前需复核图像/建筑版权。

## 1. 外部素材登记

| 素材 | 原始位置（不入库） | 来源 / 作者 / 许可 | 用途 |
|---|---|---|---|
| Poly Haven PBR 1k：`brick_wall_13`（灰褐砖）、`brick_pavement_02`（石板铺地）、`roof_tiles_14`（青灰瓦）、`granite_tile`、`stone_wall_04`、`dark_wood`、`dark_wooden_planks`、`brown_mud_dry`、`brown_mud_02`、`clay_plaster` | `artifacts/m4_pool/ph/`（`artifacts/m4_pool/dl_polyhaven.py`） | Poly Haven，CC0，https://polyhaven.com/a/brick_wall_13 等 | 真实 PBR 贴图：城墙/砖塔/广场/木构/黄土坑壁/屋面 |
| mint.gg `chinese-palace-hall`（重檐大殿，19,066 tris，CC0） | `artifacts/m4_pool/mint_xian/chinese-palace-hall.glb` | mint.gg，CC0，https://mint.gg/free-3d-models/chinese-palace-hall | 重着色 `artifacts/m4_pool/xa_tex/palace_hall_xian.glb`：黄琉璃瓦→灰绿琉璃瓦、汉白玉→青灰石、红柱/青绿彩画保留；用于永宁门城楼/箭楼、钟楼/鼓楼楼阁、唐街 |
| mint.gg `chinese-paifang-archway`（牌坊，CC0） | `artifacts/m4_pool/mint_xian/chinese-paifang-archway.glb` | mint.gg，CC0，https://mint.gg/free-3d-models/chinese-paifang-archway | 重着色 `paifang_xian.glb`（灰绿瓦/朱柱/青石）：回民街牌坊、唐街 |
| mint.gg `terracotta-warrior-statue`、`ancient-chinese-warrior`、`chinese-emperor`（CC0） | `artifacts/m4_pool/mint_xian/` | mint.gg，CC0 | 重着色为陶土色（`terracotta_clay.glb` / `ancient_warrior_clay.glb` / `emperor_clay.glb`）：兵马俑阵列 |
| mint.gg `red-paper-lantern`、`stone-pagoda-lantern`、`wooden-market-stall`、`street-food-kiosk`、`chinese-restaurant`、`ancient-chinese-house` 等 | `artifacts/m4_pool/mint_xian/`、`artifacts/ue/asset_research/bld/` | mint.gg，CC0 | 夜市灯笼/摊位/唐街店屋（按需） |
| Fab `terracotta_warrior_pixol3d.glb` | `artifacts/fab_m4/terracotta_warrior_pixol3d.glb` | Fab / Pixol3d，CC-BY（lead 用登录 Edge 下载） | 兵马俑主俑（重着色陶土） |
| Fab `stone_carved_lion_tingtingyang_glb.zip` | `artifacts/fab_m4/` | Fab / tingtingyang，免费 Standard License | 石狮（城墙/钟鼓楼/博物院入口） |
| 旧自建套件 `ARCH_*`：`ARCH_Pagoda_Finial`（鎏金塔刹）、`ARCH_StoneLion`、`ARCH_Lantern_Red`、`ARCH_LanternPost`、`ARCH_Railing_Meirenkao`、`ARCH_Steps_Stone`、`ARCH_Column_Round`、`ARCH_Bracket_Dougong` 等 | `public/models/architecture/kit/`（仓库内，自建程序化模型+自生成贴图） | 项目自建套件（`tools/blender/architecture/`） | 塔刹、石狮、灯笼、栏杆、台阶、柱、斗拱等点缀 |
| 扫描件 `S1_OldPlasterHouse`、`S2_OldShopfront`、`S3_NarrowTownhouse`、`P_*`（Barrel/Crate/ClayPitcher/DecoLantern/Stove/StoneLantern/SmokedFish/RopeCoil） | `public/models/scanned/`（仓库内） | Megascans 免费扫描件（Fab Standard License，见 `public/models/scanned/SOURCES.md`） | 回民街铺面/摊位道具、广场石灯 |
| 既有 mint 写实楼 `asian-shophouse-row`、`chinese-restaurant`、`chinese-courtyard-house` 等 | `public/models/city_assets/`（仓库内） | mint.gg CC0（见 `public/models/city_assets/SOURCES.md`） | 回民街/唐街铺面 |
| 生成贴图：`plaque_*.jpg`（永宁门/大雁塔/钟楼/鼓楼/回民街/博物院匾额）、`stele_*.jpg`（石碑刻字）、招牌图集 | `artifacts/m4_pool/xa_tex/`，脚本 `tools/blender/landmarks/xa_tex_prep.py` | 自生成（Pillow + Windows 楷体/黑体/微软雅黑；仅文字与程序纹理） | 匾额、石碑、店招（允许的程序化文字/图形） |

## 2. 逐件说明

### xa_giant_pagoda.glb — 大雁塔（hero）
- 高度 65.98 m；7 层方形砖塔底边 25.0 m，逐层收分至 12.8 m；总 bbox 124 × 104 × 65.98 m；65,958 tris；约 7.5 MB。
- **扫描/CC0 实模**：旧套件鎏金塔刹（`ARCH_Pagoda_Finial`）、石狮（`ARCH_StoneLion`）、扫描石灯（`P_StoneLantern`，Megascans）；全部表面材质来自 Poly Haven 扫描 PBR（砖、瓦、花岗岩、石板、深木、石材）。
- **程序化结构（声明）**：七层塔身/叠涩砖檐/券门开洞/转角壁柱/塔顶攒尖/石台基/石栏/台阶/石碑/唐风灯柱——均为结构件，使用真实扫描 PBR 贴图与真实拱券开洞几何，不是"色块盒楼"。
- 生成脚本：`tools/blender/landmarks/xa_pagoda.py`（`xa_common.py` 共用）。
- 备注：mint.gg `big-wild-goose-pagoda` 经参考图比对（红木楼阁/外挑栏杆）不采用。

### xa_citywall.glb — 西安城墙 · 永宁门（hero）
- bbox 340.0 × 150.0 × 35.91 m（墙长 300 m、高 12 m、厚 14 m；含前广场/护城河铺地）；92,474 tris；约 7.4 MB；正面（南）−Y。
- **实模/扫描**：城楼 44 m 宽 + 箭楼 35 m 宽 = mint.gg CC0 `chinese-palace-hall`（重着色 `palace_hall_xian.glb`：黄瓦→灰绿琉璃瓦、汉白玉→青灰石、红柱保留）；红灯笼 `ARCH_Lantern_Red`、灯柱 `ARCH_LanternPost`、石狮 `ARCH_StoneLion`（旧自建套件）；全部砖石/瓦/木/铺地贴图为 Poly Haven 扫描 PBR。
- **程序化结构（声明）**：城墙墙体/垛口/女墙/马面/排水槽/墩台三券洞/券脸/瓮城/箭楼基座/登城台阶与栏杆/护城河与桥/石狮座/匾额框体——均为结构件（真实拱券开洞几何、垛口逐个建模），使用真实 PBR 贴图，不是"色块盒楼"。
- 文字：Pillow 生成 `plaque_yongningmen.jpg`（蓝底金字楷体"永宁门"）。
- 生成脚本：`tools/blender/landmarks/xa_citywall.py`（依赖 `xa_tex_prep.py` 预处理砖贴图/大殿重着色/匾额）。

### xa_bell_drum_tower.glb（别名 `xa_zhonglou.glb`）— 西安钟楼；xa_drum_tower.glb（别名 `xa_gulou.glb`）— 西安鼓楼（第 2 轮重做）
- 钟楼：bbox 125.0 × 125.0 × 36.43 m（塔基 35×35×8.6 m；含环岛铺地/沥青）；101,238 tris；8.88 MB。鼓楼：bbox 146.0 × 146.0 × 36.63 m（塔基 52×38×8.6 m）；113,326 tris；9.55 MB。正面（匾额/券洞）−Y；底 z=0。
- **实模**：上层重檐楼阁（中檐+上檐）= mint.gg CC0 `chinese-palace-hall` 重着色 `palace_hall_xian.glb`（黄琉璃瓦→灰绿琉璃瓦、汉白玉→青灰石、红柱/彩画保留）；鎏金塔刹 `ARCH_Pagoda_Finial`、石狮 `ARCH_StoneLion`、红灯笼 `ARCH_Lantern_Red`、灯柱 `ARCH_LanternPost`（旧自建套件）。
- **程序化结构（声明）**：台基砖墙/十字券洞/石券脸/深色旧砖壁柱与腰线/檐口/花岗岩压顶/石栏/柱网回廊（32/40 根红柱）/下檐四坡瓦顶（含绿金檐口、翘角、soffit）/红漆平座挑台与栏杆/斗拱块与彩画额枋/发光格窗/抱厦门廊/大鼓/环岛铺地——均为结构件与装饰件，用 Poly Haven 扫描 PBR（灰砖、深色旧砖、花岗岩、石板、深绿灰瓦、红漆木）+ 纯色髹漆/金箔材质，非"色块盒楼"。
- 文字：Pillow 生成 `plaque_zhonglou.jpg`、`plaque_gulou.jpg`（蓝底金字楷体）。
- 生成脚本：`tools/blender/landmarks/xa_tower.py`（`bell` / `drum` 参数化）；第 1 轮因比例/檐口被 lead FAIL，第 2 轮重写（详见 `docs/landmark_refs/xian/xa_bell_drum_tower_review.md`、`xa_drum_tower_review.md`）。

### xa_huiminjie.glb（别名 xa_muslim_street.glb）— 回民街 · 钟鼓楼夜市（第 2 轮夜景版）
- bbox **36.0 × 98.0 × 12.28 m**（街段约 90 m；**原点 = 「回民街」牌坊前缘中心，front-edge**：正面朝 −Y→glTF +Z/UE +Y 近路侧，几何向 −Y_UE 纵深 98 m，X 居中 ±18 m；旧居中原点/112 m 版已作废）；**385,282 tris**；**29.6 MB**；**1 mesh node / 47 primitives / 76 张 ≤1024² 贴图**；底 z=0。
- **扫描件**：`S2_OldShopfront.glb`（Megascans 扫描，`public/models/scanned/`）— Decimate Collapse 650,941 → 32,547 tris，入口左侧主铺面；扫描道具 `P_Stove`（12,530→1,253）、`P_Barrel`（→1,237）、`P_ClayPitcher`（→1,499）、`P_Crate`（→1,697），`public/models/scanned/`。
- **CC0 实模**：mint `asian-shophouse-row` ×5、`chinese-restaurant` ×5（`public/models/city_assets/`，共享网格实例）；`chinese-paifang-archway` 重着色 `paifang_xian.glb` 作入口牌坊；`wooden-market-stall` ×1；**人物人群 19 位** = `public/models/people/` 的 8 个 mint.gg CC0 模型（tourist-with-camera、student-with-backpack、elderly-asian-man、chinese-woman-in-casual-clothes、chinese-man-in-casual-clothes、shopkeeper-in-apron、walking-pedestrian-man、walking-pedestrian-woman；每个减面 19k→1.6–1.7k tris，按 1.58–1.78 m 高摆在牌坊前/摊前/街心/街边）；旧套件 `ARCH_Lantern_Red` ×27、`ARCH_StoneLion` ×2。
- **生成/程序化（允许）**：店招图集 `signs_h.jpg`（10 款横招：回民街/老孙家羊肉泡馍/肉夹馍/麻酱凉皮/甑糕/biangbiang面/红柳烤肉/酸梅汤/黄桂柿子饼/腊牛肉）、`signs_v.jpg`（8 款竖招）、`plaque_huiminjie.jpg`（回民街红底金字匾），脚本 `tools/blender/landmarks/xa_signs_prep.py`；**5 辆小吃摊车**（红柳烤肉/肉夹馍/麻酱凉皮/甑糕/biangbiang面：木身+金红条纹棚+铁锅/炭槽烤串/蒸笼叠层/汤锅/暖灯/半透明蒸汽面片/发光小横招）、灯串吊绳/暖黄灯泡、街尾「回坊」照壁、排水沟/路缘、石狮花台 为程序化结构件；Poly Haven CC0 `brick_pavement_02`/`granite_tile`/`brick_wall_13`/`roof_tiles_14`/`dark_wooden_planks`。自发光材质：店招/匾（emissive texture 2.1）、灯笼、暖黄灯泡、摊车暖灯、店面内透光板。
- 生成脚本：`tools/blender/landmarks/xa_muslim_street.py`（第 1 轮 `2ac9b9d` → 第 2 轮夜景重做）。
- 参考图：TripAdvisor 夜市街口实拍（主参考，干净无水印）+ Alamy KW4EX1/ANGP2J 摊位预览（带水印，仅内部构图/摊车细节参考，不进 README）；见 `docs/landmark_refs/xian/SOURCES.md` 与 `xa_huiminjie_review.md`。
- 备注：S1/S3 原始 56–71 万 tris 未入库（仅 S2 减面收编）；人物为低模 CC0 人物；未做「西蜀第一街」（不符西安）；蒸汽为半透明面片、未做体积烟雾。

### xa_bingmayong.glb（别名 xa_terracotta.glb）— 兵马俑 · 秦始皇帝陵博物院（第 2 轮：坑内密集军阵版）
- bbox **116.0 × 82.0 × 18.46 m**（外馆/台基/广场不变）；**382,591 tris**；**51.1 MB**；**1 mesh node / 25 primitives / 21 张 ≤1024² 贴图**；底 z=0。
- **原点（front-edge，不变）**：原点在正面广场前缘中心，正面朝 −Y→glTF +Z/UE +Y（近路侧），几何向 −Y_UE（Blender +Y）纵深 82 m、X 居中（±58 m）。落位 `Lat ≈ roadHalf+sidewalk+1~2 m`、`Gap≈0`。
- **陶俑军阵（118 尊，集中在前部）**：① **Fab `artifacts/fab_m4/terracotta_warrior_pixol3d.glb`**（Pixol3d，CC-BY，见 `docs/FAB_SCANS.md`）— 该 GLB 由 7 个重叠局部壳片组成（148,080 tris），减面 <0.8 即破面；故**保留原始 148,080 tris，1 尊**放在坑道机位左前景作核心主俑；② **Fab `artifacts/fab_m4/chinese_kneeling_archer_qin_raw_scan.glb`**（Fab 免费扫描，4096²→1024²）— Decimate 29,842→12,533 tris，**2 尊跪射俑**在机位所在坑道中前段（右中、左后）；③ **mint.gg CC0 `ancient-chinese-warrior`** 重着色陶土 `artifacts/m4_pool/xa_tex/ancient_warrior_clay.glb` — Decimate 19,560→**1,671 tris**，**115 尊**：前部 7 排×12 列密阵（行距 2.2 m，列距 4.4–5.6 m，前部约 13.2 m×58 m）+ 后部 3 排较疏（34 尊）；轻微随机偏转/高度/前倾；④ 旧套件 `ARCH_StoneLion` ×2。
- **坑道**：62×32 m 下沉夯土坑（原 76×32 收窄）；**6 道纵向 + 2 道横向夯土隔梁**（厚 1.0 m、高约 1.4–1.7 m，1.9 m 陶俑高出隔梁露出头肩）；7 条过洞（中间 5 条各约 9 m 宽、两端各约 5 m）。机位在 x=−10 过洞内：眼高约 1.37 m（坑底上）沿过洞纵深看。
- **CC0 材质（Poly Haven）**：`brick_wall_13`、`granite_tile`、`brick_pavement_02`、`brown_mud_dry`（重着色 `loess_rammed_earth.jpg`）、`brown_mud_02`、`dark_wooden_planks`、`roof_tiles_14`。
- **生成/程序化（结构件）**：`plaque_museum.jpg`（馆名匾）、`stele_museum.jpg`（石碑）；96×48×2.42 m 砖石台基+19.2 m 宽 10 级台阶+栏杆；90×44 m 展厅（6 榀 14 节间钢桁架、12 钢柱、檩条、双坡金属屋面、脊部 5.6×40 m 发光天窗带、4 条顶棚采光带、砖墙+壁柱+腰线+高侧窗光带、入口门廊/雨棚/金边）；坑底砖/散土/观景钢栏杆；闸机 5 柱 4 通道、售票亭、石碑座、灯柱 ×6。自发光：天窗/采光带/高侧窗（冷白）、门廊/坑内暖光、售票亭窗、灯柱。
- 生成脚本：`tools/blender/landmarks/xa_terracotta.py`；材质/贴图：`tools/blender/landmarks/xa_tex_prep.py`。
- **参考图（全部干净无水印）**：Wikimedia Commons《51714-Terracota-Army.jpg》一号坑全景 + Pexels 29767812（Jan Dvorak，俯拍成排陶俑，Pexels License）+ Pexels 28844766（坑内列俑近景，Pexels License）；原 NatGeo/Alamy 水印图已删除。
- 预览：`xa_bingmayong_{front,f34,night}.png` + 额外 `xa_bingmayong_{interior,interior_night}.png`（主 hero = 坑道内低机位军阵；夜景版暖橙+冷白天窗带）；compare 主图 = interior，inset = f34 外馆。
- 备注：真实一号坑约 6,000 尊、展厅 230×62 m；本件 118 尊、展厅 90×44 m（含台基/广场 116×82 m），未做战马/战车；Fab 立俑只放 1 尊（原模 148k tris 不能减面），其余前排用陶土俑；详见 `docs/landmark_refs/xian/xa_bingmayong_review.md`。

### （可选/后续）xa_datangu.glb（大唐不夜城）
见各件构建脚本头注释与 `docs/landmark_refs/xian/<slug>_plan.md`；素材映射同上表。每件来源/许可最终以本节扩写为准。
