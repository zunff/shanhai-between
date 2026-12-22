// Copyright (c) 2026 Shanhai Between. All Rights Reserved.
//
// M4 generic world generator (world-core): builds any city / corridor zone straight from its recipe.
//   * road ribbons, pavements, kerbs, lane paint, zebra crossings, street lamps, trees, guardrails, medians
//   * street-front real GLB buildings (mint.gg CC0 catalogue + Fab/Megascans scanned old-street houses) + backdrop towers
//   * landmark GLBs (landmark/<city>/<slug>) — skipped + logged when not imported yet
//   * corridor features: service areas, tunnels, bridges, overhead gantries, landmark host (临潼兵马俑)
//   * street life: people, parked vehicles, props, stop markers; warm point lights (capped)
// All city-specific data comes from ShanhaiWorld.h / ShanhaiCityRecipes.inl; this file has no per-city geometry.

#include "ShanhaiGameMode.h"
#include "ShanhaiWorld.h"
#include "ShanhaiAssets.h"
#include "ShanhaiMesh.h"
#include "ShanhaiBuildings.h"
#include "ShanhaiVehicles.h"
#include "ShanhaiCitySigns.generated.inl"

#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "ProceduralMeshComponent.h"

// Career discovery hooks (gameplay-core): ShanhaiCareer::NotifyVisit / NotifyLandmark / NotifyRoad / NotifyStop.
// Flip to 1 once the Career implementation is committed; the world runs fine either way (the block is a no-op when 0).
#ifndef SHANHAI_WORLD_HAVE_CAREER_NOTIFY
#define SHANHAI_WORLD_HAVE_CAREER_NOTIFY 1
#endif

namespace
{
	const FLinearColor CW(1.f, 1.f, 1.f);
	const FLinearColor C_Kerb(0.88f, 0.86f, 0.82f);
	const FLinearColor C_YellowLine(0.95f, 0.64f, 0.08f);
	const FLinearColor C_Pole(0.13f, 0.145f, 0.17f);
	const FLinearColor C_PoleLight(0.38f, 0.40f, 0.43f);
	const FLinearColor C_DarkTrim(0.04f, 0.045f, 0.055f);
	const FLinearColor C_Wood(0.24f, 0.15f, 0.08f);
	const FLinearColor C_WoodDark(0.11f, 0.07f, 0.045f);
	const FLinearColor C_Hedge(0.05f, 0.20f, 0.075f);
	const FLinearColor C_Hill(0.82f, 0.86f, 0.72f);
	const FLinearColor C_Rock(0.50f, 0.48f, 0.44f);
	const FLinearColor C_Tunnel(0.60f, 0.59f, 0.56f);
	const FLinearColor C_Portal(0.68f, 0.66f, 0.62f);
	const FLinearColor C_GreenSign(0.015f, 0.24f, 0.11f);
	const FLinearColor C_BlueSign(0.02f, 0.16f, 0.40f);
	const FLinearColor C_ContainerA(0.62f, 0.22f, 0.06f);
	const FLinearColor C_ContainerB(0.06f, 0.26f, 0.30f);
	const FLinearColor C_ContainerC(0.72f, 0.54f, 0.12f);
	const FLinearColor C_OrangeHub(0.95f, 0.36f, 0.10f);

	const FLinearColor Amber(1.0f, 0.62f, 0.25f);
	const FLinearColor G_WarmA(1.0f, 0.64f, 0.30f);
	const FLinearColor G_WarmB(0.94f, 0.52f, 0.20f);
	const FLinearColor G_WarmC(1.0f, 0.78f, 0.46f);
	const FLinearColor G_Glass(0.06f, 0.09f, 0.13f);
	const FLinearColor G_LampWarm(1.0f, 0.80f, 0.52f);
	const FLinearColor G_Lantern(1.0f, 0.20f, 0.06f);
	const FLinearColor G_Red(1.0f, 0.09f, 0.045f);
	const FLinearColor G_Green(0.10f, 0.95f, 0.36f);
	const FLinearColor G_Amber(1.0f, 0.58f, 0.14f);
	const FLinearColor G_Teal(0.16f, 0.86f, 0.78f);
	const FLinearColor G_White(0.92f, 0.94f, 0.98f);
	const FLinearColor G_Pink(1.0f, 0.24f, 0.46f);

	inline FLinearColor PickWarm(FRandomStream& R)
	{
		const float T = R.FRand();
		return T < 0.5f ? G_WarmA : (T < 0.82f ? G_WarmB : G_WarmC);
	}

	// ---- per-theme building selection (indices into ShanhaiBuildings::StreetCatalog / TowerCatalog) ----
	struct FThemeCfg
	{
		TArray<int32> Street;
		TArray<int32> Tower;
		float TowerMinH = 42.f, TowerMaxH = 86.f;
		float TowerChance = 0.6f;
		bool bLanterns = false;     // red lantern strings along the fascia (old streets / 古都)
		bool bMandarinSigns = false;
	};
}

// The generator is a friend of AShanhaiGameMode so it can reuse the stage component helpers directly.
struct FShanhaiWorldGen
{
	AShanhaiGameMode* GM = nullptr;
	const FShanhaiRoute* Route = nullptr;
	USceneComponent* Root = nullptr;
	FShanhaiActiveZone* Zone = nullptr;
	float Off = 0.f, Len = 0.f; // Off = composite S at LocalS0; Len = LocalS1 - LocalS0
	float LS0 = 0.f, LS1 = 0.f;   // recipe-local S range covered by this zone
	float FullLen = 0.f;          // full recipe road length (for last-zone ownership checks)
	bool bReversed = false;
	FRandomStream Rnd;

	// ---- M5 elevation / branch generation context ----
	const FShanhaiCityRecipe* GenCity = nullptr;   // set while building a city zone (artery or branch)
	const FShanhaiCorridorRecipe* GenCorr = nullptr; // set while building a corridor zone
	const FShanhaiBranchRoad* GenBranch = nullptr; // set while building a branch road: Fr()/At() use the branch spline
	TSharedPtr<FShanhaiRoute> GenBranchRoute;      // built branch geometry (lazy, shared with the route cache)
	float BranchJunctionZ = 0.f;                   // artery elevation at the branch's junction (m)
	int32 NumBranchBuildings = 0, NumBranchStops = 0, NumBranchSignals = 0, NumBranchTrees = 0, NumBranchPeople = 0, NumBranchVeh = 0;

	FShanhaiMeshBuf Paint, Glow, Signs, RoadB, LineB, Conc, GrassB, WaterB;
	struct FLight { FVector Pos; FLinearColor Col; float Power; float Radius; };
	TArray<FLight> Lights;
	TMap<FString, TArray<FTransform>> Inst;

	int32 NumBuildings = 0, NumTowers = 0, NumScanned = 0, NumLandmarks = 0, NumLandmarksMissing = 0, NumPeople = 0, NumProps = 0, NumVeh = 0, NumSigns = 0, NumTowersShadow = 0, NumStops = 0, NumInst = 0;
	// World-space footprint guards cover the inside of bends as well as straight lots.
	struct FFootprint { FVector2D Center; float Radius; };
	TArray<FFootprint> Occupied;
	void ReserveLot(float S, float Lat, float Width, float Depth)
	{
		Occupied.Add({At2(S, Lat), 0.5f * FMath::Sqrt(Width * Width + Depth * Depth)});
	}
	bool LotFree(const FVector2D& Center, float Radius) const
	{
		for (const FFootprint& Lot : Occupied)
		{
			if (FVector2D::DistSquared(Center, Lot.Center) < FMath::Square(Lot.Radius + Radius + 0.65f)) { return false; }
		}
		return true;
	}

	// ------------------------------------------------------------------------------------------------ route-space helpers
	float CompS(float LS) const { return bReversed ? (Off + (LS1 - LS)) : (Off + (LS - LS0)); }
	FShanhaiRouteFrame Fr(float LS) const
	{
		if (GenBranch && GenBranchRoute.IsValid()) { return GenBranchRoute->FrameAt(FMath::Clamp(LS, 0.f, GenBranchRoute->Length)); }
		return Route->FrameAt(FMath::Clamp(CompS(LS), 0.f, Route->Length));
	}
	// M5 terrain elevation (m) at recipe-local S for the geometry currently being built.
	float EAt(float LS) const
	{
		if (GenBranch)
		{
			// Branch elevation profile: follows the artery elevation at the nearest artery S (+ a small smooth bump),
			// cached in ShanhaiWorld as a 2 m sample table (O(1) lookup after the first build).
			return ShanhaiWorld::BranchElevation(*GenCity, *GenBranch, LS);
		}
		if (GenCity) { return ShanhaiWorld::CityElevation(*GenCity, LS); }
		if (GenCorr) { return ShanhaiWorld::CorridorElevation(*GenCorr, LS); }
		return 0.f;
	}
	FVector At(float LS, float Lat, float Z) const
	{
		const FShanhaiRouteFrame F = Fr(LS);
		return FVector((F.Pos.X + F.Right.X * Lat) * 100.f, (F.Pos.Y + F.Right.Y * Lat) * 100.f, (EAt(LS) + Z) * 100.f);
	}
	FVector2D At2(float LS, float Lat) const
	{
		const FShanhaiRouteFrame F = Fr(LS);
		return F.Pos + F.Right * Lat;
	}

	// ------------------------------------------------------------------------------------------------ geometry primitives
	void Up(FShanhaiMeshBuf& B, float S0, float S1, float L0, float L1, float Z, const FLinearColor& Col = CW, float Tile = 6.f)
	{
		if (S1 - S0 < 0.001f || FMath::Abs(L1 - L0) < 0.001f) { return; }
		// CompS decreases along reverse journeys. Preserve top faces for one-sided asphalt, grass and water.
		if ((L0 > L1) != (bReversed && !GenBranch)) { Swap(L0, L1); }
		B.AddQuad(At(S0, L0, Z), At(S1, L0, Z), At(S1, L1, Z), At(S0, L1, Z),
			FVector2D(L0 / Tile, S0 / Tile), FVector2D(L0 / Tile, S1 / Tile), FVector2D(L1 / Tile, S1 / Tile), FVector2D(L1 / Tile, S0 / Tile), Col);
	}
	void Box(FShanhaiMeshBuf& B, float LS, float Lat, float Zc, float HalfAlong, float HalfLat, float HalfZ, const FLinearColor& Col, float Tile = 2.f)
	{
		const FShanhaiRouteFrame F = Fr(LS);
		const FVector2D P = F.Pos + F.Right * Lat;
		// M5: every box (pavement, kerb, lamp/signal pole, guardrail, tunnel wall, bridge pier, canopy, …) follows the road
		// elevation profile: world Z = EAt(LS) + Zc.
		B.AddBox(FTransform(FQuat(FVector(0, 0, 1), F.Yaw), FVector(P.X * 100.f, P.Y * 100.f, (EAt(LS) + Zc) * 100.f)), FVector(HalfLat * 100.f, HalfAlong * 100.f, HalfZ * 100.f), Col, Tile);
	}
	// Vertical rectangle on a plane of constant lat facing the road (Side +1 right / -1 left).
	void Face(FShanhaiMeshBuf& B, float S0, float S1, int32 Side, float LatAbs, float Z0, float Z1, const FLinearColor& Col, bool bGlow = false)
	{
		const float U0 = S0 / 4.f, U1 = S1 / 4.f, V0 = Z0 / 4.f, V1 = Z1 / 4.f;
		if (Side > 0)
			B.AddQuad(At(S0, LatAbs, Z0), At(S1, LatAbs, Z0), At(S1, LatAbs, Z1), At(S0, LatAbs, Z1), FVector2D(U1, V1), FVector2D(U0, V1), FVector2D(U0, V0), FVector2D(U1, V0), Col);
		else
			B.AddQuad(At(S1, -LatAbs, Z0), At(S0, -LatAbs, Z0), At(S0, -LatAbs, Z1), At(S1, -LatAbs, Z1), FVector2D(U1, V1), FVector2D(U0, V1), FVector2D(U0, V0), FVector2D(U1, V0), Col);
	}
	// Leave the imported doors, lattice and glazing visible. A recessed lintel light replaces the
	// opaque emissive rectangles that previously covered entire windows even in broad daylight.
	void GlowFace(float S0, float S1, int32 Side, float LatAbs, float Z0, float Z1, const FLinearColor& Col)
	{
		if (Col.R < 0.24f || S1 - S0 <= 0.4f) { return; }
		Face(Glow, S0 + 0.12f, S1 - 0.12f, Side, LatAbs, FMath::Max(Z0, Z1 - 0.075f), Z1, Col * 0.48f, true);
	}
	// Flat glow quad perpendicular to the route at S.
	void GlowFront(float S, float Lat0, float Lat1, float Z0, float Z1, const FLinearColor& Col, bool bFront = true)
	{
		if (bFront) Glow.AddQuad(At(S, Lat1, Z0), At(S, Lat0, Z0), At(S, Lat0, Z1), At(S, Lat1, Z1), FVector2D(1, 1), FVector2D(0, 1), FVector2D(0, 0), FVector2D(1, 0), Col);
		else Glow.AddQuad(At(S, Lat0, Z0), At(S, Lat1, Z0), At(S, Lat1, Z1), At(S, Lat0, Z1), FVector2D(1, 1), FVector2D(0, 1), FVector2D(0, 0), FVector2D(1, 0), Col);
	}

	// ------------------------------------------------------------------------------------------------ sign atlas helpers
	void SignFacade(int32 Id, float SMid, float Width, int32 Side, float LatAbs, float ZBottom)
	{
		const FCitySignDef& SD = GCitySignDefs[Id];
		const float H = Width / SD.Aspect;
		float SL, SR;
		if (Side > 0) { SL = SMid + Width * 0.5f; SR = SMid - Width * 0.5f; }
		else { SL = SMid - Width * 0.5f; SR = SMid + Width * 0.5f; }
		const FVector BL = At(SL, Side * LatAbs, ZBottom), BR = At(SR, Side * LatAbs, ZBottom);
		const FVector TL = At(SL, Side * LatAbs, ZBottom + H), TR = At(SR, Side * LatAbs, ZBottom + H);
		Signs.AddQuad(BR, BL, TL, TR, FVector2D(SD.U1, SD.V1), FVector2D(SD.U0, SD.V1), FVector2D(SD.U0, SD.V0), FVector2D(SD.U1, SD.V0), CW);
		++NumSigns;
	}
	void SignFit(int32 Id, float SMid, float MaxWidth, float Zc, int32 Side, float LatAbs, float MaxH = 1.14f)
	{
		const FCitySignDef& SD = GCitySignDefs[Id];
		float H = MaxH, W = H * SD.Aspect;
		if (W > MaxWidth) { W = MaxWidth; H = W / SD.Aspect; }
		SignFacade(Id, SMid, W, Side, LatAbs, Zc - H * 0.5f);
	}
	void SignFront(int32 Id, float S, float Lat0, float Lat1, float ZBottom, bool bFront = true)
	{
		const FCitySignDef& SD = GCitySignDefs[Id];
		const float H = (Lat1 - Lat0) / SD.Aspect;
		FVector BL, BR, TL, TR;
		if (bFront) { BL = At(S, Lat0, ZBottom); BR = At(S, Lat1, ZBottom); TL = At(S, Lat0, ZBottom + H); TR = At(S, Lat1, ZBottom + H); }
		else { BL = At(S, Lat1, ZBottom); BR = At(S, Lat0, ZBottom); TL = At(S, Lat1, ZBottom + H); TR = At(S, Lat0, ZBottom + H); }
		Signs.AddQuad(BR, BL, TL, TR, FVector2D(SD.U1, SD.V1), FVector2D(SD.U0, SD.V1), FVector2D(SD.U0, SD.V0), FVector2D(SD.U1, SD.V0), CW);
		++NumSigns;
	}
	void BladeSign(int32 Id, float BS, int32 Side, float Fl, float BaseZ)
	{
		const FCitySignDef& SD = GCitySignDefs[Id];
		const float BH = 2.6f, BW = BH * SD.Aspect;
		const float SideF = (float)Side;
		const float BLat = Fl - 1.45f;
		Box(Paint, BS, SideF * BLat, BaseZ + BH * 0.5f, 0.13f, BW * 0.5f + 0.10f, BH * 0.5f + 0.10f, C_DarkTrim);
		const float Lat0 = SideF * BLat - BW * 0.5f, Lat1 = SideF * BLat + BW * 0.5f;
		SignFront(Id, BS - 0.15f, Lat0, Lat1, BaseZ, true);
		SignFront(Id, BS + 0.15f, Lat0, Lat1, BaseZ, false);
		Box(Paint, BS, SideF * (Fl - 0.72f), BaseZ + 1.95f, 0.045f, 0.62f, 0.045f, C_Pole);
		Box(Paint, BS, SideF * (Fl - 0.72f), BaseZ + 0.40f, 0.045f, 0.62f, 0.045f, C_Pole);
	}

	// ------------------------------------------------------------------------------------------------ component helpers
	// Every staged component gets a globally unique object name: zones are built / torn down repeatedly inside one
	// world session (and two adjacent district zones are alive at once), so reusing a name inside Stage would collide
	// with the previous zone's object (this was the root cause of the HISM reorder-table assertion in multi-zone runs).
	template <typename T>
	T* NewZoneComp(USceneComponent* Parent, const FString& Name)
	{
		static int32 GWorldCompSerial = 0;
		const FString Unique = FString::Printf(TEXT("%s_%s_%d"), *Name, *Zone->Key.Replace(TEXT(":"), TEXT("_")), ++GWorldCompSerial);
		T* C = NewObject<T>(GM->Stage, *Unique);
		C->SetMobility(EComponentMobility::Movable);
		C->SetupAttachment(Parent ? Parent : Root);
		C->RegisterComponent();
		GM->StageComps.Add(C);
		Zone->Comps.Add(C);
		return C;
	}

	UStaticMeshComponent* AddStatic(const FString& Group, const FTransform& Xf, bool bShadow)
	{
		UStaticMesh* Mesh = ShanhaiAssets::FindMesh(Group, TEXT(""));
		if (!Mesh) { return nullptr; }
		UStaticMeshComponent* C = NewZoneComp<UStaticMeshComponent>(Root, FString::Printf(TEXT("W_%s_%d"), *Group.Replace(TEXT("/"), TEXT("_")), Zone->Comps.Num()));
		C->SetStaticMesh(Mesh);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetGenerateOverlapEvents(false);
		C->SetCastShadow(bShadow);
		C->bCastDynamicShadow = bShadow;
		C->SetRelativeTransform(Xf);
		return C;
	}

	// Multi-part GLB group (landmarks): pivot at Xf, one StaticMeshComponent per mesh in the group.
	int32 AddStaticGroup(const FString& Group, const FTransform& Xf, bool bShadow)
	{
		const TArray<FString>& Paths = ShanhaiAssets::GetMeshPaths(Group);
		if (Paths.Num() == 0) { return 0; }
		USceneComponent* Pivot = GM->MakeGroup(FString::Printf(TEXT("WGrp_%d"), Zone->Comps.Num()), Root, Xf);
		if (!Pivot) { return 0; }
		Zone->Comps.Add(Pivot);
		int32 Parts = 0;
		for (const FString& Path : Paths)
		{
			UStaticMesh* Mesh = ShanhaiAssets::LoadMeshByPath(Path);
			if (!Mesh) { continue; }
			UStaticMeshComponent* C = NewZoneComp<UStaticMeshComponent>(Pivot, FString::Printf(TEXT("WGrpPart_%d"), Parts));
			C->SetStaticMesh(Mesh);
			C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			C->SetGenerateOverlapEvents(false);
			C->SetCastShadow(bShadow);
			C->bCastDynamicShadow = bShadow;
			C->SetRelativeTransform(FTransform::Identity);
			++Parts;
		}
		return Parts;
	}

	void AddInst(const FString& Group, const FTransform& Xf) { Inst.FindOrAdd(Group).Add(Xf); }

	void AddLight(float LS, float Lat, float Z, const FLinearColor& Col, float Power, float Radius)
	{
		FLight L; L.Pos = At(LS, Lat, Z); L.Col = Col; L.Power = Power; L.Radius = Radius;
		Lights.Add(L);
	}

	void AddPerson(const TCHAR* Slug, float LS, float Lat, float GroundZ, float TargetH, float YawOff)
	{
		const float Sc = TargetH * 100.f / 190.f;
		const FVector2D P = At2(LS, Lat);
		AddStatic(FString(TEXT("ppl/")) + Slug, FTransform(FQuat(FVector(0, 0, 1), Fr(LS).Yaw + YawOff), FVector(P.X * 100.f, P.Y * 100.f, (EAt(LS) + GroundZ + 0.95f * Sc) * 100.f), FVector(Sc)), true);
		if (GenBranch) { ++NumBranchPeople; } else { ++NumPeople; }
	}

	void AddProp(const TCHAR* Slug, float LS, float Lat, float GroundZ, float YawOff, bool bShadow = true, float Scale = 1.f)
	{
		const FVector2D P = At2(LS, Lat);
		AddStatic(FString(TEXT("prop/")) + Slug, FTransform(FQuat(FVector(0, 0, 1), Fr(LS).Yaw + YawOff), FVector(P.X * 100.f, P.Y * 100.f, (EAt(LS) + GroundZ) * 100.f), FVector(Scale)), bShadow);
		++NumProps;
	}

	void AddVehicle(const TCHAR* Key, float LS, float Lat, float RoadZ, float ExtraYaw)
	{
		const ShanhaiVehicles::FSpec* Sp = ShanhaiVehicles::FindSpec(Key);
		if (!Sp) { return; }
		const FShanhaiRouteFrame F = Fr(LS);
		const FVector2D P = F.Pos + F.Right * Lat;
		const FVector Sc = ShanhaiVehicles::ScaleFor(*Sp);
		const float Drop = ShanhaiVehicles::BottomDropM(*Sp, Sc);
		const FTransform Xf(FQuat(FVector(0, 0, 1), F.Yaw + ExtraYaw + Sp->YawOff), FVector(P.X * 100.f, P.Y * 100.f, (EAt(LS) + RoadZ + Drop + 0.005f) * 100.f), Sc);
		if (AddStatic(FString(Key), Xf, true)) { if (GenBranch) { ++NumBranchVeh; } else { ++NumVeh; } }
	}

	// ------------------------------------------------------------------------------------------------ theme config
	FThemeCfg ThemeCfg(const FString& Theme) const
	{
		FThemeCfg T;
		if (Theme == TEXT("dense"))
		{
			T.Street = { 1, 2, 3, 4, 5, 6, 7, 15, 14, 0, 9, 2, 5, 3 };
			T.Tower = { 0, 1, 2, 3, 4 };
			T.TowerMinH = 46.f; T.TowerMaxH = 96.f; T.TowerChance = 0.8f;
		}
		else if (Theme == TEXT("modern"))
		{
			T.Street = { 1, 2, 3, 5, 14, 15, 6, 9, 0 };
			T.Tower = { 0, 1, 2, 3, 4 };
			T.TowerMinH = 50.f; T.TowerMaxH = 108.f; T.TowerChance = 0.85f;
		}
		else if (Theme == TEXT("tang"))
		{
			T.Street = { 13, 9, 8, 12, 0, 11, 6, 10, 13, 8, 9, 12 };
			T.Tower = { 0, 1 };
			T.TowerMinH = 26.f; T.TowerMaxH = 44.f; T.TowerChance = 0.16f;
			T.bLanterns = true;
		}
		else if (Theme == TEXT("mixed"))
		{
			T.Street = { 0, 1, 2, 3, 5, 6, 7, 9, 11, 12, 13, 14, 15 };
			T.Tower = { 0, 1, 2, 3, 4 };
			T.TowerMinH = 44.f; T.TowerMaxH = 84.f; T.TowerChance = 0.5f;
		}
		else
		{
			T.Street = { 0, 1, 2, 5, 9, 11, 14 };
			T.Tower = { 0, 1, 2, 3, 4 };
			T.TowerChance = 0.5f;
		}
		return T;
	}

	// ------------------------------------------------------------------------------------------------ per-district params
	struct FBandParams { FString Theme; float Density = 1.f, Setback = 14.f, MinH = 10.f, MaxH = 30.f, Skyline = 0.5f, LotGap = 0.f, Ped = 0.5f, Veh = 0.5f; };

	// Effective roadside parameters at local S: road defaults < district overrides < theme band (theme only).
	FBandParams ParamsAt(const FShanhaiCityRecipe& C, const FShanhaiRoadSpline& Rd, int32 Side, float S) const
	{
		FBandParams P;
		P.Theme = Rd.Theme; P.Density = Rd.BuildDensity; P.Setback = Rd.Setback; P.MinH = Rd.BuildMinH; P.MaxH = Rd.BuildMaxH;
		P.Skyline = Rd.SkylineDensity; P.LotGap = 0.f; P.Ped = Rd.PedDensity; P.Veh = Rd.VehDensity;
		for (const FShanhaiDistrictDef& D : C.Districts)
		{
			if (S >= D.S0 && S < D.S1)
			{
				if (!D.Theme.IsEmpty()) { P.Theme = D.Theme; }
				if (D.BuildDensity >= 0.f) { P.Density = D.BuildDensity; }
				if (D.Setback > 0.f) { P.Setback = D.Setback; }
				if (D.BuildMinH > 0.f) { P.MinH = D.BuildMinH; }
				if (D.BuildMaxH > 0.f) { P.MaxH = D.BuildMaxH; }
				if (D.SkylineDensity >= 0.f) { P.Skyline = D.SkylineDensity; }
				if (D.LotGap > 0.f) { P.LotGap = D.LotGap; }
				if (D.PedDensity >= 0.f) { P.Ped = D.PedDensity; }
				if (D.VehDensity >= 0.f) { P.Veh = D.VehDensity; }
				break;
			}
		}
		for (const FShanhaiThemeBand& B : C.ThemeBands) { if (B.Side == Side && S >= B.S0 && S < B.S1) { P.Theme = B.Theme; break; } }
		return P;
	}

	TArray<FShanhaiRiverBand> RiversOf(const FShanhaiCityRecipe& C) const
	{
		TArray<FShanhaiRiverBand> Out;
		if (C.Rivers.Num() > 0)
		{
			for (const FShanhaiRiverBand& R : C.Rivers) { if (R.S1 > R.S0 && FMath::Abs(R.Lat) > 10.f) { Out.Add(R); } }
		}
		else if (C.RiverS1 > C.RiverS0 && FMath::Abs(C.RiverLat) > 10.f)
		{
			FShanhaiRiverBand R; R.S0 = C.RiverS0; R.S1 = C.RiverS1; R.Lat = C.RiverLat; R.Width = C.RiverWidth; Out.Add(R);
		}
		return Out;
	}

	// ---- M5 branch helpers (all data-driven from C.Branches) ----
	// True on the branch side of the artery when S is inside one of the branch mouth openings (entry StartS or merge EndS).
	bool InBranchMouth(const FShanhaiCityRecipe& C, float S, int32 Side, float Margin) const
	{
		for (const FShanhaiBranchRoad& B : C.Branches)
		{
			if (Side * B.Side <= 0) { continue; }
			if (FMath::Abs(S - B.StartS) < Margin || FMath::Abs(S - B.EndS) < Margin) { return true; }
		}
		return false;
	}
	// True when a world-space footprint would collide with a branch road corridor (branch half width + 22 m buffer).
	bool BranchBlocked(const FShanhaiCityRecipe& C, const FVector2D& Center, float Radius) const
	{
		if (GenBranch) { return false; }
		for (const FShanhaiBranchRoad& B : C.Branches)
		{
			float BS = 0.f, BD = 0.f, BL = 0.f;
			if (ShanhaiWorld::NearestBranchPoint(B, Center.X, Center.Y, BS, BD, BL))
			{
				if (BD < Radius + B.HalfWidth + 22.f) { return true; }
			}
		}
		return false;
	}

	// ------------------------------------------------------------------------------------------------ road ribbon (city / district range [LS0..LS1])
	void BuildCityRoadAndGround(const FShanhaiCityRecipe& C, const FShanhaiRoadSpline& Rd)
	{
		const float Half = Rd.HalfWidth;
		const float WalkW = Rd.Sidewalk;
		const float WalkZ = 0.17f;
		const float SBeg = LS0 - 4.f, SEnd = LS1 + 2.f;
		const float LeftEdge = -(Half + WalkW - 0.1f);
		const TArray<FShanhaiRiverBand> Rivers = RiversOf(C);

		// ---- ground / grass (left side stops at the river quay inside each river band; right side reaches far)
		for (float S = SBeg; S < SEnd; S += 14.f)
		{
			const float E = FMath::Min(S + 14.f, SEnd);
			Up(GrassB, S, E, Half + WalkW - 0.1f, 260.f, -0.06f, CW, 9.f);
		}
		{
			TArray<float> Cuts;
			Cuts.Add(SBeg); Cuts.Add(SEnd);
			for (const FShanhaiRiverBand& R : Rivers)
			{
				Cuts.Add(FMath::Clamp(R.S0, SBeg, SEnd));
				Cuts.Add(FMath::Clamp(R.S1, SBeg, SEnd));
			}
			Cuts.Sort();
			for (int32 i = 0; i + 1 < Cuts.Num(); ++i)
			{
				const float A = Cuts[i], B = Cuts[i + 1];
				if (B - A < 0.05f) { continue; }
				const FShanhaiRiverBand* Active = nullptr;
				for (const FShanhaiRiverBand& R : Rivers) { if (B > R.S0 + 0.01f && A < R.S1 - 0.01f) { Active = &R; break; } }
				// A river band can span several kilometres and a 180-degree turn. A single quad
				// between its endpoints left a white void behind the pavement on the whole bend.
				for (float S = A; S < B; S += 8.f)
				{
					const float E = FMath::Min(S + 8.f, B);
					if (!Active) { Up(GrassB, S, E, -260.f, LeftEdge, -0.06f, CW, 9.f); continue; }
					const float NearBank = Active->Lat + 8.f, FarBank = Active->Lat - Active->Width;
					Up(GrassB, S, E, NearBank, LeftEdge, -0.06f, CW, 9.f);
					Up(WaterB, S, E, FarBank - 0.5f, NearBank + 0.5f, -2.35f, CW, 10.f);
					Up(GrassB, S, E, -260.f, FarBank, -0.06f, CW, 9.f);
					Face(Conc, S, E, -1, -FarBank, -2.52f, -0.05f, CW);
				}
			}
		}
		// ---- urban ground fill: paved forecourt apron behind both sidewalks (runs under the street-front buildings and across
		// the gaps between them, so the city reads as paving + facades instead of bare soil / grass at road level).
		for (float S = SBeg; S < SEnd; S += 10.f)
		{
			const float E = FMath::Min(S + 10.f, SEnd);
			Up(Conc, S, E, Half + WalkW - 0.1f, Half + WalkW + 13.f, 0.025f, CW, 6.f);
			Up(Conc, S, E, -(Half + WalkW + 13.f), LeftEdge, 0.025f, CW, 6.f);
		}
		// quay wall + promenade railing along every river band
		for (const FShanhaiRiverBand& R : Rivers)
		{
			const float QA = FMath::Max(R.S0, LS0), QB = FMath::Min(R.S1, LS1);
			for (float S = QA; S < QB; S += 8.f)
			{
				const float E = FMath::Min(S + 8.f, QB), M = 0.5f * (S + E), H = 0.5f * (E - S);
				Face(Conc, S, E, -1, FMath::Abs(R.Lat + 8.05f), -2.5f, -0.02f, CW);
				Box(Conc, M, R.Lat + 8.3f, -0.5f, H + 0.03f, 0.35f, 1.25f, C_Kerb, 1.5f);
				Box(Paint, M, R.Lat + 8.35f, 0.82f, H + 0.02f, 0.045f, 0.045f, C_Pole, 1.5f);
				Box(Paint, M, R.Lat + 8.35f, 0.52f, H + 0.02f, 0.035f, 0.035f, C_Pole, 1.5f);
				for (float SP = S; SP < E; SP += 2.6f) { Box(Paint, SP, R.Lat + 8.35f, 0.45f, 0.05f, 0.05f, 0.42f, C_Pole); }
			}
		}

		// ---- asphalt (z = 0)
		for (float S = SBeg; S < SEnd; S += 5.f)
		{
			const float E = FMath::Min(S + 5.f, SEnd);
			for (int32 c = 0; c < 4; ++c)
			{
				const float L0 = -Half + (2.f * Half) * c / 4.f, L1 = -Half + (2.f * Half) * (c + 1) / 4.f;
				Up(RoadB, S, E, L0, L1, 0.f, CW, 6.f);
			}
		}

		// ---- pavements + kerbs
		for (int32 Side = -1; Side <= 1; Side += 2)
		{
			for (float S = SBeg; S < SEnd; S += 7.5f)
			{
				const float E = FMath::Min(S + 7.5f, SEnd), M = 0.5f * (S + E), HL = 0.5f * (E - S) + 0.035f;
				if (InBranchMouth(C, M, Side, 15.f)) { continue; } // M5: keep the branch mouth open through the pavement
				Box(Conc, M, Side * (Half + WalkW * 0.5f), 0.085f, HL, WalkW * 0.5f, 0.085f, CW, 1.8f);
				Box(Conc, M, Side * (Half + 0.23f), 0.105f, HL, 0.23f, 0.105f, C_Kerb, 1.2f);
			}
			// Real streets have repeated paving joints and drainage details; break the unbroken sidewalk slab
			// into readable bays without spawning separate components (all detail stays in the existing buffers).
			for (float S = LS0 + 4.f; S < LS1 - 2.f; S += 3.2f)
			{
				if (NearCrossing(C, S, 4.5f)) { continue; }
				if (InBranchMouth(C, S, Side, 15.f)) { continue; }
				// M_Concrete ignores vertex tint. Use the vertex-colour pass for joints and tactile tiles.
				Up(Paint, S, S + 0.025f, Side * (Half + 0.48f), Side * (Half + WalkW - 0.18f), 0.178f,
					FLinearColor(0.085f, 0.085f, 0.08f), 1.2f);
			}
			// Small recessed storm grates just inside the kerb. Spacing is intentionally sparse to avoid
			// turning long city roads into a high-vertex patterned overlay.
			for (float S = LS0 + 18.f; S < LS1 - 12.f; S += 31.f)
			{
				if (NearCrossing(C, S, 8.f)) { continue; }
				if (InBranchMouth(C, S, Side, 15.f)) { continue; }
				const float DrainLat = Side * (Half + 0.72f);
				Box(Paint, S, DrainLat, 0.181f, 0.34f, 0.24f, 0.012f, C_DarkTrim, 0.8f);
				for (int32 Bar = -2; Bar <= 2; ++Bar)
				{
					Box(Conc, S, DrainLat + Side * (float)Bar * 0.075f, 0.196f, 0.27f, 0.018f, 0.008f,
						FLinearColor(0.38f, 0.40f, 0.41f), 0.5f);
				}
			}
		}
		// Tactile warning paving on both sidewalk approaches to each zebra crossing. Its amber contrast
		// and raised-dot pattern give close first-person views a familiar Chinese-city streetscape cue.
		for (const float CS : C.Crossings)
		{
			if (CS < LS0 - 5.f || CS > LS1 + 5.f) { continue; }
			for (int32 Side = -1; Side <= 1; Side += 2)
			{
				const float Lat0 = Side * (Half + 0.38f), Lat1 = Side * (Half + WalkW - 0.30f);
				for (int32 Approach = -1; Approach <= 1; Approach += 2)
				{
					const float T0 = CS + Approach * 5.8f;
					Up(Paint, T0 - 0.52f, T0 + 0.52f, Lat0, Lat1, 0.181f, FLinearColor(0.60f, 0.36f, 0.09f), 0.8f);
					for (float Lat = Lat0 + Side * 0.22f; Side > 0 ? Lat < Lat1 - 0.12f : Lat > Lat1 + 0.12f; Lat += Side * 0.42f)
					{
						Box(Paint, T0, Lat, 0.195f, 0.045f, 0.045f, 0.014f, FLinearColor(0.86f, 0.58f, 0.22f), 0.25f);
					}
				}
			}
		}

		// ---- lane paint: double yellow centre, dashed lane dividers, edge lines
		auto SolidLat = [&](float Lat, float HalfW, float S0, float S1, float Z, FShanhaiMeshBuf& B, const FLinearColor& Col)
		{
			for (float S = S0; S < S1; S += 8.f) { const float E = FMath::Min(S + 8.f, S1); Up(B, S, E, Lat - HalfW, Lat + HalfW, Z, Col, 2.f); }
		};
		auto DashS = [&](float Lat, float HalfW, float S0, float S1, float Dash, float Gap, float Z, FShanhaiMeshBuf& B, const FLinearColor& Col)
		{
			for (float S = S0; S < S1; S += Dash + Gap) { const float E = FMath::Min(S + Dash, S1); Up(B, S, E, Lat - HalfW, Lat + HalfW, Z, Col, 2.f); }
		};
		for (int32 Side = -1; Side <= 1; Side += 2)
		{
			SolidLat(Side * 0.21f, 0.065f, SBeg, SEnd, 0.028f, Paint, C_YellowLine);
			DashS(Side * (Half * 0.5f), 0.065f, SBeg, SEnd, 4.0f, 6.0f, 0.024f, LineB, CW);
			SolidLat(Side * (Half - 2.15f), 0.055f, SBeg, SEnd, 0.024f, LineB, CW);
			// parking-bay ticks
			if (Rd.VehDensity > 0.01f)
			{
				for (float S = LS0 + 24.f; S < LS1 - 30.f; S += 7.5f)
				{
					if (NearCrossing(C, S, 13.f)) { continue; }
					Up(LineB, S - 0.05f, S + 0.05f, Side * (Half - 2.0f), Side * (Half - 0.2f), 0.024f, CW);
				}
			}
		}

		// ---- zebra crossings + stop lines at recipe crossings inside this zone
		for (const float CS : C.Crossings)
		{
			if (CS < LS0 - 12.f || CS > LS1 + 12.f) { continue; }
			for (int32 k = 0; k < 5; ++k)
			{
				const float Z0 = CS - 5.2f + k * 1.05f;
				Up(LineB, Z0, Z0 + 0.48f, -Half + 0.5f, Half - 0.5f, 0.026f, CW);
			}
			Up(LineB, CS - 7.2f, CS - 6.75f, 0.35f, Half - 0.25f, 0.026f, CW);
			Up(LineB, CS + 6.75f, CS + 7.2f, -Half + 0.25f, -0.35f, 0.026f, CW);
			for (int32 Side = -1; Side <= 1; Side += 2)
			{
				Box(Conc, CS, Side * (Half + 2.4f), 0.20f, 2.4f, 1.9f, 0.17f, CW, 1.8f); // pedestrian refuge
				for (int32 k = 0; k < 3; ++k)
				{
					Box(Paint, CS - 1.6f + k * 1.6f, Side * (Half + 0.7f), 1.4f, 0.07f, 0.07f, 1.25f, C_Pole);
				}
				Box(Paint, CS, Side * (Half + 0.7f), 2.72f, 2.25f, 0.075f, 0.075f, C_Pole);
				for (int32 k = 0; k < 3; ++k)
				{
					const float Z = 4.55f - k * 0.42f;
					GlowFront(CS - 0.12f, Side * (Half + 2.3f) - 0.24f, Side * (Half + 2.3f) + 0.24f, Z - 0.14f, Z + 0.14f, k == 0 ? G_Red : (k == 1 ? G_Amber * 0.35f : G_Green * 0.25f), true);
					GlowFront(CS + 0.12f, Side * (Half - 2.3f) - 0.24f, Side * (Half - 2.3f) + 0.24f, Z - 0.14f, Z + 0.14f, k == 0 ? G_Red * 0.25f : (k == 1 ? G_Amber * 0.3f : G_Green), false);
				}
				Box(Paint, CS, Side * (Half + 2.3f), 4.35f, 0.15f, 0.28f, 0.56f, C_DarkTrim);
				AddLight(CS, Side * (Half + 2.1f), 4.2f, FLinearColor(0.55f, 1.0f, 0.62f), 60.f, 800.f);
			}
		}

		// ---- street lamps + trees (both sides)
		const float LampStep = FMath::Max(18.f, Rd.LampSpacing);
		// Plant coherent runs instead of repeating a rainbow of unrelated species at every lamp.
		const TCHAR* TreeKeys[5] = { TEXT("veg/camphor"), TEXT("veg/ginkgo"), TEXT("veg/camphor"), TEXT("veg/maple"), TEXT("veg/camphor") };
		for (int32 Side = -1; Side <= 1; Side += 2)
		{
			int32 LampIdx = 0;
			for (float S = LS0 + 16.f; S < LS1 - 10.f; S += LampStep)
			{
				if (NearCrossing(C, S, 9.f)) { continue; }
				if (InBranchMouth(C, S, Side, 30.f)) { continue; }
				const float LatP = Side * (Half + 0.62f);
				Box(Paint, S, LatP, 4.4f, 0.10f, 0.10f, 4.4f, C_Pole, 1.f);
				Box(Paint, S, Side * (Half - 0.43f), 8.74f, 0.07f, 1.05f, 0.07f, C_Pole, 1.f);
				Box(Paint, S, Side * (Half - 1.48f), 8.74f, 0.30f, 0.20f, 0.08f, C_Pole, 1.f);
				Box(Glow, S, Side * (Half - 1.48f), 8.64f, 0.26f, 0.16f, 0.035f, G_LampWarm);
				// every second lamp gets a real warm point light (budget: <= 34 per city zone)
				if ((LampIdx & 1) == 0 && Lights.Num() < 34)
				{
					AddLight(S, Side * (Half - 1.48f), 7.9f, FLinearColor(1.0f, 0.72f, 0.44f), 120.f, 1350.f);
				}
				++LampIdx;
			}
			// trees — HISM instances, alternate species by city character
			if (Rd.TreeSpacing > 0.01f)
			{
				int32 TreeIdx = 0;
				for (float S = LS0 + 24.f; S < LS1 - 12.f; S += Rd.TreeSpacing)
				{
					if (NearCrossing(C, S, 9.f)) { continue; }
					if (InBranchMouth(C, S, Side, 30.f)) { continue; }
					if (Side > 0 && S > 12.f && S < 86.f) { continue; }
					bool bGap = false;
					for (const FShanhaiLandmarkDef& L : C.Landmarks) { if (L.S >= 0.f && S > L.S - L.Gap && S < L.S + L.Gap && FMath::Sign(L.Lat) == (float)Side) { bGap = true; break; } }
					if (bGap) { continue; }
					const FString Key = TreeKeys[(TreeIdx / 6 + (Side > 0 ? 0 : 2)) % 5];
					const float LatT = Side * (Half + 1.35f + 0.3f * Rnd.FRand());
					const float Sc = 0.86f + 0.34f * Rnd.FRand();
					// Consume the same draws before opening sight lines: downstream lot choices stay identical.
					const FTransform Tree(FQuat(FVector(0, 0, 1), Rnd.FRand() * 2.f * PI), At(S + Rnd.FRandRange(-2.f, 2.f), LatT, 0.17f), FVector(Sc));
					bool bClearView = false;
					for (const FShanhaiLandmarkDef& L : C.Landmarks)
					{
						if (L.S < 0.f || L.Lat * Side <= 0.f) { continue; }
						const float Approach = FMath::Max(L.Gap + 16.f, 2.f * FMath::Abs(L.Lat) + 23.f);
						if (FMath::Abs(S - L.S) < Approach) { bClearView = true; break; }
					}
					if (!bClearView) { AddInst(Key, Tree); }
					++TreeIdx;
				}
			}
			// low planter boxes along the kerb on the pavement
			for (float S = LS0 + 40.f; S < LS1 - 20.f; S += 23.f)
			{
				if (NearCrossing(C, S, 10.f)) { continue; }
				if (InBranchMouth(C, S, Side, 24.f)) { continue; }
				AddProp(TEXT("planter_box_01"), S, Side * (Half + 1.25f), WalkZ, Side > 0 ? -HALF_PI : HALF_PI, true, 1.f);
			}
		}
	}

	bool NearCrossing(const FShanhaiCityRecipe& C, float S, float Margin) const
	{
		for (const float CS : C.Crossings) { if (FMath::Abs(S - CS) < Margin) { return true; } }
		return false;
	}
	float SegDensity(float D) const { return D; }

	// ------------------------------------------------------------------------------------------------ landmarks
	void PlaceLandmark(float LS, float Lat, float Z, float Scale, float ExtraYawDeg, const FString& Folder, const FString& Slug, float Radius, bool bCorridor)
	{
		const FString Group = ShanhaiWorld::ResolveLandmarkGroup(Folder, Slug);
		if (Group.IsEmpty())
		{
			++NumLandmarksMissing;
			UE_LOG(LogTemp, Warning, TEXT("[World][Landmark] missing GLB for %s (expected group landmark/%s/%s) — skipped"), *Slug, *Folder, *Slug);
			return;
		}
		const float Side = Lat >= 0.f ? 1.f : -1.f;
		const float Yaw = Fr(LS).Yaw + (Lat >= 0.f ? -HALF_PI : HALF_PI) + FMath::DegreesToRadians(ExtraYawDeg);
		const FTransform Xf(FQuat(FVector(0, 0, 1), Yaw), At(LS, Lat, Z), FVector(Scale));
		const int32 Parts = AddStaticGroup(Group, Xf, true);
		if (Parts > 0)
		{
			++NumLandmarks;
			UE_LOG(LogTemp, Display, TEXT("[World][Landmark] placed %s group=%s pos=(%s) yaw=%.1f parts=%d"), *Slug, *Group, *At(LS, Lat, Z).ToCompactString(), FMath::RadiansToDegrees(Yaw), Parts);
		}
		else
		{
			++NumLandmarksMissing;
			UE_LOG(LogTemp, Warning, TEXT("[World][Landmark] group %s has no loadable mesh — skipped"), *Group);
		}
		// a soft glow strip on the pavement marks every landmark forecourt even before its GLB is imported.
		const float RingLat = Side * (FMath::Min(FMath::Abs(Lat), 34.f) - 3.5f);
		for (int32 k = 0; k < 6; ++k)
		{
			GlowFront(LS - 5.f + k * 2.f, RingLat - 0.8f, RingLat + 0.8f, 0.03f, 0.05f, G_Amber * 0.8f);
		}
	}

	// ------------------------------------------------------------------------------------------------ mint building placement
	struct FPlaced { float W = 0.f, D = 0.f, H = 0.f, Sc = 1.f, LatFront = 0.f, LatC = 0.f; };

	FPlaced PlaceMint(float SMid, int32 Side, float TargetH, int32 SpecIdx, float LatFrontAbs, bool bShadow = true)
	{
		const TArray<ShanhaiBuildings::FSpec>& Cat = ShanhaiBuildings::StreetCatalog();
		const ShanhaiBuildings::FSpec& Sp = Cat[SpecIdx % Cat.Num()];
		const float Ht = FMath::Min(TargetH, Sp.MaxH > 0.f ? Sp.MaxH : TargetH);
		const float Sc = FMath::Min3(Ht / Sp.RawH, 25.f / Sp.RawW, 15.6f / Sp.RawD);
		FPlaced P;
		P.W = Sp.RawW * Sc; P.D = Sp.RawD * Sc; P.H = Sp.RawH * Sc; P.Sc = Sc; P.LatFront = LatFrontAbs;
		P.LatC = (float)Side * (LatFrontAbs + 0.02f + 0.5f * P.D);
		const FTransform Xf(FQuat(FVector(0, 0, 1), Fr(SMid).Yaw + (Side < 0 ? HALF_PI : -HALF_PI)), At(SMid, P.LatC, 0.5f * P.H), FVector(Sc));
		const FString Key = FString(TEXT("bld/")) + Sp.Slug;
		if (AddStatic(Key, Xf, bShadow)) { if (GenBranch) { ++NumBranchBuildings; } else { ++NumBuildings; } ReserveLot(SMid, P.LatC, P.W, P.D); }
		return P;
	}

	void PlaceTower(float SMid, int32 Side, float TargetH, int32 SpecIdx, float LatFrontAbs)
	{
		const TArray<ShanhaiBuildings::FSpec>& Cat = ShanhaiBuildings::TowerCatalog();
		const ShanhaiBuildings::FSpec& Sp = Cat[SpecIdx % Cat.Num()];
		const float Sc = FMath::Min3(TargetH / Sp.RawH, 34.f / Sp.RawW, 30.f / Sp.RawD);
		const float H = Sp.RawH * Sc;
		const float D = Sp.RawD * Sc;
		const float LatC = (float)Side * (LatFrontAbs + 0.5f * D);
		const bool bShadow = LatFrontAbs < 48.f && H < 80.f;
		if (GenCity && !GenBranch && BranchBlocked(*GenCity, At2(SMid, LatC), 0.5f * FMath::Max(Sp.RawW * Sc, D) + 3.f)) { return; }
		const FTransform Xf(FQuat(FVector(0, 0, 1), Fr(SMid).Yaw + (Side < 0 ? HALF_PI : -HALF_PI)), At(SMid, LatC, 0.5f * H), FVector(Sc));
		const FString Key = FString(TEXT("bld/")) + Sp.Slug;
		if (AddStatic(Key, Xf, bShadow))
		{
			if (GenBranch) { ++NumBranchBuildings; } else { ++NumTowers; }
			ReserveLot(SMid, LatC, Sp.RawW * Sc, D);
			if (bShadow) { ++NumTowersShadow; }
			if (H > 58.f)
			{
				Box(Glow, SMid, LatC, H + 0.7f, 0.22f, 0.22f, 0.22f, G_Red);
				Box(Glow, SMid, LatC, H - 2.2f, 0.16f, 0.16f, 0.55f, G_WarmC * 0.8f);
			}
		}
	}

	// Facade dressing on a mint.gg street building: warm shopfront glazing, random lit upper windows, shop sign, blade sign.
	void DressMint(int32 Side, float S0, float S1, float H, float Fl, int32 SignSet, bool bLanterns, bool bAllowBlade)
	{
		const float W = S1 - S0;
		const float SM = 0.5f * (S0 + S1);
		const float Facade = Fl - 0.05f; // 7 cm proud of the mint.gg facade plane (Fl + 0.02) to avoid z-fighting
		const int32 Bays = FMath::Clamp(FMath::RoundToInt(W / 3.6f), 1, 6);
		const float BW = W / (float)Bays;
		for (int32 b = 0; b < Bays; ++b)
		{
			const float A = S0 + (float)b * BW + 0.5f, B = A + BW - 1.0f;
			if (B - A < 0.6f) { continue; }
			const float T = Rnd.FRand();
			const FLinearColor GC = T < 0.55f ? PickWarm(Rnd) * 0.92f : (T < 0.8f ? G_WarmB * 0.6f : G_Glass * 1.6f);
			GlowFace(A, B, Side, Facade - 0.02f, 0.55f, 2.55f, GC);
		}
		if (H > 7.5f)
		{
			const int32 Rows = FMath::Clamp(FMath::FloorToInt((H - 5.2f) / 3.1f), 1, 9);
			const int32 Cols = FMath::Clamp(FMath::FloorToInt(W / 3.4f), 1, 6);
			const float CW_ = W / (float)Cols;
			for (int32 r = 0; r < Rows; ++r)
			{
				const float Z0 = 5.0f + (float)r * 3.1f;
				if (Z0 + 1.7f > H - 0.6f) { break; }
				for (int32 c = 0; c < Cols; ++c)
				{
					if (Rnd.FRand() > 0.34f) { continue; }
					const float A = S0 + (float)c * CW_ + 0.75f, B = S0 + (float)(c + 1) * CW_ - 0.75f;
					if (B - A < 0.4f) { continue; }
					const float T = Rnd.FRand();
					const FLinearColor GC = T < 0.6f ? PickWarm(Rnd) * (0.55f + 0.35f * Rnd.FRand()) : FLinearColor(0.42f, 0.52f, 0.64f) * (0.55f + 0.3f * Rnd.FRand());
					GlowFace(A, B, Side, Facade - 0.02f, Z0, Z0 + 1.65f, GC);
				}
			}
		}
		const FLinearColor BackCol = (SignSet == 1) ? FLinearColor(0.10f, 0.07f, 0.045f) : (SignSet == 2 ? FLinearColor(0.07f, 0.085f, 0.065f) : FLinearColor(0.06f, 0.055f, 0.06f));
		const float BoardW = FMath::Min(W - 1.0f, 9.5f);
		Box(Paint, SM, Side * (Facade - 0.10f), 4.08f, BoardW * 0.5f + 0.14f, 0.06f, 0.62f, BackCol, 2.f);
		Box(Paint, SM, Side * (Facade - 0.13f), 4.62f, BoardW * 0.5f + 0.14f, 0.035f, 0.035f, SignSet == 0 ? G_Amber : (SignSet == 1 ? FLinearColor(0.82f, 0.20f, 0.12f) : FLinearColor(0.22f, 0.72f, 0.46f)), 1.f);
		const int32 SignId = PickFasciaSign(SignSet);
		if (SignId >= 0) { SignFit(SignId, SM, BoardW, 4.06f, Side, Facade - 0.18f, 1.04f); }
		if (bAllowBlade && W > 9.f && Rnd.FRand() < 0.62f)
		{
			const int32 BladeId = PickBladeSign(SignSet);
			if (BladeId >= 0) { BladeSign(BladeId, S1 - 1.15f, Side, Facade, H > 13.f ? 6.6f : 4.9f); }
		}
		if (bLanterns)
		{
			for (float SL = S0 + 0.9f; SL < S1 - 0.6f; SL += 1.7f)
			{
				Box(Paint, SL, Side * (Facade - 0.35f), 4.86f, 0.02f, 0.02f, 0.20f, C_DarkTrim);
				Box(Glow, SL, Side * (Facade - 0.35f), 4.52f, 0.15f, 0.15f, 0.19f, G_Lantern);
				Box(Paint, SL, Side * (Facade - 0.35f), 4.74f, 0.08f, 0.08f, 0.03f, C_YellowLine);
			}
		}
	}

	int32 PickFasciaSign(int32 SignSet) const
	{
		static const int32 Set0[] = { CS_Hotpot, CS_Noodles, CS_Supermarket, CS_Fresh, CS_Fruit, CS_Flower, CS_Bakery, CS_Bookstore, CS_Hotel, CS_Coffee, CS_Dock };
		static const int32 Set1[] = { CS_Noodles, CS_Tea, CS_Bookstore, CS_Bakery, CS_Fruit, CS_Coffee, CS_Hotel, CS_Dock, CS_Hotpot };
		static const int32 Set2[] = { CS_Hotpot, CS_Tea, CS_Fruit, CS_Flower, CS_Supermarket, CS_Bakery, CS_Coffee, CS_Bookstore, CS_Fresh, CS_Dock };
		if (SignSet == 1) { return Set1[Rnd.RandRange(0, UE_ARRAY_COUNT(Set1) - 1)]; }
		if (SignSet == 2) { return Set2[Rnd.RandRange(0, UE_ARRAY_COUNT(Set2) - 1)]; }
		return Set0[Rnd.RandRange(0, UE_ARRAY_COUNT(Set0) - 1)];
	}
	int32 PickBladeSign(int32 SignSet) const
	{
		static const int32 Set0[] = { CS_VHotpot, CS_VFresh, CS_VMarket, CS_VCoffee, CS_VBook };
		static const int32 Set1[] = { CS_VTea, CS_VBook, CS_VCoffee, CS_VFresh, CS_VHotpot };
		static const int32 Set2[] = { CS_VHotpot, CS_VFresh, CS_VMarket, CS_VCoffee, CS_VTea };
		if (SignSet == 1) { return Set1[Rnd.RandRange(0, UE_ARRAY_COUNT(Set1) - 1)]; }
		if (SignSet == 2) { return Set2[Rnd.RandRange(0, UE_ARRAY_COUNT(Set2) - 1)]; }
		return Set0[Rnd.RandRange(0, UE_ARRAY_COUNT(Set0) - 1)];
	}

	// Old-street scanned house (Fab/Megascans S1–S3, real metre scale): wall front at LatFrontAbs; returns width used.
	float PlaceScanned(int32 Model, float SStart, int32 Side, float LatFrontAbs, int32 SignSet)
	{
		const ShanhaiScanned::FSpec& Sp = ShanhaiScanned::Catalog()[Model % 3];
		const float SMid = SStart + 0.5f * Sp.W;
		const float LatC = (float)Side * (LatFrontAbs + 0.02f + 0.5f * Sp.D);
		const FTransform Xf(FQuat(FVector(0, 0, 1), Fr(SMid).Yaw + (Side < 0 ? HALF_PI : -HALF_PI)), At(SMid, LatC, 0.f), FVector(1.f));
		if (AddStatic(FString(TEXT("scan/")) + Sp.Slug, Xf, true))
		{
			++NumScanned; ++NumBuildings;
			ReserveLot(SMid, LatC, Sp.W + 0.5f, Sp.D + 0.7f);
		}
		const float Facade = LatFrontAbs + 0.02f - 0.14f;
		Box(Paint, SMid, Side * (Facade - 0.04f), 3.02f, Sp.W * 0.5f - 0.2f, 0.055f, 0.44f, C_WoodDark, 2.f);
		const int32 SignId = PickFasciaSign(SignSet);
		if (SignId >= 0) { SignFit(SignId, SMid, FMath::Min(Sp.W - 1.5f, 5.4f), 3.02f, Side, Facade - 0.11f, 0.74f); }
		for (int32 b = 0; b < 2; ++b)
		{
			const float A = SStart + 0.8f + b * (Sp.W * 0.5f - 0.2f), B = A + Sp.W * 0.5f - 1.8f;
			if (B - A > 0.5f) { GlowFace(A, B, Side, Facade - 0.03f, 0.65f, 2.35f, PickWarm(Rnd) * 0.85f); }
		}
		const FLinearColor WinCol = PickWarm(Rnd) * (0.55f + 0.25f * Rnd.FRand());
		for (int32 w = 0; w < Sp.NWin && w < 3; ++w)
		{
			if (Rnd.FRand() > 0.55f) { continue; }
			const float SW = SMid + Sp.WinX[w] * Sp.W * 0.9f;
			GlowFace(SW - 0.55f, SW + 0.55f, Side, Facade - 0.03f, Sp.WinZ0[w] + 0.1f, Sp.WinZ1[w] - 0.1f, WinCol);
		}
		if (Rnd.FRand() < 0.5f)
		{
			const int32 BladeId = PickBladeSign(SignSet);
			if (BladeId >= 0) { BladeSign(BladeId, SStart + 1.1f, Side, LatFrontAbs, 3.25f); }
		}
		return Sp.W;
	}

	// ------------------------------------------------------------------------------------------------ city lots (range [LS0..LS1])
	void BuildCityLots(const FShanhaiCityRecipe& C, const FShanhaiRoadSpline& Rd)
	{
		const int32 SignSet = C.SignSet;
		struct FGap { int32 Side; float S0, S1; };
		TArray<FGap> Gaps;
		if (LS0 <= 10.f && LS1 >= 90.f) { Gaps.Add({ +1, 10.f, 90.f }); } // hub apron (handled by BuildCityHub)
		for (const FShanhaiLandmarkDef& L : C.Landmarks)
		{
			if (L.S < 0.f) { continue; }
			Gaps.Add({ L.Lat >= 0.f ? +1 : -1, L.S - L.Gap, L.S + L.Gap });
		}
		for (const float CS : C.Crossings) { Gaps.Add({ +1, CS - 8.5f, CS + 8.5f }); Gaps.Add({ -1, CS - 8.5f, CS + 8.5f }); }
		// M5: keep the artery street wall open where a branch loop forks off / merges back in.
		for (const FShanhaiBranchRoad& B : C.Branches)
		{
			Gaps.Add({ B.Side, B.StartS - 17.f, B.StartS + 17.f });
			Gaps.Add({ B.Side, B.EndS - 17.f, B.EndS + 17.f });
		}
		auto InGap = [&Gaps](int32 Side, float S, float& OutEnd)
		{
			for (const FGap& G : Gaps) { if (G.Side == Side && S >= G.S0 && S < G.S1) { OutEnd = G.S1; return true; } }
			return false;
		};

		// skyline tower budget for this zone (towers per km ≈ 15 × district SkylineDensity, capped 30/zone)
		const FBandParams MidP = ParamsAt(C, Rd, +1, 0.5f * (LS0 + LS1));
		const int32 TowerBudget = FMath::Clamp(FMath::RoundToInt(15.f * MidP.Skyline * (Len / 1000.f)), 0, 30);
		int32 TowersLeft = TowerBudget;
		const bool bTowerRoom = Len > 60.f;
		// Left-side river bands occupy the buildable strip: no street-front lots, no backdrop towers inside [RiverS0..RiverS1].
		const TArray<FShanhaiRiverBand> RiverBands = RiversOf(C);

		for (int32 Side = -1; Side <= 1; Side += 2)
		{
			float Cur = LS0 + 20.f;
			int32 LastStreetIdx = -1;
			int32 OldLeft = 0;
			while (Cur < LS1 - 22.f)
			{
				if (Side < 0)
				{
					bool bInRiver = false;
					for (const FShanhaiRiverBand& R : RiverBands) { if (Cur + 0.5f >= R.S0 - 1.f && Cur + 0.5f < R.S1 + 2.f) { Cur = R.S1 + 2.5f; bInRiver = true; break; } }
					if (bInRiver) { continue; }
				}
				float GapEnd = 0.f;
				if (InGap(Side, Cur + 0.5f, GapEnd)) { Cur = FMath::Max(Cur + 0.5f, GapEnd); continue; }
				const FBandParams BP = ParamsAt(C, Rd, Side, Cur + 2.f);
				const float Fl = BP.Setback;
				const FString& Theme = BP.Theme;
				if (Theme == TEXT("old"))
				{
					// scanned Megascans old-street row: fill this theme band with S1/S2/S3 houses, gaps are skipped by InGap
					static const int32 OldSeq[] = { 0, 1, 2, 0, 1, 0, 2, 1, 0, 2 };
					const int32 Model = OldSeq[OldLeft % UE_ARRAY_COUNT(OldSeq)];
					const float WNeed = ShanhaiScanned::Catalog()[Model].W;
					float NextGapEnd = 0.f;
					if (Cur + WNeed > LS1 - 22.f) { break; }
					if (InGap(Side, Cur + WNeed * 0.5f, NextGapEnd) || InGap(Side, Cur + WNeed - 0.6f, NextGapEnd))
					{
						Cur = FMath::Max(Cur + 0.5f, NextGapEnd);
						continue;
					}
					if (BranchBlocked(C, At2(Cur + WNeed * 0.5f, Side * (Fl + 3.f)), WNeed * 0.5f + 4.f)) { Cur += 7.f; continue; }
					PlaceScanned(Model, Cur, Side, Fl, SignSet);
					++OldLeft;
					Cur += WNeed + 0.45f + 0.5f * Rnd.FRand() + BP.LotGap;
					if ((OldLeft % 3) == 1 && Lights.Num() < 34) { AddLight(Cur - WNeed * 0.5f, Side * (Fl - 2.0f), 4.0f, FLinearColor(1.0f, 0.68f, 0.40f), 130.f, 1250.f); }
					continue;
				}
				const FThemeCfg TC = ThemeCfg(Theme);
				if (Rnd.FRand() > BP.Density) { Cur += 5.f + BP.LotGap; continue; }
				int32 SpecIdx = TC.Street[Rnd.RandRange(0, TC.Street.Num() - 1)];
				if (SpecIdx == LastStreetIdx) { SpecIdx = TC.Street[(TC.Street.Find(SpecIdx) + 1 + Rnd.RandRange(0, 1)) % TC.Street.Num()]; }
				const float T = Rnd.FRand();
				const float TargetH = FMath::Lerp(BP.MinH, BP.MaxH, T * T * 0.55f + T * 0.45f);
				const ShanhaiBuildings::FSpec& Sp0 = ShanhaiBuildings::StreetCatalog()[SpecIdx];
				const float EstSc = FMath::Min3(TargetH / Sp0.RawH, (FMath::Min(TargetH, Sp0.MaxH > 0.f ? Sp0.MaxH : TargetH)) / Sp0.RawH, 15.6f / Sp0.RawD);
				const float EstW = Sp0.RawW * EstSc;
				if (Cur + EstW > LS1 - 18.f) { break; }
				float G2 = 0.f;
				if (InGap(Side, Cur + EstW * 0.5f, G2) || InGap(Side, Cur + EstW - 0.4f, G2)) { Cur = FMath::Max(Cur + 0.5f, G2); continue; }
				// M5: the branch loop cuts through the backdrop rows — leave a clear corridor around it.
				if (BranchBlocked(C, At2(Cur + 0.5f * EstW, Side * (Fl + 7.f)), EstW * 0.5f + 8.f)) { Cur += FMath::Max(6.f, EstW * 0.6f); continue; }
				const FPlaced P = PlaceMint(Cur + 0.5f * EstW, Side, TargetH, SpecIdx, Fl, true);
				LastStreetIdx = SpecIdx;
				const float S0 = Cur + 0.5f * (EstW - P.W), S1 = S0 + P.W;
				DressMint(Side, S0, S1, P.H, Fl, SignSet, TC.bLanterns, TC.bLanterns || P.H < 24.f);
				if (Lights.Num() < 34 && Rnd.FRand() < 0.5f)
				{
					const FLinearColor Warm(1.0f, 0.70f, 0.42f);
					AddLight(Cur + 0.5f * EstW, Side * (Fl - 2.0f), 4.4f, Warm, 105.f, 1150.f);
				}
				// backdrop towers behind this lot
				if (bTowerRoom && TowersLeft > 0 && Rnd.FRand() < TC.TowerChance && TC.Tower.Num() > 0 && !InGap(Side, Cur + 0.5f * EstW, G2))
				{
					const int32 N = (Rnd.FRand() < 0.42f && TowersLeft > 1) ? 2 : 1;
					for (int32 t = 0; t < N && TowersLeft > 0; ++t)
					{
						const float TH = Rnd.FRandRange(TC.TowerMinH, TC.TowerMaxH);
						const int32 TIdx = TC.Tower[Rnd.RandRange(0, TC.Tower.Num() - 1)];
						const float LatFront = Fl + 17.f + 4.f * Rnd.FRand() + t * 21.f;
						const float TS = Cur + 0.5f * EstW + Rnd.FRandRange(-7.f, 7.f) + t * (Rnd.FRand() < 0.5f ? 17.f : -15.f);
						PlaceTower(FMath::Clamp(TS, LS0 + 14.f, LS1 - 14.f), Side, TH, TIdx, LatFront);
						--TowersLeft;
					}
				}
				Cur = S1 + 0.6f + 1.3f * Rnd.FRand() + BP.LotGap;
			}
		}
	}

	// Depot / warehouse apron at the start of every city (right side, first zone only): real GLB blocks, dock canopy, containers, vans.
	void BuildCityHub(const FShanhaiCityRecipe& C, const FShanhaiRoadSpline& Rd)
	{
		const float Half = Rd.HalfWidth;
		const float HubFl = ParamsAt(C, Rd, +1, 30.f).Setback;
		const float S0 = 8.f, S1 = 92.f, SM = 0.5f * (S0 + S1);
		for (float S = S0; S < S1; S += 7.f) { Box(Conc, S + 3.5f, Half + 6.4f, 0.092f, 3.6f, 6.35f, 0.085f, CW, 1.8f); }
		Box(Paint, SM, Half + 0.45f, 0.12f, (S1 - S0) * 0.5f, 0.07f, 0.05f, C_YellowLine, 1.f);
		for (float S = S0 + 6.f; S < S1 - 4.f; S += 7.5f) { Box(Paint, S, Half + 3.0f, 0.105f, 1.3f, 0.06f, 0.045f, C_YellowLine, 1.f); }
		const int32 IdxA = (C.SignSet == 1) ? 9 : 1;
		const int32 IdxB = (C.SignSet == 1) ? 0 : 9;
		PlaceMint(S0 + 22.f, +1, 13.5f, IdxA, HubFl + 3.6f, true);
		PlaceMint(S0 + 56.f, +1, 12.0f, IdxB, HubFl + 3.6f, true);
		SignFit(CS_Dock, S0 + 22.f, 7.4f, 5.3f, +1, HubFl + 3.46f, 1.3f);
		SignFit(CS_Fresh, S0 + 56.f, 7.4f, 5.0f, +1, HubFl + 3.46f, 1.3f);
		Box(Paint, SM, Half + 4.3f, 5.75f, 15.f, 2.1f, 0.11f, FLinearColor(0.09f, 0.10f, 0.13f), 2.f);
		Box(Paint, SM, Half + 2.24f, 5.42f, 15.f, 0.08f, 0.34f, FLinearColor(0.12f, 0.15f, 0.20f), 1.f);
		Box(Paint, SM, Half + 2.20f, 5.76f, 15.f, 0.10f, 0.055f, C_OrangeHub, 1.f);
		for (float SP = S0 + 5.f; SP < S1 - 2.f; SP += 9.5f)
		{
			Box(Paint, SP, Half + 2.42f, 2.72f, 0.09f, 0.09f, 2.72f, C_PoleLight, 1.f);
			Box(Glow, SP + 4.6f, Half + 4.3f, 5.60f, 0.9f, 0.32f, 0.035f, G_LampWarm);
		}
		Box(Paint, S0 + 4.5f, HubFl + 0.3f, 1.42f, 1.35f, 1.05f, 1.22f, C_ContainerA, 1.6f);
		Box(Paint, S0 + 4.5f, HubFl + 0.3f, 3.86f, 1.35f, 1.05f, 1.12f, C_ContainerB, 1.6f);
		Box(Paint, S0 + 78.5f, HubFl + 0.2f, 1.42f, 1.35f, 1.05f, 1.22f, C_ContainerC, 1.6f);
		for (int32 k = 0; k < 5; ++k) { Box(Paint, S0 + 3.5f + k * 0.52f, HubFl - 1.25f, 1.42f, 0.04f, 0.025f, 1.18f, C_ContainerA * 0.72f); }
		Box(Paint, S0 + 40.f, Half + 2.2f, 1.28f, 0.42f, 0.32f, 0.22f, FLinearColor(0.85f, 0.38f, 0.10f), 0.6f);
		Box(Paint, S0 + 40.7f, Half + 2.2f, 1.28f, 0.42f, 0.32f, 0.22f, FLinearColor(0.20f, 0.42f, 0.18f), 0.6f);
		Box(Paint, S0 + 40.35f, Half + 2.2f, 1.74f, 0.42f, 0.32f, 0.22f, FLinearColor(0.85f, 0.38f, 0.10f), 0.6f);
		AddVehicle(TEXT("veh/refrigerated-delivery-van"), S0 + 13.f, Half + 3.1f, 0.177f, 0.f);
		AddVehicle(TEXT("veh/white-delivery-van"), S0 + 68.f, Half + 3.1f, 0.177f, 0.f);
		AddPerson(TEXT("delivery-driver-character"), S0 + 16.f, Half + 2.2f, 0.177f, 1.72f, 0.4f);
		AddPerson(TEXT("shopkeeper-in-apron"), S0 + 47.f, Half + 1.9f, 0.177f, 1.68f, -0.7f);
		AddPerson(TEXT("office-worker-character"), S0 + 52.f, Half + 2.6f, 0.177f, 1.74f, 1.2f);
		AddLight(S0 + 16.f, Half + 3.2f, 5.2f, FLinearColor(1.0f, 0.72f, 0.42f), 170.f, 1350.f);
		AddLight(S0 + 44.f, Half + 3.2f, 5.2f, FLinearColor(1.0f, 0.72f, 0.42f), 170.f, 1350.f);
		AddLight(S0 + 72.f, Half + 3.2f, 5.2f, FLinearColor(1.0f, 0.72f, 0.42f), 170.f, 1350.f);
	}

	// ------------------------------------------------------------------------------------------------ stop markers + street life (range [LS0..LS1])
	void BuildCityStopsAndLife(const FShanhaiCityRecipe& C, const FShanhaiRoadSpline& Rd)
	{
		const float Half = Rd.HalfWidth, WalkZ = 0.17f;
		for (const FShanhaiStopDef& St : C.Stops)
		{
			if (St.S < LS0 || St.S >= LS1 || St.Lat < 0.f) { continue; } // one zone owns each stop (by S); corridor stops are drawn by their service area
			const float S = St.S;
			const float L0 = Half - 2.15f, L1 = Half - 0.25f;
			const FLinearColor Col = (St.Type == TEXT("depot")) ? G_Teal : (St.Type == TEXT("pickup") ? G_Amber : (St.Type == TEXT("delivery") ? G_Pink : G_Green));
			Up(Glow, S - 8.5f, S + 8.5f, L0 - 0.09f, L0 + 0.09f, 0.031f, Col);
			Up(Glow, S - 8.5f, S - 8.3f, L0, L1, 0.031f, Col);
			Up(Glow, S + 8.3f, S + 8.5f, L0, L1, 0.031f, Col);
			Up(Glow, S - 8.5f, S + 8.5f, L1 - 0.09f, L1 + 0.09f, 0.031f, Col);
			for (float SD = S - 7.f; SD < S + 7.5f; SD += 2.2f) { Up(Paint, SD, SD + 1.1f, L0 + 0.22f, L1 - 0.22f, 0.027f, C_YellowLine); }
			Box(Paint, S - 9.2f, Half + 0.62f, 0.55f, 0.09f, 0.09f, 0.42f, C_Pole, 1.f);
			Box(Glow, S - 9.2f, Half + 0.62f, 1.05f, 0.15f, 0.15f, 0.15f, Col);
			Box(Paint, S + 9.2f, Half + 0.62f, 0.55f, 0.09f, 0.09f, 0.42f, C_Pole, 1.f);
			Box(Glow, S + 9.2f, Half + 0.62f, 1.05f, 0.15f, 0.15f, 0.15f, Col);
			Box(Paint, S - 8.6f, Half + 1.7f, 1.55f, 0.05f, 0.05f, 1.45f, C_Pole, 1.f);
			Box(Paint, S - 8.6f, Half + 1.7f, 3.15f, 0.09f, 0.52f, 0.36f, FLinearColor(0.06f, 0.08f, 0.10f), 1.f);
			Box(Glow, S - 8.6f, Half + 1.7f, 3.15f, 0.03f, 0.42f, 0.24f, Col * 0.85f);
			AddProp(TEXT("painted_wooden_bench"), S + 11.5f, Half + 1.35f, WalkZ, -HALF_PI);
			++NumStops;
		}

		// pedestrians along both pavements (theme-driven: 古都/老街 use tourists/elders/families)
		static const TCHAR* People[] = {
			TEXT("walking-pedestrian-man"), TEXT("walking-pedestrian-woman"), TEXT("chinese-man-in-casual-clothes"), TEXT("chinese-woman-in-casual-clothes"),
			TEXT("tourist-with-camera"), TEXT("student-with-backpack"), TEXT("office-worker-character"), TEXT("female-office-worker"),
			TEXT("couple-holding-hands"), TEXT("elderly-asian-man"), TEXT("elderly-asian-woman"), TEXT("delivery-driver-character"),
			TEXT("shopkeeper-in-apron"), TEXT("florist-with-bouquet"), TEXT("barista-character"), TEXT("man-in-casual-clothes") };
		static const TCHAR* PeopleAncient[] = {
			TEXT("tourist-with-camera"), TEXT("chinese-man-in-casual-clothes"), TEXT("chinese-woman-in-casual-clothes"), TEXT("elderly-asian-man"),
			TEXT("elderly-asian-woman"), TEXT("family-of-four"), TEXT("couple-holding-hands"), TEXT("student-with-backpack"), TEXT("shopkeeper-in-apron") };
		for (int32 Side = -1; Side <= 1; Side += 2)
		{
			for (float S = LS0 + 26.f; S < LS1 - 14.f; S += 12.f)
			{
				const FBandParams PB = ParamsAt(C, Rd, Side, S);
				if (Rnd.FRand() > 0.25f + 0.75f * FMath::Clamp(PB.Ped, 0.f, 1.f)) { continue; }
				if (S > 12.f && S < 86.f && Side > 0) { continue; }
				if (InBranchMouth(C, S, Side, 30.f)) { continue; }
				const bool bAncient = (PB.Theme == TEXT("tang") || PB.Theme == TEXT("old"));
				const TCHAR* Slug = bAncient ? PeopleAncient[Rnd.RandRange(0, UE_ARRAY_COUNT(PeopleAncient) - 1)] : People[Rnd.RandRange(0, UE_ARRAY_COUNT(People) - 1)];
				const float LatP = Side * (Half + 1.75f + FMath::Max(0.f, Rd.Sidewalk - 2.20f) * Rnd.FRand());
				const float YawOff = (Rnd.FRand() < 0.5f ? 0.f : PI) + Rnd.FRandRange(-0.7f, 0.7f);
				AddPerson(Slug, S, LatP, WalkZ, Rnd.FRandRange(1.62f, 1.80f), YawOff);
			}
		}

		// kerb-side parked vehicles (real CC0 PBR GLBs) in the outer lane
		if (Rd.VehDensity > 0.01f)
		{
			static const TCHAR* CityCars[] = { TEXT("veh/white-taxi-sedan"), TEXT("veh/silver-sedan-car"), TEXT("veh/yellow-electric-hatchback"), TEXT("veh/blue-sedan-car"),
				TEXT("veh/gray-crossover-suv"), TEXT("veh/red-sedan-car"), TEXT("veh/white-crossover-suv"), TEXT("veh/compact-cargo-van"), TEXT("veh/minivan"),
				TEXT("veh/teal-compact-hatchback"), TEXT("veh/blue-hatchback-car"), TEXT("veh/white-delivery-van") };
			for (int32 Side = -1; Side <= 1; Side += 2)
			{
				for (float S = LS0 + 34.f; S < LS1 - 24.f; S += Rnd.FRandRange(17.f, 34.f))
				{
					const float VehD = ParamsAt(C, Rd, Side, S).Veh;
					if (Rnd.FRand() > VehD) { continue; }
					if (NearCrossing(C, S, 14.f)) { continue; }
					if (InBranchMouth(C, S, Side, 30.f)) { continue; }
					if (Side > 0 && S > 12.f && S < 86.f) { continue; }
					bool bNearStop = false;
					for (const FShanhaiStopDef& St : C.Stops) { if (St.Lat > 0.f && FMath::Abs(St.S - S) < 13.f) { bNearStop = true; break; } }
					if (bNearStop) { continue; }
					const TCHAR* Key = CityCars[Rnd.RandRange(0, UE_ARRAY_COUNT(CityCars) - 1)];
					const float LatP = Side * (Half - 1.15f);
					AddVehicle(Key, S, LatP, 0.f, Side > 0 ? 0.f : PI);
				}
			}
			// the city bus at a stop (only inside this zone)
			const float BusS = (C.SignSet == 0) ? 1140.f : ((C.SignSet == 1) ? 600.f : 1096.f);
			if (BusS >= LS0 && BusS < LS1) { AddVehicle(C.SignSet == 1 ? TEXT("veh/red-city-bus") : TEXT("veh/blue-city-bus"), BusS, Half - 1.15f, 0.f, 0.f); }
		}

		// street props: benches, utility boxes, planter boxes on the pavements
		for (float S = LS0 + 58.f; S < LS1 - 30.f; S += Rnd.FRandRange(38.f, 62.f))
		{
			if (NearCrossing(C, S, 12.f)) { continue; }
			if (InBranchMouth(C, S, 1, 26.f) || InBranchMouth(C, S, -1, 26.f)) { continue; }
			const int32 Side = Rnd.FRand() < 0.5f ? 1 : -1;
			const float LatP = Side * (Half + Rd.Sidewalk - 1.0f);
			const int32 Kind = Rnd.RandRange(0, 3);
			if (Kind == 0) { AddProp(TEXT("painted_wooden_bench"), S, LatP, WalkZ, Side > 0 ? -HALF_PI : HALF_PI); }
			else if (Kind == 1) { AddProp(TEXT("utility_box_02"), S, LatP, WalkZ, 0.f, true, 1.f); }
			else if (Kind == 2) { AddProp(TEXT("planter_box_01"), S, LatP, WalkZ, 0.f, true, 1.f); }
			else { AddProp(TEXT("metal_trash_can"), S, LatP, WalkZ, 0.f, true, 0.9f); }
		}

	}

	// All additions are batched by mesh; this pass never advances the authored lots/people RNG.
	// The originals count towards the recipe budget, the three additional building classes are
	// reported separately so the totals and provenance remain auditable.
	void BuildCityDepth(const FShanhaiCityRecipe& C, const FShanhaiRoadSpline& Rd)
	{
		const float Edge = Rd.HalfWidth + Rd.Sidewalk;
		const TArray<FShanhaiRiverBand> Rivers = RiversOf(C);
		int32 Markets = 0, Kiosks = 0, Courtyards = 0, Skyline = 0, Plantings = 0;
		const FString MarketKey(TEXT("scan/S4_MarketHouse"));
		const bool bMarket = ShanhaiAssets::GetMeshPaths(MarketKey).Num() == 1;
		auto RiverAt = [&Rivers](int32 Side, float S, float Margin) -> const FShanhaiRiverBand*
		{
			if (Side < 0)
			{
				for (const FShanhaiRiverBand& R : Rivers) { if (S >= R.S0 - Margin && S <= R.S1 + Margin) { return &R; } }
			}
			return nullptr;
		};
		auto Protected = [this, &C](int32 Side, float S, float Margin)
		{
			if (S < LS0 + Margin || S > LS1 - Margin || (Side > 0 && S < 94.f + Margin)) { return true; }
			for (const FShanhaiLandmarkDef& L : C.Landmarks)
			{
				if (L.S < 0.f || Side * L.Lat <= 0.f) { continue; }
				if (FMath::Abs(S - L.S) < FMath::Max(L.Gap, FMath::Abs(L.Lat) * 1.8f) + Margin) { return true; }
			}
			for (const FShanhaiStopDef& St : C.Stops)
			{
				if (Side * St.Lat > 0.f && FMath::Abs(St.S - S) < 14.f + Margin) { return true; }
			}
			return NearCrossing(C, S, 12.f + Margin);
		};
		// Centred mint pivots and ground-origin scanned pivots both land on the actual rendered
		// surface. Front is the absolute lateral distance to the road-facing (+Y) edge, in metres.
		auto Place = [this](const FString& Key, int32 Side, float S, float Front, float Ground, float Scale, bool bFar)
		{
			UStaticMesh* Mesh = ShanhaiAssets::FindMesh(Key, TEXT(""));
			if (!Mesh) { return false; }
			const FBox Bounds = Mesh->GetBoundingBox();
			const FVector Ext = Bounds.GetExtent() * (Scale * 0.01f);
			if (Ext.X <= 0.01 || Ext.Y <= 0.01 || Ext.Z <= 0.01 || (!bFar && Ext.Y > 9.0)) { return false; }
			const float Radius = (float)Ext.Size2D();
			const float Lat = Side * (Front + (float)Ext.Y);
			const FVector2D Center = At2(S, Lat);
			if (GenCity && BranchBlocked(*GenCity, Center, Radius + 5.f)) { return false; }
			if (!LotFree(Center, Radius)) { return false; }
			if (bFar)
			{
				// Far-bank clusters must not land on a parallel carriageway after a switchback.
				float NearestS, NearestLat;
				Route->Nearest(Center, NearestS, NearestLat);
				if (FMath::Abs(NearestLat) < Radius + 30.f) { return false; }
			}
			const FQuat Q(FVector::UpVector, Fr(S).Yaw + (Side > 0 ? -HALF_PI : HALF_PI));
			FVector Base = Bounds.GetCenter(); Base.Z = Bounds.Min.Z;
			AddInst(Key, FTransform(Q, At(S, Lat, Ground) - Q.RotateVector(Base * Scale), FVector(Scale)));
			Occupied.Add({Center, Radius});
			return true;
		};

		for (int32 Side : {-1, 1})
		{
			FRandomStream Detail((int32)C.Seed ^ FMath::RoundToInt(LS0 * 17.f) ^ (Side > 0 ? 773 : 233));
			// Spread independent groups over the full street; avoid consuming the entire skyline
			// budget on the first few left-side lots. Alternate clusters with open views to the river.
			for (float S = LS0 + Detail.FRandRange(64.f, 140.f); S < LS1 - 55.f; S += Detail.FRandRange(245.f, 325.f))
			{
				const FBandParams BP = ParamsAt(C, Rd, Side, S);
				if (BP.Skyline < 0.1f || Protected(Side, S, 35.f)) { continue; }
				const bool bLow = BP.Theme == TEXT("tang") || BP.Theme == TEXT("old");
				const FShanhaiRiverBand* R = RiverAt(Side, S, 45.f);
				if (R && (S < R->S0 + 40.f || S > R->S1 - 40.f)) { continue; }
				const float Front = R ? -R->Lat + R->Width + 14.f : Detail.FRandRange(54.f, 78.f);
				const int32 Index = bLow ? 1 : Detail.RandRange(0, 2);
				const auto& Sp = ShanhaiBuildings::TowerCatalog()[Index];
				const FString Key = FString(TEXT("bld/")) + Sp.Slug;
				const float H = bLow ? 32.f : Detail.FRandRange(52.f, 102.f);
				const float Sc = FMath::Min3(H / Sp.RawH, 31.f / Sp.RawW, 29.f / Sp.RawD);
				if (Place(Key, Side, S, Front, -0.06f, Sc, true))
				{
					++Skyline;
					if (!bLow && Detail.FRand() < 0.62f && Place(Key, Side, S + 36.f, Front + 9.f, -0.06f, Sc * 0.82f, true)) { ++Skyline; }
				}
			}
			// One market candidate per neighbourhood, at most two scanned units per side/zone.
			if (bMarket)
			{
				float Next = LS0 + 110.f;
				for (int32 n = 0; n < 2; ++n)
				{
					for (; Next < LS1 - 30.f; Next += 49.f)
					{
						if (Protected(Side, Next, 10.f) || RiverAt(Side, Next, 10.f)) { continue; }
						if (Place(MarketKey, Side, Next, Edge + 1.1f, 0.025f, 1.f, false)) { ++Markets; Next += Len * 0.5f; break; }
					}
				}
			}
			for (float S = LS0 + 115.f; S < LS1 - 25.f; S += Detail.FRandRange(195.f, 305.f))
			{
				if (Protected(Side, S, 6.f)) { continue; }
				if (Place(TEXT("bld/street-food-kiosk"), Side, S, Edge + 1.55f, 0.025f, 1.26f, false)) { ++Kiosks; ++NumProps; }
			}
			// Recessed second row, leaving the original street fronts and all their signage intact.
			for (float S = LS0 + 51.f; S < LS1 - 32.f; S += Detail.FRandRange(92.f, 146.f))
			{
				if (Protected(Side, S, 14.f) || RiverAt(Side, S, 20.f)) { continue; }
				const FBandParams BP = ParamsAt(C, Rd, Side, S);
				const bool bOld = BP.Theme == TEXT("tang") || BP.Theme == TEXT("old");
				const auto& Sp = ShanhaiBuildings::StreetCatalog()[bOld ? (Detail.FRand() < 0.5f ? 9 : 13) : (Detail.FRand() < 0.5f ? 2 : 5)];
				const float Sc = FMath::Min3(Sp.MaxH / Sp.RawH, 21.f / Sp.RawW, 17.f / Sp.RawD);
				const float Front = Detail.FRandRange(26.f, 33.f);
				if (Place(FString(TEXT("bld/")) + Sp.Slug, Side, S, Front, -0.06f, Sc, false)) { ++Courtyards; }
			}
			// Mixed-height verge planting sets off the pavement from the bare rear apron. Shrubs
			// and flowers stay below the windows; tall species only go behind an empty forecourt.
			for (float S = LS0 + 26.f; S < LS1 - 24.f; S += Detail.FRandRange(21.f, 41.f))
			{
				if (Protected(Side, S, 5.f)) { continue; }
				const float Lat = Side * (Edge + Detail.FRandRange(2.2f, 4.2f));
				if (!LotFree(At2(S, Lat), 4.7f)) { continue; }
				if (GenCity && BranchBlocked(*GenCity, At2(S, Lat), 6.f)) { continue; }
				const int32 N = Detail.RandRange(3, 5);
				const float Start = S - 0.9f * (N - 1);
				Up(GrassB, Start - 1.0f, 2.f * S - Start + 1.0f, Lat - 1.f, Lat + 1.f, 0.04f, CW, 2.f);
				for (int32 j = 0; j < N; ++j)
				{
					const float FoliageS = Start + j * 1.8f, Sc = Detail.FRandRange(0.73f, 1.18f);
					const FQuat Q(FVector::UpVector, Detail.FRand() * 2.f * PI);
					AddInst(j == 1 ? TEXT("veg/flowers") : TEXT("veg/shrub"), FTransform(Q, At(FoliageS, Lat, 0.035f), FVector(Sc)));
					++Plantings;
				}
				const float Back = Side * (Edge + 8.5f);
				if (LotFree(At2(S, Back), 3.5f) && !(GenCity && BranchBlocked(*GenCity, At2(S, Back), 5.f)))
				{
					AddInst(RiverAt(Side, S, 0.f) ? TEXT("veg/willow") : TEXT("veg/camphor"),
						FTransform(FQuat(FVector::UpVector, Detail.FRand() * 2.f * PI), At(S, Back, 0.025f), FVector(1.32f)));
					++Plantings;
				}
			}
		}
		UE_LOG(LogTemp, Display, TEXT("[World][Depth] zone=%s authoredStreet=%d authoredTowers=%d extraCC0Courts=%d extraCC0Skyline=%d extraScanS4=%d s4Registered=%d kiosks=%d planting=%d totalBuildingsInclTowers=%d"),
			*Zone->Key, NumBuildings, NumTowers, Courtyards, Skyline, Markets, bMarket ? 1 : 0, Kiosks, Plantings, NumBuildings + NumTowers + Courtyards + Skyline + Markets);
	}

	// ------------------------------------------------------------------------------------------------ M5 branch / loop roads
	// Artery-side markings + the signal head on the far kerb of a branch junction (called with the artery context active).
	void BuildBranchArteryMarking(const FShanhaiCityRecipe& C, const FShanhaiBranchRoad& B, bool bStart)
	{
		const float Half = C.Roads[0].HalfWidth;
		const float SJ = bStart ? B.StartS : B.EndS;
		if (bStart)
		{
			// zebra across the artery + stop lines both ways (signalised T junction: the loop road forks off here)
			for (int32 k = 0; k < 5; ++k) { const float Z0 = SJ - 5.2f + k * 1.05f; Up(LineB, Z0, Z0 + 0.48f, -Half + 0.5f, Half - 0.5f, 0.031f, CW, 2.f); }
			Up(LineB, SJ - 7.2f, SJ - 6.75f, 0.35f, Half - 0.25f, 0.031f, CW, 2.f);
			Up(LineB, SJ + 6.75f, SJ + 7.2f, -Half + 0.25f, -0.35f, 0.031f, CW, 2.f);
			// mast + head on the far kerb (opposite the branch mouth), facing the approaching (+S) traffic
			const int32 Side = -B.Side;
			const float LatP = Side * (Half + 1.1f);
			Box(Paint, SJ, LatP, 2.72f, 0.09f, 0.09f, 2.72f, C_Pole, 1.f);
			Box(Paint, SJ, Side * (Half + 0.62f), 5.05f, 0.07f, 0.58f, 0.07f, C_Pole, 1.f);
			Box(Paint, SJ, Side * (Half + 0.35f), 4.62f, 0.14f, 0.27f, 0.56f, C_DarkTrim, 1.f);
			for (int32 k = 0; k < 3; ++k)
			{
				const float Z = 4.86f - k * 0.42f;
				GlowFront(SJ - 0.18f, Side * (Half + 0.35f) - 0.20f, Side * (Half + 0.35f) + 0.20f, Z - 0.12f, Z + 0.12f,
					k == 0 ? G_Red : (k == 1 ? G_Amber * 0.3f : G_Green * 0.22f), true);
			}
			AddLight(SJ, Side * (Half + 0.4f), 4.4f, FLinearColor(0.55f, 1.0f, 0.62f), 55.f, 760.f);
			++NumBranchSignals;
		}
		else
		{
			// merge mouth (end junction): yield chevrons on the branch side of the artery just before the merge
			for (int32 k = 0; k < 5; ++k)
			{
				const float S0 = SJ - 26.f + k * 3.2f;
				Up(LineB, S0, S0 + 1.6f, B.Side * (Half - 2.6f), B.Side * (Half - 1.9f), 0.031f, CW, 2.f);
				Up(LineB, S0, S0 + 1.6f, B.Side * (Half - 1.9f), B.Side * (Half - 1.2f), 0.031f, CW, 2.f);
			}
		}
	}

	// One branch loop road (asphalt, markings, pavements, junction/internal signals, lights, trees, sparse real GLB
	// street-front lots, stop bays + beacons, a few parked vehicles / pedestrians). All geometry goes through At()/Box()/
	// Up() in branch context, so it follows the branch elevation profile; counts are kept in the separate *Branch* fields.
	void BuildBranch(const FShanhaiCityRecipe& C, const FShanhaiBranchRoad& B)
	{
		GenBranch = &B;
		GenBranchRoute = MakeShared<FShanhaiRoute>();
		GenBranchRoute->Build(B.Control, 2.f);
		BranchJunctionZ = ShanhaiWorld::CityElevation(C, B.StartS);
		const float L = GenBranchRoute->Length;
		if (L < 200.f) { GenBranch = nullptr; GenBranchRoute.Reset(); return; }
		const float Half = B.HalfWidth, WalkW = B.Sidewalk;
		const float RoadZ = 0.014f;               // 14 mm above the artery asphalt at the fork overlap (no z-fighting)
		const float InnerA = 44.f, InnerB = L - 44.f;
		const float CS = B.InternalCrossing;
		auto NearStop = [&B](float S, float Margin) { for (const FShanhaiStopDef& St : B.Stops) { if (FMath::Abs(St.S - S) < Margin) { return true; } } return false; };
		auto NearCross = [CS](float S, float Margin) { return CS > 1.f && FMath::Abs(CS - S) < Margin; };

		// ---- asphalt (2 lanes) ----
		for (float S = 0.f; S < L; S += 6.f)
		{
			const float E = FMath::Min(S + 6.f, L);
			for (int32 c = 0; c < 2; ++c) { Up(RoadB, S, E, -Half + Half * c, -Half + Half * (c + 1), RoadZ, CW, 6.f); }
		}
		// ---- ground fill around the loop: grass flank + concrete forecourt band behind both pavements. The branch
		// elevation follows the artery's terrain at the nearest S, so these strips blend into the artery-side grass. ----
		for (float S = 0.f; S < L; S += 14.f)
		{
			const float E = FMath::Min(S + 14.f, L);
			Up(GrassB, S, E, Half + WalkW - 0.1f, 60.f, -0.12f, CW, 9.f);
			Up(GrassB, S, E, -60.f, -(Half + WalkW - 0.1f), -0.12f, CW, 9.f);
		}
		for (float S = 0.f; S < L; S += 10.f)
		{
			const float E = FMath::Min(S + 10.f, L);
			Up(Conc, S, E, Half + WalkW - 0.1f, Half + WalkW + 11.f, 0.03f, CW, 6.f);
			Up(Conc, S, E, -(Half + WalkW + 11.f), -(Half + WalkW - 0.1f), 0.03f, CW, 6.f);
		}
		// ---- lane paint: double yellow centre + white edge lines (vertex-colour material, same as the artery's
		// SolidLat centre line; LineB/M_RoadLine is white-only and is reserved for zebra / stop lines / dashes) ----
		for (float S = 1.f; S < L - 2.f; S += 8.f)
		{
			const float E = FMath::Min(S + 8.f, L - 2.f);
			Up(Paint, S, E, -0.32f, -0.14f, RoadZ + 0.014f, C_YellowLine, 2.f);
			Up(Paint, S, E, 0.14f, 0.32f, RoadZ + 0.014f, C_YellowLine, 2.f);
			Up(Paint, S, E, Half - 0.36f, Half - 0.22f, RoadZ + 0.014f, CW, 2.f);
			Up(Paint, S, E, -(Half - 0.22f), -(Half - 0.36f), RoadZ + 0.014f, CW, 2.f);
		}
		// ---- pavements + kerbs between the two mouths ----
		for (float S = InnerA; S < InnerB; S += 7.5f)
		{
			const float E = FMath::Min(S + 7.5f, InnerB), M = 0.5f * (S + E), HL = 0.5f * (E - S) + 0.035f;
			Box(Conc, M, Half + WalkW * 0.5f, 0.085f, HL, WalkW * 0.5f, 0.085f, CW, 1.8f);
			Box(Conc, M, -(Half + WalkW * 0.5f), 0.085f, HL, WalkW * 0.5f, 0.085f, CW, 1.8f);
			Box(Conc, M, Half + 0.23f, 0.105f, HL, 0.23f, 0.105f, C_Kerb, 1.2f);
			Box(Conc, M, -(Half + 0.23f), 0.105f, HL, 0.23f, 0.105f, C_Kerb, 1.2f);
		}
		// ---- entry stop line + branch-side signal on the right kerb (green toward the loop, red toward the artery) ----
		{
			const float SStop = 40.f;
			Up(LineB, SStop, SStop + 0.45f, 0.35f, Half - 0.25f, RoadZ + 0.022f, CW, 2.f);
			const float LatP = Half + 0.78f;
			Box(Paint, SStop - 5.f, LatP, 2.72f, 0.09f, 0.09f, 2.72f, C_Pole, 1.f);
			Box(Paint, SStop - 5.f, Half + 0.2f, 5.05f, 0.07f, 0.58f, 0.07f, C_Pole, 1.f);
			Box(Paint, SStop - 5.f, Half + 0.22f, 4.62f, 0.14f, 0.27f, 0.56f, C_DarkTrim, 1.f);
			for (int32 k = 0; k < 3; ++k)
			{
				const float Z = 4.86f - k * 0.42f;
				GlowFront(SStop - 5.18f, Half + 0.22f - 0.20f, Half + 0.22f + 0.20f, Z - 0.12f, Z + 0.12f,
					k == 0 ? G_Red * 0.22f : (k == 1 ? G_Amber * 0.3f : G_Green), true);
			}
			AddLight(SStop - 5.f, Half + 0.2f, 4.5f, FLinearColor(0.5f, 1.0f, 0.6f), 50.f, 700.f);
		}
		// ---- internal signalised crossing ----
		if (CS > 60.f && CS < L - 60.f)
		{
			for (int32 k = 0; k < 5; ++k) { const float Z0 = CS - 5.2f + k * 1.05f; Up(LineB, Z0, Z0 + 0.48f, -Half + 0.45f, Half - 0.45f, RoadZ + 0.022f, CW, 2.f); }
			Up(LineB, CS - 7.2f, CS - 6.75f, 0.35f, Half - 0.25f, RoadZ + 0.022f, CW, 2.f);
			Up(LineB, CS + 6.75f, CS + 7.2f, -Half + 0.25f, -0.35f, RoadZ + 0.022f, CW, 2.f);
			for (int32 Side = -1; Side <= 1; Side += 2)
			{
				const float LatP = Side * (Half + 0.9f);
				Box(Paint, CS, LatP, 2.72f, 0.09f, 0.09f, 2.72f, C_Pole, 1.f);
				Box(Paint, CS, Side * (Half + 0.16f), 5.05f, 0.07f, 0.58f, 0.07f, C_Pole, 1.f);
				Box(Paint, CS, Side * (Half + 0.15f), 4.62f, 0.14f, 0.27f, 0.56f, C_DarkTrim, 1.f);
				for (int32 k = 0; k < 3; ++k)
				{
					const float Z = 4.86f - k * 0.42f;
					GlowFront(CS - 0.18f, Side * (Half + 0.15f) - 0.20f, Side * (Half + 0.15f) + 0.20f, Z - 0.12f, Z + 0.12f,
						k == 0 ? G_Red : (k == 1 ? G_Amber * 0.3f : G_Green * 0.22f), true);
				}
				AddLight(CS, Side * (Half + 0.2f), 4.4f, FLinearColor(0.55f, 1.0f, 0.62f), 50.f, 700.f);
			}
			++NumBranchSignals;
		}
		// ---- street lamps (sparse) + trees (HISM) ----
		const TCHAR* TreeKeys[5] = { TEXT("veg/camphor"), TEXT("veg/ginkgo"), TEXT("veg/camphor"), TEXT("veg/maple"), TEXT("veg/willow") };
		for (int32 Side = -1; Side <= 1; Side += 2)
		{
			int32 LampIdx = 0;
			for (float S = 58.f; S < L - 54.f; S += 48.f)
			{
				if (NearStop(S, 16.f) || NearCross(S, 15.f)) { continue; }
				Box(Paint, S, Side * (Half + 0.62f), 4.4f, 0.10f, 0.10f, 4.4f, C_Pole, 1.f);
				Box(Paint, S, Side * (Half - 0.43f), 8.74f, 0.07f, 1.05f, 0.07f, C_Pole, 1.f);
				Box(Paint, S, Side * (Half - 1.48f), 8.74f, 0.30f, 0.20f, 0.08f, C_Pole, 1.f);
				Box(Glow, S, Side * (Half - 1.48f), 8.64f, 0.26f, 0.16f, 0.035f, G_LampWarm);
				if ((LampIdx & 1) == 0 && Lights.Num() < 48) { AddLight(S, Side * (Half - 1.48f), 7.9f, FLinearColor(1.0f, 0.72f, 0.44f), 110.f, 1250.f); }
				++LampIdx;
			}
			int32 TreeIdx = 0;
			for (float S = 64.f; S < L - 60.f; S += 17.f)
			{
				if (NearStop(S, 22.f) || NearCross(S, 18.f)) { continue; }
				const FString Key = TreeKeys[(TreeIdx / 5 + (Side > 0 ? 0 : 2)) % 5];
				// tree-lawn behind the pavement (keeps the chase/cockpit cameras out of the canopy: trunk ~10 m off the
				// centreline, like the artery's 9.95 m row)
				const float LatT = Side * (Half + 3.55f + 0.3f * Rnd.FRand());
				const float Sc = 0.78f + 0.26f * Rnd.FRand();
				AddInst(Key, FTransform(FQuat(FVector(0, 0, 1), Rnd.FRand() * 2.f * PI), At(S + Rnd.FRandRange(-2.f, 2.f), LatT, 0.02f), FVector(Sc)));
				++NumBranchTrees;
				++TreeIdx;
			}
		}
		// ---- sparse real GLB street-front lots (separate branch budget; clear of stops/crossings/loop ends) ----
		{
			static const int32 BranchSeq[] = { 0, 1, 2, 5, 6, 7, 9, 11, 14, 2, 0, 6 };
			const float Fl = Half + WalkW + 2.6f;
			const float Prob = FMath::Clamp(B.BuildDensity * 5.f, 0.f, 0.9f);
			for (int32 Side = -1; Side <= 1; Side += 2)
			{
				float S = 82.f + Rnd.FRandRange(0.f, 24.f);
				int32 Seq = Side > 0 ? 0 : 5;
				while (S < L - 86.f)
				{
					if (NearStop(S, 22.f) || NearCross(S, 20.f)) { S += 16.f; continue; }
					if (Rnd.FRand() > Prob) { S += 26.f + Rnd.FRandRange(0.f, 42.f); continue; }
					const float TH = Rnd.FRandRange(9.f, 19.f);
					const int32 Idx = BranchSeq[Seq++ % UE_ARRAY_COUNT(BranchSeq)];
					const ShanhaiBuildings::FSpec& Sp0 = ShanhaiBuildings::StreetCatalog()[Idx];
					const float EstSc = FMath::Min3(TH / Sp0.RawH, 21.f / Sp0.RawW, 14.5f / Sp0.RawD);
					const float EstW = Sp0.RawW * EstSc;
					if (S + EstW > L - 80.f) { break; }
					const FPlaced P = PlaceMint(S + 0.5f * EstW, Side, TH, Idx, Fl, true);
					if (P.W > 0.f)
					{
						const float S0 = S + 0.5f * (EstW - P.W), S1 = S0 + P.W;
						DressMint(Side, S0, S1, P.H, Fl, C.SignSet, false, false);
						S = S1 + 9.f + Rnd.FRandRange(0.f, 14.f);
					}
					else { S += 24.f; }
				}
			}
		}
		// ---- branch stop bays (glow, hatch, beacons, bench) ----
		for (const FShanhaiStopDef& St : B.Stops)
		{
			const float S = St.S;
			if (S < 60.f || S > L - 60.f) { continue; }
			const float L0 = Half - 2.0f, L1 = Half - 0.25f;
			const FLinearColor Col = (St.Type == TEXT("depot")) ? G_Teal : (St.Type == TEXT("pickup") ? G_Amber : (St.Type == TEXT("delivery") ? G_Pink : G_Green));
			Up(Glow, S - 8.5f, S + 8.5f, L0 - 0.09f, L0 + 0.09f, RoadZ + 0.022f, Col, 2.f);
			Up(Glow, S - 8.5f, S - 8.3f, L0, L1, RoadZ + 0.022f, Col, 2.f);
			Up(Glow, S + 8.3f, S + 8.5f, L0, L1, RoadZ + 0.022f, Col, 2.f);
			Up(Glow, S - 8.5f, S + 8.5f, L1 - 0.09f, L1 + 0.09f, RoadZ + 0.022f, Col, 2.f);
			for (float SD = S - 7.f; SD < S + 7.5f; SD += 2.2f) { Up(Paint, SD, SD + 1.1f, L0 + 0.22f, L1 - 0.22f, RoadZ + 0.020f, C_YellowLine, 2.f); }
			for (int32 Side = -1; Side <= 1; Side += 2)
			{
				Box(Paint, S + Side * 9.2f, Half + 0.62f, 0.55f, 0.09f, 0.09f, 0.42f, C_Pole, 1.f);
				Box(Glow, S + Side * 9.2f, Half + 0.62f, 1.05f, 0.15f, 0.15f, 0.15f, Col, 2.f);
			}
			Box(Paint, S - 8.6f, Half + 1.7f, 1.55f, 0.05f, 0.05f, 1.45f, C_Pole, 1.f);
			Box(Paint, S - 8.6f, Half + 1.7f, 3.15f, 0.09f, 0.52f, 0.36f, FLinearColor(0.06f, 0.08f, 0.10f), 1.f);
			Box(Glow, S - 8.6f, Half + 1.7f, 3.15f, 0.03f, 0.42f, 0.24f, Col * 0.85f, 2.f);
			AddProp(TEXT("painted_wooden_bench"), S + 11.5f, Half + 1.35f, 0.17f, -HALF_PI);
			if (Lights.Num() < 50) { AddLight(S, Half + 1.4f, 4.2f, FLinearColor(1.0f, 0.74f, 0.46f), 105.f, 1000.f); }
			++NumBranchStops;
		}
		// ---- street life: a few pedestrians, parked cars, a couple of props ----
		{
			static const TCHAR* BPeople[] = { TEXT("walking-pedestrian-man"), TEXT("walking-pedestrian-woman"), TEXT("delivery-driver-character"), TEXT("shopkeeper-in-apron"), TEXT("student-with-backpack"), TEXT("elderly-asian-man") };
			for (int32 k = 0; k < 6; ++k)
			{
				const int32 Side = (k % 2 == 0) ? 1 : -1;
				float S = 80.f + (L - 160.f) * ((float)k / 6.f) + Rnd.FRandRange(-20.f, 20.f);
				if (S < 70.f || S > L - 70.f || NearStop(S, 8.f) || NearCross(S, 8.f)) { S = FMath::Clamp(S + 26.f, 70.f, L - 70.f); }
				AddPerson(BPeople[k % UE_ARRAY_COUNT(BPeople)], S, Side * (Half + 1.75f), 0.17f, Rnd.FRandRange(1.62f, 1.80f), Rnd.FRand() < 0.5f ? 0.f : PI);
			}
			static const TCHAR* BCars[] = { TEXT("veh/white-taxi-sedan"), TEXT("veh/silver-sedan-car"), TEXT("veh/compact-cargo-van"), TEXT("veh/white-delivery-van"), TEXT("veh/gray-crossover-suv") };
			for (int32 k = 0; k < 4; ++k)
			{
				const int32 Side = (k % 2 == 0) ? -1 : 1;
				float S = 130.f + (L - 260.f) * ((float)k / 4.f) + Rnd.FRandRange(-25.f, 25.f);
				if (S < 110.f || S > L - 110.f || NearStop(S, 14.f) || NearCross(S, 12.f)) { continue; }
				AddVehicle(BCars[k % UE_ARRAY_COUNT(BCars)], S, Side * (Half - 1.15f), RoadZ, Side > 0 ? 0.f : PI);
			}
			for (int32 k = 0; k < 4; ++k)
			{
				float S = 100.f + (L - 200.f) * ((float)k / 4.f) + Rnd.FRandRange(-22.f, 22.f);
				if (S < 91.f || S > L - 91.f || NearStop(S, 13.f) || NearCross(S, 12.f)) { continue; }
				AddProp(k % 2 == 0 ? TEXT("painted_wooden_bench") : TEXT("metal_trash_can"), S, (k % 2 == 0 ? 1.f : -1.f) * (Half + 1.15f), 0.17f, k % 2 == 0 ? -HALF_PI : HALF_PI);
			}
		}
		UE_LOG(LogTemp, Display, TEXT("[World][Branch] %s (%s) len=%.1fm junctionS=%.0f..%.0f elevBase=%.1f bump=%.1f stops=%d buildings=%d signals=%d"),
			*B.Id, *B.Name, L, B.StartS, B.EndS, BranchJunctionZ, B.ElevBumpM, NumBranchStops, NumBranchBuildings, NumBranchSignals);
		GenBranch = nullptr;
		GenBranchRoute.Reset();
	}

	// Build every branch owned by this zone (both junctions must lie inside the zone's artery range).
	void BuildCityBranches(const FShanhaiCityRecipe& C)
	{
		for (const FShanhaiBranchRoad& B : C.Branches)
		{
			if (B.StartS < LS0 - 0.5f || B.EndS > LS1 + 0.5f) { continue; }
			BuildBranchArteryMarking(C, B, true);
			BuildBranchArteryMarking(C, B, false);
			BuildBranch(C, B);
		}
	}

	// ------------------------------------------------------------------------------------------------ city zone entry (district range [LS0..LS1])
	void BuildCity(const FShanhaiCityRecipe& C)
	{
		const FShanhaiRoadSpline& Rd = C.Roads[0];
		Root = GM->MakeGroup(FString::Printf(TEXT("ZoneRoot_%s"), *Zone->Key.Replace(TEXT(":"), TEXT("_"))), GM->StageRoot);
		Zone->Comps.Add(Root);
		Rnd.Initialize((int32)C.Seed + FMath::RoundToInt(LS0 * 7.f) + FMath::RoundToInt(LS1 * 13.f));
		GenCity = &C; GenCorr = nullptr; GenBranch = nullptr; GenBranchRoute.Reset();

		BuildCityRoadAndGround(C, Rd);
		BuildCityLots(C, Rd);
		if (LS0 <= 10.f && LS1 >= 90.f) { BuildCityHub(C, Rd); }
		BuildCityStopsAndLife(C, Rd);
		BuildCityDepth(C, Rd);

		// landmarks: exactly one zone owns each placement (by centre); street-front gaps apply on both sides of a boundary
		for (const FShanhaiLandmarkDef& L : C.Landmarks)
		{
			if (L.S < 0.f) { continue; }
			if (L.S < LS0 || L.S > LS1) { continue; }
			if (L.S == LS1 && LS1 < FullLen - 0.5f) { continue; }
			PlaceLandmark(L.S, L.Lat, L.Z, L.Scale, L.Yaw, L.CityFolder, L.Slug, L.DiscoverRadius, false);
		}

		// M5 branch / loop roads owned by this zone (built after the artery so main-road RNG/lot placement is unchanged).
		BuildCityBranches(C);

		FlushAndSpawn();
		float ZoneBranchKm = 0.f;
		for (const FShanhaiBranchRoad& B : C.Branches) { if (B.StartS >= LS0 - 0.5f && B.EndS <= LS1 + 0.5f) { ZoneBranchKm += ShanhaiWorld::BranchLength(B) / 1000.f; } }
		UE_LOG(LogTemp, Display, TEXT("[World][Build] city=%s local=%.0f..%.0f (%.0f m) elev=%.1f..%.1f m buildings=%d (scanned=%d) towers=%d(shadow=%d) landmarks=%d missing=%d people=%d props=%d vehicles=%d signs=%d stops=%d lights=%d inst=%d | branch: roads=%d km=%.2f buildings=%d stops=%d signals=%d trees=%d people=%d vehicles=%d"),
			*C.Id, LS0, LS1, Len, ShanhaiWorld::CityElevation(C, LS0), ShanhaiWorld::CityElevation(C, LS1), NumBuildings, NumScanned, NumTowers, NumTowersShadow, NumLandmarks, NumLandmarksMissing, NumPeople, NumProps, NumVeh, NumSigns, NumStops, Lights.Num(), Inst.Num(),
			C.Branches.Num(), ZoneBranchKm, NumBranchBuildings, NumBranchStops, NumBranchSignals, NumBranchTrees, NumBranchPeople, NumBranchVeh);
		GenCity = nullptr;
	}

	// ------------------------------------------------------------------------------------------------ corridor: highway ribbon + terrain
	void BuildCorridorRoad(const FShanhaiCorridorRecipe& C, const FShanhaiRoadSpline& Rd)
	{
		const float Half = Rd.HalfWidth;
		const float SBeg = LS0 - 4.f;
		const float SEnd = LS1 + 2.f;
		const float RoadZ = 0.f;
		// ---- flanks: grass to ±280 m, plus low-poly rolling hills (terrain theme)
		for (float S = SBeg; S < SEnd; S += 16.f)
		{
			const float E = FMath::Min(S + 16.f, SEnd);
			Up(GrassB, S, E, Half + 1.6f, 300.f, -0.10f, CW, 12.f);
			Up(GrassB, S, E, -300.f, -(Half + 1.6f), -0.10f, CW, 12.f);
		}
		// hills: strips raised away from the road, alternating sides; heights per theme
		const bool bHills = C.TerrainTheme == TEXT("hills") || C.TerrainTheme == TEXT("mountain");
		const bool bBasin = C.TerrainTheme == TEXT("basin");
		auto HillAt = [&](int32 Side, float S, float LatAbs, float HMax, float Fade) -> float
		{
			const float T = FMath::Clamp((LatAbs - 46.f) / 190.f, 0.f, 1.f);
			const float Env = FMath::Clamp(S / Fade, 0.f, 1.f) * FMath::Clamp((FullLen - S) / Fade, 0.f, 1.f);
			const float Bump = 0.55f + 0.45f * FMath::Sin(S * 0.0042f + Side * 1.7f) * FMath::Sin(S * 0.0017f + 0.6f + Side);
			return HMax * Env * T * T * (3.f - 2.f * T) * Bump;
		};
		const float HillH = bHills ? 58.f : (bBasin ? 20.f : 36.f);
		const float HillFade = bHills ? 520.f : (bBasin ? 700.f : 460.f);
		const bool bHillSides[2] = { bHills ? true : true, bHills ? true : bBasin };
		for (int32 sIdx = 0; sIdx < 2; ++sIdx)
		{
			const int32 Side = sIdx == 0 ? -1 : 1;
			if (!bHillSides[sIdx]) { continue; }
			const float HMax = HillH * (Side > 0 ? 1.0f : (bHills ? 0.9f : 0.75f));
			const float Lats[5] = { 30.f, 56.f, 96.f, 150.f, 240.f };
			const int32 NSEG = FMath::Max(4, FMath::CeilToInt((LS1 - LS0) / 26.f));
			for (int32 i = 0; i < NSEG; ++i)
			{
				const float SA = LS0 + (LS1 - LS0) * (float)i / (float)NSEG, SB = LS0 + (LS1 - LS0) * (float)(i + 1) / (float)NSEG;
				for (int32 k = 0; k < 4; ++k)
				{
					const float L0 = Lats[k], L1 = Lats[k + 1];
					const float Z00 = HillAt(Side, SA, L0, HMax, HillFade) - 0.12f, Z01 = HillAt(Side, SB, L0, HMax, HillFade) - 0.12f;
					const float Z10 = HillAt(Side, SA, L1, HMax, HillFade) - 0.12f, Z11 = HillAt(Side, SB, L1, HMax, HillFade) - 0.12f;
					const FVector P00 = At(SA, Side * L0, Z00), P01 = At(SB, Side * L0, Z01), P10 = At(SA, Side * L1, Z10), P11 = At(SB, Side * L1, Z11);
					const FVector2D U00(L0 / 12.f, SA / 12.f), U01(L0 / 12.f, SB / 12.f), U10(L1 / 12.f, SA / 12.f), U11(L1 / 12.f, SB / 12.f);
					if (Side > 0) { GrassB.AddQuad(P00, P01, P11, P10, U00, U01, U11, U10, CW); }
					else { GrassB.AddQuad(P01, P00, P10, P11, U01, U00, U10, U11, CW); }
				}
			}
		}
		// ---- asphalt carriageway (two carriageways, 8.6 m each side)
		for (float S = SBeg; S < SEnd; S += 5.f)
		{
			const float E = FMath::Min(S + 5.f, SEnd);
			for (int32 c = 0; c < 4; ++c)
			{
				const float L0 = -Half + (2.f * Half) * c / 4.f, L1 = -Half + (2.f * Half) * (c + 1) / 4.f;
				Up(RoadB, S, E, L0, L1, RoadZ, CW, 6.f);
			}
			// hard shoulders
			Box(Conc, S + 2.5f, Half + 0.62f, -0.045f, 2.6f, 0.62f, 0.05f, FLinearColor(0.62f, 0.62f, 0.60f), 2.f);
			Box(Conc, S + 2.5f, -(Half + 0.62f), -0.045f, 2.6f, 0.62f, 0.05f, FLinearColor(0.62f, 0.62f, 0.60f), 2.f);
		}
		// ---- lane paint + median barrier + guardrails
		auto SolidLat = [&](float Lat, float HalfW, float S0, float S1, float Z, FShanhaiMeshBuf& B, const FLinearColor& Col)
		{
			for (float S = S0; S < S1; S += 8.f) { const float E = FMath::Min(S + 8.f, S1); Up(B, S, E, Lat - HalfW, Lat + HalfW, Z, Col, 2.f); }
		};
		auto DashS = [&](float Lat, float HalfW, float S0, float S1, float Dash, float Gap, float Z, FShanhaiMeshBuf& B, const FLinearColor& Col)
		{
			for (float S = S0; S < S1; S += Dash + Gap) { const float E = FMath::Min(S + Dash, S1); Up(B, S, E, Lat - HalfW, Lat + HalfW, Z, Col, 2.f); }
		};
		for (int32 Side = -1; Side <= 1; Side += 2)
		{
			DashS(Side * 4.3f, 0.075f, LS0 + 2.f, LS1 - 2.f, 6.0f, 9.0f, 0.024f, LineB, CW);
			SolidLat(Side * (Half - 0.42f), 0.075f, LS0 + 1.f, LS1 - 1.f, 0.024f, LineB, CW);
			SolidLat(Side * 0.95f, 0.065f, LS0 + 1.f, LS1 - 1.f, 0.024f, LineB, CW);
			// guardrail: continuous W-beam boxes + posts
			for (float S = LS0; S < LS1; S += 6.f)
			{
				const float E = FMath::Min(S + 6.f, LS1), M = 0.5f * (S + E), HL = 0.5f * (E - S) + 0.02f;
				Box(Paint, M, Side * (Half + 1.42f), 0.62f, HL, 0.055f, 0.135f, FLinearColor(0.62f, 0.64f, 0.67f), 1.5f);
				Box(Paint, M, Side * (Half + 1.42f), 0.42f, HL, 0.045f, 0.06f, FLinearColor(0.50f, 0.52f, 0.55f), 1.5f);
				Box(Paint, S, Side * (Half + 1.50f), 0.40f, 0.075f, 0.075f, 0.46f, C_Pole, 1.f);
			}
			// reflector posts every 24 m
			for (float S = LS0 + 12.f; S < LS1 - 6.f; S += 24.f)
			{
				Box(Glow, S, Side * (Half + 1.50f), 0.86f, 0.05f, 0.07f, 0.07f, Side > 0 ? G_Amber : G_White);
			}
		}
		// median: concrete New Jersey barrier + reflectors
		for (float S = LS0; S < LS1; S += 6.f)
		{
			const float E = FMath::Min(S + 6.f, LS1), M = 0.5f * (S + E), HL = 0.5f * (E - S) + 0.03f;
			Box(Conc, M, 0.f, 0.36f, HL, 0.32f, 0.42f, FLinearColor(0.92f, 0.92f, 0.90f), 2.f);
			Box(Conc, M, 0.f, 0.80f, HL, 0.16f, 0.10f, FLinearColor(0.86f, 0.86f, 0.84f), 2.f);
			Box(Glow, S + 3.f, 0.f, 0.66f, 0.30f, 0.035f, 0.05f, S > 0.f ? G_WarmC : G_White);
		}
	}

	// corridor furnishing: roadside trees, sparse lamps
	void BuildCorridorFurniture(const FShanhaiCorridorRecipe& C, const FShanhaiRoadSpline& Rd)
	{
		const float Half = Rd.HalfWidth;
		const bool bHills = C.TerrainTheme == TEXT("hills") || C.TerrainTheme == TEXT("mountain");
		static const TCHAR* Trees[] = { TEXT("veg/camphor"), TEXT("veg/pine"), TEXT("veg/fir"), TEXT("veg/ginkgo"), TEXT("veg/maple") };
		const int32 TreeKindA = bHills ? 1 : 0, TreeKindB = bHills ? 2 : 4;
		for (int32 Side = -1; Side <= 1; Side += 2)
		{
			for (float S = LS0 + 14.f; S < LS1 - 8.f; S += Rnd.FRandRange(9.f, 19.f))
			{
				const float Cluster = Rnd.FRand();
				const int32 N = Cluster < 0.45f ? 1 : (Cluster < 0.8f ? 2 : 3);
				for (int32 k = 0; k < N; ++k)
				{
					const float LatT = Side * (Half + 4.2f + 2.2f * k + Rnd.FRandRange(0.f, 5.f) + 7.f * Rnd.FRand() * Rnd.FRand());
					const TCHAR* Key = (Rnd.FRand() < 0.5f) ? Trees[TreeKindA] : Trees[TreeKindB];
					const float Sc = 0.95f + 0.75f * Rnd.FRand();
					Inst.FindOrAdd(Key).Add(FTransform(FQuat(FVector(0, 0, 1), Rnd.FRand() * 2.f * PI), At(S + Rnd.FRandRange(-4.f, 4.f), LatT, -0.08f), FVector(Sc)));
				}
			}
			// sparse highway lamps on the outside shoulder
			for (float S = LS0 + 30.f; S < LS1 - 20.f; S += 68.f)
			{
				Box(Paint, S, Side * (Half + 1.9f), 4.8f, 0.10f, 0.10f, 4.8f, C_Pole, 1.f);
				Box(Paint, S, Side * (Half + 0.9f), 9.52f, 0.07f, 1.05f, 0.07f, C_Pole, 1.f);
				Box(Glow, S, Side * (Half + 0.05f), 9.44f, 0.30f, 0.20f, 0.06f, G_LampWarm);
			}
		}
		// little clusters of rocks / shrubs near the guardrail
		for (float S = LS0 + 22.f; S < LS1 - 10.f; S += Rnd.FRandRange(28.f, 58.f))
		{
			const int32 Side = Rnd.FRand() < 0.5f ? 1 : -1;
			const float LatT = Side * (Half + 3.0f + 1.8f * Rnd.FRand());
			Inst.FindOrAdd(Rnd.FRand() < 0.55f ? FString(TEXT("veg/shrub")) : FString(TEXT("veg/rock"))).Add(FTransform(FQuat(FVector(0, 0, 1), Rnd.FRand() * 2.f * PI), At(S, LatT, -0.06f), FVector(0.8f + 0.7f * Rnd.FRand())));
		}
	}

	// ------------------------------------------------------------------------------------------------ corridor features
	void BuildGantry(float S, const TCHAR* Label)
	{
		const float Half = 8.6f;
		const FLinearColor Steel(0.70f, 0.72f, 0.74f);
		for (int32 Side = -1; Side <= 1; Side += 2)
		{
			Box(Paint, S, Side * (Half + 2.4f), 3.9f, 0.19f, 0.19f, 3.9f, Steel, 1.5f);
			Box(Conc, S, Side * (Half + 2.4f), 0.25f, 0.42f, 0.42f, 0.25f, CW, 1.5f);
		}
		Box(Paint, S, 0.f, 7.35f, 0.14f, Half + 2.9f, 0.14f, Steel, 1.5f);
		Box(Paint, S, 0.f, 8.05f, 0.14f, Half + 2.9f, 0.14f, Steel, 1.5f);
		for (float L = -Half - 2.2f; L <= Half + 2.4f; L += 2.2f) { Box(Paint, S, L, 7.7f, 0.07f, 0.07f, 0.36f, Steel, 1.f); }
		// green direction boards facing the approaching driver (-S) and a smaller one for the opposite carriageway
		for (int32 Carriage = 0; Carriage < 2; ++Carriage)
		{
			const float L0 = Carriage == 0 ? 0.8f : -(Half + 1.6f);
			const float L1 = Carriage == 0 ? (Half + 1.4f) : -1.1f;
			const float Z0 = 5.55f, Z1 = 7.15f;
			// boards are drawn on the +S face so the approaching driver (travelling +S) reads them
			Signs.AddQuad(At(S + 0.16f, L0, Z0), At(S + 0.16f, L1, Z0), At(S + 0.16f, L1, Z1), At(S + 0.16f, L0, Z1), FVector2D(0, 1), FVector2D(1, 1), FVector2D(1, 0), FVector2D(0, 0), C_GreenSign);
			if (Carriage == 0)
			{
				Signs.AddQuad(At(S + 0.20f, L0 + 0.12f, Z0 + 0.12f), At(S + 0.20f, L1 - 0.12f, Z0 + 0.12f), At(S + 0.20f, L1 - 0.12f, Z1 - 0.12f), At(S + 0.20f, L0 + 0.12f, Z1 - 0.12f), FVector2D(0, 1), FVector2D(1, 1), FVector2D(1, 0), FVector2D(0, 0), C_GreenSign * 1.15f);
				// simplified white destination legend bars + down arrows (atlas-free highway board)
				for (int32 k = 0; k < 3; ++k)
				{
					Signs.AddQuad(At(S + 0.24f, L1 - 0.75f, Z0 + 0.30f + k * 0.38f), At(S + 0.24f, L1 - 4.8f + k * 0.5f, Z0 + 0.30f + k * 0.38f), At(S + 0.24f, L1 - 4.8f + k * 0.5f, Z0 + 0.52f + k * 0.38f), At(S + 0.24f, L1 - 0.75f, Z0 + 0.52f + k * 0.38f), FVector2D(0, 0), FVector2D(1, 0), FVector2D(1, 1), FVector2D(0, 1), G_White);
				}
				for (int32 k = 0; k < 2; ++k)
				{
					const float LC2 = L0 + 2.4f + k * 3.4f;
					Signs.AddQuad(At(S + 0.24f, LC2 - 0.14f, Z0 + 0.45f), At(S + 0.24f, LC2 + 0.14f, Z0 + 0.45f), At(S + 0.24f, LC2 + 0.14f, Z1 - 0.55f), At(S + 0.24f, LC2 - 0.14f, Z1 - 0.55f), FVector2D(0, 0), FVector2D(1, 0), FVector2D(1, 1), FVector2D(0, 1), G_White);
					Signs.AddQuad(At(S + 0.24f, LC2 - 0.48f, Z0 + 0.72f), At(S + 0.24f, LC2 + 0.48f, Z0 + 0.72f), At(S + 0.24f, LC2, Z0 + 0.28f), At(S + 0.24f, LC2, Z0 + 0.28f), FVector2D(0, 0), FVector2D(1, 0), FVector2D(1, 1), FVector2D(0, 1), G_White);
				}
				++NumSigns;
			}
			else
			{
				// opposite carriageway: a green board facing the oncoming traffic + a blue service board facing ours
				Signs.AddQuad(At(S - 0.16f, L1, Z0), At(S - 0.16f, L0, Z0), At(S - 0.16f, L0, Z1), At(S - 0.16f, L1, Z1), FVector2D(0, 1), FVector2D(1, 1), FVector2D(1, 0), FVector2D(0, 0), C_GreenSign);
				Signs.AddQuad(At(S + 0.16f, 1.3f, Z0 - 1.35f), At(S + 0.16f, 4.9f, Z0 - 1.35f), At(S + 0.16f, 4.9f, Z0 - 0.35f), At(S + 0.16f, 1.3f, Z0 - 0.35f), FVector2D(0, 1), FVector2D(1, 1), FVector2D(1, 0), FVector2D(0, 0), C_BlueSign);
				++NumSigns;
			}
		}
		(void)Label;
	}

	void BuildTunnel(float S0, float S1)
	{
		const float Half = 8.6f;
		// tall enough for the chase camera (7.6–7.85 m) to stay below the ceiling: clear height 9.0 m
		const float ZTop = 9.0f, ZRoof = 9.2f;
		const float Thick = 1.0f;
		// side walls
		for (float S = S0; S < S1; S += 6.f)
		{
			const float E = FMath::Min(S + 6.f, S1), M = 0.5f * (S + E), HL = 0.5f * (E - S) + 0.04f;
			Box(Paint, M, (Half + Thick * 0.5f + 0.15f), ZTop * 0.5f, HL, Thick * 0.5f, ZTop * 0.5f, C_Tunnel, 3.f);
			Box(Paint, M, -(Half + Thick * 0.5f + 0.15f), ZTop * 0.5f, HL, Thick * 0.5f, ZTop * 0.5f, C_Tunnel, 3.f);
			// pavement / raised kerb inside the tunnel
			Box(Conc, M, Half + 0.42f, 0.16f, HL, 0.42f, 0.16f, CW, 1.8f);
			Box(Conc, M, -(Half + 0.42f), 0.16f, HL, 0.42f, 0.16f, CW, 1.8f);
		}
		// roof slab (dark underside) + outer shell
		for (float S = S0; S < S1; S += 8.f)
		{
			const float E = FMath::Min(S + 8.f, S1), M = 0.5f * (S + E), HL = 0.5f * (E - S) + 0.05f;
			Box(Paint, M, 0.f, ZRoof + 0.25f, HL, Half + Thick + 0.15f, 0.30f, C_Tunnel * 0.85f, 3.f);
			Box(Glow, M, 0.f, ZRoof - 0.01f, HL, Half + 0.2f, 0.012f, FLinearColor(0.045f, 0.05f, 0.06f));
		}
		// concrete portal frames at both ends
		for (int32 End = 0; End < 2; ++End)
		{
			const float SP = End == 0 ? S0 - 0.7f : S1 + 0.7f;
			Box(Paint, SP, 0.f, 11.05f, 0.85f, Half + Thick + 2.6f, 2.05f, C_Portal, 3.f);                 // header 9.0 .. 13.1
			for (int32 Side = -1; Side <= 1; Side += 2)
			{
				Box(Paint, SP, Side * (Half + Thick + 1.55f), 4.50f, 0.85f, 1.05f, 4.50f, C_Portal, 3.f); // pillars 0 .. 9.0
				Box(Paint, SP + (End == 0 ? -0.88f : 0.88f), Side * (Half + Thick + 1.55f), 6.4f, 0.05f, 0.65f, 0.30f, C_GreenSign * 1.3f, 1.f);
			}
			Box(Paint, SP + (End == 0 ? -0.88f : 0.88f), 0.f, 10.55f, 0.05f, 5.4f, 0.62f, C_GreenSign * 1.15f, 1.f); // tunnel name board
			Box(Paint, SP + (End == 0 ? -0.92f : 0.92f), 0.f, 9.88f, 0.05f, 5.4f, 0.07f, CW, 1.f);
			Box(Paint, SP + (End == 0 ? -0.92f : 0.92f), 0.f, 11.22f, 0.05f, 5.4f, 0.07f, CW, 1.f);
			Box(Glow, SP + (End == 0 ? -0.95f : 0.95f), 0.f, 9.35f, 0.10f, 1.7f, 0.16f, G_Amber);   // clearance strip
			Box(Glow, SP + (End == 0 ? -0.95f : 0.95f), 0.f, 12.55f, 0.10f, 6.2f, 0.14f, G_WarmC * 0.8f); // top edge marker
		}
		// ceiling lamps every 12 m (warm strip pairs) + real lights every ~48 m (max 4)
		int32 LightIdx = 0;
		for (float S = S0 + 8.f; S < S1 - 4.f; S += 12.f)
		{
			for (int32 Side = -1; Side <= 1; Side += 2)
			{
				Box(Glow, S, Side * 3.2f, ZRoof - 0.12f, 0.55f, 0.16f, 0.035f, G_WarmC);
				Box(Paint, S, Side * 3.2f, ZRoof - 0.05f, 0.70f, 0.24f, 0.06f, C_Pole);
			}
			if ((LightIdx % 2) == 0 && Lights.Num() < 44) { AddLight(S, 0.f, 8.4f, FLinearColor(1.0f, 0.76f, 0.50f), 170.f, 1400.f); }
			++LightIdx;
		}
		UE_LOG(LogTemp, Display, TEXT("[World][Build] tunnel S=%.0f..%.0f (%.0f m)"), S0, S1, S1 - S0);
	}

	void BuildBridge(float S0, float S1, float BridgeZ0 = -9.f)
	{
		const float Half = 8.6f;
		// river surface under the bridge
		for (float S = S0 - 30.f; S < S1 + 30.f; S += 12.f)
		{
			const float E = FMath::Min(S + 12.f, S1 + 30.f);
			Up(WaterB, FMath::Max(S, S0 - 30.f), E, -64.f, 64.f, BridgeZ0 + 0.15f, CW, 11.f);
		}
		// deck fascia + concrete parapets (replace guardrail look)
		for (float S = S0; S < S1; S += 6.f)
		{
			const float E = FMath::Min(S + 6.f, S1), M = 0.5f * (S + E), HL = 0.5f * (E - S) + 0.03f;
			for (int32 Side = -1; Side <= 1; Side += 2)
			{
				Box(Paint, M, Side * (Half + 0.62f), -0.58f, HL, 0.36f, 0.62f, FLinearColor(0.60f, 0.61f, 0.62f), 3.f);
				Box(Paint, M, Side * (Half + 0.55f), 0.44f, HL, 0.20f, 0.42f, C_Portal, 2.f);
				Box(Paint, M, Side * (Half + 0.55f), 0.88f, HL, 0.25f, 0.06f, C_Kerb, 2.f);
				for (float SP = S; SP < E; SP += 2.8f) { Box(Glow, SP, Side * (Half + 0.74f), 0.62f, 0.16f, 0.03f, 0.07f, Side > 0 ? G_Amber : G_White); }
			}
		}
		// piers every 36 m + pier cap
		for (float S = S0 + 14.f; S < S1 - 6.f; S += 36.f)
		{
			for (int32 Side = -1; Side <= 1; Side += 2)
			{
				Box(Conc, S, Side * 4.3f, BridgeZ0 * 0.5f - 0.4f, 1.35f, 1.15f, FMath::Abs(BridgeZ0) * 0.5f - 0.1f, FLinearColor(0.84f, 0.82f, 0.78f), 3.f);
				Box(Conc, S, Side * 4.3f, BridgeZ0 + 0.9f, 1.15f, 1.4f, 0.35f, C_Kerb, 2.f);
			}
			Box(Conc, S, 0.f, -1.25f, 1.15f, Half + 0.4f, 0.55f, FLinearColor(0.80f, 0.79f, 0.76f), 3.f);
		}
		// low bridge lamps
		int32 LI = 0;
		for (float S = S0 + 10.f; S < S1 - 6.f; S += 26.f)
		{
			const int32 Side = (LI % 2 == 0) ? 1 : -1;
			Box(Paint, S, Side * (Half + 0.55f), 4.0f, 0.08f, 0.08f, 3.1f, C_Pole, 1.f);
			Box(Paint, S, Side * (Half - 0.35f), 7.08f, 0.06f, 0.95f, 0.06f, C_Pole, 1.f);
			Box(Glow, S, Side * (Half - 1.2f), 7.0f, 0.26f, 0.18f, 0.05f, G_LampWarm);
			if ((LI % 3) == 0 && Lights.Num() < 44) { AddLight(S, Side * (Half - 1.2f), 6.6f, FLinearColor(1.0f, 0.80f, 0.55f), 140.f, 1300.f); }
			++LI;
		}
		UE_LOG(LogTemp, Display, TEXT("[World][Build] bridge S=%.0f..%.0f (%.0f m, deck z=0, water z=%.1f)"), S0, S1, S1 - S0, BridgeZ0);
	}

	void BuildServiceArea(const FShanhaiCorridorRecipe& C, const FShanhaiCorridorFeatureDef& F)
	{
		const float Half = 8.6f;
		const float S0 = F.S0, S1 = F.S1, SM = 0.5f * (S0 + S1);
		// apron concrete
		for (float S = S0 + 6.f; S < S1 - 4.f; S += 7.f)
		{
			const float E = FMath::Min(S + 7.f, S1 - 4.f);
			Box(Conc, 0.5f * (S + E), Half + 16.5f, 0.10f, 0.5f * (E - S) + 0.04f, 15.2f, 0.10f, CW, 2.f);
		}
		// deceleration lane markings on the shoulder (right lane +2.6..+8.6): taper in and out
		for (float S = S0 - 26.f; S < S0 + 30.f; S += 4.f)
		{
			const float T = FMath::Clamp((S - (S0 - 26.f)) / 56.f, 0.f, 1.f);
			const float Lat = Half - 2.6f * (1.f - T);
			Up(LineB, S, S + 2.f, Lat - 0.075f, Lat + 0.075f, 0.026f, CW);
		}
		for (float S = S1 - 20.f; S < S1 + 20.f; S += 4.f)
		{
			const float T = FMath::Clamp((S - (S1 - 20.f)) / 40.f, 0.f, 1.f);
			const float Lat = Half - 2.6f * T;
			Up(LineB, S, S + 2.f, Lat - 0.075f, Lat + 0.075f, 0.026f, CW);
		}
		// break the guardrail along the apron (skip-paint trick: overlay apron + kerb so it reads as an exit)
		Box(Conc, SM, Half + 0.6f, 0.09f, 0.5f * (S1 - S0) - 8.f, 0.75f, 0.14f, C_Kerb, 1.8f);
		// name pylon at the entrance: pillar + blue board + glow band
		{
			const float SP = S0 - 4.f;
			Box(Paint, SP, Half + 3.2f, 3.4f, 0.22f, 0.22f, 3.4f, C_PoleLight, 1.5f);
			Box(Paint, SP, Half + 3.2f, 6.9f, 0.16f, 2.1f, 1.45f, C_BlueSign, 2.f);
			Box(Paint, SP, Half + 3.2f, 8.42f, 0.20f, 2.2f, 0.10f, CW, 1.f);
			Box(Paint, SP, Half + 3.2f, 5.38f, 0.20f, 2.2f, 0.10f, CW, 1.f);
			// white legend bars + service icons (P / fuel drop glyphs)
			for (int32 k = 0; k < 2; ++k) { Box(Glow, SP - 0.18f, Half + 3.2f + (k == 0 ? -0.8f : 0.8f), 6.9f, 0.03f, 0.55f, 0.42f, k == 0 ? G_White : G_Teal); }
			Box(Glow, SP, Half + 3.2f, 5.30f, 0.14f, 1.9f, 0.035f, G_Amber);
			Box(Paint, SP, Half + 3.2f, 2.8f, 0.24f, 2.0f, 0.55f, FLinearColor(0.08f, 0.09f, 0.11f), 1.5f);
		}
		// low service buildings: convenience store + restaurant / tea house (real GLB, modest scale)
		const float LatFront = Half + 15.5f;
		const int32 Idx1 = (C.Id == TEXT("chengdu_chongqing")) ? 1 : 9;
		const float SA_ = S0 + 0.28f * (S1 - S0), SB_ = S0 + 0.62f * (S1 - S0);
		const FPlaced A = PlaceMint(SA_, +1, 9.5f, Idx1, LatFront, true);
		const FPlaced B = PlaceMint(SB_, +1, 8.6f, 1, LatFront, true);
		DressMint(+1, SA_ - A.W * 0.5f, SA_ + A.W * 0.5f, A.H, LatFront, 0, true, false);
		DressMint(+1, SB_ - B.W * 0.5f, SB_ + B.W * 0.5f, B.H, LatFront, 0, true, false);
		// fuel / charging canopy on the apron
		{
			const float SC = S0 + 0.12f * (S1 - S0);
			for (int32 c = 0; c < 2; ++c)
			{
				for (int32 r = 0; r < 2; ++r)
				{
					Box(Paint, SC - 3.5f + c * 7.f, Half + 8.2f + r * 5.4f, 2.3f, 0.18f, 0.18f, 2.3f, C_PoleLight, 1.5f);
				}
			}
			Box(Paint, SC, Half + 10.9f, 4.95f, 6.2f, 4.4f, 0.20f, FLinearColor(0.10f, 0.13f, 0.18f), 2.f);
			Box(Paint, SC, Half + 6.48f, 4.72f, 6.2f, 0.08f, 0.32f, C_BlueSign * 1.4f, 1.5f);
			Box(Glow, SC, Half + 6.42f, 4.72f, 4.6f, 0.05f, 0.14f, G_Teal);
			for (int32 k = 0; k < 4; ++k) { Box(Glow, SC - 4.2f + k * 2.8f, Half + 9.2f, 4.70f, 0.7f, 0.26f, 0.035f, G_LampWarm); }
			Box(Paint, SC - 4.6f, Half + 10.f, 0.9f, 0.42f, 0.30f, 0.75f, FLinearColor(0.80f, 0.22f, 0.12f), 1.2f);
			Box(Paint, SC + 4.4f, Half + 10.f, 0.9f, 0.42f, 0.30f, 0.75f, FLinearColor(0.14f, 0.42f, 0.30f), 1.2f);
			AddLight(SC, Half + 9.2f, 4.2f, FLinearColor(1.0f, 0.80f, 0.56f), 190.f, 1500.f);
		}
		// truck parking bays on the apron
		for (float S = S0 + 0.72f * (S1 - S0) - 8.f; S < S1 - 14.f; S += 9.f) { Up(LineB, S, S + 0.14f, Half + 8.5f, Half + 15.f, 0.115f, CW); }
		AddVehicle(TEXT("veh/refrigerated-delivery-van"), S0 + 0.45f * (S1 - S0), Half + 11.5f, 0.10f, 0.f);
		AddVehicle(TEXT("veh/blue-city-bus"), S0 + 0.80f * (S1 - S0), Half + 12.2f, 0.10f, 0.f);
		AddVehicle(TEXT("veh/white-crossover-suv"), S0 + 0.20f * (S1 - S0), Half + 13.0f, 0.10f, 0.03f);
		// people + props
		static const TCHAR* SvcPeople[] = { TEXT("delivery-driver-character"), TEXT("shopkeeper-in-apron"), TEXT("tourist-with-camera"), TEXT("restaurant-waitress"), TEXT("barista-character"), TEXT("family-of-four"), TEXT("elderly-asian-man") };
		for (int32 k = 0; k < 5; ++k)
		{
			AddPerson(SvcPeople[k % UE_ARRAY_COUNT(SvcPeople)], S0 + 22.f + k * 17.f, Half + 5.4f + (k % 2) * 2.2f, 0.10f, 1.66f + 0.05f * (k % 3), -HALF_PI + 0.4f * (k % 3 - 1));
		}
		AddProp(TEXT("painted_wooden_bench"), S0 + 30.f, Half + 4.6f, 0.10f, HALF_PI);
		AddProp(TEXT("painted_wooden_bench"), S0 + 60.f, Half + 4.6f, 0.10f, HALF_PI);
		AddProp(TEXT("planter_box_01"), S0 + 44.f, Half + 4.7f, 0.10f, 0.f);
		// trees around the apron
		static const TCHAR* SvcTrees[] = { TEXT("veg/camphor"), TEXT("veg/ginkgo"), TEXT("veg/maple") };
		for (int32 k = 0; k < 10; ++k)
		{
			const float S = S0 - 8.f + k * ((S1 - S0 + 16.f) / 9.f);
			Inst.FindOrAdd(SvcTrees[k % 3]).Add(FTransform(FQuat(FVector(0, 0, 1), Rnd.FRand() * 2.f * PI), At(S, Half + 4.4f, 0.0f), FVector(0.9f + 0.3f * Rnd.FRand())));
			Inst.FindOrAdd(SvcTrees[(k + 1) % 3]).Add(FTransform(FQuat(FVector(0, 0, 1), Rnd.FRand() * 2.f * PI), At(S + 3.f, Half + 21.f, 0.0f), FVector(1.0f + 0.35f * Rnd.FRand())));
		}
		// name board facing the highway (approach side)
		SignFront(CS_Dock, S0 + 6.f, Half + 2.8f, Half + 8.2f, 5.6f, true);
		// service-area lights
		AddLight(S0 + 0.5f * (S1 - S0), Half + 20.f, 5.0f, FLinearColor(1.0f, 0.74f, 0.46f), 160.f, 1400.f);
		AddLight(S0 + 0.25f * (S1 - S0), Half + 6.f, 3.2f, FLinearColor(1.0f, 0.78f, 0.52f), 110.f, 900.f);
		UE_LOG(LogTemp, Display, TEXT("[World][Build] service area %s S=%.0f..%.0f"), *F.Name, S0, S1);
	}

	// build all corridor features + corridor stop markers for the local range [LS0..LS1]
	void BuildCorridor(const FShanhaiCorridorRecipe& C)
	{
		const FShanhaiRoadSpline& Rd = C.Roads[0];
		Root = GM->MakeGroup(FString::Printf(TEXT("ZoneRoot_%s"), *Zone->Key.Replace(TEXT(":"), TEXT("_"))), GM->StageRoot);
		Zone->Comps.Add(Root);
		Rnd.Initialize((int32)C.Seed + 77 + FMath::RoundToInt(LS0 * 5.f));
		GenCity = nullptr; GenCorr = &C; GenBranch = nullptr; GenBranchRoute.Reset();

		BuildCorridorRoad(C, Rd);
		BuildCorridorFurniture(C, Rd);
		for (const FShanhaiCorridorFeatureDef& F0 : C.Features)
		{
			FShanhaiCorridorFeatureDef F = F0;
			const float Mid = 0.5f * (F0.S0 + F0.S1);
			if (F0.Kind == TEXT("gantry")) { if (F0.S0 < LS0 || F0.S0 >= LS1) { continue; } }
			else if (F0.Kind == TEXT("tunnel") || F0.Kind == TEXT("bridge"))
			{
				// the zone owning the feature midpoint draws it; a feature crossing a segment boundary is clamped there
				if (Mid < LS0 || Mid >= LS1) { continue; }
				F.S0 = FMath::Max(F0.S0, LS0); F.S1 = FMath::Min(F0.S1, LS1);
				if (F.S1 - F.S0 < 12.f) { continue; }
			}
			else if (F0.Kind == TEXT("service"))
			{
				if (Mid < LS0 || Mid >= LS1) { continue; }
				F.S0 = FMath::Max(F0.S0, LS0); F.S1 = FMath::Min(F0.S1, LS1);
				if (F.S1 - F.S0 < 70.f) { continue; }
			}
			else if (F0.Kind == TEXT("landmark")) { if (F0.S0 < LS0 || F0.S0 >= LS1) { continue; } }
			if (F.Kind == TEXT("gantry")) { BuildGantry(F.S0, *F.Name); }
			else if (F.Kind == TEXT("tunnel")) { BuildTunnel(F.S0, F.S1); }
			else if (F.Kind == TEXT("bridge")) { BuildBridge(F.S0, F.S1); }
			else if (F.Kind == TEXT("service")) { BuildServiceArea(C, F); }
			else if (F.Kind == TEXT("landmark"))
			{
				PlaceLandmark(F.S0, F.Lat, 0.f, F.Scale, F.Yaw, F.CityFolder, F.LandmarkSlug, 70.f, true);
			}
		}
		// service-area stops: bay glow + beacon (owned by the zone containing the stop's local S)
		for (const FShanhaiStopDef& St : C.Stops)
		{
			if (St.S < LS0 || St.S >= LS1) { continue; }
			const float S = St.S;
			const float L0 = 4.4f, L1 = 8.35f;
			const FLinearColor Col = G_Green;
			Up(Glow, S - 8.5f, S + 8.5f, L0 - 0.09f, L0 + 0.09f, 0.12f, Col);
			Up(Glow, S - 8.5f, S - 8.3f, L0, L1, 0.12f, Col);
			Up(Glow, S + 8.3f, S + 8.5f, L0, L1, 0.12f, Col);
			Box(Paint, S - 9.4f, 9.4f, 0.8f, 0.09f, 0.09f, 0.65f, C_Pole, 1.f);
			Box(Glow, S - 9.4f, 9.4f, 1.55f, 0.16f, 0.16f, 0.16f, G_Green);
			++NumStops;
		}
		FlushAndSpawn();
		UE_LOG(LogTemp, Display, TEXT("[World][Build] corridor=%s local=%.0f..%.0f (%.0f m) features=%d buildings=%d landmarks=%d missing=%d vehicles=%d people=%d props=%d signs=%d lights=%d inst=%d"),
			*C.Id, LS0, LS1, Len, C.Features.Num(), NumBuildings, NumLandmarks, NumLandmarksMissing, NumVeh, NumPeople, NumProps, NumSigns, Lights.Num(), NumInst);
	}

	// ------------------------------------------------------------------------------------------------ flush
	void FlushAndSpawn()
	{
		UMaterialInterface* MatPaint = ShanhaiAssets::LoadMaterial(TEXT("M_VertexPaint"));
		UMaterialInterface* MatGlow = ShanhaiAssets::LoadMaterial(TEXT("M_CityGlow"));
		UMaterialInterface* MatSigns = ShanhaiAssets::LoadMaterial(TEXT("M_CitySigns"));
		UMaterialInterface* MatRoad = ShanhaiAssets::LoadMaterial(TEXT("M_Road"));
		UMaterialInterface* MatLine = ShanhaiAssets::LoadMaterial(TEXT("M_RoadLine"));
		UMaterialInterface* MatConc = ShanhaiAssets::LoadMaterial(TEXT("M_Concrete"));
		UMaterialInterface* MatGrass = ShanhaiAssets::LoadMaterial(TEXT("M_Grass"));
		UMaterialInterface* MatWater = ShanhaiAssets::LoadMaterial(TEXT("M_Water"));

		auto Flush = [this](const TCHAR* Name, FShanhaiMeshBuf& B, UMaterialInterface* Mat, bool bShadow)
		{
			if (B.NumVerts() == 0 || !Mat) { return; }
			UProceduralMeshComponent* Proc = NewZoneComp<UProceduralMeshComponent>(Root, FString::Printf(TEXT("W%s_%s"), Name, *Zone->Key.Replace(TEXT(":"), TEXT("_"))));
			Proc->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			Proc->SetGenerateOverlapEvents(false);
			Proc->bUseComplexAsSimpleCollision = false;
			Proc->SetCastShadow(bShadow);
			B.Build(Proc, 0, Mat);
		};
		Flush(TEXT("Road"), RoadB, MatRoad, false);
		Flush(TEXT("Conc"), Conc, MatConc, true);
		Flush(TEXT("Grass"), GrassB, MatGrass, false);
		Flush(TEXT("Mark"), LineB, MatLine, false);
		Flush(TEXT("Paint"), Paint, MatPaint, true);
		Flush(TEXT("Glow"), Glow, MatGlow, false);
		Flush(TEXT("Signs"), Signs, MatSigns, false);
		Flush(TEXT("Water"), WaterB, MatWater, false);

		// HISM vegetation / rocks
		int32 InstCompCount = 0, InstTotal = 0;
		for (auto& Kv : Inst)
		{
			if (Kv.Value.Num() == 0) { continue; }
			UStaticMesh* Mesh = ShanhaiAssets::FindMesh(Kv.Key, TEXT(""));
			if (!Mesh) { continue; }
			// Plain ISM (not HISM): instances are added synchronously with no async cluster/reorder builder, which keeps
			// zone teardown / rebuild deterministic. Per-zone instance counts are small (tens), so HISM culling buys nothing.
			UInstancedStaticMeshComponent* H = NewZoneComp<UInstancedStaticMeshComponent>(Root, FString::Printf(TEXT("WInst_%s_%d"), *Kv.Key.Replace(TEXT("/"), TEXT("_")), InstCompCount));
			H->SetStaticMesh(Mesh);
			H->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			H->SetGenerateOverlapEvents(false);
			H->SetCastShadow(true);
			H->bCastDynamicShadow = true;
			H->bAffectDistanceFieldLighting = false;
			H->SetReceivesDecals(false);
			H->AddInstances(Kv.Value, false, false);
			++InstCompCount; InstTotal += Kv.Value.Num();
		}
		NumInst = InstTotal;

		// point lights (warm pools; budget already capped by callers)
		for (int32 i = 0; i < Lights.Num(); ++i)
		{
			UPointLightComponent* L = NewZoneComp<UPointLightComponent>(Root, FString::Printf(TEXT("WLight_%d_%02d"), i, Zone->Comps.Num()));
			L->SetRelativeLocation(Lights[i].Pos);
			L->SetIntensity(Lights[i].Power * 2.2f);
			L->SetAttenuationRadius(Lights[i].Radius);
			L->SetLightColor(Lights[i].Col);
			L->SetSourceRadius(26.f);
			L->SetCastShadows(false);
		}
		UE_LOG(LogTemp, Display, TEXT("[World][Flush] zone=%s verts road=%d paint=%d glow=%d signs=%d conc=%d grass=%d water=%d | hism=%d(%d inst) lights=%d comps=%d"),
			*Zone->Key, RoadB.NumVerts(), Paint.NumVerts(), Glow.NumVerts(), Signs.NumVerts(), Conc.NumVerts(), GrassB.NumVerts(), WaterB.NumVerts(), InstCompCount, InstTotal, Lights.Num(), Zone->Comps.Num());
	}
};

// =====================================================================================================================
//  AShanhaiGameMode — world sessions, zones, streaming
// =====================================================================================================================

static FString WorldAppendControls(TArray<FVector2D>& OutCtrl, const TArray<FVector2D>& In, bool bReverse, bool bSkipFirst)
{
	for (int32 i = 0; i < In.Num(); ++i)
	{
		const int32 k = bReverse ? (In.Num() - 1 - i) : i;
		if (i == 0 && bSkipFirst) { continue; }
		OutCtrl.Add(In[k]);
	}
	return FString();
}

void AShanhaiGameMode::ResetWorldRuntime()
{
	WorldRt = FShanhaiWorldRuntime();
	WorldStreamClock = 0.f;
}

FVector2D AShanhaiGameMode::WorldPoiWorldPos(float CompS, float Lat) const
{
	const FShanhaiRouteFrame F = TruckRoute.FrameAt(FMath::Clamp(CompS, 0.f, TruckRoute.Length));
	return F.Pos + F.Right * Lat;
}

int32 AShanhaiGameMode::WorldSegAt(float S) const
{
	for (int32 i = 0; i < WorldRt.Zones.Num(); ++i)
	{
		if (S >= WorldRt.Zones[i].S0 && S < WorldRt.Zones[i].S1) { return i; }
	}
	return WorldRt.Zones.Num() > 0 ? FMath::Clamp(WorldRt.CurrentSeg, 0, WorldRt.Zones.Num() - 1) : -1;
}

const FShanhaiCityRecipe* AShanhaiGameMode::WorldCityAt(float S) const
{
	const int32 i = WorldSegAt(S);
	if (WorldRt.Zones.IsValidIndex(i) && WorldRt.Zones[i].Kind == TEXT("city")) { return ShanhaiWorld::FindCity(WorldRt.Zones[i].Id); }
	return nullptr;
}

const FShanhaiCorridorRecipe* AShanhaiGameMode::WorldCorridorAt(float S) const
{
	const int32 i = WorldSegAt(S);
	if (WorldRt.Zones.IsValidIndex(i) && WorldRt.Zones[i].Kind == TEXT("corridor")) { return ShanhaiWorld::FindCorridor(WorldRt.Zones[i].Id); }
	return nullptr;
}

void AShanhaiGameMode::BuildWorldTruckAndTraffic()
{
	// Hero truck + cockpit + AI traffic rig for world sessions (BuildTruckWorld dispatches here when bWorldMode is set).
	TruckRoot = MakeGroup(TEXT("TruckRoot"), StageRoot);
	TruckExtGroup = MakeGroup(TEXT("TruckExtGroup"), TruckRoot);
	TruckWheels.Reset();
	TractorPaintMID = nullptr;
	TractorPaintModel.Reset();
	if (ShanhaiAssets::GetMeshPaths(TEXT("truck/tractor_shacman")).Num() > 0)
	{
		// M5 P1: realistic domestic tractor exterior — Shacman X6000 4x2 (CC BY 4.0, SHANHAI navy livery, 4 split wheels).
		// Root = ground contact / centreline; saddle (0, 1.36, -1.05) matches the trailer kingpin contract. The first-person
		// view keeps using the authored cab_interior.glb (the exterior group is hidden in first person).
		TArray<UStaticMeshComponent*> ShacComps;
		AddGroupTo(TEXT("truck/tractor_shacman"), TruckExtGroup, &ShacComps, true, { TEXT("WHEEL_") });
		AddWheelRig(TEXT("truck/tractor_shacman"), TEXT("WHEEL_steer_L"), TruckExtGroup, FVector(93.8f, 193.0f, 61.6f), 61.5f, true, TruckWheels);
		AddWheelRig(TEXT("truck/tractor_shacman"), TEXT("WHEEL_steer_R"), TruckExtGroup, FVector(-92.1f, 193.0f, 61.6f), 61.5f, true, TruckWheels);
		AddWheelRig(TEXT("truck/tractor_shacman"), TEXT("WHEEL_drive_L"), TruckExtGroup, FVector(81.4f, -147.8f, 61.6f), 61.5f, false, TruckWheels);
		AddWheelRig(TEXT("truck/tractor_shacman"), TEXT("WHEEL_drive_R"), TruckExtGroup, FVector(-79.8f, -147.8f, 61.6f), 61.5f, false, TruckWheels);
		// M5: 4 tractor models share this exterior — grab the body's paint slot (Procedural_Car_paint, an Interchange
		// MaterialInstanceConstant based on MI_ClearCoat_Opaque_DS with a BaseColorFactor vector parameter) and wrap it in a
		// dynamic instance so UpdateTruckVisuals can tint it per model (海蓝 / 赤橙 / 青绿 / 玄铁).
		for (UStaticMeshComponent* MC : ShacComps)
		{
			if (!MC || !MC->GetStaticMesh() || !MC->GetStaticMesh()->GetName().Contains(TEXT("shacman_body"))) { continue; }
			for (int32 s = 0; s < MC->GetNumMaterials(); ++s)
			{
				UMaterialInterface* Mat = MC->GetMaterial(s);
				if (Mat && Mat->GetName().Contains(TEXT("Procedural_Car_paint")))
				{
					TractorPaintMID = UMaterialInstanceDynamic::Create(Mat, this);
					if (TractorPaintMID) { MC->SetMaterial(s, TractorPaintMID); }
					UE_LOG(LogTemp, Display, TEXT("[Truck] M5 tractor paint slot %d = %s -> MID %s"), s, *Mat->GetName(), TractorPaintMID ? TEXT("ok") : TEXT("FAILED"));
					break;
				}
			}
		}
		UE_LOG(LogTemp, Display, TEXT("[Truck] M5 tractor: Shacman X6000 4x2 exterior + authored cab_interior (4 wheel pivots, body comps=%d, paintMID=%d)"),
			ShacComps.Num(), TractorPaintMID ? 1 : 0);
	}
	else
	{
		// Fallback: original authored 6x4 tractor (truck/tractor) when the Shacman group is not imported.
		AddGroupTo(TEXT("truck/tractor"), TruckExtGroup, nullptr, true, { TEXT("WHEEL_") });
		AddWheelRig(TEXT("truck/tractor"), TEXT("WHEEL_steer_L"), TruckExtGroup, FVector(109, 180, 52), 52.f, true, TruckWheels);
		AddWheelRig(TEXT("truck/tractor"), TEXT("WHEEL_steer_R"), TruckExtGroup, FVector(-109, 180, 52), 52.f, true, TruckWheels);
		AddWheelRig(TEXT("truck/tractor"), TEXT("WHEEL_drive_L1"), TruckExtGroup, FVector(107, -100, 52), 52.f, false, TruckWheels);
		AddWheelRig(TEXT("truck/tractor"), TEXT("WHEEL_drive_R1"), TruckExtGroup, FVector(-107, -100, 52), 52.f, false, TruckWheels);
		AddWheelRig(TEXT("truck/tractor"), TEXT("WHEEL_drive_L2"), TruckExtGroup, FVector(107, -210, 52), 52.f, false, TruckWheels);
		AddWheelRig(TEXT("truck/tractor"), TEXT("WHEEL_drive_R2"), TruckExtGroup, FVector(-107, -210, 52), 52.f, false, TruckWheels);
		UE_LOG(LogTemp, Display, TEXT("[Truck] M5 tractor: tractor_shacman not imported -> legacy truck/tractor fallback (6 wheel pivots)"));
	}

	TrailerRoot = MakeGroup(TEXT("TrailerRoot"), StageRoot);
	TrailerWheels.Reset();
	TrailerRoots.Reset();
	TrailerGradeSmoothed = 0.f;
	{
		// M5: three distinguishable trailers (box / reefer / flatbed, Plan B variants of the original trailer — same kingpin
		// root / +Z front / 1.36 m ground offset / WHEEL_trailer_L1..R3 contract). Each type gets its own child root with its
		// own 6 wheel pivots; UpdateTruckVisuals() shows only the player's current trailer type (CurrentTrailerType) and
		// hides all of them when no trailer is hitched. The old truck/trailer group stays as the fallback when the new
		// groups are not imported (old Content / partial import).
		static const TCHAR* const TrailerKeys[3] = { TEXT("truck/trailer_box"), TEXT("truck/trailer_reefer"), TEXT("truck/trailer_flatbed") };
		bool bHaveAllThree = true;
		for (int32 t = 0; t < 3; ++t)
		{
			if (ShanhaiAssets::GetMeshPaths(TrailerKeys[t]).Num() == 0) { bHaveAllThree = false; }
		}
		if (bHaveAllThree)
		{
			for (int32 t = 0; t < 3; ++t)
			{
				USceneComponent* TGroup = MakeGroup(FString::Printf(TEXT("TrailerGroup_%d"), t), TrailerRoot);
				TrailerRoots.Add(TGroup);
				AddGroupTo(TrailerKeys[t], TGroup, nullptr, true, { TEXT("WHEEL_") });
				for (int32 i = 0; i < 3; ++i)
				{
					const float Z = -895.f - i * 110.f;
					const FString Suffix = FString::FromInt(i + 1);
					AddWheelRig(TrailerKeys[t], TEXT("WHEEL_trailer_L") + Suffix, TGroup, FVector(108, Z, -86), 50.f, false, TrailerWheels);
					AddWheelRig(TrailerKeys[t], TEXT("WHEEL_trailer_R") + Suffix, TGroup, FVector(-108, Z, -86), 50.f, false, TrailerWheels);
				}
				TGroup->SetVisibility(false, true);
			}
			UE_LOG(LogTemp, Display, TEXT("[Truck] M5 trailers: box/reefer/flatbed groups built (%d wheel pivots, one visible at a time)"), TrailerWheels.Num());
		}
		else
		{
			AddGroupTo(TEXT("truck/trailer"), TrailerRoot, nullptr, true, { TEXT("WHEEL_") });
			for (int32 i = 0; i < 3; ++i)
			{
				const float Z = -895.f - i * 110.f;
				const FString Suffix = FString::FromInt(i + 1);
				AddWheelRig(TEXT("truck/trailer"), TEXT("WHEEL_trailer_L") + Suffix, TrailerRoot, FVector(108, Z, -86), 50.f, false, TrailerWheels);
				AddWheelRig(TEXT("truck/trailer"), TEXT("WHEEL_trailer_R") + Suffix, TrailerRoot, FVector(-108, Z, -86), 50.f, false, TrailerWheels);
			}
			TrailerRoots.Add(TrailerRoot);
			UE_LOG(LogTemp, Display, TEXT("[Truck] M5 trailer groups not imported -> legacy truck/trailer fallback (%d wheel pivots)"), TrailerWheels.Num());
		}
	}
	TruckIntGroup = MakeGroup(TEXT("TruckIntGroup"), TruckRoot);
	TArray<UStaticMeshComponent*> CabIntComps;
	AddGroupTo(TEXT("truck/cab_interior"), TruckIntGroup, &CabIntComps, true, { TEXT("STEER_WHEEL"), TEXT("MOD_Mirror_L"), TEXT("MOD_Mirror_R"), TEXT("MOD_Center_Display"), TEXT("MOD_CenterStack"), TEXT("MOD_Roof_Headliner") });
	// 0.10.3 first-person fix (user 2026-12-22): the authored cab put the instrument binnacle top (z=2.80) and steering
	// wheel top (z=2.74) at eye height (z=2.78), so the cluster hood covered the horizon/road centre. Lower the whole
	// driver-facing dashboard stack and wheel as rigid modules (no mesh distortion; the authored interior is only shown
	// in First person): dash/trim/vents/start button -18 cm, column -14 cm, cluster binnacle -22 cm (+display -19 cm so
	// the screen sits higher inside its hood), wheel pivot lowered 14 cm around its real centre. Third-person/exterior
	// and camera parameters (eye 58,195,278 / FOV 96 / pitch -2.5) stay untouched; roof band stays ~10%.
	{
		int32 Shifted = 0;
		for (UStaticMeshComponent* C : CabIntComps)
		{
			if (!C || !C->GetStaticMesh()) { continue; }
			const FString N = C->GetStaticMesh()->GetName();
			float Dz = 0.f;
			if (N.Contains(TEXT("MOD_Dash_Assembly")) || N.Contains(TEXT("MOD_Dash_PassengerTrim")) || N.Contains(TEXT("MOD_Vent_")) || N.Contains(TEXT("MOD_Start_Button"))) { Dz = -18.f; }
			else if (N.Contains(TEXT("MOD_Cluster_Binnacle"))) { Dz = -22.f; }
			else if (N.Contains(TEXT("MOD_Cluster_Display"))) { Dz = -19.f; }
			else if (N.Contains(TEXT("MOD_Steer_Column"))) { Dz = -14.f; }
			if (Dz != 0.f) { C->SetRelativeLocation(FVector(0.f, 0.f, Dz)); ++Shifted; UE_LOG(LogTemp, Display, TEXT("[Truck] M5.2 cockpit layout: %s dz=%.0f cm"), *N, Dz); }
		}
		UE_LOG(LogTemp, Display, TEXT("[Truck] M5.2 cockpit layout: %d cab modules lowered (dash -18 / binnacle -22 / display -19 / column -14 / wheel -14 cm)"), Shifted);
	}
	{
		// Wheel: authored geometry stays at its original coordinates (mesh offset -248.5) but is parented under a pivot
		// moved down 14 cm, so steering rotation still happens around the actual wheel centre. Same pass scales the
		// wheel (and its column/button pods) to 84% — the authored 52 cm wheel sat much closer/larger than a real cab
		// wheel and dominated the lower half of the frame.
		USceneComponent* WheelPivot = MakePivot(TEXT("STEER_WHEEL_pivot"), TruckIntGroup, FTransform(FVector(58.f, 271.f, 234.5f)));
		WheelPivot->SetRelativeScale3D(FVector(0.84f));
		MakeMeshComp(TEXT("truck/cab_interior"), TEXT("STEER_WHEEL"), WheelPivot, FTransform(FVector(-58.f, -271.f, -248.5f)), true);
		for (UStaticMeshComponent* C : CabIntComps)
		{
			if (C && C->GetStaticMesh() && C->GetStaticMesh()->GetName().Contains(TEXT("MOD_Steer_Column")))
			{
				C->AttachToComponent(WheelPivot, FAttachmentTransformRules::KeepRelativeTransform);
				C->SetRelativeLocation(FVector(-58.f, -271.f, -248.5f));
				UE_LOG(LogTemp, Display, TEXT("[Truck] M5.2 cockpit layout: MOD_Steer_Column attached to scaled wheel pivot (0.84)"));
				break;
			}
		}
		CabSteerPivot = WheelPivot;
	}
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
	BuildTruckCockpitExtras();
	BuildTraffic();
}

void AShanhaiGameMode::ApplyWorldMood()
{
	if (!SunActor || !FogActor || !PostActor || !SkyActor) { return; }
	const int32 W = (WorldWeatherOverride >= 0) ? WorldWeatherOverride : WorldDefaultWeather;
	const int32 SavedWeather = Career.Weather;
	Career.Weather = 0; // ApplyMood must not re-apply the player's legacy weather on top of the world recipe mood
	ApplyMood(EShanhaiMode::Truck);
	Career.Weather = SavedWeather;
	if (W > 0) { ApplyWeather(W, EShanhaiMode::Truck); }
}

void AShanhaiGameMode::CycleWorldWeather()
{
	const int32 Cur = (WorldWeatherOverride >= 0) ? WorldWeatherOverride : WorldDefaultWeather;
	const int32 Next = (Cur + 1) % 4;
	WorldWeatherOverride = Next;
	ApplyWorldMood();
	ShowToast(FString::Printf(TEXT("时段 · %s"), ShanhaiCareer::WeatherName(Next)), ShanhaiCareer::WeatherDesc(Next), Amber, 2.8f);
	UE_LOG(LogTemp, Display, TEXT("[World] weather -> %d (override)"), Next);
}

// Build the TruckRoute + zone table for a session.
//   city-only  : one zone per recipe district (tiles the whole city road) — districts are the streaming sub-zones of a city
//   corridor   : corridor road split into <= 7.5 km segments
//   journey    : [origin city districts] + [corridor segments] + [destination city districts]
// Zone i covers composite route S in [S0..S1] and recipe-local S in [LocalS0..LocalS1] (same length; mapping in Fr()).
namespace
{
	struct FWorldZonePiece
	{
		bool bCity = true;
		FString Id, DistrictId;
		int32 District = -1;
		float L0 = 0.f, L1 = 0.f; // recipe-local S range
		bool bReversed = false;
	};

	void AppendCityPieces(const FShanhaiCityRecipe* C, bool bReversed, float L, TArray<FWorldZonePiece>& Out)
	{
		if (!C || L < 1.f) { return; }
		const int32 DistN = C->Districts.Num();
		if (DistN <= 1)
		{
			FWorldZonePiece P; P.bCity = true; P.Id = C->Id; P.DistrictId = DistN == 1 ? C->Districts[0].Id : FString(); P.District = DistN == 1 ? 0 : -1; P.L0 = 0.f; P.L1 = L; P.bReversed = bReversed;
			Out.Add(P);
			return;
		}
		float Cursor = 0.f;
		for (int32 di = 0; di < DistN && Cursor < L - 0.5f; ++di)
		{
			const FShanhaiDistrictDef& D = C->Districts[di];
			const float Z0 = Cursor;
			const float Z1 = (di == DistN - 1) ? L : FMath::Clamp(D.S1, Z0, L);
			if (Z1 > Z0 + 4.f)
			{
				FWorldZonePiece P; P.bCity = true; P.Id = C->Id; P.DistrictId = D.Id; P.District = di; P.L0 = Z0; P.L1 = Z1; P.bReversed = bReversed;
				Out.Add(P);
				Cursor = Z1;
			}
		}
		if (Cursor < L - 4.f)
		{
			FWorldZonePiece P; P.bCity = true; P.Id = C->Id; P.DistrictId = C->Districts.Last().Id; P.District = DistN - 1; P.L0 = Cursor; P.L1 = L; P.bReversed = bReversed;
			Out.Add(P);
		}
	}

	void AppendCorridorPieces(const FShanhaiCorridorRecipe* K, bool bReversed, float L, TArray<FWorldZonePiece>& Out)
	{
		if (!K || L < 1.f) { return; }
		const float SegMax = 7500.f; // <= 7.5 km per corridor zone (22 km corridor -> 3 zones)
		const int32 NSeg = FMath::Max(1, FMath::CeilToInt(L / SegMax));
		for (int32 s = 0; s < NSeg; ++s)
		{
			FWorldZonePiece P; P.bCity = false; P.Id = K->Id; P.District = -1;
			P.L0 = L * (float)s / (float)NSeg; P.L1 = L * (float)(s + 1) / (float)NSeg;
			if (NSeg > 1) { P.DistrictId = FString::Printf(TEXT("s%d"), s + 1); }
			P.bReversed = bReversed;
			Out.Add(P);
		}
	}
}

void AShanhaiGameMode::ComposeWorldRoute(const FString& SessionKind, const FString& FromCity, const FString& ToCity, const FString& CorridorId)
{
	WorldRt = FShanhaiWorldRuntime();
	WorldRt.SessionKind = SessionKind;
	WorldRt.NavRoadId.Reset(); WorldRt.NavRoadS = 0.f;
	TArray<FVector2D> Ctrl;
	TArray<FWorldZonePiece> Pieces;
	float TotalLen = 0.f;

	if (SessionKind == TEXT("city"))
	{
		const FShanhaiCityRecipe* C = ShanhaiWorld::FindCity(FromCity);
		if (!C) { return; }
		WorldAppendControls(Ctrl, C->Roads[0].Control, false, false);
		WorldRt.CurrentCityId = C->Id; WorldRt.DestCityId = C->Id; WorldRt.CorridorId.Reset();
		WorldRt.JourneyId = C->Id;
		AppendCityPieces(C, false, ShanhaiWorld::RoadLength(C->Roads[0]), Pieces);
	}
	else if (SessionKind == TEXT("corridor"))
	{
		const FShanhaiCorridorRecipe* K = ShanhaiWorld::FindCorridor(CorridorId);
		if (!K) { return; }
		WorldAppendControls(Ctrl, K->Roads[0].Control, false, false);
		WorldRt.CurrentCityId = K->FromCity; WorldRt.DestCityId = K->ToCity; WorldRt.CorridorId = K->Id;
		WorldRt.JourneyId = K->Id;
		AppendCorridorPieces(K, false, ShanhaiWorld::RoadLength(K->Roads[0]), Pieces);
	}
	else // journey
	{
		const FShanhaiCityRecipe* A = ShanhaiWorld::FindCity(FromCity);
		const FShanhaiCityRecipe* B = ShanhaiWorld::FindCity(ToCity);
		const FShanhaiCorridorRecipe* K = (A && B) ? ShanhaiWorld::FindCorridorBetween(A->Id, B->Id) : nullptr;
		if (!A || !B || !K) { return; }
		// A: hub -> portal ; corridor: A portal -> B portal ; B: portal -> hub
		const bool bRevA = !A->bExitDirection;            // CQ exit road forward; XA/CD entry roads reversed
		const bool bRevK = !K->FromCity.Equals(A->Id, ESearchCase::IgnoreCase);
		const bool bRevB = B->bExitDirection;             // XA/CD forward (portal -> hub); CQ reversed
		WorldAppendControls(Ctrl, A->Roads[0].Control, bRevA, false);
		WorldAppendControls(Ctrl, K->Roads[0].Control, bRevK, true);
		WorldAppendControls(Ctrl, B->Roads[0].Control, bRevB, true);
		WorldRt.CurrentCityId = A->Id; WorldRt.DestCityId = B->Id; WorldRt.CorridorId = K->Id;
		WorldRt.JourneyId = K->Id;
		AppendCityPieces(A, bRevA, ShanhaiWorld::RoadLength(A->Roads[0]), Pieces);
		AppendCorridorPieces(K, bRevK, ShanhaiWorld::RoadLength(K->Roads[0]), Pieces);
		AppendCityPieces(B, bRevB, ShanhaiWorld::RoadLength(B->Roads[0]), Pieces);
	}
	if (Ctrl.Num() < 2 || Pieces.Num() == 0) { return; }

	TruckRoute.Build(Ctrl, 2.f);
	TotalLen = TruckRoute.Length;

	// Zone table: scale the raw piece lengths to the composed route length (junction curvature makes them differ slightly).
	float RawSum = 0.f;
	for (const FWorldZonePiece& P : Pieces) { RawSum += (P.L1 - P.L0); }
	const float Scale = (RawSum > 1.f) ? (TotalLen / RawSum) : 1.f;
	float CursorComp = 0.f;
	for (int32 i = 0; i < Pieces.Num(); ++i)
	{
		const FWorldZonePiece& P = Pieces[i];
		const float PL = (P.L1 - P.L0) * Scale;
		FShanhaiActiveZone Z;
		Z.Kind = P.bCity ? TEXT("city") : TEXT("corridor");
		Z.Id = P.Id; Z.DistrictId = P.DistrictId; Z.District = P.District;
		Z.Key = Z.Kind + TEXT(":") + Z.Id + (P.DistrictId.IsEmpty() ? FString() : (TEXT(":") + P.DistrictId));
		Z.bReversed = P.bReversed;
		Z.LocalS0 = P.L0; Z.LocalS1 = P.L1;
		Z.S0 = CursorComp; Z.S1 = (i == Pieces.Num() - 1) ? TotalLen : (CursorComp + PL);
		Z.LocalOff = Z.S0;
		Z.bBuilt = false;
		WorldRt.Zones.Add(Z);
		CursorComp = Z.S1;
	}

	// POIs + landmarks (composite S, world pos) — each entry is owned by exactly one zone (by its local S).
	for (int32 zi = 0; zi < WorldRt.Zones.Num(); ++zi)
	{
		FShanhaiActiveZone& Z = WorldRt.Zones[zi];
		const bool bLast = (zi == WorldRt.Zones.Num() - 1) || (zi + 1 < WorldRt.Zones.Num() && WorldRt.Zones[zi + 1].Kind != Z.Kind);
		auto Owns = [&Z, bLast](float LS) { return LS >= Z.LocalS0 && (LS < Z.LocalS1 || (bLast && LS <= Z.LocalS1)); };
		auto LocalToComp = [&Z](float LS) { return Z.bReversed ? (Z.S0 + (Z.LocalS1 - LS)) : (Z.S0 + (LS - Z.LocalS0)); };
		if (Z.Kind == TEXT("city"))
		{
			const FShanhaiCityRecipe* C = ShanhaiWorld::FindCity(Z.Id);
			if (!C) { continue; }
			for (const FShanhaiStopDef& St : C->Stops)
			{
				if (!Owns(St.S)) { continue; }
				// stops hosted on a corridor (xa_linTong at 临潼) are emitted by the corridor zone below
				const bool bOnCorridor = (C->Id == TEXT("xian") && St.Id == TEXT("xa_linTong"));
				if (bOnCorridor) { continue; }
				FShanhaiWorldPoi P;
				P.Id = St.Id; P.Name = St.Name; P.Type = St.Type; P.CityId = C->Id; P.LandmarkSlug = St.LandmarkSlug;
				P.CompS = LocalToComp(St.S); P.Lat = St.Lat; P.Radius = St.Radius; P.bCorridor = false; P.Segment = zi;
				P.WorldPos = WorldPoiWorldPos(P.CompS, P.Lat);
				WorldRt.Pois.Add(P);
			}
			// M5: branch-loop POIs (separate category; not part of the 35 artery stops). Owner = zone holding both junctions.
			for (const FShanhaiBranchRoad& B : C->Branches)
			{
				if (B.StartS < Z.LocalS0 - 0.5f || B.EndS > Z.LocalS1 + 0.5f) { continue; }
				for (const FShanhaiStopDef& St : B.Stops)
				{
					FShanhaiWorldPoi P;
					P.Id = St.Id; P.Name = St.Name; P.Type = St.Type; P.CityId = C->Id; P.LandmarkSlug = St.LandmarkSlug;
					P.WorldPos = ShanhaiWorld::BranchPointWorld(B, St.S, St.Lat);
					P.WorldZ = ShanhaiWorld::BranchElevation(*C, B, St.S);
					P.CompS = LocalToComp(ShanhaiWorld::CityNearestS(*C, P.WorldPos.X, P.WorldPos.Y));
					P.Lat = St.Lat; P.Radius = St.Radius; P.bCorridor = false; P.Segment = zi;
					P.bBranch = true; P.BranchId = B.Id; P.BranchS = St.S;
					WorldRt.Pois.Add(P);
				}
			}
			for (const FShanhaiLandmarkDef& L : C->Landmarks)
			{
				if (L.S < 0.f || !Owns(L.S)) { continue; }
				FShanhaiWorldLandmark M;
				M.Slug = L.Slug; M.Name = L.Name; M.CityId = C->Id; M.CompS = LocalToComp(L.S); M.Lat = L.Lat; M.Radius = L.DiscoverRadius; M.bCorridor = false;
				M.WorldPos = WorldPoiWorldPos(M.CompS, M.Lat);
				M.bAssetPresent = !ShanhaiWorld::ResolveLandmarkGroup(L.CityFolder, L.Slug).IsEmpty();
				WorldRt.Landmarks.Add(M);
			}
		}
		else
		{
			const FShanhaiCorridorRecipe* K = ShanhaiWorld::FindCorridor(Z.Id);
			if (!K) { continue; }
			for (const FShanhaiStopDef& St : K->Stops)
			{
				if (!Owns(St.S)) { continue; }
				FShanhaiWorldPoi P;
				P.Id = St.Id; P.Name = St.Name; P.Type = St.Type; P.CityId = TEXT("corridor"); P.LandmarkSlug = St.LandmarkSlug;
				P.CompS = LocalToComp(St.S); P.Lat = St.Lat; P.Radius = St.Radius; P.bCorridor = true; P.Segment = zi; P.CorridorId = K->Id;
				P.WorldPos = WorldPoiWorldPos(P.CompS, P.Lat);
				WorldRt.Pois.Add(P);
			}
			for (const FShanhaiCorridorFeatureDef& F : K->Features)
			{
				if (F.Kind != TEXT("landmark") || F.LandmarkSlug.IsEmpty() || !Owns(F.S0)) { continue; }
				FShanhaiWorldLandmark M;
				M.Slug = F.LandmarkSlug; M.Name = F.Name; M.CityId = (K->ToCity == TEXT("xian") || K->FromCity == TEXT("xian")) ? TEXT("xian") : K->ToCity;
				M.CompS = LocalToComp(F.S0); M.Lat = F.Lat; M.Radius = 70.f; M.bCorridor = true; M.CorridorId = K->Id;
				M.WorldPos = WorldPoiWorldPos(M.CompS, M.Lat);
				M.bAssetPresent = !ShanhaiWorld::ResolveLandmarkGroup(F.CityFolder, F.LandmarkSlug).IsEmpty();
				WorldRt.Landmarks.Add(M);
			}
		}
	}

	// Start / Drop composite S.
	auto FindPoi = [this](const FString& Id) -> const FShanhaiWorldPoi*
	{
		for (const FShanhaiWorldPoi& P : WorldRt.Pois) { if (P.Id.Equals(Id, ESearchCase::IgnoreCase)) { return &P; } }
		return nullptr;
	};
	auto CompForCityLocal = [this](const FString& CityId, float LS) -> float
	{
		for (const FShanhaiActiveZone& Z : WorldRt.Zones)
		{
			if (Z.Kind == TEXT("city") && Z.Id.Equals(CityId, ESearchCase::IgnoreCase) && LS >= Z.LocalS0 - 0.01f && LS <= Z.LocalS1 + 0.01f)
			{
				return Z.bReversed ? (Z.S0 + (Z.LocalS1 - LS)) : (Z.S0 + (LS - Z.LocalS0));
			}
		}
		return -1.f;
	};
	WorldRt.DropCompS = TotalLen - 44.f;
	WorldRt.StartCompS = 24.f;
	if (SessionKind == TEXT("city"))
	{
		const FShanhaiCityRecipe* C = ShanhaiWorld::FindCity(FromCity);
		if (C)
		{
			const float S0c = CompForCityLocal(C->Id, FMath::Clamp(C->SpawnS, 4.f, 80.f));
			if (S0c >= 0.f) { WorldRt.StartCompS = S0c; }
			if (const FShanhaiWorldPoi* Dp = FindPoi(C->DropStopId); Dp && Dp->Lat > 0.f) { WorldRt.DropCompS = Dp->CompS; }
		}
	}
	else if (SessionKind == TEXT("corridor"))
	{
		WorldRt.StartCompS = 24.f;
		const FShanhaiCorridorRecipe* K = ShanhaiWorld::FindCorridor(CorridorId);
		if (K && K->Stops.Num() > 0)
		{
			const FShanhaiStopDef* Best = &K->Stops.Last();
			for (const FShanhaiStopDef& St : K->Stops) { if (St.Lat > 0.f) { Best = &St; } }
			if (const FShanhaiWorldPoi* Dp = FindPoi(Best->Id); Dp && Dp->Lat > 0.f) { WorldRt.DropCompS = Dp->CompS; }
		}
	}
	else
	{
		const FShanhaiCityRecipe* A = ShanhaiWorld::FindCity(FromCity);
		const FShanhaiCityRecipe* B = ShanhaiWorld::FindCity(ToCity);
		if (A)
		{
			const float S0c = CompForCityLocal(A->Id, FMath::Clamp(A->SpawnS, 4.f, 80.f));
			if (S0c >= 0.f) { WorldRt.StartCompS = S0c; }
		}
		if (B)
		{
			if (const FShanhaiWorldPoi* Dp = FindPoi(B->DropStopId); Dp && Dp->Lat > 0.f) { WorldRt.DropCompS = Dp->CompS; }
		}
	}

	UE_LOG(LogTemp, Display, TEXT("[World] route composed: kind=%s from=%s to=%s corridor=%s length=%.1fm ctrl=%d zones=%d | dropS=%.1f | pois=%d landmarks=%d"),
		*SessionKind, *WorldRt.CurrentCityId, *WorldRt.DestCityId, *WorldRt.CorridorId, TotalLen, Ctrl.Num(), WorldRt.Zones.Num(), WorldRt.DropCompS, WorldRt.Pois.Num(), WorldRt.Landmarks.Num());
	for (const FShanhaiActiveZone& Z : WorldRt.Zones)
	{
		UE_LOG(LogTemp, Display, TEXT("[World] zone key=%s S=[%.1f..%.1f] local=[%.1f..%.1f] reversed=%d"), *Z.Key, Z.S0, Z.S1, Z.LocalS0, Z.LocalS1, Z.bReversed ? 1 : 0);
	}
}

void AShanhaiGameMode::BuildWorldZone(int32 ZoneIdx)
{
	if (!WorldRt.Zones.IsValidIndex(ZoneIdx)) { return; }
	FShanhaiActiveZone& Z = WorldRt.Zones[ZoneIdx];
	if (Z.bBuilt) { return; }
	const double T0 = FPlatformTime::Seconds();
	FShanhaiWorldGen G;
	G.GM = this; G.Route = &TruckRoute; G.Zone = &Z;
	G.Off = Z.S0; G.Len = Z.LocalS1 - Z.LocalS0; G.LS0 = Z.LocalS0; G.LS1 = Z.LocalS1; G.bReversed = Z.bReversed;
	if (Z.Kind == TEXT("city"))
	{
		if (const FShanhaiCityRecipe* C = ShanhaiWorld::FindCity(Z.Id)) { G.FullLen = ShanhaiWorld::RoadLength(C->Roads[0]); G.BuildCity(*C); }
	}
	else
	{
		if (const FShanhaiCorridorRecipe* K = ShanhaiWorld::FindCorridor(Z.Id)) { G.FullLen = ShanhaiWorld::RoadLength(K->Roads[0]); G.BuildCorridor(*K); }
	}
	Z.bBuilt = true;
	Z.BuildMs = (float)((FPlatformTime::Seconds() - T0) * 1000.0);
	// accumulate per-city / per-corridor stats (auto-script assertions)
	// Stats are per session and counted ONCE per zone: teleporting away and back (or revisiting a district in a journey)
	// rebuilds the zone but must not double count buildings / landmarks / stops in the [World][Assert] line.
	if (!Z.bStatsCounted)
	{
		Z.bStatsCounted = true;
		FShanhaiWorldStats& St = WorldRt.Stats.FindOrAdd(Z.Id);
		++St.ZonesBuilt;
		St.PathBuildings += G.NumBuildings; St.Scanned += G.NumScanned; St.Towers += G.NumTowers;
		St.LandmarksPlaced += G.NumLandmarks; St.LandmarksMissing += G.NumLandmarksMissing;
		St.Stops += G.NumStops; St.People += G.NumPeople; St.Vehicles += G.NumVeh; St.Lights += G.Lights.Num(); St.HismInstances += G.NumInst; St.Signs += G.NumSigns;
		// M5 separate branch categories (not mixed into the XL-A artery budgets above)
		if (Z.Kind == TEXT("city"))
		{
			if (const FShanhaiCityRecipe* C = ShanhaiWorld::FindCity(Z.Id))
			{
				for (const FShanhaiBranchRoad& B : C->Branches)
				{
					if (B.StartS >= Z.LocalS0 - 0.5f && B.EndS <= Z.LocalS1 + 0.5f) { St.BranchRoads += 1; St.BranchKm += ShanhaiWorld::BranchLength(B) / 1000.f; }
				}
				for (const FShanhaiBranchRoad& B : C->Branches)
				{
					for (const FShanhaiStopDef& Stp : B.Stops) { if (B.StartS >= Z.LocalS0 - 0.5f && B.EndS <= Z.LocalS1 + 0.5f) { St.BranchPois += 1; } }
				}
			}
		}
		St.BranchSignals += G.NumBranchSignals; St.BranchStops += G.NumBranchStops; St.BranchBuildings += G.NumBranchBuildings;
		St.BranchTrees += G.NumBranchTrees; St.BranchPeople += G.NumBranchPeople; St.BranchVehicles += G.NumBranchVeh;
		St.LastBuildMs = Z.BuildMs; St.MaxBuildMs = FMath::Max(St.MaxBuildMs, Z.BuildMs); St.TotalBuildMs += Z.BuildMs;
	}
	UE_LOG(LogTemp, Display, TEXT("[World][Stream] BUILD %s S=[%.0f..%.0f] local=[%.0f..%.0f] in %.0f ms (activeZones=%d)"), *Z.Key, Z.S0, Z.S1, Z.LocalS0, Z.LocalS1, Z.BuildMs, CountBuiltWorldZones());
}

void AShanhaiGameMode::ClearWorldZone(int32 ZoneIdx)
{
	if (!WorldRt.Zones.IsValidIndex(ZoneIdx)) { return; }
	FShanhaiActiveZone& Z = WorldRt.Zones[ZoneIdx];
	if (!Z.bBuilt) { return; }
	// destroy children first, root last (Root was added as the first engine comp in Comps -> iterate reverse)
	for (int32 i = Z.Comps.Num() - 1; i >= 0; --i)
	{
		UActorComponent* C = Z.Comps[i];
		StageComps.Remove(C);
		if (IsValid(C)) { C->DestroyComponent(); }
	}
	Z.Comps.Reset();
	Z.bBuilt = false;
	Z.BuildMs = 0.f;
	UE_LOG(LogTemp, Display, TEXT("[World][Stream] UNLOAD %s S=[%.0f..%.0f] (activeZones=%d)"), *Z.Key, Z.S0, Z.S1, CountBuiltWorldZones());
}

int32 AShanhaiGameMode::CountBuiltWorldZones() const
{
	int32 N = 0;
	for (const FShanhaiActiveZone& Z : WorldRt.Zones) { if (Z.bBuilt) { ++N; } }
	return N;
}

void AShanhaiGameMode::UpdateWorldStreaming(float S, bool bForce)
{
	if (!bWorldMode || WorldRt.Zones.Num() == 0) { return; }
	// Hysteresis: pre-build a zone up to 320 m before its start; unload the zone we just left once we are 130 m past its end.
	// A pre-built zone ahead is never unloaded until the truck backs away past its pre-build window (otherwise it would
	// rebuild/unload on every streamer tick while the truck is still in the previous zone).
	const float Prebuild = 320.f, UnloadLag = 130.f;
	for (int32 i = 0; i < WorldRt.Zones.Num(); ++i)
	{
		const FShanhaiActiveZone& Z = WorldRt.Zones[i];
		const bool bWanted = (S >= Z.S0 - Prebuild) && (S <= Z.S1 + UnloadLag);
		if (!Z.bBuilt && bWanted) { BuildWorldZone(i); }
		else if (Z.bBuilt && (S > Z.S1 + UnloadLag || S < Z.S0 - Prebuild - 30.f)) { ClearWorldZone(i); }
	}
	if (bForce)
	{
		// make sure the zone containing S is built even if it is longer than the pre-build window
		const int32 Cur = WorldSegAt(S);
		if (Cur >= 0 && !WorldRt.Zones[Cur].bBuilt) { BuildWorldZone(Cur); }
	}
}

void AShanhaiGameMode::WorldPlaceTruck(float S, float Lat, float Speed)
{
	const float CS = FMath::Clamp(S, 2.f, FMath::Max(3.f, TruckRoute.Length - 4.f));
	const FShanhaiRouteFrame F = TruckRoute.FrameAt(CS);
	Truck.Pos = F.Pos + F.Right * Lat;
	Truck.Yaw = F.Yaw; Truck.TrailerYaw = F.Yaw;
	Truck.S = CS; Truck.Lateral = Lat; Truck.Speed = Speed; Truck.Steer = 0.f;
	WorldRt.NavRoadId.Reset(); WorldRt.NavRoadS = 0.f;
	Truck.Shake = 0.f; Truck.BodyRoll = 0.f; Truck.BodyPitch = 0.f; Truck.WheelSpin = 0.f;
	AutoThrottle = 0.f; AutoBrake = 0.f; AutoSteer = 0.f;
	bCamInit = false;
}

// ---- M5 elevation sampling (per-frame truck/camera + traffic helpers) ----
float AShanhaiGameMode::WorldElevationAtCompS(float CompS) const
{
	if (WorldRt.Zones.Num() == 0 || TruckRoute.Length < 1.f) { return 0.f; }
	const float CS = FMath::Clamp(CompS, 0.f, TruckRoute.Length);
	const int32 I = WorldSegAt(CS);
	if (!WorldRt.Zones.IsValidIndex(I)) { return 0.f; }
	const FShanhaiActiveZone& Z = WorldRt.Zones[I];
	const float LS = Z.bReversed ? (Z.LocalS1 - (CS - Z.S0)) : (Z.LocalS0 + (CS - Z.S0));
	if (Z.Kind == TEXT("city"))
	{
		if (const FShanhaiCityRecipe* C = ShanhaiWorld::FindCity(Z.Id)) { return ShanhaiWorld::CityElevation(*C, LS); }
	}
	else if (Z.Kind == TEXT("corridor"))
	{
		if (const FShanhaiCorridorRecipe* K = ShanhaiWorld::FindCorridor(Z.Id)) { return ShanhaiWorld::CorridorElevation(*K, LS); }
	}
	return 0.f;
}

float AShanhaiGameMode::WorldBranchElevationAt(const FString& BranchId, float BS) const
{
	const FShanhaiBranchRoad* B = ShanhaiWorld::FindBranch(BranchId);
	if (!B) { return 0.f; }
	for (const FShanhaiCityRecipe& C : ShanhaiWorld::Cities())
	{
		for (const FShanhaiBranchRoad& Br : C.Branches) { if (Br.Id == B->Id) { return ShanhaiWorld::BranchElevation(C, Br, BS); } }
	}
	return 0.f;
}

float AShanhaiGameMode::WorldElevationAtXY(float X, float Y) const
{
	if (!bWorldMode || WorldRt.Zones.Num() == 0) { return 0.f; }
	// Branch driving: the truck (and its chase/cockpit camera) are on the loop road — use the branch elevation profile.
	if (!WorldRt.NavRoadId.IsEmpty())
	{
		return WorldBranchElevationAt(WorldRt.NavRoadId, WorldRt.NavRoadS);
	}
	// Artery / corridor: nearest composed-route point -> zone -> elevation. Coarse scan + local refine keeps this cheap.
	const int32 N = TruckRoute.Pts.Num();
	if (N < 2) { return 0.f; }
	const FVector2D Q(X, Y);
	int32 Best = 0;
	float BestD = TNumericLimits<float>::Max();
	for (int32 i = 0; i < N; i += 4)
	{
		const float D = FVector2D::DistSquared(Q, TruckRoute.Pts[i]);
		if (D < BestD) { BestD = D; Best = i; }
	}
	const int32 Lo = FMath::Max(0, Best - 5), Hi = FMath::Min(N - 1, Best + 5);
	for (int32 i = Lo; i <= Hi; ++i)
	{
		const float D = FVector2D::DistSquared(Q, TruckRoute.Pts[i]);
		if (D < BestD) { BestD = D; Best = i; }
	}
	return WorldElevationAtCompS(TruckRoute.Arc[Best]);
}

void AShanhaiGameMode::WorldPlaceTruckOnBranch(const FString& BranchId, float BS, float Lat, float Speed)
{
	const FShanhaiBranchRoad* B = ShanhaiWorld::FindBranch(BranchId);
	if (!B) { return; }
	FShanhaiRoute BR;
	BR.Build(B->Control, 2.f);
	const float S = FMath::Clamp(BS, 2.f, FMath::Max(3.f, BR.Length - 4.f));
	const FShanhaiRouteFrame F = BR.FrameAt(S);
	WorldRt.NavRoadId = B->Id; WorldRt.NavRoadS = S;
	Truck.Pos = F.Pos + F.Right * Lat;
	Truck.Yaw = F.Yaw; Truck.TrailerYaw = F.Yaw;
	Truck.S = B->StartS; Truck.Lateral = 9.0f; Truck.Speed = Speed; Truck.Steer = 0.f;
	Truck.Shake = 0.f; Truck.BodyRoll = 0.f; Truck.BodyPitch = 0.f; Truck.WheelSpin = 0.f;
	AutoThrottle = 0.f; AutoBrake = 0.f; AutoSteer = 0.f;
	bCamInit = false;
	UpdateWorldStreaming(B->StartS, true);
}

void AShanhaiGameMode::EnterWorldMenu()
{
	// City-select main menu over a hero backdrop of 重庆 at night (full city zone = same builders as gameplay).
	bWorldMode = true; bWorldMenu = true;
	State = EShanhaiState::Menu;
	Mode = EShanhaiMode::Truck;
	View = EShanhaiView::Chase;
	bSeatMenu = false;
	bHighwayScene = false; bCoastalScene = false; bCityScene = true;
	bCamInit = false; MenuTime = 0.f; PlayTime = 0.f;
	ClearStage();
	if (MirrorPods) { MirrorPods->SetVisibility(false, true); }
	const FShanhaiCityRecipe* C = ShanhaiWorld::FindCity(TEXT("chongqing"));
	if (!C) { return; }
	ComposeWorldRoute(TEXT("city"), C->Id, C->Id, FString());
	NavDests = ShanhaiNav::ListDestinations();
	ClearNavigation();
	Ui.NavMapOpen = false; Ui.NavDestSel = 0; Ui.NavMapScroll = 0; Ui.NavMapCityFilter = -1;
	WorldDefaultWeather = 3; WorldWeatherOverride = 3; // night city backdrop
	BuildTruckWorld(); // dispatches to BuildWorldTruckAndTraffic because bWorldMode is set
	ResetTruckSim();
	Truck.StartS = 150.f; Truck.DropS = WorldRt.DropCompS;
	WorldPlaceTruck(150.f, 1.85f, 0.f);
	UpdateTruckVisuals(0.f);
	UpdateWorldStreaming(Truck.S, true);
	ApplyWorldMood();
	if (PC) { PC->bShowMouseCursor = true; }
	UE_LOG(LogTemp, Display, TEXT("[World] EnterWorldMenu: backdrop=%s built=%d"), *C->Id, CountBuiltWorldZones());
}

// Shared session setup used by EnterWorldCity / EnterWorldJourney / EnterWorldCorridor.
void AShanhaiGameMode::StartWorldSession(const FString& SessionKind, const FString& FromCity, const FString& ToCity, const FString& CorridorId, bool bMenuBackdrop)
{
	bWorldMode = true;
	Mode = EShanhaiMode::Truck;
	View = EShanhaiView::Chase;
	bCityScene = true; bHighwayScene = false; bCoastalScene = false;
	bSeatMenu = false; bCamInit = false; PlayTime = 0.f; ShakeAmt = 0.f;
	bAutoDrive = false;
	ClearStage();
	if (MirrorPods) { MirrorPods->SetVisibility(false, true); }
	WorldWeatherOverride = -1;
	ComposeWorldRoute(SessionKind, FromCity, ToCity, CorridorId);
	if (WorldRt.Zones.Num() == 0) { return; }
	NavDests = ShanhaiNav::ListDestinations();
	ClearNavigation();
	Ui.NavMapOpen = false; Ui.NavDestSel = 0; Ui.NavMapScroll = 0;

	// default weather per session (menu backdrop: night)
	if (SessionKind == TEXT("city")) { if (const FShanhaiCityRecipe* C = ShanhaiWorld::FindCity(FromCity)) { WorldDefaultWeather = C->DefaultWeather; } }
	else if (SessionKind == TEXT("corridor")) { if (const FShanhaiCorridorRecipe* K = ShanhaiWorld::FindCorridor(CorridorId)) { WorldDefaultWeather = K->DefaultWeather; } }
	else { WorldDefaultWeather = 0; }
	if (bMenuBackdrop) { WorldWeatherOverride = 3; }

	BuildTruckWorld();
	ResetTruckSim();
	Truck.StartS = WorldRt.StartCompS;
	Truck.DropS = WorldRt.DropCompS;
	WorldPlaceTruck(WorldRt.StartCompS, 1.85f, 0.f);
	UpdateWorldStreaming(Truck.S, true);
	if (bMenuBackdrop) { UpdateTruckVisuals(0.f); }
	ApplyWorldMood();
	if (PC) { PC->bShowMouseCursor = true; }
	HintOverride.Reset();
}

void AShanhaiGameMode::EnterWorldCity(const FString& CityId, bool bMenuBackdrop)
{
	const FShanhaiCityRecipe* C = ShanhaiWorld::FindCity(CityId);
	if (!C) { return; }
	for (int32 i = 0; i < ShanhaiWorld::Cities().Num(); ++i) { if (ShanhaiWorld::Cities()[i].Id == C->Id) { WorldVisitCity = i; WorldMenuSel = i; } }
	// Reuse an already-built city-only session (e.g. the menu backdrop of the same city): no rebuild, instant start.
	if (!bMenuBackdrop && bWorldMode && WorldRt.SessionKind == TEXT("city") && WorldRt.CurrentCityId.Equals(C->Id, ESearchCase::IgnoreCase)
		&& WorldRt.Zones.Num() >= 1 && WorldRt.Zones[0].bBuilt && TruckRoot)
	{
		State = EShanhaiState::Playing;
		Mode = EShanhaiMode::Truck;
		View = EShanhaiView::Chase;
		bSeatMenu = false; bCamInit = false; PlayTime = 0.f; ShakeAmt = 0.f;
		WorldWeatherOverride = -1; WorldDefaultWeather = C->DefaultWeather;
		ResetTruckSim();
		Truck.StartS = WorldRt.StartCompS; Truck.DropS = WorldRt.DropCompS;
		WorldPlaceTruck(WorldRt.StartCompS, 1.85f, 0.f);
		NavDests = ShanhaiNav::ListDestinations();
		ClearNavigation();
		Ui.NavMapOpen = false;
		ApplyWorldMood();
		ApplyWorldStartUi(C, nullptr, TEXT("city"));
		UE_LOG(LogTemp, Display, TEXT("[World] EnterWorldCity(%s): reused built backdrop (no rebuild)"), *C->Id);
		return;
	}
	State = EShanhaiState::Playing;
	StartWorldSession(TEXT("city"), C->Id, C->Id, FString(), bMenuBackdrop);
	if (!bMenuBackdrop)
	{
		ApplyWorldStartUi(C, nullptr, TEXT("city"));
	}
	UE_LOG(LogTemp, Display, TEXT("[World] EnterWorldCity(%s) state=%d"), *C->Id, (int32)State);
}

void AShanhaiGameMode::EnterWorldJourney(const FString& FromCity, const FString& ToCity)
{
	const FShanhaiCityRecipe* A = ShanhaiWorld::FindCity(FromCity);
	const FShanhaiCityRecipe* B = ShanhaiWorld::FindCity(ToCity);
	if (!A || !B) { return; }
	State = EShanhaiState::Playing;
	StartWorldSession(TEXT("journey"), A->Id, B->Id, FString(), false);
	ApplyWorldStartUi(A, B, TEXT("journey"));
	UE_LOG(LogTemp, Display, TEXT("[World] EnterWorldJourney(%s -> %s) route=%.0fm"), *A->Id, *B->Id, TruckRoute.Length);
}

void AShanhaiGameMode::EnterWorldCorridor(const FString& CorridorId)
{
	const FShanhaiCorridorRecipe* K = ShanhaiWorld::FindCorridor(CorridorId);
	if (!K) { return; }
	State = EShanhaiState::Playing;
	StartWorldSession(TEXT("corridor"), K->FromCity, K->ToCity, K->Id, false);
	ApplyWorldStartUi(ShanhaiWorld::FindCity(K->FromCity), ShanhaiWorld::FindCity(K->ToCity), TEXT("corridor"));
	UE_LOG(LogTemp, Display, TEXT("[World] EnterWorldCorridor(%s) route=%.0fm"), *K->Id, TruckRoute.Length);
}

void AShanhaiGameMode::ApplyWorldStartUi(const FShanhaiCityRecipe* A, const FShanhaiCityRecipe* B, const FString& Kind)
{
	const FShanhaiWorldPoi* Dp = nullptr;
	for (const FShanhaiWorldPoi& P : WorldRt.Pois) { if (FMath::Abs(P.CompS - WorldRt.DropCompS) < 0.5f) { Dp = &P; break; } }
	const float Km = FMath::Max(0.f, (WorldRt.DropCompS - WorldRt.StartCompS) / 1000.f);
	FString Sub;
	if (Kind == TEXT("journey") && A && B)
	{
		ShowToast(FString::Printf(TEXT("%s → %s · 连续世界出发"), *A->Name, *B->Name),
			FString::Printf(TEXT("%s → %s  ·  约 %.1f km  ·  途经 %s"), *A->Name, *B->Name, Km, WorldRt.CorridorId == TEXT("chongqing_xian") ? TEXT("渝陕高速") : TEXT("成渝高速")), Amber, 2.8f);
	}
	else if (Kind == TEXT("corridor"))
	{
		const FShanhaiCorridorRecipe* K = ShanhaiWorld::FindCorridor(WorldRt.CorridorId);
		ShowToast(K ? K->Name + TEXT(" · 城际走廊") : FString(TEXT("城际走廊")), FString::Printf(TEXT("%s  →  %s  ·  约 %.1f km"), A ? *A->Name : TEXT(""), B ? *B->Name : TEXT(""), Km), FLinearColor(0.38f, 0.82f, 0.90f), 3.0f);
	}
	else if (A)
	{
		ShowToast(FString::Printf(TEXT("%s · %s"), *A->Name, *A->Tagline), FString::Printf(TEXT("%s → %s  ·  约 %.1f km  ·  靠右行驶，沿途留意金色停靠位"), *A->Name, Dp ? *Dp->Name : TEXT("目的地"), Km), A->Accent, 3.0f);
	}
	(void)Sub;
}

// ---------------------------------------------------------------------------------------------------------------------
//  Tick helpers: streamer + visit/landmark/road discovery
// ---------------------------------------------------------------------------------------------------------------------
void AShanhaiGameMode::TickWorld(float Dt)
{
	if (!bWorldMode || WorldRt.Zones.Num() == 0) { return; }
	if (State != EShanhaiState::Playing) { return; }
	TickNavigation(Dt);
	WorldStreamClock += Dt;
	if (WorldStreamClock >= 0.12f)
	{
		WorldStreamClock = 0.f;
		UpdateWorldStreaming(Truck.S, false);
	}
	// current segment -> enter events
	const int32 Seg = WorldSegAt(Truck.S);
	if (Seg != WorldRt.CurrentSeg)
	{
		WorldRt.CurrentSeg = Seg;
		if (WorldRt.Zones.IsValidIndex(Seg))
		{
			const FShanhaiActiveZone& Z = WorldRt.Zones[Seg];
			UE_LOG(LogTemp, Display, TEXT("[World] player entered zone %s at S=%.1f"), *Z.Key, Truck.S);
			if (Z.Kind == TEXT("city"))
			{
				for (int32 ci = 0; ci < ShanhaiWorld::Cities().Num(); ++ci) { if (ShanhaiWorld::Cities()[ci].Id == Z.Id) { WorldVisitCity = ci; WorldMenuSel = ci; } }
				// visit / road discovery only when the CITY changes (district zones of one city share the visit + road id)
				if (WorldRt.LastVisitCity != Z.Id)
				{
					WorldRt.LastVisitCity = Z.Id;
					NotifyWorldEventVisit(Z.Id);
					const FShanhaiCityRecipe* C = ShanhaiWorld::FindCity(Z.Id);
					if (C) { NotifyWorldEventRoad(Z.Id, C->Roads[0].Id); }
				}
			}
		}
	}
	// M5 branch road discovery: driving onto a branch loop fires NotifyRoad(branch road id) once per road id.
	{
		const FString CurRoad = WorldRt.NavRoadId;
		if (!CurRoad.IsEmpty() && CurRoad != WorldRt.LastDiscoveryRoadId)
		{
			WorldRt.LastDiscoveryRoadId = CurRoad;
			for (const FShanhaiCityRecipe& CC : ShanhaiWorld::Cities())
			{
				for (const FShanhaiBranchRoad& BB : CC.Branches)
				{
					if (BB.Id == CurRoad)
					{
						NotifyWorldEventRoad(CC.Id, CurRoad);
						UE_LOG(LogTemp, Display, TEXT("[World] branch discovered: %s (%s) branchS=%.0f"), *CurRoad, *BB.Name, WorldRt.NavRoadS);
					}
				}
			}
		}
	}
	// landmarks: proximity discovery (2D world metres)
	const float PX = Truck.Pos.X, PY = Truck.Pos.Y;
	for (int32 i = 0; i < WorldRt.Landmarks.Num(); ++i)
	{
		FShanhaiWorldLandmark& M = WorldRt.Landmarks[i];
		if (!M.bDiscoverable || M.bDiscovered) { continue; }
		const float DX = PX - M.WorldPos.X, DY = PY - M.WorldPos.Y;
		if (DX * DX + DY * DY < M.Radius * M.Radius)
		{
			M.bDiscovered = true;
			NotifyWorldEventLandmark(M);
			UE_LOG(LogTemp, Display, TEXT("[World] landmark discovered: %s (%s)%s"), *M.Slug, *M.Name, M.bAssetPresent ? TEXT("") : TEXT(" [GLB pending]"));
		}
	}
	// stops: proximity discovery (soft; contracts also mark visits)
	for (int32 i = 0; i < WorldRt.Pois.Num(); ++i)
	{
		FShanhaiWorldPoi& P = WorldRt.Pois[i];
		if (P.bVisited) { continue; }
		const float DX = PX - P.WorldPos.X, DY = PY - P.WorldPos.Y;
		if (DX * DX + DY * DY < (P.Radius + 8.f) * (P.Radius + 8.f))
		{
			P.bVisited = true;
			NotifyWorldEventStop(P);
		}
	}
}

void AShanhaiGameMode::NotifyWorldEventVisit(const FString& CityId)
{
	TArray<FString> NewAch;
#if SHANHAI_WORLD_HAVE_CAREER_NOTIFY
	if (ShanhaiCareer::NotifyVisit(Career, CityId, &NewAch))
	{
		SaveCareer(TEXT("world_visit"));
		UE_LOG(LogTemp, Display, TEXT("[World] NotifyVisit(%s) -> new discovery"), *CityId);
	}
#endif
	if (NewAch.Num() > 0) { ShowToast(FString::Printf(TEXT("成就解锁 · %s"), *NewAch[0]), FString::Printf(TEXT("已到访 %s"), *CityId), Amber, 3.0f); }
}

void AShanhaiGameMode::NotifyWorldEventRoad(const FString& CityId, const FString& RoadId)
{
	TArray<FString> NewAch;
#if SHANHAI_WORLD_HAVE_CAREER_NOTIFY
	if (ShanhaiCareer::NotifyRoad(Career, CityId, RoadId, &NewAch))
	{
		SaveCareer(TEXT("world_road"));
		UE_LOG(LogTemp, Display, TEXT("[World] NotifyRoad(%s, %s) -> new discovery"), *CityId, *RoadId);
	}
#endif
	if (NewAch.Num() > 0) { ShowToast(FString::Printf(TEXT("成就解锁 · %s"), *NewAch[0]), TEXT("发现新道路"), Amber, 3.0f); }
}

void AShanhaiGameMode::NotifyWorldEventLandmark(const FShanhaiWorldLandmark& M)
{
	TArray<FString> NewAch;
	bool bNew = false;
#if SHANHAI_WORLD_HAVE_CAREER_NOTIFY
	bNew = ShanhaiCareer::NotifyLandmark(Career, M.Slug, &NewAch);
	if (bNew) { SaveCareer(TEXT("world_landmark")); }
#endif
	ShowToast(FString::Printf(TEXT("发现地标 · %s"), *M.Name), bNew ? FString(TEXT("已记入探索图鉴")) : FString(TEXT("城市地标")), FLinearColor(0.98f, 0.80f, 0.42f), 2.0f);
	if (NewAch.Num() > 0) { ShowToast(FString::Printf(TEXT("成就解锁 · %s"), *NewAch[0]), FString::Printf(TEXT("发现地标 · %s"), *M.Name), Amber, 2.6f); }
}

void AShanhaiGameMode::NotifyWorldEventStop(const FShanhaiWorldPoi& P)
{
	TArray<FString> NewAch;
	const FString CityId = P.bCorridor ? TEXT("corridor") : P.CityId;
#if SHANHAI_WORLD_HAVE_CAREER_NOTIFY
	if (ShanhaiCareer::NotifyStop(Career, CityId, P.Id, &NewAch))
	{
		SaveCareer(TEXT("world_stop"));
		UE_LOG(LogTemp, Display, TEXT("[World] NotifyStop(%s, %s) -> new discovery"), *CityId, *P.Id);
	}
#endif
	if (NewAch.Num() > 0) { ShowToast(FString::Printf(TEXT("成就解锁 · %s"), *NewAch[0]), FString::Printf(TEXT("到访 %s"), *P.Name), Amber, 3.0f); }
}

// =====================================================================================================================
//  M5 navigation session (ShanhaiNav): player-facing route state, HUD/map fields, deviation + reroute, exploration
// =====================================================================================================================
bool AShanhaiGameMode::NavigateToTargets(const TArray<FString>& Queries, bool bOptimizeOrder)
{
	if (Queries.Num() == 0) { return false; }
	ShanhaiNav::FPlanOptions Opt;
	Opt.bOptimizeOrder = false;
	TArray<FString> UseQueries = Queries;
	if (bOptimizeOrder && Queries.Num() > 1)
	{
		// Optimal visiting order (Held-Karp <=9 waypoints / 2-opt above) is solved from the current city hub; the actual route
		// still starts at the truck's current position (PlanRouteFromPos) using that fixed order.
		ShanhaiNav::FPlanOptions O0; O0.bOptimizeOrder = true;
		const FString Hub = FString::Printf(TEXT("city:%s"), *WorldRt.CurrentCityId);
		const ShanhaiNav::FRoute Ordered = ShanhaiNav::PlanRoute(Hub, Queries, O0);
		if (Ordered.bValid && Ordered.Targets.Num() == Queries.Num()) { UseQueries = Ordered.Targets; }
	}
	ShanhaiNav::FRoute R = ShanhaiNav::PlanRouteFromPos(Truck.Pos, Truck.Yaw, UseQueries, Opt);
	if (!R.bValid)
	{
		// fall back to planning from the current city's hub (e.g. called from the menu before a session is live)
		const FString Hub = FString::Printf(TEXT("city:%s"), *WorldRt.CurrentCityId);
		R = ShanhaiNav::PlanRoute(Hub, UseQueries, Opt);
	}
	if (!R.bValid)
	{
		ShowToast(TEXT("无法规划导航路线"), TEXT("目的地不在当前路网内"), Amber, 2.2f);
		return false;
	}
	NavRoute = MoveTemp(R);
	bNavActive = true;
	bNavArrived = false;
	NavGuide = ShanhaiNav::Guidance(NavRoute);
	NavRerouteEvents = 0;
	UE_LOG(LogTemp, Display, TEXT("[Nav] navigation started: targets=%d total=%.0fm time=%.0fs algo=%s dest=%s | next='%s' at %.0fm"),
		NavRoute.Targets.Num(), NavRoute.TotalM, NavRoute.TotalTimeSec, NavRoute.AlgoUsed == ShanhaiNav::EAlgo::AStar ? TEXT("A*") : TEXT("Dijkstra"), *NavRoute.DestName, *NavGuide.Text, NavGuide.NextDistM);
	ShowToast(FString::Printf(TEXT("导航已开始 · %s"), *NavRoute.DestName), FString::Printf(TEXT("全程 %.1f km · 约 %.0f 分钟 · 按路线行驶，偏离会自动重算"), NavRoute.TotalM / 1000.f, NavRoute.TotalTimeSec / 60.f), Amber, 2.8f);
	// refresh HUD fields immediately
	TickNavigation(0.f);
	return true;
}

bool AShanhaiGameMode::NavigateTo(const FString& Query, bool bVia)
{
	FString Id, Name;
	if (!ShanhaiNav::ResolveDestination(Query, Id, Name))
	{
		ShowToast(TEXT("未找到目的地"), Query, Amber, 2.0f);
		return false;
	}
	if (bVia && bNavActive && NavRoute.bValid && NavRoute.Targets.Num() > 0)
	{
		TArray<FString> Targets = NavRoute.Targets;
		Targets.AddUnique(Id);
		return NavigateToTargets(Targets, false);
	}
	TArray<FString> Targets;
	Targets.Add(Id);
	return NavigateToTargets(Targets, false);
}

void AShanhaiGameMode::ClearNavigation()
{
	bNavActive = false; bNavArrived = false;
	NavRoute = ShanhaiNav::FRoute();
	NavGuide = ShanhaiNav::FGuidance();
	NavRerouteEvents = 0;
	Ui.NavActive = false; Ui.NavGuideText.Reset(); Ui.NavGuideRoad.Reset(); Ui.NavDestName.Reset();
	Ui.NavNextDistM = Ui.NavRemainingM = Ui.NavRemainingTimeSec = 0.f; Ui.NavTargets.Reset(); Ui.NavTargetNames.Reset();
	UE_LOG(LogTemp, Display, TEXT("[Nav] navigation cleared"));
}

void AShanhaiGameMode::SelectNavDestination(int32 Idx)
{
	const TArray<ShanhaiNav::FDestination> List = ShanhaiNav::FilteredDestinations(NavDests, Ui.NavMapCityFilter);
	if (List.Num() == 0) { Ui.NavDestSel = 0; return; }
	Ui.NavDestSel = FMath::Clamp(Idx, 0, List.Num() - 1);
	NavDestSel = Ui.NavDestSel;
}

bool AShanhaiGameMode::ConfirmNavSelection()
{
	const TArray<ShanhaiNav::FDestination> List = ShanhaiNav::FilteredDestinations(NavDests, Ui.NavMapCityFilter);
	if (List.Num() == 0) { return false; }
	const int32 Sel = FMath::Clamp(Ui.NavDestSel, 0, List.Num() - 1);
	Ui.NavDestSel = Sel;
	const FString NodeId = List[Sel].NodeId;
	const bool bOk = NavigateTo(NodeId, false);
	if (bOk) { Ui.NavMapOpen = false; }
	return bOk;
}

void AShanhaiGameMode::TickNavigation(float Dt)
{
	if (!bWorldMode) { return; }
	// exploration overlay: every ~0.35 s flag graph edges within 32 m of the truck (covers the driven lane + adjacent)
	static float ExploreClock = 0.f;
	ExploreClock += Dt;
	if (ExploreClock >= 0.35f)
	{
		ExploreClock = 0.f;
		const int32 NewEdges = ShanhaiNav::MarkExplored(Truck.Pos, 32.f);
		if (NewEdges > 0)
		{
			UE_LOG(LogTemp, Display, TEXT("[Nav] exploration +%d edges -> %d/%d (%.2f/%.2f km)"), NewEdges, ShanhaiNav::ExploredEdgesFound(), ShanhaiNav::ExploredEdgesTotal(), ShanhaiNav::ExploredKmFound(), ShanhaiNav::ExploredKmTotal());
		}
	}
	if (bNavActive && NavRoute.bValid && State == EShanhaiState::Playing)
	{
		const bool bRerouted = ShanhaiNav::UpdateProgress(NavRoute, Truck.Pos, Dt);
		if (bRerouted)
		{
			++NavRerouteEvents;
			NavGuide = ShanhaiNav::Guidance(NavRoute);
			ShowToast(TEXT("已偏离导航路线 · 已重新规划"), NavGuide.Text, Amber, 2.4f);
			UE_LOG(LogTemp, Display, TEXT("[Nav] live reroute #%d -> %.0fm, next='%s' (%.0fm)"), NavRerouteEvents, NavRoute.TotalM, *NavGuide.Text, NavGuide.NextDistM);
		}
		else
		{
			NavGuide = ShanhaiNav::Guidance(NavRoute);
		}
		const bool bArrive = NavRoute.RemainingM < 14.f || NavGuide.bArrive && NavGuide.NextDistM < 6.f;
		if (bArrive && !bNavArrived && NavRoute.RemainingM < 14.f)
		{
			bNavArrived = true;
			ShowToast(FString::Printf(TEXT("已到达 · %s"), *NavRoute.DestName), TEXT("导航行程完成"), Amber, 2.6f);
			UE_LOG(LogTemp, Display, TEXT("[Nav] arrival: dest=%s total=%.0fm travelled=%.0fm reroutes=%d"), *NavRoute.DestName, NavRoute.TotalM, NavRoute.TravelledM, NavRerouteEvents);
		}
	}
	// ---- HUD / map fields (FShanhaiUi) ----
	Ui.NavActive = bNavActive;
	Ui.NavMapOpen = bNavMapOpen;
	Ui.NavOffRoute = NavRoute.bOffRoute;
	Ui.NavArrived = bNavArrived;
	Ui.NavGuideTurn = NavGuide.bValid ? (int32)NavGuide.Turn : 0;
	Ui.NavGuideText = NavGuide.bValid ? NavGuide.Text : FString();
	Ui.NavGuideRoad = NavGuide.bValid ? NavGuide.RoadName : FString();
	Ui.NavDestName = NavGuide.bValid ? NavGuide.DestName : FString();
	Ui.NavNextDistM = NavGuide.bValid ? NavGuide.NextDistM : 0.f;
	Ui.NavRemainingM = NavGuide.bValid ? NavGuide.RemainingM : 0.f;
	Ui.NavRemainingTimeSec = NavGuide.bValid ? NavGuide.RemainingTimeSec : 0.f;
	Ui.NavReroutes = NavRerouteEvents;
	Ui.NavTargets = NavRoute.bValid ? NavRoute.Targets : TArray<FString>();
	Ui.NavTargetNames = NavRoute.bValid ? NavRoute.TargetNames : TArray<FString>();
}
