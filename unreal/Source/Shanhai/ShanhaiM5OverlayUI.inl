// Copyright (c) 2026 Shanhai Between. All Rights Reserved.
// M5 overlay UI: company starter guide card (5 steps) + facility interaction panel (E).
// Included by SShanhaiOverlay::OnPaint (ShanhaiUI.cpp) after the navigation UI include.
// Fields read: Ui.bGuideActive / GuideStep / GuideDoneMask; Ui.bFacilityOpen / FacilityKind / FacilityKicker /
// FacilityTitle / FacilitySub / FacilityRows ("Label|Sub|Enabled") / FacilitySel. Hit-testing: ShanhaiM5OverlayUI.h.
{
	using namespace ShanhaiGameplayUi;

	// =====================================================================================
	//  A) 公司起步 5 步引导 — small card at left-middle (above route card, below multi-stop).
	// =====================================================================================
	if (U.bGuideActive && U.State == EShanhaiState::Playing && !U.bFacilityOpen && !U.NavMapOpen && !U.bSeatMenu && !U.bShowSettings)
	{
		const FBox2D GR = GuideCardRect();
		const float GX = GR.Min.X, GY = GR.Min.Y, GW = GR.Max.X - GR.Min.X, GH = GR.Max.Y - GR.Min.Y;
		const bool bAllDone = U.GuideStep >= GuideStepCount;
		const int32 Step = FMath::Clamp(U.GuideStep, 0, GuideStepCount - 1);
		const FLinearColor GuideAccent = bAllDone ? Teal : Amber;
		Box(L0 + 34, GX, GY, GW, GH, 16.f, SR(8, 11, 17, 0.88f), WithA(GuideAccent, 0.50f), 1.2f);
		Box(L0 + 35, GX, GY + 16, 3.5f, GH - 32, 1.75f, GuideAccent);
		Text(L0 + 35, TEXT("公 司 起 步   ·   S T A R T E R   G U I D E"), GX + 18, GY + 12, 8.2f, WithA(GuideAccent, 0.92f), FontBold);
		Text(L0 + 35, TEXT("G 收起 / 展开"), GX + GW - 18, GY + 12, 8.2f, WithA(Cream, 0.40f), FontRegular, 1.f);
		Text(L0 + 35, bAllDone ? FString(TEXT("公司起步  ·  5 / 5 已全部完成")) : FString::Printf(TEXT("第 %d / %d 步  ·  %s"), Step + 1, GuideStepCount, GuideStepTitle(Step)), GX + 18, GY + 30, 14.5f, Cream, FontBold);

		// body: wrap into 2 lines (≈31 CJK chars per line at 10pt within 336px)
		{
			const FString Body = bAllDone ? FString(TEXT("已能独立经营：继续接单、扩编车队，向 9 车头 / 9 司机、20 地标与全成就进发。")) : FString(GuideStepBody(Step));
			const int32 MaxC = 31;
			Text(L0 + 35, Body.Left(MaxC), GX + 18, GY + 58, 10.f, WithA(Cream, 0.64f), FontRegular);
			if (Body.Len() > MaxC) Text(L0 + 35, Body.Mid(MaxC), GX + 18, GY + 76, 10.f, WithA(Cream, 0.64f), FontRegular);
		}

		// 5-step progress: done = teal, current = amber, pending = dim
		for (int32 k = 0; k < GuideStepCount; ++k)
		{
			const bool bDone = bAllDone || ((U.GuideDoneMask >> k) & 1) != 0;
			const bool bCur = (!bAllDone && k == Step);
			const FLinearColor PC = bDone ? Teal : (bCur ? Amber : WithA(Cream, 0.20f));
			const float PX = GX + 18.f + k * 64.f;
			Box(L0 + 35, PX + 18, GY + 106, 26, 22, 8.f, WithA(PC, bDone ? 0.18f : (bCur ? 0.24f : 0.06f)), WithA(PC, bDone || bCur ? 0.7f : 0.22f), 1.f);
			Text(L0 + 36, bDone ? FString(TEXT("✓")) : FString::FromInt(k + 1), PX + 31, GY + 110, 9.5f, bDone ? Teal : (bCur ? Amber : WithA(Cream, 0.40f)), FontBold, 0.5f);
			Box(L0 + 35, PX, GY + 134, 58, 5, 2.5f, SR(255, 255, 255, 0.08f));
			if (bDone || bCur) Box(L0 + 36, PX, GY + 134, 58, 5, 2.5f, PC);
		}
		Text(L0 + 35, FString::Printf(TEXT("已完成 %d / %d 步  ·  旧档不触发引导  ·  可随时关闭"), FMath::Clamp(U.GuideStep, 0, GuideStepCount), GuideStepCount), GX + 18, GY + 146, 8.f, WithA(Cream, 0.34f), FontRegular);
	}

	// =====================================================================================
	//  B) 设施交互面板 — modal centered card (服务区 / 货运站·仓库·门店 / 车库·车行)
	// =====================================================================================
	if (U.bFacilityOpen)
	{
		const FBox2D CR = FacilityCardRect();
		const float CX = CR.Min.X, CY = CR.Min.Y, CW = CR.Max.X - CR.Min.X, CH = CR.Max.Y - CR.Min.Y;
		const FLinearColor KCol = U.FacilityKind == 0 ? Teal : (U.FacilityKind == 1 ? Amber : Gold);
		Box(L0 + 40, 0, 0, 1440, 900, 0.f, SR(0, 0, 0, 0.62f));
		Box(L0 + 41, CX, CY, CW, CH, 22.f, SR(11, 15, 23, 0.985f), WithA(KCol, 0.55f), 1.4f);
		Box(L0 + 42, CX + 28, CY, CW - 56, 3.5f, 1.75f, KCol);
		Text(L0 + 42, U.FacilityKicker.IsEmpty() ? FacilityKindLabel(U.FacilityKind) : U.FacilityKicker, CX + 36, CY + 22, 8.5f, WithA(KCol, 0.94f), FontBold);
		Text(L0 + 42, U.FacilityTitle.IsEmpty() ? FString(TEXT("设施")) : U.FacilityTitle, CX + 36, CY + 40, 26.f, Cream, FontDisplay);
		Text(L0 + 42, U.FacilitySub.IsEmpty() ? FString(TEXT("停靠服务 · 选择一项操作")) : U.FacilitySub, CX + 36, CY + 84, 10.5f, WithA(Cream, 0.56f), FontRegular);
		Box(L0 + 42, CX + 36, CY + 108, CW - 72, 1, 0.f, SR(255, 255, 255, 0.08f));

		const int32 N = U.FacilityRows.Num();
		const int32 Sel = FMath::Clamp(U.FacilitySel, 0, FMath::Max(0, N - 1));
		if (N == 0)
		{
			Text(L0 + 42, TEXT("暂无可执行操作"), CX + CW * 0.5f, CY + 210, 14.f, WithA(Cream, 0.50f), FontBold, 0.5f);
			Text(L0 + 42, TEXT("稍后再来，或换一处设施停靠。"), CX + CW * 0.5f, CY + 240, 9.5f, WithA(Cream, 0.34f), FontRegular, 0.5f);
		}
		for (int32 r = 0; r < N && r < FacilityRowsVisible; ++r)
		{
			TArray<FString> P;
			U.FacilityRows[r].ParseIntoArray(P, TEXT("|"), false);
			const FString Lbl = P.Num() > 0 ? P[0] : FString(TEXT("—"));
			const FString Sb = P.Num() > 1 ? P[1] : FString();
			const bool bEn = P.Num() > 2 ? (P[2] != TEXT("0") && P[2] != TEXT("false")) : true;
			const FBox2D RR = FacilityRowRect(r);
			const bool bSel = (r == Sel);
			Box(L0 + 42, RR.Min.X, RR.Min.Y, RR.Max.X - RR.Min.X, RR.Max.Y - RR.Min.Y, 12.f,
				bSel ? SR(33, 27, 18, 0.96f) : SR(255, 255, 255, 0.032f),
				bSel ? WithA(Amber, 0.82f) : SR(255, 255, 255, 0.075f), bSel ? 1.7f : 1.f);
			Box(L0 + 43, RR.Min.X + 12, RR.Min.Y + 11, 26, 26, 9.f,
				bSel ? WithA(Amber, 0.22f) : SR(255, 255, 255, 0.045f),
				bSel ? WithA(Amber, 0.7f) : SR(255, 255, 255, 0.12f), 1.f);
			Text(L0 + 43, FString::FromInt(r + 1), RR.Min.X + 25, RR.Min.Y + 15, 10.5f, bSel ? Amber : WithA(Cream, 0.50f), FontNumeric, 0.5f);
			Text(L0 + 43, Lbl, RR.Min.X + 52, RR.Min.Y + 7, 13.f, !bEn ? WithA(Cream, 0.30f) : (bSel ? Cream : WithA(Cream, 0.86f)), FontBold);
			if (!Sb.IsEmpty()) Text(L0 + 43, Sb, RR.Min.X + 52, RR.Min.Y + 27, 9.f, !bEn ? WithA(Cream, 0.24f) : WithA(Cream, 0.42f), FontRegular);
			if (bSel && bEn) Text(L0 + 43, TEXT("Enter 确认"), RR.Max.X - 14, RR.Min.Y + 16, 9.5f, Amber, FontBold, 1.f);
			else if (!bEn) Text(L0 + 43, TEXT("不可用"), RR.Max.X - 14, RR.Min.Y + 16, 9.f, WithA(Cream, 0.26f), FontRegular, 1.f);
		}
		Text(L0 + 42, N > FacilityRowsVisible ? FString::Printf(TEXT("共 %d 项 · 列表仅显示前 %d 项，请用键盘选择或滚动"), N, FacilityRowsVisible) : FString(TEXT("选择后立即生效并写入当前存档槽")), CX + 36, CY + 414, 8.8f, WithA(Cream, 0.34f), FontRegular);
		Text(L0 + 42, TEXT("W / S 选择  ·  Enter 确认  ·  Esc 关闭"), CX + 36, CY + 448, 9.5f, WithA(Cream, 0.46f), FontRegular);

		const FBox2D CL = FacilityCloseRect();
		Box(L0 + 42, CL.Min.X, CL.Min.Y, CL.Max.X - CL.Min.X, CL.Max.Y - CL.Min.Y, 17.f, SR(255, 255, 255, 0.06f), SR(255, 255, 255, 0.18f), 1.f);
		Text(L0 + 43, TEXT("关闭  Esc"), (CL.Min.X + CL.Max.X) * 0.5f, CL.Min.Y + 9.f, 10.5f, WithA(Cream, 0.80f), FontBold, 0.5f);
	}
}
