# M4 城际走廊扩容（CORRIDOR_M4）

> 负责：corridor-builder · 2026-12-22 05:00–05:40 HKT
> 唯一源码改动：`unreal/Source/Shanhai/ShanhaiCorridors.inl`（+ 本文档）。未改 `ShanhaiWorld*` / 城市 inl / 资产 / README。
> 基线：`be173ab`（M4 三城 XL-A + 地标 R2 导入后的 main）；本次 commit 见 `git log -1 --format=%h`（message 以 `M4 corridors:` 开头）。

## 1. 结果摘要

| 走廊 | id | 实长（`RoadLength`） | 控制点 | 分区（自动 3 段） | 服务区 | 隧道 | 大桥 | 龙门架 | 地标 | 停靠点 |
|---|---|---|---|---|---|---|---|---|---|---|
| 渝陕 G65 | `chongqing_xian` | **17.04 km**（17043.5 m） | 299 | 0–5681 / 5681–11362 / 11362–17044 | 3（渝北 / 华蓥山 / 临潼） | 华蓥山隧道 260 m | 嘉陵江特大桥 280 m | 2 | 兵马俑（临潼） | 3 |
| 成渝 G85 | `chengdu_chongqing` | **16.38 km**（16382.6 m） | 287 | 0–5461 / 5461–10922 / 10922–16383 | 2（大足 / 内江） | 缙云山隧道 260 m | 沱江特大桥 280 m | 2 | — | 2 |

- 端点严格保持：渝陕 `(22,1780) → (1450,6000)`；成渝 `(-3800,900) → (22,1780)`（与三城 portal 共用同一控制点）。
- `C.TargetKm` 保留 22 / 20（设计目标）；`C.BuiltKm` 更新为实测 17.04 / 16.38；`Blurb` 更新。
- 旧 feature / stop id 全部保留；新增第二服务区：`cor_yushan_sa2`（+ stop `cor_yushan_sa2`）、`cor_chengyu_sa2`（+ stop `cor_chengyu_sa2`）。
- 全部 `tunnel` / `bridge` / `service` 完整落在**单个** zone 内（按中点归属 + 区间完全在段内，未跨 7.5 km 边界；已用脚本校验并在实跑日志逐项确认）。

## 2. 实跑断言（原文）

`artifacts/ue/cb-world.log`（`-ShanhaiScript=world`，渝陕 + journey 重庆→西安）：

```
[World][Assert] corridor=chongqing_xian roadKm=17.04 features=8 (services=3 tunnels=1 bridges=1 gantries=2 landmarks=1) stops=3 vehicles=6 people=10 lights=21 zonesBuilt=2 maxBuildMs=50 | targets: 15-25km, 2-3 services, tunnel+bridge, landmarks => PASS (full corridor)
```

`artifacts/ue/cb-corridor.log`（`-ShanhaiScript=corridor`，14 个数据驱动机位；脚本末尾只对**最后激活**的走廊断言 → 成渝）：

```
[World][Assert] corridor=chengdu_chongqing roadKm=16.38 features=6 (services=2 tunnels=1 bridges=1 gantries=2 landmarks=0) stops=2 vehicles=6 people=10 lights=21 zonesBuilt=3 maxBuildMs=70 | targets: 15-25km, 2-3 services, tunnel+bridge, landmarks => PASS (full corridor)
```

- 两份日志 `Fatal error / Ensure condition / Save failed / Critical error / Assertion failed` 计数均为 **0**；正常 `LogExit: Exiting`。
- 说明：`corridor` 脚本的 `WorldLogCorridorAssert` 只打印 `Rt.CorridorId`（最后进入的成渝）；渝陕的断言由 `world` 脚本末尾打印（journey 之后 `CorridorId=chongqing_xian`）。两者合计覆盖两条走廊；未改 `ShanhaiWorldAuto.cpp`。
- `cb-world.log` 中三城 `[World][Assert] city=…` 为部分访问（world 巡拍只进部分街区）而显示 PENDING，与走廊改动无关；三城 XL-A 的 PASS 由 world-core/city 各自实跑覆盖。
- `cb-corridor.log` 关键构建行：`corridor=chongqing_xian length=17043.5m ctrl=299 zones=3 | dropS=13154.0 | pois=3 landmarks=1`；`corridor=chengdu_chongqing length=16382.6m ctrl=287 zones=3 | dropS=8904.0 | pois=2 landmarks=0`；`[World][Landmark] placed xa_bingmayong group=landmark/xian/xa_bingmayong pos=(V(X=152947.06, Y=522607.89)) yaw=11.2 parts=1`。
- 构建：`Build.bat ShanhaiEditor Win64 Development -Project=…\Shanhai.uproject -WaitMutex -FromMsBuild` → `Result: Succeeded`（DLL 2026-12-22 05:32:44；`artifacts/ue/cb-build.log`）。

## 3. 路线（控制点概览）

两条路线均用 Python 镜像 `FShanhaiRoute`（24 子步 Catmull-Rom + 2 m 等弧长）做几何校验，再以 57 m 间距采样控制点；起点/终点前 57 m 处插入与城市切线一致的过渡点（C1 方向衔接），并用 10 / 8 遍 Laplacian 平滑消除采样折角。校验脚本在 `artifacts/corridor_m4/`（`route_analyze.py` / `design_routes.py` / `emit_inl.py`，artifacts 不入库）。

### 3.1 渝陕 G65 `chongqing_xian`（17.04 km，299 控制点）

设计：从重庆 portal 向 +Y 出城 → 沿 y≈3000–3900 向东北东长弧（x 22→6677）→ 在 x≈6600 处北折（y 3900→5800）→ 沿 y≈5800 西行回到 x≈200 → 在 x≈100–350 处宽 U 弯（R≈300）掉头 → 沿 y≈5750–5850 东行 → 以 R=300 的入城弧从南侧正切进入西安 portal `(1450,6000)`。
包围盒：x [22, 6677] · y [1780, 6000]。每 km 路点（S: x,y）：
`0:(22,1780) 1000:(465,2647) 2000:(1405,2972) 3000:(2395,3112) 4000:(3386,3238) 5000:(4369,3418) 6000:(5331,3692) 7000:(6301,3930) 8000:(6664,4773) 9000:(6143,5587) 10000:(5175,5801) 11000:(4178,5750) 12000:(3193,5579) 13000:(2211,5389) 14000:(1230,5199) 15000:(251,5234) 16000:(565,5833) 17000:(1443,5957) 17044:(1450,6000)`

几何校验（脚本）：**minR ≈ 127 m**（@S≈7244，桥前弯道）；**自交 0**；非相邻路段最小间距 526 m；与三城路网净距（排除 portal 邻域）：重庆 250 m、西安 247 m、成都 4033 m。与 CQ XL-A 东/北侧路网、XA 南缘均不冲突。

### 3.2 成渝 G85 `chengdu_chongqing`（16.38 km，287 控制点）

设计：从成都 portal `(-3800,900)` 先以 R=200 的右转弧立即北折（避开 CQ XL-A 西环 x≈-3450 与 (-3120, 630–1000) 的纵向段，**不再像 P1 原型那样穿过重庆西环**）→ 沿 x≈-3600→-3820 北行至 y≈3000 → 在 y≈3500 东行（x -3650→-1150）→ x≈-780 北折至 y≈4900 → 沿 y≈4900 西行到 x≈-3050 → **R=335 的 180° 半圆 U 弯**（x≈-3050，y 4930→5600）→ 沿 y≈5500 东行至 x≈-780 → R=350 弧右转南下（x≈-430）→ 直行南下 x≈-420 至 y≈3600 → 经 (-135,3097)/(24,2164) 直入重庆 portal `(22,1780)`。
包围盒：x [-3849, 47] · y [900, 5593]。每 km 路点：
`0:(-3800,900) 1000:(-3769,1729) 2000:(-3808,2709) 3000:(-3393,3477) 4000:(-2396,3529) 5000:(-1398,3466) 6000:(-775,3998) 7000:(-1061,4850) 8000:(-2055,4907) 9000:(-3054,4931) 10000:(-3088,5590) 11000:(-2089,5558) 12000:(-1093,5470) 13000:(-427,4961) 14000:(-439,3962) 15000:(-135,3097) 16000:(24,2164) 16383:(22,1780)`

几何校验（脚本）：**minR ≈ 97 m**（两处：S≈54 的成都 portal 起步弧、以及西南段一处弯道；其余 ≥120 m）；**自交 0**；非相邻路段最小间距 321 m；与三城路网净距（排除 portal 邻域）：重庆 132 m（S≈590 处贴近 CQ 西环）、成都 234 m、西安 2057 m。**如实说明：成渝 minR 未达 120 m 目标（最紧 ~97 m，短促但可开）；渝陕达标（127 m）。**

## 4. Features（按新 S 重排）

### 4.1 渝陕 `chongqing_xian`（L=17043.5 m；zone 边界 5681 / 11362）

| Slug | 名称 | Kind | S0–S1 (m) | 长度 | Lat | 归属 zone | 说明 |
|---|---|---|---|---|---|---|---|
| `cor_yushan_gantry_0` | 渝陕高速 | gantry | 70–70 | — | 0 | 1 | 出城龙门架 |
| `cor_yushan_sa` | 渝北服务区 | service | 1500–1740 | 240 m | 22 | 1 | 首个服务区（停留点 1604） |
| `cor_yushan_tunnel` | 华蓥山隧道 | tunnel | 4300–4560 | 260 m | 0 | 1 | 生成器建隧道壁/顶/洞门/灯 |
| `cor_yushan_bridge` | 嘉陵江特大桥 | bridge | 7200–7480 | 280 m | 0 | 2 | 桥面护栏/桥墩/水面（z=-9） |
| `cor_yushan_sa2` | 华蓥山服务区 | service | 9000–9240 | 240 m | 22 | 2 | **新增**第二服务区（停留点 9104） |
| `cor_lintong` | 临潼服务区 | service | 13050–13300 | 250 m | 22 | 3 | 走廊 76.6–78.0% 处 |
| `cor_lintong_terracotta` | 兵马俑（临潼） | landmark | 13700（S0=S1） | — | 24 | 3 | slug `xa_bingmayong` / folder `xian`；**front-edge 原点**：正面在 Lat=24 处朝路，主体向路外延伸 82 m、宽 116 m、高 18.46 m；位于走廊 80.4% 处，临潼服务区之后约 400 m；生成器 `PlaceLandmark` 自动朝路（yaw=11.2°），未压路（路缘 11.2 m、护栏 ~10.1 m、行道树带 12.8–20 m，正面留 24 m） |
| `cor_yushan_gantry_1` | 陕界 · 西安 | gantry | 15800–15800 | — | 0 | 3 | 92.7% 处 |

### 4.2 成渝 `chengdu_chongqing`（L=16382.6 m；zone 边界 5461 / 10922）

| Slug | 名称 | Kind | S0–S1 (m) | 长度 | Lat | 归属 zone | 说明 |
|---|---|---|---|---|---|---|---|
| `cor_chengyu_gantry_0` | 成渝高速 | gantry | 70–70 | — | 0 | 1 | 出城龙门架 |
| `cor_chengyu_sa` | 大足服务区 | service | 1450–1690 | 240 m | 22 | 1 | 停留点 1554 |
| `cor_chengyu_bridge` | 沱江特大桥 | bridge | 4200–4480 | 280 m | 0 | 1 | |
| `cor_chengyu_tunnel` | 缙云山隧道 | tunnel | 7000–7260 | 260 m | 0 | 2 | |
| `cor_chengyu_sa2` | 内江服务区 | service | 8800–9040 | 240 m | 22 | 2 | **新增**第二服务区（停留点 8904） |
| `cor_chengyu_gantry_1` | 重庆 · 绕城 | gantry | 15000–15000 | — | 0 | 3 | 91.6% 处 |

> 生成器按区间中点归属 feature：bridge 7340 / tunnel 4430 / sa 1620 / sa2 9120 / lintong 13175 均远离 5681、11362 边界；成渝 bridge 4340 / tunnel 7130 / sa 1570 / sa2 8920 均远离 5461、10922 边界 → 不会出现「跨段被 clamp、多一个洞门/桥台」。
> `service` 的 `Lat=22` 是既有约定的保留字段（`BuildServiceArea` 固定把广场/建筑画在右侧 Half+16.5 起），未改语义。

## 5. Stops（走廊服务区停靠点）

| Stop id | 名称 | Type | S (m) | Lat | Radius | 所属走廊 | 备注 |
|---|---|---|---|---|---|---|---|
| `cor_yushan_sa` | 渝北服务区 | service | 1604 | 12.0 | 20 | 渝陕 | 旧 id 保留；位于 sa 区间内（1500–1740） |
| `cor_yushan_sa2` | 华蓥山服务区 | service | 9104 | 12.0 | 20 | 渝陕 | **新增**；区间 9000–9240 内 |
| `cor_yushan_lintong` | 临潼服务区 | service | 13154 | 12.0 | 20 | 渝陕 | 旧 id 保留；区间 13050–13300 内；`DropStopId`（最后一个 stop） |
| `cor_chengyu_sa` | 大足服务区 | service | 1554 | 12.0 | 20 | 成渝 | 旧 id 保留；区间 1450–1690 内 |
| `cor_chengyu_sa2` | 内江服务区 | service | 8904 | 12.0 | 20 | 成渝 | **新增**；区间 8800–9040 内；`DropStopId`（最后一个 stop） |

- 顺序：渝陕 `sa → sa2 → lintong`；成渝 `sa → sa2`，保证「走廊 DropS = 最后一个停靠点」仍指向临潼/内江。
- 停靠点全部右侧（Lat>0），`S` 取服务区 S0+104（旧版 S0+104 的同一偏移），落在 service 区间内部；`cor_lintong_terracotta` 是 feature 不是 stop。
- 兼容性：`ShanhaiMarket.cpp` 只按 id 引用 `cor_yushan_sa` / `cor_yushan_lintong` / `cor_chengyu_sa`（`feat_xa_bingmayong`、`feat_cor_yushan`、`feat_cor_chengyu` 及动态走廊单），**没有硬编码走廊 S/距离**；旧 id 全保留，新 `*_sa2` id 尚未被合同引用（可供后续使用）。`ShanhaiExplore` 只按 `xa_bingmayong` slug 发现，无 S 硬编码。
- `xa_linTong`（西安 inl 中 S=3708 的占位 stop，城内跳过）未改（不属本文件范围）。

## 6. 实跑与截图

命令（单 UE 实例；先确认无 `UnrealEditor/UnrealEditor-Cmd/cl`）：

```
UnrealEditor.exe C:\code\driver\unreal\Shanhai.uproject -game -windowed -ResX=1440 -ResY=900 -nosplash -log ^
  -abslog=C:\code\driver\artifacts\ue\cb-corridor.log -ShanhaiScript=corridor -DisableAllScreenMessages
UnrealEditor.exe … -abslog=C:\code\driver\artifacts\ue\cb-world.log -ShanhaiScript=world -DisableAllScreenMessages
```

- `corridor`：14 个数据驱动机位（渝陕 8 + 成渝 6），跨走廊自动 `EnterWorldCorridor`、跨 zone 自动建/卸。新图 `artifacts/ue/ue-wc-corridor-01..14-<slug>.png`（1440×900，05:33–05:34）：
  `01-cor_yushan_gantry_0`、`02-cor_yushan_sa`、`03-cor_yushan_tunnel`、`04-cor_yushan_bridge`、`05-cor_yushan_sa2`、`06-cor_lintong`、`07-cor_lintong_terracotta`、`08-cor_yushan_gantry_1`、`09-cor_chengyu_gantry_0`、`10-cor_chengyu_sa`、`11-cor_chengyu_bridge`、`12-cor_chengyu_tunnel`、`13-cor_chengyu_sa2`、`14-cor_chengyu_gantry_1`。
  旧 P1 的 12 张 corridor 图已备份到 `artifacts/ue/archive-corridor-p1/`（artifacts 不入库），旧编号的过期图已移出 `artifacts/ue/` 根目录以免混淆。
- `world`：`artifacts/ue/cb-world.log`（05:35–05:37）；新图 `ue-wc-01..15-*.png`（旧图备份 `artifacts/ue/archive-world-pre-corridor/`）。走廊段：`10-corridor-bridge`（bridge 机位 = S0+45 = 7245）、`11-corridor-tunnel`（mid = 4430）、`12-corridor-lintong`（landmark 机位 = S0−max(45,2×24+20) = 13632；由 world-core 在 `6f7433e` 改为数据驱动）。
- journey 流式（同会话，无加载屏）：`route composed: kind=journey … length=52628.4m ctrl=405 zones=17`（P1 为 7,603 m / 3 zones）→ `BUILD corridor:chongqing_xian:s1 [23269..28951]`（49 ms，activeZones=2）→ `journey boundary crossed: S=23445.0 (city zone ends 23269.4) activeZones=1` → `BUILD corridor:chongqing_xian:s2 [28951..34632]`（50 ms）→ 传送至西安 portal 后 `BUILD city:xian …`（见 `cb-world.log`）。整段 0 Fatal / 0 Ensure / 0 Save failed。
- 截图自检：`04-cor_yushan_bridge` 可见桥面护栏/桥灯与弯道；`03-cor_yushan_tunnel` 为洞内；`06-cor_lintong` 可见右侧服务区广场/绿线停靠位/车辆/行人；`12-corridor-lintong` 右上可见「秦始皇帝陵博物院」入口牌与博物馆轮廓（被右侧行道树部分遮挡）；`07-cor_lintong_terracotta`（corridor 机位 S0−12=13688）**只拍到高速/松林，未把博物馆收入画面**（见局限）。

## 7. 对其它脚本的影响

- `corridor`：机位由 Features 自动生成（`service=S0+70`、`tunnel=mid`、`bridge=mid+20`、`gantry=S0+8`、`landmark=S0−12`），从 12 个变为 14 个；tag 变化导致文件名编号变化（旧图已归档）。
- `world`：world-core `6f7433e` 已把走廊机位改为数据驱动（`CorrFeatureS`：bridge=S0+45、tunnel=mid、landmark=S0−max(45,2|Lat|+20)），不再硬编码 2185/1390/3652；journey 17 zones 自动适配（CQ 8 + 渝陕 3 + XA 8）。
- `bench`：`highway` 场景仍为 `EnterWorldCorridor("chongqing_xian")` + `WorldPlaceTruck(2480, 2.15, 12)`；S=2480 在新布局中位于渝北服务区（1500–1740）之后、华蓥山隧道（4300–4560）之前的开放高速直段（leg A），仍在开放高速采样。bench 需由 world-core 在合并后干净重跑。
- 存档/合同/探索：无 schema 变更；旧 id 保留；新增 2 个 stop id（`cor_yushan_sa2`、`cor_chengyu_sa2`）。

## 8. 已知局限（诚实）

1. **压缩示意**：两条 15–25 km 走廊仍是「压缩连续走廊」，并非真实 G65/G85 里程/线形；为在 15–25 km 内做出真实向前行驶感，采用大回环/蛇形展线（渝陕东侧大环 + 西端 U 弯；成渝绕重庆西环的盆地蛇形 + 180° U 弯）。无高程（全 z=0，平路），「山势/长下坡」仅由地形主题（hills/basin）与弯道体现。
2. **成渝 minR ≈ 97 m**（两处：成都 portal 起步弧、西南段弯道），未达 120 m 目标；渝陕 minR ≈ 127 m 达标。均无自交，非相邻路段间距 ≥321 m。
3. **`corridor` 脚本只断言最后激活走廊**（成渝）；渝陕断言在 `world` 日志中。未改 `ShanhaiWorldAuto.cpp`（world-core 所有）。
4. **兵马俑入镜**：landmark 在 S=13700、Lat=24（front-edge 原点、正面朝路、不压路）。`world` 机位 13632 只在右上角拍到入口牌/馆体轮廓，被右侧行道树部分遮挡；`corridor` 的 `S0−12` 机位基本拍不到（离 landmark 中心太近、且偏侧）。若要 hero 图，建议 world-core 调整机位（如 S0−70、或把 landmark 机位与 `cor_lintong` 服务区机位分开）或后续把 Lat 调到 15–18（但会与行道树带 12.8–20 m 冲突，需生成器对 landmark 段让树）。本轮未改生成器。
5. **桥/隧段的行道树**：`BuildCorridorFurniture` 按整 zone 铺树/灌木，不按 bridge/tunnel 区间屏蔽 → 大桥/隧道口附近仍有行道树（既有生成器行为，P1 亦如此）；水面在 z=−9，追尾机位基本看不到跨江感（既有局限）。桥/隧长度 260–280 m，未做斜拉桥/双洞等专门模型。
6. **服务区**：沿用生成器既有简模（真实 GLB 便利店/餐厅小楼 + 程序化雨棚/停车位/标牌 + 车辆/行人/树）；新增「华蓥山服务区」「内江服务区」共用同一套生成器与相同布局，仅名称/位置不同。
7. **未做的事**：未改 `docs/WORLD_CORE_NOTES.md`（world-core 维护，其中走廊长度/停靠点表仍是 P1 旧值 4.59/7.2 km，需其同步）、未改 README/SOP_STATUS/城市文档；未重跑 bench、market/multistop/explore 等玩法脚本（gameplay 只按 id 引用，无 S 硬编码，理论兼容）；未重新打包。
8. 几何校验为 Python 镜像实现（与 C++ `FShanhaiRoute` 同算法），实跑 `RoadLength` 17,043.5 / 16,382.6 m 与脚本 17,044 / 16,383 m 吻合；minR 为 2 m 采样三点曲率估算，非 C++ 断言。

## 9. 复现/校验

- 生成与校验脚本：`artifacts/corridor_m4/{route_analyze.py,design_routes.py,emit_inl.py}`（不入库；`emit_inl.py` 从校验后的控制点生成 `ShanhaiCorridors.inl`）。
- 构建日志：`artifacts/ue/cb-build.log`；实跑日志：`artifacts/ue/cb-corridor.log`、`artifacts/ue/cb-world.log`；截图：`artifacts/ue/ue-wc-corridor-*.png`、`artifacts/ue/ue-wc-*.png`（artifacts 均不入库）。
- 文件格式：`ShanhaiCorridors.inl` UTF-8 无 BOM、CRLF（161 行）、无 mojibake。
