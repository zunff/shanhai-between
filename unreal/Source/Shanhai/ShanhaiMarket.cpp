// Copyright (c) 2026 Shanhai Between. All Rights Reserved.
// M4 dynamic freight market + daily challenge + featured signature contracts.
// Deterministic by construction: everything is a pure function of (market salt, date, refresh counter, churn, level snapshot).
#include "ShanhaiMarket.h"
#include "ShanhaiExplore.h"
#include "Misc/DateTime.h"
#include "Algo/Sort.h"

namespace
{
	// ---------------- deterministic 32-bit RNG (xorshift32) ----------------
	struct FRng
	{
		uint32 S;
		explicit FRng(uint32 Seed) : S(Seed ? Seed : 0x6D2B79F5u) {}
		uint32 Next() { S ^= S << 13; S ^= S >> 17; S ^= S << 5; return S; }
		int32 Range(int32 N) { return N <= 0 ? 0 : (int32)(Next() % (uint32)N); }
		float Unit() { return (float)(Next() & 0xFFFFFFu) / 16777216.f; }
	};

	int32 GDateOverride = 0;

	int32 DayKeyOf(const FDateTime& D) { return D.GetYear() * 10000 + D.GetMonth() * 100 + D.GetDay(); }

	// ---------------- POI table (ids agreed with world-core) ----------------
	struct FPoiDef { const TCHAR* Id; const TCHAR* Name; };

	const TArray<FPoiDef>& PoiTable()
	{
		static TArray<FPoiDef> T;
		if (T.Num() == 0)
		{
			T = {
				{ TEXT("cq_warehouse"), TEXT("山城中心仓") }, { TEXT("cq_ranch"), TEXT("山城火锅生鲜仓") },
				{ TEXT("cq_jiefangbei"), TEXT("解放碑") }, { TEXT("cq_hongyadong"), TEXT("洪崖洞") },
				{ TEXT("cq_libazi"), TEXT("李子坝") }, { TEXT("cq_chaotianmen"), TEXT("朝天门") },
				{ TEXT("cq_guanyinqiao"), TEXT("观音桥") }, { TEXT("cq_nanbinlu"), TEXT("南滨路") },
				{ TEXT("cq_ciqikou"), TEXT("磁器口") },
				{ TEXT("xa_warehouse"), TEXT("长安物流园") }, { TEXT("xa_yongningmen"), TEXT("永宁门") },
				{ TEXT("xa_zhonglou"), TEXT("钟楼") }, { TEXT("xa_gulou"), TEXT("鼓楼") },
				{ TEXT("xa_huiminjie"), TEXT("回民街") }, { TEXT("xa_dayanta"), TEXT("大雁塔") },
				{ TEXT("xa_datangu"), TEXT("大唐不夜城") }, { TEXT("xa_linTong"), TEXT("临潼·兵马俑") },
				{ TEXT("cd_warehouse"), TEXT("蓉城配送中心") }, { TEXT("cd_ranch"), TEXT("蓉城火锅仓") },
				{ TEXT("cd_chunxi"), TEXT("春熙路") }, { TEXT("cd_kuanzhai"), TEXT("宽窄巷子") },
				{ TEXT("cd_jinli"), TEXT("锦里") }, { TEXT("cd_jiuyanqiao"), TEXT("九眼桥") },
				{ TEXT("cd_tianfu"), TEXT("天府广场") }, { TEXT("cd_panda"), TEXT("熊猫基地") },
				{ TEXT("cd_caotang"), TEXT("杜甫草堂") }, { TEXT("cd_global"), TEXT("环球中心") },
				{ TEXT("cor_chengyu_sa"), TEXT("大足服务区") }, { TEXT("cor_yushan_sa"), TEXT("渝北服务区") },
				{ TEXT("cor_yushan_lintong"), TEXT("临潼服务区") }
			};
		}
		return T;
	}

	FString PoiName(const FString& Id)
	{
		for (const FPoiDef& P : PoiTable()) { if (Id == P.Id) return P.Name; }
		return Id;
	}

	// ---------------- cargo profiles (same 12 classes / same mechanics as M3.5) ----------------
	struct FCargoProfile
	{
		EShanhaiCargoType Type;
		const TCHAR* Name;
		float Frag, Temp, Safe;
		float Value;      // price multiplier
		float BaseWeight; // tonnes before the 0..3 t jitter
		int32 MinLevel;
		int32 Weight;     // draw weight
	};

	const TArray<FCargoProfile>& CargoProfiles()
	{
		static TArray<FCargoProfile> P;
		if (P.Num() == 0)
		{
			P = {
				{ EShanhaiCargoType::General, TEXT("普货"), 0.00f, 0.00f, 0.0f, 0.92f, 7.5f, 1, 22 },
				{ EShanhaiCargoType::Fragile, TEXT("急件"), 1.00f, 0.00f, 0.0f, 1.00f, 4.0f, 1, 16 },
				{ EShanhaiCargoType::ColdChain, TEXT("鲜货"), 0.00f, 1.00f, 16.0f, 1.02f, 8.0f, 1, 14 },
				{ EShanhaiCargoType::FragileColdChain, TEXT("鲜配"), 0.35f, 0.80f, 16.0f, 1.08f, 7.5f, 2, 10 },
				{ EShanhaiCargoType::Ceramic, TEXT("瓷陶"), 1.10f, 0.00f, 0.0f, 1.22f, 5.0f, 3, 7 },
				{ EShanhaiCargoType::HighValue, TEXT("高值"), 1.15f, 0.20f, 16.0f, 1.26f, 5.5f, 4, 7 },
				{ EShanhaiCargoType::Pharma, TEXT("医药"), 0.55f, 1.30f, 15.0f, 1.24f, 4.5f, 5, 6 },
				{ EShanhaiCargoType::FreshFlower, TEXT("鲜花"), 0.25f, 0.55f, 17.0f, 1.05f, 3.5f, 2, 7 },
				{ EShanhaiCargoType::Furniture, TEXT("家具"), 0.12f, 0.00f, 0.0f, 0.95f, 9.5f, 2, 6 },
				{ EShanhaiCargoType::TeaLeaf, TEXT("茶叶"), 0.95f, 0.30f, 17.0f, 1.05f, 4.5f, 2, 8 },
				{ EShanhaiCargoType::Seafood, TEXT("冰鲜"), 0.00f, 1.10f, 15.0f, 1.18f, 8.5f, 3, 8 },
				{ EShanhaiCargoType::Electronics, TEXT("电子"), 0.90f, 0.00f, 0.0f, 1.12f, 6.0f, 3, 8 }
			};
		}
		return P;
	}

	int32 Round10(int32 V) { return FMath::RoundToInt((float)V / 10.f) * 10; }

	FContractStopDef MakeStop(const FString& Poi, const TCHAR* Action, int32 Weight, const FString& CargoTag)
	{
		FContractStopDef S;
		S.PoiId = Poi; S.Name = PoiName(Poi); S.Action = Action; S.RewardWeight = Weight; S.CargoTag = CargoTag;
		return S;
	}

	// POI pools per city (hubs first, then landmarks / delivery points)
	struct FCityPois { const TCHAR* Hub[3]; int32 NumHubs; const TCHAR* Spot[9]; int32 NumSpots; };
	FCityPois PoolsOf(const FString& City)
	{
		if (City == TEXT("chongqing")) return { { TEXT("cq_ranch"), TEXT("cq_warehouse"), nullptr }, 2, { TEXT("cq_jiefangbei"), TEXT("cq_hongyadong"), TEXT("cq_libazi"), TEXT("cq_chaotianmen"), TEXT("cq_guanyinqiao"), TEXT("cq_nanbinlu"), TEXT("cq_ciqikou"), nullptr, nullptr }, 7 };
		if (City == TEXT("xian")) return { { TEXT("xa_warehouse"), nullptr, nullptr }, 1, { TEXT("xa_yongningmen"), TEXT("xa_zhonglou"), TEXT("xa_gulou"), TEXT("xa_huiminjie"), TEXT("xa_dayanta"), TEXT("xa_datangu"), TEXT("xa_linTong"), nullptr, nullptr }, 7 };
		if (City == TEXT("chengdu")) return { { TEXT("cd_warehouse"), TEXT("cd_ranch"), nullptr }, 2, { TEXT("cd_chunxi"), TEXT("cd_kuanzhai"), TEXT("cd_jinli"), TEXT("cd_jiuyanqiao"), TEXT("cd_tianfu"), TEXT("cd_panda"), TEXT("cd_caotang"), TEXT("cd_global"), nullptr }, 8 };
		return { { nullptr, nullptr, nullptr }, 0, { nullptr }, 0 };
	}

	FString FlavourOf(const FString& City, int32 Pick)
	{
		if (City == TEXT("chongqing")) { static const TCHAR* F[] = { TEXT("山城坡道速运"), TEXT("两江夜景快线"), TEXT("雾都冷链专送"), TEXT("火锅生鲜急配"), TEXT("立体立交穿梭") }; return F[Pick % 5]; }
		if (City == TEXT("xian")) { static const TCHAR* F[] = { TEXT("长安古城快运"), TEXT("城墙环线专送"), TEXT("秦川夜游配送"), TEXT("长安文脉速递") }; return F[Pick % 4]; }
		if (City == TEXT("chengdu")) { static const TCHAR* F[] = { TEXT("蓉城平原速运"), TEXT("天府绿道鲜配"), TEXT("川味美食专送"), TEXT("熊猫文旅快线") }; return F[Pick % 4]; }
		static const TCHAR* F[] = { TEXT("成渝双城干线"), TEXT("渝陕长途专线") };
		return F[Pick % 2];
	}

	FString DedupeKey(const FShanhaiContractDef& D)
	{
		return FString::Printf(TEXT("%s|%d|%s|%s|%d"), *D.CityId, (int32)D.CargoType, *D.OriginPoi, *D.DestPoi, D.Stops.Num());
	}

	int32 BasePriceFor(float Km, float CargoValue, float UrgencyMul, int32 LevelSnap, float RngUnit)
	{
		const float LevelMul = 0.94f + 0.03f * (float)FMath::Clamp(LevelSnap, 1, 10);
		const float Raw = (1250.f + 120.f * Km) * CargoValue * UrgencyMul * LevelMul * (0.92f + RngUnit * 0.16f);
		return FMath::Max(500, Round10(FMath::RoundToInt(Raw)));
	}

	// ---------------- dynamic offer generator ----------------
	FMarketOffer MakeDynamic(uint32 Seed, int32 DateKey, int32 Refresh, int32 Slot, int32 LevelSnap, int32 ChurnIdx, int32 ForceCity = -1)
	{
		FRng R(Seed);
		FMarketOffer O;
		O.Slot = Slot; O.Refresh = Refresh; O.Churn = ChurnIdx; O.bReplacement = ChurnIdx > 0;
		FShanhaiContractDef D;
		D.bDynamic = true;
		D.FuelCost = 120;

		// 1) city (corridor only at Lv>=3)
		static const TCHAR* CityIds[4] = { TEXT("chongqing"), TEXT("xian"), TEXT("chengdu"), TEXT("corridor") };
		static const int32 CityW[4] = { 34, 25, 25, 16 };
		int32 TotalW = 0;
		for (int32 i = 0; i < 4; ++i) { if (i == 3 && LevelSnap < 3) continue; TotalW += CityW[i]; }
		int32 CityIdx = 0;
		if (ForceCity >= 0 && ForceCity < 4 && !(ForceCity == 3 && LevelSnap < 3))
		{
			CityIdx = ForceCity;
		}
		else
		{
			int32 Roll = R.Range(TotalW);
			for (int32 i = 0; i < 4; ++i)
			{
				if (i == 3 && LevelSnap < 3) continue;
				if (Roll < CityW[i]) { CityIdx = i; break; }
				Roll -= CityW[i];
			}
		}
		FString City = CityIds[CityIdx];
		D.CityId = City;

		// 2) cargo class (gated by level), weighted draw
		const TArray<FCargoProfile>& CP = CargoProfiles();
		int32 CargoW = 0;
		for (const FCargoProfile& P : CP) { if (P.MinLevel <= LevelSnap) CargoW += P.Weight; }
		int32 CRoll = R.Range(CargoW);
		int32 CargoIdx = 0;
		for (int32 i = 0; i < CP.Num(); ++i)
		{
			if (CP[i].MinLevel > LevelSnap) continue;
			if (CRoll < CP[i].Weight) { CargoIdx = i; break; }
			CRoll -= CP[i].Weight;
		}
		const FCargoProfile& P = CP[CargoIdx];

		// 3) route + stops
		FString FromCity, ToCity;
		float Km = 0.f;
		int32 Urgency = 0;
		const float UrgMul[3] = { 1.0f, 1.15f, 1.30f };
		int32 ShiftRoll = R.Range(100);
		FString Shift = ShiftRoll < 22 ? TEXT("morning") : (ShiftRoll < 64 ? TEXT("dusk") : TEXT("night"));

		if (City == TEXT("corridor"))
		{
			const bool bChengyu = R.Range(2) == 0;
			const bool bReverse = R.Range(2) == 0;
			const bool bMid = R.Range(100) < 45;
			FString Orig, Dest, Mid;
			if (bChengyu)
			{
				FromCity = bReverse ? TEXT("chengdu") : TEXT("chongqing");
				ToCity = bReverse ? TEXT("chongqing") : TEXT("chengdu");
				Orig = bReverse ? (R.Range(2) == 0 ? TEXT("cd_warehouse") : TEXT("cd_ranch")) : (R.Range(2) == 0 ? TEXT("cq_ranch") : TEXT("cq_warehouse"));
				Dest = bReverse ? (R.Range(2) == 0 ? TEXT("cq_ranch") : TEXT("cq_warehouse")) : (R.Range(2) == 0 ? TEXT("cd_warehouse") : TEXT("cd_ranch"));
				Mid = TEXT("cor_chengyu_sa");
			}
			else
			{
				FromCity = bReverse ? TEXT("xian") : TEXT("chongqing");
				ToCity = bReverse ? TEXT("chongqing") : TEXT("xian");
				Orig = bReverse ? TEXT("xa_warehouse") : (R.Range(2) == 0 ? TEXT("cq_ranch") : TEXT("cq_warehouse"));
				Dest = bReverse ? (R.Range(2) == 0 ? TEXT("cq_ranch") : TEXT("cq_warehouse")) : TEXT("xa_warehouse");
				Mid = R.Range(2) == 0 ? TEXT("cor_yushan_sa") : TEXT("cor_yushan_lintong");
			}
			Km = 18.5f + 0.1f * (float)R.Range(35);
			D.Stops.Add(MakeStop(Orig, TEXT("pickup"), 1, P.Name));
			if (bMid) D.Stops.Add(MakeStop(Mid, TEXT("transfer"), 3, P.Name));
			D.Stops.Add(MakeStop(Dest, TEXT("dropoff"), 1, P.Name));
			D.bLongHaul = true;
			Urgency = R.Range(100) < 70 ? 0 : (R.Range(100) < 75 ? 1 : 2);
		}
		else
		{
			FromCity = City; ToCity = City;
			const FCityPois Pools = PoolsOf(City);
			const int32 StopRoll = R.Range(100);
			if (StopRoll < 22)
			{
				// 1-stop: cargo already loaded -> single dropoff at a landmark / delivery point
				const FString Spot = Pools.Spot[R.Range(Pools.NumSpots)];
				D.Stops.Add(MakeStop(Spot, TEXT("dropoff"), 1, P.Name));
				Km = 3.6f + 0.1f * (float)R.Range(16);
			}
			else if (StopRoll < 70)
			{
				// 2-stop: pickup -> dropoff (origin is a hub 70% of the time)
				FString Orig = (R.Range(100) < 70) ? Pools.Hub[R.Range(Pools.NumHubs)] : Pools.Spot[R.Range(Pools.NumSpots)];
				FString Dest = Pools.Spot[R.Range(Pools.NumSpots)];
				for (int32 Try = 0; Try < 8 && Dest == Orig; ++Try) Dest = Pools.Spot[R.Range(Pools.NumSpots)];
				D.Stops.Add(MakeStop(Orig, TEXT("pickup"), 1, P.Name));
				D.Stops.Add(MakeStop(Dest, TEXT("dropoff"), 1, P.Name));
				Km = 4.8f + 0.1f * (float)R.Range(29);
			}
			else
			{
				// 3-stop: pickup -> transfer -> dropoff
				const FString Orig = Pools.Hub[R.Range(Pools.NumHubs)];
				FString Mid = Pools.Spot[R.Range(Pools.NumSpots)];
				FString Dest = Pools.Spot[R.Range(Pools.NumSpots)];
				for (int32 Try = 0; Try < 8 && (Dest == Mid || Dest == Orig); ++Try) Dest = Pools.Spot[R.Range(Pools.NumSpots)];
				for (int32 Try = 0; Try < 8 && Mid == Orig; ++Try) Mid = Pools.Spot[R.Range(Pools.NumSpots)];
				D.Stops.Add(MakeStop(Orig, TEXT("pickup"), 1, P.Name));
				D.Stops.Add(MakeStop(Mid, TEXT("transfer"), 3, P.Name));
				D.Stops.Add(MakeStop(Dest, TEXT("dropoff"), 1, P.Name));
				Km = 5.6f + 0.1f * (float)R.Range(25);
			}
			const int32 URoll = R.Range(100);
			if (LevelSnap >= 3) Urgency = URoll < 56 ? 0 : (URoll < 86 ? 1 : 2);
			else Urgency = URoll < 62 ? 0 : (URoll < 90 ? 1 : 2);
		}

		// fill-in the definition
		D.Title = FString::Printf(TEXT("%s · %s"), *FlavourOf(City, R.Range(5)), P.Name);
		D.Origin = D.Stops[0].Name;
		D.Dest = D.Stops.Last().Name;
		D.OriginPoi = D.Stops[0].PoiId;
		D.DestPoi = D.Stops.Last().PoiId;
		D.CargoType = P.Type;
		D.CargoName = P.Name;
		D.Fragility = P.Frag; D.TempSensitivity = P.Temp; D.SafeSpeed = P.Safe;
		D.WeightT = FMath::RoundToFloat((P.BaseWeight + 0.1f * (float)R.Range(31) + (City == TEXT("corridor") ? 1.5f : 0.f) - (D.Stops.Num() == 1 ? 1.2f : 0.f)) * 10.f) / 10.f;
		D.Cargo = FString::Printf(TEXT("%s %.1f t"), P.Name, (float)D.WeightT);
		D.DistanceKm = FMath::RoundToFloat(Km * 10.f) / 10.f;
		D.Urgency = (float)Urgency;
		D.Shift = Shift;
		D.Weather = Shift == TEXT("night") ? TEXT("Night") : TEXT("Dusk");
		D.MinLevel = FMath::Clamp(FMath::Max(P.MinLevel, 1 + FMath::FloorToInt(D.DistanceKm / 6.f)), 1, 10);
		if (City == TEXT("corridor")) D.MinLevel = FMath::Max(D.MinLevel, 3);
		const int32 Base = BasePriceFor(D.DistanceKm, P.Value, UrgMul[Urgency], LevelSnap, R.Unit());
		D.BaseReward = Base;
		D.CleanBonus = Round10(FMath::RoundToInt((float)Base * 0.25f));
		const bool bTimed = Urgency >= 1 || Shift == TEXT("night") || R.Range(100) < 15;
		if (bTimed)
		{
			// metres / (m/s) * slack (+ flat margin): a 5 km city run gets ~11 min, a 20 km corridor run ~39 min
			D.TimeLimit = City == TEXT("corridor")
				? (float)FMath::RoundToInt(D.DistanceKm * 1000.f / 16.f * 1.85f + 70.f)
				: (float)FMath::RoundToInt(D.DistanceKm * 1000.f / 12.5f * 1.55f + 25.f + (float)R.Range(15));
			D.TimeBonus = Round10(FMath::RoundToInt((float)Base * 0.15f));
		}
		D.BonusReward = 0;
		D.Id = ChurnIdx > 0
			? FString::Printf(TEXT("dynr_%d_%d_%d"), DateKey, Refresh, ChurnIdx)
			: FString::Printf(TEXT("dyn_%d_%d_%d"), DateKey, Refresh, Slot);
		O.Def = D;
		O.Urgency = Urgency;
		return O;
	}

	uint32 BaseSeedRaw(uint32 Salt, int32 DateKey, int32 Refresh)
	{
		return ShanhaiCareer::MixSeed(ShanhaiCareer::MixSeed(Salt, (uint32)DateKey), (uint32)Refresh * 2654435761u + 0x9E3779B9u);
	}

	float P_ValueOf(EShanhaiCargoType T);

	// ---------------- daily challenge generator (date only) ----------------
	FMarketOffer MakeDaily(int32 DateKey, int32 Index)
	{
		FRng R(ShanhaiCareer::MixSeed((uint32)DateKey, 0xDA11u + (uint32)Index * 131u));
		static const TCHAR* CityIds[3] = { TEXT("chongqing"), TEXT("xian"), TEXT("chengdu") };
		const int32 CityIdx = (Index == 0) ? (int32)((uint32)DateKey % 3u) : (int32)(((uint32)DateKey + 1u) % 3u);
		const FString City = CityIds[CityIdx];
		const FCityPois Pools = PoolsOf(City);

		FMarketOffer O;
		O.Slot = Index; O.Refresh = 0; O.Churn = 0;
		FShanhaiContractDef D;
		D.bDaily = true; D.DailyDay = DateKey; D.FuelCost = 120;
		D.CityId = City;
		FString FromCity = City, ToCity = City;

		if (Index == 0)
		{
			// 全城急件 (city, 2 stops, timed, Fragile / FreshFlower alternating)
			const EShanhaiCargoType Type = (DateKey % 2 == 0) ? EShanhaiCargoType::Fragile : EShanhaiCargoType::FreshFlower;
			const FCargoProfile* P = CargoProfiles().FindByPredicate([Type](const FCargoProfile& X) { return X.Type == Type; });
			const FString Dest = Pools.Spot[R.Range(Pools.NumSpots)];
			FString Orig = Pools.Hub[R.Range(Pools.NumHubs)];
			if (Orig == Dest) Orig = Pools.Hub[(R.Range(Pools.NumHubs) + 1) % Pools.NumHubs];
			D.Stops.Add(MakeStop(Orig, TEXT("pickup"), 1, P->Name));
			D.Stops.Add(MakeStop(Dest, TEXT("dropoff"), 1, P->Name));
			D.DistanceKm = FMath::RoundToFloat((4.8f + 0.1f * (float)(DateKey % 20)) * 10.f) / 10.f;
			D.Title = FString::Printf(TEXT("每日挑战 · 全城急件 · %s"), *ShanhaiExplore::CityName(City));
			D.CargoType = Type; D.Fragility = P->Frag; D.TempSensitivity = P->Temp; D.SafeSpeed = P->Safe;
			D.CargoName = P->Name;
			D.WeightT = FMath::RoundToFloat((P->BaseWeight - 0.8f) * 10.f) / 10.f;
			D.Urgency = 1.f; D.Shift = TEXT("morning"); D.Weather = TEXT("Dusk");
			D.MinLevel = 1;
			D.TimeLimit = (float)FMath::RoundToInt(D.DistanceKm * 1000.f / 12.5f * 1.7f + 45.f);
			D.BonusReward = -1; // sentinel -> 35% of base, filled below
		}
		else if (Index == 1)
		{
			// 高值专送 (city, 3 stops, HighValue / Ceramic alternating)
			const EShanhaiCargoType Type = (DateKey % 2 == 0) ? EShanhaiCargoType::HighValue : EShanhaiCargoType::Ceramic;
			const FCargoProfile* P = CargoProfiles().FindByPredicate([Type](const FCargoProfile& X) { return X.Type == Type; });
			const FString Orig = Pools.Hub[R.Range(Pools.NumHubs)];
			FString Mid = Pools.Spot[R.Range(Pools.NumSpots)];
			FString Dest = Pools.Spot[R.Range(Pools.NumSpots)];
			for (int32 Try = 0; Try < 8 && (Mid == Orig); ++Try) Mid = Pools.Spot[R.Range(Pools.NumSpots)];
			for (int32 Try = 0; Try < 8 && (Dest == Mid || Dest == Orig); ++Try) Dest = Pools.Spot[R.Range(Pools.NumSpots)];
			D.Stops.Add(MakeStop(Orig, TEXT("pickup"), 1, P->Name));
			D.Stops.Add(MakeStop(Mid, TEXT("transfer"), 3, P->Name));
			D.Stops.Add(MakeStop(Dest, TEXT("dropoff"), 1, P->Name));
			D.DistanceKm = FMath::RoundToFloat((5.8f + 0.1f * (float)((DateKey + 3) % 20)) * 10.f) / 10.f;
			D.Title = FString::Printf(TEXT("每日挑战 · 高值专送 · %s"), *ShanhaiExplore::CityName(City));
			D.CargoType = Type; D.Fragility = P->Frag; D.TempSensitivity = P->Temp; D.SafeSpeed = P->Safe;
			D.CargoName = P->Name;
			D.WeightT = FMath::RoundToFloat((P->BaseWeight + 0.6f) * 10.f) / 10.f;
			D.Urgency = 0.f; D.Shift = TEXT("dusk"); D.Weather = TEXT("Dusk");
			D.MinLevel = 2;
			D.BonusReward = -1; // sentinel -> 30% of base
		}
		else
		{
			// 跨城长途 (corridor, 2 stops, timed, ColdChain / Seafood, LongHaul)
			const bool bChengyu = (DateKey % 2 == 0);
			const EShanhaiCargoType Type = (DateKey % 2 == 0) ? EShanhaiCargoType::ColdChain : EShanhaiCargoType::Seafood;
			const FCargoProfile* P = CargoProfiles().FindByPredicate([Type](const FCargoProfile& X) { return X.Type == Type; });
			if (bChengyu)
			{
				FromCity = TEXT("chongqing"); ToCity = TEXT("chengdu");
				D.Stops.Add(MakeStop(TEXT("cq_ranch"), TEXT("pickup"), 1, P->Name));
				D.Stops.Add(MakeStop(TEXT("cd_warehouse"), TEXT("dropoff"), 1, P->Name));
			}
			else
			{
				FromCity = TEXT("chongqing"); ToCity = TEXT("xian");
				D.Stops.Add(MakeStop(TEXT("cq_warehouse"), TEXT("pickup"), 1, P->Name));
				D.Stops.Add(MakeStop(TEXT("xa_warehouse"), TEXT("dropoff"), 1, P->Name));
			}
			D.CityId = TEXT("corridor"); D.bLongHaul = true;
			D.DistanceKm = FMath::RoundToFloat((19.0f + 0.1f * (float)(DateKey % 15)) * 10.f) / 10.f;
			D.Title = FString::Printf(TEXT("每日挑战 · 跨城长途 · %s"), bChengyu ? TEXT("成渝线") : TEXT("渝陕线"));
			D.CargoType = Type; D.Fragility = P->Frag; D.TempSensitivity = P->Temp; D.SafeSpeed = P->Safe;
			D.CargoName = P->Name;
			D.WeightT = FMath::FloorToFloat((P->BaseWeight + 0.5f) * 10.f) / 10.f;
			D.Urgency = 1.f; D.Shift = TEXT("night"); D.Weather = TEXT("Night");
			D.MinLevel = 2;
			D.TimeLimit = (float)FMath::RoundToInt(D.DistanceKm * 1000.f / 16.f * 1.9f + 80.f);
			D.BonusReward = -1; // sentinel -> 40% of base
		}

		D.FromCity = FromCity; D.ToCity = ToCity;
		D.Origin = D.Stops[0].Name; D.Dest = D.Stops.Last().Name;
		D.OriginPoi = D.Stops[0].PoiId; D.DestPoi = D.Stops.Last().PoiId;
		D.Cargo = FString::Printf(TEXT("%s %.1f t"), *D.CargoName, (float)D.WeightT);
		const float UrgMul = (Index == 0) ? 1.15f : 1.0f;
		const int32 Base = BasePriceFor(D.DistanceKm, P_ValueOf(D.CargoType), UrgMul, 1, 0.5f);
		D.BaseReward = Base;
		D.CleanBonus = Round10(FMath::RoundToInt((float)Base * 0.25f));
		if (D.TimeLimit > 0.f) D.TimeBonus = Round10(FMath::RoundToInt((float)Base * 0.15f));
		const float BonusPct = Index == 0 ? 0.35f : (Index == 1 ? 0.30f : 0.40f);
		D.BonusReward = Round10(FMath::RoundToInt((float)Base * BonusPct));
		D.Id = FString::Printf(TEXT("daily_%d_%d"), DateKey, Index);
		O.Def = D;
		O.Urgency = Index == 0 ? 1 : 0;
		return O;
	}

	float P_ValueOf(EShanhaiCargoType T)
	{
		for (const FCargoProfile& P : CargoProfiles()) { if (P.Type == T) return P.Value; }
		return 1.f;
	}
}

namespace ShanhaiMarket
{
	// ---------------- date helpers ----------------
	int32 TodayKey()
	{
		if (GDateOverride > 0) return GDateOverride;
		return DayKeyOf(FDateTime::Now());
	}
	void SetDateOverride(int32 YYYYMMDD) { GDateOverride = YYYYMMDD; }
	int32 DateOverride() { return GDateOverride; }

	int32 YesterdayOf(int32 DayKey)
	{
		const int32 Y = DayKey / 10000, M = (DayKey / 100) % 100, D = DayKey % 100;
		if (Y < 2000 || M < 1 || M > 12 || D < 1 || D > 31) return 0;
		const FDateTime T(Y, M, D);
		return DayKeyOf(T - FTimespan::FromDays(1));
	}

	FString DayLabel(int32 DayKey)
	{
		return FString::Printf(TEXT("%d月%d日"), (DayKey / 100) % 100, DayKey % 100);
	}

	int32 SecondsToMidnight()
	{
		const FDateTime Now = FDateTime::Now();
		const FDateTime Next(Now.GetYear(), Now.GetMonth(), Now.GetDay(), 0, 0, 0);
		const int64 Left = (Next + FTimespan::FromDays(1) - Now).GetTotalSeconds();
		return (int32)FMath::Clamp<int64>(Left, 0, 86400);
	}

	int32 MarketIntervalSec() { return 600; }
	int32 GarageRefreshMinSec() { return 120; }

	int32 SecondsToMarketRefresh(const FShanhaiCareer& C)
	{
		if (C.MarketLastRefreshUtc <= 0) return 0;
		const int64 Now = FDateTime::UtcNow().ToUnixTimestamp();
		return (int32)FMath::Clamp<int64>(MarketIntervalSec() - (Now - C.MarketLastRefreshUtc), 0, MarketIntervalSec());
	}

	uint32 BaseSeedOf(const FShanhaiCareer& C, int32 DateKey, int32 Refresh)
	{
		return BaseSeedRaw((uint32)C.MarketSalt, DateKey, Refresh);
	}
	uint32 OfferSeedOf(const FShanhaiCareer& C, int32 DateKey, int32 Refresh, int32 Slot)
	{
		return ShanhaiCareer::MixSeed(BaseSeedOf(C, DateKey, Refresh), (uint32)Slot * 0x9E3779B1u + 0x12345u);
	}

	// ---------------- featured contracts (15) ----------------
	const TArray<FShanhaiContractDef>& FeaturedContracts()
	{
		static TArray<FShanhaiContractDef> List;
		if (List.Num() == 0)
		{
			struct FStopInit { const TCHAR* Poi; const TCHAR* Action; int32 Weight; };
			auto Add = [](const TCHAR* Id, const TCHAR* Title, const TCHAR* City, const TCHAR* FromCity, const TCHAR* ToCity,
				std::initializer_list<FStopInit> Stops, const TCHAR* CargoName, EShanhaiCargoType Type, float Frag, float Temp, float Safe,
				float WeightT, int32 MinLevel, float Km, int32 Base, int32 Clean, float TimeLimit, int32 TimeBonus, const TCHAR* Shift)
			{
				FShanhaiContractDef D;
				D.Id = Id; D.Title = Title; D.CityId = City;
				D.FromCity = (FromCity && *FromCity) ? FromCity : City;
				D.ToCity = (ToCity && *ToCity) ? ToCity : City;
				for (const FStopInit& S : Stops) D.Stops.Add(MakeStop(S.Poi, S.Action, S.Weight, CargoName));
				D.Origin = D.Stops[0].Name; D.Dest = D.Stops.Last().Name;
				D.OriginPoi = D.Stops[0].PoiId; D.DestPoi = D.Stops.Last().PoiId;
				D.CargoType = Type; D.CargoName = CargoName;
				D.Cargo = FString::Printf(TEXT("%s %.1f t"), CargoName, WeightT);
				D.Fragility = Frag; D.TempSensitivity = Temp; D.SafeSpeed = Safe;
				D.WeightT = WeightT; D.MinLevel = MinLevel; D.DistanceKm = Km;
				D.BaseReward = Base; D.CleanBonus = Clean;
				D.TimeLimit = TimeLimit; D.TimeBonus = TimeBonus;
				D.Shift = Shift; D.Weather = FString(Shift) == TEXT("night") ? TEXT("Night") : TEXT("Dusk");
				D.Urgency = 0.f; D.bFeatured = true;
				D.bLongHaul = Km >= 15.f;
				D.BonusReward = Round10(FMath::RoundToInt((float)Base * 0.08f)); // signature bonus
				D.FuelCost = 120;
				D.DistanceKm = Km;
				List.Add(D);
			};
			// ---------------- 重庆 5 ----------------
			Add(TEXT("feat_cq_hyd_night"), TEXT("洪崖洞夜景急送 · 火锅冷链"), TEXT("chongqing"), TEXT(""), TEXT(""),
				{ { TEXT("cq_ranch"), TEXT("pickup"), 1 }, { TEXT("cq_chaotianmen"), TEXT("transfer"), 3 }, { TEXT("cq_hongyadong"), TEXT("dropoff"), 1 } },
				TEXT("鲜毛肚"), EShanhaiCargoType::FragileColdChain, 0.35f, 0.85f, 16.0f, 8.4f, 2, 7.5f, 2900, 720, 955.f, 520, TEXT("night"));
			Add(TEXT("feat_cq_libazi"), TEXT("李子坝穿楼 · 文创打卡件"), TEXT("chongqing"), TEXT(""), TEXT(""),
				{ { TEXT("cq_guanyinqiao"), TEXT("pickup"), 1 }, { TEXT("cq_libazi"), TEXT("dropoff"), 1 } },
				TEXT("文创相机"), EShanhaiCargoType::Fragile, 1.00f, 0.0f, 0.0f, 3.2f, 1, 5.2f, 1750, 430, 0.f, 0, TEXT("dusk"));
			Add(TEXT("feat_cq_suodao"), TEXT("长江索道 · 江岸药急送"), TEXT("chongqing"), TEXT(""), TEXT(""),
				{ { TEXT("cq_jiefangbei"), TEXT("pickup"), 1 }, { TEXT("cq_suodao"), TEXT("transfer"), 3 }, { TEXT("cq_nanbinlu"), TEXT("dropoff"), 1 } },
				TEXT("江岸药剂"), EShanhaiCargoType::Pharma, 0.55f, 1.30f, 15.0f, 4.8f, 3, 8.0f, 3200, 760, 1017.f, 560, TEXT("night"));
			Add(TEXT("feat_cq_panlong"), TEXT("盘龙立交 · 山城重钢"), TEXT("chongqing"), TEXT(""), TEXT(""),
				{ { TEXT("cq_chaotianmen"), TEXT("pickup"), 1 }, { TEXT("cq_panlong"), TEXT("dropoff"), 1 } },
				TEXT("钢构件"), EShanhaiCargoType::General, 0.0f, 0.0f, 0.0f, 16.0f, 2, 9.2f, 2500, 600, 0.f, 0, TEXT("dusk"));
			Add(TEXT("feat_cq_ciqikou"), TEXT("磁器口 · 盖碗茶与麻花"), TEXT("chongqing"), TEXT(""), TEXT(""),
				{ { TEXT("cq_ciqikou"), TEXT("pickup"), 1 }, { TEXT("cq_jiefangbei"), TEXT("transfer"), 3 }, { TEXT("cq_hongyadong"), TEXT("dropoff"), 1 } },
				TEXT("明前茶"), EShanhaiCargoType::TeaLeaf, 0.95f, 0.30f, 17.0f, 4.6f, 2, 8.6f, 2300, 560, 1091.f, 420, TEXT("dusk"));
			// ---------------- 西安 4 ----------------
			Add(TEXT("feat_xa_ruins"), TEXT("城墙文物专运 · 永宁门"), TEXT("xian"), TEXT(""), TEXT(""),
				{ { TEXT("xa_warehouse"), TEXT("pickup"), 1 }, { TEXT("xa_zhonglou"), TEXT("transfer"), 3 }, { TEXT("xa_yongningmen"), TEXT("dropoff"), 1 } },
				TEXT("文物箱"), EShanhaiCargoType::Ceramic, 1.10f, 0.0f, 0.0f, 5.8f, 4, 9.8f, 3700, 880, 0.f, 0, TEXT("dusk"));
			Add(TEXT("feat_xa_huimin"), TEXT("回民街 · 长安夜宴"), TEXT("xian"), TEXT(""), TEXT(""),
				{ { TEXT("xa_gulou"), TEXT("pickup"), 1 }, { TEXT("xa_huiminjie"), TEXT("transfer"), 3 }, { TEXT("xa_datangu"), TEXT("dropoff"), 1 } },
				TEXT("夜宴食材"), EShanhaiCargoType::ColdChain, 0.0f, 1.00f, 16.0f, 7.8f, 2, 8.4f, 2550, 600, 1067.f, 420, TEXT("night"));
			Add(TEXT("feat_xa_bingmayong"), TEXT("兵马俑 · 临潼专线"), TEXT("corridor"), TEXT("xian"), TEXT("xian"),
				{ { TEXT("xa_warehouse"), TEXT("pickup"), 1 }, { TEXT("cor_yushan_lintong"), TEXT("dropoff"), 1 } },
				TEXT("陶俑文创"), EShanhaiCargoType::HighValue, 1.15f, 0.20f, 16.0f, 9.6f, 5, 22.0f, 4300, 980, 2545.f, 600, TEXT("dusk"));
			Add(TEXT("feat_xa_dayanta"), TEXT("大雁塔 · 不夜城灯彩"), TEXT("xian"), TEXT(""), TEXT(""),
				{ { TEXT("xa_zhonglou"), TEXT("pickup"), 1 }, { TEXT("xa_dayanta"), TEXT("transfer"), 3 }, { TEXT("xa_datangu"), TEXT("dropoff"), 1 } },
				TEXT("灯彩展板"), EShanhaiCargoType::Fragile, 1.00f, 0.0f, 0.0f, 4.2f, 1, 7.8f, 1950, 480, 992.f, 380, TEXT("night"));
			// ---------------- 成都 4 ----------------
			Add(TEXT("feat_cd_panda"), TEXT("熊猫基地 · 文创早班"), TEXT("chengdu"), TEXT(""), TEXT(""),
				{ { TEXT("cd_warehouse"), TEXT("pickup"), 1 }, { TEXT("cd_panda"), TEXT("dropoff"), 1 } },
				TEXT("熊猫文创"), EShanhaiCargoType::Fragile, 1.00f, 0.0f, 0.0f, 3.5f, 1, 6.4f, 1850, 460, 0.f, 0, TEXT("morning"));
			Add(TEXT("feat_cd_hotpot"), TEXT("宽窄巷子 · 蓉城火锅冷链"), TEXT("chengdu"), TEXT(""), TEXT(""),
				{ { TEXT("cd_ranch"), TEXT("pickup"), 1 }, { TEXT("cd_kuanzhai"), TEXT("transfer"), 3 }, { TEXT("cd_jinli"), TEXT("dropoff"), 1 } },
				TEXT("火锅食材"), EShanhaiCargoType::FragileColdChain, 0.35f, 0.85f, 16.0f, 8.2f, 3, 8.8f, 3100, 760, 1116.f, 520, TEXT("night"));
			Add(TEXT("feat_cd_global"), TEXT("环球中心 · 电子集配"), TEXT("chengdu"), TEXT(""), TEXT(""),
				{ { TEXT("cd_warehouse"), TEXT("pickup"), 1 }, { TEXT("cd_chunxi"), TEXT("transfer"), 3 }, { TEXT("cd_global"), TEXT("dropoff"), 1 } },
				TEXT("电子模组"), EShanhaiCargoType::Electronics, 0.90f, 0.0f, 0.0f, 6.4f, 4, 9.6f, 3400, 800, 1215.f, 460, TEXT("dusk"));
			Add(TEXT("feat_cd_caotang"), TEXT("草堂 · 川茶雅集"), TEXT("chengdu"), TEXT(""), TEXT(""),
				{ { TEXT("cd_caotang"), TEXT("pickup"), 1 }, { TEXT("cd_tianfu"), TEXT("transfer"), 3 }, { TEXT("cd_anshun"), TEXT("dropoff"), 1 } },
				TEXT("川茶"), EShanhaiCargoType::TeaLeaf, 0.95f, 0.30f, 17.0f, 4.8f, 2, 8.2f, 2400, 580, 1042.f, 400, TEXT("morning"));
			// ---------------- 城际走廊 2 ----------------
			Add(TEXT("feat_cor_chengyu"), TEXT("成渝冷链 · 双城直达"), TEXT("corridor"), TEXT("chongqing"), TEXT("chengdu"),
				{ { TEXT("cq_ranch"), TEXT("pickup"), 1 }, { TEXT("cd_warehouse"), TEXT("dropoff"), 1 } },
				TEXT("成渝鲜货"), EShanhaiCargoType::ColdChain, 0.0f, 1.00f, 16.0f, 10.5f, 4, 20.0f, 5200, 1200, 2320.f, 700, TEXT("night"));
			Add(TEXT("feat_cor_yushan"), TEXT("渝陕文脉 · 长安文物回运"), TEXT("corridor"), TEXT("chongqing"), TEXT("xian"),
				{ { TEXT("cq_chaotianmen"), TEXT("pickup"), 1 }, { TEXT("cor_yushan_lintong"), TEXT("transfer"), 3 }, { TEXT("xa_yongningmen"), TEXT("dropoff"), 1 } },
				TEXT("文物箱"), EShanhaiCargoType::Ceramic, 1.10f, 0.0f, 0.0f, 6.8f, 6, 24.0f, 6800, 1500, 2770.f, 900, TEXT("dusk"));
		}
		return List;
	}

	const FShanhaiContractDef* FindFeatured(const FString& Id)
	{
		for (const FShanhaiContractDef& D : FeaturedContracts()) { if (D.Id == Id) return &D; }
		return nullptr;
	}

	// ---------------- generation ----------------
	TArray<FMarketOffer> GenerateBaseOffers(const FShanhaiCareer& C, int32 DateKey, int32 Refresh, int32 LevelSnapshot)
	{
		TArray<FMarketOffer> Out;
		TSet<FString> Keys;
		// Balanced, deterministically shuffled city bag -> every 16-offer batch has a guaranteed city mix:
		//   Lv1-2: chongqing 6 / xian 5 / chengdu 5;  Lv3+: chongqing 5 / xian 4 / chengdu 4 / corridor 3.
		TArray<int32> Bag;
		if (LevelSnapshot >= 3) { for (int32 i = 0; i < 5; ++i) Bag.Add(0); for (int32 i = 0; i < 4; ++i) { Bag.Add(1); Bag.Add(2); } for (int32 i = 0; i < 3; ++i) Bag.Add(3); }
		else { for (int32 i = 0; i < 6; ++i) Bag.Add(0); for (int32 i = 0; i < 5; ++i) { Bag.Add(1); Bag.Add(2); } }
		FRng Shuffle(BaseSeedOf(C, DateKey, Refresh) ^ 0xA5A5A5A5u);
		for (int32 i = Bag.Num() - 1; i > 0; --i) { const int32 j = Shuffle.Range(i + 1); Bag.Swap(i, j); }
		for (int32 Slot = 0; Slot < 16; ++Slot)
		{
			const uint32 Seed0 = OfferSeedOf(C, DateKey, Refresh, Slot);
			FMarketOffer O;
			for (int32 Try = 0; Try < 16; ++Try)
			{
				O = MakeDynamic(ShanhaiCareer::MixSeed(Seed0, 0x51u + (uint32)Try * 17u), DateKey, Refresh, Slot, LevelSnapshot, 0, Bag.IsValidIndex(Slot) ? Bag[Slot] : -1);
				const FString Key = DedupeKey(O.Def);
				if (!Keys.Contains(Key)) { Keys.Add(Key); break; }
			}
			Out.Add(O);
		}
		return Out;
	}

	TArray<FMarketOffer> MarketOffers(const FShanhaiCareer& C)
	{
		const int32 DateKey = C.MarketDay > 0 ? C.MarketDay : TodayKey();
		const int32 Refresh = C.MarketRefresh;
		const int32 LevelSnap = C.MarketLevel > 0 ? C.MarketLevel : FMath::Clamp(C.Level, 1, 10);
		const TArray<FMarketOffer> Base = GenerateBaseOffers(C, DateKey, Refresh, LevelSnap);
		TArray<FMarketOffer> Out;
		TSet<FString> Used;
		for (const FMarketOffer& O : Base)
		{
			if (C.MarketRemoved.Contains(O.Def.Id)) continue;
			Out.Add(O);
			Used.Add(DedupeKey(O.Def));
		}
		const uint32 BaseSeed = BaseSeedOf(C, DateKey, Refresh);
		const int32 Churn = FMath::Clamp(C.MarketChurn, 0, 15);
		for (int32 c = 1; c <= Churn; ++c)
		{
			const uint32 S0 = ShanhaiCareer::MixSeed(BaseSeed, 0xC0FFEEu + (uint32)c * 7919u);
			FMarketOffer O;
			for (int32 Try = 0; Try < 16; ++Try)
			{
				O = MakeDynamic(ShanhaiCareer::MixSeed(S0, 0x77u + (uint32)Try * 29u), DateKey, Refresh, 16 + c - 1, LevelSnap, c);
				if (!Used.Contains(DedupeKey(O.Def))) { Used.Add(DedupeKey(O.Def)); break; }
			}
			O.bReplacement = true; O.Churn = c; O.Slot = 16 + c - 1;
			if (!C.MarketRemoved.Contains(O.Def.Id)) Out.Add(O);
		}
		return Out;
	}

	const FShanhaiContractDef* DailyDef(int32 DateKey, int32 Index, FShanhaiContractDef& Out)
	{
		if (Index < 0 || Index > 2) return nullptr;
		Out = MakeDaily(DateKey, Index).Def;
		return &Out;
	}

	TArray<FMarketOffer> DailyOffers(const FShanhaiCareer& C, int32 DateKey)
	{
		TArray<FMarketOffer> Out;
		for (int32 i = 0; i < 3; ++i) Out.Add(MakeDaily(DateKey, i));
		return Out;
	}

	bool IsDynamicOfferId(const FString& Id) { return Id.StartsWith(TEXT("dyn_")) || Id.StartsWith(TEXT("dynr_")); }
	bool IsDailyOfferId(const FString& Id) { return Id.StartsWith(TEXT("daily_")); }

	int32 DailyDateOf(const FString& Id)
	{
		// daily_<YYYYMMDD>_<idx>
		FString A, B;
		if (!Id.Split(TEXT("_"), &A, &B)) return 0;
		FString DateStr, IdxStr;
		if (!B.Split(TEXT("_"), &DateStr, &IdxStr)) return 0;
		return FCString::Atoi(*DateStr);
	}

	TArray<FMarketOffer> FilterOffers(const TArray<FMarketOffer>& Offers, const FMarketFilter& F, const FShanhaiCareer& C)
	{
		TArray<FMarketOffer> Out;
		for (const FMarketOffer& O : Offers)
		{
			if (F.City != TEXT("all") && O.Def.CityId != F.City) continue;
			if (F.CargoType >= 0 && (int32)O.Def.CargoType != F.CargoType) continue;
			if (F.MaxLevelOnly != 0 && !ShanhaiCareer::CanTakeContract(C, O.Def, nullptr)) continue;
			Out.Add(O);
		}
		auto TotalOf = [](const FShanhaiContractDef& D)
		{
			int32 W = 0; for (const FContractStopDef& S : D.Stops) W += FMath::Clamp(S.RewardWeight, 0, 3);
			const int32 StopBonus = D.Stops.Num() >= 2 ? FMath::RoundToInt(0.03f * (float)D.BaseReward * (float)W) : 0;
			return D.BaseReward + D.CleanBonus + D.BonusReward + (D.bLongHaul ? FMath::RoundToInt(0.10f * (float)D.BaseReward) : 0) + StopBonus;
		};
		const int32 Sort = F.Sort;
		Out.Sort([Sort, &TotalOf](const FMarketOffer& A, const FMarketOffer& B)
		{
			if (Sort == 1) { const int32 TA = TotalOf(A.Def), TB = TotalOf(B.Def); if (TA != TB) return TA > TB; }
			else if (Sort == 2) { if (A.Def.DistanceKm != B.Def.DistanceKm) return A.Def.DistanceKm < B.Def.DistanceKm; }
			else if (Sort == 3) { if (A.Def.MinLevel != B.Def.MinLevel) return A.Def.MinLevel < B.Def.MinLevel; if (A.Def.BaseReward != B.Def.BaseReward) return A.Def.BaseReward > B.Def.BaseReward; }
			else
			{
				if (A.Urgency != B.Urgency) return A.Urgency > B.Urgency;
				if (A.Def.MinLevel != B.Def.MinLevel) return A.Def.MinLevel < B.Def.MinLevel;
				if (A.Def.BaseReward != B.Def.BaseReward) return A.Def.BaseReward > B.Def.BaseReward;
			}
			return A.Def.Id < B.Def.Id;
		});
		return Out;
	}

	bool ResolveContract(const FShanhaiCareer& C, const FString& Id, FShanhaiContractDef& Out)
	{
		if (const FShanhaiContractDef* F = FindFeatured(Id)) { Out = *F; return true; }
		if (IsDailyOfferId(Id))
		{
			const int32 D = DailyDateOf(Id);
			const int32 Idx = FCString::Atoi(*Id.Right(1));
			if (D > 0 && DailyDef(D, Idx, Out)) return true;
		}
		if (IsDynamicOfferId(Id))
		{
			for (const FMarketOffer& O : MarketOffers(C)) { if (O.Def.Id == Id) { Out = O.Def; return true; } }
		}
		if (const FShanhaiContractDef* L = ShanhaiCareer::FindContract(Id)) { Out = *L; return true; }
		return false;
	}

	// ---------------- refresh state machine ----------------
	void FullRefresh(FShanhaiCareer& C, int64 NowUtc)
	{
		const int32 Today = TodayKey();
		if (C.MarketDay != Today) C.MarketDay = Today;
		C.MarketRefresh = C.MarketRefresh + 1;
		C.MarketChurn = 0;
		C.MarketRemoved.Reset();
		C.MarketLevel = FMath::Clamp(C.Level, 1, 10);
		C.MarketLastRefreshUtc = NowUtc > 0 ? NowUtc : FDateTime::UtcNow().ToUnixTimestamp();
	}

	void EnsureFresh(FShanhaiCareer& C, int64 NowUtc)
	{
		const int64 Now = NowUtc > 0 ? NowUtc : FDateTime::UtcNow().ToUnixTimestamp();
		const int32 Today = TodayKey();
		if (C.DailyDay != Today)
		{
			if (C.DailyLastCompleteDay > 0 && C.DailyLastCompleteDay != YesterdayOf(Today)) C.DailyStreak = 0;
			C.DailyDay = Today;
			C.DailySeed = Today;
			C.DailyDone.Reset();
		}
		if (C.MarketDay != Today)
		{
			C.MarketDay = Today;
			FullRefresh(C, Now);
			return;
		}
		if (C.MarketLastRefreshUtc <= 0)
		{
			C.MarketLevel = FMath::Clamp(C.Level, 1, 10);
			C.MarketLastRefreshUtc = Now;
			return;
		}
		if (Now - C.MarketLastRefreshUtc >= (int64)MarketIntervalSec()) FullRefresh(C, Now);
	}

	bool OnEnterGarage(FShanhaiCareer& C, int64 NowUtc)
	{
		const int64 Now = NowUtc > 0 ? NowUtc : FDateTime::UtcNow().ToUnixTimestamp();
		const int32 Before = C.MarketRefresh;
		EnsureFresh(C, Now);
		if (Now - C.MarketLastRefreshUtc >= (int64)GarageRefreshMinSec()) FullRefresh(C, Now);
		return C.MarketRefresh != Before;
	}

	bool OnOfferCompleted(FShanhaiCareer& C, const FString& OfferId)
	{
		if (!IsDynamicOfferId(OfferId)) return false;
		bool bFound = false;
		for (const FMarketOffer& O : MarketOffers(C)) { if (O.Def.Id == OfferId) { bFound = true; break; } }
		if (!bFound) return false;
		C.MarketRemoved.Add(OfferId);
		C.MarketChurn = C.MarketChurn + 1;
		if (C.MarketChurn > 15) FullRefresh(C, FDateTime::UtcNow().ToUnixTimestamp());
		return true;
	}

	// ---------------- daily challenge progress ----------------
	int32 DailyClearBonusForStreak(int32 Streak)
	{
		return 1200 + 300 * FMath::Clamp(Streak, 0, 5);
	}

	int32 DailyClearBonusPreview(const FShanhaiCareer& C)
	{
		const bool bAllDone = DailyDoneCount(C) >= 3;
		if (bAllDone) return 0;
		// Preview: completing today (if yesterday was complete -> next streak, else 1)
		const int32 Today = TodayKey();
		const int32 NextStreak = (C.DailyLastCompleteDay == YesterdayOf(Today)) ? FMath::Min(C.DailyStreak + 1, 99) : 1;
		return DailyClearBonusForStreak(NextStreak);
	}

	int32 DailyDoneCount(const FShanhaiCareer& C)
	{
		const int32 Today = TodayKey();
		if (C.DailyDay != Today) return 0;
		int32 N = 0;
		for (const FString& E : C.DailyDone) { if (E.StartsWith(FString::Printf(TEXT("daily_%d_"), Today))) N++; }
		return N;
	}

	bool IsDailyDone(const FShanhaiCareer& C, const FString& OfferId)
	{
		for (const FString& E : C.DailyDone)
		{
			FString Id, Stars;
			if (E.Split(TEXT("|"), &Id, &Stars) && Id == OfferId) return true;
		}
		return false;
	}

	FDailyDoneResult CompleteDaily(FShanhaiCareer& C, const FString& OfferId, int32 Stars)
	{
		FDailyDoneResult R;
		const int32 Today = TodayKey();
		if (C.DailyDay != Today) return R; // only today's daily offers count
		if (!IsDailyOfferId(OfferId)) return R;
		if (DailyDateOf(OfferId) != Today) return R;
		R.DoneCount = DailyDoneCount(C);
		if (IsDailyDone(C, OfferId)) { R.Streak = C.DailyStreak; return R; }
		const bool bFirstToday = (R.DoneCount == 0);
		C.DailyDone.Add(FString::Printf(TEXT("%s|%d"), *OfferId, FMath::Clamp(Stars, 0, 3)));
		R.bWasNew = true;
		if (bFirstToday) C.DailyDoneDays = C.DailyDoneDays + 1;
		R.DoneCount = DailyDoneCount(C);
		if (R.DoneCount >= 3)
		{
			R.bAllDoneNow = true;
			C.DailyAllDone = C.DailyAllDone + 1;
			if (C.DailyLastCompleteDay == YesterdayOf(Today) && C.DailyLastCompleteDay > 0) C.DailyStreak = C.DailyStreak + 1;
			else C.DailyStreak = 1;
			C.DailyLastCompleteDay = Today;
			C.DailyBestStreak = FMath::Max(C.DailyBestStreak, C.DailyStreak);
			R.ClearBonus = DailyClearBonusForStreak(C.DailyStreak);
		}
		R.Streak = C.DailyStreak;
		return R;
	}
}
