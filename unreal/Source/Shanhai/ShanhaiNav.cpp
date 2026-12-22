// Copyright (c) 2026 Shanhai Between. All Rights Reserved.
//
// M5 navigation core (world-nav-core) — see ShanhaiNav.h / docs/M5_WORLD_NAV_SPEC.md.
// Builds one real road graph out of the world recipes:
//   * every city artery (stops / landmarks as nodes, junction nodes where a branch loop forks / merges)
//   * every 重庆 branch loop (4 loops, 9.88 km) as a chain between its two artery junctions
//   * both inter-city corridors, connected to the city portals (portal:chongqing / portal:xian / portal:chengdu)
// and runs A* / Dijkstra, multi-waypoint ordering (exact Held-Karp for <= 9 targets, nearest-neighbour + 2-opt above),
// live guidance, deviation detection + reroute, and session-scoped edge exploration.
#include "ShanhaiNav.h"
#include "ShanhaiWorld.h"
#include "Algo/Reverse.h"

namespace
{
	const float INF = 1e18f;

	// sampled route polyline between two arc positions on a control-point spline
	struct FNavState
	{
		ShanhaiNav::FGraph Global;
		TMap<FString, ShanhaiNav::FGraph> CityGraphs;
		TArray<bool> Explored;
		bool bBuilt = false;
	};
	FNavState& State()
	{
		static FNavState S;
		return S;
	}

	float PolylineDist(const FVector2D& P, const TArray<FVector2D>& Pts, int32* OutSeg = nullptr, float* OutAlong = nullptr)
	{
		float Best = INF, Acc = 0.f, BestAlong = 0.f;
		int32 BestSeg = 0;
		if (Pts.Num() == 0) { if (OutAlong) { *OutAlong = 0.f; } return INF; }
		if (Pts.Num() == 1) { if (OutAlong) { *OutAlong = 0.f; } return FVector2D::Distance(P, Pts[0]); }
		for (int32 i = 0; i + 1 < Pts.Num(); ++i)
		{
			const FVector2D A = Pts[i], B = Pts[i + 1];
			const FVector2D AB = B - A;
			const float L2 = FMath::Max(1e-6f, AB.SizeSquared());
			const float T = FMath::Clamp(FVector2D::DotProduct(P - A, AB) / L2, 0.f, 1.f);
			const float D = FVector2D::Distance(P, A + AB * T);
			if (D < Best) { Best = D; BestSeg = i; BestAlong = Acc + T * FMath::Sqrt(L2); }
			Acc += FMath::Sqrt(L2);
		}
		if (OutSeg) { *OutSeg = BestSeg; }
		if (OutAlong) { *OutAlong = BestAlong; }
		return Best;
	}

	float PolylineLength(const TArray<FVector2D>& Pts)
	{
		float L = 0.f;
		for (int32 i = 1; i < Pts.Num(); ++i) { L += FVector2D::Distance(Pts[i - 1], Pts[i]); }
		return L;
	}

	// Spline wrapper with a 2 m arc-length table (built once per control list during graph construction).
	struct FRoadCurve
	{
		FShanhaiRoute R;
	};
	void BuildCurve(FRoadCurve& C, const TArray<FVector2D>& Control)
	{
		C.R.Build(Control, 2.f);
	}
	TArray<FVector2D> SampleCurve(const FShanhaiRoute& R, float S0, float S1, float Step = 8.f)
	{
		TArray<FVector2D> Out;
		if (R.Pts.Num() < 2) { return Out; }
		S0 = FMath::Clamp(S0, 0.f, R.Length); S1 = FMath::Clamp(S1, 0.f, R.Length);
		if (S1 < S0) { Swap(S0, S1); }
		if (S1 - S0 < 0.05f)
		{
			const FVector2D P = R.PointAt(S0);
			Out.Add(P); Out.Add(P + FVector2D(0.01f, 0.f));
			return Out;
		}
		for (float S = S0; S < S1 - 0.01f; S += Step) { Out.Add(R.PointAt(S)); }
		Out.Add(R.PointAt(S1));
		return Out;
	}

	// ---------------------------------------------------------------------------------------------------- graph builder
	struct FGraphBuilder
	{
		ShanhaiNav::FGraph G;
		TMap<FString, int32> Idx;

		int32 AddNode(const FString& Id, const FString& Name, const FVector2D& Pos, float Z, const FString& CityId, const FString& RoadId, float S, int32 Kind, const FString& PoiId = FString(), const FString& Landmark = FString())
		{
			if (const int32* Found = Idx.Find(Id)) { return *Found; }
			ShanhaiNav::FNode N;
			N.Id = Id; N.Name = Name; N.Pos = Pos; N.Z = Z; N.CityId = CityId; N.RoadId = RoadId; N.S = S; N.Kind = Kind; N.PoiId = PoiId; N.LandmarkSlug = Landmark;
			N.bPoi = Kind == 1 || Kind == 5; N.bLandmark = Kind == 2; N.bCity = Kind == 3; N.bBranch = Kind == 4; N.bCorridor = Kind == 5;
			const int32 I = G.Nodes.Add(N);
			Idx.Add(Id, I);
			return I;
		}

		void AddDirected(int32 A, int32 B, const FString& RoadId, const FString& RoadName, float SpeedKph, const TArray<FVector2D>& Pts, bool bBranch, bool bCorridor, float ZA, float ZB)
		{
			if (A == B || Pts.Num() < 2) { return; }
			ShanhaiNav::FEdge E;
			E.Id = FString::Printf(TEXT("e%d"), G.Edges.Num());
			E.RoadId = RoadId; E.RoadName = RoadName; E.From = A; E.To = B; E.Pts = Pts;
			E.Length = PolylineLength(Pts);
			E.SpeedKph = FMath::Max(5.f, SpeedKph);
			E.TimeSec = E.Length / (E.SpeedKph / 3.6f);
			E.bBranch = bBranch; E.bCorridor = bCorridor; E.ZFrom = ZA; E.ZTo = ZB;
			G.Edges.Add(E);
		}

		// Adds both travel directions (road is two-way in the nav model) with the reversed geometry for the return edge.
		void AddTwoWay(int32 A, int32 B, const FString& RoadId, const FString& RoadName, float SpeedKph, const TArray<FVector2D>& Pts, bool bBranch, bool bCorridor, float ZA, float ZB)
		{
			AddDirected(A, B, RoadId, RoadName, SpeedKph, Pts, bBranch, bCorridor, ZA, ZB);
			TArray<FVector2D> Rev = Pts;
			Algo::Reverse(Rev);
			AddDirected(B, A, RoadId, RoadName, SpeedKph, Rev, bBranch, bCorridor, ZB, ZA);
		}

		int32 NodeAt(int32 S) const { return S; }
	};

	int32 MakeNodeId(FGraphBuilder& B, const FString& Id, const FString& Name, const FVector2D& Pos, float Z, const FString& CityId, const FString& RoadId, float S, int32 Kind, const FString& PoiId = FString(), const FString& Landmark = FString())
	{
		return B.AddNode(Id, Name, Pos, Z, CityId, RoadId, S, Kind, PoiId, Landmark);
	}

	// ---------------------------------------------------------------------------------------------------- graph construction
	void BuildGlobalGraph(ShanhaiNav::FGraph& G)
	{
		G = ShanhaiNav::FGraph();
		FGraphBuilder B;
		B.G = G;

		// ---------------- phase 1: cities (artery + branch loops) ----------------
		for (const FShanhaiCityRecipe& C : ShanhaiWorld::Cities())
		{
			if (C.Roads.Num() == 0 || C.Roads[0].Control.Num() < 2) { continue; }
			const FShanhaiRoadSpline& Rd = C.Roads[0];
			FRoadCurve Curve; BuildCurve(Curve, Rd.Control);
			const FShanhaiRoute& R = Curve.R;

			struct FMainNode { int32 Index = -1; float S = 0.f; int32 Order = 0; };
			TArray<FMainNode> Chain;

			// end nodes: hub (city) and portal
			const FString CityNodeId = TEXT("city:") + C.Id;
			const FString PortalId = TEXT("portal:") + C.Id;
			const int32 CityNode = B.AddNode(CityNodeId, C.Name, R.PointAt(C.bExitDirection ? 0.f : R.Length), ShanhaiWorld::CityElevation(C, C.bExitDirection ? 0.f : R.Length), C.Id, Rd.Id, C.bExitDirection ? 0.f : R.Length, 3);
			const int32 PortalNode = B.AddNode(PortalId, C.Name + TEXT(" · 出城口"), R.PointAt(C.bExitDirection ? R.Length : 0.f), ShanhaiWorld::CityElevation(C, C.bExitDirection ? R.Length : 0.f), C.Id, Rd.Id, C.bExitDirection ? R.Length : 0.f, 4);
			if (C.bExitDirection) { Chain.Add({ CityNode, 0.f, 0 }); Chain.Add({ PortalNode, R.Length, 9 }); }
			else { Chain.Add({ PortalNode, 0.f, 0 }); Chain.Add({ CityNode, R.Length, 9 }); }

			// artery POIs (stops) — xa_linTong is hosted on the corridor, emitted in phase 2
			for (const FShanhaiStopDef& St : C.Stops)
			{
				if (C.Id == TEXT("xian") && St.Id == TEXT("xa_linTong")) { continue; }
				if (St.S < 2.f || St.S > R.Length - 2.f) { continue; }
				const int32 I = B.AddNode(TEXT("poi:") + St.Id, St.Name, R.PointAt(St.S), ShanhaiWorld::CityElevation(C, St.S), C.Id, Rd.Id, St.S, 1, St.Id);
				Chain.Add({ I, St.S, 1 });
			}
			// artery landmarks
			for (const FShanhaiLandmarkDef& L : C.Landmarks)
			{
				if (L.S < 2.f || L.S > R.Length - 2.f) { continue; }
				const int32 I = B.AddNode(TEXT("lm:") + L.Slug, L.Name, R.PointAt(L.S), ShanhaiWorld::CityElevation(C, L.S), C.Id, Rd.Id, L.S, 2, FString(), L.Slug);
				Chain.Add({ I, L.S, 2 });
			}
			// branch junctions
			for (const FShanhaiBranchRoad& Br : C.Branches)
			{
				const FString JA = FString::Printf(TEXT("junc:%s:a"), *Br.Id);
				const FString JB = FString::Printf(TEXT("junc:%s:b"), *Br.Id);
				const int32 A = B.AddNode(JA, Br.Name + TEXT(" · 入口"), R.PointAt(Br.StartS), ShanhaiWorld::CityElevation(C, Br.StartS), C.Id, Br.Id, Br.StartS, 4);
				const int32 Z = B.AddNode(JB, Br.Name + TEXT(" · 出口"), R.PointAt(Br.EndS), ShanhaiWorld::CityElevation(C, Br.EndS), C.Id, Br.Id, Br.EndS, 4);
				Chain.Add({ A, Br.StartS, 3 }); Chain.Add({ Z, Br.EndS, 3 });
			}
			Chain.Sort([](const FMainNode& A, const FMainNode& Bm) { if (!FMath::IsNearlyEqual(A.S, Bm.S, 0.01f)) { return A.S < Bm.S; } return A.Order < Bm.Order; });

			// artery chain edges
			for (int32 i = 0; i + 1 < Chain.Num(); ++i)
			{
				const FMainNode& A = Chain[i], &Bm = Chain[i + 1];
				const TArray<FVector2D> Pts = SampleCurve(R, A.S, Bm.S, 8.f);
				B.AddTwoWay(A.Index, Bm.Index, Rd.Id, Rd.Name, Rd.SpeedLimit > 0.f ? Rd.SpeedLimit : 50.f, Pts, false, false,
					ShanhaiWorld::CityElevation(C, A.S), ShanhaiWorld::CityElevation(C, Bm.S));
			}

			// branch loops: junction A -> branch stops (by S) -> junction B
			for (const FShanhaiBranchRoad& Br : C.Branches)
			{
				FRoadCurve BC; BuildCurve(BC, Br.Control);
				if (BC.R.Length < 100.f) { continue; }
				struct FBNode { int32 Index = -1; float S = 0.f; };
				TArray<FBNode> BChain;
				const int32 JA = B.Idx.FindRef(FString::Printf(TEXT("junc:%s:a"), *Br.Id));
				const int32 JB = B.Idx.FindRef(FString::Printf(TEXT("junc:%s:b"), *Br.Id));
				BChain.Add({ JA, 0.f });
				TArray<TPair<float, const FShanhaiStopDef*>> SortedStops;
				for (const FShanhaiStopDef& St : Br.Stops) { SortedStops.Add(TPair<float, const FShanhaiStopDef*>(St.S, &St)); }
				SortedStops.Sort([](const TPair<float, const FShanhaiStopDef*>& A, const TPair<float, const FShanhaiStopDef*>& Bs) { return A.Key < Bs.Key; });
				for (const TPair<float, const FShanhaiStopDef*>& Entry : SortedStops)
				{
					const FShanhaiStopDef* St = Entry.Value;
					if (St->S < 5.f || St->S > BC.R.Length - 5.f) { continue; }
					const int32 I = B.AddNode(TEXT("poi:") + St->Id, St->Name, BC.R.PointAt(St->S), ShanhaiWorld::BranchElevation(C, Br, St->S), C.Id, Br.Id, St->S, 1, St->Id);
					BChain.Add({ I, St->S });
				}
				BChain.Add({ JB, BC.R.Length });
				for (int32 i = 0; i + 1 < BChain.Num(); ++i)
				{
					const FBNode& A = BChain[i], &Bm = BChain[i + 1];
					const TArray<FVector2D> Pts = SampleCurve(BC.R, A.S, Bm.S, 8.f);
					B.AddTwoWay(A.Index, Bm.Index, Br.Id, Br.Name, Br.SpeedLimit > 0.f ? Br.SpeedLimit : 35.f, Pts, true, false,
						ShanhaiWorld::BranchElevation(C, Br, A.S), ShanhaiWorld::BranchElevation(C, Br, Bm.S));
				}
			}
		}

		// ---------------- phase 2: corridors (connect portal nodes) ----------------
		for (const FShanhaiCorridorRecipe& K : ShanhaiWorld::Corridors())
		{
			if (K.Roads.Num() == 0 || K.Roads[0].Control.Num() < 2) { continue; }
			const FShanhaiRoadSpline& Rd = K.Roads[0];
			FRoadCurve Curve; BuildCurve(Curve, Rd.Control);
			const FShanhaiRoute& R = Curve.R;
			const int32 FromNode = B.Idx.FindRef(TEXT("portal:") + K.FromCity);
			const int32 ToNode = B.Idx.FindRef(TEXT("portal:") + K.ToCity);
			if (FromNode == -1 || ToNode == -1)
			{
				B.G.Warnings.Add(FString::Printf(TEXT("corridor %s: portal node missing (from=%s to=%s)"), *K.Id, *K.FromCity, *K.ToCity));
				continue;
			}
			struct FCorNode { int32 Index = -1; float S = 0.f; };
			TArray<FCorNode> Chain;
			Chain.Add({ FromNode, 0.f });
			for (const FShanhaiStopDef& St : K.Stops)
			{
				if (St.S < 5.f || St.S > R.Length - 5.f) { continue; }
				const int32 I = B.AddNode(TEXT("poi:") + St.Id, St.Name, R.PointAt(St.S), ShanhaiWorld::CorridorElevation(K, St.S), TEXT("corridor"), Rd.Id, St.S, 5, St.Id);
				Chain.Add({ I, St.S });
			}
			for (const FShanhaiCorridorFeatureDef& F : K.Features)
			{
				if (F.Kind != TEXT("landmark") || F.LandmarkSlug.IsEmpty()) { continue; }
				const int32 I = B.AddNode(TEXT("lm:") + F.LandmarkSlug, F.Name, R.PointAt(F.S0), ShanhaiWorld::CorridorElevation(K, F.S0), (K.ToCity == TEXT("xian") || K.FromCity == TEXT("xian")) ? TEXT("xian") : K.ToCity, Rd.Id, F.S0, 2, FString(), F.LandmarkSlug);
				Chain.Add({ I, F.S0 });
			}
			// xa_linTong is a corridor-hosted POI defined in the Xian recipe (S = corridor-local arc length)
			if (K.Id == TEXT("chongqing_xian"))
			{
				if (const FShanhaiStopDef* Lin = ShanhaiWorld::FindStop(TEXT("xa_linTong")))
				{
					if (Lin->S > 5.f && Lin->S < R.Length - 5.f)
					{
						const int32 I = B.AddNode(TEXT("poi:") + Lin->Id, Lin->Name, R.PointAt(Lin->S), ShanhaiWorld::CorridorElevation(K, Lin->S), TEXT("xian"), Rd.Id, Lin->S, 5, Lin->Id);
						Chain.Add({ I, Lin->S });
					}
				}
			}
			Chain.Add({ ToNode, R.Length });
			Chain.Sort([](const FCorNode& A, const FCorNode& Bm) { return A.S < Bm.S; });
			for (int32 i = 0; i + 1 < Chain.Num(); ++i)
			{
				const FCorNode& A = Chain[i], &Bm = Chain[i + 1];
				if (A.Index == Bm.Index) { continue; }
				const TArray<FVector2D> Pts = SampleCurve(R, A.S, Bm.S, 12.f);
				B.AddTwoWay(A.Index, Bm.Index, Rd.Id, K.Name, Rd.SpeedLimit > 0.f ? Rd.SpeedLimit : 90.f, Pts, false, true,
					ShanhaiWorld::CorridorElevation(K, A.S), ShanhaiWorld::CorridorElevation(K, Bm.S));
			}
		}

		// ---------------- adjacency ----------------
		B.G.Out.SetNum(B.G.Nodes.Num());
		for (int32 e = 0; e < B.G.Edges.Num(); ++e) { B.G.Out[B.G.Edges[e].From].Add(e); }
		B.G.bBuilt = true;
		G = MoveTemp(B.G);
	}

	// Per-city view: nodes of the city (artery + branches + its portal), re-indexed; edges touching those nodes only.
	void BuildCityGraph(const FString& CityId, ShanhaiNav::FGraph& Out, const ShanhaiNav::FGraph& Global)
	{
		Out = ShanhaiNav::FGraph();
		TArray<int32> Map;
		Map.Init(-1, Global.Nodes.Num());
		for (int32 i = 0; i < Global.Nodes.Num(); ++i)
		{
			const ShanhaiNav::FNode& N = Global.Nodes[i];
			const bool bMine = N.CityId == CityId || (N.bCorridor && (N.Id.StartsWith(TEXT("poi:cor_"))) == false && N.Id.StartsWith(TEXT("poi:xa_linTong")) == false && false);
			// a city view includes: its own nodes + its portal node + corridor landmarks? keep it simple: nodes owned by the city
			if (N.CityId == CityId) { Map[i] = Out.Nodes.Add(N); }
		}
		for (int32 e = 0; e < Global.Edges.Num(); ++e)
		{
			const ShanhaiNav::FEdge& E = Global.Edges[e];
			if (E.bCorridor) { continue; }
			const int32 A = Map.IsValidIndex(E.From) ? Map[E.From] : -1;
			const int32 Bm = Map.IsValidIndex(E.To) ? Map[E.To] : -1;
			if (A < 0 || Bm < 0) { continue; }
			ShanhaiNav::FEdge C = E;
			C.From = A; C.To = Bm;
			Out.Edges.Add(MoveTemp(C));
		}
		Out.Out.SetNum(Out.Nodes.Num());
		for (int32 e = 0; e < Out.Edges.Num(); ++e) { Out.Out[Out.Edges[e].From].Add(e); }
		Out.Warnings = Global.Warnings;
		Out.bBuilt = true;
	}

	void EnsureBuilt()
	{
		FNavState& S = State();
		if (S.bBuilt) { return; }
		BuildGlobalGraph(S.Global);
		S.CityGraphs.Reset();
		S.Explored.Init(false, S.Global.Edges.Num());
		S.bBuilt = true;
		UE_LOG(LogTemp, Display, TEXT("[Nav] graph built: nodes=%d edges=%d warnings=%d"), S.Global.Nodes.Num(), S.Global.Edges.Num(), S.Global.Warnings.Num());
	}

	// A* / Dijkstra core. `HeuristicScale` = 0 for Dijkstra.
	ShanhaiNav::FPathResult FindPathInternal(const ShanhaiNav::FGraph& G, int32 FromNode, int32 ToNode, const ShanhaiNav::FPlanOptions& Opt, bool bAStar)
	{
		ShanhaiNav::FPathResult Res;
		if (!G.Nodes.IsValidIndex(FromNode) || !G.Nodes.IsValidIndex(ToNode)) { return Res; }
		const int32 N = G.Nodes.Num();
		float MaxSpeedMs = 1.f;
		for (const ShanhaiNav::FEdge& E : G.Edges) { if (E.bBranch && !Opt.bAllowBranches) { continue; } if (E.bCorridor && !Opt.bAllowCorridors) { continue; } MaxSpeedMs = FMath::Max(MaxSpeedMs, E.SpeedKph / 3.6f); }
		auto EdgeCost = [&Opt](const ShanhaiNav::FEdge& E) { return Opt.WeightTimeSec * E.TimeSec + Opt.WeightDistance * E.Length; };
		const FVector2D GoalPos = G.Nodes[ToNode].Pos;
		auto Heur = [&](int32 Node) -> float
		{
			if (!bAStar) { return 0.f; }
			return FVector2D::Distance(G.Nodes[Node].Pos, GoalPos) * (Opt.WeightDistance + Opt.WeightTimeSec / MaxSpeedMs);
		};
		TArray<float> GScore; GScore.Init(INF, N);
		TArray<int32> PrevNode, PrevEdge; PrevNode.Init(-1, N); PrevEdge.Init(-1, N);
		TArray<bool> Closed; Closed.Init(false, N);
		auto HeapLess = [](const TPair<float, int32>& A, const TPair<float, int32>& Bm) { return A.Key < Bm.Key; };
		TArray<TPair<float, int32>> Heap;
		GScore[FromNode] = 0.f;
		Heap.HeapPush(TPair<float, int32>(Heur(FromNode), FromNode), HeapLess);
		int32 Expanded = 0;
		bool bFound = false;
		while (Heap.Num() > 0)
		{
			TPair<float, int32> Top;
			Heap.HeapPop(Top, HeapLess);
			const int32 U = Top.Value;
			if (Closed[U]) { continue; }
			Closed[U] = true;
			++Expanded;
			if (U == ToNode) { bFound = true; break; }
			if (!G.Out.IsValidIndex(U)) { continue; }
			for (int32 EIdx : G.Out[U])
			{
				const ShanhaiNav::FEdge& E = G.Edges[EIdx];
				if (E.bBranch && !Opt.bAllowBranches) { continue; }
				if (E.bCorridor && !Opt.bAllowCorridors) { continue; }
				const int32 V = E.To;
				if (Closed[V]) { continue; }
				const float NG = GScore[U] + EdgeCost(E);
				if (NG < GScore[V] - 1e-4f)
				{
					GScore[V] = NG;
					PrevNode[V] = U; PrevEdge[V] = EIdx;
					Heap.HeapPush(TPair<float, int32>(NG + Heur(V), V), HeapLess);
				}
			}
		}
		Res.Expanded = Expanded;
		if (!bFound) { return Res; }
		TArray<int32> RevNodes, RevEdges;
		int32 Cur = ToNode;
		while (Cur != -1)
		{
			RevNodes.Add(Cur);
			if (PrevEdge[Cur] >= 0) { RevEdges.Add(PrevEdge[Cur]); }
			if (Cur == FromNode) { break; }
			Cur = PrevNode[Cur];
		}
		Algo::Reverse(RevNodes);
		Algo::Reverse(RevEdges);
		Res.Nodes = MoveTemp(RevNodes);
		Res.Edges = MoveTemp(RevEdges);
		Res.bValid = true;
		Res.Weight = GScore[ToNode];
		for (int32 EIdx : Res.Edges) { Res.DistanceM += G.Edges[EIdx].Length; Res.TimeSec += G.Edges[EIdx].TimeSec; }
		return Res;
	}

	// ---------------------------------------------------------------------------------------------------- route assembly
	FVector2D DirOf(const TArray<FVector2D>& Pts, bool bHead)
	{
		if (Pts.Num() < 2) { return FVector2D(0.f, 1.f); }
		if (bHead)
		{
			for (int32 i = 1; i < Pts.Num(); ++i)
			{
				const FVector2D D = Pts[i] - Pts[i - 1];
				if (D.SizeSquared() > 1e-6f) { return D.GetSafeNormal(); }
			}
		}
		else
		{
			for (int32 i = Pts.Num() - 2; i >= 0; --i)
			{
				const FVector2D D = Pts[i + 1] - Pts[i];
				if (D.SizeSquared() > 1e-6f) { return D.GetSafeNormal(); }
			}
		}
		return FVector2D(0.f, 1.f);
	}

	struct FEdgeLeg
	{
		ShanhaiNav::FEdge Edge;
		int32 LegIndex = 0;
	};

	ShanhaiNav::FRoute BuildRouteInternal(const FString& StartNodeId, const FString& StartName, const TArray<FString>& TargetIds, const TArray<FString>& TargetNames,
		const TArray<ShanhaiNav::FPathResult>& Paths, const TArray<ShanhaiNav::FEdge>& PrefixEdges, int32 PrefixFromNode, ShanhaiNav::EAlgo Algo, const ShanhaiNav::FPlanOptions& Opt, int32 Expanded)
	{
		ShanhaiNav::FRoute R;
		R.AlgoUsed = Algo; R.Opt = Opt; R.Expanded = Expanded;
		R.StartNodeId = StartNodeId; R.Targets = TargetIds; R.TargetNames = TargetNames;
		if (TargetIds.Num() == 0) { return R; }
		R.DestNodeId = TargetIds.Last(); R.DestName = TargetNames.Last();

		TArray<FEdgeLeg> All;
		TArray<int32> LegArriveEdgeIdx;
		for (int32 li = 0; li < TargetIds.Num(); ++li)
		{
			ShanhaiNav::FLegInfo Info;
			Info.FromName = (li == 0) ? StartName : TargetNames[li - 1];
			Info.ToName = TargetNames[li];
			if (li == 0)
			{
				for (const ShanhaiNav::FEdge& PE : PrefixEdges) { All.Add({ PE, 0 }); Info.DistanceM += PE.Length; Info.TimeSec += PE.TimeSec; }
			}
			if (!Paths.IsValidIndex(li) || !Paths[li].bValid) { R.bValid = false; return R; }
			for (int32 EIdx : Paths[li].Edges)
			{
				const ShanhaiNav::FEdge& E = State().Global.Edges[EIdx];
				All.Add({ E, li });
				Info.DistanceM += E.Length; Info.TimeSec += E.TimeSec;
			}
			Info.Weight = Opt.WeightTimeSec * Info.TimeSec + Opt.WeightDistance * Info.DistanceM;
			R.Legs.Add(Info);
			LegArriveEdgeIdx.Add(All.Num() - 1);
		}

		// walk the flat edge list: geometry, cumulative distance, turn / road-change instructions
		float Cum = 0.f;
		const ShanhaiNav::FEdge* Prev = nullptr;
		float LegacyCumAtNode = 0.f;
		for (int32 ai = 0; ai < All.Num(); ++ai)
		{
			const ShanhaiNav::FEdge& E = All[ai].Edge;
			const int32 Leg = All[ai].LegIndex;
			if (E.Pts.Num() < 2) { continue; }
			// maneuver at the boundary between the previous edge and this one
			if (Prev)
			{
				const FVector2D InDir = DirOf(Prev->Pts, false);
				const FVector2D OutDir = DirOf(E.Pts, true);
				const float Ang = ShanhaiNav::TurnAngleDeg(InDir, OutDir);
				const bool bRoadChange = Prev->RoadId != E.RoadId;
				if (bRoadChange || FMath::Abs(Ang) >= 28.f)
				{
					ShanhaiNav::FInstruction I;
					I.Turn = ShanhaiNav::TurnFromAngle(Ang);
					I.AtM = LegacyCumAtNode;
					I.LegIndex = Leg;
					I.RoadName = E.RoadName;
					FString DirText;
					switch (I.Turn)
					{
					case ShanhaiNav::ETurn::Left: case ShanhaiNav::ETurn::SharpLeft: DirText = TEXT("左转"); break;
					case ShanhaiNav::ETurn::Right: case ShanhaiNav::ETurn::SharpRight: DirText = TEXT("右转"); break;
					case ShanhaiNav::ETurn::UTurn: DirText = TEXT("掉头"); break;
					case ShanhaiNav::ETurn::SlightLeft: DirText = TEXT("稍向左"); break;
					case ShanhaiNav::ETurn::SlightRight: DirText = TEXT("稍向右"); break;
					default: DirText = TEXT("直行"); break;
					}
					I.Text = FString::Printf(TEXT("%s进入 %s"), *DirText, *E.RoadName);
					R.Insts.Add(I);
				}
			}
			// geometry
			int32 StartI = 1; // subsequent edges share their first point with the previous edge's last point
			if (R.Pts.Num() == 0)
			{
				R.Pts.Add(E.Pts[0]); R.Cum.Add(0.f); R.EdgeOf.Add(-1);
				StartI = 1;
			}
			for (int32 k = StartI; k < E.Pts.Num(); ++k)
			{
				const FVector2D PrevP = R.Pts.Last();
				Cum += FVector2D::Distance(PrevP, E.Pts[k]);
				R.Pts.Add(E.Pts[k]); R.Cum.Add(Cum); R.EdgeOf.Add(-1);
			}
			LegacyCumAtNode = Cum;
			Prev = &E;
			// arrive instruction when this edge ends a leg
			if (LegArriveEdgeIdx.IsValidIndex(Leg) && LegArriveEdgeIdx[Leg] == ai)
			{
				ShanhaiNav::FInstruction I;
				I.Turn = ShanhaiNav::ETurn::Arrive;
				I.AtM = Cum;
				I.LegIndex = Leg;
				I.bArrive = true;
				I.NodeId = TargetIds[Leg];
				I.Text = FString::Printf(TEXT("到达 %s"), *TargetNames[Leg]);
				R.Insts.Add(I);
			}
		}
		R.TotalM = Cum;
		for (const ShanhaiNav::FLegInfo& L : R.Legs) { R.TotalTimeSec += L.TimeSec; R.TotalWeight += L.Weight; }
		for (int32 e = 0; e < R.EdgeOf.Num(); ++e) { R.EdgeOf[e] = -1; }
		R.TravelledM = 0.f;
		R.bValid = R.TotalM > 0.5f && R.Insts.Num() > 0;
		ShanhaiNav::RefreshGuidance(R);
		return R;
	}

	// Reconstruct edge ids along a node/edge path result list for the global graph.
	ShanhaiNav::FRoute BuildPlannedRoute(const FString& StartNodeId, const TArray<FString>& TargetIds, const TArray<ShanhaiNav::FPathResult>& Paths, ShanhaiNav::EAlgo Algo, const ShanhaiNav::FPlanOptions& Opt, int32 Expanded)
	{
		const ShanhaiNav::FGraph& G = State().Global;
		TArray<FString> Names;
		for (const FString& T : TargetIds) { const int32 I = G.FindNode(T); Names.Add(I >= 0 ? G.Nodes[I].Name : T); }
		const int32 SI = G.FindNode(StartNodeId);
		const FString StartName = SI >= 0 ? G.Nodes[SI].Name : FString(TEXT("当前位置"));
		TArray<ShanhaiNav::FEdge> NoPrefix;
		return BuildRouteInternal(StartNodeId, StartName, TargetIds, Names, Paths, NoPrefix, SI, Algo, Opt, Expanded);
	}

	// Exact order optimisation (Held-Karp) for <= 9 targets; nearest neighbour + 2-opt above.
	TArray<int32> OptimizeOrder(int32 StartNode, const TArray<int32>& Targets, const TArray<ShanhaiNav::FPathResult>& StartPaths, const TArray<ShanhaiNav::FPathResult>& PairPaths, const TArray<int32>& PairIdx, int32 NT, const ShanhaiNav::FPlanOptions& Opt)
	{
		auto Cost = [&](int32 FromSlot, int32 ToSlot) -> float
		{
			// slot 0 = start, slots 1..NT = targets
			if (FromSlot == 0) { const ShanhaiNav::FPathResult& P = StartPaths[ToSlot - 1]; return P.bValid ? P.Weight : INF; }
			const ShanhaiNav::FPathResult& P = PairPaths[PairIdx[(FromSlot - 1) * NT + (ToSlot - 1)]];
			return P.bValid ? P.Weight : INF;
		};
		TArray<int32> Best;
		if (NT <= 9)
		{
			const int32 Full = 1 << NT;
			TArray<float> DP; DP.Init(INF, Full * NT);
			TArray<int32> Par; Par.Init(-1, Full * NT);
			for (int32 j = 0; j < NT; ++j) { DP[(1 << j) * NT + j] = Cost(0, j + 1); }
			for (int32 Mask = 1; Mask < Full; ++Mask)
			{
				for (int32 J = 0; J < NT; ++J)
				{
					if (!(Mask & (1 << J))) { continue; }
					const float Cur = DP[Mask * NT + J];
					if (Cur >= INF * 0.5f) { continue; }
					for (int32 K = 0; K < NT; ++K)
					{
						if (Mask & (1 << K)) { continue; }
						const float C = Cost(J + 1, K + 1);
						const int32 NM = Mask | (1 << K);
						if (Cur + C < DP[NM * NT + K] - 1e-4f) { DP[NM * NT + K] = Cur + C; Par[NM * NT + K] = J; }
					}
				}
			}
			float BestCost = INF; int32 Last = -1;
			for (int32 J = 0; J < NT; ++J) { if (DP[(Full - 1) * NT + J] < BestCost) { BestCost = DP[(Full - 1) * NT + J]; Last = J; } }
			if (Last >= 0)
			{
				TArray<int32> Rev;
				int32 Mask = Full - 1;
				while (Last >= 0) { Rev.Add(Last); const int32 P = Par[Mask * NT + Last]; Mask &= ~(1 << Last); Last = P; }
				Algo::Reverse(Rev);
				Best = Rev;
			}
		}
		if (Best.Num() != NT)
		{
			// nearest neighbour from the start, then 2-opt
			TArray<int32> Left; for (int32 i = 0; i < NT; ++i) { Left.Add(i); }
			int32 CurSlot = 0;
			while (Left.Num() > 0)
			{
				float BestC = INF; int32 BestI = -1;
				for (int32 K = 0; K < Left.Num(); ++K)
				{
					const float C = Cost(CurSlot, Left[K] + 1);
					if (C < BestC) { BestC = C; BestI = K; }
				}
				const int32 Pick = Left[BestI];
				Best.Add(Pick); Left.RemoveAt(BestI); CurSlot = Pick + 1;
			}
			bool bImproved = true; int32 Guard = 0;
			while (bImproved && Guard++ < 60)
			{
				bImproved = false;
				for (int32 i = 0; i < NT - 1; ++i)
				{
					for (int32 k = i + 1; k < NT; ++k)
					{
						const int32 A0 = (i == 0) ? 0 : Best[i - 1] + 1;
						const int32 A1 = Best[i] + 1, A2 = Best[k] + 1;
						const int32 A3 = (k + 1 < NT) ? Best[k + 1] + 1 : -1;
						const float OldC = Cost(A0, A1) + (A3 >= 0 ? Cost(A2, A3) : 0.f);
						const float NewC = Cost(A0, A2) + (A3 >= 0 ? Cost(A1, A3) : 0.f);
						if (NewC + 1e-3f < OldC)
						{
							for (int32 a = i, b = k; a < b; ++a, --b) { Swap(Best[a], Best[b]); }
							bImproved = true;
						}
					}
				}
			}
		}
		return Best;
	}

	bool RouteForOrder(int32 StartNode, const TArray<int32>& TargetNodes, const TArray<int32>& Order, const TArray<ShanhaiNav::FPathResult>& StartPaths, const TArray<ShanhaiNav::FPathResult>& PairPaths, const TArray<int32>& PairIdx, int32 NT, TArray<ShanhaiNav::FPathResult>& OutPaths)
	{
		OutPaths.Reset();
		int32 CurSlot = 0;
		for (int32 oi = 0; oi < Order.Num(); ++oi)
		{
			const int32 T = Order[oi];
			if (CurSlot == 0) { OutPaths.Add(StartPaths[T]); }
			else { OutPaths.Add(PairPaths[PairIdx[(CurSlot - 1) * NT + T]]); }
			if (!OutPaths.Last().bValid) { return false; }
			CurSlot = T + 1;
		}
		return OutPaths.Num() == Order.Num();
	}

	// ---------------------------------------------------------------------------------------------------- projection helpers
	struct FDriveProjInternal
	{
		ShanhaiNav::FDriveProj Out;
		float BranchDist = INF;
		float BranchYaw = 0.f;
		float BranchLen = 0.f;
		float BranchLimit = 6.f;
	};

	void ProjectBranch(const FShanhaiBranchRoad& B, const FVector2D& P, float& OutS, float& OutLat, float& OutDist, float& OutYaw, float& OutLen)
	{
		// cached branch route (ShanhaiWorld route cache — no per-frame spline rebuild)
		OutLen = ShanhaiWorld::BranchLength(B);
		if (!ShanhaiWorld::NearestBranchPoint(B, P.X, P.Y, OutS, OutDist, OutLat)) { OutDist = INF; OutYaw = 0.f; OutLen = 1.f; return; }
		const FShanhaiRouteFrame F = ShanhaiWorld::BranchFrameAt(B, OutS);
		OutYaw = F.Yaw;
		OutDist = FVector2D::Distance(P, F.Pos); // true centreline distance (must NOT reconstruct P with OutLat: that gave ~0 for any point)
	}
}

// =====================================================================================================================
//  Public API
// =====================================================================================================================
namespace ShanhaiNav
{
	int32 FGraph::FindNode(const FString& Id) const
	{
		for (int32 i = 0; i < Nodes.Num(); ++i) { if (Nodes[i].Id == Id) { return i; } }
		return -1;
	}

	const TCHAR* TurnName(ETurn T)
	{
		switch (T)
		{
		case ETurn::Left: return TEXT("左转");
		case ETurn::SharpLeft: return TEXT("急左转");
		case ETurn::SlightLeft: return TEXT("稍向左");
		case ETurn::Right: return TEXT("右转");
		case ETurn::SharpRight: return TEXT("急右转");
		case ETurn::SlightRight: return TEXT("稍向右");
		case ETurn::UTurn: return TEXT("掉头");
		case ETurn::Arrive: return TEXT("到达");
		default: return TEXT("直行");
		}
	}

	float TurnAngleDeg(const FVector2D& From, const FVector2D& To)
	{
		const FVector2D A = From.GetSafeNormal(), B = To.GetSafeNormal();
		const float Dot = FMath::Clamp(FVector2D::DotProduct(A, B), -1.f, 1.f);
		const float Cross = A.X * B.Y - A.Y * B.X; // >0 = clockwise in world XY = right turn for our vehicle convention
		return FMath::RadiansToDegrees(FMath::Atan2(Cross, Dot));
	}

	ETurn TurnFromAngle(float AngleDeg)
	{
		const float A = AngleDeg;
		if (FMath::Abs(A) >= 150.f) { return ETurn::UTurn; }
		if (A >= 58.f) { return ETurn::Right; }
		if (A >= 26.f) { return ETurn::SlightRight; }
		if (A <= -58.f) { return ETurn::Left; }
		if (A <= -26.f) { return ETurn::SlightLeft; }
		return ETurn::Straight;
	}

	const FGraph& GlobalGraph()
	{
		EnsureBuilt();
		return State().Global;
	}

	const FGraph& CityGraph(const FString& CityId)
	{
		EnsureBuilt();
		FNavState& S = State();
		if (FGraph* Found = S.CityGraphs.Find(CityId)) { return *Found; }
		FGraph G;
		BuildCityGraph(CityId, G, S.Global);
		return S.CityGraphs.Add(CityId, MoveTemp(G));
	}

	void ReleaseGraph()
	{
		FNavState& S = State();
		S.Global = FGraph();
		S.CityGraphs.Reset();
		S.Explored.Reset();
		S.bBuilt = false;
	}

	int32 FindNodeIndex(const FString& NodeId)
	{
		return GlobalGraph().FindNode(NodeId);
	}

	bool ProjectDrive(const FShanhaiCityRecipe* City, const FShanhaiRoute& Artery, const FString& CurRoadId, const FVector2D& Pos, float Yaw, FDriveProj& Out)
	{
		static bool bWorldDriveDebug = false;
		Out = FDriveProj();
		float SMain = 0.f, LatMain = 0.f;
		Artery.Nearest(Pos, SMain, LatMain);
		Out.ArteryS = SMain; Out.ArteryLat = LatMain;
		if (!City || City->Branches.Num() == 0)
		{
			Out.RoadId.Reset();
			return true;
		}
		// nearest branch candidate
		const FShanhaiBranchRoad* BestB = nullptr;
		FDriveProjInternal Best;
		for (const FShanhaiBranchRoad& B : City->Branches)
		{
			FDriveProjInternal C;
			float BS = 0.f, BL = 0.f, BD = 0.f, BYaw = 0.f, BLen = 0.f;
			ProjectBranch(B, Pos, BS, BL, BD, BYaw, BLen);
			C.Out.S = BS; C.Out.Lat = BL; C.BranchDist = BD; C.BranchYaw = BYaw; C.BranchLen = BLen; C.BranchLimit = B.HalfWidth - 0.5f;
			if (BD < Best.BranchDist) { Best = C; BestB = &B; }
		}
		const float MainLimit = 8.15f;
		if (!BestB) { Out.RoadId.Reset(); return true; }
		if (bWorldDriveDebug)
		{
			static double NextDriveDbg = 0.0;
			const double NowS = FPlatformTime::Seconds();
			if (NowS >= NextDriveDbg)
			{
				NextDriveDbg = NowS + 1.5;
				UE_LOG(LogTemp, Display, TEXT("[DriveDbg] cur='%s' best='%s' BS=%.1f BL=%.2f BD=%.2f bestLen=%.0f bestYaw=%.0f truckYaw=%.0f pos=(%.0f,%.0f) arteryS=%.1f arteryLat=%.1f"),
					*CurRoadId, *BestB->Id, Best.Out.S, Best.Out.Lat, Best.BranchDist, Best.BranchLen, FMath::RadiansToDegrees(Best.BranchYaw), FMath::RadiansToDegrees(Yaw), Pos.X, Pos.Y, SMain, LatMain);
			}
		}
		if (CurRoadId.IsEmpty())
		{
			// on the artery: enter the branch only when the truck is inside the branch carriageway, past the fork throat,
			// and its heading is already turning onto the loop (a truck driving straight through the junction keeps YawErr
			// ~= the branch/artery angle and is not captured).
			const float YawErr = FMath::Abs(FMath::UnwindRadians(Yaw - Best.BranchYaw));
			if (Best.Out.S > 11.f && Best.Out.S < Best.BranchLen - 11.f && FMath::Abs(Best.Out.Lat) <= Best.BranchLimit && YawErr < 0.72f)
			{
				Out.RoadId = BestB->Id; Out.bOnBranch = true;
				Out.Frame = ShanhaiWorld::BranchFrameAt(*BestB, Best.Out.S);
				Out.S = Best.Out.S; Out.Lat = Best.Out.Lat; Out.Limit = Best.BranchLimit;
				return true;
			}
			Out.RoadId.Reset();
			return true;
		}
		// currently on a branch
		if (BestB->Id == CurRoadId)
		{
			// back at one of the two mouths and inside the artery carriageway -> hand control back to the artery
			const FShanhaiRouteFrame MF = Artery.FrameAt(FMath::Clamp(SMain, 0.f, Artery.Length));
			const float MainYawErr = FMath::Abs(FMath::UnwindRadians(Yaw - MF.Yaw));
			const bool bAtMouth = (Best.Out.S < 16.f || Best.Out.S > Best.BranchLen - 16.f);
			if (bAtMouth && (FMath::Abs(LatMain) <= 8.4f || (FMath::Abs(LatMain) <= 8.0f && MainYawErr < 0.6f)))
			{
				Out.RoadId.Reset();
				return true;
			}
			Out.RoadId = BestB->Id; Out.bOnBranch = true;
			Out.Frame = ShanhaiWorld::BranchFrameAt(*BestB, Best.Out.S);
			Out.S = Best.Out.S; Out.Lat = Best.Out.Lat; Out.Limit = Best.BranchLimit;
			return true;
		}
		// stale id (teleport / different branch): drop back to the artery; the next frame re-detects if on a branch
		Out.RoadId.Reset();
		return true;
	}

	bool NearestRoad(const FVector2D& Pos, FString* OutRoadId, float* OutS, float* OutLat, float* OutDist)
	{
		const FGraph& G = GlobalGraph();
		float BestD = INF;
		int32 BestEdge = -1;
		float BestAlong = 0.f;
		for (int32 e = 0; e < G.Edges.Num(); ++e)
		{
			float Along = 0.f;
			const float D = PolylineDist(Pos, G.Edges[e].Pts, nullptr, &Along);
			if (D < BestD) { BestD = D; BestEdge = e; BestAlong = Along; }
		}
		if (BestEdge < 0) { return false; }
		if (OutDist) { *OutDist = BestD; }
		if (OutRoadId) { *OutRoadId = G.Edges[BestEdge].RoadId; }
		if (OutS) { *OutS = BestAlong; }
		if (OutLat) { *OutLat = 0.f; }
		return true;
	}

	FPathResult FindPath(int32 FromNode, int32 ToNode, const FPlanOptions& Opt, EAlgo Algo)
	{
		const FGraph& G = GlobalGraph();
		return FindPathInternal(G, FromNode, ToNode, Opt, Algo == EAlgo::AStar);
	}

	FPathResult FindPathByIds(const FString& FromId, const FString& ToId, const FPlanOptions& Opt, EAlgo Algo)
	{
		const FGraph& G = GlobalGraph();
		return FindPathInternal(G, G.FindNode(FromId), G.FindNode(ToId), Opt, Algo == EAlgo::AStar);
	}

	bool ResolveDestination(const FString& Query, FString& OutNodeId, FString& OutName)
	{
		const FGraph& G = GlobalGraph();
		FString Q = Query.TrimStartAndEnd();
		if (Q.IsEmpty()) { return false; }
		// exact node id
		if (const int32 I = G.FindNode(Q); I >= 0) { OutNodeId = G.Nodes[I].Id; OutName = G.Nodes[I].Name; return true; }
		// city ids / names
		FString Low = Q; Low.ToLowerInline();
		for (const FShanhaiCityRecipe& C : ShanhaiWorld::Cities())
		{
			FString Cid = C.Id; Cid.ToLowerInline();
			FString Cn = C.Name; Cn.ToLowerInline();
			if (Low == Cid || Low == Cn) { const int32 I = G.FindNode(TEXT("city:") + C.Id); if (I >= 0) { OutNodeId = G.Nodes[I].Id; OutName = G.Nodes[I].Name; return true; } }
		}
		// poi ids (artery, branch, corridor)
		for (const FShanhaiCityRecipe& C : ShanhaiWorld::Cities())
		{
			for (const FShanhaiStopDef& St : C.Stops)
			{
				FString Sd = St.Id; Sd.ToLowerInline();
				if (Low == Sd) { const int32 I = G.FindNode(TEXT("poi:") + St.Id); if (I >= 0) { OutNodeId = G.Nodes[I].Id; OutName = G.Nodes[I].Name; return true; } }
			}
			for (const FShanhaiBranchRoad& B : C.Branches)
			{
				for (const FShanhaiStopDef& St : B.Stops)
				{
					FString Sd = St.Id; Sd.ToLowerInline();
					if (Low == Sd) { const int32 I = G.FindNode(TEXT("poi:") + St.Id); if (I >= 0) { OutNodeId = G.Nodes[I].Id; OutName = G.Nodes[I].Name; return true; } }
				}
				FString Bid = B.Id; Bid.ToLowerInline();
				if (Low == Bid) { const int32 I = G.FindNode(FString::Printf(TEXT("junc:%s:a"), *B.Id)); if (I >= 0) { OutNodeId = G.Nodes[I].Id; OutName = B.Name; return true; } }
			}
		}
		for (const FShanhaiCorridorRecipe& K : ShanhaiWorld::Corridors())
		{
			for (const FShanhaiStopDef& St : K.Stops)
			{
				FString Sd = St.Id; Sd.ToLowerInline();
				if (Low == Sd) { const int32 I = G.FindNode(TEXT("poi:") + St.Id); if (I >= 0) { OutNodeId = G.Nodes[I].Id; OutName = G.Nodes[I].Name; return true; } }
			}
		}
		// landmark slugs
		if (const FShanhaiLandmarkDef* L = ShanhaiWorld::FindLandmark(Q))
		{
			const int32 I = G.FindNode(TEXT("lm:") + L->Slug);
			if (I >= 0) { OutNodeId = G.Nodes[I].Id; OutName = G.Nodes[I].Name; return true; }
		}
		if (Low == TEXT("xa_bingmayong"))
		{
			const int32 I = G.FindNode(TEXT("lm:xa_bingmayong"));
			if (I >= 0) { OutNodeId = G.Nodes[I].Id; OutName = G.Nodes[I].Name; return true; }
		}
		// display-name match (exact first, then substring): POIs > landmarks > branch > city
		auto TryName = [&](bool bExact) -> bool
		{
			for (int32 Pass = 0; Pass < 4; ++Pass)
			{
				for (int32 i = 0; i < G.Nodes.Num(); ++i)
				{
					const FNode& N = G.Nodes[i];
					if (N.bPortal || N.Kind == 4) { continue; }
					const int32 Cat = N.bPoi ? 0 : (N.bLandmark ? 1 : (N.bCity ? 3 : 2));
					if (Cat != Pass) { continue; }
					FString Nm = N.Name; Nm.ToLowerInline();
					const bool bHit = bExact ? (Nm == Low) : Nm.Contains(Low);
					if (bHit) { OutNodeId = N.Id; OutName = N.Name; return true; }
				}
			}
			return false;
		};
		if (TryName(true)) { return true; }
		if (TryName(false)) { return true; }
		return false;
	}

	TArray<FDestination> ListDestinations(const FString& CityIdFilter)
	{
		const FGraph& G = GlobalGraph();
		TArray<FDestination> Out;
		for (const FNode& N : G.Nodes)
		{
			if (!(N.bPoi || N.bLandmark || N.bCity)) { continue; }
			if (!CityIdFilter.IsEmpty() && N.CityId != CityIdFilter) { continue; }
			FDestination D;
			D.NodeId = N.Id; D.Name = N.Name; D.CityId = N.CityId; D.Pos = N.Pos; D.Z = N.Z;
			D.Kind = N.bCity ? TEXT("city") : (N.bLandmark ? TEXT("landmark") : TEXT("poi"));
			Out.Add(D);
		}
		return Out;
	}

	TArray<FString> ListDestinationQueries(const FString& CityIdFilter)
	{
		TArray<FString> Out;
		const TArray<FDestination> List = ListDestinations(CityIdFilter);
		for (const FDestination& D : List)
		{
			const FString Id = D.NodeId;
			if (Id.StartsWith(TEXT("poi:"))) { Out.Add(Id.RightChop(4)); }
			else if (Id.StartsWith(TEXT("lm:"))) { Out.Add(Id.RightChop(3)); }
			else if (Id.StartsWith(TEXT("city:"))) { Out.Add(Id.RightChop(5)); }
		}
		return Out;
	}

	TArray<FDestination> FilteredDestinations(const TArray<FDestination>& Dests, int32 CityFilter)
	{
		if (CityFilter < 0 || CityFilter > 3) { return Dests; }
		static const TCHAR* Ids[4] = { TEXT("chongqing"), TEXT("xian"), TEXT("chengdu"), TEXT("corridor") };
		TArray<FDestination> Out;
		for (const FDestination& D : Dests) { if (D.CityId == Ids[CityFilter]) { Out.Add(D); } }
		return Out;
	}

	FRoute PlanRoute(const FString& FromNodeId, const TArray<FString>& TargetQueries, const FPlanOptions& Opt, EAlgo Algo)
	{
		const FGraph& G = GlobalGraph();
		FRoute Bad;
		FString FromId = FromNodeId, FromName;
		if (!ResolveDestination(FromNodeId, FromId, FromName)) { return Bad; }
		const int32 StartNode = G.FindNode(FromId);
		if (StartNode < 0) { return Bad; }
		TArray<int32> Targets;
		for (const FString& Q : TargetQueries)
		{
			FString Id, Name;
			if (!ResolveDestination(Q, Id, Name)) { UE_LOG(LogTemp, Warning, TEXT("[Nav] destination not resolved: %s"), *Q); return Bad; }
			const int32 T = G.FindNode(Id);
			if (T < 0 || T == StartNode) { continue; }
			if (!Targets.Contains(T)) { Targets.Add(T); }
		}
		if (Targets.Num() == 0) { return Bad; }
		const int32 NT = Targets.Num();
		TArray<FPathResult> StartPaths; StartPaths.SetNum(NT);
		TArray<FPathResult> PairPaths;
		TArray<int32> PairIdx; PairIdx.Init(-1, NT * NT);
		TArray<FString> TargetIds, TargetNames;
		for (int32 T : Targets) { TargetIds.Add(G.Nodes[T].Id); TargetNames.Add(G.Nodes[T].Name); }

		TArray<int32> Order;
		TArray<FPathResult> Paths;
		if (!Opt.bOptimizeOrder || NT == 1)
		{
			for (int32 i = 0; i < NT; ++i) { Order.Add(i); }
			// fixed order: chain the legs sequentially from the hub (A* / Dijkstra as requested)
			int32 Cur = StartNode;
			for (int32 i = 0; i < NT; ++i)
			{
				FPathResult P = FindPathInternal(G, Cur, Targets[i], Opt, Algo == EAlgo::AStar);
				if (!P.bValid) { return Bad; }
				Paths.Add(P); Cur = Targets[i];
			}
		}
		else
		{
			for (int32 i = 0; i < NT; ++i) { StartPaths[i] = FindPathInternal(G, StartNode, Targets[i], Opt, false); }
			// only compute the pair costs the optimiser will inspect (dense for exact DP, on demand otherwise)
			for (int32 i = 0; i < NT; ++i)
			{
				for (int32 j = 0; j < NT; ++j)
				{
					if (i == j) { continue; }
					PairIdx[i * NT + j] = PairPaths.Num();
					PairPaths.Add(FindPathInternal(G, Targets[i], Targets[j], Opt, false));
				}
			}
			Order = OptimizeOrder(StartNode, Targets, StartPaths, PairPaths, PairIdx, NT, Opt);
			bool bOrderOk = Order.Num() == NT;
			if (bOrderOk)
			{
				TArray<bool> Seen; Seen.Init(false, NT);
				for (int32 o : Order) { if (o < 0 || o >= NT || Seen[o]) { bOrderOk = false; break; } Seen[o] = true; }
			}
			if (!bOrderOk) { Order.Reset(); for (int32 i = 0; i < NT; ++i) { Order.Add(i); } }
			if (!bOrderOk || !RouteForOrder(StartNode, Targets, Order, StartPaths, PairPaths, PairIdx, NT, Paths))
			{
				// ordered plan failed (unreachable pair): fall back to the user's order with fresh sequential searches
				Paths.Reset(); Order.Reset();
				int32 Cur = StartNode;
				for (int32 i = 0; i < NT; ++i)
				{
					Order.Add(i);
					FPathResult P = FindPathInternal(G, Cur, Targets[i], Opt, Algo == EAlgo::AStar);
					if (!P.bValid) { return Bad; }
					Paths.Add(P); Cur = Targets[i];
				}
			}
		}
		TArray<FString> OrderedIds, OrderedNames;
		for (int32 o : Order) { OrderedIds.Add(TargetIds[o]); OrderedNames.Add(TargetNames[o]); }
		// StartPaths were computed with A* only for NT==1; make sure the chosen paths used the requested algorithm for the
		// first leg (recompute that leg with Algo when it matters for the Expanded stats).
		int32 Expanded = 0;
		for (const FPathResult& P : Paths) { Expanded += P.Expanded; }
		return BuildPlannedRoute(FromId, OrderedIds, Paths, Algo, Opt, Expanded);
	}

	// core of PlanRouteFromPos / Reroute: starts at a world position projected onto the nearest directed edge.
	FRoute PlanFromPosInternal(const FVector2D& Pos, const FVector2D& Heading, const TArray<FString>& TargetQueries, const FPlanOptions& Opt, EAlgo Algo)
	{
		const FGraph& G = GlobalGraph();
		FRoute Bad;
		TArray<int32> Targets;
		TArray<FString> TargetIds, TargetNames;
		for (const FString& Q : TargetQueries)
		{
			FString Id, Name;
			if (!ResolveDestination(Q, Id, Name)) { continue; }
			const int32 T = G.FindNode(Id);
			if (T >= 0 && !Targets.Contains(T)) { Targets.Add(T); TargetIds.Add(G.Nodes[T].Id); TargetNames.Add(G.Nodes[T].Name); }
		}
		if (Targets.Num() == 0) { return Bad; }
		// nearest directed edge, biased toward the heading direction
		float BestScore = INF; int32 BestEdge = -1; float BestAlong = 0.f;
		for (int32 e = 0; e < G.Edges.Num(); ++e)
		{
			const FEdge& E = G.Edges[e];
			if (E.bBranch && !Opt.bAllowBranches) { continue; }
			if (E.bCorridor && !Opt.bAllowCorridors) { continue; }
			float Along = 0.f;
			const float D = PolylineDist(Pos, E.Pts, nullptr, &Along);
			const FVector2D Dir = DirOf(E.Pts, true);
			const float Dot = FVector2D::DotProduct(Dir, Heading.GetSafeNormal());
			const float Penalty = Dot > 0.35f ? 0.f : (Dot > -0.2f ? 18.f : 70.f);
			if (D + Penalty < BestScore) { BestScore = D + Penalty; BestEdge = e; BestAlong = Along; }
		}
		// fallback: nearest node (e.g. position far away from any road)
		if (BestEdge < 0 || BestScore > 260.f)
		{
			int32 Nearest = -1; float ND = INF;
			for (int32 i = 0; i < G.Nodes.Num(); ++i)
			{
				const float D = FVector2D::Distance(Pos, G.Nodes[i].Pos);
				if (D < ND) { ND = D; Nearest = i; }
			}
			if (Nearest < 0) { return Bad; }
			TArray<FPathResult> Paths;
			int32 Cur = Nearest;
			for (int32 T : Targets)
			{
				FPathResult P = FindPathInternal(G, Cur, T, Opt, Algo == EAlgo::AStar);
				if (!P.bValid) { return Bad; }
				Paths.Add(P); Cur = T;
			}
			return BuildPlannedRoute(G.Nodes[Nearest].Id, TargetIds, Paths, Algo, Opt, 0);
		}

		const FEdge& E0 = G.Edges[BestEdge];
		// projection point on E0 (Along is the distance from E0.Pts[0] along the polyline)
		const int32 N = E0.Pts.Num();
		float Acc = 0.f; int32 Seg = 0; float SegT = 0.f;
		for (int32 i = 0; i + 1 < N; ++i)
		{
			const float L = FVector2D::Distance(E0.Pts[i], E0.Pts[i + 1]);
			if (Acc + L >= BestAlong || i + 2 >= N) { Seg = i; SegT = L > 1e-4f ? FMath::Clamp((BestAlong - Acc) / L, 0.f, 1.f) : 0.f; break; }
			Acc += L;
		}
		const FVector2D Proj = E0.Pts[Seg] + (E0.Pts[Seg + 1] - E0.Pts[Seg]) * SegT;
		auto MakePrefix = [&](bool bForward) -> FEdge
		{
			FEdge P = E0;
			TArray<FVector2D> Geo;
			Geo.Add(Proj);
			if (bForward)
			{
				for (int32 i = Seg + 1; i < N; ++i) { Geo.Add(E0.Pts[i]); }
				P.To = E0.To;
			}
			else
			{
				for (int32 i = Seg; i >= 0; --i) { Geo.Add(E0.Pts[i]); }
				P.To = E0.From;
			}
			if (Geo.Num() < 2) { Geo.Add(Proj + FVector2D(0.01f, 0.f)); }
			P.Pts = Geo;
			P.Length = PolylineLength(Geo);
			P.TimeSec = P.Length / (E0.SpeedKph / 3.6f);
			return P;
		};
		FEdge PrefixFwd = MakePrefix(true);   // finish E0 forward -> E0.To
		FEdge PrefixBwd = MakePrefix(false);  // go back along E0 -> E0.From
		// Option A: finish E0 forward to E0.To. Option B: go back along E0 to E0.From.
		auto Evaluate = [&](int32 StartAt, TArray<FPathResult>& PathsOut, int32& ExpandedOut) -> bool
		{
			PathsOut.Reset(); ExpandedOut = 0;
			int32 Cur = StartAt;
			for (int32 T : Targets)
			{
				FPathResult P = FindPathInternal(G, Cur, T, Opt, Algo == EAlgo::AStar);
				if (!P.bValid) { return false; }
				ExpandedOut += P.Expanded;
				PathsOut.Add(P); Cur = T;
			}
			return true;
		};
		TArray<FPathResult> PathsA, PathsB;
		int32 ExpA = 0, ExpB = 0;
		const bool bA = Evaluate(E0.To, PathsA, ExpA);
		const bool bB = Evaluate(E0.From, PathsB, ExpB);
		auto TotalCost = [&](const TArray<FPathResult>& Ps, const FEdge& P) -> float
		{
			float C = Opt.WeightTimeSec * P.TimeSec + Opt.WeightDistance * P.Length;
			for (const FPathResult& R : Ps) { C += R.Weight; }
			return C;
		};
		const bool bUseA = bA && (!bB || TotalCost(PathsA, PrefixFwd) <= TotalCost(PathsB, PrefixBwd));
		if (!bA && !bB) { return Bad; }
		TArray<FEdge> PrefixEdges; PrefixEdges.Add(bUseA ? PrefixFwd : PrefixBwd);
		const TArray<FPathResult>& Paths = bUseA ? PathsA : PathsB;
		const int32 StartAt = bUseA ? E0.To : E0.From;
		FRoute R = BuildRouteInternal(TEXT("pos"), TEXT("当前位置"), TargetIds, TargetNames, Paths, PrefixEdges, StartAt, Algo, Opt, bUseA ? ExpA : ExpB);
		return R;
	}

	FRoute PlanRouteFromPos(const FVector2D& Pos, float TruckYaw, const TArray<FString>& TargetQueries, const FPlanOptions& Opt, EAlgo Algo)
	{
		const FVector2D Heading(-FMath::Sin(TruckYaw), FMath::Cos(TruckYaw));
		return PlanFromPosInternal(Pos, Heading, TargetQueries, Opt, Algo);
	}

	void RefreshGuidance(FRoute& Route)
	{
		if (!Route.bValid || Route.Pts.Num() == 0) { return; }
		Route.RemainingM = FMath::Max(0.f, Route.TotalM - Route.TravelledM);
		Route.RemainingTimeSec = Route.TotalM > 0.5f ? Route.TotalTimeSec * (Route.RemainingM / Route.TotalM) : 0.f;
		Route.NextInst = Route.Insts.Num() - 1;
		for (int32 i = 0; i < Route.Insts.Num(); ++i)
		{
			if (Route.Insts[i].AtM > Route.TravelledM + 2.0f) { Route.NextInst = i; break; }
		}
		for (int32 i = 0; i < Route.Insts.Num(); ++i) { Route.Insts[i].DistanceM = FMath::Max(0.f, Route.Insts[i].AtM - Route.TravelledM); }
	}

	FGuidance Guidance(const FRoute& Route)
	{
		FGuidance G;
		if (!Route.bValid || Route.Insts.Num() == 0) { return G; }
		G.bValid = true;
		G.DestName = Route.DestName;
		const FInstruction& I = Route.Insts[FMath::Clamp(Route.NextInst, 0, Route.Insts.Num() - 1)];
		G.Turn = I.Turn; G.Text = I.Text; G.RoadName = I.RoadName; G.Leg = I.LegIndex; G.NextInst = Route.NextInst;
		G.NextDistM = FMath::Max(0.f, I.AtM - Route.TravelledM);
		G.RemainingM = Route.RemainingM; G.RemainingTimeSec = Route.RemainingTimeSec; G.TravelledM = Route.TravelledM;
		G.bArrive = I.bArrive;
		G.LateralM = Route.LateralM; G.bOffRoute = Route.bOffRoute;
		return G;
	}

	bool UpdateProgress(FRoute& Route, const FVector2D& Pos, float Dt, float OffRouteThresholdM, float OffRouteHoldSec)
	{
		if (!Route.bValid || Route.Pts.Num() < 2) { return false; }
		Route.RerouteCooldown = FMath::Max(0.f, Route.RerouteCooldown - Dt);
		// nearest sample in a window around the current progress (keeps loops from snapping to a later pass of the route)
		const float WLo = Route.TravelledM - 35.f, WHi = Route.TravelledM + 170.f;
		float BestD = INF, BestCum = Route.TravelledM;
		int32 BestI = -1;
		for (int32 i = 0; i < Route.Pts.Num(); ++i)
		{
			if (Route.Cum[i] < WLo || Route.Cum[i] > WHi) { continue; }
			const float D = FVector2D::Distance(Pos, Route.Pts[i]);
			if (D < BestD) { BestD = D; BestI = i; BestCum = Route.Cum[i]; }
		}
		if (BestI < 0)
		{
			for (int32 i = 0; i < Route.Pts.Num(); ++i)
			{
				const float D = FVector2D::Distance(Pos, Route.Pts[i]);
				if (D < BestD) { BestD = D; BestI = i; BestCum = Route.Cum[i]; }
			}
		}
		// refine on adjacent segments for accurate lateral / along distance
		float Lat = BestD, Along = BestCum;
		for (int32 k = FMath::Max(0, BestI - 1); k <= FMath::Min(Route.Pts.Num() - 2, BestI); ++k)
		{
			const FVector2D A = Route.Pts[k], B = Route.Pts[k + 1];
			const FVector2D AB = B - A;
			const float L2 = FMath::Max(1e-6f, AB.SizeSquared());
			const float T = FMath::Clamp(FVector2D::DotProduct(Pos - A, AB) / L2, 0.f, 1.f);
			const float D = FVector2D::Distance(Pos, A + AB * T);
			if (D <= Lat + 0.05f) { Lat = D; Along = FMath::Lerp(Route.Cum[k], Route.Cum[k + 1], T); }
		}
		Route.LateralM = Lat;
		if (Lat <= OffRouteThresholdM)
		{
			Route.bOffRoute = false;
			Route.OffRouteHold = 0.f;
			if (Along > Route.TravelledM) { Route.TravelledM = FMath::Min(Along, Route.TotalM); }
		}
		else
		{
			Route.OffRouteHold += Dt;
			if (Route.OffRouteHold >= OffRouteHoldSec && Route.RerouteCooldown <= 0.f)
			{
				Route.bOffRoute = true;
				if (Reroute(Route, Pos, Dt)) { return true; }
			}
		}
		RefreshGuidance(Route);
		return false;
	}

	bool Reroute(FRoute& Route, const FVector2D& Pos, float Dt)
	{
		if (!Route.bValid || Route.Insts.Num() == 0) { return false; }
		// remaining targets: those whose arrival is still ahead (or within 6 m)
		TArray<FString> Remaining;
		for (int32 k = 0; k < Route.Targets.Num(); ++k)
		{
			float ArriveAt = -1.f;
			for (const FInstruction& I : Route.Insts) { if (I.bArrive && I.LegIndex == k) { ArriveAt = I.AtM; break; } }
			if (ArriveAt < 0.f || ArriveAt > Route.TravelledM - 6.f) { Remaining.Add(Route.Targets[k]); }
		}
		if (Remaining.Num() == 0) { Remaining.Add(Route.Targets.Last()); }
		// heading: old route tangent at current progress (or from the previous sample)
		FVector2D Heading(0.f, 1.f);
		{
			int32 I = 0; float D = INF;
			for (int32 i = 0; i < Route.Pts.Num(); ++i) { const float DD = FMath::Abs(Route.Cum[i] - Route.TravelledM); if (DD < D) { D = DD; I = i; } }
			const int32 J = FMath::Min(I + 2, Route.Pts.Num() - 1);
			if (J > I) { Heading = (Route.Pts[J] - Route.Pts[I]).GetSafeNormal(); if (Heading.SizeSquared() < 0.5f) { Heading = FVector2D(0.f, 1.f); } }
		}
		FRoute NewR = PlanFromPosInternal(Pos, Heading, Remaining, Route.Opt, Route.AlgoUsed);
		if (!NewR.bValid) { return false; }
		NewR.RerouteCount = Route.RerouteCount + 1;
		NewR.RerouteCooldown = 2.5f;
		Route = MoveTemp(NewR);
		Route.OffRouteHold = 0.f;
		Route.bOffRoute = false;
		UE_LOG(LogTemp, Display, TEXT("[Nav] reroute #%d: %d remaining target(s), new route %.0f m / %.0f s"), Route.RerouteCount, Remaining.Num(), Route.TotalM, Route.TotalTimeSec);
		RefreshGuidance(Route);
		return true;
	}

	// ---------------------------------------------------------------------------------------------------- exploration
	int32 MarkExplored(const FVector2D& Pos, float RadiusM)
	{
		EnsureBuilt();
		FNavState& S = State();
		if (S.Explored.Num() != S.Global.Edges.Num()) { S.Explored.Init(false, S.Global.Edges.Num()); }
		int32 NewCount = 0;
		for (int32 e = 0; e < S.Global.Edges.Num(); ++e)
		{
			if (S.Explored[e]) { continue; }
			if (PolylineDist(Pos, S.Global.Edges[e].Pts) <= RadiusM)
			{
				S.Explored[e] = true; ++NewCount;
				// twin (reverse) edge shares the road segment -> mark both so "explored" counts physical road coverage
				const FEdge& E = S.Global.Edges[e];
				for (int32 j = 0; j < S.Global.Edges.Num(); ++j)
				{
					if (j != e && !S.Explored[j] && S.Global.Edges[j].RoadId == E.RoadId && S.Global.Edges[j].From == E.To && S.Global.Edges[j].To == E.From) { S.Explored[j] = true; }
				}
			}
		}
		return NewCount;
	}

	void ResetExplored()
	{
		EnsureBuilt();
		State().Explored.Init(false, State().Global.Edges.Num());
	}

	int32 ExploredEdgesTotal() { EnsureBuilt(); return State().Global.Edges.Num(); }
	int32 ExploredEdgesFound() { EnsureBuilt(); int32 N = 0; for (bool b : State().Explored) { if (b) ++N; } return N; }
	float ExploredKmTotal() { EnsureBuilt(); float K = 0.f; for (const FEdge& E : State().Global.Edges) { K += E.Length; } return K / 1000.f; }
	float ExploredKmFound() { EnsureBuilt(); float K = 0.f; for (int32 i = 0; i < State().Global.Edges.Num(); ++i) { if (State().Explored[i]) K += State().Global.Edges[i].Length; } return K / 1000.f; }
	bool IsEdgeExplored(int32 EdgeIdx) { EnsureBuilt(); return State().Explored.IsValidIndex(EdgeIdx) && State().Explored[EdgeIdx]; }

	// ---------------------------------------------------------------------------------------------------- self test
	int32 RunSelfTest()
	{
		int32 Fail = 0;
		const FGraph& G = GlobalGraph();
		UE_LOG(LogTemp, Display, TEXT("[Nav][Test] graph: nodes=%d edges=%d exploredTotal=%.2fkm warnings=%d"), G.Nodes.Num(), G.Edges.Num(), ExploredKmTotal(), G.Warnings.Num());
		if (G.Nodes.Num() < 80 || G.Edges.Num() < 100) { ++Fail; UE_LOG(LogTemp, Error, TEXT("[Nav][Test] graph too small => FAIL")); }

		// branch presence
		int32 BranchEdges = 0; float BranchKm = 0.f;
		for (const FEdge& E : G.Edges) { if (E.bBranch) { ++BranchEdges; BranchKm += E.Length; } }
		UE_LOG(LogTemp, Display, TEXT("[Nav][Test] branch edges=%d (%.2f km of directed edges, %.2f km physical)"), BranchEdges, BranchKm / 1000.f, BranchKm / 2000.f);
		if (BranchEdges < 8) { ++Fail; UE_LOG(LogTemp, Error, TEXT("[Nav][Test] branch edges missing => FAIL")); }

		// A* == Dijkstra on a set of representative pairs (weights within 0.5%, both valid)
		struct FCase { const TCHAR* From; const TCHAR* To; const TCHAR* Label; };
		const FCase Cases[] = {
			{ TEXT("city:chongqing"), TEXT("poi:cq_airport_logistics"), TEXT("cq hub -> 空港物流园 (via cq_airport_loop)") },
			{ TEXT("poi:cq_jiujie_parking"), TEXT("lm:cq_panlong"), TEXT("九街停车场 -> 盘龙 (branch -> artery)") },
			{ TEXT("poi:cq_haitangxi_pier"), TEXT("poi:cq_shapingba_oldstreet"), TEXT("海棠溪码头 -> 沙坪坝老街口 (two branches)") },
			{ TEXT("poi:cq_warehouse"), TEXT("city:xian"), TEXT("重庆 -> 西安 (through 渝陕 corridor)") },
			{ TEXT("city:chengdu"), TEXT("poi:cq_airport_logistics"), TEXT("成都 -> 空港物流园 (through 成渝 corridor)") },
			{ TEXT("lm:cq_jiefangbei"), TEXT("poi:cq_haitangxi_view"), TEXT("解放碑 -> 海棠溪观景台") },
		};
		for (const FCase& C : Cases)
		{
			FPlanOptions Opt;
			const FPathResult A = FindPathByIds(C.From, C.To, Opt, EAlgo::AStar);
			const FPathResult D = FindPathByIds(C.From, C.To, Opt, EAlgo::Dijkstra);
			const bool bOk = A.bValid && D.bValid && FMath::Abs(A.Weight - D.Weight) <= FMath::Max(0.05f, 0.005f * D.Weight) && FMath::Abs(A.DistanceM - D.DistanceM) <= 1.0f;
			UE_LOG(LogTemp, Display, TEXT("[Nav][Test] %s: A* %.0fm/%.0fs (expanded %d) | Dijkstra %.0fm/%.0fs (expanded %d) => %s"),
				C.Label, A.DistanceM, A.TimeSec, A.Expanded, D.DistanceM, D.TimeSec, D.Expanded, bOk ? TEXT("PASS") : TEXT("FAIL"));
			if (!bOk) { ++Fail; }
		}

		// branch routing must actually use the branch road
		{
			const FPathResult P = FindPathByIds(TEXT("city:chongqing"), TEXT("poi:cq_airport_logistics"));
			bool bOnBranch = false;
			for (int32 e : P.Edges) { if (G.Edges[e].bBranch && G.Edges[e].RoadId == TEXT("cq_airport_loop")) { bOnBranch = true; } }
			UE_LOG(LogTemp, Display, TEXT("[Nav][Test] route to 空港物流园 uses cq_airport_loop: %s"), bOnBranch ? TEXT("PASS") : TEXT("FAIL"));
			if (!bOnBranch) { ++Fail; }
		}

		// multi-waypoint ordering (optimised vs given order)
		{
			FPlanOptions Opt; Opt.bOptimizeOrder = true;
			const TArray<FString> Qs = { TEXT("poi:cq_airport_logistics"), TEXT("poi:cq_haitangxi_pier"), TEXT("poi:cq_jiujie_parking"), TEXT("poi:cq_shapingba_oldstreet") };
			const FRoute R = PlanRoute(TEXT("city:chongqing"), Qs, Opt);
			FPlanOptions Raw = Opt; Raw.bOptimizeOrder = false;
			TArray<FString> RawQ = { TEXT("cq_jiujie_parking"), TEXT("cq_haitangxi_pier"), TEXT("cq_shapingba_oldstreet"), TEXT("cq_airport_logistics") };
			const FRoute RRaw = PlanRoute(TEXT("city:chongqing"), RawQ, Raw);
			const bool bOk = R.bValid && R.Targets.Num() == 4 && R.Legs.Num() == 4 && RRaw.bValid && R.TotalM <= RRaw.TotalM + 1.f;
			FString Order;
			for (const FString& T : R.TargetNames) { Order += T + TEXT(" → "); }
			UE_LOG(LogTemp, Display, TEXT("[Nav][Test] multi-waypoint order: %s | optimised %.0fm vs given %.0fm => %s"), *Order, R.TotalM, RRaw.TotalM, bOk ? TEXT("PASS") : TEXT("FAIL"));
			if (!bOk) { ++Fail; }

			// guidance sanity: next instruction distance <= remaining, monotonic AtM, last instruction = arrive at TotalM
			bool bInstOk = R.bValid && R.Insts.Num() >= 5 && R.Insts.Last().bArrive && FMath::Abs(R.Insts.Last().AtM - R.TotalM) < 1.5f;
			for (int32 i = 1; i < R.Insts.Num(); ++i) { if (R.Insts[i].AtM < R.Insts[i - 1].AtM - 0.1f) { bInstOk = false; } }
			const FGuidance Gu = Guidance(R);
			bInstOk = bInstOk && Gu.bValid && Gu.NextDistM <= Gu.RemainingM + 0.1f && Gu.RemainingM > 1000.f;
			UE_LOG(LogTemp, Display, TEXT("[Nav][Test] guidance: next='%s' in %.0fm / remaining %.1fkm %.0fs insts=%d => %s"), *Gu.Text, Gu.NextDistM, Gu.RemainingM / 1000.f, Gu.RemainingTimeSec, R.Insts.Num(), bInstOk ? TEXT("PASS") : TEXT("FAIL"));
			if (!bInstOk) { ++Fail; }
		}

		// deviation + reroute: simulate driving off-route from a position on the main road near a branch
		{
			FPlanOptions Opt;
			FRoute R = PlanRoute(TEXT("city:chongqing"), { TEXT("poi:cq_airport_logistics") }, Opt);
			if (!R.bValid) { ++Fail; UE_LOG(LogTemp, Error, TEXT("[Nav][Test] reroute: base route invalid => FAIL")); }
			else
			{
				// drive along the route for 60% of the distance, then jump 60 m sideways (off-route) and tick 1 s
				const float SimM = R.TotalM * 0.45f;
				int32 SI = 0; for (int32 i = 0; i < R.Pts.Num(); ++i) { if (R.Cum[i] <= SimM) { SI = i; } }
				FVector2D On = R.Pts[SI];
				FVector2D Dir = (R.Pts[FMath::Min(SI + 2, R.Pts.Num() - 1)] - On).GetSafeNormal();
				FVector2D Side(-Dir.Y, Dir.X);
				for (int32 k = 0; k < 40; ++k) { UpdateProgress(R, On, 0.05f); }
				const FGuidance Before = Guidance(R);
				FVector2D Off = On + Side * 70.f;
				bool bRerouted = false;
				for (int32 k = 0; k < 40 && !bRerouted; ++k) { bRerouted = UpdateProgress(R, Off, 0.05f); }
				const FGuidance After = Guidance(R);
				const bool bOk = bRerouted && R.bValid && R.RerouteCount >= 1 && After.bValid && R.TotalM > 50.f;
				UE_LOG(LogTemp, Display, TEXT("[Nav][Test] deviation+reroute: before '%s' %.0fm remaining | off-route 70m -> rerouted=%d #%d new %.0fm next='%s' => %s"),
					*Before.Text, Before.RemainingM, bRerouted ? 1 : 0, R.RerouteCount, R.TotalM, *After.Text, bOk ? TEXT("PASS") : TEXT("FAIL"));
				if (!bOk) { ++Fail; }
			}
		}

		// exploration: walking the branch marks its edges; reset works
		{
			ResetExplored();
			const int32 T0 = ExploredEdgesFound();
			const FShanhaiBranchRoad* B = ShanhaiWorld::FindBranch(TEXT("cq_guanyinqiao_loop"));
			int32 NewEdges = 0;
			if (B)
			{
				for (float S = 0.f; S <= ShanhaiWorld::BranchLength(*B) + 1.f; S += 6.f)
				{
					const FVector2D P = ShanhaiWorld::BranchPointWorld(*B, S, 0.f);
					NewEdges += MarkExplored(P, 14.f);
				}
			}
			const bool bOk = T0 == 0 && NewEdges > 0 && ExploredEdgesFound() > 0 && ExploredKmFound() > 0.5f;
			UE_LOG(LogTemp, Display, TEXT("[Nav][Test] exploration: reset=0, branch walk marked %d edges (%.2f km) => %s"), NewEdges, ExploredKmFound(), bOk ? TEXT("PASS") : TEXT("FAIL"));
			if (!bOk) { ++Fail; }
			ResetExplored();
		}

		// destination resolution
		{
			FString Id, Name;
			bool bOk = ResolveDestination(TEXT("cq_jiujie_parking"), Id, Name) && Id == TEXT("poi:cq_jiujie_parking")
				&& ResolveDestination(TEXT("空港物流园"), Id, Name) && Id == TEXT("poi:cq_airport_logistics")
				&& ResolveDestination(TEXT("xian"), Id, Name) && Id == TEXT("city:xian")
				// landmark slugs that collide with a stop id resolve to the POI first (documented precedence); landmarks are
				// addressable via the explicit `lm:` node id, and corridor landmarks (兵马俑) also by bare slug.
				&& ResolveDestination(TEXT("cq_panlong"), Id, Name) && Id == TEXT("poi:cq_panlong")
				&& ResolveDestination(TEXT("lm:cq_panlong"), Id, Name) && Id == TEXT("lm:cq_panlong")
				&& ResolveDestination(TEXT("xa_bingmayong"), Id, Name) && Id == TEXT("lm:xa_bingmayong")
				&& ResolveDestination(TEXT("cq_airport_loop"), Id, Name) && Id == TEXT("junc:cq_airport_loop:a");
			UE_LOG(LogTemp, Display, TEXT("[Nav][Test] destination resolve (branch poi id / 中文名 / city / POI-first slug / lm: landmark / corridor landmark / branch road) => %s"), bOk ? TEXT("PASS") : TEXT("FAIL"));
			if (!bOk) { ++Fail; }
			UE_LOG(LogTemp, Display, TEXT("[Nav][Test] destinations listed: %d"), ListDestinations().Num());
		}

		UE_LOG(LogTemp, Display, TEXT("[Nav][Test] ===== self test %s (%d failures) ====="), Fail == 0 ? TEXT("PASS") : TEXT("FAIL"), Fail);
		return Fail;
	}
} // namespace ShanhaiNav
