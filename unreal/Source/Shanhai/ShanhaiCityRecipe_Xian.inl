// M4 world recipe — 西安 (Xi'an) — XL-A
//
// 24.8 km 环城八区干道 (portal 1450,6000 → 曲江长安物流园): 入城现代段 → 永宁门城墙/护城河 → 钟鼓楼 →
// 回民街 → 书院门/碑林 → 大雁塔/大唐不夜城 → 曲江池/芙蓉园 → 曲江中心仓。全程一条 Roads[0] 连续样条
// (138 控制点, Catmull-Rom 最小曲率半径 ≈180 m, 两圈逆时针大回环; 与渝陕走廊保持 >220 m 间距)。
// 只改本文件即可调街区/密度/主题带/地标/停靠/河带; 生成器/流式/断言见 docs/WORLD_CORE_NOTES.md §1b/§4。
// 详细设计(地标 S/Lat、新增 POI、统计)：docs/CITY_XIAN_M4.md。
inline FShanhaiCityRecipe ShanhaiBuildRecipeXian()
{
	using namespace ShanhaiRecipes;
	FShanhaiCityRecipe C;
	C.Id = TEXT("xian"); C.Name = TEXT("西安"); C.EnName = TEXT("XI'AN"); C.Badge = TEXT("陕");
	C.Tagline = TEXT("十三朝古都 · 城墙与钟鼓楼"); C.Province = TEXT("关中平原 · 渭水之南");
	C.HeroLine = TEXT("穿过永宁门，在钟鼓楼与回民街的灯火里绕行大雁塔，驶向曲江长安物流园。");
	C.PlayKm = TEXT("约 24.8 km · 八区环城");
	C.MapPos = FVector2D(0.66f, 0.24f);
	C.Seed = 20261223; C.DefaultWeather = 0; C.SignSet = 1; C.bExitDirection = false; C.SpawnS = 24.f;
	C.DropStopId = TEXT("xa_warehouse"); C.StartStopId = TEXT("xa_gaoxinlu"); C.HubStopId = TEXT("xa_warehouse");
	C.Accent = FLinearColor(0.96f, 0.78f, 0.42f);
	// XL-A 验收目标 (assert 读取; 观感轮: 街楼上限放宽到 650, 目标 ~520-600)。
	C.TargetRoadKm = 20.f; C.TargetDistricts = 6; C.TargetBuildingsMin = 250; C.TargetBuildingsMax = 650; C.TargetStopsMin = 25; C.TargetStopsMax = 40;
	{
		FShanhaiRoadSpline R = MkRoad(TEXT("xa_changan_ave"), TEXT("长安大道 · 环城八区"), {
			{1450,6000},{1463.2,6179.3},{1515.2,6351},{1625.4,6491.4},{1784,6574.4},{1960,6610.7},{2139.6,6621.7},
			{2319.6,6620.5},{2499.5,6614.1},{2679.3,6606.9},{2859.3,6601.5},{3178.8,6580.2},{3357,6554.7},{3536.6,6546.1},
			{3714.8,6569.7},{3885.1,6627.3},{4045.3,6709.1},{4197.9,6804.4},{4343.5,6910.2},{4475.9,7031.9},{4583.6,7175.7},
			{4655.8,7340.1},{4692.4,7516.1},{4706.4,7695.5},{4717.1,7875.2},{4739.3,8053.8},{4770.4,8231.1},{4794.4,8409.4},
			{4796.7,8589.2},{4773.3,8767.6},{4731,8942.5},{4679.1,9114.8},{4621,9285.2},{4551.4,9451.1},{4460.5,9606.2},
			{4341.1,9740.4},{4194.4,9844},{4029.5,9915.6},{3856.2,9964},{3680.3,10002.4},{3504.6,10041.5},{3329.2,10082},
			{3152.4,10115.3},{2973.2,10131},{2793.3,10125.9},{2614.5,10105.8},{2436.2,10081},{2257.7,10057.5},{2079.6,10031.7},
			{1903.8,9993.6},{1734.7,9932.2},{1580.2,9840.6},{1447.9,9719},{1339.9,9575.2},{1251.6,9418.5},{1174.8,9255.7},
			{1104.2,9090.1},{1040.3,8921.9},{989.1,8749.4},{957.4,8572.3},{947.5,8392.7},{954.2,8212.9},{966.5,8033.3},
			{974.4,7853.5},{975.7,7673.5},{978,7493.5},{992.4,7314.2},{1029.1,7138.1},{1094.1,6970.5},{1186.9,6816.5},
			{1301.5,6677.8},{1430.4,6552.3},{1568,6436.3},{1712,6328.4},{1863.5,6231.2},{2024.1,6150.2},{2194.1,6091.5},
			{2370.7,6057.3},{2550.1,6044.1},{2730.1,6042.9},{2910.1,6042.6},{3089.9,6035.2},{3269.4,6021.1},{3448.9,6008.5},
			{3628.9,6007.7},{3807.7,6026.8},{3982.4,6069.6},{4150.1,6134.8},{4310,6217.2},{4463.3,6311.5},{4610.9,6414.5},
			{4752,6526.3},{4882.9,6649.6},{4998.3,6787.6},{5092.3,6940.9},{5161.3,7107},{5206.8,7281},{5234.6,7458.8},
			{5253.6,7637.8},{5272.4,7816.8},{5295.7,7995.3},{5321.4,8173.5},{5342.6,8352.2},{5351.8,8531.9},{5343.6,8711.6},
			{5317,8889.6},{5274.9,9064.5},{5222,9236.6},{5162.2,9406.3},{5096.1,9573.8},{5021.4,9737.5},{4933.4,9894.4},
			{4827.7,10040},{4702.1,10168.7},{4557.9,10276.1},{4399.5,10361.2},{4232,10427},{4059.8,10479.3},{3885.6,10524.5},
			{3710.8,10567.5},{3535.7,10609.3},{3359.7,10647},{3182,10675.4},{3002.7,10689.9},{2822.7,10688.7},{2643.4,10673.5},
			{2465.1,10648.8},{2287.5,10619.5},{2110.2,10588.5},{1933.4,10555},{1757.9,10514.8},{1585.8,10462.4},{1420.1,10392.4},
			{1265,10301.3},{1124.7,10188.7},{1001.7,10057.5},{895.3,9912.4},{818,9785.3}
		});
		R.Theme = TEXT("tang"); R.HalfWidth = 8.6f; R.Sidewalk = 5.2f; R.Lanes = 4; R.SpeedLimit = 40.f;
		R.BuildDensity = 0.38f; R.BuildMinH = 8.f; R.BuildMaxH = 20.f; R.Setback = 14.1f; R.SkylineDensity = 0.25f;
		R.LampSpacing = 28.f; R.TreeSpacing = 16.f; R.PedDensity = 0.6f; R.VehDensity = 0.32f;
		C.Roads.Add(R);
	}
	// 护城河：永宁门段左岸两段 (避开 340 m 城墙/城楼 GLB 的口岸); 曲江池·芙蓉湖：左岸 90 m 宽水景带。
	C.Rivers = {
		MkRiver(3020.0f, 4880.0f, -58.0f, 16.0f),
		MkRiver(5380.0f, 6090.0f, -58.0f, 16.0f),
		MkRiver(20950.0f, 22750.0f, -70.0f, 90.0f)
	};
	C.Crossings = { 800.0f, 2100.0f, 4200.0f, 5700.0f, 7250.0f, 8150.0f, 9750.0f, 12300.0f, 13550.0f, 15250.0f, 16600.0f, 17900.0f, 19550.0f, 20450.0f, 22000.0f, 23200.0f };
	// 夜市长带：回民街 (右 600 m + 左 250 m 扫描老街) 与书院门 (右 500 m 扫描老街)；大雁塔/大唐不夜城用 tang 唐灯带。
	C.ThemeBands = {
		MkBand(+1, 11300.0f, 11900.0f, TEXT("old")),
		MkBand(-1, 11450.0f, 11700.0f, TEXT("old")),
		MkBand(+1, 14350.0f, 14850.0f, TEXT("old")),
		MkBand(-1, 17650.0f, 18500.0f, TEXT("tang")),
		MkBand(+1, 18300.0f, 18950.0f, TEXT("tang"))
	};
	// 8 街区：S 区间连续覆盖 [0, 24768]；每区 3.0–3.2 km (一区一 zone)。参数: Theme, BuildDensity, Setback, MinH, MaxH, Skyline, LotGap, Ped, Veh。
	// 观感轮：核心区 Setback 11.0–11.6 (立面贴近人行道，树/灯/停靠仍在立面前)、Density 上调、LotGap 2–5；校核见 docs/CITY_XIAN_M4.md。
	C.Districts = {
		MkDistrictT(TEXT("xa_gaoxin"), TEXT("高新 · 入城现代段"), 0.0f, 3000.0f, FLinearColor(0.44f, 0.72f, 0.94f), TEXT("入城现代段：玻璃塔楼与高新园区，从渝陕高速口驶入长安城。"), TEXT("modern"), 0.14f, 12.8f, 14.0f, 48.0f, 0.56f, 6.0f, 0.55f, 0.45f),
		MkDistrictT(TEXT("xa_yongning"), TEXT("城墙 · 永宁门"), 3000.0f, 6100.0f, FLinearColor(0.94f, 0.72f, 0.40f), TEXT("灰砖城墙、永宁门城楼与护城河，环城慢行的第一眼。"), TEXT("tang"), 0.19f, 12.2f, 8.0f, 18.0f, 0.16f, 5.0f, 0.65f, 0.35f),
		MkDistrictT(TEXT("xa_zhonglou"), TEXT("钟楼 · 鼓楼"), 6100.0f, 9200.0f, FLinearColor(1.0f, 0.62f, 0.30f), TEXT("晨钟暮鼓：钟楼、鼓楼与环岛夜色，古城中轴。"), TEXT("tang"), 0.115f, 11.2f, 9.0f, 20.0f, 0.22f, 5.0f, 0.8f, 0.35f),
		MkDistrictT(TEXT("xa_huimin"), TEXT("回民街 · 钟鼓楼夜市"), 9200.0f, 12400.0f, FLinearColor(1.0f, 0.50f, 0.28f), TEXT("回民街扫描老街与夜市长带：肉夹馍、泡馍与红灯笼。"), TEXT("tang"), 0.045f, 11.0f, 8.0f, 17.0f, 0.08f, 2.0f, 0.85f, 0.22f),
		MkDistrictT(TEXT("xa_shuyuan"), TEXT("书院门 · 碑林"), 12400.0f, 15600.0f, FLinearColor(0.92f, 0.68f, 0.38f), TEXT("书院门与碑林：笔墨纸砚、青石古街，文物易碎专运段。"), TEXT("tang"), 0.06f, 11.2f, 8.0f, 18.0f, 0.16f, 2.0f, 0.7f, 0.3f),
		MkDistrictT(TEXT("xa_dayanta"), TEXT("大雁塔 · 大唐不夜城"), 15600.0f, 18800.0f, FLinearColor(1.0f, 0.80f, 0.46f), TEXT("大雁塔与大唐不夜城：塔影、唐灯与夜游停靠。"), TEXT("modern"), 0.115f, 11.6f, 10.0f, 32.0f, 0.36f, 5.0f, 0.8f, 0.3f),
		MkDistrictT(TEXT("xa_qujiang"), TEXT("曲江池 · 大唐芙蓉园"), 18800.0f, 21800.0f, FLinearColor(0.56f, 0.82f, 0.72f), TEXT("曲江池与大唐芙蓉园：芙蓉湖景与园林水岸。"), TEXT("mixed"), 0.13f, 12.8f, 10.0f, 30.0f, 0.3f, 5.0f, 0.65f, 0.3f),
		MkDistrictT(TEXT("xa_qujiang_hub"), TEXT("曲江 · 出城段/中心仓"), 21800.0f, 24768.0f, FLinearColor(0.96f, 0.78f, 0.42f), TEXT("曲江出城段与长安物流园：中心仓终点，装车返程。"), TEXT("modern"), 0.115f, 12.8f, 10.0f, 30.0f, 0.3f, 5.0f, 0.45f, 0.35f)
	};
	// 5 个城内真实地标 (GLB: public/models/landmarks/xian/<slug>.glb; 缺件自动跳过并计入 missing)。
	// Lat 按 GLB 实际 bbox (中心对齐, 本地 +Y = 正面朝路) 收到路缘: 城墙 340x150 -> 右 +89/Gap170 (城楼端距中线 14 m);
	// 钟楼 125x125 -> 右 +74/Gap68 (环岛缘 11.5 m); 鼓楼 146x146 -> 右 +82/Gap76 (缘 9 m);
	// 回民街 36 宽 x 98 深 (round-2 GLB: 原点=牌坊前缘, 几何沿 -Y 向街区纵深 98 m) -> 右 +15.5/Gap46 (原点距中线 15.5 m, 街段 Lat 15.5..113.5, 不跨路不压人行道);
	// 大雁塔 124x104 -> 左 -62/Gap65 (前广场缘距中线 10 m, 不占车道)。
	C.Landmarks = {
		MkLm(TEXT("xa_yongningmen"), TEXT("西安城墙 · 永宁门"), TEXT("xian"), 5200.0f, 89.0f, 0.f, 170.0f),
		MkLm(TEXT("xa_zhonglou"), TEXT("钟楼"), TEXT("xian"), 7900.0f, 74.0f, 0.f, 68.0f),
		MkLm(TEXT("xa_gulou"), TEXT("鼓楼"), TEXT("xian"), 8500.0f, 82.0f, 0.f, 76.0f),
		MkLm(TEXT("xa_huiminjie"), TEXT("回民街 · 钟鼓楼夜市"), TEXT("xian"), 11650.0f, 15.5f, 0.f, 46.0f),
		MkLm(TEXT("xa_dayanta"), TEXT("大雁塔"), TEXT("xian"), 18350.0f, -62.0f, 0.f, 65.0f)
	};
	// 大型前广场地标距中心线 68–90 m：发现半径 = |Lat| + 28 m (默认 60 m 行车路过够不到)；小地标仍为 60 m。
	for (FShanhaiLandmarkDef& L : C.Landmarks) { L.DiscoverRadius = FMath::Max(60.f, FMath::Abs(L.Lat) + 28.f); }
	// xa_bingmayong (兵马俑) 归渝陕走廊临潼服务区 (ShanhaiCorridors.inl, S=3700)，不在城内登记；xa_linTong 仅保留走廊宿主 id。
	// 32 个停靠点：保留全部 8 个旧 id + 24 个新 id (全部右侧 Lat>0)；xa_warehouse = 城市模式终点/中心仓。
	C.Stops = {
		MkStop(TEXT("xa_gaoxinlu"), TEXT("高新路 · 科技园"), TEXT("pickup"), 430.0f, 11.5f, TEXT("xa_gaoxin"), TEXT(""), 18.0f),
		MkStop(TEXT("xa_kejilu"), TEXT("科技路 · 软件园"), TEXT("delivery"), 1180.0f, 11.5f, TEXT("xa_gaoxin"), TEXT(""), 18.0f),
		MkStop(TEXT("xa_jinyelu"), TEXT("锦业路 · 金融中心"), TEXT("pickup"), 1980.0f, 11.5f, TEXT("xa_gaoxin"), TEXT(""), 18.0f),
		MkStop(TEXT("xa_gaoxinqu"), TEXT("高新 · 创业街区"), TEXT("service"), 2740.0f, 11.5f, TEXT("xa_gaoxin"), TEXT(""), 18.0f),
		MkStop(TEXT("xa_yongningmen"), TEXT("永宁门 · 城墙"), TEXT("delivery"), 5010.0f, 11.5f, TEXT("xa_yongning"), TEXT("xa_yongningmen"), 20.0f),
		MkStop(TEXT("xa_nanmen"), TEXT("南门 · 环城公园"), TEXT("pickup"), 5520.0f, 11.5f, TEXT("xa_yongning"), TEXT(""), 18.0f),
		MkStop(TEXT("xa_changlemen"), TEXT("长乐门 · 东门"), TEXT("delivery"), 5880.0f, 11.5f, TEXT("xa_yongning"), TEXT(""), 18.0f),
		MkStop(TEXT("xa_hepingmen"), TEXT("和平门 · 顺城巷"), TEXT("pickup"), 6350.0f, 11.5f, TEXT("xa_zhonglou"), TEXT(""), 18.0f),
		MkStop(TEXT("xa_zhonglou"), TEXT("钟楼"), TEXT("pickup"), 7885.0f, 11.5f, TEXT("xa_zhonglou"), TEXT("xa_zhonglou"), 20.0f),
		MkStop(TEXT("xa_gulou"), TEXT("鼓楼"), TEXT("delivery"), 8480.0f, 11.5f, TEXT("xa_zhonglou"), TEXT("xa_gulou"), 20.0f),
		MkStop(TEXT("xa_beiyuanmen"), TEXT("北院门 · 回坊牌楼"), TEXT("pickup"), 8850.0f, 11.5f, TEXT("xa_zhonglou"), TEXT(""), 18.0f),
		MkStop(TEXT("xa_hanguangmen"), TEXT("含光门 · 城墙遗址"), TEXT("delivery"), 9120.0f, 11.5f, TEXT("xa_zhonglou"), TEXT(""), 18.0f),
		MkStop(TEXT("xa_sajinqiao"), TEXT("洒金桥 · 美食街"), TEXT("pickup"), 9450.0f, 11.5f, TEXT("xa_huimin"), TEXT(""), 18.0f),
		MkStop(TEXT("xa_yuxiangmen"), TEXT("玉祥门 · 城墙西"), TEXT("delivery"), 9950.0f, 11.5f, TEXT("xa_huimin"), TEXT(""), 18.0f),
		MkStop(TEXT("xa_dapiyuan"), TEXT("大皮院 · 回坊"), TEXT("pickup"), 10550.0f, 11.5f, TEXT("xa_huimin"), TEXT(""), 18.0f),
		MkStop(TEXT("xa_qiaozi"), TEXT("桥梓口 · 回坊西"), TEXT("delivery"), 11050.0f, 11.5f, TEXT("xa_huimin"), TEXT(""), 18.0f),
		MkStop(TEXT("xa_huiminjie"), TEXT("回民街 · 钟鼓楼夜市"), TEXT("pickup"), 11660.0f, 11.5f, TEXT("xa_huimin"), TEXT("xa_huiminjie"), 20.0f),
		MkStop(TEXT("xa_defuxiang"), TEXT("德福巷 · 咖啡街"), TEXT("delivery"), 12100.0f, 11.5f, TEXT("xa_huimin"), TEXT(""), 18.0f),
		MkStop(TEXT("xa_xiaoyanta"), TEXT("小雁塔 · 西安博物院"), TEXT("landmark"), 13000.0f, 11.5f, TEXT("xa_shuyuan"), TEXT(""), 18.0f),
		MkStop(TEXT("xa_shuyuanmen"), TEXT("书院门 · 古文化街"), TEXT("pickup"), 14680.0f, 11.5f, TEXT("xa_shuyuan"), TEXT(""), 18.0f),
		MkStop(TEXT("xa_beilin"), TEXT("西安碑林博物馆"), TEXT("delivery"), 15050.0f, 11.5f, TEXT("xa_shuyuan"), TEXT(""), 18.0f),
		MkStop(TEXT("xa_wenchangmen"), TEXT("文昌门 · 城墙南"), TEXT("pickup"), 15400.0f, 11.5f, TEXT("xa_shuyuan"), TEXT(""), 18.0f),
		MkStop(TEXT("xa_shaanxi_museum"), TEXT("陕西历史博物馆"), TEXT("pickup"), 17000.0f, 11.5f, TEXT("xa_dayanta"), TEXT(""), 18.0f),
		MkStop(TEXT("xa_daciensi"), TEXT("大慈恩寺"), TEXT("delivery"), 17450.0f, 11.5f, TEXT("xa_dayanta"), TEXT(""), 18.0f),
		MkStop(TEXT("xa_dayanta"), TEXT("大雁塔 · 北广场"), TEXT("delivery"), 18330.0f, 11.5f, TEXT("xa_dayanta"), TEXT("xa_dayanta"), 20.0f),
		MkStop(TEXT("xa_datangu"), TEXT("大唐不夜城"), TEXT("pickup"), 18720.0f, 11.5f, TEXT("xa_dayanta"), TEXT(""), 18.0f),
		MkStop(TEXT("xa_dayanwest"), TEXT("大雁塔西 · 音乐喷泉"), TEXT("delivery"), 19100.0f, 11.5f, TEXT("xa_qujiang"), TEXT(""), 18.0f),
		MkStop(TEXT("xa_qujiangchi"), TEXT("曲江池遗址公园"), TEXT("pickup"), 20850.0f, 11.5f, TEXT("xa_qujiang"), TEXT(""), 18.0f),
		MkStop(TEXT("xa_datangfurongyuan"), TEXT("大唐芙蓉园"), TEXT("landmark"), 21450.0f, 11.5f, TEXT("xa_qujiang"), TEXT(""), 18.0f),
		MkStop(TEXT("xa_qujiang"), TEXT("曲江新区 · 创意谷"), TEXT("delivery"), 22150.0f, 11.5f, TEXT("xa_qujiang_hub"), TEXT(""), 18.0f),
		MkStop(TEXT("xa_warehouse"), TEXT("长安物流园"), TEXT("depot"), 24670.0f, 12.2f, TEXT("xa_qujiang_hub"), TEXT(""), 22.0f),
		MkStop(TEXT("xa_linTong"), TEXT("临潼 · 兵马俑"), TEXT("landmark"), 3708.0f, 11.5f, TEXT(""), TEXT("xa_bingmayong"), 20.0f)
	};
	C.LocalCargo = { TEXT("兵马俑文创"), TEXT("腊汁肉夹馍"), TEXT("凉皮"), TEXT("文物复刻"), TEXT("泾阳茯茶"), TEXT("临潼石榴") };
	C.Mechanics = { TEXT("古城墙环线"), TEXT("文物易碎专运"), TEXT("文旅夜游线") };
	C.Blurb = TEXT("古都西安 24.8 km 环城八区：永宁门城墙与护城河、钟鼓楼、回民街与书院门扫描老街、大雁塔·大唐不夜城、曲江池与长安物流园。城墙内 40 km/h 慢行；文物易碎专运、文旅夜游多停靠。");
	// M5 global elevation: 2.4 m .. 9.2 m gentle undulation (西安/成都 0-10 m target). Portal (S=0) = 8.0 m connects to
	// the 渝陕 corridor's Xian end; hub (S=24.8 km) = 3.6 m. Knots are (S metres, Z metres).
	C.ElevKnots = MkElev({
		{0,8.0f},{2500,6.6f},{5000,4.4f},{7500,5.8f},{10000,8.2f},{12500,9.2f},{15000,7.0f},{17500,5.0f},
		{20000,6.4f},{22500,3.2f},{24770,3.6f},
	});
	return C;
}
