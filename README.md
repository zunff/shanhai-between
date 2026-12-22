# 山海之间 · 中国公路模拟

> 一款「不赶时间」的中国卡车模拟（Unreal Engine 5.9 原生 PC）——**同一张无缝连续大地图**：重庆 · 西安 · 成都 + 2 条压缩城际走廊。
> 当前阶段：**M5 联运公司 2.0 + 路网/驾驶真实化 · 原型 0.10.3（2026-12-22 深夜）**——0.10.0 的 3 存档槽 v5、12 司机真出车/公司承运单池/6-tab 公司页/账本、4 牵引车头 + 3 挂车 + 18 货类 + 自有挂车市场、Shacman X6000 国产写实外观 + 自建完整内饰 + 4 车头涂装、重庆 4 支路 + 全局高程、A*/Dijkstra 自由导航/多途经点/偏离重算、1:12 时钟/真实昼夜/晴雨雾/雨刷/湿路积水、服务区休整/设施交互/5 步引导/36 成就/20 地标口径；**0.10.1：对照欧卡2官方第一人称实机图重调驾驶室眼点/FOV/实体后视镜，顶棚遮挡 32%→10%、左镜完整入画**；**0.10.2：设置页天气锁定（自动/晴/雨/雾）、货运站/仓库/门店生产 E 入口与「交付并结算本趟」、司机在途路线/动态位置入全屏地图、雨态/雾态三档 bench**；**0.10.3：按用户「仪表盘把视野都挡完了」反馈重排驾驶室内饰——仪表台/仪表罩/仪表屏/方向盘整体下移、方向盘缩小 0.84，眼点/FOV 不变，前窗开放区 34%→47%，仪表罩顶 46%→59%**；仍为**非商业原型、暂不售卖（Release No-Go，见下方「当前结论（M5.3 · 0.10.3）」）**。旧 M4（0.9.0）内容保留为历史；M3 山海城/山路/高速/海岸/运河内容归档到 git tag `legacy-shanhai-r25`，历史文档在 [`docs/legacy/`](docs/legacy/)。
>
> **M5 文档入口**：[玩家向玩法说明](docs/M5_GAMEPLAY.md) · [规格](docs/M5_SPEC.md) · [验收报告](docs/M5_ACCEPTANCE.md) · [第一人称优化 0.10.1](docs/M5_FIRST_PERSON.md) · [驾驶室仪表台重排 0.10.3](docs/M5_COCKPIT_LAYOUT.md) · [0.10.2 缺口收尾](docs/M5_SETTINGS_FACILITY.md) · [实时状态](docs/M5_STATUS.md) · [署名与许可](docs/CREDITS.md) · [更新日志](docs/CHANGELOG.md) · [素材来源](docs/ASSET_SOURCES.md)。

## M5 概览（0.10.x · 2026-12-22）

**主题**：把「车库经营」升级为**联运公司 2.0**，同时把世界/驾驶真实化。版本 `0.10.0`（`DefaultGame.ini ProjectVersion=0.10.0`，已由 0.9.0 更新）；**仍为非商业原型、暂不售卖**。逐项验收/日志/缺口见 [`docs/M5_ACCEPTANCE.md`](docs/M5_ACCEPTANCE.md)，玩家怎么玩见 [`docs/M5_GAMEPLAY.md`](docs/M5_GAMEPLAY.md)。

> **0.10.1 / r29 更新（2026-12-22 晚）**：用户反馈第一人称不够开阔；对照欧卡2官方第一人称实机图（[`docs/refs/m5_first_person/`](docs/refs/m5_first_person/SOURCES.md)）发现旧眼点 `(40,150,290)/FOV 92°` 离顶棚仅约 10 cm、顶棚/遮阳板占画面顶部约 32%、前窗只露约 29%。新默认 **眼点 `(58,195,278)` / FOV 96° / 俯仰 −2.5°**，顶棚带降到约 10%，天空/楼群/道路成为主画面，轮盘居中、左镜完整可见、右镜贴边；重调实体后视镜与镜臂，旧 `shanhai_cockpit.txt` 自动重置座位字段（保留音量），F4 可调范围扩大、Reset 文案修正；`cockpit` 脚本固定 12:00 晴以消除存档天气/时段干扰。详述/实测对比/实拍见 [`docs/M5_FIRST_PERSON.md`](docs/M5_FIRST_PERSON.md)，对比图 [`10-compare-before-vs-after.png`](docs/screenshots/m5-fp/10-compare-before-vs-after.png)、[`11-compare-ets2-vs-after.png`](docs/screenshots/m5-fp/11-compare-ets2-vs-after.png)。`truck` ALL PASS、`weather-run7` ALL PASS、`cockpit` 3 图通过。**r29 Dev 55 文件/2,565.1 MiB、Shipping 39 文件/2,353.2 MiB，brand 0.10.1 2/2 OK；Dev `cockpit` 冒烟 3 图、Shipping `world` 冒烟 15 图通过；已提交推送（见 §r29 与 git log）。**

> **0.10.2 / r30 更新（2026-12-22 夜，缺口收尾）**：① **设置页 O** 新增第 3 行「天气锁定」：`A/D` 或点 自动/晴/雨/雾 四药丸，循环并即时生效、写入当前存档槽（`Career.WeatherMode`；未来/现有档均可锁天气，槽间独立）。② **货运站/仓库/门店生产 E 入口**：普通驾驶低速按 E 可在 `pickup`/`delivery` 停靠点开 `kind=1` 设施面板（接公司单/刷新货源/进入市场）；在卸货泊位额外出现「交付并结算本趟」；多站合同 E 仍专用于装卸，不受影响。③ **司机在途路线/动态位置入全屏地图**：按 `Career.DriverStates` 在途起止 POI 用 A* 画真实道路折线，并按游戏时钟进度沿路线插值移动圆点 + 中文司机名标签，左下「在途司机 N」图例；`ui` 重跑 18 图仍 ALL PASS。④ **雨态/雾态 × 三档 bench**：新增 `-ShanhaiBenchWeather=clear|rain|fog`；雨态 12/12 PASS（High avg 105.9–116.9 / 1%low 79.9–92.9 / p99≤10.59ms；Med 145.8–152.5；Low 179.8–190.6），雾态见 [`M5_SETTINGS_FACILITY.md`](docs/M5_SETTINGS_FACILITY.md) §4.2。新脚本 `settings` 10/10 PASS；旧 `slots/company/multistop/career/market/explore` 全 PASS。截图 [`docs/screenshots/m5-settings/`](docs/screenshots/m5-settings/)（5 图）；详述 [`M5_SETTINGS_FACILITY.md`](docs/M5_SETTINGS_FACILITY.md)。

> **0.10.3 / r31 更新（2026-12-22 深夜，仪表台不再挡视野）**：用户指出 0.10.1 对比图里「你这个仪表盘把视野都挡完了」——查 GLB 实测坐标，仪表罩顶 `z=2.80`、方向盘顶 `z=2.74` 与眼点 `z=2.78` 同高，屏幕中心被罩+轮盘+仪表台占住（前窗开放区仅约 34% 高）。本轮**改内饰几何而非相机**：仪表台/饰条/出风口/启动键 **−18 cm**，仪表罩 **−22 cm**，仪表屏 **−19 cm**，转向柱 **−14 cm**，方向盘枢轴 **−14 cm 且缩放 0.84**；眼点 `(58,195,278)`、FOV 96°、俯仰 −2.5°、后视镜、外景/Chase、天气/UI 全部不变。效果：仪表罩顶 y≈418→**530**、轮盘顶 y≈500→**585–600**，前窗开放区 308→**420 px（34%→47%）**，数字仪表仍在轮盘内可读；`cockpit` 3 图、`truck` ALL PASS（11 图，含 cockpit regression）、`weather` ALL PASS（16 图，雨刷/雨痕正常）。新对比图 [`10`](docs/screenshots/m5-fp/10-compare-before-vs-after.png)（0.10.1 vs 0.10.3）、[`11`](docs/screenshots/m5-fp/11-compare-ets2-vs-after.png)（ETS2 s04 vs 0.10.3）、[`12`](docs/screenshots/m5-fp/12-compare-before-vs-after-rain.png)（雨天）；详述 [`M5_COCKPIT_LAYOUT.md`](docs/M5_COCKPIT_LAYOUT.md)，r31 包结果见「验收与打包（r28 → r31）」。

| 模块 | 内容 | 实跑证据 |
|---|---|---|
| 存档槽 + v5 | 3 个本地槽（新建/读取/重命名/删除/恢复备份/另存为/继续本趟）；每槽独立公司/车队/司机/单池/探索/时钟/天气种子；每槽 3 份滚动备份；原子写入；旧 v4 自动升级进槽 1（资金/等级/探索/成就/司机/车库/贷款/旧三项升级保留、旧车→车头、补发旧厢式挂车）；v1–v3 只归档不迁移 | `m5-slots.log` `ALL PASS`；`m5-company.log` 73 PASS / 0 FAIL；旧 `career`/`explore`/`market`/`multistop` 全 `ALL PASS` |
| 联运公司 2.0 | 6 tab（总览/车头/挂车/司机/财务/账本）；12 司机、9 司机位/9 车头位（3 城满级）；4 车头（可多辆）；3 型挂车（自由买）；18 货类；公司承运单池（保底 ≥12 条）；司机真出车/技能/工资/净结/自动接单；账本 12 类；旧三项升级并入「技术升级」；旧 M3 Hub/地图/账本/投资入口下线 | `m5-company.log`；`m5-ui.log` 18 图 `ALL PASS`；`docs/screenshots/m5-company/`、`m5-regression/`、`m5-ui/` |
| 市场 | 16 动态 / 3 每日 / 15 特色 + 第 4 tab「自有挂车」8 条专线（报酬 ×1.35、时限 ×0.8）；18 货类筛选；挂车匹配限制与空态引导 | `m5-company.log`；`m5-ui-09/10/13` |
| 车头/挂车外观 | Shacman X6000 4×2 国产写实牵引车（CC BY 4.0，藏蓝山海涂装，207,261 tris）；项目自建完整 `cab_interior` 第一人称；3 类挂车（厢式/冷藏/平板，Plan B 原创）；4 车头运行中涂装：海蓝/赤橙/青绿/玄铁；挂车 +136 cm 鞍座高度修复、坡度俯仰、Chase 左后 3/4 | `truck-run.log` `ALL PASS`（11 图，failures=0）；`docs/screenshots/m5-truck/`；[`M5_TRUCK_INTEGRATION.md`](docs/M5_TRUCK_INTEGRATION.md) |
| 世界 / 高程 / 支路 | 全局高程：重庆 8.0–62.0 m（高差 54.0 m）、西安 3.2–9.2 m（6.0 m）、成都 2.2–9.0 m（6.8 m）；重庆 4 条支路/环线 9.87 km（空港/观音桥—九街/南滨路—海棠溪/磁器口—沙坪坝），6 信号交叉口、8 个支路停靠点、211 栋/1068 树 | `wc-chongqing-nav3.log`：33 图，`PASS (XL-A)` + `PASS (M5 elevation)` + `PASS (M5 branches)`；`m5-xian.log`/`m5-chengdu.log`/`m5-corridor.log`；`docs/screenshots/m5-world/` |
| 导航 | 路网 146 节点 / 298 边；A*/Dijkstra 自由导航（6/6 同值）；多途经点排序；偏离重算；HUD 指引 + 全屏地图（V）；135 个目的地（城市/地标/停靠/支路/走廊）；探索高亮 | `wc-nav9.log`：自检 0 failures，nav 8 图 + elev 4 图；`m5-ui-16/17/18`；[`M5_WORLD_NAV_SPEC.md`](docs/M5_WORLD_NAV_SPEC.md) |
| 时钟 / 天气 | 1:12 游戏时钟（新档 07:00；菜单/公司/市场/设置/地图/设施面板暂停）；真实昼夜（太阳高度/色温/夜景）；晴/雨/雾按存档种子+游戏日确定性变化（每天 1–2 次）；第一人称雨刷 + 玻璃雨痕；全视角雨丝（1400/900/600）；湿路/浅积水/SSR（High/Medium） | `weather-run6.log`：16 图 `ALL PASS`（最终 DLL）、自检 27/27；`docs/screenshots/m5-weather/`；[`M5_WEATHER_SPEC.md`](docs/M5_WEATHER_SPEC.md) |
| 设施 / 引导 / 成就 / 地标 | 服务区休整 +1h/+6h/到次日 06:00；车库设施面板；5 步「公司起步」引导（G 收起）；36 成就（旧 23 + 新 12 + 重庆四支路）；20 官方地标口径（含临潼兵马俑） | `m5-ui-11/14/15`；`m5-company.log`（36 成就）；`m5-old-explore.log` |
| bench（16:30；晴/雨/雾 × 三档） | 2 场景 × 3 档 × 2 轮、25 s/轮：**晴 High 98.3–107.7 / 1% low 63.6–94.8 / p99 10.35–12.77 ms；Med 131.6–138.5；Low 161.3–174.4（12/12 PASS）**。**雨 High 105.9–116.9 / 1%low 79.9–92.9 / p99≤10.59；Med 145.8–152.5；Low 179.8–190.6（12/12 PASS）**；雾态见 `M5_SETTINGS_FACILITY.md` §4.2 | `m5-bench.log`、`m5-bench-rain.log`、`m5-bench-fog.log`；[`M5_ACCEPTANCE.md`](docs/M5_ACCEPTANCE.md) §3 / §9 |
| 打包 r28 | **Dev 55 文件 / 2,565.1 MiB；Shipping 39 文件 / 2,353.2 MiB**；两包 brand 0.10.0 **2/2 OK**；Dev `chongqing` 冒烟 PASS（XL-A/elevation/branches，33 图）；Shipping `world` 冒烟 15 图 | 见「验收与打包（r28 · lead 更新）」与 [`M5_ACCEPTANCE.md`](docs/M5_ACCEPTANCE.md) §6 |
| 第一人称视野（0.10.1） | 眼点 (40,150,290)→**(58,195,278)**；FOV 92°→**96°**；俯仰 −2.5°不变；左镜 (150,330,263)、右镜 (−128,390,263)、DriverEye (58,195,278)；顶棚遮挡 **32%→10%**；A 柱外移、左镜完整入画；F4 范围扩大 + Layout=2 迁移 | `fp-final-truck2.log` `ALL PASS`、`weather-run7.log` `ALL PASS`（16 图）、`fp-final-cockpit.log`（3 图）、`fp-legacy-cockpit.log`；[`M5_FIRST_PERSON.md`](docs/M5_FIRST_PERSON.md)、[`docs/screenshots/m5-fp/`](docs/screenshots/m5-fp/) |
| 缺口收尾（0.10.2） | 设置页天气锁（自动/晴/雨/雾，4 药丸 + A/D，`Career.WeatherMode` 落盘）；设施 E 入口扩到 pickup/delivery + 泊位「交付并结算本趟」；司机在途 A* 路线 + 时间进度动态点 + 名字标签 + 「在途司机 N」；bench `-ShanhaiBenchWeather=rain|fog` | `settings` 10/10 PASS；`ui` 18 图 ALL PASS；旧 6 脚本 ALL PASS；雨态 bench 12/12 PASS；[`M5_SETTINGS_FACILITY.md`](docs/M5_SETTINGS_FACILITY.md)、[`docs/screenshots/m5-settings/`](docs/screenshots/m5-settings/) |
| 驾驶室仪表台重排（0.10.3） | 仪表台 −18 / 仪表罩 −22 / 屏 −19 / 转向柱 −14 / 方向盘枢轴 −14 cm + 0.84×；眼点/FOV/后视镜/外景/天气不变；前窗开放区 34%→47%，仪表罩顶 46%→59%，轮盘顶 56–58%→65–67% | `cockpit` 3 图；`truck` ALL PASS；`weather` ALL PASS；[`M5_COCKPIT_LAYOUT.md`](docs/M5_COCKPIT_LAYOUT.md)、[`docs/screenshots/m5-fp/`](docs/screenshots/m5-fp/)（10/11/12 重制） |

### 已完成并实跑 PASS（证据）

全部为 0 Fatal / Assertion / Ensure / Save failed；截图 1440×900 归档在 `docs/screenshots/m5-*/`。

- **UI：`m5-ui.log` 18 图 ALL PASS**（`docs/screenshots/m5-ui/`）：3 槽存档页/新建、公司 6 tab、自有挂车/18 货类筛选、36 成就、二次确认、引导卡、设施面板、导航 HUD/全屏地图/城市筛选。
- **存档与公司：`m5-slots.log` ALL PASS；`m5-company.log` 73 PASS / 0 FAIL**（`docs/screenshots/m5-company/`、`m5-regression/`）：3 槽/备份/恢复/另存/迁移、时钟 1:12（420→432）、v4→v5、司机出车净结、公司池、自有挂车、18 货类、36 成就、技术升级、车库/贷款、v5 往返、Resume 快照；旧 `career` / `explore` / `market` / `multistop` 脚本均 `ALL PASS`（`m5-old-*.log`，18 张回归图）。
- **天气：`weather-run6.log` 16 图 ALL PASS**（`docs/screenshots/m5-weather/`；run6 在最终 DLL 上重跑）：27/27 纯模型自检；晨/午/暮/夜 × 晴/雨/雾 12 图 `ok=1`；SSR 仅首次下雨 ON 一次；雨天 drops=1400、wet=1、ssr=1；第一人称 17:10 雨刷两相位（angle 1.02→0.45、sweeps>0、glass=1）；12:00 雨驾驶室；17:10 湿路近景。
- **车辆：`truck-run.log` ALL PASS（failures=0，11 图）**（`docs/screenshots/m5-truck/`）：Shacman 外观 + 自建驾驶室 + 3 挂车（box/reefer/flatbed，visible 21/0/0、0/23/0、0/0/26）+ 无挂车隐藏 + 4 车头涂装（海蓝/赤橙/青绿/玄铁）+ 坡道俯仰（S=9200 3.0% 坡，gradePitch 1.81°）+ cockpit 回归；挂车 root−road 136.0 cm。Chase 为左后 3/4（原因/代价见下）。
- **世界/导航：`wc-nav9.log`：nav ALL PASS 8 图 + elev 4 图；`wc-chongqing-nav3.log`：33 图**（`docs/screenshots/m5-world/`）：
  - 导航自测 0 failures：146 节点 / 298 边；A* = Dijkstra 6/6 组同值；支路驾驶到站（入口重置 BS=26 后 1154 m / 119 s）、live 偏航重算（1620 m → 880 m）、探索（6.04 km）、多途经点（重排 24.85 km vs 给定 37.35 km）、目的地 135 个；`[Nav][Auto]` 到达/重算/探索 PASS。
  - 重庆：`PASS (XL-A)` 23.27 km / 8 区 / 593 栋 / 6 地标 / 35 停靠；`PASS (M5 elevation)` 8.0–62.0 m（relief 54.0 m）；`PASS (M5 branches)` 4/4、9.87 km、6 信号、8 POI、8 stops、211 栋 / 1068 树。
  - 西安 `m5-xian.log`：`PASS (XL-A)` 24.77 km / 556 栋 / 5 地标 / 32 停靠 / relief 6.0 m；成都 `m5-chengdu.log`：`PASS (XL-A)` 26.89 km / 642 栋 / 8 地标 / 32 停靠 / relief 6.8 m；`m5-corridor.log`：`PASS (full corridor)`（渝陕+成渝）；43 张回归图在 `docs/screenshots/m5-world/regression/`。
  - **自动脚本的 21690 岔口 61.5° 左转未自动化**：脚本以入口重置上支路（已写 `M5_WORLD_NAV_SPEC.md` §4/7/8）；T 口物理转向列为手测项/未自动化（`EndS` 汇入同样建议手测）。
- **截图**：0.10.0 的 6 个新目录 `docs/screenshots/m5-{ui,weather,truck,company,regression,world}/` 共 **161 张 PNG（1440×900）**；**0.10.1 新增 `m5-fp/`**；**0.10.2 新增 `m5-settings/`（5 图 + 日志）并刷新 `m5-ui/` 18 图（地图含司机标记）**；**0.10.3 `m5-fp/` 更新为 19 PNG + 2 参考 JPG（旧 0.10.1 保留 04a/05a/06a/15a，新 04/05/06/07/08/09，r31 Dev 冒烟 04b/05b/06b，重制 10/11/12 对比图）；`m5-truck` 13 PNG（含历史 05b）与 `m5-weather` 16 PNG 刷新为 0.10.3**。当前 `m5-*/` 合计 **186 张 PNG + 2 JPG**，均来自实跑；日志随各目录/`m5-regression/` 归档。

### 未完成 / 限制（如实）

- **待收尾/缺口**：**人工 QA、16:9 物料、可上架合规、自动 T 口 61.5° 物理转向、多站合同进行中 pickup/delivery 设施面板 E 未做**；旧 r27/r28/r29 包为历史版本。0.10.2 已关闭「天气锁设置 UI / pickup·delivery 设施生产 E（普通驾驶 + 泊位交付）/ 司机在途路线与动态点入全屏地图 / 雨态·雾态三档 bench」；剩余限制见下方各条与 [`M5_SETTINGS_FACILITY.md`](docs/M5_SETTINGS_FACILITY.md) §6；打包/验收见「验收与打包（r28 → r30）」。
- **范围**：单机原型，**无在线联运**；**无油费/维修/疲劳/生存**（不加油不修车；公司成本来自司机工资、购车、车库、挂车、技术升级、贷款利息等）；无英文 UI/手柄/安装器/签名。
- **车头/内饰**：写实外观为国产 **Shacman X6000（CC BY 4.0，须署名，见 [`CREDITS.md`](docs/CREDITS.md)）**；四款车头**同外观、不同涂装**（海蓝/赤橙/青绿/玄铁）；第一人称仍是**项目自建完整驾驶室 `cab_interior`**；Scania 外观与内饰均未采用（内饰低模不达标）；源模型残留中文车牌/小铭牌/原厂圆标（已被徽标覆盖），商业发行前需清标或换许可。
- **Chase 构图**：挂车（高 4.30 m）比 Shacman 驾驶室（3.57 m）高，正后被挂车挡住；默认第三人称改**左后 3/4**（后 13.5 m / 左 9.0 m / 高 8.6 m），**挂车尾部约 3 m 出画**；`Close` 可见全车头 + 挂车；对比图 `05b-chase-behind-23m-before.png` 保留。
- **天气观感**：雨丝为相机空间半透明细 quad（High 1400 条，非 Niagara），白天偏「细白线/白点」；玻璃雨痕近看偏白偏亮；无落地水花/车身流挂/车轮水花/雨声雷声；SSR 仅 High/Medium 且手动/`weather` 脚本首雨开启一次（Low 无 SSR）；16 图仅重庆解放碑一个机位。
- **自动 T 口转向未自动化**：21690 岔口 61.5° 左转未由自动驾驶员完成（脚本入口重置上支路）；T 口/`EndS` 汇入列手测项。
- **设施交互（0.10.2 更新）**：普通驾驶低速（<1.8 m/s）按 `E` 可在 **服务区/车库（service/depot）与货运站/仓库/产地（pickup）、门店/收货点（delivery）** 打开设施面板（接公司单/刷新货源/进入市场）；在卸货泊位额外出现「交付并结算本趟」。**多站合同进行中** `E` 仍专用于装卸/交付（`TryInteractStop`），仅服务区/车库可同时开面板；pickup/delivery 的设施面板需多站结束后或普通驾驶使用。
- **司机位置（0.10.2 更新）**：全屏地图新增在途司机 **A* 真实道路路线 + 按游戏时钟进度沿路线插值的动态圆点 + 司机名标签**（左下「在途司机 N」）；司机仍无实体 AI 车；地图打开时游戏时钟暂停，圆点显示打开那一刻的位置；路线规划失败时退回 O→D 直线弦 + 进度点。
- **高程/支路**：高程为沿路弧长的一维剖面（横坡为零、无山坡地形网格/挡墙）；支路是主路两岔口之间的旁路环线（非独立环岛）；沿街楼稀疏；岔口机位在最终 Chase 下卡车占画面较大。
- **存档/旧档**：中文公司名 IME 未接（预设名 + ASCII）；旧 v4 升级后探索目标扩为 5 路/12 停靠/20 地标，旧档探索百分比会下降（不丢进度、按新目标重算）；旧档不触发 5 步引导；旧档超出新车库容量的车头/司机保留但不强制清退；`ui` 截图用 82,500 测试档，非正式档（新档默认 ¥17,156 / Lv.1）。**天气锁定入口（0.10.2）**：设置面板第 3 行「天气锁定」自动/晴/雨/雾（`Career.WeatherMode`，随存档槽），控制台 `ShanhaiWeather.SetMode` 仍可调试。
- **口径**：**20 个官方地标**（含临潼兵马俑；城市断言仍 6/5/8）；旧 M4 的 19/19 为历史口径。**旧三项升级**（动力/油箱/舒适 → 公司页「技术升级」动力/节油/洁净）已并入新体系、不再双轨；旧 `WeatherBonus`、旧被动 `DriverIncome` 废弃；旧 M3 Hub/Contract Board/R 地图/A·Tab 账本/Z·X·C·V·B 投资入口已下线（旧字段保留兼容读）。

## 验收与打包（r28 → r30 · lead 更新）

> r28 收尾数据以 [`M5_ACCEPTANCE.md`](docs/M5_ACCEPTANCE.md) 与仓库最终记录为准；本节数据已按实跑/打包结果填齐。

- **bench（16:30 固定；1440×900；2 场景 × 3 档 × 2 轮，25 s/轮；晴 warm-up 4.5s、雨/雾 7.5s）**：晴 **12/12 PASS**（`m5-bench.log`，[`M5_ACCEPTANCE.md`](docs/M5_ACCEPTANCE.md) §3）：High avg 98.3–107.7 / 1%low 63.6–94.8 / p99 10.35–12.77ms；Med 131.6–138.5；Low 161.3–174.4。**雨 12/12 PASS**（`m5-bench-rain.log`）：High 105.9–116.9 / 79.9–92.9 / p99≤10.59ms；Med 145.8–152.5；Low 179.8–190.6。**雾 12/12 PASS**（`m5-bench-fog.log`）：High 106.3–118.8 / 80.2–90.5 / p99≤10.62ms；Med 151.4–153.9；Low 191.1–197.8。门槛：High avg≥60 / 1%low≥30 / p99≤40ms；Med≥90；Low≥120；未做夜间/雨+夜组合矩阵。
- **r28 Dev 包**：✅ 已过 — **55 文件 / 2,565.1 MiB**；`verify_brand` 品牌 0.10.0 **2/2 OK**；根启动器 `chongqing` 冒烟 → `PASS (XL-A)` + `PASS (M5 elevation)` + `PASS (M5 branches)`，33 图。日志/包体最终以 lead 记录为准。
- **r28 Shipping 包**：✅ 已过 — **39 文件 / 2,353.2 MiB**；`verify_brand` 品牌 0.10.0 **2/2 OK**（`verify-r28-ship.log`）；根启动器 `world` 冒烟跑完 **15 图**（菜单 3 + 三城 + 走廊 + 渝陕 journey 抵西安）；两包冒烟产物已清理。构建 4 分 31 秒，`pkg-r28-ship.log`。
- **commit / push**：✅ 已推送 `origin/main` → **`1944084`**（代码/资产/文档 `f8b042a`，161 张截图/日志 `5a73443`，文档终版 `1944084`；旧 M4 `1eef35d`/`3d87c24` 一并推送）。旧 r27 Dev 包不含 M5、r26 为 M4 包，均保留。两包 `Licenses\Fonts`/`Content\Fonts`/`NOTICES.txt` 合规文件随包；Shacman CC BY 署名见 [`CREDITS.md`](docs/CREDITS.md)（包内后续可随 README/CREDITS 更新，本轮未重打）。

### r29 打包与校验（0.10.1 · 2026-12-22 晚）

- **r29 Dev**：`artifacts\package_r29_dev\Windows`，**55 文件 / 2,689,698,424 B = 2,565.1 MiB**；BuildCookRun 293.87 s（`pkg-r29-dev.log`）；`verify-r29-dev.log` `verify_brand` 品牌 **0.10.1 2/2 OK**（launcher `Shanhai.exe` + `Shanhai\Binaries\Win64\Shanhai.exe`）。根启动器 `cockpit` 冒烟 **3 图**（`ue-wc-fp-01..03`，12:00 晴，新 FOV；`pkg-r29-dev-smoke.log`，0 Fatal/Assertion）；冒烟后清 `Windows\artifacts`、`Windows\Shanhai\Saved`，恢复 55 文件。
- **r29 Shipping**：`artifacts\package_r29_ship\Windows`，**39 文件 / 2,467,526,424 B = 2,353.2 MiB**；BuildCookRun 242.39 s（`pkg-r29-ship.log`）；`verify-r29-ship.log` 品牌 **0.10.1 2/2 OK**（launcher + `Shanhai-Win64-Shipping.exe`）。`Shanhai-Win64-Shipping.exe -ShanhaiScript=world` 冒烟 **exit=0、15 图**（菜单 3 + 三城 + 走廊 + journey 抵西安）；冒烟产物已清，恢复 39 文件。
- **旧包**：r28 Dev/Shipping（0.10.0）、r27 Dev、r26 Dev/Shipping 保留不覆盖；旧 r27/r28 均不含 0.10.1 第一人称优化。**r29 包内未重打 README/CREDITS**（文档在仓库；包内许可文件随包）；`package.ps1`/`verify_brand.ps1` 已恢复无 BOM。
- **commit / push**：0.10.1 改动与证据已提交并推送 `origin/main`（`git log` 最新 0.10.1 提交；推送经重试成功，`git ls-remote origin main` 核对）。

### r30 打包与校验（0.10.2 · 2026-12-22 夜）

- **r30 Dev**：`artifacts\package_r30_dev\Windows`，**55 文件 / 2,689,716,856 B = 2,565.1 MiB**；BuildCookRun 281.95 s（`pkg-r30-dev.log`）；`verify-r30-dev.log` 品牌 **0.10.2 2/2 OK**。根启动器 `settings` 冒烟 **10/10 PASS、5 图**（`pkg-r30-dev-smoke.log`：天气自动→晴→雨→雾→自动 + 较场口 pickup/delivery 设施面板 + 南滨路泊位「交付并结算本趟」行）；0 Fatal/Assertion；清 `Windows\artifacts`、`Windows\Shanhai\Saved` 后恢复 55 文件。
- **r30 Shipping**：`artifacts\package_r30_ship\Windows`，**39 文件 / 2,467,540,760 B = 2,353.2 MiB**；BuildCookRun 276.57 s（`pkg-r30-ship.log`）；`verify-r30-ship.log` 品牌 **0.10.2 2/2 OK**；`Shanhai-Win64-Shipping.exe -ShanhaiScript=world` 冒烟 **exit=0、15 图**（菜单 3 + 三城 + 走廊 + journey 抵西安）；清产物后恢复 39 文件。
- **旧包**：r29（0.10.1 第一人称）、r28（0.10.0 M5）、r27 Dev、r26 Dev/Shipping 保留；**r30 包内未重打 README/CREDITS**（许可文件随包）；`package.ps1`/`verify_brand.ps1` 已恢复无 BOM。
- **commit / push**：0.10.2 源码/文档/截图/日志已提交并推送 `origin/main`（推送回执 + `git ls-remote origin main` 核对；精确提交见 `git log` 顶部与最终交付答复）。

### r31 打包与校验（0.10.3 · 2026-12-22 深夜）

- **r31 Dev**：`artifacts\package_r31_dev\Windows`，**55 文件 / 2,689,719,416 B = 2,565.1 MiB**；BuildCookRun **202.50 s**（`pkg-r31-dev.log`）；`verify-r31-dev.log` 品牌 **0.10.3 2/2 OK**。根启动器 `cockpit` 冒烟：**exit=0、3 图**（`pkg-r31-dev-smoke.log`：日志确认 `12 cab modules lowered` + `MOD_Steer_Column attached to scaled wheel pivot (0.84)` + `cockpit tour complete: 3 first-person shots`；0 Fatal/Assertion），图归档 `m5-fp/04b,05b,06b`；清 `Windows\artifacts`、`Windows\Shanhai\Saved` 后恢复 55 文件。
- **r31 Shipping**：`artifacts\package_r31_ship\Windows`，**39 文件 / 2,467,541,784 B = 2,353.2 MiB**；BuildCookRun **220.01 s**（`pkg-r31-ship.log`）；`verify-r31-ship.log` 品牌 **0.10.3 2/2 OK**。`Shanhai-Win64-Shipping.exe -ShanhaiScript=world` 冒烟：**首跑仅落 5 图即 exit=0（无错误日志、原因未确认）；复跑 15 图 exit=0**（菜单 3 + 三城 + 走廊 + journey 抵西安；以复跑为准，复跑后清产物恢复 39 文件）。Shipping 不落外部 `-abslog`，用户目录 `%LOCALAPPDATA%\Shanhai\Saved` 为历史冒烟数据、未动。
- **旧包**：r30（0.10.2）、r29（0.10.1）、r28（0.10.0）、r27/r26 保留；r31 包内未重打 README/CREDITS；`package.ps1`/`verify_brand.ps1` 恢复无 BOM。
- **commit / push**：0.10.3 源码/文档/截图/日志已提交并推送 `origin/main`（回执 + `git ls-remote` 核对；提交号见 `git log` 与最终答复）。

## 实机画面（M5 · 0.10.x）

**8 个目录：0.10.0 的 6 个目录 / 161 张 1440×900 + `m5-fp`（19 PNG + 2 参考 JPG：ETS2 s04/s35 与旧/新默认、0.10.1 历史 04a/05a/06a/15a、0.10.3 新图 04–09、r31 包内冒烟 04b–06b、对比图 10–12、日志）+ `m5-settings`（5 图 + 日志）**，均来自实跑；`m5-ui` 在 0.10.2 已刷新 18 图；`m5-world`、`m5-regression` 另含回归图与日志。精选：

| 联运公司 · 总览（6 tab 之一） | 司机（12 名 / 真出车） |
|---|---|
| ![m5-overview](docs/screenshots/m5-ui/ue-m5-ui-03-company-overview.png) | ![m5-drivers](docs/screenshots/m5-ui/ue-m5-ui-06-company-drivers.png) |
| **全屏路网地图（V）** | **公司起步 5 步引导** |
| ![m5-map](docs/screenshots/m5-ui/ue-m5-ui-17-nav-map.png) | ![m5-guide](docs/screenshots/m5-ui/ue-m5-ui-14-guide.png) |
| **Shacman + 厢式挂车（Chase 左后 3/4）** | **12:00 雨（湿路/雨丝/SSR）** |
| ![m5-truck](docs/screenshots/m5-truck/05-box-3p-chase.png) | ![m5-rain](docs/screenshots/m5-weather/m5-weather-05-1200-noon-rain.png) |
| **重庆 · 李子坝长坡（高程机位）** | **自有挂车专线（市场第 4 tab）** |
| ![m5-elev](docs/screenshots/m5-world/ue-wc-chongqing-07-elev-climb-lizi.png) | ![m5-own](docs/screenshots/m5-ui/ue-m5-ui-09-market-own-trailer.png) |

| 目录 | 内容 |
|---|---|
| [`docs/screenshots/m5-ui/`](docs/screenshots/m5-ui/) | 18 张：存档 2 / 公司 6 tab 6 / 市场自有挂车与货类 3 / 成就 1 / 确认 1 / 引导 1 / 设施 1 / 导航 HUD+地图 3（`m5-ui.log` 归档在 `m5-regression/`） |
| [`docs/screenshots/m5-weather/`](docs/screenshots/m5-weather/) | 16 张：07:00/12:00/17:00/21:30 × 晴/雨/雾 12 + 驾驶室雨刷 2 + 正午雨驾驶室 1 + 湿路近景 1；`weather-run6.log`（run5 历史） |
| [`docs/screenshots/m5-truck/`](docs/screenshots/m5-truck/) | 12 张：三挂车 Close / 无挂车 / Chase / 坡道 / 驾驶室 / 4 涂装 / 23m 正后对比；`truck-run.log`、`truck-build.log`、`truck-import.log`、`README.md` |
| [`docs/screenshots/m5-company/`](docs/screenshots/m5-company/) | 9 张：公司 6 tab 实拍（`ue-gc-company-*`）+ 3 槽页 3 张（`ue-gc-slots-*`） |
| [`docs/screenshots/m5-regression/`](docs/screenshots/m5-regression/) | 旧玩法回归 18 张（career 4 / explore 4 / market 5 / multistop 5）+ `m5-ui.log`、`m5-slots.log`、`m5-company.log`、`m5-old-*.log` 等日志（共 29 文件） |
| [`docs/screenshots/m5-world/`](docs/screenshots/m5-world/) | 88 张：nav 8 + elev 4 + 重庆 33 + `regression/` 43（西安 13 / 成都 16 / 走廊 14）；`wc-nav9.log`、`wc-chongqing-nav3.log`、`m5-{xian,chengdu,corridor}.log` |

## 历史：M4 连续世界重构（0.9.0 · 2026-12-22）

> 以下 M4 内容保留为历史（0.9.0；含 r27 反馈优化轮与 r26/r27 包记录）；M5 当前状态以上文为准。
>
> **2026-12-22 反馈优化轮（r27 Dev 已出；r27 Shipping/bench 未做）**：主菜单改为 Natural Earth 中国公路网+川渝陕放大图；第一人称眼点/FOV/后视镜重调；新增 `BuildCityDepth` 街景纵深、河岸/盲道/铺装细节与扫描件 `S4_MarketHouse`（山海茶铺）。三城脚本仍 `PASS (XL-A)`，新截图 `docs/screenshots/165–177`；详见 [`docs/FEEDBACK_OPTIMIZATION.md`](docs/FEEDBACK_OPTIMIZATION.md)。**可运行新包**：`artifacts\package_r27_dev\Windows\Shanhai.exe`（55 文件 / 2,547.0 MiB，品牌 2/2，根启动器 cockpit 冒烟 3 图通过）；r26 Dev/Shipping 保留为旧版；本轮**未重跑 bench、未打 r27 Shipping**。

### M4 进度表（05:55 HKT · 如实）


| 模块 | 状态 | 证据/入口 |
|---|---|---|
| 连续世界（同一无缝 World） | ✅ 实跑 | 重庆 XL-A 23.27 km/8 区 → **渝陕走廊 17.04 km/3 区** → 西安 24.77 km/8 区；另成渝走廊 16.38 km/3 区 接成都 26.89 km/8 区；zone 流式（≤320 m 预建/离开卸载）；`journey` 实跑 19 zones / **65.08 km**（CQ 8 + 渝陕 3 + XA 8），跨区边界 S=23445 正常；主菜单城市/路线选择；`cb-world.log`（0 Fatal/Ensure/Save failed）；笔记 [`WORLD_CORE_NOTES.md`](docs/WORLD_CORE_NOTES.md)；截图 114–128 |
| 城际走廊（2 条） | ✅ 两条 PASS | **渝陕 G65 17.04 km**：3 服务区（渝北/华蓥山/临潼）+ 华蓥山隧道 260 m + 嘉陵江特大桥 280 m + 临潼兵马俑（S=13700）+ 3 停靠；**成渝 G85 16.38 km**：2 服务区（大足/内江）+ 缙云山隧道 260 m + 沱江特大桥 280 m + 2 停靠；断言 `PASS (full corridor)`（`cb-world.log`/`cb-corridor.log`）；[`CORRIDOR_M4.md`](docs/CORRIDOR_M4.md) |
| 三城 XL-A | ✅ 三城全 PASS | **重庆** 23.27 km / 8 区 / **616 栋**（246 扫描+370 mint）/ 121 塔 / 6 地标 / 35 停靠；**西安** 24.77 km / 8 区 / **556 栋**（147 扫描）/ 98 塔 / 5 地标 / 32 停靠；**成都** 26.89 km / 8 区 / **642 栋**（197 扫描）/ 130 塔 / 8 地标 / 32 停靠；`PASS (XL-A)`（`wc-chongqing-v3.log`/`cx-xian3.log`/`cc-chengdu-final2.log`）；建筑目标经 lead 调整 250–400 → **500–650**（650 上限下取街墙+老街连排+行道树/塔楼/河景折中）；每城 3 机制（重庆山城坡道/两江夜景急送/火锅生鲜冷链；西安古城墙环线/文物易碎专运/文旅夜游线；成都川西平原绿道环线/川味美食专送/熊猫文旅线）；[`CITY_CHONGQING_M4.md`](docs/CITY_CHONGQING_M4.md)/[`CITY_XIAN_M4.md`](docs/CITY_XIAN_M4.md)/[`CITY_CHENGDU_M4.md`](docs/CITY_CHENGDU_M4.md) |
| 地标复刻（SOP） | ✅ **19/19 PASS** | 重庆 6（洪崖洞/来福士/解放碑/李子坝/长江索道·东水门大桥/盘龙立交）+ 西安 5（大雁塔/城墙·永宁门/钟楼+鼓楼/回民街夜市/兵马俑）+ 成都 8（宽窄巷子/熊猫基地/锦里/春熙路·IFS/天府广场/杜甫草堂/环球中心/安顺廊桥）；22 张 compare 图；全部 lead 逐张看图核验（多件 R1 FAIL→整改→R2 PASS）；审计 [`SOP_STATUS.md`](docs/landmark_refs/SOP_STATUS.md) |
| 玩法 v4 + UI | ✅ 4 脚本 ALL PASS | 货运市场 16 动态单 + 每日挑战 3 + 特色 15；多停靠 E 装/卸（重庆三站单 3★ 4965 分项对上）；探索/到访/城市 mastery/23 成就；经营（4 车/3 城车库/司机/贷款/信用/公司等级）；存档 v4 全新（旧 v1/v2/v3 归档 `legacy_v{1,2,3}` 不迁移；损坏 `.corrupt`；v4 `.bak` 可恢复）；`market`/`explore`/`career`/`multistop` ALL PASS（`gc-market5/explore3/career3/multistop5.log`）；[`GAMEPLAY_M4_DESIGN.md`](docs/GAMEPLAY_M4_DESIGN.md)；截图 140–149 |
| bench（2 scene × 3 preset × 2 repeat，25 s，warm-up 4.5 s） | ✅ 全过门槛 | **city（重庆主城 S=120）** High 99.3/96.2 avg（1%low 60.6/50.3，p99 14.35/15.68 ms）；Medium 106.2/105.8；Low 133.7/128.3；**highway（渝陕走廊 S=2480，17.04 km 终版）** High 114.1/106.3（1%low 99.8/55.3，p99 9.77/14.28 ms）；Medium 110.0/115.0；Low 137.9/140.8；`wc-bench-clean.log` + `wc-bench-highway-final.log`（图/表见 [`RELEASE_MATERIALS.md`](docs/RELEASE_MATERIALS.md)） |
| 去船/运河 + 去 Web 原型 | ✅ 完成 | 代码/资产/旧场景/旧菜单/旧脚本/旧 Web 原型/旧截图 01–113 已删；存档/成就/合同去运河；M3 文档移 `docs/legacy/`；`4bf9f01`/`6250f0d`/`9a79445`；旧版在 tag `legacy-shanhai-r25` |
| 打包 / QA / 发布文档 | 🟡→见 §验收 | r26 Dev/Shipping 打包、`verify_brand`、新包实跑结果与最终签核见下方「验收与如实状态」及 [`RELEASE_CHECKLIST.md`](docs/RELEASE_CHECKLIST.md)；文档：[`STORE_PAGE.md`](docs/STORE_PAGE.md)、[`CHANGELOG.md`](docs/CHANGELOG.md)、[`QA_CHECKLIST.md`](docs/QA_CHECKLIST.md)、[`RELEASE_MATERIALS.md`](docs/RELEASE_MATERIALS.md) |

## 地标复刻：参考图 vs 复刻（Reference vs Replica）

> **M5 口径（2026-12-22）**：官方地标目标统一为 **20 个**（重庆 6 / 西安 6 含临潼兵马俑 / 成都 8；`landmark_all` 要求 20；城市断言仍 6/5/8）。下文为 M4 时期的 **19/19** 历史验收记录（兵马俑当时记在走廊）；条目与对比图仍有效，互认口径以 20 为准。

**SOP（用户 2026-12-22 指定，已写入 [`AGENTS.md`](AGENTS.md) §1 与 [`docs/LANDMARK_SOP.md`](docs/LANDMARK_SOP.md)）**：
**先联网找参考图（记来源/许可）→ 选扫描件/CC0 → 写拼装规划 `_plan.md` → 拼接 → 验收 `_review.md`（FAIL 重做）→ 参考图 vs 复刻并排对比图 `_compare.png`**。每件 6 项齐全 + lead 看图核验才进入本节；未验收的不放。

### 重庆 · 洪崖洞（吊脚楼夜景群）— SOP PASS ✅
![洪崖洞：参考图 vs 复刻（夜景）](docs/landmark_refs/chongqing/cq_hongyadong_compare.png)

**参考图（4 张；来源/作者/许可见 [`docs/landmark_refs/chongqing/SOURCES.md`](docs/landmark_refs/chongqing/SOURCES.md)）**

| 夜景全景（Pexels #14785197） | 近景重檐（Pixabay #7094943） |
|---|---|
| ![参考夜景](docs/landmark_refs/chongqing/cq_hongyadong_ref_night.jpg) | ![参考近景](docs/landmark_refs/chongqing/cq_hongyadong_ref_night_2.jpg) |
| **细节：灯笼/木格窗** | **对岸全景（含崖壁/江面）** |
| ![参考细节](docs/landmark_refs/chongqing/cq_hongyadong_ref_detail.jpg) | ![参考全景](docs/landmark_refs/chongqing/cq_hongyadong_ref_pano.jpg) |

**复刻（Blender Cycles 预览；游戏尺度简化 60.2 × 28.4 × 38.55 m，真实约 75 × 30 × 79 m）**

| 夜景（含江面倒影/远景剪影） | 正立面 | 45° |
|---|---|---|
| ![复刻夜景](public/models/landmarks/chongqing/previews/cq_hongyadong_night.png) | ![复刻正面](public/models/landmarks/chongqing/previews/cq_hongyadong_front.png) | ![复刻45°](public/models/landmarks/chongqing/previews/cq_hongyadong_f34.png) |

- **交付**：`public/models/landmarks/chongqing/cq_hongyadong.glb`（27.6 MB，422,610 tris，52 材质，贴图 ≤1024²，底 z=0、正面朝 +Y）+ [`manifest.json`](public/models/landmarks/chongqing/manifest.json) + [`SOURCES.md`](public/models/landmarks/chongqing/SOURCES.md)、[`_plan.md`](docs/landmark_refs/chongqing/cq_hongyadong_plan.md)、[`_review.md`](docs/landmark_refs/chongqing/cq_hongyadong_review.md)（PASS，2 轮整改：屋顶角"牛角"→修公式、窗光过曝→压低调色、浅色圆丘崖壁→换花岗岩崖体）。
- **拼装**：Megascans 扫描楼 S1–S3（减面）+ mint.gg CC0 酒楼/骑楼/木屋/町屋 24 栋 + 程序化翘角瓦顶 7 座/金脊金顶/24 栋暖窗/红灯笼串 12 组/「洪崖洞·重庆老火锅·巴渝人家·山城小面」招牌/木吊脚廊 19 柱/granite 崖壁 4 块/条石堡坎/滨江步道；江面倒影为预览场景，不入 GLB。
- **已披露简化**：真实 11 层压为 5 级台地、高 79→38.6 m 便于城市落位；夜景灯光偏均匀（对比参考的暖金层次仍有差距，后续可再迭代）。

### 重庆 · 来福士 / 朝天门（Raffles City · Chaotianmen）— SOP PASS ✅（第 2 轮整改通过）
![来福士 / 朝天门：参考图 vs 复刻（夜景）](docs/landmark_refs/chongqing/cq_raffles_compare.png)

**参考图（Pexels #32630841 等 4 张 → [`SOURCES.md`](docs/landmark_refs/chongqing/SOURCES.md)）**

| 夜景（Pexels） | 日景 |
|---|---|
| ![来福士参考夜景](docs/landmark_refs/chongqing/cq_raffles_ref_night.jpg) | ![来福士参考日景](docs/landmark_refs/chongqing/cq_raffles_ref_day.jpg) |

**复刻预览**：`previews/cq_raffles_{front,f34,night}.png`

| 夜景（暖橙红通体灯 + 江面倒影） | 45° |
|---|---|
| ![来福士复刻夜景](public/models/landmarks/chongqing/previews/cq_raffles_night.png) | ![来福士复刻45°](public/models/landmarks/chongqing/previews/cq_raffles_f34.png) |

- **交付**（`75000e3`，取代 `a6df1e9` 第 1 版）：`cq_raffles.glb` 7.2 MB / 133,952 tris / 112×92.08×222.85 m；4 栋帆形收分玻璃主塔（222/210/218/208 m）+ 2 副塔（163/169 m）+ 97 m 水晶连廊 + mint.gg CC0 商业裙楼；自生成幕墙 PBR（`glass_base`/夜间自发光 `glass_emit`，1024²）+ 游船/码头/滨江广场/灯杆/树；贴图 ≤1024²，底 z=0、正面 +Y。
- **lead 两次验收（真 FAIL→重做）**：第 1 轮 agent 自评 PASS（`a6df1e9`）→ **lead 看图复审 FAIL**：参考夜景是通体暖橙红/金色灯光，复刻却是蓝白冷色塔 + 白色连廊，色温/氛围相反；连廊偏厚方、主塔偏直。→ 整改：重写夜间自发光（整面暖橙红/琥珀金渐变 + 逐层亮橙水平带 + 24% 暖窗）、连廊 13.8→11 m 收薄/24 白肋/暖金内透、主塔收分 43/36%→54/46% + 弧线内收、相机下移纳入江面暖橙倒影 → 第 2 轮 **PASS**（review 记录完整轮次）。
- **简化**：真实 ~350 m 塔/250 m 连廊压到 ~220 m/97 m；近看幕墙分格/结构细部简化。

### 重庆 · 解放碑 / 观音桥商圈（人民解放纪念碑）— SOP PASS ✅
![解放碑 / 观音桥商圈：参考图 vs 复刻（夜景）](docs/landmark_refs/chongqing/cq_jiefangbei_compare.png)

**参考图（Pexels #6729148 等 4 张 → [`SOURCES.md`](docs/landmark_refs/chongqing/SOURCES.md)）**

| 黄昏碑体近景（Pexels） | 夜景 |
|---|---|
| ![解放碑参考黄昏](docs/landmark_refs/chongqing/cq_jiefangbei_ref_dusk.jpg) | ![解放碑参考夜景](docs/landmark_refs/chongqing/cq_jiefangbei_ref_evening.jpg) |

**复刻预览**：`previews/cq_jiefangbei_{front,f34,night}.png`（下图：45° / 夜景）

| 45° | 夜景 |
|---|---|
| ![解放碑复刻45°](public/models/landmarks/chongqing/previews/cq_jiefangbei_f34.png) | ![解放碑复刻夜景](public/models/landmarks/chongqing/previews/cq_jiefangbei_night.png) |

- **交付**：`cq_jiefangbei.glb` 11.6 MB / 166,003 tris / 98×77×78.3 m；**28.3 m 八角石质人民解放纪念碑**（三段基座 + 收分碑身 + 四面钟 + 八角金冠/顶珠/旗杆 + 竖排金色「人民解放纪念碑」）+ 61 m 步行广场（石铺地/8 球灯柱/4 花坛/长椅/6 树）+ 5 栋 mint.gg CC0 商圈玻璃/办公楼（30–68 m）+ 3 面 LED 大屏（「解放碑步行街」「重庆火锅」）+ 入口招牌；贴图 ≤1024²。
- **验收**：轮廓（八角碑+钟+顶冠+楼群+大屏）、碑高 28.3 m≈真实 27.5 m、细节（钟面/金字/球灯柱/花坛）、夜景灯光 PASS。
- **lead 备注（不阻断，可迭代）**：周边 5 栋为 CC0 楼体块 + 稀疏暖窗，近看偏简；参考黄昏粉红泛光 vs 复刻暖金/石材本色——第一眼可辨为解放碑，但氛围不如参考浓烈，列为后续打磨项。

### 西安 · 大雁塔（Giants Wild Goose Pagoda）— SOP PASS ✅
![大雁塔：参考图 vs 复刻](docs/landmark_refs/xian/xa_giant_pagoda_compare.png)

**参考图（Wikimedia Commons + 实拍；来源/许可 [`docs/landmark_refs/xian/SOURCES.md`](docs/landmark_refs/xian/SOURCES.md)）**

| 白天近景（Wikimedia Commons · Alex Kwok） | 砖色/侧影 | 夜景 |
|---|---|---|
| ![参考近景](docs/landmark_refs/xian/xa_giant_pagoda_ref.jpg) | ![参考侧景](docs/landmark_refs/xian/xa_giant_pagoda_ref_2.jpg) | ![参考夜景](docs/landmark_refs/xian/xa_giant_pagoda_ref_night_fountain.jpg) |

**复刻预览**：正面 / 45° / 夜景（`public/models/landmarks/xian/previews/xa_giant_pagoda_{front,f34,night}.png`）

| 正面 | 45° | 夜景 |
|---|---|---|
| ![正面](public/models/landmarks/xian/previews/xa_giant_pagoda_front.png) | ![f34](public/models/landmarks/xian/previews/xa_giant_pagoda_f34.png) | ![夜景](public/models/landmarks/xian/previews/xa_giant_pagoda_night.png) |

- **交付**（`130aaf3`）：`xa_giant_pagoda.glb` 7.54 MB / 65,958 tris / 贴图 ≤1024²；bbox 124×104×65.98 m（含 16 唐灯、2 石碑、2 石狮、2 石灯、石栏、前后台阶的唐风广场）；[`manifest.json`](public/models/landmarks/xian/manifest.json)、[`SOURCES.md`](public/models/landmarks/xian/SOURCES.md)、[`_plan.md`](docs/landmark_refs/xian/xa_giant_pagoda_plan.md)、[`_review.md`](docs/landmark_refs/xian/xa_giant_pagoda_review.md)。
- **按参考图纠偏**：mint.gg 的 `big-wild-goose-pagoda` 是红木楼阁+外挑栏杆，**不采用**；按参考实拍做 7 层方形砖塔（25.0→12.8 m 逐层收分、叠涩砖檐、四面半圆券门+石券脸、暖灰砖扫描 PBR、灰瓦攒尖+鎏金塔刹 5 m、蓝底金字「大雁塔」匾），砖石用扫描 PBR，塔刹/石狮/石灯用旧套件与免费素材。
- **验收**：第 1 轮 FAIL（叠涩/墙角共面 z-fight 黑带、砖缝过密、夜景上射灯不足上部全黑、总高偏高）→ 整改后第 2 轮 PASS。**lead 复审 PASS**（轮廓/层数/叠涩/券门/塔刹/夜景灯光与参考一致）；备注：砖面比真实更干净、缺风化斑驳，远景砖缝偏细，可后续追加旧化。

### 重庆 · 李子坝轻轨穿楼 — SOP PASS ✅
![李子坝：参考图 vs 复刻](docs/landmark_refs/chongqing/cq_liziba_compare.png)

- **参考图**：Pexels #13359809 低机位实拍（3 张 → [`SOURCES.md`](docs/landmark_refs/chongqing/SOURCES.md)）；**复刻预览**：`previews/cq_liziba_{front,f34,night}.png`。
- **交付**（`8386eed`）：`cq_liziba.glb` 9.14 MB / 160,054 tris / 74×37.6×29.31 m；9 层住宅（下段 4 层砖楼 + **5–7 层贯通站体** + 上段 2.5 层），轨道梁 ±29 m + 4 座白 T 墩/盖梁；6 节编组单轨（4 节自建白漆绿腰线车身 + 2 个 mint.gg CC0 车头，~50 m）；「李子坝站 Liziba」绿底白字横/竖牌 + CRT 2 号线；观景平台/栏杆/台阶/彩绘堡坎/苔石坡/树/灯杆；贴图 ≤1024²。
- **验收**：穿楼层位、站体开口、单轨列车、站牌、观景台、坡地环境 PASS。**备注**：复刻为正面平视、列车/楼体旧化弱于实拍（略干净、低模感），列为可迭代。

### 重庆 · 长江索道 / 东水门大桥 — SOP PASS ✅
![长江索道/东水门大桥：参考图 vs 复刻](docs/landmark_refs/chongqing/cq_cablecar_bridge_compare.png)

- **参考图**：Pexels #32660207 索道越江实拍（5 张 → [`SOURCES.md`](docs/landmark_refs/chongqing/SOURCES.md)）；**复刻预览**：`previews/cq_cablecar_bridge_{front,f34,night}.png`。
- **交付**（`df27c14`）：`cq_cablecar_bridge.glb` 2.81 MB / 41,504 tris / 188.2×26.5×57.6 m；180 m 东水门桥段 = 2 座 56 m 白 A 形塔 + 64 根扇形拉索 + 红橙双层 Warren 桁梁 + 4 车道桥面/护栏/24 路灯 + 桥墩桥台；桥前长江索道 = 2 座 42.5 m 钢格构塔 + 双承重/牵引索 + 2 个 mint.gg CC0 红缆车（2.7×，暖窗）；夜间塔/桁架轮廓灯 + 航空灯。
- **验收**：白 A 塔 + 扇形索 + 红橙双层桁梁 + 红色缆车 + 江面倒影，与参考同构 PASS。**备注**：索道塔/桥为程序化钢构（允许结构件），模型轻量（41.5k tris），近看细部有限。

### 重庆 · 盘龙 / 黄桷湾立交 — SOP PASS ✅
![盘龙/黄桷湾立交：参考图 vs 复刻](docs/landmark_refs/chongqing/cq_panlong_interchange_compare.png)

- **参考图**：Unsplash 城市立交航拍等 4 张 → [`SOURCES.md`](docs/landmark_refs/chongqing/SOURCES.md)；**复刻预览**：`previews/cq_panlong_interchange_{front,f34,night}.png`。
- **交付**（`78487d0`）：`cq_panlong_interchange.glb` 15.91 MB / 334,519 tris / 182×176×32.79 m（桥面最高 25.6 m）；**6 条高架匝道叠 4 层**（2 环 + S 跨线 + 对角主线 + 沿江弧线 + 连接道）+ 3 条地面干道；沥青车道、混凝土箱梁/护栏/圆柱墩/盖梁、60+ 路灯（暖/冷白）、琥珀护栏灯线、绿色门架牌「黄桷湾立交」「盘龙立交」、14 树 + 10 灌木、11 辆 CC0 车。
- **验收**：多层匝道堆叠/桥墩/路灯/指路牌/车流，与参考的立体立交意象一致 PASS。**备注**：compare 为孤岛式展示（平坦草地/灰底无周边绿化与楼群，参考是绿化环绕的城市立交）——实机放入重庆街景后更佳，可迭代补绿化/周边。

### 西安 · 城墙 / 永宁门（Xi'an City Wall · Yongning Gate）— SOP PASS ✅
![西安城墙/永宁门：参考图 vs 复刻](docs/landmark_refs/xian/xa_citywall_compare.png)

- **参考图**：Klook 永宁门航拍（瓮城/护城河）+ Pexels 夜拍城楼/砖券洞等（[`SOURCES.md`](docs/landmark_refs/xian/SOURCES.md)）；**复刻预览**：`previews/xa_citywall_{front,f34,night}.png`（另见 aliases `xa_yongningmen.glb`）。
- **交付**（`1c5d1e1` + `035be6a` 修图）：`xa_citywall.glb` 7.44 MB / 92,474 tris / 340×150×35.91 m；**300 m 灰砖城墙**（12 m 高 / 14 m 厚、99 垛口、女墙、4 马面、12 排水槽）+ **永宁门** 72×20×13 m 墩台三券洞（中洞 6.6×10.1 m 可穿行）+ 44 m 宽重檐城楼 + 64×35 m 瓮城与箭楼 + 蓝底金字「永宁门」匾 + 16 红灯笼 + 石狮 + 登城台阶 + 护城河/桥；mint `chinese-palace-hall` 重着色灰绿琉璃瓦+红柱（城楼/箭楼）+ Poly Haven 扫描砖石 PBR + 旧套件灯笼/石狮。
- **验收**：轮廓（城墙+城楼+箭楼+瓮城+护城河）、重檐灰绿瓦红柱、券门可穿行、石狮/匾额/灯笼 PASS。**第 1 版 compare 标题与小字重叠**（lead 打回）→ `035be6a` 重排标题/换清晰 Pexels 夜拍后通过。**备注**：墙体细部（砖雕/排水兽/登城马道）简化、瓦色偏鲜绿，可旧化。

### 西安 · 钟楼 + 鼓楼（Bell Tower & Drum Tower）— SOP PASS ✅（第 2 轮整改通过）
![钟楼：参考图 vs 复刻](docs/landmark_refs/xian/xa_bell_drum_tower_compare.png)

- **参考图**：intoTravelChina 钟楼日景 + Odynovo 钟楼夜景 + LocationScout 鼓楼夜景（5 张 → [`SOURCES.md`](docs/landmark_refs/xian/SOURCES.md)）；**复刻预览**：`previews/xa_bell_drum_tower_{front,f34,night}.png`、`previews/xa_drum_tower_{front,f34,night}.png`；鼓楼另有 `docs/landmark_refs/xian/xa_drum_tower_compare.png`。
- **交付**（`8df7797`）：`xa_bell_drum_tower.glb` 8.7 MB（钟楼，36.4 m）/ `xa_drum_tower.glb` 9.3 MB（鼓楼，36.6 m；别名 `xa_zhonglou.glb`/`xa_gulou.glb`）；**35 m 灰砖台基十字券洞** + 红柱回廊 + **三道层叠灰绿琉璃瓦檐**（下檐在台基内、中/上檐攒尖收分）+ 彩画额枋/斗拱排 + 发光木格窗 + 平座栏杆 + 旧化深砖 + 大鼓 + 「钟楼/鼓楼」匾 + 石狮/灯笼；夜景暖金轮廓 + compare 附夜景小图。
- **lead 两次验收**：第 1 轮 **FAIL**（平裙檐+小阁读作平顶亭、木构楼体太矮、红檐粗边、基座偏新、无夜景）→ 整改：木构加高至 ~76%、三重灰绿瓦檐、红柱/彩画/斗拱/平座栏杆分层、旧化砖、夜景图与双图 compare → 第 2 轮 **PASS**。**备注**：飞檐起翘/斗拱/瓦面细部仍简化、色块偏整，列为可迭代。

### 西安 · 回民街 / 钟鼓楼夜市（Muslim Quarter · Huimin Street）— SOP PASS ✅（第 2 轮整改通过）
![回民街：参考图 vs 复刻](docs/landmark_refs/xian/xa_huiminjie_compare.png)

- **参考图**：TripAdvisor 夜市街口实拍（Alamy 摊位近景仅内部参考不入 compare → [`SOURCES.md`](docs/landmark_refs/xian/SOURCES.md)）；**复刻预览**：`previews/xa_huiminjie_{front,f34,night}.png`（全夜渲）。
- **交付**（`7c640d4`）：`xa_huiminjie.glb` 29.6 MB / 385,282 tris / **36×98×12.28 m**（front-edge 原点=牌坊前缘，街段向纵深 98 m 不压路）；「回民街」红底金字大匾重檐绿瓦牌坊 + 红柱/青绿斗拱/27 红灯笼 + 20 暖黄灯泡 + **43 面发光中文招牌**（老孙家羊肉泡馍/肉夹馍/麻酱凉皮/甑糕/biangbiang 面/红柳烤肉/黄桂柿子饼…）+ **5 辆自建小吃摊车**（烤串炭槽/蒸笼/汤锅/蒸汽/暖灯）+ 19 位食客/摊主 + 扫描铺面与道具 + 街尾「回坊」照壁；木构檐廊/匾额/灯串/蒸汽。
- **lead 两次验收**：第 1 轮 **FAIL**（主 compare 是白天远景模型、前景大片灰白空场、街上无摊无人、无夜市烟火气）→ 第 2 轮全夜渲近景（牌坊红底金字大匾占前景 1/3 + 灯串/摊车/食客/回坊纵深）+ compare 主夜图+3/4 夜景 inset → **PASS**。**备注**：前景石阶略空、摊车蒸汽偏弱、人物为低模 CC0，可迭代。

### 成都 · 8 地标（宽窄巷子 / 熊猫基地 / 锦里 / 春熙路 / 天府广场 / 杜甫草堂 / 环球中心 / 安顺廊桥）— SOP PASS ✅（全部第 1 轮 FAIL → 第 2 轮整改通过）

> 第 1 轮 `d26e2d0` 被 lead 逐张打回（空广场/沙盘/低模熊猫/霓虹色/灰底）；第 2 轮 `cdba091` + `d6ff7e8` 换 Poly Haven HDRI + 参考构图机位 + 近景围合 + 去灰底 + 材质桶合并。8 张 compare 见 `docs/landmark_refs/chengdu/`；每件 review 记「第 1 轮 FAIL→整改→第 2 轮 PASS」。

#### 宽窄巷子（Kuanzhai Alley）— PASS ✅
![宽窄巷子：参考图 vs 复刻](docs/landmark_refs/chengdu/cd_kuanzhai_compare.png)
- `cd_kuanzhai.glb` 27.0 MB / 361,130 tris / 56×152×23.2 m：**9.8 m 宽窄巷**、两侧 30 开间二层木构檐廊 + 红柱/36 悬挂店招（三大炮/少城茶馆/宽窄…）+ 46 红灯笼 + 15 灯串 + 青石板街 + 侧溪石桥/木桥 + 16 叶云树冠；参考：宽窄巷子水巷实拍。**备注**：溪石桥未入主图、铺面略新。

#### 熊猫基地（Panda Base）— PASS ✅
![熊猫基地：参考图 vs 复刻](docs/landmark_refs/chengdu/cd_panda_compare.png)
- `cd_panda.glb` 26.5 MB / 397,934 tris / 108×88×15.8 m：3 只 hero 熊猫（成体侧背进食 + 幼崽 + 高栖台，做旧米白）+ 60+ 竹丛叶簇 + 9 叶云树冠 + 苔地/蕨/苔石/倒木 + 木平台护栏；3/4 近景机位。**备注**：熊猫偏圆润玩偶感、前景大叶簇略块状。

#### 锦里 / 武侯祠（Jinli · Wuhou Shrine）— PASS ✅
![锦里：参考图 vs 复刻](docs/landmark_refs/chengdu/cd_jinli_compare.png)
- `cd_jinli.glb` 32.1 MB / 461,338 tris / 54×128×23.5 m：重檐牌坊「锦里」金匾 +「西蜀第一街」+ 红柱绿瓦 + 石狮/红墙/石灯 + 古街 20 开间 + 戏台/武侯祠大殿 + 前场游客；参考：锦里牌坊实拍。**备注**：灯笼偏亮黄、牌坊色较艳。

#### 春熙路 / IFS 太古里（Chunxi Road · IFS）— PASS ✅
![春熙路：参考图 vs 复刻](docs/landmark_refs/chengdu/cd_chunxi_compare.png)
- `cd_chunxi.glb` 23.3 MB / 390,678 tris / 156.7×114.9×101.4 m：去霓虹；IFS 蓝玻璃幕墙塔角 + 幕墙竖梃/随机暖窗 + **16.5 m 爬墙大熊猫** + 玻璃裙楼 + IFS 标识 + 太古里黑金匾 + 行人；白天/蓝调仰拍。**备注**：爬墙熊猫仍有玩偶感、幕墙分格简。

#### 天府广场 / 双子塔（Tianfu Square）— PASS ✅
![天府广场：参考图 vs 复刻](docs/landmark_refs/chengdu/cd_tianfu_compare.png)
- `cd_tianfu.glb` 16.9 MB / 230,245 tris / 170.4×164.1×241.1 m：红橙金太阳神鸟/川剧脸谱 LED 幕墙双塔（自绘 `led_tianfu.png`）+ 金冠/尖顶 + 金环太阳神鸟 + 12 金文化柱 + 金红喷泉 + 外环灯海 + 周边楼群；蓝调夜渲。**备注**：LED 自绘风格化、亮部偏黄、周边楼群偏稀。

#### 杜甫草堂 / 浣花溪（Du Fu Thatched Cottage）— PASS ✅
![杜甫草堂：参考图 vs 复刻](docs/landmark_refs/chengdu/cd_dufu_compare.png)
- `cd_dufu.glb` 21.5 MB / 286,876 tris / 88×76×14.9 m：前景溪水倒影 + 苔岸蕨石 + 做旧茅屋群/暖窗/檐下灯笼 +「杜甫草堂」匾 + 中轴敞开 + 「少陵草堂」茅草碑亭 + 竹篱/柴门/红墙月洞门 + 19 叶云树冠 + 30 竹丛 + 盆栽；参考：草堂水景实拍。**备注**：叶云/蕨为程序化多边形叶、茅屋墙偏新。

#### 环球中心（Global Center）— PASS ✅
![环球中心：参考图 vs 复刻](docs/landmark_refs/chengdu/cd_global_center_compare.png)
- `cd_global_center.glb` 14.4 MB / 251,224 tris / 230.7×206.9×105.3 m：整面 162×79 m **红橙 LED 巨幕**（竖条光栅 + 太阳神鸟环×4 + 川剧脸谱×5 + 金波，自绘 `led_global.png`）+ 蓝正弦波顶线 56 段 + 金匾「环球中心 GLOBAL CENTER」+「新世纪环球中心」+ 暖红金喷泉广场/旗幡/路灯。**备注**：LED 偏图形/亮、广场喷泉车流偏稀；world 内为 04:17 版（LED 降亮前 30 s 的版本，差异极小）。

#### 安顺廊桥 / 九眼桥（Anshun Bridge）— PASS ✅
![安顺廊桥：参考图 vs 复刻](docs/landmark_refs/chengdu/cd_anlan_bridge_compare.png)
- `cd_anlan_bridge.glb` 20.5 MB / 347,549 tris / 148×127.3×48.3 m：深琥珀金瓦廊屋×3 + 瓦垄肋/金脊灯带 + **三层重檐主楼 4 道金裙檐 + 金宝顶/塔刹 ≈48 m** + 三孔石拱（暖金轮廓/水线金灯 31）+ 桥头牌坊/金亭 + 水面金倒影；参考：蓝调廊桥实拍。**备注**：天色偏亮紫、金裙檐板状、水面偏镜面。（首导 0 meshes 根因＝唯一含 `EXT_texture_webp`；优化器改 JPEG 剥离扩展后正常导入。）

### 西安 · 兵马俑 / 秦始皇帝陵博物院（Terracotta Army · Lintong）— SOP PASS ✅（第 2 轮整改通过）· 渝陕走廊临潼
![兵马俑：参考图 vs 复刻](docs/landmark_refs/xian/xa_bingmayong_compare.png)

- **参考图**：Wikimedia Commons《51714-Terracotta-Army.jpg》一号坑全景 + Pexels #29767812（Jan Dvorak 俯拍成排陶俑）+ #28844766（坑内列俑近景，Pexels License；原带水印 Alamy/NatGeo 参考已从仓库删除 → [`SOURCES.md`](docs/landmark_refs/xian/SOURCES.md)）；**复刻预览**：`previews/xa_bingmayong_interior.png`（坑内军阵主图）+ `_interior_night.png` + 外馆 `_front/_f34/_night.png`。
- **交付**（`d985ac4` R2）：`xa_bingmayong.glb` 51.1 MB / 382,591 tris / 1 mesh 25 prims / 21 张 ≤1024² 贴图 / **116×82×18.46 m**（front-edge 原点＝前广场前缘）；90×44 m 钢桁架展厅（天窗带/高侧窗/门廊+「秦始皇帝陵博物院」金匾）+ 广场石碑/闸机/售票亭/石狮/灯柱 + **62×32 m 夯土坑**（6 纵 2 横隔梁 7 过洞）；**118 尊陶俑** = 前部 7 排×12 列 84 席密阵 + 后 34 尊（Fab Pixol3d 立俑 1 尊完整 148k tris 主俑[7 壳片合并减面会破面，故不减面]、Fab 跪射俑 2 尊 + 115 尊 mint 重着色陶土持矛俑）；顶棚采光带 + 坑内暖光/夜光。
- **lead 两次验收**：第 1 轮 **FAIL**（主 compare 是外馆灰棚、坑内仅小 inset 且几乎空坑——52 尊撒 20 条坑道，无「陶俑军阵」；参考含 Alamy 水印）→ R2：坑收窄/隔梁改 6 纵 2 横 7 过洞，陶俑 52→118 尊、前部 7×12 密阵，Fab 立俑主俑 + 跪射俑前排；主预览/主 compare 改**坑道内低机位**（前景主俑 + 两列纵深 + 桁架天窗），外馆作 inset；参考换 clean Wikimedia/Pexels → **PASS**。**备注**：阵列密度远低于真实数千尊、其余陶俑为重着色低模、坑底为平整灰面（非真实坑道土坡）、Fab 立俑仅 1 尊完整（其余减面破面），列为可迭代。

**地标复刻合计 19/19 PASS**（重庆 6 + 西安 5 城内/临潼 + 成都 8；`xa_datangu` 未做不在清单；`xa_terracotta` 为 `xa_bingmayong` 别名同题）；逐件证据与备注见 [`docs/landmark_refs/SOP_STATUS.md`](docs/landmark_refs/SOP_STATUS.md)。

## 实机画面（M4 · `docs/screenshots/`）

**共 51 张 1440×900 实机截图（`docs/screenshots/114–164`）**，全部来自最终二进制（`-ShanhaiScript=world` / 三城 / `corridor` / 玩法脚本；0 Fatal/Ensure）。精选（完整清单与说明见 [`RELEASE_MATERIALS.md`](docs/RELEASE_MATERIALS.md)）：

| 连续世界：主菜单（重庆夜景） | 重庆 · 解放碑 / 洪崖洞 |
|---|---|
| ![menu](docs/screenshots/114-world-menu-chongqing.png) | ![cq](docs/screenshots/118-world-chongqing-hongyadong.png) |
| **西安 · 永宁门 / 大雁塔** | **成都 · 宽窄巷子** |
| ![xa](docs/screenshots/119-world-xian-yongningmen.png) | ![cd](docs/screenshots/121-world-chengdu-kuanzhai.png) |
| **渝陕走廊（17.04 km）· 嘉陵江特大桥 / 临潼** | **连续旅程 · 离开重庆 → 走廊 → 抵达西安** |
| ![bridge](docs/screenshots/123-world-corridor-bridge.png) | ![arrive](docs/screenshots/128-world-journey-xian-arrival.png) |
| **重庆 XL-A · 解放碑 / 洪崖洞** | **重庆 XL-A · 盘龙立交 / 长江索道** |
| ![cq150](docs/screenshots/150-chongqing-jiefangbei.png) | ![cq154](docs/screenshots/154-chongqing-panlong-interchange.png) |
| **西安 XL-A · 钟楼 / 回民街** | **成都 XL-A · 春熙路 IFS / 锦里** |
| ![xa156](docs/screenshots/156-xian-zhonglou.png) | ![cd161](docs/screenshots/161-chengdu-chunxi-ifs.png) |
| **成都 XL-A · 熊猫基地 / 天府广场** | **成都 XL-A · 安顺廊桥 / 杜甫草堂** |
| ![cd160](docs/screenshots/160-chengdu-panda-base.png) | ![cd162](docs/screenshots/162-chengdu-tianfu-square.png) |
| **玩法 · 货运市场（16 动态单 + 每日 3 + 特色 15）** | **探索 · 城市名片 / Mastery** |
| ![market](docs/screenshots/140-freight-market-16-offers.png) | ![explore](docs/screenshots/146-explore-city-cards-mastery.png) |
| **多停靠 HUD（三站单：取→转→卸）** | **车库经营（多车/车库/司机/贷款信用）** |
| ![multi](docs/screenshots/144-multistop-stop3-ready.png) | ![garage](docs/screenshots/148-garage-ops-trucks-garages.png) |

> 备注：`129–139` 为跨城/夜景亮点补充（李子坝、磁器口老街、朝天门码头、钟楼街、草堂茅屋、杜甫草堂老街、环球中心、临潼兵马俑、成渝沱江桥、宽窄巷、盘龙街）。已知取景局限（如实）：西安大雁塔机位被左上 HUD 卡遮住塔身大半、宽窄巷口 GLB 在 162 m 外几乎看不出、安顺桥机位偏左、临潼兵马俑在 corridor 巡拍机位入画有限（详情 [`WORLD_CORE_NOTES.md`](docs/WORLD_CORE_NOTES.md) §9、[`CITY_XIAN_M4.md`](docs/CITY_XIAN_M4.md) §9）。

## 快速开始（开发态）

```powershell
# 构建编辑器（含 -game 实跑）
& 'C:\Users\zunff\Epic Games\UE_5.9\Engine\Build\BatchFiles\Build.bat' ShanhaiEditor Win64 Development `
  -Project='C:\code\driver\unreal\Shanhai.uproject' -WaitMutex -FromMsBuild

# 连续世界（M4 回归 / M5 世界巡拍：主菜单 + 三城 + 渝陕走廊 + 出城→走廊→抵西安旅程）
UnrealEditor.exe "C:\code\driver\unreal\Shanhai.uproject" -game -windowed -ResX=1440 -ResY=900 -nosplash -log `
  -abslog=C:\code\driver\artifacts\ue\wc-world.log -ShanhaiScript=world -DisableAllScreenMessages

# M5 脚本：-ShanhaiScript=slots | company | ui | weather | truck | nav | chongqing | xian | chengdu | corridor
# 例：M5 UI 18 图（先备份 unreal/Saved；ui 脚本用 82,500 隔离测试档，非正式档）
UnrealEditor.exe "C:\code\driver\unreal\Shanhai.uproject" -game -windowed -ResX=1440 -ResY=900 -nosplash -log `
  -abslog=C:\code\driver\artifacts\ue\m5-ui.log -ShanhaiScript=ui -DisableAllScreenMessages
```
- 截图/日志输出在 `artifacts/`（gitignore）；原档备份 `artifacts/ue/orig-save/`（SHA-256 `72ABABD9…`）、M5 UI 测试档备份 `artifacts/ue/m5-ui-save-backup/`。
- 打包脚本 `package.ps1`（Dev/Shipping，品牌版本取 `DefaultGame.ini ProjectVersion`，当前 **0.10.2**）；`tools/win/verify_brand.ps1` 校验；**r30 打包/校验/冒烟由 lead 统一执行**（见「验收与打包（r28 › r30）」；旧 r29/r28/r27/r26 保留）。
- 资产导入：`python unreal/scripts/import_assets.py`（`SHANHAI_IMPORT_ONLY=<group>` 增量合并；`unreal/Content/Shanhai/` 为生成物，不入库）。
- M5 车头/挂车导入组：`SHANHAI_IMPORT_ONLY=truck/tractor_shacman,truck/trailer_box,truck/trailer_reefer,truck/trailer_flatbed`（细节见 [`M5_TRUCK_INTEGRATION.md`](docs/M5_TRUCK_INTEGRATION.md) §7）。

## 仓库结构

```
AGENTS.md                    项目规则（含地标复刻 SOP、协作/提交/UE 注意）
README.md                    本文件
docs/                        方案/设计/素材/地标参考图与审计；legacy/ = 已归档 M3 文档
  M5_SPEC.md / M5_ACCEPTANCE.md / M5_STATUS.md   M5 规格 / 验收报告 / 实时状态板
  M5_COMPANY_SPEC.md / M5_UI_SPEC.md / M5_WORLD_NAV_SPEC.md / M5_WEATHER_SPEC.md / M5_TRUCK_INTEGRATION.md / M5_TRUCK_ASSET_PLAN.md / M5_AUDIT_FINDINGS.md   M5 各线实现口径与审计
  M5_GAMEPLAY.md / CREDITS.md  M5 玩家向玩法说明 / 署名与许可（CC BY 4.0 等）
  MULTICITY_MASTER_PLAN.md   M4 总方案（决策/验收/架构/阶段）
  GAMEPLAY_M4_DESIGN.md      玩法 v4：市场/每日/多停靠/探索/经营/存档公式
  WORLD_CORE_NOTES.md        连续世界：坐标/zone 流式/配方表/地标接入/如何加城
  LANDMARK_SOP.md            地标复刻 SOP 细则
  ASSET_SHOPPING_LIST.md     素材需求与拼装规划；ASSET_CANDIDATES_M4.md 候选；FAB_SCANS.md / ASSET_SOURCES.md 台账
  landmark_refs/<city>/      每地标：参考图 *_ref*.jpg、SOURCES.md、*_plan.md、*_review.md、*_compare.png
  screenshots/               M4 实机截图（114–177）+ M5 实机截图（m5-*/ 共 186 PNG + 2 JPG：6 个 0.10.0 目录 161 张 + m5-fp 19 PNG/2 JPG + m5-settings 5 图；m5-truck/m5-weather 刷新为 0.10.3）
unreal/Source/Shanhai/       游戏源码（World*/CityRecipes/WorldGen/Truck/GameMode/UI/Career/Market/Explore/Auto…）
unreal/scripts/              import_assets.py 等
public/models/               运行时 GLB：landmarks/<city>/、scanned/、city_assets/、vehicles/、people/、props/、truck/（含 m5/ Shacman + 三挂车）、architecture/、bridges/、logistics/、vegetation/（含 SOURCES）
tools/blender/               Blender 拼装/渲染脚本（landmarks/<city>_*.py、scanned/、m5_truck/ 等）
assets/                      CC0 源贴图/音频；artifacts/ = 下载池/日志/临时产物（gitignore）
```

## 资产来源与许可要点

> **署名与许可（M5）**：[`docs/CREDITS.md`](docs/CREDITS.md) —— Shacman X6000 Highpoly（**mormphy，CC BY 4.0**）的署名、来源 URL 与修改说明；Scania / NoblecatSoft / Arsen Ismailov / NLM 已下载评估但未用于成品；项目原创 Plan B 三挂车与 `cab_interior`/`tractor`、CC0 木地板与其它素材。

- **M5 车头/挂车**：Shacman X6000 Highpoly by **mormphy**（**CC BY 4.0**；已转轴/缩放/拆 4 轮/藏蓝山海漆/新绘门贴与徽标/删原厂字标）；三挂车为项目原创 Plan B，木地板 Poly Haven CC0；Scania / NoblecatSoft / Arsen Ismailov / NLM 已下载评估但本轮未用于成品。署名/改动/来源 URL 见 [`docs/CREDITS.md`](docs/CREDITS.md)（完整台账 [`docs/ASSET_SOURCES.md`](docs/ASSET_SOURCES.md) §9、`public/models/truck/m5/SOURCES.md`）。**Shacman 为 CC BY，pack/README 须保留署名；商业发行前清标/换牌。**
- **地标复刻**：Megascans 免费扫描件（Fab Standard License）+ mint.gg CC0 模型 + Poly Haven CC0 + 作者免费/CC-BY 素材（如 Terracotta Warrior · Pixol3d，Stone Carved Lion · tingting Yang，Qianlong Incense Burner · artfletch，mint.gg CC0 等）；每件在 `SOURCES.md` 登记。已下载 Fab 素材清单见 `docs/FAB_SCANS.md` 与 `artifacts/fab_m4/`（本机，gitignore）。
- **参考图**：Wikimedia Commons / Pexels / Pixabay / Unsplash 等公开照片，仅作内部造型对照，不写入 GLB 贴图；逐张来源/许可见各地标 `docs/landmark_refs/<city>/SOURCES.md`。
- **用户口径**：真实城市名 + 真实地标；项目**暂不售卖、仅非商业原型**，商业发行前需复核图像/建筑/商标许可。
- 完整台账：[`docs/ASSET_SOURCES.md`](docs/ASSET_SOURCES.md)、[`docs/FAB_SCANS.md`](docs/FAB_SCANS.md)、[`docs/ASSET_CANDIDATES_M4.md`](docs/ASSET_CANDIDATES_M4.md)。

## 归档与清理
- **代码/内容归档**：`git tag legacy-shanhai-r25`（`95d1ac3`）= 最后完整 M3 版（山海城/山路/高速/海岸/运河/旧 web 原型/M3.5 合同内容/全部旧截图与发布文档）；需要旧世界时从该 tag 取。
- **已从当前主线移除**：旧 Three.js Web 原型（`src/`、`index.html`、`package.json`、`node_modules/`、`dist/`、`vite`/`ts` 配置、`scripts/final-verify.mjs`）；船/运河资产（`public/models/ship`、`tools/blender/ship-*`、`unreal/Content/Shanhai/ship`）；旧 `tools/asset-scout`；旧截图 `docs/screenshots/01–113`；M3 阶段文档移入 `docs/legacy/`（`ROADMAP_V2.md`、`STORE_PAGE.md`、`QA_CHECKLIST.md`、`PERF_*`、`DESIGN_M3_CARGO.md`、`FONT_PLAN.md`、`CONTENT_PLAN.md` 等 13 份）。
- **规范**：`artifacts/`、`unreal/Content|Saved|Intermediate|Binaries` 不入库；源码 UTF-8 无 BOM/CRLF；提交只 `git add` 自己文件。

## 当前结论（M5.3 · 0.10.3）

**发布结论：No-Go（0.10.3 · 非商业原型，暂不售卖；未达可上架标准）**
- 已完成：见上文「M5 概览 › 已完成并实跑 PASS（证据）」——存档/公司/UI/天气/车辆/世界/导航/旧回归均实跑 PASS；0.10.1 第一人称镜头/后视镜、0.10.2 缺口收尾（天气锁定设置、pickup/delivery 设施 E、司机地图、雨雾 bench）保持；**0.10.3 按用户反馈重排驾驶室仪表台**（仪表台 −18 / 仪表罩 −22 / 屏 −19 / 转向柱 −14 / 方向盘 −14 cm + 0.84×，相机不变；前窗开放区 34%→47%，仪表罩顶 46%→59%；`cockpit` 3 图、`truck` ALL PASS、`weather` ALL PASS）；**r31 Dev（55 文件/2,565.1 MiB，`cockpit` 冒烟 3 图）/ Shipping（39 文件/2,353.2 MiB，`world` 复跑冒烟 15 图）** 已打包、brand 0.10.3 2/2 OK；重制对比图 `m5-fp/10,11,12`；已推送 `origin/main`（0.10.3 提交，见 git log / 最终答复）。
- 未完成：自动 T 口 61.5° 物理转向自动化、多站合同进行中 pickup/delivery 设施面板 E、人工 QA、16:9 物料、可上架合规；无在线联运/油费/维修/疲劳/生存；夜间/雨+夜 bench 组合矩阵未做；其余限制见「未完成 / 限制（如实）」与 [`M5_SETTINGS_FACILITY.md`](docs/M5_SETTINGS_FACILITY.md) §6。
- 与「可上架」的差距：无安装器/卸载器、无代码签名、无 16:9 商店图/Logo/胶囊/Key Art/预告片/Press Kit、无人工键鼠全流程 QA/Win10 干净机测试、无英文 UI/手柄；**商业发行前须复核真实地标/参考图/CC-BY 署名（Shacman）/商标与素材许可**（当前仅内部非商业原型，用户口径「暂不售卖」）。
- 本 README 的「完成」仅指 **M5 工程里程碑（可运行原型 + 实跑验证 + 文档）**，不代表可公开发售。完整门禁见 [`RELEASE_CHECKLIST.md`](docs/RELEASE_CHECKLIST.md)、[`QA_CHECKLIST.md`](docs/QA_CHECKLIST.md)（M4/0.9.0 口径，发布前需按 M5 更新）。

## 历史：M4 验收与如实状态（0.9.0 · 06:05 HKT）

**已达成并实跑验证（全部 0 Fatal / Assertion / Ensure / Save failed）**
- **三城 XL-A**（最终二进制）：`chongqing` PASS — 23.27 km / 8 区 / 616 栋（246 扫描+370 mint）/ 121 塔 / 6 地标 placed 6/6 / 35 停靠 / maxBuildMs 1222；`xian` PASS — 24.77 km / 8 区 / 556 栋（147 扫描）/ 98 塔 / 5 地标 5/5 / 32 停靠 / maxBuildMs 1755；`chengdu` PASS — 26.89 km / 8 区 / 642 栋（197 扫描）/ 130 塔 / 8 地标 8/8 / 32 停靠 / maxBuildMs 4039（`wc-chongqing-v3.log`/`cx-xian3.log`/`cc-chengdu-final2.log`）。
- **两条城际走廊**：渝陕 G65 **17.04 km** / 3 服务区 / 隧道 260 m / 大桥 280 m / 临潼兵马俑 / 3 停靠 → `PASS (full corridor)`（`cb-world.log`）；成渝 G85 **16.38 km** / 2 服务区 / 隧道 260 m / 大桥 280 m / 2 停靠 → `PASS (full corridor)`（`cb-corridor.log`）；连续 `world` 旅程 19 zones / **65.08 km**（重庆 8 + 渝陕 3 + 西安 8，跨区边界 S=23445 正常、`placed xa_bingmayong parts=1`）。
- **地标 19/19 PASS**（lead 逐张看 compare；`docs/landmark_refs/SOP_STATUS.md`）；**玩法 4 脚本 ALL PASS**（`gc-market5.log`/`gc-explore3.log`/`gc-career3.log`/`gc-multistop5.log`）；**bench 6/6 组合全过门槛**（city + highway × High/Medium/Low × 2 repeats，详见上表与 [`RELEASE_MATERIALS.md`](docs/RELEASE_MATERIALS.md) §5）。
- **截图** `docs/screenshots/114–164` 共 **51 张**（1440×900；≥40 新图达标）；**文档**：[`STORE_PAGE.md`](docs/STORE_PAGE.md)、[`CHANGELOG.md`](docs/CHANGELOG.md)、[`QA_CHECKLIST.md`](docs/QA_CHECKLIST.md)、[`RELEASE_CHECKLIST.md`](docs/RELEASE_CHECKLIST.md)、[`RELEASE_MATERIALS.md`](docs/RELEASE_MATERIALS.md)、[`WORLD_CORE_NOTES.md`](docs/WORLD_CORE_NOTES.md)、[`CORRIDOR_M4.md`](docs/CORRIDOR_M4.md)、三城 `CITY_*_M4.md`、[`ASSET_SOURCES.md`](docs/ASSET_SOURCES.md)、[`FAB_SCANS.md`](docs/FAB_SCANS.md)。
- **r26 打包（Development / Shipping，品牌 0.9.0）**：Dev `artifacts\package_r26_dev\Windows` **55 文件 / 2,646,506,088 B（2523.9 MiB）**（Engine 27 + Shanhai 19 + Licenses 5 + 根 4；构建 3 分 36 秒）；Shipping `artifacts\package_r26_ship\Windows` **39 文件 / 2,424,494,856 B（2312.2 MiB）**（Engine 11 + Shanhai 19 + Licenses 5 + 根 4；构建 3 分 59 秒）；均含 OFL 字体/OFL 许可与 NOTICES 字体段。`verify_brand.ps1` 两包均 **OK（2/2 exe；FileVersion 0.9.0.0 / ProductVersion 0.9.0 / 图标 9 帧 / 描述「山海之间 · 中国公路模拟」）**（`artifacts/ue/verify-dev.log`、`verify-ship.log`）。**新包实跑**：Dev 包 `-ShanhaiScript=chongqing` → `PASS (XL-A)`（616 栋/6 地标/35 停靠，0 致命错误，14 图）；Shipping 包 `-ShanhaiScript=world` → 跑完并输出 15 张（菜单 3 + 三城 + 走廊 + journey 抵西安）。两包冒烟后已清运行产物（`Windows\artifacts`、`Windows\Shanhai\Saved`）。
- **非阻塞遗留（如实见 [`WORLD_CORE_NOTES.md`](docs/WORLD_CORE_NOTES.md) §9、[`CHANGELOG.md`](docs/CHANGELOG.md) 已知问题、QA §3）**：大雁塔世界机位塔身被左上 HUD 卡遮大半（未重拍）、宽窄巷口 GLB 在 162 m 外几乎看不出、安顺桥机位偏左、临潼兵马俑在 corridor 巡拍机位入画有限（`world` 12 只露馆体一角/被树挡）、成都宽窄/锦里/熊猫组件多致首建 0.8–4.0 s、成渝走廊 minR≈97 m（两处；渝陕 127 m）、回民街 compare 前景石阶略空/人物低模、多停靠左上「剩余 km」旧字段、动态单展示 km 为随机值、接单 toast 与多停靠条瞬态重叠、城区 13 m 外仍草地/缺围墙、无高程/水面 z=−9 追尾看不到、高速指示牌/支路路网/双向 journey 实拍未做、西安大唐不夜城独立地标未做（不在清单）。

**发布结论：No-Go（0.9.0 · 非商业原型，暂不售卖；未达可上架标准）**
- 与「可上架」的差距：无安装器/卸载器、无代码签名、无 16:9 商店图/Logo/胶囊/Key Art/预告片/Press Kit、无人工键鼠全流程 QA/Win10 干净机测试/反向旅程实拍、三城独有机制未逐条独立验收（现为合同/货类/标签/探索卡与市场机制说明）、无联机/英文 UI/手柄；**商业发行前须复核真实地标/参考图/CC-BY 署名/商标与素材许可**（当前仅内部非商业原型，用户口径「暂不售卖」）。
- 本 README 的「完成」仅指 **M4 工程里程碑（可运行原型 + 实跑验证 + 文档/两包）**，不代表可公开发售。完整门禁见 [`RELEASE_CHECKLIST.md`](docs/RELEASE_CHECKLIST.md)、[`QA_CHECKLIST.md`](docs/QA_CHECKLIST.md)。
