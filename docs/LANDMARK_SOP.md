# 地标复刻 SOP（强制流程 · 用户 2026-12-22 指定）

> 适用范围：M4 多城市所有地标（`public/models/landmarks/<city>/<slug>.glb`）：重庆 6、西安 5(+唐街)、成都 8。
> 总则：**先联网找参考图 → 选择扫描件 → 规划如何拼接 → 拼接 → 验收（不通过重做）→ 参考图 vs 复刻对比图 → 进 README**。素材以 Megascans 扫描件 / CC0 / 现有套件拼装为主；**禁止纯代码盒楼/色块充地标**。本 SOP 同步登记在项目规则 [`AGENTS.md`](../AGENTS.md) §1。

## 目录与文件命名（每个地标一套，缺一不算完成）
```
docs/landmark_refs/<city>/<slug>_ref.jpg          参考图（≥1–2 张；hero ≥3：全景/近景/夜景 → _ref_1.jpg/_ref_2.jpg/_ref_night.jpg）
docs/landmark_refs/<city>/<slug>_plan.md         选材 + 拼装规划（模板见下）
docs/landmark_refs/<city>/<slug>_review.md       验收记录（逐项 PASS/FAIL + 证据；FAIL 重做直到 PASS）
docs/landmark_refs/<city>/<slug>_compare.png     参考图 vs 复刻图 并排对比图（左参考 / 右复刻）
docs/landmark_refs/<city>/SOURCES.md             参考图来源清单（URL/作者/许可/用途）+ 素材来源
public/models/landmarks/<city>/<slug>.glb        成品（米制、底 z=0、正面 +Y、贴图 ≤1024²、单件 ≤80 MB）
public/models/landmarks/<city>/previews/<slug>_front.png / _f34.png / _night.png / _ref.png...
public/models/landmarks/<city>/manifest.json     每件 file/title/bbox_m/tris/bytes/sources[]
public/models/landmarks/<city>/SOURCES.md        扫描件/CC0 模型来源与许可 + 拼装说明 + 哪些结构程序化
tools/blender/landmarks/<city>_*.py              Blender 拼装 / 预览 / 对比图脚本
```
`<city>` = `chongqing` / `xian` / `chengdu`；`<slug>` 如 `cq_hongyadong`、`xa_citywall`、`cd_kuanzhai`。

## 第 1 步 · 先联网找参考图（没有参考图不得开始拼装）
- 来源优先：**Wikimedia Commons**（可公开引用；API：`https://commons.wikimedia.org/w/api.php?action=query&generator=search&gsrsearch=<名称>&gsrnamespace=6&prop=imageinfo&iiprop=url|extmetadata&format=json`；或 `mcp__tavily__tavily_search` / `mcp__tavily__tavily_extract({include_images:true})` 找图）。每张记录：页面 URL、原图 URL、作者、许可（CC BY-SA/CC0/公有领域等）、拍摄地/年代。
- 数量：普通地标 ≥1–2 张（能看清整体轮廓 + 一个标志细节最好）；**hero 地标 ≥3 张（全景 1 张、近景/细节 1 张、夜景 1 张）**。
- 下载：`curl.exe -L -m 60 -A "Mozilla/5.0 ... Chrome/131.0 Safari/537.36" -o <file> "<image url>"`；检查是否下载成功（文件 >20 KB 且 `read_image` 能看到内容）；存为 `docs/landmark_refs/<city>/<slug>_ref*.jpg|png`。
- 在 `SOURCES.md` 写明用户口径：*真实城市名+真实地标；项目暂不售卖、仅作原型，商业发行前复核图像/建筑版权*。
- **验收点 R1**：参考图文件存在、可看清、来源已登记；hero 有夜景/细节。否则不算开始。

## 第 2 步 · 选择扫描件
- 从以下池子列清单（每件写：素材名/文件/来源/负责哪块）：
  * `artifacts/fab/`（19 个 Megascans 免费扫描件原始 GLB）、`artifacts/fab_m4/`（lead 新下，见 `docs/FAB_SCANS.md` 更新）、`artifacts/m4_pool/`（mint.gg/Poly Haven）；
  * `public/models/scanned/`（S1–S3 灰泥楼、B1/B2、C1/C2、P_* 木船/桶/箱/绳/熏鱼/石灯/纸灯/炉/陶壶）；
  * `public/models/city_assets/`（24 个 mint.gg 写实楼：chinese-restaurant/courtyard/garden-pavilion、asian-shophouse、japanese-wooden-house、kyoto-machiya、modern/glass 塔楼、shopping-mall 等）；
  * `public/models/landmarks/`（其他 agent 已出的地标/可复用件）；`artifacts/m4_pool/mint/`（mint.gg CC0 下载）。
- **整件优先**：若找到高质量 CC0/免费整件模型（塔/城门/兵马俑/熊猫/廊桥），直接收编（转 GLB、降贴图、核尺寸/朝向、补夜景灯）——写明原模型来源与改动。
- **文件缺失**：Fab 需登录的素材→`send_message(agent="lead")` 发 uid/关键词（lead 下）；mint.gg/Poly Haven 可自行 curl。
- **验收点 A1**：≥70% 可见表面来自扫描件/CC0/现有套件；没有“用盒楼/色块糊弄”的主要体量（除道路/桥缆/桁架/幕墙分格/院墙等结构可用程序化+PBR 贴图）。

## 第 3 步 · 规划如何拼接（先写 plan 再动手）
`<slug>_plan.md` 模板：
```md
# <地标名> 复刻规划
- 真实对象：一句话（地点/年代/功能/为什么是地标）
- 参考图：_ref.jpg ...（各自看点）
- 真实尺寸：宽 W m × 深 D m × 高 H m（依据：参考图/公开资料估算）
- 复刻目标 bbox：约 W'×D'×H' m（缩放/简化理由）
- 关键识别特征（≥5 条，验收逐条对）：①…②…③…④…⑤…（如：层数/屋顶形制/色系/招牌/灯光/材质）
- 结构拆分 & 素材映射：
  | 部件 | 用到的扫描件/CC0/套件 | 来源 | 处理（缩放/复制/减面/换贴图） |
  |---|---|---|---|
  | 基座/台地 | … | … | … |
  | 主体/墙体/楼板 | … | … | … |
  | 屋顶/檐口 | Shrine Roof / 瓦片 / arch 套件 | … | … |
  | 门窗/柱/栏杆 | … | … | … |
  | 夜景灯/招牌 | 自发光面片/灯笼/招牌图集 | 程序化（允许） | … |
- 程序化部分声明：仅限 …（道路/桥缆/桁架/幕墙分格/台阶/栏杆/招牌文字 等），均用真实 PBR 贴图
- 朝向/原点/尺度：正面 +Y、底 z=0、X/Y 居中；米制
- 贴图/体积预算：≤1024²、≤80 MB、tris ≤400k
- 夜景设计：哪些位置发光/暖光色温/强度；预览 `_night.png` 要能看出地标
- 风险/替代方案：若某素材找不到→…
```
- **验收点 P1**：plan 已写、真实尺寸有依据、≥5 条识别特征可检验、素材全部可定位、无“整件代码盒楼”计划。否则先改 plan。

## 第 4 步 · 拼接
- 脚本 `tools/blender/landmarks/<city>_<slug>.py`（可复用 `tools/blender/scanned/scene_asm.py`、`render_building.py`、`downsample_glb.py` 思路）；`blender -b --factory-startup -P <script> -- <args>`；先出草模预览→对照参考→改 2–3 轮。
- 输出 GLB（可多 mesh/材质，名字可读 `CQ_Hongyadong_Wall` 等）+ 3 张预览（`_front.png` 正立面、`_f34.png` 45°、`_night.png` 夜景；840×740 或 1000×800，Cycles 12–32 spp 或 EEVEE；夜景要有暖灯/自发光）。
- 贴图 >1024² 的降采样到 1024（hero 可 2048 局部）；减面/合并重复以免爆 tris；重复件（瓦、灯笼、栏杆、柱、俑）用 linked copies 或合并 mesh。
- **验收点 B1**：Blender 可重跑生成；GLB 无缺失贴图/材质（预览正常）；三视角预览存在；正面 +Y、底 z=0、bbox 记录在 manifest。

## 第 5 步 · 验收（不通过就重做）
`<slug>_review.md` 模板（逐项 PASS/FAIL + 证据/说明，**全 PASS 才可交付**）：
```md
# <地标名> 验收记录（第 N 轮）
参考图：…  复刻预览：…
| 维度 | 参考图特征 | 复刻情况 | 结果 |
|---|---|---|---|
| 轮廓剪影 | … | … | PASS/FAIL |
| 屋顶形制/层数 | … | … | PASS/FAIL |
| 比例/体量 | W:D:H ≈ … | … | PASS/FAIL |
| 材质/色彩 | … | … | PASS/FAIL |
| 标志性细节 | ①…②…（≥5 条逐条） | … | PASS/FAIL |
| 夜景灯光/氛围 | … | … | PASS/FAIL（hero 必检） |
| 场景可用性 | 2–3 视角预览、可远观可近看、无穿帮/悬空/缺面 | … | PASS/FAIL |
结论：PASS / FAIL → 若 FAIL：列 3–5 条具体整改项，回到第 2/3/4 步重做，再写新 review。
```
- **硬规则**：任意核心维度 FAIL 就不得写进交付/README；重做 → 再验收（review 里保留轮次记录）；最多迭代到 PASS（时间盒内优先保 hero）。
- 常见 FAIL：轮廓不像（层数/高宽比错）、屋顶形制不对、颜色/材质太新太干净（需污渍/苔/旧木/灰砖）、没有夜景灯、像方盒/像现代楼、比例巨人或玩具、贴图模糊/丢贴图。

## 第 6 步 · 参考图 vs 复刻 对比图 + README
- 用 Pillow 合成 `docs/landmark_refs/<city>/<slug>_compare.png`（建议宽 1600–2000 px，高 ~800–1000 px）：**左 = 参考照片**（可裁切/等比缩放，不拉伸），**右 = 复刻预览**（`_front.png` 或 `_f34.png`，夜景类用 `_night.png`）；顶部/底部加中文标题条：`<地标名> · 参考图（来源：Wikimedia Commons / 作者 / CC BY-SA）  |  复刻（扫描件拼装，Blender 预览）`；若两边比例差异大，标注「复刻为游戏尺度简化」。
- **验收点 C1**：`_compare.png` 可读（两图清晰、标题不截断）、`read_image` 自检过。
- 最终由 lead 把 `_compare.png` + 一句话说明汇总进 `README.md`「**地标复刻：参考图 vs 复刻**」章节（每个地标一行/一格：对比图 + 参考图来源 + 用到扫描件/差异说明）。agent 只需交付 `docs/landmark_refs/<city>/` 全部文件并在简报里给出清单与一句说明。

## 交付清单（每地标，缺一不可）
`<slug>.glb` + `manifest.json`（含 bbox/tris/bytes/sources）+ `SOURCES.md`（资产与参考图）+ `previews/<slug>_{front,f34,night}.png` + `docs/landmark_refs/<city>/<slug>_ref*.jpg` + `<slug>_plan.md` + `<slug>_review.md`（结论 PASS）+ `<slug>_compare.png` + `SOURCES.md` 参考图来源。
提交：`git add public/models/landmarks/<city>/ docs/landmark_refs/<city>/ tools/blender/landmarks/<city>_*.py`（只加自己的）→ commit → push → `send_message(agent="lead")` 简报（清单/预览/bbox/大小/参考图来源/验收结论/对比图路径/下一件）。
