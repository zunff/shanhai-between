// Copyright (c) 2026 Shanhai Between. All Rights Reserved.
// Scripted autopilot: real in-engine test drive + screenshot session for both chapters.

#include "ShanhaiGameMode.h"
#include "ShaderCompiler.h"
#include "HAL/PlatformMisc.h"
#include "Misc/Paths.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "UnrealClient.h"

void AShanhaiGameMode::UpdateAuto(float Dt)
{
	if (AutoScript == EAutoScript::None)
	{
		return;
	}
	if (!bShadersReady)
	{
		if (GShaderCompilingManager && GShaderCompilingManager->IsCompiling())
		{
			AutoStableT = 0.f;
			return;
		}
		AutoStableT += Dt;
		if (AutoStableT < 3.0f)
		{
			return;
		}
		bShadersReady = true;
		AutoStep = 0;
		AutoWait = 4.5f;
		AutoThrottle = 0.f; AutoBrake = 0.f; AutoSteer = 0.f; bAutoDrive = false;
		UE_LOG(LogTemp, Display, TEXT("[Shanhai] Autopilot ready (%s)"), *AutoName);
		return;
	}

	const bool bCompiling = GShaderCompilingManager && GShaderCompilingManager->IsCompiling();

	// -------- lane assist while playing (both chapters) --------
	if (State == EShanhaiState::Playing)
	{
		if (Mode == EShanhaiMode::Truck && bAutoDrive)
		{
			const FShanhaiRouteFrame F = TruckRoute.FrameAt(FMath::Min(Truck.S + 11.f, TruckRoute.Length - 4.f));
			const float DesiredYaw = F.Yaw - (Truck.Lateral - (bHighwayScene ? 2.35f : 1.85f)) * 0.050f;
			AutoSteer = FMath::Clamp(FMath::UnwindRadians(DesiredYaw - Truck.Yaw) * 3.2f - Truck.Steer * 0.35f, -0.9f, 0.9f);
			AutoThrottle = bCompiling ? 0.f : FMath::Clamp((((bHighwayScene ? 21.0f : 12.5f) + 1.0f * (float)Career.UpPower) - Truck.Speed) * 0.45f, 0.f, 1.f);
			AutoBrake = bCompiling ? 0.55f : 0.f;
			// M3 cargo 测试覆盖（仅 cargo 脚本把开关置 true；默认 false 时不改变上面任何行为）
			if (bAutoScriptedBrake) { AutoThrottle = 0.f; AutoBrake = 1.f; }
			else if (bAutoFullThrottle) { AutoThrottle = bCompiling ? 0.f : 1.f; AutoBrake = bCompiling ? 0.55f : 0.f; }
			// M5.2 DEF-01 cruise self-test（仅 cruise 脚本置 true）：保留循线方向盘，把油门/刹车交回 TickTruck 的巡航闭环。
			if (bAutoCruiseTest) { AutoThrottle = 0.f; AutoBrake = 0.f; }
		}
		else if (Mode == EShanhaiMode::Canal && bAutoDrive)
		{
			const float Len = CanalRoute.Length;
			const FShanhaiRouteFrame F = CanalRoute.FrameAt(FMath::Min(Canal.S + 12.f, Len - 6.f));
			const float DesiredYaw = F.Yaw - Canal.Lateral * 0.055f;
			AutoSteer = FMath::Clamp(FMath::UnwindRadians(DesiredYaw - Canal.Yaw) * 2.8f - Canal.Steer * 0.3f, -0.75f, 0.75f);
			AutoThrottle = bCompiling ? 0.f : FMath::Clamp((5.6f - Canal.Speed) * 0.7f, 0.f, 1.f);
			AutoBrake = bCompiling ? 0.6f : 0.f;
			// M5.2 DEF-01 cruise self-test（仅 cruise 脚本置 true）：循线只负责转舵，油门/刹车交回 TickCanal 的巡航闭环。
			if (bAutoCruiseTest) { AutoThrottle = 0.f; AutoBrake = 0.f; }
		}
		else if (bCompiling)
		{
			AutoThrottle = 0.f;
			if (Mode == EShanhaiMode::Truck) { AutoBrake = 0.45f; AutoSteer = 0.f; }
			else { AutoBrake = 0.5f; AutoSteer = 0.f; }
		}
		else
		{
			// scripted pose / waiting: always coast with clean pedals — a stale AutoBrake from an earlier shader-compile
			// pause would otherwise make a teleported truck roll backwards ("R 档") during held screenshots.
			AutoThrottle = 0.f; AutoBrake = 0.f; AutoSteer = 0.f;
		}
	}

	if (bCompiling)
	{
		AutoWait = FMath::Max(AutoWait, 0.5f);
		return;
	}
	if (AutoWait > 0.f)
	{
		AutoWait -= Dt;
		return;
	}

	// -------- helpers --------
	auto TruckToBay = [&]()
	{
		Truck.Hits = 0; Truck.Condition = 1.f; Truck.Speed = 0.f; Truck.Steer = 0.f;
		Truck.WheelSpin = 0.f; Truck.BodyRoll = 0.f; Truck.BodyPitch = 0.f; Truck.Shake = 0.f;
		Truck.TrailerYaw = TruckRoute.FrameAt(Truck.DropS).Yaw;
	};
	auto CanalTo = [&](float S, float Lat, float Speed, const FString& ViewName)
	{
		const FShanhaiRouteFrame F = CanalRoute.FrameAt(S);
		Canal.Pos = F.Pos + F.Right * Lat;
		Canal.Yaw = F.Yaw;
		Canal.S = S;
		Canal.Lateral = Lat;
		Canal.LateralVel = 0.f;
		Canal.Speed = Speed;
		Canal.Steer = 0.f;
		Canal.Shake = 0.f;
		Canal.Wake = 0.f;
		bCamInit = false;
		AutoSteer = 0.f;
		UE_LOG(LogTemp, Display, TEXT("[Shanhai] Canal seeks S=%.1f (%s)"), S, *ViewName);
	};
	// M3 cargo 测试：把车横向甩到护栏外（下一帧 TickTruck 的 |Lat|>Limit 触发既有 Hit）
	auto ScrapeTruckOnPurpose = [&]()
	{
		const float Limit = bHighwayScene ? 9.0f : (bCityScene ? 8.15f : 5.45f);
		const FShanhaiRouteFrame F = TruckRoute.FrameAt(Truck.S);
		Truck.Pos = F.Pos + F.Right * (Limit + 0.35f);
	};

	if (AutoScript == EAutoScript::Shots)
	{
		switch (AutoStep)
		{
		// ============================== MENU ==============================
		case 0:
			TakeShot(TEXT("ue-01-menu.png"));
			AutoWait = 0.9f;
			break;
		// ============================== TRUCK ==============================
		case 1:
			StartMode(EShanhaiMode::Truck);
			bAutoDrive = true;
			AutoWait = 2.0f;
			break;
		case 2:
			TakeShot(TEXT("ue-02-truck-start.png"));
			AutoWait = 0.9f;
			break;
		case 3:
			AutoWait = 4.4f;
			break;
		case 4:
			TakeShot(TEXT("ue-03-truck-chase.png"));
			AutoWait = 0.8f;
			break;
		case 5:
			CycleView(); // chase -> close
			AutoWait = 1.25f;
			break;
		case 6:
			TakeShot(TEXT("ue-04-truck-close.png"));
			AutoWait = 1.6f;
			break;
		case 7:
			CycleView(); // close -> first person
			AutoWait = 1.5f;
			break;
		case 8:
			TakeShot(TEXT("ue-05-truck-cab.png"));
			AutoWait = 1.7f;
			break;
		case 9:
		{
			CycleView(); // first person -> chase
			bAutoDrive = false; AutoThrottle = 0.f; AutoBrake = 0.f; AutoSteer = 0.f;
			const FShanhaiRouteFrame F = TruckRoute.FrameAt(Truck.DropS);
			Truck.Pos = F.Pos + F.Right * 1.88f;
			Truck.Yaw = F.Yaw; Truck.TrailerYaw = F.Yaw;
			Truck.S = Truck.DropS; Truck.Lateral = 1.88f;
			TruckToBay();
			bCamInit = false;
			AutoWait = 1.9f;
			break;
		}
		case 10:
			TakeShot(TEXT("ue-06-truck-bay.png"));
			AutoWait = 1.0f;
			break;
		case 11:
			FinishRun();
			AutoWait = 1.25f;
			break;
		case 12:
			TakeShot(TEXT("ue-07-truck-result.png"));
			AutoWait = 1.0f;
			break;
		case 13:
			ReturnToMenu();
			AutoWait = 1.8f;
			break;
		case 14:
			TakeShot(TEXT("ue-08-menu-again.png"));
			AutoWait = 0.9f;
			break;
		// ============================== CANAL ==============================
		case 15:
			StartMode(EShanhaiMode::Canal);
			bAutoDrive = true;
			AutoWait = 13.0f; // let async mesh-card builds settle before the first canal screenshot
			break;
		case 16:
			TakeShot(TEXT("ue-09-canal-start.png"));
			AutoWait = 0.9f;
			break;
		case 17:
			AutoWait = 2.8f;
			break;
		case 18:
			TakeShot(TEXT("ue-10-canal-chase.png"));
			AutoWait = 0.9f;
			break;
		case 19:
			CanalTo(Canal.StageS[0] - 13.f, 0.f, 5.4f, TEXT("tongji"));
			AutoWait = 2.8f;
			break;
		case 20:
			TakeShot(TEXT("ue-11-canal-tongji.png"));
			AutoWait = 0.9f;
			break;
		case 21:
			CycleView(); // chase -> close
			CanalTo(Canal.StageS[1] - 26.f, 0.f, 5.4f, TEXT("yanyu-close"));
			AutoWait = 2.6f;
			break;
		case 22:
			TakeShot(TEXT("ue-12-canal-yanyu.png"));
			AutoWait = 0.9f;
			break;
		case 23:
			CycleView(); // close -> first person
			CanalTo(Canal.StageS[1] - 8.f, 0.f, 5.2f, TEXT("yanyu-fp"));
			AutoWait = 2.6f;
			break;
		case 24:
			TakeShot(TEXT("ue-13-canal-fp-yanyu.png"));
			AutoWait = 0.9f;
			break;
		case 25:
			CycleView(); // first person -> chase
			CanalTo(Canal.StageS[2] - 13.f, 0.f, 5.4f, TEXT("hongqiao"));
			AutoWait = 2.8f;
			break;
		case 26:
			TakeShot(TEXT("ue-14-canal-hongqiao.png"));
			AutoWait = 0.9f;
			break;
		case 27:
			bAutoDrive = false; AutoThrottle = 0.f; AutoBrake = 0.f; AutoSteer = 0.f;
			CanalTo(Canal.DockS, 0.f, 0.f, TEXT("dock"));
			AutoWait = 1.8f;
			break;
		case 28:
			TakeShot(TEXT("ue-15-canal-dock.png"));
			AutoWait = 0.9f;
			break;
		case 29:
			FinishRun();
			AutoWait = 1.25f;
			break;
		case 30:
			TakeShot(TEXT("ue-16-canal-result.png"));
			AutoWait = 0.7f;
			break;
		default:
			UE_LOG(LogTemp, Display, TEXT("[Shanhai] Autopilot finished, exiting."));
			FPlatformMisc::RequestExit(false);
			break;
		}
		++AutoStep;
	}
	else if (AutoScript == EAutoScript::Test && AutoName == TEXT("cockpit"))
	{
		// dev helper: verify live mirrors, free-look yaw/pitch and the F4 seat panel in one short run
		switch (AutoStep)
		{
		case 0:
			StartMode(EShanhaiMode::Truck);
			bAutoDrive = true;
			AutoWait = 4.0f;
			break;
		case 1:
			View = EShanhaiView::First;
			bCamInit = false;
			if (TruckExtGroup) TruckExtGroup->SetVisibility(false, true);
			if (TrailerRoot) TrailerRoot->SetVisibility(true, true);
			if (TruckIntGroup) TruckIntGroup->SetVisibility(true, true);
			AutoWait = 2.6f;
			break;
		case 2:
			TakeShot(TEXT("ue-ck-01-fp.png"));
			AutoWait = 0.5f;
			break;
		case 3:
			LookYaw = -0.95f; LookPitch = 0.10f; // look left
			AutoWait = 0.7f;
			break;
		case 4:
			TakeShot(TEXT("ue-ck-02-lookleft.png"));
			AutoWait = 0.4f;
			break;
		case 5:
			LookYaw = 1.05f; LookPitch = -0.04f; // look right
			AutoWait = 0.7f;
			break;
		case 6:
			TakeShot(TEXT("ue-ck-03-lookright.png"));
			AutoWait = 0.4f;
			break;
		case 7:
			LookYaw = 0.f; LookPitch = 0.f; bSeatMenu = true; SeatSel = 2;
			AutoWait = 0.9f;
			break;
		case 8:
			TakeShot(TEXT("ue-ck-04-f4menu.png"));
			AutoWait = 0.4f;
			break;
		case 9:
			bSeatMenu = false; SeatFov = 94.f; SeatPitch = -9.5f; SeatForward = -8.f;
			AutoWait = 1.1f;
			break;
		case 10:
			TakeShot(TEXT("ue-ck-05-wide.png"));
			AutoWait = 0.4f;
			break;
		case 11:
			SeatFov = 80.f; SeatPitch = -6.8f; SeatForward = 0.f;
			AutoWait = 0.8f;
			break;
		default:
			FPlatformMisc::RequestExit(false);
			break;
		}
		++AutoStep;
	}

	else if (AutoScript == EAutoScript::Test && AutoName == TEXT("highway"))
	{
		// dev helper: run the HaiShan Expressway scene and grab showcase shots
		switch (AutoStep)
		{
		case 0:
			StartHighway();
			bAutoDrive = true;
			AutoWait = 12.0f;
			break;
		case 1:
			TakeShot(TEXT("ue-hw-01-chase.png"));
			AutoWait = 1.6f;
			break;
		case 2:
			View = EShanhaiView::First; bCamInit = false;
			if (TruckExtGroup) TruckExtGroup->SetVisibility(false, true);
			if (TrailerRoot) TrailerRoot->SetVisibility(true, true);
			if (TruckIntGroup) TruckIntGroup->SetVisibility(true, true);
			AutoWait = 2.4f;
			break;
		case 3:
			TakeShot(TEXT("ue-hw-02-cockpit.png"));
			AutoWait = 0.6f;
			break;
		case 4:
			View = EShanhaiView::Close; bCamInit = false;
			AutoWait = 1.8f;
			break;
		case 5:
			TakeShot(TEXT("ue-hw-03-close.png"));
			AutoWait = 0.6f;
			break;
		case 6:
			View = EShanhaiView::Chase; bCamInit = false;
			AutoWait = 1.2f;
			break;
		case 7:
			TakeShot(TEXT("ue-hw-04-chase2.png"));
			AutoWait = 0.5f;
			break;
		case 8:
			bAutoDrive = false; AutoThrottle = 0.f; AutoBrake = 0.f; AutoSteer = 0.f;
			{
				const FShanhaiRouteFrame F = TruckRoute.FrameAt(Truck.DropS);
				Truck.Pos = F.Pos + F.Right * 3.0f;
				Truck.Yaw = F.Yaw; Truck.TrailerYaw = F.Yaw;
				Truck.S = Truck.DropS; Truck.Lateral = 3.0f; Truck.Speed = 0.f;
			}
			TruckToBay();
			bCamInit = false;
			AutoWait = 1.9f;
			break;
		case 9:
			TakeShot(TEXT("ue-hw-05-bay.png"));
			AutoWait = 0.6f;
			break;
		case 10:
			FinishRun();
			AutoWait = 1.25f;
			break;
		case 11:
			TakeShot(TEXT("ue-hw-06-result.png"));
			AutoWait = 0.8f;
			break;
		default:
			FPlatformMisc::RequestExit(false);
			break;
		}
		++AutoStep;
	}

	else if (AutoScript == EAutoScript::Test && AutoName == TEXT("weather"))
	{
		// M2.1 showcase: garage weather chip -> noon / overcast rain / night / dusk on the expressway
		switch (AutoStep)
		{
		case 0:
			EnterGarage();
			CycleWeather(); // 0 -> 1 noon
			AutoWait = 1.8f;
			break;
		case 1:
			TakeShot(TEXT("ue-wx-00-garage-noon.png"));
			AutoWait = 0.6f;
			break;
		case 2:
			StartHighway();
			bAutoDrive = true;
			AutoWait = 5.0f;
			break;
		case 3:
			TakeShot(TEXT("ue-wx-01-noon.png"));
			AutoWait = 0.6f;
			break;
		case 4:
			Career.Weather = 2; ApplyMood(EShanhaiMode::Truck);
			AutoWait = 1.4f;
			break;
		case 5:
			TakeShot(TEXT("ue-wx-02-overcast.png"));
			AutoWait = 0.6f;
			break;
		case 6:
			Career.Weather = 3; ApplyMood(EShanhaiMode::Truck);
			AutoWait = 1.4f;
			break;
		case 7:
			TakeShot(TEXT("ue-wx-03-night.png"));
			AutoWait = 0.6f;
			break;
		case 8:
			View = EShanhaiView::First; bCamInit = false;
			if (TruckExtGroup) TruckExtGroup->SetVisibility(false, true);
			if (TrailerRoot) TrailerRoot->SetVisibility(true, true);
			if (TruckIntGroup) TruckIntGroup->SetVisibility(true, true);
			AutoWait = 2.0f;
			break;
		case 9:
			TakeShot(TEXT("ue-wx-04-night-cockpit.png"));
			AutoWait = 0.6f;
			break;
		case 10:
			Career.Weather = 0; ApplyMood(EShanhaiMode::Truck);
			SaveCareer(TEXT("weather_script")); // M5.2 DEF-04: toast on failure
			AutoWait = 1.6f;
			break;
		case 11:
			TakeShot(TEXT("ue-wx-05-dusk.png"));
			AutoWait = 0.5f;
			break;
		default:
			FPlatformMisc::RequestExit(false);
			break;
		}
		++AutoStep;
	}
	else if (AutoScript == EAutoScript::Test && AutoName == TEXT("coast"))
	{
		// M2.2 showcase: 5-contract board -> coastal contract -> chase/cockpit/close -> bay -> settle
		switch (AutoStep)
		{
		case 0:
			EnterGarage();
			GarageSel = 4;
			AutoWait = 1.8f;
			break;
		case 1:
			TakeShot(TEXT("ue-co-00-board.png"));
			AutoWait = 0.7f;
			break;
		case 2:
			StartContract(TEXT("coast_run"));
			bAutoDrive = true;
			AutoWait = 7.0f;
			break;
		case 3:
			TakeShot(TEXT("ue-co-01-chase.png"));
			AutoWait = 0.7f;
			break;
		case 4:
			View = EShanhaiView::Close; bCamInit = false;
			AutoWait = 2.0f;
			break;
		case 5:
			TakeShot(TEXT("ue-co-02-close.png"));
			AutoWait = 0.7f;
			break;
		case 6:
			View = EShanhaiView::First; bCamInit = false;
			if (TruckExtGroup) TruckExtGroup->SetVisibility(false, true);
			if (TrailerRoot) TrailerRoot->SetVisibility(true, true);
			if (TruckIntGroup) TruckIntGroup->SetVisibility(true, true);
			AutoWait = 2.4f;
			break;
		case 7:
			TakeShot(TEXT("ue-co-03-cockpit.png"));
			AutoWait = 0.7f;
			break;
		case 8:
			View = EShanhaiView::Chase; bCamInit = false;
			bAutoDrive = false; AutoThrottle = 0.f; AutoBrake = 0.f; AutoSteer = 0.f;
			{
				const FShanhaiRouteFrame F = TruckRoute.FrameAt(Truck.DropS);
				Truck.Pos = F.Pos + F.Right * 1.88f;
				Truck.Yaw = F.Yaw; Truck.TrailerYaw = F.Yaw;
				Truck.S = Truck.DropS; Truck.Lateral = 1.88f; Truck.Speed = 0.f;
			}
			TruckToBay();
			bCamInit = false;
			AutoWait = 1.9f;
			break;
		case 9:
			TakeShot(TEXT("ue-co-04-bay.png"));
			AutoWait = 0.6f;
			break;
		case 10:
			FinishRun();
			AutoWait = 1.5f;
			break;
		case 11:
			TakeShot(TEXT("ue-co-05-result.png"));
			AutoWait = 0.6f;
			break;
		default:
			FPlatformMisc::RequestExit(false);
			break;
		}
		++AutoStep;
	}
	else if (AutoScript == EAutoScript::Test && AutoName == TEXT("garage"))
	{
		// M1.2/M1.3 showcase: garage hub -> select contract -> locked hw_night toast -> start hw_express -> settle -> back to garage
		switch (AutoStep)
		{
		case 0:
			EnterGarage();
			AutoWait = 1.8f;
			break;
		case 1:
			TakeShot(TEXT("ue-gr-01-garage.png"));
			AutoWait = 0.7f;
			break;
		case 2:
			GarageSel = 1;
			AutoWait = 0.8f;
			break;
		case 3:
			TakeShot(TEXT("ue-gr-02-garage-sel.png"));
			AutoWait = 0.6f;
			break;
		case 4:
			GarageSel = 3;
			AutoWait = 0.4f;
			break;
		case 5:
			StartContract(TEXT("hw_night")); // locked at Lv.1 -> toast
			AutoWait = 1.3f;
			break;
		case 6:
			TakeShot(TEXT("ue-gr-03-locked.png"));
			AutoWait = 0.6f;
			break;
		case 7:
			StartContract(TEXT("hw_express"));
			bAutoDrive = true;
			AutoWait = 3.2f;
			break;
		case 8:
			TakeShot(TEXT("ue-gr-04-contract-drive.png"));
			bAutoDrive = false; AutoThrottle = 0.f; AutoBrake = 0.f; AutoSteer = 0.f;
			AutoWait = 0.7f;
			break;
		case 9:
			FinishRun();
			AutoWait = 1.5f;
			break;
		case 10:
			TakeShot(TEXT("ue-gr-05-result.png"));
			AutoWait = 0.7f;
			break;
		case 11:
			EnterGarage();
			AutoWait = 1.8f;
			break;
		case 12:
			GarageSel = 0;
			AutoWait = 0.7f;
			break;
		case 13:
			TakeShot(TEXT("ue-gr-06-garage-after.png"));
			AutoWait = 0.6f;
			break;
		case 14:
			BuyInvestment(0); // 动力升级 Lv.1
			AutoWait = 0.5f;
			break;
		case 15:
			BuyInvestment(3); // 第二车库
			AutoWait = 0.5f;
			break;
		case 16:
			BuyInvestment(4); // 雇司机
			AutoWait = 1.0f;
			break;
		case 17:
			TakeShot(TEXT("ue-gr-07-invest.png"));
			AutoWait = 0.7f;
			break;
		case 18:
			StartContract(TEXT("hw_express"));
			bAutoDrive = true;
			AutoWait = 3.2f;
			break;
		case 19:
			TakeShot(TEXT("ue-gr-08-contract2-drive.png"));
			bAutoDrive = false; AutoThrottle = 0.f; AutoBrake = 0.f; AutoSteer = 0.f;
			AutoWait = 0.5f;
			break;
		case 20:
			FinishRun();
			AutoWait = 1.5f;
			break;
		case 21:
			TakeShot(TEXT("ue-gr-09-invested-result.png"));
			AutoWait = 0.6f;
			break;
		case 22:
			EnterGarage();
			AutoWait = 1.8f;
			break;
		case 23:
			TakeShot(TEXT("ue-gr-10-garage-invested.png"));
			AutoWait = 0.6f;
			break;
		case 24:
			OpenLedger();
			AutoWait = 1.2f;
			break;
		case 25:
			TakeShot(TEXT("ue-lg-01-ledger.png"));
			AutoWait = 0.6f;
			break;
		case 26:
			CycleBrand();
			CycleCompanyName();
			AutoWait = 0.9f;
			break;
		case 27:
			TakeShot(TEXT("ue-lg-02-brand.png"));
			AutoWait = 0.6f;
			break;
		case 28:
			CloseLedger();
			AutoWait = 1.0f;
			break;
		case 29:
			TakeShot(TEXT("ue-lg-03-garage-brand.png"));
			AutoWait = 0.5f;
			break;
		case 30:
			OpenMap();
			AutoWait = 1.0f;
			break;
		case 31:
			TakeShot(TEXT("ue-map-01-routes.png"));
			AutoWait = 0.6f;
			break;
		case 32:
			CloseMap();
			AutoWait = 0.8f;
			break;
		default:
			FPlatformMisc::RequestExit(false);
			break;
		}
		++AutoStep;
	}
	else if (AutoScript == EAutoScript::Test && AutoName == TEXT("city"))
	{
		// M2.3 showcase: 6-contract board → 山海城配 → 山海城 gate → 中心大道 / 山海中心 → close-up → cockpit →
		// 滨江大道 riverside → night boulevard → night river skyline → 城配月台 bay → result → route map.
		auto CityTo = [&](float S, float Lat, float Speed)
		{
			const FShanhaiRouteFrame F = TruckRoute.FrameAt(S);
			Truck.Pos = F.Pos + F.Right * Lat;
			Truck.Yaw = F.Yaw; Truck.TrailerYaw = F.Yaw;
			Truck.S = S; Truck.Lateral = Lat; Truck.Speed = Speed; Truck.Steer = 0.f;
			Truck.Shake = 0.f; Truck.BodyRoll = 0.f; Truck.BodyPitch = 0.f;
			AutoThrottle = 0.f; AutoBrake = 0.f; AutoSteer = 0.f;
			bCamInit = false;
		};
		auto CityCruise = [&](float S, float Speed, float Wait)
		{
			bAutoDrive = true;
			CityTo(S, 1.85f, Speed);
			AutoWait = Wait;
		};
		switch (AutoStep)
		{
		case 0:
			EnterGarage();
			GarageSel = 5; // 山海城配 · 早班鲜达 (6th row)
			AutoWait = 2.0f;
			break;
		case 1:
			TakeShot(TEXT("ue-ct-00-board.png"));
			AutoWait = 0.7f;
			break;
		case 2:
			StartContract(TEXT("city_run"));
			bAutoDrive = true;
			AutoWait = 5.6f; // roll down 中心大道 toward the 山海城 gate
			break;
		case 3:
			TakeShot(TEXT("ue-ct-01-chase.png"));
			AutoWait = 0.7f;
			break;
		case 4:
			CityCruise(236.f, 10.5f, 1.9f); // approaching 市民广场 / 山海中心 tower: shop rows both sides + city square
			break;
		case 5:
			TakeShot(TEXT("ue-ct-02-street.png"));
			AutoWait = 0.7f;
			break;
		case 6:
			bAutoDrive = false;
			CityTo(360.f, 1.85f, 0.f); // approaching the 中心大道 × 滨江大道 crossing for the close-up / cockpit shots
			AutoWait = 0.7f;
			break;
		case 7:
			View = EShanhaiView::Close; bCamInit = false;
			AutoWait = 2.0f;
			break;
		case 8:
			TakeShot(TEXT("ue-ct-03-close.png"));
			AutoWait = 0.7f;
			break;
		case 9:
			View = EShanhaiView::First;
			if (TruckExtGroup) TruckExtGroup->SetVisibility(false, true);
			if (TrailerRoot) TrailerRoot->SetVisibility(true, true);
			if (TruckIntGroup) TruckIntGroup->SetVisibility(true, true);
			CityTo(360.f, 1.85f, 7.0f); // roll toward the crossing in gear so the cockpit shot shows ~20 km/h in D4/D5
			AutoWait = 2.4f;
			break;
		case 10:
			TakeShot(TEXT("ue-ct-04-cockpit.png"));
			AutoWait = 0.7f;
			break;
		case 11:
			View = EShanhaiView::Chase; bCamInit = false;
			if (TruckExtGroup) TruckExtGroup->SetVisibility(true, true);
			if (TruckIntGroup) TruckIntGroup->SetVisibility(false, true);
			CityCruise(536.f, 11.2f, 2.0f); // 滨江大道: 滨江码头 pavilion, willows, river, far-bank skyline
			break;
		case 12:
			TakeShot(TEXT("ue-ct-05-river.png"));
			AutoWait = 0.7f;
			break;
		case 13:
			// night boulevard: driving in gear, lit shop rows, warm lamp pools, tower billboard & crown
			Career.Weather = 3; ApplyMood(EShanhaiMode::Truck);
			CityCruise(344.f, 11.5f, 2.0f);
			break;
		case 14:
			TakeShot(TEXT("ue-ct-06-night.png"));
			AutoWait = 0.7f;
			break;
		case 15:
			// night riverside: willows, lamp pools, lit far-bank skyline, moored cruise boat
			CityCruise(606.f, 11.5f, 2.0f);
			break;
		case 16:
			TakeShot(TEXT("ue-ct-07-night-river.png"));
			AutoWait = 0.7f;
			break;
		case 17:
			Career.Weather = 0; ApplyMood(EShanhaiMode::Truck);
			bAutoDrive = false;
			CityTo(Truck.DropS, 6.6f, 0.f); // right-lane 城配月台 beside 滨江生鲜
			TruckToBay();
			bCamInit = false;
			View = EShanhaiView::Chase;
			AutoWait = 2.0f;
			break;
		case 18:
			TakeShot(TEXT("ue-ct-08-bay.png"));
			AutoWait = 0.7f;
			break;
		case 19:
			FinishRun();
			AutoWait = 1.5f;
			break;
		case 20:
			TakeShot(TEXT("ue-ct-09-result.png"));
			AutoWait = 0.6f;
			break;
		case 21:
			EnterGarage();
			OpenMap();
			MapHover = 5; // hover the 山海城配 pill / city nodes for the map showcase
			AutoWait = 1.7f;
			break;
		case 22:
			TakeShot(TEXT("ue-ct-10-map.png"));
			AutoWait = 0.6f;
			break;
		default:
			FPlatformMisc::RequestExit(false);
			break;
		}
		++AutoStep;
	}
	else if (AutoScript == EAutoScript::Test && AutoName == TEXT("cargo"))
	{
		// M3 货损验收：合同板货类 → 洁净(温控) → 急刹(易碎) → 三撞重损(易碎) → 全油门超速轻损(温控)
		// 期望日志见 docs/DESIGN_M3_CARGO.md §7.3（干净档逐字；旧档看 R 表不变量）。
		switch (AutoStep)
		{
		// ---- 0–1：合同板（货类前缀 + 底部规则行）；GarageSel=0 选山路冷链 ----
		case 0: EnterGarage(); GarageSel = 0; AutoWait = 1.8f; break;
		case 1: TakeShot(TEXT("ue-cg-00-board.png")); AutoWait = 0.7f; break;

		// ---- A 洁净：mtn_cold（温控）普通自动巡航 4.2 s；不超速/不急刹/不撞 ----
		// 期望：cargo=100 cargoGrade=0 cargoPenalty=0 cargoOver=0.0；S；丝滑抵达
		case 2: StartContract(TEXT("mtn_cold")); bAutoDrive = true; bAutoFullThrottle = false; bAutoScriptedBrake = false; AutoWait = 4.2f; break;
		case 3: TakeShot(TEXT("ue-cg-01-hud-clean.png")); AutoWait = 0.5f; break;
		case 4: FinishRun(); AutoWait = 1.4f; break;
		case 5: TakeShot(TEXT("ue-cg-02-result-clean.png")); AutoWait = 0.7f; break;

		// ---- B 急刹：hw_express（易碎）自动加速 3.0 s 后满刹车 0.60 s → t≈3.30 触发 1 次 −6 → 94 完好 / S / 不扣款 ----
		case 6: StartContract(TEXT("hw_express")); bAutoDrive = true; bAutoFullThrottle = false; bAutoScriptedBrake = false; AutoWait = 3.0f; break;
		case 7: bAutoScriptedBrake = true; AutoWait = 0.60f; break;
		case 8: TakeShot(TEXT("ue-cg-03-hud-brake.png")); bAutoScriptedBrake = false; AutoWait = 0.45f; break;
		case 9: FinishRun(); AutoWait = 1.4f; break;
		case 10: TakeShot(TEXT("ue-cg-04-result-brake.png")); AutoWait = 0.7f; break;

		// ---- C 三撞重损：hw_express，t=3.0 / 4.8 / 6.6 s 各甩出护栏 1 次 → 3×−20 → 40 重损 / B / 扣 525 ----
		case 11: StartContract(TEXT("hw_express")); bAutoDrive = true; bAutoFullThrottle = false; bAutoScriptedBrake = false; AutoWait = 3.0f; break;
		case 12: ScrapeTruckOnPurpose(); AutoWait = 1.8f; break;
		case 13: ScrapeTruckOnPurpose(); AutoWait = 1.8f; break;
		case 14: ScrapeTruckOnPurpose(); AutoWait = 0.7f; break;
		case 15: TakeShot(TEXT("ue-cg-05-hud-heavy.png")); AutoWait = 0.5f; break;
		case 16: FinishRun(); AutoWait = 1.4f; break;
		case 17: TakeShot(TEXT("ue-cg-06-result-heavy.png")); AutoWait = 0.7f; break;

		// ---- D 超速轻损：mtn_cold 全油门 + lane assist 13.5 s → 超速 ~4.2 s → −12.6 → 87 轻损 / A / 扣 168 ----
		case 18: StartContract(TEXT("mtn_cold")); bAutoDrive = true; bAutoFullThrottle = true; AutoWait = 13.5f; break;
		case 19: TakeShot(TEXT("ue-cg-07-hud-overspeed.png")); bAutoFullThrottle = false; AutoWait = 0.f; break;
		case 20: FinishRun(); AutoWait = 1.4f; break;
		case 21: TakeShot(TEXT("ue-cg-08-result-overspeed.png")); AutoWait = 0.7f; break;

		default:
			UE_LOG(LogTemp, Display, TEXT("[Shanhai] Autopilot finished, exiting."));
			FPlatformMisc::RequestExit(false);
			break;
		}
		++AutoStep;
	}

	// ============================== M5.2 DEF-01 CRUISE SELF-TEST ==============================
	// -ShanhaiScript=cruise：验证 F 巡航接到 Truck.bCruise / Canal.bCruise 之后的闭环（脚本不走 ReadInput，
	// 由脚本直接置 bCruise=true 模拟「按键已切换」；按键边沿→ToggleCruise 的映射见 ReadInput 代码审查/README）。
	// 卡车：高速起步 13.5 m/s 开巡航 → 应稳定在 ~14 m/s（≈50 km/h）→ 置 bCruise=false → 2 s 内明显减速；
	// 运河：从 0 给巡航 → 应稳定在 5.2–5.6 m/s → 置 bCruise=false → 2 s 内明显减速。循线只保方向（bAutoCruiseTest）。
	else if (AutoScript == EAutoScript::Test && AutoName == TEXT("cruise"))
	{
		auto LogCruise = [&](const TCHAR* Tag)
		{
			if (Mode == EShanhaiMode::Truck)
			{
				UE_LOG(LogTemp, Display, TEXT("[Shanhai] CruiseCheck mode=Truck tag=%s speed=%.2f kmh=%.1f cruise=%d hits=%d s=%.1f"), Tag, Truck.Speed, Truck.Speed * 3.6f, Truck.bCruise ? 1 : 0, Truck.Hits, Truck.S);
			}
			else
			{
				UE_LOG(LogTemp, Display, TEXT("[Shanhai] CruiseCheck mode=Canal tag=%s speed=%.2f kmh=%.1f cruise=%d hits=%d s=%.1f"), Tag, Canal.Speed, Canal.Speed * 3.6f, Canal.bCruise ? 1 : 0, Canal.Hits, Canal.S);
			}
		};
		switch (AutoStep)
		{
		case 0: // truck: engaging from 13.5 m/s (below the 14 m/s set speed)
			StartHighway();
			bAutoDrive = true; bAutoCruiseTest = true;
			Truck.Speed = 13.5f; Truck.bCruise = true;
			LogCruise(TEXT("truck_engage"));
			AutoWait = 4.0f;
			break;
		case 1: LogCruise(TEXT("truck_hold_4.0s")); AutoWait = 1.5f; break;
		case 2: LogCruise(TEXT("truck_hold_5.5s")); AutoWait = 1.5f; break;
		case 3: LogCruise(TEXT("truck_hold_7.0s"));
			Truck.bCruise = false; // simulate F-off / governor released: truck must coast down on drag
			AutoWait = 2.0f;
			break;
		case 4: LogCruise(TEXT("truck_released_2.0s")); AutoWait = 1.0f; break;
		case 5: LogCruise(TEXT("truck_released_3.0s"));
			StartMode(EShanhaiMode::Canal); // resets Canal (bCruise=false), then engage from rest
			bAutoDrive = true; bAutoCruiseTest = true;
			Canal.Speed = 0.f; Canal.bCruise = true;
			LogCruise(TEXT("canal_engage"));
			AutoWait = 7.0f;
			break;
		case 6: LogCruise(TEXT("canal_hold_7.0s")); AutoWait = 1.5f; break;
		case 7: LogCruise(TEXT("canal_hold_8.5s")); AutoWait = 1.5f; break;
		case 8: LogCruise(TEXT("canal_hold_10.0s"));
			Canal.bCruise = false; // release: boat must slow down on water drag
			AutoWait = 2.0f;
			break;
		case 9: LogCruise(TEXT("canal_released_2.0s")); AutoWait = 1.0f; break;
		case 10: LogCruise(TEXT("canal_released_3.0s")); AutoWait = 0.4f; break;
		default:
			UE_LOG(LogTemp, Display, TEXT("[Shanhai] CruiseCheck done"));
			FPlatformMisc::RequestExit(false);
			break;
		}
		++AutoStep;
	}

	// ============================== M4.1 BENCH ==============================
	// -ShanhaiScript=bench : 3 scenes x 3 presets x BenchRepeats, BenchSampleSeconds sample after a 2.5 s warm-up.
	// AutoStep carries the phase; this branch drives AutoStep itself -> NO trailing "++AutoStep;" here.
	else if (AutoScript == EAutoScript::Test && AutoName == TEXT("bench"))
	{
		switch (AutoStep)
		{
		case 0:
		{
			static const TCHAR* const SceneNames[3] = { TEXT("highway"), TEXT("city"), TEXT("canal") };
			// Optional A/B filter (-ShanhaiBenchScene=highway -ShanhaiBenchPreset=high): skip non-matching tasks.
			int32 SceneIdx = 0;
			int32 Preset = 0;
			for (;;)
			{
				if (BenchTask >= 9 * BenchRepeats) { AutoStep = 4; break; }
				SceneIdx = (BenchTask / 3) % 3; // 0 highway, 1 city, 2 canal
				Preset = BenchTask % 3;         // 0 High, 1 Medium, 2 Low
				const bool bSceneOk = BenchOnlyScene.IsEmpty() || FString(SceneNames[SceneIdx]).Equals(BenchOnlyScene, ESearchCase::IgnoreCase);
				const bool bPresetOk = BenchOnlyPreset.IsEmpty() || FShanhaiBench::PresetName(Preset).Equals(BenchOnlyPreset, ESearchCase::IgnoreCase);
				if (bSceneOk && bPresetOk) { break; }
				++BenchTask;
			}
			if (AutoStep == 4) { break; } // no matching task left -> default branch exits next frame
			if (BenchTask == 0)
			{
				if (GEngine && GEngine->GameViewport && GEngine->GameViewport->Viewport)
				{
					const FIntPoint ViewSize = GEngine->GameViewport->Viewport->GetSizeXY();
					UE_LOG(LogTemp, Display, TEXT("[Shanhai][Bench] VIEWPORT res=%dx%d"), ViewSize.X, ViewSize.Y);
				}
			}
			BenchRun = BenchTask / 9 + 1;               // repeat 1..BenchRepeats
			const FString SceneName(SceneNames[SceneIdx]);
			BenchPendingPreset = FShanhaiBench::PresetName(Preset);
			BenchPendingLabel = FString::Printf(TEXT("%s/%s/run%d"), *SceneName, *BenchPendingPreset, BenchRun);

			// Present the player's original weather for the Start* call (in case a fallback StartContract saves),
			// then force the measurement weather in memory only (restored on exit; bench never saves progress).
			Career.Weather = BenchSavedWeather;
			bAutoDrive = true;
			const double BuildStart = FShanhaiBench::NowSeconds();
			if (SceneIdx == 0) { StartHighway(); }
			else if (SceneIdx == 1) { StartCity(); }
			else { StartMode(EShanhaiMode::Canal); }
			const double BuildMs = (FShanhaiBench::NowSeconds() - BuildStart) * 1000.0;

			// Fixed weather 0 (truck/city: golden hour; canal: afternoon), chase camera, no screenshots.
			Career.Weather = 0;
			ApplyMood(Mode);
			View = EShanhaiView::Chase;
			bCamInit = false;

			// Apply the quality tier + uncapped frame rate; the prelude's compile gate freezes AutoWait while shaders
			// compile, so the 2.5 s warm-up really starts after compilation has finished.
			Bench.ApplyPreset(GetWorld(), Preset);
			GEngine->Exec(GetWorld(), TEXT("r.VSync 0"));
			GEngine->Exec(GetWorld(), TEXT("t.MaxFPS 0"));
			UE_LOG(LogTemp, Display, TEXT("[Shanhai][Bench] BUILD scene=%s preset=%s run=%d buildMs=%.1f"),
				*SceneName, *BenchPendingPreset, BenchRun, BuildMs);

			AutoWait = 2.5f;
			AutoStep = 1;
			break;
		}
		case 1:
			// Warm-up done: open the sampling window. Tick() calls Bench.Sample() after RefreshUi() every frame.
			Bench.Begin(BenchPendingLabel, BenchPendingPreset);
			AutoStep = 2;
			break;
		case 2:
			if (Bench.GetElapsedSeconds() >= BenchSampleSeconds)
			{
				Bench.End();
				Bench.LogSummary();
				Bench.WriteReport();
				{
					const float SNow = (Mode == EShanhaiMode::Truck) ? Truck.S : Canal.S;
					const float VNow = (Mode == EShanhaiMode::Truck) ? Truck.Speed : Canal.Speed;
					UE_LOG(LogTemp, Display, TEXT("[Shanhai][Bench] STATE label=%s mode=%d s=%.1f speedMs=%.1f state=%d"),
						*BenchPendingLabel, (int32)Mode, SNow, VNow, (int32)State);
				}
				AutoWait = 0.75f;
				AutoStep = 3;
			}
			break;
		case 3:
			++BenchTask;
			AutoStep = (BenchTask >= 9 * BenchRepeats) ? 4 : 0;
			break;
		default:
			Career.Weather = BenchSavedWeather; // in-memory only (no Save); process exits below
			FPlatformMisc::RequestExit(false);
			break;
		}
	}

}
