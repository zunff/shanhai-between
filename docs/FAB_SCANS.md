# Fab / Quixel Megascans 免费扫描件 — 下载台账（2026-12-21 22:31–23:04）

> 用户 22:00 后指示：用 Edge 里已登录的 Fab（Epic Games）账号下载**免费**扫描件，不买付费包（「用免费的就行，不用付费的」）。
> 下载方式：真实登录 Edge 窗口 → 素材页 **Download** → 弹窗选 `converted files → glb → High quality`（原生无 glb 的素材才用 gltf/fbx）→ 文件落 `%USERPROFILE%\Downloads` → 复制到 `artifacts/fab/`（gitignore，**208.1 MiB**）+ `manifest.json`（SHA-256/结构实测）。**尚未接入游戏**（本文件只登记已下载件）。
> 所有下列素材均为 **Quixel Megascans**，页面标注 **Free / Fab Standard License（Personal + Professional）/ Allows usage with AI: Yes / Generated with AI: No**（摄影测量扫描，非生成式 AI）；可作游戏资产使用，**不得将原始素材单独转售/再分发**；接入时在 `docs/ASSET_SOURCES.md` §2e 与本表保留来源。公开搜索接口 `GET /i/listings/search?seller=Quixel+Megascans&q=…` 仅用于筛候选；下载无匿名 API，需登录窗口点 Download。

## 已下载（6 个 GLB High，共 208.05 MiB / 218,158,420 B）

| # | 素材（Fab 标题） | Fab 链接 | 文件（`artifacts/fab/`） | 字节 / SHA-256 | 实测结构（米；GLB 原单位 cm） | 规划用途 |
|---|---|---|---|---|---|---|
| 1 | **Modular Building Wall Kit** | https://www.fab.com/listings/88e47d34-b536-4149-81cc-39820764e630 | `modular_building_wall_kit_vjtadajdw_high.glb` | 36,679,116 B / `2e0fc6ea37c7e2694d6db584b0ad02c63511e58cb5856915c2ce8d2af3e28be3` | 5 mesh / 1 材质 / 3 贴图；5 件套：2 面带旧木窗的灰泥墙 + 3 块墙柱；整组 4.00 × 3.008 × 1.00 m | 扫描立面母件：临街店面/民居墙身 + 真窗 |
| 2 | **Roof Tile** | https://www.fab.com/listings/d2d20427-ce69-4e41-bc55-55fcb9fe11fe | `roof_tile_tmsmfdviw_high.glb` | 21,891,816 B / `8494529b4b8b82fbfe935c36b870af168e56ef9b9ba37517688e314c92a22c09` | 1 mesh / 1 材质 / 3 贴图；0.220 × 0.062 × 0.152 m（红陶筒瓦/板瓦单件） | 扫描屋瓦：替换/混铺程序化瓦面、近景屋面 |
| 3 | **Old Wooden Door** | https://www.fab.com/listings/80e384cb-a50a-4721-8304-71903945ff69 | `old_wooden_door_wbdjciudw_high.glb` | 34,919,224 B / `5c731706b9b9bcf41b744248e7e7e849af9fca64a220120c6dadd25faf954efc` | 1 mesh / 1 材质 / 3 贴图；1.406 × 2.331 × 0.092 m（做旧木格玻璃双开门） | 扫描门：老街店铺/民居门洞、运河宅门 |
| 4 | **Old Wooden Window** | https://www.fab.com/listings/a093a890-4f09-4575-adde-e316f16d7bb5 | `old_wooden_window_vmfwcabdw_high.glb` | 41,401,212 B / `774d4af8c132b9c9879f0ec34fd542ad378292da39842e9c8de9f327ec3e3b7e` | 1 mesh / 1 材质 / 3 贴图；1.275 × 2.032 × 0.104 m（旧木窗，12 格） | 扫描窗：替换/叠加立面窗、老屋临街窗 |
| 5 | **Modular Shrine Roof Top** | https://www.fab.com/listings/a8e5e86e-e87d-42f7-9ea4-66c22d1250be | `modular_shrine_roof_top_wkkmfaodw_high.glb` | 39,247,340 B / `d4f2e8c2c59e6371fe62fa3a93f3f807bdd427da1781db236025289213fabb0f` | 4 mesh / 1 材质 / 3 贴图；2.377 × 0.844 × 2.334 m（传统瓦屋面+屋脊，带瓦当/滴水细节） | **扫描坡屋顶母件**：替换老街/运河屋顶、做临街檐口 |
| 6 | **Modular Shrine Roof Bottom** | https://www.fab.com/listings/81ee97bf-979a-447d-8fd4-ea76a6ae9dff | `modular_shrine_roof_bottom_wkkmej0dw_high.glb` | 44,019,712 B / `ff74641c46dc5804753690ff238fe81f8bf831f075e10a7ed2a8e43dcfa948f9` | 5 mesh / 1 材质 / 3 贴图；2.377 × 1.194 × 2.334 m（下层瓦面+檐口） | 与 Top 组合成完整扫描屋顶（檐口/檐下木构） |

> `manifest.json` 同目录：每件 SHA-256、字节、节点数、mesh/材质/贴图数量、bbox。GLB 为 Fab 官方 `fab-model-conversion`（FBX→GLB，内嵌 3 张贴图：basecolor/normal/其余 ORM 类）；单位 cm，进 Blender 后按 1/100 缩放并核贴图，进 UE 走现有 `bld` 式导入管线（新增组，如 `("fab","fab_scans")`）。

## 已在库中（用户此前保存，未下载）
- `Industrial Miscellaneous Plank Bar Wood Weathered 04`（Quixel Megascans，库内 1 件；Downloads 未取）。

## 下一步（接入计划，待做）
1. 可选再下（同一 Edge 登录窗口）：`Modular Building Base Kit`（e010baca-d79c-4615-9470-b025da2bbfaf）、`Chinese Fan Palm`（baaece72-6e2b-4fef-a8b9-de5c0f244a43，仅 fbx/gltf 无 glb）、`Chinese Evergreen`（9f66bde9-a48b-4fd7-9b82-d9c258ef9631）、`Scan Door Brick Wall Building-Freepoly.org`（d1887e6d-e86b-4c78-98d4-38a285e0165a，免费档）。
2. Blender 拼装「**扫描件临街民居**」2–3 款：墙 kit（灰泥墙+真窗）+ 旧木窗/门 + 瓦屋面 Top+Bottom（+ 可选 Roof Tile 混铺）；统一米制、减面、贴图 2048→1024 控性能。
3. UE 导入新组 → 山海城选 6–10 栋临街楼（或运河老街保留段）换成真扫描立面；夜景窗光/招牌按新窗位重排；`city`/`lines`/`citytour` 重拍对比。
4. 复测 bench（干净机）并记录；更新 README/ROADMAP/ASSET_SOURCES。

## 说明 / 未做
- Fab 网页下载需登录会话（无匿名公开下载 API；登录后弹窗点选格式直接下到浏览器下载目录）。本次用真实 Edge 登录窗口逐个点下；脚本/接口仅用于公开搜索与元数据核验。
- KHS / KCISA（韩国宫阙、园林扫描，CC-BY，部分免费但 1–14 GB）与 `Asian Canal Environment`（免费）**未下载**；Fab 上整栋江南/中国古镇包均付费，**不买**。
- 扫描件接入属于下一棒；当前游戏内仍是 21 车辆 + 24 建筑 + 23 行人 + 6 Poly Haven 道具（见 README）。
