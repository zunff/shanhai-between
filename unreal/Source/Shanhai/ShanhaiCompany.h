// Copyright (c) 2026 Shanhai Between. All Rights Reserved.
// M5 联运公司 2.0：游戏时钟、车头/挂车实例、12 名司机三技能成长、公司承运单池、真出车模拟、账本、中途合同恢复。
// 纯数据层：不依赖 UI / World / Truck；所有函数只读写 FShanhaiCareer，供 GameMode / UI / Auto 调用。
// 规格：docs/M5_SPEC.md §1–§3；实现/接口口径：docs/M5_COMPANY_SPEC.md。
#pragma once

#include "CoreMinimal.h"
#include "ShanhaiCareer.h"

namespace ShanhaiCompany
{
	// ================= 游戏时钟（1 现实分钟 = 12 游戏分钟；Day0 00:00 起） =================
	inline constexpr float GameMinutesPerRealSecond = 0.2f; // 12 / 60
	void AdvanceClock(FShanhaiCareer& C, float RealSeconds);        // 现实秒 -> 游戏分钟（带小数余量）
	void AdvanceGameMinutes(FShanhaiCareer& C, int64 Minutes);      // 服务区休整 / 调试：直接推进游戏分钟
	int32 GameDayOf(int64 GameMinutes);                             // 0-based
	int32 GameDateKey(const FShanhaiCareer& C);                     // Day0 日期 + 天数 -> YYYYMMDD
	int32 GameClockMinuteOfDay(const FShanhaiCareer& C);            // 0..1439
	FString GameTimeLabel(const FShanhaiCareer& C);                 // "第 1 天 07:00"
	FString GameDateLabel(const FShanhaiCareer& C);                 // "12月22日"
	FString PlayTimeLabel(const FShanhaiCareer& C);                 // "1 小时 23 分"
	FString GameMinutesLabel(int64 Minutes);                        // "1 小时 30 分"
	bool IsNight(const FShanhaiCareer& C);                          // 19:00–06:00

	// ================= 静态目录 =================
	const TArray<FShanhaiTrailerDef>& TrailerCatalog();             // box / reefer / flatbed
	const FShanhaiTrailerDef* FindTrailerDef(const FString& TypeId);
	const TCHAR* TrailerTypeName(int32 Type);                       // 0 厢式 / 1 冷藏 / 2 平板
	const TCHAR* TrailerTypeId(int32 Type);                         // box / reefer / flatbed
	int32 TrailerTypeIndex(const FString& TypeId);                  // -1 未知
	FString TrailerTypeMaskLabel(int32 Mask);                       // "厢式 / 平板"
	// 18 货类 -> 允许挂车集合（bit0 厢式 / bit1 冷藏 / bit2 平板）。通用货源（旧 12 类）= 0（任意/无挂车）。
	int32 CargoTrailerMask(EShanhaiCargoType Type);
	FString CargoTrailerLabel(EShanhaiCargoType Type);
	bool CargoNeedsTrailer(EShanhaiCargoType Type);
	bool CargoAllowedByTrailer(EShanhaiCargoType Type, int32 TrailerTypeIndex); // -1 = 无挂车
	int32 CargoHauledCount(const FShanhaiCareer& C, int32 CargoType);

	// ================= 车库 / 容量 =================
	// Lv1/2/3 = 1/2/3 个司机位 + 车头位；3 城满级共 9。旧 v4 档超额已雇/已购不强制清退，只限制新增。
	int32 TractorSlots(const FShanhaiCareer& C);                    // sum(garage level)
	int32 DriverSlots(const FShanhaiCareer& C);                     // sum(garage level)
	int32 TractorCount(const FShanhaiCareer& C);
	int32 TractorCountInCity(const FShanhaiCareer& C, const FString& CityId);
	int32 TrailerCountInCity(const FShanhaiCareer& C, const FString& CityId);
	int32 HiredDriverCount(const FShanhaiCareer& C);
	int32 IdleTractorCount(const FShanhaiCareer& C, const FString& CityId = FString());
	int32 IdleTrailerCount(const FShanhaiCareer& C, const FString& TypeId = FString());
	int32 TractorIndex(const FShanhaiCareer& C, const FString& Uid);
	int32 TrailerIndex(const FShanhaiCareer& C, const FString& Uid);
	int32 DriverStateIndex(const FShanhaiCareer& C, const FString& DriverId);
	const FTractorUnit* FindTractor(const FShanhaiCareer& C, const FString& Uid);
	const FTrailerUnit* FindTrailer(const FShanhaiCareer& C, const FString& Uid);
	FTractorUnit* FindTractorMutable(FShanhaiCareer& C, const FString& Uid);
	FTrailerUnit* FindTrailerMutable(FShanhaiCareer& C, const FString& Uid);
	FDriverState* FindDriverState(FShanhaiCareer& C, const FString& DriverId);
	const FDriverState* FindDriverState(const FShanhaiCareer& C, const FString& DriverId);
	FString CurrentTractorUid(const FShanhaiCareer& C);            // 玩家当前车头（保证有效）
	FString CurrentTrailerUid(const FShanhaiCareer& C);            // 玩家当前挂车（"" = 未挂）
	int32 CurrentTrailerType(const FShanhaiCareer& C);             // -1 未挂
	float EffectiveLoadT(const FShanhaiCareer& C);                 // 车头 LoadT + 当前挂车 LoadBonusT
	int32 TrailerMaskOfCurrent(const FShanhaiCareer& C);           // bit0/1/2；无挂车 = 0

	// ================= 车头买卖 / 选择 =================
	int32 TractorResaleValue(const FTractorUnit& U);
	int32 TrailerResaleValue(const FTrailerUnit& U);
	FString NextPlate(FShanhaiCareer& C, bool bTrailer);           // 生成唯一车牌并推进内部计数
	ShanhaiCareer::FBusinessResult BuyTractor(FShanhaiCareer& C, const FString& ModelId, const FString& CityId, bool bMakeCurrent = true);
	ShanhaiCareer::FBusinessResult SellTractor(FShanhaiCareer& C, const FString& Uid);
	ShanhaiCareer::FBusinessResult SelectTractor(FShanhaiCareer& C, const FString& Uid);
	ShanhaiCareer::FBusinessResult TransferTractor(FShanhaiCareer& C, const FString& Uid, const FString& CityId);
	ShanhaiCareer::FBusinessResult BuyTrailer(FShanhaiCareer& C, const FString& TypeId, const FString& CityId, bool bMakeCurrent = true);
	ShanhaiCareer::FBusinessResult SellTrailer(FShanhaiCareer& C, const FString& Uid);
	ShanhaiCareer::FBusinessResult SetCurrentTrailer(FShanhaiCareer& C, const FString& Uid);
	ShanhaiCareer::FBusinessResult TransferTrailer(FShanhaiCareer& C, const FString& Uid, const FString& CityId);

	// ================= 公司统一技术升级（旧三项升级迁入新体系，唯一来源：UpPower/UpTank/UpComfort 0..3） =================
	// Kind 0 动力（极速/加速 +8%/级，ShanhaiTruck 读取）/ 1 节油（油耗 -10%/级）/ 2 洁净（完好奖励 +8%/级，ApplyRun 读取）。
	inline constexpr int32 TechPower = 0, TechFuel = 1, TechClean = 2, TechMaxLevel = 3;
	int32 TechUpgradeCost(int32 Kind, int32 CurrentLevel);   // 0→1 ¥6,000 / 1→2 ¥10,000 / 2→3 ¥16,000；满级返回 0
	const TCHAR* TechUpgradeName(int32 Kind);
	FString TechUpgradeEffect(int32 Kind, int32 Level);
	ShanhaiCareer::FBusinessResult BuyTechUpgrade(FShanhaiCareer& C, int32 Kind);

	// ================= 司机（12 名） =================
	ShanhaiCareer::FBusinessResult HireDriver(FShanhaiCareer& C, const FString& DriverId, const FString& Region = FString());
	ShanhaiCareer::FBusinessResult DismissDriver(FShanhaiCareer& C, const FString& DriverId);
	ShanhaiCareer::FBusinessResult AssignDriverRegion(FShanhaiCareer& C, const FString& DriverId, const FString& Region);
	ShanhaiCareer::FBusinessResult BindDriverTractor(FShanhaiCareer& C, const FString& DriverId, const FString& TractorUid);
	ShanhaiCareer::FBusinessResult BindDriverTrailer(FShanhaiCareer& C, const FString& DriverId, const FString& TrailerUid); // "" = 解绑
	ShanhaiCareer::FBusinessResult SetDriverCargoPref(FShanhaiCareer& C, const FString& DriverId, int32 CargoPref); // -1 = 不限
	ShanhaiCareer::FBusinessResult SetDriverAcceptOrders(FShanhaiCareer& C, const FString& DriverId, bool bOn);
	const TCHAR* DriverStatusName(const FShanhaiCareer& C, const FDriverState& D); // 待命 / 在途 / 缺车头 / 无合适货 / 暂停接单 / 未雇
	bool DriverCanDrive(const FShanhaiCareer& C, const FDriverState& D);           // 已雇 + 有绑定车头 + 车头非玩家当前
	float DriverDurationFactor(const FShanhaiCareer& C, const FDriverState& D, const FCompanyOrder& O);
	int32 DriverTripDurationMin(const FShanhaiCareer& C, const FDriverState& D, const FCompanyOrder& O); // 20–30km -> ~90–180 游戏分钟
	int32 DriverEffectiveFreight(const FDriverState& D, const FCompanyOrder& O);    // 商务加成后的运费
	int32 DriverWageFor(const FDriverState& D, float DistanceKm);                   // 按里程与等级
	float DriverXpFor(const FCompanyOrder& O, bool bClean);
	float DriverXpNeed(const FDriverState& D);
	void AddDriverXp(FDriverState& D, float Xp);                                    // 升级 + 自动加技能点（最低项优先）
	const TCHAR* DriverLevelTitle(int32 Level);
	const TCHAR* DriverSkillSummary(const FDriverState& D);                         // "安全 2 · 守时 3 · 商务 1"

	// ================= 公司承运单池 =================
	void EnsureOrders(FShanhaiCareer& C);                          // 生成 / 补位 / 过期清理；保持 >=12 可用
	TArray<FCompanyOrder>& Orders(FShanhaiCareer& C);
	const TArray<FCompanyOrder>& Orders(const FShanhaiCareer& C);
	const FCompanyOrder* FindOrder(const FShanhaiCareer& C, const FString& Id);
	int32 AvailableOrderCount(const FShanhaiCareer& C);
	bool BuildContractDef(const FShanhaiCareer& C, const FCompanyOrder& O, FShanhaiContractDef& Out);
	bool IsOrderAvailableForPlayer(const FShanhaiCareer& C, const FCompanyOrder& O);
	bool ReserveOrderForPlayer(FShanhaiCareer& C, const FString& OrderId);   // Status 0 -> 2
	void ReleaseOrderForPlayer(FShanhaiCareer& C, const FString& OrderId);   // Status 2 -> 0
	bool CompleteOrder(FShanhaiCareer& C, const FString& OrderId, bool bByPlayer);

	// ================= 真出车模拟 =================
	// Tick = 推进时钟 + ProcessArrivals + 派单；只在驾驶/自由漫游时由 GameMode 调用。
	void Tick(FShanhaiCareer& C, float RealSeconds);
	void ProcessArrivals(FShanhaiCareer& C);                       // 处理所有 ArriveMin <= GameMinutes 的在途司机
	bool TryDispatchDriver(FShanhaiCareer& C, const FString& DriverId, FString* OutWhy = nullptr);
	int32 DispatchAllIdle(FShanhaiCareer& C);                      // 返回本次新派车数
	bool CanDriverTakeOrder(const FShanhaiCareer& C, const FDriverState& D, const FCompanyOrder& O);

	// ================= 账本 =================
	void AddLedger(FShanhaiCareer& C, const TCHAR* Category, const FString& Title, int32 Amount, const FString& RefId = FString(), int32 Income = 0, int32 Expense = 0);
	const TArray<FLedgerEntry>& Ledger(const FShanhaiCareer& C);
	int32 LedgerSum(const FShanhaiCareer& C, int32 Count = 0);      // 最近 Count 条净额合计（0 = 全部）
	int32 LedgerIncome(const FShanhaiCareer& C);
	int32 LedgerExpense(const FShanhaiCareer& C);
	FString LedgerCategoryTotals(const FShanhaiCareer& C);          // 调试/测试摘要

	// ================= 中途合同恢复 =================
	FResumeState& Resume(FShanhaiCareer& C);
	const FResumeState& Resume(const FShanhaiCareer& C);
	bool HasResume(const FShanhaiCareer& C);
	void ClearResume(FShanhaiCareer& C);
	bool ResumeContractDef(const FShanhaiCareer& C, FShanhaiContractDef& Out);

	// ================= 迁移 / 新档 =================
	void UpgradeV4ToV5(FShanhaiCareer& C);                         // 旧 v4 状态 -> v5 车队/司机/时钟/订单（不丢钱/司机/探索/成就）
	void ResetV5State(FShanhaiCareer& C);                          // 把 v5 运行时字段按当前 v4 字段重建（新档/修复用）
	FShanhaiCareer NewCareer(const FString& CompanyName, int32 Brand, int32 TodayKey); // 新档：默认 + 公司名/品牌/当日
	bool ValidateCompanyName(const FString& Name, FString* OutWhy = nullptr); // 2–12 字
	FString DebugSummaryV5(const FShanhaiCareer& C);

	// 兼容旧 v4 被动收入/岗位 API（不再驱动经济；仅旧 UI/旧脚本读数）：
	FString LegacyDriverPost(const FShanhaiCareer& C, const FString& DriverId);
	int32 LegacyDriverIncomeFor(const FShanhaiCareer& C, const FString& DriverId);
}
