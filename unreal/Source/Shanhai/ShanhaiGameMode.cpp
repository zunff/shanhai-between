// Copyright (c) 2026 Shanhai Between. All Rights Reserved.
// Core shell: environment actors, stage component helpers, input, UI state, save data, transitions.

#include "ShanhaiGameMode.h"
#include "ShanhaiAssets.h"
#include "ShanhaiMesh.h"
#include "ShanhaiUI.h"

#include "Camera/CameraActor.h"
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

	const FString Script = FCommandLine::IsInitialized() ? FParse::Value(FCommandLine::Get(), TEXT("ShanhaiScript="), AutoName) ? AutoName : FString() : FString();
	if (AutoName == TEXT("shots")) AutoScript = EAutoScript::Shots;
	else if (AutoName == TEXT("test")) AutoScript = EAutoScript::Test;
	else AutoScript = EAutoScript::None;

	InitEnvironmentActors();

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

	EnterMenu(EShanhaiMode::Truck);
	UE_LOG(LogTemp, Display, TEXT("[Shanhai] BeginPlay done. Script=%s"), *AutoName);
}

void AShanhaiGameMode::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (GEngine && GEngine->GameViewport && OverlayWidget.IsValid())
	{
		GEngine->GameViewport->RemoveViewportWidgetContent(OverlayWidget.ToSharedRef());
	}
	OverlayWidget.Reset();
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

	// ------------------------------------------------------------- gameplay tick (player or autopilot inputs)
	if (State == EShanhaiState::Playing)
	{
		const bool bAuto = (AutoScript != EAutoScript::None);
		const float Th = bAuto ? AutoThrottle : (bInThrottle ? 1.f : 0.f);
		const float Br = bAuto ? AutoBrake : (bInBrake ? 1.f : 0.f);
		const float St = bAuto ? AutoSteer : ((bInRight ? 1.f : 0.f) - (bInLeft ? 1.f : 0.f));
		const bool bHB = bAuto ? false : bInHandbrake;
		if (Mode == EShanhaiMode::Truck)
		{
			TickTruck(Dt, Th, Br, St, bHB);
			UpdateTruckVisuals(Dt);
			UpdateTruckCamera(Dt);
			if (!bAuto && bInInteract && Truck.bCanInteract)
			{
				FinishRun();
			}
		}
		else
		{
			TickCanal(Dt, Th, Br, St);
			UpdateCanalVisuals(Dt);
			UpdateCanalCamera(Dt);
			if (!bAuto && bInInteract && Canal.bCanInteract)
			{
				FinishRun();
			}
		}
	}
	else if (State == EShanhaiState::Menu)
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

	RefreshUi(Dt);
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
	BoatRoot = nullptr; BoatExtGroup = nullptr; BoatIntGroup = nullptr; BoatRadarPivot = nullptr; BoatFlagPivot = nullptr; BoatHelmPivot = nullptr; WhHelmPivot = nullptr;
	CabLight = nullptr; WhLightA = nullptr; WhLightB = nullptr; WhLightC = nullptr;
	TruckWheels.Reset(); TrailerWheels.Reset();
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
	State = EShanhaiState::Menu;
	MenuBackdrop = Backdrop;
	Mode = Backdrop;
	MenuHover = Backdrop;
	View = EShanhaiView::Chase;
	ClearStage();
	bCamInit = false; MenuTime = 0.f;
	if (Backdrop == EShanhaiMode::Truck)
	{
		BuildTruckWorld();
		ResetTruckSim();
		UpdateTruckVisuals(0.f);
	}
	else
	{
		BuildCanalWorld();
		ResetCanalSim();
		UpdateCanalVisuals(0.f);
	}
	ApplyMood(Backdrop);
	if (PC) { PC->bShowMouseCursor = true; }
}

void AShanhaiGameMode::StartMode(EShanhaiMode InMode)
{
	State = EShanhaiState::Playing;
	Mode = InMode;
	View = EShanhaiView::Chase;
	bCamInit = false;
	PlayTime = 0.f; ShakeAmt = 0.f;
	ClearStage();
	if (InMode == EShanhaiMode::Truck)
	{
		BuildTruckWorld();
		ResetTruckSim();
		ShowToast(TEXT("冷链专线 SH-0427 · 出发"), TEXT("海港冷链仓 → 云岭配送中心  ·  约 1.4 km"), Amber, 3.6f);
	}
	else
	{
		BuildCanalWorld();
		ResetCanalSim();
		ShowToast(TEXT("枫桥号 · 午后航班解缆"), TEXT("穿过三座古桥  ·  靠泊枫桥码头  ·  约 0.65 km"), Teal, 3.6f);
	}
	ApplyMood(InMode);
	if (PC) { PC->bShowMouseCursor = false; }
	HintOverride.Reset();
}

void AShanhaiGameMode::RestartMode()
{
	if (State == EShanhaiState::Result || State == EShanhaiState::Paused)
	{
		StartMode(Mode);
	}
}

void AShanhaiGameMode::TogglePause()
{
	if (State == EShanhaiState::Playing)
	{
		PausedFrom = State;
		State = EShanhaiState::Paused;
		if (PC) PC->bShowMouseCursor = true;
	}
	else if (State == EShanhaiState::Paused)
	{
		State = EShanhaiState::Playing;
		if (PC) PC->bShowMouseCursor = false;
	}
}

void AShanhaiGameMode::ToggleView()
{
	CycleView();
}

void AShanhaiGameMode::CycleView()
{
	if (State != EShanhaiState::Playing)
	{
		return;
	}
	if (Mode == EShanhaiMode::Truck)
	{
		View = (View == EShanhaiView::Chase) ? EShanhaiView::Close : (View == EShanhaiView::Close) ? EShanhaiView::First : EShanhaiView::Chase;
	}
	else
	{
		View = (View == EShanhaiView::Chase) ? EShanhaiView::Close : (View == EShanhaiView::Close) ? EShanhaiView::First : EShanhaiView::Chase;
	}
	bCamInit = false;
	if (Mode == EShanhaiMode::Truck)
	{
		if (TruckExtGroup) TruckExtGroup->SetVisibility(View != EShanhaiView::First, true);
		if (TrailerRoot) TrailerRoot->SetVisibility(View != EShanhaiView::First, true);
		if (TruckIntGroup) TruckIntGroup->SetVisibility(View == EShanhaiView::First, true);
	}
	else
	{
		if (BoatExtGroup) BoatExtGroup->SetVisibility(View != EShanhaiView::First, true);
		if (BoatIntGroup) BoatIntGroup->SetVisibility(View == EShanhaiView::First, true);
	}
	const TCHAR* VName = (View == EShanhaiView::Chase) ? TEXT("第三人称 · 追尾") : (View == EShanhaiView::Close) ? (Mode == EShanhaiMode::Truck ? TEXT("第三人称 · 侧后近景") : TEXT("第三人称 · 高位全景")) : (Mode == EShanhaiMode::Truck ? TEXT("第一人称 · 驾驶室") : TEXT("第一人称 · 驾驶舱"));
	ShowToast(VName, TEXT(""), Mode == EShanhaiMode::Truck ? Amber : Teal, 1.5f);
}

void AShanhaiGameMode::FinishRun()
{
	if (State != EShanhaiState::Playing)
	{
		return;
	}
	State = EShanhaiState::Result;
	if (PC) PC->bShowMouseCursor = true;
	if (Mode == EShanhaiMode::Truck)
	{
		const int32 Hits = Truck.Hits;
		Grade = (Hits == 0) ? FString(TEXT("S")) : (Hits <= 2 ? FString(TEXT("A")) : FString(TEXT("B")));
		ResultTitle = (Hits == 0) ? FString(TEXT("丝滑抵达")) : (Hits <= 2 ? FString(TEXT("稳稳抵达")) : FString(TEXT("平安抵达")));
		ResultSub = TEXT("冷链专线 SH-0427  ·  云岭配送中心 已签收");
		Reward = 1680 + (Hits == 0 ? 420 : (Hits <= 2 ? 180 : 0));
		Money += Reward;
		TruckRuns++;
		BestTruck = (BestTruck <= 0.f) ? Truck.Elapsed : FMath::Min(BestTruck, Truck.Elapsed);
		ResultStats = {
			FString::Printf(TEXT("用时|%02d:%02d"), (int32)Truck.Elapsed / 60, ((int32)Truck.Elapsed) % 60),
			FString::Printf(TEXT("剐蹭次数|%d 次"), Hits),
			FString::Printf(TEXT("车况|%d%%"), FMath::RoundToInt(Truck.Condition * 100.f)),
			FString::Printf(TEXT("燃油|%d%%"), FMath::RoundToInt(Truck.Fuel * 100.f))
		};
	}
	else
	{
		const int32 Hits = Canal.Hits;
		Grade = (Hits == 0) ? FString(TEXT("S")) : (Hits <= 2 ? FString(TEXT("A")) : FString(TEXT("B")));
		ResultTitle = (Hits == 0) ? FString(TEXT("丝滑靠泊")) : (Hits <= 2 ? FString(TEXT("稳妥靠泊")) : FString(TEXT("平安靠泊")));
		ResultSub = TEXT("枫桥号  ·  午后航班  ·  枫桥码头 已系缆");
		Reward = 1280 + (Hits == 0 ? 360 : (Hits <= 2 ? 120 : 0));
		Money += Reward;
		CanalRuns++;
		BestCanal = (BestCanal <= 0.f) ? Canal.Elapsed : FMath::Min(BestCanal, Canal.Elapsed);
		Canal.StageDone[3] = true;
		ResultStats = {
			FString::Printf(TEXT("用时|%02d:%02d"), (int32)Canal.Elapsed / 60, ((int32)Canal.Elapsed) % 60),
			FString::Printf(TEXT("磕碰次数|%d 次"), Hits),
			FString::Printf(TEXT("船体|%d%%"), FMath::RoundToInt(Canal.Hull * 100.f)),
			FString::Printf(TEXT("三桥通过|%d / 3"), (Canal.StageDone[0] ? 1 : 0) + (Canal.StageDone[1] ? 1 : 0) + (Canal.StageDone[2] ? 1 : 0))
		};
	}
	SaveProgress();
}

void AShanhaiGameMode::ReturnToMenu()
{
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

	bool bC = false, bEsc = false, bR = false, bEnter = false, bSpace = false, bOne = false, bTwo = false, bM = false;
	EdgePressed(PC, EKeys::C, bPrevView, bC);
	EdgePressed(PC, EKeys::Escape, bPrevEsc, bEsc);
	EdgePressed(PC, EKeys::R, bPrevRetry, bR);
	EdgePressed(PC, EKeys::Enter, bPrevEnter, bEnter);
	EdgePressed(PC, EKeys::SpaceBar, bPrevSpace, bSpace);
	EdgePressed(PC, EKeys::One, bPrevOne, bOne);
	EdgePressed(PC, EKeys::Two, bPrevTwo, bTwo);
	EdgePressed(PC, EKeys::M, bPrevMenu, bM);

	if (State == EShanhaiState::Menu)
	{
		int32 VX = 0, VY = 0; PC->GetViewportSize(VX, VY);
		const ShanhaiUi::FLayout L((float)VX, (float)VY);
		const FVector2D D = L.ToDesign((float)MousePos.X, (float)MousePos.Y);
		if (L.CardTruck.IsInside(D)) MenuHover = EShanhaiMode::Truck;
		else if (L.CardCanal.IsInside(D)) MenuHover = EShanhaiMode::Canal;
		if (bClick && (L.CardTruck.IsInside(D) || L.CardCanal.IsInside(D)))
		{
			StartMode(MenuHover);
		}
		else if (bOne) StartMode(EShanhaiMode::Truck);
		else if (bTwo) StartMode(EShanhaiMode::Canal);
		else if (bEnter || bSpace) StartMode(MenuHover);
		return;
	}

	if (State == EShanhaiState::Playing)
	{
		if (bC) CycleView();
		if (bEsc) TogglePause();
		return;
	}

	// Paused / Result: buttons & keys
	int32 VX = 0, VY = 0; PC->GetViewportSize(VX, VY);
	const ShanhaiUi::FLayout L((float)VX, (float)VY);
	const FVector2D D = L.ToDesign((float)MousePos.X, (float)MousePos.Y);
	if (State == EShanhaiState::Paused)
	{
		if (bEsc || (bClick && L.PauseResume.IsInside(D))) TogglePause();
		else if (bM || (bClick && L.PauseMenu.IsInside(D))) ReturnToMenu();
	}
	else if (State == EShanhaiState::Result)
	{
		if (bR || (bClick && L.ResultRetry.IsInside(D))) RestartMode();
		else if (bEnter || bM || (bClick && L.ResultMenu.IsInside(D))) ReturnToMenu();
		else if (bOne) StartMode(EShanhaiMode::Truck);
		else if (bTwo) StartMode(EShanhaiMode::Canal);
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
	Ui.MenuHover = MenuHover;
	Ui.View = View;
	Ui.Time = (float)FMath::Fmod(RealTime, 3600.0);
	Ui.ToastText = ToastText; Ui.ToastSub = ToastSub; Ui.ToastAccent = ToastAccent;
	const double Now = RealTime;
	const float FadeIn = (float)FMath::Clamp((Now - ToastStart) / 0.18, 0.0, 1.0);
	const float FadeOut = (float)FMath::Clamp((ToastUntil - Now) / 0.45, 0.0, 1.0);
	Ui.ToastAlpha = (Now < ToastUntil) ? FadeIn * FadeOut : 0.f;
	Ui.bFirstPerson = (View == EShanhaiView::First);
	Ui.ResultGrade = Grade; Ui.ResultTitle = ResultTitle; Ui.ResultSub = ResultSub; Ui.ResultStats = ResultStats;
	Ui.bCanInteract = false; Ui.Stages.Reset(); Ui.StageDone.Reset();
	Ui.Hint.Reset(); Ui.InteractText.Reset();

	if (State == EShanhaiState::Result)
	{
		Ui.Money = Reward;
		Ui.ResultReward = FString::Printf(TEXT("营运资金已更新  ·  累计 ¥%s  ·  已完成 %d 趟"), *FText::AsNumber(Money).ToString(), Mode == EShanhaiMode::Truck ? TruckRuns : CanalRuns);
		return;
	}
	Ui.Money = Money;
	if (State == EShanhaiState::Menu)
	{
		return;
	}

	if (Mode == EShanhaiMode::Truck)
	{
		Ui.ModeTag = TEXT("公路篇  ·  第 01 程");
		Ui.Title = TEXT("冷链专线 SH-0427");
		Ui.StartLabel = TEXT("海港冷链仓");
		Ui.EndLabel = TEXT("云岭配送中心");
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
		Ui.bCruise = Truck.bCruise;
		Ui.bCanInteract = Truck.bCanInteract;
		Ui.InteractText = TEXT("按 E 靠台卸货  ·  结算运费");
		Ui.ViewName = (View == EShanhaiView::Chase) ? TEXT("第三人称 · 追尾") : (View == EShanhaiView::Close) ? TEXT("第三人称 · 侧后近景") : TEXT("第一人称 · 驾驶室");
		if (Truck.bCanInteract) Ui.Hint = TEXT("已停入卸货泊位 · 按 E 靠台卸货");
		else if (Truck.S > Truck.DropS - 120.f) Ui.Hint = TEXT("即将抵达云岭配送中心 · 靠右驶入金色泊位");
		else if (Truck.S > Truck.StartS + 220.f) Ui.Hint = TEXT("靠右行驶 · 留意前方慢车与对向车流");
		else Ui.Hint = TEXT("沿山海干线前往云岭镇 · 不必赶时间");
	}
	else
	{
		Ui.ModeTag = TEXT("运河篇  ·  第 01 航");
		Ui.Title = TEXT("枫桥号  ·  午后航班");
		Ui.StartLabel = TEXT("柳浪渡口");
		Ui.EndLabel = TEXT("枫桥码头");
		const float Span = FMath::Max(1.f, Canal.DockS - Canal.StartS);
		Ui.Progress = FMath::Clamp((Canal.S - Canal.StartS) / Span, 0.f, 1.f);
		Ui.Remaining = FString::Printf(TEXT("%.2f km 剩余"), FMath::Max(0.f, (Canal.DockS - Canal.S) / 1000.f));
		Ui.Seconds = (int32)Canal.Elapsed;
		Ui.SpeedKmh = FMath::Abs(Canal.Speed) * 3.6f;
		Ui.SpeedNorm = FMath::Clamp(FMath::Abs(Canal.Speed) / 6.2f, 0.f, 1.f);
		Ui.Gear = 1;
		Ui.Fuel = Canal.Hull;
		Ui.Condition = Ui.Progress;
		Ui.bCruise = Canal.bCruise;
		Ui.bCanInteract = Canal.bCanInteract;
		Ui.InteractText = TEXT("按 E 系缆靠泊  ·  结算航次");
		Ui.ViewName = (View == EShanhaiView::Chase) ? TEXT("第三人称 · 追尾") : (View == EShanhaiView::Close) ? TEXT("第三人称 · 高位全景") : TEXT("第一人称 · 驾驶舱");
		Ui.Stages = { TEXT("穿过 通济桥"), TEXT("穿过 烟雨廊桥"), TEXT("穿过 虹桥"), TEXT("靠泊 枫桥码头") };
		Ui.StageDone.Add(Canal.StageDone[0]); Ui.StageDone.Add(Canal.StageDone[1]); Ui.StageDone.Add(Canal.StageDone[2]); Ui.StageDone.Add(Canal.StageDone[3]);
		if (Canal.bCanInteract) Ui.Hint = TEXT("已抵达枫桥码头 · 按 E 系缆靠泊");
		else if (Canal.DockS - Canal.S < 80.f) Ui.Hint = TEXT("枫桥码头在前方右侧 · 松油门缓缓靠过去");
		else if (Canal.S < 110.f) Ui.Hint = TEXT("前方通济桥 · 对准桥洞中线，松油门缓缓穿过去");
		else if (Canal.S < 270.f) Ui.Hint = TEXT("烟雨廊桥在前方 · 借舵修正船头，别蹭到桥墩");
		else if (Canal.S < 430.f) Ui.Hint = TEXT("虹桥在前方 · 稳住航向，穿过朱红拱门");
		else Ui.Hint = TEXT("三桥已过 · 沿着水巷开往枫桥码头");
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
