# 山海城老街 · 扫描临街楼（Fab / Quixel Megascans 扫描件拼装）

> 任务 task-27（scan-facades）。把 6 个免费 Quixel Megascans 扫描 GLB 里的 **灰泥墙套件 + 旧木窗 + 旧木门 + 瓦屋面** 真正拼成 3 款可复用的「扫描临街楼」，落地山海城老街（S 70–175）。
> **原始 GLB 不入库**（在 `artifacts/fab/`，gitignore）；入库的只有拼装产物 `S1/S2/S3*.glb`（贴图 1024² 降采样）与拼装脚本 `tools/blender/scanned/`。
> 来源台账：[`docs/FAB_SCANS.md`](../../../docs/FAB_SCANS.md)（lead 维护 19 件总表）、[`docs/ASSET_SOURCES.md`](../../../docs/ASSET_SOURCES.md) §2e（源件）/ §2f（本产物）。

## 1. 产物（3 款 · 入库 `public/models/scanned/`）

| 模型 | 风格 | 墙体宽×深 (m) | 墙高 / 总高 (m) | 屋顶 | 正脸旧木窗 | 旧木门 | 顶点 / 三角 | GLB 体积 | 贴图 |
|---|---|---|---|---|---|---|---|---|---|
| **S1_OldPlasterHouse** | 灰泥旧窗排屋（2 层） | 5.8 × 5.6 | 6.00 / **7.30** | 3 片×2 坡瓦顶，檐高 5.88，出檐 0.35 m | 3（一层左 1 + 二层 2） | 1（一层右） | 323,501 / 564,687 | 19.43 MB | 4 材质 / 12 张 1024² JPEG q88 |
| **S2_OldShopfront** | 老街铺面（2 层 · 三开间） | 6.8 × 5.8 | 6.00 / **7.30** | 同上 | 5（一层 2 + 二层 3） | 1（居中） | 376,686 / 650,941 | 22.57 MB | 同上 |
| **S3_NarrowTownhouse** | 三层窄楼（3 层） | 5.0 × 5.6 | 8.46 / **9.65** | 同上（坡高 1.25 m） | 5（一层 1 + 二层 2 + 三层 2） | 1（一层右） | 408,112 / 707,916 | 24.26 MB | 同上 |

- **包围盒**：含屋顶出檐 → `(W+0.5) × (D+0.7) × H`（S1 6.343×6.446×7.296；S2 7.350×6.648×7.296；S3 5.538×6.446×9.651）。
- **坐标约定**：米制（1 unit = 1 m）；**正面 = 局部 +Y**（与现有 bld/车/人一致；Blender 里正面在 −Y，导出 glTF 后为 +Z，UE Interchange 映射到 +Y）；X = 沿街宽、Y = 进深、Z = 向上。**原点 = 灰泥墙体平面中心**（X/Y 居中），**底 z = 0**；因此 UE 侧直接 `ZBottom = 0` 落位（与 mint.gg 建筑「bbox 中心为原点」不同，`ShanhaiScanned::Catalog` 单独处理）。
- **材质（4 个/栋，命名清晰）**：`Mat_ScanWall`（灰泥墙 + 山墙补面）、`Mat_ScanWindow`（旧木窗）、`Mat_ScanDoor`（旧木门）、`Mat_ScanRoofBottom`（瓦屋面 + 檐下木构/椽头）；全部保留原扫描件的 basecolor + normal + ORM 三张贴图，**4096² → 1024² JPEG q88**（12 张/栋，约 3 MB），双面（源材质即 doubleSided）。
- **立体扫描件而非贴图平面**：墙体是带真实窗洞/窗台/线脚的 3D 灰泥板（11.2k 顶点/片，厚 0.4 m）；旧木窗（14.3k 顶点，12 格窗棂真实浮雕，凸出墙面 6 cm）；旧木门（5.1k 顶点，木格玻璃双开门，凸出 10 cm）；瓦屋面是 25.4k 顶点/片的真实筒瓦/板瓦 + 檐下木构（檐口出挑 0.35 m，檐下可见椽头与斗拱状木构）。
- 预览图（Blender Cycles，非入库）：`artifacts/scanned/previews/{S1,S2,S3}_{front,f34,b34}.png`；拼装报告 `artifacts/scanned/build_report.json`。

## 2. 用到的 Megascans 源件（5 个 GLB，全部 Free · Fab Standard License · Generated with AI: No）

| 源件（Fab 标题） | Fab 链接 | `artifacts/fab/` 文件 / SHA-256 | 在拼装里怎么用 |
|---|---|---|---|
| **Modular Building Wall Kit** | https://www.fab.com/listings/88e47d34-b536-4149-81cc-39820764e630 | `modular_building_wall_kit_vjtadajdw_high.glb` / `2e0fc6ea37c7e2694d6db584b0ad02c63511e58cb5856915c2ce8d2af3e28be3` | 5 mesh 实测：`…_003` 齐平灰泥墙（3.5×3.0×0.405 m，11,203 顶点，带旧木窗洞）；`…_004` 深框灰泥墙（3.5×3.0×0.486 m，11,233 顶点，窗框/窗台外凸 8.6 cm）→ **正面墙体**；`…_000` 0.5×0.5×3.0 m 灰泥墙柱（2,183 顶点）→ 转角壁柱 + 立面分间壁柱。`…_001`（0.9 m 带缺口角柱）、`…_002`（0.5×0.404 柱）未用。 |
| **Old Wooden Window** | https://www.fab.com/listings/a093a890-4f09-4575-adde-e316f16d7bb5 | `old_wooden_window_vmfwcabdw_high.glb` / `774d4af8c132b9c9879f0ec34fd542ad378292da39842e9c8de9f327ec3e3b7e` | 1 mesh，1.275×2.032×0.104 m，14,268 顶点，12 格旧木窗。**叠装在灰泥墙板的窗洞位置**（墙洞实测 1.25×1.62 m，旧木窗比洞大 → 完全盖住墙板自带的 3×2 窗，木窗棂 3D 浮雕凸出墙面 6 cm；墙板石窗台/窗套仍露出）。每栋 3–5 樘。 |
| **Old Wooden Door** | https://www.fab.com/listings/80e384cb-a50a-4721-8304-71903945ff69 | `old_wooden_door_wbdjciudw_high.glb` / `5c731706b9b9bcf41b744248e7e7e849af9fca64a220120c6dadd25faf954efc` | 1 mesh，1.406×2.331×0.092 m，5,070 顶点，木格玻璃双开门。叠装在墙板窗洞前（门 2.33 m 高 > 窗洞顶 2.20 m → 完整遮住窗洞，墙板石窗套成门套，落地 z=0）。每栋 1 樘。 |
| **Modular Shrine Roof Bottom** | https://www.fab.com/listings/81ee97bf-979a-447d-8fd4-ea76a6ae9dff | `modular_shrine_roof_bottom_wkkmej0dw_high.glb` / `ff74641c46dc5804753690ff238fe81f8bf831f075e10a7ed2a8e43dcfa948f9` | 5 mesh 里取 `…_000`：**单坡瓦面 + 檐口木构**（2.039×2.044×1.167 m，25,426 顶点；z 0.16→0.81 从檐口升到屋脊，檐下木构到 −0.353）。每栋 **6 片**：正面坡 3 片并排（沿街 6.3 m，缩放 1.03×1.58×1.73），背面坡 3 片旋转 180° 镜像，两坡在 y=0 屋脊相接（4 cm 搭接）。 |
| （评估后未用）**Modular Shrine Roof Top** | https://www.fab.com/listings/a8e5e86e-e87d-42f7-9ea4-66c22d1250be | `modular_shrine_roof_top_wkkmfaodw_high.glb` / `d4f2e8c2c59e6371fe62fa3a93f3f807bdd427da1781db236025289213fabb0f` | 4 mesh 实测是**转角/攒尖**模块（顶 001 最高点在 (−X,+Y) 角；顶 000 高边在 +X/+Y 边），与 Bottom 全套叠在一起是「对角屋脊的四坡/攒尖顶」，直接套在矩形临街楼上会变成歪斜单坡。故最终改用 Bottom 的干净单坡片拼双坡瓦顶；Top 与其余转角片、`Roof Tile` 单片（0.22×0.15×0.06 m，铺满 6 m 屋脊需 ~300 片 × 5.4k 顶点，不划算）未进最终模型。 |

> 所有源件实测结构、字节数、SHA-256 见 `docs/FAB_SCANS.md` 与 `artifacts/fab/manifest.json`；GLB 原始单位 cm、Blender 导入后 world scale = 0.01 → 已按世界米制拼装（脚本里用 `M @ src.matrix_world` 保留该缩放，再对源件局部坐标按实测米制摆位）。

## 3. 拼装方法（`tools/blender/scanned/`，可复现）

| 文件 | 作用 |
|---|---|
| `probe_scans.py` | 导入 6 个源 GLB，逐 mesh 输出 bbox / 原点 / 顶点 / 材质 / 贴图尺寸 → `artifacts/scanned/probe/probe.json`。 |
| `probe_window.py` / `probe_roof*.py` / `render_parts.py` | 量墙板窗洞（1.25×1.62 m）、探屋顶各片高度场（识别单坡片 vs 转角/攒尖片）、逐片渲染（`artifacts/scanned/parts/`）。 |
| **`build_scanned.py`** | **主拼装脚本**：`blender -b --factory-startup -P tools/blender/scanned/build_scanned.py -- [S1_OldPlasterHouse] [S2_OldShopfront] [S3_NarrowTownhouse]`（不带参数 = 3 款全建）→ `artifacts/scanned/raw/<Name>.glb`（4096² 贴图全分辨率，150–170 MB）+ `artifacts/scanned/build_report.json`。 |
| **`downsample_glb.py`** | 纯 Pillow + 手写 GLB 重打包：把内嵌的 4096² 贴图降到 **1024² JPEG q88**，重写 bufferView/buffer → `public/models/scanned/<Name>.glb`（19–24 MB）。`python tools/blender/scanned/downsample_glb.py <in.glb> <out.glb> 1024 88`。 |
| `render_building.py` | Cycles 预览（正面 / 前 45° / 后 45°，840×740，24 spp）→ `artifacts/scanned/previews/`。 |

拼装要点（详见 `build_scanned.py` 注释）：
1. **墙体**：正面每层 `bays` 片 `…_004` 深框灰泥墙（S1/S3 两开间各 W/2 宽；S2 三开间各 W/3 宽）；左右侧墙各 1 片 `…_003` 沿进深拉伸（1 片/层，x 缩放 1.6），背面 1 片/层；全部按楼层 `storey`（S1/S2 3.0 m，S3 2.82 m）叠高。
2. **壁柱**：`…_000` 灰泥柱，4 个转角 + 立面分间（2 开间在正中 1 根、3 开间在 ±W/6 两根），通高到墙顶（z 缩放 = 墙高/3.0），前凸墙面 4 cm，用来盖住墙板拼缝。
3. **旧木窗 / 旧木门**：正面叠装（见 §2）；窗底 z=0.53 m（S1/S2），S3 按层高 2.82 m 排布（0.53 / 3.35 / 6.17 m）；门底 z=0。
4. **屋顶**：`…_000` 单坡瓦片 ×3 前坡 + ×3 后坡（180° 旋转），前檐出挑 0.35 m、两侧各 0.25 m；檐口底比墙顶低 0.12 m，坡高 1.35 m（S3 1.25 m）→ 总高 7.30 / 9.65 m。
5. **山墙补面**：双坡两端在墙顶到屋脊间是三角形开口 → 用 2 个三角面（每端 1 个，灰泥材质，UV 取灰泥墙板背面的灰泥 UV 区域）封口；面在墙外侧内收 5 cm，底边 5.86 m（压在瓦檐下），顶到屋脊 + 3 cm。**没有新生成任何贴图**，全部来自扫描件自带的 4 套 4096² 贴图。
6. **合并 / 导出**：所有部件 join 成一个 mesh（多材质槽），`transform_apply`，按 bbox 重心归零 X/Y、底 z=0，glTF 2.0 导出（Y-up、法线、UV、不导出相机/灯、不导出切线由 UE 计算）。
7. **实测校正过的坑**：① 源 mesh 局部单位是 cm（object world scale 0.01）→ 摆位必须 `M @ src.matrix_world`；② 屋顶 Top/Bottom 全套叠放是转角/攒尖模块，不是矩形双坡 → 改用单坡片；③ S2 初版把门窗放在正中壁柱后 → 木窗棂/门板被壁柱穿模 → 改三开间（2 根壁柱在拼缝），门窗全部对准墙板自带窗洞；④ 山墙三角形不封会看穿屋顶 → 加灰泥补面。

## 4. 落位（`unreal/Source/Shanhai/ShanhaiCity.cpp` · `BuildLots` / `AddScannedBuilding` / `DressScannedFacade`）

老街 S 70–175 三个临街地块被整排替换为扫描楼（**共 10 栋**，替换掉 5 个 mint.gg 临街子槽位：65 → 60 栋 mint 临街 + 10 栋扫描；天际线 74 不动；`City buildings: spawned=144/144`，其中 `scanned=10`）。扫描楼正面墙线 `|lat| = Fl + 0.02`（与 mint 楼同线），右侧 `yaw = routeYaw − 90°`、左侧 `+90°`，`ZBottom = 0`，缩放 1.0（真米制）。屋檐前出到 `lat = Fl − 0.33`（高 5.9 m 处，不占人行道）；相邻屋顶留 ≥ 0.2 m 空隙。

| 地块 | 侧 / 索引 | S 范围 | 排布（沿 S） | 保留的招牌 |
|---|---|---|---|---|
| 右 R1（S 82–101，19 m） | RightLots[1] | 82.0–101.0 | **S1** 82.0–87.8 · **S2** 88.5–95.3 · **S3** 96.0–101.0（缝 0.7 m） | SignA 老街面馆 → S1 立面（z 2.96，高 0.74 m）；SignB → S3 立面；竖招 CS_VTea → S1 上游角（BaseZ 2.95） |
| 左 L2（S 70–101，31 m） | LeftLots[2] | 71.2–99.8 | **S2** 71.2–78.0 · **S1** 79.7–85.5 · **S3** 87.2–92.2 · **S1** 93.9–99.7（缝 1.7 m，边距 1.2 m） | SignA → S2 立面；SignB 山海茶铺 → S3 立面；竖招 → S2 上游角 |
| 右 R3（S 145–175，30 m） | RightLots[3] | 147.6–172.4 | **S3** 147.6–152.6 · **S1** 156.2–162.0 · **S2** 165.6–172.4（缝 3.6 m 小巷，边距 2.6 m） | SignA → S3 立面；SignB 麦香烘焙 → S2 立面；竖招 → S3 上游角 |

- **夜景**：`DressScannedFacade` 在每个旧木窗/玻璃门的**真实深度内**（墙面外 2 cm，窗棂后面）按 46–58% 概率放暖光面片（0.86×窗内宽），门玻璃 82% 概率亮（z 1.40–2.20）；檐下一条 0.48 强度暖光带（z WallH−0.28…−0.16）；每地块 1 盏低强度暖光洗墙灯（`AddLampLight` z 4.3，175 / 1500）。木窗棂/门棂在光片前面 → 夜里是「窗棂后的暖光」而非整块亮板。招牌/竖招/路灯/车灯/原 83 盏点光全保留（glow 顶点 16632 → 16620，+4 盏灯并入原 83 不变）。
- 行人/道具/车辆/停车/人行道/招牌挂点未改；扫描楼墙线 = 原 mint 楼墙线，故人行道上的行人/花箱/长椅/配电箱相对位置不变（实拍核对无穿墙/穿门）。

## 5. 许可（Fab Standard License）

- 源素材为 **Quixel Megascans**，Fab 页面标注 **Free · Fab Standard License（Personal + Professional）· Generated with AI: No**（摄影测量扫描，非生成式 AI）。
- 允许用于个人与商业游戏项目（可修改、可再分发为已整合进项目的资产）；**不得将原始素材单独转售/再分发/作为素材包提供**。本仓库只入库**拼装后的衍生 GLB**（游戏内临街楼），原始 6 个 GLB 留在 `artifacts/fab/`（gitignore，不随仓库/包分发），符合该许可的「作为游戏资产使用」范围。
- 使用时保留出处：本文件 + `docs/ASSET_SOURCES.md` §2e/§2f + `docs/FAB_SCANS.md`。


---

## 6. 「别的场景」· 海岸渔村/码头 + 山道茶驿/山神庙（task-28 / scene-scans，2026-12-22 01:10）

> 本文件第 1–5 节为 task-27（山海城老街扫描临街楼，S1–S3，5 个批次 1 源件）的原始记录，未改动；本节追加 task-28 的拼装产物（B1/B2/C1/C2 + 9 件 `P_*`）。全部源件 **Quixel Megascans · Free · Fab Standard License（Personal + Professional）· Generated with AI: No**（摄影测量扫描），下载台账 / SHA-256 见 [`docs/FAB_SCANS.md`](../../../docs/FAB_SCANS.md) 批次 2（lead 维护）；原始 GLB 留在 `artifacts/fab/`（gitignore，不入库），入库的只有拼装后的派生 GLB 与脚本。

### 6.1 产物（`public/models/scanned/`，13 件新增，≈49.6 MB）

| 产物 | 风格 / 用途 | 尺寸 / 总高 (m) | 顶点 / 三角 | GLB | 材质 | 落位 |
|---|---|---|---|---|---|---|
| **B1_FishingCottage** | 渔村灰泥石屋：石脚 + 灰泥墙 + 淡绿旧门 + 厚石框旧窗 + 四坡瓦顶 + 砖烟囱 | 墙体 5.6×5.4；总高 **5.254**（bbox 6.6×6.4，出檐 0.5） | 190,057 / 327,583 | 12.79 MB | `Mat_Scan_PlasterWall / PaintedDoor / FramedWindow / StoneBase / RoofTop / RoofBottom`（6 材质 / 18 张 1024²） | 海岸 S123.0 · lat −17.6 · yaw +95° · Z 3.22 |
| **B2_FishingShed** | 渔村木棚/货栈：雕木墙柱 + 石脚 + 木地板 + 正面左闭右敞 1.5 m + 四坡瓦顶 | 墙体 4.4×3.8；总高 **3.53**（bbox 5.4×4.8） | 159,409 / 264,131 | 10.57 MB | `Mat_Scan_StoneBase / CarvedWood / RoofBottom / RoofTop`（4 / 12 张） | 海岸 S135.2 · lat −15.0 · yaw +85° · Z 3.07 |
| **C1_MountainTeaShed** | 山道茶棚：石台基 0.38 + 雕木地板 + 三面雕木墙 + 正面 2.45 m 敞口（角柱 + 深雕门垛）+ 四坡瓦顶 | 墙体 4.6×3.8；总高 **3.822**（bbox 5.7×4.9，出檐 0.55） | 129,117 / 213,595 | 8.95 MB | `Mat_Scan_StoneBase / CarvedWood / RoofBottom / RoofTop`（4 / 12 张） | 山路 S130.5 · lat +13.4 · yaw −94° · Z 2.34 |
| **C2_MountainShrine** | 山神小龛：石基 0.32 + 雕木龛身 1.0×0.8×1.15 + 小四坡瓦顶 1.72×1.62 | 1.6×1.4 石基；总高 **1.821** | 100,689 / 170,255 | 6.96 MB | `Mat_Scan_StoneBase / CarvedWood / RoofBottom / RoofTop`（4 / 12 张） | 山路 S139.6 · lat +11.6 · yaw −82° · Z 2.24 |

**9 件独立小景 `P_*.glb`**（各 1 材质 / 3 张 1024²；X/Y 居中、底 z=0；每件可在 UE 单独复用）：

| 产物 | 源件（Fab 标题 / 文件） | 尺寸 (m) | 三角 | GLB | 本次摆放 |
|---|---|---|---|---|---|
| `P_Boat.glb` | Wooden Boat / `wooden_boat_vemgdcmbw_high.glb` | 0.988×4.016×0.396 | 28,080 | 1.29 MB | 海岸 S129.3 lat −11.35 yaw 32°（斜拖上草坡，下垫碎石坡道） |
| `P_Barrel.glb` | Wooden Barrel / `wooden_barrel_tmgpcg2fa_high.glb` | 0.695×0.694×0.967 | 17,696 | 1.04 MB | 海岸鱼摊 ×2（1 件缩 0.86）＋茶棚内 ×1 |
| `P_Crate.glb` | Old Wooden Crate / `old_wooden_crate_xchoej3_high.glb` | 0.482×0.259×0.227 | 16,978 | 1.09 MB | 海岸鱼摊 ×3（叠 + 熏鱼台）＋茶棚内 ×2（叠，陶壶置顶） |
| `P_RopeCoil.glb` | Rope Coil / `rope_coil_vcsoddfs_high.glb` | 0.179×0.181×0.236 | 15,030 | 1.46 MB | 海岸鱼摊 ×1＋茶棚内 ×1 |
| `P_SmokedFish.glb` | Smoked Fish / `smoked_fish_weflciqaa_high.glb` | 0.302×0.050×0.039 | 13,312 | 0.93 MB | 海岸鱼摊木箱顶 ×3 |
| `P_StoneLantern.glb` | Japanese Stone Lantern / `japanese_stone_lantern_vkubdbv_high.glb` | 0.577×0.602×1.522 | 17,406 | 1.41 MB | 山路 S128.6 / 132.6 / 137.3（lat 9.9/9.9/10.4）×3 |
| `P_DecoLantern.glb` | Japanese Decorative Lantern（raw）/ `japanese_decorative_lantern_veplchiqx_raw.glb` | 0.295×0.293×0.792 | 20,000（源 1,000,000 → Decimate 0.020） | 1.33 MB | B1 檐下 ×2＋C1 檐下 ×2（代码暖点光） |
| `P_Stove.glb` | Old Stove / `old_stove_ueppbilga_high.glb` | 0.353×0.373×0.832 | 12,530 | 0.88 MB | 茶棚内 ×1（炉火暖点光 42/300） |
| `P_ClayPitcher.glb` | Clay Pitcher（raw）/ `clay_pitcher_tl0vfhxfa_raw.glb` | 0.192×0.192×0.318 | 25,000（源 1,000,000 → Decimate 0.025） | 0.90 MB | 茶棚内 ×2（箱顶 + 地面） |

### 6.2 用到的 Megascans 源件（批次 2 全部 13 件 + 批次 1 复用 3 件 = 16 个 GLB；全部 Free · Fab Standard License · Generated with AI: No）

| # | 源件（Fab 标题） | `artifacts/fab/` 文件 | 在拼装里怎么用 |
|---|---|---|---|
| 1 | Painted Wooden Door | `painted_wooden_door_vmqifgedw_high.glb` | 3 mesh：门框 `000`（1.542×2.23 m，z 0–2.232）+ 左右门扇 `001/002`（各 0.742×2.176 m，源件以 z=0 为中心 → 拼装抬高 +1.0883）；B1 正面左开间，门 1.54×2.30 m 盖住灰泥墙窗洞，借灰泥窗套作门套 |
| 2 | Framed Wooden Window | `framed_wooden_window_vmgjfabdw_high.glb` | B1 正面右开间：1.61×2.536×0.326 m 厚石/木框旧窗，缩 0.86 → 1.39×2.18 m，框凸出墙面 23 cm（`y −0.274…+0.052`） |
| 3 | Modular Building Base Kit | `modular_building_base_kit_wdetbjudw_high.glb` | 实测 4 片 4×4 m 红砖墙板（底部 0.46–0.56 m 石墙脚）；`_000` 切正面石脚薄壳（y≤−0.06、z≤0.46/0.32/0.38）做 B1/B2/C1/C2 石脚/石基；`_001` 0.5 m 砖柱切 1.7 m 做 B1 烟囱 |
| 4 | Modular Wooden Wall Kit | `modular_wooden_wall_kit_wcusdaudw_high.glb` | 实测为**深红雕花木墙/柱**：`_001` 2.25×2.25 m 五格雕板（B2/C1/C2 墙 + 平铺木地板）、`_003` 0.453 m 方柱（角柱/断面柱）、`_002` 0.624 m 深雕门垛（C1 正面两侧，凸 0.42 m） |
| 5 | Modular Shrine Roof Top | `modular_shrine_roof_top_wkkmfaodw_high.glb` | 取 `_001`（2.206×2.206 m 四坡上层瓦顶，z 0…0.842） |
| 6 | Modular Shrine Roof Bottom | `modular_shrine_roof_bottom_wkkmej0dw_high.glb` | 取 `_003`（2.115×2.115 m，z −0.353…+0.841，含檐下木构/椽头）；与 Top `_001` 同位置叠放 = **完整四坡瓦顶**（平面 2.206×2.206、总高 1.194 m）；四栋按 bbox 统一缩放（B1 6.6×6.4×2.30；B2 5.4×4.8×1.08；C1 5.7×4.9×1.15；C2 1.72×1.62×0.52），檐底低于墙顶 0.2–0.4 m 防露缝 |
| 7 | Wooden Boat | `wooden_boat_vemgdcmbw_high.glb` | P_Boat（0.99×4.02×0.40 m 木划艇，长轴局部 Y）；海岸 S129.3 yaw 32° 斜拖上草坡 |
| 8 | Rope Coil | `rope_coil_vcsoddfs_high.glb` | P_RopeCoil（0.18×0.18×0.24 m）；海岸鱼摊 + 茶棚内 |
| 9 | Wooden Barrel | `wooden_barrel_tmgpcg2fa_high.glb` | P_Barrel（0.70×0.69×0.97 m）；海岸 ×2 + 茶棚 ×1 |
| 10 | Old Wooden Crate | `old_wooden_crate_xchoej3_high.glb` | P_Crate（0.48×0.26×0.23 m）；海岸鱼摊 ×3（叠 + 熏鱼台）+ 茶棚 ×2（叠） |
| 11 | Smoked Fish | `smoked_fish_weflciqaa_high.glb` | P_SmokedFish（0.30×0.05×0.04 m）；鱼摊木箱顶 ×3 |
| 12 | Japanese Stone Lantern | `japanese_stone_lantern_vkubdbv_high.glb` | P_StoneLantern（0.58×0.60×1.52 m 苔石灯）；山路 ×3（S128.6/132.6/137.3） |
| 13 | Japanese Decorative Lantern（raw） | `japanese_decorative_lantern_veplchiqx_raw.glb` | P_DecoLantern（0.30×0.29×0.79 m 纸灯笼；raw 1,000,000 tri → Decimate 0.020 = 20,000 tri）；B1/C1 檐下各 ×2 + 暖点光 |
| 14 | Old Stove | `old_stove_ueppbilga_high.glb` | P_Stove（0.35×0.37×0.83 m 旧炉）；茶棚内 + 炉火暖灯 |
| 15 | Clay Pitcher（raw） | `clay_pitcher_tl0vfhxfa_raw.glb` | P_ClayPitcher（0.19×0.19×0.32 m 陶壶；raw 1,000,000 tri → Decimate 0.025 = 25,000 tri）；茶棚 ×2 |
| 16 | Modular Building Wall Kit（批次 1 复用） | `modular_building_wall_kit_vjtadajdw_high.glb` | 灰泥墙套件 `_004` 深框灰泥墙（3.5×3.0 m，自带旧木窗/窗套，窗洞 1.41×1.62 m）→ B1 墙身 ×8（正面 2 + 两侧各 2 + 背 2），窗洞被 Painted Door / Framed Window 叠盖 |

> 共 **16 个源 GLB**：批次 2 **全部 13 件**（#1–#4、#7–#15）+ 批次 1 复用 3 件（#5 Roof Top `_001`、#6 Roof Bottom `_003`、#16 Wall Kit `_004`）。批次 1 的 Old Wooden Door / Old Wooden Window / Roof Tile 本场景未用。

### 6.3 拼装方法（`tools/blender/scanned/`，可复现）

| 文件 | 作用 |
|---|---|
| `probe_coast.py` | 导入批次 2 的 13 个源 GLB，逐 mesh 输出 bbox/原点/顶点/材质/贴图 → `artifacts/scene_scans/probe/probe_coast.json` |
| **`scene_asm.py`** | 公用：`Asm.copy`（`M @ src.matrix_world` 保留 0.01 世界缩放）、`cut_shell`（bmesh `bisect_plane` 切 x/y/z → **只对切平面上的边界环 `holes_fill` 封 n 边形** → 最近 loop UV 拷贝 → 清失效自定义法线）、`add_hip_roof`（Top_001+Bottom_003 四坡顶缩放）、`finish`（join → 应用变换 → bbox 居中 X/Y、底 z=0 → GLB 导出 + report） |
| **`build_coast.py`** | B1_FishingCottage / B2_FishingShed（`blender -b --factory-startup -P tools/blender/scanned/build_coast.py -- [B1] [B2]`）→ `artifacts/scene_scans/raw/*.glb` |
| **`build_mountain.py`** | C1_MountainTeaShed / C2_MountainShrine（`-- [C1] [C2]`）→ `artifacts/scene_scans/raw/*.glb` |
| **`build_props.py`** | 9 件 `P_*`：居中/落地/材质重命名；纸灯笼与陶壶 raw 网格 Decimate → `artifacts/scene_scans/raw/P_*.glb` |
| `downsample_glb.py` | （task-27 复用）4096²/8192² → **1024² JPEG q86** 重打包 → `public/models/scanned/*.glb` |
| `render_building.py` | （task-27 复用）Cycles 预览：front / f34 / b34，840×740，24 spp → `artifacts/scene_scans/previews/` |

拼装要点（实测踩坑）：
1. **Painted Door 三件基准不同**：门框 `000` 底 z=0，两扇 `001/002` 以 z=0 为中心 → 抬高 +1.0883 才与门框对齐；总高 2.23 m（不是 manifest 原始并集 3.32 m）。门宽 1.542 m × 高 2.30 m（z 向 ×1.03）盖住灰泥 `_004` 窗洞（缩放后 1.13×1.49 m @ z 0.58–2.07）并略盖窗套（1.51×1.77 m）。
2. **Base Kit 不是独立石基**：是 4 片带石墙脚的 4×4 m 红砖墙。`cut_shell` 从 `_000` 前面切 9.3 cm 薄壳（y≤−0.06）+ z≤0.46/0.32/0.38 得到石墙脚带；bmesh 切后需**只填切平面边界环**（填全部 boundary 会桥接出大斜片，单色 Workbench 渲染可见），并 `customdata_custom_splitnormals_clear` 去掉失效的自定义法线。
3. **木墙套件**：正面在局部 −Y、墙板 y∈[−0.204,+0.1235]，`x 0..2.25`；旋转 90°/180°/−90° 时按 `±(W/2−0.204)`、`D/2−0.204` 定位（首版正负号写错导致侧墙外移 0.4 m，Blender 预览发现并修正）。墙板平铺（绕 X −90°：局部 +y→+Z）可做木地板/台面。
4. **四坡瓦顶**：`Top_001`（2.206 m）+ `Bottom_003`（2.115 m）同源位置叠放即完整四坡顶（总高 1.194 m，檐底 −0.353）；统一按 bbox 缩放 `sx=foot_w/2.206, sy=foot_d/2.2058`，`eave_z − ROOF_ZMIN*sz` 定位使檐底落在指定高度；檐底低于墙顶 0.2–0.4 m。
5. **预览迭代**：B1 3 轮（① 石脚斜片/法线 → 改成只填切平面环 + 清法线；② 正面石脚左右端与侧带不齐 → 延伸至 ±2.845 与侧带齐平；③ 后石脚带 y 偏移符号错 → 修正）；B2 2 轮（侧/背墙偏移；石脚）；C1/C2 1 轮；每次 `render_building.py` 3 角度逐张看图。最终 `_sheet.jpg` 与 12 张预览在 `artifacts/scene_scans/previews/`。

### 6.4 落位 / 验证（`unreal/Source/Shanhai/ShanhaiTruck.cpp::BuildSceneScans`，`ShanhaiAuto.cpp::villages`）

- **海岸（陆侧左草坡，sea 在右）**：B1 `S=123.0 lat=−17.6 yaw=+95° Z=3.22`（Pad 3.3×3.2）；B2 `S=135.2 lat=−15.0 yaw=+85° Z=3.07`；船 `S=129.3 lat=−11.35 yaw=+32° Z=3.29`（碎石坡道 2.0×0.62）；鱼摊院 `S=133.7 lat=−12.15 Z=3.20`（Pad 1.85×1.2）；檐下 P_DecoLantern ×2（B1 局部 x −2.08/+2.12、y +3.02、z +1.80）；暖点光 3（2×150/780 + 鱼摊 130/720）；垫层 4。
- **山路（右侧草地）**：C1 `S=130.5 lat=+13.4 yaw=−94° Z=2.34`；C2 `S=139.6 lat=+11.6 yaw=−82° Z=2.24`；P_StoneLantern `S128.6 lat 9.9`、`S132.6 lat 9.9`、`S137.3 lat 10.4`（各垫 0.30×0.30 小垫层）；棚内（局部坐标，地板顶 +0.365）：P_Stove (−0.82,+0.50)、P_Barrel (−0.90,+1.28)、P_Crate ×2 (0.92,+1.22) 叠放 0.226、P_ClayPitcher (0.92,+1.22) 置顶 + (0.38,+1.50) 地面、P_RopeCoil (0.48,+0.52)；檐下 P_DecoLantern ×2（局部 x ±1.52、y +2.15、z +1.62）；暖点光 4（2×170/820、棚内 120/700、炉火 42/300）；`ScatterTruckTrees` 增加 `S 124–142.5 / lat 6.5–27`（仅非 coast/highway）清树清草。
- **基座**：`SiteTop(S,Lat,HalfS,HalfLat)` 在占地范围 3×3 采样取最高地形，基座 = 最高 −0.18 m（C2 −0.10 m），下垫 1.8 m 厚碎石 `AddBox`（`M_VertexPaint`，深褐 0.36/0.33/0.27）；不悬空、不埋一半。
- **验证（`artifacts/ue/ss-*.log`）**：`villages` 54 s（6 张 `ue-sc-00…05`；mountain `spawned=14/14 lights=4 pads=5`、coast `spawned=14/14 lights=3 pads=4`）；`coast` 75 s / 6 张（`reward=2804` 不变）；`shots` 54 s / 8 张（`2588` 不变）；`city` 69 s / 11 张（`3236`；`City buildings 144/144`、`City scanned buildings 10/10`）；`lines` 65 s / 9 张（`4224` / `4314`）；全部 0 Fatal/Assertion/Ensure/Save failed，原档 `72ABABD9…` 还原。`ss-bench.csv` 6/6 达门槛（highway High 83.27/80.82、city High 99.16/99.58 fps；1% low 51.19/54.38、45.06/45.05；p99 14.45/15.48、17.01/17.24 ms）。
- **截图**：`docs/screenshots` 99 → 103：`100-coast-fishing-village.png`（ue-sc-03）、`101-coast-boat-dock.png`（ue-sc-04）、`102-mountain-tea-shed.png`（ue-sc-00）、`103-mountain-stone-lantern.png`（ue-sc-02）；重拍 01–08（shots）、37–42（coast）。

### 6.5 许可（Fab Standard License）

- 13 件源素材均为 **Quixel Megascans**，Fab 页面标注 **Free · Fab Standard License（Personal + Professional）· Generated with AI: No**；可用于个人/商业游戏项目（可修改、可随项目再分发为已整合资产），**不得单独转售/再分发源素材**。本仓库只入库**拼装后的派生 GLB**（`public/models/scanned/B1/B2/C1/C2/P_*`），原始 13 个 GLB 留在 `artifacts/fab/`（gitignore，不随仓库/包分发），符合该许可「作为游戏资产使用」范围。
- 使用时保留出处：本文件 + [`docs/ASSET_SOURCES.md`](../../../docs/ASSET_SOURCES.md) §2g + [`docs/FAB_SCANS.md`](../../../docs/FAB_SCANS.md) + README 新章。

## S4_MarketHouse（山海茶铺 · 2026-12-22 反馈优化轮）

- **成品**：`public/models/scanned/S4_MarketHouse.glb` — 单 mesh，7.35×8.26×7.30 m，210,572 tris / 168,182 顶点，13 材质 / 37 贴图（≤1024²，部分 512²），13,153,976 B；正面 glTF +Y、底 z=0、原点同 S2（墙体中心/前缘），预览 `previews/S4_MarketHouse_{front,f34,stall}.png`。
- **来源（全部为本项目已下载的 Free · Fab Standard License 扫描件/既有拼装件）**：
  - `artifacts/fab/modular_wooden_wall_kit_wcusdaudw_high.glb`（Modular Wooden Wall Kit，Quixel Megascans）— 主墙/窗/木构
  - `artifacts/fab/modular_shrine_roof_bottom_wkkmej0dw_high.glb`（Modular Shrine Roof Bottom，Quixel Megascans）— 瓦屋面/檐下木构
  - `artifacts/fab_m4/historic_bazaar_basket_wicker_old_24_high.glb`（Historic Bazaar Basket Wicker Old 24，Quixel Megascans）— 茶摊藤篮
  - `artifacts/fab_m4/historic_bazaar_sack_hemp_old_high.glb`（Historic Bazaar Sack Hemp Old，Quixel Megascans）— 麻袋
  - `artifacts/fab_m4/historic_bazaar_kettle_clay_old_high.glb`（Historic Bazaar Kettle Clay Old，Quixel Megascans）— 陶壶/茶具
  - 既有 `P_Crate / P_DecoLantern / P_Stove / P_ClayPitcher`（`public/models/scanned/`，源自 `artifacts/fab/` 的 old_wooden_crate / japanese_decorative_lantern / old_stove / clay_pitcher）
  - 招牌“山海茶铺 / 盖碗 / 茶座”与装饰贴图：`tools/blender/scanned/build_s4_market.py`（Pillow + 项目字体栅格化，`S4_tea.png` 1024×512，项目原创）。
- **拼装/重建**：`tools/blender/scanned/build_s4_market.py`（`downsample_glb.py` 先降采样到 1024/512，Blender 4.5 后台合并、去重、材质合并、导出单 GLB；`artifacts/scanned/s4/` 为本机中间文件，不入库）。UE 导入 key：`scan/S4_MarketHouse`。
- **用途/限制**：作为三城老街的临街茶铺/市集节点（`ShanhaiWorldGen.cpp::BuildCityDepth`，每侧每区≤2 座，避让地标/停靠点/路口/河带）；原始 GLB 不得单独转售/再分发；商业发行前复核 Fab Standard License 与扫描素材使用条款。
