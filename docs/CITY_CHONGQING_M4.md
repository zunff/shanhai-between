# CITY_CHONGQING_M4 — 重庆 XL-A 城市配方设计

> 文件：`unreal/Source/Shanhai/ShanhaiCityRecipe_Chongqing.inl`（唯一改动的源码；本文件为设计/接口记录）
> 状态：**XL-A 配方已落盘**（23.27 km / 8 街区 / 35 停靠点 / 6 地标），实跑断言与校准见 §7。

## 1. 总览

| 项 | 值 |
|---|---|
| 城市 id / 干道 id | `chongqing` / `cq_jiefangbei_ave`（保留） |
| 干道 | 1 条连续样条，**23,269.5 m**，**244 控制点**；起点 `(0,60)`（枢纽旁），**末点精确 `(22,1780)`**（与 `ShanhaiCorridors.inl` 的渝陕/成渝 portal 共用；`bExitDirection=true`，hub→portal） |
| 实测曲率 | 最小曲率半径 **70.9 m**（含与走廊拼接 look-ahead 后仍 70.9 m；要求 ≥60 m）；非相邻路段（S 差 >600 m）最小间距 **197 m**，无自交 |
| 街区 | **8** 个（S 连续覆盖 `[0, 23269.5]`）：2.44–3.61 km/区 |
| 地标 | **6/6**（`cq_jiefangbei` / `cq_hongyadong` / `cq_chaotianmen`(=`cq_raffles`) / `cq_libazi`(=`cq_liziba`) / `cq_suodao`(=`cq_cablecar_bridge`) / `cq_panlong`(=`cq_panlong_interchange`)） |
| 停靠点 | **35**（9 个旧 id 原位保留 + 26 个新 `cq_*` id；全部右侧 Lat 11.5–12.2 m） |
| 路口 Crossings | 16 |
| 河带 Rivers | 2 段（左侧 Lat −62 / 宽 100 m） |
| 老街扫描带 ThemeBands | 3 条（洪崖洞右侧 600 m；磁器口两侧各 700 m） |
| 种子 / 天气 / 招牌 | `Seed=20261222` / `DefaultWeather=0`（黄昏）/ `SignSet=0` |
| 机制 | `山城坡道`、`两江夜景急送`、`火锅生鲜冷链`（保留 3 机制名） |

### 1.1 干道形态（"四段大回环"）

1. **解放碑 CBD → 嘉陵江 → 朝天门**（S 0–8.55 km，D1–D3）：从枢纽 `(0,60)` 向北，3 段 S 弯后接一个 **125° 右转大弧（R=680）** 越过北端；再沿东侧下行（R 520–700）+ 底部大回环（R 500–650）绕回西侧、回到 `(9,-793)`。朝天门/来福士放在底部回环外侧（Lat +63）。
2. **李子坝山道**（S 8.55–11.04 km，D4）：**7 个交替发卡弯（R=120–200，转向 62–66°）**，整体向西推进 2.5 km，穿行于 `(-158,-697)…(-2200,-500)`。
3. **磁器口古镇**（S 11.04–13.57 km，D5）：7 段 S 弯（R=200–250）把方向从西拧向北，老街带在 S 11.55–12.25 km 两侧；随后 **南滨路**（D6）：1.1 km 沿江直道北行 → **180° 顺时针发卡回环（R=450，直径 900 m）** → 1.1 km 沿江回路南下；河带（Lat −62）始终在左侧（回环内侧）。
4. **观音桥 → 盘龙·黄桷湾立交**（D7–D8）：观音桥一个 **180° 左转 U 形回环（R=400）** + 两个 R=280–320 的 S 弯；出城段做 **4 个 180° 发卡匝道回环（R=105，沿 y 1118↔1960 叠 4 层）**，再接 45° 出城尾段，以 R=394 左弧顺入 portal `(22,1780)`（与渝陕高速拼接，衔接处最小 R 70.9 m）。

> 控制点数：244（高于 110–140 建议值）。原因：7 个 R120–200 山道弯各需 4–6 个控制点、4 个 R105 发卡回环各需 12 个控制点才能让 Catmull-Rom 实际曲率半径 ≥60 m。若压到 110–140 点，则 minR 会掉到 40–60 m 或失去"多弯/立交"特征。路线长度可由 `ShanhaiWorld::RoadLength` 与日志 `[World][Assert] roadKm` 复核。

## 2. 街区（Districts）

`MkDistrictT(Id, Name, S0, S1, Accent, Blurb, Theme, BuildDensity, Setback, MinH, MaxH, Skyline, LotGap, Ped, Veh)`

| # | id | 名称 | S 区间 (m) | 长度 | 主题 | D | Setback | H 范围 | Skyline | LotGap | 说明 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `cq_jfb` | 解放碑 · 渝中半岛 | 0 – 3000 | 3.00 km | modern | 0.22 | 14.2 | 15–40 | 0.90 | 18 | 摩天楼 CBD + 解放碑步行广场 |
| 2 | `cq_hyd` | 洪崖洞 · 嘉陵江 | 3000 – 5430 | 2.43 km | dense | 0.14 | 14.0 | 12–30 | 0.75 | 8 | 嘉陵江左河带；右侧 600 m 扫描老街 |
| 3 | `cq_ctm` | 朝天门 · 来福士 | 5430 – 8550 | 3.12 km | modern | 0.19 | 14.2 | 16–42 | 0.85 | 20 | 两江交汇；来福士帆塔 |
| 4 | `cq_lizi` | 李子坝 · 山道 | 8550 – 11040 | 2.49 km | dense | 0.18 | 14.0 | 12–28 | 0.70 | 18 | 7 连发卡弯山路 |
| 5 | `cq_cqk` | 磁器口古镇 | 11040 – 13570 | 2.53 km | dense（+old 带） | 0.11 | 14.0 | 9–24 | 0.55 | 10 | 两侧 700 m 扫描老街；其余稀疏低层 |
| 6 | `cq_nbl` | 南滨路 · 长江 | 13570 – 17190 | 3.62 km | dense | 0.22 | 14.2 | 14–36 | 0.75 | 18 | 长江左河带 + 发卡回环；索道/大桥 |
| 7 | `cq_jb` | 江北 · 观音桥 | 17190 – 19890 | 2.70 km | modern | 0.20 | 14.2 | 15–40 | 0.85 | 20 | 观音桥商圈/九街；U 形回环 |
| 8 | `cq_pl` | 盘龙 · 黄桷湾立交 | 19890 – 23269.5 | 3.38 km | dense | 0.15 | 14.0 | 12–30 | 0.75 | 22 | 4 层发卡匝道 + 出城尾段；盘龙立交地标 |

- 密度标定原则：`buildings` 断言只统计街面楼（mint）+ 扫描老街楼（scanned），不含天际线塔楼。目标 total≈350–390；`LotGap` 同时作用于 mint 与 old 带（D2/D5 的 LotGap 8/10 让扫描老街连排，其余区大 LotGap 控制总楼数）。
- 塔楼预算 = `clamp(round(15 × Skyline × Len/1000), 0, 30)`/区（实际受可放塔楼的 mint 地块数 × TowerChance 限制）。8 区塔楼合计约 180–210 座，同屏活跃 ≤2 区（≤60 座塔楼）。

## 3. 地标（6/6；GLB 落位）

`MkLm(Slug, Name, Folder="chongqing", S, Lat, Yaw, Gap, Scale=1, Z=0)`
放置规则：`Lat>0` 模型正面朝道路、原点在 `Lat`；正面（离路中心）≈ |Lat| − 深度/2。所有地标正面都在 |Lat|≈17 m（人行道外 3.5 m），`Gap` = 沿街半宽 + 6–8 m 让位（该侧街区/老街/塔楼自动跳过）。

| slug（GLB 别名） | 名称 | GLB bbox W×D×H (m) | S (m) | Lat | Gap | 侧 / 位置 | 说明 |
|---|---|---|---|---|---|---|---|
| `cq_jiefangbei` | 解放碑 | 98 × 77 × 78.3 | 2350 | +56 | 56 | 右侧（北端大弧外侧） | 正面 17 m；广场占 S 2294–2406 右侧 |
| `cq_hongyadong` | 洪崖洞 | 60.2 × 28.4 × 38.6 | 3900 | −31 | 36 | 左侧河岸（路与嘉陵江之间） | 正面 17 m，背至 Lat −45，距水岸堤 −54 留 9 m；右侧为扫描老街 |
| `cq_chaotianmen`（`cq_raffles`） | 来福士 · 朝天门 | 112 × 92.1 × 222.9 | 6900 | +63 | 64 | 右侧（底部回环外侧） | 正面 17 m；占 S 6836–6964 右侧 |
| `cq_libazi`（`cq_liziba`） | 李子坝轻轨穿楼 | 74 × 37.6 × 29.3 | 9700 | +36 | 43 | 右侧（山道中段） | 正面 17 m；占 S 9657–9743 右侧 |
| `cq_suodao`（`cq_cablecar_bridge`） | 长江索道 · 东水门大桥 | 188.2 × 26.5 × 57.6 | 14100 | −30 | 102 | 左侧河岸（南滨路沿江直道） | 正面 17 m，背至 Lat −43.25；河岸堤 −54 留 10.7 m；占 S 13998–14202 左侧 |
| `cq_panlong`（`cq_panlong_interchange`） | 盘龙 · 黄桷湾立交 | 182.2 × 176 × 32.8 | 22000 | −105 | 99 | 左侧（出城发卡下层外侧空地） | 正面 17 m，向 Lat −194 展开；占 S 21901–22099 左侧 |

> 模型别名解析：`ShanhaiWorld.cpp::LandmarkAliases()`（`cq_raffles→cq_chaotianmen`、`cq_liziba→cq_libazi`、`cq_cablecar_bridge→cq_suodao`、`cq_panlong_interchange→cq_panlong`）。地标与 6 个停靠点配对（下方）。

**发现半径（DiscoverRadius）**：`ShanhaiWorldGen.cpp` 的 2D 地标发现判定是「车 ↔ 地标放置原点（`Lat`）」距离 < `L.DiscoverRadius`（`MkLm` 不传该参数，结构体默认 60 m）。由于大模型原点被深度推到 |Lat| 31–105 m（来福士深 92 m、盘龙立交深 176 m），默认 60 m 对 `cq_chaotianmen`(63) 与 `cq_panlong`(105) 永远触发不了。故 inl 在 `C.Landmarks` 之后统一设置：

```cpp
for (FShanhaiLandmarkDef& L : C.Landmarks) { L.DiscoverRadius = FMath::Max(60.f, FMath::Abs(L.Lat) + 34.f); }
```

→ 实际半径：解放碑 90 / 洪崖洞 65 / 来福士 97 / 李子坝 70 / 索道 64 / 盘龙 139 m；车沿路经过时到原点最近距离 ≈ |Lat|−1.85，均在半径内（盘龙最远 103 m < 139）→ 6/6 可发现。前缘（正面）始终在 |Lat|−深/2≈17 m，即人行道外 3.5 m。

## 4. 停靠点（35 个，全部右侧 Lat 11.5–12.2）

> `MkStop(Id, Name, Type, S, Lat, District, LandmarkSlug="", Radius=18)`。
> **旧 id 9 个全部保留**：`cq_warehouse`(depot, S46, Drop/Start/Hub)、`cq_jiefangbei`(2250)、`cq_ciqikou`(11700)、`cq_hongyadong`(3780)、`cq_libazi`(9600)、`cq_chaotianmen`(6760)、`cq_guanyinqiao`(18100)、`cq_ranch`(13750)、`cq_nanbinlu`(14450, **DropStopId**)。
> **新增 26 个 `cq_*` id**（合同/特色单/探索可直接用；已同步 gameplay-core / lead）：

| # | Id | 名称 | Type | S | 街区 | 关联地标 |
|---|---|---|---|---|---|---|
| 1 | `cq_warehouse` *(旧)* | 山城中心仓 | depot | 46 | cq_jfb | — |
| 2 | `cq_jiaochangkou` *(新)* | 较场口 | delivery | 760 | cq_jfb | — |
| 3 | `cq_linjiangmen` *(新)* | 临江门 | pickup | 1300 | cq_jfb | — |
| 4 | `cq_baixiangjie` *(新)* | 白象街 | delivery | 1900 | cq_jfb | — |
| 5 | `cq_jiefangbei` *(旧)* | 解放碑步行街 | delivery | 2250 | cq_jfb | cq_jiefangbei |
| 6 | `cq_hongyadong` *(旧)* | 洪崖洞 | pickup | 3780 | cq_hyd | cq_hongyadong |
| 7 | `cq_jiabinlu` *(新)* | 嘉滨路 | pickup | 4300 | cq_hyd | — |
| 8 | `cq_daxigou` *(新)* | 大溪沟 | delivery | 4800 | cq_hyd | — |
| 9 | `cq_huanghuayuan` *(新)* | 黄花园 | delivery | 5100 | cq_hyd | — |
| 10 | `cq_chaotianmen` *(旧)* | 朝天门 · 来福士 | delivery | 6760 | cq_ctm | cq_chaotianmen |
| 11 | `cq_chaotianmen_dock` *(新)* | 朝天门码头 | pickup | 7120 | cq_ctm | — |
| 12 | `cq_dongshuimen` *(新)* | 东水门 | delivery | 7500 | cq_ctm | — |
| 13 | `cq_tanziqiao` *(新)* | 弹子石 | pickup | 7900 | cq_ctm | — |
| 14 | `cq_eling` *(新)* | 鹅岭 | pickup | 8850 | cq_lizi | — |
| 15 | `cq_libazi` *(旧)* | 李子坝 | delivery | 9600 | cq_lizi | cq_libazi |
| 16 | `cq_lianglukou` *(新)* | 两路口 | delivery | 10400 | cq_lizi | — |
| 17 | `cq_caiyuanba` *(新)* | 菜园坝 | pickup | 10850 | cq_lizi | — |
| 18 | `cq_ciqikou` *(旧)* | 磁器口古镇 | pickup | 11700 | cq_cqk | — |
| 19 | `cq_cqk_chenmabu` *(新)* | 磁器口陈麻花 | delivery | 12150 | cq_cqk | — |
| 20 | `cq_cqk_tea` *(新)* | 磁器口茶馆 | pickup | 12600 | cq_cqk | — |
| 21 | `cq_shapingba` *(新)* | 沙坪坝 | delivery | 13100 | cq_cqk | — |
| 22 | `cq_ranch` *(旧)* | 火锅生鲜仓 | pickup | 13750 | cq_nbl | — |
| 23 | `cq_longmenhao` *(新)* | 龙门浩 | delivery | 13950 | cq_nbl | — |
| 24 | `cq_suodao` *(新)* | 长江索道 · 东水门大桥 | delivery | 14260 | cq_nbl | cq_suodao |
| 25 | `cq_nanbinlu` *(旧)* | 南滨路 | delivery | 14450 | cq_nbl | — |
| 26 | `cq_nanshan` *(新)* | 南山观景台 | pickup | 15150 | cq_nbl | — |
| 27 | `cq_haitang` *(新)* | 海棠烟雨 | pickup | 16550 | cq_nbl | — |
| 28 | `cq_guanyinqiao` *(旧)* | 观音桥商圈 | pickup | 18100 | cq_jb | — |
| 29 | `cq_jiujie` *(新)* | 九街 | delivery | 18600 | cq_jb | — |
| 30 | `cq_huaxinjie` *(新)* | 华新街 | pickup | 19000 | cq_jb | — |
| 31 | `cq_wulidian` *(新)* | 五里店 | delivery | 19420 | cq_jb | — |
| 32 | `cq_yubei` *(新)* | 渝北空港 | pickup | 20150 | cq_pl | — |
| 33 | `cq_huangjuewan` *(新)* | 黄桷湾 | delivery | 20750 | cq_pl | — |
| 34 | `cq_panlong` *(新)* | 盘龙立交 | delivery | 21950 | cq_pl | cq_panlong |
| 35 | `cq_cuntan` *(新)* | 寸滩 | pickup | 22500 | cq_pl | — |

- 新 id 一览（26）：`cq_jiaochangkou` `cq_linjiangmen` `cq_baixiangjie` `cq_jiabinlu` `cq_daxigou` `cq_huanghuayuan` `cq_chaotianmen_dock` `cq_dongshuimen` `cq_tanziqiao` `cq_eling` `cq_lianglukou` `cq_caiyuanba` `cq_cqk_chenmabu` `cq_cqk_tea` `cq_shapingba` `cq_longmenhao` `cq_suodao` `cq_nanshan` `cq_haitang` `cq_jiujie` `cq_huaxinjie` `cq_wulidian` `cq_yubei` `cq_huangjuewan` `cq_panlong` `cq_cuntan`。
- 类型：depot 1、pickup 11、delivery 23。所有停靠点 S 间距 ≥ 90 m，且与 16 个 Crossings 保持 ≥ 50 m。

## 5. 河带 / 路口 / 老街带

- **Rivers**（`C.Rivers`，Lat<0 = 左侧；生成器在河带 S 区间内跳过左侧街面地块与塔楼，只保留地标/河堤/水面）：
  - `MkRiver(3050, 8550, -62, 100)`：嘉陵江（D2 洪崖洞—D3 朝天门）；水面 Lat −162…−54；洪崖洞/来福士在其右侧或堤上。
  - `MkRiver(13560, 17190, -62, 100)`：长江（D6 南滨路直道 + 发卡回环 + 回程）；水面 Lat −162…−54；索道/东水门大桥位于左岸 Lat −17…−43。
  - 旧兼容字段 `C.RiverS0/S1/RiverLat/RiverWidth` 不再使用（`Rivers` 非空时优先）。
- **Crossings（16）**：`520, 1020, 1620, 3150, 4650, 5600, 7350, 9000, 10000, 11350, 12850, 14650, 15850, 18750, 20050, 22400`。均避开地标 `S±Gap`、老街带、停靠点（≥50 m）、枢纽 (8–92) 与立交发卡密集处。
- **ThemeBands**：
  - `(+1, 3450–4050, "old")`：洪崖洞右侧老街（600 m，LotGap 8 → 约 39 栋扫描房）。
  - `(+1, 11550–12250, "old")`、`(-1, 11550–12250, "old")`：磁器口古镇两侧老街（各 700 m，LotGap 10 → 约 81 栋扫描房）。
  - 老街带内生成器用 `S1_OldPlasterHouse/S2_OldShopfront/S3_NarrowTownhouse` 连排 + 木招牌/暖窗/竖招/暖光；不放塔楼。

## 6. 主题 / 玩法映射（3 机制）

- **山城坡道**：D4 李子坝 7 连发卡弯（R120–200）+ D6 南滨路 180° 回环（R450）+ D7 观音桥 U 形回环（R400）+ D8 盘龙/黄桷湾 4 层发卡匝道（R105）；Landmark `cq_libazi`（轻轨穿楼）、`cq_panlong`（立交）落位对应路段。
- **两江夜景急送**：D2/D3 嘉陵江、D6 长江两段河带 + 洪崖洞吊脚楼老街（左岸）+ 来福士 223 m 帆塔 + 南滨路夜景长直道 + 索道/东水门大桥（188 m 桥段）——夜间/黄昏（DefaultWeather=0）灯光与江景带。
- **火锅生鲜冷链**：`cq_warehouse` 中心仓（S46）→ `cq_ranch` 火锅生鲜仓（S13750，南滨路起点）→ 磁器口（`cq_ciqikou`/`cq_cqk_chenmabu`/`cq_cqk_tea`）与解放碑/观音桥商圈多停靠；`LocalCargo`：火锅生鲜 / 重庆小面 / 涪陵榨菜 / 夜宵鲜配 / 家电百货 / 磁器口陈麻花。
- 文案：`Tagline` "8D 立体山城 · 两江夜景"；`HeroLine`；`PlayKm` "约 23.3 km · 8 街区 · 6 地标 · 35 停靠点"；`Blurb` 见 inl。
- 3 个独有机制名保留：`山城坡道`、`两江夜景急送`、`火锅生鲜冷链`（gameplay-core 的合同/特色单可按名匹配）。

## 7. 验证记录

### 7.1 实跑 #1（2026-12-22 03:45–03:47；二进制 = `173483a` + world-core `bf0ffce` 字面量修正）

- 构建：`Build.bat ShanhaiEditor Win64 Development -Project='C:\code\driver\unreal\Shanhai.uproject' -WaitMutex -FromMsBuild` → `Result: Succeeded`。
- 运行：`UnrealEditor.exe "…\Shanhai.uproject" -game -windowed -ResX=1440 -ResY=900 -nosplash -log -abslog=artifacts\ue\cc-chongqing.log -ShanhaiScript=chongqing -DisableAllScreenMessages`；日志 `artifacts/ue/cc-chongqing.log`；0 Fatal / Assertion / Ensure / Save failed（仅旧 `EnhancedInput` 启动期 2 条 Null player input Error 噪声）。
- **断言整行**：

```
[World][Assert] city=chongqing roadKm=23.27 districts=8 buildings=377 scanned=127 towers=208 landmarks=6 (GLB placed=3 missing=3, need 6) stops=35/35 people=3285 vehicles=905 lights=275 zonesBuilt=8 maxBuildMs=721 | targets: road>=20km districts>=6 buildings 250-400 landmarks>=6 stops 25-40 => PENDING
[World][Assert] city=chongqing gaps: road=ok districts=ok buildings=ok landmarks=TODO stops=ok
```

> 本次 `PENDING` 仅因 `cq_libazi` / `cq_suodao` / `cq_panlong` 三个 GLB 尚未导入（world-core 正在导入；日志 `[World][Landmark] missing GLB for … — skipped` 3 条）。其余 4 项目标全 ok：road 23.27≥20、districts 8≥6、buildings 377∈[250,400]、stops 35∈[25,40]、3 个已导地标全部落位（`placed=3`，0 缺失）。

- 每区块 `[World][Build]` 统计（buildings / scanned / towers / stops / lights / BUILD ms）：

| 区 | buildings | scanned | towers | stops | lights | BUILD ms |
|---|---|---|---|---|---|---|
| cq_jfb | 43 | 0 | 30 | 5 | 37 | 314 |
| cq_hyd | 65 | 42 | 22 | 4 | 34 | 397 |
| cq_ctm | 21 | 0 | 25 | 4 | 34 | 275 |
| cq_lizi | 35 | 0 | 26 | 4 | 34 | 239 |
| cq_cqk | 101 | 85 | 15 | 4 | 34 | 274 |
| cq_nbl | 38 | 0 | 30 | 6 | 34 | **721**（异常高；其余 239–397；疑当时并行进程/GC 干扰，待复跑） |
| cq_jb | 41 | 0 | 30 | 4 | 34 | 291 |
| cq_pl | 33 | 0 | 30 | 4 | 34 | 333 |
| 合计 | **377** | **127** | **208** | **35** | 275 | max 721 |

- 地标落位日志：
  - `cq_jiefangbei` group=landmark/chongqing/cq_jiefangbei pos=(905.5, 1822.6) yaw=-201.5
  - `cq_hongyadong` group=landmark/chongqing/cq_hongyadong pos=(2188.0, 1002.1) yaw=-49.9
  - `cq_chaotianmen` group=landmark/chongqing/cq_raffles pos=(1328.3, -1551.4) yaw=19.4
  - `cq_libazi` / `cq_suodao` / `cq_panlong`：missing GLB（待导）。
- 截图（1440×900，`artifacts/ue/`；数据驱动机位：每区入口 + 已导入地标 `S−12`，共 11 张）：
  `ue-wc-chongqing-01-cq_jfb.png`、`-02-cq_jiefangbei.png`、`-03-cq_hyd.png`、`-04-cq_hongyadong.png`、`-05-cq_ctm.png`、`-06-cq_chaotianmen.png`、`-07-cq_lizi.png`、`-08-cq_cqk.png`、`-09-cq_nbl.png`、`-10-cq_jb.png`、`-11-cq_pl.png`。
- 人工自检：解放碑广场铺地/树在右侧人行道外、未压车道；来福士玻璃塔基座在右人行道外 3.5 m、未压路；洪崖洞贴左岸、吊脚楼+红灯笼可见（12 m 机位在其起端，先见端墙/崖壁）；磁器口右侧扫描老街+招牌正常；李子坝弯道/高楼正常；朝天门段左侧可见嘉陵江水面与对岸天际线。
- 已知/非本 inl 引入：① 多数镜头左侧（Lat<0）大片米白色“平面/墙”状渲染（成都 `ue-wc-chengdu-03-cd_chunxi.png` 同样出现；李子坝/磁器口左侧为正常棕色草地）→ 共享生成器/材质现象，报 world-core/lead；② `cq_nbl` 首次构建 721 ms 偏高（其余 239–397 ms），待复跑确认；③ `cq_libazi/cq_suodao/cq_panlong` 待导入后复跑（预期 14 机位、`placed=6 missing=0`）。

### 7.2 静态校验（Python 复刻 `FShanhaiRoute` 采样，见 `artifacts/cc_plan.py` / `cc_route.json`）

- total 23,269.5 m；minR 70.9 m；junction look-ahead（拼 `(24,1860),(30,1960)`）minR 70.9 m；self-clearance(>600 m S 差) 197.1 m；244 控制点。

### 7.3 文首 `.f` 字面量说明

- MSVC 不接受 `46f` / `22f` 这类整数值无小数点字面量（C3688/C2664）；inl 里所有浮点常量必须写成 `46.f` / `12.2f` 形式。`173483a` 中 36 处已由 world-core `bf0ffce` 机械修正（只加小数点，数值不变）。
