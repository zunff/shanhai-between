// Copyright (c) 2026 Shanhai Between. All Rights Reserved.
// Career / meta-game state for the "shippable game" layer (M1): money, XP/level, company, trucks, garages,
// drivers, contracts, achievements, stats + JSON save/load (Saved/shanhai_career.json) with legacy migration.
#pragma once

#include "CoreMinimal.h"

// M3 cargo classes (docs/DESIGN_M3_CARGO.md). 展示标签走 ShanhaiCargo::TypeTag；数值全部由 Fragility / TempSensitivity / SafeSpeed 决定。
enum class EShanhaiCargoType : uint8
{
	General = 0,          // 重货 / 不易损
	Fragile = 1,          // 易碎
	ColdChain = 2,        // 温控
	FragileColdChain = 3  // 温控 + 易碎（城市鲜配）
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
};

struct FShanhaiCareer
{
	int32 Version = 2;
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

	// achievements: id -> unlocked
	TArray<FString> Achievements;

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
		default: return TEXT("重货");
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
	// Built-in contract catalog (M1: 4 contracts across mountain / expressway / canal).
	const TArray<FShanhaiContractDef>& Contracts();
	const FShanhaiContractDef* FindContract(const FString& Id);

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
	};
	// Apply a finished run to the career (updates money, XP/level, records, achievements). Contract id selects base reward.
	FRunOutcome ApplyRun(FShanhaiCareer& Career, const FString& ContractId, bool bCanal, bool bHighway, int32 Hits, float Elapsed, float FuelLeft, float HullOrCondition, float CargoIntegrity = 100.f);

	bool IsAchievementUnlocked(const FShanhaiCareer& Career, const FString& Id);
	// Re-evaluate non-run achievements (fleet / capital / level) after purchases; returns newly unlocked titles.
	TArray<FString> EvaluateMeta(FShanhaiCareer& Career);
	FString DebugSummary(const FShanhaiCareer& Career);
}
