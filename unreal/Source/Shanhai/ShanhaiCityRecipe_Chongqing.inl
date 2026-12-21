// M4 world recipe — 重庆 (Chongqing)
// One city recipe. Edit freely (districts / theme bands / landmarks / stops / river bands); the generator and
// streamer are data-driven. See docs/WORLD_CORE_NOTES.md §5 (schema + how to grow a city to XL-A).
inline FShanhaiCityRecipe ShanhaiBuildRecipeChongqing()
{
	using namespace ShanhaiRecipes;
	FShanhaiCityRecipe C;
	C.Id = TEXT("chongqing"); C.Name = TEXT("重庆"); C.EnName = TEXT("CHONGQING"); C.Badge = TEXT("渝");
	C.Tagline = TEXT("8D 山城 · 两江夜景"); C.Province = TEXT("山城 · 长江与嘉陵江交汇");
	C.HeroLine = TEXT("从解放碑的霓虹里出发，沿嘉陵江一路开出城。");
	C.PlayKm = TEXT("约 1.8 km 测试街区");
	C.MapPos = FVector2D(0.42f, 0.62f);
	C.Seed = 20261222; C.DefaultWeather = 0; C.SignSet = 0; C.bExitDirection = true; C.SpawnS = 24.f;
	C.DropStopId = TEXT("cq_nanbinlu"); C.StartStopId = TEXT("cq_warehouse"); C.HubStopId = TEXT("cq_warehouse");
	C.Accent = FLinearColor(1.0f, 0.56f, 0.24f);
	{
		FShanhaiRoadSpline R = MkRoad(TEXT("cq_jiefangbei_ave"), TEXT("解放碑大道 → 嘉陵江滨"), {
			{0,60},{0,140},{10,230},{30,320},{36,410},{18,500},{-16,580},{-42,670},{-46,760},{-26,850},{8,930},{38,1010},
			{46,1100},{32,1190},{6,1270},{-24,1350},{-42,1440},{-34,1530},{-8,1610},{16,1700},{22,1780} });
		R.Theme = TEXT("dense"); R.HalfWidth = 8.6f; R.Sidewalk = 4.9f; R.Lanes = 4; R.SpeedLimit = 50.f;
		R.BuildDensity = 0.96f; R.BuildMinH = 13.f; R.BuildMaxH = 36.f; R.Setback = 13.9f; R.SkylineDensity = 0.85f;
		R.LampSpacing = 30.f; R.TreeSpacing = 18.f; R.PedDensity = 0.75f; R.VehDensity = 0.55f;
		C.Roads.Add(R);
	}
	C.RiverS0 = 790.f; C.RiverS1 = 1745.f; C.RiverLat = -60.f; C.RiverWidth = 110.f;
	C.Crossings = { 424.f, 900.f, 1396.f };
	C.ThemeBands = { MkBand(-1, 432.f, 648.f, TEXT("old")) };
	C.Districts = {
		MkDistrict(TEXT("cq_jfb"), TEXT("解放碑商圈"), 0.f, 400.f, FLinearColor(1.0f, 0.62f, 0.25f), TEXT("山城中心 · 摩天楼与霓虹招牌")),
		MkDistrict(TEXT("cq_hyd"), TEXT("洪崖洞 · 嘉陵江"), 400.f, 820.f, FLinearColor(1.0f, 0.44f, 0.22f), TEXT("吊脚楼夜景 · 江畔老街")),
		MkDistrict(TEXT("cq_ctm"), TEXT("朝天门 · 来福士"), 820.f, 1260.f, FLinearColor(0.35f, 0.82f, 0.86f), TEXT("两江交汇 · 水晶连廊")),
		MkDistrict(TEXT("cq_nbl"), TEXT("南滨路 · 出城口"), 1260.f, 1773.f, FLinearColor(0.98f, 0.78f, 0.42f), TEXT("滨江夜景 · 渝陕高速入口")),
	};
	C.Landmarks = {
		MkLm(TEXT("cq_jiefangbei"), TEXT("解放碑"), TEXT("chongqing"), 252.f, 37.f, 0.f, 16.f),
		MkLm(TEXT("cq_hongyadong"), TEXT("洪崖洞"), TEXT("chongqing"), 575.f, -48.f, 0.f, 20.f),
		MkLm(TEXT("cq_libazi"), TEXT("李子坝轻轨穿楼"), TEXT("chongqing"), 762.f, 43.f, 0.f, 16.f),
		MkLm(TEXT("cq_chaotianmen"), TEXT("来福士 · 朝天门"), TEXT("chongqing"), 1015.f, -56.f, 0.f, 22.f),
		MkLm(TEXT("cq_suodao"), TEXT("长江索道 · 东水门大桥"), TEXT("chongqing"), 1350.f, -54.f, 0.f, 18.f),
		MkLm(TEXT("cq_panlong"), TEXT("盘龙 · 黄桷湾立交"), TEXT("chongqing"), 1660.f, 54.f, 0.f, 16.f),
	};
	C.Stops = {
		MkStop(TEXT("cq_warehouse"), TEXT("山城中心仓"), TEXT("depot"), 46.f, 12.2f, TEXT("cq_jfb"), TEXT(""), 22.f),
		MkStop(TEXT("cq_jiefangbei"), TEXT("解放碑步行街"), TEXT("delivery"), 232.f, 11.5f, TEXT("cq_jfb")),
		MkStop(TEXT("cq_ciqikou"), TEXT("磁器口古镇"), TEXT("pickup"), 420.f, 11.5f, TEXT("cq_hyd")),
		MkStop(TEXT("cq_hongyadong"), TEXT("洪崖洞"), TEXT("pickup"), 560.f, 11.5f, TEXT("cq_hyd"), TEXT("cq_hongyadong")),
		MkStop(TEXT("cq_libazi"), TEXT("李子坝"), TEXT("delivery"), 762.f, 11.5f, TEXT("cq_hyd"), TEXT("cq_libazi")),
		MkStop(TEXT("cq_chaotianmen"), TEXT("朝天门 · 来福士"), TEXT("delivery"), 1012.f, 11.5f, TEXT("cq_ctm"), TEXT("cq_chaotianmen")),
		MkStop(TEXT("cq_guanyinqiao"), TEXT("观音桥商圈"), TEXT("pickup"), 1132.f, 11.5f, TEXT("cq_ctm")),
		MkStop(TEXT("cq_ranch"), TEXT("火锅生鲜仓"), TEXT("pickup"), 1300.f, 12.0f, TEXT("cq_nbl")),
		MkStop(TEXT("cq_nanbinlu"), TEXT("南滨路"), TEXT("delivery"), 1590.f, 11.5f, TEXT("cq_nbl")),
	};
	C.LocalCargo = { TEXT("火锅生鲜"), TEXT("重庆小面"), TEXT("涪陵榨菜"), TEXT("夜宵鲜配"), TEXT("家电百货") };
	C.Mechanics = { TEXT("山城坡道"), TEXT("两江夜景急送"), TEXT("火锅生鲜冷链") };
	C.Blurb = TEXT("立体山城：连续坡道与急弯、两江夜景限时急送、火锅生鲜短时多站冷链。");
	return C;
}
