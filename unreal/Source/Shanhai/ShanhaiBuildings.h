// Copyright (c) 2026 Shanhai Between. All Rights Reserved.
//
// Real CC0 PBR building catalogue (mint.gg, see public/models/city_assets/SOURCES.md).
// M3.2 visual upgrade: the 33 street-front lots and the skyline rows of 山海城 now use these imported GLB
// StaticMeshes instead of vertex-coloured box towers. RawW / RawH / RawD are the imported bbox extents measured
// from the GLB POSITION accessors (normalised: longest side ≈ 1.9, origin at the bbox centre, glTF Y-up →
// UE: X = width, Y = depth, Z = height after Interchange). Placement scales are metres / raw units.
//
// Orientation: the models were authored with the facade toward glTF +Z, which Interchange maps to local +Y
// (same convention as the vehicles in ShanhaiVehicles.h). A street building is placed with yaw = routeYaw ± 90°
// so that local +Y points at the road (see ShanhaiCity.cpp PlaceStreetBuilding) and the roof stays up (+Z).

#pragma once

#include "CoreMinimal.h"

namespace ShanhaiBuildings
{
	struct FSpec
	{
		const TCHAR* Slug;
		float RawW;   // along the street (X)
		float RawH;   // up (Z in UE)
		float RawD;   // depth away from the street (Y)
		float MaxH;   // realistic height cap in metres for a street building (0 = skyline tower, use requested H)
	};

	// ---- street-front models (临街地块; 15 个) ----
	inline const TArray<FSpec>& StreetCatalog()
	{
		static const TArray<FSpec> C = {
			{ TEXT("asian-shophouse-row"),            1.902f, 1.338f, 1.540f, 12.5f }, // 0  old arcade row houses (low)
			{ TEXT("japanese-convenience-store"),     1.922f, 1.904f, 1.914f, 19.0f }, // 1  brick corner store block
			{ TEXT("brick-apartment-building"),       1.496f, 1.893f, 1.153f, 25.0f }, // 2  beige brick 6F apartments
			{ TEXT("small-apartment-building"),       1.561f, 1.920f, 1.608f, 24.0f }, // 3  white / terracotta 5F
			{ TEXT("korean-villa-apartment-building"), 1.879f, 1.717f, 1.907f, 18.0f }, // 4  brick-white villa block
			{ TEXT("modern-apartment-building"),      1.398f, 1.904f, 1.105f, 25.0f }, // 5  white/black balconies
			{ TEXT("three-storey-house"),             1.453f, 1.870f, 1.462f, 14.0f }, // 6  black/white 3-storey
			{ TEXT("modern-townhouse"),               0.999f, 1.911f, 1.717f, 16.0f }, // 7  narrow modern townhouse
			{ TEXT("kyoto-machiya-townhouse"),        1.217f, 1.901f, 1.326f, 13.0f }, // 8  wooden lattice machiya
			{ TEXT("chinese-restaurant"),             1.894f, 1.766f, 1.603f, 17.0f }, // 9  green-roof Chinese restaurant
			{ TEXT("japanese-ramen-shop"),            1.679f, 1.898f, 1.460f, 10.0f }, // 10 dark wood ramen shop
			{ TEXT("japanese-wooden-house"),          1.926f, 1.524f, 1.817f, 11.0f }, // 11 wooden house
			{ TEXT("korean-hanok-house"),             1.907f, 1.318f, 1.359f, 11.0f }, // 12 hanok tile-roof house
			{ TEXT("chinese-courtyard-house"),        1.885f, 0.681f, 1.892f,  8.0f }, // 13 courtyard compound (low)
			{ TEXT("residential-building"),           1.307f, 1.876f, 1.182f, 28.0f }, // 14 white/orange balcony block
			{ TEXT("japanese-apartment-building"),    1.737f, 1.881f, 1.666f, 23.0f }, // 15 Japanese apartment block
		};
		return C;
	}

	// Order in which the 15 street models are handed to the successive street sub-slots (no two neighbours equal;
	// old arcade / wooden houses mixed with brick / concrete apartment blocks for a lived-in East-Asian street).
	inline const TArray<int32>& StreetOrder()
	{
		static const TArray<int32> O = {
			0, 10, 2, 8, 1, 11, 5, 12, 9, 3, 6, 4, 13, 14, 7, 15,
			10, 0, 2, 9, 1, 7, 5, 8, 3, 11, 14, 4, 15, 6,
			0, 10, 2, 13, 5, 3, 12, 1, 14, 7, 9, 15, 0, 4, 8, 6, 11, 2, 5, 3, 9, 1, 14, 15, 0, 7, 8, 6, 12, 10, 2, 5, 11, 13, 14,
		};
		return O;
	}

	// ---- skyline / backdrop tower models (5 个; 真实 PBR 塔楼，按 BackTower 的槽位高度等比缩放) ----
	inline const TArray<FSpec>& TowerCatalog()
	{
		static const TArray<FSpec> C = {
			{ TEXT("hong-kong-apartment-tower"), 0.476f, 1.889f, 0.458f, 0.f }, // slender high-density tower
			{ TEXT("apartment-tower-block"),     0.828f, 1.901f, 0.659f, 0.f },
			{ TEXT("glass-office-building"),     1.212f, 1.902f, 1.123f, 0.f },
			{ TEXT("modern-office-building"),    1.598f, 1.895f, 1.533f, 0.f },
			{ TEXT("mid-rise-office-building"),  1.410f, 1.903f, 1.578f, 0.f },
		};
		return C;
	}
}
