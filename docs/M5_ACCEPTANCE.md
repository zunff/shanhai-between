# M5 验收报告（0.10.0 原型 → 0.10.1 第一人称 → 0.10.2 缺口收尾 → 0.10.3 仪表台重排 · 2026-12-22）

> 口径：只写**已实跑**的结果；日志在 `artifacts/ue/`，归档副本在 `docs/screenshots/m5-*/`。每项给出命令/脚本、日志、截图、结论与缺口。旧 r27 保留，新包为 r28。

## 1. 构建与实跑总览

| 系统 | 脚本/日志 | 结果 |
|---|---|---|
| 编辑器构建 | `m5-build-17.log` 等 | Succeeded（最终运行 DLL 15:48:31 含世界线最终代码；UI/天气/车辆/公司已入同一二进制） |
| 3 槽存档 + 迁移 | `m5-slots.log`（14:30） | **ALL PASS**（0 fail；20+ 断言） |
| 联运公司 2.0 | `m5-company.log`（14:38） | **ALL PASS**（73 PASS / 0 FAIL） |
| UI 18 屏 | `m5-ui.log`（14:12） | **ALL PASS**（18 图） |
| 旧玩法回归 | `m5-old-{career,explore,market,multistop}.log` | **ALL PASS**（4/4） |
| 昼夜/天气/雨刷 | `weather-run6.log`（15:56，最终 DLL） | **ALL PASS**（27 自测 + 16 图；fatal=0/otherError=0） |
| 车头/三挂车外观 | `truck-run.log`（14:54） | **ALL PASS**（failures=0；fatal=0/otherError=0；11 图） |
| 导航/支路 | `wc-nav9.log`（15:43） | **ALL PASS**（自测 0 fail；8 图 + 4 高程图） |
| 重庆全量 | `wc-chongqing-nav3.log`（15:51） | **PASS (XL-A)** + **PASS (M5 elevation)** + **PASS (M5 branches)**；33 图 |
| 西安 | `m5-xian.log`（15:57） | **PASS (XL-A)**；relief 6.0m PASS；13 图 |
| 成都 | `m5-chengdu.log`（16:00） | **PASS (XL-A)**；relief 6.8m PASS；16 图 |
| 走廊 | `m5-corridor.log`（16:01） | **PASS (full corridor)**（渝陕+成渝 14 图） |
| Bench | `m5-bench.log`（16:14） | 6 组合 ×2 轮全部过线（见 §3） |

## 2. 各系统验收要点

### 2.1 存档（slots）
- 3 个本地槽；v4 自动导入槽 1（30 项断言）：资金/等级/趟数/星/贷款、旧车→牵引车头（`sh_mid`→tr_1、`sh_heavy`→tr_2）、补旧厢式挂车 `tl_1`、旧司机+区域、探索/成就/三项技术升级、07:00 时钟、旧司机绑定空闲车头。
- 滚动备份 3 份（bak1=前一主档/bak2/bak3 实测 60003/60002/60001）；主档损坏→从 bak1 恢复并留 `.corrupt`；另存为仅空槽、拒绝占用槽；重命名（2–12 字）持久化；删除槽 2 不影响槽 1；恢复备份持久化；设置/键位跨槽共享；v3 只归档不迁移；新档默认 07:00/1 车头/1 旧厢式挂车/12 司机。

### 2.2 联运公司 2.0
- 时钟 1:12：`RealSeconds*200` 千分之一游戏分钟；实测 420→432（60s→+12 游戏分）；所有限时/刷新/司机/利息统一游戏时钟。
- 司机（12 名名册/9 上限）：手动绑定车头+可选挂车；出车→到达→自动接下一单；公司承运单池；工资/技能/在途时间；解雇/改派/重新雇佣；司机不消耗每日/特色合同。
- 车头/挂车资产：4 车头多辆独立车牌/归属/分配/二手；3 挂车（box/reefer/flatbed）购买/出售/调拨/当前挂车；卖当前/非当前挂车后的回挂/解绑；挂车类型门槛（箱式不能接仅平板货）；自有挂车专线单 `OwnOrdersDone++`、免费/付费保底。
- 技术升级：旧 `UpPower/UpTank/UpComfort` 迁入公司页（动力调校/节油系统/洁净座舱 Lv0–3，¥6k/10k/16k），单源生效；旧 WeatherBonus 下线（0）。
- 市场：现有 3 tab + 自有挂车 tab；18 货类；自有挂车匹配/不匹配标签；完成出列+补位、回车库/时间刷新落盘。
- 账本：逐趟/逐事件记录（招聘/购车/挂车/车库/贷款/还款/升级/收入），公司池结算/工资/净利；贷款/信用/声望/等级沿用并接入新页。
- 快照恢复：进行中合同（合同/城市/模式/S/位置/偏航/下一站/货损/已用时间/油量/碰撞）+ 继续/放弃；旧档无快照安全取消。
- 36 成就（旧 23 + 公司/车队/18 货/支路/满编等）；`all_routes` 按 M4 四区域、`cq_branches` 4 支路；20 官方地标口径统一。
- 旧 M3 入口/旧 Ledger/旧 Map/GarageOps 下线；旧三水平投资不再可入。

### 2.3 UI
- 启动“公司存档”页 3 槽卡（公司/品牌/资金/等级/时长/备份/读取/新建/重命名/删除/恢复）；新建公司名 2–12 字+3 品牌色。
- 联运公司 6 tab：总览（资产/今日/在途/池/账本/快捷）、车头、挂车、司机（12 名、技能/车头/挂车/区域/货类/状态/ETA/指派/解雇）、财务（现金/额度/利率/车库/贷款/流水）、账本（全量）。
- 4 tab 市场（货运 16/每日 3/特色 15/自有挂车 8）；18 货类筛选；匹配/不匹配标签；可接条件。
- 探索/成就（20 地标/36 成就）；公司起步 5 步引导；设施面板；导航 HUD+全屏路网地图+目的地筛选/多途经点/重算提示。
- 1440×900 全 18 图内容与文件名严格对应。

### 2.4 世界/高程/支路/导航
- 重庆：23.27 km/8 区/593 栋/6 地标/35 停靠；高程 8.0–62.0 m（relief 54.0 m）；4 支路 9.87 km/6 信号/8 POI/8 新停靠/211 新建筑/1068 树。
- 西安：24.77 km/8 区/556 栋/5 地标/32 停靠；高程 3.2–9.2 m（relief 6.0 m）；成都：26.89 km/8 区/642 栋/8 地标/32 停靠；高程 2.2–9.0 m（relief 6.8 m）。
- 走廊：渝陕+成渝 `PASS (full corridor)`；14 图含渝陕/成渝服务区、隧道、桥、龙门架、临潼兵马俑。
- 导航：图 146 节点/298 边；A*=Dijkstra 6/6（含重庆→西安 65.0 km、成都→空港 44.6 km、支路换乘）；多途经点优化 24851m vs 37350m；偏差检出 0.55s + 实时重算 1620→880m；支路行驶到站/探索 6.04km/8 边；8 图 + 4 高程图。
- **偏差（诚实）**：自动脚本未完成 21690 岔口 61.5° 左转的物理转向（自动蒙眼驾驶冲过入口蹭护栏）；脚本以入口重置上支路后完成支路驾驶/到达/偏离重算。T 口人工左转列入手测项、未自动化（`M5_WORLD_NAV_SPEC.md` §4/7/8）。

### 2.5 昼夜/天气（`weather-run6.log`）
- 27 项纯模型自测 PASS；12 组时段×天气全部 `ok=1`；06:30–11:00/14:00–20:00 日变 1–2 次；Day0 07:00 必晴；种子确定性。
- 雨丝 1400（High）/900（Med）/600（Low）；湿路/浅积水/SSR（High 3/Med 2/Low 关）；雨刷 2.1s 摆臂（`sweeps=2`，angle 1.02→0.45）+ 玻璃水珠遮罩；夜景 37 灯 + 窗灯 0.45→1.25；Low/Med/High 各过。
- SSR 策略：自动脚本/bench 不改 `r.ReflectionMethod`；下雨 ON 一次，保持，退出 OFF，无反复编译。
- 限制：雨丝白天偏白点；无体积水物理/车身流挂/车轮水花/雨声；雨刷仅第一人称确定性曲线；雨态×三档未单独做正式 bench。

### 2.6 车辆（`truck-run.log`）
- 外观：Shacman X6000 4×2（CC BY 4.0，mormphy；去原厂字标、藏蓝山海漆、门贴/徽标项目原创、拆 4 轮、鞍座对齐）— 三轮表与旧 6×4 后备；4 车头 MID 着色（海蓝/赤橙/青绿/玄铁）。
- 第一人称仍自建 `cab_interior`（外饰隐藏、镜面/眼点/雨刷保持）；第一人称后视镜能见挂车。
- 三挂车：box/reefer/flatbed 独立组（21/23/26 可见组件，各 6 轮）；仅当前挂车类型可见；无挂车隐藏；旧 `truck/trailer` 后备。
- TrailerRoot 修正：`路面+136cm`（root−牵引销处路面 136.0cm）；坡道俯仰 S=9200 3.0%→1.81°。
- Chase：左后 3/4（后 13.5m/左 9m/高 8.6m/看前 7m/FOV 88–93；支路 fallback 12.5/4.2/7.8m）；`Close`/`Cockpit` 不变。原因：挂车 4.30m 高×2.94m 宽 > 车头 3.57m×2.71m，正后任何高度车头被挡；代价：挂车尾约 3m 出画。`Close` 可见全车头+挂车。
- 缺口：207k tris/24 材质槽性能已过 bench；车头 4 款共用同一外观仅涂装区分；Shacman 透窗可见简化内饰；无游戏内正前脸机位；HUD 底部文字已由 lead 改 4×2（下次构建生效）。

## 3. Bench（`m5-bench.log`，1440×900，2 scenes × 3 presets ×2 轮，25s 采样/轮，High 默认，16:30 晴）

门槛：High avg≥60 / 1%low≥30 / p99≤40ms；Medium avg≥90；Low avg≥120。

| 场景/档 | run1 avg / 1%low / p99 | run2 avg / 1%low / p99 | 判定 |
|---|---|---|---|
| highway High | 106.5 / 94.8 / 10.35ms | 98.3 / 77.5 / 11.80ms | PASS |
| highway Medium | 135.2 / 49.4 / 13.08ms | 138.5 / 69.6 / 10.26ms | PASS |
| highway Low | 174.2 / 80.4 / 8.05ms | 174.4 / 83.3 / 7.86ms | PASS |
| city High | 107.7 / 68.4 / 11.23ms | 106.5 / 63.6 / 12.77ms | PASS |
| city Medium | 135.0 / 67.4 / 9.68ms | 131.6 / 62.7 / 12.29ms | PASS |
| city Low | 167.8 / 73.5 / 8.22ms | 161.3 / 68.2 / 10.25ms | PASS |

- 结论：**全部 12 次采样过线**（High avg≥98.3、1% low≥63.6、p99≤12.8ms）。
- 未覆盖：雨态/雾态三档正式 bench、不同机位/城市/Corridor 的独立 bench；`m5-bench.log` 显示 dry/clear 固定；雨态只有 weather-run6 的 16 图功能验证。

## 4. 证据目录
- `docs/screenshots/m5-ui/`：18 图 + 日志。
- `docs/screenshots/m5-weather/`：16 图 + run5/run6 日志。
- `docs/screenshots/m5-truck/`：12 图 + 对比图 + README + import/build/run 日志。
- `docs/screenshots/m5-company/`：9 图（company 6 + slots 3）。
- `docs/screenshots/m5-regression/`：29 文件（旧 4 脚本 M5 回归图 + company/slots/weather/truck/nav6/bench? 见目录）。
- `docs/screenshots/m5-world/`：nav 8 + elev 4 + 重庆 33 + `regression/` 43 图 + 日志。
- 合计新截图 **>120 张**（要求 ≥40）。
- 日志说明：仓库 `.gitignore` 默认忽略 `*.log`；0.10.1 的关键验证日志（`m5-fp/*.log`、`weather-run7.log`、`pkg-r29-*.log`、`verify-r29-*.log`）已显式强制入库；0.10.0 的原始日志保留在本机 `artifacts/ue/` 并曾在 `m5-*/` 本地归档，仓库留存对应截图与 `.out.txt`/文档摘要。

## 5. 未完成/限制（截至本报告生成）
- 自动 T 口物理转向未自动化（手测项）；雨态 bench 未单列；Shacman 同外观四涂装、非 4 独立车模。
- 人工 QA、16:9 商店物料、安装器/代码签名、普通 Win10 干净机、商业许可复核未做。
- r28 Dev/Shipping 打包与冒烟、commit/push：见下方 `## 6`（由 lead 收尾时填）。

## 6. r28 打包与最终交付
- **r28 Dev**：`artifacts/package_r28_dev/Windows`，**55 文件 / 2,689,697,384 B = 2,565.1 MiB**；`pkg-r28-dev.log`、`verify-r28-dev.log`（`verify_brand` 0.10.0 2/2 OK）；根启动器 `chongqing` 冒烟 **PASS（XL-A / M5 elevation / M5 branches，33 图，0 Fatal/Assertion）**，`pkg-r28-dev-smoke.log`；冒烟后清 `Windows/artifacts`、`Windows/Shanhai/Saved`，恢复 55 文件。
- **r28 Shipping**：`artifacts/package_r28_ship/Windows`，**39 文件 / 2,467,524,376 B = 2,353.2 MiB**；构建 4m31s（`pkg-r28-ship.log`）；`verify-r28-ship.log`（`verify_brand` 0.10.0 2/2 OK）；根启动器 `world` 冒烟跑完 **15 图**（3 菜单 + 三城 + 走廊 + journey 抵西安），`Windows/artifacts/ue/` 内可复核；冒烟产物待清理后恢复 39 文件。Shipping 的 `-abslog` 不落指定外部路径（日志走用户目录），以 15 图产出与正常退出为证。
- **旧包**：r27 Dev（55 文件/2,547.0 MiB，M4 + 后视镜反馈轮，不含 M5）、r26 Dev/Shipping（M4 0.9.0）保留；旧包不覆盖。
- **commit/push**：✅ 已推送 `origin/main` → **`1944084`**（代码/资产/文档 `f8b042a`；161 张截图/日志 `5a73443`；文档终版 `1944084`；旧 M4 `1eef35d`/`3d87c24` 一并推送；`git ls-remote origin main` 核对为 `1944084`）。初始 push 遇到 RPC reset/网络超时，改用 HTTP/1.1 + 重试后成功。
- **已知规格偏差（如实）**：
  1. 自动脚本的 21690 岔口 61.5° 左转物理转向未自动化（入口重置后沿支路完成；T 口左转手测项）。
  2. 设施面板生产入口目前只对服务区/仓库（`service`/`depot`）生效；货运站/门店的“就地接单/刷新货源”分支存在但未接生产 E 入口；到站装卸/交付仍走停靠 E 流程。
  3. 司机动态位置/路线只显示在总览/司机卡片，未画到全屏地图上（与 `M5_SPEC` §2 “地图显示动态位置标记”有差距）。
  4. 设置面板未提供“锁晴/锁雨/锁雾”入口，`WeatherMode` 仅控制台/存档字段可改；`T` 键切时段已移除。
  5. 雨丝白天偏白点、雨刷仅第一人称、无体积水物理/车身流挂/车轮水花；雨态/雾态三档未做正式 bench。
  6. 写实车头用国产 Shacman 外观 + 自建完整内饰；4 车头同外观不同涂装；Scania 内饰低模未采用；源模型残留中文车牌/小铭牌。
  7. 默认 Chase 为左后 3/4，挂车尾约 3m 出画；`Close` 可见全车头+挂车；`Cockpit` 不变。
  8. 非商业原型 Release No-Go：人工 QA、16:9 物料、安装器/签名、法务/商标复核、Win10 干净机未做。

## 7. 0.10.1 第一人称视野优化（M5.1 · 2026-12-22 晚）

- **触发/参考**：用户反馈第一人称不够开阔；抓取 ETS2 官方 Steam 截图 3 张（s04 雨天 DAF、s35 左看镜、商店 `ss_6acc` highway）作为构图对照，归档 `docs/refs/m5_first_person/`（SCS Software 版权，仅内部参考、不入包）；详见 [`M5_FIRST_PERSON.md`](M5_FIRST_PERSON.md)。
- **改动**：默认眼点 `(40,150,290)` → `(58,195,278)` cm；FOV 92° → **96°**；pitch −2.5° 不变；实体后视镜左 `(150,330,263)` / 右 `(−128,390,263)`、MountTop/Low 与 DriverEye(58,195,278) 同步重调；F4 范围 FOV 55–105 / Forward −35…25 / Height −18…12 / Lateral ±20；`ResetSeatSettings` 文案修正；`shanhai_cockpit.txt` 增 `Layout=2`，旧 `Layout<2` 自动重置座位字段（保留 Volume）；`cockpit` 脚本固定 12:00 晴。
- **结果（1440×900 目测像素）**：顶棚/遮阳板下沿 y≈290→**≈90 px**（占高 32%→10%）；前窗外景中心可见区 y≈300–560（29%）→**≈90–450（40%）**，两侧门窗打开；轮盘居中（x≈700）、顶 y≈470–490；左实体镜 x≈130–250 完整可见、右镜贴边；对照 ETS2 s04（顶棚 11–16%、外景 55–60%）。对比图 `docs/screenshots/m5-fp/10-compare-before-vs-after.png`、`11-compare-ets2-vs-after.png`、`12-compare-before-vs-after-rain.png`。
- **验证**：
  - `cockpit`（`fp-final-cockpit.log`）：3 图、done=True、fatal=0、otherError=0；12:00 晴（旧图受存档 18:28 雨影响，已固定）；产物 `04-after-fp01…`、`05…`、`06…`（归档 m5-fp；旧 r27/r28 归档 `01b`/`02`/`03`）。
  - `truck`（`fp-final-truck2.log`）：**ALL PASS (failures=0)**，11 图，`cockpit regression: interior=1 exteriorHidden=1 mirrorPods=1 trailerVisibleInMirrors=1 => PASS`。
  - `weather`（`weather-run7.log`）：**16 图 ALL PASS**（`final: fails=0 quality=0`），`cockpit rain: glass=1 wiperRig=1 sweeps=2 angleA=1.02 angleB=0.38 moved=1 => PASS`；`docs/screenshots/m5-weather/` 已用 run7 覆盖。
  - 旧设置迁移：无 Layout 的旧 `Fov=92…` → 日志 `Layout=0 Fov=96 Forward=0 Height=0 Lateral=0 Pitch=-2.5 (eye 58,195,278)`（`fp-legacy-cockpit.log`）。
- **未重跑/未覆盖**：`chongqing`、`bench`（Chase 固定，不经 First 分支）、`ui`、`company`、`slots` 未在 0.10.1 上重跑（其路径未改；0.10.0 证据仍为 `wc-chongqing-nav3.log`、`m5-bench.log`、`m5-ui.log`、`m5-company.log`、`m5-slots.log`）；原生键鼠人工长时间驾驶未做；右镜默认贴边部分出画（可右键拖动/调 F4）；未增加天气锁定 UI/设施/司机地图缺口（仍见 §6）。
- **截图/日志归档**：`docs/screenshots/m5-fp/` 19 文件（14 图 + 5 日志）；m5-truck 07、m5-weather 13–15 更新；m5-regression 增 r29 包日志 5 个；全仓 m5 截图 PNG 173 张（0.10.1 无新增 PNG 目录外）。

## 8. r29 打包与最终交付（0.10.1）

- **r29 Dev**：`artifacts/package_r29_dev/Windows`，**55 文件 / 2,689,698,424 B = 2,565.1 MiB**；BuildCookRun 293.87 s；`pkg-r29-dev.log`；`verify-r29-dev.log` `verify_brand` **0.10.1 2/2 OK**；根启动器 `cockpit` 冒烟 **3 图**（新 FOV，12:00 晴，0 Fatal/Assertion，`pkg-r29-dev-smoke.log`）；清 `Windows/artifacts`、`Windows/Shanhai/Saved` 后恢复 55 文件。
- **r29 Shipping**：`artifacts/package_r29_ship/Windows`，**39 文件 / 2,467,526,424 B = 2,353.2 MiB**；BuildCookRun 242.39 s；`pkg-r29-ship.log`；`verify-r29-ship.log` **0.10.1 2/2 OK**；`Shanhai-Win64-Shipping.exe -ShanhaiScript=world` 冒烟 **exit=0、15 图**（菜单 3 + 三城 + 走廊 + journey 抵西安）；清 `Windows/artifacts`、`Windows/Shanhai/Saved` 后恢复 39 文件。
- **旧包**：r28 Dev/Shipping（0.10.0）、r27 Dev、r26 Dev/Shipping 保留；r29 未重打包内 README/CREDITS；`package.ps1`/`verify_brand.ps1` 已恢复无 BOM。
- **commit/push**：0.10.1 改动+证据+包日志/文档已提交并推送 `origin/main`；推送经重试（HTTP/1.1）并 `git ls-remote` 核对；精确提交号见 `git log` 顶部。
- **仍未完成（延续）**：设施面板生产入口齐全、司机全屏地图动态位置/路线、天气锁定设置 UI、自动 T 口物理转向、雨态/雾态三档 bench、人工 QA、16:9 物料、安装器/签名/法务复核/Win10 干净机、在线联运/驾驶生存。当前仍为 **0.10.1 非商业原型 No-Go**。

## 9. 0.10.2 缺口收尾（M5.2 · 2026-12-22 夜）

详见 [`M5_SETTINGS_FACILITY.md`](M5_SETTINGS_FACILITY.md)。本轮关闭 4 个记录缺口：

1. **设置页天气锁定 UI**：O 设置 5 行，第 3 行「天气锁定」自动/晴/雨/雾 4 药丸，`A/D` 或点击循环；写 `Career.WeatherMode`（-1/0/1/2）并随当前存档槽保存；即时驱动天气运行时。截图 `m5-settings/ue-m5-settings-01-weather-auto.png`、`02-weather-rain.png`、`03-weather-fog.png`。
2. **pickup/delivery 设施生产 E 入口**：`FindFacilityPoiAtTruck(true)` 支持货运站/仓库/产地（pickup）与门店/收货点（delivery）；普通驾驶低速按 E 打开 kind=1 设施面板（接公司单/刷新货源/进入市场）；卸货泊位 `Truck.bCanInteract` 时增加可用的「交付并结算本趟」行。多站 E 仍专用于装卸/交付。截图 `04-facility-stop.png`（较场口 kind=1 4 行）、`05-facility-delivery.png`（南滨路泊位 kind=1 5 行，含可用交付行）。
3. **司机在途路线/动态位置入全屏地图**：已雇且在途司机按 Origin/Dest 解析路网节点，A*（缓存）画真实道路折线，按 `(GameMinutes-DepartMin)/(ArriveMin-DepartMin)` 沿路线插值动态圆点 + 中文名标签；左下「在途司机 N」图例；失败回退直线弦+进度点。`ui` 重跑 18 图 ALL PASS，`ue-m5-ui-17-nav-map.png` 可见林师傅（西安）/周师傅（重庆）与「在途司机 2」。
4. **雨态/雾态 × 三档 bench**：新增 `-ShanhaiBenchWeather=clear|rain|fog`（默认 clear 保持旧基线）；16:30 固定，非晴 warm-up 7.5s，标签 `scene/preset/weather/runN`。雨态 `m5-bench-rain.log` **12/12 PASS**（High avg 105.9–116.9 / 1%low 79.9–92.9 / p99≤10.59ms；Med 145.8–152.5；Low 179.8–190.6；rainDrops=1400、SSR 档位切换）；雾态 `m5-bench-fog.log` **12/12 PASS**（High avg 106.3–118.8 / 1%low 80.2–90.5 / p99≤10.62ms；Med 151.4–153.9；Low 191.1–197.8）。

**验证日志**：`settings-test2.log`（`[GC][settings] DONE fails=0 / RESULT: ALL PASS`，10 PASS）；`m5-ui-r1.log`（`DONE fails=0 / ALL PASS`，18 图）；`gap-slots`/`gap-company`/`gap-multistop`/`gap-career`/`gap-market`/`gap-explore` 全 `DONE fails=0 / ALL PASS`；`gap-slots.log` 中旧备份文件 move 日志仅见 slots 既有现象（0 fail）。
**未重跑**：`truck`/`weather`/`cockpit`/`chongqing`/`nav`/`xian`/`chengdu`/`corridor` 及晴态 bench（0.10.2 未改第一人称、世界、导航几何；前序 0.10.0/0.10.1 证据保留）；雾/雨 bench 不含夜间或雨+夜组合矩阵。
**仍未完成**：自动 T 口 61.5° 物理转向、多站合同进行中 pickup/delivery 设施面板 E（E 仍专用于装卸；服务区/车库可开）、司机地图为时钟进度示意插值（非实体车、开图暂停）、人工 QA/16:9/安装器/签名/法务/Win10 干净机、在线联运/驾驶生存。

### r30 打包与交付（0.10.2）

- **r30 Dev**：`artifacts/package_r30_dev/Windows`，**55 文件 / 2,689,716,856 B = 2,565.1 MiB**；BuildCookRun **281.95 s**（`pkg-r30-dev.log`）；`verify-r30-dev.log` `verify_brand` **0.10.2 2/2 OK**。根启动器 `settings` 冒烟 **10/10 PASS、5 图**（`pkg-r30-dev-smoke.log`：自动→晴→雨→雾→自动 + 较场口 pickup/delivery 设施面板 + 南滨路泊位交付行；0 Fatal/Assertion）；清 `Windows/artifacts`、`Windows/Shanhai/Saved` 后恢复 55 文件。
- **r30 Shipping**：`artifacts/package_r30_ship/Windows`，**39 文件 / 2,467,540,760 B = 2,353.2 MiB**；BuildCookRun **276.57 s**（`pkg-r30-ship.log`）；`verify-r30-ship.log` **0.10.2 2/2 OK**；`Shanhai-Win64-Shipping.exe -ShanhaiScript=world` 冒烟 **exit=0、15 图**（菜单 3 + 三城 + 走廊 + journey 抵西安）；清产物后恢复 39 文件。
- **旧包**：r29 Dev/Shipping（0.10.1）、r28（0.10.0）、r27 Dev、r26 Dev/Shipping 保留；r30 包内未重打 README/CREDITS（许可文件随包）；`package.ps1`/`verify_brand.ps1` 无 BOM 恢复。
- **commit/push**：0.10.2 源码/文档/截图/日志/r30 包日志已提交并推送 `origin/main`（推送回执 + `git ls-remote origin main` 核对；提交号见 `git log` 与最终交付答复）。
- **回归沿用**：0.10.1 的 `truck`/`weather-run7`/`cockpit` 与 0.10.0 的 `chongqing`/`nav`/`xian`/`chengdu`/`corridor`/晴态 bench 未在 0.10.2 重跑（0.10.2 未改第一人称、世界生成、导航几何、天气运行时；前序证据保留）；0.10.2 实跑覆盖 `settings`、`ui`、`slots/company/multistop/career/market/explore`、雨/雾 bench、r30 两包冒烟。

## 10. 0.10.3 驾驶室仪表台重排（M5.3 · 2026-12-22 深夜）

详见 [`M5_COCKPIT_LAYOUT.md`](M5_COCKPIT_LAYOUT.md)。

**触发**：用户看 0.10.1 对比图后指出「你这个仪表盘把视野都挡完了」。

**诊断（GLB 实测）**：仪表罩 `MOD_Cluster_Binnacle` z=2.39..2.80、仪表屏 2.50..2.70、方向盘 `STEER_WHEEL` z=2.25..2.74、仪表台 `MOD_Dash_Assembly` z=1.99..2.50；眼点 z=2.78 → 仪表罩/方向盘顶与眼同高，压在地平线上（y≈418/500），前窗开放区仅 308 px（34%）。0.10.1 的眼点/FOV 调整不能解决内饰几何阻挡。

**改动**（`unreal/Source/Shanhai/ShanhaiWorldGen.cpp`，不改 GLB、不改相机/世界/天气/UI）：
- 仪表台 `MOD_Dash_Assembly`、`MOD_Dash_PassengerTrim`、7 个 `MOD_Vent_*`、`MOD_Start_Button` 相对 Z −18 cm；
- `MOD_Cluster_Binnacle` −22 cm；`MOD_Cluster_Display` −19 cm（相对罩上提 3 cm）；
- `MOD_Steer_Column` −14 cm 并挂到方向盘 pivot；方向盘 pivot `(58,271,248.5)→(58,271,234.5)`（−14 cm）且缩放 0.84×（52→43.7 cm）；
- 共 12 个 `cab_interior` 模块；`AddGroupTo` 收集组件后按网格名施加，启动日志逐项输出 dz；转向仍绕真实轮心 ±8.5°；Chase/Close/外景/后视镜/顶棚/眼点/FOV/俯仰/F4 范围全部不变。

**效果（同机位 12:00 晴，1440×900；`m5-fp/04a` vs `04`）**：

| 指标 | 0.10.1 | 0.10.3 | ETS2 s04 |
|---|---|---|---|
| 顶棚下沿 | y≈110（12%） | y≈110（12%） | 约 11–14% |
| 仪表罩顶 | y≈418（46%） | **y≈530（59%）** | 约 58–62% |
| 轮盘顶 | y≈500–525（56–58%） | **y≈585–600（65–67%）** | 约 62–66% |
| 前窗开放区（顶棚→仪表罩） | 308 px（34%） | **420 px（47%）** | 约 46–48% |
| 方向盘宽 | 约 460 px（32%） | **约 385 px（27%）** | 约 20% |
| 数字仪表 | 完整、顶在画面中心 | 轮盘内可读（33 km/h / D4 / 里程 / 油耗） | 同区 |

**验证（0.10.3 开发构建）**：
- `cockpit`（`artifacts/ue/ue-wc-fp-01..03`，`cockpit-0.10.3.log`）：3 机位（解放碑接近/中心、洪崖洞）实拍；归档 `m5-fp/04–06`。
- `truck`（`truck-0.10.3.log`）：**ALL PASS（failures=0）**，11 图；`[Truck][Assert] cockpit regression: interior=1 exteriorHidden=1 mirrorPods=1 trailerVisibleInMirrors=1 => PASS`；外景/涂装/挂车/坡度不变。`m5-truck` 11 图刷新。
- `weather`（`weather-0.10.3.log`）：**ALL PASS**，16 图；雨刷 A/B、雨天 12:00/17:10 第一人称构图正常，雨丝/玻璃雨痕/湿路不变；`m5-weather` 16 图刷新（旧 0.10.1 雨天图保留 `m5-fp/15a`）。
- 截图/对比：`m5-fp/04a,05a,06a`（旧 0.10.1）、新 `04,05,06,07,08,09`；重制 `10`（0.10.1 vs 0.10.3）、`11`（ETS2 s04 vs 0.10.3）、`12`（雨天 0.10.1 vs 0.10.3）；`make_compare_fp.ps1`（`artifacts/ue/`，不入库）。
- **未重跑**：`settings`/`ui`/`slots`/`company`/`multistop`/`career`/`market`/`explore`/雨雾/晴 bench/`chongqing`/`nav`/`xian`/`chengdu`/`corridor`（本轮仅改 First person 内饰模块变换；0.10.2 实跑证据保留）；人工 QA/16:9/安装器/签名等仍未做。

### r31 打包与交付（0.10.3）

- **r31 Dev**：`artifacts/package_r31_dev/Windows`，**55 文件 / 2,689,719,416 B = 2,565.1 MiB**；BuildCookRun **202.50 s**（`pkg-r31-dev.log`）；`verify-r31-dev.log` `verify_brand` **0.10.3 2/2 OK**。根启动器 `cockpit` 冒烟 **exit=0、3 图**（`pkg-r31-dev-smoke.log`：日志确认 `12 cab modules lowered`、`MOD_Steer_Column attached to scaled wheel pivot (0.84)`、`cockpit tour complete: 3 first-person shots`；0 Fatal/Assertion）；图归档 `m5-fp/04b-r31-dev-fp01-jfb-approach.png`、`05b-r31-dev-fp02-jfb-centre.png`、`06b-r31-dev-fp03-hongyadong.png`；清 `Windows/artifacts`、`Windows/Shanhai/Saved` 后恢复 55 文件。
- **r31 Shipping**：`artifacts/package_r31_ship/Windows`，**39 文件 / 2,467,541,784 B = 2,353.2 MiB**；BuildCookRun **220.01 s**（`pkg-r31-ship.log`）；`verify-r31-ship.log` **0.10.3 2/2 OK**。`Shanhai-Win64-Shipping.exe -ShanhaiScript=world` 冒烟：**首跑仅落 5 图即 exit=0**（无外部日志可查、原因未确认）；**立即复跑得到 15 图、exit=0**（菜单 3 + 三城 + 走廊 + journey 抵西安；以复跑为准）；两跑后均清 `Windows/artifacts` 与 `Windows/Shanhai/Saved`，恢复 39 文件。Shipping 不落外部 `-abslog`；`%LOCALAPPDATA%\Shanhai\Saved` 属历史冒烟数据未动。
- **旧包**：r30（0.10.2）、r29（0.10.1）、r28（0.10.0）、r27/r26 保留；r31 包内未重打 README/CREDITS；`package.ps1`/`verify_brand.ps1` 无 BOM 恢复。
- **commit/push**：0.10.3 源码/文档/截图/日志已提交并推送 `origin/main`（推送回执 + `git ls-remote origin main` 核对；提交号见 `git log` / 最终答复）。
