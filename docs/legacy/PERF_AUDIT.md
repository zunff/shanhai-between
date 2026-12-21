# 山海之间 · 静态性能审计（M4.1 / M4.2 输入）

> 审计方式：**只读源码 + 资产 REPORT + 本机运行日志**。静态核算的代码基线是 `main @ feda1c3`（代码内容与 `2448b6d` 相同，M2.3 城市尚未合并，故 §4 的静态计数不含城市）；**2026-12-21 10:37 起 M2.3 已合并（`391f5e2`）并完成 `-ShanhaiScript=bench` 首轮 1080p 实测**，结果回填在 §0.1 与 §4.10（城市只回填实测与建城日志数字，未逐项静态核算）。行号以 feda1c3 基线为准，函数名/锚点文本才是稳定定位。
> 配套：`docs/PERF_BENCH.md`（基准协议与 `FShanhaiBench` 工具）、`unreal/Source/Shanhai/ShanhaiBench.h/.cpp`。
> 结论性判断均给出源码/资产/日志依据；**估算值均标注「上限/约/待实测」**，正式数字以 `-ShanhaiScript=bench` 实跑为准。

---

## 0. 结论摘要（TL;DR）

1. **当前运行没有显式画质档**：`DefaultEngine.ini` 只关了 Lumen/VSM/Nanite/射线追踪，没有 `sg.*`/`GameUserSettings` 覆盖；打包版日志显示引擎按默认 **Epic（`[*Quality@3]`）** 加载：`r.Shadow.CSM.MaxCascades=10`、`r.Shadow.MaxCSMResolution=2048`、`r.Shadow.MaxResolution=2048`、`r.Shadow.DistanceScale=1.0`、`r.Shadow.CSM.TransitionScale=1.0`、`r.Bloom.ScreenPercentage=50` 等。`FShanhaiBench::ApplyPreset` 的 High 刻意对齐引擎 **High（level 2）**：4 级联 / CSM 2048 / MaxResolution 1024 / 距离缩放 0.85 —— 所以 **High 比现在的隐式默认更轻**，旧日志数据不能直接当 High 基线。
2. **`README.md` 的「TSR（`r.AntiAliasingMethod=2`）」与 UE 5.9 定义不符**：UE 5.9 `SceneView.cpp` 里 `r.AntiAliasingMethod` 为 `0 off / 1 FXAA / 2 TAA / 3 MSAA / 4 TSR / 5 SMAA`，引擎默认 4；项目 ini 写 2 → **实际启用的是 TAA**（打包日志 `Set CVar [[r.AntiAliasingMethod:2]]` 也确认）。因此 `[AntiAliasingQuality@3]` 写入的 `r.TSR.*`（如 `r.TSR.History.ScreenPercentage=200`）当前并未生效。M4.2 若要 TSR（对 80%/67% 上采样更有利），需把 ini 改成 4 并同步 `ShanhaiBench.cpp` 的 pin，重新实拍/基准；README 这句应修正。
3. **运河镇区是明确的「大量小组件 + 大量三角形」重场景**：三桥 **702 个静态网格组件 / ≈180k tris**（Tongji 226/38.8k、Yanyu 198/74.1k、Hongqiao 278/67.0k）；20 栋建筑 **100 组件 / ≈1.405M tris**（按最新资产表加权）；枫桥号 **154 组件 / ≈558k tris**（外 315k + 内 242k，任一时刻只显一组）；HISM 植被目标株数上限 **≈1.09M tris**；合计 ≈3.0M tris、≈1,000 静态组件（与 README 的 2.9M/1000 量级一致）。
4. **「公路篇明显更轻」被实测否定**：按源码 `ScatterTruckTrees()` 的株数 × 资产 REPORT 面数，公路/高速场景的植被 HISM 上限 **≈3.18M tris**（松 150×9,811 = 1.47M、香樟 105×7,225 = 0.76M、杉 70×6,186 = 0.43M……），加车 0.13M、物流园 0.035M 等 → 追尾视角 ≈3.4M tris 量级；且 `ScatterTruckTrees()` 对**所有** HISM（含 850 草丛、200 野花、90 灌木、30 芦苇）都 `SetCastShadow(true)`。**首轮 bench 实测（优化前）：High 档 highway 39.1 fps，远低于 canal 79.2 与 city 115.1**（见 §0.1）——公路/高速在 High 档反而最重；旧 README「公路篇明显更轻」已改写。**M4.2 优化后（§0.2）9/9 达标**：highway High 90.8、city 138.8、canal 94.7。
5. **现有日志旁证（非正式基准）**：打包 Development 版 `-ShanhaiScript=garage`、1440×900、**默认 Epic 档** 的旧日志（`artifacts/package/Windows/Shanhai/Saved/Logs/Shanhai.log`，本机、不入库）按帧号/时间戳可解析出 26 个稳定区间：**1,333 帧 / 45.37 s ≈ 29.4 fps，区间 21.8–38.7 fps**（含截图回读与多次场景重建开销，只作旁证）。**2026-12-21 已用 `-ShanhaiScript=bench` 实测（Editor `-game`、1080p、1×25 s）：High 档 highway 39.1 / city 115.1 / canal 79.2 fps；Medium 134.2–164.2；Low 166.6–204.1**，见 §0.1。
6. **最高优先的优化方向**（按收益/风险排序，详见 §5）：① 显式三档预设（已由 `FShanhaiBench` 实现，剩余是默认接入与设置 UI）；② 关闭小物体/无效阴影（公路篇草花灌木芦苇、路面/路肩、车流；评估地形/隔带）；③ 三桥 HISM/合批（702→约 30 或 3–12 个 draw 对象）；④ 植被 HISM：实测后 LOD/减量/真正可用的密度档（`sg.FoliageQuality` 在 UE 5.9 是空组，无效）；⑤ 建筑/船 LOD + 距离剔除 + 按 archetype 实例化；⑥ 第一人称后视镜降频/降分辨率/减 ShowFlags（**默认追尾 bench 不含此项成本**）；⑦ SkyLight 实时捕获改静态 + `RecaptureSky`；⑧ 阴影距离/级联进一步按档；⑨ 场景构建缓存、避免重复重建（切换卡顿，粗估约 0.2–0.4 s/次，待 `BUILD buildMs`）；⑩ 车流（**并非每帧重建网格**，只更新 Transform）；⑪ `RefreshUi`/Slate 每帧字符串与重绘；⑫ TAA→TSR 评估与 README 修正。
7. **基准缺口**：当前没有任何 FPS/帧时统计、没有 p50/p95/p99/1% low、没有场景构建计时、没有画质档位；`[Shanhai]` 日志全是事件/截图/结算。`FShanhaiBench` + `docs/PERF_BENCH.md` 补齐后，**先量再改**：合并城市 → 接 `bench` → 跑基线（含 `stat RHI`/`stat unit` 辅助）→ 按 §5 优化 → 同协议复测。

### 0.1 首轮实测回填（2026-12-21，Editor `-game`，1920×1080，1×25 s，追尾，无后视镜）

`FShanhaiBench` + `-ShanhaiScript=bench` 已接入并实跑；机器 i3-14100F（4C/8T）+ RTX 3050 Laptop 6GB + 16 GB；日志 `artifacts/ue/bench-baseline-1080p.log`；原始行与逐任务表见 `docs/PERF_BENCH.md` §8。**8/9 组合达 §5 建议门槛，唯一未达标：highway/High**。

| 场景 | High avg / 1% low / p99 | Medium avg / 1% low / p99 | Low avg / 1% low / p99 |
|---|---|---|---|
| highway | **39.1 / 22.7 / 43.81 ms（FAIL）** | 134.2 / 108.7 / 8.64 ms | 200.8 / 150.3 / 6.50 ms |
| city | 115.1 / 103.2 / 9.55 ms | 164.2 / 142.4 / 6.86 ms | 204.1 / 146.1 / 6.70 ms |
| canal | 79.2 / 68.4 / 13.84 ms | 134.2 / 112.8 / 8.62 ms | 166.6 / 117.2 / 7.87 ms |

- **High→Medium 跃升**：highway 39.1→134.2（×3.4）、canal 79.2→134.2（×1.7）、city 115.1→164.2（×1.4）→ High 的 **4 CSM 级联 / CSM 2048 / MaxResolution 1024 / 0.85 距离 + 100% 屏占比 + PostProcess@2** 是主要成本；Medium（1 级联/1024 + 80% 屏占比）已足够过门槛。High 的阴影是 M4.2 第一优先级。
- **highway/High 是唯一 FAIL**（avg 39.1 < 60；1% low 22.7 < 30；p99 43.81 > 40 ms）→ 与 §4.3 估算一致：公路篇 HISM 植被上限 3.18M tris、全部投影、无 LOD/剔除；结合「High 4 级联」放大。**建议优先做：关小植被/路面/车流阴影 + HISM 瘦身/LOD/剔除 + High 阴影再平衡**；三桥合批对 canal 的 High（79.2，虽过门槛但余量小）同样重要。
- **构建耗时**（`BUILD buildMs`）：canal 首次冷加载 **1723.5 ms**（之后 54.4/52.2 ms）、highway 40.9/61.7/39.8 ms、city 77.2/52.2/52.1 ms → 暖缓存重建其实很快；**冷加载**（canal 首次进入、BeginPlay 初始 truck 世界 ≈0.33 s）才是加载体验的大头。
- **验证口径限制**：Editor `-game`、1 次 25 s（非正式 2 次均值）、非打包版（打包 exe 仍为 03:53 旧版）；正式复测待 M4.2 后。日志有既有 `LogMaterial missing usage flag Nanite` 告警（打包旧日志亦有 176 条；Nanite 已关），无 Fatal/Assertion、`skippedLongFrames=0`。

### 0.2 M4.2 第一轮优化后回填（2026-12-21 11:00–11:04，同口径 1×25 s）

已实施（`06234ea` 之后）：
1. **High 阴影再平衡**：`ShanhaiBench.cpp` 预设表 High 由 `[ShadowQuality@2]` 的 4 CSM 级联 / CSM 2048 / DistanceScale 0.85 改为 **2 级联 / CSM 1024 / 0.70**（屏占比仍 100%，`sg.ShadowQuality` 仍为 2；Medium/Low 不变）。
2. **小物体/无效阴影关闭**（`ShanhaiTruck.cpp`）：`ScatterTruckTrees` 仅高树（松/杉/樟/枫/银杏）投影，草 850/花 200/灌木 90/芦苇 30/石 34 不投影；`TruckRoad`/`TruckShoulders`/`TruckGuardrail`/`HighwayMedian`/`HighwayFurniture` 设 `bNoShadow`；`TrafficCar` 不投影（`TruckTerrain` 仍保留山体阴影）。
3. **HISM 地面植被剔除**：草/花/芦苇/灌木 `SetCullDistances(3500, 7500)`、岩石 `(7000, 12000)`；高树不剔除（保留林带天际线）。
4. **默认 High + 覆盖**：`BeginPlay` 在 `InitEnvironmentActors()` 后 `Bench.ApplyPreset(World, QualityPreset)`（默认 0=High；`-ShanhaiQuality=low|medium|high` 覆盖）；不再回落到引擎隐式 Epic@3。
5. 工具：`-ShanhaiBenchScene/-ShanhaiBenchPreset` 单任务 A/B 过滤（`ShanhaiAuto.cpp`）。

**A/B（highway/High，25 s 单场景）**：优化前 39.1 / 22.7 / 43.81 ms → A/B-1（只关小影+剔除，High 预设不变）38.0 / 21.9 / 45.02（**无显著变化**）→ A/B-2（+ High 阴影再平衡）**91.1 / 80.4 / 12.28 ms**。→ **主杠杆是 High 的 CSM 级联/分辨率/距离**（×2.3）；小影关闭+剔除保留为低风险减负。

**优化后 9 组合（1×25 s，Editor `-game`，1920×1080）**：全部 **9/9 达 §5 建议门槛**——highway High **90.8 / 79.3 / 12.44 ms**、Medium 139.1、Low 203.5；city High **138.8 / 122.6 / 8.01**（+20.6%）、Medium 164.4、Low 204.0；canal High **94.7 / 84.1 / 11.72**（+19.6%）、Medium 133.5、Low 165.1。Medium/Low 与优化前持平（噪声内）。原始行/表见 `PERF_BENCH.md` §8.6。

**回归**：`city` 11 张、`shots` 16 张，0 Fatal/Assertion；抽查城市/公路/运河追尾截图，树影/桥影/车影仍在、无明显劣化（截图重拍到 `artifacts/ue/`，旧版备份 `artifacts/ue/pre-m42/`；`docs/screenshots/` 仍为优化前）。

**仍未做 / 遗留**：① 三桥 HISM/合批（702 组件）与建筑/船 LOD/实例化——canal High 已 94.7（+19.6%）但仍是次高负载，下一轮优先；② 后视镜降频/降分辨率（仅 FP，默认 bench 不含；需 `highway-fp` 另测）；③ TAA→TSR 评估；④ HISM 密度档/LOD（`sg.FoliageQuality` 空转）与高树剔除；⑤ `TruckTerrain` 阴影是否可关的 A/B；⑥ canal 冷加载 1.72–1.81 s、场景重建缓存；⑦ 正式 2 repeats + 打包版复测（当前仍 Editor `-game`、1×25 s、打包 exe 为 03:53 旧版）。

---

### 0.3 去运河化后的 6 组合复测（2026-12-21 13:30–13:33，同口径 1×25 s）

- **产品口径变更（用户 2026-12-21）**：运河/船篇暂停迭代（保留支线），自动验收与性能基准改为卡车内容（山路/高速/海岸/城市）；`-ShanhaiScript=bench` 矩阵 = **highway / city × 3 档 = 6 组合**，`-ShanhaiBenchScene=canal` 已移除（不再匹配任务）。canal 的负载数据（§0.1/§0.2/§4.1 等）仍具静态参考价值，但**不纳入本轮验收**；相关优化（三桥合批、船/建筑 LOD、canal 冷加载）标「保留支线，暂不投入」。
- **复测结果：6/6 达 §5 建议门槛**——High highway **91.3 / 79.8 / 12.39 ms**、city **138.4 / 119.5 / 8.14 ms**（门槛 60/30/40）；Medium 138.1–160.1（门槛 90）、Low 201.4–202.2（门槛 120）；`skippedLongFrames=0`、0 Fatal/Assertion/Ensure。与 11:00 的 9 组合历史值同量级（highway High 90.8 / city High 138.8）。构建：highway 47.2/44.5/43.6 ms、city 68.8/52.2/51.5 ms；`STATE` 全部 `mode=0 Truck`、`state=4 Playing`。原始日志 `artifacts/ue/decanal-bench.log`、CSV `artifacts/ue/bench-6combo-1080p.csv`；完整表见 `PERF_BENCH.md` §8.7。
- **当前验收口径**：山路（`shots` 8 张 + `highway`/`coast`/`garage`/`cargo`/`city`/`weather`/`cockpit` 均卡车）+ 高速 + 海岸 + 城市；原 canal 行不参与任何「达标/不达标」统计。**仍待**：正式 2 repeats 均值 + 打包版 bench；后视镜/TSR/HISM 密度等 §5 遗留项按卡车场景优先级保留（canal 专属项降级）。

## 1. 数据来源与可信度

| 来源 | 用途 | 可信度 |
|---|---|---|
| `unreal/Source/Shanhai/*`（`ShanhaiGameMode.cpp`、`ShanhaiTruck.cpp`、`ShanhaiCanal.cpp`、`ShanhaiAuto.cpp`、`ShanhaiMesh.*`、`ShanhaiAssets.*`） | 场景构建、组件数、每帧逻辑、光照/阴影/后处理、后视镜、车流、自动脚本 | 高（静态源码） |
| `unreal/Source/Shanhai/ShanhaiAssets.generated.inl` | 每个 GLB 组拆成多少 StaticMesh 路径（= `AddGroupTo` 组件数） | 高（自动生成注册表；本审计用脚本统计：桥 226/198/278、建筑每组 5、船 71/83、车 24/23/36、物流园 79/47 等） |
| `tools/blender/*/REPORT.md`、`public/models/*/MANIFEST.md` | 各资产三角面（三桥 38.8k/74.1k/67.0k；建筑 49.6k–107.4k；船 315,407/242,478；车 69,342/63,744/215,796；物流园 20,268/14,618；植被品种面数） | 高（导出 GLB 实测） |
| `README.md`（渲染与性能取舍、已知问题）、`docs/ROADMAP_V2.md` §1/§4/§7 | 历史基线、目标、已知限制 | 中（部分表述已过时，本文指出） |
| 本机 UE 5.9 引擎安装：`Engine/Config/BaseScalability.ini`、`Scalability.cpp`、`SceneView.cpp`、`UnrealEngine.cpp`、`GameUserSettings.cpp`、`Scalability.h` | 默认档位、`sg.*`/`r.*` 语义、`r.AntiAliasingMethod` 枚举、`Exec` 返回语义 | 高（引擎源码/配置） |
| 既有运行日志 `artifacts/package/Windows/Shanhai/Saved/Logs/Shanhai.log`（19:53 的 `garage` 跑，不入库） | 隐含 Epic 档位确认、BeginPlay 构建耗时量级、FPS 旁证 | 中（非正式；含截图回读、后台波动；只作旁证） |
| 本轮未构建、未运行 UE | 所有「改后」收益均为预估 | — |

**方法说明**：
- 「组件数」= `AddGroupTo` / `MakeMeshComp` / `AddPivotRig` / `MakeProc` / `MakeHism` 生成的 `StageComps` 中会产生绘制或场景代理的网格组件；不含纯 `MakeGroup`/`MakePivot` 的 SceneComponent（它们不 draw，但仍有 Transform 开销）。HISM 每个实例不单列组件。
- 「三角面」= 资产 REPORT 的 GLB 导出实测，乘源码里的实例数。植被株数是**源码循环的 Count 上限**（拒绝采样可能少放）；因此植被总数与总 tri 为**上限估计**，必须 `stat RHI`/bench 实测校准。
- 「阴影」默认：`MakeMeshComp`/`AddGroupTo` 的 `bShadow` 默认 `true`；`MakeProc` 里 `C->SetCastShadow(true)`（除非调用点后置 `SetCastShadow(false)` 或 `FShanhaiMeshBuf::bNoShadow = true`）；`MakeHism` 的 `bShadow` 默认 `true`。所有 GLB 静态组件走 `AddGroupTo(..., true)` 或 `MakeMeshComp(..., true)` → **默认全投影**。

---

## 2. 现状：已有的日志/计时，以及缺口

### 2.1 已有的（可直接复用）

| 现有机制 | 位置 | 说明 |
|---|---|---|
| 逐帧墙钟 `RealTime = FPlatformTime::Seconds()` | `ShanhaiGameMode.cpp` `Tick()`（基线 120）、`BeginPlay()`（70） | 只用于 Toast 过期/淡出（`double`）；**没有累计帧时**。 |
| `PlayTime += Dt` / `ShipTime += Dt` | `Tick()` 125、`UpdateCanalVisuals` 1028 | `Dt = FMath::Clamp(DeltaSeconds, 0, 0.05)`，是**钳制后的模拟时间**，不能当帧时；`Ui.Seconds` 也来自它。 |
| 自动脚本的着色器门 | `ShanhaiAuto.cpp` `UpdateAuto()` 16–34、36、66–75 | 初始 `bShadersReady`：等 `GShaderCompilingManager->IsCompiling()` 结束再稳定 3 s（`AutoStableT`），然后 `AutoWait=4.5`；之后每帧若仍在编译则 `AutoWait = max(AutoWait, 0.5)` 并 `return`。bench 分支可直接复用。 |
| `AutoStep` / `AutoWait` / `bAutoDrive` / 车道保持 | `ShanhaiAuto.cpp` 38–64、71–75、各脚本分支；`ShanhaiGameMode.h` 401–421 | `UpdateAuto` 的通用前导（车道保持、编译门、`AutoWait` 倒计时）与新分支解耦；基准分支只需按阶段置 `AutoStep`/`AutoWait`。 |
| `[Shanhai]` 日志 | `BeginPlay done. Script=...`、`Autopilot ready (%s)`、`Shot -> path`、`Career settle: ...`、`Weather -> N`、`Purchase ...`、`Company ...` 等 | 全部是事件/结算/截图；**无 FPS、无帧时、无构建耗时**。`Career loaded ...` 可作启动时间线锚点（见 §2.2）。 |
| 日志时间戳 + 帧号 `[   N]` | UE 默认日志格式；打包版 `Saved/Logs/Shanhai.log`；`run-ue.ps1` 用 `-abslog=artifacts\ue\run.log` | 帧号是 `mod 1000` 的引擎日志帧号（非 bench 的 `frames`）；可用相邻带帧号日志行的 Δ帧/Δ时间做**事后粗估**（§2.2），但不能替代正式采样。 |
| 启动参数/资源 | `run-ue.ps1`、`package.ps1`、`ShanhaiGameMode.cpp` `OutDir`/`TakeShot` | `-ResX/-ResY/-windowed/-abslog/-log` 已支持；`-ShanhaiScript=bench` 尚未解析（按 `PERF_BENCH.md` §7 接入）。 |
| 资产计数来源 | `ShanhaiAssets.generated.inl`、Blender REPORT/MANIFEST | 组件数/三角面可静态核算（本文 §4）。 |

### 2.2 既有日志的旁证（**非正式基准，仅说明方向**）

来源：`artifacts/package/Windows/Shanhai/Saved/Logs/Shanhai.log`（19:53 的打包版跑，`Command Line: -windowed -ResX=1440 -ResY=900 -nosplash -ShanhaiScript=garage -DisableAllScreenMessages`；`artifacts/` 不入库，数字随重跑会变）。

- **默认档位确认**：`LogConfig: Applying CVar settings from Section [ShadowQuality@3]` → `r.Shadow.CSM.MaxCascades:10`、`r.Shadow.MaxCSMResolution:2048`、`r.Shadow.MaxResolution:2048`、`r.Shadow.CSM.TransitionScale:1.0`；`[AntiAliasingQuality@3]` → `r.TSR.History.ScreenPercentage:200`；`r.AntiAliasingMethod:2`；`[PostProcessQuality@3]` → `r.Bloom.ScreenPercentage:50.000`。**没有** `Saved/Config` 或 `DefaultGameUserSettings.ini` 覆盖，因此这是引擎 `FQualityLevels::SetDefaults()` 的 Epic（3）档。
- **FPS 粗估**：取日志中相邻两行带帧号的记录（帧号 `mod 1000`，跨 1000 回绕时 +1000），Δ帧 / Δ时间：共 28 个区间；剔除 2 个启动瞬态（333/500 fps，各只有 1–3 帧）后剩 **26 个稳定区间、1,333 帧 / 45.37 s ≈ 29.4 fps**，区间范围 **21.8–38.7 fps**（20–25: 5 个；25–30: 12 个；30–35: 4 个；35–40: 5 个）。该跑是 1440×900、默认 Epic、`garage` 脚本，且**包含多次 `TakeShot` 截图回读与场景重建**，不是干净的 FPS 采样；仅说明「当前余量明显不足，需要 M4.2 + 显式档位」。
- **构建耗时量级**：`Career loaded` 19:53:30.934 → `BeginPlay done` 19:53:31.264，**约 330 ms**；这段时间含 `InitEnvironmentActors`、Stage/Overlay/音频初始化、`EnterMenu(Truck)` → 首次 `BuildTruckWorld()`（山路地形/道路/HISM/物流园/车流/后视镜 RT 等）。可推断打包版暖缓存下单次 `BuildTruckWorld` 约 **0.2–0.3 s 量级**（运河/城市更重；精确值待 bench 的 `BUILD ... buildMs`）。另：`Autopilot ready` → 第一张截图比脚本理论等待多约 0.2 s，量级一致。
- **构建次数**：`garage` 脚本 45 s 内至少 5 次全量重建（`EnterGarage` → `EnterMenu(Truck)`；`StartContract(hw_express)` → `StartHighway`→`ClearStage+BuildTruckWorld`；`FinishRun` 后 `EnterGarage` 又建；第二单 `StartContract` 又建；`ReturnToMenu`/`EnterGarage` 再建）——见 §4.8。
- **说明**：这些数字与正式 `FShanhaiBench` 口径不可混用（不同分辨率、默认 Epic 非 High、脚本含截图/多次重建、窗口可能非前台）。正式结果只认 `[Shanhai][Bench]` + §8 记录。

### 2.3 缺口清单（本轮工具/文档补齐或待集成）

| 缺口 | 状态 |
|---|---|
| 帧时采样、avg/1% low/p50/p95/p99/min/max、样本时长、帧数 | ✅ `FShanhaiBench`（`ShanhaiBench.h/.cpp`）；✅ 已接入 `-ShanhaiScript=bench` 并首轮实跑（§0.1） |
| 三档画质预设（真实 UE 5.9 `sg.*`/`r.*`）与恢复 | ✅ `ApplyPreset` / `RestoreDefaults` |
| `[Shanhai][Bench]` 可 grep 日志行 + CSV | ✅ `LogSummary` / `WriteReport` |
| 场景构建耗时（`BUILD buildMs`） | ⏳ 集成 hook 中由 `ShanhaiAuto.cpp` bench 分支计时输出（`PERF_BENCH.md` §7.4） |
| `-ShanhaiScript=bench` 自动剧本 | ✅ 已接入（GameMode.h/.cpp + Auto.cpp bench 状态机）；首轮 3 场景×3 档×1×25 s 已跑（§0.1）；正式 2 次 + 打包版待 M4.2 后 |
| 显式画质档在**实际游戏**中生效（设置 UI / 启动默认） | ❌ 尚未：目前只有 bench 工具里调用；M3.3/M4.2 需要接到 `DefaultEngine.ini`/`GameUserSettings`/设置菜单 |
| GPU 帧时/CPU 线程分解、draw calls、tris、显存 | ❌ bench 不采集；建议实跑时附 `stat unit` / `stat RHI` / `stat gpu`（或 `UnrealInsights`/`stat scenerendering`）；未来可加 `stat` 日志或 `csvprof` |
| 场景/资产统计自动报表 | ❌ 本文是静态估算；可加脚本读取 `stat RHI` 产出基线表（后续） |
| 硬件规格/驱动记录 | ⏳ `PERF_BENCH.md` §3.1 模板，实跑时填 |
| 旧 `README` 的 TSR 表述、公路更轻表述 | ❌ 需 M4 更新（本文 §0/§4.7 已给依据） |

---

## 3. 本机 UE 5.9 的关键事实（影响档位与优化判断）

1. **默认档 = Epic（3）**：`FQualityLevels::SetDefaults()` → `SetFromSingleQualityLevelRelativeToMax(1)`，5 个级别取 `5-(1+1)=3`；未保存 `GameUserSettings` 时引擎按 level 3 加载所有组。打包日志证实。
2. **`[ShadowQuality@2]`（High）= 4 级联 / CSM 2048 / MaxResolution 1024 / DistanceScale 0.85**；`@1`（Medium）= 1 级联 / 1024 / 1024 / 0.70；`@0`（Low）= `r.ShadowQuality=0`（`0:off,1:low,2:med,3:high,4:very high,5:max`，见 `ShadowRendering.cpp` 262 行附近注释） / 512 / 512 / 0.60；**`@3`（旧默认 Epic）= 10 级联** / 2048 / 2048 / 1.0。10→4 级联是 High 相对旧默认最大的阴影成本下降。
3. **`r.AntiAliasingMethod` 枚举**：`0 off, 1 FXAA, 2 TAA, 3 MSAA, 4 TSR, 5 SMAA`（`SceneView.cpp` cvar help；引擎默认 4）。项目 ini=2 → **当前为 TAA**。`[AntiAliasingQuality@2/1/0]` 对 TAA 的 `r.TemporalAA.Quality` 为 `1 / 1 / 0`；TSR 相关 cvar 当前不生效。TAA 与 TSR 的取舍见 §5 建议 12。
4. **`sg.FoliageQuality` 在 UE 5.9 是空组**（`BaseScalability.ini` 的 `[FoliageQuality@0..3]` 没有任何 cvar）→ 改它不会改变植被密度/剔除。`sg.ShadingQuality` 只影响 HairStrands / `r.AnisotropicMaterials`（对本项目几乎无效）。`sg.ReflectionQuality` 主要改 SSR/Lumen 反射，而项目 `r.ReflectionMethod=0` → 近乎无效。`sg.GlobalIlluminationQuality` 在无 Lumen/无距离场时主要改 AO 与 `r.SkylightIntensityMultiplier`（Low=0.8 略暗）。`sg.EffectsQuality` 的 VolumetricCloud/SSGI/ParticleLight 等在本项目也基本无关（无体积云 Actor、无粒子灯）。**真正有杠杆的组**：ShadowQuality（+ 显式 CSM 三个）、PostProcessQuality（Bloom 分辨率/AO）、TextureQuality（各向异性/MipBias，收益小）、ViewDistanceQuality（`r.ViewDistanceScale` 0.8/0.6/0.4）、AntiAliasingQuality 的 Low 档；外加显式的 **`r.ScreenPercentage`**。
5. **`GEngine->Exec(World, Cmd)` 返回处理结果**：`UEngine::Exec` 内的 `ProcessUserConsoleInput` 分支（`UnrealEngine.cpp` 5642 附近）成功时返回 true；未知命令/被拒返回 false → `ApplyPreset` 的 `Rejected` 检测成立。若实跑看到 `PRESET ... partially applied`，先查引擎/打包版本 cvar 是否被裁剪（Development 版应齐；Shipping 见 M5.1 再验证）。
6. **`SkeletalMeshLODBias` 等**对静态网格无影响；本项目也没有骨骼网格；`r.ViewDistanceScale` 主要作用于设置/使用 cull distance 的 primitive（HISM/StaticMesh），对未设 cull distance 的 GLB 组件影响有限。
7. **`r.AllowStaticLighting=False`**：太阳是 Movable 动态光；没有烘焙静态阴影可退。所以阴影成本只能靠级联数/分辨率/距离/投影体数量来降。

---

## 4. 重负载清单（基于源码的静态核算）

### 4.1 场景总览

| 场景 | 静态 GLB 网格组件（不含 pivot / HISM / Procedural） | 三角面量级（估算上限） | HISM 实例目标 | 备注 |
|---|---:|---:|---:|---|
| **运河**（canal 追尾） | **≈1,008**：三桥 702 + 建筑 100 + 乌篷船 30 + 枫桥号 154 + 灯笼柱 ~22 | **≈3.0M**：建筑 1.405M + 三桥 0.180M + 船外 0.315M + 植被 HISM ≈1.09M（上限）+ 岸线/水/石栏等 ~0.03M | ≈539 | 与 README「约 2.9M tris / 约 1000 静态组件」同一量级；桥 702 组件是最大提交开销 |
| **公路 / 高速**（highway 追尾） | **≈210**：truck 72 + 物流园 126 + 车流 8–12 | **≈3.4M（上限）**：HISM 3.18M（上限）+ 车 0.13M（追尾时驾驶室隐藏，但 tractor/trailer 仍显）+ 物流园 0.035M + 地形/道路/护栏等 ~0.06M | **≈1,569** | `ScatterTruckTrees` 的松 150/香樟 105/杉 70 占 2.66M；是否真达到上限待 `stat RHI`/bench 实测；**「公路更轻」需复核** |
| 海岸（coast，不在默认 bench 矩阵） | 与公路同 truck + 物流园；海岸海面/灯塔/渔船为 ProceduralMesh | 与公路 HISM 同量级；路线约 0.9 km | 与公路同 | 可选加测；本文不单独展开 |
| 城市（M2.3，WIP 未合并） | 待补（`StartCity`/`BuildCityDistrict`、`ShanhaiCity.cpp`） | 待补 | 待补 | 合并后按 §4.10 补审并纳入 bench |

> 说明：公路/高速/海岸的 `BuildTruckDepot()` 始终加 `ColdChainWarehouse`(79 件/20,268 tris) + `YunlingDepot`(47 件/14,618 tris) = 126 组件 / 34,886 tris；`BuildTraffic()` 在公路 8 辆、高速 12 辆；`ScatterTruckTrees()` 在四种 road 场景都调用（含海岸）。`BuildTruckWorld()` 也建 `TruckIntGroup`（驾驶室）与后视镜 RT/SceneCapture，即便追尾视角不显示——见 §4.6。

### 4.2 静态 GLB 资产（运河/公路）

来源：Blender REPORT/MANIFEST + `ShanhaiAssets.generated.inl` 组件数。三角面为 GLB 导出实测（非 LOD）。

| 资产 | 组件 | 三角面 | 源码/注册表依据 |
|---|---:|---:|---|
| 通济桥 `bridge/TongjiBridge` | 226 | 38.8k | `build_bridges.py` REPORT「三桥 38.8k / 74.1k / 67.0k」；注册表 226 项 |
| 烟雨廊桥 `bridge/YanyuBridge` | 198 | 74.1k | 同上；注册表 198 项 |
| 虹桥 `bridge/Hongqiao` | 278 | 67.0k | 同上；注册表 278 项 |
| **三桥合计** | **702** | **≈179.9k** | `ShanhaiCanal.cpp` 289–304 对 3 组逐组 `AddGroupTo(GroupKey, B, nullptr, true)`；每组内每个 kit 子网格一件组件 |
| 建筑 20 栋（House_A×4, B×4, C×5, D×4, TeaHouse×1, Pagoda×1, DockGate×1） | **100**（每栋 5 组：Joinery/Masonry/Props/Roof/Timber） | **1,404,836**：A 4×49,637=198,548；B 4×68,698=274,792；C 5×76,134=380,670；D 4×79,058=316,232；Tea 74,476；Pagoda 107,443；Dock 52,675 | `ShanhaiCanal.cpp` `GCanalBuildings[]` 46–70；`ScatterCanalTown` 530–555 每个实例 `AddGroupTo(AssetGroup, G, nullptr, true)`；面数 `tools/blender/architecture/REPORT.md` 46–52。README 旧估 1.28M，按最新表加权为 1.405M |
| 枫桥号外观 `ship/boat` | 71（注册表 71 项；`AddGroupTo` 跳过 RADAR/FLAG/HELM 4 项后再补 KIT_Flagpole + 3 个 pivot 网格） | **315,407** | `tools/blender/ship-exterior/REPORT.md`；`ShanhaiCanal.cpp` 247–251 |
| 枫桥号驾驶舱 `ship/wheelhouse` | 83（跳过 HELM 1 + `AddPivotRig(HELM)` 1） | **242,478** | `tools/blender/ship-interior/REPORT.md`；`ShanhaiCanal.cpp` 255–256 |
| **枫桥号合计** | **154** | **557,885** | 任一时刻只显示外/内一组（追尾显外 315k；第一人称显内 242k），但 154 个组件都被创建/持有 |
| 乌篷船 `ship/sampan` ×5 | 30（每组 6） | 低模（REPORT 未单列；远小于背景建筑，可忽略） | `ShanhaiCanal.cpp` 559–576；注册表 `ship/sampan` 6 项 |
| 红灯笼柱 `arch_kit/ARCH_LanternPost` | ≈20–26（按 L≈660 m、步长 44 m、剔桥/建筑/码头） | 小（单件套件） | `ShanhaiCanal.cpp` 580–599；每根 `MakeMeshComp(..., true)` |
| 牵引车 `truck/tractor` | 24（18 个车身 mesh + 6 个轮 mesh；`AddWheelRig` 另各建 1 个 pivot SceneComponent，不计入 24） | 69,342（实例化后；唯一网格 58,314） | `ShanhaiTruck.cpp` 96–103；`truck-exterior/REPORT.md` |
| 挂车 `truck/trailer` | 23（17 个车身 mesh + 6 个轮 mesh；另有 6 个 pivot SceneComponent） | 63,744（唯一 41,688） | `ShanhaiTruck.cpp` 106–114 |
| 驾驶室 `truck/cab_interior` | 25（36 项剔除 12 = 24 个 mesh + `AddPivotRig(STEER_WHEEL)` 的 1 个 mesh） | 215,796 | `ShanhaiTruck.cpp` 120–121；`truck-interior/REPORT.md` |
| **重卡合计** | **72** | **348,882**（追尾时隐藏驾驶室内饰，仍加载） | 三场景/车库英雄背景共用 |
| 物流园 `logi/ColdChainWarehouse` + `logi/YunlingDepot` | 79 + 47 = **126** | 20,268 + 14,618 = **34,886** | `ShanhaiTruck.cpp` 455–475；`logistics/REPORT.md` |
| 车流（ProceduralMesh） | 8（山路/海岸）或 12（高速） | ≈0.16k/辆（13–14 个 box；高速 12 辆 ≈ 1.9k） | `ShanhaiTruck.cpp` `BuildTraffic` 966–1052；见 §4.5 |

**要点**：
- **组件/绘制调用 > 三角面**：三桥 702 个组件每个至少 1 个 draw call（多材质/多段则更多），并且全部投影 → 每个 CSM 级联都要重画大量小物件；在 4 核 i3 上，CPU 提交 + 阴影 pass 很可能是主要瓶颈之一。建筑 100 组件、船 154 组件次之。
- **无 LOD、无 `SetCullDistances`/`MaxDrawDistance`**：`AddGroupTo`/`MakeMeshComp` 不设 CullDistance；只要在视锥内，远处 10 万面的宝塔与 4 万面民居都全量绘制。Nanite 全关（`fix_imports.py`），所以没有 Nanite 的自动 LOD。
- **三角面集中在少数资产**：建筑 1.405M、船 0.558M（仅显一半）、三桥 0.180M 是运河 GPU 顶点/像素的主量；植被 HISM 另算 §4.3。
- **建筑每栋 5 个 `StaticMeshComponent`**（不是 1 个 GLB 整体），因为 Blender 按 5 个材质组导出；这也是 `AddGroupTo` 逐组生成组件的原因。离线合并/实例化收益见建议 3 / 建议 5。

### 4.3 植被 HISM（`ScatterTruckTrees` / `ScatterCanalGreenery`）

面数来自 `tools/blender/vegetation/REPORT.md` 各品种表：松 9,811；杉 6,186；枫 5,316；银杏 6,600；香樟 7,225；垂柳 7,373；竹 6,498；灌木 1,236；草丛 96；芦苇 324；野花 108；苔石 1,920。

| 场景 | 品种 × 目标株数（上限） | 三角面上限 | 阴影（当前） |
|---|---|---:|---|
| 公路/高速/海岸 | 松 150、杉 70、香樟 105、枫 26、银杏 14、灌木 90、岩石 34、芦苇 30、草丛 850、野花 200（共 1,569 实例 / 10 个 HISM 组件） | **3,183,351**：松 1,471,650 + 香樟 758,625 + 杉 433,020 + 枫 138,216 + 银杏 92,400 + 灌木 111,240 + 岩石 65,280 + 草丛 81,600 + 野花 21,600 + 芦苇 9,720 | **全部 `SetCastShadow(true)`**（`ScatterTruckTrees` 415 无条件 → 850 草、200 花、90 灌木、30 芦苇都进 CSM） |
| 运河 | 垂柳 32、香樟 12、枫 6、银杏 5、竹 22、松 20、杉 14、远端树屏 18（松/杉/香樟各 6）、灌木 46、野花 70、草丛 240、芦苇 34、岩石 20（共 ≈539 实例 / 15 个 HISM 组件） | **≈1,089,516**：柳 235,936 + 樟 86,700 + 竹 142,956 + 松 196,220 + 杉 86,604 + 树屏 139,332 + 枫 31,896 + 银杏 33,000 + 灌木 56,856 + 石 38,400 + 草 23,040 + 芦苇 11,016 + 花 7,560 | 柳/樟/枫/银杏/竹/松/杉/树屏/灌木/岩石 true；**花/草/芦苇 false**（相对合理） |

- **上限 ≠ 实际**：`ScatterTruckTrees` 的 `for (i < Count*3 && Placed < Count)` 有 24 次尝试的拒绝采样（地形高度/离路/院子/海岸带限制等）；实际可能低于上限，但树是主要项（3 棵大乔木平均 ~7k tris），即便 80% 也 ~2.5M。**必须用 bench + `stat RHI` triangles 实测**；若接近上限，公路篇的顶点负载比运河更重。README「公路篇明显更轻」目前没有实测支持，应改写为「待实测」。
- **`sg.FoliageQuality` 无效**（§3.4）：当前没有任何「按档减植被」的机制；`r.ViewDistanceScale` 对未设 cull distance 的 HISM 也帮助有限（`MakeHism` 未调 `SetCullDistances`；HISM 的 `InstanceStartCullDistance/InstanceEndCullDistance` 为默认 0）。
- **HISM 树本身**：已用 HISM（好于 365 个独立 StaticMeshComponent）；但**无 LOD**、`bAffectDistanceFieldLighting=false`、`SetReceivesDecals(false)`（已省），阴影策略是最大可调项。
- `MakeHism` 设 `C->SetCastShadow(bShadow)` / `bCastDynamicShadow = bShadow`；`ScatterTruckTrees` 传默认 `true` 后又在 415 行无条件 `SetCastShadow(true)`，等于参数没起作用。

### 4.4 程序化网格（ProceduralMesh）

| 网格 | 源码 | 量级（顶点 / 三角面，L≈1.5 km 公路、L≈0.66 km 运河） | 当前阴影 |
|---|---|---|---|
| `TruckTerrain`（76×168 quads） | `ShanhaiTruck.cpp` 159–181 | **51,072 / 25,536** | 开（`MakeProc` 默认；`Buf.bNoShadow` 未设） |
| `TruckRoad`（Step 2.5 m；Cols 8/5） | 184–209 | 高速 ≈19,200/9,600；山路 ≈12,000/6,000 | 开（未设 bNoShadow） |
| `TruckShoulders`（2 侧 × Step 2.5） | 211–225 | ≈4,800 / 2,400 | 开（未设 bNoShadow） |
| `TruckMarkings`（1.6 m 步长，实线/虚线） | 227–264 | 高速 ≈18,100 / 9,060；山路 ≈9,600 / 4,800 | 关（`Mk.bNoShadow = true`） |
| `TruckGuardrail`（柱 9 m + 梁 3 m 双面） | 266–297 | ≈15,900 / 7,950 | 开（`Rail.bNoShadow=false`） |
| `HighwayMedian`（4 m 一箱） | 301–315 | ≈9,000 / 4,500 | 开 |
| `HighwayFurniture`（门架 360 m + 路灯 72 m；约 172 box） | 316–353 | ≈4,100 / 2,060 | 开 |
| `BayRing`（2 圈 64 段 + 4 tick） | 435–511 | ≈540 / 270 | 关（`ProcRing->SetCastShadow(false)`、`bNoShadow`） |
| `CoastalSea`（22×40） | 1104–1131 | 3,520 / 1,760 | 关 |
| `CoastLandmarks` / `CoastLamps` | 1134–1234 | 数十 box | 开 / 关 |
| `CanalWater`（≈100×8 quads） | `ShanhaiCanal.cpp` 329–360 | ≈3,200 / 1,600 | 关 |
| `CanalBanks`（墙/压顶/步道/草/田/端头，4 材质段） | 362–427 | ≈5–7k / ≈3k | `MakeProc` 默认 **开**（未设 bNoShadow） |
| `CanalQuayFurniture`（5 处石阶 + 望柱/横栏 + 4 桩，约 300 box） | 429–512 | ≈7k / ≈3.5k | 开（`Stone` 未设 bNoShadow） |
| `CanalDockMarkers` | 509–511 | 小 | 关 |

- 程序化几何的三角面总量（公路约 6 万、运河约 1–2 万）**不是主要 GPU 负载**，但**每个 `MakeProc` 默认 `SetCastShadow(true)`** 会让地形/路面/路肩/护栏/隔带/岸线/石栏全部进入 CSM 阴影 pass（地形 25.5k tris + 路面等是最容易关掉的一批）。场景构建时 `FShanhaiMeshBuf::Build` → `CreateMeshSection_LinearColor` 是同步 CPU 生成 + 上传；`ClearStage` 后每次重建都会重新生成（§4.8）。
- `AddVerticalWall/AddStrip/AddQuad` 每次生成新顶点（不共享索引）；地形 76×168 quads 的 51k 顶点对现代 GPU 无压力；但 `CreateMeshSection` 的 CPU 时间在构建阶段累加。
- **阴影关掉的直接收益**待 bench A/B；预计对 High 的阴影 pass 属于中等收益（低于 702 组件与 HISM 树），风险极低。

### 4.5 车流（`BuildTraffic` / `UpdateTraffic`）——纠正一个常见误解

- **车流不是每帧重建 ProceduralMesh**：`BuildTraffic()`（`ShanhaiTruck.cpp` 966–1052）在场景构建时一次性为每辆车创建 `UProceduralMeshComponent`（`TrafficCar_%02d`）并 `Buf.Build(Proc, 0, MatVP)`；每辆车由 13–14 个 `AddBox` 组成（约 156–168 tris、约 312–336 verts，顶点色 `M_VertexPaint`）。`UpdateTraffic(Dt)`（1054–1099）每帧只做：`C.S += Dir*Speed*Dt`、回绕、`TruckRoute.FrameAt(C.S)`、`TerrainHeight`、`SetRelativeLocationAndRotation(...)`、`SetRelativeScale3D(...)`。
- **实际成本**：每帧 8（山路/海岸）或 12（高速）次 `FrameAt + TerrainHeight + 3 个 Set*`（CPU 很小，估计 <0.2 ms），外加 **12 个额外 ProceduralMesh 组件 / draw calls**，且 `Proc->SetCastShadow(true)`（1047）→ 阴影 pass 再乘级联数；`SetRelativeScale3D` 每帧重复设置不变值可缓存。12 个组件的 `SetRelativeLocationAndRotation` 也会做场景代理更新（可忽略）。
- **结论**：车流优化优先级低（收益小）；关阴影最划算（归入建议 2）。`UpdateTraffic` 在 `State == Playing` 的 `Tick` 里每帧调用（`ShanhaiGameMode.cpp` 149）；`Auto` 也走同一路径。
- 可选：把同色/同型车合并为更少的 ProceduralMesh（或 HISM 实例 + 顶点色材质），但车型/缩放/颜色随机，收益与复杂度不匹配，暂不做。

### 4.6 后视镜（2× SceneCapture，第一人称专属）

- `BuildTruckCockpitExtras()`（`ShanhaiTruck.cpp` 812–884）：创建 2 个 `UTextureRenderTarget2D`（`RTF_RGBA8`，`InitAutoFormat(512, 384)`，`bAutoGenerateMips=false`）、2 个 `UMaterialInstanceDynamic`、2 个 `USceneCaptureComponent2D`：
  - `CaptureSource = SCS_FinalColorLDR`（含后处理/tone mapping 的 LDR 输出）；
  - `FOVAngle = 58.f`；`bCaptureEveryFrame=false`、`bCaptureOnMovement=false`、`bAlwaysPersistRenderingState=true`；`ShowFlags.SetMotionBlur(false)`、`SetVignette(false)`；**其它 ShowFlags 默认开**（动态阴影、雾、Bloom、SSAO、HISM 全部照常渲染）。
  - 镜面 pod 是相机空间里的 2 块小四边形（ProceduralMesh），材质用 `M_MirrorScreen` 采样 RT；bezels 用 `M_RoofDark`。
- `UpdateTruckCamera()`（717–807）只在 `View == EShanhaiView::First` 的路径（732–775）里调用 `UpdateTruckMirrors()`（774）；`UpdateTruckMirrors()`（886–908）**每帧对左右各调用一次 `CaptureScene()`**（906）→ 即第一人称每帧额外渲染 **2 个完整场景 pass**（各 512×384，58° FOV），并且每个 pass 都把可见的 HISM 植被、建筑、桥、阴影（默认 ShowFlags）重新画一遍。
- 像素账：2×512×384 = 393k 像素，约为 1080p 的 19%；但**几何/阴影/绘制提交是整场景再走两遍**——在运河/城市这类重场景里，后视镜的顶点/阴影/CPU 提交成本可能远高于 19% 像素比例；在公路场景则是 3.18M HISM 再走两遍。
- **追尾/近景视角不捕获**：`UpdateTruckCamera` 在非 First 分支（777 起）只隐藏 MirrorPods，不调 `UpdateTruckMirrors`；`UpdateTruckVisuals` 也只在 FP 显示 MirrorPods（714）。`BuildTruckCockpitExtras` 只在首次建 truck world 时建一次（`bCockpitBuilt` 守卫，但 `ClearStage` 后 `MirrorPods` 仍挂着、RT 复用——需注意每次 `BuildTruckWorld` 不会重复创建 RT/SceneCapture，因 `MirrorPods` 复用）。→ **默认 bench（追尾）不包含后视镜成本**；第一人称真实成本要单独 `highway-fp` 场景测（`PERF_BENCH.md` §3.3）。
- 其它：`RT->UpdateResourceImmediate(true)` 初始化时一次；`MirrorPods` 用 `FScreenshotRequest` 无关。镜面显示在相机空间的近平面（62 cm），不参与场景光照/阴影——不影响主场景。`M_MirrorScreen` 材质由 `make_materials.py` 生成。

### 4.7 光照、阴影、天空、雾、后处理、抗锯齿

**太阳/阴影**
- `InitEnvironmentActors()`（`ShanhaiGameMode.cpp` 212–308）：`ADirectionalLight` Movable（237）、`SetAtmosphereSunLight(true)`、`SetCastShadows(true)`（241）、`SetDynamicShadowDistanceMovableLight(16000.f)`（242，160 m）、`SetShadowAmount(1.f)`；没有设置级联数（用 `r.Shadow.CSM.MaxCascades` 全局值）。`r.AllowStaticLighting=False`（`DefaultEngine.ini` 8），所以是纯动态 CSM。
- 默认 Epic（未显式设档）下：**10 级联 × CSM 2048 × MaxResolution 2048 × DistanceScale 1.0**；投影体包括：三桥 702、建筑 100、船 71（外）/83（内）、全部 GLB 小件、HISM 树/草/花/灌木/芦苇（公路全开）、车流 8–12、地形/路面/路肩/护栏/隔带/龙门架/岸线/石栏（`MakeProc` 默认开）。这是当前最可能的 GPU 与 CPU 双重大头。
- `FShanhaiBench` 的 High 用 `[ShadowQuality@2]`：4 级联 / CSM 2048 / MaxResolution 1024 / 0.85；Medium：1 级联 / 1024 / 1024 / 0.70；Low：`r.ShadowQuality=0` 关阴影 / 512。`r.Shadow.MaxResolution` 由组设（未再加显式 cvar；若要更狠可在 ApplyPreset 或 ini 里加 `r.Shadow.MaxResolution 1024/512`——当前 High 已是 1024、Medium 1024、Low 512）。
- `r.Shadow.Virtual.Enable=0`（VSM 关）；不要为了「省事」开 VSM（当前硬件/内容未做 VSM 调优）。

**天空/天光/雾**
- `ASkyAtmosphere`：`SetMieScatteringScale(0.006f)`、`AerialPespectiveViewDistanceScale(1.4f)`；`ASkyLight`：`SetMobility(Movable)`、**`SetRealTimeCaptureEnabled(true)`**（266）、强度 1.15–3.9 随天气变、`bLowerHemisphereIsBlack=false`；`AExponentialHeightFog`：`SetVolumetricFog(false)`（284），密度 0.0013–0.018 随天气；`PostActor`：unbound，BloomIntensity 0.24–0.90、Vignette 0.30–0.54、AutoExposure bias/min/max、MotionBlurAmount=0、FilmGrain 0.05–0.24、SceneFringe 0.15。
- **SkyLight 实时捕获**（266）：太阳/天气在单场景内固定，实时每帧捕获天空供天光/反射；可改 `SetRealTimeCaptureEnabled(false)` + 在 `ApplyMood`/`ApplyWeather` 末尾 `RecaptureSky()`（天气切换/进不同场景时必须重捕；`W`/`T` 切换天气也要触发）。收益待测（可能是每帧一次 cubemap/atmosphere 渲染），风险低–中（观感一致性、切换时机）。
- 雾是普通指数高度雾（非体积雾），不是大头；`SkyAtmosphere` Mie/aerial 有固定像素成本，但通常可接受。

**后处理 / 分辨率 / AA**
- `PostProcessQuality` 组（High 2 / Medium 1 / Low 0）主要改变：Bloom 屏幕比例 50 / 35.36 / 25%、BloomQuality 5/4/4、SSAO（MaxQuality 100/60/0、Levels -1/-1/0）、DoF 2/1/0、LensFlare 2/0/0；项目的 Bloom 0.55（黄昏）/0.90（夜）+ Vignette + FilmGrain + SceneFringe 是常驻后处理；`r.DefaultFeature.AmbientOcclusion=True`，SSAO 在 High 是主要后处理成本之一。
- `r.ScreenPercentage`（100/80/67）直接减主渲染分辨率（含 SSAO/Bloom 的输入分辨率随之下降）；1080p 下内部 1920×1080 / 1536×864 / 1286×724。
- **AA**：见 §3.3。当前 `r.AntiAliasingMethod=2` = TAA；`[AntiAliasingQuality@3]` 的 TSR 历史 200% 未生效。High 设 AA level 2（TAA quality 1），Medium 1（TAA quality 1），Low 0（TAA quality 0）；因此 Low 除了分辨率 67% 外再省一点 TAA 成本。**若改 TSR（4）**：`sg.AntiAliasingQuality` 会真正起作用（`[AA@2]` History 100、`@1` History 100/Update 1、`@0` History 100/低质量），上采样在 67% 下比 TAA 更干净，但 TSR 本身有额外显存/GPU 开销，必须 A/B 实测；别把「README 写 TSR」当成现状。
- 其它默认：`r.DefaultFeature.AutoExposure=True`（直方图曝光）；`r.DefaultFeature.Bloom=True`；`r.DefaultFeature.MotionBlur=False`；`r.CustomDepth=3`；`r.SkinCache.CompileShaders=False`；无 Lumen/RT/DF。`r.SkyLight.RealTimeReflectionCapture` 未在 ini 设置；SkyLight 的 RealTimeCapture 由组件开关控制。

**点光源**
- `BuildTruckWorld` 123–137：`CabFill`（UPointLightComponent，强度 95，半径 560 cm，`SetCastShadows(false)`，挂在 `TruckIntGroup`，仅第一人称可见）。
- `BuildCanalWorld` 258–281：`WhFill_A/B/C` 三盏（强度 40/40/62，半径 520/520/560，`SetCastShadows(false)`，挂 `BoatIntGroup`，仅 FP 可见；`UpdateCanalVisuals` 1071–1073 随 `bFp` 显隐）。
- **没有真正的点光源路灯/车灯**：高速龙门架/路灯的暖色灯箱是 `HighwayFurniture` 的顶点色盒子，海岸灯塔/渔火是 `CoastLamps` 的 `M_Gold` 发光几何，不是动态光。因此点光源成本很小（0–4 盏、无阴影、隐藏）；不是优化重点。

### 4.8 场景生成 / 切换 / 重建（卡顿来源）

- 所有场景构建都是**同步**的（`ClearStage()` + `BuildTruckWorld()` / `BuildCanalWorld()` 在游戏线程一口气跑完）：
  - `EnterMenu(Backdrop)`（596–623）：`ClearStage()` → `BuildTruckWorld()`（truck 背景；含地形/道路/HISM/物流园/车流/后视镜 RT）或 `BuildCanalWorld()`，再 `Reset*Sim`、`Update*Visuals(0)`、`ApplyMood`。
  - `StartMode(InMode)`（625–655）：`ClearStage()` → `BuildTruckWorld()`（山路）或 `BuildCanalWorld()`。
  - `StartHighway()`（`ShanhaiTruck.cpp` 940–959）与 `StartCoast()`（757–776）：都 `ClearStage()` + `BuildTruckWorld()`（bHighwayScene/bCoastalScene 不同）。
  - `StartContract(Id)`（733–754）：按合同路由到 `StartMode` / `StartHighway` / `StartCoast`（城市合并后还有 `StartCity`），并 `ShanhaiCareer::Save()`。
  - `ReturnToMenu()`（973–979）→ `EnterMenu(Truck)` 又建一次；`EnterGarage()`（667–673）→ `EnterMenu(Truck)` 再建一次（**即便你要去的场景是高速/城市/运河**）。
- **因此菜单/车库/启动/切场景都会重建世界**：`garage` 脚本日志粗估一次 `BuildTruckWorld` 约 0.2–0.3 s（§2.2），在 30 fps 下约 6–9 帧卡顿；运河/城市更重（三桥 702 组件、建筑 1.4M tris、HISM 等，预计单次更高，待 `BUILD buildMs` 实测）。`ClearStage()` 逐个 `DestroyComponent()` 所有 `StageComps`（445–460），之后 `NewObject`/`RegisterComponent` 再建；`LoadObject` 有引擎缓存但组件注册/网格上传/HISM 建树/ procedural 上传都要重来。GC 压力也会在切换后几帧显现（`gc.MaxObjectsNotConsideredByGC=1`、`gc.CreateGCClusters=False`，未见手动 GC 介入）。
- **`EnterMenu` 菜单背景还要先建山路世界**：从主菜单直接 `StartHighway`/`StartCity`/`StartContract` 时，会先有一次菜单世界构建（BeginPlay 的 `EnterMenu(Truck)`），再 `ClearStage()` 重建目标场景 → **无谓的多一次重建**。手动操作从菜单进高速/城市/海岸/运河，以及自动脚本（`garage`/`city`/`weather` 等）都在不同程度上中招。`bench` 的 `BUILD buildMs` 会把「目标场景构建」单独量出来；`EnterMenu` 的第一次构建不在其内（发生在 BeginPlay）。
- **优化方向**：缓存/复用场景（按 SceneKey 保留 Stage 子树，只切可见性 + ResetSim 相机）；至少避免「先建山路菜单再立刻重建」；把重资产加载/组件构造拆到异步/分帧（或利用 `Preload`）。改动面广、回归风险中高（状态/可见性/引用/GC），建议作为 M4.4 重构项，并先由 `BUILD buildMs` 量化优先级。

### 4.9 每帧 CPU / HUD / 音频（小项）

- `AShanhaiGameMode::Tick`（116–207）每帧：`UpdateAuto`（编译门 + 车道保持：几个 `FrameAt`/`TerrainHeight`/数学）→ `TickTruck`/`TickCanal`（物理近似，廉价）→ `UpdateTraffic` → `UpdateTruckVisuals`（约 6+6 个轮子 pivot + 车身/挂车若干 SetTransform；挂车/车头若干数学）→ `UpdateTruckCamera`（相机插值、`TerrainHeight` 数次；FP 时后视镜 2×Capture）→ `UpdateAudio`（7 个音源音量/音高）→ `RefreshUi(Dt)`。
- **`RefreshUi`（1202–1418）每帧构造十多个 `FString::Printf`**（速度/剩余里程/gear/提示/…）；`Playing` 状态每次都重建 `Ui.StageDone`/`Hint` 等；`SShanhaiOverlay::OnPaint`（`ShanhaiUI.cpp` 88 起）每帧全量重绘 HUD（Box/Text/Lines 的圆角面板等）。在 i3 上这可能是 1–3 ms 量级的 CPU 成本，但需要 `stat unit` / `stat slate` 证实；属于低风险小项（缓存字符串、仅在变化时格式化、合并绘制）。
- 音频：`InitAudio` 加载 7 个 `SoundWave`，其中 4 个常驻 `UAudioComponent`（引擎/路噪/环境/橹声）；`UpdateAudio` 每帧调参数。不是瓶颈。
- `SShanhaiOverlay` 只在 `Playing` 时绘制 HUD 的量最大；菜单/车库也是 Slate 全屏绘制（`garage` 日志里菜单/车库界面 FPS 也不高），但不在 bench 的 Playing 采样内（bench 采样时是 Playing + HUD）。
- 其它：`bAuto` 分支每帧的 `TruckRoute.FrameAt` 在 `UpdateAuto` 与 `TickTruck` 等多处调用（`FrameAt` 实现见 `ShanhaiRoute.cpp`；纯数学，量小）；可忽略。

### 4.10 M2.3 山海城（已合并 `391f5e2`）——实测回填与补审项

- **已合并**：`391f5e2` 合入 `ShanhaiCity.cpp`（约 2,127 行）、`StartCity()` / `BuildCityDistrict()` / `bCityScene` / `Ui.bCity`、合同 `city_run`（山海城配 · 早班鲜达，0.9 km，¥2200+500，Lv.1）、6 行板 / 6 节点地图 / `-ShanhaiScript=city` 11 张 `ue-ct-*`。**§4.1–4.9 的静态计数仍不含城市**（未逐项重新核算）；城市只回填了实测与建城日志数字。
- **城市实测（首轮 bench，Editor `-game`、1080p、1×25 s、追尾）**：High **115.1** / Medium 164.2 / Low 204.1 fps；High 1% low 103.2、p99 9.55 ms；构建 77.2 / 52.2 / 52.1 ms。**city 是 High 档三场景里最快的**（highway 39.1、canal 79.2），说明 49 盏无阴影点光 + 77 棵树 + 盒体街区**不是当前 High 瓶颈**；先优化 highway/canal 的阴影与 HISM/三桥，城市可放后。
- **建城日志数字（ROADMAP 10:35 记录）**：`route=924.7 m dropS=880.7 | verts paint=251648 glow=58012 signs=588 road=2880 conc=15720 water=922 | lights=49 trees=77`；16 辆城市车流；49 盏无阴影点光（夜/黄昏暖光池）。`paint` 25 万顶点 + `glow` 5.8 万顶点 + 招牌 588 是城市最大的程序化几何量；`M_CityGlow`/`M_CitySigns` 为新材质。点光源 49 盏（无阴影）——首轮实测 city High 仍达 115 fps，故点光不是首要问题；但夜/雨天气未纳入本 bench。
- **剩余补审项**：① 城市建筑/牌楼/天际线的静态组件与三角面（尚未逐项核算）、是否投影/LOD/可实例化；② 49 盏点光的逐灯开销（当前只知不改变 High 结论；Low 关 AO/降分辨率后 204 fps 说明非主导）；③ 城市 16 辆车流与 77 棵树的阴影/HISM 剔除；④ `StartCity()` 无存档副作用、`StartContract("city_run")` 仍会存档（bench 用 `StartCity()`）；⑤ 夜/雨天气（天气 3 城市夜景有 49 灯 + glow）单独加测；⑥ 将城市重负载并入 §4.1 表与 §5 排序（M4.2 复测时做）。

---

## 5. 优化建议（按「收益 / 风险」排序）

> 「收益」为静态预估，均为**待 bench 实测验证**；「风险」含回归/美术/流程风险。建议先做 §5.0 的「量」再按序实施；不要在没有前后 bench 的情况下大改。

### 5.0 先量后改（前置）

1. 等 city 合并 → 按 `PERF_BENCH.md` §7 接 `bench` → 跑冒烟 + 正式基线（High/Medium/Low × highway/city/canal × 2）。
2. 同步抓 `stat unit` / `stat RHI` / `stat gpu`（或 `stat scenerendering`）一次：确认 Game vs GPU 哪个 bound、Draw calls、Triangles（用于验证 §4.3 的 HISM 上限）、显存。若 GPU bound 且 Tri 数接近 3M+，优先建议 4 / 5；若 Game/提交 bound，优先建议 3 / 2。
3. 把基线数字填入 `PERF_BENCH.md` §8，再改代码；每次只改 1–2 项，同协议复测，记录差值。

### 5.1 建议汇总表

| # | 建议 | 预估收益 | 风险 | 主要位置 |
|---|---|---|---|---|
| 1 | 显式三档预设（已实现工具）+ 默认接入/设置 UI（High 代替隐含 Epic） | **高**（阴影 10→4 级联等） | 低（画面降级需确认；Low 明显） | `ShanhaiBench.cpp`（已做）、`DefaultEngine.ini`/`UGameUserSettings`/设置 UI、`ApplyMood` 后调用 |
| 2 | 关闭小物体/无效动态阴影（草花灌木芦苇、路面/路肩、车流；评估地形/隔带/岸线） | **中–高** | **低** | `ShanhaiTruck.cpp` `ScatterTruckTrees` 415、`BuildTruckRoad`（`bNoShadow`）、`BuildTraffic` 1047；`ShanhaiCanal.cpp` 岸线/石栏；`MakeProc` 536–548 |
| 3 | 三桥 HISM/合批：702 → 约 30 个 HISM 或 3–12 个合并网格 | **高**（submit/阴影/内存） | 中（资产/导入流程、坐标/材质/法线 UV） | `ShanhaiCanal.cpp` 289–304；Blender `bridges` 导出；`import_assets.py`/生成注册表 |
| 4 | 公路篇植被瘦身：实测后 LOD/减株/真正可用的密度档；关小植被阴影；HISM `SetCullDistances` | **高**（若上限成立，公路最大项 3.18M） | 中（远景密度/视觉；LOD 重导） | `ShanhaiTruck.cpp` 358–433；`ShanhaiCanal.cpp` 606–835；Blender vegetation；`ShanhaiBench::ApplyPreset`/设置 |
| 5 | 建筑/船 LOD + 距离剔除 + 同 archetype HISM 实例化（100→≤25；船小件合并） | **中–高** | 中（视觉/LOD 流程） | `ShanhaiCanal.cpp` 518–600、243–305；Blender architecture/ship；`import_assets.py` |
| 6 | 第一人称后视镜：降频（每 2–3 帧）、降分辨率（384×288/256×192）、关动态阴影/小植被 | **中**（仅 FP；默认 bench 不含） | 低–中（镜面延迟/清晰度） | `ShanhaiTruck.cpp` 848–908、732–775 |
| 7 | SkyLight 实时捕获 → 静态捕获 + 天气切换 `RecaptureSky()` | 中（待测） | 低–中（观感/切换时机） | `ShanhaiGameMode.cpp` 258–272、`ApplyMood` 310–366、`ApplyWeather` 369–430 |
| 8 | 阴影距离/级联进一步按档 + A/B（`DynamicShadowDistanceMovableLight`、地形/隔带阴影、CullDistance） | 中（与 #1 叠加） | 低–中 | `ShanhaiGameMode.cpp` 241–243；`ShanhaiBench.cpp` 预设表；`ShanhaiTruck.cpp` 道路/植被 |
| 9 | 场景构建缓存/去重（EnterMenu 不先建山路；同场景复用 Stage；切换只 Reset/切可见性） | 中（卡顿/1% low；稳态 avg 影响小） | 中–高（状态/引用/GC 回归） | `ShanhaiGameMode.cpp` 596–623、625–655、445–460、733–776；`ShanhaiTruck.cpp` 54–146、940–959；`ShanhaiCanal.cpp` 227–305 |
| 10 | 车流小优化：缓存 Scale、车流合并/实例化（可选）、关阴影 | 低 | 低 | `ShanhaiTruck.cpp` `UpdateTraffic` 1054–1099、`BuildTraffic` 966–1052 |
| 11 | `RefreshUi`/Slate HUD 每帧字符串缓存与重绘收敛 | 低–中（CPU bound 才有感） | 低 | `ShanhaiGameMode.cpp` 1202–1418；`ShanhaiUI.cpp` `OnPaint` |
| 12 | TAA→TSR 评估（配合 80%/67% 上采样）+ 修正 README TSR 表述 | 画质（不直接涨 FPS；可能略降） | 中（TSR 开销/闪烁/显存，需重拍） | `DefaultEngine.ini` 18；`ShanhaiBench.cpp` AA pin；README |

### 5.2 逐条说明

#### 1) 显式三档预设 + 默认接入（最高优先，已完成工具、待接入）

- **现状问题**：不设档时引擎默认 Epic（10 级联）；项目既没有设置菜单（M3.3）也没有 ini 覆盖。`FShanhaiBench::ApplyPreset` 已把三档映射到真实 UE 5.9 组与显式 CSM 值（见 `PERF_BENCH.md` §4）。
- **做法**：① 合并后接 bench 实跑，量化 High/Medium/Low 差异；② 把 `ApplyPreset` 的档位映射接到游戏默认/设置：在 `StartMode/StartHighway/StartCity/StartContract` 之后（或 `ApplyMood` 之后）按 `Career`/设置项调用 `Bench.ApplyPreset(World, Quality)`；③ 若要默认档在启动即生效（包括菜单/车库），可在 `BeginPlay` / `InitEnvironmentActors` 末尾应用（注意 `ApplyMood` 改动的是灯光/雾，不覆盖画质 cvar，互不影响）；④ 未来设置 UI（M3.3）写 `UGameUserSettings`/`Saved` 并调用 `ApplyPreset`。
- **风险**：低（视觉变化可控；Low 关阴影、67% 分辨率、Skylight 0.8× 是明显降级；用截图确认）。**不要**把 ReflectionQuality/ FoliageQuality 当有效档位（§3.4）。
- **验证**：`PERF_BENCH.md` 三档结果 + 各档截图（尤其 Low）；`[Shanhai][Bench] PRESET ...` 日志无 rejected。

#### 2) 关闭小物体/无效动态阴影（低成本、先做）

- **依据**：`MakeProc` 543 默认 `SetCastShadow(true)`；`ScatterTruckTrees` 415 对所有 HISM（含 850 草、200 花、90 灌木、30 芦苇）无条件开阴影；`BuildTraffic` 1047 给 8–12 辆车开阴影；`TruckRoad`/`TruckShoulders`/`TruckTerrain` 未设 `bNoShadow`；`CanalBanks`/`CanalQuayFurniture` 也未设。运河的草/花/芦苇已经是 false，公路没有。
- **做法**：
  - `ScatterTruckTrees`: `Hism->SetCastShadow(bBig || Sp.Group 含 "shrub" || Sp.Group 含 "rock")`，或把 `Species` 加 `bool bShadow` 字段（草/花/芦苇 false；建议灌木/岩石视视觉测试）；同时 `MakeHism(Group, ..., bShadow)` 传对参数，去掉 415 的无条件 true。**保留** 松/杉/樟/枫/银杏的树影（近景树影对画面重要，High 保留）。
  - `BuildTruckRoad`: 在 `FShanhaiMeshBuf Buf;` 后设 `Buf.bNoShadow = true;`（TruckRoad/TruckShoulders；地形可视测试决定），或 `MakeProc` 后 `SetCastShadow(false)`。`TruckMarkings` 已关；`Rail.bNoShadow=false` 保留护栏影（或 Medium/Low 关）。
  - `BuildTraffic`: 1047 改 `Proc->SetCastShadow(false)`（或仅在 High 且可评估近车）；12 个车影在 50m 外几乎不可辨。
  - `MakeProc` 增加 `bool bShadow = false` 参数（默认关），需要阴影的调用点显式传 true（改动多但更安全）；或只在调用点补 `SetCastShadow(false)`（改动小）。建议后者先上。
  - `CanalBanks`（墙/步道/田）与 `CanalQuayFurniture` 的石栏/石阶是否投影实拍判断（石栏影对古镇氛围有帮助，可保留 High）。
- **收益**：估计中–高（削减 CSM pass 的 draw 数量与顶点；公路篇最明显）。**风险**：低（草影几乎不可见；车影缺失需实拍确认；路面/田不投影可能少了细节但可接受）。
- **验证**：同机同档 A/B bench；`stat RHI` 看 triangles/draw calls；截图对比（尤其公路黄昏长影与运河）。

#### 3) 三桥 HISM / 合批（702 组件 → 约 30 或 3–12）

- **依据**：三桥 702 个 `UStaticMeshComponent`（`AddGroupTo` 对 30 种 `BR_*` kit 部件按实例逐件生成）；`ShanhaiAssets.generated.inl`：Tongji 226、Yanyu 198、Hongqiao 278。组件数与 draw call 同级（每件 ≥1 次；阴影再乘级联）。这是运河场景最大的 CPU 提交/场景代理开销来源。
- **方案 A（推荐，先做）— HISM 实例化**：三桥由 30 种 kit 部件重复拼装；为每个 kit 部件（`BR_*`，材质各自）建 1 个 `UHierarchicalInstancedStaticMeshComponent`，把三座桥里该部件的所有实例变换（世界/桥根相对）加进去。`AddGroupTo` 的 702 组件 → ≤30 个 HISM 组件（每个部件 1 个，实例数合计 702）；绘制调用从 ~702 降到 ≤30（加阴影 pass 同样减少）。需要：`build_bridges.py` 在生成时导出「每个 kit 部件 × 每座桥」的变换清单（或运行时从 GLB 子节点/现有桥场景的组件变换导出）；或者更简单——运行时先按 `AddGroupTo` 建出各桥（每座桥 226/198/278 个组件），再按 mesh 分组收集 `GetRelativeTransform` 到 HISM 并销毁原组件（工程上可行但首次仍需构造 702 组件，后续可缓存 HISM；不推荐长期）。**更干净**：离线在 Blender 里把每座桥按「相同 kit mesh 的实例」导出为 ISM 实例清单（位置/旋转/缩放），UE 侧按部件建 HISM。注意保持 `AddGroupTo` 的坐标：桥根 `MakeGroup` 的 `FRotator(0, F.Yaw, 0)` + 位置（`CanalStageS` 处，z=0）；HISM 若挂在 `StageRoot` 下，实例变换用世界/桥根变换合成（cm 单位、yaw 弧度/度注意）。
- **方案 B（备选）— 离线合并**：在 Blender `bridges` 构建脚本里按材质把每座桥合并成 1–5 个网格（保留材质/UV/法线），重新导出/导入 → 3 桥共 3–15 个 `StaticMeshComponent`（若每桥 1 材质合并为 1，则 3 个组件；多材质 3–5）。需要改 `import_assets.py`/生成的注册表/`ShanhaiAssets.generated.inl`（自动生成）与 `ShanhaiCanal.cpp` 的桥组名（或保持同名组内含合并后的少量 mesh，让 `AddGroupTo` 自然只生成少量组件——**最小代码改动**：只要重新导出后的 `bridge/TongjiBridge` 组只有 1–5 个 mesh，`AddGroupTo` 自动变成 1–5 个组件）。缺点：失去可编辑性/单件剔除粒度（但桥整体永远在视野里，问题不大），阴影与材质合并需验证；视觉/碰撞（无碰撞）不变。
- **风险**：中（合批后阴影/材质/法线/UV/贴图/LOD 需验证；Blender 导出与导入脚本需同步；`ShanhaiAssets.generated.inl` 自动生成，别手改漏）。建议先做方案 A 的离线实例清单或方案 B 的合并导出，在截图与 bench 上确认。
- **验证**：`stat RHI` draw calls/组件数（目标 702 → ≤30/≤15）；运河 High 的 Game/GPU 时间与 avgFPS 提升；截图（桥体细节、阴影、桥匾、瓦面、栏杆、灯光件）。

#### 4) 公路篇植被：先实测，再 LOD/减量/真密度档 + 关小植被阴影

- **依据**：§4.3：松 150×9,811 = 1.47M、香樟 105×7,225 = 0.76M、杉 70×6,186 = 0.43M……上限 3.18M，占公路场景绝大部分三角形；所有 HISM 都投影（415 行）；无 LOD；`sg.FoliageQuality` 包装为空操作。`ScatterTruckTrees` 的 TryPlace 还允许 72% 沿路/28% 全图随机，实际数量待实测。
- **做法**：
  1. 先看 bench 的 `stat RHI` triangles 与各档 FPS：若公路 High 受顶点/阴影影响大 → 优先处理。
  2. **立即可做**：关小植被阴影（见 #2）；HISM `SetCullDistances(Start, End)`（如灌木/花/草 3000/6000 cm，树 12000/20000 cm；具体值实拍调；注意 HISM 的 `InstanceStartCullDistance/InstanceEndCullDistance` 默认 0 = 不剔除）→ 降低远景草与灌木实例。
  3. **真正可用的密度档**：`sg.FoliageQuality` 在 UE 5.9 空转 → 要给三档减植被，需在 `ScatterTruckTrees` / `ScatterCanalGreenery` 读一个「当前档位」（由 `ApplyPreset` 设置，如 `r.Shanhai.FoliageDensity` 自定义 cvar 或用 `FShanhaiBench` 暴露的静态当前档 / `UGameUserSettings`）来决定草丛/野花/灌木/远树的 Count 或跳过 AddInstance；或按档用不同的 `HISM` 实例剔除距离。**不要**只设 `sg.FoliageQuality` 期望生效。
  4. **LOD**：给 pine/camphor/fir 等做 1–2 级 LOD（离线减面 30–50%/10% + 保留轮廓/alpha 卡），导入时放进 StaticMesh 的 LOD 槽；或替换远景树屏为低模面片；`r.ViewDistanceScale` 结合 cull distance 工作。资产 REPORT 里「如需压缩优先减半 fir/pine 卡片数」可作减面参考。
  5. 降低单棵预算：松/樟/柳 9.8k/7.2k/7.4k → 6k 左右可省 ~30% 顶点（但要重导+视觉验证）；作为最后的杠杆。
- **收益**：高（若上限成立；公路篇从 3.18M 降一半以上）；**风险**：中（远景树屏/公路林带观感、LOD 重导流程、密度档需实拍）。
- **验证**：公路 High/Medium/Low bench + 截图；`stat RHI` triangles；确保远景不露空、树屏仍封住世界边缘（公路/运河两端）。

#### 5) 建筑/船 LOD + 距离剔除 + 同 archetype HISM（100→≤25）

- **依据**：20 栋建筑 100 组件 / 1.405M tris（无 LOD、无 CullDistance；宝塔 107k、House_D 79k、House_C 76k、Tea 74.5k、B 68.7k、Dock 52.7k、A 49.6k）；枫桥号 154 组件 / 558k tris（外 315k/内 242k；仅外或内显示）；船/建筑都 `AddGroupTo(..., true)` 投影。
- **做法**：
  1. **LOD**（收益最大）：给 7 个 `arch_ex/*` 与 `ship/boat`、`ship/wheelhouse` 生成 LOD1/LOD2（Blender `decimate`/简化，保留轮廓与主要材质/UV），导入时启用自动 LOD；或在 UE 导入后生成 LOD。远景/中景自动换低模（宝塔、茶肆尤其）。需要 `import_assets.py` 的 LOD 处理与重新导入/测试。
  2. **按 archetype 实例化**：House_A×4、B×4、C×5、D×4 分布在不同位置/朝向；每栋目前 5 个组件。可为每个 archetype 的 5 个子网格各建 1 个 HISM，把 4–5 个实例的变换加入 → 4×5=20 个 HISM 组件替代 100 个 StaticMeshComponent（外加 Tea/Pagoda/DockGate 15 个）→ 约 35 组件；条件是同一 archetype 共用完全相同的网格、只有位置/朝向差（源码里 `JitterDeg` 仅 yaw，scale=1）→ 可行。相比三桥收益小（100→~35 组件），但仍是净减。
  3. **距离剔除**：对离主航线较远的建筑/道具/宝塔设置 `SetCullDistances`/`MaxDrawDistance`（需保证在追尾/近景/第一人称镜头中不消失；用截图验证航线全段）；或按档位缩短远距。
  4. **船**: 外/内装饰小件（灯笼、缆绳、桶、救生圈、窗棂等 71/83 件）按材质/相近合并或 HISM 化；`KIT_Roof_*`、`KIT_Hull` 等大件保留；`WH_*` 内饰仅第一人称可见（但 83 个组件都创建了）。船体 315k/242k tris 本身也可 LOD。
- **收益**：中–高（顶点/阴影/提交；运河 High）；**风险**：中（LOD 画面/导入流程、HISM 光照与实例裁剪、位置误差→穿插）。
- **验证**：运河 bench + 截图（近景/第一人称/追尾/结算）；`stat RHI`；检查无悬空/错位/材质丢失/LOD 跳变。

#### 6) 第一人称后视镜降频/降分辨率/减 ShowFlags（仅 FP；默认 bench 不含）

- **依据**：§4.6：`UpdateTruckMirrors` 每帧 2×`CaptureScene()`（512×384，`SCS_FinalColorLDR`，FOV 58，默认 ShowFlags 全开 → 2 次全场景重绘 + 阴影）；`bCaptureEveryFrame=false` 已关自动，但手动每帧调用。
- **做法**：
  1. **降频**：每 2 帧捕捉一次（或左右交替每帧只捕 1 个 → 每个镜 30 Hz），用 `GFrameCounter % 2` 或累计时间；镜面材质保持上一帧 RT。最好在 `UpdateTruckMirrors` 内做（`UpdateTruckCamera` 仍每帧调它）；Avoid 同时改 `Auto` 的帧率逻辑。
  2. **降分辨率**：`InitAutoFormat(512, 384)` → `384×288` 或 `256×192`（镜面在 1080p HUD 上只占约 16% 宽的小 pod，512 已偏大）；改 RT 尺寸 + 保持 `M_MirrorScreen` 采样 UV 自动适配。
  3. **减内容**：`ShowFlags.SetDynamicShadows(false)`（镜面里车/树影几乎看不出）、`SetFog(false)`/`SetBloom(false)`/`SetAmbientOcclusion(false)` 等（按 `SCS_FinalColorLDR` 需要的 flag 实拍）；对镜面可隐藏 HISM 草/花等小植被（`HiddenActors` 或 `ShowOnlyActors` 太激进不建议）；`bAlwaysPersistRenderingState=true` 可留。
  4. 可选：仅在速度/转向变化大时更新镜面（风险：倒车/靠台时延迟）——不推荐首轮。
- **收益**：中（仅第一人称；2 个场景 pass）；**风险**：低–中（镜面模糊/延迟/边缘锯齿；实拍 cockpit 图确认）。**默认 bench 追尾不含此项**；用 `highway-fp` 可选场景或 `-ShanhaiScript=cockpit` 前后对比。
- **验证**：`highway-fp` / 运河 FP 场景的 avgFps/p99；`cockpit` 截图与镜面内容；注意别把 `bCaptureOnMovement` 改成 true（会重复捕获）。

#### 7) SkyLight 实时捕获 → 静态捕获 + 天气切换 Recapture

- **依据**：`InitEnvironmentActors` 266 `SL->SetRealTimeCaptureEnabled(true)`；太阳/天气（`ApplyMood`/`ApplyWeather`）在场景内是固定值，只有切换天气/进入不同场景时才变。实时捕获每帧为天光/反射重渲天空（具体收益需 A/B 实测）。
- **做法**：`SetRealTimeCaptureEnabled(false)`，并在 `ApplyMood()` 与 `ApplyWeather()` 末尾（太阳/天空/雾参数改完后）调用 `SL->RecaptureSky()`（`USkyLightComponent` API；或在 `ApplyMood` 后统一一次）。`W`/`T` 切天气、车库切天气、开始/切换场景都会经过 `ApplyMood` → 覆盖。注意 `ApplyWeather(Weather, Mood)` 被 `ApplyMood` 内部调用（当 `Career.Weather != 0`），`RecaptureSky` 放两处末尾要避免重复/顺序问题（放 `ApplyMood` 末尾即可覆盖全部入口；若外部直接调 `ApplyWeather`（`CycleWeather` → `ApplyMood`；`weather` 脚本直接 `ApplyMood`）也没问题）。实拍确认天光/阴影亮度、镜面/水面高光没有明显变化。
- **收益**：中（待测；如果实时捕获是大头，省一次每帧 sky pass）；**风险**：低–中（室内外天光略变、天气切换后漏捕会显得光不对；实拍各天气）。
- **验证**：天气 0/1/2/3 截图对比（车库 + 公路 + 运河）；bench 同档 A/B。

#### 8) 阴影距离/级联再按档 + A/B（与 #1 叠加）

- **依据**：`SetDynamicShadowDistanceMovableLight(16000.f)` 固定 160 m；High 用 `r.Shadow.DistanceScale 0.85`（≈136 m）、Medium 0.70（≈112 m）、Low 0.60（≈96 m，且 shadows off）。4 级联配 160 m 时近处级联分辨率可能偏粗（原 10 级联覆盖 160 m 更细腻）；High 的观感/性能权衡要用截图确认，必要时把 High 的动态阴影距离降到 12000–14000（`SetDynamicShadowDistanceMovableLight`）配合 4 级联，或 Medium 用 2 级联（当前 UE 5.9 `[ShadowQuality@1]` 给的是 1 级联；若 Medium 画面太硬，可显式 `r.Shadow.CSM.MaxCascades 2` 并实测）。
- **做法**：先在 bench 下 A/B：① High 的 `r.Shadow.MaxResolution` 1024→512（当前来自组；对阴影清晰度影响 vs 收益）；② `TruckTerrain`/`HighwayMedian`/`CanalBanks`/`CanalQuayFurniture` 的阴影开/关；③ High `Cascades` 4→3、距离 16000→12000；④ 若 Medium 1 级联观感差，改 2 级联 + CSM 1024。将最终选择写进 `ApplyPreset` 预设表（保持 High/Medium/Low 文档同步）。
- **收益**：中（与 #1 叠加；不同场景可能不同）；**风险**：低–中（阴影缺失/粗糙；实拍确认）。
- **验证**：`PERF_BENCH.md` 三档 + 截图；`stat gpu` 或 bench 差值；保持预设表/文档一致。

#### 9) 场景构建缓存 / 去重（切换卡顿；稳态 FPS 影响小）

- **依据**：§4.8：`EnterMenu` 每次都 `ClearStage()+BuildTruckWorld()`；`EnterGarage` 先建山路菜单，`StartHighway/StartCity/StartContract` 再 `ClearStage()` 重建目标场景；`ReturnToMenu` 再建；`garage` 脚本 45 s ≥5 次重建；一次 `BuildTruckWorld` 约 0.2–0.3 s（打包暖缓存，§2.2）；运河/城市更重。对体感是切换黑/卡顿，对 `1% low` 若测量窗含切换会拉低（本 bench 窗不含）。
- **做法**：
  - 最小改动：`EnterGarage`/`EnterMenu(Truck)` 后若马上要进同场景则跳过重建？不可预知手动操作；更现实是**场景缓存**：保留一个 `CachedSceneKey`（Truck 山路/Highway/Coast/City/Canal）与现有 Stage 组件树；`StartMode/StartHighway/StartCoast/StartCity` 若 key 未变只 `ResetTruckSim`/切可见性/相机，不 `ClearStage`；`EnterMenu` 若已有 cached truck 背景（且非目标场景）则切到菜单/车库状态并恢复可见性（菜单镜头在 `Tick` 的 Menu 分支里设置，无场景改动）；切到不同场景时才销毁重建。需要小心：`bHighwayScene/bCoastalScene/bCityScene` 与 `BuildTruckWorld` 的差异不只是路线/道路，还包括 `BuildCoastalSea/Landmarks`、`TruckRoute`、`Truck.DropS`、车流/植被重排——必须把「场景内容参数」统一成 `SceneKey` 并重建对应路线/世界；不能只切可见性（地形/道路/植被/车流都不同）。这样缓存只对「重复进入同一场景」有效（车库→同合同→回菜单→再进同合同；`garage`/`bench` 重复任务）。跨场景仍需重建（但可避免「菜单山路」的额外一次：进游戏时不要先 `EnterMenu(Truck)` 建山路，或改为延迟到菜单真正显示时再建；自动脚本可直接起目标场景）。
  - 对 `bench`：每任务重建是故意的（干净状态）；`BUILD buildMs` 仅供观察；优化后可能选择「每场景建一次，三档复用」以减少总时长（需注意档位切换的流送/缓存差异）。
  - 更激进：异步/分帧构建、组件池、`Preload`/`LoadObject` 预热、HISM 树缓存；属于 M4.4 重构。
- **收益**：中（切换卡顿、启动/自动演示时间；稳态 FPS 影响小）；**风险**：中–高（Stage 引用、可见性、工艺状态、GC、菜单英雄机位/车库背景与场景共享；回归面大）。建议在 bench 基线之后、M4.4 做。
- **验证**：`BUILD buildMs` 前后；自动脚本（shots/highway/garage/city/coast/weather）回归截图与日志 0 Fatal；手动菜单→车库→合同→返回→切场景；测得切换帧时间（可用日志时间线或 bench 之外的计时）。

#### 10) 车流小优化（低收益）

- **依据**：§4.5：不是每帧重建，每帧只 Transform；12（高速）/8（其他）个 ProceduralMesh + 阴影。
- **做法**：① `BuildTraffic` 时把 `Scale` 设一次，`UpdateTraffic` 去掉每帧 `SetRelativeScale3D`（小）；② `Proc->SetCastShadow(false)`（归 #2，最有效）；③ 若 `stat scenerendering` 显示 12 个组件 draw 占比高，可把同色/同型车按材质合并或使用 HISM + per-instance 颜色（成本/复杂度高，不建议首轮）；④ 车流碰撞/避让（M3.1）会加 CPU，届时再评估。
- **收益**：低；**风险**：低。

#### 11) `RefreshUi` / Slate HUD 缓存（CPU 小项）

- **依据**：§4.9：`RefreshUi` 每帧十多个 `FString::Printf`、`Ui.StageDone`/`Hint` 等反复重建；`SShanhaiOverlay::OnPaint` 全量重绘 HUD。`garage`/菜单的 Slate 也重；但 bench 播的是 Playing HUD。
- **做法**：① `RefreshUi` 里按值缓存（速度取整、剩余米数取整、挡位、提示枚举），只有变化才重格式化；`Playing` 的静态文案（`InteractText`、`ViewName`、`Hint` 分支）按枚举缓存；② `SShanhaiOverlay::OnPaint` 检查是否每帧 new 圆角 brush/字体测量；能用成员缓存就缓存；③ `UpdateAudio` 里音量/音高平滑值变化小，可按阈值更新。
- **收益**：低–中（CPU bound 或 i3 上才明显）；**风险**：低（UI 文案/刷新滞后需回归；自动脚本截图对比）。先 `stat unit`/`stat slate` 看 Game 时间占比再投入。

#### 12) TAA → TSR 评估 + 修正 README 表述（画质/正确性）

- **依据**：§3.3/§0：项目 `r.AntiAliasingMethod=2` = **TAA**，README 写 TSR 是错的；UE 5.9 默认 4=TSR。TAA 在 80%/67% 屏占比下上采样较糊/易闪，而 TSR 是新默认、专为浮动分辨率设计。
- **做法**：① 先改 README 的表述为「当前 TAA（`r.AntiAliasingMethod=2`）；TSR 为可选优化（需改 4 并重测）」；② M4.2 做 A/B：`r.AntiAliasingMethod=4`（TSR）+ `sg.AntiAliasingQuality` 2/1/0（`r.TSR.History.ScreenPercentage` 100、History.UpdateQuality 2/1/0、`r.TSR.ShadingRejection.Flickering` 等）对比 TAA 在 High 100%、Medium 80%、Low 67% 的清晰度/闪烁/帧时；③ 若选 TSR，修改 `DefaultEngine.ini` 与 `ShanhaiBench.cpp` 的 pin（`r.AntiAliasingMethod 4`），并更新预设表/文档/截图；④ 注意 TSR 的额外 GPU/显存成本，在 3050 上未必比 TAA 快，实测为准。
- **收益**：画质/上采样（不直接涨 FPS，可能略降）；**风险**：中（TSR 重影/闪烁/显存/开销，需要多场景实拍与 bench）。

### 5.2 建议实施顺序（合并城市之后）

1. **基线**：接 `bench` → 冒烟 → 正式两轮 + `stat unit`/`stat RHI`/`stat gpu` → 填 `PERF_BENCH.md` §8；确认 High/Medium/Low 现状与门槛差距。
2. **低风险先做**：#2（关小阴影）、#1 默认档接入（如果决定让游戏也走 High，注意设置 UI 未做时可先只在 bench 与自动演示中启用，或改 ini 默认档为 High 并记录）；复测。
3. **最大头**：#3 三桥（先离线合并/HISM 方案验证）+ #4 公路植被（按实测决定减量/LOD/密度）+ #5 建筑/船 LOD；每项单独 A/B。
4. **第一人称 & 细项**：#6 后视镜（用 `highway-fp` 前后测）、#7 SkyLight、#8 阴影再平衡、#10/#11 小项；#12 TSR 评估穿插在画质/截图阶段。
5. **切换卡顿**：#9（可与 M4.4 重构合并）。
6. 每轮结束：更新 `PERF_BENCH.md` §8、本文「现状」数字、README（TSR/公路更轻/正式基准条目）、ROADMAP M4.1/M4.2 勾选与工作日志；保留日志/CSV 在 `artifacts/`（不入库，按约定清理）。

---

## 6. 附录：计算依据与限制

### 6.1 三角面/组件数来源

- 三桥：`tools/blender/bridges/REPORT.md`（「三桥 38.8k / 74.1k / 67.0k tris」）；组件数 = `ShanhaiAssets.generated.inl` 中 `bridge/Hongqiao` 278、`bridge/TongjiBridge` 226、`bridge/YanyuBridge` 198。
- 建筑：`tools/blender/architecture/REPORT.md` 表（A 49,637；B 68,698；C 76,134；D 79,058；Tea 74,476；Pagoda 107,443；Dock 52,675）；实例数 = `ShanhaiCanal.cpp` `GCanalBuildings[]`（A×4、B×4、C×5、D×4、Tea×1、Pagoda×1、DockGate×1）。
- 船：`tools/blender/ship-exterior/REPORT.md`（boat 315,407 tris / 71 mesh nodes）；`tools/blender/ship-interior/REPORT.md`（wheelhouse 242,478）；组件数 = 注册表 `ship/boat` 71、`ship/wheelhouse` 83、`ship/sampan` 6（经 Skip 规则核对：外 71、内 83、合计 154）。
- 车：`tools/blender/truck-exterior/REPORT.md`（tractor 69,342；trailer 63,744）；`tools/blender/truck-interior/REPORT.md`（cab_interior 215,796）；组件数 = 注册表 24/23/36 经 Skip 规则（tractor 24、trailer 23、cab 25）。
- 物流园：`tools/blender/logistics/REPORT.md`（ColdChainWarehouse 20,268；YunlingDepot 14,618）；注册表 79/47。
- 植被：`tools/blender/vegetation/REPORT.md` 品种表（松 9,811、杉 6,186、枫 5,316、银杏 6,600、樟 7,225、柳 7,373、竹 6,498、灌木 1,236、草 96、芦苇 324、花 108、石 1,920）；株数 = `ShanhaiTruck.cpp` `Species[]` 398–409 与 `ScatterCanalGreenery` 630–834 的 Count。
- 程序化顶点：按 `FShanhaiMeshBuf::AddQuad` = 4 顶点/2 三角、`AddBox` = 6 quad = 24 顶点/12 三角、`AddStrip/AddVerticalWall` 每段 1 quad，结合各函数循环步长/列数/路线长度（控制点折线：山路 1,525 m、高速 1,520 m、海岸 892 m；运河 README 约 0.66 km）估算；**为量级估算，非精确统计**。
- 默认档位/枚举：本机 `C:\Users\zunff\Epic Games\UE_5.9\Engine\Config\BaseScalability.ini`、`Engine\Source\Runtime\Engine\Private\Scalability.cpp` / `SceneView.cpp` / `UnrealEngine.cpp` / `GameUserSettings.cpp`、`Engine\Source\Runtime\Renderer\Private\ShadowRendering.cpp`；打包日志（本机 `artifacts/package/Windows/Shanhai/Saved/Logs/Shanhai.log`，`artifacts/` 不入库）。

### 6.2 估算的不确定性

- 植被「目标株数」≠ 实际放置数（拒绝采样）；HISM 三角面上限是保守上限，须以 `stat RHI` 实测。
- README 的「建筑 ≈1.28M」与按最新 REPORT 加的 1.405M 有差异（旧估/重导前后）；以 REPORT 为准，实机 `stat RHI` 为准。
- 车流每辆盒数/三角面为源码 `AddBox` 数目的近似（轿车 13、厢式 14）；其成本量级（≈0.16k tris/辆）不影响结论。
- `garage` 日志的 29.4 fps 是帧号/时间戳事后估算（含截图回读与 5 次重建、可能非前台）；**不是**正式基线；正式结果只认 `[Shanhai][Bench]`。
- 场景构建耗时（约 0.33 s 含 BeginPlay 的全部初始化）不是纯 `BuildTruckWorld` 计时；`BUILD buildMs` 接入后可精确。
- 城市（M2.3）未计；合并后需要把新场景的组件/三角面/HISM/光源写进本文件并重跑 bench。
- 本轮未构建、未运行 UE；`FShanhaiBench` 首次加入模块尚未编译验证（`PERF_BENCH.md` §7.5 的冒烟会覆盖）。
