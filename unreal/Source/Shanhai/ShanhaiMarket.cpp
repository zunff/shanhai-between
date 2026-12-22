// Copyright (c) 2026 Shanhai Between. All Rights Reserved.
// M4 dynamic freight market + daily challenge + featured signature contracts.
// Deterministic by construction: everything is a pure function of (market salt, date, refresh counter, churn, level snapshot).
#include "ShanhaiMarket.h"
#include "ShanhaiCompany.h"
#include "ShanhaiExplore.h"
#include "Misc/DateTime.h"
#include "Algo/Sort.h"

namespace
{
	// ---------------- deterministic 32-bit RNG (xorshift32) ----------------
	struct FRng
	{
		uint32 S;
		explicit FRng(uint32 Seed) : S(Seed ? Seed : 0x6D2B79F5u) {}
		uint32 Next() { S ^= S << 13; S ^= S >> 17; S ^= S << 5; return S; }
		int32 Range(int32 N) { return N <= 0 ? 0 : (int32)(Next() % (uint32)N); }
		float Unit() { return (float)(Next() & 0xFFFFFFu) / 16777216.f; }
	};

	int32 GDateOverride = 0;

	int32 DayKeyOf(const FDateTime& D) { return D.GetYear() * 10000 + D.GetMonth() * 100 + D.GetDay(); }

	// ---------------- POI table (ids agreed with world-core) ----------------
	struct FPoiDef { const TCHAR* Id; const TCHAR* Name; };

	const TArray<FPoiDef>& PoiTable()
	{
		static TArray<FPoiDef> T;
		if (T.Num() == 0)
		{
			T = {
				{ TEXT("cq_warehouse"), TEXT("山城中心仓") }, { TEXT("cq_ranch"), TEXT("火锅生鲜仓") },
				{ TEXT("cq_jiefangbei"), TEXT("解放碑步行街") }, { TEXT("cq_hongyadong"), TEXT("洪崖洞") },
				{ TEXT("cq_libazi"), TEXT("李子坝") }, { TEXT("cq_chaotianmen"), TEXT("朝天门 · 来福士") },
				{ TEXT("cq_guanyinqiao"), TEXT("观音桥商圈") }, { TEXT("cq_nanbinlu"), TEXT("南滨路") },
				{ TEXT("cq_ciqikou"), TEXT("磁器口古镇") },
				// Chongqing XL-A expansion (23.3 km / 35 stops, city-chongqing): 26 new cq_* stops
				{ TEXT("cq_jiaochangkou"), TEXT("较场口") }, { TEXT("cq_linjiangmen"), TEXT("临江门") }, { TEXT("cq_baixiangjie"), TEXT("白象街") },
				{ TEXT("cq_jiabinlu"), TEXT("嘉滨路") }, { TEXT("cq_daxigou"), TEXT("大溪沟") }, { TEXT("cq_huanghuayuan"), TEXT("黄花园") },
				{ TEXT("cq_chaotianmen_dock"), TEXT("朝天门码头") }, { TEXT("cq_dongshuimen"), TEXT("东水门") }, { TEXT("cq_tanziqiao"), TEXT("弹子石") },
				{ TEXT("cq_eling"), TEXT("鹅岭") }, { TEXT("cq_lianglukou"), TEXT("两路口") }, { TEXT("cq_caiyuanba"), TEXT("菜园坝") },
				{ TEXT("cq_cqk_chenmabu"), TEXT("磁器口陈麻花") }, { TEXT("cq_cqk_tea"), TEXT("磁器口茶馆") }, { TEXT("cq_shapingba"), TEXT("沙坪坝") },
				{ TEXT("cq_longmenhao"), TEXT("龙门浩") }, { TEXT("cq_suodao"), TEXT("长江索道 · 东水门大桥") }, { TEXT("cq_nanshan"), TEXT("南山观景台") },
				{ TEXT("cq_haitang"), TEXT("海棠烟雨") }, { TEXT("cq_jiujie"), TEXT("九街") }, { TEXT("cq_huaxinjie"), TEXT("华新街") },
				{ TEXT("cq_wulidian"), TEXT("五里店") }, { TEXT("cq_yubei"), TEXT("渝北空港") }, { TEXT("cq_huangjuewan"), TEXT("黄桷湾") },
				{ TEXT("cq_panlong"), TEXT("盘龙立交") }, { TEXT("cq_cuntan"), TEXT("寸滩") },
				{ TEXT("xa_warehouse"), TEXT("长安物流园") }, { TEXT("xa_yongningmen"), TEXT("永宁门 · 城墙") },
				{ TEXT("xa_zhonglou"), TEXT("钟楼") }, { TEXT("xa_gulou"), TEXT("鼓楼") },
				{ TEXT("xa_huiminjie"), TEXT("回民街 · 钟鼓楼夜市") }, { TEXT("xa_dayanta"), TEXT("大雁塔 · 北广场") },
				{ TEXT("xa_datangu"), TEXT("大唐不夜城") }, { TEXT("xa_linTong"), TEXT("临潼 · 兵马俑") },
				// Xi'an XL-A expansion (24.77 km / 31 city stops, city-xian): 24 new xa_* stops
				{ TEXT("xa_gaoxinlu"), TEXT("高新路 · 科技园") }, { TEXT("xa_kejilu"), TEXT("科技路 · 软件园") }, { TEXT("xa_jinyelu"), TEXT("锦业路 · 金融中心") },
				{ TEXT("xa_gaoxinqu"), TEXT("高新 · 创业街区") }, { TEXT("xa_nanmen"), TEXT("南门 · 环城公园") }, { TEXT("xa_changlemen"), TEXT("长乐门 · 东门") },
				{ TEXT("xa_hepingmen"), TEXT("和平门 · 顺城巷") }, { TEXT("xa_beiyuanmen"), TEXT("北院门 · 回坊牌楼") }, { TEXT("xa_hanguangmen"), TEXT("含光门 · 城墙遗址") },
				{ TEXT("xa_sajinqiao"), TEXT("洒金桥 · 美食街") }, { TEXT("xa_yuxiangmen"), TEXT("玉祥门 · 城墙西") }, { TEXT("xa_dapiyuan"), TEXT("大皮院 · 回坊") },
				{ TEXT("xa_qiaozi"), TEXT("桥梓口 · 回坊西") }, { TEXT("xa_defuxiang"), TEXT("德福巷 · 咖啡街") }, { TEXT("xa_xiaoyanta"), TEXT("小雁塔 · 西安博物院") },
				{ TEXT("xa_shuyuanmen"), TEXT("书院门 · 古文化街") }, { TEXT("xa_beilin"), TEXT("西安碑林博物馆") }, { TEXT("xa_wenchangmen"), TEXT("文昌门 · 城墙南") },
				{ TEXT("xa_shaanxi_museum"), TEXT("陕西历史博物馆") }, { TEXT("xa_daciensi"), TEXT("大慈恩寺") }, { TEXT("xa_dayanwest"), TEXT("大雁塔西 · 音乐喷泉") },
				{ TEXT("xa_qujiangchi"), TEXT("曲江池遗址公园") }, { TEXT("xa_datangfurongyuan"), TEXT("大唐芙蓉园") }, { TEXT("xa_qujiang"), TEXT("曲江新区 · 创意谷") },
				{ TEXT("cd_warehouse"), TEXT("蓉城配送中心") }, { TEXT("cd_ranch"), TEXT("蓉城火锅仓") },
				{ TEXT("cd_chunxi"), TEXT("春熙路 · 太古里") }, { TEXT("cd_kuanzhai"), TEXT("宽窄巷子") },
				{ TEXT("cd_jinli"), TEXT("锦里 · 武侯祠") }, { TEXT("cd_jiuyanqiao"), TEXT("九眼桥") },
				{ TEXT("cd_tianfu"), TEXT("天府广场") }, { TEXT("cd_panda"), TEXT("熊猫基地") },
				{ TEXT("cd_caotang"), TEXT("杜甫草堂") }, { TEXT("cd_global"), TEXT("环球中心") },
				// Chengdu XL-A expansion (26.9 km / 32 stops, city-chengdu): 22 new cd_* stops
				{ TEXT("cd_panda_visitor"), TEXT("熊猫基地游客中心") }, { TEXT("cd_panda_bamboo"), TEXT("熊猫竹韵文创") },
				{ TEXT("cd_taikooli"), TEXT("太古里") }, { TEXT("cd_ifs"), TEXT("春熙路 IFS") },
				{ TEXT("cd_chunxi_food"), TEXT("春熙路小吃街") }, { TEXT("cd_taikoo"), TEXT("大慈寺 · 太古里北") },
				{ TEXT("cd_hotpot"), TEXT("老码头火锅") }, { TEXT("cd_tianfu_square"), TEXT("天府广场 · 盐市口") },
				{ TEXT("cd_renminpark"), TEXT("人民公园") }, { TEXT("cd_teahouse"), TEXT("鹤鸣茶社") },
				{ TEXT("cd_shaocheng"), TEXT("少城片区") }, { TEXT("cd_kuanzhai_lane"), TEXT("宽窄巷子 · 窄巷") },
				{ TEXT("cd_xichun"), TEXT("西村大院") }, { TEXT("cd_wuhouci"), TEXT("武侯祠") },
				{ TEXT("cd_jinli_street"), TEXT("锦里古街") }, { TEXT("cd_hejiangting"), TEXT("合江亭") },
				{ TEXT("cd_jiuyanqiao_bar"), TEXT("九眼桥酒吧街") }, { TEXT("cd_jingjiang"), TEXT("锦江绿道") },
				{ TEXT("cd_dufu_cottage"), TEXT("杜甫草堂 · 茅屋") }, { TEXT("cd_huanhuaxi"), TEXT("浣花溪公园") },
				{ TEXT("cd_gaoxin"), TEXT("高新南区") }, { TEXT("cd_global_mall"), TEXT("环球中心") },
				{ TEXT("cor_chengyu_sa"), TEXT("大足服务区") }, { TEXT("cor_yushan_sa"), TEXT("渝北服务区") },
				{ TEXT("cor_yushan_lintong"), TEXT("临潼服务区") }
			};
		}
		return T;
	}

	FString PoiName(const FString& Id)
	{
		for (const FPoiDef& P : PoiTable()) { if (Id == P.Id) return P.Name; }
		return Id;
	}

	// ---------------- cargo profiles (same 12 classes / same mechanics as M3.5) ----------------
	struct FCargoProfile
	{
		EShanhaiCargoType Type;
		const TCHAR* Name;
		float Frag, Temp, Safe;
		float Value;      // price multiplier
		float BaseWeight; // tonnes before the 0..3 t jitter
		int32 MinLevel;
		int32 Weight;     // draw weight
		bool bOwnOnly = false; // M5: 6 new classes only appear in the own-trailer tab / company pool (base 16 stays on the 12 M4 classes)
	};

	const TArray<FCargoProfile>& CargoProfiles()
	{
		static TArray<FCargoProfile> P;
		if (P.Num() == 0)
		{
			P = {
				{ EShanhaiCargoType::General, TEXT("普货"), 0.00f, 0.00f, 0.0f, 0.92f, 7.5f, 1, 22 },
				{ EShanhaiCargoType::Fragile, TEXT("急件"), 1.00f, 0.00f, 0.0f, 1.00f, 4.0f, 1, 16 },
				{ EShanhaiCargoType::ColdChain, TEXT("鲜货"), 0.00f, 1.00f, 16.0f, 1.02f, 8.0f, 1, 14 },
				{ EShanhaiCargoType::FragileColdChain, TEXT("鲜配"), 0.35f, 0.80f, 16.0f, 1.08f, 7.5f, 2, 10 },
				{ EShanhaiCargoType::Ceramic, TEXT("瓷陶"), 1.10f, 0.00f, 0.0f, 1.22f, 5.0f, 3, 7 },
				{ EShanhaiCargoType::HighValue, TEXT("高值"), 1.15f, 0.20f, 16.0f, 1.26f, 5.5f, 4, 7 },
				{ EShanhaiCargoType::Pharma, TEXT("医药"), 0.55f, 1.30f, 15.0f, 1.24f, 4.5f, 5, 6 },
				{ EShanhaiCargoType::FreshFlower, TEXT("鲜花"), 0.25f, 0.55f, 17.0f, 1.05f, 3.5f, 2, 7 },
				{ EShanhaiCargoType::Furniture, TEXT("家具"), 0.12f, 0.00f, 0.0f, 0.95f, 9.5f, 2, 6 },
				{ EShanhaiCargoType::TeaLeaf, TEXT("茶叶"), 0.95f, 0.30f, 17.0f, 1.05f, 4.5f, 2, 8 },
				{ EShanhaiCargoType::Seafood, TEXT("冰鲜"), 0.00f, 1.10f, 15.0f, 1.18f, 8.5f, 3, 8 },
				{ EShanhaiCargoType::Electronics, TEXT("电子"), 0.90f, 0.00f, 0.0f, 1.12f, 6.0f, 3, 8 },
				// ---- M5: 6 new classes (own-trailer tab + company pool only; not drawn by the base 16 dynamic generator) ----
				{ EShanhaiCargoType::SteelCoil, TEXT("钢材卷板"), 0.35f, 0.00f, 0.0f, 1.30f, 18.0f, 3, 0, true },
				{ EShanhaiCargoType::CementPrecast, TEXT("水泥预制件"), 0.45f, 0.00f, 0.0f, 1.20f, 15.0f, 3, 0, true },
				{ EShanhaiCargoType::GlassCurtain, TEXT("玻璃幕墙"), 1.20f, 0.00f, 0.0f, 1.38f, 9.5f, 4, 0, true },
				{ EShanhaiCargoType::ExpressParcel, TEXT("快递包裹"), 0.10f, 0.00f, 0.0f, 1.16f, 5.5f, 2, 0, true },
				{ EShanhaiCargoType::HomeAppliance, TEXT("大家电"), 0.75f, 0.00f, 0.0f, 1.18f, 8.5f, 3, 0, true },
				{ EShanhaiCargoType::SeasonalFruit, TEXT("时令水果"), 0.30f, 0.90f, 15.0f, 1.22f, 7.0f, 2, 0, true }
			};
		}
		return P;
	}

	int32 Round10(int32 V) { return FMath::RoundToInt((float)V / 10.f) * 10; }

	FContractStopDef MakeStop(const FString& Poi, const TCHAR* Action, int32 Weight, const FString& CargoTag)
	{
		FContractStopDef S;
		S.PoiId = Poi; S.Name = PoiName(Poi); S.Action = Action; S.RewardWeight = Weight; S.CargoTag = CargoTag;
		return S;
	}

	// POI order along the city drive route (ascending S; mirrors ShanhaiCityRecipe_*.inl). Contracts always emit
	// pickup -> (transfer) -> dropoff in this order, so the player never has to turn around against the one-way route.
	const TArray<FString>& CityPoiOrder(const FString& City)
	{
		static TArray<FString> Cq, Xa, Cd;
		if (Cq.Num() == 0)
		{
			// Chongqing XL-A (city-chongqing, 23.27 km): all 35 stops in ascending S (old 9 ids kept, 26 new)
			Cq = { TEXT("cq_warehouse"), TEXT("cq_jiaochangkou"), TEXT("cq_linjiangmen"), TEXT("cq_baixiangjie"), TEXT("cq_jiefangbei"), TEXT("cq_hongyadong"), TEXT("cq_jiabinlu"), TEXT("cq_daxigou"), TEXT("cq_huanghuayuan"), TEXT("cq_chaotianmen"), TEXT("cq_chaotianmen_dock"), TEXT("cq_dongshuimen"), TEXT("cq_tanziqiao"), TEXT("cq_eling"), TEXT("cq_libazi"), TEXT("cq_lianglukou"), TEXT("cq_caiyuanba"), TEXT("cq_ciqikou"), TEXT("cq_cqk_chenmabu"), TEXT("cq_cqk_tea"), TEXT("cq_shapingba"), TEXT("cq_ranch"), TEXT("cq_longmenhao"), TEXT("cq_suodao"), TEXT("cq_nanbinlu"), TEXT("cq_nanshan"), TEXT("cq_haitang"), TEXT("cq_guanyinqiao"), TEXT("cq_jiujie"), TEXT("cq_huaxinjie"), TEXT("cq_wulidian"), TEXT("cq_yubei"), TEXT("cq_huangjuewan"), TEXT("cq_panlong"), TEXT("cq_cuntan") };
			// Xi'an XL-A (city-xian, 24.77 km): 31 city stops in ascending S (xa_linTong at 3708 is a corridor-only landmark stop -> not a city POI)
			Xa = { TEXT("xa_gaoxinlu"), TEXT("xa_kejilu"), TEXT("xa_jinyelu"), TEXT("xa_gaoxinqu"), TEXT("xa_yongningmen"), TEXT("xa_nanmen"), TEXT("xa_changlemen"), TEXT("xa_hepingmen"), TEXT("xa_zhonglou"), TEXT("xa_gulou"), TEXT("xa_beiyuanmen"), TEXT("xa_hanguangmen"), TEXT("xa_sajinqiao"), TEXT("xa_yuxiangmen"), TEXT("xa_dapiyuan"), TEXT("xa_qiaozi"), TEXT("xa_huiminjie"), TEXT("xa_defuxiang"), TEXT("xa_xiaoyanta"), TEXT("xa_shuyuanmen"), TEXT("xa_beilin"), TEXT("xa_wenchangmen"), TEXT("xa_shaanxi_museum"), TEXT("xa_daciensi"), TEXT("xa_dayanta"), TEXT("xa_datangu"), TEXT("xa_dayanwest"), TEXT("xa_qujiangchi"), TEXT("xa_datangfurongyuan"), TEXT("xa_qujiang"), TEXT("xa_warehouse") };
			// Chengdu XL-A (city-chengdu, 26.89 km): all 32 stops in ascending S (old 10 ids kept, 22 new appended in S order)
			Cd = { TEXT("cd_panda"), TEXT("cd_panda_visitor"), TEXT("cd_panda_bamboo"), TEXT("cd_ranch"), TEXT("cd_taikooli"), TEXT("cd_ifs"), TEXT("cd_chunxi"), TEXT("cd_chunxi_food"), TEXT("cd_taikoo"), TEXT("cd_hotpot"), TEXT("cd_tianfu_square"), TEXT("cd_tianfu"), TEXT("cd_renminpark"), TEXT("cd_teahouse"), TEXT("cd_shaocheng"), TEXT("cd_kuanzhai"), TEXT("cd_kuanzhai_lane"), TEXT("cd_xichun"), TEXT("cd_wuhouci"), TEXT("cd_jinli"), TEXT("cd_jinli_street"), TEXT("cd_hejiangting"), TEXT("cd_jiuyanqiao"), TEXT("cd_anshun"), TEXT("cd_jiuyanqiao_bar"), TEXT("cd_jingjiang"), TEXT("cd_dufu_cottage"), TEXT("cd_caotang"), TEXT("cd_huanhuaxi"), TEXT("cd_gaoxin"), TEXT("cd_global_mall"), TEXT("cd_warehouse") };
		}
		if (City == TEXT("chongqing")) return Cq;
		if (City == TEXT("xian")) return Xa;
		if (City == TEXT("chengdu")) return Cd;
		static TArray<FString> Empty;
		return Empty;
	}

	// S (metres along the city drive route) of every POI, parallel to CityPoiOrder — used for realistic time limits.
	const TArray<float>& CityPoiS(const FString& City)
	{
		static TArray<float> Cq, Xa, Cd;
		if (Cq.Num() == 0)
		{
			Cq = { 46.f, 760.f, 1300.f, 1900.f, 2250.f, 3780.f, 4300.f, 4800.f, 5100.f, 6760.f, 7120.f, 7500.f, 7900.f, 8850.f, 9600.f, 10400.f, 10850.f, 11700.f, 12150.f, 12600.f, 13100.f, 13750.f, 13950.f, 14260.f, 14450.f, 15150.f, 16550.f, 18100.f, 18600.f, 19000.f, 19420.f, 20150.f, 20750.f, 21950.f, 22500.f };
			Xa = { 430.f, 1180.f, 1980.f, 2740.f, 5010.f, 5520.f, 5880.f, 6350.f, 7885.f, 8480.f, 8850.f, 9120.f, 9450.f, 9950.f, 10550.f, 11050.f, 11660.f, 12100.f, 13000.f, 14680.f, 15050.f, 15400.f, 17000.f, 17450.f, 18330.f, 18720.f, 19100.f, 20850.f, 21450.f, 22150.f, 24670.f };
			Cd = { 151.8f, 1047.9f, 1303.2f, 3717.4f, 4012.5f, 4298.6f, 4594.2f, 4872.5f, 5167.3f, 5462.7f, 7754.4f, 8137.5f, 8415.8f, 8693.1f, 11305.5f, 11679.7f, 11888.4f, 12244.2f, 14901.7f, 15214.8f, 15501.8f, 18479.1f, 18617.9f, 18748.6f, 18940.1f, 19200.6f, 22065.9f, 22291.9f, 22543.9f, 25296.2f, 25826.3f, 26774.8f };
		}
		if (City == TEXT("chongqing")) return Cq;
		if (City == TEXT("xian")) return Xa;
		if (City == TEXT("chengdu")) return Cd;
		static TArray<float> Empty;
		return Empty;
	}

	FString FlavourOf(const FString& City, int32 Pick)
	{
		if (City == TEXT("chongqing")) { static const TCHAR* F[] = { TEXT("山城坡道速运"), TEXT("两江夜景快线"), TEXT("雾都冷链专送"), TEXT("火锅生鲜急配"), TEXT("立体立交穿梭") }; return F[Pick % 5]; }
		if (City == TEXT("xian")) { static const TCHAR* F[] = { TEXT("长安古城快运"), TEXT("城墙环线专送"), TEXT("秦川夜游配送"), TEXT("长安文脉速递") }; return F[Pick % 4]; }
		if (City == TEXT("chengdu")) { static const TCHAR* F[] = { TEXT("蓉城平原速运"), TEXT("天府绿道鲜配"), TEXT("川味美食专送"), TEXT("熊猫文旅快线") }; return F[Pick % 4]; }
		static const TCHAR* F[] = { TEXT("成渝双城干线"), TEXT("渝陕长途专线") };
		return F[Pick % 2];
	}

	FString DedupeKey(const FShanhaiContractDef& D)
	{
		return FString::Printf(TEXT("%s|%d|%s|%s|%d"), *D.CityId, (int32)D.CargoType, *D.OriginPoi, *D.DestPoi, D.Stops.Num());
	}

	int32 BasePriceFor(float Km, float CargoValue, float UrgencyMul, int32 LevelSnap, float RngUnit)
	{
		const float LevelMul = 0.94f + 0.03f * (float)FMath::Clamp(LevelSnap, 1, 10);
		const float Raw = (1250.f + 120.f * Km) * CargoValue * UrgencyMul * LevelMul * (0.92f + RngUnit * 0.16f);
		return FMath::Max(500, Round10(FMath::RoundToInt(Raw)));
	}

	// ---------------- dynamic offer generator ----------------
	FMarketOffer MakeDynamic(uint32 Seed, int32 DateKey, int32 Refresh, int32 Slot, int32 LevelSnap, int32 ChurnIdx, int32 ForceCity = -1)
	{
		FRng R(Seed);
		FMarketOffer O;
		O.Slot = Slot; O.Refresh = Refresh; O.Churn = ChurnIdx; O.bReplacement = ChurnIdx > 0;
		FShanhaiContractDef D;
		D.bDynamic = true;
		D.FuelCost = 120;

		// 1) city (corridor only at Lv>=3)
		static const TCHAR* CityIds[4] = { TEXT("chongqing"), TEXT("xian"), TEXT("chengdu"), TEXT("corridor") };
		static const int32 CityW[4] = { 34, 25, 25, 16 };
		int32 TotalW = 0;
		for (int32 i = 0; i < 4; ++i) { if (i == 3 && LevelSnap < 3) continue; TotalW += CityW[i]; }
		int32 CityIdx = 0;
		if (ForceCity >= 0 && ForceCity < 4 && !(ForceCity == 3 && LevelSnap < 3))
		{
			CityIdx = ForceCity;
		}
		else
		{
			int32 Roll = R.Range(TotalW);
			for (int32 i = 0; i < 4; ++i)
			{
				if (i == 3 && LevelSnap < 3) continue;
				if (Roll < CityW[i]) { CityIdx = i; break; }
				Roll -= CityW[i];
			}
		}
		FString City = CityIds[CityIdx];
		D.CityId = City;

		// 2) cargo class (gated by level), weighted draw
		const TArray<FCargoProfile>& CP = CargoProfiles();
		int32 CargoW = 0;
		for (const FCargoProfile& P : CP) { if (!P.bOwnOnly && P.MinLevel <= LevelSnap) CargoW += P.Weight; }
		int32 CRoll = R.Range(CargoW);
		int32 CargoIdx = 0;
		for (int32 i = 0; i < CP.Num(); ++i)
		{
			if (CP[i].bOwnOnly || CP[i].MinLevel > LevelSnap) continue;
			if (CRoll < CP[i].Weight) { CargoIdx = i; break; }
			CRoll -= CP[i].Weight;
		}
		const FCargoProfile& P = CP[CargoIdx];

		// 3) route + stops
		FString FromCity, ToCity;
		float Km = 0.f;
		float SpanM = -1.f; // real POI-to-POI route span (city offers) for realistic time limits
		int32 Urgency = 0;
		const float UrgMul[3] = { 1.0f, 1.15f, 1.30f };
		int32 ShiftRoll = R.Range(100);
		FString Shift = ShiftRoll < 22 ? TEXT("morning") : (ShiftRoll < 64 ? TEXT("dusk") : TEXT("night"));

		if (City == TEXT("corridor"))
		{
			// Corridor direction always follows the recipe (成渝 G85: chengdu -> chongqing, 渝陕 G65: chongqing -> xian), so the
			// stops are ascending in composed S: origin city pickup -> (corridor service area) -> destination city dropoff.
			const bool bChengyu = R.Range(2) == 0;
			const bool bMid = R.Range(100) < 45;
			FString Orig, Dest, Mid;
			if (bChengyu)
			{
				FromCity = TEXT("chengdu"); ToCity = TEXT("chongqing");
				Orig = R.Range(2) == 0 ? TEXT("cd_ranch") : TEXT("cd_warehouse");
				Dest = R.Range(2) == 0 ? TEXT("cq_warehouse") : TEXT("cq_nanbinlu");
				Mid = TEXT("cor_chengyu_sa");
			}
			else
			{
				FromCity = TEXT("chongqing"); ToCity = TEXT("xian");
				Orig = R.Range(2) == 0 ? TEXT("cq_ranch") : TEXT("cq_warehouse");
				Dest = R.Range(2) == 0 ? TEXT("xa_warehouse") : TEXT("xa_yongningmen");
				Mid = R.Range(2) == 0 ? TEXT("cor_yushan_sa") : TEXT("cor_yushan_lintong");
			}
			Km = 18.5f + 0.1f * (float)R.Range(35);
			D.Stops.Add(MakeStop(Orig, TEXT("pickup"), 1, P.Name));
			if (bMid) D.Stops.Add(MakeStop(Mid, TEXT("transfer"), 3, P.Name));
			D.Stops.Add(MakeStop(Dest, TEXT("dropoff"), 1, P.Name));
			D.bLongHaul = true;
			Urgency = R.Range(100) < 70 ? 0 : (R.Range(100) < 75 ? 1 : 2);
		}
		else
		{
			FromCity = City; ToCity = City;
			const TArray<FString>& Order = CityPoiOrder(City);
			const TArray<float>& SArr = CityPoiS(City);
			const int32 N = FMath::Max(3, Order.Num());
			const int32 StopRoll = R.Range(100);
			if (StopRoll < 22)
			{
				// 1-stop: cargo already loaded -> single dropoff at a landmark / delivery point (never the first depot)
				const int32 Idx = 1 + R.Range(FMath::Max(1, N - 1));
				D.Stops.Add(MakeStop(Order[Idx], TEXT("dropoff"), 1, P.Name));
				Km = 3.6f + 0.1f * (float)R.Range(16);
			}
			else if (StopRoll < 70)
			{
				// 2-stop: pickup -> dropoff, ascending S
				int32 A = R.Range(N), B = R.Range(N);
				for (int32 Try = 0; Try < 8 && B == A; ++Try) B = R.Range(N);
				if (A > B) { const int32 Tmp = A; A = B; B = Tmp; }
				D.Stops.Add(MakeStop(Order[A], TEXT("pickup"), 1, P.Name));
				D.Stops.Add(MakeStop(Order[B], TEXT("dropoff"), 1, P.Name));
				Km = 4.8f + 0.1f * (float)R.Range(29);
				if (SArr.IsValidIndex(B) && SArr.IsValidIndex(A)) SpanM = SArr[B] - SArr[A];
			}
			else
			{
				// 3-stop: pickup -> transfer -> dropoff, ascending S
				int32 Idx[3] = { 0, 1, 2 }; int32 Got = 0;
				for (int32 Try = 0; Try < 48 && Got < 3; ++Try)
				{
					const int32 V = R.Range(N); bool bDup = false;
					for (int32 k = 0; k < Got; ++k) { if (Idx[k] == V) bDup = true; }
					if (!bDup) { Idx[Got++] = V; }
				}
				if (Got < 3) { Idx[0] = 0; Idx[1] = 1; Idx[2] = 2; }
				for (int32 a = 0; a < 2; ++a) for (int32 b = a + 1; b < 3; ++b) if (Idx[a] > Idx[b]) { const int32 Tmp = Idx[a]; Idx[a] = Idx[b]; Idx[b] = Tmp; }
				D.Stops.Add(MakeStop(Order[Idx[0]], TEXT("pickup"), 1, P.Name));
				D.Stops.Add(MakeStop(Order[Idx[1]], TEXT("transfer"), 3, P.Name));
				D.Stops.Add(MakeStop(Order[Idx[2]], TEXT("dropoff"), 1, P.Name));
				Km = 5.6f + 0.1f * (float)R.Range(25);
				if (SArr.IsValidIndex(Idx[2]) && SArr.IsValidIndex(Idx[0])) SpanM = SArr[Idx[2]] - SArr[Idx[0]];
			}
			const int32 URoll = R.Range(100);
			if (LevelSnap >= 3) Urgency = URoll < 56 ? 0 : (URoll < 86 ? 1 : 2);
			else Urgency = URoll < 62 ? 0 : (URoll < 90 ? 1 : 2);
		}

		// fill-in the definition
		D.Title = FString::Printf(TEXT("%s · %s"), *FlavourOf(City, R.Range(5)), P.Name);
		D.Origin = D.Stops[0].Name;
		D.Dest = D.Stops.Last().Name;
		D.OriginPoi = D.Stops[0].PoiId;
		D.DestPoi = D.Stops.Last().PoiId;
		D.CargoType = P.Type;
		D.CargoName = P.Name;
		D.Fragility = P.Frag; D.TempSensitivity = P.Temp; D.SafeSpeed = P.Safe;
		D.WeightT = FMath::RoundToFloat((P.BaseWeight + 0.1f * (float)R.Range(31) + (City == TEXT("corridor") ? 1.5f : 0.f) - (D.Stops.Num() == 1 ? 1.2f : 0.f)) * 10.f) / 10.f;
		D.Cargo = FString::Printf(TEXT("%s %.1f t"), P.Name, (float)D.WeightT);
		D.DistanceKm = FMath::RoundToFloat(Km * 10.f) / 10.f;
		D.Urgency = (float)Urgency;
		D.Shift = Shift;
		D.Weather = Shift == TEXT("night") ? TEXT("Night") : TEXT("Dusk");
		D.MinLevel = FMath::Clamp(FMath::Max(P.MinLevel, 1 + FMath::FloorToInt(D.DistanceKm / 6.f)), 1, 10);
		if (City == TEXT("corridor")) D.MinLevel = FMath::Max(D.MinLevel, 3);
		const int32 Base = BasePriceFor(D.DistanceKm, P.Value, UrgMul[Urgency], LevelSnap, R.Unit());
		D.BaseReward = Base;
		D.CleanBonus = Round10(FMath::RoundToInt((float)Base * 0.25f));
		const bool bTimed = Urgency >= 1 || Shift == TEXT("night") || R.Range(100) < 15;
		if (bTimed)
		{
			// City time limits follow the REAL POI-to-POI route span (Chongqing/Xi'an are compressed ~1.2-1.8 km streets,
			// Chengdu XL-A is 26.9 km), corridor limits follow the declared corridor km (18.5-21.9 km).
			D.TimeLimit = City == TEXT("corridor")
				? (float)FMath::RoundToInt(D.DistanceKm * 1000.f / 16.f * 1.85f + 70.f)
				: (float)FMath::Max(45, FMath::RoundToInt((SpanM > 0.f ? SpanM : D.DistanceKm * 1000.f) / 12.5f * 1.55f + 25.f + (float)R.Range(15)));
			D.TimeBonus = Round10(FMath::RoundToInt((float)Base * 0.15f));
		}
		D.BonusReward = 0;
		D.Id = ChurnIdx > 0
			? FString::Printf(TEXT("dynr_%d_%d_%d"), DateKey, Refresh, ChurnIdx)
			: FString::Printf(TEXT("dyn_%d_%d_%d"), DateKey, Refresh, Slot);
		O.Def = D;
		O.Urgency = Urgency;
		return O;
	}

	uint32 BaseSeedRaw(uint32 Salt, int32 DateKey, int32 Refresh)
	{
		return ShanhaiCareer::MixSeed(ShanhaiCareer::MixSeed(Salt, (uint32)DateKey), (uint32)Refresh * 2654435761u + 0x9E3779B9u);
	}

	float P_ValueOf(EShanhaiCargoType T);

	// ---------------- daily challenge generator (date only) ----------------
	FMarketOffer MakeDaily(int32 DateKey, int32 Index)
	{
		FRng R(ShanhaiCareer::MixSeed((uint32)DateKey, 0xDA11u + (uint32)Index * 131u));
		static const TCHAR* CityIds[3] = { TEXT("chongqing"), TEXT("xian"), TEXT("chengdu") };
		const int32 CityIdx = (Index == 0) ? (int32)((uint32)DateKey % 3u) : (int32)(((uint32)DateKey + 1u) % 3u);
		const FString City = CityIds[CityIdx];
		const TArray<FString>& Order = CityPoiOrder(City);
		const int32 N = Order.Num();
		FMarketOffer O;
		O.Slot = Index; O.Refresh = 0; O.Churn = 0;
		FShanhaiContractDef D;
		D.bDaily = true; D.DailyDay = DateKey; D.FuelCost = 120;
		D.CityId = City;
		FString FromCity = City, ToCity = City;

		if (Index == 0)
		{
			// 全城急件 (city, 2 stops, timed, Fragile / FreshFlower alternating)
			const EShanhaiCargoType Type = (DateKey % 2 == 0) ? EShanhaiCargoType::Fragile : EShanhaiCargoType::FreshFlower;
			const FCargoProfile* P = CargoProfiles().FindByPredicate([Type](const FCargoProfile& X) { return X.Type == Type; });
			// ascending S: pickup at a lower-S stop, dropoff at a higher-S stop
			int32 A = R.Range(N - 1); const int32 B = A + 1 + R.Range(FMath::Max(1, N - 1 - A));
			D.Stops.Add(MakeStop(Order[A], TEXT("pickup"), 1, P->Name));
			D.Stops.Add(MakeStop(Order[B], TEXT("dropoff"), 1, P->Name));
			D.DistanceKm = FMath::RoundToFloat((4.8f + 0.1f * (float)(DateKey % 20)) * 10.f) / 10.f;
			D.Title = FString::Printf(TEXT("每日挑战 · 全城急件 · %s"), *ShanhaiExplore::CityName(City));
			D.CargoType = Type; D.Fragility = P->Frag; D.TempSensitivity = P->Temp; D.SafeSpeed = P->Safe;
			D.CargoName = P->Name;
			D.WeightT = FMath::RoundToFloat((P->BaseWeight - 0.8f) * 10.f) / 10.f;
			D.Urgency = 1.f; D.Shift = TEXT("morning"); D.Weather = TEXT("Dusk");
			D.MinLevel = 1;
			D.TimeLimit = (float)FMath::RoundToInt(D.DistanceKm * 1000.f / 12.5f * 1.7f + 45.f);
			D.BonusReward = -1; // sentinel -> 35% of base, filled below
		}
		else if (Index == 1)
		{
			// 高值专送 (city, 3 stops, HighValue / Ceramic alternating)
			const EShanhaiCargoType Type = (DateKey % 2 == 0) ? EShanhaiCargoType::HighValue : EShanhaiCargoType::Ceramic;
			const FCargoProfile* P = CargoProfiles().FindByPredicate([Type](const FCargoProfile& X) { return X.Type == Type; });
			int32 Idx[3] = { 0, 1, 2 }; int32 Got = 0;
			for (int32 Try = 0; Try < 48 && Got < 3; ++Try) { const int32 V = R.Range(N); bool bDup = false; for (int32 k = 0; k < Got; ++k) { if (Idx[k] == V) bDup = true; } if (!bDup) { Idx[Got++] = V; } }
			if (Got < 3) { Idx[0] = 0; Idx[1] = 1; Idx[2] = 2; }
			for (int32 a = 0; a < 2; ++a) for (int32 b = a + 1; b < 3; ++b) if (Idx[a] > Idx[b]) { const int32 Tmp = Idx[a]; Idx[a] = Idx[b]; Idx[b] = Tmp; }
			D.Stops.Add(MakeStop(Order[Idx[0]], TEXT("pickup"), 1, P->Name));
			D.Stops.Add(MakeStop(Order[Idx[1]], TEXT("transfer"), 3, P->Name));
			D.Stops.Add(MakeStop(Order[Idx[2]], TEXT("dropoff"), 1, P->Name));
			D.DistanceKm = FMath::RoundToFloat((5.8f + 0.1f * (float)((DateKey + 3) % 20)) * 10.f) / 10.f;
			D.Title = FString::Printf(TEXT("每日挑战 · 高值专送 · %s"), *ShanhaiExplore::CityName(City));
			D.CargoType = Type; D.Fragility = P->Frag; D.TempSensitivity = P->Temp; D.SafeSpeed = P->Safe;
			D.CargoName = P->Name;
			D.WeightT = FMath::RoundToFloat((P->BaseWeight + 0.6f) * 10.f) / 10.f;
			D.Urgency = 0.f; D.Shift = TEXT("dusk"); D.Weather = TEXT("Dusk");
			D.MinLevel = 2;
			D.BonusReward = -1; // sentinel -> 30% of base
		}
		else
		{
			// 跨城长途 (corridor, 2 stops, timed, ColdChain / Seafood, LongHaul)
			const bool bChengyu = (DateKey % 2 == 0);
			const EShanhaiCargoType Type = (DateKey % 2 == 0) ? EShanhaiCargoType::ColdChain : EShanhaiCargoType::Seafood;
			const FCargoProfile* P = CargoProfiles().FindByPredicate([Type](const FCargoProfile& X) { return X.Type == Type; });
			if (bChengyu)
			{
				// recipe direction: 成渝高速 G85 chengdu -> chongqing
				FromCity = TEXT("chengdu"); ToCity = TEXT("chongqing");
				D.Stops.Add(MakeStop(TEXT("cd_ranch"), TEXT("pickup"), 1, P->Name));
				D.Stops.Add(MakeStop(TEXT("cq_warehouse"), TEXT("dropoff"), 1, P->Name));
			}
			else
			{
				FromCity = TEXT("chongqing"); ToCity = TEXT("xian");
				D.Stops.Add(MakeStop(TEXT("cq_ranch"), TEXT("pickup"), 1, P->Name));
				D.Stops.Add(MakeStop(TEXT("xa_yongningmen"), TEXT("dropoff"), 1, P->Name));
			}
			D.CityId = TEXT("corridor"); D.bLongHaul = true;
			D.DistanceKm = FMath::RoundToFloat((19.0f + 0.1f * (float)(DateKey % 15)) * 10.f) / 10.f;
			D.Title = FString::Printf(TEXT("每日挑战 · 跨城长途 · %s"), bChengyu ? TEXT("成渝线") : TEXT("渝陕线"));
			D.CargoType = Type; D.Fragility = P->Frag; D.TempSensitivity = P->Temp; D.SafeSpeed = P->Safe;
			D.CargoName = P->Name;
			D.WeightT = FMath::FloorToFloat((P->BaseWeight + 0.5f) * 10.f) / 10.f;
			D.Urgency = 1.f; D.Shift = TEXT("night"); D.Weather = TEXT("Night");
			D.MinLevel = 2;
			D.TimeLimit = (float)FMath::RoundToInt(D.DistanceKm * 1000.f / 16.f * 1.9f + 80.f);
			D.BonusReward = -1; // sentinel -> 40% of base
		}

		D.FromCity = FromCity; D.ToCity = ToCity;
		D.Origin = D.Stops[0].Name; D.Dest = D.Stops.Last().Name;
		D.OriginPoi = D.Stops[0].PoiId; D.DestPoi = D.Stops.Last().PoiId;
		D.Cargo = FString::Printf(TEXT("%s %.1f t"), *D.CargoName, (float)D.WeightT);
		const float UrgMul = (Index == 0) ? 1.15f : 1.0f;
		const int32 Base = BasePriceFor(D.DistanceKm, P_ValueOf(D.CargoType), UrgMul, 1, 0.5f);
		D.BaseReward = Base;
		D.CleanBonus = Round10(FMath::RoundToInt((float)Base * 0.25f));
		if (D.TimeLimit > 0.f) D.TimeBonus = Round10(FMath::RoundToInt((float)Base * 0.15f));
		const float BonusPct = Index == 0 ? 0.35f : (Index == 1 ? 0.30f : 0.40f);
		D.BonusReward = Round10(FMath::RoundToInt((float)Base * BonusPct));
		D.Id = FString::Printf(TEXT("daily_%d_%d"), DateKey, Index);
		O.Def = D;
		O.Urgency = Index == 0 ? 1 : 0;
		return O;
	}

	float P_ValueOf(EShanhaiCargoType T)
	{
		for (const FCargoProfile& P : CargoProfiles()) { if (P.Type == T) return P.Value; }
		return 1.f;
	}
}

namespace ShanhaiMarket
{
	// ---------------- date helpers ----------------
	int32 TodayKey()
	{
		if (GDateOverride > 0) return GDateOverride;
		return DayKeyOf(FDateTime::Now());
	}
	void SetDateOverride(int32 YYYYMMDD) { GDateOverride = YYYYMMDD; }
	int32 DateOverride() { return GDateOverride; }

	// M5: game-clock date helpers. Scripts that call SetDateOverride keep the old deterministic behaviour.
	int32 GameTodayKey(const FShanhaiCareer& C)
	{
		if (GDateOverride > 0) return GDateOverride;
		return ShanhaiCompany::GameDateKey(C);
	}
	int64 GameNowSeconds(const FShanhaiCareer& C)
	{
		if (GDateOverride > 0) return FDateTime::UtcNow().ToUnixTimestamp();
		return C.GameMinutes * 60;
	}

	int32 YesterdayOf(int32 DayKey)
	{
		const int32 Y = DayKey / 10000, M = (DayKey / 100) % 100, D = DayKey % 100;
		if (Y < 2000 || M < 1 || M > 12 || D < 1 || D > 31) return 0;
		const FDateTime T(Y, M, D);
		return DayKeyOf(T - FTimespan::FromDays(1));
	}

	FString DayLabel(int32 DayKey)
	{
		return FString::Printf(TEXT("%d月%d日"), (DayKey / 100) % 100, DayKey % 100);
	}

	int32 SecondsToMidnight()
	{
		const FDateTime Now = FDateTime::Now();
		const FDateTime Next(Now.GetYear(), Now.GetMonth(), Now.GetDay(), 0, 0, 0);
		const int64 Left = (Next + FTimespan::FromDays(1) - Now).GetTotalSeconds();
		return (int32)FMath::Clamp<int64>(Left, 0, 86400);
	}

	int32 MarketIntervalSec() { return 600; }
	int32 GarageRefreshMinSec() { return 120; }

	int32 SecondsToMidnight(const FShanhaiCareer& C)
	{
		if (GDateOverride > 0) return SecondsToMidnight();
		const int32 Min = ShanhaiCompany::GameClockMinuteOfDay(C);
		return (1440 - Min) * 60;
	}

	int32 SecondsToMarketRefresh(const FShanhaiCareer& C)
	{
		if (C.MarketLastRefreshUtc <= 0) return 0;
		const int64 Now = GameNowSeconds(C);
		return (int32)FMath::Clamp<int64>(MarketIntervalSec() - (Now - C.MarketLastRefreshUtc), 0, MarketIntervalSec());
	}

	uint32 BaseSeedOf(const FShanhaiCareer& C, int32 DateKey, int32 Refresh)
	{
		return BaseSeedRaw((uint32)C.MarketSalt, DateKey, Refresh);
	}
	uint32 OfferSeedOf(const FShanhaiCareer& C, int32 DateKey, int32 Refresh, int32 Slot)
	{
		return ShanhaiCareer::MixSeed(BaseSeedOf(C, DateKey, Refresh), (uint32)Slot * 0x9E3779B1u + 0x12345u);
	}

	// ---------------- featured contracts (15) ----------------
	const TArray<FShanhaiContractDef>& FeaturedContracts()
	{
		static TArray<FShanhaiContractDef> List;
		if (List.Num() == 0)
		{
			struct FStopInit { const TCHAR* Poi; const TCHAR* Action; int32 Weight; };
			auto Add = [](const TCHAR* Id, const TCHAR* Title, const TCHAR* City, const TCHAR* FromCity, const TCHAR* ToCity,
				std::initializer_list<FStopInit> Stops, const TCHAR* CargoName, EShanhaiCargoType Type, float Frag, float Temp, float Safe,
				float WeightT, int32 MinLevel, float Km, int32 Base, int32 Clean, float TimeLimit, int32 TimeBonus, const TCHAR* Shift)
			{
				FShanhaiContractDef D;
				D.Id = Id; D.Title = Title; D.CityId = City;
				D.FromCity = (FromCity && *FromCity) ? FromCity : City;
				D.ToCity = (ToCity && *ToCity) ? ToCity : City;
				for (const FStopInit& S : Stops) D.Stops.Add(MakeStop(S.Poi, S.Action, S.Weight, CargoName));
				D.Origin = D.Stops[0].Name; D.Dest = D.Stops.Last().Name;
				D.OriginPoi = D.Stops[0].PoiId; D.DestPoi = D.Stops.Last().PoiId;
				D.CargoType = Type; D.CargoName = CargoName;
				D.Cargo = FString::Printf(TEXT("%s %.1f t"), CargoName, WeightT);
				D.Fragility = Frag; D.TempSensitivity = Temp; D.SafeSpeed = Safe;
				D.WeightT = WeightT; D.MinLevel = MinLevel; D.DistanceKm = Km;
				D.BaseReward = Base; D.CleanBonus = Clean;
				D.TimeLimit = TimeLimit; D.TimeBonus = TimeBonus;
				D.Shift = Shift; D.Weather = FString(Shift) == TEXT("night") ? TEXT("Night") : TEXT("Dusk");
				D.Urgency = 0.f; D.bFeatured = true;
				D.bLongHaul = FString(City) == TEXT("corridor"); // long-haul = inter-city corridor only (city contracts never count)
				D.BonusReward = Round10(FMath::RoundToInt((float)Base * 0.08f)); // signature bonus
				D.FuelCost = 120;
				D.DistanceKm = Km;
				List.Add(D);
			};
			// ---------------- 重庆 5 ----------------
			Add(TEXT("feat_cq_hyd_night"), TEXT("洪崖洞夜景急送 · 火锅冷链"), TEXT("chongqing"), TEXT(""), TEXT(""),
				{ { TEXT("cq_hongyadong"), TEXT("pickup"), 1 }, { TEXT("cq_chaotianmen"), TEXT("transfer"), 3 }, { TEXT("cq_guanyinqiao"), TEXT("dropoff"), 1 } },
				TEXT("鲜毛肚"), EShanhaiCargoType::FragileColdChain, 0.35f, 0.85f, 16.0f, 8.4f, 2, 14.3f, 2900, 720, 1800.f, 520, TEXT("night"));
			Add(TEXT("feat_cq_libazi"), TEXT("李子坝穿楼 · 文创打卡件"), TEXT("chongqing"), TEXT(""), TEXT(""),
				{ { TEXT("cq_jiefangbei"), TEXT("pickup"), 1 }, { TEXT("cq_libazi"), TEXT("dropoff"), 1 } },
				TEXT("文创相机"), EShanhaiCargoType::Fragile, 1.00f, 0.0f, 0.0f, 3.2f, 1, 7.4f, 1750, 430, 0.f, 0, TEXT("dusk"));
			Add(TEXT("feat_cq_suodao"), TEXT("长江索道 · 江岸药急送"), TEXT("chongqing"), TEXT(""), TEXT(""),
				{ { TEXT("cq_eling"), TEXT("pickup"), 1 }, { TEXT("cq_libazi"), TEXT("transfer"), 3 }, { TEXT("cq_nanbinlu"), TEXT("dropoff"), 1 } },
				TEXT("江岸药剂"), EShanhaiCargoType::Pharma, 0.55f, 1.30f, 15.0f, 4.8f, 3, 5.6f, 3200, 760, 720.f, 560, TEXT("night"));
			Add(TEXT("feat_cq_panlong"), TEXT("盘龙立交 · 山城重钢"), TEXT("chongqing"), TEXT(""), TEXT(""),
				{ { TEXT("cq_chaotianmen"), TEXT("pickup"), 1 }, { TEXT("cq_nanbinlu"), TEXT("dropoff"), 1 } },
				TEXT("钢构件"), EShanhaiCargoType::General, 0.0f, 0.0f, 0.0f, 16.0f, 2, 7.7f, 2500, 600, 0.f, 0, TEXT("dusk"));
			Add(TEXT("feat_cq_ciqikou"), TEXT("磁器口 · 盖碗茶与麻花"), TEXT("chongqing"), TEXT(""), TEXT(""),
				{ { TEXT("cq_ciqikou"), TEXT("pickup"), 1 }, { TEXT("cq_cqk_chenmabu"), TEXT("transfer"), 3 }, { TEXT("cq_guanyinqiao"), TEXT("dropoff"), 1 } },
				TEXT("明前茶"), EShanhaiCargoType::TeaLeaf, 0.95f, 0.30f, 17.0f, 4.6f, 2, 6.4f, 2300, 560, 820.f, 420, TEXT("dusk"));
			// ---------------- 西安 4 ----------------
			Add(TEXT("feat_xa_ruins"), TEXT("城墙文物专运 · 永宁门"), TEXT("xian"), TEXT(""), TEXT(""),
				{ { TEXT("xa_yongningmen"), TEXT("pickup"), 1 }, { TEXT("xa_zhonglou"), TEXT("transfer"), 3 }, { TEXT("xa_gulou"), TEXT("dropoff"), 1 } },
				TEXT("文物箱"), EShanhaiCargoType::Ceramic, 1.10f, 0.0f, 0.0f, 5.8f, 4, 3.5f, 3700, 880, 0.f, 0, TEXT("dusk"));
			Add(TEXT("feat_xa_huimin"), TEXT("回民街 · 长安夜宴"), TEXT("xian"), TEXT(""), TEXT(""),
				{ { TEXT("xa_gulou"), TEXT("pickup"), 1 }, { TEXT("xa_huiminjie"), TEXT("transfer"), 3 }, { TEXT("xa_datangu"), TEXT("dropoff"), 1 } },
				TEXT("夜宴食材"), EShanhaiCargoType::ColdChain, 0.0f, 1.00f, 16.0f, 7.8f, 2, 10.2f, 2550, 600, 1295.f, 420, TEXT("night"));
			Add(TEXT("feat_xa_bingmayong"), TEXT("兵马俑 · 临潼专线"), TEXT("corridor"), TEXT("chongqing"), TEXT("xian"),
				{ { TEXT("cq_warehouse"), TEXT("pickup"), 1 }, { TEXT("cor_yushan_lintong"), TEXT("transfer"), 3 }, { TEXT("xa_yongningmen"), TEXT("dropoff"), 1 } },
				TEXT("陶俑文创"), EShanhaiCargoType::HighValue, 1.15f, 0.20f, 16.0f, 9.6f, 5, 22.0f, 4300, 980, 2545.f, 600, TEXT("dusk"));
			Add(TEXT("feat_xa_dayanta"), TEXT("大雁塔 · 不夜城灯彩"), TEXT("xian"), TEXT(""), TEXT(""),
				{ { TEXT("xa_zhonglou"), TEXT("pickup"), 1 }, { TEXT("xa_dayanta"), TEXT("transfer"), 3 }, { TEXT("xa_datangu"), TEXT("dropoff"), 1 } },
				TEXT("灯彩展板"), EShanhaiCargoType::Fragile, 1.00f, 0.0f, 0.0f, 4.2f, 1, 10.8f, 1950, 480, 1368.f, 380, TEXT("night"));
			// ---------------- 成都 4 ----------------
			Add(TEXT("feat_cd_panda"), TEXT("熊猫基地 · 文创早班"), TEXT("chengdu"), TEXT(""), TEXT(""),
				{ { TEXT("cd_panda"), TEXT("pickup"), 1 }, { TEXT("cd_kuanzhai"), TEXT("dropoff"), 1 } },
				TEXT("熊猫文创"), EShanhaiCargoType::Fragile, 1.00f, 0.0f, 0.0f, 3.5f, 1, 11.5f, 2250, 560, 0.f, 0, TEXT("morning"));
			Add(TEXT("feat_cd_hotpot"), TEXT("宽窄巷子 · 蓉城火锅冷链"), TEXT("chengdu"), TEXT(""), TEXT(""),
				{ { TEXT("cd_ranch"), TEXT("pickup"), 1 }, { TEXT("cd_kuanzhai"), TEXT("transfer"), 3 }, { TEXT("cd_jinli"), TEXT("dropoff"), 1 } },
				TEXT("火锅食材"), EShanhaiCargoType::FragileColdChain, 0.35f, 0.85f, 16.0f, 8.2f, 3, 11.5f, 3600, 860, 1451.f, 560, TEXT("night"));
			Add(TEXT("feat_cd_global"), TEXT("环球中心 · 电子集配"), TEXT("chengdu"), TEXT(""), TEXT(""),
				{ { TEXT("cd_ifs"), TEXT("pickup"), 1 }, { TEXT("cd_tianfu_square"), TEXT("transfer"), 3 }, { TEXT("cd_global_mall"), TEXT("dropoff"), 1 } },
				TEXT("电子模组"), EShanhaiCargoType::Electronics, 0.90f, 0.0f, 0.0f, 6.4f, 4, 21.5f, 4200, 980, 2694.f, 560, TEXT("dusk"));
			Add(TEXT("feat_cd_caotang"), TEXT("草堂 · 川茶雅集"), TEXT("chengdu"), TEXT(""), TEXT(""),
				{ { TEXT("cd_kuanzhai"), TEXT("pickup"), 1 }, { TEXT("cd_jinli"), TEXT("transfer"), 3 }, { TEXT("cd_caotang"), TEXT("dropoff"), 1 } },
				TEXT("川茶"), EShanhaiCargoType::TeaLeaf, 0.95f, 0.30f, 17.0f, 4.8f, 2, 10.6f, 2900, 700, 1341.f, 460, TEXT("morning"));
			// ---------------- 城际走廊 2 ----------------
			Add(TEXT("feat_cor_chengyu"), TEXT("成渝冷链 · 双城直达"), TEXT("corridor"), TEXT("chengdu"), TEXT("chongqing"),
				{ { TEXT("cd_ranch"), TEXT("pickup"), 1 }, { TEXT("cor_chengyu_sa"), TEXT("transfer"), 3 }, { TEXT("cq_warehouse"), TEXT("dropoff"), 1 } },
				TEXT("成渝鲜货"), EShanhaiCargoType::ColdChain, 0.0f, 1.00f, 16.0f, 10.5f, 4, 20.0f, 5200, 1200, 2320.f, 700, TEXT("night"));
			Add(TEXT("feat_cor_yushan"), TEXT("渝陕文脉 · 长安文物回运"), TEXT("corridor"), TEXT("chongqing"), TEXT("xian"),
				{ { TEXT("cq_chaotianmen"), TEXT("pickup"), 1 }, { TEXT("cor_yushan_lintong"), TEXT("transfer"), 3 }, { TEXT("xa_yongningmen"), TEXT("dropoff"), 1 } },
				TEXT("文物箱"), EShanhaiCargoType::Ceramic, 1.10f, 0.0f, 0.0f, 6.8f, 6, 24.0f, 6800, 1500, 2770.f, 900, TEXT("dusk"));
		}
		return List;
	}

	const FShanhaiContractDef* FindFeatured(const FString& Id)
	{
		for (const FShanhaiContractDef& D : FeaturedContracts()) { if (D.Id == Id) return &D; }
		return nullptr;
	}

	// ---------------- generation ----------------
	TArray<FMarketOffer> GenerateBaseOffers(const FShanhaiCareer& C, int32 DateKey, int32 Refresh, int32 LevelSnapshot)
	{
		TArray<FMarketOffer> Out;
		TSet<FString> Keys;
		// Balanced, deterministically shuffled city bag -> every 16-offer batch has a guaranteed city mix:
		//   Lv1-2: chongqing 6 / xian 5 / chengdu 5;  Lv3+: chongqing 5 / xian 4 / chengdu 4 / corridor 3.
		TArray<int32> Bag;
		if (LevelSnapshot >= 3) { for (int32 i = 0; i < 5; ++i) Bag.Add(0); for (int32 i = 0; i < 4; ++i) { Bag.Add(1); Bag.Add(2); } for (int32 i = 0; i < 3; ++i) Bag.Add(3); }
		else { for (int32 i = 0; i < 6; ++i) Bag.Add(0); for (int32 i = 0; i < 5; ++i) { Bag.Add(1); Bag.Add(2); } }
		FRng Shuffle(BaseSeedOf(C, DateKey, Refresh) ^ 0xA5A5A5A5u);
		for (int32 i = Bag.Num() - 1; i > 0; --i) { const int32 j = Shuffle.Range(i + 1); Bag.Swap(i, j); }
		for (int32 Slot = 0; Slot < 16; ++Slot)
		{
			const uint32 Seed0 = OfferSeedOf(C, DateKey, Refresh, Slot);
			FMarketOffer O;
			for (int32 Try = 0; Try < 16; ++Try)
			{
				O = MakeDynamic(ShanhaiCareer::MixSeed(Seed0, 0x51u + (uint32)Try * 17u), DateKey, Refresh, Slot, LevelSnapshot, 0, Bag.IsValidIndex(Slot) ? Bag[Slot] : -1);
				const FString Key = DedupeKey(O.Def);
				if (!Keys.Contains(Key)) { Keys.Add(Key); break; }
			}
			Out.Add(O);
		}
		return Out;
	}

	TArray<FMarketOffer> MarketOffers(const FShanhaiCareer& C)
	{
		const int32 DateKey = C.MarketDay > 0 ? C.MarketDay : GameTodayKey(C);
		const int32 Refresh = C.MarketRefresh;
		const int32 LevelSnap = C.MarketLevel > 0 ? C.MarketLevel : FMath::Clamp(C.Level, 1, 10);
		const TArray<FMarketOffer> Base = GenerateBaseOffers(C, DateKey, Refresh, LevelSnap);
		TArray<FMarketOffer> Out;
		TSet<FString> Used;
		for (const FMarketOffer& O : Base)
		{
			if (C.MarketRemoved.Contains(O.Def.Id)) continue;
			Out.Add(O);
			Used.Add(DedupeKey(O.Def));
		}
		const uint32 BaseSeed = BaseSeedOf(C, DateKey, Refresh);
		const int32 Churn = FMath::Clamp(C.MarketChurn, 0, 15);
		for (int32 c = 1; c <= Churn; ++c)
		{
			const uint32 S0 = ShanhaiCareer::MixSeed(BaseSeed, 0xC0FFEEu + (uint32)c * 7919u);
			FMarketOffer O;
			for (int32 Try = 0; Try < 16; ++Try)
			{
				O = MakeDynamic(ShanhaiCareer::MixSeed(S0, 0x77u + (uint32)Try * 29u), DateKey, Refresh, 16 + c - 1, LevelSnap, c);
				if (!Used.Contains(DedupeKey(O.Def))) { Used.Add(DedupeKey(O.Def)); break; }
			}
			O.bReplacement = true; O.Churn = c; O.Slot = 16 + c - 1;
			if (!C.MarketRemoved.Contains(O.Def.Id)) Out.Add(O);
		}
		return Out;
	}

	// ---------------- M5: 第 4 tab「自有挂车」专线（8 条） ----------------
	// Deterministic per (salt, date, refresh, slot, owned trailer types). Cargo must be allowed by a trailer the player OWNS
	// (TrailerMask & OwnedMask); pay is x1.35 and time limit x0.8 vs the base market. Completion churns the slot (ownChurn).
	FMarketOffer MakeOwnOffer(uint32 Seed, int32 DateKey, int32 Refresh, int32 Slot, int32 ChurnIdx, int32 LevelSnap, int32 OwnedMask)
	{
		FRng R(Seed);
		FMarketOffer O;
		O.Slot = Slot; O.Refresh = Refresh; O.Churn = ChurnIdx; O.bReplacement = ChurnIdx > 0; O.bOwnTrailer = true;
		FShanhaiContractDef D;
		D.bDynamic = true; D.bOwnTrailer = true; D.FuelCost = 120;

		// 1) cargo: any of the 18 classes allowed by an owned trailer; new 6 classes weighted 10, base 12 weighted 3
		struct FCand { EShanhaiCargoType T; int32 W; };
		TArray<FCand> Cands;
		for (const FCargoProfile& P : CargoProfiles())
		{
			if ((ShanhaiCompany::CargoTrailerMask(P.Type) & OwnedMask) == 0) continue;
			if (P.MinLevel > LevelSnap + 1) continue;
			Cands.Add({ P.Type, P.bOwnOnly ? 10 : 3 });
		}
		if (Cands.Num() == 0) return O;
		int32 TotalW = 0; for (const FCand& X : Cands) TotalW += X.W;
		int32 Roll = R.Range(TotalW);
		EShanhaiCargoType Type = Cands[0].T;
		for (const FCand& X : Cands) { if (Roll < X.W) { Type = X.T; break; } Roll -= X.W; }
		const FCargoProfile* P = CargoProfiles().FindByPredicate([Type](const FCargoProfile& X) { return X.Type == Type; });
		if (!P) return O;

		// 2) region (corridor only Lv>=3)
		static const TCHAR* CityIds[4] = { TEXT("chongqing"), TEXT("xian"), TEXT("chengdu"), TEXT("corridor") };
		static const int32 CityW[4] = { 30, 25, 25, 20 };
		int32 TW = 0; for (int32 i = 0; i < 4; ++i) { if (i == 3 && LevelSnap < 3) continue; TW += CityW[i]; }
		int32 CityIdx = 0; int32 CRoll = R.Range(TW);
		for (int32 i = 0; i < 4; ++i) { if (i == 3 && LevelSnap < 3) continue; if (CRoll < CityW[i]) { CityIdx = i; break; } CRoll -= CityW[i]; }
		const FString City = CityIds[CityIdx];
		D.CityId = City;
		float Km = 0.f;
		const int32 Urgency = R.Range(100) < 50 ? 0 : (R.Range(100) < 78 ? 1 : 2);
		if (City == TEXT("corridor"))
		{
			const bool bChengyu = R.Range(2) == 0;
			const FString Orig = bChengyu ? (R.Range(2) == 0 ? TEXT("cd_ranch") : TEXT("cd_warehouse")) : (R.Range(2) == 0 ? TEXT("cq_ranch") : TEXT("cq_warehouse"));
			const FString Dest = bChengyu ? (R.Range(2) == 0 ? TEXT("cq_warehouse") : TEXT("cq_nanbinlu")) : (R.Range(2) == 0 ? TEXT("xa_warehouse") : TEXT("xa_yongningmen"));
			D.FromCity = bChengyu ? TEXT("chengdu") : TEXT("chongqing");
			D.ToCity = bChengyu ? TEXT("chongqing") : TEXT("xian");
			D.Stops.Add(MakeStop(Orig, TEXT("pickup"), 1, P->Name));
			if (R.Range(100) < 40) D.Stops.Add(MakeStop(bChengyu ? TEXT("cor_chengyu_sa") : (R.Range(2) == 0 ? TEXT("cor_yushan_sa") : TEXT("cor_yushan_lintong")), TEXT("transfer"), 3, P->Name));
			D.Stops.Add(MakeStop(Dest, TEXT("dropoff"), 1, P->Name));
			Km = 18.5f + 0.1f * (float)R.Range(35);
			D.bLongHaul = true;
		}
		else
		{
			D.FromCity = City; D.ToCity = City;
			const TArray<FString>& Order = CityPoiOrder(City);
			const int32 N = FMath::Max(3, Order.Num());
			if (R.Range(100) < 30)
			{
				const int32 A = R.Range(N - 1), B = A + 1 + R.Range(FMath::Max(1, N - 1 - A));
				D.Stops.Add(MakeStop(Order[A], TEXT("pickup"), 1, P->Name));
				D.Stops.Add(MakeStop(Order[B], TEXT("dropoff"), 1, P->Name));
				Km = 5.0f + 0.1f * (float)R.Range(26);
			}
			else
			{
				int32 A = R.Range(N), B = R.Range(N);
				for (int32 Try = 0; Try < 8 && B == A; ++Try) B = R.Range(N);
				if (A > B) { const int32 T = A; A = B; B = T; }
				D.Stops.Add(MakeStop(Order[A], TEXT("pickup"), 1, P->Name));
				if (B > A + 1 && R.Range(100) < 45) D.Stops.Add(MakeStop(Order[A + 1 + R.Range(B - A - 1)], TEXT("transfer"), 3, P->Name));
				D.Stops.Add(MakeStop(Order[B], TEXT("dropoff"), 1, P->Name));
				Km = 5.8f + 0.1f * (float)R.Range(38);
			}
		}
		D.Title = FString::Printf(TEXT("自有挂车专线 · %s · %s"), *FlavourOf(City, R.Range(5)), P->Name);
		D.Origin = D.Stops[0].Name; D.Dest = D.Stops.Last().Name;
		D.OriginPoi = D.Stops[0].PoiId; D.DestPoi = D.Stops.Last().PoiId;
		D.CargoType = Type; D.CargoName = P->Name;
		D.Fragility = P->Frag; D.TempSensitivity = P->Temp; D.SafeSpeed = P->Safe;
		D.WeightT = FMath::RoundToFloat((P->BaseWeight + 0.1f * (float)R.Range(21) + (City == TEXT("corridor") ? 1.0f : 0.f)) * 10.f) / 10.f;
		D.Cargo = FString::Printf(TEXT("%s %.1f t"), P->Name, (float)D.WeightT);
		D.DistanceKm = FMath::RoundToFloat(Km * 10.f) / 10.f;
		D.Urgency = (float)Urgency;
		D.Shift = R.Range(100) < 25 ? TEXT("morning") : (R.Range(100) < 70 ? TEXT("dusk") : TEXT("night"));
		D.Weather = D.Shift == TEXT("night") ? TEXT("Night") : TEXT("Dusk");
		D.MinLevel = FMath::Clamp(FMath::Max(P->MinLevel, 1 + FMath::FloorToInt(D.DistanceKm / 8.f)), 1, 10);
		if (City == TEXT("corridor")) D.MinLevel = FMath::Max(D.MinLevel, 3);
		const float UrgMul = Urgency == 0 ? 1.0f : (Urgency == 1 ? 1.15f : 1.30f);
		D.BaseReward = Round10(FMath::RoundToInt((float)BasePriceFor(D.DistanceKm, P->Value, UrgMul, LevelSnap, R.Unit()) * 1.35f));
		D.CleanBonus = Round10(FMath::RoundToInt((float)D.BaseReward * 0.25f));
		D.TimeLimit = (float)FMath::Max(35, FMath::RoundToInt((City == TEXT("corridor")
			? (D.DistanceKm * 1000.f / 16.f * 1.85f + 70.f)
			: (D.DistanceKm * 1000.f / 12.5f * 1.55f + 25.f + (float)R.Range(15))) * 0.8f));
		D.TimeBonus = Round10(FMath::RoundToInt((float)D.BaseReward * 0.15f));
		D.TrailerMask = ShanhaiCompany::CargoTrailerMask(Type);
		D.BonusReward = 0;
		D.Id = ChurnIdx > 0 ? FString::Printf(TEXT("ownr_%d_%d_%d"), DateKey, Refresh, ChurnIdx) : FString::Printf(TEXT("own_%d_%d_%d"), DateKey, Refresh, Slot);
		O.Def = D;
		O.Urgency = Urgency;
		return O;
	}

	TArray<FMarketOffer> OwnTrailerOffers(const FShanhaiCareer& C)
	{
		TArray<FMarketOffer> Out;
		int32 OwnedMask = 0;
		for (const FTrailerUnit& T : C.TrailerUnits) { const int32 Ti = ShanhaiCompany::TrailerTypeIndex(T.TypeId); if (Ti >= 0) OwnedMask |= (1 << Ti); }
		if (OwnedMask == 0) return Out;
		const int32 DateKey = C.MarketDay > 0 ? C.MarketDay : GameTodayKey(C);
		const int32 Refresh = C.MarketRefresh;
		const int32 LevelSnap = C.MarketLevel > 0 ? C.MarketLevel : FMath::Clamp(C.Level, 1, 10);
		const uint32 SeedBase = ShanhaiCareer::MixSeed(ShanhaiCareer::MixSeed((uint32)C.MarketSalt ^ 0x0A11u, (uint32)DateKey), (uint32)Refresh * 2654435761u + 0x7717u);
		for (int32 Slot = 0; Slot < 8; ++Slot)
		{
			const FMarketOffer O = MakeOwnOffer(ShanhaiCareer::MixSeed(SeedBase, (uint32)Slot * 0x9E3779B1u + 0x51u), DateKey, Refresh, Slot, 0, LevelSnap, OwnedMask);
			if (O.Def.Id.IsEmpty() || C.OwnRemoved.Contains(O.Def.Id)) continue;
			Out.Add(O);
		}
		const int32 Churn = FMath::Clamp(C.OwnChurn, 0, 8);
		for (int32 c = 1; c <= Churn; ++c)
		{
			const FMarketOffer O = MakeOwnOffer(ShanhaiCareer::MixSeed(SeedBase, 0xC0FFEEu + (uint32)c * 7919u), DateKey, Refresh, 16 + c - 1, c, LevelSnap, OwnedMask);
			if (O.Def.Id.IsEmpty() || C.OwnRemoved.Contains(O.Def.Id)) continue;
			Out.Add(O);
		}
		return Out;
	}

	TArray<FMarketOffer> CompanyPoolOffers(const FShanhaiCareer& C)
	{
		TArray<FMarketOffer> Out;
		for (const FCompanyOrder& Q : C.CompanyOrders)
		{
			if (Q.Status != 0 || Q.ExpireMin <= C.GameMinutes) continue;
			FShanhaiContractDef D;
			if (!ShanhaiCompany::BuildContractDef(C, Q, D)) continue;
			FMarketOffer O;
			O.Def = D; O.Slot = Q.Seq; O.Urgency = Q.Urgency; O.bOwnTrailer = Q.bOwnTrailer; O.bCompanyOrder = true;
			Out.Add(O);
		}
		return Out;
	}

	const FShanhaiContractDef* DailyDef(int32 DateKey, int32 Index, FShanhaiContractDef& Out)
	{
		if (Index < 0 || Index > 2) return nullptr;
		Out = MakeDaily(DateKey, Index).Def;
		return &Out;
	}

	TArray<FMarketOffer> DailyOffers(const FShanhaiCareer& C, int32 DateKey)
	{
		TArray<FMarketOffer> Out;
		for (int32 i = 0; i < 3; ++i) Out.Add(MakeDaily(DateKey, i));
		return Out;
	}

	bool IsDynamicOfferId(const FString& Id) { return Id.StartsWith(TEXT("dyn_")) || Id.StartsWith(TEXT("dynr_")); }
	bool IsDailyOfferId(const FString& Id) { return Id.StartsWith(TEXT("daily_")); }
	bool IsOwnTrailerOfferId(const FString& Id) { return Id.StartsWith(TEXT("own_")) || Id.StartsWith(TEXT("ownr_")); }
	bool IsCompanyOrderId(const FString& Id) { return Id.StartsWith(TEXT("co_")); }

	int32 DailyDateOf(const FString& Id)
	{
		// daily_<YYYYMMDD>_<idx>
		FString A, B;
		if (!Id.Split(TEXT("_"), &A, &B)) return 0;
		FString DateStr, IdxStr;
		if (!B.Split(TEXT("_"), &DateStr, &IdxStr)) return 0;
		return FCString::Atoi(*DateStr);
	}

	TArray<FMarketOffer> FilterOffers(const TArray<FMarketOffer>& Offers, const FMarketFilter& F, const FShanhaiCareer& C)
	{
		TArray<FMarketOffer> Out;
		for (const FMarketOffer& O : Offers)
		{
			if (F.City != TEXT("all") && O.Def.CityId != F.City) continue;
			if (F.CargoType >= 0 && (int32)O.Def.CargoType != F.CargoType) continue;
			if (F.MaxLevelOnly != 0 && !ShanhaiCareer::CanTakeContract(C, O.Def, nullptr)) continue;
			Out.Add(O);
		}
		auto TotalOf = [](const FShanhaiContractDef& D)
		{
			int32 W = 0; for (const FContractStopDef& S : D.Stops) W += FMath::Clamp(S.RewardWeight, 0, 3);
			const int32 StopBonus = D.Stops.Num() >= 2 ? FMath::RoundToInt(0.03f * (float)D.BaseReward * (float)W) : 0;
			return D.BaseReward + D.CleanBonus + D.BonusReward + (D.bLongHaul ? FMath::RoundToInt(0.10f * (float)D.BaseReward) : 0) + StopBonus;
		};
		const int32 Sort = F.Sort;
		Out.Sort([Sort, &TotalOf](const FMarketOffer& A, const FMarketOffer& B)
		{
			if (Sort == 1) { const int32 TA = TotalOf(A.Def), TB = TotalOf(B.Def); if (TA != TB) return TA > TB; }
			else if (Sort == 2) { if (A.Def.DistanceKm != B.Def.DistanceKm) return A.Def.DistanceKm < B.Def.DistanceKm; }
			else if (Sort == 3) { if (A.Def.MinLevel != B.Def.MinLevel) return A.Def.MinLevel < B.Def.MinLevel; if (A.Def.BaseReward != B.Def.BaseReward) return A.Def.BaseReward > B.Def.BaseReward; }
			else
			{
				if (A.Urgency != B.Urgency) return A.Urgency > B.Urgency;
				if (A.Def.MinLevel != B.Def.MinLevel) return A.Def.MinLevel < B.Def.MinLevel;
				if (A.Def.BaseReward != B.Def.BaseReward) return A.Def.BaseReward > B.Def.BaseReward;
			}
			return A.Def.Id < B.Def.Id;
		});
		return Out;
	}

	bool ResolveContract(const FShanhaiCareer& C, const FString& Id, FShanhaiContractDef& Out)
	{
		if (const FShanhaiContractDef* F = FindFeatured(Id)) { Out = *F; return true; }
		if (IsDailyOfferId(Id))
		{
			const int32 D = DailyDateOf(Id);
			const int32 Idx = FCString::Atoi(*Id.Right(1));
			if (D > 0 && DailyDef(D, Idx, Out)) return true;
		}
		if (IsDynamicOfferId(Id))
		{
			for (const FMarketOffer& O : MarketOffers(C)) { if (O.Def.Id == Id) { Out = O.Def; return true; } }
		}
		if (IsOwnTrailerOfferId(Id))
		{
			for (const FMarketOffer& O : OwnTrailerOffers(C)) { if (O.Def.Id == Id) { Out = O.Def; return true; } }
		}
		if (IsCompanyOrderId(Id))
		{
			if (const FCompanyOrder* Q = ShanhaiCompany::FindOrder(C, Id))
			{
				if (Q->Status == 0 || Q->Status == 2) return ShanhaiCompany::BuildContractDef(C, *Q, Out);
			}
		}
		if (const FShanhaiContractDef* L = ShanhaiCareer::FindContract(Id)) { Out = *L; return true; }
		return false;
	}

	// ---------------- M5: POI / cargo helpers for company orders & own-trailer offers ----------------
	const TArray<FString>& CityPoiIds(const FString& CityId)
	{
		static TArray<FString> Empty;
		const FString N = ShanhaiExplore::NormalizeCity(CityId);
		if (N == TEXT("chongqing") || N == TEXT("xian") || N == TEXT("chengdu")) return CityPoiOrder(N);
		return Empty;
	}
	FString PoiDisplayName(const FString& PoiId) { return PoiName(PoiId); }
	bool CargoProfileOf(EShanhaiCargoType Type, float& OutFrag, float& OutTemp, float& OutSafe)
	{
		for (const FCargoProfile& P : CargoProfiles())
		{
			if (P.Type == Type) { OutFrag = P.Frag; OutTemp = P.Temp; OutSafe = P.Safe; return true; }
		}
		OutFrag = OutTemp = OutSafe = 0.f;
		return false;
	}

	// ---------------- refresh state machine ----------------
	void FullRefresh(FShanhaiCareer& C, int64 NowUtc)
	{
		const int32 Today = GameTodayKey(C);
		if (C.MarketDay != Today) C.MarketDay = Today;
		C.MarketRefresh = C.MarketRefresh + 1;
		C.MarketChurn = 0;
		C.MarketRemoved.Reset();
		C.OwnChurn = 0;
		C.OwnRemoved.Reset();
		C.MarketLevel = FMath::Clamp(C.Level, 1, 10);
		C.MarketLastRefreshUtc = NowUtc > 0 ? NowUtc : GameNowSeconds(C);
	}

	void EnsureFresh(FShanhaiCareer& C, int64 NowUtc)
	{
		const int64 Now = NowUtc > 0 ? NowUtc : GameNowSeconds(C);
		const int32 Today = GameTodayKey(C);
		if (C.DailyDay != Today)
		{
			if (C.DailyLastCompleteDay > 0 && C.DailyLastCompleteDay != YesterdayOf(Today)) C.DailyStreak = 0;
			C.DailyDay = Today;
			C.DailySeed = Today;
			C.DailyDone.Reset();
		}
		if (C.MarketDay != Today)
		{
			C.MarketDay = Today;
			FullRefresh(C, Now);
			return;
		}
		if (C.MarketLastRefreshUtc <= 0)
		{
			C.MarketLevel = FMath::Clamp(C.Level, 1, 10);
			C.MarketLastRefreshUtc = Now;
			return;
		}
		if (Now - C.MarketLastRefreshUtc >= (int64)MarketIntervalSec()) FullRefresh(C, Now);
	}

	bool OnEnterGarage(FShanhaiCareer& C, int64 NowUtc)
	{
		const int64 Now = NowUtc > 0 ? NowUtc : GameNowSeconds(C);
		const int32 Before = C.MarketRefresh;
		EnsureFresh(C, Now);
		if (Now - C.MarketLastRefreshUtc >= (int64)GarageRefreshMinSec()) FullRefresh(C, Now);
		return C.MarketRefresh != Before;
	}

	bool OnOfferCompleted(FShanhaiCareer& C, const FString& OfferId)
	{
		if (IsCompanyOrderId(OfferId)) return ShanhaiCompany::CompleteOrder(C, OfferId, true);
		if (IsOwnTrailerOfferId(OfferId))
		{
			if (C.OwnRemoved.Contains(OfferId)) return false;
			bool bFound = false;
			for (const FMarketOffer& O : OwnTrailerOffers(C)) { if (O.Def.Id == OfferId) { bFound = true; break; } }
			if (!bFound) return false;
			C.OwnRemoved.Add(OfferId);
			C.OwnChurn = C.OwnChurn + 1;
			if (C.OwnChurn > 8) FullRefresh(C, 0);
			return true;
		}
		if (!IsDynamicOfferId(OfferId)) return false;
		bool bFound = false;
		for (const FMarketOffer& O : MarketOffers(C)) { if (O.Def.Id == OfferId) { bFound = true; break; } }
		if (!bFound) return false;
		C.MarketRemoved.Add(OfferId);
		C.MarketChurn = C.MarketChurn + 1;
		if (C.MarketChurn > 15) FullRefresh(C, 0);
		return true;
	}

	// ---------------- daily challenge progress ----------------
	int32 DailyClearBonusForStreak(int32 Streak)
	{
		return 1200 + 300 * FMath::Clamp(Streak, 0, 5);
	}

	int32 DailyClearBonusPreview(const FShanhaiCareer& C)
	{
		const bool bAllDone = DailyDoneCount(C) >= 3;
		if (bAllDone) return 0;
		// Preview: completing today (if yesterday was complete -> next streak, else 1)
		const int32 Today = GameTodayKey(C);
		const int32 NextStreak = (C.DailyLastCompleteDay == YesterdayOf(Today)) ? FMath::Min(C.DailyStreak + 1, 99) : 1;
		return DailyClearBonusForStreak(NextStreak);
	}

	int32 DailyDoneCount(const FShanhaiCareer& C)
	{
		const int32 Today = GameTodayKey(C);
		if (C.DailyDay != Today) return 0;
		int32 N = 0;
		for (const FString& E : C.DailyDone) { if (E.StartsWith(FString::Printf(TEXT("daily_%d_"), Today))) N++; }
		return N;
	}

	bool IsDailyDone(const FShanhaiCareer& C, const FString& OfferId)
	{
		for (const FString& E : C.DailyDone)
		{
			FString Id, Stars;
			if (E.Split(TEXT("|"), &Id, &Stars) && Id == OfferId) return true;
		}
		return false;
	}

	FDailyDoneResult CompleteDaily(FShanhaiCareer& C, const FString& OfferId, int32 Stars)
	{
		FDailyDoneResult R;
		const int32 Today = GameTodayKey(C);
		if (C.DailyDay != Today) return R; // only today's daily offers count
		if (!IsDailyOfferId(OfferId)) return R;
		if (DailyDateOf(OfferId) != Today) return R;
		R.DoneCount = DailyDoneCount(C);
		if (IsDailyDone(C, OfferId)) { R.Streak = C.DailyStreak; return R; }
		const bool bFirstToday = (R.DoneCount == 0);
		C.DailyDone.Add(FString::Printf(TEXT("%s|%d"), *OfferId, FMath::Clamp(Stars, 0, 3)));
		R.bWasNew = true;
		if (bFirstToday) C.DailyDoneDays = C.DailyDoneDays + 1;
		R.DoneCount = DailyDoneCount(C);
		if (R.DoneCount >= 3)
		{
			R.bAllDoneNow = true;
			C.DailyAllDone = C.DailyAllDone + 1;
			if (C.DailyLastCompleteDay == YesterdayOf(Today) && C.DailyLastCompleteDay > 0) C.DailyStreak = C.DailyStreak + 1;
			else C.DailyStreak = 1;
			C.DailyLastCompleteDay = Today;
			C.DailyBestStreak = FMath::Max(C.DailyBestStreak, C.DailyStreak);
			R.ClearBonus = DailyClearBonusForStreak(C.DailyStreak);
		}
		R.Streak = C.DailyStreak;
		return R;
	}
}
