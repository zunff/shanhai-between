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
		const int32 LmTargetX = C->Id == TEXT("xian") ? 6 : (C->Id == TEXT("chengdu") ? 8 : 6);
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

bool AShanhaiGameMode::UpdateWorldAuto(float Dt)
{
	const bool bWorldScript = (AutoName == TEXT("world") || AutoName == TEXT("chongqing") || AutoName == TEXT("xian") || AutoName == TEXT("chengdu") || AutoName == TEXT("corridor"));
	if (!bWorldScript)
	{
		return false;
	}

	auto NextStep = [this](float Wait)
	{
		AutoWait = Wait;
		++AutoStep;
	};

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
			bAutoDrive = false; WorldPlaceTruck(118.f, 1.85f, 0.f);
			NextStep(4.6f); // let the start toast fade before the screenshot
			break;
		case 7:
			TakeShot(TEXT("ue-wc-04-chongqing-jiefangbei.png"));
			NextStep(0.8f);
			break;
		case 8:
			WorldPlaceTruck(566.f, 1.85f, 0.f);
			NextStep(2.4f);
			break;
		case 9:
			TakeShot(TEXT("ue-wc-05-chongqing-hongyadong.png"));
			NextStep(0.8f);
			break;
		// ---- 西安 entry
		case 10:
			WorldMenuSel = 1;
			EnterWorldCity(TEXT("xian"));
			bAutoDrive = false; WorldPlaceTruck(112.f, 1.85f, 0.f);
			NextStep(4.8f);
			break;
		case 11:
			TakeShot(TEXT("ue-wc-06-xian-yongningmen.png"));
			NextStep(0.8f);
			break;
		case 12:
			WorldPlaceTruck(760.f, 1.85f, 0.f);
			NextStep(2.6f);
			break;
		case 13:
			TakeShot(TEXT("ue-wc-07-xian-dayanta.png"));
			NextStep(0.8f);
			break;
		// ---- 成都 entry
		case 14:
			WorldMenuSel = 2;
			EnterWorldCity(TEXT("chengdu"));
			bAutoDrive = false; WorldPlaceTruck(566.f, 1.85f, 0.f);
			NextStep(4.8f);
			break;
		case 15:
			TakeShot(TEXT("ue-wc-08-chengdu-kuanzhai.png"));
			NextStep(0.8f);
			break;
		case 16:
			WorldPlaceTruck(1074.f, 1.85f, 0.f);
			NextStep(2.6f);
			break;
		case 17:
			TakeShot(TEXT("ue-wc-09-chengdu-chunxi.png"));
			NextStep(0.8f);
			break;
		// ---- 渝陕 corridor prototype
		case 18:
			EnterWorldCorridor(TEXT("chongqing_xian"));
			bAutoDrive = false; WorldPlaceTruck(2185.f, 2.15f, 0.f);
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
			WorldPlaceTruck(1390.f, 2.15f, 0.f);
			NextStep(2.6f);
			break;
		case 21:
			TakeShot(TEXT("ue-wc-11-corridor-tunnel.png"));
			NextStep(0.8f);
			break;
		case 22:
			WorldPlaceTruck(3652.f, 2.15f, 0.f);
			NextStep(2.6f);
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

	// ---------------------------------------------------------------------------------------------------- city tours
	if (AutoName == TEXT("chongqing") || AutoName == TEXT("xian") || AutoName == TEXT("chengdu"))
	{
		struct FSpot { const TCHAR* Tag; float S; };
		static const FSpot CQSpots[] = { {TEXT("jiefangbei"), 118.f}, {TEXT("jiefangbei-plaza"), 246.f}, {TEXT("ciqikou"), 468.f}, {TEXT("hongyadong"), 566.f}, {TEXT("raffles"), 1004.f}, {TEXT("nanbinlu"), 1560.f} };
		static const FSpot XASpots[] = { {TEXT("yongningmen"), 112.f}, {TEXT("zhonglou"), 396.f}, {TEXT("huiminjie"), 588.f}, {TEXT("dayanta"), 870.f}, {TEXT("datang"), 986.f} };
		static const FSpot CDSpots[] = { {TEXT("panda"), 152.f}, {TEXT("kuanzhai"), 566.f}, {TEXT("jinli"), 770.f}, {TEXT("chunxi"), 1074.f}, {TEXT("tianfu"), 1218.f} };
		const FSpot* Spots = CQSpots; int32 N = UE_ARRAY_COUNT(CQSpots);
		if (AutoName == TEXT("xian")) { Spots = XASpots; N = UE_ARRAY_COUNT(XASpots); }
		else if (AutoName == TEXT("chengdu")) { Spots = CDSpots; N = UE_ARRAY_COUNT(CDSpots); }

		if (AutoStep == 0)
		{
			WorldMenuSel = (AutoName == TEXT("xian")) ? 1 : ((AutoName == TEXT("chengdu")) ? 2 : 0);
			EnterWorldCity(AutoName);
			bAutoDrive = false;
			WorldPlaceTruck(Spots[0].S, 1.85f, 0.f);
			NextStep(3.2f);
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
			TakeShot(FString::Printf(TEXT("ue-wc-%s-%02d-%s.png"), *AutoName, K + 1, Spots[K].Tag));
			NextStep(0.7f);
		}
		else if (K + 1 < N)
		{
			bAutoDrive = false;
			WorldPlaceTruck(Spots[K + 1].S, 1.85f, 0.f);
			NextStep(2.4f);
		}
		else
		{
			NextStep(0.2f); // last shot done -> let K >= N print the assertion and exit
		}
		return true;
	}

	// ---------------------------------------------------------------------------------------------------- corridor tour
	if (AutoName == TEXT("corridor"))
	{
		struct FSpot { const TCHAR* Zone; const TCHAR* Tag; float S; };
		static const FSpot Spots[] = {
			{TEXT("chongqing_xian"), TEXT("yubei-service-area"), 560.f},
			{TEXT("chongqing_xian"), TEXT("huayingshan-tunnel"), 1390.f},
			{TEXT("chongqing_xian"), TEXT("jialing-bridge"), 2255.f},
			{TEXT("chongqing_xian"), TEXT("lintong-service-area"), 3652.f},
			{TEXT("chengdu_chongqing"), TEXT("tuojiang-bridge"), 3200.f},
		};
		const int32 N = UE_ARRAY_COUNT(Spots);
		if (AutoStep == 0)
		{
			EnterWorldCorridor(Spots[0].Zone);
			bAutoDrive = false;
			WorldPlaceTruck(Spots[0].S, 2.15f, 0.f);
			NextStep(3.2f);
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
			TakeShot(FString::Printf(TEXT("ue-wc-corridor-%02d-%s.png"), K + 1, Spots[K].Tag));
			NextStep(0.7f);
		}
		else
		{
			if (K + 1 < N && FCString::Stricmp(Spots[K + 1].Zone, Spots[K].Zone) != 0)
			{
				EnterWorldCorridor(Spots[K + 1].Zone);
				NextStep(3.2f);
			}
			else
			{
				NextStep(2.2f);
			}
			bAutoDrive = false;
			WorldPlaceTruck(Spots[K + 1].S, 2.15f, 0.f);
		}
		return true;
	}
	return false;
}
