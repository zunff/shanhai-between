// Copyright (c) 2026 Shanhai Between. All Rights Reserved.
// Canal chapter: Jiangnan water-town world (water, quays, town, greenery, three bridges),
// hero houseboat visuals, arcade inland-boat handling and camera rigs.

#include "ShanhaiGameMode.h"
#include "ShanhaiAssets.h"
#include "ShanhaiMesh.h"

#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SceneComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Materials/MaterialInterface.h"
#include "ProceduralMeshComponent.h"

namespace
{
	const FLinearColor CanalAmber = FLinearColor::FromSRGBColor(FColor(255, 158, 78));
	const FLinearColor CanalTeal = FLinearColor::FromSRGBColor(FColor(94, 222, 194));

	// ---- dimensions (meters unless noted) ------------------------------------------------
	constexpr float CanalQuayZ = 2.0f;        // 岸顶 / 步道面高度
	constexpr float CanalQuayHalf = 8.5f;     // 水面半宽（驳岸线 lat = ±8.5）
	constexpr float CanalWalkOuter = 13.5f;   // 步道外沿
	constexpr float CanalFieldOuter = 100.f;  // 田地 / 草地外沿（铺到远处，避免广角镜头看到地面断边）
	constexpr float CanalExtend = 70.f;       // 水面 / 驳岸在航线首尾外的延伸（码头之外仍向前延伸，尽头用树屏封口）
	constexpr float CanalLateralLimit = 2.7f; // 船体中心横向限制（船宽半幅 ≈ 3m）

	// 三桥、码头：建桥 / ResetCanalSim / Scatter 共用同一组常量。
	// 桥轴心 = CanalRoute.FrameAt(CanalStageS[i])；船 S 过 StageS 即算穿桥。
	const float CanalStageS[3] = { 95.f, 225.f, 365.f };
	const TCHAR* const CanalBridgeGroups[3] = { TEXT("bridge/TongjiBridge"), TEXT("bridge/YanyuBridge"), TEXT("bridge/Hongqiao") };
	const TCHAR* const CanalBridgeMain[3] = { TEXT("穿过通济桥 · 单孔石拱"), TEXT("穿过烟雨廊桥 · 廊屋灯火"), TEXT("穿过虹桥 · 飞架如虹") };
	const TCHAR* const CanalBridgeSub[3] = { TEXT("一篙烟水，半入枫桥"), TEXT("红灯照水，廊下听风"), TEXT("朱栏映波，三桥已过") };

	// ---- deterministic town layout ------------------------------------------------------
	enum ECanalBuilding : uint8 { CB_HouseA = 0, CB_HouseB, CB_HouseC, CB_HouseD, CB_TeaHouse, CB_Pagoda, CB_DockGate, CB_Count };
	struct FCanalBuildingSpot { float S; float Lat; ECanalBuilding Kind; };

	// 右岸 lat>0（面向 -R），左岸 lat<0（面向 +R）。S<0 的 DockGate 用 DockS 动态代入。
	const FCanalBuildingSpot GCanalBuildings[] = {
		// 右岸 8 栋：S = 24 / 52 / 152 / 252 / 284 / 342 / 408 / 478，茶肆 574，码头门楼 DockS，宝塔 306 远处地标
		// （52→152 之间是通济桥 S=95 的桥头开阔段，不摆房）
		{ 24.f, 17.2f, CB_HouseA },
		{ 52.f, 18.2f, CB_HouseC },
		{ 152.f, 18.8f, CB_HouseD },
		{ 252.f, 18.2f, CB_HouseC },
		{ 284.f, 17.2f, CB_HouseB },
		{ 342.f, 18.2f, CB_HouseC },
		{ 408.f, 18.8f, CB_HouseD },
		{ 478.f, 17.2f, CB_HouseA },
		{ 574.f, 18.4f, CB_TeaHouse },
		{ 306.f, 31.5f, CB_Pagoda },
		{ -1.f, 12.8f, CB_DockGate },
		// 左岸：26 / 54 / 130 / 158 / 252 / 286 / 410 / 470 / 530
		{ 26.f, -17.2f, CB_HouseB },
		{ 54.f, -18.8f, CB_HouseD },
		{ 130.f, -18.2f, CB_HouseC },
		{ 158.f, -17.2f, CB_HouseB },
		{ 252.f, -18.8f, CB_HouseD },
		{ 286.f, -17.2f, CB_HouseA },
		{ 410.f, -18.2f, CB_HouseC },
		{ 470.f, -17.2f, CB_HouseB },
		{ 530.f, -17.2f, CB_HouseA },
	};

	// 水边石阶（5 处）与歇泊的乌篷船（5 条，船身在 lat ≈ ±(6.6..8.5) 的岸边水面上）。
	const float CanalStepS[5] = { 112.f, 200.f, 310.f, 442.f, 560.f };
	const float CanalStepSide[5] = { 1.f, -1.f, 1.f, -1.f, 1.f };
	const float CanalSampanS[5] = { 40.f, 124.f, 190.f, 390.f, 545.f };
	const float CanalSampanSide[5] = { -1.f, 1.f, -1.f, 1.f, 1.f };
	const float CanalSampanYawDeg[5] = { 174.f, 6.f, 172.f, 6.f, 4.f };

	// ---- building measurement tables (GLB bbox: X=width, Z=front/back depth in meters) ----
	float CanalBuildingHalfW(ECanalBuilding K)
	{
		static const float T[CB_Count] = { 5.47f, 6.07f, 6.46f, 5.78f, 6.37f, 4.75f, 5.85f };
		return T[(int32)K];
	}
	float CanalBuildingFront(ECanalBuilding K)
	{
		static const float T[CB_Count] = { 6.42f, 4.88f, 6.79f, 5.91f, 6.93f, 6.66f, 4.18f };
		return T[(int32)K];
	}
	float CanalBuildingBack(ECanalBuilding K)
	{
		static const float T[CB_Count] = { 4.54f, 4.88f, 4.82f, 7.94f, 4.98f, 4.75f, 1.99f };
		return T[(int32)K];
	}
	const TCHAR* CanalBuildingGroup(ECanalBuilding K)
	{
		static const TCHAR* T[CB_Count] = {
			TEXT("arch_ex/House_A"), TEXT("arch_ex/House_B"), TEXT("arch_ex/House_C"), TEXT("arch_ex/House_D"),
			TEXT("arch_ex/TeaHouse"), TEXT("arch_ex/Pagoda"), TEXT("arch_ex/DockGate")
		};
		return T[(int32)K];
	}
	const TCHAR* CanalBuildingTag(ECanalBuilding K)
	{
		static const TCHAR* T[CB_Count] = { TEXT("HouseA"), TEXT("HouseB"), TEXT("HouseC"), TEXT("HouseD"), TEXT("TeaHouse"), TEXT("Pagoda"), TEXT("DockGate") };
		return T[(int32)K];
	}

	// ---- free helpers (no access to AShanhaiGameMode members) ----------------------------
	float CanalDockSFor(float Length)
	{
		return FMath::Max(40.f, Length - 28.f);
	}

	FShanhaiRouteFrame CanalFrameEx(const FShanhaiRoute& Route, float S)
	{
		const float Sc = FMath::Clamp(S, 0.f, Route.Length);
		FShanhaiRouteFrame F = Route.FrameAt(Sc);
		const float D = S - Sc;
		F.Pos += F.Tangent * D;
		F.S = S;
		return F;
	}

	FVector2D CanalPtEx(const FShanhaiRoute& Route, float S, float Lat)
	{
		const FShanhaiRouteFrame F = CanalFrameEx(Route, S);
		return F.Pos + F.Right * Lat;
	}

	void CanalOffsetLine(const FShanhaiRoute& Route, float S0, float S1, float Step, float Lat, TArray<FVector2D>& Out)
	{
		Out.Reset();
		const int32 N = FMath::Max(2, FMath::CeilToInt((S1 - S0) / FMath::Max(0.5f, Step)) + 1);
		Out.Reserve(N);
		for (int32 i = 0; i < N; ++i)
		{
			const float S = S0 + (S1 - S0) * (float)i / (float)(N - 1);
			Out.Add(CanalPtEx(Route, S, Lat));
		}
	}

	float CanalSpotS(const FCanalBuildingSpot& B, float DockS)
	{
		return B.S < 0.f ? DockS : B.S;
	}

	// 点 (S, Lat) 是否落在某栋建筑（含外挑廊棚/台阶）的占地内（按岸别 + 航线坐标近似 AABB）。
	bool CanalInBuilding(float S, float Lat, float Margin, float DockS)
	{
		if (FMath::Abs(Lat) < 0.5f) return false;
		const float Sign = Lat > 0.f ? 1.f : -1.f;
		for (const FCanalBuildingSpot& B : GCanalBuildings)
		{
			if (Sign * B.Lat <= 0.f) continue; // 只看同一岸
			const float BS = CanalSpotS(B, DockS);
			const float HalfW = CanalBuildingHalfW(B.Kind) + Margin;
			if (FMath::Abs(S - BS) > HalfW) continue;
			const float A = FMath::Abs(B.Lat) - CanalBuildingFront(B.Kind) - Margin;
			const float C = FMath::Abs(B.Lat) + CanalBuildingBack(B.Kind) + Margin;
			if (Sign * Lat > A && Sign * Lat < C) return true;
		}
		return false;
	}

	// 桥在 S 方向占 ±(约 5m)，桥头台阶/桥台沿 lat 伸到 ±21m。
	bool CanalInBridge(float S, float Lat, float Margin)
	{
		for (int32 i = 0; i < 3; ++i)
		{
			if (FMath::Abs(S - CanalStageS[i]) < 7.0f + Margin && FMath::Abs(Lat) < 23.0f + Margin) return true;
		}
		return false;
	}

	// 植被 / 灯柱 / 栏杆通用净空判断。
	bool CanalSpotClear(float S, float Lat, float Margin, float DockS)
	{
		if (CanalInBuilding(S, Lat, Margin, DockS)) return false;
		if (CanalInBridge(S, Lat, Margin)) return false;
		if (FMath::Abs(S - DockS) < 9.0f + Margin && Lat > 6.5f) return false; // 码头泊位 + 门楼前留空
		if (FMath::Abs(S - 306.f) < 9.0f && Lat > 13.0f) return false;          // 右岸宝塔正前方留视线走廊
		return true;
	}

	bool CanalNearQuaySteps(float S, float Side, float Range)
	{
		for (int32 i = 0; i < 5; ++i)
		{
			if (CanalStepSide[i] == Side && FMath::Abs(S - CanalStepS[i]) < Range) return true;
		}
		return false;
	}

	bool CanalNearSampan(float S, float Side, float Range)
	{
		for (int32 i = 0; i < 5; ++i)
		{
			if (CanalSampanSide[i] == Side && FMath::Abs(S - CanalSampanS[i]) < Range) return true;
		}
		return false;
	}
}

// =====================================================================================================================
//  CANAL FRAME / ROUTE
// =====================================================================================================================
float AShanhaiGameMode::CanalCenterX(float Y) const
{
	return 12.f * FMath::Sin(Y * 0.0065f) + 5.f * FMath::Sin(Y * 0.016f + 0.5f);
}

FVector2D AShanhaiGameMode::CanalFrame(float S, float Lateral) const
{
	if (CanalRoute.Pts.Num() < 2)
	{
		const float Y = S - 40.f;
		return FVector2D(CanalCenterX(Y) + Lateral, Y);
	}
	const FShanhaiRouteFrame F = CanalFrameEx(CanalRoute, S);
	return F.Pos + F.Right * Lateral;
}

// =====================================================================================================================
//  WORLD BUILD
// =====================================================================================================================
void AShanhaiGameMode::BuildCanalWorld()
{
	// ---- centre line: Y -40..600, X = CanalCenterX(Y), every 8 m, arc-length resampled at 2 m ----
	{
		TArray<FVector2D> Ctrl;
		Ctrl.Reserve(82);
		for (float Y = -40.f; Y <= 600.01f; Y += 8.f)
		{
			Ctrl.Add(FVector2D(CanalCenterX(Y), Y));
		}
		CanalRoute.Build(Ctrl, 2.f);
	}

	BuildCanalBase();

	// ------------------------------------------------------------------ hero boat（枫桥号）
	BoatRoot = MakeGroup(TEXT("BoatRoot"), StageRoot);
	BoatExtGroup = MakeGroup(TEXT("BoatExtGroup"), BoatRoot);
	// RADAR / FLAG / HELM 三个动画节点先排除，再由 AddPivotRig 以各自 hub 为轴心重建。
	// 注意：AddGroupTo 的 Skip 是子串匹配，"FLAG" 会连 "KIT_Flagpole" 一起排掉，所以旗杆单独补回。
	AddGroupTo(TEXT("ship/boat"), BoatExtGroup, nullptr, true, { TEXT("RADAR"), TEXT("FLAG"), TEXT("HELM") });
	MakeMeshComp(TEXT("ship/boat"), TEXT("KIT_Flagpole"), BoatExtGroup, FTransform::Identity, true);
	BoatRadarPivot = AddPivotRig(TEXT("ship/boat"), TEXT("RADAR"), BoatExtGroup, FVector(0.f, -328.f, 590.f));
	BoatFlagPivot = AddPivotRig(TEXT("ship/boat"), TEXT("FLAG"), BoatExtGroup, FVector(0.f, -1035.f, 487.f));
	BoatHelmPivot = AddPivotRig(TEXT("ship/boat"), TEXT("HELM"), BoatExtGroup, FVector(0.f, -295.f, 402.f));

	// first-person wheelhouse（第一人称才显示；保留 BOW_* 前甲板，避免窗外露空）。
	BoatIntGroup = MakeGroup(TEXT("BoatIntGroup"), BoatRoot);
	AddGroupTo(TEXT("ship/wheelhouse"), BoatIntGroup, nullptr, true, { TEXT("HELM") });
	WhHelmPivot = AddPivotRig(TEXT("ship/wheelhouse"), TEXT("HELM"), BoatIntGroup, FVector(0.f, -306.f, 390.f));

	// 驾驶舱内 3 盏暖色补光（顶灯 ×2 + 舱内柔光），只随内舱显隐。
	{
		auto AddWhLight = [this](const FString& Name, const FVector& Rel, float Intensity, float Radius, const FLinearColor& Color) -> UPointLightComponent*
		{
			UPointLightComponent* L = NewObject<UPointLightComponent>(Stage, *Name);
			if (!L) return nullptr;
			L->SetMobility(EComponentMobility::Movable);
			L->SetupAttachment(BoatIntGroup);
			L->RegisterComponent();
			L->SetRelativeLocation(Rel);
			L->SetIntensity(Intensity);
			L->SetAttenuationRadius(Radius);
			L->SetLightColor(Color);
			L->SetSourceRadius(10.f);
			L->SetCastShadows(false);
			L->SetVisibility(false);
			StageComps.Add(L);
			return L;
		};
		const FLinearColor Warm(1.f, 0.80f, 0.58f);
		WhLightA = AddWhLight(TEXT("WhFill_A"), FVector(43.f, -262.f, 432.f), 40.f, 520.f, Warm);
		WhLightB = AddWhLight(TEXT("WhFill_B"), FVector(-43.f, -262.f, 432.f), 40.f, 520.f, Warm);
		WhLightC = AddWhLight(TEXT("WhFill_C"), FVector(0.f, -360.f, 405.f), 62.f, 560.f, FLinearColor(1.f, 0.84f, 0.64f));
	}
	BoatIntGroup->SetVisibility(false, true);

	ScatterCanalTown();
	ScatterCanalGreenery();

	// ------------------------------------------------------------------ three bridges
	// 桥沿 local X 横跨运河，local +Y = 船行方向；根原点 = 跨中水线（z=0），yaw = F.Yaw，不加碰撞。
	for (int32 i = 0; i < 3; ++i)
	{
		const FString GroupKey(CanalBridgeGroups[i]);
		if (ShanhaiAssets::GetMeshPaths(GroupKey).Num() == 0)
		{
			UE_LOG(LogTemp, Warning, TEXT("[Shanhai] Canal bridge meshes not imported yet: %s"), *GroupKey);
			continue;
		}
		const FShanhaiRouteFrame F = CanalRoute.FrameAt(CanalStageS[i]);
		const FString RootName = FString::Printf(TEXT("CanalBridge_%d"), i);
		USceneComponent* B = MakeGroup(RootName, StageRoot, FTransform(
			FRotator(0.f, FMath::RadiansToDegrees(F.Yaw), 0.f),
			FVector(F.Pos.X * 100.f, F.Pos.Y * 100.f, 0.f),
			FVector(1.f)));
		AddGroupTo(GroupKey, B, nullptr, true);
	}
}

// ---------------------------------------------------------------------------------------------------------------------
//  Water, quay walls, walkways, fields, quay furniture (procedural; no collision)
// ---------------------------------------------------------------------------------------------------------------------
void AShanhaiGameMode::BuildCanalBase()
{
	UMaterialInterface* MatWater = ShanhaiAssets::LoadMaterial(TEXT("M_Water"));
	UMaterialInterface* MatWall = ShanhaiAssets::LoadMaterial(TEXT("M_QuayWall"));
	UMaterialInterface* MatWalk = ShanhaiAssets::LoadMaterial(TEXT("M_QuayWalk"));
	UMaterialInterface* MatGrass = ShanhaiAssets::LoadMaterial(TEXT("M_Grass"));
	UMaterialInterface* MatField = ShanhaiAssets::LoadMaterial(TEXT("M_Field"));
	UMaterialInterface* MatConcrete = ShanhaiAssets::LoadMaterial(TEXT("M_Concrete"));
	UMaterialInterface* MatGold = ShanhaiAssets::LoadMaterial(TEXT("M_Gold"));

	const float L = CanalRoute.Length;
	if (L < 10.f)
	{
		return;
	}
	const float S0 = -CanalExtend;
	const float S1 = L + CanalExtend;
	const float DockS = CanalDockSFor(L);

	// ------------------------------------------------------------------ 1. water surface (z = 0)
	{
		UProceduralMeshComponent* Proc = MakeProc(TEXT("CanalWater"));
		Proc->SetCastShadow(false);
		FShanhaiMeshBuf Buf;
		Buf.bNoShadow = true;
		const float StepS = 8.f;
		const int32 Cols = 8;
		const float LatA = -36.f, LatB = 36.f;
		const int32 NS = FMath::Max(1, FMath::CeilToInt((S1 - S0) / StepS));
		for (int32 i = 0; i < NS; ++i)
		{
			const float SA = S0 + (S1 - S0) * (float)i / (float)NS;
			const float SB = S0 + (S1 - S0) * (float)(i + 1) / (float)NS;
			for (int32 c = 0; c < Cols; ++c)
			{
				const float L0 = FMath::Lerp(LatA, LatB, (float)c / (float)Cols);
				const float L1 = FMath::Lerp(LatA, LatB, (float)(c + 1) / (float)Cols);
				const FVector2D P00 = CanalPtEx(CanalRoute, SA, L0);
				const FVector2D P10 = CanalPtEx(CanalRoute, SB, L0);
				const FVector2D P11 = CanalPtEx(CanalRoute, SB, L1);
				const FVector2D P01 = CanalPtEx(CanalRoute, SA, L1);
				// M_Water 的 TextureCoordinate 带 u_tiling=14 → UV = 世界米 / 70 ≈ 5m 一个波纹循环。
				Buf.AddQuad(
					FVector(P00.X * 100.f, P00.Y * 100.f, 0.f), FVector(P10.X * 100.f, P10.Y * 100.f, 0.f),
					FVector(P11.X * 100.f, P11.Y * 100.f, 0.f), FVector(P01.X * 100.f, P01.Y * 100.f, 0.f),
					FVector2D(P00.X / 70.f, P00.Y / 70.f), FVector2D(P10.X / 70.f, P10.Y / 70.f),
					FVector2D(P11.X / 70.f, P11.Y / 70.f), FVector2D(P01.X / 70.f, P01.Y / 70.f));
			}
		}
		Buf.Build(Proc, 0, MatWater);
	}

	// ------------------------------------------------------------------ 2. banks: wall / walk / grass / field
	{
		FShanhaiMeshBuf BWall, BWalk, BGrass, BField;
		TArray<FVector2D> LA, LB, LC, LD;
		for (int32 Side = -1; Side <= 1; Side += 2)
		{
			const float Sign = (float)Side;

			// 驳岸垂直石墙：lat = ±8.5，z 0 → 200cm, 朝向水面（M_QuayWall 本身双面）。
			CanalOffsetLine(CanalRoute, S0, S1, 6.f, Sign * CanalQuayHalf, LA);
			BWall.AddVerticalWall(LA, 0.f, CanalQuayZ * 100.f, 2.4f, FLinearColor::White, 0.f, Side < 0);

			// 压顶石（沿水边 0.5m 宽，略高于步道 2cm，避免 z-fight）
			CanalOffsetLine(CanalRoute, S0, S1, 6.f, FMath::Min(Sign * 8.5f, Sign * 9.0f), LA);
			CanalOffsetLine(CanalRoute, S0, S1, 6.f, FMath::Max(Sign * 8.5f, Sign * 9.0f), LB);
			BWall.AddStrip(LA, LB, 202.f, 2.0f, FLinearColor(0.92f, 0.92f, 0.90f));

			// 岸顶步道：lat 8.5..13.5, z = 200cm
			CanalOffsetLine(CanalRoute, S0, S1, 5.f, FMath::Min(Sign * 8.5f, Sign * CanalWalkOuter), LA);
			CanalOffsetLine(CanalRoute, S0, S1, 5.f, FMath::Max(Sign * 8.5f, Sign * CanalWalkOuter), LB);
			BWalk.AddStrip(LA, LB, CanalQuayZ * 100.f, 2.8f, FLinearColor::White);

			// 步道外侧草带 13.5..17.0，再外侧田地 17.0..48.0（略低 1cm / 1.7cm）
			CanalOffsetLine(CanalRoute, S0, S1, 6.f, FMath::Min(Sign * CanalWalkOuter, Sign * 17.0f), LC);
			CanalOffsetLine(CanalRoute, S0, S1, 6.f, FMath::Max(Sign * CanalWalkOuter, Sign * 17.0f), LD);
			BGrass.AddStrip(LC, LD, 199.f, 3.0f, FLinearColor(1.f, 1.f, 1.f));

			CanalOffsetLine(CanalRoute, S0, S1, 8.f, FMath::Min(Sign * 17.0f, Sign * CanalFieldOuter), LA);
			CanalOffsetLine(CanalRoute, S0, S1, 8.f, FMath::Max(Sign * 17.0f, Sign * CanalFieldOuter), LB);
			BField.AddStrip(LA, LB, 198.3f, 4.5f, FLinearColor(1.f, 1.f, 1.f));
		}

		// 航线首尾用草地横向封口：码头之外的水道在远处汇入一片草坡，再被树屏挡住，避免看到水面/地面的硬断边。
		for (int32 EndIdx = 0; EndIdx < 2; ++EndIdx)
		{
			const float EA = (EndIdx == 0) ? S1 - 16.f : S0;
			const float EB = (EndIdx == 0) ? S1 : S0 + 16.f;
			const float EndLats[5] = { -17.f, -8.5f, 0.f, 8.5f, 17.f };
			for (int32 i = 0; i < 4; ++i)
			{
				const FVector2D P00 = CanalPtEx(CanalRoute, EA, EndLats[i]);
				const FVector2D P10 = CanalPtEx(CanalRoute, EB, EndLats[i]);
				const FVector2D P11 = CanalPtEx(CanalRoute, EB, EndLats[i + 1]);
				const FVector2D P01 = CanalPtEx(CanalRoute, EA, EndLats[i + 1]);
				BGrass.AddQuad(
					FVector(P00.X * 100.f, P00.Y * 100.f, 199.5f), FVector(P10.X * 100.f, P10.Y * 100.f, 199.5f),
					FVector(P11.X * 100.f, P11.Y * 100.f, 199.5f), FVector(P01.X * 100.f, P01.Y * 100.f, 199.5f),
					FVector2D(P00.X / 3.f, P00.Y / 3.f), FVector2D(P10.X / 3.f, P10.Y / 3.f),
					FVector2D(P11.X / 3.f, P11.Y / 3.f), FVector2D(P01.X / 3.f, P01.Y / 3.f));
			}
		}
		// 远端封口石墙：面朝来船方向，盖住"水面 → 草坡"的 2m 高差（只在码头之后、约 80m 外可见）。
		{
			const FVector2D FA = CanalPtEx(CanalRoute, S1 - 16.f, 8.5f);
			const FVector2D FB = CanalPtEx(CanalRoute, S1 - 16.f, -8.5f);
			BWall.AddQuad(
				FVector(FA.X * 100.f, FA.Y * 100.f, 0.f), FVector(FB.X * 100.f, FB.Y * 100.f, 0.f),
				FVector(FB.X * 100.f, FB.Y * 100.f, 199.5f), FVector(FA.X * 100.f, FA.Y * 100.f, 199.5f),
				FVector2D(0.f, 0.f), FVector2D(7.f, 0.f), FVector2D(7.f, 0.83f), FVector2D(0.f, 0.83f));
		}
		UProceduralMeshComponent* Proc = MakeProc(TEXT("CanalBanks"));
		BWall.Build(Proc, 0, MatWall);
		BWalk.Build(Proc, 1, MatWalk);
		BGrass.Build(Proc, 2, MatGrass);
		BField.Build(Proc, 3, MatField);
	}

	// ------------------------------------------------------------------ 3. quay furniture (stone) + gold berth markers
	{
		FShanhaiMeshBuf Stone, Gold;
		Gold.bNoShadow = true;

		// ---- 5 处水边石阶（伸入水面 2.1m，5 级，每级 27cm）
		for (int32 i = 0; i < 5; ++i)
		{
			const float Side = CanalStepSide[i];
			const float S = FMath::Clamp(CanalStepS[i], 5.f, L - 5.f);
			const FShanhaiRouteFrame F = CanalRoute.FrameAt(S);
			const FQuat Q(FVector(0, 0, 1), F.Yaw);
			for (int32 k = 0; k < 5; ++k)
			{
				const float TopZ = CanalQuayZ - 0.27f * (float)(k + 1);
				const float LatC = Side * (CanalQuayHalf - 0.42f * (float)k - 0.21f);
				const FVector2D P = F.Pos + F.Right * LatC;
				Stone.AddBox(FTransform(Q, FVector(P.X * 100.f, P.Y * 100.f, (TopZ - 0.55f) * 100.f)),
					FVector(21.f, 130.f, 55.f), FLinearColor(0.86f, 0.86f, 0.83f), 1.6f);
			}
		}

		// ---- 步道外沿矮石栏：每 6m 一根望柱 + 横栏（桥头 / 码头 / 建筑正面自动留口）
		for (int32 Side = -1; Side <= 1; Side += 2)
		{
			const float Sign = (float)Side;
			auto PostOk = [&](float S) -> bool
			{
				if (CanalInBridge(S, Sign * 13.2f, 0.f)) return false;
				if (FMath::Abs(S - DockS) < 11.5f) return false;
				if (CanalInBuilding(S, Sign * 13.2f, 0.9f, DockS)) return false;
				return true;
			};
			float PrevS = -1000.f;
			bool bPrevOk = false;
			for (float S = 3.f; S <= L - 3.f; S += 6.f)
			{
				const bool bOk = PostOk(S);
				if (bOk)
				{
					const FShanhaiRouteFrame F = CanalRoute.FrameAt(S);
					const FVector2D P = F.Pos + F.Right * (Sign * 13.2f);
					const FQuat Q(FVector(0, 0, 1), F.Yaw);
					Stone.AddBox(FTransform(Q, FVector(P.X * 100.f, P.Y * 100.f, (CanalQuayZ + 0.38f) * 100.f)),
						FVector(9.f, 9.f, 38.f), FLinearColor(0.84f, 0.84f, 0.81f), 1.6f);
					if (bPrevOk && FMath::Abs(S - PrevS - 6.f) < 0.01f)
					{
						const float MidS = (S + PrevS) * 0.5f;
						const FShanhaiRouteFrame M = CanalRoute.FrameAt(MidS);
						const FVector2D PM = M.Pos + M.Right * (Sign * 13.2f);
						Stone.AddBox(FTransform(FQuat(FVector(0, 0, 1), M.Yaw), FVector(PM.X * 100.f, PM.Y * 100.f, (CanalQuayZ + 0.63f) * 100.f)),
							FVector(6.f, 300.f, 5.5f), FLinearColor(0.84f, 0.84f, 0.81f), 1.6f);
					}
				}
				PrevS = S;
				bPrevOk = bOk;
			}
		}

		// ---- 枫桥码头靠泊标记：右岸金色泊位线 + 4 根带金箍的矮石桩
		TArray<FVector2D> GA, GB;
		CanalOffsetLine(CanalRoute, DockS - 11.f, DockS + 11.f, 2.f, 8.62f, GA);
		CanalOffsetLine(CanalRoute, DockS - 11.f, DockS + 11.f, 2.f, 8.80f, GB);
		Gold.AddStrip(GA, GB, 204.f, 1.f, FLinearColor::White);
		{
			const float Offsets[4] = { -11.8f, -8.4f, 8.4f, 11.8f };
			for (int32 k = 0; k < 4; ++k)
			{
				const FShanhaiRouteFrame F = CanalRoute.FrameAt(FMath::Clamp(DockS + Offsets[k], 5.f, L - 5.f));
				const FVector2D P = F.Pos + F.Right * 9.0f;
				const FQuat Q(FVector(0, 0, 1), F.Yaw);
				Stone.AddBox(FTransform(Q, FVector(P.X * 100.f, P.Y * 100.f, (CanalQuayZ + 0.46f) * 100.f)),
					FVector(12.f, 12.f, 46.f), FLinearColor(0.82f, 0.82f, 0.79f), 1.4f);
				Gold.AddBox(FTransform(Q, FVector(P.X * 100.f, P.Y * 100.f, (CanalQuayZ + 0.86f) * 100.f)),
					FVector(13.5f, 13.5f, 4.f), FLinearColor::White, 1.f);
			}
		}

		UProceduralMeshComponent* ProcStone = MakeProc(TEXT("CanalQuayFurniture"));
		Stone.Build(ProcStone, 0, MatConcrete);
		UProceduralMeshComponent* ProcGold = MakeProc(TEXT("CanalDockMarkers"));
		ProcGold->SetCastShadow(false);
		Gold.Build(ProcGold, 0, MatGold);
	}
}

// ---------------------------------------------------------------------------------------------------------------------
//  Town: waterside architecture, moored sampans, lantern posts (real GLB assets, deterministic layout)
// ---------------------------------------------------------------------------------------------------------------------
void AShanhaiGameMode::ScatterCanalTown()
{
	const float L = CanalRoute.Length;
	if (L < 10.f)
	{
		return;
	}
	const float DockS = CanalDockSFor(L);
	USceneComponent* TownRoot = MakeGroup(TEXT("CanalTownRoot"), StageRoot);

	// ---- 1. architecture: one group per building, explicit position + yaw ----
	int32 Index = 0;
	for (const FCanalBuildingSpot& B : GCanalBuildings)
	{
		const float BS = FMath::Clamp(CanalSpotS(B, DockS), 0.f, L);
		const float Sign = B.Lat >= 0.f ? 1.f : -1.f;
		const FShanhaiRouteFrame F = CanalRoute.FrameAt(BS);
		const FVector2D P = F.Pos + F.Right * B.Lat;
		// GLB 正面 = UE local +Y：右岸(lat>0)面向 -R → yaw = F.Yaw - π/2；左岸面向 +R → yaw = F.Yaw + π/2。
		const float BaseYaw = F.Yaw + (Sign > 0.f ? -PI * 0.5f : PI * 0.5f);
		// 小角度自然偏转（-3.3°..+3.3°，按索引确定），塔与门楼保持正对。
		float JitterDeg = 0.f;
		if (B.Kind <= CB_HouseD) JitterDeg = (float)(((Index * 37 + 11) % 7) - 3) * 1.1f;
		else if (B.Kind == CB_TeaHouse) JitterDeg = -1.4f;
		const float YawDeg = FMath::RadiansToDegrees(BaseYaw) + JitterDeg;

		const FString GroupName = FString::Printf(TEXT("CanalBld_%02d_%s"), Index, CanalBuildingTag(B.Kind));
		USceneComponent* G = MakeGroup(GroupName, TownRoot, FTransform(
			FRotator(0.f, YawDeg, 0.f),
			FVector(P.X * 100.f, P.Y * 100.f, CanalQuayZ * 100.f),
			FVector(1.f)));
		const FString AssetGroup(CanalBuildingGroup(B.Kind));
		if (G && ShanhaiAssets::GetMeshPaths(AssetGroup).Num() > 0)
		{
			AddGroupTo(AssetGroup, G, nullptr, true);
		}
		++Index;
	}

	// ---- 2. moored sampans (ship/sampan: 6 meshes; root origin = waterline centre, bow = local +Y) ----
	{
		if (ShanhaiAssets::GetMeshPaths(TEXT("ship/sampan")).Num() > 0)
		{
			for (int32 i = 0; i < 5; ++i)
			{
				const float S = FMath::Clamp(CanalSampanS[i], 5.f, L - 5.f);
				const FShanhaiRouteFrame F = CanalRoute.FrameAt(S);
				const FVector2D P = F.Pos + F.Right * (CanalSampanSide[i] * 7.55f);
				const float YawDeg = FMath::RadiansToDegrees(F.Yaw) + CanalSampanYawDeg[i];
				USceneComponent* G = MakeGroup(FString::Printf(TEXT("CanalSampan_%d"), i), TownRoot, FTransform(
					FRotator(0.f, YawDeg, 0.f),
					FVector(P.X * 100.f, P.Y * 100.f, 0.f),
					FVector(0.94f)));
				if (G)
				{
					AddGroupTo(TEXT("ship/sampan"), G, nullptr, true);
				}
			}
		}
	}

	// ---- 3. 红灯笼柱（arch_kit 导入后可用；未导入时静默跳过）----
	if (ShanhaiAssets::GetMeshPaths(TEXT("arch_kit/ARCH_LanternPost")).Num() > 0)
	{
		for (int32 Side = -1; Side <= 1; Side += 2)
		{
			const float Sign = (float)Side;
			for (float S = 24.f + (Side > 0 ? 0.f : 19.f); S < L - 12.f; S += 44.f)
			{
				if (FMath::Abs(S - DockS) < 13.f) continue;
				if (CanalInBridge(S, Sign * 12.7f, 1.4f)) continue;
				if (CanalInBuilding(S, Sign * 12.7f, 0.5f, DockS)) continue;
				const FShanhaiRouteFrame F = CanalRoute.FrameAt(S);
				const FVector2D P = F.Pos + F.Right * (Sign * 12.7f);
				const float YawDeg = FMath::RadiansToDegrees(F.Yaw) + (Side > 0 ? -90.f : 90.f);
				MakeMeshComp(TEXT("arch_kit/ARCH_LanternPost"), TEXT(""), TownRoot, FTransform(
					FRotator(0.f, YawDeg, 0.f),
					FVector(P.X * 100.f, P.Y * 100.f, CanalQuayZ * 100.f),
					FVector(1.f)), true);
			}
		}
	}
}

// ---------------------------------------------------------------------------------------------------------------------
//  Greenery: HISM willows on both banks, camphor / maple / ginkgo accents, bamboo, shrubs, flowers,
//  grass, reeds, rocks and a pine/fir backdrop on the fields.
// ---------------------------------------------------------------------------------------------------------------------
void AShanhaiGameMode::ScatterCanalGreenery()
{
	const float L = CanalRoute.Length;
	if (L < 10.f)
	{
		return;
	}
	const float DockS = CanalDockSFor(L);
	FRandomStream Rnd(20261220);

	// (S, Lat) of already placed large plants → keep canopies from stacking.
	TArray<FVector2D> Occupied;
	auto FarEnough = [&Occupied](float S, float Lat, float MinDist) -> bool
	{
		const float MinD2 = MinDist * MinDist;
		for (const FVector2D& P : Occupied)
		{
			const float DS = P.X - S;
			const float DL = P.Y - Lat;
			if (DS * DS + DL * DL < MinD2) return false;
		}
		return true;
	};

	// ---- willows: bank-line heroes, leaning over the water ---------------------------------
	{
		if (UInstancedStaticMeshComponent* H = MakeHism(TEXT("CanalHism_Willow"), TEXT("veg/willow"), TEXT(""), true))
		{
			H->SetCastShadow(true);
			for (int32 SideIdx = 0; SideIdx < 2; ++SideIdx)
			{
				const int32 Side = SideIdx == 0 ? 1 : -1;
				TArray<float> SideS;
				for (int32 Attempt = 0; Attempt < 140 && SideS.Num() < 16; ++Attempt)
				{
					const float S = 12.f + Rnd.FRand() * (L - 24.f);
					const float AbsLat = 14.1f + Rnd.FRand() * 1.9f; // 步道外沿之后，冠幅不压到岸边步道
					const float Lat = (float)Side * AbsLat;
					if (!CanalSpotClear(S, Lat, 1.4f, DockS)) continue;
					if (!FarEnough(S, Lat, 7.0f)) continue;
					bool bTooClose = false;
					for (float PS : SideS)
					{
						if (FMath::Abs(PS - S) < 6.5f) { bTooClose = true; break; }
					}
					if (bTooClose) continue;

					const FShanhaiRouteFrame F = CanalRoute.FrameAt(S);
					const FVector2D P = F.Pos + F.Right * Lat;
					const float YawRad = Rnd.FRand() * 2.f * PI;
					const float TiltRad = (0.06f + Rnd.FRand() * 0.10f) * (float)Side; // 向水面倾斜
					const FQuat QTilt(FVector(F.Tangent.X, F.Tangent.Y, 0.f), TiltRad);
					const FQuat QYaw(FVector(0, 0, 1), YawRad);
					const float Scale = 0.88f + Rnd.FRand() * 0.18f;
					H->AddInstance(FTransform(QTilt * QYaw, FVector(P.X * 100.f, P.Y * 100.f, CanalQuayZ * 100.f), FVector(Scale)), false);
					SideS.Add(S);
					Occupied.Add(FVector2D(S, Lat));
				}
			}
		}
	}

	// ---- generic tree scatter ---------------------------------------------------------------
	auto ScatterTrees = [&](const TCHAR* HismName, const TCHAR* Group, int32 Count, float MinAbsLat, float MaxAbsLat,
		float Margin, float MinDist, float MinScale, float MaxScale, float ZCm)
	{
		UInstancedStaticMeshComponent* H = MakeHism(HismName, Group, TEXT(""), true);
		if (!H) return;
		H->SetCastShadow(true);
		int32 Placed = 0;
		for (int32 Attempt = 0; Attempt < Count * 16 && Placed < Count; ++Attempt)
		{
			const float S = 13.f + Rnd.FRand() * (L - 26.f);
			const int32 Side = (Placed % 2 == 0) ? 1 : -1;
			const float AbsLat = FMath::Lerp(MinAbsLat, MaxAbsLat, Rnd.FRand());
			const float Lat = (float)Side * AbsLat;
			if (!CanalSpotClear(S, Lat, Margin, DockS)) continue;
			if (!FarEnough(S, Lat, MinDist)) continue;
			const FShanhaiRouteFrame F = CanalRoute.FrameAt(S);
			const FVector2D P = F.Pos + F.Right * Lat;
			const FQuat Q(FVector(0, 0, 1), Rnd.FRand() * 2.f * PI);
			const float Scale = FMath::Lerp(MinScale, MaxScale, Rnd.FRand());
			H->AddInstance(FTransform(Q, FVector(P.X * 100.f, P.Y * 100.f, ZCm), FVector(Scale)), false);
			Occupied.Add(FVector2D(S, Lat));
			++Placed;
		}
	};

	ScatterTrees(TEXT("CanalHism_Camphor"), TEXT("veg/camphor"), 12, 17.5f, 28.0f, 2.6f, 9.0f, 0.86f, 1.10f, 199.f);
	ScatterTrees(TEXT("CanalHism_Maple"), TEXT("veg/maple"), 6, 16.0f, 25.0f, 2.2f, 8.0f, 0.88f, 1.08f, 199.f);
	ScatterTrees(TEXT("CanalHism_Ginkgo"), TEXT("veg/ginkgo"), 5, 18.0f, 32.0f, 2.4f, 9.0f, 0.88f, 1.06f, 199.f);
	ScatterTrees(TEXT("CanalHism_Bamboo"), TEXT("veg/bamboo"), 22, 15.0f, 26.0f, 1.6f, 4.5f, 0.82f, 1.06f, 199.f);
	ScatterTrees(TEXT("CanalHism_Pine"), TEXT("veg/pine"), 20, 28.0f, 44.0f, 2.0f, 7.5f, 0.82f, 1.06f, 198.3f);
	ScatterTrees(TEXT("CanalHism_Fir"), TEXT("veg/fir"), 14, 30.0f, 44.0f, 2.0f, 7.5f, 0.86f, 1.06f, 198.3f);

	// ---- far-end tree screen: closes the vista beyond the dock and masks the world edge ----
	{
		UInstancedStaticMeshComponent* EndPine = MakeHism(TEXT("CanalHism_EndPine"), TEXT("veg/pine"), TEXT(""), true);
		UInstancedStaticMeshComponent* EndFir = MakeHism(TEXT("CanalHism_EndFir"), TEXT("veg/fir"), TEXT(""), true);
		UInstancedStaticMeshComponent* EndCamphor = MakeHism(TEXT("CanalHism_EndCamphor"), TEXT("veg/camphor"), TEXT(""), true);
		const float EndS = L + CanalExtend;
		for (int32 i = 0; i < 18; ++i)
		{
			UInstancedStaticMeshComponent* H = (i % 3 == 0) ? EndPine : ((i % 3 == 1) ? EndFir : EndCamphor);
			if (!H) continue;
			const float Lat = -35.f + 70.f * (float)i / 17.f + (Rnd.FRand() - 0.5f) * 3.f;
			const float S = EndS - 6.f - Rnd.FRand() * 6.f;
			const FShanhaiRouteFrame F = CanalFrameEx(CanalRoute, S);
			const FVector2D P = F.Pos + F.Right * Lat;
			H->AddInstance(FTransform(FQuat(FVector(0, 0, 1), Rnd.FRand() * 2.f * PI),
				FVector(P.X * 100.f, P.Y * 100.f, 198.8f), FVector(0.92f + Rnd.FRand() * 0.22f)), false);
		}
	}

	// ---- small ground cover on the grass strip / field edge ---------------------------------
	auto ScatterSmall = [&](const TCHAR* HismName, const TCHAR* Group, int32 Count, float MinAbsLat, float MaxAbsLat,
		float Margin, float MinDist, float MinScale, float MaxScale, float ZCm, bool bShadow)
	{
		UInstancedStaticMeshComponent* H = MakeHism(HismName, Group, TEXT(""), bShadow);
		if (!H) return;
		H->SetCastShadow(bShadow);
		TArray<FVector2D> Local;
		const float MinD2 = MinDist * MinDist;
		int32 Placed = 0;
		for (int32 Attempt = 0; Attempt < Count * 10 && Placed < Count; ++Attempt)
		{
			const float S = 11.f + Rnd.FRand() * (L - 20.f);
			const int32 Side = Rnd.FRand() < 0.5f ? 1 : -1;
			const float AbsLat = FMath::Lerp(MinAbsLat, MaxAbsLat, FMath::Pow(Rnd.FRand(), 1.25f));
			const float Lat = (float)Side * AbsLat;
			if (!CanalSpotClear(S, Lat, Margin, DockS)) continue;
			bool bClose = false;
			for (const FVector2D& P : Local)
			{
				const float DS = P.X - S, DL = P.Y - Lat;
				if (DS * DS + DL * DL < MinD2) { bClose = true; break; }
			}
			if (bClose) continue;
			const FShanhaiRouteFrame F = CanalRoute.FrameAt(S);
			const FVector2D P = F.Pos + F.Right * Lat;
			const FQuat Q(FVector(0, 0, 1), Rnd.FRand() * 2.f * PI);
			const float Scale = FMath::Lerp(MinScale, MaxScale, Rnd.FRand());
			H->AddInstance(FTransform(Q, FVector(P.X * 100.f, P.Y * 100.f, ZCm), FVector(Scale)), false);
			Local.Add(FVector2D(S, Lat));
			++Placed;
		}
	};

	ScatterSmall(TEXT("CanalHism_Shrub"), TEXT("veg/shrub"), 46, 14.0f, 20.0f, 0.7f, 1.7f, 0.72f, 1.05f, 199.f, true);
	ScatterSmall(TEXT("CanalHism_Flowers"), TEXT("veg/flowers"), 70, 13.7f, 18.5f, 0.35f, 0.8f, 0.85f, 1.30f, 199.f, false);
	ScatterSmall(TEXT("CanalHism_Grass"), TEXT("veg/grass"), 240, 13.65f, 22.0f, 0.2f, 0.35f, 0.75f, 1.45f, 199.f, false);

	// ---- water-edge reeds + rocks ------------------------------------------------------------
	auto WaterEdgeOk = [&](float S, float Side) -> bool
	{
		if (CanalNearQuaySteps(S, Side, 4.5f)) return false;
		if (CanalNearSampan(S, Side, 5.0f)) return false;
		if (FMath::Abs(S - DockS) < 12.5f) return false;
		for (int32 i = 0; i < 3; ++i)
		{
			if (FMath::Abs(S - CanalStageS[i]) < 8.0f) return false;
		}
		return S > 8.f && S < L - 8.f;
	};

	// reeds: 水边浅水区 lat ±(7.95..8.35)，根沉入水下 4cm
	{
		if (UInstancedStaticMeshComponent* H = MakeHism(TEXT("CanalHism_Reeds"), TEXT("veg/reeds"), TEXT(""), false))
		{
			H->SetCastShadow(false);
			TArray<FVector2D> Local;
			for (int32 Attempt = 0; Attempt < 220 && Local.Num() < 34; ++Attempt)
			{
				const int32 Side = Rnd.FRand() < 0.5f ? 1 : -1;
				const float S = 10.f + Rnd.FRand() * (L - 20.f);
				if (!WaterEdgeOk(S, (float)Side)) continue;
				const float Lat = (float)Side * (7.95f + Rnd.FRand() * 0.38f);
				bool bClose = false;
				for (const FVector2D& P : Local)
				{
					const float DS = P.X - S, DL = P.Y - Lat;
					if (DS * DS + DL * DL < 1.3f * 1.3f) { bClose = true; break; }
				}
				if (bClose) continue;
				const FShanhaiRouteFrame F = CanalRoute.FrameAt(S);
				const FVector2D P = F.Pos + F.Right * Lat;
				const FQuat Q(FVector(0, 0, 1), Rnd.FRand() * 2.f * PI);
				H->AddInstance(FTransform(Q, FVector(P.X * 100.f, P.Y * 100.f, -4.f), FVector(0.82f + Rnd.FRand() * 0.34f)), false);
				Local.Add(FVector2D(S, Lat));
			}
		}
	}

	// rocks: half submerged at the wall, or mossy boulders in the grass
	{
		if (UInstancedStaticMeshComponent* H = MakeHism(TEXT("CanalHism_Rocks"), TEXT("veg/rock"), TEXT(""), true))
		{
			H->SetCastShadow(true);
			TArray<FVector2D> Local;
			for (int32 Attempt = 0; Attempt < 240 && Local.Num() < 20; ++Attempt)
			{
				const int32 Side = Rnd.FRand() < 0.5f ? 1 : -1;
				const bool bWater = Rnd.FRand() < 0.6f;
				const float S = 12.f + Rnd.FRand() * (L - 24.f);
				const float Lat = bWater ? (float)Side * (8.0f + Rnd.FRand() * 0.34f) : (float)Side * (14.3f + Rnd.FRand() * 5.0f);
				if (bWater)
				{
					if (!WaterEdgeOk(S, (float)Side)) continue;
				}
				else if (!CanalSpotClear(S, Lat, 0.8f, DockS))
				{
					continue;
				}
				bool bClose = false;
				for (const FVector2D& P : Local)
				{
					const float DS = P.X - S, DL = P.Y - Lat;
					if (DS * DS + DL * DL < 2.2f * 2.2f) { bClose = true; break; }
				}
				if (bClose) continue;
				const FShanhaiRouteFrame F = CanalRoute.FrameAt(S);
				const FVector2D P = F.Pos + F.Right * Lat;
				const FQuat Q(FVector(0, 0, 1), Rnd.FRand() * 2.f * PI);
				const float ZCm = bWater ? -12.f : 197.f;
				H->AddInstance(FTransform(Q, FVector(P.X * 100.f, P.Y * 100.f, ZCm), FVector(0.50f + Rnd.FRand() * 0.55f)), false);
				Local.Add(FVector2D(S, Lat));
			}
		}
	}
}

// =====================================================================================================================
//  CANAL SIMULATION
// =====================================================================================================================
void AShanhaiGameMode::ResetCanalSim()
{
	const float L = CanalRoute.Length;
	if (L < 10.f)
	{
		Canal = FCanalSim();
		bCamInit = false;
		return;
	}
	const float StartS = 6.f;
	const FShanhaiRouteFrame F = CanalRoute.FrameAt(StartS);

	Canal = FCanalSim();
	Canal.StartS = StartS;
	Canal.DockS = CanalDockSFor(L);
	Canal.S = StartS;
	Canal.Lateral = -1.2f;
	Canal.Pos = F.Pos + F.Right * Canal.Lateral;
	Canal.Yaw = F.Yaw;
	Canal.Speed = 0.f;
	Canal.LateralVel = 0.f;
	Canal.Steer = 0.f;
	Canal.Hull = 1.f;
	Canal.Hits = 0;
	Canal.Elapsed = 0.f;
	Canal.ScrapeCooldown = 0.f;
	Canal.Shake = 0.f;
	// M3 cargo：新一程满货
	Canal.CargoIntegrity = 100.f;
	Canal.BrakeHold = 0.f;
	Canal.CargoEventCooldown = 0.f;
	Canal.bCanInteract = false;
	Canal.bCruise = false;
	Canal.Heave = 0.f;
	Canal.Roll = 0.f;
	Canal.Pitch = 0.f;
	Canal.Wake = 0.f;
	for (int32 i = 0; i < FCanalSim::NumStages; ++i)
	{
		Canal.StageS[i] = (i < 3) ? CanalStageS[i] : Canal.DockS;
		Canal.StageDone[i] = false;
	}

	// smooth visual / rig states
	HelmSmoothed = 0.f;
	RadarYaw = 0.f;
	WheelSpinAccum = 0.f;
	CabSteerSmoothed = 0.f;
	ShipTime = 0.f;
	bCamInit = false;
}

void AShanhaiGameMode::TickCanal(float Dt, float Throttle, float Brake, float SteerAxis)
{
	FCanalSim& C = Canal;
	const float L = CanalRoute.Length;
	if (L < 10.f)
	{
		return;
	}
	Dt = FMath::Clamp(Dt, 0.f, 0.05f);
	Throttle = FMath::Clamp(Throttle, 0.f, 1.f);
	Brake = FMath::Clamp(Brake, 0.f, 1.f);
	SteerAxis = FMath::Clamp(SteerAxis, -1.f, 1.f);

	const float PrevSpeed = C.Speed; // M3 cargo：本帧初速度（急停减速度用；局部变量，不新增成员）
	const FShanhaiContractDef* CargoDef = ShanhaiCareer::FindContract(Career.ActiveContract);
	const float CargoFrag = CargoDef ? CargoDef->Fragility : 0.f;
	C.Elapsed += Dt;
	const float MaxFwd = 6.2f, MaxRev = 2.5f;

	// Cruise control (M5.2 DEF-01, engaged with F): symmetric to the truck — holds ~5.4 m/s (≈19 km/h), cancelled by
	// pedals (W/S) or by pressing F again. At steady state throttle ≈0.50 balances water drag (0.14·v + 0.04) at
	// ~5.40 m/s; the proportional trim keeps the boat in the 5.2–5.6 m/s band. Brake only trims an overshoot >5.65 m/s.
	// bCruiseAutoBrake: governor-induced deceleration is never a driver "full astern" cargo event.
	bool bCruiseAutoBrake = false;
	if (C.bCruise)
	{
		if (Throttle > 0.05f || Brake > 0.05f) { C.bCruise = false; }
		else
		{
			Throttle = FMath::Clamp(0.50f + (5.40f - C.Speed) * 0.9f, 0.f, 1.f);
			Brake = C.Speed > 5.65f ? FMath::Clamp((C.Speed - 5.65f) * 0.8f, 0.f, 1.f) : 0.f;
			bCruiseAutoBrake = Brake > 0.f;
		}
	}

	// ---- rudder smoothing: -1..1, + = right (same convention as the truck) ----
	C.Steer = FMath::FInterpTo(C.Steer, SteerAxis, Dt, FMath::Abs(SteerAxis) > 0.01f ? 4.5f : 2.8f);

	// ---- longitudinal: top speed ≈ 6.2 m/s forward, ≈ 2.5 m/s astern; engine ≈ 1.6 m/s², brake ≈ 2.6 m/s² ----
	float Accel = 0.f;
	if (Throttle > 0.01f)
	{
		if (C.Speed < -0.15f) Accel += 3.0f * Throttle;       // 先刹住倒车
		else Accel += 1.6f * Throttle;                         // 油门：约 1.6 m/s²
	}
	if (Brake > 0.01f)
	{
		if (C.Speed > 0.15f) Accel -= 2.6f * Brake;            // 刹车
		else Accel -= 0.95f * Brake;                           // 倒车推力（最高 2.5 m/s）
	}
	// 水阻：线性 + 少量常数阻力
	Accel -= C.Speed * 0.14f;
	Accel -= FMath::Sign(C.Speed) * 0.04f;
	if (Throttle < 0.01f && Brake < 0.01f && FMath::Abs(C.Speed) < 0.12f)
	{
		C.Speed = 0.f;
	}
	else
	{
		C.Speed = FMath::Clamp(C.Speed + Accel * Dt, -MaxRev, MaxFwd);
	}

	// M3 cargo：真正由制动产生的减速度（端点 clamp 前取，避免把到尽头当急停）
	const float SpeedAfterBrake = C.Speed;
	const float BrakeDecel = (PrevSpeed - SpeedAfterBrake) / FMath::Max(Dt, 0.001f);

	// ---- steering: yaw += Steer * 0.95 * sqrt(|Speed|/6.2), +Steer = right = yaw+ ----
	// 低速时 sqrt 仍保留一定舵效；倒车时舵效为 0（按设计给定公式）。
	const float Authority = FMath::Sqrt(FMath::Clamp(C.Speed / MaxFwd, 0.f, 1.f));
	C.Yaw += C.Steer * 0.95f * Authority * Dt;
	if (C.Yaw > PI) C.Yaw -= 2.f * PI;
	else if (C.Yaw < -PI) C.Yaw += 2.f * PI;

	// ---- integrate: forward = (-sin(yaw), cos(yaw)) ----
	const FVector2D Fwd(-FMath::Sin(C.Yaw), FMath::Cos(C.Yaw));
	C.Pos += Fwd * (C.Speed * Dt);

	// ---- project onto the route ----
	float S = 0.f, Lat = 0.f;
	CanalRoute.Nearest(C.Pos, S, Lat);

	// 首尾端点：停在原地，速度只允许离开端点。
	const float SMin = 5.f;
	const float SMax = FMath::Max(SMin + 1.f, L - 8.f);
	if (S < SMin)
	{
		S = SMin;
		Lat = FMath::Clamp(Lat, -CanalLateralLimit, CanalLateralLimit);
		const FShanhaiRouteFrame Fr = CanalRoute.FrameAt(S);
		C.Pos = Fr.Pos + Fr.Right * Lat;
		C.Speed = FMath::Max(0.f, C.Speed);
	}
	else if (S > SMax)
	{
		S = SMax;
		Lat = FMath::Clamp(Lat, -CanalLateralLimit, CanalLateralLimit);
		const FShanhaiRouteFrame Fr = CanalRoute.FrameAt(S);
		C.Pos = Fr.Pos + Fr.Right * Lat;
		C.Speed = FMath::Min(0.f, C.Speed);
	}

	// 横向软墙：|Lat| > 2.7 推回 + 擦碰判定（1.5s 冷却，期间持续推回并减速）。
	if (FMath::Abs(Lat) > CanalLateralLimit)
	{
		const FShanhaiRouteFrame Fr = CanalRoute.FrameAt(S);
		const float Over = FMath::Abs(Lat) - CanalLateralLimit;
		C.Pos += Fr.Right * (-FMath::Sign(Lat) * Over);
		Lat = FMath::Sign(Lat) * CanalLateralLimit;
		if (C.ScrapeCooldown <= 0.f)
		{
			C.Hits++;
			C.Hull = FMath::Max(0.25f, C.Hull - 0.07f);
			C.Speed *= 0.65f;
			C.Shake = 0.5f;
			C.ScrapeCooldown = 1.5f;
			if (CargoDef)
			{
				const float HitDmg = ShanhaiCargo::HitDamage(*CargoDef);
				C.CargoIntegrity = FMath::Clamp(C.CargoIntegrity - HitDmg, 0.f, 100.f);
				UE_LOG(LogTemp, Display, TEXT("[Shanhai] Cargo hit: dmg=%.1f integrity=%.1f hits=%d"), HitDmg, C.CargoIntegrity, C.Hits);
				ShowToast(TEXT("船身擦到石驳岸 · 慢些转舵"),
					FString::Printf(TEXT("船体 -7%%  ·  当前 %d%%  ·  货物 -%d%% → %d%%"), FMath::RoundToInt(C.Hull * 100.f), FMath::RoundToInt(HitDmg), ShanhaiCargo::PctOf(C.CargoIntegrity)),
					CanalAmber, 2.2f);
			}
			else
			{
				ShowToast(TEXT("船身擦到石驳岸 · 慢些转舵"),
					FString::Printf(TEXT("船体 -7%%  ·  当前 %d%%"), FMath::RoundToInt(C.Hull * 100.f)),
					CanalAmber, 2.2f);
			}
		}
		C.Speed *= FMath::Max(0.f, 1.f - 1.6f * Dt);
	}
	C.ScrapeCooldown = FMath::Max(0.f, C.ScrapeCooldown - Dt);
	C.Shake = FMath::Max(0.f, C.Shake - Dt * 2.2f);

	C.S = S;
	C.Lateral = Lat;

	// 横向速度（仅记录，供视觉/调试；船体不做横向滑移）
	{
		const FShanhaiRouteFrame Cur = CanalRoute.FrameAt(S);
		const float LatSpeed = FVector2D::DotProduct(Fwd * C.Speed, Cur.Right);
		C.LateralVel = FMath::FInterpTo(C.LateralVel, LatSpeed, Dt, 4.f);
	}

	// ---- three bridges: passing the i-th bridge ----
	// 提前 5m 判定：此时船头（中心前 11.3m）已越过桥轴约 6m、船身正穿过桥洞；同时保证
	// 自动脚本在 StageS-13 处起步、2.8s 后截图时 toast 已经亮起（原 S>=StageS 会在截图同一帧才触发）。
	for (int32 i = 0; i < 3; ++i)
	{
		if (!C.StageDone[i] && C.S >= C.StageS[i] - 5.f && FMath::Abs(Lat) < 3.2f)
		{
			C.StageDone[i] = true;
			ShowToast(FString(CanalBridgeMain[i]), FString(CanalBridgeSub[i]), CanalTeal, 3.0f);
		}
	}

	// ---- dock berth: right bank near DockS, within the navigable channel ----
	const bool bAtDock = FMath::Abs(C.S - C.DockS) < 13.f && FMath::Abs(Lat) < 2.75f;
	C.StageDone[3] = bAtDock; // 第 4 段 UI 清单 = 靠泊
	C.bCanInteract = bAtDock && FMath::Abs(C.Speed) < 0.8f;

	// =====================================================================================
	//  M3 cargo integrity：满舵急停（易碎）；运河不做超速/急转
	// =====================================================================================
	C.CargoEventCooldown = FMath::Max(0.f, C.CargoEventCooldown - Dt);
	if (CargoDef && CargoFrag > 0.f)
	{
		// M5.2 DEF-01: cruise-governor braking is not a driver full-astern event.
		const bool bHardAstern = !bCruiseAutoBrake && (Brake >= ShanhaiCargo::BrakeInputMin) && (BrakeDecel >= ShanhaiCargo::CanalBrakeDecelMin) && (C.CargoEventCooldown <= 0.f);
		C.BrakeHold = bHardAstern ? (C.BrakeHold + Dt) : 0.f;
		if (C.BrakeHold >= ShanhaiCargo::CanalBrakeHoldSec)
		{
			const float Dmg = ShanhaiCargo::CanalBrakeDamage(*CargoDef);
			C.BrakeHold = 0.f;
			C.CargoEventCooldown = ShanhaiCargo::EventCooldownSec;
			C.CargoIntegrity = FMath::Clamp(C.CargoIntegrity - Dmg, 0.f, 100.f);
			UE_LOG(LogTemp, Display, TEXT("[Shanhai] Cargo brake: dmg=%.1f integrity=%.1f"), Dmg, C.CargoIntegrity);
			ShowToast(TEXT("急停 · 易碎货物受震"), FString::Printf(TEXT("货物 -%d%%  ·  当前 %d%%"), FMath::RoundToInt(Dmg), ShanhaiCargo::PctOf(C.CargoIntegrity)), CanalAmber, 2.2f);
		}
	}
	else
	{
		C.BrakeHold = 0.f;
	}
}

// =====================================================================================================================
//  CANAL VISUALS: boat transform, heave/roll/pitch, RADAR / FLAG / HELM pivots, view visibility
// =====================================================================================================================
void AShanhaiGameMode::UpdateCanalVisuals(float Dt)
{
	FCanalSim& C = Canal;
	if (!BoatRoot)
	{
		return;
	}
	Dt = FMath::Clamp(Dt, 0.f, 0.05f);
	ShipTime += Dt;
	const float TNow = ShipTime;
	const float SpeedNorm = FMath::Clamp(FMath::Abs(C.Speed) / 6.2f, 0.f, 1.f);

	// smooth wake / motion state (Heave 单位 m；Roll / Pitch 单位 rad)
	C.Wake = FMath::FInterpTo(C.Wake, SpeedNorm, Dt, 2.2f);
	const float HeaveTarget = 0.022f * FMath::Sin(TNow * 1.55f) + 0.012f * FMath::Sin(TNow * 2.75f + 0.7f) + 0.004f * FMath::Sin(TNow * 0.70f);
	const float RollTarget = -C.Steer * SpeedNorm * 0.04f + FMath::Sin(TNow * 1.30f + 0.4f) * 0.010f;
	const float PitchTarget = SpeedNorm * 0.012f + FMath::Sin(TNow * 1.15f + 1.1f) * 0.006f;
	C.Heave = FMath::FInterpTo(C.Heave, HeaveTarget, Dt, 2.4f);
	C.Roll = FMath::FInterpTo(C.Roll, RollTarget, Dt, 2.2f);
	C.Pitch = FMath::FInterpTo(C.Pitch, PitchTarget, Dt, 2.0f);

	const FQuat QYaw(FVector(0, 0, 1), C.Yaw);
	const FQuat QPitch(FVector(1, 0, 0), C.Pitch);
	const FQuat QRoll(FVector(0, 1, 0), C.Roll);
	BoatRoot->SetRelativeLocationAndRotation(
		FVector(C.Pos.X * 100.f, C.Pos.Y * 100.f, C.Heave * 100.f),
		QYaw * QPitch * QRoll);

	// ---- steering wheels: outer HELM + wheelhouse HELM (axle ≈ (0, 0.985, -0.174) local) ----
	HelmSmoothed = FMath::FInterpTo(HelmSmoothed, FMath::Clamp(C.Steer, -1.f, 1.f), Dt, 9.f);
	const FQuat QHelm(FVector(0.f, 0.985f, -0.174f), -HelmSmoothed * 3.5f);
	if (BoatHelmPivot) BoatHelmPivot->SetRelativeRotation(QHelm);
	if (WhHelmPivot) WhHelmPivot->SetRelativeRotation(QHelm);

	// ---- radar mast: continuous slow sweep about local vertical ----
	RadarYaw += Dt * 1.35f;
	if (RadarYaw > 2.f * PI) RadarYaw -= 2.f * PI;
	if (BoatRadarPivot) BoatRadarPivot->SetRelativeRotation(FQuat(FVector(0, 0, 1), RadarYaw));

	// ---- stern flag: gentle sway (rest pose is already flying; keep |yaw| ≤ 0.35 rad) ----
	if (BoatFlagPivot)
	{
		const FQuat QFlagYaw(FVector(0, 0, 1), FMath::Sin(TNow * 2.6f) * 0.10f + 0.05f);
		const FQuat QFlagPitch(FVector(1, 0, 0), FMath::Sin(TNow * 4.1f) * 0.06f);
		BoatFlagPivot->SetRelativeRotation(QFlagYaw * QFlagPitch);
	}

	// ---- visibility: exterior in chase/close, wheelhouse in first person ----
	const bool bFp = (View == EShanhaiView::First);
	if (BoatExtGroup) BoatExtGroup->SetVisibility(!bFp, true);
	if (BoatIntGroup) BoatIntGroup->SetVisibility(bFp, true);
	if (WhLightA) WhLightA->SetVisibility(bFp);
	if (WhLightB) WhLightB->SetVisibility(bFp);
	if (WhLightC) WhLightC->SetVisibility(bFp);
}

// =====================================================================================================================
//  CANAL CAMERA: chase (boat rear high), close (high side-front 3/4), first person (inside wheelhouse)
// =====================================================================================================================
void AShanhaiGameMode::UpdateCanalCamera(float Dt)
{
	FCanalSim& C = Canal;
	if (!CameraActor)
	{
		return;
	}
	const FVector Pos3(C.Pos.X * 100.f, C.Pos.Y * 100.f, C.Heave * 100.f);
	const FVector F3(-FMath::Sin(C.Yaw), FMath::Cos(C.Yaw), 0.f);
	const FVector R3(-FMath::Cos(C.Yaw), -FMath::Sin(C.Yaw), 0.f); // 屏幕右方 = F.Right = (-cos, -sin)
	const FQuat QYaw(FVector(0, 0, 1), C.Yaw);
	const float SpeedNorm = FMath::Clamp(FMath::Abs(C.Speed) / 6.2f, 0.f, 1.f);
	const float TNow = (float)PlayTime;

	if (View == EShanhaiView::First)
	{
		// 驾驶舱眼位：Eye = local (0, -430, 430) cm（HELM 后方/上方，对应内舱 glTF (0, 4.13, -4.25)），看向船头方向。
		const float Shake = C.Shake;
		FVector LocalEye(0.f, -430.f, 430.f);
		LocalEye.X += FMath::Sin(TNow * 39.f) * (0.10f + SpeedNorm * 0.16f + Shake * 10.f);
		LocalEye.Z += FMath::Sin(TNow * 47.f + 1.2f) * (0.12f + SpeedNorm * 0.20f + Shake * 8.f) + FMath::Sin(TNow * 17.f) * SpeedNorm * 0.35f;
		const FVector Eye = Pos3 + QYaw.RotateVector(LocalEye);
		FVector LocalTarget(0.f, 2600.f, 250.f);
		LocalTarget.X += FMath::Sin(TNow * 0.60f) * 24.f;
		LocalTarget.Z += C.Pitch * 600.f;
		const FVector Target = Pos3 + QYaw.RotateVector(LocalTarget);
		const FRotator Base = (Target - Eye).Rotation();
		const FQuat QR = Base.Quaternion() * FQuat(FVector(0, 1, 0), -C.Roll * 0.65f + FMath::Sin(TNow * 31.f) * Shake * 0.035f);
		CameraActor->SetActorLocationAndRotation(Eye, QR);
		const float TargetFov = 88.f;
		CamFov = bCamInit ? FMath::FInterpTo(CamFov, TargetFov, Dt, 6.f) : TargetFov;
		CameraActor->GetCameraComponent()->SetFieldOfView(CamFov);
		bCamInit = true;
		CamPos = Eye;
		CamLook = Target;
		return;
	}

	FVector Desired, Look;
	float TargetFov;
	if (View == EShanhaiView::Chase)
	{
		// 追尾：船后 17.5–20.3m、高 10.8–11.7m，看向船前 12m / 高 2.6m。
		Desired = Pos3 - F3 * (1750.f + SpeedNorm * 280.f) + FVector(0.f, 0.f, 1080.f + SpeedNorm * 90.f) - R3 * (C.Steer * 70.f);
		Look = Pos3 + F3 * 1200.f + FVector(0.f, 0.f, 260.f);
		TargetFov = 79.f + SpeedNorm * 3.f;
	}
	else
	{
		// 近景 / 高位全景：左后上方（9.8m 后 / 8.8m 左 / 6m 高），越过船尾看舱楼与前方的桥。
		Desired = Pos3 - F3 * 980.f - R3 * 880.f + FVector(0.f, 0.f, 600.f);
		Look = Pos3 + F3 * 520.f + FVector(0.f, 0.f, 240.f);
		TargetFov = 64.f;
	}
	if (C.Shake > 0.001f)
	{
		const float Amp = C.Shake * 26.f;
		Desired += FVector(FMath::Sin(TNow * 73.f), FMath::Sin(TNow * 97.f), FMath::Sin(TNow * 59.f)) * Amp;
	}

	// 初次进入或自动脚本瞬移（>30m 跳变）时直接吸附，避免相机长距离滑行。
	if (!bCamInit || FVector::DistSquared(CamPos, Desired) > 9000000.f)
	{
		CamPos = Desired;
		CamLook = Look;
		CamFov = TargetFov;
		bCamInit = true;
	}
	CamPos = FMath::VInterpTo(CamPos, Desired, Dt, 3.2f);
	CamLook = FMath::VInterpTo(CamLook, Look, Dt, 5.5f);
	CamFov = FMath::FInterpTo(CamFov, TargetFov, Dt, 2.6f);
	CameraActor->SetActorLocationAndRotation(CamPos, (CamLook - CamPos).Rotation());
	CameraActor->GetCameraComponent()->SetFieldOfView(CamFov);
}
