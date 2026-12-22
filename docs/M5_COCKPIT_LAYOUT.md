# M5.3 驾驶室仪表台重排（0.10.3 · 2026-12-22 深夜）

> 触发：用户看 0.10.1 的 ETS2 对比图后指出「你抄了个啥，你这个仪表盘把视野都挡完了」。0.10.1 只抬高了眼点/扩大了 FOV，没有检查**内饰几何相对眼点的高度**：仪表罩和轮盘本来就和眼睛同高，仍在画面正中挡住地平线和道路。本轮直接改驾驶室模块布局，不改相机参数。

## 1. 诊断（实测 GLB 世界坐标，单位 m；Blender Z 向上，眼点 `(0.58, -1.95, 2.78)`）

| 模块 | Y（前后；眼点 -1.95） | Z 轴范围 | 相对眼点 Z=2.78 |
|---|---|---|---|
| `MOD_Cluster_Binnacle` 仪表罩 | -3.08..-2.89（前 0.94–1.13 m） | **2.39..2.80** | 顶部 +0.02 m = **与眼同高**，正好压在地平线上 |
| `MOD_Cluster_Display` 仪表屏 | -3.00..-2.93 | 2.50..2.70 | 顶部仅低 8 cm，在 1 m 外约 +4.6°，仍盖住画面中心 |
| `STEER_WHEEL` 方向盘 | -2.86..-2.54（前 0.59–0.91 m） | **2.25..2.74** | 顶部低 4 cm，0.6 m 外约 -4°，轮盘顶几乎贴着地平线；直径 52 cm，占宽约 1/3 |
| `MOD_Dash_Assembly` 仪表台 | -3.22..-2.64 | 1.99..**2.50** | 顶面低 28 cm，但在 0.7–1.2 m 处仍升到画面中部；加上仪表罩形成整块「挡板」 |
| `MOD_CenterStack` / `MOD_Center_Display` / `MOD_Roof_Headliner` | — | 2.22..2.82 / 2.53..2.79 / 2.97..3.28 | 0.10.0 起原本就不渲染（由 HUD/自建件替代） |

0.10.1 截图实测（1440×900）：顶棚带 y≈110 已达标，但**仪表罩顶在 y≈418、轮盘顶约 y≈500–525**；从顶棚下沿到仪表罩只露出约 **308 px（34% 高）**，地平线/道路中心被仪表屏+罩+轮盘占住。ETS2 官方 s04 的仪表罩/轮盘顶在约 60–64% 高度（即画面下方），前窗下沿可见到约 60%。结论：不是眼点还不够高/FOV 不够大，而是**仪表台、仪表罩、方向盘三者太高**。

## 2. 改动（`unreal/Source/Shanhai/ShanhaiWorldGen.cpp`，`BuildTruckWorld` 的 cab_interior 段）

`AddGroupTo("truck/cab_interior", …, &CabIntComps, …)` 收集各部件（原 GLB 每节点一个 `MOD_*` StaticMesh，可独立平移/缩放，不改网格、不重导出）。对 First person 专用内饰做**整体下移的刚性重排**：

| 模块 | 处理 |
|---|---|
| `MOD_Dash_Assembly` / `MOD_Dash_PassengerTrim` / 7 个 `MOD_Vent_*` / `MOD_Start_Button` | 相对 Z **−18 cm**（仪表台整体下沉，顶面 2.50→2.32；出风口/启动键随台面一起走） |
| `MOD_Cluster_Binnacle` | **−22 cm**（顶 2.80→2.58；底 2.39→2.17，下部埋入仪表台） |
| `MOD_Cluster_Display` | **−19 cm**（相对仪表罩上提 3 cm，保留罩内上边距；屏 2.31..2.51，几乎完整露出） |
| `MOD_Steer_Column`（方向盘按键舱/护罩） | **−14 cm** 并挂到方向盘 pivot 下，随轮盘一起缩放 0.84 |
| `STEER_WHEEL` + pivot | pivot 从 `(58,271,248.5)` 下移到 `(58,271,234.5)`（**−14 cm**），轮盘整体 **缩放 0.84**（直径 52→43.7 cm）；转向仍绕真实轮心旋转 ±8.5° |
| 其他（门板、座椅、顶棚、A 柱、后视镜、遮阳板、风挡胶条、雨刷等） | 不动 |

- **相机不动**：眼点 `(58,195,278)`、FOV 96°、俯仰 −2.5°、F4 可调范围、镜臂/实体后视镜位置全部保持 0.10.1；Chase/Close/世界/天气/雨刷/雨痕/湿路/UI 全都不动。
- **只影响 First person 内饰**：`TruckIntGroup` 仅在 `View==First` 显示；外景/SUV/挂车/Chase 构图不变；`truck` 脚本的 cockpit regression（interior=1 / exteriorHidden=1 / mirrorPods=1 / trailerVisibleInMirrors=1）通过。
- 启动日志逐项打印 `[Truck] M5.2 cockpit layout: <MOD> dz=... cm`（保持既有日志前缀）及 `12 cab modules lowered`、`MOD_Steer_Column attached to scaled wheel pivot (0.84)`。

### 新构图（同一机位 12:00 晴，`ue-wc-fp-01/02/03`）

| 指标（1440×900） | 0.10.1（用户截图右半） | **0.10.3** | ETS2 s04 参考 |
|---|---|---|---|
| 顶棚带下沿 | y≈110（12%） | y≈110（12%） | 约 11–14% |
| 仪表罩顶（地平线遮挡上沿） | y≈418（46%） | **y≈530（59%）** | 约 58–62% |
| 轮盘顶 | y≈500–525（56–58%） | **y≈585–600（65–67%）** | 约 62–66% |
| 前窗开放区（顶棚下沿→仪表罩顶） | 308 px（34%） | **420 px（47%）** | 约 46–48% |
| 方向盘宽 | 约 460 px（32% 宽） | **约 385 px（27% 宽）** | 约 20%（参考车方向盘更小/更远） |
| 仪表屏/数字 | 完整但顶在画面中心 | 仍在轮盘内可读（33 km/h、D4、里程、油耗），位于画面下 1/4 | 同区 |

> 与 ETS2 仍有差异：我们的轮盘/按键舱相对更大、左镜壳更宽（A 柱+左镜约 18% 宽 vs ETS2 约 25% 但镜壳更窄）；这是自建驾驶室几何与 96° 广角的取舍。本轮只解决「仪表台挡完视野」这一核心问题，不继续动镜壳/A 柱，避免影响后视镜画面与 F4 已调参数。

## 3. 实跑验证（0.10.3 开发构建）

- `cockpit`（12:00 晴，3 机位）：**3 图**，`artifacts/ue/ue-wc-fp-01..03`（归档 `m5-fp/04..06`）；截图中道路/楼群/天空成为主体，仪表罩退到 59% 以下，轮盘在底部且数字仍清晰。
- `truck`：**ALL PASS（failures=0）**，11 图（`truck-0.10.3.log`）：包含 cockpit regression PASS；外景/涂装/挂车/坡度/追尾构图不变。
- `weather`（晴/雨/雾×4 时段 + 雨刷 + 湿路，16 图）：**ALL PASS**（`weather-0.10.3.log`）：新布局在 17:10/12:00 雨天第一人称下，雨刷仍正常扫过前窗、仪表/轮盘位置正常、无穿帮；`m5-weather/13–15` 已替换为 0.10.3 截图（旧 0.10.1 雨天图保留为 `m5-fp/15a-before-0.10.3-rain-noon.png` 用于对比）。
- 截图归档：`docs/screenshots/m5-fp/`（04/05/06/07/08/09 更新为 0.10.3，旧 0.10.1 保留为 04a/05a/06a/15a；10/11/12 对比图重制）；`m5-truck/` 11 图与 `m5-weather/` 16 图刷新；日志 `m5-fp/cockpit-0.10.3.log`、`m5-truck/truck-0.10.3.log`、`m5-weather/weather-0.10.3.log`。
- 对比图：
  - [`10-compare-before-vs-after.png`](screenshots/m5-fp/10-compare-before-vs-after.png)：左 0.10.1 / 右 0.10.3，同一眼点/同一机位 12:00 晴。
  - [`11-compare-ets2-vs-after.png`](screenshots/m5-fp/11-compare-ets2-vs-after.png)：左 ETS2 s04 / 右 0.10.3（重制）。
  - [`12-compare-before-vs-after-rain.png`](screenshots/m5-fp/12-compare-before-vs-after-rain.png)：12:00 雨，0.10.1 vs 0.10.3。
- **未重跑**：`settings`/`ui`/`slots`/`company`/`multistop`/`career`/`market`/`explore`/雨雾 bench/`chongqing`/`nav` 等（本轮只改 First person 内饰模块变换，未触碰 UI/设施/存档/导航/天气逻辑；0.10.2 的实跑证据保留）。F4 可调范围与设置面板只读说明未变。

## 4. 版本与 r31 交付（0.10.3）

- **r31 Dev**：`artifacts\package_r31_dev\Windows` — **55 文件 / 2,689,719,416 B = 2,565.1 MiB**；BuildCookRun 202.50 s；brand **0.10.3 2/2 OK**；根启动器 `cockpit` 冒烟 **exit=0、3 图**（日志确认 12 模块下移 + 转向柱挂入 0.84 缩放 pivot；图归档 `m5-fp/04b,05b,06b`）；清产物恢复 55 文件。
- **r31 Shipping**：`artifacts\package_r31_ship\Windows` — **39 文件 / 2,467,541,784 B = 2,353.2 MiB**；BuildCookRun 220.01 s；brand **0.10.3 2/2 OK**；`world` 冒烟首跑仅 5 图即 exit=0（无日志、原因未确认），**立即复跑 15 图 exit=0**（菜单 3 + 三城 + 走廊 + journey 抵西安），以复跑为准；清产物恢复 39 文件。
- 旧 r30/r29/r28/r27/r26 包保留。日志归档：`m5-regression/pkg-r31-*.log`、`verify-r31-*.log`、`pkg-r31-dev-smoke.log`；`m5-fp/cockpit-0.10.3.log`、`m5-truck/truck-0.10.3.log`、`m5-weather/weather-0.10.3.log`。
- **commit/push**：0.10.3 改动/证据已提交并推送 `origin/main`（提交号见 `git log` / 最终答复；`git ls-remote origin main` 核对）。详见 [`M5_ACCEPTANCE.md`](M5_ACCEPTANCE.md) §10、README「r31 打包与校验」与 CHANGELOG M5.3。
