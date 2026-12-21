# CITY_CHONGQING_M4 — 重庆 XL-A 城市配方设计（视觉第 2 轮定稿）

> 文件：`unreal/Source/Shanhai/ShanhaiCityRecipe_Chongqing.inl`（唯一改动的源码；本文件为设计/接口/验收记录）
> 状态：**XL-A PASS**（`[World][Assert] … => PASS (XL-A)`；23.27 km / 8 街区 / 616 街面楼 / 6 地标 placed 6/6 / 35 停靠点）
> 关键 commit：`173483a`（第 1 版 XL-A 数据）→ `c35ef43`（发现半径修复）→ `cfb92e4`（视觉第 2 轮：更密街墙/紧贴路缘/1.2 km 老街/地标贴近/塔楼 121）→ 本文档 + 验收回填。

## 1. 总览

| 项 | 值 |
|---|---|
| 城市 id / 干道 id | `chongqing` / `cq_jiefangbei_ave`（保留） |
| 干道 | 1 条连续样条，**23,269.5 m**，**244 控制点**；起点 `(0,60)`（枢纽旁），**末点精确 `(22,1780)`**（与 `ShanhaiCorridors.inl` 的渝陕/成渝 portal 共用；`bExitDirection=true`，hub→portal） |
| 实测曲率 | 最小曲率半径 **70.9 m**（含与走廊拼接 look-ahead 后仍 70.9 m；要求 ≥60 m）；非相邻路段（S 差 >600 m）最小间距 **197 m**，无自交 |
| 街区 | **8** 个（S 连续覆盖 `[0, 23269.5]`）：2.39–3.62 km/区 |
| 地标 | **6/6**（`cq_jiefangbei` / `cq_hongyadong` / `cq_chaotianmen`(=`cq_raffles`) / `cq_libazi`(=`cq_liziba`) / `cq_suodao`(=`cq_cablecar_bridge`) / `cq_panlong`(=`cq_panlong_interchange`)） |
| 停靠点 | **35**（9 个旧 id 原位保留 + 26 个新 `cq_*` id；全部右侧 Lat 11.5–12.2 m；与 `gameplay-core` `fb0d137`/`596d0da` 的 CityPoiOrder 对齐） |
| 路口 Crossings | 16 |
| 河带 Rivers | 2 段（左侧 Lat −62 / 宽 100 m） |
| 老街扫描带 ThemeBands | 3 条（洪崖洞右侧 3120–4320 = 1.2 km；磁器口两侧 11280–12480 = 1.2 km） |
| 种子 / 天气 / 招牌 | `Seed=20261222` / `DefaultWeather=0`（黄昏）/ `SignSet=0` |
| 机制 | `山城坡道`、`两江夜景急送`、`火锅生鲜冷链`（保留 3 机制名） |
| 预算目标 | `C.TargetBuildingsMin=500, TargetBuildingsMax=650`（实际 616；含 scanned 246；塔楼 121 另计） |

### 1.1 干道形态（"四段大回环"）

1. **解放碑 CBD → 嘉陵江 → 朝天门**（S 0–8.55 km，D1–D3）：从枢纽 `(0,60)` 向北，3 段 S 弯后接一个 **125° 右转大弧（R=680）** 越过北端；再沿东侧下行（R 520–700）+ 底部大回环（R 500–650）绕回西侧、回到 `(9,-793)`。朝天门/来福士放在底部回环外侧（Lat +60）。
2. **李子坝山道**（S 8.55–11.18 km，D4）：**7 个交替发卡弯（R=120–200，转向 62–66°）**，整体向西推进 2.6 km，穿行于 `(-158,-697)…(-2200,-500)`。
3. **磁器口古镇**（S 11.18–13.57 km，D5）：7 段 S 弯（R=200–250）把方向从西拧向北，老街带在 S 11.28–12.48 km 两侧；随后 **南滨路**（D6）：1.1 km 沿江直道北行 → **180° 顺时针发卡回环（R=450，直径 900 m）** → 1.1 km 沿江回路南下；河带（Lat −62）始终在左侧（回环内侧）。
4. **观音桥 → 盘龙·黄桷湾立交**（D7–D8）：观音桥一个 **180° 左转 U 形回环（R=400）** + 两个 R=280–320 的 S 弯；出城段做 **4 个 180° 发卡匝道回环（R=105，沿 y 1118↔1960 叠 4 层）**，再接 45° 出城尾段，以 R=394 左弧顺入 portal `(22,1780)`（与渝陕高速拼接，衔接处最小 R 70.9 m）。

> 控制点数：244（高于 110–140 建议值）。原因：7 个 R120–200 山道弯 + 4 个 R105 发卡回环需要更密的控制点，Catmull-Rom 实际曲率半径才能 ≥60 m（实测 70.9 m）；若压到 110–140 点，minR 会掉到 40–60 m 或失去"多弯/立交"特征。长度以 `ShanhaiWorld::RoadLength` / `[World][Assert] roadKm` 为准。

## 2. 街区（Districts）——视觉第 2 轮参数

`MkDistrictT(Id, Name, S0, S1, Accent, Blurb, Theme, BuildDensity, Setback, MinH, MaxH, Skyline, LotGap, Ped, Veh)`

| # | id | 名称 | S 区间 (m) | 长度 | 主题 | D | Setback | MinH/MaxH | Skyline | LotGap | Ped/Veh | 实际 buildings（扫/塔） |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `cq_jfb` | 解放碑 · 渝中半岛 | 0 – 3000 | 3.00 | modern | 0.16 | 12.6 | 16–42 | 0.34 | 3 | 0.95/0.78 | 96 (0 / 15) |
| 2 | `cq_hyd` | 洪崖洞 · 嘉陵江 | 3000 – 5430 | 2.43 | dense | 0.25 | 12.4 | 12–30 | 0.36 | 8 | 0.92/0.72 | 99 (81 / 13) |
| 3 | `cq_ctm` | 朝天门 · 来福士 | 5430 – 8550 | 3.12 | modern | 0.18 | 12.6 | 16–42 | 0.34 | 4 | 0.92/0.72 | 45 (0 / 16) |
| 4 | `cq_lizi` | 李子坝 · 山道 | 8550 – 11180 | 2.63 | dense | 0.10 | 12.4 | 14–34 | 0.38 | 5 | 0.85/0.65 | 41 (0 / 15) |
| 5 | `cq_cqk` | 磁器口古镇 | 11180 – 13570 | 2.39 | dense（+old 带） | 0.12 | 12.4 | 10–24 | 0.42 | 8 | 0.95/0.50 | 188 (165 / 15) |
| 6 | `cq_nbl` | 南滨路 · 长江 | 13570 – 17190 | 3.62 | dense | 0.13 | 12.6 | 14–36 | 0.30 | 5 | 0.90/0.70 | 44 (0 / 16) |
| 7 | `cq_jb` | 江北 · 观音桥 | 17190 – 19890 | 2.70 | modern | 0.10 | 12.6 | 16–42 | 0.40 | 3 | 0.95/0.78 | 62 (0 / 16) |
| 8 | `cq_pl` | 盘龙 · 黄桷湾立交 | 19890 – 23270 | 3.38 | dense | 0.07 | 12.4 | 14–34 | 0.30 | 5 | 0.85/0.62 | 41 (0 / 15) |

干道默认：`HalfWidth 8.6`、`Sidewalk 3.0`、`Setback 12.6`、`TreeSpacing 12`、`LampSpacing 28`、`SpeedLimit 50`、`Lanes 4`。
合计实际：**buildings 616**（mint 370 + scanned 246）、**towers 121**、people 3581、vehicles 1157、signs 1132、lights 275。

### 2.1 视觉第 2 轮（lead QA）改动与理由

- **更紧的街道峡谷**：`Sidewalk 4.9 → 3.0`（人行道 8.6–11.6 m），`Setback 14.0–14.2 → 12.4–12.6`（立面在人行道外 0.8–1.0 m）。安全下限校验：灯臂最外 8.6+2.72=11.32 m；行人随机落点最外 8.6+3.8=12.4 m；长椅/花箱/站牌 ≤10.9 m → Setback 12.4–12.6 不切人/不切灯；若按建议 10.5–11.5 会压在 3 m 宽人行道的树/人/灯上（且 4.9 m 人行道下需 ≥13.5），故取 12.4–12.6。
- **更密的街面**：D 0.07–0.25 + LotGap 3–8（第 1 轮 0.11–0.24 + 8–22）；`TreeSpacing 18 → 12`；Ped 0.85–0.95、Veh 0.50–0.78。实际街面楼 250 → 370（+48%）、总数 377 → 616（+63%）；jfb 43→96、hyd 65→99、ctm 21→45、lizi 35→41、cqk 101→188、nbl 38→44、jb 41→62、pl 33→41。
- **塔楼 208 → 121**：`SkylineDensity 0.30–0.42`（每区 15±1 座，预算 121）；不再每区顶到 30。
- **老街带 1.2 km 且对齐入口机位**：洪崖洞右侧 `3120–4320`（D2 入口机位 S=3110 正对老街起点）；磁器口两侧 `11280–12480`（D4/D5 边界挪到 11180，D5 入口机位 S=11290 落在老街内）。LotGap 8 → 约 14.6 m/栋（6.5 m 扫描房 + 8 m 巷道）；实际 scanned：hyd 81、cqk 165（合计 246）；街带内不放塔楼。
- **预算硬约束与取舍（重要）**：assert 上限 650。mint 街楼每栋宽 ≈17 m → 650 栋 ≈ 11 km 临街面；全城双边临街面 ≈46 km，即 650 栋的理论覆盖上限 ≈24%。要让 5 个核心区都做到 D 0.8–0.95 的连续街墙按生成器公式需 **~1000–1200 栋**，会 >650 判 PENDING。因此定稿方案是在 650 内：全城约 1.6–2× 加密 + 两条 1.2 km 扫描老街连排 + 行道树 12 m 加密/行人车流/江景/塔楼 121 填充；实测 616 ∈ [500,650]（lead 04:20 决策：不把上限放到 1000+）。
- 高度：`BuildMinH/MaxH` 提到 14–42（cqk 10–24）；mint 资产在 15.6 m 深度上限下实际立面高约 15–27 m（`PlaceMint` 的 Sc = min(TargetH/RawH, 25/RawW, 15.6/RawD)），塔楼 46–108 m 撑天际线。

## 3. 地标（6/6；GLB 落位）

`MkLm(Slug, Name, Folder="chongqing", S, Lat, Yaw, Gap, Scale=1, Z=0)`；模型 X/Y 居中、正面朝道路；正面离中线距离 = |Lat| − 深度/2。视觉第 2 轮把 Lat 压到"正面正好在人行道外 2.4–3.4 m（离中线 14–15 m）"的物理下限：

| slug（GLB 别名） | 名称 | GLB bbox W×D×H (m) | S (m) | Lat | Gap | 正面离中线 | 落位 / 说明 |
|---|---|---|---|---|---|---|---|
| `cq_jiefangbei` | 解放碑 | 98 × 77 × 78.3 | 2350 | **+53** | 55 | 14.5 m | 右侧（北端大弧外侧）；广场占 S 2295–2405 右侧。再近（+42）广场会压进车道 5–10 m |
| `cq_hongyadong` | 洪崖洞 | 60.2 × 28.4 × 38.6 | 3900 | **−29** | 36 | −14.8 m | 左侧河岸（路与嘉陵江之间）；背至 −43.2，距河堤 −54 留 10.8 m；右侧为 1.2 km 扫描老街 |
| `cq_chaotianmen`（`cq_raffles`） | 来福士 · 朝天门 | 112 × 92.1 × 222.9 | 6900 | **+60** | 64 | 14.0 m | 右侧（底部回环外侧）；92 m 深故 60 为下限；占 S 6836–6964 右侧 |
| `cq_libazi`（`cq_liziba`） | 李子坝轻轨穿楼 | 74 × 37.6 × 29.3 | 9700 | **+33** | 43 | 14.2 m | 右侧（山道中段）；占 S 9657–9743 右侧 |
| `cq_suodao`（`cq_cablecar_bridge`） | 长江索道 · 东水门大桥 | 188.2 × 26.5 × 57.6 | 14100 | **−28** | 102 | −14.75 m | 左侧河岸（南滨路沿江直道）；背至 −41.25，距河堤 −54 留 12.75 m；占 S 13998–14202 左侧 |
| `cq_panlong`（`cq_panlong_interchange`） | 盘龙 · 黄桷湾立交 | 182.2 × 176 × 32.8 | 22000 | **−103** | 99 | −15.0 m | 左侧（出城发卡下层外侧空地）；176 m 深，−103 为不压路的最小值；占 S 21901–22099 左侧 |

> 别名：`ShanhaiWorld.cpp::LandmarkAliases()`（`cq_raffles→cq_chaotianmen`、`cq_liziba→cq_libazi`、`cq_cablecar_bridge→cq_suodao`、`cq_panlong_interchange→cq_panlong`——最后一条由 world-core 在 `cfb92e4` 前加入）。实测 6/6 placed、missing=0。

**发现半径（DiscoverRadius）**：`ShanhaiWorldGen.cpp` 的 2D 地标发现判定是「车 ↔ 地标原点（`Lat`）」距离 < `L.DiscoverRadius`；`MkLm` 不传该参数（默认 60 m），而来福士/盘龙原点在 60/103 m 外 → 默认 60 m 永远触发不了。inl 在 `C.Landmarks` 之后统一：

```cpp
for (FShanhaiLandmarkDef& L : C.Landmarks) { L.DiscoverRadius = FMath::Max(60.f, FMath::Abs(L.Lat) + 34.f); }
```

→ 实际半径：解放碑 87 / 洪崖洞 63 / 来福士 94 / 李子坝 67 / 索道 62 / 盘龙 137 m。车沿路到原点最近距离 ≈ |Lat|−1.85，均在半径内 → 6/6 可发现。

## 4. 停靠点（35 个，全部右侧 Lat 11.5–12.2）

> **旧 id 9 个全部保留**（S 已按新路线更新；与 gameplay-core CityPoiOrder/CityPoiS 对齐）：`cq_warehouse`(depot, S46，Start/Hub/Drop)、`cq_jiefangbei`(2250)、`cq_ciqikou`(11700)、`cq_hongyadong`(3780)、`cq_libazi`(9600)、`cq_chaotianmen`(6760)、`cq_guanyinqiao`(18100)、`cq_ranch`(13750)、`cq_nanbinlu`(14450, **DropStopId**)。
> **新增 26 个 `cq_*` id**（已同步 gameplay-core `fb0d137`/`596d0da`、lead、world-core）：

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

- 新 id 一览（26，自 `cfb92e4` 起未变）：`cq_jiaochangkou` `cq_linjiangmen` `cq_baixiangjie` `cq_jiabinlu` `cq_daxigou` `cq_huanghuayuan` `cq_chaotianmen_dock` `cq_dongshuimen` `cq_tanziqiao` `cq_eling` `cq_lianglukou` `cq_caiyuanba` `cq_cqk_chenmabu` `cq_cqk_tea` `cq_shapingba` `cq_longmenhao` `cq_suodao` `cq_nanshan` `cq_haitang` `cq_jiujie` `cq_huaxinjie` `cq_wulidian` `cq_yubei` `cq_huangjuewan` `cq_panlong` `cq_cuntan`。
- 类型：depot 1、pickup 11、delivery 23。停靠点 S 间距 ≥ 90 m，与 Crossings 保持 ≥ 50 m。

## 5. 河带 / 路口 / 老街带

- **Rivers**（left，Lat<0；生成器在河带 S 区间内跳过左侧街面地块/塔楼；河堤+栏杆由生成器画）：
  - `MkRiver(3050, 8550, -62, 100)`：嘉陵江（D2 洪崖洞—D3 朝天门）；水面 Lat −162…−54；洪崖洞/来福士在堤上/右侧。
  - `MkRiver(13560, 17190, -62, 100)`：长江（D6 南滨路直道 + 发卡回环 + 回程）；水面 Lat −162…−54；索道/东水门大桥在左岸 Lat −14.75…−41.25。
- **Crossings（16）**：`520, 1020, 1620, 3150, 4650, 5600, 7350, 9000, 10000, 11080, 12850, 14650, 15850, 18750, 20050, 22400`。相对第 1 轮把 `11350 → 11080`（给磁器口 1.2 km 老街带让出完整连续面，同时仍避开停靠点/地标）。均避开地标 S±Gap、老街带、停靠点（≥50 m）、枢纽 (8–92)；3150/4650 分别在洪崖洞老街带内/末端（路口处老街自动让 17 m）。
- **ThemeBands**：
  - `(+1, 3120–4320, "old")`：洪崖洞右侧滨江老街（1.2 km；D2 入口 3110 正对）。
  - `(+1, 11280–12480, "old")`、`(-1, 11280–12480, "old")`：磁器口古镇两侧老街（各 1.2 km；D5 入口 11290 起）。老街带内扫描房连排 + 木招牌/暖窗/竖招/暖光；不放塔楼。

## 6. 主题 / 玩法映射（3 机制）

- **山城坡道**：D4 李子坝 7 连发卡弯（R120–200）+ D6 南滨路 180° 回环（R450）+ D7 观音桥 U 形回环（R400）+ D8 盘龙/黄桷湾 4 层发卡匝道（R105）；Landmark `cq_libazi`（轻轨穿楼）、`cq_panlong`（立交）落位对应路段。
- **两江夜景急送**：D2/D3 嘉陵江（Lat −62 河带）、D6 长江两段河带 + 洪崖洞 1.2 km 吊脚楼老街（左岸）+ 来福士 223 m 帆塔 + 南滨路夜景长直道 + 索道/东水门大桥（188 m 桥段）——黄昏/夜间灯光与江景带。
- **火锅生鲜冷链**：`cq_warehouse` 中心仓（S46）→ `cq_ranch` 火锅生鲜仓（S13750，南滨路起点）→ 磁器口（`cq_ciqikou`/`cq_cqk_chenmabu`/`cq_cqk_tea`）与解放碑/观音桥商圈多停靠；`LocalCargo`：火锅生鲜 / 重庆小面 / 涪陵榨菜 / 夜宵鲜配 / 家电百货 / 磁器口陈麻花。
- 文案：`Tagline` "8D 立体山城 · 两江夜景"；`HeroLine`；`PlayKm` "约 23.3 km · 8 街区 · 6 地标 · 35 停靠点"；`Blurb` 见 inl。
- 3 个独有机制名保留：`山城坡道`、`两江夜景急送`、`火锅生鲜冷链`。

## 7. 验证记录

### 7.1 定稿实跑（视觉第 2 轮；`cfb92e4` inl + world-core 6 地标导入/别名 + 新 DLL 04:37:47）

- 构建：`Build.bat ShanhaiEditor Win64 Development -Project='C:\code\driver\unreal\Shanhai.uproject' -WaitMutex -FromMsBuild` → `Result: Succeeded`（`artifacts/ue/cc-build6.log`；`ShanhaiWorld.cpp.obj` 04:22:40 含 `cfb92e4`、`ShanhaiAssets.cpp.obj` 04:37:46 含 6 地标导入、DLL 04:37:47）。
- 运行：`UnrealEditor.exe … -ShanhaiScript=chongqing -DisableAllScreenMessages`（日志 `artifacts/ue/cc-chongqing2.log`；0 Fatal / Assertion / Ensure / Save failed；仅旧 `EnhancedInput` 启动期 2 条 Null player input Error 噪声）。
- **断言整行（PASS）**：

```
[World][Assert] city=chongqing roadKm=23.27 districts=8 buildings=616 scanned=246 towers=121 landmarks=6 (GLB placed=6 missing=0, need 6) stops=35/35 people=3581 vehicles=1157 lights=275 zonesBuilt=8 maxBuildMs=681 | targets: road>=20km districts>=6 buildings 500-650 landmarks>=6 stops 25-40 => PASS (XL-A)
```

- 每区 `[World][Build]`（buildings/scanned/towers/stops/lights）与 `[World][Stream] BUILD` ms：

| 区 | buildings | scanned | towers | stops | lights | BUILD ms |
|---|---|---|---|---|---|---|
| cq_jfb | 96 | 0 | 15 | 5 | 37 | 681（首区冷加载） |
| cq_hyd | 99 | 81 | 13 | 4 | 34 | 630（次区；当时另有 2 个 UE 进程并发） |
| cq_ctm | 45 | 0 | 16 | 4 | 34 | 352 |
| cq_lizi | 41 | 0 | 15 | 4 | 34 | 345 |
| cq_cqk | 188 | 165 | 15 | 4 | 34 | 265 |
| cq_nbl | 44 | 0 | 16 | 6 | 34 | 395 |
| cq_jb | 62 | 0 | 16 | 4 | 34 | 235 |
| cq_pl | 41 | 0 | 15 | 4 | 34 | 346 |
| 合计 | **616** | **246** | **121** | **35** | 275 | max 681 |

> 耗时说明：`maxBuildMs=681` 出现在**首区 cq_jfb**（冷启动/首次资源加载）；第 1 轮也是首区最高（721/658）。稳态区 235–395 ms；第 2 轮运行时另有 2 个非本 agent 的 UE 进程（`UnrealEditor 8016`、`UnrealEditor-Cmd 21224`）占 CPU，630 ms 的 cq_hyd 明显受其影响。无 `>400 ms` 的稳定区（cq_hyd 630 单次异常，待空载复测）。

- 地标落位（6/6，`[World][Landmark] placed … parts=1`）：
  `cq_jiefangbei` (904.4, 1819.8) yaw −201.5；`cq_hongyadong` (2189.5, 1003.4) yaw −49.9；`cq_chaotianmen`←cq_raffles (1327.3, −1548.5) yaw 19.4；`cq_libazi`←cq_liziba (−997.1, −674.0) yaw 28.0；`cq_suodao`←cq_cablecar_bridge (−3426.7, 2006.2) yaw 91.0；`cq_panlong`←cq_panlong_interchange (−948.2, 1017.8) yaw 1.0。
- 机位：`[World][Auto] city tour chongqing: 14 data-driven spots`（8 街区入口 + 6 地标 `S−12`）；截图（1440×900，`artifacts/ue/`，按时间顺序）：
  `ue-wc-chongqing-01-cq_jfb.png`、`-02-cq_jiefangbei.png`、`-03-cq_hongyadong.png`、`-04-cq_hyd.png`、`-05-cq_chaotianmen.png`、`-06-cq_ctm.png`、`-07-cq_libazi.png`、`-08-cq_lizi.png`、`-09-cq_cqk.png`、`-10-cq_suodao.png`、`-11-cq_nbl.png`、`-12-cq_jb.png`、`-13-cq_pl.png`、`-14-cq_panlong.png`。
- 自检（对图）：01 jfb 入口两侧街楼/树列/车流明显加密（96 栋 vs 43）；04 cq_hyd（D2 入口 S3110）右侧已是扫描老街（惠民生鲜超市等招牌+暖窗+连排）；09 cq_cqk（D5 入口 S11290）**两侧都是磁器口扫描老街+招牌/竹/树**（不再拍空白段）；07 cq_libazi（S9688）右侧李子坝楼体+火锅招牌；10 cq_suodao（S14088）左侧桥塔/桁架入画；14 cq_panlong（S21988）左侧立交匝道/立柱入画；05 cq_chaotianmen/06 cq_ctm 来福士玻璃塔在右侧人行道外、未压路、江面在左。D8 右侧仍偏疏（41 栋/3.38 km，allow by lead：行道树+立交模型填充）。
- 已知/非本 inl 引入：① 部分画面左侧（Lat<0）呈大片米白平面（成都/重庆均有；D2/D6 为亮色水面/对岸雾化，D1/D7 出现在无河带区），属共享生成器/材质层面现象，已报 world-core/lead；② `cq_hyd` 630 ms 与首区 681 ms 为冷加载/并发干扰下的单次值；③ `cq_panlong` 模型 176 m 深，`Lat −103` 是不压路的物理下限（正面 15 m），再近会覆盖车道；机位若想拍全立交建议 `S 21850–22000` 且 `S−45~55` 或俯瞰（world-core 调机位）。

### 7.2 第 1 轮实跑（对照；`173483a` + `bf0ffce`；日志 `artifacts/ue/cc-chongqing.log`）

```
[World][Assert] city=chongqing roadKm=23.27 districts=8 buildings=377 scanned=127 towers=208 landmarks=6 (GLB placed=3 missing=3, need 6) stops=35/35 people=3285 vehicles=905 lights=275 zonesBuilt=8 maxBuildMs=721 | … => PENDING
```

（PENDING 仅因当时 `cq_libazi/cq_suodao/cq_panlong` 3 个 GLB 未导入；`gaps: road=ok districts=ok buildings=ok landmarks=TODO stops=ok`。随后 `landmark5` 导入 + 别名加入 + 新 DLL 04:37:47，本版 6/6 placed、PASS。）

### 7.3 静态校验（Python 复刻 `FShanhaiRoute` 采样：`artifacts/cc_plan.py` / `cc_route.json`）

- total 23,269.5 m；minR 70.9 m；junction look-ahead（拼 `(24,1860),(30,1960)`）minR 70.9 m；self-clearance(>600 m S 差) 197.1 m；244 控制点。

### 7.4 维护注意

- MSVC 不接受 `46f` 这类整数值无小数点浮点字面量（C3688/C2664）：inl 里一律写 `46.f` / `12.2f`。`173483a` 的 36 处由 world-core `bf0ffce` 机械修正；生成脚本 `artifacts/gen_cq_inl.py` 已改为输出 `.f`。
- 现成 hero S（供 world-core 选图/加机位）：jfb 110 / 1500 / 2338；hyd 3110 / 3700 / 3888 / 4300；ctm 5540 / 6600 / 6888；lizi 8660 / 9500 / 9688；cqk 11290 / 11700 / 11900 / 12300；nbl 13680 / 14088 / 14450 / 15000 / 16000；jb 17300 / 18000 / 18500；pl 20000 / 20600 / 21988 / 22400。
- 若未来放宽建筑上限到 900–1100：可把 jfb/ctm/jb 的 BuildDensity 提到 0.55–0.70、LotGap 2–3（jfb≈200+、ctm≈95、jb≈160），实现接近连续的现代街墙；当前 650 上限下不做。
