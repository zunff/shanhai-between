// AUTO-INCLUDED by ShanhaiWorld.cpp — M4 world recipes (cities + inter-city corridors).
// All geometry is authored in route-space (S = metres along the road from its first control point, Lat = metres to the
// right of travel) except FShanhaiRoadSpline::Control which holds WORLD metres so city and corridor portals coincide.
// P1: 重庆 test district ~1.77 km, 西安 entry ~1.24 km, 成都 entry ~1.46 km, 渝陕 corridor prototype ~4.59 km,
// 成渝 corridor prototype ~7.2 km. XL-A expansion (20–30 km road networks per city, 15–25 km corridors) extends these
// tables; the generator and streamer need no change for that.

namespace ShanhaiRecipes
{
	inline FShanhaiStopDef MkStop(const TCHAR* Id, const TCHAR* Name, const TCHAR* Type, float S, float Lat, const TCHAR* District = TEXT(""), const TCHAR* Landmark = TEXT(""), float Radius = 18.f)
	{
		FShanhaiStopDef D;
		D.Id = Id; D.Name = Name; D.Type = Type; D.S = S; D.Lat = Lat; D.DistrictId = District; D.LandmarkSlug = Landmark; D.Radius = Radius;
		return D;
	}

	inline FShanhaiLandmarkDef MkLm(const TCHAR* Slug, const TCHAR* Name, const TCHAR* Folder, float S, float Lat, float Yaw, float Gap, float Scale = 1.f, float Z = 0.f)
	{
		FShanhaiLandmarkDef L;
		L.Slug = Slug; L.Name = Name; L.CityFolder = Folder; L.S = S; L.Lat = Lat; L.Yaw = Yaw; L.Gap = Gap; L.Scale = Scale; L.Z = Z;
		return L;
	}

	inline FShanhaiThemeBand MkBand(int32 Side, float S0, float S1, const TCHAR* Theme)
	{
		FShanhaiThemeBand B; B.Side = Side; B.S0 = S0; B.S1 = S1; B.Theme = Theme; return B;
	}

	inline FShanhaiDistrictDef MkDistrict(const TCHAR* Id, const TCHAR* Name, float S0, float S1, FLinearColor Accent, const TCHAR* Blurb)
	{
		FShanhaiDistrictDef D; D.Id = Id; D.Name = Name; D.S0 = S0; D.S1 = S1; D.Accent = Accent; D.Blurb = Blurb; return D;
	}

	inline FShanhaiRoadSpline MkRoad(const TCHAR* Id, const TCHAR* Name, std::initializer_list<FVector2D> Control)
	{
		FShanhaiRoadSpline R;
		R.Id = Id; R.Name = Name;
		for (const FVector2D& P : Control) { R.Control.Add(P); }
		return R;
	}

	inline FShanhaiCorridorFeatureDef MkFeature(const TCHAR* Slug, const TCHAR* Name, const TCHAR* Kind, float S0, float S1, float Lat = 0.f, const TCHAR* LandmarkSlug = TEXT(""), const TCHAR* Folder = TEXT(""), float Yaw = 0.f, float Scale = 1.f)
	{
		FShanhaiCorridorFeatureDef F;
		F.Slug = Slug; F.Name = Name; F.Kind = Kind; F.S0 = S0; F.S1 = S1; F.Lat = Lat; F.LandmarkSlug = LandmarkSlug; F.CityFolder = Folder; F.Yaw = Yaw; F.Scale = Scale;
		return F;
	}
}

inline TArray<FShanhaiCityRecipe> ShanhaiBuildCityRecipes()
{
	using namespace ShanhaiRecipes;
	TArray<FShanhaiCityRecipe> Out;

	// =================================================================================================================
	//  重庆 — 8D 山城 · 两江夜景 (test district ~1.77 km along 解放碑大道 → 嘉陵江滨; XL-A network comes in P2)
	// =================================================================================================================
	{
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
		Out.Add(C);
	}

	// =================================================================================================================
	//  西安 — 十三朝古都 · 城墙与钟楼 (entry avenue ~1.24 km: 永宁门 → 钟鼓楼 → 回民街 → 大雁塔 → 大唐不夜城 → 长安物流园)
	// =================================================================================================================
	{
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
		Out.Add(C);
	}

	// =================================================================================================================
	//  成都 — 天府平原 · 慢生活 (entry avenue ~1.46 km: 熊猫基地 → 草堂 → 宽窄巷子 → 锦里 → 九眼桥 → 春熙路 → 天府广场)
	// =================================================================================================================
	{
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
		Out.Add(C);
	}

	return Out;
}

inline TArray<FShanhaiCorridorRecipe> ShanhaiBuildCorridorRecipes()
{
	using namespace ShanhaiRecipes;
	TArray<FShanhaiCorridorRecipe> Out;

	auto HighwayRoad = [](const TCHAR* Id, const TCHAR* Name, std::initializer_list<FVector2D> Control)
	{
		FShanhaiRoadSpline R = MkRoad(Id, Name, Control);
		R.Theme = TEXT("highway"); R.HalfWidth = 8.6f; R.Sidewalk = 2.6f; R.Lanes = 4; R.SpeedLimit = 100.f;
		R.BuildDensity = 0.f; R.BuildMinH = 0.f; R.BuildMaxH = 0.f; R.Setback = 16.f; R.SkylineDensity = 0.25f;
		R.LampSpacing = 46.f; R.TreeSpacing = 0.f; R.PedDensity = 0.f; R.VehDensity = 0.f; R.bHighway = true;
		return R;
	};

	// =================================================================================================================
	//  渝陕高速 (G65) — 重庆 ↔ 西安, prototype segment 4.59 km: 渝北服务区 → 华蓥山隧道 → 嘉陵江特大桥 → 临潼服务区·兵马俑 → 陕界
	//  (Full 22–25 km corridor with 秦岭山区段 is a P5 extension of this same table.)
	// =================================================================================================================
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

	// =================================================================================================================
	//  成渝高速 (G85) — 成都 ↔ 重庆, prototype segment 7.2 km: 大足服务区 → 沱江特大桥 → 缙云山隧道 → 重庆
	// =================================================================================================================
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
