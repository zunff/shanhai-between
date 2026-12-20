// Copyright (c) 2026 Shanhai Between. All Rights Reserved.
// Highway chapter: terrain + winding road, sunset hero truck, driving model and camera rigs.

#include "ShanhaiGameMode.h"
#include "ShanhaiAssets.h"
#include "ShanhaiMesh.h"

#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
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
	float H = 2.25f + 1.05f * FMath::Sin(X * 0.009f) * FMath::Cos(Z * 0.007f) + 0.62f * FMath::Sin((X + Z) * 0.011f) + 0.42f * FMath::Sin(Z * 0.019f + 1.3f);
	const float West = SS(-30.f, -440.f, X);
	H += West * West * 22.f * (0.55f + 0.45f * FMath::Sin(Z * 0.004f + X * 0.002f));
	const float Far = SS(-260.f, -840.f, X);
	H += Far * 44.f * (0.6f + 0.4f * FMath::Sin(Z * 0.0033f + 1.2f));
	const float North = SS(-980.f, -1500.f, Z);
	H += North * 30.f * (0.65f + 0.35f * FMath::Sin(X * 0.005f + 0.7f));
	const float Coast = 86.f + 18.f * FMath::Sin(Z * 0.004f + 0.4f) + 7.f * FMath::Sin(Z * 0.011f);
	const float Sea = SS(0.f, 52.f, X - Coast);
	H = FMath::Lerp(H, -6.2f, Sea);
	return H;
}

void AShanhaiGameMode::BuildTruckWorld()
{
	static const FVector2D Ctrl[] = {
		{0,96},{0,36},{0,-34},{-6,-104},{-32,-170},{-80,-225},{-142,-262},{-206,-300},{-250,-360},{-260,-430},{-230,-495},
		{-170,-535},{-95,-555},{-25,-590},{18,-650},{28,-720},{2,-790},{-52,-835},{-122,-852},{-188,-885},{-226,-945},{-250,-1025}
	};
	TArray<FVector2D> CtrlPts;
	for (const FVector2D& P : Ctrl) CtrlPts.Add(P);
	TruckRoute.Build(CtrlPts, 2.f);
	Truck.DropS = FMath::Max(244.f, TruckRoute.Length - 44.f);

	BuildTruckRoad();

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

	ScatterTruckTrees();
	BuildTruckDepot();
}

void AShanhaiGameMode::BuildTruckRoad()
{
	UMaterialInterface* MatGrass = ShanhaiAssets::LoadMaterial(TEXT("M_Grass"));
	UMaterialInterface* MatRoad = ShanhaiAssets::LoadMaterial(TEXT("M_Road"));
	UMaterialInterface* MatLine = ShanhaiAssets::LoadMaterial(TEXT("M_RoadLine"));
	UMaterialInterface* MatMetal = ShanhaiAssets::LoadMaterial(TEXT("M_Metal"));
	UMaterialInterface* MatGravel = ShanhaiAssets::LoadMaterial(TEXT("M_Gravel"));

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
		const float HalfW = 5.0f;
		const float Step = 2.5f;
		const int32 Cols = 5;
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
		for (float S = 0.f; S < TruckRoute.Length - 0.01f; S += Step)
		{
			const float S1 = FMath::Min(S + Step, TruckRoute.Length);
			for (int32 side = -1; side <= 1; side += 2)
			{
				const float A0 = side * HalfW, A1 = side * (HalfW + 2.2f);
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
		AddPaint(2.f, L - 2.f, 4.52f, 0.075f);
		AddPaint(2.f, L - 2.f, -4.52f, 0.075f);
		for (float S = 6.f; S < L - 8.f; S += 11.f)
		{
			AddPaint(S, FMath::Min(S + 5.0f, L - 2.f), 0.f, 0.075f);
		}
		Mk.Build(ProcMk, 0, MatLine);

		// guardrail posts + beam along both sides
		UProceduralMeshComponent* ProcRail = MakeProc(TEXT("TruckGuardrail"));
		FShanhaiMeshBuf Rail;
		Rail.bNoShadow = false;
		for (int32 side = -1; side <= 1; side += 2)
		{
			const float Lat = side * 6.35f;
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
			if (S < 64.f && Lat > 0.f && Lat < 56.f && Y > 44.f) continue;           // start warehouse yard
			if (FMath::Abs(S - Truck.DropS) < 55.f && Lat > 0.f && Lat < 52.f) continue; // destination yard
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
		Hism->SetCastShadow(true);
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
		const FVector2D Bay = F.Pos + F.Right * 1.88f;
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
	Truck.Lateral = 1.85f;
	Truck.Pos = F.Pos + F.Right * Truck.Lateral;
	Truck.Yaw = F.Yaw;
	Truck.TrailerYaw = F.Yaw;
	Truck.Fuel = 0.86f;
	Truck.Condition = 1.f;
	WheelSpinAccum = 0.f;
	CabSteerSmoothed = 0.f;
	bCamInit = false;
}

void AShanhaiGameMode::TickTruck(float Dt, float Throttle, float Brake, float SteerAxis, bool bHandbrake)
{
	FTruckSim& T = Truck;
	T.Elapsed += Dt;
	const float MaxFwd = 22.2f, MaxRev = 6.2f;
	const float PrevSpeed = T.Speed;

	// Cruise control (optional): holds a relaxed highway speed, cancelled by pedals.
	if (T.bCruise)
	{
		if (Throttle > 0.05f || Brake > 0.05f || bHandbrake) { T.bCruise = false; }
		else
		{
			Throttle = FMath::Clamp((14.f - T.Speed) * 0.35f, 0.f, 1.f);
			Brake = T.Speed > 14.6f ? FMath::Clamp((T.Speed - 14.6f) * 0.5f, 0.f, 1.f) : 0.f;
		}
	}

	float Accel = 0.f;
	if (Throttle > 0.01f)
	{
		if (T.Speed < -0.3f)
		{
			Accel += 8.5f * Throttle;
		}
		else
		{
			const float A = 3.9f * (1.f - FMath::Clamp(T.Speed / (MaxFwd + 2.f), 0.f, 1.f));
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
	const float Limit = 5.45f;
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
			ShowToast(TEXT("与护栏发生剐蹭 · 减速慢行"), FString::Printf(TEXT("车况 -8%%  ·  当前 %d%%"), FMath::RoundToInt(T.Condition * 100.f)), Amber, 2.2f);
		}
		T.Speed *= FMath::Max(0.f, 1.f - 1.8f * Dt);
	}
	T.ScrapeCooldown = FMath::Max(0.f, T.ScrapeCooldown - Dt);
	T.S = S; T.Lateral = Lat;
	T.Speed = FMath::Clamp(T.Speed, -MaxRev, MaxFwd);

	// fuel burn
	T.Fuel = FMath::Max(0.08f, T.Fuel - Dt * (0.00028f + Throttle * 0.00075f + FMath::Abs(T.Speed) * 0.000025f));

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
	T.bAtBay = FMath::Abs(S - T.DropS) < 13.f && Lat > 0.7f && Lat < 4.7f;
	T.bCanInteract = T.bAtBay && FMath::Abs(T.Speed) < 1.0f;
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
	const bool bFp = (View == EShanhaiView::First);
	if (TruckExtGroup) TruckExtGroup->SetVisibility(!bFp, true);
	if (TrailerRoot) TrailerRoot->SetVisibility(!bFp, true);
	if (TruckIntGroup) TruckIntGroup->SetVisibility(bFp, true);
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
		// ETS2-style cockpit camera: rigidly bolted to the cab. The driver's eye is part of the truck root
		// transform (yaw + the cab's own small body pitch/roll + idle), so the dashboard and steering wheel
		// stay 100% locked to the camera and never jitter against the horizon. No artificial head-bob, no
		// high-frequency eye noise, no speed FOV pumping - only a brief decaying jolt on an actual impact.
		const float IdleZ = 0.25f * FMath::Sin(TNow * 34.f) * (0.35f + 0.65f * FMath::Clamp(FMath::Abs(T.Speed) / 8.f, 0.f, 1.f));
		const FQuat QPitch(FVector(1, 0, 0), T.BodyPitch);
		const FQuat QRoll(FVector(0, 1, 0), T.BodyRoll);
		const FQuat QTruck = QYaw * QPitch * QRoll;
		const FVector CabBase = Pos3 + FVector(0.f, 0.f, IdleZ);
		// Seat position measured from the cab_interior GLB: pulled back a little from the dash so the road,
		// not the interior trim, is the main subject (windshield ~2/3 of the frame). MOD_Mirror_L/R and the low
		// MOD_Roof_Header are hidden in BuildTruckWorld.
		FVector LocalEye(58.f, 204.f, 292.f);
		LocalEye.X += FMath::Sin(TNow * 67.f) * T.Shake * 0.8f;
		LocalEye.Z += FMath::Sin(TNow * 53.f + 1.1f) * T.Shake * 0.6f;
		const FVector Eye = CabBase + QTruck.RotateVector(LocalEye);
		const FVector LocalTarget(58.f, 2500.f, 20.f);
		const FVector Target = CabBase + QTruck.RotateVector(LocalTarget);
		FQuat QR = (Target - Eye).Rotation().Quaternion();
		if (T.Shake > 0.001f)
		{
			QR = QR * FQuat(FVector(1, 0, 0), FMath::Sin(TNow * 49.f) * T.Shake * 0.030f)
			        * FQuat(FVector(0, 1, 0), FMath::Sin(TNow * 61.f) * T.Shake * 0.022f);
		}
		CameraActor->SetActorLocationAndRotation(Eye, QR);
		const float TargetFov = 80.f;
		CamFov = bCamInit ? FMath::FInterpTo(CamFov, TargetFov, Dt, 6.f) : TargetFov;
		CameraActor->GetCameraComponent()->SetFieldOfView(CamFov);
		bCamInit = true;
		CamPos = Eye; CamLook = Target;
		T.Shake = FMath::Max(0.f, T.Shake - Dt * 2.2f);
		return;
	}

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
