// Copyright (c) 2026 Shanhai Between. All Rights Reserved.
// M4 gameplay-core: market / explore / garage-ops pages input, multi-stop E loading, and the gameplay auto scripts
// (`market` / `explore` / `career` / `multistop`). Logs: [GC][<script>] PASS/FAIL ... DONE fails=N + RESULT: ALL PASS.
#include "ShanhaiGameMode.h"
#include "ShanhaiMarket.h"
#include "ShanhaiExplore.h"
#include "ShanhaiGameplayUI.h"
#include "ShanhaiUI.h"
#include "ShanhaiCompany.h"
#include "ShanhaiSaveSlots.h"
#include "ShanhaiWeather.h"
#include "ShanhaiNavUI.h"
#include "ShanhaiM5OverlayUI.h"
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
		GcCheck(bSaved && CD2.Version == 5 && CD2.Money == CD.Money && CD2.DailyStreak == CD.DailyStreak && CD2.DailyBestStreak == 3 && CD2.DailyDone.Num() == CD.DailyDone.Num() && CD2.Achievements.Num() == CD.Achievements.Num() && CD2.MarketRefresh == CD.MarketRefresh,
			TEXT("v5 save/load round-trip: market + daily + achievements persisted"), FString::Printf(TEXT("saved=%d money=%d/%d daily=%d/%d ach=%d/%d refresh=%d/%d"), bSaved ? 1 : 0, CD2.Money, CD.Money, CD2.DailyStreak, CD.DailyStreak, CD2.Achievements.Num(), CD.Achievements.Num(), CD2.MarketRefresh, CD.MarketRefresh));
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
		{ const int32 P = ShanhaiExplore::ExplorationPct(C, TEXT("chongqing")); GcCheck(P == 42, TEXT("explore cq before runs (M5 targets 5 roads/12 stops): 1/5 road + 6/6 landmarks + 2/12 stops = 42%"), FString::Printf(TEXT("pct=%d"), P)); }
		GcSimRun(C, TEXT("feat_cq_libazi"));
		{ const int32 Sc = ShanhaiExplore::MasteryScore(C, TEXT("chongqing")); GcCheck(ShanhaiExplore::MasteryTier(C, TEXT("chongqing")) == 1, TEXT("mastery cq: 1 run after partial explore -> Bronze (tier 1)"), FString::Printf(TEXT("score=%d"), Sc)); }
		// M5: 重庆 4 条新支路 + 8 个支路 POI（world-nav 上报口径）；旧档没有这些 id -> 不会误解锁 cq_branches
		GcCheck(ShanhaiExplore::BranchRoads(TEXT("chongqing")).Num() == 4 && ShanhaiExplore::BranchesFoundIn(C, TEXT("chongqing")) == 0, TEXT("explore cq: 4 branch roads declared, old-style save has 0/4"));
		{
			static const TCHAR* BranchPois[8] = { TEXT("cq_airport_logistics"), TEXT("cq_jiujie_parking"), TEXT("cq_haitangxi_pier"), TEXT("cq_shapingba_oldstreet"), TEXT("cq_airport_coldchain"), TEXT("cq_jiujie_nightmarket"), TEXT("cq_haitangxi_view"), TEXT("cq_shapingba_teahouse") };
			for (const FString& R : ShanhaiExplore::BranchRoads(TEXT("chongqing"))) GcCheck(ShanhaiCareer::NotifyRoad(C, TEXT("chongqing"), R, &NA), TEXT("NotifyRoad branch"), R);
			for (const TCHAR* Poi : BranchPois) ShanhaiCareer::NotifyStop(C, TEXT("chongqing"), Poi, &NA);
			GcCheck(ShanhaiExplore::BranchesFoundIn(C, TEXT("chongqing")) == 4 && C.Achievements.Contains(TEXT("cq_branches")), TEXT("explore cq: 4/4 branches -> achievement cq_branches"));
			GcCheck(ShanhaiExplore::BranchesFoundIn(ShanhaiCareer::Defaults(), TEXT("chongqing")) == 0, TEXT("explore cq: fresh/old save does not unlock cq_branches"));
		}
		for (int32 i = 2; i < 8; ++i) ShanhaiCareer::NotifyStop(C, TEXT("chongqing"), CqStops[i], &NA);
		GcSimRun(C, TEXT("feat_cq_libazi")); GcSimRun(C, TEXT("feat_cq_libazi"));
		{ const int32 Sc = ShanhaiExplore::MasteryScore(C, TEXT("chongqing")); GcCheck(ShanhaiExplore::MasteryTier(C, TEXT("chongqing")) == 2, TEXT("mastery cq: 3 runs + 5 roads + stops -> Silver (tier 2)"), FString::Printf(TEXT("score=%d"), Sc)); }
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
		GcCheck(C.RoadsFound.Num() == 9 && C.LandmarksFound.Num() == 20, TEXT("RoadsFound=9 (3 city + 2 corridor + 4 Chongqing branches), LandmarksFound=20"), FString::Printf(TEXT("roads=%d landmarks=%d"), C.RoadsFound.Num(), C.LandmarksFound.Num()));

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
		const bool bEqual = C2.VisitedCities.Num() == C.VisitedCities.Num() && C2.LandmarksFound.Num() == 20 && C2.RoadsFound.Num() == C.RoadsFound.Num() && C2.StopsFound.Num() == C.StopsFound.Num()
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
			GcCheck(Cv4.Version == 5 && Cv4.Level == 1 && Cv4.Money == 17156 && Cv4.Achievements.Num() == 0 && Cv4.VisitedCities.Num() == 0 && FreshRaw.Replace(TEXT(" "), TEXT("")).Contains(TEXT("\"version\":5")), TEXT("legacy v3: ignored (no migration) -> fresh v5 defaults + v5 file written"), FString::Printf(TEXT("lv=%d money=%d ach=%d ver=%d"), Cv4.Level, Cv4.Money, Cv4.Achievements.Num(), Cv4.Version));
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
		GcCheck(ShanhaiCareer::TruckCatalog().Num() == 4 && ShanhaiCareer::GarageCatalog().Num() == 3 && ShanhaiCareer::DriverCatalog().Num() == 12 && ShanhaiCompany::TrailerCatalog().Num() == 3, TEXT("catalogs: 4 tractor heads / 3 garages / 12 drivers / 3 trailers"));
		GcCheck(ShanhaiCareer::CreditLimit(C) == 11000 && ShanhaiCareer::AvailableCredit(C) == 11000 && FMath::IsNearlyEqual(ShanhaiCareer::LoanRate(C), 0.02f) && ShanhaiCareer::DriverIncome(C) == 0,
			TEXT("fresh: credit limit 11000, rate 2%, no passive driver income"), FString::Printf(TEXT("limit=%d rate=%.3f"), ShanhaiCareer::CreditLimit(C), ShanhaiCareer::LoanRate(C)));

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
		{ const ShanhaiCareer::FRunOutcome O = GcSimRun(C, TEXT("feat_cq_libazi")); GcCheck(O.DriverIncome == 0 && C.Money == M + O.Reward, TEXT("settle: no passive driver income in M5 (drivers settle only on real trips)"), FString::Printf(TEXT("income=%d reward=%d money=%d"), O.DriverIncome, O.Reward, C.Money)); }
		GcCheck(C.Achievements.Contains(TEXT("fleet")) == false, TEXT("fleet still locked with 1 truck + 1 garage"));

		// ---- first extra tractor: garage capacity Lv1=1 -> upgrade chongqing to Lv2 (12,000) before a 2nd tractor ----
		M = C.Money;
		R = ShanhaiCareer::BuyOrUpgradeGarage(C, TEXT("chongqing"));
		GcCheck(R.bOk && R.Cost == 12000 && ShanhaiCareer::GarageLevel(C, TEXT("chongqing")) == 2 && ShanhaiCompany::TractorSlots(C) == 2 && ShanhaiCompany::DriverSlots(C) == 2, TEXT("BuyOrUpgradeGarage(chongqing) -> Lv2: -12000, 2 tractor slots + 2 driver slots"), FString::Printf(TEXT("money %d -> %d"), M, C.Money));
		M = C.Money;
		R = ShanhaiCareer::BuyTruck(C, TEXT("sh_mid"));
		GcCheck(R.bOk && R.Cost == 26000 && C.Money == M - 26000 && C.CurrentTruck == TEXT("sh_mid") && C.OwnedTrucks.Num() == 2 && C.Trucks.Num() == 2 && C.TractorUnits.Num() == 2, TEXT("BuyTruck(sh_mid): -26000, auto-switch, OwnedTrucks/Trucks mirror = 2, 2 tractor units"), FString::Printf(TEXT("money %d -> %d truck=%s"), M, C.Money, *C.CurrentTruck));
		GcCheck(C.Achievements.Contains(TEXT("fleet")), TEXT("achievement fleet unlocked with 2 trucks"));
		GcCheck(ShanhaiCareer::CanTakeContract(C, Panlong, nullptr) && C.Level >= 2, TEXT("after sh_mid (+box 2t = 19t): 16t panlong contract is acceptable"));
		GcCheck(ShanhaiCareer::SelectTruck(C, TEXT("sh_light")).bOk && C.CurrentTruck == TEXT("sh_light") && !ShanhaiCareer::SelectTruck(C, TEXT("sh_heavy")).bOk && !ShanhaiCareer::BuyTruck(C, TEXT("sh_mid")).bOk, TEXT("SelectTruck: switch to owned; unowned fails; duplicate purchase blocked (garage full 2/2)"));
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
		{ const ShanhaiCareer::FRunOutcome O = GcSimRun(C, TEXT("feat_cq_libazi")); GcCheck(O.GarageBonus > 0 && O.DriverIncome == 0, TEXT("settle with 2 garages: GarageBonus 8% + no passive driver income"), FString::Printf(TEXT("garageBonus=%d drivers=%d"), O.GarageBonus, O.DriverIncome)); }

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
	// =====================================================================================================================
	//  slots: 3 save slots / rolling backups / legacy v4 -> slot 1 / corrupt recovery / global settings
	// =====================================================================================================================
	void GcSlotsChecks()
	{
		const FString Base = FPaths::ProjectSavedDir() / TEXT("m5_slots_test");
		IFileManager::Get().DeleteDirectory(*Base, false, true);
		IFileManager::Get().MakeDirectory(*Base, true);

		// ---- 1) legacy v4 -> slot 1 upgrade ----
		FShanhaiCareer Old = ShanhaiCareer::Defaults();
		Old.Money = 54321; Old.Level = 4; Old.XP = 0.f;
		Old.OwnedTrucks = { TEXT("sh_mid"), TEXT("sh_heavy") }; Old.CurrentTruck = TEXT("sh_mid");
		Old.GaragesV4 = { TEXT("chongqing|2") };
		Old.HiredDrivers = { TEXT("drv_zhou"), TEXT("drv_lin") };
		Old.DriverPosts = { TEXT("drv_zhou|chongqing"), TEXT("drv_lin|corridor") };
		Old.LandmarksFound = { TEXT("cq_hongyadong") }; Old.VisitedCities = { TEXT("chongqing") };
		Old.Achievements = { TEXT("first_job"), TEXT("clean5") };
		Old.LoanBalance = 3000; Old.LoanBorrowed = 3000; Old.LoanRepaid = 0;
		Old.UpPower = 2; Old.UpTank = 1; Old.UpComfort = 1;
		Old.TruckRuns = 12; Old.TotalStars = 20;
		FString Raw4 = ShanhaiCareer::ToJson(Old);
		Raw4 = Raw4.Replace(TEXT("\"version\":5"), TEXT("\"version\":4"));
		Raw4 = Raw4.Replace(TEXT("\"version\": 5"), TEXT("\"version\": 4"));
		FFileHelper::SaveStringToFile(Raw4, *(Base / TEXT("shanhai_career.json")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
		const bool bImported = ShanhaiSaveSlots::Initialize(Base);
		GcCheck(bImported && IFileManager::Get().FileExists(*(Base / TEXT("shanhai_slots") / TEXT("slot1.json"))), TEXT("slots: v4 legacy auto-imported into slot 1"));
		GcCheck(IFileManager::Get().FileExists(*(Base / TEXT("shanhai_career_v4_archive.json"))), TEXT("slots: raw v4 archived as shanhai_career_v4_archive.json"));
		FShanhaiCareer M;
		const bool bLoaded = ShanhaiSaveSlots::LoadSlot(Base, 1, M, nullptr);
		GcCheck(bLoaded && M.Version == 5 && M.Money == 54321 && M.Level == 4 && M.TruckRuns == 12 && M.TotalStars == 20 && M.LoanBalance == 3000, TEXT("slots: v4 -> v5 keeps money/level/runs/stars/loan"), FString::Printf(TEXT("ver=%d money=%d lv=%d runs=%d loan=%d"), M.Version, M.Money, M.Level, M.TruckRuns, M.LoanBalance));
		GcCheck(M.TractorUnits.Num() == 2 && M.OwnedTrucks.Contains(TEXT("sh_mid")) && M.OwnedTrucks.Contains(TEXT("sh_heavy")) && M.CurrentTractor == TEXT("tr_1") && M.TractorUnits[0].ModelId == TEXT("sh_mid"), TEXT("slots: legacy trucks -> tractor units (sh_mid player's tr_1 / sh_heavy tr_2), current tr_1"), FString::Printf(TEXT("units=%d cur=%s"), M.TractorUnits.Num(), *M.CurrentTractor));
		GcCheck(M.TrailerUnits.Num() == 1 && M.TrailerUnits[0].TypeId == TEXT("box") && M.TrailerUnits[0].bLegacy && M.CurrentTrailer == TEXT("tl_1"), TEXT("slots: legacy box trailer granted (tl_1, bLegacy)"));
		GcCheck(M.HiredDrivers.Num() == 2 && M.DriverStates.Num() == 12 && ShanhaiCompany::HiredDriverCount(M) == 2 && ShanhaiCompany::LegacyDriverPost(M, TEXT("drv_lin")) == TEXT("corridor"), TEXT("slots: hired drivers + regions preserved on the 12-driver roster"));
		GcCheck(M.LandmarksFound.Contains(TEXT("cq_hongyadong")) && M.VisitedCities.Contains(TEXT("chongqing")) && M.Achievements.Contains(TEXT("first_job")) && M.UpPower == 2 && M.UpTank == 1 && M.UpComfort == 1, TEXT("slots: exploration/achievements/tech upgrades preserved"));
		GcCheck(M.GameMinutes == 420 && M.GameStartDate > 20000000 && M.TractorUnits[1].DriverId == TEXT("drv_zhou"), TEXT("slots: clock 07:00; old hired driver auto-binds the idle tractor (tr_2)"), FString::Printf(TEXT("min=%lld start=%d d1=%s"), M.GameMinutes, M.GameStartDate, *M.TractorUnits[1].DriverId));

		// ---- 2) rolling backups (3) ----
		for (int32 i = 1; i <= 4; ++i) { M.Money = 60000 + i; FString Msg; if (!ShanhaiSaveSlots::SaveSlot(Base, 1, M, &Msg)) GcCheck(false, TEXT("slots: SaveSlot ok"), Msg); }
		GcCheck(ShanhaiSaveSlots::ListBackups(Base, 1).Num() == 3, TEXT("slots: 3 rolling backups after 4 saves"), FString::Printf(TEXT("backups=%d"), ShanhaiSaveSlots::ListBackups(Base, 1).Num()));
		{
			FString R1, R2, R3; FShanhaiCareer B1, B2, B3;
			const bool b1 = FFileHelper::LoadFileToString(R1, *(Base / TEXT("shanhai_slots") / TEXT("slot1.bak1.json"))) && ShanhaiCareer::ParseJson(R1, B1, nullptr);
			const bool b2 = FFileHelper::LoadFileToString(R2, *(Base / TEXT("shanhai_slots") / TEXT("slot1.bak2.json"))) && ShanhaiCareer::ParseJson(R2, B2, nullptr);
			const bool b3 = FFileHelper::LoadFileToString(R3, *(Base / TEXT("shanhai_slots") / TEXT("slot1.bak3.json"))) && ShanhaiCareer::ParseJson(R3, B3, nullptr);
			GcCheck(b1 && b2 && b3 && B1.Money == 60003 && B2.Money == 60002 && B3.Money == 60001, TEXT("slots: bak1=previous main (60003), bak2=60002, bak3=60001"), FString::Printf(TEXT("b1=%d b2=%d b3=%d"), B1.Money, B2.Money, B3.Money));
		}

		// ---- 3) corrupt main -> auto restore from bak1 ----
		{
			FFileHelper::SaveStringToFile(TEXT("{ this is not a save"), *(Base / TEXT("shanhai_slots") / TEXT("slot1.json")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
			FShanhaiCareer R; FString Msg;
			const bool b = ShanhaiSaveSlots::LoadSlot(Base, 1, R, &Msg);
			GcCheck(b && R.Money == 60003 && Msg.Contains(TEXT("备份")), TEXT("slots: corrupt main auto-restored from backup 1"), FString::Printf(TEXT("ok=%d money=%d msg=%s"), b ? 1 : 0, R.Money, *Msg));
			GcCheck(IFileManager::Get().FileExists(*(Base / TEXT("shanhai_slots") / TEXT("slot1.corrupt.json"))), TEXT("slots: corrupt main bytes preserved as slot1.corrupt.json"));
		}

		// ---- 4) save-as to empty slot 2 / independent / rename / delete ----
		{
			M.Money = 77777; M.CompanyName = TEXT("云岭冷链");
			FString Msg;
			GcCheck(ShanhaiSaveSlots::SaveSlotAs(Base, 2, M, &Msg), TEXT("slots: SaveSlotAs slot 2 (empty) ok"), Msg);
			GcCheck(!ShanhaiSaveSlots::SaveSlotAs(Base, 2, M, &Msg), TEXT("slots: SaveSlotAs refuses an occupied slot"));
			FShanhaiCareer S2;
			GcCheck(ShanhaiSaveSlots::LoadSlot(Base, 2, S2, nullptr) && S2.Money == 77777 && S2.CompanyName == TEXT("云岭冷链"), TEXT("slots: slot 2 loads independently"));
			GcCheck(ShanhaiSaveSlots::RenameSlot(Base, 2, TEXT("长安联运"), &Msg), TEXT("slots: RenameSlot ok"), Msg);
			FShanhaiCareer S2b;
			GcCheck(ShanhaiSaveSlots::LoadSlot(Base, 2, S2b, nullptr) && S2b.CompanyName == TEXT("长安联运"), TEXT("slots: renamed company persisted"));
			GcCheck(!ShanhaiSaveSlots::RenameSlot(Base, 2, TEXT("x"), &Msg), TEXT("slots: rename rejects 1-char name"));
			GcCheck(ShanhaiSaveSlots::DeleteSlot(Base, 2, &Msg) && !ShanhaiSaveSlots::GetSlot(Base, 2).bExists, TEXT("slots: DeleteSlot 2 removes it"));
			FShanhaiCareer S1;
			GcCheck(ShanhaiSaveSlots::LoadSlot(Base, 1, S1, nullptr) && S1.Money == 60003, TEXT("slots: slot 1 untouched by slot 2 rename/delete"));
		}

		// ---- 5) explicit restore backup ----
		{
			FShanhaiCareer R; FString Msg;
			const bool b = ShanhaiSaveSlots::RestoreBackup(Base, 1, 2, &R, &Msg);
			FShanhaiCareer After;
			GcCheck(b && ShanhaiSaveSlots::LoadSlot(Base, 1, After, nullptr) && After.Money == R.Money, TEXT("slots: RestoreBackup(2) restores that backup and persists it"), FString::Printf(TEXT("money=%d msg=%s"), R.Money, *Msg));
		}

		// ---- 6) global settings shared across slots ----
		{
			ShanhaiSaveSlots::SaveGlobalSettings(Base, 2, 35, 1);
			FShanhaiCareer B = ShanhaiCareer::Defaults();
			ShanhaiSaveSlots::ApplyGlobalSettings(Base, B);
			GcCheck(B.Quality == 2 && B.Volume == 35 && B.Onboarding == 1, TEXT("slots: global settings (quality/volume/onboarding) shared across slots"), FString::Printf(TEXT("q=%d v=%d o=%d"), B.Quality, B.Volume, B.Onboarding));
		}

		// ---- 7) v1-v3 are archived, never migrated ----
		{
			const FString OldDir = Base / TEXT("old");
			IFileManager::Get().MakeDirectory(*OldDir, true);
			FFileHelper::SaveStringToFile(TEXT("{\"version\":3,\"money\":999,\"level\":2}"), *(OldDir / TEXT("shanhai_career.json")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
			const bool bImp = ShanhaiSaveSlots::Initialize(OldDir);
			GcCheck(!bImp && !ShanhaiSaveSlots::GetSlot(OldDir, 1).bExists && IFileManager::Get().FileExists(*(OldDir / TEXT("shanhai_career_legacy_v3.json"))), TEXT("slots: v3 archived, not migrated (slot 1 stays empty)"));
		}

		// ---- 8) new career factory + name validation ----
		{
			FString Why;
			GcCheck(!ShanhaiCompany::ValidateCompanyName(TEXT("山"), &Why) && ShanhaiCompany::ValidateCompanyName(TEXT("山海联运"), &Why), TEXT("slots: company name 2-12 chars validated"));
			FShanhaiCareer N = ShanhaiCompany::NewCareer(TEXT("山海联运"), 2, 20261222);
			GcCheck(N.Version == 5 && N.CompanyName == TEXT("山海联运") && N.Brand == 2 && N.GameMinutes == 420 && N.Money == 17156 && N.TractorUnits.Num() == 1 && N.TrailerUnits.Num() == 1 && N.DriverStates.Num() == 12 && N.GameStartDate == 20261222, TEXT("slots: NewCareer defaults (07:00, 1 tractor, 1 box trailer, 12 drivers)"));
		}
		IFileManager::Get().DeleteDirectory(*Base, false, true);
	}

	// =====================================================================================================================
	//  company: M5 clock / fleet / trailers / 12 drivers / company orders / real dispatch settlement / ledger / 18 cargo
	// =====================================================================================================================
	void GcCompanyChecks()
	{
		ShanhaiMarket::SetDateOverride(20261222);
		FShanhaiCareer C = ShanhaiCareer::Defaults();
		ShanhaiMarket::EnsureFresh(C, 1766332800);
		GcCheck(ShanhaiCareer::TruckCatalog().Num() == 4 && ShanhaiCompany::TrailerCatalog().Num() == 3 && ShanhaiCareer::DriverCatalog().Num() == 12 && ShanhaiCareer::CargoClasses().Num() == 18 && ShanhaiCareer::Achievements().Num() == 36,
			TEXT("M5 catalogs: 4 tractor heads / 3 trailers / 12 drivers / 18 cargo / 36 achievements"), FString::Printf(TEXT("%d/%d/%d/%d/%d"), ShanhaiCareer::TruckCatalog().Num(), ShanhaiCompany::TrailerCatalog().Num(), ShanhaiCareer::DriverCatalog().Num(), ShanhaiCareer::CargoClasses().Num(), ShanhaiCareer::Achievements().Num()));
		GcCheck(C.Version == 5 && C.GameMinutes == 420 && C.TractorUnits.Num() == 1 && C.TractorUnits[0].ModelId == TEXT("sh_light") && C.TractorUnits[0].bPlayer && C.TrailerUnits.Num() == 1 && C.TrailerUnits[0].TypeId == TEXT("box") && C.CurrentTrailer == TEXT("tl_1") && C.DriverStates.Num() == 12 && ShanhaiCompany::DriverSlots(C) == 1 && ShanhaiCompany::TractorSlots(C) == 1 && C.HiredDrivers.Num() == 0,
			TEXT("M5 defaults: v5, 07:00, 1 tractor (player), 1 legacy box trailer, 12 driver states, 1 slot, 0 hired"));
		GcCheck(FMath::IsNearlyEqual(ShanhaiCompany::EffectiveLoadT(C), 14.f, 0.01f) && ShanhaiCompany::CurrentTrailerType(C) == 0 && ShanhaiCompany::TrailerMaskOfCurrent(C) == 1, TEXT("M5 load: sh_light 12t + box 2t = 14t; current trailer mask = box"));
		GcCheck(ShanhaiCompany::CargoTrailerMask(EShanhaiCargoType::SteelCoil) == 4 && ShanhaiCompany::CargoTrailerMask(EShanhaiCargoType::SeasonalFruit) == 2 && ShanhaiCompany::CargoTrailerMask(EShanhaiCargoType::ExpressParcel) == 5 && ShanhaiCompany::CargoTrailerMask(EShanhaiCargoType::General) == 5 && ShanhaiCompany::CargoTrailerMask(EShanhaiCargoType::Fragile) == 1,
			TEXT("M5 cargo trailer sets: steel=flatbed, fruit=reefer, parcel=box|flatbed, general=box|flatbed, fragile=box"));
		{
			const int64 M0 = C.GameMinutes; ShanhaiCompany::AdvanceClock(C, 60.f);
			GcCheck(C.GameMinutes == M0 + 12 && C.PlayMillis >= 60000, TEXT("clock: 1 real minute = 12 game minutes (+play time)"), FString::Printf(TEXT("%lld -> %lld play=%lldms"), M0, C.GameMinutes, C.PlayMillis));
		}
		// ---- own-trailer tab ----
		{
			const TArray<FMarketOffer> O = ShanhaiMarket::OwnTrailerOffers(C);
			bool bMask = true; bool bReeferOnly = false;
			for (const FMarketOffer& X : O)
			{
				if (!(X.Def.TrailerMask & 1) || !X.Def.bOwnTrailer || X.Def.BaseReward <= 0 || X.Def.TimeLimit <= 0.f || X.Def.CityId.IsEmpty()) bMask = false;
				if ((int32)X.Def.CargoType == (int32)EShanhaiCargoType::SeasonalFruit || (int32)X.Def.CargoType == (int32)EShanhaiCargoType::SteelCoil) bReeferOnly = true;
			}
			GcCheck(O.Num() == 8 && bMask, TEXT("own-trailer tab: 8 box-compatible offers, bOwnTrailer + mask + time limit"), FString::Printf(TEXT("n=%d"), O.Num()));
			GcCheck(!bReeferOnly, TEXT("own-trailer tab: reefer/flatbed-only cargo hidden while owning box only"));
			const TArray<FMarketOffer> B = ShanhaiMarket::MarketOffers(C);
			GcCheck(B.Num() == 16 && ShanhaiMarket::CompanyPoolOffers(C).Num() == 0, TEXT("market: base tab still 16 offers; company pool empty before EnsureOrders"));
		}
		// ---- garage capacity / tractor purchase / resale ----
		{
			FShanhaiCareer T = C; T.Money = 500000;
			auto R = ShanhaiCompany::BuyTractor(T, TEXT("sh_light"), TEXT("chongqing"));
			GcCheck(!R.bOk && R.Msg.Contains(TEXT("车位")), TEXT("capacity: chongqing Lv1 (1 tractor slot, player uses it) rejects a 2nd tractor"), R.Msg);
			R = ShanhaiCompany::BuyTractor(T, TEXT("sh_light"), TEXT("xian"));
			GcCheck(!R.bOk, TEXT("capacity: cannot buy into an unowned city garage"), R.Msg);
			R = ShanhaiCareer::BuyOrUpgradeGarage(T, TEXT("chongqing"));
			GcCheck(R.bOk && R.Cost == 12000 && ShanhaiCareer::GarageLevel(T, TEXT("chongqing")) == 2 && ShanhaiCompany::TractorSlots(T) == 2 && ShanhaiCompany::DriverSlots(T) == 2, TEXT("garage: chongqing Lv2 -> 2 tractor + 2 driver slots (cost 12000)"), R.Msg);
			const int32 Before = T.Money; R = ShanhaiCompany::BuyTractor(T, TEXT("sh_light"), TEXT("chongqing"), true);
			GcCheck(R.bOk && T.Money == Before - 12000 && T.TractorUnits.Num() == 2 && T.CurrentTractor == T.TractorUnits[1].Uid && T.TractorUnits[1].bPlayer && T.OwnedTrucks.Num() == 1, TEXT("fleet: 2nd sh_light costs 12000, becomes player's; OwnedTrucks stays unique (1 model)"), R.Msg);
			const int32 M2 = T.Money; const FString U2 = T.TractorUnits[1].Uid; R = ShanhaiCompany::SellTractor(T, U2);
			GcCheck(R.bOk && T.Money == M2 + 7200 && T.TractorUnits.Num() == 1 && T.CurrentTractor == TEXT("tr_1"), TEXT("resale: 0-km sh_light returns 7200 (60%); player falls back to tr_1"), R.Msg);
			C = T;
		}
		// ---- trailers ----
		{
			FShanhaiCareer T = C; T.Money = 500000;
			auto R = ShanhaiCompany::BuyTrailer(T, TEXT("reefer"), TEXT("chongqing"), true);
			GcCheck(R.bOk && R.Cost == 9500 && T.TrailerUnits.Num() == 2 && T.CurrentTrailer == T.TrailerUnits[1].Uid && ShanhaiCompany::CurrentTrailerType(T) == 1 && FMath::IsNearlyEqual(ShanhaiCompany::EffectiveLoadT(T), 13.5f, 0.01f), TEXT("trailer: reefer 9500 becomes current; load 12+1.5=13.5t"), R.Msg);
			R = ShanhaiCompany::BuyTrailer(T, TEXT("flatbed"), TEXT("chongqing"), false);
			GcCheck(R.bOk && R.Cost == 11000 && T.TrailerUnits.Num() == 3 && ShanhaiCompany::CurrentTrailerType(T) == 1, TEXT("trailer: flatbed 11000 (+5t) bought without switching current"));
			const int32 M2 = T.Money; R = ShanhaiCompany::SellTrailer(T, T.TrailerUnits[1].Uid);
			GcCheck(R.bOk && T.Money == M2 + 5700 && ShanhaiCompany::CurrentTrailerType(T) == 0 && T.CurrentTrailer == TEXT("tl_1") && T.TrailerUnits.Num() == 2, TEXT("trailer resale: reefer returns 5700 (60%); current auto-hitches the remaining box tl_1"), R.Msg);
			C = T;
		}
	// ---- driver hire / capacity / bind / dismiss ----
	{
		FShanhaiCareer T = C; T.Money = 500000;
		// a 2nd tractor (chongqing Lv2 -> 2 slots) gives the new driver an idle tractor to bind
		ShanhaiCompany::BuyTractor(T, TEXT("sh_light"), TEXT("chongqing"), true); // tr_2 = player; tr_1 idle
		ShanhaiCompany::SetCurrentTrailer(T, T.TrailerUnits.Last().Uid);        // flatbed current; box tl_1 idle
		auto R = ShanhaiCompany::HireDriver(T, TEXT("drv_zhou"));
		GcCheck(R.bOk && R.Cost == 6000 && T.HiredDrivers.Num() == 1 && ShanhaiCompany::HiredDriverCount(T) == 1, TEXT("driver: hire drv_zhou (-6000), 1/2 hired"), R.Msg);
		const FDriverState* D0 = ShanhaiCompany::FindDriverState(T, TEXT("drv_zhou"));
		GcCheck(D0 && D0->bHired && D0->Region == TEXT("chongqing") && D0->TractorUid == TEXT("tr_1") && D0->TrailerUid == TEXT("tl_1") && ShanhaiCompany::DriverCanDrive(T, *D0), TEXT("driver: auto-binds idle tr_1 + box trailer tl_1; can drive"), D0 ? ShanhaiCompany::DriverStatusName(T, *D0) : TEXT("null"));
		R = ShanhaiCompany::HireDriver(T, TEXT("drv_lin"));
		const FDriverState* DL0 = ShanhaiCompany::FindDriverState(T, TEXT("drv_lin"));
		GcCheck(R.bOk && T.HiredDrivers.Num() == 2 && ShanhaiCompany::HiredDriverCount(T) == 2 && DL0 && DL0->TractorUid.IsEmpty(), TEXT("driver: 2/2 hired (drv_lin has no idle tractor -> 待配车头)"), R.Msg);
		R = ShanhaiCompany::HireDriver(T, TEXT("drv_tang"));
		GcCheck(!R.bOk && R.Msg.Contains(TEXT("司机位已满")), TEXT("driver: 3rd hire blocked at 2/2 slots"), R.Msg);
		R = ShanhaiCompany::DismissDriver(T, TEXT("drv_zhou"));
		GcCheck(R.bOk && ShanhaiCompany::HiredDriverCount(T) == 1 && T.TractorUnits[0].DriverId.IsEmpty() && T.TrailerUnits[0].DriverId.IsEmpty(), TEXT("driver: dismiss unbinds tractor + trailer (tr_1 / tl_1)"), R.Msg);
		R = ShanhaiCompany::DismissDriver(T, TEXT("drv_lin"));
		GcCheck(R.bOk && T.HiredDrivers.Num() == 0, TEXT("driver: dismiss drv_lin -> 0 hired"));
		C = T;
	}
	// ---- rich fleet: real dispatch + arrival settlement ----
		FShanhaiCareer S = C; S.Money = 500000; S.Level = 6; S.XP = 0.f;
		{
			ShanhaiCareer::BuyOrUpgradeGarage(S, TEXT("xian"));        // xian Lv1 -> slot
			ShanhaiCareer::BuyOrUpgradeGarage(S, TEXT("chongqing"));   // chongqing Lv2 -> 3 slots total
			auto R = ShanhaiCompany::BuyTractor(S, TEXT("sh_mid"), TEXT("xian"), false);
			GcCheck(R.bOk, TEXT("fleet: sh_mid into xian garage"), R.Msg);
			R = ShanhaiCompany::BuyTrailer(S, TEXT("reefer"), TEXT("xian"), false);
			GcCheck(R.bOk, TEXT("fleet: reefer trailer for xian driver"), R.Msg);
			R = ShanhaiCompany::HireDriver(S, TEXT("drv_lin"), TEXT("xian"));
			GcCheck(R.bOk && S.HiredDrivers.Num() == 1, TEXT("driver: hire drv_lin @xian"), R.Msg);
			const FDriverState* DL = ShanhaiCompany::FindDriverState(S, TEXT("drv_lin"));
			GcCheck(DL && DL->Region == TEXT("xian") && DL->TractorUid == S.TractorUnits.Last().Uid && DL->TrailerUid == S.TrailerUnits.Last().Uid && ShanhaiCompany::DriverCanDrive(S, *DL), TEXT("driver: drv_lin bound to xian sh_mid + reefer trailer"));
			ShanhaiCompany::EnsureOrders(S);
			GcCheck(ShanhaiCompany::AvailableOrderCount(S) >= 12 && S.CompanyOrders.Num() >= 12, TEXT("company pool: >=12 available orders"), FString::Printf(TEXT("avail=%d total=%d"), ShanhaiCompany::AvailableOrderCount(S), S.CompanyOrders.Num()));
			int32 OwnPool = 0; for (const FCompanyOrder& O : S.CompanyOrders) if (O.bOwnTrailer && O.Status == 0) OwnPool++;
			GcCheck(OwnPool >= 4 && ShanhaiMarket::CompanyPoolOffers(S).Num() == ShanhaiCompany::AvailableOrderCount(S), TEXT("company pool: dedicated own-trailer orders present + player offer list matches available"), FString::Printf(TEXT("own=%d offers=%d"), OwnPool, ShanhaiMarket::CompanyPoolOffers(S).Num()));

			FString Why; const bool bDisp = ShanhaiCompany::TryDispatchDriver(S, TEXT("drv_lin"), &Why);
			const FDriverState* DL2 = ShanhaiCompany::FindDriverState(S, TEXT("drv_lin"));
			GcCheck(bDisp && DL2 && !DL2->OrderId.IsEmpty() && DL2->ArriveMin > DL2->DepartMin && DL2->Trips == 0, TEXT("sim: dispatch drv_lin -> on the road with ETA"), Why);
			if (DL2 && !DL2->OrderId.IsEmpty())
			{
				const FString Oid = DL2->OrderId; const FCompanyOrder* O = ShanhaiCompany::FindOrder(S, Oid);
				const int32 ExpEff = O ? ShanhaiCompany::DriverEffectiveFreight(*DL2, *O) : 0;
				const int32 ExpWage = O ? ShanhaiCompany::DriverWageFor(*DL2, O->DistanceKm) : 0;
				const int32 OCargo = O ? O->CargoType : -1;
				const float ODist = O ? O->DistanceKm : 0.f;
				const int64 Eta = DL2->ArriveMin; const int32 MoneyBefore = S.Money; const int32 LedgerBefore = S.Ledger.Num();
				ShanhaiCompany::AdvanceGameMinutes(S, FMath::Max<int64>(1, Eta - S.GameMinutes));
				const FDriverState* DA = ShanhaiCompany::FindDriverState(S, TEXT("drv_lin"));
				GcCheck(DA && DA->Trips == 1, TEXT("sim: arrival settled exactly 1 trip"), FString::Printf(TEXT("trips=%d net=%d freight=%d wage=%d loss=%d"), DA ? DA->Trips : -1, DA ? DA->LastTripNet : 0, DA ? DA->LastTripFreight : 0, DA ? DA->LastTripWage : 0, DA ? DA->LastTripLossPct : -1));
				GcCheck(DA && DA->LastTripWage == ExpWage && DA->LastTripNet == DA->LastTripFreight - DA->LastTripWage && DA->LastTripFreight == FMath::RoundToInt((float)ExpEff * (1.f - (float)DA->LastTripLossPct / 100.f)),
					TEXT("sim: net = freight - wage; wage by km+level; business raises freight; safety loss applied"), FString::Printf(TEXT("eff=%d wage=%d net=%d loss=%d%%"), ExpEff, ExpWage, DA ? DA->LastTripNet : 0, DA ? DA->LastTripLossPct : -1));
				GcCheck(DA && S.Money == MoneyBefore + DA->LastTripNet && S.Ledger.Num() == LedgerBefore + 1 && S.Ledger.Last().Category == TEXT("司机出车") && S.Ledger.Last().Amount == DA->LastTripNet && S.Ledger.Last().Income == DA->LastTripFreight && S.Ledger.Last().Expense == DA->LastTripWage,
					TEXT("sim: cash + ledger entry (司机出车: income=freight, expense=wage, amount=net)"), FString::Printf(TEXT("money %d->%d net=%d"), MoneyBefore, S.Money, DA ? DA->LastTripNet : 0));
				GcCheck(S.DriverTripsTotal == 1 && S.DriverNetTotal == (DA ? DA->LastTripNet : 0) && S.CargoHauled.Num() == 18 && OCargo >= 0 && S.CargoHauled[OCargo] == 1, TEXT("sim: totals + cargo-hauled counter updated"));
				GcCheck(DA && (DA->OrderId.IsEmpty() || DA->ArriveMin > S.GameMinutes), TEXT("sim: after arrival driver is idle or auto-dispatched to the next order"), DA ? ShanhaiCompany::DriverStatusName(S, *DA) : TEXT(""));
				GcCheck(DA && (DA->XP > 0.f || DA->Level > 1), TEXT("sim: driver gains XP from the trip"), DA ? FString::Printf(TEXT("lv=%d xp=%.0f/%.0f"), DA->Level, DA->XP, ShanhaiCompany::DriverXpNeed(*DA)) : TEXT(""));
				{
					const float ExpXp = 60.f + ODist * 2.0f + (DA && DA->LastTripLossPct == 0 ? 20.f : 0.f);
					const bool bXpOk = DA && ((DA->Level == 1 && FMath::IsNearlyEqual(DA->XP, ExpXp, 0.5f)) || (DA->Level == 2 && FMath::IsNearlyEqual(DA->XP, ExpXp - 100.f, 0.5f)));
					GcCheck(bXpOk, TEXT("sim: XP = 60 + 2/km (+20 clean), auto level-up at 100"), FString::Printf(TEXT("dist=%.1f loss=%d lv=%d xp=%.0f exp=%.0f"), ODist, DA ? DA->LastTripLossPct : -1, DA ? DA->Level : -1, DA ? DA->XP : 0.f, ExpXp));
				}
			}
		}
		// ---- duration / skill formulas ----
		{
			FCompanyOrder O; O.DistanceKm = 20.f; O.Freight = 1500; O.CargoType = 0; O.WeightT = 8.f; O.Region = TEXT("chongqing");
			FDriverState D; D.Id = TEXT("drv_zhou"); D.Level = 1; D.Safety = 2; D.Punctual = 0; D.Business = 1;
			FShanhaiCareer Cday = S; Cday.GameMinutes = 10 * 60; // 10:00 (not night / rush)
			const int32 Dur20 = ShanhaiCompany::DriverTripDurationMin(Cday, D, O);
			O.DistanceKm = 30.f; const int32 Dur30 = ShanhaiCompany::DriverTripDurationMin(Cday, D, O);
			D.Punctual = 5; O.DistanceKm = 20.f; const int32 DurFast = ShanhaiCompany::DriverTripDurationMin(Cday, D, O);
			GcCheck(Dur20 >= 90 && Dur20 <= 180 && Dur30 >= 130 && Dur30 <= 260 && DurFast < Dur20, TEXT("sim: 20km ~2.1 game h / 30km ~3 game h; 守时 5 shortens the trip"), FString::Printf(TEXT("20km=%d 30km=%d fast=%d min"), Dur20, Dur30, DurFast));
			D.Punctual = 2; D.Business = 1; O.DistanceKm = 20.f; O.Freight = 2000;
			const int32 F1 = ShanhaiCompany::DriverEffectiveFreight(D, O); D.Business = 5; const int32 F5 = ShanhaiCompany::DriverEffectiveFreight(D, O);
			GcCheck(F5 > F1 && F1 == FMath::RoundToInt(2000.f * 1.04f) && F5 == FMath::RoundToInt(2000.f * 1.20f), TEXT("sim: 商务 skill raises freight (+4%/level)"), FString::Printf(TEXT("b1=%d b5=%d"), F1, F5));
			const int32 W1 = ShanhaiCompany::DriverWageFor(D, 20.f); D.Level = 5; const int32 W5 = ShanhaiCompany::DriverWageFor(D, 20.f);
			GcCheck(W5 > W1, TEXT("sim: wage grows with driver level"), FString::Printf(TEXT("L1=%d L5=%d"), W1, W5));
			FDriverState X; X.Id = TEXT("drv_zhou"); X.Level = 1; X.Safety = 1; X.Punctual = 2; X.Business = 2; X.XP = 0.f;
			ShanhaiCompany::AddDriverXp(X, 100.f);
			GcCheck(X.Level == 2 && X.Safety == 2 && X.Punctual == 2 && X.Business == 2, TEXT("growth: 100 XP -> Lv2, lowest skill (安全) +1"), FString::Printf(TEXT("lv=%d s=%d p=%d b=%d"), X.Level, X.Safety, X.Punctual, X.Business));
			FDriverState Y = X; Y.XP = 0.f; Y.Level = 9; ShanhaiCompany::AddDriverXp(Y, 100000.f);
			GcCheck(Y.Level == 10 && Y.Safety <= 5 && Y.Punctual <= 5 && Y.Business <= 5, TEXT("growth: driver caps at Lv10, skills cap at 5"), FString::Printf(TEXT("lv=%d s=%d p=%d b=%d"), Y.Level, Y.Safety, Y.Punctual, Y.Business));
		}

		// ---- player own-trailer offer: trailer matching + ApplyRun churn ----
		{
			FShanhaiCareer T = C; T.Money = 500000; T.Level = 6;
			ShanhaiCareer::BuyOrUpgradeGarage(T, TEXT("chongqing")); // Lv2 -> 2 slots
			ShanhaiCompany::BuyTractor(T, TEXT("sh_heavy"), TEXT("chongqing"), true);
			ShanhaiCompany::BuyTrailer(T, TEXT("flatbed"), TEXT("chongqing"), true);
			const TArray<FMarketOffer> OO = ShanhaiMarket::OwnTrailerOffers(T);
			bool bOnlyOwned = OO.Num() == 8; const FMarketOffer* Pick = nullptr;
			for (const FMarketOffer& X : OO)
			{
				if (!(X.Def.TrailerMask & 5)) bOnlyOwned = false; // owned: box(1) + flatbed(4)
				if (!Pick && (X.Def.TrailerMask & 4) && !(X.Def.TrailerMask & 1) && X.Def.WeightT <= ShanhaiCompany::EffectiveLoadT(T) + 0.01f && X.Def.MinLevel <= T.Level) Pick = &X; // flatbed-only cargo
			}
			GcCheck(bOnlyOwned && Pick != nullptr, TEXT("own-trailer tab: box+flatbed owned -> 8 offers only for owned trailer types; a takeable flatbed one found"), FString::Printf(TEXT("n=%d"), OO.Num()));
			if (Pick)
			{
				const FString Id = Pick->Def.Id;
				GcCheck(ShanhaiCareer::CanTakeContract(T, Pick->Def, nullptr), TEXT("trailer gate: flatbed current trailer can take a flatbed own-trailer offer"));
				FShanhaiCareer T2 = T; T2.CurrentTrailer = TEXT("tl_1"); // box
				FString Why; const bool bBox = ShanhaiCareer::CanTakeContract(T2, Pick->Def, &Why);
				GcCheck(!bBox && Why.Contains(TEXT("挂车")), TEXT("trailer gate: box current trailer cannot take a flatbed own-trailer offer"), Why);
				const int32 M0 = T.Money; const ShanhaiCareer::FRunOutcome Out = GcSimRun(T, Id);
				GcCheck(Out.bOwnTrailerOffer && Out.Reward > 0 && T.Money == M0 + Out.Reward && T.OwnOrdersDone == 1 && T.OwnChurn == 1 && T.OwnRemoved.Contains(Id), TEXT("own-trailer settlement: paid, OwnOrdersDone=1, churn=1, id removed"), FString::Printf(TEXT("reward=%d own=%d churn=%d"), Out.Reward, T.OwnOrdersDone, T.OwnChurn));
				GcCheck(ShanhaiMarket::OwnTrailerOffers(T).Num() == 8, TEXT("own-trailer churn: 8 rows maintained (removed + replacement)"), FString::Printf(TEXT("n=%d"), ShanhaiMarket::OwnTrailerOffers(T).Num()));
			}
		}
		// ---- dynamic market churn via ApplyRun + company order player acceptance ----
		{
			FShanhaiCareer T = S; T.MarketChurn = 0; T.MarketRemoved.Reset();
			const TArray<FMarketOffer> M0 = ShanhaiMarket::MarketOffers(T);
			const FString DynId = M0[0].Def.Id;
			const int32 R0 = T.MarketRefresh; (void)R0;
			const ShanhaiCareer::FRunOutcome Out = GcSimRun(T, DynId);
			GcCheck(T.MarketRemoved.Contains(DynId) && T.MarketChurn == 1 && ShanhaiMarket::MarketOffers(T).Num() == 16, TEXT("ApplyRun: dynamic offer completed -> removed + churn=1 + 16 rows (replacement)"), FString::Printf(TEXT("churn=%d rows=%d reward=%d"), T.MarketChurn, ShanhaiMarket::MarketOffers(T).Num(), Out.Reward));
			GcCheck(!Out.bOwnTrailerOffer && !Out.bCompanyOrder, TEXT("ApplyRun: base dynamic offer flags (not own/company)"));

			ShanhaiCompany::EnsureOrders(T);
			const FCompanyOrder* Pick = nullptr;
			for (const FCompanyOrder& O : T.CompanyOrders) { if (O.Status == 0 && !O.bOwnTrailer && O.MinLevel <= T.Level && O.WeightT <= ShanhaiCompany::EffectiveLoadT(T) + 0.01f) { Pick = &O; break; } }
			GcCheck(Pick != nullptr, TEXT("company pool: a general order is acceptable by the player (Lv6, sh_light+flatbed 17t)"));
			if (Pick)
			{
				const FString Oid = Pick->Id; const int32 Freight = Pick->Freight;
				GcCheck(ShanhaiCompany::ReserveOrderForPlayer(T, Oid) && ShanhaiCompany::FindOrder(T, Oid)->Status == 2, TEXT("company pool: ReserveOrderForPlayer -> Status 2 (drivers cannot take it)"));
				const int32 DoneBefore = T.CompanyOrdersDone;
				const ShanhaiCareer::FRunOutcome Out2 = GcSimRun(T, Oid);
				GcCheck(Out2.bCompanyOrder && Out2.BaseReward == Freight && T.CompanyOrdersDone == DoneBefore + 1 && ShanhaiCompany::FindOrder(T, Oid) == nullptr, TEXT("company order: player completes it -> base=Freight, CompanyOrdersDone+1, removed from pool"), FString::Printf(TEXT("base=%d freight=%d done=%d"), Out2.BaseReward, Freight, T.CompanyOrdersDone));
			}
		}
		// ---- 18 cargo classes all hauled -> cargo18 ----
		{
			FShanhaiCareer T = C; T.Money = 500000; T.Level = 6; T.MarketRefresh = 0; T.MarketRemoved.Reset(); T.MarketChurn = 0; T.OwnRemoved.Reset(); T.OwnChurn = 0;
			ShanhaiCompany::EnsureOrders(T);
			// 12 base classes via legacy contracts (one per class)
			static const TCHAR* LegacyByClass[12] = { TEXT("hw_night"), TEXT("hw_express"), TEXT("mtn_cold"), TEXT("city_run"), TEXT("mtn_ceramic"), TEXT("hw_precision"), TEXT("mtn_pharma"), TEXT("mtn_flower"), TEXT("mtn_furn"), TEXT("mtn_tea"), TEXT("coast_seafood"), TEXT("hw_elec") };
			for (int32 i = 0; i < 12; ++i) GcSimRun(T, LegacyByClass[i]);
			// 6 new classes via company dedicated orders (all 3 trailer types owned)
			ShanhaiCareer::BuyOrUpgradeGarage(T, TEXT("chongqing"));
			ShanhaiCareer::BuyOrUpgradeGarage(T, TEXT("chongqing")); // Lv3
			ShanhaiCompany::BuyTrailer(T, TEXT("reefer"), TEXT("chongqing"), false);
			ShanhaiCompany::BuyTrailer(T, TEXT("flatbed"), TEXT("chongqing"), false);
			auto AllNewHauled = [&T]() { for (int32 i = 12; i < 18; ++i) if (T.CargoHauled[i] == 0) return false; return true; };
			for (int32 Round = 0; Round < 40 && !AllNewHauled(); ++Round)
			{
				ShanhaiCompany::EnsureOrders(T);
				TArray<FString> Take; bool bAnyMissing = false;
				for (const FCompanyOrder& O : T.CompanyOrders) { if (O.Status == 0 && O.bOwnTrailer && O.CargoType >= 12 && O.CargoType <= 17 && O.MinLevel <= T.Level && O.WeightT <= 29.f) { Take.AddUnique(FString::Printf(TEXT("%d"), O.CargoType)); if (T.CargoHauled[O.CargoType] == 0) bAnyMissing = true; } }
				if (!bAnyMissing)
				{
					// the current dedicated batch has no order for any still-missing class -> regenerate a fresh dedicated batch
					T.CompanyOrders.RemoveAll([](const FCompanyOrder& O) { return O.bOwnTrailer && O.Status == 0; });
					T.MarketRefresh++;
					ShanhaiCompany::EnsureOrders(T);
					continue;
				}
				for (const FString& CT : Take)
				{
					const int32 CI = FCString::Atoi(*CT);
					if (T.CargoHauled[CI] > 0) continue;
					for (const FCompanyOrder& O : T.CompanyOrders) { if (O.Status == 0 && O.bOwnTrailer && O.CargoType == CI) { const FString Oid = O.Id; GcSimRun(T, Oid); break; } }
				}
			}
			int32 Have = 0; FString Miss; for (int32 i = 0; i < 18; ++i) { if (T.CargoHauled[i] > 0) Have++; else Miss += FString::Printf(TEXT("%d "), i); }
			GcCheck(Have == 18 && T.Achievements.Contains(TEXT("cargo18")), TEXT("18 cargo classes all hauled -> achievement cargo18"), FString::Printf(TEXT("classes=%d/18 missing=[%s] orders=%d seq=%d"), Have, *Miss, T.CompanyOrders.Num(), T.OrderSeq));
			C = T;
		}

		// ---- save/load round-trip of v5 state ----
		{
			const FString Raw = ShanhaiCareer::ToJson(S);
			FShanhaiCareer L; FString Why;
			const bool bOk = ShanhaiCareer::ParseJson(Raw, L, &Why);
			const bool bEq = bOk && L.Version == 5 && L.Money == S.Money && L.GameMinutes == S.GameMinutes && L.TractorUnits.Num() == S.TractorUnits.Num() && L.TrailerUnits.Num() == S.TrailerUnits.Num() && L.DriverStates.Num() == S.DriverStates.Num()
				&& L.CompanyOrders.Num() == S.CompanyOrders.Num() && L.Ledger.Num() == S.Ledger.Num() && L.DriverTripsTotal == S.DriverTripsTotal && L.DriverNetTotal == S.DriverNetTotal && L.CargoHauled == S.CargoHauled
				&& L.DriverStates[0].Id == S.DriverStates[0].Id && L.CompanyOrders[0].Id == S.CompanyOrders[0].Id && L.Ledger.Last().Amount == S.Ledger.Last().Amount && L.Ledger.Last().Title == S.Ledger.Last().Title;
			GcCheck(bEq, TEXT("v5 JSON round-trip: fleet/drivers/orders/ledger/cargo/totals identical"), FString::Printf(TEXT("ok=%d %s"), bOk ? 1 : 0, *Why));
			FShanhaiCareer Bad;
			GcCheck(!ShanhaiCareer::ParseJson(TEXT("{\"version\":5,\"money\":\"lots\"}"), Bad, &Why), TEXT("v5 JSON: illegal money type rejected (backup fallback path)"));
			// resume snapshot round-trip
			FResumeState R; R.bActive = true; R.ContractId = TEXT("feat_cq_libazi"); R.CityId = TEXT("chongqing"); R.FromCity = TEXT("chongqing"); R.ToCity = TEXT("chongqing");
			R.Mode = 0; R.StopIndex = 1; R.TruckS = 1234.5f; R.PosX = 10.f; R.PosY = 20.f; R.Yaw = 0.5f; R.CargoIntegrity = 97.f; R.ElapsedSec = 55.f; R.FuelLeft = 0.6f; R.Hits = 1; R.SavedGameMin = S.GameMinutes;
			L.Resume = R;
			FShanhaiCareer L2;
			const bool bR = ShanhaiCareer::ParseJson(ShanhaiCareer::ToJson(L), L2, nullptr);
			GcCheck(bR && L2.Resume.bValid() && L2.Resume.ContractId == R.ContractId && L2.Resume.StopIndex == 1 && FMath::IsNearlyEqual(L2.Resume.TruckS, 1234.5f, 0.01f) && FMath::IsNearlyEqual(L2.Resume.PosX, 10.f, 0.01f) && FMath::IsNearlyEqual(L2.Resume.Yaw, 0.5f, 0.01f) && L2.Resume.CargoIntegrity == 97.f && L2.Resume.Hits == 1,
				TEXT("resume snapshot round-trip: contract/city/S/Pos/Yaw/stop/cargo/elapsed/fuel/hits"));
			FShanhaiContractDef RD;
			GcCheck(ShanhaiCompany::HasResume(L2) && ShanhaiCompany::ResumeContractDef(L2, RD) && RD.Id == TEXT("feat_cq_libazi"), TEXT("resume: contract id resolves to a contract def after load"));
			ShanhaiCompany::ClearResume(L2);
			GcCheck(!ShanhaiCompany::HasResume(L2) && !ShanhaiCompany::ResumeContractDef(L2, RD), TEXT("resume: ClearResume clears the snapshot"));
		}

		// ---- achievements: M5 high-tier + fixed all_routes ----
		{
			FShanhaiCareer A = C; A.Money = 500000;
			ShanhaiCompany::EnsureOrders(A);
			// all_routes: one run in each of cq / xa / cd / corridor
			GcSimRun(A, TEXT("feat_cq_libazi")); GcSimRun(A, TEXT("feat_xa_dayanta")); GcSimRun(A, TEXT("feat_cd_panda")); GcSimRun(A, TEXT("feat_cor_chengyu"));
			GcCheck(ShanhaiCareer::CityRunCount(A, TEXT("chongqing")) >= 1 && ShanhaiCareer::CityRunCount(A, TEXT("xian")) >= 1 && ShanhaiCareer::CityRunCount(A, TEXT("chengdu")) >= 1 && ShanhaiCareer::CityRunCount(A, TEXT("corridor")) >= 1 && A.Achievements.Contains(TEXT("all_routes")),
				TEXT("achievement all_routes (fixed): cq/xa/cd/corridor each >=1 run"), ShanhaiCareer::AchievementProgress(A, TEXT("all_routes")));
			// 重庆 4 支路
			ShanhaiCareer::NotifyRoad(A, TEXT("chongqing"), TEXT("cq_airport_loop"), nullptr);
			ShanhaiCareer::NotifyRoad(A, TEXT("chongqing"), TEXT("cq_guanyinqiao_loop"), nullptr);
			ShanhaiCareer::NotifyRoad(A, TEXT("chongqing"), TEXT("cq_nanbin_loop"), nullptr);
			ShanhaiCareer::NotifyRoad(A, TEXT("chongqing"), TEXT("cq_ciqikou_loop"), nullptr);
			GcCheck(A.Achievements.Contains(TEXT("cq_branches")), TEXT("achievement cq_branches (4 Chongqing branch roads)"));
			// high-tier company achievements via state probes (all rules in EvaluateMeta)
			A.Level = 10; A.UpPower = 0; A.Money = 150000;
			for (int32 i = 0; i < 8; ++i) { FTractorUnit U; U.Uid = FString::Printf(TEXT("probe_tr_%d"), i); U.ModelId = (i % 4 == 0) ? TEXT("sh_light") : ((i % 4 == 1) ? TEXT("sh_mid") : ((i % 4 == 2) ? TEXT("sh_eco") : TEXT("sh_heavy"))); U.CityId = TEXT("chongqing"); A.TractorUnits.Add(U); }
			// ensure the 4 models are owned (7 probe + original sh_light + xian sh_mid etc.)
			for (const TCHAR* M : { TEXT("sh_light"), TEXT("sh_mid"), TEXT("sh_eco"), TEXT("sh_heavy") }) { bool bHas = false; for (const FTractorUnit& U : A.TractorUnits) if (U.ModelId == M) bHas = true; if (!bHas) { FTractorUnit U; U.Uid = FString::Printf(TEXT("probe_%s"), M); U.ModelId = M; U.CityId = TEXT("chongqing"); A.TractorUnits.Add(U); } }
			{ FTrailerUnit Tr; Tr.Uid = TEXT("probe_reefer"); Tr.TypeId = TEXT("reefer"); Tr.CityId = TEXT("chongqing"); A.TrailerUnits.Add(Tr); FTrailerUnit Tf; Tf.Uid = TEXT("probe_flatbed"); Tf.TypeId = TEXT("flatbed"); Tf.CityId = TEXT("chongqing"); A.TrailerUnits.Add(Tf); }
			A.GaragesV4 = { TEXT("chongqing|3"), TEXT("xian|3"), TEXT("chengdu|3") };
			for (int32 i = 0; i < 9; ++i) { const FString Id = FString::Printf(TEXT("probe_drv_%d"), i); FDriverState D; D.Id = Id; D.bHired = true; A.DriverStates.Add(D); A.HiredDrivers.Add(Id); }
			A.OwnOrdersDone = 12; A.TrailersBought = 3; A.TractorsBought = 9;
			A.DriverTripsTotal = 1; A.DriverNetTotal = 500;
			A.CargoHauled.SetNumZeroed(18); for (int32 i = 0; i < 18; ++i) A.CargoHauled[i] = 1;
			A.Achievements.Remove(TEXT("cq_branches")); // keep the real branch achievement from the NotifyRoad check above
			const TArray<FString> NewAch = ShanhaiCareer::EvaluateMeta(A);
			for (const TCHAR* Id : { TEXT("first_driver"), TEXT("first_trailer"), TEXT("first_driver_trip"), TEXT("fleet9"), TEXT("cargo18"), TEXT("company_lv10"), TEXT("driver9"), TEXT("trailer3"), TEXT("tractor4"), TEXT("garage_max"), TEXT("own_order10"), TEXT("capital100k") })
			{
				if (!A.Achievements.Contains(Id)) GcCheck(false, TEXT("M5 achievement unlocked"), Id);
			}
			GcCheck(A.Achievements.Contains(TEXT("fleet9")) && A.Achievements.Contains(TEXT("driver9")) && A.Achievements.Contains(TEXT("garage_max")) && A.Achievements.Contains(TEXT("tractor4")) && A.Achievements.Contains(TEXT("trailer3")) && A.Achievements.Contains(TEXT("capital100k")) && A.Achievements.Contains(TEXT("company_lv10")) && A.Achievements.Contains(TEXT("own_order10")),
				TEXT("M5 high-tier achievements: fleet9/driver9/garage_max/tractor4/trailer3/capital100k/company_lv10/own_order10"), FString::Printf(TEXT("new=%d total=%d/%d"), NewAch.Num(), A.Achievements.Num(), ShanhaiCareer::Achievements().Num()));
			GcCheck(FString(ShanhaiCareer::AchievementGroup(TEXT("cq_branches"))) == TEXT("探索") && FString(ShanhaiCareer::AchievementGroup(TEXT("fleet9"))) == TEXT("经营") && !ShanhaiCareer::AchievementProgress(A, TEXT("fleet9")).IsEmpty(), TEXT("achievement group/progress cover M5 ids"));
		}

		// ---- unified tech upgrades (old three upgrades migrated, single source UpPower/UpTank/UpComfort) ----
		{
			FShanhaiCareer T = C; T.Money = 500000;
			auto R = ShanhaiCompany::BuyTechUpgrade(T, ShanhaiCompany::TechPower);
			GcCheck(R.bOk && R.Cost == 6000 && T.UpPower == 1 && T.Money == 494000 && T.Ledger.Last().Category == TEXT("技术升级"), TEXT("tech: 动力调校 Lv1 costs 6000; UpPower 1; ledger 技术升级"), R.Msg);
			R = ShanhaiCompany::BuyTechUpgrade(T, ShanhaiCompany::TechFuel);
			GcCheck(R.bOk && R.Cost == 6000 && T.UpTank == 1, TEXT("tech: 节油系统 Lv1 costs 6000; UpTank 1"));
			R = ShanhaiCompany::BuyTechUpgrade(T, ShanhaiCompany::TechClean);
			GcCheck(R.bOk && T.UpComfort == 1, TEXT("tech: 洁净座舱 Lv1; UpComfort 1"));
			T.UpComfort = 3; R = ShanhaiCompany::BuyTechUpgrade(T, ShanhaiCompany::TechClean);
			GcCheck(!R.bOk && R.Msg.Contains(TEXT("最高")), TEXT("tech: Lv3 is max, further upgrade rejected"), R.Msg);
			T.UpPower = 0; T.UpComfort = 0; T.UpTank = 0; T.Money = 500000;
			for (int32 i = 0; i < 3; ++i) ShanhaiCompany::BuyTechUpgrade(T, ShanhaiCompany::TechPower);
			GcCheck(T.UpPower == 3 && T.Money == 500000 - 6000 - 10000 - 16000, TEXT("tech: Lv1/2/3 costs 6000/10000/16000"), FString::Printf(TEXT("lv=%d money=%d"), T.UpPower, T.Money));
			// clean bonus effect: UpComfort 3 -> +24% clean bonus
			FShanhaiCareer K1 = ShanhaiCareer::Defaults(); FShanhaiCareer K2 = K1; K2.UpComfort = 3;
			const ShanhaiCareer::FRunOutcome O1 = GcSimRun(K1, TEXT("feat_cq_libazi")); const ShanhaiCareer::FRunOutcome O2 = GcSimRun(K2, TEXT("feat_cq_libazi"));
			GcCheck(O2.CleanBonus > O1.CleanBonus && O2.WeatherBonus == 0 && O1.WeatherBonus == 0, TEXT("single economy: tech 洁净 raises CleanBonus; legacy WeatherBonus retired (0)"), FString::Printf(TEXT("clean %d->%d weather=%d"), O1.CleanBonus, O2.CleanBonus, O2.WeatherBonus));
		}

		// ---- garage cost table + loan ledger ----
		{
			FShanhaiCareer T = ShanhaiCareer::Defaults(); T.Money = 500000;
			auto R = ShanhaiCareer::BuyOrUpgradeGarage(T, TEXT("xian")); GcCheck(R.bOk && R.Cost == 32000 && ShanhaiCareer::GarageLevel(T, TEXT("xian")) == 1, TEXT("garage: xian Lv1 costs 32000"));
			R = ShanhaiCareer::BuyOrUpgradeGarage(T, TEXT("chengdu")); GcCheck(R.bOk && R.Cost == 36000, TEXT("garage: chengdu Lv1 costs 36000"));
			R = ShanhaiCareer::BuyOrUpgradeGarage(T, TEXT("xian")); GcCheck(R.bOk && R.Cost == 12000 && ShanhaiCareer::GarageLevel(T, TEXT("xian")) == 2, TEXT("garage: xian Lv1->2 costs 12000"));
			R = ShanhaiCareer::BuyOrUpgradeGarage(T, TEXT("xian")); GcCheck(R.bOk && R.Cost == 20000 && ShanhaiCareer::GarageLevel(T, TEXT("xian")) == 3, TEXT("garage: xian Lv2->3 costs 20000"));
			R = ShanhaiCareer::Borrow(T, 5000); GcCheck(R.bOk && T.LoanBalance == 5000 && T.Ledger.Last().Category == TEXT("贷款") && T.Ledger.Last().Amount == 5000, TEXT("loan: Borrow(5000) -> ledger 贷款 +5000"));
			R = ShanhaiCareer::Repay(T, 2000); GcCheck(R.bOk && T.LoanBalance == 3000 && T.Ledger.Last().Category == TEXT("还款") && T.Ledger.Last().Amount == -2000, TEXT("loan: Repay(2000) -> ledger 还款 -2000"));
		}
		GcNote(FString::Printf(TEXT("M5 company checks done: %s"), *ShanhaiCompany::DebugSummaryV5(S)));
	}

}

// =========================================================================================================================
//  Page entry points + multi-stop state machine
// =========================================================================================================================

void AShanhaiGameMode::EnterMarket(int32 Tab)
{
	// M5: market refresh is on the game clock; persist when a refresh/daily reset happened.
	const int32 BeforeRefresh = Career.MarketRefresh; const int32 BeforeDay = Career.DailyDay;
	ShanhaiMarket::EnsureFresh(Career, 0);
	if (Career.MarketRefresh != BeforeRefresh || Career.DailyDay != BeforeDay) { SaveCareer(TEXT("market_refresh")); }
	State = EShanhaiState::Market;
	Ui.MarketTab = FMath::Clamp(Tab, 0, 3);
	Ui.MarketSel = 0; Ui.MarketScroll = 0;
	Ui.MarketCity = 0; Ui.MarketCargo = 0; Ui.MarketSort = 0; Ui.MarketMaxOnly = 0;
	if (PC) { PC->bShowMouseCursor = true; }
	bSettingsOpen = false;
	if (!bAutoQuit && SndClick) UGameplayStatics::PlaySound2D(this, SndClick, 0.30f * MasterVolume, 1.08f);
	UE_LOG(LogTemp, Display, TEXT("[GC] EnterMarket tab=%d day=%d refresh=%d churn=%d offers=%d own=%d"), Ui.MarketTab, Career.MarketDay, Career.MarketRefresh, Career.MarketChurn, ShanhaiMarket::MarketOffers(Career).Num(), ShanhaiMarket::OwnTrailerOffers(Career).Num());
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
	// M5: the old GarageOps page is retired; fleet / trailers / drivers / finance / ledger live in the Company page.
	EnterCompany(CityIdx == 0 ? 0 : (CityIdx == 1 ? 1 : 2));
}

void AShanhaiGameMode::CloseGameplayPage()
{
	// M5: Market / Explore / Company close back to the world menu (never the retired M3 garage hub).
	if (!bAutoQuit && SndClick) UGameplayStatics::PlaySound2D(this, SndClick, 0.28f * MasterVolume, 0.94f);
	if (bWorldMode || bWorldMenu) { EnterWorldMenu(); }
	else { ReturnToMenu(); }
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
		if (bTab)
		{
			const int32 OldTab = Ui.MarketTab;
			Ui.MarketTab = (Ui.MarketTab + 1) % ShanhaiGameplayUi::MarketTabCount;
			Ui.MarketSel = 0; Ui.MarketScroll = 0;
			if (Ui.MarketTab != OldTab && Ui.MarketTab == 3) { Ui.MarketCargo = 0; Ui.MarketCity = 0; Ui.MarketMaxOnly = 0; Ui.MarketSort = 0; }
			List = ListNow();
		}
		for (int32 t = 0; t < ShanhaiGameplayUi::MarketTabCount; ++t)
		{
			if (bMouseClick && Click(84.f + t * 208.f, 106.f, 196.f, 40.f))
			{
				if (t != Ui.MarketTab && t == 3) { Ui.MarketCargo = 0; Ui.MarketCity = 0; Ui.MarketMaxOnly = 0; Ui.MarketSort = 0; }
				Ui.MarketTab = t; Ui.MarketSel = 0; Ui.MarketScroll = 0; List = ListNow();
			}
		}
		// filters (market + featured tabs)
		if (Ui.MarketTab != 1)
		{
			for (int32 c = 0; c < 5; ++c) { if (bMouseClick && Click(84.f + c * 86.f, 162.f, 80.f, 30.f)) { Ui.MarketCity = c; Ui.MarketSel = 0; Ui.MarketScroll = 0; List = ListNow(); } }
			if (bMouseClick && Click(520.f, 162.f, 150.f, 30.f)) { Ui.MarketCargo = (Ui.MarketCargo + 1) % 19; Ui.MarketSel = 0; Ui.MarketScroll = 0; List = ListNow(); }
			if (bMouseClick && Click(680.f, 162.f, 130.f, 30.f)) { Ui.MarketSort = (Ui.MarketSort + 1) % 4; Ui.MarketSel = 0; Ui.MarketScroll = 0; List = ListNow(); }
			if (bMouseClick && Click(820.f, 162.f, 110.f, 30.f)) { Ui.MarketMaxOnly = Ui.MarketMaxOnly ? 0 : 1; Ui.MarketSel = 0; Ui.MarketScroll = 0; List = ListNow(); }
			if (bLeft) { Ui.MarketCity = (Ui.MarketCity + 4) % 5; Ui.MarketSel = 0; Ui.MarketScroll = 0; List = ListNow(); }
			if (bRight) { Ui.MarketCity = (Ui.MarketCity + 1) % 5; Ui.MarketSel = 0; Ui.MarketScroll = 0; List = ListNow(); }
			if (PC->WasInputKeyJustPressed(EKeys::Z)) { Ui.MarketCargo = (Ui.MarketCargo + 18) % 19; Ui.MarketSel = 0; Ui.MarketScroll = 0; List = ListNow(); }
			if (PC->WasInputKeyJustPressed(EKeys::X)) { Ui.MarketCargo = (Ui.MarketCargo + 1) % 19; Ui.MarketSel = 0; Ui.MarketScroll = 0; List = ListNow(); }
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
			const int32 MaxScroll = ShanhaiGameplayUi::AchievementsMaxScroll(); // M5: 35 achievements -> dynamic scroll range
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
			// M5 audit fix: the old GarageOps borrow/repay buttons are drawn at y=700..738 (not 800..836).
			if (Click(100.f, 700.f, 252.f, 38.f)) { Ui.GarageOpsSel = 13; ApplyGarageAction(13); return true; }
			if (Click(364.f, 700.f, 252.f, 38.f)) { Ui.GarageOpsSel = 14; ApplyGarageAction(14); return true; }
		}
		if (bEnter) ApplyGarageAction(Ui.GarageOpsSel);
		return true;
	}
}

// =========================================================================================================================
//  M5: save slots page / company page / game clock / resume / input (career-company)
// =========================================================================================================================

void AShanhaiGameMode::RefreshSlotCards()
{
	const FString Dir = FPaths::ProjectSavedDir();
	const TArray<ShanhaiSaveSlots::FSlotMeta> L = ShanhaiSaveSlots::ListSlots(Dir);
	Ui.SlotCards.Reset();
	for (const ShanhaiSaveSlots::FSlotMeta& M : L)
	{
		FShanhaiSlotCardUi C;
		C.Slot = M.Slot; C.bExists = M.bExists; C.bCorrupt = M.bCorrupt; C.bLegacy = M.bLegacy; C.bHasBackup = M.bHasBackup;
		C.Money = M.Money; C.Level = M.Level; C.Brand = M.Brand; C.BackupCount = M.BackupCount;
		C.CompanyName = M.CompanyName; C.BrandName = M.BrandName; C.SavedAtLabel = M.SavedAtLabel; C.PlayLabel = M.PlayLabel;
		C.GameTimeLabel = M.GameTimeLabel; C.StatusLabel = M.StatusLabel; C.NoteLabel = M.NoteLabel;
		Ui.SlotCards.Add(C);
	}
	Ui.SlotSel = FMath::Clamp(Ui.SlotSel, 0, ShanhaiSaveSlots::NumSlots - 1);
	Ui.bHasResume = ShanhaiCompany::HasResume(Career);
	if (Ui.bHasResume)
	{
		const FResumeState& R = Career.Resume;
		FShanhaiContractDef D;
		const bool bDef = ShanhaiMarket::ResolveContract(Career, R.ContractId, D);
		Ui.ResumeLabel = FString::Printf(TEXT("继续本趟 · %s · %s · 站点 %d/%d"), bDef ? *D.Title : *R.ContractId, *ShanhaiGameplayUi::CityLabel(R.CityId),
			FMath::Min(R.StopIndex + 1, bDef ? FMath::Max(1, D.Stops.Num()) : 1), bDef ? D.Stops.Num() : 1);
	}
	else { Ui.ResumeLabel.Reset(); }
}

void AShanhaiGameMode::RefreshSlotBackups()
{
	const int32 Slot = FMath::Clamp(Ui.SlotSel, 0, ShanhaiSaveSlots::NumSlots - 1) + 1;
	Ui.SlotBackupLabels.Reset();
	const TArray<ShanhaiSaveSlots::FBackupInfo> B = ShanhaiSaveSlots::ListBackups(FPaths::ProjectSavedDir(), Slot);
	for (const ShanhaiSaveSlots::FBackupInfo& X : B) Ui.SlotBackupLabels.Add(X.Label);
	if (Ui.SlotBackupLabels.Num() == 0) Ui.SlotBackupLabels.Add(TEXT("该槽暂无备份"));
	Ui.SlotBackupSel = FMath::Clamp(Ui.SlotBackupSel, 0, FMath::Max(0, Ui.SlotBackupLabels.Num() - 1));
}

void AShanhaiGameMode::EnterSaveSlots()
{
	if (!bWorldMenu) { EnterWorldMenu(); }
	State = EShanhaiState::Slots;
	Ui.SlotModal = 0; Ui.SlotInput.Reset(); Ui.SlotBackupSel = 0; Ui.SlotModalTitle.Reset(); Ui.SlotModalSub.Reset();
	if (CurrentSlot >= 1) Ui.SlotSel = FMath::Clamp(CurrentSlot - 1, 0, ShanhaiSaveSlots::NumSlots - 1);
	else { const int32 Last = ShanhaiSaveSlots::LastUsedSlot(FPaths::ProjectSavedDir()); Ui.SlotSel = Last >= 1 ? Last - 1 : 0; }
	if (PC) PC->bShowMouseCursor = true;
	bSettingsOpen = false;
	Ui.SlotBrand = FMath::Clamp(Career.Brand, 0, 2);
	Ui.SlotModalInputMax = 12;
	RefreshSlotCards();
	RefreshSlotBackups();
	UE_LOG(LogTemp, Display, TEXT("[GC] EnterSaveSlots sel=%d current=%d cards=%d resume=%d"), Ui.SlotSel, CurrentSlot, Ui.SlotCards.Num(), Ui.bHasResume ? 1 : 0);
}

bool AShanhaiGameMode::EnterCompany(int32 Tab)
{
	if (!bWorldMode && !bWorldMenu) { EnterWorldMenu(); }
	State = EShanhaiState::Company;
	Ui.CompanyTab = FMath::Clamp(Tab, 0, 5);
	Ui.CompanyRow = 0; Ui.CompanyScroll = 0; Ui.CompanyModal = 0; Ui.CompanyModalTitle.Reset(); Ui.CompanyModalSub.Reset();
	if (PC) PC->bShowMouseCursor = true;
	bSettingsOpen = false;
	ShanhaiCompany::EnsureOrders(Career);
	// M5: returning to the garage / company page applies the >=120 game-second refresh rule and persists it.
	if (ShanhaiMarket::OnEnterGarage(Career, 0)) { SaveCareer(TEXT("garage_refresh")); }
	RefreshCompanyUi();
	if (!bAutoQuit && SndClick) UGameplayStatics::PlaySound2D(this, SndClick, 0.30f * MasterVolume, 1.08f);
	UE_LOG(LogTemp, Display, TEXT("[GC] EnterCompany tab=%d | %s"), Ui.CompanyTab, *ShanhaiCompany::DebugSummaryV5(Career));
	return true;
}

void AShanhaiGameMode::RefreshCompanyUi()
{
	Ui.CompanyTab = FMath::Clamp(Ui.CompanyTab, 0, 5);
	Ui.CompanyCity = FMath::Clamp(Ui.CompanyCity, 0, 2);
	// 公司起步 ① 取旧挂车：打开"挂车"tab 且已挂上挂车即完成
	if (Ui.CompanyTab == 2 && !Career.CurrentTrailer.IsEmpty() && !(Career.GuideMask & 1)) { Career.GuideMask |= 1; }
	Ui.bHasResume = ShanhaiCompany::HasResume(Career);
	if (Ui.bHasResume)
	{
		const FResumeState& R = Career.Resume;
		FShanhaiContractDef D;
		const bool bDef = ShanhaiMarket::ResolveContract(Career, R.ContractId, D);
		Ui.ResumeLabel = FString::Printf(TEXT("继续本趟 · %s · %s · 站点 %d/%d"), bDef ? *D.Title : *R.ContractId, *ShanhaiGameplayUi::CityLabel(R.CityId),
			FMath::Min(R.StopIndex + 1, bDef ? FMath::Max(1, D.Stops.Num()) : 1), bDef ? D.Stops.Num() : 1);
	}
	else { Ui.ResumeLabel.Reset(); }
	const int32 Rows = ShanhaiGameplayUi::BuildCompanyRows(Career, Ui.CompanyTab, Ui.CompanyCity).Num();
	Ui.CompanyRow = FMath::Clamp(Ui.CompanyRow, 0, FMath::Max(0, Rows - 1));
	const int32 MaxScroll = ShanhaiGameplayUi::CompanyMaxScroll(Career, Ui.CompanyTab, Ui.CompanyCity);
	Ui.CompanyScroll = FMath::Clamp(Ui.CompanyScroll, 0, MaxScroll);
	// keep the selected row inside the visible window
	const int32 Vis = FMath::Max(1, ShanhaiGameplayUi::CompanyRowsVisibleFor(Ui.CompanyTab));
	if (Ui.CompanyRow < Ui.CompanyScroll) Ui.CompanyScroll = Ui.CompanyRow;
	if (Ui.CompanyRow >= Ui.CompanyScroll + Vis) Ui.CompanyScroll = Ui.CompanyRow - Vis + 1;
	Ui.CompanyScroll = FMath::Clamp(Ui.CompanyScroll, 0, MaxScroll);
}

bool AShanhaiGameMode::LoadSlotAndEnter(int32 Slot)
{
	const FString Dir = FPaths::ProjectSavedDir();
	FShanhaiCareer C; FString Msg;
	if (!ShanhaiSaveSlots::LoadSlot(Dir, Slot, C, &Msg))
	{
		ShowToast(TEXT("读取失败"), Msg, GcAmber, 3.0f);
		return false;
	}
	Career = C;
	CurrentSlot = Slot;
	Money = Career.Money; TruckRuns = Career.TruckRuns; CanalRuns = Career.CanalRuns; BestTruck = Career.BestTruck; BestCanal = Career.BestCanal;
	ShanhaiSaveSlots::ApplyGlobalSettings(Dir, Career);
	ShanhaiSaveSlots::SetLastUsedSlot(Dir, Slot);
	QualityPreset = FMath::Clamp(Career.Quality, 0, 2);
	MasterVolume = FMath::Clamp((float)Career.Volume / 100.f, 0.f, 1.f);
	Bench.ApplyPreset(GetWorld(), QualityPreset);
	ShanhaiCompany::EnsureOrders(Career);
	bResumePromptShown = false;
	UE_LOG(LogTemp, Display, TEXT("[GC] LoadSlot %d ok: %s | %s"), Slot, *Msg, *ShanhaiCompany::DebugSummaryV5(Career));
	if (ShanhaiCompany::HasResume(Career))
	{
		// M5: "继续本趟 / 放弃回车库" prompt on the save-slot page (SlotModal=6).
		EnterSaveSlots();
		Ui.SlotSel = FMath::Clamp(Slot - 1, 0, ShanhaiSaveSlots::NumSlots - 1);
		Ui.SlotModal = 6;
		Ui.bHasResume = true;
		RefreshSlotCards();
		ShowToast(TEXT("发现未完成行程"), TEXT("继续本趟，或放弃并回车库"), GcAmber, 3.0f);
		return true;
	}
	EnterWorldMenu();
	ShowToast(TEXT("已读取存档"), Msg, GcTeal, 2.4f);
	return true;
}

bool AShanhaiGameMode::NewCareerInSlot(int32 Slot, const FString& Name, int32 Brand)
{
	const FString Dir = FPaths::ProjectSavedDir();
	if (Slot < 1 || Slot > ShanhaiSaveSlots::NumSlots) { ShowToast(TEXT("新建失败"), TEXT("无效存档槽"), GcAmber, 2.2f); return false; }
	if (ShanhaiSaveSlots::GetSlot(Dir, Slot).bExists) { ShowToast(TEXT("该槽已有存档"), TEXT("请选择空槽，或先删除/读取该槽"), GcAmber, 2.6f); return false; }
	FString Why;
	if (!ShanhaiCompany::ValidateCompanyName(Name, &Why)) { ShowToast(TEXT("公司名不合规"), Why, GcAmber, 2.4f); return false; }
	FShanhaiCareer C = ShanhaiCompany::NewCareer(Name.TrimStartAndEnd(), Brand, ShanhaiMarket::TodayKey());
	ShanhaiSaveSlots::ApplyGlobalSettings(Dir, C);
	Career = C;
	CurrentSlot = Slot;
	Money = Career.Money; TruckRuns = Career.TruckRuns; CanalRuns = Career.CanalRuns; BestTruck = Career.BestTruck; BestCanal = Career.BestCanal;
	QualityPreset = FMath::Clamp(Career.Quality, 0, 2);
	MasterVolume = FMath::Clamp((float)Career.Volume / 100.f, 0.f, 1.f);
	Bench.ApplyPreset(GetWorld(), QualityPreset);
	ShanhaiMarket::EnsureFresh(Career, 0);
	FString Msg;
	const bool bOk = ShanhaiSaveSlots::SaveSlot(Dir, Slot, Career, &Msg);
	ShanhaiSaveSlots::SetLastUsedSlot(Dir, Slot);
	Ui.SlotModal = 0; Ui.SlotInput.Reset(); Ui.SlotModalTitle.Reset(); Ui.SlotModalSub.Reset();
	RefreshSlotCards();
	if (!bOk) { ShowToast(TEXT("新建失败"), Msg, GcAmber, 2.8f); return false; }
	EnterWorldMenu();
	ShowToast(TEXT("公司成立 · ") + Career.CompanyName, FString::Printf(TEXT("存档 %d · %s · 资金 ¥%d · 品牌 %s"), Slot, *ShanhaiCompany::GameTimeLabel(Career), Career.Money, ShanhaiCareer::BrandName(Career.Brand)), GcTeal, 3.2f);
	UE_LOG(LogTemp, Display, TEXT("[GC] NewCareer slot=%d %s | %s"), Slot, *Career.CompanyName, *ShanhaiCompany::DebugSummaryV5(Career));
	return true;
}

bool AShanhaiGameMode::SaveToCurrentSlot(const TCHAR* Where)
{
	if (CurrentSlot < 1) { ShowToast(TEXT("尚未选择存档槽"), TEXT("请先在存档页新建或读取一个存档"), GcAmber, 2.4f); return false; }
	if (State == EShanhaiState::Playing) { SaveResumeSnapshot(); }
	const bool bOk = SaveCareer(Where ? Where : TEXT("manual"));
	if (bOk) { RefreshSlotCards(); ShowToast(TEXT("已保存"), FString::Printf(TEXT("存档 %d · %s · 资金 ¥%d"), CurrentSlot, *Career.CompanyName, Career.Money), GcTeal, 1.8f); }
	return bOk;
}

bool AShanhaiGameMode::SaveAsSlot(int32 Slot)
{
	const FString Dir = FPaths::ProjectSavedDir();
	if (Slot < 1 || Slot > ShanhaiSaveSlots::NumSlots) { ShowToast(TEXT("另存失败"), TEXT("无效存档槽"), GcAmber, 2.2f); return false; }
	if (ShanhaiSaveSlots::GetSlot(Dir, Slot).bExists) { ShowToast(TEXT("目标槽已有存档"), TEXT("另存为只能写入空槽"), GcAmber, 2.4f); return false; }
	if (State == EShanhaiState::Playing) { SaveResumeSnapshot(); }
	FString Msg;
	const bool bOk = ShanhaiSaveSlots::SaveSlotAs(Dir, Slot, Career, &Msg);
	if (bOk)
	{
		CurrentSlot = Slot;
		ShanhaiSaveSlots::SetLastUsedSlot(Dir, Slot);
		RefreshSlotCards();
		ShowToast(TEXT("已另存为"), FString::Printf(TEXT("存档 %d · %s"), Slot, *Career.CompanyName), GcTeal, 2.4f);
	}
	else { ShowToast(TEXT("另存失败"), Msg, GcAmber, 2.6f); }
	return bOk;
}

bool AShanhaiGameMode::DeleteSlot(int32 Slot)
{
	const FString Dir = FPaths::ProjectSavedDir();
	FString Msg;
	const bool bOk = ShanhaiSaveSlots::DeleteSlot(Dir, Slot, &Msg);
	if (!bOk) { ShowToast(TEXT("删除失败"), Msg, GcAmber, 2.4f); return false; }
	if (CurrentSlot == Slot)
	{
		CurrentSlot = 0;
		Career = ShanhaiCareer::Defaults();
		ShanhaiSaveSlots::ApplyGlobalSettings(Dir, Career);
		Money = Career.Money;
		bResumePromptShown = false;
	}
	RefreshSlotCards();
	RefreshSlotBackups();
	ShowToast(TEXT("已删除存档"), Msg, GcAmber, 2.2f);
	return true;
}

bool AShanhaiGameMode::RenameSlot(int32 Slot, const FString& Name)
{
	const FString Dir = FPaths::ProjectSavedDir();
	FString Msg;
	const bool bOk = ShanhaiSaveSlots::RenameSlot(Dir, Slot, Name, &Msg);
	if (!bOk) { ShowToast(TEXT("重命名失败"), Msg, GcAmber, 2.4f); return false; }
	if (CurrentSlot == Slot) Career.CompanyName = Name.TrimStartAndEnd();
	RefreshSlotCards();
	ShowToast(TEXT("已重命名"), FString::Printf(TEXT("存档 %d · %s"), Slot, *Name.TrimStartAndEnd()), GcTeal, 2.0f);
	return true;
}

bool AShanhaiGameMode::RestoreBackup(int32 Slot, int32 BackupIndex)
{
	const FString Dir = FPaths::ProjectSavedDir();
	FShanhaiCareer C; FString Msg;
	const bool bOk = ShanhaiSaveSlots::RestoreBackup(Dir, Slot, BackupIndex, &C, &Msg);
	if (!bOk) { ShowToast(TEXT("恢复失败"), Msg, GcAmber, 2.8f); return false; }
	if (CurrentSlot == Slot)
	{
		Career = C;
		Money = Career.Money; TruckRuns = Career.TruckRuns; CanalRuns = Career.CanalRuns; BestTruck = Career.BestTruck; BestCanal = Career.BestCanal;
		ShanhaiSaveSlots::ApplyGlobalSettings(Dir, Career);
		QualityPreset = FMath::Clamp(Career.Quality, 0, 2);
		MasterVolume = FMath::Clamp((float)Career.Volume / 100.f, 0.f, 1.f);
		Bench.ApplyPreset(GetWorld(), QualityPreset);
		ShanhaiCompany::EnsureOrders(Career);
	}
	RefreshSlotCards();
	RefreshSlotBackups();
	ShowToast(TEXT("已从备份恢复"), Msg, GcTeal, 2.6f);
	return true;
}

bool AShanhaiGameMode::ResumeSavedContract()
{
	FShanhaiContractDef D;
	if (!ShanhaiCompany::ResumeContractDef(Career, D)) { ShowToast(TEXT("无法继续本趟"), TEXT("合同已失效或存档不完整"), GcAmber, 2.8f); return false; }
	const FResumeState R = Career.Resume;
	StartContract(D.Id);
	if (State != EShanhaiState::Playing)
	{
		ShowToast(TEXT("无法继续本趟"), TEXT("该合同当前不可接（可能已过期/被占）"), GcAmber, 2.8f);
		return false;
	}
	// StartContract re-entered the right world session + rebuilt the multi-stop list and saved a fresh snapshot;
	// restore the saved progress on top (truck S/Pos/Yaw, cargo, elapsed, fuel, hits, stop index).
	if (TruckRoute.Length > 0.f) { WorldPlaceTruck(R.TruckS, 1.85f, 0.f); }
	Truck.Pos = FVector2D(R.PosX, R.PosY);
	Truck.Yaw = R.Yaw;
	Truck.S = R.TruckS;
	Truck.Speed = 0.f;
	Truck.CargoIntegrity = R.CargoIntegrity;
	Truck.Elapsed = R.ElapsedSec;
	Truck.Fuel = R.FuelLeft;
	Truck.Hits = R.Hits;
	if (bMultiStop && D.Stops.Num() > 0) { MultiNextStop = FMath::Clamp(R.StopIndex, 0, D.Stops.Num() - 1); }
	bMultiStopAllDone = false;
	Career.Resume = R;
	Ui.bHasResume = true;
	Ui.SlotModal = 0;
	UpdateMultiStopHud();
	SaveCareer(TEXT("resume_contract"));
	ShowToast(TEXT("已继续本趟"), FString::Printf(TEXT("%s · 站点 %d/%d · 货物 %.0f%% · %s"), *D.Title, MultiNextStop + 1, FMath::Max(1, D.Stops.Num()), R.CargoIntegrity, *ShanhaiCompany::GameTimeLabel(Career)), GcAmber, 3.4f);
	UE_LOG(LogTemp, Display, TEXT("[GC] ResumeSavedContract ok id=%s stop=%d S=%.1f cargo=%.0f elapsed=%.1f hits=%d"), *D.Id, MultiNextStop, Truck.S, Truck.CargoIntegrity, Truck.Elapsed, Truck.Hits);
	return true;
}

void AShanhaiGameMode::AbandonSavedContract()
{
	if (State == EShanhaiState::Playing && ActiveContractDef.bCompanyOrder)
	{
		ShanhaiCompany::ReleaseOrderForPlayer(Career, ActiveContractDef.Id);
	}
	ShanhaiCompany::ClearResume(Career);
	Ui.bHasResume = false; Ui.ResumeLabel.Reset(); Ui.SlotModal = 0;
	bMultiStop = false; MultiNextStop = 0; MultiStopS.Reset(); bMultiStopAllDone = false;
	if (State == EShanhaiState::Playing || State == EShanhaiState::Paused || State == EShanhaiState::Result) { State = EShanhaiState::Menu; }
	SaveCareer(TEXT("abandon_resume"));
	EnterCompany(0);
	ShowToast(TEXT("已放弃本趟"), TEXT("合同已取消，回到联运公司页"), GcAmber, 2.2f);
	UE_LOG(LogTemp, Display, TEXT("[GC] AbandonSavedContract -> Company page"));
}

void AShanhaiGameMode::AdvanceGameClock(float Dt)
{
	if (Dt <= 0.f) return;
	const int64 Before = Career.GameMinutes;
	ShanhaiCompany::AdvanceClock(Career, Dt);
	if (Career.GameMinutes != Before)
	{
		// drivers settle on arrival, then auto-dispatch the next matching company order, then top up the pool.
		ShanhaiCompany::ProcessArrivals(Career);
		ShanhaiCompany::EnsureOrders(Career);
		ShanhaiCompany::DispatchAllIdle(Career);
		if (Career.DriverTripsTotal > 0 && !(Career.GuideMask & 16)) { Career.GuideMask |= 16; UpdateGuide(); } // ⑤ 首趟司机出车/收入
	}
}

void AShanhaiGameMode::SaveResumeSnapshot()
{
	if (State != EShanhaiState::Playing || ActiveContractDef.Id.IsEmpty()) return;
	FResumeState R;
	R.bActive = true;
	R.ContractId = ActiveContractDef.Id;
	R.CityId = ActiveContractDef.CityId;
	R.FromCity = ActiveContractDef.FromCity;
	R.ToCity = ActiveContractDef.ToCity;
	R.Mode = (int32)Mode;
	R.StopIndex = bMultiStop ? MultiNextStop : 0;
	R.TruckS = Truck.S;
	R.PosX = Truck.Pos.X; R.PosY = Truck.Pos.Y; R.PosZ = 0.f;
	R.Yaw = Truck.Yaw;
	R.CargoIntegrity = Truck.CargoIntegrity;
	R.ElapsedSec = Truck.Elapsed;
	R.FuelLeft = Truck.Fuel;
	R.Hits = Truck.Hits;
	R.SavedGameMin = Career.GameMinutes;
	Career.Resume = R;
}

void AShanhaiGameMode::AutoSaveIfDue(float Dt)
{
	(void)Dt;
	if (AutoScript != EAutoScript::None || CurrentSlot < 1) return;
	if (RealTime < AutoSaveAt) return;
	AutoSaveAt = RealTime + 30.0;
	if (State == EShanhaiState::Slots) return; // never autosave over the slot currently being previewed on the save page
	if (State == EShanhaiState::Playing) { SaveResumeSnapshot(); }
	SaveCareer(TEXT("autosave"));
}

void AShanhaiGameMode::RouteToCompanyOrMenu()
{
	if (bWorldMode || bWorldMenu) { EnterCompany(0); } else { ReturnToMenu(); }
}

void AShanhaiGameMode::ApplyCompanyActionByIndex(int32 Index, bool bConfirmed)
{
	const int32 Tab = FMath::Clamp(Ui.CompanyTab, 0, 5);
	const int32 City = FMath::Clamp(Ui.CompanyCity, 0, 2);
	const TArray<ShanhaiGameplayUi::FCompanyAction> Acts = ShanhaiGameplayUi::BuildCompanyActions(Career, Tab, City, Ui.CompanyRow);
	if (!Acts.IsValidIndex(Index)) return;
	const ShanhaiGameplayUi::FCompanyAction A = Acts[Index];
	if (!A.bEnabled) { ShowToast(TEXT("暂不可用"), A.Sub, GcAmber, 2.0f); return; }

	// destructive actions need a second confirmation (CompanyModal=1; HitCompany only returns 5/6 while a modal is open)
	if (!bConfirmed && (A.Kind == 2 || A.Kind == 6 || A.Kind == 10))
	{
		Ui.CompanyModal = 1;
		PendingCompanyIndex = Index; PendingCompanyKind = A.Kind; PendingCompanyTarget = A.Target; PendingCompanyArg = A.Arg;
		if (A.Kind == 2) { Ui.CompanyModalTitle = TEXT("确认卖出车头？"); Ui.CompanyModalSub = A.Sub + TEXT(" · 绑定司机将解绑"); }
		else if (A.Kind == 6) { Ui.CompanyModalTitle = TEXT("确认卖出挂车？"); Ui.CompanyModalSub = A.Sub + TEXT(" · 绑定司机会解绑"); }
		else { Ui.CompanyModalTitle = TEXT("确认解雇司机？"); Ui.CompanyModalSub = A.Sub + TEXT(" · 不退还招聘费"); }
		if (SndClick) UGameplayStatics::PlaySound2D(this, SndClick, 0.30f * MasterVolume, 0.94f);
		return;
	}

	ShanhaiCareer::FBusinessResult R;
	FString Why;
	bool bHandled = false;
	switch (A.Kind)
	{
	case 0: R = ShanhaiCareer::BuyOrUpgradeGarage(Career, A.Target); break;
	case 1: R = ShanhaiCompany::BuyTractor(Career, A.Target, A.Arg, true); break;
	case 2: R = ShanhaiCompany::SellTractor(Career, A.Target); break;
	case 3: R = ShanhaiCompany::SelectTractor(Career, A.Target); break;
	case 4: R = ShanhaiCompany::TransferTractor(Career, A.Target, A.Arg); break;
	case 5: R = ShanhaiCompany::BuyTrailer(Career, A.Target, A.Arg, true); break;
	case 6: R = ShanhaiCompany::SellTrailer(Career, A.Target); break;
	case 7: R = ShanhaiCompany::SetCurrentTrailer(Career, A.Target); break;
	case 8: R = ShanhaiCompany::TransferTrailer(Career, A.Target, A.Arg); break;
	case 9: R = ShanhaiCompany::HireDriver(Career, A.Target, A.Arg); break;
	case 10: R = ShanhaiCompany::DismissDriver(Career, A.Target); break;
	case 11: R = ShanhaiCompany::AssignDriverRegion(Career, A.Target, A.Arg); break;
	case 12: R = ShanhaiCompany::BindDriverTractor(Career, A.Target, A.Arg); break;
	case 13: R = ShanhaiCompany::BindDriverTrailer(Career, A.Target, A.Arg); break;
	case 14: R = ShanhaiCompany::SetDriverCargoPref(Career, A.Target, FCString::Atoi(*A.Arg)); break;
	case 15:
	{
		if (const FDriverState* D = ShanhaiCompany::FindDriverState(Career, A.Target)) { R = ShanhaiCompany::SetDriverAcceptOrders(Career, A.Target, !D->bAcceptOrders); }
		break;
	}
	case 16:
		if (ShanhaiCompany::TryDispatchDriver(Career, A.Target, &Why)) { R.bOk = true; R.Msg = Why; }
		else { R.Msg = Why.IsEmpty() ? TEXT("暂无合适运单") : Why; }
		break;
	case 17: R = ShanhaiCompany::BuyTechUpgrade(Career, FCString::Atoi(*A.Target)); break;
	case 18: R = ShanhaiCareer::Borrow(Career, FCString::Atoi(*A.Target)); break;
	case 19:
		if (A.Target == TEXT("all")) { R = ShanhaiCareer::Repay(Career, FMath::Max(1, Career.LoanBalance)); }
		else { R = ShanhaiCareer::Repay(Career, FCString::Atoi(*A.Target)); }
		break;
	case 20:
		// 公司改名: reuse the slot rename modal on the save-slot page (SlotModal=2).
		Ui.SlotSel = FMath::Clamp(FMath::Max(0, CurrentSlot - 1), 0, ShanhaiSaveSlots::NumSlots - 1);
		Ui.SlotInput = Career.CompanyName;
		Ui.SlotBrand = FMath::Clamp(Career.Brand, 0, 2);
		Ui.SlotModal = 2; Ui.SlotModalTitle = TEXT("公司改名"); Ui.SlotModalSub = TEXT("2–12 字 · Tab 切换预设 · 字母数字可输入 · Enter 确认");
		EnterSaveSlots();
		Ui.SlotSel = FMath::Clamp(FMath::Max(0, CurrentSlot - 1), 0, ShanhaiSaveSlots::NumSlots - 1);
		Ui.SlotModal = 2; Ui.SlotInput = Career.CompanyName;
		Ui.SlotModalTitle = TEXT("公司改名"); Ui.SlotModalSub = TEXT("2–12 字 · Tab 切换预设 · 字母数字可输入 · Enter 确认");
		bHandled = true; break;
	case 21: CloseGameplayPage(); bHandled = true; break;
	case 22: EnterMarket(0); bHandled = true; break;
	case 23: EnterExplore(0); bHandled = true; break;
	case 24: SaveToCurrentSlot(); bHandled = true; break;
	case 26: StartContract(A.Target); bHandled = true; break;
	default: break;
	}
	if (bHandled) return;

	if (R.bOk)
	{
		Money = Career.Money;
		SaveCareer(TEXT("company"));
		ShowToast(R.Msg, R.NewAchievements.Num() > 0 ? FString::Printf(TEXT("成就解锁 · %s"), *R.NewAchievements[0]) : FString::Printf(TEXT("资金 ¥%d · 信用 %d"), Career.Money, Career.CreditScore), GcAmber, 2.8f);
		if (!bAutoQuit && SndClick) UGameplayStatics::PlaySound2D(this, SndClick, 0.36f * MasterVolume, 1.12f);
		UE_LOG(LogTemp, Display, TEXT("[GC] CompanyAction kind=%d target=%s arg=%s ok cost=%d | %s"), A.Kind, *A.Target, *A.Arg, R.Cost, *R.Msg);
	}
	else if (!R.Msg.IsEmpty())
	{
		ShowToast(TEXT("操作未完成"), R.Msg, GcAmber, 2.6f);
		UE_LOG(LogTemp, Display, TEXT("[GC] CompanyAction kind=%d target=%s rejected: %s"), A.Kind, *A.Target, *R.Msg);
	}
	RefreshCompanyUi();
}

// ---------------- Slots page input ----------------
namespace
{
	const TCHAR* SlotNamePresets[] = { TEXT("山海联运"), TEXT("云岭冷链"), TEXT("海港急送"), TEXT("山城物流"), TEXT("长安联运"), TEXT("蓉城快运"), TEXT("渝陕干线"), TEXT("西部陆运") };
	const int32 SlotNamePresetCount = 8;

	void SlotsAppendAscii(APlayerController* InPC, FString& Buf, int32 MaxLen)
	{
		if (!InPC) return;
		static const FKey Letters[26] = { EKeys::A, EKeys::B, EKeys::C, EKeys::D, EKeys::E, EKeys::F, EKeys::G, EKeys::H, EKeys::I, EKeys::J, EKeys::K, EKeys::L, EKeys::M, EKeys::N, EKeys::O, EKeys::P, EKeys::Q, EKeys::R, EKeys::S, EKeys::T, EKeys::U, EKeys::V, EKeys::W, EKeys::X, EKeys::Y, EKeys::Z };
		for (int32 i = 0; i < 26; ++i)
		{
			if (InPC->WasInputKeyJustPressed(Letters[i]) && Buf.Len() < MaxLen) { Buf.AppendChar((TCHAR)(TEXT('A') + i)); }
		}
		static const FKey Digits[10] = { EKeys::Zero, EKeys::One, EKeys::Two, EKeys::Three, EKeys::Four, EKeys::Five, EKeys::Six, EKeys::Seven, EKeys::Eight, EKeys::Nine };
		for (int32 i = 0; i < 10; ++i)
		{
			if (InPC->WasInputKeyJustPressed(Digits[i]) && Buf.Len() < MaxLen) { Buf.AppendChar((TCHAR)(TEXT('0') + i)); }
		}
		if (InPC->WasInputKeyJustPressed(EKeys::BackSpace) && Buf.Len() > 0) { Buf.LeftChopInline(1); }
	}
}

bool AShanhaiGameMode::ReadInputSlots()
{
	if (!PC) return false;
	float MX = 0.f, MY = 0.f; PC->GetMousePosition(MX, MY); MousePos = FVector2D(MX, MY);
	int32 VX = 0, VY = 0; PC->GetViewportSize(VX, VY);
	const FVector2D D = ShanhaiUi::FLayout((float)VX, (float)VY).ToDesign(MX, MY);
	const bool bClickNow = PC->WasInputKeyJustPressed(EKeys::LeftMouseButton);
	const bool bEsc = PC->WasInputKeyJustPressed(EKeys::Escape);
	const bool bEnter = PC->WasInputKeyJustPressed(EKeys::Enter);
	const bool bLeft = PC->WasInputKeyJustPressed(EKeys::A) || PC->WasInputKeyJustPressed(EKeys::Left);
	const bool bRight = PC->WasInputKeyJustPressed(EKeys::D) || PC->WasInputKeyJustPressed(EKeys::Right);
	const bool bUp = PC->WasInputKeyJustPressed(EKeys::W) || PC->WasInputKeyJustPressed(EKeys::Up);
	const bool bDown = PC->WasInputKeyJustPressed(EKeys::S) || PC->WasInputKeyJustPressed(EKeys::Down);
	const bool bTab = PC->WasInputKeyJustPressed(EKeys::Tab);
	const FString Dir = FPaths::ProjectSavedDir();
	auto CloseModal = [this]() { Ui.SlotModal = 0; Ui.SlotInput.Reset(); Ui.SlotModalTitle.Reset(); Ui.SlotModalSub.Reset(); };
	auto OpenNewModal = [this, &Dir](int32 Slot)
	{
		Ui.SlotSel = Slot; Ui.SlotModal = 1; Ui.SlotBrand = 0; Ui.SlotBackupSel = 0;
		Ui.SlotInput = (Slot == 0 && ShanhaiSaveSlots::GetSlot(Dir, 1).bExists) ? TEXT("云岭冷链") : TEXT("山海联运");
		Ui.SlotModalTitle = FString::Printf(TEXT("新建公司 · 存档 %d"), Slot + 1);
		Ui.SlotModalSub = TEXT("2–12 字 · Tab 切换预设名 · 字母数字可输入 · ←/→ 选品牌色 · Enter 确认");
	};
	auto OpenRenameModal = [this, &Dir](int32 Slot)
	{
		const ShanhaiSaveSlots::FSlotMeta M = ShanhaiSaveSlots::GetSlot(Dir, Slot + 1);
		Ui.SlotSel = Slot; Ui.SlotModal = 2; Ui.SlotInput = M.CompanyName; Ui.SlotBrand = FMath::Clamp(M.Brand, 0, 2);
		Ui.SlotModalTitle = FString::Printf(TEXT("重命名存档 %d"), Slot + 1);
		Ui.SlotModalSub = TEXT("2–12 字 · Tab 切换预设名 · 字母数字可输入 · Enter 确认");
	};
	auto OpenRestoreModal = [this, &Dir](int32 Slot)
	{
		Ui.SlotSel = Slot; Ui.SlotModal = 4; Ui.SlotBackupSel = 0;
		Ui.SlotModalTitle = FString::Printf(TEXT("恢复备份 · 存档 %d"), Slot + 1);
		Ui.SlotModalSub = TEXT("选择一份备份恢复（当前主档会先滚入备份链）");
		RefreshSlotBackups();
	};
	auto OpenDeleteModal = [this](int32 Slot)
	{
		const FShanhaiSlotCardUi* Card = Ui.SlotCards.IsValidIndex(Slot) ? &Ui.SlotCards[Slot] : nullptr;
		Ui.SlotSel = Slot; Ui.SlotModal = 3;
		Ui.SlotModalTitle = FString::Printf(TEXT("删除存档 %d？"), Slot + 1);
		Ui.SlotModalSub = Card ? FString::Printf(TEXT("%s · 主档与 %d 份备份将一并删除（不可恢复）"), *Card->CompanyName, Card->BackupCount) : TEXT("不可恢复");
	};
	auto PrimaryOnSlot = [this, &Dir, &OpenNewModal, &OpenRestoreModal](int32 Slot)
	{
		const ShanhaiSaveSlots::FSlotMeta M = ShanhaiSaveSlots::GetSlot(Dir, Slot + 1);
		if (!M.bExists) { OpenNewModal(Slot); return; }
		if (M.bCorrupt) { OpenRestoreModal(Slot); return; }
		LoadSlotAndEnter(Slot + 1);
	};

	// ---- modal handling ----
	if (Ui.SlotModal != 0)
	{
		if (Ui.SlotModal == 1 || Ui.SlotModal == 2)
		{
			if (bEsc) { CloseModal(); return true; }
			SlotsAppendAscii(PC, Ui.SlotInput, Ui.SlotModalInputMax);
			if (bTab)
			{
				int32 Found = INDEX_NONE;
				for (int32 i = 0; i < SlotNamePresetCount; ++i) { if (Ui.SlotInput == SlotNamePresets[i]) { Found = i; break; } }
				Ui.SlotInput = SlotNamePresets[(Found + 1 + SlotNamePresetCount) % SlotNamePresetCount];
			}
			if (bLeft) Ui.SlotBrand = (Ui.SlotBrand + 2) % 3;
			if (bRight) Ui.SlotBrand = (Ui.SlotBrand + 1) % 3;
			ShanhaiGameplayUi::FSlotsHit H;
			if (bClickNow) H = ShanhaiGameplayUi::HitSlots(D, Ui.SlotSel, Ui.SlotModal, Ui.SlotBackupSel);
			if (bClickNow && H.Kind == 14) { Ui.SlotBrand = FMath::Clamp(H.Backup, 0, 2); return true; }
			if (bClickNow && H.Kind == 9) { CloseModal(); return true; }
			const bool bOkKey = bEnter || (bClickNow && H.Kind == 8);
			if (bOkKey)
			{
				const int32 Slot = FMath::Clamp(Ui.SlotSel, 0, ShanhaiSaveSlots::NumSlots - 1) + 1;
				if (Ui.SlotModal == 1) { if (NewCareerInSlot(Slot, Ui.SlotInput, Ui.SlotBrand)) { CloseModal(); } }
				else { if (RenameSlot(Slot, Ui.SlotInput)) { CloseModal(); } }
			}
			return true;
		}
		if (Ui.SlotModal == 6)
		{
			ShanhaiGameplayUi::FSlotsHit H;
			if (bClickNow) H = ShanhaiGameplayUi::HitSlots(D, Ui.SlotSel, 6, Ui.SlotBackupSel);
			if (bClickNow && H.Kind == 13) { AbandonSavedContract(); return true; }
			if (bEsc) { AbandonSavedContract(); return true; }
			if (bEnter || (bClickNow && H.Kind == 12)) { ResumeSavedContract(); return true; }
			return true;
		}
		if (Ui.SlotModal == 4)
		{
			ShanhaiGameplayUi::FSlotsHit H;
			if (bClickNow) H = ShanhaiGameplayUi::HitSlots(D, Ui.SlotSel, 4, Ui.SlotBackupSel);
			if (bEsc || (bClickNow && H.Kind == 9)) { CloseModal(); return true; }
			if (bClickNow && H.Kind == 11) { Ui.SlotBackupSel = FMath::Clamp(H.Backup, 0, FMath::Max(0, Ui.SlotBackupLabels.Num() - 1)); }
			if (bUp) Ui.SlotBackupSel = FMath::Max(0, Ui.SlotBackupSel - 1);
			if (bDown) Ui.SlotBackupSel = FMath::Min(FMath::Max(0, Ui.SlotBackupLabels.Num() - 1), Ui.SlotBackupSel + 1);
			if (bEnter || (bClickNow && H.Kind == 8))
			{
				const int32 Slot = FMath::Clamp(Ui.SlotSel, 0, ShanhaiSaveSlots::NumSlots - 1) + 1;
				if (RestoreBackup(Slot, Ui.SlotBackupSel + 1)) { CloseModal(); }
				else if (bClickNow && H.Kind == 8) { ShowToast(TEXT("无法恢复"), TEXT("该备份不可用"), GcAmber, 2.2f); }
			}
			return true;
		}
		// modal 3 (delete) / 5 (save-as): confirm or cancel
		{
			ShanhaiGameplayUi::FSlotsHit H;
			if (bClickNow) H = ShanhaiGameplayUi::HitSlots(D, Ui.SlotSel, Ui.SlotModal, Ui.SlotBackupSel);
			if (bEsc || (bClickNow && H.Kind == 9)) { CloseModal(); return true; }
			if (bEnter || (bClickNow && H.Kind == 8))
			{
				const int32 Slot = FMath::Clamp(Ui.SlotSel, 0, ShanhaiSaveSlots::NumSlots - 1) + 1;
				if (Ui.SlotModal == 3) { DeleteSlot(Slot); CloseModal(); }
				else if (Ui.SlotModal == 5) { if (SaveAsSlot(Slot)) { CloseModal(); } }
			}
			return true;
		}
	}

	// ---- normal page ----
	if (bClickNow)
	{
		const ShanhaiGameplayUi::FSlotsHit H = ShanhaiGameplayUi::HitSlots(D, Ui.SlotSel, 0, Ui.SlotBackupSel);
		switch (H.Kind)
		{
		case 1: Ui.SlotSel = FMath::Clamp(H.Slot, 0, ShanhaiSaveSlots::NumSlots - 1); if (SndClick) UGameplayStatics::PlaySound2D(this, SndClick, 0.28f * MasterVolume, 1.08f); return true;
		case 2: Ui.SlotSel = FMath::Clamp(H.Slot, 0, ShanhaiSaveSlots::NumSlots - 1); PrimaryOnSlot(Ui.SlotSel); return true;
		case 4:
		{
			const int32 Slot = FMath::Clamp(H.Slot, 0, ShanhaiSaveSlots::NumSlots - 1);
			if (ShanhaiSaveSlots::GetSlot(Dir, Slot + 1).bExists) { OpenRenameModal(Slot); } else { ShowToast(TEXT("空存档位"), TEXT("请先新建公司"), GcAmber, 1.8f); }
			return true;
		}
		case 5:
		{
			const int32 Slot = FMath::Clamp(H.Slot, 0, ShanhaiSaveSlots::NumSlots - 1);
			if (ShanhaiSaveSlots::GetSlot(Dir, Slot + 1).bExists) { OpenDeleteModal(Slot); } else { ShowToast(TEXT("空存档位"), TEXT("没有可删除的存档"), GcAmber, 1.8f); }
			return true;
		}
		case 6:
		{
			const int32 Slot = FMath::Clamp(H.Slot, 0, ShanhaiSaveSlots::NumSlots - 1);
			if (ShanhaiSaveSlots::GetSlot(Dir, Slot + 1).bHasBackup) { OpenRestoreModal(Slot); } else { ShowToast(TEXT("暂无备份"), TEXT("该槽还没有可恢复的滚动备份"), GcAmber, 1.8f); }
			return true;
		}
		default: break;
		}
	}
	if (bLeft) { Ui.SlotSel = (Ui.SlotSel + ShanhaiSaveSlots::NumSlots - 1) % ShanhaiSaveSlots::NumSlots; return true; }
	if (bRight) { Ui.SlotSel = (Ui.SlotSel + 1) % ShanhaiSaveSlots::NumSlots; return true; }
	if (bUp || bDown) { Ui.SlotSel = (Ui.SlotSel + (bDown ? 1 : ShanhaiSaveSlots::NumSlots - 1)) % ShanhaiSaveSlots::NumSlots; return true; }
	if (bEnter)
	{
		const ShanhaiSaveSlots::FSlotMeta M = ShanhaiSaveSlots::GetSlot(Dir, Ui.SlotSel + 1);
		if (M.bExists && !M.bCorrupt && CurrentSlot == Ui.SlotSel + 1) { EnterWorldMenu(); return true; }
		PrimaryOnSlot(Ui.SlotSel);
		return true;
	}
	if (PC->WasInputKeyJustPressed(EKeys::N)) { OpenNewModal(Ui.SlotSel); return true; }
	// F2 重命名 / F3 恢复备份 / Del 删除（与存档页底部提示一致）
	if (PC->WasInputKeyJustPressed(EKeys::F2))
	{
		if (ShanhaiSaveSlots::GetSlot(Dir, Ui.SlotSel + 1).bExists) { OpenRenameModal(Ui.SlotSel); } else { ShowToast(TEXT("空存档位"), TEXT("请先新建公司"), GcAmber, 1.8f); }
		return true;
	}
	if (PC->WasInputKeyJustPressed(EKeys::F3))
	{
		if (ShanhaiSaveSlots::GetSlot(Dir, Ui.SlotSel + 1).bHasBackup) { OpenRestoreModal(Ui.SlotSel); } else { ShowToast(TEXT("暂无备份"), TEXT("该槽还没有可恢复的滚动备份"), GcAmber, 1.8f); }
		return true;
	}
	if (PC->WasInputKeyJustPressed(EKeys::Delete))
	{
		if (ShanhaiSaveSlots::GetSlot(Dir, Ui.SlotSel + 1).bExists) { OpenDeleteModal(Ui.SlotSel); } else { ShowToast(TEXT("空存档位"), TEXT("没有可删除的存档"), GcAmber, 1.8f); }
		return true;
	}
	if (PC->WasInputKeyJustPressed(EKeys::Y) && CurrentSlot >= 1 && !ShanhaiSaveSlots::GetSlot(Dir, Ui.SlotSel + 1).bExists)
	{
		// 另存为（复制当前档到选中的空槽）: open modal 5
		Ui.SlotModal = 5; Ui.SlotModalTitle = FString::Printf(TEXT("另存为 · 存档 %d"), Ui.SlotSel + 1);
		Ui.SlotModalSub = FString::Printf(TEXT("把当前存档 %d（%s）复制到空槽 %d"), CurrentSlot, *Career.CompanyName, Ui.SlotSel + 1);
		return true;
	}
	if (bEsc)
	{
		if (CurrentSlot >= 1) { EnterWorldMenu(); return true; }
	}
	return true;
}

// ---------------- Company page input ----------------
bool AShanhaiGameMode::ReadInputCompany()
{
	if (!PC) return false;
	float MX = 0.f, MY = 0.f; PC->GetMousePosition(MX, MY); MousePos = FVector2D(MX, MY);
	int32 VX = 0, VY = 0; PC->GetViewportSize(VX, VY);
	const FVector2D D = ShanhaiUi::FLayout((float)VX, (float)VY).ToDesign(MX, MY);
	const bool bClickNow = PC->WasInputKeyJustPressed(EKeys::LeftMouseButton);
	const bool bEsc = PC->WasInputKeyJustPressed(EKeys::Escape);
	const bool bEnter = PC->WasInputKeyJustPressed(EKeys::Enter) || PC->WasInputKeyJustPressed(EKeys::SpaceBar);
	const bool bUp = PC->WasInputKeyJustPressed(EKeys::W) || PC->WasInputKeyJustPressed(EKeys::Up);
	const bool bDown = PC->WasInputKeyJustPressed(EKeys::S) || PC->WasInputKeyJustPressed(EKeys::Down);
	const bool bLeft = PC->WasInputKeyJustPressed(EKeys::A) || PC->WasInputKeyJustPressed(EKeys::Left);
	const bool bRight = PC->WasInputKeyJustPressed(EKeys::D) || PC->WasInputKeyJustPressed(EKeys::Right);
	const bool bTab = PC->WasInputKeyJustPressed(EKeys::Tab);
	const int32 Tab = FMath::Clamp(Ui.CompanyTab, 0, 5);
	const int32 City = FMath::Clamp(Ui.CompanyCity, 0, 2);

	if (Ui.CompanyModal != 0)
	{
		ShanhaiGameplayUi::FCompanyHit H;
		if (bClickNow) H = ShanhaiGameplayUi::HitCompany(D, Tab, City, Ui.CompanyRow, Ui.CompanyScroll, Ui.CompanyModal);
		if (bEsc || (bClickNow && H.Kind == 6))
		{
			Ui.CompanyModal = 0; Ui.CompanyModalTitle.Reset(); Ui.CompanyModalSub.Reset(); PendingCompanyIndex = -1;
			if (SndClick) UGameplayStatics::PlaySound2D(this, SndClick, 0.28f * MasterVolume, 0.94f);
			return true;
		}
		if (bEnter || (bClickNow && H.Kind == 5))
		{
			const int32 Idx = PendingCompanyIndex;
			Ui.CompanyModal = 0; Ui.CompanyModalTitle.Reset(); Ui.CompanyModalSub.Reset(); PendingCompanyIndex = -1;
			if (Idx >= 0) ApplyCompanyActionByIndex(Idx, true);
			return true;
		}
		return true;
	}

	ShanhaiGameplayUi::FCompanyHit H;
	if (bClickNow) H = ShanhaiGameplayUi::HitCompany(D, Tab, City, Ui.CompanyRow, Ui.CompanyScroll, 0);
	if (bClickNow)
	{
		switch (H.Kind)
		{
		case 1: Ui.CompanyTab = FMath::Clamp(H.Row, 0, 5); Ui.CompanyRow = 0; Ui.CompanyScroll = 0; RefreshCompanyUi(); return true;
		case 2: Ui.CompanyRow = FMath::Max(0, H.Row); RefreshCompanyUi(); return true;
		case 3: ApplyCompanyActionByIndex(H.Index, false); return true;
		case 4: CloseGameplayPage(); return true;
		case 7: Ui.CompanyCity = FMath::Clamp(H.Row, 0, 2); Ui.CompanyRow = 0; Ui.CompanyScroll = 0; RefreshCompanyUi(); return true;
		case 8: Ui.CompanyScroll = FMath::Max(0, Ui.CompanyScroll - 1); return true;
		case 9: Ui.CompanyScroll = FMath::Min(ShanhaiGameplayUi::CompanyMaxScroll(Career, Tab, City), Ui.CompanyScroll + 1); return true;
		default: break;
		}
	}
	const int32 Rows = ShanhaiGameplayUi::BuildCompanyRows(Career, Tab, City).Num();
	if (bTab) { Ui.CompanyTab = (Tab + 1) % 6; Ui.CompanyRow = 0; Ui.CompanyScroll = 0; RefreshCompanyUi(); return true; }
	if (bUp && Rows > 0) { Ui.CompanyRow = (Ui.CompanyRow + Rows - 1) % Rows; RefreshCompanyUi(); return true; }
	if (bDown && Rows > 0) { Ui.CompanyRow = (Ui.CompanyRow + 1) % Rows; RefreshCompanyUi(); return true; }
	if (bLeft)
	{
		if (Tab == 1 || Tab == 2) { Ui.CompanyCity = (City + 2) % 3; Ui.CompanyRow = 0; Ui.CompanyScroll = 0; }
		else { Ui.CompanyTab = (Tab + 5) % 6; Ui.CompanyRow = 0; Ui.CompanyScroll = 0; }
		RefreshCompanyUi(); return true;
	}
	if (bRight)
	{
		if (Tab == 1 || Tab == 2) { Ui.CompanyCity = (City + 1) % 3; Ui.CompanyRow = 0; Ui.CompanyScroll = 0; }
		else { Ui.CompanyTab = (Tab + 1) % 6; Ui.CompanyRow = 0; Ui.CompanyScroll = 0; }
		RefreshCompanyUi(); return true;
	}
	if (bEnter)
	{
		const int32 Def = ShanhaiGameplayUi::CompanyDefaultAction(Career, Tab, Ui.CompanyRow);
		if (Def >= 0) { ApplyCompanyActionByIndex(Def, false); return true; }
	}
	if (bEsc) { CloseGameplayPage(); return true; }
	return true;
}

// ---------------- M5: 5-step company guide / facility panel (E) / nav map (V) ----------------
void AShanhaiGameMode::UpdateGuide()
{
	if ((Career.GuideMask & 31) == 31) Career.bGuideDismissed = true;
	Ui.GuideDoneMask = Career.GuideMask;
	Ui.GuideStep = 5;
	for (int32 g = 0; g < 5; ++g) { if (!(Career.GuideMask & (1 << g))) { Ui.GuideStep = g; break; } }
	Ui.bGuideActive = (AutoScript == EAutoScript::None || AutoName == TEXT("ui")) && !bGuideHidden && !Career.bGuideDismissed && (Career.GuideMask & 31) != 31 && State != EShanhaiState::Slots;
}

int32 AShanhaiGameMode::FindFacilityPoiAtTruck(bool bIncludeStops) const
{
	int32 Best = INDEX_NONE; float BestD = 1e9f;
	for (int32 i = 0; i < WorldRt.Pois.Num(); ++i)
	{
		const FShanhaiWorldPoi& P = WorldRt.Pois[i];
		const FString T = P.Type.ToLower();
		const bool bBase = (T == TEXT("service") || T == TEXT("depot"));
		const bool bStop = bIncludeStops && (T == TEXT("pickup") || T == TEXT("delivery"));
		if (!bBase && !bStop) continue;
		const float D = FMath::Abs(P.CompS - Truck.S);
		if (D <= FMath::Max(P.Radius, 22.f) && D < BestD) { BestD = D; Best = i; }
	}
	return Best;
}

void AShanhaiGameMode::OpenFacilityPanel(int32 PoiIndex)
{
	if (!WorldRt.Pois.IsValidIndex(PoiIndex)) return;
	const FShanhaiWorldPoi& P = WorldRt.Pois[PoiIndex];
	const FString T = P.Type.ToLower();
	Ui.bFacilityOpen = true; Ui.FacilitySel = 0; FacilityPoiIndex = PoiIndex; Ui.FacilityRows.Reset(); FacilityActions.Reset();
	Ui.FacilityKind = (T == TEXT("service")) ? 0 : ((T == TEXT("depot")) ? 2 : 1);
	Ui.FacilityKicker = (Ui.FacilityKind == 0) ? TEXT("服务区") : (Ui.FacilityKind == 2 ? TEXT("车库 · 车行") : (T == TEXT("pickup") ? TEXT("货运站 · 仓库 · 产地") : TEXT("门店 · 收货点")));
	Ui.FacilityTitle = P.Name;
	Ui.FacilitySub = FString::Printf(TEXT("%s · %s"), *ShanhaiExplore::CityName(P.CityId), *ShanhaiCompany::GameTimeLabel(Career));
	auto AddRow = [this](const FString& Label, const FString& Sub, bool bEnabled, const TCHAR* Action)
	{
		Ui.FacilityRows.Add(FString::Printf(TEXT("%s|%s|%d"), *Label, *Sub, bEnabled ? 1 : 0));
		FacilityActions.Add(Action);
	};
	if (Ui.FacilityKind == 0)
	{
		AddRow(TEXT("休整 +1 小时"), TEXT("推进游戏时钟 60 分钟 · 在途司机照常跑"), true, TEXT("rest60"));
		AddRow(TEXT("休整 +6 小时"), TEXT("推进游戏时钟 360 分钟"), true, TEXT("rest360"));
		AddRow(TEXT("休整到次日 06:00"), TEXT("推进到下一个 06:00"), true, TEXT("restmorning"));
		AddRow(TEXT("查看 / 招募司机"), TEXT("打开联运公司 · 司机 tab"), true, TEXT("company_drivers"));
		AddRow(TEXT("关闭"), FString(), true, TEXT("close"));
	}
	else if (Ui.FacilityKind == 2)
	{
		AddRow(TEXT("进入联运公司"), TEXT("总览 / 车队 / 财务 / 账本"), true, TEXT("company"));
		AddRow(TEXT("车头与挂车"), TEXT("买车头 / 卖车头 / 买挂车 / 卖挂车 / 技术升级"), true, TEXT("company_tractors"));
		AddRow(TEXT("车库与财务"), TEXT("升级车库 / 贷款还款"), true, TEXT("company_finance"));
		AddRow(TEXT("关闭"), FString(), true, TEXT("close"));
	}
	else
	{
		// M5.1b: pickup / delivery stops are real production facility entries in plain driving. At the delivery bay the
		// legacy settlement is kept as an explicit row so E→panel never strands the player away from FinishRun.
		if (Truck.bCanInteract && !bMultiStop)
		{
			AddRow(TEXT("交付并结算本趟"), TEXT("在当前停靠位签收 · 结算运费、货损与用时"), true, TEXT("deliver"));
		}
		AddRow(TEXT("接一张公司承运单"), TEXT("从公司运单池匹配当前城市（玩家可接）"), true, TEXT("take_order"));
		AddRow(TEXT("刷新当地货源"), TEXT("按回车库规则刷新市场（≥120 游戏秒）"), true, TEXT("refresh_market"));
		AddRow(TEXT("进入货运市场"), TEXT("16 动态 / 3 每日 / 15 特色 / 自有挂车"), true, TEXT("market"));
		AddRow(TEXT("关闭"), FString(), true, TEXT("close"));
	}
	if (!bAutoQuit && SndClick) UGameplayStatics::PlaySound2D(this, SndClick, 0.30f * MasterVolume, 1.10f);
	UE_LOG(LogTemp, Display, TEXT("[GC] OpenFacility poi=%s kind=%d rows=%d"), *P.Name, Ui.FacilityKind, Ui.FacilityRows.Num());
}

void AShanhaiGameMode::ExecuteFacilityAction(int32 Row)
{
	if (!Ui.FacilityRows.IsValidIndex(Row) || !FacilityActions.IsValidIndex(Row)) return;
	TArray<FString> P; Ui.FacilityRows[Row].ParseIntoArray(P, TEXT("|"), false);
	if (P.Num() >= 3 && P[2] == TEXT("0")) { ShowToast(TEXT("暂不可用"), P.Num() > 1 ? P[1] : FString(), GcAmber, 1.8f); return; }
	const FString Action = FacilityActions[Row];
	if (Action == TEXT("close")) { Ui.bFacilityOpen = false; return; }
	if (Action == TEXT("deliver"))
	{
		if (!bMultiStop && Truck.bCanInteract && State == EShanhaiState::Playing)
		{
			Ui.bFacilityOpen = false;
			FinishRun();
		}
		else { ShowToast(TEXT("需停入卸货泊位"), TEXT("请低速停入泊位并停稳后再交付"), GcAmber, 2.0f); }
		return;
	}
	if (Action == TEXT("rest60") || Action == TEXT("rest360") || Action == TEXT("restmorning"))
	{
		int64 Min = 60;
		if (Action == TEXT("rest360")) Min = 360;
		else if (Action == TEXT("restmorning"))
		{
			const int32 NowMin = ShanhaiCompany::GameClockMinuteOfDay(Career);
			Min = (6 * 60 - NowMin + 1440) % 1440; if (Min <= 0) Min = 1440;
		}
		const int64 Before = Career.GameMinutes;
		ShanhaiCompany::AdvanceGameMinutes(Career, Min);
		Career.GuideMask |= 8; UpdateGuide();
		SaveCareer(TEXT("facility_rest"));
		OpenFacilityPanel(FacilityPoiIndex);
		ShowToast(FString::Printf(TEXT("已休整 · 游戏时钟 +%s"), *ShanhaiCompany::GameMinutesLabel(Career.GameMinutes - Before)), FString::Printf(TEXT("当前 %s · 在途司机照常推进"), *ShanhaiCompany::GameTimeLabel(Career)), GcAmber, 2.8f);
		UE_LOG(LogTemp, Display, TEXT("[GC] Facility rest +%lld min -> %s (driverTrips=%d)"), Career.GameMinutes - Before, *ShanhaiCompany::GameTimeLabel(Career), Career.DriverTripsTotal);
		return;
	}
	Ui.bFacilityOpen = false;
	if (Action == TEXT("company")) { EnterCompany(0); return; }
	if (Action == TEXT("company_drivers")) { EnterCompany(3); return; }
	if (Action == TEXT("company_tractors")) { EnterCompany(1); return; }
	if (Action == TEXT("company_finance")) { EnterCompany(4); return; }
	if (Action == TEXT("market")) { EnterMarket(0); return; }
	if (Action == TEXT("refresh_market"))
	{
		const bool bRef = ShanhaiMarket::OnEnterGarage(Career, 0);
		if (bRef) { SaveCareer(TEXT("facility_refresh")); }
		OpenFacilityPanel(FacilityPoiIndex);
		ShowToast(bRef ? TEXT("货源已刷新") : TEXT("货源仍然新鲜"), bRef ? TEXT("新的一批运单已到") : TEXT("距上次刷新不足 120 游戏秒"), GcAmber, 2.2f);
		return;
	}
	if (Action == TEXT("take_order"))
	{
		ShanhaiCompany::EnsureOrders(Career);
		const FString City = WorldRt.CurrentCityId.IsEmpty() ? TEXT("chongqing") : WorldRt.CurrentCityId;
		for (const FCompanyOrder& O : Career.CompanyOrders)
		{
			if (O.Status != 0 || O.ExpireMin <= Career.GameMinutes) continue;
			if (O.Region != City) continue;
			FShanhaiContractDef D;
			if (!ShanhaiCompany::BuildContractDef(Career, O, D)) continue;
			FString Why;
			if (!ShanhaiCareer::CanTakeContract(Career, D, &Why)) continue;
			StartContract(O.Id);
			return;
		}
		OpenFacilityPanel(FacilityPoiIndex);
		ShowToast(TEXT("暂无可接运单"), TEXT("当前城市/挂车暂无匹配的公司承运单"), GcAmber, 2.4f);
		return;
	}
}

bool AShanhaiGameMode::ReadInputFacility()
{
	if (!PC) return false;
	float MX = 0.f, MY = 0.f; PC->GetMousePosition(MX, MY); MousePos = FVector2D(MX, MY);
	int32 VX = 0, VY = 0; PC->GetViewportSize(VX, VY);
	const FVector2D D = ShanhaiUi::FLayout((float)VX, (float)VY).ToDesign(MX, MY);
	const bool bClickNow = PC->WasInputKeyJustPressed(EKeys::LeftMouseButton);
	const bool bEsc = PC->WasInputKeyJustPressed(EKeys::Escape);
	const bool bEnter = PC->WasInputKeyJustPressed(EKeys::Enter) || PC->WasInputKeyJustPressed(EKeys::SpaceBar);
	const bool bUp = PC->WasInputKeyJustPressed(EKeys::W) || PC->WasInputKeyJustPressed(EKeys::Up);
	const bool bDown = PC->WasInputKeyJustPressed(EKeys::S) || PC->WasInputKeyJustPressed(EKeys::Down);
	const int32 N = Ui.FacilityRows.Num();
	if (bEsc) { Ui.bFacilityOpen = false; return true; }
	if (bUp && N > 0) Ui.FacilitySel = (Ui.FacilitySel + N - 1) % N;
	if (bDown && N > 0) Ui.FacilitySel = (Ui.FacilitySel + 1) % N;
	if (bClickNow)
	{
		const ShanhaiGameplayUi::FFacilityHit H = ShanhaiGameplayUi::HitFacility(D, N);
		if (H.Kind == 2) { Ui.bFacilityOpen = false; return true; }
		if (H.Kind == 1) { Ui.FacilitySel = FMath::Clamp(H.Index, 0, FMath::Max(0, N - 1)); ExecuteFacilityAction(Ui.FacilitySel); return true; }
	}
	if (bEnter) { ExecuteFacilityAction(Ui.FacilitySel); return true; }
	return true;
}

bool AShanhaiGameMode::ReadInputNavMap()
{
	if (!PC) return false;
	float MX = 0.f, MY = 0.f; PC->GetMousePosition(MX, MY); MousePos = FVector2D(MX, MY);
	int32 VX = 0, VY = 0; PC->GetViewportSize(VX, VY);
	const FVector2D D = ShanhaiUi::FLayout((float)VX, (float)VY).ToDesign(MX, MY);
	const bool bClickNow = PC->WasInputKeyJustPressed(EKeys::LeftMouseButton);
	const bool bEsc = PC->WasInputKeyJustPressed(EKeys::Escape);
	const bool bV = PC->WasInputKeyJustPressed(EKeys::V);
	if (bEsc || bV) { SetNavMapOpen(false); return true; }
	const TArray<ShanhaiNav::FDestination> List = ShanhaiNav::FilteredDestinations(GetNavDestinations(), Ui.NavMapCityFilter);
	const int32 N = List.Num();
	const bool bUp = PC->WasInputKeyJustPressed(EKeys::W) || PC->WasInputKeyJustPressed(EKeys::Up);
	const bool bDown = PC->WasInputKeyJustPressed(EKeys::S) || PC->WasInputKeyJustPressed(EKeys::Down);
	const bool bLeft = PC->WasInputKeyJustPressed(EKeys::A) || PC->WasInputKeyJustPressed(EKeys::Left);
	const bool bRight = PC->WasInputKeyJustPressed(EKeys::D) || PC->WasInputKeyJustPressed(EKeys::Right);
	const bool bPgUp = PC->WasInputKeyJustPressed(EKeys::PageUp);
	const bool bPgDn = PC->WasInputKeyJustPressed(EKeys::PageDown);
	const bool bEnter = PC->WasInputKeyJustPressed(EKeys::Enter);
	if (bLeft || bRight)
	{
		Ui.NavMapCityFilter = FMath::Clamp(Ui.NavMapCityFilter + (bRight ? 1 : -1), -1, 3);
		Ui.NavDestSel = 0; Ui.NavMapScroll = 0;
	}
	if (N > 0)
	{
		if (bUp) Ui.NavDestSel = (Ui.NavDestSel + N - 1) % N;
		if (bDown) Ui.NavDestSel = (Ui.NavDestSel + 1) % N;
		if (bPgUp) Ui.NavDestSel = FMath::Max(0, Ui.NavDestSel - ShanhaiGameplayUi::NavMapRowsVisible);
		if (bPgDn) Ui.NavDestSel = FMath::Min(N - 1, Ui.NavDestSel + ShanhaiGameplayUi::NavMapRowsVisible);
		Ui.NavDestSel = FMath::Clamp(Ui.NavDestSel, 0, N - 1);
	}
	else { Ui.NavDestSel = 0; }
	const int32 MaxScroll = FMath::Max(0, N - ShanhaiGameplayUi::NavMapRowsVisible);
	if (Ui.NavDestSel < Ui.NavMapScroll) Ui.NavMapScroll = Ui.NavDestSel;
	if (Ui.NavDestSel >= Ui.NavMapScroll + ShanhaiGameplayUi::NavMapRowsVisible) Ui.NavMapScroll = Ui.NavDestSel - ShanhaiGameplayUi::NavMapRowsVisible + 1;
	Ui.NavMapScroll = FMath::Clamp(Ui.NavMapScroll, 0, MaxScroll);
	if (bClickNow)
	{
		const ShanhaiGameplayUi::FNavHit H = ShanhaiGameplayUi::HitNavMap(D, Ui.NavDestSel, Ui.NavMapScroll, Ui.NavMapCityFilter);
		switch (H.Kind)
		{
		case 1: Ui.NavDestSel = FMath::Clamp(H.Index, 0, FMath::Max(0, N - 1)); break;
		case 2: if (ConfirmNavSelection()) { ShowToast(TEXT("已设为导航目的地"), Ui.NavDestName, GcAmber, 2.0f); } break;
		case 3:
			if (N > 0) { const int32 Sel = FMath::Clamp(Ui.NavDestSel, 0, N - 1); if (NavigateTo(List[Sel].NodeId, true)) ShowToast(TEXT("已追加途经点"), List[Sel].Name, GcAmber, 2.0f); }
			break;
		case 4: ClearNavigation(); ShowToast(TEXT("已清除导航"), FString(), GcAmber, 1.8f); break;
		case 5: SetNavMapOpen(false); break;
		case 6: Ui.NavMapCityFilter = H.Row == 0 ? -1 : H.Row - 1; Ui.NavDestSel = 0; Ui.NavMapScroll = 0; break;
		case 7: Ui.NavMapScroll = FMath::Max(0, Ui.NavMapScroll - 1); break;
		case 8: Ui.NavMapScroll = FMath::Min(MaxScroll, Ui.NavMapScroll + 1); break;
		default: break;
		}
		return true;
	}
	if (bEnter)
	{
		if (ConfirmNavSelection()) { ShowToast(TEXT("已设为导航目的地"), Ui.NavDestName, GcAmber, 2.0f); }
		return true;
	}
	return true;
}

// =========================================================================================================================
//  Auto scripts: market / explore / career / multistop
// =========================================================================================================================

bool AShanhaiGameMode::IsGameplayAutoScript(const FString& Name) const
{
	return Name == TEXT("market") || Name == TEXT("explore") || Name == TEXT("career") || Name == TEXT("multistop") || Name == TEXT("company") || Name == TEXT("slots") || Name == TEXT("ui") || Name == TEXT("settings");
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

	if (AutoName == TEXT("ui"))
	{
		// M5 UI screenshot tour: strict one-action-per-step so the async RequestScreenshot captures the intended page.
		// slots -> company 6 tabs -> market tab 4 / cargo 18 -> achievements -> guide -> facility -> nav HUD -> nav map.
		switch (AutoStep)
		{
		case 0:
		{
			GcBegin(TEXT("ui"));
			const FString Dir = FPaths::ProjectSavedDir();
			ShanhaiMarket::SetDateOverride(20261222);
			FShanhaiCareer C = ShanhaiCareer::Defaults();
			ShanhaiMarket::EnsureFresh(C, 1766332800);
			C.Money = 200000; C.Level = 4; C.XP = 0.f;
			ShanhaiCareer::BuyOrUpgradeGarage(C, TEXT("chongqing")); // Lv2 -> 2 slots
			ShanhaiCompany::BuyTractor(C, TEXT("sh_mid"), TEXT("chongqing"), true);
			ShanhaiCompany::BuyTrailer(C, TEXT("reefer"), TEXT("chongqing"), false);
			ShanhaiCompany::BuyTrailer(C, TEXT("flatbed"), TEXT("chongqing"), false);
			ShanhaiCareer::BuyOrUpgradeGarage(C, TEXT("xian")); // Lv1 -> 1 slot
			ShanhaiCompany::BuyTractor(C, TEXT("sh_light"), TEXT("xian"), false);
			ShanhaiCompany::HireDriver(C, TEXT("drv_zhou"), TEXT("chongqing"));
			ShanhaiCompany::HireDriver(C, TEXT("drv_lin"), TEXT("xian"));
			const FTrailerUnit* Reefer = nullptr; for (const FTrailerUnit& T : C.TrailerUnits) { if (T.TypeId == TEXT("reefer")) { Reefer = &T; break; } }
			if (Reefer) { ShanhaiCompany::BindDriverTrailer(C, TEXT("drv_lin"), Reefer->Uid); }
			ShanhaiCompany::EnsureOrders(C);
			ShanhaiCompany::TryDispatchDriver(C, TEXT("drv_lin"));
			ShanhaiCompany::TryDispatchDriver(C, TEXT("drv_zhou"));
			ShanhaiSaveSlots::SaveSlot(Dir, 1, C, nullptr);
			FShanhaiCareer C2 = C; C2.CompanyName = TEXT("云岭冷链"); C2.Money = 88888; C2.Level = 3; C2.Brand = 1;
			ShanhaiSaveSlots::SaveSlot(Dir, 2, C2, nullptr);
			Career = C; CurrentSlot = 1;
			EnterSaveSlots(); AutoWait = 1.4f; AutoStep = 1; break;
		}
		case 1: GcCheck(Ui.SlotCards.Num() == 3 && Ui.SlotCards[0].bExists && Ui.SlotCards[1].bExists && !Ui.SlotCards[2].bExists, TEXT("ui: 3 slot cards (2 saved + 1 empty)")); AutoWait = 0.7f; AutoStep = 2; break;
		case 2: TakeShot(TEXT("ue-m5-ui-01-slots.png")); AutoWait = 0.9f; AutoStep = 3; break;
		case 3: Ui.SlotSel = 2; Ui.SlotModal = 1; Ui.SlotBrand = 0; Ui.SlotInput = TEXT("山海联运"); Ui.SlotModalTitle = TEXT("新建公司 · 存档 3"); Ui.SlotModalSub = TEXT("2–12 字 · Tab 切换预设名 · 字母数字可输入 · ←/→ 选品牌色 · Enter 确认"); AutoWait = 1.0f; AutoStep = 4; break;
		case 4: TakeShot(TEXT("ue-m5-ui-02-slot-new.png")); AutoWait = 0.9f; AutoStep = 5; break;
		case 5: Ui.SlotModal = 0; EnterCompany(0); AutoWait = 1.1f; AutoStep = 6; break;
		case 6: TakeShot(TEXT("ue-m5-ui-03-company-overview.png")); AutoWait = 0.9f; AutoStep = 7; break;
		case 7: EnterCompany(1); Ui.CompanyRow = 1; AutoWait = 1.0f; AutoStep = 8; break;
		case 8: TakeShot(TEXT("ue-m5-ui-04-company-tractors.png")); AutoWait = 0.9f; AutoStep = 9; break;
		case 9: EnterCompany(2); Ui.CompanyRow = 1; AutoWait = 1.0f; AutoStep = 10; break;
		case 10: TakeShot(TEXT("ue-m5-ui-05-company-trailers.png")); AutoWait = 0.9f; AutoStep = 11; break;
		case 11: EnterCompany(3); Ui.CompanyRow = 0; AutoWait = 1.0f; AutoStep = 12; break;
		case 12: TakeShot(TEXT("ue-m5-ui-06-company-drivers.png")); AutoWait = 0.9f; AutoStep = 13; break;
		case 13: EnterCompany(4); AutoWait = 1.0f; AutoStep = 14; break;
		case 14: TakeShot(TEXT("ue-m5-ui-07-company-finance.png")); AutoWait = 0.9f; AutoStep = 15; break;
		case 15: EnterCompany(5); AutoWait = 1.0f; AutoStep = 16; break;
		case 16: TakeShot(TEXT("ue-m5-ui-08-company-ledger.png")); AutoWait = 0.9f; AutoStep = 17; break;
		case 17: EnterMarket(3); AutoWait = 1.1f; AutoStep = 18; break;
		case 18: TakeShot(TEXT("ue-m5-ui-09-market-own-trailer.png")); AutoWait = 0.9f; AutoStep = 19; break;
		case 19: EnterMarket(3); Ui.MarketCargo = 16; Ui.MarketCity = 0; Ui.MarketMaxOnly = 0; Ui.MarketSort = 0; AutoWait = 1.1f; AutoStep = 20; break;
		case 20: TakeShot(TEXT("ue-m5-ui-10-market-cargo18.png")); AutoWait = 0.9f; AutoStep = 21; break;
		case 21: EnterExplore(1); Ui.ExploreScroll = 6; AutoWait = 1.1f; AutoStep = 22; break;
		case 22: TakeShot(TEXT("ue-m5-ui-11-achievements-new.png")); AutoWait = 0.9f; AutoStep = 23; break;
		case 23: EnterCompany(4); Ui.CompanyModal = 1; Ui.CompanyModalTitle = TEXT("确认卖出车头？"); Ui.CompanyModalSub = TEXT("二手回款 ¥7,200 · 绑定司机将解绑"); AutoWait = 1.0f; AutoStep = 24; break;
		case 24: TakeShot(TEXT("ue-m5-ui-12-company-confirm.png")); AutoWait = 0.9f; AutoStep = 25; break;
		case 25: Ui.CompanyModal = 0; Career.CurrentTrailer = TEXT("tl_1"); EnterMarket(3); AutoWait = 1.1f; AutoStep = 26; break;
		case 26: TakeShot(TEXT("ue-m5-ui-13-market-own-trailer-box.png")); AutoWait = 0.9f; AutoStep = 27; break;
		case 27: Career.GuideMask = 0; Career.bGuideDismissed = false; bGuideHidden = false; Ui.bFacilityOpen = false; Ui.NavMapOpen = false; EnterWorldCity(TEXT("chongqing")); AutoWait = 3.4f; AutoStep = 28; break;
		case 28: UpdateGuide(); GcCheck(Ui.bGuideActive && State == EShanhaiState::Playing, TEXT("ui: guide card active in Chongqing (5 steps)"), FString::Printf(TEXT("active=%d step=%d state=%d"), Ui.bGuideActive ? 1 : 0, Ui.GuideStep, (int32)State)); AutoWait = 0.8f; AutoStep = 29; break;
		case 29: TakeShot(TEXT("ue-m5-ui-14-guide.png")); AutoWait = 0.9f; AutoStep = 30; break;
		case 30:
		{
			int32 Pick = INDEX_NONE;
			for (int32 i = 0; i < WorldRt.Pois.Num(); ++i) { const FString T = WorldRt.Pois[i].Type.ToLower(); if (T == TEXT("service") || T == TEXT("depot")) { Pick = i; break; } }
			if (Pick == INDEX_NONE && WorldRt.Pois.Num() > 0) Pick = 0;
			if (Pick != INDEX_NONE) { WorldPlaceTruck(WorldRt.Pois[Pick].CompS, 1.85f, 0.f); OpenFacilityPanel(Pick); }
			AutoWait = 1.1f; AutoStep = 31; break;
		}
		case 31: GcCheck(Ui.bFacilityOpen && Ui.FacilityRows.Num() >= 4, TEXT("ui: facility panel open with rows"), FString::Printf(TEXT("open=%d rows=%d"), Ui.bFacilityOpen ? 1 : 0, Ui.FacilityRows.Num())); AutoWait = 0.8f; AutoStep = 32; break;
		case 32: TakeShot(TEXT("ue-m5-ui-15-facility.png")); AutoWait = 0.9f; AutoStep = 33; break;
		case 33: Ui.bFacilityOpen = false; Ui.NavDestSel = 0; Ui.NavMapScroll = 0; Ui.NavMapCityFilter = -1; NavigateTo(TEXT("cq_jiefangbei")); AutoWait = 2.0f; AutoStep = 34; break;
		case 34: GcCheck(Ui.NavActive, TEXT("ui: nav HUD active after NavigateTo(cq_jiefangbei)"), FString::Printf(TEXT("active=%d remain=%.0fm"), Ui.NavActive ? 1 : 0, Ui.NavRemainingM)); AutoWait = 0.8f; AutoStep = 35; break;
		case 35: TakeShot(TEXT("ue-m5-ui-16-nav-hud.png")); AutoWait = 0.9f; AutoStep = 36; break;
		case 36: SetNavMapOpen(true); Ui.NavMapCityFilter = -1; Ui.NavDestSel = 0; Ui.NavMapScroll = 0; AutoWait = 1.2f; AutoStep = 37; break;
		case 37: GcCheck(Ui.NavMapOpen, TEXT("ui: nav map open")); AutoWait = 0.8f; AutoStep = 38; break;
		case 38: TakeShot(TEXT("ue-m5-ui-17-nav-map.png")); AutoWait = 0.9f; AutoStep = 39; break;
		case 39: Ui.NavMapCityFilter = 0; Ui.NavDestSel = 2; Ui.NavMapScroll = 0; AutoWait = 1.2f; AutoStep = 40; break;
		case 40: AutoWait = 0.6f; AutoStep = 41; break;
		case 41: TakeShot(TEXT("ue-m5-ui-18-nav-map-filter.png")); AutoWait = 0.9f; AutoStep = 42; break;
		case 42: SetNavMapOpen(false); AutoWait = 0.7f; AutoStep = 43; break;
		default:
			GcEnd();
			ShanhaiMarket::SetDateOverride(0);
			FPlatformMisc::RequestExit(false);
			break;
		}
		return;
	}

	// M5.1b settings + facility-stop script: O settings weather lock (auto/clear/rain/fog) persistence + E facility
	// entries for pickup/delivery stops (plain driving) and legacy delivery bay. Screenshots: artifacts/ue/ue-m5-settings-*.
	if (AutoName == TEXT("settings"))
	{
		static int32 PickupStopIdx = INDEX_NONE;
		switch (AutoStep)
		{
		case 0:
		{
			GcBegin(TEXT("settings"));
			ShanhaiMarket::SetDateOverride(20261222);
			Career = ShanhaiCareer::Defaults();
			Career.CompanyName = TEXT("山海联运");
			Career.Money = 120000; Career.Level = 3; Career.Onboarding = 1;
			CurrentSlot = 1;
			ShanhaiCompany::EnsureOrders(Career);
			EnterWorldCity(TEXT("chongqing"));
			State = EShanhaiState::Paused;
			OpenSettings();
			SettingsSel = 2;
			AutoWait = 1.4f; AutoStep = 1; break;
		}
		case 1:
			GcCheck(bSettingsOpen && Ui.bShowSettings && Ui.SettingsSel == 2 && Ui.SettingsWeatherMode == -1,
				TEXT("settings: weather-lock row (2) selected; default = auto (-1)"),
				FString::Printf(TEXT("open=%d sel=%d uiMode=%d careerMode=%d"), bSettingsOpen ? 1 : 0, Ui.SettingsSel, Ui.SettingsWeatherMode, Career.WeatherMode));
			TakeShot(TEXT("ue-m5-settings-01-weather-auto.png")); AutoWait = 0.9f; AutoStep = 2; break;
		case 2:
			AdjustSetting(2, +1); AutoWait = 0.7f; AutoStep = 3; break;
		case 3:
			GcCheck(Career.WeatherMode == 0 && Ui.SettingsWeatherMode == 0 && ShanhaiWeather::TargetKind(Career.WeatherSeed, Career.GameMinutes, Career.WeatherMode) == ShanhaiWeather::EKind::Clear,
				TEXT("settings: weather auto -> clear (0) live + UI"), FString::Printf(TEXT("career=%d ui=%d"), Career.WeatherMode, Ui.SettingsWeatherMode));
			AdjustSetting(2, +1); AutoWait = 2.2f; AutoStep = 4; break;
		case 4:
			GcCheck(Career.WeatherMode == 1 && Ui.SettingsWeatherMode == 1 && ShanhaiWeather::TargetKind(Career.WeatherSeed, Career.GameMinutes, Career.WeatherMode) == ShanhaiWeather::EKind::Rain,
				TEXT("settings: weather locked to rain (1) live + UI"), FString::Printf(TEXT("career=%d ui=%d"), Career.WeatherMode, Ui.SettingsWeatherMode));
			TakeShot(TEXT("ue-m5-settings-02-weather-rain.png")); AutoWait = 0.9f; AutoStep = 5; break;
		case 5:
			AdjustSetting(2, +1); AutoWait = 2.2f; AutoStep = 6; break;
		case 6:
			GcCheck(Career.WeatherMode == 2 && Ui.SettingsWeatherMode == 2 && ShanhaiWeather::TargetKind(Career.WeatherSeed, Career.GameMinutes, Career.WeatherMode) == ShanhaiWeather::EKind::Fog,
				TEXT("settings: weather locked to fog (2) live + UI"), FString::Printf(TEXT("career=%d ui=%d"), Career.WeatherMode, Ui.SettingsWeatherMode));
			TakeShot(TEXT("ue-m5-settings-03-weather-fog.png")); AutoWait = 0.9f; AutoStep = 7; break;
		case 7:
			AdjustSetting(2, +1); AutoWait = 0.7f; AutoStep = 8; break;
		case 8:
			GcCheck(Career.WeatherMode == -1 && Ui.SettingsWeatherMode == -1
				&& ShanhaiWeather::TargetKind(Career.WeatherSeed, Career.GameMinutes, -1) == ShanhaiWeather::WeatherAt(Career.WeatherSeed, Career.GameMinutes),
				TEXT("settings: weather cycle wraps back to auto (-1) = seed/date schedule"), FString::Printf(TEXT("career=%d ui=%d"), Career.WeatherMode, Ui.SettingsWeatherMode));
			CloseSettings();
			State = EShanhaiState::Playing;
			AutoWait = 0.8f; AutoStep = 9; break;
		case 9:
		{
			// Find a freight pickup stop (not service/depot): production facility entry must accept it in plain driving.
			PickupStopIdx = INDEX_NONE;
			for (int32 i = 0; i < WorldRt.Pois.Num(); ++i)
			{
				const FString T = WorldRt.Pois[i].Type.ToLower();
				if ((T == TEXT("pickup") || T == TEXT("delivery")) && FMath::Abs(WorldRt.Pois[i].CompS - 14450.f) > 30.f) { PickupStopIdx = i; break; }
			}
			GcCheck(PickupStopIdx != INDEX_NONE, TEXT("facility: found a pickup/delivery stop POI in Chongqing"), FString::Printf(TEXT("idx=%d pois=%d"), PickupStopIdx, WorldRt.Pois.Num()));
			if (PickupStopIdx != INDEX_NONE)
			{
				const FShanhaiWorldPoi& P = WorldRt.Pois[PickupStopIdx];
				bAutoDrive = false;
				WorldPlaceTruck(P.CompS, 1.85f, 0.f);
			}
			AutoWait = 1.1f; AutoStep = 10; break;
		}
		case 10:
		{
			if (PickupStopIdx == INDEX_NONE) { AutoStep = 12; AutoWait = 0.2f; break; }
			const FShanhaiWorldPoi& P = WorldRt.Pois[PickupStopIdx];
			const int32 FP = FindFacilityPoiAtTruck(true);
			GcCheck(FP != INDEX_NONE && FMath::Abs(WorldRt.Pois[FP].CompS - P.CompS) < 1.f,
				TEXT("facility: pickup/delivery stop accepted by FindFacilityPoiAtTruck(true)"),
				FString::Printf(TEXT("pickup=%s@%.0f found=%d@%.0f"), *P.Name, P.CompS, FP == INDEX_NONE ? -1 : FP, FP == INDEX_NONE ? -1.f : WorldRt.Pois[FP].CompS));
			if (FP != INDEX_NONE) { OpenFacilityPanel(FP); }
			AutoWait = 1.0f; AutoStep = 11; break;
		}
		case 11:
		{
			bool bHasOrder = false, bHasRefresh = false, bHasMarket = false;
			for (int32 r = 0; r < FacilityActions.Num(); ++r)
			{
				const FString A = FacilityActions[r];
				if (A == TEXT("take_order")) bHasOrder = true;
				if (A == TEXT("refresh_market")) bHasRefresh = true;
				if (A == TEXT("market")) bHasMarket = true;
			}
			const FString PType = (PickupStopIdx == INDEX_NONE) ? FString() : WorldRt.Pois[PickupStopIdx].Type;
			GcCheck(Ui.bFacilityOpen && Ui.FacilityKind == 1 && Ui.FacilityRows.Num() >= 4 && bHasOrder && bHasRefresh && bHasMarket,
				TEXT("facility: pickup/delivery stop opens kind=1 panel with 接公司单/刷新货源/进入市场"),
				FString::Printf(TEXT("open=%d kind=%d rows=%d order=%d refresh=%d market=%d type=%s"), Ui.bFacilityOpen ? 1 : 0, Ui.FacilityKind, Ui.FacilityRows.Num(), bHasOrder ? 1 : 0, bHasRefresh ? 1 : 0, bHasMarket ? 1 : 0, *PType));
			TakeShot(TEXT("ue-m5-settings-04-facility-stop.png")); AutoWait = 0.9f; AutoStep = 12; break;
		}
		case 12:
			Ui.bFacilityOpen = false;
			bAutoDrive = false;
			WorldPlaceTruck(14450.f, 1.85f, 0.f); // legacy delivery bay at Chongqing DropS; nearest stop is a delivery POI
			AutoWait = 1.1f; AutoStep = 13; break;
		case 13:
		{
			const int32 FP = FindFacilityPoiAtTruck(true);
			GcCheck(Truck.bCanInteract && FP != INDEX_NONE && WorldRt.Pois[FP].Type.ToLower() == TEXT("delivery"),
				TEXT("facility: delivery bay at DropS maps to a delivery stop facility entry"),
				FString::Printf(TEXT("canInteract=%d found=%d type=%s"), Truck.bCanInteract ? 1 : 0, FP == INDEX_NONE ? -1 : FP, FP == INDEX_NONE ? TEXT("-") : *WorldRt.Pois[FP].Type));
			if (FP != INDEX_NONE) { OpenFacilityPanel(FP); }
			AutoWait = 1.0f; AutoStep = 14; break;
		}
		case 14:
		{
			bool bDeliver = false, bDeliverEnabled = false;
			for (int32 r = 0; r < FacilityActions.Num(); ++r)
			{
				if (FacilityActions[r] == TEXT("deliver"))
				{
					bDeliver = true;
					TArray<FString> P; Ui.FacilityRows[r].ParseIntoArray(P, TEXT("|"), false);
					bDeliverEnabled = P.Num() >= 3 && P[2] == TEXT("1");
				}
			}
			GcCheck(Ui.bFacilityOpen && Ui.FacilityKind == 1 && bDeliver && bDeliverEnabled,
				TEXT("facility: delivery bay kind=1 panel exposes enabled 交付并结算本趟 row"),
				FString::Printf(TEXT("open=%d kind=%d rows=%d deliver=%d enabled=%d canInteract=%d"), Ui.bFacilityOpen ? 1 : 0, Ui.FacilityKind, Ui.FacilityRows.Num(), bDeliver ? 1 : 0, bDeliverEnabled ? 1 : 0, Truck.bCanInteract ? 1 : 0));
			TakeShot(TEXT("ue-m5-settings-05-facility-delivery.png")); AutoWait = 0.9f; AutoStep = 15; break;
		}
		default:
			Ui.bFacilityOpen = false;
			bSettingsOpen = false;
			ShanhaiMarket::SetDateOverride(0);
			GcEnd();
			FPlatformMisc::RequestExit(false);
			break;
		}
		return;
	}

	if (AutoName == TEXT("company"))
	{
		switch (AutoStep)
		{
		case 0:
		{
			GcBegin(TEXT("company"));
			GcCompanyChecks();
			Career = ShanhaiCareer::Defaults();
			ShanhaiMarket::SetDateOverride(20261222);
			ShanhaiMarket::EnsureFresh(Career, 1766332800);
			SaveCareer(TEXT("gc_company_show"));
			EnterCompany(0); AutoWait = 1.1f; AutoStep = 1; break;
		}
		case 1: TakeShot(TEXT("ue-gc-company-01-overview.png")); AutoWait = 0.8f; AutoStep = 2; break;
		case 2: Ui.CompanyTab = 1; Ui.CompanyRow = 0; AutoWait = 0.9f; AutoStep = 3; break;
		case 3: TakeShot(TEXT("ue-gc-company-02-tractors.png")); AutoWait = 0.8f; AutoStep = 4; break;
		case 4: Ui.CompanyTab = 2; Ui.CompanyRow = 0; AutoWait = 0.9f; AutoStep = 5; break;
		case 5: TakeShot(TEXT("ue-gc-company-03-trailers.png")); AutoWait = 0.8f; AutoStep = 6; break;
		case 6: Ui.CompanyTab = 3; Ui.CompanyRow = 0; AutoWait = 0.9f; AutoStep = 7; break;
		case 7: TakeShot(TEXT("ue-gc-company-04-drivers.png")); AutoWait = 0.8f; AutoStep = 8; break;
		case 8: Ui.CompanyTab = 4; Ui.CompanyRow = 0; AutoWait = 0.9f; AutoStep = 9; break;
		case 9: TakeShot(TEXT("ue-gc-company-05-finance.png")); AutoWait = 0.8f; AutoStep = 10; break;
		case 10: Ui.CompanyTab = 5; Ui.CompanyRow = 0; AutoWait = 0.9f; AutoStep = 11; break;
		case 11: TakeShot(TEXT("ue-gc-company-06-ledger.png")); AutoWait = 0.8f; AutoStep = 12; break;
		default:
			GcEnd();
			ShanhaiMarket::SetDateOverride(0);
			FPlatformMisc::RequestExit(false);
			break;
		}
		return;
	}

	if (AutoName == TEXT("slots"))
	{
		switch (AutoStep)
		{
		case 0:
		{
			GcBegin(TEXT("slots"));
			GcSlotsChecks();
			ShanhaiMarket::SetDateOverride(20261222);
			EnterSaveSlots(); AutoWait = 1.1f; AutoStep = 1; break;
		}
		case 1: TakeShot(TEXT("ue-gc-slots-01-page.png")); AutoWait = 0.8f; AutoStep = 2; break;
		case 2: Ui.SlotModal = 1; Ui.SlotInput = TEXT("山海联运"); Ui.SlotBrand = 0; Ui.SlotModalTitle = TEXT("新建公司 · 存档 1"); Ui.SlotModalSub = TEXT("2–12 字 · Tab 切换预设名 · 字母数字可输入 · ←/→ 选品牌色 · Enter 确认"); AutoWait = 0.9f; AutoStep = 3; break;
		case 3: TakeShot(TEXT("ue-gc-slots-02-new-company.png")); AutoWait = 0.8f; AutoStep = 4; break;
		case 4: Ui.SlotModal = 0; RefreshSlotCards(); AutoWait = 0.8f; AutoStep = 5; break;
		case 5: TakeShot(TEXT("ue-gc-slots-03-cards.png")); AutoWait = 0.6f; AutoStep = 6; break;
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
