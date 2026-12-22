// Copyright (c) 2026 Shanhai Between. All Rights Reserved.
// Core shell: environment actors, stage component helpers, input, UI state, save data, transitions.

#include "ShanhaiGameMode.h"
#include "ShanhaiAssets.h"
#include "ShanhaiMesh.h"
#include "ShanhaiUI.h"
#include "ShanhaiMarket.h"
#include "ShanhaiExplore.h"
#include "ShanhaiGameplayUI.h"
#include "ShanhaiCompany.h"
#include "ShanhaiSaveSlots.h"
#include "ShanhaiNavUI.h"
#include "ShanhaiM5OverlayUI.h"
#include "ShanhaiAtlas.h"

#include "Camera/CameraActor.h"
#include "Components/AudioComponent.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Sound/SoundBase.h"
#include "Camera/CameraComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SkyAtmosphereComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/Engine.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/GameViewportClient.h"
#include "Engine/PostProcessVolume.h"
#include "Engine/SkyLight.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "ProceduralMeshComponent.h"
#include "ShaderCompiler.h"
#include "UnrealClient.h"

namespace
{
	FLinearColor SColor(int R, int G, int B, float A = 1.f)
	{
		FLinearColor C = FLinearColor::FromSRGBColor(FColor((uint8)R, (uint8)G, (uint8)B));
		C.A = A;
		return C;
	}
	const FLinearColor Amber = SColor(255, 158, 78);
	const FLinearColor Teal = SColor(94, 222, 194);
	const FLinearColor Cream = SColor(246, 236, 219);
}

AShanhaiGameMode::AShanhaiGameMode()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bTickEvenWhenPaused = true;
	DefaultPawnClass = nullptr;
	PlayerControllerClass = APlayerController::StaticClass();
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
}

// =====================================================================================================================
//  LIFECYCLE
// =====================================================================================================================
void AShanhaiGameMode::BeginPlay()
{
	Super::BeginPlay();
	RealTime = FPlatformTime::Seconds();
	OutDir = FPaths::ConvertRelativePathToFull(FPaths::ProjectDir() / TEXT("../artifacts/ue"));
	PC = GetWorld()->GetFirstPlayerController();
	LoadProgress();
	LoadCockpitSettings();
	// M5: read the script name first. Auto scripts keep the legacy single-file load path (Saved/shanhai_career.json);
	// the interactive game boots through the 3-slot manager (Saved/shanhai_slots/slot1..3.json).
	{
		FString ScriptTmp;
		if (FCommandLine::IsInitialized() && FParse::Value(FCommandLine::Get(), TEXT("ShanhaiScript="), ScriptTmp)) AutoName = ScriptTmp;
	}
	ShanhaiCareer::FLoadReport LoadReport; // M5.2 DEF-04: recovery notice for the player + [Shanhai] Save log lines
	const FString SavedDirBoot = FPaths::ProjectSavedDir();
	if (!AutoName.IsEmpty())
	{
		Career = ShanhaiCareer::LoadOrMigrate(SavedDirBoot, Money, TruckRuns, CanalRuns, BestTruck, BestCanal, &LoadReport);
	}
	else
	{
		ShanhaiSaveSlots::Initialize(SavedDirBoot);
		const int32 LastSlot = ShanhaiSaveSlots::LastUsedSlot(SavedDirBoot);
		if (LastSlot >= 1 && ShanhaiSaveSlots::LoadSlot(SavedDirBoot, LastSlot, Career, nullptr))
		{
			CurrentSlot = LastSlot;
			ShanhaiSaveSlots::ApplyGlobalSettings(SavedDirBoot, Career);
			UE_LOG(LogTemp, Display, TEXT("[Shanhai] M5 slot %d loaded at boot: %s"), CurrentSlot, *ShanhaiCareer::DebugSummary(Career));
		}
		else
		{
			Career = ShanhaiCareer::Defaults();
			ShanhaiSaveSlots::ApplyGlobalSettings(SavedDirBoot, Career);
			CurrentSlot = 0;
			UE_LOG(LogTemp, Display, TEXT("[Shanhai] M5 no save slot yet -> fresh defaults (boot on the save-slot page)"));
		}
	}
	Money = Career.Money; TruckRuns = Career.TruckRuns; CanalRuns = Career.CanalRuns; BestTruck = Career.BestTruck; BestCanal = Career.BestCanal;
	UE_LOG(LogTemp, Display, TEXT("[Shanhai] Career loaded: %s"), *ShanhaiCareer::DebugSummary(Career));
	// M5.2 DEF-04: surface save recovery in-game. A plain first run (no main, no backup) stays silent.
	if (LoadReport.bRecoveredFromBackup)
	{
		ShowToast(TEXT("存档异常，已从备份恢复"),
			LoadReport.Note.Contains(TEXT("missing")) ? TEXT("主存档缺失 · 已自动还原 shanhai_career.json.bak 备份 · 进度未丢失")
				: TEXT("主存档损坏 · 已自动还原 shanhai_career.json.bak 备份 · 进度未丢失"),
			Amber, 10.f);
		bKeepLoadNotice = true;
	}
	else if (LoadReport.bHadCorruptData)
	{
		ShowToast(TEXT("存档损坏，已重置为新档"),
			LoadReport.bPreservedCorrupt ? TEXT("主存档与备份均无法读取 · 损坏文件已留存为 shanhai_career.json.corrupt")
				: TEXT("主存档与备份均无法读取 · 已按默认值/旧档重建"),
			Amber, 10.f);
		bKeepLoadNotice = true;
	}

	const FString Script = FCommandLine::IsInitialized() ? FParse::Value(FCommandLine::Get(), TEXT("ShanhaiScript="), AutoName) ? AutoName : FString() : FString();
	// M4 world auto scripts (world-core): world / chongqing / xian / chengdu / corridor
	const bool bWorldScript = (AutoName == TEXT("world") || AutoName == TEXT("chongqing") || AutoName == TEXT("xian") || AutoName == TEXT("chengdu") || AutoName == TEXT("corridor") || AutoName == TEXT("cockpit") || AutoName == TEXT("weather") || AutoName == TEXT("nav") || AutoName == TEXT("truck"));
	// M4 truck-only: only world tours (world/chongqing/xian/chengdu/corridor), M4 gameplay scripts
	// (market/explore/career/multistop) and `bench` remain. All legacy showcase scripts were retired with the old
	// mountain / highway / coast / old-city / canal scenes; an unknown script just boots into the interactive world menu.
	if (bWorldScript || AutoName == TEXT("bench") || IsGameplayAutoScript(AutoName)) { AutoScript = EAutoScript::Test; }
	else
	{
		if (!AutoName.IsEmpty()) { UE_LOG(LogTemp, Warning, TEXT("[Shanhai] Auto script '%s' is retired (truck-only world) - starting interactive menu"), *AutoName); }
		AutoScript = EAutoScript::None;
	}
	bWorldMenu = true; // the city-select world menu is the only main menu
	bWorldMode = false;
	if (bWorldMenu) { WorldMenuSel = 0; }

	// M3.3 onboarding: existing auto scripts must never be blocked by the first-run welcome overlay. Unless the script is
	// `onboard` (which exercises the real fresh-save flow: show → DismissOnboarding → save), mark the in-memory career as
	// onboarded WITHOUT writing the save here (a later legit save from that run will persist onboarding=1).
	bool bOnboardingSuppressed = false;
	if (AutoScript != EAutoScript::None && AutoName != TEXT("onboard"))
	{
		Career.Onboarding = 1;
		bOnboardingSuppressed = true;
	}
	UE_LOG(LogTemp, Display, TEXT("[Shanhai] Onboarding: %s (onboarding=%d)"), bOnboardingSuppressed ? TEXT("suppressed for auto script") : (Career.Onboarding < 1 ? TEXT("will show on menu") : TEXT("already done")), Career.Onboarding);

	// M4.1 bench: optional quick-smoke overrides (defaults: 25 s sample, 2 repeats).
	// 2026-12-21: benchmark matrix = highway/city x 3 presets = 6 tasks per repeat; canal is a retained side route (paused)
	// and is no longer benchmarked. -ShanhaiBenchScene=highway|city; an explicit "canal" filter matches no task (warned below).
	if (AutoName == TEXT("bench"))
	{
		FParse::Value(FCommandLine::Get(), TEXT("ShanhaiBenchSampleSeconds="), BenchSampleSeconds);
		FParse::Value(FCommandLine::Get(), TEXT("ShanhaiBenchRepeats="), BenchRepeats);
		FParse::Value(FCommandLine::Get(), TEXT("ShanhaiBenchScene="), BenchOnlyScene);
		FParse::Value(FCommandLine::Get(), TEXT("ShanhaiBenchPreset="), BenchOnlyPreset);
		FParse::Value(FCommandLine::Get(), TEXT("ShanhaiBenchWeather="), BenchWeather);
		if (BenchOnlyScene.Equals(TEXT("canal"), ESearchCase::IgnoreCase))
		{
			UE_LOG(LogTemp, Warning, TEXT("[Shanhai][Bench] scene 'canal' is no longer benchmarked (retained side route, paused) — valid scenes: highway | city; no task will run"));
		}
		BenchSampleSeconds = FMath::Clamp(BenchSampleSeconds, 3.f, 120.f);
		BenchRepeats = FMath::Clamp(BenchRepeats, 1, 10);
		BenchSavedWeather = Career.Weather;
	}

	// M4.2: shipped default quality tier is High (engine High level 2 + rebalanced shadows: 100% screen, 2 CSM cascades,
	// CSM 1024, distance scale 0.70; stock High was 4 cascades / 2048 / 0.85).
	// M3.3: the saved setting Career.Quality (0 High default / 1 Medium / 2 Low, changed in the O settings panel) is applied
	// at startup. -ShanhaiQuality=low|medium|high still wins as a session-only override (not persisted). (bench cycles tiers per task)
	{
		FString QualityName;
		if (FParse::Value(FCommandLine::Get(), TEXT("ShanhaiQuality="), QualityName))
		{
			if (QualityName.Equals(TEXT("low"), ESearchCase::IgnoreCase)) QualityPreset = 2;
			else if (QualityName.Equals(TEXT("medium"), ESearchCase::IgnoreCase) || QualityName.Equals(TEXT("med"), ESearchCase::IgnoreCase)) QualityPreset = 1;
			else QualityPreset = 0;
		}
		else
		{
			QualityPreset = FMath::Clamp(Career.Quality, 0, 2);
		}
	}
	// M3.3: master volume from the saved setting (Career.Volume 0..100, default 70); the O panel and the M key keep both in sync.
	MasterVolume = FMath::Clamp((float)Career.Volume / 100.f, 0.f, 1.f);

	InitEnvironmentActors();
	// M4.2: apply the shipped quality tier at startup (previously the engine fell back to its implicit Epic level 3).
	Bench.ApplyPreset(GetWorld(), QualityPreset);
	UE_LOG(LogTemp, Display, TEXT("[Shanhai] Settings applied: quality=%d (%s) volume=%d%% masterVolume=%.2f"), QualityPreset, QualityPreset == 0 ? TEXT("High") : (QualityPreset == 1 ? TEXT("Medium") : TEXT("Low")), Career.Volume, MasterVolume);

	// Stage actor + root component (all world components are attached to this).
	Stage = GetWorld()->SpawnActor<AActor>(AActor::StaticClass(), FTransform::Identity);
	StageRoot = NewObject<USceneComponent>(Stage, TEXT("StageRoot"));
	StageRoot->SetMobility(EComponentMobility::Movable);
	Stage->SetRootComponent(StageRoot);
	StageRoot->RegisterComponent();

	// Slate overlay (HUD / menus).
	if (GEngine && GEngine->GameViewport)
	{
		OverlayWidget = SNew(SShanhaiOverlay).Owner(this);
		GEngine->GameViewport->AddViewportWidgetContent(OverlayWidget.ToSharedRef(), 10);
	}

	InitAudio();
	// M5: the interactive game starts on the "公司存档" slot page; auto scripts keep their old world-menu entry.
	EnterWorldMenu();
	if (AutoScript == EAutoScript::None) { EnterSaveSlots(); }
	AutoSaveAt = RealTime + 30.0;
	UE_LOG(LogTemp, Display, TEXT("[Shanhai] BeginPlay done. Script=%s worldMenu=%d slot=%d state=%d"), *AutoName, bWorldMenu ? 1 : 0, CurrentSlot, (int32)State);
}

void AShanhaiGameMode::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	// M5: exiting the game autosaves (current contract snapshot + career) into the active slot.
	if (AutoScript == EAutoScript::None && CurrentSlot >= 1)
	{
		if (State == EShanhaiState::Playing) { SaveResumeSnapshot(); }
		SaveCareer(TEXT("exit"));
	}
	if (GEngine && GEngine->GameViewport && OverlayWidget.IsValid())
	{
		GEngine->GameViewport->RemoveViewportWidgetContent(OverlayWidget.ToSharedRef());
	}
	OverlayWidget.Reset();
	Weather.Shutdown(); // M5: release the weather components / SSR override before the stage is torn down
	ClearStage();
	Super::EndPlay(EndPlayReason);
}

void AShanhaiGameMode::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	const float Dt = FMath::Clamp(DeltaSeconds, 0.f, 0.05f);
	RealTime = FPlatformTime::Seconds();
	if (!PC)
	{
		PC = GetWorld()->GetFirstPlayerController();
	}
	PlayTime += Dt;
	MenuTime += Dt;

	if (AutoScript != EAutoScript::None)
	{
		UpdateAuto(Dt);
	}
	else
	{
		ReadInput();
		HandleUiClicks();
	}
	// M3.3: the settings modal only exists on Menu / Paused; any other state (scripted transition, etc.) closes it.
	if (bSettingsOpen && State != EShanhaiState::Menu && State != EShanhaiState::Paused)
	{
		bSettingsOpen = false;
	}

	// ------------------------------------------------------------- gameplay tick (player or autopilot inputs)
	if (State == EShanhaiState::Playing)
	{
		// M5: 1 real second = 12 game seconds; only driving / free roam advances the clock (pause / menus / pages / nav map / facility panel stop it).
		if (!bSettingsOpen && !Ui.NavMapOpen && !Ui.bFacilityOpen) { AdvanceGameClock(Dt); }
		const bool bAuto = (AutoScript != EAutoScript::None);
		const float Th = bAuto ? AutoThrottle : (bInThrottle ? 1.f : 0.f);
		const float Br = bAuto ? AutoBrake : (bInBrake ? 1.f : 0.f);
		const float St = bAuto ? AutoSteer : ((bInRight ? 1.f : 0.f) - (bInLeft ? 1.f : 0.f));
		const bool bHB = bAuto ? false : bInHandbrake;
		// M4 truck-only: the active vehicle is always the 6x4 tractor on the world route.
		TickTruck(Dt, Th, Br, St, bHB);
		UpdateTraffic(Dt);
		UpdateTruckVisuals(Dt);
		UpdateTruckCamera(Dt);
		const bool bEPressed = (!bAuto && PC && PC->WasInputKeyJustPressed(EKeys::E));
		if (bMultiStop && State == EShanhaiState::Playing)
		{
			// M4 multi-stop: E is edge-triggered and owned by the stop state machine (low speed + inside stop circle).
			if (bEPressed) { TryInteractStop(); }
			// M5: a service area / depot beside the route can still be opened with E during a multi-stop contract.
			if (bEPressed && State == EShanhaiState::Playing && Truck.Speed < 1.8f)
			{
				const int32 FP = FindFacilityPoiAtTruck();
				if (FP != INDEX_NONE) { OpenFacilityPanel(FP); }
			}
		}
		else if (!bAuto && bEPressed && State == EShanhaiState::Playing && Truck.Speed < 1.8f)
		{
			// M5.1b: plain driving — E is edge-triggered at low speed for every facility POI (service / depot /
			// freight pickup / store delivery). At a legacy delivery bay without a facility POI, E still settles directly.
			const int32 FP = FindFacilityPoiAtTruck(true);
			if (FP != INDEX_NONE) { OpenFacilityPanel(FP); }
			else if (Truck.bCanInteract) { FinishRun(); }
		}
		if (!bAuto)
		{
			// horn: edge-triggered one-shot air horn
			const bool bHornNow = bInHorn;
			if (bHornNow && !bHornWasDown && SndHorn) { UGameplayStatics::PlaySound2D(this, SndHorn, 0.72f * MasterVolume, 1.0f); }
			bHornWasDown = bHornNow;
		}
	}
	else if (State == EShanhaiState::Menu || State == EShanhaiState::Garage || State == EShanhaiState::Ledger || State == EShanhaiState::Map)
	{
		// Menu hero camera: slow rear-right three-quarter orbit along the road train, sunset ahead,
		// the rig kept to the right of the frame so the hero copy sits over forest & sky.
		const FVector2D F(-FMath::Sin(Truck.Yaw), FMath::Cos(Truck.Yaw));
		const FVector2D R(-FMath::Cos(Truck.Yaw), -FMath::Sin(Truck.Yaw));
		const FVector2D P = Truck.Pos;
		const float Breathing = 0.5f + 0.5f * FMath::Sin(MenuTime * 0.075f + 0.4f);
		const FVector2D Cam2 = P - F * FMath::Lerp(15.6f, 17.8f, Breathing) + R * FMath::Lerp(6.6f, 5.6f, Breathing);
		const float GroundZ = TerrainHeight(Cam2.X, Cam2.Y) + 0.24f;
		const FVector Desired(Cam2.X * 100.f, Cam2.Y * 100.f, FMath::Max(GroundZ + 2.95f, 3.6f) * 100.f + FMath::Sin(MenuTime * 0.12f) * 5.f);
		const FVector Look = FVector((P.X - F.X * 2.0f - R.X * 3.2f) * 100.f, (P.Y - F.Y * 2.0f - R.Y * 3.2f) * 100.f, (TerrainHeight(P.X, P.Y) + 0.24f + 1.75f) * 100.f);
		if (!bCamInit)
		{
			CamPos = Desired; CamLook = Look; CamFov = 46.f; bCamInit = true;
		}
		CamPos = FMath::VInterpTo(CamPos, Desired, Dt, 1.6f);
		CamLook = FMath::VInterpTo(CamLook, Look, Dt, 2.2f);
		CamFov = FMath::FInterpTo(CamFov, 46.f, Dt, 3.f);
		if (CameraActor)
		{
			CameraActor->SetActorLocationAndRotation(CamPos, (CamLook - CamPos).Rotation());
			CameraActor->GetCameraComponent()->SetFieldOfView(CamFov);
		}
	}

	// M5.2 DEF-02: while driving the mouse cursor is visible too, so the top-right HUD buttons (C · 视角 / Ⅱ 暂停) can be
	// clicked; menus, garage, pause and result keep their existing visible-cursor behaviour. Driven by State here so no
	// Start*/TogglePause path can leave it stale (cockpit right-drag look only reads the right mouse button + delta).
	if (PC)
	{
		const bool bWantCursor = (State != EShanhaiState::Playing);
		if (PC->bShowMouseCursor != bWantCursor)
		{
			PC->bShowMouseCursor = bWantCursor;
		}
	}

	// M5.2 DEF-04: the startup save-recovery notice stays on the main menu until the player leaves it (a slow first
	// frame or reading time must not hide an important "save restored / reset" message); all other toasts are unaffected.
	if (bKeepLoadNotice)
	{
		if (State == EShanhaiState::Menu)
		{
			ToastUntil = FMath::Max(ToastUntil, RealTime + 0.8);
		}
		else
		{
			bKeepLoadNotice = false;
		}
	}

	if (bWorldMode)
	{
		TickWorld(Dt); // M4: zone streaming (pre-build / unload) + visit / landmark / road / stop discovery
	}
	UpdateAudio(Dt);
	// M5 weather / time-of-day: drives sun/sky/fog/post + night lights + rain/wet road/windscreen/wipers from the career clock.
	// (The clock itself is advanced by career-company; this only reads Career.GameMinutes / WeatherSeed / WeatherMode.)
	{
		const int64 WMinutes = WeatherDebugMinutes >= 0 ? WeatherDebugMinutes : Career.GameMinutes;
		const int32 WMode = WeatherDebugMinutes >= 0 ? WeatherDebugMode : Career.WeatherMode;
		Weather.Init(this); // idempotent: binds the runtime to this GameMode (needed before the first Update)
		Weather.Update(Dt, WMinutes, Career.WeatherSeed, WMode, State == EShanhaiState::Menu, View == EShanhaiView::First, AutoScript != EAutoScript::None);
	}
	AutoSaveIfDue(Dt); // M5: 30 s rolling autosave into the active slot (interactive play only)
	UpdateGuide();     // M5: mirror Career.GuideMask -> Ui.GuideStep/GuideDoneMask/bGuideActive
	RefreshUi(Dt);
	Bench.Sample(); // M4.1: no-op unless a bench window is open; first call after Begin() only latches the clock
}

// =====================================================================================================================
//  ENVIRONMENT
// =====================================================================================================================
void AShanhaiGameMode::InitEnvironmentActors()
{
	UWorld* World = GetWorld();
	if (!World)
	{
		return;
	}
	// Camera
	CameraActor = World->SpawnActor<ACameraActor>(FVector(0, 0, 500), FRotator(0, 0, 0));
	if (CameraActor)
	{
		UCameraComponent* CC = CameraActor->GetCameraComponent();
		CC->bConstrainAspectRatio = false;
		CC->SetFieldOfView(80.f);
		CC->PostProcessBlendWeight = 0.f;
		if (PC) PC->SetViewTarget(CameraActor);
	}

	// Sun
	SunActor = World->SpawnActor<ADirectionalLight>(FVector(0, 0, 3000.f), FRotator(-9.f, 96.f, 0.f));
	if (SunActor)
	{
		UDirectionalLightComponent* D = Cast<UDirectionalLightComponent>(SunActor->GetLightComponent());
		if (D)
		{
			D->SetMobility(EComponentMobility::Movable);
			D->SetAtmosphereSunLight(true);
			D->SetIntensity(9.f);
			D->SetLightColor(FLinearColor(1.f, 0.74f, 0.50f));
			D->SetCastShadows(true);
			D->SetDynamicShadowDistanceMovableLight(16000.f);
			D->SetShadowAmount(1.f);
		}
	}

	// Sky atmosphere
	AtmoActor = World->SpawnActor<ASkyAtmosphere>(FVector::ZeroVector, FRotator::ZeroRotator);
	if (AtmoActor)
	{
		if (USkyAtmosphereComponent* Atmo = AtmoActor->GetComponent())
		{
			Atmo->SetMieScatteringScale(0.006f);
			Atmo->SetAerialPespectiveViewDistanceScale(1.4f);
		}
	}

	// Sky light (real-time capture)
	SkyActor = World->SpawnActor<ASkyLight>(FVector(0, 0, 2400.f), FRotator::ZeroRotator);
	if (SkyActor)
	{
		USkyLightComponent* SL = SkyActor->GetLightComponent();
		if (SL)
		{
			SL->SetMobility(EComponentMobility::Movable);
			SL->SetRealTimeCaptureEnabled(true);
			SL->SetIntensity(1.15f);
			SL->SetLightColor(FLinearColor(1.f, 0.96f, 0.90f));
			SL->bLowerHemisphereIsBlack = false;
			SL->SetLowerHemisphereColor(FLinearColor(0.16f, 0.12f, 0.085f));
		}
	}

	// Height fog
	FogActor = World->SpawnActor<AExponentialHeightFog>(FVector(0, 0, 0), FRotator::ZeroRotator);
	if (FogActor)
	{
		if (UExponentialHeightFogComponent* F = FogActor->GetComponent())
		{
			F->SetFogDensity(0.016f);
			F->SetFogHeightFalloff(0.08f);
			F->SetFogMaxOpacity(0.82f);
			F->SetStartDistance(2500.f);
			F->SetVolumetricFog(false);
			F->SetFogInscatteringColor(FLinearColor(1.0f, 0.62f, 0.42f));
			F->SetDirectionalInscatteringColor(FLinearColor(1.0f, 0.66f, 0.36f));
			F->SetDirectionalInscatteringExponent(8.f);
			F->SetDirectionalInscatteringStartDistance(3000.f);
		}
	}

	// Post process (unbound)
	PostActor = World->SpawnActor<APostProcessVolume>(FVector::ZeroVector, FRotator::ZeroRotator);
	if (PostActor)
	{
		PostActor->bUnbound = true;
		PostActor->BlendWeight = 1.f;
		FPostProcessSettings& S = PostActor->Settings;
		S.bOverride_BloomIntensity = true; S.BloomIntensity = 0.42f;
		S.bOverride_VignetteIntensity = true; S.VignetteIntensity = 0.42f;
		S.bOverride_AutoExposureBias = true; S.AutoExposureBias = 0.25f;
		S.bOverride_AutoExposureMinBrightness = true; S.AutoExposureMinBrightness = -1.5f;
		S.bOverride_AutoExposureMaxBrightness = true; S.AutoExposureMaxBrightness = 3.5f;
		S.bOverride_MotionBlurAmount = true; S.MotionBlurAmount = 0.f;
		S.bOverride_FilmGrainIntensity = true; S.FilmGrainIntensity = 0.12f;
		S.bOverride_SceneFringeIntensity = true; S.SceneFringeIntensity = 0.15f;
	}
}

void AShanhaiGameMode::ApplyMood(EShanhaiMode Mood)
{
	(void)Mood;
	Mood = EShanhaiMode::Truck; // truck-only: the legacy canal afternoon mood is gone; world weather/time presets layer on top
	if (!SunActor || !FogActor || !PostActor || !SkyActor)
	{
		return;
	}
	UDirectionalLightComponent* D = Cast<UDirectionalLightComponent>(SunActor->GetLightComponent());
	UExponentialHeightFogComponent* F = FogActor->GetComponent();
	USkyLightComponent* SL = SkyActor->GetLightComponent();
	FPostProcessSettings& S = PostActor->Settings;
	if (Mood == EShanhaiMode::Truck)
	{
		// Golden hour: low sun ahead of the truck, long warm shadows, amber haze.
		SunActor->SetActorRotation(FRotator(-9.5f, 96.f, 0.f));
		if (D) { D->SetIntensity(11.0f); D->SetLightColor(FLinearColor(1.0f, 0.72f, 0.47f)); }
		if (SL) { SL->SetIntensity(2.1f); SL->SetLightColor(FLinearColor(1.0f, 0.88f, 0.78f)); SL->SetLowerHemisphereColor(FLinearColor(0.24f, 0.17f, 0.12f)); }
		if (F)
		{
			F->SetFogDensity(0.0036f); F->SetFogHeightFalloff(0.07f); F->SetFogMaxOpacity(0.78f); F->SetStartDistance(1800.f);
			F->SetFogInscatteringColor(FLinearColor(0.78f, 0.48f, 0.32f));
			F->SetDirectionalInscatteringColor(FLinearColor(1.0f, 0.58f, 0.28f));
			F->SetDirectionalInscatteringExponent(8.f);
			F->SetDirectionalInscatteringStartDistance(3000.f);
		}
		S.AutoExposureBias = 0.75f;
		S.BloomIntensity = 0.55f;
		S.VignetteIntensity = 0.46f;
		S.FilmGrainIntensity = 0.12f;
		S.AutoExposureMinBrightness = 2.0f;
		S.AutoExposureMaxBrightness = 7.0f;
	}
	else
	{
		// Bright Jiangnan afternoon: high soft sun from the port bow, light cool haze.
		SunActor->SetActorRotation(FRotator(-38.f, -122.f, 0.f));
		if (D) { D->SetIntensity(12.0f); D->SetLightColor(FLinearColor(1.0f, 0.94f, 0.84f)); }
		if (SL) { SL->SetIntensity(2.4f); SL->SetLightColor(FLinearColor(0.88f, 0.94f, 1.0f)); SL->SetLowerHemisphereColor(FLinearColor(0.22f, 0.24f, 0.21f)); }
		if (F)
		{
			F->SetFogDensity(0.0028f); F->SetFogHeightFalloff(0.06f); F->SetFogMaxOpacity(0.70f); F->SetStartDistance(2500.f);
			F->SetFogInscatteringColor(FLinearColor(0.62f, 0.72f, 0.80f));
			F->SetDirectionalInscatteringColor(FLinearColor(1.0f, 0.86f, 0.66f));
			F->SetDirectionalInscatteringExponent(10.f);
			F->SetDirectionalInscatteringStartDistance(3000.f);
		}
		S.AutoExposureBias = 0.35f;
		S.BloomIntensity = 0.32f;
		S.VignetteIntensity = 0.34f;
		S.FilmGrainIntensity = 0.09f;
		S.AutoExposureMinBrightness = 2.5f;
		S.AutoExposureMaxBrightness = 7.5f;
	}
	if (Career.Weather != 0)
	{
		ApplyWeather(Career.Weather, Mood);
	}
}

// M2.1: weather / time-of-day presets layered over the base mood. 0 keeps the legacy look (truck golden hour, canal afternoon).
void AShanhaiGameMode::ApplyWeather(int32 InWeather, EShanhaiMode Mood)
{
	if (!SunActor || !FogActor || !PostActor || !SkyActor || InWeather <= 0)
	{
		return;
	}
	UDirectionalLightComponent* D = Cast<UDirectionalLightComponent>(SunActor->GetLightComponent());
	UExponentialHeightFogComponent* F = FogActor->GetComponent();
	USkyLightComponent* SL = SkyActor->GetLightComponent();
	FPostProcessSettings& S = PostActor->Settings;
	if (InWeather == 1)
	{
		// NOON: high hard sun, crisp valley, cool clear sky.
		SunActor->SetActorRotation(FRotator(-58.f, 38.f, 0.f));
		if (D) { D->SetIntensity(15.0f); D->SetLightColor(FLinearColor(1.0f, 0.97f, 0.90f)); }
		if (SL) { SL->SetIntensity(3.0f); SL->SetLightColor(FLinearColor(0.90f, 0.95f, 1.0f)); SL->SetLowerHemisphereColor(FLinearColor(0.24f, 0.25f, 0.23f)); }
		if (F)
		{
			F->SetFogDensity(0.0013f); F->SetFogHeightFalloff(0.05f); F->SetFogMaxOpacity(0.46f); F->SetStartDistance(3400.f);
			F->SetFogInscatteringColor(FLinearColor(0.72f, 0.82f, 0.92f));
			F->SetDirectionalInscatteringColor(FLinearColor(0.98f, 0.95f, 0.84f));
			F->SetDirectionalInscatteringExponent(12.f);
			F->SetDirectionalInscatteringStartDistance(3000.f);
		}
		S.AutoExposureBias = 0.15f; S.BloomIntensity = 0.24f; S.VignetteIntensity = 0.30f; S.FilmGrainIntensity = 0.05f;
		S.AutoExposureMinBrightness = 2.6f; S.AutoExposureMaxBrightness = 8.0f;
	}
	else if (InWeather == 2)
	{
		// OVERCAST RAIN: dense cold mist, flat grey light, low contrast, heavier vignette/grain.
		SunActor->SetActorRotation(FRotator(-34.f, 72.f, 0.f));
		if (D) { D->SetIntensity(2.0f); D->SetLightColor(FLinearColor(0.70f, 0.77f, 0.86f)); }
		if (SL) { SL->SetIntensity(3.1f); SL->SetLightColor(FLinearColor(0.62f, 0.70f, 0.82f)); SL->SetLowerHemisphereColor(FLinearColor(0.14f, 0.16f, 0.19f)); }
		if (F)
		{
			F->SetFogDensity(0.018f); F->SetFogHeightFalloff(0.040f); F->SetFogMaxOpacity(0.90f); F->SetStartDistance(700.f);
			F->SetFogInscatteringColor(FLinearColor(0.42f, 0.48f, 0.55f));
			F->SetDirectionalInscatteringColor(FLinearColor(0.48f, 0.53f, 0.60f));
			F->SetDirectionalInscatteringExponent(6.f);
			F->SetDirectionalInscatteringStartDistance(2500.f);
		}
		S.AutoExposureBias = 0.85f; S.BloomIntensity = 0.34f; S.VignetteIntensity = 0.54f; S.FilmGrainIntensity = 0.24f;
		S.AutoExposureMinBrightness = 2.2f; S.AutoExposureMaxBrightness = 6.2f;
	}
	else if (InWeather == 3)
	{
		// NIGHT: blue moon light, deep blue fog, warm interior/mirror contrast, moody exposure.
		SunActor->SetActorRotation(FRotator(-21.f, 152.f, 0.f));
		if (D) { D->SetIntensity(2.6f); D->SetLightColor(FLinearColor(0.62f, 0.72f, 1.0f)); }
		if (SL) { SL->SetIntensity(3.9f); SL->SetLightColor(FLinearColor(0.46f, 0.58f, 0.94f)); SL->SetLowerHemisphereColor(FLinearColor(0.12f, 0.14f, 0.22f)); }
		if (F)
		{
			F->SetFogDensity(0.0040f); F->SetFogHeightFalloff(0.055f); F->SetFogMaxOpacity(0.56f); F->SetStartDistance(1900.f);
			F->SetFogInscatteringColor(FLinearColor(0.075f, 0.105f, 0.19f));
			F->SetDirectionalInscatteringColor(FLinearColor(0.26f, 0.34f, 0.58f));
			F->SetDirectionalInscatteringExponent(10.f);
			F->SetDirectionalInscatteringStartDistance(2600.f);
		}
		S.AutoExposureBias = 1.2f; S.BloomIntensity = 0.90f; S.VignetteIntensity = 0.48f; S.FilmGrainIntensity = 0.16f;
		S.AutoExposureMinBrightness = 2.2f; S.AutoExposureMaxBrightness = 7.0f;
	}
}

void AShanhaiGameMode::CycleWeather()
{
	if (bWorldMode)
	{
		CycleWorldWeather();
		if (!bAutoQuit && SndClick) UGameplayStatics::PlaySound2D(this, SndClick, 0.36f * MasterVolume, 1.08f);
		return;
	}
	Career.Weather = (Career.Weather + 1) % 4;
	SaveCareer(TEXT("weather")); // M5.2 DEF-04: toasts on failure
	ApplyMood(Mode);
	if (!bAutoQuit && SndClick) UGameplayStatics::PlaySound2D(this, SndClick, 0.36f * MasterVolume, 1.08f);
	ShowToast(FString::Printf(TEXT("时段 · %s"), ShanhaiCareer::WeatherName(Career.Weather)), ShanhaiCareer::WeatherDesc(Career.Weather), Amber, 2.8f);
	UE_LOG(LogTemp, Display, TEXT("[Shanhai] Weather -> %d"), Career.Weather);
}

// =====================================================================================================================
//  COMPONENT HELPERS
// =====================================================================================================================
void AShanhaiGameMode::ClearStage()
{
	for (UActorComponent* C : StageComps)
	{
		if (C)
		{
			C->DestroyComponent();
		}
	}
	StageComps.Reset();
	TruckRoot = nullptr; TruckExtGroup = nullptr; TruckIntGroup = nullptr; TrailerRoot = nullptr; CabSteerPivot = nullptr;
	CabLight = nullptr;
	TruckWheels.Reset(); TrailerWheels.Reset(); TrailerRoots.Reset(); TrailerGradeSmoothed = 0.f;
	// The physical mirror assembly is parented to the current TruckRoot (and its live-glass captures to the stage),
	// so rebuild it with the new cab after a city/menu stage swap.
	if (MirrorPods)
	{
		MirrorPods->DestroyComponent();
		MirrorPods = nullptr;
	}
	for (int32 i = 0; i < 2; ++i)
	{
		if (MirrorCap[i])
		{
			MirrorCap[i]->DestroyComponent();
			MirrorCap[i] = nullptr;
		}
		MirrorRT[i] = nullptr;
		MirrorMID[i] = nullptr;
	}
	bCockpitBuilt = false;
	TrafficRoot = nullptr; TrafficCars.Reset(); TrafficComps.Reset();
}

USceneComponent* AShanhaiGameMode::MakeGroup(const FString& Name, USceneComponent* Parent, const FTransform& Rel)
{
	USceneComponent* C = NewObject<USceneComponent>(Stage, *Name);
	C->SetMobility(EComponentMobility::Movable);
	C->SetupAttachment(Parent ? Parent : StageRoot.Get());
	C->RegisterComponent();
	C->SetRelativeTransform(Rel);
	StageComps.Add(C);
	return C;
}

USceneComponent* AShanhaiGameMode::MakePivot(const FString& Name, USceneComponent* Parent, const FTransform& Rel)
{
	return MakeGroup(Name, Parent, Rel);
}

UStaticMeshComponent* AShanhaiGameMode::MakeMeshComp(const FString& Group, const FString& MeshPart, USceneComponent* Parent, const FTransform& Rel, bool bShadow)
{
	UStaticMesh* Mesh = ShanhaiAssets::FindMesh(Group, MeshPart);
	if (!Mesh)
	{
		return nullptr;
	}
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(Stage);
	C->SetMobility(EComponentMobility::Movable);
	C->SetStaticMesh(Mesh);
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->SetGenerateOverlapEvents(false);
	C->SetCastShadow(bShadow);
	C->bCastDynamicShadow = bShadow;
	C->SetupAttachment(Parent ? Parent : StageRoot.Get());
	C->RegisterComponent();
	C->SetRelativeTransform(Rel);
	StageComps.Add(C);
	return C;
}

void AShanhaiGameMode::AddGroupTo(const FString& Group, USceneComponent* Parent, TArray<UStaticMeshComponent*>* OutComps, bool bShadow, const TArray<FString>& SkipParts)
{
	for (const FString& Path : ShanhaiAssets::GetMeshPaths(Group))
	{
		const FString ObjName = FPackageName::ObjectPathToObjectName(Path);
		bool bSkip = false;
		for (const FString& Skip : SkipParts)
		{
			if (ObjName.Contains(Skip, ESearchCase::IgnoreCase)) { bSkip = true; break; }
		}
		if (bSkip)
		{
			continue;
		}
		UStaticMesh* Mesh = ShanhaiAssets::LoadMeshByPath(Path);
		if (!Mesh)
		{
			continue;
		}
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(Stage);
		C->SetMobility(EComponentMobility::Movable);
		C->SetStaticMesh(Mesh);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetGenerateOverlapEvents(false);
		C->SetCastShadow(bShadow);
		C->bCastDynamicShadow = bShadow;
		C->SetupAttachment(Parent ? Parent : StageRoot.Get());
		C->RegisterComponent();
		C->SetRelativeTransform(FTransform::Identity);
		StageComps.Add(C);
		if (OutComps)
		{
			OutComps->Add(C);
		}
	}
}

UProceduralMeshComponent* AShanhaiGameMode::MakeProc(const FString& Name, USceneComponent* Parent)
{
	UProceduralMeshComponent* C = NewObject<UProceduralMeshComponent>(Stage, *Name);
	C->SetMobility(EComponentMobility::Movable);
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->SetGenerateOverlapEvents(false);
	C->bUseComplexAsSimpleCollision = false;
	C->SetCastShadow(true);
	C->SetupAttachment(Parent ? Parent : StageRoot.Get());
	C->RegisterComponent();
	StageComps.Add(C);
	return C;
}

UInstancedStaticMeshComponent* AShanhaiGameMode::MakeHism(const FString& Name, const FString& Group, const FString& MeshPart, bool bShadow)
{
	UStaticMesh* Mesh = ShanhaiAssets::FindMesh(Group, MeshPart);
	if (!Mesh)
	{
		return nullptr;
	}
	UHierarchicalInstancedStaticMeshComponent* C = NewObject<UHierarchicalInstancedStaticMeshComponent>(Stage, *Name);
	C->SetMobility(EComponentMobility::Movable);
	C->SetStaticMesh(Mesh);
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->SetGenerateOverlapEvents(false);
	C->SetCastShadow(bShadow);
	C->bCastDynamicShadow = bShadow;
	C->bAffectDistanceFieldLighting = false;
	C->SetReceivesDecals(false);
	C->SetupAttachment(StageRoot);
	C->RegisterComponent();
	StageComps.Add(C);
	return C;
}

void AShanhaiGameMode::AddWheelRig(const FString& Group, const FString& MeshPart, USceneComponent* Parent, const FVector& Hub, float Radius, bool bSteer, TArray<FPivotRig>& RigList)
{
	USceneComponent* Pivot = MakePivot(MeshPart + TEXT("_pivot"), Parent, FTransform(Hub));
	UStaticMeshComponent* Comp = MakeMeshComp(Group, MeshPart, Pivot, FTransform(-Hub), true);
	if (Comp && Pivot)
	{
		FPivotRig Rig;
		Rig.Pivot = Pivot;
		Rig.Radius = Radius;
		Rig.bSteer = bSteer;
		RigList.Add(Rig);
	}
}

USceneComponent* AShanhaiGameMode::AddPivotRig(const FString& Group, const FString& MeshPart, USceneComponent* Parent, const FVector& Hub)
{
	USceneComponent* Pivot = MakePivot(MeshPart + TEXT("_pivot"), Parent, FTransform(Hub));
	MakeMeshComp(Group, MeshPart, Pivot, FTransform(-Hub), true);
	return Pivot;
}

// =====================================================================================================================
//  STATE TRANSITIONS
// =====================================================================================================================
void AShanhaiGameMode::EnterMenu(EShanhaiMode Backdrop)
{
	// M4 truck-only: every return to the menu goes to the city-select world menu (the legacy truck/canal menu was retired).
	(void)Backdrop;
	EnterWorldMenu();
}

void AShanhaiGameMode::RestartMode()
{
	if (State == EShanhaiState::Result || State == EShanhaiState::Paused)
	{
		const FString Id = Career.ActiveContract.IsEmpty() ? FString(TEXT("mtn_cold")) : Career.ActiveContract;
		FShanhaiContractDef Def;
		if (ShanhaiMarket::ResolveContract(Career, Id, Def)) { StartContract(Id); }
		else { EnterMarket(0); } // dynamic/own/company offers are consumed on completion -> go pick the next one
	}
}

// M1.2: garage hub — RETIRED in M5. All garage / fleet / finance / ledger functions now live in the "联运公司" page.
void AShanhaiGameMode::EnterGarage()
{
	EnterCompany(0);
}

// M1.5 / M1.6: ledger overlay — RETIRED in M5 (the ledger is Company tab 5).
void AShanhaiGameMode::OpenLedger()
{
	EnterCompany(5);
}

void AShanhaiGameMode::CloseLedger()
{
	EnterCompany(0);
}

// M2.4: legacy route-network map overlay — RETIRED in M5 (old R key removed; world navigation / atlas replaces it).
void AShanhaiGameMode::OpenMap()
{
	ShowToast(TEXT("旧路线图已下线"), TEXT("请在世界菜单/联运公司页进入探索或使用新导航"), Amber, 2.2f);
}

void AShanhaiGameMode::CloseMap()
{
	EnterCompany(0);
}

void AShanhaiGameMode::CycleCompanyName()
{
	static const TCHAR* Names[3] = { TEXT("山海联运"), TEXT("云岭冷链"), TEXT("海港急送") };
	int32 Next = 0;
	for (int32 i = 0; i < 3; ++i) { if (Career.CompanyName == Names[i]) { Next = (i + 1) % 3; break; } }
	Career.CompanyName = Names[Next];
	SaveCareer(TEXT("company_name")); // M5.2 DEF-04
	if (!bAutoQuit && SndClick) UGameplayStatics::PlaySound2D(this, SndClick, 0.36f * MasterVolume, 1.02f);
	UE_LOG(LogTemp, Display, TEXT("[Shanhai] Company -> %s"), *Career.CompanyName);
}

void AShanhaiGameMode::CycleBrand()
{
	Career.Brand = (Career.Brand + 1) % 3;
	SaveCareer(TEXT("brand")); // M5.2 DEF-04
	if (!bAutoQuit && SndClick) UGameplayStatics::PlaySound2D(this, SndClick, 0.36f * MasterVolume, 1.18f);
	UE_LOG(LogTemp, Display, TEXT("[Shanhai] Company brand -> %s (%d)"), ShanhaiCareer::BrandName(Career.Brand), Career.Brand);
}

// M1.3 / M4: launch a contract from the board (or restart the active one). The resolved M4 def drives the world zone
// routing and the 1-3 stop E loading state machine; legacy contracts (if resolved) run in 重庆主城.
void AShanhaiGameMode::StartContract(const FString& Id)
{
	FShanhaiContractDef M4Def;
	const bool bM4 = ShanhaiMarket::ResolveContract(Career, Id, M4Def);
	const FShanhaiContractDef* D = bM4 ? &M4Def : ShanhaiCareer::FindContract(Id);
	if (!D)
	{
		ShowToast(TEXT("合同不可用"), TEXT("该合同已下架或不存在"), Amber, 2.4f);
		return;
	}
	FString Why;
	if (!ShanhaiCareer::CanTakeContract(Career, *D, &Why))
	{
		ShowToast(TEXT("暂不可接单"), Why, Amber, 2.4f);
		if (SndClick) UGameplayStatics::PlaySound2D(this, SndClick, 0.30f * MasterVolume, 0.78f);
		return;
	}
	// M5: a company-pool order is reserved for the player so drivers cannot take it; a previous unfinished company order is released.
	if (ActiveContractDef.bCompanyOrder && ActiveContractDef.Id != Id && State == EShanhaiState::Playing)
	{
		ShanhaiCompany::ReleaseOrderForPlayer(Career, ActiveContractDef.Id);
	}
	if (D->bCompanyOrder)
	{
		const FCompanyOrder* Existing = ShanhaiCompany::FindOrder(Career, Id);
		const bool bAlreadyMine = Existing && Existing->Status == 2;
		if (!bAlreadyMine && !ShanhaiCompany::ReserveOrderForPlayer(Career, Id))
		{
			ShowToast(TEXT("公司运单不可接"), TEXT("该运单已被司机接走或已过期"), Amber, 2.4f);
			return;
		}
	}
	if (bM4 && D->CityId == TEXT("corridor") && !D->FromCity.IsEmpty() && D->FromCity != D->ToCity) { EnterWorldJourney(D->FromCity, D->ToCity); }
	else if (bM4 && D->CityId != TEXT("corridor")) { EnterWorldCity(D->CityId); }
	else if (bM4) { EnterWorldCity(D->FromCity.IsEmpty() ? FString(TEXT("chongqing")) : D->FromCity); }
	else { EnterWorldCity(TEXT("chongqing")); } // legacy contracts -> deterministic 重庆主城 world session
	Career.ActiveContract = Id;
	BeginMultiStop(*D);
	ShanhaiCompany::ClearResume(Career);
	SaveResumeSnapshot(); // M5: a freshly accepted contract is immediately resumable (start position / stop 0 / full cargo)
	Career.GuideMask |= 2; UpdateGuide(); // 公司起步 ② 接首单
	ShowToast(TEXT("已接单 · ") + D->Title, bM4 ? FString::Printf(TEXT("%s  ·  %d 站  ·  %s → %s  ·  低速停靠按 E 装卸"), *D->Cargo, D->Stops.Num(), *D->Origin, *D->Dest) : FString::Printf(TEXT("%s  ·  %s → %s"), *D->Cargo, *D->Origin, *D->Dest), Amber, 3.6f);
	SaveCareer(TEXT("start_contract"));
}

// M1.4 legacy investments — RETIRED in M5 (single economy: fleet / trailers / tech upgrades live in the Company page).
void AShanhaiGameMode::BuyInvestment(int32 Kind)
{
	(void)Kind;
	ShowToast(TEXT("旧投资入口已下线"), TEXT("购车/挂车/车库/司机/技术升级请到「联运公司」页操作"), Amber, 2.6f);
}

void AShanhaiGameMode::TogglePause()
{
	if (State == EShanhaiState::Playing)
	{
		PausedFrom = State;
		State = EShanhaiState::Paused;
		if (PC) PC->bShowMouseCursor = true;
		// M5: pausing autosaves the in-progress contract snapshot + career (resume after restart).
		if (AutoScript == EAutoScript::None) { SaveResumeSnapshot(); SaveCareer(TEXT("pause")); }
	}
	else if (State == EShanhaiState::Paused)
	{
		State = EShanhaiState::Playing;
		if (PC) PC->bShowMouseCursor = true; // M5.2 DEF-02: HUD buttons stay clickable after resuming
	}
}

void AShanhaiGameMode::ToggleView()
{
	CycleView();
}

// M5.2 DEF-01: F toggles cruise for the active vehicle. Truck: TickTruck's cruise branch holds ~14 m/s (50 km/h);
// Canal: TickCanal's cruise branch holds ~5.4 m/s (19 km/h). Pedals cancel automatically inside the tick (truck:
// W/S/Space; canal: W/S); pressing F again cancels manually. Engagement needs a minimum speed so a parked vehicle
// cannot creep away on its own. Auto scripts never call ReadInput, so they never reach this function.
void AShanhaiGameMode::ToggleCruise()
{
	if (State != EShanhaiState::Playing)
	{
		return;
	}
	bool bOn = false;
	if (!Truck.bCruise && Truck.Speed <= 4.f)
	{
		ShowToast(TEXT("车速过低 · 无法开启巡航"), TEXT("先加速到 15 km/h 以上，再按 F 开启自动巡航"), Amber, 2.2f);
		if (SndClick) UGameplayStatics::PlaySound2D(this, SndClick, 0.30f * MasterVolume, 0.76f);
		return;
	}
	Truck.bCruise = !Truck.bCruise;
	bOn = Truck.bCruise;
	if (bOn)
	{
		ShowToast(TEXT("自动巡航 已开启"), TEXT("保持约 50 km/h  ·  W 油门 / S 刹车 / Space 手刹 或再按 F 取消"), Amber, 2.4f);
	}
	else
	{
		ShowToast(TEXT("自动巡航 已取消"), TEXT("已交还油门控制"), Amber, 1.8f);
	}
	UE_LOG(LogTemp, Display, TEXT("[Shanhai] Cruise %s mode=Truck speed=%.2f minSpeed=4.00"), bOn ? TEXT("ON") : TEXT("OFF"), Truck.Speed);
	if (SndClick) UGameplayStatics::PlaySound2D(this, SndClick, 0.40f * MasterVolume, bOn ? 1.12f : 0.92f);
}

void AShanhaiGameMode::CycleView()
{
	if (State != EShanhaiState::Playing)
	{
		return;
	}
	View = (View == EShanhaiView::Chase) ? EShanhaiView::Close : (View == EShanhaiView::Close) ? EShanhaiView::First : EShanhaiView::Chase;
	bCamInit = false;
	if (TruckExtGroup) TruckExtGroup->SetVisibility(View != EShanhaiView::First, true);
	if (TrailerRoot) TrailerRoot->SetVisibility(View != EShanhaiView::First, true);
	if (TruckIntGroup) TruckIntGroup->SetVisibility(View == EShanhaiView::First, true);
	if (bSeatMenu && View != EShanhaiView::First)
	{
		bSeatMenu = false;
		SaveCockpitSettings();
	}
	const TCHAR* VName = (View == EShanhaiView::Chase) ? TEXT("第三人称 · 追尾") : (View == EShanhaiView::Close) ? TEXT("第三人称 · 侧后近景") : TEXT("第一人称 · 驾驶室");
	ShowToast(VName, TEXT(""), Amber, 1.5f);
}

void AShanhaiGameMode::FinishRun()
{
	if (State != EShanhaiState::Playing)
	{
		return;
	}
	State = EShanhaiState::Result;
	bSeatMenu = false;
	if (PC) PC->bShowMouseCursor = true;
	if (SndChime) UGameplayStatics::PlaySound2D(this, SndChime, 0.85f * MasterVolume, 1.0f);

	// ---- M3 cargo：本程数值（统一在此取，mode 分支与 ApplyRun/日志共用同一份）----
	// M4 truck-only: the 6x4 tractor is the only vehicle (canal / boat run removed).
	const bool bCanalRun = false;
	const int32 RunHits = Truck.Hits;
	const float RunElapsed = Truck.Elapsed;
	const float RunFuel = Truck.Fuel;
	const float RunCond = Truck.Condition;
	const float RunCargo = Truck.CargoIntegrity;
	const float RunOver = Truck.OverspeedTime;
	const int32 CargoPct = ShanhaiCargo::PctOf(RunCargo);
	const int32 CargoGrade = ShanhaiCargo::GradeOfPct(CargoPct);
	const FString CargoStat = FString::Printf(TEXT("%d%% · %s"), CargoPct, ShanhaiCargo::GradeName(CargoGrade));
	const int32 FinalGrade = FMath::Max((RunHits == 0) ? 0 : (RunHits <= 2 ? 1 : 2), CargoGrade);
	Grade = (FinalGrade == 0) ? FString(TEXT("S")) : (FinalGrade == 1 ? FString(TEXT("A")) : FString(TEXT("B")));
	// M3.5: contracts appended at index >= 8 carry their own title / origin / dest copy on the HUD + result page; the original
	// 8 (indices 0..7) keep their legacy hard-coded strings byte-identical.
	FShanhaiContractDef M4ActiveDef;
	const bool bM4Active = ShanhaiMarket::ResolveContract(Career, Career.ActiveContract, M4ActiveDef);
	const FShanhaiContractDef* ActiveDef = bM4Active ? &M4ActiveDef : ShanhaiCareer::FindContract(Career.ActiveContract);
	int32 ActiveIdx = INDEX_NONE;
	{
		const TArray<FShanhaiContractDef>& AllDefs = ShanhaiCareer::Contracts();
		for (int32 i = 0; i < AllDefs.Num(); ++i) { if (AllDefs[i].Id == Career.ActiveContract) { ActiveIdx = i; break; } }
	}
	const bool bExpandedContract = ActiveIdx >= 8;

	if (Mode == EShanhaiMode::Truck)
	{
		ResultTitle = (CargoGrade == 2) ? FString(TEXT("货损抵达"))
			: (CargoGrade == 1 ? FString(TEXT("微损抵达"))
			: (RunHits == 0 ? FString(TEXT("丝滑抵达")) : (RunHits <= 2 ? FString(TEXT("稳稳抵达")) : FString(TEXT("平安抵达")))));
		// M3.4: the two newest contracts carry their own name on the settlement page (older strings stay byte-identical for docs/QA)
		ResultSub = (bExpandedContract && ActiveDef)
			? FString::Printf(TEXT("%s  ·  %s 已签收"), *ActiveDef->Title, *ActiveDef->Dest)
			: (bCityScene
			? (Career.ActiveContract == TEXT("city_night") ? FString(TEXT("山海城配 · 午夜鲜食  ·  滨江生鲜门店 已签收")) : FString(TEXT("山海城配 SH-CT  ·  滨江生鲜门店 已签收")))
			: (bCoastalScene ? FString(TEXT("海岸专线 SH-C1  ·  云岭配送中心 已签收"))
			: (bHighwayScene ? (Career.ActiveContract == TEXT("hw_med") ? FString(TEXT("高速医送 · 恒温急件  ·  云岭配送中心 已签收")) : FString(TEXT("山海高速 SH-EX  ·  云岭配送中心 已签收")))
			: FString(TEXT("冷链专线 SH-0427  ·  云岭配送中心 已签收")))));
		Reward = 1680 + (RunHits == 0 ? 420 : (RunHits <= 2 ? 180 : 0)); // 旧展示值；随后被 Out.Reward 覆盖（保持原样）
		Money += Reward;
		TruckRuns++;
		BestTruck = (BestTruck <= 0.f) ? Truck.Elapsed : FMath::Min(BestTruck, Truck.Elapsed);
		ResultStats = {
			FString::Printf(TEXT("用时|%02d:%02d"), (int32)RunElapsed / 60, ((int32)RunElapsed) % 60),
			FString::Printf(TEXT("剐蹭次数|%d 次"), RunHits),
			FString::Printf(TEXT("车况|%d%%"), FMath::RoundToInt(Truck.Condition * 100.f)),
			FString::Printf(TEXT("燃油|%d%%"), FMath::RoundToInt(Truck.Fuel * 100.f)),
			FString::Printf(TEXT("货物|%s"), *CargoStat)
		};
	}
	// -------- career layer (M1): rewards, XP/level, records, achievements, drivers passive income, save --------
	if (bWorldMode)
	{
		// M4 world: settlement copy comes from the active zone / journey rather than the legacy scene names.
		const FShanhaiCityRecipe* CurC = WorldCityAt(Truck.S);
		const FShanhaiCorridorRecipe* CurK = WorldCorridorAt(Truck.S);
		const FShanhaiCityRecipe* DestC = ShanhaiWorld::FindCity(WorldRt.DestCityId);
		const FShanhaiWorldPoi* Dp = nullptr;
		for (const FShanhaiWorldPoi& P : WorldRt.Pois) { if (FMath::Abs(P.CompS - Truck.DropS) < 0.5f) { Dp = &P; break; } }
		const FString Where = CurC ? (CurC->Name + TEXT(" · ") + (CurC->Districts.Num() > 0 ? CurC->Districts.Last().Name : CurC->Tagline)) : (CurK ? CurK->Name : FString(TEXT("城际走廊")));
		ResultTitle = (CargoGrade == 2) ? FString(TEXT("货损抵达")) : (CargoGrade == 1 ? FString(TEXT("微损抵达")) : (RunHits == 0 ? FString(TEXT("丝滑抵达")) : (RunHits <= 2 ? FString(TEXT("稳稳抵达")) : FString(TEXT("平安抵达")))));
		ResultSub = FString::Printf(TEXT("%s  ·  %s 已签收"), *Where, Dp ? *Dp->Name : (DestC ? *DestC->Name : TEXT("目的地")));
		(void)RunCond;
	}
	{
		const bool bHw = false; // world sessions settle as truck runs (corridor / city distinction comes from the M4 contract def)
		const ShanhaiCareer::FRunOutcome Out = ShanhaiCareer::ApplyRun(Career, Career.ActiveContract, bCanalRun, bHw, RunHits, RunElapsed, RunFuel, RunCond, RunCargo);
		// M3.5: snapshot the three-star result for the result page (mirrored into Ui.* by RefreshUi).
		LastStars = Out.Stars;
		LastStarOK[0] = Out.bStarCargo; LastStarOK[1] = Out.bStarTime; LastStarOK[2] = Out.bStarClean;
		LastStarLabels[0] = TEXT("完好");
		LastStarLabels[1] = (ActiveDef && ActiveDef->TimeLimit > 0.f) ? FString(TEXT("时效")) : FString(TEXT("平稳"));
		LastStarLabels[2] = TEXT("洁净");
		// M3.2: human-readable breakdown for the result page (base + clean + garage + weather + time; drivers shown separately).
		{
			FString Note = FString::Printf(TEXT("本程 ¥%d = %d 基础 + %d 洁净"), Out.Reward, Out.BaseReward, Out.CleanBonus);
			if (Out.GarageBonus > 0) Note += FString::Printf(TEXT(" + %d 车库"), Out.GarageBonus);
			if (Out.WeatherBonus > 0) Note += FString::Printf(TEXT(" + %d 天气"), Out.WeatherBonus);
			if (Out.TimeBonus > 0) Note += FString::Printf(TEXT(" + %d 时效"), Out.TimeBonus);
			if (Out.EcoBonus > 0) Note += FString::Printf(TEXT(" + %d 节能"), Out.EcoBonus);
			if (Out.StreakBonus > 0) Note += FString::Printf(TEXT(" + %d 连洁(%d连)"), Out.StreakBonus, Out.CleanStreak);
			if (Out.StopBonus > 0) Note += FString::Printf(TEXT(" + %d 多站"), Out.StopBonus);
			if (Out.SpecialBonus > 0) Note += FString::Printf(TEXT(" + %d %s"), Out.SpecialBonus, Out.bDaily ? TEXT("每日") : TEXT("招牌"));
			if (Out.DailyClearBonus > 0) Note += FString::Printf(TEXT(" + %d 每日全清(连签%d)"), Out.DailyClearBonus, Out.DailyStreak);
			if (Out.LongHaulBonus > 0) Note += FString::Printf(TEXT(" + %d 长途"), Out.LongHaulBonus);
			if (Out.CargoPenalty > 0) Note += FString::Printf(TEXT(" − %d 货损"), Out.CargoPenalty);
			if (Out.DriverIncome > 0) Note += FString::Printf(TEXT("  ·  司机 +%d"), Out.DriverIncome);
			{
				const FShanhaiContractDef* TimeDef = ActiveDef;
				if (!Out.bTimeMet && Out.TimeBonus == 0 && TimeDef && TimeDef->TimeLimit > 0.f) Note += TEXT("  ·  超时未获时效奖");
			}
			Ui.LastRewardNote = Note;
		}
		Reward = Out.Reward;
		Money = Career.Money;
		// M4 result line: city / stops / multi-stop bonus / daily & clear bonus / long-haul / loan interest / reputation / drivers
		if (!Out.CityId.IsEmpty())
		{
			FString M4 = FString::Printf(TEXT("%s  ·  站点 %d/%d"), *ShanhaiGameplayUi::CityLabel(Out.CityId), Out.StopsTotal, Out.StopsTotal);
			if (Out.StopBonus > 0) M4 += FString::Printf(TEXT("  ·  多站 +¥%d"), Out.StopBonus);
			if (Out.SpecialBonus > 0) M4 += FString::Printf(TEXT("  ·  %s +¥%d"), Out.bDaily ? TEXT("每日") : TEXT("招牌"), Out.SpecialBonus);
			if (Out.DailyClearBonus > 0) M4 += FString::Printf(TEXT("  ·  每日全清 +¥%d · 连签 %d 天"), Out.DailyClearBonus, Out.DailyStreak);
			if (Out.LongHaulBonus > 0) M4 += FString::Printf(TEXT("  ·  长途 +¥%d"), Out.LongHaulBonus);
			if (Out.LoanInterest > 0) M4 += FString::Printf(TEXT("  ·  贷款利息 -¥%d"), Out.LoanInterest);
			if (Out.ReputationAfter != Out.ReputationBefore) M4 += FString::Printf(TEXT("  ·  声望 +%d"), Out.ReputationAfter - Out.ReputationBefore);
			if (Out.DriverIncome > 0) M4 += FString::Printf(TEXT("  ·  司机 +¥%d"), Out.DriverIncome);
			ResultM4Line = M4;
		}
		else { ResultM4Line.Reset(); }
		TruckRuns = Career.TruckRuns; CanalRuns = Career.CanalRuns;
		BestTruck = Career.BestTruck; BestCanal = Career.BestCanal;
		ResultSub += FString::Printf(TEXT("  ·  联运等级 Lv.%d"), Career.Level);
		if (Out.NewAchievements.Num() > 0)
		{
			ShowToast(FString::Printf(TEXT("成就解锁 · %s"), *Out.NewAchievements[0]), FString::Printf(TEXT("山海联运 · 已解锁 %d / %d"), Career.Achievements.Num(), ShanhaiCareer::Achievements().Num()), Amber, 3.2f);
		}
		// M5: contract finished -> no resume snapshot; a company order reservation that was not consumed is released.
		if (Out.bCompanyOrder && ShanhaiCompany::FindOrder(Career, Career.ActiveContract)) ShanhaiCompany::ReleaseOrderForPlayer(Career, Career.ActiveContract);
		ShanhaiCompany::ClearResume(Career);
		Career.GuideMask |= 4; // 公司起步 ③ 交付首单
		UpdateGuide();
		SaveCareer(TEXT("settle")); // M5.2 DEF-04: failure toast overrides the achievement toast on purpose
		UE_LOG(LogTemp, Display, TEXT("[Shanhai] Career settle: reward=%d base=%d clean=%d garage=%d weather=%d time=%d eco=%d streak=%d drivers=%d xpGain=%d lv=%d to %d ach=%d of %d cargo=%d cargoGrade=%d cargoPenalty=%d cargoOver=%.1f stars=%d starCargo=%d starTime=%d starClean=%d starsTotal=%d | %s"),
			Out.Reward, Out.BaseReward, Out.CleanBonus, Out.GarageBonus, Out.WeatherBonus, Out.TimeBonus, Out.EcoBonus, Out.StreakBonus, Out.DriverIncome, (int32)FMath::RoundToInt(Out.XPAfter), Out.LevelBefore, Out.LevelAfter,
			(int32)Career.Achievements.Num(), (int32)ShanhaiCareer::Achievements().Num(), Out.CargoPct, Out.CargoGrade, Out.CargoPenalty, RunOver,
			Out.Stars, (int32)Out.bStarCargo, (int32)Out.bStarTime, (int32)Out.bStarClean, Out.TotalStarsAfter, *ShanhaiCareer::DebugSummary(Career));
	}
	SaveProgress();
}

void AShanhaiGameMode::ReturnToMenu()
{
	// M5: returning to the menu autosaves (resume snapshot while driving + career into the active slot).
	if (AutoScript == EAutoScript::None && CurrentSlot >= 1)
	{
		if (State == EShanhaiState::Playing) { SaveResumeSnapshot(); }
		SaveCareer(TEXT("menu"));
	}
	// Always return to the truck hero backdrop (the menu orbit camera is authored around the truck start).
	EnterMenu(EShanhaiMode::Truck);
	State = EShanhaiState::Menu;
	if (PC) PC->bShowMouseCursor = true;
}

void AShanhaiGameMode::ShowToast(const FString& Text, const FString& Sub, const FLinearColor& Accent, float Seconds)
{
	ToastText = Text; ToastSub = Sub; ToastAccent = Accent;
	ToastStart = RealTime;
	ToastUntil = RealTime + (double)Seconds;
}

// M5.2 DEF-04: every career write goes through here; a failed save (I/O error or payload validation reject) is
// logged and surfaced as a toast so the player knows progress may not have been persisted.
bool AShanhaiGameMode::SaveCareer(const TCHAR* Where)
{
	bool bOk = false;
	if (AutoScript != EAutoScript::None || CurrentSlot <= 0)
	{
		// legacy path: auto scripts / before a slot has been chosen
		bOk = ShanhaiCareer::Save(FPaths::ProjectSavedDir(), Career);
	}
	else
	{
		FString Msg;
		bOk = ShanhaiSaveSlots::SaveSlot(FPaths::ProjectSavedDir(), CurrentSlot, Career, &Msg);
		if (bOk) { ShanhaiSaveSlots::StoreGlobalSettingsFrom(FPaths::ProjectSavedDir(), Career); }
		else { UE_LOG(LogTemp, Error, TEXT("[Shanhai] Slot save failed at %s: %s"), Where, *Msg); }
	}
	if (!bOk)
	{
		UE_LOG(LogTemp, Error, TEXT("[Shanhai] Save failed at %s"), Where);
		ShowToast(TEXT("存档写入失败"), TEXT("进度可能未保存 · 请检查 Saved 目录是否可写、磁盘空间是否充足"), Amber, 3.4f);
	}
	return bOk;
}

void AShanhaiGameMode::TakeShot(const FString& Name)
{
	const FString Path = OutDir / Name;
	FScreenshotRequest::RequestScreenshot(Path, true, false);
	UE_LOG(LogTemp, Display, TEXT("[Shanhai] Shot -> %s"), *Path);
}

// =====================================================================================================================
//  INPUT / UI CLICKS
// =====================================================================================================================
static void EdgePressed(APlayerController* InPC, const FKey& Key, bool& bPrev, bool& bOut)
{
	bOut = false;
	if (!InPC) return;
	const bool bNow = InPC->IsInputKeyDown(Key);
	if (bNow && !bPrev) bOut = true;
	bPrev = bNow;
}

void AShanhaiGameMode::ReadInput()
{
	if (!PC)
	{
		return;
	}
	// M5: new pages own their input (ShanhaiAutoGameplay.cpp); legacy M3 hub / ledger / map / garage-ops are retired.
	if (Ui.bFacilityOpen) { ReadInputFacility(); return; }
	if (Ui.NavMapOpen) { ReadInputNavMap(); return; }
	if (State == EShanhaiState::Slots) { ReadInputSlots(); return; }
	if (State == EShanhaiState::Company) { ReadInputCompany(); return; }
	// M5: G toggles the 5-step company guide card (session only) while driving or on the Company page.
	if ((State == EShanhaiState::Playing || State == EShanhaiState::Company) && !bSettingsOpen && PC->WasInputKeyJustPressed(EKeys::G))
	{
		bGuideHidden = !bGuideHidden;
		UpdateGuide();
		return;
	}
	// M5: V opens the full-screen navigation map while driving (not in seat menu / settings).
	if (State == EShanhaiState::Playing && !bSettingsOpen && !bSeatMenu && PC->WasInputKeyJustPressed(EKeys::V))
	{
		Ui.NavDestSel = 0; Ui.NavMapScroll = 0; Ui.NavMapCityFilter = -1;
		SetNavMapOpen(true);
		if (PC) PC->bShowMouseCursor = true;
		return;
	}
	if (State == EShanhaiState::Garage || State == EShanhaiState::Ledger || State == EShanhaiState::Map || State == EShanhaiState::GarageOps)
	{
		EnterCompany(0);
		return;
	}
	if (State == EShanhaiState::Market || State == EShanhaiState::Explore)
	{
		ReadInputGameplay();
		return;
	}
	bInThrottle = PC->IsInputKeyDown(EKeys::W) || PC->IsInputKeyDown(EKeys::Up);
	bInBrake = PC->IsInputKeyDown(EKeys::S) || PC->IsInputKeyDown(EKeys::Down);
	bInLeft = PC->IsInputKeyDown(EKeys::A) || PC->IsInputKeyDown(EKeys::Left);
	bInRight = PC->IsInputKeyDown(EKeys::D) || PC->IsInputKeyDown(EKeys::Right);
	bInHandbrake = PC->IsInputKeyDown(EKeys::SpaceBar);
	bInCruise = PC->IsInputKeyDown(EKeys::F);
	bInInteract = PC->IsInputKeyDown(EKeys::E);
	bInHorn = PC->IsInputKeyDown(EKeys::H);

	float MX = 0.f, MY = 0.f;
	PC->GetMousePosition(MX, MY);
	MousePos = FVector2D(MX, MY);
	bClick = PC->WasInputKeyJustPressed(EKeys::LeftMouseButton);

	bool bC = false, bEsc = false, bR = false, bEnter = false, bSpace = false, bOne = false, bTwo = false, bM = false, bThree = false, bFour = false, bG = false, bZ = false, bX = false, bV = false, bB = false, bA = false, bN = false, bTab = false, bFive = false, bSix = false, bSeven = false, bEight = false, bO = false;
	EdgePressed(PC, EKeys::C, bPrevView, bC);
	EdgePressed(PC, EKeys::Escape, bPrevEsc, bEsc);
	EdgePressed(PC, EKeys::R, bPrevRetry, bR);
	EdgePressed(PC, EKeys::Enter, bPrevEnter, bEnter);
	EdgePressed(PC, EKeys::SpaceBar, bPrevSpace, bSpace);
	EdgePressed(PC, EKeys::One, bPrevOne, bOne);
	EdgePressed(PC, EKeys::Two, bPrevTwo, bTwo);
	EdgePressed(PC, EKeys::M, bPrevMenu, bM);
	EdgePressed(PC, EKeys::Three, bPrevThree, bThree);
	EdgePressed(PC, EKeys::Four, bPrevFour, bFour);
	EdgePressed(PC, EKeys::G, bPrevG, bG);
	EdgePressed(PC, EKeys::Z, bPrevZ, bZ);
	EdgePressed(PC, EKeys::X, bPrevX, bX);
	EdgePressed(PC, EKeys::V, bPrevV, bV);
	EdgePressed(PC, EKeys::B, bPrevB, bB);
	EdgePressed(PC, EKeys::A, bPrevA, bA);
	EdgePressed(PC, EKeys::N, bPrevN, bN);
	EdgePressed(PC, EKeys::Tab, bPrevTab, bTab);
	EdgePressed(PC, EKeys::Five, bPrevFive, bFive);
	EdgePressed(PC, EKeys::Six, bPrevSix, bSix);
	EdgePressed(PC, EKeys::Seven, bPrevSeven, bSeven);
	EdgePressed(PC, EKeys::Eight, bPrevEight, bEight);
	EdgePressed(PC, EKeys::O, bPrevSettings, bO); // M3.3: settings panel (Menu / Paused only; ignored while onboarding is showing)
	bool bL = false; // M4 world menu: L = 每日挑战
	EdgePressed(PC, EKeys::L, bPrevWorldDaily, bL);

	// =================================================================================================================
	//  M3.3 SETTINGS MODAL (O / "设置" pill on Menu or Paused) — owns all input while open: W/S or ↑↓ select a row,
	//  A/D or ←→ adjust it, clicks select rows / set a quality pill / nudge the volume bar, Esc or O closes.
	// =================================================================================================================
	if (bSettingsOpen)
	{
		if (State != EShanhaiState::Menu && State != EShanhaiState::Paused)
		{
			bSettingsOpen = false; // safety: a state change outside ReadInput closes the panel
		}
		else
		{
			int32 VX = 0, VY = 0; PC->GetViewportSize(VX, VY);
			const ShanhaiUi::FLayout L((float)VX, (float)VY);
			const FVector2D D = L.ToDesign((float)MousePos.X, (float)MousePos.Y);
			const bool bNowUp = PC->IsInputKeyDown(EKeys::W) || PC->IsInputKeyDown(EKeys::Up);
			const bool bNowDown = PC->IsInputKeyDown(EKeys::S) || PC->IsInputKeyDown(EKeys::Down);
			const bool bNowLeft = PC->IsInputKeyDown(EKeys::A) || PC->IsInputKeyDown(EKeys::Left);
			const bool bNowRight = PC->IsInputKeyDown(EKeys::D) || PC->IsInputKeyDown(EKeys::Right);
			const bool bUp = bNowUp && !bPrevSetUp, bDown = bNowDown && !bPrevSetDown;
			const bool bLeft = bNowLeft && !bPrevSetLeft, bRight = bNowRight && !bPrevSetRight;
			bPrevSetUp = bNowUp; bPrevSetDown = bNowDown; bPrevSetLeft = bNowLeft; bPrevSetRight = bNowRight;
			if (bUp) { SettingsSel = (SettingsSel + 4) % 5; if (SndClick) UGameplayStatics::PlaySound2D(this, SndClick, 0.30f * MasterVolume, 1.08f); }
			if (bDown) { SettingsSel = (SettingsSel + 1) % 5; if (SndClick) UGameplayStatics::PlaySound2D(this, SndClick, 0.30f * MasterVolume, 1.08f); }
			if (bLeft) AdjustSetting(SettingsSel, -1);
			if (bRight) AdjustSetting(SettingsSel, +1);
			if (bClick)
			{
				if (L.SettingsBack.IsInside(D))
				{
					CloseSettings();
					return;
				}
				for (int32 i = 0; i < 5; ++i)
				{
					if (!L.SettingsRow[i].IsInside(D)) continue;
					SettingsSel = i;
					if (i == 0)
					{
						for (int32 q = 0; q < 3; ++q)
						{
							// pills are laid out 低 / 中 / 高 → preset index 2 / 1 / 0
							if (L.SettingsQualityPill[q].IsInside(D)) SetQualitySetting(2 - q);
						}
					}
					else if (i == 1)
					{
						if (L.SettingsVolMinus.IsInside(D)) AdjustSetting(1, -1);
						else if (L.SettingsVolPlus.IsInside(D)) AdjustSetting(1, +1);
					}
					else if (i == 2)
					{
						for (int32 q = 0; q < 4; ++q)
						{
							if (L.SettingsWeatherPill[q].IsInside(D)) SetWeatherModeSetting(q - 1);
						}
					}
					else if (SndClick)
					{
						UGameplayStatics::PlaySound2D(this, SndClick, 0.28f * MasterVolume, 1.0f);
					}
					break;
				}
			}
			if (bEsc || bO) CloseSettings();
			return;
		}
	}

	if (State == EShanhaiState::Menu)
	{
		int32 VX = 0, VY = 0; PC->GetViewportSize(VX, VY);
		const ShanhaiUi::FLayout L((float)VX, (float)VY);
		const FVector2D D = L.ToDesign((float)MousePos.X, (float)MousePos.Y);
		if (bWorldMenu)
		{
			// M4 city-select menu: A/D (or ←/→) pick a city card, W/S move the side-entry cursor,
			// 1 重庆 · 2 西安 · 3 成都 start immediately, Enter/Space starts the highlighted card,
			// click a card / journey row to start, click or hotkey the side entries (L daily · C continue · G garage · O settings).
			const ShanhaiUi::FWorldMenuLayout WM;
			const bool bKL = PC->IsInputKeyDown(EKeys::A) || PC->IsInputKeyDown(EKeys::Left);
			const bool bKR = PC->IsInputKeyDown(EKeys::D) || PC->IsInputKeyDown(EKeys::Right);
			const bool bKU = PC->IsInputKeyDown(EKeys::W) || PC->IsInputKeyDown(EKeys::Up);
			const bool bKD = PC->IsInputKeyDown(EKeys::S) || PC->IsInputKeyDown(EKeys::Down);
			if (bKL && !bPrevWorldLeft) { WorldMenuSel = (WorldMenuSel + 2) % 3; if (SndClick) UGameplayStatics::PlaySound2D(this, SndClick, 0.30f * MasterVolume, 1.10f); }
			if (bKR && !bPrevWorldRight) { WorldMenuSel = (WorldMenuSel + 1) % 3; if (SndClick) UGameplayStatics::PlaySound2D(this, SndClick, 0.30f * MasterVolume, 1.10f); }
			if (bKU && !bPrevWorldUp) { WorldMenuSide = (WorldMenuSide + 4) % 5; if (SndClick) UGameplayStatics::PlaySound2D(this, SndClick, 0.26f * MasterVolume, 1.12f); }
			if (bKD && !bPrevWorldDown) { WorldMenuSide = (WorldMenuSide + 1) % 5; if (SndClick) UGameplayStatics::PlaySound2D(this, SndClick, 0.26f * MasterVolume, 1.12f); }
			bPrevWorldLeft = bKL; bPrevWorldRight = bKR; bPrevWorldUp = bKU; bPrevWorldDown = bKD;
			if (bO || (bClick && WM.Side[3].IsInside(D))) { OpenSettings(); return; }
			if (bG || (bClick && WM.Side[2].IsInside(D))) { EnterCompany(0); return; }
			// M5: P = 探索/成就 (Explore finally has a production entry); side entry 4 (P) opens Explore, side entry 2 (G) the Company page.
			if (PC->WasInputKeyJustPressed(EKeys::P) || (bClick && WM.Side[4].IsInside(D))) { EnterExplore(0); return; }
			if (bC || (bClick && WM.Side[1].IsInside(D)))
			{
				if (ShanhaiCompany::HasResume(Career))
				{
					// M5: resume prompt for the saved in-progress contract ("继续本趟 / 放弃回车库")
					EnterSaveSlots();
					Ui.SlotSel = FMath::Clamp(CurrentSlot - 1, 0, 2);
					Ui.SlotModal = 6;
					Ui.bHasResume = true;
					Ui.ResumeLabel = FString::Printf(TEXT("继续本趟 · %s"), *Career.Resume.ContractId);
					return;
				}
				WorldMenuSel = FMath::Clamp(WorldVisitCity, 0, 2);
				EnterWorldCity(ShanhaiWorld::Cities()[WorldMenuSel].Id);
				return;
			}
			if (bL || (bClick && WM.Side[0].IsInside(D)))
			{
				if (!bAutoQuit && SndClick) UGameplayStatics::PlaySound2D(this, SndClick, 0.34f * MasterVolume, 1.06f);
				EnterMarket(1); // M4: 每日挑战 tab (3 date-seeded offers)
				return;
			}
			if (bClick)
			{
				const int32 AtlasPick = ShanhaiAtlas::HitCity(D);
				if (AtlasPick >= 0 && AtlasPick < 3) { WorldMenuSel = AtlasPick; EnterWorldCity(ShanhaiWorld::Cities()[AtlasPick].Id); return; }
				for (int32 j = 0; j < 2; ++j)
				{
					if (WM.Route[j].IsInside(D))
					{
						if (j == 0) { EnterWorldJourney(TEXT("chongqing"), TEXT("xian")); } else { EnterWorldJourney(TEXT("chengdu"), TEXT("chongqing")); }
						return;
					}
				}
				for (int32 i = 0; i < 3; ++i)
				{
					if (WM.Card[i].IsInside(D))
					{
						WorldMenuSel = i;
						EnterWorldCity(ShanhaiWorld::Cities()[i].Id);
						return;
					}
				}
			}
			if (bOne) { WorldMenuSel = 0; EnterWorldCity(TEXT("chongqing")); return; }
			if (bTwo) { WorldMenuSel = 1; EnterWorldCity(TEXT("xian")); return; }
			if (bThree) { WorldMenuSel = 2; EnterWorldCity(TEXT("chengdu")); return; }
			if (bEnter || bSpace) { EnterWorldCity(ShanhaiWorld::Cities()[FMath::Clamp(WorldMenuSel, 0, 2)].Id); return; }
			return;
		}
		return;
	}

	if (State == EShanhaiState::Playing)
	{
		bool bF4 = false, bF = false;
		EdgePressed(PC, EKeys::F4, bPrevF4, bF4);
		EdgePressed(PC, EKeys::F, bPrevCruise, bF); // M5.2 DEF-01: rising edge on F toggles cruise once
		if (Mode == EShanhaiMode::Truck && View == EShanhaiView::First)
		{
			if (bF4)
			{
				ToggleSeatMenu();
				bInThrottle = bInBrake = bInLeft = bInRight = bInHandbrake = bInCruise = bInInteract = bInHorn = false;
				return;
			}
			if (bSeatMenu)
			{
				// F4 panel owns W/S/A/D (and arrows): select row / adjust value; the truck coasts meanwhile.
				const bool bNowUp = PC->IsInputKeyDown(EKeys::W) || PC->IsInputKeyDown(EKeys::Up);
				const bool bNowDown = PC->IsInputKeyDown(EKeys::S) || PC->IsInputKeyDown(EKeys::Down);
				const bool bNowLeft = PC->IsInputKeyDown(EKeys::A) || PC->IsInputKeyDown(EKeys::Left);
				const bool bNowRight = PC->IsInputKeyDown(EKeys::D) || PC->IsInputKeyDown(EKeys::Right);
				const bool bUp = bNowUp && !bPrevNavUp, bDown = bNowDown && !bPrevNavDown;
				const bool bLeft = bNowLeft && !bPrevNavLeft, bRight = bNowRight && !bPrevNavRight;
				bPrevNavUp = bNowUp; bPrevNavDown = bNowDown; bPrevNavLeft = bNowLeft; bPrevNavRight = bNowRight;
				if (bUp) { SeatSel = (SeatSel + 5) % 6; if (SndClick) UGameplayStatics::PlaySound2D(this, SndClick, 0.30f * MasterVolume, 1.1f); }
				if (bDown) { SeatSel = (SeatSel + 1) % 6; if (SndClick) UGameplayStatics::PlaySound2D(this, SndClick, 0.30f * MasterVolume, 1.1f); }
				if (bLeft) AdjustSeat(SeatSel, -1.f);
				if (bRight) AdjustSeat(SeatSel, +1.f);
				if (bR) ResetSeatSettings();
				if (bEsc) { ToggleSeatMenu(); }
				bInThrottle = bInBrake = bInLeft = bInRight = bInHandbrake = bInCruise = bInInteract = bInHorn = false;
				return;
			}
			bPrevNavUp = bPrevNavDown = bPrevNavLeft = bPrevNavRight = false;
		}
		if (bF) ToggleCruise(); // M5.2 DEF-01
		if (bC) CycleView();
		if (bEsc) TogglePause();
		if (bM) CycleMasterVolume();
		// M5.2 DEF-02: top-right HUD buttons are clickable while driving (cursor visible during Playing, see Tick).
		// Hit-tested in the same 1440x900 design space as the Slate layout; right-drag cockpit look uses the right button.
		if (bClick)
		{
			int32 VX = 0, VY = 0; PC->GetViewportSize(VX, VY);
			const ShanhaiUi::FLayout L((float)VX, (float)VY);
			const FVector2D D = L.ToDesign((float)MousePos.X, (float)MousePos.Y);
			if (L.ViewBtn.IsInside(D))
			{
				UE_LOG(LogTemp, Display, TEXT("[Shanhai] HUD click: view button -> CycleView"));
				CycleView();
			}
			else if (L.PauseBtn.IsInside(D))
			{
				UE_LOG(LogTemp, Display, TEXT("[Shanhai] HUD click: pause button -> TogglePause"));
				TogglePause();
			}
		}
		return;
	}

	// Paused / Result: buttons & keys
	int32 VX = 0, VY = 0; PC->GetViewportSize(VX, VY);
	const ShanhaiUi::FLayout L((float)VX, (float)VY);
	const FVector2D D = L.ToDesign((float)MousePos.X, (float)MousePos.Y);
	if (State == EShanhaiState::Paused)
	{
		if (bO || (bClick && L.PauseSettings.IsInside(D))) { OpenSettings(); return; } // M3.3 settings reachable while paused
		if (bEsc || (bClick && L.PauseResume.IsInside(D))) TogglePause();
		else if (bM || (bClick && L.PauseMenu.IsInside(D))) ReturnToMenu();
	}
	else if (State == EShanhaiState::Result)
	{
		if (bR || (bClick && L.ResultRetry.IsInside(D))) RestartMode();
		else if (bEnter || bM || (bClick && L.ResultMenu.IsInside(D))) EnterGarage();
		else if (bOne) StartContract(TEXT("mtn_cold"));

		else if (bThree) StartContract(TEXT("hw_express"));
	}
}

void AShanhaiGameMode::HandleUiClicks()
{
	// Mouse hit-testing is folded into ReadInput; kept as a hook for future widgets.
}

// =====================================================================================================================
//  UI DATA
// =====================================================================================================================
void AShanhaiGameMode::RefreshUi(float Dt)
{
	Ui.State = State;
	Ui.Mode = Mode;
	Ui.ResultM4Line = ResultM4Line;
	if (bMultiStop) { UpdateMultiStopHud(); }
	Ui.bHighway = bHighwayScene;
	Ui.bCity = bCityScene;
	// M4 world menu / world HUD mirrors
	Ui.bWorldMenu = bWorldMenu;
	Ui.bWorldMode = bWorldMode;
	Ui.WorldSel = WorldMenuSel;
	Ui.WorldHover = WorldMenuHover;
	Ui.WorldSideHover = WorldMenuHoverSide;
	Ui.WorldRouteHover = WorldMenuHoverRoute;
	Ui.WorldZoneLabel.Reset();
	Ui.WorldJourneyLabel.Reset();
	Ui.WorldWeatherLabel = Weather.HudLabel(); // M5: "07:00 · 晴" from the live weather/time state
	// M3.3: onboarding overlay + settings modal state for the Slate HUD. Auto scripts force Career.Onboarding=1 in memory,
	// so only a real first run (or `onboard`) ever shows the welcome card.
	Ui.bOnboarding = (State == EShanhaiState::Menu && Career.Onboarding < 1 && !bSettingsOpen && !bWorldMenu);
	Ui.bHoverOnboarding = false;
	Ui.bShowSettings = bSettingsOpen;
	Ui.SettingsSel = SettingsSel;
	Ui.SettingsQuality = FMath::Clamp(Career.Quality, 0, 2);
	Ui.SettingsVolumePct = FMath::Clamp(FMath::RoundToInt(MasterVolume * 100.f), 0, 100);
	Ui.SettingsWeatherMode = FMath::Clamp(Career.WeatherMode, -1, 2);
	Ui.bHoverMenuSettings = false;
	if (PC && AutoScript == EAutoScript::None && !bSettingsOpen)
	{
		int32 HVX = 0, HVY = 0; PC->GetViewportSize(HVX, HVY);
		const ShanhaiUi::FLayout HL((float)HVX, (float)HVY);
		const FVector2D HD = HL.ToDesign((float)MousePos.X, (float)MousePos.Y);
		if (State == EShanhaiState::Menu && bWorldMenu)
		{
			const ShanhaiUi::FWorldMenuLayout WM;
			for (int32 i = 0; i < 3; ++i) { if (WM.Card[i].IsInside(HD)) { Ui.WorldHover = i; } }
			const int32 AtlasHover = ShanhaiAtlas::HitCity(HD);
			if (AtlasHover >= 0) { Ui.WorldHover = AtlasHover; }
			if (Ui.WorldHover >= 0) { WorldMenuSel = Ui.WorldHover; }
			for (int32 k = 0; k < 4; ++k) { if (WM.Side[k].IsInside(HD)) { Ui.WorldSideHover = k; } }
			for (int32 j = 0; j < 2; ++j) { if (WM.Route[j].IsInside(HD)) { Ui.WorldRouteHover = j; } }
		}
		if (Ui.bOnboarding) { Ui.bHoverOnboarding = HL.OnboardingBtn.IsInside(HD); }
		else if (State == EShanhaiState::Menu) { Ui.bHoverMenuSettings = HL.MenuSettings.IsInside(HD); }
		else if (State == EShanhaiState::Paused) { Ui.bHoverMenuSettings = HL.PauseSettings.IsInside(HD); }
	}
	// M5.2 DEF-02: hover highlight for the top-right HUD buttons while driving (manual play only; auto scripts have no mouse).
	Ui.HoverBtn = 0;
	if (State == EShanhaiState::Playing && AutoScript == EAutoScript::None && PC)
	{
		int32 VX = 0, VY = 0; PC->GetViewportSize(VX, VY);
		const ShanhaiUi::FLayout L((float)VX, (float)VY);
		const FVector2D D = L.ToDesign((float)MousePos.X, (float)MousePos.Y);
		if (L.ViewBtn.IsInside(D)) Ui.HoverBtn = 1;
		else if (L.PauseBtn.IsInside(D)) Ui.HoverBtn = 2;
	}
	Ui.MenuHover = MenuHover;
	Ui.View = View;
	Ui.Time = (float)FMath::Fmod(RealTime, 3600.0);
	Ui.ToastText = ToastText; Ui.ToastSub = ToastSub; Ui.ToastAccent = ToastAccent;
	const double Now = RealTime;
	const float FadeIn = (float)FMath::Clamp((Now - ToastStart) / 0.18, 0.0, 1.0);
	const float FadeOut = (float)FMath::Clamp((ToastUntil - Now) / 0.45, 0.0, 1.0);
	Ui.ToastAlpha = (Now < ToastUntil) ? FadeIn * FadeOut : 0.f;
	Ui.bFirstPerson = (View == EShanhaiView::First);
	Ui.bSeatMenu = bSeatMenu && State == EShanhaiState::Playing && Mode == EShanhaiMode::Truck && View == EShanhaiView::First;
	Ui.SeatSel = SeatSel;
	if (Ui.bSeatMenu)
	{
		Ui.SeatRows[0] = FString::Printf(TEXT("视野 FOV|%d°"), FMath::RoundToInt(SeatFov));
		Ui.SeatRows[1] = FString::Printf(TEXT("座椅后移|%+.0f cm"), SeatForward);
		Ui.SeatRows[2] = FString::Printf(TEXT("座椅升高|%+.0f cm"), SeatHeight);
		Ui.SeatRows[3] = FString::Printf(TEXT("座椅左移|%+.0f cm"), SeatLateral);
		Ui.SeatRows[4] = FString::Printf(TEXT("视线俯仰|%+.1f°"), SeatPitch);
		Ui.SeatRows[5] = FString::Printf(TEXT("水平锁定|%d%%"), FMath::RoundToInt(SeatHorizon * 100.f));
	}
	Ui.ResultGrade = Grade; Ui.ResultTitle = ResultTitle; Ui.ResultSub = ResultSub; Ui.ResultStats = ResultStats;
	Ui.bCanInteract = false; Ui.Stages.Reset(); Ui.StageDone.Reset();
	Ui.Hint.Reset(); Ui.InteractText.Reset();
	Ui.CargoAlert.Reset();
	// M3.5: three-star snapshot for the result page + career star counters for garage / ledger / result.
	Ui.ResultStars = LastStars;
	for (int32 s = 0; s < 3; ++s) { Ui.ResultStarOK[s] = LastStarOK[s]; Ui.ResultStarLabels[s] = LastStarLabels[s]; }
	Ui.TotalStars = Career.TotalStars;
	Ui.TotalStarsPossible = ShanhaiCareer::Contracts().Num() * ShanhaiCareer::MaxStarsPerRun;
	Ui.BestStars = Career.BestStars; Ui.ThreeStarRuns = Career.ThreeStarRuns;
	Ui.IntactStreak = Career.IntactStreak; Ui.BestIntactStreak = Career.BestIntactStreak;

	if (State == EShanhaiState::Result)
	{
		Ui.Money = Reward;
		Ui.ResultReward = FString::Printf(TEXT("%s  ·  累计 ¥%s  ·  已完成 %d 趟"), *Ui.LastRewardNote, *FText::AsNumber(Money).ToString(), Mode == EShanhaiMode::Truck ? TruckRuns : CanalRuns);
		return;
	}
	Ui.Money = Money;
	if (State == EShanhaiState::Menu)
	{
		Ui.WorldSavedCity = FMath::Clamp(WorldVisitCity, 0, FMath::Max(0, ShanhaiWorld::Cities().Num() - 1));
		if (ShanhaiWorld::Cities().IsValidIndex(Ui.WorldSavedCity)) { Ui.WorldSavedLine = FString::Printf(TEXT("上次停在 %s"), *ShanhaiWorld::Cities()[Ui.WorldSavedCity].Name); }
		return;
	}
	if (State == EShanhaiState::Garage)
	{
		Ui.CompanyName = Career.CompanyName;
		Ui.CompanyBrand = Career.Brand; Ui.CompanyBrandName = ShanhaiCareer::BrandName(Career.Brand);
		Ui.WeatherName = Weather.HudLabel();
		Ui.CompanyLevel = Career.Level; Ui.CompanyXp = Career.XP; Ui.CompanyXpNeed = Career.XPForNextLevel();
		Ui.CompanyAch = Career.Achievements.Num(); Ui.CompanyAchTotal = ShanhaiCareer::Achievements().Num();
		Ui.CompanyFleet = Career.Trucks.Num(); Ui.CompanyGarages = Career.Garages.Num(); Ui.CompanyDrivers = Career.Drivers.Num();
		Ui.CompanyStats = FString::Printf(TEXT("已完成 %d 趟  ·  总里程 %.1f km  ·  洁净 %d 次  ·  高速 %d 趟"), Career.TruckRuns + Career.CanalRuns, Career.TotalKm, Career.CleanRuns, Career.HighwayRuns);
		Ui.CompanyFleetLine = FString::Printf(TEXT("%s%s  ·  %s%s"), Career.Trucks.Num() > 0 ? *Career.Trucks[0] : TEXT("暂无车辆"), Career.Trucks.Num() > 1 ? TEXT("  +  SH-0421") : TEXT(""), Career.Garages.Num() > 0 ? *Career.Garages[0] : TEXT("暂无车库"), Career.Drivers.Num() > 0 ? TEXT("  ·  司机已就位") : TEXT("  ·  暂未雇佣司机"));
		Ui.GarageSel = FMath::Clamp(GarageSel, 0, FMath::Max(0, ShanhaiCareer::Contracts().Num() - 1));
		Ui.ContractRows.Reset();
		for (const FShanhaiContractDef& D : ShanhaiCareer::Contracts())
		{
			const bool bLocked = Career.Level < D.MinLevel;
			const bool bDone = Career.CompletedContracts.Contains(D.Id);
			FString MetaStr = bLocked ? FString::Printf(TEXT("需联运等级 Lv.%d 解锁"), D.MinLevel) : (D.TimeLimit > 0.f ? FString::Printf(TEXT("限时 %d 秒 · 提前送达 +¥%d%s"), (int32)D.TimeLimit, D.TimeBonus, bDone ? TEXT(" · 已完成") : TEXT("")) : (bDone ? FString(TEXT("已完成 · 可再次接单")) : (D.bCity ? FString(TEXT("城配专线 · 洁净抵达另含零磕碰奖励")) : FString(TEXT("洁净抵达另含零磕碰奖励")))));
			// M3 cargo：P[1] 前置货类（仍是 6 段 |，SP 索引不变；温控合同带安全车速上限）
			const FString CargoTag = D.SafeSpeed > 0.f
				? FString::Printf(TEXT("%s ≤%d km/h"), ShanhaiCargo::TypeTag(D.CargoType), FMath::RoundToInt(D.SafeSpeed * 3.6f))
				: FString(ShanhaiCargo::TypeTag(D.CargoType));
			// M3.4: 7th field = MinLevel (lets the board print "达到联运等级 Lv.N 后解锁" / "等级不足 · 需 Lv.N" for Lv.3 hw_med too)
			// M3.5: night-shift contracts show a "夜班 · " prefix on the board meta; 3 extra fields are appended after MinLevel:
			// [7] CargoType (0..11, colour chip) · [8] Weather · [9] personal best stars (0..3).
			if (D.Weather == TEXT("Night")) MetaStr = FString(TEXT("夜班 · ")) + MetaStr;
			const int32 BestS = ShanhaiCareer::BestStarsFor(Career, D.Id);
			Ui.ContractRows.Add(FString::Printf(TEXT("%s|%s · %s  ·  %s|%s  →  %s|¥%d|%d|%s|%d|%d|%s|%d"), *D.Title, *CargoTag, *D.Cargo, D.bCanal ? TEXT("运河") : (D.bHighway ? TEXT("高速") : (D.bCoast ? TEXT("海岸") : (D.bCity ? TEXT("城配") : TEXT("山路")))), *D.Origin, *D.Dest, D.BaseReward + D.CleanBonus, bLocked ? 1 : 0, *MetaStr, D.MinLevel, (int32)D.CargoType, *D.Weather, BestS));
		}
		// NB: parse the locked field instead of a substring test — the appended CargoType field can itself be "0" (General).
		Ui.GarageCanGo = false;
		if (Ui.ContractRows.IsValidIndex(Ui.GarageSel))
		{
			TArray<FString> SelP;
			Ui.ContractRows[Ui.GarageSel].ParseIntoArray(SelP, TEXT("|"), false);
			Ui.GarageCanGo = SelP.Num() >= 6 && SelP[4] == TEXT("0");
		}
		// M3.4: 6-row viewport follows the selection; N=8 -> scroll 0 shows #1..#6, scroll 1 shows #2..#7, scroll 2 shows #3..#8
		{
			const int32 NC = Ui.ContractRows.Num();
			const int32 Vis = 6;
			GarageSel = FMath::Clamp(GarageSel, 0, FMath::Max(0, NC - 1));
			Ui.GarageSel = GarageSel;
			GarageScroll = (NC <= Vis) ? 0 : FMath::Clamp(GarageScroll, 0, NC - Vis);
			if (GarageSel < GarageScroll) GarageScroll = GarageSel;
			if (GarageSel >= GarageScroll + Vis) GarageScroll = GarageSel - Vis + 1;
			GarageScroll = FMath::Clamp(GarageScroll, 0, FMath::Max(0, NC - Vis));
			Ui.GarageScroll = GarageScroll;
			Ui.GarageNeedLv = ShanhaiCareer::Contracts().IsValidIndex(GarageSel) ? ShanhaiCareer::Contracts()[GarageSel].MinLevel : 2;
		}
		// M1.4 investment cards
		static const int32 UpCost[3][3] = { { 3200, 5200, 7800 }, { 1800, 2800, 4200 }, { 2600, 4200, 6400 } };
		const int32 UpLv[3] = { Career.UpPower, Career.UpTank, Career.UpComfort };
		const TCHAR* InvNames[3] = { TEXT("Z · 动力升级"), TEXT("X · 油箱扩容"), TEXT("C · 座舱舒适") };
		const TCHAR* InvSubs[3] = { TEXT("极速/加速 +8% /级"), TEXT("油耗 -10% /级"), TEXT("洁净奖励 +8% /级") };
		for (int32 k = 0; k < 3; ++k)
		{
			Ui.InvestTitle[k] = InvNames[k];
			Ui.InvestSub[k] = FString::Printf(TEXT("Lv.%d/3 · %s"), UpLv[k], InvSubs[k]);
			if (UpLv[k] >= 3) { Ui.InvestCost[k] = TEXT("已满级"); Ui.InvestCan[k] = false; }
			else { const int32 Cost = UpCost[k][UpLv[k]]; Ui.InvestCost[k] = FString::Printf(TEXT("¥%s"), *FText::AsNumber(Cost).ToString()); Ui.InvestCan[k] = Career.Money >= Cost; }
		}
		if (Career.Garages.Num() < 2)
		{
			Ui.InvestTitle[3] = TEXT("V · 第二车库"); Ui.InvestSub[3] = TEXT("云岭山麓车场 · 运费 +8%");
			Ui.InvestCost[3] = TEXT("¥15,000"); Ui.InvestCan[3] = Career.Money >= 15000;
		}
		else if (Career.Trucks.Num() < 2)
		{
			Ui.InvestTitle[3] = TEXT("V · 第二辆车"); Ui.InvestSub[3] = TEXT("SH-0421 强化重卡 · 车队扩编");
			Ui.InvestCost[3] = TEXT("¥22,000"); Ui.InvestCan[3] = Career.Money >= 22000;
		}
		else
		{
			Ui.InvestTitle[3] = TEXT("V · 第二辆车"); Ui.InvestSub[3] = TEXT("SH-0421 已入列 · 车队齐备");
			Ui.InvestCost[3] = TEXT("已购"); Ui.InvestCan[3] = false;
		}
		Ui.InvestTitle[4] = TEXT("B · 雇佣司机"); Ui.InvestSub[4] = FString::Printf(TEXT("%d/3 名 · 每趟 +¥260"), Career.Drivers.Num());
		if (Career.Drivers.Num() >= 3) { Ui.InvestCost[4] = TEXT("已满员"); Ui.InvestCan[4] = false; }
		else { Ui.InvestCost[4] = TEXT("¥6,000"); Ui.InvestCan[4] = Career.Money >= 6000; }
		return;
	}

	if (State == EShanhaiState::Map)
	{
		Ui.CompanyName = Career.CompanyName; Ui.CompanyBrand = Career.Brand; Ui.CompanyBrandName = ShanhaiCareer::BrandName(Career.Brand);
		const TArray<FShanhaiContractDef>& AllCs = ShanhaiCareer::Contracts();
		Ui.MapNotes.Reset();
		for (const FShanhaiContractDef& D : AllCs)
		{
			int32 Cnt = 0;
			for (const FString& Id : Career.CompletedContracts) { if (Id == D.Id) Cnt++; }
			if (Career.Level < D.MinLevel) Ui.MapNotes.Add(TEXT("未解锁"));
			else Ui.MapNotes.Add(Cnt > 0 ? FString::Printf(TEXT("已跑 %d 次"), Cnt) : TEXT("未接单"));
		}
		// ---- M3.5: 5 line-group pills (山路 / 高速 / 海岸 / 城市 / 运河) — one pill per line instead of 24 per-contract pills ----
		MapGroup = FMath::Clamp(MapGroup, 0, ShanhaiCareer::NumRouteGroups - 1);
		Ui.MapGroupPills.Reset();
		for (int32 g = 0; g < ShanhaiCareer::NumRouteGroups; ++g)
		{
			int32 Count = 0, MinBase = 0, Runs = 0; float Km = 0.f;
			for (int32 i = 0; i < AllCs.Num(); ++i)
			{
				if (ShanhaiCareer::RouteGroupOf(AllCs[i]) != g) continue;
				Count++; Km = AllCs[i].DistanceKm;
				if (MinBase == 0 || AllCs[i].BaseReward < MinBase) MinBase = AllCs[i].BaseReward;
			}
			for (const FString& DoneId : Career.CompletedContracts) { const FShanhaiContractDef* DD = ShanhaiCareer::FindContract(DoneId); if (DD && ShanhaiCareer::RouteGroupOf(*DD) == g) Runs++; }
			Ui.MapGroupPills.Add(FString::Printf(TEXT("%s  ·  %d 单|%.2f km  ·  起 ¥%s  ·  %s"), ShanhaiCareer::RouteLineName(g), Count, Km, *FText::AsNumber(MinBase).ToString(), Runs > 0 ? *FString::Printf(TEXT("已跑 %d 次"), Runs) : TEXT("未接单")));
		}
		TArray<int32> GroupIdx;
		for (int32 i = 0; i < AllCs.Num(); ++i) { if (ShanhaiCareer::RouteGroupOf(AllCs[i]) == MapGroup) GroupIdx.Add(i); }
		MapPick = FMath::Clamp(MapPick, 0, FMath::Max(0, GroupIdx.Num() - 1));
		Ui.MapGroup = MapGroup; Ui.MapPick = MapPick;
		Ui.MapPanelTitle = FString::Printf(TEXT("%s  ·  %d 单"), ShanhaiCareer::RouteLineName(MapGroup), GroupIdx.Num());
		{
			int32 MinLv = 99, MaxLv = 0, CanTake = 0; float Km = 0.f;
			for (int32 Idx : GroupIdx)
			{
				const FShanhaiContractDef& D = AllCs[Idx];
				MinLv = FMath::Min(MinLv, D.MinLevel); MaxLv = FMath::Max(MaxLv, D.MinLevel); Km = D.DistanceKm;
				if (Career.Level >= D.MinLevel) CanTake++;
			}
			const FString LvRange = (MinLv == MaxLv) ? FString::Printf(TEXT("Lv.%d"), MinLv) : FString::Printf(TEXT("Lv.%d–%d"), MinLv, MaxLv);
			Ui.MapPanelSub = FString::Printf(TEXT("%.2f km  ·  %s  ·  %d / %d 可接"), Km, *LvRange, CanTake, GroupIdx.Num());
		}
		Ui.MapRows.Reset();
		for (int32 r = 0; r < GroupIdx.Num(); ++r)
		{
			const int32 Idx = GroupIdx[r];
			const FShanhaiContractDef& D = AllCs[Idx];
			const bool bLocked = Career.Level < D.MinLevel;
			int32 Cnt = 0;
			for (const FString& Id : Career.CompletedContracts) { if (Id == D.Id) Cnt++; }
			const FString CargoTag = D.SafeSpeed > 0.f
				? FString::Printf(TEXT("%s ≤%d km/h"), ShanhaiCargo::TypeTag(D.CargoType), FMath::RoundToInt(D.SafeSpeed * 3.6f))
				: FString(ShanhaiCargo::TypeTag(D.CargoType));
			FString Sub = CargoTag;
			if (D.TimeLimit > 0.f) Sub += FString::Printf(TEXT(" · 限时 %d 秒"), (int32)D.TimeLimit);
			Sub += FString::Printf(TEXT(" · Lv.%d"), D.MinLevel);
			if (D.Weather == TEXT("Night")) Sub += TEXT(" · 夜班");
			FString StateStr;
			if (bLocked) StateStr = FString::Printf(TEXT("需 Lv.%d 解锁"), D.MinLevel);
			else if (Cnt > 0) StateStr = FString::Printf(TEXT("已跑 %d 次"), Cnt);
			else StateStr = TEXT("未接单");
			const int32 BestS = ShanhaiCareer::BestStarsFor(Career, D.Id);
			if (!bLocked && BestS > 0) StateStr += TEXT(" · ") + ShanhaiCareer::StarString(BestS);
			Ui.MapRows.Add(FString::Printf(TEXT("%s|%s|¥%s|%s|%d|%d"), *D.Title, *Sub, *FText::AsNumber(D.BaseReward + D.CleanBonus).ToString(), *StateStr, bLocked ? 1 : 0, Idx));
		}
		Ui.MapSub = FString::Printf(TEXT("已解锁 6 站  ·  车库 %d 座  ·  %s  ·  ¥%s"), Career.Garages.Num(), *Weather.HudLabel(), *FText::AsNumber(Career.Money).ToString());
		Ui.MapSel = MapSel;
		Ui.MapGarages = Career.Garages.Num();
		// M3.5: hover highlight for group pills / list rows / station nodes (mouse-driven play only; auto scripts set MapHover* themselves).
		if (AutoScript == EAutoScript::None && PC)
		{
			int32 VX = 0, VY = 0;
			PC->GetViewportSize(VX, VY);
			const ShanhaiUi::FLayout Lay((float)VX, (float)VY);
			const FVector2D Md = Lay.ToDesign((float)MousePos.X, (float)MousePos.Y);
			int32 Hov = -1, HovGroup = -1;
			for (int32 g = 0; g < ShanhaiCareer::NumRouteGroups; ++g)
			{
				if (Lay.MapPill[g].IsInside(Md)) { HovGroup = g; break; }
			}
			if (HovGroup < 0)
			{
				for (int32 r = 0; r < Ui.MapRows.Num() && r < 6; ++r)
				{
					if (!Lay.MapRow[r].IsInside(Md)) continue;
					FString LeftPart, RightPart;
					if (Ui.MapRows[r].Split(TEXT("|"), &LeftPart, &RightPart, ESearchCase::IgnoreCase, ESearchDir::FromEnd)) Hov = FCString::Atoi(*RightPart);
					break;
				}
			}
			if (HovGroup < 0 && Hov < 0)
			{
				static const int32 NodeContract[6] = { 0, 0, 5, 5, 2, 2 };
				for (int32 n = 0; n < 6; ++n)
				{
					if (Lay.MapNode[n].IsInside(Md)) { Hov = NodeContract[n]; break; }
				}
			}
			if (HovGroup < 0 && Hov >= 0 && AllCs.IsValidIndex(Hov)) HovGroup = ShanhaiCareer::RouteGroupOf(AllCs[Hov]);
			MapHover = Hov; MapHoverGroup = HovGroup;
		}
		Ui.MapHover = MapHover;
		Ui.MapHoverGroup = MapHoverGroup;
		return;
	}
	if (State == EShanhaiState::Ledger)
	{
		Ui.CompanyName = Career.CompanyName;
		Ui.CompanyBrand = Career.Brand; Ui.CompanyBrandName = ShanhaiCareer::BrandName(Career.Brand);
		Ui.CompanyLevel = Career.Level; Ui.CompanyXp = Career.XP; Ui.CompanyXpNeed = Career.XPForNextLevel();
		Ui.CompanyAch = Career.Achievements.Num(); Ui.CompanyAchTotal = ShanhaiCareer::Achievements().Num();
		Ui.CompanyFleet = Career.Trucks.Num(); Ui.CompanyGarages = Career.Garages.Num(); Ui.CompanyDrivers = Career.Drivers.Num();
		Ui.CompanyMotto = TEXT("山海之间，货通云岭。");
		Ui.LedgerStats.Reset();
		auto Row = [&](const TCHAR* Label, const FString& Val) { Ui.LedgerStats.Add(FString::Printf(TEXT("%s|%s"), Label, *Val)); };
		Row(TEXT("营运资金"), FString::Printf(TEXT("¥ %s"), *FText::AsNumber(Career.Money).ToString()));
		Row(TEXT("联运等级"), Career.Level >= ShanhaiCareer::MaxLevel ? FString::Printf(TEXT("Lv.%d  ·  已满级"), Career.Level) : FString::Printf(TEXT("Lv.%d  ·  XP %.0f / %.0f"), Career.Level, Career.XP, Career.XPForNextLevel()));
		Row(TEXT("总星数"), FString::Printf(TEXT("★ %d / %d  ·  三星 %d 趟  ·  单趟最佳 %s"), Career.TotalStars, ShanhaiCareer::Contracts().Num() * ShanhaiCareer::MaxStarsPerRun, Career.ThreeStarRuns, *ShanhaiCareer::StarString(Career.BestStars)));
		Row(TEXT("完成趟数"), FString::Printf(TEXT("%d 趟（重卡 %d  ·  运河 %d）"), Career.TruckRuns + Career.CanalRuns, Career.TruckRuns, Career.CanalRuns));
		Row(TEXT("总里程"), FString::Printf(TEXT("%.1f km"), Career.TotalKm));
		Row(TEXT("洁净抵达"), FString::Printf(TEXT("%d 次  ·  累计剐蹭 %d"), Career.CleanRuns, Career.TotalHits));
		Row(TEXT("连洁纪录"), FString::Printf(TEXT("当前 %d 连  ·  最佳 %d 连（每连 +¥40，5 连封顶）"), Career.CleanStreak, Career.BestStreak));
				Row(TEXT("最佳用时"), FString::Printf(TEXT("重卡 %s  ·  运河 %s"), Career.BestTruck > 0.f ? *FString::Printf(TEXT("%.1f s"), Career.BestTruck) : TEXT("—"), Career.BestCanal > 0.f ? *FString::Printf(TEXT("%.1f s"), Career.BestCanal) : TEXT("—")));
		Row(TEXT("升级进度"), FString::Printf(TEXT("动力 Lv.%d  ·  油箱 Lv.%d  ·  舒适 Lv.%d"), Career.UpPower, Career.UpTank, Career.UpComfort));
		Row(TEXT("合同完成"), FString::Printf(TEXT("%d 单  ·  高速 %d 趟"), Career.CompletedContracts.Num(), Career.HighwayRuns));
		Row(TEXT("公司资产"), FString::Printf(TEXT("车辆 %d  ·  车库 %d  ·  司机 %d 名"), Career.Trucks.Num(), Career.Garages.Num(), Career.Drivers.Num()));
		auto Ach = [&](const TCHAR* Id, const TCHAR* Cond, const FString& Prog) -> FString
		{
			FString Title = Id;
			for (const TPair<FString, FString>& A : ShanhaiCareer::Achievements()) { if (A.Key == Id) { Title = A.Value; break; } }
			return FString::Printf(TEXT("%s|%s|%s|%d"), *Title, Cond, *Prog, Career.Achievements.Contains(Id) ? 1 : 0);
		};
		Ui.AchRows.Reset();
		Ui.AchRows.Add(Ach(TEXT("first_job"), TEXT("完成第一趟运输"), FString::Printf(TEXT("%d / 1"), FMath::Min(1, Career.TruckRuns + Career.CanalRuns))));
		Ui.AchRows.Add(Ach(TEXT("clean5"), TEXT("零剐蹭抵达 5 次"), FString::Printf(TEXT("%d / 5"), FMath::Min(5, Career.CleanRuns))));
		Ui.AchRows.Add(Ach(TEXT("expressway"), TEXT("完成一趟山海高速"), FString::Printf(TEXT("%d / 1"), FMath::Min(1, Career.HighwayRuns))));
		Ui.AchRows.Add(Ach(TEXT("canal_clean"), TEXT("运河三桥零磕碰抵达"), FString::Printf(TEXT("%d / 1"), Career.Achievements.Contains(TEXT("canal_clean")) ? 1 : 0)));
		Ui.AchRows.Add(Ach(TEXT("level5"), TEXT("联运等级达到 Lv.5"), FString::Printf(TEXT("Lv.%d / 5"), FMath::Min(5, Career.Level))));
		Ui.AchRows.Add(Ach(TEXT("fleet"), TEXT("拥有第二车库或第二辆车"), FString::Printf(TEXT("%d / 2"), FMath::Min(2, FMath::Max(Career.Trucks.Num(), Career.Garages.Num())))));
		Ui.AchRows.Add(Ach(TEXT("capital50k"), TEXT("营运资金达到 ¥50,000"), FString::Printf(TEXT("¥%s / 50,000"), *FText::AsNumber(FMath::Min(Career.Money, 50000)).ToString())));
		Ui.AchRows.Add(Ach(TEXT("veteran10"), TEXT("累计完成 10 趟运输"), FString::Printf(TEXT("%d / 10"), FMath::Min(10, Career.TruckRuns + Career.CanalRuns))));
		// ---- M3.5: 4 new achievements ----
		Ui.AchRows.Add(Ach(TEXT("star_collector"), TEXT("累计获得 15 颗 ★ 星"), FString::Printf(TEXT("%d / 15"), FMath::Min(15, Career.TotalStars))));
		{
			const int32 Mask = ShanhaiCareer::CompletedRouteMask(Career);
			const int32 RN = ((Mask & 1) ? 1 : 0) + ((Mask & 2) ? 1 : 0) + ((Mask & 4) ? 1 : 0) + ((Mask & 8) ? 1 : 0);
			Ui.AchRows.Add(Ach(TEXT("all_routes"), TEXT("山路/高速/海岸/城市各完成 1 单"), FString::Printf(TEXT("%d / 4"), RN)));
		}
		Ui.AchRows.Add(Ach(TEXT("clean_chain"), TEXT("连续 3 单货物完好 ≥95%"), FString::Printf(TEXT("%d / 3"), Career.Achievements.Contains(TEXT("clean_chain")) ? 3 : FMath::Min(3, Career.IntactStreak))));
		Ui.AchRows.Add(Ach(TEXT("night_owl"), TEXT("完成 3 份限时 / 夜班合同"), FString::Printf(TEXT("%d / 3"), FMath::Min(3, ShanhaiCareer::CountNightOrTimedRuns(Career)))));
		Ui.LedgerDrivers = Career.Drivers;
		return;
	}

	// M3 cargo HUD：货名 + 当前档位/告警（Result 已提前 return；Playing/Paused 走到这里）
	const FShanhaiContractDef* CargoDef = ShanhaiCareer::FindContract(Career.ActiveContract);
	Ui.CargoLabel = (CargoDef && !CargoDef->CargoName.IsEmpty()) ? CargoDef->CargoName : FString(TEXT("货物"));
	// M3.4: timed-contract HUD pill data (0 = not timed -> pill hidden)
	Ui.TimeLimit = CargoDef ? CargoDef->TimeLimit : 0.f;
	Ui.TimeBonus = CargoDef ? CargoDef->TimeBonus : 0;
	const bool bHwMedRun = (Career.ActiveContract == TEXT("hw_med"));
	// M3.5: index >= 8 = appended contracts → HUD title / origin / dest / hint copy comes from the contract definition.
	int32 ActiveIdx = INDEX_NONE;
	{
		const TArray<FShanhaiContractDef>& AllDefs = ShanhaiCareer::Contracts();
		for (int32 i = 0; i < AllDefs.Num(); ++i) { if (AllDefs[i].Id == Career.ActiveContract) { ActiveIdx = i; break; } }
	}
	const bool bExpandedRun = (ActiveIdx >= 8) && (CargoDef != nullptr);

	if (Mode == EShanhaiMode::Truck)
	{
		Ui.bHighway = bHighwayScene;
		Ui.bCity = bCityScene;
		Ui.ModeTag = bCityScene ? TEXT("城市篇  ·  山海城 SH-CT") : (bCoastalScene ? TEXT("海岸篇  ·  山海海岸 SH-C1") : (bHighwayScene ? TEXT("高速篇  ·  山海高速 SH-EX") : (bExpandedRun ? TEXT("山路篇  ·  山道茶驿 SH-M2") : TEXT("公路篇  ·  第 01 程"))));
		Ui.Title = bExpandedRun ? CargoDef->Title : (bCityScene ? (Career.ActiveContract == TEXT("city_night") ? TEXT("山海城配  ·  午夜鲜食") : TEXT("山海城配  ·  向滨江")) : (bCoastalScene ? TEXT("山海海岸  ·  向云岭") : (bHighwayScene ? (bHwMedRun ? TEXT("高速医送  ·  恒温急件") : TEXT("山海高速  ·  云岭方向")) : TEXT("冷链专线 SH-0427"))));
		Ui.StartLabel = bExpandedRun ? CargoDef->Origin : (bCityScene ? TEXT("山海城中心仓") : TEXT("海港冷链仓"));
		Ui.EndLabel = bExpandedRun ? CargoDef->Dest : (bCityScene ? TEXT("滨江生鲜门店") : TEXT("云岭配送中心"));
		const float Span = FMath::Max(1.f, Truck.DropS - Truck.StartS);
		Ui.Progress = FMath::Clamp((Truck.S - Truck.StartS) / Span, 0.f, 1.f);
		Ui.Remaining = FString::Printf(TEXT("%.2f km 剩余"), FMath::Max(0.f, (Truck.DropS - Truck.S) / 1000.f));
		Ui.Seconds = (int32)Truck.Elapsed;
		Ui.SpeedKmh = FMath::Abs(Truck.Speed) * 3.6f;
		Ui.SpeedNorm = FMath::Clamp(FMath::Abs(Truck.Speed) / 22.2f, 0.f, 1.f);
		const float Kmh = Ui.SpeedKmh;
		Ui.Gear = Truck.Speed < -0.15f ? 0 : FMath::Clamp(1 + (int32)(Kmh / 13.f), 1, 6);
		Ui.Fuel = Truck.Fuel;
		Ui.Condition = Truck.Condition;
		// ---- M3 cargo HUD ----
		Ui.Cargo = FMath::Clamp(Truck.CargoIntegrity / 100.f, 0.f, 1.f);
		Ui.CargoGrade = ShanhaiCargo::GradeOfPct(ShanhaiCargo::PctOf(Truck.CargoIntegrity));
		if (CargoDef && CargoDef->SafeSpeed > 0.f && CargoDef->TempSensitivity > 0.f && Truck.Speed > CargoDef->SafeSpeed)
		{
			Ui.CargoAlert = FString::Printf(TEXT("超速 · 限 %d km/h · 冷机升温 −%.1f%%/秒"), FMath::RoundToInt(CargoDef->SafeSpeed * 3.6f), ShanhaiCargo::OverspeedDamagePerSec(*CargoDef));
		}
		else if (Ui.CargoGrade >= 2) Ui.CargoAlert = FString::Printf(TEXT("%s重损 · 送达将扣 25%% 基础运费"), *Ui.CargoLabel);
		else if (Ui.CargoGrade == 1) Ui.CargoAlert = FString::Printf(TEXT("%s轻损 · 送达将扣 10%% 基础运费"), *Ui.CargoLabel);
		Ui.bCruise = Truck.bCruise;
		Ui.bCanInteract = Truck.bCanInteract;
		Ui.InteractText = TEXT("按 E 靠台卸货  ·  结算运费");
		Ui.ViewName = (View == EShanhaiView::Chase) ? TEXT("第三人称 · 追尾") : (View == EShanhaiView::Close) ? TEXT("第三人称 · 侧后近景") : TEXT("第一人称 · 驾驶室");
		if (bCityScene)
		{
			if (Truck.bCanInteract) Ui.Hint = TEXT("已停入城配月台 · 按 E 交付生鲜");
			else if (Truck.S > Truck.DropS - 150.f) Ui.Hint = TEXT("即将抵达滨江生鲜门店 · 靠右驶入金色城配月台");
			else if (Truck.S > Truck.StartS + 110.f) Ui.Hint = TEXT("沿中心大道穿过山海城 · 留意路口信号与车流");
			else if (Career.ActiveContract == TEXT("city_night")) Ui.Hint = TEXT("山海城配 · 午夜鲜食 · 限时 85 秒内送达可拿时效奖");
			else if (CargoDef && CargoDef->TimeLimit > 0.f) Ui.Hint = FString::Printf(TEXT("限时 %d 秒内送达可拿时效奖"), (int32)CargoDef->TimeLimit);
			else Ui.Hint = TEXT("山海城配 · 从中心仓驶向滨江生鲜 · 不必赶时间");
		}
		else if (bCoastalScene)
		{
			if (Truck.bCanInteract) Ui.Hint = TEXT("已停入卸货泊位 · 按 E 靠台卸货");
			else if (Truck.S > Truck.DropS - 140.f) Ui.Hint = bExpandedRun ? FString::Printf(TEXT("即将抵达%s · 靠右驶入金色泊位"), *CargoDef->Dest) : FString(TEXT("即将抵达云岭配送中心 · 靠右驶入金色泊位"));
			else if (Truck.S > Truck.StartS + 160.f) Ui.Hint = TEXT("沿海岸线前行 · 左侧是海 · 留意对向车流");
			else Ui.Hint = bExpandedRun ? FString(TEXT("沿海岸线前行 · 平顺驾驶冲三星")) : FString(TEXT("山海海岸 · 海风鲜运专线 · 不必赶时间"));
		}
		else if (bHighwayScene)
		{
			if (Truck.bCanInteract) Ui.Hint = TEXT("已停入云岭服务区泊位 · 按 E 靠台卸货");
			else if (Truck.S > Truck.DropS - 160.f) Ui.Hint = TEXT("即将抵达云岭服务区 · 减速靠右驶入泊位");
			else if (Truck.S > Truck.StartS + 160.f) Ui.Hint = TEXT("沿山海高速前往云岭 · 留意右侧慢车与对向车流");
			else Ui.Hint = bHwMedRun ? TEXT("高速医送 · 限时 80 秒 · 定速 50 km/h 可保冷") : (bExpandedRun ? FString(TEXT("山海高速 · 平顺驾驶冲三星")) : FString(TEXT("山海高速 · 双向四车道 · 不必赶时间")));
		}
		else
		{
			if (Truck.bCanInteract) Ui.Hint = TEXT("已停入卸货泊位 · 按 E 靠台卸货");
			else if (Truck.S > Truck.DropS - 120.f) Ui.Hint = bExpandedRun ? FString::Printf(TEXT("即将抵达%s · 靠右驶入金色泊位"), *CargoDef->Dest) : FString(TEXT("即将抵达云岭配送中心 · 靠右驶入金色泊位"));
			else if (Truck.S > Truck.StartS + 220.f) Ui.Hint = TEXT("靠右行驶 · 留意前方慢车与对向车流");
			else Ui.Hint = bExpandedRun ? FString(TEXT("沿山道前行 · 平顺驾驶冲三星")) : FString(TEXT("沿山海干线前往云岭镇 · 不必赶时间"));
		}
	}
	// ---- M4 world HUD copy: title / mode tag / origin → destination / hint come from the active world zone ----
	if (bWorldMode && State == EShanhaiState::Playing && Mode == EShanhaiMode::Truck && WorldRt.Zones.Num() > 0)
	{
		const int32 SegIdx = WorldSegAt(Truck.S);
		const FShanhaiActiveZone& Z = WorldRt.Zones[FMath::Clamp(SegIdx, 0, WorldRt.Zones.Num() - 1)];
		const float LocalS = Z.bReversed ? (Z.LocalS1 - (Truck.S - Z.S0)) : (Z.LocalS0 + (Truck.S - Z.S0));
		const FShanhaiCityRecipe* WC = WorldCityAt(Truck.S);
		const FShanhaiCorridorRecipe* WK = WorldCorridorAt(Truck.S);
		const FShanhaiCityRecipe* WA = ShanhaiWorld::FindCity(WorldRt.CurrentCityId);
		const FShanhaiCityRecipe* WB = ShanhaiWorld::FindCity(WorldRt.DestCityId);
		const FShanhaiWorldPoi* Dp = nullptr;
		FString HubName, JourneyHub;
		for (const FShanhaiWorldPoi& P : WorldRt.Pois)
		{
			if (FMath::Abs(P.CompS - Truck.DropS) < 0.5f) { Dp = &P; }
			if (P.Type == TEXT("depot") && P.CityId == Z.Id && HubName.IsEmpty()) { HubName = P.Name; }
			if (P.Type == TEXT("depot") && P.CityId == WorldRt.CurrentCityId && JourneyHub.IsEmpty()) { JourneyHub = P.Name; }
		}
		const bool bJourney = (WorldRt.SessionKind == TEXT("journey"));
		const FString WeatherNow = Weather.HudLabel();
		FString Where;
		if (WC)
		{
			FString Dist = WC->Districts.Num() > 0 ? WC->Districts[0].Name : WC->Tagline;
			for (const FShanhaiDistrictDef& D : WC->Districts) { if (LocalS >= D.S0 && LocalS <= D.S1) { Dist = D.Name; break; } }
			Where = FString::Printf(TEXT("%s · %s"), *WC->Name, *Dist);
			Ui.Title = FString::Printf(TEXT("%s  ·  %s"), *WC->Name, *Dist);
			Ui.ModeTag = bJourney
				? FString::Printf(TEXT("M5 联运  ·  连续世界  ·  %s → %s  ·  %s"), WA ? *WA->Name : TEXT(""), WB ? *WB->Name : TEXT(""), *WeatherNow)
				: FString::Printf(TEXT("M5 联运  ·  城市  ·  %s  ·  %s"), *WC->EnName, *WeatherNow);
			// journey: origin hub -> destination bay; city-only: hub -> delivery (CQ exits from its hub) or 入城口 -> hub (XA / CD enter the city)
			if (bJourney) { Ui.StartLabel = JourneyHub.IsEmpty() ? (WA ? WA->Name : WC->Name) : JourneyHub; }
			else { Ui.StartLabel = WC->bExitDirection ? (HubName.IsEmpty() ? WC->Name : HubName) : (WC->Name + TEXT(" · 入城口")); }
			Ui.EndLabel = Dp ? Dp->Name : (bJourney && WB ? WB->Name : WC->Tagline);
		}
		else if (WK)
		{
			FString FeatureName;
			for (const FShanhaiCorridorFeatureDef& F : WK->Features)
			{
				if (LocalS >= F.S0 - 14.f && LocalS <= F.S1 + 60.f) { FeatureName = F.Name; if (LocalS <= F.S1 + 20.f) { break; } }
			}
			Ui.Title = FeatureName.IsEmpty() ? FString::Printf(TEXT("%s  ·  城际走廊"), *WK->Name) : FString::Printf(TEXT("%s  ·  %s"), *WK->Name, *FeatureName);
			Where = Ui.Title;
			Ui.ModeTag = bJourney
				? FString::Printf(TEXT("M5 联运  ·  连续世界  ·  %s → %s  ·  %s"), WA ? *WA->Name : TEXT(""), WB ? *WB->Name : TEXT(""), *WeatherNow)
				: FString::Printf(TEXT("M5 联运  ·  城际走廊  ·  %s  ·  %s"), *WK->Name, *WeatherNow);
			const FShanhaiCityRecipe* KF = ShanhaiWorld::FindCity(WK->FromCity);
			const FShanhaiCityRecipe* KT = ShanhaiWorld::FindCity(WK->ToCity);
			Ui.StartLabel = bJourney ? (JourneyHub.IsEmpty() ? (WA ? WA->Name : WK->Name) : JourneyHub) : (KF ? KF->Name : WK->Name);
			Ui.EndLabel = Dp ? Dp->Name : (KT ? KT->Name : WK->Name);
		}
		Ui.WorldZoneLabel = Where;
		Ui.WorldJourneyLabel = bJourney && WA && WB
			? FString::Printf(TEXT("%s → %s  ·  约 %.1f km  ·  %s"), *WA->Name, *WB->Name, FMath::Max(0.f, TruckRoute.Length / 1000.f), *WeatherNow)
			: FString::Printf(TEXT("%s  ·  %s"), *Where, *WeatherNow);
		// world-aware driving hint (kept short: the same line is also drawn inside the top-left progress panel next to "剩余 km")
		if (Truck.bCanInteract) { Ui.Hint = FString::Printf(TEXT("已停靠 %s · 按 E 结算"), Dp ? *Dp->Name : TEXT("停靠位")); }
		else if (Truck.S > Truck.DropS - 150.f && Truck.S <= Truck.DropS + 30.f) { Ui.Hint = FString::Printf(TEXT("即将抵达 %s · 靠右停靠"), Dp ? *Dp->Name : TEXT("目的地")); }
		else if (WK) { Ui.Hint = FString::Printf(TEXT("沿 %s 前行 · 靠右行驶"), *WK->Name); }
		else if (WC) { Ui.Hint = FString::Printf(TEXT("%s · 靠右停靠位装卸"), *WC->Tagline); }
		Ui.InteractText = TEXT("按 E 靠台卸货  ·  结算运费");
	}
}

// =====================================================================================================================
//  SAVE
// =====================================================================================================================
void AShanhaiGameMode::LoadProgress()
{
	const FString File = FPaths::ProjectSavedDir() / TEXT("shanhai_save.txt");
	FString Raw;
	if (FFileHelper::LoadFileToString(Raw, *File))
	{
		TArray<FString> Lines;
		Raw.ParseIntoArrayLines(Lines);
		if (Lines.Num() >= 5)
		{
			Money = FCString::Atoi(*Lines[0]);
			TruckRuns = FCString::Atoi(*Lines[1]);
			CanalRuns = FCString::Atoi(*Lines[2]);
			BestTruck = FCString::Atof(*Lines[3]);
			BestCanal = FCString::Atof(*Lines[4]);
			if (Money < 0) Money = 17156;
		}
	}
}

void AShanhaiGameMode::SaveProgress()
{
	const FString File = FPaths::ProjectSavedDir() / TEXT("shanhai_save.txt");
	const FString Raw = FString::Printf(TEXT("%d\n%d\n%d\n%.2f\n%.2f\n"), Money, TruckRuns, CanalRuns, BestTruck, BestCanal);
	FFileHelper::SaveStringToFile(Raw, *File);
}

// =====================================================================================================================
//  COCKPIT SETTINGS (F4), MOUSE LOOK SETTINGS & PROCEDURAL AUDIO
// =====================================================================================================================
void AShanhaiGameMode::ToggleSeatMenu()
{
	bSeatMenu = !bSeatMenu;
	if (bSeatMenu)
	{
		SeatSel = 0;
	}
	else
	{
		SaveCockpitSettings();
	}
	if (SndClick) UGameplayStatics::PlaySound2D(this, SndClick, 0.45f * MasterVolume, 1.f);
}

void AShanhaiGameMode::AdjustSeat(int32 Sel, float Dir)
{
	switch (Sel)
	{
	case 0: SeatFov = FMath::Clamp(SeatFov + Dir * 2.f, 55.f, 105.f); break;
	case 1: SeatForward = FMath::Clamp(SeatForward + Dir * 2.f, -35.f, 25.f); break;
	case 2: SeatHeight = FMath::Clamp(SeatHeight + Dir * 1.f, -18.f, 12.f); break;
	case 3: SeatLateral = FMath::Clamp(SeatLateral + Dir * 1.f, -20.f, 20.f); break;
	case 4: SeatPitch = FMath::Clamp(FMath::RoundToFloat((SeatPitch + Dir * 0.5f) * 2.f) * 0.5f, -12.f, 6.f); break;
	case 5: SeatHorizon = FMath::Clamp(SeatHorizon + Dir * 0.1f, 0.f, 1.f); break;
	default: break;
	}
	if (SndClick) UGameplayStatics::PlaySound2D(this, SndClick, 0.35f * MasterVolume, 0.9f + 0.25f * Dir);
	SaveCockpitSettings();
}

void AShanhaiGameMode::ResetSeatSettings()
{
	SeatFov = 96.f; SeatForward = 0.f; SeatHeight = 0.f; SeatLateral = 0.f; SeatPitch = -2.5f; SeatHorizon = 0.f;
	ShowToast(TEXT("驾驶座已恢复默认"), TEXT("FOV 96°  ·  默认坐姿  ·  俯仰 -2.5°"), Amber, 1.8f);
	SaveCockpitSettings();
}

void AShanhaiGameMode::LoadCockpitSettings()
{
	const FString File = FPaths::ProjectSavedDir() / TEXT("shanhai_cockpit.txt");
	FString Raw;
	if (!FFileHelper::LoadFileToString(Raw, *File))
	{
		return;
	}
	TArray<FString> Lines;
	Raw.ParseIntoArrayLines(Lines, true);
	int32 Layout = 0;
	for (const FString& L : Lines)
	{
		FParse::Value(*L, TEXT("Fov="), SeatFov);
		FParse::Value(*L, TEXT("Forward="), SeatForward);
		FParse::Value(*L, TEXT("Height="), SeatHeight);
		FParse::Value(*L, TEXT("Lateral="), SeatLateral);
		FParse::Value(*L, TEXT("Pitch="), SeatPitch);
		FParse::Value(*L, TEXT("Horizon="), SeatHorizon);
		FParse::Value(*L, TEXT("Volume="), MasterVolume);
		FParse::Value(*L, TEXT("Layout="), Layout);
	}
	// Layout 2 (0.10.x wide cab framing): pre-M5 first-person settings were tuned for the old rear/high eye;
	// reset those seat fields once so an existing shanhai_cockpit.txt cannot keep the cramped view, keep volume.
	if (Layout < 2)
	{
		SeatFov = 96.f; SeatForward = 0.f; SeatHeight = 0.f; SeatLateral = 0.f; SeatPitch = -2.5f; SeatHorizon = 0.f;
	}
	SeatFov = FMath::Clamp(SeatFov, 55.f, 105.f);
	SeatForward = FMath::Clamp(SeatForward, -35.f, 25.f);
	SeatHeight = FMath::Clamp(SeatHeight, -18.f, 12.f);
	SeatLateral = FMath::Clamp(SeatLateral, -20.f, 20.f);
	SeatPitch = FMath::Clamp(SeatPitch, -12.f, 6.f);
	SeatHorizon = FMath::Clamp(SeatHorizon, 0.f, 1.f);
	MasterVolume = FMath::Clamp(MasterVolume, 0.f, 1.f);
	UE_LOG(LogTemp, Display, TEXT("[Shanhai] Cockpit settings loaded: Layout=%d Fov=%.0f Forward=%.0f Height=%.0f Lateral=%.0f Pitch=%.1f (eye %.0f,%.0f,%.0f)"),
		Layout, SeatFov, SeatForward, SeatHeight, SeatLateral, SeatPitch, 58.f + SeatLateral, 195.f - SeatForward, 278.f + SeatHeight);
}

void AShanhaiGameMode::SaveCockpitSettings()
{
	const FString File = FPaths::ProjectSavedDir() / TEXT("shanhai_cockpit.txt");
	FString Out = FString::Printf(TEXT("Fov=%.2f\nForward=%.2f\nHeight=%.2f\nLateral=%.2f\nPitch=%.2f\nHorizon=%.2f\nVolume=%.2f\nLayout=2\n"),
		SeatFov, SeatForward, SeatHeight, SeatLateral, SeatPitch, SeatHorizon, MasterVolume);
	FFileHelper::SaveStringToFile(Out, *File);
}

void AShanhaiGameMode::CycleMasterVolume()
{
	// 0 -> 35 -> 70 -> 100 -> 0
	if (MasterVolume < 0.05f) MasterVolume = 0.35f;
	else if (MasterVolume < 0.5f) MasterVolume = 0.70f;
	else if (MasterVolume < 0.85f) MasterVolume = 1.0f;
	else MasterVolume = 0.f;
	// M3.3: the M key and the O settings panel edit the same saved value (Career.Volume 0..100).
	Career.Volume = FMath::Clamp(FMath::RoundToInt(MasterVolume * 100.f), 0, 100);
	SaveCareer(TEXT("master_volume_key"));
	if (MasterVolume <= 0.001f)
	{
		ShowToast(TEXT("已静音"), TEXT("按 M 恢复音量"), Teal, 1.4f);
	}
	else
	{
		ShowToast(FString::Printf(TEXT("音量 %d%%"), FMath::RoundToInt(MasterVolume * 100.f)), TEXT("按 M 切换  ·  0 / 35 / 70 / 100%"), Teal, 1.4f);
	}
	SaveCockpitSettings();
}

// =====================================================================================================================
//  M3.3: FIRST-RUN ONBOARDING + SETTINGS PANEL
// =====================================================================================================================
void AShanhaiGameMode::DismissOnboarding()
{
	if (Career.Onboarding >= 1)
	{
		return;
	}
	Career.Onboarding = 1;
	const bool bSaved = SaveCareer(TEXT("onboarding")); // M5.2 atomic save (also writes onboarding=1 into shanhai_career.json)
	if (SndClick) UGameplayStatics::PlaySound2D(this, SndClick, 0.42f * MasterVolume, 1.06f);
	ShowToast(TEXT("欢迎加入山海联运"), TEXT("按 G 进入车库接单 · 按 O 可随时打开设置（画质 / 音量）"), Amber, 2.6f);
	UE_LOG(LogTemp, Display, TEXT("[Shanhai] Onboarding dismissed -> onboarding=%d (save %s)"), Career.Onboarding, bSaved ? TEXT("ok") : TEXT("FAILED"));
}

void AShanhaiGameMode::OpenSettings()
{
	if (bSettingsOpen)
	{
		return;
	}
	if (State == EShanhaiState::Menu && Career.Onboarding < 1)
	{
		return; // the welcome card owns the menu until dismissed
	}
	if (State != EShanhaiState::Menu && State != EShanhaiState::Paused)
	{
		return;
	}
	bSettingsOpen = true;
	SettingsSel = 0;
	bPrevSetUp = bPrevSetDown = bPrevSetLeft = bPrevSetRight = false;
	if (SndClick) UGameplayStatics::PlaySound2D(this, SndClick, 0.40f * MasterVolume, 1.08f);
	UE_LOG(LogTemp, Display, TEXT("[Shanhai] Settings opened (state=%d) quality=%d volume=%d%%"), (int32)State, Career.Quality, FMath::RoundToInt(MasterVolume * 100.f));
}

void AShanhaiGameMode::CloseSettings()
{
	if (!bSettingsOpen)
	{
		return;
	}
	bSettingsOpen = false;
	if (SndClick) UGameplayStatics::PlaySound2D(this, SndClick, 0.36f * MasterVolume, 0.92f);
	UE_LOG(LogTemp, Display, TEXT("[Shanhai] Settings closed quality=%d volume=%d%%"), Career.Quality, FMath::RoundToInt(MasterVolume * 100.f));
}

void AShanhaiGameMode::SetQualitySetting(int32 Q)
{
	Q = FMath::Clamp(Q, 0, 2);
	Career.Quality = Q;
	QualityPreset = Q;
	Bench.ApplyPreset(GetWorld(), QualityPreset); // live: shadows / screen %% / post-process tier change immediately
	if (SndClick) UGameplayStatics::PlaySound2D(this, SndClick, 0.34f * MasterVolume, Q == 2 ? 1.12f : 0.96f);
	const TCHAR* Name = (Q == 0) ? TEXT("高") : (Q == 1 ? TEXT("中") : TEXT("低"));
	ShowToast(FString::Printf(TEXT("画质预设 · %s"), Name), TEXT("已立即生效并写入全局设置"), Amber, 1.8f);
	// M5: settings are GLOBAL across the 3 save slots (shanhai_settings.json) — never written into a slot's career.
	ShanhaiSaveSlots::SaveGlobalSettings(FPaths::ProjectSavedDir(), Career.Quality, Career.Volume, Career.Onboarding);
	const bool bSaved = (AutoScript != EAutoScript::None || CurrentSlot >= 1) ? SaveCareer(TEXT("settings_quality")) : true;
	UE_LOG(LogTemp, Display, TEXT("[Shanhai] Settings quality -> %d (%s) saved=%d"), Q, (Q == 0 ? TEXT("High") : (Q == 1 ? TEXT("Medium") : TEXT("Low"))), bSaved ? 1 : 0);
}

void AShanhaiGameMode::SetVolumeSetting(int32 Pct)
{
	Pct = FMath::Clamp(FMath::RoundToInt((float)Pct / 5.f) * 5, 0, 100);
	Career.Volume = Pct;
	MasterVolume = (float)Pct / 100.f; // live: UpdateAudio multiplies every channel by MasterVolume
	if (SndClick && MasterVolume > 0.001f) UGameplayStatics::PlaySound2D(this, SndClick, 0.42f * MasterVolume, 1.04f);
	ShowToast(FString::Printf(TEXT("主音量 · %d%%"), Pct), TEXT("已立即生效并写入全局设置"), Teal, 1.5f);
	ShanhaiSaveSlots::SaveGlobalSettings(FPaths::ProjectSavedDir(), Career.Quality, Career.Volume, Career.Onboarding);
	const bool bSaved = (AutoScript != EAutoScript::None || CurrentSlot >= 1) ? SaveCareer(TEXT("settings_volume")) : true;
	UE_LOG(LogTemp, Display, TEXT("[Shanhai] Settings volume -> %d%% (master=%.2f) saved=%d"), Pct, MasterVolume, bSaved ? 1 : 0);
}

void AShanhaiGameMode::AdjustSetting(int32 Sel, int32 Dir)
{
	if (Sel == 0)
	{
		// UI pills are 低 / 中 / 高 left → right = preset index 2 / 1 / 0, so "right" (Dir=+1) moves toward High.
		SetQualitySetting(FMath::Clamp(Career.Quality - Dir, 0, 2));
	}
	else if (Sel == 1)
	{
		SetVolumeSetting(Career.Volume + Dir * 10);
	}
	else if (Sel == 2)
	{
		// Order shown by the pills: 自动(-1) → 晴(0) → 雨(1) → 雾(2); Dir=+1 moves right.
		const int32 Idx = FMath::Clamp(Career.WeatherMode, -1, 2) + 1;
		SetWeatherModeSetting((Idx + Dir + 4) % 4 - 1);
	}
	// Rows 3 (驾驶座视角) and 4 (键位) are read-only notes: A/D does nothing.
}

void AShanhaiGameMode::SetWeatherModeSetting(int32 NewMode)
{
	NewMode = FMath::Clamp(NewMode, -1, 2);
	Career.WeatherMode = NewMode;
	const TCHAR* Name = (NewMode == 0) ? TEXT("锁定晴天") : (NewMode == 1 ? TEXT("锁定雨天") : (NewMode == 2 ? TEXT("锁定雾天") : TEXT("自动天气")));
	const TCHAR* Sub = (NewMode < 0) ? TEXT("恢复按存档种子与游戏日自动变化") : TEXT("已立即生效并写入当前存档槽（可用控制台 ShanhaiWeather.SetMode 恢复自动）");
	if (SndClick) UGameplayStatics::PlaySound2D(this, SndClick, NewMode == 1 ? 0.34f : 0.42f * MasterVolume, 1.02f);
	ShowToast(FString::Printf(TEXT("天气 · %s"), Name), Sub, NewMode == 1 ? Teal : Amber, 2.2f);
	// M5: weather lock is a per-slot gameplay field (each save has its own seed/schedule); global file only carries quality/volume/onboarding.
	const bool bSaved = (AutoScript != EAutoScript::None || CurrentSlot >= 1) ? SaveCareer(TEXT("settings_weather")) : true;
	UE_LOG(LogTemp, Display, TEXT("[Shanhai] Settings weatherMode -> %d (%s) saved=%d slot=%d"), NewMode, Name, bSaved ? 1 : 0, CurrentSlot);
}

void AShanhaiGameMode::InitAudio()
{
	if (bAudioBuilt)
	{
		return;
	}
	bAudioBuilt = true;
	auto LoadSnd = [](const TCHAR* N) -> USoundBase*
	{
		return LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/Shanhai/Audio/%s.%s"), N, N));
	};
	SndEngine = LoadSnd(TEXT("SW_Engine"));
	SndRoad = LoadSnd(TEXT("SW_Road"));
	SndHorn = LoadSnd(TEXT("SW_Horn"));
	SndChime = LoadSnd(TEXT("SW_Chime"));
	SndClick = LoadSnd(TEXT("SW_Click"));
	if (!SndEngine)
	{
		UE_LOG(LogTemp, Warning, TEXT("[Shanhai] Audio assets not found under /Game/Shanhai/Audio — run unreal/scripts/import_audio.py"));
		return;
	}
	auto MakeLoop = [this](USoundBase* S, const TCHAR* N) -> UAudioComponent*
	{
		if (!S)
		{
			return nullptr;
		}
		UAudioComponent* AC = NewObject<UAudioComponent>(this, N);
		AC->bAutoDestroy = false;
		AC->bAllowSpatialization = false;
		AC->SetSound(S);
		AC->RegisterComponentWithWorld(GetWorld());
		AC->SetVolumeMultiplier(0.001f);
		AC->Play();
		return AC;
	};
	AudEngine = MakeLoop(SndEngine, TEXT("AudEngine"));
	AudRoad = MakeLoop(SndRoad, TEXT("AudRoad"));
	UE_LOG(LogTemp, Display, TEXT("[Shanhai] Audio ready: engine=%d road=%d horn=%d chime=%d click=%d"),
		SndEngine ? 1 : 0, SndRoad ? 1 : 0, SndHorn ? 1 : 0, SndChime ? 1 : 0, SndClick ? 1 : 0);
}

void AShanhaiGameMode::UpdateAudio(float Dt)
{
	if (!bAudioBuilt)
	{
		return;
	}
	float Eng = 0.f, Road = 0.f, EngPitch = 1.f, RoadPitch = 1.f;
	const bool bAuto = AutoScript != EAutoScript::None;
	if (State == EShanhaiState::Menu || State == EShanhaiState::Garage || State == EShanhaiState::Ledger || State == EShanhaiState::Map)
	{
		Eng = 0.15f; Road = 0.05f; EngPitch = 0.72f; RoadPitch = 0.85f; // menu backdrop: truck idles behind the city-select UI
	}
	else if (State == EShanhaiState::Playing || State == EShanhaiState::Result)
	{
		const float Duck = (State == EShanhaiState::Result) ? 0.45f : 1.f;
		const float Sp = FMath::Clamp(FMath::Abs(Truck.Speed) / 22.2f, 0.f, 1.f);
		const float Th = bAuto ? FMath::Clamp(AutoThrottle, 0.f, 1.f) : (bInThrottle ? 1.f : 0.f);
		Eng = (0.23f + 0.24f * Th + 0.12f * Sp) * Duck;
		EngPitch = 0.70f + 0.66f * Sp + 0.10f * Th;
		Road = (0.05f + 0.34f * Sp) * Duck;
		RoadPitch = 0.82f + 0.36f * Sp;
	}
	// State == Paused: targets stay 0 -> everything fades out.
	EngVolSm = FMath::FInterpTo(EngVolSm, Eng * MasterVolume, Dt, 3.2f);
	RoadVolSm = FMath::FInterpTo(RoadVolSm, Road * MasterVolume, Dt, 3.2f);
	if (AudEngine) { AudEngine->SetVolumeMultiplier(FMath::Max(EngVolSm, 0.0001f)); AudEngine->SetPitchMultiplier(FMath::Clamp(EngPitch, 0.55f, 1.85f)); }
	if (AudRoad) { AudRoad->SetVolumeMultiplier(FMath::Max(RoadVolSm, 0.0001f)); AudRoad->SetPitchMultiplier(FMath::Clamp(RoadPitch, 0.7f, 1.35f)); }
}
