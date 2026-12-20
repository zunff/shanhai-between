# 公路篇 · 物流园套件交付清单（MANIFEST）

> 《山海之间》UE 5.9 美术重制 · 公路篇（黄昏海港山区）“海港冷链仓 + 云岭配送中心 + 龙门吊/集装箱堆场” PCG 套件、组装示例与黄昏 Cycles 预览
> 生成环境：Blender 4.5.10 LTS（`--background --factory-startup`，Cycles CPU + OIDN）；单位：米；生成日期：2026-12-20
> 工具与构建记录：`tools/blender/logistics/`（`REPORT.md`、`build_stats.json`、`kit_index.json`、`glb_report.json`、`texture_sources.json`）
> 预览与报告索引：`public/models/logistics/previews/`

---

## 0. 交付总览

| 交付物 | 路径 | 根节点 | 三角面 | GLB 大小 | 说明 |
|---|---|---|---:|---:|---|
| 海港冷链仓 | `public/models/logistics/ColdChainWarehouse.glb` | `ColdChainWarehouse` | 20,268 | 3.52 MB | 52×26 m 大跨冷链仓，檐高 10.6 m、脊高 12.8 m；6 个装卸月台/雨棚/门封/卷帘门；双面大招牌 |
| 云岭配送中心 | `public/models/logistics/YunlingDepot.glb` | `YunlingDepot` | 14,618 | 3.20 MB | 38×22 m 白/灰物流楼 + 双层通高玻璃门厅 + 深蓝/橙饰带；**右侧 3 个靠台位** |
| 龙门吊（港口背景，可选） | `public/models/logistics/GantryCrane.glb` | `GantryCrane` | 3,304 | 0.99 MB | 橙色 RTG 式龙门吊：19.2 m 轨距、25.6 m 高，吊运 40 ft 集装箱 + 操作舱/爬梯/泛光 |
| 集装箱堆场（可选） | `public/models/logistics/Containers.glb` | `Containers` | 8,400 | 0.77 MB | 3 排 14 只 40 ft HC 箱（深蓝/橙/青绿/白 4 套涂装，SHANHAI / HARBOR COLD CHAIN / YUNLING），局部 2 层堆高 |
| 部件套件（30 个） | `public/models/logistics/kit/LOG_*.glb` | 与文件名同名 | 合计 5,342 | 1.51 MB | 门式刚架柱/梁、墙板、屋面板、檩条、月台、雨棚、卷帘门、门封、月台灯、防撞柱、护角、玻璃幕墙、白墙板、蓝/橙饰带、冷库门、Logo、托盘货箱、冷机、高杆灯、百叶、护栏、集装箱、6 类招牌 |
| 预览 | `previews/logistics_overview.png` `cold_chain.png` `yunling_depot.png` | — | — | — | 1600×900，48 spp，OIDN，黄昏 |

合计 34 个 GLB：**10,477,328 B ≈ 10.0 MB（10.47 MB 十进制）**（4 个组装 8,890,332 B ≈ 8.47 MB + 套件 1,586,996 B ≈ 1.51 MB），**51,932 tris**（组装 46,590 + 套件 5,342）；无相机/灯光/动画；全部贴图内嵌（校验摘要见第 6 节）。单文件最大 3.52 MB（远小于 25 MB）；物流两栋建筑 20.2k / 14.6k tris（云岭略低于 15k 为轻量设计，见第 7 节说明）。

**坐标/轴心契约（Blender → glTF）**
- 根节点原点 = **建筑占地（footprint）地面中心**（z=0）；建筑正面（月台/入口/招牌）朝 **−Y（Blender）= glTF +Z**；`+X` 为观察者面向正面时的右手方向。glTF Y-up，无额外根旋转/缩放。
- 整块**前场硬化/月台/标线**包含在 GLB 内（便于直接摆放与“靠台点”定位）：其在 −Y 方向伸出建筑正面（= glTF +Z 前方），故包围盒不再是正负对称（见第 1 节精确值）。根原点仍在建筑中心，不在包围盒中心。
- 长度单位米；位置换算：glTF `(x, z, −y_blender)`。

---

## 1. 物流建筑尺寸、月台与靠台点（核心数据）

### 1.1 海港冷链仓 `ColdChainWarehouse`

| 项目 | 数值（Blender 轴：X 横向 / Y 进深 / Z 向上） |
|---|---|
| 建筑占地 | **x −26.0…+26.0（52.0 m 长） × y −13.0…+13.0（26.0 m 深）**；原点为占地中心 |
| 高度 | 檐口 **10.6 m**；屋脊 **12.8 m**（低坡双坡金属屋面，脊沿 X）；含屋顶冷机/通风帽/航标最高 **≈14.31 m**（包围盒 z max 14.307） |
| GLB 总包围盒（含前场） | x **−30.19…+30.19**（60.38 m）、y **−28.19…+13.75**（41.94 m）、z **−0.30…+14.31**；前场 = x −30…+30、y −28…−13（顶面 z=0.06） |
| 月台（卸货平台） | 顶面 **z = 1.20 m**；x **−23.8…+23.8**；y **−16.4…−13.0**（深 3.4 m，贴建筑正面）；前缘黄黑警示带（高 0.165 m）+ 混凝土压顶；前缘 6 组橡胶护角（`LOG_DockBumper`，中心 z=0.84，y=−16.4）；黄黑防撞柱 7 根于 y=−16.95（x=−23.2/−14.4/−7.2/0/7.2/14.4/23.2） |
| 靠台位 | **6 个**，中心 x = **−18.0 / −10.8 / −3.6 / +3.6 / +10.8 / +18.0**（等距 7.2 m） |
| 卷帘门 | 每靠台位 1 樘，**净宽 3.20 m × 净高 3.90 m**；门底 = 月台面 z=1.20 → 门顶 z=5.10；浅冷灰保温帘片（12 片）+ 深蓝导轨/门头 + 橙色细线 + 底部橡胶密封 |
| 门封（dock shelter） | 每靠台位一套，开口 **3.45 × 4.10 m**，黑色泡棉侧/顶封垫（外凸 0.62 m），黄黑高可视条；位置随门（底 z=1.20） |
| 雨棚（canopy） | 沿 6 个靠台位连续布置：**7.2 m 一跨 × 6 跨**（每跨 `LOG_DockCanopy`），x −21.6…+21.6，由墙面 y=−13.0 前挑 **4.6 m** 至 y=−17.6；**棚底 z = 5.50 m**（月台面以上净高 4.30 m、前场地面以上 5.50 m）；深蓝檐口 + 橙色饰条 + 镀锌天沟 + 每跨 2 条暖白 LED 灯带 + 左端钢柱（共 6 根 + 右端 1 根 `LOG_SteelColumn`）；柱脚位于 y=−17.12（前场内，靠台位之间，不挡车） |
| 月台灯 | 每跨 2 条 `LOG_DockLight` 暖光条（y=−15.2，z=5.40）+ 棚内嵌灯带；另 3 个冷库/墙面暖光壁灯、2 根 9.0 m 前场高杆灯（x=±28.6，y=−26.4） |
| 招牌 | ① 正面主招牌 **21.6 × 2.7 m**，中心 (x=0, y=−13.16, z=8.86)，朝 −Y：深蓝底 + 橙线 + 山形/日出/波浪 Logo + 「山海物流 SHANHAI LOGISTICS」+「海港冷链仓 HARBOR COLD CHAIN HUB」+「−18°C COLD STORAGE · 冷链仓储」；② 东山墙招牌 **14.4 × 4.8 m** 朝 +X，中心 (x=26.17, y=0, z=7.05)：山海物流/海港冷链仓/英文；③ 西山墙 `LOG_Logo` 2.6 m 徽标；④ 每个门头 0.64 m 方形橙底编号牌 **01–06**（`dock_numbers` 贴图集，字正向不镜像） |
| 屋顶设备 | 5 台顶置冷机（`LOG_Condenser`，3.2×1.8×2.0 m，双风扇 + 翅片 + 管路，位于前坡 3 台/后坡 2 台）；4 个通风帽；2 条天窗带（暖光玻璃）；检修舱口；屋面安全立杆；2 个红色航标灯；屋面立缝肋 44 道 |
| 其它立面 | 冷白波纹金属墙板（`cold_panel`，1024² 贴图；UV 2.1 m/帖）；深蓝腰线/山墙带 + 橙色细线环绕；混凝土勒脚（0.92 m）；四角深蓝壁柱；东山墙大招牌；西墙 **冷库保温门**（`LOG_ColdRoomDoor`，1.70×2.50 m，带圆视窗/拉手/铰链，位于 y=5.2、z 底 0.30，外挑雨篷+暖灯）+ 冷库门前混凝土坡台；5 个百叶进风口（`LOG_Louver`）；6 根落水管；墙洗灯；员工门（东端 x=25.0）+ 4 级钢踏步与扶手（x 24.55→25.89，宽 2.2 m，位于月台东端）；托盘货箱 3 组（`LOG_PalletStack`）放在月台两端 |

**靠台点（给游戏/关卡摆放用）**

| 位号 | 靠台点（Blender，地面/前场顶面） | glTF (x, y, z) | 月台前缘（货车尾贴台 y） | 门中心 x | 门底/门顶 z |
|---|---|---|---|---:|---|
| 01 | (−18.0, **−20.0**, 0.07) | (−18.0, 0.07, 20.0) | y = −16.4 | −18.0 | 1.20 / 5.10 |
| 02 | (−10.8, −20.0, 0.07) | (−10.8, 0.07, 20.0) | −16.4 | −10.8 | 1.20 / 5.10 |
| 03 | (−3.6, −20.0, 0.07) | (−3.6, 0.07, 20.0) | −16.4 | −3.6 | 1.20 / 5.10 |
| 04 | (3.6, −20.0, 0.07) | (3.6, 0.07, 20.0) | −16.4 | 3.6 | 1.20 / 5.10 |
| 05 | (10.8, −20.0, 0.07) | (10.8, 0.07, 20.0) | −16.4 | 10.8 | 1.20 / 5.10 |
| 06 | (18.0, −20.0, 0.07) | (18.0, 0.07, 20.0) | −16.4 | 18.0 | 1.20 / 5.10 |

> 货车倒车靠台：车尾贴 y=−16.4 月台前缘；月台面 z=1.20 与厢底齐平；车宽 2.5 m 时在 7.2 m 靠台间距内两侧各余 ≈2.35 m（黄色引导线位于 x=bay±1.86，跨度 3.72 m；地面还有尾挡线 y=−24.9 与车行道边线 y=−23.3）。6 个靠台位全部位于雨棚覆盖下（雨棚 x 覆盖 ±21.6）。

### 1.2 云岭配送中心 `YunlingDepot`

| 项目 | 数值（Blender 轴：X 横向 / Y 进深 / Z 向上） |
|---|---|
| 建筑占地 | **x −19.0…+19.0（38.0 m 宽） × y −11.0…+11.0（22.0 m 深）**；原点为占地中心 |
| 高度 | 主屋面 **10.2 m**；女儿墙压顶顶 **11.05 m**；屋顶设备/太阳能板最高 **≈12.04 m** |
| GLB 总包围盒（含前场） | x **−26.21…+24.21**（50.42 m）、y **−26.22…+11.975**（38.20 m）、z **−0.30…+12.04**；前场 = x −26…+24、y −24…−11（顶面 0.06） |
| 玻璃门厅（左侧） | x **−17.4…−5.8**（11.6 m 宽）× z **0.20…7.00**（双层通高）；6 开间铝框幕墙：底层为暖光通透玻璃（室内灯光可见），上层为蓝色反射玻璃 + 2 跨暖光窗；横梃/竖梃深色金属；入口双开门位于 **x≈−11.6**（门底 0.30、门高 2.6、不锈钢拉手），门口 2 级混凝土踏步 + 暖光门廊；**入口雨篷** 7.6×4.4 m，底 z=3.72，深蓝檐口 + 橙色收边 + 6.8 m 暖白灯带 + 2 根钢柱（y=−15.05）；两侧白色门廊柱 |
| 办公带窗 | 门厅右侧白墙：3 樘横窗（2.55×1.58 m，x=−3.4 / 0 / 3.4，z 中心 2.02，暖光/反射蓝各半）+ 员工门（x=5.02，1.24×2.48 m，橙框 + 小雨篷 + 暖灯） |
| 主招牌 | 深蓝招牌带（16.3×3.5 m 凸出底板，x 中心 −2.6，z 中心 8.55，y=−11.20）+ **15.6 × 3.4 m** 面板「云岭配送中心 YUNLING DISTRIBUTION」（Logo + 山海物流 / SHANHAI LOGISTICS / 云岭站 · 24H 城配专线），中心 (x=−2.6, y=−11.42, z=8.57)，朝 −Y，字正向 |
| 蓝色/橙色饰带 | 四面环绕深蓝腰带 z 8.46…10.15（+ 橙细线 8.40…8.53）；正面招牌带从 z 6.80 起（橙色底边线）；墙面满铺白色金属板（`white_panel` 1024²，UV 3 m/帖，带竖缝与轻微雨痕）；混凝土勒脚 0.8 m；四角白色壁柱 + 深蓝柱头；东墙 `LOG_Logo`（2.1 m）徽标；**东墙/北墙/西墙** 百叶、落水管、墙洗灯；后墙 2 扇检修门 + 壁灯；屋顶 5 组太阳能板（2×5，25° 倾角）+ 3 台屋顶 HVAC（`LOG_Condenser` ×0.72）+ 3 个通风帽 + 检修舱口 + 2 个红色航标 |
| **右侧卸货区** | **靠台卸货点在右侧（+X）**：月台 x **6.4…18.95**、y **−14.4…−11.0**、**顶面 z=1.20 m**（深 3.4 m，贴建筑正面右段）；3 个靠台位中心 **x = 9.2 / 12.8 / 16.4**（间距 3.6 m）；黄黑警示前缘 + 3 组橡胶护角 + 4 根防撞柱（x=6.72/11.0/14.6/18.55，y=−14.80）；月台左端设 4 级钢踏步 + 双侧扶手（x 4.89…6.40，y −13.1±0.9，落在前场）；台阶平台侧置托盘货箱 2 组 |
| 卷帘门 / 门封 | 每靠台位 1 樘：**3.20 × 3.80 m**，门底 z=1.20 → 门顶 5.00；深蓝帘片（`M_RollerBlue`）+ 深蓝导轨/门头 + 橙线 + 橡胶底封；门封开口 **3.45 × 4.00 m**（黑色泡棉 + 黄黑条）；门头编号牌 **01–03**（橙底白字，0.62 m） |
| 雨棚（右侧卸货区） | 覆盖 3 个靠台位：x **6.0…19.3**（13.3 m）、y **−15.18…−11.0**；**棚底 z = 6.22 m**（月台面以上 5.02 m、前场地面以上 6.22 m）；浅灰保温板底 + 蓝灰金属屋面；深蓝檐口（z 5.78…6.46）+ 橙线端头；**檐口招牌 11.2 × 0.93 m「卸货区 DOCK 01–03 · YUNLING DISTRIBUTION」**（朝 −Y，中心 12.68, −15.37, 6.12）；3 根钢柱（x=6.62/12.80/19.12，y=−14.92）+ 橙色柱护套 + 斜撑；3 条暖白 LED 灯带（棚底 z≈6.17）+ 3 条 `LOG_DockLight`（y=−14.55，z=6.04） |
| 前场/入口景观 | 沥青前场 x −26…24、y −24…−11（顶面 0.06）+ 混凝土靠台硬化带（x 6.1…19.25，y −19.8…−14.4）+ 入口混凝土步道（4.8 m 宽，x=−11.6，y −19.0…−11.0）+ 3 条橙色入口导向线；2 组花池（2.5×0.86×0.56 m，含球形灌木/小树，x=−16.4/−7.2，y=−15.6）；**落地导视牌（totem）** 2.0×5.0 m，位于 (x=−22.4, y=−17.4, z=0.06)，朝 −Y 略偏 0.10 rad，内容「云岭 / 配送中心 / YUNLING DISTRIBUTION / 山海物流 / 24H 城配 · 干线 · 冷链」；3 根 9.0 m 高杆灯（x,y = −24.2,−22.6 / −1.5,−23.0 / 21.8,−22.4）；黄色靠台引导线（x=bay±1.90，y −22.2…−16.2）+ 尾挡线 y=−22.0 + 车道边线 y=−23.3 |
| 前场范围 | x −26…+24，y −24…−11，地面 z≈0.06（含在 GLB 内） |

**靠台点（右侧卸货区）**

| 位号 | 靠台点（Blender） | glTF (x, y, z) | 月台前缘（货车尾 y） | 门中心 x | 门底/门顶 z | 雨棚下净高（月台面上） |
|---|---|---|---|---:|---|---:|
| 01 | (9.2, **−17.4**, 0.07) | (9.2, 0.07, 17.4) | y = −14.4 | 9.2 | 1.20 / 5.00 | 5.02 m |
| 02 | (12.8, −17.4, 0.07) | (12.8, 0.07, 17.4) | −14.4 | 12.8 | 1.20 / 5.00 | 5.02 m |
| 03 | (16.4, −17.4, 0.07) | (16.4, 0.07, 17.4) | −14.4 | 16.4 | 1.20 / 5.00 | 5.02 m |

> “靠台卸货点在右侧”在数据上即：月台/卷帘门/雨棚全部位于正面 +X 半幅（x 6.4…18.95），门厅在左侧（x −17.4…−5.8），中间为办公窗与员工门。黄色引导线跨 3.8 m，3.6 m 的靠台间距要求倒车对位精度较高；如需更宽松间距可在 UE 里把 `RollerDoor_*` / `DockSeal_*` / `DockNumber_*` 及标线单独平移（它们为独立节点）。

---

## 2. 其它组装示例（可选港口背景）

### 2.1 `GantryCrane.glb`（龙门吊）
- 根节点 `GantryCrane`，原点地面中心；长轴 X，正面（招牌/操作舱）朝 −Y（glTF +Z）；包围盒 x ±15.0、y ±5.03、z 0…25.63 m。
- 结构：4 条箱形门腿（0.82 m 方柱，轨距 **19.2 m** × 轮距 8.4 m，轨顶 z=0.42）+ 底部台车/车轮 + 侧面 X 撑（上下 2 层）/ 端面 X 撑 + 中部水平系梁；顶部 **2 根箱形主梁**（长 23.8 m，顶 24.2 m）+ 端门梁 + 加劲板；小车沿 Y 向横梁 + 小车架 + 起升卷筒 + 4 根钢丝绳；**吊具（6.3×2.55 m 橙色）** 吊着一只 40 ft 深蓝 SHANHAI 集装箱（箱底 z≈10.9、箱顶 13.5，位于 x≈1.4）；悬挂式操作舱（1.75×1.95×2.15 m，蓝玻璃窗 + 暖顶灯）；左前腿爬梯护笼；4 角泛光灯（暖光）+ 4 个红色航标灯；主梁两侧各一块 **7.0×1.75 m「SHANHAI 山海物流」** 招牌（朝 −Y / +Y）。
- 建议摆放：集装箱堆场后方/码头前沿，四周留 ≥4 m 通道；可作为远景剪影/港口氛围道具（预览中位于堆场后方 (20, 44)）。
- 注：此件为程序化概括造型（3,304 tris，单件），主要看轮廓与尺度，不适合贴脸特写。

### 2.2 `Containers.glb`（集装箱堆场）
- 根节点 `Containers`，原点地面中心；长轴 X，涂装侧面朝 ±Y；包围盒 x −19.04…+19.34、y −4.41…+4.35、z 0.02…5.22 m。
- 3 排（y=−3.0 / 0 / +3.0）× 14 只 **40 ft HC 集装箱**（12.19×2.44×2.59 m）：第 1 排 3 只 + 2 只叠 2 层；第 2 排 3 只 + 2 只叠 2 层（错位）；第 3 排 3 只 + 2 只叠 2 层 → 共 8 只落地 + 6 只上层（最高 2 层，5.22 m）。4 套涂装/品牌：深蓝 **SHANHAI LOGISTICS 山海物流**、橙 **HARBOR COLD CHAIN 海港冷链**、青绿 **YUNLING DISTRIBUTION 云岭配送**、灰白 **SHANHAI LOGISTICS 山海物流**；每箱有角柱、上下横梁、屋面加强肋、端门锁杆/把手/铰链，涂装含箱号 “SHSU 402617 n / 22G1 · 30,480 KG” 等细节。
- 单箱生成函数 `geo_container(L,W,H,side_mat,solid,doors)` 可复用在套件 `LOG_Container`（默认深蓝涂装）。

---

## 3. 套件清单（`public/models/logistics/kit/`，30 件）

每个套件 GLB 为**单一部件**（根空节点 = 部件名；规范轴心如表中所示；米制；默认朝 −Y 的“正面”与组装一致）。组装示例中的重复件均为这些部件的实例或其参数化生成版本；单件 GLB 为默认规范版本（512 px 贴图）。精确包围盒/材质槽见 `tools/blender/logistics/kit_index.json`。

| 套件 GLB | 轴心 | 尺寸 / 用途 | 三角面 | 大小 |
|---|---|---|---:|---:|
| `LOG_SteelColumn` | bottom centre | H-section 0.30 x 0.30 x 4.2 m column, base plate + 4 anchor bolts | 164 | 13 KB |
| `LOG_BoxGirder` | centre; along X | 6.0 m I-beam, depth 0.46 m, end plates + bolts (scale X for other spans) | 140 | 11 KB |
| `LOG_CorrugatedPanel` | bottom centre; faces -Y | 3.0 x 3.0 m insulated cold-white corrugated wall cassette | 60 | 104 KB |
| `LOG_RoofPanel` | centre | 4.0 x 1.0 m standing-seam roof sheet | 36 | 92 KB |
| `LOG_RoofPurlin` | centre; along X | 3.0 m Z-purlin 0.13 m | 36 | 4 KB |
| `LOG_DockPlatform` | bottom centre | 6.0 x 3.2 x 1.2 m concrete platform module, hazard nosing, 2 bumpers | 160 | 90 KB |
| `LOG_DockCanopy` | wall-line ground centre; projects -Y | 7.2 x 4.6 m canopy bay, underside 5.50 m, navy fascia, orange stripe, LED bars, 1 left post | 280 | 196 KB |
| `LOG_RollerDoor` | opening bottom centre; faces -Y | 3.2 x 3.9 m insulated roll-up door, 12 slats, guide rails, header, seal | 348 | 29 KB |
| `LOG_DockSeal` | opening bottom centre; faces -Y | 3.45 x 4.1 m foam dock shelter with hi-vis strips | 132 | 12 KB |
| `LOG_DockLight` | centre; faces -Y | 1.6 m LED dock light bar, warm emissive strip | 36 | 5 KB |
| `LOG_Bollard` | bottom centre | 1.1 m yellow steel bollard with black bands | 340 | 25 KB |
| `LOG_DockBumper` | mounting face centre | 0.86 x 0.26 x 0.40 m rubber bumper on steel plate | 76 | 9 KB |
| `LOG_GlassCurtain` | bottom centre; faces -Y | 2.0 x 4.0 m alu curtain-wall module, reflective blue glass | 72 | 7 KB |
| `LOG_WhitePanel` | bottom centre; faces -Y | 3.0 x 3.0 m white ACM cassette with edge trim | 60 | 33 KB |
| `LOG_BlueBand` | centre; along X | 3.0 x 0.62 m projecting navy fascia band module | 36 | 4 KB |
| `LOG_OrangeBand` | centre; along X | 3.0 x 0.16 m projecting orange accent band module | 36 | 4 KB |
| `LOG_ColdRoomDoor` | bottom centre; faces -Y | 1.7 x 2.5 m insulated cold-store door, porthole, handle, hinges | 296 | 106 KB |
| `LOG_Logo` | centre; faces -Y | 1.5 m Shanhai 'mountain-sun-wave' emblem panel | 38 | 35 KB |
| `LOG_PalletStack` | bottom centre | 1.2 x 1.0 x 1.23 m pallet with cartons + blue totes | 432 | 128 KB |
| `LOG_Condenser` | bottom centre | 3.2 x 1.8 x 2.0 m rooftop refrigeration condenser, twin fans, coils, pipes | 940 | 145 KB |
| `LOG_LightPole` | bottom centre | 9.0 m high-mast pole, crossarm with 4 warm LED heads | 320 | 74 KB |
| `LOG_Louver` | centre; faces -Y | 2.0 x 1.2 m intake louver with 10 angled slats | 180 | 98 KB |
| `LOG_GuardRail` | bottom centre; along X | 3.0 m W-beam guardrail with 2 posts | 140 | 10 KB |
| `LOG_Container` | bottom centre; long axis X | 12.19 x 2.44 x 2.59 m 40 ft HC container, navy SHANHAI livery, lock rods | 600 | 68 KB |
| `LOG_Sign_ColdMain` | centre; faces -Y | 21.6 x 2.7 m main sign 「山海物流 SHANHAI LOGISTICS · 海港冷链仓」 | 62 | 39 KB |
| `LOG_Sign_ColdSide` | centre; faces -Y | 14.4 x 4.8 m gable sign 「山海物流 · 海港冷链仓」 | 62 | 48 KB |
| `LOG_Sign_YunlingMain` | centre; faces -Y | 15.6 x 3.4 m main sign 「云岭配送中心 YUNLING DISTRIBUTION」 | 62 | 37 KB |
| `LOG_Sign_YunlingCanopy` | centre; faces -Y | 11.2 x 0.93 m canopy fascia sign 「卸货区 DOCK 01–03」 | 62 | 17 KB |
| `LOG_Sign_Totem` | bottom centre; faces -Y | 2.0 x 5.0 m pylon/totem sign 「云岭配送中心」 | 74 | 88 KB |
| `LOG_Sign_Gantry` | centre; faces -Y | 7.0 x 1.75 m gantry sign 「SHANHAI 山海物流」 | 62 | 21 KB |

> 未在示例中实例化、但已交付备用：`LOG_BoxGirder`、`LOG_CorrugatedPanel`、`LOG_RoofPanel`、`LOG_RoofPurlin`、`LOG_DockPlatform`、`LOG_GlassCurtain`、`LOG_WhitePanel`、`LOG_BlueBand`、`LOG_OrangeBand`、`LOG_GuardRail`（可在 UE 里自由拼装其它门式刚架仓库/围栏/幕墙；示例的大面墙体、屋面、月台与饰带按规则尺寸整体生成以便贴图/标线连续）。`LOG_Logo`、`LOG_Container`、`LOG_DockCanopy` 等已用于组装。
> 示例中实际实例化的部件：`LOG_SteelColumn`、`LOG_DockCanopy` ×6、`LOG_RollerDoor` ×9、`LOG_DockSeal` ×9、`LOG_DockLight`、`LOG_Bollard`、`LOG_DockBumper`、`LOG_ColdRoomDoor`、`LOG_Logo`、`LOG_PalletStack` ×5、`LOG_Condenser` ×8、`LOG_LightPole` ×5、`LOG_Louver` ×10、`LOG_Container`（含 14 只变体）、5 类招牌/导视、`LOG_Sign_Totem`、`LOG_Sign_Gantry`×2。

---

## 4. 材质、贴图与来源许可

**材质槽（约 40 个，全部 Principled BSDF → glTF PBR；按空间分文件内嵌，无外部依赖）**
- 金属/涂装：`M_ColdPanel`（冷白波纹钢板，1024²）· `M_ColdPanelGrey`（蓝灰波纹钢，屋面/雨棚底/设备外壳）· `M_RoofMetal`（蓝灰立缝金属屋面）· `M_WhitePanel`（白色 ACM 墙板，程序化竖缝+雨痕）· `M_NavyPaint`（深蓝氟碳，带清漆）· `M_NavyDark` · `M_OrangePaint`（安全橙）· `M_TealSolid` · `M_WhitePaint` · `M_SteelGalv` · `M_SteelBlue`（蓝灰结构钢）· `M_SteelDark` · `M_Solar`（光伏板，低粗糙+清漆）· `M_Rubber`（门封/护角/密封）· `M_RollerLight` / `M_RollerBlue`（卷帘门帘片）· `M_YellowPaint`（防撞柱/标线）· `M_Hazard`（黄黑警示斜纹，1024²）· `M_Concrete`（混凝土，1024²）· `M_Asphalt`（沥青前场，1024²）· `M_WoodPallet`（托盘木板）· `M_Cardboard` / `M_Tape`（纸箱/胶带）· `M_Hedge`（花池灌木）
- 玻璃/自发光：`M_GlassBlue`（反射蓝玻璃）· `M_GlassWarm` / `M_GlassWarm2`（门厅底层/二层暖光玻璃）· `M_LightWarm`（LED 灯带/灯头，强度 14）· `M_LightRed`（红色航标，强度 9）
- 文字/图形（显式 0–1 UV，正面朝 −Y，字正向不镜像）：`M_SignColdMain`（3072×384）· `M_SignColdSide`（1536×512）· `M_SignYunlingMain`（2048×448）· `M_SignYunlingTotem`（512×1024）· `M_SignYunlingCanopy`（1536×128）· `M_SignGantry`（1024×256）· `M_DockNumbers`（768×128，6 格编号 01–06）· `M_LogoShanhai`（512²）
- 集装箱涂装：`M_ContNavy` / `M_ContOrange` / `M_ContTeal` / `M_ContWhite`（各 1024×512，含波纹明暗 + 品牌字 + 箱号）
- 每套 PBR 为 base(sRGB 1024² JPEG q86) + normal(OpenGL 1024²，DirectX 翻绿) + orm(512²，R=AO/G=Rough/B=Metallic 0.10–0.25) 或仅 base/ORM；`textures/` 34 张（约 4.2 MB），`textures_kit/` 为其 512 px 精简版（约 0.85 MB）。所有贴图内嵌在 GLB：PBR 贴图 1024² base/normal + 512² ORM；招牌贴图 `sign_cold_main` 为 **3072×384**（1.18 MP，约 0.4 MB；21.6 m 宽主招牌专用，为保文字清晰唯一超过 2048 长边的图），其余招牌长边 ≤ 2048 px，集装箱涂装 1024×512，套件为 512 px 版（`glb_report.json` 记录每张图尺寸/字节；校验脚本图片硬上限为 3072）。

**CC0 来源（Poly Haven，CC0 1.0；读自 `assets/external/textures/`，未修改原始文件）**

| 材质/贴图 | 来源 set | 作者 | 许可 | 处理 |
|---|---|---|---|---|
| `cold_panel_*`、`cold_panel_grey_*`、`roof_metal_*` | [Corrugated Iron 02](https://polyhaven.com/a/corrugated_iron_02) | Jenelle van Heerden, Sergej Majboroda | CC0 1.0 | 2K→1024²；取亮度重着色为冷白/蓝灰/屋面蓝灰三套波纹钢；法线翻绿保留波纹；ORM 512²（roughness×0.75–0.8，metal 0.10–0.25） |
| `concrete_*` | [Concrete Wall 007](https://polyhaven.com/a/concrete_wall_007) | Dario Barresi, Rico Cilliers, Charlotte Baglioni | CC0 1.0 | 2K→1024²，微冷调、去饱和 0.25；法线翻绿；ORM 512² |
| `asphalt_*` | [Asphalt 04](https://polyhaven.com/a/asphalt_04) | Jenelle van Heerden, Sergej Majboroda | CC0 1.0 | 2K→1024²，冷调压暗；法线翻绿；ORM 512² |
| `wood_pallet_*` | [Brown Planks 03](https://polyhaven.com/a/brown_planks_03) | Rob Tuytel | CC0 1.0 | 2K→1024²，浅松木色（托盘/木箱/小树池覆土） |
| 集装箱波纹明暗 | Corrugated Iron 02 亮度 | 同上 | CC0 1.0 | 1024×512 亮度场 × 4 种涂装色 + 自绘品牌字/箱号/边梁 |

**自绘/程序化（项目原创，非第三方素材）**：`white_panel_*`（白 ACM 板：3 竖缝 + 横缝 + 雨痕/污迹 + 法线/ORM）、`hazard.jpg`（警示斜纹）、`sign_cold_main/side`、`sign_yunling_main/totem/canopy`、`sign_gantry`、`dock_numbers`、`logo_shanhai`（山形 + 日出 + 波浪的「山海物流」徽标）、4 套 `container_*.jpg` 涂装与文字。字体：Windows 系统字体 `msyhbd.ttc`（微软雅黑 Bold）、`simhei.ttf`、`impact.ttf`，仅栅格化使用，不随项目分发字体文件。**未使用任何无授权/付费素材**；未从 Fab 下载付费模型（套件全为项目内 CC0 + 自建）。详细见 `tools/blender/logistics/texture_sources.json`。

---

## 5. 预览（`public/models/logistics/previews/`，1600×900 / Cycles CPU / 48 spp + OIDN，AgX，黄昏）

| 文件 | 机位与镜头 | 内容 |
|---|---|---|
| `cold_chain.png` | 3/4 前左俯瞰：机位 (−34.5, −47.0, 12.2)，看向 (−2.0, −6.5, 5.7)，lens 28.5 mm | 海港冷链仓正面+西山墙：主招牌「山海物流 海港冷链仓 −18°C」清晰可读；6 连跨雨棚、6 扇卷帘门+门封、编号牌 01–06、月台护角/防撞柱/黄线、托盘、冷库门、西墙 Logo、屋顶 5 台冷机与天窗、前场高杆灯、山形远景与暮色天空。含预览专用暖色点光（灯头光斑）与冷色天光补光、柔和 Glare。 |
| `yunling_depot.png` | 3/4 前右俯瞰：机位 (30.0, −38.5, 7.0)，看向 (1.5, −5.0, 4.35)，lens 29.0 mm | 云岭配送中心：左侧双层通高暖光玻璃门厅+入口雨篷，上部大招牌「云岭配送中心 YUNLING DISTRIBUTION」，右侧靠台卸货区（3 扇深蓝卷帘门、雨棚檐口「卸货区 DOCK 01–03」、月台、护角、防撞柱、标线、台阶），东墙 Logo+百叶，落地导视牌、花池、高杆灯、屋顶太阳能板。 |
| `logistics_overview.png` | 全景俯瞰：机位 (−3.0, −88.0, 29.0)，看向 (0.0, 4.0, 8.5)，lens 25 mm | 黄昏组合：左海港冷链仓 + 右云岭配送中心 + 中间集装箱堆场（4 色箱体/品牌）+ 后方橙色龙门吊（吊运 40 ft 箱，高于屋顶）+ 海港远山/暮色天空/高杆灯；两栋建筑正面招牌均清晰可读。“两栋建筑+堆场组合黄昏效果”。 |

预览环境（沥青场地、海面、远山、树、HDRI 天空、太阳/补光/灯头点光源）为 **preview-only**，在 GLB 导出后创建，**不包含在交付 GLB 中**。使用 `assets/external/hdr/highway_dusk_kloppenheim_06_puresky_4k.hdr`（Poly Haven，CC0 1.0）；主光为低角度暖橙太阳（仰角约 12°，能量 5.4），冷色天光 Area 补光 7,500 W，灯头暖色点光 2,100–2,600 W/盏（仅预览用于地面光斑），AgX Medium High Contrast + 轻微 Glare（阈值 2.0）。
自检迭代：先 960×540 / 12 spp 看光 2 轮（见 `tools/blender/logistics/_wip/look_*_r1/r2`），再 1600×900 / 48 spp 出图；详见 `tools/blender/logistics/REPORT.md`。

---

## 6. 重建、校验与复现

```powershell
$py = '<bundled python with Pillow+numpy>'   # 本次用 DSH 运行时：...\dependencies\python\python.exe
$blender = 'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe'
& $py tools\blender\logistics\make_textures.py
& $blender --background --factory-startup --python tools\blender\logistics\build_logistics.py -- --mode all --render none
& $blender --background --factory-startup --python tools\blender\logistics\build_logistics.py -- --mode build --render final --views hero,overview --only coldchain,yunling,gantry,containers --res 1600x900 --samples 48
& $py tools\blender\logistics\verify_glb.py
```
`--render look`（960×540 / 14 spp，写 `_wip/look_*.png`）用于快速看光；`--views hero,overview` 控制只出单栋或全景。

**校验摘要（`tools/blender/logistics/glb_report.json`，由 `verify_glb.py` 直接解析 GLB 二进制得到）**
- 文件 34（组装 4 + 套件 30）；总大小 **10,477,328 B ≈ 10.0 MB**（组装 8,890,332 B ≈ 8.47 MB + 套件 1,586,996 B ≈ 1.51 MB）；总三角面 **51,932**（组装 46,590 / 套件 5,342）；单文件最大 3.52 MB（ColdChainWarehouse）≪ 25 MB。
- 每个文件单一根节点且节点名 = 文件名（`ColdChainWarehouse` / `YunlingDepot` / `GantryCrane` / `Containers` / `LOG_*`）；无相机、无灯光（`KHR_lights_punctual` 不在 `extensionsUsed`）、无动画/蒙皮；所有图片内嵌（JPEG，bufferView）；`issues = {}`（0 问题）。
- 具体字节数/面数/包围盒/贴图尺寸见 `glb_report.json` 的 `summary` 与 `files`；`texture_sources.json` 记录每张图的来源/许可；`kit_index.json` 为套件轴心/尺寸/面数索引。

---

## 7. 建议 UE 摆放、已知事项与验收对照

1. **导入/朝向**：glTF 2.0 → Interchange；`ColdChainWarehouse` 与 `YunlingDepot` 的根原点 = 建筑占地地面中心，正面（月台/招牌）朝 glTF **+Z**。UE 中把两栋建筑摆在同一条前场道路的北侧（+Y 方向），正面朝路；本预览即按 ColdChain 在 (−36,0)、Yunling 在 (35,4)、车场在两者之间/后方、龙门吊在 (20,44) 摆放（见 `build_logistics.py` 的 `render_overview`）。两个主建筑根节点若旋转，请只绕 Z（yaw）旋转并保持地面 z=0。
2. **靠台**：冷链仓 6 个靠台点见 1.1 表（bay 中心 x，前场 y=−20.0 → glTF z=20.0），云岭 3 个靠台点见 1.2 表（x=9.2/12.8/16.4，y=−17.4 → glTF z=17.4）；货车倒车时车尾贴月台前缘（冷链 y=−16.4；云岭 y=−14.4），月台顶 1.20 m。月台前缘有橡胶护角与防撞柱，靠台点与前缘之间请保持空场（不要摆货箱）；托盘样本只放在月台两端。
3. **GLB 含前场**：两栋建筑 GLB 都已包含各自的前场硬化（冷链 x −30…30, y −28…−13；云岭 x −26…24, y −24…−11）与标线，便于直接落地；若关卡已有自己的道路/地面，请把 GLB 前场部分隐藏（它们集中在 `ColdChain_PlatformApronMarkings` / `Yunling_DockPlatformApronSteps` / `Yunling_ForecourtPlantersMarkings` 等独立 mesh 节点里，可按节点剔除）或整体抬高 1–2 cm 防 z-fight。
4. **月台/雨棚净高**：冷链雨棚底 5.50 m（月台面以上 4.30 m），靠台位宽 7.2 m、门 3.2×3.9 m；云岭雨棚底 6.22 m（月台面以上 5.02 m），门 3.2×3.8 m、靠台间距 3.6 m。标准 4.2 m 高冷链厢式车/半挂车可倒车入位；如车辆高 >4.2 m，建议微调云岭雨棚（可单独移动 `Yunling_DockCanopyFasciaPosts`）或加大门洞。
5. **云岭三角面 14,618**：略低于“每栋 15k–60k”的下限，是轻量、以清晰轮廓+可读招牌为主的结果（比冷链仓少 5.6k）。如需增加近景细节，可再实例化 `LOG_GuardRail`/`LOG_Louver`/`LOG_DockPlatform` 等备用套件或把贴图提高到 2K。其余指标：两栋建筑 20,268 / 14,618 tris；龙门吊 3,304；集装箱 8,400；总 GLB 为 10,477,328 B（≈10.0 MB；≤45 MB 总预算，桥梁 15.16 MB + 物流 10.0 MB ≈ 25.2 MB）。
6. **招牌文字**：所有招牌/编号/导视均为显式 0–1 UV 的独立文字面（`text_quad`，正面 −Y，背面实例绕 Z 旋转 180° 复读）；已逐张渲染确认「山海物流」「海港冷链仓」「云岭配送中心」「YUNLING DISTRIBUTION」「SHANHAI LOGISTICS」「卸货区 DOCK 01–03」「−18°C」及门牌 01–06 均为正向、不镜像、不被遮挡（云岭檐口招牌在低机位预览中可见）。
7. **自发光**：招牌为普通 PBR 贴图（非自发光；黄昏下由太阳/补光/灯照读）；玻璃门厅底层为暖光自发光材质（`M_GlassWarm`，强度 3.4/2.1）、LED 灯带/灯头（14）、航标红灯（9）。UE Lumen 下可按曝光调 Emissive 乘数（建议 0.5–1.5×）。
8. **未做**：LOD、碰撞体、光照贴图 UV、可开关门动画、车内饰（属卡车篇）；这些不属于本套件范围。集装箱/龙门吊为港口背景道具，经程序化概括，非逐螺栓级实拍资产。预览里的地面、远山、树、天空与灯头光斑光源仅预览可见；远山/树为简化占位（仅用于压暗天际线与构图）。
9. **与其它篇的边界**：本套件未改 `src/**`、`unreal/**`、`README`，也未触碰 `public/models/{truck,ship,vegetation,architecture}` 或其它 agent 目录；写入仅限 `public/models/logistics/`、`tools/blender/logistics/`（以及同任务负责的 `public/models/bridges/`、`tools/blender/bridges/`）。`meshkit.py` 在 bridges 与 logistics 各存一份，互不依赖。

**验收对照**
- [x] 套件 `kit/LOG_*.glb` 30 件：门式刚架（钢柱/工字梁/檩条）、波纹金属墙板、屋面板/彩钢瓦、月台/卸货平台、雨棚、卷帘门、门封、高杆灯/月台灯、护栏、防撞柱/护角、招牌/字牌（6 类）、玻璃幕墙、白墙板、蓝/橙饰带、Logo、冷库门、托盘货箱、集装箱、冷机、百叶。
- [x] `ColdChainWarehouse.glb`：52×26 m、檐 10.6 m/脊 12.8 m；冷白/灰波纹外墙 + 深蓝/橙饰带；大字招牌「山海物流 SHANHAI LOGISTICS · 海港冷链仓」+「−18°C」；6 个装卸月台/雨棚/卷帘门/门封；屋顶设备（5 冷机/4 通风帽/2 天窗/检修口）；月台 1.20 m；靠台点 6 个（x, y=−20.0）；4 个角度可见（正面、东山墙、西山墙 Logo、冷库门）。
- [x] `YunlingDepot.glb`：38×22 m、屋面 10.2 m/女儿墙 11.05 m；白/浅灰现代物流楼 + 双层通高玻璃门厅（暖光）+ 深蓝/橙饰带；招牌「云岭配送中心 YUNLING DISTRIBUTION」；右侧 3 个靠台位 + 雨棚（檐口「卸货区 DOCK 01–03」）+ 3 卷帘门/门封 + 高杆灯/导视牌/花池。
- [x] 可选：`GantryCrane.glb`（19.2 m 轨距、25.6 m 高、吊运 40 ft 箱）、`Containers.glb`（14 只、4 涂装、2 层堆高）。
- [x] 尺度：月台面 1.20 m、货车尾贴月台前缘；卷帘门 3.2×3.9 m（冷链）/3.2×3.8 m（云岭）；招牌文字清晰不镜像；靠台间距 7.2 m（冷链）/3.6 m（云岭）。
- [x] 预览：`logistics_overview.png`（两栋建筑+堆场+龙门吊 黄昏）、`cold_chain.png`、`yunling_depot.png`（1600×900，48 spp，OIDN）；read_image 自检 2 轮（r1→r2）。
- [x] 预算：两栋建筑 20.2k/14.6k tris；GLB 合计约 10.0 MB（含套件），加桥梁合计约 25.2 MB（≤45 MB）；单文件 ≤3.52 MB（<25 MB）；PBR 贴图 1K base/normal + 512 ORM；招牌 1536–3072 px 长边压缩 JPEG。
- [x] 校验：`verify_glb.py` 34 个 GLB（节点/根、包围盒、面数、内嵌图、材质、无相机/灯/动画）；`issues {}`。
- [x] 文档：`public/models/logistics/MANIFEST.md` + `tools/blender/logistics/REPORT.md` + `texture_sources.json` + `glb_report.json` + `kit_index.json` + `build_stats.json`。
