// Copyright (c) 2026 Shanhai Between. All Rights Reserved.
// M2.3 山海城 — procedural urban district: flat city terrain, broad four-lane boulevard, mixed-use shop-house blocks,
// glass office tower, 山海城 city gate, central intersection (zebra crossings + signals), riverside promenade and
// skyline, 山海城中心仓 (start) → 滨江生鲜门店 / 城配月台 (delivery bay).
// Everything is vertex-coloured procedural geometry merged into a handful of UProceduralMeshComponents
// (M_VertexPaint / M_CityGlow / M_CitySigns / M_Road / M_RoadLine / M_Concrete / M_Grass / M_Water / M_Gold).

#include "ShanhaiGameMode.h"
#include "ShanhaiAssets.h"
#include "ShanhaiMesh.h"
#include "ShanhaiVehicles.h"
#include "ShanhaiBuildings.h"
#include "ShanhaiCitySigns.generated.inl"

#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInterface.h"
#include "ProceduralMeshComponent.h"

namespace
{
	// ---------------------------------------------------------------- palette (linear vertex colours)
	const FLinearColor C_Cream(0.78f, 0.70f, 0.56f);
	const FLinearColor C_WarmWhite(0.84f, 0.81f, 0.73f);
	const FLinearColor C_Sand(0.66f, 0.55f, 0.38f);
	const FLinearColor C_Ochre(0.70f, 0.48f, 0.23f);
	const FLinearColor C_Terracotta(0.56f, 0.25f, 0.15f);
	const FLinearColor C_Brick(0.40f, 0.15f, 0.10f);
	const FLinearColor C_DustyRose(0.60f, 0.37f, 0.31f);
	const FLinearColor C_TealGrey(0.20f, 0.33f, 0.34f);
	const FLinearColor C_SlateBlue(0.14f, 0.20f, 0.28f);
	const FLinearColor C_Navy(0.035f, 0.075f, 0.14f);
	const FLinearColor C_SteelBlue(0.10f, 0.17f, 0.26f);
	const FLinearColor C_Olive(0.30f, 0.33f, 0.24f);
	const FLinearColor C_WarmGrey(0.44f, 0.42f, 0.38f);
	const FLinearColor C_DarkTrim(0.04f, 0.045f, 0.055f);
	const FLinearColor C_WhiteTrim(0.86f, 0.83f, 0.76f);
	const FLinearColor C_Orange(1.0f, 0.34f, 0.085f);
	const FLinearColor C_GreenDeep(0.02f, 0.115f, 0.075f);
	const FLinearColor C_Gold(0.83f, 0.58f, 0.22f);
	const FLinearColor C_RoofDark(0.075f, 0.085f, 0.10f);
	const FLinearColor C_Stone(0.52f, 0.50f, 0.46f);
	const FLinearColor C_YellowLine(0.95f, 0.64f, 0.08f);
	const FLinearColor C_Wood(0.24f, 0.15f, 0.08f);
	const FLinearColor C_WoodDark(0.11f, 0.07f, 0.045f);
	const FLinearColor C_Hedge(0.05f, 0.20f, 0.075f);
	const FLinearColor C_Planter(0.30f, 0.28f, 0.25f);
	const FLinearColor C_Pole(0.13f, 0.145f, 0.17f);
	const FLinearColor C_PoleLight(0.38f, 0.40f, 0.43f);

	// ---------------------------------------------------------------- glow colours (unlit M_CityGlow)
	const FLinearColor G_WarmA(1.0f, 0.64f, 0.30f);
	const FLinearColor G_WarmB(0.94f, 0.52f, 0.20f);
	const FLinearColor G_WarmC(1.0f, 0.78f, 0.46f);
	const FLinearColor G_CoolA(0.60f, 0.74f, 0.88f);
	const FLinearColor G_CoolB(0.36f, 0.52f, 0.70f);
	const FLinearColor G_Glass(0.022f, 0.036f, 0.055f);
	const FLinearColor G_GlassB(0.035f, 0.066f, 0.105f);
	const FLinearColor G_GlassT(0.028f, 0.085f, 0.095f);
	const FLinearColor G_GlassWarm(0.15f, 0.10f, 0.055f);
	const FLinearColor G_Red(1.0f, 0.09f, 0.045f);
	const FLinearColor G_RedDim(0.16f, 0.018f, 0.010f);
	const FLinearColor G_Amber(1.0f, 0.52f, 0.09f);
	const FLinearColor G_AmberDim(0.13f, 0.065f, 0.01f);
	const FLinearColor G_Green(0.10f, 0.95f, 0.36f);
	const FLinearColor G_GreenDim(0.015f, 0.09f, 0.035f);
	const FLinearColor G_LampWarm(1.0f, 0.80f, 0.52f);
	const FLinearColor G_LampCool(0.80f, 0.88f, 1.0f);
	const FLinearColor G_Lantern(1.0f, 0.20f, 0.06f);
	const FLinearColor G_Head(1.0f, 0.90f, 0.68f);
	const FLinearColor G_Tail(0.95f, 0.07f, 0.035f);
	const FLinearColor G_NeonPink(1.0f, 0.20f, 0.44f);
	const FLinearColor G_NeonCyan(0.12f, 0.82f, 0.95f);
	const FLinearColor G_SkyReflect(0.20f, 0.17f, 0.16f);
	const FLinearColor G_SkyReflectCool(0.10f, 0.15f, 0.21f);

	// ---------------------------------------------------------------- layout constants (metres, route space)
	const float RoadHalf = 8.6f;
	const float WalkOuter = 13.6f;
	const float GateS = 106.f;
	const float CrossS = 438.f;       // intersection centre
	const float CrossHalf = 6.f;      // cross-street roadway half width
	const float CrossGap0 = 420.f;    // building gap around the intersection
	const float CrossGap1 = 456.f;
	const float GateGap0 = 96.f;      // no street trees / lamps around the gate
	const float GateGap1 = 117.f;

	inline FLinearColor PickWarm(FRandomStream& R)
	{
		const float T = R.FRand();
		return T < 0.5f ? G_WarmA : (T < 0.82f ? G_WarmB : G_WarmC);
	}
	inline FLinearColor PickGlass(FRandomStream& R)
	{
		const float T = R.FRand();
		return T < 0.5f ? G_Glass : (T < 0.82f ? G_GlassB : G_GlassT);
	}

	struct FLot
	{
		float S0 = 0.f, S1 = 0.f;
		int32 Floors = 5;
		float Fl = 13.8f, Depth = 16.f;
		FLinearColor Body, Trim, Accent;
		int32 Style = 0;           // 0 shop-house / 1 modern bands / 2 brick / 3 glazed office
		int32 SignA = -1, SignB = -1, Blade = -1;
		uint32 Seed = 1;
	};

	FLot MkLot(float S0, float S1, int32 Floors, float Fl, FLinearColor Body, FLinearColor Trim, FLinearColor Accent, int32 Style, int32 SignA, int32 SignB, int32 Blade, uint32 Seed)
	{
		FLot L; L.S0 = S0; L.S1 = S1; L.Floors = Floors; L.Fl = Fl; L.Depth = 16.f; L.Body = Body; L.Trim = Trim; L.Accent = Accent;
		L.Style = Style; L.SignA = SignA; L.SignB = SignB; L.Blade = Blade; L.Seed = Seed; return L;
	}

	struct FCityGeo
	{
		const FShanhaiRoute* Route = nullptr;
		float L = 0.f;
		float DropS = 0.f;
		FRandomStream Rnd;
		FShanhaiMeshBuf Paint, Glow, Signs, RoadB, LineB, Conc, GrassB, WaterB, GoldB;
		TArray<FTransform> TreeCamphor, TreeGinkgo, TreeMaple, TreeWillow, Shrubs;
		TArray<FVector> ExtraLights;
		TArray<FLinearColor> LightCols;
		TArray<float> LightPower;
		TArray<float> LightRadii;

		// M3.2 real CC0 PBR vehicles (mint.gg): kerb-side parked cars, the city bus at the stop and the cold-chain
		// delivery van at the hub dock are collected here and spawned as StaticMeshComponents in BuildCityDistrict.
		struct FVehPlace { FString Key; FTransform Xf; };
		TArray<FVehPlace> Vehicles;
		void AddVehicle(const TCHAR* Key, float S, float Lat, float RoadZ, float ExtraYaw)
		{
			const ShanhaiVehicles::FSpec* Sp = ShanhaiVehicles::FindSpec(Key);
			if (!Sp) { return; }
			const FShanhaiRouteFrame F = Fr(S);
			const FVector2D P = F.Pos + F.Right * Lat;
			const FVector Sc = ShanhaiVehicles::ScaleFor(*Sp);
			const float Drop = ShanhaiVehicles::BottomDropM(*Sp, Sc);
			FVehPlace V;
			V.Key = Key;
			// bottom of the tyres on the road surface (+5 mm contact margin); nose along the lane (ExtraYaw = PI for the left kerb)
			V.Xf = FTransform(FQuat(FVector(0, 0, 1), F.Yaw + ExtraYaw + Sp->YawOff),
				FVector(P.X * 100.f, P.Y * 100.f, (RoadZ + Drop + 0.005f) * 100.f), Sc);
			Vehicles.Add(V);
		}

		// M3.2 real CC0 PBR buildings (mint.gg): street-front lots and skyline towers are collected here and spawned as
		// StaticMeshComponents in BuildCityDistrict (catalogue + raw bbox extents: ShanhaiBuildings.h).
		struct FBuildingPlace { FString Key; FTransform Xf; bool bShadow; };
		TArray<FBuildingPlace> Buildings;
		void AddBuilding(const TCHAR* Slug, float SMid, float LatC, float ZBottom, float Height, float Scale, float ExtraYawRad, bool bShadow)
		{
			FBuildingPlace B;
			B.Key = FString(TEXT("bld/")) + Slug;
			B.Xf = FTransform(FQuat(FVector(0, 0, 1), Fr(SMid).Yaw + ExtraYawRad), At(SMid, LatC, ZBottom + Height * 0.5f), FVector(Scale));
			B.bShadow = bShadow;
			Buildings.Add(B);
		}

		// Fab / Quixel Megascans scanned street houses (山海城老街): assembled from real scans by tools/blender/scanned.
		// Catalogue + window layout for the night glow: ShanhaiBuildings.h (namespace ShanhaiScanned). Mesh origin = wall
		// footprint centre, bottom at z = 0, so the transform sits at ZBottom = 0 (no bbox-centre offset).
		struct FScannedPlace { FString Key; FTransform Xf; int32 SpecIdx; float S; float LatAbs; int32 Side; };
		TArray<FScannedPlace> Scanned;
		void AddScannedBuilding(int32 SpecIdx, float SMid, int32 Side, float Fl);

		// M3.2 street life: real CC0 PBR pedestrians (mint.gg) and Poly Haven photoscan street props. Filled by
		// BuildStreetLife() and spawned as StaticMeshComponents in BuildCityDistrict (see the block above BackTower).
		struct FPersonPlace { FString Key; FTransform Xf; bool bShadow; };
		TArray<FPersonPlace> People;
		struct FPropPlace { FString Key; FTransform Xf; bool bShadow; FString Skip; };
		TArray<FPropPlace> Props;
		void AddPerson(const TCHAR* Slug, float S, float Lat, float GroundZ, float TargetH, float FaceDS, float FaceDL, bool bShadow = true);
		void AddProp(const TCHAR* Slug, float S, float Lat, float GroundZ, float YawOff, bool bShadow = true);

		FCityGeo() : Rnd(20261221) {}

		// ---------------- route-space helpers (S beyond [0,L] is extrapolated along the end tangent)
		FShanhaiRouteFrame Fr(float S) const
		{
			if (S >= 0.f && S <= L) return Route->FrameAt(S);
			FShanhaiRouteFrame F = Route->FrameAt(S < 0.f ? 0.f : L);
			const float D = S < 0.f ? S : (S - L);
			F.Pos += F.Tangent * D;
			return F;
		}
		FVector At(float S, float Lat, float Z) const
		{
			const FShanhaiRouteFrame F = Fr(S);
			const FVector2D P = F.Pos + F.Right * Lat;
			return FVector(P.X * 100.f, P.Y * 100.f, Z * 100.f);
		}
		float NearBank(float S) const
		{
			// River embankment line (lat): sweeps out to -45 m around the 滨江码头 plaza (S 540..584).
			if (S <= 540.f || S >= 584.f) return -20.f;
			const float T = (S - 540.f) / 44.f;
			return -20.f - 25.f * FMath::Sin(T * PI);
		}

		// ---------------- primitives
		void Box(FShanhaiMeshBuf& B, float S, float Lat, float Zc, float HA, float HC, float HZ, const FLinearColor& Col, float Tile = 2.f)
		{
			const FShanhaiRouteFrame F = Fr(S);
			const FVector2D P = F.Pos + F.Right * Lat;
			B.AddBox(FTransform(FQuat(FVector(0, 0, 1), F.Yaw), FVector(P.X * 100.f, P.Y * 100.f, Zc * 100.f)), FVector(HC * 100.f, HA * 100.f, HZ * 100.f), Col, Tile);
		}
		// A vertical rectangle on the facade plane at |lat| = LatAbs facing the road (Side +1 right / -1 left).
		void Face(FShanhaiMeshBuf& B, float S0, float S1, int32 Side, float LatAbs, float Z0, float Z1, const FLinearColor& Col)
		{
			const float U0 = S0 / 4.f, U1 = S1 / 4.f, V0 = Z0 / 4.f, V1 = Z1 / 4.f;
			if (Side > 0)
				B.AddQuad(At(S0, LatAbs, Z0), At(S1, LatAbs, Z0), At(S1, LatAbs, Z1), At(S0, LatAbs, Z1), FVector2D(U1, V1), FVector2D(U0, V1), FVector2D(U0, V0), FVector2D(U1, V0), Col);
			else
				B.AddQuad(At(S1, -LatAbs, Z0), At(S0, -LatAbs, Z0), At(S0, -LatAbs, Z1), At(S1, -LatAbs, Z1), FVector2D(U1, V1), FVector2D(U0, V1), FVector2D(U0, V0), FVector2D(U1, V0), Col);
		}
		// Horizontal quad at height Z (normal +Z). UV tiles by TileM metres.
		void Up(FShanhaiMeshBuf& B, float S0, float S1, float L0, float L1, float Z, const FLinearColor& Col, float Tile = 6.f)
		{
			B.AddQuad(At(S0, L0, Z), At(S1, L0, Z), At(S1, L1, Z), At(S0, L1, Z),
				FVector2D(L0 / Tile, S0 / Tile), FVector2D(L0 / Tile, S1 / Tile), FVector2D(L1 / Tile, S1 / Tile), FVector2D(L1 / Tile, S0 / Tile), Col);
		}
		// Sign atlas quad on a facade: SMid = centre along route, Width metres, ZBottom metres. Text reads left→right from the road.
		void SignFacade(int32 Id, float SMid, float Width, int32 Side, float LatAbs, float ZBottom)
		{
			const FCitySignDef& SD = GCitySignDefs[Id];
			const float H = Width / SD.Aspect;
			float SL, SR;
			if (Side > 0) { SL = SMid + Width * 0.5f; SR = SMid - Width * 0.5f; }
			else { SL = SMid - Width * 0.5f; SR = SMid + Width * 0.5f; }
			const FVector BL = At(SL, Side * LatAbs, ZBottom), BR = At(SR, Side * LatAbs, ZBottom);
			const FVector TL = At(SL, Side * LatAbs, ZBottom + H), TR = At(SR, Side * LatAbs, ZBottom + H);
			Signs.AddQuad(BR, BL, TL, TR, FVector2D(SD.U1, SD.V1), FVector2D(SD.U0, SD.V1), FVector2D(SD.U0, SD.V0), FVector2D(SD.U1, SD.V0), FLinearColor::White);
		}
		// Sign fitted into a fascia band: max height 1.14 m, centred on Zc, width clamped to MaxWidth.
		void SignFit(int32 Id, float SMid, float MaxWidth, float Zc, int32 Side, float LatAbs)
		{
			const FCitySignDef& SD = GCitySignDefs[Id];
			float H = 1.14f, W = H * SD.Aspect;
			if (W > MaxWidth) { W = MaxWidth; H = W / SD.Aspect; }
			SignFacade(Id, SMid, W, Side, LatAbs, Zc - H * 0.5f);
		}
		// Sign on a plane perpendicular to the route at S; bFront=true faces the approaching driver (-Tangent), false faces +Tangent.
		void SignFront(int32 Id, float S, float Lat0, float Lat1, float ZBottom, bool bFront = true)
		{
			const FCitySignDef& SD = GCitySignDefs[Id];
			const float H = (Lat1 - Lat0) / SD.Aspect;
			FVector BL, BR, TL, TR;
			if (bFront) { BL = At(S, Lat0, ZBottom); BR = At(S, Lat1, ZBottom); TL = At(S, Lat0, ZBottom + H); TR = At(S, Lat1, ZBottom + H); }
			else { BL = At(S, Lat1, ZBottom); BR = At(S, Lat0, ZBottom); TL = At(S, Lat1, ZBottom + H); TR = At(S, Lat0, ZBottom + H); }
			Signs.AddQuad(BR, BL, TL, TR, FVector2D(SD.U1, SD.V1), FVector2D(SD.U0, SD.V1), FVector2D(SD.U0, SD.V0), FVector2D(SD.U1, SD.V0), FLinearColor::White);
		}
		// Flat glow quad perpendicular to the route (traffic-light lenses, windscreens ...).
		void GlowFront(float S, float Lat0, float Lat1, float Z0, float Z1, const FLinearColor& Col, bool bFront = true)
		{
			if (bFront) Glow.AddQuad(At(S, Lat1, Z0), At(S, Lat0, Z0), At(S, Lat0, Z1), At(S, Lat1, Z1), FVector2D(1, 1), FVector2D(0, 1), FVector2D(0, 0), FVector2D(1, 0), Col);
			else Glow.AddQuad(At(S, Lat0, Z0), At(S, Lat1, Z0), At(S, Lat1, Z1), At(S, Lat0, Z1), FVector2D(1, 1), FVector2D(0, 1), FVector2D(0, 0), FVector2D(1, 0), Col);
		}
		// Flat glow quad parallel to the route (on a facade), facing the road.
		void GlowFace(float S0, float S1, int32 Side, float LatAbs, float Z0, float Z1, const FLinearColor& Col) { Face(Glow, S0, S1, Side, LatAbs, Z0, Z1, Col); }

		void AddLampLight(float S, float Lat, float Z, const FLinearColor& Col, float Power, float Radius)
		{
			ExtraLights.Add(At(S, Lat, Z));
			LightCols.Add(Col);
			LightPower.Add(Power);
			LightRadii.Add(Radius);
		}

		// ---------------- content builders (defined below)
		void BuildGroundAndRoads();
		void BuildGate();
		void BuildStartHub();
		void Midrise(int32 Side, const FLot& D);
		void PlaceStreetBuilding(int32 Side, float SA, float SB, float Fl, float TargetH, int32 SpecIdx, float& OutS0, float& OutS1, float& OutD, float& OutH, float& OutLatAbs);
		void DressFacade(int32 Side, float S0, float S1, float H, float LatAbs, uint32 Seed);
		void DressScannedFacade(int32 Side, float S0, float S1, int32 SpecIdx, float Fl, uint32 Seed);
		void ShopSignBoard(int32 Id, float SMid, float MaxW, float Zc, int32 Side, float LatAbs, float MaxH = 1.16f);
		void BladeSign(int32 Id, float BS, int32 Side, float Fl, float BaseZ = 4.70f);
		void BackTower(int32 Side, float S0, float S1, float Fl, float Depth, float H, const FLinearColor& Frame, const FLinearColor& Accent, uint32 Seed, bool bBeacon, bool bFar);
		void DressTowerSide();
		void BuildLots();
		void DressCornerWall(float Sw, int32 Side, float Fl, float Depth, float Floors, const FLinearColor& Body, const FLinearColor& Trim, const FLinearColor& Accent, int32 AdId, float AdZ, int32 ShopSign, uint32 Seed);
		void BuildPlaza();
		void BuildOfficeTower();
		void BuildIntersection();
		void BuildRiverside();
		void BuildMarket();
		void BuildFurniture();
		void BuildStreetLife();
		void BuildSkyline();
		void BuildBayRing();
		void BuildAll();
	};

	// =====================================================================================================================
	//  GROUND, BOULEVARD, SIDEWALKS, MARKINGS
	// =====================================================================================================================
	void FCityGeo::BuildGroundAndRoads()
	{
		const float SEnd = L + 80.f;
		// ----- grass base (two strips so the river cut on the left stays open beyond the embankment sweep)
		for (float S = -46.f; S < SEnd; S += 14.f)
		{
			const float E = FMath::Min(S + 14.f, SEnd);
			Up(GrassB, S, E, -8.8f, 250.f, -0.045f, FLinearColor::White, 9.f);
			if (S < 542.f)
			{
				const float E2 = FMath::Min(E, 542.f);
				if (E2 > S) Up(GrassB, S, E2, -270.f, -8.8f, -0.045f, FLinearColor::White, 9.f);
			}
		}

		// ----- main boulevard asphalt (z = 0), 4 lanes + kerb-side parking lane each way
		for (float S = -44.f; S < SEnd; S += 6.f)
		{
			const float E = FMath::Min(S + 6.f, SEnd);
			for (int32 c = 0; c < 4; ++c)
			{
				const float L0 = -RoadHalf + (2.f * RoadHalf) * c / 4.f, L1 = -RoadHalf + (2.f * RoadHalf) * (c + 1) / 4.f;
				Up(RoadB, S, E, L0, L1, 0.f, FLinearColor::White, 6.f);
			}
		}
		// ----- cross street asphalt (S 432..444), reaching to lat ±84 both ways; z slightly above to avoid z-fight
		{
			const float A = CrossS - CrossHalf, B = CrossS + CrossHalf;
			for (int32 side = -1; side <= 1; side += 2)
			{
				const float L0 = side > 0 ? RoadHalf : -84.f, L1 = side > 0 ? 84.f : -RoadHalf;
				for (float Lp = L0; Lp < L1 - 0.01f; Lp += 8.f)
				{
					const float E = FMath::Min(Lp + 8.f, L1);
					RoadB.AddQuad(At(A, Lp, 0.006f), At(A, E, 0.006f), At(B, E, 0.006f), At(B, Lp, 0.006f),
						FVector2D(Lp / 6.f, A / 6.f), FVector2D(E / 6.f, A / 6.f), FVector2D(E / 6.f, B / 6.f), FVector2D(Lp / 6.f, B / 6.f), FLinearColor::White);
				}
			}
		}

		// ----- sidewalks + kerbs (concrete). Right side is continuous; left side gives way to the river promenade after S=540.
		auto Walk = [&](int32 Side, float Sa, float Sb)
		{
			for (float S = Sa; S < Sb - 0.01f; S += 7.5f)
			{
				const float E = FMath::Min(S + 7.5f, Sb), M = 0.5f * (S + E), HL = 0.5f * (E - S) + 0.035f;
				Box(Conc, M, Side * 11.25f, 0.085f, HL, 2.36f, 0.085f, FLinearColor::White, 1.8f);
				Box(Conc, M, Side * 8.79f, 0.105f, HL, 0.23f, 0.105f, FLinearColor(0.88f, 0.86f, 0.82f), 1.2f);
			}
		};
		Walk(+1, -40.f, CrossGap0);
		Walk(+1, CrossGap1, SEnd);
		Walk(-1, -40.f, 540.f);
		Walk(-1, 584.f, SEnd);

		// ----- cross-street corner sidewalks + kerbs (S 420..432 / 444..456, lat 8.9..84)
		for (int32 side = -1; side <= 1; side += 2)
		{
			for (int32 k = 0; k < 2; ++k)
			{
				const float SA = k == 0 ? CrossGap0 : CrossS + CrossHalf;
				const float SB = k == 0 ? CrossS - CrossHalf : CrossGap1;
				const float SC = 0.5f * (SA + SB), HA = 0.5f * (SB - SA);
				const float LC = side * (9.0f + 0.5f * (84.f - 9.0f));
				Box(Conc, SC, LC, 0.085f, HA, 0.5f * (84.f - 9.0f), 0.085f, FLinearColor::White, 1.8f);
				const float SK = k == 0 ? CrossS - CrossHalf - 0.22f : CrossS + CrossHalf + 0.22f;
				Box(Conc, SK, LC, 0.105f, 0.22f, 0.5f * (84.f - 9.0f), 0.105f, FLinearColor(0.88f, 0.86f, 0.82f), 1.2f);
			}
		}

		// ----- lane paint. Double yellow centre, dashed lane dividers, parking-lane edge line.
		auto DashS = [&](float Lat, float HalfW, float S0, float S1, float Dash, float Gap, float Z, FShanhaiMeshBuf& B, const FLinearColor& Col)
		{
			for (float S = S0; S < S1; S += Dash + Gap)
			{
				const float E = FMath::Min(S + Dash, S1);
				Up(B, S, E, Lat - HalfW, Lat + HalfW, Z, Col, 2.f);
			}
		};
		auto SolidLat = [&](float Lat, float HalfW, float S0, float S1, float Z, FShanhaiMeshBuf& B, const FLinearColor& Col)
		{
			for (float S = S0; S < S1; S += 8.f)
			{
				const float E = FMath::Min(S + 8.f, S1);
				Up(B, S, E, Lat - HalfW, Lat + HalfW, Z, Col, 2.f);
			}
		};
		const float StopA = CrossS - CrossHalf - 9.f;
		const float StopB = CrossS + CrossHalf + 9.f;
		for (int32 seg = 0; seg < 2; ++seg)
		{
			const float A = seg == 0 ? -40.f : StopB, B = seg == 0 ? StopA : SEnd;
			SolidLat(0.20f, 0.065f, A, B, 0.028f, Paint, C_YellowLine);
			SolidLat(-0.20f, 0.065f, A, B, 0.028f, Paint, C_YellowLine);
			DashS(3.32f, 0.065f, A, B, 4.0f, 6.0f, 0.024f, LineB, FLinearColor::White);
			DashS(-3.32f, 0.065f, A, B, 4.0f, 6.0f, 0.024f, LineB, FLinearColor::White);
			SolidLat(6.45f, 0.055f, A, B, 0.024f, LineB, FLinearColor::White);
			SolidLat(-6.45f, 0.055f, A, B, 0.024f, LineB, FLinearColor::White);
		}
		// parking bay ticks (right side S 72..282, left side S 42..254)
		for (float S = 72.f; S < 282.f; S += 7.5f) Up(LineB, S - 0.05f, S + 0.05f, 6.55f, 8.38f, 0.024f, FLinearColor::White);
		for (float S = 42.f; S < 254.f; S += 7.5f) Up(LineB, S - 0.05f, S + 0.05f, -8.38f, -6.55f, 0.024f, FLinearColor::White);
		// bus-stop box (right, S 286..306): yellow kerbside hatch line
		Up(Paint, 287.f, 305.f, 6.50f, 6.60f, 0.028f, C_YellowLine);
		for (float S = 289.f; S < 304.f; S += 2.4f) Up(Paint, S, S + 1.2f, 6.62f, 6.78f, 0.027f, C_YellowLine);

		// ----- zebra crossings on both sides of the intersection + stop lines
		auto Zebra = [&](float SA)
		{
			for (int32 i = 0; i < 5; ++i)
			{
				const float Z0 = SA + i * 1.05f;
				Up(LineB, Z0, Z0 + 0.48f, -8.2f, 8.2f, 0.026f, FLinearColor::White);
			}
		};
		Zebra(CrossS - CrossHalf - 7.4f);
		Zebra(CrossS + CrossHalf + 2.6f);
		Up(LineB, CrossS - CrossHalf - 8.3f, CrossS - CrossHalf - 7.85f, 0.30f, 8.25f, 0.026f, FLinearColor::White);
		Up(LineB, CrossS + CrossHalf + 8.0f, CrossS + CrossHalf + 8.45f, -8.25f, -0.30f, 0.026f, FLinearColor::White);
		for (int32 side = -1; side <= 1; side += 2)
		{
			const float L0 = side > 0 ? 10.5f : -82.f, L1 = side > 0 ? 82.f : -10.5f;
			Up(Paint, CrossS - 0.20f, CrossS - 0.13f, L0, L1, 0.03f, C_YellowLine);
			Up(Paint, CrossS + 0.13f, CrossS + 0.20f, L0, L1, 0.03f, C_YellowLine);
		}
		// turn arrows on our approach lanes
		auto Arrow = [&](float S, float Lat)
		{
			Up(LineB, S, S + 3.2f, Lat - 0.09f, Lat + 0.09f, 0.026f, FLinearColor::White);
			for (int32 k = 0; k < 3; ++k) Up(LineB, S + 3.2f + k * 0.42f, S + 3.65f + k * 0.42f, Lat - 0.62f + k * 0.24f, Lat + 0.62f - k * 0.24f, 0.026f, FLinearColor::White);
		};
		Arrow(CrossS - 58.f, 1.85f); Arrow(CrossS - 66.f, 4.9f);
	}

	// =====================================================================================================================
	//  山海城 CITY GATE (S=106): red/gold paifang-style gateway with the 山海城 sign board and lanterns
	// =====================================================================================================================
	void FCityGeo::BuildGate()
	{
		const float S = GateS;
		const FLinearColor Red(0.30f, 0.06f, 0.035f), RedDark(0.19f, 0.04f, 0.025f), Gold(0.86f, 0.56f, 0.18f), Roof(0.045f, 0.075f, 0.085f), Stone(0.46f, 0.43f, 0.38f);
		for (int32 side = -1; side <= 1; side += 2)
		{
			const float Lat = side * 10.25f;
			Box(Conc, S, Lat, 0.55f, 0.85f, 0.85f, 0.55f, FLinearColor::White, 1.2f);
			Box(Paint, S, Lat, 1.20f, 0.66f, 0.66f, 0.12f, Stone);
			Box(Paint, S, Lat, 4.35f, 0.56f, 0.56f, 3.10f, Red);
			Box(Paint, S, Lat, 2.45f, 0.60f, 0.60f, 0.12f, Gold);
			Box(Paint, S, Lat, 6.55f, 0.60f, 0.60f, 0.10f, Gold);
			Box(Paint, S, Lat, 7.55f, 0.82f, 0.82f, 0.16f, RedDark);
			Box(Paint, S, Lat, 7.86f, 1.15f, 1.15f, 0.15f, Roof);
			Box(Paint, S, Lat, 8.12f, 0.92f, 0.92f, 0.13f, Gold);
			Box(Paint, S, Lat, 8.36f, 0.62f, 0.62f, 0.15f, Roof);
			Box(Paint, S, Lat, 8.58f, 0.30f, 0.30f, 0.12f, Gold);
			Box(Paint, S, Lat - side * 1.25f, 8.0f, 0.26f, 0.26f, 0.10f, Roof);
			Box(Paint, S - 1.15f, Lat, 7.98f, 0.24f, 0.22f, 0.10f, Roof);
			Box(Paint, S + 1.15f, Lat, 7.98f, 0.24f, 0.22f, 0.10f, Roof);
		}
		// cross beam
		Box(Paint, S, 0.f, 7.72f, 0.40f, 10.85f, 0.30f, Red);
		Box(Paint, S, 0.f, 7.40f, 0.44f, 10.95f, 0.055f, Gold);
		Box(Paint, S, 0.f, 8.04f, 0.44f, 10.95f, 0.055f, Gold);
		// sign board on top of the beam (front & back) on a dark backing panel
		Box(Paint, S, 0.f, 9.25f, 0.17f, 5.55f, 1.26f, RedDark);
		SignFront(CS_Gate, S - 0.20f, -5.32f, 5.32f, 8.20f, true);
		SignFront(CS_Gate, S + 0.20f, -5.32f, 5.32f, 8.20f, false);
		// roof cap above the sign board
		Box(Paint, S, 0.f, 10.58f, 0.62f, 5.95f, 0.12f, Roof);
		Box(Paint, S, 0.f, 10.76f, 0.40f, 5.75f, 0.10f, Gold);
		for (int32 k = -1; k <= 1; k += 2) Box(Paint, S, k * 5.9f, 10.64f, 0.36f, 0.42f, 0.22f, Gold);
		// hanging red lanterns under the beam
		for (int32 k = -1; k <= 1; k += 2)
		{
			Box(Paint, S, k * 6.4f, 6.70f, 0.035f, 0.035f, 0.42f, Gold);
			Box(Glow, S, k * 6.4f, 6.05f, 0.25f, 0.25f, 0.30f, G_Lantern);
			Box(Paint, S, k * 6.4f, 6.38f, 0.15f, 0.15f, 0.055f, Gold);
			Box(Paint, S, k * 6.4f, 5.70f, 0.10f, 0.10f, 0.09f, Gold);
		}
		// small welcome boards on the pillar fronts
		SignFront(CS_Welcome, S - 0.66f, 8.55f, 12.05f, 3.35f, true);
		SignFront(CS_Welcome, S + 0.66f, 8.55f, 12.05f, 3.35f, false);
		AddLampLight(S, 0.f, 6.6f, FLinearColor(1.0f, 0.70f, 0.40f), 210.f, 1500.f);
	}

	// =====================================================================================================================
	//  START: 山海城中心仓 (right of the road, S 2..58) with dock canopy, doors, loading apron, a truck & yard props
	// =====================================================================================================================
	void FCityGeo::BuildStartHub()
	{
		const float S0 = 2.f, S1 = 58.f, SM = 30.f, W = S1 - S0;
		const float Fl = 15.6f, Dep = 24.f, H = 13.6f;
		const FLinearColor WallNavy(0.042f, 0.085f, 0.155f), WallMid(0.075f, 0.13f, 0.21f), TrimOrange(0.95f, 0.34f, 0.09f), TrimWhite(0.80f, 0.79f, 0.74f);
		Box(Paint, SM, Fl + Dep * 0.5f, H * 0.5f, W * 0.5f, Dep * 0.5f, H * 0.5f, WallNavy, 3.f);
		Box(Paint, SM, Fl - 0.10f, 0.75f, W * 0.5f + 0.04f, 0.14f, 0.75f, WallMid);
		Box(Paint, SM, Fl - 0.12f, 13.05f, W * 0.5f + 0.10f, 0.16f, 0.34f, TrimOrange);
		Box(Paint, SM, Fl - 0.05f, H + 0.16f, W * 0.5f + 0.24f, Dep * 0.5f + 0.24f, 0.18f, TrimWhite);
		for (float Sr = S0 + 3.f; Sr < S1 - 1.f; Sr += 7.5f)
		{
			Box(Paint, Sr, Fl - 0.10f, 7.4f, 0.16f, 0.12f, 4.4f, WallMid);
			Box(Glow, Sr, Fl - 0.17f, 11.55f, 0.05f, 0.03f, 0.55f, FLinearColor(1.0f, 0.62f, 0.28f));
		}
		for (float Sx = S0 + 6.f; Sx < S1 - 3.f; Sx += 7.5f)
		{
			for (int32 k = 0; k < 2; ++k)
			{
				const float Z0 = 10.0f + k * 1.22f;
				GlowFace(Sx - 2.2f, Sx + 2.2f, +1, Fl - 0.06f, Z0, Z0 + 0.60f, k == 0 ? G_GlassB : G_Glass);
			}
		}
		// hero sign on the upper facade + orange underline
		SignFacade(CS_Hub, 30.f, 17.6f, +1, Fl - 0.26f, 7.0f);
		Box(Paint, SM, Fl - 0.22f, 6.72f, 9.2f, 0.075f, 0.075f, TrimOrange);

		// loading dock: platform lat 13.3..15.7, canopy over lat 12.0..16.0, 4 roll-up doors
		Box(Conc, 30.f, 14.5f, 0.575f, 24.f, 1.20f, 0.575f, FLinearColor::White, 1.8f);
		Box(Paint, 30.f, 13.34f, 1.12f, 23.8f, 0.055f, 0.055f, C_YellowLine);
		// canopy: roof slab + front fascia + columns
		Box(Paint, 30.f, 14.15f, 6.36f, 24.6f, 2.05f, 0.13f, FLinearColor(0.10f, 0.14f, 0.19f));
		Box(Paint, 30.f, 12.14f, 5.74f, 24.6f, 0.10f, 0.50f, WallMid);
		Box(Paint, 30.f, 12.14f, 6.25f, 24.6f, 0.12f, 0.055f, TrimOrange);
		for (float Sc = 8.4f; Sc < 55.f; Sc += 8.6f)
		{
			Box(Paint, Sc, 12.28f, 3.22f, 0.11f, 0.11f, 3.05f, C_PoleLight);
			Box(Glow, Sc + 4.2f, 14.3f, 6.17f, 0.9f, 0.42f, 0.04f, G_LampWarm);
		}
		for (int32 k = 0; k < 4; ++k)
		{
			const float Sd = 12.f + k * 12.f;
			Box(Paint, Sd, Fl - 0.06f, 2.90f, 1.85f, 0.07f, 1.70f, FLinearColor(0.07f, 0.075f, 0.085f));
			for (int32 r = 0; r < 6; ++r) Box(Paint, Sd, Fl - 0.11f, 1.52f + r * 0.52f, 1.82f, 0.035f, 0.045f, FLinearColor(0.16f, 0.17f, 0.19f));
			Box(Paint, Sd, Fl - 0.11f, 1.14f, 1.98f, 0.07f, 0.10f, TrimOrange);
			Box(Paint, Sd, Fl - 0.11f, 4.66f, 1.98f, 0.07f, 0.10f, TrimOrange);
			Box(Paint, Sd - 1.93f, Fl - 0.11f, 2.90f, 0.09f, 0.07f, 1.78f, TrimOrange);
			Box(Paint, Sd + 1.93f, Fl - 0.11f, 2.90f, 0.09f, 0.07f, 1.78f, TrimOrange);
			Box(Glow, Sd - 0.96f, Fl - 0.15f, 4.88f, 0.22f, 0.035f, 0.07f, FLinearColor(0.15f, 1.0f, 0.42f));
			Box(Paint, Sd - 2.6f, 13.12f, 0.72f, 0.13f, 0.13f, 0.56f, C_YellowLine);
			Box(Paint, Sd + 2.6f, 13.12f, 0.72f, 0.13f, 0.13f, 0.56f, C_YellowLine);
		}
		// canopy fascia sign: 城配月台
		SignFacade(CS_Dock, 48.f, 3.8f, +1, 12.03f, 5.34f);

		// concrete apron in front of the hub (lat 8.9..15.6, S 0..60), slightly above the paving
		for (float S = 2.f; S < 60.f; S += 7.f) Box(Conc, S + 3.5f, 12.2f, 0.092f, 3.6f, 3.3f, 0.085f, FLinearColor::White, 1.8f);

		// yard props: stacked containers, pallets, crates
		{
			Box(Paint, 4.9f, 15.1f, 1.50f, 1.35f, 1.15f, 1.30f, FLinearColor(0.62f, 0.22f, 0.06f), 1.6f);
			Box(Paint, 4.9f, 15.1f, 3.98f, 1.35f, 1.15f, 1.15f, FLinearColor(0.06f, 0.26f, 0.30f), 1.6f);
			for (int32 k = 0; k < 5; ++k) Box(Paint, 3.82f + k * 0.54f, 13.93f, 1.50f, 0.045f, 0.025f, 1.22f, FLinearColor(0.45f, 0.16f, 0.05f));
			Box(Paint, 50.8f, 14.4f, 1.55f, 1.0f, 0.72f, 0.40f, FLinearColor(0.35f, 0.24f, 0.12f), 0.8f);
			Box(Paint, 52.4f, 14.4f, 1.50f, 0.82f, 0.66f, 0.35f, FLinearColor(0.42f, 0.30f, 0.16f), 0.8f);
			Box(Paint, 51.2f, 14.5f, 2.08f, 0.80f, 0.62f, 0.20f, FLinearColor(0.15f, 0.35f, 0.24f), 0.8f);
			Box(Paint, 21.5f, 13.75f, 1.40f, 0.42f, 0.32f, 0.24f, FLinearColor(0.85f, 0.38f, 0.10f), 0.6f);
			Box(Paint, 22.2f, 13.75f, 1.40f, 0.42f, 0.32f, 0.24f, FLinearColor(0.20f, 0.42f, 0.18f), 0.6f);
			Box(Paint, 21.85f, 13.75f, 1.90f, 0.42f, 0.32f, 0.24f, FLinearColor(0.85f, 0.38f, 0.10f), 0.6f);
			Box(Paint, 52.8f, 14.0f, 2.0f, 0.08f, 0.6f, 0.8f, FLinearColor(0.72f, 0.70f, 0.64f), 1.f);   // fridge locker
		}

		// M3.2: a company cold-chain delivery van parked on the dock apron (real CC0 PBR refrigerated-delivery-van,
		// 5.8 m x 2.2 m x 2.95 m, nose towards the yard exit +S). Replaces the old code-drawn navy/cream box truck.
		AddVehicle(TEXT("veh/refrigerated-delivery-van"), 37.6f, 12.0f, 0.177f, 0.f);
		// hub lamps (two warm lights on the apron)
		AddLampLight(20.f, 12.6f, 5.6f, FLinearColor(1.0f, 0.72f, 0.42f), 190.f, 1300.f);
		AddLampLight(42.f, 12.6f, 5.6f, FLinearColor(1.0f, 0.72f, 0.42f), 190.f, 1300.f);
	}

	// =====================================================================================================================
	//  MID-RISE SHOP-HOUSE / OFFICE BLOCKS
	// =====================================================================================================================
	void FCityGeo::Midrise(int32 Side, const FLot& D)
	{
		FRandomStream R((int32)(D.Seed * 7919u + 17u));
		const float S0 = D.S0, S1 = D.S1, SMid = 0.5f * (S0 + S1), W = S1 - S0;
		const float Fl = D.Fl, Dep = D.Depth, SideF = (float)Side;
		const float GroundH = 4.5f, FloorH = 3.15f;
		const float H = GroundH + D.Floors * FloorH + 0.55f;
		const float Fascia0 = 3.02f, Fascia1 = 4.46f;
		const FLinearColor TrimDark = D.Trim * 0.42f;

		// body + parapet cap
		Box(Paint, SMid, SideF * (Fl + Dep * 0.5f), H * 0.5f, W * 0.5f, Dep * 0.5f, H * 0.5f, D.Body, 2.5f);
		Box(Paint, SMid, SideF * (Fl + Dep * 0.5f), H + 0.10f, W * 0.5f + 0.22f, Dep * 0.5f + 0.22f, 0.16f, D.Trim);

		// ground-floor plinth, fascia band, corner pilasters
		Box(Paint, SMid, SideF * (Fl - 0.10f), 0.30f, W * 0.5f + 0.02f, 0.13f, 0.30f, TrimDark);
		Box(Paint, SMid, SideF * (Fl - 0.13f), 0.5f * (Fascia0 + Fascia1), W * 0.5f + 0.02f, 0.15f, 0.5f * (Fascia1 - Fascia0), D.Style == 2 ? D.Accent * 0.80f : D.Trim * 0.5f);
		Box(Paint, S0 + 0.32f, SideF * (Fl - 0.12f), 2.36f, 0.32f, 0.17f, 2.20f, D.Trim);
		Box(Paint, S1 - 0.32f, SideF * (Fl - 0.12f), 2.36f, 0.32f, 0.17f, 2.20f, D.Trim);

		// ---- shop bays (1 or 2): warm shopfront glass + mullions + awning + fascia sign
		const int32 Bays = (D.SignB >= 0) ? 2 : 1;
		float BA[2] = { S0 + 0.74f, SMid + 0.44f };
		float BB[2] = { SMid - 0.44f, S1 - 0.74f };
		if (Bays == 1) { BA[0] = S0 + 0.74f; BB[0] = S1 - 0.74f; }
		for (int32 b = 0; b < Bays; ++b)
		{
			const float A = BA[b], B = BB[b], M = 0.5f * (A + B), BW = B - A;
			const int32 ShopSign = b == 0 ? D.SignA : D.SignB;
			const int32 Panes = FMath::Max(2, FMath::RoundToInt(BW / 2.3f));
			const bool bWarmShop = R.FRand() < 0.82f;
			for (int32 p = 0; p < Panes; ++p)
			{
				const float PA = A + BW * p / Panes + 0.07f, PB = A + BW * (p + 1) / Panes - 0.07f;
				const float T = R.FRand();
				FLinearColor GC;
				if (!bWarmShop) GC = (T < 0.6f ? G_GlassB : G_CoolB * 0.8f);
				else GC = (T < 0.42f ? G_WarmA : (T < 0.70f ? G_WarmB * 0.9f : (T < 0.88f ? G_WarmC * 0.86f : FLinearColor(0.42f, 0.30f, 0.18f))));
				GlowFace(PA, PB, Side, Fl - 0.04f, 0.62f, 2.95f, GC);
				if (p > 0) Box(Paint, A + BW * p / Panes, SideF * (Fl - 0.07f), 1.75f, 0.050f, 0.11f, 1.25f, TrimDark);
			}
			Box(Paint, M, SideF * (Fl - 0.08f), 2.44f, BW * 0.5f, 0.10f, 0.045f, TrimDark);
			Box(Paint, M, SideF * (Fl - 0.12f), 0.60f, BW * 0.5f, 0.12f, 0.07f, D.Trim);
			// awning
			Box(Paint, M, SideF * (Fl - 0.62f), 2.99f, BW * 0.46f, 0.60f, 0.065f, D.Accent);
			Box(Paint, M, SideF * (Fl - 1.20f), 2.87f, BW * 0.46f, 0.045f, 0.13f, D.Accent * 0.68f);
			if (ShopSign >= 0) SignFit(ShopSign, M, BW - 0.75f, 0.5f * (Fascia0 + Fascia1) + 0.03f, Side, Fl - 0.30f);
		}

		// ---- upper floors: window grid, sills / lintels / mullions, balconies, AC boxes
		const int32 Cols = FMath::Max(3, FMath::RoundToInt(W / 2.9f));
		const float Span = W - 1.5f, Pitch = Span / Cols;
		for (int32 f = 0; f < D.Floors; ++f)
		{
			const float ZB = GroundH + f * FloorH;
			if (D.Style == 2) Box(Paint, SMid, SideF * (Fl - 0.10f), ZB + 0.05f, W * 0.5f, 0.11f, 0.06f, D.Trim);
			for (int32 c = 0; c < Cols; ++c)
			{
				const float Sc = S0 + 0.75f + Pitch * (c + 0.5f);
				float WW = Pitch * 0.54f, WH = 1.62f, ZW = ZB + 0.95f;
				if (D.Style == 1) { WW = Pitch * 0.72f; WH = 1.72f; ZW = ZB + 0.86f; }
				else if (D.Style == 3) { WW = Pitch * 0.84f; WH = 2.30f; ZW = ZB + 0.62f; }
				const float RT = R.FRand();
				FLinearColor GC;
				if (D.Style == 3)
					GC = RT < 0.22f ? (R.FRand() < 0.55f ? G_CoolA * 0.85f : G_WarmB) : (R.FRand() < 0.45f ? G_GlassB : (RT < 0.5f ? G_Glass : G_GlassT));
				else
					GC = RT < 0.36f ? (R.FRand() < 0.8f ? PickWarm(R) : G_CoolA * 0.85f) : PickGlass(R);
				GlowFace(Sc - WW * 0.5f, Sc + WW * 0.5f, Side, Fl - 0.035f, ZW, ZW + WH, GC);
				Box(Paint, Sc, SideF * (Fl - 0.10f), ZW - 0.075f, WW * 0.5f + 0.15f, 0.13f, 0.065f, D.Style == 2 ? D.Trim : D.Trim * 0.8f);
				if (D.Style == 2) Box(Paint, Sc, SideF * (Fl - 0.10f), ZW + WH + 0.09f, WW * 0.5f + 0.19f, 0.14f, 0.085f, D.Trim);
				Box(Paint, Sc, SideF * (Fl - 0.07f), ZW + WH * 0.5f, 0.038f, 0.075f, WH * 0.5f, TrimDark);
				if (D.Style == 0 && (c % 2 == 0) && f > 0)
				{
					Box(Paint, Sc, SideF * (Fl - 0.55f), ZB + 0.72f, WW * 0.5f + 0.55f, 0.55f, 0.075f, D.Trim);
					Box(Paint, Sc, SideF * (Fl - 1.06f), ZB + 1.12f, WW * 0.5f + 0.55f, 0.05f, 0.35f, D.Trim * 0.70f);
					Box(Paint, Sc, SideF * (Fl - 1.06f), ZB + 1.50f, WW * 0.5f + 0.55f, 0.07f, 0.04f, D.Accent * 0.82f);
				}
				if (R.FRand() < 0.14f) Box(Paint, Sc + 0.74f, SideF * (Fl - 0.24f), ZB + 0.55f, 0.34f, 0.19f, 0.22f, C_WarmGrey * 1.15f);
			}
		}
		// vertical accent strips
		if (D.Style == 1) Box(Paint, S0 + 0.64f, SideF * (Fl - 0.17f), 0.5f * (GroundH + H), 0.30f, 0.10f, 0.5f * (H - GroundH), D.Accent);
		if (D.Style == 3)
		{
			Box(Paint, S0 + 0.68f, SideF * (Fl - 0.15f), 0.5f * (GroundH + H), 0.36f, 0.09f, 0.5f * (H - GroundH), D.Accent);
			Box(Paint, S1 - 0.68f, SideF * (Fl - 0.15f), 0.5f * (GroundH + H), 0.36f, 0.09f, 0.5f * (H - GroundH), D.Accent);
		}

		// ---- rooftop clutter
		const float RoofZ = H + 0.26f;
		if (R.FRand() < 0.75f) Box(Paint, S0 + W * 0.28f + R.FRand() * 2.f, SideF * (Fl + Dep * 0.46f), RoofZ + 0.65f, 1.25f, 1.0f, 0.65f, D.Trim);
		if (R.FRand() < 0.60f)
		{
			const float TkS = S1 - 2.6f;
			Box(Paint, TkS, SideF * (Fl + Dep * 0.55f), RoofZ + 0.72f, 0.85f, 0.85f, 0.72f, D.Trim * 0.82f);
			Box(Paint, TkS, SideF * (Fl + Dep * 0.55f), RoofZ + 1.50f, 0.65f, 0.65f, 0.10f, D.Accent * 0.7f);
		}
		if (R.FRand() < 0.35f)
		{
			Box(Paint, S0 + 1.6f, SideF * (Fl + 1.2f), RoofZ + 1.0f, 0.035f, 0.035f, 1.9f, C_Pole);
			Box(Glow, S0 + 1.6f, SideF * (Fl + 1.2f), RoofZ + 2.95f, 0.06f, 0.06f, 0.06f, G_Red);
		}

		// ---- protruding vertical blade sign, facing both directions
		if (D.Blade >= 0)
		{
			const FCitySignDef& SD = GCitySignDefs[D.Blade];
			const float BH = 2.95f, BW = BH * SD.Aspect;
			const float BS = S0 + 1.9f;
			const float BLat = Fl - 1.42f;
			Box(Paint, BS, SideF * BLat, 4.70f + BH * 0.5f, 0.14f, BW * 0.5f + 0.10f, BH * 0.5f + 0.10f, D.Trim * 0.55f);
			const float Lat0 = SideF * BLat - BW * 0.5f, Lat1 = SideF * BLat + BW * 0.5f;
			SignFront(D.Blade, BS - 0.165f, Lat0, Lat1, 4.70f, true);
			SignFront(D.Blade, BS + 0.165f, Lat0, Lat1, 4.70f, false);
			Box(Paint, BS, SideF * (Fl - 0.72f), 6.85f, 0.05f, 0.60f, 0.05f, C_Pole);
			Box(Paint, BS, SideF * (Fl - 0.72f), 5.10f, 0.05f, 0.60f, 0.05f, C_Pole);
		}
	}

	// =====================================================================================================================
	//  M3.2 REAL CC0 PBR BUILDINGS (mint.gg): street-lot placement + facade dressing (signs / warm shopfront / lit windows)
	// =====================================================================================================================
	// Place one imported GLB building into sub-slot [SA,SB] on Side with its road-facing facade at |lat| = Fl.
	// Uniform scale only: height capped by TargetH and the model's realistic MaxH, width by the slot width, depth by 15.6 m.
	void FCityGeo::PlaceStreetBuilding(int32 Side, float SA, float SB, float Fl, float TargetH, int32 SpecIdx, float& OutS0, float& OutS1, float& OutD, float& OutH, float& OutLatAbs)
	{
		const TArray<ShanhaiBuildings::FSpec>& Cat = ShanhaiBuildings::StreetCatalog();
		const ShanhaiBuildings::FSpec& Sp = Cat[SpecIdx % Cat.Num()];
		const float SlotW = SB - SA;
		const float Ht = FMath::Min(TargetH, Sp.MaxH > 0.f ? Sp.MaxH : TargetH);
		const float Sc = FMath::Min3(Ht / Sp.RawH, SlotW / Sp.RawW, 15.6f / Sp.RawD);
		const float W = Sp.RawW * Sc, D = Sp.RawD * Sc, H = Sp.RawH * Sc;
		OutS0 = SA + 0.5f * (SlotW - W);
		OutS1 = OutS0 + W;
		OutD = D; OutH = H;
		const float LatAbs = Fl + 0.02f;
		OutLatAbs = LatAbs;
		// the GLB facade faces local +Y (same convention as the vehicles): aim it at the road
		// (right-hand side: yaw - 90°, left-hand side: yaw + 90°) so the roof stays up and the shopfront looks at the street.
		AddBuilding(Sp.Slug, 0.5f * (OutS0 + OutS1), (float)Side * (LatAbs + 0.5f * D), 0.0f, H, Sc, (Side < 0 ? HALF_PI : -HALF_PI), true);
	}

	// Place one scanned Megascans street house (S1/S2/S3) with its plaster front wall at |lat| = Fl + 0.02 (same 2 cm
	// setback as the mint.gg buildings). The mesh is authored at real metre scale (scale 1.0) with its origin at the
	// centre of the wall footprint and bottom at z = 0; the tiled roof overhangs 0.35 m in front (lat Fl - 0.33 at
	// eave height ~5.9 m) and 0.25 m at the sides. Facade faces the road: right side yaw - 90 deg, left side yaw + 90 deg.
	void FCityGeo::AddScannedBuilding(int32 SpecIdx, float SMid, int32 Side, float Fl)
	{
		const ShanhaiScanned::FSpec& Sp = ShanhaiScanned::Catalog()[SpecIdx];
		const float WallFront = Fl + 0.02f;
		const float LatC = (float)Side * (WallFront + 0.5f * Sp.D);
		FScannedPlace P;
		P.Key = FString(TEXT("scan/")) + Sp.Slug;
		P.Xf = FTransform(FQuat(FVector(0, 0, 1), Fr(SMid).Yaw + (Side < 0 ? HALF_PI : -HALF_PI)), At(SMid, LatC, 0.0f), FVector(1.0f));
		P.SpecIdx = SpecIdx; P.S = SMid; P.LatAbs = WallFront; P.Side = Side;
		Scanned.Add(P);
		FBuildingPlace B;
		B.Key = P.Key; B.Xf = P.Xf; B.bShadow = true;
		Buildings.Add(B);
	}

	// Warm window glow + lit soffit strip + a handful of lit ground-floor bays on a real building facade. The imported PBR
	// textures do not emit, so this keeps the street alive at dusk / night without falling back to box buildings.
	void FCityGeo::DressFacade(int32 Side, float S0, float S1, float H, float LatAbs, uint32 Seed)
	{
		FRandomStream R((int32)(Seed * 2654435761u + 7u));
		const float W = S1 - S0;
		const float GlowLat = LatAbs - 0.06f;
		// ground floor: 2–5 bays, each ~60% lit (kept partial so the PBR shopfront detail stays visible in daylight)
		const int32 Bays = FMath::Clamp(FMath::RoundToInt(W / 3.4f), 2, 6);
		const float BW = W / (float)Bays;
		const bool bWarmShop = R.FRand() < 0.82f;
		for (int32 b = 0; b < Bays; ++b)
		{
			if (R.FRand() > 0.66f) continue;
			// 2–3 lit shop-window panes per bay with dark mullion gaps (reads as glazed shopfronts, not flat panels)
			const int32 Panes = (BW > 3.6f) ? 3 : 2;
			const float A = S0 + (float)b * BW + 0.42f, B = S0 + (float)(b + 1) * BW - 0.42f;
			const float Pitch = (B - A) / (float)Panes;
			for (int32 p = 0; p < Panes; ++p)
			{
				if (R.FRand() < 0.22f) continue; // a dark pane here and there
				const float PA = A + (float)p * Pitch + 0.10f, PB = A + (float)(p + 1) * Pitch - 0.10f;
				const float T = R.FRand();
				FLinearColor GC;
				if (!bWarmShop) GC = (T < 0.6f ? G_GlassB : G_CoolB * 0.8f);
				else GC = (T < 0.40f ? G_WarmA : (T < 0.68f ? G_WarmB * 0.90f : (T < 0.86f ? G_WarmC * 0.82f : FLinearColor(0.34f, 0.24f, 0.15f))));
				const float Dim = 0.72f + 0.24f * R.FRand();
				GlowFace(PA, PB, Side, GlowLat, 0.70f, 2.72f, GC * Dim);
			}
		}
		// lit soffit strip just under the shop-sign line (reads as warm eave lighting at night)
		GlowFace(S0 + 0.6f, S1 - 0.6f, Side, GlowLat, 3.06f, 3.18f, G_LampWarm * 0.62f);
		// upper floors: scattered warm lit windows on the existing facade plane
		const int32 Cols = FMath::Clamp(FMath::RoundToInt(W / 3.1f), 2, 7);
		const int32 Rows = FMath::Clamp(FMath::RoundToInt((H - 5.3f) / 3.0f), 1, 8);
		for (int32 f = 0; f < Rows; ++f)
		{
			for (int32 c = 0; c < Cols; ++c)
			{
				if (R.FRand() > 0.20f) continue;
				const float SC = S0 + 1.1f + (W - 2.2f) * ((float)c + 0.5f) / (float)Cols;
				const float ZC = 5.3f + (float)f * 3.0f + 0.75f;
				if (ZC + 0.7f > H - 0.6f) continue;
				const FLinearColor GC = R.FRand() < 0.78f ? PickWarm(R) * (0.56f + 0.30f * R.FRand()) : (G_CoolA * 0.58f);
				GlowFace(SC - 0.42f, SC + 0.42f, Side, GlowLat, ZC - 0.52f, ZC + 0.52f, GC);
			}
		}
	}

	// Night dressing for a scanned Megascans street house. The scanned PBR textures do not emit, so warm unlit quads are
	// placed just inside the depth of the old wooden window / door frames (2 cm behind the wall plane, in front of the
	// dark glass behind them). The 3D wooden mullions in front of the glow quads stay visible as dark bars. Plus a subtle
	// warm strip under the scanned tile eave and one warm point light per lot (added by BuildLots, same as mint.gg lots).
	void FCityGeo::DressScannedFacade(int32 Side, float S0, float S1, int32 SpecIdx, float Fl, uint32 Seed)
	{
		const ShanhaiScanned::FSpec& Sp = ShanhaiScanned::Catalog()[SpecIdx];
		FRandomStream R((int32)(Seed * 2654435761u + 7u));
		const float Lat = Fl - 0.02f; // 2 cm proud of the scanned wall plane (Fl + 0.02), inside the window depth
		const float SMid = 0.5f * (S0 + S1);
		for (int32 i = 0; i < Sp.NWin; ++i)
		{
			const bool bGround = Sp.WinZ0[i] < 3.0f;
			if (R.FRand() > (bGround ? 0.58f : 0.46f)) continue;
			const float C = SMid + Sp.WinX[i] * Sp.W;
			const float Z0 = Sp.WinZ0[i] + 0.16f, Z1 = Sp.WinZ1[i] - 0.16f;
			const FLinearColor GC = (R.FRand() < 0.80f) ? PickWarm(R) * (0.60f + 0.26f * R.FRand()) : (G_CoolA * 0.55f);
			GlowFace(C - 0.43f, C + 0.43f, Side, Lat, Z0, Z1, GC);
		}
		// glazed double door: warm shop interior behind the upper glass panes (the wooden mullions stay in front)
		if (Sp.DoorX < 9.f && R.FRand() < 0.82f)
		{
			const float C = SMid + Sp.DoorX * Sp.W;
			const FLinearColor GC = PickWarm(R) * (0.50f + 0.22f * R.FRand());
			GlowFace(C - Sp.DoorHalfW + 0.10f, C + Sp.DoorHalfW - 0.10f, Side, Lat, 1.40f, 2.20f, GC * 0.92f);
		}
		// warm eave strip just under the scanned tile roof (reads as eave lighting at dusk / night)
		GlowFace(S0 + 0.45f, S1 - 0.45f, Side, Lat, Sp.WallH - 0.28f, Sp.WallH - 0.16f, G_LampWarm * 0.48f);
	}

	// Horizontal Chinese shop sign on a slim dark fascia board just proud of the real facade (with a small under-sign glow line).
	void FCityGeo::ShopSignBoard(int32 Id, float SMid, float MaxW, float Zc, int32 Side, float LatAbs, float MaxH)
	{
		const FCitySignDef& SD = GCitySignDefs[Id];
		float H = MaxH, W = H * SD.Aspect;
		if (W > MaxW) { W = MaxW; H = W / SD.Aspect; }
		Box(Paint, SMid, (float)Side * (LatAbs - 0.12f), Zc, W * 0.5f + 0.26f, 0.12f, H * 0.5f + 0.14f, C_DarkTrim);
		SignFacade(Id, SMid, W, Side, LatAbs - 0.27f, Zc - H * 0.5f);
		Box(Glow, SMid, (float)Side * (LatAbs - 0.22f), Zc + H * 0.5f + 0.18f, W * 0.5f + 0.10f, 0.030f, 0.026f, G_LampWarm * 0.70f);
	}

	// Protruding vertical blade sign at BS (both faces readable) — same silhouette as the old Midrise blades, dark neutral board.
	// BaseZ = bottom of the blade (default 4.70 m, mint.gg lots); the scanned 2-storey houses use a lower base so the
	// blade fits under the eave line.
	void FCityGeo::BladeSign(int32 Id, float BS, int32 Side, float Fl, float BaseZ)
	{
		const FCitySignDef& SD = GCitySignDefs[Id];
		const float BH = 2.95f, BW = BH * SD.Aspect;
		const float SideF = (float)Side;
		const float BLat = Fl - 1.42f;
		Box(Paint, BS, SideF * BLat, BaseZ + BH * 0.5f, 0.14f, BW * 0.5f + 0.10f, BH * 0.5f + 0.10f, C_DarkTrim);
		const float Lat0 = SideF * BLat - BW * 0.5f, Lat1 = SideF * BLat + BW * 0.5f;
		SignFront(Id, BS - 0.165f, Lat0, Lat1, BaseZ, true);
		SignFront(Id, BS + 0.165f, Lat0, Lat1, BaseZ, false);
		Box(Paint, BS, SideF * (Fl - 0.72f), BaseZ + 2.15f, 0.05f, 0.60f, 0.05f, C_Pole);
		Box(Paint, BS, SideF * (Fl - 0.72f), BaseZ + 0.40f, 0.05f, 0.60f, 0.05f, C_Pole);
	}

	// =====================================================================================================================
	//  STREET-FRONT LOTS (right + left of 中心大道 / 滨江大道)
	// =====================================================================================================================
	// Corner buildings at the 中心大道 × 滨江大道 crossing: dress the cross-street-facing side wall (otherwise a big blank
	// rectangle dead ahead in the approach shots) with a window grid, shopfront, wall billboard, cornice and corner piers.
	void FCityGeo::DressCornerWall(float Sw, int32 Side, float Fl, float Depth, float Floors, const FLinearColor& Body, const FLinearColor& Trim, const FLinearColor& Accent, int32 AdId, float AdZ, int32 ShopSign, uint32 Seed)
	{
		FRandomStream R((int32)Seed);
		const float LatL = Side > 0 ? Fl : -(Fl + Depth);
		const float LatR = Side > 0 ? Fl + Depth : -Fl;
		const float LatC = 0.5f * (LatL + LatR), HalfW = 0.5f * (LatR - LatL);
		const float H = 4.5f + Floors * 3.15f + 0.55f;
		const FLinearColor TrimDark = Trim * 0.42f;
		// base plinth, top cornice, corner piers
		Box(Paint, Sw - 0.11f, LatC, 0.32f, 0.11f, HalfW, 0.32f, TrimDark);
		Box(Paint, Sw - 0.14f, LatC, H - 0.28f, 0.14f, HalfW + 0.05f, 0.28f, Trim);
		Box(Paint, Sw - 0.13f, LatL + 0.45f, 2.3f + 0.5f * (H - 4.6f), 0.13f, 0.45f, 0.5f * (H - 4.6f), Trim);
		Box(Paint, Sw - 0.13f, LatR - 0.45f, 2.3f + 0.5f * (H - 4.6f), 0.13f, 0.45f, 0.5f * (H - 4.6f), Trim);
		// upper floors: 4-column window grid with sills, lintels, mullions
		const int32 Cols = 4;
		for (int32 f = 0; f < (int32)Floors; ++f)
		{
			const float ZB = 4.5f + f * 3.15f;
			for (int32 c = 0; c < Cols; ++c)
			{
				const float LC = LatL + 1.7f + (LatR - LatL - 3.4f) * ((float)c + 0.5f) / (float)Cols;
				const float T = R.FRand();
				const FLinearColor GC = T < 0.36f ? (R.FRand() < 0.8f ? PickWarm(R) : G_CoolA * 0.85f) : PickGlass(R);
				GlowFront(Sw - 0.06f, LC - 1.02f, LC + 1.02f, ZB + 0.95f, ZB + 2.55f, GC, true);
				Box(Paint, Sw - 0.10f, LC, ZB + 0.88f, 0.08f, 1.20f, 0.07f, Trim);
				Box(Paint, Sw - 0.10f, LC, ZB + 2.62f, 0.08f, 1.20f, 0.07f, Trim);
				Box(Paint, Sw - 0.08f, LC, ZB + 1.75f, 0.06f, 0.045f, 0.80f, TrimDark);
			}
			if (Floors >= 5) Box(Paint, Sw - 0.10f, LatC, ZB + 0.05f, 0.10f, HalfW, 0.06f, Trim * 0.8f);
		}
		// ground floor: three warm shopfront panes + fascia band + accent line
		for (int32 p = 0; p < 3; ++p)
		{
			const float LA = LatL + 1.0f + (LatR - LatL - 2.0f) * (float)p / 3.f + 0.08f;
			const float LB = LatL + 1.0f + (LatR - LatL - 2.0f) * (float)(p + 1) / 3.f - 0.08f;
			const float T = R.FRand();
			GlowFront(Sw - 0.05f, LA, LB, 0.80f, 3.12f, T < 0.45f ? G_WarmA : (T < 0.78f ? G_WarmB : G_WarmC * 0.84f), true);
			if (p > 0) Box(Paint, Sw - 0.08f, LA - 0.08f, 2.0f, 0.09f, 0.06f, 1.2f, TrimDark);
		}
		Box(Paint, Sw - 0.13f, LatC, 3.74f, 0.13f, HalfW, 0.72f, Trim * 0.52f);
		Box(Paint, Sw - 0.15f, LatC, 3.10f, 0.15f, HalfW, 0.08f, Accent);
		if (ShopSign >= 0)
		{
			const FCitySignDef& SD = GCitySignDefs[ShopSign];
			const float SW = FMath::Min(1.12f * SD.Aspect, HalfW * 2.f - 2.4f);
			const float SH = SW / SD.Aspect;
			SignFront(ShopSign, Sw - 0.27f, LatC - SW * 0.5f, LatC + SW * 0.5f, 3.72f - SH * 0.5f, true);
		}
		// big wall billboard (landmark ad seen when approaching the crossing)
		if (AdId >= 0)
		{
			const FCitySignDef& SD = GCitySignDefs[AdId];
			const float AW = FMath::Min(13.2f, HalfW * 2.f - 2.6f), AH = AW / SD.Aspect;
			Box(Paint, Sw - 0.12f, LatC, AdZ + AH * 0.5f, 0.14f, AW * 0.5f + 0.30f, AH * 0.5f + 0.28f, C_DarkTrim);
			SignFront(AdId, Sw - 0.29f, LatC - AW * 0.5f, LatC + AW * 0.5f, AdZ, true);
			Box(Glow, Sw - 0.20f, LatC, AdZ + AH + 0.20f, 0.06f, AW * 0.5f, 0.05f, G_LampWarm);
			Box(Paint, Sw - 0.26f, LatC - AW * 0.5f + 0.2f, AdZ + AH + 0.20f, 0.10f, 0.16f, 0.10f, C_Pole);
			Box(Paint, Sw - 0.26f, LatC + AW * 0.5f - 0.2f, AdZ + AH + 0.20f, 0.10f, 0.16f, 0.10f, C_Pole);
		}
	}

	void FCityGeo::BuildLots()
	{
		static const FLot RightLots[] = {
			MkLot(60.f, 80.f, 4, 14.0f, C_SteelBlue, C_WhiteTrim, C_Orange, 1, CS_Logistics, -1, -1, 101),
			MkLot(82.f, 101.f, 5, 13.9f, C_Cream, C_Terracotta, C_Orange, 0, CS_Convenience, CS_Bakery, CS_VCoffee, 102),
			MkLot(112.f, 143.f, 6, 13.8f, C_Cream, C_Terracotta, C_Orange, 0, CS_Noodles, CS_Fruit, CS_VTea, 103),
			MkLot(145.f, 175.f, 4, 13.8f, C_Sand, C_WhiteTrim, C_Orange, 2, CS_Convenience, CS_Bakery, CS_VCoffee, 104),
			MkLot(177.f, 208.f, 7, 14.0f, C_DustyRose, C_WhiteTrim, C_Terracotta, 0, CS_Pharmacy, CS_Coffee, CS_VBook, 105),
			// 210..246 市民广场 / 248..286 山海中心大厦 (built separately)
			MkLot(288.f, 320.f, 5, 13.8f, C_Ochre, C_Terracotta, C_Terracotta, 2, CS_Hotpot, CS_Tea, CS_VHotpot, 106),
			MkLot(322.f, 352.f, 6, 13.8f, C_SlateBlue, C_WhiteTrim, C_Orange, 1, CS_Cinema, CS_Bookstore, CS_VCinema, 107),
			MkLot(354.f, 386.f, 9, 14.0f, C_Navy, C_Gold, C_Gold, 3, CS_Bank, CS_Mobile, -1, 108),
			MkLot(388.f, 420.f, 5, 13.8f, C_Brick, C_WhiteTrim, C_Orange, 2, CS_Coffee, CS_Flower, CS_VCoffee, 109),
			// cross street 420..456
			MkLot(456.f, 488.f, 6, 13.8f, C_Cream, C_Terracotta, C_Terracotta, 0, CS_Supermarket, CS_Mobile, -1, 110),
			MkLot(490.f, 524.f, 7, 13.8f, C_TealGrey, C_WhiteTrim, C_Orange, 1, CS_Tea, CS_Bakery, CS_VTea, 111),
			MkLot(526.f, 560.f, 5, 13.8f, C_DustyRose, C_WhiteTrim, C_Terracotta, 2, CS_Flower, CS_Bookstore, CS_VBook, 112),
			MkLot(562.f, 598.f, 8, 14.0f, C_Sand, C_WhiteTrim, C_Gold, 1, CS_Hotel, CS_Coffee, CS_VHotel, 113),
			MkLot(600.f, 636.f, 6, 13.8f, C_WarmWhite, C_Terracotta, C_Orange, 0, CS_Fruit, CS_Pharmacy, -1, 114),
			MkLot(638.f, 676.f, 7, 13.8f, C_Brick, C_WhiteTrim, C_Orange, 2, CS_Noodles, CS_Convenience, -1, 115),
			MkLot(678.f, 712.f, 5, 13.8f, C_Ochre, C_Terracotta, C_Terracotta, 0, CS_Coffee, CS_Bakery, -1, 116),
			MkLot(714.f, 750.f, 6, 13.8f, C_TealGrey, C_WhiteTrim, C_Orange, 1, CS_Tea, CS_Flower, CS_VTea, 117),
			MkLot(752.f, 794.f, 8, 14.2f, C_SlateBlue, C_Gold, C_Gold, 3, CS_Convenience, CS_Bank, -1, 118),
			// 798..846 滨江生鲜市场 / 852..912 滨江生鲜 + 城配月台 (built separately)
			MkLot(916.f, 958.f, 5, 14.0f, C_Cream, C_Terracotta, C_Orange, 0, CS_Tea, CS_Convenience, -1, 119),
		};
		static const FLot LeftLots[] = {
			MkLot(0.f, 34.f, 4, 13.8f, C_SteelBlue, C_WhiteTrim, C_Orange, 1, CS_Logistics, -1, -1, 201),
			MkLot(36.f, 68.f, 6, 13.8f, C_Cream, C_Terracotta, C_Orange, 0, CS_Coffee, CS_Convenience, CS_VCoffee, 202),
			MkLot(70.f, 101.f, 5, 13.8f, C_Sand, C_WhiteTrim, C_Orange, 2, CS_Hotel, CS_Tea, CS_VHotel, 203),
			MkLot(112.f, 144.f, 6, 13.8f, C_DustyRose, C_WhiteTrim, C_Terracotta, 0, CS_Noodles, CS_Bakery, CS_VHotpot, 204),
			MkLot(146.f, 178.f, 7, 13.8f, C_TealGrey, C_WhiteTrim, C_Orange, 1, CS_Tea, CS_Flower, CS_VTea, 205),
			MkLot(180.f, 212.f, 5, 13.8f, C_Ochre, C_Terracotta, C_Terracotta, 2, CS_Hotpot, CS_Fruit, CS_VHotpot, 206),
			MkLot(214.f, 246.f, 8, 14.2f, C_SlateBlue, C_Gold, C_Gold, 3, CS_Bank, CS_Mobile, CS_VCity, 207),
			MkLot(248.f, 282.f, 6, 13.8f, C_Brick, C_WhiteTrim, C_Orange, 2, CS_Cinema, CS_Bookstore, CS_VCinema, 208),
			MkLot(284.f, 320.f, 4, 13.8f, C_WarmWhite, C_Terracotta, C_Orange, 0, CS_Pharmacy, CS_Convenience, -1, 209),
			MkLot(322.f, 356.f, 7, 13.8f, C_Cream, C_Terracotta, C_Orange, 1, CS_Supermarket, CS_Fruit, -1, 210),
			MkLot(358.f, 390.f, 5, 13.8f, C_DustyRose, C_WhiteTrim, C_Terracotta, 0, CS_Coffee, CS_Flower, CS_VCoffee, 211),
			MkLot(392.f, 420.f, 6, 13.8f, C_TealGrey, C_WhiteTrim, C_Orange, 2, CS_Hotel, CS_Noodles, -1, 212),
			// cross street 420..456
			MkLot(456.f, 488.f, 6, 13.8f, C_Sand, C_WhiteTrim, C_Orange, 0, CS_Bank, CS_Bakery, -1, 213),
			MkLot(490.f, 522.f, 5, 13.8f, C_Ochre, C_Terracotta, C_Terracotta, 2, CS_Tea, CS_Fruit, CS_VTea, 214),
			MkLot(524.f, 538.f, 3, 13.8f, C_Cream, C_Terracotta, C_Orange, 0, CS_Bookstore, CS_Flower, -1, 215),
		};
		// ---- M3.2 visual upgrade: every street-front lot hosts 1–2 real CC0 PBR buildings (mint.gg) instead of the old
		// vertex-coloured box Midrise. Wide lots (>= 26 m) are split into two sub-buildings split by a 0.9 m alley;
		// heights follow the lot's floor count and each model's realistic MaxH; uniform scale, never squashed.
		const TArray<int32>& Order = ShanhaiBuildings::StreetOrder();
		int32 Pick = 0;
		float LotSideS0[2][20]; float LotDepth[2][20]; float LotH[2][20];
		for (int32 sd = 0; sd < 2; ++sd) for (int32 li = 0; li < 20; ++li) { LotSideS0[sd][li] = 0.f; LotDepth[sd][li] = 0.f; LotH[sd][li] = 0.f; }
		// ---- Fab / Megascans scanned street houses (山海城老街, S 70..175): replace three mint.gg lots with rows of
		// scanned plaster / old-wood / tile-roof houses. Each row fills the lot's street frontage (no overlap with the
		// neighbouring mint.gg lots); the replaced lots no longer spawn their mint.gg sub-buildings. Signs, blade signs,
		// warm lamps and night window glow are carried over. Model indices: 0 = S1 5.8 m, 1 = S2 6.8 m, 2 = S3 5.0 m.
		struct FScanRow { int32 Side; int32 LotIdx; int32 Count; int32 Models[4]; float Gap; float Margin; };
		static const FScanRow ScanRows[] = {
			// RightLots[1]  S 82..101  (19.0 m): S1 + S2 + S3 = 17.6 m, 0.7 m gaps -> 82.00 .. 101.00 (roof eaves 0.25 m)
			{ +1, 1, 3, { 0, 1, 2, 0 }, 0.70f, 0.00f },
			// LeftLots[2]   S 70..101  (31.0 m): S2 + S1 + S3 + S1 = 23.4 m, 1.7 m gaps, 1.2 m margins -> 71.2 .. 99.8
			{ -1, 2, 4, { 1, 0, 2, 0 }, 1.70f, 1.20f },
			// RightLots[3]  S 145..175 (30.0 m): S3 + S1 + S2 = 17.6 m, 3.6 m gaps, 2.6 m margins -> 147.6 .. 172.4
			{ +1, 3, 3, { 2, 0, 1, 0 }, 3.60f, 2.60f },
		};
		auto PlaceLot = [&](int32 Side, const FLot& D, int32 LotIdx)
		{
			const int32 Sd = Side > 0 ? 0 : 1;
			for (const FScanRow& Row : ScanRows)
			{
				if (Row.Side != Side || Row.LotIdx != LotIdx) continue;
				const TArray<ShanhaiScanned::FSpec>& SC = ShanhaiScanned::Catalog();
				float Cur = D.S0 + Row.Margin;
				float FirstS0 = Cur, FirstD = 0.f, FirstH = 0.f, LastS0 = Cur, LastW = 0.f;
				for (int32 i = 0; i < Row.Count; ++i)
				{
					const int32 Model = Row.Models[i];
					const ShanhaiScanned::FSpec& Sp = SC[Model];
					AddScannedBuilding(Model, Cur + 0.5f * Sp.W, Side, D.Fl);
					DressScannedFacade(Side, Cur, Cur + Sp.W, Model, D.Fl, D.Seed * 31u + (uint32)i * 7u + 3u);
					if (i == 0) { FirstS0 = Cur; FirstD = Sp.D; FirstH = Sp.H; }
					LastS0 = Cur; LastW = Sp.W;
					Cur += Sp.W + Row.Gap;
				}
				LotSideS0[Sd][LotIdx] = FirstS0; LotDepth[Sd][LotIdx] = FirstD; LotH[Sd][LotIdx] = FirstH;
				// shop signs: SignA on the first scanned house, SignB on the last one (mounted on the fascia band between
				// the ground-floor window head and the upper-floor window sill: Zc 2.96 m, max height 0.74 m)
				if (D.SignA >= 0)
				{
					const float WA = SC[Row.Models[0]].W;
					ShopSignBoard(D.SignA, FirstS0 + 0.5f * WA, FMath::Min(WA - 1.4f, 8.6f), 2.96f, Side, D.Fl, 0.74f);
				}
				if (D.SignB >= 0)
				{
					ShopSignBoard(D.SignB, LastS0 + 0.5f * LastW, FMath::Min(LastW - 1.4f, 8.6f), 2.96f, Side, D.Fl, 0.74f);
				}
				// warm shopfront wash: one low-power point light per lot (same as the mint.gg lots)
				AddLampLight(0.5f * (D.S0 + D.S1), (float)Side * (D.Fl - 2.1f), 4.3f, FLinearColor(1.0f, 0.74f, 0.46f), 175.f, 1500.f);
				// protruding vertical blade sign near the upstream corner of the lot, lowered to fit under the scanned eave
				if (D.Blade >= 0) BladeSign(D.Blade, FirstS0 + 1.25f, Side, D.Fl, 2.95f);
				return;
			}
			const float W = D.S1 - D.S0;
			const int32 Slots = (W >= 26.f) ? 2 : 1;
			const float Gap = (Slots == 2) ? 0.9f : 0.f;
			const float SlotW = (W - Gap * (float)(Slots - 1)) / (float)Slots;
			const float TargetH = 4.2f + (float)D.Floors * 2.95f;
			for (int32 k = 0; k < Slots; ++k)
			{
				const float SA = D.S0 + (float)k * (SlotW + Gap), SB = SA + SlotW;
				const int32 SpecIdx = Order[Pick++ % Order.Num()];
				float S0 = SA, S1 = SB, BD = 0.f, BH = 0.f, BLat = D.Fl;
				PlaceStreetBuilding(Side, SA, SB, D.Fl, TargetH, SpecIdx, S0, S1, BD, BH, BLat);
				DressFacade(Side, S0, S1, BH, D.Fl, D.Seed * 31u + (uint32)k * 7u + 3u);
				if (k == 0) { LotSideS0[Sd][LotIdx] = S0; LotDepth[Sd][LotIdx] = BD; LotH[Sd][LotIdx] = BH; }
				const bool bTwoOnOne = (Slots == 1 && D.SignB >= 0);
				if (bTwoOnOne)
				{
					// single sub-building: fit both shop signs side by side on its fascia
					const float BWY = S1 - S0;
					ShopSignBoard(D.SignA, S0 + BWY * 0.30f, FMath::Min(BWY * 0.40f, 8.2f), 4.02f, Side, D.Fl);
					ShopSignBoard(D.SignB, S0 + BWY * 0.70f, FMath::Min(BWY * 0.40f, 8.2f), 4.02f, Side, D.Fl);
				}
				else
				{
					const int32 SignId = (k == 0) ? D.SignA : D.SignB;
					if (SignId >= 0) ShopSignBoard(SignId, 0.5f * (S0 + S1), FMath::Min((S1 - S0) - 1.6f, 11.5f), 4.02f, Side, D.Fl);
				}
			}
			// warm shopfront wash: one low-power point light per lot so the imported PBR facades catch a warm glow at night
			AddLampLight(0.5f * (D.S0 + D.S1), (float)Side * (D.Fl - 2.1f), 4.3f, FLinearColor(1.0f, 0.74f, 0.46f), 175.f, 1500.f);
			// protruding vertical blade sign near the upstream corner of the lot (same place as the old Midrise blades)
			if (D.Blade >= 0) BladeSign(D.Blade, LotSideS0[Sd][LotIdx] + 1.25f, Side, D.Fl);
		};
		int32 Ri = 0, Li = 0;
		for (const FLot& D : RightLots) PlaceLot(+1, D, Ri++);
		Pick = 29; // start the left-hand row further along the model rotation so both sides never mirror each other
		for (const FLot& D : LeftLots) PlaceLot(-1, D, Li++);
		// M3.2: keep the two big wall ads at the 中心大道 × 滨江大道 crossing (they used to sit on the old DressCornerWall
		// side walls): now mounted on the upstream (-T-facing) side wall of the corner GLB buildings (R10 / L13, S0=456).
		auto CornerAd = [&](int32 Side, int32 LotIdx, int32 AdId)
		{
			const int32 Sd = Side > 0 ? 0 : 1;
			const float SideS = LotSideS0[Sd][LotIdx], BDp = LotDepth[Sd][LotIdx], BHt = LotH[Sd][LotIdx];
			if (BDp < 6.f) return;
			const float AW = FMath::Min(11.0f, BDp - 2.4f);
			const FCitySignDef& SD = GCitySignDefs[AdId];
			const float AH = AW / SD.Aspect;
			const float AdZ = FMath::Max(8.2f, FMath::Min(15.2f, BHt - AH - 2.0f));
			const float LC = (float)Side * (13.8f + 1.0f + AW * 0.5f);
			const float AdS = SideS - 0.16f;
			Box(Paint, AdS, LC, AdZ + AH * 0.5f, 0.13f, AW * 0.5f + 0.32f, AH * 0.5f + 0.24f, C_DarkTrim);
			SignFront(AdId, AdS - 0.16f, LC - AW * 0.5f, LC + AW * 0.5f, AdZ, true);
			Box(Glow, AdS - 0.10f, LC, AdZ + AH + 0.24f, 0.05f, AW * 0.5f, 0.05f, G_LampWarm);
		};
		CornerAd(+1, 9, CS_AdShanhai);
		CornerAd(-1, 12, CS_AdSpring);
	}

	// =====================================================================================================================
	//  市民广场 (right, S 210..246): pocket plaza with fountain, trees, benches, supermarket backdrop + rooftop billboard
	// =====================================================================================================================
	void FCityGeo::BuildPlaza()
	{
		// paving
		Box(Conc, 228.5f, 18.6f, 0.100f, 18.6f, 9.75f, 0.085f, FLinearColor::White, 2.0f);
		// subtle contrasting paving bands
		for (float S = 214.f; S < 244.f; S += 6.f) Box(Conc, S, 18.6f, 0.188f, 0.22f, 9.6f, 0.008f, FLinearColor(0.82f, 0.80f, 0.76f), 1.4f);
		// backdrop supermarket building (8F, set back at lat 28.4) — uses the same Midrise kit
		{
			FLot D = MkLot(209.5f, 247.5f, 8, 28.4f, C_TealGrey, C_WarmWhite, C_Orange, 1, CS_Supermarket, -1, -1, 301);
			D.Depth = 18.f;
			Midrise(+1, D);
			SignFacade(CS_Supermarket, 228.5f, 13.5f, +1, 28.05f, 24.0f);
		}
		// rooftop billboard on the supermarket: 周末去滨江 (facing approaching traffic)
		{
			SignFront(CS_AdWeekend, 210.4f, 29.6f, 40.6f, 31.6f, true);
			Box(Paint, 210.9f, 35.1f, 31.9f, 0.14f, 5.8f, 2.0f, C_DarkTrim);
			Box(Paint, 210.7f, 31.2f, 30.4f, 0.12f, 0.12f, 1.5f, C_Pole);
			Box(Paint, 210.7f, 38.8f, 30.4f, 0.12f, 0.12f, 1.5f, C_Pole);
			Box(Glow, 210.62f, 35.1f, 31.2f, 0.03f, 5.0f, 0.035f, G_LampWarm);
		}
		// plaza name monument at the front edge (S≈213)
		{
			Box(Paint, 213.7f, 14.3f, 0.68f, 0.24f, 3.45f, 0.56f, C_Stone);
			Box(Paint, 213.7f, 14.3f, 1.30f, 0.30f, 3.55f, 0.07f, C_WhiteTrim);
			SignFront(CS_Plaza, 213.42f, 11.15f, 17.45f, 1.40f, true);
			Box(Glow, 213.30f, 11.2f, 1.34f, 0.03f, 3.1f, 0.03f, G_LampWarm);
		}
		// fountain (octagon ring + water disc + jet) at S=231.5, lat=19.6
		{
			const float FS = 231.5f, FL = 19.6f;
			auto CirBox = [&](float S, float Lat, float Zc, float HA, float HC, float HZ, float YawOff, const FLinearColor& Col)
			{
				const FShanhaiRouteFrame F = Fr(S);
				const FVector2D P = F.Pos + F.Right * Lat;
				Paint.AddBox(FTransform(FQuat(FVector(0, 0, 1), F.Yaw + YawOff), FVector(P.X * 100.f, P.Y * 100.f, Zc * 100.f)), FVector(HC * 100.f, HA * 100.f, HZ * 100.f), Col, 1.4f);
			};
			for (int32 i = 0; i < 8; ++i)
			{
				const float A = (i + 0.5f) * PI * 0.25f;
				CirBox(FS + FMath::Cos(A) * 2.35f, FL + FMath::Sin(A) * 2.35f, 0.56f, 1.02f, 0.30f, 0.40f, 0.f, C_Stone);
				CirBox(FS + FMath::Cos(A) * 2.35f, FL + FMath::Sin(A) * 2.35f, 0.98f, 1.06f, 0.33f, 0.05f, 0.f, C_WhiteTrim);
			}
			// water disc (fan)
			{
				const FVector C = At(FS, FL, 0.70f);
				const float R = 190.f;
				for (int32 i = 0; i < 14; ++i)
				{
					const float A0 = (float)i / 14.f * 2.f * PI, A1 = (float)(i + 1) / 14.f * 2.f * PI;
					const FVector P0 = At(FS + FMath::Cos(A0) * 1.9f, FL + FMath::Sin(A0) * 1.9f, 0.70f);
					const FVector P1 = At(FS + FMath::Cos(A1) * 1.9f, FL + FMath::Sin(A1) * 1.9f, 0.70f);
					WaterB.AddTri(C, P0, P1, FVector2D(0.5f, 0.5f), FVector2D(0.5f + 0.5f * FMath::Cos(A0), 0.5f + 0.5f * FMath::Sin(A0)), FVector2D(0.5f + 0.5f * FMath::Cos(A1), 0.5f + 0.5f * FMath::Sin(A1)), FLinearColor::White);
				}
				Box(Paint, FS, FL, 0.99f, 0.40f, 0.40f, 0.36f, C_Stone);
				Box(Paint, FS, FL, 1.42f, 0.82f, 0.82f, 0.10f, C_WhiteTrim);
				Box(Glow, FS, FL, 1.62f, 0.30f, 0.30f, 0.05f, G_NeonCyan * 0.9f);
				// water jet (glowing column)
				Box(Glow, FS, FL, 1.95f, 0.055f, 0.055f, 0.42f, G_NeonCyan * 0.85f);
				Box(Glow, FS, FL, 2.42f, 0.11f, 0.11f, 0.08f, G_LampCool);
				Box(Glow, FS + 0.75f, FL - 0.35f, 1.20f, 0.04f, 0.04f, 0.38f, G_NeonCyan * 0.65f);
				Box(Glow, FS - 0.80f, FL + 0.30f, 1.14f, 0.04f, 0.04f, 0.34f, G_NeonCyan * 0.65f);
			}
			AddLampLight(FS, FL, 2.2f, FLinearColor(0.55f, 0.85f, 1.0f), 120.f, 1000.f);
		}
		// benches around the fountain (facing it) + planters
		auto Bench = [&](float S, float Lat, bool bAlongLat)
		{
			if (bAlongLat) { Box(Paint, S, Lat, 0.66f, 0.24f, 1.05f, 0.06f, C_Wood); Box(Paint, S, Lat, 0.95f, 0.06f, 1.05f, 0.24f, C_Wood); }
			else { Box(Paint, S, Lat, 0.66f, 1.05f, 0.24f, 0.06f, C_Wood); Box(Paint, S, Lat + 0.18f, 0.95f, 1.05f, 0.06f, 0.24f, C_Wood); }
			for (int32 k = -1; k <= 1; k += 2) Box(Paint, S + (bAlongLat ? 0 : k * 0.85f), Lat + (bAlongLat ? k * 0.85f : 0), 0.48f, 0.06f, 0.06f, 0.16f, C_Pole);
		};
		Bench(226.6f, 14.6f, false); Bench(236.4f, 14.6f, false);
		Bench(226.6f, 24.6f, false); Bench(236.4f, 24.6f, false);
		// trees in square planters
		auto PlanterTree = [&](float S, float Lat, int32 Kind, float Scale, int32 Seed)
		{
			Box(Paint, S, Lat, 0.30f, 0.82f, 0.82f, 0.15f, C_Planter);
			Box(Paint, S, Lat, 0.455f, 0.70f, 0.70f, 0.02f, C_Hedge * 0.5f);
			const FTransform Xf(FRotator(0, (float)((Seed * 37) % 360), 0), At(S, Lat, 0.42f), FVector(Scale));
			if (Kind == 0) TreeCamphor.Add(Xf); else if (Kind == 1) TreeGinkgo.Add(Xf); else TreeMaple.Add(Xf);
		};
		PlanterTree(215.4f, 25.2f, 0, 0.56f, 11);
		PlanterTree(243.0f, 25.0f, 0, 0.54f, 12);
		PlanterTree(222.6f, 12.4f, 1, 0.52f, 13);
		PlanterTree(239.0f, 12.4f, 1, 0.50f, 14);
		PlanterTree(217.0f, 12.7f, 2, 0.50f, 15);
		PlanterTree(244.8f, 12.7f, 2, 0.48f, 16);
		// low hedges along the back of the plaza
		for (float S = 210.f; S < 246.f; S += 3.2f)
		{
			if (S > 222.f && S < 240.f) continue;
			Box(Paint, S + 1.5f, 27.4f, 0.52f, 1.5f, 0.42f, 0.34f, C_Hedge, 1.2f);
			Box(Paint, S + 1.5f, 27.4f, 0.86f, 1.55f, 0.48f, 0.06f, C_Hedge * 1.3f, 1.2f);
		}
		AddLampLight(222.f, 18.5f, 5.2f, FLinearColor(1.0f, 0.74f, 0.44f), 160.f, 1300.f);
		AddLampLight(240.f, 18.5f, 5.2f, FLinearColor(1.0f, 0.74f, 0.44f), 160.f, 1300.f);
	}

	// =====================================================================================================================
	//  山海中心大厦 (right, S 248..286): 58 m glass office tower with podium, entrance canopy, rooftop billboard & crown sign
	// =====================================================================================================================
	// 山海中心大厦: dress the two -T-facing side walls (podium S=248 + tower S=256) that face 市民广场 and the approaching
	// camera. Without this the 58 m tower read as a blank dark slab from the boulevard; now it is glazed on both faces and
	// carries the 山海城 · 中央商务区 wall ad (moved here from the podium roof where the tower itself occluded it).
	void FCityGeo::DressTowerSide()
	{
		FRandomStream R(77331);
		const FLinearColor Frame(0.085f, 0.14f, 0.215f), FrameHi(0.16f, 0.23f, 0.31f), Accent(0.86f, 0.60f, 0.24f);
		// ---------- podium side wall: S=248, lat 15.4..33.4, z 0..13.4
		{
			const float Sw = 248.f, L0 = 15.4f, L1 = 33.4f, Lc = 0.5f * (L0 + L1);
			Box(Paint, Sw - 0.10f, Lc, 0.40f, 0.10f, (L1 - L0) * 0.5f, 0.40f, Frame * 0.6f);
			Box(Paint, Sw - 0.12f, L0 + 0.5f, 6.6f, 0.12f, 0.5f, 6.6f, FrameHi);
			Box(Paint, Sw - 0.12f, L1 - 0.5f, 6.6f, 0.12f, 0.5f, 6.6f, FrameHi);
			// ground shopfront: 4 warm panes (bank lobby on the plaza side)
			for (int32 p = 0; p < 4; ++p)
			{
				const float LA = L0 + 1.1f + (L1 - L0 - 2.2f) * (float)p / 4.f + 0.10f, LB = L0 + 1.1f + (L1 - L0 - 2.2f) * (float)(p + 1) / 4.f - 0.10f;
				const float T = R.FRand();
				const FLinearColor GC = (p == 1 || p == 2) ? (T < 0.55f ? G_CoolA * 0.78f : G_WarmB * 0.92f) : (T < 0.5f ? G_WarmA * 0.95f : (T < 0.8f ? G_WarmB : G_WarmC * 0.82f));
				GlowFront(Sw - 0.05f, LA, LB, 0.64f, 4.10f, GC, true);
				Box(Paint, Sw - 0.09f, LA - 0.10f, 2.36f, 0.09f, 0.08f, 1.86f, FrameHi);
			}
			Box(Paint, Sw - 0.12f, Lc, 2.42f, 0.12f, (L1 - L0) * 0.5f, 0.07f, Accent);
			// fascia band + bank sign
			Box(Paint, Sw - 0.14f, Lc, 5.32f, 0.13f, (L1 - L0) * 0.5f, 0.74f, FrameHi);
			{
				const FCitySignDef& SD = GCitySignDefs[CS_Bank];
				const float W = 1.14f * SD.Aspect, H = 1.14f;
				SignFront(CS_Bank, Sw - 0.30f, Lc - W * 0.5f, Lc + W * 0.5f, 5.32f - H * 0.5f, true);
			}
			// two rows of band windows
			for (int32 f = 0; f < 2; ++f)
			{
				for (int32 c = 0; c < 6; ++c)
				{
					const float LA = L0 + 1.0f + (L1 - L0 - 2.0f) * (float)c / 6.f + 0.12f, LB = L0 + 1.0f + (L1 - L0 - 2.0f) * (float)(c + 1) / 6.f - 0.12f;
					const float Z0 = 7.25f + f * 2.75f;
					const float T = R.FRand();
					GlowFront(Sw - 0.05f, LA, LB, Z0, Z0 + 2.05f, T < 0.30f ? (R.FRand() < 0.6f ? G_CoolA * 0.8f : G_WarmB) : (T < 0.62f ? G_GlassB : G_GlassT), true);
				}
			}
			Box(Paint, Sw - 0.12f, Lc, 7.10f, 0.12f, (L1 - L0) * 0.5f, 0.10f, FrameHi);
			Box(Paint, Sw - 0.12f, Lc, 9.66f, 0.12f, (L1 - L0) * 0.5f, 0.07f, FrameHi);
			// glowing roofline trim above the plaza (podium crown at night)
			GlowFront(Sw - 0.16f, L0 + 0.6f, L1 - 0.6f, 13.06f, 13.24f, G_LampWarm * 0.85f, true);
		}
		// ---------- tower side wall: S=256, lat 18.4..36.4, z 13.6..58 — glass grid above the 山海城 · 中央商务区 ad
		{
			const float Sw = 256.f, L0 = 18.4f, L1 = 36.4f, Lc = 0.5f * (L0 + L1);
			{
				const FCitySignDef& SD = GCitySignDefs[CS_AdCBD];
				const float AW = 12.4f, AH = AW / SD.Aspect;
				Box(Paint, Sw - 0.12f, Lc, 16.55f + AH * 0.5f, 0.14f, AW * 0.5f + 0.32f, AH * 0.5f + 0.28f, C_DarkTrim);
				SignFront(CS_AdCBD, Sw - 0.30f, Lc - AW * 0.5f, Lc + AW * 0.5f, 16.55f, true);
				Box(Glow, Sw - 0.22f, Lc, 16.55f + AH + 0.22f, 0.06f, AW * 0.5f, 0.055f, G_LampWarm);
				Box(Glow, Sw - 0.22f, Lc, 16.36f, 0.06f, AW * 0.5f, 0.055f, G_LampWarm);
			}
			const int32 Cols = 7, Rows = 11;
			const float ZTop = 56.9f, ZBot = 21.4f, CH = (ZTop - ZBot) / Rows;
			for (int32 f = 0; f < Rows; ++f)
			{
				for (int32 c = 0; c < Cols; ++c)
				{
					const float LA = L0 + 0.55f + (L1 - L0 - 1.1f) * (float)c / Cols + 0.20f, LB = L0 + 0.55f + (L1 - L0 - 1.1f) * (float)(c + 1) / Cols - 0.20f;
					const float ZA = ZBot + f * CH + 0.26f, ZB = ZBot + (f + 1) * CH - 0.26f;
					const float T = R.FRand();
					FLinearColor GC;
					if (T < 0.20f) GC = (R.FRand() < 0.55f ? G_CoolA * 0.86f : G_WarmB * 0.95f);
					else
					{
						const float RowT = (float)f / (float)Rows;
						const bool bBand = ((c * 3 + f * 2 + 3) % 11) == 0 || ((c + f) % 13) == 4;
						GC = bBand ? (RowT > 0.35f ? G_SkyReflect : G_SkyReflectCool) : (T < 0.55f ? G_GlassB : (T < 0.85f ? G_Glass : G_GlassT));
						GC = GC * (0.75f + 0.5f * RowT);
					}
					GlowFront(Sw - 0.05f, LA, LB, ZA, ZB, GC, true);
				}
				Box(Paint, Sw - 0.08f, Lc, ZBot + f * CH + 0.10f, 0.08f, (L1 - L0) * 0.5f + 0.06f, 0.075f, FrameHi);
			}
			Box(Paint, Sw - 0.14f, L0 + 0.40f, 0.5f * (13.6f + 57.2f), 0.14f, 0.42f, 0.5f * (57.2f - 13.6f), FrameHi);
			Box(Paint, Sw - 0.14f, L1 - 0.40f, 0.5f * (13.6f + 57.2f), 0.14f, 0.42f, 0.5f * (57.2f - 13.6f), FrameHi);
			GlowFront(Sw - 0.12f, L0 + 0.8f, L1 - 0.8f, 57.30f, 57.50f, G_WarmC * 0.85f, true);
		}
	}

	void FCityGeo::BuildOfficeTower()
	{
		FRandomStream R(88031);
		const float S0 = 248.f, S1 = 286.f, SM = 267.f, W = S1 - S0;
		const float Fl = 15.4f, Dep = 18.f, PH = 13.4f;
		const FLinearColor Frame(0.085f, 0.14f, 0.215f), FrameHi(0.16f, 0.23f, 0.31f), Accent(0.86f, 0.60f, 0.24f);
		// podium body + roof cap
		Box(Paint, SM, Fl + Dep * 0.5f, PH * 0.5f, W * 0.5f, Dep * 0.5f, PH * 0.5f, Frame, 2.5f);
		Box(Paint, SM, Fl + Dep * 0.5f, PH + 0.10f, W * 0.5f + 0.26f, Dep * 0.5f + 0.26f, 0.16f, FrameHi);
		// podium ground floor: glazed lobby (warm/cool panes) + mullions
		for (int32 p = 0; p < 12; ++p)
		{
			const float PA = 249.4f + p * 3.05f + 0.09f, PB = 249.4f + (p + 1) * 3.05f - 0.09f;
			const float T = R.FRand();
			FLinearColor GC = (p >= 3 && p <= 6) ? (T < 0.55f ? G_CoolA * 0.72f : G_WarmB * 0.92f) : (T < 0.5f ? G_WarmA * 0.95f : (T < 0.8f ? G_WarmB : G_WarmC * 0.8f));
			GlowFace(PA, PB, +1, Fl - 0.04f, 0.55f, 4.35f, GC);
			Box(Paint, 249.4f + p * 3.05f, Fl - 0.08f, 2.45f, 0.075f, 0.12f, 1.98f, FrameHi);
		}
		Box(Paint, SM, Fl - 0.10f, 2.55f, W * 0.5f, 0.12f, 0.055f, Accent);
		// entrance canopy (S 258..276), slab + columns + downlights
		Box(Paint, 267.f, 14.25f, 4.56f, 9.4f, 1.20f, 0.10f, Frame);
		Box(Paint, 267.f, 13.09f, 4.50f, 9.4f, 0.08f, 0.16f, Accent);
		for (int32 k = 0; k < 3; ++k) Box(Paint, 259.2f + k * 7.8f, 13.35f, 2.30f, 0.10f, 0.10f, 2.14f, FrameHi);
		for (int32 k = 0; k < 4; ++k) Box(Glow, 261.2f + k * 3.8f, 14.3f, 4.44f, 0.75f, 0.36f, 0.035f, G_LampWarm);
		// glass lobby doors (bright)
		for (int32 k = 0; k < 3; ++k)
		{
			Box(Paint, 264.6f + k * 2.4f, Fl - 0.10f, 2.25f, 0.07f, 0.12f, 1.6f, Accent);
		}
		// podium fascia: bank + shop signs
		Box(Paint, SM, Fl - 0.16f, 5.45f, W * 0.5f, 0.17f, 0.85f, FrameHi);
		SignFit(CS_Bank, 256.4f, 9.5f, 5.42f, +1, Fl - 0.37f);
		SignFit(CS_Convenience, 269.6f, 8.0f, 5.42f, +1, Fl - 0.37f);
		SignFit(CS_Coffee, 280.4f, 6.4f, 5.42f, +1, Fl - 0.37f);

		// podium band windows (z 7.2..12.6), 2 rows
		for (int32 f = 0; f < 2; ++f)
		{
			for (int32 c = 0; c < 11; ++c)
			{
				const float PA = 249.9f + c * 3.25f + 0.12f, PB = 249.9f + (c + 1) * 3.25f - 0.12f;
				const float Z0 = 7.25f + f * 2.75f;
				const float T = R.FRand();
				GlowFace(PA, PB, +1, Fl - 0.04f, Z0, Z0 + 2.05f, T < 0.30f ? (R.FRand() < 0.6f ? G_CoolA * 0.8f : G_WarmB) : (T < 0.62f ? G_GlassB : G_GlassT));
			}
		}

		// ---- tower: S 256..280, facade lat 18.4, 58 m
		const float TS0 = 256.f, TS1 = 280.f, TM = 268.f, TW = TS1 - TS0;
		const float TFl = 18.4f, TDep = 18.f, TH = 58.f, TBase = 13.6f;
		Box(Paint, TM, TFl + TDep * 0.5f, 0.5f * (TBase + TH), TW * 0.5f, TDep * 0.5f, 0.5f * (TH - TBase), Frame, 3.f);
		const int32 CCols = 8, CRows = 13;
		const float CellW = TW / CCols, CellH = (TH - 1.2f - TBase) / CRows;
		for (int32 f = 0; f < CRows; ++f)
		{
			for (int32 c = 0; c < CCols; ++c)
			{
				const float PA = TS0 + c * CellW + 0.30f, PB = TS0 + (c + 1) * CellW - 0.30f;
				const float ZA = TBase + f * CellH + 0.28f, ZB = TBase + (f + 1) * CellH - 0.28f;
				const float T = R.FRand();
				FLinearColor GC;
				if (T < 0.20f) GC = (R.FRand() < 0.55f ? G_CoolA * 0.86f : G_WarmB * 0.95f);
				else
				{
					const float RowT = (float)f / (float)CRows;
					const bool bBand = ((c * 3 + f * 2) % 11) == 0 || ((c + f) % 13) == 4;
					GC = bBand ? (RowT > 0.35f ? G_SkyReflect : G_SkyReflectCool) : (T < 0.55f ? G_GlassB : (T < 0.85f ? G_Glass : G_GlassT));
					GC = GC * (0.75f + 0.5f * RowT);
				}
				GlowFace(PA, PB, +1, TFl - 0.04f, ZA, ZB, GC);
			}
			// slab band
			Box(Paint, TM, TFl - 0.07f, TBase + f * CellH + 0.10f, TW * 0.5f + 0.08f, 0.09f, 0.08f, FrameHi);
		}
		// tower corner piers (proud, catching light)
		for (int32 k = 0; k < 2; ++k)
		{
			const float SP = k == 0 ? TS0 + 0.42f : TS1 - 0.42f;
			Box(Paint, SP, TFl - 0.12f, 0.5f * (TBase + TH), 0.42f, 0.14f, 0.5f * (TH - TBase), FrameHi);
		}
		// crown: wide band, setback crown block, spire + beacons
		Box(Paint, TM, TFl + TDep * 0.5f, TH + 0.45f, TW * 0.5f + 0.45f, TDep * 0.5f + 0.45f, 0.55f, Accent);
		Box(Paint, TM, TFl + TDep * 0.5f + 0.4f, TH + 1.65f, TW * 0.5f - 2.6f, TDep * 0.5f - 2.6f, 0.75f, FrameHi);
		Box(Paint, TM, TFl + TDep * 0.5f + 0.4f, TH + 2.75f, 0.22f, 0.22f, 0.50f, FrameHi);
		Box(Paint, TM, TFl + TDep * 0.5f + 0.4f, TH + 5.4f, 0.10f, 0.10f, 2.2f, C_Pole);
		Box(Glow, TM, TFl + TDep * 0.5f + 0.4f, TH + 7.72f, 0.20f, 0.20f, 0.20f, G_Red);
		Box(Glow, TM, TFl + TDep * 0.5f + 0.4f, TH + 4.1f, 0.12f, 0.12f, 0.12f, G_Red);
		// crown sign 山海中心 facing approaching traffic
		SignFront(CS_CentralTower, TS0 - 0.16f, 18.9f, 28.4f, TH - 3.4f, true);
		// warm LED trim line under the crown, facing the road
		GlowFace(TS0 + 0.6f, TS1 - 0.6f, +1, TFl - 0.10f, TH - 0.28f, TH - 0.10f, G_WarmC * 0.9f);

		// ---- vertical blade 山海城 at the podium's upstream corner
		{
			const float BS = 250.6f, BLat = 14.35f;
			const FCitySignDef& SD = GCitySignDefs[CS_VCity];
			const float BH = 3.3f, BW = BH * SD.Aspect;
			Box(Paint, BS, BLat, 7.3f, 0.15f, BW * 0.5f + 0.10f, BH * 0.5f + 0.10f, Frame * 0.6f);
			SignFront(CS_VCity, BS - 0.17f, BLat - BW * 0.5f, BLat + BW * 0.5f, 5.65f, true);
			SignFront(CS_VCity, BS + 0.17f, BLat - BW * 0.5f, BLat + BW * 0.5f, 5.65f, false);
			Box(Paint, BS, 14.95f, 7.3f, 0.05f, 0.55f, 0.05f, C_Pole);
			Box(Paint, BS, 14.95f, 5.9f, 0.05f, 0.55f, 0.05f, C_Pole);
		}
		// side walls facing 市民广场 / the approach: glazed tower + wall ad + bank shopfront
		DressTowerSide();
		// plaza light in front of the lobby
		AddLampLight(262.f, 13.0f, 4.38f, FLinearColor(1.0f, 0.76f, 0.48f), 220.f, 1400.f);
		AddLampLight(274.f, 13.0f, 4.38f, FLinearColor(1.0f, 0.76f, 0.48f), 200.f, 1400.f);
	}

	// =====================================================================================================================
	//  INTERSECTION FURNITURE: signal poles with overhead heads (green for the boulevard), pedestrian signals, street signs
	// =====================================================================================================================
	void FCityGeo::BuildIntersection()
	{
		auto SignalHead = [&](float S, float Lat, float Zc, bool bFront, bool bGreen, float Scale = 1.f)
		{
			Box(Paint, S, Lat, Zc, 0.15f * Scale, 0.24f * Scale, 0.66f * Scale, FLinearColor(0.025f, 0.03f, 0.035f));
			Box(Paint, S, Lat, Zc + 0.68f * Scale, 0.17f * Scale, 0.27f * Scale, 0.045f * Scale, C_PoleLight);
			Box(Paint, S, Lat, Zc - 0.68f * Scale, 0.17f * Scale, 0.27f * Scale, 0.045f * Scale, C_PoleLight);
			const float SL = S + (bFront ? -0.175f : 0.175f) * Scale;
			GlowFront(SL, Lat - 0.115f * Scale, Lat + 0.115f * Scale, Zc + 0.34f * Scale, Zc + 0.52f * Scale, bGreen ? G_RedDim : G_Red, bFront);
			GlowFront(SL, Lat - 0.115f * Scale, Lat + 0.115f * Scale, Zc - 0.09f * Scale, Zc + 0.09f * Scale, G_AmberDim, bFront);
			GlowFront(SL, Lat - 0.115f * Scale, Lat + 0.115f * Scale, Zc - 0.52f * Scale, Zc - 0.34f * Scale, bGreen ? G_Green : G_GreenDim, bFront);
		};
		auto Pole = [&](float S, float Lat, float H)
		{
			Box(Conc, S, Lat, 0.42f, 0.36f, 0.36f, 0.42f, FLinearColor::White, 1.0f);
			Box(Paint, S, Lat, 0.85f, 0.30f, 0.30f, 0.06f, C_PoleLight);
			Box(Paint, S, Lat, 0.5f * (H + 0.9f), 0.11f, 0.11f, 0.5f * (H - 0.9f), C_Pole);
		};
		// far-right overhead pole (our direction): green
		{
			const float S = CrossS + CrossHalf + 4.4f, L0 = 10.6f;
			Pole(S, L0, 7.2f);
			Box(Paint, S, 6.65f, 6.74f, 0.075f, 3.95f, 0.075f, C_Pole);
			Box(Paint, S, 10.55f, 6.62f, 0.085f, 0.11f, 0.24f, C_Pole);
			SignalHead(S - 0.02f, 3.75f, 5.92f, true, true);
			Box(Paint, S - 0.02f, 3.75f, 6.66f, 0.05f, 0.06f, 0.10f, C_Pole);
			// pedestrian signal + pole-top head
			SignalHead(S - 0.02f, L0 - 0.02f, 3.42f, true, true, 0.62f);
			Box(Paint, S, L0 - 0.20f, 2.20f, 0.11f, 0.16f, 0.24f, FLinearColor(0.03f, 0.035f, 0.04f));
			GlowFront(S - 0.125f, L0 - 0.29f, L0 - 0.11f, 2.12f, 2.32f, G_Red, true);
		}
		// far-left overhead pole (oncoming direction faces +T): green
		{
			const float S = CrossS + CrossHalf + 4.4f, L0 = -10.6f;
			Pole(S, L0, 7.2f);
			Box(Paint, S, -6.65f, 6.74f, 0.075f, 3.95f, 0.075f, C_Pole);
			Box(Paint, S, -10.55f, 6.62f, 0.085f, 0.11f, 0.24f, C_Pole);
			SignalHead(S + 0.02f, -3.75f, 5.92f, false, true);
			Box(Paint, S + 0.02f, -3.75f, 6.66f, 0.05f, 0.06f, 0.10f, C_Pole);
			SignalHead(S + 0.02f, L0 + 0.02f, 3.42f, false, true, 0.62f);
		}
		// near-right pole (before the crossing): red for our direction (far side shows green — near side is a pedestrian pole)
		{
			const float S = CrossS - CrossHalf - 8.9f, L0 = 10.5f;
			Pole(S, L0, 5.2f);
			SignalHead(S - 0.02f, L0 - 0.02f, 3.45f, true, false, 0.68f);
			Box(Paint, S, L0 - 0.20f, 2.10f, 0.11f, 0.16f, 0.24f, FLinearColor(0.03f, 0.035f, 0.04f));
			GlowFront(S - 0.125f, L0 - 0.29f, L0 - 0.11f, 2.22f, 2.42f, G_Green, true);
		}
		// near-left pole
		{
			const float S = CrossS - CrossHalf - 8.9f, L0 = -10.5f;
			Pole(S, L0, 5.2f);
			SignalHead(S + 0.02f, L0 + 0.02f, 3.45f, false, false, 0.68f);
		}
		// street-name signs on poles
		auto StreetSign = [&](int32 Id, float S, float Side)
		{
			const float LatC = Side * 12.55f;
			Box(Paint, S, LatC, 1.9f, 0.06f, 0.06f, 1.85f, C_Pole);
			Box(Paint, S, LatC, 0.35f, 0.22f, 0.22f, 0.20f, C_Stone);
			const FCitySignDef& SD = GCitySignDefs[Id];
			const float W = 2.9f, H = W / SD.Aspect;
			// backing board
			Box(Paint, S - 0.08f, LatC, 3.55f, 0.045f, W * 0.5f + 0.08f, H * 0.5f + 0.08f, C_WhiteTrim);
			SignFront(Id, S - 0.14f, LatC - W * 0.5f, LatC + W * 0.5f, 3.55f - H * 0.5f, true);
		};
		StreetSign(CS_StreetA, CrossS - CrossHalf - 8.9f + 0.9f, -1);
		StreetSign(CS_StreetB, 606.f, +1);
		StreetSign(CS_StreetC, 86.f, -1);
	}

	// =====================================================================================================================
	//  RIVERSIDE: promenade + railings, 滨江码头 pier pavilion, river water, moored cruise boat, far bank & skyline
	// =====================================================================================================================
	void FCityGeo::BuildRiverside()
	{
		const float SEnd = L + 84.f;
		// ----- promenade paving from lat -9 to -20 (plus the wedge at the pier bend, S 540..584) at z=0.17
		for (float S = 540.f; S < SEnd; S += 6.f)
		{
			const float E = FMath::Min(S + 6.f, SEnd);
			Box(Conc, 0.5f * (S + E), -14.5f, 0.085f, 0.5f * (E - S) + 0.05f, 5.52f, 0.085f, FLinearColor::White, 2.0f);
		}
		// wedge around 滨江码头: concrete quads from -20 out to the bank line
		for (float S = 540.f; S < 586.f; S += 4.f)
		{
			const float b0 = NearBank(S), b1 = NearBank(S + 4.f);
			Conc.AddQuad(At(S, FMath::Min(b0, b1) - 0.15f, 0.172f), At(S + 4.f, FMath::Min(b0, b1) - 0.15f, 0.172f), At(S + 4.f, -19.8f, 0.172f), At(S, -19.8f, 0.172f),
				FVector2D(0, S / 3.f), FVector2D(0, (S + 4.f) / 3.f), FVector2D(6.f, (S + 4.f) / 3.f), FVector2D(6.f, S / 3.f), FLinearColor::White);
		}
		// stone bank edge + railing posts/rails along the bank line
		{
			float PrevS = 544.f;
			float PrevB = NearBank(PrevS) + 0.30f;
			for (float S = 548.f; S <= L + 66.f; S += 4.f)
			{
				const float B = NearBank(S) + 0.30f;
				const float MS = 0.5f * (PrevS + S), MB = 0.5f * (PrevB + B);
				const float Len = 0.5f * FVector2D::Distance(FVector2D(PrevS, PrevB), FVector2D(S, B)) + 0.12f;
				const float YawOff = FMath::Atan2(B - PrevB, S - PrevS);
				// low stone cap (using a rotated box so it follows the diagonal bank)
				Paint.AddBox(FTransform(FQuat(FVector(0, 0, 1), Fr(MS).Yaw + YawOff), FVector(At(MS, MB, 0.30f).X, At(MS, MB, 0.30f).Y, 30.f)), FVector(28.f, Len * 100.f, 22.f), C_Stone, 1.6f);
				// railing: posts every 4 m, two rails
				Box(Paint, S, B, 1.12f, 0.055f, 0.055f, 0.62f, C_Pole);
				Paint.AddBox(FTransform(FQuat(FVector(0, 0, 1), Fr(MS).Yaw + YawOff), FVector(At(MS, MB, 1.44f).X, At(MS, MB, 1.44f).Y, 144.f)), FVector(4.f, Len * 100.f, 3.4f), C_Pole, 1.f);
				Paint.AddBox(FTransform(FQuat(FVector(0, 0, 1), Fr(MS).Yaw + YawOff), FVector(At(MS, MB, 0.92f).X, At(MS, MB, 0.92f).Y, 92.f)), FVector(3.f, Len * 100.f, 2.4f), C_Pole, 1.f);
				if (FMath::Fmod(S, 16.f) < 0.5f)
				{
					// stone lantern post every 16 m
					Box(Paint, S, B, 1.00f, 0.14f, 0.14f, 0.86f, C_Stone);
					Box(Glow, S, B, 1.98f, 0.14f, 0.14f, 0.14f, G_Lantern * 0.85f);
					Box(Paint, S, B, 2.18f, 0.20f, 0.20f, 0.06f, C_RoofDark);
				}
				PrevS = S; PrevB = B;
			}
		}

		// ----- river water: from the near bank out to lat -240 (the concrete wedge covers the bulge; water passes underneath)
		{
			const float WEnd = SEnd + 26.f;
			for (float S = 540.f; S < WEnd; S += 9.f)
			{
				const float E = FMath::Min(S + 9.f, WEnd);
				for (int32 c = 0; c < 4; ++c)
				{
					const float L0 = -20.f + (-240.f + 20.f) * c / 4.f, L1 = -20.f + (-240.f + 20.f) * (c + 1) / 4.f;
					WaterB.AddQuad(At(S, L0, -2.2f), At(E, L0, -2.2f), At(E, L1, -2.2f), At(S, L1, -2.2f),
						FVector2D(S / 46.f, L0 / 46.f), FVector2D(E / 46.f, L0 / 46.f), FVector2D(E / 46.f, L1 / 46.f), FVector2D(S / 46.f, L1 / 46.f), FLinearColor::White);
				}
			}
		}

		// ----- sun-glitter on the water + elongated skyline reflections under the far bank (M_CityGlow, unlit, z = -2.12)
		{
			FRandomStream W(91207);
			for (int32 i = 0; i < 190; ++i)
			{
				const float S0 = 550.f + W.FRand() * 440.f;
				const float Lat0 = -22.f - W.FRand() * 205.f;
				const float Len = 1.6f + W.FRand() * 7.5f;
				const float Wid = 0.22f + W.FRand() * 0.45f;
				const float T = W.FRand();
				FLinearColor Col;
				if (T < 0.62f) Col = FLinearColor(0.88f + W.FRand() * 0.12f, 0.68f + W.FRand() * 0.14f, 0.42f + W.FRand() * 0.12f) * (0.55f + 0.45f * W.FRand());
				else if (T < 0.86f) Col = FLinearColor(0.52f, 0.60f, 0.68f) * (0.45f + 0.35f * W.FRand());
				else Col = FLinearColor(0.06f, 0.10f, 0.12f) * (0.6f + 0.4f * W.FRand());
				if (Lat0 > NearBank(S0) - 2.5f) continue;
				const float A = W.FRand() * 0.9f - 0.45f;
				const float dS = FMath::Cos(A), dL = FMath::Sin(A);
				Glow.AddQuad(At(S0, Lat0, -2.12f), At(S0 + Len * dS, Lat0 + Len * dL, -2.12f), At(S0 + Len * dS, Lat0 + dL + Wid, -2.12f), At(S0, Lat0 + Wid, -2.12f),
					FVector2D(0, 0), FVector2D(1, 0), FVector2D(1, 1), FVector2D(0, 1), Col);
			}
			for (int32 i = 0; i < 24; ++i)
			{
				const float S0 = 552.f + i * 17.5f + W.FRand() * 7.f;
				const float Len = 22.f + W.FRand() * 28.f;
				const float Wid = 1.6f + W.FRand() * 2.6f;
				const float T = W.FRand();
				FLinearColor Col = T < 0.50f ? FLinearColor(1.0f, 0.70f, 0.36f) : (T < 0.78f ? FLinearColor(0.55f, 0.78f, 0.95f) : (T < 0.90f ? FLinearColor(1.0f, 0.30f, 0.20f) : FLinearColor(1.0f, 0.40f, 0.60f)));
				Col = Col * (0.26f + 0.26f * W.FRand());
				const float L0 = -239.f, L1 = L0 + Len;
				Glow.AddQuad(At(S0, L0, -2.11f), At(S0 + Wid, L0, -2.11f), At(S0 + Wid * 0.8f, L1, -2.11f), At(S0 + Wid * 0.2f, L1, -2.11f),
					FVector2D(0, 0), FVector2D(1, 0), FVector2D(1, 1), FVector2D(0, 1), Col);
			}
			// a darker band of reflected embankment shadow along the near bank, so the water meets the quay cleanly
			for (float S = 544.f; S < L + 60.f; S += 8.f)
			{
				const float E = FMath::Min(S + 8.f, L + 60.f);
				const float B0 = NearBank(S) - 0.35f, B1 = NearBank(S) - 2.6f;
				Glow.AddQuad(At(S, B0, -2.14f), At(E, B0, -2.14f), At(E, B1, -2.14f), At(S, B1, -2.14f), FVector2D(0, 0), FVector2D(1, 0), FVector2D(1, 1), FVector2D(0, 1), FLinearColor(0.10f, 0.105f, 0.085f));
			}
		}

		// ----- 滨江码头 pier pavilion on the plaza (S 552..570, lat -27..-38)
		{
			const float PS0 = 551.5f, PS1 = 570.5f, PM = 0.5f * (PS0 + PS1), PL = -32.5f;
			// wooden deck + step
			Box(Paint, PM, PL, 0.30f, 9.6f, 5.6f, 0.13f, C_Wood, 1.2f);
			Box(Paint, PS0 + 0.9f, PL, 0.22f, 0.5f, 5.6f, 0.10f, C_WoodDark, 1.2f);
			for (float S = PS0 + 1.2f; S < PS1 - 0.8f; S += 1.8f) Box(Paint, S, PL, 0.44f, 0.04f, 5.55f, 0.012f, C_WoodDark, 1.f);
			// 4 main posts
			for (int32 a = 0; a < 2; ++a) for (int32 b = 0; b < 2; ++b)
			{
				const float SP = a == 0 ? PS0 + 2.2f : PS1 - 2.2f;
				const float LP = b == 0 ? PL - 3.9f : PL + 3.9f;
				Box(Paint, SP, LP, 1.95f, 0.19f, 0.19f, 1.55f, C_Terracotta * 0.8f);
				Box(Paint, SP, LP, 0.55f, 0.30f, 0.30f, 0.28f, C_Stone);
			}
			// beams + roof (layered dark teal tiles, ridge, upturned tips)
			Box(Paint, PM, PL, 3.55f, 9.9f, 4.5f, 0.12f, C_RoofDark);
			Box(Paint, PM, PL, 3.86f, 8.9f, 3.5f, 0.22f, FLinearColor(0.035f, 0.085f, 0.09f));
			Box(Paint, PM, PL, 4.13f, 7.9f, 2.3f, 0.16f, C_RoofDark);
			Box(Paint, PM, PL, 4.34f, 8.3f, 0.16f, 0.10f, C_Gold);
			for (int32 a = 0; a < 2; ++a)
			{
				const float SE = a == 0 ? PS0 - 0.35f : PS1 + 0.35f;
				Box(Paint, SE, PL, 4.08f, 0.45f, 0.55f, 0.10f, C_Gold);
				Box(Paint, SE, PL - 2.6f, 4.22f, 0.16f, 0.16f, 0.22f, C_Gold);
				Box(Paint, SE, PL + 2.6f, 4.22f, 0.16f, 0.16f, 0.22f, C_Gold);
			}
			// hanging lanterns under the pavilion + warm light
			for (int32 k = -1; k <= 1; ++k)
			{
				Box(Paint, PM, PL + k * 2.8f, 3.22f, 0.035f, 0.035f, 0.28f, C_Pole);
				Box(Glow, PM, PL + k * 2.8f, 2.80f, 0.20f, 0.20f, 0.24f, G_Lantern * 0.95f);
				Box(Paint, PM, PL + k * 2.8f, 3.05f, 0.12f, 0.12f, 0.045f, C_Gold);
				Box(Glow, PM - 2.6f, PL + k * 2.8f, 2.48f, 0.10f, 0.10f, 0.15f, G_WarmA);
				Box(Glow, PM + 2.6f, PL + k * 2.8f, 2.48f, 0.10f, 0.10f, 0.15f, G_WarmA);
			}
			// 滨江码头 sign board on the roof, facing approaching traffic
			Box(Paint, PS0 + 0.15f, PL, 5.10f, 0.10f, 3.25f, 0.72f, C_DarkTrim);
			Box(Paint, PS0 + 0.45f, PL - 2.6f, 4.55f, 0.07f, 0.07f, 0.55f, C_Pole);
			Box(Paint, PS0 + 0.45f, PL + 2.6f, 4.55f, 0.07f, 0.07f, 0.55f, C_Pole);
			SignFront(CS_Pier, PS0 + 0.01f, PL - 3.0f, PL + 3.0f, 4.58f, true);
			// railings around the deck
			for (int32 b = -1; b <= 1; b += 2)
			{
				for (float S = PS0 + 0.7f; S < PS1 - 0.5f; S += 2.2f) Box(Paint, S, PL + b * 5.35f, 0.92f, 0.05f, 0.05f, 0.52f, C_WoodDark);
				Box(Paint, PM, PL + b * 5.35f, 1.40f, 9.2f, 0.06f, 0.055f, C_Wood);
			}
			AddLampLight(PM, PL, 3.0f, FLinearColor(1.0f, 0.70f, 0.40f), 240.f, 1600.f);
			AddLampLight(PM - 2.6f, PL, 2.3f, FLinearColor(1.0f, 0.74f, 0.44f), 120.f, 1000.f);
		}

		// ----- river cruise boat moored on the river (S≈690, lat -52)
		{
			const float BS = 690.f, BL = -52.f;
			const FShanhaiRouteFrame Fb = Fr(BS);
			const float Yaw = Fb.Yaw + 0.30f;
			const FQuat Q(FVector(0, 0, 1), Yaw);
			auto BB = [&](FShanhaiMeshBuf& B, float Along, float Across, float Z, float HA, float HC, float HZ, const FLinearColor& Col)
			{
				const FVector2D P = Fb.Pos + Fb.Tangent * Along + Fb.Right * (BL + Across);
				B.AddBox(FTransform(Q, FVector(P.X * 100.f, P.Y * 100.f, Z * 100.f)), FVector(HC * 100.f, HA * 100.f, HZ * 100.f), Col, 2.f);
			};
			const FLinearColor Hull(0.055f, 0.10f, 0.17f), White(0.86f, 0.84f, 0.78f), Red(0.62f, 0.11f, 0.07f), Wood(0.30f, 0.20f, 0.11f), Dark(0.035f, 0.045f, 0.06f);
			// hull (waterline z=-2.2)
			BB(Paint, 0.f, 0.f, -1.70f, 11.2f, 2.75f, 0.70f, Hull);
			BB(Paint, 0.f, 0.f, -0.92f, 11.5f, 2.86f, 0.14f, White);
			BB(Paint, 0.f, 0.f, -1.32f, 11.4f, 2.82f, 0.10f, Red);
			BB(Paint, 9.2f, 0.f, -0.72f, 2.3f, 2.20f, 0.34f, White);   // bow deck
			BB(Paint, 0.f, 0.f, -0.50f, 10.6f, 2.62f, 0.10f, Wood);    // main deck
			// lower cabin
			BB(Paint, -1.5f, 0.f, 0.80f, 8.6f, 2.30f, 1.20f, White);
			BB(Paint, -1.5f, 0.f, 1.98f, 8.8f, 2.36f, 0.10f, Red);
			for (int32 k = 0; k < 6; ++k)
			{
				const float Al = -8.4f + k * 2.5f;
				BB(Glow, Al + 0.85f, 2.29f, 0.92f, 0.82f, 0.03f, 0.42f, k % 3 == 2 ? G_WarmB : G_WarmA);
				BB(Glow, Al + 0.85f, -2.29f, 0.92f, 0.82f, 0.03f, 0.42f, k % 3 == 2 ? G_WarmB : G_WarmA);
			}
			// upper deck: open railing + roof canopy
			BB(Paint, -1.5f, 0.f, 2.06f, 8.0f, 2.15f, 0.05f, Wood);
			for (int32 b = -1; b <= 1; b += 2)
			{
				for (int32 k = 0; k < 8; ++k) BB(Paint, -9.0f + k * 2.1f, b * 2.15f, 2.48f, 0.045f, 0.045f, 0.38f, C_PoleLight);
				BB(Paint, -1.6f, b * 2.15f, 2.88f, 8.0f, 0.055f, 0.05f, C_PoleLight);
			}
			BB(Paint, -1.5f, 0.f, 3.22f, 8.2f, 2.35f, 0.10f, Red);
			BB(Paint, -1.5f, 0.f, 3.40f, 7.6f, 1.9f, 0.10f, White);
			for (int32 k = 0; k < 5; ++k) BB(Glow, -8.2f + k * 3.2f, 0.f, 3.14f, 0.55f, 0.16f, 0.045f, G_LampWarm);
			// wheelhouse + funnel + mast + flag
			BB(Paint, 7.2f, 0.f, 2.55f, 1.35f, 1.70f, 0.80f, White);
			BB(Paint, 7.2f, 0.f, 3.40f, 1.45f, 1.80f, 0.10f, Red);
			BB(Glow, 8.50f, 0.f, 2.85f, 0.045f, 1.38f, 0.32f, G_GlassB);
			BB(Glow, 7.2f, 1.70f, 2.85f, 0.9f, 0.03f, 0.28f, G_WarmB);
			BB(Glow, 7.2f, -1.70f, 2.85f, 0.9f, 0.03f, 0.28f, G_WarmB);
			BB(Paint, 3.6f, 0.f, 4.35f, 0.55f, 0.50f, 0.90f, Red);       // funnel
			BB(Paint, 3.6f, 0.f, 5.30f, 0.60f, 0.55f, 0.09f, Dark);
			BB(Paint, 9.8f, 0.f, 1.60f, 0.06f, 0.06f, 1.05f, C_PoleLight); // bow mast
			BB(Glow, 9.8f, 0.f, 2.72f, 0.11f, 0.11f, 0.11f, G_LampWarm);
			BB(Paint, -9.9f, 0.f, 0.2f, 0.10f, 0.10f, 1.3f, C_PoleLight);
			BB(Paint, -9.6f, 0.f, 1.45f, 0.42f, 0.02f, 0.28f, Red);       // flag
			// lifebuoys / benches on the deck
			BB(Glow, 0.5f, 2.34f, 2.48f, 0.22f, 0.02f, 0.22f, FLinearColor(1.0f, 0.36f, 0.08f));
			AddLampLight(BS, BL - 1.f, -0.2f, FLinearColor(1.0f, 0.72f, 0.42f), 260.f, 1900.f);
		}

		// ----- riverside planting: willows along the bank, ginkgo/camphor on the promenade
		{
			for (float S = 566.f; S < L + 46.f; S += 31.f)
			{
				const int32 k = (int32)((S - 566.f) / 31.f);
				const float LatW = NearBank(S) + 3.6f;
				TreeWillow.Add(FTransform(FRotator(0, (float)((k * 53 + 20) % 360), 0), At(S, LatW, 0.18f), FVector(0.92f + 0.04f * (k % 3))));
			}
			for (float S = 578.f; S < L + 52.f; S += 26.f)
			{
				const int32 k = (int32)((S - 578.f) / 26.f);
				const FTransform Xf(FRotator(0, (float)((k * 71 + 40) % 360), 0), At(S + 10.f, -12.9f, 0.18f), FVector(0.52f + 0.03f * (k % 3)));
				if (k % 2 == 0) TreeGinkgo.Add(Xf); else TreeCamphor.Add(Xf);
			}
			// M3.2 street life: the old vertex-coloured riverside benches are replaced by real painted wooden benches
			// facing the river at lat -15.0 every 54 m from S=600 (BuildStreetLife), so the promenade stays walkable.
		}
	}

	// =====================================================================================================================
	//  滨江生鲜市场 (S 798..846), outdoor produce stalls, 滨江生鲜 store + 城配月台 + AdFresh rooftop billboard (S 852..912)
	// =====================================================================================================================
	void FCityGeo::BuildMarket()
	{
		FRandomStream R(55217);
		const FLinearColor MGreen(0.022f, 0.135f, 0.09f), MGreenHi(0.05f, 0.22f, 0.15f), MCream(0.86f, 0.80f, 0.66f), MWood(0.28f, 0.18f, 0.10f), MDark(0.055f, 0.065f, 0.06f), MOrange(0.95f, 0.40f, 0.10f);

		// ---------------- 滨江生鲜市场 (market hall, S 798..846, facade 16.4, depth 22, H 9.8)
		{
			const float S0 = 798.f, S1 = 846.f, SM = 822.f, W = S1 - S0, Fl = 16.4f, Dep = 22.f, H = 9.8f;
			Box(Paint, SM, Fl + Dep * 0.5f, H * 0.5f, W * 0.5f, Dep * 0.5f, H * 0.5f, MCream, 2.5f);
			// green base + green cornice band
			Box(Paint, SM, Fl - 0.10f, 0.62f, W * 0.5f + 0.03f, 0.14f, 0.62f, MGreen);
			Box(Paint, SM, Fl - 0.14f, H - 0.55f, W * 0.5f + 0.10f, 0.17f, 0.55f, MGreen);
			Box(Paint, SM, Fl + Dep * 0.5f, H + 0.15f, W * 0.5f + 0.3f, Dep * 0.5f + 0.3f, 0.16f, MGreenHi);
			// big fascia sign 滨江生鲜市场 (green, 14 m)
			SignFacade(CS_MarketHall, SM, 15.6f, +1, Fl - 0.30f, 6.15f);
			Box(Paint, SM, Fl - 0.22f, 6.10f, W * 0.5f, 0.10f, 2.55f, MGreen);
			Box(Paint, SM, Fl - 0.28f, 8.72f, W * 0.5f, 0.08f, 0.07f, MOrange);
			// glazed produce hall front (warm interior panes) with green frames
			for (int32 p = 0; p < 14; ++p)
			{
				const float PA = 799.6f + p * 3.28f + 0.10f, PB = 799.6f + (p + 1) * 3.28f - 0.10f;
				const float T = R.FRand();
				FLinearColor GC = T < 0.45f ? G_WarmA : (T < 0.75f ? G_WarmB : (T < 0.9f ? G_WarmC * 0.86f : G_CoolA * 0.75f));
				GlowFace(PA, PB, +1, Fl - 0.04f, 0.62f, 3.85f, GC);
				Box(Paint, 799.6f + p * 3.28f, Fl - 0.09f, 2.25f, 0.085f, 0.11f, 1.65f, MGreen);
			}
			Box(Paint, SM, Fl - 0.10f, 2.28f, W * 0.5f, 0.11f, 0.055f, MGreenHi);
			// canopy over the front walkway (lat 13.5..16.4), with posts
			Box(Paint, SM, 15.0f, 4.06f, 23.2f, 1.48f, 0.09f, MGreen);
			Box(Paint, SM, 13.54f, 3.99f, 23.2f, 0.075f, 0.13f, MOrange);
			for (float Sc = 800.6f; Sc < 846.f; Sc += 7.6f) Box(Paint, Sc, 13.66f, 2.10f, 0.09f, 0.09f, 1.92f, MCream);
			for (int32 k = 0; k < 5; ++k) Box(Glow, 803.2f + k * 8.f, 14.8f, 3.96f, 0.8f, 0.34f, 0.03f, G_LampWarm);
			// roof vents + small green roof tank
			Box(Paint, 808.f, 26.f, 9.8f + 0.55f, 0.9f, 0.9f, 0.55f, MGreenHi);
			Box(Paint, 834.f, 25.f, 9.8f + 0.7f, 1.4f, 1.1f, 0.7f, MCream);
			Box(Paint, 834.f, 25.f, 10.7f, 1.5f, 1.2f, 0.12f, MGreen);
			// warm interior light
			AddLampLight(822.f, 13.0f, 3.6f, FLinearColor(1.0f, 0.72f, 0.42f), 240.f, 1600.f);
		}

		// ---------------- outdoor produce stalls in front of the market hall (S 801..843, lat ≈ 11.2)
		{
			const FLinearColor CanA(0.95f, 0.38f, 0.10f), CanB(0.18f, 0.42f, 0.26f), CanC(0.84f, 0.72f, 0.42f), Cream2(0.90f, 0.86f, 0.76f);
			const FLinearColor CrateCols[6] = { FLinearColor(0.85f, 0.20f, 0.08f), FLinearColor(0.95f, 0.52f, 0.08f), FLinearColor(0.30f, 0.55f, 0.12f), FLinearColor(0.86f, 0.74f, 0.20f), FLinearColor(0.42f, 0.16f, 0.38f), FLinearColor(0.20f, 0.50f, 0.30f) };
			for (int32 k = 0; k < 5; ++k)
			{
				const float S = 804.5f + k * 8.2f, Lat = 11.25f;
				const FLinearColor Can = (k % 2 == 0) ? CanA : CanB;
				// table + cloth
				Box(Paint, S, Lat, 0.62f, 1.55f, 0.82f, 0.44f, MWood, 1.f);
				Box(Paint, S, Lat, 1.07f, 1.62f, 0.88f, 0.05f, Cream2, 1.f);
				// posts
				for (int32 a = -1; a <= 1; a += 2) for (int32 b = -1; b <= 1; b += 2) Box(Paint, S + a * 1.52f, Lat + b * 0.82f, 1.70f, 0.045f, 0.045f, 0.62f, C_PoleLight);
				// striped canopy: alternating strips
				for (int32 st = 0; st < 5; ++st)
				{
					Box(Paint, S, Lat - 1.02f + st * 0.51f, 2.38f, 1.78f, 0.255f, 0.07f, (st % 2 == 0) ? Can : Cream2);
				}
				Box(Paint, S, Lat, 2.28f, 1.82f, 1.28f, 0.04f, Can * 0.8f);
				// produce crates on the counter
				for (int32 c = 0; c < 5; ++c)
				{
					const float cs = S - 1.15f + c * 0.58f;
					Box(Paint, cs, Lat - 0.12f, 1.22f, 0.25f, 0.30f, 0.12f, FLinearColor(0.40f, 0.28f, 0.14f), 0.6f);
					Box(Paint, cs, Lat - 0.12f, 1.37f, 0.23f, 0.28f, 0.085f, CrateCols[(k + c) % 6], 0.6f);
				}
				// price board + small lamp
				Box(Paint, S + 1.25f, Lat + 0.55f, 2.10f, 0.26f, 0.04f, 0.20f, Cream2);
				Box(Glow, S, Lat - 0.2f, 2.27f, 0.32f, 0.12f, 0.035f, G_LampWarm);
			}
			AddLampLight(820.f, 11.0f, 2.4f, FLinearColor(1.0f, 0.72f, 0.42f), 160.f, 1100.f);
		}

		// ---------------- 滨江生鲜 store + 城配月台 (S 852..912, facade 14.3, depth 20, H 11.8)
		// Layout (M2.3 iter-2): west shopfront bays (852..869) → 城配月台 loading bay + canopy (869..895) → hero 滨江生鲜
		// frontage with the big sign, bright glazing and entrance (895..912). The chase camera for the bay shot sits at
		// S≈878, so the hero sign now sits AHEAD of the truck and reads clearly above the canopy edge.
		{
			const float S0 = 852.f, S1 = 912.f, SM = 882.f, W = S1 - S0, Fl = 14.3f, Dep = 20.f, H = 11.8f;
			// body: cream walls, green base, green fascia band, cream parapet
			Box(Paint, SM, Fl + Dep * 0.5f, H * 0.5f, W * 0.5f, Dep * 0.5f, H * 0.5f, MCream, 2.5f);
			Box(Paint, SM, Fl - 0.10f, 0.42f, W * 0.5f + 0.03f, 0.15f, 0.42f, MGreen);
			Box(Paint, SM, Fl - 0.16f, 6.72f, W * 0.5f + 0.05f, 0.19f, 1.82f, MGreen);
			Box(Paint, SM, Fl - 0.18f, 8.56f, W * 0.5f + 0.06f, 0.20f, 0.075f, MOrange);
			Box(Paint, SM, Fl - 0.18f, 4.88f, W * 0.5f + 0.06f, 0.20f, 0.075f, MOrange);
			Box(Paint, SM, Fl + Dep * 0.5f, H + 0.14f, W * 0.5f + 0.3f, Dep * 0.5f + 0.3f, 0.16f, MGreenHi);
			// top-floor window band (z 9.05..10.75): 11 windows, some lit
			for (int32 c = 0; c < 11; ++c)
			{
				const float Sc = 855.2f + c * 5.05f;
				const float T = R.FRand();
				GlowFace(Sc - 1.75f, Sc + 1.75f, +1, Fl - 0.04f, 9.05f, 10.75f, T < 0.35f ? (R.FRand() < 0.7f ? PickWarm(R) : G_CoolA * 0.8f) : PickGlass(R));
				Box(Paint, Sc, Fl - 0.09f, 8.98f, 1.88f, 0.13f, 0.075f, MGreen);
				Box(Paint, Sc, Fl - 0.09f, 10.82f, 1.88f, 0.13f, 0.075f, MGreen);
				Box(Paint, Sc, Fl - 0.07f, 9.9f, 0.045f, 0.08f, 0.9f, MGreen);
			}
			// timber slat accents at both ends of the upper wall
			for (int32 e = 0; e < 2; ++e)
			{
				const float Se = e == 0 ? 854.2f : 909.8f;
				for (int32 k = 0; k < 5; ++k) Box(Paint, Se, Fl - 0.07f, 9.0f + k * 0.44f, 0.14f, 0.06f, 0.16f, MWood);
			}

			// ---- west shopfront (S 853.4..868.6): 6 warm panes + green awning + vertical blade
			for (int32 p = 0; p < 6; ++p)
			{
				const float PA = 853.4f + p * 2.56f + 0.09f, PB = 853.4f + (p + 1) * 2.56f - 0.09f;
				const float T = R.FRand();
				FLinearColor GC = T < 0.38f ? G_WarmA : (T < 0.66f ? G_WarmB : (T < 0.85f ? G_WarmC * 0.84f : G_CoolA * 0.8f));
				GlowFace(PA, PB, +1, Fl - 0.04f, 0.55f, 4.18f, GC);
				GlowFace(PA + 0.12f, PB - 0.12f, +1, Fl - 0.055f, 0.62f, 1.20f, G_WarmB * 0.55f);
				if (p > 0) Box(Paint, 853.4f + p * 2.56f, Fl - 0.08f, 2.36f, 0.075f, 0.12f, 1.86f, MCream);
			}
			// green awning over the west shopfront
			Box(Paint, 861.0f, 13.55f, 4.34f, 7.6f, 0.72f, 0.075f, MGreenHi);
			Box(Paint, 861.0f, 12.86f, 4.19f, 7.6f, 0.055f, 0.15f, MGreen);
			for (float Sa = 854.4f; Sa < 868.4f; Sa += 3.4f) Box(Paint, Sa, 13.14f, 2.2f, 0.055f, 0.055f, 2.0f, C_PoleLight);
			// vertical 滨江生鲜 blade near the upstream corner
			{
				const float BS = 854.4f, BLat = Fl - 1.40f;
				const FCitySignDef& SD = GCitySignDefs[CS_VFresh];
				const float BH = 3.15f, BW = BH * SD.Aspect;
				Box(Paint, BS, BLat, 5.40f + BH * 0.5f, 0.15f, BW * 0.5f + 0.10f, BH * 0.5f + 0.10f, MGreen);
				SignFront(CS_VFresh, BS - 0.17f, BLat - BW * 0.5f, BLat + BW * 0.5f, 5.40f, true);
				SignFront(CS_VFresh, BS + 0.17f, BLat - BW * 0.5f, BLat + BW * 0.5f, 5.40f, false);
				Box(Paint, BS, Fl - 0.72f, 7.75f, 0.05f, 0.62f, 0.05f, C_Pole);
				Box(Paint, BS, Fl - 0.72f, 5.80f, 0.05f, 0.62f, 0.05f, C_Pole);
			}

			// ---- 城配月台 loading bay: platform lat 9.5..13.7, S 871..895; doors at S 879 & 888; canopy over lat 10.6..14.4
			Box(Conc, 883.f, 11.6f, 0.575f, 12.0f, 2.10f, 0.575f, FLinearColor::White, 1.8f);
			Box(Paint, 883.f, 9.57f, 1.12f, 11.85f, 0.055f, 0.055f, C_YellowLine);
			Box(Paint, 883.f, 9.64f, 1.20f, 11.85f, 0.018f, 0.10f, FLinearColor(0.06f, 0.07f, 0.08f));
			for (int32 k = 0; k < 2; ++k)
			{
				const float Sd = 879.f + k * 9.f;
				Box(Paint, Sd, Fl - 0.06f, 2.88f, 1.98f, 0.07f, 1.68f, FLinearColor(0.06f, 0.065f, 0.07f));
				for (int32 r = 0; r < 6; ++r) Box(Paint, Sd, Fl - 0.11f, 1.50f + r * 0.53f, 1.95f, 0.035f, 0.045f, FLinearColor(0.14f, 0.15f, 0.165f));
				Box(Paint, Sd, Fl - 0.11f, 1.15f, 2.11f, 0.07f, 0.10f, MOrange);
				Box(Paint, Sd, Fl - 0.11f, 4.63f, 2.11f, 0.07f, 0.10f, MOrange);
				Box(Paint, Sd - 2.06f, Fl - 0.11f, 2.90f, 0.09f, 0.07f, 1.76f, MOrange);
				Box(Paint, Sd + 2.06f, Fl - 0.11f, 2.90f, 0.09f, 0.07f, 1.76f, MOrange);
				Box(Glow, Sd - 1.0f, Fl - 0.16f, 4.86f, 0.22f, 0.035f, 0.075f, FLinearColor(0.15f, 1.0f, 0.42f));
				for (int32 b = -1; b <= 1; b += 2) Box(Paint, Sd + b * 1.55f, 13.62f, 1.05f, 0.16f, 0.08f, 0.28f, FLinearColor(0.03f, 0.03f, 0.035f));
			}
			// canopy: slim roof slab (lat 10.6..14.4) + green fascia at its road edge + posts + ceiling lamps
			Box(Paint, 883.f, 12.50f, 5.83f, 12.3f, 1.90f, 0.11f, MGreenHi);
			Box(Paint, 883.f, 10.52f, 5.32f, 12.3f, 0.10f, 0.62f, MGreen);
			Box(Paint, 883.f, 10.52f, 5.98f, 12.3f, 0.12f, 0.055f, MOrange);
			for (float Sc = 872.2f; Sc < 895.f; Sc += 7.4f) Box(Paint, Sc, 10.68f, 2.86f, 0.11f, 0.11f, 2.70f, C_PoleLight);
			for (int32 k = 0; k < 4; ++k) Box(Glow, 875.4f + k * 5.2f, 12.35f, 5.70f, 0.95f, 0.46f, 0.035f, G_LampWarm);
			// 城配月台 sign on the canopy fascia (ahead-right of the bay camera)
			SignFacade(CS_Dock, 884.6f, 4.7f, +1, 10.40f, 4.96f);
			// crates & hand cart on the platform, just ahead of the truck
			{
				const FLinearColor CrateCols[5] = { FLinearColor(0.85f, 0.25f, 0.08f), FLinearColor(0.24f, 0.48f, 0.16f), FLinearColor(0.90f, 0.62f, 0.12f), FLinearColor(0.66f, 0.20f, 0.10f), FLinearColor(0.28f, 0.36f, 0.44f) };
				for (int32 k = 0; k < 8; ++k) Box(Paint, 891.4f + (k % 4) * 0.9f, 12.2f + (k / 4) * 0.86f, 1.15f + 0.27f + (k == 1 ? 0.54f : 0.f), 0.38f, 0.32f, 0.27f, CrateCols[k % 5], 0.6f);
				Box(Paint, 892.0f, 11.45f, 1.15f + 0.62f, 1.15f, 0.42f, 0.06f, C_PoleLight);
				Box(Paint, 893.15f, 11.45f, 1.15f + 0.95f, 0.05f, 0.40f, 0.36f, C_PoleLight);
				for (int32 k = -1; k <= 1; k += 2) Box(Paint, 892.0f, 11.45f + k * 0.36f, 1.15f + 0.18f, 0.16f, 0.05f, 0.16f, FLinearColor(0.03f, 0.03f, 0.035f));
			}

			// ---- east hero frontage (S 895.6..911.4): bright glazing + entrance portal + the big 滨江生鲜 sign above
			for (int32 p = 0; p < 6; ++p)
			{
				const float PA = 895.9f + p * 2.56f + 0.09f, PB = 895.9f + (p + 1) * 2.56f - 0.09f;
				const bool bEntrance = (p >= 2 && p <= 3);
				const float T = R.FRand();
				FLinearColor GC;
				if (bEntrance) GC = T < 0.55f ? G_CoolA * 0.92f : (T < 0.82f ? G_WarmC : G_WarmA);
				else GC = T < 0.42f ? G_WarmA : (T < 0.72f ? G_WarmB : (T < 0.88f ? G_WarmC * 0.86f : G_CoolA * 0.8f));
				GlowFace(PA, PB, +1, Fl - 0.04f, 0.55f, 4.18f, GC);
				GlowFace(PA + 0.12f, PB - 0.12f, +1, Fl - 0.055f, 0.62f, 1.24f, bEntrance ? G_GlassWarm : G_WarmB * 0.55f);
				if (p > 0) Box(Paint, 895.9f + p * 2.56f, Fl - 0.08f, 2.36f, 0.075f, 0.12f, 1.86f, MCream);
			}
			// entrance portal (inside the 2 central panes)
			Box(Paint, 900.95f, Fl - 0.14f, 2.45f, 0.13f, 0.20f, 2.0f, MGreen);
			Box(Paint, 905.35f, Fl - 0.14f, 2.45f, 0.13f, 0.20f, 2.0f, MGreen);
			Box(Paint, 903.15f, Fl - 0.14f, 4.40f, 2.30f, 0.22f, 0.13f, MGreen);
			// threshold strip + door handles
			Box(Paint, 903.15f, 13.9f, 0.19f, 2.3f, 0.45f, 0.035f, C_Stone);
			// hero sign 滨江生鲜 (15 m, riding the green fascia above the entrance, fully visible from the bay camera)
			SignFacade(CS_Fresh, 903.2f, 14.6f, +1, Fl - 0.42f, 5.30f);
			// a small 城配专线 sub-sign at the west end of the fascia (above the shopfront/awning)
			SignFit(CS_Logistics, 858.2f, 6.2f, 6.72f, +1, Fl - 0.42f);
			// produce display crates + A-board by the entrance (on the sidewalk in front of the store)
			{
				const FLinearColor CrateCols[5] = { FLinearColor(0.85f, 0.25f, 0.08f), FLinearColor(0.24f, 0.48f, 0.16f), FLinearColor(0.90f, 0.62f, 0.12f), FLinearColor(0.66f, 0.20f, 0.10f), FLinearColor(0.28f, 0.36f, 0.44f) };
				for (int32 k = 0; k < 6; ++k) Box(Paint, 897.4f + (k % 3) * 0.82f, 12.55f + (k / 3) * 0.72f, 0.64f + (k == 0 ? 0.36f : 0.f), 0.34f, 0.30f, 0.26f, CrateCols[k % 5], 0.6f);
				Box(Paint, 899.4f, 12.0f, 0.72f, 0.05f, 0.42f, 0.52f, MWood);
				Box(Paint, 899.4f, 12.0f, 1.28f, 0.035f, 0.40f, 0.26f, MCream);
				// warm glow spilling on the pavement: thin emissive strip under the fascia
				Box(Glow, 903.2f, Fl - 0.24f, 4.70f, 6.8f, 0.035f, 0.035f, G_WarmC * 0.8f);
			}

			// ---- rooftop billboard 早班鲜达 on the store roof, facing approaching traffic
			{
				SignFront(CS_AdFresh, 852.9f, 15.4f, 27.8f, 12.62f, true);
				Box(Paint, 853.4f, 21.6f, 12.82f, 0.17f, 6.35f, 2.15f, C_DarkTrim);
				Box(Paint, 853.25f, 17.2f, 12.0f, 0.12f, 0.12f, 0.72f, C_Pole);
				Box(Paint, 853.25f, 26.0f, 12.0f, 0.12f, 0.12f, 0.72f, C_Pole);
				Box(Glow, 853.12f, 21.6f, 12.02f, 0.035f, 5.4f, 0.04f, G_LampWarm);
			}

			// warm lights at the bay + storefront
			AddLampLight(878.f, 11.6f, 4.98f, FLinearColor(1.0f, 0.74f, 0.44f), 300.f, 1700.f);
			AddLampLight(888.f, 11.6f, 4.98f, FLinearColor(1.0f, 0.74f, 0.44f), 300.f, 1700.f);
			AddLampLight(875.5f, 12.8f, 3.4f, FLinearColor(1.0f, 0.76f, 0.46f), 210.f, 1300.f);
			AddLampLight(903.f, 12.6f, 3.6f, FLinearColor(1.0f, 0.76f, 0.46f), 230.f, 1400.f);
		}
	}

	// =====================================================================================================================
	//  STREET FURNITURE: lamp posts, banners, street trees, parked cars, city bus + bus stop, benches
	// =====================================================================================================================
	void FCityGeo::BuildFurniture()
	{
		// ---------------- lamp posts (both sides, every 28 m) with warm glowing heads, banners and point lights
		{
			const float Pitch = 28.f;
			for (float S = 24.f; S < L + 48.f; S += Pitch)
			{
				for (int32 Side = -1; Side <= 1; Side += 2)
				{
					if (S > CrossGap0 - 2.f && S < CrossGap1 + 2.f) continue;
					if (S > GateGap0 && S < GateGap1) continue;
					if (Side > 0 && S > 870.f && S < 900.f) continue;       // market dock canopy zone
					const float Lat = Side * 9.68f;
					Box(Paint, S, Lat, 0.42f, 0.20f, 0.20f, 0.25f, C_Stone);
					Box(Paint, S, Lat, 1.05f, 0.075f, 0.075f, 0.30f, C_Pole);
					Box(Paint, S, Lat, 3.70f, 0.075f, 0.075f, 2.45f, C_Pole);
					Box(Paint, S, Side * 8.80f, 6.78f, 0.065f, 0.95f, 0.065f, C_Pole);
					Box(Paint, S, Side * 7.90f, 6.72f, 0.36f, 0.21f, 0.075f, C_Pole);
					Box(Glow, S, Side * 7.90f, 6.625f, 0.30f, 0.155f, 0.028f, Side > 0 ? G_LampWarm : G_LampWarm * 0.95f);
					// small banner on every 4th lamp (山海城 vertical)
					const int32 K = FMath::RoundToInt(S / Pitch);
					if ((K % 4) == 1 && Side < 0 && S < 560.f)
					{
						Box(Paint, S - 0.05f, Lat - 0.09f, 5.05f, 0.49f, 0.035f, 1.06f, C_Navy);
						SignFacade(CS_VCity, S - 0.05f, 0.88f, -1, 9.50f, 3.96f);
					}
					const bool bLit = (S < 224.f) || (S > 760.f) || (S > 420.f && S < 560.f && (K % 2 == 0));
					if (bLit)
					{
						AddLampLight(S, Side * 7.9f, 6.45f, FLinearColor(1.0f, 0.74f, 0.44f), 150.f, 1600.f);
					}
				}
			}
		}

		// ---------------- street trees in square planters (sidewalk lat ±10.6)
		{
			auto Plant = [&](float S, float Lat, int32 Kind, float Scale, int32 Seed)
			{
				Box(Paint, S, Lat, 0.31f, 0.82f, 0.82f, 0.15f, C_Planter);
				Box(Paint, S, Lat, 0.462f, 0.70f, 0.70f, 0.02f, C_Hedge * 0.45f);
				const FTransform Xf(FRotator(0, (float)((Seed * 67 + 13) % 360), 0), At(S, Lat, 0.43f), FVector(Scale));
				if (Kind == 0) TreeCamphor.Add(Xf); else if (Kind == 1) TreeGinkgo.Add(Xf); else TreeMaple.Add(Xf);
			};
			const float RightS[] = { 122.f, 158.f, 190.f, 252.f, 274.f, 312.f, 336.f, 360.f, 384.f, 410.f, 468.f, 492.f, 518.f, 544.f, 570.f, 596.f, 622.f, 648.f, 674.f, 700.f, 726.f, 752.f, 778.f, 936.f, 962.f };
			for (int32 i = 0; i < UE_ARRAY_COUNT(RightS); ++i)
			{
				const float S = RightS[i];
				if ((S > 282.f && S < 310.f)) continue;       // bus stop
				if (S > 245.f && S < 287.f) continue;         // tower forecourt kept open
				Plant(S, 10.7f, i % 3, i % 3 == 1 ? 0.52f : 0.50f, 500 + i);
			}
			const float LeftS[] = { 44.f, 74.f, 124.f, 158.f, 190.f, 222.f, 254.f, 286.f, 318.f, 350.f, 382.f, 412.f, 464.f, 492.f, 514.f, 532.f, 936.f, 962.f };
			for (int32 i = 0; i < UE_ARRAY_COUNT(LeftS); ++i)
			{
				Plant(LeftS[i], -10.7f, (i + 1) % 3, (i % 3 == 0) ? 0.52f : 0.50f, 600 + i);
			}
			// low hedges / flowers at the start hub's opposite side & by the plaza corners (small shrubs)
			for (int32 i = 0; i < 6; ++i)
			{
				const float S = 64.f + i * 5.4f;
				Box(Paint, S, -12.2f, 0.50f, 2.4f, 0.45f, 0.33f, C_Hedge, 1.2f);
				Box(Paint, S, -12.2f, 0.84f, 2.45f, 0.50f, 0.06f, C_Hedge * 1.25f, 1.2f);
			}
		}

		// ---------------- parked cars (kerb-side parking lanes at lat ±7.50): real CC0 PBR vehicles in the same slots
		// as the old box cars. Right kerb noses +S with the adjacent lane, left kerb noses -S; every model keeps its real
		// proportions (sedans/hatchbacks/SUVs/MPVs/taxi/vans) so the street reads as a mixed urban fleet.
		{
			struct FPC { float S; const TCHAR* Key; };
			static const FPC RP[] = {
				{ 124.f, TEXT("veh/blue-sedan-car") },       { 141.f, TEXT("veh/white-delivery-van") },    { 161.f, TEXT("veh/silver-sedan-car") },
				{ 179.f, TEXT("veh/white-taxi-sedan") },     { 197.f, TEXT("veh/black-crossover-suv") },   { 268.f, TEXT("veh/red-sedan-car") },
				{ 318.f, TEXT("veh/yellow-minivan") },       { 337.f, TEXT("veh/white-crossover-suv") },   { 373.f, TEXT("veh/yellow-sedan-car") },
				{ 405.f, TEXT("veh/teal-sedan-car") },       { 470.f, TEXT("veh/compact-cargo-van") },     { 504.f, TEXT("veh/blue-hatchback-car") },
				{ 520.f, TEXT("veh/white-taxi-sedan") },     { 556.f, TEXT("veh/blue-suv") },              { 578.f, TEXT("veh/gray-crossover-suv") },
				{ 612.f, TEXT("veh/teal-compact-hatchback") }, { 634.f, TEXT("veh/minivan") },             { 670.f, TEXT("veh/yellow-electric-hatchback") },
				{ 690.f, TEXT("veh/compact-cargo-van") },    { 706.f, TEXT("veh/refrigerated-delivery-van") }, { 738.f, TEXT("veh/yellow-electric-hatchback") },
				{ 770.f, TEXT("veh/black-crossover-suv") } };
			static const FPC LP[] = {
				{ 52.f, TEXT("veh/teal-sedan-car") },        { 82.f, TEXT("veh/yellow-sedan-car") },      { 118.f, TEXT("veh/white-crossover-suv") },
				{ 152.f, TEXT("veh/red-sedan-car") },        { 168.f, TEXT("veh/white-delivery-van") },   { 200.f, TEXT("veh/blue-hatchback-car") },
				{ 232.f, TEXT("veh/white-taxi-sedan") },     { 264.f, TEXT("veh/silver-sedan-car") },     { 296.f, TEXT("veh/blue-suv") },
				{ 328.f, TEXT("veh/minivan") },              { 346.f, TEXT("veh/yellow-minivan") },       { 376.f, TEXT("veh/black-crossover-suv") },
				{ 402.f, TEXT("veh/teal-compact-hatchback") }, { 470.f, TEXT("veh/gray-crossover-suv") }, { 486.f, TEXT("veh/yellow-electric-hatchback") },
				{ 518.f, TEXT("veh/teal-sedan-car") },       { 534.f, TEXT("veh/compact-cargo-van") } };
			for (int32 i = 0; i < UE_ARRAY_COUNT(RP); ++i) AddVehicle(RP[i].Key, RP[i].S, 7.50f, 0.f, 0.f);
			for (int32 i = 0; i < UE_ARRAY_COUNT(LP); ++i) AddVehicle(LP[i].Key, LP[i].S, -7.50f, 0.f, PI);
		}

		// ---------------- city bus at the stop (S≈297, lat 7.22) + shelter + 公交站 sign
		{
			const float SB = 297.f, LB = 7.22f;
			// M3.2: real CC0 city bus (blue-city-bus, 10.5 m x 2.5 m x 3.15 m) at the kerb-side stop; the old
			// code-drawn box bus (and its painted-on window glow) is gone - the shelter, sign and lamps stay.
			AddVehicle(TEXT("veh/blue-city-bus"), SB, LB, 0.f, 0.f);

			// bus stop shelter on the sidewalk (S 290..302, lat 10.8..12.4)
			Box(Conc, 296.f, 11.8f, 0.176f, 6.4f, 1.15f, 0.01f, FLinearColor::White, 2.f);
			for (int32 a = -1; a <= 1; a += 2) for (int32 b = -1; b <= 1; b += 2)
				Box(Paint, 296.f + a * 5.6f, 11.85f + b * 0.62f, 1.42f, 0.06f, 0.06f, 1.26f, C_Pole);
			Box(Paint, 296.f, 11.85f, 2.74f, 6.2f, 0.95f, 0.075f, C_SteelBlue);
			Box(Paint, 296.f, 10.92f, 2.70f, 6.2f, 0.055f, 0.14f, C_Orange);
			// back glass panel + frame
			Box(Glow, 296.f, 12.42f, 1.48f, 5.4f, 0.025f, 0.86f, G_GlassB * 0.9f);
			for (int32 k = -1; k <= 1; k += 2) Box(Paint, 296.f + k * 5.55f, 12.42f, 1.50f, 0.07f, 0.07f, 1.12f, C_Pole);
			Box(Paint, 296.f, 12.42f, 2.48f, 5.6f, 0.07f, 0.06f, C_Pole);
			// bench inside
			Box(Paint, 295.2f, 11.95f, 0.56f, 2.2f, 0.24f, 0.055f, C_Wood);
			for (int32 k = -1; k <= 1; k += 2) Box(Paint, 295.2f + k * 1.8f, 11.95f, 0.38f, 0.06f, 0.20f, 0.20f, C_Pole);
			// shelter roof ad board: 云岭山泉
			SignFacade(CS_AdSpring, 296.f, 4.6f, +1, 12.48f, 2.82f);
			// 公交站 pole sign just before the shelter, facing approaching traffic
			Box(Paint, 288.8f, 10.40f, 1.85f, 0.055f, 0.055f, 1.68f, C_Pole);
			Box(Paint, 288.8f, 10.40f, 3.50f, 0.25f, 0.25f, 0.16f, C_SteelBlue);
			Box(Paint, 289.02f, 10.40f, 2.82f, 0.05f, 1.12f, 0.40f, C_WhiteTrim);
			SignFront(CS_BusStop, 288.95f, 9.30f, 11.50f, 2.63f, true);
			AddLampLight(296.f, 11.3f, 2.55f, FLinearColor(1.0f, 0.78f, 0.50f), 140.f, 1100.f);
		}

		// ---------------- M3.2 street life: the old vertex-coloured wooden benches, the blue steel litter bins and the
		// four shopfront planter boxes are gone from here — they are replaced 1:1 (same kerb-side slots) by the
		// Poly Haven photoscan painted_wooden_bench / metal_trash_can / planter_box_01 in BuildStreetLife() below.
		// two small kiosks (newsstand / flower stall) near the plaza & riverside
		{
			Box(Paint, 247.6f, 12.2f, 1.55f, 1.6f, 0.95f, 1.25f, C_Wood);
			Box(Paint, 247.6f, 12.2f, 2.86f, 1.85f, 1.15f, 0.09f, C_Terracotta);
			Box(Glow, 248.1f, 11.25f, 1.75f, 1.05f, 0.03f, 0.55f, G_WarmA);
			SignFacade(CS_Flower, 247.6f, 2.6f, +1, 11.18f, 2.95f);
			Box(Paint, 586.f, -11.8f, 1.45f, 1.5f, 0.85f, 1.15f, C_Wood);
			Box(Paint, 586.f, -11.8f, 2.66f, 1.75f, 1.05f, 0.09f, C_GreenDeep);
			Box(Glow, 586.4f, -10.95f, 1.65f, 1.0f, 0.03f, 0.52f, G_WarmC * 0.9f);
		}
	}

	// =====================================================================================================================
	//  STREET LIFE (M3.2 visual upgrade): real CC0 PBR pedestrians + Poly Haven photoscan street props
	//  People: mint.gg CC0 GLBs -> public/models/people/<slug>.glb -> ppl/<slug> (one mesh each, ~19k tris, one PBR material).
	//  Raw height 1.76..1.91 m, origin at the bbox centre, lowest vertex ~0.94..0.96 m below the origin, face toward local +Y
	//  after Interchange import (same convention as the vehicle noses; measured in artifacts/ue/sl-bounds.txt). Each person is
	//  scaled to a realistic target height and the pivot is raised by RawDrop so the soles sit exactly on the pavement/plaza.
	//  Props: Poly Haven CC0 photoscan glTFs converted to embedded-texture GLB (artifacts/ue/sl_blender_prep.py) -> prop/<name>.
	//  Sizes are the real scanned sizes (bench 1.17 m long; bin 0.61 m dia; hydrant 0.80 m tall; barrier 1.55 x 0.64 x 0.83 m;
	//  planter 0.91 x 0.41 x 0.425 m; utility cabinet 0.92 x 0.43 x 1.12 m). The two multi-part scans (hydrant red + aged,
	//  bin galvanised + rusty) are spawned as single units: the aged / rusty variant parts are skipped and the kept unit is
	//  centred on its own bbox centre (Cx, Cy) measured in UE; RawDrop is how far the lowest vertex sits below the origin.
	//  Yaw convention: YawOff = 0 faces +S (local +Y = route tangent), -HALF_PI faces +lat (right side of the road),
	//  +HALF_PI faces -lat (left side / the road from the right sidewalk), PI faces -S. People take (FaceDS, FaceDL).
	// =====================================================================================================================
	struct FPersonSpec { const TCHAR* Slug; float RawH, RawDrop; };
	static const FPersonSpec GPersonSpecs[] = {
		{ TEXT("walking-pedestrian-man"),            190.2f, 95.1f },
		{ TEXT("walking-pedestrian-woman"),          189.8f, 94.7f },
		{ TEXT("man-in-casual-clothes"),             190.7f, 95.8f },
		{ TEXT("woman-in-casual-clothes"),           191.1f, 95.7f },
		{ TEXT("chinese-man-in-casual-clothes"),     190.4f, 95.8f },
		{ TEXT("chinese-woman-in-casual-clothes"),   190.0f, 95.1f },
		{ TEXT("korean-man-in-casual-clothes"),      191.0f, 95.8f },
		{ TEXT("korean-woman-in-casual-clothes"),    189.2f, 94.2f },
		{ TEXT("elderly-asian-man"),                 190.9f, 95.8f },
		{ TEXT("elderly-asian-woman"),               189.8f, 95.1f },
		{ TEXT("family-of-four"),                    190.8f, 95.9f },
		{ TEXT("couple-holding-hands"),              189.8f, 95.0f },
		{ TEXT("student-with-backpack"),             191.1f, 95.8f },
		{ TEXT("tourist-with-camera"),               191.1f, 95.1f },
		{ TEXT("office-worker-character"),           190.9f, 95.6f },
		{ TEXT("female-office-worker"),              190.7f, 95.4f },
		{ TEXT("delivery-driver-character"),         191.1f, 95.4f },
		{ TEXT("shopkeeper-in-apron"),               189.0f, 94.0f },
		{ TEXT("restaurant-waitress"),               190.8f, 95.5f },
		{ TEXT("florist-with-bouquet"),              189.8f, 94.6f },
		{ TEXT("barista-character"),                 188.9f, 94.1f },
		{ TEXT("cyclist-riding-road-bike"),          176.1f, 88.0f },
		{ TEXT("construction-worker-character"),     190.9f, 95.8f },
	};
	struct FPropSpec { const TCHAR* Slug; float RawDrop, Cx, Cy, Scale; const TCHAR* Skip; };
	static const FPropSpec GPropSpecs[] = {
		// painted wooden bench: 116.5 x 49.7 x 88.9 cm, seat ~0.45 m, backrest at local -Y -> front faces local +Y
		{ TEXT("painted_wooden_bench"),   0.0f,   0.65f, -0.55f, 1.05f, TEXT("") },
		// galvanised litter bin only (skip the rusty twin at x<0): kept unit spans x 4.7..82.5 cm -> centre 43.6 cm
		{ TEXT("metal_trash_can"),        0.0f,  43.60f,  0.00f, 0.92f, TEXT("rust") },
		// red hydrant only (skip the aged twin at x>0): kept unit spans x -44.2..-16.7 cm -> centre -30.45 cm
		{ TEXT("fire_hydrant"),           0.0f, -30.45f,  3.20f, 1.00f, TEXT("aged") },
		// concrete jersey barrier: long axis local X, faces local +Y, lowest vertex 0.8 cm below the origin
		{ TEXT("concrete_road_barrier"),  0.8f,  -0.20f,  2.45f, 1.00f, TEXT("") },
		// empty timber planter box (greenery tufts are added as procedural hedge boxes in BuildStreetLife)
		{ TEXT("planter_box_01"),         0.0f,  -0.05f,  0.00f, 1.00f, TEXT("") },
		// green roadside utility cabinet
		{ TEXT("utility_box_02"),         0.0f,   0.00f,  0.60f, 1.00f, TEXT("") },
	};

	void FCityGeo::AddPerson(const TCHAR* Slug, float S, float Lat, float GroundZ, float TargetH, float FaceDS, float FaceDL, bool bShadow)
	{
		const FPersonSpec* Sp = nullptr;
		for (const FPersonSpec& It : GPersonSpecs) { if (FCString::Stricmp(It.Slug, Slug) == 0) { Sp = &It; break; } }
		if (!Sp) { return; }
		const float Sc = TargetH * 100.f / Sp->RawH; // uniform: metres of target height per 100 cm of raw model
		const FShanhaiRouteFrame F = Fr(S);
		const FVector2D P = F.Pos + F.Right * Lat;
		// heading (dS, dLat) in route space -> model yaw (local +Y is the face): +S => F.Yaw, +lat => F.Yaw - PI/2
		const float Yaw = F.Yaw + FMath::Atan2(-FaceDL, FaceDS);
		FPersonPlace Pp;
		Pp.Key = FString(TEXT("ppl/")) + Slug;
		Pp.bShadow = bShadow;
		Pp.Xf = FTransform(FQuat(FVector(0, 0, 1), Yaw),
			FVector(P.X * 100.f, P.Y * 100.f, (GroundZ + Sp->RawDrop * 0.01f * Sc) * 100.f), FVector(Sc));
		People.Add(Pp);
	}

	void FCityGeo::AddProp(const TCHAR* Slug, float S, float Lat, float GroundZ, float YawOff, bool bShadow)
	{
		const FPropSpec* Sp = nullptr;
		for (const FPropSpec& It : GPropSpecs) { if (FCString::Stricmp(It.Slug, Slug) == 0) { Sp = &It; break; } }
		if (!Sp) { return; }
		const float Sc = Sp->Scale;
		const FShanhaiRouteFrame F = Fr(S);
		const FVector2D P = F.Pos + F.Right * Lat;
		const float Yaw = F.Yaw + YawOff;
		// put the real bbox centre (Cx, Cy) on the requested (S, Lat) point and the lowest vertex on GroundZ
		const FVector RotOff = FQuat(FVector(0, 0, 1), Yaw).RotateVector(FVector(Sp->Cx * Sc, Sp->Cy * Sc, 0.f));
		FPropPlace Pp;
		Pp.Key = FString(TEXT("prop/")) + Slug;
		Pp.Skip = FString(Sp->Skip);
		Pp.bShadow = bShadow;
		Pp.Xf = FTransform(FQuat(FVector(0, 0, 1), Yaw),
			FVector(P.X * 100.f - RotOff.X, P.Y * 100.f - RotOff.Y, GroundZ * 100.f + Sp->RawDrop * Sc), FVector(Sc));
		Props.Add(Pp);
	}

	void FCityGeo::BuildStreetLife()
	{
		// ---- ground heights (metres): sidewalk top 0.17, 市民广场 paving 0.185, 中心仓 apron 0.177, 城配月台 1.15
		const float Walk = 0.17f, Plaza = 0.185f, Apron = 0.177f, Bay = 1.15f;
		const float Fwd = 0.f, Back = PI, ToRoadR = HALF_PI, ToRoadL = -HALF_PI; // prop yaw offsets

		// ============================== 1. STREET PROPS ==============================
		// benches along the boulevard kerb (same kerb-side slots as the old code-drawn benches; facing the road)
		{ const float RS[] = { 204.0f, 336.0f, 478.0f, 660.0f, 742.0f };
		  for (float S : RS) { AddProp(TEXT("painted_wooden_bench"), S, 12.62f, Walk, ToRoadR); } }
		{ const float LS[] = { 126.0f, 300.0f, 470.0f, 620.0f };
		  for (float S : LS) { AddProp(TEXT("painted_wooden_bench"), S, -12.62f, Walk, ToRoadL); } }
		// benches around the 市民广场 fountain (road-side pair faces +lat, tower-side pair faces -lat, both toward the water)
		AddProp(TEXT("painted_wooden_bench"), 226.6f, 14.55f, Plaza, ToRoadL);
		AddProp(TEXT("painted_wooden_bench"), 236.4f, 14.55f, Plaza, ToRoadL);
		AddProp(TEXT("painted_wooden_bench"), 226.6f, 24.75f, Plaza, ToRoadR);
		AddProp(TEXT("painted_wooden_bench"), 236.4f, 24.75f, Plaza, ToRoadR);
		// riverside benches (replace the old code-drawn river benches): lat -15.0 facing the water, every 54 m from S=600
		for (float S = 600.f; S < L + 20.f; S += 54.f) { AddProp(TEXT("painted_wooden_bench"), S, -15.0f, Walk, ToRoadR); }

		// timber planter boxes with small clipped hedge tufts (old shopfront planter boxes replaced 1:1)
		auto Planter = [&](float S, float Lat)
		{
			AddProp(TEXT("planter_box_01"), S, Lat, Walk, ToRoadR);
			Box(Paint, S, Lat, Walk + 0.385f, 0.36f, 0.115f, 0.11f, C_Hedge * 0.92f, 1.f);
			Box(Paint, S - 0.17f, Lat - 0.01f, Walk + 0.49f, 0.17f, 0.08f, 0.065f, C_Hedge * 1.5f, 1.f);
			Box(Paint, S + 0.16f, Lat + 0.02f, Walk + 0.47f, 0.15f, 0.075f, 0.055f, C_Hedge * 1.25f, 1.f);
		};
		Planter(184.4f, 12.62f); Planter(186.6f, 12.62f); Planter(188.8f, 12.62f); // old-street shopfront row
		Planter(262.8f, 13.05f); Planter(271.2f, 13.05f);                           // 山海中心 lobby entrance flanks
		Planter(906.0f, 13.02f); Planter(908.2f, 13.02f);                           // 滨江生鲜 hero frontage

		// galvanised litter bins: beside the bus shelter, beside a bench, kiosk corners, hub apron, plaza edge, riverside
		AddProp(TEXT("metal_trash_can"), 303.60f, 11.30f, Walk, ToRoadR);
		AddProp(TEXT("metal_trash_can"), 205.55f, 12.82f, Walk, ToRoadR);
		AddProp(TEXT("metal_trash_can"), 242.40f, 13.02f, Plaza, ToRoadR);
		AddProp(TEXT("metal_trash_can"), 220.70f, 12.98f, Plaza, ToRoadR);
		AddProp(TEXT("metal_trash_can"), 575.60f, -11.55f, Walk, ToRoadL);
		AddProp(TEXT("metal_trash_can"), 18.30f, 12.88f, Apron, ToRoadR);

		// red fire hydrants at the kerb line (old street, plaza, before the market loading bay, riverside)
		AddProp(TEXT("fire_hydrant"), 115.50f, 9.28f, Walk, ToRoadR);
		AddProp(TEXT("fire_hydrant"), 234.00f, 9.30f, Plaza, ToRoadR);
		AddProp(TEXT("fire_hydrant"), 866.00f, 9.26f, Walk, ToRoadR);
		AddProp(TEXT("fire_hydrant"), 593.00f, -9.40f, Walk, ToRoadL);

		// green roadside utility cabinets against the buildings / at alley corners
		AddProp(TEXT("utility_box_02"), 147.80f, 13.10f, Walk, ToRoadR);
		AddProp(TEXT("utility_box_02"), 412.50f, 13.08f, Walk, ToRoadR);
		AddProp(TEXT("utility_box_02"), 850.90f, 13.12f, Walk, ToRoadR);
		AddProp(TEXT("utility_box_02"), 96.20f, -13.08f, Walk, ToRoadL);

		// concrete jersey barriers: two across the 中心仓 apron (small maintenance work zone), one at the market bay corner
		AddProp(TEXT("concrete_road_barrier"), 27.40f, 10.30f, Apron, 0.06f);
		AddProp(TEXT("concrete_road_barrier"), 28.00f, 11.82f, Apron, -0.10f);
		AddProp(TEXT("concrete_road_barrier"), 869.30f, 10.35f, Walk, 0.10f);

		// ============================== 2. PEOPLE (40 people from 23 GLB models: 35 model instances = 32 singles + family-of-four (4) + 2 couples (2+2)) ==============================
		// ---- A. 中心大道 sidewalks: commuters / residents, incl. the evening walkers near the night showcase stretch (12)
		AddPerson(TEXT("walking-pedestrian-man"),          73.5f,  12.35f, Walk, 1.76f,  1.f,  0.00f);   // beige coat + shoulder bag, walking +S past the timber shopfronts
		AddPerson(TEXT("man-in-casual-clothes"),          137.0f,  11.78f, Walk, 1.75f, -1.f,  0.06f);   // green tee, walking toward the camera
		AddPerson(TEXT("korean-woman-in-casual-clothes"), 138.6f,  12.38f, Walk, 1.64f, -1.f,  0.04f);   // grey hoodie + crossbody bag, walking with him
		AddPerson(TEXT("student-with-backpack"),          151.0f,  11.85f, Walk, 1.72f,  1.f, -0.03f);   // backpack + books, heading to class (+S)
		AddPerson(TEXT("chinese-man-in-casual-clothes"),  163.5f, -12.05f, Walk, 1.74f,  1.f,  0.00f);   // white shirt / grey jacket, left side +S
		AddPerson(TEXT("chinese-woman-in-casual-clothes"),176.0f, -12.85f, Walk, 1.63f, -1.f,  0.02f);   // cream sweater, left side walking back
		AddPerson(TEXT("woman-in-casual-clothes"),        185.5f,  11.95f, Walk, 1.62f, -1.f,  0.03f);   // yellow sweater, through the planter row toward the camera
		AddPerson(TEXT("office-worker-character"),        266.4f,  12.82f, Walk, 1.75f,  0.25f, -1.f);  // leaving the 山海中心 lobby toward the kerb
		AddPerson(TEXT("female-office-worker"),           268.6f,  12.20f, Walk, 1.66f,  1.f, -0.10f);   // lanyard + handbag, walking +S to the next meeting
		AddPerson(TEXT("walking-pedestrian-woman"),       357.2f,  12.25f, Walk, 1.65f, -1.f,  0.04f);   // red coat, late commuter walking toward the camera past the tree at S=360 (night stretch)
		AddPerson(TEXT("female-office-worker"),           382.4f,  12.15f, Walk, 1.66f, -1.f,  0.05f);   // late commuter heading home toward the camera (lit by shopfronts)
		AddPerson(TEXT("chinese-man-in-casual-clothes"),  387.0f,  12.85f, Walk, 1.74f, -1.f, -0.04f);   // white shirt / grey jacket, walking home beside her
		// ---- B. 公交站台 (right, S 286..306): three people waiting under the shelter lamp (3)
		AddPerson(TEXT("elderly-asian-woman"),            291.4f,  11.38f, Walk, 1.58f,  0.f, -1.00f);   // waiting at the kerb, looking across the road for the bus
		AddPerson(TEXT("korean-man-in-casual-clothes"),   298.6f,  11.32f, Walk, 1.77f, -0.25f, -1.f);   // navy jacket, glancing down the road (-S)
		AddPerson(TEXT("student-with-backpack"),          300.2f,  11.22f, Walk, 1.72f, -0.10f, -1.f);   // student at the kerb edge
		// ---- C. 市民广场 (S 210..246, right): family, couple, tourist, elder around the fountain and benches (8 people / 4 models)
		AddPerson(TEXT("family-of-four"),                 233.9f,  23.30f, Plaza, 1.75f, -1.f, -0.82f);  // parents + two kids strolling back toward the boulevard
		AddPerson(TEXT("couple-holding-hands"),           222.3f,  17.75f, Plaza, 1.74f,  0.96f, -0.28f); // holding hands across the plaza toward 山海中心
		AddPerson(TEXT("tourist-with-camera"),            236.9f,  16.20f, Plaza, 1.74f, -5.4f,  3.4f);  // facing the fountain, camera in hand
		AddPerson(TEXT("elderly-asian-man"),              228.3f,  26.10f, Plaza, 1.67f,  3.2f, -6.5f);   // by the back hedge, watching the fountain
		// ---- D. 滨江步道 / 江边 (left, S 540..700): strolling couple, cyclist, riverside walkers, a woman at the railing, a night photographer (8 people / 7 models)
		AddPerson(TEXT("couple-holding-hands"),           577.8f, -15.60f, Walk, 1.74f,  1.f, -0.10f);   // strolling down the promenade toward the bay (in view of the river shot)
		AddPerson(TEXT("cyclist-riding-road-bike"),       584.0f, -18.00f, Walk, 1.76f, -1.f,  0.04f);   // cyclist rolling back along the river side of the promenade (static pose)
		AddPerson(TEXT("walking-pedestrian-woman"),       593.5f, -13.50f, Walk, 1.65f,  1.f,  0.00f);   // red coat, walking +S past the riverside kiosk
		AddPerson(TEXT("man-in-casual-clothes"),          605.0f, -17.30f, Walk, 1.75f, -1.f,  0.03f);   // green tee, stroll back toward the pier
		AddPerson(TEXT("chinese-woman-in-casual-clothes"),611.3f, -18.35f, Walk, 1.63f, -0.20f, -1.f);   // at the railing, looking out over the river
		AddPerson(TEXT("korean-man-in-casual-clothes"),   651.0f, -13.90f, Walk, 1.77f, -1.f, -0.04f);   // navy jacket, evening stroll back toward the pier (night-river stretch)
		AddPerson(TEXT("tourist-with-camera"),            648.0f, -16.40f, Walk, 1.74f, -0.20f, -1.f);   // tourist photographing the river / far-bank skyline at dusk
		// ---- E. 滨江生鲜市场 & 滨江生鲜 storefront (right, S 798..912): market staff, courier, shoppers (8 people / 8 models)
		AddPerson(TEXT("shopkeeper-in-apron"),            820.9f,  12.60f, Walk, 1.72f,  0.f, -1.00f);   // behind stall #3, facing the customers on the road side
		AddPerson(TEXT("florist-with-bouquet"),           862.9f,  12.55f, Walk, 1.65f, -0.15f, -1.f);   // with her bouquet in front of the west shopfront / awning
		AddPerson(TEXT("delivery-driver-character"),      877.8f,  12.15f, Bay,  1.76f, -0.20f, -1.f);   // on the 城配月台 platform carrying a parcel to the cold-chain van
		AddPerson(TEXT("restaurant-waitress"),            896.4f,  11.55f, Walk, 1.66f, -0.65f, -0.76f); // stepping out from the storefront with a tray
		AddPerson(TEXT("barista-character"),              902.5f,  11.15f, Walk, 1.74f, -1.f, -0.18f);   // walking out with a coffee toward the boulevard
		AddPerson(TEXT("woman-in-casual-clothes"),        808.4f,  11.15f, Walk, 1.62f,  1.f,  0.04f);   // shopper in the gap between stalls #1/#2, heading for the next stall
		AddPerson(TEXT("man-in-casual-clothes"),          829.8f,   9.65f, Walk, 1.75f,  0.10f,  1.f);   // shopper at the kerb side of the stalls, facing the produce counter
		AddPerson(TEXT("korean-woman-in-casual-clothes"), 904.3f,  12.92f, Walk, 1.64f,  0.10f,  1.f);   // customer stepping up to the 滨江生鲜 entrance
		// ---- F. 中心仓 apron: construction worker by the jersey-barrier work zone (1)
		AddPerson(TEXT("construction-worker-character"),  29.6f,  11.35f, Apron, 1.76f, -0.96f, -0.28f); // hi-vis vest + hard hat, facing the barriers / approaching camera
	}

	// =====================================================================================================================
	//  SKYLINE: backdrop towers behind the street walls + far-bank towers across the river
	// =====================================================================================================================
	void FCityGeo::BackTower(int32 Side, float S0, float S1, float Fl, float Depth, float H, const FLinearColor& Frame, const FLinearColor& Accent, uint32 Seed, bool bBeacon, bool bFar)
	{
		FRandomStream R((int32)(Seed * 104729u + 31u));
		const float SM = 0.5f * (S0 + S1), W = S1 - S0, SideF = (float)Side;
		// ---- M3.2 visual upgrade: real CC0 PBR tower GLB scaled into the skyline slot (was a vertex-coloured box with a
		// glow window grid). Uniform scale bounded by the slot height, the lot width (×1.15) and depth; base on the ground.
		const TArray<ShanhaiBuildings::FSpec>& Pool = ShanhaiBuildings::TowerCatalog();
		const ShanhaiBuildings::FSpec& Sp = Pool[(int32)((Seed * 7u + (bFar ? 2u : 0u)) % (uint32)Pool.Num())];
		const float MaxD = FMath::Max(Depth * 1.45f, 26.f);
		const float Sc = FMath::Min3(H / Sp.RawH, (W * 1.15f) / Sp.RawW, MaxD / Sp.RawD);
		const float BW = Sp.RawW * Sc, BD = Sp.RawD * Sc, BH = Sp.RawH * Sc;
		const float LatAbs = Fl + 0.05f;
		const float LatC = SideF * (LatAbs + BD * 0.5f);
		// near backdrop towers (RightBack / LeftBack rows, H <= 70) still cast a sun shadow; CBD core, end cluster and the far bank do not
		AddBuilding(Sp.Slug, SM, LatC, 0.02f, BH, Sc, (Side < 0 ? HALF_PI : -HALF_PI), /*bShadow*/ !bFar && H <= 70.f);
		// low stone plinth grounds the tower on the grass strip; roof beacon (same as the old boxes)
		Box(Paint, SM, LatC, 0.45f, BW * 0.5f + 0.28f, BD * 0.5f + 0.28f, 0.45f, Frame * 0.55f);
		if (bBeacon)
		{
			Box(Paint, SM, LatC, BH + 1.4f, 0.10f, 0.10f, 1.40f, C_Pole);
			Box(Glow, SM, LatC, BH + 2.95f, 0.30f, 0.30f, 0.30f, G_Red);
		}
		// ---- night life on the imported PBR towers: sparse warm / cool lit windows on the road- or river-facing facade
		// plus a coloured crown trim near the top (the GLB textures do not emit light).
		const float BS0 = SM - 0.5f * BW;
		const int32 Cols = bFar ? FMath::Clamp(FMath::RoundToInt(BW / 4.6f), 2, 7) : FMath::Clamp(FMath::RoundToInt(BW / 3.1f), 2, 9);
		const int32 Rows = FMath::Clamp(FMath::RoundToInt((BH - 4.6f) / 3.5f), 3, 20);
		const float Z00 = 3.6f, CH = (BH - Z00 - 1.4f) / (float)Rows, CW = (BW - 0.8f) / (float)Cols;
		const int32 LitEvery = bFar ? 7 : 4; // one lit window roughly every N cells (sparse → reads as real night windows)
		for (int32 f = 0; f < Rows; ++f)
		{
			for (int32 c = 0; c < Cols; ++c)
			{
				const uint32 Hh = (Seed * 131u + (uint32)(f * 37 + c * 17 + 5) * 2654435761u) >> 9;
				if ((Hh % (uint32)LitEvery) != 0) continue;
				const float PA = BS0 + 0.4f + (float)c * CW + CW * 0.27f, PB = BS0 + 0.4f + (float)(c + 1) * CW - CW * 0.27f;
				const float ZA = Z00 + (float)f * CH + CH * 0.27f, ZB = Z00 + (float)(f + 1) * CH - CH * 0.27f;
				const FLinearColor GC = (R.FRand() < 0.74f) ? PickWarm(R) * (0.72f + 0.26f * R.FRand()) : (G_CoolA * 0.78f);
				GlowFace(PA, PB, Side, LatAbs - 0.07f, ZA, ZB, GC);
			}
		}
		const FLinearColor CrownCol = (Seed % 3 == 0) ? G_NeonCyan * 0.72f : ((Seed % 3 == 1) ? G_WarmC * 0.82f : G_NeonPink * 0.68f);
		GlowFace(BS0 + 0.7f, BS0 + BW - 0.7f, Side, LatAbs - 0.07f, BH - 1.15f, BH - 0.92f, CrownCol);
	}

	// =====================================================================================================================
	//  SKYLINE: backdrop towers behind the street walls, CBD core towers, far-bank towers across the river
	// =====================================================================================================================
	void FCityGeo::BuildSkyline()
	{
		struct FT { float S0, S1, Fl, H; FLinearColor Frame, Accent; uint32 Seed; bool bBeacon; };
		// ---- backdrop rows behind the street-front blocks (facade lat ≈ 45..48, depth 18)
		static const FT RightBack[] = {
			{ 66, 92, 46, 44, C_WarmWhite, C_Orange, 11, false },
			{ 112, 140, 48, 60, C_SteelBlue, C_Gold, 12, true },
			{ 168, 192, 45, 38, C_Cream, C_Terracotta, 13, false },
			{ 270, 296, 46, 68, C_SlateBlue, C_Gold, 14, true },
			{ 330, 352, 45, 50, C_WarmGrey, C_Orange, 15, false },
			{ 386, 412, 48, 58, C_Sand, C_Terracotta, 16, false },
			{ 466, 494, 46, 66, C_SteelBlue, C_Gold, 17, true },
			{ 528, 552, 48, 46, C_Cream, C_Orange, 18, false },
			{ 598, 626, 46, 74, C_Navy, C_Gold, 19, true },
			{ 660, 684, 47, 52, C_WarmWhite, C_Terracotta, 20, false },
			{ 722, 746, 45, 60, C_TealGrey, C_Orange, 21, false },
			{ 780, 806, 48, 48, C_Sand, C_Terracotta, 22, false },
			{ 966, 996, 44, 54, C_Cream, C_Orange, 23, false },
			{ 1012, 1042, 48, 42, C_WarmGrey, C_Orange, 24, false },
			{ 1056, 1086, 46, 62, C_SteelBlue, C_Gold, 25, true },
		};
		static const FT LeftBack[] = {
			{ 14, 40, 46, 42, C_WarmWhite, C_Orange, 41, false },
			{ 60, 86, 48, 56, C_SlateBlue, C_Gold, 42, true },
			{ 112, 136, 46, 38, C_Sand, C_Terracotta, 43, false },
			{ 162, 188, 48, 62, C_SteelBlue, C_Gold, 44, true },
			{ 222, 246, 46, 50, C_Cream, C_Orange, 45, false },
			{ 280, 306, 47, 70, C_Navy, C_Gold, 46, true },
			{ 340, 366, 45, 46, C_WarmGrey, C_Orange, 47, false },
			{ 400, 424, 48, 58, C_Sand, C_Terracotta, 48, false },
			{ 466, 494, 46, 66, C_SteelBlue, C_Gold, 49, true },
			{ 508, 536, 50, 40, C_Cream, C_Orange, 50, false },
		};
		// ---- CBD towers further back behind the right-hand blocks (facade lat ≈ 80-90, depth 20)
		static const FT Core[] = {
			{ 104, 132, 80, 82, C_SlateBlue, C_Gold, 61, true },
			{ 170, 196, 86, 96, C_Navy, C_Gold, 62, true },
			{ 236, 264, 82, 72, C_SteelBlue, C_Gold, 63, true },
			{ 300, 328, 88, 104, C_Navy, C_Gold, 64, true },
			{ 372, 400, 84, 86, C_SlateBlue, C_Gold, 65, true },
			{ 452, 480, 86, 78, C_SteelBlue, C_Gold, 66, true },
			{ 540, 570, 84, 90, C_Navy, C_Gold, 67, true },
			{ 640, 668, 86, 84, C_SlateBlue, C_Gold, 68, true },
			{ 742, 768, 84, 76, C_SteelBlue, C_Gold, 69, true },
		};
		for (const FT& T : RightBack) BackTower(+1, T.S0, T.S1, T.Fl, 18.f, T.H, T.Frame, T.Accent, T.Seed, T.bBeacon, false);
		for (const FT& T : LeftBack) BackTower(-1, T.S0, T.S1, T.Fl, 18.f, T.H, T.Frame, T.Accent, T.Seed, T.bBeacon, false);
		for (const FT& T : Core) BackTower(+1, T.S0, T.S1, T.Fl, 20.f, T.H, T.Frame, T.Accent, T.Seed, T.bBeacon, false);

		// ---- far bank across the river: embankment strip (lat -240..-332, top z=2.0) + low-rise + towers
		for (float S = 486.f; S < L + 160.f; S += 26.f)
		{
			Box(Paint, S + 13.f, -286.f, 0.25f, 13.4f, 46.f, 1.75f, FLinearColor(0.028f, 0.052f, 0.042f), 4.f);
			// tree line / low bank wall band
			Box(Paint, S + 13.f, -241.5f, 1.90f, 13.4f, 1.2f, 0.55f, C_Stone * 0.75f, 2.5f);
		}
		static const FT FarLow[] = {
			{ 496, 512, 243, 12, C_Cream, C_Terracotta, 71, false },
			{ 526, 546, 244, 16, C_Sand, C_Terracotta, 72, false },
			{ 562, 580, 243, 11, C_WarmWhite, C_Orange, 73, false },
			{ 646, 668, 244, 15, C_DustyRose, C_Terracotta, 74, false },
			{ 686, 704, 243, 10, C_Cream, C_Orange, 75, false },
			{ 760, 778, 244, 14, C_WarmWhite, C_Terracotta, 76, false },
			{ 826, 850, 244, 16, C_Sand, C_Orange, 77, false },
			{ 902, 924, 243, 12, C_Cream, C_Terracotta, 78, false },
			{ 972, 992, 244, 15, C_DustyRose, C_Orange, 79, false },
			{ 1016, 1038, 243, 11, C_WarmWhite, C_Terracotta, 80, false },
			{ 1060, 1084, 244, 16, C_Sand, C_Orange, 81, false },
			{ 1098, 1122, 243, 12, C_Cream, C_Terracotta, 82, false },
		};
		static const FT FarTowers[] = {
			{ 514, 536, 250, 38, C_SlateBlue, C_Gold, 91, false },
			{ 546, 572, 252, 56, C_SteelBlue, C_Gold, 92, true },
			{ 580, 600, 250, 32, C_WarmGrey, C_Orange, 93, false },
			{ 604, 630, 252, 70, C_Navy, C_Gold, 94, true },
			{ 634, 654, 250, 44, C_Cream, C_Orange, 95, false },
			{ 668, 692, 252, 60, C_SlateBlue, C_Gold, 96, true },
			{ 704, 730, 252, 82, C_Navy, C_Gold, 97, true },
			{ 738, 756, 250, 46, C_SteelBlue, C_Orange, 98, false },
			{ 780, 812, 252, 94, C_Navy, C_Gold, 99, true },
			{ 824, 846, 250, 50, C_SlateBlue, C_Gold, 100, false },
			{ 858, 886, 252, 74, C_SteelBlue, C_Gold, 101, true },
			{ 896, 914, 250, 42, C_WarmWhite, C_Orange, 102, false },
			{ 926, 954, 252, 66, C_Navy, C_Gold, 103, true },
			{ 964, 992, 252, 86, C_SlateBlue, C_Gold, 104, true },
			{ 1002, 1024, 250, 52, C_SteelBlue, C_Gold, 105, false },
			{ 1040, 1068, 252, 62, C_Navy, C_Gold, 106, true },
			{ 1080, 1104, 250, 46, C_WarmGrey, C_Orange, 107, false },
			{ 1116, 1146, 252, 58, C_SteelBlue, C_Gold, 108, true },
			{ 1160, 1186, 250, 40, C_Sand, C_Orange, 109, false },
		};
		for (const FT& T : FarLow) BackTower(-1, T.S0, T.S1, T.Fl, 16.f, T.H, T.Frame, T.Accent, T.Seed, false, true);
		for (const FT& T : FarTowers) BackTower(-1, T.S0, T.S1, T.Fl, 18.f, T.H, T.Frame, T.Accent, T.Seed, T.bBeacon, true);
		// a couple of warm dots on the far bank (river lights)
		for (int32 i = 0; i < 10; ++i)
		{
			const float S = 560.f + i * 57.f;
			Box(Glow, S, -240.5f, 2.4f, 0.28f, 0.28f, 0.28f, (i % 2 == 0) ? G_LampWarm : G_WarmB);
		}

		// ---- end-of-avenue vista: ground + a distant tower cluster that closes the horizon beyond the bay (S 1000+)
		Up(GrassB, 1002.f, 1240.f, -8.8f, 250.f, -0.05f, FLinearColor::White, 9.f);
		Up(GrassB, 1030.f, 1240.f, -340.f, -8.8f, -0.05f, FLinearColor::White, 9.f);
		static const FT EndCluster[] = {
			{ 1010, 1042, 16, 64, C_SteelBlue, C_Gold, 111, true },
			{ 1052, 1084, 17, 86, C_Navy, C_Gold, 112, true },
			{ 1096, 1130, 18, 58, C_SlateBlue, C_Gold, 113, false },
			{ 1144, 1176, 16, 74, C_SteelBlue, C_Orange, 114, true },
			{ 1190, 1222, 18, 50, C_WarmGrey, C_Orange, 115, false },
			{ 1018, 1052, -26, 54, C_SlateBlue, C_Gold, 116, false },
			{ 1064, 1098, -32, 72, C_Navy, C_Gold, 117, true },
			{ 1112, 1144, -24, 46, C_WarmWhite, C_Orange, 118, false },
			{ 1158, 1194, -28, 62, C_SteelBlue, C_Gold, 119, true },
		};
		for (const FT& T : EndCluster) BackTower(T.Fl > 0 ? +1 : -1, T.S0, T.S1, FMath::Abs(T.Fl), 20.f, T.H, T.Frame, T.Accent, T.Seed, T.bBeacon, false);
	}

	void FCityGeo::BuildBayRing()
	{
		if (!Route) return;
		const FVector C = At(DropS, 6.6f, 0.0f);
		const float Z = 4.2f;
		auto Ring = [&](float R0, float R1, float ZOff)
		{
			const int32 Segs = 64;
			for (int32 i = 0; i < Segs; ++i)
			{
				const float A0 = (float)i / Segs * 2.f * PI, A1 = (float)(i + 1) / Segs * 2.f * PI;
				const FVector P0(C.X + FMath::Cos(A0) * R0, C.Y + FMath::Sin(A0) * R0, Z + ZOff);
				const FVector P1(C.X + FMath::Cos(A0) * R1, C.Y + FMath::Sin(A0) * R1, Z + ZOff);
				const FVector P2(C.X + FMath::Cos(A1) * R1, C.Y + FMath::Sin(A1) * R1, Z + ZOff);
				const FVector P3(C.X + FMath::Cos(A1) * R0, C.Y + FMath::Sin(A1) * R0, Z + ZOff);
				GoldB.AddQuad(P0, P1, P2, P3, FVector2D(0, 0), FVector2D(1, 0), FVector2D(1, 1), FVector2D(0, 1), FLinearColor(1.f, 0.72f, 0.28f));
			}
		};
		Ring(232.f, 258.f, 0.f);
		Ring(292.f, 302.f, 0.f);
		for (int32 i = 0; i < 4; ++i)
		{
			const float A = i * PI * 0.5f + PI * 0.25f;
			const FVector Tk(C.X + FMath::Cos(A) * 272.f, C.Y + FMath::Sin(A) * 272.f, Z + 0.4f);
			GoldB.AddBox(FTransform(FRotator(0.f, FMath::RadiansToDegrees(A) + 45.f, 0.f), Tk), FVector(22.f, 5.f, 0.6f), FLinearColor(1.f, 0.72f, 0.28f), 1.f);
		}
	}

	void FCityGeo::BuildAll()
	{
		BuildGroundAndRoads();
		BuildGate();
		BuildStartHub();
		BuildLots();
		BuildPlaza();
		BuildOfficeTower();
		BuildIntersection();
		BuildRiverside();
		BuildMarket();
		BuildFurniture();
		BuildStreetLife();
		BuildSkyline();
		BuildBayRing();
	}
} // namespace

// =========================================================================================================================
//  ENTRY: called from BuildTruckWorld when bCityScene is set
// =========================================================================================================================
void AShanhaiGameMode::BuildCityDistrict()
{
	UMaterialInterface* MatVP = ShanhaiAssets::LoadMaterial(TEXT("M_VertexPaint"));
	UMaterialInterface* MatGlow = ShanhaiAssets::LoadMaterial(TEXT("M_CityGlow"));
	UMaterialInterface* MatSigns = ShanhaiAssets::LoadMaterial(TEXT("M_CitySigns"));
	UMaterialInterface* MatRoad = ShanhaiAssets::LoadMaterial(TEXT("M_Road"));
	UMaterialInterface* MatLine = ShanhaiAssets::LoadMaterial(TEXT("M_RoadLine"));
	UMaterialInterface* MatConc = ShanhaiAssets::LoadMaterial(TEXT("M_Concrete"));
	UMaterialInterface* MatGrass = ShanhaiAssets::LoadMaterial(TEXT("M_Grass"));
	UMaterialInterface* MatWater = ShanhaiAssets::LoadMaterial(TEXT("M_Water"));
	UMaterialInterface* MatGold = ShanhaiAssets::LoadMaterial(TEXT("M_Gold"));

	FCityGeo G;
	G.Route = &TruckRoute;
	G.L = TruckRoute.Length;
	G.DropS = Truck.DropS;
	G.BuildAll();

	auto Flush = [this](const FString& Name, FShanhaiMeshBuf& B, UMaterialInterface* Mat, bool bShadow)
	{
		if (B.NumVerts() == 0 || !Mat)
		{
			return;
		}
		UProceduralMeshComponent* Proc = MakeProc(Name);
		Proc->SetCastShadow(bShadow);
		B.Build(Proc, 0, Mat);
	};
	Flush(TEXT("CityRoad"), G.RoadB, MatRoad, false);
	Flush(TEXT("CityPaving"), G.Conc, MatConc, true);
	Flush(TEXT("CityGrass"), G.GrassB, MatGrass, false);
	Flush(TEXT("CityMarkings"), G.LineB, MatLine, false);
	Flush(TEXT("CityBuildings"), G.Paint, MatVP, true);
	Flush(TEXT("CityGlow"), G.Glow, MatGlow, false);
	Flush(TEXT("CitySigns"), G.Signs, MatSigns, false);
	Flush(TEXT("CityWater"), G.WaterB, MatWater, false);
	Flush(TEXT("CityGold"), G.GoldB, MatGold, false);

	auto AddTrees = [this](const FString& Name, const FString& Group, const TArray<FTransform>& Xf)
	{
		if (Xf.Num() == 0)
		{
			return;
		}
		UInstancedStaticMeshComponent* H = MakeHism(Name, Group, TEXT(""), true);
		if (!H)
		{
			return;
		}
		for (const FTransform& T : Xf)
		{
			H->AddInstance(T, false);
		}
	};
	AddTrees(TEXT("CityCamphor"), TEXT("veg/camphor"), G.TreeCamphor);
	AddTrees(TEXT("CityGinkgo"), TEXT("veg/ginkgo"), G.TreeGinkgo);
	AddTrees(TEXT("CityMaple"), TEXT("veg/maple"), G.TreeMaple);
	AddTrees(TEXT("CityWillow"), TEXT("veg/willow"), G.TreeWillow);

	// M3.2 real PBR vehicles: kerb-side parked cars + city bus at the stop + cold-chain delivery van at the dock
	int32 VehCount = 0;
	for (const FCityGeo::FVehPlace& V : G.Vehicles)
	{
		UStaticMeshComponent* C = MakeMeshComp(V.Key, TEXT(""), StageRoot, V.Xf, /*bShadow*/true);
		if (C)
		{
			++VehCount;
			const FVector Loc = V.Xf.GetLocation();
			const FRotator Rot = V.Xf.Rotator();
			UE_LOG(LogTemp, Display, TEXT("[Shanhai][CityVeh] %-34s pos=(%.1f,%.1f,%.1f) yaw=%.1f scale=(%.2f,%.2f,%.2f)"), *V.Key, Loc.X, Loc.Y, Loc.Z, Rot.Yaw, V.Xf.GetScale3D().X, V.Xf.GetScale3D().Y, V.Xf.GetScale3D().Z);
		}
		else { UE_LOG(LogTemp, Warning, TEXT("[Shanhai][City] vehicle mesh missing for %s"), *V.Key); }
	}
	UE_LOG(LogTemp, Display, TEXT("[Shanhai] City vehicles: spawned=%d/%d (parked cars + city bus + dock van, real CC0 PBR meshes)"), VehCount, G.Vehicles.Num());

	// M3.2 real PBR buildings: street-front lots + skyline towers (replaces the old vertex-coloured box Midrise / BackTower)
	// + Fab/Megascans scanned street houses (老街 S 70..175: 3 assembled models, 10 placements replacing 5 mint.gg sub-slots)
	int32 BldCount = 0;
	int32 ScanCount = 0;
	for (const FCityGeo::FBuildingPlace& B : G.Buildings)
	{
		UStaticMeshComponent* C = MakeMeshComp(B.Key, TEXT(""), StageRoot, B.Xf, B.bShadow);
		if (C)
		{
			++BldCount;
			const FVector Loc = B.Xf.GetLocation();
			const FRotator Rot = B.Xf.Rotator();
			if (B.Key.StartsWith(TEXT("scan/")))
			{
				++ScanCount;
				UE_LOG(LogTemp, Display, TEXT("[Shanhai][CityScan] %-30s pos=(%.1f,%.1f,%.1f) yaw=%.1f scale=%.2f shadow=%d"), *B.Key, Loc.X, Loc.Y, Loc.Z, Rot.Yaw, B.Xf.GetScale3D().X, B.bShadow ? 1 : 0);
			}
			else
			{
				UE_LOG(LogTemp, Display, TEXT("[Shanhai][CityBld] %-40s pos=(%.1f,%.1f,%.1f) yaw=%.1f scale=%.2f shadow=%d"), *B.Key, Loc.X, Loc.Y, Loc.Z, Rot.Yaw, B.Xf.GetScale3D().X, B.bShadow ? 1 : 0);
			}
		}
		else { UE_LOG(LogTemp, Warning, TEXT("[Shanhai][City] building mesh missing for %s"), *B.Key); }
	}
	for (const FCityGeo::FScannedPlace& Sp : G.Scanned)
	{
		UE_LOG(LogTemp, Display, TEXT("[Shanhai][CityScan] key=%s S=%.1f side=%+d lat=%.2f (wall front; roof eave lat %.2f) yaw=%.1f"), *Sp.Key, Sp.S, Sp.Side, Sp.LatAbs, Sp.LatAbs - 0.35f, Sp.Xf.Rotator().Yaw);
	}
	UE_LOG(LogTemp, Display, TEXT("[Shanhai] City scanned buildings: spawned=%d/%d (Fab/Megascans: S1_OldPlasterHouse + S2_OldShopfront + S3_NarrowTownhouse; old-street rows replace 5 mint.gg street sub-slots)"), ScanCount, G.Scanned.Num());
	UE_LOG(LogTemp, Display, TEXT("[Shanhai] City buildings: spawned=%d/%d (real CC0 PBR mint.gg street lots + skyline towers + Fab/Megascans scanned street houses)"), BldCount, G.Buildings.Num());

	// M3.2 street life: real CC0 PBR pedestrians (mint.gg) on the pavements / plaza / riverside / market, plus Poly Haven
	// photoscan street furniture (benches, planters, litter bins, hydrants, utility cabinets, concrete barriers).
	int32 PeopleCount = 0;
	int32 PeopleHeads = 0;
	for (const FCityGeo::FPersonPlace& Pp : G.People)
	{
		UStaticMeshComponent* C = MakeMeshComp(Pp.Key, TEXT(""), StageRoot, Pp.Xf, Pp.bShadow);
		if (C)
		{
			++PeopleCount;
			PeopleHeads += Pp.Key.Contains(TEXT("family-of-four")) ? 4 : (Pp.Key.Contains(TEXT("couple-holding-hands")) ? 2 : 1);
			const FVector Loc = Pp.Xf.GetLocation();
			UE_LOG(LogTemp, Display, TEXT("[Shanhai][CityPpl] %-44s pos=(%.1f,%.1f,%.1f) yaw=%.1f scale=%.3f"), *Pp.Key, Loc.X, Loc.Y, Loc.Z, Pp.Xf.Rotator().Yaw, Pp.Xf.GetScale3D().X);
		}
		else { UE_LOG(LogTemp, Warning, TEXT("[Shanhai][City] people mesh missing for %s"), *Pp.Key); }
	}
	UE_LOG(LogTemp, Display, TEXT("[Shanhai] City people: spawned=%d/%d characters = %d people (real CC0 PBR mint.gg: commuters, bus queue, plaza family-of-four/couple/tourist/elder, riverside couple/cyclist/strollers, market staff/customers, construction worker)"), PeopleCount, G.People.Num(), PeopleHeads);

	int32 PropCount = 0, PropCompCount = 0;
	for (int32 i = 0; i < G.Props.Num(); ++i)
	{
		const FCityGeo::FPropPlace& Pr = G.Props[i];
		const TArray<FString>& Paths = ShanhaiAssets::GetMeshPaths(Pr.Key);
		int32 Parts = 0;
		if (Paths.Num() == 1)
		{
			// single-mesh scans (bench, planter, cabinet, barrier): one StaticMeshComponent
			if (MakeMeshComp(Pr.Key, TEXT(""), StageRoot, Pr.Xf, Pr.bShadow)) { Parts = 1; }
		}
		else if (Paths.Num() > 1)
		{
			// multi-part scans (hydrant / litter bin): pivot at the placed transform, then every variant part except the skipped one
			USceneComponent* Pivot = MakeGroup(FString::Printf(TEXT("CityProp_%02d"), i), StageRoot, Pr.Xf);
			TArray<UStaticMeshComponent*> Comps;
			TArray<FString> Skip;
			if (!Pr.Skip.IsEmpty()) { Skip.Add(Pr.Skip); }
			AddGroupTo(Pr.Key, Pivot, &Comps, Pr.bShadow, Skip);
			Parts = Comps.Num();
		}
		if (Parts > 0)
		{
			++PropCount;
			PropCompCount += Parts;
			const FVector Loc = Pr.Xf.GetLocation();
			UE_LOG(LogTemp, Display, TEXT("[Shanhai][CityProp] %-36s pos=(%.1f,%.1f,%.1f) yaw=%.1f scale=%.2f parts=%d skip=%s"), *Pr.Key, Loc.X, Loc.Y, Loc.Z, Pr.Xf.Rotator().Yaw, Pr.Xf.GetScale3D().X, Parts, *Pr.Skip);
		}
		else { UE_LOG(LogTemp, Warning, TEXT("[Shanhai][City] prop mesh missing for %s (group entries=%d)"), *Pr.Key, Paths.Num()); }
	}
	UE_LOG(LogTemp, Display, TEXT("[Shanhai] City props: spawned=%d/%d (%d mesh components; Poly Haven CC0 photoscan benches/planters/bins/hydrants/cabinets/barriers)"), PropCount, G.Props.Num(), PropCompCount);

	for (int32 i = 0; i < G.ExtraLights.Num(); ++i)
	{
		UPointLightComponent* L = NewObject<UPointLightComponent>(Stage, *FString::Printf(TEXT("CityLight_%02d"), i));
		L->SetMobility(EComponentMobility::Movable);
		L->SetupAttachment(StageRoot);
		L->RegisterComponent();
		L->SetWorldLocation(G.ExtraLights[i]);
		L->SetIntensity(G.LightPower[i] * 2.4f); // city lamps: warm pools on the pavement/road at dusk & night
		L->SetAttenuationRadius(G.LightRadii[i]);
		L->SetLightColor(G.LightCols[i]);
		L->SetSourceRadius(28.f);
		L->SetCastShadows(false);
		StageComps.Add(L);
	}
	UE_LOG(LogTemp, Display, TEXT("[Shanhai] City district built: route=%.1f m dropS=%.1f | verts paint=%d glow=%d signs=%d road=%d conc=%d water=%d | lights=%d trees=%d | bldg=%d (incl. scanned=%d)"),
		G.L, G.DropS, G.Paint.NumVerts(), G.Glow.NumVerts(), G.Signs.NumVerts(), G.RoadB.NumVerts(), G.Conc.NumVerts(), G.WaterB.NumVerts(),
		G.ExtraLights.Num(), G.TreeCamphor.Num() + G.TreeGinkgo.Num() + G.TreeMaple.Num() + G.TreeWillow.Num(), G.Buildings.Num(), G.Scanned.Num());
}

// M2.3: launch the 山海城 urban district (6th contract): the same truck / cockpit / mirrors / traffic / settlement code path.
void AShanhaiGameMode::StartCity()
{
	State = EShanhaiState::Playing;
	Mode = EShanhaiMode::Truck;
	bHighwayScene = false;
	bCoastalScene = false;
	bCityScene = true;
	View = EShanhaiView::Chase;
	bCamInit = false;
	PlayTime = 0.f; ShakeAmt = 0.f;
	bSeatMenu = false;
	ClearStage();
	if (MirrorPods) MirrorPods->SetVisibility(false, true);
	if (!bAutoQuit && SndClick) UGameplayStatics::PlaySound2D(this, SndClick, 0.45f * MasterVolume, 1.0f);
	BuildTruckWorld();
	ResetTruckSim();
	ShowToast(TEXT("山海城配 · 早班鲜达 · 出发"), TEXT("山海城中心仓 → 滨江生鲜门店  ·  城市干道约 0.9 km"), FLinearColor(1.f, 0.62f, 0.25f), 3.6f);
	ApplyMood(EShanhaiMode::Truck);
	if (PC) { PC->bShowMouseCursor = true; } // M5.2 DEF-02: cursor stays visible while driving for the HUD buttons
	HintOverride.Reset();
}
