// M4 world recipe — 成都 (Chengdu) — XL-A
// One city recipe. Edit freely (districts / theme bands / landmarks / stops / river bands); the generator and
// streamer are data-driven. See docs/WORLD_CORE_NOTES.md §1b / §4 and docs/CITY_CHENGDU_M4.md.
//
// XL-A layout (city-chengdu): 26.89 km / 130 control points / 8 districts / 32 stops / 8 landmarks.
// The arterial is a continuous "绿道环线" serpentine: eight 2.1 km east-west rows joined by seven 180° hairpin
// loops (R=450 m) sweeping south from the 成渝高速 portal at (-3800, 900) through the whole city to the hub at
// the south end. Measured: min curve radius 69.0 m, no self-intersection (rows are 900 m apart).
// bExitDirection=false (portal -> hub). Roads[0].Control[0] MUST stay (-3800,900) — shared with ShanhaiCorridors.inl.
inline FShanhaiCityRecipe ShanhaiBuildRecipeChengdu()
{
	using namespace ShanhaiRecipes;
	FShanhaiCityRecipe C;
	C.Id = TEXT("chengdu"); C.Name = TEXT("成都"); C.EnName = TEXT("CHENGDU"); C.Badge = TEXT("川");
	C.Tagline = TEXT("天府之国 · 巴适慢生活"); C.Province = TEXT("成都平原 · 锦江穿城");
	C.HeroLine = TEXT("从熊猫基地的竹林出发，穿过宽窄巷子与锦里，沿锦江夜色开进春熙路的灯火，直抵环球中心。");
	C.PlayKm = TEXT("约 26.9 km · 8 街区 · 32 停靠点");
	C.MapPos = FVector2D(0.2f, 0.46f);
	C.Seed = 20261224; C.DefaultWeather = 0; C.SignSet = 2; C.bExitDirection = false; C.SpawnS = 24.f;
	C.DropStopId = TEXT("cd_warehouse"); C.StartStopId = TEXT("cd_panda"); C.HubStopId = TEXT("cd_warehouse");
	// XL-A targets: road>=20 km, districts>=6, street buildings 500-650 (lead 04:08 visual-QA round), stops 25-40, 8 landmarks.
	C.TargetRoadKm = 20.f; C.TargetDistricts = 6; C.TargetBuildingsMin = 500; C.TargetBuildingsMax = 650; C.TargetStopsMin = 25; C.TargetStopsMax = 40;
	C.Accent = FLinearColor(0.45f, 0.86f, 0.62f);
	{
		FShanhaiRoadSpline R = MkRoad(TEXT("cd_tianfu_ave"), TEXT("天府大道 · 锦江绿道环线"), {
			{-3800,900},{-4008.5,907},{-4213,947.7},{-4420.3,950.9},{-4624.7,909.1},{-4833,900},
			{-5041.5,905.2},{-5246.4,944.3},{-5453.5,953.7},{-5657.9,911.6},{-5866,900},{-6070.3,866.5},
			{-6238.7,746.3},{-6335.4,563.5},{-6340.2,356.8},{-6252,169.7},{-6089.5,41.8},{-5886.9,-0},
			{-5678.6,-10},{-5475.7,-58.2},{-5268.9,-57},{-5065.9,-9.2},{-4857.6,-0},{-4649.2,-7.2},
			{-4445.9,-53.6},{-4239.2,-61.3},{-4036.3,-12.5},{-3828.3,-0},{-3624.4,-35.7},{-3457.6,-158},
			{-3363.2,-342},{-3361,-548.8},{-3451.5,-734.7},{-3615.7,-860.5},{-3818.8,-900},{-4026.8,-887.6},
			{-4228,-832.6},{-4434.2,-835.6},{-4635.6,-889.7},{-4843.8,-900},{-5052.2,-891.6},{-5253.8,-838.9},
			{-5459.9,-829.8},{-5661,-885.2},{-5868.8,-900},{-6072.9,-934.6},{-6240.5,-1055.8},{-6336.1,-1239.2},
			{-6339.6,-1446},{-6250.3,-1632.5},{-6086.9,-1759.4},{-5884,-1800},{-5675.8,-1810.4},{-5472.9,-1858.8},
			{-5266.1,-1856.4},{-5063.1,-1808.8},{-4854.8,-1800},{-4646.4,-1807.5},{-4443.2,-1854.2},{-4236.4,-1860.7},
			{-4033.6,-1812},{-3825.5,-1800},{-3621.8,-1836.8},{-3455.8,-1960.1},{-3362.5,-2144.7},{-3361.6,-2351.5},
			{-3453.3,-2536.9},{-3618.3,-2661.7},{-3821.6,-2700},{-4029.8,-2689.4},{-4233.5,-2644.2},{-4440.5,-2649.1},
			{-4644.4,-2692.8},{-4852.8,-2700},{-5061.2,-2692.1},{-5265.1,-2647.9},{-5472.1,-2645.2},{-5675.8,-2690.3},
			{-5884,-2700},{-6086.9,-2740.6},{-6250.3,-2867.5},{-6339.6,-3054},{-6336.1,-3260.8},{-6240.5,-3444.2},
			{-6072.9,-3565.4},{-5868.8,-3600},{-5661,-3614.8},{-5459.9,-3670.2},{-5253.8,-3661.1},{-5052.2,-3608.4},
			{-4843.8,-3600},{-4635.6,-3610.3},{-4434.2,-3664.4},{-4228,-3667.4},{-4026.8,-3612.4},{-3818.8,-3600},
			{-3615.7,-3639.5},{-3451.5,-3765.3},{-3361,-3951.2},{-3363.2,-4158},{-3457.6,-4342},{-3624.4,-4464.3},
			{-3828.3,-4500},{-4036.3,-4487.5},{-4239.2,-4438.7},{-4445.9,-4446.4},{-4649.2,-4492.8},{-4857.6,-4500},
			{-5065.9,-4490.8},{-5268.9,-4443},{-5475.7,-4441.8},{-5678.6,-4490},{-5886.9,-4500},{-6089.5,-4541.8},
			{-6252,-4669.7},{-6340.2,-4856.8},{-6335.4,-5063.5},{-6238.7,-5246.3},{-6070.3,-5366.5},{-5866,-5400},
			{-5657.9,-5411.6},{-5453.5,-5453.7},{-5246.4,-5444.3},{-5041.5,-5405.2},{-4833,-5400},{-4624.7,-5409.1},
			{-4420.3,-5450.9},{-4213,-5447.7},{-4008.5,-5407},{-3800,-5400}
		});
		R.Theme = TEXT("mixed"); R.HalfWidth = 7.2f; R.Sidewalk = 3.4f; R.Lanes = 4; R.SpeedLimit = 50.f;
		// 观感第 2 轮: narrower 14.4 m carriageway + 3.4 m pavements -> building fronts at 11.0 m (Setback 11.0, edge 10.6);
		// denser street walls in the core, old-street scanned rows ~2.4 km, 3 water/green bands, TreeSpacing 11 m.
		R.BuildDensity = 0.09f; R.BuildMinH = 9.f; R.BuildMaxH = 24.f; R.Setback = 11.0f; R.SkylineDensity = 0.15f;
		R.LampSpacing = 30.f; R.TreeSpacing = 11.f; R.PedDensity = 0.60f; R.VehDensity = 0.55f;
		C.Roads.Add(R);
	}
	// 3 water/green bands, all on the left side (Lat<0): 锦江 安顺廊桥—九眼桥—合江亭 (row 5, S 18.33–19.53 km),
	// 浣花溪 杜甫草堂 (row 6, S 22.13–23.13 km) and 沙河绿道溪流 in 熊猫基地 (row 0, S 0.50–1.20 km, 20 m wide).
	// The generator clears left-side lots/towers inside each band; 安顺廊桥 spans the 锦江 water (front 13.4 m off centreline).
	C.Rivers = {
		MkRiver(18331.3f, 19529.7f, -42.0f, 44.0f),
		MkRiver(22126.5f, 23125.4f, -36.0f, 26.0f),
		MkRiver(503.9f, 1199.1f, -36.0f, 20.0f),
	};
	// 16 zebra crossings + signals (two per district; kept clear of landmarks, old-street bands and stop bays).
	C.Crossings = { 451.9f, 1745.5f, 3909.1f, 5358.3f, 7633.7f, 8996.6f, 11011.9f, 12443.7f, 14546.9f, 15979.0f, 18037.8f, 19581.9f, 21650.1f, 23099.4f, 25184.1f, 26564.2f };
	// old-street scanned bands (Fab/Megascans S1–S3), 5 rows ~2.4 km total: 熊猫北郊林盘 / 宽窄巷子 (795 m) / 锦里 (810 m) /
	// 九眼桥酒吧街 (505 m) / 草堂院落 (140 m). LotGap 5 in kuanzhai/jinli/anshun keeps the scanned row continuous (~11.6 m/lot).
	C.ThemeBands = {
		MkBand(-1, 1319.9f, 1439.9f, TEXT("old")),
		MkBand(+1, 11259.7f, 11634.7f, TEXT("old")),
		MkBand(+1, 11724.7f, 11889.7f, TEXT("old")),
		MkBand(-1, 11379.7f, 11634.7f, TEXT("old")),
		MkBand(-1, 14864.8f, 15169.8f, TEXT("old")),
		MkBand(-1, 15259.8f, 15464.8f, TEXT("old")),
		MkBand(+1, 14914.8f, 15214.8f, TEXT("old")),
		MkBand(+1, 18488.6f, 18698.6f, TEXT("old")),
		MkBand(+1, 18803.6f, 19098.6f, TEXT("old")),
		MkBand(+1, 22091.9f, 22231.9f, TEXT("old")),
	};
	// 8 districts, S intervals continuous and covering [0, road length]. Each 2.82–3.54 km (one row + half hairpin each side).
	C.Districts = {
		MkDistrictT(TEXT("cd_panda"), TEXT("熊猫基地 · 北郊"), 0.0f, 2823.1f, FLinearColor(0.46f, 0.84f, 0.55f),
			TEXT("竹林与川西林盘 · 熊猫文旅起点"), TEXT("mixed"), 0.13f, 11.8f, 9.0f, 24.0f, 0.15f, 12.0f, 0.42f, 0.34f),
		MkDistrictT(TEXT("cd_chunxi"), TEXT("春熙路 · 太古里"), 2823.1f, 6366.2f, FLinearColor(0.96f, 0.62f, 0.36f),
			TEXT("现代商圈 · 太古里与 IFS 霓虹"), TEXT("modern"), 0.13f, 11.0f, 16.0f, 42.0f, 0.50f, 1.0f, 0.98f, 0.78f),
		MkDistrictT(TEXT("cd_tianfu"), TEXT("天府广场 · 盐市口"), 6366.2f, 9908.5f, FLinearColor(0.40f, 0.82f, 0.92f),
			TEXT("城市中轴 · 双子塔与盐市口烟火"), TEXT("modern"), 0.09f, 11.0f, 16.0f, 44.0f, 0.50f, 1.0f, 0.96f, 0.74f),
		MkDistrictT(TEXT("cd_kuanzhai"), TEXT("宽窄巷子 · 少城"), 9908.5f, 13442.9f, FLinearColor(0.94f, 0.74f, 0.42f),
			TEXT("青砖黛瓦 · 少城茶香与川西院落"), TEXT("mixed"), 0.06f, 11.0f, 9.0f, 24.0f, 0.22f, 5.0f, 0.94f, 0.55f),
		MkDistrictT(TEXT("cd_jinli"), TEXT("锦里 · 武侯祠"), 13442.9f, 16977.6f, FLinearColor(0.96f, 0.50f, 0.32f),
			TEXT("红墙古街 · 三国文脉与锦里灯火"), TEXT("mixed"), 0.04f, 11.0f, 9.0f, 22.0f, 0.20f, 5.0f, 0.92f, 0.55f),
		MkDistrictT(TEXT("cd_anshun"), TEXT("安顺廊桥 · 九眼桥"), 16977.6f, 20519.9f, FLinearColor(1.00f, 0.56f, 0.34f),
			TEXT("锦江夜色 · 廊桥与九眼桥酒吧街"), TEXT("mixed"), 0.07f, 11.0f, 11.0f, 30.0f, 0.34f, 5.0f, 0.90f, 0.62f),
		MkDistrictT(TEXT("cd_dufu"), TEXT("杜甫草堂 · 浣花溪"), 20519.9f, 24063.1f, FLinearColor(0.52f, 0.80f, 0.50f),
			TEXT("园林水带 · 茅屋竹林与诗圣草堂"), TEXT("mixed"), 0.09f, 12.0f, 8.0f, 20.0f, 0.15f, 10.0f, 0.60f, 0.38f),
		MkDistrictT(TEXT("cd_global"), TEXT("环球中心 · 高新南"), 24063.1f, 26900.0f, FLinearColor(0.36f, 0.78f, 0.94f),
			TEXT("出城段 · 环球中心与高新南天际线"), TEXT("modern"), 0.09f, 11.0f, 18.0f, 46.0f, 0.50f, 1.0f, 0.90f, 0.74f),
	};
	// 8 landmarks (canonical slugs; aliases in ShanhaiWorld.cpp::LandmarkAliases: cd_anshun≈cd_anlan_bridge,
	// cd_caotang≈cd_dufu, cd_global≈cd_global_center). Placed at each row midpoint, facing the road; Gap reserves the
	// street-front forecourt on the landmark side. Round-2 joined GLBs have CENTERED origins; front edge = yFront*Scale,
	// so Lat = 12.5 + yFront*Scale keeps the facade 2-4 m behind the pavement edge (13-15 m from centreline):
	// panda 108x88x15.8 yF42 @+51 Gap57 s.90 / chunxi 124x102x99 yF44 @+54 Gap64 s.90 / tianfu 160x148x241 yF74 @-70 Gap70 s.75 /
	// kuanzhai 56x152x23 yF72 @+85 Gap36 s1.0 (窄巷入口贴人行道，纵深 152 m 入街区) / jinli 54x128x16 yF50 @-61 Gap35 s.95 /
	// anlan 148x111x48 yF42 @-47 Gap68 s.80 (over 锦江 water) / dufu 88x76x15 yF34 @+44 Gap48 s.90 / global 260x199x105 yF84 @+73 Gap88 s.70.
	C.Landmarks = {
		MkLm(TEXT("cd_panda"), TEXT("熊猫基地"), TEXT("chengdu"), 1059.9f, 51.0f, 0.f, 57.0f, 0.90f),
		MkLm(TEXT("cd_chunxi"), TEXT("春熙路 · 太古里"), TEXT("chengdu"), 4594.2f, 54.0f, 0.f, 64.0f, 0.90f),
		MkLm(TEXT("cd_tianfu"), TEXT("天府广场 · 双子塔"), TEXT("chengdu"), 8137.5f, -70.0f, 0.f, 70.0f, 0.75f),
		MkLm(TEXT("cd_kuanzhai"), TEXT("宽窄巷子"), TEXT("chengdu"), 11679.7f, 85.0f, 0.f, 36.0f, 1.00f),
		MkLm(TEXT("cd_jinli"), TEXT("锦里 · 武侯祠"), TEXT("chengdu"), 15214.8f, -61.0f, 0.f, 35.0f, 0.95f),
		MkLm(TEXT("cd_anshun"), TEXT("安顺廊桥 · 九眼桥"), TEXT("chengdu"), 18748.6f, -47.0f, 0.f, 68.0f, 0.80f),
		MkLm(TEXT("cd_caotang"), TEXT("杜甫草堂 · 浣花溪"), TEXT("chengdu"), 22291.9f, 44.0f, 0.f, 48.0f, 0.90f),
		MkLm(TEXT("cd_global"), TEXT("环球中心"), TEXT("chengdu"), 25826.3f, 73.0f, 0.f, 88.0f, 0.70f),
	};
	// Discovery radius must reach the road from the landmark centre (2D distance): |Lat| + 34 m, at least 60 m.
	for (FShanhaiLandmarkDef& L : C.Landmarks) { L.DiscoverRadius = FMath::Max(60.f, FMath::Abs(L.Lat) + 34.f); }
	// 32 stops, all right-hand side (Lat>0; 10.1 m = 2.9 m outside the 7.2 m kerb, depot 10.6 m). 10 legacy ids kept
	// unchanged (cd_panda / cd_caotang / cd_ranch / cd_kuanzhai / cd_jinli / cd_anshun / cd_jiuyanqiao / cd_chunxi /
	// cd_tianfu / cd_warehouse) + 22 new cd_* ids.
	C.Stops = {
		MkStop(TEXT("cd_panda"), TEXT("熊猫基地"), TEXT("pickup"), 151.8f, 10.1f, TEXT("cd_panda"), TEXT("cd_panda")),
		MkStop(TEXT("cd_panda_visitor"), TEXT("熊猫基地游客中心"), TEXT("pickup"), 1047.9f, 10.1f, TEXT("cd_panda"), TEXT("cd_panda")),
		MkStop(TEXT("cd_panda_bamboo"), TEXT("熊猫竹韵文创"), TEXT("delivery"), 1303.2f, 10.1f, TEXT("cd_panda"), TEXT("cd_panda")),
		MkStop(TEXT("cd_ranch"), TEXT("蓉城火锅仓"), TEXT("pickup"), 3717.4f, 10.4f, TEXT("cd_chunxi"), TEXT(""), 20.f),
		MkStop(TEXT("cd_taikooli"), TEXT("太古里"), TEXT("pickup"), 4012.5f, 10.1f, TEXT("cd_chunxi"), TEXT("cd_chunxi")),
		MkStop(TEXT("cd_ifs"), TEXT("春熙路 IFS"), TEXT("pickup"), 4298.6f, 10.1f, TEXT("cd_chunxi"), TEXT("cd_chunxi")),
		MkStop(TEXT("cd_chunxi"), TEXT("春熙路 · 太古里"), TEXT("delivery"), 4594.2f, 10.1f, TEXT("cd_chunxi"), TEXT("cd_chunxi")),
		MkStop(TEXT("cd_chunxi_food"), TEXT("春熙路小吃街"), TEXT("delivery"), 4872.5f, 10.1f, TEXT("cd_chunxi"), TEXT("cd_chunxi")),
		MkStop(TEXT("cd_taikoo"), TEXT("大慈寺 · 太古里北"), TEXT("pickup"), 5167.3f, 10.1f, TEXT("cd_chunxi"), TEXT("cd_chunxi")),
		MkStop(TEXT("cd_hotpot"), TEXT("老码头火锅"), TEXT("delivery"), 5462.7f, 10.1f, TEXT("cd_chunxi"), TEXT("")),
		MkStop(TEXT("cd_tianfu_square"), TEXT("天府广场 · 盐市口"), TEXT("delivery"), 7754.4f, 10.1f, TEXT("cd_tianfu"), TEXT("cd_tianfu")),
		MkStop(TEXT("cd_tianfu"), TEXT("天府广场"), TEXT("pickup"), 8137.5f, 10.1f, TEXT("cd_tianfu"), TEXT("cd_tianfu")),
		MkStop(TEXT("cd_renminpark"), TEXT("人民公园"), TEXT("pickup"), 8415.8f, 10.1f, TEXT("cd_tianfu"), TEXT("")),
		MkStop(TEXT("cd_teahouse"), TEXT("鹤鸣茶社"), TEXT("delivery"), 8693.1f, 10.1f, TEXT("cd_tianfu"), TEXT("")),
		MkStop(TEXT("cd_shaocheng"), TEXT("少城片区"), TEXT("pickup"), 11305.5f, 10.1f, TEXT("cd_kuanzhai"), TEXT("cd_kuanzhai")),
		MkStop(TEXT("cd_kuanzhai"), TEXT("宽窄巷子"), TEXT("pickup"), 11679.7f, 10.1f, TEXT("cd_kuanzhai"), TEXT("cd_kuanzhai")),
		MkStop(TEXT("cd_kuanzhai_lane"), TEXT("宽窄巷子 · 窄巷"), TEXT("delivery"), 11888.4f, 10.1f, TEXT("cd_kuanzhai"), TEXT("cd_kuanzhai")),
		MkStop(TEXT("cd_xichun"), TEXT("西村大院"), TEXT("pickup"), 12244.2f, 10.1f, TEXT("cd_kuanzhai"), TEXT("")),
		MkStop(TEXT("cd_wuhouci"), TEXT("武侯祠"), TEXT("pickup"), 14901.7f, 10.1f, TEXT("cd_jinli"), TEXT("cd_jinli")),
		MkStop(TEXT("cd_jinli"), TEXT("锦里 · 武侯祠"), TEXT("delivery"), 15214.8f, 10.1f, TEXT("cd_jinli"), TEXT("cd_jinli")),
		MkStop(TEXT("cd_jinli_street"), TEXT("锦里古街"), TEXT("delivery"), 15501.8f, 10.1f, TEXT("cd_jinli"), TEXT("cd_jinli")),
		MkStop(TEXT("cd_hejiangting"), TEXT("合江亭"), TEXT("pickup"), 18479.1f, 10.1f, TEXT("cd_anshun"), TEXT("cd_anshun")),
		MkStop(TEXT("cd_jiuyanqiao"), TEXT("九眼桥"), TEXT("pickup"), 18617.9f, 10.1f, TEXT("cd_anshun"), TEXT("cd_anshun")),
		MkStop(TEXT("cd_anshun"), TEXT("安顺廊桥"), TEXT("delivery"), 18748.6f, 10.1f, TEXT("cd_anshun"), TEXT("cd_anshun")),
		MkStop(TEXT("cd_jiuyanqiao_bar"), TEXT("九眼桥酒吧街"), TEXT("delivery"), 18940.1f, 10.1f, TEXT("cd_anshun"), TEXT("cd_anshun")),
		MkStop(TEXT("cd_jingjiang"), TEXT("锦江绿道"), TEXT("pickup"), 19200.6f, 10.1f, TEXT("cd_anshun"), TEXT("")),
		MkStop(TEXT("cd_dufu_cottage"), TEXT("杜甫草堂 · 茅屋"), TEXT("pickup"), 22065.9f, 10.1f, TEXT("cd_dufu"), TEXT("cd_caotang")),
		MkStop(TEXT("cd_caotang"), TEXT("杜甫草堂"), TEXT("delivery"), 22291.9f, 10.1f, TEXT("cd_dufu"), TEXT("cd_caotang")),
		MkStop(TEXT("cd_huanhuaxi"), TEXT("浣花溪公园"), TEXT("delivery"), 22543.9f, 10.1f, TEXT("cd_dufu"), TEXT("cd_caotang")),
		MkStop(TEXT("cd_gaoxin"), TEXT("高新南区"), TEXT("delivery"), 25296.2f, 10.1f, TEXT("cd_global"), TEXT("")),
		MkStop(TEXT("cd_global_mall"), TEXT("环球中心"), TEXT("pickup"), 25826.3f, 10.1f, TEXT("cd_global"), TEXT("cd_global")),
		MkStop(TEXT("cd_warehouse"), TEXT("蓉城配送中心"), TEXT("depot"), 26774.8f, 10.6f, TEXT("cd_global"), TEXT(""), 22.f),
	};
	C.LocalCargo = { TEXT("川味火锅"), TEXT("串串鲜配"), TEXT("盖碗茶"), TEXT("熊猫文创"), TEXT("早茶点心") };
	C.Mechanics = { TEXT("川西平原绿道环线"), TEXT("川味美食专送"), TEXT("熊猫文旅线") };
	C.Blurb = TEXT("天府成都：26.9 km 绿道环线串起 8 大街区——熊猫基地的竹林、春熙路与太古里的霓虹、天府广场双子塔、宽窄巷子与锦里老街、安顺廊桥与九眼桥的锦江夜色、杜甫草堂浣花溪，最后开进环球中心；川味美食多停靠、熊猫文旅打卡线。");
	// M5 global elevation: 1.8 m .. 9.0 m gentle basin undulation (西安/成都 0-10 m target). Portal (S=0) = 4.0 m
	// connects to the 成渝 corridor's Chengdu end; hub (S=26.9 km) = 2.2 m. Knots are (S metres, Z metres).
	C.ElevKnots = MkElev({
		{0,4.0f},{3000,2.2f},{6000,3.8f},{9000,6.2f},{12000,4.6f},{15000,7.6f},{18000,9.0f},{21000,5.8f},
		{24000,8.0f},{26890,2.2f},
	});
	return C;
}
