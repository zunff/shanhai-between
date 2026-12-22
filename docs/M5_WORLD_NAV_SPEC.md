# M5 世界 / 高程 / 支路 / 导航 — 实现与 API 说明（world-nav-core）

> 范围：`docs/M5_SPEC.md` §4「世界 / 高程 / 导航」。负责人 `world-nav-core`（task-2）。
> 状态：**实现 + 编译 + 实跑（见 §8 证据）**。文件：`ShanhaiWorld.h/.cpp`、`ShanhaiWorldGen.cpp`、`ShanhaiCityRecipe_Chongqing.inl`（+ 西安/成都/走廊仅加 `ElevKnots`）、`ShanhaiRecipeHelpers.inl`（新增 `MkBranch/MkElev` 助手）、`ShanhaiNav.h/.cpp`、`ShanhaiGameMode.h`（public Nav accessor + `FShanhaiUi.Nav*` 字段 + 少量声明）、`ShanhaiTruck.cpp`（`TerrainHeight` 1 行 + `TickTruck` 投影/限宽 + 交通车 RoadZ 1 行）、`ShanhaiWorldAuto.cpp`（`nav` 脚本 + `chongqing` 机位 + 断言）、`ShanhaiExplore.*`/`ShanhaiCareer.*` 由 career-company 接（见 §6）。

---

## 1. 全局高程

### 1.1 模型
- 高程是**沿道路弧长 S 的平滑标量剖面** `Z(S)`：每城/每走廊在配方里给 `ElevKnots`（`(S 米, Z 米)` 控制点，S 单调），用 Hermite（Catmull-Rom 切线 + 3× 局部割线限幅防过冲）插值，两端 clamp。
- 城市主路：`ShanhaiWorld::CityElevation(C, S)`；走廊：`CorridorElevation(K, S)`；支路：`BranchElevation(C, B, BS) = CityElevation(C, CityNearestS(branchPoint(BS))) + B.ElevBumpM·sin²(π·BS/L)` —— 支路**跟随最近主路 S 处的高程**（与两侧主路草带/地形自然衔接，两端岔口精确回到主路高程），再叠 1.5–2.2 m 的缓凸；2 m 采样表缓存在 `ShanhaiWorld` 路线缓存（首次 O(n)，之后 O(1)）。
- **生成器**：`FShanhaiWorldGen::At(LS, Lat, Z)` 与 `Box(...)` 统一加上 `EAt(LS)` → 所有经 `At()/Box()/Up()/Face()/GlowFront()/Sign*()` 的几何（路面、标线、**人行道/路缘/路灯杆/信号灯杆/灯箱/护栏/隧道壁/桥墩**、建筑、塔楼、行道树、花箱、停靠发光位、地标、河岸/水面/堤岸、桥/隧道/服务区、门架）自动落位；`AddPerson/AddProp/AddVehicle` 也加了 `EAt(LS)`（修正原先不带高程的直设 Z）。**注意**：`Box()` 最初沿用旧实现（Zc 当绝对 Z）导致人行道/灯杆掉在 z=0，已改为 `EAt(LS)+Zc`（这是 M5 高程迁移的关键修正）。
- **车辆/相机**：`AShanhaiGameMode::TerrainHeight(X,Y)` 在 world 模式返回 `WorldElevationAtXY(X,Y)`（`ShanhaiTruck.cpp` 1 行改动）→ `UpdateTruckVisuals/UpdateTruckCamera` 用 `TerrainHeight+0.24` 原本就成立；`UpdateTraffic` 的 `RoadZ = WorldElevationAtCompS(C.S)`（world 模式）。灯光/发光/停靠/发现半径：光线位置由 `At()` 生成；发现仍用 2D 距离（水平），不受 Z 影响，符合「发现半径按 Z 适配」= 位置随高程、半径沿用 2D。
- **流式**：zone 逻辑不变；`Truck.S` 在支路上被钉在支路入口 `StartS`（见 §2.3），因此支路所属街区 zone 不会因横向大偏移被卸载。

### 1.2 剖面（`ElevKnots`）
- **重庆**（8 → 62 m，高差 **54 m**，目标 30–60 m）：`C.ElevKnots` 47 个 knot。关键点：解放碑 50 m → 洪崖洞/嘉陵江 20 m → 朝天门 10 m → 李子坝山道 38→50→58→**62 m**（连续长坡 ~3%）→ 磁器口 32 m → 南滨路江岸 **8–12 m** → 观音桥 30–46 m → 盘龙立交 **62 m** → 渝陕 portal 44 m。
- **西安**：2.4–9.2 m（高差 6.8 m，0–10 m 目标）；portal（S=0）= 8.0 m，hub = 3.6 m。
- **成都**：1.8–9.0 m（高差 7.2 m）；portal（S=0）= 4.0 m，hub = 2.2 m。
- **走廊**：渝陕 44 → 66（华蓥山隧道一带）→ 8.0 m（与重庆 portal 44、西安 portal 8.0 连续）；成渝 4.0 → 20 → 44 m（与成都 portal 4.0、重庆 portal 44 连续）。portal 处城市/走廊剖面精确相等 → journey 无台阶。
- 断言的「高差」= `max(ElevKnots.Y) − min(ElevKnots.Y)`：重庆 54 m ∈ [30,60]；西安 6.8 / 成都 7.2 ∈ [0,10]。

### 1.3 接口（`ShanhaiWorld.h`）
```cpp
float ShanhaiWorld::ElevAtKnots(const TArray<FVector2D>& Knots, float S);
float ShanhaiWorld::CityElevation(const FShanhaiCityRecipe& C, float S);
float ShanhaiWorld::CorridorElevation(const FShanhaiCorridorRecipe& C, float S);
float ShanhaiWorld::BranchElevation(const FShanhaiCityRecipe& C, const FShanhaiBranchRoad& B, float BS);
float ShanhaiWorld::CityElevationAtXY(const FShanhaiCityRecipe& C, float X, float Y);
float ShanhaiWorld::CityNearestS(const FShanhaiCityRecipe& C, float X, float Y);
// AShanhaiGameMode (ShanhaiWorldGen.cpp):
float WorldElevationAtCompS(float CompS) const;        // 合成路线 S → 当前 zone → 城市/走廊剖面
float WorldBranchElevationAt(const FString& BranchId, float BS) const;
float WorldElevationAtXY(float X, float Y) const;      // TerrainHeight() world 分支
```

---

## 2. 重庆 4 条可驾驶支路 / 环线

### 2.1 数据模型（`FShanhaiBranchRoad`，`FShanhaiCityRecipe::Branches[]`）
每条支路是**与主路真实连通的双向环路**：控制点首点 = 主路 `StartS` 处的中心线，末点 = 主路 `EndS` 处的中心线（由主路实际 Catmull-Rom 几何从地形/主路坐标生成），与主路 `StartS..EndS` 段共同构成一条环线。
字段：`Id`（road id，`NotifyRoad` 用）、`Name`、`DistrictId`、`Control`（世界米制）、`StartS/EndS`（主路 recipe-local S）、`Side`（±1 支路从主路哪一侧分出）、`HalfWidth`（6.2–6.4 m，双向 2 车道）、`Sidewalk` 2.4、`Lanes` 2、`SpeedLimit` 32–35、`ElevBumpM`（环中段相对岔口的高程抬升 4–7 m）、`InternalCrossing`（支路内部信号交叉口 BS；0=无）、`BuildDensity/LotGap`（支路稀疏街楼，独立计数）、`Stops[]`（支路局部 S/Lat 的停靠点）。
助手：`ShanhaiRecipes::MkBranch(...)`、`MkElev({...})`（`ShanhaiRecipeHelpers.inl`）。

### 2.2 四条环线（Chongqing.inl，全部实测几何）
| road id | 名称 | 主路岔口 StartS→EndS | 侧 | 长度 | 最小转弯半径 | 与主路最小净距* | 岔口信号 | 内部信号 | 支路停靠点（新 POI） |
|---|---|---|---|---|---|---|---|---|---|
| `cq_airport_loop` | 渝北空港物流园环线 | 21690 → 23090 | 左(-1) | **2293 m** | 149 m | 42 m | 21690 | 960 m | `cq_airport_logistics` 空港物流园(pickup, 1180 m)、`cq_airport_coldchain` 空港冷链仓(delivery, 1820 m) |
| `cq_guanyinqiao_loop` | 观音桥—九街商业环线 | 17790 → 19590 | 左(-1) | **2369 m** | 119 m | 47 m | 17790 | 805 m | `cq_jiujie_parking` 九街停车场(service, 1210 m)、`cq_jiujie_nightmarket` 九街夜市(delivery, 1860 m) |
| `cq_nanbin_loop` | 南滨路—海棠溪滨江环线 | 15370 → 17070 | 右(+1) | **2685 m** | 155 m | 44 m | 15370 | — | `cq_haitangxi_pier` 海棠溪码头(pickup, 1480 m)、`cq_haitangxi_view` 海棠溪观景台(delivery, 2180 m) |
| `cq_ciqikou_loop` | 磁器口—沙坪坝老街环线 | 11280 → 13380 | 左(-1) | **2528 m** | 321 m | 44 m | 11280 | — | `cq_shapingba_oldstreet` 沙坪坝老街口(delivery, 1400 m)、`cq_shapingba_teahouse` 沙坪坝老茶馆(pickup, 2080 m) |

\* 与主路最小净距 = 排除岔口 ±55 m 后支路中心线到主路中心线的最小距离（搜索脚本 `artifacts/m5_nav/bypass_search.mjs` 计算；`mind` 42–48 m；最近停靠位 ≥ 100 m；最近既有信号灯 ≥ 100 m）。  
合计 **2293+2369+2685+2528 = 9875 m = 9.88 km**（目标 +8–10 km）。  
**信号交叉口**：4 个岔口信号（每条支路 `StartS`，Zebra + 双方向停止线 + 对向灯杆/灯组 + 支路侧入口信号）+ 2 个支路内部信号（空港 960 m、观音桥 805 m，Zebra + 双向停止线 + 双侧灯杆）= **6 个新信号交叉口**（4–6 目标）。`EndS` 岔口为无灯汇入口（让行 V 形标线）。  
**新 POI**：4 个主 POI（空港物流园 / 九街停车场 / 海棠溪码头 / 沙坪坝老街口）+ 4 个辅停靠点 = **8 个支路停靠点**；不进 `C.Stops`，所以既有停靠统计仍为 **35/32/32**；`WorldRt.Pois` 里带 `bBranch=true, BranchId, BranchS, WorldZ`，2D 发现与 `NotifyStop` 照常触发。

### 2.3 生成与流式（`ShanhaiWorldGen.cpp::BuildCityBranches/BuildBranch`）
- 归属：某支路的 `StartS/EndS` 都落在同一街区 zone 内时，由该 zone 构建（4 条分别属 cq_pl / cq_jb / cq_nbl / cq_cqk）。主路生成保持不变（支路在主路内容之后构建，不扰动主路 RNG 顺序）。
- 几何：2 车道沥青（+14 mm 避免与主路岔口重叠 z-fight）、双黄中线/白色边线、两端 44 m 以外的人行道+路缘、信号灯杆/灯头/发光、路灯（稀疏，每支路 ≤4 盏真实点光）、行道树 HISM、稀疏真实 GLB 沿街楼（`PlaceMint`+`DressMint`，独立 `BranchBuildings` 预算，约 0.085 密度 + 间隔 9–14 m）、停靠发光位/黄黑斜纹/信标/长椅、少量行人/停放车/道具。
- 主路侧：支路岔口处主路人行道/路缘/铺装缝/排水篦/行道树/路灯/花箱/行人/停放车/沿街楼（含扫描老街、塔楼、第二排楼、远景楼）按世界坐标到支路中心线的距离自动让位（`InBranchMouth` / `BranchBlocked`；主路街墙在岔口 ±17 m 留开口）。
- **驾驶与流式**：`TickTruck` world 模式改用 `ShanhaiNav::ProjectDrive`：在支路上时 `Truck.S = 支路.StartS`（zone 保持构建），`WorldRt.NavRoadId/NavRoadS` 记录所在支路/弧长；`Truck.Lateral` 置 9.0（让主路车流 AI 忽略支路上的玩家）；支路上限宽 = `HalfWidth-0.5`；横向越界仍走原剐蹭逻辑。主路/走廊行为与既有完全一致（4 条支路仅在重庆 city 会话生效）。`WorldPlaceTruckOnBranch(BranchId, BS, Lat, Speed)` 供脚本/调试直接落位到支路。
- 支路几何大量复用主路 `FShanhaiWorldGen` 的 `At/Box/Up`、`PlaceMint/DressMint`、`AddLight` 等；`Fr()` 在支路模式下使用支路样条，`EAt()` 用 `BranchJunctionZ + bump`。

### 2.4 支路探索 / 统计
- `TickWorld`：`WorldRt.NavRoadId` 变化到某支路时调用 `NotifyWorldEventRoad(cityId, branch road id)`（`NotifyRoad` 记 `chongqing|cq_*_loop`；旧档没有这 4 个 id → 不会误解锁「重庆 4 支路全探索」`cq_branches`，由 career-company 在 `EvaluateMeta` 实现）。支路停靠点经既有 2D 发现 → `NotifyStop(cityId, poiId)`。
- `FShanhaiWorldStats` 新增独立分类（不进 XL-A 断言预算）：`BranchRoads, BranchKm, BranchSignals, BranchStops, BranchPois, BranchBuildings, BranchTrees, BranchPeople, BranchVehicles`；`[World][Assert] branches ... => PASS (M5 branches)` 单独一行。
- **探索/统计口径（给 career-company）**：重庆 `RoadTarget=1→5`（主干道 + 4 支路），`StopTarget=8→12`（43 个可发现停靠 = 主 35 + 支路 8；旧档最多 8 → 不会误满）；`BranchesFoundIn` / `BranchRoads` 用上面 4 个 road id；`WorldRt.Pois` 中新增 8 个 `bBranch` POI 可列在探索图鉴。

---

## 3. `ShanhaiNav`（真实路网图 + A*/Dijkstra + 导航 API）

### 3.1 路网图 `ShanhaiNav::GlobalGraph()`
- 节点（约 150+）：三城枢纽 `city:<id>`、出城口 `portal:<id>`、所有主路停靠点 `poi:<id>`（35+32+32，西安 `xa_linTong` 归走廊节点）、地标 `lm:<slug>`（含走廊 `xa_bingmayong`）、支路岔口 `junc:<loopId>:a|b`、支路停靠点 `poi:<cq_*>`、走廊服务区 `poi:cor_*`。
- 有向边（双向各一条，约 300+）：主路段（停靠/地标/岔口之间，8 m 采样）、支路环（`junc:a → 支路停靠点(按 S) → junc:b`）、走廊段（`portal:from → 服务区/地标 → portal:to`）；每条边带 `RoadId/RoadName/Length/SpeedKph/TimeSec/Pts/ZFrom/ZTo/bBranch/bCorridor`。走廊把三城门户节点真正接起来（重庆 ↔ 西安 ↔ 成都 可跨城寻路）。
- `const FGraph& CityGraph(cityId)`：某城子图（重编号，供 UI 地图使用）；`GlobalGraph()`：全部；`ReleaseGraph()` 重建。

### 3.2 寻路
```cpp
FPathResult FindPath(int32 FromNode, int32 ToNode, const FPlanOptions& Opt = {}, EAlgo Algo = EAlgo::AStar);
FPathResult FindPathByIds(const FString& FromId, const FString& ToId, const FPlanOptions& Opt = {}, EAlgo Algo = EAlgo::AStar);
```
- `FPlanOptions{ WeightDistance=0, WeightTimeSec=1, bAllowBranches=true, bAllowCorridors=true, bOptimizeOrder=true }`：代价 = Σ(`WeightTimeSec·TimeSec + WeightDistance·Length`)；默认最快（时间权重 1，距离权重 0）。可切距离优先（`WeightTimeSec=0, WeightDistance=1`）。
- **A\***：欧氏距离 / 全网最大速度 × 时间权重 + 距离 × 距离权重 的 admissible heuristic；**Dijkstra**：同图同代价的朴素版本；`FPathResult.Expanded` 记录弹出节点数，自检对比两者 `Weight/DistanceM` 一致。
- `bAllowBranches=false` 可避开支路；`bAllowCorridors=false` 仅城内。

### 3.3 目的地
```cpp
bool ResolveDestination(const FString& Query, FString& OutNodeId, FString& OutName);
TArray<FDestination> ListDestinations(const FString& CityIdFilter = FString());
TArray<FString> ListDestinationQueries(const FString& CityIdFilter = FString());
TArray<FDestination> FilteredDestinations(const TArray<FDestination>& Dests, int32 CityFilter);
```
`Query` 接受：节点 id（`poi:...`/`lm:...`/`city:...`/`junc:...`）、POI id（`cq_airport_logistics`/`cq_jiujie_parking`/`cq_warehouse`/`cor_yushan_sa`…）、地标 slug、城市 id 或中文名（`重庆`/`西安`/`成都`）、支路 road id（`cq_airport_loop` → 入口岔口）、显示名精确/子串（`空港物流园`）。`FDestination = {NodeId, Name, Kind("city"|"landmark"|"poi"), CityId, Pos(世界米), Z}`。
城市筛选：`FilteredDestinations`：`CityFilter <0` 全部；`0 重庆 / 1 西安 / 2 成都 / 3 走廊` → `D.CityId == chongqing|xian|chengdu|corridor`。`ListDestinations()` 顺序固定（遍历图节点）。

### 3.4 路线规划 / 多途经点 / 偏离重算 / 指引
```cpp
FRoute PlanRoute(const FString& FromNodeId, const TArray<FString>& TargetQueries,
                 const FPlanOptions& Opt = {}, EAlgo Algo = EAlgo::AStar);
FRoute PlanRouteFromPos(const FVector2D& Pos, float TruckYaw, const TArray<FString>& TargetQueries,
                        const FPlanOptions& Opt = {}, EAlgo Algo = EAlgo::AStar);
bool UpdateProgress(FRoute& Route, const FVector2D& Pos, float Dt,
                    float OffRouteThresholdM = 28.f, float OffRouteHoldSec = 0.55f); // 返回 true = 本轮自动重算
bool Reroute(FRoute& Route, const FVector2D& Pos, float Dt);
FGuidance Guidance(const FRoute& Route);
```
- **多途经点排序**：`Opt.bOptimizeOrder=true` 时对途经点重排：≤9 个用 Held-Karp 精确 DP（以 A*/Dijkstra 路网代价矩阵为边权，起点固定、开放路径）；>9 个用最近邻 + 2-opt；`false` 按给定顺序。`FRoute.Targets/TargetNames` 是**重排后的**顺序，`Legs[]` 每段 `{FromName,ToName,DistanceM,TimeSec,Weight}`。
- `PlanRouteFromPos`：投影到最近的有向边（按 `TruckYaw` 偏好同向边），分别评估「沿边到 To」与「回头到 From」两种接续（含部分边几何/代价），选总权重更小者；因此偏离后能原地重算。偏离太远（>260 m）退回最近节点。
- **`FRoute`**：`bValid, Targets, TargetNames, Legs, Pts(世界米), Cum(累计米), Insts, TotalM, TotalTimeSec, TotalWeight, Expanded, AlgoUsed, Opt`，实时状态 `TravelledM, RemainingM, RemainingTimeSec, LateralM, bOffRoute, OffRouteHold, NextInst, RerouteCount`。
- **指引 `Insts[]`**：`{Turn, Text, RoadName, AtM(累计距离), DistanceM, LegIndex, bArrive, NodeId}`。换路或转向 ≥28° 时生成 `"右转进入 渝北空港物流园环线"` / `"左转进入 …"` / `"直行进入 …"` / `"掉头…"`；每个目标终点生成 `"到达 <名称>"`（`bArrive=true`）；`AtM` 单调。`Guidance()` 给 HUD：`{bValid, Turn, Text, RoadName, DestName, NextDistM, RemainingM, RemainingTimeSec, TravelledM, Leg, NextInst, bArrive, LateralM, bOffRoute}`；`Turn` 与 `ETurn` 枚举（0 Straight,1 SlightLeft,2 Left,3 SharpLeft,4 SlightRight,5 Right,6 SharpRight,7 UTurn,8 Arrive）一致，可直接映射箭头。
- **偏离检测/重算**：`UpdateProgress` 把 `Pos` 投影到当前进度窗口（`TravelledM−35 .. +170`）内的路线折线，更新 `TravelledM/LateralM/NextInst/RemainingM`；横向偏离 > 阈值且持续 ≥ `OffRouteHoldSec` → 以剩余未到达目标调用 `PlanFromPos` 重算（2.5 s 冷却；`RerouteCount++`），返回 true。实测见 §8。
- **探索**：`MarkExplored(Pos, RadiusM=32)`（同时标记反向 twin 边，按物理路段计数）、`ResetExplored()`、`ExploredEdgesFound/Total()`、`ExploredKmFound/Total()`、`IsEdgeExplored(e)`。会话级（非存档；存档探索仍走 `Career` 的 `NotifyRoad/NotifyStop`）。
- **自检**：`ShanhaiNav::RunSelfTest()`（`nav` 脚本调用；图规模、支路边、A*==Dijkstra 6 组、支路寻路、多途经点排序、指引、偏航重算、探索、目的地解析；日志 `[Nav][Test] … => PASS`，返回失败数）。

### 3.5 会话接线（`AShanhaiGameMode`，`ShanhaiWorldGen.cpp` 实现）
- public accessor：`bool IsNavActive(); bool IsNavMapOpen(); const ShanhaiNav::FRoute& GetNavRoute(); const ShanhaiNav::FGuidance& GetNavGuidance(); const TArray<ShanhaiNav::FDestination>& GetNavDestinations(); FVector2D GetTruckWorldPos(); float GetTruckYaw();`
- 控制：`bool NavigateTo(Query, bool bVia=false)`（`bVia=true` 追加途经）、`bool NavigateToTargets(Queries, bOptimizeOrder=true)`、`void ClearNavigation()`、`void SetNavMapOpen(bool)`、`void SelectNavDestination(int32)`、`bool ConfirmNavSelection()`（用 `Ui.NavDestSel` 在**筛选后**列表取项，成功后关闭地图）。
- `TickNavigation(Dt)`（`TickWorld` 开头调用）：每 0.35 s `MarkExplored(Truck.Pos,32)`；`UpdateProgress` + `Guidance`；重算 → toast「已偏离导航路线 · 已重新规划」；到达（剩余 <14 m）→ toast + `bNavArrived`；最后把状态写进 `FShanhaiUi`：
  `NavActive, NavMapOpen, NavOffRoute, NavArrived, NavGuideText, NavGuideRoad, NavDestName, NavGuideTurn, NavDestSel, NavMapScroll, NavMapCityFilter, NavReroutes, NavNextDistM, NavRemainingM, NavRemainingTimeSec, NavTargets[], NavTargetNames[]`。
- 会话开始（`EnterWorldMenu/StartWorldSession/EnterWorldCity`）：`NavDests = ShanhaiNav::ListDestinations()`，清空导航。

### 3.6 UI 接入约定（company-ui）
- HUD：读 `Ui.NavActive/NavGuideTurn/NavGuideText/NavGuideRoad/NavNextDistM/NavRemainingM/NavRemainingTimeSec/NavOffRoute/NavArrived/NavDestName`；箭头按 `ETurn` 0..8。
- 全屏地图：`GetNavRoute()`（`Pts/Cum/Insts/Targets`）、`GetNavDestinations()`、`GetTruckWorldPos()/GetTruckYaw()`、`ShanhaiNav::FilteredDestinations(GetNavDestinations(), Ui.NavMapCityFilter)` 计算筛选列表（`NavDestSel`/`NavMapScroll` 以筛选后列表为下标）、`ShanhaiNav::GlobalGraph()`（`Nodes[].Pos/Z`, `Edges[].Pts/bBranch/bCorridor`）画路网、`ShanhaiNav::ExploredEdgesFound/Total()` 画探索度。
- 输入（照 company-ui 的 `ShanhaiGameplayUi::HitNavMap`）：`Esc/关闭 → SetNavMapOpen(false)`；选行 → `Ui.NavDestSel/ NavMapScroll`；设为导航 → `ConfirmNavSelection()`；追加途经 → `NavigateTo(dest.NodeId, true)`；清除 → `ClearNavigation()`；筛选 → `Ui.NavMapCityFilter = 0..3` + 重置 `NavDestSel/NavMapScroll`；`M` 键 → `SetNavMapOpen(!IsNavMapOpen())`（`ReadInput` 待 lead/company-ui 接；`ShanhaiGameMode.cpp` 非本线文件）。
- 说明：`ShanhaiUI.cpp` / `ShanhaiNavUI.*` 由 company-ui 维护，本线未改。

---

## 4. 自动脚本
- **新 `-ShanhaiScript=nav`**（`ShanhaiWorldAuto.cpp`；白名单 `ShanhaiGameMode.cpp` 由 career-company 加 `nav`）：
  1. `RunSelfTest()`（算法自检）；
  2. 重庆 `WorldPlaceTruck(21610)` → `NavigateTo("cq_airport_logistics")` → 干道 HUD 指引（`稍向左进入 渝北空港物流园环线 80m`）→ 截图 01；随后**入口重置**：`WorldPlaceTruckOnBranch("cq_airport_loop", 26)`（右车道、支路朝向）+ `NavigateTo` → 自动沿 `cq_airport_loop` 纯追踪行驶（`Truck.S` 钉在 21690、zone 不卸载、`WorldRt.NavRoadS` 前进、`NotifyRoad` 记 `chongqing|cq_airport_loop`、探索 km 增长）→ 入口/中段/到站；截图 `ue-wc-nav-02..04`；
  3. 偏航重算（live）：从干道 `WorldPlaceTruck(21250)` 规划到 空港物流园（1620 m，`稍向左…440m`）→ 起步行驶 24 m 后把车**移到环线 BS=300（偏离原路线 >100 m）** → `UpdateProgress` 0.55 s 判偏航 → `Reroute` 从当前位置重算 → `新路线 880 m`（`[Nav] reroute #1`）→ HUD「已重算 1 次」→ 沿环线到站；截图 `ue-wc-nav-05..07`；
     - **说明**：自动脚本**不包含** 21690 路口那个 61.5° 左转的物理转向验证（纯追踪测试驾驶员在 wc-nav4/6 两次尝试中无法稳定压进支路入口；这是脚本驾驶调参问题，不是导航/支路数据问题——`ProjectDrive` 的捕捉条件与 `BranchBlocked` 距离度量已在 wc-nav8 前修正）。该 T 口左转列为**人工/后续调参验证项**（见 §7）；支路入口由 `WorldPlaceTruckOnBranch` 定位。
  4. 高程机位：`ue-wc-elev-01..04`（李子坝长坡/山道高点/南滨路江岸/盘龙高架）；
  5. 多途经点：`NavigateToTargets({"cq_jiujie_parking","cq_haitangxi_pier","cq_shapingba_oldstreet","cq_airport_logistics"}, true)` → 打印重排顺序/总里程/指引列表；截图 `ue-wc-nav-08`。
- **`chongqing` 巡拍**（数据驱动，自动跟随配方）：原有 14 机位 + 新增 3 个高程机位（`elev-climb-lizi @8700`、`elev-crest-lizi @10350`、`elev-low-nanbin @14700`）+ 每条支路 1 个岔口机位（主路 S=StartS−48）+ 1 个环线中段机位（`WorldPlaceTruckOnBranch`）+ 每个支路停靠点 1 个机位 → 重庆共 14+3+4+4+8 = 33 张。西安/成都机位不变（高程自动跟随）。
- **断言**：
  - 原 `[World][Assert] city=… => PASS (XL-A)` 口径不变（建筑/停靠/地标/里程不变）。
  - 新增 `[World][Assert] terrain city=… elevation=a..b m (relief r m) … => PASS (M5 elevation)`。
  - 新增 `[World][Assert] branches city=chongqing roads=4/4 km=9.87 signals=6 stops=8 pois=8 buildings=… trees=… => PASS (M5 branches)`（仅重庆；每环线 2 个停靠点 = 8 个支路 POI，一条主 POI + 一条附加停靠）。
  - `nav` 脚本打印 `[Nav][Test] … => PASS` 与 `[Nav][Auto]` 汇总；`nav` 不逐 zone 巡完，城市断言以 `chongqing` 脚本为准。

---

## 5. 文件 / 改动清单
| 文件 | 改动 |
|---|---|
| `ShanhaiWorld.h` | `FShanhaiBranchRoad`、`ElevKnots`、`Branches`、`FShanhaiWorldStats` M5 字段、`FShanhaiWorldPoi.{WorldZ,bBranch,BranchId,BranchS}`、`FShanhaiWorldRuntime.{NavRoadId,NavRoadS,LastDiscoveryRoadId}`、高程/支路查询声明；`#include "ShanhaiRoute.h"` |
| `ShanhaiWorld.cpp` | 高程剖面（Hermite）、城市/走廊/支路高程、路线缓存、支路/停靠查询、`CityNearestS/AtXY`、`BranchFrameAt` |
| `ShanhaiWorldGen.cpp` | `At/Box` 叠加高程、支路上下文、`BuildBranch/BuildCityBranches/BuildBranchArteryMarking`、主路岔口让位（人行道/树/灯/车/楼/远景）、`AddPerson/Prop/Vehicle` 高程、支路 POI 进 `WorldRt.Pois`、`WorldElevationAt*`、`WorldPlaceTruckOnBranch`、`TickNavigation` + Nav 会话 API、支路发现 `NotifyRoad`、统计累计、日志 |
| `ShanhaiCityRecipe_Chongqing.inl` | `ElevKnots`（8–62 m）、4 条支路控制点/停靠点、`PlayKm/Blurb` 文案 |
| `ShanhaiCityRecipe_Xian.inl` / `_Chengdu.inl` | 仅追加 `ElevKnots`（2.4–9.2 m / 1.8–9.0 m） |
| `ShanhaiCorridors.inl` | 仅追加 `ElevKnots`（portal 连续） |
| `ShanhaiRecipeHelpers.inl` | 追加 `MkBranch/MkElev`（未改既有签名） |
| `ShanhaiNav.h/.cpp`（新） | 路网图、A*/Dijkstra、目的地解析、多途经点排序、规划/指引/偏离重算、探索、自检、`ProjectDrive` |
| `ShanhaiGameMode.h` | `#include "ShanhaiNav.h"`；public Nav accessor + `GetTruckWorldPos/Yaw`；`FShanhaiUi.Nav*` 字段；私有 Nav 状态；4 个高程/支路 helper 声明 |
| `ShanhaiTruck.cpp` | **仅 3 处**：`TerrainHeight()` world 分支返回 `WorldElevationAtXY`；`TickTruck` 投影/限宽改为 world 模式 `ShanhaiNav::ProjectDrive`（支路上 `Truck.S=StartS`、`Truck.Lateral=9`、`bAtBay=false`）；`UpdateTraffic` world 模式 `RoadZ=WorldElevationAtCompS(C.S)` |
| `ShanhaiWorldAuto.cpp` | `nav` 脚本、`chongqing` 巡拍高程/支路机位、M5 断言行、`FWorldAutoSpot.BranchId/BranchS` |
| `ShanhaiGameMode.cpp` | **未改**（`nav` 白名单与 `nav` 运行 hook 由 career-company/lead 落盘；已确认白名单含 `nav`） |
| `ShanhaiUI.*` / `ShanhaiCareer.*` / `ShanhaiExplore.*` | **未改**（UI=company-ui；Career/Explore=career-company） |

---

## 6. 给 career-company 的探索口径（已在消息中确认）
- 支路 road id：`cq_airport_loop / cq_guanyinqiao_loop / cq_nanbin_loop / cq_ciqikou_loop`；`NotifyRoad(Career,"chongqing",<id>)` 在玩家驶上支路时触发（`WorldRt.NavRoadId` 变化）。
- 支路 POI：`cq_airport_logistics / cq_jiujie_parking / cq_haitangxi_pier / cq_shapingba_oldstreet`（主 4）+ `cq_airport_coldchain / cq_jiujie_nightmarket / cq_haitangxi_view / cq_shapingba_teahouse`（辅 4）；均为 `CityId=chongqing` 的 `NotifyStop`。
- 建议 `ShanhaiExplore`：重庆 `RoadTarget=1→5`、`StopTarget=8→12`（43 个可发现停靠）；成就 `cq_branches` 用 `RoadsFound` 含 4 个 `chongqing|cq_*_loop`（旧档不含 → 不误解锁）。`ShanhaiWorld::CityBranches("chongqing")` / `CityBranchStops` 可列清单。

---

## 7. 已知风险 / 限制
- 高程是**沿路弧长的一维剖面**（非全局 2D 高度场）：广场/建筑/树/河岸/停靠都取所在 S 的路面高程，因此横坡为零；远景地面（±260 m 草带）与主路同高。重庆 hilly 感主要来自纵向长坡（最大 ~3%）、发卡弯两侧高差与盘龙多层回环；未做山坡地形网格/挡墙。
- 河带水面仍相对路面 −2.35 m（沿低水位河段布置：洪崖洞/朝天门 10–20 m、南滨路 8–12 m）；桥面/隧道/服务区构件随走廊高程整体抬升。
- 支路是「主路两岔口之间的旁路环线」（loop = 支路 + 主路区间），不是自闭合的独立环岛；岔口 `EndS` 为无灯汇入。
- 支路沿街楼稀疏（约 0.085 密度、步进 86–110 m）；不设塔楼，主要靠主路天际线。
- 导航图边几何为 8 m 采样 + 节点间直连；转向指令在换路/≥28° 时给出；同一路名内的小弯不单独播报。公交/车流不沿支路行驶（仅主路）。
- **未自动化项**：21690 岔口 61.5° 左转的物理转向（自动脚本用 `WorldPlaceTruckOnBranch` 落在支路口再自动行驶；`nav` 截图 02–07 均为支路行驶/到达/偏航重算的真实驾驶）。实车手动左转/汇入仍建议 QA 手测一次。
- 修复记录：`NearestBranchPoint/ProjectBranch` 的「到支路距离」原实现用 `P → F.Pos + F.Right·Lat` 反算（对离路远的点在数值上恒≈0）→ 导致 `ProjectDrive` 的最近支路候选总是错的（不能捕捉上支路）且 `BranchBlocked` 过度剔除主路物件；已改为真正到中心线最近点的距离 `|P − F.Pos|`。
- `ShanhaiExplore.*`、`ShanhaiCareer.*`、`ShanhaiUI.*` 本线未改；探索目标/成就/地图 HUD 由对应 owner 接入，接入前 `Nav*` 字段无绘制但 API 可用。
- 未实测项：`xian/chengdu/corridor` 本轮未重跑（仅加了 `ElevKnots` 数据 + `Box/At` 统一高程，逻辑同重庆）；性能 bench 未重跑（`chongqing` 8 zone `maxBuildMs=381 ms`，支路所在 zone 构建 ~200–400 ms，需 lead 统一 bench）。

---

## 8. 实跑证据（2026-12-22 最终轮）

### 8.1 `nav` 脚本 — `artifacts/ue/wc-nav9.log`（2026-12-22 15:38:56–15:43:37，0 Fatal / 0 Assertion / 0 Ensure；12 张截图）
- **自检 PASS (0 failures)**：`[Nav][Test] graph: nodes=146 edges=298 exploredTotal=236.45km warnings=0`；`branch edges=24 (19.75 km of directed edges, 9.87 km physical)`；A* = Dijkstra 6/6 组同值：
  - cq hub → 空港物流园（走 `cq_airport_loop`）22869 m/1683 s（A* expanded 56 / Dijkstra 58）
  - 九街停车场 → 盘龙（支路→干道）3569 m/304 s；海棠溪码头 → 沙坪坝老街口（两段支路）4598 m/422 s
  - 重庆 → 西安（渝陕走廊）65034 m/4515 s；成都 → 空港物流园（成渝走廊）44560 m/2653 s；解放碑 → 海棠溪观景台 15225 m/1112 s
  - `route to 空港物流园 uses cq_airport_loop: PASS`；`multi-waypoint order: 沙坪坝老街口 → 海棠溪码头 → 九街停车场 → 空港物流园 | optimised 24851 m vs given 37350 m => PASS`；`guidance: next='左转进入 磁器口—沙坪坝老街环线' in 11280m / remaining 24.9km … insts=11 => PASS`；`deviation+reroute: before … 12585m remaining | off-route 70m -> rerouted=1 #2 new 12590m … => PASS`；`exploration: reset=0, branch walk marked 9 edges (12.42 km) => PASS`；`destination resolve (branch poi id / 中文名 / city / POI-first slug / lm: landmark / corridor landmark / branch road) => PASS`；`destinations listed: 135`
- **支路驾驶到站**（入口重置 `WorldPlaceTruckOnBranch("cq_airport_loop", 26)` 后自动纯追踪）：
  - `[Nav][Auto] DRIVE RESET: … ok | 1154m / 119s | road='cq_airport_loop' branchS=26`
  - `branch entry: … branchS=72 | travelled=46/1154`（`ue-wc-nav-02-branch-entry.png`）
  - `mid-loop: … branchS=620 | travelled=594/1154`（`ue-wc-nav-03-airport-loop.png`）
  - `arrival: dest=空港物流园 total=1154m travelled=1140m reroutes=0` → `ARRIVED … branchS=1174 | travelled=1148/1154m remaining=6m … arrived=1`（`ue-wc-nav-04-arrival.png`）
  - `ARRIVAL SUMMARY: … NotifyRoad cq_airport_loop recorded=1 (1=expected) | explored 6.04/236.45 km (8/298 edges)`；`explored` 随行驶逐段增长（1.88→4.76→6.04 km）
- **live 偏航重算**：`deviation setup: route on the artery S=21250 -> 空港物流园 = 1620m (ok), first '稍向左进入 渝北空港物流园环线' in 440m` → `DEVIATION: truck moved onto the loop at BS=300 … (travelled 24/1620m)` → 0.55 s 后 `[Nav] reroute #1: 1 remaining target(s), new route 880 m / 91 s` → `DEVIATION DETECTED + LIVE REROUTE #1: … old route 1620m -> new route 880m / 91s … remaining 880m`（`ue-wc-nav-05-deviation-reroute.png`，HUD 显示「已重算 1 次」）→ `rerouted loop … branchS=620 | travelled=320/880`（`ue-wc-nav-06-reroute-loop.png`）→ `arrival: … total=880m travelled=866m reroutes=1` → `REROUTE ARRIVED … branchS=1174 | travelled=874/880m remaining=6m`（`ue-wc-nav-07-reroute-arrival.png`）→ `REROUTE SUMMARY: reroutes=1 … route 1620m -> 880m | branch roads discovered: airport=1 | explored=6.04km`
- **高程机位**：`elevation samples: S=8500 z=24.5 | S=10390 z=59.6 | S=14700 z=8.2 | S=20700 z=55.2 m`；截图 `ue-wc-elev-01-lizi-climb.png`（李子坝长坡）、`ue-wc-elev-02-lizi-crest.png`（山道高点）、`ue-wc-elev-03-nanbin-river.png`（南滨路江岸）、`ue-wc-elev-04-panlong-high.png`（盘龙高架）。
- **多途经点**：`multi-waypoint (optimised order): ok | 沙坪坝老街口 → 海棠溪码头 → 九街停车场 → 空港物流园 → total 24805m / 2104s | legs=4 insts=11 | next='左转进入 磁器口—沙坪坝老街环线' in 11234m`（给定顺序为 37304 m）；截图 `ue-wc-nav-08-multivisit-route.png`。
- 脚本末尾：`nav script complete: self-test + branch drive/arrival + live deviation/reroute + elevation + multi-waypoint done`。

### 8.2 `chongqing` 巡拍 — `artifacts/ue/wc-chongqing-nav3.log`（2026-12-22 15:48:46–15:51:47，0 Fatal / 0 Assertion；33 张 `ue-wc-chongqing-*.png`）
- `[World][Assert] city=chongqing roadKm=23.27 districts=8 buildings=593 scanned=241 towers=119 landmarks=6 (GLB placed=6 missing=0, need 6) stops=35/35 people=3543 vehicles=1146 lights=339 zonesBuilt=8 maxBuildMs=381 | targets: road>=20km districts>=6 buildings 500-650 landmarks>=6 stops 25-40 => PASS (XL-A)`
- `[World][Assert] terrain city=chongqing elevation=8.0..62.0 m (relief 54.0 m) | target: 高差 30-60 m => PASS (M5 elevation)`
- `[World][Assert] branches city=chongqing roads=4/4 km=9.87 signals=6 (junctions 4 + internal 2) stops=8 pois=8 buildings=211 trees=1068 | target: +8-10 km, 4-6 signals, 8 POIs (2 per loop: 1 primary + 1 extra) => PASS (M5 branches)`
- 新增机位：`07/10/17` 高程三机位（`elev-climb-lizi` / `elev-crest-lizi` / `elev-low-nanbin`），`11/18/23/29` 四条环线岔口机位，`12/20/25/31` 环线中段机位，`13/14/21/22/26/27/32/33` 八个支路停靠点机位；共 33 张。
- 支路日志：`[World][Branch] cq_ciqikou_loop … len=2527.7m junctionS=11280..13380 elevBase=38.3 bump=2.0 stops=2 buildings=48 signals=1`（其余三条同格式：airport 2292.7m、guanyinqiao 2369m、nanbin 2685m）；zone 构建：`branch: roads=4 km=2.53 buildings=48 stops=2 signals=1 trees=276 people=6 vehicles=…`。

### 8.3 截图清单（`artifacts/ue/`）
- `ue-wc-nav-01-route-start.png`（干道导航 HUD + 指引 80m）、`02-branch-entry.png`（进入空港环线，HUD「到达 空港物流园 1.1 km」）、`03-airport-loop.png`（环线中段）、`04-arrival.png`（到站：黄色停靠位+发光桩+HUD 到达）、`05-deviation-reroute.png`（偏航重算后 HUD「已重算 1 次」+ 880m）、`06-reroute-loop.png`、`07-reroute-arrival.png`、`08-multivisit-route.png`（多途经点 24.8 km）。
- `ue-wc-elev-01-lizi-climb.png`、`02-lizi-crest.png`、`03-nanbin-river.png`、`04-panlong-high.png`。
- `ue-wc-chongqing-01..33-*.png`（含 4 环线岔口/中段/8 停靠点/3 高程机位；见 `wc-chongqing-nav3.log` `Shot ->` 列表）。
- 推荐归档：`ue-wc-nav-01/02/04/05/07/08`、`ue-wc-elev-01..04`、`ue-wc-chongqing-11/12/13/29/31/32`。

### 8.4 已知偏差 / 未自动化项
- `nav` 的物理 T 口左转（21690 岔口 61.5°）未由自动驾驶员完成 → 脚本以入口重置（BS=26）后自动行驶验证支路/导引/到站/重算；T 口左转与 `EndS` 汇入建议 QA 手测。
- 支路停靠点为路侧停靠（不强制进港湾）；`nav` 到站在中心线附近（右侧车道 +1.75 m）判定（`Remaining ≤ 10 m`）。
- 高程为 1D 剖面（见 §7）；支路跟随最近主路高程 + 1.5–2.2 m 缓凸。
- **岔口机位构图（可选项，未改）**：`chongqing` 的 4 个 `*-junction` 机位在 `BuildCityTourSpots` 取 `B.StartS − 48`（主路），在最终 Chase（左后 3/4、13.5 m）下卡车占画面较大、岔口被挡一部分。可选优化：改 `StartS − 90` 或该张临时 `View=Close`（只动 `ShanhaiWorldAuto.cpp` 的 `BuildCityTourSpots`，不动 `ShanhaiTruck.cpp`/全局 Chase，避免作废已拍的 nav/chongqing/weather 图）。本轮未改，以免触发全量重拍。
