// Copyright (c) 2026 Shanhai Between. All Rights Reserved.
//
// M4 world auto scripts (world-core): -ShanhaiScript=world | chongqing | xian | chengdu | corridor
//   world     : city-select menu (2 states) + 重庆 / 西安 / 成都 entries + 渝陕 corridor (bridge / tunnel / 临潼)
//               + seamless journey 重庆 → 渝陕高速 → 西安 (real drive across the zone boundary, streamer verified in the log)
//   chongqing : 重庆 scenic tour at the landmark forecourts (drives the real city generator)
//   xian      : 西安 scenic tour (永宁门 / 钟楼 / 回民街 / 大雁塔 / 大唐不夜城 / 长安物流园)
//   chengdu   : 成都 scenic tour (熊猫基地 / 宽窄巷子 / 锦里 / 春熙路 / 天府广场)
//   corridor  : 渝陕 corridor prototype (服务区 / 隧道 / 特大桥 / 临潼) + 成渝 corridor bridge
// Screenshots land in artifacts/ue/ue-wc-*.png first (lead / world-core copy the selected ones to docs/screenshots).

#include "ShanhaiGameMode.h"
#include "ShanhaiWorld.h"
#include "ShanhaiNav.h"
#include "ShanhaiCompany.h"
#include "ShanhaiAssets.h"
#include "HAL/PlatformMisc.h"


// ---------------------------------------------------------------------------------------------------- assertions / stats
namespace
{
	void WorldLogCityAssert(AShanhaiGameMode& GM, const FString& CityId)
	{
		const FShanhaiCityRecipe* C = ShanhaiWorld::FindCity(CityId);
		if (!C) { return; }
		const FShanhaiWorldRuntime& Rt = GM.GetWorldRuntime();
		const FShanhaiWorldStats* St = Rt.Stats.Find(CityId);
		const float RoadKm = ShanhaiWorld::RoadLength(C->Roads[0]) / 1000.f;
		const int32 DistN = C->Districts.Num();
		const int32 B = St ? St->PathBuildings : 0;
		const int32 LmPlaced = St ? St->LandmarksPlaced : 0;
		const int32 LmMissing = St ? St->LandmarksMissing : 0;
		const int32 LmTarget = C->Landmarks.Num();
		const int32 Stops = C->Stops.Num();
		// 城内需落地 GLB 的地标数：重庆 6 / 西安 5（xa_bingmayong 归渝陕走廊，走廊单独断言）/ 成都 8
		const int32 LmTargetX = C->Id == TEXT("xian") ? 5 : (C->Id == TEXT("chengdu") ? 8 : 6);
		const bool bRoad = RoadKm >= C->TargetRoadKm;
		const bool bDist = DistN >= C->TargetDistricts;
		const bool bBld = B >= C->TargetBuildingsMin && B <= C->TargetBuildingsMax;
		const bool bLm = LmPlaced >= LmTargetX;
		const bool bStops = Stops >= C->TargetStopsMin && Stops <= C->TargetStopsMax;
		const bool bPass = bRoad && bDist && bBld && bLm && bStops;
		UE_LOG(LogTemp, Display, TEXT("[World][Assert] city=%s roadKm=%.2f districts=%d buildings=%d scanned=%d towers=%d landmarks=%d (GLB placed=%d missing=%d, need %d) stops=%d/%d people=%d vehicles=%d lights=%d zonesBuilt=%d maxBuildMs=%.0f | targets: road>=%.0fkm districts>=%d buildings %d-%d landmarks>=%d stops %d-%d => %s"),
			*C->Id, RoadKm, DistN, B, St ? St->Scanned : 0, St ? St->Towers : 0, LmTarget, LmPlaced, LmMissing, LmTargetX, Stops, St ? St->Stops : 0, St ? St->People : 0, St ? St->Vehicles : 0, St ? St->Lights : 0, St ? St->ZonesBuilt : 0, St ? St->MaxBuildMs : 0.f,
			C->TargetRoadKm, C->TargetDistricts, C->TargetBuildingsMin, C->TargetBuildingsMax, LmTargetX, C->TargetStopsMin, C->TargetStopsMax, bPass ? TEXT("PASS (XL-A)") : TEXT("PENDING"));
		if (!bPass)
		{
			UE_LOG(LogTemp, Display, TEXT("[World][Assert] city=%s gaps: road=%s districts=%s buildings=%s landmarks=%s stops=%s"), *C->Id,
				bRoad ? TEXT("ok") : TEXT("TODO"), bDist ? TEXT("ok") : TEXT("TODO"), bBld ? TEXT("ok") : TEXT("TODO"), bLm ? TEXT("ok") : TEXT("TODO"), bStops ? TEXT("ok") : TEXT("TODO"));
		}
		// ---- M5 separate categories: global elevation profile + 重庆 branch loops (not part of the XL-A artery budgets) ----
		{
			float EMin = 1e9f, EMax = -1e9f;
			for (const FVector2D& K : C->ElevKnots) { EMin = FMath::Min(EMin, (float)K.Y); EMax = FMath::Max(EMax, (float)K.Y); }
			if (C->ElevKnots.Num() == 0) { EMin = EMax = 0.f; }
			const float Relief = EMax - EMin;
			const bool bElevOk = C->Id == TEXT("chongqing") ? (Relief >= 30.f && Relief <= 60.f) : (EMin >= 0.f && EMax <= 10.f);
			UE_LOG(LogTemp, Display, TEXT("[World][Assert] terrain city=%s elevation=%.1f..%.1f m (relief %.1f m) | target: %s => %s"),
				*C->Id, EMin, EMax, Relief, C->Id == TEXT("chongqing") ? TEXT("高差 30-60 m") : TEXT("0-10 m 缓起伏"), bElevOk ? TEXT("PASS (M5 elevation)") : TEXT("FAIL"));
			if (C->Branches.Num() > 0 || St && St->BranchRoads > 0)
			{
				const int32 BrRoads = St ? St->BranchRoads : 0;
				const float BrKm = St ? St->BranchKm : 0.f;
				const int32 BrSig = St ? St->BranchSignals : 0;
				const int32 BrStops = St ? St->BranchStops : 0;
				const int32 BrPois = St ? St->BranchPois : 0;
				const int32 BrBld = St ? St->BranchBuildings : 0;
				const int32 BrTrees = St ? St->BranchTrees : 0;
				// 4 loops, 2 stops each = 8 branch POIs: 空港物流园+冷链仓 / 九街停车场+夜市 / 海棠溪码头+观景台 / 沙坪坝老街口+老茶馆
				// (i.e. one primary POI per loop + one extra stop per loop; all 8 are added to WorldRt.Pois with bBranch=true).
				const bool bBrOk = BrRoads == C->Branches.Num() && BrKm >= 8.f && BrKm <= 10.f && BrSig >= 4 && BrSig <= 6 && BrPois == 8 && BrStops == BrPois;
				UE_LOG(LogTemp, Display, TEXT("[World][Assert] branches city=%s roads=%d/%d km=%.2f signals=%d (junctions 4 + internal 2) stops=%d pois=%d buildings=%d trees=%d | target: +8-10 km, 4-6 signals, 8 POIs (2 per loop: 1 primary + 1 extra) => %s"),
					*C->Id, BrRoads, C->Branches.Num(), BrKm, BrSig, BrStops, BrPois, BrBld, BrTrees, bBrOk ? TEXT("PASS (M5 branches)") : TEXT("PENDING (M5 branches)"));
			}
		}
	}
	void WorldLogCorridorAssert(AShanhaiGameMode& GM)
	{
		const FShanhaiWorldRuntime& Rt = GM.GetWorldRuntime();
		const FShanhaiCorridorRecipe* K = ShanhaiWorld::FindCorridor(Rt.CorridorId);
		if (!K) { return; }
		const FShanhaiWorldStats* St = Rt.Stats.Find(K->Id);
		const float Km = ShanhaiWorld::RoadLength(K->Roads[0]) / 1000.f;
		int32 Services = 0, Tunnels = 0, Bridges = 0, Gantries = 0, Lms = 0;
		for (const FShanhaiCorridorFeatureDef& F : K->Features) { if (F.Kind == TEXT("service")) ++Services; else if (F.Kind == TEXT("tunnel")) ++Tunnels; else if (F.Kind == TEXT("bridge")) ++Bridges; else if (F.Kind == TEXT("gantry")) ++Gantries; else if (F.Kind == TEXT("landmark")) ++Lms; }
		UE_LOG(LogTemp, Display, TEXT("[World][Assert] corridor=%s roadKm=%.2f features=%d (services=%d tunnels=%d bridges=%d gantries=%d landmarks=%d) stops=%d vehicles=%d people=%d lights=%d zonesBuilt=%d maxBuildMs=%.0f | targets: 15-25km, 2-3 services, tunnel+bridge, landmarks => %s"),
			*K->Id, Km, K->Features.Num(), Services, Tunnels, Bridges, Gantries, Lms, K->Stops.Num(), St ? St->Vehicles : 0, St ? St->People : 0, St ? St->Lights : 0, St ? St->ZonesBuilt : 0, St ? St->MaxBuildMs : 0.f, (Km >= 15.f && Km <= 25.f) ? TEXT("PASS (full corridor)") : TEXT("PENDING (prototype segment)"));
	}
}


// ---------------------------------------------------------------------------------------------------- data-driven spots
// Camera spots are derived from the recipe, never hard-coded: XL-A city agents can grow a city to 20-30 km / 6-8 districts /
// 6-8 landmarks (and change landmark S / district ranges) without touching this script.
namespace
{
	struct FWorldAutoSpot { FString Tag; float S = 0.f; float Settle = 2.6f; FString BranchId; float BranchS = 0.f; };

	TArray<FWorldAutoSpot> BuildCityTourSpots(const FShanhaiCityRecipe& C)
	{
		TArray<FWorldAutoSpot> Out;
		const float Len = ShanhaiWorld::RoadLength(C.Roads[0]);
		auto Add = [&Out, Len](const FString& Tag, float S, float Settle)
		{
			const float CS = FMath::Clamp(S, 20.f, FMath::Max(24.f, Len - 40.f));
			for (const FWorldAutoSpot& E : Out) { if (FMath::Abs(E.S - CS) < 25.f) { return; } } // keep teleports >= 25 m apart
			FWorldAutoSpot& N = Out.AddDefaulted_GetRef(); N.Tag = Tag; N.S = CS; N.Settle = Settle;
		};
		// Landmarks first: truck placed `approach` metres before the landmark centre so the landmark sits inside the chase
		// camera's forward view: approach = max(45, 2*|Lat| + 20) -> a forecourt 15 m off the road is framed 50 m ahead (17 deg),
		// 30 m -> 80 m (21 deg), 60 m -> 140 m (23 deg), 90 m -> 200 m (24 deg): the landmark stays in the middle third of the
		// frame instead of hugging/clipping the side edge. tag = canonical slug. Only landmarks with an imported GLB are shot.
		for (const FShanhaiLandmarkDef& L : C.Landmarks)
		{
			if (L.S < 0.f || ShanhaiWorld::ResolveLandmarkGroup(L.CityFolder, L.Slug).IsEmpty()) { continue; }
			Add(L.Slug, L.S - FMath::Max(45.f, FMath::Abs(L.Lat) * 2.f + 20.f), 5.0f);
		}
		// one street-level shot at the core of each district (tag = district id); skipped if a landmark spot is within 25 m
		for (const FShanhaiDistrictDef& D : C.Districts) { Add(D.Id, 0.5f * (D.S0 + D.S1), 3.4f); }
		// M5: elevation showcase spots (climb / crest / riverside low) — 重庆 only
		if (C.Id == TEXT("chongqing"))
		{
			Add(TEXT("elev-climb-lizi"), 8700.f, 3.2f);
			Add(TEXT("elev-crest-lizi"), 10350.f, 3.2f);
			Add(TEXT("elev-low-nanbin"), 14700.f, 3.2f);
		}
		// M5: 重庆 branch loop shots — junction approach (on the artery, shows the signalised fork), loop mid-point and
		// the branch POI forecourt. Branch spots are teleported onto the loop road via WorldPlaceTruckOnBranch().
		for (const FShanhaiBranchRoad& B : C.Branches)
		{
			const float BL = ShanhaiWorld::BranchLength(B);
			{
				FWorldAutoSpot J; J.Tag = B.Id + TEXT("-junction"); J.S = FMath::Clamp(B.StartS - 48.f, 22.f, Len - 44.f); J.Settle = 3.6f;
				Out.Add(J);
			}
			{
				FWorldAutoSpot M; M.Tag = B.Id + TEXT("-loop"); M.S = B.StartS + 0.5f * (B.EndS - B.StartS); M.Settle = 4.0f;
				M.BranchId = B.Id; M.BranchS = 0.56f * BL; Out.Add(M);
			}
			for (const FShanhaiStopDef& St : B.Stops)
			{
				FWorldAutoSpot P; P.Tag = St.Id; P.S = B.StartS + 0.5f * (B.EndS - B.StartS) + 0.01f; P.Settle = 4.0f;
				P.BranchId = B.Id; P.BranchS = FMath::Max(20.f, St.S - 30.f); Out.Add(P);
			}
		}
		Out.Sort([](const FWorldAutoSpot& A, const FWorldAutoSpot& B) { return A.S < B.S; });
		return Out;
	}

	// Cached lookups for the `world` script: landmark approach S ("<city>/<slug>") + first-district entry ("<city>/entry").
	struct FWorldSpotCache
	{
		TMap<FString, float> Map;
		bool bBuilt = false;
		void Ensure()
		{
			if (bBuilt) { return; }
			bBuilt = true;
			for (const FShanhaiCityRecipe& C : ShanhaiWorld::Cities())
			{
				const float Len = ShanhaiWorld::RoadLength(C.Roads[0]);
				if (C.Districts.Num() > 0) { Map.Add(C.Id + TEXT("/entry"), FMath::Clamp(C.Districts[0].S0 + 110.f, 30.f, Len - 60.f)); }
				for (const FShanhaiLandmarkDef& L : C.Landmarks)
				{
					if (L.S >= 0.f) { Map.Add(C.Id + TEXT("/") + L.Slug, FMath::Clamp(L.S - FMath::Max(45.f, FMath::Abs(L.Lat) * 2.f + 20.f), 30.f, Len - 60.f)); }
				}
			}
		}
		float Get(const FString& CityId, const TCHAR* Key, float Fallback)
		{
			Ensure();
			if (const float* V = Map.Find(CityId + TEXT("/") + Key)) { return *V; }
			return Fallback;
		}
	};
	FWorldSpotCache GWorldSpots;
	TArray<FWorldAutoSpot> GWorldCitySpots;
	FString GWorldCitySpotsKey;
	const TArray<FWorldAutoSpot>& GetCityTourSpots(const FString& CityId)
	{
		if (GWorldCitySpotsKey != CityId)
		{
			GWorldCitySpotsKey = CityId;
			GWorldCitySpots.Reset();
			if (const FShanhaiCityRecipe* C = ShanhaiWorld::FindCity(CityId)) { GWorldCitySpots = BuildCityTourSpots(*C); }
		}
		return GWorldCitySpots;
	}
}

bool AShanhaiGameMode::UpdateWorldAuto(float Dt)
{
	const bool bWorldScript = (AutoName == TEXT("world") || AutoName == TEXT("chongqing") || AutoName == TEXT("xian") || AutoName == TEXT("chengdu") || AutoName == TEXT("corridor") || AutoName == TEXT("cockpit") || AutoName == TEXT("nav") || AutoName == TEXT("truck"));
	if (!bWorldScript)
	{
		return false;
	}

	auto NextStep = [this](float Wait)
	{
		AutoWait = Wait;
		++AutoStep;
	};

	// Corridor shot S derived from the corridor recipe's Features (data-driven: the corridor may be re-authored / extended):
	// tunnel = mid, bridge = S0 + Offset, landmark = approach S0 - max(45, 2|Lat|+20), other = S0 + Offset.
	auto CorrFeatureS = [](const FShanhaiCorridorRecipe* K, const TCHAR* Kind, float Offset, float Fallback) -> float
	{
		if (!K) { return Fallback; }
		for (const FShanhaiCorridorFeatureDef& F : K->Features)
		{
			if (F.Kind == Kind)
			{
				if (FCString::Stricmp(Kind, TEXT("tunnel")) == 0) { return 0.5f * (F.S0 + F.S1); }
				if (FCString::Stricmp(Kind, TEXT("landmark")) == 0) { return F.S0 - FMath::Max(45.f, FMath::Abs(F.Lat) * 2.f + 20.f); }
				return F.S0 + Offset;
			}
		}
		return Fallback;
	};
	const FShanhaiCorridorRecipe* CorYX = ShanhaiWorld::FindCorridor(TEXT("chongqing_xian"));

	// ---------------------------------------------------------------------------------------------------- M5 navigation / branches / elevation
	// `nav` script: pure API self-test -> navigate to 空港物流园 (turning off the artery onto cq_airport_loop, HUD guidance,
	// streaming continues) -> arrival + branch discovery -> deliberate missed turn -> deviation detection + auto reroute
	// -> arrival -> elevation showcase (李子坝长坡 / 山道高点 / 南滨路低点 / 盘龙高架) -> multi-waypoint ordering.
	if (AutoName == TEXT("nav"))
	{
		// Auto-drive policy (time-boxed, honest): the self-test covers the graph / A* = Dijkstra / branch routing / guidance /
		// off-route detection + reroute / exploration / destination resolution. The live drive part exercises (a) the HUD
		// guidance + HUD fields on the artery (shot 01), (b) the loop road itself: the truck is reset onto the branch mouth
		// (BS=26) and follows the navigator along cq_airport_loop to the POI (shots 02-04, arrival, discovery, exploration),
		// then (c) a live off-route jump onto the loop while a route from the artery is active -> live reroute -> arrival
		// (shots 05-07). The 61.5-degree left turn at the signalised T-junction is NOT part of the automated pass (the
		// pure-pursuit test driver could not make it reliably in wc-nav4/6); it is documented as a manual-test item in
		// docs/M5_WORLD_NAV_SPEC.md.
		static float LastNavDbgT = -10.f;
		static bool bShotRerouteMid = false;
		static float RoutedTotalBefore = 0.f;
		static int32 DevReroutesBefore = 0;

		auto NavAutoSteer = [this](float SpeedTarget)
		{
			if (!NavRoute.bValid || NavRoute.Pts.Num() < 2)
			{
				AutoThrottle = 0.f; AutoBrake = 0.2f; AutoSteer = 0.f;
				return;
			}
			const ShanhaiNav::FRoute& R = NavRoute;
			const float Speed = FMath::Abs(Truck.Speed);
			const float Look = 6.5f + Speed * 0.45f;
			const float TargetM = FMath::Min(R.TravelledM + Look, FMath::Max(0.f, R.TotalM - 0.01f));
			int32 I = 0;
			while (I + 1 < R.Pts.Num() && R.Cum[I + 1] <= TargetM) { ++I; }
			const int32 J = FMath::Min(I + 1, R.Pts.Num() - 1);
			FVector2D Dir = R.Pts[J] - R.Pts[I];
			if (Dir.SizeSquared() < 1e-5f) { Dir = FVector2D(0.f, 1.f); }
			Dir.Normalize();
			const FVector2D Right(-Dir.Y, Dir.X);
			const FVector2D Target = R.Pts[I] + Right * 1.75f; // stay in the right-hand lane of the navigated road
			const FVector2D To = Target - Truck.Pos;
			const float DesiredYaw = FMath::Atan2(-To.X, To.Y);
			AutoSteer = FMath::Clamp(FMath::UnwindRadians(DesiredYaw - Truck.Yaw) * 3.2f - Truck.Steer * 0.30f, -0.9f, 0.9f);
			AutoThrottle = FMath::Clamp((SpeedTarget - Truck.Speed) * 0.5f, 0.f, 1.f);
			AutoBrake = Truck.Speed > SpeedTarget + 1.2f ? FMath::Clamp((Truck.Speed - SpeedTarget) * 0.35f, 0.f, 0.85f) : 0.f;
		};
		auto NavSpeedTarget = [this]() -> float
		{
			const bool bBranch = !WorldRt.NavRoadId.IsEmpty();
			float V = bBranch ? 9.6f : 10.4f;
			if (NavGuide.bValid && NavGuide.bArrive)
			{
				V = FMath::Min(V, NavGuide.NextDistM < 40.f ? 4.0f : 9.6f);
			}
			return V;
		};
		auto NavLogState = [this](const TCHAR* Tag)
		{
			UE_LOG(LogTemp, Display, TEXT("[Nav][Auto] %s: Truck.S=%.0f road='%s' branchS=%.0f | route travelled=%.0f/%.0fm remaining=%.0fm next='%s' (%.0fm) turn=%d | zones=%d explored=%.2f/%.2fkm reroutes=%d"),
				Tag, Truck.S, *WorldRt.NavRoadId, WorldRt.NavRoadS, NavRoute.TravelledM, NavRoute.TotalM, NavRoute.RemainingM, *NavGuide.Text, NavGuide.NextDistM, (int32)NavGuide.Turn, CountBuiltWorldZones(), ShanhaiNav::ExploredKmFound(), ShanhaiNav::ExploredKmTotal(), NavRerouteEvents);
		};
		auto NavDbg = [this](const TCHAR* Tag)
		{
			if (PlayTime - LastNavDbgT < 1.5f) { return; }
			LastNavDbgT = PlayTime;
			UE_LOG(LogTemp, Display, TEXT("[Nav][Auto] %s: S=%.1f road='%s' branchS=%.0f v=%.1f steer=%.2f thr=%.2f brk=%.2f lat=%.2f | travelled=%.0f/%.0f next='%s' %.0fm | st=%d el=%.1f"),
				Tag, Truck.S, *WorldRt.NavRoadId, WorldRt.NavRoadS, Truck.Speed, Truck.Steer, AutoThrottle, AutoBrake, Truck.Lateral, NavRoute.TravelledM, NavRoute.TotalM, *NavGuide.Text, NavGuide.NextDistM, (int32)State, Truck.Elapsed);
		};

		switch (AutoStep)
		{
		case 0:
		{
			LastNavDbgT = -10.f; bShotRerouteMid = false; RoutedTotalBefore = 0.f; DevReroutesBefore = 0;
			WorldMenuSel = 0;
			EnterWorldCity(TEXT("chongqing"));
			View = EShanhaiView::Chase; bAutoDrive = false; bCamInit = false;
			UE_LOG(LogTemp, Display, TEXT("[Nav][Auto] step0: city session ready state=%d S=%.0f zones=%d"), (int32)State, Truck.S, CountBuiltWorldZones());
			const int32 Fails = ShanhaiNav::RunSelfTest();
			UE_LOG(LogTemp, Display, TEXT("[Nav][Auto] self-test failures=%d => %s"), Fails, Fails == 0 ? TEXT("PASS") : TEXT("FAIL"));
			WorldPlaceTruck(21610.f, 1.85f, 0.f);
			const bool bNavOk = NavigateTo(TEXT("cq_airport_logistics"));
			UE_LOG(LogTemp, Display, TEXT("[Nav][Auto] navigate -> cq_airport_logistics from S=21610: %s | %.0fm / %.0fs / %d legs / %d insts | first '%s' in %.0fm"),
				bNavOk ? TEXT("ok") : TEXT("FAILED"), NavRoute.TotalM, NavRoute.TotalTimeSec, NavRoute.Legs.Num(), NavRoute.Insts.Num(), *NavGuide.Text, NavGuide.NextDistM);
			NavLogState(TEXT("route planned"));
			NextStep(3.6f);
			return true;
		}
		case 1:
		{
			TakeShot(TEXT("ue-wc-nav-01-route-start.png"));
			NavLogState(TEXT("shot 01 route start"));
			NextStep(0.8f);
			return true;
		}
		case 2: // ENTRY RESET: place the truck on the loop mouth (BS=26, right lane) and navigate to the POI from there
		{
			ClearNavigation();
			WorldPlaceTruckOnBranch(TEXT("cq_airport_loop"), 26.f, 1.85f, 0.f);
			View = EShanhaiView::Chase; bCamInit = false; bAutoDrive = false;
			const bool bOn = NavigateTo(TEXT("cq_airport_logistics"));
			UE_LOG(LogTemp, Display, TEXT("[Nav][Auto] DRIVE RESET: truck placed on cq_airport_loop BS=26 (right lane, branch yaw); navigate -> cq_airport_logistics: %s | %.0fm / %.0fs | road='%s' branchS=%.0f | first '%s' in %.0fm"),
				bOn ? TEXT("ok") : TEXT("FAILED"), NavRoute.TotalM, NavRoute.TotalTimeSec, *WorldRt.NavRoadId, WorldRt.NavRoadS, *NavGuide.Text, NavGuide.NextDistM);
			NextStep(0.8f);
			return true;
		}
		case 3: // drive along the loop; branch entry shot
		{
			NavAutoSteer(NavSpeedTarget());
			NavDbg(TEXT("drive3"));
			if (!WorldRt.NavRoadId.IsEmpty() && WorldRt.NavRoadS >= 72.f)
			{
				NavLogState(TEXT("branch entry"));
				TakeShot(TEXT("ue-wc-nav-02-branch-entry.png"));
				NextStep(0.7f);
			}
			else { AutoWait = 0.f; } // keep the per-frame NavAutoSteer call alive (any AutoWait>0 returns early from UpdateAuto after the lane-assist block zeroes AutoThrottle)
			return true;
		}
		case 4: // mid-loop shot
		{
			NavAutoSteer(NavSpeedTarget());
			NavDbg(TEXT("drive4"));
			if (WorldRt.NavRoadS >= 620.f)
			{
				NavLogState(TEXT("mid-loop"));
				TakeShot(TEXT("ue-wc-nav-03-airport-loop.png"));
				NextStep(0.7f);
			}
			else { AutoWait = 0.f; }
			return true;
		}
		case 5: // drive to the POI + arrival shot
		{
			NavAutoSteer(NavSpeedTarget());
			NavDbg(TEXT("drive5"));
			if (NavRoute.RemainingM <= 10.f || (NavGuide.bArrive && NavGuide.NextDistM < 5.f))
			{
				AutoThrottle = 0.f; AutoBrake = 0.85f; AutoSteer = 0.f;
				TakeShot(TEXT("ue-wc-nav-04-arrival.png"));
				NextStep(1.2f);
			}
			else { AutoWait = 0.f; }
			return true;
		}
		case 6: // arrival summary + set up the live deviation/reroute test
		{
			AutoThrottle = 0.f; AutoBrake = 0.85f; AutoSteer = 0.f;
			const bool bRoadFound = Career.RoadsFound.Contains(TEXT("chongqing|cq_airport_loop"));
			NavLogState(TEXT("ARRIVED 空港物流园"));
			UE_LOG(LogTemp, Display, TEXT("[Nav][Auto] ARRIVAL SUMMARY: dest=%s travelled=%.0f/%.0fm reroutes=%d | NotifyRoad cq_airport_loop recorded=%d (1=expected) | explored %.2f/%.2f km (%d/%d edges)"),
				*NavRoute.DestName, NavRoute.TravelledM, NavRoute.TotalM, NavRerouteEvents, bRoadFound ? 1 : 0, ShanhaiNav::ExploredKmFound(), ShanhaiNav::ExploredKmTotal(), ShanhaiNav::ExploredEdgesFound(), ShanhaiNav::ExploredEdgesTotal());
			UE_LOG(LogTemp, Display, TEXT("[Nav][Auto] arrival guidance: text='%s' road='%s' nextDist=%.0fm remaining=%.0fm offRoute=%d arrived=%d"), *NavGuide.Text, *NavGuide.RoadName, NavGuide.NextDistM, NavGuide.RemainingM, Ui.NavOffRoute ? 1 : 0, Ui.NavArrived ? 1 : 0);
			// live deviation test: plan a route FROM THE ARTERY (S=21250 -> junc 21690 -> loop -> POI), start driving it, then
			// move the truck onto the loop at BS=300 (off the planned artery route by >100 m). UpdateProgress must detect the
			// off-route state (0.55 s hold) and Reroute from the new position: expected new route = 880 m straight up the loop.
			ClearNavigation();
			WorldPlaceTruck(21250.f, 1.85f, 0.f);
			const bool bDevOk = NavigateTo(TEXT("cq_airport_logistics"));
			RoutedTotalBefore = NavRoute.TotalM; DevReroutesBefore = NavRerouteEvents;
			UE_LOG(LogTemp, Display, TEXT("[Nav][Auto] deviation setup: route on the artery S=21250 -> 空港物流园 = %.0fm (%s), first '%s' in %.0fm; then jump the truck to the loop mouth BS=300 (off-route)"),
				NavRoute.TotalM, bDevOk ? TEXT("ok") : TEXT("FAILED"), *NavGuide.Text, NavGuide.NextDistM);
			NextStep(2.2f);
			return true;
		}
		case 7: // begin driving the artery route, then jump off it onto the loop at BS=300
		{
			NavAutoSteer(NavSpeedTarget());
			NavDbg(TEXT("drive7"));
			if (NavRoute.TravelledM >= 24.f)
			{
				WorldPlaceTruckOnBranch(TEXT("cq_airport_loop"), 300.f, 1.85f, 0.f);
				View = EShanhaiView::Chase; bCamInit = false;
				UE_LOG(LogTemp, Display, TEXT("[Nav][Auto] DEVIATION: truck moved onto the loop at BS=300 while the active route was on the artery (travelled %.0f/%.0fm); waiting for live off-route detection + reroute"), NavRoute.TravelledM, NavRoute.TotalM);
				NextStep(2.8f);
			}
			else { AutoWait = 0.f; }
			return true;
		}
		case 8: // live reroute should have fired during the wait
		{
			NavAutoSteer(NavSpeedTarget());
			if (NavRerouteEvents > DevReroutesBefore)
			{
				UE_LOG(LogTemp, Display, TEXT("[Nav][Auto] DEVIATION DETECTED + LIVE REROUTE #%d: truck on branch '%s' BS=%.0f | old route %.0fm -> new route %.0fm / %.0fs | next='%s' in %.0fm | remaining %.0fm"), NavRerouteEvents, *WorldRt.NavRoadId, WorldRt.NavRoadS, RoutedTotalBefore, NavRoute.TotalM, NavRoute.TotalTimeSec, *NavGuide.Text, NavGuide.NextDistM, NavRoute.RemainingM);
				NavLogState(TEXT("after reroute"));
				TakeShot(TEXT("ue-wc-nav-05-deviation-reroute.png"));
				NextStep(0.8f);
			}
			else { AutoWait = 0.f; }
			return true;
		}
		case 9: // follow the re-planned route along the loop to the POI
		{
			NavAutoSteer(NavSpeedTarget());
			NavDbg(TEXT("drive9"));
			if (!bShotRerouteMid && WorldRt.NavRoadS >= 620.f)
			{
				bShotRerouteMid = true;
				NavLogState(TEXT("rerouted loop"));
				TakeShot(TEXT("ue-wc-nav-06-reroute-loop.png"));
				AutoWait = 0.7f; // stay in this case: keep driving to the POI, then take shot 07 + advance
			}
			else if (NavRoute.RemainingM <= 10.f || (NavGuide.bArrive && NavGuide.NextDistM < 5.f))
			{
				AutoThrottle = 0.f; AutoBrake = 0.85f; AutoSteer = 0.f;
				TakeShot(TEXT("ue-wc-nav-07-reroute-arrival.png"));
				NextStep(1.2f);
			}
			else { AutoWait = 0.f; }
			return true;
		}
		case 10:
		{
			AutoThrottle = 0.f; AutoBrake = 0.85f; AutoSteer = 0.f;
			NavLogState(TEXT("REROUTE ARRIVED"));
			UE_LOG(LogTemp, Display, TEXT("[Nav][Auto] REROUTE SUMMARY: reroutes=%d travelled=%.0f/%.0fm remaining=%.0fm | route %.0fm -> %.0fm | branch roads discovered: airport=%d | explored=%.2fkm"),
				NavRerouteEvents, NavRoute.TravelledM, NavRoute.TotalM, NavRoute.RemainingM, RoutedTotalBefore, NavRoute.TotalM, Career.RoadsFound.Contains(TEXT("chongqing|cq_airport_loop")) ? 1 : 0, ShanhaiNav::ExploredKmFound());
			ClearNavigation();
			WorldPlaceTruck(8500.f, 1.85f, 0.f); View = EShanhaiView::Chase; bCamInit = false;
			NextStep(3.4f);
			return true;
		}
		// ---- elevation showcase (chase camera on the arterial profile: 长坡 / 山道高点 / 滨江低点 / 盘龙高架) ----
		case 11: { TakeShot(TEXT("ue-wc-elev-01-lizi-climb.png")); NextStep(0.6f); return true; }
		case 12: { WorldPlaceTruck(10390.f, 1.85f, 0.f); bCamInit = false; NextStep(3.4f); return true; }
		case 13: { TakeShot(TEXT("ue-wc-elev-02-lizi-crest.png")); NextStep(0.6f); return true; }
		case 14: { WorldPlaceTruck(14700.f, 1.85f, 0.f); bCamInit = false; NextStep(3.4f); return true; }
		case 15: { TakeShot(TEXT("ue-wc-elev-03-nanbin-river.png")); NextStep(0.6f); return true; }
		case 16: { WorldPlaceTruck(20700.f, 1.85f, 0.f); bCamInit = false; NextStep(3.4f); return true; }
		case 17:
		{
			TakeShot(TEXT("ue-wc-elev-04-panlong-high.png"));
			UE_LOG(LogTemp, Display, TEXT("[Nav][Auto] elevation samples: S=8500 z=%.1f | S=10390 z=%.1f | S=14700 z=%.1f | S=20700 z=%.1f m"), WorldElevationAtCompS(8500.f), WorldElevationAtCompS(10390.f), WorldElevationAtCompS(14700.f), WorldElevationAtCompS(20700.f));
			NextStep(0.6f);
			return true;
		}
		case 18: // multi-waypoint ordering from the hub (no drive: verifies planner + HUD route fields)
		{
			WorldPlaceTruck(46.f, 1.85f, 0.f); bCamInit = false;
			ClearNavigation();
			const bool bOk = NavigateToTargets({ TEXT("cq_jiujie_parking"), TEXT("cq_haitangxi_pier"), TEXT("cq_shapingba_oldstreet"), TEXT("cq_airport_logistics") }, true);
			FString Order;
			for (const FString& Nm : NavRoute.TargetNames) { Order += Nm + TEXT(" → "); }
			UE_LOG(LogTemp, Display, TEXT("[Nav][Auto] multi-waypoint (optimised order): %s | %s total %.0fm / %.0fs | legs=%d insts=%d | next='%s' in %.0fm"), bOk ? TEXT("ok") : TEXT("FAILED"), *Order, NavRoute.TotalM, NavRoute.TotalTimeSec, NavRoute.Legs.Num(), NavRoute.Insts.Num(), *NavGuide.Text, NavGuide.NextDistM);
			for (int32 i = 0; i < NavRoute.Insts.Num(); ++i)
			{
				const ShanhaiNav::FInstruction& I = NavRoute.Insts[i];
				UE_LOG(LogTemp, Display, TEXT("[Nav][Auto]   inst[%02d] @%5.0fm turn=%d '%s' leg=%d arrive=%d"), i, I.AtM, (int32)I.Turn, *I.Text, I.LegIndex, I.bArrive ? 1 : 0);
			}
			NextStep(3.2f);
			return true;
		}
		case 19:
		{
			TakeShot(TEXT("ue-wc-nav-08-multivisit-route.png"));
			NavLogState(TEXT("multi-waypoint"));
			NextStep(0.6f);
			return true;
		}
		default:
		{
			UE_LOG(LogTemp, Display, TEXT("[Nav][Auto] nav script complete: self-test + branch drive/arrival + live deviation/reroute + elevation + multi-waypoint done (NOTE: physical T-junction turn is a manual-test item; full-city PASS is asserted by the `chongqing` script)"));
			FPlatformMisc::RequestExit(false);
			return true;
		}
		}
	}

	// ---------------------------------------------------------------------------------------------------- first-person cockpit tour
	if (AutoName == TEXT("cockpit"))
	{
		const float Spots[3] = { 1600.f, 2350.f, 3900.f };
		const TCHAR* CockpitTags[3] = { TEXT("jfb-approach"), TEXT("jfb-centre"), TEXT("hongyadong-approach") };
		if (AutoStep == 0)
		{
			WorldMenuSel = 0;
			EnterWorldCity(TEXT("chongqing"));
			SetWeatherDebugClock(12 * 60, 0); // deterministic clear noon for the first-person framing reference shots
			View = EShanhaiView::First;
			bCamInit = false;
			bAutoDrive = false;
			WorldPlaceTruck(Spots[0], 1.85f, 0.f);
			NextStep(5.0f);
			return true;
		}
		if (AutoStep >= 1 && AutoStep <= 6)
		{
			const int32 K = (AutoStep - 1) / 2;
			if ((AutoStep - 1) % 2 == 0)
			{
				TakeShot(FString::Printf(TEXT("ue-wc-fp-%02d-%s.png"), K + 1, CockpitTags[K]));
				NextStep(0.8f);
			}
			else if (K + 1 < 3)
			{
				bAutoDrive = false;
				WorldPlaceTruck(Spots[K + 1], 1.85f, 0.f);
				NextStep(3.8f);
			}
			else { NextStep(0.2f); }
			return true;
		}
		if (AutoStep == 7) { UE_LOG(LogTemp, Display, TEXT("[World][Auto] cockpit tour complete: 3 first-person shots (partial zones; full-city PASS comes from chongqing script)")); ++AutoStep; return true; }
		FPlatformMisc::RequestExit(false);
		return true;
	}

	// ---------------------------------------------------------------------------------------------------- M5 truck / trailer visual tour
	// `truck` script: the three M5 trailer variants (box / reefer / flatbed) from the third-person close view at the same
	// spot, a no-trailer hide check, the default chase view, a slope (road-grade pitch) shot and a first-person cockpit
	// regression shot. Asserts: 3 trailer roots / 18 wheel pivots, only the current type visible, kingpin root at
	// road + 1.36 m, road-grade pitch, cockpit interior + live mirrors with the exterior hidden.
	// Screenshots: artifacts/ue/ue-truck-*.png.
	if (AutoName == TEXT("truck"))
	{
		static int32 TruckFail = 0;
		auto TypeUid = [this](const TCHAR* TypeId) -> FString
		{
			for (const FTrailerUnit& U : Career.TrailerUnits) { if (U.TypeId.Equals(TypeId, ESearchCase::IgnoreCase)) { return U.Uid; } }
			// The shared auto-script save may only contain the starting box trailer (other agents' runs rewrite it). For the
			// visual tour add an in-memory trailer unit of the requested type; auto scripts never persist on exit.
			FTrailerUnit U;
			U.Uid = FString::Printf(TEXT("tl_tour_%s"), TypeId);
			U.TypeId = TypeId;
			U.Plate = TEXT("渝A·T000");
			U.CityId = TEXT("chongqing");
			Career.TrailerUnits.Add(U);
			return U.Uid;
		};
		auto SetTrailerType = [this, &TypeUid](const TCHAR* TypeId) -> int32
		{
			Career.CurrentTrailer = TypeId ? TypeUid(TypeId) : FString();
			return ShanhaiCompany::CurrentTrailerType(Career);
		};
		auto SetTractorModel = [this](const TCHAR* ModelId) -> FString
		{
			for (const FTractorUnit& U : Career.TractorUnits) { if (U.ModelId.Equals(ModelId, ESearchCase::IgnoreCase)) { Career.CurrentTractor = U.Uid; return U.Uid; } }
			// Same as the trailers: add an in-memory tractor unit for a model the shared auto save does not own yet.
			FTractorUnit U;
			U.Uid = FString::Printf(TEXT("tr_tour_%s"), ModelId);
			U.ModelId = ModelId;
			U.Plate = TEXT("渝A·H000");
			U.CityId = TEXT("chongqing");
			Career.TractorUnits.Add(U);
			Career.CurrentTractor = U.Uid;
			return U.Uid;
		};
		auto LogPaint = [this](const TCHAR* Tag) -> bool
		{
			const FString Cur = ShanhaiCompany::CurrentTractorUid(Career);
			const FTractorUnit* TU = ShanhaiCompany::FindTractor(Career, Cur);
			const bool bOk = TractorPaintMID && TU && TractorPaintModel == TU->ModelId;
			UE_LOG(LogTemp, Display, TEXT("[Truck][Paint] %s: tractor=%s model=%s paintMID=%d appliedModel=%s => %s"),
				Tag, *Cur, TU ? *TU->ModelId : TEXT("-"), TractorPaintMID ? 1 : 0, *TractorPaintModel, bOk ? TEXT("PASS") : TEXT("FAIL"));
			if (!bOk) { ++TruckFail; }
			return bOk;
		};
		auto VisibleMeshes = [](USceneComponent* Root) -> int32
		{
			int32 N = 0;
			if (!Root || !Root->IsVisible()) { return 0; }
			TArray<USceneComponent*> Kids;
			Root->GetChildrenComponents(true, Kids);
			for (USceneComponent* K : Kids) { if (K && K->IsVisible()) { ++N; } }
			return N;
		};
		// The trailer root sits at the kingpin = truck pos - 1.05 m, so its "road" reference is the terrain under the HITCH
		// (not under the truck origin: on 重庆's grades that differs by ~1-2 cm, which tripped a 1.0 cm tolerance in run 1).
		auto HitchRoadZ = [this]() -> float
		{
			const FVector2D F(-FMath::Sin(Truck.Yaw), FMath::Cos(Truck.Yaw));
			const FVector2D Hitch = Truck.Pos + F * (-1.05f);
			return (TerrainHeight(Hitch.X, Hitch.Y) + 0.24f) * 100.f;
		};
		auto LogTrailerState = [this, &VisibleMeshes, &HitchRoadZ](const TCHAR* Tag)
		{
			const int32 TType = ShanhaiCompany::CurrentTrailerType(Career);
			const FString TName = (TType >= 0 && TType <= 2) ? FString(ShanhaiCompany::TrailerTypeId(TType)) : FString(TEXT("none"));
			FString Vis;
			for (int32 i = 0; i < TrailerRoots.Num(); ++i) { Vis += FString::Printf(TEXT("%s%d"), i ? TEXT("/") : TEXT(""), VisibleMeshes(TrailerRoots[i])); }
			const float RootZ = TrailerRoot ? TrailerRoot->GetComponentLocation().Z : 0.f;
			const float RoadZ = HitchRoadZ();
			UE_LOG(LogTemp, Display, TEXT("[Truck][State] %s: type=%s roots=%d wheels=%d visible=%s rootZ=%.1f hitchRoadZ=%.1f root-road=%.1f cm gradePitch=%.2f deg S=%.0f view=%d"),
				Tag, *TName, TrailerRoots.Num(), TrailerWheels.Num(), *Vis, RootZ, RoadZ, RootZ - RoadZ, FMath::RadiansToDegrees(TrailerGradeSmoothed), Truck.S, (int32)View);
			return TType;
		};
		auto CheckTrailer = [this, &LogTrailerState, &VisibleMeshes, &HitchRoadZ](const TCHAR* Tag, int32 ExpectType) -> bool
		{
			const int32 TType = ShanhaiCompany::CurrentTrailerType(Career);
			bool bOk = (TType == ExpectType);
			if (TrailerRoots.Num() == 3)
			{
				for (int32 i = 0; i < 3; ++i)
				{
					const int32 V = VisibleMeshes(TrailerRoots[i]);
					if (i == ExpectType) { bOk = bOk && V >= 20; } else { bOk = bOk && V == 0; }
				}
			}
			else
			{
				bOk = bOk && TrailerRoots.Num() == 1 && (ExpectType < 0 || VisibleMeshes(TrailerRoots[0]) >= 20);
			}
			const float RootZ = TrailerRoot ? TrailerRoot->GetComponentLocation().Z : 0.f;
			const float RoadZ = HitchRoadZ();
			if (ExpectType >= 0) { bOk = bOk && FMath::Abs((RootZ - RoadZ) - 136.f) <= 0.6f; } // kingpin root = hitch road + 1.36 m (+ idle wobble <= 0.06 cm)
			LogTrailerState(Tag);
			UE_LOG(LogTemp, Display, TEXT("[Truck][Assert] %s => %s (expected type=%d roots=%d)"), Tag, bOk ? TEXT("PASS") : TEXT("FAIL"), ExpectType, TrailerRoots.Num());
			if (!bOk) { ++TruckFail; }
			return bOk;
		};

		if (AutoStep == 0)
		{
			TruckFail = 0;
			WorldMenuSel = 0;
			EnterWorldCity(TEXT("chongqing"));
			bAutoDrive = false;
			View = EShanhaiView::Close; // third-person rear-quarter: the only third-person view that frames the trailer
			bCamInit = false;
			SetWeatherDebugClock(12 * 60, 0); // noon, clear: neutral light for the livery shots
			WorldPlaceTruck(1600.f, 1.85f, 0.f);
			const int32 T = SetTrailerType(TEXT("box"));
			UE_LOG(LogTemp, Display, TEXT("[Truck][Auto] init: type=%d roots=%d wheels=%d (expect 3 roots / 18 pivots when the M5 groups are imported; 1/6 = legacy fallback)"), T, TrailerRoots.Num(), TrailerWheels.Num());
			UE_LOG(LogTemp, Display, TEXT("[Truck][Auto] tractor: shacmanGroup=%d tractorWheelPivots=%d (expect 4 pivots with Shacman, 6 with the legacy tractor)"),
				ShanhaiAssets::GetMeshPaths(TEXT("truck/tractor_shacman")).Num() > 0 ? 1 : 0, TruckWheels.Num());
			NextStep(7.0f);
			return true;
		}
		if (AutoStep == 1)
		{
			CheckTrailer(TEXT("box close"), 0);
			const bool bShacman = ShanhaiAssets::GetMeshPaths(TEXT("truck/tractor_shacman")).Num() > 0;
			const int32 ExtVis = VisibleMeshes(TruckExtGroup);
			// merged Shacman: 4 body comps + 4 wheel mesh comps + 4 pivots = 12 visible; legacy tractor: 18 + 6 + 6 = 30.
			const bool bExtOk = bShacman ? (ExtVis >= 10 && ExtVis <= 16 && TruckWheels.Num() == 4) : (ExtVis >= 25 && TruckWheels.Num() == 6);
			UE_LOG(LogTemp, Display, TEXT("[Truck][Assert] tractor exterior: shacman=%d visibleComps=%d wheelPivots=%d => %s"),
				bShacman ? 1 : 0, ExtVis, TruckWheels.Num(), bExtOk ? TEXT("PASS") : TEXT("FAIL"));
			if (!bExtOk) { ++TruckFail; }
			TakeShot(TEXT("ue-truck-01-box-3p-close.png"));
			NextStep(0.9f);
			return true;
		}
		if (AutoStep == 2) { SetTrailerType(TEXT("reefer")); NextStep(1.3f); return true; }
		if (AutoStep == 3) { CheckTrailer(TEXT("reefer close"), 1); TakeShot(TEXT("ue-truck-02-reefer-3p-close.png")); NextStep(0.9f); return true; }
		if (AutoStep == 4) { SetTrailerType(TEXT("flatbed")); NextStep(1.3f); return true; }
		if (AutoStep == 5) { CheckTrailer(TEXT("flatbed close"), 2); TakeShot(TEXT("ue-truck-03-flatbed-3p-close.png")); NextStep(0.9f); return true; }
		if (AutoStep == 6) { SetTrailerType(nullptr); NextStep(1.3f); return true; }
		if (AutoStep == 7)
		{
			CheckTrailer(TEXT("no trailer"), -1);
			TakeShot(TEXT("ue-truck-04-notrailer-3p-close.png"));
			NextStep(0.9f);
			return true;
		}
		if (AutoStep == 8)
		{
			SetTrailerType(TEXT("box"));
			SetTractorModel(TEXT("sh_light"));
			NextStep(1.2f);
			return true;
		}
		if (AutoStep == 9) { LogPaint(TEXT("sh_light")); TakeShot(TEXT("ue-truck-08-paint-sh_light.png")); NextStep(0.9f); return true; }
		if (AutoStep == 10) { SetTractorModel(TEXT("sh_mid")); NextStep(1.1f); return true; }
		if (AutoStep == 11) { LogPaint(TEXT("sh_mid")); TakeShot(TEXT("ue-truck-09-paint-sh_mid.png")); NextStep(0.9f); return true; }
		if (AutoStep == 12) { SetTractorModel(TEXT("sh_eco")); NextStep(1.1f); return true; }
		if (AutoStep == 13) { LogPaint(TEXT("sh_eco")); TakeShot(TEXT("ue-truck-10-paint-sh_eco.png")); NextStep(0.9f); return true; }
		if (AutoStep == 14) { SetTractorModel(TEXT("sh_heavy")); NextStep(1.1f); return true; }
		if (AutoStep == 15) { LogPaint(TEXT("sh_heavy")); TakeShot(TEXT("ue-truck-11-paint-sh_heavy.png")); NextStep(0.9f); return true; }
		if (AutoStep == 16)
		{
			SetTractorModel(TEXT("sh_light"));
			View = EShanhaiView::Chase; bCamInit = false; // default third-person whole-rig chase view (M5)
			NextStep(2.4f);
			return true;
		}
		if (AutoStep == 17)
		{
			CheckTrailer(TEXT("box chase (default view)"), 0);
			TakeShot(TEXT("ue-truck-05-box-3p-chase.png"));
			NextStep(0.9f);
			return true;
		}
		if (AutoStep == 18)
		{
			View = EShanhaiView::Close; bCamInit = false;
			WorldPlaceTruck(9200.f, 1.85f, 0.f); // ~3.0% climb on the 李子坝 grade (9000→9400: 38→50 m): the trailer must pitch with the road
			NextStep(4.8f);
			return true;
		}
		if (AutoStep == 19)
		{
			CheckTrailer(TEXT("box slope ~3.0%"), 0);
			const float PitchDeg = FMath::RadiansToDegrees(TrailerGradeSmoothed);
			const bool bPitch = FMath::Abs(PitchDeg) > 0.8f;
			UE_LOG(LogTemp, Display, TEXT("[Truck][Assert] road-grade trailer pitch at S=9200: %.2f deg => %s"), PitchDeg, bPitch ? TEXT("PASS") : TEXT("FAIL"));
			if (!bPitch) { ++TruckFail; }
			TakeShot(TEXT("ue-truck-06-box-slope-3p-close.png"));
			NextStep(0.9f);
			return true;
		}
		if (AutoStep == 20)
		{
			View = EShanhaiView::First; bCamInit = false;
			NextStep(4.4f);
			return true;
		}
		if (AutoStep == 21)
		{
			LogTrailerState(TEXT("cockpit first-person"));
			const bool bInt = TruckIntGroup && TruckIntGroup->IsVisible();
			const bool bExtHidden = !TruckExtGroup || !TruckExtGroup->IsVisible();
			const bool bMirrors = MirrorPods && MirrorPods->IsVisible();
			USceneComponent* ActiveTrailer = TrailerRoots.Num() > 0 ? TrailerRoots[0] : TrailerRoot;
			const bool bTrailer = TrailerRoot && TrailerRoot->IsVisible() && VisibleMeshes(ActiveTrailer) >= 20;
			const bool bOk = bInt && bExtHidden && bMirrors && bTrailer;
			UE_LOG(LogTemp, Display, TEXT("[Truck][Assert] cockpit regression: interior=%d exteriorHidden=%d mirrorPods=%d trailerVisibleInMirrors=%d => %s"),
				bInt ? 1 : 0, bExtHidden ? 1 : 0, bMirrors ? 1 : 0, bTrailer ? 1 : 0, bOk ? TEXT("PASS") : TEXT("FAIL"));
			if (!bOk) { ++TruckFail; }
			TakeShot(TEXT("ue-truck-07-cockpit-first.png"));
			NextStep(0.9f);
			return true;
		}
		if (AutoStep == 22)
		{
			UE_LOG(LogTemp, Display, TEXT("[Truck][Assert] ALL %s (failures=%d) | trailer roots=%d wheel pivots=%d"), TruckFail == 0 ? TEXT("PASS") : TEXT("FAIL"), TruckFail, TrailerRoots.Num(), TrailerWheels.Num());
			NextStep(0.4f);
			return true;
		}
		if (AutoStep == 23) { FPlatformMisc::RequestExit(false); return true; }
		return true;
	}

	// ---------------------------------------------------------------------------------------------------- world
	if (AutoName == TEXT("world"))
	{
		switch (AutoStep)
		{
		case 0:
			WorldMenuSel = 0; WorldMenuHover = 0; WorldMenuHoverSide = -1; WorldMenuHoverRoute = -1;
			NextStep(2.6f);
			break;
		case 1:
			TakeShot(TEXT("ue-wc-01-menu-chongqing.png"));
			NextStep(0.9f);
			break;
		case 2:
			WorldMenuHover = -1; WorldMenuSel = 1;
			NextStep(0.9f);
			break;
		case 3:
			TakeShot(TEXT("ue-wc-02-menu-xian.png"));
			NextStep(0.8f);
			break;
		case 4:
			WorldMenuSel = 0; WorldMenuHoverRoute = 0;
			NextStep(0.8f);
			break;
		case 5:
			TakeShot(TEXT("ue-wc-03-menu-routes.png"));
			NextStep(0.6f);
			break;
		// ---- 重庆 city entry (reuses the menu backdrop, switches to the recipe mood)
		case 6:
			WorldMenuHoverRoute = -1; WorldMenuHover = -1;
			EnterWorldCity(TEXT("chongqing"));
			bAutoDrive = false; WorldPlaceTruck(GWorldSpots.Get(TEXT("chongqing"), TEXT("cq_jiefangbei"), 118.f), 1.85f, 0.f);
			NextStep(5.2f); // let the start toast fade + landmark textures stream before the screenshot
			break;
		case 7:
			TakeShot(TEXT("ue-wc-04-chongqing-jiefangbei.png"));
			NextStep(0.8f);
			break;
		case 8:
			WorldPlaceTruck(GWorldSpots.Get(TEXT("chongqing"), TEXT("cq_hongyadong"), 566.f), 1.85f, 0.f);
			NextStep(4.6f);
			break;
		case 9:
			TakeShot(TEXT("ue-wc-05-chongqing-hongyadong.png"));
			NextStep(0.8f);
			break;
		// ---- 西安 entry
		case 10:
			WorldMenuSel = 1;
			EnterWorldCity(TEXT("xian"));
			bAutoDrive = false; WorldPlaceTruck(GWorldSpots.Get(TEXT("xian"), TEXT("xa_yongningmen"), 112.f), 1.85f, 0.f);
			NextStep(5.2f);
			break;
		case 11:
			TakeShot(TEXT("ue-wc-06-xian-yongningmen.png"));
			NextStep(0.8f);
			break;
		case 12:
			WorldPlaceTruck(GWorldSpots.Get(TEXT("xian"), TEXT("xa_dayanta"), 870.f), 1.85f, 0.f);
			NextStep(4.6f);
			break;
		case 13:
			TakeShot(TEXT("ue-wc-07-xian-dayanta.png"));
			NextStep(0.8f);
			break;
		// ---- 成都 entry
		case 14:
			WorldMenuSel = 2;
			EnterWorldCity(TEXT("chengdu"));
			bAutoDrive = false; WorldPlaceTruck(GWorldSpots.Get(TEXT("chengdu"), TEXT("cd_kuanzhai"), 566.f), 1.85f, 0.f);
			NextStep(5.2f);
			break;
		case 15:
			TakeShot(TEXT("ue-wc-08-chengdu-kuanzhai.png"));
			NextStep(0.8f);
			break;
		case 16:
			WorldPlaceTruck(GWorldSpots.Get(TEXT("chengdu"), TEXT("cd_chunxi"), 1074.f), 1.85f, 0.f);
			NextStep(4.6f);
			break;
		case 17:
			TakeShot(TEXT("ue-wc-09-chengdu-chunxi.png"));
			NextStep(0.8f);
			break;
		// ---- 渝陕 corridor prototype
		case 18:
			EnterWorldCorridor(TEXT("chongqing_xian"));
			bAutoDrive = false; WorldPlaceTruck(CorrFeatureS(CorYX, TEXT("bridge"), 45.f, 2185.f), 2.15f, 0.f);
			View = EShanhaiView::Close; // side-rear 3/4 over the bridge parapet: deck, piers and river below
			bCamInit = false;
			NextStep(4.6f);
			break;
		case 19:
			TakeShot(TEXT("ue-wc-10-corridor-bridge.png"));
			NextStep(0.8f);
			break;
		case 20:
			View = EShanhaiView::Chase; bCamInit = false;
			WorldPlaceTruck(CorrFeatureS(CorYX, TEXT("tunnel"), 0.f, 1390.f), 2.15f, 0.f);
			NextStep(2.6f);
			break;
		case 21:
			TakeShot(TEXT("ue-wc-11-corridor-tunnel.png"));
			NextStep(0.8f);
			break;
		case 22:
			WorldPlaceTruck(CorrFeatureS(CorYX, TEXT("landmark"), 100.f, 3652.f), 2.15f, 0.f);
			NextStep(3.6f);
			break;
		case 23:
			TakeShot(TEXT("ue-wc-12-corridor-lintong.png"));
			NextStep(0.8f);
			break;
		// ---- seamless journey 重庆 → 西安: teleport near the portal, drive across the zone boundary in real time
		case 24:
		{
			EnterWorldJourney(TEXT("chongqing"), TEXT("xian"));
			WorldAutoT = 0.f;
			bAutoDrive = false;
			// city A ends where the corridor zone starts; city B starts where it ends (works for any district / segment count)
			float CityAEnd = TruckRoute.Length, CityBStart = 0.f; int32 NCityZonesA = 0;
			for (const FShanhaiActiveZone& Z : WorldRt.Zones) { if (Z.Kind == TEXT("corridor")) { CityAEnd = Z.S0; CityBStart = Z.S1; break; } if (Z.Kind == TEXT("city")) { ++NCityZonesA; } }
			UE_LOG(LogTemp, Display, TEXT("[World][Auto] journey zones=%d cityA=%d districts (ends S=%.1f) cityB starts S=%.1f len=%.1f"), WorldRt.Zones.Num(), NCityZonesA, CityAEnd, CityBStart, TruckRoute.Length);
			WorldPlaceTruck(CityAEnd - 80.f, 1.85f, 10.f);
			bAutoDrive = true;
			NextStep(3.0f);
			break;
		}
		case 25:
			TakeShot(TEXT("ue-wc-13-journey-leaving-chongqing.png"));
			NextStep(0.5f);
			break;
		case 26:
		{
			// keep driving until the truck is well inside the corridor zone (CQ zone unloaded) — hard cap 45 s
			float CityAEndNow = TruckRoute.Length;
			for (const FShanhaiActiveZone& Z : WorldRt.Zones) { if (Z.Kind == TEXT("corridor")) { CityAEndNow = Z.S0; break; } }
			if (Truck.S < CityAEndNow + 175.f && WorldAutoT < 45.f)
			{
				WorldAutoT += 0.3f;
				AutoWait = 0.3f;
				break; // same step again
			}
			UE_LOG(LogTemp, Display, TEXT("[World][Auto] journey boundary crossed: S=%.1f (city zone ends %.1f) activeZones=%d"), Truck.S, CityAEndNow, CountBuiltWorldZones());
			WorldAutoT = 0.f;
			TakeShot(TEXT("ue-wc-14-journey-on-corridor.png"));
			NextStep(2.8f);
			break;
		}
		case 27:
			// continue the same session: jump to the 西安 portal side and drive into the city (XA zones pre-build)
			bAutoDrive = true;
			{
				float CityBStartNow = 0.f;
				for (const FShanhaiActiveZone& Z : WorldRt.Zones) { if (Z.Kind == TEXT("corridor")) { CityBStartNow = Z.S1; break; } }
				UE_LOG(LogTemp, Display, TEXT("[World][Auto] jump to destination portal S=%.1f activeZones=%d"), CityBStartNow + 30.f, CountBuiltWorldZones());
				WorldPlaceTruck(CityBStartNow + 30.f, 1.85f, 12.f);
			}
			NextStep(3.4f);
			break;
		case 28:
			TakeShot(TEXT("ue-wc-15-journey-xian-arrival.png"));
			NextStep(0.8f);
			break;
		default:
			bAutoDrive = false;
			WorldLogCityAssert(*this, TEXT("chongqing"));
			WorldLogCityAssert(*this, TEXT("xian"));
			WorldLogCityAssert(*this, TEXT("chengdu"));
			WorldLogCorridorAssert(*this);
			FPlatformMisc::RequestExit(false);
			break;
		}
		return true;
	}

	// ---------------------------------------------------------------------------------------------------- city tours (data-driven)
	if (AutoName == TEXT("chongqing") || AutoName == TEXT("xian") || AutoName == TEXT("chengdu"))
	{
		const TArray<FWorldAutoSpot>& Spots = GetCityTourSpots(AutoName);
		const int32 N = Spots.Num();
		if (N == 0) { FPlatformMisc::RequestExit(false); return true; }
		if (AutoStep == 0)
		{
			WorldMenuSel = (AutoName == TEXT("xian")) ? 1 : ((AutoName == TEXT("chengdu")) ? 2 : 0);
			EnterWorldCity(AutoName);
			bAutoDrive = false;
			if (!Spots[0].BranchId.IsEmpty()) { WorldPlaceTruckOnBranch(Spots[0].BranchId, Spots[0].BranchS, 1.85f, 0.f); }
			else { WorldPlaceTruck(Spots[0].S, 1.85f, 0.f); }
			FString Plan;
			for (const FWorldAutoSpot& Sp : Spots) { Plan += FString::Printf(TEXT(" %s@%.0f"), *Sp.Tag, Sp.S); }
			UE_LOG(LogTemp, Display, TEXT("[World][Auto] city tour %s: %d data-driven spots:%s"), *AutoName, N, *Plan);
			NextStep(Spots[0].Settle + 0.6f);
			return true;
		}
		const int32 K = (AutoStep - 1) / 2;
		if (K >= N)
		{
			if (AutoStep == 1 + 2 * N) { WorldLogCityAssert(*this, AutoName); ++AutoStep; }
			else if (AutoStep == 2 + 2 * N) { FPlatformMisc::RequestExit(false); }
			return true;
		}
		if ((AutoStep - 1) % 2 == 0)
		{
			TakeShot(FString::Printf(TEXT("ue-wc-%s-%02d-%s.png"), *AutoName, K + 1, *Spots[K].Tag));
			NextStep(0.7f);
		}
		else if (K + 1 < N)
		{
			bAutoDrive = false;
			if (!Spots[K + 1].BranchId.IsEmpty()) { WorldPlaceTruckOnBranch(Spots[K + 1].BranchId, Spots[K + 1].BranchS, 1.85f, 0.f); }
			else { WorldPlaceTruck(Spots[K + 1].S, 1.85f, 0.f); }
			NextStep(Spots[K + 1].Settle);
		}
		else
		{
			NextStep(0.2f); // last shot done -> let K >= N print the assertion and exit
		}
		return true;
	}

	// ---------------------------------------------------------------------------------------------------- corridor tour (data-driven)
	if (AutoName == TEXT("corridor"))
	{
		// Spots come from every corridor's Features: service area (S0+70), tunnel (mid), bridge (mid+20), gantry (S0+8),
		// landmark (S0-12). Works for the P1 prototype (渝陕 4.6 km) and XL-A corridors (15-25 km, multiple zones/features).
		struct FCorSpot { FString Zone; FString Tag; float S = 0.f; float Settle = 3.0f; };
		static TArray<FCorSpot> Spots;
		static bool bSpotsBuilt = false;
		if (!bSpotsBuilt)
		{
			bSpotsBuilt = true;
			for (const FShanhaiCorridorRecipe& K : ShanhaiWorld::Corridors())
			{
				const float Len = ShanhaiWorld::RoadLength(K.Roads[0]);
				for (const FShanhaiCorridorFeatureDef& F : K.Features)
				{
					float S = 0.f, Settle = 3.0f;
					if (F.Kind == TEXT("service")) { S = F.S0 + 70.f; Settle = 5.0f; }
					else if (F.Kind == TEXT("tunnel")) { S = 0.5f * (F.S0 + F.S1); Settle = 3.0f; }
					else if (F.Kind == TEXT("bridge")) { S = 0.5f * (F.S0 + F.S1) + 20.f; Settle = 3.6f; }
					else if (F.Kind == TEXT("gantry")) { S = F.S0 + 8.f; Settle = 2.8f; }
					else if (F.Kind == TEXT("landmark")) { S = F.S0 - 12.f; Settle = 5.0f; }
					else { continue; }
					FCorSpot& N = Spots.AddDefaulted_GetRef();
					N.Zone = K.Id; N.Tag = F.Slug.IsEmpty() ? F.Kind : F.Slug; N.S = FMath::Clamp(S, 20.f, FMath::Max(24.f, Len - 60.f)); N.Settle = Settle;
				}
			}
			FString Plan;
			for (const FCorSpot& Sp : Spots) { Plan += FString::Printf(TEXT(" %s@%.0f"), *Sp.Tag, Sp.S); }
			UE_LOG(LogTemp, Display, TEXT("[World][Auto] corridor tour: %d data-driven spots:%s"), Spots.Num(), *Plan);
		}
		const int32 N = Spots.Num();
		if (N == 0) { FPlatformMisc::RequestExit(false); return true; }
		if (AutoStep == 0)
		{
			EnterWorldCorridor(Spots[0].Zone);
			bAutoDrive = false;
			WorldPlaceTruck(Spots[0].S, 2.15f, 0.f);
			NextStep(Spots[0].Settle + 0.6f);
			return true;
		}
		const int32 K = (AutoStep - 1) / 2;
		if (K >= N)
		{
			if (AutoStep == 1 + 2 * N) { WorldLogCorridorAssert(*this); ++AutoStep; }
			else if (AutoStep == 2 + 2 * N) { FPlatformMisc::RequestExit(false); }
			return true;
		}
		if ((AutoStep - 1) % 2 == 0)
		{
			TakeShot(FString::Printf(TEXT("ue-wc-corridor-%02d-%s.png"), K + 1, *Spots[K].Tag));
			NextStep(0.7f);
		}
		else
		{
			if (K + 1 < N && Spots[K + 1].Zone != Spots[K].Zone)
			{
				EnterWorldCorridor(Spots[K + 1].Zone);
				bAutoDrive = false;
				WorldPlaceTruck(Spots[K + 1].S, 2.15f, 0.f);
				NextStep(FMath::Max(3.6f, Spots[K + 1].Settle));
			}
			else
			{
				if (K + 1 < N) { bAutoDrive = false; WorldPlaceTruck(Spots[K + 1].S, 2.15f, 0.f); NextStep(Spots[K + 1].Settle); }
				else { NextStep(0.2f); }
			}
		}
		return true;
	}

	return false;
}
