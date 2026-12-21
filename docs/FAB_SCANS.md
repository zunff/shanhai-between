# Fab / Quixel Megascans 免费扫描件 — 下载台账（2026-12-21 22:31–22:41）

> 用户 22:00 后指示：用 Edge 里已登录的 Fab（Epic Games）账号下载**免费**扫描件，不买付费包。
> 下载方式：真实登录 Edge 窗口 → 素材页 **Download** → 弹窗选 `converted files → glb → High quality` → 文件落 `%USERPROFILE%\Downloads` → 复制到 `artifacts/fab/`（gitignore，~90.5 MB）+ `manifest.json`（SHA-256/结构实测）。**尚未接入游戏**（本文件只登记已下载件）。
> 所有下列素材均为 **Quixel Megascans**，页面标注 **Free / Fab Standard License（Personal + Professional）/ Allows usage with AI: Yes / Generated with AI: No**（即摄影测量扫描，非生成式 AI）；可用作游戏资产，**不得将原始素材单独转售/再分发**；接入时在 `docs/ASSET_SOURCES.md` §2e 与本表保留来源。

## 已下载（3 个 GLB，共 90.5 MB）

| # | 素材（Fab 标题） | Fab 链接 | GLB High 文件（`artifacts/fab/`） | 字节 / SHA-256 | 实测结构（GLB 原始单位为 cm） | 规划用途 |
|---|---|---|---|---|---|---|
| 1 | **Modular Building Wall Kit** | https://www.fab.com/listings/88e47d34-b536-4149-81cc-39820764e630 | `modular_building_wall_kit_vjtadajdw_high.glb` | 36,679,116 B / `2e0fc6ea37c7e2694d6db584b0ad02c63511e58cb5856915c2ce8d2af3e28be3` | 5 mesh / 1 材质 / 3 贴图（JPG+PNG）；13 节点（原 Sketchfab/FBX 转换 `fab-model-conversion`）；5 件套：2 面带旧木窗的灰泥墙 + 3 块墙柱，整组排列 bbox 4.00 × 3.01 × 1.00 m | 扫描立面母件：临街店面/民居墙身 + 真窗 |
| 2 | **Roof Tile** | https://www.fab.com/listings/d2d20427-ce69-4e41-bc55-55fcb9fe11fe | `roof_tile_tmsmfdviw_high.glb` | 21,891,816 B / `8494529b4b8b82fbfe935c36b870af168e56ef9b9ba37517688e314c92a22c09` | 1 mesh / 1 材质 / 3 贴图；bbox 0.220 × 0.062 × 0.152 m（红陶筒瓦/板瓦单件，实测 22×6.2×15.2 cm） | 扫描屋瓦：替换/混铺现有程序化瓦面，或作近景屋面瓦片 |
| 3 | **Old Wooden Door** | https://www.fab.com/listings/80e384cb-a50a-4721-8304-71903945ff69 | `old_wooden_door_wbdjciudw_high.glb` | 34,919,224 B / `5c731706b9b9bcf41b744248e7e7e849af9fca64a220120c6dadd25faf954efc` | 1 mesh / 1 材质 / 3 贴图；bbox 1.406 × 2.331 × 0.092 m（做旧木格玻璃双开门，实测 140.6×233.1×9.2 cm） | 扫描门：老街店铺/民居门洞、运河宅门 |

> `manifest.json` 同目录：含每件 SHA-256、节点数、mesh/材质/贴图数量、node 名、bbox。GLB 为 Fab 官方 `fab-model-conversion` 的 High 档（FBX→GLB，内嵌 3 张贴图：basecolor/normal/其余 ORM 类），单位 cm，直接进 Blender 后按 1/100 缩放并核贴图即可；进入 UE 走现有 `bld` 式导入管线（新增组，如 `("fab","fab_scans")`）。

## 已在库中（用户此前保存，未下载）
- `Industrial Miscellaneous Plank Bar Wood Weathered 04`（Quixel Megascans，库内 1 件；Downloads 未取）。

## 下一步（接入计划，待做）
1. 再下 3–6 个免费件（同一 Edge 登录窗口）：`Old Wooden Window`（a093a890-4f09-4575-adde-e316f16d7bb5）、`Modular Shrine Roof Top/Bottom`（a8e5e86e-e87d-42f7-9ea4-66c22d1250be / 81ee97bf-979a-447d-8fd4-ea76a6ae9dff）、`Modular Building Base Kit`（e010baca-d79c-4615-9470-b025da2bbfaf）、`Chinese Fan Palm`（baaece72-6e2b-4fef-a8b9-de5c0f244a43）、`Chinese Evergreen`（9f66bde9-a48b-4fd7-9b82-d9c258ef9631）、`Scan Door Brick Wall Building-Freepoly.org`（d1887e6d-e86b-4c78-98d4-38a285e0165a，免费档）。
2. Blender 拼装「**扫描件临街民居**」2–3 款（墙 kit + 门 + 窗 + 屋顶瓦/檐口），统一到米制、减面、贴图 2048→1024 控性能。
3. UE 导入新组 → 山海城选 6–10 栋临街楼（或运河老街保留段）换成真扫描立面；夜景窗光/招牌按新窗位重排；`city`/`lines`/`citytour` 重拍对比。
4. 复测 bench（干净机）并记录；更新 README/ROADMAP/ASSET_SOURCES。

## 说明 / 未做
- Fab 网页下载需登录会话（无匿名公开下载 API；登录后是弹窗点选格式直接下到浏览器下载目录）。本次用真实 Edge 登录窗口逐个点下；脚本/接口仅用于公开搜索与元数据核验（`/i/listings/search`）。
- KHS / KCISA（韩国宫阙、园林扫描，CC-BY，部分免费但 1–14 GB）与 `Asian Canal Environment`（免费）**未下载**；Fab 上整栋江南/中国古镇包均付费，**不买**。
- 扫描件接入属于下一棒；当前游戏内仍是 21 车辆 + 24 建筑 + 23 行人 + 6 Poly Haven 道具（见 README）。
