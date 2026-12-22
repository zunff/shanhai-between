// Copyright (c) 2026 Shanhai Between. All Rights Reserved.
// M5 3-slot local save management (see ShanhaiSaveSlots.h for the layout).
#include "ShanhaiSaveSlots.h"
#include "ShanhaiCompany.h"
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
	const FFileHelper::EEncodingOptions SlotEnc = FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM;

	FString MetaFile(const FString& SavedDir) { return ShanhaiSaveSlots::SlotsDir(SavedDir) / TEXT("slots.json"); }
	FString LegacyCareerFile(const FString& SavedDir) { return SavedDir / TEXT("shanhai_career.json"); }

	void EnsureDir(const FString& Dir) { IFileManager::Get().MakeDirectory(*Dir, true); }

	bool AtomicWrite(const FString& Path, const FString& Raw)
	{
		const FString Tmp = Path + TEXT(".tmp");
		if (!FFileHelper::SaveStringToFile(Raw, *Tmp, SlotEnc)) { IFileManager::Get().Delete(*Tmp, false, true, true); return false; }
		if (!IFileManager::Get().Move(*Path, *Tmp, true, true)) { IFileManager::Get().Delete(*Tmp, false, true, true); return false; }
		return true;
	}

	FDateTime FileTime(const FString& Path)
	{
		return IFileManager::Get().GetTimeStamp(*Path);
	}

	bool ReadMetaJson(const FString& SavedDir, TMap<int32, int64>& OutSavedAt, int32& OutLastSlot)
	{
		OutSavedAt.Reset(); OutLastSlot = 0;
		FString Raw;
		if (!FFileHelper::LoadFileToString(Raw, *MetaFile(SavedDir))) return false;
		TSharedPtr<FJsonObject> O;
		if (!FJsonSerializer::Deserialize(TJsonReaderFactory<TCHAR>::Create(Raw), O) || !O.IsValid()) return false;
		double V = 0.0;
		if (O->TryGetNumberField(TEXT("lastSlot"), V)) OutLastSlot = FMath::Clamp((int32)FMath::RoundToInt(V), 0, 3);
		const TArray<TSharedPtr<FJsonValue>>* Arr = nullptr;
		if (O->TryGetArrayField(TEXT("slots"), Arr) && Arr)
		{
			for (const TSharedPtr<FJsonValue>& E : *Arr)
			{
				if (!E.IsValid() || E->Type != EJson::Object) continue;
				const TSharedPtr<FJsonObject> X = E->AsObject();
				double S = 0.0, T = 0.0;
				if (X->TryGetNumberField(TEXT("slot"), S) && X->TryGetNumberField(TEXT("savedAtUtc"), T)) OutSavedAt.Add((int32)FMath::RoundToInt(S), (int64)FMath::RoundToDouble(T));
			}
		}
		return true;
	}

	void WriteMetaJson(const FString& SavedDir, int32 LastSlot, const TMap<int32, int64>* OverrideSavedAt = nullptr)
	{
		TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
		O->SetNumberField(TEXT("version"), 1);
		O->SetNumberField(TEXT("lastSlot"), LastSlot);
		TArray<TSharedPtr<FJsonValue>> Arr;
		for (int32 Slot = 1; Slot <= ShanhaiSaveSlots::NumSlots; ++Slot)
		{
			const FString File = ShanhaiSaveSlots::SlotFile(SavedDir, Slot);
			if (!IFileManager::Get().FileExists(*File)) continue;
			FString Raw;
			if (!FFileHelper::LoadFileToString(Raw, *File)) continue;
			FShanhaiCareer C;
			if (!ShanhaiCareer::ParseJson(Raw, C, nullptr)) continue;
			int64 SavedAt = 0;
			if (OverrideSavedAt && OverrideSavedAt->Contains(Slot)) SavedAt = OverrideSavedAt->FindRef(Slot);
			else SavedAt = FileTime(File).ToUnixTimestamp();
			TSharedRef<FJsonObject> X = MakeShared<FJsonObject>();
			X->SetNumberField(TEXT("slot"), Slot);
			X->SetNumberField(TEXT("savedAtUtc"), (double)SavedAt);
			X->SetStringField(TEXT("company"), C.CompanyName);
			X->SetNumberField(TEXT("money"), C.Money);
			X->SetNumberField(TEXT("level"), C.Level);
			X->SetNumberField(TEXT("brand"), C.Brand);
			Arr.Add(MakeShared<FJsonValueObject>(X));
		}
		O->SetArrayField(TEXT("slots"), Arr);
		FString Out;
		{
			TSharedRef<TJsonWriter<>> W = TJsonWriterFactory<>::Create(&Out);
			FJsonSerializer::Serialize(O, W);
		}
		EnsureDir(ShanhaiSaveSlots::SlotsDir(SavedDir));
		AtomicWrite(MetaFile(SavedDir), Out);
	}

	void FillLabels(ShanhaiSaveSlots::FSlotMeta& M, const FShanhaiCareer& C)
	{
		M.CompanyName = C.CompanyName;
		M.Money = C.Money; M.Level = C.Level; M.Brand = C.Brand;
		M.GameMinutes = C.GameMinutes; M.PlayMillis = C.PlayMillis;
		M.BrandName = ShanhaiCareer::BrandName(C.Brand);
		M.GameTimeLabel = ShanhaiCompany::GameTimeLabel(C);
		M.PlayLabel = ShanhaiSaveSlots::FormatPlay(C.PlayMillis, C.GameMinutes);
		M.bLegacy = C.GameMinutes <= 420 && C.Ledger.Num() <= 1 && C.TractorUnits.Num() <= 1;
	}

	ShanhaiSaveSlots::FSlotMeta BuildMeta(const FString& SavedDir, int32 Slot, int64 SavedAt)
	{
		ShanhaiSaveSlots::FSlotMeta M;
		M.Slot = Slot;
		M.SavedAtUtc = SavedAt;
		const FString File = ShanhaiSaveSlots::SlotFile(SavedDir, Slot);
		if (!IFileManager::Get().FileExists(*File))
		{
			M.CompanyName = TEXT("空存档位");
			M.StatusLabel = TEXT("空");
			M.NoteLabel = TEXT("新建公司");
			return M;
		}
		M.bExists = true;
		FString Raw;
		if (!FFileHelper::LoadFileToString(Raw, *File))
		{
			M.bCorrupt = true; M.StatusLabel = TEXT("无法读取"); M.NoteLabel = TEXT("文件读取失败"); M.CompanyName = FString::Printf(TEXT("存档 %d"), Slot);
			return M;
		}
		FShanhaiCareer C;
		FString Why;
		if (!ShanhaiCareer::ParseJson(Raw, C, &Why))
		{
			M.bCorrupt = true; M.StatusLabel = TEXT("已损坏"); M.NoteLabel = TEXT("可从备份恢复"); M.CompanyName = FString::Printf(TEXT("存档 %d"), Slot);
			return M;
		}
		FillLabels(M, C);
		M.StatusLabel = TEXT("可读取");
		M.NoteLabel = M.bLegacy ? TEXT("旧档升级") : TEXT("");
		M.SavedAtLabel = SavedAt > 0 ? ShanhaiSaveSlots::FormatSavedAt(SavedAt) : TEXT("—");
		M.BackupCount = 0; M.bHasBackup = false;
		for (int32 i = 1; i <= ShanhaiSaveSlots::NumBackups; ++i)
		{
			if (IFileManager::Get().FileExists(*ShanhaiSaveSlots::BackupFile(SavedDir, Slot, i))) { M.BackupCount++; M.bHasBackup = true; }
		}
		return M;
	}
}

namespace ShanhaiSaveSlots
{
	FString SlotsDir(const FString& SavedDir) { return SavedDir / TEXT("shanhai_slots"); }
	FString SlotFile(const FString& SavedDir, int32 Slot) { return SlotsDir(SavedDir) / FString::Printf(TEXT("slot%d.json"), FMath::Clamp(Slot, 1, NumSlots)); }
	FString BackupFile(const FString& SavedDir, int32 Slot, int32 BackupIndex) { return SlotsDir(SavedDir) / FString::Printf(TEXT("slot%d.bak%d.json"), FMath::Clamp(Slot, 1, NumSlots), FMath::Clamp(BackupIndex, 1, NumBackups)); }
	FString LegacyArchiveFile(const FString& SavedDir, int32 Ver) { return SavedDir / FString::Printf(TEXT("shanhai_career_v%d_archive.json"), Ver); }

	FString FormatSavedAt(int64 Utc)
	{
		if (Utc <= 0) return TEXT("—");
		const FDateTime U = FDateTime::FromUnixTimestamp(Utc);
		const FTimespan Off = FDateTime::Now() - FDateTime::UtcNow();
		const FDateTime L = U + Off;
		return FString::Printf(TEXT("%02d月%02d日 %02d:%02d"), L.GetMonth(), L.GetDay(), L.GetHour(), L.GetMinute());
	}

	FString FormatPlay(int64 PlayMillis, int64 GameMinutes)
	{
		const int64 Sec = PlayMillis / 1000;
		if (Sec <= 0)
		{
			// fall back to the game clock (from 07:00 day 1) when play time is unavailable
			const int64 M = FMath::Max<int64>(0, GameMinutes);
			return FString::Printf(TEXT("%lld 小时 %lld 分"), M / 60, M % 60);
		}
		return FString::Printf(TEXT("%lld 小时 %lld 分"), Sec / 3600, (Sec % 3600) / 60);
	}

	bool Initialize(const FString& SavedDir)
	{
		EnsureDir(SlotsDir(SavedDir));
		bool bImported = false;
		const FString Slot1 = SlotFile(SavedDir, 1);
		const FString Legacy = LegacyCareerFile(SavedDir);
		if (!IFileManager::Get().FileExists(*Slot1) && IFileManager::Get().FileExists(*Legacy))
		{
			FString Raw;
			if (FFileHelper::LoadFileToString(Raw, *Legacy))
			{
				const int32 Ver = ShanhaiCareer::VersionOfRaw(Raw);
				if (Ver == 4 || Ver == 5)
				{
					FShanhaiCareer C;
					FString Why;
					if (ShanhaiCareer::ParseJson(Raw, C, &Why))
					{
						// keep the original bytes as an archive; then write the upgraded v5 slot 1
						const FString Archive = LegacyArchiveFile(SavedDir, Ver);
						AtomicWrite(Archive, Raw);
						FString Msg;
						if (SaveSlot(SavedDir, 1, C, &Msg))
						{
							bImported = true;
							UE_LOG(LogTemp, Display, TEXT("[SaveSlots] legacy v%d save imported into slot 1 (%s); raw archived -> %s"), Ver, *Msg, *Archive);
						}
						else
						{
							UE_LOG(LogTemp, Error, TEXT("[SaveSlots] legacy v%d save import FAILED: %s"), Ver, *Msg);
						}
					}
					else
					{
						const FString Corrupt = Legacy + TEXT(".corrupt");
						FFileHelper::SaveStringToFile(Raw, *Corrupt, SlotEnc);
						UE_LOG(LogTemp, Warning, TEXT("[SaveSlots] legacy v%d save unreadable (%s); preserved -> %s"), Ver, *Why, *Corrupt);
					}
				}
				else if (Ver >= 1 && Ver <= 3)
				{
					const FString Dest = SavedDir / FString::Printf(TEXT("shanhai_career_legacy_v%d.json"), Ver);
					AtomicWrite(Dest, Raw);
					UE_LOG(LogTemp, Display, TEXT("[SaveSlots] legacy v%d save archived -> %s (not migrated; M5 requires v4)"), Ver, *Dest);
				}
				else
				{
					const FString Corrupt = Legacy + TEXT(".corrupt");
					FFileHelper::SaveStringToFile(Raw, *Corrupt, SlotEnc);
					UE_LOG(LogTemp, Warning, TEXT("[SaveSlots] legacy save is not valid JSON; preserved -> %s"), *Corrupt);
				}
			}
		}
		// make sure slots.json exists
		TMap<int32, int64> SavedAt; int32 Last = 0;
		if (!ReadMetaJson(SavedDir, SavedAt, Last))
		{
			Last = IFileManager::Get().FileExists(*Slot1) ? 1 : 0;
			WriteMetaJson(SavedDir, Last);
		}
		else if (Last <= 0 && IFileManager::Get().FileExists(*Slot1))
		{
			WriteMetaJson(SavedDir, 1);
		}
		return bImported;
	}

	TArray<FSlotMeta> ListSlots(const FString& SavedDir)
	{
		TMap<int32, int64> SavedAt; int32 Last = 0;
		ReadMetaJson(SavedDir, SavedAt, Last);
		TArray<FSlotMeta> Out;
		for (int32 Slot = 1; Slot <= NumSlots; ++Slot)
		{
			const FString File = SlotFile(SavedDir, Slot);
			int64 T = 0;
			if (SavedAt.Contains(Slot)) T = SavedAt.FindRef(Slot);
			else if (IFileManager::Get().FileExists(*File)) T = FileTime(File).ToUnixTimestamp();
			Out.Add(BuildMeta(SavedDir, Slot, T));
		}
		return Out;
	}

	FSlotMeta GetSlot(const FString& SavedDir, int32 Slot)
	{
		const int32 S = FMath::Clamp(Slot, 1, NumSlots);
		TMap<int32, int64> SavedAt; int32 Last = 0;
		ReadMetaJson(SavedDir, SavedAt, Last);
		const FString File = SlotFile(SavedDir, S);
		int64 T = 0;
		if (SavedAt.Contains(S)) T = SavedAt.FindRef(S);
		else if (IFileManager::Get().FileExists(*File)) T = FileTime(File).ToUnixTimestamp();
		return BuildMeta(SavedDir, S, T);
	}

	int32 LastUsedSlot(const FString& SavedDir)
	{
		TMap<int32, int64> SavedAt; int32 Last = 0;
		ReadMetaJson(SavedDir, SavedAt, Last);
		if (Last >= 1 && Last <= NumSlots && IFileManager::Get().FileExists(*SlotFile(SavedDir, Last))) return Last;
		for (int32 Slot = 1; Slot <= NumSlots; ++Slot) if (IFileManager::Get().FileExists(*SlotFile(SavedDir, Slot))) return Slot;
		return 0;
	}

	void SetLastUsedSlot(const FString& SavedDir, int32 Slot)
	{
		TMap<int32, int64> SavedAt; int32 Last = 0;
		ReadMetaJson(SavedDir, SavedAt, Last);
		WriteMetaJson(SavedDir, FMath::Clamp(Slot, 0, NumSlots), &SavedAt);
	}

	bool SaveSlot(const FString& SavedDir, int32 Slot, const FShanhaiCareer& C, FString* OutMsg)
	{
		if (Slot < 1 || Slot > NumSlots) { if (OutMsg) *OutMsg = TEXT("无效存档槽"); return false; }
		EnsureDir(SlotsDir(SavedDir));
		FShanhaiCareer Copy = C;
		Copy.Version = 5;
		const FString Raw = ShanhaiCareer::ToJson(Copy);
		{
			FShanhaiCareer Check; FString Why;
			if (!ShanhaiCareer::ParseJson(Raw, Check, &Why)) { if (OutMsg) *OutMsg = FString::Printf(TEXT("存档校验失败：%s"), *Why); UE_LOG(LogTemp, Error, TEXT("[SaveSlots] SaveSlot %d validation failed: %s"), Slot, *Why); return false; }
		}
		const FString File = SlotFile(SavedDir, Slot);
		// 1) rotate valid previous main -> bak1 (bak1 -> bak2 -> bak3)
		FString PrevRaw;
		if (FFileHelper::LoadFileToString(PrevRaw, *File))
		{
			FShanhaiCareer Prev; FString Why;
			if (ShanhaiCareer::ParseJson(PrevRaw, Prev, &Why))
			{
				IFileManager::Get().Delete(*BackupFile(SavedDir, Slot, 3), false, true, true);
				IFileManager::Get().Move(*BackupFile(SavedDir, Slot, 3), *BackupFile(SavedDir, Slot, 2), true, true);
				IFileManager::Get().Move(*BackupFile(SavedDir, Slot, 2), *BackupFile(SavedDir, Slot, 1), true, true);
				AtomicWrite(BackupFile(SavedDir, Slot, 1), PrevRaw);
			}
		}
		// 2) write the new main atomically
		if (!AtomicWrite(File, Raw))
		{
			if (OutMsg) *OutMsg = TEXT("存档写入失败（磁盘/权限）");
			UE_LOG(LogTemp, Error, TEXT("[SaveSlots] SaveSlot %d write failed: %s"), Slot, *File);
			return false;
		}
		// 3) slot 1 mirrors the legacy shanhai_career.json (v5) so old tools/scripts keep working
		if (Slot == 1)
		{
			if (!ShanhaiCareer::Save(SavedDir, Copy))
			{
				UE_LOG(LogTemp, Warning, TEXT("[SaveSlots] slot 1 legacy mirror write failed (slot itself is saved)"));
			}
		}
		// 4) meta
		TMap<int32, int64> SavedAt; int32 Last = 0;
		ReadMetaJson(SavedDir, SavedAt, Last);
		SavedAt.Add(Slot, FDateTime::UtcNow().ToUnixTimestamp());
		WriteMetaJson(SavedDir, Slot, &SavedAt);
		if (OutMsg) *OutMsg = FString::Printf(TEXT("已保存到存档 %d"), Slot);
		UE_LOG(LogTemp, Display, TEXT("[SaveSlots] SaveSlot %d ok (%d chars, %s, money=%d)"), Slot, Raw.Len(), *C.CompanyName, C.Money);
		return true;
	}

	bool SaveSlotAs(const FString& SavedDir, int32 Slot, const FShanhaiCareer& C, FString* OutMsg)
	{
		if (Slot < 1 || Slot > NumSlots) { if (OutMsg) *OutMsg = TEXT("无效存档槽"); return false; }
		if (IFileManager::Get().FileExists(*SlotFile(SavedDir, Slot))) { if (OutMsg) *OutMsg = TEXT("目标槽已有存档，请选择空槽或直接覆盖保存"); return false; }
		return SaveSlot(SavedDir, Slot, C, OutMsg);
	}

	bool LoadSlot(const FString& SavedDir, int32 Slot, FShanhaiCareer& Out, FString* OutMsg)
	{
		if (Slot < 1 || Slot > NumSlots) { if (OutMsg) *OutMsg = TEXT("无效存档槽"); return false; }
		const FString File = SlotFile(SavedDir, Slot);
		FString Raw;
		if (FFileHelper::LoadFileToString(Raw, *File))
		{
			FShanhaiCareer C; FString Why;
			if (ShanhaiCareer::ParseJson(Raw, C, &Why))
			{
				Out = C;
				if (OutMsg) *OutMsg = FString::Printf(TEXT("已读取存档 %d · %s"), Slot, *C.CompanyName);
				return true;
			}
			// corrupt main: preserve bytes, then fall back to the rolling backups
			const FString Corrupt = SlotsDir(SavedDir) / FString::Printf(TEXT("slot%d.corrupt.json"), Slot);
			AtomicWrite(Corrupt, Raw);
			UE_LOG(LogTemp, Warning, TEXT("[SaveSlots] slot %d main corrupt (%s); preserved -> %s; trying backups"), Slot, *Why, *Corrupt);
		}
		for (int32 i = 1; i <= NumBackups; ++i)
		{
			FString BRaw;
			if (!FFileHelper::LoadFileToString(BRaw, *BackupFile(SavedDir, Slot, i))) continue;
			FShanhaiCareer C; FString Why;
			if (!ShanhaiCareer::ParseJson(BRaw, C, &Why)) continue;
			AtomicWrite(File, BRaw);
			Out = C;
			if (OutMsg) *OutMsg = FString::Printf(TEXT("主存档损坏，已从备份 %d 恢复 · %s"), i, *C.CompanyName);
			TMap<int32, int64> SavedAt; int32 Last = 0;
			ReadMetaJson(SavedDir, SavedAt, Last);
			SavedAt.Add(Slot, FDateTime::UtcNow().ToUnixTimestamp());
			WriteMetaJson(SavedDir, Slot, &SavedAt);
			UE_LOG(LogTemp, Display, TEXT("[SaveSlots] slot %d restored from backup %d (%s)"), Slot, i, *C.CompanyName);
			return true;
		}
		if (OutMsg) *OutMsg = FString::Printf(TEXT("存档 %d 无法读取（无可用备份）"), Slot);
		return false;
	}

	bool DeleteSlot(const FString& SavedDir, int32 Slot, FString* OutMsg)
	{
		if (Slot < 1 || Slot > NumSlots) { if (OutMsg) *OutMsg = TEXT("无效存档槽"); return false; }
		const FString File = SlotFile(SavedDir, Slot);
		if (!IFileManager::Get().FileExists(*File)) { if (OutMsg) *OutMsg = TEXT("该槽没有存档"); return false; }
		IFileManager::Get().Delete(*File, false, true, true);
		for (int32 i = 1; i <= NumBackups; ++i) IFileManager::Get().Delete(*BackupFile(SavedDir, Slot, i), false, true, true);
		IFileManager::Get().Delete(*(SlotsDir(SavedDir) / FString::Printf(TEXT("slot%d.corrupt.json"), Slot)), false, true, true);
		TMap<int32, int64> SavedAt; int32 Last = 0;
		ReadMetaJson(SavedDir, SavedAt, Last);
		SavedAt.Remove(Slot);
		int32 NewLast = Last;
		if (Last == Slot)
		{
			NewLast = 0;
			for (int32 s = 1; s <= NumSlots; ++s) if (IFileManager::Get().FileExists(*SlotFile(SavedDir, s))) { NewLast = s; break; }
		}
		WriteMetaJson(SavedDir, NewLast, &SavedAt);
		if (OutMsg) *OutMsg = FString::Printf(TEXT("已删除存档 %d"), Slot);
		UE_LOG(LogTemp, Display, TEXT("[SaveSlots] DeleteSlot %d ok"), Slot);
		return true;
	}

	bool RenameSlot(const FString& SavedDir, int32 Slot, const FString& NewName, FString* OutMsg)
	{
		FString Why;
		if (!ShanhaiCompany::ValidateCompanyName(NewName, &Why)) { if (OutMsg) *OutMsg = Why; return false; }
		FShanhaiCareer C;
		if (!LoadSlot(SavedDir, Slot, C, nullptr)) { if (OutMsg) *OutMsg = TEXT("该槽没有可读存档"); return false; }
		C.CompanyName = NewName.TrimStartAndEnd();
		return SaveSlot(SavedDir, Slot, C, OutMsg);
	}

	TArray<FBackupInfo> ListBackups(const FString& SavedDir, int32 Slot)
	{
		TArray<FBackupInfo> Out;
		for (int32 i = 1; i <= NumBackups; ++i)
		{
			const FString File = BackupFile(SavedDir, Slot, i);
			if (!IFileManager::Get().FileExists(*File)) continue;
			FBackupInfo B;
			B.Index = i;
			B.SavedAtUtc = FileTime(File).ToUnixTimestamp();
			B.Bytes = IFileManager::Get().FileSize(*File);
			FString Raw;
			if (FFileHelper::LoadFileToString(Raw, *File))
			{
				FShanhaiCareer C;
				if (ShanhaiCareer::ParseJson(Raw, C, nullptr))
				{
					B.CompanyName = C.CompanyName; B.Money = C.Money; B.Level = C.Level;
					B.Label = FString::Printf(TEXT("备份 %d · %s · %s · Lv.%d · ¥%d"), i, *FormatSavedAt(B.SavedAtUtc), *C.CompanyName, C.Level, C.Money);
				}
				else B.Label = FString::Printf(TEXT("备份 %d · %s · 已损坏"), i, *FormatSavedAt(B.SavedAtUtc));
			}
			else B.Label = FString::Printf(TEXT("备份 %d · %s · 无法读取"), i, *FormatSavedAt(B.SavedAtUtc));
			Out.Add(B);
		}
		return Out;
	}

	bool RestoreBackup(const FString& SavedDir, int32 Slot, int32 BackupIndex, FShanhaiCareer* Out, FString* OutMsg)
	{
		if (BackupIndex < 1 || BackupIndex > NumBackups) { if (OutMsg) *OutMsg = TEXT("无效备份编号"); return false; }
		FString Raw;
		if (!FFileHelper::LoadFileToString(Raw, *BackupFile(SavedDir, Slot, BackupIndex))) { if (OutMsg) *OutMsg = TEXT("该备份不存在"); return false; }
		FShanhaiCareer C; FString Why;
		if (!ShanhaiCareer::ParseJson(Raw, C, &Why)) { if (OutMsg) *OutMsg = FString::Printf(TEXT("备份损坏，无法恢复：%s"), *Why); return false; }
		// rotate the current main into the backup chain first (so the pre-restore state stays recoverable)
		FString CurRaw;
		if (FFileHelper::LoadFileToString(CurRaw, *SlotFile(SavedDir, Slot)))
		{
			FShanhaiCareer Cur;
			if (ShanhaiCareer::ParseJson(CurRaw, Cur, nullptr))
			{
				IFileManager::Get().Delete(*BackupFile(SavedDir, Slot, 3), false, true, true);
				IFileManager::Get().Move(*BackupFile(SavedDir, Slot, 3), *BackupFile(SavedDir, Slot, 2), true, true);
				IFileManager::Get().Move(*BackupFile(SavedDir, Slot, 2), *BackupFile(SavedDir, Slot, 1), true, true);
				AtomicWrite(BackupFile(SavedDir, Slot, 1), CurRaw);
			}
		}
		if (!AtomicWrite(SlotFile(SavedDir, Slot), Raw)) { if (OutMsg) *OutMsg = TEXT("恢复写入失败"); return false; }
		if (Slot == 1) ShanhaiCareer::Save(SavedDir, C);
		TMap<int32, int64> SavedAt; int32 Last = 0;
		ReadMetaJson(SavedDir, SavedAt, Last);
		SavedAt.Add(Slot, FDateTime::UtcNow().ToUnixTimestamp());
		WriteMetaJson(SavedDir, Slot, &SavedAt);
		if (Out) *Out = C;
		if (OutMsg) *OutMsg = FString::Printf(TEXT("已从备份 %d 恢复 · %s"), BackupIndex, *C.CompanyName);
		UE_LOG(LogTemp, Display, TEXT("[SaveSlots] slot %d restored backup %d -> main (%s)"), Slot, BackupIndex, *C.CompanyName);
		return true;
	}

	FGlobalSettings LoadGlobalSettings(const FString& SavedDir)
	{
		FGlobalSettings S;
		FString Raw;
		if (!FFileHelper::LoadFileToString(Raw, *(SavedDir / TEXT("shanhai_settings.json")))) return S;
		TSharedPtr<FJsonObject> O;
		if (!FJsonSerializer::Deserialize(TJsonReaderFactory<TCHAR>::Create(Raw), O) || !O.IsValid()) return S;
		double V = 0.0;
		if (O->TryGetNumberField(TEXT("quality"), V)) S.Quality = FMath::Clamp((int32)FMath::RoundToInt(V), 0, 2);
		if (O->TryGetNumberField(TEXT("volume"), V)) S.Volume = FMath::Clamp((int32)FMath::RoundToInt(V), 0, 100);
		if (O->TryGetNumberField(TEXT("onboarding"), V)) S.Onboarding = FMath::Clamp((int32)FMath::RoundToInt(V), 0, 1);
		return S;
	}

	bool SaveGlobalSettings(const FString& SavedDir, int32 Quality, int32 Volume, int32 Onboarding)
	{
		TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
		O->SetNumberField(TEXT("version"), 1);
		O->SetNumberField(TEXT("quality"), FMath::Clamp(Quality, 0, 2));
		O->SetNumberField(TEXT("volume"), FMath::Clamp(Volume, 0, 100));
		O->SetNumberField(TEXT("onboarding"), FMath::Clamp(Onboarding, 0, 1));
		FString Out;
		{ TSharedRef<TJsonWriter<>> W = TJsonWriterFactory<>::Create(&Out); FJsonSerializer::Serialize(O, W); }
		return AtomicWrite(SavedDir / TEXT("shanhai_settings.json"), Out);
	}

	void StoreGlobalSettingsFrom(const FString& SavedDir, const FShanhaiCareer& C)
	{
		FGlobalSettings S = LoadGlobalSettings(SavedDir);
		SaveGlobalSettings(SavedDir, C.Quality, C.Volume, C.Onboarding >= 1 ? 1 : S.Onboarding);
	}

	void ApplyGlobalSettings(const FString& SavedDir, FShanhaiCareer& C)
	{
		FString Raw;
		if (!FFileHelper::LoadFileToString(Raw, *(SavedDir / TEXT("shanhai_settings.json")))) return; // first run: keep defaults
		const FGlobalSettings S = LoadGlobalSettings(SavedDir);
		C.Quality = S.Quality;
		C.Volume = S.Volume;
		if (S.Onboarding >= 1) C.Onboarding = 1;
	}
}
