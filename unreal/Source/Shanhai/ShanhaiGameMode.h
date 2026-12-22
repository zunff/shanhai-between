// Copyright (c) 2026 Shanhai Between. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "ShanhaiRoute.h"
#include "ShanhaiCareer.h"
#include "ShanhaiBench.h"
#include "ShanhaiWorld.h"
#include "ShanhaiWeather.h"
#include "ShanhaiNav.h"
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

enum class EShanhaiMode : uint8 { Truck = 0 }; // M4 truck-only: the canal / boat mode was removed
enum class EShanhaiState : uint8 { Menu, Garage, Ledger, Map, Playing, Paused, Result, Market, Explore, GarageOps, Slots, Company };
enum class EShanhaiView : uint8 { Chase, Close, First };
enum class EAutoScript : uint8 { None, Shots, Test };

// M5: one slot card on the "公司存档" startup page (built by GameMode from ShanhaiSaveSlots::ListSlots).
struct FShanhaiSlotCardUi
{
	int32 Slot = 1;
	bool bExists = false, bCorrupt = false, bLegacy = false, bHasBackup = false;
	int32 Money = 0, Level = 1, Brand = 0, BackupCount = 0;
	FString CompanyName, BrandName, SavedAtLabel, PlayLabel, GameTimeLabel, StatusLabel, NoteLabel;
};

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
	int32 SettingsWeatherMode = -1;  // Career.WeatherMode mirrored for the UI (-1 auto / 0 clear / 1 rain / 2 fog)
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
	// ---- M5: 公司存档页（Slots） ----
	int32 SlotSel = 0;               // 0..2
	int32 SlotModal = 0;             // 0 无 / 1 新建 / 2 重命名 / 3 删除确认 / 4 恢复备份 / 5 另存为空槽 / 6 继续本趟确认
	int32 SlotBackupSel = 0;
	int32 SlotBrand = 0;             // 新建时选中的品牌色 0..2
	int32 SlotModalInputMax = 12;
	FString SlotInput;               // 输入缓冲（公司名）
	FString SlotModalTitle, SlotModalSub;
	TArray<FShanhaiSlotCardUi> SlotCards; // 固定 3 项（空槽也有卡片）
	TArray<FString> SlotBackupLabels;     // 当前槽的 3 份备份标签（Modal=4 时刷新）
	bool bHasResume = false;         // Career.Resume 有效（继续本趟 / 放弃回车库）
	FString ResumeLabel;             // "继续本趟 · <合同名> · <城市> · 站点 2/3"
	// ---- M5: 联运公司 6 tab（Company） ----
	int32 CompanyTab = 0;            // 0 总览 / 1 车头 / 2 挂车 / 3 司机 / 4 财务 / 5 账本
	int32 CompanyRow = 0;
	int32 CompanyScroll = 0;
	int32 CompanyCity = 0;           // 0 重庆 / 1 西安 / 2 成都
	int32 CompanyModal = 0;          // 0 无 / 1 二次确认（卖出/解雇）
	FString CompanyModalTitle, CompanyModalSub;
	// ---- M5: navigation HUD + full-screen road map (world-nav-core fills; company-ui draws) ----
	bool NavActive = false, NavMapOpen = false, NavOffRoute = false, NavArrived = false;
	FString NavGuideText, NavGuideRoad, NavDestName;
	int32 NavGuideTurn = 0;          // ShanhaiNav::ETurn 0..8: Straight,SlightLeft,Left,SharpLeft,SlightRight,Right,SharpRight,UTurn,Arrive
	int32 NavDestSel = 0;            // selected row in the FILTERED destination list (see ShanhaiNav::FilteredDestinations)
	int32 NavMapScroll = 0;          // first visible destination row
	int32 NavMapCityFilter = -1;     // -1 全部 / 0 重庆 / 1 西安 / 2 成都 / 3 走廊
	int32 NavReroutes = 0;
	float NavNextDistM = 0.f, NavRemainingM = 0.f, NavRemainingTimeSec = 0.f;
	TArray<FString> NavTargets;      // ordered target node ids
	TArray<FString> NavTargetNames;  // display names in the same order
	// ---- M5: company onboarding guide (5 steps) + facility panel (E) ----
	bool bGuideActive = false;       // show the 5-step guide card
	int32 GuideStep = 0;             // first unfinished step 0..4 (5 = all done)
	int32 GuideDoneMask = 0;         // Career.GuideMask mirror
	bool bFacilityOpen = false;      // facility modal open
	int32 FacilityKind = 0;          // 0 服务区 / 1 货运站·仓库·门店 / 2 车库·车行
	FString FacilityKicker, FacilityTitle, FacilitySub;
	TArray<FString> FacilityRows;    // "Label|Sub|Enabled"
	int32 FacilitySel = 0;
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

	// ---- M5 navigation session (world-ui / auto scripts read these; state + planner live in ShanhaiNav) ----
	bool IsNavActive() const { return bNavActive; }
	bool IsNavMapOpen() const { return bNavMapOpen; }
	const ShanhaiNav::FRoute& GetNavRoute() const { return NavRoute; }
	const ShanhaiNav::FGuidance& GetNavGuidance() const { return NavGuide; }
	const TArray<ShanhaiNav::FDestination>& GetNavDestinations() const { return NavDests; }
	bool NavigateTo(const FString& Query, bool bVia = false);
	bool NavigateToTargets(const TArray<FString>& Queries, bool bOptimizeOrder = true);
	void ClearNavigation();
	void SetNavMapOpen(bool bOpen) { bNavMapOpen = bOpen; }
	void SelectNavDestination(int32 Idx);
	bool ConfirmNavSelection();
	void TickNavigation(float Dt);
	FVector2D GetTruckWorldPos() const { return Truck.Pos; }
	float GetTruckYaw() const { return Truck.Yaw; }
	int32 NavDestSel = 0;
	int32 NavRerouteEvents = 0;
	bool bNavMapOpen = false;

	// ================= M5 public hooks (company-ui / auto scripts) =================
	int32 GetCurrentSlot() const { return CurrentSlot; }             // 1..3；0 = 尚未选定槽
	bool SaveCareerNow(const TCHAR* Where = TEXT("manual")) { return SaveCareer(Where); }
	bool EnterCompany(int32 Tab = 0);                                // 联运公司 6 tab（0 总览/1 车头/2 挂车/3 司机/4 财务/5 账本）
	void EnterSaveSlots();                                           // 公司存档页
	bool LoadSlotAndEnter(int32 Slot);                               // 读取槽（损坏自动回退备份）；有 Resume 时进 Slots + Modal=6
	bool NewCareerInSlot(int32 Slot, const FString& Name, int32 Brand);
	bool SaveToCurrentSlot(const TCHAR* Where = TEXT("manual"));     // 手动保存覆盖当前槽
	bool SaveAsSlot(int32 Slot);                                     // 另存为空槽
	bool DeleteSlot(int32 Slot);
	bool RenameSlot(int32 Slot, const FString& Name);
	bool RestoreBackup(int32 Slot, int32 BackupIndex);
	void RefreshSlotCards();
	void RefreshSlotBackups();
	bool ResumeSavedContract();                                      // 继续本趟（读 Resume 快照恢复合同/位置/站点）
	void AbandonSavedContract();                                     // 放弃回车库（清 Resume，回公司页）
	// M5 weather / time-of-day (weather-time): read-only state for HUD / auto scripts + debug clock overrides.
	const FShanhaiWeatherRuntime& GetWeather() const { return Weather; }
	FString GetWeatherLabel() const { return Weather.HudLabel(); }
	// Debug / auto-script clock override: InMinutes < 0 restores the career clock; InMode = -1 auto / 0 clear / 1 rain / 2 fog.
	void SetWeatherDebugClock(int64 InMinutes, int32 InMode) { WeatherDebugMinutes = InMinutes; WeatherDebugMode = InMode; }
	void ClearWeatherDebugClock() { WeatherDebugMinutes = -1; WeatherDebugMode = -1; }
	int64 GetWeatherDebugMinutes() const { return WeatherDebugMinutes; }
	int32 GetWeatherDebugMode() const { return WeatherDebugMode; }

private:
	friend struct FShanhaiWorldGen;
	friend class FShanhaiWeatherRuntime;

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
	void ApplyWeather(int32 InWeather, EShanhaiMode Mood);
	void CycleWeather();
	void TogglePause();
	void ToggleView();
	void ToggleCruise(); // M5.2 DEF-01: F edge → toggle Truck.bCruise (+ toast/log)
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
	void SetWeatherModeSetting(int32 Mode);   // -1 auto / 0 lock clear / 1 lock rain / 2 lock fog → Career.WeatherMode + save + log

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
	void BuildTraffic();
	void UpdateTraffic(float Dt);
	void BuildTruckWorld();
	void ResetTruckSim();
	void TickTruck(float Dt, float Throttle, float Brake, float SteerAxis, bool bHandbrake);
	void UpdateTruckVisuals(float Dt);
	void UpdateTruckCamera(float Dt);
	float TerrainHeight(float X, float Z) const;
	// ---- M5 world elevation + branch driving (ShanhaiWorldGen.cpp) ----
	float WorldElevationAtCompS(float CompS) const;      // composed-route S -> elevation (zone -> city/corridor profile)
	float WorldBranchElevationAt(const FString& BranchId, float BS) const;
	float WorldElevationAtXY(float X, float Y) const;    // world-space elevation used by TerrainHeight()
	void WorldPlaceTruckOnBranch(const FString& BranchId, float BS, float Lat, float Speed);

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
	// ---- M5: save slots / company flow / clock / resume / input (ShanhaiGameMode.cpp + ShanhaiAutoGameplay.cpp) ----
	void AdvanceGameClock(float Dt);             // Playing/自由漫游时推进 1:12 游戏时钟 + 司机 tick
	void SaveResumeSnapshot();                   // 把当前合同/车辆位置/多站进度/货损写入 Career.Resume
	void ApplyCompanyActionByIndex(int32 Index, bool bConfirmed); // BuildCompanyActions 的 Index -> ShanhaiCompany 调用
	bool ReadInputSlots();                       // 存档页输入（HitSlots）
	bool ReadInputCompany();                     // 公司页输入（HitCompany）
	void RefreshCompanyUi();                     // 同步 CompanyTab 等到 Ui + 刷新 ResumeLabel
	void AutoSaveIfDue(float Dt);                // 定时自动保存（30 秒保底）
	void RouteToCompanyOrMenu();                 // 旧页下线后的统一返回
	// ---- M5: facility panel (E) / nav map (V) / 5-step company guide ----
	bool ReadInputFacility();
	bool ReadInputNavMap();
	void OpenFacilityPanel(int32 PoiIndex);
	void ExecuteFacilityAction(int32 Row);
	void UpdateGuide();
	int32 FindFacilityPoiAtTruck(bool bIncludeStops = false) const;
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
	bool UpdateWeatherAuto(float Dt);        // ShanhaiAuto.cpp: `weather` script (M5 time x weather shots + cockpit rain/wiper + assertions)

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
	// M5: one child root per trailer type under TrailerRoot (index 0 box / 1 reefer / 2 flatbed). UpdateTruckVisuals shows
	// only the player's current trailer type (ShanhaiCompany::CurrentTrailerType) and hides all when none is hitched.
	// Legacy fallback (new groups not imported): a single entry = the old truck/trailer group, shown for any type.
	TArray<USceneComponent*> TrailerRoots;
	float TrailerGradeSmoothed = 0.f; // M5: road-grade pitch of the trailer (rad), low-passed so hairpin terrain samples do not pop
	// M5 P1: the 4 tractor models (sh_light/mid/eco/heavy) share the Shacman exterior; its body paint slot
	// (Procedural_Car_paint, Interchange M_ClearCoat BaseColorFactor) is tinted per current model in UpdateTruckVisuals.
	UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> TractorPaintMID;
	FString TractorPaintModel;
	UPointLightComponent* CabLight = nullptr;
	float WheelSpinAccum = 0.f;
	float CabSteerSmoothed = 0.f;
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
		UPROPERTY() TObjectPtr<USoundBase> SndHorn;
	UPROPERTY() TObjectPtr<USoundBase> SndChime;
	UPROPERTY() TObjectPtr<USoundBase> SndClick;
	UPROPERTY() TObjectPtr<UAudioComponent> AudEngine;
	UPROPERTY() TObjectPtr<UAudioComponent> AudRoad;
	UPROPERTY() TObjectPtr<UAudioComponent> AudAmb;
		bool bCockpitBuilt = false;
	bool bAudioBuilt = false;
	float SeatFov = 96.f;
	float SeatForward = 0.f;
	float SeatHeight = 0.f;
	float SeatLateral = 0.f;
	float SeatPitch = -2.5f;
	float SeatHorizon = 0.f;
	bool bSeatMenu = false;
	int32 SeatSel = 0;
	float LookYaw = 0.f;
	float LookPitch = 0.f;
	bool bLookWasHeld = false;
	FVector2D LookMousePrev = FVector2D::ZeroVector;
	float MasterVolume = 0.7f;
	float EngVolSm = 0.f, RoadVolSm = 0.f, AmbVolSm = 0.f;
	bool bHornWasDown = false;

	// ---------------------------------------------------------------- M4 continuous world runtime
	bool bWorldMode = false;                // world session / world menu backdrop active (replaces legacy scenes)
	bool bWorldMenu = true;                 // city-select menu is the shipped main menu (legacy auto scripts clear it)
	FShanhaiWorldRuntime WorldRt;
	// M5 navigation session state (ShanhaiWorldGen.cpp: NavigateTo / TickNavigation)
	bool bNavActive = false;
	bool bNavArrived = false;
	ShanhaiNav::FRoute NavRoute;
	ShanhaiNav::FGuidance NavGuide;
	TArray<ShanhaiNav::FDestination> NavDests;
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

	// ---- M5 weather / time-of-day (ShanhaiWeather.*) ----
	FShanhaiWeatherRuntime Weather;
	int64 WeatherDebugMinutes = -1;   // >= 0: freeze the visual clock at this minute-of-day (auto scripts / console debug)
	int32 WeatherDebugMode = -1;      // -1 auto / 0 clear / 1 rain / 2 fog (only used while WeatherDebugMinutes >= 0)
	int32 WeatherFailCount = 0;       // `weather` auto script: failed assertions
	float AutoWiperAngleA = 0.f;      // `weather` auto script: wiper angle at the first cockpit shot

	// ---------------------------------------------------------------- M5: save slots / company state
	int32 CurrentSlot = 0;                  // 1..3；0 = 未选槽（默认档在内存）
	bool bSlotsBoot = false;                // 启动流程：先到公司存档页
	int32 PendingCompanyKind = 0;           // 二次确认中的 action Kind / Target / Arg / Index
	int32 PendingCompanyIndex = -1;
	FString PendingCompanyTarget, PendingCompanyArg;
	double AutoSaveAt = 0.0;                // 下次定时自动保存的 RealTime
	float CompanyRefreshT = 0.f;
	bool bResumePromptShown = false;
	bool bGuideHidden = false;              // G toggles the guide card visibility (session only)
	int32 FacilityPoiIndex = -1;            // world POI index that opened the facility panel
	TArray<FString> FacilityActions;        // action ids parallel to Ui.FacilityRows
	// ---------------------------------------------------------------- state
	EShanhaiState State = EShanhaiState::Menu;
	EShanhaiMode Mode = EShanhaiMode::Truck;
	EShanhaiMode MenuBackdrop = EShanhaiMode::Truck;
	EShanhaiMode MenuHover = EShanhaiMode::Truck;
	EShanhaiView View = EShanhaiView::Chase;
	EShanhaiState PausedFrom = EShanhaiState::Playing;
	FShanhaiUi Ui;
	FShanhaiRoute TruckRoute;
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
	FString BenchWeather;             // optional weather-state bench: -ShanhaiBenchWeather=clear|rain|fog (default clear)
	int32 QualityPreset = 0;          // M4.2: shipped default tier = High (0); -ShanhaiQuality=low|medium|high
};
