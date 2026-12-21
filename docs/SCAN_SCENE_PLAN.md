# 扫描件选材 & 拼装规划（lead · 2026-12-21 23:35）

> 用户分工：**lead 负责选素材与规划怎么拼接**；agent 负责 Blender 拼装、UE 落位、重拍与提交。素材全为 **Quixel Megascans 免费扫描件**（Fab Standard License，`Generated with AI: No`），台账见 [`FAB_SCANS.md`](FAB_SCANS.md)（19 个 GLB，约 1.0 GB，`artifacts/fab/` + `previews/`）。目标：把「扫描件」从下载推进到**多个场景的真实可玩画面**——老城（进行中）、海岸渔村、山道茶驿；夜市摊为可选。
> 用户原话：「趁着 agent 再干，你再找点别的，下载下来，下好了就吩咐 agent 去渲染别的场景；你就负责选择素材和规划怎么拼接」。

## 0. 统一规格（所有拼装件）
- **米制**：Megascans GLB 原始单位 cm → 缩放 1/100（`artifacts/fab/manifest*.json` 的 `bbox_m` 已是米）。每件导入 Blender 后先量实际 bbox/原点再排布，别凭名义尺寸硬拼。
- **朝向**：正面（门/窗/铺面）朝局部 **+Y**（与现有 bld/车/人一致）；底 **z=0**、X 居中、不悬空；落位时右/左侧按现有规则（右 yaw −90° / 左 +90°）。
- **贴图**：源 2048²/4K → 拼装成品统一降采样 **1024²**（近景可保留 2048² 单材质，但每栋 GLB 建议 ≤45 MB、材质数 ≤5）；不新画大面积贴图；缺的底板/墙芯用扫描墙/木墙件，实在需要补缝可用中性灰泥/木色材质且面积尽量小。
- **几何**：每栋约 15k–45k tris；至少墙/门窗/屋顶三大件是真扫描网格；屋顶 Top+Bottom 要作为一组拼接；出檐 0.35–0.6 m；墙与屋顶接缝不能露天空隙（必要时加檐下封板/山墙三角，用扫描屋面板或木墙件）。
- **命名/导出**：`public/models/scanned/<Name>.glb`（源脚本 `tools/blender/scanned/`）；材质命名 `Mat_Scan_Wall/Wood/Door/Window/Roof…`；`SOURCES.md` 记每个用到的 Fab 源件（标题+链接+用途）。
- **投影/夜景**：近景楼/棚投影开；灯笼/窗内暖光用代码点光（`PointLight` 或现成暖光）、别让扫描件在夜里成黑块；石灯笼可加 1 个暖点光。
- **验证**：各场景原脚本（`city`/`citytour`/`lines`/`veh`；`coast`；`highway`/山路脚本）重拍，0 Fatal/Assertion，结算金额不变；`docs/screenshots` 新增图沿用编号；bench 6/6。

## A. 山海城老街 · 扫描临街楼（task-27，`scan-facades` 进行中；批次 1 素材）
- **源件**：Modular Building Wall Kit（灰泥墙+旧木窗 5 件套）、Old Wooden Door（1.41×2.33）、Old Wooden Window（1.28×2.03）、Modular Shrine Roof Top+Bottom（各 2.377×2.334；叠合完整瓦屋顶）、Roof Tile（0.22×0.062×0.152）。
- **S1 灰泥旧窗排屋**（2 层 ~6.0w×6.4h×6.0d）：一层墙 kit + Old Wooden Door（可嵌在旧窗墙位/拆墙片开门）+ 旧木窗；二层墙 kit 排 2–3 樘 Old Wooden Window；顶 Shrine Roof（Top+Bottom，放大到出檐）或 Roof Tile 铺坡屋面。
- **S2 老街铺面**（2 层 ~7.2w×6.6h×5.8d）：一层双开木门 + 大窗/门板 + 灰泥墙；二层 3 樘旧木窗；瓦屋面（檐口可加 Roof Tile 叠边）。
- **S3 三层窄楼**（~5.2w×9.2h×5.8d）：三层旧木窗列阵 + 瓦屋顶。
- **落位**：替换老街（S≈130–210 两侧）等 6–10 个临街槽位；总临街楼数=65−被替换数+扫描楼数，不重叠、不占人行道；被替换的招牌迁到新楼或避开带招牌槽位；其余 mint 楼/天际线/车/人/道具不动。

## B. 海岸渔村 / 码头（下一棒 `scene-scans`；批次 2 素材）
**素材**：`painted_wooden_door`（淡绿掉漆玻璃双开门+框，1.54×3.32×0.17，3 mesh）、`framed_wooden_window`（厚框旧木窗 1.61×2.54×0.33）、`modular_building_base_kit`（4 mesh，整组 4.00×4.00×0.355 → 先量，可能是墙基/墙裙/石脚条）、`modular_building_wall_kit`（灰泥墙+旧窗，已导入）+ `modular_shrine_roof_top/bottom`（瓦屋顶）+ `roof_tile`；小件：`wooden_boat`（0.99×0.40×4.02 木划艇）、`rope_coil`（Ø0.18）、`wooden_barrel`（0.70×0.97×0.69）、`old_wooden_crate`（0.48×0.23×0.26）、`smoked_fish`（0.30×0.04×0.05）。
**拼装 2 栋 + 码头小景**：
1. **B1「渔村灰泥石屋」**（1–2 层，~5.6w×5.6h×5.4d）：Base Kit 做石/灰墙脚（0–1.0 m）+ 灰泥墙 kit 墙身；正面 Painted Wooden Door（整樘高 3.32 m 偏大 → 可缩 ~0.80–0.85 或裁出门框高度，形成 2.6–2.8 m 门）+ Framed Wooden Window ×1–2（缩 0.75–0.9）；屋顶 Shrine 瓦顶（出檐 0.45 m，缩放到 ~6.6 m 宽）。配色亮点：淡绿旧门 + 灰泥 + 深瓦，海风旧屋气质。可加 1 个小招牌/鱼灯（代码）。
2. **B2「渔村木棚/货栈」**（单层，~4.4w×3.4h×3.8d）：Modular Wooden Wall Kit 做木墙/柱（先量 5 mesh 尺寸，选竖板/横板做墙、柱做角柱）+ Shrine 瓦顶（或半边檐）；门口放木桶×1、旧木箱×2、绳圈×1、熏鱼×2–3（箱上/晾鱼架）。
3. **码头小景**：`wooden_boat` 斜拖上滩（靠岸、船头朝水/斜 25–35°）、木桶×1–2、旧木箱×2、绳圈、熏鱼摊（旧木箱+熏鱼 3–4 条）+ 可选木桩/绳（若现有码头已有木桩则复用）。
**落位**：读 `unreal/Source/Shanhai/ShanhaiGameMode.cpp`（或海岸场景所在文件，grep `coast`/`Coast`/`SH-C1`/`山海海岸`）找海岸路线/停靠点/apron/码头位置；在现有海岸场景的平缓路肩、观景台或渔村空地上新增（不占车道/不挡路线/不悬空——必要时用代码加浅色石/土垫层或用 Base Kit 做台基）。至少 **2 栋 + 1 组码头小景**；夜间/白天都可见。
**验证**：`-ShanhaiScript=coast`（6 张 `ue-co-*`）重拍 + 新增展示图（如 `100-coast-fishing-village.png`、`101-coast-boat-dock.png`）；结算保持（coast 原 settle `reward=2484 base=1900 clean=400 garage=184 drivers=780` 视脚本版本而定，以日志现状为准，应不变）；另跑 `city`/`citytour` 回归确保共享改动无影响；bench 6/6。

## C. 山道茶驿 / 山神庙（下一棒 `scene-scans`；批次 2 素材）
**素材**：`modular_wooden_wall_kit`（5 mesh，2.25×2.25×0.75 木墙套件）、`modular_shrine_roof_top/bottom`、`roof_tile`、`modular_building_base_kit`（石基/台基）；小件：`japanese_stone_lantern`（0.58×1.52×0.60 苔石灯笼）、`japanese_decorative_lantern`（0.30×0.79×0.29，raw → 降采样）、`old_stove`（0.35×0.83×0.37 旧炉）、`clay_pitcher`（0.19×0.32×0.19，raw → 降采样）、`wooden_barrel`、`old_wooden_crate`。
**拼装**：
1. **C1「山道茶棚」**（单层亭式，~4.6w×3.3h×3.8d）：木墙 kit 做三面木墙/立柱、正面开敞（留 2.2–2.6 m 敞口，内可见炉+桶）；Shrine 瓦顶（出檐 0.5 m）；檐下挂 1–2 只 decorative lantern（代码点光暖色）；棚内/门口 Old Stove + Clay Pitcher + Wooden Barrel + Old Wooden Crate（茶箱）；可加木招牌（复用现有招牌图集/代码牌）。
2. **C2「山神小龛 + 石灯」**：茶棚旁 2–3 m 处 1 座小神龛（木墙 kit 两片围合 + Shrine 屋顶缩 ~0.6–0.7，置石基上）或简化只用石灯笼×2 分列路侧 + 小瓦顶石龛；石灯笼加暖点光。山道旁用 Base Kit/石垫层压平，避免坡地悬空。
**落位**：读山路场景（`ShanhaiGameMode.cpp` 山路 / `SH-M1` / `StartMode` 附近）找现有休息点/观景台/山路路肩宽阔处；茶棚+石灯在路肩外侧平地，不进车道。至少 **1 座茶棚 + 1 组石灯/神龛**。高海拔/雾天注意材质亮度。
**验证**：山路脚本（`highway` 是高速；山路可能 `shots`/`garage` 或 `cruise` —— 先 grep 脚本名与 `StartMode`）重拍 + 新增展示图（如 `102-mountain-tea-shed.png`、`103-mountain-stone-lantern.png`）；结算不变；`city`/`coast` 回归；bench 6/6。

## D. 夜市摊（可选、时间允许再做；或并入 B/C 小件）
- 在滨江生鲜/广场夜市时段（或海岸渔村夜）用代码挂 `japanese_decorative_lantern` 串灯 + 木桶/木箱/熏鱼/陶壶/旧炉摆摊；现有摊棚可复用。预算紧则只做 B 或 C 中最出效果的一处 + 另一处小景（石灯/木船）。

## E. 任务顺序与交付
1. **task-27（scan-facades，进行中）**：山海城扫描临街楼 → 重拍 `city/lines/citytour/veh` → bench → README/ROADMAP/`public/models/scanned/SOURCES.md` → commit/push。
2. **task-28（scene-scans，新 agent）**：复用/扩展 `tools/blender/scanned/` 拼装 B1/B2 + C1/C2（或至少一处完整 + 另一处小景），UE 落位海岸 + 山路场景，重拍 `coast` + 山路脚本 + 回归，bench，文档，commit/push。新素材导入可在 `import_assets.py` 加 `("scan","scanned")`（若 task-27 已加则复用）；材料台账 `docs/ASSET_SOURCES.md` §2f/`public/models/scanned/SOURCES.md`。
3. **lead**：维护 `FAB_SCANS.md`/本计划、r26 重打包 + 新包实跑、release 文档同步、最终验收。
