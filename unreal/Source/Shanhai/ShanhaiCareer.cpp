// Copyright (c) 2026 Shanhai Between. All Rights Reserved.
// Career / meta-game state (M1): JSON persistence, contract catalog, rewards, XP/levels, achievements.
#include "ShanhaiCareer.h"
#include "Dom/JsonObject.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"
#include "HAL/FileManager.h"

namespace
{
	TSharedPtr<FJsonObject> MakeObj() { return MakeShared<FJsonObject>(); }

	void WriteArr(const TSharedRef<FJsonObject>& O, const TCHAR* Key, const TArray<FString>& A)
	{
		TArray<TSharedPtr<FJsonValue>> V;
		for (const FString& S : A) V.Add(MakeShared<FJsonValueString>(S));
		O->SetArrayField(Key, V);
	}
	TArray<FString> ReadArr(const TSharedPtr<FJsonObject>& O, const TCHAR* Key)
	{
		TArray<FString> Out;
		const TArray<TSharedPtr<FJsonValue>>* V = nullptr;
		if (O.IsValid() && O->TryGetArrayField(Key, V) && V)
		{
			for (const auto& E : *V) { FString S; if (E.IsValid() && E->TryGetString(S)) Out.Add(S); }
		}
		return Out;
	}
	FString ReadStr(const TSharedPtr<FJsonObject>& O, const TCHAR* Key, const FString& Def)
	{
		FString V;
		return (O.IsValid() && O->TryGetStringField(Key, V) && !V.IsEmpty()) ? V : Def;
	}
	int32 ReadInt(const TSharedPtr<FJsonObject>& O, const TCHAR* Key, int32 Def)
	{
		double V = 0.0;
		return (O.IsValid() && O->TryGetNumberField(Key, V)) ? (int32)FMath::RoundToInt(V) : Def;
	}
	double ReadNum(const TSharedPtr<FJsonObject>& O, const TCHAR* Key, double Def)
	{
		double V = 0.0;
		return (O.IsValid() && O->TryGetNumberField(Key, V)) ? V : Def;
	}

	// =================================================================================================================
	//  M5.2 release hardening: strict validation, atomic replace and backup helpers (file-local)
	// =================================================================================================================
	FString CareerFile(const FString& SavedDir) { return SavedDir / TEXT("shanhai_career.json"); }

	// Same-folder temp file -> final file. IFileManager::Move(Replace=true) removes an existing destination first and
	// retries briefly on transient Windows locks; it succeeds only when the rename itself went through.
	bool ReplaceFileAtomic(const FString& From, const FString& To)
	{
		return IFileManager::Get().Move(*To, *From, true, true);
	}

	// Strict reader for shanhai_career.json. Absent fields fall back to defaults (forward/backward compatible), but a
	// present field with the wrong JSON type or an illegal value makes the whole save invalid, so the caller can
	// recover from .bak instead of silently loading a half-broken career. Returns true and fills Out when valid.
	bool ParseCareer(const FString& Raw, FShanhaiCareer& Out, FString& Why)
	{
		Why.Reset();
		if (Raw.IsEmpty()) { Why = TEXT("empty file"); return false; }
		TSharedPtr<FJsonObject> O;
		if (!FJsonSerializer::Deserialize(TJsonReaderFactory<TCHAR>::Create(Raw), O) || !O.IsValid())
		{
			Why = TEXT("not valid JSON");
			return false;
		}
		auto Fail = [&Why](const TCHAR* Msg) { Why = Msg; return false; };
		// absent -> true (default applies); present -> must be a finite number within [MinV, MaxV]
		auto NumInRange = [&O](const TCHAR* Key, double MinV, double MaxV, bool& bPresent) -> bool
		{
			bPresent = false;
			const TSharedPtr<FJsonValue> F = O->TryGetField(Key);
			if (!F.IsValid()) return true;
			bPresent = true;
			if (F->Type != EJson::Number) return false;
			const double V = F->AsNumber();
			return FMath::IsFinite(V) && V >= MinV && V <= MaxV;
		};
		auto CheckRange = [&](const TCHAR* Key, double MinV, double MaxV, bool bRequired) -> bool
		{
			bool bPresent = false;
			if (!NumInRange(Key, MinV, MaxV, bPresent)) return false;
			return !bRequired || bPresent;
		};
		auto CheckText = [&O](const TCHAR* Key, bool bAllowEmpty) -> bool
		{
			const TSharedPtr<FJsonValue> F = O->TryGetField(Key);
			if (!F.IsValid()) return true;
			if (F->Type != EJson::String) return false;
			return bAllowEmpty || !F->AsString().IsEmpty();
		};
		auto CheckStrArray = [&O](const TCHAR* Key) -> bool
		{
			const TSharedPtr<FJsonValue> F = O->TryGetField(Key);
			if (!F.IsValid()) return true;
			if (F->Type != EJson::Array) return false;
			const TArray<TSharedPtr<FJsonValue>>* Arr = nullptr;
			if (!O->TryGetArrayField(Key, Arr) || !Arr) return false;
			for (const TSharedPtr<FJsonValue>& E : *Arr)
			{
				if (!E.IsValid() || E->Type != EJson::String) return false;
			}
			return true;
		};

		// ---- scalar fields ----
		if (!CheckRange(TEXT("version"), 1.0, 1000000.0, false)) return Fail(TEXT("illegal field: version"));
		if (!CheckText(TEXT("company"), false)) return Fail(TEXT("illegal field: company"));
		if (!CheckRange(TEXT("brand"), 0.0, 2.0, false)) return Fail(TEXT("illegal field: brand"));
		if (!CheckRange(TEXT("weather"), 0.0, 3.0, false)) return Fail(TEXT("illegal field: weather"));
		if (!CheckRange(TEXT("onboarding"), 0.0, 1.0, false)) return Fail(TEXT("illegal field: onboarding"));
		if (!CheckRange(TEXT("quality"), 0.0, 2.0, false)) return Fail(TEXT("illegal field: quality"));
		if (!CheckRange(TEXT("volume"), 0.0, 100.0, false)) return Fail(TEXT("illegal field: volume"));
		if (!CheckRange(TEXT("money"), 0.0, 1.0e12, true)) return Fail(TEXT("illegal or missing field: money"));
		if (!CheckRange(TEXT("xp"), 0.0, 1.0e9, false)) return Fail(TEXT("illegal field: xp"));
		if (!CheckRange(TEXT("level"), 1.0, 100000.0, false)) return Fail(TEXT("illegal field: level"));
		if (!CheckText(TEXT("activeContract"), true)) return Fail(TEXT("illegal field: activeContract"));
		if (!CheckRange(TEXT("upPower"), 0.0, 3.0, false)) return Fail(TEXT("illegal field: upPower"));
		if (!CheckRange(TEXT("upTank"), 0.0, 3.0, false)) return Fail(TEXT("illegal field: upTank"));
		if (!CheckRange(TEXT("upComfort"), 0.0, 3.0, false)) return Fail(TEXT("illegal field: upComfort"));
		static const TCHAR* const CountKeys[] = { TEXT("truckRuns"), TEXT("highwayRuns"), TEXT("canalRuns"), TEXT("cleanRuns"), TEXT("cleanStreak"), TEXT("bestStreak"), TEXT("totalHits") };
		for (const TCHAR* K : CountKeys)
		{
			if (!CheckRange(K, 0.0, 1.0e9, false)) return Fail(TEXT("illegal count field"));
		}
		static const TCHAR* const FloatKeys[] = { TEXT("totalKm"), TEXT("bestTruck"), TEXT("bestCanal") };
		for (const TCHAR* K : FloatKeys)
		{
			if (!CheckRange(K, 0.0, 1.0e9, false)) return Fail(TEXT("illegal numeric field"));
		}
		// ---- M3.5 stars / streak records (all optional: old v1/v2 saves simply lack them -> defaults 0 / empty) ----
		static const TCHAR* const StarCountKeys[] = { TEXT("totalStars"), TEXT("threeStarRuns"), TEXT("intactStreak"), TEXT("bestIntactStreak") };
		for (const TCHAR* K : StarCountKeys)
		{
			if (!CheckRange(K, 0.0, 1.0e9, false)) return Fail(TEXT("illegal star count field"));
		}
		if (!CheckRange(TEXT("bestStars"), 0.0, 3.0, false)) return Fail(TEXT("illegal field: bestStars"));
		// ---- arrays (must be arrays of strings when present) ----
		static const TCHAR* const ArrayKeys[] = { TEXT("trucks"), TEXT("garages"), TEXT("drivers"), TEXT("unlockedRoutes"), TEXT("completedContracts"), TEXT("achievements"), TEXT("contractStars") };
		for (const TCHAR* K : ArrayKeys)
		{
			if (!CheckStrArray(K)) return Fail(TEXT("illegal array field"));
		}

		// ---- all validated: build the career (same defaults/fallbacks as the M1 reader) ----
		FShanhaiCareer C = ShanhaiCareer::Defaults();
		C.CompanyName = ReadStr(O, TEXT("company"), C.CompanyName);
		C.Brand = FMath::Clamp(ReadInt(O, TEXT("brand"), 0), 0, 2);
		C.Weather = FMath::Clamp(ReadInt(O, TEXT("weather"), 0), 0, 3);
		C.Onboarding = FMath::Clamp(ReadInt(O, TEXT("onboarding"), 0), 0, 1);
		C.Quality = FMath::Clamp(ReadInt(O, TEXT("quality"), 0), 0, 2);
		C.Volume = FMath::Clamp(ReadInt(O, TEXT("volume"), 70), 0, 100);
		C.Money = ReadInt(O, TEXT("money"), C.Money);
		C.XP = (float)ReadNum(O, TEXT("xp"), C.XP);
		C.Level = FMath::Clamp(ReadInt(O, TEXT("level"), C.Level), 1, ShanhaiCareer::MaxLevel);
		C.ActiveContract = ReadStr(O, TEXT("activeContract"), C.ActiveContract);
		C.Trucks = ReadArr(O, TEXT("trucks")); if (C.Trucks.Num() == 0) C.Trucks = ShanhaiCareer::Defaults().Trucks;
		C.Garages = ReadArr(O, TEXT("garages")); if (C.Garages.Num() == 0) C.Garages = ShanhaiCareer::Defaults().Garages;
		C.Drivers = ReadArr(O, TEXT("drivers"));
		C.UpPower = ReadInt(O, TEXT("upPower"), 0); C.UpTank = ReadInt(O, TEXT("upTank"), 0); C.UpComfort = ReadInt(O, TEXT("upComfort"), 0);
		C.UnlockedRoutes = ReadArr(O, TEXT("unlockedRoutes")); if (C.UnlockedRoutes.Num() == 0) C.UnlockedRoutes = ShanhaiCareer::Defaults().UnlockedRoutes;
		C.TruckRuns = ReadInt(O, TEXT("truckRuns"), 0);
		C.HighwayRuns = ReadInt(O, TEXT("highwayRuns"), 0);
		C.CanalRuns = ReadInt(O, TEXT("canalRuns"), 0);
		C.CleanRuns = ReadInt(O, TEXT("cleanRuns"), 0);
		C.CleanStreak = ReadInt(O, TEXT("cleanStreak"), 0);
		C.BestStreak = ReadInt(O, TEXT("bestStreak"), 0);
		C.TotalHits = ReadInt(O, TEXT("totalHits"), 0);
		C.TotalKm = (float)ReadNum(O, TEXT("totalKm"), 0.0);
		C.BestTruck = (float)ReadNum(O, TEXT("bestTruck"), 0.0);
		C.BestCanal = (float)ReadNum(O, TEXT("bestCanal"), 0.0);
		C.CompletedContracts = ReadArr(O, TEXT("completedContracts"));
		C.Achievements = ReadArr(O, TEXT("achievements"));
		// M3.5: absent in v1/v2 saves -> 0 / empty (old career progress is kept as-is; stars simply start accumulating)
		C.TotalStars = FMath::Max(0, ReadInt(O, TEXT("totalStars"), 0));
		C.BestStars = FMath::Clamp(ReadInt(O, TEXT("bestStars"), 0), 0, 3);
		C.ThreeStarRuns = FMath::Max(0, ReadInt(O, TEXT("threeStarRuns"), 0));
		C.IntactStreak = FMath::Max(0, ReadInt(O, TEXT("intactStreak"), 0));
		C.BestIntactStreak = FMath::Max(0, ReadInt(O, TEXT("bestIntactStreak"), 0));
		C.ContractStars = ReadArr(O, TEXT("contractStars"));
		Out = C;
		return true;
	}
}

namespace ShanhaiCareer
{
	const TArray<FShanhaiContractDef>& Contracts()
	{
		static TArray<FShanhaiContractDef> List;
		if (List.Num() == 0)
		{
			auto Add = [](const TCHAR* Id, const TCHAR* Title, const TCHAR* Cargo, const TCHAR* Org, const TCHAR* Dst, bool bCanal, bool bHighway, float Km, int32 Base, int32 Clean, int32 Fuel, int32 MinLv, const TCHAR* Weather)
			{
				FShanhaiContractDef D; D.Id = Id; D.Title = Title; D.Cargo = Cargo; D.Origin = Org; D.Dest = Dst;
				D.bCanal = bCanal; D.bHighway = bHighway; D.DistanceKm = Km; D.BaseReward = Base; D.CleanBonus = Clean;
				D.FuelCost = Fuel; D.MinLevel = MinLv; D.Weather = Weather; D.bCoast = !bCanal && !bHighway && FString(Id) == TEXT("coast_run");
				D.bCity = !bCanal && !bHighway && (FString(Id) == TEXT("city_run") || FString(Id) == TEXT("city_night")); List.Add(D);
			};
			Add(TEXT("mtn_cold"), TEXT("山路冷链 · 鲜货直达"), TEXT("冷链鲜货 12.4 t"), TEXT("海港冷链仓"), TEXT("云岭配送中心"), false, false, 1.4f, 1680, 420, 110, 1, TEXT("Dusk"));
			Add(TEXT("hw_express"), TEXT("高速急件 · 山海高速"), TEXT("冷链急件 12.4 t"), TEXT("海港冷链仓"), TEXT("云岭配送中心"), false, true, 1.4f, 2100, 480, 140, 1, TEXT("Dusk"));
			Add(TEXT("canal_tea"), TEXT("水乡茶货 · 枫桥号"), TEXT("明前茶与瓷罐"), TEXT("柳浪渡口"), TEXT("枫桥码头"), true, false, 0.66f, 1280, 360, 0, 1, TEXT("Dusk"));
			Add(TEXT("hw_night"), TEXT("夜路建材 · 高速夜航"), TEXT("钢构件与防水卷材"), TEXT("海港冷链仓"), TEXT("云岭配送中心"), false, true, 1.4f, 2500, 520, 150, 2, TEXT("Night"));
			Add(TEXT("coast_run"), TEXT("海岸专线 · 海风鲜运"), TEXT("冰鲜海货 8.6 t"), TEXT("海港冷链仓"), TEXT("云岭配送中心"), false, false, 0.95f, 1900, 400, 90, 1, TEXT("Dusk"));
			// M2.3 city district: 山海城中心仓 → 滨江生鲜门店 (urban fresh delivery, 6th contract)
			Add(TEXT("city_run"), TEXT("山海城配 · 早班鲜达"), TEXT("城配生鲜 9.2 t"), TEXT("山海城中心仓"), TEXT("滨江生鲜门店"), false, false, 0.9f, 2200, 500, 100, 1, TEXT("Dusk"));
			// M3.4 content: 7th & 8th contracts appended at the end (indices 6/7 — existing 0..5 stay untouched for scripts/saves).
			//   hw_med    高速医送 · 恒温急件 — timed medical cold-chain express on 山海高速 (Lv.3; 80 s / +¥360; FragileColdChain, very overspeed-sensitive)
			//   city_night 山海城配 · 午夜鲜食 — timed night fresh-food city run on 山海城 (Lv.2; 85 s / +¥300; FragileColdChain, night-fresh cargo)
			Add(TEXT("hw_med"), TEXT("高速医送 · 恒温急件"), TEXT("疫苗与恒温试剂 6.8 t"), TEXT("海港冷链仓"), TEXT("云岭配送中心"), false, true, 1.4f, 2900, 650, 150, 3, TEXT("Dusk"));
			Add(TEXT("city_night"), TEXT("山海城配 · 午夜鲜食"), TEXT("鲜食便当与鲜乳 7.6 t"), TEXT("山海城中心仓"), TEXT("滨江生鲜门店"), false, false, 0.9f, 2600, 580, 100, 2, TEXT("Night"));
			// M3.2 timed contracts: express parcels & night construction must arrive within the time limit for a bonus.
			for (FShanhaiContractDef& D : List)
			{
				if (D.Id == TEXT("hw_express")) { D.TimeLimit = 90.f; D.TimeBonus = 280; }
				else if (D.Id == TEXT("hw_night")) { D.TimeLimit = 80.f; D.TimeBonus = 320; }
				else if (D.Id == TEXT("hw_med")) { D.TimeLimit = 80.f; D.TimeBonus = 360; }
				else if (D.Id == TEXT("city_night")) { D.TimeLimit = 85.f; D.TimeBonus = 300; }
			}
			// ---- M3 cargo profiles（数值见 docs/DESIGN_M3_CARGO.md §2.3；改数值请同步文档）----
			for (FShanhaiContractDef& D : List)
			{
				if (D.Id == TEXT("mtn_cold"))       { D.CargoType = EShanhaiCargoType::ColdChain;   D.CargoName = TEXT("鲜货"); D.Fragility = 0.00f; D.TempSensitivity = 1.00f; D.SafeSpeed = 16.0f; }
				else if (D.Id == TEXT("hw_express")) { D.CargoType = EShanhaiCargoType::Fragile;     D.CargoName = TEXT("急件"); D.Fragility = 1.00f; D.TempSensitivity = 0.00f; D.SafeSpeed = 0.f; }
				else if (D.Id == TEXT("canal_tea"))  { D.CargoType = EShanhaiCargoType::Fragile;     D.CargoName = TEXT("茶瓷"); D.Fragility = 0.80f; D.TempSensitivity = 0.00f; D.SafeSpeed = 0.f; }
				else if (D.Id == TEXT("hw_night"))   { D.CargoType = EShanhaiCargoType::General;     D.CargoName = TEXT("建材"); D.Fragility = 0.00f; D.TempSensitivity = 0.00f; D.SafeSpeed = 0.f; }
				else if (D.Id == TEXT("coast_run"))  { D.CargoType = EShanhaiCargoType::ColdChain;   D.CargoName = TEXT("海货"); D.Fragility = 0.00f; D.TempSensitivity = 0.80f; D.SafeSpeed = 16.0f; }
				else if (D.Id == TEXT("city_run"))   { D.CargoType = EShanhaiCargoType::FragileColdChain; D.CargoName = TEXT("鲜配"); D.Fragility = 0.35f; D.TempSensitivity = 0.80f; D.SafeSpeed = 16.0f; }
				// M3.4: 医送 = 温控+易碎 (超速 3.0%/s, 磕碰/急刹更痛); 夜鲜 = 温控+易碎但更耐受 (2.55%/s 超速, 轻碰损耗小)
				else if (D.Id == TEXT("hw_med"))     { D.CargoType = EShanhaiCargoType::FragileColdChain; D.CargoName = TEXT("医送"); D.Fragility = 0.45f; D.TempSensitivity = 1.00f; D.SafeSpeed = 16.0f; }
				else if (D.Id == TEXT("city_night")) { D.CargoType = EShanhaiCargoType::FragileColdChain; D.CargoName = TEXT("夜鲜"); D.Fragility = 0.30f; D.TempSensitivity = 0.85f; D.SafeSpeed = 16.0f; }
			}
			// =====================================================================================================
			//  M3.5 CONTENT EXPANSION (docs/CONTENT_PLAN.md) — 16 new contracts appended at indices 8..23.
			//  The 8 original contracts above are byte-for-byte untouched (id / order / reward / lock / time limit / cargo).
			//  Route mix: 山路 6 (1+5) · 山海高速 6 (3+3) · 山海海岸 6 (1+5) · 山海城配 5 (2+3) · 运河 1 (kept) = 24.
			//  Level ladder: Lv.2 x4, Lv.3 x3, Lv.4 x2, Lv.5 x1, Lv.6 x2, Lv.7 x1, Lv.8 x1, Lv.9 x1, Lv.10 x1.
			//  New cargo classes: TeaLeaf / Ceramic / Furniture / FreshFlower / Pharma / Electronics / HighValue / Seafood.
			//  Origin/Dest are display-only place names (山道茶驿 / 渔村码头 / 灯塔补给点); the physical scene follows the route flag
			//  exactly like the old contracts (mountain = StartMode(Truck), highway = StartHighway, coast = StartCoast, city = StartCity).
			//  Weather = shift flavour shown on the board (夜班); actual time-of-day stays the player's T toggle / Career.Weather.
			// =====================================================================================================
			// NB: `List` is a function-local static → it cannot be captured; the lambda uses it directly (no capture needed).
			auto AddRoad = [](const TCHAR* Id, const TCHAR* Title, const TCHAR* Cargo, const TCHAR* Org, const TCHAR* Dst, int32 Route, float Km, int32 Base, int32 Clean, int32 Fuel, int32 MinLv, const TCHAR* Weather, EShanhaiCargoType Type, const TCHAR* CargoName, float Frag, float Temp, float Safe, float TimeLimit, int32 TimeBonus)
			{
				FShanhaiContractDef D;
				D.Id = Id; D.Title = Title; D.Cargo = Cargo; D.Origin = Org; D.Dest = Dst;
				D.bCanal = (Route == 4); D.bHighway = (Route == 1); D.bCoast = (Route == 2); D.bCity = (Route == 3);
				D.DistanceKm = Km; D.BaseReward = Base; D.CleanBonus = Clean; D.FuelCost = Fuel; D.MinLevel = MinLv; D.Weather = Weather;
				D.TimeLimit = TimeLimit; D.TimeBonus = TimeBonus;
				D.CargoType = Type; D.CargoName = CargoName; D.Fragility = Frag; D.TempSensitivity = Temp; D.SafeSpeed = Safe;
				List.Add(D);
			};
			// ---- 山路 (indices 8..12) ----
			AddRoad(TEXT("mtn_tea"), TEXT("山道茶驿 · 明前茶急送"), TEXT("明前茶与防潮箱 5.6 t"), TEXT("海港冷链仓"), TEXT("山道茶驿"), 0, 1.4f, 2100, 520, 110, 2, TEXT("Dusk"), EShanhaiCargoType::TeaLeaf, TEXT("茶叶"), 0.95f, 0.30f, 17.0f, 0.f, 0);
			AddRoad(TEXT("mtn_ceramic"), TEXT("茶驿夜雨 · 瓷器轻运"), TEXT("手作青瓷与茶器 4.2 t"), TEXT("山道茶驿"), TEXT("云岭配送中心"), 0, 1.4f, 2700, 580, 110, 3, TEXT("Night"), EShanhaiCargoType::Ceramic, TEXT("瓷陶"), 1.25f, 0.0f, 0.f, 95.f, 330);
			AddRoad(TEXT("mtn_furn"), TEXT("云岭山居 · 实木家具"), TEXT("实木茶桌与柜架 11.8 t"), TEXT("海港冷链仓"), TEXT("云岭配送中心"), 0, 1.4f, 2450, 560, 110, 4, TEXT("Dusk"), EShanhaiCargoType::Furniture, TEXT("家具"), 0.12f, 0.0f, 0.f, 0.f, 0);
			AddRoad(TEXT("mtn_flower"), TEXT("山道花事 · 晨露鲜花"), TEXT("鲜切花与花泥 3.2 t"), TEXT("海港冷链仓"), TEXT("山道茶驿"), 0, 1.4f, 3350, 680, 110, 6, TEXT("Dusk"), EShanhaiCargoType::FreshFlower, TEXT("鲜花"), 0.25f, 0.55f, 17.0f, 145.f, 360);
			AddRoad(TEXT("mtn_pharma"), TEXT("高山药运 · 恒温试剂"), TEXT("低温试剂与医疗样本 3.8 t"), TEXT("海港冷链仓"), TEXT("云岭配送中心"), 0, 1.4f, 4300, 820, 120, 8, TEXT("Night"), EShanhaiCargoType::Pharma, TEXT("医药"), 0.55f, 1.30f, 15.0f, 150.f, 420);
			// ---- 山海高速 (indices 13..15) ----
			AddRoad(TEXT("hw_elec"), TEXT("电子专线 · 精密仪运"), TEXT("电子模组与仪器箱 6.4 t"), TEXT("海港冷链仓"), TEXT("云岭配送中心"), 1, 1.4f, 2300, 500, 140, 2, TEXT("Dusk"), EShanhaiCargoType::Electronics, TEXT("电子"), 0.90f, 0.0f, 0.f, 0.f, 0);
			AddRoad(TEXT("hw_precision"), TEXT("精密仪器 · 恒温专运"), TEXT("精密仪器与高值模组 5.2 t"), TEXT("海港冷链仓"), TEXT("云岭配送中心"), 1, 1.4f, 3600, 720, 160, 5, TEXT("Dusk"), EShanhaiCargoType::HighValue, TEXT("高值"), 1.15f, 0.20f, 16.0f, 90.f, 380);
			AddRoad(TEXT("hw_night_med"), TEXT("夜航冷链 · 试剂急送"), TEXT("临床试剂与冷链血样 5.8 t"), TEXT("海港冷链仓"), TEXT("云岭配送中心"), 1, 1.4f, 4700, 900, 160, 9, TEXT("Night"), EShanhaiCargoType::Pharma, TEXT("医药"), 0.50f, 1.25f, 15.0f, 95.f, 480);
			// ---- 山海海岸 (indices 16..20) ----
			AddRoad(TEXT("coast_seafood"), TEXT("渔村码头 · 冰鲜直送"), TEXT("冰鲜海产与碎冰 8.8 t"), TEXT("海港冷链仓"), TEXT("渔村码头"), 2, 0.95f, 2000, 440, 90, 2, TEXT("Dusk"), EShanhaiCargoType::Seafood, TEXT("冰鲜"), 0.0f, 1.10f, 15.0f, 0.f, 0);
			AddRoad(TEXT("coast_lighthouse"), TEXT("渔港夜运 · 灯塔补给"), TEXT("灯塔柴油与补给箱 9.6 t"), TEXT("渔村码头"), TEXT("灯塔补给点"), 2, 0.95f, 2550, 560, 95, 3, TEXT("Night"), EShanhaiCargoType::General, TEXT("补给"), 0.0f, 0.0f, 0.f, 100.f, 300);
			AddRoad(TEXT("coast_highvalue"), TEXT("渔港精品 · 高值冷链"), TEXT("高值海产礼盒与干鲍 2.4 t"), TEXT("海港冷链仓"), TEXT("渔村码头"), 2, 0.95f, 3000, 640, 95, 4, TEXT("Dusk"), EShanhaiCargoType::HighValue, TEXT("高值"), 1.15f, 0.20f, 16.0f, 110.f, 360);
			AddRoad(TEXT("coast_elec"), TEXT("灯塔夜航 · 电子仪器"), TEXT("船载电子与导航仪 4.6 t"), TEXT("海港冷链仓"), TEXT("灯塔补给点"), 2, 0.95f, 4000, 780, 100, 7, TEXT("Night"), EShanhaiCargoType::Electronics, TEXT("电子"), 0.90f, 0.0f, 0.f, 100.f, 420);
			AddRoad(TEXT("coast_feast"), TEXT("渔港夜运 · 冰鲜盛宴"), TEXT("深冷冰鲜与活鲜箱 10.2 t"), TEXT("海港冷链仓"), TEXT("渔村码头"), 2, 0.95f, 5200, 980, 110, 10, TEXT("Night"), EShanhaiCargoType::Seafood, TEXT("冰鲜"), 0.0f, 1.25f, 14.0f, 105.f, 520);
			// ---- 山海城配 (indices 21..23) ----
			AddRoad(TEXT("city_super"), TEXT("山海城配 · 商超补货"), TEXT("商超货架与日用百货 10.6 t"), TEXT("山海城中心仓"), TEXT("滨江生鲜门店"), 3, 0.9f, 2300, 520, 100, 2, TEXT("Dusk"), EShanhaiCargoType::General, TEXT("百货"), 0.0f, 0.0f, 0.f, 0.f, 0);
			AddRoad(TEXT("city_flower"), TEXT("滨江夜市 · 鲜花首班"), TEXT("鲜切花与夜市花束 3.4 t"), TEXT("山海城中心仓"), TEXT("滨江生鲜门店"), 3, 0.9f, 2600, 580, 100, 3, TEXT("Dusk"), EShanhaiCargoType::FreshFlower, TEXT("鲜花"), 0.25f, 0.55f, 17.0f, 95.f, 320);
			AddRoad(TEXT("city_pharma"), TEXT("城配药房 · 恒温即达"), TEXT("药房冷链与疫苗 4.8 t"), TEXT("山海城中心仓"), TEXT("滨江生鲜门店"), 3, 0.9f, 3500, 700, 100, 6, TEXT("Night"), EShanhaiCargoType::Pharma, TEXT("医药"), 0.55f, 1.30f, 15.0f, 90.f, 360);
		}
		return List;
	}

	const FShanhaiContractDef* FindContract(const FString& Id)
	{
		for (const FShanhaiContractDef& D : Contracts()) { if (D.Id == Id) return &D; }
		return nullptr;
	}

	const TArray<FShanhaiCargoClassDef>& CargoClasses()
	{
		static TArray<FShanhaiCargoClassDef> Classes;
		if (Classes.Num() == 0)
		{
			auto AddClass = [](EShanhaiCargoType Type, const TCHAR* Id, const TCHAR* Name, const TCHAR* Trait)
			{
				FShanhaiCargoClassDef C;
				C.Type = Type; C.Id = Id; C.Name = Name; C.Trait = Trait; C.Color = ShanhaiCargo::TypeColor(Type);
				Classes.Add(C);
			};
			AddClass(EShanhaiCargoType::General, TEXT("general"), TEXT("重货普运"), TEXT("重货 · 不怕颠簸，只怕硬撞"));
			AddClass(EShanhaiCargoType::Fragile, TEXT("fragile"), TEXT("易碎急件"), TEXT("易碎 · 忌急刹、急转、磕碰"));
			AddClass(EShanhaiCargoType::ColdChain, TEXT("coldchain"), TEXT("冷链温控"), TEXT("温控 · 持续超速则冷机升温"));
			AddClass(EShanhaiCargoType::FragileColdChain, TEXT("freshcold"), TEXT("鲜配温控易碎"), TEXT("温控 + 易碎 · 既要控速又要稳"));
			AddClass(EShanhaiCargoType::Ceramic, TEXT("ceramic"), TEXT("瓷陶器皿"), TEXT("极高易碎 · 最忌急刹、急转与磕碰"));
			AddClass(EShanhaiCargoType::HighValue, TEXT("highvalue"), TEXT("高值精密"), TEXT("易碎 + 轻度温控 · 运费高、容错低"));
			AddClass(EShanhaiCargoType::Pharma, TEXT("pharma"), TEXT("医药试剂"), TEXT("恒温 + 易碎 · 最严温控线"));
			AddClass(EShanhaiCargoType::FreshFlower, TEXT("freshflower"), TEXT("时令鲜花"), TEXT("时效 + 轻度温控 · 限时单常客"));
			AddClass(EShanhaiCargoType::Furniture, TEXT("furniture"), TEXT("实木家具"), TEXT("重货 · 极低易碎，几乎只怕硬撞"));
			AddClass(EShanhaiCargoType::TeaLeaf, TEXT("tealeaf"), TEXT("明前茶叶"), TEXT("易碎 + 轻度防潮 · 怕震又怕闷"));
			AddClass(EShanhaiCargoType::Seafood, TEXT("seafood"), TEXT("深冷冰鲜"), TEXT("强温控 · 冷链要求最高"));
			AddClass(EShanhaiCargoType::Electronics, TEXT("electronics"), TEXT("精密电子"), TEXT("易碎 · 怕震怕磕，无温控"));
		}
		return Classes;
	}

	const FShanhaiCargoClassDef* FindCargoClass(EShanhaiCargoType Type)
	{
		for (const FShanhaiCargoClassDef& C : CargoClasses()) { if (C.Type == Type) return &C; }
		return nullptr;
	}

	int32 RouteGroupOf(const FShanhaiContractDef& D)
	{
		return D.bCanal ? RouteCanal : (D.bHighway ? RouteHighway : (D.bCoast ? RouteCoast : (D.bCity ? RouteCity : RouteMountain)));
	}

	const TCHAR* RouteLineName(int32 Group)
	{
		switch (Group)
		{
		case RouteHighway: return TEXT("山海高速");
		case RouteCoast: return TEXT("山海海岸");
		case RouteCity: return TEXT("山海城配");
		case RouteCanal: return TEXT("水乡支线");
		default: return TEXT("山路专线");
		}
	}

	const TCHAR* RouteShortName(int32 Group)
	{
		switch (Group)
		{
		case RouteHighway: return TEXT("高速");
		case RouteCoast: return TEXT("海岸");
		case RouteCity: return TEXT("城市");
		case RouteCanal: return TEXT("运河");
		default: return TEXT("山路");
		}
	}

	FString StarString(int32 Stars)
	{
		FString S;
		for (int32 i = 0; i < MaxStarsPerRun; ++i) S += (i < Stars) ? TEXT("★") : TEXT("☆");
		return S;
	}

	int32 BestStarsFor(const FShanhaiCareer& C, const FString& ContractId)
	{
		for (const FString& Record : C.ContractStars)
		{
			FString Id, Num;
			if (Record.Split(TEXT("|"), &Id, &Num) && Id == ContractId)
			{
				return FMath::Clamp(FCString::Atoi(*Num), 0, MaxStarsPerRun);
			}
		}
		return 0;
	}

	int32 CountNightOrTimedRuns(const FShanhaiCareer& C)
	{
		int32 Count = 0;
		for (const FString& DoneId : C.CompletedContracts)
		{
			const FShanhaiContractDef* D = FindContract(DoneId);
			if (D && (D->TimeLimit > 0.f || D->Weather == TEXT("Night"))) Count++;
		}
		return Count;
	}

	int32 CompletedRouteMask(const FShanhaiCareer& C)
	{
		int32 Mask = 0;
		for (const FString& DoneId : C.CompletedContracts)
		{
			const FShanhaiContractDef* D = FindContract(DoneId);
			if (D && !D->bCanal) Mask |= (1 << RouteGroupOf(*D));
		}
		return Mask;
	}

	const TArray<TPair<FString, FString>>& Achievements()
	{
		static TArray<TPair<FString, FString>> A;
		if (A.Num() == 0)
		{
			A.Emplace(TEXT("first_job"), TEXT("首单启程"));
			A.Emplace(TEXT("clean5"), TEXT("零剐蹭 × 5"));
			A.Emplace(TEXT("expressway"), TEXT("高速初体验"));
			A.Emplace(TEXT("canal_clean"), TEXT("三桥零磕碰"));
			A.Emplace(TEXT("level5"), TEXT("联运新星 Lv.5"));
			A.Emplace(TEXT("fleet"), TEXT("车队初成"));
			A.Emplace(TEXT("capital50k"), TEXT("资产五万"));
			A.Emplace(TEXT("veteran10"), TEXT("老司机 × 10 趟"));
			// ---- M3.5: 4 new achievements (old 8 ids / conditions untouched) ----
			A.Emplace(TEXT("star_collector"), TEXT("星耀山海"));
			A.Emplace(TEXT("all_routes"), TEXT("四线通达"));
			A.Emplace(TEXT("clean_chain"), TEXT("连洁三连"));
			A.Emplace(TEXT("night_owl"), TEXT("夜航常客"));
		}
		return A;
	}

	const TCHAR* BrandName(int32 Brand)
	{
		switch (Brand % 3)
		{
		case 1: return TEXT("雾青");
		case 2: return TEXT("松绿");
		default: return TEXT("山海橙");
		}
	}

	const TCHAR* WeatherName(int32 Weather)
	{
		switch (Weather & 3)
		{
		case 1: return TEXT("正午");
		case 2: return TEXT("阴雨");
		case 3: return TEXT("夜晚");
		default: return TEXT("黄昏");
		}
	}

	const TCHAR* WeatherDesc(int32 Weather)
	{
		switch (Weather & 3)
		{
		case 1: return TEXT("高照日光 · 通透山谷与清亮路面");
		case 2: return TEXT("铅灰云层 · 雨雾压低能见度 · 出车运费 +10%");
		case 3: return TEXT("蓝调月夜 · 车灯与路灯下的赶路时刻 · 出车运费 +10%");
		default: return TEXT("金色黄昏 · 默认的山海暮色");
		}
	}

	FShanhaiCareer Defaults()
	{
		FShanhaiCareer C;
		C.Trucks = { TEXT("SH-0427 山海重卡 · 6×4 冷链牵引车") };
		C.Garages = { TEXT("海港车场 · 冷链仓") };
		C.UnlockedRoutes = { TEXT("mtn_cold"), TEXT("hw_express"), TEXT("canal_tea") };
		return C;
	}

	FShanhaiCareer LoadOrMigrate(const FString& SavedDir, int32 LegacyMoney, int32 LegacyTruckRuns, int32 LegacyCanalRuns, float LegacyBestTruck, float LegacyBestCanal, FLoadReport* OutReport)
	{
		// M5.2 recovery order: valid main -> valid .bak (restored atomically) -> defaults + legacy shanhai_save.txt.
		// A corrupt main is always copied to shanhai_career.json.corrupt BEFORE anything is rewritten, and a corrupt
		// payload is never rotated over a good .bak. When the main is missing but a valid .bak exists (e.g. a crash or
		// manual delete between writes), the backup is restored instead of silently starting a fresh company.
		FLoadReport Report;
		const FString File = CareerFile(SavedDir);
		const FString Bak = File + TEXT(".bak");
		const FString Corrupt = File + TEXT(".corrupt");
		const FFileHelper::EEncodingOptions Enc = FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM;

		auto TryRestoreFromBackup = [&](FShanhaiCareer& OutCareer) -> bool
		{
			FString BakRaw;
			FString BakWhy;
			if (!FFileHelper::LoadFileToString(BakRaw, *Bak)) return false;
			if (!ParseCareer(BakRaw, OutCareer, BakWhy))
			{
				Report.bHadCorruptData = true;
				UE_LOG(LogTemp, Warning, TEXT("[Shanhai] Save backup unusable (%s): %s"), *Bak, *BakWhy);
				return false;
			}
			const FString Tmp = File + TEXT(".tmp");
			const bool bOk = FFileHelper::SaveStringToFile(BakRaw, *Tmp, Enc) && ReplaceFileAtomic(Tmp, File);
			if (!bOk)
			{
				IFileManager::Get().Delete(*Tmp, false, true, true);
			}
			UE_LOG(LogTemp, Display, TEXT("[Shanhai] Save recovered from backup: %s -> %s (%s)"), *Bak, *File, bOk ? TEXT("ok") : TEXT("restore write FAILED; serving backup in memory"));
			Report.bRecoveredFromBackup = bOk;
			Report.Note = bOk ? TEXT("restored from .bak") : TEXT("backup read ok but restore write failed");
			return true;
		};

		FString Raw;
		if (FFileHelper::LoadFileToString(Raw, *File))
		{
			FShanhaiCareer C;
			FString Why;
			if (ParseCareer(Raw, C, Why))
			{
				if (OutReport) *OutReport = Report;
				return C;
			}
			// main is corrupt / has illegal fields
			Report.bHadCorruptData = true;
			Report.Note = FString::Printf(TEXT("main invalid: %s"), *Why);
			Report.bPreservedCorrupt = FFileHelper::SaveStringToFile(Raw, *Corrupt, Enc);
			UE_LOG(LogTemp, Warning, TEXT("[Shanhai] Save corrupt: %s (%s); original preserved -> %s (%s)"),
				*File, *Why, *Corrupt, Report.bPreservedCorrupt ? TEXT("ok") : TEXT("COPY FAILED"));
			FShanhaiCareer Recovered;
			if (TryRestoreFromBackup(Recovered))
			{
				if (OutReport) *OutReport = Report;
				return Recovered;
			}
			UE_LOG(LogTemp, Warning, TEXT("[Shanhai] Save corrupt and no usable backup; falling back to defaults/legacy"));
		}
		else
		{
			// no main save: recover from a valid backup if present, otherwise first run / deleted save -> migrate legacy
			FShanhaiCareer Recovered;
			if (TryRestoreFromBackup(Recovered))
			{
				if (Report.bRecoveredFromBackup) Report.Note = TEXT("main missing; restored from .bak");
				if (OutReport) *OutReport = Report;
				return Recovered;
			}
			Report.Note = Report.bHadCorruptData ? TEXT("main missing; backup corrupt") : TEXT("no save yet");
		}

		// First run / deleted save / unrecoverable corrupt save: start from defaults and migrate the legacy
		// shanhai_save.txt progress so nothing is lost. Save() writes atomically and never rotates corrupt bytes.
		FShanhaiCareer C = Defaults();
		C.Money = FMath::Max(LegacyMoney, C.Money);
		C.TruckRuns = LegacyTruckRuns;
		C.CanalRuns = LegacyCanalRuns;
		C.BestTruck = LegacyBestTruck;
		C.BestCanal = LegacyBestCanal;
		Report.bMigratedLegacy = true;
		const bool bSaved = Save(SavedDir, C);
		UE_LOG(LogTemp, Display, TEXT("[Shanhai] Save fresh career from defaults/legacy (%s): money=%d truckRuns=%d canalRuns=%d write=%s"),
			*Report.Note, C.Money, C.TruckRuns, C.CanalRuns, bSaved ? TEXT("ok") : TEXT("FAILED"));
		if (OutReport) *OutReport = Report;
		return C;
	}

	bool Save(const FString& SavedDir, const FShanhaiCareer& C)
	{
		// M5.2: (1) serialize + validate the payload (a bad state must never touch the existing save),
		// (2) rotate the currently valid main into shanhai_career.json.bak, (3) write shanhai_career.json.tmp in the
		// same folder, (4) atomically replace the main with the tmp file. Returns false on failure for caller toasts.
		const FString File = CareerFile(SavedDir);
		const FString Bak = File + TEXT(".bak");
		const FString Tmp = File + TEXT(".tmp");
		const FFileHelper::EEncodingOptions Enc = FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM;
		TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
		O->SetNumberField(TEXT("version"), C.Version);
		O->SetStringField(TEXT("company"), C.CompanyName);
		O->SetNumberField(TEXT("brand"), C.Brand);
		O->SetNumberField(TEXT("weather"), C.Weather);
		O->SetNumberField(TEXT("onboarding"), C.Onboarding); // M3.3: first-run onboarding seen
		O->SetNumberField(TEXT("quality"), C.Quality);       // M3.3: settings — 0 High / 1 Medium / 2 Low
		O->SetNumberField(TEXT("volume"), C.Volume);         // M3.3: settings — master volume 0..100
		O->SetNumberField(TEXT("money"), C.Money);
		O->SetNumberField(TEXT("xp"), C.XP);
		O->SetNumberField(TEXT("level"), C.Level);
		O->SetStringField(TEXT("activeContract"), C.ActiveContract);
		WriteArr(O, TEXT("trucks"), C.Trucks);
		WriteArr(O, TEXT("garages"), C.Garages);
		WriteArr(O, TEXT("drivers"), C.Drivers);
		O->SetNumberField(TEXT("upPower"), C.UpPower);
		O->SetNumberField(TEXT("upTank"), C.UpTank);
		O->SetNumberField(TEXT("upComfort"), C.UpComfort);
		WriteArr(O, TEXT("unlockedRoutes"), C.UnlockedRoutes);
		O->SetNumberField(TEXT("truckRuns"), C.TruckRuns);
		O->SetNumberField(TEXT("highwayRuns"), C.HighwayRuns);
		O->SetNumberField(TEXT("canalRuns"), C.CanalRuns);
		O->SetNumberField(TEXT("cleanRuns"), C.CleanRuns);
		O->SetNumberField(TEXT("cleanStreak"), C.CleanStreak);
		O->SetNumberField(TEXT("bestStreak"), C.BestStreak);
		O->SetNumberField(TEXT("totalHits"), C.TotalHits);
		O->SetNumberField(TEXT("totalKm"), C.TotalKm);
		O->SetNumberField(TEXT("bestTruck"), C.BestTruck);
		O->SetNumberField(TEXT("bestCanal"), C.BestCanal);
		// M3.5 stars / streaks (optional on read -> old saves default to 0; Version 3)
		O->SetNumberField(TEXT("totalStars"), C.TotalStars);
		O->SetNumberField(TEXT("bestStars"), C.BestStars);
		O->SetNumberField(TEXT("threeStarRuns"), C.ThreeStarRuns);
		O->SetNumberField(TEXT("intactStreak"), C.IntactStreak);
		O->SetNumberField(TEXT("bestIntactStreak"), C.BestIntactStreak);
		WriteArr(O, TEXT("completedContracts"), C.CompletedContracts);
		WriteArr(O, TEXT("achievements"), C.Achievements);
		WriteArr(O, TEXT("contractStars"), C.ContractStars);
		FString Out;
		{
			TSharedRef<TJsonWriter<>> Writer = TJsonWriterFactory<>::Create(&Out);
			FJsonSerializer::Serialize(O, Writer);
		}
		// (1) validate what we are about to write (same strict reader as LoadOrMigrate: catches NaN/negative/out-of-range)
		{
			FShanhaiCareer Check;
			FString Why;
			if (!ParseCareer(Out, Check, Why))
			{
				UE_LOG(LogTemp, Error, TEXT("[Shanhai] Save failed: payload rejected by validation (%s); previous save untouched"), *Why);
				return false;
			}
		}
		// (2) back up the current main only when it is a valid career save (never rotate corrupt bytes over a good .bak)
		FString PrevRaw;
		if (FFileHelper::LoadFileToString(PrevRaw, *File))
		{
			FShanhaiCareer Prev;
			FString Why;
			if (ParseCareer(PrevRaw, Prev, Why))
			{
				const FString BakTmp = Bak + TEXT(".tmp");
				if (FFileHelper::SaveStringToFile(PrevRaw, *BakTmp, Enc) && ReplaceFileAtomic(BakTmp, Bak))
				{
					UE_LOG(LogTemp, Display, TEXT("[Shanhai] Save backup: %s -> %s (%d chars)"), *File, *Bak, PrevRaw.Len());
				}
				else
				{
					// The new save is still written atomically below; the previous .bak (if any) stays untouched.
					IFileManager::Get().Delete(*BakTmp, false, true, true);
					UE_LOG(LogTemp, Warning, TEXT("[Shanhai] Save warning: backup rotation to %s failed; previous .bak kept"), *Bak);
				}
			}
			else
			{
				UE_LOG(LogTemp, Warning, TEXT("[Shanhai] Save warning: existing main is corrupt (%s); .bak left untouched"), *Why);
			}
		}
		// (3) write the complete payload to a same-folder temp file
		if (!FFileHelper::SaveStringToFile(Out, *Tmp, Enc))
		{
			IFileManager::Get().Delete(*Tmp, false, true, true);
			UE_LOG(LogTemp, Error, TEXT("[Shanhai] Save failed: cannot write temp file %s; previous save untouched"), *Tmp);
			return false;
		}
		// (4) tmp -> main
		if (!ReplaceFileAtomic(Tmp, File))
		{
			IFileManager::Get().Delete(*Tmp, false, true, true);
			UE_LOG(LogTemp, Error, TEXT("[Shanhai] Save failed: atomic replace %s -> %s failed; previous save untouched"), *Tmp, *File);
			return false;
		}
		UE_LOG(LogTemp, Display, TEXT("[Shanhai] Save ok: %s (%d chars)"), *File, Out.Len());
		return true;
	}

	bool IsAchievementUnlocked(const FShanhaiCareer& C, const FString& Id)
	{
		return C.Achievements.Contains(Id);
	}

	FRunOutcome ApplyRun(FShanhaiCareer& C, const FString& ContractId, bool bCanal, bool bHighway, int32 Hits, float Elapsed, float FuelLeft, float HullOrCondition, float CargoIntegrity)
	{
		FRunOutcome Out;
		const FShanhaiContractDef* D = FindContract(ContractId);
		const int32 DefBase = bCanal ? 1280 : 1680;
		Out.XPBefore = C.XP; Out.LevelBefore = C.Level;
		Out.BaseReward = D ? D->BaseReward : DefBase;
		int32 CleanFull = D ? D->CleanBonus : (bCanal ? 360 : 420);
		CleanFull = FMath::RoundToInt((float)CleanFull * (1.f + 0.08f * (float)C.UpComfort));
		Out.CleanBonus = (Hits == 0) ? CleanFull : (Hits <= 2 ? CleanFull / 3 : 0);
		Out.DriverIncome = C.Drivers.Num() * 260;
		Out.GarageBonus = (C.Garages.Num() >= 2) ? FMath::RoundToInt(0.08f * (float)(Out.BaseReward + Out.CleanBonus)) : 0;
		// M3.2 risk premium: dispatching in rain or at night pays +10% base freight.
		Out.WeatherBonus = (C.Weather == 2 || C.Weather == 3) ? FMath::RoundToInt(0.10f * (float)Out.BaseReward) : 0;
		// M3.2 timed dispatch: early delivery within the limit pays a flat bonus.
		Out.bTimeMet = D && D->TimeLimit > 0.f && Elapsed <= D->TimeLimit;
		Out.TimeBonus = Out.bTimeMet ? D->TimeBonus : 0;
		// M3.2 eco-driving: keep at least 78% fuel in the tank on a truck run for a flat smooth-driving bonus.
		Out.EcoBonus = (!bCanal && FuelLeft >= 0.78f) ? 120 : 0;
		// M3.2 clean streak: every consecutive clean arrival is worth +40, capped at 5 in a row (+200); any hit resets it.
		C.CleanStreak = (Hits == 0) ? (C.CleanStreak + 1) : 0;
		Out.CleanStreak = C.CleanStreak;
		Out.StreakBonus = FMath::Min(C.CleanStreak, 5) * 40;
		C.BestStreak = FMath::Max(C.BestStreak, C.CleanStreak);
		// M3 cargo settlement：完好档不扣款 ⇒ 既有自动演示 reward 逐分不变（只扣不加，扣款不进任何百分比基数）。
		Out.CargoPct = ShanhaiCargo::PctOf(CargoIntegrity);
		Out.CargoGrade = ShanhaiCargo::GradeOfPct(Out.CargoPct);
		Out.CargoPenalty = FMath::RoundToInt(ShanhaiCargo::PenaltyRate(Out.CargoGrade) * (float)Out.BaseReward);
		// ---- M3.5 three-star rating (purely additive; the Reward formula below is unchanged, so every old settle amount holds) ----
		// ★ 完好: cargo >= 95% · ★ 时效: timed contract arrives within its limit; untimed = smooth/eco driving (>=78% fuel left;
		// canal has no fuel bonus so it uses a hitless arrival) · ★ 洁净: Hits == 0.
		Out.bStarCargo = Out.CargoPct >= ShanhaiCargo::StarCargoMinPct;
		Out.bStarTime = (D && D->TimeLimit > 0.f) ? Out.bTimeMet : (bCanal ? (Hits == 0) : (Out.EcoBonus > 0));
		Out.bStarClean = (Hits == 0);
		Out.Stars = (Out.bStarCargo ? 1 : 0) + (Out.bStarTime ? 1 : 0) + (Out.bStarClean ? 1 : 0);
		Out.TotalStarsBefore = C.TotalStars;
		Out.Reward = Out.BaseReward + Out.CleanBonus + Out.GarageBonus + Out.WeatherBonus + Out.TimeBonus + Out.EcoBonus + Out.StreakBonus - Out.CargoPenalty;

		C.Money += Out.Reward + Out.DriverIncome;
		if (bCanal) { C.CanalRuns++; if (Elapsed >= 20.f) C.BestCanal = (C.BestCanal <= 0.f) ? Elapsed : FMath::Min(C.BestCanal, Elapsed); }
		else
		{
			C.TruckRuns++;
			if (bHighway) C.HighwayRuns++;
			if (Elapsed >= 20.f) C.BestTruck = (C.BestTruck <= 0.f) ? Elapsed : FMath::Min(C.BestTruck, Elapsed);
		}
		C.TotalHits += FMath::Max(0, Hits);
		if (Hits == 0) C.CleanRuns++;
		const float Km = D ? D->DistanceKm : (bCanal ? 0.66f : 1.4f);
		C.TotalKm += Km;
		C.CompletedContracts.Add(ContractId);

		// ---- M3.5 stars / intact streak (consecutive cargo >= 95%) / per-contract personal best ("id|stars") ----
		C.TotalStars += Out.Stars;
		Out.TotalStarsAfter = C.TotalStars;
		C.BestStars = FMath::Max(C.BestStars, Out.Stars);
		if (Out.Stars == ShanhaiCareer::MaxStarsPerRun) C.ThreeStarRuns++;
		C.IntactStreak = Out.bStarCargo ? (C.IntactStreak + 1) : 0;
		C.BestIntactStreak = FMath::Max(C.BestIntactStreak, C.IntactStreak);
		if (Out.Stars > BestStarsFor(C, ContractId))
		{
			bool bFound = false;
			for (FString& Record : C.ContractStars)
			{
				FString Id, Num;
				if (Record.Split(TEXT("|"), &Id, &Num) && Id == ContractId)
				{
					Record = FString::Printf(TEXT("%s|%d"), *ContractId, Out.Stars);
					bFound = true;
					break;
				}
			}
			if (!bFound) C.ContractStars.Add(FString::Printf(TEXT("%s|%d"), *ContractId, Out.Stars));
		}

		// XP / company level (progressive: 600 * level per level)
		const float Gain = 100.f + (Hits == 0 ? 80.f : 0.f) + Km * 20.f + (bHighway ? 20.f : 0.f);
		C.XP += Gain;
		while (C.Level < ShanhaiCareer::MaxLevel && C.XP >= 600.f * (float)C.Level)
		{
			C.XP -= 600.f * (float)C.Level;
			C.Level++;
		}
		Out.XPAfter = Gain;
		Out.LevelAfter = C.Level;

		// achievements
		auto Unlock = [&](const TCHAR* Id)
		{
			if (!C.Achievements.Contains(Id))
			{
				C.Achievements.Add(Id);
				for (const TPair<FString, FString>& A : Achievements()) { if (A.Key == Id) Out.NewAchievements.Add(A.Value); }
			}
		};
		const int32 Done = C.TruckRuns + C.CanalRuns;
		if (Done >= 1) Unlock(TEXT("first_job"));
		if (C.CleanRuns >= 5) Unlock(TEXT("clean5"));
		if (C.HighwayRuns >= 1) Unlock(TEXT("expressway"));
		if (bCanal && Hits == 0) Unlock(TEXT("canal_clean"));
		if (Done >= 10) Unlock(TEXT("veteran10"));
		// ---- M3.5: 4 new achievements (old 8 rules above are untouched) ----
		if (C.TotalStars >= 15) Unlock(TEXT("star_collector"));
		if ((CompletedRouteMask(C) & 0xF) == 0xF) Unlock(TEXT("all_routes")); // 山路 | 高速 | 海岸 | 城市 each >= 1
		if (C.IntactStreak >= 3) Unlock(TEXT("clean_chain"));
		if (CountNightOrTimedRuns(C) >= 3) Unlock(TEXT("night_owl"));
		for (const FString& T : EvaluateMeta(C)) { if (!Out.NewAchievements.Contains(T)) Out.NewAchievements.Add(T); }
		return Out;
	}

	TArray<FString> EvaluateMeta(FShanhaiCareer& C)
	{
		TArray<FString> NewTitles;
		auto Unlock = [&](const TCHAR* Id)
		{
			if (!C.Achievements.Contains(Id))
			{
				C.Achievements.Add(Id);
				for (const TPair<FString, FString>& A : Achievements()) { if (A.Key == Id) NewTitles.Add(A.Value); }
			}
		};
		if (C.Level >= 5) Unlock(TEXT("level5"));
		if (C.Trucks.Num() >= 2 || C.Garages.Num() >= 2) Unlock(TEXT("fleet"));
		if (C.Money >= 50000) Unlock(TEXT("capital50k"));
		return NewTitles;
	}

	FString DebugSummary(const FShanhaiCareer& C)
	{
		return FString::Printf(TEXT("company=%s money=%d lv=%d xp=%.0f/%.0f trucks=%d garages=%d drivers=%d runs=%d(truck %d/hw %d/canal %d) clean=%d streak=%d/%d ach=%d/%d km=%.1f stars=%d best=%d three=%d intact=%d/%d"),
			*C.CompanyName, C.Money, C.Level, C.XP, C.XPForNextLevel(), C.Trucks.Num(), C.Garages.Num(), C.Drivers.Num(),
			C.TruckRuns + C.CanalRuns, C.TruckRuns, C.HighwayRuns, C.CanalRuns, C.CleanRuns, C.CleanStreak, C.BestStreak, C.Achievements.Num(), Achievements().Num(), C.TotalKm,
			C.TotalStars, C.BestStars, C.ThreeStarRuns, C.IntactStreak, C.BestIntactStreak);
	}
}
