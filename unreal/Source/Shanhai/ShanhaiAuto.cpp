// Copyright (c) 2026 Shanhai Between. All Rights Reserved.
// Scripted autopilot (truck-only world): real in-engine test drive + screenshot sessions for the M4 world, and the
// performance bench. Air/boat (canal) and the legacy mountain / highway / coast / old-city showcase scripts were retired.
//
// Active scripts (-ShanhaiScript=<name>):
//   world / chongqing / xian / chengdu / corridor   ShanhaiWorldAuto.cpp — world tour, per-city tours, corridor tour
//   market / explore / career / multistop            ShanhaiAutoGameplay.cpp — M4 gameplay page + contract flows
//   bench                                            this file — perf matrix: 渝陕走廊 (highway) / 重庆主城 (city) × High/Medium/Low

#include "ShanhaiGameMode.h"
#include "ShanhaiWorld.h"
#include "ShaderCompiler.h"
#include "HAL/PlatformMisc.h"
#include "Misc/Paths.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "UnrealClient.h"

void AShanhaiGameMode::UpdateAuto(float Dt)
{
	if (AutoScript == EAutoScript::None)
	{
		return;
	}
	if (!bShadersReady)
	{
		if (GShaderCompilingManager && GShaderCompilingManager->IsCompiling())
		{
			AutoStableT = 0.f;
			return;
		}
		AutoStableT += Dt;
		if (AutoStableT < 3.0f)
		{
			return;
		}
		bShadersReady = true;
		AutoStep = 0;
		AutoWait = 4.5f;
		AutoThrottle = 0.f; AutoBrake = 0.f; AutoSteer = 0.f; bAutoDrive = false;
		UE_LOG(LogTemp, Display, TEXT("[Shanhai] Autopilot ready (%s)"), *AutoName);
		return;
	}

	const bool bCompiling = GShaderCompilingManager && GShaderCompilingManager->IsCompiling();

	// -------- lane assist while driving (truck only; all active scripts drive the world route) --------
	if (State == EShanhaiState::Playing)
	{
		if (bAutoDrive)
		{
			const FShanhaiRouteFrame F = TruckRoute.FrameAt(FMath::Min(Truck.S + 11.f, TruckRoute.Length - 4.f));
			const float LaneTarget = 1.85f;
			const float SpeedTarget = 12.5f + 1.0f * (float)Career.UpPower;
			const float DesiredYaw = F.Yaw - (Truck.Lateral - LaneTarget) * 0.050f;
			AutoSteer = FMath::Clamp(FMath::UnwindRadians(DesiredYaw - Truck.Yaw) * 3.2f - Truck.Steer * 0.35f, -0.9f, 0.9f);
			AutoThrottle = bCompiling ? 0.f : FMath::Clamp((SpeedTarget - Truck.Speed) * 0.45f, 0.f, 1.f);
			AutoBrake = bCompiling ? 0.55f : 0.f;
		}
		else if (bCompiling)
		{
			AutoThrottle = 0.f;
			AutoBrake = 0.45f;
			AutoSteer = 0.f;
		}
		else
		{
			// scripted pose / waiting: always coast with clean pedals — a stale AutoBrake from an earlier shader-compile
			// pause would otherwise make a teleported truck roll backwards ("R 档") during held screenshots.
			AutoThrottle = 0.f; AutoBrake = 0.f; AutoSteer = 0.f;
		}
	}

	if (bCompiling)
	{
		AutoWait = FMath::Max(AutoWait, 0.5f);
		return;
	}
	if (AutoWait > 0.f)
	{
		AutoWait -= Dt;
		return;
	}

	// -------- M4 gameplay-core scripts (ShanhaiAutoGameplay.cpp): market / explore / career / multistop --------
	if (AutoScript == EAutoScript::Test && IsGameplayAutoScript(AutoName))
	{
		UpdateAutoGameplay(Dt);
		return;
	}

	// -------- M5 weather / time-of-day script (implemented below in this file): 12 time x weather shots + cockpit rain/wiper --------
	if (AutoScript == EAutoScript::Test && AutoName == TEXT("weather"))
	{
		UpdateWeatherAuto(Dt);
		return;
	}

	// -------- M4 world scripts (ShanhaiWorldAuto.cpp): world / chongqing / xian / chengdu / corridor --------
	if (UpdateWorldAuto(Dt))
	{
		return;
	}

	// ============================== M4.1 BENCH: 重庆主城 / 渝陕走廊 × High/Medium/Low ==============================
	// -ShanhaiScript=bench : 2 scenes × 3 presets (High/Medium/Low) × BenchRepeats = 6 tasks per repeat.
	//   scene 0 "highway" = 渝陕高速 (chongqing_xian corridor, truck placed at S=2480 on the open expressway past the bridge)
	//   scene 1 "city"    = 重庆主城 (chongqing city, truck placed at S=120 in the 解放碑 district)
	// Filters: -ShanhaiBenchScene=highway|city, -ShanhaiBenchPreset=high|medium|low, -ShanhaiBenchSampleSeconds=N,
	// -ShanhaiBenchRepeats=N. Fixed clock 16:30; weather clear by default, optional -ShanhaiBenchWeather=rain|fog for
	// the wet-road / fog-state matrix. Chase camera, no screenshots, no saves.
	// AutoStep carries the phase; this branch drives AutoStep itself -> NO trailing "++AutoStep;" here.
	if (AutoScript == EAutoScript::Test && AutoName == TEXT("bench"))
	{
		switch (AutoStep)
		{
		case 0:
		{
			static const TCHAR* const SceneNames[2] = { TEXT("highway"), TEXT("city") };
			int32 SceneIdx = 0;
			int32 Preset = 0;
			for (;;)
			{
				if (BenchTask >= 6 * BenchRepeats) { AutoStep = 4; break; }
				SceneIdx = (BenchTask / 3) % 2; // 0 highway (渝陕走廊), 1 city (重庆主城)
				Preset = BenchTask % 3;         // 0 High, 1 Medium, 2 Low
				const bool bSceneOk = BenchOnlyScene.IsEmpty() || FString(SceneNames[SceneIdx]).Equals(BenchOnlyScene, ESearchCase::IgnoreCase);
				const bool bPresetOk = BenchOnlyPreset.IsEmpty() || FShanhaiBench::PresetName(Preset).Equals(BenchOnlyPreset, ESearchCase::IgnoreCase);
				if (bSceneOk && bPresetOk) { break; }
				++BenchTask;
			}
			if (AutoStep == 4) { break; } // no matching task left -> default branch exits next frame
			if (BenchTask == 0)
			{
				if (GEngine && GEngine->GameViewport && GEngine->GameViewport->Viewport)
				{
					const FIntPoint ViewSize = GEngine->GameViewport->Viewport->GetSizeXY();
					UE_LOG(LogTemp, Display, TEXT("[Shanhai][Bench] VIEWPORT res=%dx%d"), ViewSize.X, ViewSize.Y);
				}
			}
			BenchRun = BenchTask / 6 + 1;               // repeat 1..BenchRepeats
			const FString SceneName(SceneNames[SceneIdx]);
			BenchPendingPreset = FShanhaiBench::PresetName(Preset);
			const FString WeatherName = BenchWeather.IsEmpty() ? FString(TEXT("clear")) : BenchWeather.ToLower();
			const int32 WMode = (WeatherName == TEXT("rain")) ? 1 : ((WeatherName == TEXT("fog")) ? 2 : 0);
			BenchPendingLabel = (WMode == 0)
				? FString::Printf(TEXT("%s/%s/run%d"), *SceneName, *BenchPendingPreset, BenchRun)
				: FString::Printf(TEXT("%s/%s/%s/run%d"), *SceneName, *BenchPendingPreset, *WeatherName, BenchRun);

			// Start the world session directly (bench never saves progress). The previous bench zone set is torn down by
			// StartWorldSession; weather is forced to 0 in memory only and restored on exit.
			Career.Weather = BenchSavedWeather;
			bAutoDrive = true;
			const double BuildStart = FShanhaiBench::NowSeconds();
			if (SceneIdx == 0)
			{
				EnterWorldCorridor(TEXT("chongqing_xian"));
				WorldPlaceTruck(2480.f, 2.15f, 12.f);
			}
			else
			{
				EnterWorldCity(TEXT("chongqing"));
				WorldPlaceTruck(120.f, 1.85f, 12.f);
			}
			const double BuildMs = (FShanhaiBench::NowSeconds() - BuildStart) * 1000.0;

			// Fixed weather 0 (golden hour on both scenes), chase camera, no screenshots.
			WorldWeatherOverride = 0;
			ApplyWorldMood();
			// M5: the real day/night system replaces the legacy preset; pin 16:30 for every bench task and use the
			// requested weather lock (default clear) so numbers stay comparable across runs.
			SetWeatherDebugClock(16 * 60 + 30, WMode);
			View = EShanhaiView::Chase;
			bCamInit = false;

			// Apply the quality tier + uncapped frame rate; the prelude's compile gate freezes AutoWait while shaders
			// compile, so the 2.5 s warm-up really starts after compilation has finished.
			Bench.ApplyPreset(GetWorld(), Preset);
			GEngine->Exec(GetWorld(), TEXT("r.VSync 0"));
			GEngine->Exec(GetWorld(), TEXT("t.MaxFPS 0"));
			UE_LOG(LogTemp, Display, TEXT("[Shanhai][Bench] BUILD scene=%s preset=%s run=%d buildMs=%.1f world=%s s=%.1f weather=%s mode=%d"),
				*SceneName, *BenchPendingPreset, BenchRun, BuildMs, SceneIdx == 0 ? TEXT("corridor:chongqing_xian") : TEXT("city:chongqing"), Truck.S, *WeatherName, WMode);

			AutoWait = (WMode == 0) ? 4.5f : 7.5f; // wet/fog warm-up: weather blend + wet-road/SSR shader settle before sampling
			AutoStep = 1;
			break;
		}
		case 1:
			// Warm-up done: open the sampling window. Tick() calls Bench.Sample() after RefreshUi() every frame.
			Bench.Begin(BenchPendingLabel, BenchPendingPreset);
			AutoStep = 2;
			break;
		case 2:
			if (Bench.GetElapsedSeconds() >= BenchSampleSeconds)
			{
				Bench.End();
				Bench.LogSummary();
				Bench.WriteReport();
				{
					UE_LOG(LogTemp, Display, TEXT("[Shanhai][Bench] STATE label=%s mode=%d s=%.1f speedMs=%.1f state=%d activeZones=%d"),
						*BenchPendingLabel, (int32)Mode, Truck.S, Truck.Speed, (int32)State, CountBuiltWorldZones());
				}
				AutoWait = 0.75f;
				AutoStep = 3;
			}
			break;
		case 3:
			++BenchTask;
			AutoStep = (BenchTask >= 6 * BenchRepeats) ? 4 : 0;
			break;
		default:
			WorldWeatherOverride = -1; // in-memory only (no Save); process exits below
			Career.Weather = BenchSavedWeather;
			ClearWeatherDebugClock();
			FPlatformMisc::RequestExit(false);
			break;
		}
	}
}

// =====================================================================================================================
//  M5 WEATHER / TIME-OF-DAY SCRIPT (-ShanhaiScript=weather)
//  Runs the pure-model self-test, then shoots 4 times of day x 3 weather kinds from the same Chongqing street spot,
//  plus first-person rain/wiper (two wiper phases, noon + dusk) and a close wet-road/puddle view. Every shot logs
//  the live runtime state; a final [Weather][Assert] ALL PASS/FAIL line summarises the run.
//  Screenshots: artifacts/ue/ue-weather-*.png (lead copies selected ones to docs/screenshots).
// =====================================================================================================================
bool AShanhaiGameMode::UpdateWeatherAuto(float Dt)
{
	auto NextStep = [this](float Wait) { AutoWait = Wait; ++AutoStep; };

	static const int32 Times[4] = { 7 * 60, 12 * 60, 17 * 60, 21 * 60 + 30 };
	static const TCHAR* TimeTags[4] = { TEXT("0700-dawn"), TEXT("1200-noon"), TEXT("1700-dusk"), TEXT("2130-night") };
	static const int32 Modes[3] = { 0, 1, 2 };
	static const TCHAR* ModeTags[3] = { TEXT("clear"), TEXT("rain"), TEXT("fog") };
	const int32 NCombos = 12;

	// AutoStep layout: 0 init -> 1..24 combos (set, shot) -> 25..32 cockpit / wet-road shots -> 33 summary -> exit.
	if (AutoStep == 0)
	{
		TArray<FString> Lines;
		const bool bSelf = ShanhaiWeather::RunSelfTest(Lines, Career.WeatherSeed);
		for (const FString& L : Lines) { UE_LOG(LogTemp, Display, TEXT("%s"), *L); }
		UE_LOG(LogTemp, Display, TEXT("[Weather][SelfTest] %s (%d checks) seed=%d"), bSelf ? TEXT("PASS") : TEXT("FAIL"), Lines.Num(), Career.WeatherSeed);
		WeatherFailCount = bSelf ? 0 : 1;

		WorldMenuSel = 0;
		EnterWorldCity(TEXT("chongqing"));
		bAutoDrive = false;
		View = EShanhaiView::Chase;
		bCamInit = false;
		WorldPlaceTruck(120.f, 1.85f, 0.f);
		SetWeatherDebugClock(Times[0], Modes[0]);
		NextStep(6.5f); // zone build + material / texture settle + first rain-free weather frame
		return true;
	}

	const int32 Step = AutoStep - 1;
	if (Step < NCombos * 2)
	{
		const int32 C = Step / 2;
		const int32 TI = C / 3, MI = C % 3;
		if (Step % 2 == 0)
		{
			SetWeatherDebugClock(Times[TI], Modes[MI]);
			bCamInit = false;
			NextStep(Modes[MI] == 0 ? 4.2f : 5.0f);
			return true;
		}
		TakeShot(FString::Printf(TEXT("ue-weather-%02d-%s-%s.png"), C + 1, TimeTags[TI], ModeTags[MI]));
		const ShanhaiWeather::FState& S = Weather.GetState();
		bool bOk = ((int32)S.Kind == Modes[MI]);
		if (Modes[MI] == 1) { bOk = bOk && S.Wetness > 0.9f && Weather.IsRainVisible() && Weather.RoadMatCount() > 0; }
		if (Modes[MI] == 2) { bOk = bOk && S.FogDensity > 0.03f && S.FogMaxOpacity > 0.9f; }
		if (Modes[MI] == 0) { bOk = bOk && S.Wetness < 0.02f && !Weather.IsRainVisible(); }
		UE_LOG(LogTemp, Display, TEXT("[Weather][Shot] %02d %s %s ok=%d | %s"), C + 1, TimeTags[TI], ModeTags[MI], bOk ? 1 : 0, *Weather.DebugSummary());
		if (!bOk) { ++WeatherFailCount; }
		NextStep(0.7f);
		return true;
	}

	// ---- first-person windscreen rain + wipers ----
	if (AutoStep == 25)
	{
		SetWeatherDebugClock(17 * 60 + 10, 1); // blue-hour rain: lamps just on, bright enough to read the glass + wiper silhouette
		View = EShanhaiView::First;
		bCamInit = false;
		Weather.ResetSweepCounter();
		NextStep(4.8f);
		return true;
	}
	if (AutoStep == 26)
	{
		TakeShot(TEXT("ue-weather-13-cockpit-rain-wiper-a.png"));
		UE_LOG(LogTemp, Display, TEXT("[Weather][Shot] 13 cockpit-rain-wiper-a | %s"), *Weather.DebugSummary());
		AutoWiperAngleA = Weather.WiperAngle();
		NextStep(0.45f);
		return true;
	}
	if (AutoStep == 27)
	{
		TakeShot(TEXT("ue-weather-14-cockpit-rain-wiper-b.png"));
		const bool bGlass = Weather.IsGlassVisible();
		const bool bRig = Weather.IsWiperRigVisible();
		const bool bSwept = Weather.WiperSweepCount() > 0;
		const bool bMoved = FMath::Abs(Weather.WiperAngle() - AutoWiperAngleA) > 0.04f;
		UE_LOG(LogTemp, Display, TEXT("[Weather][Assert] cockpit rain: glass=%d wiperRig=%d sweeps=%d angleA=%.2f angleB=%.2f moved=%d -> %s | %s"),
			bGlass ? 1 : 0, bRig ? 1 : 0, Weather.WiperSweepCount(), AutoWiperAngleA, Weather.WiperAngle(), bMoved ? 1 : 0,
			(bGlass && bRig && bSwept && bMoved) ? TEXT("PASS") : TEXT("FAIL"), *Weather.DebugSummary());
		if (!(bGlass && bRig && bSwept && bMoved)) { ++WeatherFailCount; }
		NextStep(0.5f);
		return true;
	}
	if (AutoStep == 28)
	{
		SetWeatherDebugClock(12 * 60, 1); // noon rain in the cab: bright sky, rain layer + wipers still visible
		bCamInit = false;
		NextStep(4.2f);
		return true;
	}
	if (AutoStep == 29)
	{
		TakeShot(TEXT("ue-weather-15-cockpit-rain-noon.png"));
		UE_LOG(LogTemp, Display, TEXT("[Weather][Shot] 15 cockpit-rain-noon | %s"), *Weather.DebugSummary());
		NextStep(0.6f);
		return true;
	}
	// ---- wet road / shallow puddle close view ----
	if (AutoStep == 30)
	{
		SetWeatherDebugClock(17 * 60 + 10, 1);
		View = EShanhaiView::Close;
		bCamInit = false;
		NextStep(4.2f);
		return true;
	}
	if (AutoStep == 31)
	{
		TakeShot(TEXT("ue-weather-16-wet-road-close.png"));
		UE_LOG(LogTemp, Display, TEXT("[Weather][Shot] 16 wet-road-close | %s"), *Weather.DebugSummary());
		NextStep(0.6f);
		return true;
	}
	// ---- summary ----
	if (AutoStep == 32)
	{
		// environment / integration checks that do not depend on a single shot
		const bool bRoad = Weather.RoadMatCount() > 0;
		const bool bLights = Weather.LitLightCount() > 0;
		const bool bGlow = Weather.GlowMatCount() > 0;
		const bool bDrops = Weather.RainDropCount() > 0;
		const bool bSSR = Weather.IsSSREnabled(); // still in rain -> SSR must be on for High (QualityPreset 0)
		const bool bIntegr = bRoad && bLights && bGlow && bDrops;
		UE_LOG(LogTemp, Display, TEXT("[Weather][Assert] integration: roadMats=%d glowMats=%d worldLights=%d rainDrops=%d ssr=%d -> %s"),
			Weather.RoadMatCount(), Weather.GlowMatCount(), Weather.LitLightCount(), Weather.RainDropCount(), bSSR ? 1 : 0, bIntegr ? TEXT("PASS") : TEXT("FAIL"));
		if (!bIntegr) { ++WeatherFailCount; }
		UE_LOG(LogTemp, Display, TEXT("[Weather][Assert] final: fails=%d quality=%d -> %s"), WeatherFailCount, QualityPreset, WeatherFailCount == 0 ? TEXT("ALL PASS") : TEXT("HAS FAILURES"));
		View = EShanhaiView::Chase;
		bCamInit = false;
		ClearWeatherDebugClock();
		++AutoStep;
		return true;
	}
	FPlatformMisc::RequestExit(false);
	return true;
}
