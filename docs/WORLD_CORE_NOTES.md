# WORLD_CORE_NOTES — M4 连续世界核心（world-core）

> 状态：**P1 已实跑**（`0221732` + 后续打磨）。单条 `TruckRoute` 拼接「A 城主干道 + 城际走廊 + B 城入口干道」，按 `Truck.S` 预建/卸载 zone，同一 `/Engine/Maps/Entry` World 内从重庆街区一路开到西安，无传送、无加载屏。
> 截图：`docs/screenshots/114-world-*` … `128-world-*`（1440×900，`-ShanhaiScript=world` 实拍）。日志：`artifacts/ue/wc-world.log`。

## 1. 文件清单

| 文件 | 职责 |
|---|---|
| `unreal/Source/Shanhai/ShanhaiWorld.h` | 配方 & 运行时数据结构：`FShanhaiRoadSpline`、`FShanhaiStopDef`、`FShanhaiLandmarkDef`、`FShanhaiDistrictDef`、`FShanhaiThemeBand`、`FShanhaiCorridorFeatureDef`、`FCityRecipe`、`FCorridorRecipe`、`FShanhaiActiveZone`、`FShanhaiWorldPoi`、`FShanhaiWorldLandmark`、`FShanhaiWorldRuntime`；`namespace ShanhaiWorld` 查询接口 |
| `ShanhaiCityRecipe_Chongqing.inl` / `_Xian.inl` / `_Chengdu.inl` | **城市数据表（每城一文件，city agents 各改各的）**：`ShanhaiBuildRecipeChongqing()/Xian()/Chengdu()` 各返回一条 `FShanhaiCityRecipe` |
| `ShanhaiCorridors.inl` | 走廊数据表：`ShanhaiBuildCorridorRecipes()`（渝陕 / 成渝；含 `HighwayRoad` lambda） |
| `ShanhaiRecipeHelpers.inl` | 配方 schema 助手：`MkStop / MkLm / MkBand / MkDistrict / MkDistrictT / MkRiver / MkRoad / MkFeature`（不要改签名，只加） |
| `ShanhaiCityRecipes.inl` | **聚合器**（只 include 上面 5 个文件 + `ShanhaiBuildCityRecipes()` 汇总三城）；不要往这里写城市数据 |
| `unreal/Source/Shanhai/ShanhaiWorld.cpp` | 配方注册表 + `FindCity/FindCorridor/CityLandmarks/CityStops/FindStop/ResolveLandmarkGroup` 等查询 |
| `unreal/Source/Shanhai/ShanhaiWorldGen.cpp` | **通用生成器** `FShanhaiWorldGen`（无任何城市专属几何）+ 会话合成 `ComposeWorldRoute` + zone 流式 `BuildWorldZone/ClearWorldZone/UpdateWorldStreaming` + `EnterWorldMenu/City/Journey/Corridor` + `TickWorld` 探索事件 |
| `unreal/Source/Shanhai/ShanhaiWorldAuto.cpp` | 自动脚本：`world`、`chongqing`、`xian`、`chengdu`、`corridor`（`-ShanhaiScript=<name>`） |
| `ShanhaiGameMode.h/.cpp` | 接线：`bWorldMode/bWorldMenu`、`WorldRt`、`FShanhaiUi::World*`、`ReadInput` 世界菜单键鼠、`RefreshUi` 世界 HUD 文案、`EnterGarage/StartContract/FinishRun/CycleWeather` 的 world 分支 |
| `ShanhaiUI.h/.cpp` | `ShanhaiUi::FWorldMenuLayout` 命中盒 + OnPaint 的 M4 城市选择主菜单块（旧菜单保留 dormant） |
| `ShanhaiTruck.cpp` | `BuildTruckWorld()` 顶部 `if (bWorldMode) { BuildWorldTruckAndTraffic(); return; }`（仅此 7 行） |
| `ShanhaiAuto.cpp` | `UpdateAuto` 分派链最前 `if (UpdateWorldAuto(Dt)) return;`（+4 行）+ `BeginPlay` 脚本白名单 |
| `unreal/scripts/import_assets.py` | `EXTRA_GLOBS` 增 `("landmark","landmarks")` 并递归子目录：`public/models/landmarks/<city>/<slug>.glb` → asset group `landmark/<city>/<slug>` |

## 1b. XL-A 多街区/多路段生成器（P1.5，city agents 填表用）

### Zone = 街区（district）/ 走廊段；城市不再是一个大 zone
- **城市**：`recipe.Districts[]` 的 S 区间把整条 `Roads[0]` 切成若干 zone（每个街区 2.5–3.5 km 为佳）；`ComposeWorldRoute` 自动为每个 district 生成一个 zone（key `city:<id>:<districtId>`，`LocalS0..LocalS1` = 该街区在干道上的 recipe 局部 S；最后一个街区负责收到道路终点）。流式逻辑不变：进入街区前 320 m 预建下一街区 zone，离开 130 m 后卸载上一街区 zone → **同时活跃 ≤ 2 个相邻街区 zone**；每个区独立预算（点光 ≤34/区、塔楼 ≤30/区、Rnd 种子按区间区分）。
- **走廊**：`AppendCorridorPieces` 把走廊按 **≤7.5 km** 自动分段（22 km → 3 段；key `corridor:<id>:s1..sN`）；feature 归属规则：`gantry`/`landmark` 按 S0 归属；`tunnel`/`bridge`/`service` 按区间中点归属、跨段时 clamp 到段边界（隧道/大桥会被切成两段、各带洞门/桥台 —— 尽量把 feature 放在一段内）。当前 4.59 km / 7.2 km 走廊仍是 1 段。
- **反向 zone**：`bReversed` 时 `local = LocalS0..LocalS1` 与合成 S 反向映射（`Fr(localS)` 已统一处理）；POI/地标/停靠位的合成 S 也按此映射，生成器全部用 recipe 局部 S。
- 生成器里所有"整条路"循环已改为区间 `[LS0..LS1]`：路面/人行道/标线/斑马线/路灯/行道树/花箱、沿街地块、枢纽（仅 `LS0<=10` 的首街区）、停靠位、行人/停放车辆/道具、地标（按中心 S 归属唯一 zone）、河流带（`Rivers[]`，可多段）、走廊路面/山丘/护栏/家具/feature/服务区停靠位。**`recipe.Roads[0]` 仍是唯一可驾驶干道**（一条 20–30 km 连续样条穿过全部街区）；支路/环线/分岔留给后续 P2.5（schema 里 `Roads[1..]` 预留，生成器暂不建）。

### 每街区可覆盖的参数（`FShanhaiDistrictDef`；`MkDistrictT(...)` 一行填完；默认继承道路）
`Theme`（""=`dense|modern|tang|mixed|old`）/ `BuildDensity`（-1 继承；0..1 地块建成概率）/ `Setback`（0 继承；需 ≥ `HalfWidth+Sidewalk`）/ `BuildMinH`、`BuildMaxH`（0 继承）/ `SkylineDensity`（-1 继承；塔楼预算 = 15×density×区长度km，封顶 30/区）/ `LotGap`（额外楼间距 m，拉稀密度）/ `PedDensity`、`VehDensity`（-1 继承）。
- 主题：`dense` 重庆高楼街；`modern` 玻璃/公寓商圈；`tang` 古都低层（中式餐馆/院落/町屋/韩屋 + 红灯笼）；`mixed` 成都混合；`old` Fab/Megascans 扫描老街（`scan/S1..S3` 连排，自动木招牌/暖窗/竖招）。`ThemeBands[]` 可按 `(Side, S0, S1)` 覆盖任意一段（如右 556–726 老街），优先级高于街区 Theme。
- **密度经验值**：约 `110 × BuildDensity × 14/(14+LotGap)` 栋/km（双向）。XL-A 目标 250–400 栋 / 20–30 km → 约 12–16 栋/km：建议 `BuildDensity 0.30–0.45` + `LotGap 8–14`，或部分街区 `old`（约 145 栋/km，需更低密度/更短段）。用 `-ShanhaiScript=chongqing` 的 `[World][Assert]` 实际计数来调。
- **地标**：`Landmarks[]` 仍按 `S,Lat,Gap,Scale`；`Gap` 在该侧街区/老街带里自动让位；街面灯光带标记。`S<0` 的条目只登记（走廊宿主）。目前 GLB 的 key = `landmark/<city>/<slug>`，未知文件名走 `ShanhaiWorld.cpp::LandmarkAliases()`。
- **停靠点**：`Stops[]` 全部右侧（`Lat>0`），每城 25–40 个目标；`Type` ∈ `depot/pickup/delivery/service/landmark`；`DropStopId` 为城市模式终点。`RoadId` 仍是一个 `Roads[0].Id`（`NotifyRoad` 一条/城）。
- **河流带**：`C.Rivers = { MkRiver(S0, S1, Lat, Width), … }`（左侧；`Lat` 负数=堤岸；多段可用）；旧的 `C.RiverS0/S1/RiverLat/RiverWidth` 仍兼容（Rivers 为空时生效）。
- **目标字段**：`C.TargetRoadKm`(20) / `TargetDistricts`(6) / `TargetBuildingsMin/Max`(250/400) / `TargetStopsMin/Max`(25/40)；地标目标固定：重庆 6 / 西安 6（含兵马俑；也可只做 5 城内 + 临潼）/ 成都 8。

### 如何把一座城扩到 XL-A（city agents）
1. 只编辑 `unreal/Source/Shanhai/ShanhaiCityRecipe_<City>.inl`（重庆/西安/成都各一文件）；不要改 `ShanhaiWorld*`、`ShanhaiGameMode*`、`ShanhaiUI*`、`ShanhaiAuto*`、`ShanhaiRecipeHelpers.inl` 以外的共享文件；需要新助手先找 world-core。
2. 把 `C.Roads[0].Control` 扩成 20–30 km 连续样条（建议 110–140 个控制点，弯道半径 ≥ 60 m，局部可环形绕回；**重庆干道末点 `(22,1780)` 与西安干道首点 `(1450,6000)`、成都干道首点 `(-3800,900)` 是走廊 portal，若 corridor agent 未同步改走廊，请保留这三个端点**；若改端点必须与 `ShanhaiCorridors.inl` 同步）。方向约定不变：重庆 `bExitDirection=true`（hub→portal）、西安/成都 `false`（portal→hub）。
3. `C.Districts` 填 6–8 个 `MkDistrictT(...)`，S 区间连续覆盖 `[0, 路长]`（区间长度即各 zone 长度）；每个街区给主题/密度/高度/塔楼/LotGap。`ThemeBands` 加老街/CBD 子带。`Crossings` 可放 8–16 个路口位置（每个 = 斑马线+信号灯+街楼让位 17 m）。`Rivers` 按需加 1–3 段。
4. `C.Stops` 扩到 25–40 个（保留已有 id 不变！合同/探索表按 id 对齐：`cq_warehouse/cq_jiefangbei/cq_hongyadong/cq_libazi/cq_chaotianmen/cq_guanyinqiao/cq_nanbinlu/cq_ciqikou/cq_ranch`、西安/成都同理；新增用 `cq_*`/`xa_*`/`cd_*` 前缀并在消息里报给 gameplay-core）。`C.Landmarks` 保留 6/6/8 个 slug 不变，位置挪到新 S/Lat。`C.LocalCargo/Mechanics/Blurb/PlayKm` 可更新文案。
5. 调 `C.Seed` 让街区建筑组合稳定可复现；改完 `Build.bat` → `-ShanhaiScript=chongqing`（或 xian/chengdu）看 `[World][Assert]` 行：`roadKm / districts / buildings / towers / landmarks(GLB placed) / stops / zonesBuilt / maxBuildMs` 与 PASS/PENDING。目标全部 PASS（XL-A）。
6. **不要**改 `ShanhaiWorldAuto.cpp` 的机位（需要新机位找 world-core）；截图放 `artifacts/ue/` 自检即可，docs/screenshots 编号由 lead 统一。
7. 性能注意：同时活跃 ≤2 街区；每区点光 ≤34+信号灯；塔楼 ≤30/区；街区 zone 构建应 < 400 ms（`[World][Stream] BUILD` 行）。一个街区 2.5–3.5 km、约 35–55 栋街楼 + 8–14 塔楼为宜。

### 断言输出（`ShanhaiWorldAuto.cpp`，脚本结束前打印）
```
[World][Assert] city=chongqing roadKm=27.40 districts=7 buildings=312 scanned=58 towers=96 landmarks=6 (GLB placed=6 missing=0, need 6) stops=32/32 people=980 vehicles=210 lights=... zonesBuilt=7 maxBuildMs=... | targets: road>=20km districts>=6 buildings 250-400 landmarks>=6 stops 25-40 => PASS (XL-A)
[World][Assert] corridor=chongqing_xian roadKm=22.10 features=... => PASS (full corridor)
```
P1 现有原型跑出来是 `PENDING`（例如重慶 roadKm=1.77 districts=4 buildings=201 landmarks=3/6 stops=9/9），这是预期的；city agents 扩容后应转为 `PASS (XL-A)`。

## 2. 坐标与路线模型

- 所有**道路控制点**为世界米制坐标（`FVector2D`），城市与走廊在 portal 处复用同一个控制点 → 拼接后 C1 连续、路面同一网格无缝。`FShanhaiRoute`（Catmull-Rom→2 m 等弧长）驱动 `Truck.S`。
- 其余配方内容（地块主题带、停靠点、地标、服务区/隧道/大桥、河带）用**路线局部坐标** `(localS 米, Lat 米)`；`Lat > 0` = 行进方向右侧。
- 会话类型（`WorldRt.SessionKind`）：
  - `city`：`TruckRoute = 城市 Roads[0]`；1 个 zone。重庆 `bExitDirection=true`（中心仓→出城口）；西安/成都 `false`（入城口→中心仓/物流园）。
  - `corridor`：`TruckRoute = 走廊 Roads[0]`；1 个 zone。
  - `journey`：`[出发城干道] + [走廊] + [到达城干道]`；3 个 zone。出发城按 `hub→portal` 方向（必要时反向控制点），到达城按 `portal→hub`，走廊按 `FromCity→ToCity`（反向时倒序控制点）。zone 的 `bReversed` 记录是否反向；`Fr(localS)` 自动换算为合成 S。
- 一次 journey 的合成 S 示例（重庆→西安）：`city:chongqing [0..1772.9]` · `corridor:chongqing_xian [1772.9..6363.7]` · `city:xian [6363.7..7603.4]`，总长 7,603 m。

### Zone 流式（`AShanhaiGameMode::UpdateWorldStreaming(float S, bool bForce)`，`TickWorld` 每 ~0.12 s 调一次）

```
Prebuild = 320 m（进入 zone 起点前 320 m 预建），UnloadLag = 130 m（离开 zone 终点 130 m 后卸载）
bWanted    = (S >= Z.S0 - 320) && (S <= Z.S1 + 130)
if (!built && bWanted) BuildWorldZone(i)
else if (built && (S > Z.S1 + 130 || S < Z.S0 - 320 - 30)) ClearWorldZone(i)
```
- 同时活跃 ≤ 2 zones（当前区 + 相邻走廊段），典型：`activeZones=2 → 1`。
- 实测（`wc-world.log`）：`BUILD corridor:chongqing_xian [1773..6364] in 58 ms (activeZones=2)` → `UNLOAD city:chongqing (activeZones=1)` → `BUILD city:xian [6364..7603] in 124 ms (activeZones=2)`；重庆 206–337 ms / 西安 124–217 ms / 成都 97–157 ms / 走廊 58–83 ms（构建后二次进入更快；首次含资源加载 ~1.1 s）。
- 每个 zone 的组件挂在 `ZoneRoot_*` 下并登记在 `WorldRt.Zones[i].Comps`；`ClearWorldZone` 逐个 `DestroyComponent` 并从 `StageComps` 移除。`ClearStage()` 仍统一清理全部。
- 走廊预建完成后，进走廊 `TickWorld` 记录 `[World] player entered zone ...` 并调用 `NotifyVisit/NotifyRoad`。

## 3. 生成器做了什么（`FShanhaiWorldGen`，全部数据驱动）

**城市 zone**（`BuildCity`）：
- 路面：沥青 4 车道（`M_Road`，UV 6 m）、人行道+路缘（`M_Concrete`，+0.17 m）、双黄中线/虚线分道/边线/停车位刻线、斑马线+停止线+信号灯（红灯亮/对向绿灯）+ 行人安全岛（`recipe.Crossings`）。
- 路灯（程序化灯杆+灯臂+自发光灯头；每 2 盏 1 盏真实点光，城市 ≤34 盏 + 枢纽 3 盏 ≈ 37）、行道树（HISM：camphor/ginkgo/maple/willow/bamboo，按城市/坐标随机）、花箱、长椅、配电箱、垃圾桶等道具。
- 左侧河带（可选，`RiverS0/S1/RiverLat/RiverWidth`）：水面 z=-2.35（`M_Water`）、草坡、石砌堤岸+栏杆（重庆 S 790–1745 宽 110 m；成都 S 690–1005 锦江段；西安全程 14 m 护城河）。
- **沿街建筑 = 真实 GLB**（`ShanhaiBuildings.h` StreetCatalog 15 款 mint.gg + TowerCatalog 5 款塔楼 + Fab/Megascans 扫描老街 `scan/S1..S3`）：
  - 主题 `dense`（重庆高楼街）/ `modern`（商圈）/ `tang`（古都：院落、中式餐馆、町屋、韩屋、牌楼式低层 + 檐下红灯笼）/ `mixed`（成都混合）/ `old`（扫描老街连排）。
  - 每个地块按主题选模型 → 按目标高度等比缩放（宽 ≤25 m、深 ≤15.6 m）→ 贴人行道立面；`DressMint` 额外画：底层暖色橱窗自发光、上层随机亮窗、店招底板 + 招牌图集（现有 `city_signs` 图集 generic 店招：火锅/小面/超市/生鲜/茶馆/书店/咖啡/烘焙…，不含「山海城」字样）、部分楼竖招、古都带红灯笼串。
  - 天际线塔楼：街楼后方 1–2 排（`TowerChance/TowerMinH/MaxH`），带楼顶红灯/暖光冠；`< 48 m` 且 `<80 m` 才投影。
  - 老街：`old` 带内用 `S1_OldPlasterHouse/S2_OldShopfront/S3_NarrowTownhouse` 实米制连排；立面木底招牌板+图集招牌+暖橱窗+部分二/三层亮窗；`LocalOff` 与 `bReversed` 已兼容。
- **枢纽/仓库**（每个城市起点右侧 S 8–92，`BuildCityHub`）：混凝土场坪 + 2 栋真实 GLB 仓库楼 + 装卸雨棚（柱/顶板/暖光条）+ `城配月台`/`滨江生鲜` 招牌 + 集装箱/托盘（程序化结构件）+ 冷链车/厢车 + 搬运工/店员/职员 + 3 盏暖光。
- **地标**：按 `FCityRecipe::Landmarks[]` 预留街面缺口（`Gap` 半宽）并在 `(S, Lat, Z)` 处放 GLB（`landmark/<CityFolder>/<Slug>`，多部件组自动拆 StaticMesh）。**缺件跳过 + `[World][Landmark] missing GLB for <slug>` 日志，不崩**；地标前人行道始终画暖色光带标记。`DiscoverRadius` 内 2D 距离触发 `NotifyLandmark`（与 GLB 是否已导入无关）。
- **停靠点**：`recipe.Stops[]` 在右侧路缘画发光停靠位（取货琥珀 / 送货玫红 / 仓库青 / 服务绿）+ 黄黑斜纹 + 路缘信标柱 + 导向牌 + 长椅；`FShanhaiWorldPoi` 写入 `WorldRt.Pois`（含合成长度、世界坐标、半径），供 HUD/探索/多停靠用。
- 行人（mint.gg 23 人按密度/主题挑选，HISM 无关，单 StaticMeshComponent）、路边停放车辆（21 款 veh GLB，按车流/密度/停靠点避让）、公交。
- 点光：城市 37 盏（灯/橱窗暖光/信号灯）；所有自发光走 `M_CityGlow` 无光晕开销。

**走廊 zone**（`BuildCorridor`）：
- 双向四车道高速（每向 2 车道 8.6 m + 硬路肩）：沥青、中央 New Jersey 护栏（`M_Concrete`）、波形护栏（梁+柱，每 6 m）、反光道钉、虚线/边线。
- 地形：两侧草坡 + 低多边形起伏山丘（`hills` 重庆段高 58 m / `basin` 成渝段 20 m），HISM 松/冷杉/樟/银杏/枫 + 灌木/岩石，路侧稀疏高杆灯。
- `FCorridorRecipe::Features[]`：
  - `gantry`：跨路钢桁架 + 绿底指路牌（白色图例条+下箭头；无需新贴图）、服务区蓝牌。
  - `tunnel`：侧墙+顶板（净高 9.0 m，追尾相机 7.6–7.85 m 不穿顶）、洞门框/绿牌/轮廓灯、每 12 m 暖光灯带、每 2 组 1 盏点光。
  - `bridge`：混凝土护栏+灯柱、桥面系梁、每 36 m 桥墩（z −9→0）、桥下水面（`M_Water`，z −9）。
  - `service`：加减速车道线、场坪、加油/充电雨棚、2 栋 GLB 便利店/餐馆（带店招+暖窗）、货车/大巴/SUV、行人、长椅、树、入口蓝色立牌、`城配月台` 招牌、3 盏点光；服务区停靠点（绿光带）。
  - `landmark`：走廊地标位（`xa_bingmayong` 临潼兵马俑，GLB 缺件则跳过）。

**实测规模（P1 原型）**：重庆 1.77 km · 201 栋（扫描 26）+39 塔；西安 1.24 km · 159 栋（扫描 29）+17 塔；成都 1.46 km · 173 栋（扫描 36）+31 塔；渝陕 4.59 km（2 服务区 + 隧道 220 m + 大桥 260 m + 2 龙门架 + 1 地标位）；成渝 7.2 km（1 服务区 + 大桥 270 m + 隧道 240 m + 2 龙门架）。当前为 **P1 测试区/入城段**，XL-A（每城 20–30 km / 250–400 栋 / 25–40 停靠点）由配方扩容 + 多路网生成在 P2–P4 完成。

## 4. 配方速查（`ShanhaiCityRecipes.inl`）

### 城市 / 坐标 / 关键参数
| 城市 | id | 干道 RoadId | 长度 | 方向 | 主题带 | 默认天气 | 起点 S |
|---|---|---|---|---|---|---|---|
| 重庆 | `chongqing` | `cq_jiefangbei_ave` | 1,773 m | hub→portal（出城） | 左 432–648 `old`（磁器口/洪崖洞老街），其余 `dense` | 0 黄昏 | 24 |
| 西安 | `xian` | `xa_changan_ave` | 1,240 m | portal→hub（入城） | 右 556–726 / 930–1040 `old`；700–860 双向 `modern`；其余 `tang` | 0 黄昏 | 24 |
| 成都 | `chengdu` | `cd_tianfu_ave` | 1,457 m | portal→hub（入城） | 右 470–640 `old`、左 700–840 `old`；1000–1330 双向 `modern`；其余 `mixed` | 0 黄昏 | 24 |

### 地标 slug（= `NotifyLandmark` 参数；GLB `public/models/landmarks/<city>/<slug>.glb`；`ShanhaiWorld::ResolveLandmarkGroup` 另含常用别名）
- 重庆（chongqing）：`cq_jiefangbei`、`cq_hongyadong`、`cq_libazi`、`cq_chaotianmen`（来福士/朝天门）、`cq_suodao`（长江索道/东水门大桥）、`cq_panlong`（盘龙/黄桷湾立交）
- 西安（xian）：`xa_yongningmen`、`xa_zhonglou`、`xa_gulou`、`xa_huiminjie`、`xa_dayanta`、`xa_bingmayong`（临潼，位于渝陕走廊）
- 成都（chengdu）：`cd_panda`、`cd_caotang`、`cd_kuanzhai`、`cd_jinli`、`cd_anshun`、`cd_chunxi`、`cd_tianfu`、`cd_global`
- 别名（文件可用旧名）：`xa_yongningmen≈xa_citywall`、`xa_zhonglou≈xa_belltower`、`xa_gulou≈xa_drumtower`、`xa_huiminjie≈xa_muslimquarter`、`xa_dayanta≈xa_biggoosepagoda / xa_giant_pagoda`、`xa_datangu≈xa_datang`、`xa_bingmayong≈xa_terracotta`、`cq_chaotianmen≈cq_raffles`、`cq_suodao≈cq_cablecar`、`cq_panlong≈cq_huangjuewan`、`cd_anshun≈cd_anlan`。

### 停靠点 POI id（`FCityRecipe::Stops[].Id` → `FShanhaiWorldPoi::Id`；合同 `Stops[].PoiId` 用这些）
- 重庆：`cq_warehouse`(depot) `cq_jiefangbei` `cq_ciqikou` `cq_hongyadong` `cq_libazi` `cq_chaotianmen` `cq_guanyinqiao` `cq_ranch` `cq_nanbinlu`（城市模式终点 = `cq_nanbinlu`）
- 西安：`xa_yongningmen` `xa_zhonglou` `xa_gulou` `xa_huiminjie` `xa_dayanta` `xa_datangu` `xa_warehouse`(depot，城市模式终点) `xa_linTong`（临潼，位于渝陕走廊 S=3708）
- 成都：`cd_panda` `cd_caotang` `cd_ranch` `cd_kuanzhai` `cd_jinli` `cd_anshun` `cd_jiuyanqiao` `cd_chunxi` `cd_tianfu` `cd_warehouse`(depot，城市模式终点)
- 走廊：`cor_yushan_sa`（渝北服务区 S=604）、`cor_yushan_lintong`（临潼服务区 S=3690）、`cor_chengyu_sa`（大足服务区 S=2204，成渝线）
- 停靠点全部在右侧（`Lat>0`），保证 `TickTruck` 的 `bAtBay`（`|S−DropS|<13 && Lat>0.7`）可用；`DropS` = 城市模式 `DropStopId` / journey = 到达城 `DropStopId` / corridor = 最后一个停靠点。

### 走廊
| id | 名称 | 方向 | 长度（已建/规划） | 走廊 RoadId | 特色 |
|---|---|---|---|---|---|
| `chongqing_xian` | 渝陕高速 G65 | chongqing → xian | 4.59 / 22 km | `yx_expressway` | 渝北服务区、华蓥山隧道 220 m、嘉陵江特大桥 260 m、临潼服务区 + 兵马俑地标位、陕界龙门架 |
| `chengdu_chongqing` | 成渝高速 G85 | chengdu → chongqing | 7.2 / 20 km | `cy_expressway` | 大足服务区、沱江特大桥 270 m、缙云山隧道 240 m |

## 5. 如何扩展

### 加/改一座城 → 改 `ShanhaiCityRecipes.inl` 的 `ShanhaiBuildCityRecipes()`
1. 新 `FShanhaiCityRecipe C`：`Id/Name/EnName/Badge/Tagline/...`，`bExitDirection`、`SpawnS`、`DropStopId`、`Seed`、`DefaultWeather`、`SignSet(0/1/2)`、`MapPos`。
2. `Roads.Add(MkRoad(Id, Name, {世界控制点…}))`：填 `Theme/HalfWidth/Sidewalk/Lanes/BuildDensity/BuildMinH/BuildMaxH/Setback(≈HalfWidth+Sidewalk)/SkylineDensity/LampSpacing/TreeSpacing/PedDensity/VehDensity`。**Setback 必须 ≥ HalfWidth+Sidewalk**，建筑立面才贴人行道。
3. `Crossings={localS…}`、`ThemeBands={MkBand(Side, S0, S1, Theme)}`、`RiverS0/S1/RiverLat/RiverWidth`（可选）。
4. `Districts`（会影响 HUD 副标题/菜单信息卡）、`Landmarks`（`S<0` 表示不在城生成器落位，仅登记给探索/走廊宿主）、`Stops`（`depot/pickup/delivery/service/landmark`）、`LocalCargo`、`Mechanics`、`Blurb`。
5. 自动进入：`ShanhaiWorld::Cities()` 表驱动菜单/生成器/POI；`world` 自动脚本里的 3 城是硬编码 id（新增第 4 城时改脚本 + `EnterWorldCity` 无需改）。城市规模 XL-A：把控制点扩到 20–30 km 或后续支持 `Roads[1..N]` 支路（当前生成器只用 `Roads[0]` 作可驾驶干道；支路/路网在 P2 扩展）。
6. 自动脚本/截图：`-ShanhaiScript=chongqing|xian|chengdu`；`ShanhaiWorldAuto.cpp` 里 `CQSpots/XASpots/CDSpots` 可加机位。

### 加/改地标
1. Landmark agent 产出 `public/models/landmarks/<city>/<slug>.glb`（米制、底 z=0、正面 +Y、贴图 ≤1024²）。`slug` 用上表；不同名则加到 `ShanhaiWorld.cpp::LandmarkAliases()`。
2. 导入（增量）：`SHANHAI_IMPORT_ONLY=landmark UnrealEditor-Cmd.exe Shanhai.uproject -run=pythonscript -script=import_assets.py -unattended -nosplash -nopause` → key `landmark/<city>/<slug>` 写入 `ShanhaiAssets.generated.inl` / `imported_assets.json`，需重编 C++（inl 被编译进 `ShanhaiAssets.cpp`）。
3. 在 recipe 的 `Landmarks` 配 `(S, Lat, Yaw, Gap, Scale, Z)`：`Lat<0` 左侧/`>0` 右侧（自动面向道路，`Yaw` 为附加角）；`Gap` = 街楼让位半宽；`DiscoverRadius` 默认 60 m。
4. 走廊地标：在 `FCorridorRecipe::Features` 加 `Kind="landmark"`（`LandmarkSlug/CityFolder/Lat/S0/Yaw/Scale`），同时在到达城 `Landmarks` 登记 `S<0` 的占位条目（供探索列表）。
5. 验证：`-ShanhaiScript=chongqing|xian|chengdu|corridor|world`，日志看 `[World][Landmark] placed <slug> group=... parts=N`；缺件只有 Warning + 跳过。

### 加/改走廊
1. `ShanhaiBuildCorridorRecipes()` 新增/编辑 `FCorridorRecipe`：`Roads[0]` 控制点首尾必须**精确等于**两端城市干道的 portal 控制点（重庆干道末点 `(22,1780)`；西安干道首点 `(1450,6000)`；成都干道首点 `(-3800,900)`）。
2. `Features`（`gantry/tunnel/bridge/service/landmark`）用 local S 区间；`Stops` 服务区 POI；`BuiltKm/TargetKm` 仅文案。
3. `journey` 自动配 `FindCorridorBetween(A,B)`；新走廊无需改生成器。

### 脚本
```
UnrealEditor.exe C:\code\driver\unreal\Shanhai.uproject -game -windowed -ResX=1440 -ResY=900 -nosplash -log -abslog=C:\code\driver\artifacts\ue\wc-world.log -ShanhaiScript=world -DisableAllScreenMessages
```
- `world`：菜单 3 态（重庆 hover / 西安选中 / 渝陕线 hover）→ 重庆 解放碑/洪崖洞 → 西安 永宁门/大雁塔 → 成都 宽窄巷子/春熙路 → 渝陕走廊 大桥(近景)/隧道/临潼 → `EnterWorldJourney("chongqing","xian")` 从出城口 S≈1693 自动行驶跨过 zone 边界（真流式）→ 同一会话传送到西安入城口驶入。输出 `artifacts/ue/ue-wc-01..15-*.png`，约 100 s。
- `chongqing` / `xian` / `chengdu`：城市机位巡拍（`ue-wc-<city>-NN-<tag>.png`）。
- `corridor`：渝陕 服务区/隧道/大桥/临潼 + 成渝 沱江大桥（`ue-wc-corridor-NN-*.png`）。
- 世界脚本只设 `AutoName` 白名单中的名字（`ShanhaiAuto.cpp`）；旧 `shots/city/citytour/highway/...` 仍走 legacy（`bWorldMenu=false`）。

## 6. 接口（给 gameplay-core / 其他模块）

```cpp
// ShanhaiWorld.h — 配方查询（无需 AShanhaiGameMode 实例）
const TArray<FShanhaiCityRecipe>& ShanhaiWorld::Cities();          const FShanhaiCityRecipe* FindCity(Id);
const TArray<FShanhaiCorridorRecipe>& ShanhaiWorld::Corridors();   const FShanhaiCorridorRecipe* FindCorridor(Id) / FindCorridorBetween(A,B);
TArray<const FShanhaiLandmarkDef*> CityLandmarks(CityId);          TArray<const FShanhaiStopDef*> CityStops(CityId);  const FShanhaiStopDef* FindStop(PoiId);
FString ResolveLandmarkGroup(CityFolder, Slug);  FVector2D RoadPointWorld(Road, S, Lat);  float RoadLength(Road);

// AShanhaiGameMode — 运行时（会话）
const TArray<FShanhaiWorldPoi>& GetWorldPois() const;              // Id,Name,Type,CityId("chongqing"|"xian"|"chengdu"|"corridor"),LandmarkSlug,CorridorId,
                                                                   // CompS,Lat,Radius,WorldPos(米),bCorridor,bVisited,Segment
const TArray<FShanhaiWorldLandmark>& GetWorldLandmarks() const;    // Slug,Name,CityId,CompS,Lat,Radius,WorldPos,bAssetPresent,bDiscovered,...
const FShanhaiWorldRuntime& GetWorldRuntime() const;               // SessionKind,Zones[{Key,Kind,Id,S0,S1,bReversed,bBuilt,Comps}],Pois,Landmarks,StartCompS,DropCompS,CurrentCityId,DestCityId,CorridorId
void EnterWorldCity(CityId, bool bMenuBackdrop=false);             void EnterWorldJourney(FromCity, ToCity);
void EnterWorldCorridor(CorridorId);                               void EnterWorldMenu();   // 菜单背景（重庆夜景）
```
- **探索事件**（`ShanhaiWorldGen.cpp`，`#define SHANHAI_WORLD_HAVE_CAREER_NOTIFY 1`）：进入城市 zone → `NotifyVisit(Career, cityId)` + `NotifyRoad(Career, cityId, Roads[0].Id)`；地标 2D 距离 < `DiscoverRadius` → `NotifyLandmark(Career, slug)`；POI < `Radius+8` → `NotifyStop(Career, bCorridor?"corridor":CityId, Id)`。返回 true 时 `SaveCareer("world_*")` + toast。走廊道路 `NotifyRoad(Career,"corridor", corridorRoadId)` 暂未调用（可加）。
- `StartContract(Id)` 的 world 分支（`ShanhaiGameMode.cpp`）：当前按 Id 前缀路由到城市/走廊；gameplay-core 可替换为 `ShanhaiMarket::ResolveContract` + `Out.CityId` 后调 `EnterWorldCity/Journey`。
- 菜单命中盒：`ShanhaiUi::FWorldMenuLayout`：`Card[3]`、`Route[2]`、`Side[4]`（0 每日挑战 / 1 继续 / 2 车库 / 3 设置）、`Info`。`ReadInput` world 分支在 `AShanhaiGameMode::ReadInput` 的 `if (State == Menu)` 内最前；`Ui.World*` 由 `RefreshUi` 填。新页面（Market/Explore/GarageOps）由 gameplay-core 以新 `EShanhaiState` 值叠加绘制；返回菜单用 `ReturnToMenu()`/`EnterMenu(Truck)`（world 模式自动回 `EnterWorldMenu()`）。
- 主菜单当前入口：`Enter`/点击卡片 = 进选中城市；`1/2/3` = 重庆/西安/成都；`A/D` 选卡；`W/S` 移动侧栏光标（仅高亮）；`C` 继续（上次城市）；`G` 车库；`O` 设置；`L` 每日挑战（占位 toast，待接 `EnterMarket(1)`）；点击城际线路行 = `EnterWorldJourney("chongqing","xian")` / `EnterWorldJourney("chengdu","chongqing")`。

## 7. 已知问题 / 下一步

- **地标 GLB**：P1 首跑时 21 个地标全缺（日志逐条 Warning，街面缺口 = 空地）。`public/models/landmarks/` 已有 `chongqing/cq_hongyadong.glb`、`chengdu/cd_kuanzhai.glb`、`xian/xa_giant_pagoda.glb` → 待导入后自动落位（`xa_giant_pagoda` 已加入 `xa_dayanta` 别名）。地标尺寸/朝向/`Scale/Gap/Lat/Z` 需按各 GLB 实拍微调。
- **XL-A 规模**：城市目前为 1.2–1.8 km 单干道测试区（P1 目标），距 20–30 km / 6–8 街区 / 250–400 栋 / 25–40 停靠点尚需 P2–P4 扩配方（多干道+支路路网、街区填充、把 `Roads[1..]` 接入生成器/导航/探索）。走廊 4.59 km + 7.2 km 为原型段，P5 扩到 20–25 km（秦岭山区段/更多服务区）。
- **双向行驶**：`ComposeWorldRoute` 已支持反向（如 `EnterWorldJourney("chengdu","chongqing")`），但 `ShanhaiWorldAuto.cpp` 只演示重庆→西安；西安/成都作为出发城的 journey 未实跑；城市作为到达城反向（CQ 作为终点）未实拍。
- **招牌图集**：P1 复用旧 `city_signs` 图集里的通用中文店招（不含山海城字样的那批）；各城专属招牌图集（重庆火锅/小面/轻轨站、西安回民街/钟楼、成都宽窄巷子/熊猫…）与高速绿色指路牌文字（当前是白条/箭头示意）待做。
- **车道/路口**：斑马线+信号灯是装饰，无横向支路车流；行人静止（沿用现有资产）；交通车辆沿用 `BuildTraffic()`（8 辆城市混编，走廊上也是这套）。
- **性能**：单城 559–756 组件（其中 ~370 个为建筑/人/车 StaticMeshComponent），走廊 61 组件 + 1278 HISM 树；构建 58–430 ms。未做 bench（P1 后按 lead 方案把 bench 改接 重庆主城 / 渝陕走廊）；走廊/城市同时活跃 2 zones 时点光 ≈ 50–60（<90）。建筑合批/实例化（HISM 重复楼）与贴图 ≤1024 审计未做。
- **桥**：大桥水面/桥墩在 z=−9，追尾/近景机位基本看不到水面（`123-world-corridor-bridge.png` 是近景卡车+护栏+桥灯）；如需“跨江感”可把桥面抬升或加观景机位。
- **隧道**：净高 9.0 m 后追尾相机正常；内壁为单色混凝土 PBR，灯带较简；P5 可加瓷砖腰线/紧急停车带。
- **truck-only 清理（已完成，commit `4bf9f01`）**：`ShanhaiCanal.cpp`（船/运河/船桨音效/运河 HUD·停靠·结果）与 `ShanhaiCity.cpp`（旧山海城）已删除；`EShanhaiMode` 只剩 `Truck`；旧山路/高速/海岸/旧城 builders、旧菜单/onboarding 页、旧 auto 脚本（shots/cockpit/highway/weather/coast/city/cargo/cruise/…) 全部退役；`ShanhaiAuto.cpp` 只保留 world 脚本 + gameplay 脚本（market/explore/career/multistop）+ bench；未知脚本名会 Warning 后进交互式世界菜单。`ShanhaiCareer::CanalRuns/BestCanal/bCanal` 仅为 v4 存档迁移兼容保留。旧画面存档在 tag `legacy-shanhai-r25`。

## 8. truck-only 后的脚本 / 机位 / bench（P1.5）

### 机位 = 数据驱动（`ShanhaiWorldAuto.cpp`，city agents 无需改脚本）
- **城市巡拍** `-ShanhaiScript=chongqing|xian|chengdu`：`BuildCityTourSpots(recipe)` 自动生成机位，按 S 升序：
  - 每个 `Landmarks[]`（`S≥0` 且 `ResolveLandmarkGroup` 可解析到已导入 GLB）一条地标机位：**`S = 地标 S − max(45, 2×|Lat| + 20)`**（地标落在追尾镜头中间三分之一：15 m 外沿街地标≈50 m 前/17°，30 m≈80 m/21°，60 m≈140 m/23°，90 m≈200 m/24°；tag = 规范 slug，停留 5.0 s；缺 GLB 的地标不拍）；
  - 每个 `Districts[]` 一条**街区核心**街景：`S = 0.5×(D.S0+D.S1)`（tag = district id，停留 3.4 s；若与某地标机位相距 <25 m 则合并，地标机位优先）；
  - 输出 `artifacts/ue/ue-wc-<city>-NN-<tag>.png`（NN 按 S 升序从 1 起）。改地标 S/Lat/街区区间后**无需**改脚本，重启脚本自动跟随。`(2026-12-22 观感轮：机位从“街区入口 S0+110 / 地标 S−12”先改为 max(36,|Lat|+16)，再按 city-xian 实拍（大雁塔 S−78 仅 38.5° 出画）改为 max(45, 2|Lat|+20)：S−50~S−230，避免出画/被挡/在几何内部)`。
- **`corridor` 巡拍**：由 `ShanhaiCorridors.inl` 各走廊的 `Features[]` 自动生成：`service` → `S0+70`（停 5 s）；`tunnel` → 中点（3 s）；`bridge` → 中点+20（3.6 s）；`gantry` → `S0+8`（2.8 s）；`landmark` → `S0−12`（5 s，若 GLB 缺也拍，画面无地标）；tag = feature `Id`。跨 corridor 自动 `EnterWorldCorridor`，同走廊跨 zone 直接传送（流式自动建/卸街区/段）。
- **`world` 巡拍**：菜单 3 态（01–03）→ 重庆 `jiefangbei` / `hongyadong` 地标前（同一 approach 公式） → 西安 `yongningmen` / `dayanta` → 成都 `kuanzhai` / `chunxi` → 渝陕 大桥/隧道/临潼（10–12）→ journey 13–15。城市机位取自 `GWorldSpots`（`<city>/<slug>` = `地标 S − 12`；`<city>/entry` = 首街区 `S0+110`），不再有硬编码 S；地标缺失时退回旧默认值。若 city agent 改了地标 slug，`world` 6 张城市图需保持 `jiefangbei/hongyadong/yongningmen/dayanta/kuanzhai/chunxi` 这些 slug 存在（当前配方均保留）。
- **断言**：`[World][Assert] city=…` 在 `chongqing/xian/chengdu/world` 结束前打印；`corridor` 打印走廊断言。**Stats 按 zone 去重**：每个 zone 只累计一次（`FShanhaiActiveZone::bStatsCounted`，传送离开再回来/旅程里 revisit 不会 double count）。`FShanhaiWorldStats` 字段：ZonesBuilt/PathBuildings/Scanned/Towers/LandmarksPlaced/LandmarksMissing/Stops/People/Vehicles/Lights/HismInstances/Signs/MaxBuildMs。地标目标：重庆 6 / 西安 **5**（城内：永宁门/钟楼/鼓楼/回民街/大雁塔；兵马俑归渝陕走廊，走廊单独断言）/ 成都 8；`ShanhaiExplore::OfficialLandmarks("xian")` 仍 6。
- **河道让位**：`BuildCityLots` 左侧若 `Cur` 落在任一 `Rivers[]` 的 `[S0−1, S1+2]` 内则跳过到 `S1+2.5`：河带内不生成街楼/老街/塔楼（`BuildCityRoadAndGround` 已按 `Rivers[]` 分段画草地/水面/堤岸）。河带内也不会有树/花箱（它们按道路 `TreeSpacing` 生成在堤岸内侧人行道，不受影响）。

- **正文（观感轮修复，2026-12-22 04:1x）**：
  - **白水 P0 → 修复**：`M_Water` 原参数（base 深绿 (0.018,0.085,0.075)、roughness 0.055、specular 0.85）是镜面水，黄昏掠射角把天空/太阳反射成整片白板。`make_materials.py::make_water()` 与独立脚本 `unreal/scripts/rebuild_water_material.py` 已改为深河青 (0.012,0.058,0.072) / roughness 0.34 / specular 0.28 / 自发光 (0.010,0.042,0.056)，保留双层水波法线 → 深青蓝水面 + 柔和暖反光。`Content` 不入库：新 clone 需跑 `make_materials.py`（或至少 `rebuild_water_material.py`）。
  - **地面填充**：`BuildCityRoadAndGround` 在人行道外侧新增 13 m 宽铺装前场（`Conc`，z=+0.025，两侧整段，包含建筑前沿与楼间空隙；河带段左侧 13 m 铺装后接草地/堤岸）→ 楼前是石材铺地而非裸土/草；更远的背景仍为草地（XL-A 再加围墙/绿篱/城市剪影属 P2）。
  - **机位**：见上（地标 S−max(36,|Lat|+16)，街区中点）。
  - **建筑目标**：`TargetBuildingsMin/Max = 250 / 650`（lead 04:08 放宽：允许 500–650 栋保持街墙连续；断言仍报实际数）。
  - **地标别名补全**：`cq_panlong↔cq_panlong_interchange`、`xa_huiminjie↔xa_muslim_street`、`xa_gulou↔xa_drum_tower`（另有 `xa_yongningmen↔xa_citywall`、`xa_zhonglou/xa_gulou↔xa_bell_drum_tower`、`xa_zhonglou↔xa_belltower`、`xa_gulou↔xa_drumtower`、`xa_huiminjie↔xa_muslimquarter`、`xa_bingmayong↔xa_terracotta`、`xa_dayanta↔xa_biggoosepagoda`、`cq_chaotianmen↔cq_raffles`、`cq_suodao↔cq_cablecar(_bridge)`、`cq_libazi↔cq_liziba`、`cd_anshun↔cd_anlan(_bridge)`、`cd_caotang↔cd_dufu`、`cd_global↔cd_global_center`）。

### bench（`-ShanhaiScript=bench`，truck-only world）
- 矩阵 = 2 scene × 3 preset（High/Medium/Low）× `BenchRepeats`（默认 2）= 6 tasks/repeat；`BenchSampleSeconds` 默认 25 s，2.5 s warm-up。
- scene `highway` → `EnterWorldCorridor("chongqing_xian")` + `WorldPlaceTruck(2480, 2.15, 12)`（过桥后的开放高速段；走廊 4.59 km 时在 S 2480–2850 采样）；scene `city` → `EnterWorldCity("chongqing")` + `WorldPlaceTruck(120, 1.85, 12)`（解放碑街区 S 120–330）。固定天气 0（`WorldWeatherOverride=0; ApplyWorldMood()`；退出恢复 -1），追尾视角，不截图不存档。
- 过滤：`-ShanhaiBenchScene=highway|city`、`-ShanhaiBenchPreset=high|medium|low`；label `highway/<preset>/runN`、`city/<preset>/runN`；报告 `Bench.LogSummary/WriteReport` 不变（`artifacts/ue/`）。走廊扩到 22 km 后 `highway` 的 S=2480 仍在首段开放高速；如走廊起点/隧道布局大改，改 `ShanhaiAuto.cpp` bench 里的这一个 S 即可。

## 9. 验证记录（2026-12-22 05:30 最终状态）

| 项 | 结果 |
|---|---|
| `Build.bat ShanhaiEditor Win64 Development` | `Result: Succeeded`；最终 world-core 二进制 DLL mtime 05:18:56（含三城 XL-A inl、263 组资产、水/apron/机位/别名/Stats 去重/河带让位、bench warm-up 4.5 s）；`artifacts/ue/wc-build.log` |
| **`-ShanhaiScript=chongqing`（XL-A v2）** | exit 0，0 Fatal/Ensure/Save failed。`[World][Assert] city=chongqing roadKm=23.27 districts=8 buildings=616 scanned=246 towers=121 landmarks=6 (GLB placed=6 missing=0, need 6) stops=35/35 people=3581 vehicles=1157 lights=275 zonesBuilt=8 maxBuildMs=1222 → PASS (XL-A)`。14 数据驱动机位：`cq_jfb@1500 cq_jiefangbei@2224 cq_hongyadong@3822 cq_hyd@4215 cq_chaotianmen@6760 cq_ctm@6990 cq_libazi@9614 cq_lizi@9865 cq_cqk@12375 cq_suodao@14024 cq_nbl@15380 cq_jb@18540 cq_pl@21580 cq_panlong@21774`。日志 `artifacts/ue/wc-chongqing-v3.log`、`cc-chongqing2.log` |
| **`-ShanhaiScript=xian`（XL-A v2）** | exit 0。`buildings=556 scanned=147 towers=98 landmarks=5 (GLB placed=5 missing=0) stops=32/32 zonesBuilt=8 maxBuildMs=1755 → PASS (XL-A)`。13 机位：`xa_gaoxin@1500 xa_yongning@4550 xa_yongningmen@5002 xa_zhonglou@7650 xa_zhonglou@7732 xa_gulou@8316 xa_huimin@10800 xa_huiminjie@11599 xa_shuyuan@14000 xa_dayanta@17200 xa_dayanta@18206 xa_qujiang@20300 xa_qujiang_hub@23284`。回民街（front-edge 98 m，Lat+15.5）牌坊+街段完整入画（旧黑屏已修）。日志 `cx-xian3.log`、`cx-xian2.log` |
| **`-ShanhaiScript=chengdu`（XL-A v2）** | exit 0。`buildings=642 scanned=197 towers=130 landmarks=8 (GLB placed=8 missing=0) stops=32/32 zonesBuilt=8 maxBuildMs=4039 → PASS (XL-A)`。16 机位：`cd_panda@938/1412 cd_chunxi@4466/4595 cd_tianfu@7978/8137 cd_kuanzhai@11490/11676 cd_jinli@15073/15210 cd_anshun@18635/18749 cd_caotang@22184 cd_dufu@22292 cd_global@25482/25660`。8 组 GLB 全 placed（panda 544 / chunxi 54 / tianfu 78 / kuanzhai 715 / jinli 771 / anshun 68 / caotang 133 / global 44 parts）。日志 `cc-chengdu-final2.log`、`cc-chengdu-final.log` |
| **`-ShanhaiScript=world`（v4）** | exit 0，0 Fatal。菜单 3 态 → CQ jiefangbei@2224 / hongyadong@3822 → XA yongningmen@5002 / dayanta@18206 → CD kuanzhai@11489.7 / chunxi@4466.2 → 渝陕 corridor 桥/隧道/临潼 → 渝陕走廊扩容后 journey：19 zones（CQ 8 街区 + 渝陕 3 段 + XA 8 街区），`journey boundary crossed: S=23445.0 (city zone ends 23269.4)`，总长 65.08 km（`cb-world.log`，2026-12-22 05:35–05:37，exit 0，0 Fatal）；地标 placed：cq_jiefangbei、cq_hongyadong、xa_yongningmen、xa_dayanta、cd_kuanzhai(715 parts)、cd_chunxi(54 parts)、corridor xa_bingmayong(R2)。`world` 末尾的 `[World][Assert]` 是**部分采样**（只经过 2 城景点，Stats 只统计当次会话 built 的 zone）；城市验收以 `chongqing/xian/chengdu` 脚本为准。日志 `wc-world-v4.log` |
| **`-ShanhaiScript=corridor`** | exit 0，0 Fatal（`cb-corridor.log`，05:33–05:34）。**扩容后（corridor-builder `ShanhaiCorridors.inl`）**：渝陕 **17.04 km** / 8 features（3 服务区 渝北 1500–1740、华蓥山 9000–9240、临潼 13050–13300；华蓥山隧道 4300–4560；嘉陵江特大桥 7200–7480；2 龙门架；兵马俑 landmark S=13700 Lat=24 front-edge）/ 3 stops / 3 zones（边界 5681、11362）；成渝 **16.38 km** / 6 features（2 服务区 1450–1690、8800–9040；沱江桥 4200–4480；缙云山隧道 7000–7260；2 龙门架）/ 2 stops / 3 zones（5461、10922）。断言：`corridor=chongqing_xian roadKm=17.04 features=8 (services=3 tunnels=1 bridges=1 gantries=2 landmarks=1) stops=3 ... zonesBuilt=2 maxBuildMs=50 → PASS (full corridor)`（`:s3` 段在 world 的临潼镜头才建；`cb-world.log`）；`corridor=chengdu_chongqing roadKm=16.38 features=6 (services=2 tunnels=1 bridges=1 gantries=2 landmarks=0) stops=2 ... zonesBuilt=3 maxBuildMs=70 → PASS (full corridor)`。巡拍数据驱动 14 机位（渝陕 8 + 成渝 6，tag=feature Slug），输出 `ue-wc-corridor-01..14-*.png`。 |
| **bench（`-ShanhaiScript=bench`，warm-up 4.5 s，25 s 采样，2 repeats）** | `artifacts/ue/wc-bench-clean.log`（05:20:59–05:27:38，397 s，exit 0；run1 前 3 项被另一 agent 的收尾 run 干扰，其余与 run2 安静）：<br>highway High: run1 65.9/36.8（被撞）· **run2 106.0 / 1%low 46.0 / p99 15.69 ms**；Medium: run1 69.6/14.2（被撞）· **run2 115.1 / 56.6 / 12.69**；Low: run1 115.0/32.2（部分被撞）· **run2 143.3 / 90.9 / 10.17**。<br>city High: **run1 99.3 / 60.6 / 14.35 · run2 96.2 / 50.3 / 15.68**；Medium: **106.2 / 60.9 / 13.85 · 105.8 / 67.6 / 13.13**；Low: **133.7 / 59.2 / 11.58 · 128.3 / 69.3 / 11.86**。<br>（格式 = avgFps / 1%lowFps / p99；`wc-bench.log` 为 2.5 s warm-up 非干净机旧数据，仅留档。）**结论**：warm-up 4.5 s 后城市不再出现 18–22% 的 1%low（旧数据是 zone 构建+首波纹理流送卡顿）；安静机 city 96–134、highway 106–143 avg。 |
| 流式 | `BUILD city:<id>:<district>`（同时 ≤2 个相邻街区 zone；进入前 320 m 预建，离开 130 m 卸载）；走廊按 ≤7.5 km 分段（17 km → 3 段）；journey = CQ 8 + 走廊段 + XA 8；反向 zone 用 `Fr(localS)` 统一映射 |
| 探索事件 | `NotifyVisit/NotifyRoad/NotifyStop/NotifyLandmark` 均实跑生效（`SHANHAI_WORLD_HAVE_CAREER_NOTIFY=1`）；地标发现半径 = `L.DiscoverRadius`（各 inl 设为 `max(60, |Lat|+28~34)`）；gameplay-core 的 `explore` 脚本 ALL PASS（沿路行驶可发现全部地标） |
| 截图（共 51 张，1440×900）| `docs/screenshots/114–128`（world 终拍 05:35–05:37：菜单/三城地标/渝陕扩容后桥隧临潼/19-zone 65 km journey）；`129–139` 新增亮点（李子坝/磁器口老街/朝天门码头/钟楼街景/草堂/杜甫草堂老街/环球中心/临潼兵马俑/成渝沱江桥/宽窄巷子/盘龙街景）；`150–154` 重庆（解放碑/洪崖洞/来福士/长江索道/盘龙立交）；`155–159` 西安（永宁门/钟楼/鼓楼/回民街/大雁塔）；`160–164` 成都（熊猫基地/春熙路 IFS/天府广场/锦里/安顺廊桥）——均为 1440×900，来自 05:06–05:13 二进制与新机位 |

### 素材导入记录（`imported_assets.json` / `ShanhaiAssets.generated.inl` = 263 组 / 3781 entries）
| 批次 | 内容 | 耗时 |
|---|---|---|
| 02:38 | cq_hongyadong、cq_jiefangbei、cq_raffles、xa_giant_pagoda、cd_kuanzhai(614)、cd_jinli(673)、cd_panda(458)；cd_anlan_bridge 0 meshes（旧 GLB 含 EXT_texture_webp） | ~806 s |
| 04:03（batch1）| cq_cablecar_bridge 3.6 s、cq_liziba 321.9 s（NaniteBuild 158.8 s）、cq_panlong_interchange 246.4 s、xa_dayanta 99.0 s、xa_yongningmen 5.7 s、xa_zhonglou 5.4 s、xa_gulou 81.1 s、xa_huiminjie 15.5 s（旧居中版） | 838 s |
| 04:34（CD batch2）| cd_chunxi 54m/51 s、cd_dufu 133m/522 s、cd_global_center 44m/38.5 s、cd_jinli 771m/54.3 s、cd_kuanzhai 715m/343.7 s、cd_panda 544m/336.2 s、cd_tianfu 78m/279.8 s；cd_anlan_bridge 0.2 s（旧文件） | 1626 s |
| 04:40 | cd_anlan_bridge 重导（修复版）68m/163.5 s | 325 s |
| 04:44 | xa_huiminjie front-edge 98 m 版 1m/13.3 s；xa_bingmayong R1 1m/11.0 s | 46 s |
| 05:29 | xa_bingmayong R2（48.7 MB, 382k tris）1m/17.7 s | 37 s |

### 已知问题 / 遗留（可交付版之后）
- 观感：地标机位 `S−max(45,2|Lat|+20)` 对大 |Lat| 地标更居中但更远（宽窄巷口 162 m 外几乎看不出 GLB；安顺桥仍偏左；天府双子塔偏小）；近景版日志 `cc-chengdu-final.log` 仍留档。宽窄/锦里巷口被 1–2 棵行道树部分遮挡。`M_Water` 已非白板，黄昏时呈深灰青+暖反光（`10-cq_suodao`），如需更蓝可再调 base/roughness。
- 地面：apron 铺装 13 m + 更远草地；缺围墙/绿篱/公交站/远景城市剪影（P2 观感）。
- 走廊兵马俑可见性：`xa_bingmayong`（R2，382k tris，front-edge，Lat 24，S=13700）已落位且 corridor/world 日志 `placed xa_bingmayong parts=1`；`corridor` 巡拍的 `07-cor_lintong_terracotta` 机位在 `S0−12`（离地标仅 12 m、横向 24 m → 63° 出画），画面只见高速+松林；`world` 的 `12-corridor-lintong`（机位 `S0−max(45,2|Lat|+20)=13632`，68 m 前）**右缘可见博物馆外馆立面/招牌一角（被行道松部分遮挡）**，坑内军阵需看 landmark previews/compare。`corridor` 的地标机位公式仍为 `S0−12`（未改成城市公式；不返工）。
- 重资产：`cd_kuanzhai` 715 / `cd_jinli` 771 / `cd_panda` 544 个静态组件（导入按 GLB 节点/材质拆 mesh）→ 首建 0.8–4.0 s、常驻 draw call 高；后续应合并/实例化或只保留主部件。
- 走廊：LLM 扩容（17.04/16.38 km, 3 zones each, 2 服务区/条 + 隧道/大桥/兵马俑）由 corridor-builder 落盘 `ShanhaiCorridors.inl`。
- 其余：各城专属招牌图集、高速指示牌文字、支路路网（`Roads[1..]` 未接入）、双向 journey 实拍（只测 CQ→XA）、夜景/晴/雨 mood 未做逐城截图、行人/车流为静态/8 车布局。

## 10. 反馈优化轮（2026-12-22 · 未打包）

- **地图**：`ShanhaiAtlasData.inl`（Natural Earth，公有领域）+ `ShanhaiAtlas.h` + `ShanhaiAtlasMenu.inl`；`ShanhaiUI.cpp` 世界菜单改为全国图（左）+ 川渝陕放大图（右上）；`ShanhaiGameMode.cpp` 地图点击/悬停接 `ShanhaiAtlas::HitCity`。地图路线为游戏示意，不用于导航。
- **第一人称**：`ShanhaiTruck.cpp` 眼点 (58,222,306) cm、默认 FOV 86° / pitch −3.5°，F4 面板值与相机一致；碰撞震动大幅减小；两枚实时后视镜 pod 改为 6.4×4.8 cm（虚拟深度 32 cm，按 FOV 等比），贴屏两侧且避开 HUD；新 `-ShanhaiScript=cockpit`（`ShanhaiWorldAuto.cpp`）输出 `ue-wc-fp-01..03-*.png`。
- **街景**：`BuildCityDepth()`（`ShanhaiWorldGen.cpp`）用独立 RNG 加第二排 CC0 楼/天际线/成组绿化/`bld/street-food-kiosk`/`metal_trash_can`，并以 `Occupied` 占地圆与 `Protected` 规则防止压路、压河、压地标/停靠；`BuildCityRoadAndGround` 河带按 8 m 分段补岸/水面/堤岸并修正反向绕序；`GlowFace` 去掉整窗不透明发光块；人行道增加铺装缝、雨水篦子、路口盲道；行道树按组同树种并为地标保留视廊。
- **新扫描件**：`scan/S4_MarketHouse`（山海茶铺，13.15 MB / 210,572 tris）已导入并由 `BuildCityDepth` 放置（`[World][Depth]` 行有 `extraScanS4` 计数；`s4Registered=1`）。
- **验证**（全部 1440×900，`-game -windowed`；`artifacts/ue/`）：`wc-chongqing-feedback.log`、`wc-xian-feedback.log`、`wc-chengdu-feedback.log` 三城 `PASS (XL-A)`；`feedback-round2-world.log` 完成 15 图 + 走廊 `PASS (full corridor)`；`feedback-cockpit-final.log` 3 张第一人称；新截图归档 `docs/screenshots/165–177`。**r27 Dev 包**已打并冒烟：`artifacts/package_r27_dev/Windows/Shanhai.exe`（55 文件 / 2,547.0 MiB；`pkg-r27-dev.log`、`pkg-r27-dev-smoke.log`）；**未打 r27 Shipping、未重跑 bench**。
- **注意**：`BuildCityDepth` 新增楼不计入 `[World][Assert]` 的 616/556/642 配方楼数（预算口径），而是单独记在 `[World][Depth]`；三城脚本输出中的 `maxBuildMs` 分别为 533/2503/6214 ms，其中成都 6.2 s 是首区/热资产下的最慢一次，下一轮若重跑 bench 需结合首建耗时评估。
