// Copyright (c) 2026 Shanhai Between. All Rights Reserved.
//
// M5 navigation core (world-nav-core): real road graph (three cities + four 重庆 branch loops + two corridors),
// A* / Dijkstra pathfinding, POI / landmark / city destinations, multi-waypoint ordering, live guidance
// (next maneuver / distance / remaining distance+time), deviation detection + automatic reroute, and session
// exploration of graph edges. Pure C++ (no UObject / UWorld dependency) so UI, auto scripts and tests can all call it.
//
// See docs/M5_WORLD_NAV_SPEC.md for the API contract and integration notes.
#pragma once

#include "CoreMinimal.h"
#include "ShanhaiRoute.h"

struct FShanhaiCityRecipe;

namespace ShanhaiNav
{
	// ---------------------------------------------------------------------------------------------------- enums / small types
	enum class ETurn : uint8 { Straight, SlightLeft, Left, SharpLeft, SlightRight, Right, SharpRight, UTurn, Arrive };
	const TCHAR* TurnName(ETurn T);
	// Signed angle (deg) from the travel direction `From` to `To`: positive = right turn, negative = left turn.
	float TurnAngleDeg(const FVector2D& From, const FVector2D& To);
	ETurn TurnFromAngle(float AngleDeg);

	struct FNode
	{
		FString Id;                // "city:chongqing" / "poi:cq_jiujie_parking" / "lm:cq_panlong" / "junc:cq_airport_loop:a" / "portal:xian"
		FString Name;              // display name (Chinese)
		FString CityId, RoadId, PoiId, LandmarkSlug;
		FVector2D Pos = FVector2D::ZeroVector; // world metres (on the road centreline)
		float Z = 0.f;             // terrain elevation (m)
		float S = 0.f;             // arc length on its road (artery local S / branch S / corridor S)
		int32 Kind = 0;            // 0 road/junction, 1 stop, 2 landmark, 3 city hub, 4 branch junction, 5 corridor stop
		bool bPoi = false, bLandmark = false, bCity = false, bBranch = false, bCorridor = false, bPortal = false;
	};

	struct FEdge
	{
		FString Id, RoadId, RoadName;
		int32 From = 0, To = 0;
		float Length = 0.f;        // metres
		float SpeedKph = 50.f, TimeSec = 0.f;
		bool bBranch = false, bCorridor = false;
		TArray<FVector2D> Pts;     // geometry in travel direction (From -> To), roughly every 6-10 m
		float ZFrom = 0.f, ZTo = 0.f;
	};

	struct FGraph
	{
		TArray<FNode> Nodes;
		TArray<FEdge> Edges;
		TArray<TArray<int32>> Out; // node index -> outgoing edge indices
		TArray<FString> Warnings;
		bool bBuilt = false;
		int32 FindNode(const FString& Id) const;
	};

	struct FPlanOptions
	{
		float WeightDistance = 0.f;   // cost per metre
		float WeightTimeSec = 1.f;    // cost per second (default: fastest route)
		bool bAllowBranches = true;   // allow city branch loop roads
		bool bAllowCorridors = true;  // allow inter-city corridors
		bool bOptimizeOrder = true;   // reorder multi-waypoints (nearest neighbour + 2-opt)
	};

	enum class EAlgo : uint8 { AStar, Dijkstra };

	struct FPathResult
	{
		bool bValid = false;
		TArray<int32> Nodes;       // node indices from start to goal
		TArray<int32> Edges;       // directed edge indices (Nodes.Num()-1)
		float Weight = 1e9f, DistanceM = 0.f, TimeSec = 0.f;
		int32 Expanded = 0;        // nodes popped (for A*/Dijkstra comparison logs)
	};

	struct FDestination
	{
		FString NodeId, Name, Kind, CityId;
		FVector2D Pos = FVector2D::ZeroVector;
		float Z = 0.f;
	};

	struct FLegInfo { FString FromName, ToName; float DistanceM = 0.f, TimeSec = 0.f, Weight = 0.f; };

	struct FInstruction
	{
		ETurn Turn = ETurn::Straight;
		FString Text;              // "右转进入 渝北空港物流园环线" / "到达 空港物流园"
		FString RoadName;          // road after the maneuver ("" for Arrive)
		float AtM = 0.f;           // cumulative route distance where the maneuver happens
		float DistanceM = 0.f;     // remaining distance to the maneuver (filled by UpdateProgress / Guidance)
		int32 LegIndex = 0;
		bool bArrive = false;
		FString NodeId;            // node where the maneuver happens (arrival node for bArrive)
	};

	struct FRoute
	{
		bool bValid = false;
		FString StartNodeId, DestNodeId, DestName;
		TArray<FString> Targets;     // ordered target node ids (via waypoints + final destination)
		TArray<FString> TargetNames;
		TArray<FLegInfo> Legs;
		TArray<FVector2D> Pts;       // full route geometry (world metres)
		TArray<float> Cum;           // cumulative distance at each sample (m)
		TArray<int32> EdgeOf;        // graph edge index at each sample (-1 = synthetic)
		TArray<FInstruction> Insts;
		float TotalM = 0.f, TotalTimeSec = 0.f, TotalWeight = 0.f;
		int32 Expanded = 0;
		EAlgo AlgoUsed = EAlgo::AStar;
		FPlanOptions Opt;
		// live state (maintained by UpdateProgress / Guidance)
		float TravelledM = 0.f, RemainingM = 0.f, RemainingTimeSec = 0.f, LateralM = 0.f;
		bool bOffRoute = false;
		float OffRouteHold = 0.f, RerouteCooldown = 0.f;
		int32 NextInst = 0, CurTarget = 0, RerouteCount = 0;
	};

	struct FGuidance
	{
		bool bValid = false;
		ETurn Turn = ETurn::Straight;
		FString Text, RoadName, DestName;
		float NextDistM = 0.f, RemainingM = 0.f, RemainingTimeSec = 0.f, TravelledM = 0.f;
		int32 Leg = 0, NextInst = 0;
		bool bArrive = false;
		float LateralM = 0.f;
		bool bOffRoute = false;
	};

	struct FDriveProj
	{
		FString RoadId;            // "" = artery, otherwise branch id
		bool bOnBranch = false;
		float S = 0.f;             // branch arc length when on a branch
		float Lat = 0.f, Limit = 8.15f; // lateral offset / drivable lateral limit on the current road
		float ArteryS = 0.f, ArteryLat = 0.f;
		FShanhaiRouteFrame Frame;  // branch frame when on a branch
	};

	// ---------------------------------------------------------------------------------------------------- graph / session
	// Global graph: every city artery + branch loop + corridor, connected at portals and shared junction nodes.
	const FGraph& GlobalGraph();
	// Per-city graph slice (same node/edge indices as GlobalGraph, restricted to that city's artery + branches).
	const FGraph& CityGraph(const FString& CityId);
	void ReleaseGraph();            // drop caches (recipes are static; mainly for tests)
	int32 FindNodeIndex(const FString& NodeId);

	// ---------------------------------------------------------------------------------------------------- drive projection
	// Used by TickTruck in world mode: projects the truck onto the artery or onto the nearest branch loop and decides
	// (with heading hysteresis) whether it is on a branch. `City` may be null (corridor / journey -> artery only).
	bool ProjectDrive(const FShanhaiCityRecipe* City, const FShanhaiRoute& Artery, const FString& CurRoadId,
		const FVector2D& Pos, float Yaw, FDriveProj& Out);
	// Nearest road (artery / branch / corridor) to a world position. Distances are to the centreline (metres).
	bool NearestRoad(const FVector2D& Pos, FString* OutRoadId = nullptr, float* OutS = nullptr, float* OutLat = nullptr, float* OutDist = nullptr);

	// ---------------------------------------------------------------------------------------------------- pathfinding
	FPathResult FindPath(int32 FromNode, int32 ToNode, const FPlanOptions& Opt = FPlanOptions(), EAlgo Algo = EAlgo::AStar);
	FPathResult FindPathByIds(const FString& FromId, const FString& ToId, const FPlanOptions& Opt = FPlanOptions(), EAlgo Algo = EAlgo::AStar);

	// ---------------------------------------------------------------------------------------------------- destinations
	bool ResolveDestination(const FString& Query, FString& OutNodeId, FString& OutName);
	TArray<FDestination> ListDestinations(const FString& CityIdFilter = FString());
	TArray<FString> ListDestinationQueries(const FString& CityIdFilter = FString());
	// UI filter for the full-screen map destination list: CityFilter -1 = all; 0 重庆 / 1 西安 / 2 成都 / 3 走廊
	// (keeps Dests whose CityId is chongqing / xian / chengdu / corridor).
	TArray<FDestination> FilteredDestinations(const TArray<FDestination>& Dests, int32 CityFilter);

	// ---------------------------------------------------------------------------------------------------- route planning
	FRoute PlanRoute(const FString& FromNodeId, const TArray<FString>& TargetQueries, const FPlanOptions& Opt = FPlanOptions(), EAlgo Algo = EAlgo::AStar);
	FRoute PlanRouteFromPos(const FVector2D& Pos, float TruckYaw, const TArray<FString>& TargetQueries, const FPlanOptions& Opt = FPlanOptions(), EAlgo Algo = EAlgo::AStar);
	// Live progress: projects Pos onto the route, updates Travelled/Remaining/NextInst/Lateral, detects sustained lateral
	// deviation and (cooldown permitting) automatically reroutes to the remaining targets. Returns true if rerouted.
	bool UpdateProgress(FRoute& Route, const FVector2D& Pos, float Dt, float OffRouteThresholdM = 28.f, float OffRouteHoldSec = 0.55f);
	// Re-plan from the current position to the remaining targets (uses the old route tangent as the heading hint).
	bool Reroute(FRoute& Route, const FVector2D& Pos, float Dt = 0.f);
	FGuidance Guidance(const FRoute& Route);
	// Recompute live instruction distances without projecting position (for UI refresh after teleport).
	void RefreshGuidance(FRoute& Route);

	// ---------------------------------------------------------------------------------------------------- exploration
	// Marks graph edges within RadiusM of Pos as explored (and the edge currently driven) — session scoped, drives the
	// map's explored overlay and the "重庆 4 支路全探索" progress readout. Returns number of newly explored edges.
	int32 MarkExplored(const FVector2D& Pos, float RadiusM = 32.f);
	void ResetExplored();
	int32 ExploredEdgesTotal();
	int32 ExploredEdgesFound();
	float ExploredKmTotal();
	float ExploredKmFound();
	bool IsEdgeExplored(int32 EdgeIdx);

	// ---------------------------------------------------------------------------------------------------- self test
	// Pure algorithmic self-test: graph sanity, A* == Dijkstra weights (several pairs), multi-waypoint ordering, reroute,
	// exploration, guidance. Logs `[Nav][Test] ...` lines and returns the number of failures (0 = PASS).
	int32 RunSelfTest();
}
