# 更新日志 / Changelog — M5

> **项目**：《山海之间 · 中国公路模拟》 / *Shanhai Between: China Trucking*（暂定英文名）｜ Windows PC · Unreal Engine 5.9 原生版
> **当前条目**：**M5.3 驾驶室仪表台重排（0.10.3）** + M5.2 缺口收尾（0.10.2） + M5.1 第一人称视野优化（0.10.1） + M5「联运公司 2.0 + 路网/驾驶真实化」（0.10.0）——**非商业原型，未发布、暂不售卖；No-Go 未达可上架** ｜ 版本号：**0.10.3**（`DefaultGame.ini ProjectVersion=0.10.3`）
> **事实基线**：M5（0.10.0）`f8b042a` + `5a73443` + `1944084`；M5.1（0.10.1）`37eef5d` + `0cc640a`；M5.2（0.10.2）`fc970ec` + `eea00de`（r30 打包并推送）；**0.10.3（M5.3）改动/证据/r31 打包/commit/push 见下方 M5.3 条目、[`M5_COCKPIT_LAYOUT.md`](M5_COCKPIT_LAYOUT.md)、[`M5_ACCEPTANCE.md`](M5_ACCEPTANCE.md) §10；精确提交号以 `git log` 为准**。
> **口径**：只有已进入源码/仓库、并有实跑或审计证据的内容才写「已完成」。0.10.3 只重排 First person 驾驶室内饰（仪表台/仪表罩/仪表屏/方向盘/转向柱下移或缩小），相机与玩法不变；**自动 T 口 61.5° 物理转向、多站进行中设施面板 E、人工 QA、16:9 物料、可上架合规仍未做**。**当前为 No-Go（0.10.3 非商业原型，未达可上架；暂不售卖）**。
> **旧版**：M4（0.9.0）完整条目保留在下方；M3 及以前（0.9.0 RC，山海城 / 山路 / 高速 / 海岸 / 运河 + Web 原型）历史见 git tag **`legacy-shanhai-r25`**（`95d1ac3`）与 [`docs/legacy/CHANGELOG.md`](legacy/CHANGELOG.md)。

---

## M5.3 — 驾驶室仪表台重排：仪表盘不再挡视野（**0.10.3 原型版** · 2026-12-22 深夜）

**触发**：用户看 0.10.1 的 ETS2 对比图后直指「你抄了个啥，你这个仪表盘把视野都挡完了」。

- **诊断**：0.10.1 只抬了眼点/扩大 FOV，没查内饰几何相对眼点的高度。GLB 实测：仪表罩顶 `z=2.80`、仪表屏顶 `z=2.70`、方向盘顶 `z=2.74`，而眼点 `z=2.78`——仪表罩和轮盘正好压在地平线上（屏幕 y≈418/500），前窗开放区仅约 308 px（34% 高）；问题在**仪表台/仪表罩/方向盘太高**，不是相机。
- **改动**（`ShanhaiWorldGen.cpp`，不改 GLB、不改相机）：仪表台/饰条/7 出风口/启动键 **−18 cm**；仪表罩 **−22 cm**；仪表屏 **−19 cm**（相对罩上提 3 cm）；转向柱 **−14 cm** 并挂入轮盘 pivot；方向盘枢轴 `(58,271,248.5)→(58,271,234.5)` 即 **−14 cm** 且缩放 **0.84×**（52→43.7 cm）。共 12 个模块，启动日志逐项打印。First person 专用内饰；Chase/外景/后视镜/相机（`(58,195,278)` / FOV 96° / −2.5°）/F4 范围/UI/天气全不变。
- **效果（同机位 12:00 晴）**：顶棚带仍约 12%；仪表罩顶 y≈418→**530**（46%→59%）；轮盘顶 y≈500–525→**585–600**（56–58%→65–67%）；前窗开放区 308→**420 px（34%→47%）**；道路/楼群/天空成为主体，数字仪表（33 km/h、D4、里程、油耗）仍在轮盘内可读；方向盘宽约 460→385 px。与 ETS2 s04 对比：仪表罩/轮盘顶均落到 59–67% 区间，ETS2 约 58–66%；轮盘仍比 ETS2 略大（27% vs 20% 宽），左镜壳仍偏宽（已知取舍）。
- **验证（0.10.3 开发构建）**：`cockpit` 3 图（`artifact/ue/ue-wc-fp-01..03`）；`truck` **ALL PASS**（11 图，failures=0，cockpit regression PASS）；`weather` **ALL PASS**（16 图，雨刷/雨痕/湿路正常）。旧 0.10.1 图保留为 `m5-fp/04a,05a,06a,15a`；`10/11/12` 对比图重制；`m5-truck` 11 图、`m5-weather` 16 图刷新为 0.10.3。
- **r31 打包/校验/冒烟**：Dev `artifacts\package_r31_dev\Windows` **55 文件 / 2,689,719,416 B = 2,565.1 MiB**（BuildCookRun 202.50 s，brand 0.10.3 2/2 OK；根启动器 `cockpit` 冒烟 exit=0、3 图，日志确认 12 模块下移与 0.84× pivot，图归档 `m5-fp/04b–06b`）；Shipping `artifacts\package_r31_ship\Windows` **39 文件 / 2,467,541,784 B = 2,353.2 MiB**（220.01 s，brand 0.10.3 2/2 OK；`world` 冒烟首跑仅 5 图即 exit=0、无外部日志原因未确认，复跑 **15 图 exit=0**）；冒烟产物已清，旧 r30/r29/r28/r27/r26 保留。**commit/push**：0.10.3 改动/证据已提交并推送 `origin/main`（提交号见 `git log` / 最终答复）。

---

## M5.2 — 缺口收尾：天气锁设置 / 设施 E 入口 / 司机在途地图 / 雨雾 bench（**0.10.2 原型版** · 2026-12-22 夜）

**触发**：0.10.1 第一人称优化交付后，按目标继续收尾 M5 记录在案的缺口（[`M5_SETTINGS_FACILITY.md`](M5_SETTINGS_FACILITY.md)）。

- **设置页天气锁定 UI**（关闭「无天气锁设置入口」）：O 设置面板扩为 5 行；第 3 行「天气锁定」4 药丸 自动/晴/雨/雾，`A/D`/点击循环；写 `Career.WeatherMode`（-1/0/1/2）并随当前存档槽落盘；即时驱动天气运行时。设置卡片/行高/药丸命中重排；画质/音量/说明行保持不变。
- **货运站/仓库/门店生产 E 入口**（关闭「面板仅 service/depot」）：`FindFacilityPoiAtTruck(bool bIncludeStops)` 支持 pickup/delivery；普通驾驶低速（<1.8m/s）按 E 打开 kind=1 设施面板（接公司单/刷新当地货源/进入货运市场）；在卸货泊位 `bCanInteract` 时额外显示可用「交付并结算本趟」（`FinishRun`）；多站合同进行中 E 仍专用于装卸，回归 `multistop` ALL PASS。
- **司机在途路线/动态位置入全屏地图**（关闭「司机只显示在卡片」）：对 `DriverStates` 已雇且在途（`DepartMin≤GameMinutes<ArriveMin`）的司机，解析 Origin/Dest 到路网节点，`PlanRoute` A* 得真实道路折线（按 O→D 缓存），按游戏时钟进度沿折线插值出动态圆点；绘制蓝色路线、脉冲司机点、中文司机名标签与左下「在途司机 N」图例；规划失败时退回直线弦+进度点。`ui` 重跑 18 图 ALL PASS，地图截图显示林师傅（西安）/周师傅（重庆）与「在途司机 2」。
- **雨态/雾态三档 bench**（关闭「只有晴态 bench」）：`-ShanhaiBenchWeather=clear|rain|fog`，固定 16:30；非晴态 warm-up 7.5s、标签 `scene/preset/weather/runN`、BUILD 日志带 weather/mode；退出清 debug。**雨态 12/12 PASS**（High avg 105.9–116.9、1%low 79.9–92.9、p99≤10.59ms；Med 145.8–152.5；Low 179.8–190.6）；**雾态 12/12 PASS**（High avg 106.3–118.8、1%low 80.2–90.5、p99≤10.62ms；Med 151.4–153.9；Low 191.1–197.8）；运行时日志确认 rainDrops=1400、雨滴/玻璃材质与 SSR 档位切换。
- **新验证脚本 `settings`**：10/10 PASS（天气自动→晴→雨→雾→自动；说明/图例/面板行）；5 张截图 `docs/screenshots/m5-settings/`；`ui`/`slots`/`company`/`multistop`/`career`/`market`/`explore` 旧脚本全部 `ALL PASS`。
- **r30 打包/校验/冒烟**：**Dev** `artifacts\package_r30_dev\Windows` 55 文件 / 2,689,716,856 B = 2,565.1 MiB（BuildCookRun 281.95 s，brand 0.10.2 2/2 OK，`settings` 冒烟 10/10 PASS + 5 图）；**Shipping** `artifacts\package_r30_ship\Windows` 39 文件 / 2,467,540,760 B = 2,353.2 MiB（276.57 s，brand 0.10.2 2/2 OK，`world` 冒烟 exit=0 15 图）；冒烟产物已清，旧 r29/r28/r27/r26 保留。**commit/push**：0.10.2 源码/文档/截图/日志已提交并推送 `origin/main`（提交号见 `git log` / 最终答复）。

---

## M5.1 — 第一人称视野优化（**0.10.1 原型版** · 2026-12-22）

**触发**：用户反馈「目前我看的是第一人称视角，视野还是不够开阔，搜点欧卡2的第一视角图片来对比一下」。

- **参考**：抓取 ETS2 官方 Steam 截图（DAF 雨天第一人称 `s04`、左看后视镜 `s35`、商店 highway `ss_6acc`），归档 [`docs/refs/m5_first_person/`](refs/m5_first_person/SOURCES.md)（SCS Software 版权，仅内部构图对照、不入游戏/包）；提炼指标：顶棚遮挡 ≤15–20%、挡风玻璃/道路占 50%+、轮盘顶在下 1/3、实体镜侧边可见、眼点远离顶棚。
- **诊断**：0.10.0 眼点 `(40,150,290)` 距顶棚底约 10 cm、距挡风玻璃约 1.5 m；顶棚/遮阳板下沿约 y=290/900（32%），前窗中心只露约 260 px（29%）；A 柱贴近中心。
- **改动**：默认眼点 `(58,195,278)`（沿驾驶员线 X+18、前移 +45、下移 −12 cm）；水平 FOV **96°**；俯仰 −2.5° 不变；实体后视镜重调 左 `(150,330,263)` / 右 `(−128,390,263)` 与镜臂、DriverEye(58,195,278)；F4 范围扩为 FOV 55–105 / Forward −35…25 / Height −18…12 / Lateral ±20；重置文案修正为 FOV 96°/默认坐姿/−2.5°；旧 `shanhai_cockpit.txt`（无 `Layout=2`）一次性重置座位字段、保留 Volume；`cockpit` 脚本固定 12:00 晴。第三人称 Chase/Close、世界、天气逻辑不改。
- **结果**：顶棚遮挡 **32%→10%**（约 290→90 px）；前窗/外景中心可见区约 **29%→40%**（y≈90–450），两侧门窗打开；A 柱外移、轮盘居中；左镜完整在画（x≈130–250），右镜贴右缘部分入画（可右键拖动）。
- **验证**：`fp-final-truck2.log` **ALL PASS**（11 图，cockpit regression interior=1 exteriorHidden=1 mirrorPods=1 trailerVisibleInMirrors=1）；`weather-run7.log` **ALL PASS**（16 图；cockpit rain wiper `sweeps=2 angleA=1.02 angleB=0.38 moved=1`）；`cockpit` 3 图（晴 12:00）；旧 Layout 迁移 `fp-legacy-cockpit.log` → `Layout=0 Fov=96 ... (eye 58,195,278)`。未重跑 `chongqing`/`bench`/`ui`（未触及其路径，见 M5_FIRST_PERSON §5）。
- **证据**：`docs/screenshots/m5-fp/` 19 文件（ETS2 参考 2、旧默认 3 含 r27 旧眼位 `01b-before-r27-fp.png`、新默认/雨战 6、对比图 3、日志 5 含 `pkg-r29-dev-smoke.log`）；同步更新 `m5-truck/07-cockpit-first.png`、`m5-weather/13–15`（run7）。对比图 `10-compare-before-vs-after.png`、`11-compare-ets2-vs-after.png`、`12-compare-before-vs-after-rain.png`。
- **r29 打包/校验/冒烟**：**Dev** `artifacts\package_r29_dev\Windows` — 55 文件 / 2,689,698,424 B = 2,565.1 MiB（BuildCookRun 293.87 s）；`verify-r29-dev.log` brand **0.10.1 2/2 OK**；根启动器 `cockpit` 冒烟 **3 图**（`pkg-r29-dev-smoke.log`，0 Fatal/Assertion，新 FOV 12:00 晴）→ 清理后恢复 55 文件。**Shipping** `artifacts\package_r29_ship\Windows` — 39 文件 / 2,467,526,424 B = 2,353.2 MiB（BuildCookRun 242.39 s）；`verify-r29-ship.log` brand **0.10.1 2/2 OK**；`Shanhai-Win64-Shipping.exe -ShanhaiScript=world` 冒烟 **exit=0、15 图** → 清理后恢复 39 文件。日志归档 `docs/screenshots/m5-regression/pkg-r29-*.log`、`verify-r29-*.log`。旧 r28/r27/r26 包保留。
- **commit/push**：0.10.1 源码/文档/对比图/包日志已提交并推送 `origin/main`（提交号见 `git log` 顶部两条）；包内未重携 README/CREDITS（与 0.10.0 同口径，许可文件随包；商业发行前需重打并复核）。

---

## M5 — 联运公司 2.0 + 路网/驾驶真实化（**0.10.0 原型版** · 2026-12-22）

**主题**：把「车库经营」升级成**联运公司 2.0**（3 存档槽 v5 / 12 司机真出车 / 公司承运单池 / 6-tab 公司页 / 账本 / 4 牵引车头 + 3 挂车 + 18 货类 + 自有挂车市场），并把世界与驾驶真实化（重庆 4 支路 + 全局高程 / A*/Dijkstra 自由导航 / 1:12 时钟 + 真实昼夜 + 晴雨雾 + 雨刷 + 湿路积水 / 服务区休整 / 设施交互 / 5 步引导 / 36 成就 / 20 地标口径）。旧 r27 Dev 包不含 M5；新包为 **r28**。

**版本 / 状态（2026-12-22）**：`DefaultGame.ini ProjectVersion=0.10.0`；**r28 Dev + Shipping 均已打包、verify_brand 0.10.0 2/2 OK、冒烟通过**（Dev 55 文件/2,565.1 MiB；Shipping 39 文件/2,353.2 MiB）；bench 干态 12/12 PASS；commit/push 以仓库最终记录为准。逐项验收/日志/缺口见 [`M5_ACCEPTANCE.md`](M5_ACCEPTANCE.md)、玩家说明 [`M5_GAMEPLAY.md`](M5_GAMEPLAY.md)、署名 [`CREDITS.md`](CREDITS.md)。**仍为 0.10.0 非商业原型，No-Go（未达可上架；暂不售卖）**。

### 新增功能

- **存档槽 + v5**：3 个本地槽（新建/读取/重命名/删除/恢复备份/另存为/继续本趟）；每槽独立公司/车头/挂车/司机/单池/探索/成就/市场/时钟/天气种子（设置与键位全局共享）；每槽 3 份滚动备份 + 原子写入 + 损坏自动回退；**旧 v4 自动升级进槽 1**（资金/等级/探索/成就/已雇司机/车库/贷款/旧三项升级保留；旧车→牵引车头；补发旧厢式挂车；不重置进度）；v1–v3 只归档不迁移；中途合同快照与「继续本趟 / 放弃回车库」；30 秒保底自动保存。
- **联运公司 2.0（6 tab）**：总览 / 车头 / 挂车 / 司机 / 财务 / 账本；替换旧 + 新两套 Garage；**彻底下线旧 M3 Hub / Contract Board / 旧 R 地图 / 旧 A·Tab 账本 / 旧 Z·X·C·V·B 投资入口**（旧字段保留兼容读）。车库 3 城 Lv1/2/3 = 1/2/3 车头位 + 司机位（3 城满级 9）；4 款车头可买多辆（独立车牌/归属/状态/车况/里程/二手残值/调拨/主车）；3 型挂车自由买；12 名司机（最多 9 名在岗）。
- **司机真出车**：12 名司机各有初始技能/招聘费/工资基数/默认区域；三技能 0–5（安全降货损/异常、守时缩在途、商务提运费），出车得经验升级并给最低项 +1；按区域/货类偏好/可用公司单自动匹配，在途按游戏小时（20–30 km ≈ 1.5–3 游戏小时），到达自动结算：净利 = 实收 − 工资（工资 = 基数 + 每 km，按等级加成），不出车不发工资；到达自动接下一单；`DriverTripsTotal`/账本/货类计数/技能/车辆里程与车况联动；旧被动 `DriverIncome` 废弃。
- **公司承运单池**：每城 4 通用 + 2 专线，走廊 3 通用 + 2 专线（全池 23 条，硬保底 ≥12 可用）；按 18 货类/区域/时间生成，过期补位/跨日重生成；玩家可从总览接单（预留，司机不抢）；每日/特色合同仍玩家专属；司机优先专线并按运费/门槛/挂车匹配自动派单。
- **18 货类 + 自有挂车市场**：旧 12 类 + 钢材卷板、水泥预制件、玻璃幕墙、快递包裹、大家电、时令水果；市场新增第 4 tab「自有挂车」（8 条专线，按已拥有挂车类型生成，报酬 ×1.35、时限 ×0.8，当前挂车不匹配禁接）；完成/回车库/刷新落盘与补位修复；18 货类筛选与挂车匹配提示。
- **写实牵引车 + 三挂车**：国产 **Shacman X6000 4×2**（CC BY 4.0，mormphy；转轴/缩放/拆 4 轮/藏蓝山海漆/新绘门贴与徽标/删原厂字标；207,261 tris）；第一人称继续项目自建完整 `cab_interior`；项目原创 Plan B 三挂车（box 厢式 / reefer 冷藏 / flatbed 平板，按当前挂车类型切换）；挂车 `TrailerRoot` +136 cm 鞍座高度修复、坡度俯仰；4 车头运行时 MID 涂装：海蓝/赤橙/青绿/玄铁；`Chase` 改左后 3/4 整车追尾（车头 + 挂车前 ~10 m + 前方路同框）。
- **世界 / 高程 / 重庆 4 支路**：全局高程（沿路弧长剖面，道路/路肩/建筑/树/停靠/服务区/河岸/桥隧随 Z 落位）——重庆 8.0–62.0 m（relief 54.0 m）、西安 3.2–9.2 m（6.0 m）、成都 2.2–9.0 m（6.8 m）；重庆 4 条可驾驶支路/环线：渝北空港物流园、观音桥—九街、南滨路—海棠溪、磁器口—沙坪坝，合计 9.87 km、6 个信号交叉口、8 个支路停靠点/POI、211 栋/1068 树；探索目标扩为重庆 5 路/12 停靠。
- **A*/Dijkstra 自由导航**：`ShanhaiNav.*` 路网 146 节点/298 边、135 个目的地（城市/地标/停靠/支路/走廊）；A* = Dijkstra 6/6 同值；多途经点排序（Held-Karp DP / 最近邻+2-opt）；偏离 >28 m / 0.55 s 自动重算；HUD 转向指引 + 剩余里程/时间 + 全屏路网地图（`V`，已探索高亮/筛选/设为导航/追加途经/清除）；到达 <14 m 提示。
- **1:12 时钟 / 昼夜 / 天气 / 雨刷**：新档 07:00、1 现实分钟 = 12 游戏分钟，市场/每日/司机/在途统一游戏时钟（菜单/公司/市场/设置/地图/设施面板暂停）；真实太阳高度/色温/月光/天光/夜景灯光（`T` 不再切时段）；晴/雨/雾按种子+游戏日确定性变化（每天 1–2 次，新档 Day0 07:00 必晴）；雨丝（High 1400/Med 900/Low 600）+ 湿路/浅积水/SSR（High/Med，Low 关）+ 冷灰雾；第一人称雨刷（2.1 s）+ 玻璃雨痕。
- **设施 / 引导 / 成就 / 地标**：服务区休整 +1h/+6h/到次日 06:00（在途司机照常结算）；服务区/车库设施面板（`E`）；公司起步 5 步引导（`G` 收起，旧档不触发）；**36 成就**（旧 23 + 新 12 + 重庆四支路；`all_routes` 改四区域可达口径）；**20 官方地标口径**（含临潼兵马俑；城市断言仍 6/5/8），旧档按 20 重判。
- **旧三项升级并轨**：旧 `UpPower/UpTank/UpComfort` 迁入公司页「技术升级」（动力 +8%/级、节油 −10%/级、洁净 +8%/级；¥6k/10k/16k，单源生效、不再双轨）；旧 `WeatherBonus` 废弃；仓库/借还款命中修复；市场 churn/补位/落盘与 Explore 生产入口接线。
- **文档**：README 更新为 M5 当前阶段 + 历史 M4；新增 [`M5_GAMEPLAY.md`](M5_GAMEPLAY.md)、[`CREDITS.md`](CREDITS.md)；规格/验收 [`M5_SPEC.md`](M5_SPEC.md)、[`M5_ACCEPTANCE.md`](M5_ACCEPTANCE.md)、`M5_*_SPEC.md` 等。

### 实跑结果（2026-12-22；0 Fatal / Assertion / Ensure / Save failed）

| 脚本 / 项 | 证据 | 结果 |
|---|---|---|
| 3 槽存档 + 迁移 | `m5-slots.log`（14:30） | ✅ **ALL PASS**（3 槽/备份/损坏恢复/另存/重命名/删除/恢复/全局设置/v3 不迁移/v4→槽 1） |
| 联运公司 2.0 | `m5-company.log`（14:38） | ✅ **ALL PASS，73 PASS / 0 FAIL**（时钟 420→432、v4→v5、司机出车净结、公司池、自有挂车、18 货类、36 成就、技术升级、车库/贷款、Resume） |
| UI 18 屏 | `m5-ui.log`（14:12） | ✅ **18 图 ALL PASS**（`docs/screenshots/m5-ui/`） |
| 旧玩法回归 | `m5-old-{career,explore,market,multistop}.log` | ✅ **4/4 ALL PASS**（18 张回归图在 `docs/screenshots/m5-regression/`） |
| 天气/昼夜/雨刷 | `weather-run6.log`（15:56，最终 DLL） | ✅ **16 图 ALL PASS**；27/27 自测；drops=1400、wet=1、ssr=1；雨刷两相位 1.02→0.45、sweeps>0；`docs/screenshots/m5-weather/` |
| 车头/三挂车外观 | `truck-run.log`（14:54） | ✅ **ALL PASS（failures=0），11 图**；Shacman + 自建驾驶室 + 3 挂车 + 4 涂装；root−road 136.0 cm、坡道 1.81°；`docs/screenshots/m5-truck/`（12 图含 05b 对比） |
| 导航/支路 | `wc-nav9.log`（15:43） | ✅ 自测 0 failures；**nav 8 图 + elev 4 图**；146 节点/298 边；A*=Dijkstra 6/6；多途经点 24.85 km vs 37.35 km；偏航 1620→880 m；探索 6.04 km；**21690 岔口 61.5° 左转未自动化（手测项）** |
| 重庆全量 | `wc-chongqing-nav3.log`（15:51） | ✅ 33 图；`PASS (XL-A)` 23.27 km/8 区/593 栋/6 地标/35 停靠；`PASS (M5 elevation)` 8.0–62.0 m（54.0 m）；`PASS (M5 branches)` 4/4、9.87 km、6 信号、8 POI、8 stops、211 栋/1068 树 |
| 西安 / 成都 / 走廊 | `m5-xian.log` / `m5-chengdu.log` / `m5-corridor.log` | ✅ 西安 `PASS (XL-A)` 24.77 km/556 栋/5 地标/32 停靠/relief 6.0 m（13 图）；成都 `PASS (XL-A)` 26.89 km/642 栋/8 地标/32 停靠/relief 6.8 m（16 图）；走廊 `PASS (full corridor)`（14 图）；43 张回归图在 `docs/screenshots/m5-world/regression/` |
| bench（干态/晴，16:30） | `m5-bench.log`（16:14）；[`M5_ACCEPTANCE.md`](M5_ACCEPTANCE.md) §3 | ✅ **12/12 PASS**：High avg 98.3–107.7 / 1% low 63.6–94.8 / p99 10.35–12.77 ms；Medium 131.6–138.5；Low 161.3–174.4；**雨态/雾态未单独 bench** |
| 截图 | `docs/screenshots/m5-*/` | ✅ 6 目录 **161 张 1440×900 PNG**（m5-ui 18 / m5-weather 16 / m5-truck 12 / m5-company 9 / m5-regression 18 / m5-world 88） |

### 打包结果

- **r28 结果**：**Dev 已过** — 55 文件 / 2,565.1 MiB；`verify_brand` 品牌 0.10.0 **2/2 OK**（`pkg-r28-dev.log`、`verify-r28-dev.log`）；根启动器 `chongqing` 冒烟 → `PASS (XL-A)` + `PASS (M5 elevation)` + `PASS (M5 branches)`，33 图（`pkg-r28-dev-smoke.log`）。**Shipping 已过** — 39 文件 / 2,353.2 MiB（构建 4m31s）；`verify_brand` 品牌 0.10.0 **2/2 OK**（`verify-r28-ship.log`）；根启动器 `world` 冒烟跑完 15 图（菜单 3 + 三城 + 走廊 + journey 抵西安）。两包冒烟产物已清理，包内 55/39 文件。commit/push 最终以仓库记录为准。详见 [`M5_ACCEPTANCE.md`](M5_ACCEPTANCE.md) §6。
- 历史：r27 Dev（不含 M5）、r26 Dev/Shipping（M4 0.9.0）保留；旧 r25 产物已清，可从 `legacy-shanhai-r25` 重建。

### 已知缺口 / 限制（如实）

- **未做/待收尾**：雨态/雾态 × 三档正式 bench（仅有 `weather-run6` 功能/画面验证）；人工 QA、16:9 物料、可上架合规（安装器/签名/商店图/Key Art/Press Kit/Win10 干净机）。
- **范围**：单机原型，无在线联运；无油费/维修/疲劳/生存；无英文 UI/手柄。
- **车头/内饰**：写实外观为国产 Shacman（CC BY 4.0，须署名）；内饰仍项目自建完整驾驶室（Scania 内饰不达标未用，外观亦未采用）；4 车头同外观不同涂装；源模型残留中文车牌/小铭牌/被覆盖的原厂圆标，商业发行前需清标/换牌。
- **Chase**：左后 3/4；挂车比车头高，正后被挡；挂车尾 ~3 m 出画；`Close` 可见全车头+挂车；无正前脸机位。
- **天气观感**：雨丝偏细白线/白点（相机空间 quad，非 Niagara）；玻璃雨痕偏白偏亮；无落地水花/车身流挂/车轮水花/雨声雷声；SSR 仅 High/Medium 首雨开启；16 图仅重庆解放碑一个机位。
- **自动 T 口转向未自动化**：21690 岔口 61.5° 左转列为手测项；脚本入口重置上支路后完成支路驾驶/到站/偏航重算。
- **设施/司机位置**：`E` 设施面板生产入口只接服务区与车库；「货运站·仓库·门店」面板分支未接生产入口（到站装卸/交付仍走 M4 停靠 `E`）；司机动态位置未画在全屏地图（在总览/司机 tab 卡片显示）。
- **高程/支路/旧档**：高程为 1D 沿路剖面（无横坡/山坡网格/挡墙）；支路为两岔口间旁路环线；旧 v4 升级后按新目标重算（探索百分比下降、不丢进度），旧档不触发引导、不强制清退超容车头/司机；中文公司名 IME 未接；设置面板暂无天气锁定入口。
- **口径**：地标统一 20 个（含临潼兵马俑；城市断言 6/5/8）；旧三项升级已并入公司「技术升级」；旧 `WeatherBonus`/被动 `DriverIncome` 废弃；旧 M3 入口下线。**非商业原型、No-Go、暂不售卖**。

## 2026-12-22 反馈优化轮（M4 末期 · r27 Dev；不含 M5，历史）

- **中国地图**：主菜单换为 Natural Earth 公有领域数据烘焙的全国公路网（省界、河流、海岸线、三城节点、G65/G85 示意线路）+ 川渝陕区域放大图；点击地图城市/标签可选中并进入。图源/投影/限制见 [`FEEDBACK_OPTIMIZATION.md`](FEEDBACK_OPTIMIZATION.md) §1；G65/G85 为游戏路线示意，不是实测线形。
- **第一人称**：眼点前移 18 cm / 抬高 14 cm（保持左舵 +58 cm）；默认 FOV 86°、俯仰 −3.5°，F4 显示=实际；碰撞震动降低约 80%；后视镜改为贴屏两侧、避开 HUD 的小幅 4:3 实时镜面；新增 `-ShanhaiScript=cockpit` 截 3 张第一人称。
- **街景**：`BuildCityDepth` 增加第二排 CC0 楼、天际线、成组灌木/花境、小吃亭/垃圾桶，并以占地圆和地标视廊保护防压路压河；河带改 8 m 分段填岸/水面/堤岸（消除白洞）；移除整窗发光块；人行道加铺装缝、雨水篦子、路口盲道；行道树按组同树种。扫描茶铺 `S4_MarketHouse`（山海茶铺，13.15 MB / 210,572 tris）由既有 5 件 Megascans + 4 件扫描小道具拼装并导入（`docs/FAB_SCANS.md`、`public/models/scanned/SOURCES.md`）。
- **验证**：`wc-chongqing-feedback.log` / `wc-xian-feedback.log` / `wc-chengdu-feedback.log` 三城均 `PASS (XL-A)`；`feedback-round2-world.log` 15 图并走廊 PASS；`feedback-cockpit-final.log` 3 图；截图归档 `docs/screenshots/165–177`。**r27 Dev 包已打**（`artifacts/package_r27_dev`，55 文件 / 2,547.0 MiB，品牌 2/2 OK，根启动器 `-ShanhaiScript=cockpit` 冒烟 3 图且 `s4Registered=1`，`pkg-r27-dev-smoke.log`）。**未做**：r27 Shipping、bench 重测、16:9 物料、人工 QA；当前仍为 0.9.0 非商业原型（No-Go）。

## M4 — 连续世界重构（**0.9.0 原型版** · 2026-12-22）

**主题**：推倒 M3 的「场景切换式」山海城，重做为一个 **truck-only 的同一无缝连续 World**——重庆、西安、成都三城 + 渝陕（G65）、成渝（G85）两条城际走廊；同步重做地标复刻 SOP、玩法 v4（动态运单市场 / 每日挑战 / 多停靠 / 探索·mastery·23 成就 / 经营）与全新存档 v4。旧内容不迁移，归档到 `legacy-shanhai-r25`。

**最终状态（06:05 HKT）**：三城 XL-A 全部 `PASS (XL-A)`（路网/街区/楼数/塔/停靠/地标落位均达标，0 缺件）；两走廊扩容 `PASS (full corridor)`（渝陕 17.04 km / 成渝 16.38 km，`5f4b4ac`）；**19/19 地标条 lead 看图 PASS**（22 张 compare）；玩法 4 脚本 `RESULT: ALL PASS`；`docs/screenshots` **51 张**（114–164）；bench city 全过门槛、highway 扩容后复测（`wc-bench-highway-final.log`，17.04 km 布局）3 档 × 2 轮全过门槛；**r26 Dev/Shipping 打包 + `verify_brand`（各 2/2 OK）+ 新包冒烟均已通过**（Dev 55 文件/2,523.9 MiB；Shipping 39 文件/2,312.2 MiB；源 `5f4b4ac`+docs `091e718`）。**仍未完成（非阻断/发布前）**：16:9 商店物料、人工 QA、安装器/签名/法务、普通 Win10 干净机。README 已同步终版（`5b714e1`，05:55 HKT）。**仍为 0.9.0 非商业原型，No-Go（未达可上架；暂不售卖）**。

### ⚠️ 不兼容变更 / 移除

- **旧世界整体下线**：`4bf9f01` truck-only 连续世界——删除船 / 运河（`ShanhaiCanal.cpp`、船与运河资产/工具/UE 资产）、旧山海城（`ShanhaiCity.cpp`）、旧山路 / 高速 / 海岸 / 高速旧场景与旧菜单、旧自动脚本（`shots`/`cockpit`/`highway`/`weather`/`coast`/`city`/`cargo`/`cruise` 等）；`EShanhaiMode` 只剩 `Truck`。旧 M3 代码/内容完整留在 tag `legacy-shanhai-r25`（`95d1ac3`）。
- **去 Web 原型**：移除 Three.js r187 + TypeScript + Vite 版本的源码/依赖/脚本/构建产物（`6250f0d`、`9a79445`）。
- **存档 v4 不迁移**：旧 `version < 4` 存档（v1/v2/v3）自动归档为 `shanhai_career_legacy_v{1|2|3}.json` 后弃用，以全新 v4 新档开始（`¥17,156` 起步）；旧档不崩溃、不覆盖原文件；损坏档 `→ .corrupt`；合法 v4 `.bak` 可恢复。旧 `artifacts/ue/orig-save/` 原档保留不动。
- **旧 24 单 / 运河成就下线**：`canal_tea` 合同、`RouteCanal`、`canal_clean` 成就随运河移除；旧 23 单保留为 `LegacyContracts()` 仅作数据回归；旧 11 成就保留 + 新增 12 = **23 成就**。
- **旧 M3 发布文档归档**：`docs/STORE_PAGE.md`、`CHANGELOG.md`、`QA_CHECKLIST.md`、`RELEASE_CHECKLIST.md`、`RELEASE_MATERIALS.md`、`ROADMAP_V2.md`、`PERF_*`、`DESIGN_M3_CARGO.md`、`FONT_PLAN.md`、`CONTENT_PLAN.md` 等 13 份 M3 文档移入 `docs/legacy/`；旧截图 01–113 移除，新截图从 `docs/screenshots/114-…` 起。

### 连续世界与三城（最终）

- **同一 World 连续世界**（`0221732`、`0ec9444`、`e4911b2`、`4bf9f01`）：`ShanhaiWorld.*` + `ShanhaiWorldGen.cpp` 通用生成器 + 三城配方 `ShanhaiCityRecipe_{Chongqing,Xian,Chengdu}.inl` + `ShanhaiCorridors.inl`；单条 `TruckRoute` 由「A 城干道 + 城际走廊 + B 城入口干道」拼接，按 `Truck.S` 预建/卸载 zone（320 m 预建 / 离开 130 m 卸载），同一 `/Engine/Maps/Entry`，**无 LoadMap、无传送、无加载屏**；主菜单城市选择（重庆 / 西安 / 成都 / 两条城际线路 / 每日挑战 / 继续 / 车库 / 设置）。
- **三城 XL-A 最终实测（同一二进制 05:06/05:18 + 最终 inl；0 Fatal/Ensure/Save failed）**：

| 城市 | 路网 | 街区 | 建筑 | 塔 | 地标 | 停靠点 | 证据 |
|---|---|---|---|---|---|---|---|
| **重庆** | **23.27 km** | **8** | **616 栋**（246 扫描 + 370 mint） | 121 | 6（placed 6/6） | **35**（9 旧 + 26 新） | `cc-chongqing2.log`、`wc-chongqing-v3.log` 均 `PASS (XL-A)`（另 `cc-chongqing.log` 首跑 PENDING 仅因地标未导入） |
| **西安** | **24.77 km** | **8** | **556 栋**（147 扫描） | 98 | 5 城内（placed 5/5）+ 临潼兵马俑 | **32**（8 旧 + 24 新；`xa_linTong` 为走廊宿主） | `cx-xian2.log`、`cx-xian3.log` 均 `PASS (XL-A)`；最终源码 = 大雁塔 −62 版 `924f2b0`（revert `c1ed1e2`），与 `cx-xian3` 一致；`d577d0f` 冻结说明 |
| **成都** | **26.89 km** | **8** | **642 栋**（197 扫描） | 130 | 8（placed 8/8） | **32**（10 旧 + 22 新） | `cc-chengdu-final.log`、`cc-chengdu-final2.log` 均 `PASS (XL-A)` |

  - 每城 3 独有机制（数据/文案已入配方与特色单）：重庆 山城坡道 / 两江夜景急送 / 火锅生鲜冷链；西安 古城墙环线 / 文物易碎专运 / 文旅夜游线；成都 川西平原绿道环线 / 川味美食专送 / 熊猫文旅线。`docs/CITY_{CHONGQING,XIAN,CHENGDU}_M4.md` 记录路线/街区/地标/停靠/验收。
  - **走廊（`5f4b4ac`；`docs/CORRIDOR_M4.md`）**：渝陕 G65 **17.04 km**（17,043.5 m / 299 控制点 / 3 区；3 服务区：渝北/华蓥山/临潼；华蓥山隧道 260 m；嘉陵江特大桥 280 m；2 龙门架；临潼兵马俑地标位 S=13700 Lat=24；3 停靠）与成渝 G85 **16.38 km**（16,382.6 m / 287 控制点 / 3 区；2 服务区：大足/内江；缙云山隧道 260 m；沱江特大桥 280 m；2 龙门架；2 停靠）均 `PASS (full corridor)`；journey 合成 52,628.4 m / 17 zones。注：仍为 15–25 km「压缩连续走廊」（大回环/蛇形展线），成渝 minR≈97 m、渝陕 127 m；空域/高程/写实里程非测绘复刻。
  - 规模目标（`MULTICITY_MASTER_PLAN.md` §2 最终口径）：每城 ≥20 km、≥6 街区、250–650 栋、25–40 停靠点、地标 6/5/8；test 目标当前按 500–650 栋（重庆/成都）与 250–650（西安）执行。

### 地标复刻 SOP — **19/19 PASS**

- **SOP**（用户 2026-12-22 指定）：参考图（≥1–2，hero ≥3）→ 选扫描件/CC0 → `_plan.md` → Blender 拼装（贴图 ≤1024²、米制、底 z=0、+Y）→ `_review.md` 逐项 PASS/FAIL（FAIL 重做）→ `_compare.png` → README。审计 [`docs/landmark_refs/SOP_STATUS.md`](landmark_refs/SOP_STATUS.md)（lead 看图才计 PASS）。
- **最终：19/19 条 lead 看图 PASS，22 张 compare**（重庆 6、西安 8 含 `xa_muslim_street`/`xa_terracotta`/`xa_drum_tower` 别名与独立卡、成都 8）：
  - **重庆 6/6**：洪崖洞、来福士/朝天门（R1 lead FAIL → R2 暖橙夜景 PASS）、解放碑、李子坝、长江索道/东水门大桥、盘龙/黄桷湾立交。
  - **西安 5/5**：大雁塔（R1 FAIL → R2 PASS）、城墙/永宁门（compare 重排修正）、钟楼+鼓楼（R1 FAIL → R2 PASS；2 GLB + 别名）、回民街（R2 `7c640d4`：夜景近景重做；36×98×12.28 m、385,282 tris/29.6 MB）、兵马俑/临潼（R2 `d985ac4`：坑内密集军阵，118 尊 = Fab Pixol3d 立俑 1 尊原模 + Fab 跪射俑 2 + 115 mint 陶土重着色；51.1 MB / 382,591 tris / 116×82×18.46 m）。`xa_datangu` 未做、不在清单；`xa_terracotta` 为 `xa_bingmayong` 别名。
  - **成都 8/8**：宽窄巷子、熊猫基地、锦里/武侯祠、春熙路/太古里、天府广场/双子塔、环球中心、杜甫草堂/浣花溪、安顺廊桥（R1 `d26e2d0` 全部 lead FAIL → R2 `cdba091`/`d6ff7e8` 重做 PASS；`cd_anlan_bridge` 曾 0 meshes，因 webp 扩展 → 改 JPEG 修复）。
  - 复刻多轮：来福士/大雁塔/钟鼓楼/成都 8/回民街/兵马俑等均 2 轮+（R1 FAIL → 整改 → PASS），局限逐件记入 review/SOURCES/README 备注。
- **M4 Fab 素材（`artifacts/fab_m4/`，11 件 / 735,955,685 B ≈ 701.9 MiB，raw 不入库；台账 `FAB_SCANS.md` M4 批次）**：**确认用于最终 GLB 的 3 件**——`terracotta_warrior_pixol3d`（Pixol3d，CC-BY；兵马俑 1 尊主俑原模）、`chinese_kneeling_archer_qin_raw_scan`（JordanFry3D；兵马俑 2 尊跪射俑）、`stone_carved_lion_tingtingyang`（tingting Yang；石狮）——以各城 `SOURCES.md` 为准；**其余 8 件（Qianlong 香炉、Arched Wooden Bridge、Komainu、Bazaar Kettle/Basket/Sack、Bamboo Stick、Bamboo Plant）已下载入候选池，最终未采用/仅备选**。
- M4 新下素材另含 mint.gg CC0 池（低模，拼装材/远景）、Poly Haven CC0 PBR（灰砖/石板/瓦/木/黄土等）与旧自建套件、旧 19 件 Megascans（S1–S3 老街楼、C1 茶棚、B2 游客中心、P_* 道具）；参考图仅内部参考、不入 GLB。

### 玩法 v4（`1dce3c5`、`eb8decc`、`afa9aba`、`c0b3731`、`7f78407`、`fb0d137`、`596d0da`；设计 [`GAMEPLAY_M4_DESIGN.md`](GAMEPLAY_M4_DESIGN.md)）

- **动态运单市场**：每批 16 条动态单（城市袋 Lv1–2 6/5/5，Lv3+ 5/4/4/3；12 货类；1/2/3 站；城内 4.6–9.1 km / 走廊 18.5–21.9 km；普通/加急/特急；早/暮/夜班）；完成 1 单只补位 1 条（其余 15 条不变）；全量刷新（10 分钟 / 新的一天 / 回车库 ≥120 s）；筛选/排序/滚动/详情。
- **每日挑战**：按日期 seed 固定 3 单（全城急件 / 高值专送 / 跨城长途；+30–40%）；同日固定、跨日不同；连签/断签、每日全清奖励（¥1,200 + 300×min(streak,5)、声望 +20、XP +300）；额外奖励每天每单只发一次。
- **特色合同 15 张**：常驻可重复刷星（1–3 站、12 货类），含洪崖洞夜景急送、兵马俑·临潼专线、成渝冷链·双城直达等；三城 XL-A 停靠/距离/限时已对齐（重庆 35、西安 31 城停靠 + 走廊宿主 `xa_linTong`、成都 32；`CityPoiOrder+CityPoiS`）。
- **多停靠点**（1–3 站，E 装/卸）：取货 → 中转 → 卸货；停靠圈内且 ≤1.8 m/s 按 `E`；顺序强制、跳站/未到圈/高速按 E 无效；HUD 站点条 ①→②→③；货损/时限跨站累计；最后一站结算；多站奖励（2 站 6% / 3 站 15% 量级）；2 站/1 站兼容。
- **探索 / 城市 mastery / 23 成就**：每城探索度 = 道路 20% + 地标 35% + 停靠点 20% + 合同 25%；到访城市；铜 ≥25 / 银 ≥55 / 金 ≥80；23 成就（旧 11 + 新 12，5 组）；`canal_clean` 随运河移除。
- **经营深化**：4 款卡车（`sh_light` / `sh_mid` ¥26,000 / `sh_eco` ¥38,000 / `sh_heavy` ¥46,000）；3 城车库（山城初始、长安 ¥32,000、蓉城 ¥36,000；Lv1→3 升级 ¥12,000/¥20,000）；6 名司机（¥6,000–¥18,000，可派城市/走廊，被动收入）；贷款/信用（300–850、额度、1.5%/2.0% 计息、借还）；公司 Lv1–10、声望 0–1000、品牌/公司名；结算页新行。
- **存档 v4**：`version=4`，探索/成就/车库/司机/贷款/市场刷新等新字段；旧 v1/v2/v3 归档 `shanhai_career_legacy_v{1,2,3}.json` 不迁移；损坏档 → `.corrupt`；v4 `.bak` 可恢复；原档 SHA-256 `72ABABD9…` 不动。
- **UI**：货运市场（市场/每日/特色 tabs）、探索城市名片 + 成就页、车库经营页（3 城车库/4 车/6 司机/财务/公司）、多停靠 HUD、结算新行；1440×900 基准。

### 截图 / 验证 / 工具

- **截图 `docs/screenshots/`：51 张 1440×900（114–164）**——114–128 连续世界/菜单/旅程（world-v4 重拍）；129–139 跨城/新地标/夜景；140–149 玩法 UI（市场 3 / 多停靠 3 / 探索成就 2 / 车库 2）；150–164 三城 XL-A 实机（重庆 5 / 西安 5 / 成都 5）。
- **bench**（干净机 i3-14100F / 16 GB / RTX 3050 / Windows Server 2022 26H2；1440×900 窗口、25 s × 2 repeats、warm-up 4.5 s）：
  - **city**（`wc-bench-clean.log`，05:21–05:28）：3 档 × run1/run2 全过门槛——High 99.3/96.2 avg、60.6/50.3 1% low、14.35/15.68 ms p99；Medium 106.2/105.8、60.9/67.6、13.85/13.13；Low 133.7/128.3、59.2/69.3、11.58/11.86。
  - **highway**（`wc-bench-highway-final.log`，05:45–05:48；走廊扩容后 17.04 km 渝陕走廊布局、最终二进制、单进程）：3 档 × run1/run2 全过门槛——High **114.1/106.3** avg、**99.8/55.3** 1% low、**9.77/14.28** ms p99；Medium **110.0/115.0**、**44.0/71.2**、**16.78/12.26**；Low **137.9/140.8**、**66.2/57.4**、**11.64/12.30**。
  - 旧 `wc-bench-clean.log` 的 highway 数据为扩容前布局（run1 又受外部并发污染无效），不再计入终版、仅历史参考。门槛：High avg≥60 / 1% low≥30 / p99≤40 ms；Med≥90；Low≥120。
- **导入**：21 个 landmark 组（含别名）已导入 `unreal/Content/Shanhai/landmark/` 并合并进 `imported_assets.json` / `ShanhaiAssets.generated.inl`；三城首跑 `placed` 3/6、3/8 已在最终二进制补齐为 6/6、5/5、8/8（missing=0）。
- 自检脚本：`world` / `chongqing` / `xian` / `chengdu` / `corridor`、`market` / `explore` / `career` / `multistop`、`bench`（`-ShanhaiBenchScene/-Preset/-Repeats/-SampleSeconds`）；`tools/win/verify_brand.ps1` 沿用。
- 资产台账：`docs/FAB_SCANS.md` M4 批次（11 件，3 件最终采用 / 8 件候选未采用）；`docs/ASSET_SOURCES.md` 顶部 M4 概览（旧 M3 段落保留为历史）；`docs/ASSET_CANDIDATES_M4.md`。

### 测试结果（截至 2026-12-22 06:05 HKT）

| 脚本 / 项 | 证据 | 结果 |
|---|---|---|
| `market` | `artifacts/ue/gc-market5.log`（04:04，39 s） | ✅ `RESULT: ALL PASS`，43 PASS / 0 FAIL，0 critical |
| `explore` | `artifacts/ue/gc-explore3.log`（04:11，72 s） | ✅ `RESULT: ALL PASS`，47 PASS / 0 FAIL，0 critical |
| `career` | `artifacts/ue/gc-career3.log`（04:13，104 s） | ✅ `RESULT: ALL PASS`，50 PASS / 0 FAIL，0 critical |
| `multistop` | `artifacts/ue/gc-multistop5.log`（04:05，61 s） | ✅ `RESULT: ALL PASS`，22 PASS / 0 FAIL，0 critical |
| 重庆 XL-A | `cc-chongqing2.log`（04:41）、`wc-chongqing-v3.log`（05:13） | ✅ `PASS (XL-A)`：23.27 km / 8 区 / 616 栋 / 121 塔 / 6 地标（6/6）/ 35 停靠 / 8 zones；0 critical |
| 西安 XL-A | `cx-xian2.log`（04:58）、`cx-xian3.log`（05:13） | ✅ `PASS (XL-A)`：24.77 km / 8 区 / 556 栋 / 98 塔 / 5 地标（5/5，另兵马俑在走廊）/ 32 停靠 / 8 zones；0 critical |
| 成都 XL-A | `cc-chengdu-final.log`（04:51）、`cc-chengdu-final2.log`（05:13） | ✅ `PASS (XL-A)`：26.89 km / 8 区 / 642 栋 / 130 塔 / 8 地标（8/8）/ 32 停靠 / 8 zones；0 critical |
| `world` 连续世界 | `wc-world-v4.log`（05:08） | ✅ 15 张（114–128），0 critical；screenshots 114–128 / 129–139 已重拍 |
| `corridor` 扩容 | `cb-world.log`（05:37，渝陕）、`cb-corridor.log`（05:34，成渝） | ✅ `PASS (full corridor)`：渝陕 17.04 km / 8 features（3 服务区/1 隧道 260 m/1 大桥 280 m/2 龙门架/1 地标）/ 3 停靠；成渝 16.38 km / 6 features（2 服务区/1 隧道 260 m/1 大桥 280 m/2 龙门架）/ 2 停靠；0 critical |
| `bench` | `wc-bench-clean.log`（05:21–05:28，city）+ `wc-bench-highway-final.log`（05:45–05:48，走廊扩容后 highway） | ✅ city 3 档 × run1/run2 + highway（17.04 km 布局）3 档 × run1/run2 全过门槛；旧扩容前 highway 数据不再计入 |
| Dev/Shipping 打包 + `verify_brand` + 新包实跑 | `pkg-dev.log`（05:51:10–05:54:46）、`pkg-ship.log`（05:55:10–05:59:09）、`verify-dev.log`/`verify-ship.log`、包内冒烟 | ✅ **Dev** 55 文件 / 2,646,506,088 B = 2,523.9 MiB（Engine 27 + Shanhai 19 + Licenses 5 + 根 4；启动器 ~298 KB + 游戏体 352 MB；3 分 36 秒）；**Shipping** 39 文件 / 2,424,494,856 B = 2,312.2 MiB（Engine 11 + Shanhai 19 + Licenses 5 + 根 4；启动器 + `Shanhai-Win64-Shipping.exe` 179.7 MB；3 分 59 秒）；`verify_brand` 两包各 **OK（2/2 exe，版本 0.9.0、图标 9 帧与 `app.ico` 逐字节一致）**；冒烟：Dev 根启动器 `chongqing` → `PASS (XL-A)`（616 栋…，14 图）/ Shipping 根启动器 `world` → 15 图（含抵西安），0 critical，产物已清；两包 `Licenses\Fonts` 5 文件、`Content\Fonts` 8 文件、`NOTICES.txt` 11,971 B 含 OFL |
| 截图 | `docs/screenshots/` 114–164 | ✅ **51 张** 1440×900（≥40 达标）；16:9 商店图未制作 |

### 已知问题 / 未完成（如实）

- **走廊**：扩容已落库并 `PASS (full corridor)`（渝陕 17.04 km / 成渝 16.38 km，`5f4b4ac`）；已知局限：成渝 minR≈97 m（未达 120 m 目标，渝陕 127 m 达标）、无高程（z=0 平路）、大回环/蛇形展线为压缩示意、桥/隧段行道树未屏蔽；临潼兵马俑在走廊服务区旁——`136-corridor-lintong-terracotta.png`（`ue-wc-corridor-07`，S0−12 机位）只见高速/松林、**兵马俑未入画**（外景见 `world` 12，馆体被树挡一角；坑内军阵见 previews/compare）；走廊 14 张 `ue-wc-corridor-01..14` / 15 张 world 终拍在 `artifacts/ue/`；114–128 已定稿为扩容后 `cb-world` 终拍（05:35–05:37），136=`ue-wc-corridor-07-cor_lintong_terracotta`、137=`ue-wc-corridor-11-cor_chengyu_bridge`。
- **发布工程（r26 已通过）**：Dev 55 文件 / 2,523.9 MiB、Shipping 39 文件 / 2,312.2 MiB（源 `5f4b4ac`+docs `091e718`；`pkg-dev.log`/`pkg-ship.log`）；`verify_brand` 两包 OK（2/2 exe）；新包冒烟 Dev `chongqing` PASS / Shipping `world` 15 图；两包 `Licenses\Fonts` 5 / `Content\Fonts` 8 / `NOTICES.txt` 11,971 B 含 OFL；已清 `artifacts/`、`Saved/`、`Engine/Saved/` 后计文件。**仍未做（非本轮）**：安装器、代码签名、普通 Win10 干净机验证、法律复核；无联机/英文 UI/手柄。工具注意：`package.ps1` 在 Windows PowerShell 5.1 下需 UTF-8 BOM 才能解析，本次打包时临时加 BOM、入库已恢复（或在发布说明注明）。
- **玩法/体验**：三城独有机制（坡道物理/时段/货损等）仅有数据/文案/特色单，未做独立脚本验收；真实键鼠人工 QA 未做；多停靠进行中左上角卡片仍显示旧 `DropStopId` 的「剩余 km」（HUD 多站条独立显示下一站，不影响判定）；大雁塔（`xa_dayanta`）街景机位受左上 HUD 遮挡（round-3 +62 实验已 revert，未重拍，记为已知问题）。
- **文档**：README 已同步 M4 终版（`5b714e1`，05:55 HKT：三城 XL-A / 17.04+16.38 km 走廊 / 19-19 地标 / 4 玩法 PASS / bench 6-6 / r26 包与冒烟 / 如实 No-Go）；`CITY_*_M4.md` 以各城最终文档为准；所有占位已清零（r26 打包/校验/冒烟与 bench 均已填入真实值）。
- **旧版 M3**：0.9.0 RC 曾产出 Dev/Shipping 包，随 M4 重构全部废弃/清理；旧内容只在 tag `legacy-shanhai-r25`。

### M3 简史（一行）

**M3.x / 0.9.0 RC**：山海城、山路、高速、海岸、四类卡车场景 + 6 合同、水乡运河支线、AI 车流 v1、货物完好度、新手引导与设置、OFL 字体与首次 Shipping 候选包；完整记录见 tag **`legacy-shanhai-r25`**（`95d1ac3`）与 [`docs/legacy/CHANGELOG.md`](legacy/CHANGELOG.md)。

---

## 版本号说明

- **M5 = 0.10.0 原型版**（`DefaultGame.ini ProjectVersion=0.10.0`）；**不是 1.0 正式发售**。`0.10.0` 需与主菜单页脚、`verify_brand.ps1`、打包 exe 资源一致；M4 旧发布文档（`STORE_PAGE.md`、`RELEASE_MATERIALS.md`、`RELEASE_CHECKLIST.md`、`QA_CHECKLIST.md` 等）仍为 0.9.0/M4 口径，发布前需同步。`CHANGELOG` 条目日期以最终发布 commit 为准。
- **M4 = 0.9.0 原型版**（历史，条目保留在上方）；1.0 正式版与商业发行须在 M5 收尾（雨态 bench/Shipping 打包/文档）、法务复核（含 Shacman CC BY 署名与清标）、商店物料与用户同意可售卖之后另行立项。
