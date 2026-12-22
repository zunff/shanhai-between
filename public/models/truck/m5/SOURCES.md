# M5 写实牵引车 + 三类挂车资产来源（`public/models/truck/m5/`）

本目录是 **M5 车头/挂车外观** 的成品 GLB：

- **写实牵引车**（P1）：`shacman_tractor.glb` —— 国产陕汽 X6000 4×2 牵引车，CC BY 4.0，山海藏蓝涂装（去原厂字标 + 拆 4 轮）。
- **三类可区分挂车**（P0，Plan B）：`trailer_{box,reefer,flatbed}.glb` —— 基于项目原创挂车派生的山海涂装三变体（项目原创）。

供 `unreal/scripts/import_assets.py` 导入为 `/Game/Shanhai/truck/{tractor_shacman,trailer_box,trailer_reefer,trailer_flatbed}/`；
运行时由 `ShanhaiWorldGen.cpp::BuildWorldTruckAndTraffic()` 组装，`ShanhaiTruck.cpp::UpdateTruckVisuals()`
按玩家当前挂车类型（`ShanhaiCompany::CurrentTrailerType(Career)`）切换显示。旧 `truck/tractor`、`truck/trailer` 保留为后备。

- 入库日期：**2026-12-22**（M5）
- 原始生成目录：`artifacts/m5_assets/variants/`（不入库）；生成脚本 `tools/blender/m5_truck/build_m5_trailers.py` + 贴图 `tools/blender/m5_truck/make_m5_textures.py`；底模 `public/models/truck/trailer.glb`（项目原创，`tools/blender/truck-exterior/`）
- 许可：**项目原创**（几何/材质派生自项目原创 `trailer.glb`；新涂装/字标为脚本原创绘制；木地板纹理为 CC0）。详见下方「许可与署名」。
- 完整选型/对比/候选记录：`docs/M5_TRUCK_ASSET_PLAN.md`；接入记录：`docs/M5_TRUCK_INTEGRATION.md`。

## 1. 文件清单（实测，`tools/blender/m5_truck/inspect_glb.py`）

### 1.1 牵引车外观（P1，CC BY 4.0）

| 文件 | 字节 | tris | 节点/材质/贴图 | bbox（glTF m，X宽 × Y高 × Z长） | SHA-256 |
|---|---:|---:|---|---|---|
| `shacman_tractor.glb`（**merged 版**） | 8,801,116 (8.39 MiB) | 207,261 | 9（8 mesh）/ 24 / 2（≤1024²） | 2.709 × 3.568 × 5.498（地面 y=0；前 z=+3.048，后 −2.45） | `0C5A7B849082501E78C6F3474896DE98DB10DF1181E03E06AD19CCA096F3B563` |

- 根节点 `tractor`；原点 = 纵向中心线与地面交点；**车底 y=0**；前 +Z / 左 +X；**鞍座中心 (0, 1.36, −1.05)**（与现 `Hitch` 偏移及挂车 root 契约一致）。
- 4×2；**已拆 4 轮**：`WHEEL_steer_L/R`、`WHEEL_drive_L/R`（轮毂见 §2.2）；轮胎 R≈0.615 m。车身合并为 `shacman_body`（1 个 StaticMesh，24 个材质槽）+ `shacman_decal_L/R` + `shacman_badge_front` → UE 里共 **12 个可见组件**（4 车身 + 4 轮 + 4 轮 pivot）；未用 97 节点分件版（组件 101 个，SceneProxy 开销大）；两版几何/bbox/轮毂/材质完全一致（truck-source `prepared/shacman_tractor_merged.glb`）。
- 涂装：山海藏蓝车漆（`Procedural_Car_paint`）+ 车门 `SHANHAI 山海物流 / 物流干线` 门贴 + 前徽标 `SHANHAI`；原厂 `SHACMAN` / `X6000` 字标几何已删除。保留低模简化内饰（第三人称透过车窗可见；第一人称隐藏外饰，用自建 `cab_interior.glb`）。
- 来源/作者/许可/改动见 §4；原始下载 `artifacts/m5_assets/raw/shacman_x6000_highpoly.glb`（不入库）；规整脚本 `tools/blender/m5_truck/prep_m5_assets.py`；预览 `artifacts/m5_assets/previews/prep_shacman_*.png`（按分件版渲染，merged 版几何/材质相同）。

### 1.2 三类挂车（P0，项目原创 Plan B）

| 类型 | 文件 | 字节 | tris（实例化） | 贴图 | bbox（glTF m，X宽 × Y高 × Z长） | SHA-256 |
|---|---|---:|---:|---|---|---|
| 厢式 `box` | `trailer_box.glb` | 3,493,340 (3.33 MiB) | 60,910 | 10 张，全部 ≤1024² | 2.935 × 4.301 × 13.446（前 z=+1.03，后 −12.416；无冷机，青绿「厢式快运」） | `80EBD448E2E07F8DAFAD107902EE963F3524249C69908079D837E1E2297E8BEF` |
| 冷藏 `reefer` | `trailer_reefer.glb` | 4,059,208 (3.87 MiB) | 63,744 | 12 张，全部 ≤1024² | 2.935 × 4.301 × 13.870（前 z=+1.454，后 −12.416；冷机+油箱+「冷链专线 −18℃」） | `0A525AB61106811DC8C7C9D2BD1D776B01997A1A64138878E7AB3E069DE5B924` |
| 平板 `flatbed` | `trailer_flatbed.glb` | 3,533,600 (3.37 MiB) | 54,274 | 12 张，全部 ≤1024² | 2.935 × 3.173 × 13.516（前 z=+1.10，后 −12.416；木地板+深蓝钢+栏栅+前挡板） | `EB16E31A8087F45B73847C1D011EA9D8623B6499F056891D19E93A7543874550` |

- 三件均无动画/蒙皮/相机/灯光，贴图全部内嵌；单件 ≤3.9 MiB、≤64k tris（远低于 80 MB / 面数上限）。
- 可区分性：box = 青绿「BOX EXPRESS 厢式快运」+ 无冷机；reefer = 藏蓝「COLD CHAIN EXPRESS −18℃」+ 冷机/油箱/尾门；flatbed = 深蓝钢梁 + 木地板 + 9 对立柱栏栅 + 前挡板 + 橙色反光带/侧字标。剪影、配色、文字三层可区分。

## 2. 挂接契约（与现 `public/models/truck/trailer.glb` 完全一致）

| 项 | 值 |
|---|---|
| 根节点 | `trailer`（三件同名） |
| 原点 | **牵引销（kingpin）**；轮底 / 地面在 root 下 **1.36 m**（glTF y=−1.361，实际取 1.36） |
| 朝向/轴 | glTF +X 左 / +Y 上 / +Z 前（UE 导入后 +Y 前 / +Z 上）；前 +Z |
| 轮组节点 | `WHEEL_trailer_L1..L3` / `WHEEL_trailer_R1..R3`，6 个独立节点，轮心 (±1.08, −0.86, −8.95/−10.05/−11.15) m、R=0.50 m，三件一致 → 复用 `AddWheelRig`（UE cm：`(±108, −895/−1005/−1115, −86)`，R 50） |
| 运行时挂接 | `TrailerRoot` 放在牵引销：`Hitch = Truck.Pos + F*(−1.05 m)`，Z = 路面高 + 0.24 m 路床 + **1.36 m 鞍座高** + 怠速微动；轮组 pivot 随 `WheelSpin` 滚动 |

### 2.2 牵引车轮组表（Shacman 4×2，UE 车局部 cm：X=左、Y=前、Z=上）

| 节点 | glTF hub (x左, y上, z前) m | UE cm (x左, y前, z上) | 半径 m | 转向 |
|---|---|---|---:|---|
| `WHEEL_steer_L` | (0.938, 0.616, 1.930) | (93.8, 193.0, 61.6) | 0.615 | 是 |
| `WHEEL_steer_R` | (−0.921, 0.616, 1.930) | (−92.1, 193.0, 61.6) | 0.615 | 是 |
| `WHEEL_drive_L` | (0.814, 0.616, −1.478) | (81.4, −147.8, 61.6) | 0.615 | 否 |
| `WHEEL_drive_R` | (−0.798, 0.616, −1.478) | (−79.8, −147.8, 61.6) | 0.615 | 否 |

> 左右轮毂有 ~1.7 cm 不对称（按源模型实测）；旧自建 `truck/tractor`（6×4，6 轮）保留为未导入 `tractor_shacman` 时的后备。

## 3. 导入 / 运行

- `unreal/scripts/import_assets.py` 的 `ITEMS` 新增：
  - `truck/tractor_shacman` ← `truck/m5/shacman_tractor.glb`（P1；未导入时自动回退旧 `truck/tractor` 6 轮）
  - `truck/trailer_box` ← `truck/m5/trailer_box.glb`
  - `truck/trailer_reefer` ← `truck/m5/trailer_reefer.glb`
  - `truck/trailer_flatbed` ← `truck/m5/trailer_flatbed.glb`
- 局部导入：`SHANHAI_IMPORT_ONLY=truck/tractor_shacman,truck/trailer_box,truck/trailer_reefer,truck/trailer_flatbed`（合并写 `imported_assets.json` / `ShanhaiAssets.generated.inl`；旧 `truck/tractor`、`truck/trailer` 保留为后备）。
- 运行：牵引车：`truck/tractor_shacman` 已导入 → 用 Shacman + 4 轮表（`WHEEL_steer_L/R`、`WHEEL_drive_L/R`）；否则旧 `truck/tractor` + 6 轮表。挂车：三组都建在 `TrailerRoot` 下（`TrailerRoots[0..2]`），只显示 `CurrentTrailerType` 对应组；无当前挂车（`−1`）→ 隐藏全部；若新组未导入（旧 Content）→ 自动回退单组 `truck/trailer`（旧资产）。
- 旧 `public/models/truck/trailer.glb` 保留不动（后备 + 兼容旧 Content / 旧档）。

## 4. 许可与署名

**CC BY 4.0（必须署名；已随本文件与 `docs/M5_TRUCK_INTEGRATION.md` 保留）**

- “**shacman x6000 Highpoly**” by **mormphy** — https://sketchfab.com/models/86b9646fe142444fa259bd4594018f7b — **CC BY 4.0**（https://creativecommons.org/licenses/by/4.0/）。
  改动：前向 +X → 绕竖轴 −90° 成前 +Z；整体 ×1.4705（鞍座 0.84 → 1.36 m，车长 5.498 m）；中心线对齐/地面 y=0/鞍座 z=−1.05；车漆改山海藏蓝（去 sheen）；新增 `SHANHAI` 前徽标与车门山海门贴（1024×400）；删除原厂 `SHACMAN`/`X6000` 字标几何；拆 4 轮为 `WHEEL_steer_L/R`、`WHEEL_drive_L/R`；清空动画；重打包为 `shacman_tractor.glb`（2 张内嵌贴图 ≤1024²）。**不暗示原作者背书**。
  **商标提示**：原型阶段保留源模型少量车型细节/车牌；商业发行前复核或替换。`SHANHAI` 徽标/门贴为本项目绘制。

**项目原创（无第三方署名义务）**
- 几何 / 材质 / 轮组 / 底盘：派生自项目原创 `public/models/truck/trailer.glb`（`tools/blender/truck-exterior/`，见 `public/models/truck/exterior/MANIFEST.md`）。
- 新涂装/字标（`livery_box_side`、`livery_reefer_side`、`rear_brand_box/reefer`、`flatbed_headboard`、`flatbed_side_decal` 等）：`tools/blender/m5_truck/make_m5_textures.py` 原创绘制；仅用本机 Windows 系统字体光栅化为位图，**不嵌入/不分发字体文件**。

**CC0 1.0（已署名，无需许可费）**
- 平板木地板纹理 `wood_deck` / `wood_deck_normal`：**Poly Haven `brown_planks_03`** by **Rob Tuytel**，CC0 1.0 — https://polyhaven.com/a/brown_planks_03 （经项目 `tools/blender/architecture/textures/1024/plank_base.jpg` 调色 + 生成法线）。
- 其余通用材质（轮胎/轮辋/拉丝金属/泥挡/反光条/车牌等）沿用项目既有 ambientCG CC0 素材（见 `public/models/truck/exterior/MANIFEST.md`）。

**未采用候选（仅选型记录，不在本目录）**
- Scania R440（r34maxpro，CC BY 4.0）、Noblecat 冷藏挂车、Arsen 平板挂车、NLM 厢式挂车：见 `docs/M5_TRUCK_ASSET_PLAN.md` §2/§6/§9。若后续采用其成品，须在本文件与 `docs/ASSET_SOURCES.md` 补 CC BY 4.0 署名与改动说明。
