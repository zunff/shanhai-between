// Copyright (c) 2026 Shanhai Between. All Rights Reserved.
// M4 dynamic freight market + daily challenge + hand-written featured contracts (docs/GAMEPLAY_M4_DESIGN.md §1.4/§2).
// Everything here is a pure function of (career.v4 market state, date, refresh counter, salt) -> fully reproducible.
#pragma once

#include "CoreMinimal.h"
#include "ShanhaiCareer.h"

// Market filter: city tab + cargo class + sort (used by the market page & the `market` script).
struct FMarketFilter
{
	FString City = TEXT("all"); // all / chongqing / xian / chengdu / corridor
	int32 CargoType = -1;       // -1 = all, else EShanhaiCargoType 0..11
	int32 Sort = 0;             // 0 default (urgent->level->price desc), 1 price desc, 2 distance asc, 3 level asc
	int32 MaxLevelOnly = 0;     // 1 = only offers the player can currently take (level + truck load)
};

struct FMarketOffer
{
	FShanhaiContractDef Def;
	int32 Slot = 0;            // 0..15 base slot; 16+ = churn replacement index
	int32 Urgency = 0;         // 0 / 1 / 2
	bool bReplacement = false;
	int32 Refresh = 0;         // MarketRefresh snapshot
	int32 Churn = 0;           // churn index for replacement offers (1-based)
	// M5: market tabs
	bool bOwnTrailer = false;  // 第 4 tab「自有挂车」专线货源
	bool bCompanyOrder = false; // 公司承运单池（co_*；玩家可接）
};

namespace ShanhaiMarket
{
	// ---------- date helpers (local time; a test override keeps scripts deterministic) ----------
	int32 TodayKey();                       // YYYYMMDD local
	void SetDateOverride(int32 YYYYMMDD);   // 0 = clear override
	int32 DateOverride();
	int32 YesterdayOf(int32 DayKey);
	FString DayLabel(int32 DayKey);         // "12月22日"
	int32 SecondsToMidnight();
	int32 SecondsToMidnight(const FShanhaiCareer& C); // M5: game-clock seconds to next game day
	int32 SecondsToMarketRefresh(const FShanhaiCareer& C);
	int32 MarketIntervalSec();              // 600（M5: 游戏秒 = 10 游戏分钟）
	int32 GarageRefreshMinSec();            // 120（M5: 游戏秒 = 2 游戏分钟）
	int32 GameTodayKey(const FShanhaiCareer& C); // M5: YYYYMMDD from game clock (honours SetDateOverride)
	int64 GameNowSeconds(const FShanhaiCareer& C); // M5: game-clock "now" in seconds (legacy real UTC when override set)

	// ---------- catalogs ----------
	const TArray<FShanhaiContractDef>& FeaturedContracts(); // 15 hand-written city / corridor signature contracts
	const FShanhaiContractDef* FindFeatured(const FString& Id);

	// ---------- generation ----------
	TArray<FMarketOffer> GenerateBaseOffers(const FShanhaiCareer& C, int32 DateKey, int32 Refresh, int32 LevelSnapshot);
	TArray<FMarketOffer> MarketOffers(const FShanhaiCareer& C);  // base minus removed + churn replacements (16 rows)
	TArray<FMarketOffer> DailyOffers(const FShanhaiCareer& C, int32 DateKey); // 3 date-seeded fixed offers
	// M5: 第 4 tab「自有挂车」专线（8 条；仅玩家已拥有匹配挂车的货类；报酬 ×1.35、时限 ×0.8；独立 churn）
	TArray<FMarketOffer> OwnTrailerOffers(const FShanhaiCareer& C);
	// M5: 公司承运单池（co_*，Status==0 且未过期；玩家可接；司机在途/已接的不出现）
	TArray<FMarketOffer> CompanyPoolOffers(const FShanhaiCareer& C);
	bool IsOwnTrailerOfferId(const FString& Id);
	bool IsCompanyOrderId(const FString& Id);
	// M5: POI helpers for company orders (city POI ids in route order / display name)
	const TArray<FString>& CityPoiIds(const FString& CityId);
	FString PoiDisplayName(const FString& PoiId);
	// M5: cargo profile lookup for all 18 classes (fragility / temp sensitivity / safe speed)
	bool CargoProfileOf(EShanhaiCargoType Type, float& OutFrag, float& OutTemp, float& OutSafe);
	const FShanhaiContractDef* DailyDef(int32 DateKey, int32 Index, FShanhaiContractDef& Out);
	TArray<FMarketOffer> FilterOffers(const TArray<FMarketOffer>& Offers, const FMarketFilter& F, const FShanhaiCareer& C);
	bool ResolveContract(const FShanhaiCareer& C, const FString& Id, FShanhaiContractDef& Out); // featured -> market -> daily -> legacy

	// ---------- refresh state machine ----------
	void EnsureFresh(FShanhaiCareer& C, int64 NowUtc = 0); // new day -> daily reset + full refresh; >=10min -> full refresh
	void FullRefresh(FShanhaiCareer& C, int64 NowUtc = 0); // MarketRefresh++, removed/churn cleared, level snapshot updated
	bool OnEnterGarage(FShanhaiCareer& C, int64 NowUtc = 0); // >=120 s since last full refresh -> FullRefresh (true if refreshed)
	bool OnOfferCompleted(FShanhaiCareer& C, const FString& OfferId); // dynamic offer done -> remove + churn++ (only that slot changes)
	bool IsDynamicOfferId(const FString& Id);
	bool IsDailyOfferId(const FString& Id);
	int32 DailyDateOf(const FString& Id);

	// ---------- daily challenge progress (called from ShanhaiCareer::ApplyRun) ----------
	struct FDailyDoneResult
	{
		bool bWasNew = false;      // first time this offer was completed today
		bool bAllDoneNow = false;  // this completion cleared all 3 daily offers today
		int32 ClearBonus = 0;      // all-3 bonus (paid in this settlement)
		int32 Streak = 0;          // current streak after this completion
		int32 DoneCount = 0;
	};
	FDailyDoneResult CompleteDaily(FShanhaiCareer& C, const FString& OfferId, int32 Stars);
	int32 DailyDoneCount(const FShanhaiCareer& C);
	bool IsDailyDone(const FShanhaiCareer& C, const FString& OfferId);
	int32 DailyClearBonusForStreak(int32 Streak); // 1200 + 300 * min(streak, 5)
	int32 DailyClearBonusPreview(const FShanhaiCareer& C);

	// ---------- seed helpers exposed for scripts ----------
	inline uint32 MixSeed(uint32 A, uint32 B) { return ShanhaiCareer::MixSeed(A, B); }
	uint32 BaseSeedOf(const FShanhaiCareer& C, int32 DateKey, int32 Refresh);
	uint32 OfferSeedOf(const FShanhaiCareer& C, int32 DateKey, int32 Refresh, int32 Slot);
}
