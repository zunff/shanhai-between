# AGENTS.md — 《山海之间》项目规则（所有 agent / lead 必读）

> 最近更新：2026-12-22 01:45 HKT（M4 多城市 + 地标复刻 SOP）。**开工前先读**：`docs/MULTICITY_MASTER_PLAN.md`（当前总目标/架构/阶段）、`docs/ASSET_SHOPPING_LIST.md`（素材需求/拼装规划）、`docs/LANDMARK_SOP.md`（地标复刻 SOP 细则）。

## 0. 当前方向（M4）
- 旧版（山海城/山路/高速/海岸/运河）已归档：`git tag legacy-shanhai-r25`（`95d1ac3`）。当前目标 = **同一无缝 World 的中国连续大地图**：重庆 + 西安 + 成都（每城 XL-A：20–30 km 路网 / 6–8 街区 / 250–400 栋 / 8–10 真实地标 / 25–40 停靠点）+ 2 条压缩城际走廊（15–25 km/条）；玩法：动态运单市场+每日挑战、多停靠点 E 装/卸、探索/到访/mastery/成就、经营深化、每城 3 独有机制；全新存档 v4。**全部做完才停**。
- **素材优先原则（用户反复强调）**：不要总想用代码建模；**能用扫描件/CC0 真实资产拼接就用拼接**。lead 负责选材/采购/拼装规划/拆活；agent 负责拼装/实现/验收。禁止用纯代码盒楼/色块充当建筑、地标（道路、地面、桥缆、桁架、幕墙分格等结构件可程序化，但必须用真实 PBR 贴图与细节）。

## 1. 地标复刻 SOP（强制；用户 2026-12-22 指定）
每个地标（`public/models/landmarks/<city>/<slug>.glb`）必须严格按顺序走完 5 步，**验收不通过就重做**：
1. **先联网找参考图** — ≥1–2 张（hero 地标 ≥3：全景/近景/夜景）；优先 Wikimedia Commons 等可公开引用照片（`mcp__tavily__tavily_search` / `tavily_extract(include_images)` 或 Wikimedia API 搜索；`curl -L -A UA` 下载）。存 `docs/landmark_refs/<city>/<slug>_ref[_1|_2|_night].jpg|png`；在 `docs/landmark_refs/<city>/SOURCES.md` 记每张图的来源 URL/作者/许可/说明。**没有参考图不得开始拼装**。
2. **选择扫描件** — 列出本件要用的扫描件 / CC0 模型 / 现有套件（来源：`artifacts/fab/`、`artifacts/fab_m4/`、`artifacts/m4_pool/`、`public/models/{scanned,city_assets,landmarks,props,vehicles}`）与各自承担的部件；写进 `docs/landmark_refs/<city>/<slug>_plan.md`。
3. **规划如何拼接** — 写清：结构拆分（基座/主体/屋顶/门窗/细节/夜景灯）、真实 vs 复刻尺寸 bbox 对照、关键识别特征清单（≥5 条，验收用）、哪些是程序化结构（只限道路/桥缆/桁架/幕墙分格等）、贴图 ≤1024²、单件 ≤80 MB、米制、底 z=0、正面 +Y。**先规划后动手**。
4. **拼接** — Blender 脚本 `tools/blender/landmarks/<city>_*.py`；输出 `public/models/landmarks/<city>/<slug>.glb` + `previews/<slug>_front.png`、`_f34.png`、`_night.png` + `manifest.json`（file/title/bbox_m/tris/bytes/sources）+ `SOURCES.md`。
5. **验收（FAIL → 重做）** — 逐项对比参考图：轮廓剪影 / 屋顶形制与层数 / 比例与体量 / 材质色彩 / 标志性细节 / 夜景灯光与氛围；在 `docs/landmark_refs/<city>/<slug>_review.md` 写逐项 PASS/FAIL 与说明。**FAIL：回到第 2/3/4 步迭代重做，再验，直到 PASS**。PASS 后制作 **参考图 vs 复刻图并排对比图** `docs/landmark_refs/<city>/<slug>_compare.png`（左=参考照片，右=复刻预览，带标题/标注/来源）；**参考图与对比图最终进 README「地标复刻：参考图 vs 复刻」章节**（由 lead 汇总；agent 交付 `_compare.png` 与一句说明）。
- 交付时必须同时有：`*_ref*` 参考图、`*_plan.md`、`*_review.md`（PASS）、`*_compare.png`、`<slug>.glb`、previews、manifest/SOURCES。**缺任一不算完成**。
- 细则/模板/评分表见 [`docs/LANDMARK_SOP.md`](docs/LANDMARK_SOP.md)。

## 2. 资产与素材规则
- 外部资产必须登记：模型来源/作者/许可/用途写进对应 `SOURCES.md`，并在 `docs/ASSET_SOURCES.md` / `docs/FAB_SCANS.md` 留档。免费优先（CC0/CC-BY/Fab 免费 Standard License）；付费不买（用户：「用免费的就行」）。
- 用户确认：真实城市名 + 真实地标；**暂不售卖、不考虑版权**（仅非商业原型；商业发行前需复核许可/商标）。
- Fab 下载只能由 lead 用已登录 Edge 点（或 lead 明确授权）；mint.gg（CC0）与 Poly Haven 可 curl 直接下到 `artifacts/m4_pool/`。**原始下载不入库**；拼装成品入 `public/models/...`。
- 导入：`unreal/scripts/import_assets.py`（`EXTRA_GLOBS` + `SHANHAI_IMPORT_ONLY` 合并写 `imported_assets.json`/`ShanhaiAssets.generated.inl`）；`unreal/Content/` 与 `artifacts/` 被 gitignore 不入库。贴图 ≤1024²（hero 地标可局部 2048²，另说明）。

## 3. 工程与协作
- 仓库 `C:\code\driver`；`main` 与远端同步。**只 `git add` 自己改的文件，禁止 `git add -A` / `git add .`**；英文详细 commit；push 偶发 schannel/超时重试 2–4 次并 `git ls-remote origin main` 核对；别把别人未提交改动带进自己的 commit（共享文件冲突时先 `git diff`/`git status` 看清，小步提交或与对方约定顺序）。
- 源码：**UTF-8 无 BOM、保留 CRLF**；改中文注释后自检无 mojibake（`娴|銆|锛|鈥`），不要用 PowerShell `Out-File`/`Set-Content` 处理含中文源码（用 edit/write 工具或 Python UTF-8）。
- 并行 agent 一律用 `send_message(agent="<name>")` 直接沟通接口/文件边界；共享文件（`ShanhaiGameMode.*`、`ShanhaiUI.*`、`ShanhaiAuto.cpp`、`ShanhaiCareer.*`）先读最新再 `edit` 局部改；lead 负责最终合并/验收。
- UE：**同时只一个构建/一个 UnrealEditor**（先 `Get-Process UnrealEditor,UnrealEditor-Cmd,cl`）。构建 `& 'C:\Users\zunff\Epic Games\UE_5.9\Engine\Build\BatchFiles\Build.bat' ShanhaiEditor Win64 Development -Project='C:\code\driver\unreal\Shanhai.uproject' -WaitMutex -FromMsBuild`；运行 `UnrealEditor.exe "C:\code\driver\unreal\Shanhai.uproject" -game -windowed -ResX=1440 -ResY=900 -nosplash -log -abslog=C:\code\driver\artifacts\ue\<name>.log -ShanhaiScript=<name> -DisableAllScreenMessages`；日志 `artifacts/ue/`。原档备份 `artifacts/ue/orig-save/`（SHA-256 `72ABABD9…`）。
- Blender：`C:\Program Files\Blender Foundation\Blender 4.5\blender.exe -b --factory-startup -P <script> -- <args>`；预览脚本可参考 `artifacts/render_glb_previews.py`、`tools/blender/scanned/render_building.py`。
- 文档：lead 维护 `README.md`/`docs/ROADMAP_V2.md`/`docs/MULTICITY_MASTER_PLAN.md`/`docs/ASSET_SHOPPING_LIST.md`/`docs/FAB_SCANS.md`/release 文档（STORE_PAGE/CHANGELOG/QA_*/RELEASE_*/PERF_*）；agent 只写自己负责的 `SOURCES.md`/`*_plan.md`/`*_review.md`/设计文档，避免并发整文件覆盖 README。截图 `docs/screenshots/` 连续编号（agent 先报备，lead 统一）。
- **不跑 `package.ps1`**（lead 统一打包）；不删/不改别人成果；`artifacts/` 不入库。

## 4. 定时 / 目标 / 验收
- 定时任务只在 **DeepSeek 低峰期**唤醒：工作日 00:00–09:00、12:00–14:00、18:00–24:00；周末全天；法定节假日全天（调休补班按工作日）。高峰（工作日 09:00–12:00、14:00–18:00）不唤醒；**手上任务没跑完就继续跑**，跑完/被中断才等下一次低峰唤醒。
- 每个可交付里程碑：实跑（0 Fatal/Assertion/Ensure/Save failed + 结算/断言正确）→ 截图/对比图 → 文档 → commit+push → 简报 lead。**M4 全部验收标准达到后才 `update_goal(complete)`**（见 `MULTICITY_MASTER_PLAN.md` §2）。
