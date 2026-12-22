// M4 world recipe — 重庆 (Chongqing) — XL-A
// One city recipe. Edit freely (districts / theme bands / landmarks / stops / river bands); the generator and
// streamer are data-driven. See docs/WORLD_CORE_NOTES.md §1b / §4 and docs/CITY_CHONGQING_M4.md.
//
// XL-A layout (city-chongqing): 23.27 km / 244 control points / 8 districts / 35 stops / 6 landmarks.
// The arterial is one continuous spline ending exactly at the portal {22,1780} (shared with ShanhaiCorridors.inl);
// direction hub -> portal (bExitDirection=true). It reads as four big loops:
//   1) 解放碑 CBD: north out of the hub, gentle S-curves, then a 125 deg right-hand sweep over the top (R=680) -> D1;
//      the sweep continues down the east side and around the southern loop (R=520-650) through 洪崖洞 -> 朝天门 (D2-D3);
//   2) 李子坝 mountain switchbacks: 7 alternating bends (R=120-200) heading west (D4);
//   3) 磁器口 old-town S-bends turning north (R=200-250, D5) into 南滨路: 1.1 km river straight + 180 deg clockwise
//      hairpin (R=450) + 1.1 km back south along the river, river band on the left (D6);
//   4) 观音桥: a U-turn loop (R=400) and two sweeping bends (R=280-320) (D7); 盘龙·黄桷湾立交: four 180 deg hairpin ramp
//      loops (R=105) stacked north-south, then a 45 deg tail that turns left into the portal (D8).
// Measured with the same Catmull-Rom + 2 m arc-length resample as FShanhaiRoute: total 23,269.5 m, min curve radius
// 70.9 m (junction with the corridor look-ahead: also 70.9 m), self-clearance between route sections >600 m apart:
// 197 m. No self-intersection.
//
// --- Visual round 2 (lead QA): tighter urban canyon + denser street rows + longer old-street bands ---
// * Sidewalk 4.9 -> 3.0 m, Setback 14.0-14.2 -> 12.4-12.6 m: the facade now sits just outside the kerb (pavement ends
//   at HalfWidth 8.6 + 3.0 = 11.6 m; facade at 12.4-12.6 m; lamp arm tip 11.3 m, pedestrians max 12.4 m -> no clipping).
// * Every tree row is 12 m apart (was 18 m) and pedestrian / parked-vehicle densities are up, so even the sparse
//   frontage between buildings reads as a tree-lined street instead of bare grass.
// * Old-street bands (Fab/Megascans scanned rows): 洪崖洞 right side 3120-4320 (1.2 km, starts right at the D2 entry
//   shot S=3110) and 磁器口 both sides 11280-12480 (1.2 km, D5 entry shot S=11290 sits just inside it). LotGap 8 spaces
//   the scanned houses (~45% frontage coverage) and keeps the count inside the 650 budget.
// * Street budget 500-650 (TargetBuildingsMin/Max = 250/650 global; this recipe lands ~590-630 incl. scanned). Because a
//   mint.gg street block is ~17 m wide and costs 1 count, a continuous wall-to-wall street over the 46 km of frontage
//   would need ~2,700 buildings; inside 650 the density is therefore balanced (~1.5-2x round 1: D 0.07-0.25, LotGap
//   3-8; 6.5-18 buildings/km/side). SkylineDensity is tuned so the 8 zones budget ~120 backdrop towers in total
//   (was 208), and BuildMinH/MaxH are raised so street blocks use their full depth-limited height (~18-27 m).
// * Landmarks: Lat moved as close to the road as the model depth allows while the front face stays off the carriageway
//   (front ~14-15 m from the centre line, i.e. just outside the 11.6 m pavement): 解放碑 +53 (98x77 m), 来福士 +60
//   (112x92 m), 洪崖洞 -29 (60x28 m), 李子坝 +33 (74x38 m), 索道/大桥 -28 (188x26.5 m), 盘龙 -103 (182x176 m).
//   (A 77-176 m deep model cannot sit at |Lat| 42-85 without its front covering the road; -103 for Panlong is the
//   minimum that keeps the 176 m deep interchange module outside the kerb.)
inline FShanhaiCityRecipe ShanhaiBuildRecipeChongqing()
{
	using namespace ShanhaiRecipes;
	FShanhaiCityRecipe C;
	C.Id = TEXT("chongqing"); C.Name = TEXT("重庆"); C.EnName = TEXT("CHONGQING"); C.Badge = TEXT("渝");
	C.Tagline = TEXT("8D 立体山城 · 两江夜景"); C.Province = TEXT("山城 · 长江与嘉陵江交汇");
	C.HeroLine = TEXT("从解放碑的霓虹里出发，穿过洪崖洞与两江灯火，盘上黄桷湾立交开出城。");
	C.PlayKm = TEXT("约 23.3 km + 4 环线 9.9 km · 8 街区 · 6 地标 · 35 停靠点");
	C.MapPos = FVector2D(0.42f, 0.62f);
	C.Seed = 20261222; C.DefaultWeather = 0; C.SignSet = 0; C.bExitDirection = true; C.SpawnS = 24.f;
	C.DropStopId = TEXT("cq_nanbinlu"); C.StartStopId = TEXT("cq_warehouse"); C.HubStopId = TEXT("cq_warehouse");
	C.Accent = FLinearColor(1.0f, 0.56f, 0.24f);
	C.TargetBuildingsMin = 500; C.TargetBuildingsMax = 650;
	{
		// 解放碑大道 → 嘉陵江滨 → 磁器口 → 南滨路 → 观音桥 → 盘龙立交 → 渝陕高速 portal (22,1780);
		// 244 control points, 8 per line. Do NOT change the last point.
		FShanhaiRoadSpline R = MkRoad(TEXT("cq_jiefangbei_ave"), TEXT("解放碑大道 · 两江环线"), {
			{0,60},{0,125},{0,238.8},{0,320},{-31.8,520.9},{-63.6,721.7},{-31.8,922.6},{0,1123.4},
			{44.5,1365.3},{172,1575.5},{366,1726.6},{601.1,1798.8},{846.4,1782.8},{1070,1680.5},{1476.6,1524.4},{1681.5,1466.6},
			{1859.7,1349.8},{1926.5,1289.6},{2043.6,1184.2},{2171.8,1068.8},{2327.6,850.3},{2376.5,586.4},{2373.4,496.5},{2365.4,266.6},
			{2307.2,19.7},{2159.1,-186.1},{2093.2,-247.5},{1998.2,-336.1},{1877,-492.1},{1811.1,-678.4},{1807,-875.9},{1800.7,-1056.3},
			{1733.1,-1223.8},{1612.2,-1358},{1452.8,-1442.8},{1367.2,-1470.6},{1243.6,-1510.8},{1080.3,-1535.2},{918,-1505.1},{774.4,-1423.8},
			{665,-1300.2},{601.9,-1147.7},{546.1,-1012.1},{449.6,-901.7},{322.8,-828.1},{179.1,-799.2},{89.2,-796.1},{9.2,-793.3},
			{-27.7,-786.1},{-60.5,-767.9},{-90.1,-744.8},{-131.4,-712.5},{-161.3,-695.4},{-194.8,-687.5},{-229.2,-689.5},{-261.6,-701.1},
			{-292,-717.3},{-345.2,-745.6},{-394.1,-771.5},{-440,-788},{-488.7,-790.8},{-536.2,-779.6},{-578.5,-755.4},{-617,-725.4},
			{-684.3,-672.8},{-736.1,-632.3},{-786,-603.8},{-841.8,-590.6},{-899.2,-593.9},{-953.2,-613.3},{-1003.8,-640.2},{-1092.5,-687.4},
			{-1147.4,-716.6},{-1190.6,-732.1},{-1236.5,-734.7},{-1281.2,-724.1},{-1321,-701.4},{-1357.2,-673.1},{-1420.5,-623.6},{-1494.4,-565.9},
			{-1542.6,-538.1},{-1596.6,-524.6},{-1652.3,-526.6},{-1705.2,-543.8},{-1755.2,-568.2},{-1885,-631.4},{-1936.8,-646},{-1990.4,-641.3},
			{-2038.9,-618},{-2082.4,-586.3},{-2158.6,-531},{-2200.7,-500.4},{-2230.8,-469.8},{-2249.2,-431.1},{-2261.1,-389.8},{-2282.3,-315.7},
			{-2309.4,-258},{-2353.3,-211.8},{-2409.5,-181.7},{-2469.7,-161},{-2579.7,-123.1},{-2654.7,-81},{-2710.1,-15},{-2738.6,66.2},
			{-2752,151.3},{-2763.6,224.3},{-2782.3,285.5},{-2817.2,339.2},{-2865.5,381.2},{-2919.2,416},{-3016.5,479.2},{-3069.2,527.3},
			{-3103.8,589.7},{-3116.6,659.9},{-3117.8,731.2},{-3119.6,829.9},{-3132.2,904.1},{-3166.4,971.3},{-3219.1,1025.2},{-3279.2,1070.5},
			{-3354.8,1127.5},{-3401.2,1174.9},{-3431.3,1234},{-3442.4,1299.3},{-3443.6,1365.6},{-3445.6,1479.3},{-3446.7,1544.3},{-3448.7,1658},
			{-3451.9,1843},{-3455.1,2028},{-3458.4,2212.9},{-3461.6,2397.9},{-3464.8,2579.1},{-3445.2,2718.5},{-3383.4,2845.1},{-3285.6,2946.4},
			{-3161.3,3012.5},{-3022.7,3036.9},{-2883.3,3017.3},{-2756.7,2955.6},{-2655.4,2857.8},{-2589.3,2733.5},{-2564.9,2594.8},{-2563.3,2504.8},
			{-2560.6,2347.4},{-2557.3,2162.4},{-2554.1,1977.4},{-2550.9,1792.5},{-2547.7,1607.5},{-2545.7,1495},{-2544.6,1430},{-2542.6,1316.3},
			{-2540.5,1195},{-2518.7,1071.8},{-2460,961.3},{-2369.9,874.4},{-2257.5,819.5},{-2133.5,802.1},{-2010.3,823.8},{-1899.8,882.6},
			{-1812.9,972.6},{-1758,1085.1},{-1740.6,1209},{-1742.1,1299},{-1745.1,1469},{-1722.9,1591.8},{-1655.4,1696.8},{-1592.8,1761.6},
			{-1488.6,1869.5},{-1398.9,1931.8},{-1292.1,1954.9},{-1202.1,1956.5},{-1112.1,1958.1},{-1047.1,1959.2},{-992.2,1960.2},{-962.5,1956.4},
			{-935.1,1944.5},{-912.2,1925.3},{-895.6,1900.5},{-886.7,1871.9},{-886.1,1842.1},{-894.1,1813.2},{-909.8,1787.8},{-932,1767.9},
			{-959,1755},{-988.5,1750.2},{-1018.4,1749.7},{-1070.7,1748.8},{-1148.5,1747.4},{-1178,1742.6},{-1204.9,1729.8},{-1227.2,1709.8},
			{-1242.9,1684.4},{-1250.8,1655.6},{-1250.3,1625.7},{-1241.4,1597.2},{-1224.8,1572.3},{-1201.8,1553.1},{-1174.4,1541.2},{-1144.8,1537.4},
			{-1114.9,1538},{-1062.6,1538.9},{-994.8,1540.1},{-965.2,1536.3},{-937.8,1524.4},{-914.8,1505.2},{-898.3,1480.4},{-889.3,1451.8},
			{-888.8,1422},{-896.7,1393.1},{-912.4,1367.7},{-934.7,1347.8},{-961.7,1334.9},{-991.2,1330.1},{-1021,1329.6},{-1073.3,1328.7},
			{-1151.1,1327.3},{-1180.6,1322.5},{-1207.6,1309.6},{-1229.8,1289.7},{-1245.6,1264.3},{-1253.5,1235.4},{-1253,1205.6},{-1244,1177},
			{-1227.4,1152.2},{-1204.5,1133},{-1177.1,1121.1},{-1147.5,1117.3},{-1117.6,1117.9},{-1065.3,1118.8},{-973.8,1120.4},{-813.8,1123.2},
			{-697.5,1125.2},{-547.3,1157.8},{-421,1245.4},{-360,1306},{-287,1379},{-214,1452},{-141,1525},{-68,1598},
			{-42.5,1624.4},{-7.5,1670},{14.5,1723},{22,1780}
		});
		R.Theme = TEXT("modern"); R.HalfWidth = 8.6f; R.Sidewalk = 3.0f; R.Lanes = 4; R.SpeedLimit = 50.f;
		R.BuildDensity = 0.16f; R.BuildMinH = 16.f; R.BuildMaxH = 42.f; R.Setback = 12.6f; R.SkylineDensity = 0.34f;
		R.LampSpacing = 28.f; R.TreeSpacing = 12.f; R.PedDensity = 0.92f; R.VehDensity = 0.74f;
		C.Roads.Add(R);
	}
	// Left-side river bands (Lat<0, the left buildable strip is skipped by the generator inside these S ranges).
	// 嘉陵江: 洪崖洞—朝天门段 (D2-D3); 长江/南滨路: the 南滨路 straight + hairpin + return (D6).
	C.Rivers = {
		MkRiver(3050.f, 8550.f, -62.f, 100.f),
		MkRiver(13560.f, 17190.f, -62.f, 100.f),
	};
	// 16 signalised crossings (+ zebra + street-lot gap), kept away from landmarks, stop bays and the old-street rows.
	C.Crossings = { 520.f, 1020.f, 1620.f, 3150.f, 4650.f, 5600.f, 7350.f, 9000.f, 10000.f, 11080.f, 12850.f, 14650.f, 15850.f, 18750.f, 20050.f, 22400.f };
	// Old-street scanned rows (Fab/Megascans S1-S3): 洪崖洞 right side 3120-4320 (1.2 km, riverside old street; D2 entry
	// shot at S=3110 looks straight into it) and 磁器口 both sides 11280-12480 (1.2 km; D5 entry shot at S=11290 is just
	// inside the row). LotGap 8 gives ~14.6 m spacing (6.5 m scanned house + 8 m lane/courtyard); no towers in old rows.
	C.ThemeBands = {
		MkBand(+1, 3120.f, 4320.f, TEXT("old")),
		MkBand(+1, 11280.f, 12480.f, TEXT("old")),
		MkBand(-1, 11280.f, 12480.f, TEXT("old")),
	};
	// 8 districts; S intervals continuous and covering [0, 23,269.5]. Each 2.39-3.62 km.
	// MkDistrictT(Id, Name, S0, S1, Accent, Blurb, Theme, BuildDensity, Setback, MinH, MaxH, Skyline, LotGap, Ped, Veh)
	C.Districts = {
		MkDistrictT(TEXT("cq_jfb"), TEXT("解放碑 · 渝中半岛"), 0.f, 3000.f, FLinearColor(1.0f, 0.62f, 0.25f),
			TEXT("山城中心 · 解放碑与摩天楼霓虹"), TEXT("modern"), 0.16f, 12.6f, 16.f, 42.f, 0.34f, 3.f, 0.95f, 0.78f),
		MkDistrictT(TEXT("cq_hyd"), TEXT("洪崖洞 · 嘉陵江"), 3000.f, 5430.f, FLinearColor(1.0f, 0.44f, 0.22f),
			TEXT("吊脚楼夜景 · 嘉陵江畔老街"), TEXT("dense"), 0.25f, 12.4f, 12.f, 30.f, 0.36f, 8.f, 0.92f, 0.72f),
		MkDistrictT(TEXT("cq_ctm"), TEXT("朝天门 · 来福士"), 5430.f, 8550.f, FLinearColor(0.35f, 0.82f, 0.86f),
			TEXT("两江交汇 · 帆形塔群与水晶连廊"), TEXT("modern"), 0.18f, 12.6f, 16.f, 42.f, 0.34f, 4.f, 0.92f, 0.72f),
		MkDistrictT(TEXT("cq_lizi"), TEXT("李子坝 · 山道"), 8550.f, 11180.f, FLinearColor(0.62f, 0.86f, 0.44f),
			TEXT("轻轨穿楼 · 连续发卡弯山道"), TEXT("dense"), 0.10f, 12.4f, 14.f, 34.f, 0.38f, 5.f, 0.85f, 0.65f),
		MkDistrictT(TEXT("cq_cqk"), TEXT("磁器口古镇"), 11180.f, 13570.f, FLinearColor(0.96f, 0.76f, 0.36f),
			TEXT("千年古镇 · 青石板与陈麻花茶香"), TEXT("dense"), 0.12f, 12.4f, 10.f, 24.f, 0.42f, 8.f, 0.95f, 0.5f),
		MkDistrictT(TEXT("cq_nbl"), TEXT("南滨路 · 长江"), 13570.f, 17190.f, FLinearColor(0.98f, 0.78f, 0.42f),
			TEXT("滨江夜景 · 索道大桥与南山灯火"), TEXT("dense"), 0.13f, 12.6f, 14.f, 36.f, 0.30f, 5.f, 0.90f, 0.70f),
		MkDistrictT(TEXT("cq_jb"), TEXT("江北 · 观音桥"), 17190.f, 19890.f, FLinearColor(0.94f, 0.52f, 0.72f),
			TEXT("观音桥商圈 · 九街不夜城"), TEXT("modern"), 0.10f, 12.6f, 16.f, 42.f, 0.40f, 3.f, 0.95f, 0.78f),
		MkDistrictT(TEXT("cq_pl"), TEXT("盘龙 · 黄桷湾立交"), 19890.f, 23270.f, FLinearColor(0.52f, 0.72f, 1.0f),
			TEXT("出城段 · 8D 立交回环与渝陕高速入口"), TEXT("dense"), 0.07f, 12.4f, 14.f, 34.f, 0.30f, 5.f, 0.85f, 0.62f),
	};
	// 6 canonical landmarks (GLB public/models/landmarks/chongqing/<file>.glb; aliases resolved in ShanhaiWorld.cpp):
	//   cq_jiefangbei <- cq_jiefangbei.glb (98x77x78 m)     right side, S=2350, Lat +53 -> front 14.5 m off centre line
	//   cq_hongyadong <- cq_hongyadong.glb (60x28x39 m)     left/river bank, S=3900, Lat -29 -> front -14.8 m
	//   cq_chaotianmen <- cq_raffles.glb (112x92x223 m)     right side, S=6900, Lat +60 -> front 14.0 m
	//   cq_libazi     <- cq_liziba.glb (74x38x29 m)         right side, S=9700, Lat +33 -> front 14.2 m
	//   cq_suodao     <- cq_cablecar_bridge.glb (188x26.5x58 m) left/river bank, S=14100, Lat -28 -> front -14.75 m
	//   cq_panlong    <- cq_panlong_interchange.glb (182x176x33 m) left side, S=22000, Lat -103 -> front -15.0 m
	// Gap = half-width + margin of the forecourt reserved in the street-lot row on the landmark side.
	C.Landmarks = {
		MkLm(TEXT("cq_jiefangbei"), TEXT("解放碑"), TEXT("chongqing"), 2350.f, 53.f, 0.f, 55.f),
		MkLm(TEXT("cq_hongyadong"), TEXT("洪崖洞"), TEXT("chongqing"), 3900.f, -29.f, 0.f, 36.f),
		MkLm(TEXT("cq_chaotianmen"), TEXT("来福士 · 朝天门"), TEXT("chongqing"), 6900.f, 60.f, 0.f, 64.f),
		MkLm(TEXT("cq_libazi"), TEXT("李子坝轻轨穿楼"), TEXT("chongqing"), 9700.f, 33.f, 0.f, 43.f),
		MkLm(TEXT("cq_suodao"), TEXT("长江索道 · 东水门大桥"), TEXT("chongqing"), 14100.f, -28.f, 0.f, 102.f),
		MkLm(TEXT("cq_panlong"), TEXT("盘龙 · 黄桷湾立交"), TEXT("chongqing"), 22000.f, -103.f, 0.f, 99.f),
	};
	// Discovery radius: the world's 2D landmark-proximity check measures to the placement origin (Lat), not the front
	// face. Large models sit 28-103 m off the centre line (Raffles is 92 m deep, the Panlong interchange 176 m deep), so
	// the default 60 m trigger would never fire for cq_chaotianmen (+60) / cq_panlong (-103). Keep the trigger 34 m
	// beyond |Lat| so every landmark is discovered when driving past its forecourt.
	for (FShanhaiLandmarkDef& L : C.Landmarks) { L.DiscoverRadius = FMath::Max(60.f, FMath::Abs(L.Lat) + 34.f); }
	// 35 stops, all on the right-hand side (Lat 11.5-12.2). 9 legacy ids kept unchanged:
	//   cq_warehouse / cq_jiefangbei / cq_ciqikou / cq_hongyadong / cq_libazi / cq_chaotianmen / cq_guanyinqiao /
	//   cq_ranch / cq_nanbinlu (DropStopId). 26 new cq_* ids spread over the 8 districts (see docs/CITY_CHONGQING_M4.md).
	C.Stops = {
		MkStop(TEXT("cq_warehouse"), TEXT("山城中心仓"), TEXT("depot"), 46.f, 12.2f, TEXT("cq_jfb"), TEXT(""), 22.f),
		MkStop(TEXT("cq_jiaochangkou"), TEXT("较场口"), TEXT("delivery"), 760.f, 11.5f, TEXT("cq_jfb"), TEXT("")),
		MkStop(TEXT("cq_linjiangmen"), TEXT("临江门"), TEXT("pickup"), 1300.f, 11.5f, TEXT("cq_jfb"), TEXT("")),
		MkStop(TEXT("cq_baixiangjie"), TEXT("白象街"), TEXT("delivery"), 1900.f, 11.5f, TEXT("cq_jfb"), TEXT("")),
		MkStop(TEXT("cq_jiefangbei"), TEXT("解放碑步行街"), TEXT("delivery"), 2250.f, 11.5f, TEXT("cq_jfb"), TEXT("cq_jiefangbei")),
		MkStop(TEXT("cq_hongyadong"), TEXT("洪崖洞"), TEXT("pickup"), 3780.f, 11.5f, TEXT("cq_hyd"), TEXT("cq_hongyadong")),
		MkStop(TEXT("cq_jiabinlu"), TEXT("嘉滨路"), TEXT("pickup"), 4300.f, 11.5f, TEXT("cq_hyd"), TEXT("")),
		MkStop(TEXT("cq_daxigou"), TEXT("大溪沟"), TEXT("delivery"), 4800.f, 11.5f, TEXT("cq_hyd"), TEXT("")),
		MkStop(TEXT("cq_huanghuayuan"), TEXT("黄花园"), TEXT("delivery"), 5100.f, 11.5f, TEXT("cq_hyd"), TEXT("")),
		MkStop(TEXT("cq_chaotianmen"), TEXT("朝天门 · 来福士"), TEXT("delivery"), 6760.f, 11.5f, TEXT("cq_ctm"), TEXT("cq_chaotianmen")),
		MkStop(TEXT("cq_chaotianmen_dock"), TEXT("朝天门码头"), TEXT("pickup"), 7120.f, 11.5f, TEXT("cq_ctm"), TEXT("")),
		MkStop(TEXT("cq_dongshuimen"), TEXT("东水门"), TEXT("delivery"), 7500.f, 11.5f, TEXT("cq_ctm"), TEXT("")),
		MkStop(TEXT("cq_tanziqiao"), TEXT("弹子石"), TEXT("pickup"), 7900.f, 11.5f, TEXT("cq_ctm"), TEXT("")),
		MkStop(TEXT("cq_eling"), TEXT("鹅岭"), TEXT("pickup"), 8850.f, 11.5f, TEXT("cq_lizi"), TEXT("")),
		MkStop(TEXT("cq_libazi"), TEXT("李子坝"), TEXT("delivery"), 9600.f, 11.5f, TEXT("cq_lizi"), TEXT("cq_libazi")),
		MkStop(TEXT("cq_lianglukou"), TEXT("两路口"), TEXT("delivery"), 10400.f, 11.5f, TEXT("cq_lizi"), TEXT("")),
		MkStop(TEXT("cq_caiyuanba"), TEXT("菜园坝"), TEXT("pickup"), 10850.f, 11.5f, TEXT("cq_lizi"), TEXT("")),
		MkStop(TEXT("cq_ciqikou"), TEXT("磁器口古镇"), TEXT("pickup"), 11700.f, 11.5f, TEXT("cq_cqk"), TEXT("")),
		MkStop(TEXT("cq_cqk_chenmabu"), TEXT("磁器口陈麻花"), TEXT("delivery"), 12150.f, 11.5f, TEXT("cq_cqk"), TEXT("")),
		MkStop(TEXT("cq_cqk_tea"), TEXT("磁器口茶馆"), TEXT("pickup"), 12600.f, 11.5f, TEXT("cq_cqk"), TEXT("")),
		MkStop(TEXT("cq_shapingba"), TEXT("沙坪坝"), TEXT("delivery"), 13100.f, 11.5f, TEXT("cq_cqk"), TEXT("")),
		MkStop(TEXT("cq_ranch"), TEXT("火锅生鲜仓"), TEXT("pickup"), 13750.f, 12.f, TEXT("cq_nbl"), TEXT("")),
		MkStop(TEXT("cq_longmenhao"), TEXT("龙门浩"), TEXT("delivery"), 13950.f, 11.5f, TEXT("cq_nbl"), TEXT("")),
		MkStop(TEXT("cq_suodao"), TEXT("长江索道 · 东水门大桥"), TEXT("delivery"), 14260.f, 11.5f, TEXT("cq_nbl"), TEXT("cq_suodao")),
		MkStop(TEXT("cq_nanbinlu"), TEXT("南滨路"), TEXT("delivery"), 14450.f, 11.5f, TEXT("cq_nbl"), TEXT("")),
		MkStop(TEXT("cq_nanshan"), TEXT("南山观景台"), TEXT("pickup"), 15150.f, 11.5f, TEXT("cq_nbl"), TEXT("")),
		MkStop(TEXT("cq_haitang"), TEXT("海棠烟雨"), TEXT("pickup"), 16550.f, 11.5f, TEXT("cq_nbl"), TEXT("")),
		MkStop(TEXT("cq_guanyinqiao"), TEXT("观音桥商圈"), TEXT("pickup"), 18100.f, 11.5f, TEXT("cq_jb"), TEXT("")),
		MkStop(TEXT("cq_jiujie"), TEXT("九街"), TEXT("delivery"), 18600.f, 11.5f, TEXT("cq_jb"), TEXT("")),
		MkStop(TEXT("cq_huaxinjie"), TEXT("华新街"), TEXT("pickup"), 19000.f, 11.5f, TEXT("cq_jb"), TEXT("")),
		MkStop(TEXT("cq_wulidian"), TEXT("五里店"), TEXT("delivery"), 19420.f, 11.5f, TEXT("cq_jb"), TEXT("")),
		MkStop(TEXT("cq_yubei"), TEXT("渝北空港"), TEXT("pickup"), 20150.f, 11.5f, TEXT("cq_pl"), TEXT("")),
		MkStop(TEXT("cq_huangjuewan"), TEXT("黄桷湾"), TEXT("delivery"), 20750.f, 11.5f, TEXT("cq_pl"), TEXT("")),
		MkStop(TEXT("cq_panlong"), TEXT("盘龙立交"), TEXT("delivery"), 21950.f, 11.5f, TEXT("cq_pl"), TEXT("cq_panlong")),
		MkStop(TEXT("cq_cuntan"), TEXT("寸滩"), TEXT("pickup"), 22500.f, 11.5f, TEXT("cq_pl"), TEXT("")),
	};
	// ---- M5 global elevation: 8 m (南滨路江岸) .. 62 m (李子坝山道/盘龙立交), 54 m relief. Long grades (2-3%), hairpins on
	// the 李子坝 switchbacks, and multi-level ramps at 盘龙. 西安/成都 are 0-10 m gentle undulation (see their recipes).
	C.ElevKnots = MkElev({
		{0,34},{300,37},{900,42},{1600,46},{2350,50},{2900,46},{3100,36},{3500,26},
		{3900,20},{4500,16},{5200,13},{6000,11},{6900,10},{7600,12},{8200,18},{8600,27},
		{9000,38},{9400,50},{9800,58},{10200,62},{10600,55},{11000,44},{11300,38},{11800,34},
		{12200,32},{12800,24},{13400,15},{13900,10},{14400,8},{15000,9},{15600,12},{16200,11},
		{16800,13},{17190,16},{17600,22},{18100,30},{18600,38},{19100,43},{19890,46},{20400,52},
		{21000,58},{21600,61},{22000,62},{22500,58},{22900,51},{23269.5,44},
	});
	// ---- M5 four driveable branch loop roads (each leaves the artery at StartS and rejoins it at EndS; together with the
	// artery section between the two junctions it forms a real loop). World control points are generated from the artery's
	// actual Catmull-Rom geometry and verified clear of the artery (>=42 m), stops (>=15 m) and crossings; min curve radius
	// 82-467 m. Lengths: 2293 + 2369 + 2685 + 2528 = 9875 m (9.88 km). 4 signalised junctions (StartS of each branch,
	// drawn by the branch builder) + 2 internal signalised crossings (空港 960 m, 观音桥 805 m) = 6 new signalised
	// intersections. EndS junctions are unsignalised merges. Branch POIs are separate from the 35 artery stops.
	{
		FShanhaiBranchRoad B = MkBranch(TEXT("cq_airport_loop"), TEXT("渝北空港物流园环线"), TEXT("cq_pl"), -1, 21690.f, 23090.f, {
			{-1240.6f,1170.5f},{-1321.9f,979.2f},{-1312.0f,836.9f},{-1228.5f,741.3f},{-1088.8f,690.2f},{-910.5f,681.4f},
			{-710.9f,712.8f},{-507.6f,782.0f},{-318.1f,886.9f},{-159.8f,1025.3f},{-50.2f,1195.0f},{-6.7f,1393.7f},{-46.9f,1619.2f}
		}, 6.4f, 35.f, 2.0f, 960.f, 0.085f, 11.f);
		B.Stops.Add(MkStop(TEXT("cq_airport_logistics"), TEXT("空港物流园"), TEXT("pickup"), 1180.f, 5.4f, TEXT("cq_pl"), TEXT(""), 22.f));
		B.Stops.Add(MkStop(TEXT("cq_airport_coldchain"), TEXT("空港冷链仓"), TEXT("delivery"), 1820.f, 5.4f, TEXT("cq_pl"), TEXT(""), 20.f));
		C.Branches.Add(B);
	}
	{
		FShanhaiBranchRoad B = MkBranch(TEXT("cq_guanyinqiao_loop"), TEXT("观音桥—九街商业环线"), TEXT("cq_jb"), -1, 17790.f, 19590.f, {
			{-2426.0f,921.9f},{-2488.9f,710.4f},{-2481.4f,574.9f},{-2416.5f,508.7f},{-2307.4f,505.0f},{-2167.1f,557.3f},
			{-2008.7f,658.8f},{-1845.3f,802.7f},{-1690.0f,982.5f},{-1555.8f,1191.5f},{-1455.9f,1422.8f},{-1403.3f,1669.9f},{-1411.1f,1926.0f}
		}, 6.2f, 32.f, 2.0f, 805.f, 0.085f, 10.f);
		B.Stops.Add(MkStop(TEXT("cq_jiujie_parking"), TEXT("九街停车场"), TEXT("service"), 1210.f, 5.4f, TEXT("cq_jb"), TEXT(""), 22.f));
		B.Stops.Add(MkStop(TEXT("cq_jiujie_nightmarket"), TEXT("九街夜市"), TEXT("delivery"), 1860.f, 5.4f, TEXT("cq_jb"), TEXT(""), 20.f));
		C.Branches.Add(B);
	}
	{
		FShanhaiBranchRoad B = MkBranch(TEXT("cq_nanbin_loop"), TEXT("南滨路—海棠溪滨江环线"), TEXT("cq_nbl"), 1, 15370.f, 17070.f, {
			{-3032.9f,3036.6f},{-2892.1f,3245.8f},{-2740.6f,3345.5f},{-2586.9f,3350.7f},{-2439.8f,3276.4f},{-2308.1f,3137.4f},
			{-2200.4f,2948.8f},{-2125.5f,2725.6f},{-2092.1f,2482.5f},{-2108.9f,2234.7f},{-2184.6f,1997.0f},{-2328.0f,1784.3f},{-2547.8f,1611.8f}
		}, 6.4f, 35.f, 1.5f, 0.f, 0.085f, 11.f);
		B.Stops.Add(MkStop(TEXT("cq_haitangxi_pier"), TEXT("海棠溪码头"), TEXT("pickup"), 1480.f, 5.4f, TEXT("cq_nbl"), TEXT(""), 22.f));
		B.Stops.Add(MkStop(TEXT("cq_haitangxi_view"), TEXT("海棠溪观景台"), TEXT("delivery"), 2180.f, 5.4f, TEXT("cq_nbl"), TEXT(""), 20.f));
		C.Branches.Add(B);
	}
	{
		FShanhaiBranchRoad B = MkBranch(TEXT("cq_ciqikou_loop"), TEXT("磁器口—沙坪坝老街环线"), TEXT("cq_cqk"), -1, 11280.f, 13380.f, {
			{-2293.8f,-286.5f},{-2126.3f,-90.7f},{-2022.0f,84.7f},{-1976.3f,242.1f},{-1984.6f,384.3f},{-2042.3f,513.9f},
			{-2144.7f,633.4f},{-2287.3f,745.4f},{-2465.4f,852.7f},{-2674.5f,957.8f},{-2909.9f,1063.2f},{-3166.9f,1171.7f},{-3441.1f,1285.9f}
		}, 6.2f, 32.f, 2.0f, 0.f, 0.085f, 10.f);
		B.Stops.Add(MkStop(TEXT("cq_shapingba_oldstreet"), TEXT("沙坪坝老街口"), TEXT("delivery"), 1400.f, 5.4f, TEXT("cq_cqk"), TEXT(""), 22.f));
		B.Stops.Add(MkStop(TEXT("cq_shapingba_teahouse"), TEXT("沙坪坝老茶馆"), TEXT("pickup"), 2080.f, 5.4f, TEXT("cq_cqk"), TEXT(""), 20.f));
		C.Branches.Add(B);
	}
	C.LocalCargo = { TEXT("火锅生鲜"), TEXT("重庆小面"), TEXT("涪陵榨菜"), TEXT("夜宵鲜配"), TEXT("家电百货"), TEXT("磁器口陈麻花") };
	C.Mechanics = { TEXT("山城坡道"), TEXT("两江夜景急送"), TEXT("火锅生鲜冷链") };
	C.Blurb = TEXT("8D 立体山城：23.3 km 连续干道串起 8 大街区，海拔从南滨路江岸 8 m 一路盘升到李子坝山道与盘龙立交 62 m——解放碑商圈的摩天霓虹、洪崖洞嘉陵江畔的吊脚楼老街、朝天门来福士的两江交汇、李子坝连续发卡弯长坡、磁器口古镇青石板老街、南滨路滨江长河带与南山夜景、观音桥九街不夜城，最后盘上盘龙·黄桷湾立交的多层回环开出城；另有 4 条可驾驶支路环线（空港物流园 / 观音桥—九街 / 南滨路—海棠溪 / 磁器口—沙坪坝）共 9.9 km，6 个新信号交叉口与 8 个支路停靠点。");
	return C;
}
