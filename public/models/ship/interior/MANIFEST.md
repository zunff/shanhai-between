# 运河货船「枫桥号」第一人称驾驶舱 · wheelhouse.glb — MANIFEST

> 《山海之间》美术重制 · 载具内饰（ship-interior）· 以模块化套件方式搭建的新中式木质画舫/内河船驾驶舱。
> 目标引擎：Unreal Engine 5 原生（交付 GLB，供 lead 用 Interchange/FBX 转入；同时保持 Three.js 可直接加载）。
> 产品级 Cycles 预览见同目录 `wheelhouse_preview_1440x900.png`；结构/反向视角见 `wheelhouse_preview_inside.png`、`wheelhouse_preview_rear.png`；实机光照近似见 `wheelhouse_preview_rt.png`。

---

## 1. 交付物清单

| 文件 | 说明 |
|---|---|
| `public/models/ship/wheelhouse.glb` | **主交付**。glTF 2.0 二进制，PBR 金属度-粗糙度 + 法线贴图 + 自发光贴图，28 张贴图全部内嵌，无相机/灯光/动画。**12.33 MB**，**242,478 三角面**。 |
| `public/models/ship/interior/wheelhouse_preview_1440x900.png` | **主预览**：游戏同眼位/同朝向/VFOV 66°/1440×900，Cycles CPU 56 spp + OIDN。 |
| `public/models/ship/interior/wheelhouse_preview_inside.png` | 舱内反向总览（1200×800）：护墙板、顶棚藻井、四盏顶灯、格栅地板、地毯、驾驶台与舵轮。 |
| `public/models/ship/interior/wheelhouse_preview_rear.png` | 后舱视角（1000×660）：后门、门环、牌匾、挂钟/气压表、长凳、救生圈、斗笠与挂钩。 |
| `public/models/ship/interior/wheelhouse_preview_rt.png` | **实机光照近似**（1440×900）：仅太阳 + 天空渐变 + 暖色点光，无预览专用补光，用于判断引擎内亮度。 |
| `public/models/ship/interior/MANIFEST.md` | 本文件：节点、轴心、材质、贴图、许可、引擎接入说明。 |
| `tools/blender/ship-interior/REPORT.md` | 制作报告：外部资产调研、套件化设计、灯光/材质迭代、验证结果、已知问题。 |
| `tools/blender/ship-interior/*.py`, `fetch_cc0.ps1` | 完整可复现管线（Blender 4.5 LTS）：建模/材质/预览/验证/贴图生成。 |
| `tools/blender/ship-interior/verify_report.json` | `verify_glb.py` 的机器可读校验报告（17/17 项通过）。 |
| `tools/blender/ship-interior/textures/` | 贴图源与产物；`CC0_SOURCES.md` 列明所有 CC0 出处与许可。 |

---

## 2. 坐标系与第一人称镜头（严格对齐）

- **glTF**：`+Y` 向上、`+Z` 船头、`+X` 左舷；水线 `y = 0`；单位米。
- **Blender 建模坐标**：Z-up、船头 `-Y`、左舷 `+X`；导出默认 `export_yup=True`（`glTF X = Bx, glTF Y = Bz, glTF Z = -By`）。
- **游戏第一人称相机**（`CanalWorld.ts`）：
  - eye = `(0, 4.13, -4.25)`，lookAt = `(0, 2.55, 28)`，VFOV = 66°，画面 1440×900（16:10），roll = 0（除船体摇摆附加 roll）。
  - 预览相机 `PV_Cam_Main_1440x900` 精确放置于 Blender `(0, 4.25, 4.13)` → 看向 `(0, -28.0, 2.55)`，`sensor_fit='VERTICAL'`、`sensor_height=24`、`lens = 12 / tan(33°) = 18.475 mm`，得到与游戏一致的 VFOV 66°。相机与所有预览灯、预览场景均在 **Preview collection** 中，**不导出**。
- **舱体范围**：地板 `y≈3.20`（底板 3.12–3.20），顶棚内衬 `y=4.56`（屋面外皮 4.62–4.68），内壁 `x=±1.44`，前壁内表面 `z=-2.33`（窗框外皮 -2.25），后壁内表面 `z=-4.98`（外皮 -5.05）。含前甲板的整模世界包围盒（glTF）：`[-1.644, 1.75, -5.074] .. [1.644, 4.68, 10.28]`。

---

## 3. 场景树与模块化套件

- glTF 场景唯一根节点：空物体 **`Wheelhouse`**（identity，无旋转/缩放/位移）。
- 其下 **83 个独立命名的网格模块**（共 84 个节点）；每个模块：
  - 统一由 `Builder`（`wh_core.py`）以世界坐标建模，再烘焙到**自然轴心 pivot**（窗中心、柱脚、台面中心、挂点、轮毂中心等）；
  - 共享 55 个 `WH_*` 材质槽（同名材质复用，便于 UE 侧材质实例化）；
  - 可单独隐藏/移动/替换/实例化，便于套件化复用（例如多艘船复用窗、柱、顶梁、舵轮、车钟、灯笼等）。
- `HELM` 为 `Wheelhouse` 的直接子节点（仅经无旋转空物体），其余为同级的静态模块。
- 按功能分组的节点前缀：`WH_Shell*`（壳体）、`WH_Floor*`（地板/铜条/地毯）、`WH_Wainscot*`/`WH_WallPanels*`（护墙板/软包）、`WH_Window*`/`WH_Latch*`（窗/锁）、`WH_Pilaster*`/`WH_Cornice*`/`WH_Sill*`（柱/线脚/窗台）、`WH_Ceiling*`/`WH_Lamp*`（顶棚/灯）、`WH_Door*`/`WH_Bench*`/`WH_Clock*`/`WH_Barometer*`/`WH_Lifebuoy`/`WH_CoatRack*`（后舱）、`WH_Console*`/`WH_Drawer_*`/`WH_Pedestal`（驾驶台）、`HELM`（舵轮）、`WH_Compass_Binnacle`/`WH_Telegraph`/`WH_Gauge_*`/`WH_Throttle_Quadrant`/`WH_Bell_Port`（仪表/铜钟）、`WH_Desk_Pad_Green`/`WH_Chart_Nautical`/`WH_Logbook`/`WH_Magnifier`/`WH_Pencil`/`WH_Inkwell`/`WH_Mug_Enamel`/`WH_Chart_Rolls`/`WH_Vase_Plum`/`WH_Lantern_Red`（生活小物/灯笼）、`BOW_*`（前甲板/舷墙/货舱篷布/系缆桩/船头灯，静态）。

> 轴心均为 glTF 世界坐标 `(x, y, z)`；模块局部网格坐标 = 世界坐标 − pivot；`HELM` 额外带静止旋转（见第 4 节）。

| 节点 | 轴心 pivot（glTF，世界坐标） | 三角面 | 世界包围盒（glTF，x/y/z） | 材质槽 |
|---|---|---:|---|---|
| WH_Shell_Front | (0.00, 3.87, -2.29) | 72 | [-1.50, 3.12, -2.33] .. [1.50, 4.62, -2.25] | Teak, Walnut |
| WH_Shell_Rear | (0.00, 3.87, -5.01) | 120 | [-1.50, 3.12, -5.05] .. [1.50, 4.62, -4.98] | Walnut |
| WH_Shell_Side_L | (1.47, 3.87, -3.65) | 60 | [1.44, 3.12, -5.00] .. [1.50, 4.62, -2.31] | Teak, Walnut |
| WH_Shell_Side_R | (-1.47, 3.87, -3.65) | 60 | [-1.50, 3.12, -5.00] .. [-1.44, 4.62, -2.31] | Teak, Walnut |
| WH_Floor_BrassStrips | (0.00, 3.22, -3.62) | 1528 | [-1.40, 3.21, -4.21] .. [1.40, 3.23, -3.03] | Brass, BrassAged |
| WH_Floor_Planks | (0.00, 3.21, -3.67) | 3432 | [-1.42, 3.19, -4.97] .. [1.42, 3.21, -2.37] | FloorWood |
| WH_Floor_Slab | (0.00, 3.16, -3.65) | 12 | [-1.50, 3.12, -5.05] .. [1.50, 3.20, -2.25] | Walnut |
| WH_Roof_Slab | (0.00, 4.64, -3.65) | 12 | [-1.50, 4.60, -5.05] .. [1.50, 4.68, -2.25] | Walnut |
| WH_Sill_Front | (0.00, 3.68, -2.40) | 176 | [-1.40, 3.63, -2.49] .. [1.40, 3.68, -2.33] | Brass, Teak, Walnut |
| WH_Sill_Side_L | (1.37, 3.68, -3.60) | 88 | [1.28, 3.63, -4.86] .. [1.44, 3.68, -2.34] | Teak, Walnut |
| WH_Sill_Side_R | (-1.37, 3.68, -3.60) | 88 | [-1.44, 3.63, -4.86] .. [-1.28, 3.68, -2.34] | Teak, Walnut |
| WH_Wainscot_Front | (-1.44, 3.20, -2.35) | 2024 | [-1.44, 3.20, -2.40] .. [1.44, 3.63, -2.33] | Brass, BrassDark, Teak, Walnut |
| WH_Wainscot_L | (1.44, 3.20, -2.46) | 1672 | [1.38, 3.20, -4.94] .. [1.44, 3.63, -2.46] | Brass, BrassDark, Teak, Walnut |
| WH_Wainscot_R | (-1.44, 3.20, -2.46) | 1672 | [-1.44, 3.20, -4.94] .. [-1.38, 3.63, -2.46] | Brass, BrassDark, Teak, Walnut |
| WH_Wainscot_Rear_L | (-1.42, 3.20, -4.96) | 968 | [-1.42, 3.20, -4.96] .. [-0.40, 3.63, -4.90] | Brass, BrassDark, Teak, Walnut |
| WH_Wainscot_Rear_R | (0.42, 3.20, -4.96) | 968 | [0.42, 3.20, -4.96] .. [1.44, 3.63, -4.90] | Brass, BrassDark, Teak, Walnut |
| WH_WallPanels_Rear | (0.00, 3.78, -4.95) | 924 | [-1.42, 3.62, -4.98] .. [1.42, 3.94, -4.92] | CreamFabric, Teak |
| WH_Window_Front_C | (0.00, 3.67, -2.36) | 3676 | [-0.46, 3.67, -2.39] .. [0.46, 4.48, -2.33] | Brass, Teak, Walnut |
| WH_Window_Front_L | (-0.89, 3.67, -2.36) | 3056 | [-1.27, 3.67, -2.39] .. [-0.51, 4.48, -2.33] | Brass, Teak, Walnut |
| WH_Window_Front_R | (0.89, 3.67, -2.36) | 3056 | [0.51, 3.67, -2.39] .. [1.27, 4.48, -2.33] | Brass, Teak, Walnut |
| WH_Window_Rear_L | (-0.91, 3.94, -4.95) | 2768 | [-1.25, 3.94, -5.04] .. [-0.57, 4.42, -4.98] | Brass, Teak, Walnut |
| WH_Window_Rear_R | (0.91, 3.94, -4.95) | 2768 | [0.57, 3.94, -5.04] .. [1.25, 4.42, -4.98] | Brass, Teak, Walnut |
| WH_Window_Side_L1 | (1.41, 3.67, -3.12) | 3676 | [1.38, 3.67, -3.57] .. [1.44, 4.48, -2.67] | Brass, Teak, Walnut |
| WH_Window_Side_L2 | (1.41, 3.67, -4.03) | 3056 | [1.38, 3.67, -4.41] .. [1.44, 4.48, -3.65] | Brass, Teak, Walnut |
| WH_Window_Side_R1 | (-1.41, 3.67, -3.12) | 3676 | [-1.44, 3.67, -3.57] .. [-1.38, 4.48, -2.67] | Brass, Teak, Walnut |
| WH_Window_Side_R2 | (-1.41, 3.67, -4.03) | 3056 | [-1.44, 3.67, -4.41] .. [-1.38, 4.48, -3.65] | Brass, Teak, Walnut |
| WH_Latch_Front_L | (0.48, 4.02, -2.33) | 584 | [0.40, 3.98, -2.37] .. [0.50, 4.06, -2.33] | Brass, BrassAged, BrassBright |
| WH_Latch_Front_R | (-0.48, 4.02, -2.33) | 584 | [-0.57, 3.98, -2.37] .. [-0.47, 4.06, -2.33] | Brass, BrassAged, BrassBright |
| WH_Latch_Side_L | (1.44, 4.02, -3.61) | 584 | [1.40, 3.98, -3.63] .. [1.44, 4.06, -3.53] | Brass, BrassAged, BrassBright |
| WH_Latch_Side_R | (-1.44, 4.02, -3.61) | 584 | [-1.44, 3.98, -3.69] .. [-1.40, 4.06, -3.59] | Brass, BrassAged, BrassBright |
| WH_Pilaster_Front_L | (1.39, 3.20, -2.37) | 1984 | [1.06, 3.20, -2.44] .. [1.46, 4.47, -2.30] | Brass, BrassAged, Teak, Walnut |
| WH_Pilaster_Front_R | (-1.39, 3.20, -2.37) | 1984 | [-1.46, 3.20, -2.44] .. [-1.06, 4.47, -2.30] | Brass, BrassAged, Teak, Walnut |
| WH_Cornice_Front | (0.00, 4.51, -2.42) | 1980 | [-1.44, 4.46, -2.51] .. [1.44, 4.56, -2.33] | Brass, BrassAged, Teak, Walnut |
| WH_Cornice_Rear | (0.00, 4.51, -4.92) | 88 | [-1.44, 4.46, -4.98] .. [1.44, 4.55, -4.84] | Teak |
| WH_Cornice_Side_L | (1.38, 4.51, -3.63) | 176 | [1.30, 3.20, -4.99] .. [1.44, 4.55, -2.31] | Teak, Walnut |
| WH_Cornice_Side_R | (-1.38, 4.51, -3.63) | 176 | [-1.44, 3.20, -4.99] .. [-1.30, 4.55, -2.31] | Teak, Walnut |
| WH_Ceiling_Beams | (0.00, 4.54, -3.65) | 11436 | [-1.44, 4.43, -5.00] .. [1.44, 4.61, -2.32] | Brass, BrassAged, Teak, Walnut |
| WH_Ceiling_Coffers | (0.00, 4.56, -3.65) | 28448 | [-1.44, 4.52, -4.91] .. [1.44, 4.56, -2.41] | Brass, BrassAged, Brocade, Teak |
| WH_Ceiling_LanternHook | (-1.08, 4.56, -2.72) | 1776 | [-1.14, 4.36, -2.77] .. [-1.03, 4.56, -2.67] | Brass, BrassAged, BrassBright |
| WH_Lamp_Ceiling_FL | (0.43, 4.56, -2.62) | 2080 | [0.30, 4.41, -2.75] .. [0.56, 4.56, -2.49] | Brass, BrassBright, Flame, LampGlow |
| WH_Lamp_Ceiling_FR | (-0.43, 4.56, -2.62) | 2080 | [-0.56, 4.41, -2.75] .. [-0.30, 4.56, -2.49] | Brass, BrassBright, Flame, LampGlow |
| WH_Lamp_Ceiling_RL | (0.43, 4.56, -4.36) | 2080 | [0.30, 4.41, -4.49] .. [0.56, 4.56, -4.23] | Brass, BrassBright, Flame, LampGlow |
| WH_Lamp_Ceiling_RR | (-0.43, 4.56, -4.36) | 2080 | [-0.56, 4.41, -4.49] .. [-0.30, 4.56, -4.23] | Brass, BrassBright, Flame, LampGlow |
| WH_Bell_Port | (1.36, 4.16, -2.33) | 3114 | [1.18, 3.83, -2.45] .. [1.38, 4.16, -2.30] | Brass, BrassAged, BrassBright, BrassDark, Mahogany, RopeRed, Walnut |
| WH_Door_Casing | (0.00, 3.20, -4.96) | 372 | [-0.48, 3.20, -5.00] .. [0.48, 4.32, -4.88] | BrassAged, Teak, Walnut |
| WH_Door_Leaf | (-0.38, 3.23, -4.97) | 5060 | [-0.38, 3.23, -5.01] .. [0.38, 4.22, -4.87] | Brass, BrassAged, BrassBright, Mahogany, MahoganyMatte, Soot, Walnut |
| WH_Door_Plaque | (0.00, 4.39, -4.93) | 762 | [-0.32, 4.25, -4.94] .. [0.32, 4.48, -4.88] | Brass, BrassAged, Mahogany, PlaqueFengqiao |
| WH_Bench_Port | (0.92, 3.20, -4.76) | 1196 | [0.44, 3.20, -4.97] .. [1.38, 3.89, -4.56] | Brass, Brocade, CrimsonJacquard, GoldThread, LeatherBrown, Mahogany, Teak, Walnut |
| WH_Bench_Starboard | (-0.92, 3.20, -4.76) | 1284 | [-1.38, 3.20, -4.96] .. [-0.45, 3.88, -4.56] | Brass, CrimsonJacquard, GoldThread, LeatherBrown, Mahogany, Mustard, Teak, Walnut |
| WH_Clock_Bulkhead | (0.91, 3.79, -4.97) | 1760 | [0.79, 3.66, -4.97] .. [1.03, 3.91, -4.90] | Brass, BrassAged, BrassBright, DialClock, Glass |
| WH_Barometer_Bulkhead | (-0.91, 3.79, -4.97) | 1760 | [-1.03, 3.66, -4.97] .. [-0.79, 3.91, -4.90] | Brass, BrassAged, BrassBright, DialGauge, Glass |
| WH_Lifebuoy | (-1.36, 4.03, -4.70) | 2920 | [-1.44, 3.82, -4.91] .. [-1.31, 4.28, -4.49] | Brass, BrassAged, Enamel, EnamelBlue, LifeRed, LifeWhite, Rope, Teak |
| WH_CoatRack_Port | (1.43, 4.22, -4.74) | 3338 | [1.28, 3.69, -5.07] .. [1.43, 4.33, -4.52] | Branch, Brass, BrassAged, BrassBright, Straw, Teak, Walnut, WhiteCloth |
| WH_Console_Carcass | (0.00, 3.45, -2.62) | 804 | [-1.38, 3.14, -2.92] .. [1.38, 3.65, -2.36] | Brass, BrassAged, MahoganyMatte, Teak, Walnut |
| WH_Console_Top | (0.00, 3.72, -2.70) | 876 | [-1.41, 3.61, -2.96] .. [1.41, 3.73, -2.46] | Brass, BrassBright, LacquerRed, Mahogany, Teak |
| WH_Drawer_Center | (0.00, 3.44, -2.85) | 1464 | [-0.33, 3.29, -2.94] .. [0.33, 3.60, -2.85] | Brass, BrassAged, BrassBright, LacquerRed, Mahogany, Soot, Walnut |
| WH_Drawer_Port_Inner | (0.62, 3.44, -2.85) | 1464 | [0.41, 3.29, -2.94] .. [0.83, 3.60, -2.85] | Brass, BrassAged, BrassBright, LacquerRed, Mahogany, Soot, Walnut |
| WH_Drawer_Port_Outer | (1.09, 3.44, -2.85) | 1292 | [0.91, 3.29, -2.94] .. [1.26, 3.60, -2.85] | Brass, BrassAged, BrassBright, LacquerRed, Mahogany, Walnut |
| WH_Drawer_Stbd_Inner | (-0.62, 3.44, -2.85) | 1464 | [-0.83, 3.29, -2.94] .. [-0.41, 3.60, -2.85] | Brass, BrassAged, BrassBright, LacquerRed, Mahogany, Soot, Walnut |
| WH_Drawer_Stbd_Outer | (-1.09, 3.44, -2.85) | 1292 | [-1.26, 3.29, -2.94] .. [-0.91, 3.60, -2.85] | Brass, BrassAged, BrassBright, LacquerRed, Mahogany, Walnut |
| WH_Pedestal | (0.00, 3.72, -2.77) | 3170 | [-0.12, 3.72, -2.89] .. [0.12, 3.90, -2.64] | Brass, BrassAged, Mahogany, MakerPlate |
| HELM | (0.00, 3.90, -3.06) | 28304 | [-0.50, 3.36, -3.23] .. [0.50, 4.40, -2.68] | Brass, BrassAged, BrassBright, HubBadge, Mahogany |
| WH_Compass_Binnacle | (0.78, 3.72, -2.60) | 7704 | [0.58, 3.71, -2.73] .. [0.98, 4.02, -2.47] | Brass, BrassAged, BrassBright, DialCompass, Glass, LifeRed, Mahogany, Walnut |
| WH_Telegraph | (-0.80, 3.72, -2.60) | 4706 | [-0.93, 3.71, -2.73] .. [-0.50, 4.23, -2.50] | BlackLacquer, Brass, BrassAged, BrassBright, DialTelegraph, Glass, Mahogany, MakerPlate |
| WH_Gauge_Oil | (-0.21, 3.72, -2.56) | 3092 | [-0.29, 3.72, -2.63] .. [-0.14, 3.93, -2.48] | Brass, BrassAged, BrassBright, DialOil, Glass, Mahogany |
| WH_Gauge_Pressure | (0.21, 3.72, -2.56) | 3092 | [0.14, 3.72, -2.63] .. [0.29, 3.93, -2.48] | Brass, BrassAged, BrassBright, DialGauge, Glass, Mahogany |
| WH_Throttle_Quadrant | (-1.12, 3.72, -2.56) | 1932 | [-1.29, 3.72, -2.64] .. [-1.04, 4.09, -2.48] | Brass, BrassAged, BrassBright, Mahogany, Soot |
| WH_Desk_Pad_Green | (0.35, 3.72, -2.63) | 222 | [0.12, 3.72, -2.81] .. [0.57, 3.73, -2.46] | Brass, DeskPad, LeatherBrown |
| WH_Chart_Nautical | (0.31, 3.73, -2.62) | 92 | [0.14, 3.73, -2.75] .. [0.48, 3.74, -2.49] | Chart, Paper |
| WH_Chart_Rolls | (-1.11, 3.74, -2.50) | 1484 | [-1.29, 3.72, -2.58] .. [-0.93, 3.80, -2.45] | Brass, Paper, PaperEdge, RopeRed, Walnut |
| WH_Logbook | (0.48, 3.72, -2.62) | 358 | [0.39, 3.73, -2.69] .. [0.58, 3.75, -2.53] | Brass, EnamelBlue, LogCover, PaperEdge, RopeRed |
| WH_Magnifier | (0.47, 3.74, -2.75) | 1784 | [0.34, 3.73, -2.89] .. [0.48, 3.76, -2.72] | Brass, BrassBright, Glass, Mahogany |
| WH_Pencil | (0.31, 3.73, -2.54) | 216 | [0.25, 3.73, -2.60] .. [0.41, 3.74, -2.54] | Brass, Pencil, Soot, Wax |
| WH_Inkwell | (0.17, 3.72, -2.74) | 1176 | [0.13, 3.72, -2.77] .. [0.20, 3.78, -2.71] | Brass, BrassBright, EnamelBlue |
| WH_Mug_Enamel | (-1.04, 3.72, -2.81) | 2344 | [-1.10, 3.72, -2.86] .. [-0.96, 3.82, -2.75] | Enamel, EnamelBlue, LifeRed, Tea |
| WH_Vase_Plum | (1.07, 3.72, -2.48) | 17208 | [0.89, 3.72, -2.56] .. [1.20, 4.18, -2.39] | Branch, Celadon, CeladonDeep, GoldThread, Plum, PlumLight |
| WH_Lantern_Red | (-1.08, 4.17, -2.72) | 8372 | [-1.25, 3.84, -2.87] .. [-0.92, 4.40, -2.57] | Brass, BrassAged, BrassBright, LanternSilk, RopeRed |
| BOW_Bulwark | (0.00, 2.75, 4.00) | 2416 | [-1.64, 2.14, -2.25] .. [1.64, 3.81, 10.28] | Brass, BrassAged, Mahogany, Teak, Walnut |
| BOW_Fittings | (0.00, 2.70, 5.00) | 12960 | [-1.47, 2.42, 3.16] .. [1.47, 3.02, 9.68] | Brass, BrassAged, BrassBright, Mahogany, Rope |
| BOW_Foredeck | (0.00, 2.42, 0.00) | 500 | [-1.63, 1.75, -2.25] .. [1.63, 2.63, 10.20] | FloorWood, MahoganyMatte |
| BOW_Hatches | (0.00, 2.55, 5.20) | 2998 | [-0.84, 2.44, 3.35] .. [0.84, 2.79, 8.36] | Mahogany, Rope, Tarp, Teak |
| BOW_Lantern | (-0.52, 3.05, 8.60) | 3296 | [-1.29, 2.50, 8.28] .. [-0.71, 3.65, 8.76] | Brass, BrassAged, LanternSilkBow, Mahogany, RopeRed |
| WH_Carpet_Runner | (0.00, 3.22, -3.91) | 3574 | [-0.42, 3.22, -4.71] .. [0.42, 3.23, -3.11] | Carpet, GoldThread, LeatherRed |

---

## 4. `HELM` 舵轮接口（已解析 GLB 复核）

| 项目 | 值（glTF 根坐标） |
|---|---|
| 节点层级 | `Wheelhouse`（identity 空物体）→ 直接子节点 `HELM` |
| 轴心 origin | 轮毂中心 / 转轴 = `(0, 3.90, -3.06)`（Blender `(0, 3.06, 3.90)`） |
| 静止旋转（TRS） | 四元数 `xyzw = (0.087156, 0, 0, 0.996195)` = 绕局部 X 轴 **+10°**；Euler XYZ（度）= `(10, 0, 0)`；scale = `(1,1,1)` |
| 几何局部坐标 | 轮盘位于**局部 XY 平面**；局部 X = 轮面水平方向，局部 Y = 轮面竖直向上，**局部 Z = 轮轴**。局部包围盒 `x ±0.4982, y ±0.4982, z −0.0814..+0.3000`（+Z 侧是伸向舵柱的轴；−Z 侧是面向驾驶员的轮面） |
| 世界包围盒 | `[-0.4982, 3.3573, -3.2266] .. [0.4982, 4.4047, -2.6780]` |
| 局部 +Z 在世界的方向 | `(0, −0.17365, +0.98481)` —— 即指向**船头并略向下**、背离驾驶员；沿轮毂轴线。 |
| 面向驾驶员的轮面法线 | 局部 −Z → 世界 `(0, +0.17365, −0.98481)`：指向驾驶员（−Z）并上扬 10°。轮顶向船头方向倾 10°（略后仰），正对眼位 `(0,4.13,−4.25)`。 |
| 尺寸 | 轮缘外半径 ≈ **0.417 m**（轮缘直径 **0.834 m**）；含 8 个黄铜车削握把总半径 **0.538 m**（总直径 **1.076 m**）。8 辐呈 22.5°+k·45° 错位排布。 |
| 三角面 / 图元 | 28,304 tris；5 个图元（材质：`WH_Mahogany`, `WH_Brass`, `WH_BrassBright`, `WH_BrassAged`, `WH_HubBadge`） |

**旋转约定**

- 转轴 = `HELM` 的**局部 Z 轴**（过轮毂中心，静止时世界方向 `(0, −0.17365, 0.98481)`）。倾斜 10° 烘焙在节点四元数中；请勿覆盖该 X 倾角。
- **Three.js**：`helm.rotation.z = steer * 4.6` 直接可用 —— 默认 Euler 顺序 `XYZ` 给出 `R = Rx(10°) · Rz(β)`，即先绕自身局部 Z 在轮面内转动，再整体保持 10° 后仰；与旧 `STEER_WHEEL` 写法一致。**正 β 从驾驶员视角看为顺时针**。
- **UE5**：若经 Interchange/GLB 导入得到带静止旋转的节点，请取该组件的**局部 Z 轴（roll）**驱动；等价做法是将静止倾角（10° about X）放到父级或组件初始旋转，再让 `HELM` 子组件绕其局部 Z 旋转。因轮盘为 8 重 45° 周期对称，任意 β 均不会出现摆头或穿模。
- **轴对齐验证**（`verify_glb.py`）：轮缘/辐条/握把顶点全部位于局部 XY 平面附近（轮缘 max|z| = 0.0395 m、辐条 max|z| = 0.0225 m，均在轮面厚度内）；绕局部 Z 旋转保持每个顶点的 `(x²+y², z)` 不变 → 严格在自身平面内转动。世界 AABB 为局部包围盒 8 角点变换后的保守值（y=3.357 不是实体点）。实际最低点为下方黄铜握把末端（约 y≈3.40、z≈−3.12，位于驾驶台前沿 z=−2.956 朝向驾驶员一侧的空隙中），与台面/抽屉无碰撞；整个轮盘悬在驾驶台前沿之外。驱动时不会与车钟（x≈−0.80）、灯笼（x=−1.085）或驾驶台相交（±90° 内安全；轮外缘 |x|≤0.50）。

---

## 5. 材质、贴图与亮度说明

- 导出共 **55 个材质**（全部 `WH_*`；预览材质 `PV_*` 不导出）：其中带基础色贴图 27 个、带切线法线贴图 8 个、带自发光 11 个；内嵌 **28 张图**（18 JPEG + 10 PNG，共 3.98 MB）。
- 使用的 glTF 扩展：`KHR_materials_clearcoat`（清漆木/漆面/黄铜亮件）、`KHR_materials_emissive_strength`（灯笼/顶灯/仪表盘发光强度）、`KHR_materials_specular`。无 `KHR_materials_transmission`、无 Draco、无 KTX2、无动画/相机/灯。
- 透明：仅 `WH_Glass`（罗经罩/车钟/小仪表/挂钟的镜片）为 `alphaMode=BLEND`，`baseColorFactor` alpha≈0.14；如 Three.js 透明排序有问题可将其 `depthWrite=false` 或直接隐藏这些镜片（不影响主体）。
- **双面**：Blender 材质关闭背面剔除，全部导出为 `doubleSided=true`（大量薄片/倒角安全）；UE 侧如需性能可对不透明实心材质改单面。

### 5.1 主要材质底色（线性/贴图均值，供实机校色参考）

| 材质 | 来源 | 贴图均值 sRGB | 粗糙度 / 金属度 | 备注 |
|---|---|---|---|---|
| `WH_Teak` | Poly Haven `teak_veneer` 调暖 | ≈ (156,112,68) | 0.42 / 0，coat 0.25 | 顶梁、窗框、线脚、立柱 |
| `WH_Walnut` | Poly Haven `rosewood_veneer1` | ≈ (102,60,34) | 0.40 / 0，coat 0.28 | 护墙板、嵌板、窗台、门框 |
| `WH_Mahogany` / `WH_MahoganyMatte` | Poly Haven `dark_wood` | ≈ (116,54,32) | 0.28–0.45 / 0，coat 0.50 / 0.16 | 舵轮、门扇、抽屉面、扶手 |
| `WH_LacquerRed` | 程序化朱红漆木纹 | ≈ (148,32,22) | 0.22 / 0，coat 0.62 | 驾驶台台面、抽屉芯板 |
| `WH_FloorWood` | Poly Haven `wood_floor_deck` | ≈ (112,66,36) | 0.46 / 0，coat 0.24 | 地板、前甲板 |
| `WH_Brass` / `WH_BrassBright` | ambientCG `Metal009` 重着色拉丝黄铜 | ≈ (214,166,86) | 0.24 / 0.15，金属 1.0 | 把手、轮毂、包边、仪表 |
| `WH_BrassAged` | ambientCG `Metal001` 重着色旧黄铜 | ≈ (157,116,58) | 0.36，金属 1.0 | 做旧铜件、底脚、灯链 |
| `WH_CreamFabric` | Poly Haven `rough_linen` 重染米白 | ≈ (206,188,158) | 0.88 / 0 | 后墙织物嵌板 |
| `WH_CrimsonJacquard` | Poly Haven `quatrefoil_jacquard_fabric` | 绛红提花 | 0.62 / 0，coat 0.10 | 长凳坐垫 |
| `WH_Brocade` | 程序化团花金织锦 | 暖金 | 0.68 / 0 | 顶棚藻井 |
| `WH_BlackLacquer` | 纯色黑漆 | ≈ (22,18,16) | 0.16，coat 0.85 | 车钟壳体 |
| `WH_HubBadge` / `WH_MakerPlate` | 自绘黄铜牌（金属贴图） | — | 0.28 / 0.26，金属 0.9 | 轮毂「枫桥」徽章、铭牌 |
| `WH_DialCompass` | 自绘罗经卡（发光 1.45×） | 夜蓝/金/朱红 | 0.32 | 罗经罩表盘（另有 3D 红/铜指针） |
| `WH_DialTelegraph` | 自绘车钟盘（发光 1.25×） | 黑底/金/绿(进)/红(退) | 0.28 | 「停车/微速/半速/全速/微退/半退/全退」+ 英文 |
| `WH_DialClock` / `WH_DialGauge` / `WH_DialOil` | 自绘船钟 / 炉压 / 滑油表盘（发光 0.75–0.95×） | — | 0.3 | 表盘为位图 + 3D 表壳/指针（罗经有 3D 指针） |
| `WH_LanternSilk` | 自绘红纱「枫桥」金字金边云纹（发光 1.30×） | 朱红 | 0.55 | 驾驶舱红灯笼 |
| `WH_LampGlow` / `WH_Flame` | 暖琥珀自发光 | — | — | 顶灯磨砂罩 1.75× / 灯芯 2.2× |
| `WH_Chart` / `WH_LogCover` / `WH_PlaqueFengqiao` / `WH_DeskPad` | 自绘《枫桥漕运图》/《航海日志》/「枫桥号」牌匾/绿皮桌垫 | 羊皮纸/藏蓝/黑漆描金/墨绿 | 0.26–0.86 | 台面与后墙 |

> 其余纯色材质（丝绸/绳/陶瓷/青瓷/花/布/漆等）见 `verify_report.json` 或 `wh_core.py::MAT_SPECS`。

### 5.2 实机亮度注意事项（Three.js / UE）

1. **材质底色偏中亮**，但舱内木色深、窗洞大、进光有限。仅靠太阳直射 + 天空/半球光时，驾驶台正面与地板会偏暗；建议在引擎中补：
   - 暖色点/矩形光 2 盏 ≈ 顶灯位置（glTF）：`(±0.43, 4.32, -2.62)`，色温 3000–3200 K，范围 ~4 m；后舱 `(±0.43, 4.32, -4.36)` 可各一盏较弱的（用于后视/环视；第一人称正视时可省）。
   - 红灯笼暖光 1 盏：`(-1.085, 4.10, -2.72)`，色 `(1.0, 0.42, 0.22)`，范围 ~2.5 m。
   - 舱内一盏较弱的暖色补光（相机后方/头顶，约 (0, 4.05, -3.55)）能显著提亮抽屉与地板，避免下半画面沉黑。
   - 半球/环境光建议偏冷一点（天光 6500–7500 K），与舱内 3000 K 形成冷暖对比；避免全场景统一橙色。
   - **wheelhouse_preview_rt.png 的实测配置**（可直接参考）：太阳 5.2 W/m²、外景补光太阳 1.7、天空非相机照明强度 2.05 / 相机可见天空 1.75、AgX 曝光 +0.30、点光 4 盏：灯笼 (-1.07, 4.10, -2.46) 24 W 色 (1.0,0.40,0.18)、顶灯 (±0.43, 4.36, -2.62) 各 14 W 色 (1.0,0.70,0.42)、舱内补光 (0, 4.05, -3.55) 20 W 色 (1.0,0.68,0.44)。按此配置，台面、抽屉、舵轮、地板与仪表都清晰可读，观感接近主预览（对比度略高、更偏实机）。
2. **自发光**：`WH_LanternSilk`(1.30×)、`WH_LampGlow`(1.75×)、表盘(≈1.0–1.45×) 在 three 中只影响自身外观、不照亮环境；上面的点光是必要的。若用 ACESFilmic/AgX 色调映射，建议 exposure 1.0–1.2（预览在 AgX Medium High Contrast、曝光 +0.12 下取得平衡）。
3. 法线贴图只挂在 8 个木/铜材质；如引擎默认强度过强，可把 normal scale 调至 0.6–0.8。清漆 coat 在 UE Interchange 若未转成 Clear Coat，可忽略或手动加 0.2–0.4 的 clear coat。
4. `WH_Glass` 为 BLEND；UE 中若未自动转成 Translucent，请改为半透明/低不透明度材质，或隐藏镜片（表盘本身是自发光，不受影响）。
5. 预览图中外部景物（运河水面、石拱桥、白墙黛瓦、垂柳、乌篷船、天空）**只存在于 Preview collection**；引擎内看到的是真实场景。`BOW_*` 模块是随 GLB 交付的静态前甲板/舷墙/篷布/船头灯，用于防止第一人称隐藏外观后窗外下方露空。

---

## 6. 前甲板 `BOW_*` 与船体外观的衔接（给 lead）

- 第一人称隐藏外部 `boat.glb` 时，本 GLB 自带：
  - `BOW_Foredeck`：自前壁 `z=-2.25` 延伸至船头 `z=+10.28` 的木质甲板（`y≈2.42–2.60`，带缓拱与艏部起翘），含甲板下侧板（最低 y=1.75，被舷墙遮挡）。
  - `BOW_Bulwark`：两侧舷墙（内柚木/外胡桃）+ 圆木扶手 + 艏柱 + 黄铜艏饰（顶 y≈3.57）。
  - `BOW_Hatches`：两座货舱口（柚木围板 + 深赭色油布篷 + 麻绳捆扎）。
  - `BOW_Fittings`：8 根系缆桩（车削木 + 铜箍铜顶）、缆绳盘、铜甲板羊角、艏部低铜栏杆。
  - `BOW_Lantern`：右舷艏部木灯柱 + 悬臂 + 小红纱灯笼（自发光 2.3×），在第一人称舵轮辐条间隙可见。
- 整模世界包围盒因此扩展到 `x ±1.644, y 1.75..4.68, z −5.074..+10.28`。
- **与船体外观的关系**：甲板/艏柱轮廓按「船宽约 3.1–3.3 m 的货船前甲板」独立设计，未必与 `ship-exterior` 的 `boat.glb` 船壳严丝合缝。推荐做法：
  - 第一人称隐藏外观时保留 `BOW_*`（本内饰自给自足，窗外不露空）；
  - 若同一帧同时显示 `boat.glb`，建议隐藏全部 `BOW_*`（用 `name.startsWith('BOW_')` 即可），或只隐藏 `BOW_Foredeck/BOW_Bulwark/BOW_Hatches/BOW_Fittings` 而保留 `BOW_Lantern` 以保留船头暖光。重叠不会造成视觉穿帮（都在同一甲板高度附近），但可能出现重复的船头灯/货舱篷。
  - 若外观甲板高度与本模不同，可将 `BOW_*` 整体下移/上移至贴合；坐标基准为甲板顶 `y=2.42`。

---

## 7. 复现流程

```powershell
# 在仓库根目录 C:\code\driver
# 1) 下载 CC0 源贴图（Poly Haven + ambientCG；需网络）
pwsh tools/blender/ship-interior/fetch_cc0.ps1

# 2) 生成自绘贴图（朱漆、织锦、灯笼、盘面、海图、牌匾……）与 CC0 调色/法线产物
$py = 'C:\Users\zunff\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe'
& $py tools/blender/ship-interior/gen_textures.py
& $py tools/blender/ship-interior/process_cc0.py

# 3) 建模 + 导出 GLB + 渲染预览（可用 --no-render / --fast / --view main|inside|both|all / --samples N）
& 'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe' --background --factory-startup `
    --python tools/blender/ship-interior/build_wheelhouse.py -- --view all --samples 64

# 4) 实机光照近似预览（可选；输出 wheelhouse_preview_rt.png）
& 'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe' --background --factory-startup `
    --python tools/blender/ship-interior/build_wheelhouse.py -- --rt

# 5) 解析 GLB 复核契约
& $py tools/blender/ship-interior/verify_glb.py
```

- 建模脚本模块：`wh_core.py`（Builder/图元/材质库）、`wh_cabin.py`+`wh_cabin_mod.py`（围护结构/护墙/窗/顶棚/后门/长凳）、`wh_console.py`（驾驶台/抽屉/舵柱/罗经/车钟/仪表/油门）、`wh_props.py`（桌垫/海图/日志/放大镜/信物/花瓶/灯笼）、`wh_helm.py`（`HELM`）、`wh_bow.py`（`BOW_*`）、`wh_preview.py`（预览场景/灯/相机）、`build_wheelhouse.py`（总装/导出/渲染入口）。
- 外部 CC0 来源与许可、Fab 候选调研记录：`tools/blender/ship-interior/textures/CC0_SOURCES.md`。

---

## 8. 已知问题与限制

1. **三角面接近上限**：242,478 tris（上限 250k）；顶点按图元计 211,749。模块 83 个 + 根空物体 → 83 个网格对象；UE/Three 场景内建议按巡游/关卡需求做合并或 ISM 实例化（重复套件：窗×9、灯×4、抽屉×5、系缆桩×8 等可按实例复用）。
2. **83 个模块是「套件部件」而非「逐件可动」**：除 `HELM` 外，车钟拨杆、油门、门扇、抽屉均为静态一体（门/抽屉各自独立节点，轴心已设在合页/面板底部，可按需扩展动画）。
3. **船体外观衔接**：`BOW_*` 与 `boat.glb` 可能局部重叠（见第 6 节），需按第一人称/外部镜头切换；外部船壳下半部分不在本 GLB 中。
4. **预览世界非游戏世界**：预览中的石拱桥、白墙黛瓦民居、垂柳、乌篷船、水面与天空仅为氛围示意，由 `wh_preview.py` 程序生成，未导出；真实窗外景物以游戏场景为准。预览石桥（y≈−15.5..−18.4）与房屋为简化低模，不追求近景写实。
5. **黄色木调偏暖**：木纹与灯光整体偏暖橙；UE 内若使用中性日光可能显得更棕、更沉；若需更接近预览，可略加暖色补光/提高曝光 0.2–0.3 EV，或把 `WH_Teak/Walnut` 饱和度略降（在 `process_cc0.py` 里调 target mean 后重跑）。
6. **文字为位图**：牌匾「枫桥号」、轮毂「枫桥」、灯笼「枫桥」、车钟/罗经/船钟盘面、海图地名、日志封面均为嵌入贴图（楷体/宋体绘制），不可在引擎内改字；近看微小文字（铭牌、海图注记）分辨率有限。
7. **表盘指针**：罗经有 3D 红/铜指针（方向固定约 NNE 32°）；船钟、车钟、压力/滑油表指针与读数是烘焙在盘面贴图上的静态图案（不可动）；车钟拨杆静态在「半速后退」附近。
8. **透明镜片**：`WH_Glass` 为 alpha blend（非折射 transmission）；极端角度可能出现排序瑕疵，可隐藏或改材质。
9. **`plaque_poem.png`（夜半钟声到客船）已生成但未放入场景**（后墙被门、窗、钟表、长凳占满）；`cc0_leather.jpg` 为备用（最终抱枕用纯色皮革）。灯笼/顶灯丝绢的背面为单层发光面（双面材质）。
10. **测试范围**：Cycles 预览与 GLB 结构校验通过；未在 UE5 编辑器/Three.js 实机中运行（本轮环境无引擎运行时），HELM 旋转按解析+数学验证；UE 材质转换（clearcoat/emissive strength/specular）以 Interchange 实际结果为准。
11. **预览相机**：VFOV 66° 固定；没有模拟船体摇摆（roll）、镜头抖动与速度 FOV 增幅；如游戏内 camera.fov 随速度从 66 增至 70，近景会略放大。
12. **使用的系统字体**仅用于把文字栅格化进贴图，不随包分发字体文件。

---

## 9. 许可与致谢

- 模型几何、程序化贴图、场景预览、脚本：本项目原创（随仓库交付）。
- 外部贴图（CC0 1.0）：Poly Haven（`dark_wood`, `rosewood_veneer1`, `teak_veneer`, `wood_floor_deck`, `rough_linen`, `quatrefoil_jacquard_fabric`, `brown_leather`[备用]）与 ambientCG（`Metal009`, `Metal001`）；逐项 URL/作者/许可见 `tools/blender/ship-interior/textures/CC0_SOURCES.md`。
- Fab/Sketchfab 免费候选仅做对比调研（见同文件），未下载/未复用其几何或贴图。
