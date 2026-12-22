# M5 天气 / 昼夜 / 雨刷 / 积水（weather-time）实现与验收说明

> 规格来源：`docs/M5_SPEC.md` §5。负责 agent：`weather-time`。本文件记录接口、模型、资源、调试方式、自动脚本与实测结果；最终数字以 `artifacts/ue/weather-*.log` 为准。

## 1. 交付文件

| 文件 | 作用 |
| --- | --- |
| `unreal/Source/Shanhai/ShanhaiWeather.h` | 纯模型数据结构/函数声明 + `FShanhaiWeatherRuntime` 运行时声明 |
| `unreal/Source/Shanhai/ShanhaiWeather.cpp` | 1:12 时钟→太阳/天光/雾/后处理/夜景灯光；确定性每日天气表；雨丝粒子、湿路/积水材质切换、驾驶室玻璃雨痕+雨刷、世界点光源/窗灯昼夜、SSR 开关、控制台调试命令 |
| `unreal/Source/Shanhai/ShanhaiAuto.cpp` | `-ShanhaiScript=weather` 自动脚本（纯模型自检 + 12 组时段×天气实拍 + 驾驶室雨刷/玻璃 + 湿路近景 + 断言）；`bench` 固定 16:30 晴以保持与 M4 基线可比 |
| `unreal/Source/Shanhai/ShanhaiGameMode.h/.cpp` | `Weather` 成员、Tick 末尾 `Weather.Update(...)`、HUD 标签、`T` 键切时段移除、`weather` 脚本白名单、`EndPlay` 释放；**未改** `ShanhaiWorldGen.cpp` / `ShanhaiTruck.cpp` / `ShanhaiWorldAuto.cpp` / `ShanhaiUI.cpp` |
| `unreal/art_src/make_weather_textures.py` | 生成 `puddle_mask.png` / `rain_streak.png` / `windshield_rain.png`（外部 Python+Pillow+numpy） |
| `unreal/scripts/make_weather_materials.py` | 生成 4 个材质：`M_RoadWeather`、`M_RainStreak`、`M_WindshieldRain`、`M_CityGlowWeather`（UE Python commandlet） |
| `unreal/art_src/{puddle_mask,rain_streak,windshield_rain}.png` | 已入库的程序贴图 |
| `artifacts/ue/weather-*.log`、`ue-weather-*.png` | 运行日志与 1440×900 截图（artifacts 不入库） |
| `docs/screenshots/m5-weather/m5-weather-01..16-*.png` | 归档实拍 16 张（1440×900） |
| `docs/screenshots/m5-weather/weather-run5.log`、`weather-build10.log` | 最终全绿运行日志与构建日志副本 |

**资源重建**（新机器 / 清空 Content 后；`unreal/Content` 被 gitignore）：

```powershell
$py = 'C:\Users\zunff\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe'
& $py unreal/art_src/make_weather_textures.py
# 先有 make_materials.py 的 T_M_Road_D / T_M_Road_N / T_WaterNormal，再跑天气材质：
& 'C:\Users\zunff\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe' `
  'C:\code\driver\unreal\Shanhai.uproject' -run=pythonscript `
  -script=C:/code/driver/unreal/scripts/make_weather_materials.py -unattended -nosplash -nopause
```

> 打包：`/Game/Shanhai` 在 `DirectoriesToAlwaysCook`，新材质/贴图随 Content 一起 cook。

## 2. 游戏时钟接口（与 career-company 解耦）

天气只读 `FShanhaiCareer` 的三个字段（career-company 负责推进/存档）：

| 字段 | 含义 |
| --- | --- |
| `int64 GameMinutes` | 自 Day0 00:00 起的游戏分钟；新档 07:00 = 420；1 现实分钟 = 12 游戏分钟（由 career-company 在 Tick 推进；暂停/菜单/车库/公司/市场/设置不推进） |
| `int32 WeatherSeed` | 每槽天气种子（新档 20261222） |
| `int32 WeatherMode` | `-1` 自动（种子+日期） / `0` 锁晴 / `1` 锁雨 / `2` 锁雾 |

GameMode Tick 末尾（`UpdateAudio` 之后、`RefreshUi` 之前）：

```cpp
const int64 WMinutes = WeatherDebugMinutes >= 0 ? WeatherDebugMinutes : Career.GameMinutes;
const int32 WMode    = WeatherDebugMinutes >= 0 ? WeatherDebugMode    : Career.WeatherMode;
Weather.Update(Dt, WMinutes, Career.WeatherSeed, WMode,
               State == EShanhaiState::Menu, View == EShanhaiView::First, AutoScript != EAutoScript::None);
```

- 自动脚本 / 调试：`SetWeatherDebugClock(Minutes, Mode)` / `ClearWeatherDebugClock()`（`WeatherDebugMinutes >= 0` 时冻结视觉时钟）。
- 主菜单（`State == Menu`）保留原夜间城市主视觉（21:30 晴），不随存档时钟变化；进入驾驶/车库/公司等页面后按真实时钟。
- 暂停/菜单/市场/车库：时钟不推进（career 负责）；天气仍按当前 `GameMinutes` 渲染（暂停画面不跳变）。
- `T` 键不再切时段（`ReadInput` 中已移除 `EKeys::T` 与旧 Garage 天气点击）。旧 `Career.Weather` 字段仅保留兼容，不再驱动昼夜。
- 旧 `ApplyMood/ApplyWeather/ApplyWorldMood` 保留为启动/会话切换时的兜底写入；每帧 `Weather.Update` 随后覆盖，因此旧调用点（WorldGen 的 `ApplyWorldMood`）无需改动。

## 3. 纯模型（`namespace ShanhaiWeather`，无 UObject 状态，可独立测试）

```cpp
FTimeOfDay ComputeTime(int64 GameMinutes);            // Day / MinuteOfDay / Hour / SunElevation / SunAzimuth / Night / ClockText / PeriodName
FDayPlan   BuildDayPlan(int32 Seed, int32 DayIndex);  // Kind0/1/2 + Change1Min/Change2Min + bHasSecond + Changes(1|2)
EKind      WeatherAt(int32 Seed, int64 GameMinutes);  // 自动天气
EKind      TargetKind(int32 Seed, int64 GameMinutes, int32 WeatherMode);
FState     ComputeState(int64 GameMinutes, int32 Seed, int32 WeatherMode, float RainBlend, float FogBlend);
bool       RunSelfTest(TArray<FString>& OutLines, int32 Seed); // 20+ 条 PASS/FAIL 自检
```

### 3.1 时钟 → 太阳（真实昼夜）

- 参考纬度 29.56°N（重庆/成都/西安一带），太阳正午 = 本地 12:00；Day 0 = 2026-12-22（冬至），365 天季节周期（赤纬 `δ = -23.44°·cos(2π(doy+10)/365)`）。
- 太阳高度 `sin h = sinφ·sinδ + cosφ·cosδ·cosH`，`H = (Hour-12)·15°`；方位由赤纬/高度公式给出（上午东、正午南、下午西）。
- 结果（Day 0）：07:00 太阳高度约 0°（清晨，日出），12:00 约 36°（南），17:00 约 0°（黄昏），22:00 夜晚；夏季正午可到 ~80°。
- 夜：`Night = 1 - clamp((h+6)/8, 0, 1)`（h ≤ -6° 全夜）。夜间方向光平滑切到"月亮"（高度 26°、方位 142°、冷蓝 2.3 强度），天空/雾/曝光同步转夜色；方向光始终 `AtmosphereSunLight`，天空大气随太阳高度自然变暗/变暖。

### 3.2 环境曲线（`FState` 输出）

| 字段 | 说明 |
| --- | --- |
| `SunColor/SunIntensity`、`LightEl/LightAz` | 方向光（日/月）；低角度暖橙（1.0,0.56,0.30）→ 正午近白（1.0,0.965,0.90）→ 夜蓝（0.62,0.72,1.0）；强度 正午≈12.8 / 黄昏≈8 / 夜≈2.3 |
| `SkyColor/SkyIntensity/SkyLower` | 天光（实时捕获）；1.9→2.9→3.6；雨天冷灰、雾天灰白 |
| `FogDensity/FogHeightFalloff/FogMaxOpacity/FogStartDistance/FogColor/FogDirectional` | 高度雾；晴 0.0014–0.0042、雨 0.014–0.018、雾 0.040–0.052（最大不透明度 0.975） |
| `MieScale/AerialScale` | 天空大气 Mie 散射/空气透视（雨 0.028/2.4，雾 0.055/3.2） |
| `ExposureBias/ExposureMin/Max/Bloom/Vignette/Grain/Saturation/Contrast` | 后处理；雨天压饱和/降对比/加暗角颗粒，夜间提曝光/泛光 |
| `LightFactor/Glow` | 夜景：世界点光源 0.05×（白天）→1.0×（夜/雨雾）；`M_CityGlowWeather` 窗灯/霓虹/路灯发光 0.45→1.25 |
| `Rain/RainOpacity/RainBrightness/WindshieldOpacity/Wetness` | 雨量、雨丝透明度、玻璃雨痕透明度、路面湿度（0→1） |
| `Label` | HUD 用：`"07:00 · 晴"` |

天气叠加（`RainBlend`/`FogBlend` 为平滑后的 0..1，运行时 `FInterpTo` 速度 0.8/s；自动脚本/调试 `bSnap` 直接到位）：

- **雨**：直射光 ×0.16、冷灰天光、雾密度 0.018/最大 0.90、冷色雾、曝光 +0.55、暗角 +0.12、颗粒 +0.12、饱和 0.84；路面 `Wet=1`、开 SSR（High/Medium）。
- **雾**：直射光 ×0.38、雾密度 0.052/最大 0.975/起点 260 m、灰白雾、曝光 +0.35、饱和 0.82；能见度约 100–150 m。
- 晴：基准曲线，无雨丝/无湿路/无 SSR。

### 3.3 确定性天气表（种子 + 游戏日，每天 1–2 次）

- `BuildDayPlan(seed, day)`：`Kind0`（00:00，= 前一天最终天气，**午夜不额外变化**）→ `Change1Min`（06:30–11:00 的 5 分钟格）→ `Kind1` → 可选 `Change2Min`（14:00–20:00）→ `Kind2`。`Changes = 1 或 2`，相邻两段必不同。
- 分布：晴 52% / 雨 26% / 雾 22%（对每段按种子哈希取值；`Avoid` 去重）。
- 新档 Day 0：`Kind0 = 晴` 且第一次变化 ≥ 09:00，因此 07:00 新档必为晴。
- 纯哈希 `HashSeed(seed, day, salt)`，无 `FRandomStream` 全局状态；同种子+同一天永远一致；换种子即不同。
- `WeatherAt` 逐分钟解析；`TargetKind` 在 `WeatherMode ∈ {0,1,2}` 时直接锁定。

## 4. 运行时（`FShanhaiWeatherRuntime`，GameMode 成员 `Weather`）

`Init` 懒初始化（首帧 `Weather.Update`，此时 `Stage` 已存在）；`Shutdown` 在 `EndPlay` 调用。组件 outer = `Stage`（不加入 `StageComps`，因此 `ClearStage` 换城市/重建舞台不会销毁天气组件）。

1. **太阳/天光/雾/大气/后处理**：每帧写 `SunActor / SkyActor / FogActor / AtmoActor / PostActor`（`ApplyEnvironment`）。
2. **世界点光源 + 窗灯**：每 0.5 s 扫描已建 zone 的 `Zones[i].Comps`：`WLight_*`（记录基准强度，按 `0.05+0.95·LightFactor` 缩放）、`WGlow_*`（换 `M_CityGlowWeather` MID，`Glow` 标量）、`WRoad_*`（换 `M_RoadWeather` MID，`Wet` 标量）。zone 卸载自动清理弱引用。
3. **雨丝（全视角）**：`WeatherRainMesh`（`UProceduralMeshComponent`，相机空间 1400/900/600 条 High/Med/Low），每帧在相机周围盒内下落/风偏/随相机速度反漂移并 `UpdateMeshSection_LinearColor`；`M_RainStreak`（Unlit+Translucent，`T_RainStreak` 竖向拖尾）。第一人称同样可见（在玻璃外/镜头前）。
4. **湿路 + 浅积水**：`M_RoadWeather` 以 `M_Road` 同一套沥青贴图/UV（`Wet=0` 与原路面一致）为基础：`Wet` 降低粗糙度（0.84→0.20）、压暗基色（×0.62）；`T_PuddleMask`（道路 UV 14 m 平铺）阈值化出浅积水块，积水处粗糙度 0.045、基色 ×0.52、镜面 0.5→0.92、混入 `T_WaterNormal` 涟漪法线。**SSR 策略（2026-12-22 14:30 修正）**：运行时切 `r.ReflectionMethod` 会触发 SSR shader 重编译，频繁翻转会让自动脚本在 `bCompiling` 期间停摆（`wc-nav4` 曾因此 6 分钟 0 米）。现策略：
   - **bench 与所有其它自动脚本（world/chongqing/xian/chengdu/corridor/cockpit/nav/gameplay）一律不触碰 `r.ReflectionMethod`**；干态 bench 与原基线同一渲染路径。
   - 手动游玩 / 专用 `weather` 脚本：仅 High/Medium；**首次下雨时 ON 一次**（`r.ReflectionMethod 2` + High `r.SSR.Quality 3` / Medium 2 + 半分辨率场景色），**之后整个 gameplay session 保持 ON**（不再干↔雨翻转）；回主菜单或退出时 OFF 一次。
   - 因此每个 session 最多 ON/OFF 各一次；纯干态 session 完全不改 cvar。run5 中 14:32:58 ON 一次，5 s 后 shot 02 正常产出，无编译停顿（DDC 已有 SSR shader）。
   - Low 不开 SSR（湿路仍为低粗糙度+高光+暗色积水）。
5. **第一人称玻璃雨痕 + 雨刷**：`WeatherWindshieldRain` 梯形 quad 贴在挡风玻璃内侧（truck-local X −100..100 / Z 252..316 / Y 302），`M_WindshieldRain`：流动的 `T_WindshieldRain`（水珠+流痕，2.0×1.35 平铺+向下 Panner）+ 雨刷刮净遮罩。雨刷 = `WeatherWiperPivot`（truck-local (−12, 299.5, 252)，绕 Y 轴）+ 摆臂/胶条/枢轴程序几何；周期 2.1 s（0.38 上扫 / 0.08 停 / 0.38 回扫 / 0.36 停），角度 −0.52→+1.02 rad；C++ 每帧把 `WiperDirX/Y=sin/cos(角度)` 与 `WiperCleared` 写入玻璃材质，材质在刀片射线附近（UV 空间）清除雨痕。导入的静态 `MOD_Wipers` 网格在运行时自动隐藏，避免双雨刷。
   - 挂载：`EnsureCockpitAttached()` 检测 `TruckIntGroup` 变化后重新 `AttachToComponent`；**不修改 `ShanhaiTruck.cpp`**（mirror-realism 的镜位/眼点/后视镜逻辑完全不受影响）。新写实卡车模型接入时只需保持 `TruckIntGroup` 挂点（或改 `WiperPivotX/Y/Z` 等常量重挂）。
6. **雨刷可见性**：随 `TruckIntGroup`（第一人称显示、其余隐藏）；无雨时停在静止位、玻璃层隐藏。

### 4.1 调试命令（控制台 / `-ExecCmds`）

| 命令 | 作用 |
| --- | --- |
| `ShanhaiWeather.SetTime HH:MM` | 冻结视觉时钟到该时刻（如 `18:30`） |
| `ShanhaiWeather.SetMode auto\|clear\|rain\|fog` | 锁定天气（冻结在当前时刻） |
| `ShanhaiWeather.Clear` | 清除调试覆盖，恢复 `Career.GameMinutes / Career.WeatherMode` |
| `ShanhaiWeather.Info` | 日志打印当前状态（时间/太阳/雨/雾/湿/灯/SSR/雨刷） |

设置可锁晴：把 `Career.WeatherMode` 设为 `0`（`1` 雨 / `2` 雾 / `-1` 自动）；该字段由 career-company 存档读写，设置面板接入时直接改它即可。

## 5. 自动脚本 `-ShanhaiScript=weather`

- 启动：进入重庆（复用菜单背景城，S=120 解放碑），`View=Chase`；`-ShanhaiQuality=high`。
- Step 0：`ShanhaiWeather::RunSelfTest`（时间曲线/确定性/每日变化数/午夜不跳变/天气分布/锁模式/环境曲线/颜色/平滑度）逐条 `[Weather][SelfTest] PASS|FAIL`。
- 12 组实拍：`07:00 / 12:00 / 17:00 / 21:30` × `晴 / 雨 / 雾` → `m5-weather-01..12-<time>-<kind>.png`；每组等待 4.2–5.0 s 稳定后截图，并断言 `Kind` 正确、雨时 `Wet>0.9` 且雨丝可见、雾时雾密度>0.03、晴时无雨无湿。
- 驾驶室：17:10（蓝调时刻，路灯已亮、环境仍可读）雨 `View=First` → `m5-weather-13/14-cockpit-rain-wiper-{a,b}.png`（两相位），断言玻璃层可见、雨刷可见、扫动计数>0、两帧角度差>0.04；12:00 雨 → `m5-weather-15-cockpit-rain-noon.png`。
- 湿路近景：17:10 雨 `View=Close` → `m5-weather-16-wet-road-close.png`。
- 汇总 `[Weather][Assert] integration`（roadMats/glowMats/worldLights/rainDrops/SSR）与 `[Weather][Assert] final ... ALL PASS|HAS FAILURES`。

## 6. 性能策略与风险

- 干态（bench 固定 16:30 晴）：仅新增每帧太阳/天光/雾/后处理参数写入 + 每 0.5 s 一次 zone 组件扫描；`r.ReflectionMethod` 保持 0；无雨丝、无玻璃层（隐藏）。**与 M4 基线同一渲染路径**。
- 雨态：1400 条（High）半透明细长 quad（约 5600 顶点/帧 CPU 更新）+ SSR（High 3 / Medium 2，半分辨率）+ 湿路材质多几次贴图采样。SSR 是最大成本项；Low 关闭 SSR 只保留高光/暗色湿路。bench 若需要测雨态，可用 `-ExecCmds="ShanhaiWeather.SetMode rain"` 之类的调试入口（或后续加 `-ShanhaiWeatherBench=rain`）；本次验收以干态 bench + 雨态目视/帧时记录为准。
- 雨丝/玻璃为 Translucent，排序：雨丝 priority 50、玻璃 40；不会遮挡 HUD（Slate 覆盖层）。
- 风险：`r.ReflectionMethod` 运行时切换在 UE 5.9 验证有效（probe：`r.ReflectionMethod 0→2` 成功）；若未来引擎把它标成 ReadOnly，湿路退化为仅直接高光+暗色反光（不影响其它系统）。
- 风险：世界高程（world-nav-core）落地后，路面材质仍贴路面网格（UV/世界位置无关），雨丝/灯光随相机与 zone 组件位置自动跟随；无需额外改动。若后续改为按地表 Z 放粒子/水花，可用 `ShanhaiWorld::WorldZAt`。
- 已知未做（规格允许）：实体积水物理、车身流挂、车轮水花；雨声/雷声；玻璃刮水器物理模拟（为确定性角度曲线）。

## 7. 未改文件 / 给 UI 线的 HUD 需求

- **未改** `ShanhaiUI.cpp`、`ShanhaiWorldGen.cpp`、`ShanhaiTruck.cpp`、`ShanhaiWorldAuto.cpp`。
- 已写入的 HUD 字段：`Ui.WorldWeatherLabel`、`Ui.WeatherName`、`ModeTag`/`WorldJourneyLabel` 的 `WeatherNow` → 统一为 `Weather.HudLabel()`（如 `07:00 · 晴`）。
- 建议 UI 线后续：① 主驾驶 HUD 用 `GetWeather().GetState()`（`Time.PeriodName` / `ClockText` / `Kind` / `Label` / `SunElevation` / `Rain` / `Wetness`）画一个时钟+天气 pill；② 旧 Garage 的 `"时段 · %s  T"` 文案去掉 `T` 提示（T 已不切时段）；③ 设置面板加"天气：自动 / 锁晴 / 锁雨 / 锁雾"（写 `Career.WeatherMode`），并显示当前游戏时间。

## 8. 最终实测结果（2026-12-22 14:32–14:34，`weather-run5.log`）

> **回归复跑（最终 DLL 15:48:31，`weather-run6.log`，15:54:19–15:56:04）**：在 world-nav / truck-visual / career / UI 等全部最终改动合入后的 DLL 上重跑 `-ShanhaiScript=weather -ShanhaiQuality=high`，结果再次 **ALL PASS**：`shots=16 fatal=0 errors=0`、27/27 自检 PASS、12 组时段×天气全部 `ok=1`、cockpit `glass=1 wiperRig=1 sweeps=2 angleA=1.02 angleB=0.45 moved=1 -> PASS`、integration `roadMats=1 glowMats=1 worldLights=37 rainDrops=1400 ssr=1 -> PASS`、`final: fails=0 quality=0 -> ALL PASS`；SSR 仅首次下雨 ON 一次。`docs/screenshots/m5-weather/` 的 16 张图已用 run6（最终 DLL）覆盖，日志同时保留 `weather-run5.log` 与 `weather-run6.log`。

- 构建：`weather-build10.log`（仅重编 `ShanhaiWeather.cpp`，16 s，`BUILD EXIT=0`）；构建前的 DLL 已含 `Init` 修复（`weather-build9`，14:01–14:03，`[7/12] ShanhaiWeather.cpp`、`[2/12] ShanhaiAuto.cpp`、`[4/12] ShanhaiGameMode.cpp`）。
- 运行：`UnrealEditor.exe -game -windowed -ResX=1440 -ResY=900 -ShanhaiScript=weather -ShanhaiQuality=high`；14:32:37 首帧 → 14:34:18 最后一张（**101 s**，含 16 张截图与 27 项纯模型自检）；`fatal=0 otherErrorLines=0 shots=16`；退出时释放 SSR。
- 日志摘要（原文见 `docs/screenshots/m5-weather/weather-run5.log`）：

```text
[Weather] runtime init: rainDrops=1400 quality=0 materials(rain=1 glass=1)
[Weather] hid static wiper mesh MOD_Wipers (animated wiper active)
[Weather][SelfTest] PASS (27 checks) seed=20261222
[Weather][Shot] 01 0700-dawn clear ok=1 | time=07:00 period=清晨 kind=晴 sunEl=0.6 az=117.6 night=0.18 | ... wet=0.00 ... drops=1400 roadMats=1 glowMats=1 lights=37 | SSR=0
[Weather] SSR ON (r.ReflectionMethod=2)                       # 仅首次下雨 ON 一次
[Weather][Shot] 02 0700-dawn rain  ok=1 | time=07:00 ... kind=雨 ... wet=1.00 lightF=0.64 ... | drops=1400 ... | SSR=1 ... rainVis=1
[Weather][Shot] 03 0700-dawn fog   ok=1 | kind=雾 fog=1.00 ... lightF=0.23 ...
[Weather][Shot] 04 1200-noon clear ok=1 | sunEl=37.0 az=180.0 night=0.00 ...
[Weather][Shot] 05 1200-noon rain  ok=1 | kind=雨 wet=1.00 ... rainVis=1
[Weather][Shot] 06 1200-noon fog   ok=1 | kind=雾
[Weather][Shot] 07 1700-dusk clear ok=1 | sunEl=0.6 az=242.4 night=0.18
[Weather][Shot] 08 1700-dusk rain  ok=1 | kind=雨 wet=1.00 ... rainVis=1
[Weather][Shot] 09 1700-dusk fog   ok=1 | kind=雾
[Weather][Shot] 10 2130-night clear ok=1 | sunEl=-56.0 night=1.00 lightF=1.00 glow=1.25
[Weather][Shot] 11 2130-night rain  ok=1 | kind=雨 wet=1.00 ... rainVis=1
[Weather][Shot] 12 2130-night fog   ok=1 | kind=雾
[Weather][Shot] 13 cockpit-rain-wiper-a | time=17:10 ... kind=雨 ... wiperAngle=1.02 sweeps=3 glass=1 rainVis=1
[Weather][Shot] 14 cockpit-rain-wiper-b | ... wiperAngle=0.52 sweeps=3 glass=1 rainVis=1
[Weather][Assert] cockpit rain: glass=1 wiperRig=1 sweeps=3 angleA=1.02 angleB=0.52 moved=1 -> PASS
[Weather][Shot] 15 cockpit-rain-noon | time=12:00 ... kind=雨 ... glass=1 rainVis=1
[Weather][Shot] 16 wet-road-close | time=17:10 ... kind=雨 ... wet=1.00 rainVis=1
[Weather][Assert] integration: roadMats=1 glowMats=1 worldLights=37 rainDrops=1400 ssr=1 -> PASS
[Weather][Assert] final: fails=0 quality=0 -> ALL PASS
```

- 16 张实拍（`docs/screenshots/m5-weather/`，1440×900）：
  1. `m5-weather-01-0700-dawn-clear.png` — 07:00 清晨 晴（暖色低阳、长影、路灯/窗灯熄灭）
  2. `m5-weather-02-0700-dawn-rain.png` — 07:00 清晨 雨（湿路+积水反光、冷灰雾、雨丝）
  3. `m5-weather-03-0700-dawn-fog.png` — 07:00 清晨 雾
  4. `m5-weather-04-1200-noon-clear.png` — 12:00 正午 晴（高阳 37°、短影、蓝天）
  5. `m5-weather-05-1200-noon-rain.png` — 12:00 正午 雨（SSR 积水倒影、湿路、雨丝、路灯 0.64）
  6. `m5-weather-06-1200-noon-fog.png` — 12:00 正午 雾（能见度下降）
  7. `m5-weather-07-1700-dusk-clear.png` — 17:00 黄昏 晴（橙色低阳）
  8. `m5-weather-08-1700-dusk-rain.png` — 17:00 黄昏 雨
  9. `m5-weather-09-1700-dusk-fog.png` — 17:00 黄昏 雾
  10. `m5-weather-10-2130-night-clear.png` — 21:30 夜晚 晴（月光蓝、路灯/发光窗 1.25、曝光提升）
  11. `m5-weather-11-2130-night-rain.png` — 21:30 夜晚 雨（雨丝+湿路反光+路灯）
  12. `m5-weather-12-2130-night-fog.png` — 21:30 夜晚 雾
  13. `m5-weather-13-cockpit-rain-wiper-a.png` — 第一人称 17:10 雨，雨刷相位 A（+1.02 rad）
  14. `m5-weather-14-cockpit-rain-wiper-b.png` — 第一人称 17:10 雨，雨刷相位 B（+0.52 rad）
  15. `m5-weather-15-cockpit-rain-noon.png` — 第一人称 12:00 雨（白天玻璃雨痕+雨刷）
  16. `m5-weather-16-wet-road-close.png` — 17:10 雨 侧后近景（湿路/积水/雨丝/卡车）

## 9. 已知缺陷 / 限制（如实）

1. **雨丝观感**：雨丝是相机空间细长半透明 quad（1400 条 High），白天偏"细白线/小点"、夜间更明显；不是 Niagara 体积雨。无雨滴落地水花/车身流挂/车轮水花（规格明确不做）、无雨声/雷声/雨刷声。
2. **玻璃雨痕**：单层梯形 quad + 程序贴图（水珠/流痕）+ 雨刷刮净遮罩；贴图较密，近看水珠偏白偏亮（可在 `M_WindshieldRain` 的 `Opacity` / `T_WindshieldRain` alpha 调低）；不是逐滴折射/物理模拟。
3. **雨刷**：仅第一人称可见（`TruckIntGroup` 子节点）；程序化摆臂+胶条，2.1 s 周期确定性角度曲线（非物理）；导入的 `MOD_Wipers` 被运行时隐藏。雨刷与玻璃坐标是常量（`WiperPivotX/Y/Z`、`GlassY` 等，见 `ShanhaiWeather.cpp` 顶部），新写实卡车模型接入需按新驾驶室重调并保持 `TruckIntGroup` 挂点。
4. **积水倒影**：依赖 SSR，仅 High/Medium 且仅手动游玩/`weather` 脚本在首次下雨后启用（同 session 不回关）；Low 与其它自动脚本只靠湿路材质高光/暗色积水（无屏幕空间反射）。SSR 在 dev 环境若 DDC 冷会触发一次 SSR shader 编译（run5 已热，无停顿）；`r.ReflectionMethod` 若被未来引擎标为 ReadOnly 则退化为仅材质反光。
5. **自动脚本的天气**：`world/chongqing/.../nav` 等仍走真实时钟+确定性天气（若中途下雨会有湿路/雨丝，但不切 SSR、不编译）；`bench` 固定 16:30 晴。`weather` 脚本用 `SetWeatherDebugClock` 强制 12 组时段/天气。
6. **主菜单**：城市选择主菜单保留 21:30 晴的夜景主视觉（不随存档时钟）；进入驾驶/车库/公司/市场后按真实时钟。若希望菜单也跟随存档时间，改 `FShanhaiWeatherRuntime::Update` 的 `bMenuBackdrop` 分支即可（1 行）。
7. **HUD/设置**：未改 `ShanhaiUI.cpp`。现有 HUD 顶栏已显示 `07:00 · 晴` 等（`ModeTag`）；旧 Garage 的 `"时段 · %s  T"` 仍带 `T` 字样（T 已不切时段，需 UI 线删字）；时钟/天气独立 pill 与设置面板"锁晴/锁雨/锁雾"入口待 UI 线接入（写 `Career.WeatherMode`）。
8. **性能**：未对"雨态 × 3 档"做 25 s×2 正式 bench（时间/窗口限制）；干态 bench 渲染路径未变（不切 SSR、无雨丝/玻璃渲染，仅每帧少量参数写入 + 每 0.5 s zone 组件扫描 + MID 标量）。雨态成本：1400 条半透明雨丝（5600 顶点/帧 CPU 更新）+ SSR（High 3 / Medium 2，半分辨率）+ 湿路多贴图采样；Low 关闭 SSR 且雨丝 600 条。建议 lead 在最终 bench 里确认三档过线，并可视需要把 `WindshieldOpacity`/雨丝数量下调。
9. **仅重庆解放碑一个机位实拍**（16 张）；西安/成都/走廊/山区由同一运行时按城市/天气驱动（太阳/雾/灯光为全局），未单独出图。
10. **天气切换过渡**：手动游玩 `FInterpTo 0.8/s`（几秒渐变）；自动脚本/调试 `bSnap` 立即到位；天气变化点来自每日表（06:30–11:00 / 14:00–20:00 的 5 分钟格）。
