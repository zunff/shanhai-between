// M4 world recipe — 成都 (Chengdu)
// One city recipe. Edit freely (districts / theme bands / landmarks / stops / river bands); the generator and
// streamer are data-driven. See docs/WORLD_CORE_NOTES.md §5 (schema + how to grow a city to XL-A).
inline FShanhaiCityRecipe ShanhaiBuildRecipeChengdu()
{
	using namespace ShanhaiRecipes;
	FShanhaiCityRecipe C;
	C.Id = TEXT("chengdu"); C.Name = TEXT("成都"); C.EnName = TEXT("CHENGDU"); C.Badge = TEXT("川");
	C.Tagline = TEXT("天府平原 · 慢生活"); C.Province = TEXT("成都平原 · 锦江穿城");
	C.HeroLine = TEXT("从熊猫基地的竹林出发，穿过宽窄巷子与锦里，开进春熙路的夜色。");
	C.PlayKm = TEXT("约 1.5 km 入城段");
	C.MapPos = FVector2D(0.2f, 0.46f);
	C.Seed = 20261224; C.DefaultWeather = 0; C.SignSet = 2; C.bExitDirection = false; C.SpawnS = 24.f;
	C.DropStopId = TEXT("cd_warehouse"); C.StartStopId = TEXT("cd_panda"); C.HubStopId = TEXT("cd_warehouse");
	C.Accent = FLinearColor(0.45f, 0.86f, 0.62f);
	{
		FShanhaiRoadSpline R = MkRoad(TEXT("cd_tianfu_ave"), TEXT("天府大道 · 春熙路"), {
			{-3800,900},{-3830,960},{-3900,1010},{-4000,1040},{-4120,1050},{-4250,1050},{-4390,1050},{-4530,1040},{-4670,1030},
			{-4810,1010},{-4940,980},{-5060,960},{-5190,950} });
		R.Theme = TEXT("mixed"); R.HalfWidth = 8.6f; R.Sidewalk = 5.0f; R.Lanes = 4; R.SpeedLimit = 50.f;
		R.BuildDensity = 0.95f; R.BuildMinH = 10.f; R.BuildMaxH = 32.f; R.Setback = 13.9f; R.SkylineDensity = 0.68f;
		R.LampSpacing = 30.f; R.TreeSpacing = 15.f; R.PedDensity = 0.82f; R.VehDensity = 0.52f;
		C.Roads.Add(R);
	}
	C.RiverS0 = 690.f; C.RiverS1 = 1005.f; C.RiverLat = -52.f; C.RiverWidth = 46.f;
	C.Crossings = { 330.f, 680.f, 1000.f };
	C.ThemeBands = {
		MkBand(+1, 470.f, 640.f, TEXT("old")),
		MkBand(-1, 700.f, 840.f, TEXT("old")),
		MkBand(+1, 1000.f, 1330.f, TEXT("modern")),
		MkBand(-1, 1000.f, 1330.f, TEXT("modern")),
	};
	C.Districts = {
		MkDistrict(TEXT("cd_west"), TEXT("草堂 · 宽窄"), 0.f, 700.f, FLinearColor(0.56f, 0.82f, 0.52f), TEXT("竹林与川西院落 · 茶香慢生活")),
		MkDistrict(TEXT("cd_south"), TEXT("锦里 · 九眼桥"), 700.f, 1000.f, FLinearColor(1.0f, 0.56f, 0.30f), TEXT("红墙黛瓦 · 锦江夜色")),
		MkDistrict(TEXT("cd_cbd"), TEXT("春熙路 · 天府广场"), 1000.f, 1457.f, FLinearColor(0.40f, 0.84f, 0.86f), TEXT("现代商圈 · 双子塔霓虹")),
	};
	C.Landmarks = {
		MkLm(TEXT("cd_panda"), TEXT("熊猫基地"), TEXT("chengdu"), 166.f, 43.f, 0.f, 18.f),
		MkLm(TEXT("cd_caotang"), TEXT("杜甫草堂 · 浣花溪"), TEXT("chengdu"), 360.f, -42.f, 0.f, 16.f),
		MkLm(TEXT("cd_kuanzhai"), TEXT("宽窄巷子"), TEXT("chengdu"), 554.f, 31.f, 0.f, 13.f),
		MkLm(TEXT("cd_jinli"), TEXT("锦里 · 武侯祠"), TEXT("chengdu"), 770.f, -45.f, 0.f, 16.f),
		MkLm(TEXT("cd_anshun"), TEXT("安顺廊桥"), TEXT("chengdu"), 906.f, -45.f, 0.f, 14.f),
		MkLm(TEXT("cd_chunxi"), TEXT("春熙路 · 太古里"), TEXT("chengdu"), 1090.f, 44.f, 0.f, 18.f),
		MkLm(TEXT("cd_tianfu"), TEXT("天府广场 · 双子塔"), TEXT("chengdu"), 1225.f, -52.f, 0.f, 20.f),
		MkLm(TEXT("cd_global"), TEXT("环球中心"), TEXT("chengdu"), 1300.f, 56.f, 0.f, 20.f),
	};
	C.Stops = {
		MkStop(TEXT("cd_panda"), TEXT("熊猫基地"), TEXT("pickup"), 150.f, 11.5f, TEXT("cd_west"), TEXT("cd_panda")),
		MkStop(TEXT("cd_caotang"), TEXT("杜甫草堂"), TEXT("delivery"), 360.f, 11.5f, TEXT("cd_west"), TEXT("cd_caotang")),
		MkStop(TEXT("cd_ranch"), TEXT("蓉城火锅仓"), TEXT("pickup"), 430.f, 12.0f, TEXT("cd_west")),
		MkStop(TEXT("cd_kuanzhai"), TEXT("宽窄巷子"), TEXT("pickup"), 590.f, 11.5f, TEXT("cd_west"), TEXT("cd_kuanzhai")),
		MkStop(TEXT("cd_jinli"), TEXT("锦里 · 武侯祠"), TEXT("delivery"), 770.f, 11.5f, TEXT("cd_south"), TEXT("cd_jinli")),
		MkStop(TEXT("cd_anshun"), TEXT("安顺廊桥"), TEXT("delivery"), 902.f, 11.5f, TEXT("cd_south"), TEXT("cd_anshun")),
		MkStop(TEXT("cd_jiuyanqiao"), TEXT("九眼桥"), TEXT("pickup"), 966.f, 11.5f, TEXT("cd_south")),
		MkStop(TEXT("cd_chunxi"), TEXT("春熙路 · 太古里"), TEXT("delivery"), 1090.f, 11.5f, TEXT("cd_cbd"), TEXT("cd_chunxi")),
		MkStop(TEXT("cd_tianfu"), TEXT("天府广场"), TEXT("pickup"), 1226.f, 11.5f, TEXT("cd_cbd"), TEXT("cd_tianfu")),
		MkStop(TEXT("cd_warehouse"), TEXT("蓉城配送中心"), TEXT("depot"), 1348.f, 12.2f, TEXT("cd_cbd"), TEXT(""), 22.f),
	};
	C.LocalCargo = { TEXT("川味火锅"), TEXT("串串鲜配"), TEXT("盖碗茶"), TEXT("熊猫文创"), TEXT("早茶点心") };
	C.Mechanics = { TEXT("川西平原绿道环线"), TEXT("川味美食专送"), TEXT("熊猫文旅线") };
	C.Blurb = TEXT("天府成都：平原多弯绿道、川味美食多停靠专送、熊猫基地文旅打卡线。");
	return C;
}
