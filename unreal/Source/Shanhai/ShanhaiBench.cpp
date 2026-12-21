// Copyright (c) 2026 Shanhai Between. All Rights Reserved.
// M4.1 performance benchmark helper: frame-time statistics, UE 5.9 quality presets, CSV report.
//
// This file is intentionally self-contained: it only uses engine/core headers and does not
// include ShanhaiGameMode.h. UBT picks up every .cpp under the module directory automatically,
// so Shanhai.Build.cs needs no change.

#include "ShanhaiBench.h"

#include "Engine/Engine.h"
#include "Engine/World.h"
#include "HAL/FileManager.h"
#include "HAL/PlatformTime.h"
#include "Misc/DateTime.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

namespace ShanhaiBenchPrivate
{
	// A single measured frame interval longer than this is treated as an external suspend
	// (minimised / backgrounded window, debugger break, machine sleep) and dropped from the stats.
	constexpr double kMaxSampledFrameSeconds = 5.0;
	// Intervals above this are still kept (they are real hitches) but also logged as a warning.
	constexpr double kLongFrameWarningSeconds = 1.0;

	// One row per benchmark preset (index 0 High / 1 Medium / 2 Low).
	struct FPresetSpec
	{
		int32 GroupLevel;          // engine scalability group level: 2 = High, 1 = Medium, 0 = Low (UE 5.9)
		int32 ScreenPercentage;    // r.ScreenPercentage (internal render resolution; output stays 1920x1080)
		int32 MaxCSMResolution;    // r.Shadow.MaxCSMResolution
		int32 MaxCascades;         // r.Shadow.CSM.MaxCascades (UE 5.9 [ShadowQuality@2/1/0] = 4 / 1 / 1)
		double ShadowDistanceScale; // r.Shadow.DistanceScale (UE 5.9 [ShadowQuality@2/1/0] = 0.85 / 0.70 / 0.60)
	};

	// High / Medium / Low use the stock UE 5.9 scalability levels 2 / 1 / 0 for the quality groups.
	// Notes verified against UE 5.9 BaseScalability.ini:
	//   * [ShadowQuality@2] stock = 4 CSM cascades / MaxCSMResolution 2048 / MaxResolution 1024 / DistanceScale 0.85;
	//     [ShadowQuality@1] = 1 cascade, 1024, 0.70; [ShadowQuality@0] = shadows off, 512, 0.60.
	//     M4.2 A/B: with stock @2 shadow values highway/High measured 39.1 avg / 22.7 1% low / p99 43.81 ms;
	//     rebalancing High to 2 cascades / 1024 / 0.70 (still at screen 100% and sg level 2) gave 91.1 / 80.4 / 12.28 ms.
	//     The engine default for a fresh profile is Epic (level 3): 10 cascades / MaxResolution 2048 / DistanceScale 1.0.
	//     So "High" is deliberately lighter than the implicit engine default.
	//   * [PostProcessQuality@2/1/0] reduces bloom screen percentage (50 / 35.36 / 25), SSAO and DoF quality.
	//   * [GlobalIlluminationQuality] only drives AO quality + SkylightIntensityMultiplier here because Lumen is off.
	//   * [EffectsQuality@0] disables volumetric clouds and SSGI quality (the project has no cloud actor).
	//   * [AntiAliasingQuality@2/1/0] changes TSR history/update cvars (unused while r.AntiAliasingMethod=2 = TAA)
	//     and TAA quality: 1 / 1 / 0. The project baseline is pinned to TAA so all tiers are comparable.
	//   * [FoliageQuality@*] is an empty section in UE 5.9 (no console variables are applied); it is set for
	//     consistency but is expected to have no effect on this project. Same for [ShadingQuality@*] except
	//     hair-strand / anisotropic-material cvars. ReflectionQuality has little effect because
	//     r.ReflectionMethod=0 (no SSR / Lumen reflections).
	const FPresetSpec GPresetSpecs[] = {
		{ 2, 100, 1024, 2, 0.70 }, // 0: High (M4.2 rebalance: 2 cascades / 1024 CSM / 0.70 distance; screen 100%)
		{ 1,  80, 1024, 1, 0.70 }, // 1: Medium
		{ 0,  67,  512, 1, 0.60 }, // 2: Low
	};
	static_assert(UE_ARRAY_COUNT(GPresetSpecs) == 3, "ShanhaiBench expects exactly three quality presets (High/Medium/Low)");

	// Scalability group console variables that are valid in UE 5.9 (registered in Scalability.cpp).
	// Each exec applies the matching [<Group>@level] section from BaseScalability.ini. ResolutionQuality
	// is handled separately because its value is a percentage, not a 0..4 level.
	const TCHAR* const GGroupCvars[] = {
		TEXT("sg.AntiAliasingQuality"),
		TEXT("sg.ShadowQuality"),
		TEXT("sg.GlobalIlluminationQuality"),
		TEXT("sg.ReflectionQuality"),
		TEXT("sg.PostProcessQuality"),
		TEXT("sg.TextureQuality"),
		TEXT("sg.EffectsQuality"),
		TEXT("sg.FoliageQuality"),
		TEXT("sg.ShadingQuality"),
		TEXT("sg.ViewDistanceQuality"),
	};
	static_assert(UE_ARRAY_COUNT(GGroupCvars) == 10, "ShanhaiBench expects ten scalability groups");

	// Nearest-rank percentile over an ascending-sorted array: ceil(P% * N)-th smallest value (1-based).
	double PercentileNearestRank(const TArray<double>& Sorted, double Percentile)
	{
		const int32 N = Sorted.Num();
		if (N <= 0)
		{
			return 0.0;
		}
		const int32 Rank = FMath::Clamp(FMath::CeilToInt((float)((Percentile * 0.01) * (double)N)), 1, N);
		return Sorted[Rank - 1];
	}

	FString CsvEscape(const FString& In)
	{
		FString Out = In;
		Out.ReplaceInline(TEXT("\""), TEXT("\"\""));
		return Out;
	}
}

// =====================================================================================================================
//  QUALITY PRESETS
// =====================================================================================================================

int32 FShanhaiBench::ClampPreset(int32 Preset)
{
	return FMath::Clamp(Preset, (int32)EShanhaiBenchPreset::High, (int32)EShanhaiBenchPreset::Low);
}

FString FShanhaiBench::PresetName(int32 Preset)
{
	switch (ClampPreset(Preset))
	{
	case (int32)EShanhaiBenchPreset::High: return TEXT("High");
	case (int32)EShanhaiBenchPreset::Medium: return TEXT("Medium");
	default: return TEXT("Low");
	}
}

FString FShanhaiBench::PresetConfigSummary(int32 Preset)
{
	const int32 P = ClampPreset(Preset);
	const ShanhaiBenchPrivate::FPresetSpec& Spec = ShanhaiBenchPrivate::GPresetSpecs[P];
	return FString::Printf(
		TEXT("sgLevel=%d screenPct=%d csmRes=%d csmCascades=%d shadowDistScale=%.2f aa=TAA(2)"),
		Spec.GroupLevel, Spec.ScreenPercentage, Spec.MaxCSMResolution, Spec.MaxCascades, Spec.ShadowDistanceScale);
}

bool FShanhaiBench::ApplyPreset(UWorld* World, int32 Preset)
{
	const int32 P = ClampPreset(Preset);
	if (!GEngine || !World)
	{
		UE_LOG(LogTemp, Warning, TEXT("[Shanhai][Bench] ApplyPreset(%s) skipped: GEngine or World is null"), *PresetName(P));
		return false;
	}

	const ShanhaiBenchPrivate::FPresetSpec& Spec = ShanhaiBenchPrivate::GPresetSpecs[P];
	TArray<FString> Rejected;
	auto RunConsole = [World, &Rejected](const FString& Command)
	{
		if (!GEngine->Exec(World, *Command))
		{
			Rejected.Add(Command);
		}
	};

	// 1) Scalability groups first: each sg.* exec triggers [<Group>@level] from BaseScalability.ini at
	//    ECVF_SetByScalability priority. This is the official UE 5.9 way to switch quality tiers.
	RunConsole(FString::Printf(TEXT("sg.ResolutionQuality %d"), Spec.ScreenPercentage));
	for (const TCHAR* Cvar : ShanhaiBenchPrivate::GGroupCvars)
	{
		RunConsole(FString::Printf(TEXT("%s %d"), Cvar, Spec.GroupLevel));
	}

	// 2) Explicit limits, executed last so they win over the group defaults (console priority > scalability):
	//    - r.ScreenPercentage: primary render resolution; 1080p stays the output, Medium/Low render 80%/67%.
	//    - r.Shadow.MaxCSMResolution / r.Shadow.CSM.MaxCascades / r.Shadow.DistanceScale: the three biggest
	//      shadow cost levers. They mirror the UE 5.9 [ShadowQuality@2/1/0] values and also defend the
	//      benchmark against stale console overrides left by an earlier run / user config.
	//    - r.AntiAliasingMethod 2: pin the project's shipped AA (UE 5.9: 2 = TAA; 4 = TSR; 1 = FXAA; 0 = off).
	//      TSR cvars in the AA quality group are inert while TAA is selected. If M4.2 switches the project to
	//      TSR, change DefaultEngine.ini and this pin together, then re-run the benchmark.
	RunConsole(FString::Printf(TEXT("r.ScreenPercentage %d"), Spec.ScreenPercentage));
	RunConsole(FString::Printf(TEXT("r.Shadow.MaxCSMResolution %d"), Spec.MaxCSMResolution));
	RunConsole(FString::Printf(TEXT("r.Shadow.CSM.MaxCascades %d"), Spec.MaxCascades));
	RunConsole(FString::Printf(TEXT("r.Shadow.DistanceScale %.2f"), Spec.ShadowDistanceScale));
	RunConsole(TEXT("r.AntiAliasingMethod 2"));

	if (Rejected.Num() > 0)
	{
		UE_LOG(LogTemp, Warning, TEXT("[Shanhai][Bench] PRESET %s(%d) partially applied: %d console command(s) were rejected (first: '%s')"),
			*PresetName(P), P, Rejected.Num(), *Rejected[0]);
		return false;
	}

	UE_LOG(LogTemp, Display, TEXT("[Shanhai][Bench] PRESET name=%s index=%d %s"),
		*PresetName(P), P, *PresetConfigSummary(P));
	return true;
}

bool FShanhaiBench::RestoreDefaults(UWorld* World)
{
	// The project's default benchmark tier is High (Preset 0). This resets the cvars owned by
	// FShanhaiBench, not arbitrary user settings that may have existed before the first ApplyPreset().
	return ApplyPreset(World, (int32)EShanhaiBenchPreset::High);
}

// =====================================================================================================================
//  SAMPLING WINDOW
// =====================================================================================================================

double FShanhaiBench::NowSeconds()
{
	return FPlatformTime::Seconds();
}

void FShanhaiBench::Begin(const FString& InLabel, const FString& InPresetName)
{
	if (bActive)
	{
		UE_LOG(LogTemp, Warning, TEXT("[Shanhai][Bench] Begin(%s) called while window '%s' was still active - discarding the unfinished window"),
			*InLabel, *Label);
	}

	Label = InLabel;
	PresetLabel = InPresetName;
	FrameMs.Reset();
	// 25 s at 300 fps is 7,500 samples; reserve up front so Sample() does not reallocate mid-run.
	FrameMs.Reserve(8192);
	SkippedLongFrames = 0;
	Summary = FShanhaiBenchStats();
	bActive = true;
	bHasPrev = false;
	StartTime = FPlatformTime::Seconds();
	PrevTime = StartTime;
	EndTime = StartTime;

	UE_LOG(LogTemp, Display, TEXT("[Shanhai][Bench] BEGIN label=%s preset=%s"), *Label, *PresetLabel);
}

void FShanhaiBench::Sample()
{
	if (!bActive)
	{
		return;
	}

	const double Now = FPlatformTime::Seconds();
	if (!bHasPrev)
	{
		// First call after Begin(): only latch the previous-frame clock; the first frame is ignored.
		PrevTime = Now;
		bHasPrev = true;
		return;
	}

	const double DeltaSeconds = Now - PrevTime;
	PrevTime = Now;
	if (!(DeltaSeconds > 0.0))
	{
		// Zero / negative (clock moved backwards) / NaN: not a usable frame interval.
		return;
	}

	if (DeltaSeconds > ShanhaiBenchPrivate::kMaxSampledFrameSeconds)
	{
		++SkippedLongFrames;
		UE_LOG(LogTemp, Warning, TEXT("[Shanhai][Bench] skipped one %.2f s frame interval (>5 s: window suspended/backgrounded or debugger break); stats exclude it"),
			DeltaSeconds);
		return;
	}

	const double FrameMsValue = DeltaSeconds * 1000.0;
	FrameMs.Add(FrameMsValue);

	if (DeltaSeconds > ShanhaiBenchPrivate::kLongFrameWarningSeconds)
	{
		// Real hitch: keep it in the stats (it must hurt the 1% low / p99) but leave a trace in the log.
		UE_LOG(LogTemp, Warning, TEXT("[Shanhai][Bench] long frame %.1f ms kept in stats (sample #%d)"), FrameMsValue, FrameMs.Num());
	}
}

void FShanhaiBench::End()
{
	if (!bActive)
	{
		return;
	}

	bActive = false;
	EndTime = FPlatformTime::Seconds();

	FShanhaiBenchStats S;
	S.Label = Label;
	S.PresetName = PresetLabel;
	S.Frames = FrameMs.Num();
	S.SkippedLongFrames = SkippedLongFrames;

	double SumMs = 0.0;
	for (const double Ms : FrameMs)
	{
		SumMs += Ms;
	}
	S.Seconds = SumMs / 1000.0;

	if (S.Frames > 0 && S.Seconds > 1e-9)
	{
		S.AvgFrameMs = SumMs / (double)S.Frames;
		S.AvgFps = (double)S.Frames / S.Seconds;

		TArray<double> Sorted = FrameMs;
		Sorted.Sort();
		S.MinMs = Sorted[0];
		S.MaxMs = Sorted.Last();
		S.P50Ms = ShanhaiBenchPrivate::PercentileNearestRank(Sorted, 50.0);
		S.P95Ms = ShanhaiBenchPrivate::PercentileNearestRank(Sorted, 95.0);
		S.P99Ms = ShanhaiBenchPrivate::PercentileNearestRank(Sorted, 99.0);

		// 1% low: worst ceil(1% of frames) frames, averaged as FPS (equivalent to harmonic mean of
		// their FPS / frame-count weighted average frame time converted to FPS). With fewer than 100
		// frames this is simply the single worst frame.
		S.Worst1PctFrames = FMath::Clamp(FMath::CeilToInt((float)S.Frames * 0.01f - 1e-4f), 1, S.Frames);
		double WorstSumMs = 0.0;
		for (int32 Index = S.Frames - S.Worst1PctFrames; Index < S.Frames; ++Index)
		{
			WorstSumMs += Sorted[Index];
		}
		S.Worst1PctAvgMs = WorstSumMs / (double)S.Worst1PctFrames;
		S.OnePctLowFps = S.Worst1PctAvgMs > 1e-9 ? (1000.0 / S.Worst1PctAvgMs) : 0.0;
		S.bValid = true;
	}

	Summary = S;
}

double FShanhaiBench::GetElapsedSeconds() const
{
	if (bActive)
	{
		return FMath::Max(0.0, FPlatformTime::Seconds() - StartTime);
	}
	return Summary.Seconds;
}

bool FShanhaiBench::LogSummary()
{
	if (bActive)
	{
		End();
	}

	if (!Summary.bValid)
	{
		UE_LOG(LogTemp, Warning, TEXT("[Shanhai][Bench] %s | no valid frame samples (frames=%d skippedLongFrames=%d)"),
			*Summary.Label, Summary.Frames, Summary.SkippedLongFrames);
		return false;
	}

	if (Summary.SkippedLongFrames > 0)
	{
		UE_LOG(LogTemp, Warning, TEXT("[Shanhai][Bench] WARN label=%s skippedLongFrames=%d (>5 s intervals excluded; was the window minimised/backgrounded?)"),
			*Summary.Label, Summary.SkippedLongFrames);
	}

	// Keep this exact field order/format: docs/PERF_BENCH.md and its PowerShell/Python snippets grep it.
	UE_LOG(LogTemp, Display, TEXT("[Shanhai][Bench] %s | frames=%d sec=%.2f avgFps=%.1f onePctLowFps=%.1f p50=%.2fms p95=%.2fms p99=%.2fms min=%.2fms max=%.2fms"),
		*Summary.Label, Summary.Frames, Summary.Seconds, Summary.AvgFps, Summary.OnePctLowFps,
		Summary.P50Ms, Summary.P95Ms, Summary.P99Ms, Summary.MinMs, Summary.MaxMs);
	return true;
}

// =====================================================================================================================
//  CSV REPORT
// =====================================================================================================================

FString FShanhaiBench::DefaultReportDir()
{
	return FPaths::ProjectSavedDir() / TEXT("ShanhaiBench");
}

FString FShanhaiBench::ReportFilePath(const FString& Directory)
{
	const FString Dir = Directory.IsEmpty() ? DefaultReportDir() : Directory;
	return Dir / TEXT("ShanhaiBench.csv");
}

bool FShanhaiBench::WriteReport(const FString& Directory, bool bAppend)
{
	if (bActive)
	{
		End();
	}

	if (!Summary.bValid)
	{
		UE_LOG(LogTemp, Warning, TEXT("[Shanhai][Bench] WriteReport skipped: no valid summary (call Begin/Sample/End first)"));
		return false;
	}

	const FString Dir = Directory.IsEmpty() ? DefaultReportDir() : Directory;
	const FString Path = Dir / TEXT("ShanhaiBench.csv");
	IFileManager& FileManager = IFileManager::Get();

	if (!FileManager.DirectoryExists(*Dir) && !FileManager.MakeDirectory(*Dir, true))
	{
		UE_LOG(LogTemp, Warning, TEXT("[Shanhai][Bench] WriteReport failed: could not create directory %s"), *Dir);
		return false;
	}

	if (!bAppend)
	{
		FileManager.Delete(*Path, false, true, true);
	}

	const bool bNeedsHeader = !FileManager.FileExists(*Path) || FileManager.FileSize(*Path) == 0;
	FString Text;
	if (bNeedsHeader)
	{
		Text += TEXT("timestamp,label,preset,frames,seconds,avgFps,onePctLowFps,avgFrameMs,p50Ms,p95Ms,p99Ms,minMs,maxMs,worst1PctAvgMs,worst1PctFrames,skippedLongFrames\n");
	}

	const FString Timestamp = FDateTime::Now().ToString(TEXT("%Y-%m-%d %H:%M:%S"));
	Text += FString::Printf(
		TEXT("\"%s\",\"%s\",\"%s\",%d,%.3f,%.2f,%.2f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%d,%d\n"),
		*ShanhaiBenchPrivate::CsvEscape(Timestamp),
		*ShanhaiBenchPrivate::CsvEscape(Summary.Label),
		*ShanhaiBenchPrivate::CsvEscape(Summary.PresetName),
		Summary.Frames, Summary.Seconds, Summary.AvgFps, Summary.OnePctLowFps, Summary.AvgFrameMs,
		Summary.P50Ms, Summary.P95Ms, Summary.P99Ms, Summary.MinMs, Summary.MaxMs,
		Summary.Worst1PctAvgMs, Summary.Worst1PctFrames, Summary.SkippedLongFrames);

	const uint32 WriteFlags = bAppend ? (uint32)FILEWRITE_Append : 0u;
	const bool bOk = FFileHelper::SaveStringToFile(Text, *Path, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM, &FileManager, WriteFlags);
	if (bOk)
	{
		UE_LOG(LogTemp, Display, TEXT("[Shanhai][Bench] WROTE %s"), *Path);
	}
	else
	{
		UE_LOG(LogTemp, Warning, TEXT("[Shanhai][Bench] WriteReport failed: %s"), *Path);
	}
	return bOk;
}
