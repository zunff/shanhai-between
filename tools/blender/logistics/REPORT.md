# 公路篇物流园 · 构建与校验报告（REPORT）

> 项目：《山海之间》UE5 美术重制 · 公路篇（黄昏海港山区）物流建筑 PCG 套件
> 工作目录：`C:\code\driver` · 生成：2026-12-20 · Blender 4.5.10 LTS · Cycles CPU + OIDN
> 交付物见 `public/models/logistics/MANIFEST.md`；本报告说明**方法、拼装规则、迭代、校验、已知问题与复现方式**。

---

## 1. 方法：PCG 套件 → 规则拼装 → 组装示例（与桥梁套件同一套工程方法）

1. **`make_textures.py`（Pillow + numpy）**
   - CC0 PBR 套装处理：`corrugated_iron_02` 取亮度重着色为 3 套波纹钢（`cold_panel` 冷白墙 / `cold_panel_grey` 蓝灰设备&雨棚底 / `roof_metal` 蓝灰屋面）+ 法线翻绿 + ORM；`concrete_wall_007`→`concrete`、`asphalt_04`→`asphalt`、`brown_planks_03`→`wood_pallet`（1024² base/normal + 512² ORM，kit 512 px 版）。
   - 程序化：`white_panel`（3 道竖缝 + 横缝 + 雨痕 + 高度场法线 + ORM）、`hazard`（黄黑斜纹）、`dock_numbers`（768×128：01–06 六格橙底编号）。
   - 自绘文字/图形（Pillow 字体 msyhbd / Impact / simhei）：`sign_cold_main`（3072×384：山海物流 SHANHAI LOGISTICS / 海港冷链仓 HARBOR COLD CHAIN HUB / −18°C COLD STORAGE）、`sign_cold_side`（1536×512）、`sign_yunling_main`（2048×448：云岭配送中心 YUNLING DISTRIBUTION / 山海物流 / 云岭站·24H 城配专线）、`sign_yunling_totem`（512×1024 立牌）、`sign_yunling_canopy`（1536×128 卸货区 DOCK 01–03）、`sign_gantry`（1024×256 SHANHAI 山海物流）、`logo_shanhai`（512² 山形+日出+波浪徽标）。
   - 集装箱涂装 4 套（`container_navy/orange/teal/white.jpg`，1024×512）：CC0 波纹亮度 × 4 色 + 自绘 Logo/中英文品牌/箱号/箱型/载重/上下边梁明暗。
   - 输出 `textures/`（组装用，34 张 ≈ 4.2 MB）与 `textures_kit/`（512 px 套件用 ≈ 0.85 MB）、`texture_sources.json`。
2. **`meshkit.py`**（与桥梁篇同一套内核，复制一份到本目录保持自包含）：`Geo` 材质分批累加器 + 世界空间盒式 UV 投影 + 显式 UV 文字面；`box / prism / cyl / tube / sphere / torus / disc / text_quad`；Principled→glTF 材质构建（baseColor / NormalMap / ORM→Roughness+Metallic+Occlusion / Emission / `KHR_materials_emissive_strength`）；`realize / instance`（共享 mesh data）/ `export_glb`（Y-up、无相机灯、JPEG q85）。
3. **`logistics_kit.py`**：30 个 `LOG_*` 部件生成器（`geo_steel_column / geo_box_girder / geo_corrugated_panel / geo_roof_panel / geo_roof_purlin / geo_dock_platform / geo_dock_canopy / geo_roller_door / geo_dock_seal / geo_dock_light / geo_bollard / geo_dock_bumper / geo_glass_curtain / geo_white_panel / geo_trim_band / geo_coldroom_door / geo_logo / geo_pallet_stack / geo_condenser / geo_light_pole / geo_louver / geo_guardrail / geo_container / geo_sign_rect / geo_sign_totem`）+ 4 个拼装函数 `build_coldchain / build_yunling / build_gantry / build_containers` + 材质表 + `KIT_NOTES`。
   - `Assembler`：同 key 部件首次 `realize`，之后 `mk.instance` 共享 mesh data；每个实例节点有语义名（`RollerDoor_03`、`DockSeal_03`、`DockCanopy_02`、`RoofCondenser_04`、`Container_07_Navy`…）。
   - 长条连续面（墙体、屋面、月台、雨棚、饰带、前场、标线）由规则尺寸整体生成（避免逐米实例造成 z-fight 和接缝；贴图/标线连续），门、门封、雨棚跨、灯、防撞柱、护角、冷机、托盘、高杆灯、导视牌、冷库门等重复件全部走套件实例。
4. **`build_logistics.py`**：`--mode kit|build|all`、`--render none|look|final`、`--views hero,overview`、`--only`、`--res`、`--samples`、`--tag`；预览环境函数 `make_preview_mats / add_ground_and_hills / setup_dusk / add_warm_points / apply_preview`；`render_hero` 单独搭一栋；`render_overview` 在同一场景里拼 `ColdChainWarehouse(−36,0) + YunlingDepot(35,4) + Containers(2,30) + GantryCrane(20,44)`（仅预览，不重复导出）。
5. **`verify_glb.py`**（无 Blender）：GLB 二进制 → 根节点/节点/网格/tris/world bounds/材质绑定/内嵌图尺寸/有无相机灯光动画 → `glb_report.json`。

---

## 2. 拼装规则要点

### 2.1 ColdChainWarehouse（52×26×12.8 m，檐 10.6）
- **壳体**：前/后/左/右 4 面墙（`M_ColdPanel`，UV 2.1 m/帖）+ 山墙三角 + 双坡金属屋面（脊 12.8，坡向檐口 10.6−0.05，出檐 0.65 m）；屋面立缝肋 44 道（沿坡 `basis` 斜梁盒）+ 脊盖 + 两道 Φ230 天沟；混凝土勒脚 0.92 m 环绕；四角深蓝壁柱。
- **饰带规则**：正面深蓝腰线带 z **7.35…10.38**（宽 3.03 m，凸出 0.16 m）+ 橙色细线 z=7.30 + 顶部白压条 10.46；四面（两侧/背面）深蓝带 z 8.70…10.05 + 橙线 8.62 + 白压条 10.48；正面高带与侧面低带在转角处由深蓝壁柱过渡（设计如此，不是错位）。主招牌 21.6×2.7 m 居中嵌在正面高带（z=8.86）。
- **靠台节奏**：6 个靠台位中心 x=−18.0+7.2k；每个位：卷帘门（3.2×3.9，底 z=1.20，`RollerDoor_i`）+ 门封（3.45×4.1，`DockSeal_i`）+ 檐口编号牌（`DockNumber_i`，0.64 m，atlas UV i/6…(i+1)/6）+ 2 个橡胶护角（x=bay±1.35，y=−16.4，z=0.84）+ 2 条棚下月台灯 + 2 条棚内嵌灯带。雨棚每跨 7.2×4.6 m（`DockCanopy_i`，底 5.50，前挑至 y=−17.6），每跨自带 1 根左端钢柱（x=bay−3.38，y=−17.12），再在末端 x=21.42 加 1 根 `LOG_SteelColumn`（H=5.52 缩放），共 7 根柱落于靠台位之间；6 跨连续 → x −21.6…+21.6。
- **月台/前场**：月台混凝土整体（x ±23.8，y −16.4…−13.0，z 0…1.20，压顶 + 悬挑 0.05）+ 前缘/顶面黄黑警示条 + 6 条黄色靠台引导线（x=bay±1.86，长 8.4 m）+ 尾挡线（y=−24.9）+ 车行道边线（y=−23.3）+ 前场沥青（x ±30，y −28…−13，顶 0.06）+ 东端员工门+4 级钢踏步+扶手 + 2 根 9 m 高杆灯（±28.6，−26.4）。托盘堆（`LOG_PalletStack` ×3）置于月台两端，不占靠台点。
- **屋顶**：在坡面上按 `z_roof(y)=12.8−1.8·|y|/13` 坐落 5 台 `LOG_Condenser`（前坡 x=−17/−6.5/4，y=−3.8；后坡 x=−11.5/8.5，y=3.9；各配 3.5×2.1 钢托架）+ 2 条天窗带（x=±21.5，y=−7.6，`M_GlassWarm2`）+ 4 个通风帽（x/y=20/−4.5、20/4.5、−21/4、13/−6.5）+ 检修舱口 + 5 根屋面安全立杆 + 2 个红色航标。
- **其它立面**：西墙冷库门（`LOG_ColdRoomDoor`，绕 Z −90° 朝 −X，底 z=0.30，位于 y=5.2）+ 混凝土坡台 + 深蓝小雨篷 + 暖灯；5 个百叶（西 1、东 2、北 2）；6 根落水管；6 个墙洗灯；东端员工门 + 门头雨篷。

### 2.2 YunlingDepot（38×22×10.2 m，女儿墙 11.05）
- **壳体**：白 ACM 板 4 面墙（`M_WhitePanel`，UV 3 m/帖）+ 平屋面（10.2）+ 四面女儿墙（z 10.33…10.95，深蓝压顶 10.95…11.05）+ 混凝土勒脚 0.8 + 四角白壁柱/深蓝柱头。
- **饰带**：四面深蓝带 8.55…10.15 + 橙线 8.46…8.59；正面招牌带底板 16.3×3.5（x 中心 −2.6，z 6.80…10.30，y=−11.20）+ 橙线底边 + 镀锌压顶；主招牌 15.6×3.4 m 在 (x=−2.6, y=−11.42, z=8.57)。
- **玻璃门厅（左）**：x −17.4…−5.8，z 0.20…7.00，6 开间（宽 1.933 m）：底层 6 片暖光玻璃（入口两跨 x≈−12.6/−11.6 为双开门，带不锈钢拉手/门框/顶亮条）；上层 6 片（0/2/4 跨暖光、1/3/5 跨反射蓝）；7 根竖梃 + 5 道横梃/窗台/过梁；2 根白色门廊柱（x=−17.66 / −5.54）；入口 2 级混凝土踏步 6.4/5.6 m + 入口雨篷 7.6×4.4 m（底 3.72，深蓝+橙边+6.8 m 暖白灯带+2 根钢柱、y=−15.05）。
- **办公带窗/员工门**：3 樘横窗（x=−3.4/0/3.4，z 中心 2.02，2.55×1.58，带竖/横分格，中窗反射蓝、两侧暖光）；员工门 x=5.02（1.24×2.48，橙框深蓝门 + 小窗暖光 + 小雨篷）+ 横向分缝线（z=3.55）+ 橙色细线（z=7.02）。
- **右侧卸货区**：月台 x 6.4…18.95、y −14.4…−11、z 0…1.20（混凝土 + 黄黑前缘 + 3 组护角 + 4 根防撞柱 y=−14.80）；3 位 x=9.2/12.8/16.4：`RollerDoorBlue`（3.2×3.8，底 1.20）+ `DockSeal`（3.45×4.0）+ 编号牌 01–03 + `DockLight`；雨棚 x 6.0…19.3、y −15.18…−11.0，底 z=6.22（保温板底 + 蓝灰金属屋面 + 深蓝檐口 13.42×0.68 + 橙端条 + 3 根钢柱 x=6.62/12.80/19.12、y=−14.92 + 橙色护套 + 斜撑）+ **檐口招牌 11.2×0.93 m**（中心 12.68, −15.37, 6.12，朝 −Y）+ 3 条暖白灯带；月台左端 4 级钢踏步（x 6.40→5.02，宽 1.8 m，y=−13.1）+ 双扶手；托盘 2 组。
- **前场/景观**：沥青前场 x −26…24、y −24…−11（顶 0.06）+ 混凝土靠台硬化带（x 6.1…19.25，y −19.8…−14.4）+ 入口步道 4.8 m + 混凝土入口平台 8.0×1.6 + 3 条橙色入口导向线；花池 2 组（2.5×0.86×0.56，x=−16.4/−7.2，y=−15.6；3 球灌木 + 1 小树）；导视立牌 `LOG_Sign_Totem`（2.0×5.0，x=−22.4，y=−17.4，朝 −Y 偏 0.10 rad）；3 根 9 m 高杆灯（−24.2/−22.6、−1.5/−23.0、21.8/−22.4）；3 条黄色靠台引导线（x=bay±1.90，y −22.2…−16.2）+ 尾挡线 + 车道边线 + 3 条入口导向橙线 + 东墙 Logo + 5 个百叶 + 5 根落水管 + 4 个墙洗灯。
- **屋顶**：3 台 HVAC（`LOG_Condenser`×0.72 缩放，x=−12.5/−1/10.5，y≈4.6）+ 10 块光伏板（x 4.4…10.4，2 排，倾角 24°，钢支架）+ 检修舱口（x=−15.6，y=−5.0）+ 3 个通风帽 + 2 个红色航标（正面女儿墙两端）。后墙 2 扇检修门 + 雨篷 + 壁灯；东墙 Logo（2.1 m）；北墙百叶。

### 2.3 GantryCrane（19.2 m 轨距 × 8.4 m 轮距，高 25.63 m）
- 4 条 0.82 m 方箱腿（x=±9.6，y=±4.2，底台车/车轮）→ 两根主梁（长 23.8 m，z 21.6…24.2）→ 端门梁；侧面/端面上下两层 X 撑（Φ200 圆管）+ 中部水平系梁；小车横梁（y 向）+ 小车架 + 卷筒/电机箱 + 红色航标；4 根 Φ70 钢丝绳 → 橙色吊具梁（6.3×2.55）+ 吊具上架 → 吊运一只 40 ft 深蓝 SHANHAI 集装箱（与 `LOG_Container` 同一生成函数，局部旋转 0，底部 z≈10.9）；悬挂操作舱（x≈3.1，y=−2.7，z≈19.6；蓝玻璃 3 面 + 暖顶灯）；左前腿爬梯护笼；4 角泛光灯（暖光）；主梁两侧 `LOG_Sign_Gantry`（7.0×1.75 m，朝 −Y / +Y）。
- 全部由 `box/cyl` 规则构件组成（3,304 tris）；视觉重心为橙色塔架轮廓与吊运关系。

### 2.4 Containers（14×40 ft HC，3 排，2 层）
- 单箱 `geo_container`：箱体实色 + 两个长边涂装面（`text_quad` 0–1 UV，朝 ∓Y）+ 4 角柱 + 上下横梁 + 6 道顶肋 + 两端门（门板/4 根锁杆/把手/铰链）。14 只按 3 排（y=−3/0/3）× 6 列（x 中心 −12.8…13.1）错位摆放，其中 6 只叠在 2 层（z=2.61）；4 套涂装循环，轻微 yaw 偏移（±0.02–0.03 rad）避免机械排布。

---

## 3. 校验结果（`glb_report.json`）

- **文件 34**：组装 4（ColdChainWarehouse / YunlingDepot / GantryCrane / Containers）+ 套件 30。
- **大小**：总 **10,477,328 B ≈ 10.0 MB**；组装 **8,890,332 B ≈ 8.47 MB**（ColdChain 3,693,372 B=3.52 MB；Yunling 3,351,132 B=3.20 MB；Gantry 1,040,708 B=0.99 MB；Containers 805,120 B=0.77 MB）；套件 **1,586,996 B ≈ 1.51 MB**。单文件最大 3.52 MB ≪ 25 MB；物流 + 桥梁合计 ≈ 25.2 MB ≤ 45 MB ✅。
- **三角面**：ColdChainWarehouse 20,268；YunlingDepot 14,618；GantryCrane 3,304；Containers 8,400（组装合计 46,590）；套件 5,342（合计 51,932）。
- **包围盒（glTF Y-up：dim = [X 宽, Y 高, Z 深]）**：
  - ColdChainWarehouse：dim [60.38, 14.607, 41.935]；min [−30.19, −0.30, −13.745]，max [30.19, 14.307, 28.19]（glTF Z 正向 = 前场/月台方向；根原点仍在建筑中心）。
  - YunlingDepot：dim [50.42, 12.34, 38.195]；min [−26.21, −0.30, −11.975]，max [24.21, 12.04, 26.22]。
  - GantryCrane：dim [30.0, 25.625, 10.025]；min [−15.0, 0.0, −5.0]，max [15.0, 25.625, 5.025]。
  - Containers：dim [38.37, 5.2, 8.767]；min [−19.035, 0.02, −4.352]，max [19.335, 5.22, 4.414]。
- **结构检查**：全部单一根节点且名称 = 文件名；无相机、无灯光、无动画/蒙皮；图片全内嵌；`issues = {}`；104 个内嵌贴图引用（PBR 1024²/512²；招牌 1536–3072 长边；唯一 3072 宽为 `sign_cold_main`；套件 512 px）；材质均为 PBR。

---

## 4. 预览迭代记录（自检 → 改 → 再看）

**R1（960×540 / 12 spp）：`_wip/look_coldchain_r1.png`、`look_yunling_r1.png`、`look_overview_r1.png`**
- 首次看到的问题：
  1. **光太平、不够“黄昏海港”**：初版天光 0.62、太阳 4.2/暖度不足、曝光 0.58，冷链仓像阴天白天，玻璃/灯带不跳，远山发灰；灯杆头是白点无光斑；画面情绪不够。
  2. **云岭机位太高**：机位 z=9.2 俯视，把 3 跨雨棚顶当主体，**檐口招牌「卸货区 DOCK 01–03」几乎完全被屋面挡住**（计算：檐口牌顶只比屋脊高 10 cm，从 9.2 m 高看被棚顶遮掉）；门厅/雨棚关系也读不清。
  3. 冷链侧机位略近，左山墙徽标几乎贴边；主招牌占比偏小。
  4. 摄像机看到的 6 跨雨棚顶是一大片亮灰板，在平光下压过主体立面。
- **修正**：
  - 光照：`setup_dusk` 改为 world 0.40、太阳能量 5.4、颜色 (1.0,0.565,0.30)、仰角约 12°；冷色天光补光降至 7,500 W；新增预览用 9 m 灯头暖色点光（冷链 4 盏 2,300 W、云岭 5 盏 2,100 W、全景 6 盏 2,600 W）→ 地面/月台光斑与立面暖边；曝光 0.56–0.60；保留 `AgX - Medium High Contrast` + Glare 阈值 2.0。
  - 云岭机位：从 (29.5, −37.5, 9.2) 降到 **(30.0, −38.5, 7.0)**，target 调 (1.5, −5.0, 4.35)，lens 29 → 檐口招牌、雨棚底、三扇卷帘门、门厅暖光、主招牌均可见。
  - 冷链机位：改为 (−34.5, −47.0, 12.2)，target (−2.0, −6.5, 5.7)，lens 28.5 → 完整建筑+两侧屋檐+主招牌更醒目，西墙徽标入画。
  - 全景：相机 (−3.0, −88, 29)、target (0,4,8.5)、lens 25；重新布局建筑/堆场/吊车（冷链 −36,0；云岭 35,4；集装箱 2,30；龙门吊 20,44）→ 中间 17 m 缺口正好框出堆场与吊车；山丘加高加厚成剪影、树后移；加 6 盏灯头点光。
- **R2（960×540 / 12 spp）：`_wip/look_*_r2.png`** —— 暖橙侧光、灯头光斑、蓝调天光、招牌/玻璃可读；云岭檐口招牌与玻璃门厅关系清晰；全景两栋+箱场+吊车+远山成立。**采用 R2 设置出 1600×900 / 48 spp 终稿**。

**终稿检查（read_image，1600×900）**
- `cold_chain.png`：主招牌「山海物流 海港冷链仓 −18°C」、东/西山墙徽标/招牌、6 门 6 封、编号牌、雨棚与 7 根柱、护角/防撞柱/黄线、托盘、冷库门、屋顶 5 冷机/天窗/通风帽、前场高杆灯、远山暮色 —— 全部可辨；文字正向。
- `yunling_depot.png`：主招牌「云岭配送中心 YUNLING DISTRIBUTION」、檐口「卸货区 DOCK 01–03」、3 扇蓝卷帘门/门封/月台/护角/防撞柱、玻璃门厅暖光与入口雨篷、东墙 Logo、导视牌、花池、屋顶太阳能/HVAC、高杆灯 —— 清晰；文字正向。
- `logistics_overview.png`：冷链仓（左）+ 云岭配送中心（右）+ 中间 4 色集装箱堆场 + 后方橙色龙门吊吊运 40 ft 箱 + 远山海港暮色；两栋招牌在 1600 px 下可读；树木/山体为剪影级别（仅作氛围）。

**中途发现并修复的几何问题（代码审查 + 首轮渲染后）**
1. `geo_roller_door` / `geo_dock_canopy` 等多处丢/多括号与未定义变量（`pi`、`M_TealSolid`）→ 语法/首次运行逐项修复；所有套件与 4 个组装成功导出后才有预览。
2. **云岭月台左端踏步方向反了**：初版 `x=5.06+0.34k` 且 zt 递减，导致最高一级（0.9）在最外侧、最低一级（0）贴着月台（1.2）→ 形成 1.2 m 断崖。改为 `x=6.40−0.17−0.34k`（高→低远离月台），扶手重做为平台端高（2.10）、落地端低（0.98）+ 中横杆；冷链东端扶手同步改为平台端高、前场端低 + 下横杆。**修后重新导出 YunlingDepot 并重渲染 `yunling_depot.png`**（tris 14,506→14,618）。
3. **冷链主招牌 3072 px 宽**：为 21.6 m 宽招牌在 1600 px 渲染下文字清晰保留 3072×384（1.18 MP，0.4 MB），其余贴图 ≤2048 长边；在 MANIFEST 如实说明（如项目要求严格 ≤2048 可缩图后重导出 `ColdChainWarehouse` / `LOG_Sign_ColdMain`）。
4. 云岭预览的檐口招牌被棚顶遮挡（R1 问题）→ 通过降低机位解决（见上）；模型本身站地面平视时招牌可见。
5. 导视牌/招牌在低分辨率下过小：主招牌文字按物理 1.0–1.2 m 字高设计并加大画布，确保 1600 px 视角可读；小字（如「COLD STORAGE · 冷链仓储」）为装饰性细节。

---

## 5. 已知限制与未做项
- **无 LOD / 碰撞 / 光照 UV / 动画**：门、卷帘门、雨棚、集装箱均为静态网格（节点可独立移动/隐藏）；如需开门/卸货动画请以节点为单元绑定。
- **云岭三角面 14,618** 略低于 15k 建议下限（轻量白模+清晰招牌取向），屋顶设备/百叶等已齐；可在 UE 用备用套件（护栏/月台模块/面板）增补。冷链仓 20,268、龙门吊 3,304、集装箱 8,400。
- **长条壳体为规则生成的大面（非逐块墙板实例）**：保证贴图/分缝/标线连续与文件小；`LOG_CorrugatedPanel / LOG_WhitePanel / LOG_RoofPanel / LOG_BlueBand / LOG_OrangeBand / LOG_GlassCurtain / LOG_DockPlatform / LOG_BoxGirder / LOG_RoofPurlin / LOG_GuardRail` 作为“可替换/可扩展”的规范套件提供，但示例未逐块实例化。
- **雨棚/门厅的暖色光斑** 来自预览用点光源；GLB 只有自发光材质（LED 灯带/灯头/玻璃/航标）。UE 中请用 Lumen/点光源补足灯头光池。
- **集装箱涂装文字** 随波纹亮度降低对比（写实做法）；远看偏图形化。龙门吊为轮廓级程序化资产，非精密工业细节。
- **招牌 3072 px** 见上；`verify_glb.py` 图片硬上限设为 3072，其他均 ≤2048。
- **前场在 GLB 内**：若关卡自带道路，请按节点隐藏前场/标线（见 MANIFEST 第 7 节第 3 条）。
- 预览中的地面、海面、远山、树、天空、灯头点光非交付内容；远山/树是低模剪影占位。

---

## 6. 复现与文件索引

| 文件 | 作用 |
|---|---|
| `tools/blender/logistics/make_textures.py` | CC0 贴图处理 + 程序化白板/警示条/编号图集 + 全部招牌/徽标/集装箱涂装；输出 `textures/`、`textures_kit/`、`texture_sources.json` |
| `tools/blender/logistics/meshkit.py` | 几何累加器 + 图元 + 材质/实例/GLB 导出（与 bridges 同一内核，自包含副本） |
| `tools/blender/logistics/logistics_kit.py` | 30 个 `LOG_*` 部件生成器 + ColdChain/Yunling/Gantry/Containers 拼装 + 材质表 + `KIT_NOTES` |
| `tools/blender/logistics/logistics_preview.py` | 预览材质工厂、HDRI 世界、太阳、相机、渲染设置、Glare、分配置参数（pbr_mat/add_sun/setup_render…） |
| `tools/blender/logistics/build_logistics.py` | 总控脚本：kit/build、hero/overview 预览、黄昏环境（地面/远山/树/灯头点光）、`build_stats.json`、`kit_index.json` |
| `tools/blender/logistics/verify_glb.py` | 独立 GLB 审计 → `glb_report.json`（汇总/逐文件） |
| `tools/blender/logistics/texture_sources.json` | 每张贴图的来源、许可、处理说明 |
| `tools/blender/logistics/glb_report.json` | 34 个 GLB 的节点/包围盒/面数/材质/贴图尺寸/问题清单（`issues {}`） |
| `tools/blender/logistics/kit_index.json` | 30 个套件的轴心/尺寸/面数/材质/GLB 字节 |
| `tools/blender/logistics/build_stats.json` | 4 个组装件的 meta（尺寸、靠台点、净空、拼装参数）、GLB 字节、渲染记录、构建耗时 |
| `tools/blender/logistics/_wip/` | 过程图（look r1/r2）与临时脚本（非交付） |
| `public/models/logistics/` | `ColdChainWarehouse.glb`、`YunlingDepot.glb`、`GantryCrane.glb`、`Containers.glb`、`kit/LOG_*.glb`（30）、`previews/*.png`（3）、`MANIFEST.md` |

**复现命令**：
```powershell
$py = '<带 Pillow+numpy 的 python>'; $blender = 'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe'
& $py tools\blender\logistics\make_textures.py
& $blender --background --factory-startup --python tools\blender\logistics\build_logistics.py -- --mode all --render none
& $blender --background --factory-startup --python tools\blender\logistics\build_logistics.py -- --mode build --render final --views hero,overview --only coldchain,yunling,gantry,containers --res 1600x900 --samples 48
& $py tools\blender\logistics\verify_glb.py
# 快速看光：--render look --res 960x540 --samples 12 --tag rN（输出 tools/blender/logistics/_wip/look_*.png）
```
耗时观察：套件导出 ~15 s；4 个组装构建+导出 ~6 s；终稿渲染在 4 核 CPU 单跑时每张约 1.2–2.6 min（本次 hero 与 overview 与桥梁篇并行，分别约 133/158/115 s）；look 每张 10–27 s。

---

## 7. 验收对照（任务要求 → 交付）

- [x] `kit/LOG_*.glb` 30 件：门式刚架（`LOG_SteelColumn`、`LOG_BoxGirder`、`LOG_RoofPurlin`）、波纹金属墙板（`LOG_CorrugatedPanel`）、屋面板/彩钢瓦（`LOG_RoofPanel`）、月台/卸货平台（`LOG_DockPlatform`）、雨棚（`LOG_DockCanopy`）、卷帘门（`LOG_RollerDoor`）、门封（`LOG_DockSeal`）、高杆灯/月台灯（`LOG_LightPole`/`LOG_DockLight`）、护栏（`LOG_GuardRail`）、防撞柱/护角（`LOG_Bollard`/`LOG_DockBumper`）、招牌/字牌 6 类、玻璃幕墙（`LOG_GlassCurtain`）、白墙板（`LOG_WhitePanel`）、蓝/橙饰带（`LOG_BlueBand`/`LOG_OrangeBand`）、Logo（`LOG_Logo`）、冷库门（`LOG_ColdRoomDoor`）、集装箱（`LOG_Container`）、托盘货箱（`LOG_PalletStack`）、冷机（`LOG_Condenser`）、百叶（`LOG_Louver`）。
- [x] `ColdChainWarehouse.glb`：52×26 m、檐 10.6/脊 12.8 m（含冷机 14.31 m）；冷白/灰波纹外墙 + 深蓝/橙饰带；主招牌「山海物流 SHANHAI LOGISTICS · 海港冷链仓」+「−18°C」；东山墙招牌；6 个装卸月台/雨棚/卷帘门/门封/编号/防撞；屋顶 5 冷机/天窗/通风帽；月台 1.20 m；6 个靠台点（x=−18/−10.8/−3.6/3.6/10.8/18，y=−20.0）；货车尾贴 y=−16.4。
- [x] `YunlingDepot.glb`：38×22 m、屋面 10.2/女儿墙 11.05 m；白/浅灰现代物流楼 + 双层通高玻璃门厅（暖光、入口雨篷）+ 深蓝/橙饰带；招牌「云岭配送中心 YUNLING DISTRIBUTION」+ 落地导视牌；**右侧** 3 个靠台位（x=9.2/12.8/16.4，y=−17.4；月台 x 6.4…18.95，顶 1.20 m）+ 雨棚（檐口「卸货区 DOCK 01–03」）+ 3 卷帘门/门封 + 3 根高杆灯 + 花池；货车尾贴 y=−14.4。
- [x] 可选 `GantryCrane.glb`（19.2 m 轨距、25.63 m 高、吊 40 ft 箱、操作舱/爬梯/泛光/招牌）；`Containers.glb`（14 只 40 ft、4 涂装、2 层堆高、锁杆/门/角柱完整）。
- [x] 尺度：月台 1.20 m；卷帘门 3.2×3.9（冷链）/3.2×3.8（云岭）；雨棚下净高 4.30 m（冷链，月台面起）/5.02 m（云岭）；招牌文字清晰不镜像（逐张渲染核对）；靠台间距 7.2 m / 3.6 m 并在 MANIFEST 明示。
- [x] 预览：`logistics_overview.png`、`cold_chain.png`、`yunling_depot.png`（1600×900，48 spp，OIDN，黄昏）；read_image 自检 2 轮（r1→r2）；预览环境不入 GLB。
- [x] 预算：两栋 20.2k/14.6k tris；总 GLB ≈10.0 MB（含套件），桥梁+物流 ≈25.2 MB ≤45 MB；单文件 ≤3.52 MB；PBR 1K base/normal + 512 ORM；招牌压缩 JPEG。
- [x] 校验：`verify_glb.py` 审计 34 个 GLB（根/节点/包围盒/面数/内嵌贴图/材质/无相机灯动画）→ `issues {}`。
- [x] 文档：`public/models/logistics/MANIFEST.md` + `tools/blender/logistics/REPORT.md` + `texture_sources.json` + `glb_report.json` + `kit_index.json` + `build_stats.json`。
- [x] 写入范围仅限 `public/models/logistics/`、`tools/blender/logistics/`（及同任务的 bridges 两目录）；未改 `src/**`、`unreal/**`、`README`、其它 agent 目录。
