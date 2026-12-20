# SHANHAI 重卡第一人称驾驶室 · 建模与资产报告 (REPORT)

生成时间：2026-12-20 19:35:23 ｜ Blender 4.5.10 LTS（无头 Python）｜ 任务：task-2
交付：`public/models/truck/cab_interior.glb`（14.90 MB、215,796 tris、37 nodes）+ 1440×900 主预览 + 1440×900 结构预览 + MANIFEST。

---

## 1. 结论先行

- 原第一人称驾驶室是「近黑圆角方块 + 几个圆环」，本次用 Blender 4.5 脚本从零构建了一整套 **36 个模块、215,796 三角面、40 个 PBR/自发光材质、25 张内嵌贴图** 的旗舰重卡驾驶室，并按 **模块化套件（kit）** 组织：每件独立命名、独立轴心、可单独替换/复用，统一 `SHANHAI_CabInterior` 根节点与色板。
- 在**严格等于游戏第一人称的相机**（眼位 (0.58,2.76,1.72)，注视 (0.58,2.36,31.72)，VFOV 67°，1440×900）下，1440×900 Cycles 预览中可清楚辨认：D 形轮缘方向盘（Ø0.464 m 中心线，三辐、12 键、SHANHAI 徽标）、全液晶仪表（33 km/h、D4、618 km 均可读）、悬浮中控大屏（导航/车辆状态/电台/PILOT 四区 UI）、钢琴键+空调条+双旋钮+6 拨杆、旋钮换挡/EPB/无线充电手机/双杯架、六处出风口、一键启动、全宽皮革仪表台（铝嵌条、双缝线、琥珀氛围灯）、A 柱/扶手、遮阳板/顶置阅读灯、门板/高音头/后视镜（渐变反射）、雨刮/蓝色引擎盖、黄昏公路外景。
- `STEER_WHEEL` 契约经 **GLB 实测**：节点平移 (0.58, 2.485, 2.71)，静止四元数 = 绕 +X 28°，转向轴 = 节点局部 +Z = 根坐标 (0, -0.469472, 0.882948)。Three.js 中 `rotation.z = steer * 8.5` 直接生效；细节见 MANIFEST §4。

## 2. 外部资产调研与许可（先查再建）

### 2.1 模型 / 套件（FAB）
按要求先在 FAB 检索了免费/可用的重卡内饰或驾驶室资产（关键词“FAB free truck interior steering wheel dashboard assets Unreal Engine”），查看的候选包括：
- Truck Vehicle System — https://www.fab.com/listings/6536a467-de0a-4116-b4e3-654e6ef7fe71 （UE 蓝图重卡系统，含内饰与转向动画；商业资产/需 Epic 账号领取，Fab EULA 非 CC0）
- Modular Driveable Vehicle Pack Vol.1 — https://www.fab.com/listings/c5dcff3c-bdae-45f1-9158-224d6dae653c （11 台可驾驶载具）
- Modern Off-Road Pickup 4x4 PBR 载具 — https://www.fab.com/listings/b83ac3aa-e17e-4d6e-bd0e-da91621e5b17
- Generic Vehicle Kit Volume 1 — https://www.fab.com/listings/6ed2fe1a-e8e6-4dd8-9d82-06c2ea582d1e
- Steering Wheel | Futuristic GT Racing Yoke — https://www.fab.com/listings/84931902-b80e-40ae-9f6b-06cd1b7e1059

**结论：未复用 FAB 模型。** 原因：(1) 这些多为付费或需登录领取的 Fab EULA 资产，并非 CC0/公有领域，不能直接内嵌进本项目资产；(2) 形态是乘用车/赛车方向盘或带外部车身的整车包，没有符合 SHANHAI 原创品牌、左舵重卡高坐姿眼位、独立 `STEER_WHEEL` 轴心/坐标契约的驾驶室；(3) 套件体量大（4K/大量蓝图），与 12–16 MB GLB 预算冲突。故模型全部自建，但按“套件化”方法拆分。

### 2.2 CC0 PBR 扫描贴图（ambientCG，已实际下载并内嵌）
- 许可：**CC0 1.0 Universal（公有领域贡献）**，ambientCG 许可说明：https://docs.ambientcg.com/license/ ；CC0 文本：https://creativecommons.org/publicdomain/zero/1.0/ 。可商用、可修改、无需署名（本项目仍在此列明来源）。
- 实际采用并内嵌（原始 1K JPG 集存于 `tools/blender/truck-interior/tex/cc0/<id>/`，由 `prepare_cc0.py` 处理后进入 GLB）：

| ambientCG 资产 | 页面 | 用途 → 产出 |
|---|---|---|
| Leather037 | https://ambientcg.com/view?id=Leather037 | 细纹车用皮革 → `leather_normal.png` + 重着色 `leather_color_navy/cream/orange.png`（深海军蓝皮革、奶油白皮垫/仪表罩、橙色滚边/肩带） |
| Leather030 | https://ambientcg.com/view?id=Leather030 | 粗纹天然皮革 → `coarse_normal.png` + `leather_color_charcoal.png`、`leather_color_softtouch.png`、`alcantara_color.png`（炭黑皮革、搪塑/软包、Alcantara 坐垫） |
| Fabric036 | https://ambientcg.com/view?id=Fabric036 | 平织布料 → `fabric_normal.png` + `fabric_color_headliner/visor/pillow.png`（顶棚、遮阳板、奶油枕垫） |
| Metal009 | https://ambientcg.com/view?id=Metal009 | 拉丝金属 → `alu_normal.png` + `alu_color.png`（拉丝铝嵌条/踏板/门板） |
| Carpet016 | https://ambientcg.com/view?id=Carpet016 | 圈绒地毯 → `carpet_normal.png` + `carpet_color.png`（地毯、脚垫底） |
| Fabric061、Plastic010 | https://ambientcg.com/view?id=Fabric061 、https://ambientcg.com/view?id=Plastic010 | 已下载评估（网格布 / 光面塑料），未进入最终 GLB（原始包未保留，可按 URL 重新获取） |

- 处理方式（`prepare_cc0.py`）：读取 1K `Color` 与 `NormalGL`；Color 做 z-score 亮度归一（这些扫描 albedo 对比度很低，直接映射会发灰）后映射到 SHANHAI 色板梯度，512² 输出 PNG；法线用 NormalGL（OpenGL/Y+，符合 glTF）缩到 512²。**注意：不是把红色/棕色皮直接贴上去，而是保留扫描的颗粒/褶皱法线与明暗细节，色相按品牌色重映射**（见 `tex/leather_color_*.png`）。
- 另外评估了 Poly Haven（https://polyhaven.com/textures ，同样 CC0）：其皮革/金属 HDRI 与纹理库质量高，但本轮所需五类表面在 ambientCG 已一次找齐，且无需 HDRI（预览用程序化渐变 + 自绘黄昏画卡），故未下载 Poly Haven 资源。
- 自绘资源（Pillow，无外部版权）：所有屏幕 UI、图标集、徽标、后视镜反射、遮阳板警告标贴、手机充电界面、预览背景画卡。字体来自 Windows 自带（Segoe UI / Bahnschrift / Microsoft YaHei），只以位图或转网格形式存在于模型中。

### 2.3 CC0 贴图管线（可复现）
1. `tex/cc0/<Set>/` 保存 ambientCG 1K 原始 `*_Color.jpg` 与 `*_NormalGL.jpg`（5 套：Leather037、Leather030、Fabric036、Metal009、Carpet016；均 CC0，下载地址为 `https://ambientcg.com/get?file=<Set>_1K-JPG.zip`）。
2. `prepare_cc0.py`：Color → 灰度 z-score 归一（扫描 albedo 对比度极低，直接映射会死灰）→ 沿 SHANHAI 色板三色调/五段梯度映射 → 512² PNG；NormalGL → 512² PNG（切线空间 Y+）。产出 16 张 PBR 瓦片（见 MANIFEST §6）。
3. 这些瓦片按材质引用：皮革/软包/Alcantara/织物/顶棚/遮阳板/拉丝铝/地毯；`build_materials()` 里 roughness/metallic 常数与各材质单独设定（皮革 0.46–0.50、Alcantara 0.86、织物 0.85–0.90、地毯 0.94、铝 0.30/metal 1.0）。
4. 防呆：`make_textures.py` 只产出 UI/徽标/标贴，不再写 `leather_normal.png` / `fabric_normal.png`，因此按 MANIFEST §10 顺序（UI → CC0 → 画卡 → Blender）重复运行不会被覆盖。最终 GLB 内嵌的 25 张图中，16 张来自 CC0 扫描派生、9 张自绘 UI/图像。

## 3. 自建套件（Kit）与拼装方式

### 3.1 套件化结构
- 一个根空物体 `SHANHAI_CabInterior` + 36 个独立网格模块（表见 MANIFEST §3）；材质槽全局共享（40 个材质按“材质名”跨模块复用），纹理统一 25 张内嵌图。
- 每个模块有**自然装配轴心**（见 MANIFEST 表）：方向盘/转向柱在轮心、遮阳板在后铰链、座椅在 H 点附近 (x, 1.72, 1.35)、门板在门前上角、后视镜在镜壳中心、出风口在出风面中心、屏幕在屏幕中心、雨刮在风挡下沿、启动键在按钮中心……因此可以直接在 UE 里逐件移动/替换/挂接（例如换装不同尺寸中控屏、换座椅面料、把某出风口替换成香氛/无线充模块），而不影响其余内饰。
- 装配脚本 `build_cab_interior.py` 中每个模块 = 一行 `Geo("MOD_...") → build_xxx() → finish(geo, pivot)`；几何构造库 `cabkit.py`（参数化倒角盒、圆柱、旋转体、蒙皮 loft、管线 tube、圆环、UV 面片、3D 挤出字、缝线、网格字）可复用于后续其它载具。
- 十一个对称件：`MOD_Door_L/R`、`MOD_Mirror_L/R`、`MOD_Pillar_A_L/R`、`MOD_Seat_Driver/Passenger`、`MOD_SunVisor_L/R`、`MOD_Vent_*` 左右成对。

### 3.2 模块划分（36）
- **壳体/框架（10）**：`MOD_Roof_Headliner`、`MOD_Roof_Header`、`MOD_SunVisor_L`、`MOD_SunVisor_R`、`MOD_Overhead_Console`、`MOD_Pillar_A_L`、`MOD_Pillar_A_R`、`MOD_Windshield_Gasket`、`MOD_Side_Frames`、`MOD_Rear_Bulkhead`。
- **门板/外后视镜（4）**：`MOD_Door_L`、`MOD_Door_R`、`MOD_Mirror_L`、`MOD_Mirror_R`。
- **座椅（2）**：`MOD_Seat_Driver`、`MOD_Seat_Passenger`。
- **地板/踏板（1）**：`MOD_Floor_Mats_Pedals`；**外部可见件（2）**：`MOD_Ext_Cowl_Hood`、`MOD_Wipers`。
- **仪表台总成（9）**：`MOD_Dash_Assembly`、`MOD_Dash_PassengerTrim`、`MOD_Cluster_Binnacle`、`MOD_Cluster_Display`、`MOD_Start_Button`、`MOD_Vent_DriverLeft`、`MOD_Vent_CenterRight`、`MOD_Vent_PassengerIn`、`MOD_Vent_PassengerOut`。
- **中控总成（6）**：`MOD_CenterStack`、`MOD_Center_Display`、`MOD_Vent_Center_L`、`MOD_Vent_Center_R`、`MOD_Console_Assembly`、`MOD_Phone_Charger`。
- **转向总成（2）**：`STEER_WHEEL`（可转）、`MOD_Steer_Column`（静止护罩+拨杆）。
- 合计 10+4+2+1+2+9+6+2 = **36 个网格模块**（另有根空物体 1 个）。

### 3.3 对照“必须可辨认元素”清单

| 要求 | 实现位置 |
|---|---|
| 1 方向盘（皮轮缘、缝线、三辐、金属饰条、多功能键、徽标、0.46m 级） | `STEER_WHEEL`：Ø0.464 m 中心线，3/9 点加粗握把、12 点橙色皮标、双排奶油缝线（沿环面贴合）；左右辐镀铬质感+拉丝铝嵌条+橙色细线；左右各 4 个图标背光按键（巡航/设速/恢复/取消、电话/语音/播放/下一曲）；气囊盖深蓝皮革+缝线+SHANHAI 压印徽标+AIRBAG；下辐钢琴黑+拉丝铝+橙条 |
| 2 转向柱（罩壳、拨杆、启动） | `MOD_Steer_Column`：皮革护罩、拉丝铝项圈、左右拨杆（信号/雨刮微发光图标、滚花环）；`MOD_Start_Button`：拉丝铝座+琥珀光环+电源图标+START/STOP 字 |
| 3 仪表台（全宽软包、双缝线、银饰条、橙氛围灯、防眩顶面、前缘上扬、下饰板） | `MOD_Dash_Assembly`：防眩炭黑搪塑顶面（随 x 变化的截面放样）、深海军蓝皮革卷边、拉丝铝嵌条、琥珀灯带、除霜格栅、双缝线/橙缝线、副驾扬声器网罩、下部腿靠软包；`MOD_Dash_PassengerTrim`：副驾拉手+金属字标 |
| 4 仪表组（12.3–15″ 全液晶、遮光罩、内容可读） | `MOD_Cluster_Display`：0.452×0.180 m 屏（约 13″ 等效）+ `UI_Cluster`（33/ D4 / 618 / 油量 72% / 水温 82°C / 尿素 86% / ODO / 平均油耗 / 车道保持/自动大灯 / 时间）；`MOD_Cluster_Binnacle`：奶油色皮革前圈+拉丝铝嵌环+深蓝外罩+橙色滚边+缝线，形成凹入式遮光罩 |
| 5 中控台（倾斜悬浮屏、导航/车辆状态/山海 UI、钢琴键/拨杆、旋钮、电子手刹、旋钮换挡、杯架、储物格、USB、手机槽、12V、副驾氛围灯/出风口） | `MOD_Center_Display`（0.310×0.194 m，UI_Center 地图+车辆状态+山海电台+PILOT 三卡+底栏）；`MOD_CenterStack`（烤漆面板、双细长出风口、5 钢琴键［危险/除霜/车道/坡降/驻车］、双区空调条 22.5°/AUTO/内循环、双旋钮+三快捷键、6 航空拨杆+丝印）；`MOD_Console_Assembly`（旋钮换挡带发光 D 与 R/N/D 标识、EPB P 键、AutoHold、双杯架+橙色夹簧、USB-C×2、12V、侧面地图袋/字标、后排出风口与后饰板）；`MOD_Phone_Charger`（无线充+手机 UI）；`MOD_Vent_*` 共 6 处（4 涡轮 + 2 细长） |
| 6 出风口（带叶片、镀铬拨片；左右端各一 + 中控两个） | `MOD_Vent_DriverLeft`、`MOD_Vent_CenterRight`、`MOD_Vent_PassengerIn/Out`（真实叶片+中心镀铬轮毂+拨片）、`MOD_Vent_Center_L/R`（钢琴黑+拉丝铝框+4 叶片+镀铬滑块+橙色指示灯） |
| 7 A 柱与顶棚（粗壮 A 柱、扶手、高音头、前顶梁、遮阳板可带镜/灯、顶置控制台/阅读灯、天窗遮阳） | `MOD_Pillar_A_L/R`（深蓝皮革、铝嵌条、双缝线、橙滚边、皮革扶手+铝箍、AIRBAG 标）；`MOD_Roof_Header`（软包顶梁+铝眉线+缝线）；`MOD_SunVisor_L`（双色+刺绣标）、`MOD_SunVisor_R`（含中文安全气囊警告贴）；`MOD_Overhead_Console`（双阅读灯/聚光灯、SHANHAI PILOT、3 拨键、麦克风孔）；`MOD_Roof_Headliner`（织物、滚边、缝线、天窗遮阳帘轮廓） |
| 8 门板（上沿窗台、扶手、车窗开关、门扣手、扬声器网罩、饰条、氛围灯、窗框/窗洞、后视镜） | `MOD_Door_L/R`：窗台软包卷边+奶油双缝线+橡胶密封条；奶油色菱格皮垫+橙色滚边+橙竖缝线；橙色皮带装饰；炭黑皮革扶手+橙滚边+双缝线+铝端盖；4 键升窗面板+儿童锁键；钢琴黑门扣手槽+拉丝铝拉手+琥珀灯；高音头（镀铬环+同心网罩+橙芯）；下门 4 圈同心扬声器网罩+镀铬外圈；地图袋+橙滚边+网带；铝门槛字标；下沿琥珀灯；`MOD_Mirror_L/R`：深蓝镜壳、主镜+广角镜（自发光渐变反射贴图）、琥珀转向灯带、上下支臂与门角支座 |
| 9 座椅（主/副驾，靠背侧翼、头枕、坐垫、皮革、缝线、橙/蓝点缀，H 点合理，不挡镜头） | `MOD_Seat_Driver/Passenger`：H 点 (x,1.72,1.35) 前；深蓝皮革坐垫+侧翼、Alcantara 坐垫心+橙缝线、奶油色侧滚边；靠背深蓝侧翼、奶油色竖向绗缝、橙缝线、橙色肩带、奶油色滚边；头枕（深蓝+奶油色插片+橙滚边+SHANHAI/山海物流刺绣，后侧金属字标）；后部炭黑硬壳+拉丝铝脊线+橙滚边+字标+皮革地图袋；电动座椅底座；完全在眼位之后（不挡第一人称） |
| 10 地板/踏板（脚垫、油门/刹车金属踏板、门槛） | `MOD_Floor_Mats_Pedals`：地毯、双橡胶脚垫（SHANHAI 压字）、铝门槛条、休息踏板、拉丝铝油门/刹车踏板（橡胶条纹）、防火墙/脚坑软包 |
| 11 挡风玻璃下沿（雨刮、黑边、除霜口、小牌、引擎盖） | `MOD_Wipers`（两臂+胶条+导流板）、`MOD_Ext_Cowl_Hood`（黑搪塑雨刮饰板+除霜进气槽+蓝色引擎盖+机盖脊线）、`MOD_Windshield_Gasket`（橡胶包边+铝饰线）、`MOD_Dash_Assembly` 除霜格栅；VIN 小牌以 `MOD_Overhead_Console` 铭牌/字标与门槛字标代替（未单独做挡风下 VIN 牌，见 §7 限制） |
| 12 灯光与材质（避免纯黑、皮革颗粒、缝线、拉丝铝、搪塑、屏幕/按键自发光） | 21 个 PBR/发光材质 + 材质表见 MANIFEST §7；皮革/织物/拉丝铝/地毯均用 CC0 扫描法线+重着色 albedo；所有屏幕/按键/灯带为 emissive（见 MANIFEST 表） |

## 4. 造型与工程要点

- **坐标系**：建模全程在设计坐标系（glTF: +X 左、+Y 上、+Z 前）中完成，写网格时转 Blender Z-up；导出 `export_yup=True` 自动回转，逐节点核对根坐标与轴心。
- **方向盘旋转方案**：方向盘几何建在轮本地系（x=车辆左，y=轮面向上，z=沿柱指向车头前下），对象置于轮心、仅带 `rotation_euler.x=+28°`；导出后节点 rotation 只有 X 分量。因此 Three.js Euler 'XYZ' 的 `R = Rx(28°)·Rz(θ)` 让 `rotation.z` 严格绕局部 Z（转向轴），**无需客户端做额外矩阵适配**（GLB 解析实测见 MANIFEST §4）。方向盘的纯装饰部件（缝线、按键、徽标）全部属于 `STEER_WHEEL`，随动旋转；转向柱罩/拨杆保持静止。
- **屏幕可读性**：仪表 UI 按“透过方向盘上半圈看到的窗口”重新排版——把 33 km/h 放在屏中央偏左（可视窗口约对应贴图 x=195–830 px），D4、618 km 居中右；中控 UI 用 1024×640 大字卡片式布局；空调条左侧内容右移 88px 以避让左侧旋钮/键帽在斜视角下的遮挡（迭代中发现并修正）。所有屏幕使用暗底高对比、暖白/琥珀/青绿/橙点缀。
- **光照/材质匹配**：预览采用的不是“黑房打灯”，而是物理上合理的黄昏场景（太阳从前右上方进挡风、天空面光、侧窗冷补、车内暖点），以近似实机 Three.js 太阳+半球+环境+车内暖点；材质底色因此可直接沿用。深海军蓝皮革在多轮校色后定为 mid #1C314E，避免“黑块”也避免“亮蓝塑料”。
- **贴图预算**：所有贴图 PNG 内嵌，未做 KTX2/Draco；25 张合计 5.47 MB，其中 16 张 PBR 派生贴图约 5.2 MB、9 张自绘 UI/图像约 0.27 MB（逐项见 MANIFEST §6）。

## 5. 迭代记录（预览驱动，至少 3 轮）

1. **v1（首张 WIP）**：整体骨架成立，但发现：`frame_rot` 旋转矩阵转置错误 → 中控屏/按键/Console 全部歪斜成黑块；预览背景画卡忘记做 glTF→Blender 坐标转换 → 窗外只有天空渐变；右出风口/启动键陷入仪表台；顶棚上沿多出一根悬空黑色密封条；轮缘缝线埋进握把内；仪表数字被轮缘遮挡；车门/前围局部过曝发白。→ 逐项修正（转置、`gb()`、`dash_face_z` 定位、删密封条、缝线改到环面、重排仪表 UI、压暗蓝漆引擎盖并加长黑色雨刮饰板）。
2. **v2**：背景公路出现、中控屏正常显示；评估后重排 Console——原方案旋钮换挡/杯架/手机被中控塔与仪表台遮挡，改为 **“仪表台脚下桥式 Console”**：缩短中控塔（去掉原储物格）、把换挡旋钮/EPB/无线充手机/双杯架移到可见台面（z≈2.58–2.68, y≈2.25），并把 USB-C/12V/地图袋放在侧翼；驾驶侧空调条避让旋钮。徽标/字标方向问题（遮阳板/顶置控制台在仰视下需用 up=-Z）修正；后围板后移 4 cm 让出头枕空间。
3. **v3**：结构预览相机改为后排中央（临时隐藏后围板）后发现**座椅朝向反了**（奶油插片与头枕垫朝后）→ 重写靠背/头枕/后壳 Z 方向：乘员侧 +Z、后硬壳朝后（带拉丝铝脊线、SHANHAI/山海物流 字标、地图袋、橙滚边），并新增 Console 后饰板/后排出风口；最终 1440×900 渲染前又重排了液晶仪表（33 完整露出）与空调条（左右 22.5° 均可见）。
4. **最终 1440×900**：主预览 96 spp（126.4 s），结构预览 72 spp（130.8 s），Cycles CPU + OIDN，AgX Medium High Contrast，exposure 0.15。

## 6. GLB 验证（脚本内自动解析 + 独立复核）

- 文件：`public/models/truck/cab_interior.glb`，15,625,128 bytes（14.90 MB），glTF 2.0 binary，generator `Khronos glTF Blender I/O v4.5.51`。
- 节点 37（1 空根 + 36 网格）；mesh 36；material 40；image 25；texture 39；无 camera/light/animation/skin。
- 三角面（由 glTF indices 汇总）**215,796**；与 Blender 统计 215,796 一致（差值为导出时按材质拆 primitive 的重复顶点数：Blender 顶点 163,627，glTF POSITION 顶点会因法线/UV 分割而增加）。
- STEER_WHEEL：node 35，translation [0.58, 2.485, 2.71]，rotation [0.241922, 0.0, 0.0, 0.970296]，局部 +Z 在根坐标 [0.0, -0.469472, 0.882948]，轴心 [0.58, 2.485, 2.71]，包围盒 [0.324, 2.25, 2.553] → [0.836, 2.721, 2.852]。四元数换算回角度：2·acos(0.970296)=28.00°，轴 = +X；平移与设定轮心 (0.58,2.485,2.71) 完全一致。
- **STEER_WHEEL 运行期验证**：将 GLB 中该节点的 quaternion 交给 Three.js `Object3D`，静止 Euler XYZ 为 (0.488693, 0, 0)；写 `rotation.z = 0.30/0.85/1.50/2.55 rad` 与游戏极值 `steer=±0.6 → rotation.z=±5.1 rad` 计算，旋转轴始终为 (0, -0.469472, 0.882947)（与静止局部 +Z 点积 1.0）；轮缘上缘点 (0.58, 2.6898, 2.8189) 在 +0.85 rad 时移到 (0.4057, 2.6202, 2.7819)（向车右，顺时针右打），在 steer=+0.6（+5.1 rad≈292°）时移到 (0.7948, 2.5624, 2.7512)，steer=-0.6 时移到 (0.3652, 2.5624, 2.7512)。确认 `rotation.z` 即束角旋转、不会产生进动/偏航，可直接沿用现有 JS。
- 扩展：`KHR_materials_emissive_strength`（屏幕/灯带/图标 10 个材质）、`KHR_materials_clearcoat`（钢琴黑、车漆）、`KHR_materials_specular`；无 required 扩展。
- 全部 40 个材质 `doubleSided=true`，glTF `alphaMode` 均为 OPAQUE（无半透明排序问题）。
- 校验脚本输出存于 `tools/blender/truck-interior/_glb_stats.json`（节点/材质/图像明细）。

## 7. 已知限制与后续建议

- **UE 迁移**：GLB 可直接经 Interchange 导入（Static Mesh ×36，建议建一个 Blueprint/Actor 模板把各模块按 pivot 归位；`STEER_WHEEL` 单独挂到可旋转组件）。导入后建议：(a) 关闭封闭实体的 Two-Sided；(b) 为远/近景做 2 级 LOD（现有 21.6 万面向下减面到 8–10 万仍可接受）；(c) UI 屏幕材质把自发光乘数保留为 1.0 并开启 Bloom；(d) 用 Subsurface/Cloth 仅是可选升级，当前 PBR 已足够。
- **未单独建 VIN 小牌**：挡风下沿已有除霜格栅、雨刮饰板、雨刮、蓝漆机盖等层次；VIN 牌用门槛/Console 字标替代（可选后续补 2×8 cm 小牌在左下角）。
- **遮阳板化妆镜/镜灯**：遮阳板有双色软包+刺绣标/警告贴，但未做可翻开镜板（可作后续可动件）。
- **后视镜**为烘焙反射贴图而非实时镜面；侧窗外无外部世界几何（依赖游戏场景/预览画卡）。
- **座椅/遮阳板/雨刮/拨杆静态**；顶棚未开真实天窗洞（仅遮阳帘轮廓）。
- 贴图分辨率以实时为主（512–1024）；若用于 UE 近景展示可换 2K 贴图（材质槽名不变）。
- 预览背景画卡为插画风（Pillow 程序绘制），仅作黄昏氛围占位，不代表游戏内真实公路美术。

## 8. 复现与文件清单

- 脚本（`tools/blender/truck-interior/`）：`cabkit.py`（建模/材质工具库）、`parts_shell.py`（壳体/门/座椅/镜/地板/外饰件）、`parts_dash.py`（仪表台/仪表罩/中控/Console/方向盘/转向柱）、`build_cab_interior.py`（装配、导出、校验、预览渲染）、`make_textures.py`（UI/徽标/标贴）、`make_backdrop.py`（预览画卡）、`prepare_cc0.py`（CC0 扫描→调色贴图）、`write_docs.py`（生成本报告与 MANIFEST）、`viewplan.py`（眼位投影校验小工具）、`_glb_stats.json`（校验明细）、`_wip_*.png`（迭代过程预览）。
- 贴图源：`tex/`（自绘 + CC0 派生）、`tex/cc0/<id>/`（ambientCG 原始 1K JPG 集，CC0）。
- 产物：`public/models/truck/cab_interior.glb`、`public/models/truck/interior/{cab_preview_1440x900.png, cab_preview_structure.png, MANIFEST.md}`。
- 复现命令见 MANIFEST §10；完整跑一次（贴图→建模→导出→两张 1440×900）约 7–8 分钟（4 核 CPU）。
- 未改动：`src/**`、`index.html`、`package.json`、`dist/**`、其它 agent 目录与 `tractor.glb/trailer.glb`；未启停 4173 预览服务。
