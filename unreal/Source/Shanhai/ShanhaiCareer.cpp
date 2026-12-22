// Copyright (c) 2026 Shanhai Between. All Rights Reserved.
// Career / meta-game state (M1): JSON persistence, contract catalog, rewards, XP/levels, achievements.
#include "ShanhaiCareer.h"
#include "ShanhaiCompany.h"
#include "ShanhaiExplore.h"
#include "ShanhaiMarket.h"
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
	bool ReadBool(const TSharedPtr<FJsonObject>& O, const TCHAR* Key, bool Def)
	{
		bool V = false;
		return (O.IsValid() && O->TryGetBoolField(Key, V)) ? V : Def;
	}
	FString SanitizePipe(const FString& S) { FString T = S; T.ReplaceInline(TEXT("|"), TEXT("/")); return T; }

	TArray<int32> ReadIntArr(const TSharedPtr<FJsonObject>& O, const TCHAR* Key)
	{
		TArray<int32> Out;
		const TArray<TSharedPtr<FJsonValue>>* V = nullptr;
		if (O.IsValid() && O->TryGetArrayField(Key, V) && V)
		{
			for (const auto& E : *V) { if (E.IsValid() && E->Type == EJson::Number) Out.Add(FMath::RoundToInt(E->AsNumber())); }
		}
		return Out;
	}

	// ---------------- M5 v5 nested serialization (tractor units / trailers / driver states / orders / ledger / resume) ----------------
	void WriteTractorUnits(const TSharedRef<FJsonObject>& O, const TArray<FTractorUnit>& A)
	{
		TArray<TSharedPtr<FJsonValue>> V;
		for (const FTractorUnit& U : A)
		{
			TSharedRef<FJsonObject> X = MakeShared<FJsonObject>();
			X->SetStringField(TEXT("uid"), U.Uid); X->SetStringField(TEXT("model"), U.ModelId); X->SetStringField(TEXT("plate"), U.Plate);
			X->SetStringField(TEXT("city"), U.CityId); X->SetStringField(TEXT("driverId"), U.DriverId); X->SetBoolField(TEXT("bPlayer"), U.bPlayer);
			X->SetNumberField(TEXT("condition"), U.Condition); X->SetNumberField(TEXT("boughtPrice"), U.BoughtPrice);
			X->SetNumberField(TEXT("odometerKm"), U.OdometerKm); X->SetNumberField(TEXT("boughtGameMin"), (double)U.BoughtGameMin); X->SetBoolField(TEXT("bUsed"), U.bUsed);
			V.Add(MakeShared<FJsonValueObject>(X));
		}
		O->SetArrayField(TEXT("tractorUnits"), V);
	}
	void ReadTractorUnits(const TSharedPtr<FJsonObject>& O, TArray<FTractorUnit>& A)
	{
		const TArray<TSharedPtr<FJsonValue>>* V = nullptr;
		if (!O.IsValid() || !O->TryGetArrayField(TEXT("tractorUnits"), V) || !V) return;
		for (const auto& E : *V)
		{
			if (!E.IsValid() || E->Type != EJson::Object) continue;
			const TSharedPtr<FJsonObject> X = E->AsObject();
			FTractorUnit U;
			U.Uid = ReadStr(X, TEXT("uid"), FString()); if (U.Uid.IsEmpty()) continue;
			U.ModelId = ReadStr(X, TEXT("model"), TEXT("sh_light")); U.Plate = ReadStr(X, TEXT("plate"), TEXT("渝A·H000"));
			U.CityId = ReadStr(X, TEXT("city"), TEXT("chongqing")); U.DriverId = ReadStr(X, TEXT("driverId"), FString());
			U.bPlayer = ReadBool(X, TEXT("bPlayer"), false); U.Condition = FMath::Clamp(ReadInt(X, TEXT("condition"), 100), 0, 100);
			U.BoughtPrice = ReadInt(X, TEXT("boughtPrice"), 0); U.OdometerKm = (float)ReadNum(X, TEXT("odometerKm"), 0.0);
			U.BoughtGameMin = (int64)ReadNum(X, TEXT("boughtGameMin"), 0.0); U.bUsed = ReadBool(X, TEXT("bUsed"), false);
			A.Add(U);
		}
	}
	void WriteTrailerUnits(const TSharedRef<FJsonObject>& O, const TArray<FTrailerUnit>& A)
	{
		TArray<TSharedPtr<FJsonValue>> V;
		for (const FTrailerUnit& U : A)
		{
			TSharedRef<FJsonObject> X = MakeShared<FJsonObject>();
			X->SetStringField(TEXT("uid"), U.Uid); X->SetStringField(TEXT("type"), U.TypeId); X->SetStringField(TEXT("plate"), U.Plate);
			X->SetStringField(TEXT("city"), U.CityId); X->SetStringField(TEXT("driverId"), U.DriverId);
			X->SetNumberField(TEXT("condition"), U.Condition); X->SetNumberField(TEXT("boughtPrice"), U.BoughtPrice);
			X->SetNumberField(TEXT("odometerKm"), U.OdometerKm); X->SetNumberField(TEXT("boughtGameMin"), (double)U.BoughtGameMin); X->SetBoolField(TEXT("bLegacy"), U.bLegacy);
			V.Add(MakeShared<FJsonValueObject>(X));
		}
		O->SetArrayField(TEXT("trailerUnits"), V);
	}
	void ReadTrailerUnits(const TSharedPtr<FJsonObject>& O, TArray<FTrailerUnit>& A)
	{
		const TArray<TSharedPtr<FJsonValue>>* V = nullptr;
		if (!O.IsValid() || !O->TryGetArrayField(TEXT("trailerUnits"), V) || !V) return;
		for (const auto& E : *V)
		{
			if (!E.IsValid() || E->Type != EJson::Object) continue;
			const TSharedPtr<FJsonObject> X = E->AsObject();
			FTrailerUnit U;
			U.Uid = ReadStr(X, TEXT("uid"), FString()); if (U.Uid.IsEmpty()) continue;
			U.TypeId = ReadStr(X, TEXT("type"), TEXT("box")); U.Plate = ReadStr(X, TEXT("plate"), TEXT("渝A·T000"));
			U.CityId = ReadStr(X, TEXT("city"), TEXT("chongqing")); U.DriverId = ReadStr(X, TEXT("driverId"), FString());
			U.Condition = FMath::Clamp(ReadInt(X, TEXT("condition"), 100), 0, 100); U.BoughtPrice = ReadInt(X, TEXT("boughtPrice"), 0);
			U.OdometerKm = (float)ReadNum(X, TEXT("odometerKm"), 0.0); U.BoughtGameMin = (int64)ReadNum(X, TEXT("boughtGameMin"), 0.0); U.bLegacy = ReadBool(X, TEXT("bLegacy"), false);
			A.Add(U);
		}
	}
	void WriteDriverStates(const TSharedRef<FJsonObject>& O, const TArray<FDriverState>& A)
	{
		TArray<TSharedPtr<FJsonValue>> V;
		for (const FDriverState& D : A)
		{
			TSharedRef<FJsonObject> X = MakeShared<FJsonObject>();
			X->SetStringField(TEXT("id"), D.Id); X->SetBoolField(TEXT("hired"), D.bHired);
			X->SetNumberField(TEXT("level"), D.Level); X->SetNumberField(TEXT("xp"), D.XP);
			X->SetNumberField(TEXT("safety"), D.Safety); X->SetNumberField(TEXT("punctual"), D.Punctual); X->SetNumberField(TEXT("business"), D.Business);
			X->SetStringField(TEXT("region"), D.Region); X->SetNumberField(TEXT("cargoPref"), D.CargoPref); X->SetBoolField(TEXT("acceptOrders"), D.bAcceptOrders);
			X->SetStringField(TEXT("tractorUid"), D.TractorUid); X->SetStringField(TEXT("trailerUid"), D.TrailerUid); X->SetStringField(TEXT("orderId"), D.OrderId);
			X->SetStringField(TEXT("origin"), D.Origin); X->SetStringField(TEXT("dest"), D.Dest); X->SetStringField(TEXT("cargoName"), D.CargoName);
			X->SetNumberField(TEXT("cargoType"), D.CargoType); X->SetNumberField(TEXT("departMin"), (double)D.DepartMin); X->SetNumberField(TEXT("arriveMin"), (double)D.ArriveMin);
			X->SetNumberField(TEXT("distanceKm"), D.DistanceKm); X->SetNumberField(TEXT("trips"), D.Trips);
			X->SetNumberField(TEXT("netProfit"), D.NetProfit); X->SetNumberField(TEXT("totalFreight"), D.TotalFreight); X->SetNumberField(TEXT("totalWages"), D.TotalWages);
			X->SetNumberField(TEXT("totalKm"), D.TotalKm); X->SetNumberField(TEXT("lastTripNet"), D.LastTripNet); X->SetNumberField(TEXT("lastTripFreight"), D.LastTripFreight);
			X->SetNumberField(TEXT("lastTripWage"), D.LastTripWage); X->SetNumberField(TEXT("lastTripLossPct"), D.LastTripLossPct);
			X->SetNumberField(TEXT("lastTripCargo"), D.LastTripCargo); X->SetNumberField(TEXT("lastTripMin"), D.LastTripMin); X->SetStringField(TEXT("lastTripTitle"), D.LastTripTitle);
			V.Add(MakeShared<FJsonValueObject>(X));
		}
		O->SetArrayField(TEXT("driverStates"), V);
	}
	void ReadDriverStates(const TSharedPtr<FJsonObject>& O, TArray<FDriverState>& A)
	{
		const TArray<TSharedPtr<FJsonValue>>* V = nullptr;
		if (!O.IsValid() || !O->TryGetArrayField(TEXT("driverStates"), V) || !V) return;
		for (const auto& E : *V)
		{
			if (!E.IsValid() || E->Type != EJson::Object) continue;
			const TSharedPtr<FJsonObject> X = E->AsObject();
			FDriverState D;
			D.Id = ReadStr(X, TEXT("id"), FString()); if (D.Id.IsEmpty()) continue;
			D.bHired = ReadBool(X, TEXT("hired"), false); D.Level = FMath::Clamp(ReadInt(X, TEXT("level"), 1), 1, 10);
			D.XP = (float)FMath::Max(0.0, ReadNum(X, TEXT("xp"), 0.0));
			D.Safety = FMath::Clamp(ReadInt(X, TEXT("safety"), 1), 0, 5); D.Punctual = FMath::Clamp(ReadInt(X, TEXT("punctual"), 1), 0, 5); D.Business = FMath::Clamp(ReadInt(X, TEXT("business"), 1), 0, 5);
			D.Region = ReadStr(X, TEXT("region"), TEXT("chongqing")); D.CargoPref = FMath::Clamp(ReadInt(X, TEXT("cargoPref"), -1), -1, 17);
			D.bAcceptOrders = ReadBool(X, TEXT("acceptOrders"), true);
			D.TractorUid = ReadStr(X, TEXT("tractorUid"), FString()); D.TrailerUid = ReadStr(X, TEXT("trailerUid"), FString()); D.OrderId = ReadStr(X, TEXT("orderId"), FString());
			D.Origin = ReadStr(X, TEXT("origin"), FString()); D.Dest = ReadStr(X, TEXT("dest"), FString()); D.CargoName = ReadStr(X, TEXT("cargoName"), FString());
			D.CargoType = ReadInt(X, TEXT("cargoType"), -1); D.DepartMin = (int64)ReadNum(X, TEXT("departMin"), 0.0); D.ArriveMin = (int64)ReadNum(X, TEXT("arriveMin"), 0.0);
			D.DistanceKm = (float)ReadNum(X, TEXT("distanceKm"), 0.0); D.Trips = ReadInt(X, TEXT("trips"), 0);
			D.NetProfit = ReadInt(X, TEXT("netProfit"), 0); D.TotalFreight = ReadInt(X, TEXT("totalFreight"), 0); D.TotalWages = ReadInt(X, TEXT("totalWages"), 0);
			D.TotalKm = (float)ReadNum(X, TEXT("totalKm"), 0.0); D.LastTripNet = ReadInt(X, TEXT("lastTripNet"), 0); D.LastTripFreight = ReadInt(X, TEXT("lastTripFreight"), 0);
			D.LastTripWage = ReadInt(X, TEXT("lastTripWage"), 0); D.LastTripLossPct = ReadInt(X, TEXT("lastTripLossPct"), 0);
			D.LastTripCargo = ReadInt(X, TEXT("lastTripCargo"), -1); D.LastTripMin = ReadInt(X, TEXT("lastTripMin"), 0); D.LastTripTitle = ReadStr(X, TEXT("lastTripTitle"), FString());
			A.Add(D);
		}
	}
	void WriteOrders(const TSharedRef<FJsonObject>& O, const TArray<FCompanyOrder>& A)
	{
		TArray<TSharedPtr<FJsonValue>> V;
		for (const FCompanyOrder& Q : A)
		{
			TSharedRef<FJsonObject> X = MakeShared<FJsonObject>();
			X->SetStringField(TEXT("id"), Q.Id); X->SetNumberField(TEXT("seq"), Q.Seq); X->SetStringField(TEXT("region"), Q.Region);
			X->SetNumberField(TEXT("cargoType"), Q.CargoType); X->SetStringField(TEXT("cargoName"), Q.CargoName); X->SetStringField(TEXT("title"), Q.Title);
			X->SetNumberField(TEXT("weightT"), Q.WeightT); X->SetNumberField(TEXT("distanceKm"), Q.DistanceKm);
			X->SetStringField(TEXT("fromCity"), Q.FromCity); X->SetStringField(TEXT("toCity"), Q.ToCity);
			X->SetStringField(TEXT("originPoi"), Q.OriginPoi); X->SetStringField(TEXT("destPoi"), Q.DestPoi);
			TArray<TSharedPtr<FJsonValue>> Stops;
			for (const FContractStopDef& S : Q.Stops) Stops.Add(MakeShared<FJsonValueString>(FString::Printf(TEXT("%s|%s|%s|%d|%s"), *SanitizePipe(S.PoiId), *SanitizePipe(S.Name), *SanitizePipe(S.Action), S.RewardWeight, *SanitizePipe(S.CargoTag))));
			X->SetArrayField(TEXT("stops"), Stops);
			X->SetNumberField(TEXT("freight"), Q.Freight); X->SetNumberField(TEXT("urgency"), Q.Urgency); X->SetNumberField(TEXT("minLevel"), Q.MinLevel);
			X->SetNumberField(TEXT("timeLimit"), Q.TimeLimit); X->SetNumberField(TEXT("timeBonus"), Q.TimeBonus);
			X->SetBoolField(TEXT("ownTrailer"), Q.bOwnTrailer); X->SetNumberField(TEXT("trailerMask"), Q.TrailerMask);
			X->SetNumberField(TEXT("createdMin"), (double)Q.CreatedMin); X->SetNumberField(TEXT("expireMin"), (double)Q.ExpireMin);
			X->SetNumberField(TEXT("status"), Q.Status); X->SetStringField(TEXT("driverId"), Q.DriverId);
			V.Add(MakeShared<FJsonValueObject>(X));
		}
		O->SetArrayField(TEXT("companyOrders"), V);
	}
	void ReadOrders(const TSharedPtr<FJsonObject>& O, TArray<FCompanyOrder>& A)
	{
		const TArray<TSharedPtr<FJsonValue>>* V = nullptr;
		if (!O.IsValid() || !O->TryGetArrayField(TEXT("companyOrders"), V) || !V) return;
		for (const auto& E : *V)
		{
			if (!E.IsValid() || E->Type != EJson::Object) continue;
			const TSharedPtr<FJsonObject> X = E->AsObject();
			FCompanyOrder Q;
			Q.Id = ReadStr(X, TEXT("id"), FString()); if (Q.Id.IsEmpty()) continue;
			Q.Seq = ReadInt(X, TEXT("seq"), 0); Q.Region = ReadStr(X, TEXT("region"), TEXT("chongqing"));
			Q.CargoType = FMath::Clamp(ReadInt(X, TEXT("cargoType"), 0), 0, 17); Q.CargoName = ReadStr(X, TEXT("cargoName"), FString()); Q.Title = ReadStr(X, TEXT("title"), FString());
			Q.WeightT = (float)ReadNum(X, TEXT("weightT"), 8.0); Q.DistanceKm = (float)ReadNum(X, TEXT("distanceKm"), 10.0);
			Q.FromCity = ReadStr(X, TEXT("fromCity"), Q.Region); Q.ToCity = ReadStr(X, TEXT("toCity"), Q.Region);
			Q.OriginPoi = ReadStr(X, TEXT("originPoi"), FString()); Q.DestPoi = ReadStr(X, TEXT("destPoi"), FString());
			for (const FString& S : ReadArr(X, TEXT("stops")))
			{
				TArray<FString> P; S.ParseIntoArray(P, TEXT("|"), false);
				if (P.Num() >= 5) { FContractStopDef St; St.PoiId = P[0]; St.Name = P[1]; St.Action = P[2]; St.RewardWeight = FCString::Atoi(*P[3]); St.CargoTag = P[4]; Q.Stops.Add(St); }
			}
			Q.Freight = ReadInt(X, TEXT("freight"), 1000); Q.Urgency = FMath::Clamp(ReadInt(X, TEXT("urgency"), 0), 0, 2); Q.MinLevel = FMath::Clamp(ReadInt(X, TEXT("minLevel"), 1), 1, 10);
			Q.TimeLimit = ReadInt(X, TEXT("timeLimit"), 0); Q.TimeBonus = ReadInt(X, TEXT("timeBonus"), 0);
			Q.bOwnTrailer = ReadBool(X, TEXT("ownTrailer"), false); Q.TrailerMask = ReadInt(X, TEXT("trailerMask"), 0);
			Q.CreatedMin = (int64)ReadNum(X, TEXT("createdMin"), 0.0); Q.ExpireMin = (int64)ReadNum(X, TEXT("expireMin"), 0.0);
			Q.Status = FMath::Clamp(ReadInt(X, TEXT("status"), 0), 0, 3); Q.DriverId = ReadStr(X, TEXT("driverId"), FString());
			A.Add(Q);
		}
	}
	void WriteLedger(const TSharedRef<FJsonObject>& O, const TArray<FLedgerEntry>& A)
	{
		TArray<TSharedPtr<FJsonValue>> V;
		for (const FLedgerEntry& E : A)
		{
			V.Add(MakeShared<FJsonValueString>(FString::Printf(TEXT("%d|%lld|%d|%s|%s|%d|%d|%d|%d|%s"), E.Seq, E.GameMin, E.DateKey, *SanitizePipe(E.Category), *SanitizePipe(E.Title), E.Amount, E.BalanceAfter, E.Income, E.Expense, *SanitizePipe(E.RefId))));
		}
		O->SetArrayField(TEXT("ledger"), V);
	}
	void ReadLedger(const TSharedPtr<FJsonObject>& O, TArray<FLedgerEntry>& A)
	{
		for (const FString& S : ReadArr(O, TEXT("ledger")))
		{
			TArray<FString> P; S.ParseIntoArray(P, TEXT("|"), false);
			if (P.Num() < 10) continue;
			FLedgerEntry E;
			E.Seq = FCString::Atoi(*P[0]); E.GameMin = FCString::Atoi64(*P[1]); E.DateKey = FCString::Atoi(*P[2]);
			E.Category = P[3]; E.Title = P[4]; E.Amount = FCString::Atoi(*P[5]); E.BalanceAfter = FCString::Atoi(*P[6]);
			E.Income = FCString::Atoi(*P[7]); E.Expense = FCString::Atoi(*P[8]); E.RefId = P[9];
			A.Add(E);
		}
	}
	void WriteResume(const TSharedRef<FJsonObject>& O, const FResumeState& R)
	{
		TSharedRef<FJsonObject> X = MakeShared<FJsonObject>();
		X->SetBoolField(TEXT("active"), R.bActive); X->SetStringField(TEXT("contractId"), R.ContractId);
		X->SetStringField(TEXT("cityId"), R.CityId); X->SetStringField(TEXT("fromCity"), R.FromCity); X->SetStringField(TEXT("toCity"), R.ToCity);
		X->SetNumberField(TEXT("mode"), R.Mode); X->SetNumberField(TEXT("stopIndex"), R.StopIndex);
		X->SetNumberField(TEXT("truckS"), R.TruckS); X->SetNumberField(TEXT("posX"), R.PosX); X->SetNumberField(TEXT("posY"), R.PosY); X->SetNumberField(TEXT("posZ"), R.PosZ); X->SetNumberField(TEXT("yaw"), R.Yaw);
		X->SetNumberField(TEXT("cargoIntegrity"), R.CargoIntegrity); X->SetNumberField(TEXT("elapsedSec"), R.ElapsedSec); X->SetNumberField(TEXT("fuelLeft"), R.FuelLeft);
		X->SetNumberField(TEXT("hits"), R.Hits); X->SetNumberField(TEXT("savedGameMin"), (double)R.SavedGameMin);
		O->SetObjectField(TEXT("resume"), X);
	}
	void ReadResume(const TSharedPtr<FJsonObject>& O, FResumeState& R)
	{
		const TSharedPtr<FJsonObject>* P = nullptr;
		if (!O.IsValid() || !O->TryGetObjectField(TEXT("resume"), P) || !P || !P->IsValid()) return;
		const TSharedPtr<FJsonObject>& X = *P;
		R = FResumeState();
		R.bActive = ReadBool(X, TEXT("active"), false); R.ContractId = ReadStr(X, TEXT("contractId"), FString());
		R.CityId = ReadStr(X, TEXT("cityId"), FString()); R.FromCity = ReadStr(X, TEXT("fromCity"), FString()); R.ToCity = ReadStr(X, TEXT("toCity"), FString());
		R.Mode = ReadInt(X, TEXT("mode"), 0); R.StopIndex = FMath::Max(0, ReadInt(X, TEXT("stopIndex"), 0));
		R.TruckS = (float)ReadNum(X, TEXT("truckS"), 0.0); R.PosX = (float)ReadNum(X, TEXT("posX"), 0.0); R.PosY = (float)ReadNum(X, TEXT("posY"), 0.0); R.PosZ = (float)ReadNum(X, TEXT("posZ"), 0.0); R.Yaw = (float)ReadNum(X, TEXT("yaw"), 0.0);
		R.CargoIntegrity = (float)ReadNum(X, TEXT("cargoIntegrity"), 100.0); R.ElapsedSec = (float)ReadNum(X, TEXT("elapsedSec"), 0.0); R.FuelLeft = (float)ReadNum(X, TEXT("fuelLeft"), 1.0);
		R.Hits = FMath::Max(0, ReadInt(X, TEXT("hits"), 0)); R.SavedGameMin = (int64)ReadNum(X, TEXT("savedGameMin"), 0.0);
	}

	// M4: raw version sniffing (so legacy v1/v2/v3 saves can be archived instead of parsed as v4).
	int32 PeekVersionOfRaw(const FString& Raw)
	{
		TSharedPtr<FJsonObject> O;
		if (Raw.IsEmpty() || !FJsonSerializer::Deserialize(TJsonReaderFactory<TCHAR>::Create(Raw), O) || !O.IsValid()) return 0;
		double V = 0.0;
		return O->TryGetNumberField(TEXT("version"), V) ? (int32)FMath::RoundToInt(V) : 0;
	}

	// M4: keep the legacy mirror arrays (Trucks / Garages / Drivers, read by old UI chips & scripts) in sync with v4 state.
	void SyncMirrors(FShanhaiCareer& C)
	{
		C.Trucks.Reset();
		for (const FString& Id : C.OwnedTrucks) { if (const ShanhaiCareer::FShanhaiTruckDef* T = ShanhaiCareer::FindTruck(Id)) C.Trucks.Add(T->Name); }
		if (C.Trucks.Num() == 0) C.Trucks = ShanhaiCareer::Defaults().Trucks;
		C.Garages.Reset();
		for (const FString& E : C.GaragesV4)
		{
			FString City, Lv;
			if (E.Split(TEXT("|"), &City, &Lv))
			{
				if (const ShanhaiCareer::FShanhaiGarageDef* G = ShanhaiCareer::FindGarage(City)) C.Garages.Add(FString::Printf(TEXT("%s · Lv.%d"), *G->Name, FMath::Clamp(FCString::Atoi(*Lv), 1, 3)));
			}
		}
		if (C.Garages.Num() == 0) C.Garages = ShanhaiCareer::Defaults().Garages;
		C.Drivers.Reset();
		for (const FString& Id : C.HiredDrivers) { if (const ShanhaiCareer::FShanhaiDriverDef* D = ShanhaiCareer::FindDriver(Id)) C.Drivers.Add(D->Name); }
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
		const int32 Ver = PeekVersionOfRaw(Raw);
		if (Ver != 4 && Ver != 5) { Why = TEXT("not a v4/v5 save"); return false; }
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
		// ---- M4 v4 fields (strict types when present) ----
		static const TCHAR* const V4Arrays[] = { TEXT("visitedCities"), TEXT("landmarksFound"), TEXT("roadsFound"), TEXT("stopsFound"), TEXT("cityRuns"), TEXT("ownedTrucks"), TEXT("garagesV4"), TEXT("hiredDrivers"), TEXT("driverPosts"), TEXT("dailyDone"), TEXT("marketRemoved") };
		for (const TCHAR* K : V4Arrays)
		{
			if (!CheckStrArray(K)) return Fail(TEXT("illegal v4 array field"));
		}
		static const TCHAR* const V4Counts[] = { TEXT("reputation"), TEXT("longHaulRuns"), TEXT("nightTimedRuns"), TEXT("dailyDoneDays"), TEXT("dailyAllDone"), TEXT("dailyBestStreak"), TEXT("marketRefresh"), TEXT("marketChurn") };
		for (const TCHAR* K : V4Counts)
		{
			if (!CheckRange(K, 0.0, 1.0e9, false)) return Fail(TEXT("illegal v4 count field"));
		}
		if (!CheckRange(TEXT("loanBalance"), 0.0, 1.0e12, false)) return Fail(TEXT("illegal field: loanBalance"));
		if (!CheckRange(TEXT("loanBorrowed"), 0.0, 1.0e12, false)) return Fail(TEXT("illegal field: loanBorrowed"));
		if (!CheckRange(TEXT("loanRepaid"), 0.0, 1.0e12, false)) return Fail(TEXT("illegal field: loanRepaid"));
		if (!CheckRange(TEXT("creditScore"), 300.0, 850.0, false)) return Fail(TEXT("illegal field: creditScore"));
		if (!CheckRange(TEXT("dailyDay"), 0.0, 99999999.0, false)) return Fail(TEXT("illegal field: dailyDay"));
		if (!CheckRange(TEXT("dailySeed"), 0.0, 99999999.0, false)) return Fail(TEXT("illegal field: dailySeed"));
		if (!CheckRange(TEXT("dailyStreak"), 0.0, 100000.0, false)) return Fail(TEXT("illegal field: dailyStreak"));
		if (!CheckRange(TEXT("dailyLastCompleteDay"), 0.0, 99999999.0, false)) return Fail(TEXT("illegal field: dailyLastCompleteDay"));
		if (!CheckRange(TEXT("marketSalt"), 0.0, 1.0e9, false)) return Fail(TEXT("illegal field: marketSalt"));
		if (!CheckRange(TEXT("marketDay"), 0.0, 99999999.0, false)) return Fail(TEXT("illegal field: marketDay"));
		if (!CheckRange(TEXT("marketLevel"), 1.0, 10.0, false)) return Fail(TEXT("illegal field: marketLevel"));
		if (!CheckRange(TEXT("marketLastRefreshUtc"), 0.0, 1.0e15, false)) return Fail(TEXT("illegal field: marketLastRefreshUtc"));
		if (!CheckText(TEXT("currentTruck"), false)) return Fail(TEXT("illegal field: currentTruck"));
		// ---- M5 v5 fields (optional when absent; wrong JSON type on a present field invalidates the save) ----
		if (Ver == 5)
		{
			if (!CheckRange(TEXT("gameMinutes"), 0.0, 1.0e12, false)) return Fail(TEXT("illegal field: gameMinutes"));
			if (!CheckRange(TEXT("gameStartDate"), 0.0, 99999999.0, false)) return Fail(TEXT("illegal field: gameStartDate"));
			if (!CheckRange(TEXT("weatherSeed"), -2147483648.0, 2147483647.0, false)) return Fail(TEXT("illegal field: weatherSeed"));
			if (!CheckRange(TEXT("weatherMode"), -1.0, 2.0, false)) return Fail(TEXT("illegal field: weatherMode"));
			if (!CheckRange(TEXT("playMillis"), 0.0, 1.0e16, false)) return Fail(TEXT("illegal field: playMillis"));
			if (!CheckRange(TEXT("clockRemainder"), 0.0, 999.0, false)) return Fail(TEXT("illegal field: clockRemainder"));
			if (!CheckRange(TEXT("orderSeq"), 0.0, 1.0e9, false)) return Fail(TEXT("illegal field: orderSeq"));
			if (!CheckRange(TEXT("orderDay"), 0.0, 99999999.0, false)) return Fail(TEXT("illegal field: orderDay"));
			if (!CheckRange(TEXT("ledgerSeq"), 0.0, 1.0e9, false)) return Fail(TEXT("illegal field: ledgerSeq"));
			if (!CheckStrArray(TEXT("ownRemoved"))) return Fail(TEXT("illegal v5 array field"));
			if (!CheckRange(TEXT("ownChurn"), 0.0, 1000.0, false)) return Fail(TEXT("illegal field: ownChurn"));
			static const TCHAR* const V5Arrays[] = { TEXT("tractorUnits"), TEXT("trailerUnits"), TEXT("driverStates"), TEXT("companyOrders"), TEXT("ledger") };
			for (const TCHAR* K : V5Arrays)
			{
				const TSharedPtr<FJsonValue> F = O->TryGetField(K);
				if (F.IsValid() && F->Type != EJson::Array) return Fail(TEXT("illegal v5 array field"));
			}
			const TSharedPtr<FJsonValue> RF = O->TryGetField(TEXT("resume"));
			if (RF.IsValid() && RF->Type != EJson::Object) return Fail(TEXT("illegal field: resume"));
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
		// ---- M4 v4: multi-city / exploration / business / daily / market ----
		C.VisitedCities = ReadArr(O, TEXT("visitedCities"));
		C.LandmarksFound = ReadArr(O, TEXT("landmarksFound"));
		C.RoadsFound = ReadArr(O, TEXT("roadsFound"));
		C.StopsFound = ReadArr(O, TEXT("stopsFound"));
		C.CityRuns = ReadArr(O, TEXT("cityRuns"));
		C.OwnedTrucks = ReadArr(O, TEXT("ownedTrucks")); if (C.OwnedTrucks.Num() == 0) C.OwnedTrucks = ShanhaiCareer::Defaults().OwnedTrucks;
		C.CurrentTruck = ReadStr(O, TEXT("currentTruck"), TEXT("sh_light")); if (!C.OwnedTrucks.Contains(C.CurrentTruck)) C.CurrentTruck = C.OwnedTrucks[0];
		C.GaragesV4 = ReadArr(O, TEXT("garagesV4")); if (C.GaragesV4.Num() == 0) C.GaragesV4 = ShanhaiCareer::Defaults().GaragesV4;
		C.HiredDrivers = ReadArr(O, TEXT("hiredDrivers"));
		C.DriverPosts = ReadArr(O, TEXT("driverPosts"));
		C.LoanBalance = FMath::Max(0, ReadInt(O, TEXT("loanBalance"), 0));
		C.LoanBorrowed = FMath::Max(0, ReadInt(O, TEXT("loanBorrowed"), 0));
		C.LoanRepaid = FMath::Max(0, ReadInt(O, TEXT("loanRepaid"), 0));
		C.CreditScore = FMath::Clamp(ReadInt(O, TEXT("creditScore"), 600), 300, 850);
		C.Reputation = FMath::Clamp(ReadInt(O, TEXT("reputation"), 0), 0, 1000);
		C.LongHaulRuns = FMath::Max(0, ReadInt(O, TEXT("longHaulRuns"), 0));
		C.NightTimedRuns = FMath::Max(0, ReadInt(O, TEXT("nightTimedRuns"), 0));
		C.DailyDay = FMath::Max(0, ReadInt(O, TEXT("dailyDay"), 0));
		C.DailySeed = FMath::Max(0, ReadInt(O, TEXT("dailySeed"), 0));
		C.DailyDone = ReadArr(O, TEXT("dailyDone"));
		C.DailyStreak = FMath::Max(0, ReadInt(O, TEXT("dailyStreak"), 0));
		C.DailyBestStreak = FMath::Max(0, ReadInt(O, TEXT("dailyBestStreak"), 0));
		C.DailyLastCompleteDay = FMath::Max(0, ReadInt(O, TEXT("dailyLastCompleteDay"), 0));
		C.DailyAllDone = FMath::Max(0, ReadInt(O, TEXT("dailyAllDone"), 0));
		C.DailyDoneDays = FMath::Max(0, ReadInt(O, TEXT("dailyDoneDays"), 0));
		C.MarketSalt = ReadInt(O, TEXT("marketSalt"), 7621); if (C.MarketSalt == 0) C.MarketSalt = 7621;
		C.MarketDay = FMath::Max(0, ReadInt(O, TEXT("marketDay"), 0));
		C.MarketLevel = FMath::Clamp(ReadInt(O, TEXT("marketLevel"), 1), 1, 10);
		C.MarketRefresh = FMath::Max(0, ReadInt(O, TEXT("marketRefresh"), 0));
		C.MarketChurn = FMath::Clamp(ReadInt(O, TEXT("marketChurn"), 0), 0, 15);
		C.MarketRemoved = ReadArr(O, TEXT("marketRemoved"));
		C.MarketLastRefreshUtc = (int64)FMath::RoundToDouble(ReadNum(O, TEXT("marketLastRefreshUtc"), 0.0));
		// ---- M5 v5 fields ----
		if (Ver == 5)
		{
			C.GameMinutes = (int64)FMath::RoundToDouble(ReadNum(O, TEXT("gameMinutes"), 420.0));
			C.GameStartDate = ReadInt(O, TEXT("gameStartDate"), 20261222);
			C.WeatherSeed = ReadInt(O, TEXT("weatherSeed"), 20261222);
			C.WeatherMode = FMath::Clamp(ReadInt(O, TEXT("weatherMode"), -1), -1, 2);
			C.PlayMillis = (int64)FMath::RoundToDouble(ReadNum(O, TEXT("playMillis"), 0.0));
			C.ClockRemainder = FMath::Clamp(ReadInt(O, TEXT("clockRemainder"), 0), 0, 999);
			// NB: C starts from Defaults() (1 tractor + 1 legacy trailer + 12 driver states) -> clear the runtime
			// arrays before reading the saved ones, otherwise the defaults would be duplicated.
			C.TractorUnits.Reset(); C.TrailerUnits.Reset(); C.DriverStates.Reset(); C.CompanyOrders.Reset(); C.Ledger.Reset();
			ReadTractorUnits(O, C.TractorUnits);
			C.CurrentTractor = ReadStr(O, TEXT("currentTractor"), FString());
			ReadTrailerUnits(O, C.TrailerUnits);
			C.CurrentTrailer = ReadStr(O, TEXT("currentTrailer"), FString());
			ReadDriverStates(O, C.DriverStates);
			ReadOrders(O, C.CompanyOrders);
			C.OrderSeq = FMath::Max(0, ReadInt(O, TEXT("orderSeq"), 0));
			C.OrderDay = FMath::Max(0, ReadInt(O, TEXT("orderDay"), 0));
			C.OrderRefreshMin = (int64)FMath::RoundToDouble(ReadNum(O, TEXT("orderRefreshMin"), 0.0));
			ReadLedger(O, C.Ledger);
			C.LedgerSeq = FMath::Max(0, ReadInt(O, TEXT("ledgerSeq"), 0));
			C.DriverTripsTotal = FMath::Max(0, ReadInt(O, TEXT("driverTripsTotal"), 0));
			C.DriverNetTotal = ReadInt(O, TEXT("driverNetTotal"), 0);
			C.CompanyOrdersDone = FMath::Max(0, ReadInt(O, TEXT("companyOrdersDone"), 0));
			C.OwnOrdersDone = FMath::Max(0, ReadInt(O, TEXT("ownOrdersDone"), 0));
			C.TrailersBought = FMath::Max(0, ReadInt(O, TEXT("trailersBought"), 0));
			C.TractorsBought = FMath::Max(0, ReadInt(O, TEXT("tractorsBought"), 0));
			C.CargoHauled = ReadIntArr(O, TEXT("cargoHauled"));
			C.OwnChurn = FMath::Clamp(ReadInt(O, TEXT("ownChurn"), 0), 0, 100);
			C.OwnRemoved = ReadArr(O, TEXT("ownRemoved"));
			ReadResume(O, C.Resume);
			C.GuideMask = FMath::Clamp(ReadInt(O, TEXT("guideMask"), 0), 0, 31);
			C.bGuideDismissed = ReadBool(O, TEXT("guideDismissed"), false);
			C.Version = 5;
			// forward/backward safety: fill any missing v5 runtime structure from legacy fields
			ShanhaiCompany::ResetV5State(C);
			SyncMirrors(C);
		}
		else
		{
			// v4 save: upgrade in memory to v5 (money / level / exploration / achievements / hired drivers / garages / loan kept)
			C.Version = 4;
			SyncMirrors(C);
			ShanhaiCompany::UpgradeV4ToV5(C);
		}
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
				else if (D.Id == TEXT("hw_night"))   { D.CargoType = EShanhaiCargoType::General;     D.CargoName = TEXT("建材"); D.Fragility = 0.00f; D.TempSensitivity = 0.00f; D.SafeSpeed = 0.f; }
				else if (D.Id == TEXT("coast_run"))  { D.CargoType = EShanhaiCargoType::ColdChain;   D.CargoName = TEXT("海货"); D.Fragility = 0.00f; D.TempSensitivity = 0.80f; D.SafeSpeed = 16.0f; }
				else if (D.Id == TEXT("city_run"))   { D.CargoType = EShanhaiCargoType::FragileColdChain; D.CargoName = TEXT("鲜配"); D.Fragility = 0.35f; D.TempSensitivity = 0.80f; D.SafeSpeed = 16.0f; }
				// M3.4: 医送 = 温控+易碎 (超速 3.0%/s, 磕碰/急刹更痛); 夜鲜 = 温控+易碎但更耐受 (2.55%/s 超速, 轻碰损耗小)
				else if (D.Id == TEXT("hw_med"))     { D.CargoType = EShanhaiCargoType::FragileColdChain; D.CargoName = TEXT("医送"); D.Fragility = 0.45f; D.TempSensitivity = 1.00f; D.SafeSpeed = 16.0f; }
				else if (D.Id == TEXT("city_night")) { D.CargoType = EShanhaiCargoType::FragileColdChain; D.CargoName = TEXT("夜鲜"); D.Fragility = 0.30f; D.TempSensitivity = 0.85f; D.SafeSpeed = 16.0f; }
			}
			// =====================================================================================================
			//  M3.5 CONTENT EXPANSION (docs/CONTENT_PLAN.md) — legacy data, kept for old scripts / regression ONLY.
			//  M4: the canal_tea contract + canal route were removed (truck-only game) -> 23 legacy contracts (indices != 2).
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
			// ---- M5: 6 new cargo classes (自有挂车专线 / 公司承运单池) ----
			AddClass(EShanhaiCargoType::SteelCoil, TEXT("steelcoil"), TEXT("钢材卷板"), TEXT("重货 · 仅平板挂车 · 怕潮怕磕"));
			AddClass(EShanhaiCargoType::CementPrecast, TEXT("cementprecast"), TEXT("水泥预制件"), TEXT("重货 · 仅平板挂车 · 怕震裂"));
			AddClass(EShanhaiCargoType::GlassCurtain, TEXT("glasscurtain"), TEXT("玻璃幕墙"), TEXT("易碎 + 重货 · 仅平板挂车 · 极怕急刹"));
			AddClass(EShanhaiCargoType::ExpressParcel, TEXT("expressparcel"), TEXT("快递包裹"), TEXT("时效件 · 厢式或平板 · 轻抛货"));
			AddClass(EShanhaiCargoType::HomeAppliance, TEXT("homeappliance"), TEXT("大家电"), TEXT("易碎 + 重货 · 厢式或平板"));
			AddClass(EShanhaiCargoType::SeasonalFruit, TEXT("seasonalfruit"), TEXT("时令水果"), TEXT("温控时效 · 仅冷藏挂车 · 怕闷怕震"));
			for (FShanhaiCargoClassDef& Cl : Classes) Cl.TrailerMask = ShanhaiCompany::CargoTrailerMask(Cl.Type);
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
		return D.bHighway ? RouteHighway : (D.bCoast ? RouteCoast : (D.bCity ? RouteCity : RouteMountain));
	}

	const TCHAR* RouteLineName(int32 Group)
	{
		switch (Group)
		{
		case RouteHighway: return TEXT("山海高速");
		case RouteCoast: return TEXT("山海海岸");
		case RouteCity: return TEXT("山海城配");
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
		return FMath::Max(Count, C.NightTimedRuns);
	}

	int32 CompletedRouteMask(const FShanhaiCareer& C)
	{
		int32 Mask = 0;
		for (const FString& DoneId : C.CompletedContracts)
		{
			const FShanhaiContractDef* D = FindContract(DoneId);
			if (D) Mask |= (1 << RouteGroupOf(*D));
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
			A.Emplace(TEXT("level5"), TEXT("联运新星 Lv.5"));
			A.Emplace(TEXT("fleet"), TEXT("车队初成"));
			A.Emplace(TEXT("capital50k"), TEXT("资产五万"));
			A.Emplace(TEXT("veteran10"), TEXT("老司机 × 10 趟"));
			// ---- M3.5: 4 new achievements (old 8 ids / conditions untouched) ----
			A.Emplace(TEXT("star_collector"), TEXT("星耀山海"));
			A.Emplace(TEXT("all_routes"), TEXT("四线通达"));
			A.Emplace(TEXT("clean_chain"), TEXT("连洁三连"));
			A.Emplace(TEXT("night_owl"), TEXT("夜航常客"));
			// ---- M4: 12 new achievements (exploration / daily / long-term). Old 12 ids are kept for legacy data. ----
			A.Emplace(TEXT("three_cities"), TEXT("首访三城"));
			A.Emplace(TEXT("landmark_all"), TEXT("地标全发现"));
			A.Emplace(TEXT("explore_100"), TEXT("一城百探"));
			A.Emplace(TEXT("daily_first"), TEXT("每日首胜"));
			A.Emplace(TEXT("daily_streak3"), TEXT("每日三连"));
			A.Emplace(TEXT("intact10"), TEXT("无货损十连"));
			A.Emplace(TEXT("three_star_master"), TEXT("三星大师"));
			A.Emplace(TEXT("long_haul"), TEXT("跨城长途"));
			A.Emplace(TEXT("fleet3"), TEXT("三车齐驱"));
			A.Emplace(TEXT("garage3"), TEXT("三城车库"));
			A.Emplace(TEXT("driver5"), TEXT("司机班底"));
			A.Emplace(TEXT("reputation"), TEXT("声望卓著"));
			// ---- M5: 12 new company / fleet achievements (23 + 12 = 35) + 重庆四支路（阶段 2 世界线，一并登记） ----
			A.Emplace(TEXT("first_driver"), TEXT("首名司机"));
			A.Emplace(TEXT("first_trailer"), TEXT("首辆自有挂车"));
			A.Emplace(TEXT("first_driver_trip"), TEXT("首趟司机出车"));
			A.Emplace(TEXT("fleet9"), TEXT("满编九车"));
			A.Emplace(TEXT("cargo18"), TEXT("十八货类"));
			A.Emplace(TEXT("company_lv10"), TEXT("联运十级"));
			A.Emplace(TEXT("driver9"), TEXT("九司满编"));
			A.Emplace(TEXT("trailer3"), TEXT("三型挂车"));
			A.Emplace(TEXT("tractor4"), TEXT("四款车头"));
			A.Emplace(TEXT("garage_max"), TEXT("三城满级"));
			A.Emplace(TEXT("own_order10"), TEXT("专线十单"));
			A.Emplace(TEXT("capital100k"), TEXT("资产十万"));
			A.Emplace(TEXT("cq_branches"), TEXT("重庆四支路"));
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
		C.Version = 5;
		C.CompanyName = TEXT("山海联运");
		C.Money = 17156;
		C.Level = 1;
		C.XP = 0.f;
		C.ActiveContract = TEXT("feat_cq_libazi");
		C.Trucks = { TEXT("山城轻骑 · 4×2 牵引车头") };
		C.Garages = { TEXT("山城车库 · Lv.1") };
		C.UnlockedRoutes = {};
		C.OwnedTrucks = { TEXT("sh_light") };
		C.CurrentTruck = TEXT("sh_light");
		C.GaragesV4 = { TEXT("chongqing|1") };
		C.CreditScore = 600;
		C.MarketSalt = 7621;
		C.MarketLevel = 1;
		// M5 v5 defaults: 07:00 clock, 1 tractor + 1 legacy box trailer, 12-driver roster (none hired), empty ledger.
		C.GameMinutes = 420;
		C.GameStartDate = 20261222;
		C.WeatherSeed = 20261222;
		C.WeatherMode = -1;
		C.PlayMillis = 0;
		C.ClockRemainder = 0;
		ShanhaiCompany::ResetV5State(C);
		return C;
	}

	FShanhaiCareer LoadOrMigrate(const FString& SavedDir, int32 LegacyMoney, int32 LegacyTruckRuns, int32 LegacyCanalRuns, float LegacyBestTruck, float LegacyBestCanal, FLoadReport* OutReport)
	{
		// M4 v4: a fresh start. Only version==4 saves are accepted; v1/v2/v3 saves are ARCHIVED (raw copy) and ignored
		// (they are never migrated and never crash the game). Corrupt v4 mains fall back to a valid v4 .bak only.
		FLoadReport Report;
		const FString File = CareerFile(SavedDir);
		const FString Bak = File + TEXT(".bak");
		const FString Corrupt = File + TEXT(".corrupt");
		const FFileHelper::EEncodingOptions Enc = FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM;

		auto ArchiveLegacy = [&](const FString& Raw, int32 Ver) -> bool
		{
			const FString Dest = SavedDir / FString::Printf(TEXT("shanhai_career_legacy_v%d.json"), Ver > 0 ? Ver : 0);
			const bool bOk = FFileHelper::SaveStringToFile(Raw, *Dest, Enc);
			UE_LOG(LogTemp, Display, TEXT("[Shanhai] Legacy save archived -> %s (%s); M4 starts a fresh v4 career"), *Dest, bOk ? TEXT("ok") : TEXT("FAILED"));
			return bOk;
		};
		auto TryBackupV4 = [&](FShanhaiCareer& OutCareer) -> bool
		{
			FString BakRaw;
			if (!FFileHelper::LoadFileToString(BakRaw, *Bak)) return false;
			if (PeekVersionOfRaw(BakRaw) != 4 && PeekVersionOfRaw(BakRaw) != 5) return false;
			FString Why;
			if (!ParseCareer(BakRaw, OutCareer, Why))
			{
				Report.bHadCorruptData = true;
				UE_LOG(LogTemp, Warning, TEXT("[Shanhai] v4 backup unusable (%s): %s"), *Bak, *Why);
				return false;
			}
			const FString Tmp = File + TEXT(".tmp");
			const bool bOk = FFileHelper::SaveStringToFile(BakRaw, *Tmp, Enc) && ReplaceFileAtomic(Tmp, File);
			if (!bOk) IFileManager::Get().Delete(*Tmp, false, true, true);
			Report.bRecoveredFromBackup = bOk;
			Report.Note = bOk ? TEXT("restored v4 .bak") : TEXT("v4 backup read ok but restore write failed");
			UE_LOG(LogTemp, Display, TEXT("[Shanhai] Save recovered from v4 backup: %s -> %s (%s)"), *Bak, *File, bOk ? TEXT("ok") : TEXT("restore failed"));
			return true;
		};

		FString Raw;
		if (FFileHelper::LoadFileToString(Raw, *File))
		{
			const int32 Ver = PeekVersionOfRaw(Raw);
			if (Ver == 4 || Ver == 5)
			{
				FShanhaiCareer C;
				FString Why;
				if (ParseCareer(Raw, C, Why))
				{
					if (OutReport) *OutReport = Report;
					return C;
				}
				Report.bHadCorruptData = true;
				Report.Note = FString::Printf(TEXT("v4 main invalid: %s"), *Why);
				Report.bPreservedCorrupt = FFileHelper::SaveStringToFile(Raw, *Corrupt, Enc);
				UE_LOG(LogTemp, Warning, TEXT("[Shanhai] v4 save corrupt: %s (%s); original preserved -> %s (%s)"), *File, *Why, *Corrupt, Report.bPreservedCorrupt ? TEXT("ok") : TEXT("COPY FAILED"));
				FShanhaiCareer Recovered;
				if (TryBackupV4(Recovered)) { if (OutReport) *OutReport = Report; return Recovered; }
			}
			else if (Ver >= 1 && Ver <= 3)
			{
				// old M1-M3.5 save: archive the raw bytes and start fresh (v4 is a brand-new start; no migration).
				Report.bMigratedLegacy = true;
				Report.Note = FString::Printf(TEXT("legacy v%d archived; fresh v4"), Ver);
				ArchiveLegacy(Raw, Ver);
			}
			else
			{
				Report.bHadCorruptData = true;
				Report.Note = TEXT("unrecognised save; fresh v4");
				Report.bPreservedCorrupt = FFileHelper::SaveStringToFile(Raw, *Corrupt, Enc);
			}
		}
		else
		{
			FShanhaiCareer Recovered;
			if (TryBackupV4(Recovered)) { if (OutReport) *OutReport = Report; return Recovered; }
			Report.Note = TEXT("no v4 save yet");
		}

		// Fresh v4 career: old legacy fields (money / runs from shanhai_save.txt) are intentionally NOT migrated.
		FShanhaiCareer C = Defaults();
		const bool bSaved = Save(SavedDir, C);
		UE_LOG(LogTemp, Display, TEXT("[Shanhai] Fresh v4 career (%s): money=%d write=%s"), *Report.Note, C.Money, bSaved ? TEXT("ok") : TEXT("FAILED"));
		if (OutReport) *OutReport = Report;
		return C;
	}

	bool ParseJson(const FString& Raw, FShanhaiCareer& Out, FString* OutWhy)
	{
		FString Why;
		if (!ParseCareer(Raw, Out, Why)) { if (OutWhy) *OutWhy = Why; return false; }
		return true;
	}

	int32 VersionOfRaw(const FString& Raw) { return PeekVersionOfRaw(Raw); }

	FString ToJson(const FShanhaiCareer& C)
	{
	TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
	O->SetNumberField(TEXT("version"), 5);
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
	// ---- M4 v4 fields ----
	O->SetNumberField(TEXT("version"), 5);
	WriteArr(O, TEXT("visitedCities"), C.VisitedCities);
	WriteArr(O, TEXT("landmarksFound"), C.LandmarksFound);
	WriteArr(O, TEXT("roadsFound"), C.RoadsFound);
	WriteArr(O, TEXT("stopsFound"), C.StopsFound);
	WriteArr(O, TEXT("cityRuns"), C.CityRuns);
	WriteArr(O, TEXT("ownedTrucks"), C.OwnedTrucks);
	O->SetStringField(TEXT("currentTruck"), C.CurrentTruck);
	WriteArr(O, TEXT("garagesV4"), C.GaragesV4);
	WriteArr(O, TEXT("hiredDrivers"), C.HiredDrivers);
	WriteArr(O, TEXT("driverPosts"), C.DriverPosts);
	O->SetNumberField(TEXT("loanBalance"), C.LoanBalance);
	O->SetNumberField(TEXT("loanBorrowed"), C.LoanBorrowed);
	O->SetNumberField(TEXT("loanRepaid"), C.LoanRepaid);
	O->SetNumberField(TEXT("creditScore"), C.CreditScore);
	O->SetNumberField(TEXT("reputation"), C.Reputation);
	O->SetNumberField(TEXT("longHaulRuns"), C.LongHaulRuns);
	O->SetNumberField(TEXT("nightTimedRuns"), C.NightTimedRuns);
	O->SetNumberField(TEXT("dailyDay"), C.DailyDay);
	O->SetNumberField(TEXT("dailySeed"), C.DailySeed);
	WriteArr(O, TEXT("dailyDone"), C.DailyDone);
	O->SetNumberField(TEXT("dailyStreak"), C.DailyStreak);
	O->SetNumberField(TEXT("dailyBestStreak"), C.DailyBestStreak);
	O->SetNumberField(TEXT("dailyLastCompleteDay"), C.DailyLastCompleteDay);
	O->SetNumberField(TEXT("dailyAllDone"), C.DailyAllDone);
	O->SetNumberField(TEXT("dailyDoneDays"), C.DailyDoneDays);
	O->SetNumberField(TEXT("marketSalt"), C.MarketSalt);
	O->SetNumberField(TEXT("marketDay"), C.MarketDay);
	O->SetNumberField(TEXT("marketLevel"), C.MarketLevel);
	O->SetNumberField(TEXT("marketRefresh"), C.MarketRefresh);
	O->SetNumberField(TEXT("marketChurn"), C.MarketChurn);
	WriteArr(O, TEXT("marketRemoved"), C.MarketRemoved);
	O->SetNumberField(TEXT("marketLastRefreshUtc"), (double)C.MarketLastRefreshUtc);
	// ---- M5 v5 fields ----
	O->SetNumberField(TEXT("version"), 5);
	O->SetNumberField(TEXT("gameMinutes"), (double)C.GameMinutes);
	O->SetNumberField(TEXT("gameStartDate"), C.GameStartDate);
	O->SetNumberField(TEXT("weatherSeed"), C.WeatherSeed);
	O->SetNumberField(TEXT("weatherMode"), C.WeatherMode);
	O->SetNumberField(TEXT("playMillis"), (double)C.PlayMillis);
	O->SetNumberField(TEXT("clockRemainder"), C.ClockRemainder);
	WriteTractorUnits(O, C.TractorUnits);
	O->SetStringField(TEXT("currentTractor"), C.CurrentTractor);
	WriteTrailerUnits(O, C.TrailerUnits);
	O->SetStringField(TEXT("currentTrailer"), C.CurrentTrailer);
	WriteDriverStates(O, C.DriverStates);
	WriteOrders(O, C.CompanyOrders);
	O->SetNumberField(TEXT("orderSeq"), C.OrderSeq);
	O->SetNumberField(TEXT("orderDay"), C.OrderDay);
	O->SetNumberField(TEXT("orderRefreshMin"), (double)C.OrderRefreshMin);
	WriteLedger(O, C.Ledger);
	O->SetNumberField(TEXT("ledgerSeq"), C.LedgerSeq);
	O->SetNumberField(TEXT("driverTripsTotal"), C.DriverTripsTotal);
	O->SetNumberField(TEXT("driverNetTotal"), C.DriverNetTotal);
	O->SetNumberField(TEXT("companyOrdersDone"), C.CompanyOrdersDone);
	O->SetNumberField(TEXT("ownOrdersDone"), C.OwnOrdersDone);
	O->SetNumberField(TEXT("trailersBought"), C.TrailersBought);
	O->SetNumberField(TEXT("tractorsBought"), C.TractorsBought);
	{
		TArray<TSharedPtr<FJsonValue>> CV;
		for (int32 i = 0; i < 18; ++i) CV.Add(MakeShared<FJsonValueNumber>(i < C.CargoHauled.Num() ? (double)C.CargoHauled[i] : 0.0));
		O->SetArrayField(TEXT("cargoHauled"), CV);
	}
	O->SetNumberField(TEXT("ownChurn"), C.OwnChurn);
	WriteArr(O, TEXT("ownRemoved"), C.OwnRemoved);
	WriteResume(O, C.Resume);
	O->SetNumberField(TEXT("guideMask"), C.GuideMask);
	O->SetBoolField(TEXT("guideDismissed"), C.bGuideDismissed);
	FString Out;
	{
		TSharedRef<TJsonWriter<>> Writer = TJsonWriterFactory<>::Create(&Out);
		FJsonSerializer::Serialize(O, Writer);
	}
		return Out;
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
		const FString Out = ToJson(C);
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
			if ((PeekVersionOfRaw(PrevRaw) == 4 || PeekVersionOfRaw(PrevRaw) == 5) && ParseCareer(PrevRaw, Prev, Why))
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
		(void)bCanal; // M4: canal/boat route removed; the legacy parameter is kept only so old call sites still compile
		FShanhaiContractDef LocalDef;
		const FShanhaiContractDef* D = ShanhaiMarket::ResolveContract(C, ContractId, LocalDef) ? &LocalDef : nullptr;
		const bool bM4 = D && !D->CityId.IsEmpty();
		const int32 DefBase = 1680;
		Out.XPBefore = C.XP; Out.LevelBefore = C.Level;
		Out.BaseReward = D ? D->BaseReward : DefBase;
		Out.CityId = D ? D->CityId : FString();
		Out.StopsTotal = D ? D->Stops.Num() : 0;
		Out.CargoType = D ? (int32)D->CargoType : -1;
		Out.bOwnTrailerOffer = D && D->bOwnTrailer;
		Out.bCompanyOrder = D && D->bCompanyOrder;
		Out.ReputationBefore = C.Reputation;
		Out.CreditScoreBefore = C.CreditScore;
		Out.CityRunsBefore = bM4 ? CityRunCount(C, D->CityId) : 0;
		int32 CleanFull = D ? D->CleanBonus : 420;
		CleanFull = FMath::RoundToInt((float)CleanFull * (1.f + 0.08f * (float)C.UpComfort));
		Out.CleanBonus = (Hits == 0) ? CleanFull : (Hits <= 2 ? CleanFull / 3 : 0);
		// M5: drivers earn only when they actually run company orders (settled in ShanhaiCompany::ProcessArrivals); no passive income.
		Out.DriverIncome = 0;
		Out.GarageBonus = (OwnedGarageCount(C) >= 2) ? FMath::RoundToInt(0.08f * (float)(Out.BaseReward + Out.CleanBonus)) : 0;
		// M5: legacy Career.Weather risk premium is RETIRED (single source = game clock / real weather; no cash bonus) — avoids dual track.
		Out.WeatherBonus = 0;
		// M3.2 timed dispatch: early delivery within the (truck-speed-adjusted) limit pays a flat bonus.
		const float EffLimit = D ? EffectiveTimeLimit(C, *D) : 0.f;
		Out.bTimeMet = D && D->TimeLimit > 0.f && Elapsed <= EffLimit;
		Out.TimeBonus = Out.bTimeMet ? D->TimeBonus : 0;
		// M3.2 eco-driving: keep enough fuel in the tank for a flat smooth-driving bonus. Legacy contracts keep 0.78;
		// M4 contracts use the current truck's fuel factor threshold (fuel-efficient trucks get it more easily).
		const float EcoThr = bM4 ? EcoFuelThreshold(C) : 0.78f;
		Out.EcoBonus = (FuelLeft >= EcoThr) ? 120 : 0;
		// M3.2 clean streak: every consecutive clean arrival is worth +40, capped at 5 in a row (+200); any hit resets it.
		C.CleanStreak = (Hits == 0) ? (C.CleanStreak + 1) : 0;
		Out.CleanStreak = C.CleanStreak;
		Out.StreakBonus = FMath::Min(C.CleanStreak, 5) * 40;
		C.BestStreak = FMath::Max(C.BestStreak, C.CleanStreak);
		// M3 cargo settlement：完好档不扣款 ⇒ 既有自动演示 reward 逐分不变（只扣不加，扣款不进任何百分比基数）。
		Out.CargoPct = ShanhaiCargo::PctOf(CargoIntegrity);
		Out.CargoGrade = ShanhaiCargo::GradeOfPct(Out.CargoPct);
		Out.CargoPenalty = FMath::RoundToInt(ShanhaiCargo::PenaltyRate(Out.CargoGrade) * (float)Out.BaseReward);
		// ---- M3.5 three-star rating ----
		Out.bStarCargo = Out.CargoPct >= ShanhaiCargo::StarCargoMinPct;
		Out.bStarTime = (D && D->TimeLimit > 0.f) ? Out.bTimeMet : (Out.EcoBonus > 0);
		Out.bStarClean = (Hits == 0);
		Out.Stars = (Out.bStarCargo ? 1 : 0) + (Out.bStarTime ? 1 : 0) + (Out.bStarClean ? 1 : 0);
		Out.TotalStarsBefore = C.TotalStars;

		// ---- M4 bonus terms (all zero for legacy single-bay contracts -> their old amounts stay exact) ----
		Out.StopBonus = 0;
		if (D && D->Stops.Num() >= 2)
		{
			int32 W = 0;
			for (const FContractStopDef& S : D->Stops) W += FMath::Clamp(S.RewardWeight, 0, 3);
			Out.StopBonus = FMath::RoundToInt(0.03f * (float)Out.BaseReward * (float)W);
		}
		Out.SpecialBonus = (D && !D->bDaily) ? FMath::Max(0, D->BonusReward) : 0;
		Out.DailyBonus = 0;
		Out.LongHaulBonus = (D && D->bLongHaul) ? FMath::RoundToInt(0.10f * (float)Out.BaseReward) : 0;
		Out.bDaily = D && D->bDaily;

		// daily challenge progress (before reward total / achievements so the clear bonus lands in this settlement)
		Out.DailyClearBonus = 0;
		Out.DailyDoneTotal = 3;
		if (D && D->bDaily)
		{
			const ShanhaiMarket::FDailyDoneResult DR = ShanhaiMarket::CompleteDaily(C, ContractId, Out.Stars);
			Out.DailyClearBonus = DR.ClearBonus;
			Out.bDailyAllDone = DR.bAllDoneNow;
			Out.DailyStreak = DR.Streak;
			Out.DailyDoneCount = DR.DoneCount;
			// the daily extra bonus is paid once per day per offer (replays pay base + clean only)
			Out.DailyBonus = DR.bWasNew ? FMath::Max(0, D->BonusReward) : 0;
			Out.SpecialBonus = Out.DailyBonus;
		}
		else
		{
			Out.DailyStreak = C.DailyStreak;
			Out.DailyDoneCount = ShanhaiMarket::DailyDoneCount(C);
		}

		// loan interest accrues into LoanBalance (never silently deducted from cash)
		Out.LoanInterest = FMath::RoundToInt((float)C.LoanBalance * LoanRate(C));
		C.LoanBalance += Out.LoanInterest;

		Out.Reward = Out.BaseReward + Out.CleanBonus + Out.GarageBonus + Out.WeatherBonus + Out.TimeBonus + Out.EcoBonus + Out.StreakBonus
			- Out.CargoPenalty + Out.StopBonus + Out.SpecialBonus + Out.DailyClearBonus + Out.LongHaulBonus;

		C.Money += Out.Reward;
		C.TruckRuns++;
		if (bHighway || (D && D->bLongHaul)) C.HighwayRuns++;
		if (Elapsed >= 20.f) C.BestTruck = (C.BestTruck <= 0.f) ? Elapsed : FMath::Min(C.BestTruck, Elapsed);
		C.TotalHits += FMath::Max(0, Hits);
		if (Hits == 0) C.CleanRuns++;
		const float Km = D ? D->DistanceKm : 1.4f;
		C.TotalKm += Km;
		C.CompletedContracts.Add(ContractId);
		// M5: cargo hauled counter (18 classes) + company ledger + market churn / own-trailer / company-order completion.
		if (D)
		{
			if (C.CargoHauled.Num() != 18) C.CargoHauled.SetNumZeroed(18);
			const int32 CT = (int32)D->CargoType;
			if (CT >= 0 && CT < 18) C.CargoHauled[CT]++;
		}
		ShanhaiCompany::AddLedger(C, TEXT("运费收入"), FString::Printf(TEXT("%s · %s"), D ? *D->Title : *ContractId, *ContractId), Out.Reward, ContractId, Out.Reward, 0);
		if (D && (D->bDynamic || D->bOwnTrailer || D->bCompanyOrder))
		{
			ShanhaiMarket::OnOfferCompleted(C, ContractId);
			if (Out.bOwnTrailerOffer && !Out.bCompanyOrder) { C.OwnOrdersDone++; } // player-completed own-trailer dedicated offer
		}
		Out.OwnOrdersDoneAfter = C.OwnOrdersDone;
		Out.CompanyOrdersDoneAfter = C.CompanyOrdersDone;

		// M4 city / corridor run records + long-haul / night-timed counters
		if (bM4 && D)
		{
			AddCityRun(C, D->CityId, Out.Stars);
			if (D->CityId == TEXT("corridor"))
			{
				if (!D->FromCity.IsEmpty()) AddCityRun(C, D->FromCity, Out.Stars);
				if (!D->ToCity.IsEmpty() && D->ToCity != D->FromCity) AddCityRun(C, D->ToCity, Out.Stars);
			}
			if (D->bLongHaul) C.LongHaulRuns++;
			if (D->TimeLimit > 0.f || D->Weather == TEXT("Night")) C.NightTimedRuns++;
		}
		else if (D && (D->TimeLimit > 0.f || D->Weather == TEXT("Night")))
		{
			C.NightTimedRuns++;
		}
		Out.CityRunsAfter = bM4 ? CityRunCount(C, D->CityId) : 0;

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

		// XP / company level (progressive: 600 * level per level) + M4 bonuses (multi-stop / long haul / daily)
		float Gain = 100.f + (Hits == 0 ? 80.f : 0.f) + Km * 20.f + (bHighway ? 20.f : 0.f);
		if (bM4 && D)
		{
			Gain += 15.f * (float)FMath::Max(0, D->Stops.Num() - 2);
			if (D->bLongHaul) Gain += 60.f;
			if (D->bDaily) Gain += 40.f;
			if (Out.bDailyAllDone) Gain += 300.f;
		}
		C.XP += Gain;
		while (C.Level < ShanhaiCareer::MaxLevel && C.XP >= 600.f * (float)C.Level)
		{
			C.XP -= 600.f * (float)C.Level;
			C.Level++;
		}
		Out.XPAfter = Gain;
		Out.LevelAfter = C.Level;

		// reputation (company standing) + credit score for a settled run with no outstanding loan
		const int32 Rep = 6 + (Out.Stars == 3 ? 2 : 0) + ((D && D->bDaily) ? 4 : 0) + ((D && D->bLongHaul) ? 6 : 0) + (Out.bDailyAllDone ? 2 : 0);
		C.Reputation = FMath::Clamp(C.Reputation + Rep, 0, 1000);
		Out.ReputationAfter = C.Reputation;
		C.CreditScore = FMath::Clamp(C.CreditScore + (C.LoanBalance == 0 ? 2 : 0), 300, 850);
		Out.CreditScoreAfter = C.CreditScore;

		// achievements (all rules live in EvaluateMeta; the canal-only achievement was removed with the canal route)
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
		const int32 Done = C.TruckRuns + C.CanalRuns;
		// ---- old 12 (ids / conditions preserved; legacy 24 contract data still feeds them) ----
		if (Done >= 1) Unlock(TEXT("first_job"));
		if (C.CleanRuns >= 5) Unlock(TEXT("clean5"));
		if (C.HighwayRuns >= 1 || C.LongHaulRuns >= 1) Unlock(TEXT("expressway"));
		if (C.Level >= 5) Unlock(TEXT("level5"));
		if (C.OwnedTrucks.Num() >= 2 || OwnedGarageCount(C) >= 2) Unlock(TEXT("fleet"));
		if (C.Money >= 50000) Unlock(TEXT("capital50k"));
		if (Done >= 10) Unlock(TEXT("veteran10"));
		if (C.TotalStars >= 15) Unlock(TEXT("star_collector"));
		// M5: all_routes 改为 M4/M5 可达口径 —— 重庆 / 西安 / 成都 / 走廊 各完成 ≥1 单（旧四线 legacy 组不再作为条件）
		if (CityRunCount(C, TEXT("chongqing")) >= 1 && CityRunCount(C, TEXT("xian")) >= 1 && CityRunCount(C, TEXT("chengdu")) >= 1 && CityRunCount(C, TEXT("corridor")) >= 1) Unlock(TEXT("all_routes"));
		if (C.IntactStreak >= 3) Unlock(TEXT("clean_chain"));
		if (CountNightOrTimedRuns(C) >= 3) Unlock(TEXT("night_owl"));
		// ---- M4: 12 new achievements (exploration / daily / long-term) ----
		if (C.VisitedCities.Contains(TEXT("chongqing")) && C.VisitedCities.Contains(TEXT("xian")) && C.VisitedCities.Contains(TEXT("chengdu"))) Unlock(TEXT("three_cities"));
		if (ShanhaiExplore::TotalOfficialLandmarks() > 0 && ShanhaiExplore::AllOfficialLandmarksFound(C) >= ShanhaiExplore::TotalOfficialLandmarks()) Unlock(TEXT("landmark_all"));
		for (const ShanhaiExplore::FCityInfo& Ci : ShanhaiExplore::Cities()) { if (ShanhaiExplore::ExplorationPct(C, Ci.Id) >= 100) { Unlock(TEXT("explore_100")); break; } }
		if (C.DailyDoneDays >= 1 || C.DailyDone.Num() > 0) Unlock(TEXT("daily_first"));
		if (C.DailyBestStreak >= 3) Unlock(TEXT("daily_streak3"));
		if (C.BestIntactStreak >= 10) Unlock(TEXT("intact10"));
		if (C.ThreeStarRuns >= 20) Unlock(TEXT("three_star_master"));
		if (C.LongHaulRuns >= 1) Unlock(TEXT("long_haul"));
		if (C.OwnedTrucks.Num() >= 3) Unlock(TEXT("fleet3"));
		if (C.GaragesV4.Num() >= 3) Unlock(TEXT("garage3"));
		if (C.HiredDrivers.Num() >= 5) Unlock(TEXT("driver5"));
		if (C.Reputation >= 500) Unlock(TEXT("reputation"));
		// ---- M5: 12 company / fleet achievements ----
		int32 Hired = 0; for (const FDriverState& D : C.DriverStates) { if (D.bHired) Hired++; }
		if (Hired < 1 && C.HiredDrivers.Num() > 0) Hired = C.HiredDrivers.Num();
		if (Hired >= 1) Unlock(TEXT("first_driver"));
		if (C.TrailersBought >= 1) Unlock(TEXT("first_trailer"));
		if (C.DriverTripsTotal >= 1) Unlock(TEXT("first_driver_trip"));
		if (C.TractorUnits.Num() >= 9) Unlock(TEXT("fleet9"));
		if (C.Level >= ShanhaiCareer::MaxLevel) Unlock(TEXT("company_lv10"));
		if (Hired >= 9) Unlock(TEXT("driver9"));
		{
			bool bBox = false, bReefer = false, bFlat = false;
			for (const FTrailerUnit& T : C.TrailerUnits) { if (T.TypeId == TEXT("box")) bBox = true; else if (T.TypeId == TEXT("reefer")) bReefer = true; else if (T.TypeId == TEXT("flatbed")) bFlat = true; }
			if (bBox && bReefer && bFlat) Unlock(TEXT("trailer3"));
			bool bL = false, bM = false, bE = false, bH = false;
			for (const FTractorUnit& T : C.TractorUnits) { if (T.ModelId == TEXT("sh_light")) bL = true; else if (T.ModelId == TEXT("sh_mid")) bM = true; else if (T.ModelId == TEXT("sh_eco")) bE = true; else if (T.ModelId == TEXT("sh_heavy")) bH = true; }
			if (bL && bM && bE && bH) Unlock(TEXT("tractor4"));
		}
		if (GarageLevel(C, TEXT("chongqing")) >= 3 && GarageLevel(C, TEXT("xian")) >= 3 && GarageLevel(C, TEXT("chengdu")) >= 3) Unlock(TEXT("garage_max"));
		if (C.OwnOrdersDone >= 10) Unlock(TEXT("own_order10"));
		if (C.Money >= 100000) Unlock(TEXT("capital100k"));
		{
			int32 Have = 0;
			if (C.CargoHauled.Num() >= 18) { for (int32 i = 0; i < 18; ++i) if (C.CargoHauled[i] > 0) Have++; }
			if (Have >= 18) Unlock(TEXT("cargo18"));
		}
		{
			static const TCHAR* const BranchRoads[4] = { TEXT("chongqing|cq_airport_loop"), TEXT("chongqing|cq_guanyinqiao_loop"), TEXT("chongqing|cq_nanbin_loop"), TEXT("chongqing|cq_ciqikou_loop") };
			bool bAll = true;
			for (const TCHAR* R : BranchRoads) if (!C.RoadsFound.Contains(R)) { bAll = false; break; }
			if (bAll) Unlock(TEXT("cq_branches"));
		}
		return NewTitles;
	}

	// ================= M4: trucks / garages / drivers / loans / credit / reputation =================

	const TArray<FShanhaiTruckDef>& TruckCatalog()
	{
		static TArray<FShanhaiTruckDef> T;
		if (T.Num() == 0)
		{
			auto Add = [](const TCHAR* Id, const TCHAR* Name, const TCHAR* Desc, int32 Price, int32 MinLevel, int32 Tier, float LoadT, float FuelFactor, float SpeedFactor)
			{
				FShanhaiTruckDef D; D.Id = Id; D.Name = Name; D.Desc = Desc; D.Price = Price; D.MinLevel = MinLevel; D.Tier = Tier;
				D.LoadT = LoadT; D.FuelFactor = FuelFactor; D.SpeedFactor = SpeedFactor; T.Add(D);
			};
			// M5: 4 tractor heads (multi-purchase allowed; every driver must bind one; the player can switch their own).
			Add(TEXT("sh_light"), TEXT("山城轻骑 · 4×2 牵引车头"), TEXT("入门车头 · 省油灵活，可换挂车 · 新档自带 1 辆"), 12000, 1, 0, 12.0f, 0.86f, 0.97f);
			Add(TEXT("sh_mid"), TEXT("秦川中继 · 6×2 牵引车头"), TEXT("中档车头 · 可拉 16–17t 重货 · 限时单余量 +3%"), 26000, 2, 1, 17.0f, 1.00f, 1.03f);
			Add(TEXT("sh_eco"), TEXT("雾都电驱 · 4×2 电动牵引车头"), TEXT("最省油（EcoBonus 最易拿）· 载重一般"), 38000, 3, 1, 14.0f, 0.68f, 1.01f);
			Add(TEXT("sh_heavy"), TEXT("成渝重卡 · 6×4 干线牵引车头"), TEXT("24t 重载 + 长途干线 · 油耗偏高"), 46000, 4, 2, 24.0f, 1.12f, 1.06f);
		}
		return T;
	}

	const FShanhaiTruckDef* FindTruck(const FString& Id)
	{
		for (const FShanhaiTruckDef& T : TruckCatalog()) { if (T.Id == Id) return &T; }
		return nullptr;
	}

	const FShanhaiTruckDef& CurrentTruck(const FShanhaiCareer& C)
	{
		if (const FShanhaiTruckDef* T = FindTruck(C.CurrentTruck)) return *T;
		return TruckCatalog()[0];
	}

	const TArray<FShanhaiGarageDef>& GarageCatalog()
	{
		static TArray<FShanhaiGarageDef> G;
		if (G.Num() == 0)
		{
			auto Add = [](const TCHAR* CityId, const TCHAR* Name, const TCHAR* Desc, int32 BuyPrice)
			{
				FShanhaiGarageDef X; X.CityId = CityId; X.Name = Name; X.Desc = Desc; X.BuyPrice = BuyPrice;
				X.UpgradeCost[0] = 12000; X.UpgradeCost[1] = 20000; G.Add(X);
			};
			Add(TEXT("chongqing"), TEXT("山城车库"), TEXT("重庆母港 · 新档已拥有 Lv.1"), 0);
			Add(TEXT("xian"), TEXT("长安车库"), TEXT("西安 · 古城墙外物流园"), 32000);
			Add(TEXT("chengdu"), TEXT("蓉城车库"), TEXT("成都 · 天府大道配送基地"), 36000);
		}
		return G;
	}

	const FShanhaiGarageDef* FindGarage(const FString& CityId)
	{
		const FString N = ShanhaiExplore::NormalizeCity(CityId);
		for (const FShanhaiGarageDef& G : GarageCatalog()) { if (G.CityId == N) return &G; }
		return nullptr;
	}

	const TArray<FShanhaiDriverDef>& DriverCatalog()
	{
		static TArray<FShanhaiDriverDef> D;
		if (D.Num() == 0)
		{
			auto Add = [](const TCHAR* Id, const TCHAR* Name, const TCHAR* Desc, int32 Skill, int32 HireCost, int32 Safety, int32 Punctual, int32 Business, int32 WageBase, int32 WagePerKm, const TCHAR* Home)
			{
				FShanhaiDriverDef X; X.Id = Id; X.Name = Name; X.Desc = Desc; X.Skill = Skill; X.HireCost = HireCost;
				X.SkillSafety = Safety; X.SkillPunctual = Punctual; X.SkillBusiness = Business; X.WageBase = WageBase; X.WagePerKm = WagePerKm; X.HomeRegion = Home; D.Add(X);
			};
			// ---- existing 6 (M4 roster kept; ids / names / hire costs unchanged) ----
			Add(TEXT("drv_zhou"), TEXT("周师傅"), TEXT("山城老司机 · 坡道熟手"), 2, 6000, 3, 2, 1, 100, 10, TEXT("chongqing"));
			Add(TEXT("drv_lin"), TEXT("林师傅"), TEXT("长安线熟手 · 夜班稳"), 3, 9000, 2, 4, 2, 120, 11, TEXT("xian"));
			Add(TEXT("drv_tang"), TEXT("唐师傅"), TEXT("蓉城配送 · 城内活地图"), 3, 10000, 2, 3, 3, 120, 11, TEXT("chengdu"));
			Add(TEXT("drv_he"), TEXT("何师傅"), TEXT("冷链专线 · 温控老手"), 4, 13000, 4, 3, 2, 150, 13, TEXT("chongqing"));
			Add(TEXT("drv_ma"), TEXT("马师傅"), TEXT("长途干线 · 渝陕成渝"), 4, 15000, 3, 4, 3, 160, 14, TEXT("corridor"));
			Add(TEXT("drv_su"), TEXT("苏师傅"), TEXT("金牌司机 · 五星车组"), 5, 18000, 4, 4, 5, 200, 16, TEXT("corridor"));
			// ---- M5: 6 new drivers (12 total; max 9 hired at 3 cities Lv3, 3 remain on the bench) ----
			Add(TEXT("drv_guo"), TEXT("郭师傅"), TEXT("山城夜班 · 稳字当头"), 3, 8000, 4, 2, 2, 110, 10, TEXT("chongqing"));
			Add(TEXT("drv_shen"), TEXT("沈师傅"), TEXT("高速准点 · 时间观念强"), 3, 11000, 3, 4, 2, 140, 12, TEXT("xian"));
			Add(TEXT("drv_han"), TEXT("韩师傅"), TEXT("商务议价 · 运费谈判高手"), 3, 12000, 2, 2, 4, 130, 13, TEXT("chengdu"));
			Add(TEXT("drv_luo"), TEXT("罗师傅"), TEXT("冷链专线 · 温控与安全"), 4, 15000, 4, 3, 3, 170, 14, TEXT("chongqing"));
			Add(TEXT("drv_wei"), TEXT("魏师傅"), TEXT("长途急运 · 守时标杆"), 4, 17000, 3, 5, 3, 180, 15, TEXT("corridor"));
			Add(TEXT("drv_jiang"), TEXT("蒋师傅"), TEXT("金牌车长 · 三项全能"), 5, 24000, 5, 4, 5, 220, 18, TEXT("corridor"));
		}
		return D;
	}

	const FShanhaiDriverDef* FindDriver(const FString& Id)
	{
		for (const FShanhaiDriverDef& D : DriverCatalog()) { if (D.Id == Id) return &D; }
		return nullptr;
	}

	int32 GarageLevel(const FShanhaiCareer& C, const FString& CityId)
	{
		const FString N = ShanhaiExplore::NormalizeCity(CityId);
		for (const FString& E : C.GaragesV4)
		{
			FString City, Lv;
			if (E.Split(TEXT("|"), &City, &Lv) && City == N) return FMath::Clamp(FCString::Atoi(*Lv), 1, 3);
		}
		return 0;
	}

	int32 OwnedGarageCount(const FShanhaiCareer& C) { return C.GaragesV4.Num(); }

	FString DriverPost(const FShanhaiCareer& C, const FString& DriverId)
	{
		// M5: read-only legacy helper (region). New economy lives in ShanhaiCompany.
		return ShanhaiCompany::LegacyDriverPost(C, DriverId);
	}

	int32 DriverIncomeFor(const FShanhaiCareer& C, const FString& DriverId)
	{
		// M5: deprecated passive-income estimate kept for old UI/scripts only — never paid by ApplyRun anymore.
		return ShanhaiCompany::LegacyDriverIncomeFor(C, DriverId);
	}

	int32 DriverIncome(const FShanhaiCareer& C)
	{
		int32 Sum = 0;
		for (const FString& Id : C.HiredDrivers) Sum += ShanhaiCompany::LegacyDriverIncomeFor(C, Id);
		return Sum;
	}

	int32 CityRunCount(const FShanhaiCareer& C, const FString& CityId)
	{
		const FString N = ShanhaiExplore::NormalizeCity(CityId);
		for (const FString& E : C.CityRuns)
		{
			TArray<FString> P; E.ParseIntoArray(P, TEXT("|"), false);
			if (P.Num() >= 2 && P[0] == N) return FMath::Max(0, FCString::Atoi(*P[1]));
		}
		return 0;
	}

	int32 CityStarCount(const FShanhaiCareer& C, const FString& CityId)
	{
		const FString N = ShanhaiExplore::NormalizeCity(CityId);
		for (const FString& E : C.CityRuns)
		{
			TArray<FString> P; E.ParseIntoArray(P, TEXT("|"), false);
			if (P.Num() >= 3 && P[0] == N) return FMath::Max(0, FCString::Atoi(*P[2]));
		}
		return 0;
	}

	int32 CityBestStars(const FShanhaiCareer& C, const FString& CityId)
	{
		const FString N = ShanhaiExplore::NormalizeCity(CityId);
		for (const FString& E : C.CityRuns)
		{
			TArray<FString> P; E.ParseIntoArray(P, TEXT("|"), false);
			if (P.Num() >= 4 && P[0] == N) return FMath::Clamp(FCString::Atoi(*P[3]), 0, 3);
		}
		return 0;
	}

	void AddCityRun(FShanhaiCareer& C, const FString& CityId, int32 Stars)
	{
		const FString N = ShanhaiExplore::NormalizeCity(CityId);
		if (N.IsEmpty()) return;
		for (FString& E : C.CityRuns)
		{
			TArray<FString> P; E.ParseIntoArray(P, TEXT("|"), false);
			if (P.Num() >= 4 && P[0] == N)
			{
				const int32 Runs = FMath::Max(0, FCString::Atoi(*P[1])) + 1;
				const int32 Total = FMath::Max(0, FCString::Atoi(*P[2])) + FMath::Clamp(Stars, 0, 3);
				const int32 Best = FMath::Max(FMath::Clamp(FCString::Atoi(*P[3]), 0, 3), FMath::Clamp(Stars, 0, 3));
				E = FString::Printf(TEXT("%s|%d|%d|%d"), *N, Runs, Total, Best);
				return;
			}
		}
		C.CityRuns.Add(FString::Printf(TEXT("%s|1|%d|%d"), *N, FMath::Clamp(Stars, 0, 3), FMath::Clamp(Stars, 0, 3)));
	}

	int32 CreditLimit(const FShanhaiCareer& C)
	{
		const int32 Limit = 6000 + 3000 * C.Level + 2000 * OwnedGarageCount(C) + 40 * FMath::Max(0, C.CreditScore - 600) + 5 * FMath::Min(C.Reputation, 600);
		return FMath::Clamp(Limit, 6000, 80000);
	}

	int32 AvailableCredit(const FShanhaiCareer& C) { return FMath::Max(0, CreditLimit(C) - C.LoanBalance); }
	float LoanRate(const FShanhaiCareer& C) { return C.CreditScore >= 700 ? 0.015f : 0.02f; }

	const TCHAR* CreditTierName(int32 Score)
	{
		if (Score >= 800) return TEXT("卓越");
		if (Score >= 700) return TEXT("优良");
		if (Score >= 600) return TEXT("良好");
		return TEXT("普通");
	}

	const TCHAR* LevelTitle(int32 Level)
	{
		if (Level >= 10) return TEXT("全国联运");
		if (Level >= 8) return TEXT("区域龙头");
		if (Level >= 5) return TEXT("知名联运");
		if (Level >= 3) return TEXT("成长车队");
		return TEXT("新锐车队");
	}

	const TCHAR* ReputationTierName(int32 Reputation)
	{
		if (Reputation >= 600) return TEXT("传奇");
		if (Reputation >= 300) return TEXT("知名");
		if (Reputation >= 100) return TEXT("可靠");
		return TEXT("新锐");
	}

	float TruckSpeedFactor(const FShanhaiCareer& C) { return CurrentTruck(C).SpeedFactor; }

	float EcoFuelThreshold(const FShanhaiCareer& C)
	{
		return FMath::Clamp(0.78f * (0.80f + 0.20f * CurrentTruck(C).FuelFactor), 0.62f, 0.92f);
	}

	float EffectiveTimeLimit(const FShanhaiCareer& C, const FShanhaiContractDef& D)
	{
		if (D.CityId.IsEmpty()) return D.TimeLimit; // legacy contracts keep their exact old time limits
		return D.TimeLimit * TruckSpeedFactor(C);
	}

	bool CanTakeContract(const FShanhaiCareer& C, const FShanhaiContractDef& D, FString* OutWhy)
	{
		if (C.Level < D.MinLevel)
		{
			if (OutWhy) *OutWhy = FString::Printf(TEXT("等级不足 · 需 Lv.%d"), D.MinLevel);
			return false;
		}
		const FShanhaiTruckDef& T = CurrentTruck(C);
		// M5: own-trailer offers (TrailerMask != 0) need the current trailer type; base 12-class cargo is 通用货源 (any/no trailer).
		if (D.TrailerMask != 0)
		{
			const int32 CurMask = ShanhaiCompany::TrailerMaskOfCurrent(C);
			if ((D.TrailerMask & CurMask) == 0)
			{
				if (OutWhy) *OutWhy = FString::Printf(TEXT("挂车不匹配 · 需 %s挂车"), *ShanhaiCompany::TrailerTypeMaskLabel(D.TrailerMask));
				return false;
			}
		}
		const float Load = ShanhaiCompany::EffectiveLoadT(C); // tractor LoadT + current trailer LoadBonusT
		if ((float)D.WeightT > Load + 0.01f)
		{
			if (OutWhy) *OutWhy = FString::Printf(TEXT("载重不足 · 需 %dt 车（当前 %.1ft）"), D.WeightT, Load);
			return false;
		}
		return true;
	}

	FBusinessResult BuyTruck(FShanhaiCareer& C, const FString& TruckId)
	{
		// M5: legacy entry — buys a new tractor unit into the first owned city with a free slot (multiple units of one model allowed).
		FString City;
		for (const FString& E : C.GaragesV4)
		{
			FString Ci, Lv;
			if (E.Split(TEXT("|"), &Ci, &Lv) && ShanhaiCompany::TractorCountInCity(C, Ci) < FMath::Clamp(FCString::Atoi(*Lv), 1, 3)) { City = Ci; break; }
		}
		if (City.IsEmpty()) { FBusinessResult R; R.Msg = TEXT("所有车库车位已满 · 请升级车库或在他城购买"); return R; }
		return ShanhaiCompany::BuyTractor(C, TruckId, City, true);
	}

	FBusinessResult SelectTruck(FShanhaiCareer& C, const FString& TruckId)
	{
		for (const FTractorUnit& U : C.TractorUnits) { if (U.ModelId == TruckId && U.DriverId.IsEmpty()) return ShanhaiCompany::SelectTractor(C, U.Uid); }
		FBusinessResult R; R.Msg = TEXT("没有空闲的该款车头（可能已绑定司机或尚未拥有）"); return R;
	}

	FBusinessResult BuyOrUpgradeGarage(FShanhaiCareer& C, const FString& CityId)
	{
		FBusinessResult R;
		const FString N = ShanhaiExplore::NormalizeCity(CityId);
		const FShanhaiGarageDef* G = FindGarage(N);
		if (!G) { R.Msg = TEXT("未知城市车库"); return R; }
		const int32 Lv = GarageLevel(C, N);
		int32 Cost = 0;
		if (Lv == 0) Cost = G->BuyPrice;
		else if (Lv < 3) Cost = G->UpgradeCost[Lv - 1];
		else { R.Msg = TEXT("车库已达最高等级 Lv.3"); return R; }
		if (C.Money < Cost) { R.Msg = FString::Printf(TEXT("资金不足 · 还差 ¥%d"), Cost - C.Money); return R; }
		C.Money -= Cost;
		bool bFound = false;
		for (FString& E : C.GaragesV4)
		{
			FString City, OldLv;
			if (E.Split(TEXT("|"), &City, &OldLv) && City == N) { E = FString::Printf(TEXT("%s|%d"), *N, Lv + 1); bFound = true; break; }
		}
		if (!bFound) C.GaragesV4.Add(FString::Printf(TEXT("%s|%d"), *N, 1));
		R.bOk = true; R.Cost = Cost;
		R.Msg = Lv == 0 ? FString::Printf(TEXT("已购入 %s · 车位/司机位 +1"), *G->Name) : FString::Printf(TEXT("%s 升级至 Lv.%d · 车位/司机位 +1"), *G->Name, Lv + 1);
		ShanhaiCompany::AddLedger(C, TEXT("车库"), R.Msg, -Cost, N, 0, Cost);
		SyncMirrors(C);
		R.NewAchievements = EvaluateMeta(C);
		return R;
	}

	FBusinessResult HireDriver(FShanhaiCareer& C, const FString& DriverId, const FString& Region)
	{
		// M5: 12-driver roster; driver slots = sum(garage levels) (max 9); a hired driver auto-binds an idle tractor if one exists.
		return ShanhaiCompany::HireDriver(C, DriverId, Region);
	}

	FBusinessResult AssignDriver(FShanhaiCareer& C, const FString& DriverId, const FString& PostId)
	{
		// M5: legacy post API -> region assignment (chongqing / xian / chengdu / corridor); a driver on the road finishes the trip first.
		const FString N = ShanhaiExplore::NormalizeCity(PostId);
		if (N != TEXT("corridor") && N != TEXT("chongqing") && N != TEXT("xian") && N != TEXT("chengdu")) { FBusinessResult R; R.Msg = TEXT("未知区域（重庆/西安/成都/走廊）"); return R; }
		return ShanhaiCompany::AssignDriverRegion(C, DriverId, N);
	}

	FBusinessResult Borrow(FShanhaiCareer& C, int32 Amount)
	{
		FBusinessResult R;
		if (Amount <= 0 || Amount % 1000 != 0) { R.Msg = TEXT("借款需为 ¥1,000 的整数倍"); return R; }
		const int32 Avail = AvailableCredit(C);
		if (Amount > Avail) { R.Msg = FString::Printf(TEXT("超出可用额度 ¥%d"), Avail); return R; }
		C.Money += Amount;
		C.LoanBalance += Amount;
		C.LoanBorrowed += Amount;
		C.CreditScore = FMath::Max(300, C.CreditScore - 5);
		ShanhaiCompany::AddLedger(C, TEXT("贷款"), FString::Printf(TEXT("借款 ¥%d · 待还 ¥%d"), Amount, C.LoanBalance), Amount, TEXT("loan"), Amount, 0);
		R.bOk = true; R.Cost = -Amount;
		R.Msg = FString::Printf(TEXT("已借款 ¥%d · 每次结算计息 %.1f%%"), Amount, LoanRate(C) * 100.f);
		return R;
	}

	FBusinessResult Repay(FShanhaiCareer& C, int32 Amount)
	{
		FBusinessResult R;
		if (Amount <= 0) { R.Msg = TEXT("还款金额无效"); return R; }
		if (C.LoanBalance <= 0) { R.Msg = TEXT("当前没有待还借款"); return R; }
		const int32 Pay = FMath::Min(Amount, FMath::Min(C.LoanBalance, C.Money));
		if (Pay <= 0) { R.Msg = TEXT("资金不足"); return R; }
		C.Money -= Pay;
		C.LoanBalance -= Pay;
		C.LoanRepaid += Pay;
		C.CreditScore = FMath::Clamp(C.CreditScore + 4 + 2 * (Pay / 1000), 300, 850);
		ShanhaiCompany::AddLedger(C, TEXT("还款"), FString::Printf(TEXT("还款 ¥%d · 剩余待还 ¥%d"), Pay, C.LoanBalance), -Pay, TEXT("loan"), 0, Pay);
		R.bOk = true; R.Cost = Pay;
		R.Msg = FString::Printf(TEXT("已还款 ¥%d · 剩余待还 ¥%d · 信用 %d"), Pay, C.LoanBalance, C.CreditScore);
		return R;
	}
	// ================= M4: exploration / city events =================

	namespace
	{
		void AppendAch(TArray<FString>* Out, const TArray<FString>& Titles)
		{
			if (Out) { for (const FString& T : Titles) { if (!Out->Contains(T)) Out->Add(T); } }
		}
	}

	bool NotifyVisit(FShanhaiCareer& C, const FString& CityId, TArray<FString>* OutNewAch)
	{
		const FString N = ShanhaiExplore::NormalizeCity(CityId);
		if (N != TEXT("chongqing") && N != TEXT("xian") && N != TEXT("chengdu")) return false;
		if (C.VisitedCities.Contains(N)) return false;
		C.VisitedCities.Add(N);
		AppendAch(OutNewAch, EvaluateMeta(C));
		return true;
	}

	bool NotifyLandmark(FShanhaiCareer& C, const FString& Slug, TArray<FString>* OutNewAch)
	{
		FString S = Slug.TrimStartAndEnd();
		S.ToLowerInline();
		if (S.IsEmpty() || S.Len() > 64) return false;
		if (C.LandmarksFound.Contains(S)) return false;
		C.LandmarksFound.Add(S);
		AppendAch(OutNewAch, EvaluateMeta(C));
		return true;
	}

	bool NotifyRoad(FShanhaiCareer& C, const FString& CityId, const FString& RoadId, TArray<FString>* OutNewAch)
	{
		FString Cty = ShanhaiExplore::NormalizeCity(CityId);
		FString Rd = RoadId.TrimStartAndEnd();
		if (Rd.IsEmpty()) return false;
		if (Cty.IsEmpty() || Cty == TEXT("all"))
		{
			// infer the city from the road id prefix (cq_ / xa_ / cd_ / cy_ / yx_)
			if (Rd.StartsWith(TEXT("cq_"))) Cty = TEXT("chongqing");
			else if (Rd.StartsWith(TEXT("xa_"))) Cty = TEXT("xian");
			else if (Rd.StartsWith(TEXT("cd_"))) Cty = TEXT("chengdu");
			else Cty = TEXT("corridor");
		}
		const FString Key = FString::Printf(TEXT("%s|%s"), *Cty, *Rd);
		if (C.RoadsFound.Contains(Key)) return false;
		C.RoadsFound.Add(Key);
		AppendAch(OutNewAch, EvaluateMeta(C));
		return true;
	}

	bool NotifyStop(FShanhaiCareer& C, const FString& CityId, const FString& PoiId, TArray<FString>* OutNewAch)
	{
		FString Poi = PoiId.TrimStartAndEnd();
		if (Poi.IsEmpty()) return false;
		FString Cty = ShanhaiExplore::NormalizeCity(CityId);
		if (Cty.IsEmpty() || Cty == TEXT("all")) Cty = ShanhaiExplore::CityOfPoi(Poi);
		if (Cty.IsEmpty()) Cty = TEXT("corridor");
		const FString Key = FString::Printf(TEXT("%s|%s"), *Cty, *Poi);
		if (C.StopsFound.Contains(Key)) return false;
		C.StopsFound.Add(Key);
		AppendAch(OutNewAch, EvaluateMeta(C));
		return true;
	}

	const TArray<FShanhaiContractDef>& LegacyContracts() { return Contracts(); }

	const TCHAR* AchievementGroup(const FString& Id)
	{
		if (Id == TEXT("first_job")) return TEXT("启程");
		if (Id == TEXT("three_cities") || Id == TEXT("landmark_all") || Id == TEXT("explore_100") || Id == TEXT("cq_branches")) return TEXT("探索");
		if (Id == TEXT("daily_first") || Id == TEXT("daily_streak3")) return TEXT("每日");
		if (Id == TEXT("level5") || Id == TEXT("fleet") || Id == TEXT("capital50k") || Id == TEXT("fleet3") || Id == TEXT("garage3") || Id == TEXT("driver5") || Id == TEXT("reputation")
			|| Id == TEXT("first_driver") || Id == TEXT("first_trailer") || Id == TEXT("first_driver_trip") || Id == TEXT("fleet9") || Id == TEXT("cargo18") || Id == TEXT("company_lv10")
			|| Id == TEXT("driver9") || Id == TEXT("trailer3") || Id == TEXT("tractor4") || Id == TEXT("garage_max") || Id == TEXT("own_order10") || Id == TEXT("capital100k")) return TEXT("经营");
		return TEXT("驾驶");
	}

	FString AchievementProgress(const FShanhaiCareer& C, const FString& Id)
	{
		auto Ratio = [](int32 A, int32 B) { return FString::Printf(TEXT("%d/%d"), FMath::Clamp(A, 0, B), B); };
		if (Id == TEXT("first_job")) return Ratio(C.TruckRuns + C.CanalRuns, 1);
		if (Id == TEXT("clean5")) return Ratio(C.CleanRuns, 5);
		if (Id == TEXT("expressway")) return Ratio((C.HighwayRuns >= 1 || C.LongHaulRuns >= 1) ? 1 : 0, 1);
		if (Id == TEXT("level5")) return FString::Printf(TEXT("Lv.%d/5"), FMath::Clamp(C.Level, 1, 5));
		if (Id == TEXT("fleet")) return Ratio(FMath::Max(C.OwnedTrucks.Num(), OwnedGarageCount(C)), 2);
		if (Id == TEXT("capital50k")) return FString::Printf(TEXT("¥%d/50,000"), FMath::Min(C.Money, 50000));
		if (Id == TEXT("veteran10")) return Ratio(C.TruckRuns + C.CanalRuns, 10);
		if (Id == TEXT("star_collector")) return Ratio(C.TotalStars, 15);
		if (Id == TEXT("all_routes")) { int32 Mask = CompletedRouteMask(C) & 0xF, N = 0; for (int32 i = 0; i < 4; ++i) if (Mask & (1 << i)) N++; return Ratio(N, 4); }
		if (Id == TEXT("clean_chain")) return Ratio(C.IntactStreak, 3);
		if (Id == TEXT("night_owl")) return Ratio(CountNightOrTimedRuns(C), 3);
		if (Id == TEXT("three_cities")) return Ratio(ShanhaiExplore::VisitedCount(C), 3);
		if (Id == TEXT("landmark_all")) return Ratio(ShanhaiExplore::AllOfficialLandmarksFound(C), ShanhaiExplore::TotalOfficialLandmarks());
		if (Id == TEXT("explore_100")) { int32 Best = 0; for (const ShanhaiExplore::FCityInfo& Ci : ShanhaiExplore::Cities()) Best = FMath::Max(Best, ShanhaiExplore::ExplorationPct(C, Ci.Id)); return FString::Printf(TEXT("%d%%/100%%"), Best); }
		if (Id == TEXT("daily_first")) return Ratio((C.DailyDoneDays >= 1 || C.DailyDone.Num() > 0) ? 1 : 0, 1);
		if (Id == TEXT("daily_streak3")) return Ratio(C.DailyBestStreak, 3);
		if (Id == TEXT("intact10")) return Ratio(C.BestIntactStreak, 10);
		if (Id == TEXT("three_star_master")) return Ratio(C.ThreeStarRuns, 20);
		if (Id == TEXT("long_haul")) return Ratio(C.LongHaulRuns, 1);
		if (Id == TEXT("fleet3")) return Ratio(C.OwnedTrucks.Num(), 3);
		if (Id == TEXT("garage3")) return Ratio(C.GaragesV4.Num(), 3);
		if (Id == TEXT("driver5")) return Ratio(C.HiredDrivers.Num(), 5);
		if (Id == TEXT("reputation")) return Ratio(C.Reputation, 500);
		// ---- M5 ----
		if (Id == TEXT("first_driver")) { int32 H = 0; for (const FDriverState& D : C.DriverStates) if (D.bHired) H++; return Ratio(FMath::Max(H, C.HiredDrivers.Num()), 1); }
		if (Id == TEXT("first_trailer")) return Ratio(C.TrailersBought, 1);
		if (Id == TEXT("first_driver_trip")) return Ratio(C.DriverTripsTotal, 1);
		if (Id == TEXT("fleet9")) return Ratio(C.TractorUnits.Num(), 9);
		if (Id == TEXT("company_lv10")) return FString::Printf(TEXT("Lv.%d/10"), FMath::Clamp(C.Level, 1, 10));
		if (Id == TEXT("driver9")) { int32 H = 0; for (const FDriverState& D : C.DriverStates) if (D.bHired) H++; return Ratio(FMath::Max(H, C.HiredDrivers.Num()), 9); }
		if (Id == TEXT("trailer3")) { bool B = false, R = false, F = false; for (const FTrailerUnit& T : C.TrailerUnits) { if (T.TypeId == TEXT("box")) B = true; else if (T.TypeId == TEXT("reefer")) R = true; else if (T.TypeId == TEXT("flatbed")) F = true; } return Ratio((B ? 1 : 0) + (R ? 1 : 0) + (F ? 1 : 0), 3); }
		if (Id == TEXT("tractor4")) { bool L = false, M = false, E = false, H = false; for (const FTractorUnit& T : C.TractorUnits) { if (T.ModelId == TEXT("sh_light")) L = true; else if (T.ModelId == TEXT("sh_mid")) M = true; else if (T.ModelId == TEXT("sh_eco")) E = true; else if (T.ModelId == TEXT("sh_heavy")) H = true; } return Ratio((L ? 1 : 0) + (M ? 1 : 0) + (E ? 1 : 0) + (H ? 1 : 0), 4); }
		if (Id == TEXT("garage_max")) { int32 N = 0; for (const TCHAR* City : { TEXT("chongqing"), TEXT("xian"), TEXT("chengdu") }) if (GarageLevel(C, City) >= 3) N++; return Ratio(N, 3); }
		if (Id == TEXT("own_order10")) return Ratio(C.OwnOrdersDone, 10);
		if (Id == TEXT("capital100k")) return FString::Printf(TEXT("¥%d/100,000"), FMath::Min(C.Money, 100000));
		if (Id == TEXT("cargo18")) { int32 N = 0; if (C.CargoHauled.Num() >= 18) for (int32 i = 0; i < 18; ++i) if (C.CargoHauled[i] > 0) N++; return Ratio(N, 18); }
		if (Id == TEXT("cq_branches")) { int32 N = 0; for (const TCHAR* R : { TEXT("chongqing|cq_airport_loop"), TEXT("chongqing|cq_guanyinqiao_loop"), TEXT("chongqing|cq_nanbin_loop"), TEXT("chongqing|cq_ciqikou_loop") }) if (C.RoadsFound.Contains(R)) N++; return Ratio(N, 4); }
		return FString();
	}

	FString DebugSummary(const FShanhaiCareer& C)
	{
		return FString::Printf(TEXT("company=%s money=%d lv=%d xp=%.0f/%.0f trucks=%d garages=%d drivers=%d runs=%d(truck %d/hw %d) clean=%d streak=%d/%d ach=%d/%d km=%.1f stars=%d best=%d three=%d intact=%d/%d | v4 visited=%d landmarks=%d roads=%d stops=%d credit=%d rep=%d loan=%d dailyStreak=%d"),
			*C.CompanyName, C.Money, C.Level, C.XP, C.XPForNextLevel(), C.OwnedTrucks.Num(), OwnedGarageCount(C), C.HiredDrivers.Num(),
			C.TruckRuns + C.CanalRuns, C.TruckRuns, C.HighwayRuns, C.CleanRuns, C.CleanStreak, C.BestStreak, C.Achievements.Num(), Achievements().Num(), C.TotalKm,
			C.TotalStars, C.BestStars, C.ThreeStarRuns, C.IntactStreak, C.BestIntactStreak,
			C.VisitedCities.Num(), C.LandmarksFound.Num(), C.RoadsFound.Num(), C.StopsFound.Num(), C.CreditScore, C.Reputation, C.LoanBalance, C.DailyStreak);
	}
}
