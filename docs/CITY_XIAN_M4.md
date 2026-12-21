# CITY_XIAN_M4 — 西安 XL-A 城市配方（city-xian）

> 文件：`unreal/Source/Shanhai/ShanhaiCityRecipe_Xian.inl`（唯一改动的源码；本文件为设计/数据表）
> 结构：**8 街区 / 24.77 km 连续样条 / 138 控制点 / 32 停靠点（31 城内 + 1 走廊宿主）/ 5 个城内真实地标 / 16 个路口 / 3 段河带**。
> 目标：`[World][Assert] city=xian ... => PASS (XL-A)`（roadKm≥20、districts≥6、buildings 250–650、landmarks placed≥5、stops 25–40）。
> 数据模型/生成器见 `docs/WORLD_CORE_NOTES.md` §1b/§4。**轮次**：`2d9271b` 首版（354 栋）→ `33f01b8` 字面量修复 → `91caf33` 观感轮 → `5f6a55a` 采纳 front-edge `xa_huiminjie`（Lat +15.5）→ **最终实测 `cx-xian3`：PASS（556 栋 / 147 扫描 / 98 塔 / 5 地标 / 32 停靠）**。`c1ed1e2`（大雁塔移右）已 `924f2b0` revert，源码最终 = 大雁塔 Lat −62。

## 1. 路线（`C.Roads[0]` = `xa_changan_ave` "长安大道 · 环城八区"）

- 方向 `bExitDirection=false`（portal → hub）：**起点精确 = `(1450, 6000)`**（与 `ShanhaiCorridors.inl` 渝陕高速终点同点，C1 连续）；终点 `(818, 9785)` 为曲江出城段/长安物流园。
- 形态：入城 1.94 km 贝塞尔引道（向北出高速 → 右转上环城大道）接 **逆时针 1.65 圈大回环**（解析螺旋：圆心 `(3000, 8200)`，起始半径 1600 m，每圈外扩 560 m，径向 4/9 瓣轻微摆动），穿行 高新 CBD → 城墙/永宁门 → 钟鼓楼 → 回民街 → 书院门/碑林 → 大雁塔/大唐不夜城 → 曲江池/芙蓉园 → 曲江中心仓。
- 控制点：138 个（≈180 m 间距，Catmull-Rom 2 m 等弧长采样后 **计算路长 24 768 m**）。
- 平顺/避让（Python 复刻 `FShanhaiRoute::Build` 校验）：**最小曲率半径 ≈181 m**（≥60 m 要求）；自交/近距 ≤ 275 m 内无重叠（相邻回环间距 560 m ± 摆动）；**与渝陕走廊折线最小间距 ≈223 m**（在 S≈220 入城引道处，其余 > 400 m；螺旋圆心放在走廊东北侧，避免内圈擦到渝陕高速）。
- 路宽：HalfWidth 8.6 / Sidewalk 5.2 / 4 车道 / 限速 40 km/h（古城慢行）。道路级默认：tang、BuildDensity 0.38、MinH 8 / MaxH 20、Setback 14.1、Skyline 0.25、Lamp 28 m、Tree 16 m、Ped 0.6、Veh 0.32。

## 2. 街区（`C.Districts`，8 个，S 连续覆盖 `[0, 24768]`，每区 2.97–3.20 km = 一个 zone）

| # | id | 名称 | S0–S1 (m) | 长度 | Theme | Dens | Setback | MinH–MaxH | Skyline | LotGap | Ped | Veh | 预测建筑 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `xa_gaoxin` | 高新 · 入城现代段 | 0–3000 | 3.00 km | modern | 0.140 | 12.8 | 14–48 | 0.56 | 6 | 0.55 | 0.45 | 59 |
| 2 | `xa_yongning` | 城墙 · 永宁门 | 3000–6100 | 3.10 km | tang | 0.190 | 12.2 | 8–18 | 0.16 | 5 | 0.65 | 0.35 | 56 |
| 3 | `xa_zhonglou` | 钟楼 · 鼓楼 | 6100–9200 | 3.10 km | tang | 0.115 | 11.2 | 9–20 | 0.22 | 5 | 0.80 | 0.35 | 70 |
| 4 | `xa_huimin` | 回民街 · 钟鼓楼夜市 | 9200–12400 | 3.20 km | tang + old 带 | 0.045 | 11.0 | 8–17 | 0.08 | 2 | 0.85 | 0.22 | 116 (88 扫描) |
| 5 | `xa_shuyuan` | 书院门 · 碑林 | 12400–15600 | 3.20 km | tang + old 带 | 0.060 | 11.2 | 8–18 | 0.16 | 2 | 0.70 | 0.30 | 102 (58 扫描) |
| 6 | `xa_dayanta` | 大雁塔 · 大唐不夜城 | 15600–18800 | 3.20 km | modern + tang 带 | 0.115 | 11.6 | 10–32 | 0.36 | 5 | 0.80 | 0.30 | 63 |
| 7 | `xa_qujiang` | 曲江池 · 大唐芙蓉园 | 18800–21800 | 3.00 km | mixed | 0.130 | 12.8 | 10–30 | 0.30 | 5 | 0.65 | 0.30 | 47 |
| 8 | `xa_qujiang_hub` | 曲江 · 出城段/中心仓 | 21800–24768 | 2.97 km | modern | 0.115 | 12.8 | 10–30 | 0.30 | 5 | 0.45 | 0.35 | 55 |

- 主题带 `C.ThemeBands`（覆盖 district Theme）：
  - `+1 11300–11900 old`、`-1 11450–11700 old`（回民街扫描老街 ≈ 600 + 250 m，跨 `xa_huiminjie` 牌坊口）
  - `+1 14350–14850 old`（书院门扫描老街 500 m）
  - `-1 17650–18500 tang`（大雁塔唐灯带）、`+1 18300–18950 tang`（大唐不夜城唐灯带，跨 18800 区界到曲江）
  - old 带合计 1.5 km（扣除牌坊/路口让位后有效连排 ≈1.3 km），扫描屋 146 栋。
- 塔楼预算 = clamp(round(15 × Skyline × 区长 km), 0, 30)：D1 25 / D2 7 / D3 10 / D4 4 / D5 8 / D6 17 / D7 14 / D8 13，**各区 ≤30**（合计预算 98，实际 98）；D1/D6/D7/D8 为 modern/mixed 玻璃/公寓塔（46–108 m），D2–D5 只出 tang 低层塔（26–44 m，chance 0.16）。
- 观感轮调整（`91caf33`）：核心区 Setback 11.0–11.6（立面贴近人行道，树/灯/停靠/竖招仍位于立面前 1–2 m）、BuildDensity 上调、LotGap 2–5；外围 modern/mixed 12.8。区分说明：生成器 `BuildDensity` 语义是「每次 5 m 步进尝试的建成概率」——实测/模型标定为 `Dens 0.14 → ≈20 栋/km（双向）`，与 lead 口径「Density 0.8–0.95」数值不同但**目标建筑数 450–600 已达成**（预测 568 栋）。若真用 Dens 0.8–0.95，本 24.8 km 路会生成 ~2000+ 栋，远超 cap 650 且单 zone 构建 >2 s，故按目标建筑数校准。

## 3. 地标（`C.Landmarks`，5 个城内 + 走廊兵马俑）

> GLB：`public/models/landmarks/xian/<slug>.glb`（2026-12-22 04:03 由 world-core 导入：`xa_yongningmen/xa_zhonglou/xa_gulou/xa_huiminjie/xa_dayanta` + 旧别名 `xa_giant_pagoda`）。
> `xa_bingmayong`（兵马俑）由渝陕走廊临潼服务区宿主（`ShanhaiCorridors.inl` `cor_lintong_terracotta` / 停靠点 `cor_yushan_lintong`），**不在城市 inl 登记**；`LmTargetX(xian)=5`（world-core e4911b2）。

| slug | 名称 | S | Lat | Yaw | Gap | Scale | 实测 GLB bbox X×深×高 (m) | 落位说明 |
|---|---|---|---|---|---|---|---|---|
| `xa_yongningmen` | 西安城墙 · 永宁门 | 5200 | **+89** | 0 | 170 | 1.0 | 340×150×35.9 | 右侧（外圈）沿街 340 m 城墙 + 城楼/瓮城/护城河；+Y 正面（城楼/前广场）朝路，前缘距中线 14.0 m（贴人行道外缘）；让位 ±170 m。别名 `xa_citywall`。 |
| `xa_zhonglou` | 钟楼 | 7900 | **+74** | 0 | 68 | 1.0 | 125×125×36.4 | 右侧；含半径 62.5 m 环岛铺地，环岛缘距中线 11.5 m（压人行道 2.3 m，不占 8.6 m 车道）；让位 ±68 m。别名 `xa_bell_drum_tower`。 |
| `xa_gulou` | 鼓楼 | 8500 | **+82** | 0 | 76 | 1.0 | 146×146×36.6 | 右侧；环岛缘距中线 9.0 m（仅压人行道 4.8 m，不占车道）；让位 ±76 m。别名 `xa_drum_tower`/`xa_drumtower`。 |
| `xa_huiminjie` | 回民街 · 钟鼓楼夜市 | 11650 | **+15.5** | 0 | 46 | 1.0 | **36 宽 × 98 深 × 12.3**（front-edge 原点） | 右侧；**原点 = 回民街牌坊前缘**，几何沿 −Y 向街区纵深伸 98 m；Lat +15.5 → 原点距中线 15.5 m（人行道外缘 +1.7 m），街段体块 Lat 15.5–113.5、S 11632–11668，**不跨路/不压人行道**；Gap ±46 m 防邻塔撞入街段。 |
| `xa_dayanta` | 大雁塔 | 18350 | **−62** | 0 | 65 | 1.0 | 124×104×66.0 | 左侧（内圈）；前广场（104 m 深的一半 52 m）朝路，前缘距中线 10.0 m（压人行道 3.8 m，不占车道）；让位 ±65 m。别名 `xa_giant_pagoda`。 |

- **回民街落位修正（重要）**：`xa_huiminjie.glb` 并非「沿路 110 m」：首版（居中原点）实际 **X=36 宽、Y 深=112 m**（牌坊在 +Y 端），首版 `Lat=+31` 时体块从 Lat −25 横跨整条车道 → 机位被压进街段几何（`ue-wc-xian-08` 全黑绿）。landmark-xian 第 2 轮改为 **front-edge 原点、裁短至 98 m**（原点=牌坊前缘，几何沿 −Y 延伸）；inl 按新规范 **`Lat=+15.5 / Gap=46 / Yaw=0`** → 牌坊立在右侧人行道外缘，98 m 街段向右后方纵深展开，不占任何车道/人行道；机位改到地标前 ~86 m 后，08 图完整拍到「回民街」牌坊 + 街段 + 左侧扫描老街。
- **发现半径**：`MkLm` 默认 `DiscoverRadius=60` 对 62–89 m 外的前广场地标够不到，inl 里统一 `L.DiscoverRadius = max(60, |Lat|+28)` → yongningmen 117 / zhonglou 102 / gulou 110 / huiminjie 98 / dayanta 90 m（`ComposeWorldRoute` 用 `M.Radius = L.DiscoverRadius`）。
- 地标让位无重叠：yongningmen(5200)↔zhonglou(7900) 2.7 km；zhonglou↔gulou 600 m（Gap 68+76=144 < 600）；huiminjie 11650 距两端 > 1.8 km；dayanta 18350 距其它 > 5 km；与路口/停靠无冲突。
- `xa_datangu`（大唐不夜城）**未**登记为地标（无 GLB；lead 决策：城内 5 地标）；夜游氛围由 `+1 18300–18950 tang` 唐灯带 + `xa_datangu` 停靠点承担。

## 4. 河带 / 路口

- `C.Rivers`（左侧 Lat<0；world-core e4911b2 起河带内左侧不再生成街楼/塔楼）：
  - 护城河（永宁门段）：`S 3020–4880, Lat −58, Width 16` + `S 5380–6090, Lat −58, Width 16` —— 两段夹住 340 m 城墙地标位（5030–5370）；城墙 GLB 自带正面护城河，左岸另成环城水带；城墙地标对侧（左岸 4880–5380 缺口段）保留唐风街楼，避免"两侧全空"。
  - 曲江池 / 芙蓉湖：`S 20950–22750, Lat −70, Width 90`（跨 `xa_qujiang`/`xa_qujiang_hub` 区界，左岸大水面 + 36 m 滨水岸）。
- `C.Crossings`（16 个）：`800, 2100, 4200, 5700, 7250, 8150, 9750, 12300, 13550, 15250, 16600, 17900, 19550, 20450, 22000, 23200`
  分布 D1 2 / D2 2 / D3 2 / D4 2 / D5 2 / D6 2 / D7 2 / D8 2；与停靠点、地标让位、主题带边界最小间距 ≥40 m（已脚本校验）。

## 5. 停靠点（`C.Stops`，32 个 = 保留 8 旧 id + 24 新 id；全部 Lat>0）

**新增 POI id（24 个，`xa_*`）**：
`xa_gaoxinlu`, `xa_kejilu`, `xa_jinyelu`, `xa_gaoxinqu`, `xa_nanmen`, `xa_changlemen`, `xa_hepingmen`, `xa_beiyuanmen`, `xa_hanguangmen`, `xa_sajinqiao`, `xa_yuxiangmen`, `xa_dapiyuan`, `xa_qiaozi`, `xa_defuxiang`, `xa_xiaoyanta`, `xa_shuyuanmen`, `xa_beilin`, `xa_wenchangmen`, `xa_shaanxi_museum`, `xa_daciensi`, `xa_dayanwest`, `xa_qujiangchi`, `xa_datangfurongyuan`, `xa_qujiang`

**保留旧 id（8）**：`xa_yongningmen`, `xa_zhonglou`, `xa_gulou`, `xa_huiminjie`, `xa_dayanta`, `xa_datangu`, `xa_warehouse`(depot，城市模式终点/DropStopId)，`xa_linTong`（走廊临潼宿主 id，`S=3708` 仅占位，生成器对 xian 跳过；实际临潼停靠为走廊 `cor_yushan_lintong`；gameplay-core `596d0da` 已把 xa_linTong 从 CityPoiOrder 排除）。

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
| 32 | `xa_linTong` | 临潼 · 兵马俑 | landmark | 3708（仅占位/城内跳过） | — | xa_bingmayong | 旧 |

- `StartStopId = xa_gaoxinlu`（距出生点 S=24 最近）；`HubStopId = DropStopId = xa_warehouse`；`SpawnS = 24`。
- 停靠点间距 230–700 m，均在右侧路缘；与路口/地标让位无重叠。**给 gameplay-core**：新 24 个 id 已可用于合同/探索/多停靠；`xa_datangu` 仍为夜游停靠；`xa_linTong` 城内不生成（临潼用 `cor_yushan_lintong`）。

## 6. 主题 / 文案（保留 3 机制名）

- `Mechanics = { "古城墙环线", "文物易碎专运", "文旅夜游线" }`（名称不变）。
- `LocalCargo = { "兵马俑文创", "腊汁肉夹馍", "凉皮", "文物复刻", "泾阳茯茶", "临潼石榴" }`。
- `Tagline = "十三朝古都 · 城墙与钟鼓楼"`；`PlayKm = "约 24.8 km · 八区环城"`；`HeroLine` / `Blurb` 更新为八区环城内容；`Seed = 20261223`（稳定）；`DefaultWeather = 0`（黄昏暖光，红灯笼/唐灯可见）；`SignSet = 1`。
- 体验：D2 城墙+护城河环段（慢行 40 km/h）→ D3 钟鼓楼环岛双地标 → D4 回民街扫描老街夜市长带（夜市多停靠：洒金桥/大皮院/桥梓口/回民街/德福巷）→ D5 书院门·碑林扫描古街（文物易碎专运：小雁塔/碑林/陕历博/大慈恩寺）→ D6 大雁塔+大唐不夜城唐灯夜游带 → D7 曲江池水景 → D8 中心仓终点。

## 7. 规模预测 / 实测

Python 复刻 `FShanhaiWorldGen::BuildCityLots`（含 `FRandomStream`、`DressMint`/`PlaceScanned` RNG、路口/地标让位、河带左侧禁建；首版 P1 旧 inl 校验 scanned=29 精确吻合；round-1 预测 357 vs 实测 354 = −0.8%）：

| 区 | 预测建筑 (round 2) | 扫描 | 塔楼/预算 | round-1 实测 | **round-2 实测 (cx-xian3)** | 区构建 ms (cx-xian3) |
|---|---|---|---|---|---|---|
| xa_gaoxin | 59 | 0 | 25/25 | 37 | **61** | 866 |
| xa_yongning | 56 | 0 | 7/7 | 32 | **56** | 932 |
| xa_zhonglou | 70 | 0 | 10/10 | 43 | **70** | 1755 |
| xa_huimin | 116 | 88 | 4/4 | 83 (65) | **117 (88)** | 848 |
| xa_shuyuan | 102 | 58 | 8/8 | 64 (38) | **101 (59)** | 605 |
| xa_dayanta | 63 | 0 | 17/17 | 42 | **63** | 608 |
| xa_qujiang | 47 | 0 | 14/14 | 27 | **47** | 265 |
| xa_qujiang_hub | 55 | 0 | 13/13 | 26 | **41** | 207 |
| **合计** | **568** | **146** | **98** | **354 / 103 / 87** | **556 / 147 / 98** | **max 1755** |

### 实跑记录

**Round 1**（`2d9271b` + `33f01b8`，04:11:25，`artifacts/ue/cc-xian.log`）：
```
[World][Assert] city=xian roadKm=24.77 districts=8 buildings=354 scanned=103 towers=87 landmarks=5 (GLB placed=5 missing=0, need 5) stops=32/32 people=3118 vehicles=586 lights=275 zonesBuilt=8 maxBuildMs=892 | targets: road>=20km districts>=6 buildings 250-400 landmarks>=5 stops 25-40 => PASS (XL-A)
```
- 13 机位全拍 `artifacts/ue/ue-wc-xian-01-xa_gaoxin.png` … `13-xa_qujiang_hub.png`；区构建 ms 223/632/892/504/271/565/292/200。
- 观感 QA：`08-xa_huiminjie` 黑绿（huiminjie 落位错，见 §3）；`03-xa_yongningmen` 两侧偏空 → round 2 修正。

**Round 2 · 最终交付**（`5f6a55a` + front-edge `xa_huiminjie` GLB 导入 + world-core `d6ff7e8` 水/机位/机位公式 `S−max(45,2|Lat|+20)`，**`artifacts/ue/cx-xian3.log` 05:13:32**）：
```
[World][Assert] city=xian roadKm=24.77 districts=8 buildings=556 scanned=147 towers=98 landmarks=5 (GLB placed=5 missing=0, need 5) stops=32/32 people=3092 vehicles=589 lights=275 zonesBuilt=8 maxBuildMs=1755 | targets: road>=20km districts>=6 buildings 250-650 landmarks>=5 stops 25-40 => PASS (XL-A)
```
- 0 Fatal / 0 Assertion failed / 0 Ensure / 0 Save failed；13 机位（`cx-xian3.log` 的 `[World][Auto] city tour xian`）：`xa_gaoxin@1500, xa_yongning@4550, xa_yongningmen@5002, xa_zhonglou@7650, xa_zhonglou@7732, xa_gulou@8316, xa_huimin@10800, xa_huiminjie@11599, xa_shuyuan@14000, xa_dayanta@17200, xa_dayanta@18206, xa_qujiang@20300, xa_qujiang_hub@23284`。
- 截图：`artifacts/ue/ue-wc-xian-01-xa_gaoxin.png` … `13-xa_qujiang_hub.png`（1440×900，05:12–05:13，全部 2.2–2.35 MB）；lead/world-core 已选入 `docs/screenshots/155-xian-yongningmen.png`、`156-xian-zhonglou.png`、`157-xian-gulou.png`、`158-xian-huiminjie.png`、`159-xian-dayanta.png`（另 `120-world-xian-dayanta.png`）。
- 自检：**`08-xa_huiminjie` 已修复**（右侧回民街牌坊「回民街」匾 + 红柱绿瓦 + 98 m 街段纵深，左侧扫描老街/咖啡竖招/树列，无黑屏）；`03-xa_yongningmen` 城墙沿右侧排开、永宁门城楼清晰入画（右上）、左侧唐风街楼/「云岭咖啡」竖招/高楼/树列；`04-xa_zhonglou` 钟楼（右上）+ 鼓楼（前中）双塔入画；`01-xa_gaoxin` 右侧现代公寓近景 + 左侧楼群/远处塔楼；`10-xa_dayanta` 现代街墙/「牛肉火锅」竖招。
- **已知画面遗留（lead 决定不再重拍，记 known issue）**：`11-xa_dayanta`（18206，大雁塔在左 62 m、前方 144 m → 横向 23° 入画）塔体位于画面左上方，**被左上角 HUD 标题卡遮住大半**（透过半透明卡能看到塔影；`120-world-xian-dayanta.png` 同）。曾试 `c1ed1e2` 把大雁塔移到右侧 +62（`cx-xian4` 05:22 PASS 557）→ 但右侧近景大树树冠挡住塔体、画面并未更好 → 已 `924f2b0` revert，最终源码 = 大雁塔 **Lat −62（左侧）**，与 `cx-xian3`/`155–159` 一致。（注：磁盘上 05:20:35 的 DLL 是 `c1ed1e2` 版即大雁塔在右；从当前源码重新 build 即回到 −62 的最终版。）
- 区构建 ms（`cx-xian3`，当时 3 个 UE 并行）：866/932/1755/848/605/608/265/207；无并行时 `cx-xian2` 为 280/607/1108/699/248/409/181/154（max 1108）。maxBuildMs 受首次地标 GLB 加载 + 并发影响，非断言门槛。

## 8. 机位/断言对齐（给 world-core / lead）

- world-core `e4911b2` 起 `BuildCityTourSpots` 按 recipe 自动生成机位；**最终（`f326419` 起）**：**8 个街区中点**一枪（`xa_gaoxin@1500, xa_yongning@4550, xa_zhonglou@7650, xa_huimin@10800, xa_shuyuan@14000, xa_dayanta@17200, xa_qujiang@20300, xa_qujiang_hub@23284`）+ 每个已导入 GLB 的地标 `L.S − max(45, |Lat|*2+20)`（`xa_yongningmen@5002, xa_zhonglou@7732, xa_gulou@8316, xa_huiminjie@11599, xa_dayanta@18206`），按 S 升序单向前进、每 zone 只 build 一次（`bStatsCounted` 去重）→ 8 区 Stats 完整（实测 `zonesBuilt=8`）。
- **`-ShanhaiScript=world` 只进 `xian` 的 yongningmen+dayanta 两个点（部分采样）→ 其 xian 行不能作城市验收；以 `-ShanhaiScript=xian` 为准**（world-core 在 world 断言行旁加注）。
- hero S 列表（最终实测，13 枪）：`1500, 4550, 5002, 7650, 7732, 8316, 10800, 11599, 14000, 17200, 18206, 20300, 23284`。

## 9. 已知问题 / 待办

- **`11-xa_dayanta` 机位（known issue，lead 决定不再重拍）**：大雁塔在左 62 m、前方 144 m → 横向 23° 已在画面内，但塔体落在画面左上方，被左上角 HUD 标题卡遮住大半（半透明仍可见塔影；`docs/screenshots/120-world-xian-dayanta.png` 同）。曾试把大雁塔移到右侧 +62（`c1ed1e2`，`cx-xian4` 05:22 PASS 557）→ 右侧近景大树树冠挡住塔体、并不更好 → `924f2b0` revert；最终源码 = **Lat −62（左侧）**，与 `cx-xian3` / `155–159` 一致。
- **maxBuildMs 偏高**：首跑 892 ms；round-2 无并发 `cx-xian2` 1108 ms；最终 `cx-xian3`（3 UE 并行时）1755 ms（钟鼓楼区 70 栋 + 2 个地标 GLB/贴图首次加载；次高 932/866 ms）。非断言门槛；热重进更快。街墙加密（354→556 栋）的代价。
- 磁盘上 05:20:35 的 DLL 是用 `c1ed1e2`（大雁塔右 +62）编的；源码已 revert 回 −62。**从当前源码重新 build 即回到最终交付版**（与 `cx-xian3` 数字 556 一致；`c1ed1e2` 版为 557）。
- `xa_huiminjie.glb` 最终版（`7c640d4`）为 **front-edge 原点、36 宽×98 深**（回民街牌坊前缘为原点，街段向 −Y 98 m）；inl `Lat +15.5 / Gap 46 / Yaw 0` 已按此。若再造/换 GLB 需同步。
- 钟鼓楼第 2 轮 GLB 实测 bbox：钟楼 125×125×36.4、鼓楼 146×146×36.6；当前 Lat 按此收紧（74/82）。
- `world` 脚本 xian 断言覆盖不全（部分采样），非本 inl 问题。
- 城墙 GLB 自带 ~340×150 m 深褐地坪（俯视显大片土色），且 340 m 长墙在同一机位只能看到一段；属 GLB 内容/world-core 地面填充范畴（inl 已保证不占车道、对侧留街楼）。
- 河带左侧禁建（world-core e4911b2）已计入：D2 左岸为护城河+草岸（无街楼），仅城墙对侧 4880–5380 缺口段有唐风街楼；D7/D8 曲江湖左岸无街楼。
- `xa_bingmayong`（兵马俑，116×82×18.46、front-edge 原点）已到货并由 world-core 导入；归渝陕走廊临潼（`ShanhaiCorridors.inl`），不在城市 inl 登记。
- `xa_datangu`（大唐不夜城）无 GLB，未登记（lead 决策）；夜游氛围由唐灯带 + 停靠点承担。
