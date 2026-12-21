# CITY_XIAN_M4 — 西安 XL-A 城市配方（city-xian）

> 文件：`unreal/Source/Shanhai/ShanhaiCityRecipe_Xian.inl`（唯一改动的源码；本文件为设计/数据表）
> 结构：**8 街区 / 24.77 km 连续样条 / 138 控制点 / 32 停靠点（31 城内 + 1 走廊宿主）/ 5 个城内真实地标 / 16 个路口 / 3 段河带**。
> 目标：`[World][Assert] city=xian ... => PASS (XL-A)`（roadKm≥20、districts≥6、buildings 250–400、landmarks placed≥5、stops 25–40）。
> 数据模型/生成器见 `docs/WORLD_CORE_NOTES.md` §1b/§4。

## 1. 路线（`C.Roads[0]` = `xa_changan_ave` "长安大道 · 环城八区"）

- 方向 `bExitDirection=false`（portal → hub）：**起点精确 = `(1450, 6000)`**（与 `ShanhaiCorridors.inl` 渝陕高速终点同点，C1 连续）；终点 `(818, 9785)` 为曲江出城段/长安物流园。
- 形态：入城 1.94 km 贝塞尔引道（向北出高速 → 右转上环城大道）接 **逆时针两圈大回环**（解析螺旋：圆心 `(3000, 8200)`，起始半径 1600 m，每圈外扩 560 m，1.65 圈，径向 4/9 瓣轻微摆动），穿行 高新 CBD → 城墙/永宁门 → 钟鼓楼 → 回民街 → 书院门/碑林 → 大雁塔/大唐不夜城 → 曲江池/芙蓉园 → 曲江中心仓。
- 控制点：138 个（≈180 m 间距，Catmull-Rom 2 m 等弧长采样后 **计算路长 24 768 m**）。
- 平顺/避让（Python 复刻 `FShanhaiRoute::Build` 校验）：**最小曲率半径 ≈180 m**（≥60 m 要求）；自交/近距 ≤ 275 m 内无重叠（相邻回环间距 560 m ± 摆动）；**与渝陕走廊折线最小间距 ≈223 m**（在 S≈220 入城引道处，其余 > 400 m；螺旋圆心放在走廊东北侧，避免内圈擦到渝陕高速）。
- 路宽：HalfWidth 8.6 / Sidewalk 5.2 / 4 车道 / 限速 40 km/h（古城慢行）。道路级默认：tang、BuildDensity 0.38、MinH 8 / MaxH 20、Setback 14.1、Skyline 0.25、Lamp 28 m、Tree 16 m、Ped 0.6、Veh 0.32。

## 2. 街区（`C.Districts`，8 个，S 连续覆盖 `[0, 24768]`，每区 2.97–3.20 km = 一个 zone）

| # | id | 名称 | S0–S1 (m) | 长度 | Theme | Dens | Setback | MinH–MaxH | Skyline | LotGap | Ped | Veh | 预测建筑 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `xa_gaoxin` | 高新 · 入城现代段 | 0–3000 | 3.00 km | modern | 0.095 | 15.2 | 14–48 | 0.48 | 8 | 0.55 | 0.45 | 35 |
| 2 | `xa_yongning` | 城墙 · 永宁门 | 3000–6100 | 3.10 km | tang | 0.130 | 14.6 | 8–18 | 0.16 | 8 | 0.65 | 0.35 | 32 |
| 3 | `xa_zhonglou` | 钟楼 · 鼓楼 | 6100–9200 | 3.10 km | tang | 0.095 | 14.1 | 9–20 | 0.22 | 8 | 0.80 | 0.35 | 43 |
| 4 | `xa_huimin` | 回民街 · 钟鼓楼夜市 | 9200–12400 | 3.20 km | tang + old 带 | 0.028 | 14.0 | 8–17 | 0.08 | 3 | 0.85 | 0.22 | 82 (65 扫描) |
| 5 | `xa_shuyuan` | 书院门 · 碑林 | 12400–15600 | 3.20 km | tang + old 带 | 0.045 | 14.0 | 8–18 | 0.16 | 4 | 0.70 | 0.30 | 65 (38 扫描) |
| 6 | `xa_dayanta` | 大雁塔 · 大唐不夜城 | 15600–18800 | 3.20 km | modern + tang 带 | 0.085 | 15.0 | 10–32 | 0.32 | 8 | 0.80 | 0.30 | 42 |
| 7 | `xa_qujiang` | 曲江池 · 大唐芙蓉园 | 18800–21800 | 3.00 km | mixed | 0.085 | 15.0 | 10–30 | 0.26 | 8 | 0.65 | 0.30 | 27 |
| 8 | `xa_qujiang_hub` | 曲江 · 出城段/中心仓 | 21800–24768 | 2.97 km | modern | 0.085 | 15.0 | 10–30 | 0.26 | 8 | 0.45 | 0.35 | 31 |

- 主题带 `C.ThemeBands`（覆盖 district Theme）：
  - `+1 11350–11900 old`、`-1 11500–11700 old`（回民街夜市扫描老街，跨 `xa_huimin` 地标让位）
  - `+1 14400–14800 old`（书院门扫描老街）
  - `-1 17650–18500 tang`（大雁塔唐灯带）、`+1 18300–18950 tang`（大唐不夜城唐灯带，跨 18800 区界到曲江）
- 塔楼预算 = clamp(round(15 × Skyline × 区长 km), 0, 30)：D1 22 / D2 7 / D3 10 / D4 4(实 1–3) / D5 8 / D6 15 / D7 12 / D8 12，**各区 ≤30**；D1/D6/D7/D8 为 modern/mixed 玻璃/公寓塔（46–108 m），D2–D5 只出 tang 低层塔（26–44 m，chance 0.16）。

## 3. 地标（`C.Landmarks`，5 个城内 + 走廊兵马俑）

> GLB：`public/models/landmarks/xian/<slug>.glb`（见 `public/models/landmarks/xian/manifest.json`；导入由 world-core/lead 负责）。
> `xa_bingmayong`（兵马俑）由渝陕走廊临潼服务区宿主（`ShanhaiCorridors.inl` `cor_lintong_terracotta` / 停靠点 `cor_yushan_lintong`），**不在城市 inl 登记**；`LmTargetX(xian)=5`（world-core e4911b2）。

| slug | 名称 | S | Lat | Yaw | Gap | Scale | GLB bbox (X×D×H m) | 落位说明 |
|---|---|---|---|---|---|---|---|---|
| `xa_yongningmen` | 西安城墙 · 永宁门 | 5200 | **+90** | 0 | 170 | 1.0 | 340×150×35.9 | 右侧（外圈）沿街 340 m 城墙 + 城楼/瓮城/护城河；正面朝路，前缘距中心线 15 m（贴人行道外缘）；让位 ±170 m。别名 `xa_citywall`。 |
| `xa_zhonglou` | 钟楼 | 7900 | **+80** | 0 | 64 | 1.0 | 127×127×36.3 | 右侧；含 63.5 m 半径环岛铺地，外缘距中心线 16.5 m（略压人行道 2.7 m，不占车道）；让位 ±64 m。别名 `xa_bell_drum_tower`。 |
| `xa_gulou` | 鼓楼 | 8500 | **+86** | 0 | 73 | 1.0 | 144×144×36.5 | 右侧；环岛外缘距中心线 14 m；让位 ±73 m。别名 `xa_drum_tower` / `xa_drumtower`。 |
| `xa_huiminjie` | 回民街 · 钟鼓楼夜市 | 11650 | **+31** | 0 | 62 | 1.0 | ~120×28×13（待 GLB） | 右侧，110 m 扫描老街段中点；正面朝路，前缘约 17 m；让位 ±62 m。 |
| `xa_dayanta` | 大雁塔 | 18350 | **−68** | 0 | 63 | 1.0 | 124×104×66.0 | 左侧（内圈）；前广场 52 m 深朝路，前缘距中心线 16 m；让位 ±63 m。别名 `xa_giant_pagoda`。 |

- **发现半径**：`MkLm` 默认 `DiscoverRadius=60` 对 68–90 m 外的前广场地标够不到，inl 里统一 `L.DiscoverRadius = max(60, |Lat|+28)` → yongningmen 118 / zhonglou 108 / gulou 114 / huiminjie 60 / dayanta 96 m。
- 地标间距离：yongningmen(5200) 与 zhonglou(7900) 相距 2.7 km；zhonglou↔gulou 600 m（gap 137 < 600）；huiminjie 与两端 > 1.5 km；dayanta(18350) 与 nearest 其它地标 > 5 km。**无地标让位重叠**；地标让位与路口/停靠不冲突（见 §4/§5 校验）。
- `xa_datangu`（大唐不夜城）**未**登记为地标（无 GLB；lead 决策：城内 5 地标）；其夜游氛围由 `+1 18300–18950 tang` 唐灯带 + `xa_datangu` 停靠点承担。

## 4. 河带 / 路口

- `C.Rivers`（左侧 Lat<0；world-core e4911b2 起河带内左侧不再生成街楼/塔楼）：
  - 护城河（永宁门段）：`S 3020–4880, Lat −58, Width 16` + `S 5380–6090, Lat −58, Width 16` —— 两段夹住 340 m 城墙地标位（5030–5370）；城墙 GLB 自带正面护城河，左岸另成环城水带。
  - 曲江池 / 芙蓉湖：`S 20950–22750, Lat −70, Width 90`（跨 `xa_qujiang`/`xa_qujiang_hub` 区界，左岸大水面 + 36 m 滨水岸）。
- `C.Crossings`（16 个）：`800, 2100, 4200, 5700, 7250, 8150, 9750, 12300, 13550, 15250, 16600, 17900, 19550, 20450, 22000, 23200`
  分布 D1 2 / D2 2 / D3 2 / D4 2 / D5 2 / D6 2 / D7 2 / D8 2；与停靠点、地标让位、主题带边界最小间距 ≥40 m（已脚本校验）。

## 5. 停靠点（`C.Stops`，32 个 = 保留 8 旧 id + 24 新 id；全部 Lat>0）

**新增 POI id（24 个，`xa_*`）**：
`xa_gaoxinlu`, `xa_kejilu`, `xa_jinyelu`, `xa_gaoxinqu`, `xa_nanmen`, `xa_changlemen`, `xa_hepingmen`, `xa_beiyuanmen`, `xa_hanguangmen`, `xa_sajinqiao`, `xa_yuxiangmen`, `xa_dapiyuan`, `xa_qiaozi`, `xa_defuxiang`, `xa_xiaoyanta`, `xa_shuyuanmen`, `xa_beilin`, `xa_wenchangmen`, `xa_shaanxi_museum`, `xa_daciensi`, `xa_dayanwest`, `xa_qujiangchi`, `xa_datangfurongyuan`, `xa_qujiang`

**保留旧 id（8）**：`xa_yongningmen`, `xa_zhonglou`, `xa_gulou`, `xa_huiminjie`, `xa_dayanta`, `xa_datangu`, `xa_warehouse`(depot，城市模式终点/DropStopId)，`xa_linTong`（走廊临潼宿主 id，`S=3708` 仅占位，生成器对 xian 跳过；实际临潼停靠为走廊 `cor_yushan_lintong`）。

| # | id | 名称 | 类型 | S | 区 | 地标 | 新/旧 |
|---|---|---|---|---|---|---|---|
| 1 | `xa_gaoxinlu` | 高新路 · 科技园 | pickup | 430 | xa_gaoxin | | 新 |
| 2 | `xa_kejilu` | 科技路 · 软件园 | delivery | 1180 | xa_gaoxin | | 新 |
| 3 | `xa_jinyelu` | 锦业路 · 金融中心 | pickup | 1980 | xa_gaoxin | | 新 |
| 4 | `xa_gaoxinqu` | 高新 · 创业街区 | service | 2740 | xa_gaoxin | | 新 |
| 5 | `xa_yongningmen` | 永宁门 · 城墙 | delivery | 5010 | xa_yongning | xa_yongningmen | 旧 |
| 6 | `xa_nanmen` | 南门 · 环城公园 | pickup | 5520 | xa_yongning | | 新 |
| 7 | `xa_changlemen` | 长乐门 · 东门 | delivery | 5880 | xa_yongning | | 新 |
| 8 | `xa_hepingmen` | 和平门 · 顺城巷 | pickup | 6350 | xa_zhonglou | | 新 |
| 9 | `xa_zhonglou` | 钟楼 | pickup | 7885 | xa_zhonglou | xa_zhonglou | 旧 |
| 10 | `xa_gulou` | 鼓楼 | delivery | 8480 | xa_zhonglou | xa_gulou | 旧 |
| 11 | `xa_beiyuanmen` | 北院门 · 回坊牌楼 | pickup | 8850 | xa_zhonglou | | 新 |
| 12 | `xa_hanguangmen` | 含光门 · 城墙遗址 | delivery | 9120 | xa_zhonglou | | 新 |
| 13 | `xa_sajinqiao` | 洒金桥 · 美食街 | pickup | 9450 | xa_huimin | | 新 |
| 14 | `xa_yuxiangmen` | 玉祥门 · 城墙西 | delivery | 9950 | xa_huimin | | 新 |
| 15 | `xa_dapiyuan` | 大皮院 · 回坊 | pickup | 10550 | xa_huimin | | 新 |
| 16 | `xa_qiaozi` | 桥梓口 · 回坊西 | delivery | 11050 | xa_huimin | | 新 |
| 17 | `xa_huiminjie` | 回民街 · 钟鼓楼夜市 | pickup | 11660 | xa_huimin | xa_huiminjie | 旧 |
| 18 | `xa_defuxiang` | 德福巷 · 咖啡街 | delivery | 12100 | xa_huimin | | 新 |
| 19 | `xa_xiaoyanta` | 小雁塔 · 西安博物院 | landmark | 13000 | xa_shuyuan | | 新 |
| 20 | `xa_shuyuanmen` | 书院门 · 古文化街 | pickup | 14680 | xa_shuyuan | | 新 |
| 21 | `xa_beilin` | 西安碑林博物馆 | delivery | 15050 | xa_shuyuan | | 新 |
| 22 | `xa_wenchangmen` | 文昌门 · 城墙南 | pickup | 15400 | xa_shuyuan | | 新 |
| 23 | `xa_shaanxi_museum` | 陕西历史博物馆 | pickup | 17000 | xa_dayanta | | 新 |
| 24 | `xa_daciensi` | 大慈恩寺 | delivery | 17450 | xa_dayanta | | 新 |
| 25 | `xa_dayanta` | 大雁塔 · 北广场 | delivery | 18330 | xa_dayanta | xa_dayanta | 旧 |
| 26 | `xa_datangu` | 大唐不夜城 | pickup | 18720 | xa_dayanta | | 旧 |
| 27 | `xa_dayanwest` | 大雁塔西 · 音乐喷泉 | delivery | 19100 | xa_qujiang | | 新 |
| 28 | `xa_qujiangchi` | 曲江池遗址公园 | pickup | 20850 | xa_qujiang | | 新 |
| 29 | `xa_datangfurongyuan` | 大唐芙蓉园 | landmark | 21450 | xa_qujiang | | 新 |
| 30 | `xa_qujiang` | 曲江新区 · 创意谷 | delivery | 22150 | xa_qujiang_hub | | 新 |
| 31 | `xa_warehouse` | 长安物流园 | depot | 24670 (Lat 12.2, R22) | xa_qujiang_hub | | 旧 |
| 32 | `xa_linTong` | 临潼 · 兵马俑 | landmark | 3708（仅占位/城内外跳过） | — | xa_bingmayong | 旧 |

- `StartStopId = xa_gaoxinlu`（距出生点 S=24 最近）；`HubStopId = DropStopId = xa_warehouse`；`SpawnS = 24`。
- 停靠点间距 230–700 m，均在右侧路缘；与路口/地标让位无重叠。**给 gameplay-core**：新 24 个 id 可直接用于合同/探索/多停靠（它们在 `CityPois` 中按 S 升序；`xa_datangu` 仍可用作夜游停靠，`xa_linTong` 城内不生成，临潼请用 `cor_yushan_lintong`）。

## 6. 主题 / 文案（保留 3 机制名）

- `Mechanics = { "古城墙环线", "文物易碎专运", "文旅夜游线" }`（名称不变）。
- `LocalCargo = { "兵马俑文创", "腊汁肉夹馍", "凉皮", "文物复刻", "泾阳茯茶", "临潼石榴" }`。
- `Tagline = "十三朝古都 · 城墙与钟鼓楼"`；`PlayKm = "约 24.8 km · 八区环城"`；`HeroLine` / `Blurb` 更新为八区环城内容；`Seed = 20261223`（稳定）；`DefaultWeather = 0`（黄昏暖光，红灯笼/唐灯可见）；`SignSet = 1`。
- 体验：D2 城墙+护城河环段（慢行 40 km/h）→ D3 钟鼓楼环岛双地标 → D4 回民街扫描老街夜市长带（夜市多停靠：洒金桥/大皮院/桥梓口/回民街/德福巷）→ D5 书院门·碑林扫描古街（文物易碎专运：小雁塔/碑林/陕历博/大慈恩寺）→ D6 大雁塔+大唐不夜城唐灯夜游带 → D7 曲江池水景 → D8 中心仓终点。

## 7. 规模预测 / 实测

Python 复刻 `FShanhaiWorldGen::BuildCityLots`（含 `FRandomStream`、`DressMint`/`PlaceScanned` RNG、路口/地标让位、河带左侧禁建；P1 旧 inl 校验 scanned=29 精确吻合、buildings 154 vs 记录 159 ≈ +3%）预测：

| 区 | 建筑 | 扫描 | 塔楼/预算 |
|---|---|---|---|
| xa_gaoxin | 35 | 0 | 22/22 |
| xa_yongning | 32 | 0 | 7/7 |
| xa_zhonglou | 43 | 0 | 10/10 |
| xa_huimin | 82 | 65 | 1–3/4 |
| xa_shuyuan | 65 | 38 | 8/8 |
| xa_dayanta | 42 | 0 | 15/15 |
| xa_qujiang | 27 | 0 | 12/12 |
| xa_qujiang_hub | 31 | 0 | 12/12 |
| **合计** | **357** | **103** | **87** |

- 目标：buildings 250–400（357 ±5% 安全）、stops 32（25–40）、road 24.77 km、districts 8、landmarks placed 5（需导入 `xa_yongningmen` / `xa_zhonglou` / `xa_gulou` / `xa_huiminjie` + 已有 `xa_giant_pagoda`→`xa_dayanta`）。
- 缺件时 `missing` 如实计数，`PASS` 需 placed=5：`xa_huiminjie.glb` 由 landmark-xian 交付；导入由 lead/world-core 执行（`SHANHAI_IMPORT_ONLY=landmark`）。

### 实跑记录（待填）

- 首次 build/run：待 world-core 导入西安地标 + `-ShanhaiScript=xian` 实跑后回填 `[World][Assert]` 整行、`[World][Auto] city tour xian` 机位列表、maxBuildMs、截图 `artifacts/ue/ue-wc-xian-*.png`。

## 8. 机位/断言对齐（给 world-core / lead）

world-core `e4911b2` 的 `BuildCityTourSpots` 按 recipe 自动生成机位（每区 `S0+110` 一枪 + 每个已导入 GLB 的地标 `S−12` 一枪，按 S 升序单向前进）：
`xian` 机位序列（5 个 GLB 全部导入时）：`xa_gaoxin@110 → xa_yongning@3110 → xa_yongningmen@5188 → xa_zhonglou@6210 → xa_zhonglou@7888 → xa_gulou@8488 → xa_huimin@9310 → xa_huiminjie@11638 → xa_shuyuan@12510 → xa_dayanta@15710 → xa_dayanta@18338 → xa_qujiang@18910 → xa_qujiang_hub@21910`。
- 各区 1–2 枪，单向前进、每 zone 只 build 一次（Stats 按 `bStatsCounted` 去重）；末区 `xa_qujiang_hub@21910` 之后即结束 → 8 区全部 build，断言可统计全部建筑/地标/停靠。
- 注意：`-ShanhaiScript=world` 只进 `xian/yongningmen@5188` 与 `xian/dayanta@18338` 两个点（只覆盖 D2/D6 附近 zone），其 xian 行不一定能到 250 栋；**西安城市验收以 `-ShanhaiScript=xian` 为准**。
- 数据（供机位/探索对齐）：5 地标 S/Lat；8 区 S 区间；新增 24 POI id 见上。

## 9. 已知问题 / 待办

- `xa_huiminjie.glb` 待 landmark-xian 交付（约 120×28×13 m，主 slug `xa_huiminjie`，别名 `xa_muslim_street`）；若交付时 bbox 差异大，微调 `Lat`（当前 +31，前缘约 17 m）与 `Gap`（62）。
- 钟鼓楼第 2 轮重做已 PASS，bbox 可能 ±2–3 m（台基 35×35 / 52×38，环岛 ~127/144）；当前 Lat/Gap 留 2–3 m 余量，重导后按实拍微调。
- `maxBuildMs`、`people/vehicles/lights`、单区构建耗时待实跑回填；预计每区 3.0–3.2 km，建筑 27–82 栋/区。
- `world` 脚本 xian 断言覆盖不全（见 §8），非本 inl 问题。
- 河带左侧禁建（world-core e4911b2）已计入建筑预测；D2 左岸为护城河+草岸（无街楼），右岸城墙+唐风街楼。
