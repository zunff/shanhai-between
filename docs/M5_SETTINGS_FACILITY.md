# M5.2 缺口收尾（0.10.2 · 2026-12-22 晚）

> 承接 [M5_FIRST_PERSON.md](M5_FIRST_PERSON.md)（0.10.1）之后继续处理 M5 记录在案的规格缺口：设置页天气锁定 UI、货运站/仓库/门店生产 E 入口、司机在途路线/动态标记入全屏地图、雨态/雾态三档 bench。逐项只写已实跑的内容；仍未做的见 §6。

## 1. 设置页「天气锁定」（关闭缺口：无设置 UI）

- **位置**：`O` 设置面板现 5 行：画质预设 / 主音量 / **天气锁定** / 驾驶座视角（只读说明）/ 键位（只读说明）；卡片保持 360..1080 × 150..750。
- **交互**：选中第 3 行用 `A/D` 或 `←/→` 循环：**自动 → 晴 → 雨 → 雾 → 自动**；也可鼠标点四个药丸（自动/晴/雨/雾）。`W/S` 选中，`Esc/O` 或「返回」关闭。
- **数据/生效**：写入 `Career.WeatherMode`（-1 自动 / 0 锁晴 / 1 锁雨 / 2 锁雾，属于当前存档槽，随 `SaveCareer` 落盘，槽间独立）；立即作为天气运行时目标（`ShanhaiGameMode` 的 WMode 优先 debug 覆盖，否则 `Career.WeatherMode`），目标天候切换并平滑过渡。全局设置文件仍只存画质/音量/引导。
- **代码**：`ShanhaiGameMode.h/.cpp`（`SetWeatherModeSetting`、`AdjustSetting` 第 2 行、设置输入 `%5`/点击药丸、`RefreshUi` 镜像 `Ui.SettingsWeatherMode`）、`ShanhaiUI.h`（`SettingsRow[5]`、`SettingsWeatherPill[4]`）、`ShanhaiUI.cpp`（FLayout 新行高 72/盒高 64 + 4 药丸绘制）、`ShanhaiGameMode.h` 的 `FShanhaiUi::SettingsWeatherMode`。
- **验证（`settings` 脚本，`settings-test2.log`（归档 `m5-settings/settings-test.log`））**：默认 -1；自动→0 晴（TargetKind=Clear）；→1 雨（Rain）；→2 雾（Fog）；→-1 自动（TargetKind == `WeatherAt(seed,game)`）；每步 `Career.WeatherMode` 与 `Ui.SettingsWeatherMode` 一致、`saved=1 slot=1`。日志：`[Shanhai] Settings weatherMode -> ...`；截图 `docs/screenshots/m5-settings/ue-m5-settings-01-weather-auto.png`、`02-weather-rain.png`、`03-weather-fog.png`。
- F4 驾驶座视角仍独立（0.10.1）；`ShanhaiWeather.SetMode` 控制台调试命令保留。

## 2. 货运站 / 仓库 / 门店生产 E 入口（关闭缺口：面板仅 service/depot）

- **根因**：`FindFacilityPoiAtTruck()` 只匹配 `service`/`depot`；`pickup`/`delivery` 停靠点只能被多站/旧交付逻辑使用；kind=1 面板（接公司单/刷新货源/进市场）没有生产入口，也没有交付动作。
- **改动**：
  - `FindFacilityPoiAtTruck(bool bIncludeStops = false)`：默认仍 service/depot（多站流程用）；普通驾驶传 `true` 时加入 `pickup`（货运站/仓库/产地）与 `delivery`（门店/收货点），半径取 `max(P.Radius, 22m)`。
  - **普通驾驶 E**（非多站、低速 `<1.8m/s`、边沿触发）：在任意设施 POI 打开 `OpenFacilityPanel`；若不在设施点但在旧交付泊位（`bCanInteract`）则直接 `FinishRun()`；无匹配时不再依赖按住 E。
  - kind=1 面板：`pickup` 标题「货运站 · 仓库 · 产地」，`delivery` 标题「门店 · 收货点」；行：接一张公司承运单 / 刷新当地货源 / 进入货运市场 / 关闭；**在卸货泊位且 `Truck.bCanInteract` 时**前置「交付并结算本趟」行（`deliver` → `FinishRun()`），否则不显示（避免空动作）。
  - **多站合同保持原样**：进行中 `E` 仍专用于装卸/交付（`TryInteractStop`）；多站进行中服务区/车库仍可开面板；多站的 pickup/delivery 停靠点不抢 E。普通驾驶在 pickup/delivery 低速停靠时按 E 开 kind=1 面板（接公司单/刷新/市场）；在终点泊位按 E 出现「交付并结算本趟」。
- **代码**：`ShanhaiAutoGameplay.cpp`（`FindFacilityPoiAtTruck`、`OpenFacilityPanel`、`ExecuteFacilityAction`）、`ShanhaiGameMode.cpp`（Tick 的 E 分支）、`ShanhaiGameMode.h`（签名的默认参数）。
- **验证（`settings` 脚本 10 项全 PASS）**：
  - 重庆找到 pickup/delivery 停靠点；`FindFacilityPoiAtTruck(true)` 接受它（较场口 @760 delivery），`OpenFacilityPanel` → `kind=1 rows=4`（接公司单/刷新/市场/关闭），`type=delivery`；截图 `04-facility-stop.png`。
  - `WorldPlaceTruck(14450, 1.85, 0)`（重庆 DropS 卸货泊位）后 `Truck.bCanInteract=1`，`FindFacilityPoiAtTruck(true)` → 南滨路 delivery；面板 `kind=1 rows=5` 且 `deliver=1 enabled=1`；截图 `05-facility-delivery.png`。
  - 说明：「交付并结算本趟」行启用与 `deliver` 动作接线已断言；本轮未在 `settings` 脚本里真正执行该行（避免自动脚本结束于 Result）；其实现直接调用 `FinishRun()`，该结算路径已由 `career`/`multistop` 既有脚本实跑覆盖。
  - 回归：`ui`、`slots`、`company`、`multistop`、`career`、`market`、`explore` 全部 `DONE fails=0 / ALL PASS`（见 §5）。

## 3. 司机在途路线 / 动态位置入全屏地图（关闭缺口：只显示在卡片）

- **数据**：`Career.DriverStates` 的已雇司机，`OrderId` 非空且 `DepartMin <= GameMinutes < ArriveMin` 视为在途；用 `ShanhaiNav::ResolveDestination(D.Origin/D.Dest)` 解析到路网 POI（失败时回退到所在区域城市：重庆/西安/成都），复用 `ShanhaiNav::PlanRoute`（A*，按 O→D 缓存在 `DriverRouteCache`，最多 48 条）画**真实道路折线**。
- **动态位置**：按游戏时钟进度 `p=(GameMinutes-DepartMin)/(ArriveMin-DepartMin)` 沿路线累计长度插值得到当前所在点（与司机结算同一时钟）；地图打开时游戏时钟暂停，显示打开那一刻的实时位置；若某条路线规划失败，退回 O→D 直线弦并按 p 插值，仍显示动态位置。
- **绘制**：蓝色路线（L0+50）、带脉冲环的司机圆点（L0+51/52）与司机名标签（`ShanhaiCareer::FindDriver` 中文名，L0+53）；地图左下新增图例项「在途司机 N」（`N` 为当前在途人数，0 时仅显示无数字）。目的地标签/选中框/当前导航路线/卡车标记保留。
- **验证**：`ui` 脚本重跑 **ALL PASS**；`docs/screenshots/m5-ui/ue-m5-ui-17-nav-map.png`（在途司机 2：林师傅在西安、周师傅在重庆；左下「在途司机 2」）、`18-nav-map-filter.png` 可见；司机路线缓存/解析在 `ShanhaiUI.cpp` 调色板与 `ShanhaiNavUI.inl` 中。
- **限制**：司机不是实体 AI 车，位置是沿规划路线按游戏时钟的示意插值（起点/终点与路线真实路网）；地图打开时暂停，因此看地图时司机点不会动；关图继续驾驶后再次打开会前进。多站/在途车不存在实体渲染。

## 4. 雨态 / 雾态 × 三档 bench（关闭缺口：此前仅晴态）

- **bench 选项**（`ShanhaiAuto.cpp` / `ShanhaiGameMode.h/.cpp`）：`-ShanhaiBenchWeather=clear|rain|fog`（默认 clear，旧行为不变）；固定 16:30 时钟；非晴态 warm-up 从 4.5s 提到 7.5s（天气混合 + 湿路/SSR 材质稳定）；标签为 `scene/preset/weather/runN`，BUILD 日志带 `weather=... mode=N`；退出时 `ClearWeatherDebugClock()` 恢复。
- **雨态（`m5-bench-rain.log`，12 次采样）**：运行时 `rainDrops=1400`、玻璃/雨刷材质就绪；`r.SSR.Quality` 随档位切换（High/Med SSR 开，Low 关）。
- **雾态（`m5-bench-fog.log`，12 次采样）**：见 §4.2。

### 4.1 雨态结果（2 场景 × 3 档 × 2 轮，25s/轮，1440×900，晴天 0 的对比基线见 M5_ACCEPTANCE §3）

| 场景/档 | run1 avg / 1%low / p99 | run2 avg / 1%low / p99 | 判定 |
|---|---|---|---|
| highway High | 106.3 / 92.9 / 10.52 ms | 105.9 / 91.1 / 10.59 ms | PASS |
| highway Medium | 152.5 / 92.3 / 8.94 ms | 151.9 / 96.3 / 8.85 ms | PASS |
| highway Low | 189.5 / 105.1 / 7.12 ms | 190.6 / 107.5 / 6.89 ms | PASS |
| city High | 116.9 / 79.9 / 10.54 ms | 115.9 / 87.7 / 10.42 ms | PASS |
| city Medium | 146.0 / 90.1 / 9.11 ms | 145.8 / 80.4 / 9.80 ms | PASS |
| city Low | 181.6 / 97.7 / 7.54 ms | 179.8 / 96.9 / 7.77 ms | PASS |

门槛同晴态：High avg≥60 / 1%low≥30 / p99≤40ms；Med avg≥90；Low avg≥120 → **12/12 PASS**（最差 High avg 105.9、1%low 79.9、p99 10.59ms）。

### 4.2 雾态结果

| 场景/档 | run1 avg / 1%low / p99 | run2 avg / 1%low / p99 | 判定 |
|---|---|---|---|
| highway High | 107.3 / 84.5 / 10.51 ms | 106.3 / 90.5 / 10.62 ms | PASS |
| highway Medium | 153.9 / 89.0 / 9.18 ms | 153.2 / 91.3 / 8.97 ms | PASS |
| highway Low | 196.7 / 110.0 / 7.17 ms | 197.8 / 109.6 / 6.68 ms | PASS |
| city High | 118.8 / 82.2 / 10.23 ms | 116.3 / 88.5 / 10.11 ms | PASS |
| city Medium | 151.4 / 85.8 / 10.04 ms | 151.6 / 80.2 / 10.09 ms | PASS |
| city Low | 191.1 / 104.4 / 7.06 ms | 191.6 / 102.1 / 7.35 ms | PASS |

雾态 **12/12 PASS**（最差 High avg 106.3、1%low 80.2、p99 10.62ms；Medium 151.4–153.9；Low 191.1–197.8）；`m5-bench-fog.log`。与晴/雨一致，全部远高于门槛（High avg≥60 / 1%low≥30 / p99≤40ms；Med≥90；Low≥120）。bench 为固定 16:30 的干态/湿态/雾态对比；未做夜间/雨天+夜景组合矩阵。

## 5. 回归与验证（最终 0.10.2 代码）

- `settings`（新脚本）：10/10 PASS（`settings-test2.log`）。
- `ui`：18 图 `DONE fails=0 / RESULT: ALL PASS`（新设置布局未破坏 UI；导航地图带司机标记）。
- 旧玩法回归：`slots`、`company`、`multistop`、`career`、`market`、`explore` 全部 `DONE fails=0 / ALL PASS`（`gap-*.log`）；`slots` 的滚动备份文件移动日志为旧测试自身的 5 条 LogFileManager move 报错，断言 0 fail（与 0.10.0 同）。
- 0.10.1 已实跑：`truck` ALL PASS、`weather-run7` ALL PASS、`cockpit` 3 图；0.10.2 未改第一人称代码或其依赖，故未重跑（保留 `docs/screenshots/m5-fp/` 与 `m5-weather/` 证据）。
- 0.10.2 未重跑：`chongqing` 全量、`nav`、`xian`/`chengdu`/`corridor`、干态 bench（均未被本次改动触及；前序证据保留）。
- 新截图目录：`docs/screenshots/m5-settings/` 5 图 + `settings-test.log`；`m5-ui` 18 图刷新（17/18 含司机标记）；bench 日志 `m5-bench-rain.log`、`m5-bench-fog.log`（归档 `docs/screenshots/m5-regression/`）。

## 6. 仍未完成 / 限制

- 多站合同进行中，pickup/delivery 停靠点的 E 仍被装卸/交付占用（kind=1 面板只在普通驾驶开放；服务区/车库在多站中仍可开）；如需多站中也开设施面板需另设次键并处理输入优先级。
- 司机地图为沿 A* 路线的示意插值（非实体车、地图打开时时钟暂停不移动）；跨城司机路线缓存与标签可能在大流量时重叠。
- 自动 T 口 61.5° 物理转向仍未自动化（0.10.0 记录）；人工 QA、16:9 物料、安装器/签名/法务复核、Win10 干净机、在线联运/驾驶生存仍未做。
- 多站进行中 pickup/delivery 面板未开（E 专用于装卸）；本轮未重跑 `truck`/`weather`/`cockpit`/`chongqing`/`nav`/`xian`/`chengdu`/`corridor`/晴态 bench（未改对应路径；前序证据保留）；夜间/雨+夜 bench 组合未做；自动 T 口、人工 QA/16:9/安装器/签名/合规仍未做。

## 7. r30 打包与交付（0.10.2）

- **r30 Dev**：`artifacts\package_r30_dev\Windows` — **55 文件 / 2,689,716,856 B = 2,565.1 MiB**；BuildCookRun 281.95 s；`verify-r30-dev.log` brand **0.10.2 2/2 OK**；根启动器 `settings` 冒烟 **10/10 PASS、5 图**（`pkg-r30-dev-smoke.log`，0 Fatal/Assertion）；清产物后恢复 55 文件。
- **r30 Shipping**：`artifacts\package_r30_ship\Windows` — **39 文件 / 2,467,540,760 B = 2,353.2 MiB**；BuildCookRun 276.57 s；`verify-r30-ship.log` **0.10.2 2/2 OK**；`Shanhai-Win64-Shipping.exe -ShanhaiScript=world` 冒烟 **exit=0、15 图**；清产物后恢复 39 文件。
- **日志归档**：`docs/screenshots/m5-regression/`（`pkg-r30-*.log`、`verify-r30-*.log`、`m5-bench-rain.log`、`m5-bench-fog.log`、`gap-*.log`）；`docs/screenshots/m5-settings/`（5 图 + `settings-test.log`、bench 日志、smoke 日志）。
- **commit/push**：0.10.2 源码/文档/截图/日志已提交并推送 `origin/main`；推送回执与 `git ls-remote` 核对成功（最终提交号见 `git log` / 交付答复）。旧 r29/r28/r27/r26 包保留。
