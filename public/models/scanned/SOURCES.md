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
