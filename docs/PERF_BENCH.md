# 山海之间 · 性能基准方法（M4.1）

> 状态（2026-12-21 13:35 更新）：**bench 已去运河化**——`-ShanhaiScript=bench` 默认矩阵改为 **highway / city × 3 档 = 6 组合**（canal 为「保留支线 · 暂停迭代」，移出基准与验收；`-ShanhaiBenchScene=canal` 不再匹配任务并打印警告）。本轮 6 组合实跑（§8.7，Editor `-game`、1920×1080、1×25 s）：**6/6 达 §5 建议门槛**——highway High **91.3 / 79.8 / 12.39 ms**、city High **138.4 / 119.5 / 8.14 ms**、Medium 138.1–160.1、Low 201.4–202.2、`skippedLongFrames=0`。下文 §8.1–8.6 为含 canal 的 **9 组合历史记录**（保留可追溯，**不纳入当前验收**）。原始状态（2026-12-21 11:50）：`FShanhaiBench` 工具已落盘，`-ShanhaiScript=bench` 已接入并完成**优化前基线**（§8.1–8.5：8/9 达门槛，highway/High 未达标 39.1 / 22.7 / 43.81 ms）与 **M4.2 第一轮优化后复测**（§8.6：**9/9 达 §5 建议门槛**——High 档 highway **90.8 / 79.3 / 12.44 ms**、city 138.8、canal 94.7；Medium 133.5–164.4；Low 165.1–204.0）。优化：High 阴影再平衡（4→2 CSM 级联、CSM 2048→1024、DistanceScale 0.85→0.70，屏占比仍 100%）+ 小植被/路面/路肩/护栏/隔带/龙门架/车流关影 + HISM 地面植被剔除距离；**游戏默认启动应用 High 档**，`-ShanhaiQuality=low|medium|high` 可覆盖（见 §4.1/§7）。口径仍为 Editor `-game`、1920×1080 窗口（日志 `VIEWPORT res=1920x1080`，未被 clamp）、3 场景 × 3 档 × **1 次** 25 s 采样（`-ShanhaiBenchRepeats=1`；受时间盒限制，非正式 2 次均值口径）、追尾视角、**不含第一人称后视镜**、不截图。正式 2 repeats + 打包版复测仍待补。
>
> 代码基线：`main @ 391f5e2`（M2.3 山海城已合并）+ bench 接入 `06234ea` + M4.2 第一轮优化（提交 hash 见 `git log`；`ShanhaiBench.cpp` 预设表、`ShanhaiTruck.cpp` 阴影/剔除、`ShanhaiGameMode.*` 默认 High/`-ShanhaiQuality`、`ShanhaiAuto.cpp` A/B 过滤）。
> 实测机：**Intel Core i3-14100F（4 物理核 / 8 线程）+ 16 GB 内存 + NVIDIA GeForce RTX 3050 Laptop 6 GB（驱动 32.0.16.2147）+ 1920×1080 桌面**；详见 §8.1。

相关文件：

| 文件 | 作用 |
|---|---|
| `unreal/Source/Shanhai/ShanhaiBench.h` | `FShanhaiBench` 接口：`Begin/Sample/End/LogSummary`、`ApplyPreset/RestoreDefaults`、`WriteReport`、预设枚举与统计结构 |
| `unreal/Source/Shanhai/ShanhaiBench.cpp` | 帧时统计、UE 5.9 三档画质预设（`sg.*` + `r.*`）、`[Shanhai][Bench]` 日志、CSV 报告；自包含，不依赖 `ShanhaiGameMode.h` |
| `docs/PERF_AUDIT.md` | 基于源码的静态性能审计与优化建议（重负载清单、估算、风险排序、已有日志/计时与缺口） |

---

## 1. 目标与口径

1. 在**固定 1080p 输出、固定场景/路线/视角/天气、无 VSync 上限**的条件下，用 `FShanhaiBench` 采集三档画质（High / Medium / Low）的帧时分布，得到 `avgFps`、`onePctLowFps`、`p50/p95/p99/min/max` 帧时与样本时长。
2. 场景矩阵（2026-12-21 13:30 起）：**highway**（山海高速，追尾视角自动巡航）、**city**（山海城，M2.3 合并后加入）——2 场景 × 3 档 = 6 组合。~~canal~~（运河枫桥号）为**保留支线 · 暂停迭代**，已移出基准矩阵与验收（§8.1–8.6 的 canal 行仅作历史留存）。
3. 每场景 × 每档画质重复 **2 次**（两次完整矩阵），对两次的 `avgFps` / `onePctLowFps` 取算术平均，`p99` 取两次中的较大值（保守）。
4. 建议门槛：High 1080p `avg ≥ 60` 且 `1% low ≥ 30`；Medium `avg ≥ 90` 且 `1% low ≥ 45`；Low `avg ≥ 120` 且 `1% low ≥ 60`；同时 `p99` 参考上限 40 / 25 / 17 ms（详见 §5）。门槛需在参考机首轮实跑后由 lead 确认；**未达标先优化再复测，不要静默降低门槛**。ROADMAP §1 的上架目标是「RTX 3050 Laptop / 1080p 中高画质 ≥ 50–60 fps」，本表的 High ≥ 60 取该区间上沿，偏严格。
5. 本基准测的是**稳态 gameplay 帧时**（追尾视角 + 正常 HUD + 车流 + 全部场景资产）。场景构建、着色器编译、预热、截图回读**不计入**采样窗口；它们由 `[Shanhai][Bench] BUILD ... buildMs=...` 另行记录（见 §7）。

> 说明：默认矩阵是**追尾视角**，因此**不包含**第一人称实时后视镜（2×SceneCapture）的每帧成本——后视镜只在 `View == EShanhaiView::First` 时捕获（`UpdateTruckCamera` → `UpdateTruckMirrors`）。若验收要覆盖驾驶室视角，请按 §3.3 追加可选场景 `highway-fp` 单独测量，不要把它和追尾数据混在一起。

---

## 2. 工具接口速览（`FShanhaiBench`）

`ShanhaiBench.h` 只 `#include "CoreMinimal.h"` 并前置声明 `UWorld`；`ShanhaiBench.cpp` 只用 `Engine/Engine.h`、`Engine/World.h`、`HAL/PlatformTime.h`、`HAL/FileManager.h`、`Misc/Paths.h`、`Misc/FileHelper.h`、`Misc/DateTime.h` 等标准 UE 头。纯 `FPlatformTime::Seconds()` 墙钟计时，不做 GPU timestamp；仅游戏线程使用。UBT 会自动收录模块目录下新增的 `.cpp`，`Shanhai.Build.cs` 无需修改。

```cpp
// 采样窗口（游戏线程；Tick 里每帧调用 Sample）
void  Begin(const FString& Label, const FString& InPresetName = FString());
void  Sample();          // 首次调用只记下时钟（首帧忽略）；之后每个间隔记一帧；非活动时 no-op
void  End();             // 关闭窗口并计算统计（幂等；不打印）
bool  LogSummary();      // 若仍 active 先 End；打印一行 [Shanhai][Bench] 汇总；无有效样本返回 false
bool  WriteReport(const FString& Directory = FString(), bool bAppend = true); // CSV，默认 <Saved>/ShanhaiBench/ShanhaiBench.csv

bool  IsActive() const;
bool  HasSummary() const;
const FShanhaiBenchStats& GetSummary() const;
double GetElapsedSeconds() const;   // active = 自 Begin 的墙钟秒数；结束后 = 样本时长
int32 GetSampleCount() const;

// 画质预设（0 High 默认 / 1 Medium / 2 Low）
bool  ApplyPreset(UWorld* World, int32 Preset);   // 通过 GEngine->Exec 执行 sg.* + r.*；空指针/命令被拒时告警并返回 false
bool  RestoreDefaults(UWorld* World);             // == ApplyPreset(World, 0)，恢复到 High 基准档
static int32  ClampPreset(int32 Preset);
static FString PresetName(int32 Preset);          // "High" / "Medium" / "Low"
static FString PresetConfigSummary(int32 Preset); // 日志/文档用一行配置摘要
static double NowSeconds();                       // FPlatformTime::Seconds()
static FString DefaultReportDir();                // <ProjectSavedDir>/ShanhaiBench
static FString ReportFilePath(const FString& Directory = FString());
```

`FShanhaiBenchStats` 字段：`bValid, Label, PresetName, Frames, Seconds, AvgFps, OnePctLowFps, AvgFrameMs, P50Ms, P95Ms, P99Ms, MinMs, MaxMs, Worst1PctAvgMs, Worst1PctFrames, SkippedLongFrames`。

**日志行的精确格式**（`LogSummary()` 输出；字段顺序/空格不要改，§6 的解析脚本按此 grep）：

```
[Shanhai][Bench] <label> | frames=<N> sec=<S> avgFps=<A> onePctLowFps=<L> p50=<..>ms p95=<..>ms p99=<..>ms min=<..>ms max=<..>ms
```

示例（仅示意格式，不是测量结果）：

```
LogTemp: Display: [Shanhai][Bench] BEGIN label=highway/High/run1 preset=High
LogTemp: Display: [Shanhai][Bench] PRESET name=High index=0 sgLevel=2 screenPct=100 csmRes=1024 csmCascades=2 shadowDistScale=0.70 aa=TAA(2)
LogTemp: Display: [Shanhai][Bench] highway/High/run1 | frames=1420 sec=25.00 avgFps=56.8 onePctLowFps=34.2 p50=16.90ms p95=24.10ms p99=31.80ms min=8.70ms max=89.40ms
LogTemp: Display: [Shanhai][Bench] WROTE C:/code/driver/unreal/Saved/ShanhaiBench/ShanhaiBench.csv
```

其它辅助行（都带 `[Shanhai][Bench]` 前缀但不含 `| frames=`，解析汇总行时用 `frames=` 即可区分）：

- `BEGIN label=... preset=...` — `Begin()` 时。
- `PRESET name=... index=... sgLevel=... screenPct=... csmRes=... csmCascades=... shadowDistScale=... aa=TAA(2)` — `ApplyPreset()` 成功时。
- `BUILD scene=... preset=... run=... buildMs=...` — **集成脚本**在读 `StartHighway/StartCity/StartMode` 前后计时输出（不属于 FShanhaiBench 本身；见 §7）。
- `WROTE <path>` — CSV 写入成功时。
- 警告：`skipped one ... s frame interval ...`、`long frame ... ms kept in stats ...`、`WARN label=... skippedLongFrames=...`、`PRESET ... partially applied ...`、`WriteReport skipped/failed ...`。

**统计定义**（与 `ShanhaiBench.h` 顶部注释一致）：

| 指标 | 定义 |
|---|---|
| 帧 / 帧时 | 相邻两次 `Sample()` 的墙钟间隔（ms）；`Begin()` 之后第一次 `Sample()` 只锁定时钟、被忽略。`Sample()` 每帧只调一次，**不要在 `UpdateAuto` 里再调一次**。 |
| `frames`, `sec` | 有效样本数；`sec = Σ 帧时(ms) / 1000`（不是 `End-Start` 的墙钟，首帧忽略间隔与 >5s 外部挂起不计）。 |
| `avgFps` | `frames / sec`（= `1000 / 平均帧时`）。 |
| `onePctLowFps` | 把帧时升序排序，取最差 `ceil(1% × frames)` 帧（至少 1 帧；<100 帧时即最差 1 帧），`worstN × 1000 / Σ最差帧时(ms)` —— 即最差尾部的平均 FPS（帧数加权/harmonic 意义）。 |
| `p50/p95/p99` | 最近秩（nearest-rank）：升序第 `ceil(p% × N)` 个值（1-based），单位 ms。 |
| `min/max` | 最小 / 最大单帧时（ms）。`max` 是单帧离群值，门槛不直接卡它，但应看日志里的长帧警告。 |
| 长期挂起 | 单个间隔 **> 5.0 s** 视为外部挂起（最小化/后台/调试器断点/休眠），**丢弃**并计数 `SkippedLongFrames`，日志告警；1.0–5.0 s 的间隔**保留**进统计并打长帧告警（真实卡顿必须反映在 1% low / p99 里）。 |

> 选 5 s 阈值的原因：25 s 窗口里若最小化几分钟，一个 60 s 的间隔会让 `avgFps` 直接失真；而 1–5 s 的卡顿（例如场景切换未排除干净）仍应算作真实 hitch。CSV 的 `skippedLongFrames` 列会记录被丢弃数量，解析时应显示；若不为 0，该次运行应视为**受干扰，重跑**。

---

## 3. 基准协议

### 3.1 机器与运行环境（每次记录）

在结果表旁记录（模板）：

| 项 | 值 |
|---|---|
| 日期 / 时间（Asia/Hong_Kong） | |
| 仓库 commit（`git rev-parse --short HEAD`）+ 是否有未提交改动 | |
| 构建：Editor `-game`（Development）/ 打包 `Shanhai.exe`（Development，`artifacts/package/Windows/Shanhai.exe`） | |
| CPU / 内存 | 参考机：4 核 i3（README；补具体型号） |
| GPU / 显存 / 驱动版本 | 参考机：RTX 3050 Laptop 6GB（补驱动号） |
| OS / 电源模式 / 是否插电 | |
| 分辨率 / 窗口模式 | 1920×1080，`-windowed`（`-ResX=1920 -ResY=1080`） |
| 后台程序 | 关闭录屏/直播/浏览器/下载/构建；不要同时跑 UE 编辑器或编译 |
| 首次 shader 编译 | 已缓存（先跑过一次非基准启动，或脚本自动等待着色器稳定）；记录是否首次 |

- 用**同一构建、同一台机器、同一电源模式**对比三档；Editor `-game` 与打包 exe 的数值不可混用（editor 有额外开销，不是同一口径）。正式记录优先用**打包 exe**；开发期回归可用 `-game`，两者分别记录。
- 参考机是笔记本：插电、性能模式、散热正常；不要在被墙插电源/后台 Windows Update 占用时测。
- 保持窗口**前台**、不要移动鼠标/拖动窗口/Alt-Tab/最小化；不要同时截图（`TakeShot` 的 GPU 回读会造成卡顿，bench 分支不会调用它）。
- 关闭系统叠加层（Xbox Game Bar / NVIDIA overlay 等）以减少干扰。

### 3.2 启动命令

**编辑器 `-game`（开发/回归）** —— 先确认 `$UE` 指向 UE 5.9：

```powershell
$UE = 'C:\Users\zunff\Epic Games\UE_5.9'
$log = 'C:\code\driver\artifacts\ue\bench.log'
& "$UE\Engine\Binaries\Win64\UnrealEditor.exe" 'C:\code\driver\unreal\Shanhai.uproject' `
    -game -windowed -ResX=1920 -ResY=1080 -nosplash -log "-abslog=$log" `
    -ShanhaiScript=bench -DisableAllScreenMessages
```

或复用一键脚本（`run-ue.ps1` 自带 `-abslog=artifacts\ue\run.log`，`-ExtraArgs` 原样追加；`-Shots` 开关不要加）：

```powershell
.\run-ue.ps1 -ResX 1920 -ResY 1080 -ExtraArgs '-ShanhaiScript=bench -DisableAllScreenMessages'
```

**打包 exe（正式记录）**：

```powershell
& 'C:\code\driver\artifacts\package\Windows\Shanhai.exe' `
    -windowed -ResX=1920 -ResY=1080 -nosplash -log `
    -abslog='C:\code\driver\artifacts\ue\bench-packaged.log' `
    -ShanhaiScript=bench -DisableAllScreenMessages
```

- 打包版日志默认也写 `artifacts\package\Windows\Shanhai\Saved\Logs\Shanhai.log`；用 `-abslog=...` 可固定输出路径（推荐）。
- `-DisableAllScreenMessages` 只关闭引擎屏幕提示，不影响采样；不加也可以（有提示时略影响观感，不影响数值）。
- 打包版 CSV 默认写到 `artifacts\package\Windows\Shanhai\Saved\ShanhaiBench\ShanhaiBench.csv`（以日志 `WROTE` 行为准）；编辑器 `-game` 写到 `unreal\Saved\ShanhaiBench\ShanhaiBench.csv`。
- 可选参数（§7 的示例代码支持）：`-ShanhaiBenchSampleSeconds=25`（默认 25，夹在 3–120）、`-ShanhaiBenchRepeats=2`（默认 2，夹在 1–10）。快速冒烟可用 `-ShanhaiBenchSampleSeconds=5 -ShanhaiBenchRepeats=1`（**不可作为正式门槛数据**）。
- VSync/帧率上限由 bench 分支通过 `GEngine->Exec` 明确关掉：`r.VSync 0` 与 `t.MaxFPS 0`（在 `ApplyPreset` 之后、预热之前）。若日志出现命令被拒警告，请记录并排查。

### 3.3 场景矩阵与路线

| # | 标签前缀 `scene` | 入口 | 视角 | 自动行驶 | 25 s 采样约行驶 | 备注 |
|---|---|---|---|---|---|---|
| 0 | `highway` | `StartHighway()`（`hw_express` 山海高速） | 追尾 `Chase` | 车道保持，目标 ~21 m/s；从 S≈22 m 出发 | ≈ 500 m（路线 1.4–1.5 km） | 默认矩阵；不含后视镜 SceneCapture |
| 1 | `city` | 优先 `StartCity()`；否则 `StartContract("city_run")`（M2.3 山海城，0.9 km 合同） | 追尾 `Chase` | 车道保持；非 bHighwayScene 时目标 ~12.5 m/s（见 §7 合并后核对） | ≈ 300 m | **M2.3 合并后**才能实跑；合并后核对路线长度/终点未到、车道中心、HUD 文案 |
| ~~2~~ | ~~`canal`~~（**已移出基准 · 保留支线 · 暂停迭代**） | `StartMode(EShanhaiMode::Canal)`（枫桥号） | 追尾 `Chase` | 航道保持，目标 ~5.6 m/s | ≈ 140 m | 历史记录（§8.1–8.6；2026-12-21 13:30 起不跑）：会穿过通济桥（S=95）等；采样窗口不触发靠泊结算 |

- **固定条件**：`Career.Weather = 0`（公路/城市 = 黄昏，运河 = 午后）在 `Start*` 之后于内存中设置并 `ApplyMood(Mode)`，不调用 `ShanhaiCareer::Save`（不会把天气写回存档；退出时恢复原值）；`View = EShanhaiView::Chase; bCamInit = false`；**不调用 `TakeShot`、不 `FinishRun`、不 `SaveProgress`**；HUD 正常绘制（`RefreshUi` + Slate 叠加层保持开启，代表真实 gameplay）。
- **city 车道/速度兼容（已实测）**：`StartCity()` 把 `bHighwayScene=false / bCityScene=true`；现有车道保持用 `bHighwayScene ? 2.35 : 1.85` 作为车道中心、`(bHighwayScene ? 21.0 : 12.5) + UpPower` 作为目标速度，正好匹配城市 `CityCruise(..., 1.85f, ...)` 的右车道（1.85 m）与城市目标速度（12.5 m/s + UpPower）；首轮 `STATE` 日志显示 city 25 s 内从 S≈22 开到 S≈401.4（≈14.9 m/s）、`state=4 (Playing)`，未到终点（`DropS=880.7`）、未停驶，无需改动既有 lane assist（`city` 脚本也不受影响）。
- **固定种子/路线**：场景生成使用固定随机种子（车道树 `FRandomStream(87121)`、车流 `447721`、运河植被 `20261220`）；车辆由 `UpdateAuto` 的车道保持控制器驾驶。帧时量化会让每帧的油门略有差异，但路线与配置相同；这也是要**重复 2 次**的原因之一。
- 场景资产/天气不随档位变化；三档只通过 `ApplyPreset` 改变渲染画质（§4）。
- 每个任务（run × scene × preset）都会重新 `Start*` 建一次场景，然后才切档 → 每次测量都是「新场景 + 该档」；场景构建耗时单独记在 `BUILD ... buildMs=...`，不计入采样。
- **顺序（2026-12-21 13:30 起）**：`run1: highway/High → highway/Medium → highway/Low → city/High → city/Medium → city/Low`，然后 `run2` 重复同样 **6 个任务**（`-ShanhaiBenchRepeats=2` 时共 12 个，约 6–7 分钟）；`BenchTask >= 6 * BenchRepeats` 结束，`SceneIdx = (BenchTask / 3) % 2`、`BenchRun = BenchTask / 6 + 1`。**历史（含 canal）**：每 repeat 9 个任务（`run1: … city/Low → canal/High → … → canal/Low`，`BenchTask / 9 + 1`），自 13:30 起不再运行。场景外层、档位内层，便于对比同场景三档；重新建场景也避免了跨档残留的流送/缓存偏差。
- **可选场景 `highway-fp`（不参与默认门槛）**：把 `View = EShanhaiView::First`（并让 `UpdateTruckCamera` 的首帧视角初始化正确），可测第一人称 + 2×SceneCapture 后视镜的代价；可在 bench 分支用 `-ShanhaiBenchCockpit=1` 或临时改 `View` 实现。建议在 M4.2 后视镜优化前后各跑一次，对比 `avgFps` 与 `p99`。
- **可选天气**：4 套天气（0/1/2/3）亮度/雾/Bloom 不同，性能不同；默认矩阵固定天气 0。若要测雨/夜，单独加 `-ShanhaiBenchWeather=2` 并另表记录，不与默认对比混用。

### 3.4 重复与聚合

- 正式数据：`BenchRepeats = 2`（两次完整 9 任务矩阵）。每个 (scene, preset) 有 2 个 `[Shanhai][Bench]` 汇总行（`run1`、`run2`）。
- 聚合（与 §6 脚本一致）：
  - `avgFps_mean = (run1.avgFps + run2.avgFps) / 2`
  - `onePctLowFps_mean = (run1.onePctLowFps + run2.onePctLowFps) / 2`
  - `p99_worst = max(run1.p99, run2.p99)`（保守）；`p95`/`p50` 同理可取均值，门槛只用 p99。
  - 两次的 `avgFps` 相差 **> 10%** 或任一 run 的 `skippedLongFrames > 0` 或日志有长帧告警：判为不稳定，记录原因并补跑；补跑后取两次稳定值并在备注说明。
- 门槛判定：`avgFps_mean ≥ avg门槛` **且** `onePctLowFps_mean ≥ 1% low门槛` **且** `p99_worst ≤ p99上限`；任一不满足即 **FAIL**。缺 2 次运行 → **INCOMPLETE**（不计 PASS）。

---

## 4. 三档画质预设（UE 5.9 实测 cvar 口径）

`FShanhaiBench::ApplyPreset(World, Preset)` 的实现全部基于 UE 5.9 引擎里真实注册的 console variable（核对来源：`Engine/Config/BaseScalability.ini`、`Engine/Source/Runtime/Engine/Private/Scalability.cpp`、`Engine/Private/SceneView.cpp`；本机 UE 5.9 安装目录）。`0 High` 是默认基准档，`RestoreDefaults` 即回到 High。

### 4.1 预设表

| 控制项 | High (0, 默认) | Medium (1) | Low (2) | 含义 / UE 5.9 备注 |
|---|---|---|---|---|
| `sg.ResolutionQuality` → `r.ScreenPercentage` | **100** | **80** | **67** | 主渲染分辨率百分比（1080p 输出不变）：内部 ≈ 1920×1080 / 1536×864 / 1286×724，像素数 ≈ 100% / 64% / 45%。`sg.ResolutionQuality` 的值本身就是百分比（不是 0–4 级）。显式 `r.ScreenPercentage` 在组之后执行，确保生效。 |
| `sg.AntiAliasingQuality` | 2 | 1 | 0 | 带动 `[AntiAliasingQuality@2/1/0]`：TAA quality 1 / 1 / 0；TSR 相关 cvars 在 TAA 下不生效。 |
| `sg.ShadowQuality` | 2 | 1 | 0 | 组本身：`[ShadowQuality@2]` 原值 = 4 CSM 级联 / MaxCSMResolution 2048 / MaxResolution 1024 / DistanceScale 0.85；`@1` = 1 级联 / 1024 / 1024 / 0.70；`@0` = `r.ShadowQuality=0`（太阳阴影关）/ 512 / 512 / 0.60。**M4.2：High 的 3 个显式值已再平衡为 2 级联 / CSM 1024 / 0.70（见下面 3 行）**，仍保留 `sg.ShadowQuality 2` 的其余质量项（`r.ShadowQuality=5`、MaxResolution 1024、RadiusThreshold 等）。 |
| `sg.GlobalIlluminationQuality` | 2 | 1 | 0 | 项目已关 Lumen（`r.DynamicGlobalIlluminationMethod=0`、`r.GenerateMeshDistanceFields=False`）；该组实际只影响 `r.AOQuality` / `r.DistanceFieldAO` 与 `r.SkylightIntensityMultiplier`（Low = 0.8，画面整体略暗，对比截图时注意）。 |
| `sg.ReflectionQuality` | 2 | 1 | 0 | `[ReflectionQuality@2/1/0]` 改 `r.SSR.Quality` / Lumen 反射；本项目 `r.ReflectionMethod=0`（无 SSR/Lumen 反射，README 亦说明），**预期几乎无性能差异**（可作测量噪声对照）。 |
| `sg.PostProcessQuality` | 2 | 1 | 0 | Bloom 分辨率 50% / 35.36% / 25%、BloomQuality 5 / 4 / 4、SSAO（MaxQuality 100 / 60 / 0、Levels -1 / -1 / 0）、DoF 2 / 1 / 0、LensFlare 2 / 0 / 0；项目已关 MotionBlur（`MotionBlurAmount=0`）、LensFlare 默认 off。主要影响 Bloom（0.55 强度）与 SSAO。 |
| `sg.EffectsQuality` | 2 | 1 | 0 | Refraction 2 / 0 / 0、SSGI quality 2 / 1 / 0、TranslucencyLightingVolume.Dim 48 / 32 / 24、ParticleLightQuality 1 / 0 / 0、VolumetricCloud 1 / 1 / 0（项目未放体积云 Actor，云项预期无效果）。 |
| `sg.TextureQuality` | 2 | 1 | 0 | MaxAnisotropy 4 / 2 / 1、Streaming MipBias 0 / 1 / 16、Streaming.PoolSize 800 / 600 / 400 MB。项目贴图多为 512–1K，预期收益有限；Low 的 MipBias 16 会明显变糊，仅作最低档。 |
| `sg.ShadingQuality` | 2 | 1 | 0 | UE 5.9 主要是 HairStrands / `r.AnisotropicMaterials`（High 1，中低 0）；项目无发丝/各向异性材质，**预期几乎无影响**。 |
| `sg.FoliageQuality` | 2 | 1 | 0 | ⚠️ UE 5.9 `[FoliageQuality@0..3]` 是**空节**（不设任何 cvar）→ 设了也**无效果**；植被密度如需分档要在代码里做（见 `PERF_AUDIT.md` 建议 5/11）。 |
| `sg.ViewDistanceQuality` | 2 | 1 | 0 | `r.ViewDistanceScale` 0.8 / 0.6 / 0.4（加 SkeletalMeshLODBias 0 / 1 / 2）；影响视距/剔除缩放。 |
| `r.Shadow.MaxCSMResolution`（显式） | **1024** | 1024 | 512 | High 由原 `[ShadowQuality@2]` 的 2048 降到 1024（M4.2 A/B 主杠杆之一）；Medium/Low 与组一致。 |
| `r.Shadow.CSM.MaxCascades`（显式） | **2** | 1 | 1 | High 由原 `@2` 的 4 级联降到 2（M4.2 A/B 主杠杆之一）；Medium/Low 与组一致（`@0` 已关阴影）。**引擎默认 Epic(3) 是 10 级联**。 |
| `r.Shadow.DistanceScale`（显式） | **0.70** | 0.70 | 0.60 | 缩放 `SetDynamicShadowDistanceMovableLight(16000.f)` 的 160 m 动态阴影距离（High 由 0.85→0.70，≈112 m；Medium 同 0.70；Low 0.60）。 |
| `r.AntiAliasingMethod`（显式 pin） | 2 | 2 | 2 | **UE 5.9：0 关、1 FXAA、2 TAA、3 MSAA、4 TSR、5 SMAA**（`SceneView.cpp` cvar help；引擎默认 4）。项目 `DefaultEngine.ini` 写的是 2 → 当前实际是 **TAA 而不是 TSR**；打包日志亦确认 `Set CVar [[r.AntiAliasingMethod:2]]`。三档统一 pin 为 2 以便与现网基线对比；若 M4.2 决定切 TSR，需同时改 ini 与本 pin，并重新实拍/基准。 |

**所有档位都保持不变的项目**：`r.DynamicGlobalIlluminationMethod=0`（无 Lumen）、`r.ReflectionMethod=0`（无 SSR/Lumen 反射）、`r.Shadow.Virtual.Enable=0`（无 VSM）、`r.GenerateMeshDistanceFields=False`、`r.RayTracing=False`、导入静态网格 Nanite 全关、`r.DefaultFeature.AutoExposure=True`、Bloom/Vignette/FilmGrain/SceneFringe 的 PostProcessVolume 参数、雾/天空光/太阳/天气、`View`、分辨率、HUD、场景内容。即：三档是在**同一套非 Lumen 渲染管线**内做缩放，不含 Lumen/VSM 开关变量。

**执行顺序与覆盖关系**：`ApplyPreset` 先设 `sg.ResolutionQuality` + 10 个 `sg.*` 组（每组触发 `ApplyCVarSettingsFromIni` 写 `ECVF_SetByScalability` 优先级），再显式设 `r.ScreenPercentage`、3 个 `r.Shadow.*`、`r.AntiAliasingMethod 2`（`GEngine->Exec` 为 console 优先级，高于 scalability）。因此显式值总是覆盖组默认值。若某条命令被 `Exec` 拒绝，会打 `[Shanhai][Bench] PRESET ... partially applied ...` 警告并返回 `false`；实跑日志出现此警告应视为失败重跑。

**默认档（M4.2 起）**：`BeginPlay` 在 `InitEnvironmentActors()` 之后调用 `Bench.ApplyPreset(World, QualityPreset)`，`QualityPreset` 默认 0（High），可用 `-ShanhaiQuality=low|medium|high` 覆盖；即**正常启动/自动演示/截图都默认使用上表的 High 档**（此前不设档时引擎按 Epic@3 加载）。bench 脚本每个任务仍按矩阵覆盖三档；退出无需恢复（进程级 cvar）。

**与旧运行口径的关系**：此前没有 `Saved/Config` 也没有画质设置 UI，打包版 `garage` 日志显示引擎按**默认 Epic（`[*Quality@3]`）** 加载：`r.Shadow.CSM.MaxCascades=10`、`r.Shadow.MaxResolution=2048`、`r.Shadow.MaxCSMResolution=2048`、`r.Shadow.DistanceScale=1.0`、`r.Shadow.CSM.TransitionScale=1.0`、`r.Bloom.ScreenPercentage=50`、`r.AntiAliasingMethod=2`（TAA）等。所以：
- **优化前 High（= 引擎 High/level 2）已比旧隐式默认（Epic/level 3）轻**（4 级联替代 10 级联、阴影 MaxResolution 1024 替代 2048 等）；**M4.2 优化后 High 进一步再平衡为 2 级联 / CSM 1024 / 0.70**（见 §8.6 A/B：highway/High 39.1→90.8 fps）。旧日志 ~29 fps 只作历史参考，与任何 bench 档位都不可直接比较。
- 如果产品想保留当前 Epic 观感作为「High」，可把预设表第 0 行的 GroupLevel 改为 3 并把 cascades 显式设 10（不推荐首轮这样做；先按表跑出基线，再决定）。
- Low 的阴影全关（`r.ShadowQuality=0`）、SSAO 关、分辨率 67%、SkylightIntensityMultiplier 0.8 → 画面亮度/观感与 High 有可见差异，属预期。

**已知无效/低效组（不要指望它们带来大收益）**：`sg.FoliageQuality`（UE 5.9 空节，0 效果）、`sg.ShadingQuality`（几乎 0 效果）、`sg.ReflectionQuality`（项目无 SSR/Lumen 反射，~0 效果）、`sg.GlobalIlluminationQuality`（无 Lumen/GI，仅 AO 与天光强度）、`sg.EffectsQuality`（无体积云/粒子灯，主要影响很小）。真正显著的杠杆是：**阴影（组 + 显式 CSM）、屏幕百分比、PostProcess（Bloom/AO）、ViewDistance、TAA 低档**。`PERF_AUDIT.md` 的优化建议以这些真实生效项为准。

---

## 5. 指标定义与建议门槛

### 5.1 建议门槛（提议值；首轮实跑后由 lead 校准）

| 档位（1080p，追尾，稳态 25 s） | `avgFps`（两次均值） | `onePctLowFps`（两次均值） | `p99`（两次最差） | 备注 |
|---|---|---|---|---|
| High (0) | **≥ 60.0** | **≥ 30.0** | ≤ 40.0 ms | 对应 ROADMAP「3050 中高 ≥ 50–60 fps」的上沿；若首轮未达标先优化 |
| Medium (1) | **≥ 90.0** | **≥ 45.0** | ≤ 25.0 ms | 中档 1080p 目标 |
| Low (2) | **≥ 120.0** | **≥ 60.0** | ≤ 17.0 ms | 低档 1080p 目标 |

- 为什么 `1% low` 门槛低于 `avg` 的 1/2（如 High 60 → 30）：允许偶发 30 ms 级帧，但不允许持续抖动；`p99` 再兜底单帧尾部。
- 单帧 `max` **不单独设门槛**（可能被一次加载/流送尖峰拉高）；但若日志出现 `long frame ... kept in stats`（>1 s）或 `max > 250 ms`（High）/`>150 ms`（Medium）/`>100 ms`（Low），应在结果里标黄并排查（可能场景未稳定、预热不足、后台干扰）。
- 判定只看上表的聚合值；**不建议**按单次 run 的均值直接判定（受温度/后台波动）；但若两次差异 >10% 或 `skippedLongFrames > 0`，该组补跑。
- 门槛是工程目标，不是物理定律；参考机首轮数据出来后可据实调整（由 lead 决定并在本文件记录调整理由）。不要为了过门槛改统计定义。

### 5.2 需要同时汇报的辅助数据

- 每场景每档的 `BUILD scene=... buildMs=...`（场景构建耗时；ms）——用来跟踪生成/切换卡顿（见审计建议 9）。
- `log` 中 `PRESET ...` 行（确认每档实际生效的 cvar 集合；若出现 `partially applied`，数据无效）。
- `SkippedLongFrames`、长帧警告数量。
- 如条件允许，另附一次 `stat unit` / `stat RHI` / `stat gpu` 截图或日志（Game/GPU/Draw calls/Triangles 数）用于解释瓶颈；bench 本身不采集这些。

---

## 6. 日志解析

### 6.1 先 grep 出汇总行

PowerShell（推荐；PS 5.1/7 均可）：

```powershell
Select-String -Path 'artifacts\ue\bench.log' -Pattern '\[Shanhai\]\[Bench\].*\| frames='
```

或 `findstr /C:"[Shanhai][Bench]" artifacts\ue\bench.log`，或 Python/文本编辑器搜 `[Shanhai][Bench]`。打包版日志默认在 `artifacts\package\Windows\Shanhai\Saved\Logs\Shanhai.log`（若用 `-abslog` 则以指定路径为准）。

行内前缀形如 `[2026.12.21-09.30.12:345][ 123]LogTemp: Display: `，解析时直接匹配 `[Shanhai][Bench]` 之后的正文即可（`Sample()`/统计不受日志帧号影响，测的是墙钟；日志里的 `[ 123]` 是引擎日志帧号，**不是** bench 的 frames）。

### 6.2 PowerShell 解析（逐次 + 聚合 + 门槛判定）

把下面保存为 `tools\parse-bench.ps1`，用 `-LogPath` 指向日志；若直接粘贴到 `pwsh`，请去掉第一行 `param(...)` 并先设 `$LogPath = '...'`：

```powershell
param([string]$LogPath = 'artifacts\ue\bench.log')
$pattern = '\[Shanhai\]\[Bench\]\s+(?<label>.+?)\s+\|\s+frames=(?<frames>\d+)\s+sec=(?<sec>[\d.]+)\s+avgFps=(?<avg>[\d.]+)\s+onePctLowFps=(?<low>[\d.]+)\s+p50=(?<p50>[\d.]+)ms\s+p95=(?<p95>[\d.]+)ms\s+p99=(?<p99>[\d.]+)ms\s+min=(?<min>[\d.]+)ms\s+max=(?<max>[\d.]+)ms'
$rows = foreach ($line in Get-Content -LiteralPath $LogPath -Encoding UTF8) {
    if ($line -match $pattern) {
        $label = $Matches['label'].Trim()
        $parts = $label.Split('/')
        [pscustomobject]@{
            Label = $label
            Scene = if ($parts.Length -ge 3) { $parts[0] } else { '?' }
            Preset = if ($parts.Length -ge 3) { $parts[1] } else { '?' }
            Run = if ($parts.Length -ge 3) { $parts[2] } else { '?' }
            Frames = [int]$Matches['frames']; Sec = [double]$Matches['sec']
            AvgFps = [double]$Matches['avg']; OnePctLow = [double]$Matches['low']
            P50 = [double]$Matches['p50']; P95 = [double]$Matches['p95']; P99 = [double]$Matches['p99']
            Min = [double]$Matches['min']; Max = [double]$Matches['max']
        }
    }
}
if (-not $rows) { Write-Host '未找到 [Shanhai][Bench] 汇总行（先确认 bench 已接入并跑过）'; return }
$rows | Format-Table Label,Frames,Sec,AvgFps,OnePctLow,P50,P95,P99,Min,Max -AutoSize

# 建议门槛（与 docs/PERF_BENCH.md §5 一致）：avg, 1% low, p99 ms
$thresholds = @{
    High   = @{ Avg = 60.0; Low = 30.0; P99 = 40.0 }
    Medium = @{ Avg = 90.0; Low = 45.0; P99 = 25.0 }
    Low    = @{ Avg = 120.0; Low = 60.0; P99 = 17.0 }
}
$rows | Group-Object Scene,Preset | Sort-Object Name | ForEach-Object {
    $g = $_.Group
    $avg = ($g | Measure-Object AvgFps -Average).Average
    $low = ($g | Measure-Object OnePctLow -Average).Average
    $p99 = ($g | Measure-Object P99 -Maximum).Maximum
    $t = $thresholds[$g[0].Preset]
    $ok = ($null -ne $t) -and ($g.Count -ge 2) -and ($avg -ge $t.Avg) -and ($low -ge $t.Low) -and ($p99 -le $t.P99)
    $verdict = if ($g.Count -lt 2) { 'INCOMPLETE' } elseif ($ok) { 'PASS' } else { 'FAIL' }
    [pscustomobject]@{
        Scene = $g[0].Scene; Preset = $g[0].Preset; Runs = $g.Count
        AvgFpsMean = [math]::Round($avg, 1); OnePctLowMean = [math]::Round($low, 1)
        P99Worst = [math]::Round($p99, 2); Verdict = $verdict
    }
} | Format-Table -AutoSize
```

### 6.3 Python 解析（逐次 + 聚合 + Markdown 表 + 退出码）

`python` 不在 PATH 时用 `py -3` 或随附 Python。把下面存成 `tools\parse-bench.py`：

```python
#!/usr/bin/env python3
"""Parse [Shanhai][Bench] summary lines -> per-run table + mean + gate verdict.

Usage: python tools/parse-bench.py artifacts/ue/bench.log [more.log ...]
Exit code: 0 if every (scene, preset) has >=2 runs and PASS, 1 otherwise.
"""
import re
import statistics
import sys
from collections import defaultdict
from pathlib import Path

LINE = re.compile(
    r"\[Shanhai\]\[Bench\]\s+(?P<label>.+?)\s+\|\s+frames=(?P<frames>\d+)\s+sec=(?P<sec>[\d.]+)"
    r"\s+avgFps=(?P<avg>[\d.]+)\s+onePctLowFps=(?P<low>[\d.]+)\s+p50=(?P<p50>[\d.]+)ms"
    r"\s+p95=(?P<p95>[\d.]+)ms\s+p99=(?P<p99>[\d.]+)ms\s+min=(?P<min>[\d.]+)ms\s+max=(?P<max>[\d.]+)ms"
)
# avgFps, 1% low FPS, p99 ms (proposed gates, see docs/PERF_BENCH.md section 5)
THRESHOLDS = {"High": (60.0, 30.0, 40.0), "Medium": (90.0, 45.0, 25.0), "Low": (120.0, 60.0, 17.0)}
REQUIRED_RUNS = 2


def parse(path):
    rows = []
    for raw in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        m = LINE.search(raw)
        if not m:
            continue
        d = m.groupdict()
        parts = (d["label"].strip().split("/") + ["?", "?", "?"])[:3]
        rows.append({
            "label": d["label"].strip(), "scene": parts[0], "preset": parts[1], "run": parts[2],
            "frames": int(d["frames"]), "sec": float(d["sec"]), "avg": float(d["avg"]),
            "low": float(d["low"]), "p50": float(d["p50"]), "p95": float(d["p95"]),
            "p99": float(d["p99"]), "min": float(d["min"]), "max": float(d["max"]),
        })
    return rows


def main(paths):
    rows = [r for p in paths for r in parse(p)]
    if not rows:
        print("No [Shanhai][Bench] summary lines found. Is -ShanhaiScript=bench wired and has it run?", file=sys.stderr)
        return 1

    print("## Per-run samples\n")
    print("| label | frames | sec | avgFps | 1% low | p50 ms | p95 ms | p99 ms | min ms | max ms |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for r in rows:
        print(f"| {r['label']} | {r['frames']} | {r['sec']:.2f} | {r['avg']:.1f} | {r['low']:.1f} | "
              f"{r['p50']:.2f} | {r['p95']:.2f} | {r['p99']:.2f} | {r['min']:.2f} | {r['max']:.2f} |")

    groups = defaultdict(list)
    for r in rows:
        groups[(r["scene"], r["preset"])].append(r)

    print("\n## Aggregate (mean of runs; p99 = worst run) and gate\n")
    print("| scene | preset | runs | avgFps mean | 1% low mean | p99 worst ms | verdict |")
    print("|---|---|---:|---:|---:|---:|---|")
    all_pass = True
    for (scene, preset), g in sorted(groups.items()):
        avg = statistics.fmean(r["avg"] for r in g)
        low = statistics.fmean(r["low"] for r in g)
        p99 = max(r["p99"] for r in g)
        t = THRESHOLDS.get(preset)
        if len(g) < REQUIRED_RUNS:
            verdict = f"INCOMPLETE ({len(g)}/{REQUIRED_RUNS} runs)"
            all_pass = False
        elif t is not None and avg >= t[0] and low >= t[1] and p99 <= t[2]:
            verdict = "PASS"
        else:
            verdict = "FAIL"
            all_pass = False
        print(f"| {scene} | {preset} | {len(g)} | {avg:.1f} | {low:.1f} | {p99:.2f} | {verdict} |")

    spread_warn = [r["label"] for r in rows if r["frames"] < 30]
    if spread_warn:
        print(f"\nWARNING: very short windows (<30 frames): {', '.join(spread_warn)}", file=sys.stderr)

    print(f"\nOverall: {'PASS' if all_pass else 'NOT PASS (see verdicts above)'}")
    return 0 if all_pass else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:] or ["artifacts/ue/bench.log"]))
```

示例输出（**合成示意，非实测**）：

```
| scene | preset | runs | avgFps mean | 1% low mean | p99 worst ms | verdict |
|---|---|---:|---:|---:|---:|---|
| canal | High | 2 | 55.4 | 33.8 | 38.21 | FAIL |
| highway | High | 2 | 71.2 | 41.0 | 34.75 | PASS |
```

CSV（`<Saved>/ShanhaiBench/ShanhaiBench.csv`）列：`timestamp,label,preset,frames,seconds,avgFps,onePctLowFps,avgFrameMs,p50Ms,p95Ms,p99Ms,minMs,maxMs,worst1PctAvgMs,worst1PctFrames,skippedLongFrames`，可直接用 Excel / pandas 汇总或粘进 §8。

---

## 7. 集成 hook（精确步骤与示例代码）

> **状态（2026-12-21 13:35 更新）**：默认矩阵已改为 highway/city × 3 档 = 6 组合（canal 移出；`SceneNames[2]`、`SceneIdx = (BenchTask/3)%2`、`BenchRun = BenchTask/6+1`、`BenchTask >= 6*BenchRepeats`、去掉 Canal 的 StartMode 与 STATE 取值）；`-ShanhaiBenchScene=canal` 不再匹配任何任务（`BeginPlay` 打印警告）。下面 §7.4 的代码片段为当时含 canal 的 3 场景版本，仅作历史参考。
>
> 原状态（2026-12-21）：本节已在 `main @ 391f5e2`（M2.3 合并后）实施并实跑（见 §8）；M4.2 又加了 A/B 过滤（`-ShanhaiBenchScene=highway|city|canal`、`-ShanhaiBenchPreset=high|medium|low`，只跑匹配任务，供 25 s 单场景 A/B）、默认 High 档（`BeginPlay` → `Bench.ApplyPreset(World, QualityPreset)`）与 `-ShanhaiQuality=low|medium|high` 覆盖（`ShanhaiGameMode.h` 新增 `BenchOnlyScene/BenchOnlyPreset/QualityPreset` 成员）。实际改动位置：`ShanhaiGameMode.h` 的 `#include "ShanhaiCareer.h"` 后 + 文件末尾 Auto 区新增 8 个成员；`ShanhaiGameMode.cpp` `BeginPlay()` 的 `AutoName` 链加 `"bench"` 并解析 `-ShanhaiBenchSampleSeconds/-ShanhaiBenchRepeats`（实际 clamp 3–120 s / 1–10 次）；`Tick()` 末尾 `RefreshUi(Dt);` 后 `Bench.Sample();`；`ShanhaiAuto.cpp` 在 `city` 分支之后、`UpdateAuto` 末尾 `}` 之前加 `bench` 分支（自行控制 `AutoStep`，**没有**尾部 `++AutoStep;`；额外打了 `VIEWPORT`、`STATE` 行，便于核对分辨率与自动行驶状态）。下面保留完整步骤/代码作为复核与维护参考（行号以实际提交为准，按函数名定位）。

接入后的效果：`-ShanhaiScript=bench` 自动跑 3 场景 × 3 档 × 2 次（可用 `-ShanhaiBenchRepeats=1` 缩短），每任务 2.5 s 预热 + 25 s 采样（可被 `-ShanhaiBenchSampleSeconds` 覆盖），输出 `[Shanhai][Bench]` 行与 CSV，然后退出。**现有 `shots` / `highway` / `garage` / `coast` / `weather` / `cockpit` / `city` 脚本行为不变**（仅多一次 `Bench.Sample()` 空转 + `EAutoScript::Test` 的识别条件加 `bench`；本轮已实跑 `bench` 与冒烟，未改其它分支逻辑）。

### 7.1 `ShanhaiGameMode.h`

1. 在 `#include "ShanhaiCareer.h"` 之后加：

```cpp
#include "ShanhaiBench.h"
```

2. 在 `private:` 的 `// ---- autopilot / shots` 区域（`EAutoScript AutoScript = EAutoScript::None;`、`FString AutoName;` 那一段）加：

```cpp
	// ---- M4.1 performance bench (-ShanhaiScript=bench; only used by the Auto bench branch)
	FShanhaiBench Bench;
	int32 BenchTask = 0;              // 0..(9*BenchRepeats-1): (run, scene, preset)
	int32 BenchRun = 1;               // 1-based repeat index
	int32 BenchSavedWeather = 0;      // restored in memory when the script exits
	float BenchSampleSeconds = 25.f;  // optional: -ShanhaiBenchSampleSeconds=25
	int32 BenchRepeats = 2;           // optional: -ShanhaiBenchRepeats=2
	FString BenchPendingLabel;        // e.g. "highway/High/run1"
	FString BenchPendingPreset;       // "High" / "Medium" / "Low"
```

- `FShanhaiBench` 是普通 C++ 类（非 UObject），**不要**加 `UPROPERTY()`；它只持有 `FString`/`TArray<double>`，不引用 UObject，安全。
- 不需要新建 `EAutoScript` 枚举值：复用 `EAutoScript::Test` + `AutoName == TEXT("bench")` 即可（与现有 `highway`/`coast`/`garage` 等分支同一机制）。若偏好独立枚举，也可加 `Bench`，但要把下面所有 `AutoScript == EAutoScript::Test && AutoName == TEXT("bench")` 改成 `AutoScript == EAutoScript::Bench`，并同步 `BeginPlay` 的赋值；**不推荐**为了省一句话引入额外分支。

### 7.2 `ShanhaiGameMode.cpp` — `BeginPlay()` 的 `AutoName` 解析

定位 `AShanhaiGameMode::BeginPlay()` 里的：

```cpp
	const FString Script = FCommandLine::IsInitialized() ? FParse::Value(FCommandLine::Get(), TEXT("ShanhaiScript="), AutoName) ? AutoName : FString() : FString();
	if (AutoName == TEXT("shots")) AutoScript = EAutoScript::Shots;
	else if (AutoName == TEXT("test") || AutoName == TEXT("cockpit") || AutoName == TEXT("highway") || AutoName == TEXT("garage") || AutoName == TEXT("weather") || AutoName == TEXT("coast")) AutoScript = EAutoScript::Test;
	else AutoScript = EAutoScript::None;
```

- 在 `Test` 那一行的条件里加 `|| AutoName == TEXT("bench")`（合并后该行还会含 `|| AutoName == TEXT("city")`，保留它）。
- 在该 `if/else` 链之后、`InitEnvironmentActors()` 之前加可选覆盖解析（`FParse` 已通过现有 `Misc/CommandLine.h`/`FParse::Value` 使用可用；若编译报缺声明，加 `#include "Misc/Parse.h"`）：

```cpp
	// M4.1 bench: optional quick-smoke overrides (defaults: 25 s sample, 2 repeats).
	if (AutoName == TEXT("bench"))
	{
		FParse::Value(FCommandLine::Get(), TEXT("ShanhaiBenchSampleSeconds="), BenchSampleSeconds);
		FParse::Value(FCommandLine::Get(), TEXT("ShanhaiBenchRepeats="), BenchRepeats);
		BenchSampleSeconds = FMath::Clamp(BenchSampleSeconds, 3.f, 120.f);
		BenchRepeats = FMath::Clamp(BenchRepeats, 1, 10);
	}
```

- 说明：`FParse::Value` 对 `float`/`int32` 都有重载（UE 5.9 `Misc/Parse.h`）。`BenchTask` 等默认 0 即可，无需显式重置。
- 不要动 `AutoStableT` / 初始 `AutoWait = 4.5f` 逻辑：那是所有脚本共用的「等 shader 编译结束 + 3 s 稳定」门，bench 也受益。

### 7.3 `ShanhaiGameMode.cpp` — `Tick()` 每帧采样 hook

定位 `AShanhaiGameMode::Tick(float DeltaSeconds)` 末尾：

```cpp
	UpdateAudio(Dt);
	RefreshUi(Dt);
}
```

在 `RefreshUi(Dt);` 之后、函数右花括号之前加一行：

```cpp
	Bench.Sample(); // M4.1: no-op unless a bench window is open; first call after Begin() only latches the clock
```

- 只在这里调 `Sample()`；**不要**在 `UpdateAuto` 的 bench 分支里再调（会变成每帧两个样本，时间间隔错乱）。
- `Tick` 在 `State` 非 Playing（菜单/结算）也运行；`Sample()` 在非活动窗口是 no-op，所以安全；只有 bench 采样阶段（`State == Playing`）窗口才 active。
- 为什么在 Tick 末尾：采样间隔 = 相邻两次 Tick 末尾的墙钟差，包含本帧的输入/模拟/渲染提交整个帧周期；与 UE 日志帧号无关。`PlayTime` 是 clamp 过的模拟时间（`Dt` 被 clamp 到 0.05），**不能**当帧时用——不要用 `PlayTime`/`DeltaSeconds` 替代 `FPlatformTime::Seconds()`。

### 7.4 `ShanhaiAuto.cpp` — `UpdateAuto()` 的 `bench` 分支

定位 `void AShanhaiGameMode::UpdateAuto(float Dt)` 中最后一个 `else if (AutoScript == EAutoScript::Test && AutoName == TEXT("garage")) { ... }` 分支（合并后可能还有 `city` 分支；插在它们**之后**、函数末尾的 `}` 之前）。加入下面的 `else if`：

```cpp
	// ============================== M4.1 BENCH ==============================
	// -ShanhaiScript=bench : 3 scenes x 3 presets x BenchRepeats, 25 s sample after 2.5 s warm-up.
	// Phase is carried by AutoStep; this branch controls AutoStep itself -> NO trailing "++AutoStep;" here.
	else if (AutoScript == EAutoScript::Test && AutoName == TEXT("bench"))
	{
		switch (AutoStep)
		{
		case 0:
		{
			if (BenchTask == 0)
			{
				BenchSavedWeather = Career.Weather; // restored in memory on exit; bench never saves
			}
			BenchRun = BenchTask / 9 + 1;               // repeat 1..BenchRepeats
			const int32 SceneIdx = (BenchTask / 3) % 3; // 0 highway, 1 city, 2 canal
			const int32 Preset = BenchTask % 3;         // 0 High, 1 Medium, 2 Low
			static const TCHAR* const SceneNames[3] = { TEXT("highway"), TEXT("city"), TEXT("canal") };
			const FString SceneName(SceneNames[SceneIdx]);
			BenchPendingPreset = FShanhaiBench::PresetName(Preset);
			BenchPendingLabel = FString::Printf(TEXT("%s/%s/run%d"), *SceneName, *BenchPendingPreset, BenchRun);

			// 1) Start the scene. All three entry points reset the view to Chase.
			//    city (M2.3): prefer StartCity() (no career save, no level gate). If it does not exist yet,
			//    use StartContract(TEXT("city_run")) instead — but see the notes below about the save/level gate.
			//    If StartContract() saves the career, present the player's original weather for that call so the
			//    save keeps its value; the measurement weather is forced in memory just below (and restored on exit).
			Career.Weather = BenchSavedWeather;
			bAutoDrive = true;
			const double BuildStart = FShanhaiBench::NowSeconds();
			if (SceneIdx == 0) { StartHighway(); }
			else if (SceneIdx == 1) { StartCity(); } // fallback: StartContract(TEXT("city_run"));
			else { StartMode(EShanhaiMode::Canal); }
			const double BuildMs = (FShanhaiBench::NowSeconds() - BuildStart) * 1000.0;

			// 2) Fixed weather 0 (truck/city: golden hour; canal: afternoon), chase view, no screenshots.
			//    Career.Weather is changed in memory only, after Start* (so a StartContract() save cannot
			//    persist weather=0); BenchSavedWeather is restored on exit.
			Career.Weather = 0;
			ApplyMood(Mode);
			View = EShanhaiView::Chase;
			bCamInit = false;

			// 3) Apply quality tier + uncapped frame rate, then let the UpdateAuto prelude's compile gate
			//    and AutoWait warm-up run (AutoWait only counts down while no shader compilation is running).
			Bench.ApplyPreset(GetWorld(), Preset);
			GEngine->Exec(GetWorld(), TEXT("r.VSync 0"));
			GEngine->Exec(GetWorld(), TEXT("t.MaxFPS 0"));
			UE_LOG(LogTemp, Display, TEXT("[Shanhai][Bench] BUILD scene=%s preset=%s run=%d buildMs=%.1f"),
				*SceneName, *BenchPendingPreset, BenchRun, BuildMs);

			AutoWait = 2.5f; // >= 2 s warm-up after the scene + preset are in place
			AutoStep = 1;
			break;
		}
		case 1:
			// Warm-up finished (AutoWait expired while no compilation was running): open the sampling window.
			Bench.Begin(BenchPendingLabel, BenchPendingPreset);
			AutoStep = 2;
			break;
		case 2:
			// Sampling: AShanhaiGameMode::Tick() calls Bench.Sample() every frame while active.
			if (Bench.GetElapsedSeconds() >= BenchSampleSeconds)
			{
				Bench.End();
				Bench.LogSummary();
				Bench.WriteReport();
				AutoWait = 0.75f;
				AutoStep = 3;
			}
			break;
		case 3:
			++BenchTask;
			AutoStep = (BenchTask >= 9 * BenchRepeats) ? 4 : 0;
			break;
		default:
			Career.Weather = BenchSavedWeather; // in-memory only (no Save); process exits below
			FPlatformMisc::RequestExit(false);
			break;
		}
	}
```

**为什么这样排**（与任务描述里的顺序略作调整，理由如下）：

- `ApplyPreset` 放在 `Bench.Begin` **之前**、预热之前。若按 `Begin → ApplyPreset → Sample` 排，切档触发的影响（流送/管线/可能的 shader 编译、首帧抖动）会被算进采样。现在的顺序是：`Start* 建场景 → 固定天气/视角 → ApplyPreset → 2.5 s 预热（编译期间暂停计时）→ Begin → 25 s 采样`。`Begin` 后第一帧只锁时钟，`Sample` 的 25 s 窗口不含预热与建场景。
- 预热用 `AutoWait = 2.5f` 而不是自己写 `if (GShaderCompilingManager->IsCompiling())`：`UpdateAuto` 顶部已有的 `bCompiling` 门（约第 66–70 行）会在编译期间把 `AutoWait` 顶到 ≥0.5 并 `return`，等编译结束后才继续倒计时；所以 2.5 s 实际是「无编译 + 2.5 s」。初始 3 s shader 稳定（`AutoStableT`）+ 4.5 s 起始 `AutoWait` 仍由原逻辑保证（`bShadersReady` 后 `AutoStep=0`）。
- 采样结束条件用 `Bench.GetElapsedSeconds() >= BenchSampleSeconds`（墙钟自 Begin 起）；在 case 2 中调用 `End/LogSummary/WriteReport` 后 `AutoWait=0.75f` 再进入下一任务，避免同帧连切场景。
- 该分支**不要**像其他分支那样在 `switch` 后加 `++AutoStep;`：它在 case 里自行置 `AutoStep=1/2/3/4`（`AutoStep` 同时用来承载「阶段」与「下一个任务」）。`AutoStep=4` 的 default 分支会每帧调用 `RequestExit(false)`；`RequestExit` 幂等，进程随即退出。
- 任务索引：`BenchTask / 3 % 3` = 场景；`BenchTask % 3` = 档位；`BenchTask / 9 + 1` = run。顺序即 `run1: highway/High, highway/Medium, highway/Low, city/High, …, canal/Low`，`run2` 重复。`BenchTask >= 9 * BenchRepeats` 结束（默认 18 个任务）。
- `StartCity()` / `city_run` 是 city-builder WIP 中已见的接口与合同 id（`bCity`、`bCityScene`、`Ui.bCity`、`StartCity()`、`BuildCityDistrict()`；合同 `city_run` = 山海城配 · 早班鲜达，0.9 km，Lv.1）。合并后以实际代码为准：
  - 优先调用 `StartCity()`（像 `StartHighway()` 一样进入城市场景、重置 View/可见性，不写存档）。若它不设 `View=Chase`，本分支已补设。
  - 若只有 `StartContract(TEXT("city_run"))` 可用：它会 `ShanhaiCareer::Save`（ActiveContract 变为 city_run），并受 `Career.Level >= MinLevel` 校验；若当前存档等级不足，`StartContract` 直接 `return`（不会进入城市场景，bench 会把上一场景的数据错标成 city！）。此时要么在 bench 前用足够等级的存档，要么让城市入口不写存档，要么在 bench 里调用无存档的 `StartCity()`。
  - 合并后请核对车道保持（`UpdateAuto` 的 `Truck` 分支 `DesiredYaw` 用 `bHighwayScene ? 2.35f : 1.85f` 作为车道中心）是否适合城市道路；若城市车道中心不同，应在 lane-assist 里为 `bCityScene` 加对应中心（**只影响自动演示/bench，不影响手动驾驶**），并在 bench 冒烟时确认 25 s 内车辆没有出界/撞车/提前到终点/停住。
  - 核对城市路线长度 ≥ 采样时间内自动巡航的距离（按 12.5 m/s × 25 s ≈ 313 m 估算；若 `city` 被当作高速速度 21 m/s，则 ≈ 525 m）；不足则缩短 `BenchSampleSeconds` 或让城市 auto 目标速度匹配路线。若自动车在采样中途到达 `DropS` 泊位并停住，数据无效（avg 会显得很好但驾驶已停）。

**编译依赖**：`ShanhaiAuto.cpp` 已包含 `ShanhaiGameMode.h`（会带入 `ShanhaiBench.h`）、`HAL/PlatformMisc.h`、`Engine/Engine.h`、`Misc/Paths.h`；示例只用到 `FShanhaiBench`（经头文件）、`FPlatformMisc::RequestExit`、`GEngine->Exec`、`UE_LOG`、`FString::Printf`，无需新增 include。若你改用 `FPlatformTime` 而非 `FShanhaiBench::NowSeconds()`，给 `ShanhaiAuto.cpp` 加 `#include "HAL/PlatformTime.h"`。

### 7.5 构建、冒烟与正式实跑

1. **等 city-builder 释放构建槽位**（一次只跑一个 UE/构建进程；构建前确认没有残留的 UnrealEditor/ShaderCompileWorker）。
2. 构建（项目约定，见 ROADMAP §5）：
   ```powershell
   $ue = 'C:\Users\zunff\Epic Games\UE_5.9'
   & "$ue\Engine\Build\BatchFiles\Build.bat" ShanhaiEditor Win64 Development `
       -Project="C:\code\driver\unreal\Shanhai.uproject" -WaitMutex -FromMsBuild
   ```
   `ShanhaiBench.cpp` 会被自动编入模块；若编译报错先修（本轮未构建，属于首次编译这些新文件）。
3. **冒烟（1–2 分钟）**：先只跑 1 个 repeat、5 s 采样、全矩阵（9 任务，构建+2.5 s 预热约 1–2 分钟），或临时把 `BenchRepeats=1`：
   ```powershell
   & "$ue\Engine\Binaries\Win64\UnrealEditor.exe" 'C:\code\driver\unreal\Shanhai.uproject' `
       -game -windowed -ResX=1920 -ResY=1080 -nosplash -log -abslog='C:\code\driver\artifacts\ue\bench-smoke.log' `
       -ShanhaiScript=bench -ShanhaiBenchSampleSeconds=5 -ShanhaiBenchRepeats=1 -DisableAllScreenMessages
   ```
   检查日志：`[Shanhai][Bench] PRESET ...` 三档都出现且没有 `partially applied`；`BUILD` 3 场景各有（city 的 buildMs 合理）；共有 9 条 `| frames=` 汇总行、label 形如 `highway/High/run1`/`city/High/run1`/`canal/High/run1`；没有 `Unknown console command`/`Command not recognized`；进程自动退出（`RequestExit`）。再跑一次普通 `-ShanhaiScript=highway`（或合并后的 `city`）确认既有脚本未被影响（`AutoName` 改动只在 `bench` 条件内）。
4. 先逐档查看/hotfix 再跑正式：如果冒烟里 `highway` 的 `BUILD ... buildMs` 异常大或 `frames` 很少（例如 5 s 只有几十帧），先排查是否掉到调试器/编辑器编译或窗口不在前台。
5. **正式两轮**：不带 `-ShanhaiBenchSampleSeconds`/`-ShanhaiBenchRepeats` 运行（默认 25 s / 2 repeats；或显式 `-ShanhaiBenchSampleSeconds=25 -ShanhaiBenchRepeats=2`）。建议打包版与 `-game` 分别跑并各存一份日志/CSV；正式门槛用打包版。
6. 解析（§6）→ 填 §8 表格 → 写 `docs/ROADMAP_V2.md` M4.1 勾选与工作日志、README 的「帧率未做正式基准」条目替换为实测摘要（注明机器、构建、档位、门槛、是否达标/差距）→ 提交（lead 统一）。
7. 若首轮未达标：按 `docs/PERF_AUDIT.md` 的 P0/P1 建议优化，再跑同一协议；比较前后必须同档位、同场景、同构建类型、同机器。

### 7.6 回滚 / 安全边界

- 除 §7.1–§7.4 外无需改任何核心文件；`ShanhaiBench.*` 独立可删（删后把 include/成员/Tick 一行/bench 分支/BeginPlay 条件还原即可）。
- bench 分支**不调用** `FinishRun`、`SaveProgress`、`ShanhaiCareer::Save`、`TakeShot`、`CycleView` 等；不写存档进度；`Career.Weather` 只在内存中置 0 并在退出时恢复（注意：若城市用 `StartContract("city_run")` 作入口，它自身会保存 ActiveContract 一次——优先用 `StartCity()` 避免）。
- 若中途 Alt-F4/崩溃，存档不会被 bench 写坏（除了上述 city 入口的 ActiveContract 情形）；CSV 可能缺本次行。重跑前可删 `Saved/ShanhaiBench/ShanhaiBench.csv` 或用 `WriteReport(..., /*bAppend*/ false)`。
- 不要把 bench 分支接进 `-ShanhaiScript=shots` / `highway` / `garage` 等已有脚本的分支或改动它们的 `AutoStep`/`AutoWait` 语义。

---

## 8. 实跑记录（2026-12-21：优化前基线 §8.1–8.5 + M4.2 优化后复测 §8.6）

> **口径（重要）**：Editor `-game`（Development）、`-windowed -ResX=1920 -ResY=1080`（日志 `VIEWPORT res=1920x1080`，**未被桌面 clamp**）、`-ShanhaiScript=bench -ShanhaiBenchRepeats=1`（**1 次** 25 s 采样，非正式 2 次均值口径；受本轮 25 分钟时间盒限制）、3 场景（highway/city/canal）× 3 档（High/Medium/Low）、追尾视角、固定天气 0（公路/城市黄昏、运河午后）、**不含第一人称后视镜**、不截图；每个任务都重新 `Start*` 建场景，`BUILD buildMs` 单独记录（不计入采样）。
> 原始日志：`artifacts/ue/bench-baseline-1080p.log`；CSV：`artifacts/ue/bench-baseline-1080p.csv`（`artifacts/` 不入库；原始 `[Shanhai][Bench]` 行见 §8.2）。冒烟日志：`artifacts/ue/bench-smoke.log`（4 s × 9 任务，`-ShanhaiBenchRepeats=1`，数字与基线同量级：highway High 36.5 / city High 114.1 / canal High 75.8，验证了脚本与三档切换）。
> 正式协议仍要求 **2 次重复 + 打包版**；下表「单次判定」是按单次 25 s 结果对照 §5 门槛的**参考判定**，不是最终 PASS/FAIL。

### 8.1 运行元数据

| 项 | 值 |
|---|---|
| 日期 / 执行人 | 2026-12-21 10:42–10:46（Asia/Hong_Kong）/ perf-bench |
| 代码 | `main @ 391f5e2`（M2.3 山海城）+ 本轮 bench 接入（ShanhaiBench 已接入 GameMode/Auto，commit hash 见 `git log`） |
| 构建 | Editor `-game`（Development，`UnrealEditor.exe`）；**非打包版**（打包版仍是 03:53 旧版，不含城市/本轮 bench，待重打包后复测） |
| CPU / 内存 | Intel Core i3-14100F（4 物理核 / 8 线程）/ 15.85 GB 可用（16 GB） |
| GPU / 驱动 | NVIDIA GeForce RTX 3050 Laptop 6 GB（Win32_VideoController 报 `NVIDIA GeForce RTX 3050`）/ 32.0.16.2147 |
| OS / 电源模式 | Windows 11 企业版多会话 10.0.26300 / 平衡（未改电源计划；后台无构建/录屏） |
| 桌面 / 窗口 | 桌面 1920×1080；`-windowed -ResX=1920 -ResY=1080`；bench 日志 `VIEWPORT res=1920x1080`（实际渲染视口 1920×1080，**未 clamp**；无需退到 1600×900） |
| 采样 | `-ShanhaiBenchRepeats=1`；默认 25 s（实际 `sec=24.99–25.00`）；预热 2.5 s；VSync `r.VSync 0` + `t.MaxFPS 0` |
| 日志 / CSV | `artifacts/ue/bench-baseline-1080p.log` / `artifacts/ue/bench-baseline-1080p.csv`（另：`unreal/Saved/ShanhaiBench/ShanhaiBench.csv` 为游戏默认写入位置） |
| 备注 | 无 `skippedLongFrames`（9 个任务全 0）、无 bench 长帧（>1 s）告警；`max` 最大 44.55 ms（highway High）。日志有既有 `LogMaterial: Warning ... missing usage flag Nanite!`（Editor `-game` 每场景重建重复出现 2226 条；打包版旧日志亦有 176 条，Nanite 已关，属既有告警，不影响本口径）。无 Fatal/Assertion；进程正常 `RequestExit(0)`。 |

### 8.2 原始 `[Shanhai][Bench]` 汇总行

```text
[Shanhai][Bench] highway/High/run1 | frames=977 sec=24.99 avgFps=39.1 onePctLowFps=22.7 p50=24.16ms p95=40.33ms p99=43.81ms min=19.63ms max=44.55ms
[Shanhai][Bench] highway/Medium/run1 | frames=3356 sec=25.00 avgFps=134.2 onePctLowFps=108.7 p50=7.53ms p95=8.37ms p99=8.64ms min=5.40ms max=23.99ms
[Shanhai][Bench] highway/Low/run1 | frames=5020 sec=25.00 avgFps=200.8 onePctLowFps=150.3 p50=4.92ms p95=6.07ms p99=6.50ms min=3.38ms max=6.99ms
[Shanhai][Bench] city/High/run1 | frames=2876 sec=24.99 avgFps=115.1 onePctLowFps=103.2 p50=8.67ms p95=9.27ms p99=9.55ms min=7.44ms max=10.40ms
[Shanhai][Bench] city/Medium/run1 | frames=4103 sec=24.99 avgFps=164.2 onePctLowFps=142.4 p50=6.11ms p95=6.66ms p99=6.86ms min=4.37ms max=7.70ms
[Shanhai][Bench] city/Low/run1 | frames=5101 sec=25.00 avgFps=204.1 onePctLowFps=146.1 p50=4.85ms p95=6.29ms p99=6.70ms min=3.25ms max=7.19ms
[Shanhai][Bench] canal/High/run1 | frames=1979 sec=24.99 avgFps=79.2 onePctLowFps=68.4 p50=12.57ms p95=13.53ms p99=13.84ms min=5.97ms max=26.88ms
[Shanhai][Bench] canal/Medium/run1 | frames=3355 sec=24.99 avgFps=134.2 onePctLowFps=112.8 p50=7.44ms p95=8.28ms p99=8.62ms min=4.42ms max=9.75ms
[Shanhai][Bench] canal/Low/run1 | frames=4165 sec=24.99 avgFps=166.6 onePctLowFps=117.2 p50=5.87ms p95=7.46ms p99=7.87ms min=3.78ms max=24.78ms
```

每任务前都有 `PRESET` 行（3 种，无 `partially applied`；下面是**优化前**基线时的 High 值 2048/4/0.85，优化后 High 为 1024/2/0.70，见 §8.6）：

```text
[Shanhai][Bench] PRESET name=High index=0 sgLevel=2 screenPct=100 csmRes=2048 csmCascades=4 shadowDistScale=0.85 aa=TAA(2)
[Shanhai][Bench] PRESET name=Medium index=1 sgLevel=1 screenPct=80 csmRes=1024 csmCascades=1 shadowDistScale=0.70 aa=TAA(2)
[Shanhai][Bench] PRESET name=Low index=2 sgLevel=0 screenPct=67 csmRes=512 csmCascades=1 shadowDistScale=0.60 aa=TAA(2)
```

### 8.3 逐任务结果与单次判定（vs §5 建议门槛：High 60/30/40；Medium 90/45/25；Low 120/60/17）

| 场景 | 档位 | frames | avgFps | 1% low | p50 ms | p95 ms | p99 ms | min / max ms | 单次判定（参考） |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| highway | High | 977 | **39.1** | **22.7** | 24.16 | 40.33 | **43.81** | 19.63 / 44.55 | **FAIL**（avg<60、1% low<30、p99>40） |
| highway | Medium | 3356 | 134.2 | 108.7 | 7.53 | 8.37 | 8.64 | 5.40 / 23.99 | PASS |
| highway | Low | 5020 | 200.8 | 150.3 | 4.92 | 6.07 | 6.50 | 3.38 / 6.99 | PASS |
| city | High | 2876 | 115.1 | 103.2 | 8.67 | 9.27 | 9.55 | 7.44 / 10.40 | PASS |
| city | Medium | 4103 | 164.2 | 142.4 | 6.11 | 6.66 | 6.86 | 4.37 / 7.70 | PASS |
| city | Low | 5101 | 204.1 | 146.1 | 4.85 | 6.29 | 6.70 | 3.25 / 7.19 | PASS |
| canal | High | 1979 | 79.2 | 68.4 | 12.57 | 13.53 | 13.84 | 5.97 / 26.88 | PASS |
| canal | Medium | 3355 | 134.2 | 112.8 | 7.44 | 8.28 | 8.62 | 4.42 / 9.75 | PASS |
| canal | Low | 4165 | 166.6 | 117.2 | 5.87 | 7.46 | 7.87 | 3.78 / 24.78 | PASS |

> 单次采样、Editor `-game`，正式结论待 2 repeats + 打包版复测；上表只用于定位瓶颈与指导 M4.2。

### 8.4 场景构建耗时（`[Shanhai][Bench] BUILD ... buildMs=`）与自动行驶 sanity

| 场景 | High | Medium | Low | 备注 |
|---|---:|---:|---:|---|
| highway | 40.9 ms | 61.7 ms | 39.8 ms | 首个任务（High）40.9 ms；暖缓存重建 40–62 ms |
| city | 77.2 ms | 52.2 ms | 52.1 ms | 首个任务（High）77.2 ms；暖缓存重建 ≈52 ms |
| canal | **1723.5 ms** | 54.4 ms | 52.2 ms | **首次进入运河 1.72 s**（冷加载运河 GLB/材质，仅进程内第一次）；之后 52–54 ms |

- 冒烟（4 s × 9 任务）同样显示 canal High 首次构建 1735.3 ms、之后 55 ms 量级；highway/city 首任务 74.8/93.2 ms。→ **暖缓存下重建其实很快（≈40–80 ms）；大头是首次冷加载（canal ≈1.7 s；BeginPlay 初始 truck 世界 ≈0.33 s，见 `PERF_AUDIT.md` §2.2）**。`bench` 的 `buildMs` 不含 `ApplyPreset` 与 2.5 s 预热。
- 自动行驶 sanity（每任务结束的 `STATE` 行）：highway `s=540.4→541.7`、`speedMs=22.3`（25 s 约行 519 m，未到 `DropS`）；city `s=401.4→401.7`、`speedMs=14.9`（未到 `DropS=880.7`）；canal `s=131.7→132.5`、`speedMs=4.9`；全部 `state=4 (Playing)`，未停驶/未到终点 → 25 s 采样窗口内确为追尾自动巡航。
- 日志帧号/时间戳：三场景各任务间无 >1 s 停顿；`skippedLongFrames=0`。`max` 最大 44.55 ms（highway High），其余 ≤26.88 ms。

### 8.5 结论与下一步

- **首轮基线（Editor `-game`、1080p、1×25 s、追尾、无后视镜）**：**8/9 组合达到 §5 建议门槛；唯一未达标：highway / High** —— `avgFps=39.1`（门槛 60）、`1% low=22.7`（门槛 30）、`p99=43.81 ms`（上限 40）。其余：High city 115.1 / canal 79.2；Medium 三场景 134.2–164.2（均 ≥90）；Low 三场景 166.6–204.1（均 ≥120）。
- **High 档三场景差异巨大**：highway 39.1 ≪ canal 79.2 < city 115.1。结合 `PERF_AUDIT.md`：highway 的植被 HISM 上限 ≈3.18M tris（松 150×9,811 等）且全部投影；`High` 使用 4 级联/2048 CSM + 100% 屏占比。**「公路篇明显更轻」的旧说法不成立（在 High 档反而最重）**。
- **High → Medium 跃升巨大**：highway 39.1→134.2（×3.4）、canal 79.2→134.2（×1.7）、city 115.1→164.2（×1.4）。说明 High 的阴影（4 级联 2048 / 1024 MaxResolution / DistanceScale 0.85）+ 100% 屏占比 + PostProcess@2 是主要成本；Medium（1 级联 1024 + 80% 屏占比）大幅降低。Medium/Low 已全部过门槛，**High 是 M4.2 的优化重点**。
- **下一步优化优先级**（详见 `PERF_AUDIT.md` §5，按收益/风险）：① 阴影：High 4 级联/CSM 分辨率/距离再平衡 + 关小物体阴影（公路篇草花灌木芦苇 HISM、路面/路肩、车流；实测 A/B）；② 公路篇 HISM 植被瘦身（LOD/减株/真正可用的密度档；`sg.FoliageQuality` 空转）与 HISM 剔除；③ 三桥 HISM/合批（702→≤30）与建筑/船 LOD（对 canal/city 的 High 有帮助）；④ 后视镜仅 FP（另测）；⑤ 其他按审计表。每项改动后按同协议复测。
- **正式化**：M4.2 优化后做 **2 repeats**（或 2×25 s）并优先用**打包版**复测（打包版需重新打包，当前包为 03:53 旧版）；再更新 §8 与 README/ROADMAP 的最终数字。旧日志 ~29 fps（1440×900、默认 Epic、garage、含截图/重建）只作历史参考，与本节口径不可比。

### 8.6 M4.2 第一轮优化后复测（2026-12-21 11:00–11:04，同口径）

> 代码：`06234ea` + M4.2 优化（High 阴影再平衡 + 小植被/路面/路肩/护栏/隔带/龙门架/车流关影 + HISM 地面植被剔除距离 + 默认 High/`-ShanhaiQuality` + bench A/B 过滤）。机器/窗口/口径同 §8.1：Editor `-game`、`VIEWPORT res=1920x1080`、i3-14100F（4C/8T）/16 GB/RTX 3050 Laptop 6 GB、`-ShanhaiBenchRepeats=1` × 25 s、追尾、无后视镜、不截图。日志 `artifacts/ue/bench-baseline-1080p-optimized.log`、CSV `artifacts/ue/bench-baseline-1080p-optimized.csv`（artifacts 不入库）。

**A/B（highway/High，25 s 单场景，同一机器；`-ShanhaiBenchScene=highway -ShanhaiBenchPreset=high`）**

| 配置 | avgFps | 1% low | p50 / p95 / p99 ms | max ms | 判定 |
|---|---:|---:|---|---:|---|
| 优化前基线（`06234ea`；High = 4 级联 / CSM 2048 / 0.85；未关小影） | 39.1 | 22.7 | 24.16 / 40.33 / 43.81 | 44.55 | FAIL |
| A/B-1：关小植被/路面/路肩/护栏/隔带/龙门架/车流阴影 + HISM 地面植被剔除（High 预设不变） | 38.0 | 21.9 | 24.90 / 41.53 / 45.02 | 46.47 | 无显著变化（噪声内） |
| A/B-2：A/B-1 + **High 阴影再平衡（4→2 级联、CSM 2048→1024、DistanceScale 0.85→0.70）** | **91.1** | **80.4** | 11.06 / 12.02 / 12.28 | 12.92 | PASS |
| 优化后完整矩阵中的 highway/High | **90.8** | **79.3** | 10.98 / 12.10 / 12.44 | 12.85 | PASS |

→ **主杠杆是 High 的 CSM 级联数 / CSM 分辨率 / 阴影距离**（4→2 级联、2048→1024、0.85→0.70 使 highway/High ×2.3）；A/B-1 的小物体关影 + 地面植被剔除单独看几乎无变化（38.0 vs 39.1），作为低风险减负保留（最终矩阵中 city/canal High 也提升 ≈20%）。A/B 日志：`artifacts/ue/bench-ab1-highway-high.log`、`bench-ab2-highway-high.log`。

**优化后完整 9 组合（1×25 s）**

| 场景 | 档位 | frames | avgFps | 1% low | p50 ms | p95 ms | p99 ms | min / max ms | 判定（vs §5） |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| highway | High | 2269 | **90.8** | **79.3** | 10.98 | 12.10 | 12.44 | 9.30 / 12.85 | **PASS** |
| highway | Medium | 3476 | 139.1 | 112.1 | 7.24 | 8.03 | 8.29 | 4.78 / 25.07 | PASS |
| highway | Low | 5087 | 203.5 | 152.1 | 4.88 | 5.92 | 6.42 | 3.46 / 7.00 | PASS |
| city | High | 3470 | **138.8** | **122.6** | 7.22 | 7.75 | 8.01 | 5.13 / 9.87 | **PASS** |
| city | Medium | 4110 | 164.4 | 139.9 | 6.08 | 6.68 | 6.97 | 4.41 / 7.68 | PASS |
| city | Low | 5099 | 204.0 | 146.0 | 4.83 | 6.30 | 6.68 | 3.30 / 7.52 | PASS |
| canal | High | 2368 | **94.7** | **84.1** | 10.52 | 11.33 | 11.72 | 8.60 / 12.44 | **PASS** |
| canal | Medium | 3338 | 133.5 | 112.1 | 7.47 | 8.36 | 8.72 | 5.65 / 10.07 | PASS |
| canal | Low | 4126 | 165.1 | 116.5 | 5.95 | 7.53 | 7.99 | 3.85 / 26.10 | PASS |

**优化前后对比（avgFps / 1% low / p99 ms）**

| 场景 | High 前 → 后 | Medium 前 → 后 | Low 前 → 后 |
|---|---|---|---|
| highway | 39.1 / 22.7 / 43.81 → **90.8 / 79.3 / 12.44** | 134.2 / 108.7 / 8.64 → 139.1 / 112.1 / 8.29 | 200.8 / 150.3 / 6.50 → 203.5 / 152.1 / 6.42 |
| city | 115.1 / 103.2 / 9.55 → **138.8 / 122.6 / 8.01** | 164.2 / 142.4 / 6.86 → 164.4 / 139.9 / 6.97 | 204.1 / 146.1 / 6.70 → 204.0 / 146.0 / 6.68 |
| canal | 79.2 / 68.4 / 13.84 → **94.7 / 84.1 / 11.72** | 134.2 / 112.8 / 8.62 → 133.5 / 112.1 / 8.72 | 166.6 / 117.2 / 7.87 → 165.1 / 116.5 / 7.99 |

- **结论：9/9 组合达 §5 建议门槛**（High highway 90.8≥60、79.3≥30、12.44≤40 ms）；city/canal High 提升 ≈20%；Medium/Low 与优化前持平（噪声内，无劣化）。所有任务 `skippedLongFrames=0`、无 >1 s 长帧、无 Fatal/Assertion；`STATE` 与优化前一致（highway s≈540.6、city s≈401.4、canal s≈131.7；均 `state=4 Playing`）。
- 构建耗时：highway 50.3 / 44.6 / 41.4 ms；city 79.1 / 52.1 / 53.6 ms；canal **1806.0（首次冷加载）** / 57.2 / 60.8 ms（与优化前同量级；canal 冷加载 ≈1.8 s 仍为遗留）。
- 默认档：`BeginPlay` 现默认 `Bench.ApplyPreset(World, 0)`（High），`-ShanhaiQuality=low|medium|high` 可覆盖；`city` 回归日志启动 `PRESET name=High ... csmRes=1024 csmCascades=2 shadowDistScale=0.70` 确认生效。
- 回归：`city` 11 张、`shots` 16 张，0 Fatal/Assertion，进程正常退出（日志 `artifacts/ue/regress-city.log`、`regress-shots.log`）；抽查 `ue-ct-01-chase.png`（城市黄昏）、`ue-03-truck-chase.png`（公路林带）、`ue-10-canal-chase.png`（运河追尾）：树影/车影/桥影仍在，画面无明显劣化。截图已重拍到 `artifacts/ue/`（1440×900、默认 High），旧版备份在 `artifacts/ue/pre-m42/`；`docs/screenshots/` 仍是优化前截图（待统一重拍/重打包时更新）。
- 遗留：正式 2 repeats + 打包版复测；三桥 HISM/合批与建筑/船 LOD、后视镜降频/降分辨率、TAA→TSR、HISM 密度/LOD、canal 冷加载 1.8 s 等（见 `PERF_AUDIT.md` §0.2/§5）。

### 8.7 去运河化后的 6 组合复测（2026-12-21 13:30–13:33，同口径 1×25 s）

> **口径**：Editor `-game`（Development）、`-windowed -ResX=1920 -ResY=1080`（日志 `VIEWPORT res=1920x1080`）、`-ShanhaiScript=bench -ShanhaiBenchRepeats=1`（**1 次** 25 s 采样）、**highway / city × High/Medium/Low = 6 组合**（canal 已移出基准）、追尾、固定天气 0、不含第一人称后视镜、不截图；总耗时 **193.1 s**（含启动/6 次重建/6×2.5 s 预热）。原始日志 `artifacts/ue/decanal-bench.log`；CSV `artifacts/ue/bench-6combo-1080p.csv`（`Saved/ShanhaiBench/ShanhaiBench.csv` 为追加式，含旧 9 行历史 + 新 6 行，已摘出新 6 行）。当前源码 = `ca6cc22` + 本轮去运河脚本改动（`b411b24` 的字体改动只影响 Slate 文本，不参与 3D 帧时）。

| 场景 | 档位 | frames | avgFps | 1% low | p50 ms | p95 ms | p99 ms | min / max ms | 判定（vs §5） |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| highway | High | 2282 | **91.3** | **79.8** | 10.95 | 12.01 | 12.39 | 8.91 / 12.81 | **PASS** |
| highway | Medium | 3451 | 138.1 | 110.5 | 7.31 | 8.13 | 8.40 | 4.41 / 26.96 | PASS |
| highway | Low | 5054 | 202.2 | 149.7 | 4.92 | 5.96 | 6.55 | 3.45 / 7.07 | PASS |
| city | High | 3460 | **138.4** | **119.5** | 7.23 | 7.83 | 8.14 | 5.13 / 9.68 | **PASS** |
| city | Medium | 4002 | 160.1 | 128.1 | 6.24 | 7.04 | 7.45 | 3.84 / 9.77 | PASS |
| city | Low | 5034 | 201.4 | 143.2 | 4.90 | 6.39 | 6.81 | 3.30 / 7.84 | PASS |

- **6/6 组合达 §5 建议门槛**（High 60/30/40；Medium 90/45/25；Low 120/60/17）：High highway **91.3 / 79.8 / 12.39 ms**（门槛 60/30/40）、city **138.4 / 119.5 / 8.14 ms**；Medium 138.1–160.1、Low 201.4–202.2。与 11:00 的 9 组合历史值（highway High 90.8 / city 138.8）同量级（±1–3%，正常波动）。`skippedLongFrames=0`、无 >1 s 长帧、0 Fatal/Assertion/Ensure；`STATE`：highway `s≈540.2–541.1`、`speedMs=22.3`，city `s≈401.4–401.8`、`speedMs=14.9`，均 `mode=0 (Truck)`、`state=4 (Playing)`。
- **构建耗时（`BUILD buildMs`）**：highway 47.2 / 44.5 / 43.6 ms；city 68.8 / 52.2 / 51.5 ms（暖缓存，与历史一致）。
- **canal 行**：原 §8.6 的 canal 3 行（High 94.7 / Medium 133.5 / Low 165.1）保留为历史记录，标「保留场景 · 暂停迭代 · 不纳入验收」；`docs/PERF_AUDIT.md` 的 canal 负载/优化建议同步降级为「保留支线，暂不投入」。
- 仍待：正式 2 repeats 均值 + 打包版 `bench` 复测（本轮只跑 1×25 s；打包 exe 未重打）。

---

## 9. 已知偏差与限制

1. **Editor `-game` ≠ 打包 exe**：editor 有额外开销/日志，数值一般偏低；正式门槛只用打包版；两种都记录（注明）。
2. **窗口模式 + 桌面合成**：固定 `-windowed 1920×1080`；独占全屏可能略高，但不可与其他数据混用。不要改变桌面缩放/多显示器。
3. **墙钟帧时的局限**：`FPlatformTime::Seconds()` 在 Tick 末尾采样，包含帧内全部 CPU/GPU 提交与 vsync（已关）/限帧（已关）；不区分 GPU bound vs CPU bound，也不含 GPU timestamp。解释瓶颈需配合 `stat unit` / `stat RHI` / `stat gpu`（可选）。
4. **1% low 的样本量**：25 s × 60 fps ≈ 1,500 帧，最差 1% ≈ 15 帧，够用但不适合细粒度尾部分析；p99 用最近秩，样本量变化会让不同帧率档的 p99 分位略不等宽——比较时看整体（avg / 1% low / p99 / max 一起）。
5. **首帧忽略 / 预热**：`Begin()` 后第一帧不计；采样前 2.5 s 预热（含编译等待）。若把 `BenchSampleSeconds` 设得很短（如 5 s），样本量小、p99/1% low 波动大，只适合冒烟。
6. **长帧/外部挂起**：>1 s 保留并告警（会显著拉低 1% low / 拉高 p99）；>5 s 丢弃并计数。正式数据要求 `skippedLongFrames == 0` 且无长帧告警；若窗口失焦/后台/最小化/系统更新，重跑。
7. **自动行驶的确定性**：控制律按帧计算，帧时不同会让加减速略有差异；预计 25 s 内位置差很小，但城市路段/车流交互未验证。重复 2 次并检查 `run1`/`run2` 差 <10%。
8. **不含后视镜**：默认追尾视角不触发 `UpdateTruckMirrors` 的 2×SceneCapture；第一人称成本需单独 `highway-fp` 场景（§3.3）。
9. **不含过场/加载**：场景构建、`EnterMenu`→`Start*` 的卡顿不进入采样，只在 `BUILD buildMs` 与日志时间线中体现；若要验收加载/切换体验，另看 `BUILD` 与用户体感。
10. **不含截图回读**：bench 分支不调用 `TakeShot`；截图开启时（`shots` 等）的帧时会明显更差，不要拿截图脚本的日志帧号估算当正式 FPS。
11. **RHI/驱动/GPU 时钟**：Windows + DX12（`DefaultGraphicsRHI_DX12`，SM6）；不同驱动版本可能差 5–15%；记录驱动号，不在不同驱动间比较。
12. **城市（M2.3）**：本轮 `-ShanhaiScript=bench` 的 city 任务依赖 city-builder 合并；在合并前只能跑 highway + canal（临时把场景数改成 2 或等待合并）。合并后审计/结果需补 city 的负载数字。
13. **首轮编译与日志**：2026-12-21 已完成首次构建（`ShanhaiEditor Win64 Development`，UBA 10 个 action，0 错误）与 1080p 冒烟/基线实跑（见 §8）。Editor `-game` 日志会反复出现既有 `LogMaterial: Warning ... missing usage flag Nanite!`（每场景重建重复，打包旧日志亦有 176 条；Nanite 已关，不影响本口径）与 "material instance will recompile every editor launch" 提示；正式验收请用重新打包后的 exe 复测。
14. **门槛待校准**：§5 是提议值；参考机首轮数据后由 lead 决定是否调整并记录，不要在测试中途改门槛。

---

## 10. 参考与核对来源

- `unreal/Source/Shanhai/ShanhaiBench.h/.cpp`（本工具）。
- UE 5.9 本机安装：`Engine/Config/BaseScalability.ini`（`[ResolutionQuality]`、`[ShadowQuality@0..3]`、`[PostProcessQuality@0..3]` 等）；`Engine/Source/Runtime/Engine/Private/Scalability.cpp`（`sg.*` cvar 注册、`SetGroupQualityLevel`、默认级别 3）；`Engine/Source/Runtime/Engine/Private/SceneView.cpp`（`r.AntiAliasingMethod` 帮助文本：2 = TAA、4 = TSR）；`Engine/Source/Runtime/Engine/Private/GameUserSettings.cpp` & `Scalability.h`（默认 Epic）。
- `docs/PERF_AUDIT.md`：负载/预算、优化建议、现有日志与缺口。
- 项目约定与验收：`docs/ROADMAP_V2.md` §1/§4 M4/§5/§7；`README.md`「渲染与性能取舍」「已知问题」；`unreal/Config/DefaultEngine.ini`。
- 现有自动脚本：`unreal/Source/Shanhai/ShanhaiAuto.cpp`（`UpdateAuto` 的 `AutoStep`/`AutoWait`/`bShadersReady` 结构）；`ShanhaiGameMode.cpp` `BeginPlay`/`Tick`/`TakeShot`；`ShanhaiTruck.cpp` 后视镜/车流/植被。
