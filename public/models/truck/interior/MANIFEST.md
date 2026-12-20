# cab_interior.glb — SHANHAI 重卡第一人称驾驶室 · 交付清单 (MANIFEST)

生成时间：2026-12-20 19:35:23 ｜ Blender 4.5.10 LTS ｜ 生成器：`Khronos glTF Blender I/O v4.5.51`
脚本：`tools/blender/truck-interior/build_cab_interior.py`（+ `cabkit.py`, `parts_shell.py`, `parts_dash.py`）

## 1. 文件

| 文件 | 说明 | 大小 |
|---|---|---|
| `public/models/truck/cab_interior.glb` | 可进游戏 / UE Interchange 的 GLB（内嵌 PBR + 自发光贴图，无相机/灯光） | 14.90 MB（15,625,128 bytes） |
| `public/models/truck/interior/cab_preview_1440x900.png` | 第一人称主预览（与游戏同眼位/同注视/同 FOV，Cycles CPU） | 1440×900 |
| `public/models/truck/interior/cab_preview_structure.png` | 后排中央俯视结构预览（为展示座椅/Console，渲染时临时隐藏 `MOD_Rear_Bulkhead`） | 1440×900 |
| `public/models/truck/interior/MANIFEST.md` | 本文件 | — |
| `tools/blender/truck-interior/REPORT.md` | 建模/资产调研/验证报告 | — |

> GLB 为纯内饰资产：**不含**相机、灯光、动画、骨骼；唯一带静止旋转的节点是 `STEER_WHEEL`。

## 2. 坐标系与第一人称镜头（与游戏严格一致）

- glTF 右手 Y-up：**+X = 车辆左侧（左舵驾驶侧）**，**+Y = 向上**，**+Z = 车头**，单位米，地面 y=0。
- 相机眼位 `(0.58, 2.76, 1.72)`；注视点 `(0.58, 2.36, 31.72)`；VFOV=67°（16:10 时 HFOV≈93.3°）；默认静止无转向/俯仰滚转。
- 该眼位下可见：挡风玻璃上沿/遮阳板/顶置控制台（画面上沿），左 A 柱与左外后视镜（左侧），方向盘+液晶仪表（中央），悬浮中控屏+中控按键/空调/拨杆（右侧），换挡旋钮/手机/杯架 Console（右下），左门板上沿/高音头/扶手（左下）。
- 驾驶室内部包络：x∈[-1.24, 1.24]，y∈[0.97, 3.29]，z∈[0.82, 3.16]；**含外部可见件**（后视镜 → x ±1.515；引擎盖 → z 4.15）的整模型包围盒见 §5。
- 风挡/侧窗为**真实窗洞**（无玻璃面片），不遮挡外部世界；外部后视镜、雨刮、雨刮饰板、一小段蓝漆引擎盖已含在 GLB 内。

## 3. 根节点与模块（UE / Three.js 模块化拼装）

根空物体 **`SHANHAI_CabInterior`**（无旋转/缩放，位于原点）下挂 **36 个网格模块**（每个模块独立命名、独立轴心、独立包围盒；材质槽共享同一套 40 个材质）。每个节点的 `translation` 即下表轴心（glTF 根坐标），网格数据已按轴心本地化，可直接在 UE 里逐件替换/复用/挂接。

| 节点名 | 轴心 pivot (glTF x,y,z) | 三角面 | 内容 |
|---|---|---|---|
| `STEER_WHEEL` | 0.580, 2.485, 2.710 | 15050 | 方向盘总成（轮缘、三辐、多功能按键、气囊盖与徽标；可旋转） |
| `MOD_Center_Display` | -0.070, 2.659, 2.670 | 2552 | 悬浮式中控大屏（UI_Center 自发光：导航/车辆状态/电台/PILOT 卡片）+ 钢琴黑边框/拉丝铝外圈 |
| `MOD_CenterStack` | -0.070, 2.400, 2.670 | 9128 | 中控台塔体：钢琴烤漆面板、双联细长出风口（另列）、5 枚背光钢琴键、双区空调自发光条、双旋钮+三快捷键、6 枚航空拨杆、底部琥珀氛围灯 |
| `MOD_Cluster_Binnacle` | 0.580, 2.600, 2.946 | 3880 | 仪表遮光罩：奶油色皮革前圈 + 拉丝铝嵌环 + 橙色滚边 + 深蓝皮革外罩 |
| `MOD_Cluster_Display` | 0.580, 2.601, 2.982 | 374 | 12.3 寸全液晶仪表屏（UI_Cluster 自发光，33 km/h / D4 / 618 km 等） |
| `MOD_Console_Assembly` | -0.015, 2.250, 2.630 | 24708 | 中控桥式Console：深蓝皮革包覆、炭黑软包台面、橙色滚边/双缝线、钢琴黑面板、旋钮式换挡（D 发光）、EPB/AutoHold 键、双杯架、USB-C×2、12V、侧面地图袋与 SHANHAI 字标、后部软包饰板与后排出风口 |
| `MOD_Dash_Assembly` | 0.000, 2.350, 2.860 | 16478 | 全宽环绕式仪表台：防眩搪塑顶面、深海军蓝皮革卷边、拉丝铝嵌条、氛围灯带、除霜格栅、副驾扬声器网罩、膝部软包 |
| `MOD_Dash_PassengerTrim` | -0.550, 2.360, 2.700 | 2352 | 副驾仪表台拉手、SHANHAI/山海物流 金属字标 |
| `MOD_Door_L` | 1.200, 2.420, 2.680 | 26914 | 左门板总成：上沿软包、奶油色菱格皮垫、橙色滚边、扶手、四门升窗开关、门扣手、高音头、低音喇叭网罩、地图袋、氛围灯 |
| `MOD_Door_R` | -1.200, 2.420, 2.680 | 26914 | 右门板总成（镜像） |
| `MOD_Ext_Cowl_Hood` | 0.000, 2.490, 3.100 | 772 | 前围雨刮饰板（黑色搪塑）+ 可见的一小段蓝色引擎盖 |
| `MOD_Floor_Mats_Pedals` | 0.000, 1.060, 1.900 | 8504 | 地板地毯、主副驾橡胶脚垫（SHANHAI 压字）、门槛铝踏板、油门/刹车/休息踏板、防火墙 |
| `MOD_Mirror_L` | 1.435, 2.405, 2.705 | 1712 | 左外后视镜：深蓝壳体、主镜+广角镜（烘焙渐变反射贴图）、橙色转向灯带、支架 |
| `MOD_Mirror_R` | -1.435, 2.405, 2.705 | 1712 | 右外后视镜（镜像） |
| `MOD_Overhead_Console` | 0.000, 3.160, 2.600 | 3068 | 顶置控制台：双阅读灯、SHANHAI PILOT 标识、SOS/天窗拨键、麦克风孔 |
| `MOD_Phone_Charger` | 0.012, 2.290, 2.605 | 994 | 无线充电托盘 + 手机（UI_Phone 自发光充电界面）+ 琥珀指示环 |
| `MOD_Pillar_A_L` | 1.140, 2.500, 3.040 | 3738 | 左 A 柱（深海军蓝皮革、拉丝铝嵌条、双缝线、橙色滚边、上车扶手、AIRBAG 标） |
| `MOD_Pillar_A_R` | -1.140, 2.500, 3.040 | 3738 | 右 A 柱（同左，镜像） |
| `MOD_Rear_Bulkhead` | 0.000, 1.800, 0.900 | 4704 | 后围板/储物格/卧铺上沿与后围氛围灯（结构预览中仅该件临时隐藏） |
| `MOD_Roof_Header` | 0.000, 3.130, 2.700 | 3948 | 前顶梁软包眉檐 + 拉丝铝嵌条 + 奶油色双缝线 |
| `MOD_Roof_Headliner` | 0.000, 3.250, 1.750 | 3258 | 车顶内衬（织物、滚边、纵向缝线、天窗遮阳帘轮廓） |
| `MOD_Seat_Driver` | 0.580, 1.720, 1.350 | 14910 | 主驾座椅：坐垫/靠背侧翼、奶油色绗缝、橙色缝线、头枕、后部硬壳、地图袋、橙色肩带点缀 |
| `MOD_Seat_Passenger` | -0.580, 1.720, 1.350 | 14910 | 副驾座椅（同主驾） |
| `MOD_Side_Frames` | 0.000, 2.800, 1.800 | 2200 | 侧窗上框、B 柱、安全带高度调节器、挂钩 |
| `MOD_Start_Button` | 0.900, 2.430, 2.782 | 2732 | 一键启动按钮（拉丝铝座、琥珀光环、START/STOP 蚀刻字） |
| `MOD_Steer_Column` | 0.580, 2.485, 2.710 | 2284 | 转向柱护罩、拉丝铝/皮革项圈、左右拨杆（转向灯/雨刮图标微发光） |
| `MOD_SunVisor_L` | 0.500, 3.140, 2.440 | 3100 | 主驾遮阳板（灰织物+奶油色软垫、SHANHAI/山海物流刺绣、铰链） |
| `MOD_SunVisor_R` | -0.540, 3.140, 2.440 | 982 | 副驾遮阳板（含安全气囊警告标贴） |
| `MOD_Vent_Center_L` | 0.001, 2.484, 2.716 | 768 | 中控左细长出风口 |
| `MOD_Vent_Center_R` | -0.141, 2.484, 2.623 | 768 | 中控右细长出风口 |
| `MOD_Vent_CenterRight` | 0.205, 2.385, 2.755 | 1613 | 仪表罩右侧涡轮出风口 |
| `MOD_Vent_DriverLeft` | 0.975, 2.345, 2.750 | 1613 | 主驾左端涡轮出风口 |
| `MOD_Vent_PassengerIn` | -0.500, 2.345, 2.700 | 1613 | 副驾内侧涡轮出风口 |
| `MOD_Vent_PassengerOut` | -0.970, 2.345, 2.700 | 1613 | 副驾外侧涡轮出风口 |
| `MOD_Windshield_Gasket` | 0.000, 2.800, 2.900 | 1344 | 前挡风玻璃包边胶条 + 细铝饰线（窗洞真实留空） |
| `MOD_Wipers` | 0.000, 2.500, 3.150 | 848 | 两根静止雨刮臂 + 胶条 + 导流板 |

- 合计 **36 个网格 + 1 根空物体 = 37 个节点**；**215,796 三角面**（Blender 统计 215,796，与 glTF 索引一致），40 个材质、25 张内嵌 PNG（共 5.47 MB）。
- 对称件成对命名：`*_L` / `*_R`（右件为 x 镜像、轴心镜像）。
- 可独立替换的“小总成”：六个出风口（4 个涡轮 `MOD_Vent_DriverLeft/CenterRight/PassengerIn/PassengerOut` + 2 个中控细长 `MOD_Vent_Center_L/R`）、启动键、两块屏（`MOD_Cluster_Display` / `MOD_Center_Display`）、手机充电（`MOD_Phone_Charger`）、拨杆/转向柱（`MOD_Steer_Column`）、遮阳板 L/R、后视镜 L/R、座椅 L/R、雨刮、引擎盖饰板。

## 4. `STEER_WHEEL` 旋转契约（JS 直接可用）

| 项 | 值 |
|---|---|
| 节点名 | `STEER_WHEEL`（`SHANHAI_CabInterior` 的直接子级，root 无旋转） |
| 网格 | 单一 mesh `STEER_WHEEL`，13 个 primitive，15,050 三角面；含轮缘、三辐、多功能按键（12 键）、气囊盖/徽标、下辐铝嵌条 |
| 轴心（轮心，glTF 根坐标） | **(0.580, 2.485, 2.710)** |
| 静止旋转（glTF 节点） | 四元数 `[x, y, z, w] = [0.241922, 0.0, 0.0, 0.970296]` = **绕 +X 旋转 +28.0°**；Three.js Euler XYZ = `(0.488692, 0, 0)` |
| 节点局部轴（在根坐标系中的方向） | X = (1, 0, 0)（车辆左）；Y = (0, 0.882948, 0.469472)（轮面“上”，朝前上）；**Z = (0, -0.469472, 0.882948)** |
| 转向旋转轴 | **节点局部 +Z = 根坐标单位向量 `(0, -0.469472, 0.882948)`**（沿转向柱指向车头前下方、远离驾驶员；即轮面法线反方向） |
| 静止姿态旋转 | `rotation.z = 0`（只有 28° 的 X 倾角）。正 `rotation.z` 绕局部 +Z（右手定则）：驾驶员视角为**顺时针 = 向右打**——实测 `rotation.z=+0.85 rad` 时轮缘上缘由 `(0.58, 2.690, 2.819)` 移到 `(0.4057, 2.6202, 2.7819)`（向车右 -X 移动）；游戏里 `steer` 取 ±0.6 时 `rotation.z = ±5.1 rad`（约 ±292°，接近满舵） |
| JS 用法 | `const sw = root.getObjectByName('STEER_WHEEL'); sw.rotation.z = steer * 8.5;`（不要改 `rotation.x/y`；若加载器把四元数烤成矩阵，确保仍能写入绕局部 Z 的旋转） |
| Three.js 数学 | Euler 'XYZ' 下 `R = Rx(0.488692)·Rz(θ)`，因此 `rotation.z` 严格绕转向轴；静止时 local Z 指向车头前下，故绕它转动不会碰到仪表台/转向柱 |
| UE 用法 | 将 `STEER_WHEEL` 作为独立 Static Mesh / 子 Actor 挂在 `(58.0, 71.0, 248.5)` cm（UE 坐标换算：X_ue = Z_gltf，Y_ue = X_gltf，Z_ue = Y_gltf；导入器通常自动转），Rotation 只保留绕 X 的 +28° 静止倾角；转向时绕自身局部 Z（即沿柱轴）加 Roll。若用本地坐标直接做动画，旋转轴 = 局部 +Z |
| 轮缘尺寸 | 轮缘中心线直径 **Ø0.464 m**（R=0.232 m，落在 0.44–0.46 m 要求内）；含握把截面外径 ≈0.512 m，内径 ≈0.411 m；3/9 点握位加粗、12 点橙色皮革标、双排奶油色缝线 |
| 根坐标包围盒 | min (0.324, 2.250, 2.553) ／ max (0.836, 2.721, 2.852)；x 宽 0.512 m、y 高 0.471 m、z 深 0.299 m |
| 注意 | `MOD_Steer_Column`（护罩 + 左右拨杆）是**静止**模块，不随 `STEER_WHEEL` 旋转；拨杆位于轮后，不参与转向动画 |

> 已通过解析导出 GLB 复核：节点索引 35，`translation=[0.58, 2.485, 2.71]`，`rotation=[0.241922, 0.0, 0.0, 0.970296]`；对局部 +Z 施加节点矩阵得 `(0.0, -0.469472, 0.882948)`。
>
> **Three.js 实测（node_modules/three：Object3D.quaternion.fromArray(静止四元数) → Three 自动转 Euler XYZ → 直接写 `rotation.z`）**：静止 Euler = `(0.488693, 0, 0)`；写 `rotation.z=0.30/0.85/1.50/2.55 rad` 以及游戏极值 `steer=±0.6 → rotation.z=±5.1 rad` 后，局部 +Z 在根坐标中始终为 `(0, -0.469472, 0.882948)`（与静止轴点积 1.000000），无进动/偏航。轮缘上缘标记点：`0`→(0.5800, 2.6898, 2.8189)；`+0.85 rad`→(0.4057, 2.6202, 2.7819)（向车右 = 顺时针右打）；`+5.1 rad`(steer=+0.6)→(0.7948, 2.5624, 2.7512)；`-5.1 rad`(steer=-0.6)→(0.3652, 2.5624, 2.7512)。说明 `rotation.z = steer * 8.5` 完全按束角轴工作。

## 5. 包围盒与预算

- 全模型 glTF 包围盒：min `(-1.5146, 0.97, 0.8175)`，max `(1.5146, 3.29, 4.15)`，尺寸 `(3.0292, 2.32, 3.3325) m`。
  - 超出驾驶室标称范围的部分都是**外部可见件**：左右后视镜（x ±1.515）、蓝漆引擎盖（z→4.15）、后围板后缘（z 0.8175）。
- 三角面 **215,796**（预算 80k–250k）；顶点 163,627；Draw call 上限：36 个 mesh、280 个 primitive（按材质拆分）。
- GLB **14.90 MB**（预算 ≤12–16 MB；内嵌 PNG 5.47 MB + 几何/JSON 约 9.43 MB）。
- 扩展：`KHR_materials_clearcoat, KHR_materials_emissive_strength, KHR_materials_specular`；`extensionsRequired = []`。Three.js r150+ / UE5 glTF 导入均支持；若目标端不支持 `KHR_materials_emissive_strength`，请把发光材质的 Emissive 乘数按 §7 表手工补偿（否则屏幕会偏暗）。

## 6. 贴图资源（全部内嵌 PNG，25 张，5.47 MB）

| 资源名 | MIME | 大小 |
|---|---|---|
| `alcantara_color` | png | 61.2 KB |
| `alu_color` | png | 41.6 KB |
| `alu_normal` | png | 202.6 KB |
| `carpet_color` | png | 422.8 KB |
| `carpet_normal` | png | 582.3 KB |
| `center_ui` | png | 99.6 KB |
| `climate_ui` | png | 8.9 KB |
| `cluster_ui` | png | 81.3 KB |
| `coarse_normal` | png | 362.0 KB |
| `fabric_color_headliner` | png | 429.6 KB |
| `fabric_color_pillow` | png | 454.0 KB |
| `fabric_color_visor` | png | 442.3 KB |
| `fabric_normal` | png | 631.1 KB |
| `leather_color_charcoal` | png | 431.0 KB |
| `leather_color_cream` | png | 126.5 KB |
| `leather_color_navy` | png | 127.5 KB |
| `leather_color_orange` | png | 126.4 KB |
| `leather_color_softtouch` | png | 406.7 KB |
| `leather_normal` | png | 473.6 KB |
| `mirror_reflect` | png | 43.7 KB |
| `phone_ui` | png | 9.1 KB |
| `steer_badge` | png | 8.5 KB |
| `switches_ui` | png | 6.0 KB |
| `visor_label` | png | 19.2 KB |
| `wheel_icons` | png | 1.2 KB |

- **CC0 扫描重着色（ambientCG）**：`leather_color_{navy,cream,orange}` + `leather_normal`（Leather037）；`leather_color_{charcoal,softtouch}` + `coarse_normal` + `alcantara_color`（Leather030）；`fabric_color_{headliner,visor,pillow}` + `fabric_normal`（Fabric036）；`alu_color` + `alu_normal`（Metal009）；`carpet_color` + `carpet_normal`（Carpet016）。来源/许可/做法见 `REPORT.md §2`。
- **自绘 UI/图像**（Pillow，`make_textures.py`）：`cluster_ui`(1024×400)、`center_ui`(1024×640)、`climate_ui`(768×112)、`switches_ui`(1024×160)、`wheel_icons`(512×64)、`steer_badge`(512×160)、`mirror_reflect`(384×512)、`visor_label`(512×192)、`phone_ui`(160×320)。
- 字体：Windows 系统字体 Segoe UI / Bahnschrift / Microsoft YaHei（位图化进 UI 贴图或转成网格字），未分发字体文件。

## 7. 材质与亮度（共 40 个材质，全部 `doubleSided=true`）

- 色板：深海军蓝皮革（mid ≈ sRGB #1C314E，roughness 0.47）、奶油白皮革（≈ #D8CCB2，0.50）、炭黑/石墨软包（≈ #2E343E，0.50–0.72）、拉丝铝（metallic 1.0，roughness 0.30）、亮铬（0.10）、钢琴黑/深蓝（0.085–0.11 + clearcoat）、橙色点缀（≈ #DE6220）、奶油/橙色缝线（0.66–0.72）。
- **发光材质与强度**（`KHR_materials_emissive_strength`，glTF emissiveFactor=1,1,1 乘贴图/颜色）：

| 材质 | emissiveStrength | roughness |
|---|---|---|
| `UI_Center` | 1.85 | 0.14 |
| `UI_Switches` | 1.75 | 0.30 |
| `UI_Climate` | 2.00 | 0.20 |
| `Em_Amber` | 3.40 | 0.35 |
| `Em_WarmWhite` | 2.80 | 0.35 |
| `UI_Cluster` | 2.35 | 0.16 |
| `Em_Green` | 1.78 | 0.35 |
| `Em_White` | 2.40 | 0.35 |
| `Em_AmberDim` | 1.25 | 0.40 |
| `Lens_Amber` | 1.40 | 0.22 |
| `Mirror_Glass` | 1.15 | 0.07 |
| `UI_Phone` | 1.10 | 0.12 |
| `UI_WheelIcons` | 1.90 | 0.30 |

- 实机（Three.js ACES / UE）说明：本预览未依赖任何“只存在于预览的补光”来兜底材质底色——底色/粗糙度即最终值；预览额外用了黄昏太阳 3.4、窗外天光 80 W、侧窗冷补 42 W、顶棚暖反射 26 W 与 4 个 2.2–5.5 W 暖色点光模拟实机车内暖点。实机建议：太阳/半球光/环境贴图 + 车内 2–4 个暖色点光（2700–3200K，强度相当于 3–8 W）+ 现有自发光材质即可；屏幕在 ACES 下已留有余量（cluster 2.35 / center 1.85 不会过曝成白板）。
- 全部材质 double-sided（含镜像门板/薄条带/字壳），Three.js 会正确翻转背面法线；UE 里可对封闭实体关闭 Two-Sided 以省开销。PBR 贴图：albedo 为 sRGB，normal 为 OpenGL(Y+) 切线空间（glTF 规范）；未导出 tangent（Three.js/UE 自动生成）。
- UV：屏幕/徽标/标贴使用显式 UV 贴图；皮革/织物/金属/地毯使用按米制的盒式投影（`uv_scale` tiles/m），所有模块共享同一套贴图，便于合并批次。

## 8. 预览渲染（Cycles CPU，均与 GLB 同一场景仅作 Preview）

- **主预览** `cab_preview_1440x900.png`：1440×900，眼位/注视点同游戏；`lens=16.989 mm`（36 mm 水平传感器 → HFOV 93.32°，VFOV 67.0°）；Cycles CPU，96 samples（adaptive threshold 0.03 + OIDN denoise），AgX “Medium High Contrast”，exposure 0.15，渲染 126.4 s。
- **结构预览** `cab_preview_structure.png`：相机 glTF `(0.08, 2.98, 0.42)` → 注视 `(0.44, 2.27, 2.95)`，16 mm；为展示两座椅/Console/顶棚，渲染时仅隐藏 `MOD_Rear_Bulkhead`（不写入 GLB）；72 samples，130.8 s。
- **预览专用、不导出**：`Preview` collection 中的相机、太阳/面光/点光、渐变 World、`Preview_BackdropCard`（40 m 外的 150×75 m 自发光金色黄昏海滨公路画卡，Pillow 绘制 `tex/preview_backdrop.png`）。
- 环境中可见的公路/山/海/夕阳/远车全部来自这张预览画卡 + 后视镜自发光贴图；GLB 内不包含任何外部世界。

## 9. 接入注意事项 / 已知限制

1. **无玻璃**：挡风/侧窗为真实开口；如需雨滴/反光，请在外部加透明玻璃层。
2. **后视镜**为自发光烘焙反射贴图（不是实时镜面），左/右共用同一张；若需要实时反射可在 UE 替换 `Mirror_Glass` 材质槽。
3. **全部静态**：座椅、遮阳板、雨刮、拨杆、出风口、杯架等均不做独立动画（模块已分开，可在 UE 里对 `MOD_SunVisor_*`、`MOD_Wipers`、`MOD_Seat_*` 等追加动画；`STEER_WHEEL` 是唯一按约定必须可转的节点）。
4. **结构预览**隐藏了后围板（仅该张预览）；GLB 中后围板完整存在，默认视角不可见。
5. 细节文字（START/STOP、EXH BRAKE、USB-C 等）字号很小，1440×900 下部分仅作纹理级提示；主要信息（33 km/h、D4、618 km、22.5°、SHANHAI/山海物流、导航卡片）在 1440×900 可读。
6. 贴图为实时级分辨率（PBR 512、UI 512–1024、徽标 512×160），非 4K 电影级；UE 若做近景可替换为 2K 版本。
7. GLB 14.90 MB 在 12–16 MB 预算内但高于 12 MB 软目标；主要体积为 16 张 PBR PNG（约 5.20 MB），UE 转 UAsset 后可压 BC7/BC5。

## 10. 复现

```powershell
$py = 'C:\Users\zunff\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe'   # 任意带 Pillow+numpy 的 Python
& $py tools/blender/truck-interior/make_textures.py      # UI 屏/徽标/贴纸/预览画卡? (画卡单独)
& $py tools/blender/truck-interior/make_backdrop.py      # 预览画卡
& $py tools/blender/truck-interior/prepare_cc0.py        # CC0 扫描 → 调色贴图（需先有 tex/cc0/ 原始下载）
& 'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe' --background --factory-startup `
    --python tools/blender/truck-interior/build_cab_interior.py -- --views hero,structure --samples 96 --time-limit 280
& $py tools/blender/truck-interior/write_docs.py         # 由 _glb_stats.json 重新生成本 MANIFEST / REPORT
```
`--fast` 生成 960×600 WIP 预览（`_wip_hero.png` / `_wip_structure.png`）；`--no-render` 仅建模+导出+校验；`--render-out PATH` 覆盖主预览路径。
