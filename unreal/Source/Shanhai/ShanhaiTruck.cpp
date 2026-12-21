// Copyright (c) 2026 Shanhai Between. All Rights Reserved.
// Highway chapter: terrain + winding road, sunset hero truck, driving model and camera rigs.

#include "ShanhaiGameMode.h"
#include "ShanhaiAssets.h"
#include "ShanhaiMesh.h"
#include "ShanhaiVehicles.h"

#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Engine/World.h"
#include "ProceduralMeshComponent.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInterface.h"
#include "ProceduralMeshComponent.h"

namespace
{
	const FLinearColor Amber = FLinearColor::FromSRGBColor(FColor(255, 158, 78));
	float SS(float A, float B, float X)
	{
		const float T = FMath::Clamp((X - A) / (B - A), 0.f, 1.f);
		return T * T * (3.f - 2.f * T);
	}
}

float AShanhaiGameMode::TerrainHeight(float X, float Z) const
{
	if (bCityScene)
	{
		return 0.f; // M2.3 山海城: flat urban terrain (road surface z=0, sidewalks at +0.17 m)
	}
	float H = 2.25f + 1.05f * FMath::Sin(X * 0.009f) * FMath::Cos(Z * 0.007f) + 0.62f * FMath::Sin((X + Z) * 0.011f) + 0.42f * FMath::Sin(Z * 0.019f + 1.3f);
	const float West = SS(-30.f, -440.f, X);
	H += West * West * 22.f * (0.55f + 0.45f * FMath::Sin(Z * 0.004f + X * 0.002f));
	const float Far = SS(-260.f, -840.f, X);
	H += Far * 44.f * (0.6f + 0.4f * FMath::Sin(Z * 0.0033f + 1.2f));
	const float North = SS(-980.f, -1500.f, Z);
	H += North * 30.f * (0.65f + 0.35f * FMath::Sin(X * 0.005f + 0.7f));
	const float Coast = 86.f + 18.f * FMath::Sin(Z * 0.004f + 0.4f) + 7.f * FMath::Sin(Z * 0.011f);
	// M2.2 coastal scene: the shoreline drops into the sea right beside the seaward guardrail (ramp starts 10 m inland
	// of the nominal coast, reaches -6.2 m 6 m offshore), so the ocean is visibly alongside the road.
	const float Sea = bCoastalScene ? SS(0.f, 16.f, X - (Coast - 10.f)) : SS(0.f, 52.f, X - Coast);
	H = FMath::Lerp(H, -6.2f, Sea);
	return H;
}

void AShanhaiGameMode::BuildTruckWorld()
{
	if (bWorldMode)
	{
		// M4: the route + zones of a world session are composed by ShanhaiWorldGen.cpp; here we only add the truck rig,
		// cockpit, mirrors and AI traffic on top of the already-built world zones.
		BuildWorldTruckAndTraffic();
		return;
	}
	// Two roads between the same two yards: the original winding mountain trunk road, or the sweeping
	// "山海高速" expressway (highway scene). Both share the same terrain, depots, truck, cameras and bay logic.
	static const FVector2D Ctrl[] = {
		{0,96},{0,36},{0,-34},{-6,-104},{-32,-170},{-80,-225},{-142,-262},{-206,-300},{-250,-360},{-260,-430},{-230,-495},
		{-170,-535},{-95,-555},{-25,-590},{18,-650},{28,-720},{2,-790},{-52,-835},{-122,-852},{-188,-885},{-226,-945},{-250,-1025}
	};
	static const FVector2D CtrlHw[] = {
		{0,104},{-4,40},{-18,-30},{-46,-102},{-92,-168},{-150,-228},{-204,-300},{-236,-388},{-240,-482},{-218,-572},
		{-170,-648},{-110,-712},{-48,-778},{10,-850},{36,-936},{24,-1020},{-34,-1074},{-112,-1092},{-190,-1100}
	};
	// M2.2 coastal road: hugs the shoreline (sea to the east = left side when heading south), land & yards on the right.
	static const FVector2D CtrlCoast[] = {
		{86,100},{82,50},{74,-20},{66,-90},{60,-170},{58,-250},{60,-330},{59,-410},{56,-490},{52,-570},{50,-650},{54,-720},{58,-790}
	};
	// M2.3 山海城 boulevard: 中心大道 swings right into 滨江大道 and runs along the riverfront (~925 m).
	static const FVector2D CtrlCity[] = {
		{0,95},{0,57},{0,19},{3,-19},{12.2,-57},{27.4,-93.5},{48.6,-128.4},{74.5,-160.4},{104.9,-189.2},{139.8,-213.6},
		{177.8,-233.3},{218.9,-248.5},{261.4,-259.2},{305.5,-265.2},{349.6,-266.8},{393.7,-263.7},{437.8,-257.6},{481.8,-250},
		{525.9,-242.4},{570,-236.4},{612.6,-233.3},{653.6,-231.8},{693.1,-234.8}
	};
	TArray<FVector2D> CtrlPts;
	if (bCityScene)
	{
		for (const FVector2D& P : CtrlCity) CtrlPts.Add(P);
	}
	else if (bCoastalScene)
	{
		for (const FVector2D& P : CtrlCoast) CtrlPts.Add(P);
	}
	else if (bHighwayScene)
	{
		for (const FVector2D& P : CtrlHw) CtrlPts.Add(P);
	}
	else
	{
		for (const FVector2D& P : Ctrl) CtrlPts.Add(P);
	}
	TruckRoute.Build(CtrlPts, 2.f);
	Truck.DropS = FMath::Max(244.f, TruckRoute.Length - 44.f);

	if (bCityScene)
	{
		BuildCityDistrict(); // M2.3: roads, blocks, signs, riverside, skyline, bay ring (ShanhaiCity.cpp)
	}
	else
	{
		BuildTruckRoad();
		if (bCoastalScene)
		{
			BuildCoastalSea();
			BuildCoastalLandmarks();
		}
		BuildSceneScans(); // task-28: scanned coastal fishing village (coast) / mountain tea shed + shrine (mountain road)
	}

	// ---------------------------------------------------------------- hero truck
	TruckRoot = MakeGroup(TEXT("TruckRoot"), StageRoot);
	TruckExtGroup = MakeGroup(TEXT("TruckExtGroup"), TruckRoot);
	AddGroupTo(TEXT("truck/tractor"), TruckExtGroup, nullptr, true, { TEXT("WHEEL_") });
	TruckWheels.Reset();
	AddWheelRig(TEXT("truck/tractor"), TEXT("WHEEL_steer_L"), TruckExtGroup, FVector(109, 180, 52), 52.f, true, TruckWheels);
	AddWheelRig(TEXT("truck/tractor"), TEXT("WHEEL_steer_R"), TruckExtGroup, FVector(-109, 180, 52), 52.f, true, TruckWheels);
	AddWheelRig(TEXT("truck/tractor"), TEXT("WHEEL_drive_L1"), TruckExtGroup, FVector(107, -100, 52), 52.f, false, TruckWheels);
	AddWheelRig(TEXT("truck/tractor"), TEXT("WHEEL_drive_R1"), TruckExtGroup, FVector(-107, -100, 52), 52.f, false, TruckWheels);
	AddWheelRig(TEXT("truck/tractor"), TEXT("WHEEL_drive_L2"), TruckExtGroup, FVector(107, -210, 52), 52.f, false, TruckWheels);
	AddWheelRig(TEXT("truck/tractor"), TEXT("WHEEL_drive_R2"), TruckExtGroup, FVector(-107, -210, 52), 52.f, false, TruckWheels);

	TrailerRoot = MakeGroup(TEXT("TrailerRoot"), StageRoot);
	AddGroupTo(TEXT("truck/trailer"), TrailerRoot, nullptr, true, { TEXT("WHEEL_") });
	TrailerWheels.Reset();
	for (int32 i = 0; i < 3; ++i)
	{
		const float Z = -895.f - i * 110.f;
		const FString Suffix = FString::FromInt(i + 1);
		AddWheelRig(TEXT("truck/trailer"), TEXT("WHEEL_trailer_L") + Suffix, TrailerRoot, FVector(108, Z, -86), 50.f, false, TrailerWheels);
		AddWheelRig(TEXT("truck/trailer"), TEXT("WHEEL_trailer_R") + Suffix, TrailerRoot, FVector(-108, Z, -86), 50.f, false, TrailerWheels);
	}

	// ---------------------------------------------------------------- first-person cabin (hidden unless FP view)
	TruckIntGroup = MakeGroup(TEXT("TruckIntGroup"), TruckRoot);
	// first-person trim: hide the baked fake e-mirror pictures, the low roof header/headliner/visors/overhead console that
	// frame the top edge, and the centre stack screen at the right edge; driver sees wheel + cluster + clean windscreen.
	AddGroupTo(TEXT("truck/cab_interior"), TruckIntGroup, nullptr, true, { TEXT("STEER_WHEEL"), TEXT("MOD_Mirror_L"), TEXT("MOD_Mirror_R"), TEXT("MOD_Roof_Header"), TEXT("MOD_Roof_Headliner"), TEXT("MOD_SunVisor_L"), TEXT("MOD_SunVisor_R"), TEXT("MOD_Overhead_Console"), TEXT("MOD_Center_Display"), TEXT("MOD_CenterStack"), TEXT("MOD_Side_Frames"), TEXT("MOD_Windshield_Gasket") });
	CabSteerPivot = AddPivotRig(TEXT("truck/cab_interior"), TEXT("STEER_WHEEL"), TruckIntGroup, FVector(58, 271, 248.5));

	// Warm interior fill so the cabin reads well even when the sun is low.
	{
		UPointLightComponent* L = NewObject<UPointLightComponent>(Stage, TEXT("CabFill"));
		L->SetMobility(EComponentMobility::Movable);
		L->SetupAttachment(TruckIntGroup);
		L->RegisterComponent();
		L->SetRelativeLocation(FVector(15.f, 110.f, 292.f));
		L->SetIntensity(95.f);
		L->SetAttenuationRadius(560.f);
		L->SetLightColor(FLinearColor(1.0f, 0.78f, 0.56f));
		L->SetSourceRadius(18.f);
		L->SetCastShadows(false);
		StageComps.Add(L);
		CabLight = L;
	}
	TruckIntGroup->SetVisibility(false, true);

	// live rear-view mirror pods + scene captures (built once, attached to the camera; shown only in first person)
	BuildTruckCockpitExtras();

	if (!bCityScene)
	{
		ScatterTruckTrees();
		BuildTruckDepot();
	}
	BuildTraffic();
}

void AShanhaiGameMode::BuildTruckRoad()
{
	UMaterialInterface* MatGrass = ShanhaiAssets::LoadMaterial(TEXT("M_Grass"));
	UMaterialInterface* MatRoad = ShanhaiAssets::LoadMaterial(TEXT("M_Road"));
	UMaterialInterface* MatLine = ShanhaiAssets::LoadMaterial(TEXT("M_RoadLine"));
	UMaterialInterface* MatMetal = ShanhaiAssets::LoadMaterial(TEXT("M_Metal"));
	UMaterialInterface* MatGravel = ShanhaiAssets::LoadMaterial(TEXT("M_Gravel"));
	UMaterialInterface* MatConcrete = ShanhaiAssets::LoadMaterial(TEXT("M_Concrete"));
	UMaterialInterface* MatVP = ShanhaiAssets::LoadMaterial(TEXT("M_VertexPaint"));

	// ---------------------------------------------------------------- terrain
	{
		UProceduralMeshComponent* Proc = MakeProc(TEXT("TruckTerrain"));
		FShanhaiMeshBuf Buf;
		const int32 NX = 76, NY = 168;
		const float X0 = -430.f, X1 = 190.f, Y0 = -1160.f, Y1 = 190.f;
		const float DX = (X1 - X0) / NX, DY = (Y1 - Y0) / NY;
		auto PosAt = [&](int32 ix, int32 iy) -> FVector
		{
			const float X = X0 + ix * DX, Y = Y0 + iy * DY;
			return FVector(X * 100.f, Y * 100.f, TerrainHeight(X, Y) * 100.f);
		};
		for (int32 iy = 0; iy < NY; ++iy)
		{
			for (int32 ix = 0; ix < NX; ++ix)
			{
				const FVector A = PosAt(ix, iy), B = PosAt(ix + 1, iy), C = PosAt(ix + 1, iy + 1), D = PosAt(ix, iy + 1);
				const float X = X0 + ix * DX, Y = Y0 + iy * DY;
				const float T = 8.f;
				Buf.AddQuad(A, B, C, D, FVector2D(X / T, Y / T), FVector2D((X + DX) / T, Y / T), FVector2D((X + DX) / T, (Y + DY) / T), FVector2D(X / T, (Y + DY) / T));
			}
		}
		Buf.Build(Proc, 0, MatGrass);
	}

	// ---------------------------------------------------------------- road ribbon
	{
		UProceduralMeshComponent* Proc = MakeProc(TEXT("TruckRoad"));
		FShanhaiMeshBuf Buf;
		Buf.bNoShadow = true; // M4.2: road surface / shoulders never need to cast dynamic shadows
		const float HalfW = bHighwayScene ? 10.2f : 5.0f;
		const float Step = 2.5f;
		const int32 Cols = bHighwayScene ? 8 : 5;
		const float T = 6.f;
		auto EdgePoint = [&](float S, float Lat, float ExtraZ) -> FVector
		{
			const FShanhaiRouteFrame F = TruckRoute.FrameAt(S);
			const FVector2D P = F.Pos + F.Right * Lat;
			return FVector(P.X * 100.f, P.Y * 100.f, (TerrainHeight(P.X, P.Y) + 0.245f + ExtraZ) * 100.f);
		};
		for (float S = 0.f; S < TruckRoute.Length - 0.01f; S += Step)
		{
			const float S1 = FMath::Min(S + Step, TruckRoute.Length);
			for (int32 c = 0; c < Cols; ++c)
			{
				const float L0 = -HalfW + (2.f * HalfW) * c / Cols;
				const float L1 = -HalfW + (2.f * HalfW) * (c + 1) / Cols;
				const FVector A = EdgePoint(S, L0, 0.f), B = EdgePoint(S1, L0, 0.f), C = EdgePoint(S1, L1, 0.f), D = EdgePoint(S, L1, 0.f);
				Buf.AddQuad(A, B, C, D,
					FVector2D((L0 + HalfW) / T, S / T), FVector2D((L0 + HalfW) / T, S1 / T), FVector2D((L1 + HalfW) / T, S1 / T), FVector2D((L1 + HalfW) / T, S / T));
			}
		}
		Buf.Build(Proc, 0, MatRoad);

		// gravel shoulders (slightly lower, 2.0 m wide each side)
		UProceduralMeshComponent* ProcSh = MakeProc(TEXT("TruckShoulders"));
		FShanhaiMeshBuf Sh;
		Sh.bNoShadow = true;
		for (float S = 0.f; S < TruckRoute.Length - 0.01f; S += Step)
		{
			const float S1 = FMath::Min(S + Step, TruckRoute.Length);
			for (int32 side = -1; side <= 1; side += 2)
			{
				const float A0 = side * HalfW, A1 = side * (HalfW + (bHighwayScene ? 1.5f : 2.2f));
				const float L0 = FMath::Min(A0, A1), L1 = FMath::Max(A0, A1);
				const FVector A = EdgePoint(S, L0, -0.03f), B = EdgePoint(S1, L0, -0.03f), C = EdgePoint(S1, L1, -0.03f), D = EdgePoint(S, L1, -0.03f);
				Sh.AddQuad(A, B, C, D, FVector2D(L0 * 0.4f, S * 0.4f), FVector2D(L0 * 0.4f, S1 * 0.4f), FVector2D(L1 * 0.4f, S1 * 0.4f), FVector2D(L1 * 0.4f, S * 0.4f));
			}
		}
		Sh.Build(ProcSh, 0, MatGravel);

		// lane markings
		UProceduralMeshComponent* ProcMk = MakeProc(TEXT("TruckMarkings"));
		FShanhaiMeshBuf Mk;
		Mk.bNoShadow = true;
		auto AddPaint = [&](float S0, float S1, float C, float HalfWidth)
		{
			const float St = 1.6f;
			for (float S = S0; S < S1 - 0.001f; S += St)
			{
				const float E = FMath::Min(S + St, S1);
				const FVector A = EdgePoint(S, C - HalfWidth, 0.012f), B = EdgePoint(E, C - HalfWidth, 0.012f), Cc = EdgePoint(E, C + HalfWidth, 0.012f), D = EdgePoint(S, C + HalfWidth, 0.012f);
				Mk.AddQuad(A, B, Cc, D, FVector2D(0, S), FVector2D(0, E), FVector2D(1, E), FVector2D(1, S), FLinearColor(1.f, 0.94f, 0.82f));
			}
		};
		const float L = TruckRoute.Length;
		if (bHighwayScene)
		{
			// 4-lane divided expressway: our carriageway is the right half (+), the opposite one the left half (-).
			AddPaint(2.f, L - 2.f, 0.68f, 0.075f);
			AddPaint(2.f, L - 2.f, -0.68f, 0.075f);
			AddPaint(2.f, L - 2.f, 8.25f, 0.075f);
			AddPaint(2.f, L - 2.f, -8.25f, 0.075f);
			for (float S = 6.f; S < L - 10.f; S += 15.f)
			{
				AddPaint(S, FMath::Min(S + 6.0f, L - 2.f), 4.2f, 0.075f);
				AddPaint(S, FMath::Min(S + 6.0f, L - 2.f), -4.2f, 0.075f);
			}
		}
		else
		{
			AddPaint(2.f, L - 2.f, 4.52f, 0.075f);
			AddPaint(2.f, L - 2.f, -4.52f, 0.075f);
			for (float S = 6.f; S < L - 8.f; S += 11.f)
			{
				AddPaint(S, FMath::Min(S + 5.0f, L - 2.f), 0.f, 0.075f);
			}
		}
		Mk.Build(ProcMk, 0, MatLine);

		// guardrail posts + beam along both sides
		UProceduralMeshComponent* ProcRail = MakeProc(TEXT("TruckGuardrail"));
		FShanhaiMeshBuf Rail;
		Rail.bNoShadow = true; // M4.2: guardrail shadow is a negligible visual gain for its CSM cost
		for (int32 side = -1; side <= 1; side += 2)
		{
			const float Lat = side * (bHighwayScene ? 10.55f : 6.35f);
			for (float S = 4.f; S < L - 4.f; S += 9.f)
			{
				const FShanhaiRouteFrame F = TruckRoute.FrameAt(S);
				const FVector2D P = F.Pos + F.Right * Lat;
				const float G = TerrainHeight(P.X, P.Y) + 0.245f;
				const FQuat Q(FVector(0, 0, 1), F.Yaw);
				Rail.AddBox(FTransform(Q, FVector(P.X * 100.f, P.Y * 100.f, (G + 0.40f) * 100.f)), FVector(7.f, 7.f, 42.f), FLinearColor(0.72f, 0.72f, 0.70f), 1.f);
			}
			// two-sided beam ribbon following terrain
			for (float S = 4.f; S < L - 5.f; S += 3.f)
			{
				const float E = FMath::Min(S + 3.f, L - 4.f);
				auto Pt = [&](float SS2, float H) -> FVector
				{
					const FShanhaiRouteFrame F = TruckRoute.FrameAt(SS2);
					const FVector2D P = F.Pos + F.Right * Lat;
					return FVector(P.X * 100.f, P.Y * 100.f, (TerrainHeight(P.X, P.Y) + 0.245f + H) * 100.f);
				};
				const FVector A = Pt(S, 0.56f), B = Pt(E, 0.56f), C = Pt(E, 0.76f), D = Pt(S, 0.76f);
				const FLinearColor Col(0.82f, 0.82f, 0.80f);
				Rail.AddQuad(A, B, C, D, FVector2D(S, 0), FVector2D(E, 0), FVector2D(E, 0.1f), FVector2D(S, 0.1f), Col);
				Rail.AddQuad(D, C, B, A, FVector2D(S, 0.1f), FVector2D(E, 0.1f), FVector2D(E, 0), FVector2D(S, 0), Col);
			}
		}
		Rail.Build(ProcRail, 0, MatMetal);

		if (bHighwayScene)
		{
			// median jersey barrier
			{
				UProceduralMeshComponent* ProcMed = MakeProc(TEXT("HighwayMedian"));
				FShanhaiMeshBuf Med;
				Med.bNoShadow = true;
				for (float S = 2.f; S < L - 2.f; S += 4.f)
				{
					const float E = FMath::Min(S + 4.f, L - 2.f);
					const float M = 0.5f * (S + E);
					const FShanhaiRouteFrame F = TruckRoute.FrameAt(M);
					const float Z = TerrainHeight(F.Pos.X, F.Pos.Y) + 0.245f;
					const FQuat Q(FVector(0, 0, 1), F.Yaw);
					Med.AddBox(FTransform(Q, FVector(F.Pos.X * 100.f, F.Pos.Y * 100.f, (Z + 0.40f) * 100.f)), FVector(32.f, (E - S) * 50.f + 4.f, 40.f), FLinearColor(0.58f, 0.60f, 0.62f), 2.f);
				}
				Med.Build(ProcMed, 0, MatConcrete);
			}
			// overhead gantry signs + street lights (vertex painted)
			{
				UProceduralMeshComponent* ProcFur = MakeProc(TEXT("HighwayFurniture"));
				FShanhaiMeshBuf Fur;
				Fur.bNoShadow = true;
				auto BoxW = [&](const FShanhaiRouteFrame& F, float Lat, float H, float HalfX, float HalfY, float HalfZ, const FLinearColor& Col)
				{
					const FVector2D P = F.Pos + F.Right * Lat;
					const float Z = TerrainHeight(P.X, P.Y) + 0.245f;
					Fur.AddBox(FTransform(FQuat(FVector(0, 0, 1), F.Yaw), FVector(P.X * 100.f, P.Y * 100.f, (Z + H) * 100.f)), FVector(HalfX * 100.f, HalfY * 100.f, HalfZ * 100.f), Col, 2.f);
				};
				const FLinearColor Steel(0.52f, 0.55f, 0.58f), Board(0.03f, 0.24f, 0.15f), BoardEdge(0.86f, 0.88f, 0.84f), SignText(0.9f, 0.9f, 0.86f), Pole(0.42f, 0.45f, 0.48f), LampWarm(1.0f, 0.80f, 0.50f);
				for (float S = 150.f; S < L - 80.f; S += 360.f)
				{
					const FShanhaiRouteFrame F = TruckRoute.FrameAt(S);
					BoxW(F, -11.3f, 3.5f, 0.20f, 0.20f, 3.5f, Steel);
					BoxW(F, 11.3f, 3.5f, 0.20f, 0.20f, 3.5f, Steel);
					BoxW(F, 0.f, 6.85f, 11.5f, 0.22f, 0.22f, Steel);
					BoxW(F, 0.f, 5.55f, 4.6f, 0.08f, 1.05f, Board);
					BoxW(F, 0.f, 6.62f, 4.70f, 0.10f, 0.06f, BoardEdge);
					BoxW(F, 0.f, 4.50f, 4.70f, 0.10f, 0.06f, BoardEdge);
					BoxW(F, -2.6f, 5.55f, 0.07f, 0.11f, 0.82f, BoardEdge);
					BoxW(F, 2.6f, 5.55f, 0.07f, 0.11f, 0.82f, BoardEdge);
					for (int32 k = 0; k < 3; ++k) BoxW(F, -1.9f + k * 1.9f, 5.62f, 0.62f, 0.12f, 0.32f, SignText);
					for (int32 k = 0; k < 4; ++k) BoxW(F, -2.7f + k * 1.8f, 5.05f, 0.48f, 0.12f, 0.14f, SignText);
				}
				for (float S = 70.f; S < L - 40.f; S += 72.f)
				{
					const FShanhaiRouteFrame F = TruckRoute.FrameAt(S);
					BoxW(F, -11.0f, 4.5f, 0.11f, 0.11f, 4.5f, Pole);
					BoxW(F, 11.0f, 4.5f, 0.11f, 0.11f, 4.5f, Pole);
					BoxW(F, -9.7f, 9.05f, 1.35f, 0.10f, 0.10f, Pole);
					BoxW(F, 9.7f, 9.05f, 1.35f, 0.10f, 0.10f, Pole);
					BoxW(F, -8.5f, 8.95f, 0.55f, 0.22f, 0.09f, LampWarm);
					BoxW(F, 8.5f, 8.95f, 0.55f, 0.22f, 0.09f, LampWarm);
				}
				if (Fur.NumVerts() > 0) Fur.Build(ProcFur, 0, MatVP ? MatVP : MatMetal);
				else ProcFur->DestroyComponent();
			}
		}
	}
}

void AShanhaiGameMode::ScatterTruckTrees()
{
	FRandomStream Rnd(87121);
	const float L = TruckRoute.Length;
	auto TryPlace = [&](float MinLat, float MaxLat, FVector2D& OutP, float& OutLat) -> bool
	{
		float X = 0, Y = 0;
		for (int32 Tries = 0; Tries < 24; ++Tries)
		{
			if (Rnd.FRand() < 0.72f)
			{
				const float S = 6.f + Rnd.FRand() * (L - 12.f);
				const float Side = Rnd.FRand() < 0.5f ? 1.f : -1.f;
				const float Lat = Side * FMath::Lerp(MinLat, MaxLat, FMath::Pow(Rnd.FRand(), 1.4f));
				const FShanhaiRouteFrame F = TruckRoute.FrameAt(S);
				const FVector2D P = F.Pos + F.Right * Lat;
				X = P.X; Y = P.Y;
			}
			else
			{
				X = -380.f + Rnd.FRand() * 520.f;
				Y = -1080.f + Rnd.FRand() * 1220.f;
			}
			const float H = TerrainHeight(X, Y);
			if (H < 0.2f || H > 46.f) continue;
			float S = 0, Lat = 0;
			TruckRoute.Nearest(FVector2D(X, Y), S, Lat);
			if (FMath::Abs(Lat) < MinLat) continue;
			if (bHighwayScene && FMath::Abs(Lat) < MinLat + 6.2f) continue; // 4-lane expressway + shoulders
			if (bCoastalScene && Lat < -7.f && Lat > -130.f) continue; // M2.2: open inland meadow view on the uphill side
			if (bCoastalScene && Lat > -2.f && Lat < 24.f) continue; // M2.2: keep the cliff edge / shore corridor clear so the sea & landmarks stay visible (and close camera stays out of foliage)
			if (S < 64.f && Lat > 0.f && Lat < 56.f && Y > 44.f) continue;           // start warehouse yard
			if (FMath::Abs(S - Truck.DropS) < 55.f && Lat > 0.f && Lat < 52.f) continue; // destination yard
			// task-28: keep the mountain-road tea-shed / shrine clearing (right side, S 124..142) free of trees & ground cover
			if (!bCoastalScene && !bHighwayScene && S > 124.f && S < 142.5f && Lat > 6.5f && Lat < 27.f) continue;
			OutP = FVector2D(X, Y); OutLat = Lat;
			return true;
		}
		return false;
	};

	struct FSpecies { const TCHAR* Group; int32 Count; float SMin; float SMax; float MinLat; float MaxLat; };
	const FSpecies Species[] = {
		{ TEXT("veg/pine"), 150, 0.82f, 13.0f, 11.5f, 95.f },
		{ TEXT("veg/fir"), 70, 0.88f, 14.5f, 17.f, 110.f },
		{ TEXT("veg/camphor"), 105, 0.82f, 11.5f, 11.5f, 88.f },
		{ TEXT("veg/maple"), 26, 0.85f, 12.0f, 12.f, 80.f },
		{ TEXT("veg/ginkgo"), 14, 0.85f, 11.0f, 12.f, 78.f },
		{ TEXT("veg/shrub"), 90, 0.70f, 9.2f, 9.6f, 72.f },
		{ TEXT("veg/rock"), 34, 0.55f, 12.f, 9.5f, 70.f },
		{ TEXT("veg/reeds"), 30, 0.80f, 9.0f, 9.8f, 60.f },
		{ TEXT("veg/grass"), 850, 0.70f, 10.8f, 8.8f, 55.f },
		{ TEXT("veg/flowers"), 200, 0.80f, 10.2f, 9.0f, 50.f },
	};
	for (const FSpecies& Sp : Species)
	{
		UInstancedStaticMeshComponent* Hism = MakeHism(Sp.Group, Sp.Group, TEXT(""));
		if (!Hism) continue;
		const bool bBig = FString(Sp.Group).Contains(TEXT("pine")) || FString(Sp.Group).Contains(TEXT("fir")) || FString(Sp.Group).Contains(TEXT("camphor")) || FString(Sp.Group).Contains(TEXT("maple")) || FString(Sp.Group).Contains(TEXT("ginkgo"));
		// M4.2: only the tall trees cast shadows; ground cover (grass 850 / flowers 200 / shrubs 90 / reeds 30 / rocks 34)
		// is practically invisible in the CSM pass but was casting shadows before.
		Hism->SetCastShadow(bBig);
		// M4.2: cull small ground cover early (cm): grass/flowers/reeds/shrubs beyond 35-75 m, rocks beyond 70-120 m.
		// Big trees keep the full view distance so the forest skyline / valley silhouette is unchanged.
		if (bBig) { /* full distance: the tall trees form the horizon */ }
		else if (FString(Sp.Group).Contains(TEXT("rock"))) { Hism->SetCullDistances(7000, 12000); }
		else { Hism->SetCullDistances(3500, 7500); }
		int32 Placed = 0;
		for (int32 i = 0; i < Sp.Count * 3 && Placed < Sp.Count; ++i)
		{
			FVector2D P; float Lat = 0;
			if (!TryPlace(Sp.MinLat, Sp.MaxLat, P, Lat)) continue;
			const float S = FMath::Lerp(Sp.SMin, Sp.SMax, Rnd.FRand());
			const bool bAllowed = bBig ? (Lat < 95.f) : true;
			if (!bAllowed) continue;
			// Keep saplings out of the asphalt itself and keep big trees a safe distance from guardrails.
			if (FMath::Abs(Lat) < Sp.MinLat - 0.1f) continue;
			const float H = TerrainHeight(P.X, P.Y);
			const float Yaw = Rnd.FRand() * 360.f;
			const FVector Loc(P.X * 100.f, P.Y * 100.f, H * 100.f - 3.f);
			Hism->AddInstance(FTransform(FRotator(0.f, Yaw, 0.f), Loc, FVector(S)), false);
			++Placed;
		}
	}
}

void AShanhaiGameMode::BuildTruckDepot()
{
	// Real logistics GLBs (cold-chain warehouse at the harbour, Yunling depot at the destination)
	// plus the golden delivery-bay ring on the road.
	UMaterialInterface* MatGold = ShanhaiAssets::LoadMaterial(TEXT("M_Gold"));
	auto GroundAt = [&](const FVector2D& P2, float HalfX, float HalfY) -> float
	{
		float Sum = 0.f; int32 N = 0;
		for (int32 ix = -1; ix <= 1; ++ix)
		{
			for (int32 iy = -1; iy <= 1; ++iy)
			{
				Sum += TerrainHeight(P2.X + ix * HalfX, P2.Y + iy * HalfY);
				++N;
			}
		}
		return Sum / N + 0.245f;
	};

	// ---- start (right side of the road): ColdChainWarehouse; its dock front faces the road.
	{
		const FShanhaiRouteFrame F = TruckRoute.FrameAt(26.f);
		const FVector2D Root2 = F.Pos + F.Right * 31.5f;
		const float G = GroundAt(Root2, 26.f, 20.f) - 0.12f;
		const float YawDeg = FMath::RadiansToDegrees(F.Yaw) - 90.f;
		USceneComponent* Group = MakeGroup(TEXT("ColdChainWarehouse"), StageRoot);
		Group->SetRelativeLocationAndRotation(FVector(Root2.X * 100.f, Root2.Y * 100.f, G * 100.f), FRotator(0.f, YawDeg, 0.f));
		AddGroupTo(TEXT("logi/ColdChainWarehouse"), Group, nullptr, true);
	}

	// ---- destination (right side of the road): YunlingDepot; loading dock on its right half faces the road.
	{
		const float DropS = FMath::Max(244.f, TruckRoute.Length - 44.f);
		const FShanhaiRouteFrame F = TruckRoute.FrameAt(DropS);
		const FVector2D Root2 = F.Pos + F.Right * 29.0f + F.Tangent * 12.8f;
		const float G = GroundAt(Root2, 24.f, 18.f) - 0.12f;
		const float YawDeg = FMath::RadiansToDegrees(F.Yaw) - 90.f;
		USceneComponent* Group = MakeGroup(TEXT("YunlingDepot"), StageRoot);
		Group->SetRelativeLocationAndRotation(FVector(Root2.X * 100.f, Root2.Y * 100.f, G * 100.f), FRotator(0.f, YawDeg, 0.f));
		AddGroupTo(TEXT("logi/YunlingDepot"), Group, nullptr, true);
	}

	// ---- golden bay ring on the asphalt (right lane at DropS)
	if (MatGold)
	{
		const float DropS = FMath::Max(244.f, TruckRoute.Length - 44.f);
		const FShanhaiRouteFrame F = TruckRoute.FrameAt(DropS);
		const FVector2D Bay = F.Pos + F.Right * (bHighwayScene ? 3.0f : 1.88f);
		const float BayZ = (TerrainHeight(Bay.X, Bay.Y) + 0.245f) * 100.f;
		UProceduralMeshComponent* ProcRing = MakeProc(TEXT("BayRing"));
		ProcRing->SetCastShadow(false);
		FShanhaiMeshBuf RB;
		RB.bNoShadow = true;
		const int32 Segs = 64;
		auto Ring = [&](float R0, float R1, float ZOff, const FLinearColor& Col)
		{
			for (int32 i = 0; i < Segs; ++i)
			{
				const float A0 = (float)i / Segs * 2.f * PI, A1 = (float)(i + 1) / Segs * 2.f * PI;
				const FVector P0(Bay.X * 100.f + FMath::Cos(A0) * R0, Bay.Y * 100.f + FMath::Sin(A0) * R0, BayZ + ZOff);
				const FVector P1(Bay.X * 100.f + FMath::Cos(A0) * R1, Bay.Y * 100.f + FMath::Sin(A0) * R1, BayZ + ZOff);
				const FVector P2(Bay.X * 100.f + FMath::Cos(A1) * R1, Bay.Y * 100.f + FMath::Sin(A1) * R1, BayZ + ZOff);
				const FVector P3(Bay.X * 100.f + FMath::Cos(A1) * R0, Bay.Y * 100.f + FMath::Sin(A1) * R0, BayZ + ZOff);
				RB.AddQuad(P0, P1, P2, P3, FVector2D(0, 0), FVector2D(1, 0), FVector2D(1, 1), FVector2D(0, 1), Col);
			}
		};
		Ring(232.f, 258.f, 2.2f, FLinearColor(1.f, 0.72f, 0.28f));
		Ring(292.f, 302.f, 2.2f, FLinearColor(1.f, 0.72f, 0.28f));
		// four short corner ticks around the bay
		for (int32 i = 0; i < 4; ++i)
		{
			const float A = i * PI * 0.5f + PI * 0.25f;
			const FVector C(Bay.X * 100.f + FMath::Cos(A) * 272.f, Bay.Y * 100.f + FMath::Sin(A) * 272.f, BayZ + 2.4f);
			RB.AddBox(FTransform(FRotator(0.f, FMath::RadiansToDegrees(A) + 45.f, 0.f), C), FVector(22.f, 5.f, 0.6f), FLinearColor(1.f, 0.72f, 0.28f), 1.f);
		}
		RB.Build(ProcRing, 0, MatGold);
	}
}

// =====================================================================================================================
//  TRUCK SIMULATION
// =====================================================================================================================
void AShanhaiGameMode::ResetTruckSim()
{
	const float StartS = 22.f;
	const FShanhaiRouteFrame F = TruckRoute.FrameAt(StartS);
	Truck = FTruckSim();
	Truck.StartS = StartS;
	Truck.DropS = FMath::Max(StartS + 200.f, TruckRoute.Length - 44.f);
	Truck.S = StartS;
	Truck.Lateral = bHighwayScene ? 2.35f : 1.85f;
	Truck.Pos = F.Pos + F.Right * Truck.Lateral;
	Truck.Yaw = F.Yaw;
	Truck.TrailerYaw = F.Yaw;
	Truck.Fuel = 0.86f;
	Truck.Condition = 1.f;
	// M3 cargo：新一程满货、所有计时清零（Truck = FTruckSim() 已带默认值，这里显式写出便于阅读）
	Truck.CargoIntegrity = 100.f;
	Truck.CargoWarnCooldown = 0.f;
	Truck.BrakeHold = 0.f;
	Truck.TurnHold = 0.f;
	Truck.OverspeedTime = 0.f;
	Truck.CargoEventCooldown = 0.f;
	WheelSpinAccum = 0.f;
	CabSteerSmoothed = 0.f;
	bCamInit = false;
}

void AShanhaiGameMode::TickTruck(float Dt, float Throttle, float Brake, float SteerAxis, bool bHandbrake)
{
	FTruckSim& T = Truck;
	T.Elapsed += Dt;
	const float PowMul = 1.f + 0.08f * (float)Career.UpPower;   // M1.4 动力升级
	const float MaxFwd = 22.2f * PowMul, MaxRev = 6.2f;
	const float PrevSpeed = T.Speed;
	// M3 cargo：按当前合同取规则（未知合同 = 无货损；找不到时保持满货）
	const FShanhaiContractDef* CargoDef = ShanhaiCareer::FindContract(Career.ActiveContract);
	const float CargoFrag = CargoDef ? CargoDef->Fragility : 0.f;

	// Cruise control (M5.2 DEF-01, engaged with F): holds ~14 m/s (50 km/h), cancelled by pedals (W/S/Space) or F again.
	// 0.42 feed-forward covers rolling + aero drag at 14 m/s; the proportional trim settles at ~14.05 m/s for the stock
	// truck (the old pure-P form sagged to ~13.0 m/s). bCruiseAutoBrake marks a deceleration produced by the governor
	// itself when engaging above ~14.6 m/s: it must never count as a driver "hard brake" cargo event (DESIGN_M3_CARGO R13).
	bool bCruiseAutoBrake = false;
	if (T.bCruise)
	{
		if (Throttle > 0.05f || Brake > 0.05f || bHandbrake) { T.bCruise = false; }
		else
		{
			Throttle = FMath::Clamp(0.42f + (14.f - T.Speed) * 0.35f, 0.f, 1.f);
			Brake = T.Speed > 14.6f ? FMath::Clamp((T.Speed - 14.6f) * 0.6f, 0.f, 1.f) : 0.f;
			bCruiseAutoBrake = Brake > 0.f;
		}
	}

	float Accel = 0.f;
	if (Throttle > 0.01f)
	{
		if (T.Speed < -0.3f)
		{
			Accel += 8.5f * PowMul * Throttle;
		}
		else
		{
			const float A = 3.9f * PowMul * (1.f - FMath::Clamp(T.Speed / (MaxFwd + 2.f), 0.f, 1.f));
			Accel += FMath::Max(A, 0.55f) * Throttle;
		}
	}
	if (Brake > 0.01f)
	{
		if (T.Speed > 0.35f) Accel -= 10.5f * Brake;
		else Accel -= 3.0f * Brake;
	}
	if (bHandbrake)
	{
		Accel -= FMath::Clamp(T.Speed * 4.5f, -12.f, 12.f);
	}
	// rolling resistance & aero drag
	Accel -= T.Speed * 0.032f;
	Accel -= FMath::Sign(T.Speed) * 0.20f;
	if (Throttle < 0.01f && Brake < 0.01f && FMath::Abs(T.Speed) < 0.22f)
	{
		T.Speed = 0.f;
	}
	else
	{
		T.Speed = FMath::Clamp(T.Speed + Accel * Dt, -MaxRev, MaxFwd);
	}

	// M3 cargo：只量「制动/阻力」造成的减速度（在护栏/端点改写 Speed 之前取），避免把撞栏当急刹
	const float SpeedAfterBrake = T.Speed;
	const float BrakeDecel = (PrevSpeed - SpeedAfterBrake) / FMath::Max(Dt, 0.001f);

	// Steering (ETS2-like weight): generous lock at walking pace, only a narrow band at highway speed,
	// and a slower, heavier turn-in. Big steering-wheel animation carries the feedback instead of camera sway.
	const float SpeedNorm = FMath::Clamp(FMath::Abs(T.Speed) / MaxFwd, 0.f, 1.f);
	const float MaxSteer = FMath::Lerp(0.56f, 0.095f, FMath::Pow(SpeedNorm, 0.80f));
	const float TargetSteer = SteerAxis * MaxSteer;
	const bool bSteering = FMath::Abs(SteerAxis) > 0.01f;
	const float SteerRate = bSteering ? FMath::Lerp(4.6f, 2.4f, SpeedNorm) : FMath::Lerp(3.8f, 3.0f, SpeedNorm);
	T.Steer = FMath::FInterpTo(T.Steer, TargetSteer, Dt, SteerRate);
	const float YawRate = (T.Speed / 3.3f) * FMath::Tan(T.Steer);
	T.Yaw += YawRate * Dt;
	const FVector2D F(-FMath::Sin(T.Yaw), FMath::Cos(T.Yaw));
	T.Pos += F * (T.Speed * Dt);

	// Project on route; soft guardrails + end clamps.
	float S = 0.f, Lat = 0.f;
	TruckRoute.Nearest(T.Pos, S, Lat);
	if (S < 4.f)
	{
		S = 4.f; const FShanhaiRouteFrame Fr = TruckRoute.FrameAt(S);
		T.Pos = Fr.Pos + Fr.Right * Lat;
		T.Speed = FMath::Max(0.f, T.Speed);
	}
	if (S > TruckRoute.Length - 6.f)
	{
		S = TruckRoute.Length - 6.f; const FShanhaiRouteFrame Fr = TruckRoute.FrameAt(S);
		T.Pos = Fr.Pos + Fr.Right * FMath::Clamp(Lat, -4.5f, 4.5f);
		Lat = FMath::Clamp(Lat, -4.5f, 4.5f);
		T.Speed = FMath::Min(0.f, T.Speed);
	}
	const float Limit = bHighwayScene ? 9.0f : (bCityScene ? 8.15f : 5.45f); // city: 4 lanes + kerb-side loading bay
	if (FMath::Abs(Lat) > Limit)
	{
		const FShanhaiRouteFrame Fr = TruckRoute.FrameAt(S);
		const float Over = FMath::Abs(Lat) - Limit;
		T.Pos += Fr.Right * (-FMath::Sign(Lat) * Over);
		Lat = FMath::Sign(Lat) * Limit;
		if (T.ScrapeCooldown <= 0.f && FMath::Abs(T.Speed) > 1.8f)
		{
			T.Hits++;
			T.Condition = FMath::Max(0.25f, T.Condition - 0.08f);
			T.Speed *= 0.70f;
			T.Shake = 0.55f;
			T.ScrapeCooldown = 1.4f;
			if (CargoDef)
			{
				const float HitDmg = ShanhaiCargo::HitDamage(*CargoDef);
				T.CargoIntegrity = FMath::Clamp(T.CargoIntegrity - HitDmg, 0.f, 100.f);
				UE_LOG(LogTemp, Display, TEXT("[Shanhai] Cargo hit: dmg=%.1f integrity=%.1f hits=%d"), HitDmg, T.CargoIntegrity, T.Hits);
				ShowToast(TEXT("与护栏发生剐蹭 · 减速慢行"),
					FString::Printf(TEXT("车况 -8%%  ·  当前 %d%%  ·  货物 -%d%% → %d%%"), FMath::RoundToInt(T.Condition * 100.f), FMath::RoundToInt(HitDmg), ShanhaiCargo::PctOf(T.CargoIntegrity)),
					Amber, 2.2f);
			}
			else
			{
				ShowToast(TEXT("与护栏发生剐蹭 · 减速慢行"), FString::Printf(TEXT("车况 -8%%  ·  当前 %d%%"), FMath::RoundToInt(T.Condition * 100.f)), Amber, 2.2f);
			}
		}
		T.Speed *= FMath::Max(0.f, 1.f - 1.8f * Dt);
	}
	T.ScrapeCooldown = FMath::Max(0.f, T.ScrapeCooldown - Dt);
	T.S = S; T.Lateral = Lat;
	T.Speed = FMath::Clamp(T.Speed, -MaxRev, MaxFwd);

	// fuel burn
	T.Fuel = FMath::Max(0.08f, T.Fuel - Dt * (1.f - 0.10f * (float)Career.UpTank) * (0.00028f + Throttle * 0.00075f + FMath::Abs(T.Speed) * 0.000025f));

	// trailer tracks the tractor with a little lag so lane changes feel articulated.
	const float LagYaw = T.Yaw - T.Steer * 0.55f * FMath::Clamp(FMath::Abs(T.Speed) / 14.f, 0.f, 1.f) * FMath::Sign(T.Speed);
	T.TrailerYaw = FMath::FInterpTo(T.TrailerYaw, LagYaw, Dt, 3.2f);

	const float RealAccel = (T.Speed - PrevSpeed) / FMath::Max(Dt, 0.001f);
	// Cab body motion: present enough to feel the weight transfer, but small like an air-suspended cab
	// (max ~1.3 deg roll, ~1.0 deg pitch) so the cockpit view stays calm instead of swaying.
	T.BodyPitch = FMath::FInterpTo(T.BodyPitch, FMath::Clamp(RealAccel * 0.0032f, -0.018f, 0.018f), Dt, 4.5f);
	T.BodyRoll = FMath::FInterpTo(T.BodyRoll, FMath::Clamp(YawRate * T.Speed * 0.0040f, -0.022f, 0.022f), Dt, 4.f);
	T.Shake = FMath::Max(0.f, T.Shake - Dt * 2.2f);
	T.WheelSpin += T.Speed * Dt;

	// Delivery bay: right lane, near dropS, almost stopped.
	T.bAtBay = FMath::Abs(S - T.DropS) < 13.f && Lat > 0.7f && Lat < (bHighwayScene ? 7.8f : (bCityScene ? 8.55f : 4.7f));
	T.bCanInteract = T.bAtBay && FMath::Abs(T.Speed) < 1.0f;

	// =====================================================================================
	//  M3 cargo integrity：急刹（易碎）→ 急转（易碎）→ 持续超速（温控）
	// =====================================================================================
	T.CargoWarnCooldown = FMath::Max(0.f, T.CargoWarnCooldown - Dt);
	T.CargoEventCooldown = FMath::Max(0.f, T.CargoEventCooldown - Dt);
	if (CargoDef)
	{
		if (CargoFrag > 0.f)
		{
			// (1) 急刹：接近踩死的制动 + 真实减速度 ≥7.5 m/s² + 连续 ≥0.30 s
			// M5.2 DEF-01: cruise-governor braking (decelerating to the 14 m/s set speed) is not a driver hard brake.
			const bool bHardBrake = !bCruiseAutoBrake && (Brake >= ShanhaiCargo::BrakeInputMin) && (BrakeDecel >= ShanhaiCargo::BrakeDecelMin) && (T.CargoEventCooldown <= 0.f);
			T.BrakeHold = bHardBrake ? (T.BrakeHold + Dt) : 0.f;
			if (T.BrakeHold >= ShanhaiCargo::BrakeHoldSec)
			{
				const float Dmg = ShanhaiCargo::BrakeDamage(*CargoDef);
				T.BrakeHold = 0.f;
				T.CargoEventCooldown = ShanhaiCargo::EventCooldownSec;
				T.CargoIntegrity = FMath::Clamp(T.CargoIntegrity - Dmg, 0.f, 100.f);
				UE_LOG(LogTemp, Display, TEXT("[Shanhai] Cargo brake: dmg=%.1f integrity=%.1f"), Dmg, T.CargoIntegrity);
				ShowToast(TEXT("急刹 · 易碎货物受震"), FString::Printf(TEXT("货物 -%d%%  ·  当前 %d%%"), FMath::RoundToInt(Dmg), ShanhaiCargo::PctOf(T.CargoIntegrity)), Amber, 2.2f);
			}
			// (2) 急转：|Speed × YawRate| ≥6.0 m/s² 连续 ≥0.25 s
			const float LatAccel = FMath::Abs(T.Speed * YawRate);
			const bool bHardTurn = (LatAccel >= ShanhaiCargo::TurnLatAccelMin) && (T.CargoEventCooldown <= 0.f);
			T.TurnHold = bHardTurn ? (T.TurnHold + Dt) : 0.f;
			if (T.TurnHold >= ShanhaiCargo::TurnHoldSec)
			{
				const float Dmg = ShanhaiCargo::TurnDamage(*CargoDef);
				T.TurnHold = 0.f;
				T.CargoEventCooldown = ShanhaiCargo::EventCooldownSec;
				T.CargoIntegrity = FMath::Clamp(T.CargoIntegrity - Dmg, 0.f, 100.f);
				UE_LOG(LogTemp, Display, TEXT("[Shanhai] Cargo turn: dmg=%.1f integrity=%.1f"), Dmg, T.CargoIntegrity);
				ShowToast(TEXT("急转 · 易碎货物受挤"), FString::Printf(TEXT("货物 -%d%%  ·  当前 %d%%"), FMath::RoundToInt(Dmg), ShanhaiCargo::PctOf(T.CargoIntegrity)), Amber, 2.2f);
			}
		}
		// (3) 持续超速（温控）：Speed > SafeSpeed 时每秒 −3.0×T；无回冷
		if (CargoDef->SafeSpeed > 0.f && CargoDef->TempSensitivity > 0.f && T.Speed > CargoDef->SafeSpeed)
		{
			const int32 Before = ShanhaiCargo::GradeOfPct(ShanhaiCargo::PctOf(T.CargoIntegrity));
			const float Rate = ShanhaiCargo::OverspeedDamagePerSec(*CargoDef);
			T.OverspeedTime += Dt;
			T.CargoIntegrity = FMath::Clamp(T.CargoIntegrity - Rate * Dt, 0.f, 100.f);
			const int32 After = ShanhaiCargo::GradeOfPct(ShanhaiCargo::PctOf(T.CargoIntegrity));
			if (T.CargoWarnCooldown <= 0.f)
			{
				T.CargoWarnCooldown = ShanhaiCargo::WarnIntervalSec;
				ShowToast(TEXT("温控告急 · 持续超速"), FString::Printf(TEXT("冷机升温 -%.1f%%/秒  ·  当前 %d%%"), Rate, ShanhaiCargo::PctOf(T.CargoIntegrity)), Amber, 2.4f);
			}
			if (After > Before)
			{
				ShowToast(After >= 2 ? TEXT("货物重损 · 送达将扣 25% 基础运费") : TEXT("货物轻损 · 送达将扣 10% 基础运费"),
					FString::Printf(TEXT("当前完好 %d%%  ·  松油门可停止升温"), ShanhaiCargo::PctOf(T.CargoIntegrity)), Amber, 2.6f);
			}
		}
	}
	else
	{
		T.BrakeHold = 0.f; T.TurnHold = 0.f; // 未知合同：不积攒
	}
}

void AShanhaiGameMode::UpdateTruckVisuals(float Dt)
{
	FTruckSim& T = Truck;
	if (!TruckRoot)
	{
		return;
	}
	const float GroundCm = (TerrainHeight(T.Pos.X, T.Pos.Y) + 0.24f) * 100.f;
	const float Idle = 0.25f * FMath::Sin((float)PlayTime * 34.f) * (0.35f + 0.65f * FMath::Clamp(FMath::Abs(T.Speed) / 8.f, 0.f, 1.f));
	const FQuat QYaw(FVector(0, 0, 1), T.Yaw);
	const FQuat QPitch(FVector(1, 0, 0), T.BodyPitch);
	const FQuat QRoll(FVector(0, 1, 0), T.BodyRoll);
	const FQuat QTruck = QYaw * QPitch * QRoll;
	TruckRoot->SetRelativeLocationAndRotation(FVector(T.Pos.X * 100.f, T.Pos.Y * 100.f, GroundCm + Idle), QTruck);

	// wheels: roll + steer
	for (FPivotRig& W : TruckWheels)
	{
		if (!W.Pivot) continue;
		const float Spin = -T.WheelSpin / FMath::Max(1.f, W.Radius * 0.01f);
		const FQuat Q = (W.bSteer ? FQuat(FVector(0, 0, 1), T.Steer) : FQuat::Identity) * FQuat(FVector(1, 0, 0), Spin);
		W.Pivot->SetRelativeRotation(Q);
	}

	// trailer
	if (TrailerRoot)
	{
		const FVector2D F(-FMath::Sin(T.Yaw), FMath::Cos(T.Yaw));
		const FVector2D Hitch = T.Pos + F * (-1.05f);
		const float HG = (TerrainHeight(Hitch.X, Hitch.Y) + 0.24f) * 100.f;
		const FQuat QTr = FQuat(FVector(0, 0, 1), T.TrailerYaw) * QPitch * QRoll;
		TrailerRoot->SetRelativeLocationAndRotation(FVector(Hitch.X * 100.f, Hitch.Y * 100.f, HG + Idle * 0.6f), QTr);
		for (FPivotRig& W : TrailerWheels)
		{
			if (!W.Pivot) continue;
			const float Spin = -T.WheelSpin / FMath::Max(1.f, W.Radius * 0.01f);
			W.Pivot->SetRelativeRotation(FQuat(FVector(1, 0, 0), Spin));
		}
	}

	// steering wheel inside the cab
	if (CabSteerPivot)
	{
		CabSteerSmoothed = FMath::FInterpTo(CabSteerSmoothed, T.Steer, Dt, 12.f);
		const FVector Axis = FVector(0.f, 0.88295f, -0.46947f);
		CabSteerPivot->SetRelativeRotation(FQuat(Axis, -CabSteerSmoothed * 8.5f));
	}
	// Visibilities follow camera view (also set when cycling, kept here for safety).
	// The trailer stays visible in first person: it is behind the cab (never in the forward view) and is what the
	// live rear-view mirrors show. Only the tractor exterior and cab interior swap with the view.
	const bool bFp = (View == EShanhaiView::First);
	if (TruckExtGroup) TruckExtGroup->SetVisibility(!bFp, true);
	if (TrailerRoot) TrailerRoot->SetVisibility(true, true);
	if (TruckIntGroup) TruckIntGroup->SetVisibility(bFp, true);
	if (MirrorPods) MirrorPods->SetVisibility(bFp, true);
}

void AShanhaiGameMode::UpdateTruckCamera(float Dt)
{
	FTruckSim& T = Truck;
	if (!CameraActor)
	{
		return;
	}
	const float G = (TerrainHeight(T.Pos.X, T.Pos.Y) + 0.24f) * 100.f;
	const FVector Pos3(T.Pos.X * 100.f, T.Pos.Y * 100.f, G);
	const FVector F3(-FMath::Sin(T.Yaw), FMath::Cos(T.Yaw), 0.f);
	const FVector R3(-FMath::Cos(T.Yaw), -FMath::Sin(T.Yaw), 0.f);
	const FQuat QYaw(FVector(0, 0, 1), T.Yaw);
	const float SpeedNorm = FMath::Clamp(FMath::Abs(T.Speed) / 22.2f, 0.f, 1.f);
	const float TNow = (float)PlayTime;

	if (View == EShanhaiView::First)
	{
		UpdateCockpitLook(Dt, !bSeatMenu);
		if (MirrorPods) MirrorPods->SetVisibility(true, true);
		// ETS2-style cockpit camera: rigidly bolted to the cab. Seat position, FOV, pitch and the roll
		// "horizontal lock" are adjustable in the F4 panel (persisted to Saved/shanhai_cockpit.txt).
		// No artificial head-bob / high-frequency eye noise; an impact only adds a short decaying jolt.
		const float IdleZ = 0.25f * FMath::Sin(TNow * 34.f) * (0.35f + 0.65f * FMath::Clamp(FMath::Abs(T.Speed) / 8.f, 0.f, 1.f));
		const float Horizon = FMath::Clamp(SeatHorizon, 0.f, 1.f);
		const FQuat QPitch(FVector(1, 0, 0), T.BodyPitch);
		const FQuat QRoll(FVector(0, 1, 0), T.BodyRoll * (1.f - Horizon));
		const FQuat QTruck = QYaw * QPitch * QRoll;
		const FVector CabBase = Pos3 + FVector(0.f, 0.f, IdleZ);
		FVector LocalEye(58.f + SeatLateral, 204.f - SeatForward, 292.f + SeatHeight);
		LocalEye.X += FMath::Sin(TNow * 67.f) * T.Shake * 0.8f;
		LocalEye.Z += FMath::Sin(TNow * 53.f + 1.1f) * T.Shake * 0.6f;
		const FVector Eye = CabBase + QTruck.RotateVector(LocalEye);
		const float PitchRad = FMath::DegreesToRadians(FMath::Clamp(SeatPitch, -20.f, 10.f));
		const FVector LocalTarget = LocalEye + FVector(0.f, 2400.f, 2400.f * FMath::Tan(PitchRad));
		const FVector Target = CabBase + QTruck.RotateVector(LocalTarget);
		FQuat QR = (Target - Eye).Rotation().Quaternion();
		// right-mouse-button free look relative to the fixed seat direction (restored smoothly on release)
		QR = QR * FQuat(FVector(0, 0, 1), LookYaw) * FQuat(FVector(0, 1, 0), LookPitch);
		if (T.Shake > 0.001f)
		{
			QR = QR * FQuat(FVector(1, 0, 0), FMath::Sin(TNow * 49.f) * T.Shake * 0.030f)
			        * FQuat(FVector(0, 1, 0), FMath::Sin(TNow * 61.f) * T.Shake * 0.022f);
		}
		CameraActor->SetActorLocationAndRotation(Eye, QR);
		const float TargetFov = FMath::Clamp(SeatFov, 45.f, 105.f);
		CamFov = bCamInit ? FMath::FInterpTo(CamFov, TargetFov, Dt, 8.f) : TargetFov;
		CameraActor->GetCameraComponent()->SetFieldOfView(CamFov);
		if (MirrorPods)
		{
			// Mirror pods live in camera space at depth 62 cm. Scaling Y/Z about the camera origin by
			// tan(fov/2)/tan(40deg) keeps them pinned to the same screen-edge spot & pixel size for any FOV.
			const float PodS = FMath::Clamp(FMath::Tan(FMath::DegreesToRadians(CamFov * 0.5f)) / 0.8391f, 0.5f, 1.6f);
			MirrorPods->SetRelativeScale3D(FVector(1.f, PodS, PodS));
		}
		bCamInit = true;
		CamPos = Eye; CamLook = Target;
		T.Shake = FMath::Max(0.f, T.Shake - Dt * 2.2f);
		UpdateTruckMirrors();
		return;
	}
	if (MirrorPods) { MirrorPods->SetVisibility(false, true); MirrorPods->SetRelativeScale3D(FVector(1.f)); }

	FVector Desired, Look;
	float TargetFov;
	if (View == EShanhaiView::Chase)
	{
		Desired = Pos3 - F3 * (260.f + SpeedNorm * 50.f) + FVector(0, 0, 760.f + SpeedNorm * 15.f) - R3 * (T.Steer * 55.f);
		Look = Pos3 + F3 * 1400.f + FVector(0, 0, 135.f);
		TargetFov = 88.f + SpeedNorm * 5.f;
	}
	else
	{
		Desired = Pos3 - F3 * 760.f + R3 * 560.f + FVector(0, 0, 420.f);
		Look = Pos3 + F3 * 440.f + R3 * 120.f + FVector(0, 0, 215.f);
		TargetFov = 74.f;
	}
	if (T.Shake > 0.001f)
	{
		Desired += FVector(FMath::Sin(TNow * 73.f), FMath::Sin(TNow * 97.f), FMath::Sin(TNow * 59.f)) * (T.Shake * 22.f);
	}
	if (!bCamInit)
	{
		CamPos = Desired; CamLook = Look; CamFov = TargetFov; bCamInit = true;
	}
	CamPos = FMath::VInterpTo(CamPos, Desired, Dt, 4.6f);
	CamLook = FMath::VInterpTo(CamLook, Look, Dt, 6.5f);
	CamFov = FMath::FInterpTo(CamFov, TargetFov, Dt, 3.0f);
	CameraActor->SetActorLocationAndRotation(CamPos, (CamLook - CamPos).Rotation());
	CameraActor->GetCameraComponent()->SetFieldOfView(CamFov);
	T.Shake = FMath::Max(0.f, T.Shake - Dt * 2.2f);
}

// =====================================================================================================================
//  COCKPIT EXTRAS: live SceneCapture rear-view mirrors, right-mouse free look
// =====================================================================================================================
void AShanhaiGameMode::BuildTruckCockpitExtras()
{
	if (bCockpitBuilt || !CameraActor || MirrorPods)
	{
		return;
	}
	UMaterialInterface* MatMirror = ShanhaiAssets::LoadMaterial(TEXT("M_MirrorScreen"));
	UMaterialInterface* MatDark = ShanhaiAssets::LoadMaterial(TEXT("M_RoofDark"));
	UProceduralMeshComponent* Proc = NewObject<UProceduralMeshComponent>(CameraActor, TEXT("TruckMirrorPods"));
	Proc->SetMobility(EComponentMobility::Movable);
	Proc->SetupAttachment(CameraActor->GetRootComponent());
	Proc->RegisterComponent();
	Proc->SetCastShadow(false);

	// Two small live mirror pods fixed in camera space (X forward, Y right, Z up, cm). They sit at the upper
	// left / right edges of the first-person frame, outboard of the road view and below the HUD header.
	FShanhaiMeshBuf BufL, BufR, BufBez;
	const float Dist = 62.f;
	const float HalfW = 8.0f, HalfH = 6.25f, Cz = 8.0f, Cy = 41.0f;
	for (int32 i = 0; i < 2; ++i)
	{
		const float Side = i == 0 ? -1.f : 1.f; // screen right = +Y
		const float Cx = Dist, Cc = Side * Cy;
		FShanhaiMeshBuf& B = i == 0 ? BufL : BufR;
		B.AddQuad(FVector(Cx, Cc - HalfW, Cz + HalfH), FVector(Cx, Cc + HalfW, Cz + HalfH),
		          FVector(Cx, Cc + HalfW, Cz - HalfH), FVector(Cx, Cc - HalfW, Cz - HalfH),
		          FVector2D(0, 0), FVector2D(1, 0), FVector2D(1, 1), FVector2D(0, 1), FLinearColor::White);
		// dark bezel + short mounting stalk, just behind the screen
		const float BX = Cx + 0.35f;
		const float BW = HalfW + 1.15f, BH = HalfH + 1.15f;
		BufBez.AddQuad(FVector(BX, Cc - BW, Cz + BH), FVector(BX, Cc + BW, Cz + BH),
		               FVector(BX, Cc + BW, Cz - BH), FVector(BX, Cc - BW, Cz - BH),
		               FVector2D(0, 0), FVector2D(1, 0), FVector2D(1, 1), FVector2D(0, 1), FLinearColor::White);
		BufBez.AddBox(FTransform(FRotator(0.f, 0.f, 0.f), FVector(Cx + 0.9f, Cc, Cz - BH - 1.7f)), FVector(0.55f, 2.4f, 1.8f), FLinearColor::White, 1.f);
	}

	for (int32 i = 0; i < 2; ++i)
	{
		UTextureRenderTarget2D* RT = NewObject<UTextureRenderTarget2D>(this, i == 0 ? TEXT("MirrorRT_L") : TEXT("MirrorRT_R"));
		RT->RenderTargetFormat = RTF_RGBA8;
		RT->ClearColor = FLinearColor(0.02f, 0.025f, 0.03f, 1.f);
		RT->bAutoGenerateMips = false;
		RT->InitAutoFormat(512, 384);
		RT->UpdateResourceImmediate(true);
		MirrorRT[i] = RT;

		UMaterialInstanceDynamic* MID = UMaterialInstanceDynamic::Create(MatMirror ? MatMirror : MatDark, this);
		if (MID)
		{
			MID->SetTextureParameterValue(TEXT("MirrorTex"), RT);
		}
		MirrorMID[i] = MID;

		USceneCaptureComponent2D* Cap = NewObject<USceneCaptureComponent2D>(this, i == 0 ? TEXT("MirrorCap_L") : TEXT("MirrorCap_R"));
		Cap->RegisterComponent();
		Cap->TextureTarget = RT;
		Cap->CaptureSource = ESceneCaptureSource::SCS_FinalColorLDR;
		Cap->FOVAngle = 58.f;
		Cap->bCaptureEveryFrame = false;
		Cap->bCaptureOnMovement = false;
		Cap->bAlwaysPersistRenderingState = true;
		Cap->ShowFlags.SetMotionBlur(false);
		Cap->ShowFlags.SetVignette(false);
		MirrorCap[i] = Cap;
	}

	if (BufL.NumVerts() && MirrorMID[0]) BufL.Build(Proc, 0, MirrorMID[0], false);
	if (BufR.NumVerts() && MirrorMID[1]) BufR.Build(Proc, 1, MirrorMID[1], false);
	if (BufBez.NumVerts() && MatDark) BufBez.Build(Proc, 2, MatDark, false);
	Proc->SetVisibility(false, true);
	MirrorPods = Proc;
	bCockpitBuilt = true;
}

void AShanhaiGameMode::UpdateTruckMirrors()
{
	FTruckSim& T = Truck;
	if (!MirrorCap[0] || !MirrorCap[1])
	{
		return;
	}
	// capture cameras sit just outside the cab on each side, behind the driver's shoulder, looking rearward and
	// slightly outboard/down: the trailer side + the lane behind both show up in the mirror.
	const float G = (TerrainHeight(T.Pos.X, T.Pos.Y) + 0.24f) * 100.f;
	const FVector Pos3(T.Pos.X * 100.f, T.Pos.Y * 100.f, G);
	const FQuat QYaw(FVector(0, 0, 1), T.Yaw);
	for (int32 i = 0; i < 2; ++i)
	{
		const float Side = i == 0 ? 1.f : -1.f; // i=0 left mirror (truck local +X = left)
		const FVector LocalPos(Side * 156.f, 30.f, 306.f);
		const FVector LocalDir = FVector(Side * 0.155f, -0.978f, -0.075f).GetSafeNormal();
		const FVector WPos = Pos3 + QYaw.RotateVector(LocalPos);
		const FVector WDir = QYaw.RotateVector(LocalDir);
		MirrorCap[i]->SetWorldLocationAndRotation(WPos, WDir.Rotation());
		MirrorCap[i]->CaptureScene();
	}
}

void AShanhaiGameMode::UpdateCockpitLook(float Dt, bool bCanLook)
{
	if (PC && bCanLook && PC->IsInputKeyDown(EKeys::RightMouseButton))
	{
		if (!bLookWasHeld)
		{
			LookMousePrev = MousePos;
			bLookWasHeld = true;
		}
		const FVector2D D = MousePos - LookMousePrev;
		LookMousePrev = MousePos;
		// 1440x900 design space: ~0.17 deg/px yaw, ~0.14 deg/px pitch; clamped so you can look at the mirrors
		// and side windows but never spin the head around unnaturally.
		LookYaw = FMath::Clamp(LookYaw + (float)D.X * 0.0030f, -1.95f, 1.95f);
		LookPitch = FMath::Clamp(LookPitch + (float)D.Y * 0.0024f, -0.40f, 0.52f);
	}
	else
	{
		bLookWasHeld = false;
		if (AutoScript == EAutoScript::None)
		{
			LookYaw = FMath::FInterpTo(LookYaw, 0.f, Dt, 7.f);
			LookPitch = FMath::FInterpTo(LookPitch, 0.f, Dt, 7.f);
		}
	}
}

// =====================================================================================================================
//  HAI SHAN EXPRESSWAY (third scene): same truck + depots, wide 4-lane divided road, gantries & traffic
// =====================================================================================================================
void AShanhaiGameMode::StartHighway()
{
	State = EShanhaiState::Playing;
	Mode = EShanhaiMode::Truck;
	bHighwayScene = true;
	bCoastalScene = false;
	bCityScene = false;
	Career.ActiveContract = TEXT("hw_express");
	View = EShanhaiView::Chase;
	bCamInit = false;
	PlayTime = 0.f; ShakeAmt = 0.f;
	bSeatMenu = false;
	ClearStage();
	if (MirrorPods) MirrorPods->SetVisibility(false, true);
	if (SndClick) UGameplayStatics::PlaySound2D(this, SndClick, 0.45f * MasterVolume, 1.0f);
	BuildTruckWorld();
	ResetTruckSim();
	ShowToast(TEXT("山海高速 SH-EX · 出发"), TEXT("海港冷链仓 → 云岭配送中心  ·  双向四车道  ·  留意车流"), Amber, 3.6f);
	ApplyMood(EShanhaiMode::Truck);
	if (PC) PC->bShowMouseCursor = true; // M5.2 DEF-02: cursor stays visible while driving for the HUD buttons
	HintOverride.Reset();
}

// ---------------------------------------------------------------------------------------------------------------------
//  AI traffic (M3.1 behaviour, M3.2 visuals): the same seeded 12-car / 8-car layouts drive along the active TruckRoute,
//  now drawn with real CC0 PBR vehicle models (mint.gg, imported under /Game/Shanhai/veh; see ShanhaiVehicles.h and
//  public/models/vehicles/SOURCES.md) instead of the old code-drawn two-box cars.
//  Only the visual representation changed: every FTrafficCar keeps its exact seeded S / Speed / Lat, the RNG draw order
//  is preserved, and bYield / bEvade / Base* / Cur* logic in UpdateTraffic is untouched.
//  Mountain/coast: 3 same-direction cars ahead + 5 oncoming in the opposite lane.
//  Expressway: 6 cars on our carriageway (inner fast / outer slow lanes) + 6 oncoming on the other carriageway.
//  City: urban mix (taxis, sedans, hatchbacks, SUV, cargo van) around the boulevard traffic.
// ---------------------------------------------------------------------------------------------------------------------
void AShanhaiGameMode::BuildTraffic()
{
	TrafficRoot = MakeGroup(TEXT("TrafficRoot"), StageRoot);
	TrafficCars.Reset();
	TrafficComps.Reset();
	FRandomStream Rnd(447721); // same seed as M3.1 -> identical speeds / gaps / self-test dynamics
	const float StartS = 22.f;
	const int32 N = bHighwayScene ? 12 : 8;
	// Fleet assignment (21 imported models in total; the city-only models - blue-city-bus, red-city-bus, refrigerated
	// delivery van, black crossover SUV, yellow sedan, compact cargo van - also appear in ShanhaiCity.cpp's static set).
	// Highway: even = inner fast lane (+2.35), odd = outer slow lane (+6.2); oncoming mirrored to -2.35 / -6.2.
	static const TCHAR* HwKeys[12] = {
		TEXT("veh/teal-sedan-car"), TEXT("veh/white-delivery-van"), TEXT("veh/red-sedan-car"), TEXT("veh/yellow-minivan"),
		TEXT("veh/gray-crossover-suv"), TEXT("veh/passenger-minibus"), TEXT("veh/blue-sedan-car"), TEXT("veh/compact-cargo-van"),
		TEXT("veh/white-crossover-suv"), TEXT("veh/minivan"), TEXT("veh/blue-hatchback-car"), TEXT("veh/red-city-bus") };
	// Other roads: index 0-2 same direction, 3-7 oncoming. Mountain = cold-chain trunk road, coast = seaside run, city = urban.
	static const TCHAR* MtnKeys[8] = {
		TEXT("veh/blue-sedan-car"), TEXT("veh/gray-crossover-suv"), TEXT("veh/white-delivery-van"), TEXT("veh/red-sedan-car"),
		TEXT("veh/silver-sedan-car"), TEXT("veh/teal-compact-hatchback"), TEXT("veh/blue-suv"), TEXT("veh/compact-cargo-van") };
	static const TCHAR* CoastKeys[8] = {
		TEXT("veh/teal-sedan-car"), TEXT("veh/yellow-electric-hatchback"), TEXT("veh/white-crossover-suv"), TEXT("veh/blue-hatchback-car"),
		TEXT("veh/white-taxi-sedan"), TEXT("veh/minivan"), TEXT("veh/red-sedan-car"), TEXT("veh/white-delivery-van") };
	static const TCHAR* CityKeys[8] = {
		TEXT("veh/white-taxi-sedan"), TEXT("veh/silver-sedan-car"), TEXT("veh/yellow-electric-hatchback"), TEXT("veh/blue-sedan-car"),
		TEXT("veh/gray-crossover-suv"), TEXT("veh/red-sedan-car"), TEXT("veh/white-taxi-sedan"), TEXT("veh/compact-cargo-van") };
	const TCHAR* const* Keys = bHighwayScene ? HwKeys : (bCityScene ? CityKeys : (bCoastalScene ? CoastKeys : MtnKeys));
	for (int32 i = 0; i < N; ++i)
	{
		FTrafficCar C;
		const bool bOn = bHighwayScene ? (i >= 6) : (i >= 3);
		C.bOncoming = bOn;
		if (bHighwayScene)
		{
			// our side: even = inner fast lane (+2.35), odd = outer slow lane (+6.2)
			// opposite side: even = inner fast (-2.35), odd = outer slow (-6.2)
			C.Lat = (i % 2 == 0) ? (bOn ? -2.35f : 2.35f) : (bOn ? -6.2f : 6.2f);
			if (bOn) { C.Speed = (i % 2 == 0) ? 19.f + Rnd.FRand() * 3.f : 15.f + Rnd.FRand() * 2.f; C.S = StartS + 150.f + (i - 6) * 62.f; }
			else if (i % 2 == 0) { C.Speed = 23.f + Rnd.FRand() * 3.f; C.S = StartS + 210.f + (i / 2) * 130.f; }
			else { C.Speed = 14.5f + Rnd.FRand() * 2.f; C.S = StartS + 60.f + (i / 2) * 70.f; }
		}
		else
		{
			C.Lat = bOn ? -1.85f : 1.85f;
			if (bOn) { C.Speed = 12.5f + Rnd.FRand() * 4.5f; C.S = StartS + 95.f + (i - 3) * 62.f; }
			else { C.Speed = 13.5f + Rnd.FRand() * 2.2f; C.S = StartS + 62.f + i * 46.f; }
		}
		// Keep the old build's RNG consumption exactly (body colour 0..7, van flag, 3 box-scale jitters) so every car
		// keeps the same seeded speed and gap that the traffic self-test was tuned against.
		Rnd.RandRange(0, 7);
		Rnd.FRand();
		Rnd.FRand(); Rnd.FRand(); Rnd.FRand();

		const ShanhaiVehicles::FSpec* Spec = ShanhaiVehicles::FindSpec(FString(Keys[i]));
		if (!Spec)
		{
			Spec = &ShanhaiVehicles::Catalog()[0];
		}
		const FVector Scale = ShanhaiVehicles::ScaleFor(*Spec);
		C.VehKey = Spec->Key;
		C.VehYawOff = Spec->YawOff;
		C.ScaleX = Scale.X; C.ScaleY = Scale.Y; C.ScaleZ = Scale.Z;
		C.VehBottom = ShanhaiVehicles::BottomDropM(*Spec, Scale);
		// M3.1: remember the base lane/speed; Cur* are what UpdateTraffic actually drives with
		C.BaseSpeed = C.Speed; C.CurSpeed = C.Speed; C.TargetSpeed = C.Speed;
		C.BaseLat = C.Lat; C.CurLat = C.Lat; C.LatTarget = C.Lat;
		// Real PBR vehicle: movable, no collision, cast shadow (M3.2: real cars need contact shadows; 12 cars / 8 cars only)
		UStaticMeshComponent* Comp = MakeMeshComp(C.VehKey, TEXT(""), TrafficRoot, FTransform::Identity, /*bShadow*/true);
		if (!Comp)
		{
			UE_LOG(LogTemp, Warning, TEXT("[Shanhai][Traffic] vehicle mesh missing for %s (car %d) - traffic car skipped"), *C.VehKey, i);
			continue;
		}
		TrafficCars.Add(C);
		TrafficComps.Add(Comp);
		if (bAutoTrafficTest)
		{
			UE_LOG(LogTemp, Display, TEXT("[Shanhai][Traffic] spawn car=%d oncoming=%d s=%.1f lat=%.2f speed=%.2f model=%s size=%.2fx%.2fx%.2fm scale=%.2f/%.2f/%.2f"), i, C.bOncoming ? 1 : 0, C.S, C.Lat, C.Speed, *C.VehKey, Spec->Wid, Spec->Len, Spec->Hgt, C.ScaleX, C.ScaleY, C.ScaleZ);
		}
	}
	TrafficCheckTicks = 0; TrafficOverlapsPlayer = 0; TrafficOverlapsCarCar = 0; TrafficOverlapsOncoming = 0;
	TrafficYields = 0; TrafficEvades = 0;
	TrafficMinGapPlayer = 999.f; TrafficMinGapCarCar = 999.f; TrafficMinLatPlayer = 999.f; TrafficMinGapOncoming = 999.f;
	TrafficMaxYieldLat = 0.f; TrafficMaxEvadeOffset = 0.f; TrafficTraceT = 0.f;
	UpdateTraffic(0.f);
}

void AShanhaiGameMode::UpdateTraffic(float Dt)
{
	if (!TrafficRoot || TrafficCars.Num() == 0)
	{
		return;
	}
	const float L = TruckRoute.Length;
	const int32 N = TrafficCars.Num();
	auto PlaceCar = [&](int32 i)
	{
		FTrafficCar& C = TrafficCars[i];
		const FShanhaiRouteFrame F = TruckRoute.FrameAt(C.S);
		const FVector2D P = F.Pos + F.Right * C.CurLat;
		// Road surface: the mountain / highway / coast road ribbon sits 0.245 m above TerrainHeight; the flat city
		// boulevard is at Z = 0 (TerrainHeight returns 0 there and no +0.245 lift applies). Pivot = road + model tyre drop.
		const float RoadZ = bCityScene ? 0.f : (TerrainHeight(P.X, P.Y) + 0.245f);
		const float Z = RoadZ + C.VehBottom + 0.005f; // +5 mm contact margin so the tyres sit on, not in, the asphalt
		const float Yaw = F.Yaw + (C.bOncoming ? PI : 0.f) + C.VehYawOff;
		if (TrafficComps.IsValidIndex(i) && TrafficComps[i])
		{
			TrafficComps[i]->SetRelativeLocationAndRotation(FVector(P.X * 100.f, P.Y * 100.f, Z * 100.f), FQuat(FVector(0, 0, 1), Yaw));
			TrafficComps[i]->SetRelativeScale3D(FVector(C.ScaleX, C.ScaleY, C.ScaleZ));
		}
	};

	// ---- init pass (BuildTraffic -> UpdateTraffic(0.f)): base values only; no AI, no division by Dt ----
	if (Dt <= 0.f)
	{
		for (int32 i = 0; i < N; ++i)
		{
			FTrafficCar& C = TrafficCars[i];
			C.CurSpeed = C.BaseSpeed;
			C.CurLat = C.BaseLat;
			C.TargetSpeed = C.BaseSpeed;
			C.LatTarget = C.BaseLat;
			C.bYield = false;
			C.bEvade = false;
			PlaceCar(i);
		}
		return;
	}

	const float DtC = FMath::Clamp(Dt, 0.f, 0.05f);
	const float PlayerS = Truck.S;
	const float PlayerLat = Truck.Lateral;
	const float PlayerSpeed = FMath::Max(0.f, Truck.Speed);
	const bool bPlayerOncomingSide = PlayerLat < -0.4f;
	// road edges for lateral offsets: asphalt half-width 10.2 (highway) / 5.0 (other roads), lane paint at 8.25 / 4.52
	const float OncomingLatMin = bHighwayScene ? -8.8f : -4.8f;
	const float OncomingLatMax = bHighwayScene ? -1.2f : -0.8f;
	const float OurLatMax = bHighwayScene ? 8.6f : 4.4f;

	TArray<bool> WasYield, WasEvade;
	WasYield.SetNumZeroed(N);
	WasEvade.SetNumZeroed(N);
	for (int32 i = 0; i < N; ++i)
	{
		WasYield[i] = TrafficCars[i].bYield;
		WasEvade[i] = TrafficCars[i].bEvade;
		TrafficCars[i].TargetSpeed = TrafficCars[i].BaseSpeed;
		TrafficCars[i].LatTarget = TrafficCars[i].BaseLat;
		TrafficCars[i].bYield = false;
		TrafficCars[i].bEvade = false;
	}

	// ---------------- 1a) oncoming cars: smooth lateral evade when the player is on their side of the road ----------------
	for (int32 i = 0; i < N; ++i)
	{
		FTrafficCar& C = TrafficCars[i];
		if (!C.bOncoming)
		{
			continue;
		}
		const float dS = C.S - PlayerS;
		const float Range = (C.BaseLat < -4.f) ? 84.f : 72.f; // outer lane reacts earlier so the inner lane has room
		if (bPlayerOncomingSide && dS > -26.f && dS < Range)
		{
			const float Offset = bHighwayScene ? ((C.BaseLat < -4.f) ? 2.4f : 3.75f) : 2.95f;
			float LT = FMath::Clamp(C.BaseLat - Offset, OncomingLatMin, OncomingLatMax);
			// never swerve into an oncoming car in the lane further out that is not evading itself
			for (int32 j = 0; j < N; ++j)
			{
				if (j == i) continue;
				const FTrafficCar& O = TrafficCars[j];
				if (!O.bOncoming || O.BaseLat > C.BaseLat - 0.1f) continue;
				if (FMath::Abs(O.S - C.S) < 12.f && !WasEvade[j])
				{
					LT = FMath::Max(LT, O.CurLat + 2.0f);
				}
			}
			C.LatTarget = FMath::Clamp(LT, OncomingLatMin, OncomingLatMax);
			C.bEvade = true;
		}
	}

	// ---------------- 1b) same-direction lanes: yield / follow targets ----------------
	// lane 0 = inner/only lane, lane 1 = highway outer slow lane; both sorted by S ascending (rear -> front)
	TArray<int32> LaneIdx[2];
	for (int32 i = 0; i < N; ++i)
	{
		if (TrafficCars[i].bOncoming) continue;
		LaneIdx[(bHighwayScene && TrafficCars[i].BaseLat > 4.f) ? 1 : 0].Add(i);
	}
	for (int32 Lane = 0; Lane < 2; ++Lane)
	{
		TArray<int32>& Idx = LaneIdx[Lane];
		if (Idx.Num() == 0) continue;
		Idx.Sort([this](int32 A, int32 B) { return TrafficCars[A].S < TrafficCars[B].S; });
		const bool bPlayerLane = FMath::Abs(TrafficCars[Idx[0]].BaseLat - PlayerLat) < 1.9f;
		// (A) push chain: the car ahead of the player yields (matches the player's speed, opens the gap back to ~16 m);
		//     when it closes on the next car ahead in the lane, that car is pulled into the chain too.
		if (bPlayerLane)
		{
			bool bChain = true;
			float PrevS = PlayerS, PrevSpeed = PlayerSpeed;
			int32 Ahead = 0;
			for (int32 k = 0; k < Idx.Num(); ++k)
			{
				FTrafficCar& C = TrafficCars[Idx[k]];
				if (C.S <= PlayerS) continue;
				const float Gap = C.S - PrevS;
				bool bOk = false;
				if (bChain && Gap < 40.f)
				{
					if (WasYield[Idx[k]]) bOk = (Gap < 38.f) && (PrevSpeed + 3.0f > C.CurSpeed);
					else bOk = (Gap < 30.f) && (PrevSpeed + 0.5f > C.CurSpeed);
				}
				if (!bOk) { bChain = false; continue; }
				const float Desired = (Ahead == 0) ? 16.f : 14.f;
				C.bYield = true;
				C.TargetSpeed = FMath::Max(C.BaseSpeed, PrevSpeed + FMath::Clamp((Desired - Gap) * 0.7f, 0.f, 7.f));
				if (Gap < 34.f)
				{
					// ease toward the road side while being tailgated (0.9 m max, stays inside the lane paint)
					C.LatTarget = FMath::Min(C.BaseLat + 0.9f * FMath::Clamp((34.f - Gap) / 14.f, 0.f, 1.f), OurLatMax);
				}
				PrevS = C.S; PrevSpeed = C.TargetSpeed; ++Ahead;
			}
		}
		// (B) front -> back: normal car-car following + the car behind the player follows the truck (never pushes into it)
		for (int32 k = Idx.Num() - 1; k >= 0; --k)
		{
			FTrafficCar& C = TrafficCars[Idx[k]];
			const int32 Front = (k + 1 < Idx.Num()) ? Idx[k + 1] : -1;
			if (Front >= 0)
			{
				const FTrafficCar& F = TrafficCars[Front];
				const float GapA = F.S - C.S;
				const bool bPlayerBetween = bPlayerLane && C.S < PlayerS && PlayerS < F.S;
				if (!bPlayerBetween && GapA > 0.f && GapA < 34.f)
				{
					C.TargetSpeed = FMath::Min(C.TargetSpeed, F.TargetSpeed + FMath::Clamp((GapA - 12.f) * 0.5f, -4.f, 2.5f));
				}
			}
			if (bPlayerLane && C.S < PlayerS)
			{
				const bool bCarBetween = (Front >= 0) && TrafficCars[Front].S < PlayerS;
				if (!bCarBetween)
				{
					// follow the truck at ~17 m behind the tractor origin (the trailer is ~13 m long; hard floor 15.5 m)
					const float RearGap = PlayerS - C.S;
					if (RearGap < 32.f)
					{
						C.TargetSpeed = FMath::Min(C.TargetSpeed, PlayerSpeed + FMath::Clamp((RearGap - 17.f) * 0.6f, -7.f, 4.f));
					}
				}
			}
			C.TargetSpeed = FMath::Clamp(C.TargetSpeed, 0.f, 36.f);
		}
	}

	// ---------------- 2) integrate speeds & positions (limited acceleration; speed never negative) ----------------
	for (int32 i = 0; i < N; ++i)
	{
		FTrafficCar& C = TrafficCars[i];
		C.CurSpeed = FMath::FInterpConstantTo(C.CurSpeed, C.TargetSpeed, DtC, C.TargetSpeed > C.CurSpeed ? 4.5f : 6.5f);
		C.CurSpeed = FMath::Clamp(C.CurSpeed, 0.f, 36.f);
		C.S += (C.bOncoming ? -1.f : 1.f) * C.CurSpeed * DtC;
	}

	// ---------------- 3) longitudinal safety nets (hard floors; the controllers above make these rare) ----------------
	for (int32 Lane = 0; Lane < 2; ++Lane)
	{
		TArray<int32>& Idx = LaneIdx[Lane];
		if (Idx.Num() == 0) continue;
		Idx.Sort([this](int32 A, int32 B) { return TrafficCars[A].S > TrafficCars[B].S; }); // front -> back
		const bool bPlayerLane = FMath::Abs(TrafficCars[Idx[0]].BaseLat - PlayerLat) < 1.9f;
		int32 Split = 0;
		if (bPlayerLane)
		{
			while (Split < Idx.Num() && TrafficCars[Idx[Split]].S > PlayerS) ++Split;
			// cars ahead of the player: nearest stays >= 9.2 m ahead, each next one >= 7.2 m ahead of its leader
			float Floor = PlayerS + 9.2f;
			float LeaderSpeed = PlayerSpeed;
			for (int32 k = Split - 1; k >= 0; --k)
			{
				FTrafficCar& C = TrafficCars[Idx[k]];
				if (C.S < Floor) { C.S = Floor; C.CurSpeed = FMath::Max(C.CurSpeed, LeaderSpeed); }
				Floor = C.S + 7.2f;
				LeaderSpeed = C.CurSpeed;
			}
			// cars behind the player: nearest stays >= 15.5 m behind the tractor origin (trailer + margin), then 7.2 m apart
			float Ceil = PlayerS - 15.5f;
			float FollowerSpeed = PlayerSpeed;
			for (int32 k = Split; k < Idx.Num(); ++k)
			{
				FTrafficCar& C = TrafficCars[Idx[k]];
				if (C.S > Ceil) { C.S = Ceil; C.CurSpeed = FMath::Min(C.CurSpeed, FollowerSpeed); }
				Ceil = C.S - 7.2f;
				FollowerSpeed = C.CurSpeed;
			}
			// remaining car-car pairs (skip the one pair that straddles the player)
			for (int32 k = 1; k < Idx.Num(); ++k)
			{
				if (k == Split) continue;
				FTrafficCar& Rear = TrafficCars[Idx[k]];
				const FTrafficCar& Front = TrafficCars[Idx[k - 1]];
				if (Rear.S > Front.S - 7.2f) { Rear.S = Front.S - 7.2f; Rear.CurSpeed = FMath::Min(Rear.CurSpeed, Front.CurSpeed); }
			}
		}
		else
		{
			for (int32 k = 1; k < Idx.Num(); ++k)
			{
				FTrafficCar& Rear = TrafficCars[Idx[k]];
				const FTrafficCar& Front = TrafficCars[Idx[k - 1]];
				if (Rear.S > Front.S - 7.2f) { Rear.S = Front.S - 7.2f; Rear.CurSpeed = FMath::Min(Rear.CurSpeed, Front.CurSpeed); }
			}
		}
	}

	// ---------------- 4) wrap-around (same thresholds / destinations as the old visual-only traffic) + state reset ----------------
	for (int32 i = 0; i < N; ++i)
	{
		FTrafficCar& C = TrafficCars[i];
		float NewS = C.S;
		bool bW = false;
		if (bHighwayScene)
		{
			if (!C.bOncoming) { if (C.S > L - 22.f) { NewS = 26.f + i * 23.f; bW = true; } }
			else { if (C.S < 20.f) { NewS = L - 30.f - (float)((i * 31) % 180); bW = true; } }
		}
		else
		{
			if (!C.bOncoming) { if (C.S > L - 18.f) { NewS = 34.f + (float)((i * 31) % 130); bW = true; } }
			else { if (C.S < 18.f) { NewS = L - 26.f - (float)((i * 47) % 280); bW = true; } }
		}
		if (bW)
		{
			// a recycled car must not pop out right on top of the player
			if (FMath::Abs(NewS - PlayerS) < 32.f)
			{
				NewS = C.bOncoming ? FMath::Max(30.f, NewS - 70.f) : FMath::Min(L - 40.f, NewS + 55.f);
			}
			C.S = NewS;
			C.CurLat = C.BaseLat; C.LatTarget = C.BaseLat;
			C.CurSpeed = C.BaseSpeed; C.TargetSpeed = C.BaseSpeed;
			C.bYield = false; C.bEvade = false;
			WasYield[i] = false; WasEvade[i] = false;
		}
	}

	// ---------------- 5) lateral smoothing + clamp to route + place meshes ----------------
	for (int32 i = 0; i < N; ++i)
	{
		FTrafficCar& C = TrafficCars[i];
		C.CurLat = FMath::FInterpTo(C.CurLat, C.LatTarget, DtC, C.bOncoming ? 3.4f : 2.6f);
		C.S = FMath::Clamp(C.S, 8.f, L - 12.f);
		PlaceCar(i);
	}

	// ---------------- 6) traffic self-test instrumentation (only the `traffic` script sets bAutoTrafficTest) ----------------
	if (bAutoTrafficTest)
	{
		TrafficCheckTicks++;
		for (int32 i = 0; i < N; ++i)
		{
			const FTrafficCar& C = TrafficCars[i];
			const float dS = FMath::Abs(C.S - PlayerS);
			const float dLat = FMath::Abs(C.CurLat - PlayerLat);
			if (dLat < 1.9f) TrafficMinGapPlayer = FMath::Min(TrafficMinGapPlayer, dS);
			if (dS < 7.5f) TrafficMinLatPlayer = FMath::Min(TrafficMinLatPlayer, dLat);
			if (dS < 7.5f && dLat < 1.6f) TrafficOverlapsPlayer++;
			if (C.bYield) TrafficMaxYieldLat = FMath::Max(TrafficMaxYieldLat, C.CurLat - C.BaseLat);
			if (C.bEvade) TrafficMaxEvadeOffset = FMath::Max(TrafficMaxEvadeOffset, C.BaseLat - C.CurLat);
			if (C.bYield && !WasYield[i])
			{
				TrafficYields++;
				UE_LOG(LogTemp, Display, TEXT("[Shanhai][Traffic] yield car=%d s=%.1f gap=%.2f playerS=%.1f playerSpeed=%.2f carSpeed=%.2f baseSpeed=%.2f"), i, C.S, C.S - PlayerS, PlayerS, PlayerSpeed, C.CurSpeed, C.BaseSpeed);
			}
			if (C.bEvade && !WasEvade[i])
			{
				TrafficEvades++;
				UE_LOG(LogTemp, Display, TEXT("[Shanhai][Traffic] evade car=%d s=%.1f dS=%.2f baseLat=%.2f curLat=%.2f playerLat=%.2f"), i, C.S, C.S - PlayerS, C.BaseLat, C.CurLat, PlayerLat);
			}
		}
		for (int32 i = 0; i < N; ++i)
		{
			for (int32 j = i + 1; j < N; ++j)
			{
				const FTrafficCar& A = TrafficCars[i];
				const FTrafficCar& B = TrafficCars[j];
				if (A.bOncoming != B.bOncoming) continue;
				const float dS = FMath::Abs(A.S - B.S);
				const float dLat = FMath::Abs(A.CurLat - B.CurLat);
				if (!A.bOncoming)
				{
					if (FMath::Abs(A.BaseLat - B.BaseLat) > 1.2f) continue; // different lanes
					if (dS < 40.f) TrafficMinGapCarCar = FMath::Min(TrafficMinGapCarCar, dS);
					if (dS < 6.5f) TrafficOverlapsCarCar++;
				}
				else
				{
					if (dS < 40.f) TrafficMinGapOncoming = FMath::Min(TrafficMinGapOncoming, dS);
					if (dS < 6.5f && dLat < 1.6f) TrafficOverlapsOncoming++;
				}
			}
		}
		TrafficTraceT += DtC;
		if (TrafficTraceT >= 1.f)
		{
			TrafficTraceT = 0.f;
			UE_LOG(LogTemp, Display, TEXT("[Shanhai][Traffic] trace ticks=%d playerS=%.1f playerLat=%.2f playerSpeed=%.2f minGapPlayer=%.2f minLatPlayer=%.2f overlapsPlayer=%d minGapCarCar=%.2f yields=%d evades=%d"),
				TrafficCheckTicks, PlayerS, PlayerLat, PlayerSpeed, TrafficMinGapPlayer, TrafficMinLatPlayer, TrafficOverlapsPlayer, TrafficMinGapCarCar, TrafficYields, TrafficEvades);
		}
	}
}

// =====================================================================================================================
//  M2.2 COASTAL SEA: one large animated-looking water sheet east of the coastal road (terrain already drops to -6.2 there).
// =====================================================================================================================
void AShanhaiGameMode::BuildCoastalSea()
{
	UMaterialInterface* MatWater = ShanhaiAssets::LoadMaterial(TEXT("M_Water"));
	if (!MatWater)
	{
		UE_LOG(LogTemp, Warning, TEXT("[Shanhai] M_Water missing — coastal sea skipped"));
		return;
	}
	UProceduralMeshComponent* Proc = MakeProc(TEXT("CoastalSea"));
	Proc->SetCastShadow(false);
	FShanhaiMeshBuf Buf;
	Buf.bNoShadow = true;
	const float Z = -5.78f;
	const float X0 = 20.f, X1 = 940.f, Y0 = -1320.f, Y1 = 430.f;
	const int32 NX = 22, NY = 40;
	for (int32 iy = 0; iy < NY; ++iy)
	{
		const float YA = FMath::Lerp(Y0, Y1, (float)iy / NY), YB = FMath::Lerp(Y0, Y1, (float)(iy + 1) / NY);
		for (int32 ix = 0; ix < NX; ++ix)
		{
			const float XA = FMath::Lerp(X0, X1, (float)ix / NX), XB = FMath::Lerp(X0, X1, (float)(ix + 1) / NX);
			Buf.AddQuad(FVector(XA * 100.f, YA * 100.f, Z * 100.f), FVector(XB * 100.f, YA * 100.f, Z * 100.f),
				FVector(XB * 100.f, YB * 100.f, Z * 100.f), FVector(XA * 100.f, YB * 100.f, Z * 100.f),
				FVector2D(XA / 70.f, YA / 70.f), FVector2D(XB / 70.f, YA / 70.f), FVector2D(XB / 70.f, YB / 70.f), FVector2D(XA / 70.f, YB / 70.f));
		}
	}
	Buf.Build(Proc, 0, MatWater);
}

// M2.2b: landmark set for the coastal road — a red/white striped lighthouse on a sea rock plus a moored fishing boat.
void AShanhaiGameMode::BuildCoastalLandmarks()
{
	UMaterialInterface* MatVP = ShanhaiAssets::LoadMaterial(TEXT("M_VertexPaint"));
	UMaterialInterface* MatGold = ShanhaiAssets::LoadMaterial(TEXT("M_Gold"));
	if (!MatVP)
	{
		return;
	}
	UProceduralMeshComponent* Fur = MakeProc(TEXT("CoastLandmarks"));
	UProceduralMeshComponent* Lamp = MakeProc(TEXT("CoastLamps"));
	FShanhaiMeshBuf B, Glow;
	const float L = TruckRoute.Length;
	const float SL = FMath::Clamp(182.f, 120.f, L - 150.f);
	const float SB = FMath::Clamp(246.f, 160.f, L - 110.f);
	auto BoxW = [&](const FVector& CenterCm, const FVector& HalfCm, const FLinearColor& Col, const FQuat& Q = FQuat::Identity)
	{
		B.AddBox(FTransform(Q, CenterCm), HalfCm, Col, 2.f);
	};
	const FLinearColor Rock(0.24f, 0.22f, 0.20f), RockDark(0.16f, 0.15f, 0.14f), White(0.82f, 0.80f, 0.74f), Red(0.58f, 0.09f, 0.07f), Dark(0.05f, 0.05f, 0.05f);
	const FLinearColor Wood(0.17f, 0.11f, 0.065f), WoodDark(0.09f, 0.06f, 0.04f), Cream(0.72f, 0.66f, 0.54f), Blue(0.08f, 0.16f, 0.26f), Warm(1.0f, 0.84f, 0.52f);

	// ---------------- lighthouse on an islet ~36 m seaward of the road
	{
		const FShanhaiRouteFrame F = TruckRoute.FrameAt(SL);
		const FVector2D P = F.Pos + F.Right * (36.f);
		const float X = P.X * 100.f, Y = P.Y * 100.f, S = 100.f; // cm per metre
		// rock base rising out of the sea (water at -578 cm)
		BoxW(FVector(X, Y, -300.f), FVector(430.f, 390.f, 430.f), Rock);
		BoxW(FVector(X + 250.f, Y - 180.f, -480.f), FVector(260.f, 240.f, 260.f), RockDark);
		BoxW(FVector(X - 290.f, Y + 140.f, -500.f), FVector(210.f, 230.f, 210.f), RockDark, FQuat(FVector(0, 0, 1), 0.5f));
		// ripples of foam rocks
		BoxW(FVector(X - 520.f, Y - 120.f, -555.f), FVector(140.f, 110.f, 60.f), RockDark, FQuat(FVector(0, 0, 1), 0.9f));
		BoxW(FVector(X + 470.f, Y + 260.f, -548.f), FVector(130.f, 160.f, 55.f), Rock, FQuat(FVector(0, 0, 1), 0.3f));
		// tower: white / red bands, tapering
		const float BZ = 130.f; // rock top ~ +130 cm
		BoxW(FVector(X, Y, BZ + 190.f), FVector(165.f, 165.f, 200.f), White);
		BoxW(FVector(X, Y, BZ + 500.f), FVector(146.f, 146.f, 130.f), Red);
		BoxW(FVector(X, Y, BZ + 730.f), FVector(130.f, 130.f, 110.f), White);
		BoxW(FVector(X, Y, BZ + 905.f), FVector(116.f, 116.f, 75.f), Red);
		BoxW(FVector(X, Y, BZ + 1010.f), FVector(178.f, 178.f, 20.f), Dark);          // gallery deck
		BoxW(FVector(X - 150.f, Y, BZ + 1080.f), FVector(14.f, 14.f, 60.f), Dark);
		BoxW(FVector(X + 150.f, Y, BZ + 1080.f), FVector(14.f, 14.f, 60.f), Dark);
		BoxW(FVector(X, Y, BZ + 1145.f), FVector(106.f, 106.f, 16.f), Dark);          // lantern roof rim
		BoxW(FVector(X, Y, BZ + 1215.f), FVector(64.f, 64.f, 26.f), Red);             // cap
		// glowing lantern room
		Glow.AddBox(FTransform(FRotator::ZeroRotator, FVector(X, Y, BZ + 1090.f)), FVector(86.f, 86.f, 62.f), Warm, 1.f);
		// small keeper's shed on the rock
		BoxW(FVector(X - 265.f, Y + 190.f, BZ + 95.f), FVector(130.f, 105.f, 95.f), Cream);
		BoxW(FVector(X - 265.f, Y + 190.f, BZ + 205.f), FVector(150.f, 125.f, 18.f), Red);
		BoxW(FVector(X - 265.f, Y + 85.f, BZ + 70.f), FVector(34.f, 8.f, 60.f), Dark);
	}

	// ---------------- fishing boat moored ~24 m seaward, slightly further along
	{
		const FShanhaiRouteFrame F = TruckRoute.FrameAt(SB);
		const FVector2D P = F.Pos + F.Right * (25.f);
		const float Yaw = F.Yaw + 0.55f;
		const FQuat Q(FVector(0, 0, 1), Yaw);
		const FVector Fwd(-FMath::Sin(Yaw), FMath::Cos(Yaw), 0.f);
		const FVector Base(P.X * 100.f, P.Y * 100.f, 0.f);
		auto BoatBox = [&](float Along, float Side, float Z, float HX, float HY, float HZ, const FLinearColor& Col)
		{
			const FVector C = Base + Fwd * Along + FVector(Side, 0.f, 0.f) + FVector(0, 0, Z);
			BoxW(C, FVector(HX, HY, HZ), Col, Q);
		};
		// hull: layered planks (floats with waterline ~ -578 cm)
		BoatBox(0.f, 0.f, -548.f, 118.f, 300.f, 44.f, Wood);
		BoatBox(0.f, 0.f, -508.f, 136.f, 324.f, 16.f, Red);
		BoatBox(0.f, 0.f, -520.f, 124.f, 286.f, 8.f, WoodDark);
		BoatBox(255.f, 0.f, -505.f, 92.f, 62.f, 26.f, Wood);           // bow deck
		BoatBox(-270.f, 0.f, -500.f, 100.f, 42.f, 28.f, WoodDark);     // stern
		// wheelhouse + roof
		BoatBox(-70.f, 0.f, -450.f, 92.f, 100.f, 82.f, Cream);
		BoatBox(-70.f, 0.f, -420.f, 98.f, 104.f, 18.f, Blue);
		BoatBox(-70.f, 0.f, -358.f, 112.f, 118.f, 10.f, Blue);
		BoatBox(-70.f, 0.f, -462.f, 80.f, 6.f, 26.f, Dark);            // front window strip
		// mast, boom, rigging, stern lamp
		BoatBox(70.f, 0.f, -330.f, 10.f, 10.f, 200.f, WoodDark);
		BoatBox(70.f, 0.f, -220.f, 8.f, 150.f, 8.f, WoodDark);
		BoatBox(-70.f, 0.f, -245.f, 5.f, 5.f, 110.f, Dark);
		BoatBox(-255.f, 0.f, -420.f, 12.f, 12.f, 75.f, Dark);
		Glow.AddBox(FTransform(Q, Base + Fwd * (-255.f) + FVector(0, 0, -335.f)), FVector(16.f, 16.f, 16.f), FLinearColor(1.0f, 0.62f, 0.28f), 1.f);
		// fishing net piles + buoys on deck
		BoatBox(140.f, 26.f, -498.f, 46.f, 52.f, 22.f, FLinearColor(0.23f, 0.30f, 0.20f));
		BoatBox(150.f, -40.f, -498.f, 20.f, 20.f, 20.f, Red);
		BoatBox(60.f, 48.f, -498.f, 18.f, 18.f, 18.f, Warm);
	}

	Fur->SetCastShadow(true);
	B.Build(Fur, 0, MatVP);
	if (Glow.NumVerts() > 0 && MatGold)
	{
		Lamp->SetCastShadow(false);
		Glow.bNoShadow = true;
		Glow.Build(Lamp, 0, MatGold);
	}
	else
	{
		Lamp->DestroyComponent();
	}
}

// =====================================================================================================================
//  M3.2 「别的场景」: Fab / Megascans scanned coastal fishing village + mountain-road tea shed / hillside shrine.
//  Meshes: tools/blender/scanned/build_coast.py (B1_FishingCottage, B2_FishingShed), build_mountain.py
//  (C1_MountainTeaShed, C2_MountainShrine), build_props.py (P_Boat/Barrel/Crate/RopeCoil/SmokedFish/StoneLantern/
//  DecoLantern/Stove/ClayPitcher). Real metric size, front = local +Y, bottom z = 0 -> spawned at scale 1.
//  Both sites sit on the route shoulder (never on the carriageway) and on a gravel pad so nothing floats on the slope.
// =====================================================================================================================
void AShanhaiGameMode::BuildSceneScans()
{
	if (bCityScene || bHighwayScene) return;
	USceneComponent* Root = MakeGroup(TEXT("SceneScans"), StageRoot);
	if (!Root) return;
	UMaterialInterface* MatVP = ShanhaiAssets::LoadMaterial(TEXT("M_VertexPaint"));
	UProceduralMeshComponent* PadProc = MatVP ? MakeProc(TEXT("SceneScanPads"), Root) : nullptr;
	if (PadProc) PadProc->SetCastShadow(false);
	FShanhaiMeshBuf PadBuf;
	const FLinearColor PadCol(0.36f, 0.33f, 0.27f);
	int32 Spawned = 0, Wanted = 0, PadCount = 0, Lights = 0;

	auto YawAt = [&](float S) { return FMath::RadiansToDegrees(TruckRoute.FrameAt(S).Yaw); };
	auto PAt = [&](float S, float Lat) { const FShanhaiRouteFrame F = TruckRoute.FrameAt(S); return F.Pos + F.Right * Lat; };
	// highest terrain under a footprint (3x3 grid in route S/lat space) -> building bases + pads never float
	auto SiteTop = [&](float S, float Lat, float HalfS, float HalfLat) -> float
	{
		float Hm = -1e9f;
		for (int32 i = -1; i <= 1; ++i)
			for (int32 j = -1; j <= 1; ++j)
			{
				const FShanhaiRouteFrame F = TruckRoute.FrameAt(S + i * HalfS * 0.85f);
				const FVector2D Q = F.Pos + F.Right * (Lat + j * HalfLat * 0.85f);
				Hm = FMath::Max(Hm, TerrainHeight(Q.X, Q.Y));
			}
		return Hm;
	};
	// building-local (x = along, +y = front) -> world XY for an anchor placed at route (S, lat) with relative yaw YawOff
	auto LocalToWorld = [&](float BS, float BLat, float BYawOff, float LX, float LY) -> FVector2D
	{
		const FShanhaiRouteFrame F = TruckRoute.FrameAt(BS);
		const float Yaw = F.Yaw + FMath::DegreesToRadians(BYawOff);
		return F.Pos + F.Right * BLat + FVector2D(FMath::Cos(Yaw), FMath::Sin(Yaw)) * LX + FVector2D(-FMath::Sin(Yaw), FMath::Cos(Yaw)) * LY;
	};
	auto Place = [&](const TCHAR* Key, float S, float Lat, float YawOffDeg, float ZBase, float Scale = 1.0f) -> UStaticMeshComponent*
	{
		const FVector2D P = PAt(S, Lat);
		const FTransform Xf(FRotator(0.f, YawAt(S) + YawOffDeg, 0.f), FVector(P.X * 100.f, P.Y * 100.f, ZBase * 100.f), FVector(Scale));
		++Wanted;
		UStaticMeshComponent* C = MakeMeshComp(FString(TEXT("scan/")) + Key, TEXT(""), Root, Xf, true);
		if (C) ++Spawned; else UE_LOG(LogTemp, Warning, TEXT("[Shanhai][SceneScan] mesh missing: scan/%s"), Key);
		return C;
	};
	auto PlaceAt = [&](const TCHAR* Key, const FVector2D& P, float YawDeg, float ZBase, float Scale = 1.0f) -> UStaticMeshComponent*
	{
		const FTransform Xf(FRotator(0.f, YawDeg, 0.f), FVector(P.X * 100.f, P.Y * 100.f, ZBase * 100.f), FVector(Scale));
		++Wanted;
		UStaticMeshComponent* C = MakeMeshComp(FString(TEXT("scan/")) + Key, TEXT(""), Root, Xf, true);
		if (C) ++Spawned; else UE_LOG(LogTemp, Warning, TEXT("[Shanhai][SceneScan] mesh missing: scan/%s"), Key);
		return C;
	};
	auto Pad = [&](float S, float Lat, float YawOffDeg, float HalfS, float HalfLat, float TopZ)
	{
		if (!PadProc) return;
		const FVector2D P = PAt(S, Lat);
		const float Yaw = FMath::DegreesToRadians(YawAt(S) + YawOffDeg);
		const float BotZ = TopZ - 1.8f;
		PadBuf.AddBox(FTransform(FQuat(FVector(0, 0, 1), Yaw), FVector(P.X * 100.f, P.Y * 100.f, (TopZ + BotZ) * 50.f)),
			FVector((HalfS + 0.25f) * 100.f, (HalfLat + 0.25f) * 100.f, (TopZ - BotZ) * 50.f), PadCol, 1.6f);
		++PadCount;
	};
	auto WarmLight = [&](const FString& Name, const FVector2D& P, float Z, float Intensity, float Radius, const FLinearColor& Col = FLinearColor(1.0f, 0.76f, 0.50f))
	{
		UPointLightComponent* L = NewObject<UPointLightComponent>(Stage, *Name);
		L->SetMobility(EComponentMobility::Movable);
		L->SetupAttachment(Root);
		L->RegisterComponent();
		L->SetRelativeLocation(FVector(P.X * 100.f, P.Y * 100.f, Z * 100.f));
		L->SetIntensity(Intensity);
		L->SetAttenuationRadius(Radius);
		L->SetLightColor(Col);
		L->SetSourceRadius(14.f);
		L->SetCastShadows(false);
		StageComps.Add(L);
		++Lights;
	};

	if (bCoastalScene)
	{
		// ================= 海岸渔村: landward meadow on the left of the road, S 118..140 =================
		// (in view of the coast script chase shot at S~100; the sea / lighthouse / moored boat stay on the right)
		const float B1S = 123.0f, B1Lat = -17.6f, B1Yaw = 95.0f;   // 5.6x5.4 cottage, front toward the road, turned 5 deg
		const float B1Z = SiteTop(B1S, B1Lat, 3.3f, 3.2f) - 0.18f;
		Pad(B1S, B1Lat, B1Yaw, 3.3f, 3.2f, B1Z);
		Place(TEXT("B1_FishingCottage"), B1S, B1Lat, B1Yaw, B1Z);
		const float B2S = 135.2f, B2Lat = -15.0f, B2Yaw = 85.0f;   // 4.4x3.8 wooden storehouse, 5 deg the other way
		const float B2Z = SiteTop(B2S, B2Lat, 2.7f, 2.4f) - 0.18f;
		Pad(B2S, B2Lat, B2Yaw, 2.7f, 2.4f, B2Z);
		Place(TEXT("B2_FishingShed"), B2S, B2Lat, B2Yaw, B2Z);
		// wooden boat dragged up the grass at 32 deg, on a small gravel slip
		const float BoatS = 129.3f, BoatLat = -11.35f, BoatYaw = 32.0f;
		const float BoatZ = SiteTop(BoatS, BoatLat, 2.0f, 1.0f) - 0.06f;
		Pad(BoatS, BoatLat, BoatYaw, 2.0f, 0.62f, BoatZ - 0.03f);
		Place(TEXT("P_Boat"), BoatS, BoatLat, BoatYaw, BoatZ);
		// fish-stall yard in front of B2: gravel pad + barrels, stacked crates, smoked fish, rope coil
		const float YardS = 133.7f, YardLat = -12.15f;
		const float YardZ = SiteTop(YardS, YardLat, 1.85f, 1.2f) - 0.08f;
		Pad(YardS, YardLat, 0.0f, 1.85f, 1.2f, YardZ);
		Place(TEXT("P_Barrel"), 134.02f, -12.5f, 14.0f, YardZ);
		Place(TEXT("P_Barrel"), 134.58f, -13.02f, 55.0f, YardZ, 0.86f);
		Place(TEXT("P_Crate"), 132.62f, -11.66f, 8.0f, YardZ);
		Place(TEXT("P_Crate"), 132.9f, -12.34f, 38.0f, YardZ);
		Place(TEXT("P_Crate"), 132.62f, -11.66f, 12.0f, YardZ + 0.226f);
		Place(TEXT("P_SmokedFish"), 132.55f, -11.7f, 14.0f, YardZ + 0.452f);
		Place(TEXT("P_SmokedFish"), 132.66f, -11.74f, 6.0f, YardZ + 0.452f);
		Place(TEXT("P_SmokedFish"), 132.6f, -11.62f, 24.0f, YardZ + 0.476f);
		Place(TEXT("P_RopeCoil"), 132.08f, -11.12f, 0.0f, YardZ);
		// two warm paper lanterns hang under the cottage eave (flanking the green door) + 3 warm point lights
		const float B1YawAbs = YawAt(B1S) + B1Yaw;
		const FVector2D LanA = LocalToWorld(B1S, B1Lat, B1Yaw, -2.08f, 3.02f);
		const FVector2D LanB = LocalToWorld(B1S, B1Lat, B1Yaw, 2.12f, 3.02f);
		PlaceAt(TEXT("P_DecoLantern"), LanA, B1YawAbs, B1Z + 1.80f);
		PlaceAt(TEXT("P_DecoLantern"), LanB, B1YawAbs, B1Z + 1.80f);
		WarmLight(TEXT("ScanCoastLamp1"), LanA, B1Z + 1.95f, 150.f, 780.f);
		WarmLight(TEXT("ScanCoastLamp2"), LanB, B1Z + 1.95f, 150.f, 780.f);
		WarmLight(TEXT("ScanCoastStall"), PAt(133.0f, -11.7f), YardZ + 1.55f, 130.f, 720.f);
		UE_LOG(LogTemp, Display, TEXT("[Shanhai][SceneScan] coast village: B1 S=%.1f lat=%.1f z=%.2f | B2 S=%.1f lat=%.1f z=%.2f | boat S=%.1f lat=%.1f yaw=%.0f z=%.2f | yard S=%.1f lat=%.1f z=%.2f"),
			B1S, B1Lat, B1Z, B2S, B2Lat, B2Z, BoatS, BoatLat, BoatYaw, BoatZ, YardS, YardLat, YardZ);
	}
	else
	{
		// ================= 山道茶驿 + 山神庙: right side of the mountain road, S 127..141 =================
		// (in view of the shots script: chase shot ~S 100 looking ahead, close shot ~S 130 right beside it)
		const float C1S = 130.5f, C1Lat = 13.4f, C1Yaw = -94.0f;   // 4.6x3.8 open-front tea shed, front toward the road
		const float C1Z = SiteTop(C1S, C1Lat, 2.85f, 2.45f) - 0.20f;
		Pad(C1S, C1Lat, C1Yaw, 2.85f, 2.45f, C1Z);
		Place(TEXT("C1_MountainTeaShed"), C1S, C1Lat, C1Yaw, C1Z);
		const float C2S = 139.6f, C2Lat = 11.6f, C2Yaw = -82.0f;   // small hillside shrine just past the shed
		const float C2Z = SiteTop(C2S, C2Lat, 0.9f, 0.85f) - 0.10f;
		Pad(C2S, C2Lat, C2Yaw, 0.9f, 0.85f, C2Z);
		Place(TEXT("C2_MountainShrine"), C2S, C2Lat, C2Yaw, C2Z);
		// three mossy stone lanterns between the guardrail and the shed / shrine
		const float LS[3] = { 128.6f, 132.6f, 137.3f };
		const float LL[3] = { 9.9f, 9.9f, 10.4f };
		for (int32 i = 0; i < 3; ++i)
		{
			const FVector2D LP = PAt(LS[i], LL[i]);
			const float LZ = TerrainHeight(LP.X, LP.Y) - 0.05f;
			Pad(LS[i], LL[i], 0.f, 0.30f, 0.30f, LZ);
			Place(TEXT("P_StoneLantern"), LS[i], LL[i], -90.0f, LZ);
		}
		// tea-shed interior: old stove, clay pitchers, barrel, stacked tea crates, rope coil (on the raised plank floor, z +0.365)
		const float C1YawAbs = YawAt(C1S) + C1Yaw;
		const float FZ = C1Z + 0.365f;
		auto InShed = [&](float LX, float LY) { return LocalToWorld(C1S, C1Lat, C1Yaw, LX, LY); };
		PlaceAt(TEXT("P_Stove"), InShed(-0.82f, 0.50f), C1YawAbs + 22.f, FZ);
		PlaceAt(TEXT("P_Barrel"), InShed(-0.90f, 1.28f), C1YawAbs + 10.f, FZ);
		PlaceAt(TEXT("P_Crate"), InShed(0.92f, 1.22f), C1YawAbs - 8.f, FZ);
		PlaceAt(TEXT("P_Crate"), InShed(0.92f, 1.22f), C1YawAbs + 18.f, FZ + 0.226f);
		PlaceAt(TEXT("P_ClayPitcher"), InShed(0.92f, 1.22f), C1YawAbs - 4.f, FZ + 0.452f);
		PlaceAt(TEXT("P_ClayPitcher"), InShed(0.38f, 1.50f), C1YawAbs + 30.f, FZ);
		PlaceAt(TEXT("P_RopeCoil"), InShed(0.48f, 0.52f), C1YawAbs, FZ);
		// two paper lanterns hang under the front eave of the shed + warm interior light + ember glow at the stove
		const FVector2D LanA = InShed(-1.52f, 2.15f);
		const FVector2D LanB = InShed(1.52f, 2.15f);
		PlaceAt(TEXT("P_DecoLantern"), LanA, C1YawAbs, C1Z + 1.62f);
		PlaceAt(TEXT("P_DecoLantern"), LanB, C1YawAbs, C1Z + 1.62f);
		WarmLight(TEXT("ScanMtnLamp1"), LanA, C1Z + 1.75f, 170.f, 820.f);
		WarmLight(TEXT("ScanMtnLamp2"), LanB, C1Z + 1.75f, 170.f, 820.f);
		WarmLight(TEXT("ScanMtnInner"), InShed(0.0f, 0.35f), C1Z + 1.55f, 120.f, 700.f);
		WarmLight(TEXT("ScanMtnEmber"), InShed(-0.82f, 0.62f), FZ + 0.42f, 42.f, 300.f, FLinearColor(1.0f, 0.52f, 0.24f));
		UE_LOG(LogTemp, Display, TEXT("[Shanhai][SceneScan] mountain tea shed: C1 S=%.1f lat=%.1f z=%.2f | C2 S=%.1f lat=%.1f z=%.2f | stone lanterns S=%.1f/%.1f/%.1f lat=%.1f"),
			C1S, C1Lat, C1Z, C2S, C2Lat, C2Z, LS[0], LS[1], LS[2], LL[0]);
	}

	if (PadProc && PadBuf.NumVerts() > 0) PadBuf.Build(PadProc, 0, MatVP);
	else if (PadProc) PadProc->DestroyComponent();
	if (bCoastalScene)
	{
		UE_LOG(LogTemp, Display, TEXT("[Shanhai] Coast scans: spawned=%d/%d lights=%d pads=%d (B1_FishingCottage + B2_FishingShed + P_Boat + barrels/crates/rope/fish/deco lanterns)"), Spawned, Wanted, Lights, PadCount);
	}
	else
	{
		UE_LOG(LogTemp, Display, TEXT("[Shanhai] Mountain scans: spawned=%d/%d lights=%d pads=%d (C1_MountainTeaShed + C2_MountainShrine + P_StoneLantern x3 + stove/pitchers/barrel/crates/rope/deco lanterns)"), Spawned, Wanted, Lights, PadCount);
	}
}
