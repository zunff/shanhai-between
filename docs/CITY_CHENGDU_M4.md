# CITY_CHENGDU_M4 — 成都 XL-A 城市内容（city-chengdu）

> 文件边界：本任务只改 `unreal/Source/Shanhai/ShanhaiCityRecipe_Chengdu.inl` + 本文档。生成器 `ShanhaiWorldGen.cpp`、机位 `ShanhaiWorldAuto.cpp`、玩法/市场表由 world-core / gameplay-core 维护。
> 配方落盘：`unreal/Source/Shanhai/ShanhaiCityRecipe_Chengdu.inl`（`ShanhaiBuildRecipeChengdu()`）。

## 1. 一句话

成都从 P1 原型（1.46 km / 3 街区 / 173 栋 / 8 地标挤在 1.3 km）扩到 **XL-A**：**26.89 km** 连续干道「天府大道 · 锦江绿道环线」，**8 个街区**（2.82–3.54 km/区）、**8 个真实地标**、**32 个停靠点**（旧 10 + 新 22）、2 段河带（锦江/府南河、浣花溪）、16 个路口、5 处 `old` 老街扫描带。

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

控制点由 `artifacts/chengdu_design/route.py` 生成并校验（Catmull-Rom 24 步/段复刻 `FShanhaiRoute`；曲率/自交/长度/街区边界全部脚本核对）；最终以 `[World][Assert] roadKm` 为准。

### 路线沿线（S 递增，由北向南）

`cd_panda` 北郊竹林（row 0，y=900，向西）→ 东回环 → `cd_chunxi` 春熙/太古里（row 1，y=0，向东）→ 西回环 → `cd_tianfu` 天府广场（row 2，y=−900，向西）→ 东回环 → `cd_kuanzhai` 宽窄/少城（row 3，y=−1800，向东）→ 西回环 → `cd_jinli` 锦里/武侯祠（row 4，y=−2700，向西）→ 东回环 → `cd_anshun` 安顺廊桥/九眼桥（row 5，y=−3600，向东，左侧锦江）→ 西回环 → `cd_dufu` 杜甫草堂/浣花溪（row 6，y=−4500，向西，左侧浣花溪）→ 东回环 → `cd_global` 环球中心/高新南（row 7，y=−5400，向东）→ 终点 `cd_warehouse`。

## 3. 街区（8 个，S 连续覆盖 `[0, 26886.1]`，末区 S1=26900 兜底）

| # | id | 名称 | S0–S1 (m) | 长 (km) | Theme | Density | Setback | H (m) | Skyline | LotGap | Ped | Veh | 地标 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `cd_panda` | 熊猫基地 · 北郊 | 0.0–2823.1 | 2.82 | mixed | 0.09 | 14.0 | 9–24 | 0.15 | 14 | 0.38 | 0.32 | cd_panda |
| 2 | `cd_chunxi` | 春熙路 · 太古里 | 2823.1–6366.2 | 3.54 | modern | 0.18 | 15.0 | 16–42 | 0.50 | 9 | 0.95 | 0.72 | cd_chunxi |
| 3 | `cd_tianfu` | 天府广场 · 盐市口 | 6366.2–9908.5 | 3.54 | modern | 0.17 | 15.0 | 16–44 | 0.50 | 9 | 0.92 | 0.68 | cd_tianfu |
| 4 | `cd_kuanzhai` | 宽窄巷子 · 少城 | 9908.5–13442.9 | 3.53 | mixed | 0.08 | 14.0 | 9–24 | 0.22 | 16 | 0.88 | 0.48 | cd_kuanzhai |
| 5 | `cd_jinli` | 锦里 · 武侯祠 | 13442.9–16977.6 | 3.53 | mixed | 0.08 | 14.0 | 9–22 | 0.20 | 16 | 0.85 | 0.48 | cd_jinli |
| 6 | `cd_anshun` | 安顺廊桥 · 九眼桥 | 16977.6–20519.9 | 3.54 | mixed | 0.11 | 14.0 | 11–30 | 0.34 | 11 | 0.82 | 0.58 | cd_anshun |
| 7 | `cd_dufu` | 杜甫草堂 · 浣花溪 | 20519.9–24063.1 | 3.54 | mixed | 0.07 | 14.0 | 8–20 | 0.15 | 18 | 0.55 | 0.36 | cd_caotang |
| 8 | `cd_global` | 环球中心 · 高新南 | 24063.1–26900.0 | 2.82 | modern | 0.16 | 15.5 | 18–46 | 0.50 | 9 | 0.82 | 0.68 | cd_global |

- 道路默认：`Theme=mixed / HalfWidth=8.6 / Sidewalk=5.0 / Lanes=4 / SpeedLimit=50 / BuildDensity=0.09 / MinH=9 / MaxH=24 / Setback=14.0 / Skyline=0.15 / LampSpacing=30 / TreeSpacing=13 / Ped=0.45 / Veh=0.40`；`Seed=20261224`。
- 塔楼预算 = `15 × Skyline × 区长km`（≤30/区）：panda 6 / chunxi 27 / tianfu 27 / kuanzhai 12 / jinli 11 / anshun 18 / dufu 8 / global 21（合计约 130，均 ≤30）。
- 低密绿化：熊猫基地/草堂区 Density 0.07–0.09 + LotGap 14–18 + 全城 `TreeSpacing=13 m`（含竹类行道树）；春熙/天府/环球为 `modern` 商圈高楼（街楼 16–46 m，塔楼 50–108 m）。

## 4. 地标（8 个，slug 全部保留）

`C.Landmarks` 全部 `CityFolder="chengdu"`、`Yaw=0`（自动面向道路）。别名映射在 `ShanhaiWorld.cpp::LandmarkAliases()`：`cd_anshun≈cd_anlan_bridge / cd_anshun_bridge / cd_anlan`、`cd_caotang≈cd_dufu`、`cd_global≈cd_global_center`。

| slug | 名称 | 街区 | S (m) | Lat | 侧 | Gap | Scale | 说明 |
|---|---|---|---|---|---|---|---|---|
| `cd_panda` | 熊猫基地 | cd_panda | 1059.9 | +62 | 右 | 54 | 1.00 | 北郊竹林低密段，入口前场停靠 `cd_panda_visitor` |
| `cd_chunxi` | 春熙路 · 太古里 | cd_chunxi | 4594.2 | +66 | 右 | 60 | 1.00 | 现代商圈；IFS 塔楼 + 爬墙熊猫 + 太古里低层 |
| `cd_tianfu` | 天府广场 · 双子塔 | cd_tianfu | 8137.5 | −74 | 左 | 68 | 0.90 | 广场后侧，双子塔 203 m→183 m |
| `cd_kuanzhai` | 宽窄巷子 | cd_kuanzhai | 11679.7 | +84 | 右 | 24 | 1.00 | 第 2 轮重做：X 36 × Y 130 窄巷纵深（长边垂直路、向街区内延伸 130 m），Gap 仅 24 |
| `cd_jinli` | 锦里 · 武侯祠 | cd_jinli | 15214.8 | −76 | 左 | 26 | 1.00 | 第 2 轮重做：X 40 × Y 110 牌坊+古街沿纵深，Gap 26 |
| `cd_anshun` | 安顺廊桥 · 九眼桥 | cd_anshun | 18748.6 | −70 | 左 | 66 | 0.85 | 横跨锦江水面（R1 Lat −50 W 48 → 水面 Lat −42…−98），Gap 66 |
| `cd_caotang` | 杜甫草堂 · 浣花溪 | cd_dufu | 22291.9 | +60 | 右 | 44 | 1.00 | 草堂园林（自带溪流/茅屋），左侧另有浣花溪河带 |
| `cd_global` | 环球中心 | cd_global | 25826.3 | +76 | 右 | 102 | 0.80 | 240×130×112 → 192×104×90，Gap 102 巨构让位 |

> 说明：`landmark-chengdu` 第 2 轮重做的目标 bbox：kuanzhai 36×130×11.5、panda 100×80×13、jinli 40×110×17、chunxi 110×85×96、tianfu 132×104×203、dufu 74×74×11.5、anlan 148×101×40、global 240×130×112。`Lat` 按「bbox 居中 + 正面贴人行道后 4–14 m」留足：street 楼（深 ≤15.6 m）与地标不重叠；地标侧 `Gap` 内不生成街楼/行道树。
> 旧初版 GLB 的 bbox 与第 2 轮不同（如旧 kuanzhai 140×58、旧 global 400×256、旧 tianfu 160 深）；本配方按**新 bbox** 设计，若盘上仍是旧版，地标会显得偏小/前场偏宽，但不会压路。

## 5. 停靠点（32 个，全部右侧 Lat>0）

旧 10 个 id 全保留（类型不变）：`cd_panda`(pickup) `cd_caotang`(delivery) `cd_ranch`(pickup) `cd_kuanzhai`(pickup) `cd_jinli`(delivery) `cd_anshun`(delivery) `cd_jiuyanqiao`(pickup) `cd_chunxi`(delivery) `cd_tianfu`(pickup) `cd_warehouse`(depot，终点 S=26774.8)。
新增 **22 个** `cd_*` id（见下表 ★）。`cd_ranch` / `cd_warehouse` 保留半径 20 / 22 m。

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

> 给 gameplay-core：`ShanhaiMarket.cpp::PoiTable()` 需补 22 个新 id 的中文名；`CityPoiOrder("chengdu")` 需改成上表 32 个按 S 升序（旧表 10 个的顺序已与 XL-A 的 S 不一致：`cd_caotang` 现在在最后 1/3、`cd_jiuyanqiao` 在 `cd_anshun` 之前等）。完整升序清单已 `send_message(gameplay-core)`。

## 6. 河带 / 路口 / 老街带

**河带（`C.Rivers`，左侧 Lat<0；`MkRiver(S0,S1,Lat,Width)`，水面 = Lat−Width … Lat+8）**

| # | 段 | S0–S1 (m) | Lat | Width | 水面 Lat 范围 | 地标/停靠 |
|---|---|---|---|---|---|---|
| R1 | 锦江 · 安顺廊桥—九眼桥—合江亭 | 18331.3–19529.7 | −50 | 48 | −98 … −42 | `cd_anshun`（Lat −70，Scale 0.85，桥跨水面）；`cd_hejiangting` / `cd_jiuyanqiao` / `cd_jiuyanqiao_bar` / `cd_jingjiang` 在右岸 |
| R2 | 浣花溪 · 杜甫草堂 | 22126.5–23125.4 | −38 | 28 | −66 … −30 | `cd_caotang` 在右岸（Lat +60）；`cd_huanhuaxi` 停靠右岸 |

两段都在对应 row 的左侧（row 5 东行→左侧=南；row 6 西行→左侧=北），互不重叠、不压右侧停靠位。

**路口 `C.Crossings`（16 个，每区 2 个；均落在长街上，避开回环/地标 Gap/老街带/停靠位）**：
`451.9, 1745.5, 3909.1, 5358.3, 7633.7, 8996.6, 11011.9, 12443.7, 14546.9, 15979.0, 18037.8, 19581.9, 21650.1, 23099.4, 25184.1, 26564.2`。

**老街扫描带 `C.ThemeBands`（`old`，Fab/Megascans S1–S3 连排；共约 1.16 km，均为单侧带，避开地标 Gap）**：

| 位置 | Side | S0–S1 (m) | 长度 | 主题 |
|---|---|---|---|---|
| 熊猫北郊 · 川西林盘 | 左 | 1319.9–1409.9 | 90 m | 竹林边林盘院落 |
| 宽窄巷子 · 右（地标侧） | 右 | 11439.7–11639.7 / 11709.7–11819.7 | 200 + 110 m | 宽窄巷子老街（地标前/后） |
| 宽窄巷子 · 左 | 左 | 11519.7–11639.7 | 120 m | 少城老街 |
| 锦里 · 左（地标侧） | 左 | 15056.8–15178.8 / 15249.8–15354.8 | 122 + 105 m | 锦里古街（地标前/后） |
| 锦里 · 右 | 右 | 15104.8–15214.8 | 110 m | 武侯祠对面老街 |
| 九眼桥 · 右 | 右 | 18803.6–18993.6 | 190 m | 九眼桥酒吧街 |
| 草堂 · 右 | 右 | 22131.9–22231.9 | 100 m | 草堂前川西院落 |

## 7. 主题 / 3 机制文案

- `Mechanics`（保留 3 机制名）：**川西平原绿道环线**（8 长街 + 7 个 R450 大回环 + 锦江/浣花溪绿道水带 + 河岸/园林段）、**川味美食专送**（春熙路小吃街 / 老码头火锅 / 太古里 / 宽窄巷子 / 锦里古街 / 鹤鸣茶社 / 九眼桥酒吧街 / 蓉城火锅仓 多停靠）、**熊猫文旅线**（熊猫基地游客中心 / 熊猫竹韵文创 / 宽窄巷子 / 锦里 / 杜甫草堂 / 浣花溪 / 环球中心 文旅停靠）。
- `Tagline`：天府之国 · 巴适慢生活；`PlayKm`：约 26.9 km · 8 街区 · 32 停靠点；`HeroLine`：从熊猫基地的竹林出发，穿过宽窄巷子与锦里，沿锦江夜色开进春熙路的灯火，直抵环球中心。
- `LocalCargo`：川味火锅 / 串串鲜配 / 盖碗茶 / 熊猫文创 / 早茶点心；`Blurb` 概述 8 街区与 3 机制；`SignSet=2`（火锅/生鲜/超市/咖啡/茶等川味招牌集）；`DefaultWeather=0`。

## 8. 实跑验收

构建：`Build.bat ShanhaiEditor Win64 Development -Project='C:\code\driver\unreal\Shanhai.uproject' -WaitMutex -FromMsBuild`
运行：`UnrealEditor.exe C:\code\driver\unreal\Shanhai.uproject -game -windowed -ResX=1440 -ResY=900 -nosplash -log -abslog=C:\code\driver\artifacts\ue\cc-chengdu.log -ShanhaiScript=chengdu -DisableAllScreenMessages`

（本节在实跑后填写：`[World][Assert]` 整行、build 日志、`[World][Build]` 每区楼数/塔数/耗时、截图清单、0 Fatal/Assertion/Ensure/Save failed 核对、已知问题。）
