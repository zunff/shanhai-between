// Copyright (c) 2026 Shanhai Between. All Rights Reserved.
// M4/M5 gameplay pages (market / explore / garage ops / company / save slots):
// shared design-space geometry + label/action/hit helpers.
// Used by SShanhaiOverlay::OnPaint (ShanhaiUI.cpp + ShanhaiCompanyUI.inl),
// AShanhaiGameMode::ReadInputGameplay (ShanhaiAutoGameplay.cpp) so drawing, hit-testing and scripts agree on one layout.
// M5 contract: docs/M5_UI_SPEC.md.
#pragma once

#include "CoreMinimal.h"
#include "ShanhaiCareer.h"
#include "ShanhaiMarket.h"
#include "ShanhaiExplore.h"
#include "ShanhaiCompany.h"

namespace ShanhaiGameplayUi
{
	// ---------------- market page geometry (1440x900 design space) ----------------
	inline constexpr int32 MarketTabCount = 4;   // M5: + 自有挂车
	inline constexpr int32 MarketRowsVisible = 6;
	inline constexpr float MarketRowTop = 244.f;
	inline constexpr float MarketRowH = 78.f;
	inline constexpr float MarketRowStep = 86.f;
	inline constexpr float MarketListX = 84.f;
	inline constexpr float MarketListW = 696.f;
	inline constexpr float MarketDetailX = 800.f;
	inline constexpr float MarketDetailW = 556.f;
	inline constexpr int32 CargoClassCount = 18;

	// ---------------- explore page geometry ----------------
	inline constexpr int32 AchVisibleRows = 8;   // 2 columns x 8 rows = 16 cells visible
	inline constexpr float AchTop = 232.f;
	inline constexpr float AchStep = 67.f;
	inline constexpr float AchCellH = 59.f;

	// ---------------- garage ops (legacy M4 page; kept for old scripts / data regression only) ----------------
	inline constexpr int32 GarageActionCount = 15; // 3 garages + 4 trucks + 6 drivers + borrow + repay

	// =====================================================================================
	//  M5 COMPANY PAGE (联运公司 · 6 tabs) — 1440x900 design space
	//  Tabs: 0 总览 / 1 车头 / 2 挂车 / 3 司机 / 4 财务 / 5 账本
	// =====================================================================================
	inline constexpr int32 CompanyTabCount = 6;
	inline constexpr int32 CompanyTabOverview = 0;
	inline constexpr int32 CompanyTabTractors = 1;
	inline constexpr int32 CompanyTabTrailers = 2;
	inline constexpr int32 CompanyTabDrivers = 3;
	inline constexpr int32 CompanyTabFinance = 4;
	inline constexpr int32 CompanyTabLedger = 5;

	// header / rails
	inline constexpr float CoTitleX = 64.f;
	inline constexpr float CoTitleY = 40.f;
	inline constexpr float CoTabTop = 126.f;
	inline constexpr float CoTabH = 42.f;
	inline constexpr float CoTabW = 124.f;
	inline constexpr float CoTabStep = 134.f;
	inline constexpr float CoBackX = 1256.f, CoBackY = 40.f, CoBackW = 120.f, CoBackH = 38.f;
	inline constexpr float CoRailX = 64.f, CoRailY = 184.f, CoRailW = 280.f, CoRailH = 668.f;
	inline constexpr float CoMainX = 364.f, CoMainW = 1012.f;
	inline constexpr float CoTopY = 184.f, CoBottomY = 852.f;

	// list panels (left column inside the main area)
	inline constexpr float CoListX = 364.f;
	inline constexpr float CoListTop = 184.f;
	inline constexpr float CoListBottom = 852.f;
	inline constexpr float CoRowTop = 232.f;
	inline constexpr float CoScrollBtnW = 26.f, CoScrollBtnH = 26.f;

	inline FBox2D CoTabRect(int32 Tab)
	{
		const float X = CoTitleX + Tab * CoTabStep;
		return FBox2D(FVector2D(X, CoTabTop), FVector2D(X + CoTabW, CoTabTop + CoTabH));
	}
	inline FBox2D CoBackRect() { return FBox2D(FVector2D(CoBackX, CoBackY), FVector2D(CoBackX + CoBackW, CoBackY + CoBackH)); }
	inline float CoListW(int32 Tab) { return Tab == CompanyTabLedger ? 644.f : 508.f; }
	inline float CoListRight(int32 Tab) { return CoListX + CoListW(Tab); }
	inline FBox2D CoListPanel(int32 Tab) { return FBox2D(FVector2D(CoListX, CoListTop), FVector2D(CoListRight(Tab), CoListBottom)); }
	inline FBox2D CoScrollUpRect(int32 Tab) { return FBox2D(FVector2D(CoListRight(Tab) - 58.f, 192.f), FVector2D(CoListRight(Tab) - 32.f, 218.f)); }
	inline FBox2D CoScrollDownRect(int32 Tab) { return FBox2D(FVector2D(CoListRight(Tab) - 26.f, 192.f), FVector2D(CoListRight(Tab), 218.f)); }

	// rows per tab
	inline int32 CompanyRowH(int32 Tab)
	{
		switch (Tab)
		{
		case CompanyTabDrivers: return 70;
		case CompanyTabFinance: return 84;
		case CompanyTabLedger: return 64;
		default: return 76;
		}
	}
	inline int32 CompanyRowStep(int32 Tab)
	{
		switch (Tab)
		{
		case CompanyTabDrivers: return 78;
		case CompanyTabFinance: return 92;
		case CompanyTabLedger: return 72;
		default: return 84;
		}
	}
	inline int32 CompanyRowsVisibleFor(int32 Tab)
	{
		switch (Tab)
		{
		case CompanyTabTractors:
		case CompanyTabTrailers:
		case CompanyTabDrivers: return 7;
		case CompanyTabFinance: return 3;
		case CompanyTabLedger: return 8;
		default: return 0;
		}
	}
	inline float CompanyRowTop(int32 Tab)
	{
		// finance: 4 summary cards occupy y=184..288; garage rows start below the header at 320.
		return Tab == CompanyTabFinance ? 320.f : CoRowTop;
	}
	inline FBox2D CoRowRect(int32 Tab, int32 RowInView)
	{
		const float X = CoListX;
		const float W = CoListW(Tab);
		const float Y = CompanyRowTop(Tab) + RowInView * CompanyRowStep(Tab);
		return FBox2D(FVector2D(X, Y), FVector2D(X + W, Y + CompanyRowH(Tab)));
	}

	// city pills (tabs 1 & 2): purchase / transfer target city
	inline constexpr float CoCityY = 186.f;
	inline FBox2D CoCityRect(int32 City)
	{
		const float X = 1008.f + City * 116.f;
		return FBox2D(FVector2D(X, CoCityY), FVector2D(X + 108.f, CoCityY + 32.f));
	}

	// company modal (confirm sell / dismiss)
	inline FBox2D CoModalCardRect() { return FBox2D(FVector2D(400.f, 310.f), FVector2D(1040.f, 600.f)); }
	inline FBox2D CoModalCancelRect() { return FBox2D(FVector2D(560.f, 530.f), FVector2D(710.f, 570.f)); }
	inline FBox2D CoModalOkRect() { return FBox2D(FVector2D(730.f, 530.f), FVector2D(880.f, 570.f)); }

	// ---- overview (tab 0) rects ----
	inline FBox2D CoQuickActionRect(int32 Index) { return FBox2D(FVector2D(364.f + Index * 160.f, 306.f), FVector2D(364.f + Index * 160.f + 150.f, 346.f)); }
	inline FBox2D CoOrderRowRect(int32 K) { return FBox2D(FVector2D(892.f, 652.f + K * 60.f), FVector2D(1360.f, 652.f + K * 60.f + 52.f)); }
	inline FBox2D CoOrderAcceptRect(int32 K) { return FBox2D(FVector2D(1272.f, 652.f + K * 60.f + 9.f), FVector2D(1352.f, 652.f + K * 60.f + 43.f)); }
	inline FBox2D CoLedgerMoreRect() { return FBox2D(FVector2D(744.f, 800.f), FVector2D(860.f, 832.f)); }

	// ---- tractors (tab 1) rects ----
	inline FBox2D CoTractorActionRect(int32 Index)
	{
		if (Index >= 0 && Index <= 2) return FBox2D(FVector2D(888.f + Index * 162.f, 430.f), FVector2D(888.f + Index * 162.f + 152.f, 466.f));
		if (Index >= 3 && Index <= 6) { const int32 K = Index - 3; return FBox2D(FVector2D(1226.f, 506.f + K * 58.f + 7.f), FVector2D(1366.f, 506.f + K * 58.f + 45.f)); }
		if (Index >= 7 && Index <= 9) { const int32 K = Index - 7; return FBox2D(FVector2D(888.f + K * 164.f, 778.f), FVector2D(888.f + K * 164.f + 156.f, 816.f)); }
		return FBox2D(FVector2D::ZeroVector, FVector2D::ZeroVector);
	}
	inline FBox2D CoTractorBuyRowRect(int32 K) { return FBox2D(FVector2D(888.f, 506.f + K * 58.f), FVector2D(1376.f, 506.f + K * 58.f + 52.f)); }

	// ---- trailers (tab 2) rects ----
	inline FBox2D CoTrailerActionRect(int32 Index)
	{
		if (Index >= 0 && Index <= 3) return FBox2D(FVector2D(888.f + Index * 124.f, 414.f), FVector2D(888.f + Index * 124.f + 115.f, 450.f));
		if (Index >= 4 && Index <= 6) { const int32 K = Index - 4; return FBox2D(FVector2D(1226.f, 490.f + K * 58.f + 7.f), FVector2D(1366.f, 490.f + K * 58.f + 45.f)); }
		return FBox2D(FVector2D::ZeroVector, FVector2D::ZeroVector);
	}
	inline FBox2D CoTrailerBuyRowRect(int32 K) { return FBox2D(FVector2D(888.f, 490.f + K * 58.f), FVector2D(1376.f, 490.f + K * 58.f + 52.f)); }

	// ---- drivers (tab 3) rects ----
	inline FBox2D CoDriverActionRect(int32 Index)
	{
		const int32 C = Index % 2, R = Index / 2;
		return FBox2D(FVector2D(888.f + C * 250.f, 604.f + R * 48.f), FVector2D(888.f + C * 250.f + 238.f, 604.f + R * 48.f + 40.f));
	}

	// ---- finance (tab 4) rects ----
	inline FBox2D CoFinanceGarageBtnRect(int32 Row) { return FBox2D(FVector2D(740.f, 320.f + Row * 92.f + 24.f), FVector2D(860.f, 320.f + Row * 92.f + 62.f)); }
	inline FBox2D CoLoanBtnRect(int32 K) { return FBox2D(FVector2D(888.f + K * 164.f, 586.f), FVector2D(888.f + K * 164.f + 156.f, 626.f)); }

	// =====================================================================================
	//  M5 SAVE SLOTS PAGE (启动公司存档) — 3 cards + modals, 1440x900 design space
	// =====================================================================================
	inline constexpr int32 SlotCount = 3;
	inline constexpr float SlotCardY = 232.f, SlotCardW = 416.f, SlotCardH = 464.f, SlotCardStep = 448.f;
	inline FBox2D SlotCardRect(int32 Slot)
	{
		const float X = 64.f + Slot * SlotCardStep;
		return FBox2D(FVector2D(X, SlotCardY), FVector2D(X + SlotCardW, SlotCardY + SlotCardH));
	}
	inline FBox2D SlotPrimaryRect(int32 Slot)
	{
		const float X = 64.f + Slot * SlotCardStep;
		return FBox2D(FVector2D(X + 24.f, 604.f), FVector2D(X + 392.f, 648.f));
	}
	inline FBox2D SlotRestoreRect(int32 Slot) { const float X = 64.f + Slot * SlotCardStep; return FBox2D(FVector2D(X + 24.f, 658.f), FVector2D(X + 140.f, 690.f)); }
	inline FBox2D SlotRenameRect(int32 Slot) { const float X = 64.f + Slot * SlotCardStep; return FBox2D(FVector2D(X + 146.f, 658.f), FVector2D(X + 262.f, 690.f)); }
	inline FBox2D SlotDeleteRect(int32 Slot) { const float X = 64.f + Slot * SlotCardStep; return FBox2D(FVector2D(X + 268.f, 658.f), FVector2D(X + 392.f, 690.f)); }

	inline FBox2D SlotModalCardRect() { return FBox2D(FVector2D(400.f, 250.f), FVector2D(1040.f, 670.f)); }
	inline FBox2D SlotModalCancelRect() { return FBox2D(FVector2D(596.f, 600.f), FVector2D(736.f, 642.f)); }
	inline FBox2D SlotModalOkRect() { return FBox2D(FVector2D(752.f, 600.f), FVector2D(948.f, 642.f)); }
	inline FBox2D SlotBrandRect(int32 Brand) { return FBox2D(FVector2D(436.f + Brand * 190.f, 482.f), FVector2D(436.f + Brand * 190.f + 178.f, 538.f)); }
	inline FBox2D SlotBackupRect(int32 Index) { return FBox2D(FVector2D(436.f, 350.f + Index * 68.f), FVector2D(1004.f, 350.f + Index * 68.f + 58.f)); }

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
	inline FString CargoClassName(int32 CargoType)
	{
		if (CargoType < 0) return TEXT("不限");
		const TArray<FShanhaiCargoClassDef>& Classes = ShanhaiCareer::CargoClasses();
		return Classes.IsValidIndex(CargoType) ? Classes[CargoType].Name : FString(TEXT("未知货类"));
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
	inline FString MoneySigned(int32 V)
	{
		return FString::Printf(TEXT("%s¥%s"), V >= 0 ? TEXT("+") : TEXT("-"), *FText::AsNumber(FMath::Abs(V)).ToString());
	}
	inline FString CityLabel(const FString& CityId)
	{
		if (CityId == TEXT("chongqing")) return TEXT("重庆");
		if (CityId == TEXT("xian")) return TEXT("西安");
		if (CityId == TEXT("chengdu")) return TEXT("成都");
		if (CityId == TEXT("corridor")) return TEXT("城际走廊");
		return CityId;
	}
	inline FString RegionLabel(const FString& Region)
	{
		return CityLabel(Region);
	}
	inline FString NextCityId(const FString& CityId)
	{
		if (CityId == TEXT("chongqing")) return TEXT("xian");
		if (CityId == TEXT("xian")) return TEXT("chengdu");
		return TEXT("chongqing");
	}
	inline FString NextOwnedCity(const FShanhaiCareer& C, const FString& Current)
	{
		static const TCHAR* Order[3] = { TEXT("chongqing"), TEXT("xian"), TEXT("chengdu") };
		int32 Start = 0;
		for (int32 i = 0; i < 3; ++i) if (Current == Order[i]) Start = i;
		for (int32 k = 1; k <= 3; ++k)
		{
			const FString Cand = Order[(Start + k) % 3];
			if (Cand != Current && ShanhaiCareer::GarageLevel(C, Cand) > 0) return Cand;
		}
		return FString();
	}
	inline FString NextRegion(const FString& Region)
	{
		if (Region == TEXT("chongqing")) return TEXT("xian");
		if (Region == TEXT("xian")) return TEXT("chengdu");
		if (Region == TEXT("chengdu")) return TEXT("corridor");
		return TEXT("chongqing");
	}
	inline FString CargoPrefLabel(int32 Pref)
	{
		return Pref < 0 ? FString(TEXT("不限")) : CargoClassName(Pref);
	}
	inline FString LedgerTimeLabel(int64 GameMin)
	{
		const int32 Day = ShanhaiCompany::GameDayOf(GameMin);
		const int32 M = (int32)((GameMin % 1440 + 1440) % 1440);
		return FString::Printf(TEXT("第 %d 天 %02d:%02d"), Day + 1, M / 60, M % 60);
	}
	inline FString TodayLabel(const FShanhaiCareer& C)
	{
		return FString::Printf(TEXT("第 %d 天  ·  %s"), ShanhaiCompany::GameDayOf(C.GameMinutes) + 1, *ShanhaiCompany::GameTimeLabel(C));
	}

	// =====================================================================================
	//  Market lists (one builder for UI + input + scripts)
	// =====================================================================================
	inline TArray<FMarketOffer> FeaturedOffers()
	{
		TArray<FMarketOffer> Out;
		const TArray<FShanhaiContractDef>& F = ShanhaiMarket::FeaturedContracts();
		for (int32 i = 0; i < F.Num(); ++i) { FMarketOffer O; O.Def = F[i]; O.Slot = i; O.Urgency = 0; Out.Add(O); }
		return Out;
	}
	inline TArray<FMarketOffer> BuildTabList(const FShanhaiCareer& C, int32 Tab, int32 CityIdx, int32 CargoIdx, int32 Sort, bool bMaxOnly)
	{
		if (Tab == 1) return ShanhaiMarket::DailyOffers(C, ShanhaiMarket::GameTodayKey(C));
		FMarketFilter F;
		F.City = MarketCityId(CityIdx);
		F.CargoType = CargoIdx > 0 ? (CargoIdx - 1) : -1;
		F.Sort = Sort;
		F.MaxLevelOnly = bMaxOnly ? 1 : 0;
		if (Tab == 3) return ShanhaiMarket::FilterOffers(ShanhaiMarket::OwnTrailerOffers(C), F, C);
		return ShanhaiMarket::FilterOffers(Tab == 2 ? FeaturedOffers() : ShanhaiMarket::MarketOffers(C), F, C);
	}
	inline int32 TabTotal(const FShanhaiCareer& C, int32 Tab)
	{
		if (Tab == 1) return 3;
		if (Tab == 2) return ShanhaiMarket::FeaturedContracts().Num();
		if (Tab == 3) return ShanhaiMarket::OwnTrailerOffers(C).Num();
		return 16;
	}
	inline int32 TabMaxScroll(const FShanhaiCareer& C, int32 Tab)
	{
		return FMath::Max(0, TabTotal(C, Tab) - MarketRowsVisible);
	}

	// =====================================================================================
	//  Achievements: display order + 1-line conditions (M5: 35 items, 20 landmarks)
	// =====================================================================================
	inline bool HasAchievementId(const FString& Id)
	{
		for (const TPair<FString, FString>& A : ShanhaiCareer::Achievements()) { if (A.Key == Id) return true; }
		return false;
	}
	inline TArray<FString> OrderedAchievementIds()
	{
		static const TCHAR* Preferred[] = {
			TEXT("first_job"),
			TEXT("clean5"), TEXT("expressway"), TEXT("veteran10"), TEXT("star_collector"), TEXT("all_routes"), TEXT("clean_chain"), TEXT("night_owl"), TEXT("intact10"), TEXT("three_star_master"), TEXT("long_haul"),
			TEXT("level5"), TEXT("fleet"), TEXT("capital50k"), TEXT("fleet3"), TEXT("garage3"), TEXT("driver5"), TEXT("reputation"),
			TEXT("three_cities"), TEXT("landmark_all"), TEXT("explore_100"),
			TEXT("daily_first"), TEXT("daily_streak3"),
			TEXT("first_driver"), TEXT("first_trailer"), TEXT("first_driver_trip"), TEXT("fleet9"), TEXT("cargo18"), TEXT("company_lv10"), TEXT("driver9"), TEXT("trailer3"), TEXT("tractor4"), TEXT("garage_max"), TEXT("own_order10"), TEXT("capital100k"), TEXT("cq_branches")
		};
		TArray<FString> Out;
		for (const TCHAR* Id : Preferred) { if (HasAchievementId(Id)) Out.AddUnique(Id); }
		for (const TPair<FString, FString>& A : ShanhaiCareer::Achievements()) { Out.AddUnique(A.Key); }
		return Out;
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
		if (Id == TEXT("all_routes")) return TEXT("完成三城主干 + 走廊各 1 单");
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
		if (Id == TEXT("fleet3")) return TEXT("拥有 3 辆卡车 / 车头");
		if (Id == TEXT("garage3")) return TEXT("拥有 3 城车库");
		if (Id == TEXT("driver5")) return TEXT("雇佣 5 名司机");
		if (Id == TEXT("reputation")) return TEXT("公司声望达到 500");
		if (Id == TEXT("first_driver")) return TEXT("雇佣首名司机");
		if (Id == TEXT("first_trailer")) return TEXT("拥有首辆自有挂车");
		if (Id == TEXT("first_driver_trip")) return TEXT("司机完成首趟出车并带来收入");
		if (Id == TEXT("fleet9")) return TEXT("三城满级 · 9 个车头位满编");
		if (Id == TEXT("cargo18")) return TEXT("承运全部 18 种货类");
		if (Id == TEXT("company_lv10")) return TEXT("公司等级达到 Lv.10");
		if (Id == TEXT("driver9")) return TEXT("雇佣 9 名司机");
		if (Id == TEXT("trailer3")) return TEXT("同时拥有厢式 / 冷藏 / 平板 3 类挂车");
		if (Id == TEXT("tractor4")) return TEXT("拥有 4 款车头");
		if (Id == TEXT("garage_max")) return TEXT("三城车库全部升至 Lv.3");
		if (Id == TEXT("own_order10")) return TEXT("完成 10 单自有挂车专线");
		if (Id == TEXT("capital100k")) return TEXT("资金达到 ¥100,000");
		if (Id == TEXT("cq_branches")) return TEXT("探索重庆 4 条新支路");
		return FString();
	}

	// =====================================================================================
	//  Legacy garage ops: flat focusable action list (old M4 page, kept for old scripts only)
	// =====================================================================================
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
		TArray<FString> Posts;
		if (ShanhaiCareer::GarageLevel(C, TEXT("chongqing")) > 0) Posts.Add(TEXT("chongqing"));
		if (ShanhaiCareer::GarageLevel(C, TEXT("xian")) > 0) Posts.Add(TEXT("xian"));
		if (ShanhaiCareer::GarageLevel(C, TEXT("chengdu")) > 0) Posts.Add(TEXT("chengdu"));
		Posts.Add(TEXT("corridor"));
		if (Posts.Num() == 0) return 0;
		const FString Cur = ShanhaiCareer::DriverPost(C, DriverId);
		const int32 Idx = Posts.IndexOfByKey(Cur);
		return (Idx + 1) % Posts.Num();
	}

	// =====================================================================================
	//  M5 COMPANY PAGE — rows / actions / hit-testing
	// =====================================================================================
	struct FCompanyAction
	{
		int32 Kind = 0;
		FString Target;
		FString Arg;
		FString Label;
		FString Sub;
		int32 Cost = 0;
		bool bEnabled = true;
	};
	struct FCompanyRow
	{
		FString Key;
		FString Title;
		FString Sub;
		FString Right;
		FString Tag;
		bool bGood = false;
		bool bWarn = false;
	};
	struct FCompanyHit
	{
		int32 Kind = 0;   // 0 none / 1 tab(Row) / 2 row(Row abs) / 3 action(Index) / 4 back / 5 modal confirm / 6 modal cancel / 7 city(Row) / 8 scroll up / 9 scroll down
		int32 Index = -1;
		int32 Row = -1;
		int32 Sub = -1;
	};
	struct FSlotsHit
	{
		int32 Kind = 0;   // 0 none / 1 card(Slot) / 2 primary(Slot) / 4 rename / 5 delete / 6 restore / 8 modal confirm / 9 modal cancel / 11 backup(Backup) / 12 continue trip / 13 abandon trip / 14 brand(Backup)
		int32 Slot = -1;
		int32 Backup = -1;
	};

	// ---- overview helpers (shared by draw + action builder so indices agree) ----
	inline TArray<const FCompanyOrder*> OverviewCompanyOrders(const FShanhaiCareer& C)
	{
		TArray<const FCompanyOrder*> Out;
		for (const FCompanyOrder& O : C.CompanyOrders)
		{
			if (O.Status == 0 && O.ExpireMin > C.GameMinutes) { Out.Add(&O); if (Out.Num() >= 3) break; }
		}
		return Out;
	}
	inline int32 TodayNet(const FShanhaiCareer& C, int32* OutIncome = nullptr, int32* OutExpense = nullptr)
	{
		const int32 Today = ShanhaiCompany::GameDateKey(C);
		int32 Income = 0, Expense = 0, Net = 0;
		for (const FLedgerEntry& E : C.Ledger)
		{
			if (E.DateKey != Today) continue;
			Net += E.Amount; Income += E.Income; Expense += E.Expense;
		}
		if (OutIncome) *OutIncome = Income;
		if (OutExpense) *OutExpense = Expense;
		return Net;
	}
	inline int32 FleetAssetValue(const FShanhaiCareer& C)
	{
		int32 V = C.Money;
		for (const FTractorUnit& T : C.TractorUnits) V += ShanhaiCompany::TractorResaleValue(T);
		for (const FTrailerUnit& T : C.TrailerUnits) V += ShanhaiCompany::TrailerResaleValue(T);
		return V;
	}
	inline TArray<const FDriverState*> DriversInTransit(const FShanhaiCareer& C, int32 MaxCount = 4)
	{
		TArray<const FDriverState*> Out;
		for (const FDriverState& D : C.DriverStates)
		{
			if (D.bHired && !D.OrderId.IsEmpty()) { Out.Add(&D); if (Out.Num() >= MaxCount) break; }
		}
		return Out;
	}

	// ---- row builder: one source of truth for row count/order/labels ----
	inline TArray<FCompanyRow> BuildCompanyRows(const FShanhaiCareer& C, int32 Tab, int32 City)
	{
		TArray<FCompanyRow> Rows;
		City = FMath::Clamp(City, 0, 2);
		if (Tab == CompanyTabTractors)
		{
			for (int32 i = 0; i < C.TractorUnits.Num(); ++i)
			{
				const FTractorUnit& U = C.TractorUnits[i];
				const ShanhaiCareer::FShanhaiTruckDef* M = ShanhaiCareer::FindTruck(U.ModelId);
				FCompanyRow R; R.Key = U.Uid;
				const FString FullName = M ? M->Name : U.ModelId;
				const int32 Sep = FullName.Find(TEXT(" · "));
				const FString ShortName = Sep > 0 ? FullName.Left(Sep) : FullName;
				R.Title = FString::Printf(TEXT("%s  ·  %s"), *U.Plate, *ShortName);
				FString DriverName;
				if (!U.DriverId.IsEmpty()) { if (const ShanhaiCareer::FShanhaiDriverDef* D = ShanhaiCareer::FindDriver(U.DriverId)) DriverName = D->Name; }
				R.Tag = U.bPlayer ? FString(TEXT("当前座驾")) : (!U.DriverId.IsEmpty() ? FString::Printf(TEXT("司机 · %s"), *DriverName) : FString(TEXT("空闲")));
				R.bGood = U.bPlayer;
				R.Sub = FString::Printf(TEXT("%s  ·  归属 %s  ·  车况 %d%%  ·  里程 %.0f km"), *FullName, *CityLabel(U.CityId), U.Condition, U.OdometerKm);
				R.Right = FString::Printf(TEXT("残值 ¥%s"), *Money(ShanhaiCompany::TractorResaleValue(U)));
				Rows.Add(R);
			}
		}
		else if (Tab == CompanyTabTrailers)
		{
			for (int32 i = 0; i < C.TrailerUnits.Num(); ++i)
			{
				const FTrailerUnit& U = C.TrailerUnits[i];
				const FShanhaiTrailerDef* M = ShanhaiCompany::FindTrailerDef(U.TypeId);
				FCompanyRow R; R.Key = U.Uid;
				R.Title = FString::Printf(TEXT("%s  ·  %s"), M ? *M->Name : *U.TypeId, *U.Plate);
				const bool bCur = C.CurrentTrailer == U.Uid;
				FString DriverName;
				if (!U.DriverId.IsEmpty()) { if (const ShanhaiCareer::FShanhaiDriverDef* D = ShanhaiCareer::FindDriver(U.DriverId)) DriverName = D->Name; }
				R.Tag = bCur ? FString(TEXT("当前挂车")) : (!U.DriverId.IsEmpty() ? FString::Printf(TEXT("司机 · %s"), *DriverName) : FString(TEXT("空闲")));
				R.bGood = bCur;
				R.Sub = FString::Printf(TEXT("归属 %s  ·  载重 +%.1ft  ·  购入 ¥%s%s"), *CityLabel(U.CityId), M ? M->LoadBonusT : 0.f, *Money(U.BoughtPrice), U.bLegacy ? TEXT("  ·  旧档补发") : TEXT(""));
				R.Right = FString::Printf(TEXT("残值 ¥%s"), *Money(ShanhaiCompany::TrailerResaleValue(U)));
				Rows.Add(R);
			}
		}
		else if (Tab == CompanyTabDrivers)
		{
			for (const ShanhaiCareer::FShanhaiDriverDef& Def : ShanhaiCareer::DriverCatalog())
			{
				const FDriverState* DS = ShanhaiCompany::FindDriverState(C, Def.Id);
				FDriverState Fallback; Fallback.Id = Def.Id; Fallback.Region = Def.HomeRegion;
				Fallback.Safety = Def.SkillSafety; Fallback.Punctual = Def.SkillPunctual; Fallback.Business = Def.SkillBusiness;
				const FDriverState& D = DS ? *DS : Fallback;
				FCompanyRow R; R.Key = Def.Id;
				if (D.bHired)
				{
					R.Title = FString::Printf(TEXT("%s  ·  %s  Lv.%d"), *Def.Name, ShanhaiCompany::DriverLevelTitle(D.Level), D.Level);
					R.Sub = FString::Printf(TEXT("%s  ·  区域 %s  ·  工资 ¥%d 起"), ShanhaiCompany::DriverSkillSummary(D), *RegionLabel(D.Region), Def.WageBase);
					R.Right = D.Trips > 0 ? FString::Printf(TEXT("出车 %d 趟 · 净利 ¥%s"), D.Trips, *Money(D.NetProfit)) : FString(TEXT("尚未出车"));
					R.Tag = ShanhaiCompany::DriverStatusName(C, D);
					R.bGood = !D.OrderId.IsEmpty();
					R.bWarn = D.TractorUid.IsEmpty() && D.OrderId.IsEmpty();
				}
				else
				{
					R.Title = FString::Printf(TEXT("%s  ·  待业"), *Def.Name);
					R.Sub = FString::Printf(TEXT("%s  ·  初始 %s"), ShanhaiCompany::DriverSkillSummary(D), *Def.Desc);
					R.Right = FString::Printf(TEXT("招聘 ¥%s"), *Money(Def.HireCost));
					R.Tag = TEXT("未雇");
				}
				Rows.Add(R);
			}
		}
		else if (Tab == CompanyTabFinance)
		{
			for (const ShanhaiCareer::FShanhaiGarageDef& G : ShanhaiCareer::GarageCatalog())
			{
				const int32 Lv = ShanhaiCareer::GarageLevel(C, G.CityId);
				FCompanyRow R; R.Key = G.CityId;
				R.Title = G.Name;
				if (Lv == 0) { R.Sub = TEXT("未开业 · 购入后提供 1 个车头位 + 1 个司机位"); R.Right = FString::Printf(TEXT("购入 ¥%s"), *Money(G.BuyPrice)); R.Tag = TEXT("待开业"); }
				else if (Lv < 3) { R.Sub = FString::Printf(TEXT("Lv.%d · 提供 %d 个车头位 + %d 个司机位  ·  %s"), Lv, Lv, Lv, *G.Desc); R.Right = FString::Printf(TEXT("升级 ¥%s"), *Money(G.UpgradeCost[Lv - 1])); R.Tag = FString::Printf(TEXT("Lv.%d"), Lv); R.bGood = true; }
				else { R.Sub = FString::Printf(TEXT("Lv.3 满级 · 提供 3 个车头位 + 3 个司机位  ·  %s"), *G.Desc); R.Right = TEXT("已满级"); R.Tag = TEXT("Lv.3"); R.bGood = true; }
				Rows.Add(R);
			}
		}
		else if (Tab == CompanyTabLedger)
		{
			for (int32 i = C.Ledger.Num() - 1; i >= 0; --i)
			{
				const FLedgerEntry& E = C.Ledger[i];
				FCompanyRow R; R.Key = FString::FromInt(E.Seq);
				R.Title = E.Title;
				R.Sub = FString::Printf(TEXT("%s  ·  余额 ¥%s"), *LedgerTimeLabel(E.GameMin), *Money(E.BalanceAfter));
				R.Right = FString::Printf(TEXT("%s¥%s"), E.Amount >= 0 ? TEXT("+") : TEXT("-"), *Money(FMath::Abs(E.Amount)));
				R.Tag = E.Category;
				R.bGood = E.Amount >= 0;
				Rows.Add(R);
			}
		}
		return Rows;
	}

	// ---- action builder: fixed index layout per tab (only bEnabled/Label/Target/Arg change) ----
	inline TArray<FCompanyAction> BuildCompanyActions(const FShanhaiCareer& C, int32 Tab, int32 City, int32 Row)
	{
		TArray<FCompanyAction> A;
		City = FMath::Clamp(City, 0, 2);
		static const TCHAR* CityIds[3] = { TEXT("chongqing"), TEXT("xian"), TEXT("chengdu") };
		const FString BuyCity = CityIds[City];

		if (Tab == CompanyTabOverview)
		{
			{ FCompanyAction X; X.Kind = 20; X.Label = TEXT("公司改名"); X.Sub = TEXT("名称 / 品牌色"); X.bEnabled = true; A.Add(X); }
			{ FCompanyAction X; X.Kind = 24; X.Label = TEXT("保存进度"); X.Sub = TEXT("写入当前存档槽"); X.bEnabled = true; A.Add(X); }
			{ FCompanyAction X; X.Kind = 22; X.Label = TEXT("货运市场"); X.Sub = TEXT("接单 / 每日 / 特色 / 自有挂车"); X.bEnabled = true; A.Add(X); }
			{ FCompanyAction X; X.Kind = 23; X.Label = TEXT("探索与成就"); X.Sub = TEXT("20 地标 / 35 成就"); X.bEnabled = true; A.Add(X); }
			const TArray<const FCompanyOrder*> OO = OverviewCompanyOrders(C);
			for (int32 k = 0; k < 3; ++k)
			{
				FCompanyAction X; X.Kind = 26;
				if (OO.IsValidIndex(k))
				{
					const FCompanyOrder* O = OO[k];
					X.Target = O->Id; X.Label = TEXT("接单"); X.Sub = O->Title; X.Cost = O->Freight; X.bEnabled = true;
				}
				else { X.Label = TEXT("接单"); X.Sub = TEXT("暂无"); X.bEnabled = false; }
				A.Add(X);
			}
			return A;
		}

		if (Tab == CompanyTabTractors)
		{
			const FTractorUnit* U = C.TractorUnits.IsValidIndex(Row) ? &C.TractorUnits[Row] : nullptr;
			const FString Uid = U ? U->Uid : FString();
			{
				FCompanyAction X; X.Kind = 3; X.Target = Uid; X.Label = (U && U->bPlayer) ? TEXT("当前座驾") : TEXT("设为主车");
				X.Sub = TEXT("切换玩家驾驶车头"); X.bEnabled = U && !U->bPlayer && U->DriverId.IsEmpty(); A.Add(X);
			}
			{
				const FString Next = U ? NextOwnedCity(C, U->CityId) : FString();
				FCompanyAction X; X.Kind = 4; X.Target = Uid; X.Arg = Next; X.Label = Next.IsEmpty() ? FString(TEXT("调拨车头")) : FString::Printf(TEXT("调拨至 %s"), *CityLabel(Next));
				X.Sub = TEXT("归属城车库有空位时可用"); X.bEnabled = U && !Next.IsEmpty() && U->DriverId.IsEmpty(); A.Add(X);
			}
			{
				FCompanyAction X; X.Kind = 2; X.Target = Uid; X.Label = TEXT("卖出车头"); X.Sub = U ? FString::Printf(TEXT("二手回款 ¥%s"), *Money(ShanhaiCompany::TractorResaleValue(*U))) : FString();
				X.Cost = U ? ShanhaiCompany::TractorResaleValue(*U) : 0; X.bEnabled = U != nullptr; A.Add(X);
			}
			for (const ShanhaiCareer::FShanhaiTruckDef& T : ShanhaiCareer::TruckCatalog())
			{
				const int32 Lv = ShanhaiCareer::GarageLevel(C, BuyCity);
				const bool bRoom = Lv > 0 && ShanhaiCompany::TractorCountInCity(C, BuyCity) < Lv;
				FCompanyAction X; X.Kind = 1; X.Target = T.Id; X.Arg = BuyCity;
				X.Label = FString::Printf(TEXT("购入 ¥%s"), *Money(T.Price));
				X.Sub = FString::Printf(TEXT("%s · 需 Lv.%d · 载重 %.0ft · 极速 ×%.2f"), *T.Name, T.MinLevel, T.LoadT, T.SpeedFactor);
				X.Cost = T.Price; X.bEnabled = bRoom && C.Level >= T.MinLevel && C.Money >= T.Price;
				A.Add(X);
			}
			for (int32 k = 0; k < 3; ++k)
			{
				const int32 Src = k == 0 ? C.UpPower : (k == 1 ? C.UpTank : C.UpComfort);
				const int32 Cost = ShanhaiCompany::TechUpgradeCost(k, Src);
				FCompanyAction X; X.Kind = 17; X.Target = FString::FromInt(k);
				X.Label = Src >= ShanhaiCompany::TechMaxLevel ? FString::Printf(TEXT("%s Lv.3 已满级"), ShanhaiCompany::TechUpgradeName(k)) : FString::Printf(TEXT("%s Lv.%d→%d"), ShanhaiCompany::TechUpgradeName(k), Src, Src + 1);
				X.Sub = FString::Printf(TEXT("¥%s · %s"), *Money(Cost), *ShanhaiCompany::TechUpgradeEffect(k, FMath::Min(Src + 1, ShanhaiCompany::TechMaxLevel)));
				X.Cost = Cost; X.bEnabled = Src < ShanhaiCompany::TechMaxLevel && C.Money >= Cost;
				A.Add(X);
			}
			return A;
		}

		if (Tab == CompanyTabTrailers)
		{
			const FTrailerUnit* U = C.TrailerUnits.IsValidIndex(Row) ? &C.TrailerUnits[Row] : nullptr;
			const FString Uid = U ? U->Uid : FString();
			{
				const bool bCur = U && C.CurrentTrailer == U->Uid;
				FCompanyAction X; X.Kind = 7; X.Target = Uid; X.Label = bCur ? FString(TEXT("当前挂车")) : FString(TEXT("挂上此车"));
				X.Sub = TEXT("决定可拉的专线货类"); X.bEnabled = U && !bCur && U->DriverId.IsEmpty(); A.Add(X);
			}
			{ FCompanyAction X; X.Kind = 7; X.Target = FString(); X.Label = TEXT("卸下挂车"); X.Sub = TEXT("仅可接通用货源"); X.bEnabled = !C.CurrentTrailer.IsEmpty(); A.Add(X); }
			{
				const FString Next = U ? NextOwnedCity(C, U->CityId) : FString();
				FCompanyAction X; X.Kind = 8; X.Target = Uid; X.Arg = Next; X.Label = Next.IsEmpty() ? FString(TEXT("调拨挂车")) : FString::Printf(TEXT("调拨至 %s"), *CityLabel(Next));
				X.Sub = TEXT("已配给司机的挂车会先解绑"); X.bEnabled = U && !Next.IsEmpty(); A.Add(X);
			}
			{
				FCompanyAction X; X.Kind = 6; X.Target = Uid; X.Label = TEXT("卖出挂车"); X.Sub = U ? FString::Printf(TEXT("二手回款 ¥%s"), *Money(ShanhaiCompany::TrailerResaleValue(*U))) : FString();
				X.Cost = U ? ShanhaiCompany::TrailerResaleValue(*U) : 0; X.bEnabled = U != nullptr; A.Add(X);
			}
			for (const FShanhaiTrailerDef& T : ShanhaiCompany::TrailerCatalog())
			{
				const int32 Lv = ShanhaiCareer::GarageLevel(C, BuyCity);
				FCompanyAction X; X.Kind = 5; X.Target = T.TypeId; X.Arg = BuyCity;
				X.Label = FString::Printf(TEXT("购入 ¥%s"), *Money(T.Price));
				X.Sub = FString::Printf(TEXT("%s · 载重 +%.1ft · %s"), *T.Name, T.LoadBonusT, *T.Desc);
				X.Cost = T.Price; X.bEnabled = Lv > 0 && C.Money >= T.Price;
				A.Add(X);
			}
			return A;
		}

		if (Tab == CompanyTabDrivers)
		{
			const TArray<ShanhaiCareer::FShanhaiDriverDef>& Cat = ShanhaiCareer::DriverCatalog();
			if (!Cat.IsValidIndex(Row)) return A;
			const ShanhaiCareer::FShanhaiDriverDef& Def = Cat[Row];
			const FDriverState* DS = ShanhaiCompany::FindDriverState(C, Def.Id);
			FDriverState Fallback; Fallback.Id = Def.Id; Fallback.Region = Def.HomeRegion;
			const FDriverState& D = DS ? *DS : Fallback;
			const bool bHired = D.bHired;
			const bool bIdle = bHired && D.OrderId.IsEmpty();
			const int32 Slots = ShanhaiCompany::DriverSlots(C);
			{
				FCompanyAction X; X.Kind = 9; X.Target = Def.Id; X.Arg = D.Region;
				X.Label = FString::Printf(TEXT("雇佣 · ¥%s"), *Money(Def.HireCost)); X.Sub = FString::Printf(TEXT("司机位 %d/%d"), ShanhaiCompany::HiredDriverCount(C), Slots);
				X.Cost = Def.HireCost; X.bEnabled = !bHired && ShanhaiCompany::HiredDriverCount(C) < Slots && C.Money >= Def.HireCost; A.Add(X);
			}
			{ FCompanyAction X; X.Kind = 10; X.Target = Def.Id; X.Label = TEXT("解雇"); X.Sub = TEXT("解绑车头/挂车 · 在途订单释放"); X.bEnabled = bHired; A.Add(X); }
			{ FCompanyAction X; X.Kind = 16; X.Target = Def.Id; X.Label = TEXT("立即派车"); X.Sub = TEXT("按区域/货类/挂车匹配公司运单"); X.bEnabled = bIdle; A.Add(X); }
			{
				const FString NextR = NextRegion(D.Region);
				FCompanyAction X; X.Kind = 11; X.Target = Def.Id; X.Arg = NextR; X.Label = FString::Printf(TEXT("区域 → %s"), *RegionLabel(NextR));
				X.Sub = FString::Printf(TEXT("当前 %s · 在途改派到达后生效"), *RegionLabel(D.Region)); X.bEnabled = bHired; A.Add(X);
			}
			{
				// next idle tractor matching the driver's region (idle = not player, unbound or bound to this driver)
				FString NextUid;
				TArray<const FTractorUnit*> Cands;
				for (const FTractorUnit& T : C.TractorUnits)
				{
					if (T.bPlayer) continue;
					if (!T.DriverId.IsEmpty() && T.DriverId != D.Id) continue;
					if (D.Region != TEXT("corridor") && T.CityId != D.Region) continue;
					Cands.Add(&T);
				}
				int32 Cur = Cands.IndexOfByPredicate([&D](const FTractorUnit* T) { return T->Uid == D.TractorUid; });
				if (Cands.Num() > 0 && bIdle) NextUid = Cands[(Cur + 1 + Cands.Num()) % Cands.Num()]->Uid;
				FCompanyAction X; X.Kind = 12; X.Target = Def.Id; X.Arg = NextUid;
				X.Label = NextUid.IsEmpty() ? FString(TEXT("绑定车头")) : FString(TEXT("更换车头"));
				X.Sub = D.TractorUid.IsEmpty() ? FString(TEXT("尚未绑定车头")) : FString::Printf(TEXT("当前 %s"), *D.TractorUid);
				X.bEnabled = bIdle && !NextUid.IsEmpty(); A.Add(X);
			}
			{
				// cycle free trailers (or the driver's own) + "" to unbind
				FString NextUid;
				TArray<const FTrailerUnit*> Cands;
				for (const FTrailerUnit& T : C.TrailerUnits)
				{
					if (!T.DriverId.IsEmpty() && T.DriverId != D.Id) continue;
					if (T.Uid == C.CurrentTrailer) continue;
					Cands.Add(&T);
				}
				int32 Cur = Cands.IndexOfByPredicate([&D](const FTrailerUnit* T) { return T->Uid == D.TrailerUid; });
				if (bIdle)
				{
					if (Cands.Num() > 0) NextUid = (Cur + 1 < Cands.Num()) ? Cands[Cur + 1]->Uid : FString();
				}
				FCompanyAction X; X.Kind = 13; X.Target = Def.Id; X.Arg = NextUid;
				X.Label = NextUid.IsEmpty() ? FString(TEXT("卸下挂车")) : FString(TEXT("更换/绑定挂车"));
				X.Sub = D.TrailerUid.IsEmpty() ? FString(TEXT("未配挂车 · 仅通用货源")) : FString::Printf(TEXT("当前 %s"), *D.TrailerUid);
				X.bEnabled = bIdle; A.Add(X);
			}
			{
				const int32 NextPref = D.CargoPref >= 17 ? -1 : D.CargoPref + 1;
				FCompanyAction X; X.Kind = 14; X.Target = Def.Id; X.Arg = FString::FromInt(NextPref);
				X.Label = FString::Printf(TEXT("货类 → %s"), NextPref < 0 ? TEXT("不限") : *CargoClassName(NextPref));
				X.Sub = FString::Printf(TEXT("当前偏好 %s"), *CargoPrefLabel(D.CargoPref)); X.bEnabled = bHired; A.Add(X);
			}
			{ FCompanyAction X; X.Kind = 15; X.Target = Def.Id; X.Label = D.bAcceptOrders ? FString(TEXT("自动接单 · 开")) : FString(TEXT("自动接单 · 关")); X.Sub = TEXT("点击切换"); X.bEnabled = bHired; A.Add(X); }
			return A;
		}

		if (Tab == CompanyTabFinance)
		{
			const TArray<ShanhaiCareer::FShanhaiGarageDef>& Garages = ShanhaiCareer::GarageCatalog();
			for (int32 g = 0; g < 3; ++g)
			{
				FCompanyAction X; X.Kind = 0;
				if (!Garages.IsValidIndex(g)) { X.Label = TEXT("—"); X.bEnabled = false; A.Add(X); continue; }
				const ShanhaiCareer::FShanhaiGarageDef& G = Garages[g];
				const int32 Lv = ShanhaiCareer::GarageLevel(C, G.CityId);
				X.Target = G.CityId;
				if (Lv == 0) { X.Label = FString::Printf(TEXT("购入 ¥%s"), *Money(G.BuyPrice)); X.Sub = FString::Printf(TEXT("%s · 1 车头位 + 1 司机位"), *G.Name); X.Cost = G.BuyPrice; X.bEnabled = C.Money >= G.BuyPrice; }
				else if (Lv < 3) { X.Label = FString::Printf(TEXT("升级 ¥%s"), *Money(G.UpgradeCost[Lv - 1])); X.Sub = FString::Printf(TEXT("%s · Lv.%d→%d · +1 车头位 +1 司机位"), *G.Name, Lv, Lv + 1); X.Cost = G.UpgradeCost[Lv - 1]; X.bEnabled = C.Money >= X.Cost; }
				else { X.Label = TEXT("已满级"); X.Sub = FString::Printf(TEXT("%s · Lv.3"), *G.Name); X.bEnabled = false; }
				A.Add(X);
			}
			{ FCompanyAction X; X.Kind = 18; X.Target = TEXT("5000"); X.Label = TEXT("借款 ¥5,000"); X.Sub = FString::Printf(TEXT("可用额度 ¥%s"), *Money(ShanhaiCareer::AvailableCredit(C))); X.Cost = 5000; X.bEnabled = ShanhaiCareer::AvailableCredit(C) >= 5000; A.Add(X); }
			{ FCompanyAction X; X.Kind = 19; X.Target = TEXT("5000"); X.Label = TEXT("还款 ¥5,000"); X.Sub = FString::Printf(TEXT("待还 ¥%s"), *Money(C.LoanBalance)); X.Cost = 5000; X.bEnabled = C.LoanBalance > 0 && C.Money >= 5000; A.Add(X); }
			{ FCompanyAction X; X.Kind = 19; X.Target = TEXT("all"); X.Label = TEXT("还清贷款"); X.Sub = C.LoanBalance > 0 ? FString::Printf(TEXT("一次还清 ¥%s"), *Money(C.LoanBalance)) : FString(TEXT("当前无贷款")); X.Cost = C.LoanBalance; X.bEnabled = C.LoanBalance > 0 && C.Money > 0; A.Add(X); }
			return A;
		}

		return A;
	}

	inline int32 CompanyDefaultAction(const FShanhaiCareer& C, int32 Tab, int32 Row)
	{
		if (Tab == CompanyTabTractors || Tab == CompanyTabTrailers) return Row >= 0 ? 0 : -1;
		if (Tab == CompanyTabDrivers)
		{
			const TArray<ShanhaiCareer::FShanhaiDriverDef>& Cat = ShanhaiCareer::DriverCatalog();
			if (!Cat.IsValidIndex(Row)) return -1;
			const FDriverState* DS = ShanhaiCompany::FindDriverState(C, Cat[Row].Id);
			return (DS && DS->bHired) ? 2 : 0;
		}
		if (Tab == CompanyTabFinance) return FMath::Clamp(Row, 0, 2);
		return -1;
	}

	inline FCompanyHit HitCompany(const FVector2D& D, int32 Tab, int32 City, int32 Row, int32 Scroll, int32 Modal)
	{
		FCompanyHit H;
		auto In = [&D](const FBox2D& B) { return D.X >= B.Min.X && D.X <= B.Max.X && D.Y >= B.Min.Y && D.Y <= B.Max.Y; };
		Tab = FMath::Clamp(Tab, 0, CompanyTabCount - 1);
		City = FMath::Clamp(City, 0, 2);
		if (Modal != 0)
		{
			if (In(CoModalOkRect())) { H.Kind = 5; return H; }
			if (In(CoModalCancelRect())) { H.Kind = 6; return H; }
			return H;
		}
		if (In(CoBackRect())) { H.Kind = 4; return H; }
		for (int32 t = 0; t < CompanyTabCount; ++t) { if (In(CoTabRect(t))) { H.Kind = 1; H.Row = t; return H; } }
		if (Tab == CompanyTabTractors || Tab == CompanyTabTrailers)
		{
			for (int32 c = 0; c < 3; ++c) { if (In(CoCityRect(c))) { H.Kind = 7; H.Row = c; return H; } }
		}
		const int32 Vis = CompanyRowsVisibleFor(Tab);
		if (Vis > 0)
		{
			if (In(CoScrollUpRect(Tab))) { H.Kind = 8; return H; }
			if (In(CoScrollDownRect(Tab))) { H.Kind = 9; return H; }
		}
		for (int32 r = 0; r < Vis; ++r)
		{
			if (In(CoRowRect(Tab, r))) { H.Kind = 2; H.Row = FMath::Max(0, Scroll) + r; return H; }
		}
		if (Tab == CompanyTabOverview)
		{
			for (int32 i = 0; i < 4; ++i) { if (In(CoQuickActionRect(i))) { H.Kind = 3; H.Index = i; return H; } }
			for (int32 k = 0; k < 3; ++k) { if (In(CoOrderAcceptRect(k))) { H.Kind = 3; H.Index = 4 + k; return H; } }
			if (In(CoLedgerMoreRect())) { H.Kind = 1; H.Row = CompanyTabLedger; return H; }
		}
		else if (Tab == CompanyTabTractors)
		{
			for (int32 i = 0; i < 10; ++i) { if (In(CoTractorActionRect(i))) { H.Kind = 3; H.Index = i; return H; } }
			for (int32 k = 0; k < 4; ++k) { if (In(CoTractorBuyRowRect(k))) { H.Kind = 3; H.Index = 3 + k; return H; } }
		}
		else if (Tab == CompanyTabTrailers)
		{
			for (int32 i = 0; i < 7; ++i) { if (In(CoTrailerActionRect(i))) { H.Kind = 3; H.Index = i; return H; } }
			for (int32 k = 0; k < 3; ++k) { if (In(CoTrailerBuyRowRect(k))) { H.Kind = 3; H.Index = 4 + k; return H; } }
		}
		else if (Tab == CompanyTabDrivers)
		{
			for (int32 i = 0; i < 8; ++i) { if (In(CoDriverActionRect(i))) { H.Kind = 3; H.Index = i; return H; } }
		}
		else if (Tab == CompanyTabFinance)
		{
			for (int32 r = 0; r < 3; ++r) { if (In(CoFinanceGarageBtnRect(r))) { H.Kind = 3; H.Index = r; return H; } }
			for (int32 k = 0; k < 3; ++k) { if (In(CoLoanBtnRect(k))) { H.Kind = 3; H.Index = 3 + k; return H; } }
		}
		return H;
	}

	// =====================================================================================
	//  M5 SAVE SLOTS — hit-testing
	// =====================================================================================
	inline FSlotsHit HitSlots(const FVector2D& D, int32 Sel, int32 Modal, int32 BackupSel)
	{
		FSlotsHit H;
		(void)Sel; (void)BackupSel;
		auto In = [&D](const FBox2D& B) { return D.X >= B.Min.X && D.X <= B.Max.X && D.Y >= B.Min.Y && D.Y <= B.Max.Y; };
		if (Modal != 0)
		{
			if (Modal == 6)
			{
				if (In(SlotModalOkRect())) { H.Kind = 12; return H; }
				if (In(SlotModalCancelRect())) { H.Kind = 13; return H; }
				return H;
			}
			if (Modal == 1 || Modal == 2)
			{
				for (int32 b = 0; b < 3; ++b) { if (In(SlotBrandRect(b))) { H.Kind = 14; H.Backup = b; return H; } }
			}
			if (Modal == 4)
			{
				for (int32 i = 0; i < 3; ++i) { if (In(SlotBackupRect(i))) { H.Kind = 11; H.Backup = i; return H; } }
			}
			if (In(SlotModalOkRect())) { H.Kind = 8; return H; }
			if (In(SlotModalCancelRect())) { H.Kind = 9; return H; }
			return H;
		}
		for (int32 i = 0; i < SlotCount; ++i)
		{
			if (In(SlotPrimaryRect(i))) { H.Kind = 2; H.Slot = i; return H; }
			if (In(SlotRestoreRect(i))) { H.Kind = 6; H.Slot = i; return H; }
			if (In(SlotRenameRect(i))) { H.Kind = 4; H.Slot = i; return H; }
			if (In(SlotDeleteRect(i))) { H.Kind = 5; H.Slot = i; return H; }
			if (In(SlotCardRect(i))) { H.Kind = 1; H.Slot = i; return H; }
		}
		return H;
	}

	inline int32 AchievementRowCount()
	{
		return (OrderedAchievementIds().Num() + 1) / 2;
	}
	inline int32 AchievementsMaxScroll()
	{
		return FMath::Max(0, AchievementRowCount() - AchVisibleRows);
	}
	inline int32 CompanyMaxScroll(const FShanhaiCareer& C, int32 Tab, int32 City)
	{
		return FMath::Max(0, BuildCompanyRows(C, Tab, City).Num() - CompanyRowsVisibleFor(Tab));
	}
}
