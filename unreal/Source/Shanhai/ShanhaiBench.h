// Copyright (c) 2026 Shanhai Between. All Rights Reserved.
// M4.1 performance benchmark helper for 山海之间.
//
// FShanhaiBench is a plain (non-UObject) utility. It does NOT read AShanhaiGameMode's private
// state and has no dependency on ShanhaiGameMode.h, so it can be included from the game mode
// header or reused by any other source file. It provides:
//   * a wall-clock frame-time sampling window: Begin(Label) / Sample() / End() / LogSummary()
//     -> avg FPS, 1% low FPS, p50/p95/p99/min/max frame time and a grep-friendly
//        "[Shanhai][Bench]" summary line in the log;
//   * three quality presets (0 High default / 1 Medium / 2 Low) applied through real UE 5.9
//     scalability groups (sg.*) plus a few explicit r.* renderer limits (screen percentage / CSM);
//   * an optional CSV report under Saved/ShanhaiBench/.
//
// Typical use (see docs/PERF_BENCH.md for the full protocol and Auto-script hook):
//     Bench.ApplyPreset(GetWorld(), 0);      // High (do this before the warm-up)
//     ... start the scene, wait for shader compilation, warm up 2-3 s ...
//     Bench.Begin(TEXT("highway/High/run1"), TEXT("High"));
//     // every Tick while the window is open:
//     Bench.Sample();                        // first call after Begin only latches the clock
//     ...
//     Bench.End(); Bench.LogSummary(); Bench.WriteReport();
//
// Threading: game thread only (FPlatformTime::Seconds + UE_LOG). No RHI/GPU timestamps, no
// allocation inside Sample() apart from the TArray growth of the frame-time buffer.
//
// Measurement definitions (also documented in docs/PERF_BENCH.md):
//   * A "frame" is the wall-clock interval between two consecutive Sample() calls; the first
//     Sample() after Begin() only latches the clock and is ignored.
//   * avgFps = frames / sampledSeconds (the sampled seconds are the sum of the recorded intervals).
//   * onePctLowFps = average FPS of the worst ceil(1% of frames) frames, i.e. the frame-count
//     weighted (harmonic) mean of that worst tail: worstN * 1000 / sum(worst frame ms).
//   * p50/p95/p99 use the nearest-rank definition (ceil(p * N)th smallest frame, 1-based).
//   * Intervals longer than 5 s are treated as an external suspend (minimised window, debugger
//     break) and excluded with a warning; intervals between 1 s and 5 s are kept and warned about.

#pragma once

#include "CoreMinimal.h"

class UWorld;

// Quality preset indices: 0 High (default benchmark tier) / 1 Medium / 2 Low.
enum class EShanhaiBenchPreset : int32
{
	High = 0,
	Medium = 1,
	Low = 2,
};

// One completed sampling window. All times are milliseconds, all rates are frames per second.
struct FShanhaiBenchStats
{
	bool bValid = false;
	FString Label;
	FString PresetName;
	int32 Frames = 0;
	double Seconds = 0.0;
	double AvgFps = 0.0;
	double OnePctLowFps = 0.0;
	double AvgFrameMs = 0.0;
	double P50Ms = 0.0;
	double P95Ms = 0.0;
	double P99Ms = 0.0;
	double MinMs = 0.0;
	double MaxMs = 0.0;
	double Worst1PctAvgMs = 0.0; // mean frame time of the worst ceil(1%) frames (the 1% low tail)
	int32 Worst1PctFrames = 0;
	int32 SkippedLongFrames = 0; // > 5 s external stalls excluded from the stats
};

class FShanhaiBench
{
public:
	// ------------------------------------------------------------------ sampling window
	// Start a new window. Resets any previous samples and summary. The optional preset name is
	// only recorded for the log / CSV report (Begin(Label) still works as specified).
	void Begin(const FString& Label, const FString& InPresetName = FString());

	// Record one frame. Call exactly once per rendered frame (e.g. at the end of AShanhaiGameMode::Tick)
	// while IsActive(). No-op when inactive. The first call after Begin() only remembers the clock.
	void Sample();

	// Close the window and compute the summary. Idempotent while inactive; no logging happens here.
	void End();

	// Finalise (if still active) and emit the grep-friendly summary line:
	//   [Shanhai][Bench] <label> | frames=N sec=S avgFps=A onePctLowFps=L p50=..ms p95=..ms p99=..ms min=..ms max=..ms
	// Returns false (and logs a warning) when there are no valid samples.
	bool LogSummary();

	// Append (default) or overwrite Saved/ShanhaiBench/ShanhaiBench.csv (or <Directory>/ShanhaiBench.csv).
	// Auto-finalises the window if it is still active. Returns true on success.
	bool WriteReport(const FString& Directory = FString(), bool bAppend = true);

	bool IsActive() const { return bActive; }
	bool HasSummary() const { return Summary.bValid; }
	const FString& GetLabel() const { return Label; }
	const FShanhaiBenchStats& GetSummary() const { return Summary; }
	int32 GetSampleCount() const { return FrameMs.Num(); }

	// Elapsed seconds of the window: wall clock since Begin() while active, sampled duration after End().
	// The benchmark script uses this to stop a 20-30 s sampling phase (e.g. >= 25 s).
	double GetElapsedSeconds() const;

	// ------------------------------------------------------------------ helpers
	static double NowSeconds(); // FPlatformTime::Seconds() without forcing callers to include HAL/PlatformTime.h
	static int32 ClampPreset(int32 Preset);
	static FString PresetName(int32 Preset);                    // "High" / "Medium" / "Low"
	static FString PresetConfigSummary(int32 Preset);           // one-line config summary for logs / docs
	static FString DefaultReportDir();                          // <ProjectSavedDir>/ShanhaiBench
	static FString ReportFilePath(const FString& Directory = FString()); // <dir>/ShanhaiBench.csv

	// ------------------------------------------------------------------ quality presets
	// Apply preset 0 High (default) / 1 Medium / 2 Low on the given world via GEngine->Exec.
	// Returns false (with a warning) when GEngine/World is null or a console command was rejected.
	//
	// High/Medium/Low = stock UE 5.9 scalability group levels 2/1/0 (BaseScalability.ini) for:
	//   sg.ShadowQuality, sg.GlobalIlluminationQuality, sg.ReflectionQuality, sg.PostProcessQuality,
	//   sg.EffectsQuality, sg.TextureQuality, sg.ShadingQuality, sg.FoliageQuality,
	//   sg.ViewDistanceQuality, sg.AntiAliasingQuality
	// plus sg.ResolutionQuality and explicit limits that win over the group:
	//   r.ScreenPercentage (100 / 80 / 67)
	//   r.Shadow.MaxCSMResolution (1024 / 1024 / 512)
	//   r.Shadow.CSM.MaxCascades (2 / 1 / 1; M4.2: High rebalanced from stock [ShadowQuality@2] 4 cascades / 2048 / 0.85)
	//   r.Shadow.DistanceScale (0.70 / 0.70 / 0.60)
	//   r.AntiAliasingMethod 2 (pinned; UE 5.9: 0 off, 1 FXAA, 2 TAA, 3 MSAA, 4 TSR, 5 SMAA)
	// Lumen / VSM / Nanite / SSR stay off at every tier (project DefaultEngine.ini); only existing
	// non-Lumen rendering is scaled. See docs/PERF_BENCH.md for what each cvar does and which
	// groups have little/no effect in this project (ReflectionQuality, FoliageQuality, ShadingQuality).
	bool ApplyPreset(UWorld* World, int32 Preset);

	// Restore the project's default benchmark tier: High (Preset 0). This does not restore arbitrary
	// user overrides that existed before the first ApplyPreset() call (the project has no settings UI yet).
	bool RestoreDefaults(UWorld* World);

private:
	FString Label;
	FString PresetLabel;
	TArray<double> FrameMs; // one entry per recorded frame interval (ms)
	int32 SkippedLongFrames = 0;
	bool bActive = false;
	bool bHasPrev = false;
	double StartTime = 0.0;
	double PrevTime = 0.0;
	double EndTime = 0.0;
	FShanhaiBenchStats Summary;
};
