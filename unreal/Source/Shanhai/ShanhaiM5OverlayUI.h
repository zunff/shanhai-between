// Copyright (c) 2026 Shanhai Between. All Rights Reserved.
// M5 overlay UI (company-ui): facility interaction panel (E) + company onboarding guide (5 steps).
// Shared geometry / hit-testing for SShanhaiOverlay::OnPaint (ShanhaiUI.cpp / ShanhaiM5OverlayUI.inl) and
// AShanhaiGameMode::ReadInput (see docs/M5_UI_SPEC.md §6).
#pragma once

#include "CoreMinimal.h"

namespace ShanhaiGameplayUi
{
	// ---------------- facility panel (modal, centred 1440x900) ----------------
	inline FBox2D FacilityCardRect() { return FBox2D(FVector2D(420.f, 206.f), FVector2D(1020.f, 692.f)); }
	inline constexpr int32 FacilityRowsVisible = 5;
	inline FBox2D FacilityRowRect(int32 Row) { return FBox2D(FVector2D(456.f, 330.f + Row * 56.f), FVector2D(984.f, 330.f + Row * 56.f + 48.f)); }
	inline FBox2D FacilityCloseRect() { return FBox2D(FVector2D(886.f, 634.f), FVector2D(988.f, 668.f)); }

	struct FFacilityHit
	{
		int32 Kind = 0;    // 0 none / 1 row (Index 0..FacilityRowsVisible-1) / 2 close
		int32 Index = -1;
	};

	inline FFacilityHit HitFacility(const FVector2D& D, int32 RowCount)
	{
		FFacilityHit H;
		auto In = [&D](const FBox2D& B) { return D.X >= B.Min.X && D.X <= B.Max.X && D.Y >= B.Min.Y && D.Y <= B.Max.Y; };
		if (In(FacilityCloseRect())) { H.Kind = 2; return H; }
		for (int32 r = 0; r < FMath::Min(FacilityRowsVisible, FMath::Max(0, RowCount)); ++r)
		{
			if (In(FacilityRowRect(r))) { H.Kind = 1; H.Index = r; return H; }
		}
		return H;
	}

	// FacilityRows format: "Label|Sub|Enabled" (Enabled = "1" / "0"; Sub may be empty).
	// FacilityKind: 0 服务区 / 1 货运站·仓库·门店 / 2 车库·车行.
	inline FString FacilityKindLabel(int32 Kind)
	{
		if (Kind == 0) return TEXT("服 务 区");
		if (Kind == 1) return TEXT("货 运 站 点");
		return TEXT("车 库 与 车 行");
	}

	// ---------------- company onboarding guide (5 steps, small card left-middle) ----------------
	inline FBox2D GuideCardRect() { return FBox2D(FVector2D(28.f, 190.f), FVector2D(400.f, 354.f)); }
	inline constexpr int32 GuideStepCount = 5;
	inline const TCHAR* GuideStepTitle(int32 Step)
	{
		switch (Step)
		{
		case 0: return TEXT("取旧挂车");
		case 1: return TEXT("接首单");
		case 2: return TEXT("交付首单");
		case 3: return TEXT("服务区休整");
		case 4: return TEXT("雇首名司机并派车");
		default: return TEXT("公司起步");
		}
	}
	inline const TCHAR* GuideStepBody(int32 Step)
	{
		switch (Step)
		{
		case 0: return TEXT("打开「联运公司 › 挂车」，挂上新档自带的旧厢式挂车。");
		case 1: return TEXT("在「货运市场」接一趟运单，按站点顺序低速停靠，按 E 装货 / 卸货。");
		case 2: return TEXT("完成最后一站交付并结算，看到运费、星级与奖励。");
		case 3: return TEXT("驶入服务区，选择「休整 +1 小时」，让游戏时钟与在途司机继续推进。");
		case 4: return TEXT("在「联运公司 › 司机」雇佣司机、绑定车头并点「立即派车」，等首笔司机收入落账。");
		default: return TEXT("");
		}
	}
}
