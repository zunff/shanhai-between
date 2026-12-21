// Copyright (c) 2026 Shanhai Between. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "Widgets/SLeafWidget.h"
#include "Fonts/CompositeFont.h"
#include "Math/Box2D.h"

class AShanhaiGameMode;

namespace ShanhaiUi
{
	struct FLayout
	{
		float W = 1440.f, H = 900.f, S = 1.f, Ox = 0.f, Oy = 0.f;
		FBox2D CardTruck, CardCanal, CardHighway, PauseResume, PauseMenu, ResultRetry, ResultMenu, ViewBtn, PauseBtn, InteractBtn;
		FBox2D MenuGarage, GarageGo, GarageBack, ContractRow[6], GarageBuy[5], GarageAch, LedgerBack, GarageWeather, MapBack;
		// M2.3/M3.4: route map — 6 clickable station nodes + 8 clickable contract pills (6 → 8 with 医送 / 午夜鲜食) + canvas / back-button hit boxes
		FBox2D MapNode[6], MapPill[8], MapCanvas;
		FVector2D MapNodePos[6];
		// M3.3: first-run onboarding CTA + settings panel (menu/pause entry, 4 rows, quality pills, volume zones, back)
		FBox2D OnboardingBtn, MenuSettings, PauseSettings, SettingsRow[4], SettingsQualityPill[3], SettingsVolMinus, SettingsVolPlus, SettingsBack;
		FLayout(float InW, float InH);
		FVector2D ToDesign(float X, float Y) const;
	};
}

class SShanhaiOverlay : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(SShanhaiOverlay) {}
		SLATE_ARGUMENT(TWeakObjectPtr<AShanhaiGameMode>, Owner)
	SLATE_END_ARGS()

	void Construct(const FArguments& InArgs);

	virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& AllottedGeometry, const FSlateRect& MyCullingRect, FSlateWindowElementList& OutDrawElements, int32 LayerId, const FWidgetStyle& InWidgetStyle, bool bParentEnabled) const override;
	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(1440.0, 900.0); }

private:
	TWeakObjectPtr<AShanhaiGameMode> Owner;
	TSharedPtr<FStandaloneCompositeFont> FontRegular;
	TSharedPtr<FStandaloneCompositeFont> FontBold;
	TSharedPtr<FStandaloneCompositeFont> FontDisplay;
	TSharedPtr<FStandaloneCompositeFont> FontNumeric;
};
