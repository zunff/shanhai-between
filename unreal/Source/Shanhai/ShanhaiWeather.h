// Copyright (c) 2026 Shanhai Between. All Rights Reserved.
//
// M5 weather / time-of-day (weather-time): a single 1:12 game clock (Career.GameMinutes) drives a real
// day/night cycle (sun elevation/azimuth/colour/intensity, sky light, height fog, sky atmosphere, post
// process, night street lights) and a deterministic daily weather schedule (Clear / Rain / Fog, 1-2 changes
// per game day from the save's weather seed). Rain adds camera-space rain streaks in every view, a wet /
// shallow-puddle road material, a first-person windscreen rain layer and animated wipers.
//
// Pure functions (namespace ShanhaiWeather) are free of UObject state and can be unit-tested from the
// `weather` auto script; FShanhaiWeatherRuntime is the per-GameMode driver that owns the components.

#pragma once

#include "CoreMinimal.h"
#include "ShanhaiWorld.h"
#include "ProceduralMeshComponent.h"
#include "UObject/StrongObjectPtr.h"

class AShanhaiGameMode;
class ADirectionalLight;
class ASkyLight;
class AExponentialHeightFog;
class ASkyAtmosphere;
class APostProcessVolume;
class UProceduralMeshComponent;
class USceneComponent;
class UMaterialInstanceDynamic;
class UPointLightComponent;
class UStaticMeshComponent;

namespace ShanhaiWeather
{
	// 0 = Clear (晴) / 1 = Rain (雨) / 2 = Fog (雾). Matches Career.WeatherMode lock values (-1 = auto).
	enum class EKind : int32 { Clear = 0, Rain = 1, Fog = 2 };
	constexpr int32 ModeAuto = -1;

	// Day 0 = 2026-12-22 (winter solstice): sunrise ~07:00, sunset ~17:00 for the 30°N reference latitude.
	constexpr int64 NewGameMinutes = 420; // 07:00
	constexpr int32 DefaultWeatherSeed = 20261222;

	struct FTimeOfDay
	{
		int32 Day = 0;            // whole game days since Day 0 00:00
		int32 MinuteOfDay = 0;    // 0..1439
		float Hour = 0.f;         // 0..24
		float SunElevation = 0.f; // geometric sun elevation in degrees (negative below horizon)
		float SunAzimuth = 0.f;   // degrees from north, clockwise (90 = east, 180 = south, 270 = west)
		float Night = 0.f;        // 0 = day, 1 = full night (sun below -6 deg)
		FString ClockText;        // "07:00"
		FString PeriodName;       // 清晨 / 上午 / 正午 / 下午 / 黄昏 / 夜晚
	};

	// One game day's deterministic weather plan: `Kind0` at 00:00 (carried over from the previous day's
	// final state, so the midnight boundary never counts as an extra change), then Change1Min -> Kind1 and
	// optionally Change2Min -> Kind2. Changes == 1 or 2.
	struct FDayPlan
	{
		EKind Kind0 = EKind::Clear;
		EKind Kind1 = EKind::Clear;
		EKind Kind2 = EKind::Clear;
		int32 Change1Min = 600; // minutes of day, 5-minute grid, 06:30..11:00
		int32 Change2Min = 1000; // 14:00..20:00 (only when bHasSecond)
		bool bHasSecond = false;
		int32 Changes = 1;
	};

	struct FState
	{
		int64 GameMinutes = NewGameMinutes;
		int32 Day = 0;
		FTimeOfDay Time;
		EKind Kind = EKind::Clear;       // current/target weather kind (for HUD + career hooks)
		EKind TargetKind = EKind::Clear;
		float Rain = 0.f;                // smoothed 0..1
		float Fog = 0.f;                 // smoothed 0..1
		float Clear = 1.f;               // 1 - Rain - Fog
		float SunElevation = 0.f;
		float SunAzimuth = 0.f;
		float Night = 0.f;               // 0 day .. 1 night
		float LightEl = 0.f;             // light direction actually used (sun by day, moon at night), degrees
		float LightAz = 0.f;
		FLinearColor SunColor = FLinearColor::White;
		float SunIntensity = 11.f;
		FLinearColor SkyColor = FLinearColor::White;
		float SkyIntensity = 2.4f;
		FLinearColor SkyLower = FLinearColor(0.16f, 0.13f, 0.10f);
		float FogDensity = 0.002f;
		float FogHeightFalloff = 0.06f;
		float FogMaxOpacity = 0.6f;
		float FogStartDistance = 2200.f;
		FLinearColor FogColor = FLinearColor::White;
		FLinearColor FogDirectional = FLinearColor::White;
		float FogDirectionalExponent = 8.f;
		float ExposureBias = 0.4f;
		float ExposureMin = 2.2f;
		float ExposureMax = 7.5f;
		float Bloom = 0.4f;
		float Vignette = 0.4f;
		float Grain = 0.1f;
		float Saturation = 1.f;
		float Contrast = 1.f;
		float MieScale = 0.006f;
		float AerialScale = 1.4f;
		float LightFactor = 0.f;         // 0 = street lights / window glow off (day), 1 = full night
		float Glow = 1.18f;              // M_CityGlowWeather scalar
		float RainOpacity = 0.f;         // M_RainStreak Opacity
		float RainBrightness = 0.6f;     // M_RainStreak Brightness
		float WindshieldOpacity = 0.f;   // M_WindshieldRain Opacity
		float Wetness = 0.f;             // M_RoadWeather Wet scalar
		FString Label;                   // "07:00 · 晴" (HUD / logs)
	};

	// ---- pure model -----------------------------------------------------------------------------------
	FTimeOfDay ComputeTime(int64 GameMinutes);
	FDayPlan BuildDayPlan(int32 Seed, int32 DayIndex);
	EKind WeatherAt(int32 Seed, int64 GameMinutes);
	EKind TargetKind(int32 Seed, int64 GameMinutes, int32 WeatherMode); // WeatherMode: -1 auto / 0 / 1 / 2
	EKind KindFromMode(int32 WeatherMode);
	const TCHAR* KindName(EKind K);       // 晴 / 雨 / 雾
	FString KindLabel(EKind K);           // 晴 / 雨 / 雾 (FString)
	FString PeriodName(int64 GameMinutes);
	int32 DayIndex(int64 GameMinutes);
	float MinuteOfDay(int64 GameMinutes);
	FString FormatClock(int64 GameMinutes); // "07:00"
	// Environment state for a given smoothed rain/fog blend (both 0..1).
	FState ComputeState(int64 GameMinutes, int32 Seed, int32 WeatherMode, float RainBlend, float FogBlend);
	// Self-test of the pure model (determinism, daily change count, day/night curves, weather ordering).
	// Returns true when every check passes; appends one line per check to OutLines.
	bool RunSelfTest(TArray<FString>& OutLines, int32 Seed = DefaultWeatherSeed);
}

// =====================================================================================================================
//  Runtime driver: owns the rain / windscreen / wiper components, swaps the wet road material on zone road meshes,
//  dims/brightens world point lights and glow meshes, and applies the computed environment to the GameMode actors.
// =====================================================================================================================
class FShanhaiWeatherRuntime
{
public:
	FShanhaiWeatherRuntime();
	~FShanhaiWeatherRuntime();

	void Init(AShanhaiGameMode* InGM);
	void Shutdown();

	// Called every Tick after gameplay/camera updates and before RefreshUi. `bSnap` = auto-script / debug: weather
	// blend snaps to the target immediately (deterministic screenshots); otherwise it eases over a few seconds.
	void Update(float Dt, int64 GameMinutes, int32 Seed, int32 WeatherMode, bool bMenuBackdrop, bool bFirstPerson, bool bSnap);

	const ShanhaiWeather::FState& GetState() const { return State; }
	FString HudLabel() const { return State.Label; }
	bool IsRaining() const { return State.Rain > 0.05f; }
	float RainAmount() const { return State.Rain; }
	float Wetness() const { return State.Wetness; }

	// --- test / diagnostics accessors (read by the `weather` auto script and the report) ---
	int32 RainDropCount() const { return RainDrops.Num(); }
	int32 RoadMatCount() const { return RoadMIDs.Num(); }
	int32 GlowMatCount() const { return GlowMIDs.Num(); }
	int32 LitLightCount() const { return LightBase.Num(); }
	bool IsWiperRigVisible() const;
	float WiperAngle() const { return CurWiperAngle; }
	int32 WiperSweepCount() const { return WiperSweeps; }
	bool IsGlassVisible() const;
	bool IsRainVisible() const;
	bool IsSSREnabled() const { return bSSROn; }
	int32 AppliedSweeps() const { return WiperSweeps; }
	void ResetSweepCounter() { WiperSweeps = 0; }
	FString DebugSummary() const;

private:
	void EnsureInit();
	void ApplyEnvironment();
	void ScanWorld();
	void UpdateWorldMaterials();
	void UpdateRain(float Dt);
	void UpdateCockpit(float Dt, bool bFirstPerson);
	void EnsureCockpitAttached();
	void SetSSR(bool bOn);

	AShanhaiGameMode* GM = nullptr;
	bool bInit = false;
	ShanhaiWeather::FState State;
	float CurRain = 0.f;
	float CurFog = 0.f;
	float LastWet = -1.f;
	float LastGlow = -1.f;
	float LastLightFactor = -1.f;

	// ---- camera-space rain streaks ----
	struct FRainDrop
	{
		FVector Pos = FVector::ZeroVector; // camera space, metres: X right, Y forward, Z up
		float Speed = 20.f;
		float Len = 0.7f;
		float Width = 0.018f;
		float Drift = 0.f;
	};
	TArray<FRainDrop> RainDrops;
	FRandomStream RainRng;
	// Components are created with outer = GameMode->Stage (which owns them through its OwnedComponents list),
	// so raw pointers here stay valid across ClearStage() / zone rebuilds; the runtime destroys them in Shutdown().
	UProceduralMeshComponent* RainMesh = nullptr;
	UMaterialInstanceDynamic* RainMID = nullptr;
	TArray<FVector> RainVerts;
	TArray<FVector> RainNorms;
	TArray<FVector2D> RainUVs;
	TArray<FLinearColor> RainCols;
	TArray<FProcMeshTangent> RainTans;
	FVector PrevCamPos = FVector::ZeroVector;
	bool bHavePrevCam = false;
	float RainFade = 0.f;

	// ---- first-person windscreen + wipers ----
	UProceduralMeshComponent* GlassMesh = nullptr;
	UMaterialInstanceDynamic* GlassMID = nullptr;
	USceneComponent* WiperPivot = nullptr;
	UProceduralMeshComponent* WiperMesh = nullptr;
	TWeakObjectPtr<USceneComponent> CockpitParent; // TruckIntGroup we attached to
	TWeakObjectPtr<UStaticMeshComponent> HiddenStaticWiper;
	float CurWiperAngle = -0.52f;
	float WiperClock = 0.f;
	int32 WiperSweeps = 0;
	float LastWiperDirX = 0.f, LastWiperDirY = 1.f, LastWiperCleared = -1.f;

	// ---- world materials / lights ----
	TMap<TWeakObjectPtr<UProceduralMeshComponent>, TStrongObjectPtr<UMaterialInstanceDynamic>> RoadMIDs;
	TMap<TWeakObjectPtr<UProceduralMeshComponent>, TStrongObjectPtr<UMaterialInstanceDynamic>> GlowMIDs;
	TMap<TWeakObjectPtr<UPointLightComponent>, float> LightBase;
	float ScanClock = 0.f;
	bool bSSROn = false;
	bool bSSRWanted = false;
};
