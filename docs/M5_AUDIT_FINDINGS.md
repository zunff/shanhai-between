# M5 现状审计（gameplay-audit，2026-12-22 12:32 HKT）

> 只读审计，基于 M4 `3d87c24`/`1eef35d`。line refs 为审计时源码位置；实现前以最新源码为准。用户已确认处理口径见 `M5_SPEC.md` §8 与文末。

## 1. 关键缺陷 / 必须处理
1. **单档、无槽位、无手动存档/读档/另存**；只有事件保存，无定时自动保存；旧 v1–v3 归档不迁移；v4 主档损坏可回退 `.bak`（`ShanhaiCareer.cpp:569-793`、`ShanhaiGameMode.cpp:1109-1134`）。
2. **公司经营半成品**：4 车、3 车库、6 司机、贷款/信用/声望/3 项旧升级都有，但**无挂车/挂车购买/自有挂车货运/司机工资支出/油费维修罚款保险**。司机每次结算只给玩家加钱（被动收入），不是成本。
3. **新页面无入口/旧页泄漏**：
   - `EnterExplore()` 仅自动测试脚本调用（`ShanhaiAutoGameplay.cpp:873-879`），正常游玩进不去；`EnterExplore` 定义/头在 `ShanhaiGameMode.h:351`。
   - `OnOfferCompleted()` / `OnEnterGarage()` 只测试调用；正式结算不出列/不补位/不刷新（`ShanhaiMarket.cpp:799-818`）。
   - `CloseGameplayPage()` 全部 `State = Garage`（含 bWorldMode），返回旧 M3 Hub（`ShanhaiAutoGameplay.cpp:516-526`、`ShanhaiUI.cpp:599`、`ShanhaiGameMode.cpp:1336-1376`）；旧 Z/X/C/V/B 调 `BuyInvestment`、R 开旧 `Map`、A/Tab 开旧 `Ledger`、旧 23 单合同板。新 GarageOps 在 `ShanhaiUI.cpp:2691`，旧 Hub `:599`，旧 Map `:909`。
   - 两套经济：旧 `BuyInvestment()` 写 `Trucks/Garages/Drivers` 镜像与 `UpPower/UpTank/UpComfort`；新 `ApplyGarageAction()` 写 `OwnedTrucks/GaragesV4/HiredDrivers`；旧升级仍影响动力/油耗/洁净（`ShanhaiTruck.cpp:81,206`、`ShanhaiCareer.cpp:816`、`ShanhaiAuto.cpp:54`）。
4. **旧字段/成就脱节**：`all_routes` 依赖旧 4 线合同组（M4 新市场无法完成，`Career.cpp:471-479,988`）；`HighwayRuns` 恒不增（`GameMode.cpp:1049`）；`WeatherBonus` 用旧 `Career.Weather`，world 天气只改内存 `WorldWeatherOverride`（`Career.cpp:821`、`WorldGen.cpp:1846-1854`）。
5. **地标口径**：`OfficialLandmarks` 20 个（重6 / 西安6含临潼兵马俑 / 成都8，`ShanhaiExplore.cpp:50-66`），`landmark_all` 要求 20；README/验收 19/19（6/5/8 + 兵马俑走廊）。
6. **GarageOps 借还款按钮命中 y 错**：画在 `ShanhaiUI.cpp:2781-2789` y=700..738，命中在 `ShanhaiAutoGameplay.cpp:803-804` y=800..836；B/P 键盘有效。

## 2. 存档 / 字段
- 主档 `Saved/shanhai_career.json`；`.bak` 1 份；`.corrupt`；`.tmp` 原子；legacy `shanhai_career_legacy_v{1,2,3}.json`（`Career.cpp:82,574-585,656-791`）。
- 独立 `Saved/shanhai_cockpit.txt`（FOV/座椅/音量）；旧 `Saved/shanhai_save.txt` 仅老字段输入。
- 当前 68 键：`version, company, brand, weather, onboarding, quality, volume, money, xp, level, activeContract`；旧统计/镜像 `trucks,garages,drivers,upPower,upTank,upComfort,unlockedRoutes,truckRuns,highwayRuns,canalRuns,cleanRuns,cleanStreak,bestStreak,totalHits,totalKm,bestTruck,bestCanal,totalStars,bestStars,threeStarRuns,intactStreak,bestIntactStreak,completedContracts,achievements,contractStars`；M4 `visitedCities,landmarksFound,roadsFound,stopsFound,cityRuns,ownedTrucks,currentTruck,garagesV4,hiredDrivers,driverPosts,loanBalance,loanBorrowed,loanRepaid,creditScore,reputation,longHaulRuns,nightTimedRuns`；每日 `dailyDay,dailySeed,dailyDone,dailyStreak,dailyBestStreak,dailyLastCompleteDay,dailyAllDone,dailyDoneDays`；市场 `marketSalt,marketDay,marketLevel,marketRefresh,marketChurn,marketRemoved,marketLastRefreshUtc`。
- 不持久化：当前城市/旅程、Truck 位置、油量/车况/货物完好度、多站进度/已用时/时限、world 天气覆盖、视角、F4 座位、未保存的市场刷新、进行中合同状态（`activeContract` 只存 id，重启不恢复）。
- 保存触发：接单/结算/新站发现/探索/购车/车库/司机/借还/设置等事件；没有进入城市、暂停、回菜单、退出时保存。
- 备份只 1 份 `.bak`；无版本历史/多槽回滚。

## 3. 公司/经营现状数值
- 新档 `money=17156, level=1, sh_light, garagesV4=["chongqing|1"], credit=600, reputation=0, loan=0, activeContract=feat_cq_libazi`。
- 4 车：`sh_light` 轻卡12t免费；`sh_mid` 中卡17t ¥26,000 Lv2；`sh_eco` 电动14t ¥38,000 Lv3；`sh_heavy` 重卡24t ¥46,000 Lv4（`Career.cpp:1014-1022`）。
- 3 车库：重庆初始 Lv1；西安 ¥32,000；成都 ¥36,000；Lv2 ¥12,000、Lv3 ¥20,000；上限 Lv3（`:1039-1053,1279-1304`）。
- 6 司机：周/林/唐/何/马/苏，技能 2/3/3/4/4/5，招聘费 6k/9k/10k/13k/15k/18k；上限 6（`:1063-1080,1312`）。
- 贷款：额度 `clamp(6000+3000*Level+2000*车库数+40*(Credit-600)+5*min(Rep,600),6000,80000)`；利率 信用≥700 1.5% 否则 2%；每趟结算利息滚入待还（不当场扣现金）；新档额度 ¥11,000（`:1187-1195,1350-1379,879-881`）。
- 公司等级 Lv1–10（`600*当前Level` XP）；声望 0–1000；司机收入 `160+60*Skill`，城市×`(1+0.20*(Lv-1))`，走廊×1.15（`Career.cpp:1111-1126`）；2车库 +8% 奖励（`:819`）。
- 单趟现金 = `Reward + DriverIncome`；奖励项 Base/Clean/Garage/Weather/Time/Eco/Streak−CargoPenalty/Stop/Special/DailyClear/LongHaul（`Career.cpp:800-965`）。
- 无 Quick Job、无 Cargo Market、无挂车、无卖车、无司机成长/工资/成本、无维修/罚款/过路费/保险。

## 4. 市场/探索/成就现状
- 16 动态（`dyn_*`/补位 `dynr_*`）；10 分钟/跨日刷新设计；`EnsureFresh` 仅在 `EnterMarket` 调，生产流程完成单不 churn、回车库不 refresh；`EnsureFresh` 不存盘。
- 每日 3 单（日期 seed，+35/30/40%，全清 `1200+300*min(streak,5)`）；特色 15 条常驻（重5/西安3/成都4/走廊3）。
- 多停靠 1–3 站，E 装/卸；HUD 固定最多 3 站；进度/货损/时限跨站，最后一站 `FinishRun`。
- 探索：3 城；目标 Road=1（仅 Roads[0]）、Landmark=6/6/8、Stop=8、Contract=8；权重 道路20/地标35/停靠20/合同25；Mastery 40%探索+35%跑单(runs/16)+25%星率；铜25/银55/金80（`ShanhaiExplore.cpp:23-40,181-216`）。
- 成就 23 = 旧11 + 新12；`all_routes` 失联需改 M4 区域版；`night_owl` 等旧条件注意；`HighwayRuns`/`WeatherBonus` 失联。

## 5. 用户确认处理口径（2026-12-22 12:45 HKT）
1. **进行中合同**：自动保存当前合同/模式/城市/走廊/车辆位置/多站进度/货损/已用时间/剩余时限；读档可“继续本趟 / 放弃回车库”；旧档无位置数据则安全取消。可加暂停/退出/定时保底保存。
2. **旧 M3 入口**：彻底清理/移除旧 Hub、旧 Contract Board、旧 R 地图、旧 Ledger 的入口与输入；有效功能迁入新“联运公司 6 tab”；**旧三项升级（动力/油箱/舒适）迁入新体系**（不得双轨并行）；旧字段保留兼容读取；公司名/品牌/统计迁入新公司页；GarageOps 借还款命中修复；Explore 页面给生产入口；市场 churn/刷新/落盘接线。
3. **地标口径**：统一为 **20 个官方地标目标（含临潼兵马俑）**，城市断言仍 6/5/8；`landmark_all`/探索按 20，旧档按 20 重新判定；README/验收/文档同步。
