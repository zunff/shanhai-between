// Copyright (c) 2026 Shanhai Between. All Rights Reserved.
// M5 navigation UI: HUD guidance strip + full-screen road map.
// Included by SShanhaiOverlay::OnPaint (ShanhaiUI.cpp) near the end (after the multi-stop HUD).
// Reads Owner->GetNavRoute()/GetNavGuidance()/GetNavDestinations() + Ui.Nav* (world-nav-core fills them).
// Hit-testing: ShanhaiNavUI.h :: HitNavMap.
{
	using namespace ShanhaiGameplayUi;
	auto NavFit = [&](const FString& Str, float MaxW, float Sz, const TSharedPtr<FStandaloneCompositeFont>& F) -> FString
	{
		if (MaxW <= 4.f || TextW(Str, FontOf(F, Sz)) <= MaxW) return Str;
		FString Cut = Str;
		while (Cut.Len() > 1 && TextW(Cut + TEXT("…"), FontOf(F, Sz)) > MaxW) Cut.LeftChopInline(1);
		return Cut + TEXT("…");
	};
	auto NavPoly = [&](int32 Layer, const TArray<FVector2f>& Pts, const FLinearColor& Col, float Thick)
	{
		if (Pts.Num() >= 2) FSlateDrawElement::MakeLines(OutDrawElements, Layer, PG(0, 0, 1440, 900), Pts, ESlateDrawEffect::None, Col, true, Thick);
	};
	auto NavTurnLabel = [](int32 Turn) -> FString
	{
		switch (Turn)
		{
		case 1: return TEXT("稍左");
		case 2: return TEXT("左转");
		case 3: return TEXT("急左");
		case 4: return TEXT("稍右");
		case 5: return TEXT("右转");
		case 6: return TEXT("急右");
		case 7: return TEXT("掉头");
		case 8: return TEXT("到达");
		default: return TEXT("直行");
		}
	};
	auto NavTurnGlyph = [](int32 Turn) -> FString
	{
		switch (Turn)
		{
		case 2: case 3: return TEXT("←");
		case 4: case 5: case 6: return TEXT("→");
		case 1: return TEXT("↖");
		case 7: return TEXT("←");
		case 8: return TEXT("◎");
		default: return TEXT("↑");
		}
	};

	// =====================================================================================
	//  A) HUD guidance strip (top centre; below multi-stop when both are showing)
	// =====================================================================================
	if (U.NavActive && U.State == EShanhaiState::Playing && !U.NavMapOpen && !U.bSeatMenu && !U.bShowSettings)
	{
		const float HX = 508.f, HY = NavHudY(U.bHudMultiStop), HW = 692.f, HH = 92.f;
		const bool bOff = U.NavOffRoute;
		const FLinearColor NavAccent = U.NavArrived ? Teal : (bOff ? Bad : Amber);
		Box(L0 + 30, HX, HY, HW, HH, 18.f, SR(8, 11, 17, 0.90f), WithA(NavAccent, bOff ? 0.85f : 0.55f), bOff ? 1.6f : 1.2f);
		Box(L0 + 31, HX, HY + 18, 3.5f, HH - 36, 1.75f, NavAccent);

		// turn badge
		Box(L0 + 31, HX + 16, HY + 14, 64, 64, 15.f, WithA(NavAccent, 0.16f), WithA(NavAccent, 0.72f), 1.4f);
		Text(L0 + 32, NavTurnLabel(U.NavGuideTurn), HX + 48, HY + 23, 13.5f, NavAccent, FontBold, 0.5f);
		Text(L0 + 32, NavTurnGlyph(U.NavGuideTurn), HX + 48, HY + 48, 15.f, WithA(Cream, 0.86f), FontBold, 0.5f);

		// instruction
		const FString GText = U.NavArrived ? (U.NavGuideText.IsEmpty() ? FString(TEXT("已到达目的地")) : U.NavGuideText) : (U.NavGuideText.IsEmpty() ? FString(TEXT("沿当前道路行驶")) : U.NavGuideText);
		Text(L0 + 32, NavFit(GText, 398.f, 15.f, FontBold), HX + 94, HY + 12, 15.f, Cream, FontBold);
		FString SubLine = U.NavGuideRoad.IsEmpty() ? FString() : FString::Printf(TEXT("进入  %s"), *U.NavGuideRoad);
		if (!SubLine.IsEmpty()) Text(L0 + 32, NavFit(SubLine, 398.f, 9.5f, FontRegular), HX + 94, HY + 36, 9.5f, WithA(Cream, 0.52f), FontRegular);

		if (bOff)
		{
			Box(L0 + 32, HX + 94, HY + 55, 286, 24, 12.f, WithA(Bad, 0.16f), WithA(Bad, 0.66f), 1.f);
			Text(L0 + 33, U.NavReroutes > 0 ? FString::Printf(TEXT("已偏离路线 · 自动重算（%d 次）"), U.NavReroutes) : FString(TEXT("已偏离路线 · 正在重算…")), HX + 237, HY + 60, 9.5f, Bad, FontBold, 0.5f);
		}
		else if (U.NavArrived)
		{
			Box(L0 + 32, HX + 94, HY + 55, 200, 24, 12.f, WithA(Teal, 0.14f), WithA(Teal, 0.55f), 1.f);
			Text(L0 + 33, TEXT("已到达 · 可结束导航或前往下一目的地"), HX + 194, HY + 60, 9.f, Teal, FontBold, 0.5f);
		}
		else
		{
			// next maneuver distance + mini progress bar
			Text(L0 + 32, FString::Printf(TEXT("下一动作  %s"), *NavDistText(U.NavNextDistM)), HX + 94, HY + 58, 11.f, NavAccent, FontNumeric);
			const float Rem = FMath::Max(0.f, U.NavRemainingM);
			const float NextD = FMath::Clamp(U.NavNextDistM, 0.f, FMath::Max(1.f, Rem));
			Box(L0 + 32, HX + 246, HY + 64, 130, 5, 2.5f, SR(255, 255, 255, 0.10f));
			if (Rem > 0.f) Box(L0 + 33, HX + 246 + 130.f * (1.f - NextD / Rem), HY + 64, 130.f * (NextD / Rem), 5, 2.5f, WithA(NavAccent, 0.85f));
		}

		// right: remaining / dest / map key
		Text(L0 + 32, FString::Printf(TEXT("剩余 %s  ·  约 %s"), *NavKmText(U.NavRemainingM), *NavTimeText(U.NavRemainingTimeSec)), HX + HW - 18, HY + 12, 10.5f, WithA(Cream, 0.82f), FontNumeric, 1.f);
		Text(L0 + 32, NavFit(U.NavDestName.IsEmpty() ? FString(TEXT("目的地 —")) : FString::Printf(TEXT("前往  %s"), *U.NavDestName), 186.f, 9.5f, FontRegular), HX + HW - 18, HY + 32, 9.5f, WithA(Teal, 0.86f), FontRegular, 1.f);
		if (U.NavReroutes > 0) Text(L0 + 32, FString::Printf(TEXT("已重算 %d 次"), U.NavReroutes), HX + HW - 18, HY + 50, 8.f, WithA(Cream, 0.34f), FontRegular, 1.f);
		{
			const float KW = Key(L0 + 32, TEXT("V"), HX + HW - 82, HY + 64, 8.f);
			Text(L0 + 33, TEXT("地图"), HX + HW - 82 + KW + 6, HY + 67, 8.5f, WithA(Cream, 0.48f), FontRegular);
		}
	}

	// =====================================================================================
	//  B) Full-screen road map (M / map button toggles Ui.NavMapOpen)
	// =====================================================================================
	if (U.NavMapOpen)
	{
		const ShanhaiNav::FRoute& NavR = Owner->GetNavRoute();
		const TArray<ShanhaiNav::FDestination>& AllDests = Owner->GetNavDestinations();
		const TArray<ShanhaiNav::FDestination> Dests = ShanhaiNav::FilteredDestinations(AllDests, U.NavMapCityFilter);
		const int32 N = Dests.Num();
		const int32 Sel = FMath::Clamp(U.NavDestSel, 0, FMath::Max(0, N - 1));
		const int32 Scroll = FMath::Clamp(U.NavMapScroll, 0, FMath::Max(0, N - NavMapRowsVisible));

		// backdrop
		Box(L0 + 40, 0, 0, 1440, 900, 0.f, SR(3, 6, 10, 0.93f));
		Box(L0 + 41, 0, 0, 1440, 4, 0.f, WithA(Teal, 0.82f));

		// ---- map panel ----
		Box(L0 + 41, 64, 104, 948, 748, 20.f, SR(8, 16, 26, 0.97f), SR(128, 181, 189, 0.30f), 1.2f);
		Box(L0 + 42, 64, 104, 948, 3, 1.5f, WithA(Teal, 0.82f));
		Text(L0 + 42, TEXT("N A V I G A T I O N   ·   R O A D   M A P"), 84, 114, 8.5f, WithA(Teal, 0.92f), FontBold);
		Text(L0 + 42, TEXT("路网地图"), 84, 128, 23.f, Cream, FontDisplay);
		Text(L0 + 42, TEXT("中国公路网 · 三城主干 + 重庆 4 条支路环线 + 2 条城际走廊"), 228, 140, 9.5f, WithA(Cream, 0.46f), FontRegular);
		{
			const int32 Ef = ShanhaiNav::ExploredEdgesFound(), Et = ShanhaiNav::ExploredEdgesTotal();
			Text(L0 + 42, FString::Printf(TEXT("已探索  %d / %d 条边  ·  %.1f / %.1f km"), Ef, Et, ShanhaiNav::ExploredKmFound(), ShanhaiNav::ExploredKmTotal()), 992, 118, 9.5f, WithA(Teal, 0.86f), FontNumeric, 1.f);
			Text(L0 + 42, TEXT("N ↑"), 992, 138, 10.f, WithA(Cream, 0.48f), FontBold, 1.f);
		}

		// graph edges
		{
			const ShanhaiNav::FGraph& G = ShanhaiNav::GlobalGraph();
			// base roads
			for (int32 e = 0; e < G.Edges.Num(); ++e)
			{
				const ShanhaiNav::FEdge& E = G.Edges[e];
				if (E.Pts.Num() < 2) continue;
				TArray<FVector2f> Pts; Pts.Reserve(E.Pts.Num());
				for (const FVector2D& P : E.Pts) { const FVector2D M = NavWorldToMap(P); Pts.Add(FVector2f(M.X, M.Y)); }
				const FLinearColor Col = E.bCorridor ? SR(255, 190, 110, 0.34f) : (E.bBranch ? SR(94, 222, 194, 0.40f) : SR(120, 152, 172, 0.34f));
				NavPoly(L0 + 43, Pts, Col, E.bCorridor ? 1.5f : 1.2f);
			}
			// explored overlay
			for (int32 e = 0; e < G.Edges.Num(); ++e)
			{
				if (!ShanhaiNav::IsEdgeExplored(e)) continue;
				const ShanhaiNav::FEdge& E = G.Edges[e];
				if (E.Pts.Num() < 2) continue;
				TArray<FVector2f> Pts; Pts.Reserve(E.Pts.Num());
				for (const FVector2D& P : E.Pts) { const FVector2D M = NavWorldToMap(P); Pts.Add(FVector2f(M.X, M.Y)); }
				const FLinearColor Col = E.bCorridor ? SR(242, 198, 109, 0.86f) : (E.bBranch ? SR(94, 222, 194, 0.92f) : SR(150, 204, 224, 0.78f));
				NavPoly(L0 + 44, Pts, Col, E.bBranch ? 2.2f : 2.0f);
			}
			// active route (glow + core)
			if (NavR.bValid && NavR.Pts.Num() >= 2)
			{
				TArray<FVector2f> Pts; Pts.Reserve(NavR.Pts.Num());
				for (const FVector2D& P : NavR.Pts) { const FVector2D M = NavWorldToMap(P); Pts.Add(FVector2f(M.X, M.Y)); }
				NavPoly(L0 + 45, Pts, WithA(U.NavOffRoute ? Bad : Amber, 0.22f), 11.f);
				NavPoly(L0 + 46, Pts, U.NavOffRoute ? Bad : Amber, 4.2f);
			}
		}

		// destination markers (filtered list; cities always labelled, others on select / target)
		for (int32 i = 0; i < N; ++i)
		{
			const ShanhaiNav::FDestination& D = Dests[i];
			const FVector2D M = NavWorldToMap(D.Pos);
			const bool bSel = (i == Sel);
			const bool bTarget = U.NavTargets.Contains(D.NodeId);
			const bool bCity = D.Kind == TEXT("city");
			const bool bLand = D.Kind == TEXT("landmark");
			const FLinearColor KC = NavKindColor(D.Kind);
			if (bCity)
			{
				Box(L0 + 47, M.X - 6, M.Y - 6, 12, 12, 3.f, WithA(KC, 0.96f), WithA(Cream, 0.7f), 1.2f);
			}
			else if (bLand)
			{
				Box(L0 + 47, M.X - 5, M.Y - 5, 10, 10, 2.5f, WithA(KC, bSel || bTarget ? 0.98f : 0.80f), WithA(Cream, bSel ? 0.85f : 0.35f), 1.f);
			}
			else
			{
				Box(L0 + 47, M.X - 3.5f, M.Y - 3.5f, 7, 7, 3.5f, WithA(KC, bSel || bTarget ? 0.98f : 0.72f), WithA(Cream, bSel ? 0.85f : 0.25f), 1.f);
			}
			if (bSel)
			{
				Box(L0 + 46, M.X - 12, M.Y - 12, 24, 24, 12.f, FLinearColor::Transparent, WithA(Amber, 0.95f), 2.f);
			}
			if (bTarget)
			{
				Box(L0 + 46, M.X - 10, M.Y - 10, 20, 20, 10.f, FLinearColor::Transparent, WithA(Teal, 0.9f), 1.6f);
			}
		}

		// labels: two-pass with priority + collision avoidance (selected > target > city > landmark-in-filter)
		{
			TArray<int32> OrderIdx; TArray<int32> Pri;
			for (int32 i = 0; i < N; ++i)
			{
				const ShanhaiNav::FDestination& D = Dests[i];
				int32 P = -1;
				if (i == Sel) P = 0;
				else if (U.NavTargets.Contains(D.NodeId)) P = 1;
				else if (D.Kind == TEXT("city")) P = 2;
				else if (D.Kind == TEXT("landmark") && D.CityId == NavCityFilterId(U.NavMapCityFilter)) P = 3;
				if (P >= 0) { OrderIdx.Add(i); Pri.Add(P); }
			}
			for (int32 a = 0; a < OrderIdx.Num(); ++a) for (int32 b = a + 1; b < OrderIdx.Num(); ++b) if (Pri[b] < Pri[a]) { OrderIdx.Swap(a, b); Pri.Swap(a, b); }
			TArray<FBox2D> Placed;
			for (int32 q = 0; q < OrderIdx.Num(); ++q)
			{
				const int32 i = OrderIdx[q];
				const ShanhaiNav::FDestination& D = Dests[i];
				const FVector2D M = NavWorldToMap(D.Pos);
				const bool bSel = i == Sel;
				const bool bTarget = U.NavTargets.Contains(D.NodeId);
				const FLinearColor KC = NavKindColor(D.Kind);
				const FString Lbl = NavFit(D.Name, 118.f, 8.8f, FontBold);
				const float LW = TextW(Lbl, FontOf(FontBold, 8.8f)) + 12.f;
				float LX = M.X + 9.f; const float LY = M.Y - 9.f;
				if (LX + LW > 988.f) LX = FMath::Max(86.f, M.X - 9.f - LW);
				const FBox2D LB(FVector2D(LX - 2, LY - 2), FVector2D(LX + LW + 2, LY + 20));
				bool bHit = false;
				for (const FBox2D& PB : Placed) { if (PB.Intersect(LB)) { bHit = true; break; } }
				if (bHit) continue;
				Placed.Add(LB);
				Box(L0 + 48, LX, LY, LW, 18.f, 6.f, SR(6, 11, 18, 0.88f), WithA(bSel ? Amber : (bTarget ? Teal : KC), bSel || bTarget ? 0.72f : 0.30f), 1.f);
				Text(L0 + 49, Lbl, LX + 6, LY + 3.f, 8.8f, bSel ? Cream : (bTarget ? Teal : WithA(Cream, 0.84f)), FontBold);
			}
		}

		// truck marker along the route (interpolated at TravelledM; no extra accessor needed)
		if (NavR.bValid && NavR.Pts.Num() >= 2 && NavR.Cum.Num() == NavR.Pts.Num())
		{
			const float Trav = FMath::Clamp(NavR.TravelledM, 0.f, NavR.Cum.Last());
			int32 Hi = 0;
			while (Hi + 1 < NavR.Cum.Num() && NavR.Cum[Hi + 1] < Trav) Hi++;
			const int32 Lo = FMath::Min(Hi, NavR.Pts.Num() - 2);
			const float Seg = FMath::Max(1e-3f, NavR.Cum[Lo + 1] - NavR.Cum[Lo]);
			const float A = FMath::Clamp((Trav - NavR.Cum[Lo]) / Seg, 0.f, 1.f);
			const FVector2D TW = FMath::Lerp(NavR.Pts[Lo], NavR.Pts[Lo + 1], (double)A);
			const FVector2D TM = NavWorldToMap(TW);
			const float Pulse = 11.f + 3.f * FMath::Sin((float)U.Time * 3.4f);
			Box(L0 + 46, TM.X - Pulse, TM.Y - Pulse, Pulse * 2, Pulse * 2, Pulse, WithA(Amber, 0.16f), WithA(Amber, 0.72f), 1.2f);
			Box(L0 + 47, TM.X - 5.5f, TM.Y - 5.5f, 11, 11, 5.5f, Cream, Ink, 2.f);
		}

		// M5.1b: in-transit company drivers — road route + moving cab marker from game-clock trip progress.
		// Driver states carry origin/dest display names + DepartMin/ArriveMin; origin/dest resolve to nav graph POIs,
		// and the same A* planner builds the road polyline. The dot interpolates along that polyline by elapsed fraction
		// (the game clock pauses while the map is open, so it shows the live position at map-open time).
		{
			const FShanhaiCareer& GC = Owner->GetCareer();
			const ShanhaiNav::FGraph& GG = ShanhaiNav::GlobalGraph();
			static TMap<FString, ShanhaiNav::FRoute> DriverRouteCache;
			const FLinearColor DrvCol(0.46f, 0.76f, 1.f, 0.90f);
			auto ResolveStop = [&](const FString& Query, const FString& Region, FString& OutId) -> bool
			{
				FString Nm;
				if (!Query.IsEmpty() && ShanhaiNav::ResolveDestination(Query, OutId, Nm)) { return true; }
				const FString City = (Region == TEXT("xian")) ? TEXT("西安") : ((Region == TEXT("chengdu")) ? TEXT("成都") : TEXT("重庆"));
				return ShanhaiNav::ResolveDestination(City, OutId, Nm);
			};
			int32 InTransit = 0;
			for (const FDriverState& D : GC.DriverStates)
			{
				if (!D.bHired || D.OrderId.IsEmpty() || D.ArriveMin <= D.DepartMin) { continue; }
				if (GC.GameMinutes < D.DepartMin || GC.GameMinutes >= D.ArriveMin) { continue; }
				FString OId, DstId;
				if (!ResolveStop(D.Origin, D.Region, OId) || !ResolveStop(D.Dest, D.Region, DstId)) { continue; }
				const FString RouteKey = OId + TEXT(">") + DstId;
				ShanhaiNav::FRoute* R = DriverRouteCache.Find(RouteKey);
				if (!R)
				{
					if (DriverRouteCache.Num() > 48) { DriverRouteCache.Reset(); }
					TArray<FString> Targets; Targets.Add(DstId);
					R = &DriverRouteCache.Add(RouteKey, ShanhaiNav::PlanRoute(OId, Targets, ShanhaiNav::FPlanOptions(), ShanhaiNav::EAlgo::AStar));
				}
				const float Prog = FMath::Clamp((float)(GC.GameMinutes - D.DepartMin) / (float)(D.ArriveMin - D.DepartMin), 0.f, 1.f);
				FVector2D CurW = FVector2D::ZeroVector;
				bool bHaveW = false;
				if (R->bValid && R->Pts.Num() >= 2 && R->Cum.Num() == R->Pts.Num())
				{
					TArray<FVector2f> Pts; Pts.Reserve(R->Pts.Num());
					for (const FVector2D& P : R->Pts) { const FVector2D M = NavWorldToMap(P); Pts.Add(FVector2f(M.X, M.Y)); }
					NavPoly(L0 + 50, Pts, WithA(DrvCol, 0.48f), 2.4f);
					const float Trav = Prog * FMath::Max(0.f, R->Cum.Last());
					int32 Hi = 0;
					while (Hi + 1 < R->Cum.Num() && R->Cum[Hi + 1] < Trav) { ++Hi; }
					const int32 Lo = FMath::Min(Hi, R->Pts.Num() - 2);
					const float Seg = FMath::Max(1e-3f, R->Cum[Lo + 1] - R->Cum[Lo]);
					const float A = FMath::Clamp((Trav - R->Cum[Lo]) / Seg, 0.f, 1.f);
					CurW = FMath::Lerp(R->Pts[Lo], R->Pts[Lo + 1], (double)A);
					bHaveW = true;
				}
				if (!bHaveW)
				{
					// Fallback if the road route is unavailable: straight origin→dest chord (still shows the live fraction).
					if (const int32 ON = GG.FindNode(OId); ON >= 0)
					{
						if (const int32 DN = GG.FindNode(DstId); DN >= 0)
						{
							const FVector2D OP = GG.Nodes[ON].Pos, DP = GG.Nodes[DN].Pos;
							const FVector2D OM = NavWorldToMap(OP), DM = NavWorldToMap(DP);
							TArray<FVector2f> Seg2; Seg2.Add(FVector2f(OM.X, OM.Y)); Seg2.Add(FVector2f(DM.X, DM.Y));
							NavPoly(L0 + 50, Seg2, WithA(DrvCol, 0.40f), 1.8f);
							CurW = FMath::Lerp(OP, DP, (double)Prog);
							bHaveW = true;
						}
					}
				}
				if (!bHaveW) { continue; }
				const FVector2D CM = NavWorldToMap(CurW);
				Box(L0 + 51, CM.X - 10, CM.Y - 10, 20, 20, 10.f, WithA(DrvCol, 0.18f), WithA(DrvCol, 0.88f), 1.4f);
				Box(L0 + 52, CM.X - 5, CM.Y - 5, 10, 10, 5.f, DrvCol, Cream, 1.6f);
				auto Def = ShanhaiCareer::FindDriver(D.Id);
				const FString Lbl = NavFit(Def ? Def->Name : D.Id, 76.f, 8.8f, FontBold);
				const float LW = TextW(Lbl, FontOf(FontBold, 8.8f)) + 12.f;
				float LX = CM.X + 11.f; float LY = CM.Y - 9.f;
				if (LX + LW > 988.f) { LX = FMath::Max(86.f, CM.X - 11.f - LW); }
				if (LY < 184.f) { LY = CM.Y + 8.f; }
				Box(L0 + 52, LX, LY, LW, 18.f, 6.f, SR(8, 16, 30, 0.92f), WithA(DrvCol, 0.72f), 1.f);
				Text(L0 + 53, Lbl, LX + 6, LY + 3.f, 8.8f, Cream, FontBold);
				++InTransit;
			}
			// legend entry (drawn here so the count reflects the current game-minute)
			Box(L0 + 50, 905.f, 823.f, 16, 4, 2.f, DrvCol);
			Text(L0 + 51, InTransit > 0 ? FString::Printf(TEXT("在途司机 %d"), InTransit) : FString(TEXT("在途司机")), 927.f, 818.f, 8.5f, WithA(Cream, 0.56f), FontRegular);
		}

		// legend + footer hint
		{
			const float LY = 818.f;
			auto Leg = [&](float X, const FLinearColor& Col, const FString& Lbl) -> float
			{
				Box(L0 + 47, X, LY + 5, 16, 4, 2.f, Col);
				const float TW = TextW(Lbl, FontOf(FontRegular, 8.5f));
				Text(L0 + 48, Lbl, X + 22, LY, 8.5f, WithA(Cream, 0.52f), FontRegular);
				return X + 22 + TW + 16;
			};
			float LX = 84.f;
			LX = Leg(LX, SR(120, 152, 172, 0.72f), TEXT("主干道"));
			LX = Leg(LX, SR(94, 222, 194, 0.92f), TEXT("支路环线"));
			LX = Leg(LX, SR(255, 190, 110, 0.86f), TEXT("城际走廊"));
			LX = Leg(LX, SR(150, 204, 224, 0.86f), TEXT("已探索"));
			LX = Leg(LX, Amber, TEXT("导航路线"));
			LX = Leg(LX, Teal, TEXT("目的地"));
		}

		// ---- right: destination list ----
		Box(L0 + 41, 1028, 104, 348, 748, 20.f, SR(11, 15, 22, 0.97f), SR(255, 255, 255, 0.09f), 1.2f);
		Box(L0 + 42, 1028, 104, 348, 3, 1.5f, WithA(Amber, 0.82f));
		Text(L0 + 42, TEXT("D E S T I N A T I O N S"), 1044, 114, 8.f, WithA(Amber, 0.9f), FontBold);
		Text(L0 + 42, TEXT("选择目的地"), 1044, 128, 16.f, Cream, FontDisplay);
		Text(L0 + 42, FString::Printf(TEXT("%d 个"), N), 1360, 130, 9.5f, WithA(Cream, 0.46f), FontRegular, 1.f);

		static const TCHAR* FilterNames[5] = { TEXT("全部"), TEXT("重庆"), TEXT("西安"), TEXT("成都"), TEXT("走廊") };
		for (int32 f = 0; f < 5; ++f)
		{
			const FBox2D FR = NavFilterRect(f);
			const int32 Code = f == 0 ? -1 : f - 1;
			const bool bOn = (U.NavMapCityFilter == Code);
			Box(L0 + 42, FR.Min.X, FR.Min.Y, FR.Max.X - FR.Min.X, FR.Max.Y - FR.Min.Y, 15.f, bOn ? Amber : SR(255, 255, 255, 0.045f), bOn ? WithA(Cream, 0.5f) : SR(255, 255, 255, 0.14f), 1.f);
			Text(L0 + 43, FilterNames[f], (FR.Min.X + FR.Max.X) * 0.5f, FR.Min.Y + 8.f, 9.5f, bOn ? Ink : WithA(Cream, 0.74f), FontBold, 0.5f);
		}

		if (N == 0)
		{
			Box(L0 + 42, 1044, 200, 316, 120, 14.f, SR(255, 255, 255, 0.028f), SR(255, 255, 255, 0.08f), 1.f);
			Text(L0 + 43, TEXT("该筛选下没有目的地"), 1202, 236, 12.f, WithA(Cream, 0.52f), FontBold, 0.5f);
			Text(L0 + 43, TEXT("换一个城市筛选，或选择「全部」"), 1202, 264, 9.f, WithA(Cream, 0.34f), FontRegular, 0.5f);
		}
		for (int32 r = 0; r < NavMapRowsVisible; ++r)
		{
			const int32 i = Scroll + r;
			if (i >= N) break;
			const ShanhaiNav::FDestination& D = Dests[i];
			const FBox2D RR = NavRowRect(r);
			const bool bSel = (i == Sel);
			const bool bTarget = U.NavTargets.Contains(D.NodeId);
			const FLinearColor KC = NavKindColor(D.Kind);
			Box(L0 + 42, RR.Min.X, RR.Min.Y, RR.Max.X - RR.Min.X, RR.Max.Y - RR.Min.Y, 11.f, bSel ? SR(33, 27, 18, 0.96f) : SR(255, 255, 255, 0.032f), bSel ? WithA(Amber, 0.82f) : SR(255, 255, 255, 0.07f), bSel ? 1.7f : 1.f);
			Box(L0 + 43, RR.Min.X, RR.Min.Y + 11, 3.5f, 26, 1.75f, KC);
			Text(L0 + 43, NavFit(D.Name, 206.f, 11.f, FontBold), RR.Min.X + 14, RR.Min.Y + 7, 11.f, bSel ? Cream : WithA(Cream, 0.86f), FontBold);
			Text(L0 + 43, FString::Printf(TEXT("%s  ·  %s"), *NavKindLabel(D.Kind), D.CityId.IsEmpty() ? *FString(TEXT("跨城")) : *CityLabel(D.CityId)), RR.Min.X + 14, RR.Min.Y + 27, 8.5f, WithA(Cream, 0.40f), FontRegular);
			if (bTarget) Text(L0 + 43, TEXT("★ 途经"), RR.Max.X - 12, RR.Min.Y + 8, 8.5f, Teal, FontBold, 1.f);
			else if (bSel) Text(L0 + 43, TEXT("选中"), RR.Max.X - 12, RR.Min.Y + 8, 8.5f, Amber, FontBold, 1.f);
			if (D.Name == U.NavDestName && !U.NavDestName.IsEmpty()) Box(L0 + 44, RR.Max.X - 8, RR.Min.Y + 26, 4, 4, 2.f, Teal);
		}
		{
			const FBox2D UR = NavScrollUpRect(), DR = NavScrollDownRect();
			const bool bUp = Scroll > 0, bDn = Scroll + NavMapRowsVisible < N;
			Box(L0 + 42, UR.Min.X, UR.Min.Y, UR.Max.X - UR.Min.X, UR.Max.Y - UR.Min.Y, 10.f, SR(255, 255, 255, 0.04f), SR(255, 255, 255, 0.12f), 1.f);
			Text(L0 + 43, TEXT("▲  上滚"), (UR.Min.X + UR.Max.X) * 0.5f, UR.Min.Y + 8, 9.5f, bUp ? WithA(Cream, 0.74f) : WithA(Cream, 0.24f), FontBold, 0.5f);
			Box(L0 + 42, DR.Min.X, DR.Min.Y, DR.Max.X - DR.Min.X, DR.Max.Y - DR.Min.Y, 10.f, SR(255, 255, 255, 0.04f), SR(255, 255, 255, 0.12f), 1.f);
			Text(L0 + 43, TEXT("▼  下滚"), (DR.Min.X + DR.Max.X) * 0.5f, DR.Min.Y + 8, 9.5f, bDn ? WithA(Cream, 0.74f) : WithA(Cream, 0.24f), FontBold, 0.5f);
		}

		// route summary card
		{
			Box(L0 + 42, 1044, 666, 316, 82, 13.f, SR(255, 255, 255, 0.03f), SR(255, 255, 255, 0.07f), 1.f);
			Text(L0 + 43, TEXT("当 前 路 线"), 1058, 676, 8.f, WithA(Amber, 0.9f), FontBold);
			if (U.NavTargets.Num() > 0)
			{
				FString JoinT;
				for (int32 k = 0; k < U.NavTargetNames.Num(); ++k) { if (k > 0) JoinT += TEXT(" → "); JoinT += U.NavTargetNames[k]; }
				if (JoinT.IsEmpty()) JoinT = FString::Join(U.NavTargets, TEXT(" → "));
				Text(L0 + 43, NavFit(JoinT, 288.f, 10.5f, FontBold), 1058, 692, 10.5f, Cream, FontBold);
				if (NavR.bValid) Text(L0 + 43, FString::Printf(TEXT("剩余 %s  ·  约 %s  ·  经 %d 段"), *NavKmText(U.NavRemainingM), *NavTimeText(U.NavRemainingTimeSec), FMath::Max(1, NavR.Insts.Num())), 1058, 714, 9.f, WithA(Teal, 0.86f), FontNumeric);
				else Text(L0 + 43, TEXT("路线规划中…（如一直无路线请换一个目的地）"), 1058, 714, 8.5f, WithA(Bad, 0.82f), FontRegular);
			}
			else
			{
				Text(L0 + 43, TEXT("尚未设置导航"), 1058, 694, 11.f, WithA(Cream, 0.46f), FontBold);
				Text(L0 + 43, TEXT("选中右侧目的地后点「设为导航」（Enter）"), 1058, 716, 8.5f, WithA(Cream, 0.34f), FontRegular);
			}
		}

		// buttons: 0 设为导航 / 1 追加途经 / 2 清除导航 / 3 关闭地图
		{
			const bool bHasSel = N > 0;
			const bool bHasNav = U.NavTargets.Num() > 0;
			for (int32 b = 0; b < 4; ++b)
			{
				const FBox2D BR = NavBtnRect(b);
				const bool bEn = b == 3 ? true : (b == 2 ? bHasNav : bHasSel);
				const bool bPrimary = (b == 0) && bEn;
				const bool bDanger = (b == 2) && bEn;
				const FLinearColor Fill = !bEn ? SR(255, 255, 255, 0.03f) : (bPrimary ? Amber : (bDanger ? WithA(Bad, 0.14f) : SR(255, 255, 255, 0.07f)));
				const FLinearColor Line = !bEn ? SR(255, 255, 255, 0.08f) : (bPrimary ? WithA(Cream, 0.5f) : (bDanger ? WithA(Bad, 0.6f) : SR(255, 255, 255, 0.20f)));
				const FLinearColor TC = !bEn ? WithA(Cream, 0.28f) : (bPrimary ? Ink : (bDanger ? WithA(Bad, 0.95f) : Cream));
				Box(L0 + 42, BR.Min.X, BR.Min.Y, BR.Max.X - BR.Min.X, BR.Max.Y - BR.Min.Y, 11.f, Fill, Line, 1.f);
				static const TCHAR* BtnLabels[4] = { TEXT("设为导航  Enter"), TEXT("追加途经  +"), TEXT("清除导航"), TEXT("关闭地图  Esc") };
				Text(L0 + 43, BtnLabels[b], (BR.Min.X + BR.Max.X) * 0.5f, BR.Min.Y + 11.f, 10.5f, TC, FontBold, 0.5f);
			}
		}

		// footer hint
		Text(L0 + 42, TEXT("点击目的地选中  ·  Enter 设为导航  ·  W / S 或 ▲▼ 滚动  ·  A / D 或点胶囊切城市筛选  ·  Esc / V 关闭  ·  驾驶中 V 可随时再开地图"), 720, 866, 9.5f, WithA(Cream, 0.52f), FontRegular, 0.5f);
	}
}
