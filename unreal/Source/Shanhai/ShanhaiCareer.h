// Copyright (c) 2026 Shanhai Between. All Rights Reserved.
// Career / meta-game state for the "shippable game" layer (M1): money, XP/level, company, trucks, garages,
// drivers, contracts, achievements, stats + JSON save/load (Saved/shanhai_career.json) with legacy migration.
#pragma once

#include "CoreMinimal.h"

// M3 cargo classes (docs/DESIGN_M3_CARGO.md). 展示标签走 ShanhaiCargo::TypeTag；数值全部由 Fragility / TempSensitivity / SafeSpeed 决定。
// M3.5 content expansion (docs/CONTENT_PLAN.md): the 4 original classes stay at 0..3 (old 8 contracts/saves untouched) and 8 new
// cargo classes are appended -> 12 classes total. CargoType is never written to shanhai_career.json (only contract ids are), so
// old saves keep loading unchanged.
enum class EShanhaiCargoType : uint8
{
	General = 0,          // 重货 / 不易损
	Fragile = 1,          // 易碎
	ColdChain = 2,        // 温控
	FragileColdChain = 3, // 温控 + 易碎（城市鲜配）
	// ---- M3.5: 8 new cargo classes (all used by the 16 new contracts) ----
	Ceramic = 4,          // 瓷陶器皿：极高易碎（最怕急刹/急转/磕碰），无温控
	HighValue = 5,        // 高值精密：易碎 + 轻度温控，基础运费高
	Pharma = 6,           // 医药试剂：恒温 + 易碎（最严温控线）
	FreshFlower = 7,      // 时令鲜花：时效货（限时）+ 轻度温控
	Furniture = 8,        // 实木家具：重货，极低易碎（几乎只怕硬撞）
	TeaLeaf = 9,          // 明前茶叶：易碎 + 轻度防潮温控
	Seafood = 10,         // 深冷冰鲜：强温控、强冷链
	Electronics = 11,      // 精密电子：易碎、怕震，无温控
	// ---- M5: 6 new cargo classes (18 total) — 「自有挂车」专线 & 公司承运单池 ----
	SteelCoil = 12,        // 钢材卷板：重货，仅平板挂车
	CementPrecast = 13,    // 水泥预制件：重货，仅平板挂车
	GlassCurtain = 14,     // 玻璃幕墙：易碎 + 重货，仅平板挂车
	ExpressParcel = 15,    // 快递包裹：时效件，厢式或平板
	HomeAppliance = 16,    // 大家电：易碎 + 重货，厢式或平板
	SeasonalFruit = 17     // 时令水果：温控时效，仅冷藏挂车
};

// M3.5: one row of the player-facing cargo-class catalog (the "12 货类" headline). `TypeTag` lives in ShanhaiCargo::TypeTag so the
// contract board / HUD / ladder all read the exact same short label; `Color` gives the board cargo chip its identity colour.
struct FShanhaiCargoClassDef
{
	EShanhaiCargoType Type = EShanhaiCargoType::General;
	FString Id;     // stable short id for logs / docs ("general", "ceramic", ...)
	FString Name;   // 货类名: 重货普运 / 瓷陶器皿 / ...
	FString Trait;  // 一句话特性: 高易碎 · 忌急刹 / 恒温 · 易碎 ...
	FLinearColor Color = FLinearColor(0.8f, 0.82f, 0.86f);
	int32 TrailerMask = 0; // M5: 允许挂车集合（bit0 厢式 / bit1 冷藏 / bit2 平板；0 = 通用货源，任意挂车）
};

// M4: one stop of a contract (1-3 per contract). Action = pickup / transfer / dropoff.
struct FContractStopDef
{
	FString PoiId;             // world POI id: cq_* / xa_* / cd_* / cor_*
	FString Name;              // display name
	FString Action;            // "pickup" | "transfer" | "dropoff"
	FString CargoTag;          // short cargo tag on this leg
	int32 RewardWeight = 1;    // 1..3 -> multi-stop bonus weight
};

struct FShanhaiContractDef
{
	FString Id;
	FString Title;      // 合同名
	FString Cargo;      // 货物
	FString Origin;
	FString Dest;
	bool bCanal = false;
	bool bHighway = false;
	bool bCoast = false; // M2.2 coastal road scene
	bool bCity = false;  // M2.3 urban district scene (山海城)
	float DistanceKm = 1.4f;
	int32 BaseReward = 1680;
	int32 CleanBonus = 420;
	int32 FuelCost = 120;
	int32 MinLevel = 1; // unlock by company level
	float TimeLimit = 0.f; // M3.2 timed contract: arrive within this many seconds for TimeBonus
	int32 TimeBonus = 0;
	FString Weather;    // 预留: Clear / Dusk / Rain / Night
	// ---- M3 cargo profile ----
	EShanhaiCargoType CargoType = EShanhaiCargoType::General; // 货类（展示 + 归类）
	FString CargoName;         // 短名：鲜货 / 急件 / 茶瓷 / 建材 / 海货 / 鲜配（HUD 条标签）
	float Fragility = 0.f;     // 易碎系数 0..1：急刹、急转、磕碰的易碎分量
	float TempSensitivity = 0.f; // 温控系数 0..1：持续超速、磕碰的温控分量
	float SafeSpeed = 0.f;     // 温控安全速度 m/s；0 = 不启用持续超速
	// ---- M4: city / corridor driven contract (v4) ----
	FString CityId;             // chongqing / xian / chengdu / corridor
	FString FromCity;           // corridor endpoints (== CityId for city contracts)
	FString ToCity;
	FString OriginPoi;          // first stop POI id
	FString DestPoi;            // last stop POI id
	TArray<FContractStopDef> Stops; // 1..3 stops; empty = legacy single-bay contract
	int32 WeightT = 12;         // cargo tonnage -> truck load gate
	bool bFeatured = false;     // hand-written signature contract
	bool bDynamic = false;      // market-generated (dyn_* / dynr_*)
	bool bDaily = false;        // daily challenge (daily_*)
	int32 DailyDay = 0;         // YYYYMMDD for daily offers
	float Urgency = 0.f;        // 0 standard / 1 urgent / 2 critical
	FString Shift = TEXT("dusk"); // morning / dusk / night
	bool bLongHaul = false;     // corridor long-haul (>15 km)
	int32 BonusReward = 0;      // featured / daily extra reward
	// ---- M5: trailer compatibility / own-trailer tab / company pool ----
	int32 TrailerMask = 0;      // 0 = 通用货源（任意/无挂车）；否则 bit0 厢式 / bit1 冷藏 / bit2 平板（需当前挂车匹配）
	bool bOwnTrailer = false;   // 市场第 4 tab「自有挂车」专线货源（报酬更高、时效更紧）
	bool bCompanyOrder = false; // 公司承运单池订单（co_*；玩家/司机都可接）
};

// =====================================================================================================================
//  M5: 联运公司 2.0 数据结构（车头 / 挂车 / 司机 / 公司承运单 / 账本 / 中途合同）
// =====================================================================================================================
inline constexpr int32 TrailerMaskBox = 1;      // 厢式
inline constexpr int32 TrailerMaskReefer = 2;   // 冷藏
inline constexpr int32 TrailerMaskFlatbed = 4;  // 平板
inline constexpr int32 TrailerMaskAll = 7;

enum class EShanhaiTrailerType : uint8
{
	Box = 0,     // 厢式：普货 / 快递 / 家电
	Reefer = 1,  // 冷藏：冷链 / 医药 / 鲜花 / 水果
	Flatbed = 2  // 平板：钢材 / 水泥预制件 / 玻璃幕墙 / 家具
};

struct FShanhaiTrailerDef
{
	FString TypeId;          // "box" / "reefer" / "flatbed"
	FString Name;            // 厢式挂车 / 冷藏挂车 / 平板挂车
	FString Desc;
	EShanhaiTrailerType Type = EShanhaiTrailerType::Box;
	int32 Price = 6000;
	float LoadBonusT = 2.f;  // 挂车附加载重（车头 LoadT + 本值 = 有效载重）
	int32 ResalePct = 60;    // 二手残值基准（% of Price）
};

struct FTractorUnit
{
	FString Uid;             // "tr_1"
	FString ModelId;         // sh_light / sh_mid / sh_eco / sh_heavy
	FString Plate;           // 车牌
	FString CityId;          // 归属城
	FString DriverId;        // 绑定司机（空 = 空闲/玩家）
	bool bPlayer = false;    // 玩家当前座驾
	int32 Condition = 100;   // 车况 0..100
	int32 BoughtPrice = 0;
	float OdometerKm = 0.f;
	int64 BoughtGameMin = 0;
	bool bUsed = false;      // 二手购入
};

struct FTrailerUnit
{
	FString Uid;             // "tl_1"
	FString TypeId;          // box / reefer / flatbed
	FString Plate;
	FString CityId;
	FString DriverId;        // 绑定司机（空 = 空闲/玩家）
	int32 Condition = 100;
	int32 BoughtPrice = 0;
	float OdometerKm = 0.f;
	int64 BoughtGameMin = 0;
	bool bLegacy = false;    // 旧 v4 档补发的旧厢式挂车
};

struct FDriverState
{
	FString Id;
	bool bHired = false;
	int32 Level = 1;
	float XP = 0.f;
	int32 Safety = 1;        // 安全 0..5：降货损/异常
	int32 Punctual = 1;      // 守时 0..5：缩在途时间
	int32 Business = 1;      // 商务 0..5：提运费议价
	FString Region = TEXT("chongqing"); // chongqing / xian / chengdu / corridor
	int32 CargoPref = -1;    // -1 不限 / EShanhaiCargoType 0..17
	bool bAcceptOrders = true; // 可用公司运单
	FString TractorUid;      // 绑定车头
	FString TrailerUid;      // 选配挂车（空 = 无挂车，仅通用货源）
	FString OrderId;         // 当前公司运单（空 = 待命）
	FString Origin, Dest, CargoName;
	int32 CargoType = -1;
	int64 DepartMin = 0;
	int64 ArriveMin = 0;
	float DistanceKm = 0.f;
	int32 Trips = 0;
	int32 NetProfit = 0, TotalFreight = 0, TotalWages = 0;
	float TotalKm = 0.f;
	int32 LastTripNet = 0, LastTripFreight = 0, LastTripWage = 0, LastTripLossPct = 0;
	int32 LastTripCargo = -1;
	int32 LastTripMin = 0;
	FString LastTripTitle;
};

struct FCompanyOrder
{
	FString Id;              // "co_<seq>"
	int32 Seq = 0;
	FString Region;          // chongqing / xian / chengdu / corridor
	int32 CargoType = 0;
	FString CargoName, Title;
	float WeightT = 8.f;
	float DistanceKm = 12.f;
	FString FromCity, ToCity;
	FString OriginPoi, DestPoi;
	TArray<FContractStopDef> Stops;
	int32 Freight = 0;
	int32 Urgency = 0;
	int32 MinLevel = 1;
	int32 TimeLimit = 0;
	int32 TimeBonus = 0;
	bool bOwnTrailer = false;
	int32 TrailerMask = 0;
	int64 CreatedMin = 0;
	int64 ExpireMin = 0;
	int32 Status = 0;        // 0 待接 / 1 司机在途 / 2 玩家已接 / 3 已完成
	FString DriverId;
};

struct FLedgerEntry
{
	int32 Seq = 0;
	int64 GameMin = 0;
	int32 DateKey = 0;
	FString Category;
	FString Title;
	int32 Amount = 0;        // 净额（正=收入，负=支出）
	int32 BalanceAfter = 0;
	int32 Income = 0;
	int32 Expense = 0;
	FString RefId;
};

struct FResumeState
{
	bool bActive = false;
	FString ContractId;
	FString CityId, FromCity, ToCity;
	int32 Mode = 0;          // EShanhaiMode as int (0 = Truck)
	int32 StopIndex = 0;
	float TruckS = 0.f;
	float PosX = 0.f, PosY = 0.f, PosZ = 0.f, Yaw = 0.f;
	float CargoIntegrity = 100.f, ElapsedSec = 0.f, FuelLeft = 1.f;
	int32 Hits = 0;
	int64 SavedGameMin = 0;
	bool bValid() const { return bActive && !ContractId.IsEmpty(); }
};

// M3.5: badge colour for a cargo class on the contract board (not persisted).

struct FShanhaiCareer
{
	int32 Version = 4; // M4: 4 = multi-city / exploration / business / daily / market (old v1/v2/v3 saves are archived, not migrated)
	FString CompanyName = TEXT("山海联运");
	int32 Brand = 0; // 0 = 山海橙, 1 = 雾青, 2 = 松绿
	int32 Weather = 0; // 0 = 默认(黄昏/午后), 1 = 正午, 2 = 阴雨, 3 = 夜晚
	// M3.3: first-run onboarding + persistent settings. Old saves lack these fields -> "not seen yet" / High / 70%.
	int32 Onboarding = 0; // 0 = 首次引导未看, 1 = 已看/已关闭 (JSON onboarding)
	int32 Quality = 0;    // 画质预设 0 = High(默认) / 1 = Medium / 2 = Low — index for Bench.ApplyPreset (JSON quality)
	int32 Volume = 70;    // 主音量 0..100 -> MasterVolume = Volume / 100 (JSON volume)
	int32 Money = 17156;
	float XP = 0.f;
	int32 Level = 1;
	FString ActiveContract = TEXT("mtn_cold");

	// fleet / properties
	TArray<FString> Trucks;
	TArray<FString> Garages;
	TArray<FString> Drivers;
	TArray<FString> UnlockedRoutes;
	int32 UpPower = 0;   // 动力升级 0..3: top speed & acceleration +8% per level
	int32 UpTank = 0;    // 油箱扩容 0..3: fuel burn -10% per level
	int32 UpComfort = 0; // 座舱舒适 0..3: clean bonus +8% per level

	// records
	int32 TruckRuns = 0;
	int32 HighwayRuns = 0;
	int32 CanalRuns = 0;
	int32 CleanRuns = 0;
	int32 CleanStreak = 0; // M3.2 consecutive clean arrivals (resets on any hit)
	int32 BestStreak = 0;  // best clean streak ever achieved
	int32 TotalHits = 0;
	float TotalKm = 0.f;
	float BestTruck = 0.f;
	float BestCanal = 0.f;
	TArray<FString> CompletedContracts; // contract ids, one entry per completion

	// ---- M3.5 stars / streak records (JSON: totalStars / bestStars / threeStarRuns / intactStreak / bestIntactStreak / contractStars) ----
	int32 TotalStars = 0;       // 累计星数（每趟 0..3 累加）
	int32 BestStars = 0;        // 单趟最高星数 0..3
	int32 ThreeStarRuns = 0;    // 三星达成次数
	int32 IntactStreak = 0;     // 连续「货物完好 ≥95%」趟数（货损/重损清零；成就 clean_chain 用）
	int32 BestIntactStreak = 0; // 历史最佳连洁完好纪录
	TArray<FString> ContractStars; // per-contract personal best: "contractId|0..3" (only contracts completed at least once)

	// ================= M4 v4: multi-city / exploration / business / daily / market =================
	// multi-city exploration events (written by ShanhaiCareer::NotifyVisit/NotifyLandmark/NotifyRoad/NotifyStop)
	TArray<FString> VisitedCities;   // chongqing / xian / chengdu
	TArray<FString> LandmarksFound;  // landmark slugs
	TArray<FString> RoadsFound;      // "cityId|roadId"
	TArray<FString> StopsFound;      // "cityId|poiId"
	TArray<FString> CityRuns;        // "cityId|runs|stars|bestStars" (3 cities + corridor)
	// business
	TArray<FString> OwnedTrucks;     // truck ids (sh_light / sh_mid / sh_heavy / sh_eco)
	FString CurrentTruck = TEXT("sh_light");
	TArray<FString> GaragesV4;       // "cityId|level" (owned garages only)
	TArray<FString> HiredDrivers;    // driver ids
	TArray<FString> DriverPosts;     // "driverId|postId" (post = cityId or corridor)
	int32 LoanBalance = 0;
	int32 LoanBorrowed = 0;
	int32 LoanRepaid = 0;
	int32 CreditScore = 600;         // 300..850
	int32 Reputation = 0;            // 0..1000
	int32 LongHaulRuns = 0;
	int32 NightTimedRuns = 0;        // v4: completed timed / night contracts (works for dynamic ids too)
	// daily challenge
	int32 DailyDay = 0;              // YYYYMMDD
	int32 DailySeed = 0;
	TArray<FString> DailyDone;       // "offerId|stars"
	int32 DailyStreak = 0;
	int32 DailyBestStreak = 0;
	int32 DailyLastCompleteDay = 0;
	int32 DailyAllDone = 0;
	int32 DailyDoneDays = 0;
	// dynamic market state
	int32 MarketSalt = 7621;
	int32 MarketDay = 0;
	int32 MarketLevel = 1;
	int32 MarketRefresh = 0;
	int32 MarketChurn = 0;
	TArray<FString> MarketRemoved;
	int64 MarketLastRefreshUtc = 0;

	// achievements: id -> unlocked
	TArray<FString> Achievements;

	// ================= M5 v5: game clock / company 2.0 / fleet / ledger / resume =================
	int64 GameMinutes = 420;         // 自 Day0 00:00 起的游戏分钟；新档 07:00 = 420；1 现实分钟 = 12 游戏分钟
	int32 GameStartDate = 20261222;  // Day0 的 YYYYMMDD（新档取创建当天）
	int32 WeatherSeed = 20261222;    // 每槽天气种子（weather-time 读取）
	int32 WeatherMode = -1;          // -1 自动 / 0 锁晴 / 1 锁雨 / 2 锁雾
	int64 PlayMillis = 0;            // 现实游玩毫秒（展示游戏时长）
	int32 ClockRemainder = 0;        // 时钟小数余量（千分之一游戏分钟）
	TArray<FTractorUnit> TractorUnits;   // 车头实例（4 款可多辆）
	FString CurrentTractor;              // 玩家当前车头 Uid
	TArray<FTrailerUnit> TrailerUnits;   // 挂车实例（box/reefer/flatbed）
	FString CurrentTrailer;              // 玩家当前挂车 Uid（空 = 不挂）
	TArray<FDriverState> DriverStates;   // 12 名司机的成长/任务/绑定状态（含未雇）
	TArray<FCompanyOrder> CompanyOrders; // 公司承运单池
	int32 OrderSeq = 0;
	int32 OrderDay = 0;
	int64 OrderRefreshMin = 0;
	TArray<FLedgerEntry> Ledger;         // 公司账本（最近 200 条）
	int32 LedgerSeq = 0;
	int32 DriverTripsTotal = 0;
	int32 DriverNetTotal = 0;
	int32 CompanyOrdersDone = 0;
	int32 OwnOrdersDone = 0;
	int32 TrailersBought = 0;
	int32 TractorsBought = 0;
	TArray<int32> CargoHauled;           // 18 货类累计承运次数（玩家 + 司机）
	int32 OwnChurn = 0;                  // 自有挂车 tab 局部补位计数
	TArray<FString> OwnRemoved;          // 自有挂车 tab 已完成 offer id
	FResumeState Resume;                 // 中途合同恢复快照
	int32 GuideMask = 0;                 // M5 公司起步 5 步引导：bit0 取旧挂车 / bit1 接首单 / bit2 交付 / bit3 服务区休整 / bit4 雇司机并派车
	bool bGuideDismissed = false;        // 旧档升级 / 全部完成 / 玩家关闭 -> 不再显示引导

	// stats snapshot used by the legacy UI fields
	int32 CompletedRuns() const { return TruckRuns + CanalRuns; }
	float XPForNextLevel() const { return 600.f * (float)Level; }
};

namespace ShanhaiCargo
{
	// 档位（按四舍五入后的整数百分比判定）
	inline constexpr int32 IntactMinPct = 90;
	inline constexpr int32 LightMinPct = 60;
	// 货损扣款：基础运费的比例（只扣不加，完好档为 0）
	inline constexpr float PenaltyLight = 0.10f;
	inline constexpr float PenaltyHeavy = 0.25f;
	// 单次事件伤害基数（再乘合同的 Fragility / TempSensitivity）
	inline constexpr float HitBase = 4.f, HitFragile = 16.f, HitCold = 10.f;
	inline constexpr float BrakeFragile = 6.f, TurnFragile = 5.f, CanalBrakeFragile = 4.f;
	inline constexpr float OverspeedDrainPerSec = 3.0f;
	// 判定阈值
	inline constexpr float BrakeInputMin = 0.85f;   // 只认接近踩死的刹车/手刹；自动脚本 ≤0.6
	inline constexpr float BrakeDecelMin = 7.5f;    // m/s²（卡车：真实制动减速度）
	inline constexpr float BrakeHoldSec = 0.30f;
	inline constexpr float TurnLatAccelMin = 6.0f;  // m/s²（卡车：|Speed × YawRate|）
	inline constexpr float TurnHoldSec = 0.25f;
	inline constexpr float CanalBrakeDecelMin = 2.2f;
	inline constexpr float CanalBrakeHoldSec = 0.40f;
	inline constexpr float EventCooldownSec = 2.0f; // 急刹/急转/急停共享冷却
	inline constexpr float WarnIntervalSec = 4.0f;  // 超速 toast 最小间隔
	// M3.5 三星评价：货物完好档位阈值（≥95% 才拿「完好」星；与 90% 不扣款档分开）
	inline constexpr int32 StarCargoMinPct = 95;

	inline int32 PctOf(float Integrity) { return FMath::Clamp(FMath::RoundToInt(Integrity), 0, 100); }
	inline int32 GradeOfPct(int32 Pct) { return Pct >= IntactMinPct ? 0 : (Pct >= LightMinPct ? 1 : 2); }
	inline const TCHAR* GradeName(int32 Grade) { return Grade <= 0 ? TEXT("完好") : (Grade == 1 ? TEXT("轻损") : TEXT("重损")); }
	inline const TCHAR* TypeTag(EShanhaiCargoType Type)
	{
		switch (Type)
		{
		case EShanhaiCargoType::Fragile: return TEXT("易碎");
		case EShanhaiCargoType::ColdChain: return TEXT("温控");
		case EShanhaiCargoType::FragileColdChain: return TEXT("温控·易碎");
		case EShanhaiCargoType::Ceramic: return TEXT("瓷陶");
		case EShanhaiCargoType::HighValue: return TEXT("高值");
		case EShanhaiCargoType::Pharma: return TEXT("医药");
		case EShanhaiCargoType::FreshFlower: return TEXT("鲜花");
		case EShanhaiCargoType::Furniture: return TEXT("家具");
		case EShanhaiCargoType::TeaLeaf: return TEXT("茶叶");
		case EShanhaiCargoType::Seafood: return TEXT("冰鲜");
		case EShanhaiCargoType::Electronics: return TEXT("电子");
		case EShanhaiCargoType::SteelCoil: return TEXT("钢材");
		case EShanhaiCargoType::CementPrecast: return TEXT("水泥件");
		case EShanhaiCargoType::GlassCurtain: return TEXT("幕墙");
		case EShanhaiCargoType::ExpressParcel: return TEXT("快递");
		case EShanhaiCargoType::HomeAppliance: return TEXT("家电");
		case EShanhaiCargoType::SeasonalFruit: return TEXT("水果");
		default: return TEXT("重货");
		}
	}
	// M3.5: per-class identity colour for the contract-board cargo chip / ledger.
	inline FLinearColor TypeColor(EShanhaiCargoType Type)
	{
		switch (Type)
		{
		case EShanhaiCargoType::Fragile: return FLinearColor(0.98f, 0.66f, 0.30f);
		case EShanhaiCargoType::ColdChain: return FLinearColor(0.30f, 0.82f, 0.86f);
		case EShanhaiCargoType::FragileColdChain: return FLinearColor(0.96f, 0.52f, 0.68f);
		case EShanhaiCargoType::Ceramic: return FLinearColor(0.90f, 0.88f, 0.78f);
		case EShanhaiCargoType::HighValue: return FLinearColor(0.98f, 0.82f, 0.36f);
		case EShanhaiCargoType::Pharma: return FLinearColor(0.46f, 0.90f, 0.72f);
		case EShanhaiCargoType::FreshFlower: return FLinearColor(0.98f, 0.56f, 0.72f);
		case EShanhaiCargoType::Furniture: return FLinearColor(0.80f, 0.60f, 0.42f);
		case EShanhaiCargoType::TeaLeaf: return FLinearColor(0.60f, 0.84f, 0.46f);
		case EShanhaiCargoType::Seafood: return FLinearColor(0.38f, 0.68f, 0.96f);
		case EShanhaiCargoType::Electronics: return FLinearColor(0.72f, 0.62f, 0.98f);
		case EShanhaiCargoType::SteelCoil: return FLinearColor(0.56f, 0.62f, 0.70f);
		case EShanhaiCargoType::CementPrecast: return FLinearColor(0.74f, 0.72f, 0.66f);
		case EShanhaiCargoType::GlassCurtain: return FLinearColor(0.52f, 0.78f, 0.92f);
		case EShanhaiCargoType::ExpressParcel: return FLinearColor(0.96f, 0.74f, 0.36f);
		case EShanhaiCargoType::HomeAppliance: return FLinearColor(0.62f, 0.82f, 0.66f);
		case EShanhaiCargoType::SeasonalFruit: return FLinearColor(0.98f, 0.48f, 0.40f);
		default: return FLinearColor(0.70f, 0.76f, 0.84f);
		}
	}
	inline float PenaltyRate(int32 Grade) { return Grade == 1 ? PenaltyLight : (Grade == 2 ? PenaltyHeavy : 0.f); }
	inline float HitDamage(const FShanhaiContractDef& D) { return HitBase + HitFragile * D.Fragility + HitCold * D.TempSensitivity; }
	inline float BrakeDamage(const FShanhaiContractDef& D) { return BrakeFragile * D.Fragility; }
	inline float TurnDamage(const FShanhaiContractDef& D) { return TurnFragile * D.Fragility; }
	inline float CanalBrakeDamage(const FShanhaiContractDef& D) { return CanalBrakeFragile * D.Fragility; }
	inline float OverspeedDamagePerSec(const FShanhaiContractDef& D) { return OverspeedDrainPerSec * D.TempSensitivity; }
}

namespace ShanhaiCareer
{
	// M3.5: company level cap (was 7; level 8..10 unlock the new high-tier contracts) and the 3-star scale.
	inline constexpr int32 MaxLevel = 10;
	inline constexpr int32 MaxStarsPerRun = 3;
	// Legacy route groups used by the old 23-contract data / all_routes achievement: 0 山路, 1 高速, 2 海岸, 3 城市.
	// M4: the canal route group was removed (truck-only game).
	inline constexpr int32 RouteMountain = 0, RouteHighway = 1, RouteCoast = 2, RouteCity = 3;
	inline constexpr int32 NumRouteGroups = 4;

	// Legacy 23-contract catalog (M3.5 minus the removed canal_tea; for old scripts / data regression only).
	const TArray<FShanhaiContractDef>& Contracts();
	const FShanhaiContractDef* FindContract(const FString& Id);
	// M3.5: 12-class cargo catalog (order = EShanhaiCargoType 0..11).
	const TArray<FShanhaiCargoClassDef>& CargoClasses();
	const FShanhaiCargoClassDef* FindCargoClass(EShanhaiCargoType Type);
	int32 RouteGroupOf(const FShanhaiContractDef& D);
	const TCHAR* RouteLineName(int32 Group); // 山路专线 / 山海高速 / 山海海岸 / 山海城配
	const TCHAR* RouteShortName(int32 Group); // 山路 / 高速 / 海岸 / 城市
	// "★★☆" for 0..3 stars.
	FString StarString(int32 Stars);
	// Per-contract personal best (0 when never completed / no record).
	int32 BestStarsFor(const FShanhaiCareer& C, const FString& ContractId);
	// M3.5 achievement helpers: how many completed runs were timed or night-shift contracts, and which road route groups
	// have been completed at least once (bitmask: 1<<RouteGroup).
	int32 CountNightOrTimedRuns(const FShanhaiCareer& C);
	int32 CompletedRouteMask(const FShanhaiCareer& C);

	// Achievement catalog: pairs of (id, title).
	const TArray<TPair<FString, FString>>& Achievements();

	FShanhaiCareer Defaults();
	const TCHAR* BrandName(int32 Brand);
	const TCHAR* WeatherName(int32 Weather);
	const TCHAR* WeatherDesc(int32 Weather);

	// M5.2 release hardening: outcome of LoadOrMigrate so the game can tell the player when a save was recovered.
	struct FLoadReport
	{
		bool bRecoveredFromBackup = false; // main save was corrupt/missing -> restored from shanhai_career.json.bak
		bool bPreservedCorrupt = false;    // corrupt main was copied to shanhai_career.json.corrupt (original bytes kept)
		bool bHadCorruptData = false;      // a corrupt main or an unusable .bak was encountered
		bool bMigratedLegacy = false;      // no usable career JSON -> created from defaults + legacy shanhai_save.txt
		FString Note;                      // short reason for logs (never shown raw to players)
	};

	// Load Saved/shanhai_career.json; if missing, migrate from the legacy fields (shanhaisave) passed in.
	// M5.2: atomic-save recovery order = main -> .bak -> defaults/legacy. A corrupt main is preserved as .corrupt first.
	FShanhaiCareer LoadOrMigrate(const FString& SavedDir, int32 LegacyMoney, int32 LegacyTruckRuns, int32 LegacyCanalRuns, float LegacyBestTruck, float LegacyBestCanal, FLoadReport* OutReport = nullptr);
	// M5.2: atomic save (same-folder .tmp + replace), rotating a valid previous main into shanhai_career.json.bak first.
	// Returns false (without clobbering the previous save) on serialization / write / replace failure so callers can toast.
	bool Save(const FString& SavedDir, const FShanhaiCareer& Career);

	// M5: JSON codec shared by Save/Load and ShanhaiSaveSlots. ParseJson accepts v4 (upgrades in memory to v5) and v5.
	// VersionOfRaw returns the raw "version" field (0 = not JSON / missing).
	bool ParseJson(const FString& Raw, FShanhaiCareer& Out, FString* OutWhy = nullptr);
	FString ToJson(const FShanhaiCareer& C);
	int32 VersionOfRaw(const FString& Raw);

	// Result of finishing a run: reward breakdown + newly unlocked achievements (for UI/toast/log).
	struct FRunOutcome
	{
		int32 Reward = 0;
		int32 BaseReward = 0;
		int32 CleanBonus = 0;
		int32 GarageBonus = 0; // +8% when the second garage (云岭山麓车场) is owned
		int32 WeatherBonus = 0; // +10% base reward when dispatched in rain / night (risk premium)
		int32 TimeBonus = 0;    // early-delivery bonus for timed contracts
		bool bTimeMet = false;
		int32 EcoBonus = 0;      // M3.2 smooth-driving bonus: finish a truck run with >= 78% fuel left
		int32 StreakBonus = 0;   // M3.2 clean-streak bonus: +40 per consecutive clean run (max 5)
		int32 CleanStreak = 0;
		float XPBefore = 0.f;
		float XPAfter = 0.f;
		int32 LevelBefore = 1;
		int32 LevelAfter = 1;
		TArray<FString> NewAchievements; // titles
		int32 DriverIncome = 0;          // passive income from hired drivers this settlement
		// ---- M3 cargo settlement（全部默认 0；ApplyRun 必定填）----
		int32 CargoPct = 0;      // 结算时货物完好度整数百分比 0..100
		int32 CargoGrade = 0;    // 0 完好 / 1 轻损 / 2 重损
		int32 CargoPenalty = 0;  // 货损扣款（只扣不加）
		// ---- M3.5 three-star rating (additive only; Reward formula above is untouched) ----
		int32 Stars = 0;             // 本程 0..3 星
		bool bStarCargo = false;     // ★ 完好：货物 ≥95%
		bool bStarTime = false;      // ★ 时效：限时单按时 / 非限时单平稳节能
		bool bStarClean = false;     // ★ 洁净：0 剐蹭（Hits == 0）
		int32 TotalStarsBefore = 0;
		int32 TotalStarsAfter = 0;
		// ---- M4 v4 settlement additions (all default 0; legacy single-stop contracts keep their exact old amounts) ----
		FString CityId;              // chongqing / xian / chengdu / corridor
		int32 StopsTotal = 0;        // stops completed (Stops.Num(); 0 for legacy single-bay)
		int32 StopBonus = 0;         // multi-stop bonus (Stops >= 2): round(Base * 0.03 * sum(RewardWeight))
		int32 SpecialBonus = 0;      // featured / daily extra reward
		int32 DailyBonus = 0;        // the daily extra part inside SpecialBonus (display only)
		int32 DailyClearBonus = 0;   // all-3-daily clear bonus
		int32 LongHaulBonus = 0;     // corridor long-haul bonus (10% base)
		int32 LoanInterest = 0;      // interest accrued into LoanBalance this settlement (not deducted from cash)
		int32 ReputationBefore = 0, ReputationAfter = 0;
		int32 CreditScoreBefore = 0, CreditScoreAfter = 0;
		bool bDaily = false;
		bool bDailyAllDone = false;
		int32 DailyStreak = 0;
		int32 DailyDoneCount = 0;
		int32 DailyDoneTotal = 3;
		int32 CityRunsBefore = 0, CityRunsAfter = 0;
		int32 RankBefore = 0;        // legacy rank placeholder (unused)
		// ---- M5: own-trailer / company order settlement flags ----
		int32 CargoType = -1;            // EShanhaiCargoType
		bool bOwnTrailerOffer = false;   // 自有挂车专线单
		bool bCompanyOrder = false;      // 公司承运单池订单
		int32 OwnOrdersDoneAfter = 0;
		int32 CompanyOrdersDoneAfter = 0;
	};
	// Apply a finished run to the career (updates money, XP/level, records, achievements). Contract id selects base reward.
	FRunOutcome ApplyRun(FShanhaiCareer& Career, const FString& ContractId, bool bCanal, bool bHighway, int32 Hits, float Elapsed, float FuelLeft, float HullOrCondition, float CargoIntegrity = 100.f);

	bool IsAchievementUnlocked(const FShanhaiCareer& Career, const FString& Id);
	// Re-evaluate every stat-driven achievement (old 12 + new 12: fleet / capital / level / cities / landmarks / explore /
	// daily / fleet / drivers / reputation) after purchases, notifications or a run; returns newly unlocked titles.
	TArray<FString> EvaluateMeta(FShanhaiCareer& Career);
	FString DebugSummary(const FShanhaiCareer& Career);

	// ================= M4: trucks / garages / drivers / loans / credit / reputation =================
	struct FShanhaiTruckDef
	{
		FString Id, Name, Desc;
		int32 Price = 0, MinLevel = 1, Tier = 0;
		float LoadT = 12.f, FuelFactor = 1.f, SpeedFactor = 1.f;
	};
	struct FShanhaiGarageDef
	{
		FString CityId, Name, Desc;
		int32 BuyPrice = 0;
		int32 UpgradeCost[2] = { 12000, 20000 };
	};
	struct FShanhaiDriverDef
	{
		FString Id, Name, Desc;
		int32 Skill = 1, HireCost = 6000; // legacy: Skill 用于旧被动收入/展示
		int32 SkillSafety = 1, SkillPunctual = 1, SkillBusiness = 1; // M5: 三技能初始 0..5
		int32 WageBase = 100, WagePerKm = 10; // M5: 每趟工资 = (WageBase + km*WagePerKm) * (1 + 0.05*(Level-1))
		FString HomeRegion = TEXT("chongqing"); // 默认区域
	};
	struct FBusinessResult
	{
		bool bOk = false;
		int32 Cost = 0;
		FString Msg;
		TArray<FString> NewAchievements;
	};
	const TArray<FShanhaiTruckDef>& TruckCatalog();
	const FShanhaiTruckDef* FindTruck(const FString& Id);
	const FShanhaiTruckDef& CurrentTruck(const FShanhaiCareer& C);
	const TArray<FShanhaiGarageDef>& GarageCatalog();
	const FShanhaiGarageDef* FindGarage(const FString& CityId);
	const TArray<FShanhaiDriverDef>& DriverCatalog();
	const FShanhaiDriverDef* FindDriver(const FString& Id);
	int32 GarageLevel(const FShanhaiCareer& C, const FString& CityId);
	int32 OwnedGarageCount(const FShanhaiCareer& C);
	FString DriverPost(const FShanhaiCareer& C, const FString& DriverId);
	int32 DriverIncomeFor(const FShanhaiCareer& C, const FString& DriverId);
	int32 DriverIncome(const FShanhaiCareer& C);
	int32 CityRunCount(const FShanhaiCareer& C, const FString& CityId);
	int32 CityStarCount(const FShanhaiCareer& C, const FString& CityId);
	int32 CityBestStars(const FShanhaiCareer& C, const FString& CityId);
	int32 CreditLimit(const FShanhaiCareer& C);
	int32 AvailableCredit(const FShanhaiCareer& C);
	float LoanRate(const FShanhaiCareer& C);
	const TCHAR* CreditTierName(int32 Score);
	const TCHAR* LevelTitle(int32 Level);
	const TCHAR* ReputationTierName(int32 Reputation);
	float TruckSpeedFactor(const FShanhaiCareer& C);
	float EcoFuelThreshold(const FShanhaiCareer& C);
	float EffectiveTimeLimit(const FShanhaiCareer& C, const FShanhaiContractDef& D);
	bool CanTakeContract(const FShanhaiCareer& C, const FShanhaiContractDef& D, FString* OutWhy = nullptr);
	FBusinessResult BuyTruck(FShanhaiCareer& C, const FString& TruckId);
	FBusinessResult SelectTruck(FShanhaiCareer& C, const FString& TruckId);
	FBusinessResult BuyOrUpgradeGarage(FShanhaiCareer& C, const FString& CityId);
	FBusinessResult HireDriver(FShanhaiCareer& C, const FString& DriverId, const FString& Region = FString());
	FBusinessResult AssignDriver(FShanhaiCareer& C, const FString& DriverId, const FString& PostId);
	FBusinessResult Borrow(FShanhaiCareer& C, int32 Amount);
	FBusinessResult Repay(FShanhaiCareer& C, int32 Amount);

	// ================= M4: exploration / city events (world-core calls these; idempotent; true = new discovery) =================
	bool NotifyVisit(FShanhaiCareer& C, const FString& CityId, TArray<FString>* OutNewAch = nullptr);
	bool NotifyLandmark(FShanhaiCareer& C, const FString& Slug, TArray<FString>* OutNewAch = nullptr);
	bool NotifyRoad(FShanhaiCareer& C, const FString& CityId, const FString& RoadId, TArray<FString>* OutNewAch = nullptr);
	bool NotifyStop(FShanhaiCareer& C, const FString& CityId, const FString& PoiId, TArray<FString>* OutNewAch = nullptr);
	// city run record helper (ApplyRun): "corridor" allowed; updates runs / stars / best
	void AddCityRun(FShanhaiCareer& C, const FString& CityId, int32 Stars);
	// achievement grouping / progress for the achievement page (5 groups: 启程 / 驾驶 / 探索 / 每日 / 经营)
	const TCHAR* AchievementGroup(const FString& Id);
	FString AchievementProgress(const FShanhaiCareer& C, const FString& Id);
	// legacy 24 M3.5 contracts are kept for old scripts / data regression only (never shown in the M4 market / UI)
	const TArray<FShanhaiContractDef>& LegacyContracts();
	// deterministic 32-bit seed mixer (market / daily seeds; cross-platform reproducible)
	inline uint32 MixSeed(uint32 A, uint32 B)
	{
		uint32 H = A * 0x9E3779B1u ^ (B + 0x7F4A7C15u) * 0x85EBCA6Bu;
		H ^= H >> 15; H *= 0x2C1B3C6Du; H ^= H >> 12;
		return H;
	}
}
