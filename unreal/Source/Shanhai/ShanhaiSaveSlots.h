// Copyright (c) 2026 Shanhai Between. All Rights Reserved.
// M5 本地 3 存档槽：每槽独立 JSON + 3 份滚动备份 + 原子写入；旧 v4 主档自动升级进槽 1；设置/键位全局共享。
// 文件布局（SavedDir = FPaths::ProjectSavedDir()）：
//   shanhai_slots/slot1.json .. slot3.json          槽主档（schema v5）
//   shanhai_slots/slot1.bak1.json .. .bak3.json     滚动备份（bak1 最新）
//   shanhai_slots/slots.json                        槽摘要/最近使用槽
//   shanhai_settings.json                           全局设置（画质/音量/引导；键位/座舱设置本就在全局文件）
//   shanhai_career.json                             槽 1 的兼容镜像（旧 LoadOrMigrate / 旧脚本仍可读）
#pragma once

#include "CoreMinimal.h"
#include "ShanhaiCareer.h"

namespace ShanhaiSaveSlots
{
	inline constexpr int32 NumSlots = 3;
	inline constexpr int32 NumBackups = 3;

	struct FSlotMeta
	{
		int32 Slot = 1;
		bool bExists = false;
		bool bCorrupt = false;
		bool bLegacy = false;
		bool bHasBackup = false;
		int32 BackupCount = 0;
		FString CompanyName;
		int32 Money = 0, Level = 1, Brand = 0;
		int64 GameMinutes = 0, PlayMillis = 0, SavedAtUtc = 0;
		FString SavedAtLabel, PlayLabel, GameTimeLabel, BrandName, Note;
		FString StatusLabel; // "可读取" / "空" / "已损坏" / "无法读取"
		FString NoteLabel;   // "新建公司" / "旧档升级" / "可从备份恢复" ...
	};

	struct FBackupInfo
	{
		int32 Index = 0; // 1..3 (1 = newest)
		int64 SavedAtUtc = 0;
		int64 Bytes = 0;
		FString Label;
		FString CompanyName;
		int32 Money = 0, Level = 1;
	};

	struct FOpResult
	{
		bool bOk = false;
		FString Msg;
		TArray<FString> NewAchievements;
	};

	struct FGlobalSettings
	{
		int32 Quality = 0;     // 0 High / 1 Medium / 2 Low
		int32 Volume = 70;     // 0..100
		int32 Onboarding = 0;  // 0 首次引导未看 / 1 已看
	};

	FString SlotsDir(const FString& SavedDir);
	FString SlotFile(const FString& SavedDir, int32 Slot);
	FString BackupFile(const FString& SavedDir, int32 Slot, int32 BackupIndex); // 1..3
	FString LegacyArchiveFile(const FString& SavedDir, int32 Ver);

	// Idempotent: creates the folder, migrates a legacy v4/v5 Saved/shanhai_career.json into slot 1 (v4 -> v5 upgrade;
	// raw v4 archived as shanhai_career_v4_archive.json), archives v1–v3 (never migrates), preserves corrupt bytes.
	// Returns true if a legacy save was imported into slot 1.
	bool Initialize(const FString& SavedDir);

	TArray<FSlotMeta> ListSlots(const FString& SavedDir);
	FSlotMeta GetSlot(const FString& SavedDir, int32 Slot);
	int32 LastUsedSlot(const FString& SavedDir);
	void SetLastUsedSlot(const FString& SavedDir, int32 Slot);

	// Atomic save (tmp -> replace), rotates the previous valid main into bak1 (bak1->bak2->bak3), mirrors slot 1 to
	// shanhai_career.json (v5 legacy mirror), updates slots.json. Never clobbers a good save on serialization failure.
	bool SaveSlot(const FString& SavedDir, int32 Slot, const FShanhaiCareer& C, FString* OutMsg = nullptr);
	bool SaveSlotAs(const FString& SavedDir, int32 Slot, const FShanhaiCareer& C, FString* OutMsg = nullptr); // only an empty slot
	bool LoadSlot(const FString& SavedDir, int32 Slot, FShanhaiCareer& Out, FString* OutMsg = nullptr);       // main -> bak1..3 fallback
	bool DeleteSlot(const FString& SavedDir, int32 Slot, FString* OutMsg = nullptr);
	bool RenameSlot(const FString& SavedDir, int32 Slot, const FString& NewName, FString* OutMsg = nullptr);
	TArray<FBackupInfo> ListBackups(const FString& SavedDir, int32 Slot);
	bool RestoreBackup(const FString& SavedDir, int32 Slot, int32 BackupIndex, FShanhaiCareer* Out = nullptr, FString* OutMsg = nullptr);

	// Global settings (shared by all slots; cockpit/keybind file Saved/shanhai_cockpit.txt is already global).
	FGlobalSettings LoadGlobalSettings(const FString& SavedDir);
	bool SaveGlobalSettings(const FString& SavedDir, int32 Quality, int32 Volume, int32 Onboarding = 1);
	void StoreGlobalSettingsFrom(const FString& SavedDir, const FShanhaiCareer& C);
	void ApplyGlobalSettings(const FString& SavedDir, FShanhaiCareer& C);

	FString FormatSavedAt(int64 Utc);
	FString FormatPlay(int64 PlayMillis, int64 GameMinutes);
}
