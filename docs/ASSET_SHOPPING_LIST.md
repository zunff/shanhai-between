# M4 多城市 · 素材需求 / 采购与拼装规划（lead 负责选材，subagent 拼装）

> 用户要求：**别总想用代码建模；能用扫描件/CC0 资产拼接就拼接**。lead 管「需要哪些素材、怎么拼、去哪下」；`m4-scout` 搜候选；各 `landmark-*` / `city-*` agent 用 Blender 拼装；新素材入 `public/models/<group>/` + `SOURCES.md`，走 `import_assets.py` 合并（`SHANHAI_IMPORT_ONLY=<prefix>`）。状态：⬜待找 / 🟡有候选 / ✅已下 / 🔧已拼装。
> **⚠️ 地标复刻强制 SOP（用户 2026-12-22 指定）**：每个地标必须按 `docs/LANDMARK_SOP.md`：**先联网找参考图 → 选扫描件 → 写拼装规划 → 拼接 → 验收（不通过重做）→ 参考图 vs 复刻并排对比图 → 进 README**。参考图存 `docs/landmark_refs/<city>/<slug>_ref*.jpg`，来源记 `SOURCES.md`；缺参考图/规划/验收/对比图不算完成。规则同步在 [`AGENTS.md`](../AGENTS.md) §1。

## 0. 已有可复用资产（不必再找）
- **扫描件（Megascans 免费，Fab Standard License）**：`artifacts/fab/` 19 个 GLB 原始件（灰泥墙 kit、旧木门/窗、Shrine 瓦顶 Top/Bottom、红陶瓦、淡绿旧门、厚框旧窗、Base Kit、木墙 kit、木船、木桶、木箱、绳圈、熏鱼、石灯笼、纸灯笼、旧炉、陶壶）→ 已拼：`public/models/scanned/` S1–S3（老街楼）、B1 渔村小屋、B2 木棚、C1 茶棚、C2 山神龛、P_* 9 小件。
- **mint.gg CC0 写实楼 24**（`public/models/city_assets/`）：asian-shophouse-row、chinese-restaurant、chinese-courtyard-house、chinese-garden-pavilion、kyoto-machiya、japanese-wooden-house、korean-hanok、modern-apartment/office/townhouse、brick/small/korean-villa/residential、three-storey-house、japanese-convenience-store、japanese-ramen-shop；塔楼 hong-kong-apartment-tower、apartment-tower-block、glass-office-building、japanese-apartment-building、modern-office-building、mid-rise-office-building；未用：supermarket-building、street-food-kiosk、chinese-garden-pavilion。
- **车 21 / 行人 23 / Poly Haven 道具 6**（长椅/垃圾桶/消防栓/防撞墩/花箱/配电箱）全部可复用。
- **旧 Blender 自建套件**（`unreal/Content/Shanhai/` 旧组 + `tools/blender`）：`arch_kit` 60 件（斗拱/柱/檐/瓦）、`arch_ex`（House_A–D、TeaHouse、Pagoda、DockGate）、`bridges` 套件（同济桥/烟雨廊桥/虹桥）、`veg`（松/杉/枫/银杏/香樟/柳/竹/灌木等 12 种+21 件）、`logi`（仓库/龙门吊/集装箱）——**做中式/古都/园林可作拼装件**。
- 招牌图集生成器：`unreal/art_src/make_city_signs.py` + `ShanhaiCitySigns.generated.inl`（可生成各城中文店招/路牌图集——招牌文字/图形用脚本拼没问题）。
- 下载通道：已登录 Edge → Fab 素材页点 Download → 弹窗 `glb High`；mint.gg 用 curl（`artifacts/ue/mint_models.json` 索引）；Poly Haven 直接下。Fab 公开搜索：`https://www.fab.com/i/listings/search?seller=Quixel+Megascans&q=...`（headless Edge CDP 见 `artifacts/cdp.py`）。

## 1. 地标清单与拼装配方（扫描件/CC0 优先；每件出 `public/models/landmarks/<slug>.glb`，米制、底 z=0、正面 +Y、贴图 ≤1024²、单件 ≤60 MB）

### 重庆（6 个；负责人 `landmark-chongqing`）
| 地标 | 推荐拼装（A档：扫描/CC0 为主） | 需找素材（scout） |
|---|---|---|
| **洪崖洞** 吊脚楼夜景群 | 崖壁分层台地上叠 4–6 层吊脚楼：扫描 S1–S3 + mint asian-shophouse-row / japanese-wooden-house / chinese-restaurant + Shrine 瓦顶/木墙 kit + 木柱/吊脚撑（木墙 kit 柱）+ 暖窗/灯笼串/檐下灯带（代码暖光可加）；前面嘉陵江/崖壁用 rock/cliff 扫描件 + 石基 | Fab/Megascans：rock cliff / cliff wall 扫描、wooden post/beam；“洪崖洞/吊脚楼/stilt house”CC0 模型（mint.gg/Fab 免费搜索） |
| **解放碑 / 观音桥商圈** | 纪念碑/钟塔（石质碑体+钟面/题字，扫描石基 kit 或 CC0 纪念碑）立于步行广场中央；四周 mint 商场/玻璃楼（shopping-mall-building、glass-office-building、modern-office-building、hong-kong-apartment-tower）+ 行列树/长椅/花箱；夜景霓虹招牌（图集） | "monument / clock tower / obelisk / memorial" 免费 CC0 模型或扫描石块基座 |
| **来福士 / 朝天门** | 两江交汇（嘉陵江+长江）半岛尖端：曲面玻璃塔群（mint glass-office / modern-office / 自制曲面玻璃体量仅作体块，表皮用玻璃材质贴图）+ 水晶连廊（盒体+玻璃栏杆）；江面/码头/游船（复用游船/木船扫描件） | "curved skyscraper / glass tower / raffles" 免费 CC0 模型；江岸码头扫描件 |
| **李子坝轻轨穿楼** | 一栋 8–10 层住宅（mint brick-apartment-building / modern-apartment-building 放大）+ 中间 5–7 层开贯通的轨道梁（混凝土扫描材质）+ 单轨列车（CC0 模型）+ 站台/立柱/隔音屏；地面观景台 + 拍照游客 | "monorail / light rail / metro train / subway train / train" 免费 CC0 模型（Fab/mint） |
| **长江索道 / 东水门大桥** | 跨江斜拉/悬索桥：桥塔（混凝土/石材扫描材质）+ 拉索/主缆（管/索几何——结构线材可程序化）+ 箱梁桥面（道路网格）+ 红色/黄色涂装（扫描漆面或纯色 PBR）；索道：2 个塔架 + 索 + 1–2 个缆车车厢（CC0 缆车/吊厢模型或扫描件拼） | "suspension bridge / cable-stayed bridge / arch bridge"；"cable car / gondola / ropeway cabin" CC0 模型 |
| **盘龙 / 黄桷湾立交** | 8D 多层立交：5–6 条高架匝道（道路样条生成，混凝土扫描材质+护栏+隔音屏+桥墩+路灯+绿色指路牌图集）叠 3–4 层，跨江/跨谷；桥下地面道路/绿化；周边高楼环绕 | 公路护栏/隔音屏/桥墩扫描材质或 CC0；绿色高速指路牌用图集生成 |

### 西安（5 个；负责人 `landmark-xian`）
| 地标 | 推荐拼装 | 需找素材 |
|---|---|---|
| **西安城墙 / 永宁门** | 周长可绕行的一段完整城墙（约 1.5–2 km 可驾驶外环+城内）：灰砖墙体（扫描砖墙材质/段件重复）+ 垛口/女墙 + 马面/敌楼 + 永宁门城楼（重檐歇山，用 arch_kit 斗拱/柱 + Shrine 瓦顶或 CC0 中式城楼）+ 护城河（水面）+ 吊桥/城门洞；可步行/开车穿过城门洞 | "city wall / ancient city gate / Chinese gate tower / drum tower / Xi'an city wall / forbidden city corner tower" 免费 CC0 模型（Fab/mint）；灰砖墙扫描材质 |
| **钟楼 + 鼓楼** | 钟楼：方形砖台基（四面券洞）+ 两层/三重檐木构楼阁（红柱/斗拱/灰绿瓦顶——arch_kit+Shrine roofs）+ 金顶；鼓楼类似略大、匾额/鼓；分别置于环岛/广场中心，四向道路环绕；屋檐/柱廊暖光照 | "Chinese tower / pagoda / bell tower / drum tower / temple pavilion" CC0 模型；红柱/彩画/灰瓦扫描材质 |
| **回民街 / 钟鼓楼夜市** | 老街（扫描 S1–S3 + mint shophouse/restaurant）+ 灯串/红灯笼（deco lantern ×N）+ 牌坊/招牌图集 + 摊位（wooden wall kit/C1 茶棚式 + 木桶/木箱/陶壶/熏鱼/炉）+ 夜市热气/暖光；地面石板扫描 | Fab Megascans 免费："Historic Bazaar" 系列（Kettle Clay / Basket Wicker / Sack Hemp / Pot Clay / Lamp Metal Old / Jug Clay）等 |
| **大雁塔 / 大唐不夜城** | 大雁塔：7 层方形楼阁式砖塔（可用 arch_ex Pagoda 放大改造/Kitbash + 扫描砖面+券门+塔刹）；大唐不夜城：宽阔唐风步行街（灯柱/红灯笼阵/雕塑/舞台/金顶仿唐楼阁排布 + 行道树灯）+ 夜间金红灯光 | "pagoda / giant wild goose pagoda / Chinese pagoda" CC0 模型；唐代街景/灯饰/雕塑件 |
| **兵马俑（临潼）** | 临潼服务区/景区旁：俑坑大厅（大跨度棚顶/钢架/立柱）+ 坑道土墙（夯土扫描材质）+ 陶俑阵列（CC0 兵马俑/武士俑/将军俑模型 ×N 排，灰褐陶土 PBR）+ 入口牌坊/广场 | "terracotta warrior / terracotta army / Qin dynasty / ancient Chinese warrior statue" CC0 模型（mint/Fab/Sketchfab 公开）；夯土/黄土扫描材质 |

### 成都（8 个；负责人 `landmark-chengdu`，lead 设计）
| 地标 | 推荐拼装 | 需找素材 |
|---|---|---|
| **春熙路 / 太古里** | 现代商圈 + 川西风低层街区（mint shophouses/courtyard + 玻璃/现代楼、shopping-mall）+ 裸眼 3D 大屏（发光面片/图集）+ 广场熊猫雕塑/IFS 爬墙熊猫（CC0 panda 模型） | "giant panda / panda" CC0 模型；现代楼/商场已有 |
| **宽窄巷子** | 清代川西院落巷：chinese-courtyard-house ×N + 扫描 S1–S3 + 青砖/灰瓦 + 木门/窗扫描件 + 红灯笼 + 茶馆（C1 茶棚式）+ 竹椅/盖碗茶（可找 CC0 或扫描件） | 川西民居/青瓦院墙素材（mint/Fab 免费）；竹椅/茶馆道具 |
| **锦里 / 武侯祠** | 古街 + 红墙黛瓦祠庙（mint chinese-restaurant/courtyard + arch_kit 门楼/殿宇 + 红墙扫描材质）+ 灯串/幡旗 + 小吃摊（老灶/蒸笼/陶壶/木桶） | 红墙/古建屋面/灯笼；"Chinese temple / red wall" 免费模型 |
| **安顺廊桥 / 九眼桥** | 锦江上廊桥：石墩/木拱 + 廊屋（红柱灰瓦、重檐）+ 夜景灯光；岸边酒吧街（木栈道/伞/灯串） | 廊桥/风雨桥 CC0 模型或 bridges 套件改造；水岸木栈道 |
| **天府广场 / 双子塔** | 圆形广场/喷泉/雕塑 + 两栋超高层（玻璃塔，夜灯）+ 地铁出入口/城市花坛 + 周边现代楼群 | 现有 mint 塔楼 + 喷泉/雕塑拼装 |
| **熊猫基地** | 竹林+熊猫：CC0 大熊猫模型 ×4–6（吃竹/爬树/幼崽）+ 竹林（竹扫描/CC0 竹）、竹篱/木栈道 + 游客中心/茅草屋（B2 木棚/茶棚式）+ 游客 | **panda 模型**；bamboo 竹林 CC0/扫描（Megascans 有 Bamboo 类或 Fab 免费） |
| **环球中心** | 巨型单体商场（mint shopping-mall-building / supermarket-building 放大 + 玻璃穹顶/曲线体量）+ 入口广场/喷泉/“新世纪环球中心”字牌 | 已有商场/玻璃体量+图集 |
| **杜甫草堂 / 浣花溪** | 茅草屋（B2 木棚/茶棚改造 + 茅草屋顶材质）+ 竹篱/溪流/石桥/亭（chinese-garden-pavilion / arch_ex）+ 花木（梅/竹/银杏/海棠） | 茅草/竹篱/溪石素材；现有园林件 |

## 2. 城市街区通用素材需求（可复用为主）
- **重庆**：dense 现代高层/住宅（mint towers/apartment 已够；可补 2–3 个“重庆山地住宅/阶梯楼”）、吊脚楼/木楼（mint japanese-wooden-house/kyoto-machiya/asian-shophouse + 扫描件）、崖壁/石阶/堡坎扫描材质、跨江桥、单轨；街道招牌图集（重庆店招：火锅/小面/串串/轻轨站/洪崖洞/解放碑/观音桥/南滨路/磁器口…）。
- **西安**：唐风/明清古建（arch_ex + arch_kit + chinese-courtyard/restaurant + pagoda/tower CC0）、灰砖墙/城墙/红柱/彩画/灰瓦扫描材质、灯笼/夜市道具（Historic Bazaar 系列）、招牌图集（回民街/钟楼/鼓楼/大雁塔/大唐不夜城/永宁门/秦陵/临潼…）。
- **成都**：现代+川西民居混合（mint 现代楼/商场 + courtyard/shopfront + 扫描 S1–S3/木墙 kit）、竹/茶/熊猫/川菜道具、招牌图集（春熙路/太古里/宽窄巷子/锦里/武侯祠/九眼桥/天府广场/熊猫基地/环球中心/草堂…）。
- **通用**：城际高速标牌（绿底白字：成都/重庆/西安/临潼/服务区/隧道名）、收费站/服务区（现有加油站/仓库/龙门吊可改造）、山体/黄土/秦岭植被（松/杉/竹/草）、更多行人（外卖员/游客/夜市顾客/保安/交警——mint 23 人可复用）、更多车辆（出租/警车/救护/冷链/长途大巴——现有 21 款可复用）。

## 3. 需下载清单（⬜；lead 用已登录 Edge 批量下；scout 出 uid/URL/许可/预览）
### A. Fab / Quixel Megascans 免费（先搜这些关键词）
`hist␣bazaar`（Kettle/Basket/Sack/Pot/Lamp/Jug/Tray/Cushion）、`chinese`、`pagoda`、`temple`、`gate`、`archway`、`stone lantern`、`incense burner`、`stone lion`、`statue`、`terracotta`、`warrior`、`city wall`、`brick wall`、`red wall`、`roof tile`（更多款）、`eaves`、`pillar`、`column`（中式红柱/石柱）、`lantern`（中式/日式灯笼更多款）、`bamboo`、`panda`、`rock`/`cliff`/`boulder`、`bridge`、`train`/`rail`、`cable car`、`market stall`、`street food`、`signboard`、`wooden chair`/`stool`/`table`、`teapot`/`tea set`、`steam basket`、`noodles`/`hotpot`（若有）。
### B. mint.gg（CC0，可 curl 直接下；`artifacts/ue/mint_models.json` 按 slug 搜）
关键词：`chinese`、`pagoda`、`temple`、`gate`、`panda`、`bamboo`、`bridge`、`skyscraper`、`mall`、`monorail`、`train`、`cable car`、`terracotta`、`statue`、`lantern`、`teahouse`、`pavilion`、`city wall`、`stilt house`、`hong kong`、`chinese food`、`hotpot`、`bun`、`steamer`、`bicycle`、`scooter`、`taxi`、`police car`、`bus`。
### C. Poly Haven（CC0，API/网页可直接下）：剩余 street props：`street_lamp_01`、`exterior_aircon_unit`、`modular_*`；`fountain`、`statue`、`boulder`、`tree` 等免费模型（按需）。
### D. 其它免费 CC0 站（可选）：ambientCG（材质）、Kenney（低模道具——与写实风格不符，少用）、Sketchfab 需登录（暂不用）。

## 4. 分工建议
- `asset-scout`：按 §3 在 Fab 公开搜索 + mint.gg 索引 + Poly Haven 搜候选 → 写 `docs/ASSET_CANDIDATES_M4.md`（每组：slug/标题/uid/URL/许可/格式/大小/预览图链接/推荐用途/优先级）；mint.gg 可直接下载到 `artifacts/m4_pool/mint/`（原始不入库，拼装成品入库）。**不改源码、不跑 UE**。
- lead：按候选表用已登录 Edge 批量下载 Fab 免费 GLB（High）→ `artifacts/fab_m4/`，更新台账；把新素材清单广播给地标/城市 agents。
- `landmark-chongqing` / `landmark-xian` / `landmark-chengdu`：用现有 + 新下素材在 `tools/blender/landmarks/` 写脚本拼装 → `public/models/landmarks/<slug>.glb` + `SOURCES.md` + `previews/`（840×740 三视角），全部用扫描/CC0/自建套件；**禁止纯盒楼充地标**；先 S 档整件 CC0 直接收编/降采样，再 A 档 kitbash；每城先出 2 个 hero 地标（重庆：洪崖洞/来福士；西安：城墙·永宁门/大雁塔；成都：宽窄巷子/廊桥），其余按清单补齐。
- `world-core` / `gameplay-core`：见 `MULTICITY_MASTER_PLAN.md` §4。
