// Copyright (c) 2026 Shanhai Between. All Rights Reserved.
// M4 gameplay pages (market / explore / garage ops): shared design-space geometry + label/action helpers.
// Used by SShanhaiOverlay::OnPaint (ShanhaiUI.cpp), AShanhaiGameMode::ReadInputGameplay / UpdateAutoGameplay
// (ShanhaiAutoGameplay.cpp) so drawing, hit-testing and scripts agree on one layout.
#pragma once

#include "CoreMinimal.h"
#include "ShanhaiCareer.h"
#include "ShanhaiMarket.h"
#include "ShanhaiExplore.h"

namespace ShanhaiGameplayUi
{
	// ---------------- market page geometry (1440x900 design space) ----------------
	inline constexpr int32 MarketRowsVisible = 6;
	inline constexpr float MarketRowTop = 244.f;
	inline constexpr float MarketRowH = 78.f;
	inline constexpr float MarketRowStep = 86.f;
	inline constexpr float MarketListX = 84.f;
	inline constexpr float MarketListW = 696.f;
	inline constexpr float MarketDetailX = 800.f;
	inline constexpr float MarketDetailW = 556.f;

	// ---------------- explore page geometry ----------------
	inline constexpr int32 AchVisibleRows = 8;   // 2 columns x 8 rows = 16 cells visible
	inline constexpr float AchTop = 232.f;
	inline constexpr float AchStep = 67.f;
	inline constexpr float AchCellH = 59.f;

	// ---------------- garage ops ----------------
	inline constexpr int32 GarageActionCount = 15; // 3 garages + 4 trucks + 6 drivers + borrow + repay

	// ---------------- labels ----------------
	inline FString MarketCityId(int32 CityIdx)
	{
		switch (CityIdx)
		{
		case 1: return TEXT("chongqing");
		case 2: return TEXT("xian");
		case 3: return TEXT("chengdu");
		case 4: return TEXT("corridor");
		default: return TEXT("all");
		}
	}
	inline FString MarketCityLabel(int32 CityIdx)
	{
		switch (CityIdx)
		{
		case 1: return TEXT("重庆");
		case 2: return TEXT("西安");
		case 3: return TEXT("成都");
		case 4: return TEXT("走廊");
		default: return TEXT("全部");
		}
	}
	inline FString CargoFilterLabel(int32 CargoIdx)
	{
		if (CargoIdx <= 0) return TEXT("全部货类");
		const TArray<FShanhaiCargoClassDef>& Classes = ShanhaiCareer::CargoClasses();
		if (Classes.IsValidIndex(CargoIdx - 1)) return Classes[CargoIdx - 1].Name;
		return TEXT("全部货类");
	}
	inline FString SortLabel(int32 Sort)
	{
		switch (Sort & 3)
		{
		case 1: return TEXT("价格 ↓");
		case 2: return TEXT("距离 ↑");
		case 3: return TEXT("等级 ↑");
		default: return TEXT("默认");
		}
	}
	inline FString UrgencyLabel(int32 Urgency)
	{
		return Urgency >= 2 ? TEXT("特急") : (Urgency == 1 ? TEXT("加急") : FString());
	}
	inline FString ShiftLabel(const FString& Shift)
	{
		if (Shift == TEXT("night")) return TEXT("夜班");
		if (Shift == TEXT("morning")) return TEXT("早班");
		return TEXT("黄昏");
	}
	inline FString ActionVerb(const FString& Action)
	{
		if (Action == TEXT("pickup")) return TEXT("取货");
		if (Action == TEXT("transfer")) return TEXT("中转");
		return TEXT("卸货");
	}
	inline FString ActionVerbShort(const FString& Action)
	{
		if (Action == TEXT("pickup")) return TEXT("取");
		if (Action == TEXT("transfer")) return TEXT("转");
		return TEXT("卸");
	}
	inline FString StopBadge(int32 Index)
	{
		static const TCHAR* Badges[3] = { TEXT("①"), TEXT("②"), TEXT("③") };
		return Badges[FMath::Clamp(Index, 0, 2)];
	}
	inline FString MmSs(float Seconds)
	{
		const int32 S = FMath::Max(0, FMath::RoundToInt(Seconds));
		return FString::Printf(TEXT("%d:%02d"), S / 60, S % 60);
	}
	inline FString Hms(float Seconds)
	{
		const int32 S = FMath::Max(0, FMath::RoundToInt(Seconds));
		return FString::Printf(TEXT("%d:%02d:%02d"), S / 3600, (S % 3600) / 60, S % 60);
	}
	inline FString Money(int32 V)
	{
		return FText::AsNumber(FMath::Max(0, V)).ToString();
	}
	inline FString CityLabel(const FString& CityId)
	{
		if (CityId == TEXT("chongqing")) return TEXT("重庆");
		if (CityId == TEXT("xian")) return TEXT("西安");
		if (CityId == TEXT("chengdu")) return TEXT("成都");
		if (CityId == TEXT("corridor")) return TEXT("城际走廊");
		return CityId;
	}

	// ---------------- market lists (one builder for UI + input + scripts) ----------------
	inline TArray<FMarketOffer> FeaturedOffers()
	{
		TArray<FMarketOffer> Out;
		const TArray<FShanhaiContractDef>& F = ShanhaiMarket::FeaturedContracts();
		for (int32 i = 0; i < F.Num(); ++i) { FMarketOffer O; O.Def = F[i]; O.Slot = i; O.Urgency = 0; Out.Add(O); }
		return Out;
	}
	inline TArray<FMarketOffer> BuildTabList(const FShanhaiCareer& C, int32 Tab, int32 CityIdx, int32 CargoIdx, int32 Sort, bool bMaxOnly)
	{
		if (Tab == 1) return ShanhaiMarket::DailyOffers(C, ShanhaiMarket::TodayKey());
		FMarketFilter F;
		F.City = MarketCityId(CityIdx);
		F.CargoType = CargoIdx > 0 ? (CargoIdx - 1) : -1;
		F.Sort = Sort;
		F.MaxLevelOnly = bMaxOnly ? 1 : 0;
		return ShanhaiMarket::FilterOffers(Tab == 2 ? FeaturedOffers() : ShanhaiMarket::MarketOffers(C), F, C);
	}
	inline int32 TabTotal(const FShanhaiCareer& C, int32 Tab)
	{
		if (Tab == 1) return 3;
		if (Tab == 2) return ShanhaiMarket::FeaturedContracts().Num();
		return 16;
	}
	inline int32 TabMaxScroll(const FShanhaiCareer& C, int32 Tab)
	{
		return FMath::Max(0, TabTotal(C, Tab) - MarketRowsVisible);
	}

	// ---------------- achievements: display order + 1-line conditions ----------------
	inline TArray<FString> OrderedAchievementIds()
	{
		return {
			TEXT("first_job"),
			TEXT("clean5"), TEXT("expressway"), TEXT("veteran10"), TEXT("star_collector"), TEXT("all_routes"), TEXT("clean_chain"), TEXT("night_owl"), TEXT("intact10"), TEXT("three_star_master"), TEXT("long_haul"),
			TEXT("level5"), TEXT("fleet"), TEXT("capital50k"), TEXT("fleet3"), TEXT("garage3"), TEXT("driver5"), TEXT("reputation"),
			TEXT("three_cities"), TEXT("landmark_all"), TEXT("explore_100"),
			TEXT("daily_first"), TEXT("daily_streak3")
		};
	}
	inline FString AchievementDesc(const FString& Id)
	{
		if (Id == TEXT("first_job")) return TEXT("完成第一趟运输");
		if (Id == TEXT("clean5")) return TEXT("零剐蹭抵达累计 5 次");
		if (Id == TEXT("expressway")) return TEXT("完成 1 趟高速 / 跨城长途");
		if (Id == TEXT("level5")) return TEXT("公司等级达到 Lv.5");
		if (Id == TEXT("fleet")) return TEXT("拥有 2 辆车 或 2 座车库");
		if (Id == TEXT("capital50k")) return TEXT("资金达到 ¥50,000");
		if (Id == TEXT("veteran10")) return TEXT("累计完成 10 趟运输");
		if (Id == TEXT("star_collector")) return TEXT("累计星数达到 15 ★");
		if (Id == TEXT("all_routes")) return TEXT("旧四线各完成 1 单（legacy）");
		if (Id == TEXT("clean_chain")) return TEXT("连续 3 单货物完好 ≥95%");
		if (Id == TEXT("night_owl")) return TEXT("完成 3 份限时 / 夜班合同");
		if (Id == TEXT("three_cities")) return TEXT("到访重庆 / 西安 / 成都");
		if (Id == TEXT("landmark_all")) return TEXT("发现三城全部 20 个官方地标");
		if (Id == TEXT("explore_100")) return TEXT("任一城市探索度达到 100%");
		if (Id == TEXT("daily_first")) return TEXT("完成 1 单每日挑战");
		if (Id == TEXT("daily_streak3")) return TEXT("连续 3 天全清每日挑战");
		if (Id == TEXT("intact10")) return TEXT("连续 10 单货物完好 ≥95%");
		if (Id == TEXT("three_star_master")) return TEXT("累计 20 趟三星达成");
		if (Id == TEXT("long_haul")) return TEXT("完成 1 趟跨城走廊长途");
		if (Id == TEXT("fleet3")) return TEXT("拥有 3 辆卡车");
		if (Id == TEXT("garage3")) return TEXT("拥有 3 城车库");
		if (Id == TEXT("driver5")) return TEXT("雇佣 5 名司机");
		if (Id == TEXT("reputation")) return TEXT("公司声望达到 500");
		return FString();
	}

	// ---------------- garage ops: flat focusable action list (0..2 garages, 3..6 trucks, 7..12 drivers, 13 borrow, 14 repay) ----------------
	struct FGarageAction
	{
		int32 Kind = 0; // 0 garage, 1 truck, 2 driver, 3 borrow, 4 repay
		FString Target;
		FString Label;
		FString Sub;
		int32 Cost = 0;
		bool bEnabled = true;
	};
	inline TArray<FGarageAction> BuildGarageActions(const FShanhaiCareer& C)
	{
		TArray<FGarageAction> A;
		for (const ShanhaiCareer::FShanhaiGarageDef& G : ShanhaiCareer::GarageCatalog())
		{
			FGarageAction X; X.Kind = 0; X.Target = G.CityId;
			const int32 Lv = ShanhaiCareer::GarageLevel(C, G.CityId);
			if (Lv == 0) { X.Label = FString::Printf(TEXT("购入 %s"), *G.Name); X.Cost = G.BuyPrice; X.Sub = FString::Printf(TEXT("¥%s"), *Money(X.Cost)); X.bEnabled = C.Money >= X.Cost; }
			else if (Lv < 3) { X.Label = FString::Printf(TEXT("升级 %s → Lv.%d"), *G.Name, Lv + 1); X.Cost = G.UpgradeCost[Lv - 1]; X.Sub = FString::Printf(TEXT("¥%s"), *Money(X.Cost)); X.bEnabled = C.Money >= X.Cost; }
			else { X.Label = FString::Printf(TEXT("%s · Lv.3 已满级"), *G.Name); X.bEnabled = false; }
			A.Add(X);
		}
		for (const ShanhaiCareer::FShanhaiTruckDef& T : ShanhaiCareer::TruckCatalog())
		{
			FGarageAction X; X.Kind = 1; X.Target = T.Id;
			if (!C.OwnedTrucks.Contains(T.Id)) { X.Label = FString::Printf(TEXT("购买 %s"), *T.Name); X.Cost = T.Price; X.Sub = FString::Printf(TEXT("¥%s · 需 Lv.%d"), *Money(X.Cost), T.MinLevel); X.bEnabled = C.Money >= X.Cost && C.Level >= T.MinLevel; }
			else if (C.CurrentTruck == T.Id) { X.Label = TEXT("当前座驾"); X.bEnabled = false; }
			else { X.Label = TEXT("切换座驾"); X.bEnabled = true; }
			A.Add(X);
		}
		for (const ShanhaiCareer::FShanhaiDriverDef& D : ShanhaiCareer::DriverCatalog())
		{
			FGarageAction X; X.Kind = 2; X.Target = D.Id;
			if (!C.HiredDrivers.Contains(D.Id)) { X.Label = FString::Printf(TEXT("雇佣 %s"), *D.Name); X.Cost = D.HireCost; X.Sub = FString::Printf(TEXT("¥%s · 技能 %d"), *Money(X.Cost), D.Skill); X.bEnabled = C.HiredDrivers.Num() < 6 && C.Money >= X.Cost; }
			else { X.Label = TEXT("切换岗位"); X.bEnabled = true; }
			A.Add(X);
		}
		{
			FGarageAction X; X.Kind = 3; X.Target = TEXT("5000"); X.Label = TEXT("借款 ¥5,000"); X.Cost = 5000;
			X.bEnabled = ShanhaiCareer::AvailableCredit(C) >= 5000; A.Add(X);
		}
		{
			FGarageAction X; X.Kind = 4; X.Target = TEXT("5000"); X.Label = TEXT("还款 ¥5,000"); X.Cost = 5000;
			X.bEnabled = C.LoanBalance > 0 && C.Money > 0; A.Add(X);
		}
		return A;
	}
	inline int32 NextDriverPost(const FShanhaiCareer& C, const FString& DriverId)
	{
		// cycle: chongqing -> xian (owned) -> chengdu (owned) -> corridor
		TArray<FString> Posts;
		if (ShanhaiCareer::GarageLevel(C, TEXT("chongqing")) > 0) Posts.Add(TEXT("chongqing"));
		if (ShanhaiCareer::GarageLevel(C, TEXT("xian")) > 0) Posts.Add(TEXT("xian"));
		if (ShanhaiCareer::GarageLevel(C, TEXT("chengdu")) > 0) Posts.Add(TEXT("chengdu"));
		Posts.Add(TEXT("corridor"));
		if (Posts.Num() == 0) return 0;
		const FString Cur = ShanhaiCareer::DriverPost(C, DriverId);
		const int32 Idx = Posts.IndexOfByKey(Cur);
		return (Idx + 1) % Posts.Num(); // index into Posts; caller needs Posts too
	}
}
