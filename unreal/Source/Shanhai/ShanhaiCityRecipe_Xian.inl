// M4 world recipe — 西安 (Xi'an)
// One city recipe. Edit freely (districts / theme bands / landmarks / stops / river bands); the generator and
// streamer are data-driven. See docs/WORLD_CORE_NOTES.md §5 (schema + how to grow a city to XL-A).
inline FShanhaiCityRecipe ShanhaiBuildRecipeXian()
{
	using namespace ShanhaiRecipes;
	FShanhaiCityRecipe C;
	C.Id = TEXT("xian"); C.Name = TEXT("西安"); C.EnName = TEXT("XI'AN"); C.Badge = TEXT("陕");
	C.Tagline = TEXT("十三朝古都 · 城墙与钟楼"); C.Province = TEXT("关中平原 · 渭水之南");
	C.HeroLine = TEXT("穿过永宁门，在钟鼓楼与回民街的灯火里驶向大雁塔。");
	C.PlayKm = TEXT("约 1.2 km 入城段");
	C.MapPos = FVector2D(0.66f, 0.24f);
	C.Seed = 20261223; C.DefaultWeather = 0; C.SignSet = 1; C.bExitDirection = false; C.SpawnS = 24.f;
	C.DropStopId = TEXT("xa_warehouse"); C.StartStopId = TEXT("xa_yongningmen"); C.HubStopId = TEXT("xa_warehouse");
	C.Accent = FLinearColor(0.96f, 0.78f, 0.42f);
	{
		FShanhaiRoadSpline R = MkRoad(TEXT("xa_changan_ave"), TEXT("长安大道 · 永宁门入城"), {
			{1450,6000},{1452,6070},{1440,6140},{1400,6210},{1330,6260},{1240,6290},{1140,6310},{1030,6330},{920,6350},{800,6370},
			{690,6390},{590,6410},{500,6430},{420,6450} });
		R.Theme = TEXT("tang"); R.HalfWidth = 8.6f; R.Sidewalk = 5.2f; R.Lanes = 4; R.SpeedLimit = 40.f;
		R.BuildDensity = 0.93f; R.BuildMinH = 8.f; R.BuildMaxH = 23.f; R.Setback = 14.1f; R.SkylineDensity = 0.38f;
		R.LampSpacing = 28.f; R.TreeSpacing = 16.f; R.PedDensity = 0.8f; R.VehDensity = 0.45f;
		C.Roads.Add(R);
	}
	C.RiverS0 = 0.f; C.RiverS1 = 1240.f; C.RiverLat = -50.f; C.RiverWidth = 14.f;
	C.Crossings = { 300.f, 690.f };
	C.ThemeBands = {
		MkBand(+1, 556.f, 726.f, TEXT("old")),
		MkBand(+1, 930.f, 1040.f, TEXT("old")),
		MkBand(+1, 700.f, 860.f, TEXT("modern")),
		MkBand(-1, 700.f, 860.f, TEXT("modern")),
	};
	C.Districts = {
		MkDistrict(TEXT("xa_gate"), TEXT("永宁门 · 城墙"), 0.f, 310.f, FLinearColor(0.94f, 0.72f, 0.40f), TEXT("灰砖城墙与护城河 · 入城第一眼")),
		MkDistrict(TEXT("xa_bell"), TEXT("钟鼓楼 · 回民街"), 310.f, 700.f, FLinearColor(1.0f, 0.52f, 0.28f), TEXT("晨钟暮鼓 · 青石老街与红灯笼")),
		MkDistrict(TEXT("xa_dayan"), TEXT("大雁塔 · 曲江"), 700.f, 1240.f, FLinearColor(0.98f, 0.84f, 0.52f), TEXT("唐风塔影 · 不夜城灯火")),
	};
	C.Landmarks = {
		MkLm(TEXT("xa_yongningmen"), TEXT("西安城墙 · 永宁门"), TEXT("xian"), 150.f, -40.f, 0.f, 24.f),
		MkLm(TEXT("xa_zhonglou"), TEXT("钟楼"), TEXT("xian"), 392.f, -35.f, 0.f, 15.f),
		MkLm(TEXT("xa_gulou"), TEXT("鼓楼"), TEXT("xian"), 462.f, 37.f, 0.f, 15.f),
		MkLm(TEXT("xa_huiminjie"), TEXT("回民街"), TEXT("xian"), 646.f, 31.f, 0.f, 13.f),
		MkLm(TEXT("xa_dayanta"), TEXT("大雁塔"), TEXT("xian"), 870.f, -46.f, 0.f, 20.f),
		MkLm(TEXT("xa_datangu"), TEXT("大唐不夜城"), TEXT("xian"), 985.f, 43.f, 0.f, 16.f),
		// 兵马俑（临潼）is hosted by the 渝陕 corridor at 临潼服务区 — S = -1 means "not placed by the city generator".
		MkLm(TEXT("xa_bingmayong"), TEXT("兵马俑（临潼）"), TEXT("xian"), -1.f, 0.f, 0.f, 0.f),
	};
	C.Stops = {
		MkStop(TEXT("xa_yongningmen"), TEXT("永宁门"), TEXT("delivery"), 104.f, 11.5f, TEXT("xa_gate"), TEXT("xa_yongningmen")),
		MkStop(TEXT("xa_zhonglou"), TEXT("钟楼"), TEXT("pickup"), 396.f, 11.5f, TEXT("xa_bell"), TEXT("xa_zhonglou")),
		MkStop(TEXT("xa_gulou"), TEXT("鼓楼"), TEXT("delivery"), 464.f, 11.5f, TEXT("xa_bell"), TEXT("xa_gulou")),
		MkStop(TEXT("xa_huiminjie"), TEXT("回民街"), TEXT("pickup"), 588.f, 11.5f, TEXT("xa_bell"), TEXT("xa_huiminjie")),
		MkStop(TEXT("xa_dayanta"), TEXT("大雁塔"), TEXT("delivery"), 870.f, 11.5f, TEXT("xa_dayan"), TEXT("xa_dayanta")),
		MkStop(TEXT("xa_datangu"), TEXT("大唐不夜城"), TEXT("pickup"), 988.f, 11.5f, TEXT("xa_dayan"), TEXT("xa_datangu")),
		MkStop(TEXT("xa_warehouse"), TEXT("长安物流园"), TEXT("depot"), 1146.f, 12.2f, TEXT("xa_dayan"), TEXT(""), 22.f),
		MkStop(TEXT("xa_linTong"), TEXT("临潼 · 兵马俑"), TEXT("landmark"), 3708.f, 12.0f, TEXT("xa_dayan"), TEXT("xa_bingmayong"), 20.f),
	};
	C.LocalCargo = { TEXT("兵马俑文创"), TEXT("腊汁肉夹馍"), TEXT("凉皮"), TEXT("文物复刻"), TEXT("泾阳茯茶") };
	C.Mechanics = { TEXT("古城墙环线"), TEXT("文物易碎专运"), TEXT("文旅夜游线") };
	C.Blurb = TEXT("古都西安：城墙内限速慢行、文物易碎专运、钟鼓楼与大唐不夜城夜游多停靠。");
	return C;
}
