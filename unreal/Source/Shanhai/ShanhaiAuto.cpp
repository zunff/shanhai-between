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
	// -ShanhaiBenchRepeats=N. Fixed weather 0 (golden hour), chase camera, no screenshots, no saves.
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
			BenchPendingLabel = FString::Printf(TEXT("%s/%s/run%d"), *SceneName, *BenchPendingPreset, BenchRun);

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
			View = EShanhaiView::Chase;
			bCamInit = false;

			// Apply the quality tier + uncapped frame rate; the prelude's compile gate freezes AutoWait while shaders
			// compile, so the 2.5 s warm-up really starts after compilation has finished.
			Bench.ApplyPreset(GetWorld(), Preset);
			GEngine->Exec(GetWorld(), TEXT("r.VSync 0"));
			GEngine->Exec(GetWorld(), TEXT("t.MaxFPS 0"));
			UE_LOG(LogTemp, Display, TEXT("[Shanhai][Bench] BUILD scene=%s preset=%s run=%d buildMs=%.1f world=%s s=%.1f"),
				*SceneName, *BenchPendingPreset, BenchRun, BuildMs, SceneIdx == 0 ? TEXT("corridor:chongqing_xian") : TEXT("city:chongqing"), Truck.S);

			AutoWait = 4.5f; // warm-up: zone build + first-wave texture / mesh-card streaming settle before sampling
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
			FPlatformMisc::RequestExit(false);
			break;
		}
	}
}
