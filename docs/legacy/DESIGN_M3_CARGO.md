# M3 玩法深度 ① · 货物完好度系统（易碎 / 温控）设计

> 状态：**设计定稿，待实现**（本轮只新增本文档，不改源码 / 不构建 / 不提交）
> 作者：gameplay-m3（task-12） · 读者：lead / 实现者 / 评审
> 源码基线：`main` @ `2448b6d` 读到的 `unreal/Source/Shanhai/`；**city-builder 正在并行改同一批热点文件**（`city_run` 等，见 §8.3）。
> 本文所有行号都是「合并城市前」的锚点；**合并后一律以「文件 + 函数名 + 唯一文本」重新定位**（§8.3 给了 grep 命令），不要按行号盲改。
> 关联：`docs/ROADMAP_V2.md` §7 第 2 项、§4 M3.2「待做：易碎/温控」；`README.md` 操作 / QA / 已知问题。

---

## 0. 一页结论（TL;DR）

| 项 | 决定 |
|---|---|
| 核心状态 | 每程 1 个 `CargoIntegrity`：初始 **100**，范围 **[0, 100]**，**单调递减**（v1 不做回冷/恢复），按 **四舍五入后的整数百分比** 定档。 |
| 存在哪里 | 只在运行时：`FTruckSim.CargoIntegrity` / `FCanalSim.CargoIntegrity`（+ 5 个计时字段）。**不进存档**，旧档零迁移。 |
| 合同数据 | `FShanhaiContractDef` 追加 5 个静态字段：`CargoType` / `CargoName` / `Fragility` / `TempSensitivity` / `SafeSpeed`（§2.2 表）。6 份合同 = 纯温控×2（山路、海岸）、纯易碎×2（高速急件、水乡茶货）、重货×1（夜路建材）、温控+易碎×1（城市鲜配）（§2.3 逐份列出）。 |
| 易碎伤害 | 磕碰（每次既有 `Hit`）：`4 + 16×Fragility + 10×TempSensitivity`；**急刹** `6×Fragility`（踩死刹车且减速度 ≥7.5 m/s² 连续 0.30 s，冷却 2.0 s）；**急转** `5×Fragility`（横向加速度 ≥6.0 m/s² 连续 0.25 s，冷却 2.0 s）。 |
| 温控伤害 | 磕碰同上（含冷机受震分量）；**持续超速** `3.0×TempSensitivity / 秒`（卡车 `Speed > SafeSpeed = 16.0 m/s = 57.6 km/h`，只计前进）；「冷机」= 碰撞分量 + 超速负荷，**不单独建耐久变量**。里程/用时本身不扣（无时间惩罚）。 |
| 运河 | `canal_tea` 易碎：磕碰 `4+16×0.8=16.8`；满舵倒车「急停」`4×0.8=3.2`（Brake≥0.85 且减速度≥2.2 连续 0.40 s）；运河无超速/急转规则。 |
| 档位与扣款 | `≥90` **完好** → `CargoPenalty = 0`；`60–89` **轻损** → `round(10% × BaseReward)`；`<60` **重损** → `round(25% × BaseReward)`。**只扣不加**（不新增正向 CargoBonus，保证既有奖励断言逐分不变，理由见 §3.5）。 |
| 结算公式 | `Reward = Base + Clean + Garage + Weather + Time + Eco + Streak − CargoPenalty`。**`CleanBonus` / `CleanStreak` / `BestStreak` / `EcoBonus` / `GarageBonus` / `WeatherBonus` / `TimeBonus` 的公式与语义一律不动**（连洁仍只看 `Hits == 0`，急刹/超速不打断连洁）。完好档 `CargoPenalty = 0` ⇒ 既有自动演示 reward 不变（highway 3186、garage 3306/3346 等）。 |
| `FRunOutcome` | 追加 `int32 CargoPct = 0; int32 CargoGrade = 0; int32 CargoPenalty = 0;`（全部默认 0，`ApplyRun` 必填）。`ApplyRun` 末尾加默认参数 `float CargoIntegrity = 100.f` ⇒ 所有旧调用点零改动、旧调用默认按完好。 |
| 评价 | `FinalGrade = max(Hits 档 S/A/B, Cargo 档 0/1/2)`；重损标题「货损抵达 / 货损靠泊」，轻损「微损抵达 / 微损靠泊」，其余沿用原标题；S 仍要求 0 碰撞 **且** 货物完好。 |
| 结算页 | `ResultStats` 追加第 5 行 `货物 | 87% · 轻损`；行起始 `360→352`、行距 `39→36`；礼物盒 / 按钮 / 明细注脚位置不动。`LastRewardNote` 有扣款时追加 `" − 168 货损"`。 |
| HUD | 左下状态卡 2 行 → **3 行**（燃油 / 车况 / 货物）：卡顶 `796→766`、高 `78→108`，复用现有 `Meter`。上方新增 320×38 **告警 pill**（超速 / 轻损 / 重损，呼吸描边）。货物条文字用 `CargoName`（鲜货 / 急件 / 茶瓷 / 建材 / 海货 / 鲜配）。 |
| Garage | 合同行 `P[1]` 只加前缀货类（如 `温控 ≤58 km/h · 冷链鲜货 12.4 t · 山路`），**不新增 `|` 字段**；选中摘要自动带上（同一字符串）；底部加第 3 行货损规则说明。6 行布局由 city-builder 定，本设计不碰行高/列坐标。 |
| 日志 | `[Shanhai] Career settle:` 既有 key 顺序与 `| company=…` 全部保留，只在 `ach=… of …` 与 ` | ` 之间追加 `cargo=%d cargoGrade=%d cargoPenalty=%d cargoOver=%.1f`。另加事件日志 `[Shanhai] Cargo hit/brake/turn: dmg=… integrity=…`。 |
| 存档 | **不改** `FShanhaiCareer` 任何字段、`Version` 仍 2、不新增成就/投资（`ach=… of 8` 不变）。 |
| 测试 | 新增 `-ShanhaiScript=cargo`：9 张 `ue-cg-00…08`（合同板 / 洁净 HUD+结算 / 急刹 HUD+结算 / 三撞重损 HUD+结算 / 超速轻损 HUD+结算）。**既有脚本的步骤/时长/镜头/截图名不改、图片数不变**：`shots 16 / highway 6 / weather 6 / garage 14 / coast 6`。 |
| 不做 | 随机事件（路面颠簸/前车急刹/检查站）、回冷/温度曲线、冷机耐久/维修、多停靠点、新成就/新投资、正向 CargoBonus、3D 货物表现、Map/Ledger 改动。 |
| 量级 | 只改 8 个既有文件（不新建源文件、不动 `Build.cs`、不动 `ShanhaiUI.h`），净增约 350–420 行；城市合并后 0.5–1 人日（含编译、实跑 6 个旧脚本 + `cargo`、截图检查）。建议顺序见 §8.1。 |

**一句话**：让「开得稳」第一次真正值钱——易碎货怕磕碰/急刹/急转，温控货怕持续超速和碰撞；开着不稳就按 10%/25% 基础运费赔给货主，而所有既有奖励项、连洁语义、自动演示数字与旧存档原封不动。

---

## 1. 目标、非目标与已核实的基线事实

### 1.1 目标

1. 给 6 份合同都标一个**货类**（易碎 / 温控 / 重货 / 温控·易碎），让合同选择多一层「这车货怎么开」的决策。
2. 把驾驶风格（碰撞、急刹、急转、持续超速）**直接换算成一个可读的 0–100 货物完好度**，HUD 实时可见、结算有明细、有金额后果。
3. 结算影响**独立于**现有 `CleanBonus` / 连洁 / 节能 / 时效 / 车库 / 天气：不改它们的公式与语义，既有 auto 演示的 reward 一分不变。
4. 设计必须**可以直接照做**：字段名、公式、常量、阈值、函数内锚点、UI 坐标、文案、日志格式、自动脚本步骤、期望值、边界测试、回滚全都给全。

### 1.2 非目标（v1 明确不做，避免范围膨胀）

| 不做 | 原因 / 二期怎么做 |
|---|---|
| 随机事件（路面颠簸、前车急刹、施工、检查站） | 无法用「稳定驾驶」对抗、会让自动断言不稳定；v1 只做**确定性**的驾驶风格伤害。二期可做「预告 2 s 的颠簸带」并复用同一个 `DamageCargo` 入口。 |
| 温度曲线 / 回冷恢复 / 制冷机耐久 / 维修 | v1 只有一个单调的 `CargoIntegrity`，易实现、易解释、易断言。若要深度：加 `CargoHeat`（0–100，超速升温、低速回冷）与 `ReeferHealth`（碰撞降低），结算取 `min(Integrity, 100 − Heat − ReeferPenalty)`；见 §9.3。 |
| 多停靠点 / 分段卸货 | 独立玩法项（ROADMAP §7 第 2 项的另一半），不在本设计内。 |
| 新成就 / 新投资 / 新存档字段 / 新正向 CargoBonus | 会改 `ach=… of 8`、旧断言与旧档；一律不做。「只扣不加」理由见 §3.5。 |
| Map / Ledger 的货类展示、3D 货箱变形/贴图 | 收益低、热点文件冲突高；Map/Ledger 完全不碰。 |
| 停靠/低速的「回冷」「冷机怠速」 | 同上，v1 简化为单向前进（见 §3.4「冷机」定义）。 |
| 新版打包 exe | 实现轮只做开发版验证；是否重打包由 lead 决定（`package.ps1` 不在实现步骤内）。 |

### 1.3 已核实基线事实（读源码确认；行号 = 合并城市前的 `2448b6d`）

**生涯与结算（`ShanhaiCareer.h/.cpp`）**

- `FShanhaiContractDef`（h:8–26）现有字段：`Id/Title/Cargo/Origin/Dest/bCanal/bHighway/bCoast/DistanceKm/BaseReward/CleanBonus/FuelCost/MinLevel/TimeLimit/TimeBonus/Weather`。
- `Contracts()`（cpp:50–74）现有 5 份：`mtn_cold` 1680+420、`hw_express` 2100+480（限时 90 s / +280）、`canal_tea` 1280+360、`hw_night` 2500+520（Lv.2、限时 80 s / +320）、`coast_run` 1900+400；`hw_express`/`hw_night` 的 `TimeLimit` 在 67–71 行补写。city-builder WIP 已加第 6 份 `city_run`「山海城配 · 早班鲜达」`城配生鲜 9.2 t`，0.9 km，2200+500，Lv.1，Dusk（以合并后为准）。
- `FRunOutcome`（h:88–106）现有：`Reward/BaseReward/CleanBonus/GarageBonus/WeatherBonus/TimeBonus/bTimeMet/EcoBonus/StreakBonus/CleanStreak/XPBefore/XPAfter/LevelBefore/LevelAfter/NewAchievements/DriverIncome`。
- `ApplyRun`（h:108；cpp:226–294）当前公式（cpp:230–250）：
  - `CleanFull = round(CleanBonus × (1 + 0.08×UpComfort))`；`CleanBonus = Hits==0 ? CleanFull : (Hits<=2 ? CleanFull/3 : 0)`；
  - `GarageBonus = Garages>=2 ? round(0.08×(Base+Clean)) : 0`；
  - `WeatherBonus = (Weather==2||3) ? round(0.10×Base) : 0`；
  - `bTimeMet = TimeLimit>0 && Elapsed<=TimeLimit`；`TimeBonus = bTimeMet ? D->TimeBonus : 0`；
  - `EcoBonus = (!bCanal && FuelLeft>=0.78) ? 120 : 0`；
  - `CleanStreak = Hits==0 ? CleanStreak+1 : 0`（**只看 Hits**）；`StreakBonus = min(CleanStreak,5)×40`；`BestStreak = max(BestStreak, CleanStreak)`；
  - `Reward = Base + Clean + Garage + Weather + Time + Eco + Streak`（cpp:250）。
  - `ApplyRun` **全仓只有 1 处调用**：`ShanhaiGameMode.cpp:943`（`FinishRun` 内）。`ShanhaiAuto.cpp` **不直接调用 ApplyRun**，只调 `FinishRun()`。
- 成就 8 个（`first_job / clean5 / expressway / canal_clean / level5 / fleet / capital50k / veteran10`）；XP 公式（cpp:267）不变。

**驾驶模拟（`ShanhaiTruck.cpp` / `ShanhaiCanal.cpp`）**

- `ResetTruckSim()`（Truck:517–534）：`Truck = FTruckSim()` → 设 `StartS/DropS/S/Lateral/Pos/Yaw/TrailerYaw/Fuel=0.86/Condition=1` 等。`ResetCanalSim()`（Canal:840–886）：`Canal = FCanalSim()` → 设 `Hull=1/Hits=0/Elapsed=0/ScrapeCooldown=0/Shake=0/Stage*` 等。
- `TickTruck()`（Truck:536–658）：
  - 542 行已有 `const float PrevSpeed = T.Speed;`；586–587 行积分 `T.Speed`；597 行 `const float YawRate = (T.Speed / 3.3f) * FMath::Tan(T.Steer);`；647 行 `RealAccel = (T.Speed - PrevSpeed)/Dt`。
  - 刹车：`Brake` 为输入（玩家 `S`/下 → 1.0；自动 `AutoBrake` 正常为 0，shader 编译时 0.45–0.55）；速度 >0.35 时 `Accel -= 10.5×Brake`，否则 `-3.0×Brake`；`Space` 手刹 `Accel -= clamp(Speed*4.5, -12, 12)`（573–576）。
  - 碰撞（618–635）：`Limit = bHighwayScene ? 9.0 : 5.45`；`|Lat| > Limit` 推回后，`if (T.ScrapeCooldown<=0 && |T.Speed|>1.8)` → `T.Hits++`、`Condition -= 0.08`、`Speed *= 0.70`、`Shake=0.55`、`ScrapeCooldown=1.4`、`ShowToast("与护栏发生剐蹭 · 减速慢行", "车况 -8% · 当前 X%")`。
  - 656–657 行 `bAtBay/bCanInteract`。`Elapsed` 在 539 行每帧累加（`Dt` 已在 `Tick` 里 clamp 到 0–0.05）。
- `TickCanal()`（Canal:888–1015）：`C.Elapsed += Dt`（901）；速度积分 907–929；碰撞（966–985）：`|Lat| > CanalLateralLimit` 推回后 `if (C.ScrapeCooldown<=0)` → `C.Hits++`、`Hull -= 0.07`、`Speed *= 0.65`、`Shake=0.5`、`ScrapeCooldown=1.5`、`ShowToast("船身擦到石驳岸 · 慢些转舵", "船体 -7% · 当前 X%")`；`Brake` 刹车在速度 >0.15 时 `Accel -= 2.6×Brake`（916）。
- `Tick()`（GameMode:139–178）：`State==Playing` 才调用 `TickTruck/TickCanal`；`Paused` 不调用 ⇒ **暂停时货损/计时自然冻结**。玩家按 `E` 在 `bCanInteract` 时 `FinishRun()`（154 / 164）。

**结算与 UI（`ShanhaiGameMode.cpp` / `ShanhaiUI.cpp`）**

- `FinishRun()`（GameMode:890–971）：`if (State != Playing) return; State = Result;` ⇒ **结算只可能跑一次**；903–905 / 920–922 行按 `Hits` 算 `Grade`（S/A/B）与 `ResultTitle`；906–907 / 923–924 行写死的 `Reward = …` 随后在 956 行被 `Reward = Out.Reward` 覆盖；`ResultStats` 4 行（truck：用时 / 剐蹭次数 / 车况 / 燃油；canal：用时 / 磕碰次数 / 船体 / 三桥通过）；`LastRewardNote` 拼装 946–954 行；`Career settle` 日志 966–968 行（末尾 `| %s` 是 `DebugSummary`）。
- `RefreshUi()`（GameMode:1202–1418）：1226 行把静态 `Grade/ResultTitle/ResultSub/ResultStats` 写进 `Ui`；1228 行清 `Hint/InteractText`；1230–1235 Result 提前返回；1251 行 `Ui.GarageSel = Clamp(…,0,4)`；1253–1259 行生成 `ContractRows`（`Title|Cargo · 车道|起点 → 终点|¥价|locked(0/1)|meta`，**6 段、按 `|` 解析**）；1354–1366 卡车 HUD、1396–1407 运河 HUD 赋 `Fuel/Condition/…`；`Ui.bHighway = bHighwayScene`（1349）。
- `RefreshUi` 在 `Result` 早退 ⇒ **`Ui.Cargo*` 在结算帧保留的是进入 Result 前一帧的值**；这是预期行为（HUD 在结算页只是背景）。
- `ShanhaiUI.cpp` 关键布局（1440×900 设计坐标，`PG` 按 `L.S` 缩放）：
  - HUD 状态卡：`(28, 796, 300×78)`，两行 `Meter(0/1)` 在 614–628 行，条宽 158、行距 30、值右对齐到 `SX+SW-18`。
  - 结算卡：`(380,104,680×692)`；`ResultStats` 循环 802–813 行：`RY = 360 + i*39`，标签 x=452、值右对齐 x=996，分隔线 `RY+30`；礼物盒 814–820 行（`RY=548`，盒 `542..616`）；`LastRewardNote` 在 640；按钮 696；脚注 770。**只放 4 行时刚好；第 5 行必须压缩行距（见 §5.3）。**
  - Garage 卡片：行区 `176 + i*72`，行高 64（UI.cpp:316）；列：标题 x=650 / `P[1]` x=650 y=RY+33（10pt）/ `P[2]` x=942 y=RY+8 / `P[5]` x=942 y=RY+34（10pt）/ 价格右对齐 1328。`P[1]` 到 `P[2]` 之间可用宽度 **约 290 px**。底栏两行在 y=724 / 746（355–356 行）；按钮 650–700；**770 之后到 900 空着**。选中合同摘要 293–304 行：`SP[0]`/`SP[1]`/`SP[2]`/`SP[3]` 按 `|` 解析，`SP[1]` 画在 108,616，起始宽约 540 px。
  - 布局容量注意：`ShanhaiUi::FLayout` 把坐标乘 `S = min(W/1440, H/900)`，但 `FSlateFontInfo.Size` 不乘 `S` ⇒ 分辨率低于 1440×900 时文字相对更长，新文案要**短**（本设计已按「1440×900 基准 + 1920×1080 复核」控制宽度）。

**自动演示（`ShanhaiAuto.cpp`）与既有断言**

- 脚本入口：`BeginPlay`（GameMode:79–82）`-ShanhaiScript=` → `AutoName`；`shots` → `EAutoScript::Shots`；`test/cockpit/highway/garage/weather/coast` → `EAutoScript::Test`。**加 `cargo` 只需在白名单那行加 `|| AutoName == TEXT("cargo")`。**
- 卡车 lane assist（Auto:39–48）：`AutoSteer = clamp((DesiredYaw − Yaw)×3.2 − Steer×0.35, ±0.9)`；`AutoThrottle = clamp(((bHighwayScene ? 21.0 : 12.5) + 1.0×UpPower − Speed)×0.45, 0, 1)`；`AutoBrake = bCompiling ? 0.55 : 0`。运河（49–57）：目标 5.6 m/s、`AutoBrake = bCompiling ? 0.6 : 0`。
- 卡车 `FinishRun` 由自动脚本直接调用：`ShanhaiAuto.cpp:161`（shots 卡车）、`238`（shots 运河）、`375`（highway）、`514`（coast）、`571`/`617`（garage 两单）。**没有一处调用 `ApplyRun`。**
- 现有脚本走位：`shots` 山路自动开 ~14 s 后瞬移到靠台（`TruckToBay` lambda 78–83 把 `Hits=0/Condition=1/Speed=0/…`，**不重置 Elapsed**）→ `FinishRun`；`highway` 高速自动开 12 s → 同瞬移 → `FinishRun`；`coast` 海岸开 ~13.6 s → 同瞬移；`garage` 高速自动开 ~3.2 s + 0.7 s 直接 `FinishRun`；`weather` 不结算。运河段 `CanalTo` 只瞬移位置/速度，不清 Hits（现有脚本 0 碰撞）。
- **既有基线数字（来自 README / 打包日志，状态相关）**：`highway` reward=3186 = 2100+480+206+280+120；`garage` 3306 = 2100+480+206+280+120+120（streak 3）→ 3346（streak 4）；coast 早期日志 2484（M3.2 之前）。**实现后除新增 tail 字段外必须逐字段一致。**
- 本机没有独立的日志断言脚本：验收 = 跑脚本 + 看日志/截图 + grep（§7.4 给命令）。

---

## 2. 货类与合同数据

### 2.1 货类枚举（`ShanhaiCareer.h`，放在 `FShanhaiContractDef` 之前）

```cpp
// M3 货类（见 docs/DESIGN_M3_CARGO.md）。展示标签用 ShanhaiCargo::TypeTag()，数值全部走 Fragility / TempSensitivity / SafeSpeed。
enum class EShanhaiCargoType : uint8
{
	General = 0,          // 重货 / 不易损
	Fragile = 1,          // 易碎
	ColdChain = 2,        // 温控
	FragileColdChain = 3  // 温控 + 易碎（城市鲜配）
};
```

`TypeTag` 返回：`重货 / 易碎 / 温控 / 温控·易碎`。**货类只是标签 + 默认值说明；真正参与计算的是每份合同的 `Fragility / TempSensitivity / SafeSpeed` 三个数值**（所以城市合同「温控+易碎」不需要写任何分支代码）。

### 2.2 `FShanhaiContractDef` 新字段（追加在 `Weather` 之后）

```cpp
	// ---- M3 cargo profile ----
	EShanhaiCargoType CargoType = EShanhaiCargoType::General; // 货类（展示 + 归类）
	FString CargoName;         // 短名：鲜货 / 急件 / 茶瓷 / 建材 / 海货 / 鲜配（HUD 条标签用）
	float Fragility = 0.f;     // 易碎系数 0..1：急刹、急转、磕碰的易碎分量
	float TempSensitivity = 0.f; // 温控系数 0..1：持续超速、磕碰的温控分量
	float SafeSpeed = 0.f;     // 温控安全速度 m/s；0 = 不启用持续超速（非温控或不做超速的合同）
```

> 新字段都有默认值，**旧存档/旧代码构造的 def 天然是「无易碎、无温控、不超速」**；未在 `Contracts()` 赋值的合同只剩磕碰的 4 点基础伤害。未知合同（`FindContract == nullptr`）则**完全不受货损**（所有调用点都要判空，见 §4）。

### 2.3 六份合同的货类与数值（**唯一数据源表**；改数值必须同步改这里）

| # | Id | 合同 / 现有 `Cargo` 文案 | `CargoType` | `CargoName` | `Fragility` | `TempSensitivity` | `SafeSpeed` | Garage 标记（P[1] 前缀） | 基础运费 / 轻损 / 重损扣款 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `mtn_cold` | 山路冷链 · 鲜货直达 / `冷链鲜货 12.4 t` | `ColdChain` | 鲜货 | 0.00 | **1.00** | **16.0 m/s**（≤58 km/h） | `温控 ≤58 km/h` | 1680 / 168 / 420 |
| 2 | `hw_express` | 高速急件 · 山海高速 / `冷链急件 12.4 t` | `Fragile` | 急件 | **1.00** | 0.00 | 0 | `易碎` | 2100 / 210 / 525 |
| 3 | `canal_tea` | 水乡茶货 · 枫桥号 / `明前茶与瓷罐` | `Fragile` | 茶瓷 | **0.80** | 0.00 | 0 | `易碎` | 1280 / 128 / 320 |
| 4 | `hw_night` | 夜路建材 · 高速夜航 / `钢构件与防水卷材` | `General` | 建材 | 0.00 | 0.00 | 0 | `重货` | 2500 / 250 / 625 |
| 5 | `coast_run` | 海岸专线 · 海风鲜运 / `冰鲜海货 8.6 t` | `ColdChain` | 海货 | 0.00 | **0.80** | **16.0 m/s**（≤58 km/h） | `温控 ≤58 km/h` | 1900 / 190 / 475 |
| 6 | `city_run`（WIP） | 山海城配 · 早班鲜达 / `城配生鲜 9.2 t` | `FragileColdChain` | 鲜配 | **0.35** | **0.80** | **16.0 m/s**（≤58 km/h） | `温控·易碎 ≤58 km/h` | 2200 / 220 / 550 |

说明：

- `city_run` 的 Id、Cargo 文案与 2200+500 来自 city-builder 的 WIP（`ShanhaiCareer.cpp` 新增的 Add 行）；**合并后以最终值为准**，只需照表给字段赋值（见下段）。若最终 `city_run` 加了 `TimeLimit` / 改了 BaseReward，扣款按公式自动按新 BaseReward 算，无需改代码；只需复核 §2.4 的速度阈值。
- `hw_express` 是**易碎**而不是温控（按 lead 的货类划分）。它的现有 Cargo 文案仍写「冷链急件」——见 §2.5 的可选文案修正。
- `hw_night` 是**重货**：`Fragility = TempSensitivity = 0`，只有磕碰的基础 4 点伤害（1 撞 96、2 撞 92 仍完好；3 撞 88 轻损），急刹/急转/超速都不掉。这就是「不易损」的数值含义（不是完全免疫）。
- 扣款列按当前 `BaseReward` 计算：`轻损 = round(0.10×Base)`、`重损 = round(0.25×Base)`（`hw_night` 重损 625、城市 550 等）。

**`Contracts()` 里怎么写**（追加在现有 5/6 个 `Add(...)` 与限时循环之后、`return List;` 之前；用一个独立 `for` 循环，**不要去改 city-builder 的 Add 行**）：

```cpp
			// ---- M3 cargo profiles（数值见 docs/DESIGN_M3_CARGO.md §2.3；改数值请同步文档）----
			for (FShanhaiContractDef& D : List)
			{
				if (D.Id == TEXT("mtn_cold"))       { D.CargoType = EShanhaiCargoType::ColdChain;   D.CargoName = TEXT("鲜货"); D.Fragility = 0.00f; D.TempSensitivity = 1.00f; D.SafeSpeed = 16.0f; }
				else if (D.Id == TEXT("hw_express")) { D.CargoType = EShanhaiCargoType::Fragile;     D.CargoName = TEXT("急件"); D.Fragility = 1.00f; D.TempSensitivity = 0.00f; D.SafeSpeed = 0.f; }
				else if (D.Id == TEXT("canal_tea"))  { D.CargoType = EShanhaiCargoType::Fragile;     D.CargoName = TEXT("茶瓷"); D.Fragility = 0.80f; D.TempSensitivity = 0.00f; D.SafeSpeed = 0.f; }
				else if (D.Id == TEXT("hw_night"))   { D.CargoType = EShanhaiCargoType::General;     D.CargoName = TEXT("建材"); D.Fragility = 0.00f; D.TempSensitivity = 0.00f; D.SafeSpeed = 0.f; }
				else if (D.Id == TEXT("coast_run"))  { D.CargoType = EShanhaiCargoType::ColdChain;   D.CargoName = TEXT("海货"); D.Fragility = 0.00f; D.TempSensitivity = 0.80f; D.SafeSpeed = 16.0f; }
				else if (D.Id == TEXT("city_run"))   { D.CargoType = EShanhaiCargoType::FragileColdChain; D.CargoName = TEXT("鲜配"); D.Fragility = 0.35f; D.TempSensitivity = 0.80f; D.SafeSpeed = 16.0f; }
			}
```

### 2.4 `SafeSpeed = 16.0` 是怎么来的（以及城市合同合并后怎么复核）

- 自动 lane assist 的巡航目标 = `(bHighwayScene ? 21.0 : 12.5) + 1.0×UpPower`，UpPower ∈ {0,1,2,3}（购买上限 3）。按源码逐帧复刻演算（§3.7）：
  - 山路 / 海岸 / 城市这类非高速场景，自动巡航**最高速度** = `11.85 / 12.86 / 13.87 / 14.87 m/s`（UpPower 0–3），稳态贴着目标但永远到不了目标；`16.0 m/s` 在最高升级下仍有 **1.13 m/s（≈4 km/h）余量**。
  - 高速自动目标 21+UpPower → 最高 `17.28 / 18.67 / 20.05 / 21.43 m/s`；**现有高速合同是易碎/重货，无温控合同**，所以 `SafeSpeed=0`，不参与超速判定。
- **城市合同复核规则**：若合并后 `city_run` 仍走现有 `bHighwayScene ? 21 : 12.5`（非高速 → 12.5+UpPower）这套自动目标，`SafeSpeed = 16.0` 直接用（本稿按此推荐）；若 city-builder 给城市脚本换了更高的自动巡航目标 `T`（比如按 21 开），则取 `SafeSpeed = T + 1.0×3 + 1.2`（例如 `T=21` → ≥25.5 m/s），**或者**把 `city_run` 改为 `Fragile` / `SafeSpeed=0`（只保留易碎+碰撞，不启用超速）。绝不能在自动巡航速度 >16 的合同上保留 `ColdChain + SafeSpeed=16`——那会让 `city` 自动演示一路掉货。合并后跑一次 `city` 看日志 tail：出现 `cargo=100 cargoGrade=0 cargoPenalty=0 cargoOver=0.0` 才算通过（`cargoOver>0` 就说明自动超速了，必须按上面二选一修）。
- 另外：**不要**把 `SafeSpeed=16` 的温控合同放到 `bHighwayScene=true` 的自动目标下（21+UpPower），否则同样必然超速。

### 2.5 文案一致性建议（可选，不阻塞）

`hw_express` 的 Cargo 文案「冷链急件 12.4 t」会与它「易碎」的货类标签轻微打架（玩家会问为什么冷链急件不怕超速）。建议顺手把这一处 `Add(...)` 的 Cargo 参数改成 **`精密急件 12.4 t`**（只改展示文案，不影响任何逻辑/日志/测试；1 行）。若想最小化改动，不改也能玩——Garage 行会显示 `易碎 · 冷链急件 12.4 t · 高速`，靠底部规则说明解释「易碎怕磕碰/急刹/急转」。**本设计的默认实现不改它**（留给 lead 决定）。

---

## 3. 数值模型（公式、阈值、档位、样例）

### 3.1 状态量：`CargoIntegrity` 与「整数百分比定档」

- 每程开始时 `CargoIntegrity = 100.f`（`ResetTruckSim` / `ResetCanalSim` 回归默认值，见 §4.3 / §4.4）；范围 `[0, 100]`，**每次扣减后都 `FMath::Clamp(…, 0.f, 100.f)`**。
- **单调递减**：v1 没有回冷、没有恢复、没有维修；任何「慢下来」只停止继续掉，不会涨回去。
- 定档**以四舍五入后的整数百分比为准**（HUD / 结算行显示的就是这个整数，避免出现「显示 90% 却算轻损」）：

```cpp
namespace ShanhaiCargo
{
	inline int32 PctOf(float Integrity) { return FMath::Clamp(FMath::RoundToInt(Integrity), 0, 100); }
	inline int32 GradeOfPct(int32 Pct) { return Pct >= 90 ? 0 : (Pct >= 60 ? 1 : 2); } // 0 完好 / 1 轻损 / 2 重损
}
```

| 档位 | `CargoPct`（**四舍五入后的整数**） | `CargoGrade` | 含义 | 结算后果 |
|---|---|---|---|---|
| 完好 | **90 – 100** | 0 | 货主全额签收 | `CargoPenalty = 0` |
| 轻损 | **60 – 89** | 1 | 部分货件受损，货主扣 10% 运费 | `CargoPenalty = RoundToInt(0.10 × BaseReward)` |
| 重损 | **0 – 59** | 2 | 严重货损，货主扣 25% 运费 | `CargoPenalty = RoundToInt(0.25 × BaseReward)` |

边界例子：`89.5 → 90 → 完好`；`89.4 → 89 → 轻损`；`59.5 → 60 → 轻损`；`59.4 → 59 → 重损`。**只判一次、只在结算时判**，驾驶途中 HUD 颜色/告警也用同一对 `PctOf/GradeOfPct` 函数（单一真源）。`0` 是最低值，扣到 0 后再受伤也保持 0（扣款仍是 25%，不叠加）。

### 3.2 伤害来源总表（v1 全部触发条件）

> 记 `F = Def.Fragility`、`T = Def.TempSensitivity`。所有数值都是「完好度点数（百分点）」，直接从 `CargoIntegrity` 里扣。
> 「类型」列：易碎 = 只对 `Fragility>0` 生效；温控 = 只对 `TempSensitivity>0` 且 `SafeSpeed>0` 生效；通用 = 所有合同都有 `HitBase`。

| # | 来源 | 作用对象 | 条件（精确） | 扣多少 | 冷却 / 防重复 | 代码位置（合并后以函数名定位） |
|---|---|---|---|---|---|---|
| 1 | **磕碰 Hit** | 通用（易碎重、温控中、重货轻） | 既有 `Hits++` 真正发生的那一帧：卡车 `ScrapeCooldown<=0 && |Speed|>1.8` 且 `|Lat|>Limit`；运河 `ScrapeCooldown<=0` 且 `|Lat|>CanalLateralLimit` | `HitDamage = 4 + 16F + 10T` | 沿用既有 `ScrapeCooldown`（卡车 1.4 s / 运河 1.5 s），每个 `Hit` 恰扣一次 | 卡车 `ShanhaiTruck.cpp` 625–633 的 `Hits++` 块内；运河 `ShanhaiCanal.cpp` 973–982 的 `Hits++` 块内 |
| 2 | **急刹**（卡车） | 易碎（`F>0`） | `Brake >= 0.85` 且 **实际减速度** `BrakeDecel >= 7.5 m/s²` 且 **连续 ≥ 0.30 s**；`BrakeDecel = (PrevSpeed − SpeedAfterBrake)/Dt`（`SpeedAfterBrake` 取速度积分之后、护栏推回之前） | `6 × F` | `BrakeHold` 连续累计；触发后 `BrakeHold=0`、`CargoEventCooldown=2.0 s`（急刹/急转共享） | `ShanhaiTruck.cpp` `TickTruck` 末尾新增 cargo 块（§4.3） |
| 3 | **急转**（卡车） | 易碎（`F>0`） | `LatAccel = |Speed × YawRate| >= 6.0 m/s²`（`YawRate` 用 597 行现有公式）且 **连续 ≥ 0.25 s** | `5 × F` | `TurnHold` 连续累计；触发后清零并置共享 `CargoEventCooldown=2.0 s` | 同上 |
| 4 | **持续超速**（卡车） | 温控（`T>0 && SafeSpeed>0`） | `Speed > SafeSpeed`（只计前进，倒车不算），逐帧累计 | **`3.0 × T` / 秒**（按 `Dt` 连续扣：`− 3.0×T×Dt`）；同时 `OverspeedTime += Dt` | 无冷却（连续）；提示 toast 最少间隔 4.0 s（`CargoWarnCooldown`） | 同上 |
| 5 | **急停/满舵倒车**（运河） | 易碎（`F>0`） | `Brake >= 0.85` 且 `CanalBrakeDecel >= 2.2 m/s²` 且 **连续 ≥ 0.40 s**（`CanalBrakeDecel = (PrevSpeed − SpeedAfterBrake)/Dt`） | `4 × F` | `BrakeHold`；触发后 `CargoEventCooldown=2.0 s` | `ShanhaiCanal.cpp` `TickCanal` 末尾新增 cargo 块（§4.4） |
| — | 运河超速 / 运河急转 | — | **不做**（运河只有易碎茶货，`SafeSpeed=0`；舵效与横移模型简单，急转不单列） | — | — | — |
| — | 时间 / 里程 / 停靠 / 倒车 / 车况 / 燃油 | — | **不直接扣货**（只通过上面的碰撞/急刹/急转/超速体现） | — | — | — |

**为什么有 `Brake >= 0.85` 这个输入门槛**：`Brake` 是 0–1 输入（玩家 `S`/↓ = 1.0，`Space` 手刹另算；自动 `AutoBrake` 正常 0、shader 编译兜底 0.45–0.6）。加 0.85 门槛后，**自动脚本/编译兜底/未来巡航的自动轻刹永远不可能被当成急刹**；同时仍用**真实减速度 ≥7.5** 做主判据（拖滞、下坡滑行等自然减速不会误伤；手刹在行驶中拉死会算急刹，合理）。急刹时「踩死」的语义因此是：*接近全力的制动 ≥0.30 s*。

**为什么「急转」用 `|Speed × YawRate|`**：这就是横向加速度（m/s²），`YawRate = (Speed/3.3)·tan(Steer)` 已是 `TickTruck` 现有局部变量（597 行）；不新增任何状态。满舵低速不打滑、高速才危险，天然合理。数值标定见 §3.7（自动最高 3.78 m/s²，阈值 6.0，余量 2.2）。

**多事件同帧**：按「磕碰（既有 hit 块）→ 急刹 → 急转 → 超速」顺序依次扣、每次 clamp；最终值等价于求和后 clamp。各自日志独立打印（便于断言）；每个来源的冷却/连续计时互相独立，仅急刹/急转共享 2.0 s 冷却。

### 3.3 易碎（Fragile）细节

1. **磕碰**：`HitDamage = 4 + 16F + 10T`。易碎货的大头。`hw_express`（F=1）一次 `−20`；`canal_tea`（F=.8）`−16.8`；城市混合（F=.35,T=.8）`−17.6`。重货 `−4`（见 §3.6）。
2. **急刹（仅卡车）**：`BrakeDecel` 用**实际速度差**，不是「刹车输入 × 系数」——所以 `PrevSpeed` 必须在 `TickTruck` 开头、任何改写 `Speed` 之前取；`SpeedAfterBrake` 必须在速度积分之后、护栏推回/端点 clamp 之前取（否则撞墙/到路线尽头会误判成急刹）。手刹（`Space`）和 `S` 都走同一条 `Accel` 积分，自然都计入。
   - 全制动典型减速度 ≈ `10.5 + 0.032·v + 0.2 ≈ 10.8–11.0 m/s²` > 7.5 → 踩死约 **0.30 s** 后触发一次。
   - 轻点 `S`（<0.30 s）不触发；速度很低（约 **<3.7 m/s ≈ 13 km/h**）刹停耗时不足 0.30 s，不触发（避免「在泊位轻刹停稳」被罚）。
   - 连续踩死：触发后 `BrakeHold=0` 且 2.0 s 内因 `CargoEventCooldown>0` 不再累计；刹停通常 <2.3 s，所以「一脚刹车最多一次」。
   - 「持续 0.30 s」按**连续帧累计 `Dt`**（`Dt` 已在 `Tick` clamp 到 ≤0.05）；松刹或减速度掉到 7.5 以下当帧归零（`BrakeHold = 0`）。
3. **急转（仅卡车）**：`LatAccel >= 6.0` 连续 0.25 s。参考：15 m/s（54 km/h）满舵 ≈ 15 m/s²；8 m/s 满舵 ≈ 7 m/s²；6 m/s 满舵 ≈ 4.6 m/s²（不触发）。即「约 29 km/h 以上猛打方向并持续 0.25 s」才扣。自动 max 3.78（满油）→ 永不触发。`TurnHold` 连续累计、松方向归零；与急刹共享 2.0 s 冷却（`CargoEventCooldown`）。
4. **易碎货不因超速掉**：`SafeSpeed=0` 或 `TempSensitivity=0` 时超速逻辑完全不执行（`hw_express` 21.43 m/s 自动巡航也不会掉货）。`CargoWarnCooldown` 对易碎货不用于超速（没有超速告警）。
5. **重货**：`F=0,T=0` → 只剩 `HitDamage = 4`。`BrakeDamage = 0`、`TurnDamage = 0`，不弹「急刹/急转」toast（`F>0` 才进入这两段）。

### 3.4 温控（ColdChain）细节：「冷机」怎么落地、为什么不做回冷

- **持续超速**：`SafeSpeed = 16.0 m/s = 57.6 km/h`（Garage/HUD 显示 **58 km/h**）。`SafeSpeed>0 && TempSensitivity>0` 时每帧：
  ```cpp
  if (T.Speed > CargoDef->SafeSpeed)
  {
      T.OverspeedTime += Dt;
      T.CargoIntegrity = FMath::Clamp(T.CargoIntegrity - ShanhaiCargo::OverspeedDamagePerSec(*CargoDef) * Dt, 0.f, 100.f);
  }
  ```
  `OverspeedDamagePerSec = 3.0 × TempSensitivity`：山路 `−3.0 %/s`、海岸 `−2.4 %/s`、城市 `−2.4 %/s`。没有宽限/起始延迟；0.1 s 超速就扣 0.3；**只看 `Speed`（前进）**，倒车不算；只看卡车（船无此规则）。`OverspeedTime` 只用于日志 `cargoOver=` 与诊断（方便断言「到底超了多久」）。
- **碰撞**：`HitDamage` 的 `10×T` 分量。山路一次 `−14`（`4+10`）、海岸 `−12`、城市 `−17.6`（含易碎分量）。
- **「冷机」的 v1 定义**：不建独立 `ReeferHealth/温度` 变量；把制冷机组抽象进上面两处数值——**碰撞 = 冷机/厢体受震**（`10T` 分量），**持续超速 = 冷机超负荷**（`3.0T/s`）。toast 文案直接说「冷机升温 / 冷机负荷过高」，与玩家因果一致。
- **明确不做回冷/恢复**：松油门降到 58 km/h 以下后**只是停止继续掉**，已扣的不回。原因：(a) 状态只有 1 个 float，结算/HUD/测试都看同一个数；(b) 若可回冷，超速就可「到终点前慢行洗白」，在没有时间惩罚的山路/海岸等于没有代价；(c) 断言/截图不稳定。(d) lead 的原话允许「简化为单向前进」。
  - 如果将来要「回冷」（例如给城市限时合同加时间压力）：在 §9.2 给了最小扩展（`CargoHeat` 单独一条，低速回冷；此时 HUD 条应显示 `100 − Heat` 或拆两条，属于二期）。
- **非温控合同**：`SafeSpeed=0` 时 `Speed > SafeSpeed` 永不成立（`Speed>0` 时）；`OverspeedTime` 保持 0。`cargoOver` 永远 0.0。

### 3.5 结算：档位 → 扣款 / 评级 / 标题；`CleanBonus` 等一律不动

**① `FRunOutcome` 新字段（全部默认 0）与 `ApplyRun` 签名**

```cpp
	struct FRunOutcome
	{
		…既有字段原样不动…
		// ---- M3 cargo settlement（全部默认 0；ApplyRun 必定填）----
		int32 CargoPct = 0;      // 结算时货物完好度整数百分比 0..100
		int32 CargoGrade = 0;    // 0 完好 / 1 轻损 / 2 重损
		int32 CargoPenalty = 0;  // 货损扣款；只扣不加，默认 0
	};
	FRunOutcome ApplyRun(FShanhaiCareer& Career, const FString& ContractId, bool bCanal, bool bHighway,
		int32 Hits, float Elapsed, float FuelLeft, float HullOrCondition, float CargoIntegrity = 100.f);
```

- **默认参数 `= 100.f`**（只写在 `ShanhaiCareer.h` 声明处）：任何不传第 9 参的旧调用点自动是「完好、不扣款」，无需改代码、无需改测试。`ShanhaiAuto.cpp` 不直接调 `ApplyRun`（全仓唯一调用点是 `ShanhaiGameMode.cpp` 的 `FinishRun`，§4.8）。
- `ApplyRun` 的 cpp 定义**不重复写默认值**（C++ 规则），签名补 `float CargoIntegrity` 形参。

**② 放在 `ApplyRun` 里的货损计算（在 `Out.BaseReward` 算完之后、`Out.Reward` 之前，例如现 240 行附近）**

```cpp
		// ---- M3 cargo settlement：完好档不扣款 ⇒ 既有自动演示 reward 逐分不变 ----
		Out.CargoPct = ShanhaiCargo::PctOf(CargoIntegrity);                 // 四舍五入 + clamp 0..100
		Out.CargoGrade = ShanhaiCargo::GradeOfPct(Out.CargoPct);            // 0/1/2
		Out.CargoPenalty = FMath::RoundToInt(ShanhaiCargo::PenaltyRate(Out.CargoGrade) * (float)Out.BaseReward);
```

其中 `PenaltyRate(0)=0`、`PenaltyRate(1)=0.10`、`PenaltyRate(2)=0.25`（`ShanhaiCargo` 内联函数）。**只对 `Out.BaseReward` 取比例**（不是 Base+Clean、不是含司机收入）：干净、可心算、与车库/天气/时效/节能/连洁均无耦合；`CleanBonus` 的 `Hits` 公式、连洁的 `Hits==0` 判定、`EcoBonus` 的 `FuelLeft>=0.78` **一个字都不改**。

**③ 结算公式（`ApplyRun` 的 `Out.Reward`，现 250 行）**

```cpp
		Out.Reward = Out.BaseReward + Out.CleanBonus + Out.GarageBonus + Out.WeatherBonus + Out.TimeBonus + Out.EcoBonus + Out.StreakBonus - Out.CargoPenalty;
```

- 顺序：`GarageBonus` 仍按 `Base+Clean` 计、`WeatherBonus` 仍按 `Base` 计、`TimeBonus` 仍只在 `bTimeMet` 时给、`EcoBonus` 仍 120 或 0、`StreakBonus` 仍 `min(streak,5)*40` 且 `CleanStreak` 只由 `Hits==0` 决定 —— **全部先算、最后减 `CargoPenalty`**；扣款不进任何百分比基数。
- `Out.Reward` 恒为正：最坏 `Base×0.75 + 其它`（`Base≥1280` → ≥960）。不需要额外 clamp。
- `Reward` 是**净额**：结算页大数字、`Ui.Money`、`Career.Money += Reward`、日志 `reward=` 都是同一净额；`LastRewardNote` 明示 `− 168 货损`。
- **`Out.CargoPct` 是必填**：即便不传参（默认 100）也会被 `ApplyRun` 赋值；`FRunOutcome` 默认构造出来是 0 的字段在真实结算中永远不会被 UI 读到（`Outcome` 只来自 `ApplyRun` 返回值）。

**④ 评价（`ResultGrade`）与标题：`FinishRun` 内**

```cpp
		const int32 HitGrade   = (RunHits == 0) ? 0 : (RunHits <= 2 ? 1 : 2);   // S / A / B（原逻辑）
		const int32 FinalGrade = FMath::Max(HitGrade, CargoGrade);              // 0 S / 1 A / 2 B
		Grade = (FinalGrade == 0) ? TEXT("S") : (FinalGrade == 1 ? TEXT("A") : TEXT("B"));
		// 标题：货损优先于轻损，轻损优先于原 Hits 标题
		if (CargoGrade == 2)      ResultTitle = bCanalRun ? TEXT("货损靠泊") : TEXT("货损抵达");
		else if (CargoGrade == 1) ResultTitle = bCanalRun ? TEXT("微损靠泊") : TEXT("微损抵达");
		else                      ResultTitle = bCanalRun ? (RunHits == 0 ? TEXT("丝滑靠泊") : (RunHits <= 2 ? TEXT("稳妥靠泊") : TEXT("平安靠泊")))
		                                                : (RunHits == 0 ? TEXT("丝滑抵达") : (RunHits <= 2 ? TEXT("稳稳抵达") : TEXT("平安抵达")));
```

| Hits | 货物档位 | `FinalGrade` | 卡车标题 / 运河标题 | 备注 |
|---|---|---|---|---|
| 0 | 完好 | **S** | 丝滑抵达 / 丝滑靠泊 | 既有 0 碰撞且无货损的演示不变（S 现在 = 0 撞 **且** 货物完好） |
| 1–2 | 完好 | A | 稳稳抵达 / 稳妥靠泊 | 与原来一致 |
| ≥3 | 完好 | B | 平安抵达 / 平安靠泊 | 与原来一致 |
| 0 | 轻损 | **A** | 微损抵达 / 微损靠泊 | 0 碰撞但急刹/超速把货损到 60–89，S 被货档封顶到 A |
| 1–2 | 轻损 | A | 微损抵达 / 微损靠泊 | |
| ≥3 | 轻损 | B | 微损抵达 / 微损靠泊 | |
| 任意 | 重损 | **B** | 货损抵达 / 货损靠泊 | 货档直接封顶 B；`CleanBonus` 仍只看 Hits（例如 0 撞 + 重损：洁净奖励照拿，`CargoPenalty` 照扣，连洁照加；见下「为什么」） |

> **为什么重损时 0 撞仍拿 CleanBonus / 仍+连洁？** 需求明确「`CleanBonus` / `BestStreak` / `EcoBonus` 语义不变」：`CleanBonus` 是「零剐蹭奖励」，连洁是「连续零剐蹭抵达」。它们只看 `Hits`。货损有自己独立的扣款、评级封顶、标题与明细分行，不会「重复定义洁净」。若以后想改成「零碰撞且完好才算连洁」，那会改变既有语义与旧自动演示的 streak 数字，属于另一个决策——v1 不做。

**⑤ 为什么是「只扣不加」的 `CargoPenalty`，而不是正向 `CargoBonus`**

- 需求硬约束：「自动演示 0 碰撞、正常速度、短时长拿满」「现有奖励断言兼容」。自动演示的 `reward` 是 grep 断言的绝对数字（highway 3186、garage 3306/3346）。**任何正向 `CargoBonus`（哪怕是完好 +40）都会改这些数字**，旧断言全部要改，还会让 `reward` 的组成与 README 记录多处漂移。
- 「完好 = 不扣款」在语义上一样是「拿满」：完好档 `CargoPenalty=0`，`Out.Reward` 与原公式逐项相等 ⇒ 既有 5 个脚本的 `reward=` 不变（只多 tail 字段）。货主扣款是「风险损失」而非「额外奖励」，与「多赚 10% 天气溢价」的既有正向奖励区分清楚。
- **`FRunOutcome` 的 `CargoPenalty` 默认 0**：老调用/老测试/默认构造都不会被扣钱。
- 若 lead 仍想要正向 `CargoBonus`：作为二期叠加即可（`Out.CargoBonus = Grade==0 ? Round(0.10×Base) : 0`；`Reward += CargoBonus`；日志追加 `cargoBonus=`；README/断言同步）。但这会改「既有奖励断言」，**本设计不默认启用**。

### 3.6 数值演算样例（便于实现后手算核对）

> 记 `I` = 完好度。`Pct = Round(I)`，档位按 `Pct`。扣款按合同当前 `BaseReward`。

**A. 山路冷链 `mtn_cold`（F=0，T=1.0，Safe=16，Base 1680）**

| 场景 | 计算 | 结果 |
|---|---|---|
| 0 撞、全程 ≤16 m/s | 100 | `100% · 完好`，罚 0，S，丝滑抵达 |
| 1 次磕碰 | 100 − 14 = 86 | `86% · 轻损`，罚 **168**（A；0 撞时 CleanBonus 仍拿满、连洁仍 +1） |
| 2 次磕碰 | 100 − 28 = 72 | 轻损，罚 168 |
| 3 次磕碰 | 100 − 42 = 58 | `58% · 重损`，罚 **420**，B，货损抵达 |
| 0 撞，全油门 13.5 s（UpPower 0） | 超速 4.2 s × −3.0 = −12.6 → 87.4 | `87% · 轻损`，罚 168，A，微损抵达（`cargoOver=4.2`） |
| 2 撞 + 连续超速 5.0 s | 100 − 28 − 15 = 57 | `57% · 重损`，罚 420，B（示例：多来源相加、下限不穿 0） |
| 0 撞、全程 16.0 m/s 以下、无急刹/急转 | 100 | 完好（自动 `shots`/`coast` 走这类） |

**B. 高速急件 `hw_express`（F=1.0，T=0，Safe=0，Base 2100）**

| 场景 | 计算 | 结果 |
|---|---|---|
| 1 次磕碰 | 100 − 20 = 80 | 轻损，罚 **210**，A，微损抵达 |
| 2 次磕碰 | 100 − 40 = 60 | `60% · 轻损`（60 属轻损），罚 210 |
| 3 次磕碰 | 100 − 60 = 40 | 重损，罚 **525**，B，货损抵达 |
| 0 撞、急刹 1 次（例如收车/让行踩死 0.30 s+） | 100 − 6 = 94 | `94% · 完好`，罚 0，**S**，丝滑抵达（只弹一次急刹 toast + HUD 告警） |
| 0 撞、急刹 2 次（间隔 ≥2.0 s） | 100 − 12 = 88 | 轻损，罚 210，A，微损抵达 |
| 0 撞、急转 1 次 | 100 − 5 = 95 | 完好，罚 0，S |
| 急刹 1 次 + 急转 1 次（间隔 ≥2 s） | 100 − 6 − 5 = 89 | `89% · 轻损`（四舍五入后 89），罚 210 |
| 高速自动巡航 21.43 m/s（UpPower 3） | T=0 → 无超速逻辑 | 100，完好（`cargoOver=0.0`） |

**C. 水乡茶货 `canal_tea`（F=0.8，T=0，运河，Base 1280）**

| 场景 | 计算 | 结果 |
|---|---|---|
| 1 次擦岸 | 100 − 16.8 = 83.2 → 83 | 轻损，罚 **128** |
| 2 次擦岸 | 100 − 33.6 = 66.4 → 66 | 轻损，罚 128 |
| 3 次擦岸 | 100 − 50.4 = 49.6 → 50 | 重损，罚 **320** |
| 1 次擦岸 + 1 次满舵急停（≥0.40 s） | 100 − 16.8 − 3.2 = 80 | 轻损，罚 128 |
| 全程平稳（不擦岸、不急停） | 100 | 完好，罚 0 |

**D. 夜路建材 `hw_night`（重货 F=0，T=0，Base 2500，Lv.2）**

| 场景 | 计算 | 结果 |
|---|---|---|
| 1 次磕碰 | 100 − 4 = 96 | 完好，罚 0（不易损） |
| 2 次磕碰 | 100 − 8 = 92 | 完好，罚 0 |
| 3 次磕碰 | 100 − 12 = 88 | 轻损，罚 **250** |
| 任意急刹 / 急转 / 超速 | 0 伤害 | 完好（不弹易碎/温控类 toast） |

**E. 海岸专线 `coast_run`（F=0，T=0.8，Safe=16，Base 1900）**

| 场景 | 计算 | 结果 |
|---|---|---|
| 1 次磕碰 | 100 − 12 = 88 | 轻损，罚 **190** |
| 3 次磕碰 | 100 − 36 = 64 | 轻损，罚 190 |
| 4 次磕碰 | 100 − 48 = 52 | 重损，罚 **475** |
| 0 撞、超速 5 s | 100 − 2.4×5 = 88 | 轻损，罚 190（`−2.4/s`） |
| 正常自动 14.87 m/s（UpPower 3） | 0 | 100，完好（`cargoOver=0.0`） |

**F. 城市鲜配 `city_run`（F=0.35，T=0.8，Safe=16，Base 2200，WIP）**

| 场景 | 计算 | 结果 |
|---|---|---|
| 1 次磕碰 | 100 − (4+5.6+8) = 82.4 → 82 | 轻损，罚 **220** |
| 2 次磕碰 | 100 − 35.2 = 64.8 → 65 | 轻损，罚 220 |
| 3 次磕碰 | 100 − 52.8 = 47.2 → 47 | 重损，罚 **550** |
| 1 次急刹 | −6×0.35 = −2.1 → 97.9 → 98 | 完好（罚 0） |
| 1 次急转 | −5×0.35 = −1.75 → 98.25 → 98 | 完好 |
| 超速 5 s | −2.4×5 = −12 → 88 | 轻损，罚 220 |

### 3.7 阈值标定与自动演示余量（**离线逐帧复刻源码演算**，非 UE 实跑）

> 方法：把 `ShanhaiRoute::Build/FrameAt/Nearest`（Catmull-Rom + 2 m 重采样）、`TickTruck` 的纵向/转向/护栏、`ShanhaiAuto.cpp` 的 lane assist（`AutoSteer/AutoThrottle`）按源码 1:1 复刻成数值演算，`Dt` 取 1/60、1/30、0.05 三档交叉验证（结果一致，±0.2 以内）。目的：**在写代码前就确认阈值不会误伤 5 个既有自动脚本 + 新的 `cargo` 脚本**，并给出 `cargo` 的期望值。合并实跑后以日志为准（日志 tail 的 `cargoOver` 就是证据）。

| 场景（lane assist 正常驾驶） | 自动目标（m/s） | 实测最高速度 UpPower 0 / 1 / 2 / 3（m/s） | 最大横向加速度（m/s²） | 最大 `AutoSteer` 轴输入 | 与 `SafeSpeed=16` 的关系 |
|---|---|---|---|---|---|
| 山路 `shots` 段（~14.2 s） | 12.5+Up | **11.85 / 12.86 / 13.87 / 14.87** | 1.2 | 0.30 | 最高升级仍差 1.13 m/s → 不超速 |
| 海岸 `coast` 段（~13.6 s） | 12.5+Up | **11.85 / 12.86 / 13.87 / 14.87** | 0.2 | 0.31 | 同上 |
| 高速 `highway` 段（12 s） | 21+Up | **17.28 / 18.67 / 20.05 / 21.43** | 1.6 | 0.39 | `hw_express` 是易碎、`Temp=0` ⇒ 不适用超速（`SafeSpeed=0`） |
| `garage` 两单（各 ~3.2–3.9 s） | 21+Up | 10.16 / 11.00 / 11.84 / 12.68 | 0.5 | 0.39 | 易碎、`Temp=0` ⇒ 不适用；速度也未到 16 |
| 运河 `shots` 段 | 5.6（实测稳态 ≈4.9） | — | — | — | 运河无超速规则；自动 `AutoBrake` 0（编译兜底 0.6 < 0.85）→ 无急停 |

**`cargo` 脚本三组故意驾驶（用于定期望值）**

| 场景 | 条件 | 演算结果（UpPower 0 / 1 / 2 / 3） |
|---|---|---|
| D 超速：`mtn_cold` **全油门 + lane assist 循线 13.5 s** | 首次 >16 m/s 时刻：9.30 / 7.63 / 6.53 / 5.70 s；超速累计 4.18 / 5.85 / 6.97 / 7.77 s；全程 0 撞、最大横向加速度 3.78 < 6.0（不触发急转）、无制动 | 完整度 **87.45 / 82.45 / 79.10 / 76.70** → `cargo=87 / 82 / 79 / 77`，全部 **轻损**、`cargoPenalty=168`；最高速度 18.76 / 20.24 / 21.73 / 23.21 m/s |
| B 急刹：`hw_express` 自动加速到 t=3.0 s 后**满舵刹车 0.60 s** | t=3.0 s 速度 8.45 / 9.15 / 9.85 / 10.55 m/s；满舵减速度 ≈10.9 m/s²；t≈3.30 s 达到 0.30 s 持续 → 触发 1 次；0.60 s 内只触发 1 次（冷却 2.0 s） | 完整度 **94.0**（四档升级一致）→ `cargo=94`、`cargoGrade=0`、`cargoPenalty=0`、`cargoOver=0.0` |
| C 三撞：`hw_express` 在 t=3.0 / 4.8 / 6.6 s 把车横向甩出护栏外（`Lat≈9.6 > Limit 9.0`） | 三帧各触发 1 次既有 `Hit`（t≈3.03 / 4.83 / 6.63 s；每次速度 ×0.7 后 1.8 s 内已恢复 >1.8 m/s，`ScrapeCooldown=1.4 s` 已过期；lane assist 能把车拉回）；0 次急刹/急转/超速 | 完整度 **40.0**（3×20）→ `cargo=40`、`cargoGrade=2`、`cargoPenalty=525`、`cargoOver=0.0` |

**结论**：`SafeSpeed=16.0`、`BrakeDecelMin=7.5`、`TurnLatAccelMin=6.0` 三个阈值对自动驾驶都有 ≥1.1 m/s / ≥1.4× 的余量；**现有 lane assist 的自动目标（12.5+Up、21+Up）一行不改**，`shots`/`coast` 在最高动力升级下也到不了 16；`hw_express` 的易碎不受高速影响。**唯一的未知是城市合同合并后的自动目标/速度**——按 §2.4 复核，必要时把 `city_run.SafeSpeed` 调高或设为 0。

### 3.8 参数集中表（全部放进 `ShanhaiCareer.h` 的 `namespace ShanhaiCargo`，禁止散落魔数）

| 常量 | 值 | 用途 |
|---|---|---|
| `IntactMinPct` / `LightMinPct` | `90` / `60` | 档位边界（整数百分比） |
| `PenaltyLight` / `PenaltyHeavy` | `0.10f` / `0.25f` | 轻损 / 重损扣款占 `BaseReward` 比例 |
| `HitBase` / `HitFragile` / `HitCold` | `4.0f` / `16.0f` / `10.0f` | 磕碰：`4 + 16F + 10T` |
| `BrakeFragile` / `TurnFragile` / `CanalBrakeFragile` | `6.0f` / `5.0f` / `4.0f` | 急刹 / 急转 / 运河急停（×F） |
| `OverspeedDrainPerSec` | `3.0f` | 超速每秒扣（×T） |
| `BrakeInputMin` | `0.85f` | 急刹/急停只认接近踩死的刹车输入（排除自动 ≤0.6） |
| `BrakeDecelMin` / `BrakeHoldSec` | `7.5f` m/s² / `0.30f` s | 卡车急刹判定 |
| `TurnLatAccelMin` / `TurnHoldSec` | `6.0f` m/s² / `0.25f` s | 卡车急转判定 |
| `CanalBrakeDecelMin` / `CanalBrakeHoldSec` | `2.2f` m/s² / `0.40f` s | 运河急停判定 |
| `EventCooldownSec` | `2.0f` | 急刹/急转/急停共享伤害冷却 |
| `WarnIntervalSec` | `4.0f` | 持续超速 toast 的最小间隔（HUD pill 不受限，持续显示） |

内联 helper（全部在 `ShanhaiCareer.h`，供 Career / GameMode / Truck / Canal / UI / Auto 共用）：

```cpp
	inline const TCHAR* GradeName(int32 Grade) { return Grade <= 0 ? TEXT("完好") : (Grade == 1 ? TEXT("轻损") : TEXT("重损")); }
	inline const TCHAR* TypeTag(EShanhaiCargoType Type) { /* General→重货 / Fragile→易碎 / ColdChain→温控 / FragileColdChain→温控·易碎 */ }
	inline float PenaltyRate(int32 Grade) { return Grade == 1 ? PenaltyLight : (Grade == 2 ? PenaltyHeavy : 0.f); }
	inline float HitDamage(const FShanhaiContractDef& D) { return HitBase + HitFragile * D.Fragility + HitCold * D.TempSensitivity; }
	inline float BrakeDamage(const FShanhaiContractDef& D) { return BrakeFragile * D.Fragility; }
	inline float TurnDamage(const FShanhaiContractDef& D) { return TurnFragile * D.Fragility; }
	inline float CanalBrakeDamage(const FShanhaiContractDef& D) { return CanalBrakeFragile * D.Fragility; }
	inline float OverspeedDamagePerSec(const FShanhaiContractDef& D) { return OverspeedDrainPerSec * D.TempSensitivity; }
```

> 以上 helper 都是 `inline`、纯函数、不依赖 UObject/世界，**可以单元测试 / 离线算**；`Career.cpp` 只需 include 自己的头。放在 `FShanhaiContractDef` 定义之后、`ShanhaiCareer` 命名空间内（或并列命名空间）即可。

---

## 4. 状态与计算位置（逐文件、逐函数、可直接照做）

> 顺序即建议实现顺序：**4.1 数据/结算 → 4.2 结构体 → 4.3/4.4 驾驶模拟 → 4.5 结算与 UI 数据 → 4.6 绘制 → 4.7 自动脚本**。
> 行号 = 合并城市前基线（`2448b6d`）；每个锚点都给了唯一文本，合并后先 grep 再改（§8.3）。

### 4.1 `ShanhaiCareer.h` / `ShanhaiCareer.cpp`

**`ShanhaiCareer.h`**

1. 在 `FShanhaiContractDef` 之前加 `enum class EShanhaiCargoType : uint8 { … };`（§2.1）。
2. `FShanhaiContractDef` 的 `Weather` 之后追加 5 个字段（§2.2）。
3. 在 `FShanhaiContractDef` 之后、`FShanhaiCareer` 之前（或 `namespace ShanhaiCargo` 紧跟在 `ShanhaiCareer` 命名空间内）加 `namespace ShanhaiCargo { 常量 + 内联 helper }`（§3.8 全量代码）。
4. `FRunOutcome`（h:88–106）末尾追加 `CargoPct / CargoGrade / CargoPenalty`（§3.5 ①，全部 `= 0`）。
5. `ApplyRun` 声明（h:108）末尾追加 `, float CargoIntegrity = 100.f`（默认值只写这里）。
6. **不要动**：`FShanhaiCareer` 所有字段、`Version`、`Defaults()`、`LoadOrMigrate()`、`Save()`、`DebugSummary()`、`Achievements()`、成就解锁条件。`DebugSummary` 的字符串格式保持原样（日志既有前缀 grep 依赖它）。

**`ShanhaiCareer.cpp`**

1. `Contracts()`（50–74 行）：在现有 `Add(...)` 与限时循环之后、`return List;` 之前加 §2.3 的 cargo 赋值 `for` 循环。**不要改现有 `Add` 行**（city-builder 也在改这里；合并后只加自己的循环）。
2. `ApplyRun`（226–294 行）：
   - 签名补 `float CargoIntegrity`（cpp 处**不要**再写 `= 100.f`）。
   - 在 `Out.BaseReward` 已确定（232 行）之后、`Out.Reward`（250 行）之前插入 §3.5 ② 的三行 cargo 计算（建议放在 `Out.StreakBonus` 计算之后、`Out.Reward` 之前，读起来最清楚）。
   - `Out.Reward` 行改为 `… + Out.StreakBonus - Out.CargoPenalty;`（§3.5 ③）。
   - 其余（`CleanBonus` 235 行、`CleanStreak` 246–249 行、`XP` 267–275 行、成就 277–292 行）**一个字不改**。
   - 注意：`Out.BaseReward` 是 `D ? D->BaseReward : DefBase` 的结果；用 `Out.BaseReward` 算扣款，未知合同也能正确算。
3. 不需要新 include（`FMath`、`TCHAR` 都已有）。不需要新 .cpp。
4. 可选：在 `Contracts()` 的 cargo 循环处留一行注释「数值见 docs/DESIGN_M3_CARGO.md §2.3」。

**`ApplyRun` 改完后的关键片段（示意，插入位置已标）**

```cpp
		// M3.2 clean streak: …（原 245–249 行，保持不动）
		C.CleanStreak = (Hits == 0) ? (C.CleanStreak + 1) : 0;
		Out.CleanStreak = C.CleanStreak;
		Out.StreakBonus = FMath::Min(C.CleanStreak, 5) * 40;
		C.BestStreak = FMath::Max(C.BestStreak, C.CleanStreak);
		// ---- M3 cargo settlement（只扣不加；完好档为 0 ⇒ 既有 reward 不变）----
		Out.CargoPct = ShanhaiCargo::PctOf(CargoIntegrity);
		Out.CargoGrade = ShanhaiCargo::GradeOfPct(Out.CargoPct);
		Out.CargoPenalty = FMath::RoundToInt(ShanhaiCargo::PenaltyRate(Out.CargoGrade) * (float)Out.BaseReward);
		Out.Reward = Out.BaseReward + Out.CleanBonus + Out.GarageBonus + Out.WeatherBonus + Out.TimeBonus + Out.EcoBonus + Out.StreakBonus - Out.CargoPenalty;

		C.Money += Out.Reward + Out.DriverIncome;
		…（其余原样）
```

> 不要把扣款塞进 `CleanBonus` 或 `BaseReward`（会污染车库 8%、天气 10%、`reward` 日志语义与 `LastRewardNote`）；它必须是独立末项。

### 4.2 `ShanhaiGameMode.h`

**`FTruckSim`（h:116–139）末尾追加**：

```cpp
	// ---- M3 cargo（初始即满货；ResetTruckSim 的 Truck = FTruckSim() 也会归位）----
	float CargoIntegrity = 100.f;   // 0..100 货物完好度
	float CargoWarnCooldown = 0.f;  // 超速提示 toast 最小间隔（4 s）
	float BrakeHold = 0.f;          // 连续满足急刹条件的秒数
	float TurnHold = 0.f;           // 连续满足急转条件的秒数
	float OverspeedTime = 0.f;      // 本程累计超速秒数（仅温控；诊断/日志 cargoOver）
	float CargoEventCooldown = 0.f; // 急刹/急转共享冷却（2 s）
```

**`FCanalSim`（h:141–166）末尾追加**（运河只做易碎：磕碰 + 急停；**不需要** `TurnHold/OverspeedTime/CargoWarnCooldown`）：

```cpp
	// ---- M3 cargo（运河：仅易碎茶货的磕碰 + 满舵急停）----
	float CargoIntegrity = 100.f;
	float BrakeHold = 0.f;
	float CargoEventCooldown = 0.f;
```

**`FShanhaiUi`（h:35–106）追加**（放在 `LastRewardNote` 之前的 HUD 区即可）：

```cpp
	// ---- M3 cargo HUD ----
	float Cargo = 1.f;         // 0..1 归一化货物完好度
	int32 CargoGrade = 0;      // 0 完好 / 1 轻损 / 2 重损
	FString CargoLabel;        // 货物短名（鲜货/急件/茶瓷/建材/海货/鲜配）；空则用「货物」
	FString CargoAlert;        // 持续告警（超速 / 轻损 / 重损），空串 = 不画 pill
```

**自动脚本开关（h:401–420 `// autopilot / shots` 区）追加**：

```cpp
	bool bAutoFullThrottle = false;  // M3 cargo 测试：强制全油门制造持续超速（仅 cargo 脚本置 true）
	bool bAutoScriptedBrake = false; // M3 cargo 测试：强制满刹车制造急刹（仅 cargo 脚本置 true）
```

> 这两个开关默认 `false`，既有脚本完全不碰；它们只是覆盖 `AutoThrottle/AutoBrake`，不改变任何物理/阈值。
> **不需要新增方法/成员**：没有 `PrevSpeed` 成员（用 Tick 内局部，避免自动瞬移后的残留值误判急刹，见 §4.3 注）；没有全局开关/存档字段。

### 4.3 `ShanhaiTruck.cpp`

#### (a) `ResetTruckSim()`（517–534 行）——显式初始化

在 `Truck.Condition = 1.f;`（530 行）之后加：

```cpp
	// M3 cargo：新一程满货、所有计时清零（Truck = FTruckSim() 已带默认值，这里显式写出便于阅读）
	Truck.CargoIntegrity = 100.f;
	Truck.CargoWarnCooldown = 0.f;
	Truck.BrakeHold = 0.f;
	Truck.TurnHold = 0.f;
	Truck.OverspeedTime = 0.f;
	Truck.CargoEventCooldown = 0.f;
```

> `ResetTruckSim` 由 `EnterMenu / StartMode / StartHighway / StartCoast / StartCity(合并后) / StartContract→… / RestartMode` 全部走到 ⇒ **重开、换合同、R 重来、回菜单再进都自动 100%**。
> ⚠ `StartContract`（GameMode:733–754）是先调 `StartMode/StartHighway/StartCoast/StartCity`（内部 `ResetTruckSim`）**再**在 751 行写 `Career.ActiveContract = Id` 的。所以 **`Reset*Sim` 不要按 `Career.ActiveContract` 初始化任何货类相关值**（那时还是旧值）；货类一律在 `Tick*` / `FinishRun` / `RefreshUi` 里现查 `FindContract(Career.ActiveContract)`。本设计已经遵守这一点（Reset 只写 100 和 0）。

#### (b) `TickTruck()` 顶部（538–542 行附近）

在 `const float PrevSpeed = T.Speed;`（542 行）之后加：

```cpp
	// M3 cargo：按当前合同取规则（未知合同 = 无货损；找不到时保持满货）
	const FShanhaiContractDef* CargoDef = ShanhaiCareer::FindContract(Career.ActiveContract);
	const float CargoFrag = CargoDef ? CargoDef->Fragility : 0.f;
```

> `PrevSpeed` 是既有局部变量（542 行），**不要**新增成员；自动脚本的瞬移发生在 `UpdateAuto`（Tick 前），下一帧 `TickTruck` 开头取到的 `PrevSpeed` 已是瞬移后的 `Speed`（例如 0），不会把瞬移当急刹。

#### (c) 速度积分之后、护栏推回之前（586–587 行之后）

```cpp
	// M3 cargo：只量「制动/阻力」造成的减速度（在护栏/端点改写 Speed 之前取），避免把撞栏当急刹
	const float SpeedAfterBrake = T.Speed;
	const float BrakeDecel = (PrevSpeed - SpeedAfterBrake) / FMath::Max(Dt, 0.001f);
```

> 放在 587 行 `T.Speed = FMath::Clamp(…)` 之后、`SpeedNorm`/`Steer`/`YawRate` 计算之前即可；`SpeedAfterBrake` 之后 `T.Speed` 再被护栏（629）、端点（609/616）改写都不影响 `BrakeDecel`。`YawRate`（597 行）仍在函数作用域内，末尾 cargo 块可直接用。

#### (d) 既有 Hit 块（625–633 行）内 —— `T.Hits++` 之后

把原来的 `ShowToast(…)` 换成「带货物百分比」的版本；`CargoDef` 为空时退回原 toast：

```cpp
		if (T.ScrapeCooldown <= 0.f && FMath::Abs(T.Speed) > 1.8f)
		{
			T.Hits++;
			T.Condition = FMath::Max(0.25f, T.Condition - 0.08f);
			T.Speed *= 0.70f;
			T.Shake = 0.55f;
			T.ScrapeCooldown = 1.4f;
			float HitDmg = 0.f;
			if (CargoDef)
			{
				HitDmg = ShanhaiCargo::HitDamage(*CargoDef);
				T.CargoIntegrity = FMath::Clamp(T.CargoIntegrity - HitDmg, 0.f, 100.f);
				UE_LOG(LogTemp, Display, TEXT("[Shanhai] Cargo hit: dmg=%.1f integrity=%.1f hits=%d"), HitDmg, T.CargoIntegrity, T.Hits);
				ShowToast(TEXT("与护栏发生剐蹭 · 减速慢行"),
					FString::Printf(TEXT("车况 -8%%  ·  当前 %d%%  ·  货物 -%d%% → %d%%"), FMath::RoundToInt(T.Condition * 100.f), FMath::RoundToInt(HitDmg), ShanhaiCargo::PctOf(T.CargoIntegrity)),
					Amber, 2.2f);
			}
			else
			{
				ShowToast(TEXT("与护栏发生剐蹭 · 减速慢行"), FString::Printf(TEXT("车况 -8%%  ·  当前 %d%%"), FMath::RoundToInt(T.Condition * 100.f)), Amber, 2.2f);
			}
		}
```

> 只有既有 `Hits++` 真正发生的帧才扣货 ⇒ 与 `ScrapeCooldown`（1.4 s）天然一一对应；低速（`|Speed|≤1.8`）蹭栏不计 Hit、也不扣货。`HitDmg` 是 `4 + 16F + 10T`；重货 4、山路 14、海岸 12、运河 16.8、高速 20、城市 17.6。

#### (e) `TickTruck()` 末尾（657 行 `T.bCanInteract = …` 之后）——急刹 / 急转 / 持续超速

```cpp
	// =====================================================================================
	//  M3 cargo integrity：急刹（易碎）→ 急转（易碎）→ 持续超速（温控）
	// =====================================================================================
	T.CargoWarnCooldown = FMath::Max(0.f, T.CargoWarnCooldown - Dt);
	T.CargoEventCooldown = FMath::Max(0.f, T.CargoEventCooldown - Dt);
	if (CargoDef)
	{
		if (CargoFrag > 0.f)
		{
			// (1) 急刹：接近踩死的制动 + 真实减速度 ≥7.5 m/s² + 连续 ≥0.30 s
			const bool bHardBrake = (Brake >= ShanhaiCargo::BrakeInputMin) && (BrakeDecel >= ShanhaiCargo::BrakeDecelMin) && (T.CargoEventCooldown <= 0.f);
			T.BrakeHold = bHardBrake ? (T.BrakeHold + Dt) : 0.f;
			if (T.BrakeHold >= ShanhaiCargo::BrakeHoldSec)
			{
				const float Dmg = ShanhaiCargo::BrakeDamage(*CargoDef);
				T.BrakeHold = 0.f;
				T.CargoEventCooldown = ShanhaiCargo::EventCooldownSec;
				T.CargoIntegrity = FMath::Clamp(T.CargoIntegrity - Dmg, 0.f, 100.f);
				UE_LOG(LogTemp, Display, TEXT("[Shanhai] Cargo brake: dmg=%.1f integrity=%.1f"), Dmg, T.CargoIntegrity);
				ShowToast(TEXT("急刹 · 易碎货物受震"), FString::Printf(TEXT("货物 -%d%%  ·  当前 %d%%"), FMath::RoundToInt(Dmg), ShanhaiCargo::PctOf(T.CargoIntegrity)), Amber, 2.2f);
			}
			// (2) 急转：|Speed × YawRate| ≥6.0 m/s² 连续 ≥0.25 s
			const float LatAccel = FMath::Abs(T.Speed * YawRate);
			const bool bHardTurn = (LatAccel >= ShanhaiCargo::TurnLatAccelMin) && (T.CargoEventCooldown <= 0.f);
			T.TurnHold = bHardTurn ? (T.TurnHold + Dt) : 0.f;
			if (T.TurnHold >= ShanhaiCargo::TurnHoldSec)
			{
				const float Dmg = ShanhaiCargo::TurnDamage(*CargoDef);
				T.TurnHold = 0.f;
				T.CargoEventCooldown = ShanhaiCargo::EventCooldownSec;
				T.CargoIntegrity = FMath::Clamp(T.CargoIntegrity - Dmg, 0.f, 100.f);
				UE_LOG(LogTemp, Display, TEXT("[Shanhai] Cargo turn: dmg=%.1f integrity=%.1f"), Dmg, T.CargoIntegrity);
				ShowToast(TEXT("急转 · 易碎货物受挤"), FString::Printf(TEXT("货物 -%d%%  ·  当前 %d%%"), FMath::RoundToInt(Dmg), ShanhaiCargo::PctOf(T.CargoIntegrity)), Amber, 2.2f);
			}
		}
		// (3) 持续超速（温控）：Speed > SafeSpeed 时每秒 −3.0×T；无回冷
		if (CargoDef->SafeSpeed > 0.f && CargoDef->TempSensitivity > 0.f && T.Speed > CargoDef->SafeSpeed)
		{
			const int32 Before = ShanhaiCargo::GradeOfPct(ShanhaiCargo::PctOf(T.CargoIntegrity));
			const float Rate = ShanhaiCargo::OverspeedDamagePerSec(*CargoDef);
			T.OverspeedTime += Dt;
			T.CargoIntegrity = FMath::Clamp(T.CargoIntegrity - Rate * Dt, 0.f, 100.f);
			const int32 After = ShanhaiCargo::GradeOfPct(ShanhaiCargo::PctOf(T.CargoIntegrity));
			if (T.CargoWarnCooldown <= 0.f)
			{
				T.CargoWarnCooldown = ShanhaiCargo::WarnIntervalSec;
				ShowToast(TEXT("温控告急 · 持续超速"), FString::Printf(TEXT("冷机升温 -%.1f%%/秒  ·  当前 %d%%"), Rate, ShanhaiCargo::PctOf(T.CargoIntegrity)), Amber, 2.4f);
			}
			if (After > Before)
			{
				// 跨档提醒；同一帧里覆盖上面的超速 toast（HUD pill 不受影响）
				ShowToast(After >= 2 ? TEXT("货物重损 · 送达将扣 25% 基础运费") : TEXT("货物轻损 · 送达将扣 10% 基础运费"),
					FString::Printf(TEXT("当前完好 %d%%  ·  松油门可停止升温"), ShanhaiCargo::PctOf(T.CargoIntegrity)), Amber, 2.6f);
			}
		}
	}
	else
	{
		T.BrakeHold = 0.f; T.TurnHold = 0.f; // 未知合同：不积攒
	}
```

**实现要点 / 易错点**

- **顺序**：必须在 `T.Speed`、`YawRate`、`BrakeDecel` 都算完之后。`YawRate`（597 行）在 `if (FMath::Abs(Lat) > Limit)` 等块之外，是函数级局部；`BrakeDecel`、`SpeedAfterBrake` 同（§4.3c）。
- **`CargoEventCooldown` 必须计入 `bHardBrake/bHardTurn` 条件**：否则一次长刹在 `BrakeHold` 清零后 0.30 s 又会触发。计入后，刹车事件在 cooldown 期间 `BrakeHold` 归零，冷却结束需再连续 0.30 s 才会再次触发（实刹停 <2.3 s ⇒ 一脚最多一次）。
- **`Brake` 还是原始输入**：`TickTruck` 里 `Brake` 形参（玩家 0/1；自动 `AutoBrake` 0 或编译兜底 0.55）在本函数没被改写（`bCruise` 分支会局部改写 `Brake`；当前 `T.bCruise` 从未被置 true，见 §8.4 风险）。`BrakeInputMin=0.85` 把自动兜底 0.55/0.6 挡在外面。
- **`LatAccel`**：手刹/护栏/瞬移都不影响 `YawRate`；`T.Speed` 已 clamp。自动正常最大 1.6、满油 3.78 < 6.0。
- **`Overspeed`**：只对 `SafeSpeed>0 && TempSensitivity>0` 的合同进入；`T.Speed > SafeSpeed` 是前进速度。`OverspeedTime` 累加所有超速帧（即使完好度已扣到 0 也继续累计，用于 `cargoOver`）。
- **toast 冲突**：同帧多次 `ShowToast` 以后者为准；hits/brake/turn/超速各有自己的 toast，跨档提醒只与超速 toast 可能同帧（有意覆盖）。HUD 的 pill 是 `RefreshUi` 算的持续状态，不受 toast 影响。
- **不要**在 `TickTruck` 里调用 `FinishRun` 或改 `Elapsed`；不要动 `Condition/Fuel/Hits` 的既有公式（货损与车况独立）。

### 4.4 `ShanhaiCanal.cpp`

#### (a) `ResetCanalSim()`（840–886 行）

在 `Canal.Shake = 0.f;`（866 行）之后（或 `Canal.StageDone` 循环后）加：

```cpp
	// M3 cargo：新一程满货
	Canal.CargoIntegrity = 100.f;
	Canal.BrakeHold = 0.f;
	Canal.CargoEventCooldown = 0.f;
```

> `Canal = FCanalSim()`（852 行 + `L<10` 早退分支 845 行）已用默认值归位；显式写一遍便于阅读。`ResetCanalSim` 由 `EnterMenu(Canal) / StartMode(Canal) / EnterGarage→EnterMenu(Truck)` 等走到 → 重开/换合同/回菜单都 100%。

#### (b) `TickCanal()` 顶部（`C.Elapsed += Dt;` 901 行附近）

在 900 行 clamp 之后、901 行之前加：

```cpp
	const float PrevSpeed = C.Speed; // M3 cargo：本帧初速度（急停减速度用；局部变量，不新增成员）
	const FShanhaiContractDef* CargoDef = ShanhaiCareer::FindContract(Career.ActiveContract);
	const float CargoFrag = CargoDef ? CargoDef->Fragility : 0.f;
```

#### (c) 速度积分之后、转向/端点推回之前（929 行 `C.Speed = FMath::Clamp(… , -MaxRev, MaxFwd);` 的 `else` 块结束之后）

```cpp
	// M3 cargo：真正由制动产生的减速度（端点 clamp 前取，避免把到尽头当急停）
	const float SpeedAfterBrake = C.Speed;
	const float BrakeDecel = (PrevSpeed - SpeedAfterBrake) / FMath::Max(Dt, 0.001f);
```

#### (d) 既有 Hit 块（973–982 行）内 —— `C.Hits++` 之后

```cpp
		if (C.ScrapeCooldown <= 0.f)
		{
			C.Hits++;
			C.Hull = FMath::Max(0.25f, C.Hull - 0.07f);
			C.Speed *= 0.65f;
			C.Shake = 0.5f;
			C.ScrapeCooldown = 1.5f;
			float HitDmg = 0.f;
			if (CargoDef)
			{
				HitDmg = ShanhaiCargo::HitDamage(*CargoDef);
				C.CargoIntegrity = FMath::Clamp(C.CargoIntegrity - HitDmg, 0.f, 100.f);
				UE_LOG(LogTemp, Display, TEXT("[Shanhai] Cargo hit: dmg=%.1f integrity=%.1f hits=%d"), HitDmg, C.CargoIntegrity, C.Hits);
				ShowToast(TEXT("船身擦到石驳岸 · 慢些转舵"),
					FString::Printf(TEXT("船体 -7%%  ·  当前 %d%%  ·  货物 -%d%% → %d%%"), FMath::RoundToInt(C.Hull * 100.f), FMath::RoundToInt(HitDmg), ShanhaiCargo::PctOf(C.CargoIntegrity)),
					CanalAmber, 2.2f);
			}
			else
			{
				ShowToast(TEXT("船身擦到石驳岸 · 慢些转舵"), FString::Printf(TEXT("船体 -7%%  ·  当前 %d%%"), FMath::RoundToInt(C.Hull * 100.f)), CanalAmber, 2.2f);
			}
		}
```

（`CargoDef` 来自 4.4b 顶部；`CargoFrag` 若未用可只取 `CargoDef`，避免未用变量警告。）

#### (e) `TickCanal()` 末尾（1014 行 `C.bCanInteract = …` 之后）——满舵急停（易碎）

```cpp
	// =====================================================================================
	//  M3 cargo integrity：满舵急停（易碎）；运河不做超速/急转
	// =====================================================================================
	C.CargoEventCooldown = FMath::Max(0.f, C.CargoEventCooldown - Dt);
	if (CargoDef && CargoFrag > 0.f)
	{
		const bool bHardAstern = (Brake >= ShanhaiCargo::BrakeInputMin) && (BrakeDecel >= ShanhaiCargo::CanalBrakeDecelMin) && (C.CargoEventCooldown <= 0.f);
		C.BrakeHold = bHardAstern ? (C.BrakeHold + Dt) : 0.f;
		if (C.BrakeHold >= ShanhaiCargo::CanalBrakeHoldSec)
		{
			const float Dmg = ShanhaiCargo::CanalBrakeDamage(*CargoDef);
			C.BrakeHold = 0.f;
			C.CargoEventCooldown = ShanhaiCargo::EventCooldownSec;
			C.CargoIntegrity = FMath::Clamp(C.CargoIntegrity - Dmg, 0.f, 100.f);
			UE_LOG(LogTemp, Display, TEXT("[Shanhai] Cargo brake: dmg=%.1f integrity=%.1f"), Dmg, C.CargoIntegrity);
			ShowToast(TEXT("急停 · 易碎货物受震"), FString::Printf(TEXT("货物 -%d%%  ·  当前 %d%%"), FMath::RoundToInt(Dmg), ShanhaiCargo::PctOf(C.CargoIntegrity)), CanalAmber, 2.2f);
		}
	}
	else
	{
		C.BrakeHold = 0.f;
	}
```

**要点**：`BrakeInputMin=0.85` 排除自动 `AutoBrake`（正常 0，编译兜底 0.6）；`BrakeDecel ≥ 2.2` 是真实制动减速度（全舵 ≈ `2.6 + 0.14v + 0.04` ≈ 2.8–3.0；滑行阻力只有 ~0.1–0.9）；满舵从 ≥约 1.3 m/s 起持续 ≥0.40 s 才触发一次（茶瓷 `−3.2`），低速轻靠/提前松油门不触发；`CargoEventCooldown=2.0 s` 防连发。**运河不进入任何 `Overspeed` 逻辑**（`FCanalSim` 也没有 `OverspeedTime`；`FinishRun` 里运河的 `cargoOver` 恒 0.0）。

### 4.5 `ShanhaiGameMode.cpp`

#### (a) `FinishRun()`（890–971 行）

在 `if (State != EShanhaiState::Playing) { return; }` 等前置语句之后、`if (Mode == EShanhaiMode::Truck)`（900 行）之前，插入统一的「本程数值」并改两处 mode 分支：

```cpp
	// ---- M3 cargo：本程数值（统一在此取，mode 分支与 ApplyRun/日志共用同一份）----
	const bool bCanalRun = (Mode != EShanhaiMode::Truck);
	const int32 RunHits = bCanalRun ? Canal.Hits : Truck.Hits;
	const float RunElapsed = bCanalRun ? Canal.Elapsed : Truck.Elapsed;
	const float RunFuel = bCanalRun ? Canal.Hull : Truck.Fuel;
	const float RunCond = bCanalRun ? Canal.Hull : Truck.Condition;
	const float RunCargo = bCanalRun ? Canal.CargoIntegrity : Truck.CargoIntegrity;
	const float RunOver = bCanalRun ? 0.f : Truck.OverspeedTime;
	const int32 CargoPct = ShanhaiCargo::PctOf(RunCargo);
	const int32 CargoGrade = ShanhaiCargo::GradeOfPct(CargoPct);
	const FString CargoStat = FString::Printf(TEXT("%d%% · %s"), CargoPct, ShanhaiCargo::GradeName(CargoGrade));
	const int32 FinalGrade = FMath::Max((RunHits == 0) ? 0 : (RunHits <= 2 ? 1 : 2), CargoGrade);
	Grade = (FinalGrade == 0) ? TEXT("S") : (FinalGrade == 1 ? TEXT("A") : TEXT("B"));
```

> 原来写在 `if (Mode == Truck) { const int32 Hits = …; Grade = …; }` / 运河分支里的 `Hits/Elapsed` 局部声明随之去掉，统一用上面的 `RunHits/RunElapsed`（否则 shadow 警告）。`Reward = 1680 + …`、`Money += Reward`、`TruckRuns++`、`BestTruck = …`（对应 906–909 / 923–926 行）的**结构保持原样**，只把表达式里的 `Hits/Elapsed` 换成 `RunHits/RunElapsed`——它们是随后会被 career 块覆盖的既有冗余展示值，不要借机删改（减少与 city 的冲突面）。

**卡车分支**（900–916 行）改成：

```cpp
	if (Mode == EShanhaiMode::Truck)
	{
		ResultTitle = (CargoGrade == 2) ? TEXT("货损抵达")
			: (CargoGrade == 1 ? TEXT("微损抵达")
			: (RunHits == 0 ? TEXT("丝滑抵达") : (RunHits <= 2 ? TEXT("稳稳抵达") : TEXT("平安抵达"))));
		ResultSub = bCoastalScene ? TEXT("海岸专线 SH-C1  ·  云岭配送中心 已签收") : (bHighwayScene ? TEXT("山海高速 SH-EX  ·  云岭配送中心 已签收") : TEXT("冷链专线 SH-0427  ·  云岭配送中心 已签收"));
		// 合并 city 后：按 city-builder 的 bCityScene 版本保留/合并 ResultSub（不要覆盖他们的城市文案）
		Reward = 1680 + (RunHits == 0 ? 420 : (RunHits <= 2 ? 180 : 0)); // 旧展示值；后面被 Out.Reward 覆盖（保持原样）
		Money += Reward;
		TruckRuns++;
		BestTruck = (BestTruck <= 0.f) ? Truck.Elapsed : FMath::Min(BestTruck, Truck.Elapsed);
		ResultStats = {
			FString::Printf(TEXT("用时|%02d:%02d"), (int32)RunElapsed / 60, ((int32)RunElapsed) % 60),
			FString::Printf(TEXT("剐蹭次数|%d 次"), RunHits),
			FString::Printf(TEXT("车况|%d%%"), FMath::RoundToInt(Truck.Condition * 100.f)),
			FString::Printf(TEXT("燃油|%d%%"), FMath::RoundToInt(Truck.Fuel * 100.f)),
			FString::Printf(TEXT("货物|%s"), *CargoStat)          // ← M3 新增第 5 行
		};
	}
```

**运河分支**（917–934 行）同样改 `ResultTitle`（货损靠泊 / 微损靠泊 / 丝滑靠泊 / 稳妥靠泊 / 平安靠泊）、`RunHits/RunElapsed`，并在 `ResultStats` 末尾追加：

```cpp
			FString::Printf(TEXT("货物|%s"), *CargoStat)          // ← 第 5 行（三桥通过之后）
```

**career 块（935–969 行）**：原来在 `{}` 里重新声明的 `bCanalRun/RunHits/RunElapsed/RunFuel/RunCond/bHw` 删掉（已在上面定义），调用改为：

```cpp
		const ShanhaiCareer::FRunOutcome Out = ShanhaiCareer::ApplyRun(Career, Career.ActiveContract, bCanalRun, bHw, RunHits, RunElapsed, RunFuel, RunCond, RunCargo);
```

`LastRewardNote` 在 `StreakBonus` 那行之后、`DriverIncome` 之前插入：

```cpp
			if (Out.CargoPenalty > 0) Note += FString::Printf(TEXT(" − %d 货损"), Out.CargoPenalty);
```

（文案示例：`本程 ¥1975 = 2100 基础 + 0 洁净 + 280 时效 + 120 节能 − 525 货损 · 累计 ¥… · 已完成 3 趟`。**只用 `−`（U+2212）+ 空格 + 数字 + 空格 + `货损`，`货损` 两字在最后**，方便 grep `货损`。）

**结算日志（966–968 行）**：把格式串与参数扩成下面这样（既有字段顺序/文本一个字符都不改，只在 `ach=%d of %d` 与 ` | %s` 之间插入 4 个新字段）：

```cpp
		UE_LOG(LogTemp, Display, TEXT("[Shanhai] Career settle: reward=%d base=%d clean=%d garage=%d weather=%d time=%d eco=%d streak=%d drivers=%d xpGain=%d lv=%d to %d ach=%d of %d cargo=%d cargoGrade=%d cargoPenalty=%d cargoOver=%.1f | %s"),
			Out.Reward, Out.BaseReward, Out.CleanBonus, Out.GarageBonus, Out.WeatherBonus, Out.TimeBonus, Out.EcoBonus, Out.StreakBonus, Out.DriverIncome, (int32)FMath::RoundToInt(Out.XPAfter), Out.LevelBefore, Out.LevelAfter,
			(int32)Career.Achievements.Num(), (int32)ShanhaiCareer::Achievements().Num(),
			Out.CargoPct, Out.CargoGrade, Out.CargoPenalty, RunOver,
			*ShanhaiCareer::DebugSummary(Career));
```

> `cargo=` 是**整数百分比**（不是浮点）；`cargoGrade` 0/1/2；`cargoPenalty` 金额；`cargoOver` 秒（1 位小数，仅卡车温控可能 >0，其它恒 0.0）。不要用 `Out.CargoIntegrity` 之类浮点做 `cargo=`，断言按整数写。

#### (b) `RefreshUi()`（1202–1418 行）

1. 1228 行 `Ui.Hint.Reset(); Ui.InteractText.Reset();` 之后加 `Ui.CargoAlert.Reset();`（**每帧先清**，Garage/Map/Ledger/Result 等状态悄悄清掉，不会残留旧告警）。
2. 在 `if (Mode == EShanhaiMode::Truck)`（1347 行）之前取一次 `const FShanhaiContractDef* CargoDef = ShanhaiCareer::FindContract(Career.ActiveContract);`，并设标签：
   ```cpp
   Ui.CargoLabel = (CargoDef && !CargoDef->CargoName.IsEmpty()) ? CargoDef->CargoName : FString(TEXT("货物"));
   ```
3. **卡车分支**（在 `Ui.Condition = Truck.Condition;` 1363 行之后）：
   ```cpp
   // ---- M3 cargo HUD ----
   Ui.Cargo = FMath::Clamp(Truck.CargoIntegrity / 100.f, 0.f, 1.f);
   Ui.CargoGrade = ShanhaiCargo::GradeOfPct(ShanhaiCargo::PctOf(Truck.CargoIntegrity));
   if (CargoDef && CargoDef->SafeSpeed > 0.f && CargoDef->TempSensitivity > 0.f && Truck.Speed > CargoDef->SafeSpeed)
   {
       Ui.CargoAlert = FString::Printf(TEXT("超速 · 限 %d km/h · 冷机升温 −%.1f%%/秒"), FMath::RoundToInt(CargoDef->SafeSpeed * 3.6f), ShanhaiCargo::OverspeedDamagePerSec(*CargoDef));
   }
   else if (Ui.CargoGrade >= 2) Ui.CargoAlert = FString::Printf(TEXT("%s重损 · 送达将扣 25%% 基础运费"), *Ui.CargoLabel);
   else if (Ui.CargoGrade == 1) Ui.CargoAlert = FString::Printf(TEXT("%s轻损 · 送达将扣 10%% 基础运费"), *Ui.CargoLabel);
   ```
   优先级：**超速（持续）> 重损 > 轻损**；三者互斥显示一行（HUD 条本身永远显示当档颜色+文字）。
4. **运河分支**（在 `Ui.Condition = Ui.Progress;` 1404 行之后）同样设 `Ui.Cargo`、`Ui.CargoGrade`，告警只保留重损/轻损两条（无超速）：
   ```cpp
   Ui.Cargo = FMath::Clamp(Canal.CargoIntegrity / 100.f, 0.f, 1.f);
   Ui.CargoGrade = ShanhaiCargo::GradeOfPct(ShanhaiCargo::PctOf(Canal.CargoIntegrity));
   if (Ui.CargoGrade >= 2) Ui.CargoAlert = FString::Printf(TEXT("%s重损 · 送达将扣 25%% 基础运费"), *Ui.CargoLabel);
   else if (Ui.CargoGrade == 1) Ui.CargoAlert = FString::Printf(TEXT("%s轻损 · 送达将扣 10%% 基础运费"), *Ui.CargoLabel);
   ```
   （`CargoDef` 可能为空/`CargoName` 为空；`Ui.CargoLabel` 已兜底「货物」。）
5. **不**在 Result 状态里重算 cargo（1230–1235 的早退保持原样：HUD 背景用上一帧的值）；结算页的数据由 `ResultStats/CargoStat` 提供。

#### (c) Garage 合同行（`RefreshUi` 的 `for (const FShanhaiContractDef& D : ShanhaiCareer::Contracts())`，1253–1259 行）

把 1258 行的 `Ui.ContractRows.Add(...)` 换成下面（**仍是 6 段 `|`，`SP[0..5]` 索引不变；`SP[1]` 里只加前缀**）：

```cpp
			const FString CargoTag = (D.SafeSpeed > 0.f)
				? FString::Printf(TEXT("%s ≤%d km/h"), ShanhaiCargo::TypeTag(D.CargoType), FMath::RoundToInt(D.SafeSpeed * 3.6f))
				: FString(ShanhaiCargo::TypeTag(D.CargoType));
			const TCHAR* LaneName = D.bCanal ? TEXT("运河") : (D.bHighway ? TEXT("高速") : (D.bCoast ? TEXT("海岸") : TEXT("山路")));
			// ↑ 合并 city 后：保留 city-builder 的写法并补上 D.bCity ? TEXT("城市")；不要改 P 的段数/顺序
			Ui.ContractRows.Add(FString::Printf(TEXT("%s|%s · %s  ·  %s|%s  →  %s|¥%d|%d|%s"),
				*D.Title, *CargoTag, *D.Cargo, LaneName, *D.Origin, *D.Dest, D.BaseReward + D.CleanBonus, bLocked ? 1 : 0, *MetaStr));
```

效果示例（`P[1]` 10pt，可用宽 ~290 px）：

- `温控 ≤58 km/h · 冷链鲜货 12.4 t  ·  山路`（≈ 190 px）
- `易碎 · 冷链急件 12.4 t  ·  高速`
- `易碎 · 明前茶与瓷罐  ·  运河`
- `重货 · 钢构件与防水卷材  ·  高速`
- `温控 ≤58 km/h · 冰鲜海货 8.6 t  ·  海岸`
- `温控·易碎 ≤58 km/h · 城配生鲜 9.2 t  ·  城市`（≈ 235 px，最宽一档；仍 <290）

选中摘要（UI.cpp:295–303）复用同一个 `SP[1]`，会自动显示「温控 ≤58 km/h · …」；**不改** `SP` 解析与 `SP[3]` 价格字符串（`RightChop(1)` 仍取 `¥` 后面）。`Ui.GarageSel` 的 clamp / 行数循环 / `ContractRow[]` 全部交给 city-builder 的 6 行版本，本设计不碰。

#### (d) `BeginPlay` 脚本白名单（79–82 行）

```cpp
	else if (AutoName == TEXT("test") || AutoName == TEXT("cockpit") || AutoName == TEXT("highway") || AutoName == TEXT("garage") || AutoName == TEXT("weather") || AutoName == TEXT("coast") || AutoName == TEXT("cargo")) AutoScript = EAutoScript::Test;
```

> 合并 city 后该行已含 `city`，保留它，再加 `cargo`。`shots` 的 `EAutoScript::Shots` 不动。

### 4.6 `ShanhaiUI.cpp`

四处改动（坐标均 1440×900 设计坐标；界面里已有 `T = U.Time` 可用于呼吸动画）：

1. 匿名命名空间加红色：`const FLinearColor Bad = SR(255, 112, 96);`（紧挨 `Good`）。
2. **HUD 状态卡 2 行 → 3 行**（614–628 行）——见 §5.1 的完整替换代码。
3. **HUD 告警 pill**（紧接状态卡之后插入，仍处于 `Playing/Paused/Result` 的 HUD 大 if 内；只 `U.State == Playing` 时画）——见 §5.2。
4. **结算页 5 行行距**（802–813 行）：`const float RY = 360.f + i * 39.f;` → **`const float RY = 352.f + i * 36.f;`**；分隔线 `RY + 30` 不变。其余（卡、标题、礼物盒 542..616、`LastRewardNote` 640、按钮、脚注）**坐标不动**。见 §5.3 的间距核算。
5. **Garage 底栏第 3 行**（355–356 行之后，y=770）——见 §5.4。

> `ShanhaiUI.h` **不用改**（`FLayout` 的 `ContractRow` 由 city-builder 扩 6；本设计不加控件、不加布局字段）。UI.cpp 已 include `ShanhaiGameMode.h` → `ShanhaiCareer.h`，`ShanhaiCargo::*` 与 `U.Cargo*` 都可见。

### 4.7 `ShanhaiAuto.cpp`

只加「测试用覆盖 + 一个新分支」，**不改任何既有脚本的步骤、时长、镜头或截图名**：

1. lane assist 卡车分支（39–48 行）末尾，在原来的 `AutoThrottle/AutoBrake` 赋值之后追加：
   ```cpp
   // M3 cargo 测试覆盖（仅 cargo 脚本把开关置 true；默认 false 时下面两行不改变任何行为）
   if (bAutoScriptedBrake) { AutoThrottle = 0.f; AutoBrake = 1.f; }
   else if (bAutoFullThrottle) { AutoThrottle = bCompiling ? 0.f : 1.f; AutoBrake = bCompiling ? 0.55f : 0.f; }
   ```
   （`AutoSteer` 仍用 lane assist 原值 → 全油门/急刹测试中车仍留在车道内。）
2. 在既有 `TruckToBay` / `CanalTo` lambda（78–99 行）之后加一个 cargo 专用瞄准 lambda：
   ```cpp
   // M3 cargo 测试：把车横向甩到护栏外（下一帧 TickTruck 的 |Lat|>Limit 触发既有 Hit）
   auto ScrapeTruckOnPurpose = [&]()
   {
       const float Limit = bHighwayScene ? 9.0f : 5.45f;
       const FShanhaiRouteFrame F = TruckRoute.FrameAt(Truck.S);
       Truck.Pos = F.Pos + F.Right * (Limit + 0.35f);
   };
   ```
3. 文件末尾（`garage` 分支的 `}` 之后、`UpdateAuto` 的收尾 `}` 之前）追加 `AutoScript == EAutoScript::Test && AutoName == TEXT("cargo")` 分支——**完整代码见 §7.2**。
4. **不改 `TruckToBay`、不改 `CanalTo`、不改既有自动目标速度**（12.5+Up / 21+Up）与任何 `AutoWait`。理由：§3.7 的离线演算显示现有巡航在最高升级下仍不超过 16 m/s；`TruckToBay` 不重置货物 → 既有脚本的结算 tail `cargo=100 … cargoOver=0.0` 就是「自动演示真的没掉货」的证据（而不是被重置掩盖）。若实跑发现某个旧脚本 tail 不是 100，按 §8.4 的兜底处理，**不要**靠重置掩盖。

### 4.8 调用点 / grep 清单（实现后逐条对照）

| 文件:行（基线） | 符号 | 要做什么 |
|---|---|---|
| `ShanhaiCareer.h:108` | `ApplyRun` 声明 | 末尾加 `float CargoIntegrity = 100.f` |
| `ShanhaiCareer.cpp:226` | `ApplyRun` 定义 | 加形参、CargoPct/Grade/Penalty、`Reward … − CargoPenalty` |
| `ShanhaiGameMode.cpp:943` | `ApplyRun` **全仓唯一调用** | 传第 9 参 `RunCargo` |
| `ShanhaiGameMode.cpp:966` | `Career settle` 日志 | 追加 4 个 tail 字段（保留前缀） |
| `ShanhaiGameMode.cpp:890` | `FinishRun` 定义 | 统一取本程数值、FinalGrade、标题、5 行 stats、Note、日志 |
| `ShanhaiAuto.cpp:161 / 238 / 375 / 514 / 571 / 617` | 自动脚本 `FinishRun()` 调用 | **不改**（它们只调 `FinishRun`，不传 cargo；由 `FinishRun` 读 sim） |
| `ShanhaiGameMode.cpp:154 / 164` | 玩家 `E` → `FinishRun()` | 不改 |
| `ShanhaiGameMode.cpp` 内 `ApplyRun(` / `FinishRun(` 其他出现 | 声明/定义/注释 | 无其它调用点；`grep` 确认即可 |
| `ShanhaiAuto.cpp` 全文 | `ApplyRun(` | **0 处**（自动脚本只碰 `FinishRun`） |
| `ShanhaiUI.cpp:802` | `ResultStats` 循环 | `RY = 352 + i*36` |
| `ShanhaiUI.cpp:614–628` | HUD 状态卡 | 3 行 `Meter` + 告警 pill |
| `ShanhaiUI.cpp:296–302` | 选中摘要用 `SP[1]` | 不改（`SP[1]` 已含货类） |
| `ShanhaiUI.cpp:355–356` | Garage 底栏 | 后面加第 3 行（y=770） |
| `ShanhaiGameMode.cpp:80–82` | 脚本白名单 | 加 `cargo` |
| `ShanhaiTruck.cpp:517` / `ShanhaiCanal.cpp:840` | `ResetTruckSim` / `ResetCanalSim` | 显式归位货物字段 |
| `ShanhaiTruck.cpp:625–633` / `ShanhaiCanal.cpp:973–982` | Hit 块 | 扣货 + 新 toast + 日志 |

验证 grep 命令（PowerShell；合并后用来确认没有漏改/没有第二处 ApplyRun）：

```powershell
cd C:\code\driver
Select-String -Path unreal\Source\Shanhai\*.cpp,unreal\Source\Shanhai\*.h -Pattern 'ApplyRun\(|Career settle|FRunOutcome'>  # 只应有 声明/定义/唯一调用/日志
Select-String -Path unreal\Source\Shanhai\*.cpp,unreal\Source\Shanhai\*.h -Pattern 'FinishRun\(\)'                     # 6 个 auto + 2 个玩家 + 1 定义
Select-String -Path unreal\Source\Shanhai\*.cpp,unreal\Source\Shanhai\*.h -Pattern 'CargoIntegrity|CargoPenalty|CargoPct|CargoGrade|CargoAlert|CargoLabel'
```

---

## 5. UI / 文案规格（逐坐标）

> 设计基准 1440×900（`L.S = 1` 时坐标即像素）。颜色沿用现有调色板：`Good`(126,226,156) 绿、`Amber`(255,158,78) 橙、`Cream`、`Muted`、`Teal`；**新增 `Bad = SR(255,112,96)`**（仅 `ShanhaiUI.cpp` 匿名命名空间，`Good` 下面一行）。所有文案是 UTF-8 中文/全角符号，`−` 为 U+2212（与 `¥`、`·` 风格一致）。

### 5.1 HUD 左下状态卡：2 行 → 3 行「燃油/车况/货物」（或 船体/航程/货物）

**替换 `ShanhaiUI.cpp` 614–628 行的整个 `// ---- status card (bottom-left)` 块**（完整代码见 §4.6/§5.1，这里给最终版）：

```cpp
		// ---- status card (bottom-left)：燃油/车况 或 船体/航程 + M3 货物完好度 ----
		{
			const float SX = 28.f, SY = 766.f, SW = 300.f, SH = 108.f;     // 原 796 / 78：顶边上移 30，底边仍是 874
			Box(L0 + 1, SX, SY, SW, SH, 16.f, SR(8, 11, 17, 0.62f), SR(255, 255, 255, 0.08f), 1.f);
			auto Meter = [&](int32 Row, const FString& Label, float Value, const FLinearColor& Col, const FString& ValueText, float BarW = 158.f)
			{
				const float RY = SY + 18.f + Row * 30.f;                    // 784 / 814 / 844
				Text(L0 + 2, Label, SX + 18, RY - 2, 11.5f, Muted, FontRegular);
				Box(L0 + 2, SX + 62, RY + 4, BarW, 5, 2.5f, SR(255, 255, 255, 0.12f));
				Box(L0 + 3, SX + 62, RY + 4, BarW * FMath::Clamp(Value, 0.f, 1.f), 5, 2.5f, Col);
				Text(L0 + 2, ValueText, SX + SW - 18, RY - 3, 12.5f, Cream, FontBold, 1.f);
			};
			Meter(0, bCanal ? TEXT("船体") : TEXT("燃油"), U.Fuel, bCanal ? Good : Amber, FString::Printf(TEXT("%d%%"), FMath::RoundToInt(U.Fuel * 100.f)));
			Meter(1, bCanal ? TEXT("航程") : TEXT("车况"), U.Condition, bCanal ? Teal : Good, FString::Printf(TEXT("%d%%"), FMath::RoundToInt(U.Condition * 100.f)));
			// M3 货物完好度：颜色随档位（绿/橙/红），标签用 CargoName（鲜货/急件/茶瓷/建材/海货/鲜配），值 = 百分比 + 档名
			const FLinearColor CargoCol = (U.CargoGrade >= 2) ? Bad : (U.CargoGrade == 1 ? Amber : Good);
			const FString CargoLabel = U.CargoLabel.IsEmpty() ? FString(TEXT("货物")) : U.CargoLabel;
			const FString CargoTxt = FString::Printf(TEXT("%d%% %s"), FMath::RoundToInt(FMath::Clamp(U.Cargo, 0.f, 1.f) * 100.f), ShanhaiCargo::GradeName(U.CargoGrade));
			Meter(2, CargoLabel, U.Cargo, CargoCol, CargoTxt, 132.f);
		}
```

**布局核算**

| 项 | 值 | 说明 |
|---|---|---|
| 卡片 | `(28, 766, 300×108)` → 右 328 / 下 874 | 原 `(28,796,300×78)` 底边不变；顶边上移 30，上方是空路面（左上有路线卡到 y172，运河阶段表到 y≈346），不遮挡任何既有 HUD |
| 行 y（RY） | 784 / 814 / 844（`SY+18+Row*30`） | 与前两行间距一致（30） |
| 标签 | `x=46`，`11.5pt`，`Muted` | 第 3 行标签是 **`CargoLabel`**（2 个汉字，宽 ≈23 px），不用「货物」（`CargoLabel` 空时兜底「货物」） |
| 条 | `x=90`，宽 **132**（第 3 行）→ 到 222；高 5 | 前两行仍 158 宽（到 248）。货行缩短 26 px 给右侧「87% 轻损」腾位置 |
| 值 | 右对齐 `x=310`，`12.5pt bold`，`Cream` | `100% 完好` ≈ 78 px → 起点 ≈232，距条尾 ≥10 px；`87% 轻损` 更短。极端 `0% 重损` 亦不碰条 |
| 颜色 | 完好 `Good` / 轻损 `Amber` / 重损 `Bad` | 与档位一一对应；数值在 90/60 边界跳色与结算一致（同一 `PctOf`） |
| 动效 | 无（文字/条颜色本身即状态） | pill 有呼吸描边（§5.2）；不新增动画状态 |

其它：`U.Fuel/U.Condition` 在运河里分别是 `Hull` 与 `Progress`（原逻辑），第 3 行两种模式都用真实的 `CargoIntegrity`。数值显示用 `RoundToInt(U.Cargo*100)`，`U.Cargo` 来自 `CargoIntegrity/100` → 与 `PctOf` 一致。

### 5.2 HUD 告警 pill 与 Toast 文案

**持续告警 pill（新增，插在状态卡块之后、speed gauge 之前；只在 `Playing` 时画）**：

```cpp
		// ---- M3 cargo alert pill（左下，状态卡正上方；持续告警，不受 toast 冷却影响）----
		if (U.State == EShanhaiState::Playing && !U.CargoAlert.IsEmpty())
		{
			const float Pulse = 0.5f + 0.5f * FMath::Sin(T * 6.0f);
			const FLinearColor AC = (U.CargoGrade >= 2) ? Bad : Amber;
			Box(L0 + 1, 28, 720, 320, 38, 12.f, SR(8, 11, 17, 0.80f), WithA(AC, 0.45f + 0.45f * Pulse), 1.4f);
			Box(L0 + 2, 40, 732, 3.5f, 14, 1.75f, WithA(AC, 0.95f));
			Text(L0 + 2, U.CargoAlert, 52, 731, 12.f, AC, FontBold);
		}
```

- 位置 `(28, 720, 320×38)` → 底 758，距状态卡顶 766 有 8 px；右端 348，距屏幕中央 hint（470 起）122 px；不会盖到 gauge（656 起）或控制卡（1108 起）。
- `Playing` 才画：`Paused` 时告警隐藏（暂停面板覆盖中央；暂停冻结、恢复后 pill 自动回来），`Result` 时隐藏。呼吸描边 `0.45+0.45×sin(6t)`；红=重损、橙=轻损/超速。
- 文案（在 `RefreshUi` 生成，§4.5b；括号内为最长示例）：

| 条件（优先级从上到下，互斥） | `CargoAlert` 文案 |
|---|---|
| 温控货 `Speed > SafeSpeed`（仅卡车） | `超速 · 限 58 km/h · 冷机升温 −3.0%/秒`（山路）/ `… −2.4%/秒`（海岸/城市） |
| 重损（`Pct ≤ 59`） | `鲜货重损 · 送达将扣 25% 基础运费` |
| 轻损（`60 ≤ Pct ≤ 89`） | `鲜货轻损 · 送达将扣 10% 基础运费` |
| 其它 | 空（不画 pill） |

> 文案宽度：最长约 250 px，pill 内容区 `52..348` = 296 px，富余 ~45 px。若实现后目检仍偏宽，**先**把 pill 宽改 340 或把超速文案缩成 `超速 · 冷机升温 −3.0%/秒`（限速已在 Garage 标记/合同摘要里），**不要**缩字号（11.5→12 是既有节奏）。

**瞬时 Toast（沿用既有 `ShowToast(Text, Sub, Accent, Seconds)`；橙 `Amber`）**——全部文案钉死如下（截图/QA 会看）：

| 事件 | 标题 | 副文案 | 时长 | 备注 |
|---|---|---|---|---|
| 卡车 Hit | `与护栏发生剐蹭 · 减速慢行`（**不变**） | `车况 -8%  ·  当前 92%  ·  货物 -20% → 80%` | 2.2 s | 副文案原为 `车况 -8%  ·  当前 92%`，这里只追加 `  ·  货物 -%d%% → %d%%`；`CargoDef` 空时退回原文案 |
| 运河 Hit | `船身擦到石驳岸 · 慢些转舵`（不变） | `船体 -7%  ·  当前 93%  ·  货物 -17% → 83%` | 2.2 s | 同上；`HitDmg` 显示 `RoundToInt`（16.8→17，100−16.8=83.2→83） |
| 卡车急刹 | `急刹 · 易碎货物受震` | `货物 -6%  ·  当前 94%` | 2.2 s | `−6×Fragility` 四舍五入显示（城市 F=.35 → `-2%`） |
| 卡车急转 | `急转 · 易碎货物受挤` | `货物 -5%  ·  当前 95%` | 2.2 s | `−5×Fragility` 四舍五入 |
| 运河急停 | `急停 · 易碎货物受震` | `货物 -3%  ·  当前 97%` | 2.2 s | 茶瓷 `−3.2` → 显示 `-3%`、当前 `97%`（96.8→97） |
| 持续超速（每 4 s 一次） | `温控告急 · 持续超速` | `冷机升温 -3.0%/秒  ·  当前 87%` | 2.4 s | 由 `CargoWarnCooldown` 节流（首次进入超速立即弹；`速度>安全速度` 且冷却 ≤0 时弹并置 4.0） |
| 超速导致跨入轻损/重损（仅超速期间） | `货物轻损 · 送达将扣 10% 基础运费` / `货物重损 · 送达将扣 25% 基础运费` | `当前完好 87%  ·  松油门可停止升温` | 2.6 s | 同帧覆盖超速 toast；HUD pill 继续显示 |

说明：

- 卡车/运河 Hit 的既有标题、`Condition/Hull` 数值、`ScrapeCooldown` 全不变，只把副文案加长 + 扣货 + 新 `UE_LOG`。
- 同一帧可能同时出现「跨档 toast」与别的（例如 Hit 后紧接着……概率极低）：`ShowToast` 是覆盖式，最后调用的赢——可接受。HUD 的 pill 与货物条是持续状态，独立于 toast。
- 目前 `ShowToast` 的 HUD 副文案框是固定 440 宽（UI.cpp:580），以上最长 34 个字符（约 270–300 px）在框内；不必改框宽。

### 5.3 结算页：第 5 行 + 行距压缩 + 标题/评级/明细

**布局（`ShanhaiUI.cpp` 802–813 行）**：只改两处数字——`RY = 360 + i*39` → **`RY = 352 + i*36`**；分隔线 `RY + 30` 保持。其余全部不动。

| 元素 | 原 y | 新 y | 备注 |
|---|---|---|---|
| 分割线（标题下） | 338 | 338 | 不动 |
| `ResultStats[0..3]` 顶 | 360 / 399 / 438 / 477 | **352 / 388 / 424 / 460** | 步长 36；每行字高 ≈29 px |
| `ResultStats[4]`（新「货物」） | — | **496** | 文字约 `496..525` |
| 最后一行下分隔线 | 507 | 490（i=3 的 `RY+30`） | 逐行分隔线仍 `i < Num-1` 时画；第 5 行下面不画线 |
| 礼物盒 | 542..616（`RY=548`） | 542..616 | 不动；与最后一行文字底 525 相距 16 px |
| `LastRewardNote` | 640 | 640 | 不动（加长后仍居中一行；仅扣款时变长，见下） |
| 按钮 / 脚注 | 696..748 / 770 | 不动 | |

> 自查：`352 + 4×36 = 496`，496 + 29 = 525 < 542 ✓；第一行 352 距分割线 338 有 14 px（原 22 px，可接受）。若实机字高看起来更挤，可改 `RY = 350 + i*36`（最后一行 494），不要动礼物盒。**上限是 5 行**；将来再加行必须重排礼物盒。

**5 行内容**：

| 模式 | 第 1–4 行（不变） | 第 5 行（新增） |
|---|---|---|
| 卡车 | `用时|00:04`、`剐蹭次数|0 次`、`车况|100%`、`燃油|86%` | **`货物|100% · 完好`**（`CargoStat`；轻损 `87% · 轻损`；重损 `40% · 重损`） |
| 运河 | `用时|00:04`、`磕碰次数|0 次`、`船体|100%`、`三桥通过|3 / 3` | **`货物|100% · 完好`** |

**评级 / 标题 / 金额 / 说明**：完整规则见 §3.5 ④；UI 侧只读 `U.ResultGrade`（S/A/B）、`U.ResultTitle`、`U.ResultStats`、`U.Money`（= 净额 `Out.Reward`）、`U.LastRewardNote`。**不新增字段**；`ResultSub` 不动。

**`LastRewardNote`（`Ui.ResultReward` 前缀）** 有扣款时在 `连洁` 之后、`司机` 之前插入 ` − %d 货损`（U+2212 两侧各一空格）：

- 洁净：`本程 ¥2260 = 1680 基础 + 420 洁净 + 120 节能 + 40 连洁(1连) · 累计 ¥19,416 · 已完成 1 趟`
- 三撞重损：`本程 ¥1975 = 2100 基础 + 0 洁净 + 280 时效 + 120 节能 − 525 货损 · 累计 ¥24,451 · 已完成 3 趟`
- 超速轻损：`本程 ¥2092 = 1680 基础 + 420 洁净 + 120 节能 + 40 连洁(1连) − 168 货损 · 累计 ¥26,543 · 已完成 4 趟`

**结算页三张应有观感（截图验收点）**

1. `ue-cg-02-result-clean.png`：S 橙色徽章 / 「丝滑抵达」/ 5 行明细最后 `货物 100% · 完好` / ¥2260 / 明细行没有「货损」。与旧结果页唯一差别 = 多了第 5 行且行距略紧。
2. `ue-cg-06-result-heavy.png`：**B** / 「货损抵达」/ `货物 40% · 重损` / ¥1975 / 明细含 `− 525 货损`；车况行显示 3 次碰撞后的值（约 76%）。
3. `ue-cg-08-result-overspeed.png`：**A** / 「微损抵达」/ `货物 87% · 轻损` / ¥2092 / 含 `− 168 货损`；剐蹭次数 0、洁净 420 仍全额、连洁 +40 仍在。

**不改** 818 行礼物盒副标题「含零碰撞平稳奖励」与 817 行「本程冷链运费/本程航次酬劳」——罚金由 `− 525 货损` 与第 5 行明示；若想副标题动态化（需要新 Ui 字段），列为二期可选，本设计不做。

### 5.4 Garage 合同板：货类标记（5 行旧版 / 6 行 city 版都适用）

- **数据侧**（`RefreshUi`，§4.5c）：`P[1]` 前缀 `CargoTag`（`温控 ≤58 km/h` / `易碎` / `重货` / `温控·易碎 ≤58 km/h`），格式 `{Tag} · {Cargo}  ·  {Lane}`。六行示例见 §4.5c。**仍是 6 段 `|`**；`SP[0]` 标题、`SP[2]` 起终点、`SP[3]` 价格、`SP[4]` 锁定、`SP[5]` meta 全部不变 → `SP.Num()>=6`、`SP[4]=="1"`、`SP[3].RightChop(1)` 等既有解析零改动。
- **选中摘要**（UI.cpp:295–303）：`SP[1]` 在 108,616（11.5pt），起始宽 ≈540 px → 自动显示 `温控 ≤58 km/h · 冷链鲜货 12.4 t  ·  山路`；`SP[0]`（标题）、`SP[2]`（起点→终点）、`SP[3]`（价格行）不需要改。若想更醒目，可把 668 行 `基础 ¥%s + 洁净奖励` 追加 `  ·  {Tag}`（可选，非必需；不追加也已可见）。
- **底栏第 3 行**（在 UI.cpp:356 的 `基础运费 + 零磕碰奖励 …` 之后新增，y=770；x=720 居中，10pt，`WithA(Cream, 0.46f)`）：

```cpp
		Text(L0 + 10, TEXT("货物完好：≥90% 完好（不扣款） · 60–89% 轻损（扣 10% 基础运费） · <60% 重损（扣 25%） · 易碎怕磕碰/急刹/急转 · 温控怕持续超速"), 720, 770, 10.f, WithA(Cream, 0.46f), FontRegular, 0.5f);
```

  宽约 700 px（720±350）→ 1440 内富余；在 1440×900 与 1920×1080 都不与按钮（650–700）/前两行（724、746）冲突。**若合并后的 city 版已占用 y≈770**（例如加了城市提示行）：把本行与前两行合并或放到 y=790，保持「一条 10pt 说明」即可；本设计只要求规则说明**存在且不被裁切**。
- **6 行布局**：`FLayout::ContractRow[6]`、行高/起始 y、`for i < 6`、`GarageSel` 的 clamp、`1–6` 键都由 city-builder 的合并版决定，本设计**不碰**。若 6 行压到每行 56–60 px（文本仍是两行），`P[1]` 内容不变、x 列不变即可；若实测 `P[1]` 与 `P[2]`（x=942）相撞，按下面顺序缩短：① 去掉 ` km/h`（留 `温控 ≤58`）；② 去掉尾部 ` ·  山路`（车道已在标题/路线里出现）；**不要**缩字号或改列宽。合并后必须补 1 张 6 行合同板截图复核（见 §7.6）。
- **Map / Ledger**：不动。Map 的 6 个 pill 不显示货类；Ledger 不加行（避免改布局与存档/统计）。

### 5.5 其它可选小改动（不阻塞验收）

- 暂停面板副标题（UI.cpp:771）：`计时已暂停 · 碰撞与车况保持原样` → `计时已暂停 · 碰撞、车况与货物保持原样`（可选；1 个字符串）。
- 结算页礼物盒副标题动态化（需新 Ui 字段）：不做。
- 合同开始 toast（`StartContract` 752 行）已较满，**不加**货类文案；Garage 标记 + 底栏说明 + HUD 告警已足够。
- 完成成就/连洁的提示文案不改。

### 5.6 文案总表（便于一次性核对/搜索）

| 位置 | 文案（最终） |
|---|---|
| HUD 条标签 | `鲜货` / `急件` / `茶瓷` / `建材` / `海货` / `鲜配`（`CargoName`；空则 `货物`） |
| HUD 条值 | `100% 完好` / `87% 轻损` / `40% 重损` |
| HUD 告警 | `超速 · 限 58 km/h · 冷机升温 −3.0%/秒`；`鲜货重损 · 送达将扣 25% 基础运费`；`鲜货轻损 · 送达将扣 10% 基础运费` |
| toast | `急刹 · 易碎货物受震` / `急转 · 易碎货物受挤` / `急停 · 易碎货物受震` / `温控告急 · 持续超速` / `货物轻损 · 送达将扣 10% 基础运费` / `货物重损 · 送达将扣 25% 基础运费`；副文案见 §5.2 |
| 结算行 | 标签 `货物`，值 `%d%% · 完好|轻损|重损` |
| 结算标题 | `货损抵达` / `微损抵达` / `货损靠泊` / `微损靠泊`（其它沿用旧标题） |
| 明细注脚 | ` … − %d 货损 · 累计 …` |
| Garage 标记 | `温控 ≤58 km/h` / `易碎` / `重货` / `温控·易碎 ≤58 km/h` |
| Garage 底栏 | 见 §5.4 的一行 |
| 日志键 | `cargo=` `cargoGrade=` `cargoPenalty=` `cargoOver=`；事件 `[Shanhai] Cargo hit|brake|turn:` |
| 文件/截图前缀 | `docs/DESIGN_M3_CARGO.md`；`ue-cg-00…08` |

---

## 6. 存档、兼容性、日志与既有脚本回归

### 6.1 存档：**零改动**

| 项 | 决定 |
|---|---|
| `FShanhaiCareer` | **不新增字段**（不加 BestCargo / TotalCargoLoss / CargoRuns 之类）。理由：货损是每程瞬时值，结算即消费（进 Reward/Money/日志/截图）；存档保持最简，旧档/新档双向兼容，没有迁移分支与读写不一致的风险。 |
| `Version` | 仍 `2`（`Defaults()` 的 `Version = 2`；`Save` 写 `version`）。 |
| `LoadOrMigrate` / `Save` | **一行不改**。旧 `shanhai_career.json`（少字段）走现有默认值；新存档不多键，旧 exe 也能读。 |
| 删档重开 | 与现在一样：删 `unreal/Saved/shanhai_career.json` + `shanhai_save.txt` 后从默认 `Money=17156 / Lv.1 / 1 车库 / 0 司机 / UpPower=0` 起步（`cargo` 的干净档期望值按此，§7.3）。 |
| 要不要记录「最佳货损/累计货损」 | 二期可选（需给 `FShanhaiCareer` 加字段并改 `LoadOrMigrate/Save/DebugSummary`）。**v1 不做**，避免与 city-builder 的存档/成就业绩改动打架。 |

> 实现时请**不要**顺手往 `FShanhaiCareer` 或 `Defaults()` 加东西；`DebugSummary` 也不要改（日志 `| company=…` 的字段顺序被既有 QA 记录引用）。

### 6.2 日志格式

**（1）结算行 —— 唯一改动点在尾部**（`ShanhaiGameMode.cpp:966–968`）：

- 改前（既有前缀，**原样保留**）：
  `[Shanhai] Career settle: reward=%d base=%d clean=%d garage=%d weather=%d time=%d eco=%d streak=%d drivers=%d xpGain=%d lv=%d to %d ach=%d of %d | %s`
- 改后（在 `ach=… of …` 与 ` | ` 之间插入 4 个字段）：
  `[Shanhai] Career settle: reward=%d base=%d clean=%d garage=%d weather=%d time=%d eco=%d streak=%d drivers=%d xpGain=%d lv=%d to %d ach=%d of %d cargo=%d cargoGrade=%d cargoPenalty=%d cargoOver=%.1f | %s`
- 真实样例行（干净档 `cargo` 脚本，基于当前源码字段）：
  `… ach=1 of 8 cargo=100 cargoGrade=0 cargoPenalty=0 cargoOver=0.0 | company=山海联运 money=19416 lv=1 xp=208/600 trucks=1 garages=1 drivers=0 runs=1(truck 1/hw 0/canal 0) clean=1 streak=1/1 ach=1/8 km=1.4`
- 兼容性：任何按 `\[Shanhai\] Career settle:` 定位、或按 `reward=… base=… clean=…` 顺序取的既有解析都还能用；**`reward=` 现在是净额**（含 `− cargoPenalty`），`cargoPenalty=0` 时与旧值完全相等。**不要**把 `cargo=` 叫成 `cargoIntegrity=` 或输出浮点——统一整数，方便 grep/断言。

**（2）事件日志（新增，便于断言「哪一次触发、扣了多少」）**——`UE_LOG(LogTemp, Display, …)`：

| 来源 | 格式 | 示例 |
|---|---|---|
| 磕碰（卡车/运河共用） | `[Shanhai] Cargo hit: dmg=%.1f integrity=%.1f hits=%d` | `[Shanhai] Cargo hit: dmg=20.0 integrity=80.0 hits=1` |
| 卡车急刹 / 运河急停 | `[Shanhai] Cargo brake: dmg=%.1f integrity=%.1f` | `[Shanhai] Cargo brake: dmg=6.0 integrity=94.0` |
| 卡车急转 | `[Shanhai] Cargo turn: dmg=%.1f integrity=%.1f` | `[Shanhai] Cargo turn: dmg=5.0 integrity=95.0` |

> `integrity` 打的是扣后值（带 1 位小数）；`hits` 是 `Hits++` 后的计数。超速是连续量，不逐帧打日志（只靠结算 `cargoOver=` 与 toast/pill），避免刷屏。可选加「跨档」日志 `Cargo grade -> 1 (integrity=…)`（非必需）。

### 6.3 兼容性清单（实现后逐项核对）

- [ ] `ApplyRun` 第 9 参有默认值 `100.f`（仅在 `ShanhaiCareer.h` 写一次；cpp 不重复）；不传参的旧调用编译通过且 `CargoPenalty=0`。
- [ ] `FRunOutcome` 的 3 个新字段都有 `= 0` 默认初始化，且 `Out.Reward` 公式在 `CargoPenalty==0` 时与旧值逐项相等。
- [ ] `ShanhaiAuto.cpp` 里没有任何 `ApplyRun(` 调用（grep 0 处）；6 处 `FinishRun()` 不传参、不改。
- [ ] `Career.ActiveContract` 为未知/空（旧档残留、`FindContract==nullptr`）：`TickTruck/TickCanal/RefreshUi/FinishRun` 均不崩——Tick 不扣货、HUD 标签兜底「货物」、`CargoPct=100/0 罚`、`ApplyRun` 用 `DefBase` 与 `Out.BaseReward` 算。用代码 review + 手工把存档 `activeContract` 改成 `"bogus"` 起一次验证。
- [ ] `ResetTruckSim`/`ResetCanalSim` 把 6/3 个字段归位（默认值 + 显式赋值双保险）；`EnterMenu/StartMode/StartHighway/StartCoast/StartCity/StartContract/RestartMode` 后 `CargoIntegrity==100`。
- [ ] 旧存档（已有 `shanhai_career.json`，含高等级/多升级/高 streak/已完成合同）加载不报错；跑一单价格/升级/成就照旧；`cargo` 旧档不变量通过（§7.3 R 表）。
- [ ] 不改 `Version/DebugSummary/LoadOrMigrate/Save/成就数/投资/资产`。
- [ ] 所有既有脚本的截图数量与文件名不变：`shots 16`、`highway 6`、`weather 6`、`garage 14`、`coast 6`（+ 合并后的 `city` 按 city-builder 验收数）。
- [ ] 既有脚本的结算行 = 旧前缀**逐字段相同**（同一份存档副本对比）+ 新 tail `cargo=100 cargoGrade=0 cargoPenalty=0 cargoOver=0.0`。
- [ ] `ResultStats` 仍动态按 `Num()` 画（5 行），无写死 `4` 的截断残留（UI 循环本来就是 `i < U.ResultStats.Num()`，只需改步长/起点）。
- [ ] 日志中 0 个 `Fatal error` / `Assertion failed`；`cargo` 脚本 4 条 settle、9 张截图（`ue-cg-00…08`）。

### 6.4 既有 5 个脚本 + 城市脚本的回归矩阵（**为什么不坏、看什么**）

| 脚本 | 自动行为（现状） | 预期货物结果 | reward / 截图 影响 | 断言 |
|---|---|---|---|---|
| `shots` | 卡车：山路普通 lane assist ~14 s → 瞬移靠台 → `FinishRun`；运河：5.4 m/s 分段瞬移、0 碰撞 → `FinishRun` | 山路 `Temp=1`，最高 14.87 m/s（UpPower 3）<16：超速 0；无制动（AutoBrake 0）；最大横向 1.2<6；0 撞 ⇒ **100**。运河茶货 0 撞/无急停 ⇒ **100** | 2 条 settle 的既有字段不变；截图仍 16 张 | 2 条 settle 都有 `cargo=100 cargoGrade=0 cargoPenalty=0 cargoOver=0.0`；`ue-01…16` 16 张；0 Fatal |
| `highway` | 高速 lane assist 12 s（目标 21+Up → 最高 21.43）→ 瞬移靠台 → `FinishRun` | 合同 `hw_express`：易碎、`Temp=0`、`SafeSpeed=0` ⇒ 超速不适用；无制动；最大横向 1.6<6；0 撞 ⇒ **100** | 既有字段不变；6 张 | settle tail `cargo=100 … cargoOver=0.0`；`ue-hw-01…06`；0 Fatal |
| `weather` | 车库切正午 → 高速自动 5 s+… → 切阴雨/夜晚/黄昏，**不 `FinishRun`** | 无结算行；驱动段同上（`hw_express` 易碎） ⇒ 即使有货损也无处结算（实际 100） | 6 张不变 | `ue-wx-00…05` 6 张；没有 settle 属正常；0 Fatal |
| `garage` | 车库 → 锁合同 toast → `hw_express` 3.2 s → `FinishRun` → 投资 → 再 `hw_express` → `FinishRun` → Ledger/Map | 两单都是易碎高速、3.9 s、最高 ~12.7 m/s、无制动/横向 0.5、0 撞 ⇒ **100** | 两条 settle 既有字段不变（3306 → 3346 的 streak 递推应保留）；14 张 | 2 条 settle 都 `cargo=100 … cargoOver=0.0`；`reward` 与同档旧版相同（+tail）；`ue-gr-*`/`ue-lg-*`/`ue-map-*` 14 张；0 Fatal |
| `coast` | 海岸 lane assist ~13.6 s（目标 12.5+Up）→ 瞬移靠台 → `FinishRun` | `coast_run` 温控：最高 14.87<16 ⇒ 超速 0；无制动；最大横向 0.2<6；0 撞 ⇒ **100** | 1 条 settle 既有字段不变；6 张 | settle tail `cargo=100 … cargoOver=0.0`；`ue-co-00…05`；0 Fatal |
| `city`（合并后新增） | 按 city-builder 脚本 | **需实测**：正常巡航速度必须 <16 m/s（§2.4）；否则按 §2.4 调 `city_run.SafeSpeed` 或改 `Fragile`/`SafeSpeed=0` | 按 city 验收；`cargo=100` 才算通过 | settle tail `cargo=100 cargoGrade=0 cargoPenalty=0 cargoOver=0.0`；截图数按其验收；0 Fatal |

**对照方法（重要，因自动演示会沿当前存档累计）**：先在**同一份存档副本**上记录改动前的旧版脚本输出（`reward=…` 整行），再把同一存档复制回去跑新版；逐条 settle 去掉末尾 4 个新字段后应**逐字符相等**。或者直接验算 `reward == base+clean+garage+weather+time+eco+streak−cargoPenalty` 且 `cargoPenalty==0`。不要拿两次不同存档的绝对值对比。

上表的「最高速度/横向加速度」来自 §3.7 的离线逐帧复刻（非实跑）；若实跑某旧脚本 tail 出现 `cargoPenalty>0` 或 `cargoOver>0`，按 §8.4 的兜底处理并回报。

---

## 7. 自动测试（`-ShanhaiScript=cargo`）与手工验收

### 7.1 接线（4 处，全部在既有文件里）

1. `ShanhaiGameMode.h`：加 `bool bAutoFullThrottle = false; bool bAutoScriptedBrake = false;`（§4.2）。
2. `ShanhaiGameMode.cpp` `BeginPlay` 白名单加 `cargo`（§4.5d）。
3. `ShanhaiAuto.cpp` lane assist 分支末尾加两个开关的覆盖（§4.7-1）；`TruckToBay` lambda 之后加 `ScrapeTruckOnPurpose`（§4.7-2）。
4. `ShanhaiAuto.cpp` 末尾追加下面的 `cargo` 分支（§7.2）。

> 只有 `cargo` 脚本会把两个开关置 true；`shots/highway/weather/garage/coast/city` 永远 false ⇒ 它们的 lane assist、时长、镜头、截图名完全不变。`shots`（EAutoScript::Shots）不经过这一分支。

### 7.2 `cargo` 分支完整代码（放在 `garage` 分支的 `}` 之后、`UpdateAuto` 收尾 `}` 之前）

```cpp
	else if (AutoScript == EAutoScript::Test && AutoName == TEXT("cargo"))
	{
		// M3 货损验收：合同板货类 → 洁净(温控) → 急刹(易碎) → 三撞重损(易碎) → 全油门超速轻损(温控)
		// 期望日志见 docs/DESIGN_M3_CARGO.md §7.3（干净档逐字；旧档看 R 表不变量）。
		switch (AutoStep)
		{
		// ---- 0–1：合同板（货类前缀 + 底部规则行）；GarageSel=0 选山路冷链 ----
		case 0: EnterGarage(); GarageSel = 0; AutoWait = 1.8f; break;
		case 1: TakeShot(TEXT("ue-cg-00-board.png")); AutoWait = 0.7f; break;

		// ---- A 洁净：mtn_cold（温控）普通自动巡航 4.2 s；不超速/不急刹/不撞 ----
		// 期望：cargo=100 cargoGrade=0 cargoPenalty=0 cargoOver=0.0；S；丝滑抵达
		case 2: StartContract(TEXT("mtn_cold")); bAutoDrive = true; bAutoFullThrottle = false; bAutoScriptedBrake = false; AutoWait = 4.2f; break;
		case 3: TakeShot(TEXT("ue-cg-01-hud-clean.png")); AutoWait = 0.5f; break;
		case 4: FinishRun(); AutoWait = 1.4f; break;
		case 5: TakeShot(TEXT("ue-cg-02-result-clean.png")); AutoWait = 0.7f; break;

		// ---- B 急刹：hw_express（易碎）自动加速 3.0 s 后满刹车 0.60 s → t≈3.30 触发 1 次 −6 → 94 完好 / S / 不扣款 ----
		case 6: StartContract(TEXT("hw_express")); bAutoDrive = true; bAutoFullThrottle = false; bAutoScriptedBrake = false; AutoWait = 3.0f; break;
		case 7: bAutoScriptedBrake = true; AutoWait = 0.60f; break;
		case 8: TakeShot(TEXT("ue-cg-03-hud-brake.png")); bAutoScriptedBrake = false; AutoWait = 0.45f; break;
		case 9: FinishRun(); AutoWait = 1.4f; break;
		case 10: TakeShot(TEXT("ue-cg-04-result-brake.png")); AutoWait = 0.7f; break;

		// ---- C 三撞重损：hw_express，t=3.0 / 4.8 / 6.6 s 各甩出护栏 1 次 → 3×−20 → 40 重损 / B / 扣 525 ----
		case 11: StartContract(TEXT("hw_express")); bAutoDrive = true; bAutoFullThrottle = false; bAutoScriptedBrake = false; AutoWait = 3.0f; break;
		case 12: ScrapeTruckOnPurpose(); AutoWait = 1.8f; break;
		case 13: ScrapeTruckOnPurpose(); AutoWait = 1.8f; break;
		case 14: ScrapeTruckOnPurpose(); AutoWait = 0.7f; break;
		case 15: TakeShot(TEXT("ue-cg-05-hud-heavy.png")); AutoWait = 0.5f; break;
		case 16: FinishRun(); AutoWait = 1.4f; break;
		case 17: TakeShot(TEXT("ue-cg-06-result-heavy.png")); AutoWait = 0.7f; break;

		// ---- D 超速轻损：mtn_cold 全油门 + lane assist 13.5 s → 超速 ~4.2 s → −12.6 → 87 轻损 / A / 扣 168 ----
		case 18: StartContract(TEXT("mtn_cold")); bAutoDrive = true; bAutoFullThrottle = true; AutoWait = 13.5f; break;
		case 19: TakeShot(TEXT("ue-cg-07-hud-overspeed.png")); bAutoFullThrottle = false; AutoWait = 0.f; break;
		case 20: FinishRun(); AutoWait = 1.4f; break;
		case 21: TakeShot(TEXT("ue-cg-08-result-overspeed.png")); AutoWait = 0.7f; break;

		default:
			UE_LOG(LogTemp, Display, TEXT("[Shanhai] Autopilot finished, exiting."));
			FPlatformMisc::RequestExit(false);
			break;
		}
		++AutoStep;
	}
```

**执行流程核对（为什么这些数字是上面的期望）**

- `StartContract` 从 Result 状态直接调用是合法的（玩家在 Result 按 1/2/3 也走它）：`StartContract` → `StartMode/StartHighway` → `Reset*Sim`（满货）→ 设 `State=Playing`；`Career.ActiveContract` 在 `StartContract` 末尾写入。
- A：`StartContract(mtn_cold)` 后第 1 帧 lane assist 尚未跑（State 变 Playing 同帧）→ 1 帧 Throttle=0；之后 `AutoThrottle` 向 12.5 m/s 收敛，4.2 s 最高 ~11.85（UpPower 0）/ 14.87（Up 3）<16；`AutoBrake=0`、0 撞、横 ≤1.2 → 100；`Elapsed ≈ 4.2+0.5+帧 ≈ 4.7 s`。
- B：3.0 s 加速到 8.45 m/s（Up 0）/10.55（Up 3）；第 3.0 s 起 `bAutoScriptedBrake=true` → `AutoThrottle=0, AutoBrake=1`（即使 `bCompiling` 也覆盖为满刹，见 §4.7-1 的 `if` 顺序：开关覆盖写在 `bCompiling ? …` 之后）→ `BrakeDecel≈10.9 ≥7.5`、`Brake≥0.85`、连续 0.30 s 时 `BrakeHold` 到 0.30 → t≈3.30 触发一次 `−6` → 94；`CargoEventCooldown=2.0` 挡住第二次；0.60 s 后 case 8 关掉开关、拍 HUD（toast 2.2 s 仍在显示）、再 0.45 s 自动恢复油门（低速，不会触发任何事件）；`Elapsed ≈ 4.0 s`。
- C：t=3.0 时 `ScrapeTruckOnPurpose` 把 `Truck.Pos` 放到 `FrameAt(Truck.S).Pos + Right×(9.0+0.35)`；下一帧 `Nearest` 得 `|Lat|≈9.35 > 9.0` → 既有分支 `Hits++` 并扣 20，速度 ×0.7；lane assist 把车拉回（离线演算：1.8 s 后已回 lane 内、且 1.4 s 的 `ScrapeCooldown` 已过、速度仍 >1.8）；4.8 / 6.6 s 再各一次 → 80 / 60 / 40；期间无急刹（`AutoBrake=0`）、无急转（横向 ≤1.6）、无超速（`hw_express` 温控=0）→ 40 重损。第 3 撞后 0.7 s 拍 HUD（toast 仍在）→ 0.5 s 后结算；`Elapsed ≈ 7.8 s`（<90 s → 时效 280 仍拿）。
- D：`bAutoFullThrottle=true` → `AutoThrottle=1`；lane assist 只负责转向（离线：13.5 s 内 0 撞、横向最大 3.78<6.0、无制动）→ 速度 18.76（Up 0）/23.21（Up 3）；首次 >16 在 9.30 s（Up 0）；13.5 s 时超速 4.18 s → 87.45；case 19 拍 HUD 的那帧 lane assist 在 case 19 之前仍按「全油门」运行 → 多 1 个满油 tick（约 +0.10 伤害）；`bAutoFullThrottle=false; AutoWait=0` → 下一帧 lane assist 收油、case 20 立即 `FinishRun`（State=Result，本帧不再 TickTruck）⇒ `cargoOver ≈ 4.2 s`、`cargo ≈ 87.3` → 87 轻损；`Elapsed ≈ 13.6 s`。
- 截图名 `ue-cg-00…08`（9 张），去重后全部落在 `artifacts/ue/`（`OutDir` 既有逻辑）。建议实现通过后复制进 `docs/screenshots/` 作为 `44…52-cargo-*.png`（具体编号由 lead 定；本设计不要求改 README 截图表）。

### 7.3 期望值：**干净档**（先移走 `unreal/Saved/shanhai_career.json` 与 `shanhai_save.txt`；`Money=17156, Lv.1, UpPower=0, 1 车库, 0 司机, Weather=0, streak=0`）

**4 条 `Career settle` 逐字期望**（`achievements=8` 总数不变；若 `Elapsed` 因帧率不同略有 ±0.1 s 不影响下列任何字段）：

| # | 场景 | 期望结算行（`[Shanhai] Career settle: ` 之后） |
|---|---|---|
| A | 洁净·山路冷链 | `reward=2260 base=1680 clean=420 garage=0 weather=0 time=0 eco=120 streak=40 drivers=0 xpGain=208 lv=1 to 1 ach=1 of 8 cargo=100 cargoGrade=0 cargoPenalty=0 cargoOver=0.0 \| company=山海联运 money=19416 lv=1 xp=208/600 trucks=1 garages=1 drivers=0 runs=1(truck 1/hw 0/canal 0) clean=1 streak=1/1 ach=1/8 km=1.4` |
| B | 急刹·高速急件 | `reward=3060 base=2100 clean=480 garage=0 weather=0 time=280 eco=120 streak=80 drivers=0 xpGain=228 lv=1 to 1 ach=2 of 8 cargo=94 cargoGrade=0 cargoPenalty=0 cargoOver=0.0 \| company=山海联运 money=22476 lv=1 xp=436/600 trucks=1 garages=1 drivers=0 runs=2(truck 2/hw 1/canal 0) clean=2 streak=2/2 ach=2/8 km=2.8` |
| C | 三撞重损·高速急件 | `reward=1975 base=2100 clean=0 garage=0 weather=0 time=280 eco=120 streak=0 drivers=0 xpGain=148 lv=1 to 1 ach=2 of 8 cargo=40 cargoGrade=2 cargoPenalty=525 cargoOver=0.0 \| company=山海联运 money=24451 lv=1 xp=584/600 trucks=1 garages=1 drivers=0 runs=3(truck 3/hw 2/canal 0) clean=2 streak=0/2 ach=2/8 km=4.2` |
| D | 超速轻损·山路冷链 | `reward=2092 base=1680 clean=420 garage=0 weather=0 time=0 eco=120 streak=40 drivers=0 xpGain=208 lv=1 to 2 ach=2 of 8 cargo=87 cargoGrade=1 cargoPenalty=168 cargoOver=4.2 \| company=山海联运 money=26543 lv=2 xp=192/1200 trucks=1 garages=1 drivers=0 runs=4(truck 4/hw 2/canal 0) clean=3 streak=1/2 ach=2/8 km=5.6` |

**逐项验算**（可对照手算）：

- A：`1680+420+120+40 = 2260`；XP `100+80+28 = 208`；`first_job` 新解锁 → `ach=1`；`CleanStreak` 0→1，`BestStreak` 1；Level 1（208/600）；`money=17156+2260=19416`。
- B：`2100+480+280+120+80 = 3060`（0 撞 → 洁净 480 全额、连洁 2 连 +80；`streak=80`）；`TimeBonus=280`（elapsed ~4 s ≤90）；`Eco=120`（油 ≥78%）；XP `100+80+28+20=228` → 436/600；首次高速 → `expressway` 解锁 → `ach=2`。**急刹只扣 6 点货，未跨档 → 无货损扣款、S 不变、连洁不受影响**（这就是「语义不变」的实测）。
- C：`2100+0+280+120+0−525 = 1975`（3 撞 → 洁净 0、连洁清零；时效 280、节能 120 仍得）；`CargoPenalty=525`；XP `100+0+28+20=148` → 584/600；`streak` 0/2、`clean=2` 不变（`CleanRuns` 只在 `Hits==0` 时 +1）。
- D：`1680+420+120+40−168 = 2092`；`streak` 0→1（+40），`cargoPenalty=168`；XP `100+80+28=208` → 792 → **升 Lv.2**（`xp=192/1200`，`lv=1 to 2`）；`money=24451+2092=26543`。
- 其中 `health` 类字段全部不参与货损（车况/燃油照旧）；`drivers=0`、`garage=0`、`weather=0` 是因为干净档 0 司机 / 1 车库 / 黄昏。

**事件日志期望**（干净的 grep 目标）：

```text
[Shanhai] Cargo brake: dmg=6.0 integrity=94.0                              (B，1 条)
[Shanhai] Cargo hit: dmg=20.0 integrity=80.0 hits=1                        (C，3 条依次为 80.0 / 60.0 / 40.0)
[Shanhai] Cargo hit: dmg=20.0 integrity=60.0 hits=2
[Shanhai] Cargo hit: dmg=20.0 integrity=40.0 hits=3
```

（A、D 没有事件日志，只有 settle 的 `cargo=`/`cargoOver=`。）

### 7.3-R 旧档/已升级档的**不变量**（如果不清档跑 `cargo`，断言这些）

自动演示会沿当前 `Saved/shanhai_career.json` 累计（README 已说明）；若在旧档上跑，**不要**断言上表的绝对 reward，改断言下表 + 公式 `reward == base+clean+garage+weather+time+eco+streak−cargoPenalty`：

| 场景 | `cargo=` | `cargoGrade=` | `cargoPenalty=` | `cargoOver=` | 说明 |
|---|---|---|---|---|---|
| A 洁净 | `100` | `0` | `0` | `0.0` | 与存档无关（旧存档若从未有过坏档） |
| B 急刹 | `94` | `0` | `0` | `0.0` | 与 UpPower 0–3 无关（已演算四档都是 94.0） |
| C 三撞 | `40` | `2` | `525` | `0.0` | 与升级无关（3×20） |
| D 超速 | UpPower 0→`87`；1→`82`；2→`79`；3→`77` | `1` | `168` | 4.2 / 5.9 / 7.0 / 7.8（±0.2） | 13.5 s 全油门的超速时长随动力升级变长；四档都落在 60–89 轻损 |

> 若旧档的 `Career.Weather` 是阴雨/夜晚，`weather=` 会 >0；有车库/司机/舒适升级，`garage/clean/drivers` 等随之变化——都属正常，只验 cargo 四字段 + 公式。`cargo` 脚本会写入存档（`money`、XP、`CompletedContracts`、`CleanStreak` 等）：**重复跑前先还原备份**（否则第二次的 streak/等级/成就与上表不同，但 cargo 字段不受影响）。

### 7.4 启动命令与 grep 断言

**清档**（先备份——脚本会改写存档）：

```powershell
New-Item -ItemType Directory -Force C:\code\driver\artifacts\ue | Out-Null
$bak = 'C:\code\driver\artifacts\ue\cargo-save-backup'; New-Item -ItemType Directory -Force $bak | Out-Null
foreach ($f in 'shanhai_career.json','shanhai_save.txt') {
  $p = Join-Path 'C:\code\driver\unreal\Saved' $f
  if (Test-Path $p) { Move-Item -Force $p (Join-Path $bak $f) }   # 跑完可移回
}
```

**启动开发版**（按 README 的手动方式；`-abslog` 用绝对路径最稳；不要用 `run-ue.ps1`，它只有 `-Shots` 开关）：

```powershell
$ue = if ($env:UE_ROOT) { $env:UE_ROOT } else { 'C:\Users\zunff\Epic Games\UE_5.9' }
& "$ue\Engine\Binaries\Win64\UnrealEditor.exe" 'C:\code\driver\unreal\Shanhai.uproject' `
  -game -windowed -ResX=1440 -ResY=900 -nosplash -log `
  -abslog='C:\code\driver\artifacts\ue\cargo.log' -ShanhaiScript=cargo -DisableAllScreenMessages
```

**打包版**（**必须由 lead 重打包之后**；旧 exe 不含 cargo 分支）：`artifacts\package\Windows\Shanhai.exe -windowed -ResX=1440 -ResY=900 -ShanhaiScript=cargo`，日志在 `artifacts\package\Windows\Shanhai\Saved\Logs\Shanhai.log`、截图在 `artifacts\package\Windows\artifacts\ue\`。

**断言脚本（干净档，把 4 条 settle 逐条 match）**：

```powershell
$log = 'C:\code\driver\artifacts\ue\cargo.log'
$settle = @(Select-String -Path $log -Pattern '\[Shanhai\] Career settle:')
if ($settle.Count -ne 4) { throw "expected 4 settles, got $($settle.Count)" }
$expect = @(
  'reward=2260 base=1680 clean=420 garage=0 weather=0 time=0 eco=120 streak=40 drivers=0 xpGain=208 lv=1 to 1 ach=1 of 8 cargo=100 cargoGrade=0 cargoPenalty=0 cargoOver=0\.0 ',
  'reward=3060 base=2100 clean=480 garage=0 weather=0 time=280 eco=120 streak=80 drivers=0 xpGain=228 lv=1 to 1 ach=2 of 8 cargo=94 cargoGrade=0 cargoPenalty=0 cargoOver=0\.0 ',
  'reward=1975 base=2100 clean=0 garage=0 weather=0 time=280 eco=120 streak=0 drivers=0 xpGain=148 lv=1 to 1 ach=2 of 8 cargo=40 cargoGrade=2 cargoPenalty=525 cargoOver=0\.0 ',
  'reward=2092 base=1680 clean=420 garage=0 weather=0 time=0 eco=120 streak=40 drivers=0 xpGain=208 lv=1 to 2 ach=2 of 8 cargo=87 cargoGrade=1 cargoPenalty=168 cargoOver=4\.[123] '
)
for ($i = 0; $i -lt 4; $i++) { if ($settle[$i].Line -notmatch $expect[$i]) { throw "settle #$($i+1) mismatch:`n$($settle[$i].Line)" } }

# 事件日志：1 条 brake + 3 条 hit（dmg 20 → 80/60/40）
$ev = @(Select-String -Path $log -Pattern '\[Shanhai\] Cargo (hit|brake|turn):')
if (@($ev | Where-Object { $_.Line -match 'Cargo brake: dmg=6\.0 integrity=94\.0' }).Count -ne 1) { throw 'brake log missing' }
foreach ($n in '80.0 hits=1','60.0 hits=2','40.0 hits=3') {
  if (-not ($ev | Where-Object { $_.Line -match "Cargo hit: dmg=20\.0 integrity=$([regex]::Escape($n))" })) { throw "hit log missing: $n" }
}

# 0 Fatal / Assertion；9 张截图；脚本正常退出
if (Select-String -Path $log -Pattern 'Fatal error|Assertion failed' -Quiet) { throw 'Fatal/Assertion present' }
$shots = @(Get-ChildItem 'C:\code\driver\artifacts\ue' -Filter 'ue-cg-0*.png' -ErrorAction SilentlyContinue)
if ($shots.Count -ne 9) { throw "expected 9 cargo shots, got $($shots.Count)" }
'CARGO ASSERTIONS OK'
```

**旧档断言**（没有清档时）：只逐条 match `cargo=… cargoGrade=… cargoPenalty=… cargoOver=…`（上表 R 的 4 行）并检查公式；不要用上面的绝对 reward 串。

> 若 `cargo=87` 实测变成 86/88（帧率/卡顿造成 1 帧误差），只要仍在 60–89 且 `cargoGrade=1 cargoPenalty=168` 就算通过；`cargo=94`、`cargo=40`、`cargo=100` 预期稳定（整数不贴边）。D 的 `cargoOver` 打印 1 位小数（4.2/5.9/7.0/7.8，容差 ±0.2）。

### 7.5 既有脚本回归（每个都跑；改动前后用同一存档副本）

```powershell
$ue = 'C:\Users\zunff\Epic Games\UE_5.9'
foreach ($s in 'shots','highway','weather','garage','coast') {          # 合并后加 'city'
  & "$ue\Engine\Binaries\Win64\UnrealEditor.exe" 'C:\code\driver\unreal\Shanhai.uproject' `
    -game -windowed -ResX=1440 -ResY=900 -nosplash -log `
    -abslog="C:\code\driver\artifacts\ue\reg-$s.log" -ShanhaiScript=$s -DisableAllScreenMessages
  Start-Sleep -Seconds 2
}
```

| 脚本 | 截图（名/数） | 需看到的 tail | Fatal/Assertion |
|---|---|---|---|
| `shots` | `ue-01…ue-16`，**16** | 2 条 settle 均 `cargo=100 cargoGrade=0 cargoPenalty=0 cargoOver=0.0`；reward 与旧版同存档相同 | 0 |
| `highway` | `ue-hw-01…06`，**6** | 1 条 settle 同上；`reward` 与旧版同存档相同（例：3186） | 0 |
| `weather` | `ue-wx-00…05`，**6** | 不结算（无 settle 行，正常）；`Weather -> …`、音频 7/7 仍正常 | 0 |
| `garage` | `ue-gr-01…10` + `ue-lg-01…03` + `ue-map-01`，**14** | 2 条 settle 均 `cargo=100 … cargoOver=0.0`；`reward` 递推与旧版同存档相同（例：3306→3346） | 0 |
| `coast` | `ue-co-00…05`，**6** | 1 条 settle `cargo=100 … cargoOver=0.0`；`reward` 与旧版同存档相同 | 0 |
| `city`（合并后） | 按 city-builder 验收数 | settle tail `cargo=100 cargoGrade=0 cargoPenalty=0 cargoOver=0.0`；reward 同旧版同存档 | 0 |

快速核对 tail（每条 settle 都应有）：

```powershell
Get-ChildItem 'C:\code\driver\artifacts\ue\reg-*.log' | ForEach-Object {
  $f = $_.Name
  Select-String -Path $_.FullName -Pattern '\[Shanhai\] Career settle:' | ForEach-Object {
    if ($_.Line -notmatch ' cargo=100 cargoGrade=0 cargoPenalty=0 cargoOver=0\.0 \|') { "BAD TAIL in ${f}: $($_.Line)" }
  }
}
```

### 7.6 手工验收步骤（玩家视角；改档前先备份/删档）

| # | 操作 | 预期 |
|---|---|---|
| 1 | 删档 → 进车库（`G`） | 6 行合同（城市合并后）：每行第 2 行开头有货类 —— 山路 `温控 ≤58 km/h`、高速 `易碎`、运河 `易碎`、夜路 `重货`、海岸 `温控 ≤58 km/h`、城市 `温控·易碎 ≤58 km/h`；底栏出现货损规则第 3 行；无文字相撞/被裁切；选中摘要含同样的货类前缀 |
| 2 | `Enter` 接山路冷链（第一单，干净档） | 左下 3 行：`鲜货` 条 100% 完好（绿）；没有告警 pill；正常跑完（≤58 km/h）无任何货类 toast |
| 3 | 到泊位停稳按 `E` | 结算：S / 丝滑抵达 / 第 5 行 `货物 100% · 完好` / 金额与改前一致 / 明细注脚无「货损」；回车库后该行显示已完成 |
| 4 | 再接山路冷链，按住 `W` 把车速提到 60 km/h 以上并保持 | 超过 58 时：左下出现橙色 pill `超速 · 限 58 km/h · 冷机升温 −3.0%/秒`；toast `温控告急 · 持续超速`（约每 4 s 一次）；`鲜货` 条每秒掉约 3 个百分点（肉眼每 0.3 s 掉 1%）；速度表是绿色区外的正常读数。松 `W` 回 58 以下：pill 消失，**完好度不回升**。 |
| 5 | 第 4 步中持续超速直到 ≤89%（约 4 s）再收油 | 条变 `Amber`、值 `xx% 轻损`、pill 变 `鲜货轻损 · 送达将扣 10% 基础运费`、toast 跨档提示；完赛后：A / 微损抵达 / `货物 xx% · 轻损` / 金额含 `− 168 货损`；0 撞时洁净 420 与连洁仍照旧 |
| 6 | 接高速急件（易碎），加速到 ~50–60 km/h 后按住 `S` ≥0.4 s | 脚下刹车：约 0.3 s 后 toast `急刹 · 易碎货物受震` / `货物 -6% · 当前 94%`；条 94% 仍绿 `完好`；**轻点 S（<0.3 s）不触发**；缓慢滑行到停不触发；`Space` 手刹在行驶中拉死也会触发（同理 −6） |
| 7 | 同第 6 步，但保持 ≥30 km/h 并猛打 `A` 或 `D` 持续 ≥0.3 s | 约 0.25 s 后 toast `急转 · 易碎货物受挤` / `货物 -5% · 当前 95%`；正常直线修正方向不触发 |
| 8 | 接高速急件，把车蹭护栏 1 次 | 既有 `剐蹭` toast 的副文案末尾出现 ` · 货物 -20% → 80%`；条变 `80% 轻损` + pill `急件轻损 · 送达将扣 10% 基础运费`；再撞 1 次 → 60%；第 3 次 → `40% 重损`（红）+ pill `…25%…`；结算：B / 货损抵达 / 货物 40% · 重损 / 金额含 `− 525 货损`；`CleanBonus=0`、连洁清零 |
| 9 | 接夜路建材（需 Lv.2） | 左下标签 `建材`；撞 1–2 次条只掉到 96% / 92%（仍绿、完好、无扣款）；第 3 次 88% 轻损；急刹/急转/超速都不掉货、无相关 toast；结算 `货物 88% · 轻损`、扣 250 |
| 10 | 接水乡茶货；先平稳靠泊（提前收油、点刹） | 标签 `茶瓷`；不擦岸、不长时间满舵刹停 ⇒ 100%；撞岸 1 次：toast 副文案 `… 货物 -17% → 83%`、83% 轻损、结算扣 128；撞 3 次 → ~50% 重损扣 320 |
| 11 | 水乡茶货：以 ≥5 m/s 冲近码头，一直按死 `S` ≥0.5 s | 约 0.4 s 后 toast `急停 · 易碎货物受震` / `货物 -3% · 当前 97%`（仍完好）；提前松油、轻点 `S` 不触发 |
| 12 | 驾驶中按 `Esc` 暂停 5 s 再继续（可分别在超速中、急刹保持中暂停） | 暂停期间条值、pill、`Elapsed` 都不动；恢复后从原值继续；不会因暂停补扣一帧 |
| 13 | 结算页按 `R` 重开同一合同（或暂停→R） | 新一程左下条回到 100% 完好、pill 消失；`Elapsed` 从 0 重新计 |
| 14 | 结算页按 `1/2/3` 或回车库换另一货类合同 | 新合同标签换成对应 `CargoName`；前一程货损不带到新一程（100% 起） |
| 15 | 超速中/重损时按 `Esc` → `M` 回主菜单 → 再进同一合同 | 新一程 100%；主菜单/车库不发散货损状态 |
| 16 | 用一份旧的 `shanhai_career.json`（高等级、多升级、有 streak）启动 | 不报错；车库/经营数据照旧；跑一单（含高速/山路）结算正常；`ach` 总数仍 8 |
| 17 | 把存档里的 `activeContract` 临时改成 `"bogus"` 启动（可选边界） | 不崩溃；HUD 标签兜底 `货物`、无货损；进车库接任一合同后恢复正常 |
| 18 | 1440×900 与 1920×1080 各看一遍（或窗口 1280×720 抽查） | 5 行明细/礼物盒/按钮不重叠；Garage 6 行 + 底栏 3 行 + 选中摘要不裁切；pill 不溢出；低分辨率若偏挤，按 §5.2/§5.4 的缩短顺序处理（不缩字号） |

### 7.7 边界条件与异常路径（实现/评审逐条过）

| 情形 | 期望行为 / 依据 |
|---|---|
| 暂停 / 恢复 | `Tick` 在 `State != Playing` 不调 `TickTruck/TickCanal` ⇒ `CargoIntegrity/BrakeHold/TurnHold/OverspeedTime/Cooldowns` 全冻结；`Tick` 的 `Dt` 不跨暂停累计。恢复后连续计时也从 0 继续（`BrakeHold` 不会把暂停时间算进 0.30 s）。 |
| 重开（R）/ 换合同 / 回菜单再进 / 输掉?（无失败态） | `StartContract`→`Reset*Sim` ⇒ 100 与所有计时清零。`RestartMode` 从 Result/Paused 走 `StartContract(ActiveContract)`。 |
| 结算只调用一次 | `FinishRun` 首行 `if (State != Playing) return;` 随即 `State = Result`；Auto 在 `FinishRun` 后同一帧不会再 TickTruck（State 已变）；`cargo` 脚本每程仅一次 settle（4 条）。不存在「重复扣款/double XP」。 |
| 自动瞬移（`TruckToBay`/`CanalTo`/`ScrapeTruckOnPurpose`） | 瞬移直接改 `Pos/Speed`，不经速度积分；`PrevSpeed` 是 Tick 内局部（瞬移后下一帧才是新值），不会把瞬移当急刹。`TruckToBay` **不重置**货物——用作「自动真没掉货」的证据。 |
| 路线尽头 / 护栏推回 / 端点 clamp | `BrakeDecel` 在 587 行后、护栏/端点改写 `Speed` 之前取 ⇒ 不会把撞栏/到尽头误判急刹；Hit 的货损只走 Hit 块。 |
| 手刹（Space） | 同 `TickTruck` 的 `Accel` 积分：行驶中拉死产生 ≥7.5 m/s² 减速度且持续 0.30 s → 按急刹 `−6×F`（合理：急拉手刹伤易碎）。静止/低速拉手刹不足 0.30 s 不触发。自动不用手刹。 |
| 倒车（S 在低速） | 倒车最高 6.2 m/s；`Brake` 在倒车时是「向前」加速（`Accel -= 3.0×Brake` 之类），`BrakeDecel` 不会 ≥7.5；`Speed > SafeSpeed` 不成立；不扣货（除撞栏 Hit 本身，按既有逻辑）。运河倒车同理。 |
| 同时多事件 | 直接相加后 clamp [0,100]；每个事件的日志/toast 独立；先到 0 后不再变负；扣款仍只按最终档位一次（0/10%/25%）。 |
| 数值边界 | `Pct=90` 完好、`89` 轻损；`Pct=60` 轻损、`59` 重损；按四舍五入整数（§3.1）；`59.5→60` 轻损、`89.5→90` 完好（与显示一致）。 |
| `CargoDef == nullptr`（旧档/脏 `ActiveContract`） | `Tick*` 不扣货、不积攒 hold；HUD 标签兜底；`RefreshUi` 不产生超速/档位告警（CargoGrade 由 100 得 0）；`FinishRun` 的 `CargoPct=100/0 罚`；`ApplyRun` 用 `DefBase` 与 `Out.BaseReward`。不崩、为空指针解引用。 |
| `Fragility==0` 或 `TempSensitivity==0` | 急刹/急转段被 `if (CargoFrag > 0)` 跳过（不弹 toast、不扣）；超速段要求 `SafeSpeed>0 && TempSensitivity>0`；`hw_night` 只剩 Hit 4 点。 |
| 极低帧率/卡顿 | `Tick` 的 `Dt = clamp(DeltaSeconds, 0, 0.05)`；`BrakeHold/Overspeed` 按 clamp 后的 `Dt` 累计（最坏 0.05/帧），阈值按「连续累计秒数」而不是帧数；`Overspeed` 每秒 3 点与帧率无关。离线演算在 `Dt=0.05` 下结论一致（§3.7）。 |
| `bCompiling`（shader 编译中的自动兜底） | `AutoBrake` 0.45–0.6 < `BrakeInputMin 0.85`；其减速度在 20 m/s 也只有 ~6.6–6.9 <7.5 ⇒ 不会当急刹；`bAutoScriptedBrake` 的覆盖写在兜底赋值之后（所以 B 的满刹不被编译兜底打断）；`bAutoFullThrottle` 在编译帧回退到 `0/0.55`（保护性）。 |
| 未来 `T.bCruise` 自动制动 | 现 `T.bCruise` 没有任何地方置 true（死分支）；若以后启用，建议在 `TickTruck` 记 `const bool bCruiseBrake = T.bCruise && …` 并排除急刹（避免「开巡航自动刹到 14 m/s 反被扣货」）。写进风险 §8.4。 |
| 存档读写 | 不新增键；`Version=2`；旧档/新档互读；`CompletedContracts` 等照旧。 |
| 中文字体/低分辨率 | 新文案都是 10–12.5pt 短句；低分辨率时现有 UI 同样有「坐标缩、字号不缩」的限制；按 §7.6 #18 抽查，超宽按指定顺序缩短。 |

---

## 8. 实施计划、风险与回滚

### 8.1 分步实现清单（**等 city-builder 合并后再开始**；每步都可编译/可回退）

> ⚠ **现在不要动源码**：city-builder 正在同一工作树改 `ShanhaiCareer.* / ShanhaiGameMode.h / ShanhaiAuto.cpp / ShanhaiUI.cpp` 等（本稿写作时尚未提交）。本轮的交付物只有本文档；实现必须等合并后的干净基线，或由 lead 安排串行。

| 步 | 改什么 | 验收（做完即可检查） | 预估 |
|---|---|---|---|
| **S0 合并基线** | 先把 city-builder 的 6 合同 / 城市场景 / 6 行合同板 / `city` 脚本落地并拿到干净基线；重新 grep 锚点（§8.3 命令）；确认 `city_run` 字段、`city` 自动目标速度、`Steps 1–6` 键位是否占用（`1–6` 现被合同直选占用，**本设计不新增按键**） | `git status` 干净（除本设计未提交文档）；`city` 脚本能跑；读完 `Contracts()` / `FinishRun` / `RefreshUi` / Result 行循环 4 处 | 等 city |
| **S1 数据 + 结算** | `ShanhaiCareer.h`（enum、5 字段、`ShanhaiCargo` 常量/helper、`FRunOutcome` 3 字段、`ApplyRun` 默认参）；`ShanhaiCareer.cpp`（cargo 赋值循环、cargo 三行、`Reward − penalty`） | 编译通过；grep `ApplyRun(` 仍只有声明/定义/1 调用（调用处暂可先不传第 9 参，默认 100 → 旧行为不变）；此时跑旧脚本仍全同 | 0.5–1 h |
| **S2 驾驶模拟** | `ShanhaiGameMode.h`（`FTruckSim` 6 字段、`FCanalSim` 3 字段；**这一步先别加 Ui/Auto 字段**）；`ShanhaiTruck.cpp`（Reset、顶部、SpeedAfterBrake/BrakeDecel、Hit 块、末尾 cargo 块）；`ShanhaiCanal.cpp`（Reset、顶部、SpeedAfterBrake、Hit 块、末尾 cargo 块） | 编译通过；跑一次 `shots` 或 `highway`：日志出现 `[Shanhai] Cargo hit/brake…`？应**没有**（无事件）；暂无 settle tail 可看也无妨 | 1–1.5 h |
| **S3 结算 + UI 数据** | `ShanhaiGameMode.h`（`FShanhaiUi` 4 字段、2 个 Auto 开关）；`ShanhaiGameMode.cpp`：`FinishRun` 重构（统一数值、FinalGrade、标题、5 行、`ApplyRun` 第 9 参、Note、settle tail）、`RefreshUi`（cargo HUD 字段 + `CargoLabel` + 告警串、Garage `P[1]` 前缀）、`BeginPlay` 白名单加 `cargo` | 编译通过；跑 `highway`：settle 行有 `cargo=100 cargoGrade=0 cargoPenalty=0 cargoOver=0.0`，旧字段与改前一致；再跑 `shots` 的 settle 尾部同 | 1–1.5 h |
| **S4 绘制** | `ShanhaiUI.cpp`：`Bad` 颜色、状态卡 3 行、告警 pill、Result 行 `352+36i`、Garage 底栏第 3 行 | 编译通过；人工/截图看 HUD 3 行、结果 5 行、Garage 三行说明不溢出；旧脚本截图数不变 | 0.5–1 h |
| **S5 自动脚本** | `ShanhaiAuto.cpp`：lane assist 两开关覆盖、`ScrapeTruckOnPurpose`、`cargo` 分支（§7.2）；`ShanhaiGameMode.h` 若 S3 未加两个 bool 现在补 | 编译通过；清档跑 `cargo`：9 张 `ue-cg-00…08`、4 条 settle 过 §7.4 断言、事件日志符合；逐张看截图（read_image）确认文案不截断/不重叠 | 1–1.5 h |
| **S6 回归** | 同存档副本跑 `shots / highway / weather / garage / coast`（+ `city`），对照 §7.5 矩阵；旧脚本 settle 尾部/截图数/0 Fatal；对照改动前日志（同存档）逐字段一致 | 全部通过；记录结果给 lead | 0.5–1 h（机器时间为主） |
| **S7 文档同步（后续）** | `README.md`（操作表不需要加键；「现在能玩到什么」加货类/完好度；QA 记录、已知问题去掉「待做：易碎/温控」、日志格式示例、`cargo` 脚本）；`docs/ROADMAP_V2.md`（§4 M3.2 勾选/说明、§6 工作日志、§7 差距更新、截图清单）；截图入 `docs/screenshots/`；lead 决定是否 `package.ps1` 重打包 & 打包版复验 | 文档与代码数值一致（本文 §2.3/§3.8 为单一真源） | 0.5 h + 打包另计 |

> 若一次性做（不分步），顺序照 S1→S5 即可；S1/S2 之后、S3 之前没有旧脚本回归风险（新增字段默认、逻辑未改），只有在 S2 之后跑旧脚本时若 cargo 阈值误伤才会看到（本应 0 事件；有则立刻按 §8.4 处理）。

### 8.2 工作量预估

| 文件 | 改动（约） | 说明 |
|---|---|---|
| `ShanhaiCareer.h` | +55 行 | enum + 5 字段 + `ShanhaiCargo` 常量/helper + `FRunOutcome` 3 字段 + 默认参 |
| `ShanhaiCareer.cpp` | +25 行 / 改 3 行 | cargo 循环 9 行、三行结算、Reward 行 |
| `ShanhaiGameMode.h` | +17 行 | FTruckSim 6、FCanalSim 3、FShanhaiUi 4、Auto 2（+注释） |
| `ShanhaiTruck.cpp` | +75 行 / 改 ~10 行 | Reset 7、顶部 3、BrakeDecel 3、Hit 块 12、cargo 块 ~55、注释 |
| `ShanhaiCanal.cpp` | +45 行 / 改 ~8 行 | Reset 4、顶部 4、BrakeDecel 3、Hit 块 12、cargo 块 ~25 |
| `ShanhaiGameMode.cpp` | +75 行 / 改 ~25 行 | FinishRun 统一数值/标题/stats/Note/log；RefreshUi HUD/garage；BeginPlay |
| `ShanhaiUI.cpp` | +35 行 / 改 ~8 行 | Bad、状态卡、pill、Result 行距、Garage footer |
| `ShanhaiAuto.cpp` | +105 行 / 改 2 行 | 两开关覆盖 2、lambda 7、cargo 分支 ~95 |
| **合计** | **≈ +430 行（净 ~350–420）**，改约 55 行；**只改 8 个既有文件，不新建源文件、不动 `Build.cs`、不动 `ShanhaiUI.h`** | 没有新资产/新依赖/新存档 |

**时间**：编码 3–5 h（agent 一轮可完成；编译 1–2 次 + 修复）；`cargo` 一次运行 ≈ 50–70 s（13.5 s 超速段 + 多次 1.4 s 转场 + 启动），5 个旧脚本 ≈ 5–8 min 机器时间，截图人工检查 ~15 min；**合计约 0.5–1 个工作日**（不含 city 合并等待与可选的打包 3–6 min + 打包复验）。风险余量按 1.25× 计。

### 8.3 与 city-builder 并行改动的冲突点 & 合并后必须复核的 8 项

**热点文件/函数（两边都会碰）**：

| 文件 | city-builder 会碰什么（WIP 已见/据 task-9） | 本设计碰什么 | 合并规则 |
|---|---|---|---|
| `ShanhaiCareer.h` | `FShanhaiContractDef` 加 `bCity`；可能加 `CityRuns` 等 | enum/5 字段、`ShanhaiCargo`、`FRunOutcome`、`ApplyRun` 默认参 | 字段**追加**在各自尾部；不动对方字段；`FRunOutcome` 尾部追加；`ApplyRun` 仅加第 9 参默认值 |
| `ShanhaiCareer.cpp` | `Contracts()` 加 `city_run` 的 Add 行、可能改时间/限时块 | cargo 赋值循环（末尾）、`ApplyRun` | 保留对方的 `Add` 与限时循环；自己的 cargo 循环放在**所有 Add 之后**；若对方把 `TimeLimit` 加给 `city_run`，按 §2.4 复核 |
| `ShanhaiGameMode.h` | `bCity/bCityScene/MapSel/MapHover/MapGarages/StartCity/BuildCityDistrict` 等 | `FTruckSim/FCanalSim` 尾、`FShanhaiUi` 尾、Auto 2 bool | 都是**结构体尾部追加**，互不覆盖；保留对方的 `bCity` 等字段与 `Ui` 货类字段 |
| `ShanhaiGameMode.cpp` | `StartContract` 路由（`bCity`）、`FinishRun`（城市 `ResultSub`/可能 `ResultStats`/`bCity` log）、`RefreshUi`（6 合同、`Ui.bCity`、`GarageSel` 0..N-1、Map 6 节点、键 1–6）、`BeginPlay` 白名单（`city`） | `FinishRun` 统一数值/标题/5 行/tail log、`RefreshUi` HUD 字段 + garage P[1]、白名单 | **先读合并版再改**：在对方城市分支上叠加（`ResultSub` 的 `bCityScene` 文案要保留）；`ResultStats` 以对方最终条目为基础在末尾加「货物」行；`for i<6`、`1–6` 不碰；白名单保留 `city` 再加 `cargo` |
| `ShanhaiUI.cpp` | 6 行合同板（`ContractRow[6]`、行高/起始）、Map 6 节点、可能改底栏文字/城市 HUD 标题 | 状态卡、pill、Result 行距、Garage 底栏第 3 行 | 6 行/Map 全听对方的；我们只在既有 Result 循环上改 `RY`、在状态卡/底栏增内容；若底栏已占 y≈770，合并文案或下移（§5.4） |
| `ShanhaiUI.h` | `ContractRow[5]→[6]` | **不碰** | 以对方为准 |
| `ShanhaiAuto.cpp` | 新 `city` 分支、可能改 lane assist 目标（城市车速）、`TruckToBay` 可能复用、白名单 | 两开关覆盖（加在原赋值之后）、`ScrapeTruckOnPurpose` lambda、末尾 `cargo` 分支、白名单加 `cargo` | 不碰 `city` 分支/目标公式；覆盖行放对方 `AutoThrottle/AutoBrake` 赋值之后；若对方改了 `bHighwayScene ? 21 : 12.5` 为 `bCityScene ? …`，重新按 §3.7 确认 §2.4 |
| `README.md` / `docs/ROADMAP_V2.md` | city 的记录、截图 | 本设计的说明（后续另一步） | 实现提交后再改；不在本轮；以合并后的结构追加 |
| `unreal/Source/Shanhai/ShanhaiCity.cpp`、`ShanhaiBench.*` 等新文件 | 对方所有 | 不碰 | — |

**合并后必做的 8 项复核**（写在实现 PR 的开头，逐条打勾）：

1. `city_run` 的最终 `Id / Cargo / BaseReward / CleanBonus / MinLevel / TimeLimit`（是否被加时限？）；把 §2.3 的 cargo 赋值行按实际 Id 填好；确认 6 份合同都有 cargo 数据（grep `CargoType` 6 处）。
2. `city` 脚本的自动巡航目标/实测速度：跑 `city` 看 settle tail 是否 `cargo=100 … cargoOver=0.0`；若 `cargoOver>0` 或 `cargo<100`，按 §2.4 调整 `city_run.SafeSpeed` 或改为 `Fragile/SafeSpeed=0`，**再**重跑；不要放着一个会掉货的城市演示。
3. 6 行合同板的 `P[1]` 宽度：拿 `ue-cg-00-board.png` / `city` 的合同板截图看最长一行（`温控·易碎 ≤58 km/h · 城配生鲜 9.2 t · 城市`）是否与 `P[2]` 相撞；按 §5.4 缩短顺序处理。
4. `FinishRun` 合并后的 `ResultSub`（城市文案）、`ResultStats`（城市可能加/改行）、`Grade`/`ResultTitle`：以 city 的为准叠加本设计；确保 `ResultStats` 总行数 = 5 且顺序在最后的是「货物」行（如果 city 自己加了第 5 行，重新核算行距——见风险 R4）。
5. `RefreshUi` 的合同循环上限/`GarageSel` clamp/`Ui.GarageSel` 5→6、键盘 `1–6`、Map 选择：以 city 的为准，别覆盖回 5。
6. `BeginPlay` 白名单同时包含 `city` 与 `cargo`；`EAutoScript::Test` 分支里两个脚本都存在；`shots` 仍是 `EAutoScript::Shots`。
7. `lane assist` 的卡车分支最终形态：若 city 改了目标公式或加了 `bCityScene` 分支，把两开关覆盖重新放到其赋值末尾，再按 §3.7 核对 12.5+Up / 21+Up 的自动最高速度（或直接看 `city`/`coast` tail 的 `cargoOver`）。
8. `UnrealEditor` 编译后先跑 `cargo` 再跑 5 个旧脚本（同一存档副本比较 reward/tail）——两边合并后才算数。

**定位锚点的 grep（合并后先跑一遍）**：

```powershell
cd C:\code\driver\unreal\Source\Shanhai
Select-String -Path *.cpp,*.h -Pattern 'namespace ShanhaiCareer|FShanhaiContractDef|FRunOutcome|ApplyRun\(|void AShanhaiGameMode::FinishRun|void AShanhaiGameMode::RefreshUi|void AShanhaiGameMode::TickTruck|void AShanhaiGameMode::TickCanal|void AShanhaiGameMode::ResetTruckSim|void AShanhaiGameMode::ResetCanalSim|void AShanhaiGameMode::BeginPlay|TruckToBay|ResultStats =|LastRewardNote|Career settle|status card \(bottom-left\)|ResultStats.Num|GarageSel = FMath::Clamp|ContractRows.Add'
```

### 8.4 风险登记表

| # | 风险 | 概率 | 影响 | 缓解 / 兜底 |
|---|---|---|---|---|
| R1 | city 自动巡航速度 >16 m/s（或 city 脚本改了目标），导致 `city` 演示掉货、结算变差、截图/断言失败 | 中 | 高（city 验收） | 合并后先看 `city` tail；按 §2.4 把 `city_run.SafeSpeed` 设成 `自动目标+3+1.2` 或改 `Fragile/SafeSpeed=0`；**不要**用改阈值全局解决（会动山路/海岸） |
| R2 | 6 行合同板 `P[1]` 太长撞到 `P[2]`（尤其城市「温控·易碎 ≤58 km/h · 城配生鲜 9.2 t · 城市」） | 中 | 中（视觉） | 按 §5.4 缩短顺序：去 `km/h` → 去车道后缀 → 合同行只留 2 字标签、完整信息放选中摘要（UI 可直接读 `Contracts()[U.GarageSel]`，不依赖 SP 段数）；**必须看 6 行截图** |
| R3 | `FinishRun`/`RefreshUi` 与 city 的改动冲突、覆盖了对方城市分支 | 中 | 高 | 严格 §8.3；先读合并版；用 `git diff` 自查；`ResultSub`/`ResultStats`/循环上限以 city 为准叠加；合并后两类脚本都跑 |
| R4 | 5 行结算明细在实机（或 1280 宽）与礼物盒/按钮挤在一起 | 低 | 中 | 已核算 352/36：末行底 525 < 542；若实机更挤改 `350+36i`；若字体渲染更高可改 `350+35i`（末行 490→519）——但**不要动礼物盒**；`ResultStats.Num()` 超出 5 说明 city 加了行，应停下来重排 |
| R5 | 实机自动巡航在 UpPower 3 时意外越过 16（离线复刻与真实有差）→ `shots`/`coast` tail 不是 100 | 低 | 高 | 先看 tail `cargoOver`；兜底顺序：① `SafeSpeed` 16.0→17.0 并**同步**把 `cargo` D 的全油门时长 13.5→15.5 s（重算四档仍轻损：≈88/85/79/76），同时把 `cargo` 期望重算；② 或在 Auto lane assist 末尾加 `AutoTarget = min(AutoTarget, SafeSpeed−1.5)`（仅温控货生效；会让满级时海岸稍慢 ~6%，需重看海岸镜头）；③ 最次才是 `TruckToBay` 重置货物（会掩盖问题，不推荐）。**不要**改 `BrakeInputMin` 等无关阈值来凑 |
| R6 | 既有断言被「默认参数/新字段」意外改动：例如把 `CargoBonus` 加进 Reward、改 `CleanBonus`、改 `DebugSummary` | 低 | 高 | §8.7 负向清单；S1 后用同一存档副本跑旧脚本逐字段比；code review `git diff` 看 `CleanBonus/CleanStreak/EcoBonus` 行是否零改动 |
| R7 | 旧档/脏 `ActiveContract` 导致空指针或 HUD 异常 | 低 | 中 | 所有 `FindContract` 返回值判空（§4 每处已写）；手工把 `activeContract` 改成 `bogus` 起一次（§7.6 #17） |
| R8 | 文案溢出（pill 超 296 px、toast 副文案、Garage 底栏、LastRewardNote 变长） | 中 | 低 | 已按最长串估算；截图逐张看；按 §5.2/§5.4 的缩短顺序；`LastRewardNote` 只在有扣款时变长，仍居中单行（1440 下 < 900 px） |
| R9 | 截图/文案里 `−`(U+2212) 被写成 ASCII `-` 或空格不一致，grep/肉眼不一致 | 低 | 低 | 实现时从本文复制；日志只含 ASCII（`cargoPenalty` 等），**不要**在日志里放 `−`/中文键；`LastRewardNote` 用 `−` |
| R10 | 自动脚本 `cargo` 的期望值依赖干净档；在旧档上跑误报 | 中 | 低 | §7.3 干净档期望 + §7.3-R 旧档不变量分开；跑前清档/还原；`cargo` 会写档 |
| R11 | `cargo` 脚本里 B 的满刹被 `bCompiling` 兜底覆盖（若开关顺序写反） | 低 | 中 | 覆盖写在 `bCompiling ? …` 赋值**之后**（§4.7-1）；实跑 B 的 `cargo=94` 即证明；若 B 变成 100 先查这个与 `BrakeInputMin` |
| R12 | 城市合同将来加 `TimeLimit`：温控「不能超速」与「赶时间」冲突、平衡失衡 | 低 | 中 | 本稿 WIP 未见城市限时；若加，建议时限宽松（≥150 s）或把 `city_run.SafeSpeed` 调高/只做易碎；把「限时+温控」的数值重新预算（不作默认） |
| R13 | 未来有人启用 `T.bCruise` 自动制动，被误判急刹 | 低 | 低 | 现在该分支是死代码；若启用，在 `TickTruck` 的 cruise 分支设 `bCruiseBrake` 标志并在急刹条件里排除 |
| R14 | 改 `Defaults()`/`Contracts()` 的其它人导致干净档期望值（money/XP/价格）变化，`cargo` 断言误报 | 中 | 低 | 断言拆两层：cargo 四字段 + 公式为硬断言；绝对 reward 为「干净档快照」断言，若 `Defaults()`/价格被改先更新 §7.3 快照数字；`reward` 计算按公式校验 |
| R15 | 新 `FShanhaiContractDef` 内联函数（`ShanhaiCargo`）在 unity build 下与其他文件重名 | 低 | 低 | 全放 `namespace ShanhaiCargo`；不加宏；常量 `inline constexpr`/`constexpr`；如遇 ODR，把 helper 改 `FORCEINLINE` 或 `.inl` |

### 8.5 回滚方案

1. **整特性回滚**：本设计全部为增量（新字段有默认值、新参数有默认值、不碰存档/联网/资产），`git revert <cargo commit>` 即回到合并 city 后的状态；没有数据迁移要撤。若拆了多 commit，按 S5→S1 逆序 revert。
2. **软关闭（可选保险，不默认加）**：单把 6 份合同的 `Fragility / TempSensitivity / SafeSpeed` 设 0 **还不够**——`HitBase=4` 仍会让每次碰撞扣 4。若想留一个一行开关：在 `ShanhaiCargo` 加 `inline constexpr bool bEnabled = true;`，在 `TickTruck/TickCanal` 的 cargo 块入口（`if (CargoDef)` 之前）与 `RefreshUi` 的告警/`CargoStat` 处各包一层 `if (ShanhaiCargo::bEnabled)`；设 `false` 时：不扣货、不弹货类 toast、`CargoPenalty=0`（`ApplyRun` 仍收到 100）、HUD 显示 100% 完好、结算行显示 `100% · 完好`。这是约 10 行的保险（本设计不默认加，避免多余分支）；不加则回滚走第 1 条 revert。
3. **只停自动脚本**：`cargo` 分支与 `BeginPlay` 的 `cargo` 白名单是隔离的；把 `cargo` 分支删掉/白名单去掉即可，旧脚本无感。
4. **回滚后旧档**：因为没改存档格式，任何时刻回滚都不会让存档损坏/读不出；`Money/XP/成就` 仍是正常数据（货损只是当年少收的钱）。
5. **若已打包**：用重打包前的 exe 覆盖即可（打包产物在 `artifacts/` 不入 git），无需数据操作。

### 8.6 验收标准（Definition of Done，逐项勾）

**功能**

- [ ] 6 份合同都有货类/`CargoName`/三系数，Garage 行、选中摘要、底栏规则说明可见且不溢出（5 行旧板与 6 行 city 板均看）。
- [ ] HUD 左下 3 行（燃油/车况/货物 或 船体/航程/货物），货物标签随合同变（鲜货/急件/茶瓷/建材/海货/鲜配），颜色按档（绿/橙/红），值 `%d%% 档名`。
- [ ] 告警 pill：超速→`超速 · 限 58 km/h · 冷机升温 −3.0%/秒`；轻损/重损→对应扣款文案；优先级/呼吸描边/位置正确；`Paused`/`Result` 不显示。
- [ ] 四种伤害都实际触发且数值与 §3 表一致：Hit（`4+16F+10T`）、急刹（`6F`）、急转（`5F`）、超速（`3T/s`）、运河急停（`4F`）；重货只剩 Hit 4。
- [ ] 结算：5 行明细（第 5 行 `货物 x% · 档名`）；FinalGrade 封顶；标题映射正确；`CargoPenalty` 精确 = 0 / 10% / 25% × Base；`Reward` 净额；`LastRewardNote` 含 `− N 货损`（有扣款时）；无扣款时与改前完全一致。
- [ ] `CleanBonus`/`CleanStreak`/`BestStreak`/`EcoBonus`/`GarageBonus`/`WeatherBonus`/`TimeBonus` 公式与语义未变（代码 diff + 自动脚本数据双重确认）。
- [ ] 暂停、重开（R）、换合同、回菜单再进、结算重复调用（状态机）全部表现如 §7.7。

**自动**

- [ ] `-ShanhaiScript=cargo`：9 张 `ue-cg-00…08` 全部产出且目检通过（§7.2 表）；4 条 settle 干净档逐字匹配（§7.3）；事件日志 1 条 brake + 3 条 hit 匹配；0 Fatal/Assertion。
- [ ] 既有：`shots` 16 / `highway` 6 / `weather` 6 / `garage` 14 / `coast` 6（+ `city`）全部跑通；settle 均有 `cargo=100 cargoGrade=0 cargoPenalty=0 cargoOver=0.0`；同存档副本的 `reward` 等既有字段与改前一致；截图数/名不变；0 Fatal/Assertion。
- [ ] 旧档（高等级/升级/streak 的 `shanhai_career.json`）跑 `cargo`：R 表不变量通过；游戏不报错。
- [ ] 0 空指针崩溃（`activeContract="bogus"` 手工一次）；`FMath::RoundToInt` 边界（90/60）按 §3.1 行为。

**数据/日志/文档**

- [ ] `FShanhaiCareer`、`Version`、`LoadOrMigrate/Save/DebugSummary`、成就数/投资无改动（`git diff` 可见）。
- [ ] settle 行的既有 key 顺序与 `| company=…` 原样，新增 4 个字段在 `ach=… of …` 后；`cargo=` 为整数；`cargoOver` 1 位小数。
- [ ] 代码数值与本文 §2.3 / §3.8 一致（若有偏差，先改本文再改码或反之，二者同提交）。
- [ ] 实现完成后更新 `README.md`（货类/完好度玩法、`cargo` 脚本、QA 记录、已知问题）、`docs/ROADMAP_V2.md`（M3.2 条目、工作日志、差距）并归档 `docs/screenshots/`；**本轮（只写设计的这轮）不做这些**。
- [ ] 可选：lead 重打包 + 打包 exe 跑 `cargo`/`garage`（由 lead 决定，不阻塞源码验收）。

### 8.7 实现时的负向清单（**不要做**）

- 不要改 `CleanBonus` 的公式/档位、不要用货损作为 `CleanBonus` 的乘区、不要因货损清零 `CleanStreak`（连洁只看 `Hits`）。
- 不要新增正向 `CargoBonus`、不要改 `Out.Reward` 里任何既有项的基数（车库%/天气%/时效/节能/连洁）。
- 不要往 `FShanhaiCareer` / 存档 / `DebugSummary` / 成就目录加东西；不要动 `Version`。
- 不要改既有脚本的 `AutoWait`/镜头/截图名/目标速度/`TruckToBay`/`CanalTo`；不要用「重置货物」掩盖自动掉货。
- 不要调 `TickTruck` 既有物理（加速度/刹車力/`MaxSteer`/`Limit`/`ScrapeCooldown`/`Condition/Fuel`）来「让货损好看」；货损是观察者，不改驾驶手感。
- 不要在 `TickTruck/TickCanal` 里调 `FinishRun`、不要 `ShowToast` 之外加音效/粒子（v1 无新资产）。
- 不要在 Result 状态重新计算/回写 `CargoIntegrity`；不要在 `RefreshUi` 里调用会修改 sim 的函数。
- 不要用浮点 `CargoIntegrity` 做等级判定/日志 `cargo=`/UI 文字（一律先 `PctOf` → 整数，保证三处一致）。
- 不要新增 `|` 字段给 `ContractRows`（会动 `SP[4]` 锁定判断等）；不要把货类塞进 `SP[0]` 标题。
- 不要把 `SafeSpeed` 用在非温控合同上；不要在 `TickCanal` 加超速/急转。
- 不要给 6 行合同板/Map 节点自作主张改布局；不要动 `ShanhaiUI.h`。
- 不要在 `cargo` 脚本里调用 `ApplyRun`、直接改 `CargoIntegrity` 或用「假数据」演示；必须真实驾驶 + 真实 `FinishRun`（当前方案已全是真实事件）。
- 不要在没清档/没备份的旧档上跑 `cargo` 并把绝对 reward 当失败依据。

---

## 9. 附录

### 9.1 离线演算的方法、假设与局限（§3.7 数据的来源）

- **做了什么**：用 Python 把以下源码逻辑 1:1 复刻成数值演算：`FShanhaiRoute::Build`（Catmull-Rom 每段 24 采样 → 累计弧长 → 2 m 重采样）、`FrameAt`（±1.2 m 差分求 Yaw/Right）、`Nearest`（先找最近采样点再在相邻两段投影）、`TickTruck`（油门/刹车/阻力/速度积分/转向 `FInterpTo`/`YawRate`/位置积分/护栏推回/`ScrapeCooldown`）、`UpdateAuto` 的 lane assist（`AutoSteer` 的 3.2/0.35/±0.9 与 `AutoThrottle` 的 0.45 增益、目标 12.5/21+UpPower、运河 5.6/0.7），`Dt ∈ {1/60, 1/30, 0.05}` 三档各跑一遍。
- **关键输入**：`Ctrl`（山路 22 点，全长 1533.8 m）、`CtrlHw`（高速 19 点，1525.4 m）、`CtrlCoast`（海岸 13 点，891.8 m）；`StartS=22`（`ResetTruckSim`）；初始 `Lateral` 1.85（高速 2.35）；`UpPower 0..3`；`MaxFwd=22.2×(1+0.08×Up)`。
- **结果稳健性**：三档 `Dt` 的最高速度一致到 0.01 m/s；`cargo` 的 D 积分差 <0.1 s（约 0.3 点完好度）；`cargo=87` 在四档 Dt 下都取整为 87。因此阈值余量（1.13 m/s / 2.2 m/s² / 4×）不是靠帧率侥幸。
- **局限（如实说明）**：这是**按源码复刻的离线演算，不是 UE 实跑**；未模拟真实帧抖动下 `FInterpTo` 的精确浮点、蓝图中无、VSM/Lumen 无关；`bCompiling` 帧未纳入（正常脚本在 Autopilot ready 后不再编译；`cargo` 的 B 用开关覆盖防它，D 的 `bAutoFullThrottle` 在编译帧回落 0/0.55 可能让 D 的超速时长少零点几秒 → 仍 60–89、`cargoGrade=1`、`cargoPenalty=168` 不变，只是 `cargo=` 可能高 1–2 点）。**所以：实现后以 `cargo` 的 settle tail 与 `cargoOver` 实测为准，本文的精确值默认按「干净档」快照，用 §7.3-R 的不变量兜底。**
- 若 lead 想把演算脚本入库（便于以后调阈值）：建议放 `tools/qa/cargo_threshold_probe.py`（非必须；本次未入库，避免给仓库加非产品文件）。

### 9.2 备选与二期（不建议在 v1 做，但留好接口）

1. **正向 `CargoBonus`（若 lead 明确要）**：`FRunOutcome` 加 `int32 CargoBonus = 0;`；`Out.CargoBonus = (Out.CargoGrade == 0) ? FMath::RoundToInt(0.10f × Out.BaseReward) : 0;`；`Reward += CargoBonus`；settle 日志追加 `cargoBonus=`；`LastRewardNote` 追加 ` + N 完好`。代价：highway 3186 → 3396、garage 3306→3516/3346→3556、coast 等全部断言与 README 数字要改；与「既有奖励断言兼容」冲突。**默认不做。**
2. **回冷 / 温度模型**：加 `float CargoHeat = 0.f; float CargoIntegrityCap = 100.f;`（或把现有 `CargoIntegrity` 当「当前值」，另存 `CargoPermanentLoss`）。超速 `Heat += (2.0 + extra)·T·Dt` 封顶 40；`Speed ≤ SafeSpeed` 时 `Heat -= 1.5·Dt`（回冷）；碰撞 `CargoIntegrityCap -= HitDamage`；HUD 显示 `min(100 − Heat, Cap)`；结算 `min(100 − Heat, Cap)`。收益：给「赶时间 vs 货温」取舍；代价：多 2 个字段、HUD 解释成本、`cargo` 断言需控制停车时长（本案 A/B/C/D 都是短程，需重新演算），且山路/海岸无限时 → 超速可被慢行洗白。**二期评估。**
3. **随机事件（最小可行）**：预置确定性「颠簸带」（按 `S` 区间，如山路每 300 m 一段，进入前 2 s 屏幕提示「前方路面颠簸」；在带内若 `Speed > 9 m/s` 则一次 `−4×F`；低速通过无伤）。是「有预告的确定性事件」而非真随机；需新 `FTruckSim` 计时/新 HUD 提示、在 `TickTruck` 按 `S` 判定；会改自动脚本（自动巡航 12.5–21 m/s 会中招 ⇒ 自动需减速/或默认不激活）。**v1 不做**；接口可复用同一个扣分/日志入口。
4. **更细的易碎**：`CargoType=Fragile` 的「急转」也可按 `|Steer|` 或横向 jerk 细分；运河急转；v1 已够。
5. **存档类**：`BestCargoPct` / `TotalCargoLoss` / 成就「完好送达 ×5」——会改 `ach=… of 8` 与存档；二期。
6. **表现类**：货箱晃动/`Shake` 增强（超速时轻微抖动）、仪表「货温」数字、音效；v1 不做（避免新资产/新音频）。

### 9.3 待 lead 确认的问题（都有默认答案，不阻塞实现）

| # | 问题 | 本文默认（按此实现即可） | 若想改 |
|---|---|---|---|
| Q1 | 用「只扣不加的 `CargoPenalty`」还是正向 `CargoBonus`？ | **Penalty 只扣不加**（旧奖励断言逐分不变，§3.5 ⑤） | 要正向 → §9.2-1；需接受旧数字变动并同步断言/README |
| Q2 | `hw_express` 的 Cargo 文案「冷链急件 12.4 t」是否改「精密急件 12.4 t」？ | **不改**（只加「易碎」标签；§2.5） | 1 行改文案，无逻辑影响 |
| Q3 | `city_run` 的货类与 `SafeSpeed` 最终值（取决于 city 自动巡航目标） | **`FragileColdChain`, F=.35, T=.8, SafeSpeed=16.0**，前提 city 仍用 12.5+UpPower；否则按 §2.4 调 | 合并后看 `city` tail 再定；必要时改 `Fragile / SafeSpeed=0` |
| Q4 | 是否要「`cargo` 的 9 张截图」归档进 `docs/screenshots/`、编号怎么排？ | 先出到 `artifacts/ue/ue-cg-*.png`，实现通过后由 lead 定编号并补 README 截图清单 | 低优先级，不影响验收 |
| Q5 | 实现轮是否由我（gameplay-m3）在 city 合并后直接改码并实跑？ | 等 lead 通知；本设计已按「合并后可直接照做」写全 | lead 安排 |
| Q6 | 是否加 `ShanhaiCargo::bEnabled` 软开关？ | **默认不加**（回滚靠 revert/改数据，§8.5） | 若想要运行时软关，10 行，无副作用 |

---

### 附：本文档的「单一真源」约定

- 数值：**§2.3 合同表 + §3.8 常量表 + §3.5 ③ 公式**。代码实现后若调整了任何一个（例如 `SafeSpeed` 16→17、`HitCold` 10→8），必须**同一个提交**里改本文与 `cargo` 期望值，并在提交说明里写「why」。
- 文案：**§5.6 总表** + §5.2 / §5.3 / §5.4 的逐字串；代码与截图以这些为准。
- 日志：**§6.2 + §7.3**；任何新 key 只允许追加在 `cargoOver=…` 之后、` | ` 之前，禁止重排既有 key。
- 锚点：**§4.8**；合并 city 后按 §8.3 的 grep 重新定位。

> 完成本文档时仓库状态：只新增 `docs/DESIGN_M3_CARGO.md`（未改任何源码/README/ROADMAP、未构建、未提交）；`HEAD` 为 feda1c3，city-builder 的工作树改动未合入、未被本任务触碰。
