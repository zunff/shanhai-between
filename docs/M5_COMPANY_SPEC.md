# M5 阶段1：存档槽 + 联运公司 2.0 实现口径（career-company）

> 对应 `docs/M5_SPEC.md` §1–§3；审计 `docs/M5_AUDIT_FINDINGS.md`。本文是数据层/存档/GameMode 流程的实现口径与 UI 接口契约（company-ui 的 `docs/M5_UI_SPEC.md` 是绘制口径）。
> 代码：`ShanhaiCareer.*`、`ShanhaiCompany.*`（新）、`ShanhaiSaveSlots.*`（新）、`ShanhaiMarket.*`、`ShanhaiExplore.*`、`ShanhaiGameMode.*`、`ShanhaiAutoGameplay.cpp`、`ShanhaiAuto.cpp` 未改。
> 测试：`-ShanhaiScript=slots` / `company`（新）+ `market` / `explore` / `career` / `multistop`（M4 脚本已同步 M5 语义）。

## 1. 存档槽（`ShanhaiSaveSlots.*`）

### 1.1 文件布局（`SavedDir = FPaths::ProjectSavedDir()`）
| 路径 | 说明 |
|---|---|
| `shanhai_slots/slot1.json` … `slot3.json` | 每槽独立主档（schema v5，UTF-8 无 BOM） |
| `shanhai_slots/slotN.bak1.json` … `.bak3.json` | 每槽 3 份滚动备份（bak1 最新；保存时 main→bak1、bak1→bak2、bak2→bak3） |
| `shanhai_slots/slots.json` | 槽摘要/最近使用槽（`lastSlot`） |
| `shanhai_slots/slotN.corrupt.json` | 主档损坏时保留的原始字节 |
| `shanhai_settings.json` | **全局共享**设置：`quality` 0/1/2、`volume` 0..100、`onboarding` 0/1（键位/座舱设置本就在全局 `Saved/shanhai_cockpit.txt`） |
| `shanhai_career.json` | 槽 1 的兼容镜像（v5）；旧 `LoadOrMigrate`/旧脚本仍可读。旧 v4 原始字节归档为 `shanhai_career_v4_archive.json` |

- **旧 v4 自动升级进槽 1**：`Initialize(SavedDir)` 幂等；若槽 1 不存在且 `shanhai_career.json` 为 v4/v5，则解析升级为 v5 写槽 1，原始 v4 归档；v1–v3 只归档（`shanhai_career_legacy_v{1,2,3}.json`）不迁移；损坏字节保留 `.corrupt`。
- **原子写入**：每份文件先写 `*.tmp` 再 `Move(Replace)`；保存前用同一严格 reader 校验 payload，校验失败不触碰旧档。
- **损坏恢复**：`LoadSlot` 主档损坏 → 保留 `.corrupt` → 依次尝试 bak1..bak3，成功则写回主档并返回 `Msg`（UI toast）。`RestoreBackup` 显式恢复，先把当前主档滚入备份链再写回所选备份。
- **另存为**：`SaveSlotAs` 只写空槽（已有档返回失败）；UI 可用 `Ui.SlotModal=5`（当前槽 Y 键 / 空槽）触发，成功后 `CurrentSlot` 切到新槽。
- **删除**：`DeleteSlot` 删除主档+3 备份+corrupt；若删的是当前槽则 `CurrentSlot=0`、内存 Career 重置为默认。

### 1.2 API（`namespace ShanhaiSaveSlots`）
```cpp
struct FSlotMeta { int32 Slot; bool bExists,bCorrupt,bLegacy,bHasBackup; int32 BackupCount; FString CompanyName; int32 Money,Level,Brand; int64 GameMinutes,PlayMillis,SavedAtUtc;
                   FString SavedAtLabel,PlayLabel,GameTimeLabel,BrandName,Note,StatusLabel,NoteLabel; };
struct FBackupInfo { int32 Index; int64 SavedAtUtc,Bytes; FString Label,CompanyName; int32 Money,Level; };
bool Initialize(SavedDir);                       // 迁移 + 目录/元数据初始化；返回是否导入了旧档
TArray<FSlotMeta> ListSlots(SavedDir);           // 固定 3 项（空槽也有）
FSlotMeta GetSlot(SavedDir, Slot);
int32 LastUsedSlot(SavedDir); void SetLastUsedSlot(SavedDir, Slot);
bool SaveSlot(SavedDir, Slot, C, FString* Msg);  // 滚动备份 + 原子写 + 槽1镜像 + meta
bool SaveSlotAs(SavedDir, Slot, C, FString* Msg);
bool LoadSlot(SavedDir, Slot, FShanhaiCareer& Out, FString* Msg); // 主档→备份回退
bool DeleteSlot / RenameSlot(SavedDir, Slot, NewName, Msg);
TArray<FBackupInfo> ListBackups(SavedDir, Slot);
bool RestoreBackup(SavedDir, Slot, BackupIndex 1..3, FShanhaiCareer* Out, FString* Msg);
FGlobalSettings LoadGlobalSettings(SavedDir); bool SaveGlobalSettings(SavedDir, Quality, Volume, Onboarding);
void StoreGlobalSettingsFrom(SavedDir, C); void ApplyGlobalSettings(SavedDir, FShanhaiCareer& C);
FString FormatSavedAt(int64 Utc); FString FormatPlay(int64 PlayMillis, int64 GameMinutes);
```
- `ShanhaiCareer::ParseJson(Raw, Out, &Why)` / `ToJson(C)` / `VersionOfRaw(Raw)` 是槽与旧路径共用的 codec；`ParseJson` 接受 v4（内存升级）与 v5。
- 槽名 2–12 字（`ShanhaiCompany::ValidateCompanyName`）。

### 1.3 GameMode 槽流程（public hooks，供 company-ui 调用）
- 启动（非自动脚本）：`ShanhaiSaveSlots::Initialize` → 有 `lastSlot` 则 `LoadSlot` 并应用全局设置 → `State=Slots`（公司存档页）；无槽则 `Career=Defaults` 仍停在 `Slots`。
- `CurrentSlot`（1..3；0=未选）、`EnterSaveSlots()`、`EnterCompany(Tab)`、`LoadSlotAndEnter(Slot)`（读档；若 `Resume` 有效 → 留在 `Slots` 且 `Ui.SlotModal=6` 继续/放弃）、`NewCareerInSlot(Slot, Name, Brand)`、`SaveToCurrentSlot()`、`SaveAsSlot(Slot)`、`DeleteSlot(Slot)`、`RenameSlot(Slot, Name)`、`RestoreBackup(Slot, Index)`、`ResumeSavedContract()`、`AbandonSavedContract()`、`SaveCareerNow(Where)`、`RefreshSlotCards()`、`RefreshSlotBackups()`。
- 自动保存：接单/结算/购车/卖车/挂车/雇/解雇/指派/手动保存/暂停/退出到菜单/退出游戏 + 每 30 秒保底（仅非自动脚本且已选槽；Slots 页不自动保存）。
- 自动脚本（`-ShanhaiScript=...`）仍走旧单文件 `shanhai_career.json`（`LoadOrMigrate`/`Save`），不影响真实槽。

## 2. schema v5（`ShanhaiCareer`）

旧 v4 全部字段保留（读/写镜像兼容）；新增字段缺失取默认。`version` 写 5；`ParseJson` 接受 4/5；旧 v4 字段 `trucks/garages/drivers` 仍写（由 v5 车队状态重建镜像）。

| 新字段（JSON key 同名） | 说明 |
|---|---|
| `gameMinutes` int64=420 | 自 Day0 00:00 起的游戏分钟；新档 07:00=420；1 现实分钟 = 12 游戏分钟 |
| `gameStartDate` int=20261222 | Day0 的 YYYYMMDD（新档取创建当天；`GameDateKey(C)` = 起始日 + `gameMinutes/1440`） |
| `weatherSeed` int=20261222 | 每槽天气种子（weather-time 读） |
| `weatherMode` int=-1 | -1 自动 / 0 锁晴 / 1 锁雨 / 2 锁雾 |
| `playMillis` int64 | 现实游玩毫秒（槽卡"游戏时长"） |
| `clockRemainder` int 0..999 | 时钟小数余量（千分之一游戏分钟） |
| `tractorUnits` `[FTractorUnit]` | `uid, model, plate, city, driverId, bPlayer, condition, boughtPrice, odometerKm, boughtGameMin, bUsed` |
| `currentTractor` uid | 玩家当前车头 |
| `trailerUnits` `[FTrailerUnit]` | `uid, type(box/reefer/flatbed), plate, city, driverId, condition, boughtPrice, odometerKm, boughtGameMin, bLegacy` |
| `currentTrailer` uid | 玩家当前挂车（空=未挂） |
| `driverStates` `[FDriverState]` | 12 名：`id, hired, level, xp, safety, punctual, business, region, cargoPref, acceptOrders, tractorUid, trailerUid, orderId, origin, dest, cargoName, cargoType, departMin, arriveMin, distanceKm, trips, netProfit, totalFreight, totalWages, totalKm, lastTrip*` |
| `companyOrders` `[FCompanyOrder]` | 公司承运单池：`id(co_N), seq, region, cargoType, cargoName, title, weightT, distanceKm, fromCity, toCity, originPoi, destPoi, stops, freight, urgency, minLevel, timeLimit, timeBonus, ownTrailer, trailerMask, createdMin, expireMin, status(0待接/1司机/2玩家/3完成), driverId` |
| `orderSeq/orderDay/orderRefreshMin` | 单池生成状态 |
| `ledger` `[string]` | `seq\|gameMin\|dateKey\|category\|title\|amount\|balanceAfter\|income\|expense\|refId`，最多 200 条 |
| `ledgerSeq` | 账本序号 |
| `driverTripsTotal/driverNetTotal/companyOrdersDone/ownOrdersDone/trailersBought/tractorsBought` | 统计/成就 |
| `cargoHauled` `[18 ints]` | 18 货类累计承运次数（玩家+司机） |
| `ownChurn` / `ownRemoved` | 自有挂车 tab 独立 churn（8 条保底） |
| `resume` `{active, contractId, cityId, fromCity, toCity, mode, stopIndex, truckS, posX, posY, posZ, yaw, cargoIntegrity, elapsedSec, fuelLeft, hits, savedGameMin}` | 中途合同恢复快照 |
| `guideMask` int 0..31 / `guideDismissed` bool | 5 步引导进度（bit0 取旧挂车 / bit1 接首单 / bit2 交付 / bit3 服务区休整 / bit4 雇司机并派车）；v4 升级=31/true |

- 旧三项升级字段 `upPower/upTank/upComfort` **保留并迁入新体系**：仍是唯一来源（0..3），由公司页"技术升级"`BuyTechUpgrade` 购买；效果沿用 `ShanhaiTruck` 读取（动力 +8%/级、节油 -10%/级）与 `ApplyRun` 的洁净奖励 +8%/级。v4 旧值原样保留。
- `WeatherBonus` **废弃**：`ApplyRun` 不再给旧 `Career.Weather` 风险补贴（恒 0）；昼夜/天气由 weather-time 的 `GameMinutes/WeatherSeed/WeatherMode` 驱动，无第二套现金奖励。
- `DriverIncome` **废弃**：`ApplyRun` 的 `Out.DriverIncome` 恒 0；司机只在真实出车到达时按趟结算（见 §4）。`DriverPost/DriverIncomeFor/DriverIncome` 仅作旧 UI 只读兼容（`ShanhaiCompany::LegacyDriver*`），不参与经济。
- `activeContract` 保留；中途合同恢复用 `resume`。
- 旧档迁移（`UpgradeV4ToV5`）：资金/等级/经验/探索/成就/已雇司机/车库/贷款/信用/声望/旧三项升级全部保留；`OwnedTrucks`→对应车头实例（同款保留 1 辆；旧档可超新容量，只限制新增）；补发 1 辆旧厢式挂车（`tl_1`, `bLegacy`）；已雇司机按 `DriverPosts` 保留区域并自动绑定空闲车头；`GameStartDate`=升级当天、`GameMinutes=420`；市场时钟迁到游戏时钟（`MarketDay=GameDateKey`、`MarketLastRefreshUtc=25200`、churn/removed 清空）；写期初账本 1 条；`GuideMask=31`。

## 3. 联运公司 2.0 数据/公式

### 3.1 车头（4 款，可多辆；`ShanhaiCareer::TruckCatalog()`）
| Id | 名称 | 价格 | 等级 | 载重 | 油耗系数 | 车速系数 |
|---|---|---|---|---|---|---|
| `sh_light` | 山城轻骑 · 4×2 牵引车头 | ¥12,000（新档自带 1 辆） | 1 | 12.0 t | 0.86 | 0.97 |
| `sh_mid` | 秦川中继 · 6×2 牵引车头 | ¥26,000 | 2 | 17.0 t | 1.00 | 1.03 |
| `sh_eco` | 雾都电驱 · 4×2 电动牵引车头 | ¥38,000 | 3 | 14.0 t | 0.68 | 1.01 |
| `sh_heavy` | 成渝重卡 · 6×4 干线牵引车头 | ¥46,000 | 4 | 24.0 t | 1.12 | 1.06 |

- 每辆独立 `uid/车牌/归属城/状态/车况/里程/购入价/是否二手`；每名司机必须绑定 1 辆车头；玩家可切换自己驾驶的车头（`SelectTractor`）。
- 购买 `BuyTractor(C, ModelId, CityId, bMakeCurrent)`：需拥有该城车库、`公司等级 ≥ MinLevel`、`该城车头数 < 车库等级`、资金足够；成功扣款、生成实例、`TractorsBought++`、账本"购车"。
- 二手残值 `TractorResaleValue = Price × clamp(0.60 − 0.00002×OdometerKm, 0.30, 0.60)`（二手购入再 −5%）；`SellTractor` 回款、账本"卖车"；绑定司机自动解绑；玩家当前座驾卖出需有其他空闲车头否则拒绝。
- 调拨 `TransferTractor(Uid, City)`：需目标城有车库且有空位、车头未绑定司机；调拨不产生费用。
- **有效载重** `EffectiveLoadT = 当前车头.LoadT + 当前挂车.LoadBonusT`。

### 3.2 挂车（3 型；`ShanhaiCompany::TrailerCatalog()`；按资金自由买，无数量上限）
| TypeId | 名称 | 价格 | 附加载重 | 允许货类（`TrailerMask`） |
|---|---|---|---|---|
| `box` | 厢式挂车 | ¥6,000 | +2.0 t | 普货/易碎/瓷陶/高值/茶叶/电子/快递/家电（bit0） |
| `reefer` | 冷藏挂车 | ¥9,500 | +1.5 t | 冷链/温控易碎/医药/鲜花/海鲜/时令水果（bit1） |
| `flatbed` | 平板挂车 | ¥11,000 | +5.0 t | 普货/高值?（仅 bit2：家具/钢材/水泥预制件/玻璃幕墙/快递/家电） |

- 新档自带 1 辆旧厢式挂车（`tl_1`, `bLegacy`, 购入价记 3000）；`CurrentTrailer` 默认挂上。
- `BuyTrailer(C, TypeId, CityId, bMakeCurrent)`：需该城车库；扣款；`TrailersBought++`；账本"购挂车"；可自由买多辆。`SellTrailer` 残值同车头公式（legacy 挂车 50%）；`SetCurrentTrailer(Uid or "")` 挂/换/卸；`TransferTrailer(Uid, City)` 调拨（绑司机则解绑）。
- 玩家接"自有挂车"专线单（`TrailerMask != 0`）需**当前挂车**类型在允许集合内；基础 12 货类为"通用货源"（`TrailerMask=0`，任意/无挂车均可接）。无挂车不能接专线单。

### 3.3 车库 / 容量（`ShanhaiCareer::GarageCatalog()`）
- 重庆初始 Lv1；西安 ¥32,000、成都 ¥36,000；升级 Lv2 ¥12,000、Lv3 ¥20,000。
- **Lv1/2/3 = 1/2/3 个车头位 + 司机位**；`TractorSlots = DriverSlots = Σ车库等级`；3 城满级 = 9 车头位/9 司机位（12 名司机中最多雇 9，余 3 待业）。
- `BuyOrUpgradeGarage(C, City)`：扣款、账本"车库"、镜像 `Garages/GaragesV4`。旧 v4 已雇/已购超额不强制清退，只限制新增。

### 3.4 司机（12 名；`ShanhaiCareer::DriverCatalog()`）
| Id | 姓名 | 初始 安全/守时/商务 | 招聘费 | 工资基数/每 km | 默认区域 |
|---|---|---|---|---|---|
| `drv_zhou` | 周师傅 | 3/2/1 | 6,000 | 100 / 10 | 重庆 |
| `drv_lin` | 林师傅 | 2/4/2 | 9,000 | 120 / 11 | 西安 |
| `drv_tang` | 唐师傅 | 2/3/3 | 10,000 | 120 / 11 | 成都 |
| `drv_he` | 何师傅 | 4/3/2 | 13,000 | 150 / 13 | 重庆 |
| `drv_ma` | 马师傅 | 3/4/3 | 15,000 | 160 / 14 | 走廊 |
| `drv_su` | 苏师傅 | 4/4/5 | 18,000 | 200 / 16 | 走廊 |
| `drv_guo` | 郭师傅 | 4/2/2 | 8,000 | 110 / 10 | 重庆 |
| `drv_shen` | 沈师傅 | 3/4/2 | 11,000 | 140 / 12 | 西安 |
| `drv_han` | 韩师傅 | 2/2/4 | 12,000 | 130 / 13 | 成都 |
| `drv_luo` | 罗师傅 | 4/3/3 | 15,000 | 170 / 14 | 重庆 |
| `drv_wei` | 魏师傅 | 3/5/3 | 17,000 | 180 / 15 | 走廊 |
| `drv_jiang` | 蒋师傅 | 5/4/5 | 24,000 | 220 / 18 | 走廊 |

- `HireDriver(C, Id, Region="")`：需 `已雇 < 司机位`、资金；自动选区域（缺省=默认区域/首个有车库城市），自动绑定该区域空闲车头（无则"缺车头"）、空闲挂车（可选）；`DismissDriver` 解绑车头/挂车、在途单释放回池、不退招聘费。
- `AssignDriverRegion(C, Id, Region)`：`chongqing/xian/chengdu/corridor`；城市需有车库；空闲时自动换绑区域空闲车头；在途司机跑完当前趟后生效。`BindDriverTractor`（不可绑玩家当前座驾/他人车头；城市区域需同城；在途不可换）、`BindDriverTrailer`（可空=解绑；不可抢玩家当前挂车/他人挂车；在途不可换）。
- `SetDriverCargoPref(C, Id, -1..17)`、`SetDriverAcceptOrders(C, Id, bool)`。
- **三技能 0–5**：安全=降货损/异常；守时=缩在途时间；商务=提运费。每趟经验升级（见 §4）时自动给当前最低项 +1（并列按 安全→守时→商务），满 5 封顶。
- 等级 1–10（`DriverLevelTitle`：新手/成长/熟练/资深/金牌）；`XP` 每趟 `60 + 2×km (+20 完好)`；`XPNeed = 100 + 40×(Level−1)`；`AddDriverXp` 自动连升。

### 3.5 公司承运单池（`ShanhaiCompany::EnsureOrders/Orders/FindOrder`）
- 每城 4 条通用 + 2 条专线；走廊 3 条通用 + 2 条专线；`EnsureOrders` 补位/清过期（通用 240 游戏分钟、专线 300 游戏分钟）/跨日重生成；硬保底 `AvailableOrderCount ≥ 12`。
- 通用单货类来自旧 12 类（`bOwnTrailer=false`, `TrailerMask=0`）；专线单来自新增 6 类（`bOwnTrailer=true`, `TrailerMask=货类允许挂车`）。
- 玩家可接：`ShanhaiMarket::CompanyPoolOffers(C)`（`FMarketOffer.bCompanyOrder=true`）；`StartContract(co_Id)` 时 `ReserveOrderForPlayer`（Status 0→2，司机不再抢）；完成时 `ApplyRun`→`OnOfferCompleted`→`CompleteOrder`（`CompanyOrdersDone++`、`OwnOrdersDone++` 若专线、从池移除、`Out.bCompanyOrder=true`）。放弃时 `ReleaseOrderForPlayer`（2→0）。
- 司机派单 `TryDispatchDriver`：优先专线（高运费），其次运费高；条件：已雇+开启接单+在途空+`DriverCanDrive`+区域匹配+货类偏好+公司等级≥MinLevel+专线需绑定挂车且类型匹配+`WeightT ≤ 车头 LoadT + 司机挂车 LoadBonusT`。`DispatchAllIdle` 逐个派单。
- 订单字段 `Freight`（基础运费）`= round((km×60 + 350) × (1 + 0.18×Urgency) × (专线 ? 1.35 : 1.0))` 取整到 10，最低 500；`TimeLimit` 玩家接单用：城市 `max(60, km×1000/12.5×1.55+45)` 秒，走廊 `km×1000/16×1.85+70`；`TimeBonus=15%`；`CleanBonus=25%`。

### 3.6 司机真出车（无实体车；`ShanhaiCompany::Tick/AdvanceGameMinutes/ProcessArrivals`）
- **时钟**：`AdvanceClock(C, RealSeconds)`：1 现实秒 = 0.2 游戏分钟（1:12），`ClockRemainder` 千分位累积；`PlayMillis` 记录现实时长。GameMode 只在 `State==Playing` 且未开设置/导航地图/设施面板时调用 `AdvanceGameClock(Dt)`；暂停/菜单/市场/探索/车库/公司/存档页/设置/设施面板不推进。服务区休整走 `AdvanceGameMinutes(C, 60/360/到次日06:00)`，期间司机照常到达结算并自动接下一单。
- **在途时长** `DriverTripDurationMin = clamp(round((km×5.2 + 22) × factor), 45, 360)` 游戏分钟；`factor = (1 − 0.06×守时) × 夜间0.90 × 早晚高峰(07–09/17–19)1.12`。20km ≈ 2.1h（守时 0）/ 1.5h（守时 5）；30km ≈ 3h / 2.1h。现实约 7.5–15 分钟。
- **到达结算**（`ProcessArrivals`，按 ArriveMin 升序）：确定性 RNG（订单 seq + 司机 id + 到达分钟）。
  - 异常/货损概率 `max(2%, 14% − 2%×安全)`；异常时货损 `6–18%`（6 + RNG(13)）。
  - 有效运费 `= round(订单 Freight × (1 + 0.04×商务))`；实收 `= round(有效运费 × (1 − 货损%))`。
  - 工资 `= round((工资基数 + km×每km) × (1 + 0.05×(Level−1)))`。
  - `净利 = 实收 − 工资`；`C.Money += 净利`；`DriverTripsTotal++`、`DriverNetTotal += 净利`、`CargoHauled[货类]++`、司机 `Trips/TotalFreight/TotalWages/NetProfit/TotalKm/LastTrip*` 更新；`CompanyOrdersDone++`（专线再 `OwnOrdersDone++`）；车头/挂车里程增加、异常时车况 −2/−1（下限 40）。
  - 账本 1 条：`Category="司机出车"`，`Income=实收`，`Expense=工资`，`Amount=净利`，`RefId=订单 id`；`Title="<司机> · <起点> → <终点> · <货类> · 运费 ¥X（货损 -N%）− 工资 ¥Y"`。
  - 到达后 `EnsureOrders` + `DispatchAllIdle`：自动接下一单，直到无合适货/改派/挂车不匹配/关闭接单。
- **账本分类**：`期初余额`（旧档升级）、`运费收入`（玩家结算）、`司机出车`、`购车`、`卖车`、`购挂车`、`卖挂车`、`车库`、`雇司机`、`技术升级`、`贷款`、`还款`。`ShanhaiCompany::LedgerSum/Income/Expense/CategoryTotals`。
- **公司统一技术升级**（旧三项升级迁入新体系；车头 tab）：`BuyTechUpgrade(C, 0 动力/1 节油/2 洁净)`；Lv0→1 ¥6,000 / 1→2 ¥10,000 / 2→3 ¥16,000；写入 `UpPower/UpTank/UpComfort`，账本"技术升级"。效果：动力 +8%/级（极速/加速，`ShanhaiTruck` 读取）、节油 −10%/级（油耗）、洁净 +8%/级（`ApplyRun` CleanBonus）。**不再有第二套升级**。

### 3.7 18 货类（`ShanhaiCareer::CargoClasses()`；`CargoTrailerMask`）
| # | 枚举 | 名称 | 允许挂车 | 定位 |
|---|---|---|---|---|
| 0 | General | 重货普运 | 厢式/平板 | 旧 12 类（基础市场 16 动态 / 每日 / 特色 / 通用公司单） |
| 1 | Fragile | 易碎急件 | 厢式 | 旧 |
| 2 | ColdChain | 冷链鲜货 | 冷藏 | 旧 |
| 3 | FragileColdChain | 温控易碎 | 冷藏 | 旧 |
| 4 | Ceramic | 瓷陶器皿 | 厢式 | 旧 |
| 5 | HighValue | 高值精密 | 厢式/冷藏 | 旧 |
| 6 | Pharma | 医药试剂 | 冷藏 | 旧 |
| 7 | FreshFlower | 时令鲜花 | 冷藏 | 旧 |
| 8 | Furniture | 实木家具 | 平板 | 旧 |
| 9 | TeaLeaf | 明前茶叶 | 厢式 | 旧 |
| 10 | Seafood | 深冷冰鲜 | 冷藏 | 旧 |
| 11 | Electronics | 精密电子 | 厢式 | 旧 |
| 12 | SteelCoil | 钢材卷板 | 平板 | **新** 专线/公司单 |
| 13 | CementPrecast | 水泥预制件 | 平板 | **新** |
| 14 | GlassCurtain | 玻璃幕墙 | 平板 | **新** |
| 15 | ExpressParcel | 快递包裹 | 厢式/平板 | **新** |
| 16 | HomeAppliance | 大家电 | 厢式/平板 | **新** |
| 17 | SeasonalFruit | 时令水果 | 冷藏 | **新** |

- 旧 12 类：基础 16 动态/每日/特色不变（`CargoProfiles` 中 6 新类 `bOwnOnly=true`，不进基础 16 生成器）；`TrailerMask=0`（通用货源，任意/无挂车可接，保持 M4 行为与旧脚本兼容）。
- 新 6 类：只出现在 **市场第 4 tab「自有挂车」**（`ShanhaiMarket::OwnTrailerOffers(C)`）与 **公司承运单池**（`bOwnTrailer` 单）；需当前挂车匹配 `TrailerMask`。
- `FMarketOffer` 新增 `bOwnTrailer/bCompanyOrder`；`FMarketFilter.CargoType` 支持 0..17（UI 货类筛选 0=全部、1..18）。
- `CargoHauled[18]` 累计（玩家 + 司机）；成就 `cargo18` 18 类全运。

## 4. 市场（`ShanhaiMarket.*`）M5 变更

- **游戏时钟**：`EnsureFresh/FullRefresh/OnEnterGarage/OnOfferCompleted` 的 `Now` 默认取 `C.GameMinutes×60`（游戏秒）；`MarketDay`/`DailyDay` 取 `GameTodayKey(C)`（= `GameDateKey(C)`，脚本 `SetDateOverride` 仍优先，旧测试确定性保留）。`MarketIntervalSec=600`（10 游戏分钟 = 50 现实秒）；`GarageRefreshMinSec=120`（2 游戏分钟）。`SecondsToMidnight(C)`、`SecondsToMarketRefresh(C)`、`GameTodayKey(C)`、`GameNowSeconds(C)` 已提供；旧无参 `TodayKey()/SecondsToMidnight()` 保留给旧调用。
- **基础 16 动态**：生成/排序/补位规则不变；`ResolveContract` 支持 `dyn_/dynr_`；`ApplyRun` 结算时调用 `OnOfferCompleted` → 加入 `MarketRemoved`、`MarketChurn++`、补位（`MarketOffers` 仍 16 条）；`MarketChurn>15` 触发 FullRefresh。
- **第 4 tab「自有挂车」**：`OwnTrailerOffers(C)` 固定 8 条（仅玩家**已拥有**挂车类型能拉的货类：6 新类权重 10、旧 12 类权重 3；`bOwnTrailer=true`；报酬 `×1.35`；时限 `×0.8`；`TrailerMask=货类允许挂车`）；`Id=own_<date>_<refresh>_<slot>`；完成 → `OwnRemoved` + `OwnChurn++` + 补位（`ownr_`），仍 8 条；`FullRefresh` 重置 `OwnChurn/OwnRemoved`；`IsOwnTrailerOfferId`。
- **公司承运单池给玩家**：`CompanyPoolOffers(C)` 返回 `Status==0` 且未过期的公司单（`FMarketOffer.bCompanyOrder=true`, `Def.bCompanyOrder=true`, `BaseReward=Freight`）；`ResolveContract` 支持 `co_*`（Status 0/2）。UI 可在公司总览 [4..6] 或市场第 4 tab 底部展示；`StartContract` 已支持预留/完成/释放。
- **接线**：`EnterMarket` 调 `EnsureFresh` 并在 refresh/daily 变化时 `SaveCareer`；`EnterCompany/EnterGarageOps(→Company)` 调 `OnEnterGarage` 并在刷新时落盘；`ApplyRun` 内 churn/账本/货类计数/`SaveCareer("settle")` 已接；`RestartMode` 对已消耗的 dyn/own/co 单自动回市场。
- 玩家结算：`Out.DriverIncome=0`、`Out.WeatherBonus=0`；`GarageBonus`（≥2 车库 +8%）与 `CleanBonus` 的 `UpComfort` 加成保留；新增 `Out.CargoType/bOwnTrailerOffer/bCompanyOrder/OwnOrdersDoneAfter/CompanyOrdersDoneAfter`；`ApplyRun` 写账本"运费收入"、累加 `CargoHauled`、`HighwayRuns` 对走廊单也计数、动态/自有/公司单完成触发 `OnOfferCompleted`。

## 5. 探索 / 成就 / 地标

- `ShanhaiExplore::Cities()`：重庆 `RoadTarget=5`（主干道 + 4 支路）、`StopTarget=12`（主 35 + 支路 8 = 43 可发现）；西安/成都仍 RoadTarget=1、StopTarget=8；LandmarkTarget 6/6/8；`TotalOfficialLandmarks()=20`（含 `xa_bingmayong` 临潼兵马俑；城市断言仍 6/5/8）。
- 新增 `ShanhaiExplore::BranchRoads("chongqing") = {cq_airport_loop, cq_guanyinqiao_loop, cq_nanbin_loop, cq_ciqikou_loop}`、`BranchesFoundIn(C, city)`；`FCityCard` 新增 `BranchesFound/BranchTarget`；探索度/ mastery 用新目标重算（旧档缺支路 → 不会误满/误解锁）。`NotifyRoad/NotifyStop` 由 world-nav 上报（新 POI：`cq_airport_logistics/cq_jiujie_parking/cq_haitangxi_pier/cq_shapingba_oldstreet` + 4 辅）。
- 成就 **36 项** = 旧 23 + 新 12（`first_driver/first_trailer/first_driver_trip/fleet9/cargo18/company_lv10/driver9/trailer3/tractor4/garage_max/own_order10/capital100k`）+ `cq_branches`（重庆 4 支路全探索；旧档不触发）。`Achievements().Num() == 36`（测试断言 36；UI 动态读取 `Achievements().Num()`）。`all_routes` 改为可达口径：重庆/西安/成都/走廊各完成 ≥1 单。`AchievementGroup` 把新公司项归"经营"、`cq_branches` 归"探索"；`AchievementProgress` 全覆盖。
- `landmark_all` 仍要求 20 官方地标（已含兵马俑）；旧档按 20 重判（`EvaluateMeta`）。

## 6. GameMode 流程 / 旧入口清理（`ShanhaiGameMode.*` + `ShanhaiAutoGameplay.cpp`）

- 新状态 `EShanhaiState::Slots`（启动公司存档页）与 `EShanhaiState::Company`（联运公司 6 tab：0 总览/1 车头/2 挂车/3 司机/4 财务/5 账本）。旧 `Garage/Ledger/Map/GarageOps` 枚举保留但生产不可达：`ReadInput` 顶部统一重定向到 `EnterCompany(0)`；`EnterGarage()/OpenLedger()/OpenMap()/EnterGarageOps()` 改路由/提示；旧 Z/X/C/V/B 投资、R 旧地图、A/Tab 旧账本输入块已从 `ReadInput` 删除；`BuyInvestment` 仅提示"旧投资入口已下线"。
- `CloseGameplayPage` → 世界菜单（不再回旧 Garage Hub）；`RestartMode` 对已消耗单回市场；`FinishRun` 后 `EnterGarage()` → `EnterCompany(0)`。
- 世界菜单：`G`/Side[2] → `EnterCompany(0)`；`P`/Side[4] → `EnterExplore(0)`（Explore 生产入口）；`C`/Side[1] 在有 Resume 时 → Slots 页 `SlotModal=6`（继续/放弃），否则原"继续上次城市"；`WorldVisitCity` 持久化仍由 world 线写 `Career.VisitedCities`/`WorldSavedCity`（`Resume` 含城市/走廊）。
- 时钟：Tick 内 `AdvanceGameClock(Dt)`（仅 Playing 且未开设置/导航地图/设施面板）；`ShanhaiCompany::Tick` 逻辑 = 时钟+到达结算+补池+自动派单；`RefreshUi` 后 `UpdateGuide()`。`AutoSaveIfDue` 30 秒保底（非自动脚本/已选槽/非 Slots 页）。
- 中途合同恢复：`StartContract` 后立即 `SaveResumeSnapshot`；暂停/退出到菜单/退出游戏/自动保存/手动保存前更新快照；`FinishRun` 清除；`ResumeSavedContract()` 重新进入世界（`StartContract`）后恢复 `Truck.S/Pos/Yaw/CargoIntegrity/Elapsed/Fuel/Hits`、`MultiNextStop`；`AbandonSavedContract()` 释放公司单预留、清快照、回公司页。旧档无位置数据 → `Resume` 无效，正常新局。
- 导航（world-nav 提供 Nav API/字段，company-ui 画）：`V` 开关全屏地图（`SetNavMapOpen`），`ReadInputNavMap` 处理 `HitNavMap`：W/S/↑↓ 选目的地、A/D 切城市筛选、PgUp/PgDn 滚动、Enter/点击"设为导航"→`ConfirmNavSelection`、点击"追加途经"→`NavigateTo(node,true)`、清除→`ClearNavigation`、Esc/V 关闭；`Ui.NavDestSel/NavMapScroll/NavMapCityFilter` 同步。
- 设施面板：`E` 在服务区（POI `Type=="service"`）或车库（`depot`）附近低速 → `OpenFacilityPanel`；`ReadInputFacility` 用 `HitFacility`；服务区行：休整 +1h/+6h/到次日 06:00、查看/招募司机、关闭；`depot`：进入联运公司/车头挂车/车库财务/关闭；货运站（pickup/delivery/landmark）：接公司承运单/刷新当地货源/进入市场/关闭。休整调 `AdvanceGameMinutes`（在途司机结算+自动接单），并更新引导 bit3。设施/导航面板打开时时钟暂停。
- 引导：`Career.GuideMask` bit0..4；`UpdateGuide()` 写 `Ui.bGuideActive/GuideStep/GuideDoneMask`；`G` 切换 `bGuideHidden`（会话级）；bit0 在打开公司挂车 tab 且已挂旧挂车时完成、bit1 `StartContract`、bit2 `FinishRun`、bit3 休整、bit4 `DriverTripsTotal>0`；5/5 后 `bGuideDismissed=true`；旧档升级=31/true 不显示。新档显示；`Onboarding` 是全局首次欢迎卡（设置共享），与引导独立。
- 自动脚本：`slots`、`company`、`ui`（截图）新增；`market/explore/career/multistop` 已按 M5 同步（见 §7）。`bWorldScript` 白名单含 `nav`、`weather`。

## 7. 自动脚本与验收

| 脚本 | 覆盖 |
|---|---|
| `slots` | v4→槽1升级（钱/等级/探索/成就/司机/车库/贷款/旧车→车头/补旧挂车/时钟/市场时间）；3 份滚动备份（bak1..3 顺序）；损坏主档自动回退 bak1 + `.corrupt` 保留；另存空槽/拒绝占槽；重命名/删除；显式恢复备份；全局设置跨槽共享；v3 只归档不迁移；公司名 2–12 字；NewCareer 默认 |
| `company` | 4 车头/3 挂车/12 司机/18 货类/35 成就；v5 默认；载重=车头+挂车；挂车集合；时钟 1:12；自有挂车 tab 8 条/挂车过滤/独立 churn；车库容量 Lv1=1/Lv2=2；买车/卖车残值 60%；买挂车/卖挂车/调拨；司机位上限/自动绑车/解雇解绑；公司池 ≥12 + 专线单；派单在途 ETA；到达净结=实收−工资、商务/安全/守时/等级/经验公式、账本、总览统计、货类计数；玩家接自有挂车单（挂车不匹配拒绝）与 churn；玩家接公司单（预留/完成）；18 货类全运→cargo18；v5 往返；Resume 往返；all_routes/cq_branches/高阶成就；统一技术升级（成本/效果/上限）；车库价表；借还款账本 |
| `market` | M4 基础 16/每日 3/特色 15/筛选排序/刷新/换单 + v5 存取（已同步） |
| `explore` | 3 城/20 地标/重庆 5 道路 12 停靠目标/4 支路/成就 35+/旧档不误解锁/v5 存取/v3 归档（已同步） |
| `career` | M5 经营：默认/等级载重门槛（含挂车 +2t）/12 趟/首司机/车库 Lv2 后第 2 车头/卖车/3 城车库/司机位/贷款信用/声望/统一技术升级/v5 往返（已同步） |
| `multistop` | 多停靠 E 装卸流程（未改语义） |

运行：`UnrealEditor.exe "C:\code\driver\unreal\Shanhai.uproject" -game -windowed -ResX=1440 -ResY=900 -nosplash -log -abslog=C:\code\driver\artifacts\ue\<name>.log -ShanhaiScript=<name> -DisableAllScreenMessages`。日志 `artifacts/ue/`。

## 8. UI 接口（给 company-ui；详见其 `docs/M5_UI_SPEC.md`）

- `FShanhaiUi` 新字段：`SlotSel/SlotModal/SlotBackupSel/SlotBrand/SlotModalInputMax/SlotInput/SlotModalTitle/SlotModalSub/SlotCards/SlotBackupLabels/bHasResume/ResumeLabel`；`CompanyTab/CompanyRow/CompanyScroll/CompanyCity/CompanyModal/CompanyModalTitle/CompanyModalSub`；`bGuideActive/GuideStep/GuideDoneMask`；`bFacilityOpen/FacilityKind/FacilityKicker/FacilityTitle/FacilitySub/FacilityRows/FacilitySel`；`FShanhaiSlotCardUi{Slot,bExists,bCorrupt,bLegacy,bHasBackup,Money,Level,Brand,BackupCount,CompanyName,BrandName,SavedAtLabel,PlayLabel,GameTimeLabel,StatusLabel,NoteLabel}`。`Nav*` 字段由 world-nav 填。
- 输入由 `ShanhaiAutoGameplay.cpp` 的 `ReadInputSlots/ReadInputCompany/ReadInputFacility/ReadInputNavMap/ReadInputGameplay` 处理；布局/命中来自 `ShanhaiGameplayUI.h`（`BuildCompanyRows/BuildCompanyActions/CompanyDefaultAction/HitCompany/HitSlots/CompanyMaxScroll/AchievementsMaxScroll`）、`ShanhaiNavUI.h`（`HitNavMap`）、`ShanhaiM5OverlayUI.h`（`HitFacility`）。`ReadInputSlots` 支持新建/改名输入（Tab 切 8 个中文预设名、ASCII 字母数字追加、退格、←/→ 选品牌色、Enter/点击确认；中文 IME 不在游戏内捕获，用预设名或英文名）。公司改名走 `SlotModal=2`；二次确认（卖车/卖挂车/解雇）先置 `CompanyModal=1` 再按 `HitCompany` Kind=5 执行。
- 市场第 4 tab：`Ui.MarketTab=3` → `ShanhaiMarket::OwnTrailerOffers(C)` + `FilterOffers`；货类筛选 0..18；`MarketCargo=13` 钢材卷板 / `17` 时令水果（注意 UI 0=全部、1..18=枚举+1，company-ui 已按其口径）。
- 槽卡刷新：`EnterSaveSlots/RefreshSlotCards` 保证 3 项；`SlotModal=4` 时 `RefreshSlotBackups` 刷新 `SlotBackupLabels`；新建/改名成功清空 `SlotInput`。

## 9. 遗留 / 风险（如实）
- 中文公司名输入：游戏内只支持预设名（Tab 轮换 8 个）与 ASCII 字母数字；IME 中文输入未接（可后续用 Slate 输入框）。
- `OwnTrailerOffers` 的 8 条按"已拥有挂车类型"生成；玩家只买 1 种挂车时货类池较小，属设计（买更多挂车 → 更多专线货类）。
- 旧 M4 脚本已按 M5 语义改写（`career` 不再断言被动司机收入/6 司机/免费轻卡；`explore` 目标改 5 路/12 停靠；`market` 版本断言 v5）；如 lead 需要"旧脚本原样 PASS"需保留兼容断言，本实现选择语义正确优先。
- `WeatherBonus` 置 0（旧天气经济废弃）；若后续想按真实天气给风险补贴，应由 weather-time 提供确定天气并统一在 ApplyRun 计算，避免双轨。
- `ShanhaiExplore` 的探索度目标调整会使旧档百分比下降（旧档 100% → 约 84%），这是"旧档不误解锁"的预期；`cq_branches` 仅 4 支路全部 `NotifyRoad` 后解锁。
- `ShanhaiNav`/`ShanhaiWorldGen`/`ShanhaiWeather`/`ShanhaiUI` 由其他线并行改；本轮构建 `m5-build-6.log` 通过；后续若 Nav API 签名变动需重编。
- 设施面板依赖 `WorldRt.Pois` 的 `service/depot` 类型与 `Truck.bCanInteract`（`DropS` 泊位）；若 world 线改 POI 类型/泊位判定需同步。服务区休整不消耗现实时间，只推进游戏分钟（符合"休整"设定）。
- 自动保存 30 秒 + 事件保存；极端崩溃可能丢最多 30 秒进度（有 3 份滚动备份兜底）。
- 未改 `ShanhaiUI.cpp`（company-ui 所有）；`ShanhaiTruck.cpp` 未改（旧三项升级的驾驶效果仍由原代码读 `UpPower/UpTank`）。

## 10. 验收记录（2026-12-22 14:30–14:38 HKT）

| 运行 | 日志 | 结果 |
|---|---|---|
| `ui`（18 张截图） | `artifacts/ue/m5-ui-tour.log` | `ALL PASS`，fails=0；18 张 `ue-m5-ui-01..18-*.png` 内容与命名一一对应（slots/new → company 6 tab → market 自有挂车/货类 → 成就 → 确认弹窗 → 挂车不匹配 → 引导 → 设施 → 导航 HUD → 地图/筛选） |
| `slots` | `artifacts/ue/m5-slots.log` | **ALL PASS**，fails=0；3 张 `ue-gc-slots-*.png` |
| `company` | `artifacts/ue/m5-company.log` | **ALL PASS**，73 PASS / 0 FAIL；6 张 `ue-gc-company-0*.png` |
| `m5-build-16.log` | — | Result: Succeeded（含全部最终源码） |

### 10.1 本轮定位并修复的真 bug（测试暴露）
1. **时钟换算 60×**：`AdvanceClock` 把 `RealSeconds*12*1000` 当千分之一游戏分钟 → 60 real s = 720 游戏分钟。改为 `RealSeconds*(12/60)*1000`（即 ×200 千分之一分钟）；60 s → +12 分钟（420→432），`PlayMillis=60000`。
2. **v5 读档数组重复**：`ParseCareer` 以 `Defaults()` 起（自带 1 车头+1 旧挂车+12 司机态），`ReadTractorUnits/TrailerUnits/DriverStates/CompanyOrders/Ledger` 是 `Add` 追加 → v5 读档后 3 车头/2 挂车/24 司机态（slots 5 项迁移 FAIL、company round-trip FAIL、旧 `career` 读档亦受影响）。现在 v5 分支读前 `Reset()` 这 5 个数组。
3. **旧三项升级被清 0**：`UpgradeV4ToV5` 末尾曾 `UpPower=UpTank=UpComfort=0`，与"旧数值迁入统一技术升级、单源保留"冲突。已删除该行；旧档 2/1/1 原样保留。
4. **玩家完成自有挂车专线单 `OwnOrdersDone` 未 +1**：`OnOfferCompleted` 只处理 churn；`ApplyRun` 现对 `Out.bOwnTrailerOffer && !Out.bCompanyOrder` 自增（公司专线单由 `CompleteOrder` 自增，不重复计）。
5. **`SellTrailer` 悬空引用**：调用方传 `C.TrailerUnits[i].Uid`（数组元素引用）时，`RemoveAt` 后再比较 `CurrentTrailer == Uid` 读已释放内存 → current 不自动回挂。改为比较局部副本 `U.Uid`；卖当前挂车后按"第一辆未绑定挂车"自动回挂（box→tl_1）。
6. **`GcCompanyChecks` 18 货类遍历卡住（测试夹具）**：公司专线池 8 条若不含仍缺货类，`Take` 仍非空（全是已运类）→ 原"仅 Take 为空才重生成"分支不触发，40 轮空转。改为"当前批次没有仍缺货类的单 → 丢弃专线池 + `EnsureOrders` 重生成" → 18/18；同时循环内 `GcSimRun(T, Oid)` 改为传本地 `Oid` 副本，避免 `ApplyRun` 内 `CompleteOrder` 移除订单后引用悬空。
7. 其余为夹具修正：Lv2 车库本就 2 个司机位（zhou 1/2 → lin 2/2 无闲置车头 → tang 被拒 → 解雇解绑）；卖 reefer 后 current 回挂 tl_1 厢式（不是平板）；挂车门槛 Pick 取"仅平板"货类（mask=4，排除 box|flatbed 的通用类 mask=5）；司机测试先 `SetCurrentTrailer(flatbed)` 使 tl_1 空闲可被绑定。

### 10.2 旧脚本回归（M5 适配后，最终二进制）
| 运行 | 日志 | 结果 |
|---|---|---|
| `career` | `artifacts/ue/m5-old-career.log`（14:41） | **ALL PASS** |
| `explore` | `artifacts/ue/m5-old-explore.log`（14:44，修复后） | **ALL PASS**（旧断言 `RoadsFound==5` 改为 M5 口径 9 = 3 城 + 2 走廊 + 4 重庆支路；round-trip 改为与存档同数；`ExplorationPct(CQ)==100` 仍成立） |
| `market` | `artifacts/ue/m5-old-market.log`（14:42） | **ALL PASS** |
| `multistop` | `artifacts/ue/m5-old-multistop.log`（14:43） | **ALL PASS** |

最终构建 `m5-build-17.log` Succeeded（14:44；含 explore 断言修改）。之后无未决测试 FAIL。

### 10.3 遗留 / 注意
- `unreal/Saved/` 当前含测试脚本写入的槽 1/2 与 legacy v5 档；原始旧档备份在 `artifacts/ue/m5-ui-save-backup/`（`shanhai_career.json*`、`shanhai_career_legacy_v2/v3.json`；原 `Saved` 无 `shanhai_slots` 目录）。
- 旧 `explore` 脚本的 `RoadsFound` 断言已由 5 改 9（M5 新增 4 条重庆支路）；`GcExploreChecks` 中重庆目标 5 路/12 停靠、`cq_branches` 成就断言保留。
- 18 张 ui 截图由 `ui` 脚本重拍（14:12 起，strict one-action-per-step）；company/slots 截图 14:30 后为最终二进制；company 6 张为 14:30 运行（cargo18 测试仅影响 `Career` 内存，不影响 14:30 截图内容）。

