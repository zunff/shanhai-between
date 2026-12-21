// Copyright (c) 2026 Shanhai Between. All Rights Reserved.
// M4 gameplay-core: market / explore / garage-ops pages input, multi-stop E loading, and the gameplay auto scripts
// (`market` / `explore` / `career` / `multistop`). Logs: [GC][<script>] PASS/FAIL ... DONE fails=N + RESULT: ALL PASS.
#include "ShanhaiGameMode.h"
#include "ShanhaiMarket.h"
#include "ShanhaiExplore.h"
#include "ShanhaiGameplayUI.h"
#include "ShanhaiUI.h"
#include "Misc/Paths.h"
#include "Misc/FileHelper.h"
#include "Misc/DateTime.h"
#include "HAL/PlatformMisc.h"
#include "Kismet/GameplayStatics.h"

namespace
{
	int32 GcFails = 0;
	FString GcScript;
	const FLinearColor GcAmber(1.f, 0.62f, 0.25f);
	const FLinearColor GcTeal(0.37f, 0.87f, 0.76f);

	void GcBegin(const TCHAR* Script)
	{
		GcScript = Script; GcFails = 0;
		UE_LOG(LogTemp, Display, TEXT("[GC][%s] BEGIN"), Script);
	}
	void GcCheck(bool bCond, const TCHAR* Name, const FString& Detail = FString())
	{
		if (!bCond) GcFails++;
		UE_LOG(LogTemp, Display, TEXT("[GC][%s] %s %s%s"), *GcScript, bCond ? TEXT("PASS") : TEXT("FAIL"), Name, Detail.IsEmpty() ? TEXT("") : *FString::Printf(TEXT(" | %s"), *Detail));
	}
	void GcNote(const FString& Line) { UE_LOG(LogTemp, Display, TEXT("[GC][%s] %s"), *GcScript, *Line); }
	void GcEnd()
	{
		UE_LOG(LogTemp, Display, TEXT("[GC][%s] DONE fails=%d"), *GcScript, GcFails);
		UE_LOG(LogTemp, Display, TEXT("[GC][%s] RESULT: %s"), *GcScript, GcFails == 0 ? TEXT("ALL PASS") : TEXT("HAS FAILURES"));
	}

	// Simulated clean settlement through the real ApplyRun path (used by data scripts; no vehicle is driven).
	ShanhaiCareer::FRunOutcome GcSimRun(FShanhaiCareer& C, const FString& Id, float Cargo = 100.f, int32 Hits = 0, float Elapsed = 40.f)
	{
		return ShanhaiCareer::ApplyRun(C, Id, false, false, Hits, Elapsed, 0.95f, 1.f, Cargo);
	}

	FString GcDedupeKey(const FShanhaiContractDef& D)
	{
		return FString::Printf(TEXT("%s|%d|%s|%s|%d"), *D.CityId, (int32)D.CargoType, *D.OriginPoi, *D.DestPoi, D.Stops.Num());
	}
	bool GcSameIds(const TArray<FMarketOffer>& A, const TArray<FMarketOffer>& B)
	{
		if (A.Num() != B.Num()) return false;
		for (int32 i = 0; i < A.Num(); ++i) { if (A[i].Def.Id != B[i].Def.Id || A[i].Def.BaseReward != B[i].Def.BaseReward) return false; }
		return true;
	}
	int32 GcDiffCount(const TArray<FMarketOffer>& A, const TArray<FMarketOffer>& B)
	{
		TSet<FString> S; for (const FMarketOffer& O : A) S.Add(O.Def.Id);
		int32 Diff = 0; for (const FMarketOffer& O : B) { if (!S.Contains(O.Def.Id)) Diff++; }
		return Diff;
	}

	// =====================================================================================================================
	//  market: deterministic generator / daily seed / filters / refresh rules
	// =====================================================================================================================
	void GcMarketChecks()
	{
		FShanhaiCareer C = ShanhaiCareer::Defaults();
		ShanhaiMarket::SetDateOverride(20261222);
		ShanhaiMarket::EnsureFresh(C, 1766332800);
		GcCheck(C.MarketDay == 20261222 && C.MarketRefresh == 1 && C.MarketChurn == 0, TEXT("fresh v4: MarketDay=20261222 Refresh=1 Churn=0"), FString::Printf(TEXT("day=%d refresh=%d churn=%d"), C.MarketDay, C.MarketRefresh, C.MarketChurn));
		GcCheck(C.Level == 1 && C.Money == 17156 && C.OwnedTrucks.Num() == 1 && C.CurrentTruck == TEXT("sh_light") && C.GaragesV4.Num() == 1 && C.CreditScore == 600,
			TEXT("fresh v4 defaults"), FString::Printf(TEXT("lv=%d money=%d trucks=%d truck=%s garages=%d credit=%d"), C.Level, C.Money, C.OwnedTrucks.Num(), *C.CurrentTruck, C.GaragesV4.Num(), C.CreditScore));

		const TArray<FMarketOffer> A = ShanhaiMarket::MarketOffers(C);
		GcCheck(A.Num() == 16, TEXT("market: 16 offers"), FString::Printf(TEXT("got %d"), A.Num()));
		TSet<FString> Ids, Keys; int32 CityCnt[4] = { 0, 0, 0, 0 }; int32 StopCnt[4] = { 0, 0, 0, 0 }; int32 Accept = 0; bool bBounds = true, bDynamic = true; int32 MaxLv = 0;
		for (const FMarketOffer& O : A)
		{
			const FShanhaiContractDef& D = O.Def;
			Ids.Add(D.Id); Keys.Add(GcDedupeKey(D));
			const int32 Ci = D.CityId == TEXT("chongqing") ? 0 : (D.CityId == TEXT("xian") ? 1 : (D.CityId == TEXT("chengdu") ? 2 : 3));
			CityCnt[Ci]++;
			StopCnt[FMath::Clamp(D.Stops.Num(), 0, 3)]++;
			if (ShanhaiCareer::CanTakeContract(C, D, nullptr)) Accept++;
			MaxLv = FMath::Max(MaxLv, D.MinLevel);
			if (D.BaseReward < 1000 || D.BaseReward > 5000 || D.CleanBonus <= 0 || D.DistanceKm < 3.f || D.DistanceKm > 12.f || D.WeightT <= 0.f || D.MinLevel < 1 || D.MinLevel > 10) bBounds = false;
			if (!D.bDynamic || D.bDaily || D.bFeatured || D.Title.IsEmpty() || D.Stops.Num() < 1 || D.Stops.Num() > 3) bDynamic = false;
			if (D.OriginPoi != D.Stops[0].PoiId || D.DestPoi != D.Stops.Last().PoiId) bDynamic = false;
		}
		GcCheck(Ids.Num() == 16 && Keys.Num() == 16, TEXT("market: unique ids + unique (city,cargo,origin,dest,stops)"), FString::Printf(TEXT("ids=%d keys=%d"), Ids.Num(), Keys.Num()));
		GcCheck(CityCnt[0] >= 3 && CityCnt[1] >= 3 && CityCnt[2] >= 3 && CityCnt[3] == 0, TEXT("market Lv1: cq/xa/cd >=3, no corridor"), FString::Printf(TEXT("cq=%d xa=%d cd=%d corridor=%d"), CityCnt[0], CityCnt[1], CityCnt[2], CityCnt[3]));
		GcCheck(StopCnt[1] > 0 && StopCnt[2] > 0 && StopCnt[3] > 0, TEXT("market: 1/2/3-stop offers all present"), FString::Printf(TEXT("1=%d 2=%d 3=%d"), StopCnt[1], StopCnt[2], StopCnt[3]));
		GcCheck(bBounds && bDynamic, TEXT("market: price/distance/weight/minlevel bounds + dynamic flags + POI consistency"));
		GcCheck(MaxLv <= 2, TEXT("market Lv1: MinLevel <= 2"), FString::Printf(TEXT("max=%d"), MaxLv));
		GcCheck(Accept >= 3, TEXT("market Lv1: >=3 offers acceptable by level+load"), FString::Printf(TEXT("acceptable=%d"), Accept));

		const TArray<FMarketOffer> B = ShanhaiMarket::MarketOffers(C);
		GcCheck(GcSameIds(A, B), TEXT("market: same state -> byte-identical id/reward list (deterministic)"));

		FShanhaiCareer C2 = C; ShanhaiMarket::FullRefresh(C2, 1766333000);
		const TArray<FMarketOffer> A2 = ShanhaiMarket::MarketOffers(C2);
		GcCheck(C2.MarketRefresh == 2 && GcDiffCount(A, A2) >= 10, TEXT("market: FullRefresh -> different batch (>=10 new ids)"), FString::Printf(TEXT("refresh=%d new=%d"), C2.MarketRefresh, GcDiffCount(A, A2)));
		FShanhaiCareer C3 = C; C3.MarketDay = 20261223; C3.MarketLastRefreshUtc = 1766332800;
		const TArray<FMarketOffer> A3 = ShanhaiMarket::MarketOffers(C3);
		GcCheck(GcDiffCount(A, A3) >= 10, TEXT("market: next day seed -> different batch"), FString::Printf(TEXT("new=%d"), GcDiffCount(A, A3)));

		// ---- daily challenge ----
		const TArray<FMarketOffer> D1 = ShanhaiMarket::DailyOffers(C, 20261222);
		const TArray<FMarketOffer> D1b = ShanhaiMarket::DailyOffers(C, 20261222);
		const TArray<FMarketOffer> D2 = ShanhaiMarket::DailyOffers(C, 20261223);
		bool bDailyOK = D1.Num() == 3;
		for (int32 i = 0; i < D1.Num(); ++i)
		{
			const FShanhaiContractDef& D = D1[i].Def;
			if (!D.bDaily || D.DailyDay != 20261222 || D.Id != FString::Printf(TEXT("daily_20261222_%d"), i) || D.BonusReward <= 0) bDailyOK = false;
			const float Pct = i == 0 ? 0.35f : (i == 1 ? 0.30f : 0.40f);
			if (FMath::Abs((float)D.BonusReward - (float)FMath::RoundToInt((float)D.BaseReward * Pct / 10.f) * 10.f) > 10.f) bDailyOK = false;
		}
		GcCheck(bDailyOK, TEXT("daily: 3 date-seeded offers, +35/30/40% bonus, ids daily_<date>_<i>"));
		GcCheck(GcSameIds(D1, D1b) && GcDiffCount(D1, D2) == 3, TEXT("daily: same date identical, next date all 3 differ"));
		GcCheck(D1[0].Def.Stops.Num() == 2 && D1[0].Def.TimeLimit > 0.f && D1[0].Def.MinLevel == 1, TEXT("daily[0]: 全城急件 2 stops timed Lv1"), FString::Printf(TEXT("stops=%d limit=%.0f lv=%d"), D1[0].Def.Stops.Num(), D1[0].Def.TimeLimit, D1[0].Def.MinLevel));
		GcCheck(D1[1].Def.Stops.Num() == 3 && D1[1].Def.MinLevel == 2, TEXT("daily[1]: 高值专送 3 stops Lv2"), FString::Printf(TEXT("stops=%d lv=%d"), D1[1].Def.Stops.Num(), D1[1].Def.MinLevel));
		GcCheck(D1[2].Def.CityId == TEXT("corridor") && D1[2].Def.bLongHaul && D1[2].Def.TimeLimit > 0.f && D1[2].Def.MinLevel == 2, TEXT("daily[2]: 跨城长途 corridor long-haul timed Lv2"));

		// ---- featured contracts ----
		const TArray<FShanhaiContractDef>& F = ShanhaiMarket::FeaturedContracts();
		bool bFeat = F.Num() == 15;
		TSet<FString> FIds, FPois;
		for (const FShanhaiContractDef& D : F)
		{
			FIds.Add(D.Id);
			if (!D.bFeatured || D.Stops.Num() < 1 || D.Stops.Num() > 3 || D.Title.IsEmpty() || D.CityId.IsEmpty() || D.BaseReward <= 0 || D.CleanBonus <= 0 || D.BonusReward <= 0) bFeat = false;
			if (D.OriginPoi != D.Stops[0].PoiId || D.DestPoi != D.Stops.Last().PoiId || D.Origin != D.Stops[0].Name || D.Dest != D.Stops.Last().Name) bFeat = false;
			for (const FContractStopDef& S : D.Stops) { FPois.Add(S.PoiId); if (S.Name.IsEmpty() || (S.Action != TEXT("pickup") && S.Action != TEXT("transfer") && S.Action != TEXT("dropoff"))) bFeat = false; }
		}
		GcCheck(bFeat && FIds.Num() == 15, TEXT("featured: 15 hand-written contracts, 1-3 stops each, POI/Origin/Dest consistent, bonus>0"), FString::Printf(TEXT("featured=%d uniquePois=%d"), F.Num(), FPois.Num()));
		int32 FeatCity[4] = { 0, 0, 0, 0 }; for (const FShanhaiContractDef& D : F) { FeatCity[D.CityId == TEXT("chongqing") ? 0 : (D.CityId == TEXT("xian") ? 1 : (D.CityId == TEXT("chengdu") ? 2 : 3))]++; }
		GcCheck(FeatCity[0] == 5 && FeatCity[1] == 3 && FeatCity[2] == 4 && FeatCity[3] == 3, TEXT("featured city mix: cq5 / xa3 / cd4 / corridor3"), FString::Printf(TEXT("%d/%d/%d/%d"), FeatCity[0], FeatCity[1], FeatCity[2], FeatCity[3]));

		// ---- 12 cargo classes all reachable (featured union + market across level-5 seeds) ----
		TSet<int32> SeenTypes; for (const FShanhaiContractDef& D : F) SeenTypes.Add((int32)D.CargoType);
		for (int32 r = 0; r < 12; ++r)
		{
			FShanhaiCareer C5 = C; C5.Level = 5; C5.MarketLevel = 5; C5.MarketRefresh = 1 + r; C5.MarketRemoved.Reset(); C5.MarketChurn = 0;
			const TArray<FMarketOffer> A5 = ShanhaiMarket::MarketOffers(C5);
			for (const FMarketOffer& O : A5) SeenTypes.Add((int32)O.Def.CargoType);
			if (r == 0)
			{
				int32 Corr = 0; bool bHigh = false;
				for (const FMarketOffer& O : A5) { if (O.Def.CityId == TEXT("corridor")) Corr++; if (O.Def.MinLevel >= 4) bHigh = true; }
				GcCheck(Corr >= 1, TEXT("market Lv5: corridor offers appear"), FString::Printf(TEXT("corridor=%d"), Corr));
				GcCheck(bHigh, TEXT("market Lv5: Lv4+ cargo (highvalue/pharma) appears"));
			}
		}
		GcCheck(SeenTypes.Num() == 12, TEXT("all 12 cargo classes reachable (featured + market Lv5 seeds)"), FString::Printf(TEXT("types=%d"), SeenTypes.Num()));

		// ---- filters + sort ----
		FMarketFilter FC; FC.City = TEXT("chengdu");
		const TArray<FMarketOffer> FCd = ShanhaiMarket::FilterOffers(A, FC, C);
		bool bFC = FCd.Num() > 0; for (const FMarketOffer& O : FCd) if (O.Def.CityId != TEXT("chengdu")) bFC = false;
		GcCheck(bFC && FCd.Num() == CityCnt[2], TEXT("filter city=chengdu"), FString::Printf(TEXT("got %d expected %d"), FCd.Num(), CityCnt[2]));
		FMarketFilter FG; FG.CargoType = (int32)EShanhaiCargoType::General;
		const TArray<FMarketOffer> FGr = ShanhaiMarket::FilterOffers(A, FG, C);
		bool bFG = true; for (const FMarketOffer& O : FGr) if (O.Def.CargoType != EShanhaiCargoType::General) bFG = false;
		GcCheck(bFG, TEXT("filter cargo=General"), FString::Printf(TEXT("count=%d"), FGr.Num()));
		FMarketFilter FS1; FS1.Sort = 1; const TArray<FMarketOffer> S1 = ShanhaiMarket::FilterOffers(A, FS1, C);
		auto GcTotal = [](const FShanhaiContractDef& D) { int32 W = 0; for (const FContractStopDef& St : D.Stops) W += FMath::Clamp(St.RewardWeight, 0, 3); return D.BaseReward + D.CleanBonus + D.BonusReward + (D.bLongHaul ? FMath::RoundToInt(0.10f * (float)D.BaseReward) : 0) + (D.Stops.Num() >= 2 ? FMath::RoundToInt(0.03f * (float)D.BaseReward * (float)W) : 0); };
		bool bS1 = true; for (int32 i = 1; i < S1.Num(); ++i) { if (GcTotal(S1[i - 1].Def) < GcTotal(S1[i].Def)) bS1 = false; }
		GcCheck(bS1 && S1.Num() == 16, TEXT("sort=1 price desc"), FString::Printf(TEXT("count=%d"), S1.Num()));
		FMarketFilter FS2; FS2.Sort = 2; const TArray<FMarketOffer> S2 = ShanhaiMarket::FilterOffers(A, FS2, C);
		bool bS2 = true; for (int32 i = 1; i < S2.Num(); ++i) if (S2[i - 1].Def.DistanceKm > S2[i].Def.DistanceKm + 0.01f) bS2 = false;
		GcCheck(bS2, TEXT("sort=2 distance asc"));
		FMarketFilter FS3; FS3.Sort = 3; const TArray<FMarketOffer> S3 = ShanhaiMarket::FilterOffers(A, FS3, C);
		bool bS3 = true; for (int32 i = 1; i < S3.Num(); ++i) if (S3[i - 1].Def.MinLevel > S3[i].Def.MinLevel) bS3 = false;
		GcCheck(bS3, TEXT("sort=3 level asc"));
		FMarketFilter FM; FM.MaxLevelOnly = 1; const TArray<FMarketOffer> SM = ShanhaiMarket::FilterOffers(A, FM, C);
		bool bSM = SM.Num() == Accept; for (const FMarketOffer& O : SM) if (!ShanhaiCareer::CanTakeContract(C, O.Def, nullptr)) bSM = false;
		GcCheck(bSM && SM.Num() >= 3, TEXT("filter maxLevelOnly == CanTakeContract set"), FString::Printf(TEXT("count=%d"), SM.Num()));

		// ---- partial refresh (complete one offer -> only that slot changes) ----
		FShanhaiCareer Cc = C;
		const TArray<FMarketOffer> M0 = ShanhaiMarket::MarketOffers(Cc);
		TSet<FString> Before; for (const FMarketOffer& O : M0) Before.Add(O.Def.Id);
		const FString Done0 = M0[0].Def.Id;
		GcCheck(ShanhaiMarket::OnOfferCompleted(Cc, Done0), TEXT("churn: OnOfferCompleted(dynamic) returns true"));
		const TArray<FMarketOffer> M1 = ShanhaiMarket::MarketOffers(Cc);
		bool bOtherSame = M1.Num() == 16; for (const FMarketOffer& O : M1) { if (O.Def.Id != Done0 && !Before.Contains(O.Def.Id)) bOtherSame = bOtherSame && O.bReplacement; }
		int32 Added = 0; for (const FMarketOffer& O : M1) if (!Before.Contains(O.Def.Id)) Added++;
		GcCheck(M1.Num() == 16 && Cc.MarketChurn == 1 && Added == 1 && bOtherSame, TEXT("churn: exactly 1 replaced slot, 15 other ids unchanged, 16 rows"), FString::Printf(TEXT("n=%d churn=%d added=%d"), M1.Num(), Cc.MarketChurn, Added));
		bool bGone = true; for (const FMarketOffer& O : M1) if (O.Def.Id == Done0) bGone = false;
		GcCheck(bGone, TEXT("churn: completed offer removed from the market"));
		GcCheck(ShanhaiMarket::OnOfferCompleted(Cc, M1[3].Def.Id) && Cc.MarketChurn == 2 && ShanhaiMarket::MarketOffers(Cc).Num() == 16, TEXT("churn: second completion keeps 16 rows, churn=2"));

		// ---- refresh triggers ----
		FShanhaiCareer Cg = C; const int64 T0 = Cg.MarketLastRefreshUtc;
		GcCheck(!ShanhaiMarket::OnEnterGarage(Cg, T0 + 30), TEXT("refresh: re-entering garage <120s does not refresh"));
		GcCheck(ShanhaiMarket::OnEnterGarage(Cg, T0 + 200), TEXT("refresh: re-entering garage >=120s does a full refresh"));
		GcCheck(Cg.MarketRefresh == 2 && Cg.MarketChurn == 0 && Cg.MarketRemoved.Num() == 0 && ShanhaiMarket::MarketOffers(Cg).Num() == 16, TEXT("refresh: full refresh resets churn/removed and keeps 16 rows"));
		FShanhaiCareer Ct = C; Ct.MarketLastRefreshUtc = T0; const int32 R0 = Ct.MarketRefresh;
		ShanhaiMarket::EnsureFresh(Ct, T0 + 601);
		GcCheck(Ct.MarketRefresh == R0 + 1, TEXT("refresh: 10-minute timer triggers a full refresh"), FString::Printf(TEXT("%d -> %d"), R0, Ct.MarketRefresh));

		// ---- daily challenge completion / streak / reset ----
		FShanhaiCareer CD = ShanhaiCareer::Defaults();
		const int32 Days[3] = { 20261222, 20261223, 20261224 };
		bool bStreakOK = true; FString StreakLog;
		for (int32 d = 0; d < 3; ++d)
		{
			ShanhaiMarket::SetDateOverride(Days[d]);
			ShanhaiMarket::EnsureFresh(CD, (int64)1766332800 + (int64)d * 86400);
			const TArray<FMarketOffer> DO = ShanhaiMarket::DailyOffers(CD, Days[d]);
			for (int32 i = 0; i < 3; ++i)
			{
				const ShanhaiCareer::FRunOutcome Out = GcSimRun(CD, DO[i].Def.Id);
				if (!Out.bDaily || Out.DailyBonus != DO[i].Def.BonusReward) bStreakOK = false;
				if (i == 2)
				{
					StreakLog += FString::Printf(TEXT("d%d:%d/%d/%d "), d + 1, Out.DailyStreak, Out.DailyClearBonus, Out.DailyDoneCount);
					if (!Out.bDailyAllDone || Out.DailyStreak != d + 1 || Out.DailyClearBonus != 1200 + 300 * (d + 1) || Out.DailyDoneCount != 3) bStreakOK = false;
				}
				else if (Out.bDailyAllDone) bStreakOK = false;
			}
			const ShanhaiCareer::FRunOutcome Replay = GcSimRun(CD, DO[2].Def.Id);
			if (Replay.bDailyAllDone || Replay.DailyClearBonus != 0 || Replay.DailyBonus != 0) bStreakOK = false;
		}
		GcCheck(bStreakOK, TEXT("daily: 3 days x 3 offers -> all-clear bonus 1500/1800/2100, streak 1/2/3, replay ignored"), StreakLog);
		GcCheck(CD.DailyBestStreak == 3 && CD.DailyStreak == 3 && CD.DailyAllDone == 3 && CD.DailyDoneDays == 3, TEXT("daily: BestStreak=3 AllDone=3 DoneDays=3"), FString::Printf(TEXT("best=%d all=%d days=%d"), CD.DailyBestStreak, CD.DailyAllDone, CD.DailyDoneDays));
		GcCheck(CD.Achievements.Contains(TEXT("daily_streak3")) && CD.Achievements.Contains(TEXT("daily_first")), TEXT("daily: achievements daily_first + daily_streak3 unlocked"));
		ShanhaiMarket::SetDateOverride(20261226);
		ShanhaiMarket::EnsureFresh(CD, 1766332800 + 5 * 86400);
		GcCheck(CD.DailyStreak == 0 && ShanhaiMarket::DailyDoneCount(CD) == 0, TEXT("daily: a skipped day resets the streak and clears today's progress"), FString::Printf(TEXT("streak=%d done=%d"), CD.DailyStreak, ShanhaiMarket::DailyDoneCount(CD)));
		{ const TArray<FMarketOffer> DO = ShanhaiMarket::DailyOffers(CD, 20261226); for (int32 i = 0; i < 3; ++i) GcSimRun(CD, DO[i].Def.Id); }
		GcCheck(CD.DailyStreak == 1 && CD.DailyBestStreak == 3, TEXT("daily: after gap a new streak starts at 1 while BestStreak stays 3"), FString::Printf(TEXT("streak=%d best=%d"), CD.DailyStreak, CD.DailyBestStreak));

		// ---- v4 save / load round-trip (market + daily state) ----
		ShanhaiMarket::SetDateOverride(20261222);
		const FString Dir = FPaths::ProjectSavedDir();
		const bool bSaved = ShanhaiCareer::Save(Dir, CD);
		ShanhaiCareer::FLoadReport Rep;
		const FShanhaiCareer CD2 = ShanhaiCareer::LoadOrMigrate(Dir, 0, 0, 0, 0.f, 0.f, &Rep);
		GcCheck(bSaved && CD2.Version == 4 && CD2.Money == CD.Money && CD2.DailyStreak == CD.DailyStreak && CD2.DailyBestStreak == 3 && CD2.DailyDone.Num() == CD.DailyDone.Num() && CD2.Achievements.Num() == CD.Achievements.Num() && CD2.MarketRefresh == CD.MarketRefresh,
			TEXT("v4 save/load round-trip: market + daily + achievements persisted"), FString::Printf(TEXT("saved=%d money=%d/%d daily=%d/%d ach=%d/%d refresh=%d/%d"), bSaved ? 1 : 0, CD2.Money, CD.Money, CD2.DailyStreak, CD.DailyStreak, CD2.Achievements.Num(), CD.Achievements.Num(), CD2.MarketRefresh, CD.MarketRefresh));
		ShanhaiMarket::SetDateOverride(20261222);
	}

	// =====================================================================================================================
	//  explore: visits / landmarks / roads / stops -> exploration %, mastery tiers, achievements, v4 persistence, legacy archive
	// =====================================================================================================================
	void GcExploreChecks(FShanhaiCareer& OutRich)
	{
		FShanhaiCareer C = ShanhaiCareer::Defaults();
		ShanhaiMarket::SetDateOverride(20261222);
		ShanhaiMarket::EnsureFresh(C, 1766332800);
		GcCheck(ShanhaiExplore::Cities().Num() == 3 && ShanhaiExplore::TotalOfficialLandmarks() == 20, TEXT("explore: 3 cities + 20 official landmarks"));
		GcCheck(ShanhaiExplore::ExplorationPct(C, TEXT("chongqing")) == 0 && ShanhaiExplore::MasteryTier(C, TEXT("chongqing")) == 0 && ShanhaiExplore::VisitedCount(C) == 0, TEXT("explore: fresh career starts at 0% / no tier / 0 visited"));

		// ---- chongqing: roads + landmarks + stops + runs -> bronze -> silver -> gold ----
		TArray<FString> NA;
		GcCheck(ShanhaiCareer::NotifyVisit(C, TEXT("chongqing"), &NA) && !ShanhaiCareer::NotifyVisit(C, TEXT("chongqing"), &NA) && C.VisitedCities.Num() == 1, TEXT("NotifyVisit: new=true, repeat=false (idempotent)"));
		GcCheck(ShanhaiCareer::NotifyRoad(C, TEXT("chongqing"), TEXT("cq_jiefangbei_ave"), &NA) && !ShanhaiCareer::NotifyRoad(C, TEXT("chongqing"), TEXT("cq_jiefangbei_ave"), &NA), TEXT("NotifyRoad: new=true, repeat=false"));
		const TArray<FString>& CqLm = ShanhaiExplore::OfficialLandmarks(TEXT("chongqing"));
		for (const FString& L : CqLm) GcCheck(ShanhaiCareer::NotifyLandmark(C, L, &NA), TEXT("NotifyLandmark cq"), L);
		CqLm.Num() > 0 ? GcCheck(!ShanhaiCareer::NotifyLandmark(C, CqLm[0], &NA), TEXT("NotifyLandmark: repeat is ignored")) : (void)0;
		const TCHAR* CqStops[8] = { TEXT("cq_ranch"), TEXT("cq_warehouse"), TEXT("cq_hongyadong"), TEXT("cq_jiefangbei"), TEXT("cq_chaotianmen"), TEXT("cq_libazi"), TEXT("cq_suodao"), TEXT("cq_panlong") };
		for (int32 i = 0; i < 2; ++i) ShanhaiCareer::NotifyStop(C, TEXT("chongqing"), CqStops[i], &NA);
		{ const int32 P = ShanhaiExplore::ExplorationPct(C, TEXT("chongqing")); GcCheck(P == 60, TEXT("explore cq before runs: 1 road + 6 landmarks + 2 stops = 60%"), FString::Printf(TEXT("pct=%d"), P)); }
		GcSimRun(C, TEXT("feat_cq_libazi"));
		{ const int32 Sc = ShanhaiExplore::MasteryScore(C, TEXT("chongqing")); GcCheck(ShanhaiExplore::MasteryTier(C, TEXT("chongqing")) == 1, TEXT("mastery cq: 1 run after partial explore -> Bronze (tier 1)"), FString::Printf(TEXT("score=%d"), Sc)); }
		for (int32 i = 2; i < 8; ++i) ShanhaiCareer::NotifyStop(C, TEXT("chongqing"), CqStops[i], &NA);
		GcSimRun(C, TEXT("feat_cq_libazi")); GcSimRun(C, TEXT("feat_cq_libazi"));
		{ const int32 Sc = ShanhaiExplore::MasteryScore(C, TEXT("chongqing")); GcCheck(ShanhaiExplore::MasteryTier(C, TEXT("chongqing")) == 2, TEXT("mastery cq: 3 runs + 8 stops -> Silver (tier 2)"), FString::Printf(TEXT("score=%d"), Sc)); }
		for (int32 i = 0; i < 5; ++i) GcSimRun(C, TEXT("feat_cq_libazi"));
		{ const int32 P = ShanhaiExplore::ExplorationPct(C, TEXT("chongqing")); const int32 Sc = ShanhaiExplore::MasteryScore(C, TEXT("chongqing")); GcCheck(P == 100 && ShanhaiExplore::MasteryTier(C, TEXT("chongqing")) == 3, TEXT("explore cq: 100% + 8 runs -> Gold (tier 3)"), FString::Printf(TEXT("pct=%d score=%d"), P, Sc)); }
		GcCheck(C.Achievements.Contains(TEXT("explore_100")), TEXT("achievement explore_100 unlocked at 100%"));
		GcCheck(C.CityRuns.Contains(TEXT("chongqing|8|24|3")), TEXT("CityRuns cq = chongqing|8|24|3"), C.CityRuns.Num() > 0 ? C.CityRuns[0] : FString());

		// ---- xian / chengdu visits + landmarks + runs -> three_cities, landmark_all ----
		GcCheck(ShanhaiCareer::NotifyVisit(C, TEXT("xian"), &NA) && ShanhaiCareer::NotifyVisit(C, TEXT("chengdu"), &NA), TEXT("NotifyVisit xian + chengdu"));
		GcCheck(ShanhaiExplore::VisitedCount(C) == 3, TEXT("visitedCities = 3"));
		for (const FString& L : ShanhaiExplore::OfficialLandmarks(TEXT("xian"))) GcCheck(ShanhaiCareer::NotifyLandmark(C, L, &NA), TEXT("NotifyLandmark xa"), L);
		for (const FString& L : ShanhaiExplore::OfficialLandmarks(TEXT("chengdu"))) GcCheck(ShanhaiCareer::NotifyLandmark(C, L, &NA), TEXT("NotifyLandmark cd"), L);
		GcCheck(C.Achievements.Contains(TEXT("three_cities")), TEXT("achievement three_cities unlocked"));
		GcCheck(C.Achievements.Contains(TEXT("landmark_all")) && ShanhaiExplore::AllOfficialLandmarksFound(C) == 20, TEXT("achievement landmark_all unlocked (20/20)"), FString::Printf(TEXT("found=%d"), ShanhaiExplore::AllOfficialLandmarksFound(C)));
		ShanhaiCareer::NotifyRoad(C, TEXT("xian"), TEXT("xa_changan_ave"), &NA);
		ShanhaiCareer::NotifyRoad(C, TEXT("chengdu"), TEXT("cd_tianfu_ave"), &NA);
		ShanhaiCareer::NotifyRoad(C, TEXT("corridor"), TEXT("yx_expressway"), &NA);
		ShanhaiCareer::NotifyRoad(C, TEXT("corridor"), TEXT("cy_expressway"), &NA);
		for (int32 i = 0; i < 4; ++i) GcSimRun(C, TEXT("feat_xa_dayanta"));
		GcSimRun(C, TEXT("feat_cd_panda"));
		{ const int32 Px = ShanhaiExplore::ExplorationPct(C, TEXT("xian")); const int32 Pc = ShanhaiExplore::ExplorationPct(C, TEXT("chengdu")); GcCheck(ShanhaiExplore::MasteryTier(C, TEXT("xian")) == 2 && ShanhaiExplore::MasteryTier(C, TEXT("chengdu")) == 1, TEXT("mastery xian=Silver, chengdu=Bronze"), FString::Printf(TEXT("xa pct=%d tier=%d | cd pct=%d tier=%d"), Px, ShanhaiExplore::MasteryTier(C, TEXT("xian")), Pc, ShanhaiExplore::MasteryTier(C, TEXT("chengdu")))); }
		GcCheck(C.RoadsFound.Num() == 5 && C.LandmarksFound.Num() == 20, TEXT("RoadsFound=5 (3 city + 2 corridor), LandmarksFound=20"), FString::Printf(TEXT("roads=%d landmarks=%d"), C.RoadsFound.Num(), C.LandmarksFound.Num()));

		// ---- corridor long-haul run + longer streak stuff ----
		{ const ShanhaiCareer::FRunOutcome Out = GcSimRun(C, TEXT("feat_cor_chengyu")); GcCheck(Out.CityId == TEXT("corridor") && Out.LongHaulBonus > 0 && C.LongHaulRuns == 1 && C.Achievements.Contains(TEXT("long_haul")), TEXT("corridor run: LongHaulBonus + long_haul achievement"), FString::Printf(TEXT("bonus=%d runs=%d"), Out.LongHaulBonus, C.LongHaulRuns)); }
		GcCheck(ShanhaiCareer::CityRunCount(C, TEXT("corridor")) == 1 && ShanhaiCareer::CityRunCount(C, TEXT("chongqing")) == 9 && ShanhaiCareer::CityRunCount(C, TEXT("chengdu")) == 2, TEXT("corridor run counts for corridor record + both endpoint cities"), FString::Printf(TEXT("corr=%d cq=%d cd=%d"), ShanhaiCareer::CityRunCount(C, TEXT("corridor")), ShanhaiCareer::CityRunCount(C, TEXT("chongqing")), ShanhaiCareer::CityRunCount(C, TEXT("chengdu"))));

		// ---- 3-day daily streak + 20 three-star runs -> daily_streak3 / three_star_master / intact10 / night_owl ----
		const int32 Days[3] = { 20261222, 20261223, 20261224 };
		for (int32 d = 0; d < 3; ++d)
		{
			ShanhaiMarket::SetDateOverride(Days[d]);
			ShanhaiMarket::EnsureFresh(C, (int64)1766332800 + (int64)d * 86400);
			const TArray<FMarketOffer> DO = ShanhaiMarket::DailyOffers(C, Days[d]);
			for (int32 i = 0; i < 3; ++i) GcSimRun(C, DO[i].Def.Id);
		}
		ShanhaiMarket::SetDateOverride(20261222);
		GcCheck(C.Achievements.Contains(TEXT("daily_streak3")), TEXT("achievement daily_streak3 via 3 consecutive full daily clears"));
		GcCheck(C.Achievements.Contains(TEXT("intact10")) && C.BestIntactStreak >= 10, TEXT("achievement intact10 (>=10 consecutive intact runs)"), FString::Printf(TEXT("bestIntact=%d"), C.BestIntactStreak));
		GcCheck(C.Achievements.Contains(TEXT("three_star_master")) && C.ThreeStarRuns >= 20, TEXT("achievement three_star_master (>=20 three-star runs)"), FString::Printf(TEXT("threeStar=%d"), C.ThreeStarRuns));
		GcCheck(C.Achievements.Contains(TEXT("night_owl")) && C.Achievements.Contains(TEXT("clean_chain")) && C.Achievements.Contains(TEXT("star_collector")), TEXT("night_owl + clean_chain + star_collector unlocked"));
		GcNote(FString::Printf(TEXT("progress: runs=%d stars=%d/%d ach=%d/%d lv=%d money=%d"), C.TruckRuns, C.TotalStars, 45, C.Achievements.Num(), ShanhaiCareer::Achievements().Num(), C.Level, C.Money));

		// ---- v4 save / load round-trip ----
		const FString Dir = FPaths::ProjectSavedDir();
		const bool bSaved = ShanhaiCareer::Save(Dir, C);
		ShanhaiCareer::FLoadReport Rep;
		const FShanhaiCareer C2 = ShanhaiCareer::LoadOrMigrate(Dir, 0, 0, 0, 0.f, 0.f, &Rep);
		const bool bEqual = C2.VisitedCities.Num() == C.VisitedCities.Num() && C2.LandmarksFound.Num() == 20 && C2.RoadsFound.Num() == 5 && C2.StopsFound.Num() == C.StopsFound.Num()
			&& C2.CityRuns == C.CityRuns && C2.Achievements.Num() == C.Achievements.Num() && C2.Money == C.Money && C2.TotalStars == C.TotalStars && C2.DailyStreak == C.DailyStreak
			&& ShanhaiExplore::ExplorationPct(C2, TEXT("chongqing")) == 100 && ShanhaiExplore::MasteryTier(C2, TEXT("xian")) == 2 && C2.LongHaulRuns == C.LongHaulRuns;
		GcCheck(bSaved && bEqual, TEXT("v4 save/load round-trip: exploration + cityRuns + mastery + achievements identical"), FString::Printf(TEXT("saved=%d ach=%d/%d money=%d/%d"), bSaved ? 1 : 0, C2.Achievements.Num(), C.Achievements.Num(), C2.Money, C.Money));

		// ---- legacy v3 save (must be archived, ignored, never crash) ----
		{
			const FString File = Dir / TEXT("shanhai_career.json");
			const FString Bak = File + TEXT(".bak");
			const FString LegacyRaw = TEXT("{\"version\":3,\"company\":\"旧档公司\",\"money\":999999,\"level\":6,\"xp\":3449,\"truckRuns\":57,\"achievements\":[\"first_job\"],\"totalStars\":30}");
			const FString BakRaw = TEXT("{\"version\":3,\"company\":\"旧备份\",\"money\":888888,\"level\":7}");
			FFileHelper::SaveStringToFile(LegacyRaw, *File, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
			FFileHelper::SaveStringToFile(BakRaw, *Bak, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
			ShanhaiCareer::FLoadReport LRep;
			const FShanhaiCareer Cv4 = ShanhaiCareer::LoadOrMigrate(Dir, 0, 0, 0, 0.f, 0.f, &LRep);
			const bool bArchived = FPaths::FileExists(Dir / TEXT("shanhai_career_legacy_v3.json"));
			FString Archived;
			FFileHelper::LoadFileToString(Archived, *(Dir / TEXT("shanhai_career_legacy_v3.json")));
			FString FreshRaw;
			FFileHelper::LoadFileToString(FreshRaw, *File);
			GcCheck(LRep.bMigratedLegacy && bArchived && Archived.Contains(TEXT("\"version\":3")) && Archived.Contains(TEXT("999999")), TEXT("legacy v3: archived to shanhai_career_legacy_v3.json (raw copy kept)"));
			GcCheck(Cv4.Version == 4 && Cv4.Level == 1 && Cv4.Money == 17156 && Cv4.Achievements.Num() == 0 && Cv4.VisitedCities.Num() == 0 && FreshRaw.Replace(TEXT(" "), TEXT("")).Contains(TEXT("\"version\":4")), TEXT("legacy v3: ignored (no migration) -> fresh v4 defaults + v4 file written"), FString::Printf(TEXT("lv=%d money=%d ach=%d"), Cv4.Level, Cv4.Money, Cv4.Achievements.Num()));
			GcCheck(ShanhaiExplore::ExplorationPct(Cv4, TEXT("chongqing")) == 0, TEXT("legacy v3: exploration starts at 0 (no old progress carried)"));
		}
		OutRich = C;
	}

	// =====================================================================================================================
	//  career: trucks / garages / drivers / loans / credit / reputation + achievements
	// =====================================================================================================================
	void GcCareerChecks(FShanhaiCareer& OutRich)
	{
		FShanhaiCareer C = ShanhaiCareer::Defaults();
		ShanhaiMarket::SetDateOverride(20261222);
		ShanhaiMarket::EnsureFresh(C, 1766332800);
		const FString Dir = FPaths::ProjectSavedDir();

		GcCheck(C.Money == 17156 && C.Level == 1 && C.OwnedTrucks.Num() == 1 && C.CurrentTruck == TEXT("sh_light") && ShanhaiCareer::GarageLevel(C, TEXT("chongqing")) == 1 && C.GaragesV4.Num() == 1 && C.CreditScore == 600 && C.Reputation == 0 && C.LoanBalance == 0,
			TEXT("fresh v4 economy defaults"), FString::Printf(TEXT("money=%d lv=%d trucks=%d garage=%d credit=%d"), C.Money, C.Level, C.OwnedTrucks.Num(), ShanhaiCareer::GarageLevel(C, TEXT("chongqing")), C.CreditScore));
		GcCheck(ShanhaiCareer::TruckCatalog().Num() == 4 && ShanhaiCareer::GarageCatalog().Num() == 3 && ShanhaiCareer::DriverCatalog().Num() == 6, TEXT("catalogs: 4 trucks / 3 garages / 6 drivers"));
		GcCheck(ShanhaiCareer::CreditLimit(C) == 11000 && ShanhaiCareer::AvailableCredit(C) == 11000 && FMath::IsNearlyEqual(ShanhaiCareer::LoanRate(C), 0.02f) && ShanhaiCareer::DriverIncome(C) == 0,
			TEXT("fresh: credit limit 11000, rate 2%, no driver income"), FString::Printf(TEXT("limit=%d rate=%.3f"), ShanhaiCareer::CreditLimit(C), ShanhaiCareer::LoanRate(C)));

		// ---- load / level gates ----
		FShanhaiContractDef Hyd, Panlong;
		ShanhaiMarket::ResolveContract(C, TEXT("feat_cq_hyd_night"), Hyd);
		ShanhaiMarket::ResolveContract(C, TEXT("feat_cq_panlong"), Panlong);
		{ FString Why; GcCheck(!ShanhaiCareer::CanTakeContract(C, Hyd, &Why) && Why.Contains(TEXT("等级")), TEXT("load gate: Lv1 cannot take Lv2 hyd contract"), Why); }
		{ FShanhaiCareer C3 = C; C3.Level = 3; FString Why; const bool bHyd = ShanhaiCareer::CanTakeContract(C3, Hyd, &Why);
		  const bool bPan = ShanhaiCareer::CanTakeContract(C3, Panlong, &Why);
		  GcCheck(bHyd && !bPan && Why.Contains(TEXT("载重")), TEXT("load gate: Lv3 can take hyd (8.4t) but sh_light (12t) cannot take panlong (16t)"), Why);
		  C3.CurrentTruck = TEXT("sh_mid"); GcCheck(ShanhaiCareer::CanTakeContract(C3, Panlong, nullptr), TEXT("load gate: sh_mid (17t) can take the 16t panlong contract")); }

		// ---- 12 clean runs -> can afford the first truck / first driver ----
		const int32 Money0 = C.Money; int32 StarSum = 0;
		for (int32 i = 0; i < 12; ++i) { const ShanhaiCareer::FRunOutcome O = GcSimRun(C, TEXT("feat_cq_libazi")); StarSum += O.Stars; }
		GcCheck(C.TruckRuns == 12 && StarSum == 36 && C.Money >= 26000 && C.Money > Money0 + 18000, TEXT("12 clean runs -> 36 stars, money >= 26,000 (first truck / first driver affordable)"), FString::Printf(TEXT("money=%d (+%d) runs=%d stars=%d"), C.Money, C.Money - Money0, C.TruckRuns, StarSum));
		GcCheck(C.Achievements.Contains(TEXT("first_job")) && C.Achievements.Contains(TEXT("clean5")) && C.Achievements.Contains(TEXT("clean_chain")) && C.Achievements.Contains(TEXT("veteran10")) && C.Achievements.Contains(TEXT("star_collector")), TEXT("achievements after 12 runs: first_job/clean5/clean_chain/veteran10/star_collector"));

		// ---- first driver ----
		int32 M = C.Money;
		ShanhaiCareer::FBusinessResult R = ShanhaiCareer::HireDriver(C, TEXT("drv_zhou"));
		GcCheck(R.bOk && R.Cost == 6000 && C.Money == M - 6000 && C.HiredDrivers.Num() == 1 && C.Drivers.Num() == 1 && C.Drivers[0] == TEXT("周师傅"), TEXT("HireDriver(drv_zhou): -6000, mirror Drivers[0]='周师傅'"), FString::Printf(TEXT("money %d -> %d cost=%d"), M, C.Money, R.Cost));
		GcCheck(ShanhaiCareer::DriverPost(C, TEXT("drv_zhou")) == TEXT("chongqing") && ShanhaiCareer::DriverIncomeFor(C, TEXT("drv_zhou")) == 280 && ShanhaiCareer::DriverIncome(C) == 280, TEXT("driver: default post chongqing, income 160+60*2=280"), FString::Printf(TEXT("post=%s income=%d"), *ShanhaiCareer::DriverPost(C, TEXT("drv_zhou")), ShanhaiCareer::DriverIncomeFor(C, TEXT("drv_zhou"))));
		GcCheck(!ShanhaiCareer::HireDriver(C, TEXT("drv_zhou")).bOk, TEXT("HireDriver: duplicate is rejected"));
		M = C.Money;
		{ const ShanhaiCareer::FRunOutcome O = GcSimRun(C, TEXT("feat_cq_libazi")); GcCheck(O.DriverIncome == 280 && C.Money == M + O.Reward + 280, TEXT("settle: DriverIncome 280 paid on top of reward"), FString::Printf(TEXT("income=%d reward=%d money=%d"), O.DriverIncome, O.Reward, C.Money)); }
		GcCheck(C.Achievements.Contains(TEXT("fleet")) == false, TEXT("fleet still locked with 1 truck + 1 garage"));

		// ---- first truck: sh_mid ----
		M = C.Money;
		R = ShanhaiCareer::BuyTruck(C, TEXT("sh_mid"));
		GcCheck(R.bOk && R.Cost == 26000 && C.Money == M - 26000 && C.CurrentTruck == TEXT("sh_mid") && C.OwnedTrucks.Num() == 2 && C.Trucks.Num() == 2, TEXT("BuyTruck(sh_mid): -26000, auto-switch, OwnedTrucks/Trucks mirror = 2"), FString::Printf(TEXT("money %d -> %d truck=%s"), M, C.Money, *C.CurrentTruck));
		GcCheck(C.Achievements.Contains(TEXT("fleet")), TEXT("achievement fleet unlocked with 2 trucks"));
		GcCheck(ShanhaiCareer::CanTakeContract(C, Panlong, nullptr) && C.Level >= 2, TEXT("after sh_mid: 16t panlong contract is acceptable"));
		GcCheck(ShanhaiCareer::SelectTruck(C, TEXT("sh_light")).bOk && C.CurrentTruck == TEXT("sh_light") && !ShanhaiCareer::SelectTruck(C, TEXT("sh_heavy")).bOk && !ShanhaiCareer::BuyTruck(C, TEXT("sh_mid")).bOk, TEXT("SelectTruck: switch to owned; unowned truck fails; duplicate purchase fails"));
		ShanhaiCareer::SelectTruck(C, TEXT("sh_mid"));
		GcCheck(FMath::IsNearlyEqual(ShanhaiCareer::TruckSpeedFactor(C), 1.03f) && FMath::IsNearlyEqual(ShanhaiCareer::EcoFuelThreshold(C), 0.78f, 0.002f) && FMath::IsNearlyEqual(ShanhaiCareer::EffectiveTimeLimit(C, Hyd), Hyd.TimeLimit * 1.03f, 0.1f), TEXT("truck stats: sh_mid speed 1.03 -> effective time limit x1.03, eco threshold 0.78"));

		// ---- xian garage: buy + upgrade Lv1->2->3 ----
		auto RunUntil = [&C](int32 Target) { int32 Guard = 0; while (C.Money < Target && Guard++ < 90) GcSimRun(C, TEXT("feat_cq_libazi")); };
		RunUntil(34000);
		M = C.Money;
		R = ShanhaiCareer::BuyOrUpgradeGarage(C, TEXT("xian"));
		GcCheck(R.bOk && R.Cost == 32000 && C.Money == M - 32000 && ShanhaiCareer::GarageLevel(C, TEXT("xian")) == 1 && C.GaragesV4.Num() == 2 && C.Garages.Num() == 2, TEXT("BuyOrUpgradeGarage(xian): -32000 -> Lv1, GaragesV4=2"), FString::Printf(TEXT("money %d -> %d"), M, C.Money));
		GcCheck(!ShanhaiCareer::AssignDriver(C, TEXT("drv_zhou"), TEXT("chengdu")).bOk, TEXT("AssignDriver: unowned city garage is rejected"));
		GcCheck(ShanhaiCareer::AssignDriver(C, TEXT("drv_zhou"), TEXT("xian")).bOk && ShanhaiCareer::DriverIncomeFor(C, TEXT("drv_zhou")) == 280, TEXT("AssignDriver -> xian Lv1: income 280"));
		RunUntil(14000);
		M = C.Money; R = ShanhaiCareer::BuyOrUpgradeGarage(C, TEXT("xian"));
		GcCheck(R.bOk && R.Cost == 12000 && C.Money == M - 12000 && ShanhaiCareer::GarageLevel(C, TEXT("xian")) == 2 && ShanhaiCareer::DriverIncomeFor(C, TEXT("drv_zhou")) == 336, TEXT("upgrade xian -> Lv2: -12000, driver income 280x1.2=336"), FString::Printf(TEXT("income=%d"), ShanhaiCareer::DriverIncomeFor(C, TEXT("drv_zhou"))));
		RunUntil(22000);
		M = C.Money; R = ShanhaiCareer::BuyOrUpgradeGarage(C, TEXT("xian"));
		GcCheck(R.bOk && R.Cost == 20000 && ShanhaiCareer::GarageLevel(C, TEXT("xian")) == 3 && ShanhaiCareer::DriverIncomeFor(C, TEXT("drv_zhou")) == 392, TEXT("upgrade xian -> Lv3: -20000, driver income 280x1.4=392"), FString::Printf(TEXT("income=%d"), ShanhaiCareer::DriverIncomeFor(C, TEXT("drv_zhou"))));
		{ ShanhaiCareer::FBusinessResult Rx = ShanhaiCareer::BuyOrUpgradeGarage(C, TEXT("xian")); GcCheck(!Rx.bOk && Rx.Msg.Contains(TEXT("最高")), TEXT("garage max level Lv3: further upgrade rejected")); }
		GcCheck(ShanhaiCareer::AssignDriver(C, TEXT("drv_zhou"), TEXT("corridor")).bOk && ShanhaiCareer::DriverIncomeFor(C, TEXT("drv_zhou")) == 322, TEXT("AssignDriver -> corridor: income 280x1.15=322"), FString::Printf(TEXT("income=%d"), ShanhaiCareer::DriverIncomeFor(C, TEXT("drv_zhou"))));
		{ const ShanhaiCareer::FRunOutcome O = GcSimRun(C, TEXT("feat_cq_libazi")); GcCheck(O.GarageBonus > 0 && O.DriverIncome == 322, TEXT("settle with 2 garages: GarageBonus 8% + corridor driver income 322"), FString::Printf(TEXT("garageBonus=%d drivers=%d"), O.GarageBonus, O.DriverIncome)); }

		// ---- chengdu garage -> garage3 ----
		RunUntil(38000);
		R = ShanhaiCareer::BuyOrUpgradeGarage(C, TEXT("chengdu"));
		GcCheck(R.bOk && R.Cost == 36000 && C.GaragesV4.Num() == 3 && C.Achievements.Contains(TEXT("garage3")), TEXT("BuyOrUpgradeGarage(chengdu): -36000 -> 3 garages, achievement garage3"), FString::Printf(TEXT("money=%d garages=%d"), C.Money, C.GaragesV4.Num()));
		GcCheck(ShanhaiCareer::AssignDriver(C, TEXT("drv_zhou"), TEXT("chengdu")).bOk && ShanhaiCareer::DriverIncomeFor(C, TEXT("drv_zhou")) == 280, TEXT("AssignDriver -> chengdu Lv1: income 280"));
		ShanhaiCareer::AssignDriver(C, TEXT("drv_zhou"), TEXT("corridor"));

		// ---- more trucks -> fleet3 ----
		RunUntil(40000);
		R = ShanhaiCareer::BuyTruck(C, TEXT("sh_eco"));
		GcCheck(R.bOk && R.Cost == 38000 && C.OwnedTrucks.Num() == 3 && C.Achievements.Contains(TEXT("fleet3")), TEXT("BuyTruck(sh_eco): -38000 -> 3 trucks, achievement fleet3"), FString::Printf(TEXT("money=%d trucks=%d"), C.Money, C.OwnedTrucks.Num()));
		GcCheck(FMath::IsNearlyEqual(ShanhaiCareer::EcoFuelThreshold(C), 0.78f * (0.80f + 0.20f * 0.68f), 0.002f), TEXT("eco truck: eco threshold = 0.78*(0.80+0.20*0.68)=0.730"));
		RunUntil(48000);
		R = ShanhaiCareer::BuyTruck(C, TEXT("sh_heavy"));
		GcCheck(R.bOk && R.Cost == 46000 && C.OwnedTrucks.Num() == 4 && FMath::IsNearlyEqual(ShanhaiCareer::EffectiveTimeLimit(C, Hyd), Hyd.TimeLimit * 1.06f, 0.1f), TEXT("BuyTruck(sh_heavy): -46000 -> 4 trucks, speed x1.06 time limit"), FString::Printf(TEXT("money=%d trucks=%d"), C.Money, C.OwnedTrucks.Num()));
		GcCheck(ShanhaiCareer::CanTakeContract(C, Panlong, nullptr), TEXT("sh_heavy (24t) can take the 16t contract"));

		// ---- driver roster: hire 4 more -> driver5 ----
		const TCHAR* More[4] = { TEXT("drv_lin"), TEXT("drv_tang"), TEXT("drv_he"), TEXT("drv_ma") };
		for (int32 i = 0; i < 4; ++i) { RunUntil(ShanhaiCareer::FindDriver(More[i])->HireCost + 2000); const int32 Before = C.Money; const ShanhaiCareer::FBusinessResult Rh = ShanhaiCareer::HireDriver(C, More[i]); { const FString HName = FString::Printf(TEXT("HireDriver(%s)"), More[i]); GcCheck(Rh.bOk && C.Money == Before - Rh.Cost && C.HiredDrivers.Num() == 2 + i, *HName, FString::Printf(TEXT("cost=%d hired=%d"), Rh.Cost, C.HiredDrivers.Num())); } }
		GcCheck(C.HiredDrivers.Num() == 5 && C.Achievements.Contains(TEXT("driver5")), TEXT("5 hired drivers -> achievement driver5"), FString::Printf(TEXT("drivers=%d income=%d"), C.HiredDrivers.Num(), ShanhaiCareer::DriverIncome(C)));
		GcCheck(C.Drivers.Num() == 5 && C.Drivers.Contains(TEXT("周师傅")), TEXT("legacy Drivers mirror = 5 hired driver names"));

		// ---- loans / credit (fresh copy for exact numbers) ----
		{
			FShanhaiCareer CL = ShanhaiCareer::Defaults();
			ShanhaiMarket::EnsureFresh(CL, 1766332800);
			ShanhaiCareer::FBusinessResult Rb = ShanhaiCareer::Borrow(CL, 5000);
			GcCheck(Rb.bOk && CL.Money == 22156 && CL.LoanBalance == 5000 && CL.LoanBorrowed == 5000 && CL.CreditScore == 595 && ShanhaiCareer::AvailableCredit(CL) == 6000, TEXT("Borrow(5000): money+5000, balance=5000, credit 595, available 6000"), FString::Printf(TEXT("money=%d bal=%d credit=%d avail=%d"), CL.Money, CL.LoanBalance, CL.CreditScore, ShanhaiCareer::AvailableCredit(CL)));
			GcCheck(!ShanhaiCareer::Borrow(CL, 7000).bOk && !ShanhaiCareer::Borrow(CL, 500).bOk, TEXT("Borrow: over-limit and non-1000 amounts rejected"));
			{ const ShanhaiCareer::FRunOutcome O = GcSimRun(CL, TEXT("feat_cq_libazi")); GcCheck(O.LoanInterest == 100 && CL.LoanBalance == 5100 && CL.CreditScore == 595, TEXT("settle: loan interest round(5000*2%)=100 -> balance 5100"), FString::Printf(TEXT("interest=%d bal=%d credit=%d"), O.LoanInterest, CL.LoanBalance, CL.CreditScore)); }
			{ const int32 Before = CL.Money; const ShanhaiCareer::FBusinessResult Rr = ShanhaiCareer::Repay(CL, 3000); GcCheck(Rr.bOk && CL.Money == Before - 3000 && CL.LoanBalance == 2100 && CL.CreditScore == 605 && CL.LoanRepaid == 3000, TEXT("Repay(3000): money-3000, balance 2100, credit +10 -> 605"), FString::Printf(TEXT("bal=%d credit=%d"), CL.LoanBalance, CL.CreditScore)); }
			{ const int32 Before = CL.Money; const ShanhaiCareer::FBusinessResult Rr = ShanhaiCareer::Repay(CL, 5000); GcCheck(Rr.bOk && Rr.Cost == 2100 && CL.Money == Before - 2100 && CL.LoanBalance == 0 && CL.CreditScore == 613, TEXT("Repay(5000) clamps to balance 2100; credit 613"), FString::Printf(TEXT("bal=%d credit=%d cost=%d"), CL.LoanBalance, CL.CreditScore, Rr.Cost)); }
			{ const ShanhaiCareer::FRunOutcome O = GcSimRun(CL, TEXT("feat_cq_libazi")); GcCheck(O.LoanInterest == 0 && CL.CreditScore == 615, TEXT("settle without loan: 0 interest, credit +2 -> 615"), FString::Printf(TEXT("credit=%d"), CL.CreditScore)); }
			GcCheck(!ShanhaiCareer::Repay(CL, 1000).bOk, TEXT("Repay with no outstanding loan is rejected"));
			const int32 Expect = FMath::Clamp(6000 + 3000 * CL.Level + 2000 * ShanhaiCareer::OwnedGarageCount(CL) + 40 * FMath::Max(0, CL.CreditScore - 600) + 5 * FMath::Min(CL.Reputation, 600), 6000, 80000);
			GcCheck(ShanhaiCareer::CreditLimit(CL) == Expect, TEXT("CreditLimit formula matches"), FString::Printf(TEXT("limit=%d expected=%d"), ShanhaiCareer::CreditLimit(CL), Expect));
		}

		// ---- reputation threshold probe + tier names ----
		{
			FShanhaiCareer CR = C; CR.Reputation = 495;
			{ const ShanhaiCareer::FRunOutcome O = GcSimRun(CR, TEXT("feat_cq_libazi")); GcCheck(O.ReputationAfter >= 500 && CR.Achievements.Contains(TEXT("reputation")), TEXT("reputation >= 500 -> achievement reputation"), FString::Printf(TEXT("rep=%d"), CR.Reputation)); }
		}
		GcCheck(C.Reputation > 0 && FString(ShanhaiCareer::ReputationTierName(C.Reputation)) != TEXT("新锐") && FString(ShanhaiCareer::LevelTitle(C.Level)) != TEXT("新锐车队"), TEXT("reputation + level title + credit tier helpers"), FString::Printf(TEXT("rep=%d (%s) lv=%d (%s)"), C.Reputation, ShanhaiCareer::ReputationTierName(C.Reputation), C.Level, ShanhaiCareer::LevelTitle(C.Level)));
		GcCheck(FString(ShanhaiCareer::CreditTierName(600)) == TEXT("良好") && FString(ShanhaiCareer::CreditTierName(700)) == TEXT("优良") && FString(ShanhaiCareer::CreditTierName(800)) == TEXT("卓越"), TEXT("credit tier names 良好/优良/卓越"));

		// ---- v4 save / load round-trip for all business fields ----
		{
			const bool bSaved = ShanhaiCareer::Save(Dir, C);
			ShanhaiCareer::FLoadReport Rep;
			const FShanhaiCareer C2 = ShanhaiCareer::LoadOrMigrate(Dir, 0, 0, 0, 0.f, 0.f, &Rep);
			const bool bEq = C2.Money == C.Money && C2.OwnedTrucks == C.OwnedTrucks && C2.CurrentTruck == C.CurrentTruck && C2.GaragesV4 == C.GaragesV4 && C2.HiredDrivers == C.HiredDrivers && C2.DriverPosts == C.DriverPosts
				&& C2.LoanBalance == C.LoanBalance && C2.CreditScore == C.CreditScore && C2.Reputation == C.Reputation && C2.Achievements.Num() == C.Achievements.Num() && C2.Trucks.Num() == C.OwnedTrucks.Num() && C2.Garages.Num() == 3 && C2.Drivers.Num() == 5;
			GcCheck(bSaved && bEq, TEXT("v4 save/load round-trip: trucks/garages/drivers/loan/credit/reputation/achievements identical"), FString::Printf(TEXT("saved=%d money=%d/%d trucks=%d/%d garages=%d drivers=%d"), bSaved ? 1 : 0, C2.Money, C.Money, C2.OwnedTrucks.Num(), C.OwnedTrucks.Num(), C2.GaragesV4.Num(), C2.HiredDrivers.Num()));
		}
		GcNote(FString::Printf(TEXT("final: money=%d lv=%d trucks=%d garages=%d drivers=%d rep=%d ach=%d/%d"), C.Money, C.Level, C.OwnedTrucks.Num(), C.GaragesV4.Num(), C.HiredDrivers.Num(), C.Reputation, C.Achievements.Num(), ShanhaiCareer::Achievements().Num()));
		OutRich = C;
	}
}

// =========================================================================================================================
//  Page entry points + multi-stop state machine
// =========================================================================================================================

void AShanhaiGameMode::EnterMarket(int32 Tab)
{
	ShanhaiMarket::EnsureFresh(Career, 0);
	State = EShanhaiState::Market;
	Ui.MarketTab = FMath::Clamp(Tab, 0, 2);
	Ui.MarketSel = 0; Ui.MarketScroll = 0;
	Ui.MarketCity = 0; Ui.MarketCargo = 0; Ui.MarketSort = 0; Ui.MarketMaxOnly = 0;
	if (PC) { PC->bShowMouseCursor = true; }
	bSettingsOpen = false;
	if (!bAutoQuit && SndClick) UGameplayStatics::PlaySound2D(this, SndClick, 0.30f * MasterVolume, 1.08f);
	UE_LOG(LogTemp, Display, TEXT("[GC] EnterMarket tab=%d day=%d refresh=%d churn=%d offers=%d"), Ui.MarketTab, Career.MarketDay, Career.MarketRefresh, Career.MarketChurn, ShanhaiMarket::MarketOffers(Career).Num());
}

void AShanhaiGameMode::EnterExplore(int32 Tab)
{
	State = EShanhaiState::Explore;
	Ui.ExploreTab = FMath::Clamp(Tab, 0, 1);
	Ui.ExploreSel = 0; Ui.ExploreScroll = 0;
	if (PC) { PC->bShowMouseCursor = true; }
	bSettingsOpen = false;
	if (!bAutoQuit && SndClick) UGameplayStatics::PlaySound2D(this, SndClick, 0.30f * MasterVolume, 1.08f);
	UE_LOG(LogTemp, Display, TEXT("[GC] EnterExplore tab=%d visited=%d landmarks=%d pct=%d/%d/%d"), Ui.ExploreTab, ShanhaiExplore::VisitedCount(Career), Career.LandmarksFound.Num(),
		ShanhaiExplore::ExplorationPct(Career, TEXT("chongqing")), ShanhaiExplore::ExplorationPct(Career, TEXT("xian")), ShanhaiExplore::ExplorationPct(Career, TEXT("chengdu")));
}

void AShanhaiGameMode::EnterGarageOps(int32 CityIdx)
{
	State = EShanhaiState::GarageOps;
	Ui.GarageCity = FMath::Clamp(CityIdx, 0, 2);
	Ui.GarageOpsSel = Ui.GarageCity;
	if (PC) { PC->bShowMouseCursor = true; }
	bSettingsOpen = false;
	if (!bAutoQuit && SndClick) UGameplayStatics::PlaySound2D(this, SndClick, 0.30f * MasterVolume, 1.08f);
	UE_LOG(LogTemp, Display, TEXT("[GC] EnterGarageOps city=%d money=%d trucks=%d garages=%d drivers=%d"), Ui.GarageCity, Career.Money, Career.OwnedTrucks.Num(), Career.GaragesV4.Num(), Career.HiredDrivers.Num());
}

void AShanhaiGameMode::CloseGameplayPage()
{
	// back to the hub (garage board) — the world/menu backdrop stays as-is (no scene rebuild).
	State = EShanhaiState::Garage;
	if (bWorldMode)
	{
		if (!bAutoQuit && SndClick) UGameplayStatics::PlaySound2D(this, SndClick, 0.28f * MasterVolume, 0.94f);
		return;
	}
	ReturnToMenu();
}

void AShanhaiGameMode::ApplyGarageAction(int32 Index)
{
	const TArray<ShanhaiGameplayUi::FGarageAction> Acts = ShanhaiGameplayUi::BuildGarageActions(Career);
	if (!Acts.IsValidIndex(Index)) { return; }
	const ShanhaiGameplayUi::FGarageAction A = Acts[Index];
	ShanhaiCareer::FBusinessResult R;
	if (A.Kind == 0)
	{
		R = ShanhaiCareer::BuyOrUpgradeGarage(Career, A.Target);
		Ui.GarageCity = FMath::Clamp(ShanhaiCareer::GarageCatalog().IndexOfByPredicate([&A](const ShanhaiCareer::FShanhaiGarageDef& G) { return G.CityId == A.Target; }), 0, 2);
	}
	else if (A.Kind == 1)
	{
		R = Career.OwnedTrucks.Contains(A.Target) ? ShanhaiCareer::SelectTruck(Career, A.Target) : ShanhaiCareer::BuyTruck(Career, A.Target);
	}
	else if (A.Kind == 2)
	{
		if (Career.HiredDrivers.Contains(A.Target))
		{
			// cycle post: chongqing -> xian (owned) -> chengdu (owned) -> corridor
			TArray<FString> Posts;
			if (ShanhaiCareer::GarageLevel(Career, TEXT("chongqing")) > 0) Posts.Add(TEXT("chongqing"));
			if (ShanhaiCareer::GarageLevel(Career, TEXT("xian")) > 0) Posts.Add(TEXT("xian"));
			if (ShanhaiCareer::GarageLevel(Career, TEXT("chengdu")) > 0) Posts.Add(TEXT("chengdu"));
			Posts.Add(TEXT("corridor"));
			const FString Cur = ShanhaiCareer::DriverPost(Career, A.Target);
			const int32 CurIdx = Posts.IndexOfByKey(Cur);
			R = ShanhaiCareer::AssignDriver(Career, A.Target, Posts[(CurIdx + 1 + Posts.Num()) % Posts.Num()]);
		}
		else
		{
			R = ShanhaiCareer::HireDriver(Career, A.Target);
		}
	}
	else if (A.Kind == 3) { R = ShanhaiCareer::Borrow(Career, 5000); }
	else { R = ShanhaiCareer::Repay(Career, 5000); }

	if (R.bOk)
	{
		Money = Career.Money;
		SaveCareer(TEXT("garage_ops"));
		if (!bAutoQuit && SndClick) UGameplayStatics::PlaySound2D(this, SndClick, 0.36f * MasterVolume, 1.12f);
		ShowToast(R.Msg, R.NewAchievements.Num() > 0 ? FString::Printf(TEXT("成就解锁 · %s"), *R.NewAchievements[0]) : FString::Printf(TEXT("资金 ¥%s  ·  信用 %d"), *ShanhaiGameplayUi::Money(Career.Money), Career.CreditScore), GcAmber, 2.8f);
		UE_LOG(LogTemp, Display, TEXT("[GC] GarageAction kind=%d target=%s ok cost=%d | %s"), A.Kind, *A.Target, R.Cost, *R.Msg);
	}
	else
	{
		ShowToast(TEXT("操作未完成"), R.Msg, GcAmber, 2.4f);
		UE_LOG(LogTemp, Display, TEXT("[GC] GarageAction kind=%d target=%s rejected: %s"), A.Kind, *A.Target, *R.Msg);
	}
}

void AShanhaiGameMode::BeginMultiStop(const FShanhaiContractDef& D)
{
	ActiveContractDef = D;
	MultiNextStop = 0;
	bMultiStop = D.Stops.Num() >= 1;
	MultiStopS.Reset();
	bMultiStopAllDone = false;
	if (!bMultiStop) { return; }
	const float Lo = Truck.StartS;
	const float Hi = FMath::Max(Truck.StartS + 10.f, Truck.DropS);
	int32 Matched = 0;
	for (int32 i = 0; i < D.Stops.Num(); ++i)
	{
		float S = -1.f;
		for (const FShanhaiWorldPoi& P : WorldRt.Pois) { if (P.Id == D.Stops[i].PoiId) { S = P.CompS; break; } }
		if (S >= 0.f) Matched++;
		else
		{
			static const float F3[3] = { 0.03f, 0.50f, 0.95f };
			static const float F2[2] = { 0.03f, 0.95f };
			const float F = D.Stops.Num() >= 3 ? F3[FMath::Clamp(i, 0, 2)] : (D.Stops.Num() == 2 ? F2[FMath::Clamp(i, 0, 1)] : 0.95f);
			S = Lo + F * (Hi - Lo);
		}
		MultiStopS.Add(S);
	}
	MultiStopRadius = 11.f;
	UE_LOG(LogTemp, Display, TEXT("[GC] BeginMultiStop contract=%s stops=%d matchedPois=%d S=[%s] startS=%.1f dropS=%.1f"), *D.Id, D.Stops.Num(), Matched, *FString::JoinBy(MultiStopS, TEXT(","), [](float V) { return FString::Printf(TEXT("%.1f"), V); }), Lo, Hi);
}

bool AShanhaiGameMode::TryInteractStop()
{
	if (!bMultiStop || State != EShanhaiState::Playing || !ActiveContractDef.Stops.IsValidIndex(MultiNextStop)) { return false; }
	const int32 k = MultiNextStop;
	const float Dist = FMath::Abs(Truck.S - MultiStopS[k]);
	const bool bInZone = Dist <= MultiStopRadius && Truck.Speed <= 1.8f;
	if (!bInZone)
	{
		ShowToast(TEXT("未到停靠圈"), FString::Printf(TEXT("请低速驶入 %s %s · 距离 %.0f m%s"), *ShanhaiGameplayUi::StopBadge(k), *ActiveContractDef.Stops[k].Name, Dist, Truck.Speed > 1.8f ? TEXT(" · 请先减速") : TEXT("")), GcAmber, 2.2f);
		UE_LOG(LogTemp, Display, TEXT("[GC] StopInteract REJECTED k=%d dist=%.1f speed=%.2f (need <=%.0fm and <=1.8m/s)"), k, Dist, Truck.Speed, MultiStopRadius);
		return true; // E is owned by the multi-stop flow once a multi-stop contract is active
	}
	const FString Verb = ShanhaiGameplayUi::ActionVerb(ActiveContractDef.Stops[k].Action);
	// mark the stop as visited (exploration); new discoveries are counted for the result page
	{
		const FString City = ShanhaiExplore::CityOfPoi(ActiveContractDef.Stops[k].PoiId);
		TArray<FString> NewAch;
		if (ShanhaiCareer::NotifyStop(Career, City.IsEmpty() ? ActiveContractDef.CityId : City, ActiveContractDef.Stops[k].PoiId, &NewAch))
		{
			MultiDiscoveries++;
			SaveCareer(TEXT("multistop_stop"));
		}
	}
	MultiNextStop++;
	UE_LOG(LogTemp, Display, TEXT("[GC] Stop %d/%d DONE action=%s poi=%s name=%s | next=%d cargo=%.0f hits=%d elapsed=%.1f"), k + 1, ActiveContractDef.Stops.Num(), *Verb, *ActiveContractDef.Stops[k].PoiId, *ActiveContractDef.Stops[k].Name, MultiNextStop, Truck.CargoIntegrity, Truck.Hits, Truck.Elapsed);
	if (MultiNextStop >= ActiveContractDef.Stops.Num())
	{
		bMultiStopAllDone = true;
		FinishRun();
		return true;
	}
	ShowToast(FString::Printf(TEXT("%s 完成 · %s"), *ShanhaiGameplayUi::StopBadge(k), *ActiveContractDef.Stops[k].Name),
		FString::Printf(TEXT("下一站 %s %s · %s"), *ShanhaiGameplayUi::StopBadge(MultiNextStop), *ShanhaiGameplayUi::ActionVerb(ActiveContractDef.Stops[MultiNextStop].Action), *ActiveContractDef.Stops[MultiNextStop].Name), GcAmber, 2.6f);
	if (!bAutoQuit && SndClick) UGameplayStatics::PlaySound2D(this, SndClick, 0.42f * MasterVolume, 1.1f);
	return true;
}

void AShanhaiGameMode::UpdateMultiStopHud()
{
	FShanhaiUi& U = Ui;
	U.bHudMultiStop = bMultiStop && ActiveContractDef.Stops.Num() > 0 && (State == EShanhaiState::Playing || State == EShanhaiState::Paused);
	U.HudStops.Reset();
	U.HudStopNext = MultiNextStop;
	U.HudStopTotal = bMultiStop ? ActiveContractDef.Stops.Num() : 0;
	U.bHudStopReady = false;
	U.HudStopAction.Reset();
	U.HudNextStop.Reset();
	U.HudMultiLine.Reset();
	if (!bMultiStop || ActiveContractDef.Stops.Num() == 0) { return; }
	int32 Weight = 0;
	for (int32 i = 0; i < ActiveContractDef.Stops.Num(); ++i)
	{
		Weight += FMath::Clamp(ActiveContractDef.Stops[i].RewardWeight, 0, 3);
		const int32 St = i < MultiNextStop ? 1 : (i == MultiNextStop ? 2 : 0);
		U.HudStops.Add(FString::Printf(TEXT("%s|%s|%s|%d"), *ShanhaiGameplayUi::StopBadge(i), *ShanhaiGameplayUi::ActionVerbShort(ActiveContractDef.Stops[i].Action), *ActiveContractDef.Stops[i].Name, St));
	}
	const int32 Bonus = ActiveContractDef.Stops.Num() >= 2 ? FMath::RoundToInt(0.03f * (float)ActiveContractDef.BaseReward * (float)Weight) : 0;
	U.HudMultiLine = FString::Printf(TEXT("站点 %d / %d  ·  多站奖励 +¥%d"), FMath::Min(MultiNextStop, ActiveContractDef.Stops.Num()), ActiveContractDef.Stops.Num(), Bonus);
	if (ActiveContractDef.Stops.IsValidIndex(MultiNextStop) && State == EShanhaiState::Playing && MultiStopS.IsValidIndex(MultiNextStop))
	{
		const int32 k = MultiNextStop;
		const float Dist = FMath::Abs(Truck.S - MultiStopS[k]);
		const bool bSlow = Truck.Speed <= 1.8f;
		U.bHudStopReady = Dist <= MultiStopRadius && bSlow;
		if (U.bHudStopReady) { U.HudStopAction = FString::Printf(TEXT("E %s · %s"), *ShanhaiGameplayUi::ActionVerb(ActiveContractDef.Stops[k].Action), *ActiveContractDef.Stops[k].Name); }
		U.HudNextStop = FString::Printf(TEXT("下一站 %s %s · %s · 距离 %.0f m%s"), *ShanhaiGameplayUi::StopBadge(k), *ShanhaiGameplayUi::ActionVerb(ActiveContractDef.Stops[k].Action), *ActiveContractDef.Stops[k].Name, Dist, bSlow ? TEXT("") : TEXT(" · 请减速"));
	}
	else if (MultiNextStop >= ActiveContractDef.Stops.Num())
	{
		U.HudNextStop = TEXT("全部站点已完成");
	}
}

// =========================================================================================================================
//  Gameplay page input (mouse + keyboard). Called from ReadInput() at the top when a gameplay page is open.
// =========================================================================================================================
bool AShanhaiGameMode::ReadInputGameplay()
{
	if (!PC) { return false; }
	const bool bMarket = State == EShanhaiState::Market;
	const bool bExplore = State == EShanhaiState::Explore;
	const bool bOps = State == EShanhaiState::GarageOps;
	if (!bMarket && !bExplore && !bOps) { return false; }
	if (PC->WasInputKeyJustPressed(EKeys::Escape)) { CloseGameplayPage(); return true; }
	float MX = 0.f, MY = 0.f;
	PC->GetMousePosition(MX, MY);
	MousePos = FVector2D(MX, MY);
	const bool bMouseClick = PC->WasInputKeyJustPressed(EKeys::LeftMouseButton);
	int32 VX = 0, VY = 0; PC->GetViewportSize(VX, VY);
	const ShanhaiUi::FLayout L((float)VX, (float)VY);
	const FVector2D D = L.ToDesign(MX, MY);
	const bool bUp = PC->WasInputKeyJustPressed(EKeys::W) || PC->WasInputKeyJustPressed(EKeys::Up);
	const bool bDown = PC->IsInputKeyDown(EKeys::S) || PC->IsInputKeyDown(EKeys::Down);
	const bool bDownEdge = PC->WasInputKeyJustPressed(EKeys::S) || PC->WasInputKeyJustPressed(EKeys::Down);
	const bool bLeft = PC->WasInputKeyJustPressed(EKeys::A) || PC->WasInputKeyJustPressed(EKeys::Left);
	const bool bRight = PC->WasInputKeyJustPressed(EKeys::D) || PC->WasInputKeyJustPressed(EKeys::Right);
	(void)bDown;
	const bool bEnter = PC->WasInputKeyJustPressed(EKeys::Enter) || PC->WasInputKeyJustPressed(EKeys::SpaceBar);
	const bool bTab = PC->WasInputKeyJustPressed(EKeys::Tab);

	auto Click = [&D](float X, float Y, float W, float H) { return D.X >= X && D.X <= X + W && D.Y >= Y && D.Y <= Y + H; };

	if (bMarket)
	{
		const int32 Total = ShanhaiGameplayUi::TabTotal(Career, Ui.MarketTab);
		auto ListNow = [&]() { return ShanhaiGameplayUi::BuildTabList(Career, Ui.MarketTab, Ui.MarketCity, Ui.MarketCargo, Ui.MarketSort, Ui.MarketMaxOnly != 0); };
		TArray<FMarketOffer> List = ListNow();
		// tabs
		if (bTab) { Ui.MarketTab = (Ui.MarketTab + 1) % 3; Ui.MarketSel = 0; Ui.MarketScroll = 0; List = ListNow(); }
		for (int32 t = 0; t < 3; ++t) { if (bMouseClick && Click(84.f + t * 208.f, 106.f, 196.f, 40.f)) { Ui.MarketTab = t; Ui.MarketSel = 0; Ui.MarketScroll = 0; List = ListNow(); } }
		// filters (market + featured tabs)
		if (Ui.MarketTab != 1)
		{
			for (int32 c = 0; c < 5; ++c) { if (bMouseClick && Click(84.f + c * 86.f, 162.f, 80.f, 30.f)) { Ui.MarketCity = c; Ui.MarketSel = 0; Ui.MarketScroll = 0; List = ListNow(); } }
			if (bMouseClick && Click(520.f, 162.f, 150.f, 30.f)) { Ui.MarketCargo = (Ui.MarketCargo + 1) % 13; Ui.MarketSel = 0; Ui.MarketScroll = 0; List = ListNow(); }
			if (bMouseClick && Click(680.f, 162.f, 130.f, 30.f)) { Ui.MarketSort = (Ui.MarketSort + 1) % 4; Ui.MarketSel = 0; Ui.MarketScroll = 0; List = ListNow(); }
			if (bMouseClick && Click(820.f, 162.f, 110.f, 30.f)) { Ui.MarketMaxOnly = Ui.MarketMaxOnly ? 0 : 1; Ui.MarketSel = 0; Ui.MarketScroll = 0; List = ListNow(); }
			if (bLeft) { Ui.MarketCity = (Ui.MarketCity + 4) % 5; Ui.MarketSel = 0; Ui.MarketScroll = 0; List = ListNow(); }
			if (bRight) { Ui.MarketCity = (Ui.MarketCity + 1) % 5; Ui.MarketSel = 0; Ui.MarketScroll = 0; List = ListNow(); }
			if (PC->WasInputKeyJustPressed(EKeys::Z)) { Ui.MarketCargo = (Ui.MarketCargo + 12) % 13; Ui.MarketSel = 0; Ui.MarketScroll = 0; List = ListNow(); }
			if (PC->WasInputKeyJustPressed(EKeys::X)) { Ui.MarketCargo = (Ui.MarketCargo + 1) % 13; Ui.MarketSel = 0; Ui.MarketScroll = 0; List = ListNow(); }
			if (PC->WasInputKeyJustPressed(EKeys::F)) { Ui.MarketSort = (Ui.MarketSort + 1) % 4; Ui.MarketSel = 0; Ui.MarketScroll = 0; List = ListNow(); }
			if (PC->WasInputKeyJustPressed(EKeys::M)) { Ui.MarketMaxOnly = Ui.MarketMaxOnly ? 0 : 1; Ui.MarketSel = 0; Ui.MarketScroll = 0; List = ListNow(); }
		}
		const int32 N = List.Num();
		if (N <= 0) { Ui.MarketSel = 0; Ui.MarketScroll = 0; }
		else
		{
			if (bUp) Ui.MarketSel = (Ui.MarketSel + N - 1) % N;
			if (bDownEdge) Ui.MarketSel = (Ui.MarketSel + 1) % N;
			if (bMouseClick)
			{
				for (int32 r = 0; r < ShanhaiGameplayUi::MarketRowsVisible; ++r)
				{
					const int32 i = Ui.MarketScroll + r;
					if (i < N && Click(ShanhaiGameplayUi::MarketListX, ShanhaiGameplayUi::MarketRowTop + r * ShanhaiGameplayUi::MarketRowStep, ShanhaiGameplayUi::MarketListW, ShanhaiGameplayUi::MarketRowH)) { Ui.MarketSel = i; }
				}
			}
			Ui.MarketSel = FMath::Clamp(Ui.MarketSel, 0, N - 1);
			Ui.MarketScroll = FMath::Clamp(Ui.MarketScroll, 0, FMath::Max(0, N - ShanhaiGameplayUi::MarketRowsVisible));
			if (Ui.MarketSel < Ui.MarketScroll) Ui.MarketScroll = Ui.MarketSel;
			if (Ui.MarketSel >= Ui.MarketScroll + ShanhaiGameplayUi::MarketRowsVisible) Ui.MarketScroll = Ui.MarketSel - ShanhaiGameplayUi::MarketRowsVisible + 1;
			const bool bAcceptClick = bMouseClick && Click(ShanhaiGameplayUi::MarketDetailX + 18.f, 764.f, ShanhaiGameplayUi::MarketDetailW - 36.f, 44.f);
			if ((bEnter || bAcceptClick) && List.IsValidIndex(Ui.MarketSel))
			{
				const FString Id = List[Ui.MarketSel].Def.Id;
				FString Why;
				if (!ShanhaiCareer::CanTakeContract(Career, List[Ui.MarketSel].Def, &Why)) { ShowToast(TEXT("暂不可接单"), Why, GcAmber, 2.4f); }
				else { StartContract(Id); }
			}
			if (Ui.MarketTab == 1 && bMouseClick) { /* row click already selects; Enter accepts */ }
		}
		return true;
	}

	if (bExplore)
	{
		if (bTab || PC->WasInputKeyJustPressed(EKeys::T)) { Ui.ExploreTab = (Ui.ExploreTab + 1) % 2; Ui.ExploreScroll = 0; }
		if (bMouseClick && Click(84.f, 106.f, 180.f, 40.f)) Ui.ExploreTab = 0;
		if (bMouseClick && Click(272.f, 106.f, 196.f, 40.f)) Ui.ExploreTab = 1;
		if (Ui.ExploreTab == 0)
		{
			if (bLeft) Ui.ExploreSel = (Ui.ExploreSel + 2) % 3;
			if (bRight) Ui.ExploreSel = (Ui.ExploreSel + 1) % 3;
			for (int32 i = 0; i < 3; ++i) { if (bMouseClick && Click(84.f + i * 416.f, 160.f, 392.f, 596.f)) Ui.ExploreSel = i; }
		}
		else
		{
			const int32 MaxScroll = FMath::Max(0, 12 - ShanhaiGameplayUi::AchVisibleRows);
			if (bUp) Ui.ExploreScroll = FMath::Clamp(Ui.ExploreScroll - 1, 0, MaxScroll);
			if (bDownEdge) Ui.ExploreScroll = FMath::Clamp(Ui.ExploreScroll + 1, 0, MaxScroll);
		}
		return true;
	}

	// ---- garage ops ----
	{
		const int32 Sel = FMath::Clamp(Ui.GarageOpsSel, 0, ShanhaiGameplayUi::GarageActionCount - 1);
		if (bUp) Ui.GarageOpsSel = (Sel + ShanhaiGameplayUi::GarageActionCount - 1) % ShanhaiGameplayUi::GarageActionCount;
		if (bDownEdge) Ui.GarageOpsSel = (Sel + 1) % ShanhaiGameplayUi::GarageActionCount;
		if (bLeft) { Ui.GarageCity = (Ui.GarageCity + 2) % 3; Ui.GarageOpsSel = Ui.GarageCity; }
		if (bRight) { Ui.GarageCity = (Ui.GarageCity + 1) % 3; Ui.GarageOpsSel = Ui.GarageCity; }
		if (PC->WasInputKeyJustPressed(EKeys::Q)) Ui.GarageOpsSel = 3 + ((FMath::Clamp(Ui.GarageOpsSel, 3, 6) - 3 + 3) % 4);
		if (PC->WasInputKeyJustPressed(EKeys::E)) Ui.GarageOpsSel = 3 + ((FMath::Clamp(Ui.GarageOpsSel, 3, 6) - 3 + 1) % 4);
		if (PC->WasInputKeyJustPressed(EKeys::Z)) Ui.GarageOpsSel = 7 + ((FMath::Clamp(Ui.GarageOpsSel, 7, 12) - 7 + 5) % 6);
		if (PC->WasInputKeyJustPressed(EKeys::X)) Ui.GarageOpsSel = 7 + ((FMath::Clamp(Ui.GarageOpsSel, 7, 12) - 7 + 1) % 6);
		if (PC->WasInputKeyJustPressed(EKeys::B)) { Ui.GarageOpsSel = 13; ApplyGarageAction(13); }
		if (PC->WasInputKeyJustPressed(EKeys::P)) { Ui.GarageOpsSel = 14; ApplyGarageAction(14); }
		// mouse: garage cards (left), truck cards (right top), driver rows (right bottom), finance buttons
		if (bMouseClick)
		{
			for (int32 i = 0; i < 3; ++i) { if (Click(84.f, 158.f + i * 134.f, 600.f, 122.f)) { Ui.GarageCity = i; Ui.GarageOpsSel = i; if (D.X >= 524.f) ApplyGarageAction(i); return true; } }
			for (int32 i = 0; i < 4; ++i) { if (Click(700.f, 158.f + i * 82.f, 656.f, 74.f)) { Ui.GarageOpsSel = 3 + i; if (D.X >= 1220.f) ApplyGarageAction(3 + i); return true; } }
			for (int32 i = 0; i < 6; ++i) { if (Click(700.f, 498.f + i * 54.f, 656.f, 48.f)) { Ui.GarageOpsSel = 7 + i; if (D.X >= 1220.f) ApplyGarageAction(7 + i); return true; } }
			if (Click(100.f, 800.f, 252.f, 36.f)) { Ui.GarageOpsSel = 13; ApplyGarageAction(13); return true; }
			if (Click(364.f, 800.f, 252.f, 36.f)) { Ui.GarageOpsSel = 14; ApplyGarageAction(14); return true; }
		}
		if (bEnter) ApplyGarageAction(Ui.GarageOpsSel);
		return true;
	}
}

// =========================================================================================================================
//  Auto scripts: market / explore / career / multistop
// =========================================================================================================================

bool AShanhaiGameMode::IsGameplayAutoScript(const FString& Name) const
{
	return Name == TEXT("market") || Name == TEXT("explore") || Name == TEXT("career") || Name == TEXT("multistop");
}

void AShanhaiGameMode::UpdateAutoGameplay(float Dt)
{
	(void)Dt;
	if (AutoName == TEXT("market"))
	{
		switch (AutoStep)
		{
		case 0:
			GcBegin(TEXT("market"));
			GcMarketChecks();
			ShanhaiMarket::SetDateOverride(20261222);
			Career = ShanhaiCareer::Defaults();
			ShanhaiMarket::EnsureFresh(Career, FDateTime::UtcNow().ToUnixTimestamp());
			SaveCareer(TEXT("gc_market_show"));
			EnterMarket(0); AutoWait = 1.1f; AutoStep = 1; break;
		case 1: TakeShot(TEXT("ue-gc-market-01-list.png")); AutoWait = 0.5f; AutoStep = 2; break;
		case 2: EnterMarket(1); AutoWait = 0.9f; AutoStep = 3; break;
		case 3: TakeShot(TEXT("ue-gc-market-02-daily.png")); AutoWait = 0.5f; AutoStep = 4; break;
		case 4: EnterMarket(2); AutoWait = 0.9f; AutoStep = 5; break;
		case 5: TakeShot(TEXT("ue-gc-market-03-featured.png")); AutoWait = 0.5f; AutoStep = 6; break;
		case 6: EnterMarket(0); Ui.MarketCity = 3; Ui.MarketSort = 1; Ui.MarketSel = 0; Ui.MarketScroll = 0; AutoWait = 0.9f; AutoStep = 7; break;
		case 7: TakeShot(TEXT("ue-gc-market-04-filter-chengdu.png")); AutoWait = 0.5f; AutoStep = 8; break;
		case 8:
		{
			EnterMarket(1);
			const TArray<FMarketOffer> DO = ShanhaiMarket::DailyOffers(Career, ShanhaiMarket::TodayKey());
			const ShanhaiCareer::FRunOutcome Out = GcSimRun(Career, DO[0].Def.Id);
			SaveCareer(TEXT("gc_market_daily1"));
			GcCheck(Out.bDaily && Out.DailyBonus == DO[0].Def.BonusReward && Out.DailyDoneCount == 1, TEXT("market script: first daily completed -> 1/3, daily bonus paid"), FString::Printf(TEXT("dailyBonus=%d done=%d reward=%d"), Out.DailyBonus, Out.DailyDoneCount, Out.Reward));
			AutoWait = 1.0f; AutoStep = 9; break;
		}
		case 9: TakeShot(TEXT("ue-gc-market-05-daily-progress.png")); AutoWait = 0.5f; AutoStep = 10; break;
		default:
			GcEnd();
			ShanhaiMarket::SetDateOverride(0);
			FPlatformMisc::RequestExit(false);
			break;
		}
		return;
	}

	if (AutoName == TEXT("explore"))
	{
		switch (AutoStep)
		{
		case 0:
		{
			GcBegin(TEXT("explore"));
			FShanhaiCareer Rich;
			GcExploreChecks(Rich);
			Career = Rich;
			ShanhaiMarket::SetDateOverride(20261222);
			SaveCareer(TEXT("gc_explore_show"));
			EnterExplore(0); AutoWait = 1.1f; AutoStep = 1; break;
		}
		case 1: TakeShot(TEXT("ue-gc-explore-01-citycards.png")); AutoWait = 0.5f; AutoStep = 2; break;
		case 2: EnterExplore(1); AutoWait = 0.9f; AutoStep = 3; break;
		case 3: TakeShot(TEXT("ue-gc-explore-02-achievements.png")); Ui.ExploreScroll = 5; AutoWait = 0.7f; AutoStep = 4; break;
		case 4: TakeShot(TEXT("ue-gc-explore-03-achievements-scrolled.png")); AutoWait = 0.5f; AutoStep = 5; break;
		case 5: EnterExplore(0); Ui.ExploreSel = 2; AutoWait = 0.9f; AutoStep = 6; break;
		case 6: TakeShot(TEXT("ue-gc-explore-04-citycards-chengdu.png")); AutoWait = 0.5f; AutoStep = 7; break;
		default:
			GcEnd();
			ShanhaiMarket::SetDateOverride(0);
			FPlatformMisc::RequestExit(false);
			break;
		}
		return;
	}

	if (AutoName == TEXT("career"))
	{
		switch (AutoStep)
		{
		case 0:
		{
			GcBegin(TEXT("career"));
			FShanhaiCareer Rich;
			GcCareerChecks(Rich);
			Career = Rich;
			ShanhaiMarket::SetDateOverride(20261222);
			SaveCareer(TEXT("gc_career_show"));
			EnterGarageOps(0); AutoWait = 1.1f; AutoStep = 1; break;
		}
		case 1: TakeShot(TEXT("ue-gc-career-01-garageops.png")); Ui.GarageCity = 1; Ui.GarageOpsSel = 3; AutoWait = 0.8f; AutoStep = 2; break;
		case 2: TakeShot(TEXT("ue-gc-career-02-garage-xian-trucks.png")); Ui.GarageCity = 2; Ui.GarageOpsSel = 9; AutoWait = 0.8f; AutoStep = 3; break;
		case 3: TakeShot(TEXT("ue-gc-career-03-garage-chengdu-drivers.png")); Ui.GarageCity = 0; Ui.GarageOpsSel = 13; AutoWait = 0.8f; AutoStep = 4; break;
		case 4: TakeShot(TEXT("ue-gc-career-04-finance.png")); AutoWait = 0.5f; AutoStep = 5; break;
		default:
			GcEnd();
			ShanhaiMarket::SetDateOverride(0);
			FPlatformMisc::RequestExit(false);
			break;
		}
		return;
	}

	if (AutoName == TEXT("multistop"))
	{
		switch (AutoStep)
		{
		case 0:
			GcBegin(TEXT("multistop"));
			ShanhaiMarket::SetDateOverride(20261222);
			Career = ShanhaiCareer::Defaults();
			ShanhaiMarket::EnsureFresh(Career, 1766332800);
			Career.Level = 3; // Lv2 featured + Lv3 corridor/dynamic content; sh_light handles every stop of feat_cq_hyd_night (8.4t)
			SaveCareer(TEXT("gc_multistop_init"));
			EnterWorldCity(TEXT("chongqing"));
			AutoWait = 3.2f; AutoStep = 1; break;
		case 1:
		{
			GcCheck(State == EShanhaiState::Playing && bWorldMode && WorldRt.Pois.Num() > 0, TEXT("world city session is live"), FString::Printf(TEXT("state=%d pois=%d"), (int32)State, WorldRt.Pois.Num()));
			StartContract(TEXT("feat_cq_hyd_night"));
			GcCheck(bMultiStop && MultiStopS.Num() == 3 && ActiveContractDef.Stops.Num() == 3 && ActiveContractDef.Id == TEXT("feat_cq_hyd_night") && Career.ActiveContract == TEXT("feat_cq_hyd_night"), TEXT("StartContract resolves the 3-stop featured contract -> multi-stop active"), FString::Printf(TEXT("multi=%d stops=%d S=%d"), bMultiStop ? 1 : 0, ActiveContractDef.Stops.Num(), MultiStopS.Num()));
			GcCheck(State == EShanhaiState::Playing && Truck.CargoIntegrity == 100.f && Truck.Hits == 0, TEXT("StartContract enters the chongqing world session at full cargo"));
			WorldPlaceTruck(MultiStopS[0], 1.85f, 0.f);
			AutoWait = 0.6f; AutoStep = 2; break;
		}
		case 2:
			UpdateMultiStopHud();
			GcCheck(Ui.HudStops.Num() == 3 && Ui.HudStopNext == 0 && Ui.bHudStopReady && Ui.HudStopAction.Contains(TEXT("取货")), TEXT("HUD stop ① in circle+slow -> ready, action = E 取货"), FString::Printf(TEXT("ready=%d action=%s"), Ui.bHudStopReady ? 1 : 0, *Ui.HudStopAction));
			TakeShot(TEXT("ue-gc-multistop-01-stop1-ready.png")); AutoWait = 0.6f; AutoStep = 3; break;
		case 3:
		{
			// out-of-circle / high-speed / out-of-order E must all be rejected
			WorldPlaceTruck(MultiStopS[0] + 80.f, 1.85f, 0.f);
			TryInteractStop();
			GcCheck(MultiNextStop == 0, TEXT("E outside the stop circle is rejected (still at stop ①)"), FString::Printf(TEXT("next=%d"), MultiNextStop));
			WorldPlaceTruck(MultiStopS[0], 1.85f, 6.f);
			TryInteractStop();
			GcCheck(MultiNextStop == 0, TEXT("E at high speed (6 m/s) is rejected (must be <=1.8 m/s)"), FString::Printf(TEXT("next=%d"), MultiNextStop));
			WorldPlaceTruck(MultiStopS[2], 1.85f, 0.f);
			TryInteractStop();
			GcCheck(MultiNextStop == 0, TEXT("E at a later stop is rejected (out-of-order)"), FString::Printf(TEXT("next=%d"), MultiNextStop));
			// correct: stop ① pickup at low speed inside the circle
			WorldPlaceTruck(MultiStopS[0], 1.85f, 0.f);
			TryInteractStop();
			GcCheck(MultiNextStop == 1 && State == EShanhaiState::Playing, TEXT("E at stop ① (pickup) -> next stop index 1, no settlement yet"), FString::Printf(TEXT("next=%d state=%d"), MultiNextStop, (int32)State));
			AutoWait = 0.7f; AutoStep = 4; break;
		}
		case 4:
			TakeShot(TEXT("ue-gc-multistop-02-stop1-done.png"));
			WorldPlaceTruck(MultiStopS[1], 1.85f, 0.f);
			AutoWait = 0.6f; AutoStep = 5; break;
		case 5:
			UpdateMultiStopHud();
			GcCheck(Ui.HudStopNext == 1 && Ui.bHudStopReady && Ui.HudStopAction.Contains(TEXT("中转")), TEXT("HUD stop ② in circle -> ready, action = E 中转"), FString::Printf(TEXT("ready=%d action=%s"), Ui.bHudStopReady ? 1 : 0, *Ui.HudStopAction));
			TakeShot(TEXT("ue-gc-multistop-03-stop2-ready.png")); AutoWait = 0.6f; AutoStep = 6; break;
		case 6:
			Truck.CargoIntegrity = 97.f; // partial damage must survive across stops and still leave ★完好 (>=95%)
			TryInteractStop();
			GcCheck(MultiNextStop == 2 && State == EShanhaiState::Playing && FMath::IsNearlyEqual(Truck.CargoIntegrity, 97.f, 0.01f), TEXT("E at stop ② (transfer) -> next stop 2; cargo 97% carried across stops, no early settlement"), FString::Printf(TEXT("next=%d cargo=%.1f"), MultiNextStop, Truck.CargoIntegrity));
			WorldPlaceTruck(MultiStopS[2], 1.85f, 0.f);
			AutoWait = 0.8f; AutoStep = 7; break;
		case 7:
			UpdateMultiStopHud();
			GcCheck(Ui.HudStopNext == 2 && Ui.bHudStopReady && Ui.HudStopAction.Contains(TEXT("卸货")), TEXT("HUD stop ③ in circle -> ready, action = E 卸货"), FString::Printf(TEXT("ready=%d action=%s"), Ui.bHudStopReady ? 1 : 0, *Ui.HudStopAction));
			TakeShot(TEXT("ue-gc-multistop-04-stop3-ready.png")); AutoWait = 0.6f; AutoStep = 8; break;
		case 8:
		{
			const int32 RunsBefore = Career.TruckRuns;
			TryInteractStop(); // final stop -> FinishRun -> settlement
			GcCheck(State == EShanhaiState::Result && Career.TruckRuns == RunsBefore + 1 && bMultiStopAllDone, TEXT("E at the final stop settles the contract (State=Result)"), FString::Printf(TEXT("state=%d runs=%d"), (int32)State, Career.TruckRuns));
			GcCheck(LastStars == 3 && LastStarOK[0] && LastStarOK[1] && LastStarOK[2] && LastStarLabels[1] == TEXT("时效"), TEXT("settlement: 3 stars (完好/时效/洁净), timed contract met"), FString::Printf(TEXT("stars=%d cargo=%d time=%d clean=%d label=%s"), LastStars, (int32)LastStarOK[0], (int32)LastStarOK[1], (int32)LastStarOK[2], *LastStarLabels[1]));
			const int32 ExpReward = 2900 + 720 + 435 + 230 + 120 + 40 + 520; // base + clean + stop(1+3+1) + featured bonus(round10(2900*0.08)=230) + eco + streak(1) + time
			GcCheck(Reward == ExpReward, TEXT("reward = 2900 base + 720 clean + 435 stop + 230 featured + 120 eco + 40 streak + 520 time"), FString::Printf(TEXT("reward=%d expected=%d note=%s"), Reward, ExpReward, *Ui.LastRewardNote));
			GcCheck(ShanhaiCareer::CityRunCount(Career, TEXT("chongqing")) == 1 && ShanhaiCareer::CityStarCount(Career, TEXT("chongqing")) == 3 && Career.LongHaulRuns == 0, TEXT("city run record: chongqing runs=1 stars=3, not a long-haul"));
			AutoWait = 1.1f; AutoStep = 9; break;
		}
		case 9: TakeShot(TEXT("ue-gc-multistop-05-result.png")); AutoWait = 0.6f; AutoStep = 10; break;
		case 10:
			// ---- 2-stop contract with partial cargo damage: carried across stops, light-damage penalty, no early settlement ----
			StartContract(TEXT("feat_cq_libazi"));
			GcCheck(bMultiStop && MultiStopS.Num() == 2 && ActiveContractDef.Stops.Num() == 2 && State == EShanhaiState::Playing && Truck.CargoIntegrity == 100.f, TEXT("2-stop contract feat_cq_libazi started cleanly"), FString::Printf(TEXT("stops=%d S=%d cargo=%.0f"), ActiveContractDef.Stops.Num(), MultiStopS.Num(), Truck.CargoIntegrity));
			WorldPlaceTruck(MultiStopS[0], 1.85f, 0.f);
			TryInteractStop();
			GcCheck(MultiNextStop == 1 && State == EShanhaiState::Playing, TEXT("2-stop: pickup at ① done, no settlement yet"));
			Truck.CargoIntegrity = 70.f; // light damage (60-89%) -> -10% base penalty; must persist to the final stop
			WorldPlaceTruck(MultiStopS[1], 1.85f, 0.f);
			AutoWait = 0.6f; AutoStep = 11; break;
		case 11:
			TryInteractStop();
			GcCheck(State == EShanhaiState::Result && Career.TruckRuns == 2, TEXT("2-stop: final stop settles the run"));
			GcCheck(LastStars == 2 && !LastStarOK[0] && LastStarOK[1] && LastStarOK[2], TEXT("2-stop damaged run: 70% cargo -> 2 stars (完好 lost, 时效+洁净 kept)"), FString::Printf(TEXT("stars=%d cargo=%d time=%d clean=%d"), LastStars, (int32)LastStarOK[0], (int32)LastStarOK[1], (int32)LastStarOK[2]));
			AutoWait = 0.8f; AutoStep = 12; break;
		case 12:
		{
			// ---- 1-stop compatibility: find a single-stop (dropoff-only) dynamic offer ----
			bool bFound = false; FShanhaiContractDef One;
			for (int32 Try = 0; Try < 24 && !bFound; ++Try)
			{
				for (const FMarketOffer& O : ShanhaiMarket::MarketOffers(Career)) { if (O.Def.Stops.Num() == 1) { One = O.Def; bFound = true; break; } }
				if (!bFound) { Career.MarketRefresh++; Career.MarketRemoved.Reset(); Career.MarketChurn = 0; Career.MarketLevel = 3; }
			}
			GcCheck(bFound, TEXT("found a 1-stop dynamic offer (dropoff-only)"), bFound ? One.Id : TEXT("none"));
			if (bFound)
			{
				StartContract(One.Id);
				GcCheck(bMultiStop && ActiveContractDef.Stops.Num() == 1 && MultiStopS.Num() == 1 && State == EShanhaiState::Playing, TEXT("1-stop contract: single stop active, compatible with the same E flow"), FString::Printf(TEXT("stops=%d city=%s"), ActiveContractDef.Stops.Num(), *ActiveContractDef.CityId));
				WorldPlaceTruck(MultiStopS[0], 1.85f, 0.f);
				AutoWait = 0.6f; AutoStep = 13;
			}
			else { AutoWait = 0.3f; AutoStep = 14; }
			break;
		}
		case 13:
			TryInteractStop();
			GcCheck(State == EShanhaiState::Result && Career.TruckRuns == 3 && LastStars == 3, TEXT("1-stop: E at the single stop settles directly with 3 stars"), FString::Printf(TEXT("state=%d runs=%d stars=%d"), (int32)State, Career.TruckRuns, LastStars));
			AutoWait = 0.6f; AutoStep = 14; break;
		default:
			GcEnd();
			ShanhaiMarket::SetDateOverride(0);
			FPlatformMisc::RequestExit(false);
			break;
		}
		return;
	}
}
