# 重卡外观资产 MANIFEST — `tractor.glb` / `trailer.glb`

《山海之间》· SHANHAI LOGISTICS 重卡外观（牵引车 + 13.2 m 冷藏半挂）— Blender 4.5.10 LTS 程序化建模，Cycles CPU 预览。
本文件是交付清单与集成核对表；来源/许可/套件说明/复现步骤见 [`tools/blender/truck-exterior/REPORT.md`](../../../../tools/blender/truck-exterior/REPORT.md)。

> 版本：v1.0（2026-12-20）　生成脚本：`tools/blender/truck-exterior/build_truck_exterior.py`　
> 校验脚本：`tools/blender/truck-exterior/verify_glb.py` → `glb_report.json`（全部 89 项检查通过：牵引车 42 / 挂车 47）　
> 机器可读套件表：`exterior/kit_index.json`（47 个部件）。

---

## 1. 交付文件

| 文件 | 说明 | 大小 |
|---|---|---|
| `public/models/truck/tractor.glb` | 牵引车外观（6×4 高顶平头 cab-over） | **4,591,016 B = 4.38 MiB（4.59 MB）** · sha256 `12EE7700CFD2F205…C0FBD8` |
| `public/models/truck/trailer.glb` | 冷藏半挂 SH-0427（13.2 m 箱体 + 冷机 + 三轴） | **4,658,192 B = 4.44 MiB（4.66 MB）** · sha256 `570582B8…A4CD5` |
| `public/models/truck/exterior/tractor_preview.png` | 牵引车 3/4 前视 · 1440×900 · Cycles 56 spp | 1.41 MB |
| `public/models/truck/exterior/trailer_preview.png` | 挂车 3/4 左后视（晚霞）· 1440×900 · 56 spp | 1.16 MB |
| `public/models/truck/exterior/truck_preview.png` | **合体按游戏姿态**（trailer 在 tractor 根 `(0,1.36,-1.05)`）· 1440×900 · 56 spp | 1.33 MB |
| `public/models/truck/exterior/truck_rear_preview.png` | 加映：合体 3/4 左后视（近似游戏追车视角）· 44 spp | 1.44 MB |
| `public/models/truck/exterior/tractor_front_preview.png` | 加映：前脸近景（格栅/徽标/大灯/牌照） | 1.37 MB |
| `public/models/truck/exterior/trailer_rear_preview.png` | 加映：尾门/锁杆/牌照/防钻护栏 | 1.16 MB |
| `public/models/truck/exterior/trailer_front_preview.png` | 加映：冷机（COLD KING CR-450）特写 | 1.28 MB |
| `public/models/truck/exterior/tractor_side_preview.png` | 加映：牵引车左侧正视（油箱/踏步/轮拱/门贴） | 1.40 MB |
| `public/models/truck/exterior/tractor_side_R_preview.png` | 加映：牵引车右侧正视（电瓶箱/尿素箱/排气/进气） | 1.39 MB |
| `public/models/truck/exterior/kit_index.json` | 47 个套件部件（节点、类别、轴心、包围盒、三角面、材质） | 32 KB |
| `tools/blender/truck-exterior/` | 复现脚本 6 个 + 贴图生成器 + `tex/`（自建贴图）+ `tex_cc0/`（CC0 原始素材与 `SOURCES.md`）+ `REPORT.md` + `glb_report.json` | — |

体积预算：tractor ≤ 16 MB（实际 4.38 MiB）、trailer ≤ 14 MB（实际 4.44 MiB）。全部贴图内嵌，无外部 URI。
未导出任何相机、灯光、动画、骨骼、预览地面/背景（glTF 检查通过）。
（注：`blender` 的 glTF 导出对节点/材质顺序非字节确定；重复运行脚本时几何、检查项与文件大小完全一致，仅 GLB 二进制哈希可能变化——上表哈希为本次交付文件。）

---

## 2. 坐标与轴约定（严格按接口契约）

| | glTF（交付） | Blender（建模） |
|---|---|---|
| 上 | **+Y** | +Z |
| 车头 | **+Z** | −Y |
| 车辆左侧（左舵驾驶侧） | **+X** | +X |
| 单位 | 米 | 米 |

- 导出参数：`export_yup=True`（Blender 默认），映射 `glTF X = Blender X`、`glTF Y = Blender Z`、`glTF Z = −Blender Y`。
- **`tractor.glb` 根节点 `tractor`**：原点 = 车辆纵向中心线与地面的交点；轮胎触地 `y = 0`（实测 min y = **−0.001 m**），x=0 为纵向中心线（左右最宽对称 ±1.6175 m 为后视镜）。
- **`trailer.glb` 根节点 `trailer`**：原点 = 鞍座牵引销接合点（第五轮顶面中心）。挂车局部地面在 `y = −1.36`（实测最低点 **−1.361 m**），三轴轮心 `y = −0.86`、半径 0.50 → 触地 `y = −1.36`。
- **合体姿态**：`trailer` 根节点相对 `tractor` 根节点放在 glTF `(0, 1.36, −1.05)` ⇒ 挂车地面与牵引车地面同为 y=0；牵引车第五轮顶面 y=1.352 @ z=−1.05，挂车牵引销板底面 y=1.368 → 间隙 16 mm，挂车牵引销（r=0.048，长 0.16 m）落入第五轮 V 形槽。
- 根节点 `rotation`/`scale` 均未导出（恒等）；所有静态部件是根节点的直接子级（object translation = 0），仅 `WHEEL_*` 带 translation。

---

## 3. 节点清单

两个 GLB 都是**单场景、单根节点**：`scenes[0].nodes = [root]`；根节点全部子级如下（24 / 23 个）。
`WHEEL_*` 全部是 **root 的直接子级**（无中间组），其余为静态部件（同一层级）。

### 3.1 `tractor.glb` — root `tractor`，24 个子节点

| 节点 | 套件组 | 三角面 | 材质槽（材质名） |
|---|---|---:|---|
| `tractor_cab` | Cab_Shell | 1,156 | M_PaintSeaBlue, M_BlackPlastic, M_Glass |
| `tractor_cab_trim` | Cab_Trim | 5,466 | M_BlackPlastic, M_Glass, M_Chrome, M_AmberEmit, M_RubberTrim, M_PaintDeep, M_Steel, M_DarkPlastic, M_WhiteEmit |
| `tractor_cab_decals` | Cab_Decal | 4 | M_CabDecal (alpha MASK) |
| `tractor_front_grille` | Grille_Assembly | 1,492 | M_BlackPlastic, M_GrilleMesh, M_Chrome, M_Badge (MASK) |
| `tractor_front_bumper` | Front_Bumper | 1,040 | M_PaintDeep, M_BlackPlastic, M_Aluminum, M_Chrome, M_RedPaint |
| `tractor_headlights` | Headlamp_Assembly | 4,052 | M_BlackPlastic, M_DarkSteel, M_DRLEmit, M_Chrome, M_HeadEmit, M_Lens (BLEND), M_AmberEmit |
| `tractor_plates` | Plates | 540 | M_BlackPlastic, M_PlateTractor, M_Chrome |
| `tractor_mirrors` | Mirror_Assembly | 3,672 | M_BlackPlastic, M_Mirror, M_Orange |
| `tractor_roof_equipment` | Roof_Kit | 3,816 | M_PaintSeaBlue, M_BlackPlastic, M_AmberEmit, M_Chrome, M_DarkSteel, M_Cream, M_Orange |
| `tractor_steps` | Cab_Steps | 1,256 | M_BlackPlastic, M_Aluminum, M_DarkSteel |
| `tractor_chassis` | Chassis | 1,484 | M_DarkSteel, M_BlackPlastic, M_DarkPlastic |
| `tractor_fifth_wheel` | Fifth_Wheel | 3,024 | M_CastSteel, M_Steel, M_DarkSteel |
| `tractor_fuel_tank_L` | Fuel_Tank_L | 1,768 | M_Brushed*, M_DarkSteel, M_Chrome, M_BlackPlastic, M_DieselLabel (MASK) |
| `tractor_side_gear_R` | Side_Gear_R | 2,404 | M_DarkPlastic, M_BlackPlastic, M_Chrome, M_Aluminum, M_DarkSteel, M_CoolantBlue |
| `tractor_exhaust_stack_R` | Exhaust_Stack_R | 1,416 | M_Chrome, M_BlackPlastic, M_Perf, M_Steel, M_DarkSteel |
| `tractor_air_intake_L` | Air_Intake_L | 1,240 | M_Chrome, M_BlackPlastic, M_Steel, M_DarkSteel |
| `tractor_fenders` | Drive_Fenders | 4,636 | M_Fender, M_DarkSteel, M_RubberTrim, M_Mudflap, M_Reflective |
| `tractor_rear_lights` | Rear_Lights | 992 | M_RedEmit, M_AmberEmit, M_WhiteEmit, M_ReflectRed |
| `WHEEL_steer_L` | Wheel_Kit | 3,914 | M_TireRubber*, M_Steel, M_Rubber, M_Chrome, M_Stainless, M_RimFace, M_HubCap (MASK), M_TireDecal (MASK) |
| `WHEEL_steer_R` | Wheel_Kit | 3,914 | 同上（镜像网格 `mesh_steer_R`） |
| `WHEEL_drive_L1` | Wheel_Kit | 5,514 | 同上（`mesh_drive_L`，双胎） |
| `WHEEL_drive_R1` | Wheel_Kit | 5,514 | 同上（`mesh_drive_R`） |
| `WHEEL_drive_L2` | Wheel_Kit | 5,514 | 复用 `mesh_drive_L` |
| `WHEEL_drive_R2` | Wheel_Kit | 5,514 | 复用 `mesh_drive_R` |

合计 **69,342 tris（实例化）/ 58,314 tris（唯一网格）**、97,463 唯一顶点、22 个唯一网格、39 个材质槽（含 `M_Lens` 1 个 BLEND）。
`*` = 使用外部 CC0 衍生贴图（ambientCG Metal009 / Rubber004）。

### 3.2 `trailer.glb` — root `trailer`，23 个子节点

| 节点 | 套件组 | 三角面 | 材质槽 |
|---|---|---:|---|
| `trailer_body` | Box_Shell | 3,224 | M_CreamMatte, M_Cream, M_Aluminum, M_AmberEmit, M_RedEmit, M_Reflective |
| `trailer_livery_L` | Livery_Side_L | 2 | M_LiverySide（4096×880 侧板涂装） |
| `trailer_livery_R` | Livery_Side_R | 2 | M_LiverySide（同一贴图，UV 翻转，文字不镜像） |
| `trailer_reefer_unit` | Reefer_Unit | 1,414 | M_ReeferHousing, M_ReeferFront, M_Orange, M_Steel, M_BlackPlastic, M_DarkPlastic, M_ReeferSide (MASK) |
| `trailer_undercarriage` | Undercarriage | 1,504 | M_BlackPlastic, M_DarkSteel, M_Steel |
| `trailer_landing_gear` | Landing_Gear | 1,468 | M_DarkSteel, M_Steel, M_BlackPlastic |
| `trailer_side_guards` | Side_Guards | 2,552 | M_Aluminum, M_Steel, M_DarkSteel, M_ReflectAmber |
| `trailer_toolbox` | Toolbox | 760 | M_Aluminum, M_Brushed*, M_Chrome, M_DarkSteel |
| `trailer_reefer_tank` | Reefer_Fuel_Tank | 1,420 | M_Brushed*, M_DarkSteel, M_BlackPlastic, M_Steel |
| `trailer_spare_wheel` | Spare_Wheel | 3,468 | M_TireRubber*, M_Steel, M_Rubber, M_Chrome, M_Stainless, M_RimFace, M_DarkSteel |
| `trailer_fenders` | Trailer_Fenders | 7,380 | M_Fender, M_DarkSteel, M_RubberTrim, M_Mudflap, M_AmberEmit |
| `trailer_rear_frame` | Rear_Frame | 1,340 | M_Aluminum, M_BlackPlastic, M_RubberTrim |
| `trailer_rear_door_L` | Rear_Door_L | 2,028 | M_Cream, M_CreamMatte, M_Steel, M_Chrome, M_ReflectAmber |
| `trailer_rear_door_R` | Rear_Door_R | 2,028 | 同上（含 2 根锁杆 + 把手 + 3 铰链） |
| `trailer_rear_brand` | Rear_Brand_Decal | 2 | M_RearBrand (MASK) |
| `trailer_rear_underrun` | Rear_Underrun | 630 | M_Aluminum, M_Reflective, M_DarkSteel, M_ReflectRed |
| `trailer_rear_lights` | Trailer_Rear_Lights | 1,438 | M_BlackPlastic, M_RedEmit, M_AmberEmit, M_WhiteEmit, M_PlateTrailer, M_Chrome |
| `WHEEL_trailer_L1/R1` | Wheel_Kit | 2×5,514 | 同牵引车车轮（`mesh_trailer_L` / `mesh_trailer_R`，双胎 R=0.50） |
| `WHEEL_trailer_L2/R2` | Wheel_Kit | 2×5,514 | 复用 `mesh_trailer_L/R` |
| `WHEEL_trailer_L3/R3` | Wheel_Kit | 2×5,514 | 复用 `mesh_trailer_L/R` |

合计 **63,744 tris（实例化）/ 41,688 tris（唯一网格）**、69,269 唯一顶点、19 个唯一网格、31 个材质槽。

---

## 4. 轮心位置表（核对用，glTF 坐标，米）

所有 `WHEEL_*` 节点：**原点 = 轮心；无 rotation、无 scale（恒等）；绕自身 X 轴旋转即滚动/转向**。
网格顶点以节点原点为中心（Y/Z 对称，误差 < 0.4 mm），左右镜像已烘进网格（`_L` 外面朝 +X、`_R` 外面朝 −X），侧壁字标两侧均不镜像。
双胎节点内含 2 条轮胎（中心 ±0.145 m）+ 轴头/轮辋 + 10 颗轮毂螺母 + 轮毂盖 + 胎侧贴花；节点宽度 0.593 m。

### `tractor.glb`

| 节点 | 轮心 (x, y, z) glTF | 半径 | 类型 | 唯一网格 | 局部包围盒 x | 三角面 |
|---|---|---|---:|---|---|---:|
| `WHEEL_steer_L` | **(+1.09, 0.52, +1.80)** | 0.52 | 单胎 | `mesh_steer_L` | [−0.154, +0.173] | 3,914 |
| `WHEEL_steer_R` | **(−1.09, 0.52, +1.80)** | 0.52 | 单胎 | `mesh_steer_R` | [−0.173, +0.154] | 3,914 |
| `WHEEL_drive_L1` | **(+1.07, 0.52, −1.00)** | 0.52 | 双胎 | `mesh_drive_L` | [−0.293, +0.300] | 5,514 |
| `WHEEL_drive_R1` | **(−1.07, 0.52, −1.00)** | 0.52 | 双胎 | `mesh_drive_R` | [−0.300, +0.293] | 5,514 |
| `WHEEL_drive_L2` | **(+1.07, 0.52, −2.10)** | 0.52 | 双胎 | 复用 `mesh_drive_L` | 同上 | 5,514 |
| `WHEEL_drive_R2` | **(−1.07, 0.52, −2.10)** | 0.52 | 双胎 | 复用 `mesh_drive_R` | 同上 | 5,514 |

轮胎触地：局部 min y = −0.524（含贴花面），轮心 y=0.52 ⇒ 世界 y ≈ −0.001 ~ 0。
共享：6 节点 → 4 个唯一网格（L1/L2 共享、R1/R2 共享）。

### `trailer.glb`

| 节点 | 轮心 (x, y, z) glTF | 半径 | 类型 | 唯一网格 |
|---|---|---|---:|---|---|
| `WHEEL_trailer_L1` / `R1` | **(+1.08, −0.86, −8.95)** / (−1.08, −0.86, −8.95) | 0.50 | 双胎 | `mesh_trailer_L` / `mesh_trailer_R` |
| `WHEEL_trailer_L2` / `R2` | **(+1.08, −0.86, −10.05)** / (−1.08, −0.86, −10.05) | 0.50 | 双胎 | 复用 |
| `WHEEL_trailer_L3` / `R3` | **(+1.08, −0.86, −11.15)** / (−1.08, −0.86, −11.15) | 0.50 | 双胎 | 复用 |

轮心 y=−0.86 + R 0.50 ⇒ 局部 y=−1.36 ⇒ 与 tractor 合体后世界 y=0。共享：6 节点 → 2 个唯一网格。
备胎 `trailer_spare_wheel`（非 WHEEL 节点）在挂车底盘下水平放置于 (0, 6.05, −0.355) Blender = glTF (0, −0.355, −6.05)，R=0.50。

---

## 5. 包围盒（glTF，米，由 GLB POSITION accessor 计算）

| 资产 | min (x, y, z) | max (x, y, z) | 尺寸 (宽 × 高 × 长) |
|---|---|---|---|
| `tractor` | (−1.6175, −0.001, −3.357) | (+1.6175, +4.860, +3.799) | **3.235 × 4.861 × 7.156** |
| `trailer` | (−1.4675, −1.361, −12.416) | (+1.4675, +2.940, +1.454) | **2.935 × 4.301 × 13.870** |
| 合体（tractor ∪ trailer+offset） | x −1.6175 … +1.6175；y −0.001 … 4.860；z −12.416 … +3.799 | | **3.24 × 4.86 × 16.22** |

- tractor 宽度不含后视镜：车身 2.47（±1.235），车轮 2.70（±1.35），后视镜 ±1.6175。高度 4.86 含天线鞭（车顶 4.07，空滤/排气顶 3.45）；长度 7.156 = 前大灯罩 −3.80 → 后挡泥帘 +3.36。
- trailer：箱体宽 2.52（±1.26）；最大宽 2.935 = 三轴双胎 + 挡泥板（±1.4675）；箱体顶 y=+2.90（轮眉/箱顶附件 +2.94）；**前缘 z=+1.00（箱体）/ +1.454（冷机罩前缘，凸出 0.454 m）**；后缘 z=−12.20（箱体）/ −12.416（后防钻反光条）。
- 挂车箱体（含圆角壳）：x ±1.26，y 0.10…2.90，z −12.20…+1.00。

---

## 6. 贴图清单（全部内嵌，PNG/JPEG 原格式）

### `tractor.glb` — 13 张（约 1.2 MB 图像数据）

| 图像名 | 尺寸 | 格式/大小 | 用途材质 | 来源 |
|---|---|---|---|---|
| `cab_decal` | 1440×560 | PNG 50 KB | M_CabDecal（两侧车门贴花，alpha MASK） | 自建 Pillow |
| `badge_front` | 768×256 | PNG 22 KB | M_Badge（前格栅徽标） | 自建 |
| `plate_tractor` | 600×190 | PNG 91 KB | M_PlateTractor（前/后牌照 鲁B·8K521） | 自建 |
| `diesel_label` | 512×256 | PNG 24 KB | M_DieselLabel（油箱 DIESEL 柴油贴标） | 自建 |
| `grille_mesh` | 256×256 | JPEG 28 KB | M_GrilleMesh（菱形网格，可平铺） | 自建 |
| `rim_face` | 1024×1024 | JPEG 367 KB | M_RimFace（铝合金轮辋面：10 散热孔/螺栓圈/拉丝） | 自建 |
| `tire_decal` | 1024×1024 | PNG 86 KB | M_TireDecal（胎侧 SHANHAI / ROADMASTER 315/80R22.5） | 自建 |
| `hubcap` | 256×256 | PNG 13 KB | M_HubCap（轮毂盖中心徽标） | 自建 |
| `reflective` | 512×64 | JPEG 4 KB | M_Reflective（红白反光带，可平铺） | 自建 |
| `mudflap` | 512×512 | JPEG 60 KB | M_Mudflap（挡泥帘 SHANHAI COLD CHAIN） | 自建 |
| `perf` | 256×256 | JPEG 17 KB | M_Perf（排气隔热罩冲孔，可平铺） | 自建 |
| `brushed_cc0` | 1024×1024 | JPEG 148 KB | M_Brushed（拉丝铝；油箱） | **ambientCG Metal009, CC0** 衍生 |
| `rubber_cc0` | 1024×1024 | JPEG 151 KB | M_TireRubber（轮胎胎体细纹） | **ambientCG Rubber004, CC0** 衍生 |

### `trailer.glb` — 12 张（约 2.1 MB 图像数据）

| 图像名 | 尺寸 | 格式/大小 | 用途材质 | 来源 |
|---|---|---|---|---|
| `livery_side` | **4096×880** | JPEG 782 KB | M_LiverySide（左右侧板整幅涂装） | 自建 |
| `reefer_front` | 1024×1024 | JPEG 353 KB | M_ReeferFront（冷机前脸：双风扇、格栅、控制面板、品牌） | 自建 |
| `reefer_side` | 720×160 | PNG 11 KB | M_ReeferSide（冷机侧面品牌，MASK） | 自建 |
| `trailer_rear_brand` | 1280×240 | PNG 33 KB | M_RearBrand（尾门品牌，MASK） | 自建 |
| `plate_trailer` | 600×190 | PNG 90 KB | M_PlateTrailer（鲁B·8K5挂） | 自建 |
| `rim_face` / `tire_decal` / `hubcap` | 1024²/1024²/256² | JPEG/PNG | 同牵引车（车轮共享材质） | 自建 |
| `mudflap` / `reflective` | 512² / 512×64 | JPEG | 同牵引车 | 自建 |
| `brushed_cc0` / `rubber_cc0` | 1024² | JPEG | M_Brushed（工具箱/冷机油箱）· M_TireRubber（轮胎） | **ambientCG, CC0** 衍生 |

图像色彩空间：baseColor 一律 sRGB；仅预览地面的 `asphalt_cc0_rough.jpg` 用 Non-Color（不导出）。
外部素材 URL / 许可 / 衍生方式详见 `tools/blender/truck-exterior/tex_cc0/SOURCES.md` 与 `REPORT.md §2`。

---

## 7. 材质槽与 PBR 概览

- 全部使用 **Principled BSDF** 直接导出；扩展：`KHR_materials_clearcoat`、`KHR_materials_emissive_strength`；无自定义节点丢失。
- **车漆**：`M_PaintSeaBlue` 深海蓝金属漆 `#0E3D68` metallic 0.62 / rough 0.285 / **clearcoat 1.0 / coat rough 0.045**；`M_PaintDeep` `#0A2A45` 保险杠/机舱盖；`M_Cream` 奶油白 `#EFE6D2`；`M_Orange` 橙 `#EE6A28`。
- **金属**：`M_Chrome`（镀铬 r=0.065）、`M_Stainless`、`M_Aluminum`、`M_Brushed`（拉丝铝 1K CC0 贴图 + metallic 1.0 / r=0.29）、`M_Steel`、`M_DarkSteel`、`M_CastSteel`（第五轮铸钢）、`M_Perf`（冲孔隔热罩）、`M_GrilleMesh`（菱形格栅）。
- **塑料/橡胶**：`M_BlackPlastic`、`M_DarkPlastic`、`M_Fender`、`M_Rubber`（胎面花纹块）、`M_TireRubber`（胎体，CC0 细纹）、`M_RubberTrim`、`M_ReeferHousing`。
- **玻璃/镜片**：`M_Glass`（深色车窗，opaque glossy）、`M_Mirror`（镜面 metallic 1.0）、`M_Lens`（大灯透明罩 **alpha 0.16 / BLEND**）。
- **发光**：`M_HeadEmit`（暖白投影灯芯，3.0）、`M_DRLEmit`（冷白 LED 日行灯带，3.8）、`M_AmberEmit`（转向/示廓/警示灯，2.1）、`M_RedEmit`（尾灯，2.3）、`M_WhiteEmit`（倒车/工作/牌照灯，1.8）。
- **反光**：`M_Reflective`（红白带纹理）、`M_ReflectRed`、`M_ReflectAmber`（微自发光反射片）。
- **alpha 模式**：`M_CabDecal`、`M_Badge`、`M_DieselLabel`、`M_HubCap`、`M_TireDecal`、`M_RearBrand`、`M_ReeferSide` → **MASK**（cutoff 0.35，Blender 导出后由脚本改写 `alphaMode`）；`M_Lens` → **BLEND**（alpha 0.16）。其余 OPAQUE。
- 39 / 31 个材质槽是「节点×材质」展开后的 glTF 材质数（同名材质两车共享定义，如 `M_RimFace`、`M_Brushed`）；无重复贴图。完整表见 `glb_report.json → materials`。

---

## 8. 校验结果（`verify_glb.py` 回读 GLB）

```
tractor.glb  4.38 MiB | nodes 25 | mesh nodes 24 | unique meshes 22 | tris(instanced) 69342 | materials 39 | images 13
 bounds glTF min [-1.6175, -0.001, -3.357]  max [1.6175, 4.86, 3.799]
 root: ['tractor'] | children: 24 | extensions: KHR_materials_clearcoat, KHR_materials_emissive_strength
 checks: 42 passed, 0 failed

trailer.glb  4.44 MiB | nodes 24 | mesh nodes 23 | unique meshes 19 | tris(instanced) 63744 | materials 31 | images 12
 bounds glTF min [-1.4675, -1.361, -12.416]  max [1.4675, 2.94, 1.454]
 root: ['trailer'] | children: 23 | extensions: KHR_materials_clearcoat, KHR_materials_emissive_strength
 checks: 47 passed, 0 failed
ALL CHECKS PASSED
```

逐项检查覆盖：
1. 单场景、单根节点，名称 `tractor` / `trailer`，根恒等变换；
2. 12 个 `WHEEL_*` 全部为 root 直接子级、无 rotation/scale、translation 与契约误差 < 0.005 m；
3. 每个车轮网格 Y/Z 居中（|cy|,|cz| < 0.004）、底部 y=−R（误差 < 8 mm）→ 绕 X 自转不偏心；
4. 车轮共享：tractor 6→4 网格、trailer 6→2 网格；左右镜像面朝外；
5. 接地：tractor min y=−0.001；trailer 局部 min y=−1.361（= −1.36 − 1 mm）；挂车轮心 y=−0.86；
6. 无相机、无灯光、无动画、无骨骼、单场景；全部贴图内嵌（`uri` 不存在）；
7. 朝向：tractor 车头朝 +Z（max z=+3.799）；trailer 车尾 −12.416、冷机前缘 +1.454（即牵引销前方 1.45 m，相对箱体前缘 +1.00 凸出 0.454 m）；X 关于 0 对称。

更细的逐节点清单（pivot、bbox、材质、三角面）见 `glb_report.json` 与 `kit_index.json`。

---

## 9. 预览图与场景说明（仅供展示，不包含在 GLB 中）

- 预览环境：Cycles CPU · AgX · Medium High Contrast；**Poly Haven HDRI `belfast_sunset_puresky` 1K（CC0）** + 暖色太阳光 + 冷补光/轮廓光；地面为 **ambientCG Asphalt033（CC0）** 平铺材质；道路标线为临时几何。暖色黄昏。
- 镜头（Blender 坐标，+X 左 / −Y 前）：
  - `tractor_preview`：cam (7.35, −10.3, 1.72) → target (−0.05, −0.42, 2.10)，53 mm；暖霞在左后。
  - `trailer_preview`：cam (8.6, 20.4, 1.25) → target (0.40, 7.1, 1.55)，48 mm；HDRI 旋转 90° 让落日在后方；挂车单独放置（地面 y=0）。
  - `truck_preview`：cam (20.4, −15.2, 3.75) → target (0.05, 4.4, 2.32)，59 mm；trailer 根置于 (0, 1.05, 1.36) Blender = glTF (0,1.36,−1.05)。
  - 加映：`truck_rear`、`tractor_front`、`trailer_rear`、`trailer_front`、`tractor_side`、`tractor_side_R`（镜头配置见 `build_truck_exterior.py → SHOT_CFG`）。
- 合体预览由脚本把 `trailer` 根节点移动到位后渲染，**GLB 本身两车根节点均在各自原点**（导出前已复位到 0）。

---

## 10. 快速核对清单（给集成方）

- [x] `tractor.glb` / `trailer.glb` 仅含车辆外观；无相机/灯/地面/动画。
- [x] glTF Y-up、+Z 车头、+X 左侧；米。
- [x] tractor 原点在车辆中心地面，轮胎 y≈0；trailer 原点在牵引销，合体偏移 (0, 1.36, −1.05)。
- [x] 6 + 6 个 `WHEEL_*` 顶层节点，原点在轮心、恒等旋转/缩放、自转轴 X、左右外面朝向正确。
- [x] 轮心：steer (±1.09, 0.52, 1.80)；drive (±1.07, 0.52, −1.00/−2.10)；trailer (±1.08, −0.86, −8.95/−10.05/−11.15)。
- [x] 挂车箱体：宽 2.52，y +0.10…+2.90，z +1.00…−12.20；冷机前凸 0.454 m。
- [x] 两侧贴花字向正确（左/右各自从观察者左→右阅读；右门牌/后牌照/侧板均在渲染图中核对）。
- [x] 体积：4.38 MiB / 4.44 MiB（预算 16 / 14 MB）。
- [x] 全部 89 条自动检查通过；预览 9 张已出图并逐张目检。
