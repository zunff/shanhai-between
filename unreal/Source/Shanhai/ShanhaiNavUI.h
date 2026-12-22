// Copyright (c) 2026 Shanhai Between. All Rights Reserved.
// M5 navigation UI (company-ui): HUD guidance strip + full-screen road map.
// Geometry + hit-testing shared by SShanhaiOverlay::OnPaint (ShanhaiUI.cpp / ShanhaiNavUI.inl) and
// AShanhaiGameMode::ReadInput (ShanhaiGameMode.cpp / ShanhaiWorldGen.cpp). See docs/M5_UI_SPEC.md §6.
#pragma once

#include "CoreMinimal.h"
#include "ShanhaiNav.h"

namespace ShanhaiGameplayUi
{
	// ---------------- HUD guidance strip (top centre; below the multi-stop strip when both are visible) ----------------
	inline float NavHudY(bool bMultiStop) { return bMultiStop ? 146.f : 22.f; }
	inline FBox2D NavHudRect(bool bMultiStop) { return FBox2D(FVector2D(508.f, NavHudY(bMultiStop)), FVector2D(1200.f, NavHudY(bMultiStop) + 92.f)); }

	// ---------------- full-screen road map (1440x900 design space) ----------------
	inline FBox2D NavMapPanelRect() { return FBox2D(FVector2D(64.f, 104.f), FVector2D(1012.f, 852.f)); }
	inline FBox2D NavSidePanelRect() { return FBox2D(FVector2D(1028.f, 104.f), FVector2D(1376.f, 852.f)); }
	inline FBox2D NavMapViewRect() { return FBox2D(FVector2D(84.f, 180.f), FVector2D(992.f, 800.f)); }
	inline constexpr int32 NavMapRowsVisible = 8;

	// Filter pills: Row 0 = 全部 (-1), 1 = 重庆 (0), 2 = 西安 (1), 3 = 成都 (2), 4 = 走廊 (3).
	inline FBox2D NavFilterRect(int32 Row) { return FBox2D(FVector2D(1044.f + Row * 64.f, 148.f), FVector2D(1044.f + Row * 64.f + 60.f, 178.f)); }
	// Destination rows (filtered list, index = NavMapScroll + r).
	inline FBox2D NavRowRect(int32 R) { return FBox2D(FVector2D(1044.f, 192.f + R * 54.f), FVector2D(1360.f, 192.f + R * 54.f + 48.f)); }
	inline FBox2D NavScrollUpRect() { return FBox2D(FVector2D(1044.f, 626.f), FVector2D(1198.f, 656.f)); }
	inline FBox2D NavScrollDownRect() { return FBox2D(FVector2D(1206.f, 626.f), FVector2D(1360.f, 656.f)); }
	// 0 设为导航 / 1 追加途经 / 2 清除导航 / 3 关闭地图
	inline FBox2D NavBtnRect(int32 Index)
	{
		const int32 C = Index % 2, R = Index / 2;
		return FBox2D(FVector2D(1044.f + C * 162.f, 756.f + R * 48.f), FVector2D(1044.f + C * 162.f + 154.f, 756.f + R * 48.f + 40.f));
	}

	struct FNavHit
	{
		int32 Kind = 0;   // 0 none / 1 dest row (Index = 绝对行号 in filtered list) / 2 设为导航 / 3 追加途经 / 4 清除导航 / 5 关闭 / 6 city filter (Row 0..4) / 7 scroll up / 8 scroll down
		int32 Index = -1;
		int32 Row = -1;
	};

	inline FNavHit HitNavMap(const FVector2D& D, int32 DestSel, int32 Scroll, int32 CityFilter)
	{
		(void)DestSel; (void)CityFilter;
		FNavHit H;
		auto In = [&D](const FBox2D& B) { return D.X >= B.Min.X && D.X <= B.Max.X && D.Y >= B.Min.Y && D.Y <= B.Max.Y; };
		for (int32 f = 0; f < 5; ++f) { if (In(NavFilterRect(f))) { H.Kind = 6; H.Row = f; return H; } }
		if (In(NavScrollUpRect())) { H.Kind = 7; return H; }
		if (In(NavScrollDownRect())) { H.Kind = 8; return H; }
		for (int32 r = 0; r < NavMapRowsVisible; ++r) { if (In(NavRowRect(r))) { H.Kind = 1; H.Index = FMath::Max(0, Scroll) + r; return H; } }
		for (int32 b = 0; b < 4; ++b) { if (In(NavBtnRect(b))) { H.Kind = 2 + b; return H; } }
		return H;
	}
	inline FNavHit HitNavMap(const FVector2D& D, int32 Scroll) { return HitNavMap(D, 0, Scroll, -1); }

	// World (metres) -> map view (design px). Graph bounds are cached; north is up.
	inline FBox2D NavGraphBounds()
	{
		static FBox2D Cached;
		static bool bInit = false;
		if (!bInit)
		{
			bInit = true;
			const ShanhaiNav::FGraph& G = ShanhaiNav::GlobalGraph();
			bool bAny = false;
			double MinX = 0, MaxX = 0, MinY = 0, MaxY = 0;
			auto Add = [&](const FVector2D& P)
			{
				if (!bAny) { MinX = MaxX = P.X; MinY = MaxY = P.Y; bAny = true; return; }
				MinX = FMath::Min(MinX, (double)P.X); MaxX = FMath::Max(MaxX, (double)P.X);
				MinY = FMath::Min(MinY, (double)P.Y); MaxY = FMath::Max(MaxY, (double)P.Y);
			};
			for (const ShanhaiNav::FNode& N : G.Nodes) Add(N.Pos);
			for (const ShanhaiNav::FEdge& E : G.Edges) { for (const FVector2D& P : E.Pts) Add(P); }
			if (!bAny) { MinX = 0; MaxX = 1000; MinY = 0; MaxY = 1000; }
			if (MaxX - MinX < 100.0) { MinX -= 50.0; MaxX += 50.0; }
			if (MaxY - MinY < 100.0) { MinY -= 50.0; MaxY += 50.0; }
			Cached = FBox2D(FVector2D(MinX, MinY), FVector2D(MaxX, MaxY));
		}
		return Cached;
	}
	inline FVector2D NavWorldToMap(const FVector2D& P)
	{
		const FBox2D B = NavGraphBounds();
		const FBox2D V = NavMapViewRect();
		const double Bw = FMath::Max(1.0, B.Max.X - B.Min.X), Bh = FMath::Max(1.0, B.Max.Y - B.Min.Y);
		const double Vw = V.Max.X - V.Min.X, Vh = V.Max.Y - V.Min.Y;
		const double Sc = FMath::Min(Vw / Bw, Vh / Bh);
		const double Ox = V.Min.X + (Vw - Bw * Sc) * 0.5;
		const double Oy = V.Min.Y + (Vh - Bh * Sc) * 0.5;
		return FVector2D(Ox + (P.X - B.Min.X) * Sc, Oy + (B.Max.Y - P.Y) * Sc);
	}

	// Display helpers for the HUD / route card.
	inline FString NavDistText(float M)
	{
		const float V = FMath::Max(0.f, M);
		if (V >= 1000.f) return FString::Printf(TEXT("%.1f km"), V / 1000.f);
		return FString::Printf(TEXT("%.0f m"), V);
	}
	inline FString NavKmText(float M) { return FString::Printf(TEXT("%.1f km"), FMath::Max(0.f, M) / 1000.f); }
	inline FString NavTimeText(float Sec)
	{
		const int32 S = FMath::Max(0, FMath::RoundToInt(Sec));
		if (S >= 3600) return FString::Printf(TEXT("%d 小时 %d 分"), S / 3600, (S % 3600) / 60);
		return FString::Printf(TEXT("%d 分钟"), FMath::Max(1, (S + 59) / 60));
	}
	inline FString NavCityFilterId(int32 CityFilter)
	{
		switch (CityFilter)
		{
		case 0: return TEXT("chongqing");
		case 1: return TEXT("xian");
		case 2: return TEXT("chengdu");
		case 3: return TEXT("corridor");
		default: return FString();
		}
	}

	inline FString NavKindLabel(const FString& Kind)
	{
		if (Kind == TEXT("city")) return TEXT("城市");
		if (Kind == TEXT("landmark")) return TEXT("地标");
		if (Kind == TEXT("poi")) return TEXT("停靠点");
		return Kind;
	}
	inline FLinearColor NavKindColor(const FString& Kind)
	{
		if (Kind == TEXT("city")) return FLinearColor(1.f, 0.62f, 0.30f);
		if (Kind == TEXT("landmark")) return FLinearColor(0.95f, 0.78f, 0.42f);
		return FLinearColor(0.40f, 0.87f, 0.76f);
	}
}
