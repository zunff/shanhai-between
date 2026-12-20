// Copyright (c) 2026 Shanhai Between. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "ShanhaiRoute.h"
#include "ShanhaiGameMode.generated.h"

class ACameraActor;
class ADirectionalLight;
class ASkyLight;
class AExponentialHeightFog;
class ASkyAtmosphere;
class APostProcessVolume;
class UProceduralMeshComponent;
class UStaticMeshComponent;
class UInstancedStaticMeshComponent;
class USceneComponent;
class UMaterialInterface;
class UStaticMesh;
class UPointLightComponent;

enum class EShanhaiMode : uint8 { Truck = 0, Canal = 1 };
enum class EShanhaiState : uint8 { Menu, Playing, Paused, Result };
enum class EShanhaiView : uint8 { Chase, Close, First };
enum class EAutoScript : uint8 { None, Shots, Test };

struct FShanhaiUi
{
	EShanhaiState State = EShanhaiState::Menu;
	EShanhaiMode MenuHover = EShanhaiMode::Truck;
	EShanhaiMode Mode = EShanhaiMode::Truck;
	EShanhaiView View = EShanhaiView::Chase;
	FString ModeTag;
	FString Title;
	FString Subtitle;
	FString StartLabel;
	FString EndLabel;
	FString ViewName;
	float Progress = 0.f;
	FString Remaining;
	int32 Seconds = 0;
	float SpeedKmh = 0.f;
	float SpeedNorm = 0.f;
	float RpmNorm = 0.f;
	int32 Gear = 4;
	float Fuel = 0.8f;
	float Condition = 1.f;
	bool bFirstPerson = false;
	bool bCruise = false;
	bool bCanInteract = false;
	FString Hint;
	FString InteractText;
	FString ToastText;
	FString ToastSub;
	FLinearColor ToastAccent = FLinearColor(1.f, 0.62f, 0.25f);
	float ToastAlpha = 0.f;
	TArray<FString> Stages;
	TArray<bool> StageDone;
	FString ResultGrade;
	FString ResultTitle;
	FString ResultSub;
	FString ResultReward;
	TArray<FString> ResultStats;
	int32 Money = 0;
	float Time = 0.f;
};

struct FPivotRig
{
	USceneComponent* Pivot = nullptr;
	float Radius = 52.f;
	bool bSteer = false;
	float Spin = 0.f;
};

struct FTruckSim
{
	FVector2D Pos = FVector2D::ZeroVector; // world meters (X, Y)
	float Yaw = 0.f;                       // radians; forward = (-sin(yaw), cos(yaw))
	float Speed = 0.f;                     // m/s (+ forward)
	float Steer = 0.f;                     // radians, + = right
	float TrailerYaw = 0.f;
	float S = 0.f;                         // arc position along route, meters
	float Lateral = 1.85f;                 // + = right of centreline, meters
	float Fuel = 0.86f;
	float Condition = 1.f;
	int32 Hits = 0;
	float Elapsed = 0.f;
	float ScrapeCooldown = 0.f;
	float Shake = 0.f;
	float WheelSpin = 0.f;
	float BodyPitch = 0.f;
	float BodyRoll = 0.f;
	float DropS = 0.f;
	float StartS = 22.f;
	bool bAtBay = false;
	bool bCanInteract = false;
	bool bCruise = false;
};

struct FCanalSim
{
	FVector2D Pos = FVector2D::ZeroVector;
	float Yaw = 0.f;         // radians; actor yaw, forward = (-sin, cos)
	float Speed = 0.f;       // m/s forward
	float LateralVel = 0.f;  // m/s sideways (positive = right)
	float Steer = 0.f;       // smoothed -1..1, + = right
	float S = 0.f;
	float Lateral = 0.f;
	float Hull = 1.f;
	int32 Hits = 0;
	float Elapsed = 0.f;
	float ScrapeCooldown = 0.f;
	float Shake = 0.f;
	float StartS = 6.f;
	float DockS = 600.f;
	bool bCanInteract = false;
	bool bCruise = false;
	float Heave = 0.f;
	float Roll = 0.f;
	float Pitch = 0.f;
	float Wake = 0.f;
	static constexpr int32 NumStages = 4;
	float StageS[4] = { 80.f, 240.f, 400.f, 0.f };
	bool StageDone[4] = { false, false, false, false };
};

UCLASS()
class SHANHAI_API AShanhaiGameMode : public AGameModeBase
{
	GENERATED_BODY()

public:
	AShanhaiGameMode();

	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
	virtual void Tick(float DeltaSeconds) override;

	const FShanhaiUi& GetUi() const { return Ui; }

private:
	// ---------------------------------------------------------------- core
	void InitEnvironmentActors();
	void ApplyMood(EShanhaiMode Mood);
	void ClearStage();
	void RefreshUi(float Dt);
	void ReadInput();
	void HandleUiClicks();
	void UpdateAuto(float Dt);
	void TakeShot(const FString& Name);
	void SaveProgress();
	void LoadProgress();
	void ShowToast(const FString& Text, const FString& Sub, const FLinearColor& Accent, float Seconds = 2.4f);
	void EnterMenu(EShanhaiMode Backdrop);
	void StartMode(EShanhaiMode InMode);
	void RestartMode();
	void TogglePause();
	void ToggleView();
	void CycleView();
	void FinishRun();
	void ReturnToMenu();

	// ---------------------------------------------------------------- stage helpers
	UStaticMeshComponent* MakeMeshComp(const FString& Group, const FString& MeshPart, USceneComponent* Parent, const FTransform& Rel = FTransform::Identity, bool bShadow = true);
	void AddGroupTo(const FString& Group, USceneComponent* Parent, TArray<UStaticMeshComponent*>* OutComps = nullptr, bool bShadow = true, const TArray<FString>& SkipParts = {});
	USceneComponent* MakeGroup(const FString& Name, USceneComponent* Parent, const FTransform& Rel = FTransform::Identity);
	UProceduralMeshComponent* MakeProc(const FString& Name, USceneComponent* Parent = nullptr);
	UInstancedStaticMeshComponent* MakeHism(const FString& Name, const FString& Group, const FString& MeshPart, bool bShadow = true);
	USceneComponent* MakePivot(const FString& Name, USceneComponent* Parent, const FTransform& Rel);
	void AddWheelRig(const FString& Group, const FString& MeshPart, USceneComponent* Parent, const FVector& Hub, float Radius, bool bSteer, TArray<FPivotRig>& RigList);
	USceneComponent* AddPivotRig(const FString& Group, const FString& MeshPart, USceneComponent* Parent, const FVector& Hub);

	// ---------------------------------------------------------------- truck world
	void BuildTruckWorld();
	void ResetTruckSim();
	void TickTruck(float Dt, float Throttle, float Brake, float SteerAxis, bool bHandbrake);
	void UpdateTruckVisuals(float Dt);
	void UpdateTruckCamera(float Dt);
	void BuildTruckRoad();
	void ScatterTruckTrees();
	void BuildTruckDepot();
	float TerrainHeight(float X, float Z) const;

	// ---------------------------------------------------------------- canal world
	void BuildCanalWorld();
	void ResetCanalSim();
	void TickCanal(float Dt, float Throttle, float Brake, float SteerAxis);
	void UpdateCanalVisuals(float Dt);
	void UpdateCanalCamera(float Dt);
	float CanalCenterX(float Y) const;
	FVector2D CanalFrame(float S, float Lateral) const;
	void BuildCanalBase();
	void ScatterCanalTown();
	void ScatterCanalGreenery();

	// ---------------------------------------------------------------- environment actor pointers
	UPROPERTY() TObjectPtr<ACameraActor> CameraActor;
	UPROPERTY() TObjectPtr<ADirectionalLight> SunActor;
	UPROPERTY() TObjectPtr<ASkyLight> SkyActor;
	UPROPERTY() TObjectPtr<AExponentialHeightFog> FogActor;
	UPROPERTY() TObjectPtr<ASkyAtmosphere> AtmoActor;
	UPROPERTY() TObjectPtr<APostProcessVolume> PostActor;
	UPROPERTY() TObjectPtr<AActor> Stage;
	UPROPERTY() TArray<TObjectPtr<UActorComponent>> StageComps;
	UPROPERTY() TObjectPtr<USceneComponent> StageRoot;

	// ---------------------------------------------------------------- shared scene refs
	USceneComponent* TruckRoot = nullptr;
	USceneComponent* TruckExtGroup = nullptr;
	USceneComponent* TruckIntGroup = nullptr;
	USceneComponent* TrailerRoot = nullptr;
	USceneComponent* CabSteerPivot = nullptr;
	TArray<FPivotRig> TruckWheels;
	TArray<FPivotRig> TrailerWheels;
	USceneComponent* BoatRoot = nullptr;
	USceneComponent* BoatExtGroup = nullptr;
	USceneComponent* BoatIntGroup = nullptr;
	USceneComponent* BoatRadarPivot = nullptr;
	USceneComponent* BoatFlagPivot = nullptr;
	USceneComponent* BoatHelmPivot = nullptr;
	USceneComponent* WhHelmPivot = nullptr;
	UPointLightComponent* CabLight = nullptr;
	UPointLightComponent* WhLightA = nullptr;
	UPointLightComponent* WhLightB = nullptr;
	UPointLightComponent* WhLightC = nullptr;
	float WheelSpinAccum = 0.f;
	float CabSteerSmoothed = 0.f;
	float HelmSmoothed = 0.f;
	float RadarYaw = 0.f;
	float ShipTime = 0.f;

	// ---------------------------------------------------------------- state
	EShanhaiState State = EShanhaiState::Menu;
	EShanhaiMode Mode = EShanhaiMode::Truck;
	EShanhaiMode MenuBackdrop = EShanhaiMode::Truck;
	EShanhaiMode MenuHover = EShanhaiMode::Truck;
	EShanhaiView View = EShanhaiView::Chase;
	EShanhaiState PausedFrom = EShanhaiState::Playing;
	FShanhaiUi Ui;
	FShanhaiRoute TruckRoute;
	FShanhaiRoute CanalRoute;
	FTruckSim Truck;
	FCanalSim Canal;

	// ---------------------------------------------------------------- camera
	FVector CamPos = FVector::ZeroVector;
	FVector CamLook = FVector::ZeroVector;
	float CamFov = 88.f;
	bool bCamInit = false;
	float MenuTime = 0.f;
	float PlayTime = 0.f;
	float ShakeAmt = 0.f;

	// ---------------------------------------------------------------- feedback
	FString ToastText, ToastSub;
	FLinearColor ToastAccent = FLinearColor(1.f, 0.62f, 0.25f);
	// double: FPlatformTime::Seconds() is ~1.68e7 (2^24 offset); float would quantise toast timing to 2 s steps.
	double ToastUntil = 0.0;
	double ToastStart = 0.0;
	FString HintOverride;
	float HintUntil = 0.f;
	double RealTime = 0.0;
	int32 Money = 17156;
	int32 TruckRuns = 0, CanalRuns = 0;
	float BestTruck = 0.f, BestCanal = 0.f;
	FString Grade;
	FString ResultTitle, ResultSub;
	TArray<FString> ResultStats;
	int32 Reward = 0;

	// ---------------------------------------------------------------- input
	APlayerController* PC = nullptr;
	bool bInThrottle = false, bInBrake = false, bInLeft = false, bInRight = false;
	bool bInHandbrake = false, bInInteract = false, bInCruise = false, bInHorn = false;
	bool bPrevView = false, bPrevEsc = false, bPrevInteract = false, bPrevRetry = false, bPrevMenu = false, bPrevOne = false, bPrevTwo = false, bPrevEnter = false, bPrevSpace = false;
	FVector2D MousePos = FVector2D::ZeroVector;
	bool bClick = false;

	// ---------------------------------------------------------------- autopilot / shots
	EAutoScript AutoScript = EAutoScript::None;
	FString AutoName;
	float AutoT = 0.f;
	int32 AutoStep = 0;
	float AutoWait = 0.f;
	float AutoThrottle = -1.f;
	float AutoBrake = -1.f;
	float AutoSteer = 0.f;
	bool bAutoSteerSet = false;
	bool bAutoDrive = false;
	int32 AutoShotIndex = 0;
	int32 AutoBlock = 0;
	bool bAutoQuit = false;
	bool bShadersReady = false;
	float AutoStableT = 0.f;
	FString OutDir;
	FString AutoLog;
	TSharedPtr<class SWidget> OverlayWidget;
	bool bAutoShot = false;
};
