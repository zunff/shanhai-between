// Copyright (c) 2026 Shanhai Between. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "ShanhaiRoute.h"
#include "ShanhaiCareer.h"
#include "ShanhaiBench.h"
#include "ShanhaiWorld.h"
#include "ShanhaiGameMode.generated.h"

struct FShanhaiWorldGen;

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
class UTextureRenderTarget2D;
class USceneCaptureComponent2D;
class UMaterialInstanceDynamic;
class UAudioComponent;
class USoundBase;

enum class EShanhaiMode : uint8 { Truck = 0, Canal = 1 };
enum class EShanhaiState : uint8 { Menu, Garage, Ledger, Map, Playing, Paused, Result, Market, Explore, GarageOps };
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
	int32 HoverBtn = 0; // M5.2 DEF-02: top-right HUD hover highlight (0 none, 1 视角, 2 暂停)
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
	bool bSeatMenu = false;
	int32 SeatSel = 0;
	FString SeatRows[6];
	bool bHighway = false;
	bool bCity = false; // M2.3 urban district HUD/result copy
	// garage hub / contract board (M1.2 / M1.3)
	int32 GarageSel = 0;
	int32 GarageScroll = 0;   // M3.4: first visible row of the 6-row contract-board window (0..N-6)
	int32 GarageNeedLv = 2;   // M3.4: MinLevel of the selected (locked) contract -> "等级不足 · 需 Lv.N"
	bool GarageCanGo = true;
	TArray<FString> ContractRows; // Title|Cargo · lane|Origin → Dest|¥reward|locked(0/1)|meta
	FString CompanyName;
	int32 CompanyLevel = 1;
	float CompanyXp = 0.f;
	float CompanyXpNeed = 600.f;
	int32 CompanyAch = 0, CompanyAchTotal = 12;
	int32 CompanyFleet = 1, CompanyGarages = 1, CompanyDrivers = 0;
	// ---- M3.5 stars (garage chip / ledger legend / result page) ----
	int32 TotalStars = 0, TotalStarsPossible = 72;
	int32 BestStars = 0, ThreeStarRuns = 0, IntactStreak = 0, BestIntactStreak = 0;
	FString CompanyStats;
	FString CompanyFleetLine;
	// M1.4 investments (garage cards)
	FString InvestTitle[5];
	FString InvestSub[5];
	FString InvestCost[5];
	bool InvestCan[5] = { false, false, false, false, false };
	// M1.5 / M1.6 ledger: achievements + company profile + drivers
	TArray<FString> AchRows;       // title|condition|progress|unlocked(0/1)
	TArray<FString> LedgerStats;   // label|value
	TArray<FString> LedgerDrivers; // hired driver names
	FString CompanyBrandName;
	FString CompanyMotto;
	int32 CompanyBrand = 0;
	FString WeatherName;
	TArray<FString> MapNotes; // per-contract completion notes for the route map (6)
	FString MapSub;
	int32 MapSel = -1;   // M2.3: contract index currently selected on the route map (-1 = none)
	int32 MapHover = -1; // M2.3: contract index / node hovered on the route map
	// ---- M3.5 grouped route map: 5 line groups, the selected group's 6-row contract list, hovered pill ----
	int32 MapGroup = 0;        // selected line group 0 山路 / 1 高速 / 2 海岸 / 3 城市 / 4 运河
	int32 MapPick = 0;         // W/S-selected row inside the selected group's list (0..count-1)
	int32 MapHoverGroup = -1;  // hovered line-group pill
	TArray<FString> MapGroupPills; // 5 entries: "Title|Sub"
	FString MapPanelTitle, MapPanelSub; // right-hand list header
	TArray<FString> MapRows;   // selected group's contracts: Title|Sub|¥total|state|locked(0/1)|absIndex
	int32 MapGarages = 1;
	FString LastRewardNote; // M3.2: per-run reward breakdown shown on the result page
	// ---- M3.2 timed dispatch HUD pill（限时合同：限时 N 秒 / 剩余 M 秒 / 提前送达 +¥B）----
	float TimeLimit = 0.f;
	int32 TimeBonus = 0;
	// ---- M3 cargo HUD ----
	float Cargo = 1.f;         // 0..1 归一化货物完好度
	int32 CargoGrade = 0;      // 0 完好 / 1 轻损 / 2 重损
	FString CargoLabel;        // 货物短名（鲜货/急件/茶瓷/建材/海货/鲜配）；空则「货物」
	FString CargoAlert;        // 持续告警（超速 / 轻损 / 重损），空串 = 不画 pill
	// ---- M3.5 result page: three stars (earned ★ / missed ☆), +N 星, career total ----
	int32 ResultStars = 0;
	bool ResultStarOK[3] = { false, false, false };
	FString ResultStarLabels[3];
	// ---- M3.3: first-run onboarding + settings panel ----
	bool bOnboarding = false;        // Menu && Career.Onboarding < 1 → welcome overlay owns the menu input
	bool bHoverOnboarding = false;   // mouse over the "开始联运 · Enter" button
	bool bShowSettings = false;      // settings modal is open (drawn over Menu or Paused)
	bool bHoverMenuSettings = false; // mouse over the menu / pause "O · 设置" entry pill
	int32 SettingsSel = 0;           // 0 quality · 1 master volume · 2 seat-view (read-only) · 3 keymap (read-only)
	int32 SettingsQuality = 0;       // Career.Quality mirrored for the UI (0 High / 1 Medium / 2 Low)
	int32 SettingsVolumePct = 70;    // MasterVolume * 100 mirrored for the UI
	// ---- M4 world menu (city select: 重庆 / 西安 / 成都 + 每日挑战 / 继续 / 车库 / 设置) ----
	bool bWorldMenu = false;         // draw the M4 city-select main menu instead of the legacy truck/canal menu
	bool bWorldMode = false;         // HUD copy comes from the active world zone (city / corridor)
	int32 WorldSel = 0;              // highlighted city card 0 重庆 / 1 西安 / 2 成都
	int32 WorldHover = -1;           // mouse-hovered city card (-1 none)
	int32 WorldSideHover = -1;       // mouse-hovered side entry (0 每日挑战 / 1 继续 / 2 车库 / 3 设置)
	int32 WorldRouteHover = -1;      // mouse-hovered journey shortcut (0 渝陕线 / 1 成渝线)
	FString WorldZoneLabel;          // e.g. "重庆 · 解放碑商圈" / "渝陕高速 G65 · 华蓥山隧道"
	FString WorldJourneyLabel;       // e.g. "重庆 → 西安 · 约 7.6 km" (journey / city subtitle)
	FString WorldWeatherLabel;       // 黄昏 / 正午 / 阴雨 / 夜晚
	int32 WorldSavedCity = 0;        // last visited city index for the "继续" card
	FString WorldSavedLine;          // "上次停在 重庆 · 解放碑商圈"
	// ---- M4 gameplay pages (gameplay-core): market / explore / garage ops + multi-stop HUD ----
	int32 MarketTab = 0;             // 0 货运市场 / 1 每日挑战 / 2 特色合同
	int32 MarketSel = 0;             // selected index in the current tab's filtered list
	int32 MarketScroll = 0;          // first visible row (0..max(0,count-6))
	int32 MarketCity = 0;            // 0 全部 1 重庆 2 西安 3 成都 4 走廊
	int32 MarketCargo = 0;           // 0 全部货类 1..12 = EShanhaiCargoType+1
	int32 MarketSort = 0;            // 0 默认 1 价格↓ 2 距离↑ 3 等级↑
	int32 MarketMaxOnly = 0;         // 1 = 仅可接单
	int32 ExploreTab = 0;            // 0 城市名片 / 1 成就
	int32 ExploreSel = 0;            // selected city card 0..2
	int32 ExploreScroll = 0;         // achievement row-pair scroll
	int32 GarageCity = 0;            // selected city garage 0 重庆 / 1 西安 / 2 成都
	int32 GarageOpsSel = 0;          // focused action index (ShanhaiGameplayUi::BuildGarageActions)
	bool bHudMultiStop = false;      // multi-stop contract active -> draw the stop strip
	TArray<FString> HudStops;        // "①|取|山城火锅生鲜仓|2" (0 pending / 1 done / 2 current)
	int32 HudStopNext = 0, HudStopTotal = 0;
	bool bHudStopReady = false;      // in circle + slow -> E prompt
	FString HudStopAction;           // "E 装货 · 山城火锅生鲜仓"
	FString HudNextStop;             // "下一站 ② 中转 · 朝天门 · 距离 128 m"
	FString HudMultiLine;            // "站点 1 / 3 · 多站奖励 +¥435"
	FString ResultM4Line;            // result page M4 line: city / stops / multistop / daily / loan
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
	// ---- M3 cargo（初始即满货；ResetTruckSim 的 Truck = FTruckSim() 也会归位）----
	float CargoIntegrity = 100.f;   // 0..100 货物完好度
	float CargoWarnCooldown = 0.f;  // 超速提示 toast 最小间隔（4 s）
	float BrakeHold = 0.f;          // 连续满足急刹条件的秒数
	float TurnHold = 0.f;           // 连续满足急转条件的秒数
	float OverspeedTime = 0.f;      // 本程累计超速秒数（仅温控；诊断/日志 cargoOver）
	float CargoEventCooldown = 0.f; // 急刹/急转共享冷却（2 s）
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
	// ---- M3 cargo（运河：仅易碎茶货的磕碰 + 满舵急停）----
	float CargoIntegrity = 100.f;
	float BrakeHold = 0.f;
	float CargoEventCooldown = 0.f;
};

struct FTrafficCar
{
	float S = 80.f;
	float Speed = 14.f;       // base cruise speed (m/s) — the car's own lane speed
	float Lat = 1.85f;        // base lane centre (m; + = our side / right of the route)
	bool bOncoming = false;
	float ScaleX = 1.f, ScaleY = 1.f, ScaleZ = 1.f;
	// ---- M3.1 traffic AI: base values vs smoothed runtime values driven by UpdateTraffic ----
	float BaseSpeed = 14.f, CurSpeed = 14.f;
	float BaseLat = 1.85f, CurLat = 1.85f;
	float TargetSpeed = 14.f; // per-frame desired speed (base cruise, yield / follow / brake-down-to-0)
	float LatTarget = 1.85f;  // per-frame desired lateral offset (lane return / road-side yield offset / oncoming evade)
	bool bYield = false;      // same-direction car making room for the player (ahead of the truck)
	bool bEvade = false;      // oncoming car swerving outward for the player in its lane
	// ---- M3.2 real PBR vehicle mesh (replaces the old code-drawn two-box car; geometry placement only, AI untouched) ----
	FString VehKey;           // imported model group key, e.g. "veh/blue-sedan-car"
	float VehYawOff = 0.f;    // model facing correction (route yaw + this points the nose along travel)
	float VehBottom = 0.f;    // metres from the component pivot down to the tyre contact patch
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
	const FShanhaiCareer& GetCareer() const { return Career; }
	// M4 world accessors (gameplay-core: POI / landmark tables for the active session, world coordinates in metres).
	const TArray<FShanhaiWorldPoi>& GetWorldPois() const { return WorldRt.Pois; }
	const TArray<FShanhaiWorldLandmark>& GetWorldLandmarks() const { return WorldRt.Landmarks; }
	const FShanhaiWorldRuntime& GetWorldRuntime() const { return WorldRt; }
	bool IsWorldMode() const { return bWorldMode; }
	bool IsWorldMenu() const { return bWorldMenu; }

private:
	friend struct FShanhaiWorldGen;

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
	bool SaveCareer(const TCHAR* Where); // M5.2 DEF-04: Save() + "存档写入失败" toast on failure
	void ShowToast(const FString& Text, const FString& Sub, const FLinearColor& Accent, float Seconds = 2.4f);
	void EnterMenu(EShanhaiMode Backdrop);
	void StartMode(EShanhaiMode InMode);
	void RestartMode();
	void EnterGarage();
	void StartContract(const FString& Id);
	void BuyInvestment(int32 Kind);
	void OpenLedger();
	void CloseLedger();
	void OpenMap();
	void CloseMap();
	void CycleBrand();
	void CycleCompanyName();
	void ApplyWeather(int32 Weather, EShanhaiMode Mood);
	void CycleWeather();
	void TogglePause();
	void ToggleView();
	void ToggleCruise(); // M5.2 DEF-01: F edge → toggle Truck.bCruise / Canal.bCruise (+ toast/log)
	void CycleView();
	void FinishRun();
	void ReturnToMenu();

	// ---------------------------------------------------------------- M3.3 onboarding + settings panel
	void DismissOnboarding();                 // Career.Onboarding = 1 + save + welcome toast (Enter/Space/click or G)
	void OpenSettings();                      // O / "设置" pill, Menu or Paused only (never while onboarding is showing)
	void CloseSettings();
	void AdjustSetting(int32 Sel, int32 Dir); // W/S selects a row; A/D (or clicks) adjusts quality / volume
	void SetQualitySetting(int32 Q);          // 0 High / 1 Medium / 2 Low → Bench.ApplyPreset + save + log
	void SetVolumeSetting(int32 Pct);         // 0..100 (step 10 in the panel) → MasterVolume + save + log

	// ---------------------------------------------------------------- cockpit extras (truck first person)
	void BuildTruckCockpitExtras();
	void UpdateTruckMirrors();
	void UpdateCockpitLook(float Dt, bool bCanLook);
	void ToggleSeatMenu();
	void AdjustSeat(int32 Sel, float Dir);
	void ResetSeatSettings();
	void LoadCockpitSettings();
	void SaveCockpitSettings();
	void CycleMasterVolume();
	void InitAudio();
	void UpdateAudio(float Dt);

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
	void StartHighway();
	void StartCoast();
	void StartCity();          // M2.3: 山海城 urban district
	void BuildCityDistrict();  // M2.3: procedural city blocks (ShanhaiCity.cpp)
	void BuildCoastalSea();
	void BuildCoastalLandmarks();
	void BuildSceneScans();    // task-28: Fab/Megascans scanned coastal fishing village + mountain tea shed / shrine (ShanhaiTruck.cpp)
	void BuildTraffic();
	void UpdateTraffic(float Dt);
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

	// ---------------------------------------------------------------- M4 world (ShanhaiWorldGen.cpp / ShanhaiWorldAuto.cpp)
	void ResetWorldRuntime();
	void ComposeWorldRoute(const FString& SessionKind, const FString& FromCity, const FString& ToCity, const FString& CorridorId);
	void StartWorldSession(const FString& SessionKind, const FString& FromCity, const FString& ToCity, const FString& CorridorId, bool bMenuBackdrop);
	void BuildWorldZone(int32 ZoneIdx);
	void ClearWorldZone(int32 ZoneIdx);
	int32 CountBuiltWorldZones() const;
	void UpdateWorldStreaming(float S, bool bForce);
	void EnterWorldMenu();
	// ---- M4 gameplay pages (ShanhaiAutoGameplay.cpp) ----
	void EnterMarket(int32 Tab = 0);
	void EnterExplore(int32 Tab = 0);
	void EnterGarageOps(int32 CityIdx = 0);
	void CloseGameplayPage();
	void ApplyGarageAction(int32 Index);
	void BeginMultiStop(const FShanhaiContractDef& D);
	bool TryInteractStop();
	void UpdateMultiStopHud();
	bool ReadInputGameplay();
	bool IsGameplayAutoScript(const FString& Name) const;
	void UpdateAutoGameplay(float Dt);
	void EnterWorldCity(const FString& CityId, bool bMenuBackdrop = false);
	void EnterWorldJourney(const FString& FromCity, const FString& ToCity);
	void EnterWorldCorridor(const FString& CorridorId);
	void ApplyWorldStartUi(const FShanhaiCityRecipe* A, const FShanhaiCityRecipe* B, const FString& Kind);
	void BuildWorldTruckAndTraffic();
	void ApplyWorldMood();
	void CycleWorldWeather();
	void TickWorld(float Dt);
	void WorldPlaceTruck(float S, float Lat, float Speed);
	FVector2D WorldPoiWorldPos(float CompS, float Lat) const;
	int32 WorldSegAt(float S) const;
	const FShanhaiCityRecipe* WorldCityAt(float S) const;
	const FShanhaiCorridorRecipe* WorldCorridorAt(float S) const;
	void NotifyWorldEventVisit(const FString& CityId);
	void NotifyWorldEventRoad(const FString& CityId, const FString& RoadId);
	void NotifyWorldEventLandmark(const FShanhaiWorldLandmark& M);
	void NotifyWorldEventStop(const FShanhaiWorldPoi& P);
	bool UpdateWorldAuto(float Dt);          // ShanhaiWorldAuto.cpp: `world` / `chongqing` / `xian` / `chengdu` / `corridor` scripts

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
	bool bHighwayScene = false;
	bool bCoastalScene = false; // M2.2 coastal road
	bool bCityScene = false;    // M2.3 山海城 urban district
	int32 MapSel = -1;          // M2.3 route map: contract selected by clicking a node/pill
	int32 MapHover = -1;        // M2.3 route map: hovered contract (mouse-driven; auto script can set it for a shot)
	// ---- M3.5 grouped route map state (group pills + right-hand contract list) ----
	int32 MapGroup = 0;         // selected line group 0 山路 / 1 高速 / 2 海岸 / 3 城市 / 4 运河
	int32 MapPick = 0;          // selected row within the group's contract list
	int32 MapHoverGroup = -1;   // hovered line-group pill (-1 = none)
	bool bPrevMapUp = false, bPrevMapDown = false, bPrevMapLeft = false, bPrevMapRight = false;
	USceneComponent* TrafficRoot = nullptr;
	TArray<FTrafficCar> TrafficCars;
	TArray<UStaticMeshComponent*> TrafficComps; // M3.2: one imported PBR StaticMesh component per traffic car

	// ---------------------------------------------------------------- cockpit extras (live mirrors / look / seat / audio)
	UPROPERTY() TObjectPtr<UTextureRenderTarget2D> MirrorRT[2];
	UPROPERTY() TObjectPtr<USceneCaptureComponent2D> MirrorCap[2];
	UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> MirrorMID[2];
	UPROPERTY() TObjectPtr<UProceduralMeshComponent> MirrorPods;
	UPROPERTY() TObjectPtr<USoundBase> SndEngine;
	UPROPERTY() TObjectPtr<USoundBase> SndRoad;
	UPROPERTY() TObjectPtr<USoundBase> SndAmb;
	UPROPERTY() TObjectPtr<USoundBase> SndOar;
	UPROPERTY() TObjectPtr<USoundBase> SndHorn;
	UPROPERTY() TObjectPtr<USoundBase> SndChime;
	UPROPERTY() TObjectPtr<USoundBase> SndClick;
	UPROPERTY() TObjectPtr<UAudioComponent> AudEngine;
	UPROPERTY() TObjectPtr<UAudioComponent> AudRoad;
	UPROPERTY() TObjectPtr<UAudioComponent> AudAmb;
	UPROPERTY() TObjectPtr<UAudioComponent> AudOar;
	bool bCockpitBuilt = false;
	bool bAudioBuilt = false;
	float SeatFov = 80.f;
	float SeatForward = 0.f;
	float SeatHeight = 0.f;
	float SeatLateral = 0.f;
	float SeatPitch = -6.8f;
	float SeatHorizon = 0.f;
	bool bSeatMenu = false;
	int32 SeatSel = 0;
	float LookYaw = 0.f;
	float LookPitch = 0.f;
	bool bLookWasHeld = false;
	FVector2D LookMousePrev = FVector2D::ZeroVector;
	float MasterVolume = 0.7f;
	float EngVolSm = 0.f, RoadVolSm = 0.f, AmbVolSm = 0.f, OarVolSm = 0.f;
	bool bHornWasDown = false;

	// ---------------------------------------------------------------- M4 continuous world runtime
	bool bWorldMode = false;                // world session / world menu backdrop active (replaces legacy scenes)
	bool bWorldMenu = true;                 // city-select menu is the shipped main menu (legacy auto scripts clear it)
	FShanhaiWorldRuntime WorldRt;
	float WorldStreamClock = 0.f;
	int32 WorldDefaultWeather = 0;          // recipe default (0 golden hour / 1 noon / 2 rain / 3 night)
	int32 WorldWeatherOverride = -1;        // T key / menu backdrop override (-1 = recipe default)
	int32 WorldMenuSel = 0;                 // menu card selection 0 重庆 / 1 西安 / 2 成都
	int32 WorldMenuSide = 0;                // side entry selection 0 每日挑战 / 1 继续 / 2 车库 / 3 设置
	int32 WorldMenuHover = -1;              // auto-script forced hover: city card (-1 none)
	int32 WorldMenuHoverSide = -1;          // auto-script forced hover: side entry
	int32 WorldMenuHoverRoute = -1;         // auto-script forced hover: journey shortcut
	bool bPrevWorldLeft = false, bPrevWorldRight = false, bPrevWorldUp = false, bPrevWorldDown = false;
	bool bPrevWorldDaily = false;
	int32 WorldVisitCity = 0;               // last visited city index (mirrored into Ui.WorldSavedCity)
	// world auto scripts (world / chongqing / xian / chengdu / corridor)
	bool bWorldAutoInit = false;
	int32 WorldAutoPhase = 0;
	float WorldAutoT = 0.f;
	float WorldAutoWait = 0.f;
	bool bWorldAutoDrive = false;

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
	FShanhaiCareer Career;
	// ---- M4 gameplay: active contract definition + multi-stop E loading state ----
	FShanhaiContractDef ActiveContractDef; // resolved active contract (M4 featured/dynamic/daily; empty CityId = legacy)
	bool bMultiStop = false;          // active contract serviced through the 1-3 stop E state machine
	int32 MultiNextStop = 0;          // index of the stop that must be serviced next (== Stops.Num() -> all done)
	TArray<float> MultiStopS;         // route arc position (composite S, metres) of each stop
	float MultiStopRadius = 11.f;     // stop circle radius in metres
	bool bMultiStopAllDone = false;
	int32 MultiDiscoveries = 0;       // new stop discoveries during this run
	FString ResultM4Line;             // M4 result page line (city / stops / multistop / daily / loan)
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
	bool bKeepLoadNotice = false; // M5.2 DEF-04: keep the startup save-recovery notice alive while the player stays on the main menu
	double RealTime = 0.0;
	int32 Money = 17156;
	int32 TruckRuns = 0, CanalRuns = 0;
	float BestTruck = 0.f, BestCanal = 0.f;
	FString Grade;
	FString ResultTitle, ResultSub;
	TArray<FString> ResultStats;
	// ---- M3.5 settlement star snapshot (set in FinishRun, mirrored into Ui.ResultStars* in RefreshUi) ----
	int32 LastStars = 0;
	bool LastStarOK[3] = { false, false, false };
	FString LastStarLabels[3];
	int32 Reward = 0;

	// ---------------------------------------------------------------- input
	APlayerController* PC = nullptr;
	bool bInThrottle = false, bInBrake = false, bInLeft = false, bInRight = false;
	bool bInHandbrake = false, bInInteract = false, bInCruise = false, bInHorn = false;
	bool bPrevCruise = false; // M5.2 DEF-01: previous F state for edge-triggered cruise toggle
	bool bPrevView = false, bPrevEsc = false, bPrevInteract = false, bPrevRetry = false, bPrevMenu = false, bPrevOne = false, bPrevTwo = false, bPrevEnter = false, bPrevSpace = false;
	bool bPrevF4 = false, bPrevNavUp = false, bPrevNavDown = false, bPrevNavLeft = false, bPrevNavRight = false, bPrevThree = false, bPrevFour = false, bPrevG = false, bPrevZ = false, bPrevX = false, bPrevV = false, bPrevB = false, bPrevA = false, bPrevN = false, bPrevTab = false, bPrevT = false, bPrevFive = false, bPrevSix = false, bPrevSeven = false, bPrevEight = false, bPrevGarageUp = false, bPrevGarageDown = false;
	int32 GarageSel = 0;
	int32 GarageScroll = 0; // M3.4: first visible row of the 6-row board window (auto-follows GarageSel in RefreshUi)
	FVector2D MousePos = FVector2D::ZeroVector;
	bool bClick = false;
	// ---- M3.3: settings modal state + edge trackers for its W/S/A/D selection/adjustment ----
	bool bSettingsOpen = false;
	int32 SettingsSel = 0;
	bool bPrevSettings = false, bPrevSetUp = false, bPrevSetDown = false, bPrevSetLeft = false, bPrevSetRight = false;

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
	// ---- M3 cargo test overrides (only set true by the `cargo` script; default false = no behavior change)
	bool bAutoFullThrottle = false;
	bool bAutoScriptedBrake = false;
	// ---- M5.2 DEF-01 cruise self-test: only the `cruise` script sets this; lane assist keeps steering while the pedals stay neutral (0) so the cruise controllers own speed.
	bool bAutoCruiseTest = false;
	// ---- M3.1 traffic self-test: only the `traffic` script sets bAutoTrafficTest; lane assist then steers to AutoTrafficLane and
	// aims for AutoTrafficSpeed (chase a slow car in its lane / drive in the oncoming lane). Default false = no change at all.
	bool bAutoTrafficTest = false;
	float AutoTrafficLane = 1.85f;
	float AutoTrafficSpeed = 12.5f;
	// per-phase instrumentation filled inside UpdateTraffic only while bAutoTrafficTest is true (reset by the script)
	int32 TrafficCheckTicks = 0;
	int32 TrafficOverlapsPlayer = 0, TrafficOverlapsCarCar = 0, TrafficOverlapsOncoming = 0;
	int32 TrafficYields = 0, TrafficEvades = 0;
	float TrafficMinGapPlayer = 999.f, TrafficMinGapCarCar = 999.f, TrafficMinLatPlayer = 999.f, TrafficMinGapOncoming = 999.f;
	float TrafficMaxYieldLat = 0.f, TrafficMaxEvadeOffset = 0.f, TrafficTraceT = 0.f;
	// running totals across the traffic-test phases (final ALL summary line)
	int32 TrafficAllTicks = 0, TrafficAllOverlapsPlayer = 0, TrafficAllOverlapsCarCar = 0, TrafficAllOverlapsOncoming = 0;
	int32 TrafficAllYields = 0, TrafficAllEvades = 0;
	float TrafficAllMinGapPlayer = 999.f, TrafficAllMinGapCarCar = 999.f, TrafficAllMinLatPlayer = 999.f, TrafficAllMinGapOncoming = 999.f;

	// ---- M4.1 performance bench (-ShanhaiScript=bench; only used by the Auto bench branch)
	FShanhaiBench Bench;
	int32 BenchTask = 0;              // 0..(6*BenchRepeats-1): (run, scene in highway|city, preset) — canal removed 2026-12-21
	int32 BenchRun = 1;               // 1-based repeat index
	int32 BenchSavedWeather = 0;      // restored in memory when the script exits
	float BenchSampleSeconds = 25.f;  // optional: -ShanhaiBenchSampleSeconds=25
	int32 BenchRepeats = 2;           // optional: -ShanhaiBenchRepeats=2
	FString BenchPendingLabel;        // e.g. "highway/High/run1"
	FString BenchPendingPreset;       // "High" / "Medium" / "Low"
	FString BenchOnlyScene;           // optional A/B filter: -ShanhaiBenchScene=highway|city (canal removed 2026-12-21: retained side route)
	FString BenchOnlyPreset;          // optional A/B filter: -ShanhaiBenchPreset=high|medium|low
	int32 QualityPreset = 0;          // M4.2: shipped default tier = High (0); -ShanhaiQuality=low|medium|high
};
