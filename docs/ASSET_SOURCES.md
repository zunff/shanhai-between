# 外部资产登记 / Asset Sources Registry

## 0. M4 概览（2026-12-22 05:40 HKT · 先读这里）

> **M4 当前主线**（基线 `main` @ `5f4b4ac`，M4 内容冻结）：truck-only 同一无缝连续世界 = 重庆 / 西安 / 成都 + 渝陕（G65，17.04 km）、成渝（G85，16.38 km）两条城际走廊；真实地标按 SOP 复刻（[`LANDMARK_SOP.md`](LANDMARK_SOP.md) / [`landmark_refs/SOP_STATUS.md`](landmark_refs/SOP_STATUS.md)），**19/19 条 PASS、22 张 compare**。素材逐项登记在各城 `public/models/landmarks/<city>/SOURCES.md` 与 `docs/landmark_refs/<city>/SOURCES.md`。
> **旧 M3 内容已归档**：山海城 / 山路 / 高速 / 海岸 / 运河（枫桥号）等场景与旧 Web 原型在 `git tag legacy-shanhai-r25`（`95d1ac3`）。**本文件 §1–§7 为 M3 历史台账，保留不删**（出处/许可/复用仍有效）；其中「山海城 / 运河 / 海岸 / 山路 / 高速」仅代表 M3 历史阶段，**不代表 M4 当前主线内容**；旧船/运河等资产已从 `public/models/` 移除（`6250f0d` / `9a79445` / `4bf9f01`）。
> **口径**：暂不售卖、仅非商业原型；商业发行前复核图像/建筑/商标许可。`artifacts/` 不入库（原始下载只在本地）；拼装成品 GLB 入库并内嵌贴图。配套：`docs/FAB_SCANS.md`（M4 批次）、`docs/ASSET_CANDIDATES_M4.md`、`docs/WORLD_CORE_NOTES.md`、`docs/CHANGELOG.md`。

### 0.1 M4 素材来源分类（一张表）

| 类别 | 来源 / 位置 | 许可 | M4 用途（谁在用） | 台账 / 出处 |
|---|---|---|---|---|
| **Megascans 扫描件（旧 19 件）** | `artifacts/fab/`（本机）→ 拼装成品 `public/models/scanned/`（S1–S3、B1/B2/C1/C2、P_*） | Fab Standard License（Free，非生成式 AI；不得单独转售/再分发原始件） | 三城 `old` 老街扫描楼（S1–S3）、宽窄茶棚（C1）、熊猫基地游客中心（B2）、回民街/钟鼓楼/城墙/街景道具（P_*） | `FAB_SCANS.md` 批次 1–2；`public/models/scanned/SOURCES.md`；本文件 §2e–§2g |
| **Megascans / Fab 新下（M4 批次 11 件）** | `artifacts/fab_m4/`（本机，735,955,685 B ≈ 701.9 MiB；raw 不入库） | 9 件免费 Standard（6 件 Megascans + JordanFry3D / tingting Yang / ProjectDot）；**2 件 CC-BY（Pixol3d、artfletch，需署名）** | **最终用于 GLB 的 3 件**（各城 `SOURCES.md` / lead 确认）：`terracotta_warrior_pixol3d`（兵马俑 1 尊主俑原模）、`chinese_kneeling_archer_qin_raw_scan`（兵马俑 2 尊跪射俑）、`stone_carved_lion_tingtingyang`（石狮）；**其余 8 件**（Qianlong 香炉、Arched Wooden Bridge、Komainu、Bazaar Kettle/Basket/Sack、Bamboo Stick、Bamboo Plant）已下载入候选池，**最终未采用/仅备选** | `FAB_SCANS.md`「M4 批次」；`ASSET_CANDIDATES_M4.md`；`artifacts/m4_pool/fab_wishlist.txt` |
| **mint.gg CC0 模型** | 旧：`public/models/{vehicles,city_assets,people}/`；M4：`artifacts/m4_pool/mint*`（`mint/` `mint_cd/` `mint_xian/` `mint_scout/` + prev/thumbs） | **CC0 1.0**（模型页标注） | 车辆/行人/24 栋街楼（旧，M4 世界继续用）+ 三城地标拼装材（熊猫/竹林/牌坊/殿宇/廊桥/石灯等）；**多为低模 → 只作拼装材/远景/补位**，不单独充当写实 hero | 本文件 §2b–§2d（旧）；各城 `SOURCES.md`（M4） |
| **旧自建套件** | `public/models/architecture/kit/`（ARCH_*）、`bridges/`、`logistics/`、`truck/`、`vegetation/` 等 | 项目原创 | 塔刹（ARCH_Pagoda_Finial）、石狮（ARCH_StoneLion）、灯笼（ARCH_Lantern_Red）、栏杆/台阶/斗拱、货车、植被等；M4 地标继续复用 | 本文件 §5；各城 `SOURCES.md` |
| **Poly Haven CC0 PBR** | 旧：`assets/external/textures`、`assets/cc0_used/`；M4：`artifacts/m4_pool/ph/`（1k diff/nor/rough，40 文件） | **CC0 1.0** | 灰砖/石板/瓦/木/黄土/花岗岩/抹灰/茅草等真实 PBR，用于地标砖石/木构/地面/屋面/河岸 | 本文件 §1；各城 `SOURCES.md`；`artifacts/m4_pool/dl_polyhaven.py` |
| **参考图** | `docs/landmark_refs/<city>/*_ref*.jpg|png` + `SOURCES.md` | 公开照片/网页图（部分带水印仅内部）；逐张登记 | **仅内部造型对照**；不写入 GLB、不随包/商店分发；用于 `_compare.png` 左图（内部/评审） | 各城 `docs/landmark_refs/<city>/SOURCES.md`；`LANDMARK_SOP.md` |
| **程序化结构 / 文字贴图** | `tools/blender/landmarks/{cq,xa,cd}_*.py`、`*_signs*.py`（Pillow + 系统字体栅格化为贴图） | 项目原创（结构件/文字/图形；字体仅栅格化，不分发字体文件） | 道路/地面/桥面/桥缆/桁架/幕墙分格/栏杆/灯带/灯笼/喷泉/雕塑/匾额/店招/石碑等；**不充当建筑体量**，配真实 PBR | 各城 `SOURCES.md`（程序化声明）；`LANDMARK_SOP.md` |
| **字体 / 音频 / 引擎** | `unreal/ThirdParty/Fonts/`（Noto Sans SC、LXGW WenKai）；`assets/audio/`（原创 7 WAV）；UE 5.9 | SIL OFL 1.1；项目原创；Epic EULA | 运行时 UI/标题；驾驶/提示音；引擎 | 本文件 §4、§6 |

### 0.2 M4 地标与三城现状（指向）

- 地标 SOP 审计（lead 维护）：[`docs/landmark_refs/SOP_STATUS.md`](landmark_refs/SOP_STATUS.md) — **19/19 条 PASS**（重庆 6/6、西安 5/5[大雁塔/城墙+永宁门/钟楼+鼓楼/回民街/兵马俑]、成都 8/8；`xa_datangu` 未做不在清单）；**22 张 compare**（重庆 6、西安 8 含 `xa_muslim_street`/`xa_terracotta`/`xa_drum_tower` 别名与独立卡、成都 8）；全部由 lead 逐张看图核验并进 README；成都/回民街/兵马俑/钟鼓楼/来福士/大雁塔等 2 轮+（R1 FAIL→整改→PASS）。
- 三城 XL-A 实跑 `PASS (XL-A)`：重庆 23.27 km / 8 区 / 616 栋 / 35 停靠 / 6 地标；西安 24.77 km / 8 区 / 556 栋 / 32 停靠 / 5 城内+临潼兵马俑；成都 26.89 km / 8 区 / 642 栋 / 32 停靠 / 8 地标；两走廊 `PASS (full corridor)`（渝陕 17.04 km / 成渝 16.38 km，`docs/CORRIDOR_M4.md`）。
- 逐件素材/许可：成品 `public/models/landmarks/{chongqing,xian,chengdu}/SOURCES.md`；参考图 `docs/landmark_refs/<city>/SOURCES.md`；M4 新下 Fab 清单 `FAB_SCANS.md`「M4 批次」。
- 城市配方：`unreal/Source/Shanhai/ShanhaiCityRecipe_{Chongqing,Xian,Chengdu}.inl` + `ShanhaiCorridors.inl`；设计/验收 `docs/CITY_{CHONGQING,XIAN,CHENGDU}_M4.md`、`docs/WORLD_CORE_NOTES.md`。

### 0.3 历史说明（M3）

- 本文件 §1–§7 原为 M3（山海城 / 山路 / 高速 / 海岸 / 运河 + Web 原型）资产台账；**保留不删**，供追溯许可与复用来源。
- M4 已移除/归档：旧山海城 / 运河 / 船 / 海岸 / 山路 / 高速场景、`public/models/ship`、船工具与 UE 船资产、旧 Web 原型（`6250f0d`、`9a79445`、`4bf9f01`）；旧资产在 `legacy-shanhai-r25`。本文中提到的「山海城 / 运河 / 海岸 / 山路 / 高速」等为 M3 历史语境，不再代表当前主线；`public/models/scanned/` 的旧 19 件拼装成品与 `vehicles/city_assets/people/props` 等仍被 M4 世界/地标复用。
- `docs/legacy/` 中的 M3 文档（含旧 `STORE_PAGE` 等）只读参考，不适用于 M4。

---

> 规则：先搜后建；每个外部模型、贴图、HDRI、字体、音效都在此登记。优先 CC0，其次 CC-BY（需署名）；禁用无授权/来源不明素材。
> 逐项下载清单（242 文件、52 项）见 [`assets/external/SOURCES.md`](../assets/external/SOURCES.md) 与 [`assets/external/manifest.json`](../assets/external/manifest.json)；侦察/候选报告见 [`docs/asset_catalog_scout.md`](asset_catalog_scout.md)。

状态图例：`DOWNLOADED` 已下载到 `assets/external/`（不进 git）；`IN_USE` 已进入 UE 游戏工程；`CANDIDATE` 已找未下载（如 Fab 需登录）；`PREVIEW_ONLY` 仅 Blender 预览用。

## 1. 贴图 / 材质（全部 Poly Haven / ambientCG，CC0 1.0）

| 名称 | 来源 | 许可 | UE 用途 | 状态 |
|---|---|---|---|---|
| leafy_grass（2K diff/nor_dx/rough/ao） | Poly Haven | CC0 | `M_Grass`、`M_Field`：公路草坡与运河岸外田地 | IN_USE |
| asphalt_02 | Poly Haven | CC0 | `M_Road`：柏油路面 | IN_USE |
| gravel_floor_02 | Poly Haven | CC0 | `M_Gravel` 路肩、`M_Concrete` 前场/码头硬化 | IN_USE |
| corrugated_iron_02 | Poly Haven | CC0 | `M_Metal`：物流仓波纹铁皮/护栏/杂项金属 | IN_USE |
| brown_planks_03 | Poly Haven | CC0 | `M_WoodDeck`：木甲板/栈道；物流/桥梁 GLB 贴图来源之一 | IN_USE |
| castle_wall_slates | Poly Haven | CC0 | `M_QuayWall`：运河石驳岸；三桥桥台/驳岸 GLB | IN_USE |
| cobblestone_pavement | Poly Haven | CC0 | `M_QuayWalk`：两岸石板步道 | IN_USE |
| grey_roof_tiles | Poly Haven | CC0 | `M_RoofTile`；建筑 GLB 瓦面贴图参考 | IN_USE |
| worn_mossy_plasterwall | Poly Haven | CC0 | `M_Plaster`；江南民居粉墙 GLB 贴图来源 | IN_USE |
| 其余 Poly Haven 2K 套件（约 20 套：mossy_stone_wall、dark_planks、concrete_wall_007、asphalt_04 等） | Poly Haven | CC0 | 供建筑/桥梁/物流 GLB 制作与后续扩展（逐项见各 `tools/blender/*/texture_sources.json`） | DOWNLOADED / IN_USE（烘焙于 GLB） |
| RoofingTiles015A、Metal048A、Metal050A | ambientCG | CC0 | 下载登记；建筑套件制作时作色板/瓦材参考 | DOWNLOADED |
| 3 张 4K Pure Sky HDRI（highway_dusk_kloppenheim_06、highway_sunset_belfast、canal_afternoon_kloofendal_48d） | Poly Haven | CC0 | Blender 预览打光参考；UE 运行时用 SkyAtmosphere 程序天空，不加载 HDRI | DOWNLOADED / PREVIEW_ONLY |

> 所有原始下载位于 `assets/external/textures/`、`assets/external/hdr/`（被 `.gitignore` 排除）；`assets/external/SOURCES.md` 为完整清单（slug、URL、作者、许可、本地路径）。
>
> **随仓库分发的 CC0 子集**：`assets/cc0_used/`（18 张 2K JPG，约 60 MB）保存上表 9 套 IN_USE 贴图的 `diff_2k` 与 `nor_dx_2k`，供 `unreal/scripts/make_materials.py` 在全新 clone 上离线重建全部项目材质；均为 Poly Haven CC0 1.0，可自由再分发。

## 2. 外部 CC0 模型（18 个，下载留存；当前 UE 场景未直接加载）

| 名称 | 来源 | 许可 | 说明 | 状态 |
|---|---|---|---|---|
| modular_wooden_pier、wooden_crate_01/02、rock_moss_set、Lantern_01、shrub_03、fern_02、chinese_stool/tea_table/cabinet、barrel、street_lamp 等 18 个 | Poly Haven | CC0 | `asset-scout` 下载到 `assets/external/models/`；最终场景全部使用自建 Blender 套件（风格/尺度统一），这些作为码头/道具备选 | DOWNLOADED（备选，未导入） |

## 2b. Mint（mint.gg）CC0 车辆模型（21 个 · IN_USE，2026-12-21 19:40 新增；M3.2 体验升级）

> 来源：**mint.gg** 免费 3D 模型库（`https://mint.gg/free-3d-models/<slug>`；下载直链 `https://mint.gg/free-3d-models/download/<slug>.glb`）。模型页标注 **CC0 1.0 Universal**（可商用、可修改、无需署名）。**下载日期 2026-12-21**，21 个 GLB 原始文件未改、随仓库入库 `public/models/vehicles/<slug>.glb`（合计 38,987,712 B ≈ 37.2 MiB），由 `import_assets.py` 导入 `/Game/Shanhai/veh/<slug>/`。逐车清单/用途另见 [`public/models/vehicles/SOURCES.md`](../public/models/vehicles/SOURCES.md)。

| # | slug（本地 `public/models/vehicles/<slug>.glb`） | 车型 | 目标尺寸 长×宽×高 (m) | 游戏内用途 / 状态 |
|---|---|---|---|---|
| 1 | `blue-sedan-car` | 轿车 | 4.58×1.80×1.44 | 高速对向内快 / 山路同向首车 / 海岸对向 / 城市同向 / 城市路边停车×2 · **IN_USE** |
| 2 | `silver-sedan-car` | 轿车 | 4.62×1.82×1.46 | 山路对向 / 城市同向 / 城市路边停车×2 · **IN_USE** |
| 3 | `teal-sedan-car` | 轿车 | 4.60×1.82×1.45 | 高速同向内快 / 海岸同向 / 城市路边停车×3 · **IN_USE** |
| 4 | `red-sedan-car` | 轿车 | 4.55×1.80×1.44 | 高速同向内快 / 山路同向+对向 / 海岸对向 / 城市对向 / 城市路边停车×2 · **IN_USE** |
| 5 | `yellow-sedan-car` | 轿车 | 4.60×1.82×1.46 | 城市路边停车×2 · **IN_USE** |
| 6 | `blue-hatchback-car` | 两厢 | 4.12×1.78×1.52 | 高速对向内快 / 海岸对向 / 城市路边停车×2 · **IN_USE** |
| 7 | `teal-compact-hatchback` | 两厢 | 4.05×1.76×1.50 | 山路对向 / 城市路边停车×2 · **IN_USE** |
| 8 | `yellow-electric-hatchback` | 两厢（电动） | 4.15×1.80×1.54 | 海岸同向 / 城市同向 / 城市路边停车×3 · **IN_USE** |
| 9 | `white-crossover-suv` | SUV | 4.62×1.88×1.66 | 高速对向内快 / 海岸同向 / 城市路边停车×2 · **IN_USE** |
| 10 | `gray-crossover-suv` | SUV | 4.65×1.88×1.68 | 高速同向内快 / 山路同向 / 城市对向 / 城市路边停车×2 · **IN_USE** |
| 11 | `black-crossover-suv` | SUV | 4.60×1.88×1.64 | 城市路边停车×3 · **IN_USE** |
| 12 | `blue-suv` | SUV | 4.68×1.90×1.74 | 山路对向 / 城市路边停车×2 · **IN_USE** |
| 13 | `minivan` | MPV | 4.88×1.86×1.72 | 高速对向外慢 / 海岸对向 / 城市路边停车×2 · **IN_USE** |
| 14 | `yellow-minivan` | MPV | 4.90×1.86×1.74 | 高速同向外慢 / 城市路边停车×2 · **IN_USE** |
| 15 | `white-taxi-sedan` | 出租车 | 4.62×1.80×1.58 | 海岸对向 / 城市同向首车+对向 / 城市路边停车×3 · **IN_USE** |
| 16 | `white-delivery-van` | 厢式货车 | 5.35×1.96×2.28 | 高速同向外慢（traffic 自检让行前车）/ 山路同向 / 海岸对向 / 城市路边停车×2 · **IN_USE** |
| 17 | `refrigerated-delivery-van` | 冷藏配送车 | 5.80×2.20×2.95 | 山海城中心仓月台静态配送车 / 城市路边停车×2 · **IN_USE** |
| 18 | `compact-cargo-van` | 厢式货车 | 5.35×2.05×2.42 | 高速对向外慢 / 山路对向 / 城市对向 / 城市路边停车×3 · **IN_USE** |
| 19 | `blue-city-bus` | 城市公交 | 10.50×2.50×3.15 | 山海城公交站（S≈297）静态公交 · **IN_USE** |
| 20 | `red-city-bus` | 城市公交 | 10.40×2.50×3.12 | 高速对向外慢车道行驶（i=11） · **IN_USE** |
| 21 | `passenger-minibus` | 小巴 | 6.60×2.08×2.68 | 高速同向外慢车道行驶（i=5） · **IN_USE** |

- **用途**：替换全部代码绘制的方盒车——AI 车流 36 辆（高速 12 / 山路 8 / 海岸 8 / 城市 8）+ 山海城静态 41 个（39 路边平行停车 + 站台公交 + 月台冷藏配送车）；共 77 个实例，全场景开投影。车型表/缩放/落地/朝向见 `unreal/Source/Shanhai/ShanhaiVehicles.h` 与 `ShanhaiTruck.cpp` / `ShanhaiCity.cpp`。
- **修改**：未改模型（仅重命名+导入；游戏内按真实长宽高做实例级缩放，不改 GLB 数据）。候选 `japanese-kei-car` 下载核验后因比例异常未采用、已移除（不在清单/入库）。
- **许可核验**：mint.gg 模型页声明 CC0 1.0（无需署名；本项目仍在此与 SOURCES.md 登记出处）；2026-12-21 下载 HTTP 200、文件头 `glTF` 校验通过。

## 2c. Mint（mint.gg）CC0 建筑模型（24 个入库 · 21 个放置 · IN_USE，2026-12-21 20:40 新增；M3.2 体验升级 · 山海城建筑）

> **来源**：mint.gg 免费 3D 模型库（`https://mint.gg/free-3d-models/<slug>`；下载直链 `https://mint.gg/free-3d-models/download/<slug>.glb`）。模型页声明 **CC0 1.0**（可商用、无需署名）；2026-12-21 下载入库。原始 49 个候选在 `artifacts/ue/asset_research/bld/`（研究材料，不入 git）；预览 `bld_prev_all/`、`bld_sheet_shops.png` / `bld_sheet_homes.png`。
> **入库**：`public/models/city_assets/<slug>.glb`（24 个，约 61.0 MiB，原始未改、仅重命名；随仓库入库）+ `public/models/city_assets/SOURCES.md`（逐栋 URL/用途）。**导入**：`unreal/scripts/import_assets.py`（`EXTRA_GLOBS` 增 `("bld","city_assets")`）→ `/Game/Shanhai/bld/<slug>/`（24 组 / 120 资产：每栋 1 StaticMesh + 1 个 PBR 材质 + 内嵌 2048² diffuse/ORM/normal 贴图，≈296 MB 本地生成，Content 不入库）；`SHANHAI_IMPORT_ONLY=bld` 局部导入（清单/inl 合并写入：inl 173 组/1276 → **197 组 / 1300 静态网格**，veh 21 组保留）。
> **模型特征**：每栋单 mesh ≈19k tris、单 PBR 材质（内嵌 3 张 JPEG 贴图）；原始 bbox 最长边≈1.9 m（仓库里以米计，导入 UE 后 ×100 cm）、原点居中、glTF Y-up；**正脸朝局部 +Y**（与车辆同约定，`ShanhaiCity.cpp` 右侧 yaw−90°/左侧 +90° 使店面朝路）。
> **用途**：山海城临街 34 个地块 **65 栋**（`StreetCatalog` 16 个临街模型按 `StreetOrder` 轮换；`W≥26 m` 拆 2 栋 + 0.9 m 巷；等比缩放、`TargetH=4.2+Floors×2.95`、各模型 `MaxH` 封顶）+ 天际线 **74 座**（`TowerCatalog` 5 个塔楼模型按 `BackTower` 槽位 10–104 m 等比缩放）；共 **139 实例**（`City buildings: spawned=139/139`）。路网/广场/牌楼/市场/月台/招牌/暖光/树/车辆/停车仍程序化/自建。实测 bbox 与实现见 `unreal/Source/Shanhai/ShanhaiBuildings.h` 与 `ShanhaiCity.cpp`（`PlaceStreetBuilding` / `DressFacade` / `BackTower`）。

| # | slug（本地 `public/models/city_assets/<slug>.glb`） | 类别 | 实测 bbox 宽×高×深 (m) | 游戏内用途 / 状态 |
|---|---|---|---|---|
| 1 | `asian-shophouse-row` | 临街·骑楼排屋 | 1.902×1.338×1.540 | 临街地块（低层旧街，2 层） |
| 2 | `japanese-ramen-shop` | 临街·拉面小店 | 1.679×1.898×1.460 | 临街地块（深木小店） |
| 3 | `chinese-restaurant` | 临街·绿瓦酒楼 | 1.894×1.766×1.603 | 临街地块（转角地标） |
| 4 | `kyoto-machiya-townhouse` | 临街·木格子町屋 | 1.217×1.901×1.326 | 临街地块（低层） |
| 5 | `japanese-wooden-house` | 临街·木屋 | 1.926×1.524×1.817 | 临街地块（低层） |
| 6 | `korean-hanok-house` | 临街·青瓦韩屋 | 1.907×1.318×1.359 | 临街地块（低层） |
| 7 | `chinese-courtyard-house` | 临街·四合院 | 1.885×0.681×1.892 | 临街地块（低层院落） |
| 8 | `three-storey-house` | 临街·三层住宅 | 1.453×1.870×1.462 | 临街地块 |
| 9 | `modern-townhouse` | 临街·现代联排 | 0.999×1.911×1.717 | 临街地块（窄面宽） |
| 10 | `japanese-convenience-store` | 临街·街角砖楼店 | 1.922×1.904×1.914 | 临街地块（砖楼+橱窗） |
| 11 | `brick-apartment-building` | 临街·米砖公寓 | 1.496×1.893×1.153 | 临街地块（6 层阳台） |
| 12 | `small-apartment-building` | 临街·白陶公寓 | 1.561×1.920×1.608 | 临街地块（5 层） |
| 13 | `korean-villa-apartment-building` | 临街·砖白公寓 | 1.879×1.717×1.907 | 临街地块（绿顶） |
| 14 | `modern-apartment-building` | 临街·现代公寓 | 1.398×1.904×1.105 | 临街地块（白黑阳台） |
| 15 | `residential-building` | 临街·白橙公寓 | 1.307×1.876×1.182 | 临街地块（阳台住宅） |
| 16 | `japanese-apartment-building` | 临街·日式公寓 | 1.737×1.881×1.666 | 临街地块 |
| 17 | `hong-kong-apartment-tower` | 塔楼·港式高密 | 0.476×1.889×0.458 | 天际线（BackTower 74 座池） |
| 18 | `apartment-tower-block` | 塔楼·板式塔 | 0.828×1.901×0.659 | 天际线（BackTower 74 座池） |
| 19 | `glass-office-building` | 塔楼·玻璃办公 | 1.212×1.902×1.123 | 天际线（BackTower 74 座池） |
| 20 | `modern-office-building` | 塔楼·现代办公 | 1.598×1.895×1.533 | 天际线（BackTower 74 座池） |
| 21 | `mid-rise-office-building` | 塔楼·中高层办公 | 1.410×1.903×1.578 | 天际线（BackTower 74 座池） |
| 22 | `supermarket-building` | 备选·超市 | 1.899×0.654×1.207 | 已导入，本轮未落位 |
| 23 | `street-food-kiosk` | 备选·小吃亭 | 1.781×1.834×1.914 | 已导入，本轮未落位 |
| 24 | `chinese-garden-pavilion` | 备选·攒尖亭 | 1.906×1.830×1.724 | 已导入，本轮未落位 |

- **修改**：未改模型（仅重命名+导入；游戏内做实例级等比缩放/朝向/落位，不改 GLB）。**未采用**：西式独立屋（`brick-bakery-shop` / `townhouse-row` / `hardware-store-building` / `department-store` / `laundromat-building` / `pharmacy-store-building` / `convenience-store-building` / `fast-food-restaurant` / `two-storey-house` / `restaurant-building` / `modern-house` / `modern-two-story-house` / `modern-wooden-house` 等）——风格与山海城不符；`shopping-mall-building` / `wooden-market-stall` / `corner-cafe-building` 等备选未入库。
- **许可核验**：mint.gg 模型页声明 CC0 1.0（无需署名；本项目仍登记出处）；下载/入库 2026-12-21，文件头 `glTF` 校验通过（导入日志 `artifacts/ue/bld-import.log` 24/24 IMPORTED）。

## 2d. Mint（mint.gg）CC0 行人 + Poly Haven CC0 实拍街具（IN_USE，2026-12-21 21:50 新增；M3.2 体验升级 · 街景生活 / task-26）

### 2d-1. 行人模型（23 个 · mint.gg · CC0 1.0 · `public/models/people/`，≈35.65 MiB）

> **来源**：mint.gg 免费 3D 模型库（`https://mint.gg/free-3d-models/<slug>`；直链 `https://mint.gg/free-3d-models/download/<slug>.glb`），模型页标注 **CC0 1.0 Universal**（可商用、可修改、无需署名；本项目仍登记出处）。2026-12-21 下载（`artifacts/dl_ppl.py`；研究缓存 `artifacts/ue/asset_research/ppl/` + 预览 `ppl_prev/` / `ppl_sheet.png`，不入 git）。
> **入库/导入**：`public/models/people/<slug>.glb`（23 个，**原始未改、仅重命名**，合计 37,380,592 B ≈ 35.65 MiB）+ `SOURCES.md`；`import_assets.py` `EXTRA_GLOBS` 增 `("ppl","people")` → `/Game/Shanhai/ppl/<slug>/`（每模型 1 StaticMesh ≈19k tris + 1 PBR 材质 + 2048² diffuse/normal/ORM 三内嵌贴图，本地生成 ≈172 MB / 115 文件）。
> **模型特征**：glTF Y-up、脸朝局部 +Z；导入 UE 后脸朝局部 +Y、原点 bbox 居中、脚底在原点下方 88.0–95.9 cm、原始高 176.1–191.1 cm；`AddPerson` 按目标身高 1.58–1.77 m 等比缩放并抬升 `RawDrop×scale` 贴地。**摆放 35 实例 = 40 人**（`family-of-four` 4 人 + `couple-holding-hands`×2 4 人 + 30 单人）：大道人行道 12 / 公交站 3 / 市民广场 8 / 滨江步道 8 / 滨江生鲜市场店前 9 / 中心仓 apron 施工 1。逐模型 slug/URL/实测 RawH·Drop/目标身高/落位/用途见 [`public/models/people/SOURCES.md`](../../public/models/people/SOURCES.md)；实测 bbox `artifacts/ue/sl-bounds.txt`。

| # | slug（`<slug>.glb`） | 角色 | 目标身高 (m) | 实例数 | 主要落位 |
|---|---|---|---|---|---|
| 1 | `walking-pedestrian-man` | 米色大衣挎包步行男 | 1.76 | 1 | 大道右侧 S=73.5 +S |
| 2 | `walking-pedestrian-woman` | 红大衣步行女 | 1.65 | 2 | 江边 S=593.5 +S；夜街 S=357.2 −S |
| 3 | `man-in-casual-clothes` | 绿 T 恤休闲男 | 1.75 | 3 | S=137、S=605、生鲜摊前 S=829.8 |
| 4 | `woman-in-casual-clothes` | 姜黄毛衣休闲女 | 1.62 | 2 | S=185.5、生鲜摊间 S=808.4 |
| 5 | `chinese-man-in-casual-clothes` | 白衬衫灰外套男 | 1.74 | 2 | S=163.5、夜街 S=387.0 |
| 6 | `chinese-woman-in-casual-clothes` | 米白毛衣女 | 1.63 | 2 | S=176.0、江边护栏 S=611.3 |
| 7 | `korean-man-in-casual-clothes` | 深蓝外套男 | 1.77 | 2 | 公交站 S=298.6、江边夜散步 S=651.0 |
| 8 | `korean-woman-in-casual-clothes` | 灰卫衣斜挎包女 | 1.64 | 2 | S=138.6、生鲜店门 S=904.3 |
| 9 | `elderly-asian-man` | 亚裔老爷爷 | 1.67 | 1 | 广场 S=228.3 / lat 26.1 |
| 10 | `elderly-asian-woman` | 亚裔老奶奶 | 1.58 | 1 | 公交站 S=291.4 |
| 11 | `family-of-four` | 四口之家（单模型 4 人） | 1.75 | 1（=4 人） | 广场 S=233.9 / lat 23.3 |
| 12 | `couple-holding-hands` | 牵手情侣（2 人） | 1.74 | 2（=4 人） | 广场 S=222.3 / lat 17.75；江边 S=577.8 / lat -15.6 |
| 13 | `student-with-backpack` | 红书包学生 | 1.72 | 2 | S=151.0、公交站 S=300.2 |
| 14 | `tourist-with-camera` | 举相机游客 | 1.74 | 2 | 广场 S=236.9（拍喷泉）；江边 S=648.0（拍江景） |
| 15 | `office-worker-character` | 白衬衫上班族 | 1.75 | 1 | 山海中心门前 S=266.4 |
| 16 | `female-office-worker` | 浅蓝上衣女白领 | 1.66 | 2 | 山海中心门前 S=268.6、夜街 S=382.4 |
| 17 | `delivery-driver-character` | 抱纸箱配送员 | 1.76 | 1 | 城配月台 S=877.8 / lat 12.15 |
| 18 | `shopkeeper-in-apron` | 围裙摊主 | 1.72 | 1 | 生鲜 3 号摊后 S=820.9 / lat 12.6 |
| 19 | `restaurant-waitress` | 端盘女招待 | 1.66 | 1 | 生鲜西店前 S=896.4 |
| 20 | `florist-with-bouquet` | 捧花花艺师 | 1.65 | 1 | 西橱窗前 S=862.9 |
| 21 | `barista-character` | 端咖啡咖啡师 | 1.74 | 1 | 生鲜入口旁 S=902.5 |
| 22 | `cyclist-riding-road-bike` | 骑公路车的人（静态骑姿） | 1.76 | 1 | 滨江步道 S=584.0 / lat -18.0 |
| 23 | `construction-worker-character` | 反光背心+安全帽工人 | 1.76 | 1 | 中心仓 apron S=29.6 / lat 11.35 |
| — | **合计** | 23 模型 | 1.58–1.77 | **35 实例 = 40 人** | 见上 |

- **未入库研究候选（5 个）**：`realistic-young-asian-man`、`realistic-young-asian-woman`、`asian-boy`、`child-in-yellow-raincoat`、`japanese-woman-in-casual-clothes`。
- **许可核验**：mint.gg 模型页声明 CC0 1.0；下载/入库 2026-12-21；文件头 `glTF` 校验通过（`artifacts/ue/ppl_dl.log`、`sl-import.log`）。

### 2d-2. 实拍街具（6 种 · Poly Haven · CC0 1.0 · `public/models/props/`，≈63.17 MiB）

> **来源**：**Poly Haven**（`https://polyhaven.com/a/<id>`；官方 API `https://api.polyhaven.com/files/<id>` 2k glTF + 贴图；2026-12-21 下载，`artifacts/dl_ph_model.py`，缓存 `artifacts/ue/asset_research/ph/<id>/` 不入 git）。全部 **CC0 1.0**；作者经 Poly Haven API `/info/<id>` 查询登记。
> **处理（glTF → GLB）**：Blender 4.5 后台脚本 `artifacts/ue/sl_blender_prep.py -- convert`：`import_scene.gltf` → 保留原材质/贴图/节点 → `export_scene.gltf(export_format='GLB', export_yup=True, export_apply=True, export_image_format='AUTO')` 将 diffuse / normal(GL) / ARM 2K JPEG **内嵌**为单文件；**不改网格/UV/材质参数/贴图**。转换后 Cycles 预览 6/6 贴图保留（`artifacts/ue/sl_props_prev/*.png`）。入库 `public/models/props/<name>.glb`（6 个，合计 66,234,284 B ≈ 63.17 MiB）+ `SOURCES.md`；`import_assets.py` `EXTRA_GLOBS` 增 `("prop","props")` → `/Game/Shanhai/prop/<name>/`（6 组 / 22 StaticMesh / 27 Texture2D / 9 Material，本地生成 ≈178 MB / 58 文件）。实测尺寸/底点/中心见 `artifacts/ue/sl-bounds.txt` 与 `public/models/props/SOURCES.md`。

| # | 名称 / `<name>.glb` | Poly Haven 作者 | 来源 URL | 许可 | 实测尺寸 长×深×高 (cm) | 游戏缩放 | 摆放 | 用途 / 落位 |
|---|---|---|---|---|---|---|---|---|
| 1 | **Painted Wooden Bench** / `painted_wooden_bench` | Kirill Sannikov | https://polyhaven.com/a/painted_wooden_bench | CC0 1.0 | 116.5×49.7×88.9 | ×1.05 | 20 | 做旧深红实木长椅——大道两侧 9 面路 + 广场 4 面喷泉 + 江边 7 面江（替换原 13 张程序化木椅） |
| 2 | **Metal Trash Can** / `metal_trash_can` | GurJas Studios | https://polyhaven.com/a/metal_trash_can | CC0 1.0 | 单只 61.3×55.2×90.6（整组两只 184.7） | ×0.92 | 6 | 镀锌铁皮垃圾桶（跳过 `rust` 锈蚀款，每只 4 部件）——公交站旁/长椅旁/kiosk 旁/广场入口/江边/中心仓 |
| 3 | **Fire Hydrant** / `fire_hydrant` | Gonçalo Felício | https://polyhaven.com/a/fire_hydrant | CC0 1.0 | 单只 27.5×31.8×79.9（整组红+旧 87.5） | ×1.00 | 4 | 红色消防栓（跳过 `aged` 做旧款，每只 5 部件）——老街道/广场入口/月台前/江边路缘 |
| 4 | **Concrete Road Barrier** / `concrete_road_barrier` | Amal Kumar | https://polyhaven.com/a/concrete_road_barrier | CC0 1.0 | 154.5×63.9×83.1 | ×1.00 | 3 | 混凝土防撞墩——中心仓 apron 养护区 2（错位围挡，留 0.8 m 通道）+ 月台西角 1；最低点 −0.8 cm 补偿贴地 |
| 5 | **Planter Box 01** / `planter_box_01` | James Ray Cock | https://polyhaven.com/a/planter_box_01 | CC0 1.0 | 91.3×41.4×42.5 | ×1.00 | 7 | 做旧木花箱（扫描件为空箱；叠加 2–3 个低矮程序化绿篱团）——老街道店前 3 + 山海中心入口 2 + 滨江生鲜橱窗 2 |
| 6 | **Utility Box 02** / `utility_box_02` | James Ray Cock | https://polyhaven.com/a/utility_box_02 | CC0 1.0 | 92.0×43.2×112.0 | ×1.00 | 4 | 绿色路边配电箱——老街道右/左各 1、路口前右侧 1、生鲜西巷口 1（贴建筑一侧） |
| — | **合计** | 6 种 | — | CC0 1.0 | — | — | **44 件 / 78 组件** | 长椅 20 + 花箱 7 + 垃圾桶 6×4 + 消防栓 4×5 + 防撞墩 3 + 配电箱 4 |

- **未入库已下载候选**：`exterior_aircon_unit`（多材质/透明贴图 25 MB）、`street_lamp_01`、`modular_factory_facade` / `modular_urban_apartments_facade`（大套件）。
- **已删除的旧程序化件**：`ShanhaiCity.cpp` `BuildFurniture` 的 `CityBench`×9（及挂桶）、4 个店前花箱循环、`BuildRiverside` 的江边长椅循环；其余程序化街景（路灯/竖招横幅/路牌/护栏/树池/候车亭/喷泉/花坛/kiosk/月台/游船）保留。


## 2e. Fab / Quixel Megascans 免费扫描件（2026-12-21 23:04 / 23:29 两批共 19 件 / ≈1.0 GB · DOWNLOADED；山海城扫描临街楼接入中）

> **批次 2（23:29 追加 13 件 / 795.6 MiB，海岸渔村/码头 + 山道茶驿/山集素材）**：`Painted Wooden Door`（`d2f56968-…`，3 mesh 1.54×3.32×0.17 m）、`Framed Wooden Window`（`cf797310-…`，1.61×2.54×0.33）、`Modular Building Base Kit`（`e010baca-…`，4 mesh 4.00×4.00×0.355）、`Wooden Boat`（`44ddaeb1-…`，0.99×0.40×4.02）、`Rope Coil`（`8ec7aab4-…`，0.18×0.24×0.18）、`Wooden Barrel`（`a9d0d237-…`，0.70×0.97×0.69）、`Old Wooden Crate`（`c94e4a8b-…`，0.48×0.23×0.26）、`Smoked Fish`（`e0b85907-…`，0.30×0.04×0.05）、`Modular Wooden Wall Kit`（`6f7b244d-…`，5 mesh 2.25×2.25×0.75）、`Japanese Stone Lantern`（`df421cf4-…`，0.58×1.52×0.60）、`Japanese Decorative Lantern`（`07f8fd7d-…`，raw，0.30×0.79×0.29）、`Old Stove`（`dc16c790-…`，0.35×0.83×0.37）、`Clay Pitcher`（`bfce80f1-…`，raw，0.19×0.32×0.19）——全部 Quixel Megascans，Free / Fab Standard License / `Generated with AI: No`；文件在 `artifacts/fab/`（gitignore）+ `manifest2.json` + `previews/`，清单/链接/用途详见 [`FAB_SCANS.md`](FAB_SCANS.md)，选材与拼装规划见 [`SCAN_SCENE_PLAN.md`](SCAN_SCENE_PLAN.md)。**尚未接入**（下一棒 `scene-scans`：海岸渔村/码头、山道茶驿）。
> 用户指示：用 Edge 已登录的 Fab（Epic Games）账号下载**免费**扫描件、不买付费包。通过网页 **Download → converted files → glb → High quality** 下载到 `Downloads` 后复制到 `artifacts/fab/`（gitignore）+ `manifest.json`；**目前未进 UE、未在场景使用**。完整台账（SHA-256 / 实测 bbox / 拼装计划）见 [`docs/FAB_SCANS.md`](FAB_SCANS.md)。
> 许可：**Fab Standard License**（页面列 Personal + Professional；Free；Allows usage with AI: Yes；**Generated with AI: No**）——可作游戏资产，不得单独转售/再分发原始素材。

| # | 素材 | 来源 / 链接 | 许可 | 文件（`artifacts/fab/`） | 实测尺寸 | 状态 |
|---|---|---|---|---|---|---|
| 1 | Modular Building Wall Kit（带旧木窗的灰泥墙 5 件套） | Quixel Megascans · https://www.fab.com/listings/88e47d34-b536-4149-81cc-39820764e630 | Fab Standard License（Free） | `modular_building_wall_kit_vjtadajdw_high.glb` 36,679,116 B · SHA-256 `2e0fc6ea…e28be3` | 整组 4.00×3.01×1.00 m（5 mesh） | DOWNLOADED · 待接入 |
| 2 | Roof Tile（红陶筒瓦/板瓦单件） | Quixel Megascans · https://www.fab.com/listings/d2d20427-ce69-4e41-bc55-55fcb9fe11fe | 同上 | `roof_tile_tmsmfdviw_high.glb` 21,891,816 B · SHA-256 `8494529b…a22c09` | 0.22×0.062×0.152 m | DOWNLOADED · 待接入 |
| 3 | Old Wooden Door（做旧木格玻璃双开门） | Quixel Megascans · https://www.fab.com/listings/80e384cb-a50a-4721-8304-71903945ff69 | 同上 | `old_wooden_door_wbdjciudw_high.glb` 34,919,224 B · SHA-256 `5c731706…954efc` | 1.406×2.331×0.092 m | DOWNLOADED · 待接入 |
| 4 | Old Wooden Window（旧木窗，12 格） | Quixel Megascans · https://www.fab.com/listings/a093a890-4f09-4575-adde-e316f16d7bb5 | 同上 | `old_wooden_window_vmfwcabdw_high.glb` 41,401,212 B · SHA-256 `774d4af8…3e3b7e` | 1.275×2.032×0.104 m | DOWNLOADED · 待接入 |
| 5 | Modular Shrine Roof Top（传统瓦屋面+屋脊，带瓦当/滴水） | Quixel Megascans · https://www.fab.com/listings/a8e5e86e-e87d-42f7-9ea4-66c22d1250be | 同上 | `modular_shrine_roof_top_wkkmfaodw_high.glb` 39,247,340 B · SHA-256 `d4f2e8c2…fabb0f` | 2.377×0.844×2.334 m | DOWNLOADED · 待接入 |
| 6 | Modular Shrine Roof Bottom（下层瓦面+檐口） | Quixel Megascans · https://www.fab.com/listings/81ee97bf-979a-447d-8fd4-ea76a6ae9dff | 同上 | `modular_shrine_roof_bottom_wkkmej0dw_high.glb` 44,019,712 B · SHA-256 `ff74641c…a948f9` | 2.377×1.194×2.334 m | DOWNLOADED · 待接入 |

- 已在库未下：`Industrial Miscellaneous Plank Bar Wood Weathered 04`（Quixel Megascans）。
- 候选（未下载）：Chinese Fan Palm（仅 fbx/gltf）/ Evergreen、Wooden Wheel、Old Wooden Bucket、Large Clay Jug、Historic Bazaar Kettle/Basket/Sack/Lamp 系列、Freepoly `Scan Door Brick Wall Building`（免费档）；KHS/KCISA 韩国宫阙扫描（CC-BY，1–14 GB）未下。
- 不买：Fab 上整栋江南/中国古镇包（Ancient Chinese City Environment、Modular Chinese Canal Town、ChineseWaterTownPack、Chinese Rural Housing、Arcade streets shophouse Building 等，¥300–2000）。

## 2f. Fab/Megascans 扫描件拼装产物 · 山海城扫描临街楼（3 款 GLB · IN_USE，2026-12-22 00:40 新增；M3.2 体验升级 · task-27）

> 本小节只登记 **task-27 的拼装产物**；源件 6 件（+lead 追加 13 件）的下载台账见上 §2e（由 lead 维护，未改既有行）。产物由 [`tools/blender/scanned/build_scanned.py`](../tools/blender/scanned/build_scanned.py) 用 5 个 Megascans 源件在 Blender 4.5 里拼装，[`downsample_glb.py`](../tools/blender/scanned/downsample_glb.py) 把 4096² 贴图降到 1024² JPEG q88 重打包；**没有新生成贴图**。

| 产物（`public/models/scanned/`） | 拼装内容（源件 → 用法） | 尺寸 / 高度 | 顶点 / 三角 | GLB | 场景落位 |
|---|---|---|---|---|---|
| **S1_OldPlasterHouse.glb**（灰泥旧窗排屋） | 墙套件 `_004` 深框灰泥墙 ×4（正面 2 开间×2 层）+ `_003` 齐平墙板 ×6（侧/背）+ `_000` 灰泥柱 ×5；Old Wooden Window ×3（一层 1 + 二层 2）；Old Wooden Door ×1（一层）；Shrine Roof Bottom `_000` 单坡片 ×6（前 3 + 后 3）；山墙灰泥三角 ×2 | 墙体 5.8×5.6 m；总高 7.30 m（墙 6.00 + 瓦顶 1.35 m 坡高，檐出 0.35 m） | 323,501 / 564,687 | **19.43 MB**（4 材质 / 12 张 1024²） | 老街 4 栋：R1 S82.0–87.8；L2 S79.7–85.5、S93.9–99.7；R3 S156.2–162.0 |
| **S2_OldShopfront.glb**（老街铺面 · 三开间） | 墙套件 `_004` ×6（正面 3 开间×2 层）+ `_003` ×6 + `_000` ×7（4 角 + 2 分间柱）；Old Wooden Window ×5（一层 2 + 二层 3）；Old Wooden Door ×1（居中）；单坡片 ×6；山墙 ×2 | 墙体 6.8×5.8 m；总高 7.30 m | 376,686 / 650,941 | **22.57 MB** | 老街 3 栋：R1 S88.5–95.3；L2 S71.2–78.0；R3 S165.6–172.4 |
| **S3_NarrowTownhouse.glb**（三层窄楼） | 墙套件 `_004` ×6（正面 2 开间×3 层）+ `_003` ×9 + `_000` ×5；Old Wooden Window ×5（一层 1 + 二层 2 + 三层 2）；Old Wooden Door ×1（一层）；单坡片 ×6；山墙 ×2 | 墙体 5.0×5.6 m；总高 9.65 m（墙 8.46 + 瓦顶 1.25 m） | 408,112 / 707,916 | **24.26 MB** | 老街 3 栋：R1 S96.0–101.0；L2 S87.2–92.2；R3 S147.6–152.6 |

- **统一规格**：米制；正面 = 局部 +Y（Blender −Y → glTF +Z → UE +Y）；X 居中、原点 = 灰泥墙体平面中心、底 z=0；含出檐 bbox `(W+0.5)×(D+0.7)×H`（S1 6.343×6.446×7.296、S2 7.350×6.648×7.296、S3 5.538×6.446×9.651）；材质 `Mat_ScanWall` / `Mat_ScanWindow` / `Mat_ScanDoor` / `Mat_ScanRoofBottom`（basecolor + normal + ORM，1024² JPEG q88，双面）；源件 SHA-256 / Fab 链接 / 许可（**Fab Standard License**，Free，`Generated with AI: No`；不得单独转售/再分发源素材）见 `public/models/scanned/SOURCES.md` 与 `docs/FAB_SCANS.md`。
- **UE**：`import_assets.py` `EXTRA_GLOBS += ("scan","scanned")` → `/Game/Shanhai/scan/<Name>/`（3 组，各 1 StaticMesh + 4 材质 + 12 贴图；`imported_assets.json` **229 组 / 1348 静态网格**，`ShanhaiAssets.generated.inl` 同步）；`unreal/Content/Shanhai/scan/` 本地生成 ≈180 MB，gitignore 不入库。
- **场景**：`ShanhaiCity.cpp` `ScanRows` 替换老街 3 个临街地块（R1/L2/R3）为 10 栋（S1×4、S2×3、S3×3；替换 5 个 mint.gg 临街子槽位 → 临街 60 mint + 10 扫描 = 70，天际线 74 不动，`City buildings: spawned=144/144`，`scanned=10`）；`ShanhaiBuildings.h` `namespace ShanhaiScanned` 表（尺寸 + 门位/窗位供夜窗）；`AddScannedBuilding` / `DressScannedFacade` / `ShopSignBoard(MaxH)` / `BladeSign(BaseZ)`；招牌/竖招/广告/行人/道具/车流/停车/UI/存档/合同未改。
- **验证**：`city` 11（settle 3236）、`citytour` 6、`lines` 9（4224/4314）、`veh` 4、新 `scans` 5 全绿 0 Fatal/Assertion（`scans` 首跑 5 张、一次复跑只落 00、01:20 在 scene-scans 01:06 构建上再复跑 57 s 5 张全部落盘，96–99 取复跑帧；`sc-scans.log`）；`sc-bench.csv` 6/6 达门槛（干净机；city High 97.73/119.65，1% low 34.15/98.77，p99 19.97/9.89）；`docs/screenshots` 96 → **100 张**（新增 **96–99**：96 老街入口日景 / 97 S146 第三排 / 98 S68 夜街 / 99 S76 夜近景；重拍 44–54/75–83/84–87/88–91/92–95；100–103 为 task-28 另加）。详见 README 新章「Fab 扫描件落地…」与「实机验收记录」置顶。

## 2g. Fab/Megascans 扫描件拼装产物 · 「别的场景」海岸渔村/码头 + 山道茶驿/山神庙（13 款 GLB · IN_USE，2026-12-22 01:10 新增；M3.2 体验升级 · task-28）

> 本小节只登记 **task-28 的拼装产物**；源件 16 个（批次 2 全部 13 件 + 复用批次 1 的灰泥墙 `_004` 与 Shrine Roof Top/Bottom，下载台账 / SHA-256 见上 §2e 与 [`FAB_SCANS.md`](FAB_SCANS.md)，lead 维护，未改既有行）。全部由 [`tools/blender/scanned/build_coast.py`](../tools/blender/scanned/build_coast.py) / [`build_mountain.py`](../tools/blender/scanned/build_mountain.py) / [`build_props.py`](../tools/blender/scanned/build_props.py)（共用 [`scene_asm.py`](../tools/blender/scanned/scene_asm.py)）在 Blender 4.5 拼装，[`downsample_glb.py`](../tools/blender/scanned/downsample_glb.py) 把贴图降到 **1024² JPEG q86**；**没有新生成贴图**。源件全部 **Quixel Megascans · Free · Fab Standard License · Generated with AI: No**（摄影测量扫描，非 AI 生成）；不得单独转售/再分发源素材。

| 产物（`public/models/scanned/`） | 拼装内容（源件 → 用法） | 尺寸 / 总高 | 顶点 / 三角 | GLB | 场景落位 |
|---|---|---|---|---|---|
| **B1_FishingCottage.glb**（渔村灰泥石屋） | Base Kit `_000` 切 0.46 m 石墙脚壳四面（前 3 段 + 侧/背）+ `_001` 砖柱切 1.7 m 烟囱；灰泥 `_004` ×8（正面 2 + 两侧各 2 + 背 2）；**Painted Wooden Door** ×3 mesh（框 + 两扇，门 1.54×2.30 m 叠盖左开间窗洞、借灰泥窗套作门套）+ **Framed Wooden Window**（缩 0.86 → 1.39×2.18 m，压右开间）；Shrine Roof `Top_001 + Bottom_003` 完整四坡瓦顶（6.6×6.4 m，出檐 0.5 m，sz 2.30） | 墙体 5.6×5.4 m；总高 **5.254 m**（bbox 6.6×6.4） | 190,057 / 327,583 | **12.79 MB**（6 材质 / 18 张贴图） | 海岸 S=123.0 · lat −17.6 · yaw +95° · Z 3.22 |
| **B2_FishingShed.glb**（渔村木棚/货栈） | 雕木墙套件 `_001` ×7（背 2 + 两侧各 1 + 正左半 1 + 木地板 4 平铺）、`_003` 方柱 ×5（4 角 + 正中断面柱）；Base Kit 石脚 0.32 m（切壳四面）；正面左半封闭、右半敞开 1.5 m；Shrine Roof `Top_001 + Bottom_003`（5.4×4.8 m，sz 1.08） | 墙体 4.4×3.8 m；总高 **3.53 m**（bbox 5.4×4.8） | 159,409 / 264,131 | **10.57 MB**（4 材质 / 12 张） | 海岸 S=135.2 · lat −15.0 · yaw +85° · Z 3.07 |
| **C1_MountainTeaShed.glb**（山道茶棚） | 石台基 0.38 m（Base Kit 切壳四面 4.7×3.9）+ 雕木地板 4 片（0.365 m）；雕木 `_001` ×6（背 2 + 侧 2 + 地板 2 已在别处计）+ 正面角柱 `_003` ×4 + 深雕门垛 `_002` ×2（凸 0.42 m）→ 2.45 m 敞口；Shrine Roof `Top_001 + Bottom_003`（5.7×4.9 m，出檐 0.55 m，sz 1.15） | 墙体 4.6×3.8 m；总高 **3.822 m**（bbox 5.7×4.9） | 129,117 / 213,595 | **8.95 MB**（4 材质 / 12 张） | 山路 S=130.5 · lat +13.4 · yaw −94° · Z 2.34 |
| **C2_MountainShrine.glb**（山神小龛） | 石基 0.32 m（Base Kit 切壳 1.6×1.4）+ 雕木台面；雕木 `_001` ×4 围合龛身 1.0×0.8×1.15 m（缩 0.44×0.36×0.51）；Shrine Roof `Top_001 + Bottom_003` 小四坡顶 1.72×1.62 m（sz 0.52） | 1.6×1.4 m 石基；总高 **1.821 m**（bbox 1.72×1.62） | 100,689 / 170,255 | **6.96 MB**（4 材质 / 12 张） | 山路 S=139.6 · lat +11.6 · yaw −82° · Z 2.24 |

**9 件独立小景 `P_*.glb`**（每件 1 StaticMesh / 1 材质 / 3 张 1024²；X/Y 居中、底 z=0；均可由 UE 任意复用）：

| 产物 | 源件（Fab 标题） | 实测尺寸 (m) | 三角 | GLB | 落位（×数量） |
|---|---|---|---|---|---|
| `P_Boat.glb` | Wooden Boat | 0.988×4.016×0.396 | 28,080 | 1.29 MB | 海岸 S129.3 / lat −11.35 / 32° 斜拖上草坡 ×1 |
| `P_Barrel.glb` | Wooden Barrel | 0.695×0.694×0.967 | 17,696 | 1.04 MB | 海岸鱼摊 ×2（1 件缩 0.86）；茶棚内 ×1 |
| `P_Crate.glb` | Old Wooden Crate | 0.482×0.259×0.227 | 16,978 | 1.09 MB | 海岸鱼摊 ×3（叠 + 熏鱼台）；茶棚内 ×2（叠，陶壶置顶） |
| `P_RopeCoil.glb` | Rope Coil | 0.179×0.181×0.236 | 15,030 | 1.46 MB | 海岸鱼摊 ×1；茶棚内 ×1 |
| `P_SmokedFish.glb` | Smoked Fish | 0.302×0.050×0.039 | 13,312 | 0.93 MB | 海岸鱼摊木箱顶 ×3 |
| `P_StoneLantern.glb` | Japanese Stone Lantern | 0.577×0.602×1.522 | 17,406 | 1.41 MB | 山路 S128.6 / 132.6 / 137.3（lat 9.9/9.9/10.4）×3 |
| `P_DecoLantern.glb` | Japanese Decorative Lantern（raw） | 0.295×0.293×0.792 | 20,000（源 1,000,000 → Decimate 0.020） | 1.33 MB | B1 檐下 ×2；C1 檐下 ×2 |
| `P_Stove.glb` | Old Stove | 0.353×0.373×0.832 | 12,530 | 0.88 MB | 茶棚内 ×1（炉火暖点光） |
| `P_ClayPitcher.glb` | Clay Pitcher（raw） | 0.192×0.192×0.318 | 25,000（源 1,000,000 → Decimate 0.025） | 0.90 MB | 茶棚内 ×2（箱顶 + 地面） |

- **统一规格**：米制（1 unit = 1 m）；正面 = 局部 +Y（Blender −Y → glTF +Z → UE +Y）；X/Y 居中、底 z=0（B1/B2/C1/C2 以含出檐 bbox 居中）；材质命名清晰：`Mat_Scan_PlasterWall / PaintedDoor / FramedWindow / StoneBase / RoofTop / RoofBottom / CarvedWood / Boat / Barrel / Crate / RopeCoil / SmokedFish / StoneLantern / DecoLantern / Stove / ClayPitcher`（全部双面，保留源扫描件 basecolor + normal + ORM，1024² JPEG q86）。成品合计 ≈ **49.6 MB**（4 栋 39.3 MB + 9 件小景 10.3 MB）。
- **拼装脚本**：`scene_asm.py`（`Asm` 复制/摆位、`cut_shell` 切壳+切面封盖+最近 UV、`add_hip_roof`、`finish` 合并/居中/导出）；`probe_coast.py`（13 源件逐 mesh 实测 → `artifacts/scene_scans/probe/probe_coast.json`）；`build_coast.py`（B1/B2）、`build_mountain.py`（C1/C2）、`build_props.py`（9 件 P_*）；`downsample_glb.py` 复用 task-27。预览 `artifacts/scene_scans/previews/`（Cycles 840×740 ×3 角度 + `_sheet.jpg`）、报工 `artifacts/scene_scans/build_report.json`、原始 GLB `artifacts/scene_scans/raw/`（不入库）。
- **UE**：`import_assets.py` `("scan","scanned")` 自动发现 → `SHANHAI_IMPORT_ONLY=scan` 导入 `/Game/Shanhai/scan/<Name>/`；`imported_assets.json` **242 组 / 1361 静态网格**（`scan` 16 组 = S1–S3 + B1/B2/C1/C2 + 9 P_*）；`ShanhaiAssets.generated.inl` 同步；`unreal/Content/Shanhai/` gitignore 不入库（新 13 组本地 ≈ +190 MB）。
- **场景**：`ShanhaiTruck.cpp` 末尾 `BuildSceneScans()`（+≈230 行；`BuildTruckWorld()` 非城市场景调用）→ 海岸渔村（B1+B2+P_Boat+鱼摊小景+檐下纸灯×2+暖灯×3+碎石垫层×4，S118–140 陆侧草坡）+ 山路茶驿（C1+C2+P_StoneLantern×3+棚内小景+檐下纸灯×2+暖灯×4+垫层×5 + `ScatterTruckTrees` 清树 S124–142.5/lat6.5–27）；`ShanhaiGameMode.h` +1 声明；`ShanhaiAuto.cpp` 新 `villages` 展示脚本（6 张 `ue-sc-*`）；`ShanhaiGameMode.cpp` 白名单 +`villages`。不占车道/护栏，基座取占地最高地形 −0.18 m，垫层碎石（`M_VertexPaint`）。
- **验证**：`villages` 54 s/6 张、`coast` 75 s/6 张（settle 2804）、`shots` 54 s/8 张（2588）、`city` 69 s/11 张（3236；扫描楼 10/10、144/144）、`lines` 65 s/9 张（4224/4314）全部 0 Fatal/Assertion，原档 `72ABABD9…` 还原；`ss-bench.csv` **6/6 达门槛**（highway High 83.27/80.82、city High 99.16/99.58，1% low 51.19/54.38、45.06/45.05，p99 14.45/15.48、17.01/17.24 ms）；`docs/screenshots` 103 张（新增 100–103；重拍 01–08、37–42）。详见 README 新章「别的场景：海岸渔村 + 山道茶驿…」、ROADMAP §6 01:10 条、`public/models/scanned/SOURCES.md` 第 6 节。

## 3. Fab 免费区候选（需登录；未下载、未使用）

| 候选 | 来源 | 许可 | 说明 |
|---|---|---|---|
| Jiangnan Ancient Water Town Kit、Asian Canal Environment、Wooden Boat、Semi Truck 等 Top20 | Fab（fab.com） | Fab 各资产自带许可（免费区多为 CC-BY/自定义） | 已登记在 `docs/asset_catalog_scout.md`；本次未取用，全部由自建 Blender 套件替代；付费推荐项（如 Jiangnan Ancient Water Town Kit $34.99）**未购买、未使用** |

## 4. 字体 / 音效 / 其它（2026-12-21 13:xx 更新：OFL 字体已进运行时并随包；音频已实装）

| 名称 | 来源 | 许可 | 用途 | 状态 |
|---|---|---|---|---|
| **Noto Sans SC Regular / Bold**（`NotoSansSC-Regular.ttf` 10,540,644 B、`NotoSansSC-Bold.ttf` 10,530,408 B） | Google Fonts / Adobe（`google/fonts` 仓库 `ofl/notosanssc`，静态 TTF v2.004-H2） | **SIL Open Font License 1.1**（Reserved Font Name 'Source'）；原样打包、未修改/未改名/未子集化 | **运行时 UI**：正文、粗体、数字（Slate `FontRegular/FontBold/FontNumeric`） | **IN_USE（已随仓库与包分发）**：`unreal/ThirdParty/Fonts/` 入库；`run-ue.ps1`/`package.ps1` 白名单同步进 `unreal/Content/Fonts/`；详见 `docs/FONT_PLAN.md` §10 |
| **霞鹜文楷 LXGW WenKai Regular**（`LXGWWenKai-Regular.ttf` 25,928,940 B，v1.530） | LXGW（https://github.com/lxgw/LxgwWenKai），基于 Klee One | **SIL Open Font License 1.1**（Reserved Font Names）；原样打包、未修改 | **运行时 UI**：标题/品牌字（Slate `FontDisplay`：主菜单「山海之间」、合同名、结算/暂停大字等） | **IN_USE（已随仓库与包分发）**：`unreal/ThirdParty/Fonts/`；OFL 原文 `LXGWWenKai-OFL.txt` |
| OFL 许可与说明文件（`OFL.txt`、`NotoSansSC-OFL.txt`、`LXGWWenKai-OFL.txt`、`README.md`、`SHA256SUMS.txt`） | 上游 OFL 原文 + 项目撰写 | — | 字体许可留档与校验 | **随仓库/包分发**：`unreal/ThirdParty/Fonts/` 8 文件共 47,034,570 B；新包 `Shanhai/Content/Fonts/` 8 文件、顶层 `Licenses/Fonts/` 5 文件（3 份 OFL + README + SHA256SUMS）、`NOTICES.txt`（11,971 B）追加 OFL 全文并保留 FreeType 声明 |
| ~~Microsoft YaHei（msyh.ttc / msyhbd.ttc）、KaiTi（simkai.ttf）、SimHei（simhei.ttf）~~（**已从运行时清除**） | 本机 Windows 字体目录 | 系统字体许可，**不随仓库/交付包分发** | 旧运行时 UI（已替换）；旧本机备份在 ignored `artifacts/ue/old-fonts-backup/`；旧包目录已删除（13:44 收尾）；任何历史备份含旧字体均**禁止分发** | **REMOVED（运行时/新包 0 个）**：新包路径与 `Manifest_UFS/NonUFS` 无 msyh/simkai/simhei/YaHei/SimHei（`Manifest_UFS` 仅引擎自带 Roboto/Droid `.ufont` 7 条）；旧原型 UFont `Content/Shanhai/UI/Fonts/{YaHei,YaHeiBold,SimHei}` 已备份删除；脚本白名单清理 + 守卫 |
| Impact / Arial（系统字体，仅构建期） | 本机 Windows | 系统许可（仅栅格化为像素，**不携带/不分发字体文件**） | 离线脚本把招牌英文副标题烘焙进 `unreal/art_src/sign_*.png` 与城市招牌图集 `unreal/art_src/city_signs.png`（`make_city_signs.py`） | 仅烘焙为 PNG，不随包分发字体；如法务要求全链路开源可后续迁 OFL 重烘 |
| 音效（7 个 WAV） | **项目原创**：`tools/audio/make_audio.py`（纯 Python + numpy，确定性种子程序化合成，无第三方采样/音频库素材） | 项目原创（无第三方许可/署名义务） | 引擎 `engine_loop`、路噪 `road_loop`、汽笛 `horn`、水乡环境 `canal_ambience`、摇橹 `oar_loop`、结算/靠泊提示 `chime`、UI 点击 `ui_click` | **IN_USE**：`assets/audio/` 7 文件 1.25 MiB（git 跟踪）；经 `unreal/scripts/import_audio.py` 导入 `/Game/Shanhai/Audio`；无音乐/电台；**尚未人耳试听调校**（自动仅验证 7/7 加载） |

## 5. 自建 Blender / 脚本资产（项目原创，登记出处）

| 套件 / 资产 | 生成脚本与工具 | 输出（`public/models/`） | 说明 / 文档 |
|---|---|---|---|
| 重卡外观（牵引车 47 件套件 + 挂车 46 件套件） | `tools/blender/truck-exterior/` | `truck/tractor.glb`、`truck/trailer.glb` | 标准节点 `WHEEL_steer_L/R`、`WHEEL_drive_L1/L2/R1/R2`、`WHEEL_trailer_*`；`truck/exterior/MANIFEST.md` |
| 重卡驾驶室内舱（36 个 `MOD_*` + `STEER_WHEEL`） | `tools/blender/truck-interior/` | `truck/cab_interior.glb` | 仪表台/双联屏/中控/座椅/后视镜/手机架/方向盘；`truck/interior/REPORT.md` |
| 枫桥号货船外观（71 件 `KIT_*`） | `tools/blender/ship-exterior/` | `ship/boat.glb` | 标准节点 `RADAR`、`FLAG`、`HELM`；`ship/exterior/MANIFEST.md` |
| 枫桥号驾驶舱内舱（83 个 `WH_*`/`BOW_*` + `HELM`） | `tools/blender/ship-interior/` | `ship/wheelhouse.glb` | 舵轮/罗盘/车钟/灯笼/窗棂；`ship/interior/MANIFEST.md` |
| 乌篷船 | 其他子智能体 / sampan | `sampan.glb` | 运河点缀 |
| 植被 12 种 + 21 套件 | `tools/blender/vegetation/` | `vegetation/*.glb`、`vegetation/kit/` | pine/fir/maple/ginkgo/camphor/willow/bamboo/shrub/grass/reeds/flowers/rock；`vegetation/MANIFEST.md` |
| 江南水乡建筑（60 件 `ARCH_*` 套件 + 7 示例） | `tools/blender/architecture/`（`arch_kit.py`、`arch_parts.py`、`arch_props.py`、`assemble_house.py`、`build_architecture.py`、`make_textures.py`） | `architecture/kit/*.glb`、`architecture/examples/{House_A..D,TeaHouse,Pagoda,DockGate}.glb`、`previews/` | 7 示例由套件规则拼装；终版修复瓦面后重导（House_A 49.6k tris … Pagoda 107.4k）；`architecture/MANIFEST.md`、`tools/blender/architecture/REPORT.md` |
| 运河三桥（30 件 `BR_*` 套件 + 3 桥） | `tools/blender/bridges/` | `bridges/kit/`、`bridges/{TongjiBridge,YanyuBridge,Hongqiao}.glb`、`previews/` | 通济桥（石拱，41k tris）、烟雨廊桥（廊屋，74k）、虹桥（红钢拱，67k）；净空与靠台点见 `bridges/MANIFEST.md` |
| 物流园（30 件 `LOG_*` 套件 + 4 组装） | `tools/blender/logistics/` | `logistics/kit/`、`logistics/{ColdChainWarehouse,YunlingDepot,GantryCrane,Containers}.glb`、`previews/` | 冷链仓 52×26 m、云岭配送中心 38×22 m；`logistics/MANIFEST.md` |
| 程序材质 / 水面法线 / 招牌 / 城市招牌图集 | `unreal/scripts/gen_art_assets.py`、`unreal/scripts/make_materials.py`、`unreal/art_src/make_city_signs.py`、`tools/blender/*/make_textures.py` | `unreal/art_src/{sign_coldchain,sign_yunling,water_normal,city_signs}.png`、`/Game/Shanhai/Materials/*` | **24 个 UE 材质**（含 M2.3 新增 `M_CitySigns`、`M_CityGlow`）；`city_signs.png` 为 4096×2560、44 格 CJK 招牌图集（项目原创）；车/船/建筑贴图由各 Blender 管线生成；离线烘焙脚本使用本机系统字体生成位图，不分发字体文件（运行时字体见 §4） |
| 程序地形 / 公路 / 运河水面与驳岸 / 步道 / 石栏 / 散布 / **山海城街区** | C++：`unreal/Source/Shanhai/{ShanhaiTruck,ShanhaiCanal,ShanhaiMesh,ShanhaiCity}.cpp`（`ShanhaiCity.cpp` 约 2000 行、零新 GLB） | 运行时生成 | 见 README「资产来源与建模原则」「山海城」；城市 35 地块、牌楼、市民广场、58 m 山海中心大厦、信号灯路口、滨江大道、城配月台、49 路灯、77 行道树、16 城市车流等均为程序化生成（项目原创） |

## 6. 引擎与运行时

| 名称 | 来源/许可 | 说明 |
|---|---|---|
| Unreal Engine 5.9.0 | Epic Games，按 EULA 使用；本会话代用户接受 EULA 并安装 | 引擎本体、Interchange 插件、DDC、编译产物不在仓库中 |
| Interchange 基础材质 `M_Default` / `M_ClearCoat`（`/InterchangeAssets/gltf/`） | 引擎自带 | 本机用 `fix_interchange_materials.py` 给二者补 `used_with_instanced_static_meshes`（供 HISM 植被）；非仓库内容，新机器需重跑 |
| 引擎自带字体（`Engine/Content/EngineFonts/Faces/*.ufont`：Roboto/DroidSans 等 7 个） | 引擎自带 | 仅引擎 UFS 清单出现，与本项目 UI 中文字体无关；新包无旧项目中文字体 |
| 运行时加载插件/模块 | 引擎自带/Epic EULA | `Shanhai.uproject` 启用 ProceduralMeshComponent（运行时）与 PythonScriptPlugin / EditorScriptingUtilities（仅 Editor，不进发行包）；`Shanhai.Build.cs` 依赖 Core/CoreUObject/Engine/InputCore/EnhancedInput/Slate/SlateCore/ApplicationCore/RenderCore/ProceduralMeshComponent/Json/JsonUtilities |
| 打包许可留档（2026-12-21 13:44 包实测） | 项目维护 + 上游 OFL 原文 | `Shanhai/Content/Fonts/` 3 TTF + 5 文本；顶层 `Licenses/Fonts/` 5 文件；`NOTICES.txt` 11,971 B 保留 FreeType 声明并追加两套 OFL 全文；旧包目录已删除；任何历史备份含旧版权字体均**禁止分发** |

## 7. 旧 Web 原型（冻结参考）

`src/` 等目录保留 Three.js r187 + TypeScript + Vite 版本与 WebAudio 合成音效；其依赖（Three.js、Vite 等）按各自许可证；Web 版未使用外部模型/贴图，全部为代码/Canvas 程序化或自建 GLB。

## 8. 2026-12-22 反馈优化轮（未打包）

| 类别 | 来源 / 位置 | 许可 | 用途 | 备注 |
|---|---|---|---|---|
| **Natural Earth 地理数据** | `artifacts/ue/ShanhaiAtlas-{countries,provinces,rivers,places}.zip`（本机，不入库）；烘焙产物 `unreal/Source/Shanhai/ShanhaiAtlasData.inl`，脚本 `tools/ShanhaiAtlas.py` | **Public Domain**（Natural Earth，naturalearthdata.com） | 主菜单中国公路网：国界/海岸、省界、主要河流、城市点；G65/G85 为用城际节点连的**游戏线路示意**，非真实公路线形；非导航地图 | 数据来源记录在 `docs/FEEDBACK_OPTIMIZATION.md` §1；菜单代码 `ShanhaiAtlas.h` + `ShanhaiAtlasMenu.inl` |
| **S4_MarketHouse（山海茶铺）** | `public/models/scanned/S4_MarketHouse.glb`（13.15 MB）；源件为既有 `artifacts/fab/` 的 Modular Wooden Wall Kit / Modular Shrine Roof Bottom、`artifacts/fab_m4/` 的 Historic Bazaar Basket/Sack/Kettle、以及既有 `P_Crate/P_DecoLantern/P_Stove/P_ClayPitcher` | Quixel Megascans · Fab Standard（Free）；文字贴图项目原创 | 三城老街临街茶铺/市集节点（`ShanhaiWorldGen.cpp::BuildCityDepth`，每侧≤2 座/区）；S4 预览入 `docs/screenshots/177` | 逐件清单/尺寸/面数见 `docs/FAB_SCANS.md` 末节与 `public/models/scanned/SOURCES.md`；原始件在本机不入库 |
| **本轮未新下载外部素材** | 浏览器/Edge 仅打开 Fab 页面核对候选；未购买/未下单 | — | 新能见到的产品变化来自本机既有扫描件与代码 | 下一轮若要接入写实卡车驾驶舱，需另找可下载且许可明确的模型并在接入前核验 |

## 9. 2026-12-22 M5 车头 / 挂车外观（truck-visual，未打包）

| 类别 | 来源 / 位置 | 许可 | 用途 | 备注 |
|---|---|---|---|---|
| **Shacman X6000 写实牵引车外观（M5 P1）** | “shacman x6000 Highpoly” by **mormphy** — https://sketchfab.com/models/86b9646fe142444fa259bd4594018f7b — 原始下载 `artifacts/m5_assets/raw/shacman_x6000_highpoly.glb`（不入库）；规整 `artifacts/m5_assets/prepared/shacman_tractor{,_merged}.glb`；成品入库 `public/models/truck/m5/shacman_tractor.glb`（merged 8-mesh 版，8,801,116 B / 207,261 tris / 2 贴图 ≤1024²） | **CC BY 4.0**（https://creativecommons.org/licenses/by/4.0/）；改动：转轴/×1.4705/重定轴、拆 4 轮 `WHEEL_steer_L/R`+`WHEEL_drive_L/R`、山海藏蓝漆 + 项目原创 `SHANHAI` 门贴/前徽标、删除原厂 `SHACMAN`/`X6000` 字标几何、合并车身（98→9 节点） | 第三人称牵引车外饰（`truck/tractor_shacman` 组，4×2 轮表）；第一人称仍用项目自建 `cab_interior.glb`（外饰隐藏）；旧 `truck/tractor` 6×4 留后备。鞍座 (0,1.36,−1.05) 对齐挂车牵引销契约 | 逐项署名/改动/轮毂表见 `public/models/truck/m5/SOURCES.md`；接入/实测见 `docs/M5_TRUCK_INTEGRATION.md`。原型阶段保留少量源模型细节/车牌，**商业发行前复核商标** |
| **M5 三类山海涂装挂车（P0，Plan B）** | 项目原创：`public/models/truck/m5/trailer_{box,reefer,flatbed}.glb`（3.33/3.87/3.37 MiB；60,910/63,744/54,274 tris）；底模 `public/models/truck/trailer.glb`（`tools/blender/truck-exterior/`）+ `tools/blender/m5_truck/build_m5_trailers.py` / `make_m5_textures.py`；木地板 **Poly Haven `brown_planks_03`** by Rob Tuytel（CC0 1.0，https://polyhaven.com/a/brown_planks_03） | 项目原创 + 木地板 CC0 1.0；无第三方署名义务（CC0 已署名） | 厢式 / 冷藏 / 平板三挂车外观（`truck/trailer_{box,reefer,flatbed}` 组）；root=牵引销/地面 −1.36m/前 +Z/`WHEEL_trailer_L1..R3` 契约与旧 `trailer.glb` 一致；按 `ShanhaiCompany::CurrentTrailerType` 切换 | 贴图全部 ≤1024²；见 `public/models/truck/m5/SOURCES.md`、`docs/M5_TRUCK_ASSET_PLAN.md` §5/§9。未采用 CC-BY 候选（Scania/Noblecat/Arsen/NLM）见计划 §2/§6 |
