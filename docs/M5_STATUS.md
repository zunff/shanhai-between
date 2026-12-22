# M5 实时状态板（lead 维护；最后更新 2026-12-22 22:25 HKT · 0.10.3 仪表台重排已打包并交付）

## 0.10.3 / r31 当前状态（2026-12-22 深夜，仪表盘挡视野修复）
- 用户反馈：0.10.1 对比图中仪表盘把视野挡完。诊断：仪表罩顶 z=2.80 / 方向盘顶 z=2.74 与眼点 z=2.78 同高，前窗开放区仅 34%。修复：`ShanhaiWorldGen.cpp` 下移仪表台 −18 cm、仪表罩 −22、仪表屏 −19、转向柱 −14、方向盘枢轴 −14 且缩 0.84×；眼点/FOV/后视镜/外景/天气/UI 不动。效果：仪表罩顶 46%→59%、轮盘顶 56–58%→65–67%、前窗开放区 308→420 px（34%→47%）。
- 验证：`cockpit` 3 图；`truck` ALL PASS（11 图，含 cockpit regression）；`weather` ALL PASS（16 图，雨刷/雨痕正常）。`m5-fp/04–09`、`m5-truck` 11 图、`m5-weather` 16 图刷新；旧 0.10.1 保留为 `04a/05a/06a/15a`；`10/11/12` 对比图重制；新文档 [`M5_COCKPIT_LAYOUT.md`](M5_COCKPIT_LAYOUT.md)。
- r31 打包：Dev **55 文件 / 2,565.1 MiB**（202.50 s，brand 0.10.3 2/2 OK，根启动器 `cockpit` 冒烟 exit=0、3 图并归档 `m5-fp/04b–06b`）；Shipping **39 文件 / 2,353.2 MiB**（220.01 s，brand 0.10.3 2/2 OK，`world` 首跑仅 5 图 exit=0、无日志原因未确认，复跑 **15 图 exit=0**）；冒烟产物已清。
- 已提交推送 `origin/main`（0.10.3，见 `git log` 与最终答复）；旧 r30/r29/r28/r27/r26 保留。
- 未重跑：`settings`/`ui`/`slots`/`company`/`multistop`/`career`/`market`/`explore`/雨雾 bench/world 全量（只改 First person 内饰模块；0.10.2 证据保留）。旧 0.10.1/0.10.2 包保留。

## 0.10.2 / r30 最终状态（21:16 HKT）
- 缺口收尾：① 设置页 O 新第 3 行天气锁定（自动/晴/雨/雾 4 药丸 + A/D 循环，写 `Career.WeatherMode` 随槽落盘、即时生效）；② 普通驾驶低速 E 可在 pickup/delivery 停靠点开 kind=1 设施面板（接公司单/刷新货源/进入市场），卸货泊位多出可用「交付并结算本趟」；多站 E 仍专用于装卸；③ 全屏地图画在途司机 A* 真实道路折线 + 游戏时钟进度动态点 + 中文名 + 「在途司机 N」图例；④ bench 新增 `-ShanhaiBenchWeather=rain|fog`：雨态 12/12 PASS、雾态 12/12 PASS；晴态 12/12 保留。
- 验证：`settings` 10/10 PASS；`ui` 18 图 ALL PASS（地图含林师傅/周师傅 + 在途司机 2）；`slots`/`company`/`multistop`/`career`/`market`/`explore` 全 ALL PASS；`m5-settings/` 5 图 + 日志；`m5-ui` 18 图刷新；雨/雾 bench 日志归档。
- r30 打包：Dev 55 文件 / 2,565.1 MiB（brand 0.10.2 2/2 OK，`cockpit` 冒烟 3 图）；Shipping 39 文件 / 2,353.2 MiB（brand 0.10.2 2/2 OK，`world` 冒烟 exit=0 15 图）；旧 r29/r28/r27/r26 保留；冒烟产物已清。
- 0.10.2 改动/证据/文档已提交推送 `origin/main`（提交号见 `git log` 与最终答复）。`unreal/Saved` 保持原始 v4 恢复状态。
- 仍未做：自动 T 口 61.5° 物理转向、多站进行中 pickup/delivery 设施面板 E（E 专用于装卸）、司机地图为进度示意插值（非实体车/开图暂停）、人工 QA/16:9/安装器/签名/法务/Win10 干净机、在线联运/驾驶生存。

## 0.10.1 / r29 最终状态（19:20 HKT）
- 第一人称优化：默认眼点 `(40,150,290)→(58,195,278)`、FOV 92°→96°、俯仰 −2.5° 不变；实体左镜 (150,330,263)/右镜 (−128,390,263)、MountTop/Low/DriverEye 重调；F4 范围扩大、Reset 文案修正、`shanhai_cockpit.txt Layout=2` 旧设置自动重置（保留音量）；`cockpit` 固定 12:00 晴。顶棚遮挡 32%→10%、前窗外景 29%→40%、左镜完整/右镜贴边；对照图 `docs/screenshots/m5-fp/10,11,12-*.png`，详述 `docs/M5_FIRST_PERSON.md`。
- 验证：`truck` ALL PASS（11 图，cockpit regression PASS）；`weather-run7` ALL PASS（16 图，cockpit rain PASS）；`cockpit` 3 图；旧 Layout=0 迁移日志 PASS；`m5-fp/` 19 文件（14 图 + 5 日志）；同步更新 m5-truck 07、m5-weather 13–15。
- r29 打包：Dev **55 文件 / 2,565.1 MiB**（BuildCookRun 293.87 s，brand 0.10.1 2/2 OK，`cockpit` 冒烟 3 图，`pkg-r29-dev-smoke.log`）；Shipping **39 文件 / 2,353.2 MiB**（242.39 s，brand 0.10.1 2/2 OK，`world` 冒烟 exit=0 15 图）；冒烟产物已清，旧 r28/r27/r26 保留。
- 0.10.1 源码/文档/对比图/日志已提交并推送 `origin/main`（提交号见 `git log` 顶部；最终答复报 HEAD）。`unreal/Saved` 保持原始 v4 恢复状态，`shanhai_cockpit.txt` 已清。
- 仍未做/缺口：设施面板生产入口仅 service/depot、司机未画到地图、天气锁定设置 UI、自动 T 口物理转向、雨态/雾态 bench、人工 QA/16:9/安装器/签名/合规、在线联运/驾驶生存。

## 最终状态（16:42 HKT）
- 代码/资产/文档：`f8b042a`；截图/日志：`5a73443`；文档终版：`1944084`；已推送 `origin/main`，`git ls-remote origin main` = `19440841bccbf65d3f3c0ebf685b594675dbf7bf`。
- r28 Dev 55 文件/2,565.1 MiB、r28 Shipping 39 文件/2,353.2 MiB；两包 brand 0.10.0 2/2 OK；Dev `chongqing` 冒烟 33 图 PASS；Shipping `world` 冒烟 15 图；冒烟产物已清。
- 实跑全部通过：slots/company(73)/ui(18 图)/weather-run6(16 图)/truck(11 图)/nav9(自测 0 fail, 8 图)/chongqing(33 图, XL-A/elev/branches)/xian/chengdu/corridor/旧 4 脚本/bench 12 次全过线（High avg 98.3–107.7, 1%low 63.6–94.8, p99≤12.77ms）。
- 已知缺口见 `M5_ACCEPTANCE.md` §6、README「未完成/限制」：自动 T 口物理转向未自动化（入口重置后支路驾驶）；设施生产入口仅 service/depot；司机未画到地图；天气锁设置入口缺；雨态 bench 未做；人工 QA/16:9/上架合规未做；Shacman 内饰为自建。
- 工作区已干净；`unreal/Saved` 已恢复为原始 v4 存档（首次交互启动将自动升级进槽 1）；`unreal/Saved/ShanhaiBench` 为 bench 缓存，可忽略。

## 15:16 最新快照（覆盖以下旧记录，以本段为准）
- **已完成并实跑 ALL PASS**：
  - 存档/公司/旧回归（career-company）：`slots ALL PASS`（3 槽/备份/迁移全部）、`company ALL PASS`（73 PASS/0 FAIL，含时钟 420→432、v4→v5、司机出车结算、自有挂车、18 货类、36 成就）、旧 `career`/`explore`/`market`/`multistop` 全 PASS；新 `m5-build-17.log` Succeeded。日志/截图归档 `docs/screenshots/m5-company/`、`m5-regression/`（27 张图 + logs）。
  - UI（company-ui）：`m5-ui.log` 18 张 `ALL PASS`；归档 `docs/screenshots/m5-ui/`。
  - 天气（weather-time）：`weather-run5.log` 16 张 `ALL PASS`；雨丝 drops=1400、雨刷/雨痕、湿路/浅积水/SSR、晨/午/暮/夜 × 晴/雨/雾；归档 `docs/screenshots/m5-weather/`（16 图 + 2 日志）。
  - 车辆外观（truck-visual/truck-source）：`truck-run.log` `[Truck][Assert] ALL PASS`（66s、11 张、fatal=0）；Shacman X6000 4×2 藏蓝国产车头 + 4 车头涂装（海蓝/赤橙/青绿/玄铁）+ 自建完整驾驶室 + 三挂车（box/reefer/flatbed）+ TrailerRoot +136cm/坡度俯仰 + 新 Chase 左后 3/4 整车；归档 `docs/screenshots/m5-truck/`（11 图 + 对比图 + README + 日志）。`public/models/truck/m5/` 已入库 4 GLB + SOURCES；inl 268 组/3854 网格；CC BY 4.0 署名见 `docs/M5_TRUCK_ASSET_PLAN.md` §9 / `docs/ASSET_SOURCES.md` §9。
- **唯一未完成自动验证**：world-nav `nav`/`chongqing`。`nav` 自测 **0 failures**（146 节点/298 边、A*=Dijkstra 6/6、多途经点/偏离重算/探索/到达指引全 PASS）、shot01 正常、**卡车已能起步**；卡在“自动左转进空港支路”冲过路口贴主路护栏（lat=-8.15），不是系统/导航错误。lead 已要求 world-nav 用“入口重置上支路沿支路开到 POI”稳过 nav + 全量 chongqing 重拍，并如实记录自动 T 口转向限制；随后进入 bench/打包。
- **待做**：`nav`/`chongqing` 最终证据；bench 6 组（含雨态风险）；HUD 6×4 文案已由 lead 改为 4×2（下次 build 生效）；README/CHANGELOG/GAMEPLAY/CREDITS 更新；恢复 `unreal/Saved` 干净状态（当前为测试槽数据，原档备份在 `artifacts/ue/m5-ui-save-backup/`）；r28 Dev/Shipping 打包 + verify_brand + 冒烟；commit/push；最终缺口清单。
- 新建/修改源码仍未 commit；`artifacts/` 不入库。截图新编号：已用 `docs/screenshots/m5-*/` 分目录（不占 178+ seq），如需连续编号再由 lead 统一。

> 规格：`docs/M5_SPEC.md`；审计：`docs/M5_AUDIT_FINDINGS.md`；各线细节：`M5_COMPANY_SPEC.md` / `M5_UI_SPEC.md` / `M5_WORLD_NAV_SPEC.md` / `M5_WEATHER_SPEC.md` / `M5_TRUCK_ASSET_PLAN.md`。
> 交付物：r28 Dev+Shipping（尚未开始）；commit/push 未做。最终验收：全部系统脚本 PASS + ≥40 新图 + bench + 文档 + 打包冒烟。

## 0. 当前可运行构建
- 最新成功构建：`artifacts/ue/m5-build-8.log`（13:39:26）、`m5-build-9`、`m5-build-10`（13:42:16，含 Nav/Weather/UI/Company 编译）；`nav-build4.log`（13:58:49，world 的 nav gate 修复）；`weather-build8.log`（13:56:13，天气 Init 修复）。
- 入口：`UnrealEditor.exe ... -game -windowed -ResX=1440 -ResY=900 -ShanhaiScript=<name>`；**同时只一个 editor/构建**，锁文件 `artifacts/ue/UE_BUILD_LOCK`（用完删除；stale 由 lead 清）。
- 工作区未提交；新模块：`ShanhaiCompany.*`、`ShanhaiSaveSlots.*`、`ShanhaiNav.*`、`ShanhaiNavUI.*`、`ShanhaiWeather.*`、`ShanhaiCompanyUI.inl`、`ShanhaiNavUI.inl`、`ShanhaiM5OverlayUI.*`。

## 1. 已完成/已实测（14:36 更新）
### 最新确认（覆盖下文旧状态）
- **UI 重拍 ALL PASS**：`m5-ui.log` 14:12:50 `DONE fails=0 / RESULT: ALL PASS`，18 张图内容严格对应（01 槽页/02 新建/03 总览/04 车头/05 挂车/06 司机/07 财务/08 账本/09 自有挂车 8 条/10 快递筛选/11 成就 36/12 确认 modal/13 厢式/14 引导卡/15 设施/16 导航 HUD/17 地图/18 重庆筛选）。财务重叠、09 筛选已修；company-ui 已归档 `docs/screenshots/m5-ui/` 并汇报完成（task-5）。07 仍有 1 处副文案截断已在 14:22 源修复，下次 build 生效；可选重拍。
- **slots ALL PASS**：`m5-slots.log` 14:30:16 `DONE fails=0 / RESULT: ALL PASS`（v4→槽1 迁移 3 车头/旧厢式挂车/司机绑定/探索/技术升级/07:00、3 备份、corrupt 恢复、另存、重命名、删除、恢复、全局设置、v3 不迁移、公司名、新档默认；3 张 `ue-gc-slots-*`）。
- **company 仅 2 FAIL 待修**：`m5-company.log` 14:30:55 `fails=2`：① trailer resale 后 current auto-hitch 剩余厢式；② `cargo18` 17/18（枚举/遍历漏一类）。其余全 PASS（司机出车/到达/自动接单/工资/账本/技能/19 单池/18 货类/自有挂车/技术升级/车库/贷款/成就 29→36/恢复快照/v5 roundtrip 等）。career 正修这 2 项。
- **nav4 卡住根因已定位**：不是 Nav 控制，而是 weather 旧 SSR 策略在自动脚本里反复 ON/OFF `r.ReflectionMethod`，每次触发 SSR shader 重编译 → 全游戏 1.5fps、`ShanhaiAuto` 因 `bCompiling` 停摆；nav4 自检仅 1 FAIL（POI/地标同名，测试改用 `lm:` 前缀/POI 优先）。world-nav 已改测试+加驾驶日志；weather 于 14:36 修 SSR 策略（自动脚本/bench 不再改 cvar；雨开始 ON 一次保持，菜单退出才 OFF）待重编重跑。
- **weather SSR/rain 修复**：`drops=0/wiper=0` 根因是 `Init` 提前置 bInit → 组件未创建，已修（源 14:00 起在 DLL）；SSR 策略修改（14:36）待 weather-run5 验证；SSR 停摆修复后 nav/truck 可正常跑。
- **Shacman 写实国产卡车定稿**：`artifacts/m5_assets/prepared/shacman_tractor.glb` 6.72MiB/207,261 tris/4×2，藏蓝山海涂装、去原厂标、拆 4 轮、鞍座 (0,1.36,-1.05)、许可 mormphy CC BY 4.0；`prep_shacman_fl.png` 观感达标。truck-visual 已将其入库 `public/models/truck/m5/shacman_tractor.glb` 并改源码（P0+P1：三挂车按当前类型切换、TrailerRoot +136cm、坡道俯仰、Chase 改 23.5m 整车追尾、`truck` 脚本），nav-build6 已编译通过；待 import/构建/实拍。**纠正**：combo 预览里的深蓝山海牵引车是现自建 tractor，不是 Shacman；Shacman 见 prep_shacman/sheet_shacman_choice。truck-source 已收尾（task-4 完成）。
- **当前运行**：weather-time 持锁跑 `weather-run5`（14:32 起，预期 ~3min）；之后 truck-visual import/build/truck；然后 world-nav nav5；career 最后修 2 FAIL 重跑 company。

### 较早记录（按时间）
### 存档 + 公司 + 市场数据层（career-company）
- 已落盘并编译：3 槽 `ShanhaiSaveSlots.*`（滚动备份/迁移/全局设置）、v5 字段、新公司页 6 tab 数据/操作、12 司机、车头多辆、挂车 3 类、18 货类、公司承运单池、游戏时钟 1:12、司机真出车/自动接单/趟结/技能、账本、车库容量、技术升级迁移、进行中合同恢复字段、`ShanhaiExplore.*`（20 地标/重庆 RoadTarget=5/StopTarget=12/cq_branches）。
- 旧 UI 入口清理与数据接线：`ShanhaiAutoGameplay.cpp` 大幅改动（旧 M3 禁用、市场 churn/回车库刷新、借还款命中、Slots/Company 输入、Guide/Facility/Nav 字段等）；已编译。
- **待补/待测**：`slots`/`company` 自动脚本分支尚未实现（`IsGameplayAutoScript` 有名字，但 `UpdateAutoGameplay` 没有分支 → 运行空转；当前已停）；旧 `market/explore/career/multistop` 未回归；`company` 资金/司机出车结算脚本未跑；旧 M3 入口是否全部不可达需实跑。

### UI（company-ui）
- `m5-ui-tour.log`（13:40–13:41）18 张截图 + `[GC][ui] RESULT: ALL PASS`；`m5-ui-build-5` Succeeded。
- 已画：3 槽存档页、新建槽、6 tab 公司页（含财务/账本/12 司机/车头/挂车）、4 tab 市场（自有挂车/18 货类/挂车限制）、成就 35 项、公司确认弹窗、引导卡、设施面板、导航 HUD/全屏地图/筛选。
- **已知视觉/脚本问题（company-ui+career 在修）**：
  - 实拍错位：`03` 实际是车头而非总览、`06` 实际是财务而非司机、`14` 实际是设施而非引导、`15` 是引导+HUD、`16`/`17`/`18` 都是地图。根因异步 `RequestScreenshot` 与切页同帧；career 已重写等待步骤，待重跑。
  - 财务 tab 顶排金额卡与“车库与容量/山海车库 Lv.2”重叠；需下移车库列表/压缩卡片。
  - 自有挂车 tab 初始残留“钢材卷板”筛选导致 0 条（有 8 条）；`EnterMarket` 已改重置 `MarketCargo=0`，待重拍验证。
  - 车头/司机文字截断（“渝A·…”）可接受但尽量完整。
  - `m5-ui-tour` 的 82,500/88,888 是测试档；最终截图需标注隔离测试数据或用干净新档。

### 世界 / 高程 / 支路 / 导航（world-nav-core）
- 高程剖面（重庆 30–60 m；西安/成都 0–10 m）、4 条重庆支路（各 ~2.2–2.5 km，+8–10 km、T 口/信号灯/POI/新停靠）、`ShanhaiNav.*`（146 节点/298 边、A*/Dijkstra、多途经点 DP 排序、偏离重算、Guidance）、`ShanhaiNavUI.*`、`-ShanhaiScript=nav` 已写入并编译。
- 首轮 `chongqing` 实拍 17 张（`ue-wc-chongqing-01..17`，13:28）证明高程/支路/新机位生效；后修 Box 类 Zc 未加 EAt（灯杆/人行道/信号灯沉到 z=0）、支路补草带/前场/树移位。
- **问题与状态**：
  - 首轮 `wc-nav1.log` 空转根因：`UpdateWorldAuto` 的 `bWorldScript` 闸门漏 `nav` → 已修（`AutoName=="nav"`）并在 `nav-build4` 编译；**待重跑** `wc-nav2` 验证 `[Nav][Test]`/A*/Dijkstra/偏离重算/到达/高程点/多途经点，并拍 `ue-wc-nav-*`、`ue-wc-elev-*`。
  - 第二轮 `chongqing`（修 Box EAt 后）待跑，需完整 33 张 + 断言 + `WorldElevation`/支路/POI 统计。
  - 支路路口观感（支路偏暗/无标线）已定位并修，待重拍确认。
  - 美术顺序：主干道 20+ km 与支路已生成；高程需要继续检查建筑/树/河岸/停靠贴地、倒影等。

### 天气 / 昼夜 / 雨刷（weather-time）
- `ShanhaiWeather.*` 纯模型/运行时、`ShanhaiAuto.cpp -ShanhaiScript=weather`、材质/贴图（`M_RoadWeather/M_RainStreak/M_WindshieldRain/M_CityGlowWeather` + 贴图）已落盘并编译；27 项自测（太阳/月光/时段/湿度/夜景/曲线）PASS。
- `weather-run3.log`（13:56–13:58）已真正生效：16 张图 time/kind/太阳/夜晚正确；`07:00 晴/雨/雾` HUD 正常；雨可见湿路反光、浅积水斑、整体变暗；夜景/车灯/灯光亮起；`SSR=1`；`cockpit-rain` 已挂雨刷/雨痕组件。
- **待修**：所有雨镜头 `ok=0`、`drops=0`（雨丝粒子未显示/未计数）；第一人称雨刷 `sweeps=0`、雨痕不明显（`cockpit-rain-noon` 看不到雨丝/雨痕/明显雨刷）。weather-time 已收到：修发射器可见性、雨刷摆动、雨痕；重跑后 16 张 `ok=1`。目前 15/16 张实拍暂不能作为最终证据。另需核对 09 fog/12 night fog 实际图是否够雾。

### 车模 / 挂车素材（truck-source）
- 已下载并解压到 `artifacts/m5_assets/raw/`：Scania R440（CC BY 4.0，204,832 tris，13.9MB zip→10.8MB GLB；作者 r34maxpro；含内饰但仅 Object_* 白塑料仪表/方向盘/座，无发光屏/Console/中控/顶置，**不如现有自建驾驶室内饰**）、Semi Trailer（NoblecatSoft 冷藏 184k tris）、Flatbed Trailer（Arsen Ismailov 14k tris）、Truck Trailer FREE（NLM 637k→89k）、Shacman X6000（mormphy，212k tris，无贴图）。
- `docs/M5_TRUCK_ASSET_PLAN.md` 已写；`artifacts/m5_assets/previews/` 有大量预览；`variants/` 有 Plan B 三挂车（山海涂装：box/reefer/flatbed，同现 trailer 契约，≤1024 贴图）；`prepared/` 有 CC-BY 三挂车 + Scania 外观 + contracts。**许可署名文本在计划 §9**。
- 结论：Scania 只能当外观；内饰用现有 `cab_interior`。**Plan B 三挂车可直接集成**；`variant` 挂着 WHEEL_trailer 节点，原 CC-BY 挂车轮子烘焙（静态）。truck-source 正做国产 Shacman 蓝涂装 `prepared/shacman_tractor.glb`（约 14:15–14:25）与最终清单；需判断用 Shacman/Scania 外观替换自建车头（第一人称仍用自建完整内饰）。
- 发现现网 bug：`ShanhaiTruck.cpp:348` TrailerRoot Z=`HG+Idle` 而 trailer 根在离地 1.36m 牵引销 → 下沉 1.36m。已交 `truck-visual` 修 + 三挂车按类型切换 + P1 外观。

### 车辆外观集成（truck-visual）
- 13:57 claim task-6；计划：修 TrailerRoot +136cm、导入 Plan B 三挂车、按 `CurrentTrailerType` 切换、无挂车隐藏、随坡度俯仰、`-ShanhaiScript=truck` 三挂车+第一人称回归实拍；截图拟 `ue-truck-*`（归档编号待定，建议 178+）。等锁/等 Shacman。尚未写码/构建。
- 另：weather 16 图里已经看到 Plan B 冷链挂车（“SH-0427 12.4t −18℃”）挂在新位置——可能 truck-visual 已导入或素材更新；需核对 `public/models/truck/trailer.glb`/imported 状态。

## 2. 关键待办顺序
1. weather-time：修 `drops=0`/`sweeps=0` + 雨痕 → 重跑 → 16 张全部 `ok=1`；提供最终日志。
2. world-nav-core：取锁跑 `nav` → 修任何 FAIL；跑完整 `chongqing`；提供 `[Nav][Test]`/`[World][Assert]`/截图/log。
3. career-company：补 `slots`/`company` 自动脚本分支；重跑 `ui`（等 company-ui 修财务重叠/重拍）、旧 `market/explore/career/multistop` 回归；确认旧 M3 不可达、20 地标、v4→槽1 迁移、进行中恢复、12 司机/真出车结算。
4. company-ui：修财务 tab 重叠、标签/镜头顺序、文件命名、市场筛选后重拍。查看公司/司机/车头/挂车/账本/设施/引导/导航界面细查文字重叠/截断。
5. truck-visual/truck-source：完成挂车高度+三挂车接入；Shacman/Scania 外观方案二选一（建议国产 Shacman 外观 + 当前完整内饰；若来不及如实报告）；跑 `truck`/`cockpit`/`world` 实拍。
6. lead：整合后全量构建；更新 README/CHANGELOG/GAMEPLAY/新文档；截图归档 `docs/screenshots/`（新编号 178+）；bench 6 组（High ≥60/1%low≥30/p99≤40；Med≥90；Low≥120）；r28 Dev+Shipping 打包/verify_brand/冒烟；git commit/push（若 github 仍超时则记录并重试）；最终缺口清单（不谎报）。

## 3. 尚未开始 / 风险
- r28 Dev/Shipping 打包、verify_brand、Shipping 冒烟、bench 复测、16:9 物料、人工 QA：未开始。
- 文档 README/CHANGELOG 等更新：未开始。
- 高通/雨天/三挂车性能：未测。
- 真实写实牵引车替换：素材内饰不达标；若采用 Shacman 外观需 UI/第一人称/后视镜/雨刷联调；时间紧则先交付 Plan B 挂车 + 说明外观替换缺口（用户要求不得谎报）。
- git push 之前已超时；本地 commit 需等全部验收后打包前再做。
