// Copyright (c) 2026 Shanhai Between. All Rights Reserved.
// M5 UI: 启动「公司存档」3 槽页 + 「联运公司」6 tab 页.
// Included by SShanhaiOverlay::OnPaint (ShanhaiUI.cpp) when State == Slots || Company.
// All geometry / row & action builders / hit-testing live in ShanhaiGameplayUI.h (shared with ReadInputGameplay).
{
	const FShanhaiCareer& GC = Owner->GetCareer();
	using namespace ShanhaiGameplayUi;

	auto BrandCol = [](int32 Brand) -> FLinearColor
	{
		if (Brand == 1) return SR(104, 190, 232);   // 雾青
		if (Brand == 2) return SR(116, 208, 146);   // 松绿
		return SR(255, 158, 78);                    // 山海橙
	};
	auto BrandLabel = [](int32 Brand) -> FString
	{
		return FString(ShanhaiCareer::BrandName(Brand));
	};
	auto FitW = [&](const FString& S, float MaxW, float Sz, const TSharedPtr<FStandaloneCompositeFont>& F) -> FString
	{
		if (MaxW <= 4.f || TextW(S, FontOf(F, Sz)) <= MaxW) return S;
		FString Cut = S;
		while (Cut.Len() > 1 && TextW(Cut + TEXT("…"), FontOf(F, Sz)) > MaxW) Cut.LeftChopInline(1);
		return Cut + TEXT("…");
	};
	auto Wrap2 = [&](const FString& S, int32 MaxChars) -> TArray<FString>
	{
		TArray<FString> Out;
		if (S.IsEmpty()) return Out;
		if (S.Len() <= MaxChars) { Out.Add(S); return Out; }
		Out.Add(S.Left(MaxChars));
		FString Rest = S.Mid(MaxChars);
		if (Rest.Len() > MaxChars) Rest = Rest.Left(MaxChars - 1) + TEXT("…");
		Out.Add(Rest);
		return Out;
	};
	auto Pill = [&](int32 Layer, float X, float Y, float W, float H, const FString& Label, bool bOn, const FLinearColor& Accent, float FontSize = 11.f)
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
	auto DrawTag = [&](int32 Layer, float RightX, float Y, const FString& TagS, const FLinearColor& Col, bool bSolid = false)
	{
		const float TW = TextW(TagS, FontOf(FontBold, 9.f));
		const float W = TW + 16.f;
		Box(Layer, RightX - W, Y, W, 20.f, 10.f, WithA(Col, bSolid ? 0.24f : 0.11f), WithA(Col, 0.58f), 1.f);
		Text(Layer + 1, TagS, RightX - W * 0.5f, Y + 3.f, 9.f, Col, FontBold, 0.5f);
	};
	auto DrawActionBtn = [&](int32 Layer, const FBox2D& R, const FCompanyAction& A, bool bPrimary, bool bDanger, float FontSize = 11.f)
	{
		const float X = R.Min.X, Y = R.Min.Y, W = R.Max.X - R.Min.X, H = R.Max.Y - R.Min.Y;
		const FLinearColor Fill = !A.bEnabled ? SR(255, 255, 255, 0.035f) : (bDanger ? WithA(Bad, 0.16f) : (bPrimary ? Amber : SR(255, 255, 255, 0.07f)));
		const FLinearColor Outline = !A.bEnabled ? SR(255, 255, 255, 0.08f) : (bDanger ? WithA(Bad, 0.62f) : (bPrimary ? WithA(Cream, 0.5f) : SR(255, 255, 255, 0.20f)));
		const FLinearColor TC = !A.bEnabled ? WithA(Cream, 0.30f) : (bDanger ? WithA(Bad, 0.95f) : (bPrimary ? Ink : Cream));
		Box(Layer, X, Y, W, H, 10.f, Fill, Outline, 1.f);
		Text(Layer + 1, FitW(A.Label, W - 14.f, FontSize, FontBold), X + W * 0.5f, Y + (H - FontSize * 1.35f) * 0.5f, FontSize, TC, FontBold, 0.5f);
	};
	auto DrawToast = [&](float TY)
	{
		if (U.ToastAlpha > 0.01f && !U.ToastText.IsEmpty())
		{
			const float A = FMath::Clamp(U.ToastAlpha, 0.f, 1.f);
			const float Y = TY - (1.f - A) * 8.f;
			const bool bSub = !U.ToastSub.IsEmpty();
			const float TH = bSub ? 58.f : 42.f;
			const float TW = FMath::Clamp(440.f + (bSub ? 6.5f * (float)U.ToastSub.Len() : 0.f), 420.f, 820.f);
			Box(L0 + 60, 720 - TW * 0.5f, Y, TW, TH, 16.f, SR(7, 10, 16, 0.96f * A), WithA(U.ToastAccent, 0.72f * A), 1.2f);
			Box(L0 + 61, 720 - TW * 0.5f + 20, Y + 12, 3.5f, TH - 24, 1.5f, WithA(U.ToastAccent, A));
			Text(L0 + 61, FitW(U.ToastText, TW - 70.f, 14.5f, FontBold), 720, Y + 9, 14.5f, WithA(Cream, A), FontBold, 0.5f);
			if (bSub) Text(L0 + 61, FitW(U.ToastSub, TW - 60.f, 11.5f, FontRegular), 720, Y + 32, 11.5f, WithA(U.ToastAccent, 0.95f * A), FontRegular, 0.5f);
		}
	};

	// =====================================================================================
	//  1) 启动「公司存档」页 — 3 槽卡片 + 新建/重命名/删除/恢复备份/另存为/继续本趟 modal
	// =====================================================================================
	if (U.State == EShanhaiState::Slots)
	{
		// backdrop
		Box(L0, 0, 0, 1440, 900, 0.f, SR(5, 8, 13, 1.f));
		Box(L0 + 1, 0, 0, 1440, 4, 0.f, WithA(Amber, 0.9f));
		Box(L0 + 1, 0, 4, 1440, 220, 0.f, SR(11, 16, 24, 0.72f));
		Box(L0 + 1, 0, 224, 1440, 1, 0.f, SR(255, 255, 255, 0.07f));
		// faint atlas-like ornament (top right)
		Box(L0 + 1, 1028, 54, 348, 108, 18.f, SR(255, 255, 255, 0.022f), SR(255, 255, 255, 0.055f), 1.f);
		Box(L0 + 2, 1028, 54, 4, 108, 2.f, WithA(Amber, 0.8f));
		Text(L0 + 3, TEXT("L O C A L   S A V E S"), 1052, 68, 8.5f, WithA(Amber, 0.9f), FontBold);
		Text(L0 + 3, TEXT("3 个本机存档槽"), 1052, 86, 17.f, Cream, FontBold);
		Text(L0 + 3, TEXT("每槽 3 份滚动备份 · 原子写入 · 损坏自动回退"), 1052, 118, 9.5f, WithA(Cream, 0.55f), FontRegular);
		Text(L0 + 3, TEXT("设置与键位全局共享 · schema v5"), 1052, 136, 9.f, WithA(Cream, 0.36f), FontRegular);

		// masthead
		Box(L0 + 2, 64, 42, 16, 16, 4.5f, Amber);
		Box(L0 + 3, 70, 48, 4, 4, 1.5f, Ink);
		Text(L0 + 2, TEXT("S H A N H A I   B E T W E E N   ·   L O G I S T I C S"), 94, 42, 9.5f, WithA(Amber, 0.92f), FontBold);
		Text(L0 + 2, TEXT("山海之间"), 64, 64, 48.f, Cream, FontDisplay);
		Text(L0 + 2, TEXT("联运公司  ·  公司存档"), 342, 84, 19.f, WithA(Cream, 0.90f), FontBold);
		Text(L0 + 2, TEXT("选择一间公司启程，或新建你的联运事业。"), 64, 150, 12.f, WithA(Cream, 0.68f), FontRegular);
		Text(L0 + 2, TEXT("每个槽位独立保存公司、车头、挂车、司机、合同、探索与成就、市场、游戏时钟与天气种子。"), 64, 176, 10.5f, WithA(Cream, 0.42f), FontRegular);
		Text(L0 + 2, TEXT("旧 v4 档自动升级进槽 1 · 进度保留"), 1376, 176, 9.5f, WithA(Cream, 0.42f), FontRegular, 1.f);

		// ---- 3 slot cards ----
		for (int32 i = 0; i < SlotCount; ++i)
		{
			FShanhaiSlotCardUi Card;
			if (U.SlotCards.IsValidIndex(i)) Card = U.SlotCards[i];
			Card.Slot = i + 1;
			const bool bSel = (U.SlotSel == i);
			const bool bFilled = Card.bExists && !Card.bCorrupt;
			const FLinearColor Accent = Card.bExists ? BrandCol(Card.Brand) : SR(150, 158, 168);
			const float X = 64.f + i * SlotCardStep, Y = SlotCardY, W = SlotCardW, H = SlotCardH;

			Box(L0 + 2, X, Y, W, H, 22.f,
				bSel ? SR(22, 25, 32, 0.98f) : SR(12, 15, 22, 0.94f),
				bSel ? WithA(Amber, 0.80f) : SR(255, 255, 255, 0.09f), bSel ? 1.8f : 1.f);
			if (bSel) Box(L0 + 3, X + 30, Y, W - 60, 3.5f, 1.75f, Amber);
			Box(L0 + 3, X + 1, Y + 22, 4.f, 44.f, 2.f, bSel ? Accent : WithA(Accent, 0.55f));

			// slot number + status
			Text(L0 + 4, FString::Printf(TEXT("存 档  %02d"), i + 1), X + 26, Y + 22, 9.5f, WithA(bSel ? Amber : Cream, 0.82f), FontBold);
			const FString StTxt = Card.bCorrupt ? FString(TEXT("主档损坏")) : (!Card.bExists ? FString(TEXT("空槽")) : (Card.bLegacy ? FString(TEXT("旧 v4 档")) : FString(TEXT("可读取"))));
			const FLinearColor StCol = Card.bCorrupt ? Bad : (!Card.bExists ? Muted : (Card.bLegacy ? Gold : Good));
			{
				const float TW = TextW(StTxt, FontOf(FontBold, 9.5f)) + 20.f;
				Box(L0 + 4, X + W - 24.f - TW, Y + 18, TW, 23.f, 11.5f, WithA(StCol, 0.13f), WithA(StCol, 0.62f), 1.f);
				Text(L0 + 5, StTxt, X + W - 24.f - TW * 0.5f, Y + 22, 9.5f, StCol, FontBold, 0.5f);
			}

			// company name
			if (Card.bExists)
			{
				const FString Name = Card.CompanyName.IsEmpty() ? FString(TEXT("未命名公司")) : Card.CompanyName;
				const float NameSize = FMath::Clamp((W - 56.f) / FMath::Max(4, Name.Len()), 18.f, 29.f);
				Text(L0 + 4, FitW(Name, W - 52.f, NameSize, FontDisplay), X + 26, Y + 56, NameSize, Cream, FontDisplay);
			}
			else
			{
				Text(L0 + 4, TEXT("空存档位"), X + 26, Y + 60, 25.f, WithA(Cream, 0.34f), FontDisplay);
			}

			// brand + level
			if (Card.bExists)
			{
				Box(L0 + 4, X + 26, Y + 114, 10, 10, 5.f, Accent);
				Text(L0 + 4, FString::Printf(TEXT("品牌 · %s"), *BrandLabel(Card.Brand)), X + 44, Y + 110, 11.f, WithA(Cream, 0.74f), FontRegular);
				Text(L0 + 4, FString::Printf(TEXT("Lv.%d"), FMath::Max(1, Card.Level)), X + W - 26, Y + 108, 12.f, Card.bCorrupt ? Muted : WithA(Accent, 0.95f), FontNumeric, 1.f);
			}
			else
			{
				Text(L0 + 4, TEXT("尚未创建公司 · 2–12 字名称 + 3 种品牌色"), X + 26, Y + 110, 10.5f, WithA(Cream, 0.36f), FontRegular);
			}

			// money
			Text(L0 + 4, TEXT("营 运 资 金"), X + 26, Y + 160, 9.f, WithA(Cream, 0.45f), FontBold);
			if (Card.bExists && !Card.bCorrupt)
			{
				Text(L0 + 4, FString::Printf(TEXT("¥ %s"), *Money(Card.Money)), X + 26, Y + 176, 33.f, Amber, FontNumeric);
			}
			else
			{
				Text(L0 + 4, TEXT("¥ —"), X + 26, Y + 176, 33.f, WithA(Cream, 0.26f), FontNumeric);
			}
			Box(L0 + 4, X + 26, Y + 236, W - 52, 1, 0.f, SR(255, 255, 255, 0.08f));

			// info rows
			{
				static const TCHAR* Lbl[3] = { TEXT("游戏时长"), TEXT("最后保存"), TEXT("滚动备份") };
				const FString Val[3] = {
					Card.bExists && !Card.bCorrupt ? (Card.PlayLabel.IsEmpty() ? FString(TEXT("—")) : Card.PlayLabel) : FString(TEXT("—")),
					Card.bExists ? (Card.SavedAtLabel.IsEmpty() ? FString(TEXT("—")) : Card.SavedAtLabel) : FString(TEXT("—")),
					Card.bExists ? FString::Printf(TEXT("%d 份"), FMath::Max(0, Card.BackupCount)) : FString(TEXT("—"))
				};
				for (int32 k = 0; k < 3; ++k)
				{
					const float LY = Y + 252.f + k * 27.f;
					Text(L0 + 4, Lbl[k], X + 26, LY, 10.f, WithA(Cream, 0.42f), FontRegular);
					Text(L0 + 4, FitW(Val[k], 240.f, 11.f, FontRegular), X + W - 26, LY - 1, 11.f, WithA(Cream, 0.80f), FontRegular, 1.f);
				}
			}

			// note
			{
				FString Note;
				FLinearColor NoteCol = WithA(Cream, 0.40f);
				if (Card.bCorrupt) { Note = TEXT("主档损坏 · 可从滚动备份恢复，恢复后继续经营"); NoteCol = Bad; }
				else if (Card.bLegacy) { Note = TEXT("旧 v4 档 · 读取时自动升级为 v5，资金/等级/探索/成就/司机/车库/贷款全部保留"); NoteCol = Gold; }
				else if (!Card.bExists) { Note = TEXT("点击「新建公司」开始 · 2–12 字名称 + 3 种品牌色"); }
				else if (!Card.NoteLabel.IsEmpty()) { Note = Card.NoteLabel; NoteCol = WithA(Cream, 0.52f); }
				else { Note = TEXT("自动保存：接单 · 结算 · 购车/卖车 · 派车 · 退出菜单"); }
				const TArray<FString> Lines = Wrap2(Note, 34);
				for (int32 k = 0; k < Lines.Num(); ++k) Text(L0 + 4, Lines[k], X + 26, Y + 334.f + k * 17.f, Card.bCorrupt || Card.bLegacy ? 10.5f : 9.5f, NoteCol, Card.bCorrupt || Card.bLegacy ? FontBold : FontRegular);
			}

			// primary button
			{
				const FBox2D B = SlotPrimaryRect(i);
				const bool bDanger = Card.bCorrupt;
				const FLinearColor BF = bDanger ? WithA(Bad, 0.88f) : (bSel ? Amber : WithA(Accent, 0.92f));
				Box(L0 + 4, B.Min.X, B.Min.Y, B.Max.X - B.Min.X, B.Max.Y - B.Min.Y, 22.f, BF, WithA(Cream, 0.42f), 1.f);
				const FString Lbl = !Card.bExists ? FString(TEXT("＋  新建公司")) : (Card.bCorrupt ? FString(TEXT("恢复备份")) : FString(TEXT("读取存档  →")));
				Text(L0 + 5, Lbl, (B.Min.X + B.Max.X) * 0.5f, B.Min.Y + 12.f, 14.5f, bDanger ? Cream : Ink, FontBold, 0.5f);
			}
			// secondary buttons
			auto SecBtn = [&](const FBox2D& B, const FString& Lbl, bool bEnabled, bool bDanger = false)
			{
				Box(L0 + 4, B.Min.X, B.Min.Y, B.Max.X - B.Min.X, B.Max.Y - B.Min.Y, 9.f,
					bEnabled ? SR(255, 255, 255, 0.055f) : SR(255, 255, 255, 0.022f),
					bEnabled ? (bDanger ? WithA(Bad, 0.42f) : SR(255, 255, 255, 0.16f)) : SR(255, 255, 255, 0.06f), 1.f);
				Text(L0 + 5, Lbl, (B.Min.X + B.Max.X) * 0.5f, B.Min.Y + 8.f, 10.5f, !bEnabled ? WithA(Cream, 0.27f) : (bDanger ? WithA(Bad, 0.92f) : WithA(Cream, 0.74f)), FontBold, 0.5f);
			};
			const bool bHasBackup = Card.BackupCount > 0 || Card.bHasBackup;
			SecBtn(SlotRestoreRect(i), TEXT("恢复备份"), bHasBackup);
			SecBtn(SlotRenameRect(i), TEXT("重命名"), Card.bExists && !Card.bCorrupt);
			SecBtn(SlotDeleteRect(i), TEXT("删除"), Card.bExists, true);
		}

		// ---- bottom key hints ----
		{
			auto Hint = [&](const FString& K, const FString& Lbl, float X, float Y, float& OutNext) -> void
			{
				const float KW = Key(L0 + 2, K, X, Y, 10.f);
				const float TW = TextW(Lbl, FontOf(FontRegular, 10.5f));
				Text(L0 + 3, Lbl, X + KW + 8.f, Y + 5.f, 10.5f, WithA(Cream, 0.58f), FontRegular);
				OutNext = X + KW + 8.f + TW + 22.f;
			};
			float HX = 64.f;
			Hint(TEXT("A / D"), TEXT("选择存档槽"), HX, 722.f, HX);
			Hint(TEXT("Enter"), TEXT("读取 / 新建"), HX, 722.f, HX);
			Hint(TEXT("F2"), TEXT("重命名"), HX, 722.f, HX);
			Hint(TEXT("F3"), TEXT("恢复备份"), HX, 722.f, HX);
			Hint(TEXT("Del"), TEXT("删除存档"), HX, 722.f, HX);
			Hint(TEXT("Esc"), TEXT("退出"), HX, 722.f, HX);
			Box(L0 + 2, 64, 760, 1312, 1, 0.f, SR(255, 255, 255, 0.07f));
			Text(L0 + 2, TEXT("读档后可选择「继续本趟 / 放弃回车库」；新档 07:00 开始，1 现实分钟 = 12 游戏分钟。"), 64, 776, 10.f, WithA(Cream, 0.42f), FontRegular);
			Text(L0 + 2, TEXT("山海之间  ·  中国公路模拟   —   M5 联运公司 2.0"), 64, 836, 9.5f, WithA(Amber, 0.62f), FontBold);
			Text(L0 + 2, TEXT("资料仅保存在本机  ·  Saved/shanhai_slots/  ·  旧 v4 档自动升级进槽 1"), 1376, 836, 9.5f, WithA(Cream, 0.34f), FontRegular, 1.f);
		}

		// ---- toast ----
		DrawToast(26.f);

		// ---- modal ----
		if (U.SlotModal != 0)
		{
			const int32 Modal = U.SlotModal;
			Box(L0 + 20, 0, 0, 1440, 900, 0.f, SR(0, 0, 0, 0.64f));
			const FBox2D MC = SlotModalCardRect();
			const float MX = MC.Min.X, MY = MC.Min.Y, MW = MC.Max.X - MC.Min.X, MH = MC.Max.Y - MC.Min.Y;
			const FLinearColor ModAccent = Modal == 3 ? Bad : (Modal == 6 ? Teal : Amber);
			Box(L0 + 21, MX, MY, MW, MH, 24.f, SR(11, 15, 23, 0.985f), WithA(ModAccent, 0.55f), 1.4f);
			Box(L0 + 22, MX + 28, MY, MW - 56, 3.5f, 1.75f, ModAccent);
			static const TCHAR* ModalKickers[7] = { TEXT(""), TEXT("N E W   C O M P A N Y"), TEXT("R E N A M E   C O M P A N Y"), TEXT("D E L E T E   S A V E"), TEXT("R E S T O R E   B A C K U P"), TEXT("S A V E   A S"), TEXT("R E S U M E   C O N T R A C T") };
			Text(L0 + 23, ModalKickers[FMath::Clamp(Modal, 0, 6)], MX + 36, MY + 24, 8.5f, WithA(ModAccent, 0.92f), FontBold);

			FString Title = U.SlotModalTitle;
			FString Sub = U.SlotModalSub;
			if (Title.IsEmpty())
			{
				if (Modal == 1) Title = TEXT("新建公司");
				else if (Modal == 2) Title = TEXT("重命名公司");
				else if (Modal == 3) Title = FString::Printf(TEXT("删除存档 %02d？"), U.SlotSel + 1);
				else if (Modal == 4) Title = FString::Printf(TEXT("恢复备份 · 存档 %02d"), U.SlotSel + 1);
				else if (Modal == 5) Title = FString::Printf(TEXT("另存为 · 存档 %02d"), U.SlotSel + 1);
				else Title = TEXT("发现进行中的合同");
			}
			if (Sub.IsEmpty())
			{
				if (Modal == 1) Sub = TEXT("为你的联运公司命名（2–12 字），并选择品牌色；创建后进入世界菜单。");
				else if (Modal == 2) Sub = TEXT("修改公司名称与品牌色（2–12 字）；存档数据保持不变。");
				else if (Modal == 3) Sub = TEXT("删除后，该公司的全部进度与 3 份滚动备份都会永久移除，且无法恢复。");
				else if (Modal == 4) Sub = TEXT("选择一个滚动备份恢复到该槽；当前进度会被替换（原进度不会保留）。");
				else if (Modal == 5) Sub = TEXT("把当前公司完整复制到空存档槽；当前槽保持不变。");
				else Sub = U.ResumeLabel.IsEmpty() ? FString(TEXT("读档时检测到一趟尚未完成的运输。")) : U.ResumeLabel;
			}
			Text(L0 + 23, FitW(Title, MW - 72.f, 28.f, FontDisplay), MX + 36, MY + 44, 28.f, Cream, FontDisplay);
			{
				const TArray<FString> SL = Wrap2(Sub, 34);
				for (int32 k = 0; k < SL.Num(); ++k) Text(L0 + 23, SL[k], MX + 36, MY + 92.f + k * 19.f, 11.f, WithA(Cream, 0.62f), FontRegular);
			}

			if (Modal == 1 || Modal == 2)
			{
				// input box
				Box(L0 + 23, MX + 36, MY + 138, MW - 72, 58, 13.f, SR(255, 255, 255, 0.055f), WithA(Amber, 0.66f), 1.5f);
				const FString Val = U.SlotInput;
				const float TW = Val.IsEmpty() ? 0.f : TextW(Val, FontOf(FontBold, 20.f));
				if (Val.IsEmpty())
				{
					Text(L0 + 24, TEXT("输入公司名称…"), MX + 54, MY + 155, 19.f, WithA(Cream, 0.30f), FontRegular);
				}
				else
				{
					Text(L0 + 24, FitW(Val, MW - 160.f, 20.f, FontBold), MX + 54, MY + 154, 20.f, Cream, FontBold);
				}
				if (FMath::Fmod(U.Time, 1.0f) < 0.55f)
				{
					const float CX = MX + 54.f + FMath::Min(TW, MW - 160.f) + 3.f;
					Box(L0 + 25, CX, MY + 151, 2.f, 30.f, 1.f, Amber);
				}
				const int32 MaxLen = FMath::Clamp(U.SlotModalInputMax > 0 ? U.SlotModalInputMax : 12, 2, 12);
				Text(L0 + 24, FString::Printf(TEXT("%d / %d 字"), Val.Len(), MaxLen), MX + MW - 52, MY + 202, 9.5f, Val.Len() >= 2 ? WithA(Good, 0.86f) : WithA(Cream, 0.44f), FontRegular, 1.f);
				if (Val.Len() < 2) Text(L0 + 24, TEXT("至少 2 个字"), MX + 54, MY + 202, 9.5f, Val.Len() == 0 ? WithA(Cream, 0.38f) : WithA(Bad, 0.86f), FontRegular);
				else if (Val.Len() > MaxLen) Text(L0 + 24, TEXT("超出长度上限"), MX + 54, MY + 202, 9.5f, Bad, FontBold);

				// brand swatches
				Text(L0 + 23, TEXT("品 牌 色"), MX + 36, MY + 218, 9.f, WithA(Amber, 0.86f), FontBold);
				static const TCHAR* BrandHints[3] = { TEXT("山海橙 · 温暖启程"), TEXT("雾青 · 冷静远行"), TEXT("松绿 · 稳健经营") };
				for (int32 b = 0; b < 3; ++b)
				{
					const FBox2D BR = SlotBrandRect(b);
					const bool bOn = U.SlotBrand == b;
					const FLinearColor BC = BrandCol(b);
					Box(L0 + 23, BR.Min.X, BR.Min.Y, BR.Max.X - BR.Min.X, BR.Max.Y - BR.Min.Y, 13.f,
						bOn ? WithA(BC, 0.20f) : SR(255, 255, 255, 0.035f),
						bOn ? BC : SR(255, 255, 255, 0.10f), bOn ? 2.f : 1.f);
					Box(L0 + 24, BR.Min.X + 14, BR.Min.Y + 18, 22, 22, 11.f, BC, WithA(Cream, 0.5f), 1.f);
					Text(L0 + 24, BrandLabel(b), BR.Min.X + 46, BR.Min.Y + 9, 13.5f, bOn ? Cream : WithA(Cream, 0.82f), FontBold);
					Text(L0 + 24, BrandHints[b], BR.Min.X + 46, BR.Min.Y + 31, 9.f, bOn ? WithA(BC, 0.95f) : WithA(Cream, 0.40f), FontRegular);
					if (bOn) Text(L0 + 25, TEXT("●"), BR.Max.X - 20, BR.Min.Y + 7, 10.f, BC, FontBold, 0.5f);
				}
			}
			else if (Modal == 3)
			{
				FShanhaiSlotCardUi Card;
				if (U.SlotCards.IsValidIndex(U.SlotSel)) Card = U.SlotCards[U.SlotSel];
				Box(L0 + 23, MX + 36, MY + 148, MW - 72, 92, 14.f, WithA(Bad, 0.08f), WithA(Bad, 0.34f), 1.f);
				Box(L0 + 24, MX + 54, MY + 170, 34, 34, 10.f, WithA(Bad, 0.20f), WithA(Bad, 0.7f), 1.f);
				Text(L0 + 24, TEXT("!"), MX + 71, MY + 175, 17.f, Bad, FontBold, 0.5f);
				Text(L0 + 24, FitW(Card.CompanyName.IsEmpty() ? FString::Printf(TEXT("存档 %02d"), U.SlotSel + 1) : Card.CompanyName, 300.f, 15.f, FontBold), MX + 102, MY + 162, 15.f, Cream, FontBold);
				Text(L0 + 24, FString::Printf(TEXT("牌 Lv.%d  ·  资金 ¥%s  ·  %d 份备份"), FMath::Max(1, Card.Level), *Money(Card.Money), Card.BackupCount), MX + 102, MY + 188, 10.f, WithA(Cream, 0.56f), FontRegular);
				Text(L0 + 24, FString::Printf(TEXT("确认删除「存档 %02d」？此操作不可撤销。"), U.SlotSel + 1), MX + 54, MY + 266, 12.5f, WithA(Bad, 0.94f), FontBold);
				Text(L0 + 24, TEXT("如只是暂时不想玩，可直接保留槽位；备份也会一并清除。"), MX + 54, MY + 294, 10.f, WithA(Cream, 0.46f), FontRegular);
			}
			else if (Modal == 4)
			{
				for (int32 i = 0; i < 3; ++i)
				{
					const FBox2D BR = SlotBackupRect(i);
					const bool bOn = U.SlotBackupSel == i;
					const bool bHas = U.SlotBackupLabels.IsValidIndex(i) && !U.SlotBackupLabels[i].IsEmpty();
					Box(L0 + 23, BR.Min.X, BR.Min.Y, BR.Max.X - BR.Min.X, BR.Max.Y - BR.Min.Y, 13.f,
						bOn ? SR(34, 28, 18, 0.96f) : SR(255, 255, 255, 0.035f),
						bOn ? WithA(Amber, 0.8f) : SR(255, 255, 255, 0.09f), bOn ? 1.7f : 1.f);
					Box(L0 + 24, BR.Min.X + 16, BR.Min.Y + 15, 28, 28, 9.f, bHas ? WithA(Amber, bOn ? 0.24f : 0.12f) : SR(255, 255, 255, 0.04f), bHas ? WithA(Amber, 0.6f) : SR(255, 255, 255, 0.1f), 1.f);
					Text(L0 + 25, FString::Printf(TEXT("%d"), i + 1), BR.Min.X + 30, BR.Min.Y + 19, 13.f, bHas ? Amber : WithA(Cream, 0.3f), FontNumeric, 0.5f);
					Text(L0 + 24, bHas ? FitW(U.SlotBackupLabels[i], 430.f, 12.f, bOn ? FontBold : FontRegular) : FString(TEXT("该备份槽为空")), BR.Min.X + 56, BR.Min.Y + 19, 12.f, bHas ? (bOn ? Cream : WithA(Cream, 0.80f)) : WithA(Cream, 0.32f), bOn ? FontBold : FontRegular);
					if (bOn) Text(L0 + 25, TEXT("●"), BR.Max.X - 26, BR.Min.Y + 19, 12.f, Amber, FontBold, 0.5f);
				}
				Text(L0 + 23, TEXT("滚动备份按时间自动生成：每次自动/手动保存都会轮换；恢复前请确认时间与资金。"), MX + 36, MY + 300, 9.5f, WithA(Cream, 0.44f), FontRegular);
			}
			else if (Modal == 5)
			{
				Box(L0 + 23, MX + 36, MY + 148, MW - 72, 110, 14.f, SR(255, 255, 255, 0.035f), SR(255, 255, 255, 0.09f), 1.f);
				Text(L0 + 24, TEXT("当前公司"), MX + 56, MY + 162, 9.f, WithA(Cream, 0.42f), FontBold);
				Text(L0 + 24, FitW(GC.CompanyName.IsEmpty() ? FString(TEXT("未命名公司")) : GC.CompanyName, 420.f, 20.f, FontDisplay), MX + 56, MY + 180, 20.f, Cream, FontDisplay);
				Text(L0 + 24, FString::Printf(TEXT("资金 ¥%s  ·  Lv.%d  ·  游戏时长 %s"), *Money(GC.Money), GC.Level, *ShanhaiCompany::PlayTimeLabel(GC)), MX + 56, MY + 216, 10.5f, WithA(Cream, 0.58f), FontRegular);
				Text(L0 + 24, TEXT("→"), MX + MW * 0.5f, MY + 264, 24.f, Amber, FontBold, 0.5f);
				Text(L0 + 24, FString::Printf(TEXT("复制到「存档 %02d」"), U.SlotSel + 1), MX + MW * 0.5f, MY + 298, 13.f, WithA(Amber, 0.95f), FontBold, 0.5f);
			}
			else if (Modal == 6)
			{
				Box(L0 + 23, MX + 36, MY + 148, MW - 72, 104, 14.f, WithA(Teal, 0.07f), WithA(Teal, 0.30f), 1.f);
				Box(L0 + 24, MX + 54, MY + 170, 34, 34, 10.f, WithA(Teal, 0.2f), WithA(Teal, 0.7f), 1.f);
				Text(L0 + 24, TEXT("▶"), MX + 71, MY + 174, 14.f, Teal, FontBold, 0.5f);
				Text(L0 + 24, FitW(Sub, 500.f, 13.f, FontBold), MX + 102, MY + 166, 13.f, Cream, FontBold);
				Text(L0 + 24, TEXT("继续本趟：恢复到合同进行中的位置、多站进度、货损与剩余时限。"), MX + 102, MY + 192, 9.5f, WithA(Cream, 0.52f), FontRegular);
				Text(L0 + 24, TEXT("放弃回车库：结束本趟且不结算，回到出发点城市；车辆与货物状态重置。"), MX + 102, MY + 210, 9.5f, WithA(Cream, 0.52f), FontRegular);
				Text(L0 + 24, TEXT("30 秒内未选择将默认放弃并回车库。"), MX + 54, MY + 274, 9.5f, WithA(Cream, 0.42f), FontRegular);
			}

			// modal buttons
			{
				const FBox2D CB = SlotModalCancelRect(), OB = SlotModalOkRect();
				FString CancelLbl = TEXT("取消"), OkLbl = TEXT("确认");
				FLinearColor OkFill = Amber, OkTextCol = Ink;
				if (Modal == 1) { CancelLbl = TEXT("取消"); OkLbl = TEXT("创建公司"); }
				else if (Modal == 2) { CancelLbl = TEXT("取消"); OkLbl = TEXT("保存修改"); }
				else if (Modal == 3) { CancelLbl = TEXT("保留存档"); OkLbl = TEXT("确认删除"); OkFill = Bad; OkTextCol = Cream; }
				else if (Modal == 4) { CancelLbl = TEXT("取消"); OkLbl = TEXT("恢复此备份"); }
				else if (Modal == 5) { CancelLbl = TEXT("取消"); OkLbl = TEXT("确认另存"); }
				else if (Modal == 6) { CancelLbl = TEXT("放弃回车库"); OkLbl = TEXT("继续本趟"); OkFill = Teal; OkTextCol = Ink; }
				Box(L0 + 25, CB.Min.X, CB.Min.Y, CB.Max.X - CB.Min.X, CB.Max.Y - CB.Min.Y, 21.f, SR(255, 255, 255, 0.06f), SR(255, 255, 255, 0.18f), 1.f);
				Text(L0 + 26, CancelLbl, (CB.Min.X + CB.Max.X) * 0.5f, CB.Min.Y + 11.f, 12.5f, WithA(Cream, 0.84f), FontBold, 0.5f);
				Box(L0 + 25, OB.Min.X, OB.Min.Y, OB.Max.X - OB.Min.X, OB.Max.Y - OB.Min.Y, 21.f, OkFill, WithA(Cream, 0.45f), 1.f);
				Text(L0 + 26, OkLbl, (OB.Min.X + OB.Max.X) * 0.5f, OB.Min.Y + 11.f, 12.5f, OkTextCol, FontBold, 0.5f);
				Text(L0 + 25, TEXT("Enter 确认  ·  Esc 取消"), MX + 36, MY + 339, 9.f, WithA(Cream, 0.34f), FontRegular);
			}
		}
		return L0 + 70;
	}

	// =====================================================================================
	//  2) 「联运公司」6 tab 页 — 总览 / 车头 / 挂车 / 司机 / 财务 / 账本
	// =====================================================================================
	{
		const int32 Tab = FMath::Clamp(U.CompanyTab, 0, CompanyTabCount - 1);
		const int32 City = FMath::Clamp(U.CompanyCity, 0, 2);
		const FLinearColor BCol = BrandCol(GC.Brand);
		static const TCHAR* TabNames[6] = { TEXT("总览"), TEXT("车头"), TEXT("挂车"), TEXT("司机"), TEXT("财务"), TEXT("账本") };
		static const TCHAR* TabEn[6] = { TEXT("OVERVIEW"), TEXT("TRACTORS"), TEXT("TRAILERS"), TEXT("DRIVERS"), TEXT("FINANCE"), TEXT("LEDGER") };

		// ---- backdrop & masthead ----
		Box(L0, 0, 0, 1440, 900, 0.f, SR(4, 7, 12, 0.94f));
		Box(L0 + 1, 0, 0, 1440, 4, 0.f, WithA(Amber, 0.88f));
		Box(L0 + 1, 0, 4, 1440, 118, 0.f, SR(9, 13, 20, 0.86f));
		Box(L0 + 1, 0, 122, 1440, 1, 0.f, SR(255, 255, 255, 0.07f));
		Box(L0 + 2, 64, 40, 16, 16, 4.5f, Amber);
		Box(L0 + 3, 70, 46, 4, 4, 1.5f, Ink);
		Text(L0 + 2, FString::Printf(TEXT("C O M P A N Y   O P E R A T I O N S   ·   %s"), TabEn[Tab]), 92, 40, 9.f, WithA(Amber, 0.9f), FontBold);
		Text(L0 + 2, TEXT("联运公司"), 64, 56, 34.f, Cream, FontDisplay);
		Text(L0 + 2, FString::Printf(TEXT("“%s”  ·  %s  ·  Lv.%d %s"), *FitW(GC.CompanyName.IsEmpty() ? FString(TEXT("未命名公司")) : GC.CompanyName, 250.f, 13.f, FontBold), *BrandLabel(GC.Brand), GC.Level, ShanhaiCareer::LevelTitle(GC.Level)), 238, 72, 12.f, WithA(Cream, 0.58f), FontRegular);

		// right pills: clock / cash / back
		{
			Box(L0 + 2, 878, 40, 142, 38, 19.f, SR(255, 255, 255, 0.045f), SR(255, 255, 255, 0.12f), 1.f);
			Text(L0 + 3, TEXT("游 戏 时 钟"), 892, 46, 7.5f, WithA(Cream, 0.42f), FontBold);
			const int32 ClockMin = ShanhaiCompany::GameClockMinuteOfDay(GC);
			Text(L0 + 3, FString::Printf(TEXT("第 %d 天  %02d:%02d"), ShanhaiCompany::GameDayOf(GC.GameMinutes) + 1, ClockMin / 60, ClockMin % 60), 1008, 54, 11.5f, ShanhaiCompany::IsNight(GC) ? SR(150, 178, 236) : Gold, FontNumeric, 1.f);
			Box(L0 + 2, 1032, 40, 208, 38, 19.f, SR(255, 255, 255, 0.045f), WithA(Amber, 0.32f), 1.f);
			Text(L0 + 3, TEXT("营 运 资 金"), 1046, 46, 7.5f, WithA(Cream, 0.42f), FontBold);
			Text(L0 + 3, FString::Printf(TEXT("¥ %s"), *Money(GC.Money)), 1228, 50, 16.5f, Amber, FontNumeric, 1.f);
			const FBox2D BK = CoBackRect();
			Box(L0 + 2, BK.Min.X, BK.Min.Y, BK.Max.X - BK.Min.X, BK.Max.Y - BK.Min.Y, 19.f, SR(255, 255, 255, 0.05f), SR(255, 255, 255, 0.16f), 1.f);
			Text(L0 + 3, TEXT("Esc  返回"), (BK.Min.X + BK.Max.X) * 0.5f, BK.Min.Y + 11.f, 11.5f, WithA(Cream, 0.82f), FontBold, 0.5f);
		}

		// ---- 6 tabs ----
		for (int32 t = 0; t < CompanyTabCount; ++t)
		{
			const FBox2D R = CoTabRect(t);
			const bool bOn = (Tab == t);
			Box(L0 + 2, R.Min.X, R.Min.Y, R.Max.X - R.Min.X, R.Max.Y - R.Min.Y, 21.f,
				bOn ? Amber : SR(255, 255, 255, 0.045f),
				bOn ? WithA(Cream, 0.5f) : SR(255, 255, 255, 0.11f), 1.f);
			const float TW = Text(L0 + 3, TabNames[t], (R.Min.X + R.Max.X) * 0.5f, R.Min.Y + 11.f, 13.f, bOn ? Ink : WithA(Cream, 0.76f), FontBold, 0.5f);
			if (!bOn) Text(L0 + 3, FString::Printf(TEXT("%d"), t + 1), (R.Min.X + R.Max.X) * 0.5f + TW * 0.5f + 8.f, R.Min.Y + 14.f, 8.f, WithA(Cream, 0.30f), FontNumeric, 0.5f);
		}
		Text(L0 + 2, FString::Printf(TEXT("声望 %d · %s"), GC.Reputation, ShanhaiCareer::ReputationTierName(GC.Reputation)), 1376, 140, 9.5f, WithA(Cream, 0.42f), FontRegular, 1.f);

		// ---- left rail (company profile) ----
		{
			const float RX = CoRailX, RY = CoRailY, RW = CoRailW, RH = CoRailH;
			Box(L0 + 2, RX, RY, RW, RH, 20.f, SR(9, 13, 20, 0.95f), SR(255, 255, 255, 0.09f), 1.2f);
			Box(L0 + 3, RX, RY, RW, 3, 1.5f, BCol);
			Text(L0 + 3, TEXT("C O M P A N Y   P R O F I L E"), RX + 22, RY + 18, 8.5f, WithA(BCol, 0.92f), FontBold);
			{
				const FString CName = GC.CompanyName.IsEmpty() ? FString(TEXT("未命名公司")) : GC.CompanyName;
				const float NSize = FMath::Clamp(224.f / FMath::Max(4, CName.Len()), 15.f, 26.f);
				Text(L0 + 3, FitW(CName, 236.f, NSize, FontDisplay), RX + 22, RY + 36, NSize, Cream, FontDisplay);
			}
			Box(L0 + 3, RX + 22, RY + 82, 9, 9, 4.5f, BCol);
			Text(L0 + 3, FString::Printf(TEXT("%s  ·  Lv.%d %s"), *BrandLabel(GC.Brand), GC.Level, ShanhaiCareer::LevelTitle(GC.Level)), RX + 38, RY + 78, 10.f, WithA(Cream, 0.72f), FontRegular);
			Text(L0 + 3, FString::Printf(TEXT("Lv.%d"), GC.Level), RX + RW - 22, RY + 76, 12.f, BCol, FontNumeric, 1.f);
			{
				const float XpNeed = FMath::Max(1.f, GC.XPForNextLevel());
				Bar(L0 + 3, RX + 22, RY + 104, RW - 44, 5, GC.Level >= ShanhaiCareer::MaxLevel ? 1.f : GC.XP / XpNeed, BCol);
				Text(L0 + 3, GC.Level >= ShanhaiCareer::MaxLevel ? FString(TEXT("已满级 · MAX")) : FString::Printf(TEXT("XP %.0f / %.0f"), GC.XP, XpNeed), RX + RW - 22, RY + 114, 8.5f, WithA(Cream, 0.42f), FontRegular, 1.f);
			}
			Text(L0 + 3, TEXT("营 运 资 金"), RX + 22, RY + 138, 8.5f, WithA(Cream, 0.42f), FontBold);
			{
				const FString Mv = FString::Printf(TEXT("¥ %s"), *Money(GC.Money));
				const float MSz = FMath::Clamp(210.f / FMath::Max(4, Mv.Len()), 17.f, 26.f);
				Text(L0 + 3, Mv, RX + 22, RY + 152, MSz, Amber, FontNumeric);
			}
			Box(L0 + 3, RX + 22, RY + 200, RW - 44, 1, 0.f, SR(255, 255, 255, 0.08f));
			{
				auto KV = [&](float Y, const FString& K, const FString& V, const FLinearColor& VC, bool bNumeric = true)
				{
					Text(L0 + 3, K, RX + 22, Y, 9.5f, WithA(Cream, 0.42f), FontRegular);
					Text(L0 + 3, FitW(V, 150.f, 10.5f, bNumeric ? FontNumeric : FontBold), RX + RW - 22, Y - 1, 10.5f, VC, bNumeric ? FontNumeric : FontBold, 1.f);
				};
				KV(RY + 212, TEXT("贷款余额"), FString::Printf(TEXT("¥ %s"), *Money(GC.LoanBalance)), GC.LoanBalance > 0 ? WithA(Bad, 0.92f) : WithA(Cream, 0.52f));
				KV(RY + 236, TEXT("可用额度"), FString::Printf(TEXT("¥ %s"), *Money(ShanhaiCareer::AvailableCredit(GC))), WithA(Teal, 0.9f));
				KV(RY + 260, TEXT("信用评分"), FString::Printf(TEXT("%d · %s"), GC.CreditScore, ShanhaiCareer::CreditTierName(GC.CreditScore)), WithA(Cream, 0.8f), false);
				KV(RY + 284, TEXT("每趟利率"), FString::Printf(TEXT("%.1f%%"), ShanhaiCareer::LoanRate(GC) * 100.f), WithA(Gold, 0.9f));
			}
			Box(L0 + 3, RX + 22, RY + 310, RW - 44, 1, 0.f, SR(255, 255, 255, 0.08f));
			Text(L0 + 3, TEXT("车 队 与 团 队"), RX + 22, RY + 322, 8.5f, WithA(Cream, 0.42f), FontBold);
			{
				const int32 TSlots = ShanhaiCompany::TractorSlots(GC), TCount = ShanhaiCompany::TractorCount(GC);
				const int32 DSlots = ShanhaiCompany::DriverSlots(GC), DCount = ShanhaiCompany::HiredDriverCount(GC);
				Text(L0 + 3, TEXT("车头位"), RX + 22, RY + 344, 9.5f, WithA(Cream, 0.5f), FontRegular);
				Text(L0 + 4, FString::Printf(TEXT("%d / %d"), TCount, TSlots), RX + RW - 22, RY + 342, 11.f, TCount >= TSlots && TSlots > 0 ? Amber : Cream, FontNumeric, 1.f);
				Bar(L0 + 3, RX + 22, RY + 362, RW - 44, 4, TSlots > 0 ? (float)TCount / TSlots : 0.f, Amber);
				Text(L0 + 3, TEXT("司机位"), RX + 22, RY + 376, 9.5f, WithA(Cream, 0.5f), FontRegular);
				Text(L0 + 4, FString::Printf(TEXT("%d / %d"), DCount, DSlots), RX + RW - 22, RY + 374, 11.f, DCount >= DSlots && DSlots > 0 ? Amber : Cream, FontNumeric, 1.f);
				Bar(L0 + 3, RX + 22, RY + 394, RW - 44, 4, DSlots > 0 ? (float)DCount / DSlots : 0.f, Teal);
				int32 InTransit = 0;
				for (const FDriverState& D : GC.DriverStates) { if (D.bHired && !D.OrderId.IsEmpty()) InTransit++; }
				Text(L0 + 3, FString::Printf(TEXT("挂车  %d 辆    ·    在途司机  %d 人"), GC.TrailerUnits.Num(), InTransit), RX + 22, RY + 410, 10.f, WithA(Cream, 0.66f), FontRegular);
			}
			Box(L0 + 3, RX + 22, RY + 434, RW - 44, 1, 0.f, SR(255, 255, 255, 0.08f));
			{
				const int32 TIdx = ShanhaiCompany::CurrentTrailerType(GC);
				const FShanhaiTrailerDef* TDef = TIdx >= 0 ? ShanhaiCompany::FindTrailerDef(ShanhaiCompany::TrailerTypeId(TIdx)) : nullptr;
				Text(L0 + 3, TEXT("当 前 挂 车"), RX + 22, RY + 446, 8.5f, WithA(Cream, 0.42f), FontBold);
				Text(L0 + 3, TDef ? FString::Printf(TEXT("%s  ·  可拉：%s"), *TDef->Name, *ShanhaiCompany::TrailerTypeMaskLabel(1 << TIdx)) : FString(TEXT("未挂挂车 · 仅可接通用货源")), RX + 22, RY + 462, 10.5f, TDef ? WithA(Teal, 0.9f) : WithA(Cream, 0.48f), FontBold);
				Text(L0 + 3, FString::Printf(TEXT("有效载重 %.1f t  ·  游戏时长 %s"), ShanhaiCompany::EffectiveLoadT(GC), *ShanhaiCompany::PlayTimeLabel(GC)), RX + 22, RY + 484, 9.5f, WithA(Cream, 0.46f), FontRegular);
			}
			Box(L0 + 3, RX + 22, RY + 512, RW - 44, 1, 0.f, SR(255, 255, 255, 0.08f));
			{
				const int32 Day = ShanhaiCompany::GameDayOf(GC.GameMinutes) + 1;
				Text(L0 + 3, FString::Printf(TEXT("第 %d 天  ·  %s  ·  %s"), Day, *ShanhaiCompany::GameDateLabel(GC), ShanhaiCompany::IsNight(GC) ? TEXT("夜间") : TEXT("白昼")), RX + 22, RY + 524, 10.f, WithA(Cream, 0.62f), FontRegular);
				Text(L0 + 3, FString::Printf(TEXT("天气种子 %d  ·  市场刷新 #%d"), GC.WeatherSeed, GC.MarketRefresh), RX + 22, RY + 544, 9.f, WithA(Cream, 0.34f), FontRegular);
			}
			Box(L0 + 3, RX + 22, RY + 584, RW - 44, 1, 0.f, SR(255, 255, 255, 0.07f));
			Text(L0 + 3, TEXT("S H A N H A I   L O G I S T I C S"), RX + 22, RY + 598, 7.5f, WithA(BCol, 0.7f), FontBold);
			Text(L0 + 3, TEXT("每一趟，都算数。"), RX + 22, RY + 614, 13.f, WithA(Cream, 0.72f), FontDisplay);
			Text(L0 + 3, TEXT("自动保存 · 退出前请保存进度"), RX + 22, RY + 642, 8.5f, WithA(Cream, 0.32f), FontRegular);
		}

		// ============================== TAB 0 · 总览 ==============================
		if (Tab == CompanyTabOverview)
		{
			const TArray<FCompanyAction> Acts = BuildCompanyActions(GC, Tab, City, 0);
			const int32 TodayNetVal = TodayNet(GC);
			const int32 AssetVal = FleetAssetValue(GC);
			int32 FleetVal = AssetVal - GC.Money;
			int32 InTransit = 0, Idle = 0, NoTractor = 0, Paused = 0;
			for (const FDriverState& D : GC.DriverStates)
			{
				if (!D.bHired) continue;
				if (!D.OrderId.IsEmpty()) InTransit++;
				else if (!ShanhaiCompany::DriverCanDrive(GC, D)) NoTractor++;
				else if (!D.bAcceptOrders) Paused++;
				else Idle++;
			}
			int32 OrderIntransit = 0;
			for (const FCompanyOrder& O : GC.CompanyOrders) { if (O.Status == 1) OrderIntransit++; }

			// stat cards
			{
				struct FStat { FString Lbl; FString Val; FLinearColor ValCol; FString Sub; FLinearColor SubCol; FLinearColor Accent; };
				const FStat Stats[4] = {
					{ TEXT("总 资 产"), FString::Printf(TEXT("¥ %s"), *Money(AssetVal)), Amber, FString::Printf(TEXT("现金 ¥%s  ·  车队残值 ¥%s"), *Money(GC.Money), *Money(FleetVal)), WithA(Cream, 0.46f), Amber },
					{ TEXT("今 日 净 额"), FString::Printf(TEXT("%s¥%s"), TodayNetVal >= 0 ? TEXT("+") : TEXT("-"), *Money(FMath::Abs(TodayNetVal))), TodayNetVal >= 0 ? Good : Bad, [&]() { int32 I = 0, E = 0; TodayNet(GC, &I, &E); return FString::Printf(TEXT("收入 ¥%s  ·  支出 ¥%s"), *Money(I), *Money(E)); }(), WithA(Cream, 0.46f), TodayNetVal >= 0 ? Good : Bad },
					{ TEXT("在 途 司 机"), FString::Printf(TEXT("%d 人"), InTransit), Teal, FString::Printf(TEXT("待命 %d  ·  缺车头 %d  ·  暂停 %d"), Idle, NoTractor, Paused), WithA(Cream, 0.46f), Teal },
					{ TEXT("承 运 单 池"), FString::Printf(TEXT("%d 条可用"), ShanhaiCompany::AvailableOrderCount(GC)), Gold, FString::Printf(TEXT("在途 %d  ·  玩家可接单（总览下方）"), OrderIntransit), WithA(Cream, 0.46f), Gold }
				};
				for (int32 i = 0; i < 4; ++i)
				{
					const float X = 364.f + i * 256.f, W = 244.f;
					Box(L0 + 2, X, 184.f, W, 108.f, 16.f, SR(12, 16, 24, 0.94f), SR(255, 255, 255, 0.085f), 1.f);
					Box(L0 + 3, X, 184.f, 4.f, 108.f, 2.f, WithA(Stats[i].Accent, 0.85f));
					Text(L0 + 3, Stats[i].Lbl, X + 20, 198, 8.5f, WithA(Cream, 0.42f), FontBold);
					Text(L0 + 3, FitW(Stats[i].Val, W - 36.f, 25.f, FontNumeric), X + 20, 214, 25.f, Stats[i].ValCol, FontNumeric);
					Text(L0 + 3, FitW(Stats[i].Sub, W - 36.f, 9.f, FontRegular), X + 20, 266, 9.f, Stats[i].SubCol, FontRegular);
				}
			}

			// quick entries
			static const TCHAR* QuickSubs[4] = { TEXT("名称 / 品牌色"), TEXT("写入当前存档槽"), TEXT("接单与自有挂车"), TEXT("地标 / 成就") };
			for (int32 i = 0; i < 4 && Acts.IsValidIndex(i); ++i)
			{
				const FBox2D R = CoQuickActionRect(i);
				Box(L0 + 2, R.Min.X, R.Min.Y, R.Max.X - R.Min.X, R.Max.Y - R.Min.Y, 12.f, SR(255, 255, 255, 0.055f), i == 2 ? WithA(Amber, 0.5f) : SR(255, 255, 255, 0.15f), 1.f);
				Text(L0 + 3, Acts[i].Label, R.Min.X + 16, R.Min.Y + 7, 11.5f, Cream, FontBold);
				Text(L0 + 3, QuickSubs[i], R.Min.X + 16, R.Min.Y + 23, 8.f, WithA(Cream, 0.42f), FontRegular);
				Text(L0 + 3, TEXT("→"), R.Max.X - 16, R.Min.Y + 12, 12.f, i == 2 ? Amber : WithA(Cream, 0.42f), FontBold, 1.f);
			}
			Text(L0 + 2, TEXT("自动保存：接单 / 结算 / 购车 / 派车 / 退出菜单"), 1376, 314, 9.f, WithA(Cream, 0.38f), FontRegular, 1.f);
			Text(L0 + 2, TEXT("Enter 执行主操作  ·  Tab 切换页签  ·  Esc 返回世界"), 1376, 332, 9.f, WithA(Cream, 0.38f), FontRegular, 1.f);

			// ---- left: today's ledger ----
			{
				const float RX = 364.f, RY = 362.f, RW = 496.f, RH = 490.f;
				Box(L0 + 2, RX, RY, RW, RH, 18.f, SR(11, 15, 22, 0.94f), SR(255, 255, 255, 0.085f), 1.f);
				Text(L0 + 3, TEXT("今日账本"), RX + 20, RY + 16, 13.5f, Cream, FontBold);
				Text(L0 + 3, FString::Printf(TEXT("净额 %s¥%s"), TodayNetVal >= 0 ? TEXT("+") : TEXT("-"), *Money(FMath::Abs(TodayNetVal))), RX + RW - 20, RY + 19, 10.5f, TodayNetVal >= 0 ? Good : Bad, FontNumeric, 1.f);
				Box(L0 + 3, RX + 20, RY + 44, RW - 40, 1, 0.f, SR(255, 255, 255, 0.07f));
				TArray<const FLedgerEntry*> Today;
				const int32 TodayKey = ShanhaiCompany::GameDateKey(GC);
				for (int32 i = GC.Ledger.Num() - 1; i >= 0; --i) { if (GC.Ledger[i].DateKey == TodayKey) { Today.Add(&GC.Ledger[i]); if (Today.Num() >= 6) break; } }
				if (Today.Num() == 0)
				{
					Text(L0 + 3, TEXT("今日暂无账目"), RX + RW * 0.5f, RY + 164, 15.f, WithA(Cream, 0.55f), FontBold, 0.5f);
					Text(L0 + 3, TEXT("接单交付、司机出车或买卖车辆后，会自动记入账本。"), RX + RW * 0.5f, RY + 196, 9.5f, WithA(Cream, 0.36f), FontRegular, 0.5f);
				}
				for (int32 k = 0; k < Today.Num(); ++k)
				{
					const FLedgerEntry& E = *Today[k];
					const float EY = RY + 54.f + k * 64.f;
					Box(L0 + 3, RX + 16, EY, RW - 32, 56, 11.f, SR(255, 255, 255, 0.03f), SR(255, 255, 255, 0.055f), 1.f);
					Box(L0 + 4, RX + 16, EY + 14, 3.f, 28, 1.5f, E.Amount >= 0 ? WithA(Good, 0.8f) : WithA(Bad, 0.8f));
					Text(L0 + 4, FitW(E.Title, RW - 190.f, 10.5f, FontBold), RX + 30, EY + 9, 10.5f, WithA(Cream, 0.86f), FontBold);
					Text(L0 + 4, FString::Printf(TEXT("%s  ·  %s  ·  余额 ¥%s"), *LedgerTimeLabel(E.GameMin), *E.Category, *Money(E.BalanceAfter)), RX + 30, EY + 30, 8.5f, WithA(Cream, 0.40f), FontRegular);
					Text(L0 + 4, FString::Printf(TEXT("%s¥%s"), E.Amount >= 0 ? TEXT("+") : TEXT("-"), *Money(FMath::Abs(E.Amount))), RX + RW - 28, EY + 17, 13.5f, E.Amount >= 0 ? Good : Bad, FontNumeric, 1.f);
				}
				const FBox2D LM = CoLedgerMoreRect();
				Box(L0 + 3, LM.Min.X, LM.Min.Y, LM.Max.X - LM.Min.X, LM.Max.Y - LM.Min.Y, 14.f, SR(255, 255, 255, 0.045f), SR(255, 255, 255, 0.14f), 1.f);
				Text(L0 + 4, TEXT("查看全部账本  →"), (LM.Min.X + LM.Max.X) * 0.5f, LM.Min.Y + 8, 9.5f, WithA(Amber, 0.92f), FontBold, 0.5f);
				Text(L0 + 3, FString::Printf(TEXT("今日 %d 笔  ·  账本共 %d 条"), Today.Num(), GC.Ledger.Num()), RX + 20, 842, 8.5f, WithA(Cream, 0.32f), FontRegular);
			}

			// ---- right top: drivers / team ----
			{
				const float RX = 876.f, RY = 362.f, RW = 500.f, RH = 226.f;
				Box(L0 + 2, RX, RY, RW, RH, 18.f, SR(11, 15, 22, 0.94f), SR(255, 255, 255, 0.085f), 1.f);
				Text(L0 + 3, TEXT("在途司机与团队"), RX + 20, RY + 16, 13.5f, Cream, FontBold);
				Text(L0 + 3, FString::Printf(TEXT("在途 %d  ·  待命 %d  ·  缺车头 %d"), InTransit, Idle, NoTractor), RX + RW - 20, RY + 19, 9.5f, InTransit > 0 ? WithA(Teal, 0.9f) : WithA(Cream, 0.42f), FontRegular, 1.f);
				Box(L0 + 3, RX + 20, RY + 44, RW - 40, 1, 0.f, SR(255, 255, 255, 0.07f));
				const TArray<const FDriverState*> Transit = DriversInTransit(GC, 3);
				if (Transit.Num() == 0)
				{
					Text(L0 + 3, TEXT("暂无在途司机"), RX + RW * 0.5f, RY + 78, 13.5f, WithA(Cream, 0.52f), FontBold, 0.5f);
					Text(L0 + 3, TEXT("去「司机」页为已雇司机绑定车头并点「立即派车」；"), RX + RW * 0.5f, RY + 106, 9.5f, WithA(Cream, 0.36f), FontRegular, 0.5f);
					Text(L0 + 3, TEXT("司机按游戏时钟自动出车，到达后自动接下一单。"), RX + RW * 0.5f, RY + 124, 9.5f, WithA(Cream, 0.36f), FontRegular, 0.5f);
				}
				for (int32 k = 0; k < Transit.Num(); ++k)
				{
					const FDriverState& D = *Transit[k];
					const ShanhaiCareer::FShanhaiDriverDef* Def = ShanhaiCareer::FindDriver(D.Id);
					const float EY = RY + 54.f + k * 54.f;
					Box(L0 + 3, RX + 16, EY, RW - 32, 46, 11.f, SR(255, 255, 255, 0.03f), SR(255, 255, 255, 0.06f), 1.f);
					Text(L0 + 4, FitW(FString::Printf(TEXT("%s  ·  %s → %s"), Def ? *Def->Name : *D.Id, *D.Origin, *D.Dest), 430.f, 11.f, FontBold), RX + 30, EY + 7, 11.f, Cream, FontBold);
					const int64 Rem = FMath::Max<int64>(0, D.ArriveMin - GC.GameMinutes);
					FString TripMoney = TEXT("运费结算中");
					if (const FCompanyOrder* OO = ShanhaiCompany::FindOrder(GC, D.OrderId))
					{
						TripMoney = FString::Printf(TEXT("预计运费 ¥%s · 工资 ¥%s"), *Money(ShanhaiCompany::DriverEffectiveFreight(D, *OO)), *Money(ShanhaiCompany::DriverWageFor(D, OO->DistanceKm)));
					}
					Text(L0 + 4, FitW(FString::Printf(TEXT("%s  ·  ETA %s  ·  剩余 %lld 分  ·  %s"), *D.CargoName, *LedgerTimeLabel(D.ArriveMin), Rem, *TripMoney), 438.f, 8.5f, FontRegular), RX + 30, EY + 26, 8.5f, WithA(Cream, 0.46f), FontRegular);
					Text(L0 + 4, TEXT("在途"), RX + RW - 26, EY + 15, 9.5f, Teal, FontBold, 1.f);
				}
				if (Transit.Num() > 0 && Transit.Num() < 3) Text(L0 + 3, TEXT("司机每趟净利 = 运费 − 工资；到达后自动记入账本与账本净额。"), RX + 20, RY + 206, 8.5f, WithA(Cream, 0.32f), FontRegular);
			}

			// ---- right bottom: company order pool ----
			{
				const float RX = 876.f, RY = 604.f, RW = 500.f, RH = 248.f;
				Box(L0 + 2, RX, RY, RW, RH, 18.f, SR(11, 15, 22, 0.94f), SR(255, 255, 255, 0.085f), 1.f);
				Text(L0 + 3, TEXT("公司承运单池"), RX + 20, RY + 14, 13.5f, Cream, FontBold);
				Text(L0 + 3, FString::Printf(TEXT("可用 %d 条  ·  玩家可直接接单"), ShanhaiCompany::AvailableOrderCount(GC)), RX + RW - 20, RY + 17, 9.5f, WithA(Gold, 0.9f), FontRegular, 1.f);
				const TArray<const FCompanyOrder*> OO = OverviewCompanyOrders(GC);
				if (OO.Num() == 0)
				{
					Text(L0 + 3, TEXT("当前没有可接的公司订单"), RX + RW * 0.5f, RY + 92, 12.f, WithA(Cream, 0.46f), FontBold, 0.5f);
					Text(L0 + 3, TEXT("司机出车或时钟推进后会自动补位。"), RX + RW * 0.5f, RY + 118, 9.f, WithA(Cream, 0.34f), FontRegular, 0.5f);
				}
				for (int32 k = 0; k < 3; ++k)
				{
					const FBox2D RR = CoOrderRowRect(k);
					const bool bHas = OO.IsValidIndex(k);
					Box(L0 + 3, RR.Min.X, RR.Min.Y, RR.Max.X - RR.Min.X, RR.Max.Y - RR.Min.Y, 11.f, bHas ? SR(255, 255, 255, 0.035f) : SR(255, 255, 255, 0.015f), bHas ? SR(255, 255, 255, 0.075f) : SR(255, 255, 255, 0.04f), 1.f);
					const FBox2D AB = CoOrderAcceptRect(k);
					const bool bEn = Acts.IsValidIndex(4 + k) && Acts[4 + k].bEnabled;
					if (bHas)
					{
						const FCompanyOrder& O = *OO[k];
						const FString MaskTxt = O.TrailerMask ? FString::Printf(TEXT("需 %s挂车"), *ShanhaiCompany::TrailerTypeMaskLabel(O.TrailerMask)) : FString(TEXT("通用货源"));
						Text(L0 + 4, FitW(O.Title, 240.f, 10.5f, FontBold), RR.Min.X + 14, RR.Min.Y + 7, 10.5f, Cream, FontBold);
						Text(L0 + 4, FitW(FString::Printf(TEXT("%s → %s  ·  %s  ·  %s"), *CityLabel(O.FromCity), *CityLabel(O.ToCity), *O.CargoName, *MaskTxt), 252.f, 8.5f, FontRegular), RR.Min.X + 14, RR.Min.Y + 28, 8.5f, WithA(Cream, 0.44f), FontRegular);
						Text(L0 + 4, FString::Printf(TEXT("¥%s"), *Money(O.Freight)), AB.Min.X - 12, RR.Min.Y + 16, 12.f, Amber, FontNumeric, 1.f);
					}
					Box(L0 + 4, AB.Min.X, AB.Min.Y, AB.Max.X - AB.Min.X, AB.Max.Y - AB.Min.Y, 17.f, bEn ? Amber : SR(255, 255, 255, 0.035f), bEn ? WithA(Cream, 0.45f) : SR(255, 255, 255, 0.08f), 1.f);
					Text(L0 + 5, TEXT("接单"), (AB.Min.X + AB.Max.X) * 0.5f, AB.Min.Y + 8, 10.f, bEn ? Ink : WithA(Cream, 0.28f), FontBold, 0.5f);
				}
				Text(L0 + 3, TEXT("每日/特色合同仍为玩家专属；司机不与玩家抢单。"), RX + 20, RY + 228, 8.5f, WithA(Cream, 0.30f), FontRegular);
			}
		}

		// ============================== TAB 1 · 车头 ==============================
		else if (Tab == CompanyTabTractors)
		{
			const TArray<FCompanyRow> Rows = BuildCompanyRows(GC, Tab, City);
			const int32 Total = Rows.Num();
			const int32 SelRow = Total > 0 ? FMath::Clamp(U.CompanyRow, 0, Total - 1) : 0;
			const int32 Scroll = FMath::Clamp(U.CompanyScroll, 0, FMath::Max(0, Total - 7));
			const TArray<FCompanyAction> Acts = BuildCompanyActions(GC, Tab, City, SelRow);
			const int32 TSlots = ShanhaiCompany::TractorSlots(GC), TCount = ShanhaiCompany::TractorCount(GC);

			// list header
			Text(L0 + 2, TEXT("自有车头"), 364, 192, 13.5f, Cream, FontBold);
			Text(L0 + 3, FString::Printf(TEXT("%d 辆  ·  车位 %d / %d"), TCount, TCount, TSlots), 440, 194, 10.f, WithA(Cream, 0.46f), FontRegular);
			Box(L0 + 2, 812, 192, 26, 26, 8.f, SR(255, 255, 255, 0.04f), SR(255, 255, 255, 0.12f), 1.f);
			Text(L0 + 3, TEXT("▲"), 825, 196, 9.f, Scroll > 0 ? WithA(Cream, 0.72f) : WithA(Cream, 0.24f), FontBold, 0.5f);
			Box(L0 + 2, 846, 192, 26, 26, 8.f, SR(255, 255, 255, 0.04f), SR(255, 255, 255, 0.12f), 1.f);
			Text(L0 + 3, TEXT("▼"), 859, 196, 9.f, Scroll < Total - 7 ? WithA(Cream, 0.72f) : WithA(Cream, 0.24f), FontBold, 0.5f);

			if (Total == 0)
			{
				Box(L0 + 2, 364, 232, 508, 112, 16.f, SR(255, 255, 255, 0.028f), SR(255, 255, 255, 0.08f), 1.f);
				Text(L0 + 3, TEXT("尚无自有车头"), 618, 262, 14.f, WithA(Cream, 0.6f), FontBold, 0.5f);
				Text(L0 + 3, TEXT("在右侧选城市，购入你的第一辆牵引车头。"), 618, 294, 9.5f, WithA(Cream, 0.38f), FontRegular, 0.5f);
			}
			for (int32 r = 0; r < 7; ++r)
			{
				const int32 i = Scroll + r;
				if (i >= Total) break;
				const FCompanyRow& Rw = Rows[i];
				const FBox2D RR = CoRowRect(Tab, r);
				const float X = RR.Min.X, Y = RR.Min.Y, W = RR.Max.X - RR.Min.X;
				const bool bSel = (i == SelRow);
				Box(L0 + 2, X, Y, W, RR.Max.Y - RR.Min.Y, 14.f, bSel ? SR(33, 27, 18, 0.96f) : SR(13, 17, 25, 0.90f), bSel ? WithA(Amber, 0.85f) : SR(255, 255, 255, 0.075f), bSel ? 1.8f : 1.f);
				if (bSel) Box(L0 + 3, X, Y + 14, 4, RR.Max.Y - RR.Min.Y - 28, 2.f, Amber);
				Text(L0 + 4, FitW(Rw.Title, W - 190.f, 14.5f, FontBold), X + 20, Y + 10, 14.5f, Cream, FontBold);
				DrawTag(L0 + 4, X + W - 16, Y + 12, Rw.Tag, Rw.bGood ? Good : (Rw.bWarn ? Bad : (Rw.Tag == TEXT("空闲") ? Teal : Gold)), Rw.bGood);
				Text(L0 + 4, FitW(Rw.Sub, W - 170.f, 9.5f, FontRegular), X + 20, Y + 36, 9.5f, WithA(Cream, 0.56f), FontRegular);
				Text(L0 + 4, Rw.Right, X + W - 18, Y + 52, 11.f, WithA(Amber, 0.9f), FontNumeric, 1.f);
			}
			Text(L0 + 2, FString::Printf(TEXT("显示 %d–%d / 共 %d 辆  ·  W / S 选择  ·  Enter 设为主车"), Total == 0 ? 0 : Scroll + 1, FMath::Min(Total, Scroll + 7), Total), 364, 822, 9.f, WithA(Cream, 0.34f), FontRegular);

			// right: city pills
			Text(L0 + 2, TEXT("购车 / 调拨城市"), 888, 195, 9.f, WithA(Cream, 0.44f), FontBold);
			for (int32 c = 0; c < 3; ++c)
			{
				const FBox2D CR = CoCityRect(c);
				const bool bOn = City == c;
				const int32 GLv = ShanhaiCareer::GarageLevel(GC, c == 0 ? TEXT("chongqing") : (c == 1 ? TEXT("xian") : TEXT("chengdu")));
				const FString CL = GLv > 0 ? FString::Printf(TEXT("%s  Lv.%d"), c == 0 ? TEXT("重庆") : (c == 1 ? TEXT("西安") : TEXT("成都")), GLv) : FString::Printf(TEXT("%s  未开业"), c == 0 ? TEXT("重庆") : (c == 1 ? TEXT("西安") : TEXT("成都")));
				Box(L0 + 2, CR.Min.X, CR.Min.Y, 108, 32, 16.f, bOn ? Amber : SR(255, 255, 255, 0.045f), bOn ? WithA(Cream, 0.5f) : SR(255, 255, 255, 0.14f), 1.f);
				Text(L0 + 3, CL, CR.Min.X + 54, CR.Min.Y + 9, 9.5f, bOn ? Ink : (GLv > 0 ? WithA(Cream, 0.76f) : WithA(Cream, 0.34f)), FontBold, 0.5f);
			}

			// selected tractor detail
			{
				Box(L0 + 2, 888, 232, 488, 186, 16.f, SR(11, 15, 22, 0.94f), SR(255, 255, 255, 0.085f), 1.f);
				const FTractorUnit* Unit = GC.TractorUnits.IsValidIndex(SelRow) ? &GC.TractorUnits[SelRow] : nullptr;
				if (Unit)
				{
					const ShanhaiCareer::FShanhaiTruckDef* M = ShanhaiCareer::FindTruck(Unit->ModelId);
					const FString FullName = M ? M->Name : Unit->ModelId;
					const int32 Sep = FullName.Find(TEXT(" · "));
					const FString ShortName = Sep > 0 ? FullName.Left(Sep) : FullName;
					Box(L0 + 3, 906, 250, 4, 36, 2.f, Unit->bPlayer ? Amber : BCol);
					Text(L0 + 3, FitW(FString::Printf(TEXT("%s  ·  %s"), *Unit->Plate, *ShortName), 290.f, 19.f, FontDisplay), 920, 248, 19.f, Cream, FontDisplay);
					DrawTag(L0 + 4, 1358, 252, Unit->bPlayer ? FString(TEXT("当前座驾")) : (!Unit->DriverId.IsEmpty() ? FString(TEXT("已配司机")) : FString(TEXT("空闲"))), Unit->bPlayer ? Amber : (!Unit->DriverId.IsEmpty() ? Teal : WithA(Cream, 0.6f)), Unit->bPlayer);
					FString Drv = TEXT("未绑定");
					if (!Unit->DriverId.IsEmpty()) { if (const ShanhaiCareer::FShanhaiDriverDef* DD = ShanhaiCareer::FindDriver(Unit->DriverId)) Drv = DD->Name; }
					const FString Info[3] = {
						FString::Printf(TEXT("%s  ·  归属 %s  ·  车况 %d%%  ·  里程 %.0f km"), *FullName, *CityLabel(Unit->CityId), Unit->Condition, Unit->OdometerKm),
						FString::Printf(TEXT("载重 %.0f t   ·   极速 ×%.2f   ·   油耗 ×%.2f   ·   购入价 ¥%s"), M ? M->LoadT : 0.f, M ? M->SpeedFactor : 1.f, M ? M->FuelFactor : 1.f, *Money(Unit->BoughtPrice)),
						FString::Printf(TEXT("绑定司机  %s   ·   二手残值  ¥%s"), *Drv, *Money(ShanhaiCompany::TractorResaleValue(*Unit)))
					};
					for (int32 k = 0; k < 3; ++k) Text(L0 + 3, FitW(Info[k], 448.f, 9.8f, FontRegular), 920, 296 + k * 24, 9.8f, WithA(Cream, k == 2 ? 0.66f : 0.56f), k == 2 ? FontBold : FontRegular);
					Text(L0 + 3, TEXT("每名司机必须绑定 1 辆车头；玩家当前座驾不可指派、不可卖出。"), 920, 378, 8.5f, WithA(Cream, 0.32f), FontRegular);
				}
				else
				{
					Text(L0 + 3, TEXT("尚未选中车头"), 920, 268, 17.f, WithA(Cream, 0.5f), FontBold);
					Text(L0 + 3, TEXT("从左侧选择查看详情；或在下方直接购入一辆新牵引车头。"), 920, 304, 9.8f, WithA(Cream, 0.40f), FontRegular);
					Text(L0 + 3, TEXT("车头决定动力 / 极速 / 油耗 / 等级门槛；挂车决定可拉货类与附加载重。"), 920, 332, 9.f, WithA(Cream, 0.30f), FontRegular);
				}
			}
			// actions 0..2
			for (int32 i = 0; i < 3; ++i) { if (Acts.IsValidIndex(i)) DrawActionBtn(L0 + 2, CoTractorActionRect(i), Acts[i], false, i == 2, 10.5f); }

			// purchase rows
			Text(L0 + 2, FString::Printf(TEXT("购买车头  ·  %s"), *CityLabel(City == 0 ? TEXT("chongqing") : (City == 1 ? TEXT("xian") : TEXT("chengdu")))), 888, 486, 10.5f, WithA(Amber, 0.92f), FontBold);
			{
				const int32 GLv = ShanhaiCareer::GarageLevel(GC, City == 0 ? TEXT("chongqing") : (City == 1 ? TEXT("xian") : TEXT("chengdu")));
				const FString Room = GLv > 0 ? FString::Printf(TEXT("该城车位 %d / %d"), ShanhaiCompany::TractorCountInCity(GC, City == 0 ? TEXT("chongqing") : (City == 1 ? TEXT("xian") : TEXT("chengdu"))), GLv) : FString(TEXT("该城车库未开业"));
				Text(L0 + 2, Room, 1376, 488, 9.f, WithA(Cream, 0.42f), FontRegular, 1.f);
			}
			for (int32 k = 0; k < 4; ++k)
			{
				const FBox2D BR = CoTractorBuyRowRect(k);
				const bool bHas = Acts.IsValidIndex(3 + k);
				const FCompanyAction& A = Acts[3 + k];
				Box(L0 + 2, BR.Min.X, BR.Min.Y, BR.Max.X - BR.Min.X, BR.Max.Y - BR.Min.Y, 12.f, SR(255, 255, 255, 0.035f), SR(255, 255, 255, 0.07f), 1.f);
				const FString MName = bHas && A.Sub.Contains(TEXT(" · ")) ? A.Sub.Left(A.Sub.Find(TEXT(" · "))) : FString(TEXT("车头"));
				Text(L0 + 3, MName, 900, BR.Min.Y + 7, 12.f, WithA(Cream, 0.9f), FontBold);
				Text(L0 + 3, bHas ? FitW(A.Sub.Mid(A.Sub.Find(TEXT(" · ")) + 3), 300.f, 8.5f, FontRegular) : FString(), 900, BR.Min.Y + 28, 8.5f, WithA(Cream, 0.44f), FontRegular);
				if (bHas) DrawActionBtn(L0 + 2, CoTractorActionRect(3 + k), A, false, false, 10.f);
			}

			// tech upgrades
			Text(L0 + 2, TEXT("公司技术升级  ·  旧三项升级统一迁入"), 888, 754, 10.5f, WithA(Amber, 0.92f), FontBold);
			Text(L0 + 2, TEXT("最高 Lv.3 · 公司统一生效"), 1376, 756, 8.5f, WithA(Cream, 0.38f), FontRegular, 1.f);
			for (int32 k = 0; k < 3; ++k)
			{
				if (Acts.IsValidIndex(7 + k))
				{
					DrawActionBtn(L0 + 2, CoTractorActionRect(7 + k), Acts[7 + k], false, false, 9.5f);
					Text(L0 + 2, FitW(Acts[7 + k].Sub, 156.f, 8.f, FontRegular), 888 + k * 164 + 78, 822, 8.f, WithA(Cream, 0.38f), FontRegular, 0.5f);
				}
			}
			Text(L0 + 2, TEXT("A / D 或点击选城市  ·  W / S 选车头  ·  Enter 设为主车  ·  Tab 切页签  ·  Esc 返回"), 364, 836, 9.f, WithA(Cream, 0.34f), FontRegular);
		}

		// ============================== TAB 2 · 挂车 ==============================
		else if (Tab == CompanyTabTrailers)
		{
			const TArray<FCompanyRow> Rows = BuildCompanyRows(GC, Tab, City);
			const int32 Total = Rows.Num();
			const int32 SelRow = Total > 0 ? FMath::Clamp(U.CompanyRow, 0, Total - 1) : 0;
			const int32 Scroll = FMath::Clamp(U.CompanyScroll, 0, FMath::Max(0, Total - 7));
			const TArray<FCompanyAction> Acts = BuildCompanyActions(GC, Tab, City, SelRow);
			auto TrailerCargoText = [&](int32 TypeIdx) -> FString
			{
				TArray<FString> NewOnes;
				int32 OldCount = 0;
				for (int32 c = 0; c < ShanhaiCareer::CargoClasses().Num(); ++c)
				{
					const int32 M = ShanhaiCompany::CargoTrailerMask((EShanhaiCargoType)c);
					if (M == 0 || !(M & (1 << TypeIdx))) continue;
					if (c >= 12) NewOnes.Add(ShanhaiCareer::CargoClasses()[c].Name);
					else OldCount++;
				}
				FString Out = FString::Join(NewOnes, TEXT(" / "));
				if (OldCount > 0) Out += FString::Printf(TEXT("%s旧 %d 类"), Out.IsEmpty() ? TEXT("") : TEXT("  +  "), OldCount);
				return Out.IsEmpty() ? FString(TEXT("通用货源")) : Out;
			};

			Text(L0 + 2, TEXT("自有挂车"), 364, 192, 13.5f, Cream, FontBold);
			int32 BoxN = 0, ReeN = 0, FlatN = 0;
			for (const FTrailerUnit& Tr : GC.TrailerUnits) { if (Tr.TypeId == TEXT("box")) BoxN++; else if (Tr.TypeId == TEXT("reefer")) ReeN++; else FlatN++; }
			Text(L0 + 3, FString::Printf(TEXT("%d 辆  ·  厢式 %d / 冷藏 %d / 平板 %d"), Total, BoxN, ReeN, FlatN), 440, 194, 10.f, WithA(Cream, 0.46f), FontRegular);
			Box(L0 + 2, 812, 192, 26, 26, 8.f, SR(255, 255, 255, 0.04f), SR(255, 255, 255, 0.12f), 1.f);
			Text(L0 + 3, TEXT("▲"), 825, 196, 9.f, Scroll > 0 ? WithA(Cream, 0.72f) : WithA(Cream, 0.24f), FontBold, 0.5f);
			Box(L0 + 2, 846, 192, 26, 26, 8.f, SR(255, 255, 255, 0.04f), SR(255, 255, 255, 0.12f), 1.f);
			Text(L0 + 3, TEXT("▼"), 859, 196, 9.f, Scroll < Total - 7 ? WithA(Cream, 0.72f) : WithA(Cream, 0.24f), FontBold, 0.5f);

			if (Total == 0)
			{
				Box(L0 + 2, 364, 232, 508, 112, 16.f, SR(255, 255, 255, 0.028f), SR(255, 255, 255, 0.08f), 1.f);
				Text(L0 + 3, TEXT("尚无自有挂车"), 618, 262, 14.f, WithA(Cream, 0.6f), FontBold, 0.5f);
				Text(L0 + 3, TEXT("购入厢式 / 冷藏 / 平板挂车，解锁市场「自有挂车」专线。"), 618, 294, 9.5f, WithA(Cream, 0.38f), FontRegular, 0.5f);
			}
			for (int32 r = 0; r < 7; ++r)
			{
				const int32 i = Scroll + r;
				if (i >= Total) break;
				const FCompanyRow& Rw = Rows[i];
				const FBox2D RR = CoRowRect(Tab, r);
				const float X = RR.Min.X, Y = RR.Min.Y, W = RR.Max.X - RR.Min.X;
				const bool bSel = (i == SelRow);
				Box(L0 + 2, X, Y, W, RR.Max.Y - RR.Min.Y, 14.f, bSel ? SR(33, 27, 18, 0.96f) : SR(13, 17, 25, 0.90f), bSel ? WithA(Amber, 0.85f) : SR(255, 255, 255, 0.075f), bSel ? 1.8f : 1.f);
				if (bSel) Box(L0 + 3, X, Y + 14, 4, RR.Max.Y - RR.Min.Y - 28, 2.f, Amber);
				Text(L0 + 4, FitW(Rw.Title, W - 190.f, 14.5f, FontBold), X + 20, Y + 10, 14.5f, Cream, FontBold);
				DrawTag(L0 + 4, X + W - 16, Y + 12, Rw.Tag, Rw.bGood ? Good : (Rw.Tag == TEXT("空闲") ? Teal : Gold), Rw.bGood);
				Text(L0 + 4, FitW(Rw.Sub, W - 170.f, 9.5f, FontRegular), X + 20, Y + 36, 9.5f, WithA(Cream, 0.56f), FontRegular);
				Text(L0 + 4, Rw.Right, X + W - 18, Y + 52, 11.f, WithA(Amber, 0.9f), FontNumeric, 1.f);
			}
			Text(L0 + 2, FString::Printf(TEXT("显示 %d–%d / 共 %d 辆  ·  W / S 选择  ·  Enter 挂上此车"), Total == 0 ? 0 : Scroll + 1, FMath::Min(Total, Scroll + 7), Total), 364, 822, 9.f, WithA(Cream, 0.34f), FontRegular);

			// city pills
			Text(L0 + 2, TEXT("购车 / 调拨城市"), 888, 195, 9.f, WithA(Cream, 0.44f), FontBold);
			for (int32 c = 0; c < 3; ++c)
			{
				const FBox2D CR = CoCityRect(c);
				const bool bOn = City == c;
				const int32 GLv = ShanhaiCareer::GarageLevel(GC, c == 0 ? TEXT("chongqing") : (c == 1 ? TEXT("xian") : TEXT("chengdu")));
				const FString CL = GLv > 0 ? FString::Printf(TEXT("%s  Lv.%d"), c == 0 ? TEXT("重庆") : (c == 1 ? TEXT("西安") : TEXT("成都")), GLv) : FString::Printf(TEXT("%s  未开业"), c == 0 ? TEXT("重庆") : (c == 1 ? TEXT("西安") : TEXT("成都")));
				Box(L0 + 2, CR.Min.X, CR.Min.Y, 108, 32, 16.f, bOn ? Amber : SR(255, 255, 255, 0.045f), bOn ? WithA(Cream, 0.5f) : SR(255, 255, 255, 0.14f), 1.f);
				Text(L0 + 3, CL, CR.Min.X + 54, CR.Min.Y + 9, 9.5f, bOn ? Ink : (GLv > 0 ? WithA(Cream, 0.76f) : WithA(Cream, 0.34f)), FontBold, 0.5f);
			}

			// selected trailer detail
			{
				Box(L0 + 2, 888, 232, 488, 172, 16.f, SR(11, 15, 22, 0.94f), SR(255, 255, 255, 0.085f), 1.f);
				const FTrailerUnit* Unit = GC.TrailerUnits.IsValidIndex(SelRow) ? &GC.TrailerUnits[SelRow] : nullptr;
				if (Unit)
				{
					const FShanhaiTrailerDef* M = ShanhaiCompany::FindTrailerDef(Unit->TypeId);
					const int32 TIdx = M ? (int32)M->Type : 0;
					Box(L0 + 3, 906, 250, 4, 36, 2.f, M && TIdx == 1 ? SR(120, 200, 250) : (M && TIdx == 2 ? SR(240, 188, 120) : BCol));
					Text(L0 + 3, FitW(FString::Printf(TEXT("%s  ·  %s"), M ? *M->Name : *Unit->TypeId, *Unit->Plate), 300.f, 19.f, FontDisplay), 920, 248, 19.f, Cream, FontDisplay);
					const bool bCur = GC.CurrentTrailer == Unit->Uid;
					FString Drv = TEXT("未配司机");
					if (!Unit->DriverId.IsEmpty()) { if (const ShanhaiCareer::FShanhaiDriverDef* DD = ShanhaiCareer::FindDriver(Unit->DriverId)) Drv = FString::Printf(TEXT("司机 · %s"), *DD->Name); }
					DrawTag(L0 + 4, 1358, 252, bCur ? FString(TEXT("当前挂车")) : (!Unit->DriverId.IsEmpty() ? Drv : FString(TEXT("空闲"))), bCur ? Good : (!Unit->DriverId.IsEmpty() ? Gold : Teal), bCur);
					const FString Info[3] = {
						FString::Printf(TEXT("归属城市  %s   ·   载重 +%.1f t   ·   购入价 ¥%s"), *CityLabel(Unit->CityId), M ? M->LoadBonusT : 0.f, *Money(Unit->BoughtPrice)),
						FString::Printf(TEXT("专线货类  %s"), M ? *TrailerCargoText(TIdx) : TEXT("—")),
						FString::Printf(TEXT("二手残值  ¥%s   ·   %s"), *Money(ShanhaiCompany::TrailerResaleValue(*Unit)), Unit->bLegacy ? TEXT("旧 v4 档补发") : TEXT("可调拨 / 可卖给车行"))
					};
					for (int32 k = 0; k < 3; ++k) Text(L0 + 3, FitW(Info[k], 448.f, 9.6f, FontRegular), 920, 294 + k * 24, 9.6f, WithA(Cream, k == 1 ? 0.68f : 0.54f), k == 1 ? FontBold : FontRegular);
					Text(L0 + 3, TEXT("挂上挂车后才能接市场第 4 tab「自有挂车」专线；司机配挂车后自动匹配专线货。"), 920, 372, 8.5f, WithA(Cream, 0.32f), FontRegular);
				}
				else
				{
					Text(L0 + 3, TEXT("尚未选中挂车"), 920, 264, 17.f, WithA(Cream, 0.5f), FontBold);
					Text(L0 + 3, TEXT("新档自带 1 辆旧厢式挂车；也可在下方购入冷藏 / 平板挂车。"), 920, 300, 9.6f, WithA(Cream, 0.40f), FontRegular);
					Text(L0 + 3, TEXT("按资金自由购买，无硬上限；挂车决定可拉货类与附加载重。"), 920, 328, 9.f, WithA(Cream, 0.30f), FontRegular);
				}
			}
			// actions 0..3
			for (int32 i = 0; i < 4; ++i) { if (Acts.IsValidIndex(i)) DrawActionBtn(L0 + 2, CoTrailerActionRect(i), Acts[i], false, i == 3, 10.f); }

			// purchase rows
			Text(L0 + 2, FString::Printf(TEXT("购买挂车  ·  %s"), *CityLabel(City == 0 ? TEXT("chongqing") : (City == 1 ? TEXT("xian") : TEXT("chengdu")))), 888, 468, 10.5f, WithA(Amber, 0.92f), FontBold);
			Text(L0 + 2, TEXT("按资金自由购买 · 无硬上限"), 1376, 470, 8.5f, WithA(Cream, 0.40f), FontRegular, 1.f);
			for (int32 k = 0; k < 3; ++k)
			{
				const FBox2D BR = CoTrailerBuyRowRect(k);
				const bool bHas = Acts.IsValidIndex(4 + k);
				const FCompanyAction& A = Acts[4 + k];
				Box(L0 + 2, BR.Min.X, BR.Min.Y, BR.Max.X - BR.Min.X, BR.Max.Y - BR.Min.Y, 12.f, SR(255, 255, 255, 0.035f), SR(255, 255, 255, 0.07f), 1.f);
				const FString TName = bHas && A.Sub.Contains(TEXT(" · ")) ? A.Sub.Left(A.Sub.Find(TEXT(" · "))) : FString(TEXT("挂车"));
				Text(L0 + 3, TName, 900, BR.Min.Y + 7, 12.f, WithA(Cream, 0.9f), FontBold);
				Text(L0 + 3, bHas ? FitW(A.Sub.Mid(A.Sub.Find(TEXT(" · ")) + 3), 300.f, 8.5f, FontRegular) : FString(), 900, BR.Min.Y + 28, 8.5f, WithA(Cream, 0.44f), FontRegular);
				if (bHas) DrawActionBtn(L0 + 2, CoTrailerActionRect(4 + k), A, false, false, 10.f);
			}

			// rules card
			{
				Box(L0 + 2, 888, 684, 488, 156, 16.f, SR(11, 15, 22, 0.94f), SR(255, 255, 255, 0.085f), 1.f);
				Text(L0 + 3, TEXT("18 货类  ·  挂车匹配规则"), 908, 698, 10.5f, WithA(Amber, 0.92f), FontBold);
				Text(L0 + 3, TEXT("玩家当前挂车 / 司机配挂车决定可接专线；通用货源任意挂车均可"), 1376, 700, 8.2f, WithA(Cream, 0.36f), FontRegular, 1.f);
				Text(L0 + 3, FitW(FString::Printf(TEXT("厢式  ·  %s"), *TrailerCargoText(0)), 448.f, 9.f, FontRegular), 908, 724, 9.f, WithA(Cream, 0.62f), FontRegular);
				Text(L0 + 3, FitW(FString::Printf(TEXT("冷藏  ·  %s"), *TrailerCargoText(1)), 448.f, 9.f, FontRegular), 908, 746, 9.f, WithA(Cream, 0.62f), FontRegular);
				Text(L0 + 3, FitW(FString::Printf(TEXT("平板  ·  %s"), *TrailerCargoText(2)), 448.f, 9.f, FontRegular), 908, 768, 9.f, WithA(Cream, 0.62f), FontRegular);
				Text(L0 + 3, TEXT("通用货源（旧 12 类）：任意挂车 / 无挂车均可；专线货报酬 ×1.35、时限 ×0.8。"), 908, 796, 8.5f, WithA(Cream, 0.40f), FontRegular);
				const FString CurTrailerName = ShanhaiCompany::CurrentTrailerType(GC) >= 0 ? FString(ShanhaiCompany::TrailerTypeName(ShanhaiCompany::CurrentTrailerType(GC))) : FString(TEXT("未挂挂车"));
				Text(L0 + 3, FString::Printf(TEXT("当前：%s  ·  市场第 4 tab「自有挂车」按当前挂车显示匹配专线。"), *CurTrailerName), 908, 816, 8.5f, WithA(Teal, 0.72f), FontRegular);
			}
			Text(L0 + 2, TEXT("A / D 或点击选城市  ·  W / S 选挂车  ·  Enter 挂上此车  ·  Tab 切页签  ·  Esc 返回"), 364, 836, 9.f, WithA(Cream, 0.34f), FontRegular);
		}

		// ============================== TAB 3 · 司机 ==============================
		else if (Tab == CompanyTabDrivers)
		{
			const TArray<FCompanyRow> Rows = BuildCompanyRows(GC, Tab, City);
			const int32 Total = Rows.Num();
			const int32 SelRow = FMath::Clamp(U.CompanyRow, 0, FMath::Max(0, Total - 1));
			const int32 Scroll = FMath::Clamp(U.CompanyScroll, 0, FMath::Max(0, Total - 7));
			const TArray<FCompanyAction> Acts = BuildCompanyActions(GC, Tab, City, SelRow);
			const int32 DSlots = ShanhaiCompany::DriverSlots(GC), DCount = ShanhaiCompany::HiredDriverCount(GC);
			int32 InTransit = 0;
			for (const FDriverState& D : GC.DriverStates) { if (D.bHired && !D.OrderId.IsEmpty()) InTransit++; }

			Text(L0 + 2, TEXT("司机名册"), 364, 192, 13.5f, Cream, FontBold);
			Text(L0 + 3, FString::Printf(TEXT("已雇 %d / %d  ·  在途 %d  ·  共 %d 名"), DCount, DSlots, InTransit, Total), 440, 194, 10.f, WithA(Cream, 0.46f), FontRegular);
			Box(L0 + 2, 812, 192, 26, 26, 8.f, SR(255, 255, 255, 0.04f), SR(255, 255, 255, 0.12f), 1.f);
			Text(L0 + 3, TEXT("▲"), 825, 196, 9.f, Scroll > 0 ? WithA(Cream, 0.72f) : WithA(Cream, 0.24f), FontBold, 0.5f);
			Box(L0 + 2, 846, 192, 26, 26, 8.f, SR(255, 255, 255, 0.04f), SR(255, 255, 255, 0.12f), 1.f);
			Text(L0 + 3, TEXT("▼"), 859, 196, 9.f, Scroll < Total - 7 ? WithA(Cream, 0.72f) : WithA(Cream, 0.24f), FontBold, 0.5f);

			for (int32 r = 0; r < 7; ++r)
			{
				const int32 i = Scroll + r;
				if (i >= Total) break;
				const FCompanyRow& Rw = Rows[i];
				const FBox2D RR = CoRowRect(Tab, r);
				const float X = RR.Min.X, Y = RR.Min.Y, W = RR.Max.X - RR.Min.X;
				const bool bSel = (i == SelRow);
				Box(L0 + 2, X, Y, W, RR.Max.Y - RR.Min.Y, 13.f, bSel ? SR(33, 27, 18, 0.96f) : SR(13, 17, 25, 0.90f), bSel ? WithA(Amber, 0.85f) : SR(255, 255, 255, 0.075f), bSel ? 1.8f : 1.f);
				if (bSel) Box(L0 + 3, X, Y + 12, 4, RR.Max.Y - RR.Min.Y - 24, 2.f, Amber);
				// avatar dot
				Box(L0 + 4, X + 18, Y + 18, 34, 34, 17.f, SR(255, 255, 255, 0.055f), Rw.bGood ? WithA(Teal, 0.7f) : SR(255, 255, 255, 0.14f), 1.2f);
				Text(L0 + 5, Rw.Title.Left(1), X + 35, Y + 25, 14.f, Rw.bGood ? Teal : WithA(Cream, 0.74f), FontBold, 0.5f);
				Text(L0 + 4, FitW(Rw.Title, W - 260.f, 13.5f, FontBold), X + 62, Y + 9, 13.5f, Cream, FontBold);
				DrawTag(L0 + 4, X + W - 14, Y + 11, Rw.Tag, Rw.bGood ? Teal : (Rw.bWarn ? Bad : (Rw.Tag == TEXT("未雇") ? WithA(Cream, 0.55f) : Gold)), Rw.bGood);
				Text(L0 + 4, FitW(Rw.Sub, W - 170.f, 9.f, FontRegular), X + 62, Y + 31, 9.f, WithA(Cream, 0.52f), FontRegular);
				Text(L0 + 4, FitW(Rw.Right, 160.f, 9.f, FontNumeric), X + W - 16, Y + 50, 9.f, WithA(Amber, 0.86f), FontNumeric, 1.f);
			}
			Text(L0 + 2, FString::Printf(TEXT("显示 %d–%d / 共 %d 名  ·  W / S 选择  ·  Enter 雇佣 / 立即派车"), Total == 0 ? 0 : Scroll + 1, FMath::Min(Total, Scroll + 7), Total), 364, 822, 9.f, WithA(Cream, 0.34f), FontRegular);

			// right: selected driver detail
			{
				Box(L0 + 2, 888, 184, 488, 404, 16.f, SR(11, 15, 22, 0.95f), SR(255, 255, 255, 0.085f), 1.f);
				const TArray<ShanhaiCareer::FShanhaiDriverDef>& Cat = ShanhaiCareer::DriverCatalog();
				if (Cat.IsValidIndex(SelRow))
				{
					const ShanhaiCareer::FShanhaiDriverDef& Def = Cat[SelRow];
					const FDriverState* DSP = ShanhaiCompany::FindDriverState(GC, Def.Id);
					FDriverState Fallback; Fallback.Id = Def.Id; Fallback.Region = Def.HomeRegion; Fallback.Safety = Def.SkillSafety; Fallback.Punctual = Def.SkillPunctual; Fallback.Business = Def.SkillBusiness;
					const FDriverState& D = DSP ? *DSP : Fallback;
					const bool bHired = D.bHired;
					Box(L0 + 3, 906, 202, 44, 44, 22.f, SR(255, 255, 255, 0.055f), bHired ? WithA(Teal, 0.7f) : SR(255, 255, 255, 0.14f), 1.2f);
					Text(L0 + 4, Def.Name.Left(1), 928, 214, 18.f, bHired ? Teal : WithA(Cream, 0.74f), FontBold, 0.5f);
					Text(L0 + 3, Def.Name, 964, 198, 21.f, Cream, FontDisplay);
					Text(L0 + 3, bHired ? FString::Printf(TEXT("%s  ·  Lv.%d  ·  经验 %.0f / %.0f"), ShanhaiCompany::DriverLevelTitle(D.Level), D.Level, D.XP, ShanhaiCompany::DriverXpNeed(D)) : FString::Printf(TEXT("待业  ·  招聘 ¥%s  ·  基础工资 ¥%d / 趟起"), *Money(Def.HireCost), Def.WageBase), 964, 228, 9.8f, WithA(Cream, 0.56f), FontRegular);
					DrawTag(L0 + 4, 1358, 202, bHired ? FString(ShanhaiCompany::DriverStatusName(GC, D)) : FString(TEXT("未雇")), bHired ? (!D.OrderId.IsEmpty() ? Teal : (D.TractorUid.IsEmpty() ? Bad : Gold)) : WithA(Cream, 0.55f), !D.OrderId.IsEmpty());

					// skills card
					Box(L0 + 3, 906, 260, 452, 62, 12.f, SR(255, 255, 255, 0.035f), SR(255, 255, 255, 0.07f), 1.f);
					const int32 SkillVal[3] = { D.Safety, D.Punctual, D.Business };
					static const TCHAR* SkillName[3] = { TEXT("安全"), TEXT("守时"), TEXT("商务") };
					static const TCHAR* SkillHint[3] = { TEXT("降货损"), TEXT("缩在途"), TEXT("提运费") };
					const FLinearColor SkillCol[3] = { SR(126, 226, 156), SR(104, 190, 232), Amber };
					for (int32 k = 0; k < 3; ++k)
					{
						const float SX = 922.f + k * 148.f;
						Text(L0 + 4, SkillName[k], SX, 270, 9.5f, WithA(Cream, 0.68f), FontBold);
						Text(L0 + 4, FString::Printf(TEXT("%d"), SkillVal[k]), SX + 44, 267, 13.f, SkillCol[k], FontNumeric);
						Text(L0 + 4, FString::Printf(TEXT("/5 · %s"), SkillHint[k]), SX + 58, 271, 7.8f, WithA(Cream, 0.34f), FontRegular);
						for (int32 p = 0; p < 5; ++p) Box(L0 + 4, SX + p * 24.f, 294, 20, 6, 3.f, p < SkillVal[k] ? SkillCol[k] : SR(255, 255, 255, 0.09f));
					}

					// info grid
					auto KV2 = [&](float X, float Y, const FString& K, const FString& V, const FLinearColor& VC, bool bBold = false)
					{
						Text(L0 + 4, K, X, Y, 9.f, WithA(Cream, 0.40f), FontRegular);
						Text(L0 + 4, FitW(V, 118.f, 10.f, bBold ? FontBold : FontRegular), X + 52, Y - 1, 10.f, VC, bBold ? FontBold : FontRegular);
					};
					KV2(918, 338, TEXT("区域"), RegionLabel(D.Region), WithA(Cream, 0.86f), true);
					KV2(1130, 338, TEXT("货类偏好"), CargoPrefLabel(D.CargoPref), D.CargoPref >= 0 ? WithA(Amber, 0.9f) : WithA(Cream, 0.65f), true);
					{
						FString TrTxt = TEXT("未绑定");
						if (!D.TractorUid.IsEmpty()) { if (const FTractorUnit* Tr = ShanhaiCompany::FindTractor(GC, D.TractorUid)) TrTxt = Tr->Plate; }
						FString TlTxt = TEXT("未配");
						if (!D.TrailerUid.IsEmpty()) { if (const FTrailerUnit* Tr = ShanhaiCompany::FindTrailer(GC, D.TrailerUid)) { if (const FShanhaiTrailerDef* TD = ShanhaiCompany::FindTrailerDef(Tr->TypeId)) TlTxt = TD->Name; else TlTxt = Tr->Plate; } }
						KV2(918, 362, TEXT("车头"), TrTxt, D.TractorUid.IsEmpty() ? WithA(Bad, 0.86f) : WithA(Cream, 0.86f), true);
						KV2(1130, 362, TEXT("挂车"), TlTxt, D.TrailerUid.IsEmpty() ? WithA(Cream, 0.46f) : WithA(Teal, 0.86f), true);
					}
					KV2(918, 386, TEXT("自动接单"), D.bAcceptOrders ? FString(TEXT("开")) : FString(TEXT("关")), D.bAcceptOrders ? WithA(Good, 0.86f) : WithA(Bad, 0.82f), true);
					KV2(1130, 386, TEXT("当前状态"), ShanhaiCompany::DriverStatusName(GC, D), !D.OrderId.IsEmpty() ? Teal : WithA(Cream, 0.82f), true);

					Box(L0 + 4, 906, 414, 452, 1, 0.f, SR(255, 255, 255, 0.07f));
					if (bHired && !D.OrderId.IsEmpty())
					{
						Text(L0 + 4, TEXT("当 前 路 线"), 918, 424, 8.5f, WithA(Teal, 0.9f), FontBold);
						Text(L0 + 4, FitW(FString::Printf(TEXT("%s  →  %s  ·  %s"), *D.Origin, *D.Dest, *D.CargoName), 430.f, 13.f, FontBold), 918, 440, 13.f, Cream, FontBold);
						const int64 Rem = FMath::Max<int64>(0, D.ArriveMin - GC.GameMinutes);
						FString RouteMoney = TEXT("预计到达后自动结算");
						if (const FCompanyOrder* OO = ShanhaiCompany::FindOrder(GC, D.OrderId))
						{
							RouteMoney = FString::Printf(TEXT("预计运费 ¥%s − 工资 ¥%s = 净利 ¥%s"), *Money(ShanhaiCompany::DriverEffectiveFreight(D, *OO)), *Money(ShanhaiCompany::DriverWageFor(D, OO->DistanceKm)), *Money(ShanhaiCompany::DriverEffectiveFreight(D, *OO) - ShanhaiCompany::DriverWageFor(D, OO->DistanceKm)));
						}
						Text(L0 + 4, FitW(FString::Printf(TEXT("ETA  %s（剩余 %lld 分钟）  ·  全程 %.1f km  ·  %s"), *LedgerTimeLabel(D.ArriveMin), Rem, D.DistanceKm, *RouteMoney), 430.f, 9.3f, FontRegular), 918, 466, 9.3f, WithA(Cream, 0.60f), FontRegular);
						Text(L0 + 4, TEXT("到达后自动结算并尝试接下一单；在途可改派区域 / 货类，到达后生效。"), 918, 486, 8.3f, WithA(Cream, 0.34f), FontRegular);
					}
					else if (bHired)
					{
						Text(L0 + 4, TEXT("当 前 路 线"), 918, 424, 8.5f, WithA(Amber, 0.9f), FontBold);
						Text(L0 + 4, D.TractorUid.IsEmpty() ? FString(TEXT("待命 · 尚未绑定车头，无法出车")) : FString(TEXT("待命中 · 点击「立即派车」匹配公司运单")), 918, 440, 13.f, D.TractorUid.IsEmpty() ? WithA(Bad, 0.88f) : Cream, FontBold);
						Text(L0 + 4, D.TractorUid.IsEmpty() ? FString(TEXT("请先在下方「绑定车头」选一辆本城空闲车头；或点「改派区域」自动匹配。")) : FString(TEXT("按区域 → 货类偏好 → 可用挂车匹配公司承运单；夜间也跑。")), 918, 466, 9.3f, WithA(Cream, 0.52f), FontRegular);
						Text(L0 + 4, D.Trips > 0 ? FString::Printf(TEXT("上趟：%s  ·  净利 ¥%s（运费 ¥%s − 工资 ¥%s）"), *D.LastTripTitle, *Money(D.LastTripNet), *Money(D.LastTripFreight), *Money(D.LastTripWage)) : FString(TEXT("尚未出车：首趟到达后会看到首笔司机收入与工资。")), 918, 486, 8.5f, WithA(Cream, 0.40f), FontRegular);
					}
					else
					{
						Text(L0 + 4, TEXT("司 机 简 介"), 918, 424, 8.5f, WithA(Amber, 0.9f), FontBold);
						Text(L0 + 4, FitW(Def.Desc.IsEmpty() ? FString(TEXT("经验丰富 · 可培养的三技能司机")) : Def.Desc, 430.f, 12.f, FontBold), 918, 440, 12.f, WithA(Cream, 0.86f), FontBold);
						Text(L0 + 4, FString::Printf(TEXT("初始技能 安全 %d / 守时 %d / 商务 %d  ·  默认区域 %s"), Def.SkillSafety, Def.SkillPunctual, Def.SkillBusiness, *RegionLabel(Def.HomeRegion)), 918, 466, 9.3f, WithA(Cream, 0.56f), FontRegular);
						Text(L0 + 4, FString::Printf(TEXT("每趟工资 = (¥%d + 里程×¥%d) × 等级系数；只在出车后产生，到达自动结算。"), Def.WageBase, Def.WagePerKm), 918, 486, 8.5f, WithA(Cream, 0.40f), FontRegular);
					}
					// stats footer
					Box(L0 + 4, 906, 508, 452, 1, 0.f, SR(255, 255, 255, 0.07f));
					Text(L0 + 4, FString::Printf(TEXT("累计出车 %d 趟  ·  运费 ¥%s  ·  工资 ¥%s  ·  净利 ¥%s  ·  里程 %.0f km"), D.Trips, *Money(D.TotalFreight), *Money(D.TotalWages), *Money(D.NetProfit), D.TotalKm), 918, 518, 9.3f, bHired ? WithA(Cream, 0.66f) : WithA(Cream, 0.36f), FontRegular);
					Text(L0 + 4, bHired ? FString::Printf(TEXT("司机位 %d / %d  ·  工资标准 ¥%d 起  ·  每趟净利 = 运费 − 工资"), DCount, DSlots, Def.WageBase) : FString::Printf(TEXT("司机位 %d / %d  ·  升级车库可增加司机位；满级三城共 9 个"), DCount, DSlots), 918, 542, 8.5f, WithA(Cream, 0.36f), FontRegular);
					Text(L0 + 4, TEXT("技能随出车经验自动成长：安全降货损、守时缩时长、商务提运费。"), 918, 562, 8.5f, WithA(Cream, 0.32f), FontRegular);
				}
			}
			// actions 0..7 (2 x 4 grid)
			const int32 PrimaryIdx = CompanyDefaultAction(GC, Tab, SelRow);
			for (int32 i = 0; i < 8; ++i)
			{
				if (!Acts.IsValidIndex(i)) continue;
				DrawActionBtn(L0 + 2, CoDriverActionRect(i), Acts[i], i == PrimaryIdx, i == 1, 10.5f);
			}
			Text(L0 + 2, TEXT("Enter 执行主操作（未雇 → 雇佣；已雇 → 立即派车）  ·  W / S 选择司机  ·  Tab 切页签  ·  Esc 返回"), 888, 798, 9.f, WithA(Cream, 0.36f), FontRegular);
			Text(L0 + 2, TEXT("改派区域 / 换车头 / 换挂车在司机在途时到达后生效；解雇会释放车头、挂车与在途订单。"), 888, 818, 8.5f, WithA(Cream, 0.30f), FontRegular);
		}

		// ============================== TAB 4 · 财务 ==============================
		else if (Tab == CompanyTabFinance)
		{
			const TArray<FCompanyRow> Rows = BuildCompanyRows(GC, Tab, City);
			const int32 SelRow = FMath::Clamp(U.CompanyRow, 0, 2);
			const TArray<FCompanyAction> Acts = BuildCompanyActions(GC, Tab, City, SelRow);

			// summary cards
			{
				struct FCard { FString Lbl; FString Val; FLinearColor ValCol; FString Sub; FLinearColor Accent; };
				int32 TInc = 0, TExp = 0; const int32 TNet = TodayNet(GC, &TInc, &TExp);
				const FCard Cards[4] = {
					{ TEXT("营 运 资 金"), FString::Printf(TEXT("¥ %s"), *Money(GC.Money)), Amber, FString::Printf(TEXT("总资产 ¥%s（含车队残值）"), *Money(FleetAssetValue(GC))), Amber },
					{ TEXT("贷 款 余 额"), FString::Printf(TEXT("¥ %s"), *Money(GC.LoanBalance)), GC.LoanBalance > 0 ? Bad : WithA(Cream, 0.82f), FString::Printf(TEXT("已借 ¥%s  ·  已还 ¥%s"), *Money(GC.LoanBorrowed), *Money(GC.LoanRepaid)), Bad },
					{ TEXT("可 用 额 度"), FString::Printf(TEXT("¥ %s"), *Money(ShanhaiCareer::AvailableCredit(GC))), Teal, FString::Printf(TEXT("总额度 ¥%s  ·  信用 %d %s"), *Money(ShanhaiCareer::CreditLimit(GC)), GC.CreditScore, ShanhaiCareer::CreditTierName(GC.CreditScore)), Teal },
					{ TEXT("每 趟 利 率"), FString::Printf(TEXT("%.1f%%"), ShanhaiCareer::LoanRate(GC) * 100.f), Gold, FString::Printf(TEXT("今日净额 %s¥%s"), TNet >= 0 ? TEXT("+") : TEXT("-"), *Money(FMath::Abs(TNet))), Gold }
				};
				for (int32 i = 0; i < 4; ++i)
				{
					const float X = 364.f + i * 256.f, W = 244.f;
					Box(L0 + 2, X, 184.f, W, 104.f, 16.f, SR(12, 16, 24, 0.94f), SR(255, 255, 255, 0.085f), 1.f);
					Box(L0 + 3, X, 184.f, 4.f, 104.f, 2.f, WithA(Cards[i].Accent, 0.85f));
					Text(L0 + 3, Cards[i].Lbl, X + 20, 198, 8.5f, WithA(Cream, 0.42f), FontBold);
					Text(L0 + 3, FitW(Cards[i].Val, W - 36.f, 24.f, FontNumeric), X + 20, 213, 24.f, Cards[i].ValCol, FontNumeric);
					Text(L0 + 3, FitW(Cards[i].Sub, W - 36.f, 8.8f, FontRegular), X + 20, 264, 8.8f, WithA(Cream, 0.46f), FontRegular);
				}
			}

			// left: garages
			Text(L0 + 2, TEXT("车库与容量"), 364, 294, 12.5f, Cream, FontBold);
			Text(L0 + 2, TEXT("Lv.1 / 2 / 3 = 1 / 2 / 3 个车头位 + 司机位  ·  三城满级共 9 + 9"), 872, 297, 8.5f, WithA(Cream, 0.40f), FontRegular, 1.f);
			for (int32 r = 0; r < 3; ++r)
			{
				const FBox2D RR = CoRowRect(Tab, r);
				const FCompanyRow Rw = Rows.IsValidIndex(r) ? Rows[r] : FCompanyRow();
				const bool bSel = (r == SelRow);
				const float X = RR.Min.X, Y = RR.Min.Y, W = RR.Max.X - RR.Min.X;
				Box(L0 + 2, X, Y, W, 84, 14.f, bSel ? SR(33, 27, 18, 0.96f) : SR(13, 17, 25, 0.90f), bSel ? WithA(Amber, 0.85f) : SR(255, 255, 255, 0.075f), bSel ? 1.8f : 1.f);
				if (bSel) Box(L0 + 3, X, Y + 14, 4, 56, 2.f, Amber);
				Text(L0 + 4, Rw.Title, X + 20, Y + 12, 14.5f, Cream, FontBold);
				if (!Rw.Tag.IsEmpty())
				{
					const float TW = TextW(Rw.Tag, FontOf(FontBold, 9.f)) + 16.f;
					Box(L0 + 4, X + 20.f + TextW(Rw.Title, FontOf(FontBold, 14.5f)) + 10.f, Y + 15, TW, 20, 10.f, WithA(Rw.bGood ? Good : WithA(Cream, 0.6f), 0.12f), WithA(Rw.bGood ? Good : WithA(Cream, 0.6f), 0.55f), 1.f);
					Text(L0 + 5, Rw.Tag, X + 20.f + TextW(Rw.Title, FontOf(FontBold, 14.5f)) + 10.f + TW * 0.5f, Y + 18, 9.f, Rw.bGood ? Good : WithA(Cream, 0.6f), FontBold, 0.5f);
				}
				Text(L0 + 4, FitW(Rw.Sub, 330.f, 9.f, FontRegular), X + 20, Y + 42, 9.f, WithA(Cream, 0.50f), FontRegular);
				Text(L0 + 4, Rw.bGood ? TEXT("已开业") : TEXT("未开业"), X + 20, Y + 60, 8.5f, Rw.bGood ? WithA(Teal, 0.74f) : WithA(Cream, 0.32f), FontRegular);
				if (Acts.IsValidIndex(r)) DrawActionBtn(L0 + 2, CoFinanceGarageBtnRect(r), Acts[r], false, false, 10.f);
			}
			// garage notes
			{
				Box(L0 + 2, 364, 600, 508, 240, 16.f, SR(11, 15, 22, 0.94f), SR(255, 255, 255, 0.085f), 1.f);
				Text(L0 + 3, TEXT("车库 · 容量与升级"), 384, 614, 11.5f, Cream, FontBold);
				Box(L0 + 3, 384, 640, 468, 1, 0.f, SR(255, 255, 255, 0.07f));
				Text(L0 + 3, TEXT("重庆初始 Lv.1；西安购入 ¥32,000；成都购入 ¥36,000。"), 384, 652, 9.5f, WithA(Cream, 0.62f), FontRegular);
				Text(L0 + 3, TEXT("Lv.2 升级 ¥12,000  ·  Lv.3 升级 ¥20,000；每级 +1 车头位 +1 司机位。"), 384, 676, 9.5f, WithA(Cream, 0.62f), FontRegular);
				Text(L0 + 3, FString::Printf(TEXT("当前：车头位 %d/%d  ·  司机位 %d/%d  ·  挂车 %d 辆（无上限）"), ShanhaiCompany::TractorCount(GC), ShanhaiCompany::TractorSlots(GC), ShanhaiCompany::HiredDriverCount(GC), ShanhaiCompany::DriverSlots(GC), GC.TrailerUnits.Num()), 384, 700, 9.5f, WithA(Teal, 0.82f), FontRegular);
				Text(L0 + 3, TEXT("换城购车 / 调拨前会检查目标城车库是否开业与有空位；"), 384, 732, 9.f, WithA(Cream, 0.42f), FontRegular);
				Text(L0 + 3, TEXT("车库升级也会提高可雇司机数、可借额度与司机区域覆盖。"), 384, 754, 9.f, WithA(Cream, 0.42f), FontRegular);
				Text(L0 + 3, TEXT("提示：旧「2 车库 +8% 被动收入」已废弃；司机出车才产生收入与工资。"), 384, 786, 8.8f, WithA(Cream, 0.34f), FontRegular);
			}

			// right: loan & credit
			{
				Box(L0 + 2, 888, 320, 488, 252, 16.f, SR(11, 15, 22, 0.95f), SR(255, 255, 255, 0.085f), 1.f);
				Text(L0 + 3, TEXT("L O A N   &   C R E D I T"), 908, 336, 8.5f, WithA(Amber, 0.9f), FontBold);
				Text(L0 + 3, TEXT("贷款与信用"), 908, 352, 16.f, Cream, FontDisplay);
				{
					auto KV = [&](float Y, const FString& K, const FString& V, const FLinearColor& VC)
					{
						Text(L0 + 3, K, 908, Y, 9.5f, WithA(Cream, 0.44f), FontRegular);
						Text(L0 + 3, FitW(V, 250.f, 11.f, FontBold), 1358, Y - 1, 11.f, VC, FontBold, 1.f);
					};
					KV(390, TEXT("贷款余额"), FString::Printf(TEXT("¥ %s"), *Money(GC.LoanBalance)), GC.LoanBalance > 0 ? WithA(Bad, 0.94f) : WithA(Cream, 0.85f));
					KV(414, TEXT("已借 / 已还"), FString::Printf(TEXT("¥%s / ¥%s"), *Money(GC.LoanBorrowed), *Money(GC.LoanRepaid)), WithA(Cream, 0.66f));
					KV(438, TEXT("信用评分"), FString::Printf(TEXT("%d  ·  %s"), GC.CreditScore, ShanhaiCareer::CreditTierName(GC.CreditScore)), WithA(Cream, 0.82f));
					KV(462, TEXT("每趟结算利率"), FString::Printf(TEXT("%.1f%%  ·  信用 ≥700 享 1.5%%"), ShanhaiCareer::LoanRate(GC) * 100.f), WithA(Gold, 0.92f));
					KV(486, TEXT("当前可借"), FString::Printf(TEXT("¥ %s"), *Money(ShanhaiCareer::AvailableCredit(GC))), WithA(Teal, 0.9f));
				}
				Box(L0 + 3, 908, 510, 448, 1, 0.f, SR(255, 255, 255, 0.07f));
				Text(L0 + 3, TEXT("额度 = ¥6,000 + ¥3,000×等级 + ¥2,000×车库数 + 信用/声望加成（封顶 ¥80,000）"), 908, 520, 8.5f, WithA(Cream, 0.42f), FontRegular);
				Text(L0 + 3, TEXT("每趟结算时利息滚入待还（不当场扣现金）；还款优先冲抵本金与利息。"), 908, 538, 8.5f, WithA(Cream, 0.42f), FontRegular);
				Text(L0 + 3, TEXT("借款 ¥5,000 / 还款 ¥5,000 / 一次还清；操作即时写入账本与自动保存。"), 908, 556, 8.5f, WithA(Cream, 0.34f), FontRegular);
			}
			// loan buttons
			for (int32 k = 0; k < 3; ++k) { if (Acts.IsValidIndex(3 + k)) DrawActionBtn(L0 + 2, CoLoanBtnRect(k), Acts[3 + k], k == 0, false, 10.5f); }

			// recent finance movements
			{
				Box(L0 + 2, 888, 650, 488, 190, 16.f, SR(11, 15, 22, 0.94f), SR(255, 255, 255, 0.085f), 1.f);
				Text(L0 + 3, TEXT("近期财务动态"), 908, 662, 10.5f, Cream, FontBold);
				Text(L0 + 3, FString::Printf(TEXT("共 %d 条账目"), GC.Ledger.Num()), 1358, 664, 8.5f, WithA(Cream, 0.38f), FontRegular, 1.f);
				for (int32 k = 0; k < 3; ++k)
				{
					const int32 li = GC.Ledger.Num() - 1 - k;
					if (li < 0) break;
					const FLedgerEntry& E = GC.Ledger[li];
					const float EY = 686.f + k * 46.f;
					Box(L0 + 4, 906, EY, 452, 42, 10.f, SR(255, 255, 255, 0.03f), SR(255, 255, 255, 0.055f), 1.f);
					Text(L0 + 4, FitW(E.Title, 330.f, 9.8f, FontBold), 920, EY + 6, 9.8f, WithA(Cream, 0.82f), FontBold);
					Text(L0 + 4, FString::Printf(TEXT("%s  ·  %s"), *LedgerTimeLabel(E.GameMin), *E.Category), 920, EY + 24, 8.f, WithA(Cream, 0.38f), FontRegular);
					Text(L0 + 4, FString::Printf(TEXT("%s¥%s"), E.Amount >= 0 ? TEXT("+") : TEXT("-"), *Money(FMath::Abs(E.Amount))), 1348, EY + 12, 11.f, E.Amount >= 0 ? Good : Bad, FontNumeric, 1.f);
				}
				if (GC.Ledger.Num() == 0) Text(L0 + 3, TEXT("尚无财务记录 · 购车 / 借还款 / 司机出车后生成"), 908, 700, 9.f, WithA(Cream, 0.36f), FontRegular);
			}
			Text(L0 + 2, TEXT("W / S 选车库  ·  Enter 购入/升级  ·  借款 / 还款点击下方按钮  ·  Tab 切页签  ·  Esc 返回"), 364, 847, 9.f, WithA(Cream, 0.34f), FontRegular);
		}

		// ============================== TAB 5 · 账本 ==============================
		else if (Tab == CompanyTabLedger)
		{
			const TArray<FCompanyRow> Rows = BuildCompanyRows(GC, Tab, City);
			const int32 Total = Rows.Num();
			const int32 Scroll = FMath::Clamp(U.CompanyScroll, 0, FMath::Max(0, Total - 8));

			Text(L0 + 2, TEXT("公司账本"), 364, 192, 13.5f, Cream, FontBold);
			Text(L0 + 3, FString::Printf(TEXT("共 %d 条  ·  新 → 旧  ·  保留最近 200 条"), Total), 440, 194, 10.f, WithA(Cream, 0.46f), FontRegular);
			Box(L0 + 2, 950, 192, 26, 26, 8.f, SR(255, 255, 255, 0.04f), SR(255, 255, 255, 0.12f), 1.f);
			Text(L0 + 3, TEXT("▲"), 963, 196, 9.f, Scroll > 0 ? WithA(Cream, 0.72f) : WithA(Cream, 0.24f), FontBold, 0.5f);
			Box(L0 + 2, 982, 192, 26, 26, 8.f, SR(255, 255, 255, 0.04f), SR(255, 255, 255, 0.12f), 1.f);
			Text(L0 + 3, TEXT("▼"), 995, 196, 9.f, Scroll < Total - 8 ? WithA(Cream, 0.72f) : WithA(Cream, 0.24f), FontBold, 0.5f);

			if (Total == 0)
			{
				Box(L0 + 2, 364, 232, 644, 128, 16.f, SR(255, 255, 255, 0.028f), SR(255, 255, 255, 0.08f), 1.f);
				Text(L0 + 3, TEXT("尚无账目"), 686, 268, 15.f, WithA(Cream, 0.58f), FontBold, 0.5f);
				Text(L0 + 3, TEXT("接单交付、司机出车、购车/卖车、买挂车/卖挂车、技术升级、借款/还款后，都会逐笔录账。"), 686, 302, 9.5f, WithA(Cream, 0.38f), FontRegular, 0.5f);
			}
			for (int32 r = 0; r < 8; ++r)
			{
				const int32 i = Scroll + r;
				if (i >= Total) break;
				const FCompanyRow& Rw = Rows[i];
				const FBox2D RR = CoRowRect(Tab, r);
				const float X = RR.Min.X, Y = RR.Min.Y, W = RR.Max.X - RR.Min.X;
				Box(L0 + 2, X, Y, W, 64, 12.f, (i % 2 == 0) ? SR(13, 17, 25, 0.90f) : SR(11, 15, 22, 0.82f), SR(255, 255, 255, 0.065f), 1.f);
				Box(L0 + 3, X, Y + 14, 3.f, 36, 1.5f, Rw.bGood ? WithA(Good, 0.8f) : WithA(Bad, 0.8f));
				const float TagW = TextW(Rw.Tag, FontOf(FontBold, 8.5f)) + 14.f;
				Box(L0 + 4, X + 16, Y + 9, TagW, 19, 9.5f, Rw.bGood ? WithA(Good, 0.10f) : WithA(Bad, 0.10f), Rw.bGood ? WithA(Good, 0.42f) : WithA(Bad, 0.42f), 1.f);
				Text(L0 + 5, Rw.Tag, X + 16 + TagW * 0.5f, Y + 12, 8.5f, Rw.bGood ? WithA(Good, 0.9f) : WithA(Bad, 0.9f), FontBold, 0.5f);
				Text(L0 + 4, FitW(Rw.Title, W - 220.f, 11.5f, FontBold), X + 26 + TagW, Y + 9, 11.5f, WithA(Cream, 0.88f), FontBold);
				Text(L0 + 4, FitW(Rw.Sub, W - 170.f, 9.f, FontRegular), X + 18, Y + 38, 9.f, WithA(Cream, 0.40f), FontRegular);
				Text(L0 + 4, Rw.Right, X + W - 18, Y + 12, 14.5f, Rw.bGood ? Good : Bad, FontNumeric, 1.f);
			}
			Text(L0 + 2, FString::Printf(TEXT("显示 %d–%d / 共 %d 条  ·  W / S 滚动  ·  逐趟收入 / 工资 / 净利 / 历史全部在此"), Total == 0 ? 0 : Scroll + 1, FMath::Min(Total, Scroll + 8), Total), 364, 822, 9.f, WithA(Cream, 0.34f), FontRegular);

			// right: summary
			{
				const float RX = 1024.f, RY = 184.f, RW = 352.f;
				Box(L0 + 2, RX, RY, RW, 668, 18.f, SR(11, 15, 22, 0.95f), SR(255, 255, 255, 0.085f), 1.f);
				Text(L0 + 3, TEXT("L E D G E R   S U M M A R Y"), RX + 20, RY + 16, 8.5f, WithA(Amber, 0.9f), FontBold);
				Text(L0 + 3, TEXT("收支总览"), RX + 20, RY + 32, 17.f, Cream, FontDisplay);
				int32 Inc = 0, Exp = 0;
				for (const FLedgerEntry& E : GC.Ledger) { Inc += E.Income; Exp += E.Expense; }
				Box(L0 + 3, RX + 16, RY + 66, RW - 32, 124, 13.f, SR(255, 255, 255, 0.03f), SR(255, 255, 255, 0.065f), 1.f);
				Text(L0 + 4, TEXT("总收入"), RX + 32, RY + 78, 9.f, WithA(Cream, 0.44f), FontRegular);
				Text(L0 + 4, FString::Printf(TEXT("+¥%s"), *Money(Inc)), RX + RW - 28, RY + 76, 14.f, Good, FontNumeric, 1.f);
				Text(L0 + 4, TEXT("总支出"), RX + 32, RY + 104, 9.f, WithA(Cream, 0.44f), FontRegular);
				Text(L0 + 4, FString::Printf(TEXT("-¥%s"), *Money(Exp)), RX + RW - 28, RY + 102, 14.f, Bad, FontNumeric, 1.f);
				Box(L0 + 4, RX + 28, RY + 128, RW - 56, 1, 0.f, SR(255, 255, 255, 0.08f));
				Text(L0 + 4, TEXT("账本净额"), RX + 32, RY + 140, 9.5f, WithA(Cream, 0.56f), FontBold);
				Text(L0 + 4, FString::Printf(TEXT("%s¥%s"), Inc - Exp >= 0 ? TEXT("+") : TEXT("-"), *Money(FMath::Abs(Inc - Exp))), RX + RW - 28, RY + 136, 18.f, Inc - Exp >= 0 ? Amber : Bad, FontNumeric, 1.f);
				int32 TInc = 0, TExp = 0; const int32 TNet = TodayNet(GC, &TInc, &TExp);
				Text(L0 + 3, FString::Printf(TEXT("今日 收入 ¥%s · 支出 ¥%s · 净额 %s¥%s"), *Money(TInc), *Money(TExp), TNet >= 0 ? TEXT("+") : TEXT("-"), *Money(FMath::Abs(TNet))), RX + 20, RY + 202, 8.5f, WithA(Cream, 0.48f), FontRegular);

				// category totals
				Text(L0 + 3, TEXT("分 类 合 计"), RX + 20, RY + 232, 8.5f, WithA(Amber, 0.86f), FontBold);
				TMap<FString, int32> Totals;
				for (const FLedgerEntry& E : GC.Ledger) { Totals.FindOrAdd(E.Category) += E.Amount; }
				TArray<FString> Keys; Totals.GetKeys(Keys);
				Keys.Sort([&Totals](const FString& A, const FString& B) { return FMath::Abs(Totals[A]) > FMath::Abs(Totals[B]); });
				for (int32 k = 0; k < Keys.Num() && k < 8; ++k)
				{
					const float KY = RY + 252.f + k * 25.f;
					Text(L0 + 4, Keys[k], RX + 22, KY, 9.8f, WithA(Cream, 0.68f), FontRegular);
					const int32 V = Totals[Keys[k]];
					Text(L0 + 4, FString::Printf(TEXT("%s¥%s"), V >= 0 ? TEXT("+") : TEXT("-"), *Money(FMath::Abs(V))), RX + RW - 22, KY - 1, 10.f, V >= 0 ? WithA(Good, 0.9f) : WithA(Bad, 0.9f), FontNumeric, 1.f);
				}
				if (Keys.Num() == 0) Text(L0 + 4, TEXT("暂无分类记录"), RX + 22, RY + 254, 9.f, WithA(Cream, 0.34f), FontRegular);
				Box(L0 + 3, RX + 20, RY + 462, RW - 40, 1, 0.f, SR(255, 255, 255, 0.08f));

				// operating stats
				Text(L0 + 3, TEXT("经 营 统 计"), RX + 20, RY + 476, 8.5f, WithA(Amber, 0.86f), FontBold);
				auto KVS = [&](float Y, const FString& K, const FString& V, const FLinearColor& VC)
				{
					Text(L0 + 4, K, RX + 22, Y, 9.3f, WithA(Cream, 0.46f), FontRegular);
					Text(L0 + 4, FitW(V, 190.f, 9.8f, FontBold), RX + RW - 22, Y - 1, 9.8f, VC, FontBold, 1.f);
				};
				KVS(RY + 500, TEXT("司机出车"), FString::Printf(TEXT("%d 趟 · 净利 ¥%s"), GC.DriverTripsTotal, *Money(GC.DriverNetTotal)), WithA(Teal, 0.86f));
				KVS(RY + 524, TEXT("公司承运单完成"), FString::Printf(TEXT("%d 单"), GC.CompanyOrdersDone), WithA(Cream, 0.82f));
				KVS(RY + 548, TEXT("自有挂车专线完成"), FString::Printf(TEXT("%d 单"), GC.OwnOrdersDone), WithA(Amber, 0.88f));
				KVS(RY + 572, TEXT("累计购入"), FString::Printf(TEXT("车头 %d · 挂车 %d"), GC.TractorsBought, GC.TrailersBought), WithA(Cream, 0.74f));
				int32 CargoDone = 0;
				for (int32 v : GC.CargoHauled) { if (v > 0) CargoDone++; }
				KVS(RY + 596, TEXT("已承运货类"), FString::Printf(TEXT("%d / 18 类"), CargoDone), CargoDone >= 18 ? Gold : WithA(Cream, 0.74f));
				Text(L0 + 3, TEXT("每趟司机结算：运费 − 工资 = 净利；不出车不计薪。"), RX + 20, RY + 626, 8.3f, WithA(Cream, 0.34f), FontRegular);
				Text(L0 + 3, TEXT("购车 / 购挂车 / 技术升级 / 雇司机 / 借款 逐笔记账。"), RX + 20, RY + 642, 8.3f, WithA(Cream, 0.34f), FontRegular);
			}
			Text(L0 + 2, TEXT("W / S 滚动账本  ·  Tab 切页签  ·  Esc 返回"), 364, 836, 9.f, WithA(Cream, 0.34f), FontRegular);
		}

		// ---- company modal (确认卖出 / 解雇) ----
		if (U.CompanyModal != 0)
		{
			Box(L0 + 30, 0, 0, 1440, 900, 0.f, SR(0, 0, 0, 0.64f));
			const FBox2D MC = CoModalCardRect();
			const float MX = MC.Min.X, MY = MC.Min.Y, MW = MC.Max.X - MC.Min.X, MH = MC.Max.Y - MC.Min.Y;
			Box(L0 + 31, MX, MY, MW, MH, 24.f, SR(11, 15, 23, 0.985f), WithA(Bad, 0.5f), 1.4f);
			Box(L0 + 32, MX + 28, MY, MW - 56, 3.5f, 1.75f, Bad);
			Text(L0 + 33, TEXT("C O N F I R M   A C T I O N"), MX + 36, MY + 24, 8.5f, WithA(Bad, 0.92f), FontBold);
			const FString Title = U.CompanyModalTitle.IsEmpty() ? FString(TEXT("确认执行此操作？")) : U.CompanyModalTitle;
			Text(L0 + 33, FitW(Title, MW - 72.f, 26.f, FontDisplay), MX + 36, MY + 46, 26.f, Cream, FontDisplay);
			if (!U.CompanyModalSub.IsEmpty())
			{
				const TArray<FString> SL = Wrap2(U.CompanyModalSub, 36);
				for (int32 k = 0; k < SL.Num() && k < 3; ++k) Text(L0 + 33, SL[k], MX + 36, MY + 92.f + k * 19.f, 11.f, WithA(Cream, 0.62f), FontRegular);
			}
			const FBox2D CB = CoModalCancelRect(), OB = CoModalOkRect();
			Box(L0 + 33, CB.Min.X, CB.Min.Y, CB.Max.X - CB.Min.X, CB.Max.Y - CB.Min.Y, 20.f, SR(255, 255, 255, 0.06f), SR(255, 255, 255, 0.18f), 1.f);
			Text(L0 + 34, TEXT("取消"), (CB.Min.X + CB.Max.X) * 0.5f, CB.Min.Y + 11.f, 12.5f, WithA(Cream, 0.84f), FontBold, 0.5f);
			Box(L0 + 33, OB.Min.X, OB.Min.Y, OB.Max.X - OB.Min.X, OB.Max.Y - OB.Min.Y, 20.f, Bad, WithA(Cream, 0.45f), 1.f);
			Text(L0 + 34, TEXT("确认执行"), (OB.Min.X + OB.Max.X) * 0.5f, OB.Min.Y + 11.f, 12.5f, Cream, FontBold, 0.5f);
			Text(L0 + 33, TEXT("Enter 确认  ·  Esc 取消"), MX + 36, MY + 250, 9.f, WithA(Cream, 0.34f), FontRegular);
		}

		// ---- toast ----
		DrawToast(26.f);
		return L0 + 70;
	}
}
