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
}
