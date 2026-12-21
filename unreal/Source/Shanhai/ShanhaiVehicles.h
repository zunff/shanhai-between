// Copyright (c) 2026 Shanhai Between. All Rights Reserved.
//
// Real CC0 PBR vehicle catalogue (mint.gg, see public/models/vehicles/SOURCES.md).
// Every traffic car, kerb-side parked car, the city bus and the dock delivery van now use one of these
// imported GLB StaticMeshes instead of the old code-drawn box cars. Numbers below are measured from the
// imported assets (artifacts/ue/veh-bounds.txt): imported mesh units are cm, X = width, Y = length,
// Z = height, origin at the bbox centre. RawMinZ is how far the lowest vertex (tyre contact patch) sits
// below the origin, in cm. Placement scales each axis to a realistic road-vehicle size in metres.

#pragma once

#include "CoreMinimal.h"

namespace ShanhaiVehicles
{
	struct FSpec
	{
		const TCHAR* Key;              // group key in ShanhaiAssets, e.g. "veh/blue-sedan-car"
		float RawW, RawL, RawH, RawMinZ; // imported bbox in cm (RawMinZ = distance origin -> bottom)
		float Len, Wid, Hgt;           // target size in metres
		float YawOff;                  // yaw added so the model nose (+Z in glTF) points along the route tangent
	};

	// Route frame convention: F.Yaw = atan2(-T.X, T.Y), so a component yaw of F.Yaw already points local +Y along the
	// route tangent. Interchange imports the GLB cars nose-first along local +Y (verified in shots: with a +90 deg
	// offset they showed side-on). YawOff = 0 therefore drives the nose forwards; oncoming cars add PI.
	inline constexpr float GModelYawOff = 0.f;

	inline const TArray<FSpec>& Catalog()
	{
		static const TArray<FSpec> C = {
			// ---- sedans (5) ----
			{ TEXT("veh/blue-sedan-car"),            81.8f, 190.6f,  59.4f, 29.7f,  4.58f, 1.80f, 1.44f, GModelYawOff },
			{ TEXT("veh/silver-sedan-car"),          83.0f, 189.8f,  62.6f, 31.3f,  4.62f, 1.82f, 1.46f, GModelYawOff },
			{ TEXT("veh/teal-sedan-car"),            89.6f, 190.4f,  64.1f, 31.9f,  4.60f, 1.82f, 1.45f, GModelYawOff },
			{ TEXT("veh/red-sedan-car"),             87.4f, 190.1f,  64.0f, 32.1f,  4.55f, 1.80f, 1.44f, GModelYawOff },
			{ TEXT("veh/yellow-sedan-car"),          89.2f, 190.5f,  66.3f, 33.3f,  4.60f, 1.82f, 1.46f, GModelYawOff },
			// ---- hatchbacks / compact EV (3) ----
			{ TEXT("veh/blue-hatchback-car"),        95.7f, 190.3f,  74.5f, 42.7f,  4.12f, 1.78f, 1.52f, GModelYawOff },
			{ TEXT("veh/teal-compact-hatchback"),    91.6f, 189.9f,  74.3f, 41.6f,  4.05f, 1.76f, 1.50f, GModelYawOff },
			{ TEXT("veh/yellow-electric-hatchback"), 95.4f, 189.5f,  77.0f, 38.5f,  4.15f, 1.80f, 1.54f, GModelYawOff },
			// ---- SUVs / crossovers (4) ----
			{ TEXT("veh/white-crossover-suv"),       90.9f, 189.8f,  70.6f, 35.2f,  4.62f, 1.88f, 1.66f, GModelYawOff },
			{ TEXT("veh/gray-crossover-suv"),        88.5f, 190.8f,  77.4f, 40.9f,  4.65f, 1.88f, 1.68f, GModelYawOff },
			{ TEXT("veh/black-crossover-suv"),       89.3f, 190.6f,  68.1f, 34.0f,  4.60f, 1.88f, 1.64f, GModelYawOff },
			{ TEXT("veh/blue-suv"),                  90.5f, 189.9f,  84.4f, 42.1f,  4.68f, 1.90f, 1.74f, GModelYawOff },
			// ---- MPVs (2) ----
			{ TEXT("veh/minivan"),                   83.4f, 190.1f,  70.4f, 35.3f,  4.88f, 1.86f, 1.72f, GModelYawOff },
			{ TEXT("veh/yellow-minivan"),            90.3f, 190.4f,  73.5f, 36.7f,  4.90f, 1.86f, 1.74f, GModelYawOff },
			// ---- taxi (1) ----
			{ TEXT("veh/white-taxi-sedan"),          81.1f, 190.2f,  74.2f, 37.8f,  4.62f, 1.80f, 1.58f, GModelYawOff },
			// ---- vans (3) ----
			{ TEXT("veh/white-delivery-van"),        80.1f, 189.8f,  86.4f, 45.3f,  5.35f, 1.96f, 2.28f, GModelYawOff },
			{ TEXT("veh/refrigerated-delivery-van"), 85.4f, 189.8f, 118.3f, 59.5f,  5.80f, 2.20f, 2.95f, GModelYawOff },
			{ TEXT("veh/compact-cargo-van"),        106.1f, 189.7f,  95.0f, 47.6f,  5.35f, 2.05f, 2.42f, GModelYawOff },
			// ---- buses / minibus (3) ----
			{ TEXT("veh/blue-city-bus"),             55.3f, 189.0f,  70.0f, 35.0f, 10.50f, 2.50f, 3.15f, GModelYawOff },
			{ TEXT("veh/red-city-bus"),              59.4f, 190.7f,  72.7f, 36.0f, 10.40f, 2.50f, 3.12f, GModelYawOff },
			{ TEXT("veh/passenger-minibus"),         59.8f, 189.8f,  77.2f, 38.6f,  6.60f, 2.08f, 2.68f, GModelYawOff },
		};
		return C;
	}

	inline const FSpec* FindSpec(const FString& Key)
	{
		for (const FSpec& S : Catalog())
		{
			if (Key.Equals(S.Key, ESearchCase::IgnoreCase))
			{
				return &S;
			}
		}
		return nullptr;
	}

	// Component scale (raw imported mesh is already in cm at ~1.9 m length, so scales are ~2-6).
	inline FVector ScaleFor(const FSpec& S)
	{
		return FVector(S.Wid * 100.f / S.RawW, S.Len * 100.f / S.RawL, S.Hgt * 100.f / S.RawH);
	}

	// Metres the lowest vertex sits below the component pivot at the given scale.
	inline float BottomDropM(const FSpec& S, const FVector& Scale)
	{
		return S.RawMinZ * 0.01f * Scale.Z;
	}
}
