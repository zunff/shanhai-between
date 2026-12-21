// Copyright (c) 2026 Shanhai Between. All Rights Reserved.
// Career / meta-game state for the "shippable game" layer (M1): money, XP/level, company, trucks, garages,
// drivers, contracts, achievements, stats + JSON save/load (Saved/shanhai_career.json) with legacy migration.
#pragma once

#include "CoreMinimal.h"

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
};

struct FShanhaiCareer
{
	int32 Version = 2;
	FString CompanyName = TEXT("山海联运");
	int32 Brand = 0; // 0 = 山海橙, 1 = 雾青, 2 = 松绿
	int32 Weather = 0; // 0 = 默认(黄昏/午后), 1 = 正午, 2 = 阴雨, 3 = 夜晚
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

	// Load Saved/shanhai_career.json; if missing, migrate from the legacy fields (shanhaisave) passed in.
	FShanhaiCareer LoadOrMigrate(const FString& SavedDir, int32 LegacyMoney, int32 LegacyTruckRuns, int32 LegacyCanalRuns, float LegacyBestTruck, float LegacyBestCanal);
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
	};
	// Apply a finished run to the career (updates money, XP/level, records, achievements). Contract id selects base reward.
	FRunOutcome ApplyRun(FShanhaiCareer& Career, const FString& ContractId, bool bCanal, bool bHighway, int32 Hits, float Elapsed, float FuelLeft, float HullOrCondition);

	bool IsAchievementUnlocked(const FShanhaiCareer& Career, const FString& Id);
	// Re-evaluate non-run achievements (fleet / capital / level) after purchases; returns newly unlocked titles.
	TArray<FString> EvaluateMeta(FShanhaiCareer& Career);
	FString DebugSummary(const FShanhaiCareer& Career);
}
