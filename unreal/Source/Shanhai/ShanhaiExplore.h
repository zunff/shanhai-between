// Copyright (c) 2026 Shanhai Between. All Rights Reserved.
// M4 exploration: per-city discovery %, city cards, Bronze/Silver/Gold mastery (docs/GAMEPLAY_M4_DESIGN.md §4).
#pragma once

#include "CoreMinimal.h"
#include "ShanhaiCareer.h"

namespace ShanhaiExplore
{
	struct FCityInfo
	{
		FString Id, Name, Short, Tagline, Mechanic;
		int32 RoadTarget = 1, LandmarkTarget = 6, StopTarget = 8, ContractTarget = 8;
		int32 Bronze = 25, Silver = 55, Gold = 80;
	};
	const TArray<FCityInfo>& Cities();
	const FCityInfo* FindCity(const FString& Id);

	// The 20 official landmark slugs (chongqing 6 / xian 6 / chengdu 8) as agreed with world-core.
	const TArray<FString>& OfficialLandmarks(const FString& CityId);
	bool IsOfficialLandmark(const FString& Slug);
	int32 TotalOfficialLandmarks();

	// helpers: slug -> city ("cq_" -> chongqing ...), poi -> city ("cor_" -> corridor)
	FString CityOfSlug(const FString& Slug);
	FString CityOfPoi(const FString& PoiId);
	FString CityName(const FString& CityId);
	FString NormalizeCity(const FString& In);

	const TCHAR* TierName(int32 Tier); // 0 未定级 / 1 铜 / 2 银 / 3 金
	// M5: 重庆 4 条新支路（road id 由 world-nav 上报 NotifyRoad(Career,"chongqing",<id>)）；旧档缺这些 id -> 0/4，不会误解锁。
	const TArray<FString>& BranchRoads(const FString& CityId);       // 重庆 4 条；其它城市空
	int32 BranchesFoundIn(const FShanhaiCareer& C, const FString& CityId);
	int32 RoadsFoundIn(const FShanhaiCareer& C, const FString& CityId);
	int32 LandmarksFoundIn(const FShanhaiCareer& C, const FString& CityId); // any cq_/xa_/cd_ slug (capped for %)
	int32 OfficialLandmarksFound(const FShanhaiCareer& C, const FString& CityId);
	int32 StopsFoundIn(const FShanhaiCareer& C, const FString& CityId);
	int32 ContractsDoneIn(const FShanhaiCareer& C, const FString& CityId);
	int32 ExplorationPct(const FShanhaiCareer& C, const FString& CityId);
	int32 MasteryScore(const FShanhaiCareer& C, const FString& CityId);
	int32 MasteryTier(const FShanhaiCareer& C, const FString& CityId);
	int32 TotalLandmarksFound(const FShanhaiCareer& C);
	int32 AllOfficialLandmarksFound(const FShanhaiCareer& C);
	int32 TotalRoadsFound(const FShanhaiCareer& C);
	int32 TotalStopsFound(const FShanhaiCareer& C);
	int32 VisitedCount(const FShanhaiCareer& C);

	struct FCityCard
	{
		FString CityId, Name, Short, Tagline, Mechanic;
		bool bVisited = false;
		int32 ExplorePct = 0;
		int32 RoadsFound = 0, RoadTarget = 1;
		int32 BranchesFound = 0, BranchTarget = 0; // M5: 重庆 4 支路（探索度已计入 RoadTarget=5）
		int32 LandmarksFound = 0, LandmarkTarget = 6;
		int32 StopsFound = 0, StopTarget = 8;
		int32 ContractsDone = 0, ContractTarget = 8;
		int32 Runs = 0, Stars = 0, BestStars = 0;
		float AvgStars = 0.f;
		int32 MasteryScore = 0;
		int32 Tier = 0;
		FString TierName;
		int32 NextTierScore = 0;
		FString NextTierName;
		float TierProgress = 0.f;
	};
	FCityCard BuildCard(const FShanhaiCareer& C, const FString& CityId);
	TArray<FCityCard> AllCards(const FShanhaiCareer& C);
}
