// Copyright (c) 2026 Shanhai Between. All Rights Reserved.
//
// M5 weather / time-of-day (weather-time). See ShanhaiWeather.h for the model overview.
//
//   * Pure model (namespace ShanhaiWeather): 1:12 clock -> solar elevation/azimuth (30 deg N, solar noon 12:00,
//     Day 0 = winter solstice), deterministic per-day weather schedule from (save seed, day index), and the full
//     environment state (sun / sky / fog / atmosphere / post-process / night-light / rain / wetness) for a
//     given smoothed rain+fog blend.
//   * Runtime (FShanhaiWeatherRuntime): owns the rain streak mesh (camera-space quads rebuilt every frame),
//     the first-person windscreen rain layer + animated wiper, swaps the wet/puddle road material onto every
//     built zone road mesh, dims world point lights and window-glow by day, and enables SSR only while raining
//     on High/Medium (the dry bench baseline stays byte-for-byte the old reflection method).
//
// Debug: console commands ShanhaiWeather.SetTime HH:MM / SetMode auto|clear|rain|fog / Clear / Info.

#include "ShanhaiWeather.h"
#include "ShanhaiGameMode.h"
#include "ShanhaiAssets.h"
#include "ShanhaiMesh.h"

#include "Camera/CameraActor.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SkyAtmosphereComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/Engine.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/PostProcessVolume.h"
#include "Engine/SkyLight.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "ProceduralMeshComponent.h"

// =====================================================================================================================
//  PURE MODEL
// =====================================================================================================================
namespace ShanhaiWeather
{
	namespace
	{
		FORCEINLINE uint32 HashSeed(int32 Seed, int32 Day, uint32 Salt)
		{
			uint32 H = (uint32)Seed * 2654435761u + (uint32)Day * 2246822519u + Salt * 3266489917u + 0x9E3779B9u;
			H ^= H >> 15; H *= 2246822519u; H ^= H >> 13; H *= 3266489917u; H ^= H >> 16;
			return H;
		}
		FORCEINLINE float HashUnit(int32 Seed, int32 Day, uint32 Salt)
		{
			return (float)(HashSeed(Seed, Day, Salt) & 0xFFFFFFu) / 16777216.f;
		}
		EKind PickKind(int32 Seed, int32 Day, uint32 Salt, EKind Avoid)
		{
			const float R = HashUnit(Seed, Day, Salt);
			// Clear 52% / Rain 26% / Fog 22%; never repeat the previous state on a change.
			EKind K = R < 0.52f ? EKind::Clear : (R < 0.78f ? EKind::Rain : EKind::Fog);
			if (K == Avoid) { K = (K == EKind::Clear) ? EKind::Rain : EKind::Clear; }
			return K;
		}
		bool HasSecondChange(int32 Seed, int32 Day)
		{
			return HashUnit(Seed, Day, 0x51u) < 0.55f;
		}
		// Final weather kind of a day (before midnight). Kind1/Kind2 depend only on this day's hashes plus the
		// previous day's final kind (through the "avoid repeat" rule); computed iteratively so any day index works.
		EKind FinalKindOfDay(int32 Seed, int32 Day)
		{
			EKind Prev = EKind::Clear;
			for (int32 d = 0; d <= Day; ++d)
			{
				const EKind K0 = (d == 0) ? EKind::Clear : Prev;
				const EKind K1 = PickKind(Seed, d, 2u, K0);
				const EKind K2 = PickKind(Seed, d, 3u, K1);
				Prev = HasSecondChange(Seed, d) ? K2 : K1;
			}
			return Prev;
		}
	}

	EKind KindFromMode(int32 WeatherMode)
	{
		switch (WeatherMode)
		{
		case 0: return EKind::Clear;
		case 1: return EKind::Rain;
		case 2: return EKind::Fog;
		default: return EKind::Clear;
		}
	}

	const TCHAR* KindName(EKind K)
	{
		switch (K)
		{
		case EKind::Rain: return TEXT("雨");
		case EKind::Fog: return TEXT("雾");
		default: return TEXT("晴");
		}
	}

	FString KindLabel(EKind K) { return FString(KindName(K)); }

	int32 DayIndex(int64 GameMinutes) { return (int32)(FMath::Max<int64>(0, GameMinutes) / 1440); }
	float MinuteOfDay(int64 GameMinutes) { return (float)(FMath::Max<int64>(0, GameMinutes) % 1440); }

	FString FormatClock(int64 GameMinutes)
	{
		const int32 M = (int32)(FMath::Max<int64>(0, GameMinutes) % 1440);
		return FString::Printf(TEXT("%02d:%02d"), M / 60, M % 60);
	}

	FString PeriodNameFromTime(const FTimeOfDay& T); // defined next to ComputeTime below
	FString PeriodName(int64 GameMinutes)
	{
		return PeriodNameFromTime(ComputeTime(GameMinutes));
	}

	FString PeriodNameFromTime(const FTimeOfDay& T)
	{
		if (T.SunElevation < -8.f) { return TEXT("夜晚"); }
		if (T.Hour < 8.f) { return TEXT("清晨"); }
		if (T.Hour < 11.f) { return TEXT("上午"); }
		if (T.Hour < 14.f) { return TEXT("正午"); }
		if (T.Hour < 17.f) { return TEXT("下午"); }
		if (T.Hour < 19.5f) { return TEXT("黄昏"); }
		return TEXT("夜晚");
	}

	FTimeOfDay ComputeTime(int64 GameMinutes)
	{
		FTimeOfDay T;
		const int64 M = FMath::Max<int64>(0, GameMinutes);
		T.Day = (int32)(M / 1440);
		T.MinuteOfDay = (int32)(M % 1440);
		T.Hour = (float)T.MinuteOfDay / 60.f;

		// Seasonal declination: Day 0 = 2026-12-22 (winter solstice), 365-day cycle.
		const float DayOfYear = FMath::Fmod(355.f + (float)(T.Day % 365), 365.f);
		const float LatRad = FMath::DegreesToRadians(29.56f); // Chongqing / Chengdu / Xi'an reference belt
		const float Dec = FMath::DegreesToRadians(-23.44f * FMath::Cos(2.f * PI * (DayOfYear + 10.f) / 365.f));
		// Local solar noon at 12:00 (game clock is local time); hour angle in degrees -> radians.
		const float H = FMath::DegreesToRadians((T.Hour - 12.f) * 15.f);
		const float SinEl = FMath::Sin(LatRad) * FMath::Sin(Dec) + FMath::Cos(LatRad) * FMath::Cos(Dec) * FMath::Cos(H);
		T.SunElevation = FMath::RadiansToDegrees(FMath::Asin(FMath::Clamp(SinEl, -1.f, 1.f)));
		const float CosEl = FMath::Max(0.001f, FMath::Cos(FMath::DegreesToRadians(T.SunElevation)));
		const float CosAz = (FMath::Sin(Dec) - FMath::Sin(LatRad) * SinEl) / FMath::Max(0.001f, FMath::Cos(LatRad) * CosEl);
		const float Az = FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(CosAz, -1.f, 1.f)));
		T.SunAzimuth = (H > 0.f) ? (360.f - Az) : Az; // morning east (<180), afternoon west (>180)
		T.Night = 1.f - FMath::Clamp((T.SunElevation + 6.f) / 8.f, 0.f, 1.f); // 1 below -6 deg, 0 above +2 deg
		T.ClockText = FString::Printf(TEXT("%02d:%02d"), T.MinuteOfDay / 60, T.MinuteOfDay % 60);
		T.PeriodName = PeriodNameFromTime(T);
		return T;
	}

	FDayPlan BuildDayPlan(int32 Seed, int32 Day)
	{
		FDayPlan P;
		const int32 D = FMath::Max(0, Day);
		P.Kind0 = (D == 0) ? EKind::Clear : FinalKindOfDay(Seed, D - 1);
		P.Kind1 = PickKind(Seed, D, 2u, P.Kind0);
		P.Kind2 = PickKind(Seed, D, 3u, P.Kind1);
		P.bHasSecond = HasSecondChange(Seed, D);
		// Changes land on a 5-minute grid: first 06:30..11:00, second 14:00..20:00. Day 0 keeps 07:00 new saves clear.
		P.Change1Min = 390 + (int32)(HashUnit(Seed, D, 0x21u) * 270.f / 5.f + 0.5f) * 5;
		P.Change2Min = 840 + (int32)(HashUnit(Seed, D, 0x22u) * 360.f / 5.f + 0.5f) * 5;
		if (D == 0) { P.Change1Min = FMath::Max(P.Change1Min, 9 * 60); }
		P.Change2Min = FMath::Max(P.Change2Min, P.Change1Min + 60);
		P.Changes = P.bHasSecond ? 2 : 1;
		return P;
	}

	EKind WeatherAt(int32 Seed, int64 GameMinutes)
	{
		const int64 M = FMath::Max<int64>(0, GameMinutes);
		const int32 D = (int32)(M / 1440);
		const int32 Min = (int32)(M % 1440);
		const FDayPlan P = BuildDayPlan(Seed, D);
		if (Min < P.Change1Min) { return P.Kind0; }
		if (!P.bHasSecond || Min < P.Change2Min) { return P.Kind1; }
		return P.Kind2;
	}

	EKind TargetKind(int32 Seed, int64 GameMinutes, int32 WeatherMode)
	{
		if (WeatherMode == 0 || WeatherMode == 1 || WeatherMode == 2) { return KindFromMode(WeatherMode); }
		return WeatherAt(Seed, GameMinutes);
	}

	FState ComputeState(int64 GameMinutes, int32 Seed, int32 WeatherMode, float RainBlend, float FogBlend)
	{
		FState S;
		S.GameMinutes = FMath::Max<int64>(0, GameMinutes);
		S.Time = ComputeTime(S.GameMinutes);
		S.Day = S.Time.Day;
		S.TargetKind = TargetKind(Seed, S.GameMinutes, WeatherMode);
		S.Kind = S.TargetKind;
		S.Rain = FMath::Clamp(RainBlend, 0.f, 1.f);
		S.Fog = FMath::Clamp(FogBlend, 0.f, 1.f);
		if (S.Rain + S.Fog > 1.f)
		{
			const float Sum = S.Rain + S.Fog;
			S.Rain /= Sum; S.Fog /= Sum;
		}
		S.Clear = FMath::Clamp(1.f - S.Rain - S.Fog, 0.f, 1.f);

		const float El = S.Time.SunElevation;
		const float Az = S.Time.SunAzimuth;
		const float Night = S.Time.Night;
		const float R = S.Rain, F = S.Fog;
		const float DayT = FMath::Clamp((El - 2.f) / 24.f, 0.f, 1.f); // 0 at horizon, 1 at >= 26 deg
		const float HorizonF = FMath::Exp(-FMath::Square(El / 7.f));   // warm low-sun factor
		S.SunElevation = El; S.SunAzimuth = Az; S.Night = Night;

		// ---- light direction: real sun by day, a stylised moon at night (smooth hand-over below the horizon) ----
		const float MoonEl = 26.f, MoonAz = 142.f;
		S.LightEl = FMath::Lerp(FMath::Max(El, 0.6f), MoonEl, Night);
		S.LightAz = FMath::Lerp(Az, MoonAz, Night);

		// ---- sun / moon colour + intensity ----
		const FLinearColor NoonCol(1.0f, 0.965f, 0.90f);
		const FLinearColor LowCol(1.0f, 0.56f, 0.30f);
		const FLinearColor MoonCol(0.62f, 0.72f, 1.0f);
		const FLinearColor SunDayCol = FMath::Lerp(NoonCol, LowCol, FMath::Pow(HorizonF, 0.8f));
		FLinearColor SunCol = FMath::Lerp(SunDayCol, MoonCol, Night);
		const float DayI = 11.f * FMath::Clamp((El + 4.f) / 12.f, 0.f, 1.f) + 1.8f * FMath::Clamp((El - 14.f) / 22.f, 0.f, 1.f);
		float SunI = FMath::Lerp(DayI, 2.6f, Night);
		const FLinearColor RainSunCol = FMath::Lerp(FLinearColor(0.74f, 0.80f, 0.90f), FLinearColor(0.55f, 0.64f, 0.86f), Night);
		const FLinearColor FogSunCol = FMath::Lerp(FLinearColor(0.82f, 0.85f, 0.88f), FLinearColor(0.52f, 0.60f, 0.78f), Night);
		SunCol = FMath::Lerp(FMath::Lerp(SunCol, RainSunCol, R), FogSunCol, F);
		SunI *= FMath::Lerp(FMath::Lerp(1.f, 0.16f, R), 0.38f, F);
		S.SunColor = SunCol;
		S.SunIntensity = SunI;

		// ---- sky light ----
		const FLinearColor SkyDayCol = FMath::Lerp(FLinearColor(1.0f, 0.96f, 0.90f), FLinearColor(1.0f, 0.82f, 0.64f), HorizonF * 0.85f);
		FLinearColor SkyCol = FMath::Lerp(SkyDayCol, FLinearColor(0.46f, 0.58f, 0.96f), Night);
		float SkyI = FMath::Lerp(FMath::Lerp(1.9f, 2.9f, DayT), 3.9f, Night);
		const FLinearColor RainSkyCol = FMath::Lerp(FLinearColor(0.64f, 0.72f, 0.84f), FLinearColor(0.40f, 0.48f, 0.68f), Night);
		const FLinearColor FogSkyCol = FMath::Lerp(FLinearColor(0.72f, 0.76f, 0.80f), FLinearColor(0.44f, 0.50f, 0.62f), Night);
		SkyCol = FMath::Lerp(FMath::Lerp(SkyCol, RainSkyCol, R), FogSkyCol, F);
		SkyI *= FMath::Lerp(FMath::Lerp(1.f, 0.92f, R), 1.02f, F);
		SkyI *= FMath::Lerp(1.f, 1.04f, Night * R); // overcast night keeps a touch more ambient so the cab / road stay readable
		S.SkyColor = SkyCol;
		S.SkyIntensity = SkyI;
		const FLinearColor LowerDay = FMath::Lerp(FLinearColor(0.24f, 0.19f, 0.14f), FLinearColor(0.22f, 0.24f, 0.22f), DayT);
		FLinearColor Lower = FMath::Lerp(LowerDay, FLinearColor(0.12f, 0.14f, 0.22f), Night);
		Lower = FMath::Lerp(Lower, FLinearColor(0.12f, 0.14f, 0.17f), R);
		S.SkyLower = Lower;

		// ---- height fog ----
		float FogDen = FMath::Lerp(FMath::Lerp(0.0036f, 0.0014f, DayT), 0.0042f, Night);
		float FogFall = FMath::Lerp(0.07f, 0.055f, DayT);
		float FogMax = FMath::Lerp(FMath::Lerp(0.72f, 0.46f, DayT), 0.62f, Night);
		float FogStart = FMath::Lerp(FMath::Lerp(1800.f, 3300.f, DayT), 1900.f, Night);
		FLinearColor FogCol = FMath::Lerp(FMath::Lerp(FLinearColor(0.80f, 0.52f, 0.34f), FLinearColor(0.62f, 0.74f, 0.86f), DayT), FLinearColor(0.075f, 0.105f, 0.19f), Night);
		FLinearColor FogDir = FMath::Lerp(FMath::Lerp(FLinearColor(1.0f, 0.58f, 0.28f), FLinearColor(1.0f, 0.92f, 0.78f), DayT), FLinearColor(0.26f, 0.34f, 0.58f), Night);
		float FogExp = FMath::Lerp(8.f, 11.f, DayT);
		float Mie = 0.006f, Aerial = 1.4f;

		// rain: overcast, dense cool mist, flat grey light
		const float RainFogDen = FMath::Lerp(0.018f, 0.014f, Night);
		const FLinearColor RainFogCol = FMath::Lerp(FLinearColor(0.40f, 0.46f, 0.54f), FLinearColor(0.055f, 0.07f, 0.10f), Night);
		const FLinearColor RainFogDir = FMath::Lerp(FLinearColor(0.46f, 0.52f, 0.60f), FLinearColor(0.10f, 0.13f, 0.20f), Night);
		FogDen = FMath::Lerp(FogDen, RainFogDen, R);
		FogFall = FMath::Lerp(FogFall, 0.040f, R);
		FogMax = FMath::Lerp(FogMax, 0.90f, R);
		FogStart = FMath::Lerp(FogStart, 650.f, R);
		FogCol = FMath::Lerp(FogCol, RainFogCol, R);
		FogDir = FMath::Lerp(FogDir, RainFogDir, R);
		FogExp = FMath::Lerp(FogExp, 6.f, R);
		Mie = FMath::Lerp(Mie, 0.028f, R);
		Aerial = FMath::Lerp(Aerial, 2.4f, R);

		// fog weather: thick pale mist, short visibility, soft flat light
		const float FogFogDen = FMath::Lerp(0.060f, 0.046f, Night);
		const FLinearColor FogFogCol = FMath::Lerp(FLinearColor(0.64f, 0.68f, 0.72f), FLinearColor(0.085f, 0.10f, 0.135f), Night);
		const FLinearColor FogFogDir = FMath::Lerp(FLinearColor(0.72f, 0.74f, 0.76f), FLinearColor(0.14f, 0.17f, 0.24f), Night);
		FogDen = FMath::Lerp(FogDen, FogFogDen, F);
		FogFall = FMath::Lerp(FogFall, 0.028f, F);
		FogMax = FMath::Lerp(FogMax, 0.975f, F);
		FogStart = FMath::Lerp(FogStart, 260.f, F);
		FogCol = FMath::Lerp(FogCol, FogFogCol, F);
		FogDir = FMath::Lerp(FogDir, FogFogDir, F);
		FogExp = FMath::Lerp(FogExp, 5.f, F);
		Mie = FMath::Lerp(Mie, 0.055f, F);
		Aerial = FMath::Lerp(Aerial, 3.2f, F);

		S.FogDensity = FogDen;
		S.FogHeightFalloff = FogFall;
		S.FogMaxOpacity = FogMax;
		S.FogStartDistance = FogStart;
		S.FogColor = FogCol;
		S.FogDirectional = FogDir;
		S.FogDirectionalExponent = FogExp;
		S.MieScale = Mie;
		S.AerialScale = Aerial;

		// ---- post process ----
		float Bias = FMath::Lerp(FMath::Lerp(0.95f, 0.20f, DayT), 1.18f, Night);
		float Bloom = FMath::Lerp(FMath::Lerp(0.62f, 0.28f, DayT), 0.86f, Night);
		float Vig = FMath::Lerp(FMath::Lerp(0.44f, 0.32f, DayT), 0.48f, Night);
		float Grain = FMath::Lerp(FMath::Lerp(0.11f, 0.06f, DayT), 0.15f, Night);
		float ExpMin = FMath::Lerp(FMath::Lerp(2.1f, 2.6f, DayT), 2.2f, Night);
		float ExpMax = FMath::Lerp(FMath::Lerp(7.2f, 8.0f, DayT), 7.0f, Night);
		Bias += 0.55f * R + 0.35f * F;
		Bloom += 0.08f * R + 0.02f * F;
		Vig += 0.12f * R + 0.08f * F;
		Grain += 0.12f * R + 0.05f * F;
		ExpMax -= 1.2f * R + 0.8f * F;
		const float Sat = FMath::Lerp(FMath::Lerp(1.f, 0.84f, R), 0.82f, F);
		const float Con = FMath::Lerp(FMath::Lerp(1.f, 0.96f, R), 0.94f, F);
		ExpMin = FMath::Min(ExpMin, ExpMax - 1.5f);
		S.ExposureBias = Bias;
		S.Bloom = Bloom;
		S.Vignette = Vig;
		S.Grain = Grain;
		S.ExposureMin = ExpMin;
		S.ExposureMax = ExpMax;
		S.Saturation = Sat;
		S.Contrast = Con;

		// ---- night street lights / window glow / rain / wetness ----
		const float NightLike = FMath::Max3(Night, R * 0.50f, F * 0.35f);
		const float LF = FMath::SmoothStep(0.18f, 0.72f, NightLike);
		S.LightFactor = LF;
		S.Glow = FMath::Lerp(0.45f, 1.25f, LF);
		S.RainOpacity = R * 0.95f;
		S.RainBrightness = FMath::Lerp(0.62f, 1.0f, Night);
		S.WindshieldOpacity = R * 2.0f;
		S.Wetness = FMath::Clamp(R * 1.1f, 0.f, 1.f);
		S.Label = FString::Printf(TEXT("%s · %s"), *S.Time.ClockText, KindName(S.Kind));
		return S;
	}

	bool RunSelfTest(TArray<FString>& OutLines, int32 Seed)
	{
		int32 Fails = 0;
		auto Check = [&OutLines, &Fails](bool bOk, const FString& What, const FString& Detail)
		{
			if (!bOk) { ++Fails; }
			OutLines.Add(FString::Printf(TEXT("[Weather][SelfTest] %s %s (%s)"), bOk ? TEXT("PASS") : TEXT("FAIL"), *What, *Detail));
		};

		// --- time model: new save 07:00 = dawn, noon high, 17:00 near sunset, 22:00 night ---
		{
			const FTimeOfDay T7 = ComputeTime(NewGameMinutes);
			Check(T7.ClockText == TEXT("07:00") && T7.PeriodName == TEXT("清晨"), TEXT("07:00 = 清晨"), FString::Printf(TEXT("clock=%s period=%s el=%.1f"), *T7.ClockText, *T7.PeriodName, T7.SunElevation));
			Check(T7.SunElevation > -4.f && T7.SunElevation < 8.f, TEXT("07:00 low sun"), FString::Printf(TEXT("el=%.1f"), T7.SunElevation));
			const FTimeOfDay T12 = ComputeTime(12 * 60);
			Check(T12.SunElevation > 30.f && T12.SunAzimuth > 150.f && T12.SunAzimuth < 210.f, TEXT("12:00 high south sun"), FString::Printf(TEXT("el=%.1f az=%.1f"), T12.SunElevation, T12.SunAzimuth));
			const FTimeOfDay T17 = ComputeTime(17 * 60);
			Check(T17.SunElevation > -6.f && T17.SunElevation < 5.f, TEXT("17:00 sun at horizon"), FString::Printf(TEXT("el=%.1f"), T17.SunElevation));
			const FTimeOfDay T22 = ComputeTime(22 * 60);
			Check(T22.Night > 0.99f && T22.PeriodName == TEXT("夜晚"), TEXT("22:00 night"), FString::Printf(TEXT("night=%.2f el=%.1f"), T22.Night, T22.SunElevation));
			const FTimeOfDay T8 = ComputeTime(8 * 60);
			Check(T8.SunElevation > T7.SunElevation, TEXT("sun rises 07:00->08:00"), FString::Printf(TEXT("%.1f -> %.1f"), T7.SunElevation, T8.SunElevation));
			const FTimeOfDay T6 = ComputeTime(6 * 60);
			Check(T6.SunElevation < T7.SunElevation, TEXT("sun lower before sunrise"), FString::Printf(TEXT("06:00=%.1f"), T6.SunElevation));
			const FTimeOfDay TDay200 = ComputeTime(200 * 1440 + 12 * 60);
			Check(TDay200.SunElevation > T12.SunElevation, TEXT("summer noon higher than winter"), FString::Printf(TEXT("summer=%.1f winter=%.1f"), TDay200.SunElevation, T12.SunElevation));
		}

		// --- deterministic daily schedule: 1-2 changes per day, same seed+date = same weather, different seed differs ---
		{
			bool bAllDaysOk = true, bDetOk = true, bDiffSeed = false;
			int32 MinChanges = 99, MaxChanges = 0;
			FString FirstBad;
			for (int32 D = 0; D < 60; ++D)
			{
				const FDayPlan P = BuildDayPlan(Seed, D);
				const FDayPlan P2 = BuildDayPlan(Seed, D);
				if (P.Change1Min != P2.Change1Min || P.Change2Min != P2.Change2Min || P.Kind1 != P2.Kind1 || P.Kind2 != P2.Kind2 || P.bHasSecond != P2.bHasSecond) { bDetOk = false; }
				MinChanges = FMath::Min(MinChanges, P.Changes);
				MaxChanges = FMath::Max(MaxChanges, P.Changes);
				if (P.Changes < 1 || P.Changes > 2) { bAllDaysOk = false; FirstBad = FString::Printf(TEXT("day %d changes=%d"), D, P.Changes); }
				if (P.Kind1 == P.Kind0 || (P.bHasSecond && P.Kind2 == P.Kind1)) { bAllDaysOk = false; FirstBad = FString::Printf(TEXT("day %d repeated kind"), D); }
				if (D > 0)
				{
					const FDayPlan Prev = BuildDayPlan(Seed, D - 1);
					const EKind PrevFinal = Prev.bHasSecond ? Prev.Kind2 : Prev.Kind1;
					if (P.Kind0 != PrevFinal) { bAllDaysOk = false; FirstBad = FString::Printf(TEXT("day %d midnight change"), D); }
				}
				// sampled weather must be constant between changes
				const EKind AtMidnight = WeatherAt(Seed, (int64)D * 1440);
				if (AtMidnight != P.Kind0) { bAllDaysOk = false; FirstBad = FString::Printf(TEXT("day %d 00:00 kind mismatch"), D); }
				if (WeatherAt(Seed, (int64)D * 1440 + P.Change1Min + 1) != P.Kind1) { bAllDaysOk = false; FirstBad = FString::Printf(TEXT("day %d change1 mismatch"), D); }
				if (P.bHasSecond && WeatherAt(Seed, (int64)D * 1440 + P.Change2Min + 1) != P.Kind2) { bAllDaysOk = false; FirstBad = FString::Printf(TEXT("day %d change2 mismatch"), D); }
				// day 0 new save at 07:00 must be clear
				if (D == 0 && WeatherAt(Seed, NewGameMinutes) != EKind::Clear) { bAllDaysOk = false; FirstBad = TEXT("day0 07:00 not clear"); }
			}
			Check(bAllDaysOk, TEXT("daily plan: 1-2 changes, no repeats, no midnight change"), FirstBad.IsEmpty() ? FString::Printf(TEXT("60 days ok, changes=%d..%d"), MinChanges, MaxChanges) : FirstBad);
			Check(bDetOk, TEXT("schedule deterministic (same seed+day)"), FString::Printf(TEXT("seed=%d"), Seed));
			for (int32 D = 0; D < 60; ++D)
			{
				const FDayPlan A = BuildDayPlan(Seed, D);
				const FDayPlan B = BuildDayPlan(Seed + 977, D);
				if (A.Kind1 != B.Kind1 || A.Change1Min != B.Change1Min || A.bHasSecond != B.bHasSecond) { bDiffSeed = true; break; }
			}
			Check(bDiffSeed, TEXT("different seed -> different schedule"), TEXT("seed+977"));
			// distribution over a year: clear majority, rain + fog present, no long same-kind runs
			int32 NClear = 0, NRain = 0, NFog = 0;
			for (int32 D = 0; D < 365; ++D)
			{
				const FDayPlan P = BuildDayPlan(Seed, D);
				for (int32 Seg = 0; Seg < (P.bHasSecond ? 3 : 2); ++Seg)
				{
					const EKind K = Seg == 0 ? P.Kind0 : (Seg == 1 ? P.Kind1 : P.Kind2);
					if (K == EKind::Clear) ++NClear; else if (K == EKind::Rain) ++NRain; else ++NFog;
				}
			}
			Check(NClear > NRain && NClear > NFog && NRain > 0 && NFog > 0, TEXT("weather mix over 365 days"), FString::Printf(TEXT("clear=%d rain=%d fog=%d"), NClear, NRain, NFog));
		}

		// --- weather mode lock ---
		{
			const int64 Noon = 12 * 60;
			Check(TargetKind(Seed, Noon, 0) == EKind::Clear && TargetKind(Seed, Noon, 1) == EKind::Rain && TargetKind(Seed, Noon, 2) == EKind::Fog, TEXT("WeatherMode locks 0/1/2"), TEXT("clear/rain/fog"));
			Check(TargetKind(Seed, Noon, -1) == WeatherAt(Seed, Noon), TEXT("WeatherMode -1 = auto schedule"), TEXT("ok"));
		}

		// --- environment curves: rain/fog darken sun, thicken fog, light the night lamps; night is dark ---
		{
			const int64 Noon = 12 * 60;
			const FState Clear = ComputeState(Noon, Seed, 0, 0.f, 0.f);
			const FState Rain = ComputeState(Noon, Seed, 1, 1.f, 0.f);
			const FState Fog = ComputeState(Noon, Seed, 2, 0.f, 1.f);
			Check(Rain.SunIntensity < Clear.SunIntensity * 0.3f, TEXT("rain cuts direct sun"), FString::Printf(TEXT("clear=%.1f rain=%.1f"), Clear.SunIntensity, Rain.SunIntensity));
			Check(Rain.FogDensity > Clear.FogDensity * 5.f, TEXT("rain thickens fog"), FString::Printf(TEXT("clear=%.4f rain=%.4f"), Clear.FogDensity, Rain.FogDensity));
			Check(Fog.FogDensity > Rain.FogDensity && Fog.FogMaxOpacity > 0.95f, TEXT("fog weather is the thickest"), FString::Printf(TEXT("fog=%.4f/%.2f"), Fog.FogDensity, Fog.FogMaxOpacity));
			Check(Rain.Wetness > 0.9f && Clear.Wetness < 0.01f && Fog.Wetness < 0.01f, TEXT("only rain wets the road"), FString::Printf(TEXT("rain=%.2f clear=%.2f fog=%.2f"), Rain.Wetness, Clear.Wetness, Fog.Wetness));
			Check(Rain.LightFactor > 0.3f && Clear.LightFactor < 0.05f, TEXT("rain turns street lights on, noon clear off"), FString::Printf(TEXT("rain=%.2f clear=%.2f"), Rain.LightFactor, Clear.LightFactor));
			const FState Night = ComputeState(22 * 60, Seed, 0, 0.f, 0.f);
			Check(Night.LightFactor > 0.95f && Night.Glow > 1.2f, TEXT("night street lights + glow full on"), FString::Printf(TEXT("lf=%.2f glow=%.2f"), Night.LightFactor, Night.Glow));
			Check(Night.SunIntensity < Clear.SunIntensity * 0.3f, TEXT("night moon light dimmer than noon"), FString::Printf(TEXT("night=%.1f noon=%.1f"), Night.SunIntensity, Clear.SunIntensity));
			const FState NightRain = ComputeState(22 * 60, Seed, 1, 1.f, 0.f);
			Check(NightRain.Wetness > 0.9f && NightRain.SunIntensity < Night.SunIntensity, TEXT("night rain: wet road, dimmer light"), FString::Printf(TEXT("sun=%.2f wet=%.2f"), NightRain.SunIntensity, NightRain.Wetness));
			Check(Clear.Label == TEXT("12:00 · 晴") && Rain.Label == TEXT("12:00 · 雨") && Fog.Label == TEXT("12:00 · 雾"), TEXT("HUD labels"), Clear.Label + TEXT(" / ") + Rain.Label + TEXT(" / ") + Fog.Label);
			// day/night colour: noon sun near-white, sunset orange, night moon blue
			Check(Clear.SunColor.B > 0.8f && Clear.SunColor.R > 0.95f, TEXT("noon sun near white"), FString::Printf(TEXT("%.2f %.2f %.2f"), Clear.SunColor.R, Clear.SunColor.G, Clear.SunColor.B));
			const FState Dusk = ComputeState(17 * 60, Seed, 0, 0.f, 0.f);
			Check(Dusk.SunColor.R > Dusk.SunColor.B + 0.25f, TEXT("dusk sun warm/orange"), FString::Printf(TEXT("%.2f %.2f %.2f"), Dusk.SunColor.R, Dusk.SunColor.G, Dusk.SunColor.B));
			Check(Night.SunColor.B > Night.SunColor.R, TEXT("night moon light blue"), FString::Printf(TEXT("%.2f %.2f %.2f"), Night.SunColor.R, Night.SunColor.G, Night.SunColor.B));
			// midnight -> morning transition should be smooth (no jump larger than the 1-minute step allows)
			bool bSmooth = true;
			float MaxJump = 0.f;
			for (int32 M = 5 * 60; M < 20 * 60; M += 5)
			{
				const FState A = ComputeState(M, Seed, 0, 0.f, 0.f);
				const FState B = ComputeState(M + 5, Seed, 0, 0.f, 0.f);
				const float Jump = FMath::Abs(B.SunElevation - A.SunElevation) + FMath::Abs(B.SunIntensity - A.SunIntensity) * 2.f;
				MaxJump = FMath::Max(MaxJump, Jump);
				if (Jump > 6.f) { bSmooth = false; }
			}
			Check(bSmooth, TEXT("5-minute sun curve smooth (no jumps)"), FString::Printf(TEXT("maxStep=%.2f"), MaxJump));
		}
		return Fails == 0;
	}
}

// =====================================================================================================================
//  RUNTIME
// =====================================================================================================================
namespace
{
	// First-person cab-space constants (truck local cm; +X left, +Y forward, +Z up; eye ~ (40,150,290)).
	constexpr float GlassY = 302.f;
	constexpr float GlassTopZ = 316.f;
	constexpr float GlassBotZ = 252.f;
	constexpr float GlassTopHalfX = 88.f;
	constexpr float GlassBotHalfX = 100.f;
	constexpr float WiperPivotX = -12.f;
	constexpr float WiperPivotY = 299.5f;
	constexpr float WiperPivotZ = 252.f;
	constexpr float WiperRestAngle = -0.52f;
	constexpr float WiperTopAngle = 1.02f;
	constexpr float WiperCycle = 2.1f;

	AShanhaiGameMode* WeatherGM(UWorld* World)
	{
		return World ? Cast<AShanhaiGameMode>(World->GetAuthGameMode()) : nullptr;
	}

	FAutoConsoleCommandWithWorldAndArgs GWeatherSetTimeCmd(
		TEXT("ShanhaiWeather.SetTime"),
		TEXT("M5 weather debug: freeze the visual clock at HH:MM (e.g. ShanhaiWeather.SetTime 18:30). ShanhaiWeather.Clear restores the career clock."),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			AShanhaiGameMode* G = WeatherGM(World);
			if (!G || Args.Num() < 1) { return; }
			FString S = Args[0];
			int32 HH = 12, MM = 0;
			FString A, B;
			if (S.Split(TEXT(":"), &A, &B)) { HH = FCString::Atoi(*A); MM = FCString::Atoi(*B); }
			else { HH = FCString::Atoi(*S); }
			const int64 Min = (int64)FMath::Clamp(HH, 0, 23) * 60 + FMath::Clamp(MM, 0, 59);
			G->SetWeatherDebugClock(Min, G->GetWeatherDebugMode());
			UE_LOG(LogTemp, Display, TEXT("[Weather] debug clock -> %s (mode=%d)"), *ShanhaiWeather::FormatClock(Min), G->GetWeatherDebugMode());
		}));
	FAutoConsoleCommandWithWorldAndArgs GWeatherSetModeCmd(
		TEXT("ShanhaiWeather.SetMode"),
		TEXT("M5 weather debug: lock weather to auto | clear | rain | fog (freezes the clock at its current time)."),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			AShanhaiGameMode* G = WeatherGM(World);
			if (!G || Args.Num() < 1) { return; }
			const FString M = Args[0].ToLower();
			int32 Mode = -1;
			if (M == TEXT("clear") || M == TEXT("sunny") || M == TEXT("0")) { Mode = 0; }
			else if (M == TEXT("rain") || M == TEXT("1")) { Mode = 1; }
			else if (M == TEXT("fog") || M == TEXT("2")) { Mode = 2; }
			const int64 Cur = G->GetWeatherDebugMinutes() >= 0 ? G->GetWeatherDebugMinutes() : G->GetCareer().GameMinutes;
			G->SetWeatherDebugClock(Cur, Mode);
			UE_LOG(LogTemp, Display, TEXT("[Weather] debug mode -> %d (clock %s)"), Mode, *ShanhaiWeather::FormatClock(Cur));
		}));
	FAutoConsoleCommandWithWorldAndArgs GWeatherClearCmd(
		TEXT("ShanhaiWeather.Clear"),
		TEXT("M5 weather debug: clear the debug time/weather overrides and follow Career.GameMinutes / Career.WeatherMode."),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			if (AShanhaiGameMode* G = WeatherGM(World)) { G->ClearWeatherDebugClock(); UE_LOG(LogTemp, Display, TEXT("[Weather] debug overrides cleared")); }
		}));
	FAutoConsoleCommandWithWorldAndArgs GWeatherInfoCmd(
		TEXT("ShanhaiWeather.Info"),
		TEXT("M5 weather debug: print the current weather/time state."),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			if (AShanhaiGameMode* G = WeatherGM(World)) { UE_LOG(LogTemp, Display, TEXT("[Weather] %s"), *G->GetWeather().DebugSummary()); }
		}));
}

FShanhaiWeatherRuntime::FShanhaiWeatherRuntime()
{
	RainRng.Initialize(0x5A17u);
}

FShanhaiWeatherRuntime::~FShanhaiWeatherRuntime()
{
	// Shutdown() is called from AShanhaiGameMode::EndPlay; components are owned by the Stage actor and are torn
	// down with the world, so nothing else to release here.
}

void FShanhaiWeatherRuntime::Init(AShanhaiGameMode* InGM)
{
	GM = InGM;
	// NOTE: do NOT set bInit here. EnsureInit() (first Update) creates the rain / windscreen / wiper components and
	// only then flips bInit; setting it early would make the whole component set silently disappear.
}

void FShanhaiWeatherRuntime::Shutdown()
{
	auto Kill = [](UObject* Obj)
	{
		if (UActorComponent* C = Cast<UActorComponent>(Obj)) { if (IsValid(C)) { C->DestroyComponent(); } }
	};
	if (RainMesh) { Kill(RainMesh); RainMesh = nullptr; }
	if (GlassMesh) { Kill(GlassMesh); GlassMesh = nullptr; }
	if (WiperMesh) { Kill(WiperMesh); WiperMesh = nullptr; }
	if (WiperPivot) { Kill(WiperPivot); WiperPivot = nullptr; }
	RainMID = nullptr; GlassMID = nullptr;
	RoadMIDs.Reset(); GlowMIDs.Reset(); LightBase.Reset();
	RainDrops.Reset();
	HiddenStaticWiper = nullptr; CockpitParent = nullptr;
	bInit = false;
	bHavePrevCam = false;
	if (bSSROn && GM && GM->GetWorld() && GEngine) { GEngine->Exec(GM->GetWorld(), TEXT("r.ReflectionMethod 0")); }
	bSSROn = false;
	GM = nullptr;
}

void FShanhaiWeatherRuntime::EnsureInit()
{
	if (bInit || !GM || !GM->Stage) { return; }
	bInit = true;

	UMaterialInterface* MatRain = ShanhaiAssets::LoadMaterial(TEXT("M_RainStreak"));
	UMaterialInterface* MatGlass = ShanhaiAssets::LoadMaterial(TEXT("M_WindshieldRain"));
	if (!MatRain || !MatGlass)
	{
		UE_LOG(LogTemp, Warning, TEXT("[Weather] rain materials missing (M_RainStreak=%d M_WindshieldRain=%d) - rain particles / windscreen layer disabled; wet road + lighting still active"), MatRain ? 1 : 0, MatGlass ? 1 : 0);
	}

	// ---------------- camera-space rain streaks ----------------
	{
		const int32 Count = GM->QualityPreset == 0 ? 1400 : (GM->QualityPreset == 1 ? 900 : 600);
		RainDrops.SetNum(Count);
		for (int32 i = 0; i < Count; ++i)
		{
			FRainDrop& D = RainDrops[i];
			D.Pos = FVector(RainRng.FRandRange(-13.f, 13.f), RainRng.FRandRange(1.5f, 24.f), RainRng.FRandRange(-4.f, 13.f));
			D.Speed = RainRng.FRandRange(17.f, 25.f);
			D.Len = RainRng.FRandRange(0.45f, 1.05f);
			D.Width = RainRng.FRandRange(0.011f, 0.022f);
			D.Drift = RainRng.FRandRange(-0.6f, 0.6f);
		}
		RainVerts.SetNumZeroed(Count * 4);
		RainNorms.SetNumZeroed(Count * 4);
		RainUVs.SetNumZeroed(Count * 4);
		RainCols.Init(FLinearColor::White, Count * 4);
		RainTans.SetNumZeroed(Count * 4);
		TArray<int32> Tris;
		Tris.Reserve(Count * 6);
		for (int32 i = 0; i < Count; ++i)
		{
			const int32 B = i * 4;
			Tris.Add(B + 0); Tris.Add(B + 1); Tris.Add(B + 2);
			Tris.Add(B + 0); Tris.Add(B + 2); Tris.Add(B + 3);
			RainUVs[B + 0] = FVector2D(0.f, 0.f);
			RainUVs[B + 1] = FVector2D(1.f, 0.f);
			RainUVs[B + 2] = FVector2D(1.f, 1.f);
			RainUVs[B + 3] = FVector2D(0.f, 1.f);
		}
		// Seed the section vertices around the current camera so the procedural mesh starts with a valid (large) bounding
		// box: UpdateMeshSection never recomputes bounds and SetBoundsScale multiplies the bounds captured at creation.
		{
			const FVector SeedCam = GM->CameraActor ? GM->CameraActor->GetActorLocation() : FVector::ZeroVector;
			for (int32 i = 0; i < Count; ++i)
			{
				const FVector C = SeedCam + FVector(RainDrops[i].Pos.X, RainDrops[i].Pos.Y, RainDrops[i].Pos.Z) * 100.f;
				const int32 B = i * 4;
				RainVerts[B + 0] = C + FVector(-50.f, 0.f, 50.f);
				RainVerts[B + 1] = C + FVector(50.f, 0.f, 50.f);
				RainVerts[B + 2] = C + FVector(50.f, 0.f, -50.f);
				RainVerts[B + 3] = C + FVector(-50.f, 0.f, -50.f);
			}
		}
		RainMesh = NewObject<UProceduralMeshComponent>(GM->Stage, TEXT("WeatherRainMesh"));
		RainMesh->SetMobility(EComponentMobility::Movable);
		RainMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		RainMesh->SetGenerateOverlapEvents(false);
		RainMesh->bUseComplexAsSimpleCollision = false;
		RainMesh->SetCastShadow(false);
		RainMesh->bReceivesDecals = false;
		RainMesh->SetBoundsScale(50.f);
		RainMesh->RegisterComponent();
		RainMesh->CreateMeshSection_LinearColor(0, RainVerts, Tris, RainNorms, RainUVs, RainCols, RainTans, false);
		if (MatRain)
		{
			RainMID = UMaterialInstanceDynamic::Create(MatRain, GM);
			if (RainMID)
			{
				RainMID->SetScalarParameterValue(TEXT("Opacity"), 0.f);
				RainMID->SetScalarParameterValue(TEXT("Brightness"), 0.62f);
				RainMesh->SetMaterial(0, RainMID);
			}
		}
		RainMesh->SetVisibility(false);
		RainMesh->SetTranslucentSortPriority(50);
	}

	// ---------------- first-person windscreen rain + wipers ----------------
	{
		GlassMesh = NewObject<UProceduralMeshComponent>(GM->Stage, TEXT("WeatherWindshieldRain"));
		GlassMesh->SetMobility(EComponentMobility::Movable);
		GlassMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		GlassMesh->SetGenerateOverlapEvents(false);
		GlassMesh->bUseComplexAsSimpleCollision = false;
		GlassMesh->SetCastShadow(false);
		GlassMesh->RegisterComponent();
		FShanhaiMeshBuf Buf;
		const FVector TL(-GlassTopHalfX, GlassY, GlassTopZ);
		const FVector TR(GlassTopHalfX, GlassY, GlassTopZ);
		const FVector BR(GlassBotHalfX, GlassY, GlassBotZ);
		const FVector BL(-GlassBotHalfX, GlassY, GlassBotZ);
		Buf.AddQuad(TL, BL, BR, TR, FVector2D(0.f, 0.f), FVector2D(0.f, 1.f), FVector2D(1.f, 1.f), FVector2D(1.f, 0.f), FLinearColor::White);
		if (MatGlass)
		{
			GlassMID = UMaterialInstanceDynamic::Create(MatGlass, GM);
			if (GlassMID)
			{
				GlassMID->SetScalarParameterValue(TEXT("Opacity"), 0.f);
				GlassMID->SetScalarParameterValue(TEXT("WiperCleared"), 0.f);
				GlassMID->SetScalarParameterValue(TEXT("WiperDirX"), 0.f);
				GlassMID->SetScalarParameterValue(TEXT("WiperDirY"), 1.f);
				Buf.Build(GlassMesh, 0, GlassMID, false);
			}
		}
		if (Buf.NumVerts() && !GlassMID) { Buf.Build(GlassMesh, 0, nullptr, false); }
		GlassMesh->SetTranslucentSortPriority(40);
		GlassMesh->SetVisibility(false);

		// Wiper: a pivot at the lower windscreen edge + an arm/blade built in pivot space (pivot-relative cm).
		WiperPivot = NewObject<USceneComponent>(GM->Stage, TEXT("WeatherWiperPivot"));
		WiperPivot->SetMobility(EComponentMobility::Movable);
		WiperPivot->RegisterComponent();
		WiperMesh = NewObject<UProceduralMeshComponent>(GM->Stage, TEXT("WeatherWiperMesh"));
		WiperMesh->SetMobility(EComponentMobility::Movable);
		WiperMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		WiperMesh->SetGenerateOverlapEvents(false);
		WiperMesh->bUseComplexAsSimpleCollision = false;
		WiperMesh->SetCastShadow(false);
		WiperMesh->SetupAttachment(WiperPivot);
		WiperMesh->RegisterComponent();
		FShanhaiMeshBuf WB;
		WB.AddBox(FTransform(FRotator::ZeroRotator, FVector(0.f, 0.f, 23.f)), FVector(1.0f, 0.9f, 23.f), FLinearColor::White, 1.f);      // arm
		WB.AddBox(FTransform(FRotator::ZeroRotator, FVector(1.2f, -0.7f, 55.f)), FVector(1.5f, 0.55f, 17.f), FLinearColor::White, 1.f);  // rubber blade
		WB.AddBox(FTransform(FRotator::ZeroRotator, FVector(0.f, 0.f, 1.6f)), FVector(2.3f, 1.9f, 2.0f), FLinearColor::White, 1.f);     // pivot cap
		WB.AddBox(FTransform(FRotator::ZeroRotator, FVector(1.2f, -0.7f, 71.f)), FVector(1.1f, 0.6f, 1.6f), FLinearColor::White, 1.f);   // tip
		UMaterialInterface* MatWiper = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Shanhai/truck/tractor/tractor/Materials/M_DarkPlastic.M_DarkPlastic"));
		if (!MatWiper) { MatWiper = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Shanhai/truck/tractor/tractor/Materials/M_BlackPlastic.M_BlackPlastic")); }
		if (!MatWiper) { MatWiper = ShanhaiAssets::LoadMaterial(TEXT("M_RoofDark")); }
		if (MatWiper) { WB.Build(WiperMesh, 0, MatWiper, false); }
		WiperPivot->SetRelativeLocationAndRotation(FVector(WiperPivotX, WiperPivotY, WiperPivotZ), FQuat::Identity);
		WiperPivot->SetVisibility(false, true);
	}

	ScanClock = 1.f; // force a scan on the first update
	LastWet = -1.f; LastGlow = -1.f; LastLightFactor = -1.f;
	UE_LOG(LogTemp, Display, TEXT("[Weather] runtime init: rainDrops=%d quality=%d materials(rain=%d glass=%d)"), RainDrops.Num(), GM->QualityPreset, MatRain ? 1 : 0, MatGlass ? 1 : 0);
}

// ---------------------------------------------------------------------------------------------------------------------
void FShanhaiWeatherRuntime::Update(float Dt, int64 GameMinutes, int32 Seed, int32 WeatherMode, bool bMenuBackdrop, bool bFirstPerson, bool bSnap)
{
	if (!GM) { return; }
	EnsureInit();
	if (!bInit || !GM->SunActor || !GM->FogActor || !GM->PostActor || !GM->SkyActor) { return; }

	int64 EffMinutes = GameMinutes;
	int32 EffMode = WeatherMode;
	bool bSnapNow = bSnap;
	if (bMenuBackdrop)
	{
		// City-select main menu: keep the shipped night-city hero backdrop (the career clock only drives gameplay).
		EffMinutes = 21 * 60 + 30;
		EffMode = 0;
		bSnapNow = true;
	}

	const ShanhaiWeather::EKind Target = ShanhaiWeather::TargetKind(Seed, EffMinutes, EffMode);
	const float TRain = Target == ShanhaiWeather::EKind::Rain ? 1.f : 0.f;
	const float TFog = Target == ShanhaiWeather::EKind::Fog ? 1.f : 0.f;
	if (bSnapNow)
	{
		CurRain = TRain;
		CurFog = TFog;
	}
	else
	{
		// Weather fronts roll in over a few seconds (1 real second = 12 game minutes).
		CurRain = FMath::FInterpTo(CurRain, TRain, Dt, 0.8f);
		CurFog = FMath::FInterpTo(CurFog, TFog, Dt, 0.8f);
		if (FMath::Abs(CurRain - TRain) < 0.003f) { CurRain = TRain; }
		if (FMath::Abs(CurFog - TFog) < 0.003f) { CurFog = TFog; }
	}
	State = ShanhaiWeather::ComputeState(EffMinutes, Seed, EffMode, CurRain, CurFog);

	ApplyEnvironment();

	ScanClock += Dt;
	if (ScanClock >= 0.5f) { ScanClock = 0.f; ScanWorld(); }
	UpdateWorldMaterials();
	UpdateRain(Dt);
	UpdateCockpit(Dt, bFirstPerson);
}

void FShanhaiWeatherRuntime::ApplyEnvironment()
{
	UDirectionalLightComponent* D = Cast<UDirectionalLightComponent>(GM->SunActor->GetLightComponent());
	USkyLightComponent* SL = GM->SkyActor->GetLightComponent();
	UExponentialHeightFogComponent* F = GM->FogActor->GetComponent();
	USkyAtmosphereComponent* A = GM->AtmoActor ? GM->AtmoActor->GetComponent() : nullptr;
	FPostProcessSettings& S = GM->PostActor->Settings;

	// ---- sun / moon direction ----
	{
		const float AzRad = FMath::DegreesToRadians(State.LightAz);
		const float ElRad = FMath::DegreesToRadians(State.LightEl);
		const FVector Fwd(-FMath::Cos(ElRad) * FMath::Sin(AzRad), -FMath::Cos(ElRad) * FMath::Cos(AzRad), -FMath::Sin(ElRad));
		GM->SunActor->SetActorRotation(Fwd.Rotation());
	}
	if (D)
	{
		D->SetIntensity(State.SunIntensity);
		D->SetLightColor(State.SunColor);
	}
	if (SL)
	{
		SL->SetIntensity(State.SkyIntensity);
		SL->SetLightColor(State.SkyColor);
		SL->SetLowerHemisphereColor(State.SkyLower);
	}
	if (F)
	{
		F->SetFogDensity(State.FogDensity);
		F->SetFogHeightFalloff(State.FogHeightFalloff);
		F->SetFogMaxOpacity(State.FogMaxOpacity);
		F->SetStartDistance(State.FogStartDistance);
		F->SetFogInscatteringColor(State.FogColor);
		F->SetDirectionalInscatteringColor(State.FogDirectional);
		F->SetDirectionalInscatteringExponent(State.FogDirectionalExponent);
		F->SetDirectionalInscatteringStartDistance(3000.f);
	}
	if (A)
	{
		A->SetMieScatteringScale(State.MieScale);
		A->SetAerialPespectiveViewDistanceScale(State.AerialScale);
	}

	// ---- post process ----
	S.bOverride_AutoExposureBias = true; S.AutoExposureBias = State.ExposureBias;
	S.bOverride_AutoExposureMinBrightness = true; S.AutoExposureMinBrightness = State.ExposureMin;
	S.bOverride_AutoExposureMaxBrightness = true; S.AutoExposureMaxBrightness = State.ExposureMax;
	S.bOverride_BloomIntensity = true; S.BloomIntensity = State.Bloom;
	S.bOverride_VignetteIntensity = true; S.VignetteIntensity = State.Vignette;
	S.bOverride_FilmGrainIntensity = true; S.FilmGrainIntensity = State.Grain;
	S.bOverride_SceneFringeIntensity = true; S.SceneFringeIntensity = 0.15f;
	S.bOverride_MotionBlurAmount = true; S.MotionBlurAmount = 0.f;
	S.bOverride_ColorSaturation = true; S.ColorSaturation = FVector4(State.Saturation, State.Saturation, State.Saturation, 1.0);
	S.bOverride_ColorContrast = true; S.ColorContrast = FVector4(State.Contrast, State.Contrast, State.Contrast, 1.0);
	S.bOverride_ScreenSpaceReflectionIntensity = true; S.ScreenSpaceReflectionIntensity = State.Rain > 0.04f ? 80.f : 0.f;
	S.bOverride_ScreenSpaceReflectionQuality = true; S.ScreenSpaceReflectionQuality = 70.f;
}

void FShanhaiWeatherRuntime::SetSSR(bool bOn)
{
	if (bSSROn == bOn || !GM || !GM->GetWorld() || !GEngine) { return; }
	GEngine->Exec(GM->GetWorld(), bOn ? TEXT("r.ReflectionMethod 2") : TEXT("r.ReflectionMethod 0"));
	if (bOn)
	{
		// SSR cost control: High = quality 3, Medium = 2, Low = 1 (Low only runs SSR when forced by a debug lock).
		GEngine->Exec(GM->GetWorld(), GM->QualityPreset == 0 ? TEXT("r.SSR.Quality 3") : (GM->QualityPreset == 1 ? TEXT("r.SSR.Quality 2") : TEXT("r.SSR.Quality 1")));
		GEngine->Exec(GM->GetWorld(), TEXT("r.SSR.HalfResSceneColor 1"));
	}
	bSSROn = bOn;
	UE_LOG(LogTemp, Display, TEXT("[Weather] SSR %s (r.ReflectionMethod=%d)"), bOn ? TEXT("ON") : TEXT("OFF"), bOn ? 2 : 0);
}

void FShanhaiWeatherRuntime::ScanWorld()
{
	if (!GM || !GM->bWorldMode) { return; }
	for (FShanhaiActiveZone& Z : GM->WorldRt.Zones)
	{
		if (!Z.bBuilt) { continue; }
		for (UActorComponent* C : Z.Comps)
		{
			if (!C) { continue; }
			const FString Name = C->GetName();
			if (Name.StartsWith(TEXT("WRoad_")))
			{
				UProceduralMeshComponent* P = Cast<UProceduralMeshComponent>(C);
				if (P && !RoadMIDs.Contains(TWeakObjectPtr<UProceduralMeshComponent>(P)))
				{
					if (UMaterialInterface* Base = ShanhaiAssets::LoadMaterial(TEXT("M_RoadWeather")))
					{
						if (UMaterialInstanceDynamic* MID = UMaterialInstanceDynamic::Create(Base, GM))
						{
							MID->SetScalarParameterValue(TEXT("Wet"), State.Wetness);
							P->SetMaterial(0, MID);
							RoadMIDs.Add(P, TStrongObjectPtr<UMaterialInstanceDynamic>(MID));
						}
					}
				}
			}
			else if (Name.StartsWith(TEXT("WGlow_")))
			{
				UProceduralMeshComponent* P = Cast<UProceduralMeshComponent>(C);
				if (P && !GlowMIDs.Contains(TWeakObjectPtr<UProceduralMeshComponent>(P)))
				{
					if (UMaterialInterface* Base = ShanhaiAssets::LoadMaterial(TEXT("M_CityGlowWeather")))
					{
						if (UMaterialInstanceDynamic* MID = UMaterialInstanceDynamic::Create(Base, GM))
						{
							MID->SetScalarParameterValue(TEXT("Glow"), State.Glow);
							P->SetMaterial(0, MID);
							GlowMIDs.Add(P, TStrongObjectPtr<UMaterialInstanceDynamic>(MID));
						}
					}
				}
			}
			else if (Name.StartsWith(TEXT("WLight_")))
			{
				if (UPointLightComponent* L = Cast<UPointLightComponent>(C))
				{
					if (!LightBase.Contains(TWeakObjectPtr<UPointLightComponent>(L))) { LightBase.Add(L, L->Intensity); }
				}
			}
		}
	}
	// prune unloaded zones
	for (auto It = RoadMIDs.CreateIterator(); It; ++It) { if (!It.Key().IsValid()) { It.RemoveCurrent(); } }
	for (auto It = GlowMIDs.CreateIterator(); It; ++It) { if (!It.Key().IsValid()) { It.RemoveCurrent(); } }
	for (auto It = LightBase.CreateIterator(); It; ++It) { if (!It.Key().IsValid()) { It.RemoveCurrent(); } }
}

void FShanhaiWeatherRuntime::UpdateWorldMaterials()
{
	// wet road
	if (FMath::Abs(State.Wetness - LastWet) > 0.004f || LastWet < 0.f)
	{
		LastWet = State.Wetness;
		for (auto& Kv : RoadMIDs) { if (Kv.Key.IsValid() && Kv.Value.IsValid()) { Kv.Value->SetScalarParameterValue(TEXT("Wet"), LastWet); } }
	}
	// night window / neon / lamp glow
	if (FMath::Abs(State.Glow - LastGlow) > 0.004f || LastGlow < 0.f)
	{
		LastGlow = State.Glow;
		for (auto& Kv : GlowMIDs) { if (Kv.Key.IsValid() && Kv.Value.IsValid()) { Kv.Value->SetScalarParameterValue(TEXT("Glow"), LastGlow); } }
	}
	// world point lights: full at night / bad weather, nearly off at noon
	const float LF = 0.05f + 0.95f * State.LightFactor;
	if (FMath::Abs(LF - LastLightFactor) > 0.004f || LastLightFactor < 0.f)
	{
		LastLightFactor = LF;
		for (auto& Kv : LightBase) { if (Kv.Key.IsValid()) { Kv.Key->SetIntensity(Kv.Value * LF); } }
	}
	// SSR: switching r.ReflectionMethod triggers a shader recompile in the editor, and repeated dry<->rain toggles made
	// auto scripts stall (UpdateAuto pauses while shaders compile). Policy:
	//   * only High/Medium, only manual play or the dedicated `weather` script (bench and the other tours never touch it);
	//   * switch ON once when rain starts and keep it ON for the rest of the gameplay session (no dry->off toggle);
	//   * switch OFF when returning to the main menu / at shutdown.
	// So at most one ON and one OFF per session, and a dry session never changes the reflection method at all.
	const bool bMenu = (GM->State == EShanhaiState::Menu);
	const bool bAllowSSR = (GM->AutoScript == EAutoScript::None || GM->AutoName == TEXT("weather"));
	bool bWantSSR = bSSROn;
	if (bMenu || !bAllowSSR) { bWantSSR = false; }
	else if (!bSSROn) { bWantSSR = (State.Rain > 0.04f && GM->QualityPreset <= 1); }
	if (bWantSSR != bSSROn)
	{
		bSSRWanted = bWantSSR;
		SetSSR(bSSRWanted);
	}
}

void FShanhaiWeatherRuntime::UpdateRain(float Dt)
{
	if (!RainMesh || !RainMID) { return; }
	RainFade = FMath::FInterpTo(RainFade, State.Rain, Dt, 3.f);
	if (RainFade < 0.01f)
	{
		if (RainMesh->IsVisible()) { RainMesh->SetVisibility(false); }
		bHavePrevCam = false;
		return;
	}
	if (!RainMesh->IsVisible()) { RainMesh->SetVisibility(true); }
	RainMID->SetScalarParameterValue(TEXT("Opacity"), FMath::Clamp(State.RainOpacity, 0.f, 1.f));
	RainMID->SetScalarParameterValue(TEXT("Brightness"), State.RainBrightness);

	FVector CamPos = FVector::ZeroVector;
	FRotator CamRot = FRotator::ZeroRotator;
	if (GM->CameraActor)
	{
		CamPos = GM->CameraActor->GetActorLocation();
		CamRot = GM->CameraActor->GetActorRotation();
	}
	else if (GM->PC)
	{
		GM->PC->GetPlayerViewPoint(CamPos, CamRot);
	}
	else { return; }

	const FVector CamFwd = CamRot.Vector();
	const FRotationMatrix RM(CamRot);
	const FVector CamRight = RM.GetScaledAxis(EAxis::Y);
	const FVector CamUp = RM.GetScaledAxis(EAxis::Z);
	FVector Vel = FVector::ZeroVector;
	if (bHavePrevCam && Dt > 0.0001f) { Vel = (CamPos - PrevCamPos) / Dt; }
	PrevCamPos = CamPos;
	bHavePrevCam = true;
	const float DriftX = -FVector::DotProduct(Vel, CamRight);
	const float DriftY = -FVector::DotProduct(Vel, CamFwd);
	const float DriftZ = -FVector::DotProduct(Vel, CamUp);
	const float Wind = 1.7f; // m/s sideways

	const int32 N = RainDrops.Num();
	for (int32 i = 0; i < N; ++i)
	{
		FRainDrop& Dr = RainDrops[i];
		Dr.Pos.Z -= Dr.Speed * Dt;
		Dr.Pos.X += (Wind * Dr.Drift + DriftX) * Dt;
		Dr.Pos.Y += DriftY * Dt;
		Dr.Pos.Z += DriftZ * Dt;
		if (Dr.Pos.Z < -4.5f || Dr.Pos.Y > 30.f || Dr.Pos.Y < -3.f || FMath::Abs(Dr.Pos.X) > 20.f)
		{
			Dr.Pos.X = RainRng.FRandRange(-13.f, 13.f);
			Dr.Pos.Y = RainRng.FRandRange(1.5f, 24.f);
			Dr.Pos.Z = RainRng.FRandRange(6.f, 13.f);
			Dr.Speed = RainRng.FRandRange(17.f, 25.f);
			Dr.Len = RainRng.FRandRange(0.45f, 1.05f);
			Dr.Width = RainRng.FRandRange(0.011f, 0.022f);
			Dr.Drift = RainRng.FRandRange(-0.6f, 0.6f);
		}
		const FVector Center = CamPos + CamRight * (Dr.Pos.X * 100.f) + CamFwd * (Dr.Pos.Y * 100.f) + CamUp * (Dr.Pos.Z * 100.f);
		const FVector Side = CamRight * (Dr.Width * 50.f);
		const FVector Along = (CamUp * -1.f + CamRight * (Wind * 0.06f * Dr.Drift)).GetSafeNormal() * (Dr.Len * 50.f);
		const int32 B = i * 4;
		RainVerts[B + 0] = Center - Side + Along;
		RainVerts[B + 1] = Center + Side + Along;
		RainVerts[B + 2] = Center + Side - Along;
		RainVerts[B + 3] = Center - Side - Along;
	}
	// normals face the camera (unlit material: cosmetic only)
	for (int32 i = 0; i < N; ++i)
	{
		const int32 B = i * 4;
		RainNorms[B + 0] = -CamFwd; RainNorms[B + 1] = -CamFwd; RainNorms[B + 2] = -CamFwd; RainNorms[B + 3] = -CamFwd;
		RainTans[B + 0] = FProcMeshTangent(CamRight, false); RainTans[B + 1] = FProcMeshTangent(CamRight, false);
		RainTans[B + 2] = FProcMeshTangent(CamRight, false); RainTans[B + 3] = FProcMeshTangent(CamRight, false);
	}
	RainMesh->UpdateMeshSection_LinearColor(0, RainVerts, RainNorms, RainUVs, RainCols, RainTans);
}

void FShanhaiWeatherRuntime::EnsureCockpitAttached()
{
	USceneComponent* Parent = GM ? GM->TruckIntGroup : nullptr;
	if (!Parent)
	{
		if (GlassMesh && GlassMesh->IsVisible()) { GlassMesh->SetVisibility(false, true); }
		if (WiperPivot && WiperPivot->IsVisible()) { WiperPivot->SetVisibility(false, true); }
		CockpitParent = nullptr;
		return;
	}
	if (CockpitParent.Get() == Parent) { return; }
	// (Re)attach to the freshly built cab interior after a stage / city rebuild.
	if (GlassMesh)
	{
		GlassMesh->AttachToComponent(Parent, FAttachmentTransformRules::KeepRelativeTransform);
		GlassMesh->SetRelativeTransform(FTransform::Identity);
	}
	if (WiperPivot)
	{
		WiperPivot->AttachToComponent(Parent, FAttachmentTransformRules::KeepRelativeTransform);
		WiperPivot->SetRelativeLocationAndRotation(FVector(WiperPivotX, WiperPivotY, WiperPivotZ), FQuat::Identity);
		WiperPivot->SetVisibility(true, true);
	}
	// Hide the static MOD_Wipers mesh of the imported cab so only the animated wiper shows.
	if (HiddenStaticWiper.IsValid()) { HiddenStaticWiper->SetVisibility(true); }
	HiddenStaticWiper = nullptr;
	for (USceneComponent* Child : Parent->GetAttachChildren())
	{
		if (UStaticMeshComponent* SMC = Cast<UStaticMeshComponent>(Child))
		{
			if (UStaticMesh* Mesh = SMC->GetStaticMesh())
			{
				if (Mesh->GetName().Contains(TEXT("Wipers")))
				{
					SMC->SetVisibility(false);
					HiddenStaticWiper = SMC;
					UE_LOG(LogTemp, Display, TEXT("[Weather] hid static wiper mesh %s (animated wiper active)"), *Mesh->GetName());
				}
			}
		}
	}
	CockpitParent = Parent;
}

void FShanhaiWeatherRuntime::UpdateCockpit(float Dt, bool bFirstPerson)
{
	EnsureCockpitAttached();
	const bool bCab = bFirstPerson && GM->TruckIntGroup != nullptr;
	const float Rain = State.Rain;

	// ---- wiper sweep ----
	const bool bWiping = bCab && Rain > 0.06f;
	float Cleared = 0.f;
	if (bWiping)
	{
		WiperClock += Dt;
		if (WiperClock >= WiperCycle) { WiperClock -= WiperCycle; ++WiperSweeps; }
		const float t = WiperClock / WiperCycle;
		float u = 0.f;
		if (t < 0.38f) { u = t / 0.38f; }
		else if (t < 0.46f) { u = 1.f; }
		else if (t < 0.84f) { u = 1.f - (t - 0.46f) / 0.38f; }
		else { u = 0.f; }
		const float e = u * u * (3.f - 2.f * u);
		CurWiperAngle = FMath::Lerp(WiperRestAngle, WiperTopAngle, e);
		Cleared = 1.f;
	}
	else
	{
		CurWiperAngle = FMath::FInterpTo(CurWiperAngle, WiperRestAngle, Dt, 5.f);
		WiperClock = 0.f;
	}
	if (WiperPivot) { WiperPivot->SetRelativeRotation(FQuat(FVector(0.f, 1.f, 0.f), CurWiperAngle)); }

	// ---- windscreen rain layer ----
	const bool bGlass = bCab && Rain > 0.02f;
	if (GlassMesh)
	{
		if (GlassMesh->IsVisible() != bGlass) { GlassMesh->SetVisibility(bGlass, true); }
		if (bGlass && GlassMID)
		{
			GlassMID->SetScalarParameterValue(TEXT("Opacity"), State.WindshieldOpacity);
			const float DirX = FMath::Sin(CurWiperAngle);
			const float DirY = FMath::Cos(CurWiperAngle);
			if (FMath::Abs(DirX - LastWiperDirX) > 0.002f || FMath::Abs(DirY - LastWiperDirY) > 0.002f || FMath::Abs(Cleared - LastWiperCleared) > 0.01f)
			{
				LastWiperDirX = DirX; LastWiperDirY = DirY; LastWiperCleared = Cleared;
				GlassMID->SetScalarParameterValue(TEXT("WiperDirX"), DirX);
				GlassMID->SetScalarParameterValue(TEXT("WiperDirY"), DirY);
				GlassMID->SetScalarParameterValue(TEXT("WiperCleared"), Cleared);
			}
		}
	}
}

bool FShanhaiWeatherRuntime::IsWiperRigVisible() const { return WiperPivot && WiperPivot->IsVisible() && WiperMesh && WiperMesh->IsVisible(); }
bool FShanhaiWeatherRuntime::IsGlassVisible() const { return GlassMesh && GlassMesh->IsVisible(); }
bool FShanhaiWeatherRuntime::IsRainVisible() const { return RainMesh && RainMesh->IsVisible(); }

FString FShanhaiWeatherRuntime::DebugSummary() const
{
	return FString::Printf(
		TEXT("time=%s period=%s kind=%s sunEl=%.1f az=%.1f night=%.2f | rain=%.2f fog=%.2f wet=%.2f lightF=%.2f glow=%.2f | drops=%d roadMats=%d glowMats=%d lights=%d | SSR=%d wiperAngle=%.2f sweeps=%d glass=%d rainVis=%d"),
		*State.Time.ClockText, *State.Time.PeriodName, ShanhaiWeather::KindName(State.Kind), State.SunElevation, State.SunAzimuth, State.Night,
		State.Rain, State.Fog, State.Wetness, State.LightFactor, State.Glow,
		RainDrops.Num(), RoadMIDs.Num(), GlowMIDs.Num(), LightBase.Num(),
		bSSROn ? 1 : 0, CurWiperAngle, WiperSweeps, IsGlassVisible() ? 1 : 0, IsRainVisible() ? 1 : 0);
}
