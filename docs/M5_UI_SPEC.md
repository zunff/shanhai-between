# M5 UI 规格与接口约定（company-ui）

> 最后更新：2026-12-22 13:10 HKT。适用源码：`unreal/Source/Shanhai/ShanhaiUI.cpp`、`ShanhaiGameplayUI.h`、`ShanhaiCompanyUI.inl`、`ShanhaiGameMode.h/.cpp`、`ShanhaiAutoGameplay.cpp`（输入由 career-company 接线）、`ShanhaiSaveSlots.h`（career-company）。
> 设计空间：**1440×900**（`ShanhaiUi::FLayout` 等比缩放 + letterbox）。16:9 分辨率按 `S=min(W/1440,H/900)` 缩放，所有坐标以设计像素计。

## 1. 范围与状态机

| 状态 `EShanhaiState` | 画面 | 说明 |
|---|---|---|
| `Slots` | 启动「公司存档」3 槽页 | 新建 / 读取 / 重命名 / 删除确认 / 恢复备份 / 另存为空槽 / 继续本趟确认；`SlotModal` 0–6 |
| `Company` | 「联运公司」6 tab | `CompanyTab` 0 总览 / 1 车头 / 2 挂车 / 3 司机 / 4 财务 / 5 账本 |
| `Market` | 市场 4 tab | `MarketTab` 0 货运市场 / 1 每日挑战 / 2 特色合同 / 3 自有挂车；`MarketCargo` 0=全部，1..18=18 货类 |
| `Explore` | 城市名片 / 成就 | 20 官方地标；成就按 `ShanhaiCareer::Achievements()` 动态（约 35 项） |

- `Garage` / `Ledger` / `Map` / `GarageOps` 枚举保留，但**生产不可达**；`ShanhaiUI.cpp` 中旧 M3 Hub / Map / Ledger 与 M4 GarageOps 的绘制代码已整体删除（不再有画面泄漏）。
- 启动（非自动脚本）：`State=Slots`；读档/新建成功后由 GameMode 进入世界菜单。世界菜单入口（G 联运公司 / 探索成就 / 设置等）由 GameMode 侧接线。
- `CloseGameplayPage()` / `Esc`：Market/Explore/Company 一律返回世界菜单（`EnterMarket/EnterExplore` 由菜单进入时保留 backdrop）。

## 2. UI 与输入层共享接口（`ShanhaiGameplayUI.h`）

所有布局、行/动作列表、命中判定都在 `namespace ShanhaiGameplayUi`；`ShanhaiCompanyUI.inl` 绘制与 `AShanhaiGameMode::ReadInputGameplay / ReadInputSlots / ReadInputCompany` 调用**同一套**函数与常量，禁止再写死 y。

### 2.1 公司页

```cpp
struct FCompanyAction { int32 Kind; FString Target; FString Arg; FString Label; FString Sub; int32 Cost; bool bEnabled; };
struct FCompanyRow    { FString Key, Title, Sub, Right, Tag; bool bGood=false, bWarn=false; };
struct FCompanyHit    { int32 Kind=0; int32 Index=-1; int32 Row=-1; int32 Sub=-1; };

TArray<FCompanyRow>    BuildCompanyRows(const FShanhaiCareer& C, int32 Tab, int32 City);
TArray<FCompanyAction> BuildCompanyActions(const FShanhaiCareer& C, int32 Tab, int32 City, int32 Row);
int32                  CompanyDefaultAction(const FShanhaiCareer& C, int32 Tab, int32 Row);
FCompanyHit            HitCompany(const FVector2D& DesignPos, int32 Tab, int32 City, int32 Row, int32 Scroll, int32 Modal);
int32                  CompanyMaxScroll(const FShanhaiCareer& C, int32 Tab, int32 City);
```

- `Row` 是**当前选中行（绝对行号）**，`Scroll` 是窗口首行；命中返回 `Kind=2, Row=Scroll+r`。
- `CompanyRow` 顺序：车头=自有车头 `TractorUnits`；挂车=自有挂车 `TrailerUnits`；司机=12 名 `DriverCatalog` 固定；财务=3 城车库（重庆/西安/成都）；账本=`C.Ledger` 新→旧；总览=空。
- `HitCompany` 返回：
  - `0` none ｜ `1` tab（`Row`=tab 0..5）｜ `2` row（`Row`=绝对行号）｜ `3` action（`Index`=`BuildCompanyActions` 下标）｜ `4` back ｜ `5` modal confirm ｜ `6` modal cancel ｜ `7` city（`Row`=0..2，车头/挂车页）｜ `8` scroll up ｜ `9` scroll down。
  - 总览「查看全部账本 →」返回 `Kind=1, Row=5`（直接切账本 tab）。
  - Modal 打开时只返回 5/6（其他点击忽略）。
- **Action 下标与 Kind 固定**（只改 `bEnabled/Label/Target/Arg/Cost`，不增删顺序；输入层按 `BuildCompanyActions` 的 index 执行）：

| Tab | Index → Kind / Target / Arg | 说明 |
|---|---|---|
| 0 总览 | 0→20 改名；1→24 保存；2→22 去市场；3→23 探索/成就；4..6→26 接公司单（Target=`orderId`，取 `OverviewCompanyOrders` 前 3 条，可接） | 22=`EnterMarket(0)`；23=`EnterExplore(0)`；24=`SaveToCurrentSlot()`；26=`StartContract(Target)`；20→打开改名 modal（`SlotModal=2, SlotSel=CurrentSlot, SlotInput=Company, SlotBrand=Brand`） |
| 1 车头 | 0→3 设为主车（Target=tractorUid）；1→4 调拨（Arg=下一已开业城）；2→2 卖出；3..6→1 买 4 款（Target=ModelId, Arg=City，顺序 `TruckCatalog`）；7..9→17 技术升级（Target=`"0"/"1"/"2"`） | 3=SelectTractor；4=TransferTractor；2=SellTractor；1=BuyTractor(ModelId, City, true)；17=BuyTechUpgrade(Kind) |
| 2 挂车 | 0→7 挂上（Target=trailerUid）；1→7 卸下（Target=`""`）；2→8 调拨；3→6 卖出；4..6→5 买 3 类（Target=TypeId, Arg=City，顺序 `TrailerCatalog` box/reefer/flatbed） | 7=SetCurrentTrailer(Target)；8=TransferTrailer；6=SellTrailer；5=BuyTrailer(TypeId, City, true) |
| 3 司机 | 0→9 雇佣；1→10 解雇；2→16 立即派车；3→11 改派区域；4→12 绑定车头；5→13 绑定/卸下挂车；6→14 货类偏好；7→15 自动接单开关 | 9=HireDriver(Id, Arg)；10=DismissDriver；16=TryDispatchDriver；11=AssignDriverRegion(Id, Arg)；12=BindDriverTractor(Id, Arg)；13=BindDriverTrailer(Id, Arg)；14=SetDriverCargoPref(Id, Arg 为下一值 int)；15=SetDriverAcceptOrders(Id, D.bAcceptOrders 取反) |
| 4 财务 | 0..2→0 车库（Target=cityId，购入/升级/满级）；3→18 借款 ¥5,000；4→19 还款 ¥5,000；5→19 还清（Target=`"all"`） | 0=BuyOrUpgradeGarage；18=Borrow(5000)；19=Repay(5000 或 `"all"`→LoanBalance)；`bEnabled` 已按资金/额度/余额计算 |
| 5 账本 | 无 action | 仅浏览/滚动 |

- `CompanyDefaultAction`：车头/挂车 → 0；司机 → 未雇 0（雇佣）/已雇 2（立即派车）；财务 → `Row`（对应车库 0..2）；总览/账本 → -1。输入层 `Enter` 用它。
- **二次确认**：仅 Kind `2` 卖车头 / `6` 卖挂车 / `10` 解雇司机：输入层先设 `CompanyModal=1` + `CompanyModalTitle/Sub`，用户点 `HitCompany` Kind=5（确认）后才执行；Kind=6 取消。其余 action 直接执行。成功后 `SaveCareerNow("company")` + `ShowToast`。
- 司机行 `bEnabled` 逻辑：解雇/区域/货类/自动接单仅已雇；立即派车/绑定车头/绑定挂车仅已雇且在途为空；绑定车头 Arg 只给区域匹配且空闲（或本司机已绑）的车头；绑定挂车 Arg 循环空闲（或本司机）挂车并在末尾给出 `""`=卸下；货类偏好 Arg 为下一值（`-1→0→…→17→-1`）；改派区域 Arg 为下一区域（重庆→西安→成都→走廊→重庆）。

### 2.2 存档槽页

```cpp
struct FSlotsHit { int32 Kind=0; int32 Slot=-1; int32 Backup=-1; };
FSlotsHit HitSlots(const FVector2D& DesignPos, int32 Sel, int32 Modal, int32 BackupSel);
```

- `HitSlots` 返回（无 modal 时）：`1` 槽卡选中（Slot 0..2）｜`2` 主按钮（Slot）｜`4` 重命名｜`5` 删除｜`6` 恢复备份；modal≠0 时：`8` 确认｜`9` 取消｜`11` 备份项（Backup 0..2，Modal=4）｜`12` 继续本趟（Modal=6 右按钮）｜`13` 放弃回车库（Modal=6 左按钮）｜`14` 品牌色（Backup=品牌 0..2，Modal=1/2）。
- **主按钮**（`2`）由输入层按槽状态分派：`SlotCards[Slot]` 空槽 → 打开 `SlotModal=1`（新建）；已有且未损坏 → 读取；`bCorrupt` → 打开 `SlotModal=4`（恢复备份）。
- Modal 语义（`FShanhaiUi::SlotModal`）：`0` 无｜`1` 新建（输入 `SlotInput` + `SlotBrand` 0..2）｜`2` 重命名（公司改名复用；`SlotSel=CurrentSlot`，`SlotInput=Company`、`SlotBrand=Brand`）｜`3` 删除确认｜`4` 恢复备份（`SlotBackupLabels[0..2]` + `SlotBackupSel`）｜`5` 另存为空槽（目标 `SlotSel`）｜`6` 继续本趟（`bHasResume`/`ResumeLabel`）。
- 输入法：`SlotInput` 由输入层负责拼接/退格（2–12 字，`SlotModalInputMax`）；`SlotBrand` 由 `Kind=14` 切换；确认（8）时校验并调用 `ShanhaiSaveSlots` 对应 API；成功后清空 `SlotInput/SlotBackupSel` 并刷新 `SlotCards`；失败用 `ShowToast`。
- 复用字段：`ToastText/ToastSub/ToastAlpha/ToastAccent`（`ShowToast`），Slots 与 Company 页均绘制 toast。

### 2.3 关键定位常量（设计像素，1440×900）

| 区域 | 坐标 (x,y,w,h) |
|---|---|
| 存档卡 0/1/2 | (64,232,416,464) / (512,232,416,464) / (960,232,416,464) |
| 存档主按钮 / 恢复 / 重命名 / 删除 | cardX+24, y=604, w=368,h=44；y=658 三个 w=116/116/124,h=32 |
| 存档 modal 卡 | (400,250,640,420)；取消 (596,600,140,42)；确认 (752,600,196,42) |
| 品牌色块 0/1/2 | (436+i·190, 482, 178, 56) |
| 备份项 0/1/2 | (436, 350+i·68, 568, 58) |
| 公司页 tab 0..5 | (64+i·134, 126, 124, 42) |
| 返回 | (1256, 40, 120, 38) |
| 左栏 profile | (64,184,280,668) |
| 总览快捷按钮 0..3 | (364+i·160, 306, 150, 40)；公司单接单按钮 (1272, 652+k·60+9, 80, 34)；查看账本 (744, 800, 116, 32) |
| 车头列表行（7 行可见） | (364, 232+r·84, 508, 76) |
| 车头按钮 0..2 | (888+i·162, 430, 152, 36)；购车 4 行 (888, 506+k·58, 488, 52)，其按钮 (1226, 506+k·58+7, 140, 38)；技术升级 3 个 (888+k·164, 778, 156, 38) |
| 挂车行（7 行可见） | (364, 232+r·84, 508, 76) |
| 挂车按钮 0..3 | (888+i·124, 414, 115, 36)；购车 3 行 (888, 490+k·58, 488, 52)，按钮 (1226, 490+k·58+7, 140, 38) |
| 司机行（7 行可见） | (364, 232+r·78, 508, 70) |
| 司机按钮 0..7 | (888+(i%2)·250, 604+(i/2)·48, 238, 40) |
| 财务车库行 0..2 | (364, 306+r·92, 508, 84)，车库按钮 (740, 306+r·92+24, 120, 38) |
| 借款/还款/还清 | (888+k·164, 572, 156, 40) |
| 账本行（8 行可见） | (364, 232+r·72, 644, 64) |
| 城市 pill 0..2（车头/挂车） | (1008+c·116, 186, 108, 32) |
| 公司二次确认 modal | 卡 (400,310,640,290)；取消 (560,530,150,40)；确认 (730,530,150,40) |

## 3. 市场页第 4 tab「自有挂车」+ 18 货类

- 4 个 tab：`TabNames = 货运市场 / 每日挑战 / 特色合同 / 自有挂车`；tabs 位置 `(84+t·208,112,196,38)`。`Tab` 0..3（`Tab` 键循环 %4）。
- 第 4 tab 列表：`BuildTabList(C,3,...) = FilterOffers(ShanhaiMarket::OwnTrailerOffers(C), F, C)`；`TabTotal(C,3) = OwnTrailerOffers(C).Num()`；行可见 6、滚动同 M4。
- 18 货类：`MarketCargo` 0=全部，1..18 → `EShanhaiCargoType` 0..17（`ShanhaiCareer::CargoClasses()`）；输入层 `Z/X`/货类 pill 循环 %19；`ShanhaiMarket::FilterOffers` 兼容 18 类。
- 展示增强：
  - 行标题前缀 `◆`（自有挂车专线）/`◇`（公司承运单 co_*）；自有专线副标题含 `需 X挂车`、限时；通用货源若带挂车限制也显示 `需 X挂车`；状态列 `自有挂车专线 · 可接 ✓` / `公司承运单 · 可接 ✓`。
  - 筛选行右侧 `挂车 · {当前挂车|未挂挂车}` pill；空态按「有挂车但无匹配 / 未挂挂车」给不同引导（引导去挂车页购入/挂上）。
  - 详情面板：`自有挂车专线` / `公司承运单` 徽标；`需 X挂车 · 当前 Y`；`载重上限` 用 `ShanhaiCompany::EffectiveLoadT`；金额与限制用 `CanTakeContract` 判定；接受按钮自有专线为青色。
- 顶部 R2：`Lv.x 称号 · 当前车头名 · 有效载重 · 挂车名 · 可用额度 · 游戏日期`；日期/倒计时/刷新用游戏时钟（`GameTodayKey/SecondsToMidnight(C)/SecondsToMarketRefresh`）。
- 18 货类/挂车限制展示：车头 tab 购车行（需 Lv、载重、极速）；挂车 tab 详情「专线货类」+ 规则卡（厢式/冷藏/平板各自货类、通用 12 类任意挂车、专线 ×1.35/×0.8）；市场行/详情；司机 tab 货类偏好；账本「已承运货类 x/18」。

## 4. 探索 / 成就 / 引导

- 探索页沿用 M4 版式（3 城名片 3×392 宽 + 成就 2×8 格）；口径动态：
  - 顶栏 `地标 %d/20`（`AllOfficialLandmarksFound`）；各城 `LandmarkTarget` 由 `ShanhaiExplore::AllCards` 给出（20 官方地标含临潼兵马俑）。
  - 成就列表 `OrderedAchievementIds()`：优先旧 23 项顺序 → 追加 M5 新成就（`first_driver/first_trailer/first_driver_trip/fleet9/cargo18/company_lv10/driver9/trailer3/tractor4/garage_max/own_order10/capital100k/cq_branches`），并补齐 `ShanhaiCareer::Achievements()` 中其余项（当前 35 项，动态）。
  - `AchievementDesc(Id)` 对 35 项都有一行条件；`AchievementProgress(C,Id)` 由 Career 提供。
  - 输入层滚动上限应使用 `ShanhaiGameplayUi::AchievementsMaxScroll()`（= `(OrderedAchievementIds().Num()+1)/2 - 8`，当前 35 项 → 10）；不要写死 12-8。
- **公司起步 5 步引导 overlay / 设施交互面板 / 导航 HUD + 全屏地图**：见 §6（阶段 2 接入；待 world-nav-core `ShanhaiNav` 与 GameMode 字段落盘后补全字段与截图）。

## 5. 入口 / 键位（输入层约定）

- **Slots 页**：`A/D` 选槽；`Enter` = 主按钮（空槽→新建 modal / 有档→读取 / 损坏→恢复备份 modal）；`F2` 重命名；`F3` 恢复备份；`Del` 删除；`Esc` 取消 modal / 退出；modal 内 `Enter` 确认、`Esc` 取消；输入字符/退格/长度上限由输入层处理；`SlotBrand` 可 `A/D` 或鼠标点品牌色（`HitSlots` Kind=14）。
- **Company 页**：`Tab` 切 6 tab（循环，切 tab 重置 `CompanyRow=0/CompanyScroll=0`）；`Esc` 返回（modal 优先关闭）；`W/S` 选行（clamp + 自动滚动，`CompanyMaxScroll`）；`Enter` = `CompanyDefaultAction`；`A/D`：车头/挂车页切城市（`CompanyCity`，重置 row/scroll），其它 tab 可按需忽略；鼠标：`HitCompany`。
- **市场**：`Tab` 循环 4 tab；`A/D` 城市；`Z/X` 货类 0..18；`F` 排序；`M` 仅可接；`W/S` 选择；`Enter` 接单；`Esc` 返回；鼠标用 `ShanhaiGameplayUi::MarketListX/RowTop/RowW/RowH` 与既有常量。
- **探索**：`T/Tab` 切名片/成就；`A/D` 选城；`W/S` 滚动成就（上限 `AchievementsMaxScroll`）。

## 6. 阶段 2：导航 HUD / 全屏地图 / 设施面板 / 公司起步引导

### 6.1 导航（`ShanhaiNavUI.h` + `ShanhaiNavUI.inl`，已接入 `ShanhaiUI.cpp`）

数据来源：`AShanhaiGameMode` 的 `FShanhaiUi.Nav*` 字段（world-nav-core 在 `TickNavigation` 中填充）+ `GetNavRoute()/GetNavDestinations()`（路线几何/目的地世界坐标）+ `ShanhaiNav::GlobalGraph()/IsEdgeExplored()/ExploredEdges*()`。

| 字段（`FShanhaiUi`） | 含义 |
|---|---|
| `NavActive / NavMapOpen / NavOffRoute / NavArrived` | 是否导航中 / 全屏地图开 / 偏航 / 已到达 |
| `NavGuideText / NavGuideRoad / NavDestName` | 本段指令 / 进入道路 / 目的名 |
| `NavGuideTurn` | `ETurn` 0..8（Straight/SlightLeft/Left/SharpLeft/SlightRight/Right/SharpRight/UTurn/Arrive） |
| `NavNextDistM / NavRemainingM / NavRemainingTimeSec` | 下一动作距离 / 剩余里程 / 剩余时间 |
| `NavTargets / NavTargetNames` | 途经顺序（node id / 显示名） |
| `NavDestSel / NavMapScroll / NavMapCityFilter / NavReroutes` | 目的地下拉选中行（筛选后绝对行）/ 首行 / 城市筛选（-1 全部，0 重庆，1 西安，2 成都，3 走廊）/ 重算次数 |

- **HUD 指引条**（`State==Playing && NavActive && !NavMapOpen && !bSeatMenu && !bShowSettings`）：顶部中间 `(508, 22, 692, 92)`；multi-stop HUD 同时显示时下移到 y=146。内容：转向徽标（直行/左转/右转/…+箭头）、`NavGuideText`、`NavGuideRoad`、下一动作距离 + 进度条、剩余里程/时间、目的名、偏航提示「已偏离路线 · 自动重算（N 次）」/ 到达提示、`V 地图` 键标。
- **全屏地图**（`NavMapOpen`）：`ShanhaiNavUI.inl` 绘制，不受 State 限制（推荐仅在 Playing/Paused 打开）。
  - 地图面板 `(64,104,948,748)`：路网 graph（主干 / 支路环线 / 城际走廊）、已探索高亮、当前路线（Amber 粗线 + 光晕；偏航变红）、目的地标记（城市/地标/停靠点；选中 Amber 环 + 标签、途经 Teal 环）、玩家位置标记（沿 `NavRoute.Pts/Cum` 以 `TravelledM` 插值 + 呼吸环）、图例、已探索边/里程、`N↑`。
  - 右侧面板 `(1028,104,348,748)`：5 个城市筛选 pill `(1044+i·64,148,60,30)`（全部/重庆/西安/成都/走廊）；目的地行 8 行 `(1044, 192+r·54, 316, 48)`；上滚/下滚 `(1044/1206, 626, 154, 30)`；当前路线卡 `(1044, 666, 316, 82)`；按钮 2×2 `(1044/1206, 756/804, 154, 40)`＝设为导航 / 追加途经 / 清除导航 / 关闭地图。
  - **命中** `ShanhaiGameplayUi::FNavHit HitNavMap(const FVector2D& DesignPos, int32 DestSel, int32 Scroll, int32 CityFilter)`（也提供 `(D, Scroll)` 重载）：
    - `Kind`：0 none ｜ 1 目的地行（`Index` = 筛选后绝对行号 = `Scroll + r`）｜ 2 设为导航 ｜ 3 追加途经 ｜ 4 清除导航 ｜ 5 关闭地图 ｜ 6 城市筛选（`Row` 0 全部 / 1 重庆 / 2 西安 / 3 成都 / 4 走廊 → `NavMapCityFilter = Row==0 ? -1 : Row-1`）｜ 7 上滚 ｜ 8 下滚。
  - **输入契约**（`ReadInput`，建议 career-company/world-nav 接）：`V` 边沿→`SetNavMapOpen(!NavMapOpen)`（`M` 仍是音量）；地图开时 `Esc/V` 关；鼠标 `HitNavMap`；`W/S/↑↓` 移 `NavDestSel`（clamp 0..N-1 并让 `NavMapScroll` 跟随）；`A/D/←→` 循环筛选；`PgUp/PgDn` 滚动；`Enter`→`ConfirmNavSelection()`；`Kind=2/3/4` → 对应 `ConfirmNavSelection()` / `NavigateTo(NodeId, true)` / `ClearNavigation()`；`Kind=5` → `SetNavMapOpen(false)`；`Kind=7/8` → `NavMapScroll ± 1`（clamp `0..max(0,N-8)`）。`N = ShanhaiNav::FilteredDestinations(GetNavDestinations(), Ui.NavMapCityFilter).Num()`。
  - 显示辅助：`NavDistText/NavKmText/NavTimeText/NavKindLabel/NavKindColor/NavCityFilterId`。

### 6.2 世界菜单入口（`ShanhaiUI.h` / `ShanhaiUI.cpp` / `ShanhaiAtlasMenu.inl`，已改）

- `FWorldMenuLayout::Side[5]`：`0` 每日挑战（L）/ `1` 继续（C）/ `2` 联运公司（G）/ `3` 设置（O）/ `4` 探索与成就（P）。
- 位置：`(1110, 88 + i·46, 252, 40)`；世界菜单右列 5 行（原 4 行 50 步长 → 5 行 46 步长，底 312 < 城际高速标题 324）。
- 输入需同步：hover 循环 `k<5`；点击 `Side[4]` → `EnterExplore(0)`（P 键 EnterExplore 已存在）；`Side[2]` 保持 → `EnterCompany(0)`。

### 6.3 设施交互面板 + 公司起步引导（`ShanhaiM5OverlayUI.h` + `ShanhaiM5OverlayUI.inl`，绘制已写；等 `FShanhaiUi` 字段落盘后并入 `ShanhaiUI.cpp` include）

需要的 `FShanhaiUi` 字段（career-company 加）：

```cpp
// 公司起步 5 步引导（0 取旧挂车 / 1 接首单 / 2 交付首单 / 3 服务区休整 / 4 雇首名司机并派车）
bool bGuideActive = false; int32 GuideStep = 0; int32 GuideDoneMask = 0; // bit0..4 = 已完成
// 设施交互面板（E 打开）
bool bFacilityOpen = false; int32 FacilityKind = 0;   // 0 服务区 / 1 货运站·仓库·门店 / 2 车库·车行
FString FacilityKicker, FacilityTitle, FacilitySub;
TArray<FString> FacilityRows;   // 每项 "Label|Sub|Enabled"（Enabled 1/0）；建议 ≤5 行
int32 FacilitySel = 0;
```

- **引导卡**：`GuideCardRect() = (28,190,372,164)`（左上路线卡下方）；`bGuideActive && State==Playing && !bFacilityOpen && !NavMapOpen && !bSeatMenu && !bShowSettings` 时显示。标题「第 N / 5 步 · {GuideStepTitle}」、正文 `GuideStepBody`、5 个步骤进度块（已完成 Teal ✓ / 当前 Amber / 待办灰）、`G 收起/展开` 提示、已完成计数。
- **设施面板**：`FacilityCardRect() = (420,206,600,486)`；行 5 行 `(456, 330+r·56, 528, 48)`；关闭按钮 `(886,634,102,34)`。每行 `Label|Sub|Enabled`；无行时显示"暂无可执行操作"；`FacilityKind` 决定主题色（服务区 Teal / 货运站 Amber / 车库 Gold）。
- **命中** `ShanhaiGameplayUi::FFacilityHit HitFacility(const FVector2D& DesignPos, int32 RowCount)`：`Kind` 0 none ｜ 1 行（`Index` 0..4）｜ 2 关闭按钮。
- **输入契约**：`E` 在 `bCanInteract` 时打开设施面板（服务区：休整 +1h / +6h / 到次日 06:00；货运站：就地接单/装卸/刷新；车库：进入 Company 对应 tab）；面板开时优先处理：`Esc` 关、`W/S/↑↓` 改 `FacilitySel`、`Enter` 或鼠标 `HitFacility`（Kind=1 执行、Kind=2 关闭）；`G` 边沿→切 `bGuideActive`；事件驱动更新 `GuideStep/GuideDoneMask`（旧档不触发）。

## 7. 验证与证据

### 7.1 构建 / 脚本

- 构建：`artifacts/ue/m5-build-13.log`（14:11，Succeeded，含全部 UI 修复）与 `artifacts/ue/m5-ui-build-5.log`（13:31，Succeeded，首轮通过）；过程日志 `m5-ui-build-1..5.log`、`m5-build-*.log`。
- `ui` 自动脚本（career-company 在 `ShanhaiAutoGameplay.cpp` `AutoName == "ui"`，**one-action-per-step**：切页/设状态与 `TakeShot` 分步，避免异步截图错位）：
  - 运行：`UnrealEditor.exe Shanhai.uproject -game -windowed -ResX=1440 -ResY=900 -nosplash -log -abslog=artifacts/ue/m5-ui.log -ShanhaiScript=ui -DisableAllScreenMessages`
  - 结果：`[GC][ui] DONE fails=0` / `RESULT: ALL PASS`（14:12:50），18 张 1440×900 截图全部落地；`m5-ui.log` 为日志。
  - 断言：`Ui.SlotCards.Num()==3 && [0].bExists && [1].bExists && ![2].bExists`、`bGuideActive && State==Playing`、`bFacilityOpen && FacilityRows.Num()>=4`、`NavActive`、`NavMapOpen` 全部 PASS。
- 测试数据隔离：`ui` 脚本写入 `Saved/shanhai_slots/slot1/2`（槽 3 留空）并依赖该状态；运行前备份 `Saved/shanhai_slots/`、`shanhai_career.json*`，跑完恢复。截图 01–18 为测试档 `山海联运`（Money 82,500 / Lv.4 / 3 车头 3 挂车 2 司机在途），不是玩家正式档；正式档请用 `slots` 流程新建（默认 `¥17,156 / Lv.1`）。
- `slots`/`company` 功能回归脚本由 career-company 拥有：`m5-slots.log`（DONE fails=5）、`m5-company.log`（DONE fails=10）为其数据层用例的失败，非 UI 布局；由 career-company 跟进（不在本 UI 线范围）。

### 7.2 截图（`docs/screenshots/m5-ui/`，1440×900，18 张）

| 文件 | 内容 |
|---|---|
| `ue-m5-ui-01-slots.png` | 启动「公司存档」3 槽（2 有档 + 1 空槽、品牌色、资金/等级/时长/保存/备份、主/次按钮、键位提示） |
| `ue-m5-ui-02-slot-new.png` | 新建公司 modal（输入框、字数、3 品牌色、取消/创建） |
| `ue-m5-ui-03-company-overview.png` | 联运公司 · 总览（4 统计卡、快捷入口、今日账本、在途司机/预计运费工资、公司承运单池/接单） |
| `ue-m5-ui-04-company-tractors.png` | 车头 tab（自有车头行：车牌·车型/归属/车况/残值/状态；详情；设为主车/调拨/卖出；4 款购买；技术升级 3 项） |
| `ue-m5-ui-05-company-trailers.png` | 挂车 tab（3 类挂车、当前挂车/司机、专线货类 + 旧 N 类、挂上/卸下/调拨/卖出、购买、18 货类匹配规则卡） |
| `ue-m5-ui-06-company-drivers.png` | 司机 tab（12 名、已雇/在途、三技能、等级/工资、区域/货类/车头/挂车/ETA/预计运费−工资、8 个操作按钮） |
| `ue-m5-ui-07-company-finance.png` | 财务 tab（现金/贷款/额度/利率、车库 3 行与升级按钮、贷款与信用、借款/还款/还清、近期财务动态） |
| `ue-m5-ui-08-company-ledger.png` | 账本 tab（逐趟/购车/雇司机/车库/挂车 逐笔、余额、分类合计、经营统计、已承运货类） |
| `ue-m5-ui-09-market-own-trailer.png` | 市场第 4 tab「自有挂车」：8 条匹配专线、◆ 标记、需挂车、当前挂车 pill、专线详情（报酬 ×1.35/时限 ×0.8） |
| `ue-m5-ui-10-market-cargo18.png` | 自有挂车 + 货类筛选「快递包裹」（18 货类口径 0..18），2 条匹配 |
| `ue-m5-ui-11-achievements-new.png` | 探索/成就（36 项、5 分组、新成就、20 地标口径、滚动到公司/车队新成就） |
| `ue-m5-ui-12-company-confirm.png` | 公司二次确认 modal（确认卖出车头，取消/确认执行） |
| `ue-m5-ui-13-market-own-trailer-box.png` | 切回当前挂车=厢式后的「自有挂车」8 条（无筛选残留） |
| `ue-m5-ui-14-guide.png` | 重庆驾驶 HUD + 公司起步 5 步引导卡（第 1 步、进度块、G 收起） |
| `ue-m5-ui-15-facility.png` | 设施交互面板（车库·车行：进入联运公司/车头挂车/车库财务/关闭） |
| `ue-m5-ui-16-nav-hud.png` | 驾驶 HUD + 导航指引条（到达/下一动作/剩余里程时间/目的/偏航/V 地图；已隐藏旧视角 pill） |
| `ue-m5-ui-17-nav-map.png` | 全屏路网地图（主干/支路/走廊/已探索/路线、目的地 135、筛选/滚动/当前路线/4 按钮） |
| `ue-m5-ui-18-nav-map-filter.png` | 地图按重庆筛选（50 个、选中较场口、途经解放碑、标签碰撞避让） |

`artifacts/ue/ue-m5-ui-*.png` 为原始输出；`docs/screenshots/m5-ui/` 为归档副本。`ue-gc-slots-*` / `ue-gc-company-*` 为 career-company 的功能回归截图。

### 7.3 文案 / 版本

- HUD `Ui.ModeTag`（`ShanhaiGameMode.cpp` 由 company-ui 改 3 行）：`M5 联运 · 城市 · {EnName} · {weather}`、`M5 联运 · 城际走廊 · {corridor} · {weather}`、`M5 联运 · 连续世界 · {A} → {B} · {weather}`；不再出现 `M4 城市篇/M4 城际走廊`。
- 市场 TopChrome `FREIGHT MARKET · M5`；世界菜单第 5 项 `P · 探索与成就`。README 版本/CHANGELOG 由 lead 统一。

### 7.4 已知遗留 / 备注

- `Slots`/`Company` 功能回归脚本（`m5-slots.log` 5 fail、`m5-company.log` 10 fail）为 career-company 数据/用例状态问题（如重复雇佣、共享 Career 状态），不属 UI；由 career-company 跟进。
- 自有挂车 tab 显示「已拥有挂车」可接的全部 8 条专线；当前挂车不匹配的行会显示红字「挂车不匹配 · 需 X 挂车」并禁止接单（符合 `OwnTrailerOffers` 口径）。
- 全屏地图在 1440×900 为静态全路网；`重庆` 城区目的地较密（50 个），标签已做两遍排布 + 碰撞避让；未做鼠标悬停 tooltip / 地图上直接点标记（用右侧列表或键盘选择）。
- `ShanhaiNav.h` 的 `FRoute` 无每段逐点 explored 缓存，已探索边来自 `ShanhaiNav::IsEdgeExplored`（会话级）。
- 设施面板最多显示 5 行（`FacilityRowsVisible`），当前 career-company 各设施 4–5 行，满足；>5 行时只显示前 5 行并提示。
- 截图 01–18 测试档数据（82,500 等）非正式档；正式档用新建公司流程验证（`ue-gc-slots-*` 为另一套隔离用例）。
- 当前未提交（按 lead 要求不 commit/push）。
