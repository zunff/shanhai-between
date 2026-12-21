// Copyright (c) 2026 Shanhai Between. All Rights Reserved.

// Custom painted HUD / menus (Slate) — warm dark glass panels, amber accents, CJK typography.



#include "ShanhaiUI.h"

#include "ShanhaiGameMode.h"

#include "ShanhaiMarket.h"

#include "ShanhaiExplore.h"

#include "ShanhaiGameplayUI.h"

#include "ShanhaiWorld.h"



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

		for (int32 i = 0; i < 4; ++i) SettingsRow[i] = FBox2D(FVector2D(392, 272 + i * 86), FVector2D(1048, 272 + i * 86 + 76));

		for (int32 q = 0; q < 3; ++q) SettingsQualityPill[q] = FBox2D(FVector2D(820 + q * 64, 294), FVector2D(878 + q * 64, 326)); // 低 / 中 / 高

		SettingsVolMinus = FBox2D(FVector2D(830, 386), FVector2D(898, 420));   // left half of the volume bar (row 1)

		SettingsVolPlus = FBox2D(FVector2D(902, 386), FVector2D(986, 420));    // right half of the volume bar

		SettingsBack = FBox2D(FVector2D(628, 658), FVector2D(812, 700));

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

		for (int32 i = 0; i < 4; ++i)

		{

			Side[i] = FBox2D(FVector2D(1110, 88 + i * 50), FVector2D(1362, 128 + i * 50));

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



		static const TCHAR* const RowLabels[4] = { TEXT("画质预设"), TEXT("主音量"), TEXT("驾驶座视角"), TEXT("键位") };

		static const TCHAR* const RowHints[4] = {

			TEXT("A / D 或点低 / 中 / 高 · 立即生效并写入存档 · 默认 高"),

			TEXT("A / D 或点音量条左右两侧 · 步进 10%（0–100%）· 驾驶中 M 键也可切换"),

			TEXT("F4 面板可调 FOV / 座椅前后·高低·左右 / 俯仰（仅卡车第一人称）"),

			TEXT("键位重绑定暂未支持 · 当前键位见 README 操作表")

		};

		for (int32 i = 0; i < 4; ++i)

		{

			const float RY = 272.f + i * 86.f;

			const bool bSel = (U.SettingsSel == i);

			Box(SL + 1, 392, RY, 656, 76, 14.f,

				bSel ? SR(255, 158, 78, 0.13f) : SR(255, 255, 255, 0.035f),

				bSel ? WithA(Amber, 0.62f) : SR(255, 255, 255, 0.08f),

				bSel ? 1.5f : 1.f);

			if (bSel) Box(SL + 2, 392, RY + 14, 3.5f, 48, 1.75f, WithA(Amber, 0.95f));

			Text(SL + 2, RowLabels[i], 414, RY + 12, 14.5f, bSel ? Cream : WithA(Cream, 0.86f), FontBold);

			Text(SL + 2, RowHints[i], 414, RY + 42, 10.5f, bSel ? WithA(Cream, 0.72f) : Muted, FontRegular);

			if (i == 0)

			{

				static const TCHAR* const QNames[3] = { TEXT("低"), TEXT("中"), TEXT("高") };

				static const int32 QPreset[3] = { 2, 1, 0 }; // pill order 低/中/高 -> preset index (0 = High)

				for (int32 q = 0; q < 3; ++q)

				{

					const bool bOn = (U.SettingsQuality == QPreset[q]);

					Box(SL + 3, 820 + q * 64, RY + 22, 58, 32, 16.f,

						bOn ? Amber : SR(255, 255, 255, 0.06f),

						bOn ? WithA(Cream, 0.55f) : SR(255, 255, 255, 0.18f), 1.f);

					Text(SL + 4, QNames[q], 849 + q * 64, RY + 29, 12.5f, bOn ? Ink : WithA(Cream, 0.78f), FontBold, 0.5f);

				}

			}

			else if (i == 1)

			{

				const float Frac = FMath::Clamp((float)U.SettingsVolumePct / 100.f, 0.f, 1.f);

				Box(SL + 3, 836, RY + 43, 140, 6, 3.f, SR(255, 255, 255, 0.14f));

				if (Frac > 0.005f) Box(SL + 4, 836, RY + 43, 140 * Frac, 6, 3.f, bSel ? Amber : Teal);

				Box(SL + 5, 830 + 140 * Frac, RY + 39, 14, 14, 7.f, Cream);

				Text(SL + 4, FString::Printf(TEXT("%d%%"), U.SettingsVolumePct), 1044, RY + 13, 20.f, bSel ? Amber : Cream, FontNumeric, 1.f);

			}

			else

			{

				Text(SL + 3, TEXT("只读说明"), 1040, RY + 28, 10.5f, WithA(Cream, 0.45f), FontRegular, 1.f);

			}

		}

		// back button (clickable; Esc / O also close)

		Box(SL + 3, 628, 658, 184, 42, 21.f, Amber, WithA(Cream, 0.45f), 1.f);

		Text(SL + 4, TEXT("返回 · Esc"), 720, 669, 14.f, Ink, FontBold, 0.5f);

		Text(SL + 3, TEXT("W / S 选择   ·   A / D 调整   ·   Esc / O 关闭   ·   改动立即生效并自动写入存档"), 720, 714, 10.5f, WithA(Cream, 0.55f), FontRegular, 0.5f);

	};



	// =====================================================================================

	//  M4 WORLD MENU — city select (重庆 / 西安 / 成都) + 每日挑战 / 继续 / 车库 / 设置 + 城际线路 (journeys)

	//  backdrop = live 重庆 night city zone (EnterWorldMenu builds it); legacy truck/canal menu below is dormant.

	// =====================================================================================

	if (U.State == EShanhaiState::Menu && U.bWorldMenu)

	{

		const TArray<FShanhaiCityRecipe>& Cities = ShanhaiWorld::Cities();

		const TArray<FShanhaiCorridorRecipe>& Corrs = ShanhaiWorld::Corridors();

		if (Cities.Num() < 3) { return L0 + 4; }

		const ShanhaiUi::FWorldMenuLayout WM;

		const int32 Sel = FMath::Clamp(U.WorldSel, 0, 2);



		// legibility: dark veil + stronger left gradient (hero copy side), keep the live city visible on the right

		Box(L0, 0, 0, 1440, 900, 0.f, SR(3, 5, 9, 0.20f));

		for (int32 Gi = 0; Gi < 14; ++Gi)

		{

			const float GA = FMath::Lerp(0.80f, 0.0f, (float)Gi / 13.f);

			Box(L0, Gi * 56.f, 0, 56.6f, 900, 0.f, SR(3, 5, 9, GA));

		}

		Box(L0, 0, 0, 1440, 84, 0.f, SR(4, 6, 10, 0.42f));

		Box(L0, 0, 860, 1440, 40, 0.f, SR(4, 6, 10, 0.62f));



		// brand row

		Box(L0 + 1, 66, 32, 18, 18, 5.f, Amber);

		Box(L0 + 2, 72, 38, 6, 6, 2.f, Ink);

		Text(L0 + 2, TEXT("山海之间"), 98, 28, 21.f, Cream, FontBold);

		Text(L0 + 2, TEXT("S H A N H A I   B E T W E E N"), 210, 36, 9.5f, WithA(Cream, 0.65f), FontRegular);

		Box(L0 + 1, 400, 38, 156, 24, 12.f, WithA(Amber, 0.16f), WithA(Amber, 0.58f), 1.f);

		Text(L0 + 2, TEXT("M 4  ·  连续大地图"), 478, 43, 10.5f, Amber, FontBold, 0.5f);

		// money pill (top-right)

		Box(L0 + 1, 1110, 24, 252, 42, 21.f, SR(8, 12, 18, 0.72f), SR(255, 255, 255, 0.10f), 1.f);

		Text(L0 + 2, TEXT("营运资金"), 1132, 37, 12.f, Muted, FontRegular);

		Text(L0 + 2, FString::Printf(TEXT("¥ %s"), *FText::AsNumber(U.Money).ToString()), 1342, 32, 18.f, Amber, FontBold, 1.f);



		// hero copy

		Text(L0 + 1, TEXT("—   C H I N A   C O N T I N U O U S   W O R L D   ·   C H O N G Q I N G   ·   X I ' A N   ·   C H E N G D U"), 66, 106, 10.f, WithA(Amber, 0.94f), FontBold);

		Text(L0 + 1, TEXT("山海之间"), 58, 122, 96.f, Cream, FontDisplay);

		Text(L0 + 2, TEXT("从山城夜色出发，穿过隧道与特大桥，驶进古都的晨光。"), 66, 250, 21.f, Cream, FontBold);

		Text(L0 + 2, TEXT("三座城、两条城际高速，同一片无缝世界 —— 一路开出去，不用加载。"), 66, 288, 14.f, WithA(Cream, 0.82f), FontRegular);

		{

			float CX = 66.f;

			const TCHAR* Chips[4] = { TEXT("3 座城"), TEXT("2 条城际高速"), TEXT("0 加载屏"), TEXT("重庆 · 西安 · 成都") };

			for (int32 i = 0; i < 4; ++i)

			{

				const FSlateFontInfo FI = FontOf(FontBold, 11.f);

				const float W = TextW(Chips[i], FI) + 28.f;

				Box(L0 + 2, CX, 326, W, 28, 14.f, SR(8, 12, 18, 0.66f), WithA(i == 0 ? Amber : Teal, 0.42f), 1.f);

				Text(L0 + 3, Chips[i], CX + 14, 333, 11.f, i == 0 ? Amber : WithA(Cream, 0.90f), FontBold);

				CX += W + 10.f;

			}

		}



		// selected-city info card (districts / cargo / mechanics) — follows the highlighted card

		{

			const FShanhaiCityRecipe& C = Cities[Sel];

			Box(L0 + 2, 64, 384, 684, 220, 20.f, SR(8, 11, 18, 0.74f), WithA(C.Accent, 0.35f), 1.f);

			Box(L0 + 3, 64, 384, 5, 220, 2.5f, C.Accent);

			Text(L0 + 3, FString::Printf(TEXT("当 前 选 中   ·   %s   %s"), *C.EnName, *C.Tagline), 92, 404, 11.f, C.Accent, FontBold);

			Text(L0 + 3, FString::Printf(TEXT("%s · %s"), *C.Name, *C.Province), 92, 430, 25.f, Cream, FontBold);

			// districts

			Text(L0 + 3, TEXT("街区"), 92, 484, 11.f, Muted, FontBold);

			{

				float DX = 140.f;

				for (const FShanhaiDistrictDef& D : C.Districts)

				{

					const FSlateFontInfo FI = FontOf(FontRegular, 11.5f);

					const float W = TextW(D.Name, FI) + 24.f;

					if (DX + W > 724.f) { break; }

					Box(L0 + 3, DX, 477, W, 26, 13.f, WithA(D.Accent, 0.15f), WithA(D.Accent, 0.55f), 1.f);

					Text(L0 + 4, D.Name, DX + 12, 483, 11.5f, Cream, FontRegular);

					DX += W + 8.f;

				}

			}

			Text(L0 + 3, TEXT("本地货类"), 92, 520, 11.f, Muted, FontBold);

			{

				FString Line;

				for (int32 i = 0; i < C.LocalCargo.Num(); ++i) { Line += (i ? TEXT("  ·  ") : TEXT("")) + C.LocalCargo[i]; }

				Text(L0 + 3, Line, 160, 520, 12.f, WithA(Cream, 0.92f), FontRegular);

			}

			Text(L0 + 3, TEXT("独有机制"), 92, 548, 11.f, Muted, FontBold);

			{

				float MX = 160.f;

				for (const FString& M : C.Mechanics)

				{

					const FSlateFontInfo FI = FontOf(FontBold, 11.5f);

					const float W = TextW(M, FI) + 26.f;

					Box(L0 + 3, MX, 541, W, 27, 13.5f, SR(255, 255, 255, 0.07f), WithA(Cream, 0.28f), 1.f);

					Text(L0 + 4, M, MX + 13, 548, 11.5f, Cream, FontBold);

					MX += W + 8.f;

				}

			}

			Text(L0 + 3, C.Blurb, 92, 580, 11.f, WithA(Cream, 0.62f), FontRegular);

		}



		// journey shortcuts (inter-city corridor prototype sessions)

		{

			Box(L0 + 2, 776, 324, 586, 28, 9.f, SR(5, 8, 14, 0.74f));

			Text(L0 + 3, TEXT("城 际 线 路   ·   J O U R N E Y S"), 788, 331, 11.f, Amber, FontBold);

			Text(L0 + 3, TEXT("直接从一座城开到另一座城 · 同一路线无缝穿越"), 1360, 331, 10.5f, WithA(Cream, 0.74f), FontRegular, 1.f);

			for (int32 j = 0; j < 2 && j < Corrs.Num(); ++j)

			{

				const FShanhaiCorridorRecipe& K = (j == 0) ? Corrs[0] : Corrs[1];

				const FShanhaiCityRecipe* A = ShanhaiWorld::FindCity(K.FromCity);

				const FShanhaiCityRecipe* B = ShanhaiWorld::FindCity(K.ToCity);

				const bool bHov = (U.WorldRouteHover == j);

				const float X = 776.f, Y = 362.f + j * 86.f, W = 586.f, H = 74.f;

				Box(L0 + 4, X, Y, W, H, 16.f, SR(9, 13, 20, bHov ? 0.94f : 0.76f), bHov ? WithA(K.Accent, 0.95f) : SR(255, 255, 255, 0.16f), bHov ? 1.8f : 1.f);

				Box(L0 + 5, X + 18, Y + 16, 4, 42, 2.f, K.Accent);

				Text(L0 + 5, K.ShortName, X + 34, Y + 13, 19.f, Cream, FontBold);

				Text(L0 + 5, FString::Printf(TEXT("%s  →  %s"), A ? *A->Name : TEXT(""), B ? *B->Name : TEXT("")), X + 108, Y + 15, 16.f, K.Accent, FontBold);

				Text(L0 + 5, FString::Printf(TEXT("%s  ·  已建 %.1f km / 规划 %.0f km  ·  %s"), *K.Name, K.BuiltKm, K.TargetKm, *K.Blurb.Left(18)), X + 34, Y + 45, 10.5f, WithA(Cream, 0.66f), FontRegular);

				Text(L0 + 5, bHov ? TEXT("出发  →") : TEXT("驶入  →"), X + W - 22, Y + 26, 14.f, bHov ? K.Accent : WithA(Cream, 0.66f), FontBold, 1.f);

			}

		}



		// side entries: 每日挑战 / 继续 / 车库 / 设置

		{

			const TCHAR* Labels[4] = { TEXT("L · 每日挑战"), TEXT("C · 继续上次行程"), TEXT("G · 联运车库"), TEXT("O · 设置") };

			const TCHAR* Subs[4] = { TEXT("每日 3 单"), TEXT("回到上次城市"), TEXT("合同 · 经营"), TEXT("画质 · 音量") };

			const bool bHasSave = (U.WorldSavedCity >= 0);

			for (int32 k = 0; k < 4; ++k)

			{

				const bool bHov = (U.WorldSideHover == k);

				const float X = 1110.f, Y = 88.f + k * 50.f, W = 252.f, H = 40.f;

				const FLinearColor Acc = (k == 0) ? Gold : (k == 1 ? Teal : (k == 2 ? Amber : WithA(Cream, 0.8f)));

				Box(L0 + 4, X, Y, W, H, 20.f, SR(8, 13, 20, bHov ? 0.95f : 0.72f), bHov ? WithA(Acc, 0.95f) : SR(255, 255, 255, 0.16f), bHov ? 1.6f : 1.f);

				Text(L0 + 5, Labels[k], X + 20, Y + 11, 12.5f, bHov ? Acc : WithA(Cream, 0.92f), FontBold);

				Text(L0 + 5, Subs[k], X + W - 16, Y + 13, 9.5f, WithA(Cream, 0.52f), FontRegular, 1.f);

				(void)bHasSave;

			}

		}



		// city cards (bottom row)

		for (int32 i = 0; i < Cities.Num() && i < 3; ++i)

		{

			const FShanhaiCityRecipe& C = Cities[i];

			const bool bSel = (i == Sel);

			const bool bHov = (U.WorldHover == i);

			const float Lift = bHov ? -10.f - 2.f * FMath::Sin(T * 2.2f) : (bSel ? -5.f : 0.f);

			const float X = 64.f + i * 438.f, Y = 632.f + Lift, W = 422.f, H = 220.f;

			Box(L0 + 6, X, Y, W, H, 22.f, SR(8, 12, 19, bHov ? 0.92f : 0.80f), WithA(C.Accent, bHov ? 0.98f : (bSel ? 0.82f : 0.26f)), bHov ? 2.2f : (bSel ? 1.8f : 1.f));

			Box(L0 + 7, X + 24, Y + 22, 3.5f, 48, 1.8f, C.Accent);

			// badge

			Box(L0 + 7, X + 38, Y + 22, 46, 46, 14.f, WithA(C.Accent, 0.20f), WithA(C.Accent, 0.80f), 1.2f);

			Text(L0 + 8, C.Badge, X + 61, Y + 31, 23.f, C.Accent, FontBold, 0.5f);

			Text(L0 + 8, C.Name, X + 98, Y + 20, 36.f, Cream, FontBold);

			Text(L0 + 8, C.EnName, X + W - 24, Y + 36, 9.5f, WithA(Cream, 0.50f), FontRegular, 1.f);

			Text(L0 + 8, C.Tagline, X + 28, Y + 86, 16.f, C.Accent, FontBold);

			Text(L0 + 8, C.HeroLine, X + 28, Y + 114, 11.5f, WithA(Cream, 0.78f), FontRegular);

			Text(L0 + 8, C.PlayKm, X + 28, Y + 142, 11.f, WithA(Cream, 0.56f), FontRegular);

			// mechanics chips

			{

				float MX = X + 28.f;

				for (int32 m = 0; m < C.Mechanics.Num() && m < 3; ++m)

				{

					const FSlateFontInfo FI = FontOf(FontBold, 9.5f);

					const float CW2 = FMath::Min(TextW(C.Mechanics[m], FI) + 16.f, 104.f);

					Box(L0 + 7, MX, Y + 172, CW2, 23, 11.5f, WithA(C.Accent, 0.12f), WithA(C.Accent, 0.45f), 1.f);

					Text(L0 + 8, C.Mechanics[m], MX + CW2 * 0.5f, Y + 177, 9.5f, WithA(Cream, 0.90f), FontBold, 0.5f);

					MX += CW2 + 5.f;

				}

			}

			Text(L0 + 8, bHov ? TEXT("启程  →") : TEXT("点击启程  →"), X + W - 24, Y + 140, 12.5f, bHov ? C.Accent : WithA(Cream, 0.62f), FontBold, 1.f);

			(void)bSel;

		}



		// footer hints

		Text(L0 + 3, TEXT("A / D  选择城市"), 66, 874, 10.5f, WithA(Cream, 0.66f), FontBold);

		Text(L0 + 3, TEXT("   ·   Enter  出发   ·   1 重庆 / 2 西安 / 3 成都   ·   点击卡片或城际线路直接出发"), 178, 874, 10.5f, WithA(Cream, 0.60f), FontRegular);

		Text(L0 + 3, TEXT("M 4   C O N T I N U O U S   W O R L D   ·   U N R E A L   E N G I N E   5 . 9"), 1362, 874, 9.f, WithA(Cream, 0.45f), FontRegular, 1.f);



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



	// =====================================================================================

	//  MENU

	// =====================================================================================

	if (U.State == EShanhaiState::Menu)

	{

		// soft darkening for text legibility

		Box(L0, 0, 0, 1440, 900, 0.f, SR(4, 6, 10, 0.14f));

		// soft left-hand gradient so the hero copy stays legible while the truck stays on the right

		for (int32 Gi = 0; Gi < 12; ++Gi)

		{

			const float GA = FMath::Lerp(0.56f, 0.0f, (float)Gi / 11.f);

			Box(L0, Gi * 88.f, 0, 88.6f, 900, 0.f, SR(4, 6, 10, GA));

		}

		Box(L0, 0, 860, 1440, 40, 0.f, SR(4, 6, 10, 0.55f));

		Box(L0, 0, 0, 1440, 86, 0.f, SR(4, 6, 10, 0.30f));



		// brand

		Box(L0 + 1, 86, 38, 18, 18, 5.f, Amber);

		Box(L0 + 2, 92, 44, 6, 6, 2.f, Ink);

		Text(L0 + 2, TEXT("山海之间"), 120, 34, 21.f, Cream, FontBold);

		Text(L0 + 2, TEXT("S H A N H A I   B E T W E E N"), 232, 42, 9.5f, WithA(Cream, 0.65f), FontRegular);



		// money pill

		Box(L0 + 1, 1128, 26, 228, 42, 21.f, SR(8, 12, 18, 0.62f), SR(255, 255, 255, 0.10f), 1.f);

		Text(L0 + 2, TEXT("营运资金"), 1152, 38, 12.f, Muted, FontRegular);

		Text(L0 + 2, FString::Printf(TEXT("¥ %s"), *FText::AsNumber(U.Money).ToString()), 1334, 34, 17.f, Amber, FontBold, 1.f);



		// hero copy

		Text(L0 + 1, TEXT("—   A  S L O W  J O U R N E Y  B E T W E E N  M O U N T A I N S  &  T I D E S"), 86, 118, 10.5f, WithA(Amber, 0.92f), FontBold);

		Text(L0 + 1, TEXT("山海之间"), 78, 142, 104.f, Cream, FontDisplay);

		Text(L0 + 1, TEXT("公路与运河模拟  ·  不赶时间的两种远方"), 88, 300, 24.f, Cream, FontBold);

		Text(L0 + 1, TEXT("把一车冷链鲜货送进暮色里的云岭，或撑着漕船穿过三座古桥。"), 88, 348, 16.5f, WithA(Cream, 0.86f), FontRegular);

		Text(L0 + 1, TEXT("没有倒计时，只有风景、引擎声和一段刚刚好的路。"), 88, 378, 16.5f, WithA(Cream, 0.86f), FontRegular);



		// feature chips

		{

			float CX = 88.f;

			const TCHAR* Chips[3] = { TEXT("驰骋重卡"), TEXT("执舵行船"), TEXT("随时切换") };

			const TCHAR* Nums[3] = { TEXT("01"), TEXT("02"), TEXT("03") };

			for (int32 i = 0; i < 3; ++i)

			{

				const FString Label = FString::Printf(TEXT("%s  %s"), Nums[i], Chips[i]);

				const FSlateFontInfo FI = FontOf(FontRegular, 11.5f);

				const float W = TextW(Label, FI) + 30.f;

				Box(L0 + 1, CX, 424, W, 30, 15.f, SR(8, 12, 18, 0.55f), SR(255, 255, 255, 0.10f), 1.f);

				Text(L0 + 2, Label, CX + 15, 432, 11.5f, WithA(Cream, 0.86f), FontRegular);

				CX += W + 12.f;

			}

		}



		// mode cards

		const FString CardTitles[2] = { TEXT("卡车模拟器"), TEXT("运河船舶模拟器") };

		const FString CardEn[2] = { TEXT("H I G H W A Y   H A U L"), TEXT("C A N A L   C R U I S E") };

		const FString CardTag[2] = { TEXT("01  ·  公路篇"), TEXT("02  ·  运河篇") };

		const FString CardDesc[2] = {

			TEXT("驾驶「山海物流」深海蓝重卡，沿山海干线驶入暮色中的云岭。"),

			TEXT("登上「枫桥号」画舫货船，从柳浪渡口穿过三座古桥，靠泊枫桥码头。")

		};

		const FString CardMeta[2] = { TEXT("重卡 + 13 m 冷藏半挂   ·   约 1.4 km   ·   约 2 分钟"), TEXT("内河货船   ·   三座古桥   ·   约 0.65 km   ·   约 2.5 分钟") };

		const FLinearColor Accent[2] = { Amber, Teal };

		for (int32 i = 0; i < 2; ++i)

		{

			const bool bHover = ((int32)U.MenuHover == i);

			const float Lift = bHover ? -8.f - 2.f * FMath::Sin(T * 2.2f) : 0.f;

			const float X = (i == 0) ? 84.f : 716.f;

			const float W = (i == 0) ? 612.f : 640.f;

			const float Y = 620.f + Lift;

			const float H = 222.f;

			Box(L0 + 2, X, Y, W, H, 20.f, SR(9, 13, 20, bHover ? 0.88f : 0.72f), WithA(Accent[i], bHover ? 0.95f : 0.22f), bHover ? 1.8f : 1.f);

			// accent corner glow strip

			Box(L0 + 3, X + 28, Y + 26, 4, 22, 2, Accent[i]);

			Text(L0 + 3, CardTag[i], X + 42, Y + 26, 12.f, Accent[i], FontBold);

			Text(L0 + 3, CardTitles[i], X + 28, Y + 54, 31.f, Cream, FontBold);

			Text(L0 + 3, CardEn[i], X + 30, Y + 102, 10.f, WithA(Cream, 0.55f), FontRegular);

			Text(L0 + 3, CardDesc[i], X + 30, Y + 124, 13.5f, WithA(Cream, 0.88f), FontRegular);

			Text(L0 + 3, CardMeta[i], X + 30, Y + 170, 11.5f, Muted, FontRegular);

			const FString Cta = bHover ? TEXT("启程  →") : TEXT("点击启程  →");

			Text(L0 + 3, Cta, X + W - 30, Y + 166, 14.f, bHover ? Accent[i] : WithA(Cream, 0.62f), FontBold, 1.f);

			if (i == 0)

			{

				// shortcut pill on the truck card: HaiShan Expressway alternative scene

				Box(L0 + 4, X + W - 236, Y + 18, 212, 30, 15.f, SR(8, 15, 24, 0.90f), SR(94, 222, 194, 0.55f), 1.f);

				Text(L0 + 5, TEXT("3 · 山海高速  →"), X + W - 130, Y + 25, 11.f, Teal, FontBold, 0.5f);

			}

		}



		// garage hub entry (M1.2): button on the truck card corner / key G

		Box(L0 + 4, 1124, 82, 232, 38, 19.f, SR(8, 14, 22, 0.86f), SR(94, 222, 194, 0.55f), 1.2f);

		Text(L0 + 5, TEXT("G · 进入联运车库  →"), 1240, 93, 12.f, Teal, FontBold, 0.5f);

		// M3.3: settings entry (key O or click) — small pill in the same column as the garage button

		{

			const bool bHover = U.bHoverMenuSettings;

			Box(L0 + 4, 1124, 128, 232, 38, 19.f, SR(8, 14, 22, bHover ? 0.94f : 0.78f), bHover ? WithA(Amber, 0.85f) : SR(255, 255, 255, 0.20f), bHover ? 1.5f : 1.f);

			Text(L0 + 5, TEXT("O · 设置（画质 / 音量）"), 1240, 139, 12.f, bHover ? Amber : WithA(Cream, 0.86f), FontBold, 0.5f);

		}

		// footer

		Text(L0 + 3, TEXT("W A S D  驾驶"), 86, 878, 10.5f, WithA(Cream, 0.62f), FontBold);

		Text(L0 + 3, TEXT("   ·   E  交互   ·   C  切换视角   ·   H  鸣笛   ·   Esc  暂停"), 196, 878, 10.5f, WithA(Cream, 0.62f), FontRegular);

		Text(L0 + 3, TEXT("P R O L O G U E   B U I L D   0 . 9 . 0   ·   U N R E A L   E N G I N E   5 . 9"), 1356, 878, 9.f, WithA(Cream, 0.48f), FontRegular, 1.f);

		// M5.2 DEF-04: startup save-recovery / corruption notice. Toasts raised in BeginPlay live in the Menu state,

		// which has no other toast block, so without this the "存档异常，已从备份恢复" message would never be drawn.

		if (U.ToastAlpha > 0.01f && !U.ToastText.IsEmpty())

		{

			const float A = FMath::Clamp(U.ToastAlpha, 0.f, 1.f);

			const float TY = 80.f - (1.f - A) * 8.f;

			const bool bSub = !U.ToastSub.IsEmpty();

			const float TH = bSub ? 58.f : 42.f;

			const float TW = FMath::Clamp(440.f + (bSub ? 6.5f * (float)U.ToastSub.Len() : 0.f), 420.f, 760.f);

			Box(L0 + 12, 720 - TW * 0.5f, TY, TW, TH, 16.f, SR(7, 10, 16, 0.94f * A), WithA(U.ToastAccent, 0.72f * A), 1.2f);

			Box(L0 + 13, 720 - TW * 0.5f + 20, TY + 12, 3.5f, TH - 24, 1.5f, WithA(U.ToastAccent, A));

			Text(L0 + 13, U.ToastText, 720, TY + 9, 14.5f, WithA(Cream, A), FontBold, 0.5f);

			if (bSub) Text(L0 + 13, U.ToastSub, 720, TY + 32, 11.5f, WithA(U.ToastAccent, 0.95f * A), FontRegular, 0.5f);

		}



		// M3.3: first-run onboarding overlay (Menu && Career.Onboarding < 1; auto scripts except `onboard` force the flag in memory).

		if (U.bOnboarding)

		{

			const int32 OL = L0 + 20;

			Box(OL, 0, 0, 1440, 900, 0.f, SR(3, 5, 9, 0.80f));

			Box(OL + 1, 300, 84, 840, 732, 26.f, SR(10, 14, 21, 0.97f), WithA(Amber, 0.42f), 1.4f);

			Box(OL + 2, 300, 84, 840, 4, 2.f, WithA(Amber, 0.95f));

			Text(OL + 2, TEXT("W E L C O M E   A B O A R D   ·   山 海 联 运"), 720, 116, 9.5f, WithA(Amber, 0.92f), FontBold, 0.5f);

			Text(OL + 2, TEXT("欢迎加入山海联运"), 720, 136, 40.f, Cream, FontDisplay, 0.5f);

			Text(OL + 2, TEXT("四步上手 · 不赶时间，只要把货稳稳送到。"), 720, 204, 13.f, Muted, FontRegular, 0.5f);

			Box(OL + 2, 356, 236, 728, 1, 0.f, SR(255, 255, 255, 0.10f));

			static const TCHAR* const StepTitles[4] = {

				TEXT("进车库 · 接合同"),

				TEXT("上路 · 驾驶与巡航"),

				TEXT("结算 · 稳就是赚"),

				TEXT("经营 · 把车队做大")

			};

			static const TCHAR* const StepDescs[4] = {

				TEXT("按 G 或点「进入联运车库」：8 份合同，W / S 选择，Enter 接单出发"),

				TEXT("W A S D 驾驶 · F 定速巡航 · C 视角 · F4 驾驶座 · 右键环视 · 靠台停稳按 E"),

				TEXT("基础运费 + 洁净 + 时效 / 节能 / 连洁；急刹、急转、超速与磕碰会伤货并扣款"),

				TEXT("车库 Z / X / C / V / B 投资升级、买第二车库 / 雇司机；按 A 看 8 个成就")

			};

			for (int32 i = 0; i < 4; ++i)

			{

				const float SY = 256.f + i * 96.f;

				Box(OL + 2, 364, SY + 2, 34, 34, 11.f, WithA(Amber, 0.16f), WithA(Amber, 0.62f), 1.f);

				Text(OL + 3, FString::FromInt(i + 1), 381, SY + 9, 15.f, Amber, FontBold, 0.5f);

				Text(OL + 3, StepTitles[i], 416, SY + 2, 16.f, Cream, FontBold);

				Text(OL + 3, StepDescs[i], 416, SY + 28, 12.f, WithA(Cream, 0.84f), FontRegular);

			}

			{

				const bool bHov = U.bHoverOnboarding;

				Box(OL + 5, 520, 690, 400, 56, 28.f, bHov ? SR(255, 188, 118) : Amber, WithA(Cream, bHov ? 0.85f : 0.45f), bHov ? 2.f : 1.f);

				Text(OL + 6, TEXT("开始联运 · Enter"), 720, 705, 17.5f, Ink, FontBold, 0.5f);

			}

			Text(OL + 3, TEXT("G 直接进车库也可 · 之后可在菜单按 O 打开设置（画质 / 音量）"), 720, 768, 11.f, WithA(Cream, 0.58f), FontRegular, 0.5f);

		}

		if (U.bShowSettings) { DrawSettings(); }

		return L0 + 4;

	}



	// =====================================================================================

	//  GARAGE HUB + CONTRACT BOARD (M1.2 / M1.3)

	// =====================================================================================

	if (U.State == EShanhaiState::Garage)

	{

		Box(L0 + 8, 0, 0, 1440, 900, 0.f, SR(3, 5, 9, 0.52f));

		// ---------------- left: company hub card

		Box(L0 + 9, 64, 96, 516, 634, 24.f, SR(9, 13, 20, 0.91f), SR(255, 255, 255, 0.10f), 1.2f);

		Box(L0 + 10, 64, 96, 516, 3, 0.f, WithA(Amber, 0.9f));

		Text(L0 + 10, TEXT("S H A N H A I   L O G I S T I C S   ·   H U B"), 90, 124, 9.5f, WithA(Amber, 0.9f), FontBold);

		Text(L0 + 10, U.CompanyName, 90, 144, 40.f, Cream, FontDisplay);

		Text(L0 + 10, FString::Printf(TEXT("联运车库 · 调度台   ·   品牌 %s"), *U.CompanyBrandName), 90, 208, 12.5f, Muted, FontRegular);

		Box(L0 + 11, 438, 194, 128, 30, 15.f, SR(14, 20, 28, 0.9f), WithA(Teal, 0.48f), 1.f);

		Text(L0 + 12, FString::Printf(TEXT("时段 · %s  T"), *U.WeatherName), 502, 202, 10.5f, Teal, FontBold, 0.5f);

		// money / level cards

		Box(L0 + 10, 90, 244, 220, 82, 14.f, SR(13, 18, 27, 0.9f), WithA(Amber, 0.26f), 1.f);

		Text(L0 + 11, TEXT("营 运 资 金"), 106, 258, 9.5f, Muted, FontBold);

		Text(L0 + 11, FString::Printf(TEXT("¥ %s"), *FText::AsNumber(U.Money).ToString()), 106, 275, 28.f, Amber, FontNumeric);

		Box(L0 + 10, 326, 244, 236, 82, 14.f, SR(13, 18, 27, 0.9f), WithA(Teal, 0.26f), 1.f);

		Text(L0 + 11, TEXT("联 运 等 级"), 342, 258, 9.5f, Muted, FontBold);

		Text(L0 + 11, FString::Printf(TEXT("Lv.%d"), U.CompanyLevel), 342, 274, 28.f, Teal, FontNumeric);

		Text(L0 + 11, U.CompanyLevel >= ShanhaiCareer::MaxLevel ? FString(TEXT("已满级 · MAX")) : FString::Printf(TEXT("XP %.0f / %.0f"), U.CompanyXp, U.CompanyXpNeed), 438, 289, 10.5f, WithA(Cream, 0.7f), FontRegular);

		// XP bar

		Box(L0 + 10, 90, 338, 472, 6, 3.f, SR(255, 255, 255, 0.08f));

		{

			const float XPF = FMath::Clamp(U.CompanyXp / FMath::Max(1.f, U.CompanyXpNeed), 0.f, 1.f);

			if (XPF > 0.01f) Box(L0 + 11, 90, 338, 472.f * XPF, 6, 3.f, WithA(Teal, 0.92f));

		}

		// stat chips (M3.5: 5 chips — 车队 / 车库 / 司机 / 成就 / 星数)

		Text(L0 + 10, TEXT("车 队"), 90, 372, 9.5f, Muted, FontBold);

		Text(L0 + 10, FString::Printf(TEXT("%d 辆"), U.CompanyFleet), 90, 388, 20.f, Cream, FontBold);

		Text(L0 + 10, TEXT("车 库"), 180, 372, 9.5f, Muted, FontBold);

		Text(L0 + 10, FString::Printf(TEXT("%d 座"), U.CompanyGarages), 180, 388, 20.f, Cream, FontBold);

		Text(L0 + 10, TEXT("司 机"), 270, 372, 9.5f, Muted, FontBold);

		Text(L0 + 10, FString::Printf(TEXT("%d 名"), U.CompanyDrivers), 270, 388, 20.f, Cream, FontBold);

		Text(L0 + 10, TEXT("成 就"), 360, 372, 9.5f, Muted, FontBold);

		Text(L0 + 10, FString::Printf(TEXT("%d/%d"), U.CompanyAch, U.CompanyAchTotal), 360, 388, 20.f, Cream, FontBold);

		Text(L0 + 10, TEXT("星 数"), 472, 372, 9.5f, Muted, FontBold);

		Text(L0 + 10, FString::Printf(TEXT("★ %d"), U.TotalStars), 472, 388, 20.f, Amber, FontBold);

		Box(L0 + 10, 90, 432, 472, 1, 0.f, SR(255, 255, 255, 0.08f));

		Text(L0 + 10, TEXT("经 营 纪 要"), 90, 450, 9.5f, Muted, FontBold);

		Text(L0 + 10, U.CompanyStats, 90, 472, 12.f, WithA(Cream, 0.86f), FontRegular);

		Text(L0 + 10, U.CompanyFleetLine, 90, 500, 11.f, WithA(Cream, 0.58f), FontRegular);

		// selected contract summary

		Box(L0 + 10, 90, 540, 472, 166, 14.f, SR(12, 18, 26, 0.88f), SR(255, 255, 255, 0.10f), 1.f);

		Text(L0 + 11, TEXT("本 程 合 同"), 108, 556, 9.5f, Muted, FontBold);

		{

			TArray<FString> SP;

			if (U.ContractRows.IsValidIndex(U.GarageSel)) U.ContractRows[U.GarageSel].ParseIntoArray(SP, TEXT("|"), false);

			if (SP.Num() >= 6)

			{

				const bool bLockSel = SP[4] == TEXT("1");

				// M3.5: personal best stars for the selected contract (top-right of the "本程合同" card)

				if (SP.Num() >= 10)

				{

					const int32 BestS = FMath::Clamp(FCString::Atoi(*SP[9]), 0, 3);

					Text(L0 + 11, BestS > 0 ? FString::Printf(TEXT("个人最佳  %s"), *ShanhaiCareer::StarString(BestS)) : FString(TEXT("尚未完成")), 550, 556, 10.5f, BestS > 0 ? WithA(Amber, 0.95f) : WithA(Cream, 0.34f), FontBold, 1.f);

				}

				Text(L0 + 11, SP[0], 108, 578, 23.f, bLockSel ? WithA(Cream, 0.45f) : Cream, FontDisplay);

				Text(L0 + 11, SP[1], 108, 616, 11.5f, Muted, FontRegular);

				Text(L0 + 11, SP[2], 108, 640, 12.f, WithA(Cream, 0.82f), FontRegular);

				Text(L0 + 11, bLockSel ? FString::Printf(TEXT("达到联运等级 Lv.%s 后解锁"), SP.Num() >= 7 ? *SP[6] : TEXT("2")) : FString::Printf(TEXT("基础 ¥%s  +  洁净奖励"), *SP[3].RightChop(1)), 108, 668, 12.f, bLockSel ? WithA(Cream, 0.42f) : WithA(Amber, 0.92f), FontBold);

			}

		}

		// ---------------- right: contract board (M3.4: 6-row viewport over N contracts + auto-scroll indicator)

		const int32 NContracts = U.ContractRows.Num();

		const int32 NVis = 6;

		const int32 FirstRow = FMath::Clamp(U.GarageScroll, 0, FMath::Max(0, NContracts - NVis));

		const int32 LastRow = FMath::Min(NContracts, FirstRow + NVis);

		Text(L0 + 9, TEXT("联 运 合 同 市 场   ·   C O N T R A C T   B O A R D"), 620, 98, 10.f, WithA(Amber, 0.9f), FontBold);

		Text(L0 + 9, TEXT("今日可接合同"), 620, 108, 28.f, Cream, FontDisplay);

		Text(L0 + 9, FString::Printf(TEXT("%d 份合同 · 选一份启程 · 洁净抵达拿全额零磕碰奖励 · 累计 XP 解锁更高等级合同"), NContracts), 620, 150, 11.5f, Muted, FontRegular);

		if (NContracts > NVis)

		{

			Text(L0 + 9, FString::Printf(TEXT("显示 %d – %d / 共 %d 份  ·  W / S 滚动"), FirstRow + 1, LastRow, NContracts), 1360, 150, 10.5f, WithA(Amber, 0.9f), FontBold, 1.f);

			// slim scroll indicator in the gutter between the company card (ends x=580) and the board (starts x=620)

			const float TrackY = 178.f, TrackH = 346.f;

			Box(L0 + 9, 606, TrackY, 3, TrackH, 1.5f, SR(255, 255, 255, 0.08f));

			const int32 ScrollMax = NContracts - NVis;

			const float ThumbH = TrackH * (float)NVis / (float)NContracts;

			const float ThumbY = TrackY + (TrackH - ThumbH) * (float)FirstRow / (float)FMath::Max(1, ScrollMax);

			Box(L0 + 10, 604.5f, ThumbY, 6, ThumbH, 3.f, WithA(Amber, 0.62f));

		}

		// 6 visible rows: absolute contract index = FirstRow + r. M3.5: 2-digit ordinal (01..24) + cargo-class colour chip.

		for (int32 r = 0; r < NVis; ++r)

		{

			const int32 i = FirstRow + r;

			if (i >= NContracts) break;

			TArray<FString> P;

			U.ContractRows[i].ParseIntoArray(P, TEXT("|"), false);

			if (P.Num() < 6) continue;

			const bool bSel = (U.GarageSel == i);

			const bool bLocked = P[4] == TEXT("1");

			const int32 CargoTypeIdx = P.Num() >= 8 ? FMath::Clamp(FCString::Atoi(*P[7]), 0, 11) : 0;

			const FLinearColor CargoCol = ShanhaiCargo::TypeColor((EShanhaiCargoType)CargoTypeIdx);

			const float RY = 172.f + r * 60.f;

			Box(L0 + 10, 620, RY, 740, 54, 13.f, bSel ? SR(26, 22, 16, 0.95f) : SR(10, 14, 21, 0.88f), bSel ? WithA(Amber, 0.95f) : SR(255, 255, 255, 0.10f), bSel ? 1.8f : 1.f);

			if (bSel) Box(L0 + 11, 620, RY + 9, 4, 36, 2.f, Amber);

			const FLinearColor TC = bLocked ? WithA(Cream, 0.38f) : (bSel ? Cream : WithA(Cream, 0.9f));

			// ordinal 01..24 in the cargo-class colour (the row's small colour chip) — locked rows stay dim

			Text(L0 + 11, FString::Printf(TEXT("%02d"), i + 1), 628, RY + 18, 9.5f, bLocked ? WithA(CargoCol, 0.32f) : WithA(CargoCol, 0.95f), FontNumeric);

			Text(L0 + 11, P[0], 654, RY + 4, 17.f, TC, FontBold);

			Text(L0 + 11, P[1], 654, RY + 29, 9.5f, bLocked ? WithA(Cream, 0.32f) : Muted, FontRegular);

			Text(L0 + 11, P[2], 942, RY + 6, 11.5f, bLocked ? WithA(Cream, 0.35f) : WithA(Cream, 0.80f), FontRegular);

			Text(L0 + 11, P[5], 942, RY + 29, 9.5f, bLocked ? WithA(Cream, 0.32f) : WithA(Teal, 0.82f), FontRegular);

			if (bLocked)

			{

				Box(L0 + 11, 1266, RY + 12, 74, 28, 14.f, SR(255, 255, 255, 0.05f), SR(255, 255, 255, 0.14f), 1.f);

				Text(L0 + 12, TEXT("未解锁"), 1303, RY + 19, 10.f, WithA(Cream, 0.5f), FontBold, 0.5f);

			}

			else

			{

				Text(L0 + 11, P[3], 1328, RY + 11, 19.f, bSel ? Amber : WithA(Cream, 0.86f), FontNumeric, 1.f);

			}

		}

		// ---- M1.4 investment cards: upgrades (Z/X/C), second garage (V), hire driver (B)

		for (int32 k = 0; k < 5; ++k)

		{

			const float IX = (k < 3) ? 620.f + k * 250.f : (k == 3 ? 620.f : 930.f);

			const float IY = (k < 3) ? 538.f : 588.f;

			const float IW = (k < 3) ? 240.f : 300.f;

			const float IH = 44.f;

			const bool bCan = U.InvestCan[k];

			Box(L0 + 10, IX, IY, IW, IH, 11.f, bCan ? SR(14, 20, 28, 0.94f) : SR(10, 13, 19, 0.82f), bCan ? WithA(Teal, 0.50f) : SR(255, 255, 255, 0.08f), 1.f);

			Text(L0 + 11, U.InvestTitle[k], IX + 14, IY + 6, 12.f, bCan ? Cream : WithA(Cream, 0.56f), FontBold);

			Text(L0 + 11, U.InvestSub[k], IX + 14, IY + 25, 9.f, bCan ? Muted : WithA(Cream, 0.36f), FontRegular);

			Text(L0 + 11, U.InvestCost[k], IX + IW - 14, IY + 8, 12.f, bCan ? Amber : WithA(Cream, 0.44f), FontNumeric, 1.f);

		}

		Box(L0 + 10, 1240, 588, 120, 44, 11.f, SR(14, 20, 28, 0.94f), SR(255, 255, 255, 0.10f), 1.f);

		Text(L0 + 11, TEXT("成 就 · A"), 1300, 596, 8.5f, Muted, FontBold, 0.5f);

		Text(L0 + 11, FString::Printf(TEXT("%d / %d"), U.CompanyAch, U.CompanyAchTotal), 1300, 608, 16.f, Teal, FontNumeric, 0.5f);

		// bottom buttons

		Box(L0 + 10, 620, 650, 240, 50, 25.f, SR(255, 255, 255, 0.05f), SR(255, 255, 255, 0.22f), 1.f);

		Text(L0 + 11, TEXT("返回主菜单  ·  Esc"), 740, 665, 14.f, Cream, FontBold, 0.5f);

		Box(L0 + 10, 1120, 650, 240, 50, 25.f, U.GarageCanGo ? Amber : SR(255, 255, 255, 0.08f), U.GarageCanGo ? WithA(Cream, 0.5f) : SR(255, 255, 255, 0.16f), 1.2f);

		Text(L0 + 11, U.GarageCanGo ? FString(TEXT("接单出发  ·  Enter →")) : FString::Printf(TEXT("等级不足  ·  需 Lv.%d"), U.GarageNeedLv), 1240, 665, 14.5f, U.GarageCanGo ? Ink : WithA(Cream, 0.5f), FontBold, 0.5f);

		Text(L0 + 10, TEXT("W / S 选择合同（列表自动滚动）· 1 – 8 直选前 8 单 · Enter 接单出发 · Esc 返回   |   投资：Z 动力·X 油箱·C 舒适·V 车库·B 司机·A 成就·T 天气·R 线路图"), 720, 718, 10.5f, WithA(Cream, 0.58f), FontRegular, 0.5f);

		Text(L0 + 10, TEXT("基础运费 + 零磕碰奖励 + 车库分成 8% + 司机被动收入  ·  阴雨/夜晚出车运费 +10%  ·  每趟累计 XP、等级、成就与 ★ 星数"), 720, 738, 10.f, WithA(Cream, 0.40f), FontRegular, 0.5f);

		Text(L0 + 10, TEXT("货物完好：≥90% 完好（不扣款） · 60–89% 轻损（扣 10% 基础运费） · <60% 重损（扣 25%） · 易碎怕磕碰/急刹/急转 · 温控怕持续超速"), 720, 758, 10.f, WithA(Cream, 0.46f), FontRegular, 0.5f);

		Text(L0 + 10, TEXT("三星评价：★ 完好 货物 ≥95%  ·  ★ 时效 限时单按时 / 非限时单平稳节能  ·  ★ 洁净 零剐蹭  ·  每单最高 3 星，结算页逐星判定并累计总星数"), 720, 780, 10.f, WithA(Amber, 0.58f), FontRegular, 0.5f);



		// toast feedback for purchases / locked contracts / insufficient funds (garage has no in-game HUD toast)

		if (U.ToastAlpha > 0.01f && !U.ToastText.IsEmpty())

		{

			const float A = FMath::Clamp(U.ToastAlpha, 0.f, 1.f);

			const float TY = 64.f - (1.f - A) * 8.f;

			const bool bSub = !U.ToastSub.IsEmpty();

			const float TH = bSub ? 58.f : 42.f;

			const float TW = FMath::Clamp(440.f + (bSub ? 6.5f * (float)U.ToastSub.Len() : 0.f), 420.f, 760.f);

			Box(L0 + 12, 720 - TW * 0.5f, TY, TW, TH, 16.f, SR(7, 10, 16, 0.94f * A), WithA(U.ToastAccent, 0.72f * A), 1.2f);

			Box(L0 + 13, 720 - TW * 0.5f + 20, TY + 12, 3.5f, TH - 24, 1.5f, WithA(U.ToastAccent, A));

			Text(L0 + 13, U.ToastText, 720, TY + 9, 14.5f, WithA(Cream, A), FontBold, 0.5f);

			if (bSub) Text(L0 + 13, U.ToastSub, 720, TY + 32, 11.5f, WithA(U.ToastAccent, 0.95f * A), FontRegular, 0.5f);

		}

		return L0 + 14;

	}



	// =====================================================================================

	//  ROUTE NETWORK MAP (M2.4 / M3.5): metro-style overview — 5 lines / 24 contracts / 6 stations.

	//  M3.5: 5 line-group pills (click = select the line, its contracts open in the right-hand list) + clickable contract rows,

	//  clickable station nodes (depart their primary contract), P2 second-garage markers.

	// =====================================================================================

	if (U.State == EShanhaiState::Map)

	{

		const FLinearColor ColMtn = Amber;

		const FLinearColor ColHw(0.96f, 0.46f, 0.30f);

		const FLinearColor ColCoast(0.36f, 0.74f, 0.92f);

		const FLinearColor ColCanal = Teal;

		const FLinearColor ColCity(0.95f, 0.44f, 0.60f); // M2.3 山海城配

		Box(L0 + 8, 0, 0, 1440, 900, 0.f, SR(3, 5, 9, 0.80f));

		Text(L0 + 9, TEXT("S H A N H A I   L O G I S T I C S   ·   R O U T E   M A P"), 84, 48, 9.5f, WithA(Amber, 0.9f), FontBold);

		Text(L0 + 9, TEXT("航线网络图"), 84, 64, 38.f, Cream, FontDisplay);

		Text(L0 + 9, FString::Printf(TEXT("%s  ·  %s"), *U.CompanyName, *U.CompanyBrandName), 360, 84, 12.f, Muted, FontRegular);

		Text(L0 + 9, TEXT("按 R / Esc 返回车库"), 1356, 82, 11.f, WithA(Cream, 0.55f), FontRegular, 1.f);

		// map canvas

		Box(L0 + 9, 84, 118, 1272, 676, 24.f, SR(9, 13, 20, 0.92f), SR(255, 255, 255, 0.10f), 1.2f);

		Box(L0 + 10, 84, 118, 1272, 3, 0.f, WithA(Amber, 0.85f));

		auto Seg = [&](float X1, float Y1, float X2, float Y2, float Th, const FLinearColor& C)

		{

			if (FMath::Abs(Y2 - Y1) < 0.01f) Box(L0 + 11, FMath::Min(X1, X2) - Th * 0.5f, Y1 - Th * 0.5f, FMath::Abs(X2 - X1) + Th, Th, Th * 0.5f, WithA(C, 0.9f));

			else Box(L0 + 11, X1 - Th * 0.5f, FMath::Min(Y1, Y2) - Th * 0.5f, Th, FMath::Abs(Y2 - Y1) + Th, Th * 0.5f, WithA(C, 0.9f));

		};

		const FVector2D* NP = L.MapNodePos;

		const FVector2D NA = NP[0], NB = NP[1], NE = NP[2], NF = NP[3], NC = NP[4], ND = NP[5];

		// lines: highway, coast, mountain, canal, city (M2.3)

		Seg(NA.X, NA.Y - 14, NA.X, 340, 4.f, ColHw); Seg(NA.X, 340, 910, 340, 4.f, ColHw); Seg(910, 340, 910, NB.Y, 4.f, ColHw); Seg(910, NB.Y, NB.X - 14, NB.Y, 4.f, ColHw);

		Seg(NA.X, NA.Y + 14, NA.X, 606, 4.f, ColCoast); Seg(NA.X, 606, 960, 606, 4.f, ColCoast); Seg(960, 606, 960, NB.Y + 14, 4.f, ColCoast); Seg(960, NB.Y + 14, NB.X, NB.Y + 14, 4.f, ColCoast);

		Seg(NA.X, NA.Y, 360, NA.Y, 4.f, ColMtn); Seg(360, NA.Y, 360, NB.Y, 4.f, ColMtn); Seg(360, NB.Y, NB.X - 14, NB.Y, 4.f, ColMtn);

		Seg(NC.X, NC.Y, ND.X, ND.Y, 4.f, ColCanal);

		// city line: 山海城中心仓 → 滨江生鲜门店; faint dashed intercity feeder from the harbour hub

		Seg(NE.X + 14, NE.Y, NF.X - 14, NF.Y, 4.f, ColCity);

		for (float X = NA.X + 46.f; X < NE.X - 34.f; X += 20.f) Box(L0 + 11, X, 491, 9.f, 3.f, 1.5f, WithA(ColCity, 0.42f));

		for (float X = 650.f; X < 980.f; X += 22.f) Box(L0 + 12, X, NC.Y - 1.5f, 10.f, 3.f, 1.5f, WithA(Cream, 0.5f));



		// station node helper (hover-aware): 0 海港 / 1 云岭 / 2 山海城中心仓 / 3 滨江生鲜门店 / 4 柳浪渡口 / 5 枫桥码头

		static const int32 NodeContract[6] = { 0, 0, 5, 5, 2, 2 };

		auto Node = [&](int32 Idx, const FLinearColor& C)

		{

			const float X = NP[Idx].X, Y = NP[Idx].Y;

			const bool bHov = (U.MapHover >= 0 && NodeContract[Idx] == U.MapHover);

			if (bHov) Box(L0 + 12, X - 26, Y - 26, 52, 52, 26.f, SR(255, 255, 255, 0.05f), WithA(C, 0.55f), 2.f);

			Box(L0 + 13, X - 17, Y - 17, 34, 34, 17.f, SR(10, 14, 20), WithA(C, 0.95f), bHov ? 4.f : 3.f);

			Box(L0 + 14, X - 8, Y - 8, 16, 16, 8.f, bHov ? Cream : C);

		};

		Node(0, Amber); Node(1, Amber); Node(2, ColCity); Node(3, ColCity); Node(4, Teal); Node(5, Teal);



		// station labels

		const bool bP2 = (U.MapGarages >= 2);

		Text(L0 + 14, TEXT("海港冷链仓"), NA.X, NA.Y - 58, 17.f, Cream, FontBold, 0.5f);

		Text(L0 + 14, TEXT("始发枢纽  ·  冷链仓车场"), NA.X, NA.Y - 34, 10.f, Muted, FontRegular, 0.5f);

		Text(L0 + 14, TEXT("云岭配送中心"), NB.X, NB.Y - 62, 17.f, Cream, FontBold, 0.5f);

		Text(L0 + 14, FString::Printf(TEXT("目的地  ·  %s"), bP2 ? TEXT("云岭山麓车场已启用") : TEXT("云岭山麓车场")), NB.X, NB.Y - 38, 10.f, Muted, FontRegular, 0.5f);

		Text(L0 + 14, TEXT("山海城 · 中心仓"), NE.X, NE.Y + 26, 15.f, Cream, FontBold, 0.5f);

		Text(L0 + 14, bP2 ? TEXT("城市枢纽  ·  已设第二车库") : TEXT("城市枢纽  ·  生鲜城配起点"), NE.X, NE.Y + 48, 9.5f, bP2 ? WithA(Amber, 0.95f) : Muted, FontRegular, 0.5f);

		Text(L0 + 14, TEXT("滨江生鲜门店"), NF.X, NF.Y + 26, 15.f, Cream, FontBold, 0.5f);

		Text(L0 + 14, TEXT("城配月台  ·  生鲜直达终点"), NF.X, NF.Y + 48, 9.5f, Muted, FontRegular, 0.5f);

		Text(L0 + 14, TEXT("柳浪渡口"), NC.X, NC.Y + 28, 15.f, Cream, FontBold, 0.5f);

		Text(L0 + 14, TEXT("运河登船点"), NC.X, NC.Y + 50, 9.5f, Muted, FontRegular, 0.5f);

		Text(L0 + 14, TEXT("枫桥码头"), ND.X, ND.Y + 28, 15.f, Cream, FontBold, 0.5f);

		Text(L0 + 14, TEXT("三桥靠泊终点"), ND.X, ND.Y + 50, 9.5f, Muted, FontRegular, 0.5f);



		// P2 second-garage markers: shown on 云岭配送中心 and 山海城 · 中心仓 once the 2nd garage is owned

		auto P2Badge = [&](float X, float Y)

		{

			if (!bP2) return;

			Box(L0 + 15, X, Y, 42, 22, 11.f, Gold, WithA(Ink, 0.55f), 1.2f);

			Text(L0 + 16, TEXT("P2"), X + 21, Y + 4, 9.f, Ink, FontBold, 0.5f);

		};

		P2Badge(NB.X + 60.f, NB.Y - 66.f);

		P2Badge(NE.X + 78.f, NE.Y + 26.f);



		// M3.5: LINE GROUP pills (one per line; click = select the line). Title/Sub are built in RefreshUi (MapGroupPills:

		// "山路专线 · 6 单" | "1.4 km · 起 ¥1,680 · 已跑 3 次"). Hovered or selected pill gets a bright ring.

		const FLinearColor GroupCol[5] = { ColMtn, ColHw, ColCoast, ColCity, ColCanal };

		for (int32 g = 0; g < 5; ++g)

		{

			const float X = L.MapPill[g].Min.X, Y = L.MapPill[g].Min.Y, W = L.MapPill[g].Max.X - X;

			const FLinearColor C = GroupCol[g];

			const bool bHov = (U.MapHoverGroup == g);

			const bool bSel = (U.MapGroup == g);

			FString Title, Sub;

			if (U.MapGroupPills.IsValidIndex(g)) U.MapGroupPills[g].Split(TEXT("|"), &Title, &Sub);

			if (bHov || bSel) Box(L0 + 12, X - 4, Y - 4, W + 8, 50, 15.f, SR(10, 14, 20, 0.9f), WithA(bSel ? C : Cream, bSel ? 0.95f : 0.55f), bSel ? 1.9f : 1.6f);

			Box(L0 + 12, X, Y, W, 42, 12.f, bHov ? SR(24, 26, 34, 0.97f) : (bSel ? SR(20, 22, 28, 0.97f) : SR(12, 16, 24, 0.96f)), WithA(C, bSel ? 0.98f : (bHov ? 0.9f : 0.62f)), bSel ? 1.9f : 1.2f);

			Box(L0 + 13, X + 10, Y + 10, 4.f, 22, 2.f, C);

			Text(L0 + 13, Title, X + 24, Y + 7, 12.f, Cream, FontBold);

			Text(L0 + 13, Sub, X + 24, Y + 24, 9.5f, WithA(C, 0.95f), FontRegular);

		}



		// M3.5: right-hand contract list of the selected line (click a row = depart; W/S + Enter also works).

		{

			const int32 G = FMath::Clamp(U.MapGroup, 0, 4);

			const FLinearColor C = GroupCol[G];

			Box(L0 + 12, 980, 294, 364, 492, 16.f, SR(9, 13, 20, 0.94f), WithA(C, 0.40f), 1.2f);

			Box(L0 + 13, 980, 294, 364, 3, 0.f, WithA(C, 0.9f));

			Text(L0 + 13, U.MapPanelTitle, 998, 307, 17.f, Cream, FontBold);

			Text(L0 + 13, U.MapPanelSub, 998, 334, 9.5f, WithA(C, 0.95f), FontRegular);

			for (int32 r = 0; r < U.MapRows.Num() && r < 6; ++r)

			{

				TArray<FString> P;

				U.MapRows[r].ParseIntoArray(P, TEXT("|"), false);

				if (P.Num() < 6) continue;

				const int32 AbsIdx = FCString::Atoi(*P[5]);

				const bool bLocked = P[4] == TEXT("1");

				const bool bHov = (U.MapHover == AbsIdx);

				const bool bPick = (U.MapPick == r);

				const float RY = 366.f + r * 64.f;

				Box(L0 + 13, 988, RY, 348, 56, 11.f, (bHov || bPick) ? SR(24, 26, 34, 0.97f) : SR(12, 16, 24, 0.92f), (bHov || bPick) ? WithA(C, 0.95f) : SR(255, 255, 255, 0.09f), (bHov || bPick) ? 1.6f : 1.f);

				if (bPick) Box(L0 + 14, 988, RY + 10, 4, 36, 2.f, C);

				Text(L0 + 14, P[0], 1004, RY + 6, 13.f, bLocked ? WithA(Cream, 0.48f) : Cream, FontBold);

				Text(L0 + 14, P[1], 1004, RY + 29, 9.f, bLocked ? WithA(Cream, 0.34f) : Muted, FontRegular);

				Text(L0 + 14, P[2], 1326, RY + 6, 13.5f, bLocked ? WithA(Cream, 0.40f) : (bHov ? Amber : WithA(Cream, 0.88f)), FontNumeric, 1.f);

				Text(L0 + 14, P[3], 1326, RY + 29, 8.8f, bLocked ? WithA(Cream, 0.36f) : (P[3].Contains(TEXT("★")) ? WithA(Amber, 0.92f) : WithA(Teal, 0.85f)), FontRegular, 1.f);

			}

			// selection hint under the list (the canal group only has one row)

			if (U.MapRows.Num() < 6)

			{

				Text(L0 + 13, FString::Printf(TEXT("该线共 %d 单  ·  W / S 选单 · Enter 出发"), U.MapRows.Num()), 1326, 740, 9.f, WithA(Cream, 0.40f), FontRegular, 1.f);

			}

		}



		// legend + footer

		Box(L0 + 10, 84, 796, 1272, 1, 0.f, SR(255, 255, 255, 0.08f));

		auto Leg = [&](float X, const FLinearColor& C, const TCHAR* Txt)

		{

			Box(L0 + 11, X, 814, 18, 6, 3.f, C);

			Text(L0 + 11, Txt, X + 26, 808, 10.5f, WithA(Cream, 0.8f), FontRegular);

		};

		Leg(100, ColMtn, TEXT("山路专线")); Leg(182, ColHw, TEXT("山海高速")); Leg(264, ColCoast, TEXT("山海海岸")); Leg(346, ColCity, TEXT("山海城配")); Leg(428, ColCanal, TEXT("水乡支线"));

		// second-garage legend chip mirrors real ownership (gold = owned)

		Box(L0 + 11, 524, 812, 18, 8, 3.f, bP2 ? Gold : WithA(Cream, 0.22f));

		Text(L0 + 11, bP2 ? TEXT("P2 第二车库已购") : TEXT("P2 第二车库未购"), 550, 807, 10.f, bP2 ? WithA(Gold, 0.95f) : WithA(Cream, 0.42f), bP2 ? FontBold : FontRegular);

		Text(L0 + 12, FString::Printf(TEXT("全路网 5 线 %d 单  ·  "), U.MapNotes.Num()) + U.MapSub, 1336, 808, 10.5f, WithA(Cream, 0.58f), FontRegular, 1.f);

		Box(L0 + 10, 84, 840, 216, 46, 23.f, SR(255, 255, 255, 0.05f), SR(255, 255, 255, 0.22f), 1.f);

		Text(L0 + 11, TEXT("返回车库  ·  Esc / R / Tab"), 192, 854, 12.5f, Cream, FontBold, 0.5f);

		Text(L0 + 11, TEXT("点线路胶囊查看该线合同（右侧列表）· W / S 选单 · Enter 或点合同行出发 · 1 – 8 直选前 8 单 · 点站点也可出发（未解锁会提示）"), 790, 856, 10.5f, WithA(Cream, 0.46f), FontRegular, 0.5f);

		return L0 + 15;

	}



	// =====================================================================================

	//  LEDGER: achievements + company profile + drivers roster (M1.5 / M1.6)

	// =====================================================================================

	if (U.State == EShanhaiState::Ledger)

	{

		const FLinearColor BrandCol = (U.CompanyBrand == 1) ? FLinearColor(0.38f, 0.74f, 0.88f) : (U.CompanyBrand == 2 ? FLinearColor(0.46f, 0.80f, 0.56f) : Amber);

		Box(L0 + 8, 0, 0, 1440, 900, 0.f, SR(3, 5, 9, 0.74f));

		Text(L0 + 9, TEXT("S H A N H A I   L O G I S T I C S   ·   L E D G E R"), 84, 56, 9.5f, WithA(BrandCol, 0.92f), FontBold);

		Text(L0 + 9, TEXT("成就与经营"), 84, 72, 38.f, Cream, FontDisplay);

		Text(L0 + 9, FString::Printf(TEXT("%s  ·  %s"), *U.CompanyName, *U.CompanyBrandName), 360, 92, 12.f, Muted, FontRegular);

		Text(L0 + 9, TEXT("按 A / Esc 返回车库   ·   N 更换品牌色   ·   M 更换公司名"), 1356, 90, 11.f, WithA(Cream, 0.55f), FontRegular, 1.f);



		// ---- left: company card + stats

		Box(L0 + 9, 84, 132, 580, 672, 22.f, SR(9, 13, 20, 0.93f), SR(255, 255, 255, 0.10f), 1.2f);

		Box(L0 + 10, 84, 132, 580, 3, 0.f, WithA(BrandCol, 0.92f));

		Text(L0 + 10, TEXT("联 运 公 司 名 片"), 112, 156, 9.5f, Muted, FontBold);

		Text(L0 + 10, U.CompanyName, 112, 174, 34.f, Cream, FontDisplay);

		Text(L0 + 10, U.CompanyMotto, 112, 228, 11.5f, Muted, FontRegular);

		Box(L0 + 10, 112, 256, 158, 34, 17.f, WithA(BrandCol, 0.14f), WithA(BrandCol, 0.72f), 1.f);

		Text(L0 + 11, FString::Printf(TEXT("品牌色 · %s"), *U.CompanyBrandName), 191, 266, 11.f, BrandCol, FontBold, 0.5f);

		Box(L0 + 10, 112, 310, 524, 1, 0.f, SR(255, 255, 255, 0.08f));

		// M3.5: 11 rows now (added 总星数) — slightly tighter pitch so the last row still clears the card bottom.

		for (int32 i = 0; i < U.LedgerStats.Num() && i < 11; ++i)

		{

			FString Label, Val;

			U.LedgerStats[i].Split(TEXT("|"), &Label, &Val);

			const float RY = 326.f + i * 39.f;

			Text(L0 + 10, Label, 112, RY, 12.f, Muted, FontRegular);

			Text(L0 + 10, Val, 620, RY - 1, 12.5f, Cream, FontBold, 1.f);

			if (i < U.LedgerStats.Num() - 1) Box(L0 + 10, 112, RY + 28, 524, 1, 0.f, SR(255, 255, 255, 0.05f));

		}



		// ---- right: achievements

		Box(L0 + 9, 692, 132, 664, 548, 22.f, SR(9, 13, 20, 0.93f), SR(255, 255, 255, 0.10f), 1.2f);

		Text(L0 + 10, TEXT("成 就 与 里 程 碑"), 720, 154, 9.5f, Muted, FontBold);

		Text(L0 + 10, FString::Printf(TEXT("%d / %d 已解锁"), U.CompanyAch, U.CompanyAchTotal), 1326, 154, 11.f, WithA(Teal, 0.9f), FontBold, 1.f);

		// M3.5: 12 achievements in a 2-column x 6-row grid (was 8 full-width rows).

		for (int32 i = 0; i < U.AchRows.Num() && i < 12; ++i)

		{

			TArray<FString> P;

			U.AchRows[i].ParseIntoArray(P, TEXT("|"), false);

			if (P.Num() < 4) continue;

			const bool bUn = P[3] == TEXT("1");

			const float CX = 720.f + (float)(i / 6) * 312.f;

			const float RY = 186.f + (float)(i % 6) * 58.f;

			Box(L0 + 11, CX, RY, 304, 52, 14.f, bUn ? SR(26, 24, 18, 0.9f) : SR(12, 15, 21, 0.72f), bUn ? WithA(Amber, 0.42f) : SR(255, 255, 255, 0.07f), 1.f);

			Box(L0 + 12, CX + 12, RY + 16, 20, 20, 10.f, bUn ? Amber : SR(255, 255, 255, 0.08f), bUn ? WithA(Cream, 0.8f) : SR(255, 255, 255, 0.14f), 1.f);

			Box(L0 + 13, CX + 18, RY + 22, 8, 8, 4.f, bUn ? Ink : SR(255, 255, 255, 0.12f));

			Text(L0 + 12, P[0], CX + 42, RY + 7, 14.5f, bUn ? Cream : WithA(Cream, 0.58f), FontBold);

			Text(L0 + 12, P[1], CX + 42, RY + 29, 9.5f, bUn ? Muted : WithA(Cream, 0.40f), FontRegular);

			Text(L0 + 12, P[2], CX + 294, RY + 16, 11.5f, bUn ? Amber : WithA(Cream, 0.48f), FontNumeric, 1.f);

		}



		// ---- M3.5: star-rating legend + career star summary (between the achievement grid and the driver roster)

		Box(L0 + 11, 720, 548, 616, 68, 14.f, SR(12, 17, 25, 0.72f), WithA(Amber, 0.26f), 1.f);

		Text(L0 + 12, TEXT("三 星 评 价  ·  T H R E E   S T A R S"), 738, 557, 9.f, WithA(Amber, 0.9f), FontBold);

		Text(L0 + 12, TEXT("★ 完好 货物 ≥95%    ★ 时效 限时单按时 / 非限时单平稳节能    ★ 洁净 零剐蹭"), 738, 574, 10.5f, WithA(Cream, 0.80f), FontRegular);

		Text(L0 + 12, FString::Printf(TEXT("总星数 ★ %d / %d  ·  三星 %d 趟  ·  单趟最佳 %s  ·  连续完好 %d 单（最佳 %d）"), U.TotalStars, U.TotalStarsPossible, U.ThreeStarRuns, *ShanhaiCareer::StarString(U.BestStars), U.IntactStreak, U.BestIntactStreak), 738, 589, 9.5f, WithA(Cream, 0.50f), FontRegular);



		// ---- right lower: drivers roster

		Box(L0 + 11, 720, 688, 608, 100, 14.f, SR(12, 17, 25, 0.88f), SR(255, 255, 255, 0.09f), 1.f);

		Text(L0 + 12, TEXT("司 机 名 册"), 740, 700, 9.5f, Muted, FontBold);

		Text(L0 + 12, FString::Printf(TEXT("每趟被动 +¥260 / 名   ·   合计 +¥%d / 趟"), U.LedgerDrivers.Num() * 260), 1316, 700, 10.5f, WithA(Teal, 0.88f), FontBold, 1.f);

		for (int32 i = 0; i < 3; ++i)

		{

			const float DX = 740.f + i * 196.f;

			const bool bHired = i < U.LedgerDrivers.Num();

			Box(L0 + 12, DX, 724, 180, 46, 11.f, bHired ? SR(20, 26, 24, 0.9f) : SR(255, 255, 255, 0.04f), bHired ? WithA(Teal, 0.42f) : SR(255, 255, 255, 0.10f), 1.f);

			Text(L0 + 13, bHired ? FString::Printf(TEXT("司机 · %s"), *U.LedgerDrivers[i]) : FString::Printf(TEXT("空位 %d  ·  车库按 B 雇佣"), i + 1), DX + 90, 731, 11.5f, bHired ? Cream : WithA(Cream, 0.42f), bHired ? FontBold : FontRegular, 0.5f);

			Text(L0 + 13, bHired ? TEXT("每趟 +¥260") : TEXT("¥6,000 / 名"), DX + 90, 749, 9.5f, bHired ? WithA(Amber, 0.85f) : WithA(Cream, 0.32f), FontRegular, 0.5f);

		}



		// back button + footer

		Box(L0 + 10, 84, 822, 216, 50, 25.f, SR(255, 255, 255, 0.05f), SR(255, 255, 255, 0.22f), 1.f);

		Text(L0 + 11, TEXT("返回车库  ·  Esc"), 192, 838, 13.5f, Cream, FontBold, 0.5f);

		Text(L0 + 11, TEXT("经营数据随每趟结算自动写盘  ·  N 换品牌色（山海橙/雾青/松绿）  ·  M 换公司名（山海联运/云岭冷链/海港急送）"), 700, 838, 10.5f, WithA(Cream, 0.45f), FontRegular);

		return L0 + 14;

	}



	// =====================================================================================

	//  IN-GAME HUD

	// =====================================================================================

	const bool bCanal = (U.Mode == EShanhaiMode::Canal);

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



		// ---- view pill (top centre)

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

			Text(L0 + 2, bCanal ? TEXT("枫 桥 号  ·  内 河 货 船") : TEXT("山 海 重 卡  ·  6 × 4  牵 引 车"), CX, CY + 27, 9.5f, WithA(Cream, 0.55f), FontBold, 0.5f);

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

	if (U.State == EShanhaiState::Market || U.State == EShanhaiState::Explore || U.State == EShanhaiState::GarageOps)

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

			static const TCHAR* TabNames[3] = { TEXT("货运市场"), TEXT("每日挑战"), TEXT("特色合同") };

			const int32 Tab = FMath::Clamp(U.MarketTab, 0, 2);

			const TArray<FMarketOffer> List = BuildTabList(GC, Tab, U.MarketCity, U.MarketCargo, U.MarketSort, U.MarketMaxOnly != 0);

			const int32 N = List.Num();

			const int32 Sel = FMath::Clamp(U.MarketSel, 0, FMath::Max(0, N - 1));

			const int32 Scroll = FMath::Clamp(U.MarketScroll, 0, FMath::Max(0, N - MarketRowsVisible));

			const FString R2 = FString::Printf(TEXT("Lv.%d %s  ·  当前 %s %.0ft  ·  可用额度 ¥%s  ·  %s"), GC.Level, ShanhaiCareer::LevelTitle(GC.Level), *ShanhaiCareer::CurrentTruck(GC).Name, ShanhaiCareer::CurrentTruck(GC).LoadT, *Money(ShanhaiCareer::AvailableCredit(GC)), *ShanhaiMarket::DayLabel(ShanhaiMarket::TodayKey()));

			TopChrome(TEXT("F R E I G H T   M A R K E T   ·   M 4"), TabNames[Tab], FString::Printf(TEXT("¥ %s"), *Money(GC.Money)), R2);

			for (int32 t = 0; t < 3; ++t) { Pill(L0 + 2, 84.f + t * 208.f, 112.f, 196.f, 38.f, FString::Printf(TEXT("%s  %d"), TabNames[t], TabTotal(GC, t)), Tab == t, t == 1 ? Gold : Amber, 12.5f); }

			Text(L0 + 2, Tab == 1 ? TEXT("每日 0 点刷新  ·  同日 3 单按日期 seed 固定  ·  全部完成得连签奖励") : TEXT("W / S 选择  ·  Enter 接单  ·  Tab 切页签  ·  Esc 返回"), 1356, 124, 10.f, WithA(Cream, 0.46f), FontRegular, 1.f);



			if (Tab != 1)

			{

				for (int32 c = 0; c < 5; ++c) Pill(L0 + 2, 84.f + c * 86.f, 162.f, 80.f, 30.f, MarketCityLabel(c), U.MarketCity == c, Amber, 11.f);

				Pill(L0 + 2, 520.f, 162.f, 150.f, 30.f, FString::Printf(TEXT("货类 · %s"), *CargoFilterLabel(U.MarketCargo)), U.MarketCargo != 0, Teal, 10.5f);

				Pill(L0 + 2, 680.f, 162.f, 130.f, 30.f, FString::Printf(TEXT("排序 · %s"), *SortLabel(U.MarketSort)), U.MarketSort != 0, Teal, 10.5f);

				Pill(L0 + 2, 820.f, 162.f, 110.f, 30.f, TEXT("仅可接单"), U.MarketMaxOnly != 0, Teal, 10.5f);

				Text(L0 + 2, FString::Printf(TEXT("本次刷新 #%d  ·  %s后自动换一批"), GC.MarketRefresh, *Hms((float)ShanhaiMarket::SecondsToMarketRefresh(GC))), 1356, 168, 9.5f, WithA(Cream, 0.44f), FontRegular, 1.f);

			}

			else

			{

				const int32 Done = ShanhaiMarket::DailyDoneCount(GC);

				const int32 NextStreak = (GC.DailyLastCompleteDay == ShanhaiMarket::YesterdayOf(ShanhaiMarket::TodayKey())) ? FMath::Min(GC.DailyStreak + 1, 99) : 1;

				Box(L0 + 2, 84, 160, 1272, 34, 10.f, SR(30, 25, 16, 0.72f), WithA(Gold, 0.30f), 1.f);

				Text(L0 + 3, FString::Printf(TEXT("每日挑战  ·  %s  ·  已完成 %d / 3  ·  连签 %d 天（最佳 %d）  ·  今日全清奖励 ¥%s（连签 %d）  ·  距次日刷新 %s"),

					*ShanhaiMarket::DayLabel(ShanhaiMarket::TodayKey()), Done, GC.DailyStreak, GC.DailyBestStreak, *Money(ShanhaiMarket::DailyClearBonusForStreak(NextStreak)), NextStreak, *Hms((float)ShanhaiMarket::SecondsToMidnight())), 102, 169, 10.5f, WithA(Cream, 0.80f), FontRegular);

			}



			Text(L0 + 2, Tab == 1 ? TEXT("今日 3 单  ·  全部完成触发全清奖励与连签") : FString::Printf(TEXT("显示 %d–%d / 共 %d 条"), N == 0 ? 0 : Scroll + 1, FMath::Min(N, Scroll + MarketRowsVisible), N), 84, 210, 10.f, WithA(Cream, 0.50f), FontRegular);

			if (Tab != 1) Text(L0 + 2, FString::Printf(TEXT("筛选：%s%s%s"), *MarketCityLabel(U.MarketCity), U.MarketCargo > 0 ? *FString::Printf(TEXT(" · %s"), *CargoFilterLabel(U.MarketCargo)) : TEXT(""), U.MarketMaxOnly ? TEXT(" · 仅可接单") : TEXT("")), 780, 210, 10.f, WithA(Cream, 0.50f), FontRegular, 1.f);



			if (N == 0)

			{

				Box(L0 + 2, MarketListX, MarketRowTop, MarketListW, 160, 16.f, SR(12, 16, 24, 0.85f), SR(255, 255, 255, 0.08f), 1.f);

				Text(L0 + 3, TEXT("没有符合条件的运单"), MarketListX + MarketListW * 0.5f, MarketRowTop + 52, 17.f, WithA(Cream, 0.75f), FontBold, 0.5f);

				Text(L0 + 3, TEXT("按 A / D 换城市  ·  Z / X 换货类  ·  M 取消“仅可接单”"), MarketListX + MarketListW * 0.5f, MarketRowTop + 88, 11.f, Muted, FontRegular, 0.5f);

			}

			for (int32 r = 0; r < MarketRowsVisible; ++r)

			{

				const int32 i = Scroll + r;

				if (i >= N) break;

				const FMarketOffer& O = List[i];

				const FShanhaiContractDef& D = O.Def;

				const float RY = MarketRowTop + r * MarketRowStep;

				const bool bSel = (i == Sel);

				const FLinearColor Col = ShanhaiCargo::TypeColor(D.CargoType);

				Box(L0 + 2, MarketListX, RY, MarketListW, MarketRowH, 14.f, bSel ? SR(33, 27, 18, 0.96f) : SR(13, 17, 25, 0.90f), bSel ? WithA(Amber, 0.85f) : SR(255, 255, 255, 0.075f), bSel ? 1.8f : 1.f);

				if (bSel) Box(L0 + 3, MarketListX, RY + 14, 4, MarketRowH - 28, 2.f, Amber);

				Box(L0 + 3, MarketListX + 16, RY + 20, 38, 38, 10.f, WithA(Col, 0.20f), WithA(Col, 0.80f), 1.2f);

				Text(L0 + 4, FString::Printf(TEXT("%02d"), i + 1), MarketListX + 35, RY + 28, 15.f, Col, FontNumeric, 0.5f);

				Text(L0 + 4, D.Title, MarketListX + 66, RY + 9, 16.f, Cream, FontBold);

				FString Sub = FString::Printf(TEXT("%s · %s · %s · "), *ShanhaiCareer::CargoClasses()[(int32)D.CargoType].Name, *D.CargoName, *CityLabel(D.CityId));

				for (int32 s = 0; s < D.Stops.Num(); ++s) { Sub += StopBadge(s); if (s + 1 < D.Stops.Num()) Sub += TEXT("→"); }

				Sub += FString::Printf(TEXT(" · %s"), *ShiftLabel(D.Shift));

				if (D.TimeLimit > 0.f) Sub += FString::Printf(TEXT(" · 限时 %s"), *MmSs(ShanhaiCareer::EffectiveTimeLimit(GC, D)));

				Sub += FString::Printf(TEXT(" · Lv.%d · %.1ft"), D.MinLevel, (float)D.WeightT);

				Text(L0 + 4, Sub, MarketListX + 66, RY + 38, 10.5f, WithA(Cream, 0.62f), FontRegular);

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

				else StateTxt = ShanhaiCareer::BestStarsFor(GC, D.Id) > 0 ? FString::Printf(TEXT("最佳 %s"), *ShanhaiCareer::StarString(ShanhaiCareer::BestStarsFor(GC, D.Id))) : FString(TEXT("尚未完成"));

				Text(L0 + 4, StateTxt, MarketListX + MarketListW - 16, RY + 44, 10.f, bDoneToday ? Good : (!bCan ? Bad : WithA(Cream, 0.48f)), FontRegular, 1.f);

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

				const float DX = MarketDetailX, DY = MarketRowTop, DW = MarketDetailW;

				const FLinearColor Col = ShanhaiCargo::TypeColor(D.CargoType);

				Box(L0 + 2, DX, DY, DW, 594, 18.f, SR(10, 14, 21, 0.95f), SR(255, 255, 255, 0.10f), 1.2f);

				Box(L0 + 3, DX + 22, DY + 18, 4, 40, 2.f, Col);

				Text(L0 + 3, D.Title, DX + 36, DY + 15, 21.f, Cream, FontDisplay);

				Text(L0 + 3, FString::Printf(TEXT("%s  ·  Lv.%d  ·  %s  ·  %s"), *CityLabel(D.CityId), D.MinLevel, *ShanhaiCareer::CargoClasses()[(int32)D.CargoType].Name, *ShiftLabel(D.Shift)), DX + 36, DY + 49, 10.5f, WithA(Cream, 0.62f), FontRegular);

				Text(L0 + 3, FString::Printf(TEXT("个人最佳 %s"), *ShanhaiCareer::StarString(ShanhaiCareer::BestStarsFor(GC, D.Id))), DX + DW - 22, DY + 49, 10.5f, WithA(Gold, 0.9f), FontRegular, 1.f);

				float SY = DY + 84;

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

				const FString Meta[2][3] = {

					{ FString::Printf(TEXT("距离  %.1f km"), D.DistanceKm), FString::Printf(TEXT("载重  %.1f t / 上限 %.1f t"), (float)D.WeightT, ShanhaiCareer::CurrentTruck(GC).LoadT), FString::Printf(TEXT("紧急度  %s"), UrgName.IsEmpty() ? TEXT("普通") : *UrgName) },

					{ D.TimeLimit > 0.f ? FString::Printf(TEXT("限时  %s（有效）"), *MmSs((float)EffLim)) : FString(TEXT("限时  不限时")), FString::Printf(TEXT("易碎 %.2f · 温控 %.2f"), D.Fragility, D.TempSensitivity), D.SafeSpeed > 0.f ? FString::Printf(TEXT("安全车速  %.0f km/h"), D.SafeSpeed * 3.6f) : FString(TEXT("安全车速  —")) }

				};

				for (int32 rr = 0; rr < 2; ++rr) for (int32 cc = 0; cc < 3; ++cc) Text(L0 + 3, Meta[rr][cc], DX + 22 + cc * ((DW - 44) / 3.f), SY + rr * 24, 10.5f, WithA(Cream, 0.66f), FontRegular);

				SY += 62;

				Box(L0 + 3, DX + 22, SY, DW - 44, 56, 12.f, WithA(Amber, 0.07f), WithA(Amber, 0.22f), 1.f);

				FString BR = FString::Printf(TEXT("基础 ¥%d  +  洁净 ¥%d"), D.BaseReward, D.CleanBonus);

				if (StopBonus > 0) BR += FString::Printf(TEXT("  +  多站 ¥%d"), StopBonus);

				if (D.BonusReward > 0) BR += FString::Printf(TEXT("  +  %s ¥%d"), D.bDaily ? TEXT("每日") : TEXT("招牌"), D.BonusReward);

				if (LongBonus > 0) BR += FString::Printf(TEXT("  +  长途 ¥%d"), LongBonus);

				Text(L0 + 4, BR, DX + 34, SY + 9, 10.5f, WithA(Cream, 0.82f), FontRegular);

				FString BR2 = TEXT("另有节能 +¥120 · 连洁 +¥40/连（封顶 5）· 满星 3★");

				if (D.TimeLimit > 0.f) BR2 += FString::Printf(TEXT(" · 按时 +¥%d"), D.TimeBonus);

				Text(L0 + 4, BR2, DX + 34, SY + 31, 9.5f, Muted, FontRegular);

				SY += 68;

				FString Why;

				const bool bCan = ShanhaiCareer::CanTakeContract(GC, D, &Why);

				if (!bCan) Text(L0 + 3, FString::Printf(TEXT("✗ %s"), *Why), DX + 22, SY + 4, 11.f, Bad, FontBold);

				else Text(L0 + 3, TEXT("✓ 符合等级与载重条件 · 可接单"), DX + 22, SY + 4, 11.f, Good, FontBold);

				Box(L0 + 3, DX + 18, DY + 522, DW - 36, 44, 22.f, bCan ? Amber : SR(255, 255, 255, 0.08f), bCan ? WithA(Cream, 0.45f) : SR(255, 255, 255, 0.16f), 1.f);

				Text(L0 + 4, bCan ? TEXT("Enter  ·  接受运单并出发") : TEXT("暂不可接单"), DX + DW * 0.5f, DY + 534, 14.5f, bCan ? Ink : WithA(Cream, 0.45f), FontBold, 0.5f);

			}

			Text(L0 + 2, Tab == 1 ? TEXT("Tab 切换页签  ·  W / S 选择  ·  Enter 接单  ·  Esc 返回") : TEXT("Tab 页签  ·  A/D 城市  ·  Z/X 货类  ·  F 排序  ·  M 仅可接  ·  W/S 选择  ·  Enter 接单  ·  Esc 返回"), 84, 852, 10.f, WithA(Cream, 0.42f), FontRegular);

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

				Text(L0 + 2, TEXT("W / S 滚动  ·  T 返回城市名片  ·  Esc 返回  ·  共 23 项成就（旧 11 项保留 + 新 12 项）"), 84, 852, 10.f, WithA(Cream, 0.42f), FontRegular);

			}

		}



		// ---------------------------------------------------------------------------------

		//  GARAGE OPS: 3 garages + 4 trucks + 6 drivers + finance + company

		// ---------------------------------------------------------------------------------

		if (U.State == EShanhaiState::GarageOps)

		{

			const TArray<ShanhaiGameplayUi::FGarageAction> Acts = BuildGarageActions(GC);

			const int32 Focus = FMath::Clamp(U.GarageOpsSel, 0, FMath::Max(0, Acts.Num() - 1));

			TopChrome(TEXT("G A R A G E   &   F L E E T   O P S"), TEXT("车库经营"), FString::Printf(TEXT("¥ %s"), *Money(GC.Money)),

				FString::Printf(TEXT("Lv.%d %s  ·  信用 %d %s  ·  声望 %d %s  ·  可用额度 ¥%s"), GC.Level, ShanhaiCareer::LevelTitle(GC.Level), GC.CreditScore, ShanhaiCareer::CreditTierName(GC.CreditScore), GC.Reputation, ShanhaiCareer::ReputationTierName(GC.Reputation), *Money(ShanhaiCareer::AvailableCredit(GC))));

			Text(L0 + 2, TEXT("W/S 选择操作  ·  A/D 切换城市  ·  Q/E 选车  ·  Z/X 选司机  ·  B 借 ¥5,000  ·  P 还 ¥5,000  ·  Enter 执行  ·  Esc 返回"), 84, 110, 9.8f, WithA(Cream, 0.46f), FontRegular);

			Text(L0 + 2, TEXT("车 库  ·  3 城"), 84, 140, 9.5f, WithA(Amber, 0.9f), FontBold);

			Text(L0 + 2, TEXT("车 队  ·  4 款"), 700, 140, 9.5f, WithA(Amber, 0.9f), FontBold);



			for (int32 i = 0; i < 3; ++i)

			{

				const ShanhaiCareer::FShanhaiGarageDef& Gd = ShanhaiCareer::GarageCatalog()[i];

				const int32 Lv = ShanhaiCareer::GarageLevel(GC, Gd.CityId);

				const float GY = 158.f + i * 134.f;

				const bool bCity = U.GarageCity == i;

				const bool bFoc = Focus == i;

				int32 AtCity = 0;

				for (const FString& Did : GC.HiredDrivers) { if (ShanhaiCareer::DriverPost(GC, Did) == Gd.CityId) AtCity++; }

				Box(L0 + 2, 84, GY, 600, 122, 16.f, bCity ? SR(30, 24, 16, 0.95f) : SR(12, 16, 23, 0.90f), bFoc ? WithA(Amber, 0.9f) : (bCity ? WithA(Amber, 0.45f) : SR(255, 255, 255, 0.08f)), bFoc ? 1.9f : 1.f);

				Text(L0 + 3, FString::Printf(TEXT("%s  ·  %s"), *CityLabel(Gd.CityId), *Gd.Name), 106, GY + 13, 17.f, Cream, FontBold);

				Text(L0 + 3, Lv == 0 ? FString(TEXT("尚未购入  ·  该城车库可提升司机收入、停放车辆")) : FString::Printf(TEXT("Lv.%d / 3  ·  该城司机收入 +%d%%  ·  驻场司机 %d 名"), Lv, Lv * 20, AtCity), 106, GY + 43, 10.f, WithA(Cream, 0.55f), FontRegular);

				for (int32 p = 0; p < 3; ++p) Box(L0 + 3, 106 + p * 30, GY + 78, 24, 5, 2.5f, p < Lv ? Amber : SR(255, 255, 255, 0.10f));

				Text(L0 + 3, Lv == 0 ? FString::Printf(TEXT("购入 ¥%s"), *Money(Gd.BuyPrice)) : (Lv < 3 ? FString::Printf(TEXT("升级 ¥%s"), *Money(Gd.UpgradeCost[Lv - 1])) : FString(TEXT("已满级 Lv.3"))), 106, GY + 92, 10.5f, WithA(Amber, 0.9f), FontBold);

				const bool bAct = Acts.IsValidIndex(i) && Lv < 3 && Acts[i].bEnabled;

				Box(L0 + 3, 466, GY + 34, 202, 52, 14.f, bAct ? (bFoc ? Amber : WithA(Amber, 0.22f)) : SR(255, 255, 255, 0.05f), bAct ? WithA(Amber, 0.85f) : SR(255, 255, 255, 0.12f), 1.f);

				Text(L0 + 4, Lv >= 3 ? FString(TEXT("已满级")) : (Lv == 0 ? FString(TEXT("购买车库")) : FString::Printf(TEXT("升级 → Lv.%d"), Lv + 1)), 567, GY + 42, 12.f, bAct ? (bFoc ? Ink : Cream) : WithA(Cream, 0.45f), FontBold, 0.5f);

				Text(L0 + 4, Lv >= 3 ? FString(TEXT("Lv.3 · 最高")) : (bAct ? FString(TEXT("Enter 执行")) : FString(TEXT("资金不足"))), 567, GY + 62, 9.5f, bAct ? (bFoc ? WithA(Ink, 0.72f) : WithA(Cream, 0.6f)) : WithA(Cream, 0.36f), FontRegular, 0.5f);

			}



			// ---- finance / company card ----

			Box(L0 + 2, 84, 560, 600, 278, 16.f, SR(12, 16, 23, 0.92f), SR(255, 255, 255, 0.08f), 1.f);

			Text(L0 + 3, TEXT("公 司 与 财 务"), 106, 573, 9.5f, WithA(Amber, 0.9f), FontBold);

			Text(L0 + 3, FString::Printf(TEXT("%s  ·  品牌 %s"), *GC.CompanyName, ShanhaiCareer::BrandName(GC.Brand)), 106, 594, 14.f, Cream, FontBold);

			Text(L0 + 3, FString::Printf(TEXT("Lv.%d %s  ·  XP %.0f / %.0f"), GC.Level, ShanhaiCareer::LevelTitle(GC.Level), GC.XP, GC.XPForNextLevel()), 106, 620, 10.5f, WithA(Cream, 0.66f), FontRegular);

			Bar(L0 + 4, 106, 641, 220, 5, GC.XPForNextLevel() > 0 ? GC.XP / GC.XPForNextLevel() : 1.f, Amber);

			Text(L0 + 4, FString::Printf(TEXT("声望 %d · %s"), GC.Reputation, ShanhaiCareer::ReputationTierName(GC.Reputation)), 346, 632, 10.5f, WithA(Cream, 0.66f), FontRegular);

			Bar(L0 + 4, 346, 648, 150, 5, (float)GC.Reputation / 500.f, Teal);

			Text(L0 + 4, FString::Printf(TEXT("信用 %d · %s"), GC.CreditScore, ShanhaiCareer::CreditTierName(GC.CreditScore)), 530, 632, 10.5f, WithA(Cream, 0.66f), FontRegular);

			Bar(L0 + 4, 530, 648, 130, 5, (float)(GC.CreditScore - 300) / 550.f, Good);

			Text(L0 + 3, FString::Printf(TEXT("额度 ¥%s  ·  待还 ¥%s  ·  可用 ¥%s  ·  利率 %.1f%%/次结算"), *Money(ShanhaiCareer::CreditLimit(GC)), *Money(GC.LoanBalance), *Money(ShanhaiCareer::AvailableCredit(GC)), ShanhaiCareer::LoanRate(GC) * 100.f), 106, 674, 10.f, WithA(Cream, 0.64f), FontRegular);

			{

				const bool bBFoc = Focus == 13;

				Box(L0 + 3, 100, 700, 252, 38, 19.f, bBFoc ? Amber : (Acts[13].bEnabled ? WithA(Amber, 0.22f) : SR(255, 255, 255, 0.05f)), bBFoc ? WithA(Cream, 0.5f) : SR(255, 255, 255, 0.14f), 1.f);

				Text(L0 + 4, TEXT("B · 借款 ¥5,000"), 226, 711, 12.f, bBFoc ? Ink : (Acts[13].bEnabled ? Cream : WithA(Cream, 0.4f)), FontBold, 0.5f);

				const bool bRFoc = Focus == 14;

				Box(L0 + 3, 364, 700, 252, 38, 19.f, bRFoc ? Amber : (Acts[14].bEnabled ? WithA(Teal, 0.20f) : SR(255, 255, 255, 0.05f)), bRFoc ? WithA(Cream, 0.5f) : SR(255, 255, 255, 0.14f), 1.f);

				Text(L0 + 4, TEXT("P · 还款 ¥5,000"), 490, 711, 12.f, bRFoc ? Ink : (Acts[14].bEnabled ? Cream : WithA(Cream, 0.4f)), FontBold, 0.5f);

			}

			Text(L0 + 3, TEXT("2 座车库起结算 +8% 车库奖励  ·  司机按车库等级 / 走廊岗位放大被动收入"), 106, 754, 9.8f, WithA(Cream, 0.48f), FontRegular);

			Text(L0 + 3, FString::Printf(TEXT("贷款：¥1,000 整数倍，%s。利率随信用分变化（≥700 为 1.5%%）；利息逐次结算计入待还。"), *FString(TEXT("借款即时到账、信用 −5"))), 106, 778, 9.2f, WithA(Cream, 0.38f), FontRegular);

			Text(L0 + 3, FString::Printf(TEXT("每趟结算还会按等级 / 车库 / 走廊累计声望，并计入信用分（无欠款 +2）")), 106, 798, 9.2f, WithA(Cream, 0.38f), FontRegular);



			// ---- trucks ----

			for (int32 i = 0; i < ShanhaiCareer::TruckCatalog().Num(); ++i)

			{

				const ShanhaiCareer::FShanhaiTruckDef& Tr = ShanhaiCareer::TruckCatalog()[i];

				const float TY = 158.f + i * 82.f;

				const bool bOwned = GC.OwnedTrucks.Contains(Tr.Id);

				const bool bCur = GC.CurrentTruck == Tr.Id;

				const bool bFoc = Focus == 3 + i;

				Box(L0 + 2, 700, TY, 656, 74, 14.f, bCur ? SR(32, 26, 17, 0.95f) : SR(12, 16, 23, 0.90f), bFoc ? WithA(Amber, 0.9f) : (bCur ? WithA(Amber, 0.5f) : SR(255, 255, 255, 0.07f)), bFoc ? 1.8f : 1.f);

				Text(L0 + 3, Tr.Name, 722, TY + 7, 14.5f, Cream, FontBold);

				Text(L0 + 3, FString::Printf(TEXT("载重 %.0f t  ·  油耗系数 %.2f  ·  车速系数 %.2f  ·  %s"), Tr.LoadT, Tr.FuelFactor, Tr.SpeedFactor, *Tr.Desc), 722, TY + 32, 9.5f, WithA(Cream, 0.55f), FontRegular);

				FString ActTxt;

				FLinearColor ActCol = WithA(Cream, 0.52f);

				if (bCur) { ActTxt = TEXT("当前座驾 ✓"); ActCol = Amber; }

				else if (bOwned) { ActTxt = TEXT("已拥有 · Enter 切换"); ActCol = Good; }

				else if (GC.Level < Tr.MinLevel) { ActTxt = FString::Printf(TEXT("¥%s · 需 Lv.%d"), *Money(Tr.Price), Tr.MinLevel); ActCol = WithA(Cream, 0.55f); }

				else if (GC.Money < Tr.Price) { ActTxt = FString::Printf(TEXT("¥%s · 资金不足"), *Money(Tr.Price)); ActCol = Bad; }

				else { ActTxt = FString::Printf(TEXT("¥%s · Enter 购买"), *Money(Tr.Price)); ActCol = Amber; }

				Text(L0 + 4, ActTxt, 1346, TY + 12, 11.f, bFoc ? Amber : ActCol, FontBold, 1.f);

				Text(L0 + 4, FString::Printf(TEXT("档位 %d  ·  已拥有 %d / %d"), Tr.Tier + 1, GC.OwnedTrucks.Num(), ShanhaiCareer::TruckCatalog().Num()), 1346, TY + 36, 9.f, WithA(Cream, 0.40f), FontRegular, 1.f);

			}



			// ---- drivers ----

			Text(L0 + 2, TEXT("司 机 名 册  ·  6 名  ·  指派到城市车库或走廊获取被动收入"), 700, 481, 9.5f, WithA(Amber, 0.9f), FontBold);

			for (int32 i = 0; i < ShanhaiCareer::DriverCatalog().Num(); ++i)

			{

				const ShanhaiCareer::FShanhaiDriverDef& Dv = ShanhaiCareer::DriverCatalog()[i];

				const bool bHired = GC.HiredDrivers.Contains(Dv.Id);

				const FString Post = ShanhaiCareer::DriverPost(GC, Dv.Id);

				const float DY = 500.f + i * 53.f;

				const bool bFoc = Focus == 7 + i;

				Box(L0 + 2, 700, DY, 656, 47, 12.f, bHired ? SR(22, 27, 24, 0.90f) : SR(12, 16, 23, 0.84f), bFoc ? WithA(Amber, 0.9f) : (bHired ? WithA(Teal, 0.32f) : SR(255, 255, 255, 0.06f)), bFoc ? 1.8f : 1.f);

				Text(L0 + 3, Dv.Name, 722, DY + 5, 13.f, Cream, FontBold);

				Text(L0 + 3, FString::Printf(TEXT("技能 %d  ·  %s"), Dv.Skill, *Dv.Desc), 722, DY + 25, 9.f, WithA(Cream, 0.52f), FontRegular);

				if (bHired)

				{

					Text(L0 + 4, FString::Printf(TEXT("指派 %s  ·  每次 +¥%d"), *ShanhaiExplore::CityName(Post), ShanhaiCareer::DriverIncomeFor(GC, Dv.Id)), 1020, DY + 13, 10.5f, WithA(Teal, 0.92f), FontBold);

					Text(L0 + 4, bFoc ? TEXT("Enter 切换岗位") : TEXT("已雇佣"), 1346, DY + 14, 10.5f, bFoc ? Amber : WithA(Cream, 0.55f), FontBold, 1.f);

				}

				else

				{

					Text(L0 + 4, FString::Printf(TEXT("¥%s  ·  默认指派重庆"), *Money(Dv.HireCost)), 1020, DY + 13, 10.5f, WithA(Cream, 0.66f), FontRegular);

					Text(L0 + 4, bFoc ? (GC.Money >= Dv.HireCost && GC.HiredDrivers.Num() < 6 ? TEXT("Enter 雇佣") : FString(TEXT("不可雇佣"))) : (GC.Money >= Dv.HireCost && GC.HiredDrivers.Num() < 6 ? TEXT("待雇") : TEXT("资金不足")), 1346, DY + 14, 10.5f, bFoc ? Amber : WithA(Cream, 0.50f), FontBold, 1.f);

				}

			}

			Text(L0 + 2, TEXT("Enter 执行当前高亮操作  ·  Esc 返回  ·  改动即时写入存档 v4（失败会 toast 原因）"), 84, 852, 10.f, WithA(Cream, 0.42f), FontRegular);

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



	// ---- M4 result extra line (city / stops / multistop / daily / loan) ----

	if (U.State == EShanhaiState::Result && !U.ResultM4Line.IsEmpty())

	{

		Text(L0 + 20, U.ResultM4Line, 720, 172, 10.5f, WithA(Gold, 0.92f), FontBold, 0.5f);

	}





	return L0;

}

