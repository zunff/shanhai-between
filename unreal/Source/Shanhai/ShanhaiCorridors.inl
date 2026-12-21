// M4 world recipes — inter-city corridors (渝陕 / 成渝). Corridor road control points must start/end exactly at the
// adjacent city portals (see docs/WORLD_CORE_NOTES.md §5). Features use local S ranges; see the header for kinds.
inline TArray<FShanhaiCorridorRecipe> ShanhaiBuildCorridorRecipes()
{
	using namespace ShanhaiRecipes;
	TArray<FShanhaiCorridorRecipe> Out;

	// Corridor roads are dual-carriageway highways: no street-front lots, sparse lamps, hills terrain, theme "highway".
	auto HighwayRoad = [](const TCHAR* Id, const TCHAR* Name, std::initializer_list<FVector2D> Control)
	{
		FShanhaiRoadSpline R = MkRoad(Id, Name, Control);
		R.Theme = TEXT("highway"); R.HalfWidth = 8.6f; R.Sidewalk = 2.6f; R.Lanes = 4; R.SpeedLimit = 100.f;
		R.BuildDensity = 0.f; R.BuildMinH = 0.f; R.BuildMaxH = 0.f; R.Setback = 16.f; R.SkylineDensity = 0.25f;
		R.LampSpacing = 46.f; R.TreeSpacing = 0.f; R.PedDensity = 0.f; R.VehDensity = 0.f; R.bHighway = true;
		return R;
	};

	{
	FShanhaiCorridorRecipe C;
		C.Id = TEXT("chongqing_xian"); C.Name = TEXT("渝陕高速 G65"); C.ShortName = TEXT("渝陕线");
		C.FromCity = TEXT("chongqing"); C.ToCity = TEXT("xian");
		C.TargetKm = 22.f; C.BuiltKm = 4.6f; C.TerrainTheme = TEXT("hills");
		C.Seed = 20261225; C.DefaultWeather = 0; C.Accent = FLinearColor(0.38f, 0.82f, 0.90f);
		C.Roads.Add(HighwayRoad(TEXT("yx_expressway"), TEXT("渝陕高速 G65"), {
			{22,1780},{24,1860},{30,1960},{40,2080},{64,2220},{110,2380},{180,2560},{270,2760},{360,2980},{430,3200},{470,3420},{490,3640},
			{520,3860},{580,4080},{680,4280},{820,4460},{980,4610},{1140,4750},{1270,4920},{1360,5120},{1400,5340},{1410,5560},{1420,5760},
			{1440,5900},{1450,6000} }));
		C.Features = {
			MkFeature(TEXT("cor_yushan_gantry_0"), TEXT("渝陕高速"), TEXT("gantry"), 64.f, 64.f),
			MkFeature(TEXT("cor_yushan_sa"), TEXT("渝北服务区"), TEXT("service"), 500.f, 690.f, 22.f),
			MkFeature(TEXT("cor_yushan_tunnel"), TEXT("华蓥山隧道"), TEXT("tunnel"), 1280.f, 1500.f),
			MkFeature(TEXT("cor_yushan_bridge"), TEXT("嘉陵江特大桥"), TEXT("bridge"), 2140.f, 2400.f),
			MkFeature(TEXT("cor_lintong"), TEXT("临潼服务区"), TEXT("service"), 3550.f, 3840.f, 22.f),
			MkFeature(TEXT("cor_lintong_terracotta"), TEXT("兵马俑（临潼）"), TEXT("landmark"), 3700.f, 3720.f, 66.f, TEXT("xa_bingmayong"), TEXT("xian"), 0.f, 1.f),
			MkFeature(TEXT("cor_yushan_gantry_1"), TEXT("陕界 · 西安"), TEXT("gantry"), 4200.f, 4200.f),
		};
		C.Stops = {
			MkStop(TEXT("cor_yushan_sa"), TEXT("渝北服务区"), TEXT("service"), 604.f, 12.0f, TEXT(""), TEXT(""), 20.f),
			MkStop(TEXT("cor_yushan_lintong"), TEXT("临潼服务区"), TEXT("service"), 3690.f, 12.0f, TEXT(""), TEXT(""), 20.f),
		};
		C.Blurb = TEXT("重庆 → 西安：渝北服务区、华蓥山隧道、嘉陵江特大桥、临潼服务区（兵马俑）、陕界。");
		Out.Add(C);
	}

	{
	FShanhaiCorridorRecipe C;
		C.Id = TEXT("chengdu_chongqing"); C.Name = TEXT("成渝高速 G85"); C.ShortName = TEXT("成渝线");
		C.FromCity = TEXT("chengdu"); C.ToCity = TEXT("chongqing");
		C.TargetKm = 20.f; C.BuiltKm = 7.2f; C.TerrainTheme = TEXT("basin");
		C.Seed = 20261226; C.DefaultWeather = 0; C.Accent = FLinearColor(0.50f, 0.86f, 0.60f);
		C.Roads.Add(HighwayRoad(TEXT("cy_expressway"), TEXT("成渝高速 G85"), {
			{-3800,900},{-3700,905},{-3560,920},{-3380,960},{-3160,1030},{-2900,1150},{-2620,1330},{-2340,1570},{-2060,1860},{-1800,2190},
			{-1540,2540},{-1280,2890},{-1020,3220},{-760,3520},{-480,3750},{-200,3880},{40,3860},{150,3680},{90,3400},{50,3100},{30,2780},
			{20,2450},{22,2100},{22,1780} }));
		C.Features = {
			MkFeature(TEXT("cor_chengyu_gantry_0"), TEXT("成渝高速"), TEXT("gantry"), 70.f, 70.f),
			MkFeature(TEXT("cor_chengyu_sa"), TEXT("大足服务区"), TEXT("service"), 2080.f, 2320.f, 22.f),
			MkFeature(TEXT("cor_chengyu_bridge"), TEXT("沱江特大桥"), TEXT("bridge"), 3080.f, 3350.f),
			MkFeature(TEXT("cor_chengyu_tunnel"), TEXT("缙云山隧道"), TEXT("tunnel"), 4300.f, 4540.f),
			MkFeature(TEXT("cor_chengyu_gantry_1"), TEXT("重庆 · 绕城"), TEXT("gantry"), 6900.f, 6900.f),
		};
		C.Stops = {
			MkStop(TEXT("cor_chengyu_sa"), TEXT("大足服务区"), TEXT("service"), 2204.f, 12.0f, TEXT(""), TEXT(""), 20.f),
		};
		C.Blurb = TEXT("成都 → 重庆：大足服务区、沱江特大桥、缙云山隧道，穿越川中丘陵进入山城。");
		Out.Add(C);
	}

	return Out;
}
