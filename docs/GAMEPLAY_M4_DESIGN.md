# 山海之间 · M4 玩法层设计（GAMEPLAY_M4_DESIGN）

> 负责人：gameplay-core ｜ 日期：2026-12-22 ｜ 状态：**P1 数据层 + 自检已落地**（UI 接入见 §8 的进度列）
> 上游：[`MULTICITY_MASTER_PLAN.md`](MULTICITY_MASTER_PLAN.md) §1/§2/§4.2、[`CONTENT_PLAN.md`](CONTENT_PLAN.md)（M3.5 24 单/12 货类/三星/12 成就/Lv10 的 ETS2 对标）
> 代码：`ShanhaiCareer.*`（v4 存档 + 经营 + 事件）、`ShanhaiMarket.*`（新：动态市场/每日挑战/特色合同）、`ShanhaiExplore.*`（新：探索/城市 mastery/城市名片）、`ShanhaiAutoGameplay.cpp`（新：`market`/`multistop`/`explore`/`career` 自检）、`ShanhaiUI.*`（合同板/市场/每日/多停靠 HUD/结算/探索/成就/车库经营页）。

---

## 0. 一句话

在「同一无缝 World · 重庆/西安/成都 + 成渝/渝陕两条走廊」上，把 M3.5 的固定 24 单改成**城市/走廊驱动的动态运单市场 + 每日挑战 + 特色合同**，运单支持 **1–3 个停靠点**（到圈低速 `E` 装/卸，最后一站结算），并把**探索度 / 城市 mastery / 23 成就 / 3 城车库·4 款卡车·6 名司机·贷款信用·公司声望**全部纳入**全新存档 v4**；旧 v1/v2/v3 档不迁移（备份后忽略，不崩）。**M4 起只做卡车：船/运河/枫桥/水乡全部移除**（`canal_tea` 合同、`RouteCanal` 路线组、`canal_clean` 成就、`bCanal` 语义一律下线；旧 24 单中非运河的 23 单仅作 legacy 数据回归）。

设计硬约束：
- 旧山海城/旧 5 路线不再作为主内容：旧 24 单去掉 `canal_tea` 后的 **23 单**保留为 `ShanhaiCareer::LegacyContracts()`（只给旧脚本/数据回归用，不进入新菜单/市场/地图）。旧成就去掉 `canal_clean` 后保留 11 个，**再新增 12 个** → 共 **23 个成就**。
- 12 货类（`EShanhaiCargoType` 0..11）与三星/等级 10 原样保留；`ApplyRun` 旧金额公式对旧 24 单**逐分不变**（新增奖励项只在有 Stops≥2 / 每日 / 特色 / 经营项时生效）。
- 存档 `Version = 4`。旧档 `version < 4` → 备份 `shanhai_career.v3.bak.json` 后**弃用**，用默认 v4 新档（不迁移）。
- 数值：新档 ¥17,156 起步；干净跑 1 单约 +¥2,000–3,800；10–20 单后可雇第一名司机（¥6,000）或买第一辆中卡（¥26,000）；每日/三星/里程给额外成长。

---

## 1. 数据模型（`ShanhaiCareer.h`）

### 1.1 停靠点 `FContractStopDef`（每站：POI id / 名称 / 动作 / 类型 / 奖励权重）

| 字段 | 类型 | 说明 |
|---|---|---|
| `PoiId` | FString | 世界停靠点 id（对应 world-core `FCityRecipe.Stops[].Id`：`cq_*` / `xa_*` / `cd_*` / `cor_*`） |
| `Name` | FString | 中文站名 |
| `Action` | FString | `pickup` 取货 / `transfer` 中转（再装/换装）/ `dropoff` 卸货 |
| `CargoTag` | FString | 该站货签（如「鲜毛肚」「文物箱」） |
| `RewardWeight` | int32 1..3 | 该站奖励权重；多站加成按权重和计（§2.4） |

**站数语义（1–3 站）**：
- **1 站**（单站兼容）：`Stops = [dropoff]` —— 货已在车上，到站卸货即结算（等价旧单站合同；`multistop` 兼容此形态）。
- **2 站**：`[pickup, dropoff]` —— 起点装货 → 终点卸货结算。
- **3 站**：`[pickup, transfer, dropoff]` —— 起点装货 → 中转到站（再装/交接）→ 终点卸货结算。
- `OriginPoi = Stops[0].PoiId`，`DestPoi = Stops.Last().PoiId`；`Origin/Dest` 文案保持与 `Stops` 首尾一致。
- 规则：未到当前站停靠圈（`dist <= Radius` 且 `speed <= 1.8 m/s`）按 `E` 无效（toast「未到停靠圈 / 请先到 ① xx」）；必须按顺序（`NextStop` 单调递增）；每站完成给 toast `① 已装货 → 下一站 ② xx`；部分货损 `CargoIntegrity` 与已用时限**跨站累计**（不重置）；最后一站完成 → `FinishRun()` 结算。旧单站场景：到 bay 按 E 即视为完成唯一/最后站。

### 1.2 合同模板 `FShanhaiContractDef` 扩展字段（旧字段全部保留）

| 字段 | 说明 |
|---|---|
| `CityId` | `chongqing` / `xian` / `chengdu` / `corridor`（城市归属；走廊单 = `corridor`） |
| `FromCity`, `ToCity` | 走廊单两端（城市单 = CityId）；用于「跨城长途」与城市 mastery 分摊 |
| `OriginPoi`, `DestPoi` | 首/末站 POI id |
| `Stops[]` | 1–3 站（§1.1） |
| `WeightT` | 货物吨位（= 载重门槛；`<= 当前卡车 LoadT` 才可接） |
| `bFeatured` | 手写特色合同（常驻、可重复刷星，不锁完成） |
| `bDynamic` | 动态市场生成（`dyn_*`） |
| `bDaily` | 每日挑战（`daily_*`） |
| `DailyDay` | 每日单的 `YYYYMMDD` |
| `Urgency` | 0 普通 / 1 加急 / 2 特急（→ 价格 ×1.00/×1.15/×1.30、限时更紧） |
| `Shift` | `morning` / `dusk` / `night`（夜班 = `Weather="Night"`，吃 `night_owl` 计数） |
| `LongHaul` | bool，走廊长途单（>15 km） |
| `BonusReward` | 特色单/每日单额外奖励（并入 `Out.SpecialBonus`） |
| 旧字段 | `bCanal/bHighway/bCoast/bCity/DistanceKm/BaseReward/CleanBonus/FuelCost/MinLevel/TimeLimit/TimeBonus/Weather/CargoType/CargoName/Fragility/TempSensitivity/SafeSpeed` 保留；新单 `bCity/bHighway…` 不再决定场景（场景由 `CityId`+`Stops` 决定） |

### 1.3 城市/POI/地标表（`ShanhaiExplore.*` 与 `ShanhaiMarket.*` 共用）

| CityId | 名称 | 车库 | 起点 POI（主仓） | POI 池（节选） | 官方地标 slug（探索目标） |
|---|---|---|---|---|---|
| `chongqing` | 重庆 · 山城 | 山城车库（初始 Lv.1 已有） | `cq_ranch` 火锅生鲜仓 / `cq_warehouse` 山城中心仓 | `cq_hongyadong` 洪崖洞、`cq_jiefangbei` 解放碑、`cq_chaotianmen` 朝天门、`cq_libazi` 李子坝、`cq_suodao` 长江索道、`cq_panlong` 盘龙立交、`cq_guanyinqiao` 观音桥、`cq_ciqikou` 磁器口、`cq_nanbinlu` 南滨路 | `cq_hongyadong`, `cq_jiefangbei`, `cq_chaotianmen`, `cq_libazi`, `cq_suodao`, `cq_panlong` |
| `xian` | 西安 · 长安 | 长安车库（¥32,000 购） | `xa_warehouse` 长安物流园 | `xa_yongningmen` 永宁门、`xa_zhonglou` 钟楼、`xa_gulou` 鼓楼、`xa_huiminjie` 回民街、`xa_dayanta` 大雁塔、`xa_datangu` 大唐不夜城、`xa_bingmayong` 兵马俑、`xa_linTong` 临潼·兵马俑 | `xa_yongningmen`, `xa_zhonglou`, `xa_gulou`, `xa_huiminjie`, `xa_dayanta`, `xa_bingmayong` |
| `chengdu` | 成都 · 蓉城 | 蓉城车库（¥36,000 购） | `cd_warehouse` 蓉城配送中心 / `cd_ranch` 蓉城火锅仓 | `cd_kuanzhai` 宽窄巷子、`cd_jinli` 锦里、`cd_anshun` 安顺廊桥、`cd_panda` 熊猫基地、`cd_chunxi` 春熙路、`cd_tianfu` 天府广场、`cd_caotang` 杜甫草堂、`cd_global` 环球中心、`cd_jiuyanqiao` 九眼桥 | `cd_kuanzhai`, `cd_jinli`, `cd_anshun`, `cd_panda`, `cd_chunxi`, `cd_tianfu`, `cd_caotang`, `cd_global` |
| `corridor` | 城际走廊 | —（走廊无车库；司机可指派） | `cor_chengyu_sa` 大足服务区 / `cor_yushan_sa` 渝北服务区 / `cor_yushan_lintong` 临潼服务区 | `cor_chengyu_sa`, `cor_yushan_sa`, `cor_yushan_lintong` | 走廊地标 `cor_*` 只计探索，不计「官方地标全发现」 |

> **与 world-core 对齐**：`Notify*` 对任意 `cq_/xa_/cd_` 前缀 slug 都计数（不要求与官方表一致）；「全部地标」成就按每城 *前缀去重计数 ≥ 目标数*（cq 6 / xa 6 / cd 8）判定，官方表用于城市名片展示与进度上限（`max(目标, 已发现)`）。

### 1.4 特色合同 / 招牌单（`ShanhaiMarket::FeaturedContracts()`，15 张，常驻可重复刷）

| Id | 标题 | 城市 | 站（动作：POI） | 货类/货名 | 吨 | Lv | km | 基础+洁净 | 限时/+奖 | 班次 |
|---|---|---|---|---|---|---|---|---|---|---|
| `feat_cq_hyd_night` | 洪崖洞夜景急送 · 火锅冷链 | chongqing | 取 `cq_ranch` → 转 `cq_chaotianmen` → 卸 `cq_hongyadong` | FragileColdChain 鲜毛肚 | 8.4 | 2 | 7.5 | 2900+720 | 190s/+520 | night |
| `feat_cq_libazi` | 李子坝穿楼 · 文创打卡件 | chongqing | 取 `cq_guanyinqiao` → 卸 `cq_libazi` | Fragile 文创相机 | 3.2 | 1 | 5.2 | 1750+430 | — | dusk |
| `feat_cq_suodao` | 长江索道 · 江岸药急送 | chongqing | 取 `cq_jiefangbei` → 转 `cq_suodao` → 卸 `cq_nanbinlu` | Pharma 江岸药剂 | 4.8 | 3 | 8.0 | 3200+760 | 200s/+560 | night |
| `feat_cq_panlong` | 盘龙立交 · 山城重钢 | chongqing | 取 `cq_chaotianmen` → 卸 `cq_panlong` | General 钢构件 | 16.0 | 2 | 9.2 | 2500+600 | — | dusk |
| `feat_cq_ciqikou` | 磁器口 · 盖碗茶与麻花 | chongqing | 取 `cq_ciqikou` → 转 `cq_jiefangbei` → 卸 `cq_hongyadong` | TeaLeaf 明前茶 | 4.6 | 2 | 8.6 | 2300+560 | 210s/+420 | dusk |
| `feat_xa_ruins` | 城墙文物专运 · 永宁门 | xian | 取 `xa_warehouse` → 转 `xa_zhonglou` → 卸 `xa_yongningmen` | Ceramic 文物箱 | 5.8 | 4 | 9.8 | 3700+880 | — | dusk |
| `feat_xa_huimin` | 回民街 · 长安夜宴 | xian | 取 `xa_gulou` → 转 `xa_huiminjie` → 卸 `xa_datangu` | ColdChain 夜宴食材 | 7.8 | 2 | 8.4 | 2550+600 | 200s/+420 | night |
| `feat_xa_bingmayong` | 兵马俑 · 临潼专线 | corridor (xian→xian) | 取 `xa_warehouse` → 卸 `cor_yushan_lintong` | HighValue 陶俑文创 | 9.6 | 5 | 22.0 | 4300+980 | 2545s/+600 | dusk |
| `feat_xa_dayanta` | 大雁塔 · 不夜城灯彩 | xian | 取 `xa_zhonglou` → 转 `xa_dayanta` → 卸 `xa_datangu` | Fragile 灯彩展板 | 4.2 | 1 | 7.8 | 1950+480 | 170s/+380 | night |
| `feat_cd_panda` | 熊猫基地 · 文创早班 | chengdu | 取 `cd_warehouse` → 卸 `cd_panda` | Fragile 熊猫文创 | 3.5 | 1 | 6.4 | 1850+460 | — | morning |
| `feat_cd_hotpot` | 宽窄巷子 · 蓉城火锅冷链 | chengdu | 取 `cd_ranch` → 转 `cd_kuanzhai` → 卸 `cd_jinli` | FragileColdChain 火锅食材 | 8.2 | 3 | 8.8 | 3100+760 | 200s/+520 | night |
| `feat_cd_global` | 环球中心 · 电子集配 | chengdu | 取 `cd_warehouse` → 转 `cd_chunxi` → 卸 `cd_global` | Electronics 电子模组 | 6.4 | 4 | 9.6 | 3400+800 | 220s/+460 | dusk |
| `feat_cd_caotang` | 草堂 · 川茶雅集 | chengdu | 取 `cd_caotang` → 转 `cd_tianfu` → 卸 `cd_anshun` | TeaLeaf 川茶 | 4.8 | 2 | 8.2 | 2400+580 | 200s/+400 | morning |
| `feat_cor_chengyu` | 成渝冷链 · 双城直达 | corridor | 取 `cq_ranch` → 卸 `cd_warehouse` | ColdChain 成渝鲜货 | 10.5 | 4 | 20.0 | 5200+1200 | 1150s/+700 | night |
| `feat_cor_yushan` | 渝陕文脉 · 长安文物回运 | corridor | 取 `cq_chaotianmen` → 转 `xa_linTong` → 卸 `xa_yongningmen` | Ceramic 文物箱 | 6.8 | 6 | 24.0 | 6800+1500 | 1400s/+900 | dusk |

（`feat_xa_bingmayong` 归 `corridor` 城市类别用于长途判定，但两端都在西安 → 城市 mastery 记 `xian`；`feat_cor_chengyu` 记 `chongqing`+`chengdu` 各半；探索度不计。城市分布：重庆 5 / 西安 3（+ 兵马俑 corridor→西安 1）/ 成都 4 / 走廊 3。限时秒数为按 12.5 m/s（城）/16 m/s（走廊）×1.7–1.9 余量估算的整秒值（如 7.5 km → 955 s）；`TimeLimit` 为 0 的为不限时单。**所有特色单 `BonusReward = round(BaseReward × 0.08)`（招牌奖励）**；实际数值以 `ShanhaiMarket.cpp` 的 `FeaturedContracts()` 为唯一数据源，`market` 脚本断言其不变量。）

---

## 2. 动态运单市场（`ShanhaiMarket.*`）

### 2.1 生成

- 输入：`FShanhaiCareer` + 当前 `DateKey = YYYYMMDD` + `MarketRefresh`（全量刷新计数）+ `MarketChurn`（完成单导致的局部刷新计数）+ `MarketSalt`（新档固定 `7621`，随存档）。
- 种子：`BaseSeed = Mix(MarketSalt, DateKey, MarketRefresh)`（纯整数 32-bit xorshift，跨平台可复现，不依赖系统随机）。
- **16 条** offers，slot 0..15；每条：`OfferSeed = Mix(BaseSeed, slot * 0x9E3779B1)`。
- 每条 offer 生成步骤：
  1. **城市**：平衡「城市袋」由 seed 洗牌分配 —— Lv1–2：重庆 6 / 西安 5 / 成都 5；Lv3+：重庆 5 / 西安 4 / 成都 4 / 走廊 3（每批 16 条城市分布稳定且可复现；`corridor` 仅 Lv≥3 出现）；`corridor` 的 `FromCity/ToCity` 随机成渝/渝陕。
  2. **货类**：12 类按等级门槛抽：`General/Fragile/ColdChain` Lv1；`FragileColdChain/TeaLeaf/FreshFlower/Furniture` Lv2；`Ceramic/Electronics/Seafood` Lv3；`HighValue` Lv4；`Pharma` Lv5。权重：General 1.4 / Fragile 1.2 / ColdChain 1.1 / 其余 0.8–1.0。参数取该货类固定 profile（Fragility/TempSensitivity/SafeSpeed 同 M3.5 表，见 `ShanhaiMarket.cpp` `CargoProfile()`）。
  3. **路线/站数**：`roll = Rng%100` → 1 站 22%（仅城市，短途 `dropoff` 直达）｜2 站 48%（`pickup→dropoff`）｜3 站 30%（`pickup→transfer→dropoff`；corridor 固定 2–3 站）。POI 从该城 POI 池不重复抽（起点用主仓 70% 或地标 30%）。
  4. **距离**：城市 `4.6 + Rng%46 * 0.1` km（4.6–9.1）；走廊 `18.5 + Rng%35 * 0.1` km（18.5–21.9）。
  5. **紧急度**：`r=Rng%100` → 0 普通 62% / 1 加急 28% / 2 特急 10%（Lv≥3 时特急权重 +6%）。
  6. **班次**：`morning 22% / dusk 42% / night 36%`；`night` → `Weather="Night"`；加急/特急必带限时。限时 = 城市 `round(km×1000/12.5×1.55 + 25~40 s)`、走廊 `round(km×1000/16×1.85 + 70 s)`（5 km ≈ 11 分钟；20 km ≈ 39 分钟）；`TimeBonus = round(Base×0.15)`。
  7. **奖励**（§2.4）；**等级门槛**：`MinLevel = clamp(max(1, CargoMinLv, 1 + floor(DistanceKm/6)), 1, 10)` 再取整；走廊 ≥3。
  8. **Id**：`dyn_<DateKey>_<Refresh>_<slot>`（替换单 = `dynr_<DateKey>_<Refresh>_<churn>`）。
- **去重**：同批 16 条 `Id` 唯一；`(CityId, CargoType, 首末 POI)` 三元组唯一（重复则换 POI/货类重抽，最多 24 次）；与每日 3 单不重复使用同一「路线+货类」组合。
- **局部刷新（完成一单）**：`OnOfferCompleted(C, OfferId)` → 若 `OfferId` 属于当前市场且未移除：`MarketRemoved.Add(OfferId)`、`MarketChurn++`；新补位单 `Churn` 号以 `Seed = Mix(BaseSeed, 0xC0FFEE + Churn*7919)` 生成（同一 slot 位置）；**其余 15 条不变**。
- **全量刷新**：`FullRefresh(C, DateKey)` → `MarketRefresh++`、`MarketRemoved.Reset()`、`MarketChurn=0`、`MarketLastRefreshUtc=Now`。触发：
  - **新的一天**（`DateKey != MarketDay`）→ 全量 + 每日重置；`MarketDay=DateKey`。
  - **每隔 10 分钟**（`Now - MarketLastRefreshUtc >= 600`，`EnsureFresh` 在进车库/进市场页时检查）。
  - **回车库**（`OnEnterGarage(C, Now)`：距上次刷新 ≥ 120s 则全量刷新；不足 120s 不刷）。
- 可复现：同 `(Salt, DateKey, Refresh, Churn, Removed)` → 同列表（脚本断言）。`MarketSalt` 默认 7621 写死，新档同一天同刷新计数 → 同列表（便于截图/测试复现）。

### 2.2 展示 / 筛选

- 市场页显示 **16 条动态** + 切换到 **每日挑战 3 条** + **特色合同 15 条**（三个 tab）。全部行可滚动（6 行窗口 + W/S + 鼠标滚轮/点击行），行内显示：序号、标题、货类色条+货类标签、`城市 · 起 → 终`、站数图标（①→②→③）、`限时 xx s`、`Lv.N`、`¥价格`、紧急度徽标（加急/特急）、班次（夜班）。
- 筛选（`ShanhaiMarket::FilterOffers(Offers, Filter, C)`）：
  - `City`: `all` / `chongqing` / `xian` / `chengdu` / `corridor`
  - `CargoType`: -1 = 全部 或 0..11
  - `Sort`: 0 默认（紧急度→等级→价格降序）、1 价格降序、2 距离升序、3 等级升序
  - 过滤后仍保持确定性顺序；无结果时显示「没有符合条件的运单 · 清除筛选」。
- 键盘：`Tab` 切 tab（市场/每日/特色），`Q/E`（或 `[` `]`）切城市筛选，`Z/X` 切货类筛选，`F` 循环排序，`W/S` 选行、`Enter` 接单。

### 2.3 每日挑战（按日期 seed，3 单固定组合）

- `DailyOffers(DateKey)`（**只用日期**，同一天所有玩家相同）：
  1. `daily_<date>_0` **全城急件 · <城市>**：城市 = `DateKey % 3`（0 重庆 / 1 西安 / 2 成都）；货类 `Fragile`（偶数日）或 `FreshFlower`（奇数日）；2 站；加急；**限时**（`km×1000/12.5×1.7 + 45 s`）；额外奖励 `+35%`（`BonusReward = round(Base*0.35)`）；Lv.1。
  2. `daily_<date>_1` **高值专送 · <城市地标>**：城市 = `(DateKey+1) % 3`；`HighValue`（偶数日）或 `Ceramic`（奇数日）；3 站（含中转）；Lv.2；额外 `+30%`。
  3. `daily_<date>_2` **跨城长途 · <成渝/渝陕>**：走廊（偶数日成渝 / 奇数日渝陕），2 站；`ColdChain`/`Seafood`；`LongHaul`；限时 `km×1000/16×1.9 + 80 s`；额外 `+40%`；`MinLevel = 2`。
- 三条每日单的 `BaseReward/CleanBonus` 与动态市场同公式，`BonusReward` 额外 +30–40%；`Id` 以 `daily_` 开头，`bDaily=true`。
- **进度**：`DailyDone` = `"id|stars"`（仅当前 `DailyDay`）；完成任意一单 → 记入；完成全部 3 单 → 当日全清：
  - `DailyAllDone++`；`DailyLastCompleteDay` 若 = 昨天 → `DailyStreak++`，否则 `DailyStreak=1`；`DailyBestStreak = max`。
  - **每日单额外奖励（`BonusReward` 的 35/30/40%）每天每单只发一次**（`CompleteDaily.bWasNew` 才计入 `Out.DailyBonus`）；同日重跑该单只付基础+洁净+多站等。
  - 全清奖励：`DailyClearBonus = 1200 + 300 * min(DailyStreak, 5)`（加入当次结算的 `Out.DailyClearBonus`），`Reputation +20`，`XP +300`，toast「每日挑战全清 · 连签 N 天」。
  - 新的一天：`DailyDone` 清空、`DailyDay=DateKey`；若 `DailyLastCompleteDay < 昨天` → `DailyStreak=0`（断签）。
- 入口：菜单/合同板每日挑战 tab；显示日期、3 单、完成勾选、连签天数、全清奖励、倒计时到次日 00:00（本地时间）。
- 脚本可设 `ShanhaiMarket::SetDateOverride(int32 DateKey)` / `ClearDateOverride()` 使日期可测（默认 0 = 用 `FDateTime::Now()` 本地日期）。

### 2.4 奖励公式（`ApplyRun` 新增项，全部非负、仅加成）

| 项 | 公式 | 说明 |
|---|---|---|
| `BaseReward` | 模版/市场生成值 | 动态：`round((1150 + 115*Km) * CargoValue * UrgencyMul * LevelMul * Rng(0.92–1.08))`；`CargoValue`：General 0.92 / Fragile 1.0 / ColdChain 1.02 / FragileColdChain 1.08 / Ceramic 1.22 / HighValue 1.26 / Pharma 1.24 / FreshFlower 1.05 / Furniture 0.95 / TeaLeaf 1.05 / Seafood 1.18 / Electronics 1.12；`UrgencyMul` 1.00/1.15/1.30；`LevelMul = 0.94 + 0.03*Min(Level,10)`（0.97–1.24） |
| `CleanBonus` | `round(BaseReward*0.25)`（动态/特色/每日）；旧单沿用 `CleanBonus` 字段 | 原规则：0 剐蹭全额，1–2 次 1/3，≥3 次 0 |
| `StopBonus`（新） | `Stops.Num() >= 2` 时 `round(BaseReward * 0.03 * Σ RewardWeight)`；单站 0 | 权重：取货 1 / 中转 3 / 卸货 1 → 2 站 1+1 = 6%；3 站 1+3+1 = 15% |
| `SpecialBonus`（新） | `D.BonusReward`（特色/每日单的额外奖励） | 每日单 = round(Base×0.35/0.30/0.40)；特色单 = round(Base×0.08)（§1.4） |
| `DailyClearBonus`（新） | 见 §2.3 | 仅当本次结算使当日 3 单全清 |
| `LongHaulBonus`（新） | `D.LongHaul ? round(BaseReward*0.10) : 0` | 跨城长途奖励 |
| `TruckLoadBonus`（新） | 0（载重只做门槛，不另加钱） | 保持简单 |
| 旧项 | `GarageBonus`（8%：旧条件 `Garages.Num()>=2` → v4 改为「已拥有 ≥2 座车库」等价）、`WeatherBonus`（10% 雨/夜）、`TimeBonus`、`EcoBonus`（120）、`StreakBonus`、`- CargoPenalty`、`+ DriverIncome` | 对旧 24 单完全不变 |
| 有效时限（新） | `EffectiveTimeLimit = D.TimeLimit * 当前卡车 SpeedFactor` | 快车给更多余量（SpeedFactor 1.00–1.08）；`bTimeMet` 与 UI 倒计时都用它 |

`Out.Reward = Base + Clean + Garage + Weather + Time + Eco + Streak - CargoPenalty + StopBonus + SpecialBonus + DailyClearBonus + LongHaulBonus`（旧单各项新加成均为 0 → 金额不变）。

---

## 3. 多停靠点流程（`multistop`）

- Career 运行期字段（不存档）：当前合同 `FShanhaiContractDef ActiveDef`（由 `ShanhaiMarket::ResolveContract(C, ActiveContract)` 解析）、`int32 NextStop`（0..Stops.Num()-1，`== Stops.Num()` 表示全部完成）、`bool bCargoLoaded`（1 站单 = true；2/3 站单在 `pickup` 完成前为 false）。
- world-core 提供停靠圈位置（`ShanhaiWorld::FindStop(cityId, poiId)` → 世界坐标 + Radius；缺失时回退：沿当前路线 `s = RouteLength * StopFrac[i]` 的位置，半径 9 m）。
- **E 交互**：`dist <= Radius && Speed <= 1.8 m/s` → 本站可交互（HUD 显示 `E 装货 / E 卸货 / E 中转`）；否则 `E` 无效并 toast。
  - `pickup`：`bCargoLoaded=true; NextStop++`；toast「① 已装货 · 鲜毛肚 8.4t」。
  - `transfer`：`NextStop++`；toast「② 中转完成 · 下一站 ③ 洪崖洞」。
  - `dropoff`：
    - 若 `NextStop == Stops.Num()-1`（最后一站）→ `FinishRun()` 结算；
    - 否则（多卸货点形态，例如 3 站 = pickup, dropoff A, dropoff B）→ `NextStop++` 继续，不结算。
    - 本设计 3 站默认 `pickup→transfer→dropoff`；`dropoff` 非末站时保留多卸点语义。
- HUD（`Ui.Stops[]` / `Ui.StopStates[]` / `Ui.NextStop` / `Ui.InteractText`）：
  - 顶部/左上站点条：`① 取 火锅生鲜仓 → ② 转 朝天门码头 → ③ 卸 洪崖洞`；已完成 = 金色勾/实心，当前 = 琥珀高亮 + `E` 胶囊，未到 = 暗色。
  - 当前站指引：`下一站 ② 朝天门码头 · 距离 132 m`；到圈且低速 → `E 中转`。
  - 进度 = 已完成站数/总站数（取代/并列旧 Progress 条）。
- 部分货损/时限累计：`CargoIntegrity`/`Hits`/`Elapsed` 跨站不重置（world-core 的 TickTruck/Elapsed 本就不因站变而重置）；每站完成仅 toast，不结算、不清零。最后一站完成 → 既有 `FinishRun` 结算（三星/货损/时限照旧）。
- 兼容：1 站/旧单站场景（`Stops.Num()==1` → 到 bay 按 E 即结算）；无停靠圈数据时 `multistop` 脚本用「沿路线比例」回退；`multistop` 脚本断言：顺序强制（跳站 E 无效）、未到圈无效、低速要求、每站进度、跨站货损保留、最后一站才结算、三星结果。

---

## 4. 探索 / 城市 mastery / 成就（`ShanhaiExplore.*` + `ShanhaiCareer::Notify*`）

### 4.1 事件（world-core 调用；全部幂等、持久化到 v4）

```cpp
namespace ShanhaiCareer {
  bool NotifyVisit(FShanhaiCareer& C, const FString& CityId, TArray<FString>* OutNewAch = nullptr);
  bool NotifyLandmark(FShanhaiCareer& C, const FString& Slug, TArray<FString>* OutNewAch = nullptr);
  bool NotifyRoad(FShanhaiCareer& C, const FString& CityId, const FString& RoadId, TArray<FString>* OutNewAch = nullptr);
  bool NotifyStop(FShanhaiCareer& C, const FString& CityId, const FString& PoiId, TArray<FString>* OutNewAch = nullptr);
}
```
- 返回 true = 新发现；`OutNewAch` 附带本次新解锁成就标题。`NotifyLandmark` 可从 slug 前缀推断城市；多城市共享地标（prefix 不属于 cq/xa/cd）只计 LandmarksFound + `corridor` 探索。
- 合同启停自动补记：`StartContract` 记 `NotifyStop(C, city, 首站 POI)`；每完成一站记该站 POI；`ApplyRun` 按 `CityId` 记 `NotifyVisit` 与 `CityRuns`。

### 4.2 探索度（0–100%）

每城目标（`ShanhaiExplore::CityInfo`，保守阈值保证世界完成后可达 100%；分母取 `max(目标, 已发现)` 防卡死）：

| 维度 | 目标（cq / xa / cd） | 权重 | 进度 |
|---|---|---|---|
| 道路段发现 | 1 / 1 / 1（`cq_jiefangbei_ave` / `xa_changan_ave` / `cd_tianfu_ave`） | 20% | `min(1, 该城 RoadsFound / 1)` |
| 地标发现 | 6 / 6 / 8 | 35% | `min(1, 该城前缀地标数 / LandmarkTarget)`；官方表见 §1.3；任意 `cq_/xa_/cd_` 前缀 slug 也计入 |
| 停靠点访问 | 8 / 8 / 8 | 20% | `min(1, 该城 StopsFound / 8)` |
| 合同完成 | 8 / 8 / 8 | 25% | `min(1, 该城 CityRuns.runs / 8)` |

`ExplorePct = round(100 * (0.20*Road + 0.35*Landmark + 0.20*Stop + 0.25*Contract))`（四舍五入，满项 = 100；目标为保守阈值，世界内容 ≥ 目标即可达 100%）。走廊 `corridor` 不进城市 mastery；其道路/地标记入总探索统计（城市名片页副行）。停靠点/道路/地标都来自 `Notify*`（world-core 调用，幂等）。

### 4.3 城市 mastery（铜/银/金）

- `Runs`（该城结算单数；走廊单按 `FromCity`/`ToCity` 各 +1；`feat_xa_bingmayong` 记 xian）、`CityStars`（累计星）、`BestStars`（该城单趟最佳）。
- `ContractScore = min(100, Runs / 16 * 100)`（16 单 = 满分；城市/走廊单均计）。
- `StarScore = Runs>0 ? round(100 * (CityStars / (Runs*3))) : 0`（平均星率）。
- `MasteryScore = round(0.40*ExplorePct + 0.35*ContractScore + 0.25*StarScore)`（0–100）。
- 阈值：**铜 ≥ 25**、**银 ≥ 55**、**金 ≥ 80**；未到访 = 未启程（Tier 0）。
- `FCityCard`：`CityId, Name, Tagline, Visited, ExplorePct, RoadsFound/RoadTarget, LandmarksFound/LandmarkTarget, StopsFound/StopTarget, Runs, CityStars, BestStars, AvgStars, MasteryScore, Tier, TierName, NextTierScore, NextTierName`。城市名片页 3 张卡 + 总览（已访城市 n/3、发现地标 n/20、道路 n、停靠点 n、成就 n/23）。

### 4.4 成就 23（旧 11 保留 + 新 12；分组：启程 / 驾驶 / 探索 / 每日 / 经营；`canal_clean` 随运河下线）

| # | id | 名称 | 组 | 条件 | 进度显示 |
|---|---|---|---|---|---|
| 1 | `first_job` | 首单启程 | 启程 | 完成 1 趟 | n/1 |
| 2 | `clean5` | 零剐蹭 × 5 | 驾驶 | CleanRuns ≥ 5 | n/5 |
| 3 | `expressway` | 高速初体验 | 驾驶 | 完成 1 趟高速（旧单/走廊均算：HighwayRuns ≥ 1 或 LongHaulRuns ≥ 1） | n/1 |
| 4 | `level5` | 联运新星 Lv.5 | 经营 | Level ≥ 5 | Lv.n/5 |
| 5 | `fleet` | 车队初成 | 经营 | ≥2 辆车 或 ≥2 座车库 | n/2 |
| 6 | `capital50k` | 资产五万 | 经营 | Money ≥ 50,000 | ¥n/50,000 |
| 7 | `veteran10` | 老司机 × 10 趟 | 驾驶 | 完成 ≥ 10 趟 | n/10 |
| 8 | `star_collector` | 星耀山海 | 驾驶 | TotalStars ≥ 15 | n/15 |
| 9 | `all_routes` | 四线通达 | 驾驶 | 旧 4 公路线各 ≥1 单（legacy 数据回归） | n/4 |
| 10 | `clean_chain` | 连洁三连 | 驾驶 | IntactStreak ≥ 3 | n/3 |
| 11 | `night_owl` | 夜航常客 | 驾驶 | 限时/夜班完成 ≥ 3 单（`NightTimedRuns`，动态单也计） | n/3 |
| 12 | `three_cities` | 首访三城 | 探索 | VisitedCities ⊇ {chongqing,xian,chengdu} | n/3 |
| 13 | `landmark_all` | 地标全发现 | 探索 | 每城官方地标全部发现（cq6/xa6/cd8；前缀去重计数 ≥ 目标） | n/20 |
| 14 | `explore_100` | 一城百探 | 探索 | 任一城 ExplorePct = 100 | max%/100 |
| 15 | `daily_first` | 每日首胜 | 每日 | 完成 1 单每日挑战（DailyDoneDays ≥ 1 或 DailyDone ≥1） | n/1 |
| 16 | `daily_streak3` | 每日三连 | 每日 | DailyBestStreak ≥ 3（连续 3 天全清） | n/3 |
| 17 | `intact10` | 无货损十连 | 驾驶 | BestIntactStreak ≥ 10 | n/10 |
| 18 | `three_star_master` | 三星大师 | 驾驶 | ThreeStarRuns ≥ 20 | n/20 |
| 19 | `long_haul` | 跨城长途 | 驾驶 | LongHaulRuns ≥ 1（完成 1 单走廊长途） | n/1 |
| 20 | `fleet3` | 三车齐驱 | 经营 | OwnedTrucks ≥ 3 | n/3 |
| 21 | `garage3` | 三城车库 | 经营 | GaragesV4 ≥ 3 | n/3 |
| 22 | `driver5` | 司机班底 | 经营 | HiredDrivers ≥ 5 | n/5 |
| 23 | `reputation` | 声望卓著 | 经营 | Reputation ≥ 500 | n/500 |

- 判定：`ApplyRun` 末尾 + `EvaluateMeta(C)`（购买/雇佣/探索事件后调用；`Notify*` 内部也会调 `EvaluateMeta` 并把新解锁标题写入 `OutNewAch`）。全部 id 只追加一次。
- 成就页：5 组分区、2 列 × N 行滚动、每格 名称/条件/进度条（n/N）/解锁态（金/灰）；顶部 `n / 23 已解锁`。

---

## 5. 经营深化（`ShanhaiCareer` 的 v4 经济函数）

### 5.1 卡车（4 款，至少 3 档）`TruckCatalog()`

| Id | 名称 | 档 | 价格 | 载重 LoadT | 油耗系数 FuelFactor | 车速系数 SpeedFactor | 说明 |
|---|---|---|---|---|---|---|---|
| `sh_light` | 山城轻骑 · 4×2 厢式轻卡 | 入门（新档自带） | —（0） | 12.0 t | 0.86（省油） | 0.97 | 灵活省油，适合城内轻货；限时单余量 −3% |
| `sh_mid` | 秦川中卡 · 6×2 冷链车 | 中档 | ¥26,000 | 17.0 t | 1.00 | 1.03 | 可拉 16–17t 重货；限时余量 +3% |
| `sh_heavy` | 成渝重卡 · 6×4 干线牵引 | 高档 | ¥46,000 | 24.0 t | 1.12（费油） | 1.06 | 拉满重载/长途；限时余量 +6% |
| `sh_eco` | 雾都电驱 · 4×2 城市电动 | 中档 | ¥38,000 | 14.0 t | 0.68（最省） | 1.01 | 城内最省油：EcoBonus 最易拿；载重一般 |

- **载重**：`WeightT <= 当前卡车 LoadT` 才可接单（`CanTakeContract(C, D)`）；市场行/合同板显示 `需 16t · 载重不足`。
- **油耗**：`EcoBonus` 阈值 = `clamp(0.78 * (0.80 + 0.20*FuelFactor), 0.62, 0.92)`（轻卡 0.758、中卡 0.780、电驱 0.730、重卡 0.799）→ 省油车更容易拿「平稳」星/节能奖。
- **速度**：`EffectiveTimeLimit = TimeLimit * SpeedFactor`；世界驾驶目标速度乘 `SpeedFactor`（world-core 的 lane assist 读取 `ShanhaiCareer::CurrentTruck(C).SpeedFactor`，不读也可，仅表现为时限余量）。
- `BuyTruck(C, Id, &Msg)`：已拥有/等级不足（`Level >= TierLevel`：中卡 Lv2、重卡 Lv4、电驱 Lv3）/钱不够 → 失败；成功扣款、`OwnedTrucks.Add`、`Trucks` 镜像 +1、自动切换 `CurrentTruck`、`EvaluateMeta`。
- `SelectTruck(C, Id)`：仅已拥有；切换 `CurrentTruck`。

### 5.2 3 城车库（`GarageCatalog()`：`chongqing` 山城车库 / `xian` 长安车库 / `chengdu` 蓉城车库）

| CityId | 名称 | 购入价 | 升级 Lv1→2 | 升级 Lv2→3 | 每级加成 |
|---|---|---|---|---|---|
| `chongqing` | 山城车库 | 初始已拥有（Lv1，0 元） | ¥12,000 | ¥20,000 | 该城司机被动收入 +20%/级；全公司 `GarageBonus` 8% 需 ≥2 座车库 |
| `xian` | 长安车库 | ¥32,000 | ¥12,000 | ¥20,000 | 同上 |
| `chengdu` | 蓉城车库 | ¥36,000 | ¥12,000 | ¥20,000 | 同上 |

- `GaragesV4` 编码 `"cityId|level"`（1..3）；`GarageLevel(C, CityId)`（0 = 未拥有）。
- `BuyOrUpgradeGarage(C, CityId, &Msg)`：未拥有 → 按购入价买 Lv1（若无任何车库则直接购），已拥有 Lv1/2 → 升级扣升级价；最高 Lv3。
- 司机只能指派到**已拥有**的城市车库；走廊岗位不要求车库。
- `Garages`（旧数组）镜像为 `"<城市名>车库 · Lv.N"`；`OwnedGaragesCount(C) = GaragesV4.Num()`。
- UI 车库经营页：3 城 tab/卡片（拥有/等级/升级按钮/价格/所在司机），城市切换后显示该城车辆（当前车/切换）、司机、车库升级。

### 5.3 司机（6 名，可雇 + 指派城市/走廊，被动收入）

| Id | 姓名 | 技能 Skill | 雇佣费 | 说明 |
|---|---|---|---|---|
| `drv_zhou` | 周师傅 | 2 | ¥6,000 | 山城老司机 |
| `drv_lin` | 林师傅 | 3 | ¥9,000 | 长安线熟手 |
| `drv_tang` | 唐师傅 | 3 | ¥10,000 | 蓉城配送 |
| `drv_he` | 何师傅 | 4 | ¥13,000 | 冷链专线 |
| `drv_ma` | 马师傅 | 4 | ¥15,000 | 长途干线 |
| `drv_su` | 苏师傅 | 5 | ¥18,000 | 金牌司机 |

- `HiredDrivers`：driverId 列表；`DriverPosts`：`"driverId|postId"`（postId = `chongqing` / `xian` / `chengdu` / `corridor`）。
- 被动收入（每次 `ApplyRun` 结算时计入 `Out.DriverIncome`）：
  - 有效指派：城市岗位需要该城车库已拥有，否则该司机**不出车（¥0）**；走廊岗位任何已雇司机可派。
  - 每人收入：`round((160 + 60*Skill) * (1 + 0.20*(GarageLevel-1 for city posts)) * (post==corridor ? 1.15 : 1.0))`。
  - 例：Skill2 城市 Lv1 → 280；Skill3 城市 Lv2 → 360×1.2=432；Skill4 走廊 → 400×1.15=460。
  - 未指派（无 DriverPosts 条目）= 待命 ¥0（UI 显示「未指派」）。
- `HireDriver(C, Id)`：钱够、未雇；扣款、`HiredDrivers.Add`、`Drivers` 镜像姓名、默认指派到 `chongqing`（若已有山城车库）。
- `AssignDriver(C, DriverId, PostId)`：已雇；PostId 合法（城市必须已拥有车库 / `corridor` 随时）；写 `DriverPosts`。
- 上限 6 名。

### 5.4 贷款 / 信用

- 字段：`LoanBalance`（未还本金+利息）、`LoanBorrowed`（累计借入）、`LoanRepaid`（累计归还）、`CreditScore`（300–850，初始 600）。
- 信用额度：`CreditLimit(C) = min(80000, 6000 + 3000*Level + 2000*OwnedGarages + 40*max(0, CreditScore-600) + 500*min(Reputation,600)/100)`；`AvailableCredit = max(0, CreditLimit - LoanBalance)`。
- 利率（每次结算计息）：`CreditScore >= 700 ? 1.5% : 2.0%`；`Interest = round(LoanBalance * Rate)`，计入 `LoanBalance` 与 `Out.LoanInterest`（不直接从现金扣）。
- `Borrow(C, Amount)`：Amount 为 ¥1,000 的整数倍、`1,000 <= Amount <= AvailableCredit` → `Money += Amount`、`LoanBalance += Amount`、`LoanBorrowed += Amount`，`CreditScore -= 5`（借一次微降）。
- `Repay(C, Amount)`：`Amount` 为 ¥1,000 整数倍、≤ `min(LoanBalance, Money)` → 双方扣减、`LoanRepaid += Amount`，`CreditScore += 4 + 2*(Amount/1000)`（封顶 850）。
- 每次结算：`CreditScore += (LoanBalance==0 ? 2 : 0)`（按时无欠款微涨），封顶 850。
- 信用等级名：<600 普通 / 600–699 良好 / 700–799 优良 / 800+ 卓越。
- UI 车库经营页「财务」区：额度/已用/可用/利率/信用分/待还；`借 ¥5,000` `还 ¥5,000` 按钮（脚本可调 `Borrow/Repay` 大额）。

### 5.5 公司等级 / 品牌 / 声望

- 等级 = `Level`（Lv1–10，600×Level XP 曲线不变）；`LevelName`：1–2 新锐 / 3–4 成长 / 5–7 知名 / 8–9 区域龙头 / 10 全国联运。
- 品牌 = `Brand`（山海橙/雾青/松绿，不变）+ `CompanyName` 轮换。
- `Reputation`（0–1000，初始 0）：`ApplyRun` +6 基础，+2 三星，+4 每日单，+6 走廊长途，+2 每日全清；`ReputationTier`：<100 新锐 / 100–299 可靠 / 300–599 知名 / 600+ 传奇；`reputation` 成就 ≥500。Markets UI 显示公司等级/品牌/声望条。

---

## 6. 存档 v4（`Saved/shanhai_career.json`）

`Version = 4`。写入旧字段（全部保留，供旧 UI/脚本读）+ 新字段；读取严格校验类型/范围（沿用 `ParseCareer` 的严格风格），任何新字段缺失 → 默认值（但只有 `version==4` 才接受）。

**新字段（JSON key → 类型 → 默认）**

| key | 类型 | 默认 | 说明 |
|---|---|---|---|
| `version` | int | 4 | v4 才加载；<4 → 归档为旧档，新档 |
| `visitedCities` | string[] | [] | `chongqing/xian/chengdu` |
| `landmarksFound` | string[] | [] | 地标 slug 去重 |
| `roadsFound` | string[] | [] | `"cityId|roadId"` |
| `stopsFound` | string[] | [] | `"cityId|poiId"` |
| `cityRuns` | string[] | [] | `"cityId|runs|stars|bestStars"`（仅 3 城 + `corridor`） |
| `ownedTrucks` | string[] | [`sh_light`] | 卡车 id |
| `currentTruck` | string | `sh_light` | 当前车 |
| `garagesV4` | string[] | [`chongqing|1`] | `"cityId|level"` |
| `hiredDrivers` | string[] | [] | 司机 id |
| `driverPosts` | string[] | [] | `"driverId|postId"` |
| `loanBalance` / `loanBorrowed` / `loanRepaid` | int | 0 | 贷款 |
| `creditScore` | int | 600 | 300–850 |
| `reputation` | int | 0 | 0–1000 |
| `longHaulRuns` / `nightTimedRuns` | int | 0 | 走廊长途趟数 / 限时或夜班完成趟数（动态单也计） |
| `dailyDay` | int | 0 | 当前每日日期 YYYYMMDD |
| `dailySeed` | int | 0 | 日期派生 seed |
| `dailyDone` | string[] | [] | `"offerId|stars"` |
| `dailyStreak` / `dailyBestStreak` | int | 0 | 连签 |
| `dailyLastCompleteDay` | int | 0 | 上次全清日期 |
| `dailyAllDone` | int | 0 | 全清天数 |
| `dailyDoneDays` | int | 0 | 完成过任意每日单的天数（成就 daily_first） |
| `marketSalt` | int | 7621 | 市场盐 |
| `marketDay` | int | 0 | 市场所属日期 |
| `marketRefresh` | int | 0 | 全量刷新计数 |
| `marketChurn` | int | 0 | 局部刷新计数 |
| `marketRemoved` | string[] | [] | 被完成替换的 offer id |
| `marketLastRefreshUtc` | int (int64) | 0 | 上次全量刷新 Unix 秒 |

**旧 v3 字段**（`money/xp/level/company/brand/weather/onboarding/quality/volume/activeContract/trucks/garages/drivers/unlockedRoutes/upPower/upTank/upComfort/truckRuns/.../totalStars/bestStars/threeStarRuns/intactStreak/bestIntactStreak/contractStars/completedContracts/achievements`）：v4 仍读写；新档 `Defaults()` 给新 v4 默认（`welcome` 不预置 visited；`Trucks`/`Garages`/`Drivers` 作为新系统镜像）。旧 `unlockedRoutes` 不再使用。

**旧档处理（v1/v2/v3 不迁移）**：`LoadOrMigrate` 发现主档 `version != 4`：
1. 原文件复制为 `shanhai_career_legacy_v{1|2|3}.json`（按旧档 version 命名；日志 `[Shanhai] Legacy save archived -> ...`）。
2. 旧 `.bak` 不参与恢复。
3. 返回 `Defaults()` 新 v4 档并立即 `Save`（`FLoadReport.bMigratedLegacy=true`, `Note="legacy vN archived; fresh v4"`）；UI 可 toast「旧版存档已归档，M4 全新开始」。
4. 损坏主档：复制 `.corrupt`；若 `.bak` 是合法 v4 则恢复，否则新档。绝不因旧档/损坏档崩溃或写坏旧文件。
5. 旧 `artifacts/ue/orig-save/` 保留不动；脚本前后备份/恢复 `Saved/shanhai_career.json*`。

---

## 7. 结算页 & 相关 UI 增补

- **结算页**（State=Result）新增行：`城市 · 重庆`、`新发现 +N`（NewDiscoveries：本次 Visit/Landmark/Road/Stop 新发现数，需 GameMode 传）、`站点 3/3 · 中转 ×1`、`多站奖励 +¥X`、`每日奖励 +¥X · 连签 N 天`、`司机收入 +¥X`、`贷款利息 +¥X`；保留既有三星/货损/累计星/奖励明细。`FRunOutcome` 提供这些字段。
- **探索/城市名片页**（State=Explore）：3 张城市卡（到访/探索%环/四维进度条/完成单数/平均星/最佳星/mastery 徽章 铜/银/金/距下一级）；总览；`T`/`E` 切页 → 成就页（5 组、滚动）。
- **车库经营页**（State=GarageOps）：左=3 城车库卡（等级/升级/购入价/驻场司机/资产），中=卡车（4 款车卡：当前/已拥有/可购/载重·油耗·速度/价格 + 购买/切换），右=司机（6 名：已雇/待雇/技能/指派到城市或走廊/预计每次收入）+ 财务（信用分/额度/待还/利率/借款/还款）+ 公司（等级/品牌/声望）。
- **合同板/货运市场**（State=Market）：tabs `货运市场(16) / 每日挑战(3) / 特色合同(15)` + 城市/货类/排序筛选 + 6 行滚动窗口 + 右侧详情（站点列表 ①→③、货类参数、有效时限、报酬明细）+ 「接受运单」；顶部显示刷新倒计时（10 分钟）、每日倒计时、资金/等级/载重。
- 1440×900 设计空间；沿用 `ShanhaiUi::FLayout`；中文用现有 Noto/LXGW 字体；不溢出/不重叠。

---

## 8. 自检脚本（`ShanhaiAutoGameplay.cpp` + `ShanhaiAuto.cpp` 一行分派）

脚本前/后备份并恢复 `Saved/shanhai_career.json*`（脚本自身在 `BeginPlay` 存档加载前由外部备份；脚本结束停进程后由 harness 恢复；`artifacts/ue/orig-save/` 原档保留）。日志 `artifacts/ue/gc-*.log`，截图 `ue-gc-*.png`（1440×900）。

| 脚本 | 内容 | 断言（`[GC][market] …` / `RESULT: ALL PASS`） | 截图 |
|---|---|---|---|
| `market` | 全新 v4 档：生成 16 条；两次调用 byte 相同；换 refresh/日期 → 不同；每日 3 单同日固定/跨日不同；特色 15 张（站数 1–3、货类≥12、城市分布）；筛选 city/cargo/sort 正确；价格/等级/载重/时限范围；完成一单 → 只换 1 条、被完成 id 移除；回车库（≥120s）→ 全量刷新；市场页/每日 tab/特色 tab/筛选 截图 | 16 条唯一、city 分布各 ≥2、corridor 仅 Lv≥3、每日 3 条 + 奖励 +30–40%、`OnOfferCompleted` churn=1 其余 15 条 id 不变、`FullRefresh` 后 `MarketRefresh+1`、去重、确定性；日志 `[GC][market] DONE fails=0` + `RESULT: ALL PASS` | `ue-gc-market-01.png` 市场 tab、`02` 每日 tab、`03` 特色 tab、`04` 筛选（成都+冷链?）、`05` 每日完成状态/toast |
| `explore` | 调 `NotifyVisit`×3、`NotifyLandmark`×官方表(20)、`NotifyRoad`×1/城 + 2 走廊、`NotifyStop`×8/城、`ApplyRun` 若干 → 断言探索% 增长/100%、mastery 铜→银→金、成就 `three_cities`/`explore_100`/`landmark_all`/`daily_streak3`/`intact10` 等解锁、`Save` 后 `LoadOrMigrate` 读回一致；写旧 v3 档 → 加载不崩 + 归档为 `shanhai_career_legacy_v3.json` + 新档 v4；探索页/成就页截图 | `[GC][explore]` 断言 + `RESULT: ALL PASS` | `ue-gc-explore-01-citycards.png`、`02-achievements.png`、`03-city-mastery-gold.png`、`04-old-save-archived.png` |
| `career` | 收入/扣款：`BuyTruck(sh_mid)`、`SelectTruck`、`BuyOrUpgradeGarage(xian)`、`HireDriver`、`AssignDriver`、`Borrow`、`Repay`、`ApplyRun` 被动收入/利息、`EvaluateMeta` 成就；断言 Money 精确变化、载重门槛（`sh_light` 不能接 16t 单）、额度/利息公式、司机收入公式、三车/三库/司机5 成就；车库经营页截图（3 城切换/财务） | `[GC][career]` 断言 + `RESULT: ALL PASS` | `ue-gc-career-01-garageops.png`、`02-truck-market.png`、`03-finance.png`、`04-company.png` |
| `multistop` | 选一张 3 站特色单（`feat_cq_hyd_night`）实跑：start → 到 ① pickup E → ② transfer E → ③ dropoff E → 结算三星；再验证：跳站 E 无效、未到圈 E 无效、高速时 E 无效、部分货损跨站保持、2 站/1 站兼容；HUD 截图 | `[GC][multistop]` 断言 + `RESULT: ALL PASS` | `ue-gc-multistop-01-hud-stop1.png`、`02-hud-stop2.png`、`03-hud-stop3.png`、`04-result.png` |

> `multistop` 依赖 world-core 的停车圈/场景；在其 POI 接口就绪前，回退到「沿当前路线按站序比例 (0.05/0.5/0.95) 的 s 位置 + 半径 9m」并用真实 `E`/低速判定；世界场景可用后切换为 POI 世界坐标。`market`/`explore`/`career` 为纯数据 + UI 页，不依赖驾驶场景（`explore`/`career` 的 `ApplyRun` 走数据层直调，不驱动车辆）。

---

## 9. 验收清单（P1 数据层 → P6 全量）

- [ ] `ShanhaiMarket.*` / `ShanhaiExplore.*` / `ShanhaiCareer.*` v4 编译通过；`market`/`explore`/`career` 脚本实跑 `RESULT: ALL PASS`、0 Fatal/Assertion/Ensure/Save failed。
- [ ] 16 条动态单可复现、去重、按城市/货类/价格/等级分布；完成/回车库/10 分钟/新的一天刷新规则；每日 3 单 seed 固定、连签、全清奖励。
- [ ] 特色合同 15 张，均有 1–3 站 `Stops[]` + POI；12 货类全部可用。
- [ ] v4 存档写出/读回逐字段一致；旧 v3 档被归档且不崩（`legacy_archive` 日志）；损坏档走 `.corrupt`/`.bak` 恢复。
- [ ] 经营：4 车/3 库/6 司机/贷款/信用/声望 公式与断言；10–20 单可雇第一人/买第一辆车（脚本模拟 12 单验证现金 ≥ 首车/首司机门槛）。
- [ ] 探索：3 城探索度四维公式、mastery 铜/银/金 阈值、23 成就全部可触发（脚本逐项断言可达）。
- [ ] `multistop`：3 站实跑、顺序/到圈/低速、跨站货损/时限累计、最后一站结算三星；1 站/2 站兼容。
- [ ] UI：市场/每日/特色、多停靠 HUD、结算、探索/名片、成就、车库经营 1440×900 不溢出；截图 `docs/screenshots/140-gc-*.png` 起。
- [ ] `world`/`chongqing`/`xian`/`chengdu`/`corridor` 等 world-core 脚本不受影响；`ladder`/`cargo`/`lines` 等旧块仍在（legacy 数据回归可跑）。
- [ ] 文档：本文档、README M4 玩法章、ROADMAP §6/§7（lead 汇总）。

---

## 10. 与 world-core 的接口约定（已在消息中确认）

- 状态成员：`AShanhaiGameMode::Career`（`FShanhaiCareer`）；无全局单例。
- world-core 在进入城市/到达地标/首次走某路段/到停靠点时调用（传 `Career` 引用，然后 `SaveCareer`）：
  `ShanhaiCareer::NotifyVisit(Career, CityId, &NewAch)`、`NotifyLandmark(Career, Slug, &NewAch)`、`NotifyRoad(Career, CityId, RoadId, &NewAch)`、`NotifyStop(Career, CityId, PoiId, &NewAch)`；返回 true = 新发现；`*NewAch` 可 toast。
- 我提供：`ShanhaiMarket::ResolveContract(C, Id)`（动态/每日/特色/并查 legacy）供 `StartContract`/HUD/ApplyRun 用；`ShanhaiMarket::MarketOffers(C)`、`DailyOffers`、`FeaturedContracts`、`FilterOffers`、`OnOfferCompleted`、`FullRefresh`、`EnsureFresh`、`OnEnterGarage`、`TodayKey`、`SetDateOverride`。
- world-core 需要给 `StartContract` 的：合同停靠点 → 世界停靠圈（POI 位置/半径）与场景路由（`CityId`/`FromCity`/`ToCity`）。
- `ShanhaiAuto.cpp` 分派：一行 `if (AutoScript == EAutoScript::Test && ShanhaiGameplayAuto::IsScript(AutoName)) { UpdateAutoGameplay(Dt); return; }`（实现在新文件 `ShanhaiAutoGameplay.cpp`）；`GameMode.cpp` 的 AutoName 白名单加 `market|multistop|explore|career`。
- 代码所有权：`ShanhaiWorld*`/recipes/`ShanhaiTruck.cpp`/`ShanhaiCity.cpp`/世界切换/主菜单/城市选择 = world-core；`ShanhaiCareer.*`（v4）/`ShanhaiMarket.*`/`ShanhaiExplore.*`/合同板·市场·每日·多停靠 HUD·结算·探索·成就·车库经营 pages/`ShanhaiAutoGameplay.cpp` = gameplay-core。共享文件小步编辑、先读最新。

---

## 11. 数值校验样例（脚本断言口径）

- 新档：`Money=17156, Level=1, XP=0, OwnedTrucks={sh_light}, CurrentTruck=sh_light, GaragesV4={chongqing|1}, CreditScore=600, Reputation=0`。
- 新档 `market`：16 条；城市分布 `chongqing>=4, xian>=3, chengdu>=3, corridor>=1`（corridor 需 Lv≥3，新档 Lv1 → corridor=0 且其它三城 ≥4）；价格 1500–3500（城市）、不限；站数 1/2/3 都有；`MinLevel<=4`（Lv1 新档）。
- 新档 `career` 模拟 12 单（干净 3★，城市/走廊混合）→ `Money` 约 ¥45,000–55,000 → 可 `BuyTruck(sh_mid)` ¥26,000 或 `HireDriver(drv_zhou)` ¥6,000（断言 `MoneyAfterHire == MoneyBeforeHire - 6000`）。
- `feat_cq_hyd_night` 3 站：`Base 2900 + Clean 720(全额) + StopBonus round(2900*0.03*(1+3+1)=435) + SpecialBonus 230（= round(2900*0.08)） + TimeBonus 520（若按时）`（干净单另有 Eco 120 / Streak 40）→ 断言各项按公式；`ApplyRun` 计算演示见 `[GC][multistop]` 日志。
- 贷款：`CreditLimit(新档) = 6000 + 3000*1 + 2000*1 + 0 = 11000`；`Borrow(5000)` → `Money+5000, LoanBalance=5000, CreditScore=595, Available=6000`；结算 1 次 `Interest=round(5000*0.02)=100 → LoanBalance=5100`；`Repay(3000)` → `Money-3000, LoanBalance=2100, CreditScore += 4+6=10 → 605`。
- 司机：`drv_zhou` Skill2 指派 `chongqing`（车库 Lv1）→ 每次 `DriverIncome=280`；升 Lv2 → `280*1.2=336`；指派走廊 → `280*1.15=322`。

---

## 12. 变更记录

- **2026-12-22 04:30 · XL-A 三城 POI 对齐（Chengdu 32 停靠 / Chongqing 35 停靠 / Xi'an 31 城停靠）**：`CityPoiOrder(City)` 与 `CityPoiS(City)` 改为按 `ShanhaiCityRecipe_*.inl` 的真实停靠点 S 升序全量表；`PoiTable()` 补齐三城新 `cd_*`(22) / `cq_*`(26) / `xa_*`(24) 名称（旧 id 全保留）。所有动态/每日/特色合同 `Stops` 一律按 S 升序 = 取货 →（中转）→ 卸货；走廊单方向跟随 recipe（成渝 G85：成都→重庆；渝陕 G65：重庆→西安）。featured 距离/限时按新 S 重算（见 §1.3 表）。动态城单的限时不再用展示用的 `DistanceKm`，改用真实 POI 跨度 `SpanM`：`round(SpanM/12.5*1.55 + 25 + rand(0,14) s)`（重庆/西安街区 0.2–23 km；成都 26.9 km）；走廊仍用声明 km（18.5–21.9 km）。特色单中只有 `corridor` 城市单 `bLongHaul=true`（成渝冷链、渝陕兵马俑/文物线）；城市内单不再因 km 长而算长途。验证：`multistop4`（重庆 XL-A，3 站 S=3780/6760/18100）+ `market4` ALL PASS。
- **2026-12-22 02:50 · P1 实跑修正**：市场城市袋（保证每批 16 条的城市分布：Lv1–2 6/5/5，Lv3+ 5/4/4/3）；限时公式单位修正（km→m；5 km 城单 ≈11 分钟、20 km 走廊 ≈39 分钟）；每日单额外奖励仅当日首次完成发放（重跑不再重复发 bonus）；倒计时显示 `H:MM:SS`。
- **2026-12-22 02:10 · 用户新指令「只做卡车，删掉船/运河」**：Career 数据层移除 `canal_tea` 合同、`RouteCanal` 路线组、`corridor` 以外无运河路线、`canal_clean` 成就；`ApplyRun` 的 `bCanal` 参数保留仅为旧调用点兼容（内部忽略，全部按卡车单结算）；`LegacyContracts()` = 23 单（6/6/6/5）；成就 23（旧 11 + 新 12）。GameMode/UI/Auto 里遗留的船/运河场景与文案由 world-core/lead 的「去船」清理一并删除，本文件的新页面/脚本不带任何运河文案。
- **P1 数据层落地**：`ShanhaiCareer.*` v4（存档/经营/Notify*/23 成就）+ `ShanhaiMarket.*` + `ShanhaiExplore.*` + 本设计文档；`market`/`explore`/`career`/`multistop` 自检与 UI 接线见 `docs/GAMEPLAY_M4_ACCEPTANCE.md`（实跑结果另附）。

---

## 13. 自检脚本与最终实跑（2026-12-22 04:15 HKT，三城 XL-A 源码 + truck-only 清理后）

运行方式（同一份 `ShanhaiEditor` 二进制，`-game -windowed -ResX=1440 -ResY=900`）：

| 脚本 | 日志 | 结果 | 覆盖 |
|---|---|---|---|
| `market` | `artifacts/ue/gc-market5.log` | `DONE fails=0` / `RESULT: ALL PASS` | 16 条动态市场（唯一/去重/1-2-3 站/城市袋/确定性/刷新/换单/筛选排序/仅可接）、3 条每日（35/30/40% 奖励、连签、全清、重跑不发额外奖）、15 张特色单、12 货类可达、Lv5 走廊与高值、v4 存取回读 |
| `explore` | `artifacts/ue/gc-explore3.log` | `DONE fails=0` / `RESULT: ALL PASS` | 3 城 20 官方地标、到访/道路/地标/停靠点通知幂等、探索度 60%→100%、mastery 铜/银/金、23 成就（含 three_cities / landmark_all / explore_100 / daily_streak3 / intact10 / three_star_master / night_owl / clean_chain）、走廊 run 记两端城市、v4 存取、旧 v3 档归档不迁移→全新 v4 |
| `career` | `artifacts/ue/gc-career3.log` | `DONE fails=0` / `RESULT: ALL PASS` | v4 经营默认值、4 车 3 库 6 司机、等级/载重门槛、12 单首车首司机可负担、买车/车库购买升级/司机雇佣指派与被动收入、车队/车库/司机成就、贷款额度/利率/借还/利息/信用分、声望与等级称号、v4 存取 |
| `multistop` | `artifacts/ue/gc-multistop5.log` | `DONE fails=0` / `RESULT: ALL PASS` | 重庆 XL-A 3 站特色单（S=3780→6760→18100，取→转→卸）：HUD 到站/未到圈/超速/跳站拒绝、逐站 E 推进、跨站货损保持、最后一站结算 3★=4965（基础 2900+洁净 720+时效 520+节能 120+连洁 40+多站 435+招牌 230）；2 站损坏单 2★；1 站动态单（成都 XL-A，S=1303.2，3★）；车队 run 记录 |

- 引擎侧：四脚本逻辑均 `exit 0`，`Fatal/Assertion failed/Ensure condition/Save failed` 均为 0；`multistop` 曾在 03:02 触发 `HierarchicalInstancedStaticMesh.cpp:2600 InstanceReorderTable` 断言，world-core 修多 zone 组件重名 + 同步 ISM（`4bf9f01`）后不再复现。
- 截图（1440×900，已归档 `docs/screenshots/140..149-*.png`）：140 freight-market-16-offers、141 market-daily-challenge、142 market-featured-contracts、143 multistop-stop1-done、144 multistop-stop3-ready、145 multistop-result、146 explore-city-cards-mastery、147 explore-achievements-23、148 garage-ops-trucks-garages、149 garage-finance-loans；原始文件 `artifacts/ue/ue-gc-{market,explore,career,multistop}-*.png`。
- 存档：`Saved/shanhai_career.json` 为 v4（`version:4`）；旧 v1/v2/v3 只读归档为 `Saved/shanhai_career_legacy_v{N}.json` 后返回全新 v4（版本号、默认 17156、Lv1、0 成就、探索 0），`Report.bMigratedLegacy=true`；v4 `.bak` 可恢复；损坏档 → `.corrupt`。
- 已知遗留（非阻塞）：① 西安 XL-A 31 城停靠 + 重庆 35 + 成都 32 已对齐；如 city agents 再改 recipe 停靠表，只需同步 `ShanhaiMarket.cpp` 的 `CityPoiOrder/CityPoiS/PoiTable` 三张表 + featured 单的停靠/距离/限时；② 多站进行中左上角卡片仍显示旧 `DropStopId` 的“剩余 km”（HUD 多站条独立显示下一站，不影响判定），可在 `RefreshUi` 里按 `MultiStopS[MultiStopNext]` 改剩余；③ 接单 toast 与多站 HUD 条同一时刻在顶部中心重叠约 2 秒（瞬态）；④ 重庆/西安 XL-A 路网下 featured 单的 `DistanceKm` 已重算，动态单展示 km 仍为随机值（限时按真实 Span 计算）。
