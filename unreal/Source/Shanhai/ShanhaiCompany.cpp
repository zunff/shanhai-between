// Copyright (c) 2026 Shanhai Between. All Rights Reserved.
// M5 联运公司 2.0 数据/模拟核心实现（纯数据层，无 UI/World 依赖）。
#include "ShanhaiCompany.h"
#include "ShanhaiMarket.h"
#include "ShanhaiExplore.h"
#include "Misc/DateTime.h"
#include "Algo/Sort.h"

namespace
{
	// ---------------- deterministic RNG (xorshift32) ----------------
	struct FRng
	{
		uint32 S;
		explicit FRng(uint32 Seed) : S(Seed ? Seed : 0x6D2B79F5u) {}
		uint32 Next() { S ^= S << 13; S ^= S >> 17; S ^= S << 5; return S; }
		int32 Range(int32 N) { return N <= 0 ? 0 : (int32)(Next() % (uint32)N); }
		float Unit() { return (float)(Next() & 0xFFFFFFu) / 16777216.f; }
	};

	uint32 HashStr(const FString& S)
	{
		uint32 H = 2166136261u;
		for (int32 i = 0; i < S.Len(); ++i) { H ^= (uint32)S[i]; H *= 16777619u; }
		return H;
	}

	FString CityOfPlate(const FString& CityId)
	{
		if (CityId == TEXT("xian")) return TEXT("陕A");
		if (CityId == TEXT("chengdu")) return TEXT("川A");
		return TEXT("渝A");
	}

	bool IsCityId(const FString& S) { return S == TEXT("chongqing") || S == TEXT("xian") || S == TEXT("chengdu"); }

	int32 Round10(int32 V) { return FMath::RoundToInt((float)V / 10.f) * 10; }

	// Rebuild the v4 legacy mirror fields from the v5 fleet state (old UI/scripts keep reading them).
	void SyncFleetMirrors(FShanhaiCareer& C)
	{
		C.OwnedTrucks.Reset();
		for (const FTractorUnit& U : C.TractorUnits) { if (!C.OwnedTrucks.Contains(U.ModelId)) C.OwnedTrucks.Add(U.ModelId); }
		if (C.OwnedTrucks.Num() == 0) C.OwnedTrucks = ShanhaiCareer::Defaults().OwnedTrucks;
		C.Trucks.Reset();
		for (const FString& Id : C.OwnedTrucks) { if (const ShanhaiCareer::FShanhaiTruckDef* T = ShanhaiCareer::FindTruck(Id)) C.Trucks.Add(T->Name); }
		if (C.Trucks.Num() == 0) C.Trucks = ShanhaiCareer::Defaults().Trucks;
		C.HiredDrivers.Reset();
		C.Drivers.Reset();
		C.DriverPosts.Reset();
		for (const FDriverState& D : C.DriverStates)
		{
			if (!D.bHired) continue;
			C.HiredDrivers.Add(D.Id);
			if (const ShanhaiCareer::FShanhaiDriverDef* Def = ShanhaiCareer::FindDriver(D.Id)) C.Drivers.Add(Def->Name);
			C.DriverPosts.Add(FString::Printf(TEXT("%s|%s"), *D.Id, *D.Region));
		}
		// current player tractor -> CurrentTractor/CurrentTruck
		bool bCur = false;
		for (const FTractorUnit& U : C.TractorUnits) { if (U.Uid == C.CurrentTractor && U.bPlayer) { bCur = true; C.CurrentTruck = U.ModelId; break; } }
		if (!bCur)
		{
			// repair: first unbound tractor becomes the player's; otherwise the first unit
			int32 Pick = INDEX_NONE;
			for (int32 i = 0; i < C.TractorUnits.Num(); ++i) { if (C.TractorUnits[i].DriverId.IsEmpty()) { Pick = i; break; } }
			if (Pick == INDEX_NONE && C.TractorUnits.Num() > 0) Pick = 0;
			for (FTractorUnit& U : C.TractorUnits) U.bPlayer = false;
			if (Pick != INDEX_NONE)
			{
				C.TractorUnits[Pick].bPlayer = true;
				C.TractorUnits[Pick].DriverId.Reset();
				C.CurrentTractor = C.TractorUnits[Pick].Uid;
				C.CurrentTruck = C.TractorUnits[Pick].ModelId;
			}
			else { C.CurrentTractor.Reset(); }
		}
		if (!C.CurrentTrailer.IsEmpty() && !ShanhaiCompany::FindTrailer(C, C.CurrentTrailer)) C.CurrentTrailer.Reset();
	}

	FDriverState& EnsureDriverState(FShanhaiCareer& C, const FString& DriverId)
	{
		for (FDriverState& D : C.DriverStates) { if (D.Id == DriverId) return D; }
		FDriverState D;
		D.Id = DriverId;
		if (const ShanhaiCareer::FShanhaiDriverDef* Def = ShanhaiCareer::FindDriver(DriverId))
		{
			D.Safety = Def->SkillSafety; D.Punctual = Def->SkillPunctual; D.Business = Def->SkillBusiness;
			D.Region = Def->HomeRegion;
		}
		C.DriverStates.Add(D);
		return C.DriverStates.Last();
	}

	// pick an idle tractor the driver may bind (city region -> same city; corridor -> any city)
	FString FindIdleTractorFor(FShanhaiCareer& C, const FString& Region, const FString& PreferCity)
	{
		FString Best;
		for (const FTractorUnit& U : C.TractorUnits)
		{
			if (U.bPlayer || !U.DriverId.IsEmpty()) continue;
			if (IsCityId(Region) && U.CityId != Region) continue;
			if (Best.IsEmpty()) Best = U.Uid;
			if (!PreferCity.IsEmpty() && U.CityId == PreferCity) return U.Uid;
		}
		return Best;
	}

	FString FindIdleTrailerFor(FShanhaiCareer& C, const FString& PreferCity)
	{
		FString Any;
		for (const FTrailerUnit& U : C.TrailerUnits)
		{
			if (U.Uid == C.CurrentTrailer || !U.DriverId.IsEmpty()) continue;
			if (Any.IsEmpty()) Any = U.Uid;
			if (!PreferCity.IsEmpty() && U.CityId == PreferCity) return U.Uid;
		}
		return Any;
	}

	void UnbindDriverTractor(FShanhaiCareer& C, FDriverState& D)
	{
		if (FTractorUnit* T = ShanhaiCompany::FindTractorMutable(C, D.TractorUid)) { if (T->DriverId == D.Id) T->DriverId.Reset(); }
		D.TractorUid.Reset();
	}

	void UnbindDriverTrailer(FShanhaiCareer& C, FDriverState& D)
	{
		if (FTrailerUnit* T = ShanhaiCompany::FindTrailerMutable(C, D.TrailerUid)) { if (T->DriverId == D.Id) T->DriverId.Reset(); }
		D.TrailerUid.Reset();
	}

	// region of the first owned garage (for legacy/new defaults)
	FString FirstOwnedCity(const FShanhaiCareer& C)
	{
		for (const FString& E : C.GaragesV4)
		{
			FString City, Lv;
			if (E.Split(TEXT("|"), &City, &Lv) && IsCityId(City)) return City;
		}
		return TEXT("chongqing");
	}

	const TCHAR* RegionLabel(const FString& Region)
	{
		if (Region == TEXT("xian")) return TEXT("西安");
		if (Region == TEXT("chengdu")) return TEXT("成都");
		if (Region == TEXT("corridor")) return TEXT("走廊");
		return TEXT("重庆");
	}
}

namespace ShanhaiCompany
{
	// =================================================================================================================
	//  游戏时钟
	// =================================================================================================================
	void AdvanceClock(FShanhaiCareer& C, float RealSeconds)
	{
		if (RealSeconds <= 0.f) return;
		C.PlayMillis += (int64)FMath::RoundToDouble((double)RealSeconds * 1000.0);
		// 1 real second = 12 game seconds = 0.2 game minutes; accumulate in 1/1000 game-minute units.
		C.ClockRemainder += FMath::RoundToInt((double)RealSeconds * (12.0 / 60.0) * 1000.0); // 1 real s = 0.2 game min = 200 thousandths
		if (C.ClockRemainder >= 1000)
		{
			C.GameMinutes += C.ClockRemainder / 1000;
			C.ClockRemainder %= 1000;
		}
	}

	void AdvanceGameMinutes(FShanhaiCareer& C, int64 Minutes)
	{
		if (Minutes <= 0) return;
		C.GameMinutes += Minutes;
		ProcessArrivals(C);
		EnsureOrders(C);
		DispatchAllIdle(C);
	}

	int32 GameDayOf(int64 GameMinutes) { return (int32)(FMath::Max<int64>(0, GameMinutes) / 1440); }

	int32 GameDateKey(const FShanhaiCareer& C)
	{
		int32 Y = C.GameStartDate / 10000, M = (C.GameStartDate / 100) % 100, D = C.GameStartDate % 100;
		if (Y < 2000 || M < 1 || M > 12 || D < 1 || D > 31) { Y = 2026; M = 12; D = 22; }
		const FDateTime Base(Y, M, D);
		const FDateTime Now = Base + FTimespan::FromDays((int64)GameDayOf(C.GameMinutes));
		return Now.GetYear() * 10000 + Now.GetMonth() * 100 + Now.GetDay();
	}

	int32 GameClockMinuteOfDay(const FShanhaiCareer& C) { return (int32)(FMath::Max<int64>(0, C.GameMinutes) % 1440); }

	FString GameTimeLabel(const FShanhaiCareer& C)
	{
		const int32 Min = GameClockMinuteOfDay(C);
		return FString::Printf(TEXT("第 %d 天 %02d:%02d"), GameDayOf(C.GameMinutes) + 1, Min / 60, Min % 60);
	}

	FString GameDateLabel(const FShanhaiCareer& C)
	{
		const int32 K = GameDateKey(C);
		return FString::Printf(TEXT("%d月%d日"), (K / 100) % 100, K % 100);
	}

	FString GameMinutesLabel(int64 Minutes)
	{
		const int64 H = Minutes / 60, M = Minutes % 60;
		if (H > 0) return FString::Printf(TEXT("%lld 小时 %lld 分"), H, M);
		return FString::Printf(TEXT("%lld 分"), M);
	}

	FString PlayTimeLabel(const FShanhaiCareer& C)
	{
		const int64 Sec = C.PlayMillis / 1000;
		return FString::Printf(TEXT("%lld 小时 %lld 分"), Sec / 3600, (Sec % 3600) / 60);
	}

	bool IsNight(const FShanhaiCareer& C) { const int32 H = GameClockMinuteOfDay(C) / 60; return H < 6 || H >= 19; }

	// =================================================================================================================
	//  静态目录 / 挂车
	// =================================================================================================================
	const TArray<FShanhaiTrailerDef>& TrailerCatalog()
	{
		static TArray<FShanhaiTrailerDef> T;
		if (T.Num() == 0)
		{
			auto Add = [](const TCHAR* Id, const TCHAR* Name, const TCHAR* Desc, EShanhaiTrailerType Type, int32 Price, float LoadBonus)
			{
				FShanhaiTrailerDef D; D.TypeId = Id; D.Name = Name; D.Desc = Desc; D.Type = Type; D.Price = Price; D.LoadBonusT = LoadBonus; D.ResalePct = 60; T.Add(D);
			};
			Add(TEXT("box"), TEXT("厢式挂车"), TEXT("普货 / 快递 / 家电 / 易碎件 · 新档自带 1 辆旧厢式挂车"), EShanhaiTrailerType::Box, 6000, 2.0f);
			Add(TEXT("reefer"), TEXT("冷藏挂车"), TEXT("冷链 / 医药 / 鲜花 / 时令水果 · 带冷机"), EShanhaiTrailerType::Reefer, 9500, 1.5f);
			Add(TEXT("flatbed"), TEXT("平板挂车"), TEXT("钢材卷板 / 水泥预制件 / 玻璃幕墙 / 家具 · 重载"), EShanhaiTrailerType::Flatbed, 11000, 5.0f);
		}
		return T;
	}

	const FShanhaiTrailerDef* FindTrailerDef(const FString& TypeId)
	{
		for (const FShanhaiTrailerDef& D : TrailerCatalog()) { if (D.TypeId == TypeId) return &D; }
		return nullptr;
	}

	const TCHAR* TrailerTypeName(int32 Type)
	{
		switch (Type) { case 0: return TEXT("厢式"); case 1: return TEXT("冷藏"); case 2: return TEXT("平板"); default: return TEXT("未挂"); }
	}
	const TCHAR* TrailerTypeId(int32 Type)
	{
		switch (Type) { case 0: return TEXT("box"); case 1: return TEXT("reefer"); case 2: return TEXT("flatbed"); default: return TEXT(""); }
	}
	int32 TrailerTypeIndex(const FString& TypeId)
	{
		if (TypeId == TEXT("box")) return 0;
		if (TypeId == TEXT("reefer")) return 1;
		if (TypeId == TEXT("flatbed")) return 2;
		return -1;
	}

	FString TrailerTypeMaskLabel(int32 Mask)
	{
		TArray<FString> Parts;
		if (Mask & TrailerMaskBox) Parts.Add(TEXT("厢式"));
		if (Mask & TrailerMaskReefer) Parts.Add(TEXT("冷藏"));
		if (Mask & TrailerMaskFlatbed) Parts.Add(TEXT("平板"));
		if (Parts.Num() == 0) return TEXT("通用");
		return FString::Join(Parts, TEXT(" / "));
	}

	int32 CargoTrailerMask(EShanhaiCargoType Type)
	{
		switch (Type)
		{
		case EShanhaiCargoType::General: return TrailerMaskBox | TrailerMaskFlatbed;
		case EShanhaiCargoType::Fragile: return TrailerMaskBox;
		case EShanhaiCargoType::ColdChain: return TrailerMaskReefer;
		case EShanhaiCargoType::FragileColdChain: return TrailerMaskReefer;
		case EShanhaiCargoType::Ceramic: return TrailerMaskBox;
		case EShanhaiCargoType::HighValue: return TrailerMaskBox | TrailerMaskReefer;
		case EShanhaiCargoType::Pharma: return TrailerMaskReefer;
		case EShanhaiCargoType::FreshFlower: return TrailerMaskReefer;
		case EShanhaiCargoType::Furniture: return TrailerMaskFlatbed;
		case EShanhaiCargoType::TeaLeaf: return TrailerMaskBox;
		case EShanhaiCargoType::Seafood: return TrailerMaskReefer;
		case EShanhaiCargoType::Electronics: return TrailerMaskBox;
		case EShanhaiCargoType::SteelCoil: return TrailerMaskFlatbed;
		case EShanhaiCargoType::CementPrecast: return TrailerMaskFlatbed;
		case EShanhaiCargoType::GlassCurtain: return TrailerMaskFlatbed;
		case EShanhaiCargoType::ExpressParcel: return TrailerMaskBox | TrailerMaskFlatbed;
		case EShanhaiCargoType::HomeAppliance: return TrailerMaskBox | TrailerMaskFlatbed;
		case EShanhaiCargoType::SeasonalFruit: return TrailerMaskReefer;
		default: return 0;
		}
	}

	FString CargoTrailerLabel(EShanhaiCargoType Type) { return TrailerTypeMaskLabel(CargoTrailerMask(Type)); }
	bool CargoNeedsTrailer(EShanhaiCargoType Type) { return CargoTrailerMask(Type) != 0; }

	bool CargoAllowedByTrailer(EShanhaiCargoType Type, int32 TrailerTypeIndex)
	{
		const int32 Mask = CargoTrailerMask(Type);
		if (Mask == 0) return true;
		if (TrailerTypeIndex < 0 || TrailerTypeIndex > 2) return false;
		return (Mask & (1 << TrailerTypeIndex)) != 0;
	}

	int32 CargoHauledCount(const FShanhaiCareer& C, int32 CargoType)
	{
		return (CargoType >= 0 && CargoType < C.CargoHauled.Num()) ? C.CargoHauled[CargoType] : 0;
	}

	// =================================================================================================================
	//  车库容量 / 查询
	// =================================================================================================================
	int32 TractorSlots(const FShanhaiCareer& C)
	{
		int32 N = 0;
		for (const FString& E : C.GaragesV4) { FString City, Lv; if (E.Split(TEXT("|"), &City, &Lv)) N += FMath::Clamp(FCString::Atoi(*Lv), 1, 3); }
		return N;
	}
	int32 DriverSlots(const FShanhaiCareer& C) { return TractorSlots(C); }
	int32 TractorCount(const FShanhaiCareer& C) { return C.TractorUnits.Num(); }

	int32 TractorCountInCity(const FShanhaiCareer& C, const FString& CityId)
	{
		const FString N = ShanhaiExplore::NormalizeCity(CityId);
		int32 N2 = 0;
		for (const FTractorUnit& U : C.TractorUnits) { if (U.CityId == N) N2++; }
		return N2;
	}
	int32 TrailerCountInCity(const FShanhaiCareer& C, const FString& CityId)
	{
		const FString N = ShanhaiExplore::NormalizeCity(CityId);
		int32 N2 = 0;
		for (const FTrailerUnit& U : C.TrailerUnits) { if (U.CityId == N) N2++; }
		return N2;
	}
	int32 HiredDriverCount(const FShanhaiCareer& C)
	{
		int32 N = 0;
		for (const FDriverState& D : C.DriverStates) { if (D.bHired) N++; }
		return N;
	}

	int32 IdleTractorCount(const FShanhaiCareer& C, const FString& CityId)
	{
		int32 N = 0;
		for (const FTractorUnit& U : C.TractorUnits) { if (!U.bPlayer && U.DriverId.IsEmpty() && (CityId.IsEmpty() || U.CityId == CityId)) N++; }
		return N;
	}
	int32 IdleTrailerCount(const FShanhaiCareer& C, const FString& TypeId)
	{
		int32 N = 0;
		for (const FTrailerUnit& U : C.TrailerUnits) { if (U.Uid != C.CurrentTrailer && U.DriverId.IsEmpty() && (TypeId.IsEmpty() || U.TypeId == TypeId)) N++; }
		return N;
	}

	int32 TractorIndex(const FShanhaiCareer& C, const FString& Uid) { return C.TractorUnits.IndexOfByPredicate([&Uid](const FTractorUnit& U) { return U.Uid == Uid; }); }
	int32 TrailerIndex(const FShanhaiCareer& C, const FString& Uid) { return C.TrailerUnits.IndexOfByPredicate([&Uid](const FTrailerUnit& U) { return U.Uid == Uid; }); }
	int32 DriverStateIndex(const FShanhaiCareer& C, const FString& DriverId) { return C.DriverStates.IndexOfByPredicate([&DriverId](const FDriverState& D) { return D.Id == DriverId; }); }

	const FTractorUnit* FindTractor(const FShanhaiCareer& C, const FString& Uid) { const int32 I = TractorIndex(C, Uid); return I == INDEX_NONE ? nullptr : &C.TractorUnits[I]; }
	const FTrailerUnit* FindTrailer(const FShanhaiCareer& C, const FString& Uid) { const int32 I = TrailerIndex(C, Uid); return I == INDEX_NONE ? nullptr : &C.TrailerUnits[I]; }
	FTractorUnit* FindTractorMutable(FShanhaiCareer& C, const FString& Uid) { const int32 I = TractorIndex(C, Uid); return I == INDEX_NONE ? nullptr : &C.TractorUnits[I]; }
	FTrailerUnit* FindTrailerMutable(FShanhaiCareer& C, const FString& Uid) { const int32 I = TrailerIndex(C, Uid); return I == INDEX_NONE ? nullptr : &C.TrailerUnits[I]; }
	FDriverState* FindDriverState(FShanhaiCareer& C, const FString& DriverId) { const int32 I = DriverStateIndex(C, DriverId); return I == INDEX_NONE ? nullptr : &C.DriverStates[I]; }
	const FDriverState* FindDriverState(const FShanhaiCareer& C, const FString& DriverId) { const int32 I = DriverStateIndex(C, DriverId); return I == INDEX_NONE ? nullptr : &C.DriverStates[I]; }

	FString CurrentTractorUid(const FShanhaiCareer& C)
	{
		if (FindTractor(C, C.CurrentTractor)) return C.CurrentTractor;
		for (const FTractorUnit& U : C.TractorUnits) { if (U.bPlayer) return U.Uid; }
		return C.TractorUnits.Num() > 0 ? C.TractorUnits[0].Uid : FString();
	}

	FString CurrentTrailerUid(const FShanhaiCareer& C) { return FindTrailer(C, C.CurrentTrailer) ? C.CurrentTrailer : FString(); }

	int32 CurrentTrailerType(const FShanhaiCareer& C)
	{
		const FTrailerUnit* T = FindTrailer(C, C.CurrentTrailer);
		return T ? TrailerTypeIndex(T->TypeId) : -1;
	}

	float EffectiveLoadT(const FShanhaiCareer& C)
	{
		float Load = ShanhaiCareer::CurrentTruck(C).LoadT;
		if (const FTrailerUnit* T = FindTrailer(C, C.CurrentTrailer))
		{
			if (const FShanhaiTrailerDef* Def = FindTrailerDef(T->TypeId)) Load += Def->LoadBonusT;
		}
		return Load;
	}

	int32 TrailerMaskOfCurrent(const FShanhaiCareer& C)
	{
		const int32 T = CurrentTrailerType(C);
		return (T >= 0 && T <= 2) ? (1 << T) : 0;
	}

	// =================================================================================================================
	//  车头 / 挂车 买卖
	// =================================================================================================================
	int32 TractorResaleValue(const FTractorUnit& U)
	{
		const ShanhaiCareer::FShanhaiTruckDef* T = ShanhaiCareer::FindTruck(U.ModelId);
		const int32 Price = T ? FMath::Max(T->Price, 12000) : 12000;
		float Pct = 0.60f - 0.00002f * FMath::Max(0.f, U.OdometerKm);
		Pct = FMath::Clamp(Pct, 0.30f, 0.60f);
		if (U.bUsed) Pct -= 0.05f;
		return FMath::RoundToInt((float)Price * Pct);
	}

	int32 TrailerResaleValue(const FTrailerUnit& U)
	{
		const FShanhaiTrailerDef* D = FindTrailerDef(U.TypeId);
		const int32 Price = D ? D->Price : 6000;
		float Pct = 0.60f - 0.00002f * FMath::Max(0.f, U.OdometerKm);
		Pct = FMath::Clamp(Pct, 0.30f, 0.60f);
		if (U.bLegacy) Pct = 0.50f;
		return FMath::RoundToInt((float)Price * Pct);
	}

	FString NextPlate(FShanhaiCareer& C, bool bTrailer)
	{
		// sequence based on existing count + total bought so plates stay unique even after sales
		int32 N = (bTrailer ? C.TrailerUnits.Num() + C.TrailersBought : C.TractorUnits.Num() + C.TractorsBought) + 1;
		for (int32 Try = 0; Try < 100; ++Try, ++N)
		{
			const FString Plate = FString::Printf(TEXT("渝A·%s%03d"), bTrailer ? TEXT("T") : TEXT("H"), N);
			bool bDup = false;
			if (bTrailer) { for (const FTrailerUnit& U : C.TrailerUnits) if (U.Plate == Plate) { bDup = true; break; } }
			else { for (const FTractorUnit& U : C.TractorUnits) if (U.Plate == Plate) { bDup = true; break; } }
			if (!bDup) return Plate;
		}
		return FString::Printf(TEXT("渝A·X%03d"), N);
	}

	ShanhaiCareer::FBusinessResult BuyTractor(FShanhaiCareer& C, const FString& ModelId, const FString& CityId, bool bMakeCurrent)
	{
		ShanhaiCareer::FBusinessResult R;
		const ShanhaiCareer::FShanhaiTruckDef* T = ShanhaiCareer::FindTruck(ModelId);
		if (!T) { R.Msg = TEXT("未知车头车型"); return R; }
		const FString City = ShanhaiExplore::NormalizeCity(CityId);
		if (!IsCityId(City)) { R.Msg = TEXT("未知归属城市"); return R; }
		const int32 Lv = ShanhaiCareer::GarageLevel(C, City);
		if (Lv <= 0) { R.Msg = FString::Printf(TEXT("尚未拥有%s车库"), *ShanhaiExplore::CityName(City)); return R; }
		if (C.Level < T->MinLevel) { R.Msg = FString::Printf(TEXT("需要公司等级 Lv.%d"), T->MinLevel); return R; }
		if (TractorCountInCity(C, City) >= Lv) { R.Msg = FString::Printf(TEXT("%s车库车位已满（%d/%d）· 升级车库或在他城购买"), *ShanhaiExplore::CityName(City), TractorCountInCity(C, City), Lv); return R; }
		if (C.Money < T->Price) { R.Msg = FString::Printf(TEXT("资金不足 · 还差 ¥%d"), T->Price - C.Money); return R; }
		C.Money -= T->Price;
		FTractorUnit U;
		U.Uid = FString::Printf(TEXT("tr_%d"), C.TractorUnits.Num() + C.TractorsBought + 1);
		for (int32 i = 2; FindTractor(C, U.Uid) && i < 200; ++i) U.Uid = FString::Printf(TEXT("tr_%d_%d"), C.TractorUnits.Num() + C.TractorsBought + 1, i);
		U.ModelId = ModelId;
		U.Plate = NextPlate(C, false);
		U.CityId = City;
		U.BoughtPrice = T->Price;
		U.BoughtGameMin = C.GameMinutes;
		U.bPlayer = bMakeCurrent;
		if (bMakeCurrent)
		{
			for (FTractorUnit& X : C.TractorUnits) X.bPlayer = false;
			C.CurrentTractor = U.Uid;
			C.CurrentTruck = ModelId;
		}
		C.TractorUnits.Add(U);
		C.TractorsBought++;
		AddLedger(C, TEXT("购车"), FString::Printf(TEXT("购入 %s · %s · %s"), *T->Name, *CityOfPlate(City), *U.Plate), -T->Price, U.Uid, 0, T->Price);
		SyncFleetMirrors(C);
		R.bOk = true; R.Cost = T->Price;
		R.Msg = FString::Printf(TEXT("已购入 %s · %s · %s"), *T->Name, *U.Plate, *ShanhaiExplore::CityName(City));
		R.NewAchievements = ShanhaiCareer::EvaluateMeta(C);
		return R;
	}

	ShanhaiCareer::FBusinessResult SellTractor(FShanhaiCareer& C, const FString& Uid)
	{
		ShanhaiCareer::FBusinessResult R;
		const int32 I = TractorIndex(C, Uid);
		if (I == INDEX_NONE) { R.Msg = TEXT("未找到该车头"); return R; }
		FTractorUnit U = C.TractorUnits[I];
		if (!U.DriverId.IsEmpty())
		{
			if (FDriverState* D = FindDriverState(C, U.DriverId)) UnbindDriverTractor(C, *D);
		}
		if (U.bPlayer)
		{
			int32 Alt = INDEX_NONE;
			for (int32 k = 0; k < C.TractorUnits.Num(); ++k) { if (k != I && !C.TractorUnits[k].bPlayer && C.TractorUnits[k].DriverId.IsEmpty()) { Alt = k; break; } }
			if (Alt == INDEX_NONE) { R.Msg = TEXT("至少保留一辆玩家座驾（请先解绑一辆司机车头）"); return R; }
			for (FTractorUnit& X : C.TractorUnits) X.bPlayer = false;
			C.TractorUnits[Alt].bPlayer = true;
			C.CurrentTractor = C.TractorUnits[Alt].Uid;
			C.CurrentTruck = C.TractorUnits[Alt].ModelId;
		}
		const int32 Value = TractorResaleValue(U);
		C.Money += Value;
		C.TractorUnits.RemoveAt(I);
		AddLedger(C, TEXT("卖车"), FString::Printf(TEXT("出售 %s · %s"), *U.Plate, *ShanhaiCareer::FindTruck(U.ModelId)->Name), Value, U.Uid, Value, 0);
		SyncFleetMirrors(C);
		R.bOk = true; R.Cost = -Value;
		R.Msg = FString::Printf(TEXT("已出售 %s · 回款 ¥%d"), *U.Plate, Value);
		R.NewAchievements = ShanhaiCareer::EvaluateMeta(C);
		return R;
	}

	ShanhaiCareer::FBusinessResult SelectTractor(FShanhaiCareer& C, const FString& Uid)
	{
		ShanhaiCareer::FBusinessResult R;
		const int32 I = TractorIndex(C, Uid);
		if (I == INDEX_NONE) { R.Msg = TEXT("尚未拥有该车头"); return R; }
		if (!C.TractorUnits[I].DriverId.IsEmpty()) { R.Msg = TEXT("该车头已绑定司机，无法切换为玩家座驾"); return R; }
		for (FTractorUnit& X : C.TractorUnits) X.bPlayer = false;
		C.TractorUnits[I].bPlayer = true;
		C.CurrentTractor = Uid;
		C.CurrentTruck = C.TractorUnits[I].ModelId;
		SyncFleetMirrors(C);
		R.bOk = true;
		R.Msg = FString::Printf(TEXT("已切换当前座驾 · %s · %s"), *C.TractorUnits[I].Plate, *ShanhaiCareer::CurrentTruck(C).Name);
		return R;
	}

	ShanhaiCareer::FBusinessResult TransferTractor(FShanhaiCareer& C, const FString& Uid, const FString& CityId)
	{
		ShanhaiCareer::FBusinessResult R;
		const int32 I = TractorIndex(C, Uid);
		if (I == INDEX_NONE) { R.Msg = TEXT("未找到该车头"); return R; }
		const FString City = ShanhaiExplore::NormalizeCity(CityId);
		const int32 Lv = ShanhaiCareer::GarageLevel(C, City);
		if (Lv <= 0) { R.Msg = TEXT("尚未拥有该城车库"); return R; }
		if (C.TractorUnits[I].CityId == City) { R.Msg = TEXT("车头已在该城"); return R; }
		if (!C.TractorUnits[I].DriverId.IsEmpty()) { R.Msg = TEXT("请先解绑司机车头再调拨"); return R; }
		if (TractorCountInCity(C, City) >= Lv) { R.Msg = FString::Printf(TEXT("%s车库车位已满（%d/%d）"), *ShanhaiExplore::CityName(City), TractorCountInCity(C, City), Lv); return R; }
		C.TractorUnits[I].CityId = City;
		R.bOk = true; R.Msg = FString::Printf(TEXT("已调拨 %s → %s"), *C.TractorUnits[I].Plate, *ShanhaiExplore::CityName(City));
		return R;
	}

	ShanhaiCareer::FBusinessResult BuyTrailer(FShanhaiCareer& C, const FString& TypeId, const FString& CityId, bool bMakeCurrent)
	{
		ShanhaiCareer::FBusinessResult R;
		const FShanhaiTrailerDef* Def = FindTrailerDef(TypeId);
		if (!Def) { R.Msg = TEXT("未知挂车型号"); return R; }
		const FString City = ShanhaiExplore::NormalizeCity(CityId);
		if (!IsCityId(City) || ShanhaiCareer::GarageLevel(C, City) <= 0) { R.Msg = TEXT("需先拥有归属城市车库"); return R; }
		if (C.Money < Def->Price) { R.Msg = FString::Printf(TEXT("资金不足 · 还差 ¥%d"), Def->Price - C.Money); return R; }
		C.Money -= Def->Price;
		FTrailerUnit U;
		U.Uid = FString::Printf(TEXT("tl_%d"), C.TrailerUnits.Num() + C.TrailersBought + 1);
		for (int32 i = 2; FindTrailer(C, U.Uid) && i < 200; ++i) U.Uid = FString::Printf(TEXT("tl_%d_%d"), C.TrailerUnits.Num() + C.TrailersBought + 1, i);
		U.TypeId = Def->TypeId;
		U.Plate = NextPlate(C, true);
		U.CityId = City;
		U.BoughtPrice = Def->Price;
		U.BoughtGameMin = C.GameMinutes;
		C.TrailerUnits.Add(U);
		C.TrailersBought++;
		if (bMakeCurrent) C.CurrentTrailer = U.Uid;
		AddLedger(C, TEXT("购挂车"), FString::Printf(TEXT("购入 %s · %s"), *Def->Name, *U.Plate), -Def->Price, U.Uid, 0, Def->Price);
		R.bOk = true; R.Cost = Def->Price;
		R.Msg = FString::Printf(TEXT("已购入 %s · %s%s"), *Def->Name, *U.Plate, bMakeCurrent ? TEXT(" · 已挂上") : TEXT(""));
		R.NewAchievements = ShanhaiCareer::EvaluateMeta(C);
		return R;
	}

	ShanhaiCareer::FBusinessResult SellTrailer(FShanhaiCareer& C, const FString& Uid)
	{
		ShanhaiCareer::FBusinessResult R;
		const int32 I = TrailerIndex(C, Uid);
		if (I == INDEX_NONE) { R.Msg = TEXT("未找到该挂车"); return R; }
		FTrailerUnit U = C.TrailerUnits[I];
		if (!U.DriverId.IsEmpty()) { if (FDriverState* D = FindDriverState(C, U.DriverId)) UnbindDriverTrailer(C, *D); }
		const int32 Value = TrailerResaleValue(U);
		C.Money += Value;
		C.TrailerUnits.RemoveAt(I);
		// NB: Uid may alias the removed element (callers pass C.TrailerUnits[..].Uid) -> compare against the local copy U.Uid.
		if (C.CurrentTrailer == U.Uid)
		{
			C.CurrentTrailer.Reset();
			for (const FTrailerUnit& X : C.TrailerUnits) { if (X.DriverId.IsEmpty()) { C.CurrentTrailer = X.Uid; break; } }
		}
		const FShanhaiTrailerDef* Def = FindTrailerDef(U.TypeId);
		AddLedger(C, TEXT("卖挂车"), FString::Printf(TEXT("出售 %s · %s"), Def ? *Def->Name : *U.TypeId, *U.Plate), Value, U.Uid, Value, 0);
		R.bOk = true; R.Cost = -Value;
		R.Msg = FString::Printf(TEXT("已出售 %s · 回款 ¥%d"), *U.Plate, Value);
		R.NewAchievements = ShanhaiCareer::EvaluateMeta(C);
		return R;
	}

	ShanhaiCareer::FBusinessResult SetCurrentTrailer(FShanhaiCareer& C, const FString& Uid)
	{
		ShanhaiCareer::FBusinessResult R;
		if (Uid.IsEmpty()) { C.CurrentTrailer.Reset(); R.bOk = true; R.Msg = TEXT("已摘挂车 · 仅可接通用货源"); return R; }
		const int32 I = TrailerIndex(C, Uid);
		if (I == INDEX_NONE) { R.Msg = TEXT("未找到该挂车"); return R; }
		if (!C.TrailerUnits[I].DriverId.IsEmpty()) { R.Msg = TEXT("该挂车已配给司机"); return R; }
		C.CurrentTrailer = Uid;
		R.bOk = true;
		const FShanhaiTrailerDef* Def = FindTrailerDef(C.TrailerUnits[I].TypeId);
		R.Msg = FString::Printf(TEXT("已挂上 %s · 可拉 %s"), Def ? *Def->Name : *C.TrailerUnits[I].TypeId, *TrailerTypeMaskLabel(Def ? (1 << (int32)Def->Type) : 0));
		return R;
	}

	ShanhaiCareer::FBusinessResult TransferTrailer(FShanhaiCareer& C, const FString& Uid, const FString& CityId)
	{
		ShanhaiCareer::FBusinessResult R;
		const int32 I = TrailerIndex(C, Uid);
		if (I == INDEX_NONE) { R.Msg = TEXT("未找到该挂车"); return R; }
		const FString City = ShanhaiExplore::NormalizeCity(CityId);
		if (!IsCityId(City) || ShanhaiCareer::GarageLevel(C, City) <= 0) { R.Msg = TEXT("尚未拥有该城车库"); return R; }
		if (C.TrailerUnits[I].CityId == City) { R.Msg = TEXT("挂车已在该城"); return R; }
		if (!C.TrailerUnits[I].DriverId.IsEmpty()) { if (FDriverState* D = FindDriverState(C, C.TrailerUnits[I].DriverId)) UnbindDriverTrailer(C, *D); }
		C.TrailerUnits[I].CityId = City;
		R.bOk = true; R.Msg = FString::Printf(TEXT("已调拨挂车 %s → %s"), *C.TrailerUnits[I].Plate, *ShanhaiExplore::CityName(City));
		return R;
	}

	// =================================================================================================================
	//  公司统一技术升级（旧三项升级迁入新体系）
	// =================================================================================================================
	int32 TechUpgradeCost(int32 Kind, int32 CurrentLevel)
	{
		if (Kind < 0 || Kind > 2 || CurrentLevel < 0 || CurrentLevel >= TechMaxLevel) return 0;
		static const int32 Costs[3] = { 6000, 10000, 16000 };
		return Costs[CurrentLevel];
	}

	const TCHAR* TechUpgradeName(int32 Kind)
	{
		switch (Kind) { case TechPower: return TEXT("动力调校"); case TechFuel: return TEXT("节油系统"); case TechClean: return TEXT("洁净座舱"); default: return TEXT("技术升级"); }
	}

	FString TechUpgradeEffect(int32 Kind, int32 Level)
	{
		switch (Kind)
		{
		case TechPower: return FString::Printf(TEXT("极速 / 加速 +%d%%"), 8 * Level);
		case TechFuel: return FString::Printf(TEXT("油耗 -%d%%"), 10 * Level);
		case TechClean: return FString::Printf(TEXT("完好奖励 +%d%%"), 8 * Level);
		default: return FString();
		}
	}

	ShanhaiCareer::FBusinessResult BuyTechUpgrade(FShanhaiCareer& C, int32 Kind)
	{
		ShanhaiCareer::FBusinessResult R;
		if (Kind < 0 || Kind > 2) { R.Msg = TEXT("未知技术升级"); return R; }
		int32* Lv = Kind == TechPower ? &C.UpPower : (Kind == TechFuel ? &C.UpTank : &C.UpComfort);
		if (*Lv >= TechMaxLevel) { R.Msg = FString::Printf(TEXT("%s 已达最高等级"), TechUpgradeName(Kind)); return R; }
		const int32 Cost = TechUpgradeCost(Kind, *Lv);
		if (C.Money < Cost) { R.Msg = FString::Printf(TEXT("资金不足 · 还差 ¥%d"), Cost - C.Money); return R; }
		C.Money -= Cost;
		(*Lv)++;
		AddLedger(C, TEXT("技术升级"), FString::Printf(TEXT("%s → Lv.%d"), TechUpgradeName(Kind), *Lv), -Cost, FString::Printf(TEXT("tech_%d"), Kind), 0, Cost);
		R.bOk = true; R.Cost = Cost;
		R.Msg = FString::Printf(TEXT("%s 升级至 Lv.%d · %s"), TechUpgradeName(Kind), *Lv, *TechUpgradeEffect(Kind, *Lv));
		R.NewAchievements = ShanhaiCareer::EvaluateMeta(C);
		return R;
	}

	// =================================================================================================================
	//  司机
	// =================================================================================================================
	ShanhaiCareer::FBusinessResult HireDriver(FShanhaiCareer& C, const FString& DriverId, const FString& Region)
	{
		ShanhaiCareer::FBusinessResult R;
		const ShanhaiCareer::FShanhaiDriverDef* Def = ShanhaiCareer::FindDriver(DriverId);
		if (!Def) { R.Msg = TEXT("未知司机"); return R; }
		FDriverState* Existing = FindDriverState(C, DriverId);
		if (Existing && Existing->bHired) { R.Msg = TEXT("已雇佣该司机"); return R; }
		const int32 Slots = DriverSlots(C);
		if (HiredDriverCount(C) >= Slots) { R.Msg = FString::Printf(TEXT("司机位已满（%d/%d）· 升级车库可增加司机位"), HiredDriverCount(C), Slots); return R; }
		if (C.Money < Def->HireCost) { R.Msg = FString::Printf(TEXT("资金不足 · 还差 ¥%d"), Def->HireCost - C.Money); return R; }
		C.Money -= Def->HireCost;
		FDriverState& D = EnsureDriverState(C, DriverId);
		D.bHired = true;
		D.Level = 1; D.XP = 0.f;
		D.Safety = FMath::Clamp(Def->SkillSafety, 0, 5);
		D.Punctual = FMath::Clamp(Def->SkillPunctual, 0, 5);
		D.Business = FMath::Clamp(Def->SkillBusiness, 0, 5);
		D.CargoPref = -1; D.bAcceptOrders = true;
		FString Want = ShanhaiExplore::NormalizeCity(Region);
		if (Want.IsEmpty() || (Want != TEXT("corridor") && ShanhaiCareer::GarageLevel(C, Want) <= 0))
		{
			Want = (ShanhaiCareer::GarageLevel(C, Def->HomeRegion) > 0) ? Def->HomeRegion : FirstOwnedCity(C);
		}
		D.Region = Want;
		D.TractorUid = FindIdleTractorFor(C, D.Region, D.Region);
		if (D.TractorUid.IsEmpty()) D.TractorUid = FindIdleTractorFor(C, D.Region, FString());
		if (FTractorUnit* T = FindTractorMutable(C, D.TractorUid)) T->DriverId = DriverId;
		D.TrailerUid = FindIdleTrailerFor(C, D.Region);
		if (FTrailerUnit* T = FindTrailerMutable(C, D.TrailerUid)) T->DriverId = DriverId;
		AddLedger(C, TEXT("雇司机"), FString::Printf(TEXT("雇佣 %s · %s"), *Def->Name, RegionLabel(D.Region)), -Def->HireCost, DriverId, 0, Def->HireCost);
		SyncFleetMirrors(C);
		R.bOk = true; R.Cost = Def->HireCost;
		R.Msg = FString::Printf(TEXT("已雇佣 %s · %s%s"), *Def->Name, RegionLabel(D.Region), D.TractorUid.IsEmpty() ? TEXT(" · 待配车头") : TEXT(""));
		R.NewAchievements = ShanhaiCareer::EvaluateMeta(C);
		return R;
	}

	ShanhaiCareer::FBusinessResult DismissDriver(FShanhaiCareer& C, const FString& DriverId)
	{
		ShanhaiCareer::FBusinessResult R;
		FDriverState* D = FindDriverState(C, DriverId);
		if (!D || !D->bHired) { R.Msg = TEXT("该司机未雇佣"); return R; }
		if (!D->OrderId.IsEmpty())
		{
			for (FCompanyOrder& O : C.CompanyOrders) { if (O.Id == D->OrderId) { O.Status = 0; O.DriverId.Reset(); break; } }
			D->OrderId.Reset();
		}
		UnbindDriverTractor(C, *D);
		UnbindDriverTrailer(C, *D);
		D->bHired = false;
		SyncFleetMirrors(C);
		R.bOk = true;
		const ShanhaiCareer::FShanhaiDriverDef* Def = ShanhaiCareer::FindDriver(DriverId);
		R.Msg = FString::Printf(TEXT("已解雇 %s"), Def ? *Def->Name : *DriverId);
		R.NewAchievements = ShanhaiCareer::EvaluateMeta(C);
		return R;
	}

	ShanhaiCareer::FBusinessResult AssignDriverRegion(FShanhaiCareer& C, const FString& DriverId, const FString& Region)
	{
		ShanhaiCareer::FBusinessResult R;
		FDriverState* D = FindDriverState(C, DriverId);
		if (!D || !D->bHired) { R.Msg = TEXT("尚未雇佣该司机"); return R; }
		const FString N = ShanhaiExplore::NormalizeCity(Region);
		if (N != TEXT("corridor") && !IsCityId(N)) { R.Msg = TEXT("未知区域（重庆/西安/成都/走廊）"); return R; }
		if (N != TEXT("corridor") && ShanhaiCareer::GarageLevel(C, N) <= 0) { R.Msg = TEXT("尚未拥有该城车库"); return R; }
		D->Region = N;
		// keep a valid tractor for the new region when idle; a driver on the road finishes the current trip first
		if (D->OrderId.IsEmpty())
		{
			FTractorUnit* T = FindTractorMutable(C, D->TractorUid);
			if (!T || T->bPlayer || T->DriverId != DriverId || (IsCityId(N) && T->CityId != N))
			{
				UnbindDriverTractor(C, *D);
				const FString Pick = FindIdleTractorFor(C, N, N);
				if (FTractorUnit* NT = FindTractorMutable(C, Pick)) { D->TractorUid = Pick; NT->DriverId = DriverId; }
			}
		}
		SyncFleetMirrors(C);
		R.bOk = true;
		R.Msg = FString::Printf(TEXT("已改派区域 · %s → %s%s"), *ShanhaiCareer::FindDriver(DriverId)->Name, RegionLabel(N), D->TractorUid.IsEmpty() ? TEXT(" · 待配车头") : TEXT(""));
		return R;
	}

	ShanhaiCareer::FBusinessResult BindDriverTractor(FShanhaiCareer& C, const FString& DriverId, const FString& TractorUid)
	{
		ShanhaiCareer::FBusinessResult R;
		FDriverState* D = FindDriverState(C, DriverId);
		if (!D || !D->bHired) { R.Msg = TEXT("尚未雇佣该司机"); return R; }
		if (!D->OrderId.IsEmpty()) { R.Msg = TEXT("司机在途，到达后再换车"); return R; }
		FTractorUnit* T = FindTractorMutable(C, TractorUid);
		if (!T) { R.Msg = TEXT("未找到该车头"); return R; }
		if (T->bPlayer) { R.Msg = TEXT("玩家当前座驾不可指派"); return R; }
		if (!T->DriverId.IsEmpty() && T->DriverId != DriverId) { R.Msg = TEXT("该车头已绑定其他司机"); return R; }
		if (IsCityId(D->Region) && T->CityId != D->Region) { R.Msg = FString::Printf(TEXT("车头归属%s，与司机区域%s不一致"), *ShanhaiExplore::CityName(T->CityId), RegionLabel(D->Region)); return R; }
		UnbindDriverTractor(C, *D);
		D->TractorUid = TractorUid;
		T->DriverId = DriverId;
		R.bOk = true; R.Msg = FString::Printf(TEXT("已为 %s 绑定车头 %s"), *ShanhaiCareer::FindDriver(DriverId)->Name, *T->Plate);
		return R;
	}

	ShanhaiCareer::FBusinessResult BindDriverTrailer(FShanhaiCareer& C, const FString& DriverId, const FString& TrailerUid)
	{
		ShanhaiCareer::FBusinessResult R;
		FDriverState* D = FindDriverState(C, DriverId);
		if (!D || !D->bHired) { R.Msg = TEXT("尚未雇佣该司机"); return R; }
		if (!D->OrderId.IsEmpty()) { R.Msg = TEXT("司机在途，到达后再换挂车"); return R; }
		if (TrailerUid.IsEmpty())
		{
			UnbindDriverTrailer(C, *D);
			R.bOk = true; R.Msg = FString::Printf(TEXT("%s 已解绑挂车 · 仅可接通用货源"), *ShanhaiCareer::FindDriver(DriverId)->Name);
			return R;
		}
		FTrailerUnit* T = FindTrailerMutable(C, TrailerUid);
		if (!T) { R.Msg = TEXT("未找到该挂车"); return R; }
		if (TrailerUid == C.CurrentTrailer) { R.Msg = TEXT("该挂车是玩家当前挂车"); return R; }
		if (!T->DriverId.IsEmpty() && T->DriverId != DriverId) { R.Msg = TEXT("该挂车已配给其他司机"); return R; }
		UnbindDriverTrailer(C, *D);
		D->TrailerUid = TrailerUid;
		T->DriverId = DriverId;
		const FShanhaiTrailerDef* Def = FindTrailerDef(T->TypeId);
		R.bOk = true; R.Msg = FString::Printf(TEXT("已为 %s 配上 %s · 可接专线货源"), *ShanhaiCareer::FindDriver(DriverId)->Name, Def ? *Def->Name : *T->TypeId);
		return R;
	}

	ShanhaiCareer::FBusinessResult SetDriverCargoPref(FShanhaiCareer& C, const FString& DriverId, int32 CargoPref)
	{
		ShanhaiCareer::FBusinessResult R;
		FDriverState* D = FindDriverState(C, DriverId);
		if (!D || !D->bHired) { R.Msg = TEXT("尚未雇佣该司机"); return R; }
		D->CargoPref = FMath::Clamp(CargoPref, -1, 17);
		R.bOk = true;
		R.Msg = D->CargoPref < 0 ? TEXT("货类偏好 · 不限") : FString::Printf(TEXT("货类偏好 · %s"), *ShanhaiCareer::FindCargoClass((EShanhaiCargoType)D->CargoPref)->Name);
		return R;
	}

	ShanhaiCareer::FBusinessResult SetDriverAcceptOrders(FShanhaiCareer& C, const FString& DriverId, bool bOn)
	{
		ShanhaiCareer::FBusinessResult R;
		FDriverState* D = FindDriverState(C, DriverId);
		if (!D || !D->bHired) { R.Msg = TEXT("尚未雇佣该司机"); return R; }
		D->bAcceptOrders = bOn;
		R.bOk = true; R.Msg = bOn ? TEXT("已开启自动接单") : TEXT("已暂停接单（在途会跑完）");
		return R;
	}

	bool DriverCanDrive(const FShanhaiCareer& C, const FDriverState& D)
	{
		if (!D.bHired) return false;
		const FTractorUnit* T = FindTractor(C, D.TractorUid);
		return T && !T->bPlayer && T->DriverId == D.Id;
	}

	const TCHAR* DriverStatusName(const FShanhaiCareer& C, const FDriverState& D)
	{
		if (!D.bHired) return TEXT("未雇");
		if (!D.OrderId.IsEmpty()) return TEXT("在途");
		if (!DriverCanDrive(C, D)) return TEXT("缺车头");
		if (!D.bAcceptOrders) return TEXT("暂停接单");
		return TEXT("待命");
	}

	const TCHAR* DriverLevelTitle(int32 Level)
	{
		if (Level >= 9) return TEXT("金牌车长");
		if (Level >= 7) return TEXT("资深干线");
		if (Level >= 5) return TEXT("熟练司机");
		if (Level >= 3) return TEXT("成长车手");
		return TEXT("新手上路");
	}

	const TCHAR* DriverSkillSummary(const FDriverState& D)
	{
		static FString Tmp;
		Tmp = FString::Printf(TEXT("安全 %d · 守时 %d · 商务 %d"), D.Safety, D.Punctual, D.Business);
		return *Tmp;
	}

	float DriverDurationFactor(const FShanhaiCareer& C, const FDriverState& D, const FCompanyOrder& O)
	{
		float F = 1.f - 0.06f * (float)FMath::Clamp(D.Punctual, 0, 5);
		if (IsNight(C)) F *= 0.90f;
		const int32 H = GameClockMinuteOfDay(C) / 60;
		if ((H >= 7 && H < 9) || (H >= 17 && H < 19)) F *= 1.12f;
		return FMath::Clamp(F, 0.55f, 1.3f);
	}

	int32 DriverTripDurationMin(const FShanhaiCareer& C, const FDriverState& D, const FCompanyOrder& O)
	{
		const float Base = O.DistanceKm * 5.2f + 22.f; // 20km -> 126min; 30km -> 178min
		return FMath::Clamp(FMath::RoundToInt(Base * DriverDurationFactor(C, D, O)), 45, 360);
	}

	int32 DriverEffectiveFreight(const FDriverState& D, const FCompanyOrder& O)
	{
		return FMath::RoundToInt((float)O.Freight * (1.f + 0.04f * (float)FMath::Clamp(D.Business, 0, 5)));
	}

	int32 DriverWageFor(const FDriverState& D, float DistanceKm)
	{
		const ShanhaiCareer::FShanhaiDriverDef* Def = ShanhaiCareer::FindDriver(D.Id);
		const float Base = Def ? (float)Def->WageBase : 100.f;
		const float PerKm = Def ? (float)Def->WagePerKm : 10.f;
		return FMath::RoundToInt((Base + DistanceKm * PerKm) * (1.f + 0.05f * (float)FMath::Max(0, D.Level - 1)));
	}

	float DriverXpFor(const FCompanyOrder& O, bool bClean) { return 60.f + O.DistanceKm * 2.0f + (bClean ? 20.f : 0.f); }
	float DriverXpNeed(const FDriverState& D) { return 100.f + 40.f * (float)FMath::Max(0, D.Level - 1); }

	void AddDriverXp(FDriverState& D, float Xp)
	{
		D.XP += FMath::Max(0.f, Xp);
		while (D.Level < 10 && D.XP >= DriverXpNeed(D))
		{
			D.XP -= DriverXpNeed(D);
			D.Level++;
			// auto skill point: raise the lowest of 安全/守时/商务 (ties: 安全 -> 守时 -> 商务), cap 5 each
			int32* Pick = &D.Safety;
			if (D.Punctual < *Pick) Pick = &D.Punctual;
			if (D.Business < *Pick) Pick = &D.Business;
			if (*Pick < 5) (*Pick)++;
		}
		if (D.Level >= 10) D.XP = FMath::Min(D.XP, DriverXpNeed(D) - 1.f);
	}

	// =================================================================================================================
	//  公司承运单池
	// =================================================================================================================
	void AddLedger(FShanhaiCareer& C, const TCHAR* Category, const FString& Title, int32 Amount, const FString& RefId, int32 Income, int32 Expense)
	{
		FLedgerEntry E;
		E.Seq = ++C.LedgerSeq;
		E.GameMin = C.GameMinutes;
		E.DateKey = GameDateKey(C);
		E.Category = Category;
		E.Title = Title;
		E.Amount = Amount;
		E.BalanceAfter = C.Money;
		E.Income = Income != 0 ? Income : (Amount > 0 ? Amount : 0);
		E.Expense = Expense != 0 ? Expense : (Amount < 0 ? -Amount : 0);
		E.RefId = RefId;
		C.Ledger.Add(E);
		while (C.Ledger.Num() > 200) C.Ledger.RemoveAt(0);
	}

	const TArray<FLedgerEntry>& Ledger(const FShanhaiCareer& C) { return C.Ledger; }

	int32 LedgerSum(const FShanhaiCareer& C, int32 Count)
	{
		int32 Sum = 0;
		const int32 Start = Count > 0 ? FMath::Max(0, C.Ledger.Num() - Count) : 0;
		for (int32 i = Start; i < C.Ledger.Num(); ++i) Sum += C.Ledger[i].Amount;
		return Sum;
	}
	int32 LedgerIncome(const FShanhaiCareer& C) { int32 S = 0; for (const FLedgerEntry& E : C.Ledger) S += E.Income; return S; }
	int32 LedgerExpense(const FShanhaiCareer& C) { int32 S = 0; for (const FLedgerEntry& E : C.Ledger) S += E.Expense; return S; }

	FString LedgerCategoryTotals(const FShanhaiCareer& C)
	{
		TMap<FString, int32> Totals;
		for (const FLedgerEntry& E : C.Ledger) Totals.FindOrAdd(E.Category) += E.Amount;
		TArray<FString> Keys; Totals.GetKeys(Keys); Keys.Sort();
		TArray<FString> Parts;
		for (const FString& K : Keys) Parts.Add(FString::Printf(TEXT("%s=%d"), *K, Totals[K]));
		return FString::Join(Parts, TEXT(", "));
	}

	TArray<FCompanyOrder>& Orders(FShanhaiCareer& C) { return C.CompanyOrders; }
	const TArray<FCompanyOrder>& Orders(const FShanhaiCareer& C) { return C.CompanyOrders; }

	const FCompanyOrder* FindOrder(const FShanhaiCareer& C, const FString& Id)
	{
		for (const FCompanyOrder& O : C.CompanyOrders) { if (O.Id == Id) return &O; }
		return nullptr;
	}

	int32 AvailableOrderCount(const FShanhaiCareer& C)
	{
		int32 N = 0;
		for (const FCompanyOrder& O : C.CompanyOrders) { if (O.Status == 0 && O.ExpireMin > C.GameMinutes) N++; }
		return N;
	}

	bool BuildContractDef(const FShanhaiCareer& C, const FCompanyOrder& O, FShanhaiContractDef& Out)
	{
		Out = FShanhaiContractDef();
		Out.Id = O.Id;
		Out.Title = O.Title;
		Out.Cargo = FString::Printf(TEXT("%s %.1f t"), *O.CargoName, O.WeightT);
		Out.Origin = O.Stops.Num() > 0 ? O.Stops[0].Name : FString();
		Out.Dest = O.Stops.Num() > 0 ? O.Stops.Last().Name : FString();
		Out.OriginPoi = O.OriginPoi;
		Out.DestPoi = O.DestPoi;
		Out.Stops = O.Stops;
		Out.CityId = O.Region;
		Out.FromCity = O.FromCity.IsEmpty() ? O.Region : O.FromCity;
		Out.ToCity = O.ToCity.IsEmpty() ? O.Region : O.ToCity;
		Out.DistanceKm = O.DistanceKm;
		Out.BaseReward = O.Freight;
		Out.CleanBonus = Round10(FMath::RoundToInt((float)O.Freight * 0.25f));
		Out.FuelCost = 120;
		Out.MinLevel = O.MinLevel;
		Out.TimeLimit = (float)O.TimeLimit;
		Out.TimeBonus = O.TimeBonus;
		Out.Weather = TEXT("Dusk");
		Out.Shift = TEXT("dusk");
		Out.CargoType = (EShanhaiCargoType)O.CargoType;
		Out.CargoName = O.CargoName;
		Out.WeightT = FMath::RoundToInt(O.WeightT);
		Out.Urgency = (float)O.Urgency;
		Out.bLongHaul = O.Region == TEXT("corridor");
		Out.bCompanyOrder = true;
		Out.bOwnTrailer = O.bOwnTrailer;
		Out.TrailerMask = O.TrailerMask;
		Out.bDynamic = false; Out.bDaily = false; Out.bFeatured = false;
		float Frag = 0.f, Temp = 0.f, Safe = 0.f;
		ShanhaiMarket::CargoProfileOf((EShanhaiCargoType)O.CargoType, Frag, Temp, Safe);
		Out.Fragility = Frag; Out.TempSensitivity = Temp; Out.SafeSpeed = Safe;
		(void)C;
		return true;
	}

	bool IsOrderAvailableForPlayer(const FShanhaiCareer& C, const FCompanyOrder& O)
	{
		return O.Status == 0 && O.ExpireMin > C.GameMinutes && C.Level >= O.MinLevel;
	}

	bool ReserveOrderForPlayer(FShanhaiCareer& C, const FString& OrderId)
	{
		for (FCompanyOrder& O : C.CompanyOrders)
		{
			if (O.Id != OrderId) continue;
			if (O.Status != 0 || O.ExpireMin <= C.GameMinutes) return false;
			O.Status = 2;
			return true;
		}
		return false;
	}

	void ReleaseOrderForPlayer(FShanhaiCareer& C, const FString& OrderId)
	{
		for (FCompanyOrder& O : C.CompanyOrders) { if (O.Id == OrderId && O.Status == 2) { O.Status = 0; return; } }
	}

	bool CompleteOrder(FShanhaiCareer& C, const FString& OrderId, bool bByPlayer)
	{
		for (int32 i = 0; i < C.CompanyOrders.Num(); ++i)
		{
			FCompanyOrder& O = C.CompanyOrders[i];
			if (O.Id != OrderId) continue;
			if (bByPlayer && O.Status == 1) return false; // a driver already took it
			C.CompanyOrdersDone++;
			if (O.bOwnTrailer) C.OwnOrdersDone++;
			C.CompanyOrders.RemoveAt(i);
			return true;
		}
		return false;
	}

	namespace
	{
		// Build a company order for a region (deterministic from seq + salt + clock).
		bool MakeOrder(FShanhaiCareer& C, const FString& Region, bool bOwnTrailer, FCompanyOrder& O)
		{
			const int32 Seq = ++C.OrderSeq;
			FRng R(ShanhaiCareer::MixSeed(ShanhaiCareer::MixSeed((uint32)C.MarketSalt, (uint32)Seq * 2654435761u), (uint32)C.GameMinutes + 0x5EEDu));
			O = FCompanyOrder();
			O.Id = FString::Printf(TEXT("co_%d"), Seq);
			O.Seq = Seq;
			O.Region = Region;
			O.CreatedMin = C.GameMinutes;
			O.ExpireMin = C.GameMinutes + (bOwnTrailer ? 300 : 240);

			// cargo
			int32 Cargo = 0;
			if (bOwnTrailer)
			{
				static const int32 NewCargo[6] = { 12, 13, 14, 15, 16, 17 };
				Cargo = NewCargo[R.Range(6)];
			}
			else
			{
				// general pool: the original 12 classes (weighted)
				static const int32 Weight[12] = { 22, 16, 14, 10, 7, 7, 6, 7, 6, 8, 8, 8 };
				int32 Total = 0; for (int32 i = 0; i < 12; ++i) Total += Weight[i];
				int32 Roll = R.Range(Total);
				for (int32 i = 0; i < 12; ++i) { if (Roll < Weight[i]) { Cargo = i; break; } Roll -= Weight[i]; }
			}
			const EShanhaiCargoType CT = (EShanhaiCargoType)Cargo;
			const FShanhaiCargoClassDef* CC = ShanhaiCareer::FindCargoClass(CT);
			O.CargoType = Cargo;
			O.CargoName = CC ? CC->Name : TEXT("普货");
			O.bOwnTrailer = bOwnTrailer;
			O.TrailerMask = bOwnTrailer ? CargoTrailerMask(CT) : 0;

			// route
			FString OrigPoi, DestPoi;
			float Km = 0.f;
			if (Region == TEXT("corridor"))
			{
				const bool bChengyu = R.Range(2) == 0;
				if (bChengyu)
				{
					O.FromCity = TEXT("chengdu"); O.ToCity = TEXT("chongqing");
					OrigPoi = R.Range(2) == 0 ? TEXT("cd_ranch") : TEXT("cd_warehouse");
					DestPoi = R.Range(2) == 0 ? TEXT("cq_warehouse") : TEXT("cq_nanbinlu");
				}
				else
				{
					O.FromCity = TEXT("chongqing"); O.ToCity = TEXT("xian");
					OrigPoi = R.Range(2) == 0 ? TEXT("cq_ranch") : TEXT("cq_warehouse");
					DestPoi = R.Range(2) == 0 ? TEXT("xa_warehouse") : TEXT("xa_yongningmen");
				}
				Km = 18.5f + 0.1f * (float)R.Range(35);
				O.Stops.Add({ OrigPoi, ShanhaiMarket::PoiDisplayName(OrigPoi), TEXT("pickup"), O.CargoName, 1 });
				if (R.Range(100) < 40)
				{
					const FString Mid = bChengyu ? TEXT("cor_chengyu_sa") : (R.Range(2) == 0 ? TEXT("cor_yushan_sa") : TEXT("cor_yushan_lintong"));
					O.Stops.Add({ Mid, ShanhaiMarket::PoiDisplayName(Mid), TEXT("transfer"), O.CargoName, 3 });
				}
				O.Stops.Add({ DestPoi, ShanhaiMarket::PoiDisplayName(DestPoi), TEXT("dropoff"), O.CargoName, 1 });
				O.FromCity = bChengyu ? TEXT("chengdu") : TEXT("chongqing");
				O.ToCity = bChengyu ? TEXT("chongqing") : TEXT("xian");
			}
			else
			{
				O.FromCity = Region; O.ToCity = Region;
				const TArray<FString>& Pois = ShanhaiMarket::CityPoiIds(Region);
				const int32 N = Pois.Num();
				if (N >= 3)
				{
					int32 A = R.Range(N), B = R.Range(N);
					for (int32 Try = 0; Try < 10 && B == A; ++Try) B = R.Range(N);
					if (A > B) { const int32 T = A; A = B; B = T; }
					OrigPoi = Pois[A]; DestPoi = Pois[B];
					O.Stops.Add({ OrigPoi, ShanhaiMarket::PoiDisplayName(OrigPoi), TEXT("pickup"), O.CargoName, 1 });
					if (R.Range(100) < 35 && B > A + 1)
					{
						const int32 Mid = A + 1 + R.Range(B - A - 1);
						O.Stops.Add({ Pois[Mid], ShanhaiMarket::PoiDisplayName(Pois[Mid]), TEXT("transfer"), O.CargoName, 3 });
					}
					O.Stops.Add({ DestPoi, ShanhaiMarket::PoiDisplayName(DestPoi), TEXT("dropoff"), O.CargoName, 1 });
					Km = 5.2f + 0.1f * (float)R.Range(48); // 5.2 - 9.9 km
				}
				else
				{
					OrigPoi = TEXT("cq_warehouse"); DestPoi = TEXT("cq_jiefangbei");
					O.Stops.Add({ OrigPoi, ShanhaiMarket::PoiDisplayName(OrigPoi), TEXT("pickup"), O.CargoName, 1 });
					O.Stops.Add({ DestPoi, ShanhaiMarket::PoiDisplayName(DestPoi), TEXT("dropoff"), O.CargoName, 1 });
					Km = 6.5f;
				}
			}
			O.OriginPoi = O.Stops[0].PoiId;
			O.DestPoi = O.Stops.Last().PoiId;
			O.DistanceKm = FMath::RoundToFloat(Km * 10.f) / 10.f;

			// weight: dedicated cargo heavier; general cargo 4-11t
			float W = bOwnTrailer
				? (Cargo == 12 ? 17.f + 0.1f * R.Range(45) : (Cargo == 13 ? 15.f + 0.1f * R.Range(40) : (Cargo == 14 ? 9.f + 0.1f * R.Range(30) : (Cargo == 17 ? 7.f + 0.1f * R.Range(28) : 5.f + 0.1f * R.Range(30)))))
				: (4.2f + 0.1f * R.Range(62) + (Region == TEXT("corridor") ? 1.5f : 0.f));
			O.WeightT = FMath::RoundToFloat(W * 10.f) / 10.f;

			// urgency / level / freight
			O.Urgency = R.Range(100) < 55 ? 0 : (R.Range(100) < 80 ? 1 : 2);
			O.MinLevel = FMath::Clamp(1 + (int32)(O.DistanceKm / 9.f) + (bOwnTrailer ? 1 : 0), 1, 6);
			const float UrgMul = O.Urgency == 0 ? 1.0f : (O.Urgency == 1 ? 1.15f : 1.30f);
			float FreightF = (O.DistanceKm * 60.f + 350.f) * UrgMul * (bOwnTrailer ? 1.35f : 1.0f);
			O.Freight = FMath::Max(500, Round10(FMath::RoundToInt(FreightF)));
			O.TimeLimit = Region == TEXT("corridor")
				? FMath::RoundToInt(O.DistanceKm * 1000.f / 16.f * 1.85f + 70.f)
				: FMath::Max(60, FMath::RoundToInt(O.DistanceKm * 1000.f / 12.5f * 1.55f + 45.f));
			O.TimeBonus = Round10(FMath::RoundToInt((float)O.Freight * 0.15f));
			O.Title = bOwnTrailer
				? FString::Printf(TEXT("公司专线 · %s · %s"), *O.CargoName, RegionLabel(Region))
				: FString::Printf(TEXT("公司承运 · %s · %s"), RegionLabel(Region), *O.CargoName);
			O.Status = 0;
			return true;
		}
	}

	void EnsureOrders(FShanhaiCareer& C)
	{
		if (C.CargoHauled.Num() != 18) C.CargoHauled.SetNumZeroed(18);
		const int32 Today = GameDateKey(C);
		const int64 Now = C.GameMinutes;
		// day rollover: drop old available/expired orders (keep active driver/player trips)
		if (C.OrderDay != Today)
		{
			C.CompanyOrders.RemoveAll([](const FCompanyOrder& O) { return O.Status == 0 || O.Status == 3; });
			C.OrderDay = Today;
		}
		// expire
		C.CompanyOrders.RemoveAll([Now](const FCompanyOrder& O) { return O.Status == 0 && O.ExpireMin <= Now; });
		// drop completed stragglers
		C.CompanyOrders.RemoveAll([](const FCompanyOrder& O) { return O.Status == 3; });

		static const TCHAR* Regions[4] = { TEXT("chongqing"), TEXT("xian"), TEXT("chengdu"), TEXT("corridor") };
		for (int32 ri = 0; ri < 4; ++ri)
		{
			const FString Region = Regions[ri];
			int32 GenAvail = 0, OwnAvail = 0;
			for (const FCompanyOrder& O : C.CompanyOrders) { if (O.Region == Region && O.Status == 0) { if (O.bOwnTrailer) OwnAvail++; else GenAvail++; } }
			const int32 GenTarget = Region == TEXT("corridor") ? 3 : 4;
			const int32 OwnTarget = 2;
			for (int32 k = GenAvail; k < GenTarget; ++k) { FCompanyOrder O; if (MakeOrder(C, Region, false, O)) C.CompanyOrders.Add(O); }
			for (int32 k = OwnAvail; k < OwnTarget; ++k) { FCompanyOrder O; if (MakeOrder(C, Region, true, O)) C.CompanyOrders.Add(O); }
		}
		// hard floor: if still < 12 available (e.g. many taken), top up general orders
		int32 Guard = 0;
		while (AvailableOrderCount(C) < 12 && Guard++ < 40)
		{
			FCompanyOrder O;
			if (MakeOrder(C, Regions[Guard % 4], false, O)) C.CompanyOrders.Add(O);
		}
		C.OrderRefreshMin = Now;
	}

	// =================================================================================================================
	//  真出车模拟
	// =================================================================================================================
	bool CanDriverTakeOrder(const FShanhaiCareer& C, const FDriverState& D, const FCompanyOrder& O)
	{
		if (O.Status != 0 || O.ExpireMin <= C.GameMinutes || O.CreatedMin > C.GameMinutes) return false;
		if (!D.bHired || !D.bAcceptOrders || !D.OrderId.IsEmpty() || !DriverCanDrive(C, D)) return false;
		if (D.Region != O.Region) return false;
		if (D.CargoPref >= 0 && D.CargoPref != O.CargoType) return false;
		if (C.Level < O.MinLevel) return false;
		const FTractorUnit* T = FindTractor(C, D.TractorUid);
		if (!T) return false;
		const ShanhaiCareer::FShanhaiTruckDef* TD = ShanhaiCareer::FindTruck(T->ModelId);
		float Cap = TD ? TD->LoadT : 12.f;
		if (O.bOwnTrailer)
		{
			const FTrailerUnit* Tr = FindTrailer(C, D.TrailerUid);
			if (!Tr) return false;
			const FShanhaiTrailerDef* TrDef = FindTrailerDef(Tr->TypeId);
			const int32 TypeIdx = TrailerTypeIndex(Tr->TypeId);
			if (!TrDef || !CargoAllowedByTrailer((EShanhaiCargoType)O.CargoType, TypeIdx)) return false;
			Cap += TrDef->LoadBonusT;
		}
		if (O.WeightT > Cap + 0.01f) return false;
		return true;
	}

	bool TryDispatchDriver(FShanhaiCareer& C, const FString& DriverId, FString* OutWhy)
	{
		FDriverState* D = FindDriverState(C, DriverId);
		if (!D || !D->bHired) { if (OutWhy) *OutWhy = TEXT("未雇佣"); return false; }
		if (!D->OrderId.IsEmpty()) { if (OutWhy) *OutWhy = TEXT("在途"); return false; }
		if (!D->bAcceptOrders) { if (OutWhy) *OutWhy = TEXT("暂停接单"); return false; }
		if (!DriverCanDrive(C, *D)) { if (OutWhy) *OutWhy = TEXT("缺车头"); return false; }
		EnsureOrders(C);
		const FCompanyOrder* Best = nullptr;
		for (const FCompanyOrder& O : C.CompanyOrders)
		{
			if (!CanDriverTakeOrder(C, *D, O)) continue;
			if (!Best) { Best = &O; continue; }
			// prefer dedicated (higher pay) orders; then higher freight; then earlier expiry
			const int32 ScoreA = (O.bOwnTrailer ? 100000 : 0) + O.Freight;
			const int32 ScoreB = (Best->bOwnTrailer ? 100000 : 0) + Best->Freight;
			if (ScoreA > ScoreB) Best = &O;
		}
		if (!Best) { if (OutWhy) *OutWhy = TEXT("无合适货"); return false; }
		FCompanyOrder* O = nullptr;
		for (FCompanyOrder& X : C.CompanyOrders) { if (X.Id == Best->Id) { O = &X; break; } }
		if (!O) return false;
		O->Status = 1;
		O->DriverId = D->Id;
		D->OrderId = O->Id;
		D->Origin = O->Stops.Num() > 0 ? O->Stops[0].Name : FString();
		D->Dest = O->Stops.Num() > 0 ? O->Stops.Last().Name : FString();
		D->CargoName = O->CargoName;
		D->CargoType = O->CargoType;
		D->DepartMin = C.GameMinutes;
		D->DistanceKm = O->DistanceKm;
		D->ArriveMin = C.GameMinutes + (int64)DriverTripDurationMin(C, *D, *O);
		if (OutWhy) *OutWhy = FString::Printf(TEXT("已派单 %s · 预计 %s 到达"), *O->Id, *GameMinutesLabel(D->ArriveMin - C.GameMinutes));
		UE_LOG(LogTemp, Display, TEXT("[Company] dispatch %s -> %s (%s, %.1fkm, %s, freight=%d, arriveMin=%lld)"), *D->Id, *O->Id, *O->CargoName, O->DistanceKm, *O->Region, O->Freight, D->ArriveMin);
		return true;
	}

	int32 DispatchAllIdle(FShanhaiCareer& C)
	{
		int32 N = 0;
		for (int32 i = 0; i < C.DriverStates.Num(); ++i)
		{
			// DriverStates may reallocate? no; TryDispatch only edits state fields and orders
			if (TryDispatchDriver(C, C.DriverStates[i].Id)) N++;
		}
		return N;
	}

	void ProcessArrivals(FShanhaiCareer& C)
	{
		bool bAny = true;
		int32 Guard = 0;
		while (bAny && Guard++ < 200)
		{
			bAny = false;
			int32 Pick = INDEX_NONE;
			int64 PickAt = 0;
			for (int32 i = 0; i < C.DriverStates.Num(); ++i)
			{
				const FDriverState& D = C.DriverStates[i];
				if (D.bHired && !D.OrderId.IsEmpty() && D.ArriveMin <= C.GameMinutes && (Pick == INDEX_NONE || D.ArriveMin < PickAt)) { Pick = i; PickAt = D.ArriveMin; }
			}
			if (Pick == INDEX_NONE) break;
			bAny = true;
			FDriverState& D = C.DriverStates[Pick];
			const int32 OI = C.CompanyOrders.IndexOfByPredicate([&D](const FCompanyOrder& O) { return O.Id == D.OrderId; });
			if (OI == INDEX_NONE)
			{
				// order vanished (e.g. day rollover) -> settle with the cached route
				D.OrderId.Reset();
				continue;
			}
			const FCompanyOrder O = C.CompanyOrders[OI];
			const int32 Cargo = O.CargoType;
			const uint32 Seed = ShanhaiCareer::MixSeed(ShanhaiCareer::MixSeed((uint32)O.Seq, HashStr(D.Id)), (uint32)(D.ArriveMin & 0x7FFFFFFF));
			FRng R(Seed);
			const float IncidentChance = FMath::Max(0.02f, 0.14f - 0.02f * (float)FMath::Clamp(D.Safety, 0, 5));
			const bool bIncident = R.Unit() < IncidentChance;
			const int32 LossPct = bIncident ? (6 + R.Range(13)) : 0;
			const int32 Freight = DriverEffectiveFreight(D, O);
			const int32 Payout = FMath::RoundToInt((float)Freight * (1.f - (float)LossPct / 100.f));
			const int32 Wage = DriverWageFor(D, O.DistanceKm);
			const int32 Net = Payout - Wage;
			C.Money += Net;
			D.Trips++;
			D.TotalFreight += Payout;
			D.TotalWages += Wage;
			D.NetProfit += Net;
			D.TotalKm += O.DistanceKm;
			D.LastTripNet = Net; D.LastTripFreight = Payout; D.LastTripWage = Wage; D.LastTripLossPct = LossPct;
			D.LastTripCargo = Cargo; D.LastTripMin = FMath::Max(0, (int32)(C.GameMinutes - D.DepartMin));
			D.LastTripTitle = FString::Printf(TEXT("%s → %s · %s"), *D.Origin, *D.Dest, *O.CargoName);
			D.OrderId.Reset();
			D.Origin.Reset(); D.Dest.Reset(); D.CargoName.Reset(); D.CargoType = -1;
			D.DepartMin = 0; D.ArriveMin = 0; D.DistanceKm = 0.f;
			const float Xp = DriverXpFor(O, LossPct == 0);
			AddDriverXp(D, Xp);
			if (C.CargoHauled.Num() != 18) C.CargoHauled.SetNumZeroed(18);
			if (Cargo >= 0 && Cargo < 18) C.CargoHauled[Cargo]++;
			C.DriverTripsTotal++;
			C.DriverNetTotal += Net;
			C.CompanyOrdersDone++;
			if (O.bOwnTrailer) C.OwnOrdersDone++;
			// odometer + light wear
			if (FTractorUnit* T = FindTractorMutable(C, D.TractorUid)) { T->OdometerKm += O.DistanceKm; if (bIncident) T->Condition = FMath::Max(40, T->Condition - 2); }
			if (FTrailerUnit* Tr = FindTrailerMutable(C, D.TrailerUid)) { Tr->OdometerKm += O.DistanceKm; if (bIncident) Tr->Condition = FMath::Max(40, Tr->Condition - 1); }
			AddLedger(C, TEXT("司机出车"), FString::Printf(TEXT("%s · %s · 运费 ¥%d%s − 工资 ¥%d"), *ShanhaiCareer::FindDriver(D.Id)->Name, *D.LastTripTitle, Payout, LossPct > 0 ? *FString::Printf(TEXT("（货损 -%d%%）"), LossPct) : TEXT(""), Wage), Net, O.Id, Payout, Wage);
			C.CompanyOrders.RemoveAt(OI);
			UE_LOG(LogTemp, Display, TEXT("[Company] arrival %s order=%s cargo=%d loss=%d%% freight=%d wage=%d net=%d lv=%d xp=%.0f/%.0f trips=%d"), *D.Id, *O.Id, Cargo, LossPct, Payout, Wage, Net, D.Level, D.XP, DriverXpNeed(D), D.Trips);
			ShanhaiCareer::EvaluateMeta(C);
		}
	}

	void Tick(FShanhaiCareer& C, float RealSeconds)
	{
		AdvanceClock(C, RealSeconds);
		ProcessArrivals(C);
		EnsureOrders(C);
		DispatchAllIdle(C);
	}

	// =================================================================================================================
	//  中途合同恢复
	// =================================================================================================================
	FResumeState& Resume(FShanhaiCareer& C) { return C.Resume; }
	const FResumeState& Resume(const FShanhaiCareer& C) { return C.Resume; }
	bool HasResume(const FShanhaiCareer& C) { return C.Resume.bValid(); }
	void ClearResume(FShanhaiCareer& C) { C.Resume = FResumeState(); }

	bool ResumeContractDef(const FShanhaiCareer& C, FShanhaiContractDef& Out)
	{
		if (!C.Resume.bValid()) return false;
		return ShanhaiMarket::ResolveContract(C, C.Resume.ContractId, Out);
	}

	// =================================================================================================================
	//  迁移 / 新档
	// =================================================================================================================
	void ResetV5State(FShanhaiCareer& C)
	{
		C.Version = 5;
		if (C.CargoHauled.Num() != 18) C.CargoHauled.SetNumZeroed(18);
		if (C.CompanyOrders.Num() > 0 && C.OrderDay == 0) C.OrderDay = GameDateKey(C);
		// tractors from legacy OwnedTrucks
		if (C.TractorUnits.Num() == 0)
		{
			TArray<FString> Models = C.OwnedTrucks;
			if (Models.Num() == 0) Models = { TEXT("sh_light") };
			const FString City = FirstOwnedCity(C);
			for (int32 i = 0; i < Models.Num(); ++i)
			{
				FTractorUnit U;
				U.Uid = FString::Printf(TEXT("tr_%d"), i + 1);
				U.ModelId = Models[i];
				U.Plate = FString::Printf(TEXT("渝A·H%03d"), i + 1);
				U.CityId = City;
				U.bPlayer = false;
				U.BoughtPrice = 0;
				U.BoughtGameMin = C.GameMinutes;
				C.TractorUnits.Add(U);
			}
			C.CurrentTractor = C.TractorUnits[0].Uid;
		}
		if (C.TrailerUnits.Num() == 0)
		{
			FTrailerUnit T;
			T.Uid = TEXT("tl_1");
			T.TypeId = TEXT("box");
			T.Plate = TEXT("渝A·T001");
			T.CityId = FirstOwnedCity(C);
			T.BoughtPrice = 3000;
			T.BoughtGameMin = C.GameMinutes;
			T.bLegacy = true;
			C.TrailerUnits.Add(T);
			C.CurrentTrailer = T.Uid;
		}
		// driver states for all 12 roster entries
		for (const ShanhaiCareer::FShanhaiDriverDef& Def : ShanhaiCareer::DriverCatalog())
		{
			const bool bWas = FindDriverState(C, Def.Id) != nullptr;
			FDriverState& D = EnsureDriverState(C, Def.Id);
			if (!bWas)
			{
				D.Safety = Def.SkillSafety; D.Punctual = Def.SkillPunctual; D.Business = Def.SkillBusiness;
				D.Region = Def.HomeRegion;
			}
		}
		// player flag on current
		if (FTractorUnit* T = FindTractorMutable(C, C.CurrentTractor))
		{
			for (FTractorUnit& X : C.TractorUnits) X.bPlayer = false;
			T->bPlayer = true;
			T->DriverId.Reset();
			C.CurrentTruck = T->ModelId;
		}
		SyncFleetMirrors(C);
	}

	void UpgradeV4ToV5(FShanhaiCareer& C)
	{
		C.Version = 5;
		const FDateTime Now = FDateTime::Now();
		C.GameStartDate = Now.GetYear() * 10000 + Now.GetMonth() * 100 + Now.GetDay();
		C.GameMinutes = 420; // new clock starts 07:00 on the upgrade day
		C.ClockRemainder = 0;
		C.PlayMillis = 0;		C.WeatherSeed = C.MarketSalt > 0 ? C.MarketSalt : 20261222;
		C.WeatherMode = -1;
		C.TractorUnits.Reset(); C.TrailerUnits.Reset(); C.DriverStates.Reset();
		C.CurrentTractor.Reset(); C.CurrentTrailer.Reset();
		C.Ledger.Reset(); C.LedgerSeq = 0;
		C.CompanyOrders.Reset(); C.OrderSeq = 0; C.OrderDay = 0; C.OrderRefreshMin = 0;
		C.DriverTripsTotal = 0; C.DriverNetTotal = 0; C.CompanyOrdersDone = 0; C.OwnOrdersDone = 0;
		C.TrailersBought = 0; C.TractorsBought = 0;
		C.OwnChurn = 0; C.OwnRemoved.Reset();
		C.CargoHauled.SetNumZeroed(18);
		C.Resume = FResumeState();
		// M5 guide: old saves never see the new "公司起步" 5-step guide
		C.GuideMask = 31; C.bGuideDismissed = true;
		// legacy vehicles -> tractor units (all models preserved; old saves may exceed the new garage capacity)
		TArray<FString> Models = C.OwnedTrucks;
		if (Models.Num() == 0) Models = { TEXT("sh_light") };
		const FString Home = FirstOwnedCity(C);
		for (int32 i = 0; i < Models.Num(); ++i)
		{
			FTractorUnit U;
			U.Uid = FString::Printf(TEXT("tr_%d"), i + 1);
			U.ModelId = Models[i];
			U.Plate = FString::Printf(TEXT("渝A·H%03d"), i + 1);
			U.CityId = Home;
			U.bPlayer = (Models[i] == C.CurrentTruck) && i == Models.IndexOfByKey(C.CurrentTruck);
			U.BoughtPrice = 0;
			U.BoughtGameMin = 420;
			C.TractorUnits.Add(U);
		}
		if (C.TractorUnits.Num() > 0)
		{
			bool bHasPlayer = false;
			for (const FTractorUnit& U : C.TractorUnits) if (U.bPlayer) { bHasPlayer = true; break; }
			if (!bHasPlayer) C.TractorUnits[0].bPlayer = true;
			for (FTractorUnit& U : C.TractorUnits) { if (U.bPlayer) { C.CurrentTractor = U.Uid; C.CurrentTruck = U.ModelId; break; } }
		}
		// grant the legacy box trailer
		{
			FTrailerUnit T;
			T.Uid = TEXT("tl_1"); T.TypeId = TEXT("box"); T.Plate = TEXT("渝A·T001"); T.CityId = Home;
			T.BoughtPrice = 3000; T.BoughtGameMin = 420; T.bLegacy = true;
			C.TrailerUnits.Add(T);
			C.CurrentTrailer = T.Uid;
		}
		// drivers: keep every hired driver (v4 had 6; M5 roster = 12)
		for (const ShanhaiCareer::FShanhaiDriverDef& Def : ShanhaiCareer::DriverCatalog())
		{
			FDriverState D;
			D.Id = Def.Id;
			D.Safety = Def.SkillSafety; D.Punctual = Def.SkillPunctual; D.Business = Def.SkillBusiness;
			D.Region = Def.HomeRegion;
			D.bHired = C.HiredDrivers.Contains(Def.Id);
			if (D.bHired)
			{
				FString Post;
				for (const FString& E : C.DriverPosts) { FString Id, P; if (E.Split(TEXT("|"), &Id, &P) && Id == Def.Id) { Post = P; break; } }
				if (!Post.IsEmpty()) D.Region = ShanhaiExplore::NormalizeCity(Post);
				if (D.Region != TEXT("corridor") && !IsCityId(D.Region)) D.Region = Def.HomeRegion;
			}
			C.DriverStates.Add(D);
		}
		// bind idle tractors to hired drivers (never the player's current)
		for (FDriverState& D : C.DriverStates)
		{
			if (!D.bHired) continue;
			const FString Pick = FindIdleTractorFor(C, D.Region, D.Region);
			if (FTractorUnit* T = FindTractorMutable(C, Pick)) { D.TractorUid = Pick; T->DriverId = D.Id; }
		}
		// market clock: move the v4 real-time refresh timestamps onto the game clock (today is day 0)
		C.MarketDay = GameDateKey(C);
		C.MarketLevel = FMath::Clamp(C.Level, 1, 10);
		C.MarketChurn = 0;
		C.MarketRemoved.Reset();
		C.MarketLastRefreshUtc = C.GameMinutes * 60;
		C.MarketRefresh = FMath::Max(1, C.MarketRefresh);
		if (C.DailyDay != 0 && C.DailyDay != GameDateKey(C)) { C.DailyDay = GameDateKey(C); C.DailyDone.Reset(); }
		SyncFleetMirrors(C);
		// opening ledger entry
		if (C.Ledger.Num() == 0)
		{
			FLedgerEntry E;
			E.Seq = ++C.LedgerSeq; E.GameMin = C.GameMinutes; E.DateKey = GameDateKey(C);
			E.Category = TEXT("期初余额"); E.Title = TEXT("旧档升级 · 资金结转"); E.Amount = C.Money; E.BalanceAfter = C.Money; E.Income = C.Money; E.Expense = 0;
			C.Ledger.Add(E);
		}
		// 旧三项升级（动力/节油/洁净）保留原数值：M5 起是"技术升级"的唯一来源（UpPower/UpTank/UpComfort 0..3）。
	}

	FShanhaiCareer NewCareer(const FString& CompanyName, int32 Brand, int32 TodayKey)
	{
		FShanhaiCareer C = ShanhaiCareer::Defaults();
		C.CompanyName = CompanyName.IsEmpty() ? TEXT("山海联运") : CompanyName;
		C.Brand = FMath::Clamp(Brand, 0, 2);
		C.GameStartDate = TodayKey > 0 ? TodayKey : 20261222;
		C.GameMinutes = 420;
		C.WeatherSeed = (int32)(ShanhaiCareer::MixSeed((uint32)C.GameStartDate, 0x5EEDu) & 0x7FFFFFFFu);
		C.WeatherMode = -1;
		C.MarketSalt = 7621 + (C.GameStartDate % 97);
		C.MarketDay = 0; C.MarketLastRefreshUtc = 0; C.MarketRefresh = 0;
		C.DailyDay = 0; C.DailyDone.Reset();
		ResetV5State(C);
		return C;
	}

	bool ValidateCompanyName(const FString& Name, FString* OutWhy)
	{
		const FString T = Name.TrimStartAndEnd();
		if (T.Len() < 2) { if (OutWhy) *OutWhy = TEXT("公司名至少 2 个字"); return false; }
		if (T.Len() > 12) { if (OutWhy) *OutWhy = TEXT("公司名最多 12 个字"); return false; }
		return true;
	}

	FString DebugSummaryV5(const FShanhaiCareer& C)
	{
		return FString::Printf(TEXT("v%d %s | %s | money=%d lv=%d | tractors=%d/%d trailers=%d currentTrailer=%s | drivers=%d/%d trips=%d net=%d | orders=%d avail=%d | ledger=%d | cargo18=%d/18 | resume=%d"),
			C.Version, *C.CompanyName, *GameTimeLabel(C), C.Money, C.Level,
			TractorCount(C), TractorSlots(C), C.TrailerUnits.Num(), TrailerTypeName(CurrentTrailerType(C)),
			HiredDriverCount(C), DriverSlots(C), C.DriverTripsTotal, C.DriverNetTotal,
			C.CompanyOrders.Num(), AvailableOrderCount(C), C.Ledger.Num(),
			[&C]() { int32 N = 0; for (int32 i = 0; i < 18; ++i) if (CargoHauledCount(C, i) > 0) N++; return N; }(),
			C.Resume.bValid() ? 1 : 0);
	}

	// =================================================================================================================
	//  旧 v4 被动收入/岗位 API（兼容读数；M5 经济不再使用）
	// =================================================================================================================
	FString LegacyDriverPost(const FShanhaiCareer& C, const FString& DriverId)
	{
		if (const FDriverState* D = FindDriverState(C, DriverId)) return D->bHired ? D->Region : FString();
		return FString();
	}

	int32 LegacyDriverIncomeFor(const FShanhaiCareer& C, const FString& DriverId)
	{
		const ShanhaiCareer::FShanhaiDriverDef* Def = ShanhaiCareer::FindDriver(DriverId);
		if (!Def || !C.HiredDrivers.Contains(DriverId)) return 0;
		const FString Post = LegacyDriverPost(C, DriverId);
		if (Post.IsEmpty()) return 0;
		float Income = 160.f + 60.f * (float)Def->Skill;
		if (Post == TEXT("corridor")) Income *= 1.15f;
		else
		{
			const int32 Lv = ShanhaiCareer::GarageLevel(C, Post);
			if (Lv <= 0) return 0;
			Income *= (1.f + 0.20f * (float)(Lv - 1));
		}
		return FMath::RoundToInt(Income);
	}
}
