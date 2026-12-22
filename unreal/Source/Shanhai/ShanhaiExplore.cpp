// Copyright (c) 2026 Shanhai Between. All Rights Reserved.
// M4 exploration: per-city discovery %, city cards, Bronze/Silver/Gold mastery.
// Pure read-only derivations from the v4 career fields (VisitedCities / LandmarksFound / RoadsFound / StopsFound / CityRuns).
#include "ShanhaiExplore.h"

namespace
{
	FString Lower(const FString& S)
	{
		FString O = S;
		O.ToLowerInline();
		return O;
	}
	int32 PctOf(int32 Num, int32 Den)
	{
		if (Den <= 0) return 100;
		return FMath::Clamp(FMath::RoundToInt(100.f * (float)Num / (float)Den), 0, 100);
	}
}

namespace ShanhaiExplore
{
	const TArray<FCityInfo>& Cities()
	{
		static TArray<FCityInfo> List;
		if (List.Num() == 0)
		{
			auto Add = [](const TCHAR* Id, const TCHAR* Name, const TCHAR* Short, const TCHAR* Tagline, const TCHAR* Mechanic, int32 Landmarks)
			{
				FCityInfo C;
				C.Id = Id; C.Name = Name; C.Short = Short; C.Tagline = Tagline; C.Mechanic = Mechanic;
				// M5: 重庆 = 主干道 + 4 支路 = 5 road targets；主停靠 35 + 支路 8 = 43 可发现 -> StopTarget 12（旧档 8 不会误满）。
				C.RoadTarget = FString(Id) == TEXT("chongqing") ? 5 : 1;
				C.LandmarkTarget = Landmarks; C.StopTarget = FString(Id) == TEXT("chongqing") ? 12 : 8; C.ContractTarget = 8;
				C.Bronze = 25; C.Silver = 55; C.Gold = 80;
				List.Add(C);
			};
			Add(TEXT("chongqing"), TEXT("重庆"), TEXT("山城"), TEXT("8D 魔幻山城 · 两江夜景与火锅冷链"), TEXT("山城坡道 · 两江夜景急送 · 火锅生鲜冷链"), 6);
			Add(TEXT("xian"), TEXT("西安"), TEXT("长安"), TEXT("十三朝古都 · 城墙与兵马俑"), TEXT("古城墙环线 · 文物易碎专运 · 文旅夜游线"), 6);
			Add(TEXT("chengdu"), TEXT("成都"), TEXT("蓉城"), TEXT("天府平原 · 烟火与熊猫"), TEXT("川西平原绿道 · 川味美食专送 · 熊猫文旅线"), 8);
		}
		return List;
	}

	const FCityInfo* FindCity(const FString& Id)
	{
		const FString N = NormalizeCity(Id);
		for (const FCityInfo& C : Cities()) { if (C.Id == N) return &C; }
		return nullptr;
	}

	const TArray<FString>& OfficialLandmarks(const FString& CityId)
	{
		static TArray<FString> Cq, Xa, Cd, Empty;
		static bool bInit = false;
		if (!bInit)
		{
			bInit = true;
			Cq = { TEXT("cq_hongyadong"), TEXT("cq_jiefangbei"), TEXT("cq_chaotianmen"), TEXT("cq_libazi"), TEXT("cq_suodao"), TEXT("cq_panlong") };
			Xa = { TEXT("xa_yongningmen"), TEXT("xa_zhonglou"), TEXT("xa_gulou"), TEXT("xa_huiminjie"), TEXT("xa_dayanta"), TEXT("xa_bingmayong") };
			Cd = { TEXT("cd_chunxi"), TEXT("cd_kuanzhai"), TEXT("cd_jinli"), TEXT("cd_anshun"), TEXT("cd_tianfu"), TEXT("cd_panda"), TEXT("cd_global"), TEXT("cd_caotang") };
		}
		const FString N = NormalizeCity(CityId);
		if (N == TEXT("chongqing")) return Cq;
		if (N == TEXT("xian")) return Xa;
		if (N == TEXT("chengdu")) return Cd;
		return Empty;
	}

	bool IsOfficialLandmark(const FString& Slug)
	{
		const FString S = Lower(Slug);
		for (const FCityInfo& C : Cities())
		{
			for (const FString& L : OfficialLandmarks(C.Id)) { if (L == S) return true; }
		}
		return false;
	}

	int32 TotalOfficialLandmarks()
	{
		int32 N = 0;
		for (const FCityInfo& C : Cities()) N += OfficialLandmarks(C.Id).Num();
		return N;
	}

	FString NormalizeCity(const FString& In)
	{
		FString C = Lower(In.TrimStartAndEnd());
		if (C == TEXT("cq") || C == TEXT("chongqing") || C == TEXT("重庆")) return TEXT("chongqing");
		if (C == TEXT("xa") || C == TEXT("xian") || C == TEXT("xi'an") || C == TEXT("西安")) return TEXT("xian");
		if (C == TEXT("cd") || C == TEXT("chengdu") || C == TEXT("成都")) return TEXT("chengdu");
		if (C == TEXT("cor") || C == TEXT("corridor") || C == TEXT("走廊") || C == TEXT("城际走廊")) return TEXT("corridor");
		return C;
	}

	FString CityOfSlug(const FString& Slug)
	{
		const FString S = Lower(Slug);
		if (S.StartsWith(TEXT("cq_"))) return TEXT("chongqing");
		if (S.StartsWith(TEXT("xa_"))) return TEXT("xian");
		if (S.StartsWith(TEXT("cd_"))) return TEXT("chengdu");
		if (S.StartsWith(TEXT("cor_"))) return TEXT("corridor");
		return FString();
	}

	FString CityOfPoi(const FString& PoiId)
	{
		const FString S = Lower(PoiId);
		if (S.StartsWith(TEXT("cq_"))) return TEXT("chongqing");
		if (S.StartsWith(TEXT("xa_"))) return TEXT("xian");
		if (S.StartsWith(TEXT("cd_"))) return TEXT("chengdu");
		if (S.StartsWith(TEXT("cor_"))) return TEXT("corridor");
		return FString();
	}

	FString CityName(const FString& CityId)
	{
		const FString N = NormalizeCity(CityId);
		if (N == TEXT("chongqing")) return TEXT("重庆");
		if (N == TEXT("xian")) return TEXT("西安");
		if (N == TEXT("chengdu")) return TEXT("成都");
		if (N == TEXT("corridor")) return TEXT("城际走廊");
		return CityId;
	}

	const TCHAR* TierName(int32 Tier)
	{
		switch (Tier)
		{
		case 1: return TEXT("铜牌");
		case 2: return TEXT("银牌");
		case 3: return TEXT("金牌");
		default: return TEXT("未定级");
		}
	}

	const TArray<FString>& BranchRoads(const FString& CityId)
	{
		static TArray<FString> Cq = { TEXT("cq_airport_loop"), TEXT("cq_guanyinqiao_loop"), TEXT("cq_nanbin_loop"), TEXT("cq_ciqikou_loop") };
		static TArray<FString> Empty;
		return NormalizeCity(CityId) == TEXT("chongqing") ? Cq : Empty;
	}

	int32 BranchesFoundIn(const FShanhaiCareer& C, const FString& CityId)
	{
		const FString N = NormalizeCity(CityId);
		if (N != TEXT("chongqing")) return 0;
		int32 Count = 0;
		for (const FString& Road : BranchRoads(N))
		{
			if (C.RoadsFound.Contains(FString::Printf(TEXT("%s|%s"), *N, *Road))) Count++;
		}
		return Count;
	}

	int32 RoadsFoundIn(const FShanhaiCareer& C, const FString& CityId)
	{
		const FString N = NormalizeCity(CityId);
		int32 Count = 0;
		for (const FString& R : C.RoadsFound)
		{
			FString City, Road;
			if (R.Split(TEXT("|"), &City, &Road) && City == N) Count++;
		}
		return Count;
	}

	int32 LandmarksFoundIn(const FShanhaiCareer& C, const FString& CityId)
	{
		const FString N = NormalizeCity(CityId);
		int32 Count = 0;
		for (const FString& S : C.LandmarksFound) { if (CityOfSlug(S) == N) Count++; }
		return Count;
	}

	int32 OfficialLandmarksFound(const FShanhaiCareer& C, const FString& CityId)
	{
		const TArray<FString>& Official = OfficialLandmarks(CityId);
		int32 Count = 0;
		for (const FString& L : Official) { if (C.LandmarksFound.Contains(L)) Count++; }
		return Count;
	}

	int32 StopsFoundIn(const FShanhaiCareer& C, const FString& CityId)
	{
		const FString N = NormalizeCity(CityId);
		int32 Count = 0;
		for (const FString& S : C.StopsFound)
		{
			FString City, Poi;
			if (S.Split(TEXT("|"), &City, &Poi) && NormalizeCity(City) == N) Count++;
		}
		return Count;
	}

	int32 ContractsDoneIn(const FShanhaiCareer& C, const FString& CityId)
	{
		return ShanhaiCareer::CityRunCount(C, CityId);
	}

	int32 ExplorationPct(const FShanhaiCareer& C, const FString& CityId)
	{
		const FCityInfo* Info = FindCity(CityId);
		if (!Info) return 0;
		// Weights: roads 20% / landmarks 35% / stops 20% / contracts 25% (docs/GAMEPLAY_M4_DESIGN.md §4.2).
		// Denominator = max(target, found) is trivially the target because num/den is clamped to 1.
		const int32 RoadPct = PctOf(FMath::Min(RoadsFoundIn(C, Info->Id), Info->RoadTarget), Info->RoadTarget);
		const int32 LandmarkPct = PctOf(FMath::Min(LandmarksFoundIn(C, Info->Id), Info->LandmarkTarget), Info->LandmarkTarget);
		const int32 StopPct = PctOf(FMath::Min(StopsFoundIn(C, Info->Id), Info->StopTarget), Info->StopTarget);
		const int32 ContractPct = PctOf(FMath::Min(ContractsDoneIn(C, Info->Id), Info->ContractTarget), Info->ContractTarget);
		const float Score = 0.20f * (float)RoadPct + 0.35f * (float)LandmarkPct + 0.20f * (float)StopPct + 0.25f * (float)ContractPct;
		return FMath::Clamp(FMath::RoundToInt(Score), 0, 100);
	}

	int32 MasteryScore(const FShanhaiCareer& C, const FString& CityId)
	{
		const FCityInfo* Info = FindCity(CityId);
		if (!Info) return 0;
		const int32 Explore = ExplorationPct(C, Info->Id);
		const int32 Runs = ShanhaiCareer::CityRunCount(C, Info->Id);
		const int32 Stars = ShanhaiCareer::CityStarCount(C, Info->Id);
		const int32 ContractScore = FMath::Clamp(FMath::RoundToInt(100.f * (float)Runs / 16.f), 0, 100);
		const int32 StarScore = Runs > 0 ? FMath::Clamp(FMath::RoundToInt(100.f * (float)Stars / (float)(Runs * 3)), 0, 100) : 0;
		return FMath::Clamp(FMath::RoundToInt(0.40f * (float)Explore + 0.35f * (float)ContractScore + 0.25f * (float)StarScore), 0, 100);
	}

	int32 MasteryTier(const FShanhaiCareer& C, const FString& CityId)
	{
		const FCityInfo* Info = FindCity(CityId);
		if (!Info) return 0;
		const int32 Score = MasteryScore(C, Info->Id);
		if (Score >= Info->Gold) return 3;
		if (Score >= Info->Silver) return 2;
		if (Score >= Info->Bronze) return 1;
		return 0;
	}

	int32 TotalLandmarksFound(const FShanhaiCareer& C) { return C.LandmarksFound.Num(); }

	int32 AllOfficialLandmarksFound(const FShanhaiCareer& C)
	{
		int32 N = 0;
		for (const FCityInfo& Info : Cities()) N += OfficialLandmarksFound(C, Info.Id);
		return N;
	}

	int32 TotalRoadsFound(const FShanhaiCareer& C) { return C.RoadsFound.Num(); }
	int32 TotalStopsFound(const FShanhaiCareer& C) { return C.StopsFound.Num(); }

	int32 VisitedCount(const FShanhaiCareer& C)
	{
		int32 N = 0;
		for (const FCityInfo& Info : Cities()) { if (C.VisitedCities.Contains(Info.Id)) N++; }
		return N;
	}

	FCityCard BuildCard(const FShanhaiCareer& C, const FString& CityId)
	{
		FCityCard Card;
		const FCityInfo* Info = FindCity(CityId);
		if (!Info) { Card.CityId = CityId; Card.Name = CityId; return Card; }
		Card.CityId = Info->Id; Card.Name = Info->Name; Card.Short = Info->Short; Card.Tagline = Info->Tagline; Card.Mechanic = Info->Mechanic;
		Card.bVisited = C.VisitedCities.Contains(Info->Id);
		Card.ExplorePct = ExplorationPct(C, Info->Id);
		Card.RoadsFound = RoadsFoundIn(C, Info->Id); Card.RoadTarget = Info->RoadTarget;
		Card.BranchesFound = BranchesFoundIn(C, Info->Id); Card.BranchTarget = BranchRoads(Info->Id).Num();
		Card.LandmarksFound = FMath::Min(LandmarksFoundIn(C, Info->Id), Info->LandmarkTarget); Card.LandmarkTarget = Info->LandmarkTarget;
		Card.StopsFound = StopsFoundIn(C, Info->Id); Card.StopTarget = Info->StopTarget;
		Card.ContractsDone = ContractsDoneIn(C, Info->Id); Card.ContractTarget = Info->ContractTarget;
		Card.Runs = ShanhaiCareer::CityRunCount(C, Info->Id);
		Card.Stars = ShanhaiCareer::CityStarCount(C, Info->Id);
		Card.BestStars = ShanhaiCareer::CityBestStars(C, Info->Id);
		Card.AvgStars = Card.Runs > 0 ? (float)Card.Stars / (float)Card.Runs : 0.f;
		Card.MasteryScore = MasteryScore(C, Info->Id);
		Card.Tier = MasteryTier(C, Info->Id);
		Card.TierName = TierName(Card.Tier);
		if (Card.Tier < 3)
		{
			Card.NextTierScore = Card.Tier == 0 ? Info->Bronze : (Card.Tier == 1 ? Info->Silver : Info->Gold);
			Card.NextTierName = TierName(Card.Tier + 1);
			const int32 PrevScore = Card.Tier == 0 ? 0 : (Card.Tier == 1 ? Info->Bronze : Info->Silver);
			Card.TierProgress = FMath::Clamp((float)(Card.MasteryScore - PrevScore) / (float)FMath::Max(1, Card.NextTierScore - PrevScore), 0.f, 1.f);
		}
		else
		{
			Card.NextTierScore = Info->Gold;
			Card.NextTierName = TEXT("已满级");
			Card.TierProgress = 1.f;
		}
		return Card;
	}

	TArray<FCityCard> AllCards(const FShanhaiCareer& C)
	{
		TArray<FCityCard> Out;
		for (const FCityInfo& Info : Cities()) Out.Add(BuildCard(C, Info.Id));
		return Out;
	}
}
