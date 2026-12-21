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
