# 更新日志 / Changelog — M4

> **项目**：《山海之间 · 中国公路模拟》 / *Shanhai Between: China Trucking*（暂定英文名）｜ Windows PC · Unreal Engine 5.9 原生版
> **当前条目**：M4「连续世界重构」（**开发中，未发布**）｜ 版本号：`〔FINAL: 0.9.0 或 1.0.0；工程 ProjectVersion 当前 0.9.0〕`
> **事实基线**：`main` @ `33f01b8`（2026-12-22 03:50 HKT；M4 仍在进行，后续以新 commit 为准）
> **口径**：只有已进入源码/仓库、并有实跑或审计证据的内容才写「已完成」；进行中/未验证一律写明状态或 `〔FINAL:…〕`。**当前为 No-Go（非商业原型，未达可上架；暂不售卖）**。
> **旧版**：M3 及以前（0.9.0 RC，山海城 / 山路 / 高速 / 海岸 / 运河 + Web 原型）完整历史见 git tag **`legacy-shanhai-r25`**（`95d1ac3`）与 [`docs/legacy/CHANGELOG.md`](legacy/CHANGELOG.md)。

---

## M4 — 连续世界重构（开发中 · 版本号 `〔FINAL: 0.9.0 / 1.0.0〕` · 2026-12-22）

**主题**：推倒 M3 的「场景切换式」山海城，重做为一个 **truck-only 的同一无缝连续 World**——重庆、西安、成都三城 + 渝陕（G65）、成渝（G85）两条城际走廊；同步重做地标复刻 SOP、玩法 v4（动态运单市场 / 每日挑战 / 多停靠 / 探索·mastery·23 成就 / 经营）与全新存档 v4。旧内容不迁移，归档到 `legacy-shanhai-r25`。

> 状态提示：本条目为 **M4 开发中快照**。XL-A 城市扩容、成都地标第 2 轮、回民街/兵马俑、M4 bench、Dev/Shipping 重打包与终版截图仍在进行；`〔FINAL:…〕` 由 lead 定稿替换，未替换前不得作为发布数据引用。

### ⚠️ 不兼容变更 / 移除

- **旧世界整体下线**：`4bf9f01` truck-only 连续世界——删除船 / 运河（`ShanhaiCanal.cpp`、船与运河资产/工具/UE 资产）、旧山海城（`ShanhaiCity.cpp`）、旧山路 / 高速 / 海岸 / 高速旧场景与旧菜单、旧自动脚本（`shots`/`cockpit`/`highway`/`weather`/`coast`/`city`/`cargo`/`cruise` 等）；`EShanhaiMode` 只剩 `Truck`。旧 M3 代码/内容完整留在 tag `legacy-shanhai-r25`（`95d1ac3`）。
- **去 Web 原型**：移除 Three.js r187 + TypeScript + Vite 版本的源码/依赖/脚本/构建产物（`src/`、`node_modules/`、`package.json`、`vite`/`ts` 配置、`scripts/final-verify.mjs` 等；`6250f0d`、`9a79445`）。
- **存档 v4 不迁移**：旧 `version < 4` 存档（v1/v2/v3）自动归档为 `shanhai_career_legacy_v{1|2|3}.json` 后弃用，以全新 v4 新档开始（`¥17,156` 起步）；旧档不崩溃、不覆盖原文件；损坏档走 `.corrupt` / `.bak` 恢复。旧 `artifacts/ue/orig-save/` 原档保留不动。
- **旧 24 单 / 运河成就下线**：`canal_tea` 合同、`RouteCanal`、`canal_clean` 成就随运河移除；旧 23 单保留为 `LegacyContracts()` 仅作数据回归，旧 11 成就保留 + 新增 12 = **23 成就**。
- **旧 M3 发布文档归档**：`docs/STORE_PAGE.md`、`CHANGELOG.md`、`QA_CHECKLIST.md`、`RELEASE_CHECKLIST.md`、`RELEASE_MATERIALS.md`、`ROADMAP_V2.md`、`PERF_*`、`DESIGN_M3_CARGO.md`、`FONT_PLAN.md`、`CONTENT_PLAN.md` 等 13 份 M3 文档移入 `docs/legacy/`（只读参考）；本文件为 M4 新版本。旧截图 01–113 移除，新截图从 `docs/screenshots/114-…` 起。

### 新增 / 重构 · 连续世界与三城

- **同一 World 的连续世界核心**（`0221732`、`0ec9444`、`e4911b2`、`4bf9f01`）：
  - `ShanhaiWorld.*` 数据层 + `ShanhaiWorldGen.cpp` 通用生成器（无城市专属几何）；`ShanhaiCityRecipe_Chongqing/Xian/Chengdu.inl` + `ShanhaiCorridors.inl` 数据配方；单条 `TruckRoute` 由「A 城干道 + 城际走廊 + B 城入口干道」拼接，按 `Truck.S` 预建/卸载 zone（320 m 预建 / 离开 130 m 卸载），同一 `/Engine/Maps/Entry`，**无 LoadMap、无传送、无加载屏**。
  - **P1 原型实跑**（`wc-world2.log`，03:13）：重庆 1.77 km → 渝陕走廊 4.59 km → 西安 1.24 km，单条 journey 7,603 m，15 张实机截图（`docs/screenshots/114–128`）；0 Fatal/Assertion/Ensure/Save failed。
  - 主菜单城市选择（重庆 / 西安 / 成都 / 两条城际线路 / 每日挑战 / 继续 / 车库 / 设置）；旧山海城从菜单/存档/世界下线。
- **多街区 / 数据驱动生成**（`c16e603` + P1.5）：城市按 `Districts[]` 切成多 zone（进入前 320 m 预建下一街区、离开 130 m 卸载）；主题带 `dense/modern/tang/mixed/old`；沿街楼 = 真实 GLB（mint.gg 街楼 + 塔楼 + Megascans 扫描老街 S1–S3），河带、斑马线/信号灯、停靠位、行人/车流、地标落位、招牌/暖窗、HISM 植被；数据驱动机位（`ShanhaiWorldAuto.cpp`）；每 zone 独立预算（点光 ≤34/区、塔楼 ≤30/区）。
- **三条真实地标带 & 夜景**：地标按 `FCityRecipe::Landmarks[]` 预留街面缺口并放 GLB（`landmark/<city>/<slug>`）；缺件 warning + 跳过，不崩；`NotifyVisit/NotifyRoad/NotifyStop/NotifyLandmark` 接入探索事件。
- **XL-A 城市扩容（进行中；配方均已提交，终版实跑未全通过）**：
  - 重庆：`173483a` WIP #1 + `bf0ffce` 修浮点字面量 + `fb0d137` 玩法对齐——23.27 km 连续干道（244 控制点，最小弯 R 70.9 m，4 段环线：解放碑 sweep / 李子坝 7 连发卡弯 / 南滨路 hairpin / 盘龙 4 层匝道回环），8 街区、6 地标、35 停靠点（旧 9 + 新 26）、16 路口、2 河带；`docs/CITY_CHONGQING_M4.md`。**首跑 03:47**（`cc-chongqing.log`）：`roadKm=23.27 districts=8 buildings=377 scanned=127 towers=208 landmarks=6 (GLB placed=3 missing=3, need 6) stops=35/35 zonesBuilt=8 => PENDING`（仅 landmarks=TODO，缺 3 个地标 GLB 导入；road/districts/buildings/stops=ok）。
  - 成都：`7969cb1` 配方入库——26.89 km / 130 控制点 / 8 街区（2.82–3.54 km）/ 32 停靠点（旧 10 + 新 22 POI）/ 8 地标 / 2 河带 / 16 路口 / 5 老街带；`7f78407` 已把市场/特色单/POI 表/时限对齐这套 32 站配方；`docs/CITY_CHENGDU_M4.md`。**首跑 03:49**（`cc-chengdu.log`）：`roadKm=26.89 districts=8 buildings=381 scanned=54 towers=130 landmarks=8 (GLB placed=3 missing=5, need 8) stops=32/32 people=3723 vehicles=1054 lights=275 zonesBuilt=8 maxBuildMs=1899 => PENDING`（仅 landmarks=TODO；0 critical）。
  - 西安：`2d9271b` 配方 WIP + `33f01b8` 修浮点字面量——24.77 km / 138 控制点双环干道（最小弯 R≈180 m）/ 8 街区（2.97–3.20 km）/ 32 停靠点（旧 8 + 新 24）/ 5 个城内落位地标（永宁门/钟楼/鼓楼/回民街/大雁塔，兵马俑在渝陕走廊）/ 16 路口 / 3 河带；预测 357 栋/103 扫描/87 塔；`docs/CITY_XIAN_M4.md`。**尚未实跑校准**。
  - 走廊：渝陕 4.59 km（2 服务区 + 华蓥山隧道 220 m + 嘉陵江特大桥 260 m + 2 龙门架 + 临潼兵马俑地标位）、成渝 7.2 km（1 服务区 + 沱江特大桥 270 m + 缙云山隧道 240 m）；**均为原型段，目标 15–25 km/条**（`〔FINAL: 最终长度〕`；成渝已入配方但尚未接全旅程实跑）。
  - `〔FINAL: 每城路网 km / 街区 / 建筑栋数 / 停靠点 / 地标；走廊 km〕`，以最终 `[World][Assert] ... PASS (XL-A)` 为准。

### 新增 / 重构 · 地标复刻 SOP（真实参考图 → 扫描件/CC0 → 拼装 → 验收 → 对比图）

- **强制 SOP**（用户 2026-12-22 指定）：先联网找 ≥1–2 张参考图（hero ≥3，全景/近景/夜景）并登记来源/许可 → 选扫描件/CC0 → 写 `_plan.md` → Blender 拼装（贴图 ≤1024²、米制、底 z=0、+Y）→ `_review.md` 逐项 PASS/FAIL（FAIL 重做）→ `_compare.png`（左参考右复刻）→ 进 README。审计 [`docs/landmark_refs/SOP_STATUS.md`](landmark_refs/SOP_STATUS.md)（lead 看图才计 PASS）；细则 [`LANDMARK_SOP.md`](LANDMARK_SOP.md)。
- **交付进度（截至 03:50 HKT）**：
  - **重庆 6/6 全部 PASS**（`78487d0` 等）：洪崖洞、来福士/朝天门（第 1 轮 lead FAIL → 第 2 轮暖橙夜景 PASS）、解放碑、李子坝轻轨穿楼、长江索道/东水门大桥、盘龙/黄桷湾立交（6 件 GLB 全部 ≤28 MB / 贴图 ≤1024²）。
  - **西安 3 项 PASS**（`130aaf3`、`1c5d1e1`/`035be6a`、`8df7797`）：大雁塔（7 层方塔 65.98 m）、城墙/永宁门（300 m 灰砖 + 三券洞 + 城楼/箭楼 + 护城河）、钟楼 + 鼓楼（第 1 轮 lead FAIL → 第 2 轮三重灰绿瓦檐/木构加高/彩画斗拱/夜景 PASS；2 个 GLB + 别名 + 2 张 compare）。
  - **西安 3 项 PASS + 回民街已提交待审**：回民街夜市（`2ac9b9d`：`xa_huiminjie.glb` / 别名 `xa_muslim_street.glb`，24.8 MB + 3 预览 + review 自评 PASS + compare，112 m 夜市街）——**待 lead 看图审计进 `SOP_STATUS.md`/README**；兵马俑（临潼）拼装中（参考图/规划已入库）。
  - **成都 8 件**：初版 `d26e2d0` 首轮 **lead 全部 FAIL（沙盘/低模/霓虹色不符参考）**，第 2 轮重做中（宽窄/熊猫/锦里/春熙优先；03:45 工作区全部 8 个 GLB/preview 在更新，review/compare 未更新）；不通过不进 README。
  - **实际 PASS 数：9 / 19 个地标条目**（重庆 6 + 西安 3；`〔FINAL: 终版 PASS 数 / 19〕`）；交付的 compare 当前 **19 张**（重庆 6、西安 5 含钟鼓楼 2 张 + 回民街 1 张待审、成都 8 张仍为第 1 轮旧版）。
- **M4 新下 Fab 11 件素材**（`artifacts/fab_m4/`，约 701.9 MiB，raw 不入库）：Terracotta Warrior（Pixol3d，CC-BY）、Chinese Kneeling Archer（JordanFry3D）、Stone Carved Lion（tingting Yang）、Qianlong Emporer Incense Burner（artfletch，CC-BY）、Japanese Arched Wooden Bridge、Japanese Komainu Statue、Historic Bazaar Kettle/Basket/Sack、Bamboo Stick、Bamboo Plant（ProjectDot）——台账 [`FAB_SCANS.md`](FAB_SCANS.md) M4 批次、[`ASSET_SOURCES.md`](ASSET_SOURCES.md) 顶部 M4 概览。
- **README 地标章节**：重庆 6 + 西安 3 组已进「地标复刻：参考图 vs 复刻」；成都与西安余 2 待 PASS 后追加。

### 新增 · 玩法 v4（`1dce3c5`、`eb8decc`、`afa9aba`、`c0b3731`、`7f78407`；设计 [`GAMEPLAY_M4_DESIGN.md`](GAMEPLAY_M4_DESIGN.md)）

- **动态运单市场**（`ShanhaiMarket.*`）：每批 16 条动态单（城市袋 Lv1–2：6/5/5；Lv3+：5/4/4/3；12 货类；1/2/3 站；4.6–9.1 km 城内 / 18.5–21.9 km 走廊；普通/加急/特急；早/暮/夜班；按 seed 可复现）；完成 1 单只补位 1 条（其余 15 条不变）、`MarketRefresh` 全量刷新（10 分钟 / 新的一天 / 回车库 ≥120 s）；城市/货类/排序筛选 + 6 行滚动窗口 + 右侧详情。
- **每日挑战**：按日期 seed 固定 3 单（全城急件 / 高值专送 / 跨城长途；额外 +30–40%）；同日固定、跨日不同；连签/断签、每日全清奖励（¥1,200 + 300×min(streak,5)、声望 +20、XP +300）；额外奖励每天每单只发一次；`SetDateOverride` 可测。
- **特色合同 15 张**：常驻可重复刷星（1–3 站、12 货类），含「洪崖洞夜景急送 · 火锅冷链」「兵马俑 · 临潼专线」「成渝冷链 · 双城直达」等；`7f78407` 按成都 XL-A 32 站新顺序重排/重调，`CityPoiOrder+CityPoiS`、动态时限按真实 POI 间距、`bLongHaul` 仅走廊。
- **多停靠点**（1–3 站）：取货 → 中转 → 卸货；停靠圈内且 ≤1.8 m/s 按 `E`；顺序强制、跳站/未到圈/高速按 E 无效；HUD 站点条 ①→②→③ + 下一站距离 + `E` 胶囊；货损/时限跨站累计；最后一站才 `FinishRun` 结算；多站奖励（2 站 6% / 3 站 15% 量级）。
- **探索 / 城市 mastery / 23 成就**（`ShanhaiExplore.*` + `ShanhaiCareer::Notify*`）：每城探索度 = 道路 20% + 地标 35% + 停靠点 20% + 合同 25%；到访城市；铜 ≥25 / 银 ≥55 / 金 ≥80；城市名片页；**23 成就**（旧 11 保留 + 新 12，5 组：启程/驾驶/探索/每日/经营；`canal_clean` 随运河移除）。
- **经营深化**：4 款卡车（`sh_light` / `sh_mid` ¥26,000 / `sh_eco` ¥38,000 / `sh_heavy` ¥46,000；载重 12/17/14/24 t、油耗/速度系数）；3 城车库（山城初始、长安 ¥32,000、蓉城 ¥36,000；Lv1→3 升级 ¥12,000/¥20,000）；6 名司机（¥6,000–¥18,000，可派城市/走廊，被动收入）；贷款/信用（300–850，额度、1.5%/2.0% 计息、借还）；公司 Lv1–10、声望 0–1000、品牌/公司名；结算页新增多站/每日/司机/利息等行。
- **存档 v4**：`version=4`、`visitedCities/landmarksFound/roadsFound/stopsFound/cityRuns/ownedTrucks/currentTruck/garagesV4/hiredDrivers/driverPosts/loan*/creditScore/reputation/daily*/market*` 等新字段；旧 v1/v2/v3 归档不迁移（见上）。
- **UI**：货运市场（市场/每日/特色 tabs）、探索城市名片 + 成就页（5 组 2 列滚动）、车库经营页（3 城车库 / 4 车 / 6 司机 / 财务 / 公司）、多停靠 HUD、结算新行；1440×900 设计基准。

### 新增 · 工具 / 验证 / 资产

- 自检脚本：`world` / `chongqing` / `xian` / `chengdu` / `corridor`（world 自动演示与断言）、`market` / `explore` / `career` / `multistop`（玩法自检，`ShanhaiAutoGameplay.cpp`）、`bench`（M4 场景：city=重庆主城 S≈120、highway=渝陕走廊 S≈2480；`-ShanhaiBenchScene/-Preset/-Repeats/-SampleSeconds`）。
- `import_assets.py` 支持 `landmark/<city>/<slug>` 递归导入；`docs/landmark_refs/SOP_STATUS.md` 审计；`tools/win/verify_brand.ps1` 品牌校验沿用（M4 待跑）。
- 资产台账：`docs/FAB_SCANS.md` 追加 M4 批次（11 件）；`docs/ASSET_SOURCES.md` 顶部加 M4 概览（旧 M3 段落保留为历史）；`docs/ASSET_CANDIDATES_M4.md` 候选/许可/规划。

### 测试结果（截至 2026-12-22 03:50 HKT · 开发态实跑）

| 脚本 / 项 | 最新证据 | 结果 | 备注 |
|---|---|---|---|
| `market` | `artifacts/ue/gc-market4.log`（03:38） | ✅ `RESULT: ALL PASS`，43 PASS / 0 FAIL，0 Fatal/Assertion/Ensure/Save failed | 16 动态 + 3 每日 + 15 特色、确定性、补位/刷新、每日连签 |
| `explore` | `artifacts/ue/gc-explore2.log`（03:18） | ✅ `RESULT: ALL PASS`，47 PASS / 0 FAIL，0 critical | 探索 100%、mastery 铜→银→金、23 成就可达、v3 归档不崩 |
| `career` | `artifacts/ue/gc-career2.log`（03:24） | ✅ `RESULT: ALL PASS`，50 PASS / 0 FAIL，0 critical | 购车/切换/车库/司机/贷款/信用/声望/成就、金额断言 |
| `multistop` | `artifacts/ue/gc-multistop4.log`（03:47） | ✅ `RESULT: ALL PASS`，22 PASS / 0 FAIL，0 critical | 3 站 E 装卸 + 顺序/到圈/低速/跨站货损/2 站/1 站兼容；此前 1 条 HUD `E 装货` vs 实际 `E 取货` 文案断言已修（`7f78407`）并复跑通过 |
| `world` | `artifacts/ue/wc-world2.log`（03:13）、`artifacts/ue/ue-wc-01..15-*.png` | 🟡 P1 原型通过：15 张，0 Fatal/Assertion/Ensure；三城 `[World][Assert]` 均为 **PENDING**（P1 规模） | 全 XL-A / 全地标导入后的终版 world 尚未跑 |
| `chongqing`（XL-A 首跑） | `artifacts/ue/cc-chongqing.log`（03:47） | 🟡 `roadKm=23.27 districts=8 buildings=377 scanned=127 towers=208 landmarks=6 (GLB placed=3 missing=3, need 6) stops=35/35 people=3285 vehicles=905 lights=275 zonesBuilt=8 maxBuildMs=721 => PENDING`；gaps: road/districts/buildings/stops=ok，**landmarks=TODO** | 首跑仅缺 `cq_liziba`/`cq_suodao`/`cq_panlong` 三个 GLB 导入；补齐后复跑应转 PASS；0 critical |
| `chengdu`（XL-A 首跑） | `artifacts/ue/cc-chengdu.log`（03:49） | 🟡 `roadKm=26.89 districts=8 buildings=381 scanned=54 towers=130 landmarks=8 (GLB placed=3 missing=5, need 8) stops=32/32 people=3723 vehicles=1054 lights=275 zonesBuilt=8 maxBuildMs=1899 => PENDING`；gaps: road/districts/buildings/stops=ok，**landmarks=TODO** | 首跑仅缺 `cd_chunxi`/`cd_tianfu`/`cd_anshun`/`cd_caotang`/`cd_global` 5 个 GLB 导入；0 critical |
| `xian` / `corridor` | 无 M4 终版实跑日志；`〔FINAL〕` | ⬜ 待跑 | 西安 `2d9271b`+`33f01b8` 配方已提交但未实跑；走廊原型段待终验 |
| `bench` 6 组合 | M4 尚未执行（旧 M3 bench 数据不适用） | ⬜ `〔FINAL: 6/6 达标数据〕` | 门槛：High avg≥60 / 1% low≥30 / p99≤40 ms；Med≥90；Low≥120 |
| Dev/Shipping 重打包 + `verify_brand.ps1` + 新包实跑 | M4 尚未执行（旧 r25 包已废弃） | ⬜ `〔FINAL: 包体/文件数/结果〕` | 见 [`RELEASE_CHECKLIST.md`](RELEASE_CHECKLIST.md) |
| 截图 | `docs/screenshots/114–128`（15 张 1440×900，P1 world）；`artifacts/ue/ue-gc-*.png` 18 张（市场 5/探索 4/经营 4/多停靠 5，未定号） | 🟡 `〔FINAL: 新增 ≥40 张；总数〕` | 129+ 待终版实拍/定号；16:9 商店图未拍 |

### 已知问题 / 未完成（如实）

- **XL-A 未收口**：重庆首跑 `PENDING`（23.27 km/8 区/377 栋/35 停靠达标，仅 3 个地标 GLB 未导入）；成都首跑 `PENDING`（26.89 km/8 区/381 栋/32 停靠达标，仅 5 个地标 GLB 未导入）；西安（24.77 km/8 区/32 停靠）配方已提交但**未实跑 `PASS (XL-A)`**；走廊仍为 4.59/7.2 km 原型段（目标 15–25 km）。
- **地标**：成都 8 件第 2 轮重做中；西安回民街已提交（`2ac9b9d`，待 lead 审）、兵马俑拼装中；当前 lead 审计 PASS 9/19、compare 19 张。UE 实际导入：`unreal/scripts/imported_assets.json`（02:52）仅 7 个 landmark 组（cq_hongyadong / cq_jiefangbei / cq_raffles / xa_giant_pagoda / cd_kuanzhai / cd_jinli / cd_panda），其余导入进行中/待合并（`wc-import-landmark5.log` 03:52 进行中）；**不得写「全部地标已导入」**。
- **玩法**：三城独有机制（坡道动力/限时/货损等）与最终经济平衡未全量验收；「每日/市场」逻辑通过但 UI 人工可玩性未 QA；`market` 的最新一轮仅 `market4` 单跑，其余脚本未在最新构建上全部重跑（`〔FINAL: 终版全量复跑〕`）。
- **发布工程**：M4 bench、Dev/Shipping 打包、`verify_brand.ps1`、新包实跑、干净机、安装器/签名、人类 QA 均未做；`docs/screenshots` 仅 15 张（目标新增 ≥40 张）。
- **文档**：README 仍为 02:30 左右快照（部分进度行待 lead 更新）；本 CHANGELOG 中 `〔FINAL〕` 待替换。
- **旧版 M3**：0.9.0 RC 曾产出 Dev/Shipping 包，随 M4 重构全部废弃/清理；旧内容只在 tag `legacy-shanhai-r25`。

### M3 简史（一行）

**M3.x / 0.9.0 RC**：山海城、山路、高速、海岸、四类卡车场景 + 6 合同、水乡运河支线、AI 车流 v1、货物完好度、新手引导与设置、OFL 字体与首次 Shipping 候选包；完整记录见 tag **`legacy-shanhai-r25`**（`95d1ac3`）与 [`docs/legacy/CHANGELOG.md`](legacy/CHANGELOG.md)。

---

## 版本号说明

- 当前工程 `unreal/Config/DefaultGame.ini`：`ProjectVersion=0.9.0`；M4 是否升 **0.9.0**（延续 RC 口径）或 **1.0.0**（M4 完整发布）由 lead 定：`〔FINAL: 0.9.0 / 1.0.0〕`。
- 版本号一旦定稿，需同步：`DefaultGame.ini`、主菜单页脚、`STORE_PAGE.md`、`RELEASE_MATERIALS.md`、`verify_brand.ps1 -Version`、打包 exe 资源；`CHANGELOG` 条目日期以最终发布 commit 为准。
