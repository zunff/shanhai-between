// Copyright (c) 2026 Shanhai Between. All Rights Reserved.

// Custom painted HUD / menus (Slate) — warm dark glass panels, amber accents, CJK typography.



#include "ShanhaiUI.h"

#include "ShanhaiGameMode.h"

#include "ShanhaiMarket.h"

#include "ShanhaiExplore.h"

#include "ShanhaiCareer.h"

#include "ShanhaiGameplayUI.h"
#include "ShanhaiNavUI.h"
#include "ShanhaiM5OverlayUI.h"

#include "ShanhaiWorld.h"
#include "ShanhaiAtlas.h"



#include "Brushes/SlateRoundedBoxBrush.h"

#include "Fonts/FontMeasure.h"

#include "Framework/Application/SlateApplication.h"

#include "Misc/Paths.h"

#include "Rendering/DrawElements.h"

#include "Rendering/SlateRenderer.h"

#include "Styling/CoreStyle.h"



namespace

{

	FLinearColor SR(int R, int G, int B, float A = 1.f)

	{

		FLinearColor C = FLinearColor::FromSRGBColor(FColor((uint8)R, (uint8)G, (uint8)B));

		C.A = A;

		return C;

	}

	FLinearColor WithA(const FLinearColor& C, float A) { FLinearColor O = C; O.A = A; return O; }



	const FLinearColor Cream = SR(246, 236, 219);

	const FLinearColor Muted = SR(171, 178, 186);

	const FLinearColor Amber = SR(255, 158, 78);

	const FLinearColor Teal = SR(94, 222, 194);

	const FLinearColor Gold = SR(242, 198, 109);

	const FLinearColor Good = SR(126, 226, 156);

	const FLinearColor Bad = SR(255, 112, 96);

	const FLinearColor Navy = SR(8, 12, 20);

	const FLinearColor Ink = SR(20, 12, 7);

}



namespace ShanhaiUi

{

	FLayout::FLayout(float InW, float InH)

	{

		W = InW; H = InH;

		S = FMath::Min(W / 1440.f, H / 900.f);

		Ox = (W - 1440.f * S) * 0.5f;

		Oy = (H - 900.f * S) * 0.5f;

		CardTruck = FBox2D(FVector2D(84, 620), FVector2D(696, 842));

		CardCanal = FBox2D(FVector2D(716, 620), FVector2D(1356, 842));

		CardHighway = FBox2D(FVector2D(460, 638), FVector2D(672, 668));

		ViewBtn = FBox2D(FVector2D(1220, 22), FVector2D(1340, 60));

		PauseBtn = FBox2D(FVector2D(1348, 22), FVector2D(1408, 60));

		InteractBtn = FBox2D(FVector2D(540, 592), FVector2D(900, 648));

		PauseResume = FBox2D(FVector2D(478, 546), FVector2D(712, 598));

		PauseMenu = FBox2D(FVector2D(728, 546), FVector2D(962, 598));

		ResultRetry = FBox2D(FVector2D(440, 696), FVector2D(702, 748));

		ResultMenu = FBox2D(FVector2D(720, 696), FVector2D(1000, 748));

		MenuGarage = FBox2D(FVector2D(1124, 82), FVector2D(1356, 120));

		GarageGo = FBox2D(FVector2D(1120, 650), FVector2D(1360, 700));

		GarageBack = FBox2D(FVector2D(620, 650), FVector2D(860, 700));

		for (int32 i = 0; i < 6; ++i) ContractRow[i] = FBox2D(FVector2D(620, 172 + i * 60), FVector2D(1360, 172 + i * 60 + 54));

		// M3.5 route map: 6 station nodes (海港 / 云岭 / 山海城中心仓 / 滨江生鲜门店 / 柳浪渡口 / 枫桥码头), 5 LINE GROUP pills

		// (one per line, same order as ShanhaiCareer::RouteGroup*) and the 6 contract rows of the selected line's list panel.

		// M3.5: 枫桥码头 moved from x=1120 to x=850 so the canal node + label stay clear of the new right-hand contract list

		// panel (x 980..1344).

		const float NodeX[6] = { 220.f, 1050.f, 450.f, 830.f, 560.f, 850.f };

		const float NodeY[6] = { 470.f, 250.f, 510.f, 510.f, 700.f, 700.f };

		for (int32 i = 0; i < 6; ++i)

		{

			MapNodePos[i] = FVector2D(NodeX[i], NodeY[i]);

			MapNode[i] = FBox2D(MapNodePos[i] - FVector2D(36, 36), MapNodePos[i] + FVector2D(36, 36));

		}

		MapPill[0] = FBox2D(FVector2D(392, 206), FVector2D(644, 248));   // 山路专线 (6 单)

		MapPill[1] = FBox2D(FVector2D(470, 302), FVector2D(778, 344));   // 山海高速 (6 单)

		MapPill[2] = FBox2D(FVector2D(560, 574), FVector2D(862, 618));   // 山海海岸 (6 单)

		MapPill[3] = FBox2D(FVector2D(490, 424), FVector2D(798, 468));   // 山海城配 (5 单)

		MapPill[4] = FBox2D(FVector2D(676, 636), FVector2D(952, 678));   // 水乡支线 (1 单) — above the canal line now that 枫桥码头 is at x=850

		// right-hand contract list of the selected line (x 988..1336, 6 rows x 64)

		for (int32 r = 0; r < 6; ++r) MapRow[r] = FBox2D(FVector2D(988, 366 + r * 64), FVector2D(1336, 366 + r * 64 + 56));

		MapCanvas = FBox2D(FVector2D(84, 118), FVector2D(1356, 794));

		GarageBuy[0] = FBox2D(FVector2D(620, 538), FVector2D(860, 582));

		GarageBuy[1] = FBox2D(FVector2D(870, 538), FVector2D(1110, 582));

		GarageBuy[2] = FBox2D(FVector2D(1120, 538), FVector2D(1360, 582));

		GarageBuy[3] = FBox2D(FVector2D(620, 588), FVector2D(920, 632));

		GarageBuy[4] = FBox2D(FVector2D(930, 588), FVector2D(1230, 632));

		GarageAch = FBox2D(FVector2D(1240, 588), FVector2D(1360, 632));

		LedgerBack = FBox2D(FVector2D(84, 822), FVector2D(300, 872));

		GarageWeather = FBox2D(FVector2D(438, 194), FVector2D(566, 224));

		MapBack = FBox2D(FVector2D(84, 838), FVector2D(300, 888));

		// M3.3: onboarding CTA + settings panel hit boxes — same 1440x900 design space as the Slate drawing below.

		OnboardingBtn = FBox2D(FVector2D(520, 690), FVector2D(920, 746));      // "开始联运 · Enter" on the welcome card

		MenuSettings = FBox2D(FVector2D(1124, 128), FVector2D(1356, 166));     // "O · 设置（画质 / 音量）" pill under the garage button

		PauseSettings = FBox2D(FVector2D(590, 602), FVector2D(850, 632));      // "O · 设置" pill on the pause card

		for (int32 i = 0; i < 5; ++i) SettingsRow[i] = FBox2D(FVector2D(392, 268 + i * 72), FVector2D(1048, 268 + i * 72 + 64));

		for (int32 q = 0; q < 3; ++q) SettingsQualityPill[q] = FBox2D(FVector2D(820 + q * 64, 282), FVector2D(878 + q * 64, 314)); // 低 / 中 / 高

		for (int32 q = 0; q < 4; ++q) SettingsWeatherPill[q] = FBox2D(FVector2D(820 + q * 56, 426), FVector2D(870 + q * 56, 458)); // 自动 / 晴 / 雨 / 雾 (row 2)

		SettingsVolMinus = FBox2D(FVector2D(830, 374), FVector2D(898, 410));   // left half of the volume bar (row 1)

		SettingsVolPlus = FBox2D(FVector2D(902, 374), FVector2D(986, 410));    // right half of the volume bar

		SettingsBack = FBox2D(FVector2D(628, 650), FVector2D(812, 692));

	}



	FVector2D FLayout::ToDesign(float X, float Y) const

	{

		return FVector2D((X - Ox) / FMath::Max(0.001f, S), (Y - Oy) / FMath::Max(0.001f, S));

	}



	// M4 world menu hit boxes (1440x900 design space).

	FWorldMenuLayout::FWorldMenuLayout()

	{

		for (int32 i = 0; i < 3; ++i)

		{

			const float X = 64.f + i * 438.f;

			Card[i] = FBox2D(FVector2D(X, 632), FVector2D(X + 422.f, 852));

		}

		Route[0] = FBox2D(FVector2D(776, 366), FVector2D(1362, 440));

		Route[1] = FBox2D(FVector2D(776, 452), FVector2D(1362, 526));

		for (int32 i = 0; i < 5; ++i)

		{

			Side[i] = FBox2D(FVector2D(1110, 88 + i * 46), FVector2D(1362, 128 + i * 46));

		}

		Info = FBox2D(FVector2D(64, 384), FVector2D(748, 604));

	}

}



void SShanhaiOverlay::Construct(const FArguments& InArgs)

{

	Owner = InArgs._Owner;

	const FString Dir = FPaths::ConvertRelativePathToFull(FPaths::ProjectContentDir() / TEXT("Fonts"));

	auto Make = [&Dir](const TCHAR* File) -> TSharedPtr<FStandaloneCompositeFont>

	{

		return MakeShared<FStandaloneCompositeFont>(FName("Regular"), Dir / File, EFontHinting::Default, EFontLoadingPolicy::LazyLoad);

	};

	// OFL 1.1 UI fonts from unreal/ThirdParty/Fonts (staged into Content/Fonts at run/package time).

	// Each role MUST point at its own static weight file: Slate does not synthesize bold or read variable-font axes.

	FontRegular = Make(TEXT("NotoSansSC-Regular.ttf"));

	FontBold = Make(TEXT("NotoSansSC-Bold.ttf"));

	FontDisplay = Make(TEXT("LXGWWenKai-Regular.ttf"));

	FontNumeric = Make(TEXT("NotoSansSC-Bold.ttf"));

	SetCanTick(false);

}



int32 SShanhaiOverlay::OnPaint(const FPaintArgs& Args, const FGeometry& AllottedGeometry, const FSlateRect& MyCullingRect, FSlateWindowElementList& OutDrawElements, int32 LayerId, const FWidgetStyle& InWidgetStyle, bool bParentEnabled) const

{

	if (!Owner.IsValid() || !FontRegular.IsValid())

	{

		return LayerId;

	}

	const FShanhaiUi& U = Owner->GetUi();

	const FVector2f Size = AllottedGeometry.GetLocalSize();

	if (Size.X < 8.f || Size.Y < 8.f)

	{

		return LayerId;

	}

	const ShanhaiUi::FLayout L(Size.X, Size.Y);



	auto PG = [&](float X, float Y, float W, float H)

	{

		return AllottedGeometry.ToPaintGeometry(FVector2f(W * L.S, H * L.S), FSlateLayoutTransform(FVector2f(L.Ox + X * L.S, L.Oy + Y * L.S)));

	};

	auto Box = [&](int32 Layer, float X, float Y, float W, float H, float Radius, const FLinearColor& Fill, const FLinearColor& Outline = FLinearColor::Transparent, float OutlineW = 0.f)

	{

		FSlateRoundedBoxBrush Brush(Fill, Radius);

		if (OutlineW > 0.f)

		{

			Brush.OutlineSettings.Color = FSlateColor(Outline);

			Brush.OutlineSettings.Width = OutlineW;

		}

		FSlateDrawElement::MakeBox(OutDrawElements, Layer, PG(X, Y, W, H), &Brush, ESlateDrawEffect::None, Fill);

	};

	// Font name is "Regular" inside every standalone composite font.

	auto FontOf = [](const TSharedPtr<FStandaloneCompositeFont>& F, float Size)

	{

		return FSlateFontInfo(F, Size, FName("Regular"));

	};

	auto TextW = [](const FString& Str, const FSlateFontInfo& F)

	{

		return FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(Str, F).X;

	};

	// Align: 0 = left, 0.5 = center, 1 = right.  Returns advance width.

	auto Text = [&](int32 Layer, const FString& Str, float X, float Y, float Size, const FLinearColor& Color, const TSharedPtr<FStandaloneCompositeFont>& F, float Align = 0.f) -> float

	{

		const FSlateFontInfo FI = FontOf(F, Size);

		const float TW = TextW(Str, FI);

		const float PX = X - TW * Align;

		FSlateDrawElement::MakeText(OutDrawElements, Layer, PG(PX, Y, TW + 8.f, Size * 1.9f), Str, FI, ESlateDrawEffect::None, Color);

		return TW;

	};

	auto Key = [&](int32 Layer, const FString& K, float X, float Y, float Size = 11.f) -> float

	{

		const FSlateFontInfo FI = FontOf(FontBold, Size);

		const float W = TextW(K, FI) + 14.f;

		Box(Layer, X, Y, W, 22.f, 5.f, SR(255, 255, 255, 0.085f), SR(255, 255, 255, 0.20f), 1.f);

		Text(Layer + 1, K, X + W * 0.5f, Y + 3.f, Size, Cream, FontBold, 0.5f);

		return W;

	};

	auto HairLine = [&](int32 Layer, float X0, float Y0, float X1, float Y1, const FLinearColor& Color, float Thickness = 1.2f)

	{

		TArray<FVector2f> Pts;

		Pts.Add(FVector2f(X0, Y0));

		Pts.Add(FVector2f(X1, Y1));

		FSlateDrawElement::MakeLines(OutDrawElements, Layer, PG(0, 0, 1440, 900), Pts, ESlateDrawEffect::None, Color, true, Thickness);

	};



	const int32 L0 = LayerId + 1;

	const float T = U.Time;



	// =====================================================================================

	//  M3.3 SETTINGS PANEL — modal card drawn over Menu or Paused (same glass/amber language as the other overlays).

	//  Caller guarantees U.bShowSettings; input (W/S select, A/D adjust, click rows/pills/bar/back) lives in ReadInput.

	// =====================================================================================

	auto DrawSettings = [&]()

	{

		const int32 SL = L0 + 20;

		Box(SL, 0, 0, 1440, 900, 0.f, SR(3, 5, 9, 0.76f));

		Box(SL + 1, 360, 150, 720, 600, 24.f, SR(10, 14, 21, 0.97f), SR(255, 255, 255, 0.14f), 1.3f);

		Box(SL + 2, 360, 150, 720, 4, 2.f, WithA(Amber, 0.95f));

		Text(SL + 2, TEXT("S E T T I N G S   ·   P R E F E R E N C E S"), 392, 180, 9.5f, WithA(Amber, 0.92f), FontBold);

		Text(SL + 2, TEXT("设置"), 392, 196, 34.f, Cream, FontDisplay);

		Text(SL + 2, TEXT("O / Esc 关闭"), 1048, 198, 11.f, WithA(Cream, 0.55f), FontRegular, 1.f);

		Box(SL + 2, 392, 256, 656, 1, 0.f, SR(255, 255, 255, 0.10f));



		static const TCHAR* const RowLabels[5] = { TEXT("画质预设"), TEXT("主音量"), TEXT("天气锁定"), TEXT("驾驶座视角"), TEXT("键位") };

		static const TCHAR* const RowHints[5] = {

			TEXT("A / D 或点低 / 中 / 高 · 立即生效并写入存档 · 默认 高"),

			TEXT("A / D 或点音量条左右两侧 · 步进 10%（0–100%）· 驾驶中 M 键也可切换"),

			TEXT("A / D 或点选：自动 / 晴 / 雨 / 雾 · 立即生效并写入当前存档槽"),

			TEXT("F4 面板可调 FOV / 座椅前后·高低·左右 / 俯仰（仅卡车第一人称）"),

			TEXT("键位重绑定暂未支持 · 当前键位见 README 操作表")

		};

		for (int32 i = 0; i < 5; ++i)

		{

			const float RY = 268.f + i * 72.f;

			const bool bSel = (U.SettingsSel == i);

			Box(SL + 1, 392, RY, 656, 64, 14.f,

				bSel ? SR(255, 158, 78, 0.13f) : SR(255, 255, 255, 0.035f),

				bSel ? WithA(Amber, 0.62f) : SR(255, 255, 255, 0.08f),

				bSel ? 1.5f : 1.f);

			if (bSel) Box(SL + 2, 392, RY + 10, 3.5f, 44, 1.75f, WithA(Amber, 0.95f));

			Text(SL + 2, RowLabels[i], 414, RY + 9, 14.5f, bSel ? Cream : WithA(Cream, 0.86f), FontBold);

			Text(SL + 2, RowHints[i], 414, RY + 35, 10.5f, bSel ? WithA(Cream, 0.72f) : Muted, FontRegular);

			if (i == 0)

			{

				static const TCHAR* const QNames[3] = { TEXT("低"), TEXT("中"), TEXT("高") };

				static const int32 QPreset[3] = { 2, 1, 0 }; // pill order 低/中/高 -> preset index (0 = High)

				for (int32 q = 0; q < 3; ++q)

				{

					const bool bOn = (U.SettingsQuality == QPreset[q]);

					Box(SL + 3, 820 + q * 64, RY + 14, 58, 32, 16.f,

						bOn ? Amber : SR(255, 255, 255, 0.06f),

						bOn ? WithA(Cream, 0.55f) : SR(255, 255, 255, 0.18f), 1.f);

					Text(SL + 4, QNames[q], 849 + q * 64, RY + 20, 12.5f, bOn ? Ink : WithA(Cream, 0.78f), FontBold, 0.5f);

				}

			}

			else if (i == 1)

			{

				const float Frac = FMath::Clamp((float)U.SettingsVolumePct / 100.f, 0.f, 1.f);

				Box(SL + 3, 836, RY + 39, 140, 6, 3.f, SR(255, 255, 255, 0.14f));

				if (Frac > 0.005f) Box(SL + 4, 836, RY + 39, 140 * Frac, 6, 3.f, bSel ? Amber : Teal);

				Box(SL + 5, 830 + 140 * Frac, RY + 35, 14, 14, 7.f, Cream);

				Text(SL + 4, FString::Printf(TEXT("%d%%"), U.SettingsVolumePct), 1044, RY + 9, 20.f, bSel ? Amber : Cream, FontNumeric, 1.f);

			}

			else if (i == 2)

			{

				static const TCHAR* const WNames[4] = { TEXT("自动"), TEXT("晴"), TEXT("雨"), TEXT("雾") };

				static const int32 WVal[4] = { -1, 0, 1, 2 };

				for (int32 q = 0; q < 4; ++q)

				{

					const bool bOn = (U.SettingsWeatherMode == WVal[q]);

					Box(SL + 3, 820 + q * 56, RY + 14, 50, 32, 16.f,

						bOn ? Amber : SR(255, 255, 255, 0.06f),

						bOn ? WithA(Cream, 0.55f) : SR(255, 255, 255, 0.18f), 1.f);

					Text(SL + 4, WNames[q], 845 + q * 56, RY + 20, 11.5f, bOn ? Ink : WithA(Cream, 0.78f), FontBold, 0.5f);

				}

			}

			else

			{

				Text(SL + 3, TEXT("只读说明"), 1040, RY + 24, 10.5f, WithA(Cream, 0.45f), FontRegular, 1.f);

			}

		}

		// back button (clickable; Esc / O also close)

		Box(SL + 3, 628, 650, 184, 42, 21.f, Amber, WithA(Cream, 0.45f), 1.f);

		Text(SL + 4, TEXT("返回 · Esc"), 720, 661, 14.f, Ink, FontBold, 0.5f);

		Text(SL + 3, TEXT("W / S 选择   ·   A / D 调整   ·   Esc / O 关闭   ·   改动立即生效并自动写入存档"), 720, 708, 10.5f, WithA(Cream, 0.55f), FontRegular, 0.5f);

	};



	// =====================================================================================

	//  M4 WORLD MENU — city select (重庆 / 西安 / 成都) + 每日挑战 / 继续 / 车库 / 设置 + 城际线路 (journeys)

	//  backdrop = live 重庆 night city zone (EnterWorldMenu builds it); legacy truck/canal menu below is dormant.

	// =====================================================================================

	if (U.State == EShanhaiState::Menu && U.bWorldMenu)
	{
		#include "ShanhaiAtlasMenu.inl"


		// toast (save recovery etc.)

		if (U.ToastAlpha > 0.01f && !U.ToastText.IsEmpty())

		{

			const float A = FMath::Clamp(U.ToastAlpha, 0.f, 1.f);

			const float TY = 84.f - (1.f - A) * 8.f;

			const bool bSub = !U.ToastSub.IsEmpty();

			const float TH = bSub ? 58.f : 42.f;

			const float TW = FMath::Clamp(440.f + (bSub ? 6.5f * (float)U.ToastSub.Len() : 0.f), 420.f, 820.f);

			Box(L0 + 12, 720 - TW * 0.5f, TY, TW, TH, 16.f, SR(7, 10, 16, 0.94f * A), WithA(U.ToastAccent, 0.72f * A), 1.2f);

			Box(L0 + 13, 720 - TW * 0.5f + 20, TY + 12, 3.5f, TH - 24, 1.5f, WithA(U.ToastAccent, A));

			Text(L0 + 13, U.ToastText, 720, TY + 9, 14.5f, WithA(Cream, A), FontBold, 0.5f);

			if (bSub) Text(L0 + 13, U.ToastSub, 720, TY + 32, 11.5f, WithA(U.ToastAccent, 0.95f * A), FontRegular, 0.5f);

		}

		if (U.bShowSettings) { DrawSettings(); }

		return L0 + 14;

	}



	// (legacy truck/canal MENU page + first-run onboarding overlay were retired in the truck-only world menu cleanup:
	//  the city-select world menu above is the only menu; onboarding = the Market daily page's welcome flow.)


	// =====================================================================================

	//  M5: 启动「公司存档」3 槽页 + 「联运公司」6 tab 页 — drawn by ShanhaiCompanyUI.inl

	//  Legacy M3 Garage Hub / route Map / Ledger boards and the M4 GarageOps page were removed

	//  in M5 (their states are no longer reachable in production; entry points cleaned up in GameMode).

	// =====================================================================================

	if (U.State == EShanhaiState::Slots || U.State == EShanhaiState::Company)

	{

		#include "ShanhaiCompanyUI.inl"

	}



	// =====================================================================================

	//  IN-GAME HUD

	// =====================================================================================

	const bool bCanal = false; // M4 truck-only: the boat HUD variant is retired (kept dormant for now)

	const FLinearColor Accent = bCanal ? Teal : Amber;



	if (U.State == EShanhaiState::Playing || U.State == EShanhaiState::Paused || U.State == EShanhaiState::Result)

	{

		// ---- route card (top-left)

		Box(L0, 28, 22, 462, 150, 18.f, SR(8, 11, 17, 0.66f), SR(255, 255, 255, 0.085f), 1.f);

		{

			// coloured dot

			FSlateRoundedBoxBrush Dot(Accent, 4.f);

			FSlateDrawElement::MakeBox(OutDrawElements, L0 + 1, PG(46, 40, 8, 8), &Dot, ESlateDrawEffect::None, Accent);

		}

		Text(L0 + 2, U.ModeTag, 62, 35, 11.5f, Accent, FontBold);

		{

			const FString TimeStr = FString::Printf(TEXT("用时  %02d:%02d"), U.Seconds / 60, U.Seconds % 60);

			Text(L0 + 2, TimeStr, 470, 35, 12.f, Muted, FontRegular, 1.f);

		}

		Text(L0 + 2, U.Title, 46, 60, 24.f, Cream, FontBold);

		// progress track

		const float PX0 = 48.f, PX1 = 470.f, PY = 110.f;

		Box(L0 + 2, PX0, PY - 1.5f, PX1 - PX0, 3.f, 1.5f, SR(255, 255, 255, 0.16f));

		const float PFill = FMath::Clamp(U.Progress, 0.f, 1.f);

		if (PFill > 0.004f)

		{

			Box(L0 + 3, PX0, PY - 1.5f, (PX1 - PX0) * PFill, 3.f, 1.5f, Accent);

		}

		{

			FSlateRoundedBoxBrush DotS(Accent, 4.5f);

			FSlateDrawElement::MakeBox(OutDrawElements, L0 + 4, PG(PX0 - 4.5f, PY - 4.5f, 9, 9), &DotS, ESlateDrawEffect::None, Accent);

			FSlateRoundedBoxBrush DotE(SR(255, 255, 255, 0.85f), 4.5f);

			FSlateDrawElement::MakeBox(OutDrawElements, L0 + 4, PG(PX1 - 4.5f, PY - 4.5f, 9, 9), &DotE, ESlateDrawEffect::None, SR(255, 255, 255, 0.85f));

		}

		Text(L0 + 2, U.StartLabel, PX0, PY + 11, 11.5f, Muted, FontRegular);

		Text(L0 + 2, U.EndLabel, PX1, PY + 11, 11.5f, Muted, FontRegular, 1.f);

		Text(L0 + 2, U.Hint, 46, 146, 12.f, WithA(Cream, 0.82f), FontRegular);

		Text(L0 + 2, U.Remaining, 470, 146, 12.f, Accent, FontBold, 1.f);



		// ---- view pill (top centre) — hidden while the M5 navigation HUD strip occupies the same spot

		if (!U.NavActive && !U.NavMapOpen)

		{

			const FSlateFontInfo FI = FontOf(FontBold, 13.f);

			const float TW = TextW(U.ViewName, FI);

			const float PW = TW + 58.f;

			const float PX = 720.f - PW * 0.5f;

			Box(L0 + 1, PX, 22, PW, 38, 19.f, SR(8, 11, 17, 0.66f), SR(255, 255, 255, 0.10f), 1.f);

			Box(L0 + 2, PX + 18, 38, 3, 12, 1.5f, Accent);

			Text(L0 + 2, U.ViewName, PX + 30, 30, 13.f, Cream, FontBold);

		}



		// ---- top-right small buttons (M5.2 DEF-02: clickable while Playing — cursor visible; hover highlight via Ui.HoverBtn)

		{

			const bool bHoverView = (U.State == EShanhaiState::Playing && U.HoverBtn == 1);

			const bool bHoverPause = (U.State == EShanhaiState::Playing && U.HoverBtn == 2);

			Box(L0 + 1, 1220, 22, 120, 38, 19.f, SR(8, 11, 17, bHoverView ? 0.88f : 0.60f), bHoverView ? WithA(Accent, 0.90f) : SR(255, 255, 255, 0.10f), bHoverView ? 1.6f : 1.f);

			Text(L0 + 2, TEXT("C · 视角"), 1280, 31, 12.f, bHoverView ? Accent : WithA(Cream, 0.9f), FontBold, 0.5f);

			Box(L0 + 1, 1348, 22, 60, 38, 19.f, SR(8, 11, 17, bHoverPause ? 0.88f : 0.60f), bHoverPause ? WithA(Accent, 0.90f) : SR(255, 255, 255, 0.10f), bHoverPause ? 1.6f : 1.f);

			Text(L0 + 2, TEXT("Ⅱ"), 1378, 29, 14.f, bHoverPause ? Accent : WithA(Cream, 0.9f), FontBold, 0.5f);

		}



		// ---- toast (top centre, under view pill)

		if (U.ToastAlpha > 0.01f && !U.ToastText.IsEmpty())

		{

			const float A = FMath::Clamp(U.ToastAlpha, 0.f, 1.f);

			const float TY = 76.f - (1.f - A) * 8.f;

			const bool bSub = !U.ToastSub.IsEmpty();

			const float TH = bSub ? 58.f : 42.f;

			Box(L0 + 3, 500, TY, 440, TH, 14.f, SR(8, 11, 17, 0.82f * A), WithA(U.ToastAccent, 0.36f * A), 1.f);

			Box(L0 + 4, 500, TY + 12, 3.5f, TH - 24, 1.5f, WithA(U.ToastAccent, A));

			if (bSub)

			{

				Text(L0 + 4, U.ToastText, 720, TY + 9, 14.5f, WithA(Cream, A), FontBold, 0.5f);

				Text(L0 + 4, U.ToastSub, 720, TY + 32, 11.5f, WithA(U.ToastAccent, 0.95f * A), FontRegular, 0.5f);

			}

			else

			{

				Text(L0 + 4, U.ToastText, 720, TY + 11, 14.5f, WithA(Cream, A), FontBold, 0.5f);

			}

		}



		// ---- M3.2/M3.4 timed contract pill: 限时 N 秒 · 剩余 M 秒 · 提前送达 +¥B（超时后显示已超时 / 无时效奖；Result 页由下方结算卡负责，不重复画）

		if (U.TimeLimit > 0.f && U.State != EShanhaiState::Result)

		{

			const int32 Lim = FMath::RoundToInt(U.TimeLimit);

			const int32 El = U.Seconds;

			const bool bLate = El > Lim;

			const FLinearColor TC = bLate ? WithA(Cream, 0.55f) : Accent;

			const FString Txt = bLate

				? FString::Printf(TEXT("限时 %d 秒  ·  已超时 %d 秒  ·  无时效奖"), Lim, El - Lim)

				: FString::Printf(TEXT("限时 %d 秒  ·  剩余 %d 秒  ·  提前送达 +¥%d"), Lim, FMath::Max(0, Lim - El), U.TimeBonus);

			Box(L0 + 1, 28, 180, 372, 36, 18.f, SR(8, 11, 17, 0.66f), WithA(TC, bLate ? 0.30f : 0.55f), 1.2f);

			Box(L0 + 2, 46, 192, 3.5f, 12, 1.75f, WithA(TC, 0.95f));

			Text(L0 + 2, Txt, 60, 190, 12.f, bLate ? WithA(Cream, 0.72f) : TC, FontBold);

		}



		// ---- canal stage list

		if (bCanal && U.Stages.Num() > 0)

		{

			const float SY = 184.f;

			const float SH = 54.f + U.Stages.Num() * 27.f;

			Box(L0 + 1, 28, SY, 240, SH, 16.f, SR(8, 11, 17, 0.62f), SR(255, 255, 255, 0.08f), 1.f);

			Text(L0 + 2, TEXT("航 程  ·  三 桥 一 渡"), 46, SY + 15, 10.5f, WithA(Accent, 0.95f), FontBold);

			for (int32 i = 0; i < U.Stages.Num(); ++i)

			{

				const bool bDone = U.StageDone.IsValidIndex(i) && U.StageDone[i];

				const float RY = SY + 40.f + i * 27.f;

				FSlateRoundedBoxBrush DotB(bDone ? Accent : SR(255, 255, 255, 0.20f), 5.f);

				FSlateDrawElement::MakeBox(OutDrawElements, L0 + 2, PG(46, RY + 4, 10, 10), &DotB, ESlateDrawEffect::None, bDone ? Accent : SR(255, 255, 255, 0.20f));

				Text(L0 + 2, U.Stages[i], 66, RY, 13.f, bDone ? WithA(Cream, 0.96f) : WithA(Cream, 0.66f), bDone ? FontBold : FontRegular);

				if (bDone)

				{

					Text(L0 + 2, TEXT("✓"), 246, RY, 12.f, Accent, FontBold, 1.f);

				}

			}

		}



		// ---- status card (bottom-left)：燃油/车况 或 船体/航程 + M3 货物完好度 ----

		{

			const float SX = 28.f, SY = 766.f, SW = 300.f, SH = 108.f; // 原 796/78：顶边上移 30，底边仍是 874

			Box(L0 + 1, SX, SY, SW, SH, 16.f, SR(8, 11, 17, 0.62f), SR(255, 255, 255, 0.08f), 1.f);

			auto Meter = [&](int32 Row, const FString& Label, float Value, const FLinearColor& Col, const FString& ValueText, float BarW = 158.f)

			{

				const float RY = SY + 18.f + Row * 30.f;

				Text(L0 + 2, Label, SX + 18, RY - 2, 11.5f, Muted, FontRegular);

				Box(L0 + 2, SX + 62, RY + 4, BarW, 5, 2.5f, SR(255, 255, 255, 0.12f));

				Box(L0 + 3, SX + 62, RY + 4, BarW * FMath::Clamp(Value, 0.f, 1.f), 5, 2.5f, Col);

				Text(L0 + 2, ValueText, SX + SW - 18, RY - 3, 12.5f, Cream, FontBold, 1.f);

			};

			Meter(0, bCanal ? TEXT("船体") : TEXT("燃油"), U.Fuel, bCanal ? Good : Amber, FString::Printf(TEXT("%d%%"), FMath::RoundToInt(U.Fuel * 100.f)));

			Meter(1, bCanal ? TEXT("航程") : TEXT("车况"), U.Condition, bCanal ? Teal : Good, FString::Printf(TEXT("%d%%"), FMath::RoundToInt(U.Condition * 100.f)));

			// M3 货物完好度：颜色随档位（绿/橙/红），标签用 CargoName（鲜货/急件/茶瓷/建材/海货/鲜配），值 = 百分比 + 档名

			const FLinearColor CargoCol = (U.CargoGrade >= 2) ? Bad : (U.CargoGrade == 1 ? Amber : Good);

			const FString CargoLabel = U.CargoLabel.IsEmpty() ? FString(TEXT("货物")) : U.CargoLabel;

			const FString CargoTxt = FString::Printf(TEXT("%d%% %s"), FMath::RoundToInt(FMath::Clamp(U.Cargo, 0.f, 1.f) * 100.f), ShanhaiCargo::GradeName(U.CargoGrade));

			Meter(2, CargoLabel, U.Cargo, CargoCol, CargoTxt, 132.f);

		}



		// ---- M3 cargo alert pill（左下，状态卡正上方；持续告警，不受 toast 冷却影响）----

		if (U.State == EShanhaiState::Playing && !U.CargoAlert.IsEmpty())

		{

			const float Pulse = 0.5f + 0.5f * FMath::Sin(T * 6.0f);

			const FLinearColor AC = (U.CargoGrade >= 2) ? Bad : Amber;

			Box(L0 + 1, 28, 720, 320, 38, 12.f, SR(8, 11, 17, 0.80f), WithA(AC, 0.45f + 0.45f * Pulse), 1.4f);

			Box(L0 + 2, 40, 732, 3.5f, 14, 1.75f, WithA(AC, 0.95f));

			Text(L0 + 2, U.CargoAlert, 52, 731, 12.f, AC, FontBold);

		}



		// ---- speed gauge (bottom centre)

		{

			const float CX = 720.f, CY = 840.f, R = 66.f;

			const float A0 = 198.f, A1 = 342.f;

			// M2.3: draw the arc as Box-dots (pixel-accurate). The old MakeLines arc on a viewport-sized paint geometry was

			// DPI-scaled and ended up as a stray orange quarter-arc at the lower left of the truck; now the gauge arc sits

			// where it belongs: over the speed digits, well below the bottom hint line.

			auto ArcDots = [&](float Frac, const FLinearColor& Col, float Rad, float Thick)

			{

				const int32 N = 46;

				const int32 Count = FMath::Max(1, FMath::RoundToInt(N * FMath::Clamp(Frac, 0.0f, 1.f)));

				for (int32 i = 0; i <= Count; ++i)

				{

					const float A = FMath::DegreesToRadians(FMath::Lerp(A0, A1, (float)i / (float)N));

					Box(L0 + 2, CX + Rad * FMath::Cos(A) - Thick * 0.5f, CY + Rad * FMath::Sin(A) - Thick * 0.5f, Thick, Thick, Thick * 0.5f, Col);

				}

			};

			ArcDots(1.f, SR(255, 255, 255, 0.16f), R, 5.5f);

			ArcDots(FMath::Clamp(U.SpeedNorm, 0.f, 1.f), Accent, R, 5.5f);

			// ticks just outside the arc

			for (int32 i = 0; i <= 10; ++i)

			{

				const float A = FMath::DegreesToRadians(FMath::Lerp(A0, A1, i / 10.f));

				const float C = FMath::Cos(A), S = FMath::Sin(A);

				Box(L0 + 2, CX + (R + 15) * C - 1.2f, CY + (R + 15) * S - 2.2f, 2.4f, 4.4f, 1.2f, SR(255, 255, 255, i % 5 == 0 ? 0.55f : 0.22f));

			}

			const FString SpeedStr = FString::FromInt(FMath::Max(0, FMath::RoundToInt(U.SpeedKmh)));

			Text(L0 + 3, SpeedStr, CX, CY - 37, 44.f, Cream, FontNumeric, 0.5f);

			Text(L0 + 3, bCanal ? TEXT("k n / h") : TEXT("k m / h"), CX, CY - 2, 9.5f, Muted, FontRegular, 0.5f);

			// gear pill

			const FString GearStr = U.Gear > 0 ? FString::Printf(TEXT("D%d"), U.Gear) : TEXT("R");

			Box(L0 + 3, CX + 84, CY - 26, 34, 23, 7.f, SR(8, 11, 17, 0.72f), WithA(Accent, 0.55f), 1.f);

			Text(L0 + 4, GearStr, CX + 101, CY - 22, 11.5f, Accent, FontBold, 0.5f);

			// cruise badge

			if (U.bCruise)

			{

				Box(L0 + 3, CX - 46, CY - 116, 92, 25, 12.5f, SR(8, 11, 17, 0.76f), WithA(Accent, 0.75f), 1.f);

				Text(L0 + 4, bCanal ? TEXT("定速巡航") : TEXT("自动巡航"), CX, CY - 111, 10.5f, Accent, FontBold, 0.5f);

			}

			// mode signature under gauge

			Text(L0 + 2, bCanal ? TEXT("枫 桥 号  ·  内 河 货 船") : TEXT("山 海 重 卡  ·  4 × 2  牵 引 车"), CX, CY + 27, 9.5f, WithA(Cream, 0.55f), FontBold, 0.5f);

		}



		// ---- hint line above gauge

		// M2.3: in the first-person cockpit the bottom-centre caption would sit on top of the dashboard / instrument cluster

		// (the same hint already lives in the top-left route card), so only draw it in the chase & close views.

		if (!U.Hint.IsEmpty() && !U.bFirstPerson)

		{

			Text(L0 + 2, U.Hint, 720, 702, 12.5f, WithA(Cream, 0.88f), FontRegular, 0.5f);

		}



		// ---- controls card (bottom-right)

		{

			const float KX = 1108.f, KW = 304.f;

			const float KY = bCanal ? 780.f : 752.f;

			const float KH = bCanal ? 94.f : 122.f;

			Box(L0 + 1, KX, KY, KW, KH, 16.f, SR(8, 11, 17, 0.62f), SR(255, 255, 255, 0.08f), 1.f);

			float X = KX + 16.f, Y = KY + 14.f;

			X += Key(L0 + 2, TEXT("W"), X, Y) + 3.f; X += Key(L0 + 2, TEXT("A"), X, Y) + 3.f; X += Key(L0 + 2, TEXT("S"), X, Y) + 3.f; X += Key(L0 + 2, TEXT("D"), X, Y) + 8.f;

			X += Text(L0 + 2, bCanal ? TEXT("进车 · 转舵 · 倒车") : TEXT("油门 · 转向 · 刹车"), X, Y + 3, 11.5f, Muted, FontRegular) + 12.f;

			X = KX + 16.f; Y += 28.f;

			X += Key(L0 + 2, bCanal ? TEXT("F") : TEXT("Space"), X, Y) + 6.f;

			X += Text(L0 + 2, bCanal ? TEXT("定速巡航") : TEXT("手刹"), X, Y + 3, 11.5f, Muted, FontRegular) + 12.f;

			X += Key(L0 + 2, TEXT("E"), X, Y) + 6.f;

			X += Text(L0 + 2, bCanal ? TEXT("系缆靠泊") : TEXT("靠台卸货"), X, Y + 3, 11.5f, Muted, FontRegular) + 12.f;

			if (!bCanal)

			{

				X += Key(L0 + 2, TEXT("F"), X, Y) + 6.f;

				Text(L0 + 2, TEXT("巡航"), X, Y + 3, 11.5f, Muted, FontRegular);

			}

			X = KX + 16.f; Y += 28.f;

			X += Key(L0 + 2, TEXT("C"), X, Y) + 6.f;

			X += Text(L0 + 2, TEXT("视角"), X, Y + 3, 11.5f, Muted, FontRegular) + 14.f;

			if (!bCanal)

			{

				X += Key(L0 + 2, TEXT("F4"), X, Y) + 6.f;

				X += Text(L0 + 2, TEXT("驾驶座"), X, Y + 3, 11.5f, Muted, FontRegular) + 14.f;

			}

			X += Key(L0 + 2, TEXT("H"), X, Y) + 6.f;

			X += Text(L0 + 2, TEXT("鸣笛"), X, Y + 3, 11.5f, Muted, FontRegular) + 14.f;

			if (bCanal)

			{

				X += Key(L0 + 2, TEXT("Esc"), X, Y) + 6.f;

				Text(L0 + 2, TEXT("暂停"), X, Y + 3, 11.5f, Muted, FontRegular);

			}

			if (!bCanal)

			{

				X = KX + 16.f; Y += 28.f;

				X += Text(L0 + 2, TEXT("右键拖动 · 环视"), X, Y + 3, 11.5f, Muted, FontRegular) + 12.f;

				X += Key(L0 + 2, TEXT("M"), X, Y) + 6.f;

				X += Text(L0 + 2, TEXT("音量"), X, Y + 3, 11.5f, Muted, FontRegular) + 12.f;

				X += Key(L0 + 2, TEXT("Esc"), X, Y) + 6.f;

				Text(L0 + 2, TEXT("暂停"), X, Y + 3, 11.5f, Muted, FontRegular);

			}

		}



		// ---- F4 seat / FOV adjustment panel (truck first-person cockpit)

		if (U.bSeatMenu && U.State == EShanhaiState::Playing)

		{

			const float SPX = 924.f, SPY = 232.f, SPW = 456.f, SPH = 356.f;

			Box(L0 + 6, SPX, SPY, SPW, SPH, 18.f, SR(8, 11, 17, 0.88f), SR(255, 255, 255, 0.12f), 1.f);

			Box(L0 + 7, SPX + 20.f, SPY + 22.f, 4.f, 22.f, 2.f, Amber);

			Text(L0 + 8, TEXT("驾驶座调节"), SPX + 34.f, SPY + 19.f, 18.f, Cream, FontBold);

			Text(L0 + 8, TEXT("ETS2 式 · F4 关闭"), SPX + SPW - 22.f, SPY + 25.f, 10.5f, Muted, FontRegular, 1.f);

			Box(L0 + 7, SPX + 20.f, SPY + 56.f, SPW - 40.f, 1.f, 0.f, SR(255, 255, 255, 0.10f));

			for (int32 i = 0; i < 6; ++i)

			{

				const float RY = SPY + 70.f + i * 40.f;

				const bool bSel = (U.SeatSel == i);

				if (bSel)

				{

					Box(L0 + 7, SPX + 16.f, RY - 5.f, SPW - 32.f, 34.f, 9.f, SR(255, 158, 78, 0.15f), SR(255, 158, 78, 0.38f), 1.f);

				}

				FString Label = U.SeatRows[i], Value;

				U.SeatRows[i].Split(TEXT("|"), &Label, &Value);

				Text(L0 + 8, Label, SPX + 32.f, RY + 4.f, 12.5f, bSel ? Cream : WithA(Cream, 0.80f), bSel ? FontBold : FontRegular);

				const FString VStr = bSel ? FString::Printf(TEXT("<  %s  >"), *Value) : Value;

				Text(L0 + 8, VStr, SPX + SPW - 30.f, RY + 4.f, 12.5f, bSel ? Amber : WithA(Cream, 0.78f), bSel ? FontBold : FontRegular, 1.f);

			}

			Box(L0 + 7, SPX + 20.f, SPY + SPH - 50.f, SPW - 40.f, 1.f, 0.f, SR(255, 255, 255, 0.08f));

			Text(L0 + 8, TEXT("W / S 选择    A / D 调整    R 恢复默认"), SPX + SPW * 0.5f, SPY + SPH - 34.f, 11.f, Muted, FontRegular, 0.5f);

		}



		// ---- interact prompt

		if (U.bCanInteract && U.State == EShanhaiState::Playing)

		{

			const float Pulse = 0.5f + 0.5f * FMath::Sin(T * 4.0f);

			Box(L0 + 5, 548, 604, 344, 48, 24.f, WithA(Accent, 0.92f + 0.06f * Pulse), WithA(Cream, 0.5f), 1.5f);

			Text(L0 + 6, U.InteractText, 720, 617, 16.f, Ink, FontBold, 0.5f);

		}

	}



	// =====================================================================================

	//  PAUSE

	// =====================================================================================

	if (U.State == EShanhaiState::Paused)

	{

		Box(L0 + 10, 0, 0, 1440, 900, 0.f, SR(3, 5, 9, 0.62f));

		Box(L0 + 11, 436, 230, 568, 402, 22.f, SR(10, 14, 21, 0.94f), SR(255, 255, 255, 0.12f), 1.2f);

		Text(L0 + 12, TEXT("R E S T   A   W H I L E"), 720, 262, 10.5f, WithA(Accent, 0.9f), FontBold, 0.5f);

		Text(L0 + 12, TEXT("休息一下"), 720, 284, 46.f, Cream, FontDisplay, 0.5f);

		Text(L0 + 12, TEXT("路还长，风景不会跑。"), 720, 354, 14.f, WithA(Cream, 0.75f), FontRegular, 0.5f);

		Box(L0 + 12, 500, 390, 440, 1, 0.f, SR(255, 255, 255, 0.10f));

		Text(L0 + 12, TEXT("计时已暂停 · 碰撞、车况与货物保持原样"), 720, 408, 12.5f, Muted, FontRegular, 0.5f);

		// resume button

		Box(L0 + 12, 478, 546, 234, 52, 26.f, Accent);

		Text(L0 + 13, TEXT("继续旅程"), 595, 559, 17.f, Ink, FontBold, 0.5f);

		Text(L0 + 13, TEXT("Esc"), 595, 580, 8.5f, WithA(Ink, 0.62f), FontBold, 0.5f);

		// menu button

		Box(L0 + 12, 728, 546, 234, 52, 26.f, SR(255, 255, 255, 0.06f), SR(255, 255, 255, 0.22f), 1.f);

		Text(L0 + 13, TEXT("回到主菜单"), 845, 559, 17.f, Cream, FontBold, 0.5f);

		Text(L0 + 13, TEXT("M"), 845, 580, 8.5f, Muted, FontBold, 0.5f);

		// M3.3: settings entry on the pause card (key O or click)

		{

			const bool bHover = U.bHoverMenuSettings;

			Box(L0 + 12, 590, 602, 260, 30, 15.f, SR(255, 255, 255, bHover ? 0.10f : 0.05f), bHover ? WithA(Amber, 0.80f) : SR(255, 255, 255, 0.18f), 1.f);

			Text(L0 + 13, TEXT("O · 设置（画质 / 音量）"), 720, 609, 10.5f, bHover ? Amber : WithA(Cream, 0.82f), FontBold, 0.5f);

		}

		Text(L0 + 12, TEXT("W A S D  驾驶   ·   C  切换视角   ·   H  鸣笛"), 720, 688, 11.f, WithA(Cream, 0.52f), FontRegular, 0.5f);

		if (U.bShowSettings) { DrawSettings(); }

		return L0 + 14;

	}



	// =====================================================================================

	//  RESULT

	// =====================================================================================

	if (U.State == EShanhaiState::Result)

	{

		Box(L0 + 10, 0, 0, 1440, 900, 0.f, SR(3, 5, 9, 0.58f));

		Box(L0 + 11, 380, 104, 680, 692, 24.f, SR(10, 14, 21, 0.95f), SR(255, 255, 255, 0.12f), 1.2f);

		Text(L0 + 12, TEXT("本 程 结 算   ·   S E T T L E D"), 720, 138, 10.5f, WithA(Accent, 0.92f), FontBold, 0.5f);

		// grade medallion

		{

			const float GX = 478.f, GY = 254.f, GR = 52.f;

			Box(L0 + 12, GX - GR, GY - GR, GR * 2, GR * 2, GR, WithA(Accent, 0.14f), WithA(Accent, 0.95f), 2.f);

			Text(L0 + 13, U.ResultGrade, GX, GY - 35, 54.f, Accent, FontBold, 0.5f);

			Text(L0 + 12, TEXT("评 级"), GX, GY + 60, 9.5f, Muted, FontBold, 0.5f);

		}

		Text(L0 + 12, U.ResultTitle, 552, 210, 38.f, Cream, FontDisplay);

		Text(L0 + 12, U.ResultSub, 554, 276, 13.f, WithA(Cream, 0.72f), FontRegular);

		// ---- M3.5: three-star rating row (★ earned / ☆ missed) with per-star labels + "+N 星 · 累计 M / 72" ----

		{

			static const float StarX[3] = { 554.f, 588.f, 622.f };

			for (int32 s = 0; s < 3; ++s)

			{

				const bool bOk = U.ResultStarOK[s];

				Text(L0 + 13, bOk ? TEXT("★") : TEXT("☆"), StarX[s], 297, 25.f, bOk ? Gold : WithA(Cream, 0.24f), FontBold);

				Text(L0 + 12, U.ResultStarLabels[s], StarX[s] + 12.5f, 329, 8.5f, bOk ? WithA(Gold, 0.95f) : WithA(Cream, 0.34f), FontBold, 0.5f);

			}

			Text(L0 + 13, FString::Printf(TEXT("+%d 星"), U.ResultStars), 676, 303, 16.f, U.ResultStars > 0 ? Amber : WithA(Cream, 0.42f), FontBold);

			Text(L0 + 12, U.ResultStars > 0 ? FString::Printf(TEXT("累计 ★ %d  ·  成就 %d / %d"), U.TotalStars, Owner->GetCareer().Achievements.Num(), ShanhaiCareer::Achievements().Num()) : FString::Printf(TEXT("累计 ★ %d  ·  再稳一点，下一趟拿星"), U.TotalStars), 1040, 307, 10.5f, WithA(Cream, 0.58f), FontRegular, 1.f);

		}

		Box(L0 + 12, 440, 344, 560, 1, 0.f, SR(255, 255, 255, 0.10f));

		for (int32 i = 0; i < U.ResultStats.Num(); ++i)

		{

			const float RY = 352.f + i * 36.f; // M3: 5 行明细（原 4 行 360+39）

			FString Label = U.ResultStats[i], Value;

			U.ResultStats[i].Split(TEXT("|"), &Label, &Value);

			Text(L0 + 12, Label, 452, RY, 14.5f, Muted, FontRegular);

			Text(L0 + 12, Value, 996, RY - 1, 15.5f, Cream, FontBold, 1.f);

			if (i < U.ResultStats.Num() - 1)

			{

				Box(L0 + 12, 452, RY + 30, 536, 1, 0.f, SR(255, 255, 255, 0.055f));

			}

		}

		{

			const float RY = 548.f;

			Box(L0 + 12, 440, RY - 6, 560, 74, 14.f, WithA(Accent, 0.08f), WithA(Accent, 0.28f), 1.f);

			Text(L0 + 13, TEXT("本程运费"), 460, RY + 10, 13.5f, WithA(Cream, 0.82f), FontRegular);

			Text(L0 + 13, TEXT("含零碰撞平稳奖励"), 460, RY + 34, 10.5f, Muted, FontRegular);

			Text(L0 + 13, FString::Printf(TEXT("¥ %s"), *FText::AsNumber(U.Money > 0 ? U.Money : 0).ToString()), 984, RY + 8, 36.f, Accent, FontNumeric, 1.f);

		}

		// M3.4: long breakdowns (extra 天气 / 时效 / 货损 terms) wrap onto two compact lines so the note stays inside the card.

		// Short notes (<= ~104 display units: clean mountain / highway runs) keep the original single line at 12 pt.

		{

			auto WidthUnits = [](const FString& Str) { float W = 0.f; for (const TCHAR Ch : Str) { W += (Ch >= 0x2E80) ? 2.0f : 1.0f; } return W; };

			const float WU = WidthUnits(U.ResultReward);

			if (WU > 106.f)

			{

				int32 Cut = INDEX_NONE;

				U.ResultReward.FindChar(TCHAR(0x7D2F), Cut); // '累' (start of 累计 ¥… · 已完成 N 趟)

				const FString Head = (Cut > 0) ? U.ResultReward.Left(Cut).TrimEnd() : U.ResultReward;

				const FString Tail = (Cut > 0) ? U.ResultReward.Mid(Cut) : FString();

				Text(L0 + 12, Head, 720, 628, WidthUnits(Head) > 106.f ? 10.5f : 11.5f, Muted, FontRegular, 0.5f);

				if (!Tail.IsEmpty()) Text(L0 + 12, Tail, 720, 651, 11.f, WithA(Cream, 0.56f), FontRegular, 0.5f);

			}

			else

			{

				Text(L0 + 12, U.ResultReward, 720, 640, 12.f, Muted, FontRegular, 0.5f);

			}

		}

		// buttons

		Box(L0 + 12, 440, 696, 262, 52, 26.f, Accent);

		Text(L0 + 13, TEXT("再来一趟  ·  R"), 571, 712, 15.5f, Ink, FontBold, 0.5f);

		Box(L0 + 12, 720, 696, 280, 52, 26.f, SR(255, 255, 255, 0.05f), SR(255, 255, 255, 0.22f), 1.f);

		Text(L0 + 13, TEXT("回到车库  ·  Enter"), 860, 712, 15.5f, Cream, FontBold, 0.5f);

		Text(L0 + 12, TEXT("按 1 / 2 / 3 直选其他合同  ·  R 按当前合同再来一趟"), 720, 770, 10.5f, WithA(Cream, 0.45f), FontRegular, 0.5f);

		return L0 + 14;

	}



	// =====================================================================================

	//  M4 GAMEPLAY PAGES (gameplay-core): market / explore + achievements / garage ops

	//  + multi-stop HUD strip + M4 result line. Data is read live from Owner->GetCareer().

	// =====================================================================================

	if (U.State == EShanhaiState::Market || U.State == EShanhaiState::Explore)

	{

		const FShanhaiCareer& GC = Owner->GetCareer();

		using namespace ShanhaiGameplayUi;

		auto Pill = [&](int32 Layer, float X, float Y, float W, float H, const FString& Label, bool bOn, const FLinearColor& Accent, float FontSize = 11.5f)

		{

			Box(Layer, X, Y, W, H, H * 0.5f, bOn ? Accent : SR(255, 255, 255, 0.05f), bOn ? WithA(Cream, 0.55f) : SR(255, 255, 255, 0.16f), 1.f);

			Text(Layer + 1, Label, X + W * 0.5f, Y + (H - FontSize * 1.35f) * 0.5f, FontSize, bOn ? Ink : WithA(Cream, 0.78f), FontBold, 0.5f);

		};

		auto Bar = [&](int32 Layer, float X, float Y, float W, float H, float Frac, const FLinearColor& Col)

		{

			Box(Layer, X, Y, W, H, H * 0.5f, SR(255, 255, 255, 0.10f));

			const float F = FMath::Clamp(Frac, 0.f, 1.f);

			if (F > 0.004f) Box(Layer + 1, X, Y, W * F, H, H * 0.5f, Col);

		};

		auto TopChrome = [&](const TCHAR* Kicker, const FString& Title, const FString& Right1, const FString& Right2)

		{

			Box(L0, 0, 0, 1440, 900, 0.f, SR(4, 7, 12, 0.91f));

			Box(L0, 0, 0, 1440, 4, 0.f, WithA(Amber, 0.85f));

			Text(L0 + 1, Kicker, 84, 28, 9.5f, WithA(Amber, 0.92f), FontBold);

			Text(L0 + 1, Title, 82, 44, 31.f, Cream, FontDisplay);

			Text(L0 + 1, TEXT("山海之间  ·  中国公路模拟"), 1356, 22, 9.f, WithA(Cream, 0.38f), FontRegular, 1.f);

			if (!Right1.IsEmpty()) Text(L0 + 1, Right1, 1356, 38, 16.f, Amber, FontNumeric, 1.f);

			if (!Right2.IsEmpty()) Text(L0 + 1, Right2, 1356, 64, 10.2f, WithA(Cream, 0.60f), FontRegular, 1.f);

			Box(L0 + 1, 84, 100, 1272, 1, 0.f, SR(255, 255, 255, 0.10f));

		};



		// ---------------------------------------------------------------------------------

		//  MARKET / DAILY / FEATURED

		// ---------------------------------------------------------------------------------

		if (U.State == EShanhaiState::Market)

		{

			static const TCHAR* TabNames[4] = { TEXT("货运市场"), TEXT("每日挑战"), TEXT("特色合同"), TEXT("自有挂车") };

			const int32 Tab = FMath::Clamp(U.MarketTab, 0, 3);

			const TArray<FMarketOffer> List = BuildTabList(GC, Tab, U.MarketCity, U.MarketCargo, U.MarketSort, U.MarketMaxOnly != 0);

			const int32 N = List.Num();

			const int32 Sel = FMath::Clamp(U.MarketSel, 0, FMath::Max(0, N - 1));

			const int32 Scroll = FMath::Clamp(U.MarketScroll, 0, FMath::Max(0, N - MarketRowsVisible));

			const int32 CurTrailerType = ShanhaiCompany::CurrentTrailerType(GC);

			const FString CurTrailerName = CurTrailerType >= 0 ? FString(ShanhaiCompany::TrailerTypeName(CurTrailerType)) : FString(TEXT("未挂挂车"));

			const FString R2 = FString::Printf(TEXT("Lv.%d %s  ·  当前 %s  ·  有效载重 %.1ft  ·  挂车 %s  ·  可用额度 ¥%s  ·  %s"), GC.Level, ShanhaiCareer::LevelTitle(GC.Level), *ShanhaiCareer::CurrentTruck(GC).Name, ShanhaiCompany::EffectiveLoadT(GC), *CurTrailerName, *Money(ShanhaiCareer::AvailableCredit(GC)), *ShanhaiMarket::DayLabel(ShanhaiMarket::GameTodayKey(GC)));

			TopChrome(TEXT("F R E I G H T   M A R K E T   ·   M 5"), TabNames[Tab], FString::Printf(TEXT("¥ %s"), *Money(GC.Money)), R2);

			for (int32 t = 0; t < 4; ++t) { Pill(L0 + 2, 84.f + t * 208.f, 112.f, 196.f, 38.f, FString::Printf(TEXT("%s  %d"), TabNames[t], TabTotal(GC, t)), Tab == t, t == 1 ? Gold : (t == 3 ? Teal : Amber), 12.5f); }

			Text(L0 + 2, Tab == 1 ? TEXT("每日 0 点刷新  ·  同日 3 单按日期 seed 固定  ·  全部完成得连签奖励") : (Tab == 3 ? TEXT("自有挂车专线  ·  仅显示当前挂车匹配货源  ·  报酬 ×1.35 · 时限 ×0.8") : TEXT("W / S 选择  ·  Enter 接单  ·  Tab 切页签  ·  Esc 返回")), 1356, 124, 10.f, WithA(Cream, 0.46f), FontRegular, 1.f);



			if (Tab != 1)

			{

				for (int32 c = 0; c < 5; ++c) Pill(L0 + 2, 84.f + c * 86.f, 162.f, 80.f, 30.f, MarketCityLabel(c), U.MarketCity == c, Amber, 11.f);

				Pill(L0 + 2, 520.f, 162.f, 150.f, 30.f, FString::Printf(TEXT("货类 · %s"), *CargoFilterLabel(U.MarketCargo)), U.MarketCargo != 0, Teal, 10.5f);

				Pill(L0 + 2, 680.f, 162.f, 130.f, 30.f, FString::Printf(TEXT("排序 · %s"), *SortLabel(U.MarketSort)), U.MarketSort != 0, Teal, 10.5f);

				Pill(L0 + 2, 820.f, 162.f, 110.f, 30.f, TEXT("仅可接单"), U.MarketMaxOnly != 0, Teal, 10.5f);

				if (Tab == 3) Pill(L0 + 2, 940.f, 162.f, 176.f, 30.f, FString::Printf(TEXT("挂车 · %s"), *CurTrailerName), CurTrailerType >= 0, Teal, 10.f);

				Text(L0 + 2, FString::Printf(TEXT("本次刷新 #%d  ·  %s后自动换一批"), GC.MarketRefresh, *Hms((float)ShanhaiMarket::SecondsToMarketRefresh(GC))), 1356, 168, 9.5f, WithA(Cream, 0.44f), FontRegular, 1.f);

			}

			else

			{

				const int32 Done = ShanhaiMarket::DailyDoneCount(GC);

				const int32 NextStreak = (GC.DailyLastCompleteDay == ShanhaiMarket::YesterdayOf(ShanhaiMarket::GameTodayKey(GC))) ? FMath::Min(GC.DailyStreak + 1, 99) : 1;

				Box(L0 + 2, 84, 160, 1272, 34, 10.f, SR(30, 25, 16, 0.72f), WithA(Gold, 0.30f), 1.f);

				Text(L0 + 3, FString::Printf(TEXT("每日挑战  ·  %s  ·  已完成 %d / 3  ·  连签 %d 天（最佳 %d）  ·  今日全清奖励 ¥%s（连签 %d）  ·  距次日刷新 %s"),

					*ShanhaiMarket::DayLabel(ShanhaiMarket::GameTodayKey(GC)), Done, GC.DailyStreak, GC.DailyBestStreak, *Money(ShanhaiMarket::DailyClearBonusForStreak(NextStreak)), NextStreak, *Hms((float)ShanhaiMarket::SecondsToMidnight(GC))), 102, 169, 10.5f, WithA(Cream, 0.80f), FontRegular);

			}



			Text(L0 + 2, Tab == 1 ? TEXT("今日 3 单  ·  全部完成触发全清奖励与连签") : (Tab == 3 ? FString::Printf(TEXT("当前挂车：%s  ·  显示 %d–%d / 共 %d 条匹配专线"), *CurTrailerName, N == 0 ? 0 : Scroll + 1, FMath::Min(N, Scroll + MarketRowsVisible), N) : FString::Printf(TEXT("显示 %d–%d / 共 %d 条"), N == 0 ? 0 : Scroll + 1, FMath::Min(N, Scroll + MarketRowsVisible), N)), 84, 210, 10.f, WithA(Cream, 0.50f), FontRegular);

			if (Tab != 1) Text(L0 + 2, FString::Printf(TEXT("筛选：%s%s%s%s"), *MarketCityLabel(U.MarketCity), U.MarketCargo > 0 ? *FString::Printf(TEXT(" · %s"), *CargoFilterLabel(U.MarketCargo)) : TEXT(""), U.MarketMaxOnly ? TEXT(" · 仅可接单") : TEXT(""), Tab == 3 ? TEXT(" · 自有挂车专线（18 货类 × 3 类挂车）") : TEXT("")), 780, 210, 10.f, WithA(Cream, 0.50f), FontRegular, 1.f);



			if (N == 0)

			{

				Box(L0 + 2, MarketListX, MarketRowTop, MarketListW, 168, 16.f, SR(12, 16, 24, 0.85f), SR(255, 255, 255, 0.08f), 1.f);

				if (Tab == 3)

				{

					Text(L0 + 3, CurTrailerType >= 0 ? TEXT("当前筛选下没有匹配的自有挂车专线") : TEXT("尚未挂载挂车 · 去挂车页购入并挂上挂车"), MarketListX + MarketListW * 0.5f, MarketRowTop + 42, 16.f, WithA(Cream, 0.75f), FontBold, 0.5f);

					Text(L0 + 3, CurTrailerType >= 0 ? TEXT("可尝试 A / D 换城市、Z / X 换货类，或 M 取消「仅可接单」；每小时/完成订单后自动补位") : TEXT("厢式可拉快递/家电 · 冷藏可拉水果与冷链 · 平板可拉钢材/水泥/玻璃；挂上后回到本页即可接专线"), MarketListX + MarketListW * 0.5f, MarketRowTop + 76, 10.f, Muted, FontRegular, 0.5f);

					Text(L0 + 3, TEXT("自有挂车专线：报酬 ×1.35、时限 ×0.8；通用货源（旧 12 类）任意挂车均可接"), MarketListX + MarketListW * 0.5f, MarketRowTop + 104, 9.5f, WithA(Teal, 0.62f), FontRegular, 0.5f);

				}

				else

				{

					Text(L0 + 3, TEXT("没有符合条件的运单"), MarketListX + MarketListW * 0.5f, MarketRowTop + 52, 17.f, WithA(Cream, 0.75f), FontBold, 0.5f);

					Text(L0 + 3, TEXT("按 A / D 换城市  ·  Z / X 换货类  ·  M 取消“仅可接单”"), MarketListX + MarketListW * 0.5f, MarketRowTop + 88, 11.f, Muted, FontRegular, 0.5f);

				}

			}

			for (int32 r = 0; r < MarketRowsVisible; ++r)

			{

				const int32 i = Scroll + r;

				if (i >= N) break;

				const FMarketOffer& O = List[i];

				const FShanhaiContractDef& D = O.Def;

				const float RY = MarketRowTop + r * MarketRowStep;

				const bool bSel = (i == Sel);

				const bool bOwn = D.bOwnTrailer || Tab == 3;

				const bool bCo = D.bCompanyOrder;

				const FLinearColor Col = ShanhaiCargo::TypeColor(D.CargoType);

				Box(L0 + 2, MarketListX, RY, MarketListW, MarketRowH, 14.f, bSel ? SR(33, 27, 18, 0.96f) : SR(13, 17, 25, 0.90f), bSel ? WithA(Amber, 0.85f) : (bOwn ? WithA(Teal, 0.34f) : SR(255, 255, 255, 0.075f)), bSel ? 1.8f : 1.f);

				if (bSel) Box(L0 + 3, MarketListX, RY + 14, 4, MarketRowH - 28, 2.f, Amber);

				Box(L0 + 3, MarketListX + 16, RY + 20, 38, 38, 10.f, WithA(Col, 0.20f), WithA(Col, 0.80f), 1.2f);

				Text(L0 + 4, FString::Printf(TEXT("%02d"), i + 1), MarketListX + 35, RY + 28, 15.f, Col, FontNumeric, 0.5f);

				Text(L0 + 4, bOwn ? FString::Printf(TEXT("◆ %s"), *D.Title) : (bCo ? FString::Printf(TEXT("◇ %s"), *D.Title) : D.Title), MarketListX + 66, RY + 9, 16.f, bOwn ? Teal : Cream, FontBold);

				FString Sub;

				if (bOwn)

				{

					Sub = FString::Printf(TEXT("自有专线 · %s · %s · 需 %s挂车 · %s"), *CargoClassName((int32)D.CargoType), *CityLabel(D.CityId), *ShanhaiCompany::TrailerTypeMaskLabel(D.TrailerMask), D.TimeLimit > 0.f ? *FString::Printf(TEXT("限时 %s"), *MmSs(ShanhaiCareer::EffectiveTimeLimit(GC, D))) : TEXT("不限时"));

					Sub += FString::Printf(TEXT(" · Lv.%d · %.1ft"), D.MinLevel, (float)D.WeightT);

				}

				else if (bCo)

				{

					Sub = FString::Printf(TEXT("公司承运单 · %s · %s · Lv.%d · %.1ft"), *CargoClassName((int32)D.CargoType), *CityLabel(D.CityId), D.MinLevel, (float)D.WeightT);

					if (D.TimeLimit > 0.f) Sub += FString::Printf(TEXT(" · 限时 %s"), *MmSs(ShanhaiCareer::EffectiveTimeLimit(GC, D)));

				}

				else

				{

					Sub = FString::Printf(TEXT("%s · %s · %s · "), *ShanhaiCareer::CargoClasses()[(int32)D.CargoType].Name, *D.CargoName, *CityLabel(D.CityId));

					for (int32 s = 0; s < D.Stops.Num(); ++s) { Sub += StopBadge(s); if (s + 1 < D.Stops.Num()) Sub += TEXT("→"); }

					Sub += FString::Printf(TEXT(" · %s"), *ShiftLabel(D.Shift));

					if (D.TimeLimit > 0.f) Sub += FString::Printf(TEXT(" · 限时 %s"), *MmSs(ShanhaiCareer::EffectiveTimeLimit(GC, D)));

					Sub += FString::Printf(TEXT(" · Lv.%d · %.1ft"), D.MinLevel, (float)D.WeightT);

					if (D.TrailerMask != 0) Sub += FString::Printf(TEXT(" · 需%s挂车"), *ShanhaiCompany::TrailerTypeMaskLabel(D.TrailerMask));

				}

				Text(L0 + 4, Sub, MarketListX + 66, RY + 38, 10.5f, WithA(Cream, bOwn ? 0.56f : 0.62f), FontRegular);

				const FString Urg = UrgencyLabel(O.Urgency);

				if (!Urg.IsEmpty())

				{

					const FLinearColor UC = O.Urgency >= 2 ? Bad : Amber;

					Box(L0 + 4, MarketListX + MarketListW - 206, RY + 11, 40, 20, 10.f, WithA(UC, 0.18f), WithA(UC, 0.70f), 1.f);

					Text(L0 + 5, Urg, MarketListX + MarketListW - 186, RY + 14, 9.5f, UC, FontBold, 0.5f);

				}

				Text(L0 + 4, FString::Printf(TEXT("¥%s"), *Money(D.BaseReward + D.CleanBonus)), MarketListX + MarketListW - 16, RY + 9, 19.f, Amber, FontNumeric, 1.f);

				FString StateTxt;

				const bool bDoneToday = D.bDaily && ShanhaiMarket::IsDailyDone(GC, D.Id);

				FString LockWhy;

				const bool bCan = ShanhaiCareer::CanTakeContract(GC, D, &LockWhy);

				if (bDoneToday) StateTxt = TEXT("今日已送达 ✓");

				else if (!bCan) StateTxt = LockWhy;

				else if (bOwn) StateTxt = TEXT("自有挂车专线 · 可接 ✓");

				else if (bCo) StateTxt = TEXT("公司承运单 · 可接 ✓");

				else StateTxt = ShanhaiCareer::BestStarsFor(GC, D.Id) > 0 ? FString::Printf(TEXT("最佳 %s"), *ShanhaiCareer::StarString(ShanhaiCareer::BestStarsFor(GC, D.Id))) : FString(TEXT("尚未完成"));

				Text(L0 + 4, StateTxt, MarketListX + MarketListW - 16, RY + 44, 10.f, bDoneToday ? Good : (!bCan ? Bad : (bOwn || bCo ? Teal : WithA(Cream, 0.48f))), FontRegular, 1.f);

			}

			if (N > MarketRowsVisible)

			{

				const float TrackY = MarketRowTop, TrackH = MarketRowsVisible * MarketRowStep - 8.f;

				Box(L0 + 2, 786, TrackY, 5, TrackH, 2.5f, SR(255, 255, 255, 0.07f));

				const float H = FMath::Max(24.f, TrackH * (float)MarketRowsVisible / (float)N);

				const float Y = TrackY + (TrackH - H) * (float)Scroll / (float)FMath::Max(1, N - MarketRowsVisible);

				Box(L0 + 3, 786, Y, 5, H, 2.5f, WithA(Amber, 0.85f));

			}



			// ---- right detail panel ----

			if (N > 0 && List.IsValidIndex(Sel))

			{

				const FMarketOffer& O = List[Sel];

				const FShanhaiContractDef& D = O.Def;

				const bool bOwn = D.bOwnTrailer || Tab == 3;

				const bool bCo = D.bCompanyOrder;

				const float DX = MarketDetailX, DY = MarketRowTop, DW = MarketDetailW;

				const FLinearColor Col = ShanhaiCargo::TypeColor(D.CargoType);

				Box(L0 + 2, DX, DY, DW, 594, 18.f, SR(10, 14, 21, 0.95f), bOwn ? WithA(Teal, 0.30f) : SR(255, 255, 255, 0.10f), 1.2f);

				Box(L0 + 3, DX + 22, DY + 18, 4, 40, 2.f, Col);

				Text(L0 + 3, D.Title, DX + 36, DY + 15, 21.f, Cream, FontDisplay);

				Text(L0 + 3, FString::Printf(TEXT("%s  ·  Lv.%d  ·  %s  ·  %s"), *CityLabel(D.CityId), D.MinLevel, *ShanhaiCareer::CargoClasses()[(int32)D.CargoType].Name, *ShiftLabel(D.Shift)), DX + 36, DY + 49, 10.5f, WithA(Cream, 0.62f), FontRegular);

				Text(L0 + 3, FString::Printf(TEXT("个人最佳 %s"), *ShanhaiCareer::StarString(ShanhaiCareer::BestStarsFor(GC, D.Id))), DX + DW - 22, DY + 49, 10.5f, WithA(Gold, 0.9f), FontRegular, 1.f);

				if (bOwn || bCo)

				{

					const FString Kind = bOwn ? FString(TEXT("自有挂车专线")) : FString(TEXT("公司承运单"));

					const FLinearColor KC = bOwn ? Teal : Gold;

					const float KW = TextW(Kind, FontOf(FontBold, 9.f)) + 20.f;

					Box(L0 + 3, DX + 36, DY + 70, KW, 21, 10.5f, WithA(KC, 0.14f), WithA(KC, 0.62f), 1.f);

					Text(L0 + 4, Kind, DX + 36 + KW * 0.5f, DY + 74, 9.f, KC, FontBold, 0.5f);

					if (bOwn) Text(L0 + 3, FString::Printf(TEXT("需 %s挂车  ·  当前 %s"), *ShanhaiCompany::TrailerTypeMaskLabel(D.TrailerMask), *CurTrailerName), DX + DW - 22, DY + 75, 9.5f, WithA(Cream, 0.60f), FontRegular, 1.f);

				}

				float SY = DY + 100;

				Text(L0 + 3, FString::Printf(TEXT("停靠站点  %d 站  ·  按顺序低速停靠按 E"), D.Stops.Num()), DX + 22, SY, 9.5f, WithA(Amber, 0.9f), FontBold);

				SY += 20;

				for (int32 s = 0; s < D.Stops.Num(); ++s)

				{

					const FContractStopDef& St = D.Stops[s];

					Box(L0 + 3, DX + 22, SY, DW - 44, 36, 10.f, SR(255, 255, 255, 0.035f), SR(255, 255, 255, 0.07f), 1.f);

					Text(L0 + 4, StopBadge(s), DX + 34, SY + 7, 16.f, Amber, FontBold);

					Box(L0 + 4, DX + 62, SY + 9, 40, 19, 9.5f, WithA(Col, 0.18f), WithA(Col, 0.6f), 1.f);

					Text(L0 + 5, ActionVerb(St.Action), DX + 82, SY + 12, 9.5f, Col, FontBold, 0.5f);

					Text(L0 + 4, St.Name, DX + 112, SY + 8, 13.f, Cream, FontBold);

					Text(L0 + 4, FString::Printf(TEXT("%s · 奖励权重 ×%d"), *St.CargoTag, St.RewardWeight), DX + DW - 32, SY + 11, 9.5f, Muted, FontRegular, 1.f);

					SY += 42;

				}

				SY += 2;

				int32 WSum = 0; for (const FContractStopDef& St : D.Stops) WSum += FMath::Clamp(St.RewardWeight, 0, 3);

				const int32 EffLim = FMath::RoundToInt(ShanhaiCareer::EffectiveTimeLimit(GC, D));

				const int32 StopBonus = D.Stops.Num() >= 2 ? FMath::RoundToInt(0.03f * (float)D.BaseReward * (float)WSum) : 0;

				const int32 LongBonus = D.bLongHaul ? FMath::RoundToInt(0.10f * (float)D.BaseReward) : 0;

				const FString UrgName = UrgencyLabel(FMath::RoundToInt(D.Urgency));

				const FString TrailerReq = D.TrailerMask != 0 ? FString::Printf(TEXT("需 %s挂车"), *ShanhaiCompany::TrailerTypeMaskLabel(D.TrailerMask)) : FString(TEXT("通用货源 · 任意挂车"));

				const FString Meta[2][3] = {

					{ FString::Printf(TEXT("距离  %.1f km"), D.DistanceKm), FString::Printf(TEXT("载重  %.1f t / 上限 %.1f t"), (float)D.WeightT, ShanhaiCompany::EffectiveLoadT(GC)), FString::Printf(TEXT("紧急度  %s"), UrgName.IsEmpty() ? TEXT("普通") : *UrgName) },

					{ D.TimeLimit > 0.f ? FString::Printf(TEXT("限时  %s（有效）"), *MmSs((float)EffLim)) : FString(TEXT("限时  不限时")), FString::Printf(TEXT("易碎 %.2f · 温控 %.2f"), D.Fragility, D.TempSensitivity), bOwn ? TrailerReq : (D.SafeSpeed > 0.f ? FString::Printf(TEXT("安全车速  %.0f km/h"), D.SafeSpeed * 3.6f) : FString(TEXT("安全车速  —"))) }

				};

				for (int32 rr = 0; rr < 2; ++rr) for (int32 cc = 0; cc < 3; ++cc) Text(L0 + 3, Meta[rr][cc], DX + 22 + cc * ((DW - 44) / 3.f), SY + rr * 24, 10.5f, WithA(Cream, 0.66f), FontRegular);

				SY += 62;

				Box(L0 + 3, DX + 22, SY, DW - 44, 56, 12.f, WithA(Amber, 0.07f), WithA(Amber, 0.22f), 1.f);

				FString BR = FString::Printf(TEXT("基础 ¥%d  +  洁净 ¥%d"), D.BaseReward, D.CleanBonus);

				if (StopBonus > 0) BR += FString::Printf(TEXT("  +  多站 ¥%d"), StopBonus);

				if (D.BonusReward > 0) BR += FString::Printf(TEXT("  +  %s ¥%d"), D.bDaily ? TEXT("每日") : TEXT("招牌"), D.BonusReward);

				if (LongBonus > 0) BR += FString::Printf(TEXT("  +  长途 ¥%d"), LongBonus);

				Text(L0 + 4, BR, DX + 34, SY + 9, 10.5f, WithA(Cream, 0.82f), FontRegular);

				FString BR2 = bOwn ? FString(TEXT("自有挂车专线：报酬已 ×1.35、时限 ×0.8；含节能 +¥120 · 连洁 +¥40/连 · 满星 3★")) : FString(TEXT("另有节能 +¥120 · 连洁 +¥40/连（封顶 5）· 满星 3★"));

				if (D.TimeLimit > 0.f) BR2 += FString::Printf(TEXT(" · 按时 +¥%d"), D.TimeBonus);

				Text(L0 + 4, BR2, DX + 34, SY + 31, 9.5f, Muted, FontRegular);

				SY += 68;

				FString Why;

				const bool bCan = ShanhaiCareer::CanTakeContract(GC, D, &Why);

				if (!bCan) Text(L0 + 3, FString::Printf(TEXT("✗ %s"), *Why), DX + 22, SY + 4, 11.f, Bad, FontBold);

				else Text(L0 + 3, TEXT("✓ 符合等级、载重与挂车条件 · 可接单"), DX + 22, SY + 4, 11.f, Good, FontBold);

				Box(L0 + 3, DX + 18, DY + 522, DW - 36, 44, 22.f, bCan ? (bOwn ? Teal : Amber) : SR(255, 255, 255, 0.08f), bCan ? WithA(Cream, 0.45f) : SR(255, 255, 255, 0.16f), 1.f);

				Text(L0 + 4, bCan ? TEXT("Enter  ·  接受运单并出发") : TEXT("暂不可接单"), DX + DW * 0.5f, DY + 534, 14.5f, bCan ? Ink : WithA(Cream, 0.45f), FontBold, 0.5f);

			}

			Text(L0 + 2, Tab == 1 ? TEXT("Tab 切换页签  ·  W / S 选择  ·  Enter 接单  ·  Esc 返回") : TEXT("Tab 页签  ·  A/D 城市  ·  Z/X 货类（18 类）  ·  F 排序  ·  M 仅可接  ·  W/S 选择  ·  Enter 接单  ·  Esc 返回"), 84, 852, 10.f, WithA(Cream, 0.42f), FontRegular);

		}



		// ---------------------------------------------------------------------------------

		//  EXPLORE: city cards / achievements

		// ---------------------------------------------------------------------------------

		if (U.State == EShanhaiState::Explore)

		{

			const TArray<ShanhaiExplore::FCityCard> Cards = ShanhaiExplore::AllCards(GC);

			TopChrome(TEXT("C I T Y   M A S T E R Y   ·   E X P L O R A T I O N"), U.ExploreTab == 0 ? FString(TEXT("探索 · 城市名片")) : FString(TEXT("成就 · 里程碑")),

				FString::Printf(TEXT("成就 %d / %d"), GC.Achievements.Num(), ShanhaiCareer::Achievements().Num()),

				FString::Printf(TEXT("到访 %d/3  ·  地标 %d/20  ·  道路 %d  ·  停靠点 %d"), ShanhaiExplore::VisitedCount(GC), ShanhaiExplore::AllOfficialLandmarksFound(GC), GC.RoadsFound.Num(), GC.StopsFound.Num()));

			Pill(L0 + 2, 84, 112, 180, 38, TEXT("城市名片  3"), U.ExploreTab == 0, Amber, 12.5f);

			Pill(L0 + 2, 272, 112, 220, 38, FString::Printf(TEXT("成就  %d / %d"), GC.Achievements.Num(), ShanhaiCareer::Achievements().Num()), U.ExploreTab == 1, Gold, 12.5f);

			Text(L0 + 2, TEXT("T / Tab 切换  ·  Esc 返回"), 1356, 124, 10.f, WithA(Cream, 0.45f), FontRegular, 1.f);



			if (U.ExploreTab == 0)

			{

				for (int32 ci = 0; ci < Cards.Num(); ++ci)

				{

					const ShanhaiExplore::FCityCard& Cd = Cards[ci];

					const float CX = 84.f + ci * 416.f, CY = 162.f, CW = 392.f, CH = 600.f;

					const bool bSel = ci == FMath::Clamp(U.ExploreSel, 0, 2);

					const FLinearColor TCol = Cd.Tier == 3 ? Gold : (Cd.Tier == 2 ? SR(200, 212, 226) : (Cd.Tier == 1 ? SR(214, 148, 88) : Muted));

					Box(L0 + 2, CX, CY, CW, CH, 22.f, bSel ? SR(20, 22, 28, 0.96f) : SR(12, 16, 23, 0.92f), bSel ? WithA(Amber, 0.78f) : SR(255, 255, 255, 0.09f), bSel ? 1.8f : 1.f);

					if (bSel) Box(L0 + 3, CX + 24, CY, 120, 3.5f, 1.75f, Amber);

					Text(L0 + 4, Cd.Short, CX + 26, CY + 16, 34.f, Cream, FontDisplay);

					Text(L0 + 4, Cd.Name, CX + 102, CY + 38, 13.f, WithA(Cream, 0.62f), FontBold);

					Box(L0 + 4, CX + CW - 96, CY + 24, 72, 24, 12.f, Cd.bVisited ? WithA(Good, 0.16f) : SR(255, 255, 255, 0.05f), Cd.bVisited ? WithA(Good, 0.6f) : SR(255, 255, 255, 0.14f), 1.f);

					Text(L0 + 5, Cd.bVisited ? TEXT("已到访") : TEXT("未到访"), CX + CW - 60, CY + 29, 10.f, Cd.bVisited ? Good : Muted, FontBold, 0.5f);

					Text(L0 + 4, Cd.Tagline, CX + 26, CY + 68, 10.5f, WithA(Cream, 0.55f), FontRegular);

					Text(L0 + 4, FString::Printf(TEXT("%d%%"), Cd.ExplorePct), CX + 26, CY + 100, 44.f, Amber, FontNumeric);

					Text(L0 + 4, TEXT("探索度"), CX + 156, CY + 136, 9.5f, Muted, FontBold);

					Box(L0 + 4, CX + 250, CY + 102, 118, 64, 14.f, WithA(TCol, 0.14f), WithA(TCol, 0.72f), 1.4f);

					Text(L0 + 5, Cd.TierName, CX + 309, CY + 110, 19.f, TCol, FontBold, 0.5f);

					Text(L0 + 5, FString::Printf(TEXT("Mastery %d / 100"), Cd.MasteryScore), CX + 309, CY + 139, 9.f, WithA(Cream, 0.55f), FontRegular, 0.5f);

					Bar(L0 + 4, CX + 26, CY + 180, CW - 52, 5, (float)Cd.MasteryScore / 100.f, TCol);

					Text(L0 + 4, Cd.Tier >= 3 ? FString(TEXT("已达到最高 Mastery · 金牌")) : FString::Printf(TEXT("距 %s 还差 %d 分（阈值 %d）"), *Cd.NextTierName, FMath::Max(0, Cd.NextTierScore - Cd.MasteryScore), Cd.NextTierScore), CX + 26, CY + 192, 9.5f, WithA(Cream, 0.50f), FontRegular);

					static const TCHAR* Labels[4] = { TEXT("道路"), TEXT("地标"), TEXT("停靠点"), TEXT("合同") };

					const int32 Found[4] = { Cd.RoadsFound, Cd.LandmarksFound, Cd.StopsFound, Cd.ContractsDone };

					const int32 Target[4] = { Cd.RoadTarget, Cd.LandmarkTarget, Cd.StopTarget, Cd.ContractTarget };

					const TCHAR* Wt[4] = { TEXT("权重 20%"), TEXT("权重 35%"), TEXT("权重 20%"), TEXT("权重 25%") };

					for (int32 k = 0; k < 4; ++k)

					{

						const float KY = CY + 232 + k * 33;

						Text(L0 + 4, Labels[k], CX + 26, KY, 11.f, WithA(Cream, 0.72f), FontRegular);

						Bar(L0 + 4, CX + 92, KY + 4, 190, 6, (float)FMath::Min(Found[k], Target[k]) / (float)FMath::Max(1, Target[k]), k == 1 ? TCol : (k == 0 ? Amber : Teal));

						Text(L0 + 4, FString::Printf(TEXT("%d / %d"), Found[k], Target[k]), CX + CW - 26, KY - 1, 11.5f, Cream, FontNumeric, 1.f);

						Text(L0 + 4, Wt[k], CX + 292, KY + 1, 8.5f, WithA(Cream, 0.32f), FontRegular);

					}

					Box(L0 + 4, CX + 26, CY + 374, CW - 52, 1, 0.f, SR(255, 255, 255, 0.08f));

					Text(L0 + 4, FString::Printf(TEXT("完成 %d 单  ·  累计 ★ %d  ·  平均 ★ %.1f"), Cd.Runs, Cd.Stars, Cd.AvgStars), CX + 26, CY + 388, 11.f, WithA(Cream, 0.72f), FontRegular);

					Text(L0 + 4, FString::Printf(TEXT("城市最佳 %s"), *ShanhaiCareer::StarString(Cd.BestStars)), CX + CW - 26, CY + 388, 11.f, WithA(Gold, 0.9f), FontBold, 1.f);

					Text(L0 + 4, TEXT("城 市 机 制"), CX + 26, CY + 422, 9.f, WithA(Amber, 0.86f), FontBold);

					Text(L0 + 4, Cd.Mechanic, CX + 26, CY + 440, 10.f, WithA(Cream, 0.60f), FontRegular);

					Box(L0 + 4, CX + 22, CY + 476, CW - 44, 100, 12.f, SR(255, 255, 255, 0.03f), SR(255, 255, 255, 0.06f), 1.f);

					Text(L0 + 5, Cd.bVisited ? TEXT("已到访 · 道路 / 地标 / 停靠点 / 合同 四维计入探索度") : TEXT("尚未到访 · 从主菜单选择该城市开始旅程"), CX + 36, CY + 490, 10.f, Cd.bVisited ? WithA(Good, 0.86f) : WithA(Cream, 0.46f), FontRegular);

					Text(L0 + 5, FString::Printf(TEXT("探索 %d%%×0.40 + 合同 %d×0.35 + 星率×0.25 = %d"), Cd.ExplorePct, FMath::Min(100, FMath::RoundToInt((float)Cd.Runs / 16.f * 100.f)), Cd.MasteryScore), CX + 36, CY + 514, 9.f, WithA(Cream, 0.42f), FontRegular);

					Text(L0 + 5, FString::Printf(TEXT("Mastery 阈值：铜 %d / 银 %d / 金 %d  ·  16 单合同满分"), ShanhaiExplore::FindCity(Cd.CityId)->Bronze, ShanhaiExplore::FindCity(Cd.CityId)->Silver, ShanhaiExplore::FindCity(Cd.CityId)->Gold), CX + 36, CY + 534, 9.f, WithA(Cream, 0.42f), FontRegular);

				}

				Text(L0 + 2, TEXT("A / D 或点击切换城市  ·  T 查看成就  ·  Esc 返回"), 84, 852, 10.f, WithA(Cream, 0.42f), FontRegular);

			}

			else

			{

				const TArray<FString> Order = OrderedAchievementIds();

				static const TCHAR* Groups[5] = { TEXT("启程"), TEXT("驾驶"), TEXT("探索"), TEXT("每日"), TEXT("经营") };

				int32 GCount[5] = { 0, 0, 0, 0, 0 }, GTotal[5] = { 0, 0, 0, 0, 0 };

				for (const FString& Id : Order)

				{

					const FString G = ShanhaiCareer::AchievementGroup(Id);

					const int32 Gi = G == TEXT("启程") ? 0 : (G == TEXT("驾驶") ? 1 : (G == TEXT("探索") ? 2 : (G == TEXT("每日") ? 3 : 4)));

					GTotal[Gi]++; if (GC.Achievements.Contains(Id)) GCount[Gi]++;

				}

				for (int32 g = 0; g < 5; ++g)

				{

					Box(L0 + 2, 84.f + g * 256.f, 160.f, 244.f, 44.f, 12.f, SR(14, 18, 26, 0.9f), SR(255, 255, 255, 0.08f), 1.f);

					Text(L0 + 3, Groups[g], 102.f + g * 256.f, 171.f, 12.5f, Cream, FontBold);

					Text(L0 + 3, FString::Printf(TEXT("%d / %d"), GCount[g], GTotal[g]), 310.f + g * 256.f, 171.f, 12.5f, GCount[g] == GTotal[g] ? Gold : WithA(Cream, 0.6f), FontNumeric, 1.f);

				}

				const int32 TotalRows = (Order.Num() + 1) / 2;

				const int32 Scroll = FMath::Clamp(U.ExploreScroll, 0, FMath::Max(0, TotalRows - AchVisibleRows));

				for (int32 r = 0; r < AchVisibleRows; ++r)

				{

					const int32 RowIdx = Scroll + r;

					if (RowIdx >= TotalRows) break;

					for (int32 c = 0; c < 2; ++c)

					{

						const int32 Item = RowIdx * 2 + c;

						if (!Order.IsValidIndex(Item)) continue;

						const FString& Id = Order[Item];

						const bool bUn = GC.Achievements.Contains(Id);

						const float AX = 84.f + c * 648.f, AY = AchTop + r * AchStep, AW = 624.f;

						Box(L0 + 2, AX, AY, AW, AchCellH, 12.f, bUn ? SR(30, 26, 17, 0.94f) : SR(12, 15, 22, 0.82f), bUn ? WithA(Amber, 0.52f) : SR(255, 255, 255, 0.07f), 1.f);

						Box(L0 + 3, AX + 12, AY + 12, 24, 24, 12.f, bUn ? Amber : SR(255, 255, 255, 0.07f), bUn ? WithA(Cream, 0.8f) : SR(255, 255, 255, 0.14f), 1.f);

						Text(L0 + 4, bUn ? TEXT("★") : TEXT("·"), AX + 24, AY + 13, 13.f, bUn ? Ink : WithA(Cream, 0.35f), FontBold, 0.5f);

						FString Title = Id;

						for (const TPair<FString, FString>& A : ShanhaiCareer::Achievements()) { if (A.Key == Id) { Title = A.Value; break; } }

						Text(L0 + 4, Title, AX + 46, AY + 6, 14.f, bUn ? Cream : WithA(Cream, 0.68f), FontBold);

						Text(L0 + 4, ShanhaiCareer::AchievementGroup(Id), AX + AW - 14, AY + 8, 9.f, WithA(bUn ? Gold : Muted, 0.9f), FontBold, 1.f);

						Text(L0 + 4, AchievementDesc(Id), AX + 46, AY + 28, 10.f, bUn ? WithA(Cream, 0.62f) : WithA(Cream, 0.44f), FontRegular);

						Text(L0 + 4, ShanhaiCareer::AchievementProgress(GC, Id), AX + AW - 14, AY + 29, 10.5f, bUn ? Amber : WithA(Cream, 0.42f), FontNumeric, 1.f);

					}

				}

				Text(L0 + 2, FString::Printf(TEXT("第 %d–%d 行 / 共 %d 行  ·  W / S 滚动"), TotalRows > 0 ? FMath::Min(Scroll + 1, TotalRows) : 0, FMath::Min(Scroll + AchVisibleRows, TotalRows), TotalRows), 1356, 211, 9.5f, WithA(Cream, 0.42f), FontRegular, 1.f);

				Text(L0 + 2, FString::Printf(TEXT("W / S 滚动  ·  T 返回城市名片  ·  Esc 返回  ·  共 %d 项成就（含 M5 公司与车队新成就）  ·  20 个官方地标口径"), Order.Num()), 84, 852, 10.f, WithA(Cream, 0.42f), FontRegular);

			}

		}




	}



	// ---- M4 multi-stop HUD strip (top centre) ----

	if ((U.State == EShanhaiState::Playing || U.State == EShanhaiState::Paused) && U.bHudMultiStop)

	{

		const float HX = 508.f, HY = 22.f, HW = 692.f, HH = 116.f;

		Box(L0 + 30, HX, HY, HW, HH, 18.f, SR(8, 11, 17, 0.84f), WithA(Amber, 0.45f), 1.3f);

		Text(L0 + 31, TEXT("多 站 运 单   ·   M U L T I - S T O P"), HX + 18, HY + 10, 8.5f, WithA(Amber, 0.92f), FontBold);

		Text(L0 + 31, U.HudMultiLine, HX + HW - 18, HY + 10, 9.5f, WithA(Cream, 0.62f), FontRegular, 1.f);

		for (int32 i = 0; i < U.HudStops.Num() && i < 3; ++i)

		{

			TArray<FString> P; U.HudStops[i].ParseIntoArray(P, TEXT("|"), false);

			if (P.Num() < 4) continue;

			const int32 St = FCString::Atoi(*P[3]);

			const float PX = HX + 18 + i * 220.f, PY = HY + 30.f;

			const FLinearColor PC = St == 1 ? Good : (St == 2 ? Amber : WithA(Cream, 0.38f));

			Box(L0 + 31, PX, PY, 206, 34, 11.f, St == 1 ? SR(20, 36, 30, 0.9f) : (St == 2 ? SR(44, 31, 16, 0.95f) : SR(255, 255, 255, 0.035f)), WithA(PC, St == 0 ? 0.25f : (St == 2 ? 0.95f : 0.5f)), St == 2 ? 1.8f : 1.f);

			Text(L0 + 32, FString::Printf(TEXT("%s %s"), *P[0], *P[1]), PX + 10, PY + 9, 11.f, PC, FontBold);

			Text(L0 + 32, P[2], PX + 46, PY + 9, 11.f, St == 0 ? WithA(Cream, 0.52f) : Cream, St == 2 ? FontBold : FontRegular);

			if (St == 1) Text(L0 + 32, TEXT("✓"), PX + 190, PY + 8, 12.f, Good, FontBold, 0.5f);

		}

		Text(L0 + 31, U.HudNextStop, HX + 18, HY + 76, 11.f, WithA(Cream, 0.80f), FontBold);

		if (U.bHudStopReady && !U.HudStopAction.IsEmpty())

		{

			Box(L0 + 31, HX + HW - 254, HY + 70, 236, 34, 17.f, Amber, WithA(Cream, 0.5f), 1.f);

			Text(L0 + 32, U.HudStopAction, HX + HW - 136, HY + 79, 12.f, Ink, FontBold, 0.5f);

		}

		else if (U.State == EShanhaiState::Playing)

		{

			Text(L0 + 31, TEXT("驶入停靠圈并减速至 ≤ 1.8 m/s"), HX + HW - 18, HY + 82, 9.5f, WithA(Cream, 0.45f), FontRegular, 1.f);

		}

	}



	// ---- M5 navigation: HUD guidance strip + full-screen road map (ShanhaiNavUI.inl) ----

	#include "ShanhaiNavUI.inl"

	// ---- M5 overlays: company starter guide card + facility interaction panel (ShanhaiM5OverlayUI.inl) ----

	#include "ShanhaiM5OverlayUI.inl"



	// ---- M4 result extra line (city / stops / multistop / daily / loan) ----

	if (U.State == EShanhaiState::Result && !U.ResultM4Line.IsEmpty())

	{

		Text(L0 + 20, U.ResultM4Line, 720, 172, 10.5f, WithA(Gold, 0.92f), FontBold, 0.5f);

	}





	return L0;

}
