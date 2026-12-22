# 署名与许可 / Credits & Licenses（M5 · 0.10.0）

> 更新：2026-12-22（M5 原型 0.10.0）。本文登记 **M5 新增/变更资产** 的来源、作者、许可、改动说明与使用状态；M4 及以前的地标、建筑、扫描件、贴图、字体等署名见 [`ASSET_SOURCES.md`](ASSET_SOURCES.md)、[`FAB_SCANS.md`](FAB_SCANS.md)、[`landmark_refs/`](landmark_refs/) 各城 `SOURCES.md` 与 `public/models/*/SOURCES.md`。
>
> **项目状态：非商业原型（No-Go），暂不售卖**；商业发行前须复核第三方许可/商标并完成替换或取得授权。本项目与下列原作者无关联，**不暗示原作者背书**。
>
> 许可全文：**CC BY 4.0** — <https://creativecommons.org/licenses/by/4.0/> ｜ **CC0 1.0** — <https://creativecommons.org/publicdomain/zero/1.0/>

## 1. 用于 0.10.0 成品的第三方资产（必须署名）

### 1.1 shacman x6000 Highpoly — 写实牵引车外观

| 项 | 内容 |
|---|---|
| 作品 | **shacman x6000 Highpoly**（陕汽 X6000 4×2 牵引车） |
| 作者 | **mormphy** |
| 许可 | **CC BY 4.0**（<https://creativecommons.org/licenses/by/4.0/>） |
| 来源 URL | <https://sketchfab.com/models/86b9646fe142444fa259bd4594018f7b> |
| 用途 | 4 款车头共用的第三人称/外部写实外观；第一人称隐藏外饰，使用项目自建 `cab_interior` |
| 成品文件 | `public/models/truck/m5/shacman_tractor.glb`（merged 8-mesh；8,801,116 B / 207,261 tris / 24 材质 / 2 张贴图 ≤1024²；bbox 2.709 × 3.568 × 5.498 m） |
| 原始下载 | `artifacts/m5_assets/raw/shacman_x6000_highpoly.glb`（不入库） |
| 制作/规整 | `tools/blender/m5_truck/prep_m5_assets.py`、`tools/blender/m5_truck/inspect_glb.py` |
| 关联记录 | [`M5_TRUCK_ASSET_PLAN.md`](M5_TRUCK_ASSET_PLAN.md) §4.5/§6/§9、[`M5_TRUCK_INTEGRATION.md`](M5_TRUCK_INTEGRATION.md)、`public/models/truck/m5/SOURCES.md` §4、[`ASSET_SOURCES.md`](ASSET_SOURCES.md) §9 |

**修改说明（Modifications）**

- **转轴/朝向**：源模型前向 +X → 绕竖轴 −90° 成前 +Z；清空动画、清父级/空物体，统一到车局部坐标（前 +Z / 左 +X / 上 +Y）。
- **缩放/落位**：整体 ×1.4705，鞍座高 0.84 → **1.36 m**（车长 5.498 m）；纵向中心线对齐，车底 y=0，鞍座 (0, 1.36, −1.05)。
- **拆 4 轮**：前轮、后轮双胎按横向中面拆为 **`WHEEL_steer_L/R`、`WHEEL_drive_L/R`** 4 个独立轮节点（轮组绕包围盒中心放大 1.20 至 R≈0.615 m 并下移触地；逐侧轮毂按实测，左右有 ~1.7 cm 源模型不对称）。
- **藏蓝山海漆**：`Procedural_Car_paint` 车身漆重设为藏蓝（linear 0.004 / 0.024 / 0.065，metallic 0.25，rough 0.33，coat 0.42，去 sheen）。
- **新绘门贴与徽标**：新增 1024×400 左右车门贴（SHANHAI 山海物流 / 物流干线 / 准时必达）与 768×256 前脸 `badge_front` 山海徽标（0.88×0.32 m，盖住原厂圆标）——均为项目原创绘制。
- **删除原厂字标**：删除原厂 `SHACMAN` 字母（`Object_61`）与 `X6000` 字标（`Object_93/95/97/99`）几何；tris 211,667 → 207,261。
- **重打包**：合并为 8 mesh 的 merged 版（`shacman_body` + `shacman_decal_L/R` + `shacman_badge_front` + 4 轮），2 张贴图内嵌且 ≤1024²；未用 97 节点分件版。

**4 车头涂装（运行时修改，非独立车模）**：4 款车头 `sh_light` 海蓝 / `sh_mid` 赤橙 / `sh_eco` 青绿 / `sh_heavy` 玄铁，由 `ShanhaiTruck.cpp` 对车身 `Procedural_Car_paint` 材质槽的 MID `BaseColorFactor` 区分；门贴/徽标不变。4 车头共用同一 Shacman 几何与涂装，**不是 4 套独立外观**（已知限制）。

**未清残留 / 商标提示**：源模型前保险杠中文车牌（陕A 临牌样式）未换、原厂圆标被山海徽标覆盖、前脸小铭牌未清；`SHACMAN` / `X6000` 等为权利人商标。原型阶段保留并署名；**商业发行前须清标、换牌或取得许可**。

## 2. 已下载评估、本轮未用于成品（仅选型记录）

> 以下 4 件均为 **CC BY 4.0**，已下载并在本机 `artifacts/m5_assets/` 做过规整/预览评估；**未进入 0.10.0 成品**：未导入 `unreal/Content`、未进入 `public/models/truck/m5/`、未随包分发，raw/prepared 均不入库。若后续采用，须把署名与改动写入本文、`docs/ASSET_SOURCES.md` §9 与 `public/models/truck/m5/SOURCES.md`。

| 作品 | 作者 | 许可 | 来源 URL | 已下载评估（仅候选） | 本轮未用于成品 |
|---|---|---|---|---|---|
| **Scania Truck+Interior**（R440） | **r34maxpro** | CC BY 4.0 | <https://sketchfab.com/3d-models/scania-truckinterior-61fb8e301ea34f92a0b7e8bfc38ed7b4> | 204,832 tris；规整为 `prepared/scania_tractor.glb`（等比缩至鞍座 1.36 m、重定轴心/落地、图集 2048→1024、重编码）；仅外观候选。内饰为低模白塑料，无发光仪表/中控屏/Console/顶置等，不如自建 `cab_interior`；外观还需拆轮 + 4×2 轮表 + 改图集去标。 | 外观未采用（最终用国产 Shacman 外观 + 项目自建内饰）；内饰不达标未用。 |
| **Semi Trailer** | **NoblecatSoft** | CC BY 4.0 | <https://sketchfab.com/models/f507a422e9344e76934c5fbf06eb81d7> | 184,236 tris；规整为 `prepared/trailer_reefer.glb`（yaw 180°、缩至 13.6 m、牵引销为根、重编码）；轮子烘在网格里（静态）。 | 冷藏挂车未采用；成品用项目原创 Plan B `trailer_reefer.glb`。 |
| **Flatbed Trailer** | **Arsen Ismailov** | CC BY 4.0 | <https://sketchfab.com/models/76998b4d82604bb7996768835dcaa276> | 13,994 tris；规整为 `prepared/trailer_flatbed.glb`（缩至 13.6 m、牵引销 root）；2 轴、无栏栅、轮子融在单网格。 | 平板挂车未采用；成品用项目原创 Plan B `trailer_flatbed.glb`。 |
| **Truck Trailer FREE** | **NLM** | CC BY 4.0 | <https://sketchfab.com/models/575958a53e3d4e9f8bcfb1ee2cef67bf> | 637,301 tris；规整为 `prepared/trailer_box.glb`（缩至 13.6 m、collapse 0.14 减面至 89,180 tris、重定轴心、重编码）；无涂装素模。 | 厢式挂车未采用；成品用项目原创 Plan B `trailer_box.glb`。 |

**仅检索、未下载、未采用**：VOLVO-FH12- Intercooler by Alien1974555（CC BY 4.0，<https://sketchfab.com/3d-models/volvo-fh12-intercooler-5da23008dd4b400a924a74da76c2725f>）；Container Trailer by Dead_Pixels（CC BY 4.0，<https://sketchfab.com/models/1217660eb48847cab9bacb439cb4dd16>）。

## 3. 项目原创（M5）

- **Plan B 三挂车**（`public/models/truck/m5/trailer_box.glb` / `trailer_reefer.glb` / `trailer_flatbed.glb`）：几何/材质/轮组/底盘派生自**项目原创** `public/models/truck/trailer.glb`（`tools/blender/truck-exterior/`）；涂装/字标由 `tools/blender/m5_truck/make_m5_textures.py` 原创绘制（字体仅本机 Windows 系统字体光栅化为位图，**不嵌入/不分发字体文件**）；构建脚本 `tools/blender/m5_truck/build_m5_trailers.py`。三件 60,910 / 63,744 / 54,274 tris，3.33 / 3.87 / 3.37 MiB，贴图均 ≤1024²。详见 `public/models/truck/m5/SOURCES.md` §1.2。
- **`cab_interior.glb`（第一人称完整驾驶室）**：项目原创自建（数字仪表、中控导航/电台屏、Console 换挡/杯架、氛围灯、出风口、顶灯等），与 Shacman 外观组合使用——第一人称隐藏外饰、只显示自建内饰；**不是** Scania 内饰。
- **`tractor.glb`（旧 6×4 自建牵引车）**：项目原创，保留为未导入 `tractor_shacman` 时的后备外观；旧 `truck/trailer` 同理保留后备。
- **M5 其它原创**：Shacman 车门贴/前徽标（见 §1.1）；M5 天气贴图 `unreal/art_src/{puddle_mask,rain_streak,windshield_rain}.png`（`make_weather_textures.py` 程序生成）与 4 个天气材质（`make_weather_materials.py`）；M5 UI 图元/路网/图标等均为项目内绘制。
- **文字/UI 字体**：沿用 M4 的 OFL 字体（见 `unreal/Content/Fonts`、`NOTICES.txt` 与 [`ASSET_SOURCES.md`](ASSET_SOURCES.md)）；M5 涂装字标仅光栅化位图，不嵌入字体文件。

## 4. CC0 素材（M5 使用，无需署名但如实登记）

- **平板挂车木地板** `wood_deck` / `wood_deck_normal`：Poly Haven **`brown_planks_03`** by **Rob Tuytel**，**CC0 1.0** — <https://polyhaven.com/a/brown_planks_03>（经项目 `tools/blender/architecture/textures/1024/plank_base.jpg` 调色 + 生成法线）。
- **项目原创车头/挂车/内饰沿用的通用材质**：ambientCG CC0（Metal009 / Rubber004 / Leather037 / Leather030 / Fabric036 / Carpet016 / Asphalt033 等），见 `public/models/truck/exterior/MANIFEST.md` 等原有记录。
- **预览用 HDRI**：`belfast_sunset_puresky_1k.hdr`（Poly Haven CC0），仅离线预览，不进 GLB。

## 5. 更早里程碑（M4 及以前）

M4 地标/建筑/扫描件/参考图、Fab 素材、mint.gg CC0、Poly Haven CC0、CC-BY 模型与字体等署名与许可见：

- [`ASSET_SOURCES.md`](ASSET_SOURCES.md)（总台账；M5 车头/挂车条目见 §9）与 [`FAB_SCANS.md`](FAB_SCANS.md)（Fab 批次，含未采用清单）；
- 各城地标 `docs/landmark_refs/<city>/SOURCES.md` 与 `public/models/landmarks/<city>/SOURCES.md`；
- [`M5_TRUCK_ASSET_PLAN.md`](M5_TRUCK_ASSET_PLAN.md) §9（M5 车头/挂车署名底稿）与 `public/models/truck/m5/SOURCES.md` §4（成品署名）。

## 6. 商标与商业发行提示

- `SHACMAN`、`X6000` 为陕汽权利人商标；原型阶段已删除原厂 `SHACMAN`/`X6000` 字标几何与藏蓝山海化改造，但源模型仍残留中文车牌、小铭牌、被覆盖的原厂圆标。**商业发行前须清标/换牌或取得授权**。
- 第 2 节列出的 Scania / NoblecatSoft / Arsen Ismailov / NLM 资产**未用于成品**；如未来采用，须处理各源模型自带的 SCANIA/R440/NOBLECAT/Thermo King/HAMMOTH 等商标/车牌并补齐 CC BY 4.0 署名与改动说明。
- 本项目当前仅内部非商业原型（**No-Go，暂不售卖**）；真实城市名/地标、参考图、第三方模型与商标在商业发行前均须复核。
