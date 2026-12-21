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

	// -------- lane assist while playing (truck scripts; the canal branch is kept only for the paused side route) --------
	if (State == EShanhaiState::Playing)
	{
		if (Mode == EShanhaiMode::Truck && bAutoDrive)
		{
			const FShanhaiRouteFrame F = TruckRoute.FrameAt(FMath::Min(Truck.S + 11.f, TruckRoute.Length - 4.f));
			// M3.1 traffic self-test: only the `traffic` script overrides the lane / target speed (chase a slow car in its
			// lane, or drive in the oncoming lane). Every other script keeps the exact original lane-assist targets.
			const float LaneTarget = bAutoTrafficTest ? AutoTrafficLane : (bHighwayScene ? 2.35f : 1.85f);
			const float SpeedTarget = bAutoTrafficTest ? AutoTrafficSpeed : ((bHighwayScene ? 21.0f : 12.5f) + 1.0f * (float)Career.UpPower);
			const float DesiredYaw = F.Yaw - (Truck.Lateral - LaneTarget) * 0.050f;
			AutoSteer = FMath::Clamp(FMath::UnwindRadians(DesiredYaw - Truck.Yaw) * 3.2f - Truck.Steer * 0.35f, -0.9f, 0.9f);
			AutoThrottle = bCompiling ? 0.f : FMath::Clamp((SpeedTarget - Truck.Speed) * 0.45f, 0.f, 1.f);
			AutoBrake = bCompiling ? 0.55f : 0.f;
			// M3 cargo 测试覆盖（仅 cargo 脚本把开关置 true；默认 false 时不改变上面任何行为）
			if (bAutoScriptedBrake) { AutoThrottle = 0.f; AutoBrake = 1.f; }
			else if (bAutoFullThrottle) { AutoThrottle = bCompiling ? 0.f : 1.f; AutoBrake = bCompiling ? 0.55f : 0.f; }
			// M5.2 DEF-01 cruise self-test（仅 cruise 脚本置 true）：保留循线方向盘，把油门/刹车交回 TickTruck 的巡航闭环。
			if (bAutoCruiseTest) { AutoThrottle = 0.f; AutoBrake = 0.f; }
		}
		else if (Mode == EShanhaiMode::Canal && bAutoDrive)
		{
			// 运河为「保留支线 · 暂停迭代」（用户 2026-12-21 决定）：shots / cruise / bench 均已去运河化，当前没有任何自动脚本
			// 会进入 Canal；这段循线只为将来恢复支线时复用，不影响任何卡车脚本。
			const float Len = CanalRoute.Length;
			const FShanhaiRouteFrame F = CanalRoute.FrameAt(FMath::Min(Canal.S + 12.f, Len - 6.f));
			const float DesiredYaw = F.Yaw - Canal.Lateral * 0.055f;
			AutoSteer = FMath::Clamp(FMath::UnwindRadians(DesiredYaw - Canal.Yaw) * 2.8f - Canal.Steer * 0.3f, -0.75f, 0.75f);
			AutoThrottle = bCompiling ? 0.f : FMath::Clamp((5.6f - Canal.Speed) * 0.7f, 0.f, 1.f);
			AutoBrake = bCompiling ? 0.6f : 0.f;
			// M5.2 DEF-01: 若将来自动巡航恢复运河，同样由 bAutoCruiseTest 把油门/刹车交回 TickCanal 的巡航闭环。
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
	// M3 cargo 测试：把车横向甩到护栏外（下一帧 TickTruck 的 |Lat|>Limit 触发既有 Hit）
	auto ScrapeTruckOnPurpose = [&]()
	{
		const float Limit = bHighwayScene ? 9.0f : (bCityScene ? 8.15f : 5.45f);
		const FShanhaiRouteFrame F = TruckRoute.FrameAt(Truck.S);
		Truck.Pos = F.Pos + F.Right * (Limit + 0.35f);
	};

	if (AutoScript == EAutoScript::Shots)
	{
		// 2026-12-21（用户决定：运河/船先不做）：shots 只跑**卡车山路 8 张** ue-01-menu … ue-08-menu-again；原运河段
		// （ue-09…ue-16 + CanalTo 瞬移）已删除，docs/screenshots/09–16 仅作「保留支线」历史图留存，不再由脚本生成。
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
	else if (AutoScript == EAutoScript::Test && AutoName == TEXT("villages"))
	{
		// task-28 showcase: Megascans scanned coastal fishing village (B1+B2+boat/station props) + mountain-road tea shed &
		// shrine (C1+C2+stone lanterns+props). No FinishRun / no settlement: the caller restores the save afterwards.
		// Mountain: 3 shots (ue-sc-00..02); Coast: 3 shots (ue-sc-03..05). docs/screenshots 100..103 map from these.
		auto TourTo = [&](float S, float Lat, float Speed, float YawOffDeg = 0.f)
		{
			const FShanhaiRouteFrame F = TruckRoute.FrameAt(S);
			Truck.Pos = F.Pos + F.Right * Lat;
			Truck.Yaw = F.Yaw + FMath::DegreesToRadians(YawOffDeg); Truck.TrailerYaw = Truck.Yaw;
			Truck.S = S; Truck.Lateral = Lat; Truck.Speed = Speed; Truck.Steer = 0.f;
			Truck.Shake = 0.f; Truck.BodyRoll = 0.f; Truck.BodyPitch = 0.f;
			AutoThrottle = 0.f; AutoBrake = 0.f; AutoSteer = 0.f;
			bCamInit = false;
		};
		switch (AutoStep)
		{
		case 0:
			StartMode(EShanhaiMode::Truck);
			bAutoDrive = false;
			AutoWait = 4.8f; // warm-up: scanned PBR textures / shaders
			break;
		case 1:
			View = EShanhaiView::Chase;
			TourTo(121.5f, 1.85f, 0.f, 22.f); // approach: truck yawed 22 deg right so the chase camera frames the tea shed (S 127.7..133.3)
			AutoWait = 1.5f;
			break;
		case 2:
			TakeShot(TEXT("ue-sc-00-tea-shed.png"));
			AutoWait = 0.6f;
			break;
		case 3:
			View = EShanhaiView::Close; bCamInit = false;
			TourTo(126.5f, 1.85f, 0.f, 28.f); // close 3/4: carved jambs, hanging lanterns, stone lanterns, shrine ahead
			AutoWait = 1.8f;
			break;
		case 4:
			TakeShot(TEXT("ue-sc-01-tea-close.png"));
			AutoWait = 0.6f;
			break;
		case 5:
			View = EShanhaiView::Chase; bCamInit = false;
			TourTo(127.5f, 1.85f, 0.f, 30.f); // stone lanterns flank the shed front; C2 shrine at the far end
			AutoWait = 1.5f;
			break;
		case 6:
			TakeShot(TEXT("ue-sc-02-lantern.png"));
			AutoWait = 0.6f;
			break;
		case 7:
			StartContract(TEXT("coast_run"));
			bAutoDrive = false;
			AutoWait = 5.2f; // coast scene rebuild + texture warm-up
			break;
		case 8:
			View = EShanhaiView::Chase; bCamInit = false;
			TourTo(110.0f, 1.85f, 0.f, -24.f); // fishing village ahead-left: B1 cottage, B2 storehouse, boat, fish stall
			AutoWait = 1.6f;
			break;
		case 9:
			TakeShot(TEXT("ue-sc-03-village.png"));
			AutoWait = 0.6f;
			break;
		case 10:
			TourTo(118.0f, 1.85f, 0.f, -30.f); // boat dragged up the bank + fish stall in front of B2
			AutoWait = 1.5f;
			break;
		case 11:
			TakeShot(TEXT("ue-sc-04-dock.png"));
			AutoWait = 0.6f;
			break;
		case 12:
			View = EShanhaiView::Close; bCamInit = false;
			TourTo(124.5f, 1.85f, 0.f, -32.f);
			AutoWait = 1.8f;
			break;
		case 13:
			TakeShot(TEXT("ue-sc-05-village-close.png"));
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
	else if (AutoScript == EAutoScript::Test && AutoName == TEXT("lines"))
	{
		// M3.4 content self-test / showcase: 7th & 8th contracts (hw_med 高速医送 · 恒温急件 / city_night 山海城配 · 午夜鲜食),
		// the 6-row scrolling contract board (8 rows total) and the 8-pill route map. Runs on the Lv.6 career (restore
		// artifacts/ue/orig-save afterwards; the two new settles are the only intended state changes).
		switch (AutoStep)
		{
		// ---- A. 合同板滚动到第 7 份：hw_med (GarageSel=6 → window shows rows 2..7; range label "显示 2 – 7 / 共 8 份") ----
		case 0:
			EnterGarage();
			GarageSel = 6;
			AutoWait = 2.0f;
			break;
		case 1:
			TakeShot(TEXT("ue-ln-00-board-hwmed.png"));
			AutoWait = 0.7f;
			break;
		// ---- B. hw_med on 山海高速: lane-assist auto drive (target 21+3=24 m/s, 温控安全线 16 m/s → 超速告警 + 冷机升温掉货) ----
		// ~7.0 s: HUD shows 「限时 80 秒 · 剩余 73 秒 · 提前送达 +¥360」 pill + 「超速 · 限 58 km/h · 冷机升温 −3.0%/秒」;
		// ~10.8 s: cargo has fallen into 轻损 (60–89%) -> FinishRun settles a time bonus AND a cargo penalty on the same run.
		case 2:
			StartContract(TEXT("hw_med"));
			bAutoDrive = true;
			AutoWait = 7.0f;
			break;
		case 3:
			TakeShot(TEXT("ue-ln-01-hwmed-chase.png"));
			AutoWait = 3.5f;
			break;
		case 4:
			TakeShot(TEXT("ue-ln-02-hwmed-overspeed.png"));
			AutoWait = 0.3f;
			break;
		case 5:
			FinishRun();
			AutoWait = 1.7f;
			break;
		case 6:
			TakeShot(TEXT("ue-ln-03-hwmed-result.png"));
			AutoWait = 0.7f;
			break;
		// ---- C. 合同板滚到第 8 份：city_night (GarageSel=7 → window rows 3..8) then 夜晚(weather=3, memory) 城配夜景 ----
		case 7:
			EnterGarage();
			GarageSel = 7;
			AutoWait = 2.0f;
			break;
		case 8:
			TakeShot(TEXT("ue-ln-04-board-citynight.png"));
			AutoWait = 0.7f;
			break;
		case 9:
			Career.Weather = 3; // in-memory night for the city_night shots (save is restored from orig-save after the run)
			StartContract(TEXT("city_night"));
			bAutoDrive = true;
			AutoWait = 5.8f; // 中心大道 → 山海城牌楼 (lanterns + 山海城 sign) at night
			break;
		case 10:
			TakeShot(TEXT("ue-ln-05-citynight-gate.png"));
			AutoWait = 4.8f; // continue toward 市民广场 / 山海中心大厦 lit facade
			break;
		case 11:
			TakeShot(TEXT("ue-ln-06-citynight-street.png"));
			AutoWait = 0.4f;
			break;
		case 12:
			FinishRun();
			AutoWait = 1.7f;
			break;
		case 13:
			TakeShot(TEXT("ue-ln-07-citynight-result.png"));
			AutoWait = 0.7f;
			break;
		// ---- D. 8-pill route map, hover on the 7th pill (高速医送) ----
		case 14:
			Career.Weather = 0; // memory only, back to dusk for the garage backdrop / map footer
			EnterGarage();
			OpenMap();
			MapHover = 6;
			AutoWait = 1.8f;
			break;
		case 15:
			TakeShot(TEXT("ue-ln-08-map-8.png"));
			AutoWait = 0.6f;
			break;
		default:
			FPlatformMisc::RequestExit(false);
			break;
		}
		++AutoStep;
	}
	else if (AutoScript == EAutoScript::Test && AutoName == TEXT("citytour"))
	{
		// M3.2 visual showcase for the real CC0 PBR 山海城 buildings: old arcade street → gate → plaza / 山海中心 → riverside
		// townhouses → close-up → night boulevard. No FinishRun (no settlement); the caller restores the save afterwards.
		auto TourTo = [&](float S, float Lat, float Speed)
		{
			const FShanhaiRouteFrame F = TruckRoute.FrameAt(S);
			Truck.Pos = F.Pos + F.Right * Lat;
			Truck.Yaw = F.Yaw; Truck.TrailerYaw = F.Yaw;
			Truck.S = S; Truck.Lateral = Lat; Truck.Speed = Speed; Truck.Steer = 0.f;
			Truck.Shake = 0.f; Truck.BodyRoll = 0.f; Truck.BodyPitch = 0.f;
			AutoThrottle = 0.f; AutoBrake = 0.f; AutoSteer = 0.f;
			bCamInit = false;
		};
		switch (AutoStep)
		{
		case 0:
			StartContract(TEXT("city_run"));
			bAutoDrive = false;
			AutoWait = 4.4f; // let the new PBR building textures finish preparing before the first capture
			break;
		case 1:
			TourTo(64.f, 1.85f, 0.f); // 旧街: 骑楼排屋 / 拉面小店 / 砖砌公寓 right, 白墙陶瓦公寓 left, gate ahead
			AutoWait = 1.4f;
			break;
		case 2:
			TakeShot(TEXT("ue-ctt-00-oldstreet.png"));
			AutoWait = 0.6f;
			break;
		case 3:
			TourTo(98.f, 1.85f, 0.f); // right under the 山海城 gate: both old-street rows + blade signs
			AutoWait = 1.3f;
			break;
		case 4:
			TakeShot(TEXT("ue-ctt-01-gate.png"));
			AutoWait = 0.6f;
			break;
		case 5:
			TourTo(206.f, 1.85f, 0.f); // approaching 市民广场 / 山海中心大厦 with the brick + terracotta apartments
			AutoWait = 1.3f;
			break;
		case 6:
			TakeShot(TEXT("ue-ctt-02-plaza.png"));
			AutoWait = 0.6f;
			break;
		case 7:
			TourTo(556.f, 1.85f, 0.f); // 滨江大道: white/terracotta apartments + wooden townhouses + willows & river
			AutoWait = 1.3f;
			break;
		case 8:
			TakeShot(TEXT("ue-ctt-03-river.png"));
			AutoWait = 0.6f;
			break;
		case 9:
			View = EShanhaiView::Close; bCamInit = false;
			TourTo(126.f, 1.85f, 0.f); // 侧后近景: 骑楼/町屋 row + 中文店招 + 砖砌公寓
			AutoWait = 1.8f;
			break;
		case 10:
			TakeShot(TEXT("ue-ctt-04-close.png"));
			AutoWait = 0.6f;
			break;
		case 11:
			View = EShanhaiView::Chase; bCamInit = false;
			Career.Weather = 3; ApplyMood(EShanhaiMode::Truck);
			TourTo(320.f, 1.85f, 11.0f);
			bAutoDrive = true; // roll down the night boulevard: lit shop panes, signs, lamp pools, tower windows
			AutoWait = 1.8f;
			break;
		case 12:
			TakeShot(TEXT("ue-ctt-05-night.png"));
			AutoWait = 0.6f;
			break;
		case 13:
			bAutoDrive = false;
			Career.Weather = 0; ApplyMood(EShanhaiMode::Truck);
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
			// M3.2: stand at the start hub for a moment so the new PBR building textures finish preparing
			// (otherwise the engine's "Preparing Textures (N)" overlay shows up in the first two screenshots)
			StartContract(TEXT("city_run"));
			bAutoDrive = false;
			AutoWait = 4.2f;
			break;
		case 3:
			bAutoDrive = true;
			AutoWait = 5.6f; // roll down 中心大道 toward the 山海城 gate
			break;
		case 4:
			TakeShot(TEXT("ue-ct-01-chase.png"));
			AutoWait = 0.7f;
			break;
		case 5:
			CityCruise(236.f, 10.5f, 1.9f); // approaching 市民广场 / 山海中心 tower: shop rows both sides + city square
			break;
		case 6:
			TakeShot(TEXT("ue-ct-02-street.png"));
			AutoWait = 0.7f;
			break;
		case 7:
			bAutoDrive = false;
			CityTo(360.f, 1.85f, 0.f); // approaching the 中心大道 × 滨江大道 crossing for the close-up / cockpit shots
			AutoWait = 0.7f;
			break;
		case 8:
			View = EShanhaiView::Close; bCamInit = false;
			AutoWait = 2.0f;
			break;
		case 9:
			TakeShot(TEXT("ue-ct-03-close.png"));
			AutoWait = 0.7f;
			break;
		case 10:
			View = EShanhaiView::First;
			if (TruckExtGroup) TruckExtGroup->SetVisibility(false, true);
			if (TrailerRoot) TrailerRoot->SetVisibility(true, true);
			if (TruckIntGroup) TruckIntGroup->SetVisibility(true, true);
			CityTo(360.f, 1.85f, 7.0f); // roll toward the crossing in gear so the cockpit shot shows ~20 km/h in D4/D5
			AutoWait = 2.4f;
			break;
		case 11:
			TakeShot(TEXT("ue-ct-04-cockpit.png"));
			AutoWait = 0.7f;
			break;
		case 12:
			View = EShanhaiView::Chase; bCamInit = false;
			if (TruckExtGroup) TruckExtGroup->SetVisibility(true, true);
			if (TruckIntGroup) TruckIntGroup->SetVisibility(false, true);
			CityCruise(536.f, 11.2f, 2.0f); // 滨江大道: 滨江码头 pavilion, willows, river, far-bank skyline
			break;
		case 13:
			TakeShot(TEXT("ue-ct-05-river.png"));
			AutoWait = 0.7f;
			break;
		case 14:
			// night boulevard: driving in gear, lit shop rows, warm lamp pools, tower billboard & crown
			Career.Weather = 3; ApplyMood(EShanhaiMode::Truck);
			CityCruise(344.f, 11.5f, 2.0f);
			break;
		case 15:
			TakeShot(TEXT("ue-ct-06-night.png"));
			AutoWait = 0.7f;
			break;
		case 16:
			// night riverside: willows, lamp pools, lit far-bank skyline, moored cruise boat
			CityCruise(606.f, 11.5f, 2.0f);
			break;
		case 17:
			TakeShot(TEXT("ue-ct-07-night-river.png"));
			AutoWait = 0.7f;
			break;
		case 18:
			Career.Weather = 0; ApplyMood(EShanhaiMode::Truck);
			bAutoDrive = false;
			CityTo(Truck.DropS, 6.6f, 0.f); // right-lane 城配月台 beside 滨江生鲜
			TruckToBay();
			bCamInit = false;
			View = EShanhaiView::Chase;
			AutoWait = 2.0f;
			break;
		case 19:
			TakeShot(TEXT("ue-ct-08-bay.png"));
			AutoWait = 0.7f;
			break;
		case 20:
			FinishRun();
			AutoWait = 1.5f;
			break;
		case 21:
			TakeShot(TEXT("ue-ct-09-result.png"));
			AutoWait = 0.6f;
			break;
		case 22:
			EnterGarage();
			OpenMap();
			MapHover = 5; // hover the 山海城配 pill / city nodes for the map showcase
			AutoWait = 1.7f;
			break;
		case 23:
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

	// ============================== M5.2 DEF-01 CRUISE SELF-TEST (TRUCK ONLY) ==============================
	// -ShanhaiScript=cruise：只验证**卡车** F 巡航闭环（2026-12-21 起运河为「保留支线 · 暂停迭代」，不再纳入自动验收；
	// 原 Canal 巡航段 canal_engage … canal_released 已删除）。脚本不走 ReadInput，直接置 Truck.bCruise=true 模拟
	// 「按键已切换」；按键边沿→ToggleCruise 的映射见 ReadInput 代码审查/README。
	// 高速起步 13.5 m/s 开巡航 → 应稳定在 ~14 m/s（≈50–52 km/h）→ 置 bCruise=false → 2 s 内明显减速。
	// 循线只保方向（bAutoCruiseTest），油门/刹车交回 TickTruck 的巡航闭环。
	else if (AutoScript == EAutoScript::Test && AutoName == TEXT("cruise"))
	{
		auto LogCruise = [&](const TCHAR* Tag)
		{
			UE_LOG(LogTemp, Display, TEXT("[Shanhai] CruiseCheck mode=Truck tag=%s speed=%.2f kmh=%.1f cruise=%d hits=%d s=%.1f"), Tag, Truck.Speed, Truck.Speed * 3.6f, Truck.bCruise ? 1 : 0, Truck.Hits, Truck.S);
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
		case 5: LogCruise(TEXT("truck_released_3.0s")); AutoWait = 0.4f; break;
		default:
			UE_LOG(LogTemp, Display, TEXT("[Shanhai] CruiseCheck done"));
			FPlatformMisc::RequestExit(false);
			break;
		}
		++AutoStep;
	}

	// ============================== M3.3 ONBOARDING (fresh save) ==============================
	// -ShanhaiScript=onboard：要求**全新档**（删掉 Saved/shanhai_career.json 等 → 默认档，Onboarding=0）：菜单上应先出现
	// 首次欢迎覆盖层 → 截图 ue-ob-00-onboarding.png → DismissOnboarding()（写 onboarding=1）→ 菜单恢复 → ue-ob-01-menu.png。
	// 其它自动脚本不走这里：BeginPlay 对非 onboard 的自动脚本在内存里把 Onboarding 置 1（不写盘），不会看到引导。
	else if (AutoScript == EAutoScript::Test && AutoName == TEXT("onboard"))
	{
		switch (AutoStep)
		{
		case 0:
			UE_LOG(LogTemp, Display, TEXT("[Shanhai] OnboardCheck step=show onboarding=%d state=%d"), Career.Onboarding, (int32)State);
			TakeShot(TEXT("ue-ob-00-onboarding.png"));
			AutoWait = 1.2f;
			break;
		case 1:
			DismissOnboarding();
			AutoWait = 3.4f; // let the welcome toast fade before the clean menu shot
			break;
		case 2:
			UE_LOG(LogTemp, Display, TEXT("[Shanhai] OnboardCheck step=dismissed onboarding=%d state=%d"), Career.Onboarding, (int32)State);
			TakeShot(TEXT("ue-ob-01-menu.png"));
			AutoWait = 1.0f;
			break;
		default:
			UE_LOG(LogTemp, Display, TEXT("[Shanhai] OnboardCheck done onboarding=%d"), Career.Onboarding);
			FPlatformMisc::RequestExit(false);
			break;
		}
		++AutoStep;
	}

	// ============================== M3.3 SETTINGS PANEL ==============================
	// -ShanhaiScript=settings：Menu 上 OpenSettings() → 截图 → 画质切「低」(preset 2) → 截图 → 主音量 100% → 截图 → CloseSettings()。
	// 需要一份「已看过引导」的存档（BeginPlay 对自动脚本在内存置 Onboarding=1；本脚本的写档会把 onboarding=1 一起落盘）。
	else if (AutoScript == EAutoScript::Test && AutoName == TEXT("settings"))
	{
		switch (AutoStep)
		{
		case 0:
			OpenSettings();
			SettingsSel = 0;
			AutoWait = 1.5f;
			break;
		case 1:
			TakeShot(TEXT("ue-st-00-menu-settings.png"));
			AutoWait = 0.9f;
			break;
		case 2: // 画质：低（preset index 2；界面胶囊顺序 低 / 中 / 高）
			SettingsSel = 0; SetQualitySetting(2);
			AutoWait = 2.2f;
			break;
		case 3:
			TakeShot(TEXT("ue-st-01-quality-low.png"));
			AutoWait = 0.9f;
			break;
		case 4: // 主音量：100%
			SettingsSel = 1; SetVolumeSetting(100);
			AutoWait = 1.6f;
			break;
		case 5:
			TakeShot(TEXT("ue-st-02-volume-100.png"));
			AutoWait = 0.9f;
			break;
		case 6:
			UE_LOG(LogTemp, Display, TEXT("[Shanhai] SettingsCheck open=%d sel=%d quality=%d volume=%d master=%.2f"), bSettingsOpen ? 1 : 0, SettingsSel, Career.Quality, Career.Volume, MasterVolume);
			CloseSettings();
			AutoWait = 0.9f;
			break;
		default:
			FPlatformMisc::RequestExit(false);
			break;
		}
		++AutoStep;
	}

	// ============================== M3.1 AI TRAFFIC SELF-TEST ==============================
	// -ShanhaiScript=traffic : 4 deterministic phases, each starts from a fresh scene (same seeded traffic layout every
	// run). UpdateTraffic collects per-tick stats while bAutoTrafficTest is true; the script resets them per phase and
	// prints one `[Shanhai][Traffic] TrafficCheck phase=...` line per phase + an ALL verdict line. Never writes the save.
	// This branch drives AutoStep itself -> NO trailing "++AutoStep;" here.
	else if (AutoScript == EAutoScript::Test && AutoName == TEXT("traffic"))
	{
		auto SetTrafficPhase = [&](const TCHAR* Name, float Wait)
		{
			UE_LOG(LogTemp, Display, TEXT("[Shanhai][Traffic] TrafficPhase phase=%s startS=%.1f startLat=%.2f targetSpeed=%.2f cars=%d"), Name, Truck.S, Truck.Lateral, AutoTrafficSpeed, TrafficCars.Num());
			TrafficCheckTicks = 0; TrafficOverlapsPlayer = 0; TrafficOverlapsCarCar = 0; TrafficOverlapsOncoming = 0;
			TrafficYields = 0; TrafficEvades = 0;
			TrafficMinGapPlayer = 999.f; TrafficMinGapCarCar = 999.f; TrafficMinLatPlayer = 999.f; TrafficMinGapOncoming = 999.f;
			TrafficMaxYieldLat = 0.f; TrafficMaxEvadeOffset = 0.f; TrafficTraceT = 0.f;
			AutoWait = Wait;
		};
		auto LogTrafficCheck = [&](const TCHAR* Phase)
		{
			UE_LOG(LogTemp, Display, TEXT("[Shanhai][Traffic] TrafficCheck phase=%s ticks=%d minGapPlayer=%.2f minLatPlayer=%.2f overlapsPlayer=%d minGapCarCar=%.2f overlapsCarCar=%d minGapOncoming=%.2f overlapsOncoming=%d yields=%d evades=%d maxYieldLat=%.2f maxEvadeOffset=%.2f"),
				Phase, TrafficCheckTicks, TrafficMinGapPlayer, TrafficMinLatPlayer, TrafficOverlapsPlayer, TrafficMinGapCarCar, TrafficOverlapsCarCar, TrafficMinGapOncoming, TrafficOverlapsOncoming, TrafficYields, TrafficEvades, TrafficMaxYieldLat, TrafficMaxEvadeOffset);
			TrafficAllTicks += TrafficCheckTicks;
			TrafficAllOverlapsPlayer += TrafficOverlapsPlayer; TrafficAllOverlapsCarCar += TrafficOverlapsCarCar; TrafficAllOverlapsOncoming += TrafficOverlapsOncoming;
			TrafficAllYields += TrafficYields; TrafficAllEvades += TrafficEvades;
			TrafficAllMinGapPlayer = FMath::Min(TrafficAllMinGapPlayer, TrafficMinGapPlayer);
			TrafficAllMinGapCarCar = FMath::Min(TrafficAllMinGapCarCar, TrafficMinGapCarCar);
			TrafficAllMinLatPlayer = FMath::Min(TrafficAllMinLatPlayer, TrafficMinLatPlayer);
			TrafficAllMinGapOncoming = FMath::Min(TrafficAllMinGapOncoming, TrafficMinGapOncoming);
		};
		auto TrafficTo = [&](float S, float Lat, float Speed)
		{
			const FShanhaiRouteFrame F = TruckRoute.FrameAt(S);
			Truck.Pos = F.Pos + F.Right * Lat;
			Truck.Yaw = F.Yaw; Truck.TrailerYaw = F.Yaw;
			Truck.S = S; Truck.Lateral = Lat; Truck.Speed = Speed; Truck.Steer = 0.f;
			Truck.Shake = 0.f; Truck.BodyRoll = 0.f; Truck.BodyPitch = 0.f;
			AutoThrottle = 0.f; AutoBrake = 0.f; AutoSteer = 0.f;
			bCamInit = false;
		};
		switch (AutoStep)
		{
		// ---- A: highway, outer slow lane (6.2), target 22 m/s -> catch the first slow car; it must yield and hold a safe gap ----
		case 0:
		{
			bAutoTrafficTest = true;
			bAutoDrive = true;
			TrafficAllTicks = 0; TrafficAllOverlapsPlayer = 0; TrafficAllOverlapsCarCar = 0; TrafficAllOverlapsOncoming = 0;
			TrafficAllYields = 0; TrafficAllEvades = 0;
			TrafficAllMinGapPlayer = 999.f; TrafficAllMinGapCarCar = 999.f; TrafficAllMinLatPlayer = 999.f; TrafficAllMinGapOncoming = 999.f;
			StartHighway();
			AutoTrafficLane = 6.2f; AutoTrafficSpeed = 22.f;
			const float S0 = FMath::Max(40.f, TrafficCars[1].S - 32.f);
			TrafficTo(S0, 6.2f, 20.f);
			SetTrafficPhase(TEXT("highway-chase"), 14.f);
			break;
		}
		case 1:
			LogTrafficCheck(TEXT("highway-chase"));
			TakeShot(TEXT("ue-tf-00-highway-chase.png"));
			AutoWait = 0.6f;
			break;
		// ---- B: highway, player drives in the oncoming lane (lat -3.0, 16 m/s): oncoming cars must swerve outward ----
		case 2:
		{
			StartHighway();
			AutoTrafficLane = -2.6f; AutoTrafficSpeed = 16.f;
			TrafficTo(60.f, -2.6f, 16.f);
			SetTrafficPhase(TEXT("highway-oncoming"), 10.35f);
			break;
		}
		case 3:
			TakeShot(TEXT("ue-tf-01-highway-oncoming.png"));
			AutoWait = 1.65f;
			break;
		case 4:
			LogTrafficCheck(TEXT("highway-oncoming"));
			AutoWait = 0.6f;
			break;
		// ---- C: mountain road, same lane 1.85, target V0+3.2 -> catch the first slow car; sustained yield at a safe gap ----
		case 5:
		{
			StartMode(EShanhaiMode::Truck);
			Career.ActiveContract.Reset(); // in-memory only (never saved): no cargo overspeed alert during the 16+ m/s speed probe
			AutoTrafficLane = 1.85f;
			const float V0 = TrafficCars[0].BaseSpeed;
			AutoTrafficSpeed = V0 + 3.2f;
			TrafficTo(FMath::Max(36.f, TrafficCars[0].S - 26.f), 1.85f, V0 + 0.5f);
			SetTrafficPhase(TEXT("mountain-chase"), 11.f);
			break;
		}
		case 6:
			LogTrafficCheck(TEXT("mountain-chase"));
			TakeShot(TEXT("ue-tf-02-mountain-chase.png"));
			AutoWait = 0.6f;
			break;
		// ---- D: mountain road, player in the oncoming lane (lat -1.9, 14 m/s): oncoming car squeezes to the road edge ----
		case 7:
		{
			StartMode(EShanhaiMode::Truck);
			Career.ActiveContract.Reset(); // in-memory only (never saved)
			AutoTrafficLane = -1.55f; AutoTrafficSpeed = 14.f;
			TrafficTo(30.f, -1.55f, 14.f);
			SetTrafficPhase(TEXT("mountain-oncoming"), 5.0f);
			break;
		}
		case 8:
			TakeShot(TEXT("ue-tf-03-mountain-oncoming.png"));
			AutoWait = 3.4f;
			break;
		case 9:
			LogTrafficCheck(TEXT("mountain-oncoming"));
			AutoWait = 0.4f;
			break;
		case 10:
		{
			const bool bOk = TrafficAllOverlapsPlayer == 0 && TrafficAllOverlapsCarCar == 0 && TrafficAllOverlapsOncoming == 0 && TrafficAllYields > 0 && TrafficAllEvades > 0;
			UE_LOG(LogTemp, Display, TEXT("[Shanhai][Traffic] TrafficCheck phase=ALL ticks=%d minGapPlayer=%.2f minLatPlayer=%.2f overlapsPlayer=%d minGapCarCar=%.2f overlapsCarCar=%d minGapOncoming=%.2f overlapsOncoming=%d yields=%d evades=%d verdict=%s"),
				TrafficAllTicks, TrafficAllMinGapPlayer, TrafficAllMinLatPlayer, TrafficAllOverlapsPlayer, TrafficAllMinGapCarCar, TrafficAllOverlapsCarCar, TrafficAllMinGapOncoming, TrafficAllOverlapsOncoming, TrafficAllYields, TrafficAllEvades, bOk ? TEXT("PASS") : TEXT("FAIL"));
			UE_LOG(LogTemp, Display, TEXT("[Shanhai][Traffic] TrafficCheck done"));
			bAutoTrafficTest = false; bAutoDrive = false;
			FPlatformMisc::RequestExit(false);
			break;
		}
		default:
			bAutoTrafficTest = false; bAutoDrive = false;
			FPlatformMisc::RequestExit(false);
			break;
		}
		++AutoStep;
	}

	// ============================== M3.2 VEHICLE SHOWCASE ==============================
	// -ShanhaiScript=veh : read-only showcase of the real CC0 PBR fleet (city scene, never calls FinishRun -> never writes the save).
	// 4 new screenshots: dock delivery van at the hub apron, city bus + taxi at the bus stop, kerb-side parked row, night bus-stop street.
	else if (AutoScript == EAutoScript::Test && AutoName == TEXT("veh"))
	{
		auto VehTo = [&](float S, float Lat, float Speed)
		{
			const FShanhaiRouteFrame F = TruckRoute.FrameAt(S);
			Truck.Pos = F.Pos + F.Right * Lat;
			Truck.Yaw = F.Yaw; Truck.TrailerYaw = F.Yaw;
			Truck.S = S; Truck.Lateral = Lat; Truck.Speed = Speed; Truck.Steer = 0.f;
			Truck.Shake = 0.f; Truck.BodyRoll = 0.f; Truck.BodyPitch = 0.f;
			AutoThrottle = 0.f; AutoBrake = 0.f; AutoSteer = 0.f;
			bCamInit = false;
		};
		switch (AutoStep)
		{
		case 0:
			StartContract(TEXT("city_run"));
			bAutoDrive = false; bAutoFullThrottle = false; bAutoScriptedBrake = false;
			VehTo(23.f, 2.2f, 0.f); // start hub: 山海城中心仓 dock apron (refrigerated delivery van at S 37.6, lat 12.0) ahead-right
			AutoWait = 2.6f;
			break;
		case 1:
			TakeShot(TEXT("ue-veh-00-dock-van.png"));
			AutoWait = 0.7f;
			break;
		case 2:
			VehTo(283.f, 1.6f, 0.f); // just before the bus stop (S 286..306): blue city bus at S 297 kerb + taxi / parked cars around
			AutoWait = 1.7f;
			break;
		case 3:
			TakeShot(TEXT("ue-veh-01-city-bus.png"));
			AutoWait = 0.7f;
			break;
		case 4:
			VehTo(146.f, 2.6f, 0.f); // kerb-side parked row: silver sedan/taxi/SUV right (161/179/197), red sedan + delivery van left (152/168)
			AutoWait = 1.7f;
			break;
		case 5:
			TakeShot(TEXT("ue-veh-02-parked-row.png"));
			AutoWait = 0.7f;
			break;
		case 6:
			Career.Weather = 3; ApplyMood(EShanhaiMode::Truck); // night: lamps on, bus stop + taxi + parked cars with real paint/glass
			VehTo(283.f, 1.6f, 0.f);
			AutoWait = 2.1f;
			break;
		case 7:
			TakeShot(TEXT("ue-veh-03-night-bus.png"));
			AutoWait = 0.7f;
			break;
		default:
			Career.Weather = 0;
			FPlatformMisc::RequestExit(false);
			break;
		}
		++AutoStep;
	}

	// ============================== M3.2 SCANNED OLD-STREET SHOWCASE ==============================
	// -ShanhaiScript=scans : read-only showcase of the Fab/Megascans scanned street houses (city scene, never calls
	// FinishRun -> never writes the save). 5 screenshots: old-street rows at S 70..101, the S 145..175 row, and the
	// warm-window / eave-light night views of the scanned facades.
	else if (AutoScript == EAutoScript::Test && AutoName == TEXT("scans"))
	{
		auto ScanTo = [&](float S, float Lat)
		{
			const FShanhaiRouteFrame F = TruckRoute.FrameAt(S);
			Truck.Pos = F.Pos + F.Right * Lat;
			Truck.Yaw = F.Yaw; Truck.TrailerYaw = F.Yaw;
			Truck.S = S; Truck.Lateral = Lat; Truck.Speed = 0.f; Truck.Steer = 0.f;
			Truck.Shake = 0.f; Truck.BodyRoll = 0.f; Truck.BodyPitch = 0.f;
			AutoThrottle = 0.f; AutoBrake = 0.f; AutoSteer = 0.f;
			bCamInit = false;
		};
		switch (AutoStep)
		{
		case 0:
			StartContract(TEXT("city_run"));
			bAutoDrive = false; bAutoFullThrottle = false; bAutoScriptedBrake = false;
			AutoWait = 4.4f; // let the scanned PBR textures finish preparing before the first capture
			break;
		case 1:
			ScanTo(66.f, 1.85f); // 老街入口: left row S2+S1+S3+S1 (S 71..100) + right row S1+S2+S3 (S 82..101) + gate ahead
			AutoWait = 1.5f;
			break;
		case 2:
			TakeShot(TEXT("ue-scan-00-oldstreet.png"));
			AutoWait = 0.6f;
			break;
		case 3:
			ScanTo(146.f, 1.85f); // third scanned row at S 147.6..172.4 (S3 + S1 + S2) with 3.6 m alleys between the houses
			AutoWait = 1.4f;
			break;
		case 4:
			TakeShot(TEXT("ue-scan-01-row.png"));
			AutoWait = 0.6f;
			break;
		case 5:
			ScanTo(158.f, 1.85f); // closer look at the S1 + S2 pair (S 156.2..172.4)
			AutoWait = 1.4f;
			break;
		case 6:
			TakeShot(TEXT("ue-scan-02-row2.png"));
			AutoWait = 0.6f;
			break;
		case 7:
			Career.Weather = 3; ApplyMood(EShanhaiMode::Truck); // night: warm windows / glazed doors / eave strips on the scans
			ScanTo(68.f, 1.85f);
			AutoWait = 2.3f;
			break;
		case 8:
			TakeShot(TEXT("ue-scan-03-night.png"));
			AutoWait = 0.6f;
			break;
		case 9:
			ScanTo(76.f, 1.85f);
			AutoWait = 1.5f;
			break;
		case 10:
			TakeShot(TEXT("ue-scan-04-night-close.png"));
			AutoWait = 0.6f;
			break;
		default:
			Career.Weather = 0;
			FPlatformMisc::RequestExit(false);
			break;
		}
		++AutoStep;
	}

	// ============================== M4.1 BENCH (TRUCK SCENES ONLY) ==============================
	// -ShanhaiScript=bench : highway/city x 3 presets (High/Medium/Low) x BenchRepeats = 6 tasks per repeat,
	// BenchSampleSeconds sample after a 2.5 s warm-up. 2026-12-21: canal removed (retained side route, paused) — it is
	// no longer a benchmark scene and -ShanhaiBenchScene=canal matches no task (BeginPlay logs a warning).
	// AutoStep carries the phase; this branch drives AutoStep itself -> NO trailing "++AutoStep;" here.
	else if (AutoScript == EAutoScript::Test && AutoName == TEXT("bench"))
	{
		switch (AutoStep)
		{
		case 0:
		{
			static const TCHAR* const SceneNames[2] = { TEXT("highway"), TEXT("city") };
			// Optional A/B filter (-ShanhaiBenchScene=highway -ShanhaiBenchPreset=high): skip non-matching tasks.
			int32 SceneIdx = 0;
			int32 Preset = 0;
			for (;;)
			{
				if (BenchTask >= 6 * BenchRepeats) { AutoStep = 4; break; }
				SceneIdx = (BenchTask / 3) % 2; // 0 highway, 1 city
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
			BenchRun = BenchTask / 6 + 1;               // repeat 1..BenchRepeats
			const FString SceneName(SceneNames[SceneIdx]);
			BenchPendingPreset = FShanhaiBench::PresetName(Preset);
			BenchPendingLabel = FString::Printf(TEXT("%s/%s/run%d"), *SceneName, *BenchPendingPreset, BenchRun);

			// Present the player's original weather for the Start* call (in case a fallback StartContract saves),
			// then force the measurement weather in memory only (restored on exit; bench never saves progress).
			Career.Weather = BenchSavedWeather;
			bAutoDrive = true;
			const double BuildStart = FShanhaiBench::NowSeconds();
			if (SceneIdx == 0) { StartHighway(); }
			else { StartCity(); }
			const double BuildMs = (FShanhaiBench::NowSeconds() - BuildStart) * 1000.0;

			// Fixed weather 0 (highway / city: golden hour), chase camera, no screenshots.
			Career.Weather = 0;
			ApplyMood(EShanhaiMode::Truck);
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
					// Both benchmark scenes are truck scenes (Mode is always Truck here).
					UE_LOG(LogTemp, Display, TEXT("[Shanhai][Bench] STATE label=%s mode=%d s=%.1f speedMs=%.1f state=%d"),
						*BenchPendingLabel, (int32)Mode, Truck.S, Truck.Speed, (int32)State);
				}
				AutoWait = 0.75f;
				AutoStep = 3;
			}
			break;
		case 3:
			++BenchTask;
			AutoStep = (BenchTask >= 6 * BenchRepeats) ? 4 : 0;
			break;
		default:
			Career.Weather = BenchSavedWeather; // in-memory only (no Save); process exits below
			FPlatformMisc::RequestExit(false);
			break;
		}
	}

}
