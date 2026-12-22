// Included only by SShanhaiOverlay::OnPaint in the world menu branch.
const auto& Cities = ShanhaiWorld::Cities();
const auto& Corrs = ShanhaiWorld::Corridors();
if (Cities.Num() < 3) return L0;
const int32 Sel = FMath::Clamp(U.WorldSel, 0, 2);
const auto& Current = Cities[Sel];
const float Scale = L.S;
const FLinearColor AtlasInk = SR(8, 19, 29, 0.96f);
const FLinearColor Edge = SR(128, 181, 189, 0.28f);
const FLinearColor Pale = SR(166, 192, 199);
const FLinearColor Links[2] = { SR(116, 224, 246), SR(114, 231, 171) };
const ShanhaiUi::FWorldMenuLayout WM;
// Measure exactly the font Slate will paint. Widths and anchors stay in design units.
auto Caption = [&](int32 Z, FString S, float X, float Y, float Width, float Pt, FLinearColor Col, bool Bold = false, float Align = 0.f)
{
    const FSlateFontInfo FI(Bold ? FontBold : FontRegular, FMath::Max(1.f, Pt * Scale), FName("Regular"));
    auto Advance = [&](const FString& V) { return TextW(V, FI) / Scale; };
    if (Advance(S) > Width)
    {
        while (!S.IsEmpty() && Advance(S + TEXT("…")) > Width) S.LeftChopInline(1);
        S += TEXT("…");
    }
    const float W = Advance(S);
    FSlateDrawElement::MakeText(OutDrawElements, L0 + Z, PG(X - W * Align, Y, W + 6, Pt * 2.f), S, FI, ESlateDrawEffect::None, Col);
};
auto Path = [&](int32 Z, TArray<FVector2f> Pts, FLinearColor Tint, float Thickness)
{
    for (FVector2f& P : Pts) P *= Scale;
    FSlateDrawElement::MakeLines(OutDrawElements, L0 + Z, PG(0,0,1440,900), MoveTemp(Pts), ESlateDrawEffect::None, Tint, true, Thickness * Scale);
};
auto VertexAt = [](int32 I) { return FVector2f(ShanhaiAtlas::Points[2*I]*.1f, ShanhaiAtlas::Points[2*I+1]*.1f); };
auto Lines = [&](const auto& Stream, int32 Z, FLinearColor Tint, float Thickness)
{
    for (int32 I = 0; I < static_cast<int32>(UE_ARRAY_COUNT(Stream)); )
    {
        const int32 Count = Stream[I++];
        TArray<FVector2f> Pts; Pts.Reserve(Count);
        for (int32 J = 0; J < Count; ++J) Pts.Add(VertexAt(Stream[I++]));
        Path(Z, MoveTemp(Pts), Tint, Thickness);
    }
};
Box(L0, -L.Ox/Scale, -L.Oy/Scale, Size.X/Scale, Size.Y/Scale, 0, SR(3,10,18,.6f));
Box(L0+1, 64, 32, 18, 18, 5, Amber);
Box(L0+2, 70, 38, 6, 6, 2, Ink);
Caption(2, TEXT("山海之间"), 98, 21, 146, 23, Cream, true);
Caption(2, TEXT("S H A N H A I   B E T W E E N"), 247, 33, 248, 10, Pale);
Caption(2, TEXT("中国公路模拟  /  线路选择"), 748, 31, 260, 12, Pale, true, 1);
Caption(2, TEXT("营运资金"), 1110, 32, 90, 12, Pale);
Caption(2, TEXT("¥ ") + FText::AsNumber(U.Money).ToString(), 1362, 22, 165, 20, Amber, true, 1);
Box(L0+1, 64,88,684,520,18,AtlasInk,Edge,1);
Box(L0+1, 776,88,316,222,16,AtlasInk,Edge,1);
Caption(5, TEXT("中国公路网"), 88, 102, 195, 21, Cream, true);
Caption(5, TEXT("全国概览   /   游戏线路示意"), 724, 114, 260, 11, Pale, false, 1);
Caption(5, TEXT("川渝陕  /  区域放大"), 794, 99, 215, 12, Cream, true);
Caption(5, TEXT("N ↑"), 1074, 100, 48, 11, Pale, true, 1);
for (int32 I=0; I<11; ++I) Box(L0+1, 106+60*I,149,1,409,0,SR(114,191,200,.07f));
for (int32 I=0; I<8; ++I) Box(L0+1, 86,156+56*I,640,1,0,SR(114,191,200,.07f));
{
    TArray<FSlateVertex> Verts;
    TArray<SlateIndex> Indices;
    const auto& Transform = AllottedGeometry.GetAccumulatedRenderTransform();
    Verts.Reserve(UE_ARRAY_COUNT(ShanhaiAtlas::Points)/2);
    for (int32 I=0; I<static_cast<int32>(UE_ARRAY_COUNT(ShanhaiAtlas::Points)/2); ++I)
    {
        const FVector2f P = VertexAt(I);
        const float Weight = FMath::Clamp((P.Y-148.f)/410.f, 0.f, 1.f);
        const FColor Fill = FMath::Lerp(SR(34,66,81), SR(19,57,60), Weight).ToFColorSRGB();
        Verts.Add(FSlateVertex::Make<ESlateVertexRounding::Disabled>(Transform, FVector2f(L.Ox,L.Oy) + P * Scale, FVector2f(.5f,.5f), Fill));
    }
    for (uint16 I : ShanhaiAtlas::Triangles) Indices.Add(I);
    const auto Handle = FSlateApplication::Get().GetRenderer()->GetResourceHandle(*FCoreStyle::Get().GetBrush("WhiteBrush"), FVector2f(1,1), 1.f);
    FSlateDrawElement::MakeCustomVerts(OutDrawElements,L0+2,Handle,Verts,Indices,nullptr,0,0);
}
Lines(ShanhaiAtlas::Provinces,3,SR(118,171,177,.42f),.9f);
Lines(ShanhaiAtlas::DetailProvinces,3,SR(119,172,176,.36f),1.05f);
Lines(ShanhaiAtlas::Rivers,3,SR(75,163,210,.75f),1.25f);
Lines(ShanhaiAtlas::DetailRivers,3,SR(66,149,196,.57f),1.3f);
Lines(ShanhaiAtlas::Shore,4,SR(129,204,208,.86f),1.5f);
for (int32 I=0; I<2; ++I)
{
    const auto Col = Links[I];
    const auto RouteInk = [&](const auto& Stream)
    {
        Lines(Stream,5,WithA(Col,.24f),U.WorldRouteHover == I ? 12.f : 8.f);
        Lines(Stream,6,Col,U.WorldRouteHover == I ? 4.2f : 2.8f);
    };
    if (I==0) { RouteInk(ShanhaiAtlas::G65); RouteInk(ShanhaiAtlas::DetailG65); }
    else { RouteInk(ShanhaiAtlas::G85); RouteInk(ShanhaiAtlas::DetailG85); }
    Box(L0+5, 88+145*I,582,19,3,1.5f,Col);
    Caption(6, I==0?TEXT("G65  渝陕"):TEXT("G85  成渝"),115+145*I,572,110,11,Col,true);
}
Caption(6,TEXT("Natural Earth   /   非导航地图"),724,573,278,10,Pale,false,1);
Caption(6,TEXT("G65"), 989,192,59,11,Links[0],true);
Caption(6,TEXT("G85"), 850,270,52,11,Links[1],true);
for (int32 I=0; I<3; ++I)
{
    const bool Selected = Sel==I;
    const FLinearColor Accent = Cities[I].Accent;
    for (int32 Pass=0; Pass<2; ++Pass)
    {
        const FVector2f P = ShanhaiAtlas::Center(I,Pass!=0);
        const FVector2f At = ShanhaiAtlas::Label(I,Pass!=0);
        if (Selected) Box(L0+7,P.X-12,P.Y-12,24,24,12*Scale,WithA(Accent,.3f),Accent,1.25f);
        Box(L0+8,P.X-6,P.Y-6,12,12,6*Scale,Accent,AtlasInk,2);
        Box(L0+8,At.X,At.Y,58,26,8,Selected?Accent:AtlasInk,Accent,1);
        Caption(9,Cities[I].Name,At.X+29,At.Y+2,54,12,Selected?Ink:Cream,true,.5f);
    }
}
const TCHAR* Labels[] = { TEXT("L  ·  每日挑战"), TEXT("C  ·  继续上次行程"), TEXT("G  ·  联运公司"), TEXT("O  ·  设置"), TEXT("P  ·  探索与成就") };
const TCHAR* Subs[] = { TEXT("每日 3 单"), TEXT("上次城市"), TEXT("车头·挂车·司机·账本"), TEXT("画质与音量"), TEXT("20 地标 · 35 成就") };
for (int32 I=0; I<5; ++I)
{
    const auto& A=WM.Side[I]; const float X=A.Min.X, Y=A.Min.Y;
    const bool Hot=U.WorldSideHover==I;
    Box(L0+2,X,Y,252,40,13,AtlasInk,Hot?Amber:Edge,1);
    Caption(3,Labels[I],X+15,Y+9,145,12,Hot?Amber:Cream,true);
    Caption(3,Subs[I],X+237,Y+11,86,10,Pale,false,1);
}
Caption(3,TEXT("城际高速"),776,324,168,15,Cream,true);
Caption(3,TEXT("点击线路直接启程"),1362,330,233,11,Pale,false,1);
for (int32 I=0; I<2 && I<Corrs.Num(); ++I)
{
    const auto& K=Corrs[I]; const auto& A=WM.Route[I];
    const auto* Start=ShanhaiWorld::FindCity(K.FromCity); const auto* End=ShanhaiWorld::FindCity(K.ToCity);
    const float X=A.Min.X,Y=A.Min.Y; const bool Hot=U.WorldRouteHover==I;
    Box(L0+2,X,Y,586,74,14,AtlasInk,Hot?Links[I]:Edge,1);
    Box(L0+3,X+15,Y+16,64,42,8,WithA(Links[I],.12f),WithA(Links[I],.52f),1);
    Caption(4,I?TEXT("G85"):TEXT("G65"),X+47,Y+23,60,14,Links[I],true,.5f);
    Caption(4,FString::Printf(TEXT("%s   →   %s"),Start?*Start->Name:TEXT(""),End?*End->Name:TEXT("")),X+98,Y+7,288,18,Cream,true);
    Caption(4,FString::Printf(TEXT("%s   ·   %.1f km   ·   %s"),*K.ShortName,K.BuiltKm,I?TEXT("大足、内江服务区"):TEXT("华蓥山隧道、嘉陵江特大桥")),X+98,Y+43,372,11,Pale);
    Caption(4,TEXT("出发  →"),X+562,Y+23,82,13,Links[I],true,1);
}
Box(L0+2,776,541,586,67,14,AtlasInk,WithA(Current.Accent,.5f),1);
Caption(3,Current.Name+TEXT("  /  ")+Current.Tagline,794,548,543,14,Current.Accent,true);
FString Districts;
for (const auto& District : Current.Districts) { if (!Districts.IsEmpty()) Districts+=TEXT("    /    "); Districts+=District.Name; if (Districts.Len()>=34) break; }
Caption(3,Districts,794,579,550,10.5f,Pale);
for (int32 I=0; I<3; ++I)
{
    const auto& City=Cities[I]; const auto& A=WM.Card[I]; const float X=A.Min.X,Y=A.Min.Y;
    const bool Hot=U.WorldHover==I || Sel==I;
    Box(L0+2,X,Y,422,220,17,AtlasInk,Hot?City.Accent:Edge,Hot?2.f:1.f);
    Box(L0+3,X+24,Y+21,46,46,12,WithA(City.Accent,.14f),City.Accent,1);
    Caption(4,City.Badge,X+47,Y+26,42,20,City.Accent,true,.5f);
    Caption(4,City.Name,X+84,Y+11,180,30,Cream,true);
    Caption(4,City.EnName,X+398,Y+32,148,10,Pale,false,1);
    Caption(4,City.Tagline,X+24,Y+79,374,15,City.Accent,true);
    Caption(4,City.HeroLine,X+24,Y+110,374,11,Pale);
    Caption(4,City.PlayKm,X+24,Y+141,275,11,Cream);
    Caption(4,TEXT("启程  →"),X+398,Y+140,86,12,Hot?City.Accent:Pale,true,1);
    float CX=X+24;
    for (const auto& Mechanic : City.Mechanics)
    {
        Box(L0+3,CX,Y+176,118,26,9,WithA(City.Accent,.10f),WithA(City.Accent,.36f),1);
        Caption(4,Mechanic,CX+59,Y+180,112,10,Cream,true,.5f);
        CX+=126; if (CX+118>X+401) break;
    }
}
Caption(3,TEXT("A / D  选择城市     ·     Enter  出发     ·     1 重庆 / 2 西安 / 3 成都     ·     点击地图定位城市"),64,865,1250,11,Pale);
