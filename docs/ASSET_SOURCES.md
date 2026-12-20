# 外部资产登记 / Asset Sources Registry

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

## 3. Fab 免费区候选（需登录；未下载、未使用）

| 候选 | 来源 | 许可 | 说明 |
|---|---|---|---|
| Jiangnan Ancient Water Town Kit、Asian Canal Environment、Wooden Boat、Semi Truck 等 Top20 | Fab（fab.com） | Fab 各资产自带许可（免费区多为 CC-BY/自定义） | 已登记在 `docs/asset_catalog_scout.md`；本次未取用，全部由自建 Blender 套件替代；付费推荐项（如 Jiangnan Ancient Water Town Kit $34.99）**未购买、未使用** |

## 4. 字体 / 音效 / 其它

| 名称 | 来源 | 许可 | 用途 | 状态 |
|---|---|---|---|---|
| Microsoft YaHei（msyh.ttc / msyhbd.ttc）、KaiTi（simkai.ttf）、SimHei（simhei.ttf） | 本机 Windows 字体目录 | 系统字体许可，**不随仓库/交付包分发字体文件** | UE 界面字体、招牌/涂装/匾额文字栅格化（Blender/Pillow 烘焙成贴图） | 运行时由 `run-ue.ps1` 从本机 `Windows\Fonts` 复制到 `unreal/Content/Fonts/`；不入 git |
| Impact / Arial（系统字体） | 本机 Windows | 系统许可 | `unreal/art_src/sign_*.png` 招牌英文副标题栅格化 | 仅烘焙为 PNG，不携带字体 |
| 音效 / 音乐 | — | — | UE 版当前**无音频**（Web 原型为 WebAudio 合成，未移植） | 未实现 / 待补 |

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
| 程序材质 / 水面法线 / 招牌 | `unreal/scripts/gen_art_assets.py`、`unreal/scripts/make_materials.py`、`tools/blender/*/make_textures.py` | `unreal/art_src/*.png`、`/Game/Shanhai/Materials/*` | 22 个 UE 材质；车/船/建筑贴图由各 Blender 管线生成 |
| 程序地形 / 公路 / 运河水面与驳岸 / 步道 / 石栏 / 散布 | C++：`unreal/Source/Shanhai/{ShanhaiTruck,ShanhaiCanal,ShanhaiMesh}.cpp` | 运行时生成 | 见 README「资产来源与建模原则」 |

## 6. 引擎与运行时

| 名称 | 来源/许可 | 说明 |
|---|---|---|
| Unreal Engine 5.9.0 | Epic Games，按 EULA 使用；本会话代用户接受 EULA 并安装 | 引擎本体、Interchange 插件、DDC、编译产物不在仓库中 |
| Interchange 基础材质 `M_Default` / `M_ClearCoat`（`/InterchangeAssets/gltf/`） | 引擎自带 | 本机用 `fix_interchange_materials.py` 给二者补 `used_with_instanced_static_meshes`（供 HISM 植被）；非仓库内容，新机器需重跑 |

## 7. 旧 Web 原型（冻结参考）

`src/` 等目录保留 Three.js r187 + TypeScript + Vite 版本与 WebAudio 合成音效；其依赖（Three.js、Vite 等）按各自许可证；Web 版未使用外部模型/贴图，全部为代码/Canvas 程序化或自建 GLB。
