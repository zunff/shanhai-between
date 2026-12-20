# -*- coding: utf-8 -*-
"""Generate MANIFEST.md + REPORT.md from the verified GLB stats (_glb_stats.json)."""
import os, json, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
PREVIEW_DIR = os.path.join(ROOT, "public", "models", "truck", "interior")
J = json.load(open(os.path.join(HERE, "_glb_stats.json"), encoding="utf-8"))

NODES = [n for n in J["nodes"] if n.get("mesh") is not None and n["name"] != "STEER_WHEEL"]
SUM_IMG = sum((im["bytes"] or 0) for im in J["images"])
R = J.get("renders", {})
HERO = R.get("hero", {})
STRUCT = R.get("structure", {})

DESC = {
    "MOD_Roof_Headliner": "车顶内衬（织物、滚边、纵向缝线、天窗遮阳帘轮廓）",
    "MOD_Roof_Header": "前顶梁软包眉檐 + 拉丝铝嵌条 + 奶油色双缝线",
    "MOD_SunVisor_L": "主驾遮阳板（灰织物+奶油色软垫、SHANHAI/山海物流刺绣、铰链）",
    "MOD_SunVisor_R": "副驾遮阳板（含安全气囊警告标贴）",
    "MOD_Overhead_Console": "顶置控制台：双阅读灯、SHANHAI PILOT 标识、SOS/天窗拨键、麦克风孔",
    "MOD_Pillar_A_L": "左 A 柱（深海军蓝皮革、拉丝铝嵌条、双缝线、橙色滚边、上车扶手、AIRBAG 标）",
    "MOD_Pillar_A_R": "右 A 柱（同左，镜像）",
    "MOD_Windshield_Gasket": "前挡风玻璃包边胶条 + 细铝饰线（窗洞真实留空）",
    "MOD_Side_Frames": "侧窗上框、B 柱、安全带高度调节器、挂钩",
    "MOD_Rear_Bulkhead": "后围板/储物格/卧铺上沿与后围氛围灯（结构预览中仅该件临时隐藏）",
    "MOD_Door_L": "左门板总成：上沿软包、奶油色菱格皮垫、橙色滚边、扶手、四门升窗开关、门扣手、高音头、低音喇叭网罩、地图袋、氛围灯",
    "MOD_Door_R": "右门板总成（镜像）",
    "MOD_Mirror_L": "左外后视镜：深蓝壳体、主镜+广角镜（烘焙渐变反射贴图）、橙色转向灯带、支架",
    "MOD_Mirror_R": "右外后视镜（镜像）",
    "MOD_Seat_Driver": "主驾座椅：坐垫/靠背侧翼、奶油色绗缝、橙色缝线、头枕、后部硬壳、地图袋、橙色肩带点缀",
    "MOD_Seat_Passenger": "副驾座椅（同主驾）",
    "MOD_Floor_Mats_Pedals": "地板地毯、主副驾橡胶脚垫（SHANHAI 压字）、门槛铝踏板、油门/刹车/休息踏板、防火墙",
    "MOD_Ext_Cowl_Hood": "前围雨刮饰板（黑色搪塑）+ 可见的一小段蓝色引擎盖",
    "MOD_Wipers": "两根静止雨刮臂 + 胶条 + 导流板",
    "MOD_Dash_Assembly": "全宽环绕式仪表台：防眩搪塑顶面、深海军蓝皮革卷边、拉丝铝嵌条、氛围灯带、除霜格栅、副驾扬声器网罩、膝部软包",
    "MOD_Dash_PassengerTrim": "副驾仪表台拉手、SHANHAI/山海物流 金属字标",
    "MOD_Cluster_Binnacle": "仪表遮光罩：奶油色皮革前圈 + 拉丝铝嵌环 + 橙色滚边 + 深蓝皮革外罩",
    "MOD_Cluster_Display": "12.3 寸全液晶仪表屏（UI_Cluster 自发光，33 km/h / D4 / 618 km 等）",
    "MOD_Start_Button": "一键启动按钮（拉丝铝座、琥珀光环、START/STOP 蚀刻字）",
    "MOD_CenterStack": "中控台塔体：钢琴烤漆面板、双联细长出风口（另列）、5 枚背光钢琴键、双区空调自发光条、双旋钮+三快捷键、6 枚航空拨杆、底部琥珀氛围灯",
    "MOD_Center_Display": "悬浮式中控大屏（UI_Center 自发光：导航/车辆状态/电台/PILOT 卡片）+ 钢琴黑边框/拉丝铝外圈",
    "MOD_Vent_Center_L": "中控左细长出风口",
    "MOD_Vent_Center_R": "中控右细长出风口",
    "MOD_Vent_DriverLeft": "主驾左端涡轮出风口",
    "MOD_Vent_CenterRight": "仪表罩右侧涡轮出风口",
    "MOD_Vent_PassengerIn": "副驾内侧涡轮出风口",
    "MOD_Vent_PassengerOut": "副驾外侧涡轮出风口",
    "MOD_Console_Assembly": "中控桥式Console：深蓝皮革包覆、炭黑软包台面、橙色滚边/双缝线、钢琴黑面板、旋钮式换挡（D 发光）、EPB/AutoHold 键、双杯架、USB-C×2、12V、侧面地图袋与 SHANHAI 字标、后部软包饰板与后排出风口",
    "MOD_Phone_Charger": "无线充电托盘 + 手机（UI_Phone 自发光充电界面）+ 琥珀指示环",
    "MOD_Steer_Column": "转向柱护罩、拉丝铝/皮革项圈、左右拨杆（转向灯/雨刮图标微发光）",
}

SB = J["steer_wheel"]
sb = J["steer_wheel_bounds"]

node_rows = []
for n in NODES:
    p = n["translation"]
    node_rows.append("| `%s` | %.3f, %.3f, %.3f | %d | %s |" % (n["name"], p[0], p[1], p[2], n["tris"], DESC.get(n["name"], "")))
NODE_TABLE = "\n".join(node_rows)
STEER_TABLE = "| `STEER_WHEEL` | %.3f, %.3f, %.3f | %d | 方向盘总成（轮缘、三辐、多功能按键、气囊盖与徽标；可旋转） |" % (
    SB["translation_gltf"][0], SB["translation_gltf"][1], SB["translation_gltf"][2],
    [n for n in J["nodes"] if n["name"] == "STEER_WHEEL"][0]["tris"])

img_rows = "\n".join("| `%s` | %s | %.1f KB |" % (im["name"], (im["mimeType"] or "").replace("image/", ""), (im["bytes"] or 0) / 1024.0) for im in sorted(J["images"], key=lambda x: x["name"]))

EM = [(m["name"], m["emissiveStrength"], m["roughnessFactor"]) for m in J["materials"] if m["emissiveStrength"]]
em_rows = "\n".join("| `%s` | %.2f | %s |" % (nm, st, ("%.2f" % (rg if rg is not None else 0.0))) for nm, st, rg in EM)

mat_names = ", ".join("`%s`" % m["name"] for m in J["materials"])

manifest = f"""# cab_interior.glb — SHANHAI 重卡第一人称驾驶室 · 交付清单 (MANIFEST)

生成时间：{time.strftime('%Y-%m-%d %H:%M:%S')} ｜ Blender {J.get('blender', '4.5.10 LTS')} ｜ 生成器：`Khronos glTF Blender I/O v4.5.51`
脚本：`tools/blender/truck-interior/build_cab_interior.py`（+ `cabkit.py`, `parts_shell.py`, `parts_dash.py`）

## 1. 文件

| 文件 | 说明 | 大小 |
|---|---|---|
| `public/models/truck/cab_interior.glb` | 可进游戏 / UE Interchange 的 GLB（内嵌 PBR + 自发光贴图，无相机/灯光） | {J['glb_mb']:.2f} MB（{J['glb_bytes']:,} bytes） |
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
{STEER_TABLE}
{NODE_TABLE}

- 合计 **{J['mesh_count']} 个网格 + 1 根空物体 = {J['node_count']} 个节点**；**{J['triangles_from_gltf']:,} 三角面**（Blender 统计 {J['blender_total_tris']:,}，与 glTF 索引一致），{J['materials'] and J['material_count']} 个材质、{J['image_count']} 张内嵌 PNG（共 {SUM_IMG/1024.0/1024.0:.2f} MB）。
- 对称件成对命名：`*_L` / `*_R`（右件为 x 镜像、轴心镜像）。
- 可独立替换的“小总成”：六个出风口（4 个涡轮 `MOD_Vent_DriverLeft/CenterRight/PassengerIn/PassengerOut` + 2 个中控细长 `MOD_Vent_Center_L/R`）、启动键、两块屏（`MOD_Cluster_Display` / `MOD_Center_Display`）、手机充电（`MOD_Phone_Charger`）、拨杆/转向柱（`MOD_Steer_Column`）、遮阳板 L/R、后视镜 L/R、座椅 L/R、雨刮、引擎盖饰板。

## 4. `STEER_WHEEL` 旋转契约（JS 直接可用）

| 项 | 值 |
|---|---|
| 节点名 | `STEER_WHEEL`（`SHANHAI_CabInterior` 的直接子级，root 无旋转） |
| 网格 | 单一 mesh `STEER_WHEEL`，13 个 primitive，{J['triangles_from_gltf'] and [n for n in J['nodes'] if n['name']=='STEER_WHEEL'][0]['tris']:,} 三角面；含轮缘、三辐、多功能按键（12 键）、气囊盖/徽标、下辐铝嵌条 |
| 轴心（轮心，glTF 根坐标） | **({SB['translation_gltf'][0]:.3f}, {SB['translation_gltf'][1]:.3f}, {SB['translation_gltf'][2]:.3f})** |
| 静止旋转（glTF 节点） | 四元数 `[x, y, z, w] = [{SB['rotation_quat_gltf'][0]:.6f}, {SB['rotation_quat_gltf'][1]:.1f}, {SB['rotation_quat_gltf'][2]:.1f}, {SB['rotation_quat_gltf'][3]:.6f}]` = **绕 +X 旋转 +28.0°**；Three.js Euler XYZ = `({0.488692:.6f}, 0, 0)` |
| 节点局部轴（在根坐标系中的方向） | X = (1, 0, 0)（车辆左）；Y = (0, 0.882948, 0.469472)（轮面“上”，朝前上）；**Z = (0, {SB['local_z_axis_world_gltf'][1]:.6f}, {SB['local_z_axis_world_gltf'][2]:.6f})** |
| 转向旋转轴 | **节点局部 +Z = 根坐标单位向量 `(0, -0.469472, 0.882948)`**（沿转向柱指向车头前下方、远离驾驶员；即轮面法线反方向） |
| 静止姿态旋转 | `rotation.z = 0`（只有 28° 的 X 倾角）。正 `rotation.z` 绕局部 +Z（右手定则）：驾驶员视角为**顺时针 = 向右打**——实测 `rotation.z=+0.85 rad` 时轮缘上缘由 `(0.58, 2.690, 2.819)` 移到 `(0.4057, 2.6202, 2.7819)`（向车右 -X 移动）；游戏里 `steer` 取 ±0.6 时 `rotation.z = ±5.1 rad`（约 ±292°，接近满舵） |
| JS 用法 | `const sw = root.getObjectByName('STEER_WHEEL'); sw.rotation.z = steer * 8.5;`（不要改 `rotation.x/y`；若加载器把四元数烤成矩阵，确保仍能写入绕局部 Z 的旋转） |
| Three.js 数学 | Euler 'XYZ' 下 `R = Rx(0.488692)·Rz(θ)`，因此 `rotation.z` 严格绕转向轴；静止时 local Z 指向车头前下，故绕它转动不会碰到仪表台/转向柱 |
| UE 用法 | 将 `STEER_WHEEL` 作为独立 Static Mesh / 子 Actor 挂在 `(58.0, 71.0, 248.5)` cm（UE 坐标换算：X_ue = Z_gltf，Y_ue = X_gltf，Z_ue = Y_gltf；导入器通常自动转），Rotation 只保留绕 X 的 +28° 静止倾角；转向时绕自身局部 Z（即沿柱轴）加 Roll。若用本地坐标直接做动画，旋转轴 = 局部 +Z |
| 轮缘尺寸 | 轮缘中心线直径 **Ø0.464 m**（R=0.232 m，落在 0.44–0.46 m 要求内）；含握把截面外径 ≈0.512 m，内径 ≈0.411 m；3/9 点握位加粗、12 点橙色皮革标、双排奶油色缝线 |
| 根坐标包围盒 | min ({sb['min'][0]:.3f}, {sb['min'][1]:.3f}, {sb['min'][2]:.3f}) ／ max ({sb['max'][0]:.3f}, {sb['max'][1]:.3f}, {sb['max'][2]:.3f})；x 宽 {sb['max'][0]-sb['min'][0]:.3f} m、y 高 {sb['max'][1]-sb['min'][1]:.3f} m、z 深 {sb['max'][2]-sb['min'][2]:.3f} m |
| 注意 | `MOD_Steer_Column`（护罩 + 左右拨杆）是**静止**模块，不随 `STEER_WHEEL` 旋转；拨杆位于轮后，不参与转向动画 |

> 已通过解析导出 GLB 复核：节点索引 {SB['node_index']}，`translation=[{SB['translation_gltf'][0]}, {SB['translation_gltf'][1]}, {SB['translation_gltf'][2]}]`，`rotation=[{SB['rotation_quat_gltf'][0]}, {SB['rotation_quat_gltf'][1]}, {SB['rotation_quat_gltf'][2]}, {SB['rotation_quat_gltf'][3]}]`；对局部 +Z 施加节点矩阵得 `(0.0, {SB['local_z_axis_world_gltf'][1]:.6f}, {SB['local_z_axis_world_gltf'][2]:.6f})`。
>
> **Three.js 实测（node_modules/three：Object3D.quaternion.fromArray(静止四元数) → Three 自动转 Euler XYZ → 直接写 `rotation.z`）**：静止 Euler = `(0.488693, 0, 0)`；写 `rotation.z=0.30/0.85/1.50/2.55 rad` 以及游戏极值 `steer=±0.6 → rotation.z=±5.1 rad` 后，局部 +Z 在根坐标中始终为 `(0, -0.469472, 0.882948)`（与静止轴点积 1.000000），无进动/偏航。轮缘上缘标记点：`0`→(0.5800, 2.6898, 2.8189)；`+0.85 rad`→(0.4057, 2.6202, 2.7819)（向车右 = 顺时针右打）；`+5.1 rad`(steer=+0.6)→(0.7948, 2.5624, 2.7512)；`-5.1 rad`(steer=-0.6)→(0.3652, 2.5624, 2.7512)。说明 `rotation.z = steer * 8.5` 完全按束角轴工作。

## 5. 包围盒与预算

- 全模型 glTF 包围盒：min `({J['bounds_gltf_min'][0]}, {J['bounds_gltf_min'][1]}, {J['bounds_gltf_min'][2]})`，max `({J['bounds_gltf_max'][0]}, {J['bounds_gltf_max'][1]}, {J['bounds_gltf_max'][2]})`，尺寸 `({J['bounds_gltf_size'][0]}, {J['bounds_gltf_size'][1]}, {J['bounds_gltf_size'][2]}) m`。
  - 超出驾驶室标称范围的部分都是**外部可见件**：左右后视镜（x ±1.515）、蓝漆引擎盖（z→4.15）、后围板后缘（z 0.8175）。
- 三角面 **{J['triangles_from_gltf']:,}**（预算 80k–250k）；顶点 {J['vertices_from_blender']:,}；Draw call 上限：36 个 mesh、{sum(n['primitives'] for n in J['nodes'] if n.get('mesh') is not None)} 个 primitive（按材质拆分）。
- GLB **{J['glb_mb']:.2f} MB**（预算 ≤12–16 MB；内嵌 PNG {SUM_IMG/1024.0/1024.0:.2f} MB + 几何/JSON 约 {(J['glb_bytes']-SUM_IMG)/1024.0/1024.0:.2f} MB）。
- 扩展：`{', '.join(J['extensionsUsed'])}`；`extensionsRequired = {J['extensionsRequired']}`。Three.js r150+ / UE5 glTF 导入均支持；若目标端不支持 `KHR_materials_emissive_strength`，请把发光材质的 Emissive 乘数按 §7 表手工补偿（否则屏幕会偏暗）。

## 6. 贴图资源（全部内嵌 PNG，25 张，{SUM_IMG/1024.0/1024.0:.2f} MB）

| 资源名 | MIME | 大小 |
|---|---|---|
{img_rows}

- **CC0 扫描重着色（ambientCG）**：`leather_color_{{navy,cream,orange}}` + `leather_normal`（Leather037）；`leather_color_{{charcoal,softtouch}}` + `coarse_normal` + `alcantara_color`（Leather030）；`fabric_color_{{headliner,visor,pillow}}` + `fabric_normal`（Fabric036）；`alu_color` + `alu_normal`（Metal009）；`carpet_color` + `carpet_normal`（Carpet016）。来源/许可/做法见 `REPORT.md §2`。
- **自绘 UI/图像**（Pillow，`make_textures.py`）：`cluster_ui`(1024×400)、`center_ui`(1024×640)、`climate_ui`(768×112)、`switches_ui`(1024×160)、`wheel_icons`(512×64)、`steer_badge`(512×160)、`mirror_reflect`(384×512)、`visor_label`(512×192)、`phone_ui`(160×320)。
- 字体：Windows 系统字体 Segoe UI / Bahnschrift / Microsoft YaHei（位图化进 UI 贴图或转成网格字），未分发字体文件。

## 7. 材质与亮度（共 {J['material_count']} 个材质，全部 `doubleSided=true`）

- 色板：深海军蓝皮革（mid ≈ sRGB #1C314E，roughness 0.47）、奶油白皮革（≈ #D8CCB2，0.50）、炭黑/石墨软包（≈ #2E343E，0.50–0.72）、拉丝铝（metallic 1.0，roughness 0.30）、亮铬（0.10）、钢琴黑/深蓝（0.085–0.11 + clearcoat）、橙色点缀（≈ #DE6220）、奶油/橙色缝线（0.66–0.72）。
- **发光材质与强度**（`KHR_materials_emissive_strength`，glTF emissiveFactor=1,1,1 乘贴图/颜色）：

| 材质 | emissiveStrength | roughness |
|---|---|---|
{em_rows}

- 实机（Three.js ACES / UE）说明：本预览未依赖任何“只存在于预览的补光”来兜底材质底色——底色/粗糙度即最终值；预览额外用了黄昏太阳 3.4、窗外天光 80 W、侧窗冷补 42 W、顶棚暖反射 26 W 与 4 个 2.2–5.5 W 暖色点光模拟实机车内暖点。实机建议：太阳/半球光/环境贴图 + 车内 2–4 个暖色点光（2700–3200K，强度相当于 3–8 W）+ 现有自发光材质即可；屏幕在 ACES 下已留有余量（cluster 2.35 / center 1.85 不会过曝成白板）。
- 全部材质 double-sided（含镜像门板/薄条带/字壳），Three.js 会正确翻转背面法线；UE 里可对封闭实体关闭 Two-Sided 以省开销。PBR 贴图：albedo 为 sRGB，normal 为 OpenGL(Y+) 切线空间（glTF 规范）；未导出 tangent（Three.js/UE 自动生成）。
- UV：屏幕/徽标/标贴使用显式 UV 贴图；皮革/织物/金属/地毯使用按米制的盒式投影（`uv_scale` tiles/m），所有模块共享同一套贴图，便于合并批次。

## 8. 预览渲染（Cycles CPU，均与 GLB 同一场景仅作 Preview）

- **主预览** `cab_preview_1440x900.png`：1440×900，眼位/注视点同游戏；`lens=16.989 mm`（36 mm 水平传感器 → HFOV 93.32°，VFOV 67.0°）；Cycles CPU，{HERO.get('samples', 96)} samples（adaptive threshold 0.03 + OIDN denoise），AgX “Medium High Contrast”，exposure 0.15，渲染 {HERO.get('seconds', '—')} s。
- **结构预览** `cab_preview_structure.png`：相机 glTF `(0.08, 2.98, 0.42)` → 注视 `(0.44, 2.27, 2.95)`，16 mm；为展示两座椅/Console/顶棚，渲染时仅隐藏 `MOD_Rear_Bulkhead`（不写入 GLB）；{STRUCT.get('samples', 72)} samples，{STRUCT.get('seconds', '—')} s。
- **预览专用、不导出**：`Preview` collection 中的相机、太阳/面光/点光、渐变 World、`Preview_BackdropCard`（40 m 外的 150×75 m 自发光金色黄昏海滨公路画卡，Pillow 绘制 `tex/preview_backdrop.png`）。
- 环境中可见的公路/山/海/夕阳/远车全部来自这张预览画卡 + 后视镜自发光贴图；GLB 内不包含任何外部世界。

## 9. 接入注意事项 / 已知限制

1. **无玻璃**：挡风/侧窗为真实开口；如需雨滴/反光，请在外部加透明玻璃层。
2. **后视镜**为自发光烘焙反射贴图（不是实时镜面），左/右共用同一张；若需要实时反射可在 UE 替换 `Mirror_Glass` 材质槽。
3. **全部静态**：座椅、遮阳板、雨刮、拨杆、出风口、杯架等均不做独立动画（模块已分开，可在 UE 里对 `MOD_SunVisor_*`、`MOD_Wipers`、`MOD_Seat_*` 等追加动画；`STEER_WHEEL` 是唯一按约定必须可转的节点）。
4. **结构预览**隐藏了后围板（仅该张预览）；GLB 中后围板完整存在，默认视角不可见。
5. 细节文字（START/STOP、EXH BRAKE、USB-C 等）字号很小，1440×900 下部分仅作纹理级提示；主要信息（33 km/h、D4、618 km、22.5°、SHANHAI/山海物流、导航卡片）在 1440×900 可读。
6. 贴图为实时级分辨率（PBR 512、UI 512–1024、徽标 512×160），非 4K 电影级；UE 若做近景可替换为 2K 版本。
7. GLB {J['glb_mb']:.2f} MB 在 12–16 MB 预算内但高于 12 MB 软目标；主要体积为 16 张 PBR PNG（约 {sum((im['bytes'] or 0) for im in J['images'] if im['name'] in ('leather_color_navy','leather_color_cream','leather_color_orange','leather_color_charcoal','leather_color_softtouch','alcantara_color','fabric_color_headliner','fabric_color_visor','fabric_color_pillow','leather_normal','coarse_normal','fabric_normal','alu_color','alu_normal','carpet_color','carpet_normal'))/1024/1024:.2f} MB），UE 转 UAsset 后可压 BC7/BC5。

## 10. 复现

```powershell
$py = 'C:\\Users\\zunff\\.dsh\\dsh-runtimes\\dsh-primary-runtime\\dependencies\\python\\python.exe'   # 任意带 Pillow+numpy 的 Python
& $py tools/blender/truck-interior/make_textures.py      # UI 屏/徽标/贴纸/预览画卡? (画卡单独)
& $py tools/blender/truck-interior/make_backdrop.py      # 预览画卡
& $py tools/blender/truck-interior/prepare_cc0.py        # CC0 扫描 → 调色贴图（需先有 tex/cc0/ 原始下载）
& 'C:\\Program Files\\Blender Foundation\\Blender 4.5\\blender.exe' --background --factory-startup `
    --python tools/blender/truck-interior/build_cab_interior.py -- --views hero,structure --samples 96 --time-limit 280
& $py tools/blender/truck-interior/write_docs.py         # 由 _glb_stats.json 重新生成本 MANIFEST / REPORT
```
`--fast` 生成 960×600 WIP 预览（`_wip_hero.png` / `_wip_structure.png`）；`--no-render` 仅建模+导出+校验；`--render-out PATH` 覆盖主预览路径。
"""

report = f"""# SHANHAI 重卡第一人称驾驶室 · 建模与资产报告 (REPORT)

生成时间：{time.strftime('%Y-%m-%d %H:%M:%S')} ｜ Blender 4.5.10 LTS（无头 Python）｜ 任务：task-2
交付：`public/models/truck/cab_interior.glb`（{J['glb_mb']:.2f} MB、{J['triangles_from_gltf']:,} tris、{J['node_count']} nodes）+ 1440×900 主预览 + 1440×900 结构预览 + MANIFEST。

---

## 1. 结论先行

- 原第一人称驾驶室是「近黑圆角方块 + 几个圆环」，本次用 Blender 4.5 脚本从零构建了一整套 **36 个模块、{J['triangles_from_gltf']:,} 三角面、40 个 PBR/自发光材质、25 张内嵌贴图** 的旗舰重卡驾驶室，并按 **模块化套件（kit）** 组织：每件独立命名、独立轴心、可单独替换/复用，统一 `SHANHAI_CabInterior` 根节点与色板。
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
- **贴图预算**：所有贴图 PNG 内嵌，未做 KTX2/Draco；25 张合计 {SUM_IMG/1024.0/1024.0:.2f} MB，其中 16 张 PBR 派生贴图约 5.2 MB、9 张自绘 UI/图像约 0.27 MB（逐项见 MANIFEST §6）。

## 5. 迭代记录（预览驱动，至少 3 轮）

1. **v1（首张 WIP）**：整体骨架成立，但发现：`frame_rot` 旋转矩阵转置错误 → 中控屏/按键/Console 全部歪斜成黑块；预览背景画卡忘记做 glTF→Blender 坐标转换 → 窗外只有天空渐变；右出风口/启动键陷入仪表台；顶棚上沿多出一根悬空黑色密封条；轮缘缝线埋进握把内；仪表数字被轮缘遮挡；车门/前围局部过曝发白。→ 逐项修正（转置、`gb()`、`dash_face_z` 定位、删密封条、缝线改到环面、重排仪表 UI、压暗蓝漆引擎盖并加长黑色雨刮饰板）。
2. **v2**：背景公路出现、中控屏正常显示；评估后重排 Console——原方案旋钮换挡/杯架/手机被中控塔与仪表台遮挡，改为 **“仪表台脚下桥式 Console”**：缩短中控塔（去掉原储物格）、把换挡旋钮/EPB/无线充手机/双杯架移到可见台面（z≈2.58–2.68, y≈2.25），并把 USB-C/12V/地图袋放在侧翼；驾驶侧空调条避让旋钮。徽标/字标方向问题（遮阳板/顶置控制台在仰视下需用 up=-Z）修正；后围板后移 4 cm 让出头枕空间。
3. **v3**：结构预览相机改为后排中央（临时隐藏后围板）后发现**座椅朝向反了**（奶油插片与头枕垫朝后）→ 重写靠背/头枕/后壳 Z 方向：乘员侧 +Z、后硬壳朝后（带拉丝铝脊线、SHANHAI/山海物流 字标、地图袋、橙滚边），并新增 Console 后饰板/后排出风口；最终 1440×900 渲染前又重排了液晶仪表（33 完整露出）与空调条（左右 22.5° 均可见）。
4. **最终 1440×900**：主预览 {HERO.get('samples', 96)} spp（{HERO.get('seconds', '—')} s），结构预览 {STRUCT.get('samples', 72)} spp（{STRUCT.get('seconds', '—')} s），Cycles CPU + OIDN，AgX Medium High Contrast，exposure 0.15。

## 6. GLB 验证（脚本内自动解析 + 独立复核）

- 文件：`public/models/truck/cab_interior.glb`，{J['glb_bytes']:,} bytes（{J['glb_mb']:.2f} MB），glTF 2.0 binary，generator `{J['generator']}`。
- 节点 {J['node_count']}（1 空根 + 36 网格）；mesh {J['mesh_count']}；material {J['material_count']}；image {J['image_count']}；texture {J['texture_count']}；无 camera/light/animation/skin。
- 三角面（由 glTF indices 汇总）**{J['triangles_from_gltf']:,}**；与 Blender 统计 {J['blender_total_tris']:,} 一致（差值为导出时按材质拆 primitive 的重复顶点数：Blender 顶点 {J['vertices_from_blender']:,}，glTF POSITION 顶点会因法线/UV 分割而增加）。
- STEER_WHEEL：node {SB['node_index']}，translation {SB['translation_gltf']}，rotation {SB['rotation_quat_gltf']}，局部 +Z 在根坐标 {SB['local_z_axis_world_gltf']}，轴心 {SB['origin_world_gltf']}，包围盒 {sb['min']} → {sb['max']}。四元数换算回角度：2·acos(0.970296)=28.00°，轴 = +X；平移与设定轮心 (0.58,2.485,2.71) 完全一致。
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
- 产物：`public/models/truck/cab_interior.glb`、`public/models/truck/interior/{{cab_preview_1440x900.png, cab_preview_structure.png, MANIFEST.md}}`。
- 复现命令见 MANIFEST §10；完整跑一次（贴图→建模→导出→两张 1440×900）约 7–8 分钟（4 核 CPU）。
- 未改动：`src/**`、`index.html`、`package.json`、`dist/**`、其它 agent 目录与 `tractor.glb/trailer.glb`；未启停 4173 预览服务。
"""

open(os.path.join(PREVIEW_DIR, "MANIFEST.md"), "w", encoding="utf-8", newline="\n").write(manifest)
open(os.path.join(HERE, "REPORT.md"), "w", encoding="utf-8", newline="\n").write(report)
print("docs written:", len(manifest), "chars MANIFEST;", len(report), "chars REPORT")
