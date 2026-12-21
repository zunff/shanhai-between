# 山海之间 · 中国连续大地图（M4）总方案 — grill 结论与执行计划

> 日期：2026-12-22 01:35 HKT ｜ 来源：用户 `/grill-me` 两轮回答 + fact-finder 架构审计（`artifacts` 外无独立报告，结论已并入本文 §3）
> 旧版（山海城/山路/高速/海岸/运河）已打 **`git tag legacy-shanhai-r25`**（= `95d1ac3`）归档。
> **用户硬性要求**：① 不要总想用代码建模——能用扫描件/CC0 资产拼接就用拼接；lead 负责「规划需要哪些素材、怎么拼、去下载素材」+ 把活尽量分给 subagent；② 全部做完才停；③ 定时任务只在 DeepSeek 低峰期（00:30–08:30 HKT）唤醒，高峰期手上任务没跑完就继续跑。

## 1. 用户已确认的决策（grill 结论 · 不可再问）
| 项 | 决定 |
|---|---|
| 目标形态 | **B · 直接做欧卡2式连续大地图**：同一无缝 World，可自由开/往返 |
| 城市 | **重庆 + 西安 + 成都**；**山海城彻底下线**（素材复用、旧版留 tag）；存档 **全新 v4 不迁移** |
| 每城规模（v1 验收） | **XL-A**：20–30 km 可驾驶路网 / 6–8 街区 / 250–400 栋建筑 / 8–10 个真实地标 / 25–40 个停靠点 |
| 城际 | **2 条压缩连续走廊**（各 15–25 km，单程 10–20 分钟；隧道/特大桥/服务区/临潼兵马俑等），与城区同一 World 无缝连接 |
| 差异化 | **重**：每城 2–3 个独有机制 + 更完整城区 |
| 真实性与版权 | **真实城市名 + 真实地标**；用户：「暂时不打算售卖，不要考虑版权」（**仅在非商业原型范围内；未来商业发行前需复核**） |
| 玩法（全做） | ① 动态运单市场 + 每日挑战 ② 多停靠点 E 装/卸（一单 2–3 站，车上完成）⑤ 探索/到访城市/城市 mastery/成就 ④ 经营深化（买车/多车库/司机/贷款/公司等级）。③ 驾驶生存（油费/维修/疲劳）不做 |
| 实现路线 | **先模板化（city recipe/数据表）**，再开重庆 → 西安 → 成都；存档/合同/ UI/世界生成全部数据驱动 |
| 节奏 | lead 自排阶段；**全部做完再停**；尽量多派 subagent；阶段可玩可提交 |

## 2. 完成定义（Definition of Done，全部达成才算完成）
1. **世界**：同一 World 内 3 城 + 2 走廊无缝互通；城市选择菜单（重庆/西安/成都/每日挑战/继续）；旧山海城从菜单/存档下线；存档 v4 新档（旧档可归档不崩）。
2. **重庆**（XL-A）：路网 ≥20 km（≥6 街区）；250–400 栋；**6 个地标** = 洪崖洞（吊脚楼夜景群）、解放碑/观音桥商圈、来福士/朝天门、李子坝轻轨穿楼、长江索道/东水门大桥、盘龙/黄桷湾立交；25–40 停靠点；12+ 合同模板 + 动态市场；3 机制：**山城坡道**（连续坡/急弯/立体立交，上下坡动力+制动/坡度限速/溜车风险）、**两江夜景急送**（夜间限时+过江地标）、**火锅生鲜冷链**（短时多停靠+保温倒计时）。
3. **西安**（XL-A）：≥20 km 路网、≥6 街区、250–400 栋、**5 地标** = 西安城墙/永宁门、钟楼+鼓楼、回民街/钟鼓楼夜市、大雁塔/大唐不夜城、兵马俑（临潼远郊，渝陕走廊停靠点）；3 机制：**古城墙环线**（城内限速/时段单行，外环高速）、**文物易碎专运**（低货损/慢速高报酬）、**文旅夜游线**（大唐不夜城/回民街多停靠）。
4. **成都**（XL-A，lead 设计）：≥20 km 路网、≥6 街区、250–400 栋、8 地标（建议：春熙路/太古里、宽窄巷子、锦里/武侯祠、安顺廊桥/九眼桥、天府广场/双子塔、熊猫基地、环球中心、杜甫草堂/浣花溪）；3 机制（建议）：**川西平原绿道环线**（平路多弯+绿道/绕城）、**川味美食专送**（多停靠+时效，串串/火锅/早茶）、**熊猫文旅线**（游客专线+拍照打卡/文创货）。
5. **城际走廊 2 条**：成渝线（重庆↔成都，约 18–22 km）+ 渝陕线（重庆↔西安，约 22–25 km，经临潼兵马俑/服务区）；双向可开；服务区（加油/休息/商店/扫描件小景）；隧道/特大桥/山路/平原过渡；AI 车流。
6. **玩法**：① 动态运单市场（持续刷新 12–20 条 + 保留特色合同；按线路/货类/紧急度/时段/守时生成；每日挑战按日期 seed 3 单+奖励）；② 多停靠点（1–3 站；停靠圈低速按 E 装/卸，HUD 进度，最后一站结算）；⑤ 探索度（道路/地标发现）、到访城市、城市 mastery（铜/银/金，按任务/地标/探索/星级）、成就 ≥16；④ 经营：3 城车库（可购/升级）、多卡车（可买/切换）、司机雇佣与指派、贷款/信用、公司等级；保留三星/等级 10+/12 货类。
7. **验证**：各阶段 `-ShanhaiScript=` 自动实跑（新脚本：`world`/`chongqing`/`xian`/`chengdu`/`corridor`/`market`/`multistop`/`explore`/`bench`）0 Fatal/Assertion/Ensure/Save failed；旧档不崩；**bench 6 组合（High/Medium/Low × city/corridor）全过门槛**（High avg≥60、1% low≥30、p99≤40 ms；Med≥90；Low≥120）；`docs/screenshots` 新增 ≥40 张（1440×900）。
8. **交付**：Dev/Shipping 重新打包（品牌版本 0.9.0 或 1.0.0 + 图标）、`verify_brand.ps1` 通过、新包实跑；README/ROADMAP/STORE_PAGE/CHANGELOG/QA/RELEASE 同步；commit + push；达到后 `update_goal(complete)`。

## 3. 事实基线（fact-finder 审计摘要，2026-12-22 01:24）
- **单 World**：`GameDefaultMap=/Engine/Maps/Entry`；切场景 = 同一 Stage `ClearStage()`→`Build*()` 重建组件（`ShanhaiGameMode.cpp:547-562,698-760`）；无 LoadMap、无流送/LOD/碰撞（扫描楼 10 栋≈3.6M 顶点）。
- **当前场景 = 场景类型/线路组**：`EShanhaiMode{Truck,Canal}` + `bHighway/bCoast/bCity`；无 CityId/到访城市。5 组=山路 1.53 km/高速 1.52 km/海岸 0.89 km/山海城 924.7 m/运河 0.66 km。
- **多城市现状**：`ShanhaiCity.cpp` 约 150 KB / 2627 行几乎全为山海城硬编码（S 坐标、34 地块表、4 组天际线表、44 招牌图集、河岸/码头/市场位置、HUD 文案）；`ShanhaiTruck.cpp`(1835 行) 负责山路/高速/海岸/城市道路 + `BuildSceneScans()`（扫描渔村/茶驿）；`ShanhaiGameMode.cpp` 112 KB、`ShanhaiAuto.cpp` 1825 行、`ShanhaiUI.cpp` 1173 行。
- **可复用**：所有 242 组/1361 网格素材（veh 21 / city_assets 24 / people 23 / props 6 / scanned 16 / truck / veg / arch 等）；`MakeMeshComp`/场景构建套路；道路样条 `FShanhaiRoute`（Catmull-Rom→2 m 等弧长，`Route.cpp:12-62`）；高速双向四车道生成（`Truck.cpp:214,1104-1133`）；HISM 植被/树；招牌图集生成脚本 `art_src/make_city_signs.py` + `ShanhaiCitySigns.generated.inl`；`import_assets.py`（`SHANHAI_IMPORT_ONLY` 增量合并）；`ShanhaiBuildings.h` 表；`ShanhaiCareer`（content-expansion 的 24 合同/12 货类/三星/12 成就/Lv10/存档 v3——工作区版本，task-29 完成后可用）。
- **性能/包体**：最新实测（待 r26 打包）city High 97.7–119.7 fps / highway 85.8/80.0；High 1% low 有时贴近 30 门槛；Content/Shanhai 3507 uasset / 1730.9 MB；r25 包 Dev 54 文件/1469.5 MB、Shipping 39/1257.9 MB；增量打包 ~4 分钟。→ 新世界必须**分区分段按需构建/卸载**，单时刻只保持「当前城区或当前走廊段」活跃（与现城市同量级），否则性能与加载崩。
- **风险**：150 KB 单文件城市硬编码、UI/Auto/GameMode 耦合大；`Nearest()` O(N) 暴力；存档/合同 Id 字符串判线路；无碰撞/LOD；无真实大地图系统 → 必须模板化重写世界生成，不照抄山海城。

## 4. 架构方案（M4 目标结构）
### 4.1 世界与数据（先模板化）
- 新文件 `ShanhaiWorld.h/.cpp`（世界/分区/路网/停靠点/地标注册表，坐标统一为 cm 或 m 的 UE 世界坐标）、`ShanhaiWorldGen.cpp`（**通用生成器**：道路样条→路面/标线/路缘/人行道/路灯/行道树/行人道；沿街地块→建筑（主题表：mint/scanned/地标）；地面/河道/山体/高架；招牌（每城图集或复用中文图集）；路灯/车流/行人/道具；地标落位）。
- **数据配方**（建议 C++ 静态表 `ShanhaiCityRecipes.h`，后续可导 JSON；放 `unreal/Source/Shanhai/`）：`FCityRecipe`（id/name/中心/主题/地形参数/`TArray<FRoadSpline>`（控制点、宽、车道、坡度/高架、路侧主题与密度、招牌/树/灯参数）/街区/地标/停靠点（POI：id/名称/类型/坐标/朝向往/半径）/本地货类与合同模板/天气灯光/独有机制 flags）；`FCorridorRecipe`（起止城/控制点/长度/服务区/地标/地形）。
- **Zone 流式**：世界分 Zone：3 城（每城可再分 2–3 个 district 子区按需加载） + 2 走廊（各 2–3 段）。`UWorldDirector`（或 `FWorldStreamer`）根据玩家位置/沿路 S：接近边界前预建下一 Zone，离开后卸载旧 Zone（目标：同时活跃 ≤1 城 + 相邻走廊段）；不重建当前城；进 A 城/出城无缝。首次进入某城先显示加载提示/快速构建（目标 ≤2–4 s）。
- **道路/导航**：城市路网 = 多条 `FRoadSpline` 连通图（节点=路口）；合同停靠点=POI；路径指引：目标点方向箭头+距离（可先 A* 于路网节点/或直线+沿路 S 的“跟随导航线”）；HUD 现有路线条复用。
- **存档 v4**：新 `Version=4`（新档；旧档忽略并备份）；字段含 money/xp/level/company/brand/trucks/ownedTrucks/currentTruck/garages(3 城)/drivers/loans/visitedCities/exploration(按城/路)/landmarksFound/mastery/achievements/contractStars/totalStars/dailyChallenge(date,seed,progress,streak)/contractsDone/…。
### 4.2 玩法系统
- `ShanhaiCareer.*` 扩展：`FContractDef` → 模板（线路/停靠点数/货类/紧急度/守时/天气/时段/等级/报酬公式）；**动态市场** `FMarketOffer`（由模板+seed 生成，含到期/刷新；`ShanhaiMarket.*` 新文件）；每日挑战（日期 seed）；多停靠点合同（`Stops[]`，取/卸标志、部分完成状态）；结算（三星/货损/时限/洁净 + 多站奖励）。
- `ShanhaiUI.*`：主菜单（开始/城市选择/每日挑战/车库/设置）、世界地图（3 城+走廊+探索%/地标）、合同板（市场/每日/特色 tabs 或分组、滚动）、HUD（多停靠点进度、停靠提示、导航）、结算（星级/城市 mastery/发现）、车库（3 城切换/买车/司机/贷款/公司）、成就/探索页。
### 4.3 素材与美术（**扫描件/CC0 优先，不手搓建模**）
- **地标复刻强制 SOP（用户 2026-12-22 指定）**：先联网找参考图 → 选扫描件 → 写拼装规划 → 拼接 → 验收（不通过重做）→ 参考图 vs 复刻并排对比图 → 参考图/对比图进 README。详见 [`docs/LANDMARK_SOP.md`](LANDMARK_SOP.md) 与 [`AGENTS.md`](../AGENTS.md) §1；参考图存 `docs/landmark_refs/<city>/<slug>_ref*.jpg`，来源/作者/许可记 `docs/landmark_refs/<city>/SOURCES.md`；`*_plan.md`、`*_review.md`（PASS）、`*_compare.png` 每件必备。
- 详 [`docs/ASSET_SHOPPING_LIST.md`](ASSET_SHOPPING_LIST.md)：每城地标/街区的**资产需求 → 候选来源（Fab/Megascans 免费扫描、mint.gg CC0、Poly Haven CC0、现有 19 个 Megascans 原始件 + 16 个已拼扫描件）→ 拼装配方 → 负责 agent**。
- 地标两档：**S 档（整件扫描/CC0 模型直接放）**；**A 档（扫描件 + 现有套件在 Blender 拼装）**。禁止整栋纯代码盒楼充当“地标”。
- 新增资产走 `public/models/<group>/` + `SOURCES.md` + `import_assets.py` 合并 + `imported_assets.json`/inl；`unreal/Content` 不入库。
### 4.4 角色分工（subagents）
- `asset-scout`：按购物清单在 Fab/Megascans/mint.gg/Poly Haven 搜索免费扫描/CC0 候选 → 输出 slug/URL/许可/预览/大小 → lead 下载（或授权其用已登录 Edge 下载）。
- `landmark-chongqing` / `landmark-xian` / `landmark-chengdu`：各城地标 GLB 拼装（Blender，扫描/CC0 为主）→ `public/models/landmarks/` + 预览 + SOURCES；先 S 档直接收编，再 A 档拼装；每件给实机可用的 bbox/正面/底 z=0。
- `world-core`：模板化和连续世界核心（world data/zone streaming/road generator/corridor/menu-city select）；拥有 `ShanhaiWorld*`、`ShanhaiGameMode.*`、`ShanhaiTruck.cpp`、`ShanhaiCity.cpp`(legacy→新生成器)、`ShanhaiAuto.cpp`、`ShanhaiRoute.*`。
- `gameplay-core`：市场/每日挑战/多停靠/探索 mastery/成就/经营/存档 v4 + 合同板/地图/车库 UI；拥有 `ShanhaiCareer.*`、`ShanhaiMarket.*`、`ShanhaiUI.*`（与 world-core 共用 UI 时按页面分工，lead 合并）。
- `city-chongqing` / `city-xian` / `city-chengdu`：世界核心就绪后各城 recipe + 落位 + 独有机制 + 截图 + 调优（由 city builder agents 负责，避免 1 个 agent 串行）。
- lead：选材/下载/拼装规划、拆任务、合并、实跑验收、bench、打包、文档、最终交付。

## 5. 阶段计划（lead 自排；可并行；每阶段可运行可提交）
- **P0（01:35–02:10）**：`legacy-shanhai-r25` tag（完成）；本计划/购物清单；content-expansion task-29 收尾（24 合同/12 货类/三星/成就/UI 基础）；盘点现有 242 组可复用资产；**启动 asset-scout + 3 个 landmark agent + 规划 world-core**。验收：content 提交、资产候选表、Landmark S 档第一件。
- **P1（02:10–04:00）**：`world-core` 落地：`ShanhaiWorld*` 数据 + 新区块流式 + 道路/地块/建筑生成器（先 1 个测试街区可开）+ 城际走廊生成原型 + 新主菜单/城市选择 + 存档 v4 骨架；`gameplay-core`：动态市场/每日挑战/多停靠/探索 mastery/经营/UI 数据层（可先用测试数据）；地标 S/A 档首批 GLB 进库。验收：`world` 脚本实跑截图（2 城入口+走廊 1 段）、编译过、旧档不崩、提交。
- **P2 重庆完整版**（优先；目标 ~2–4 agent 轮）：XL-A 城区 + 6 地标 + 8 街区 + 30+ 停靠点 + 3 机制 + 12+ 合同/市场 + 实拍/bench。
- **P3 西安**（渝陕走廊 + 临潼兵马俑 + 5 地标 + 3 机制 +……）；**P4 成都**（6–8 地标 + 3 机制 +……）。
- **P5 连续走廊贯通**：成渝/渝陕 15–25 km 全段（服务区、隧道/大桥、AI 车流、限时/坡道机制联动）、A↔B↔C 实跑；zone 切换无加载感、bench 过线。
- **P6 玩法全量 + 平衡**：动态市场/每日/多停靠/探索 mastery/成就 16+/经营页全接通、三星/等级/经济平衡、所有自动脚本（world/chongqing/xian/chengdu/corridor/market/multistop/explore/bench）0 Fatal + 结算正确。
- **P7 收尾**：r26/r27 重打包（Dev+Shipping）、verify_brand、新包实跑、bench 2×、截图 ≥40 张、README/ROADMAP/STORE_PAGE/CHANGELOG/QA/RELEASE 同步、commit/push、update_goal(complete)。

## 6. 本轮已执行
- `git tag legacy-shanhai-r25`（95d1ac3）已建并推送（远端核对）。
- 定时任务改为 **每日 00:30–08:30 HKT 每小时 :30 唤醒**（`FREQ=DAILY;BYHOUR=0..8;BYMINUTE=30`，Asia/Hong_Kong），标题/提示已改为 M4 多城市；goal 已 edit+resume（max rounds 600）。
- 下一步：写 `ASSET_SHOPPING_LIST.md` → 派 `asset-scout` 搜索候选 + 3 地标 agent + world-core/gameplay-core 任务。
