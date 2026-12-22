// Copyright (c) 2026 Shanhai Between. All Rights Reserved.
//
// M4 中国连续大地图 — world recipes + runtime data model (world-core).
//
// Design (see docs/WORLD_CORE_NOTES.md):
//   * Every city and every inter-city corridor is described by a plain-data recipe (FCityRecipe / FCorridorRecipe):
//     road splines in WORLD METRES (shared portal points join a city artery to a corridor), roadside theme, building /
//     sign / lamp / tree / pedestrian densities, POIs (stops), landmarks and corridor features (tunnel / bridge / services).
//   * A drive session builds one FShanhaiRoute (TruckRoute) from a concatenation of recipe road control points:
//       city-only  : [city artery]
//       corridor   : [corridor road]
//       journey    : [from city artery] + [corridor] + [to city artery]   (shared portal control point = seamless join)
//     The runtime splits that route into contiguous ZONES (one per city / corridor). The streamer builds a zone a few
//     hundred metres before the truck reaches it and unloads it after the truck has left, so at most one city + the
//     adjacent corridor are active at the same time.
//   * The generator (ShanhaiWorldGen.cpp) is generic: no city-specific geometry code. All buildings / landmarks are real
//     imported GLB StaticMeshes (mint.gg CC0 buildings, Fab/Megascans scanned street houses, landmark GLBs); roads,
//     pavements, markings, terrain sides, lamps, tunnel portals and bridge structures are procedural with PBR materials.
#pragma once

#include "CoreMinimal.h"
#include "ShanhaiRoute.h"

class UActorComponent;

// ---------------------------------------------------------------------------------------------------------------------
//  Road / POI / landmark recipe rows
// ---------------------------------------------------------------------------------------------------------------------

// One road spline. `Control` points are WORLD metres in the shared world frame; consecutive roads that meet at a portal
// reuse the exact same FVector2D so a journey route is C1-continuous through the join.
struct FShanhaiRoadSpline
{
	FString Id;                       // stable road id, e.g. "cq_jiefangbei_ave" / "yx_expressway"
	FString Name;                     // 解放碑大道
	TArray<FVector2D> Control;        // world metres
	float HalfWidth = 8.6f;           // asphalt half width (m)
	float Sidewalk = 4.6f;            // pavement width each side (m); forecourt starts beyond it
	int32 Lanes = 4;                  // total lanes (4 = two each way)
	float SpeedLimit = 50.f;          // km/h (HUD / future signage)
	FString Theme = TEXT("cq_dense"); // roadside theme key (see ShanhaiCityRecipes.inl)
	float BuildDensity = 0.94f;       // 0..1 chance that a lot is built
	float BuildMinH = 10.f;           // street-front building height band (m)
	float BuildMaxH = 34.f;
	float Setback = 16.8f;            // centreline -> street-front facade line (m)
	float SkylineDensity = 0.55f;     // backdrop tower rows (0 = none)
	float LampSpacing = 32.f;         // m between street lamps
	float TreeSpacing = 19.f;         // m between street trees
	float PedDensity = 0.55f;         // 0..1 street-life density
	float VehDensity = 0.5f;          // 0..1 kerb-side parked vehicle density
	bool bHighway = false;            // corridor dual carriageway (median, guardrails, sparse dressing)
};

// A POI / stop the truck can interact with (pickup / delivery / service / landmark / depot / garage).
struct FShanhaiStopDef
{
	FString Id;                       // e.g. "cq_warehouse" (contract Stops[].PoiId uses this)
	FString Name;                     // 山城中心仓
	FString Type;                     // "depot" | "pickup" | "delivery" | "service" | "landmark" | "garage"
	FString DistrictId;               // optional district this stop belongs to
	FString LandmarkSlug;             // optional landmark slug at this stop (e.g. "cq_hongyadong")
	float S = 0.f;                    // local route arc position (m from the city road start)
	float Lat = 11.5f;                // + right of travel / - left (m)
	float Radius = 18.f;              // interaction radius (m)
	bool bDiscoverable = true;
};

// M5: a real, driveable branch / loop road hanging off a city artery. Its world control points start on the artery at
// `StartS` and rejoin it at `EndS` (both recipe-local S on Roads[0]); together with that artery section it forms a loop.
// Branch geometry is owned by the district zone that contains its midpoint (streaming safe: while the truck drives the
// branch, Truck.S is pinned to the branch junction). Stops here are branch-local (S = branch arc length, Lat = branch
// right side); they are also exposed as World POIs / nav destinations and count in the separate branch statistics.
struct FShanhaiBranchRoad
{
	FString Id;                       // road id for NotifyRoad ("cq_airport_loop")
	FString Name;                     // "渝北空港物流园环线"
	FString DistrictId;               // owning district (by junction S)
	TArray<FVector2D> Control;        // world metres; first = artery at StartS, last = artery at EndS
	float StartS = 0.f, EndS = 0.f;   // junction S on the city artery (recipe-local)
	int32 Side = 1;                   // side of the artery the branch leaves (+1 right / -1 left)
	float HalfWidth = 6.2f;           // asphalt half-width (2 lanes)
	float Sidewalk = 2.4f;
	int32 Lanes = 2;
	float SpeedLimit = 35.f;
	float ElevBumpM = 5.f;            // smooth rise above the junction elevation at the loop's midpoint (m)
	float InternalCrossing = 0.f;     // 0 = none; otherwise branch-local S of an internal signalised crossing
	float BuildDensity = 0.075f;      // sparse street-front lots along the branch (counted separately from the artery)
	float LotGap = 12.f;
	float DiscoverRadius = 90.f;
	TArray<FShanhaiStopDef> Stops;    // branch-local POIs (S = branch arc length, Lat = branch right side)
};

// A landmark placement. `Slug` doubles as the career discovery id (cq_hongyadong …). The landmark GLB is looked up as
// asset group "landmark/<CityFolder>/<Slug>" (public/models/landmarks/<city>/<slug>.glb); if it is not imported yet the
// generator skips it and logs a warning — the world still builds.
struct FShanhaiLandmarkDef
{
	FString Slug;                     // "cq_hongyadong"
	FString Name;                     // 洪崖洞
	FString CityFolder;               // "chongqing" / "xian" / "chengdu" (asset sub-folder)
	float S = 0.f;                    // local route arc position (m)
	float Lat = -34.f;                // lateral offset from the road centreline (m)
	float Z = 0.f;                    // base height above the road (m)
	float Yaw = 0.f;                  // extra yaw in degrees; 0 = landmark front (+Y) automatically faces the road (left: +90°, right: -90°)
	float Scale = 1.f;
	float Gap = 15.f;                 // half-length (m) of the street-front gap reserved on the landmark's side
	float DiscoverRadius = 60.f;
	bool bDiscoverable = true;
};

struct FShanhaiDistrictDef
{
	FString Id;
	FString Name;
	float S0 = 0.f, S1 = 0.f;         // local route arc range (m)
	FLinearColor Accent = FLinearColor(1.f, 0.62f, 0.25f);
	FString Blurb;
	// ---- XL-A per-district overrides (defaults inherit the road). City agents tune these per district. ----
	FString Theme;                    // "" = road.Theme (e.g. "dense" | "modern" | "tang" | "mixed" | "old")
	float BuildDensity = -1.f;        // -1 = road.BuildDensity (0..1 chance a lot is built)
	float Setback = 0.f;              // 0 = road.Setback (centreline -> street-front facade line; >= HalfWidth+Sidewalk)
	float BuildMinH = 0.f;            // 0 = road.BuildMinH
	float BuildMaxH = 0.f;            // 0 = road.BuildMaxH
	float SkylineDensity = -1.f;      // -1 = road.SkylineDensity (towers per km ≈ 15 * density, capped 30/zone)
	float LotGap = 0.f;               // extra gap (m) added after every street-front lot — thins density on long districts
	float PedDensity = -1.f;          // -1 = road.PedDensity
	float VehDensity = -1.f;          // -1 = road.VehDensity
};

// A left-side river / moat band (local S range, negative Lat of the quay edge, water width). Several bands per city are
// allowed (e.g. 重庆: 嘉陵江 S 790–1745 then 长江 S 2600–3400 on a 20 km route).
struct FShanhaiRiverBand
{
	float S0 = 0.f, S1 = 0.f;
	float Lat = -58.f;                // quay edge (negative = left of travel)
	float Width = 60.f;
};

// A feature on a corridor: tunnel (procedural gallery), bridge (deck barriers + piers + water), service area (rest bay,
// low buildings, sign), gantry (overhead sign frame) or a landmark (GLB from the landmark table).
struct FShanhaiCorridorFeatureDef
{
	FString Slug;                     // "cor_yushan_sa" / "cor_lintong" / "cor_yushan_tunnel" ...
	FString Name;                     // 渝北服务区 / 华蓥山隧道
	FString Kind;                     // "service" | "tunnel" | "bridge" | "gantry" | "landmark"
	float S0 = 0.f, S1 = 0.f;         // local route arc range (m)
	float Lat = 0.f;                   // lateral offset for service areas / landmarks (m)
	FString LandmarkSlug;             // for Kind == "landmark": career discovery slug (e.g. xa_bingmayong)
	FString CityFolder;               // asset sub-folder for landmarks ("xian")
	float Yaw = 0.f;                   // extra yaw in degrees; 0 = landmark front (+Y) faces the road from the right side
	float Scale = 1.f;
	bool bDiscoverable = true;
};

// Roadside theme override for a stretch of one side of a street (e.g. 老街 scanned rows, 回民街, modern CBD band).
struct FShanhaiThemeBand
{
	int32 Side = 0;                   // +1 right of travel / -1 left
	float S0 = 0.f, S1 = 0.f;         // local route arc range (m)
	FString Theme;                    // "dense" | "modern" | "tang" | "mixed" | "old"
};

struct FShanhaiCityRecipe
{
	FString Id;                       // "chongqing" / "xian" / "chengdu"
	FString Name;                     // 重庆 / 西安 / 成都
	FString EnName;                   // CHONGQING
	FString Badge;                    // 渝 / 陕 / 川
	FString Tagline;                  // 8D 山城 · 两江夜景
	FString Province;                  // 山城 · 长江与嘉陵江交汇
	FString HeroLine;                  // one-line card copy
	FString PlayKm;                    // "约 1.7 km" (P1 test district; XL-A later)
	FVector2D MapPos = FVector2D(0.5f, 0.5f); // 0..1 position on the world map illustration
	uint32 Seed = 1;
	int32 DefaultWeather = 0;         // 0 golden hour / 1 noon / 2 rain / 3 night
	FLinearColor Accent = FLinearColor(1.f, 0.62f, 0.25f);
	int32 SignSet = 0;                // 0 重庆 / 1 西安 / 2 成都 (selects sign ids / densities)
	bool bExitDirection = false;      // true: recipe road runs hub -> outskirt portal (CQ); false: portal -> hub (XA / CD)
	// Optional left-side river / moat bands. `Rivers` is the XL-A list; the legacy single band (RiverS0..RiverWidth) is
	// still honoured when `Rivers` is empty.
	TArray<FShanhaiRiverBand> Rivers;
	float RiverS0 = -1.f, RiverS1 = -1.f, RiverLat = -58.f, RiverWidth = 60.f;
	// XL-A acceptance targets (reported by the city auto-script assertions; not enforced by the generator)
	float TargetRoadKm = 20.f;
	int32 TargetDistricts = 6;
	int32 TargetBuildingsMin = 250, TargetBuildingsMax = 650; // lead 04:08: XL-A street wall may go to 500-650; assert reports actual count
	int32 TargetStopsMin =25, TargetStopsMax = 40;
	float SpawnS = 24.f;              // local S where the truck spawns in city-only mode
	FString DropStopId;               // stop used as the delivery bay (DropS) in city-only mode
	TArray<FShanhaiRoadSpline> Roads; // Roads[0] = artery (drive route); more roads later (XL-A network)
	TArray<FShanhaiThemeBand> ThemeBands;
	TArray<float> Crossings;          // local S of signalised crossings (zebra + building gap)
	TArray<FShanhaiDistrictDef> Districts;
	TArray<FShanhaiLandmarkDef> Landmarks;
	TArray<FShanhaiStopDef> Stops;
	// M5 terrain elevation profile of the artery: (S metres, absolute Z metres). Smooth Hermite between knots. Empty = flat.
	TArray<FVector2D> ElevKnots;
	// M5 driveable branch / loop roads (world control points; see FShanhaiBranchRoad).
	TArray<FShanhaiBranchRoad> Branches;
	TArray<FString> LocalCargo;       // local specialities (market / contract board copy)
	TArray<FString> Mechanics;        // signature mechanics for the city
	FString StartStopId;              // nearest POI to the spawn (hub)
	FString HubStopId;                // warehouse / depot POI
	FString Blurb;
};

struct FShanhaiCorridorRecipe
{
	FString Id;                       // "chengdu_chongqing" / "chongqing_xian"
	FString Name;                     // 渝陕高速 / 成渝高速
	FString ShortName;                // 渝陕线 / 成渝线
	FString FromCity;                 // "chongqing" / "chengdu"
	FString ToCity;                   // "xian" / "chongqing"
	float TargetKm = 22.f;            // design length of the full corridor (15–25 km)
	float BuiltKm = 4.6f;             // length currently built in this prototype segment
	FString TerrainTheme;             // "hills" / "basin" / "mountain"
	uint32 Seed = 1;
	int32 DefaultWeather = 0;
	FLinearColor Accent = FLinearColor(1.f, 0.62f, 0.25f);
	TArray<FShanhaiRoadSpline> Roads; // Roads[0] = the corridor carriageway (From portal -> To portal)
	TArray<FShanhaiCorridorFeatureDef> Features;
	TArray<FShanhaiStopDef> Stops;    // service-area POIs (cor_yushan_sa / cor_yushan_lintong / cor_chengyu_sa)
	TArray<FVector2D> ElevKnots;      // M5 elevation profile: (S metres, absolute Z metres)
	FString Blurb;
};

// ---------------------------------------------------------------------------------------------------------------------
//  Zone runtime
// ---------------------------------------------------------------------------------------------------------------------

// One built (or buildable) zone of the active drive route. `S0..S1` is the composite TruckRoute arc range covered by
// this zone; `LocalOff` is the composite S of the recipe's local S=0 (so composite S = LocalOff + local S).
struct FShanhaiActiveZone
{
	FString Key;                      // "city:chongqing" / "city:chongqing:cq_jfb" / "corridor:chongqing_xian" / "corridor:chongqing_xian:s1"
	FString Kind;                     // "city" | "corridor"
	FString Id;                       // city id or corridor id
	FString DistrictId;               // city district id ("" = whole city / corridor)
	int32 District = -1;              // district index in recipe.Districts (-1 = whole road)
	// Zone covers composite route S in [S0..S1] and recipe-local S in [LocalS0..LocalS1] (same length).
	// Mapping: forward  composite = S0 + (local - LocalS0);  reversed  composite = S0 + (LocalS1 - local).
	float S0 = 0.f, S1 = 0.f;
	float LocalS0 = 0.f, LocalS1 = 0.f;
	float LocalOff = 0.f;             // = S0 (legacy alias)
	bool bReversed = false;
	bool bBuilt = false;
	bool bStatsCounted = false;       // stats are accumulated once per zone (revisits / rebuilds do not double count)
	float BuildMs = 0.f;              // last build time (ms) for logs
	TArray<UActorComponent*> Comps;   // owned components (destroyed on unload)
};

// Per-city / per-corridor counters collected while zones are built (for auto-script assertions + logs).
struct FShanhaiWorldStats
{
	int32 ZonesBuilt = 0;             // zone builds so far this session (may exceed zone count when revisiting)
	int32 PathBuildings = 0, Scanned = 0, Towers = 0, LandmarksPlaced = 0, LandmarksMissing = 0;
	int32 Stops = 0, People = 0, Vehicles = 0, Lights = 0, HismInstances = 0, Signs = 0;
	// M5 separate branch / elevation categories ("新增分类另记"): not part of the XL-A artery budgets above.
	int32 BranchRoads = 0, BranchSignals = 0, BranchStops = 0, BranchBuildings = 0, BranchPois = 0, BranchTrees = 0;
	int32 BranchPeople = 0, BranchVehicles = 0;
	float BranchKm = 0.f;             // total driveable branch length in this zone's city (km)
	float BranchMaxGradePct = 0.f;    // steepest grade on the branch network (%)
	float ElevMinM = 0.f, ElevMaxM = 0.f; // elevation range sampled along the artery (m)
	float LastBuildMs = 0.f, MaxBuildMs = 0.f, TotalBuildMs = 0.f;
};

// A POI of the active session in route + world space (composite S along TruckRoute, world metres).
struct FShanhaiWorldPoi
{
	FString Id, Name, Type, CityId, LandmarkSlug, CorridorId;
	float CompS = 0.f, Lat = 0.f, Radius = 18.f;
	FVector2D WorldPos = FVector2D::ZeroVector;   // world metres
	float WorldZ = 0.f;                           // M5: ground elevation at WorldPos (m)
	bool bCorridor = false;
	bool bVisited = false;
	int32 Segment = 0;
	bool bBranch = false;                         // M5: branch-road POI (not part of the 35/32/32 artery stop count)
	FString BranchId;                             // owning branch road id
	float BranchS = 0.f;                          // branch-local arc length
};

// A landmark placement of the active session (city landmark or corridor landmark such as 临潼兵马俑).
struct FShanhaiWorldLandmark
{
	FString Slug, Name, CityId, CorridorId;
	float CompS = 0.f, Lat = 0.f, Radius = 60.f;
	FVector2D WorldPos = FVector2D::ZeroVector;
	bool bCorridor = false;
	bool bAssetPresent = false;       // GLB imported & present (false = reserved slot, discovers by proximity anyway)
	bool bDiscoverable = true;
	bool bDiscovered = false;
};

// Active world session: the composed drive route split into contiguous zones + POI / landmark tables.
struct FShanhaiWorldRuntime
{
	FString SessionKind;              // "city" | "journey" | "corridor"
	FString CurrentCityId;
	FString DestCityId;
	FString CorridorId;
	FString JourneyId;                // "chongqing" | "chongqing_xian" | ...
	int32 CurrentSeg = -1;
	float StartCompS = 24.f;
	float DropCompS = 0.f;
	TArray<FShanhaiActiveZone> Zones;
	TArray<FShanhaiWorldPoi> Pois;
	TArray<FShanhaiWorldLandmark> Landmarks;
	TMap<FString, FShanhaiWorldStats> Stats;   // keyed by city id / corridor id
	int32 VisitEvents = 0, LandmarkEvents = 0, StopEvents = 0; // discovery callbacks that returned "new"
	FString LastVisitCity;            // last city that fired NotifyVisit/NotifyRoad (district changes do not re-fire)
	// M5 branch driving state (set by TickTruck's network projection; used for streaming pin + elevation + discovery).
	FString NavRoadId;                // "" = artery; otherwise the branch road the truck currently drives on
	float NavRoadS = 0.f;             // branch-local arc length (0 on the artery)
	FString LastDiscoveryRoadId;      // last road id reported through NotifyRoad (M5 branch discovery edge-trigger)
};

// ---------------------------------------------------------------------------------------------------------------------
//  Recipe registry + helpers (implemented in ShanhaiWorld.cpp)
// ---------------------------------------------------------------------------------------------------------------------
namespace ShanhaiWorld
{
	const TArray<FShanhaiCityRecipe>& Cities();
	const FShanhaiCityRecipe* FindCity(const FString& Id);
	const TArray<FShanhaiCorridorRecipe>& Corridors();
	const FShanhaiCorridorRecipe* FindCorridor(const FString& Id);
	// Corridor that directly connects A and B (either direction); nullptr if none.
	const FShanhaiCorridorRecipe* FindCorridorBetween(const FString& A, const FString& B);

	// Landmark GLB: returns the asset group key ("landmark/<cityFolder>/<slug>") if it has imported meshes, else "".
	// Tries the landmark/<cityFolder>/<slug> group first and a few historical fallbacks (landmark/<slug>, lm/<slug>).
	FString ResolveLandmarkGroup(const FString& CityFolder, const FString& Slug);
	FString LandmarkGroupKey(const FString& CityFolder, const FString& Slug);

	// All landmarks of a city (including ones hosted on a corridor, e.g. xa_bingmayong at 临潼).
	TArray<const FShanhaiLandmarkDef*> CityLandmarks(const FString& CityId);
	const FShanhaiLandmarkDef* FindLandmark(const FString& Slug);
	// All POIs: city stops + corridor service areas. OutCityId is the owning city id or "corridor".
	TArray<const FShanhaiStopDef*> CityStops(const FString& CityId);
	const FShanhaiStopDef* FindStop(const FString& PoiId);

	// World coordinates (metres) of a recipe-space point on a road (S local, Lat) — for the world map / POI markers.
	FVector2D RoadPointWorld(const FShanhaiRoadSpline& Road, float S, float Lat);
	float RoadLength(const FShanhaiRoadSpline& Road);

	// ---- M5 terrain elevation (pure, data-driven) ----
	// Smooth elevation profile: Hermite interpolation through (S, Z) knots; empty profile = 0.
	float ElevAtKnots(const TArray<FVector2D>& Knots, float S);
	float CityElevation(const FShanhaiCityRecipe& C, float S);          // artery elevation at recipe-local S (m)
	float CorridorElevation(const FShanhaiCorridorRecipe& C, float S);
	// Branch elevation: junction elevation + a smooth bump that is 0 at both junctions (so the branch meets the artery).
	float BranchElevation(const FShanhaiCityRecipe& C, const FShanhaiBranchRoad& B, float BS);
	// Elevation at an arbitrary world (x, y) inside a city: nearest artery S -> CityElevation.
	float CityElevationAtXY(const FShanhaiCityRecipe& C, float X, float Y);
	// Nearest artery arc-length S to a world (x, y) inside a city (used to pin branch POIs to the artery for streaming/HUD).
	float CityNearestS(const FShanhaiCityRecipe& C, float X, float Y);

	// ---- M5 branch roads ----
	const TArray<FShanhaiBranchRoad>& CityBranches(const FString& CityId);
	const FShanhaiBranchRoad* FindBranch(const FString& BranchId);
	TArray<const FShanhaiStopDef*> CityBranchStops(const FString& CityId);
	float BranchLength(const FShanhaiBranchRoad& B);
	FVector2D BranchPointWorld(const FShanhaiBranchRoad& B, float S, float Lat);
	FShanhaiRouteFrame BranchFrameAt(const FShanhaiBranchRoad& B, float S);
	// Nearest branch point: OutDist = distance from (X,Y) to the branch centreline, OutS = branch arc length.
	bool NearestBranchPoint(const FShanhaiBranchRoad& B, float X, float Y, float& OutS, float& OutDist, float& OutLat);
}
