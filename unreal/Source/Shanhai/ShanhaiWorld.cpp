// Copyright (c) 2026 Shanhai Between. All Rights Reserved.
// M4 world registry: recipe tables (ShanhaiCityRecipes.inl) + lookup helpers shared by the generator, menu and gameplay.

#include "ShanhaiWorld.h"
#include "ShanhaiAssets.h"
#include "ShanhaiRoute.h"
#include <initializer_list>
#include "ShanhaiCityRecipes.inl"

namespace
{
	const TArray<FShanhaiCityRecipe> GEmptyCities;
	const TArray<FShanhaiCorridorRecipe> GEmptyCorridors;

	// M5: lazily built route caches (2 m arc-length sampling) for elevation / branch queries.
	struct FRouteCache
	{
		TMap<FString, TSharedPtr<FShanhaiRoute>> City;
		TMap<FString, TSharedPtr<FShanhaiRoute>> Branch;
		TMap<FString, TSharedPtr<FShanhaiRoute>> Corridor;
		TMap<FString, TArray<float>> BranchZ; // elevation profile sampled at the branch route's 2 m points
	};
	FRouteCache& RouteCache()
	{
		static FRouteCache C;
		return C;
	}
	TSharedPtr<FShanhaiRoute> CachedRoute(TMap<FString, TSharedPtr<FShanhaiRoute>>& Map, const FString& Key, const TArray<FVector2D>& Control)
	{
		if (TSharedPtr<FShanhaiRoute>* Found = Map.Find(Key)) { return *Found; }
		TSharedPtr<FShanhaiRoute> R = MakeShared<FShanhaiRoute>();
		R->Build(Control, 2.f);
		Map.Add(Key, R);
		return R;
	}

	// Smooth Hermite profile through (S, Z) knots with Catmull-Rom style tangents (finite differences). Clamped at ends.
	float ElevProfile(const TArray<FVector2D>& K, float S)
	{
		const int32 N = K.Num();
		if (N == 0) { return 0.f; }
		if (N == 1) { return K[0].Y; }
		if (S <= K[0].X) { return K[0].Y; }
		if (S >= K[N - 1].X) { return K[N - 1].Y; }
		int32 I = 0;
		while (I + 2 < N && K[I + 1].X <= S) { ++I; }
		const float X0 = K[I].X, X1 = K[I + 1].X;
		const float H = FMath::Max(1e-3f, X1 - X0);
		const float T = FMath::Clamp((S - X0) / H, 0.f, 1.f);
		const float Y0 = K[I].Y, Y1 = K[I + 1].Y;
		const float M0 = (I > 0) ? (K[I + 1].Y - K[I - 1].Y) / FMath::Max(1e-3f, K[I + 1].X - K[I - 1].X) : (Y1 - Y0) / H;
		const float M1 = (I + 2 < N) ? (K[I + 2].Y - K[I].Y) / FMath::Max(1e-3f, K[I + 2].X - K[I].X) : (Y1 - Y0) / H;
		// Limit tangents to 3x the local secant slope to avoid overshoot on steep, short segments.
		const float Sec = (Y1 - Y0) / H;
		const float C0 = FMath::Clamp(M0, -3.f * FMath::Abs(Sec) - 0.1f, 3.f * FMath::Abs(Sec) + 0.1f);
		const float C1 = FMath::Clamp(M1, -3.f * FMath::Abs(Sec) - 0.1f, 3.f * FMath::Abs(Sec) + 0.1f);
		const float T2 = T * T, T3 = T2 * T;
		return (2.f * T3 - 3.f * T2 + 1.f) * Y0 + (T3 - 2.f * T2 + T) * H * C0 + (-2.f * T3 + 3.f * T2) * Y1 + (T3 - T2) * H * C1;
	}

	// Landmark file-name aliases: the discovery slug (career) is the key, the GLB on disk may use an earlier working
	// name from the landmark agents. ResolveLandmarkGroup() tries the primary slug first, then these aliases.
	const TArray<TPair<FString, FString>>& LandmarkAliases()
	{
		static const TArray<TPair<FString, FString>> A = {
			{ TEXT("xa_yongningmen"), TEXT("xa_citywall") },
			{ TEXT("xa_zhonglou"), TEXT("xa_bell_drum_tower") },
			{ TEXT("xa_gulou"), TEXT("xa_bell_drum_tower") },
			{ TEXT("xa_gulou"), TEXT("xa_drumtower") },
			{ TEXT("cq_libazi"), TEXT("cq_liziba") },
			{ TEXT("cq_suodao"), TEXT("cq_cablecar_bridge") },
			{ TEXT("cd_caotang"), TEXT("cd_dufu") },
			{ TEXT("cd_global"), TEXT("cd_global_center") },
			{ TEXT("xa_zhonglou"), TEXT("xa_belltower") },
			{ TEXT("xa_gulou"), TEXT("xa_drumtower") },
			{ TEXT("xa_huiminjie"), TEXT("xa_muslimquarter") },
			{ TEXT("xa_dayanta"), TEXT("xa_biggoosepagoda") },
			{ TEXT("xa_datangu"), TEXT("xa_datang") },
			{ TEXT("xa_bingmayong"), TEXT("xa_terracotta") },
			{ TEXT("cq_chaotianmen"), TEXT("cq_raffles") },
			{ TEXT("cq_chaotianmen"), TEXT("cq_raffles_city") },
			{ TEXT("cq_suodao"), TEXT("cq_cablecar") },
			{ TEXT("cq_panlong"), TEXT("cq_huangjuewan") },
			{ TEXT("cq_panlong"), TEXT("cq_panlong_interchange") },
			{ TEXT("cd_anshun"), TEXT("cd_anlan") },
			{ TEXT("cd_anshun"), TEXT("cd_anlan_bridge") },
			{ TEXT("cd_anshun"), TEXT("cd_anshun_bridge") },
			{ TEXT("xa_huiminjie"), TEXT("xa_muslim_street") },
			{ TEXT("xa_gulou"), TEXT("xa_drum_tower") },
		};
		return A;
	}
}

namespace ShanhaiWorld
{
	const TArray<FShanhaiCityRecipe>& Cities()
	{
		static const TArray<FShanhaiCityRecipe> Table = ShanhaiBuildCityRecipes();
		return Table;
	}

	const FShanhaiCityRecipe* FindCity(const FString& Id)
	{
		for (const FShanhaiCityRecipe& C : Cities())
		{
			if (C.Id.Equals(Id, ESearchCase::IgnoreCase)) { return &C; }
		}
		return nullptr;
	}

	const TArray<FShanhaiCorridorRecipe>& Corridors()
	{
		static const TArray<FShanhaiCorridorRecipe> Table = ShanhaiBuildCorridorRecipes();
		return Table;
	}

	const FShanhaiCorridorRecipe* FindCorridor(const FString& Id)
	{
		for (const FShanhaiCorridorRecipe& C : Corridors())
		{
			if (C.Id.Equals(Id, ESearchCase::IgnoreCase)) { return &C; }
		}
		return nullptr;
	}

	const FShanhaiCorridorRecipe* FindCorridorBetween(const FString& A, const FString& B)
	{
		for (const FShanhaiCorridorRecipe& C : Corridors())
		{
			if ((C.FromCity.Equals(A, ESearchCase::IgnoreCase) && C.ToCity.Equals(B, ESearchCase::IgnoreCase))
				|| (C.FromCity.Equals(B, ESearchCase::IgnoreCase) && C.ToCity.Equals(A, ESearchCase::IgnoreCase)))
			{
				return &C;
			}
		}
		return nullptr;
	}

	FString LandmarkGroupKey(const FString& CityFolder, const FString& Slug)
	{
		return FString::Printf(TEXT("landmark/%s/%s"), *CityFolder, *Slug);
	}

	FString ResolveLandmarkGroup(const FString& CityFolder, const FString& Slug)
	{
		TArray<FString> Candidates;
		Candidates.Add(Slug);
		for (const TPair<FString, FString>& Al : LandmarkAliases())
		{
			if (Al.Key.Equals(Slug, ESearchCase::IgnoreCase)) { Candidates.AddUnique(Al.Value); }
		}
		// Also accept a GLB saved with the bare slug in the city folder / root when the slug carries a cq_/xa_/cd_ prefix.
		for (const FString& C : Candidates)
		{
			const FString Keys[3] = {
				FString::Printf(TEXT("landmark/%s/%s"), *CityFolder, *C),
				FString::Printf(TEXT("landmark/%s"), *C),
				FString::Printf(TEXT("lm/%s"), *C)
			};
			for (const FString& K : Keys)
			{
				if (ShanhaiAssets::GetMeshPaths(K).Num() > 0) { return K; }
			}
		}
		return FString();
	}

	TArray<const FShanhaiLandmarkDef*> CityLandmarks(const FString& CityId)
	{
		TArray<const FShanhaiLandmarkDef*> Out;
		if (const FShanhaiCityRecipe* C = FindCity(CityId))
		{
			for (const FShanhaiLandmarkDef& L : C->Landmarks) { Out.Add(&L); }
		}
		return Out;
	}

	const FShanhaiLandmarkDef* FindLandmark(const FString& Slug)
	{
		for (const FShanhaiCityRecipe& C : Cities())
		{
			for (const FShanhaiLandmarkDef& L : C.Landmarks)
			{
				if (L.Slug.Equals(Slug, ESearchCase::IgnoreCase)) { return &L; }
			}
		}
		return nullptr;
	}

	TArray<const FShanhaiStopDef*> CityStops(const FString& CityId)
	{
		TArray<const FShanhaiStopDef*> Out;
		if (const FShanhaiCityRecipe* C = FindCity(CityId))
		{
			for (const FShanhaiStopDef& S : C->Stops) { Out.Add(&S); }
		}
		return Out;
	}

	const FShanhaiStopDef* FindStop(const FString& PoiId)
	{
		for (const FShanhaiCityRecipe& C : Cities())
		{
			for (const FShanhaiStopDef& S : C.Stops)
			{
				if (S.Id.Equals(PoiId, ESearchCase::IgnoreCase)) { return &S; }
			}
		}
		for (const FShanhaiCorridorRecipe& C : Corridors())
		{
			for (const FShanhaiStopDef& S : C.Stops)
			{
				if (S.Id.Equals(PoiId, ESearchCase::IgnoreCase)) { return &S; }
			}
		}
		return nullptr;
	}

	FVector2D RoadPointWorld(const FShanhaiRoadSpline& Road, float S, float Lat)
	{
		if (Road.Control.Num() < 2) { return FVector2D::ZeroVector; }
		FShanhaiRoute R;
		R.Build(Road.Control, 2.f);
		const FShanhaiRouteFrame F = R.FrameAt(FMath::Clamp(S, 0.f, R.Length));
		return F.Pos + F.Right * Lat;
	}

	float RoadLength(const FShanhaiRoadSpline& Road)
	{
		if (Road.Control.Num() < 2) { return 0.f; }
		FShanhaiRoute R;
		R.Build(Road.Control, 2.f);
		return R.Length;
	}

	// --------------------------------------------------------------------------------------------------- M5 elevation
	float ElevAtKnots(const TArray<FVector2D>& Knots, float S)
	{
		return ElevProfile(Knots, S);
	}

	float CityElevation(const FShanhaiCityRecipe& C, float S)
	{
		return ElevProfile(C.ElevKnots, S);
	}

	float CorridorElevation(const FShanhaiCorridorRecipe& C, float S)
	{
		return ElevProfile(C.ElevKnots, S);
	}

	float BranchElevation(const FShanhaiCityRecipe& C, const FShanhaiBranchRoad& B, float BS)
	{
		// The branch follows the artery elevation at the nearest artery S (so it matches the surrounding terrain / grass
		// and the junction elevations exactly), plus a small smooth sin^2 bump (0 at both junctions).
		TArray<float>& Zs = RouteCache().BranchZ.FindOrAdd(B.Id);
		if (Zs.Num() == 0)
		{
			const TSharedPtr<FShanhaiRoute> R = CachedRoute(RouteCache().Branch, B.Id, B.Control);
			if (!R.IsValid() || R->Pts.Num() < 2) { return CityElevation(C, B.StartS); }
			const float L = FMath::Max(1.f, R->Length);
			Zs.SetNum(R->Pts.Num());
			for (int32 i = 0; i < R->Pts.Num(); ++i)
			{
				const float S = R->Arc[i];
				const float MainS = CityNearestS(C, R->Pts[i].X, R->Pts[i].Y);
				const float T = FMath::Clamp(S / L, 0.f, 1.f);
				Zs[i] = CityElevation(C, MainS) + B.ElevBumpM * FMath::Square(FMath::Sin(PI * T));
			}
		}
		const float L = FMath::Max(1.f, BranchLength(B));
		const float F = FMath::Clamp(BS, 0.f, L) / 2.f;
		const int32 I = FMath::Clamp(FMath::FloorToInt(F), 0, FMath::Max(0, Zs.Num() - 2));
		const float A = FMath::Clamp(F - (float)I, 0.f, 1.f);
		const float Z0 = Zs.IsValidIndex(I) ? Zs[I] : CityElevation(C, B.StartS);
		const float Z1 = Zs.IsValidIndex(I + 1) ? Zs[I + 1] : Z0;
		return Z0 + (Z1 - Z0) * A;
	}

	float CityElevationAtXY(const FShanhaiCityRecipe& C, float X, float Y)
	{
		return CityElevation(C, CityNearestS(C, X, Y));
	}

	float CityNearestS(const FShanhaiCityRecipe& C, float X, float Y)
	{
		if (C.Roads.Num() == 0) { return 0.f; }
		const TSharedPtr<FShanhaiRoute> R = CachedRoute(RouteCache().City, C.Id, C.Roads[0].Control);
		if (!R.IsValid() || R->Pts.Num() < 2) { return 0.f; }
		float BestD = TNumericLimits<float>::Max();
		int32 Best = 0;
		for (int32 i = 0; i < R->Pts.Num(); i += 2)
		{
			const float D = FVector2D::DistSquared(FVector2D(X, Y), R->Pts[i]);
			if (D < BestD) { BestD = D; Best = i; }
		}
		return R->Arc[Best];
	}

	// --------------------------------------------------------------------------------------------------- M5 branch roads
	const TArray<FShanhaiBranchRoad>& CityBranches(const FString& CityId)
	{
		if (const FShanhaiCityRecipe* C = FindCity(CityId)) { return C->Branches; }
		static const TArray<FShanhaiBranchRoad> Empty;
		return Empty;
	}

	const FShanhaiBranchRoad* FindBranch(const FString& BranchId)
	{
		for (const FShanhaiCityRecipe& C : Cities())
		{
			for (const FShanhaiBranchRoad& B : C.Branches)
			{
				if (B.Id.Equals(BranchId, ESearchCase::IgnoreCase)) { return &B; }
			}
		}
		return nullptr;
	}

	TArray<const FShanhaiStopDef*> CityBranchStops(const FString& CityId)
	{
		TArray<const FShanhaiStopDef*> Out;
		if (const FShanhaiCityRecipe* C = FindCity(CityId))
		{
			for (const FShanhaiBranchRoad& B : C->Branches)
			{
				for (const FShanhaiStopDef& S : B.Stops) { Out.Add(&S); }
			}
		}
		return Out;
	}

	float BranchLength(const FShanhaiBranchRoad& B)
	{
		if (B.Control.Num() < 2) { return 0.f; }
		const TSharedPtr<FShanhaiRoute> R = CachedRoute(RouteCache().Branch, B.Id, B.Control);
		return R.IsValid() ? R->Length : 0.f;
	}

	FVector2D BranchPointWorld(const FShanhaiBranchRoad& B, float S, float Lat)
	{
		if (B.Control.Num() < 2) { return FVector2D::ZeroVector; }
		const TSharedPtr<FShanhaiRoute> R = CachedRoute(RouteCache().Branch, B.Id, B.Control);
		if (!R.IsValid()) { return FVector2D::ZeroVector; }
		const FShanhaiRouteFrame F = R->FrameAt(FMath::Clamp(S, 0.f, R->Length));
		return F.Pos + F.Right * Lat;
	}

	FShanhaiRouteFrame BranchFrameAt(const FShanhaiBranchRoad& B, float S)
	{
		FShanhaiRouteFrame F;
		if (B.Control.Num() < 2) { return F; }
		const TSharedPtr<FShanhaiRoute> R = CachedRoute(RouteCache().Branch, B.Id, B.Control);
		if (!R.IsValid()) { return F; }
		return R->FrameAt(FMath::Clamp(S, 0.f, R->Length));
	}

	bool NearestBranchPoint(const FShanhaiBranchRoad& B, float X, float Y, float& OutS, float& OutDist, float& OutLat)
	{
		if (B.Control.Num() < 2) { return false; }
		const TSharedPtr<FShanhaiRoute> R = CachedRoute(RouteCache().Branch, B.Id, B.Control);
		if (!R.IsValid() || R->Pts.Num() < 2) { return false; }
		float S = 0.f, Lat = 0.f;
		R->Nearest(FVector2D(X, Y), S, Lat);
		OutS = S; OutLat = Lat;
		const FShanhaiRouteFrame F = R->FrameAt(S);
		// TRUE distance to the branch centreline = distance to the nearest centreline point F.Pos. (The old form
		// `P to F.Pos + F.Right*Lat` reconstructs P itself for points far off the road and returned ~0 for any point in
		// the city: it broke nearest-branch selection in ProjectDrive and BranchBlocked over-culling on the artery.)
		OutDist = FVector2D::Distance(FVector2D(X, Y), F.Pos);
		return true;
	}
}
