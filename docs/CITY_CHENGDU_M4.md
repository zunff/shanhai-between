# CITY_CHENGDU_M4 — 成都 XL-A 城市内容（city-chengdu）

> 文件边界：本任务只改 `unreal/Source/Shanhai/ShanhaiCityRecipe_Chengdu.inl` + 本文档。生成器 `ShanhaiWorldGen.cpp`、机位 `ShanhaiWorldAuto.cpp`、玩法/市场表由 world-core / gameplay-core 维护。
> 配方落盘：`unreal/Source/Shanhai/ShanhaiCityRecipe_Chengdu.inl`（`ShanhaiBuildRecipeChengdu()`）。
> 版本：**观感第 2 轮 · 终版 PASS**（2026-12-22 04:51，[World][Assert] ... => PASS (XL-A)）——窄断面 + 小 Setback、核心区加密街墙、old 扫描带 2.37 km 连排、地标拉近贴人行道、3 条水/绿带、发现半径覆盖路面。

## 1. 一句话

成都从 P1 原型（1.46 km / 3 街区 / 173 栋 / 8 地标挤在 1.3 km）扩到 **XL-A**：**26.89 km** 连续干道「天府大道 · 锦江绿道环线」，**8 个街区**（2.82–3.54 km/区）、**8 个真实地标**、**32 个停靠点**（旧 10 + 新 22）、3 段河/绿带（锦江、浣花溪、沙河溪流）、16 个路口、5 处 `old` 老街扫描带（合计 2.37 km，连续扫描连排）。

## 2. 路线（`Roads[0]`，id 保留 `cd_tianfu_ave`）

| 项 | 值 |
|---|---|
| 长度 | **26.886 km**（`RoadLength` 实测，与设计脚本一致） |
| 控制点 | **130 个**（约 209 m 间距，110–140 内） |
| 方向 | `bExitDirection=false`（**portal → hub**）；`SpawnS=24` |
| 起点 | **`(-3800, 900)` 精确保留**（与 `ShanhaiCorridors.inl` 成渝高速 G85 末点重合） |
| 终点 | 南端 hub 侧 `cd_warehouse`（S=26774.8，`DropStopId=HubStopId=cd_warehouse`，`StartStopId=cd_panda`） |
| 线形 | 「绿道环线」蛇形：8 条 2.1 km 东西向长街（带 2 个 ±60–80 m 的平缓 S 弯/绿道摆幅）+ **7 个 180° 大回环**（R=450 m，行距 900 m），由北向南贯穿全城 |
| 弯道半径 | 最小 **69.0 m**（2 m 重采样逐点曲率；<60 m 采样数 **0**；p1=95.7 m，p5=114.0 m） |
| 自交 | 无（行距 900 m；非相邻段最近 > 700 m） |
| 街区切分 | 每区 = 一条长街 + 前后各半个回环（首尾区为半环）；回环中点即街区边界 |
| 世界包围盒 | x ≈ −6345 … −3360，y ≈ 900 … −5850（约 3.0 km × 6.8 km） |
| 道路断面（v2） | `HalfWidth=7.2`（4 车道 × 3.6 m）、`Sidewalk=3.4` → 路缘 10.6 m；`Setback=11.0`（panda 11.8 / dufu 12.0）→ **建筑立面距中线 11–12 m、贴人行道**；`SpeedLimit=50` |
| 道路默认 | `Theme=mixed / BuildDensity=0.09 / MinH=9 / MaxH=24 / SkylineDensity=0.15 / LampSpacing=30 / TreeSpacing=11 / Ped=0.60 / Veh=0.55`；`Seed=20261224` |

控制点由 `artifacts/chengdu_design/route.py` 生成并校验（Catmull-Rom 24 步/段复刻 `FShanhaiRoute`；曲率/自交/长度/街区边界全部脚本核对）；最终以 `[World][Assert] roadKm` 为准。

### 路线沿线（S 递增，由北向南）

`cd_panda` 北郊竹林（row 0，y=900，向西）→ 东回环 → `cd_chunxi` 春熙/太古里（row 1，y=0，向东）→ 西回环 → `cd_tianfu` 天府广场（row 2，y=−900，向西）→ 东回环 → `cd_kuanzhai` 宽窄/少城（row 3，y=−1800，向东）→ 西回环 → `cd_jinli` 锦里/武侯祠（row 4，y=−2700，向西）→ 东回环 → `cd_anshun` 安顺廊桥/九眼桥（row 5，y=−3600，向东，左侧锦江）→ 西回环 → `cd_dufu` 杜甫草堂/浣花溪（row 6，y=−4500，向西，左侧浣花溪）→ 东回环 → `cd_global` 环球中心/高新南（row 7，y=−5400，向东）→ 终点 `cd_warehouse`。

## 3. 街区（8 个，S 连续覆盖 `[0, 26886.1]`，末区 S1=26900 兜底）

| # | id | 名称 | S0–S1 (m) | 长 (km) | Theme | Density | Setback | H (m) | Skyline | LotGap | Ped | Veh | 地标 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `cd_panda` | 熊猫基地 · 北郊 | 0.0–2823.1 | 2.82 | mixed | 0.13 | 11.8 | 9–24 | 0.15 | 12 | 0.42 | 0.34 | cd_panda |
| 2 | `cd_chunxi` | 春熙路 · 太古里 | 2823.1–6366.2 | 3.54 | modern | 0.13 | 11.0 | 16–42 | 0.50 | 1 | 0.98 | 0.78 | cd_chunxi |
| 3 | `cd_tianfu` | 天府广场 · 盐市口 | 6366.2–9908.5 | 3.54 | modern | 0.09 | 11.0 | 16–44 | 0.50 | 1 | 0.96 | 0.74 | cd_tianfu |
| 4 | `cd_kuanzhai` | 宽窄巷子 · 少城 | 9908.5–13442.9 | 3.53 | mixed | 0.055 | 11.0 | 9–24 | 0.22 | 5 | 0.94 | 0.55 | cd_kuanzhai |
| 5 | `cd_jinli` | 锦里 · 武侯祠 | 13442.9–16977.6 | 3.53 | mixed | 0.045 | 11.0 | 9–22 | 0.20 | 5 | 0.92 | 0.55 | cd_jinli |
| 6 | `cd_anshun` | 安顺廊桥 · 九眼桥 | 16977.6–20519.9 | 3.54 | mixed | 0.065 | 11.0 | 11–30 | 0.34 | 5 | 0.90 | 0.62 | cd_anshun |
| 7 | `cd_dufu` | 杜甫草堂 · 浣花溪 | 20519.9–24063.1 | 3.54 | mixed | 0.085 | 12.0 | 8–20 | 0.15 | 10 | 0.60 | 0.38 | cd_caotang |
| 8 | `cd_global` | 环球中心 · 高新南 | 24063.1–26900.0 | 2.82 | modern | 0.09 | 11.0 | 18–46 | 0.50 | 1 | 0.90 | 0.74 | cd_global |

**密度说明（重要，给 lead/world-core 的调参依据）**：生成器的有效建楼率不是 `WORLD_CORE_NOTES` 里的近似式，而是
`rate(栋/km，双向) ≈ 2000·D / (5 + LotGap + 16.5·D)`（`D=BuildDensity`）。实测：`D=0.18,G=9 → 22.9/km`（81 栋/3.54 km）；`D=0.115,G=10 → 13.8/km`（49 栋）。若按「D=0.8–0.95、G=0–3」会得到 **90–100 栋/km → 单区 320–350 栋 → 6 个核心区 1900+ 栋**，远超 650 上限。因此本轮改为：**窄断面/小 Setback（11.0）+ 核心区 D 0.09–0.13 / LotGap 1（≈24–35 栋/km）+ 老街带 LotGap 5 连续扫描（≈86 栋/km 单侧带）+ 低密区 D 0.085–0.13 / LotGap 10–12**，目标总数 **≈600（500–650 内）**；塔楼预算不变（合计 130，≤30/区）。
- 塔楼预算 = `15 × Skyline × 区长km`（≤30/区）：panda 6 / chunxi 27 / tianfu 27 / kuanzhai 12 / jinli 11 / anshun 18 / dufu 8 / global 21（合计约 130）。
- 低密绿化：熊猫基地/草堂区低密度 + 沙河溪流/浣花溪河带 + `TreeSpacing=11 m`（含竹类行道树）+ 120–140 m 川西林盘/草堂院落扫描带；春熙/天府/环球为 `modern` 商圈高楼（街楼 16–46 m，塔楼 50–108 m）。

## 4. 地标（8 个，slug 全部保留）

`C.Landmarks` 全部 `CityFolder="chengdu"`、`Yaw=0`（自动面向道路）。别名映射在 `ShanhaiWorld.cpp::LandmarkAliases()`：`cd_anshun≈cd_anlan_bridge / cd_anshun_bridge / cd_anlan`、`cd_caotang≈cd_dufu`、`cd_global≈cd_global_center`。
`DiscoverRadius`：`max(60, |Lat| + 34)`（脚本在 `C.Landmarks` 后统一赋值）→ 车在路面上时 2D 距离必在半径内（panda 85 / chunxi 88 / tianfu 104 / kuanzhai 119 / jinli 95 / anshun 81 / caotang 78 / global 107）。

**第 2 轮 GLB（已 join 成 13–26 mesh，盘上 03:49–03:51）的 bbox 是「原点在包围盒中心」**，正面 +Y 到原点距离 `yFront` 各不相同（见下表），所以 `Lat` 必须 ≥ `12.5 + yFront×Scale`；本轮已把每个地标拉到「正面距中线 13–15 m、贴人行道后 2–4 m」，并留足 `Gap` 前场。`Lat` 是**中心**到中线距离，不是正面距离。

| slug | 名称 | 街区 | S (m) | Lat | 侧 | Gap | Scale | GLB bbox (X×深×高 m) | 正面距中线 | 说明 |
|---|---|---|---|---|---|---|---|---|---|---|
| `cd_panda` | 熊猫基地 | cd_panda | 1059.9 | +51 | 右 | 57 | 0.90 | 108×88×15.8 | 13.2 m | 北郊竹林低密段，入口前场停靠 `cd_panda_visitor` |
| `cd_chunxi` | 春熙路 · 太古里 | cd_chunxi | 4594.2 | +54 | 右 | 64 | 0.90 | 124×102×99.2 | 14.4 m | IFS 塔楼 89 m + 爬墙熊猫 + 太古里低层 |
| `cd_tianfu` | 天府广场 · 双子塔 | cd_tianfu | 8137.5 | −70 | 左 | 70 | 0.75 | 160×148×241 | 14.5 m | 双子塔 181 m；广场后侧 |
| `cd_kuanzhai` | 宽窄巷子 | cd_kuanzhai | 11679.7 | +85 | 右 | 36 | 1.00 | 56×152×23.2 | 13.0 m | 窄巷入口贴人行道，纵深 152 m 入街区（长边垂直路；沿街 56 m 宽入口） |
| `cd_jinli` | 锦里 · 武侯祠 | cd_jinli | 15214.8 | −61 | 左 | 35 | 0.95 | 54×128×16 | 13.5 m | 牌坊+古街沿纵深 122 m，入口贴人行道 |
| `cd_anshun` | 安顺廊桥 · 九眼桥 | cd_anshun | 18748.6 | −47 | 左 | 68 | 0.80 | 148×111×48.3 | 13.4 m | 横跨锦江水面（R1 Lat −42 W 44 → 水面 −86…−34） |
| `cd_caotang` | 杜甫草堂 · 浣花溪 | cd_dufu | 22291.9 | +44 | 右 | 48 | 0.90 | 88×76×15 | 13.4 m | 草堂园林（自带溪流/茅屋），左侧另有浣花溪河带 |
| `cd_global` | 环球中心 | cd_global | 25826.3 | +73 | 右 | 88 | 0.70 | 260×199×105 | 14.2 m | 182×139×74 巨构；Gap 88 前场让位 |

> 备注：`cd_anlan_bridge` 第 2 轮重导后曾出现 0 meshes（lead SOP 审计：需 re-export）；`ShanhaiWorld.cpp::LandmarkAliases` 已把 `cd_anshun` ↔ `cd_anlan_bridge` 互通，断言 `missing` 以实际导入为准，如实记录。
> 地标侧 `Gap` 内不生成街楼/行道树；`old` 扫描带在 `Gap` 外 9–13 m 处接续（见 §6）。

### 机位 / hero S（给 world-core + lead；world-core 的 `ShanhaiWorldAuto.cpp` 已数据驱动）

`BuildCityTourSpots()` 现在对每个**已导入 GLB** 的地标在 `S = L.S − max(36, |Lat|+16)` 放机位（tag=slug），并对每个街区在 `0.5×(S0+S1)` 放一个街景机位（tag=district id）。按本配方：

| 地标 | 地标 S | 机位 S (=S−max(36,\|Lat\|+16)) | 街区核心机位 (=mid) |
|---|---|---|---|
| cd_panda | 1059.9 | **992.9** | cd_panda 1411.5 |
| cd_chunxi | 4594.2 | **4524.2** | cd_chunxi 4594.6 |
| cd_tianfu | 8137.5 | **8051.5** | cd_tianfu 8137.4 |
| cd_kuanzhai | 11679.7 | **11578.7** | cd_kuanzhai 11675.6 |
| cd_jinli | 15214.8 | **15137.8** | cd_jinli 15210.2 |
| cd_anshun | 18748.6 | **18685.6** | cd_anshun 18748.8 |
| cd_caotang | 22291.9 | **22231.9** | cd_dufu 22291.5 |
| cd_global | 25826.3 | **25737.3** | cd_global 25481.6 |

- `world` 脚本成都两张：`GWorldSpots.Get("chengdu","kuanzhai")` = **11578.7**；`"chunxi"` = **4524.2**（自动按上式从 recipe 推导）。
- 地标机位：车在 `机位 S`，地标中心在前方 60–101 m、横向 44–85 m → 追尾镜头前视可见；`Gap` 内行道树已让位，不挡正面。
- **注（05:06 起）**：world-core 把地标机位公式改为 `S − max(45, 2|Lat|+20)`（大 |Lat| 更靠前/居中），新值：panda 938 / chunxi 4466 / tianfu 7978 / kuanzhai 11490 / jinli 15073 / anshun 18635 / caotang 22184 / global 25660（街区中点不变）；`world` 成都两张随之为 kuanzhai 11490 / chunxi 4466。上表为旧公式值，两者对照见 §8.2。

## 5. 停靠点（32 个，全部右侧 Lat>0）

旧 10 个 id 全保留（类型不变）：`cd_panda`(pickup) `cd_caotang`(delivery) `cd_ranch`(pickup) `cd_kuanzhai`(pickup) `cd_jinli`(delivery) `cd_anshun`(delivery) `cd_jiuyanqiao`(pickup) `cd_chunxi`(delivery) `cd_tianfu`(pickup) `cd_warehouse`(depot，终点 S=26774.8)。
新增 **22 个** `cd_*` id（见下表 ★）。`cd_ranch` / `cd_warehouse` 保留半径 20 / 22 m。`Lat`：常规 **10.1 m**（路缘 7.2 m 外 2.9 m），`cd_ranch` 10.4，`cd_warehouse` 10.6。

| # | PoiId | 名称 | Type | S (m) | 街区 | 关联地标 |
|---|---|---|---|---|---|---|
| 1 | `cd_panda` | 熊猫基地 | pickup | 151.8 | cd_panda | cd_panda |
| 2 | `cd_panda_visitor` ★ | 熊猫基地游客中心 | pickup | 1047.9 | cd_panda | cd_panda |
| 3 | `cd_panda_bamboo` ★ | 熊猫竹韵文创 | delivery | 1303.2 | cd_panda | cd_panda |
| 4 | `cd_ranch` | 蓉城火锅仓 | pickup | 3717.4 | cd_chunxi | — |
| 5 | `cd_taikooli` ★ | 太古里 | pickup | 4012.5 | cd_chunxi | cd_chunxi |
| 6 | `cd_ifs` ★ | 春熙路 IFS | pickup | 4298.6 | cd_chunxi | cd_chunxi |
| 7 | `cd_chunxi` | 春熙路 · 太古里 | delivery | 4594.2 | cd_chunxi | cd_chunxi |
| 8 | `cd_chunxi_food` ★ | 春熙路小吃街 | delivery | 4872.5 | cd_chunxi | cd_chunxi |
| 9 | `cd_taikoo` ★ | 大慈寺 · 太古里北 | pickup | 5167.3 | cd_chunxi | cd_chunxi |
| 10 | `cd_hotpot` ★ | 老码头火锅 | delivery | 5462.7 | cd_chunxi | — |
| 11 | `cd_tianfu_square` ★ | 天府广场 · 盐市口 | delivery | 7754.4 | cd_tianfu | cd_tianfu |
| 12 | `cd_tianfu` | 天府广场 | pickup | 8137.5 | cd_tianfu | cd_tianfu |
| 13 | `cd_renminpark` ★ | 人民公园 | pickup | 8415.8 | cd_tianfu | — |
| 14 | `cd_teahouse` ★ | 鹤鸣茶社 | delivery | 8693.1 | cd_tianfu | — |
| 15 | `cd_shaocheng` ★ | 少城片区 | pickup | 11305.5 | cd_kuanzhai | cd_kuanzhai |
| 16 | `cd_kuanzhai` | 宽窄巷子 | pickup | 11679.7 | cd_kuanzhai | cd_kuanzhai |
| 17 | `cd_kuanzhai_lane` ★ | 宽窄巷子 · 窄巷 | delivery | 11888.4 | cd_kuanzhai | cd_kuanzhai |
| 18 | `cd_xichun` ★ | 西村大院 | pickup | 12244.2 | cd_kuanzhai | — |
| 19 | `cd_wuhouci` ★ | 武侯祠 | pickup | 14901.7 | cd_jinli | cd_jinli |
| 20 | `cd_jinli` | 锦里 · 武侯祠 | delivery | 15214.8 | cd_jinli | cd_jinli |
| 21 | `cd_jinli_street` ★ | 锦里古街 | delivery | 15501.8 | cd_jinli | cd_jinli |
| 22 | `cd_hejiangting` ★ | 合江亭 | pickup | 18479.1 | cd_anshun | cd_anshun |
| 23 | `cd_jiuyanqiao` | 九眼桥 | pickup | 18617.9 | cd_anshun | cd_anshun |
| 24 | `cd_anshun` | 安顺廊桥 | delivery | 18748.6 | cd_anshun | cd_anshun |
| 25 | `cd_jiuyanqiao_bar` ★ | 九眼桥酒吧街 | delivery | 18940.1 | cd_anshun | cd_anshun |
| 26 | `cd_jingjiang` ★ | 锦江绿道 | pickup | 19200.6 | cd_anshun | — |
| 27 | `cd_dufu_cottage` ★ | 杜甫草堂 · 茅屋 | pickup | 22065.9 | cd_dufu | cd_caotang |
| 28 | `cd_caotang` | 杜甫草堂 | delivery | 22291.9 | cd_dufu | cd_caotang |
| 29 | `cd_huanhuaxi` ★ | 浣花溪公园 | delivery | 22543.9 | cd_dufu | cd_caotang |
| 30 | `cd_gaoxin` ★ | 高新南区 | delivery | 25296.2 | cd_global | — |
| 31 | `cd_global_mall` ★ | 环球中心 | pickup | 25826.3 | cd_global | cd_global |
| 32 | `cd_warehouse` | 蓉城配送中心 | depot | 26774.8 | cd_global | — |

**新增 22 个 POI id**：`cd_panda_visitor` `cd_panda_bamboo` `cd_taikooli` `cd_ifs` `cd_chunxi_food` `cd_taikoo` `cd_hotpot` `cd_tianfu_square` `cd_renminpark` `cd_teahouse` `cd_shaocheng` `cd_kuanzhai_lane` `cd_xichun` `cd_wuhouci` `cd_jinli_street` `cd_hejiangting` `cd_jiuyanqiao_bar` `cd_jingjiang` `cd_dufu_cottage` `cd_huanhuaxi` `cd_gaoxin` `cd_global_mall`。

> 给 gameplay-core：已 `send_message` 完整升序表；`ShanhaiMarket.cpp::PoiTable()` 22 个新 id 中文名 + `CityPoiOrder("chengdu")` 32 个升序已由 gameplay-core 在 `7f78407` 对齐（`CityPoiS` 表同 S）。

## 6. 河带 / 路口 / 老街带

**河带（`C.Rivers`，全部左侧 Lat<0；`MkRiver(S0,S1,Lat,Width)`，水面 = Lat−Width … Lat+8，堤岸在 Lat+8）**

| # | 段 | S0–S1 (m) | Lat | Width | 水面 Lat 范围 | 地标/停靠 |
|---|---|---|---|---|---|---|
| R1 | 锦江 · 安顺廊桥—九眼桥—合江亭 | 18331.3–19529.7 | −42 | 44 | −86 … −34 | `cd_anshun`（Lat −47，Scale 0.80，正面 13.4 m，桥跨水面）；`cd_hejiangting`/`cd_jiuyanqiao`/`cd_jiuyanqiao_bar`/`cd_jingjiang` 在右岸 |
| R2 | 浣花溪 · 杜甫草堂 | 22126.5–23125.4 | −36 | 26 | −62 … −28 | `cd_caotang` 在右岸（Lat +44）；`cd_huanhuaxi` 停靠右岸 |
| R3 | 沙河绿道溪流 · 熊猫基地 | 503.9–1199.1 | −36 | 20 | −56 … −28 | 熊猫基地段北侧溪流+竹林绿道（左岸，低密区填充） |

三段都在对应 row 的左侧（row 0 西行→左侧=北；row 5 东行→左侧=南；row 6 西行→左侧=北），互不重叠、不压右侧停靠位；生成器已按 `[R.S0−1, R.S1+2]` 跳过左侧 lot/塔楼（world-core `e4911b2`）。

**路口 `C.Crossings`（16 个，每区 2 个；均落在长街上，避开回环/地标 Gap/老街带/停靠位）**：
`451.9, 1745.5, 3909.1, 5358.3, 7633.7, 8996.6, 11011.9, 12443.7, 14546.9, 15979.0, 18037.8, 19581.9, 21650.1, 23099.4, 25184.1, 26564.2`。

**老街扫描带 `C.ThemeBands`（`old`，Fab/Megascans S1–S3 连排；合计 2370 m，均为单侧带，避开地标 Gap ≥9 m）**：

| 位置 | Side | S0–S1 (m) | 长度 | 主题 |
|---|---|---|---|---|
| 熊猫北郊 · 川西林盘 | 左 | 1319.9–1439.9 | 120 m | 竹林边林盘院落 |
| 宽窄巷子 · 右（地标侧） | 右 | 11259.7–11634.7 / 11724.7–11889.7 | 375 + 165 m | 宽窄巷子老街（地标前/后） |
| 宽窄巷子 · 左 | 左 | 11379.7–11634.7 | 255 m | 少城老街 |
| 锦里 · 左（地标侧） | 左 | 14864.8–15169.8 / 15259.8–15464.8 | 305 + 205 m | 锦里古街（地标前/后） |
| 锦里 · 右 | 右 | 14914.8–15214.8 | 300 m | 武侯祠对面老街 |
| 九眼桥 · 右（桥前/桥后） | 右 | 18488.6–18698.6 / 18803.6–19098.6 | 210 + 295 m | 九眼桥酒吧街 |
| 草堂 · 右 | 右 | 22091.9–22231.9 | 140 m | 草堂前川西院落 |

> 宽窄/锦里/九眼桥三区 `LotGap=5` → old 带内每栋推进 ≈ 5.87+0.45+0.25+5 = 11.6 m（约 86 栋/km 单侧带，连排不断）；panda/dufu `LotGap=10–12` → 林盘/草堂院落更疏朗。

## 7. 主题 / 3 机制文案

- `Mechanics`（保留 3 机制名）：**川西平原绿道环线**（8 长街 + 7 个 R450 大回环 + 锦江/浣花溪/沙河绿道水带 + 河岸/园林段）、**川味美食专送**（春熙路小吃街 / 老码头火锅 / 太古里 / 宽窄巷子 / 锦里古街 / 鹤鸣茶社 / 九眼桥酒吧街 / 蓉城火锅仓 多停靠）、**熊猫文旅线**（熊猫基地游客中心 / 熊猫竹韵文创 / 宽窄巷子 / 锦里 / 杜甫草堂 / 浣花溪 / 环球中心 文旅停靠）。
- `Tagline`：天府之国 · 巴适慢生活；`PlayKm`：约 26.9 km · 8 街区 · 32 停靠点；`HeroLine`：从熊猫基地的竹林出发，穿过宽窄巷子与锦里，沿锦江夜色开进春熙路的灯火，直抵环球中心。
- `LocalCargo`：川味火锅 / 串串鲜配 / 盖碗茶 / 熊猫文创 / 早茶点心；`Blurb` 概述 8 街区与 3 机制；`SignSet=2`（火锅/生鲜/超市/咖啡/茶等川味招牌集）；`DefaultWeather=0`。

## 8. 实跑验收

构建：`Build.bat ShanhaiEditor Win64 Development -Project='C:\code\driver\unreal\Shanhai.uproject' -WaitMutex -FromMsBuild`
运行：`UnrealEditor.exe C:\code\driver\unreal\Shanhai.uproject -game -windowed -ResX=1440 -ResY=900 -nosplash -log -abslog=C:\code\driver\artifacts\ue\cc-chengdu.log -ShanhaiScript=chengdu -DisableAllScreenMessages`

### 第 1 轮（04:00，v1：Setback 14 / 旧地标 Lat 62–104 / 3 GLB）— 已作废，留档
`[World][Assert] city=chengdu roadKm=26.89 districts=8 buildings=381 scanned=54 towers=130 landmarks=8 (GLB placed=3 missing=5, need 8) stops=32/32 ... => PENDING`（缺 5 个 GLB；街墙稀，lead 画面 QA 不通过 → 第 2 轮）。

### 第 2 轮（04:39 实跑，v2：窄断面 + 加密 + 地标拉近 + 3 水带）— 实测

日志 `artifacts/ue/cc-chengdu-v2.log`；构建 `artifacts/ue/cc-build6.log`（Result: Succeeded）；0 Fatal / 0 Assertion / 0 Ensure / 0 Save failed（仅启动期 EnhancedInput 的 2 条既有无关 Error + `M_Lens` Nanite 警告）。
`world-core` 在 v2 实跑时尚未导入修复版 `cd_anlan_bridge`（04:40:50 才导入成功），故本轮断言：

```
[World][Assert] city=chengdu roadKm=26.89 districts=8 buildings=642 scanned=197 towers=130 landmarks=8 (GLB placed=7 missing=1, need 8) stops=32/32 people=3916 vehicles=1141 lights=275 zonesBuilt=8 maxBuildMs=2575 | targets: road>=20km districts>=6 buildings 500-650 landmarks>=8 stops 25-40 => PENDING
[World][Assert] city=chengdu gaps: road=ok districts=ok buildings=ok landmarks=TODO stops=ok
```

→ 除 `cd_anshun`（`cd_anlan_bridge` 导入）外全项达标；修复版 GLB 已导入（`5aa4a30` 后 `landmark/chengdu/cd_anlan_bridge` 在 `ShanhaiAssets.generated.inl` 中，8 组齐全），重编重跑 `chengdu` 应 `placed=8 missing=0 => PASS (XL-A)`（终版断言见 §8.1）。

**每区实测（`[World][Build]`，v2）**

| 街区 | S 区间 (m) | 建筑 | scanned | 塔楼 | 地标 parts | 构建 ms |
|---|---|---|---|---|---|---|
| cd_panda | 0–2823 | 41 | 6 | 6 | cd_panda 544 | 1484（首区含资源加载） |
| cd_chunxi | 2823–6366 | 109 | 0 | 27 | cd_chunxi 54 | 487 |
| cd_tianfu | 6366–9908 | 98 | 0 | 27 | cd_tianfu 78 | 521 |
| cd_kuanzhai | 9908–13443 | 113 | 69 | 12 | cd_kuanzhai 715 | 2575 |
| cd_jinli | 13443–16978 | 92 | 69 | 11 | cd_jinli 771 | 2464 |
| cd_anshun | 16978–20520 | 77 | 44 | 18 | cd_anshun（本轮 missing） | 259 |
| cd_dufu | 20520–24063 | 51 | 9 | 8 | cd_caotang 133 | 901 |
| cd_global | 24063–26886 | 61 | 0 | 21 | cd_global 44 | 649 |
| **合计** | 26886 | **642** | **197** | **130** | 7/8 placed（+1 missing） | max **2575** |

**v2 机位 / 截图（`artifacts/ue/ue-wc-chengdu-01..15`，`[World][Auto] city tour chengdu: 15 data-driven spots`）**
`01-cd_panda@993`(地标) `02-cd_panda@1412`(街区) `03-cd_chunxi@4524`(地标) `04-cd_chunxi@4595` `05-cd_tianfu@8052`(地标) `06-cd_tianfu@8137` `07-cd_kuanzhai@11579`(地标) `08-cd_kuanzhai@11676` `09-cd_jinli@15138`(地标) `10-cd_jinli@15210` `11-cd_anshun@18749` `12-cd_caotang@22232`(地标) `13-cd_dufu@22292` `14-cd_global@25482` `15-cd_global@25737`(地标)。
（`cd_anshun` 导入后重拍会增加 `11-cd_anshun@18686` 地标机位 → 16 张，见 §8.1 终版清单。）

**v2 自检结论 / 遗留**

1. **街墙**：宽窄/锦里/九眼桥的 `old` 扫描带连排已可见（`07/08` 宽窄两侧旧铺面+招牌+竹林；`09/10` 锦里两侧旧街），核心区建筑立面贴人行道（11 m），比 v1 明显更「城区」。`642` 栋已在上限 650 内（余量仅 8；生成器 `D` 再上调即会超 650，见 §3 算术）。
2. **地标入画**：panda（`01` 广场+熊猫+牌坊+竹林）、chunxi（`03` 右侧 IFS 玻璃塔+低层）、kuanzhai（`07` 巷口在 73–129 m 前方，但被 11579–11634 的 old 带行道树部分遮挡）、jinli（`09` 牌坊在左前 51–102 m，被 gap 前 1–2 棵行道树部分遮挡）、tianfu（`05` 左侧塔楼在画面左缘被裁）、caotang（`12` 右侧竹林/茅屋前场 + 行道树）、global（`15` 右侧巨构立面+广场）。**未再迭代**：要完全露出巷口/牌坊需把 kuanzhai Gap 36→≈64、jinli Gap 35→≈48（让机位到地标之间的行道树也让位），属下一轮可选微调；本轮按 lead「不再迭代」收口。
3. **maxBuildMs 2575 ms**：宽窄/锦里两区的地标 GLB 在运行期仍是 715/771 个 StaticMeshComponent（`ShanhaiAssets` 导入按节点拆 mesh，join 的 13–26 mesh 未生效），首建 2.5 s；其余区 259–1484 ms。属已知问题（非 PASS 项），需 world-core 在导入侧合并或接受首建耗时。
4. **河面**：R1/R2/R3 三段河带与岸线已生成（`anshun` 桥跨水、`dufu` 左侧浣花溪、`panda` 北侧沙河溪流）；v2 图里水面仍受 world-core `M_Water` 修复进度影响（`11` 左侧河岸可见，水面发白问题由 world-core 统一修）。
5. **地标 GLB 版本**：v2 实跑用的是 `04:22–04:33` 导入的 R2 批（kuanzhai/panda/jinli/chunxi/dufu/global/tianfu）；`landmark-chengdu` 04:49 的最终 bbox 微调（chunxi 156.7×114.9、tianfu 170.4×164.1、anlan 148×127.3、global 230.7×206.9）与 v2 落位略有出入（chunxi/tianfu/anlan 稍宽/深），`Gap`/`Lat` 仍够用（前场留 9–13 m），若重导后差异大再微调；`cd_dufu` 04:29 更新版与 `cd_anlan_bridge` 04:35 修复版已导入。

### 8.1 终版重跑（04:49–04:51，world-core 04:48:12 二进制：全部 8 个成都 GLB R2 导入 + v2 inl + `d6ff7e8`）— **PASS (XL-A)**

日志 `artifacts/ue/cc-chengdu-final.log`；二进制 `wc-build.log` 04:48:12（Succeeded）；`[World][Auto] city tour chengdu: 16 data-driven spots`；0 Fatal / 0 Assertion / 0 Ensure / 0 Save failed（仅启动期 `HttpListener 127.0.0.1:8000` 被并行 UE 占用、EnhancedInput 的既有无关 Error）。

```
[World][Assert] city=chengdu roadKm=26.89 districts=8 buildings=642 scanned=197 towers=130 landmarks=8 (GLB placed=8 missing=0, need 8) stops=32/32 people=3916 vehicles=1141 lights=275 zonesBuilt=8 maxBuildMs=2952 | targets: road>=20km districts>=6 buildings 500-650 landmarks>=8 stops 25-40 => PASS (XL-A)
```

- **8/8 地标全部 placed**：`cd_panda`(544 parts) `cd_chunxi`(54) `cd_tianfu`(78) `cd_kuanzhai`(715) `cd_jinli`(771) `cd_anshun`(group=`landmark/chengdu/cd_anlan_bridge`, 68 parts) `cd_caotang`(group=`cd_dufu`, 133) `cd_global`(group=`cd_global_center`, 44)；missing=0。
- 终版每区构建 ms：panda 1726 / chunxi 778 / tianfu 943 / kuanzhai 2952 / jinli 1656 / anshun 565 / dufu 638 / global 456；`maxBuildMs=2952`（kuanzhai 715 parts；见遗留 3）。
- 终版截图（`artifacts/ue/ue-wc-chengdu-01..16`，04:49:25–04:51:07；旧 v1/v2 过期图已清）：
  `01-cd_panda@993`(地标) `02-cd_panda@1412`(街区) `03-cd_chunxi@4524`(地标) `04-cd_chunxi@4595` `05-cd_tianfu@8052`(地标) `06-cd_tianfu@8137` `07-cd_kuanzhai@11579`(地标) `08-cd_kuanzhai@11676` `09-cd_jinli@15138`(地标) `10-cd_jinli@15210` `11-cd_anshun@18686`(地标) `12-cd_anshun@18749` `13-cd_caotang@22232`(地标) `14-cd_dufu@22292` `15-cd_global@25482` `16-cd_global@25737`(地标)。
- 截图自检（终版）：`01` 熊猫广场+熊猫+牌坊+竹林入画；`03` 右侧 IFS 玻璃塔+低层+前场；`11` 安顺廊桥重檐亭顶在左上前景（被 HUD 左上角部分压住），桥体/河面在左侧；`12` 桥体紧贴左侧镜头（近景暗部）；`13` 草堂右侧竹林/茅屋前场；`16` 环球中心右侧巨构立面+广场。**未再迭代**（按 lead 收口）：宽窄/锦里巷口仍被 gap 前 1–2 棵行道树部分遮挡（要全露需 Gap 36→≈64 / 35→≈48）；天府双子塔在 `05` 左缘被裁；安顺桥最佳机位需更大 approach（公式 `S−(|Lat|+16)` 固定，桥中心天然在 62 m 前、50 m 左）。`maxBuildMs` 2952 同遗留 3。

### 8.2 新机位公式重跑（05:10–05:13，world-core 05:06:17 二进制 `85cfc6e`：机位 `S−max(45, 2|Lat|+20)`；无 build）

`artifacts/ue/cc-chengdu-final2.log`；**再次 PASS (XL-A)**，数值不变，仅 `maxBuildMs=4039`（机器并行负载波动）：
```
[World][Assert] city=chengdu roadKm=26.89 districts=8 buildings=642 scanned=197 towers=130 landmarks=8 (GLB placed=8 missing=0, need 8) stops=32/32 people=3916 vehicles=1141 lights=275 zonesBuilt=8 maxBuildMs=4039 | targets: road>=20km districts>=6 buildings 500-650 landmarks>=8 stops 25-40 => PASS (XL-A)
```
- 新 16 机位（`[World][Auto] city tour chengdu`）：`cd_panda@938` `cd_panda@1412` `cd_chunxi@4466` `cd_chunxi@4595` `cd_tianfu@7978` `cd_tianfu@8137` `cd_kuanzhai@11490` `cd_kuanzhai@11676` `cd_jinli@15073` `cd_jinli@15210` `cd_anshun@18635` `cd_anshun@18749` `cd_caotang@22184` `cd_dufu@22292` `cd_global@25482` `cd_global@25660`。
- 截图 `ue-wc-chengdu-01..16` 已全部刷新为 05:10:44–05:13:10 版（旧 04:49 版被覆盖）。
- 新公式效果（自检）：大 |Lat| 地标更靠前更居中但更远——kuanzhai approach 190 m（巷口 162 m 外，基本看不出 GLB，但 `07` 是两侧连续 old 街墙+秋树，街景观感好）、jinli 142 m（牌坊在 116 m 前偏左，小）、tianfu 160 m（双子塔在左中偏上，不再被裁）、anshun 114 m（桥中心 113 m 前/50 m 左，仍偏左）、global 166 m、panda 122 m、chunxi 128 m、caotang 108 m。**两套机位各有取舍**：旧公式 `S−(|Lat|+16)` 近景更突出 GLB 但大 Lat 易出画/被树挡；新公式 `S−max(45,2|Lat|+20)` 更居中但地标偏小。截图两版均已在 `artifacts/ue`（当前盘上为 05:10 新公式版；04:49 旧公式版已被覆盖，日志 `cc-chengdu-final.log` 保留）。
