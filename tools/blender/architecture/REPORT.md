# 江南水乡建筑与码头 PCG 套件 — 制作报告（REPORT）

> 任务：task-7 ｜ 执行：`architecture-kit`（子代理）｜ 工作目录：`C:\code\driver` ｜ 日期：2026-12-20
> 交付范围：`public/models/architecture/**`、`tools/blender/architecture/**`；未修改 `src/**`、`unreal/**`、`public/models/{truck,ship,vegetation}`、`tools/blender/ship-exterior`（仅只读参考），未启动/关闭任何服务器。

## 1. 成果摘要

- **60 个可复用套件 GLB（`ARCH_*`）**：49.6k tris / 12.01 MB（独立审计）。覆盖墙体/石作 7、木构 14、门窗小木作 11、屋顶 11、灯笼/招牌/旗 11、石作/码头/点缀 16（详见 MANIFEST §2 分类表）。
- **7 个规则拼装示例 GLB**：`House_A`（单层临水 49.6k tris）、`House_B`（二层临水 68.7k）、`House_C`（商住廊棚 76.1k）、`House_D`（马头墙大宅 79.1k）、`TeaHouse`（枕河茶肆 74.5k）、`Pagoda`（六层宝塔 107.4k）、`DockGate`（码头门楼 52.7k）；合计 508.1k tris / 37.73 MB。
- **4 张 1600×900 Cycles CPU 预览**（56 spp + OIDN）：`kit_overview`、`street_from_canal`、`roof_detail`、`houses_lineup`。
- **文档**：`public/models/architecture/MANIFEST.md`（含轴心/尺寸/面数/材质/拼装规则/来源许可）与本 REPORT；`build_stats.json`、`glb_report.json`、`sources.json`、`preview_labels.json` 作为可复核数据。
- **核心闭环**：`make_textures.py` → `build_architecture.py --only kit,examples` → `--only previews` → `label_overlays.py` → `verify_glb.py` → `write_docs.py`，全部可脚本复现。

## 2. 技术路线：从「套件 → 拼装 → 预览」

### 2.1 纯几何核心 `arch_core.py`

- `MB`（Mesh Builder）：glTF 空间（+Y up，+Z front）存 verts/faces/UV/材质/平滑标记；`add(other, M)` 支持任意 4×4 变换并在**镜像（det<0）时自动翻转绕序与 UV 顺序** —— 这就是「八个翘角」由 1 个部件镜像出 4 个角的关键。`realize()` 转 Blender Z-up 时做 `(x,-z,y)` 并翻面/翻 UV，导出 `export_yup=True` 原样回到 Y-up。
- 图元：带倒角梁 `add_beam`（8 边截面、UV 沿长向 0→1 顺木纹）、锥形圆柱/车削 `add_lathe`、椭球、环、圆盘（瓦当浮雕 UV 投影）、沿路径椭圆扫掠 `sweep_path`（翘角瓦翎、卷吻、箍、穗、竹拱）。
- **`roof_patch`**（屋顶的灵魂）：输入宽 `width` / 上宽 `top_width`（梯形收分，专供宝塔/歇山）/ 坡长 / 坡度 / `detail`；沿坡生成：① 深色瓦底；② 板瓦槽（弧形截面、逐片叠压，上缘下沉 1.8 cm 形成真实阶差）；③ 筒瓦垄（位于每道板瓦缝，逐片搭接半圆筒，下缘半径 ×1.035、上缘 ×0.965，产生瓦垄节奏与阴影）；④ 檐口：每垄一个**浮雕瓦当圆盘 + 短筒箍**，每槽一个**垂尖滴水**（椭圆扫掠垂叶）；⑤ 可选椽尾（与垄对齐）、封檐板、铜椽头。`detail=1/2/3` 控制弧段数和每片瓦长度 — 示例大面积用 2/3、套件与重点屋面用 1，平衡 80k/120k 预算。**放置**：全部瓦片在局部基准系（x 沿檐口、y 法向起伏、z 沿坡向上）内建成 `roof_patch_local`，结尾 `_dst.add(local, M)` 一次性放到坡面 —— 反射基（背面坡、八角塔各面）自动翻绕序与 UV；`M=None`（套件 `Roof_Walung`/`TileBed`/`EaveEnd`）时局部即世界。**修复前该函数漏乘 `M`，详见 §4.5。**
- **`eave_corner_up`**（翘角）：局部原点=檐角瓦底，朝 +X/+Z 扇出。5 片逐片变窄、上翘的**卷瓦翎**（各自沿椭圆弧上扬，外缘更低），中心一条更大的**天鹅颈角脊**（指数上扬收分 0.86×0.86×0.86 m，末端铜珠 + 小卷须），底部车削圆座盖住屋面交接。`lite=True` 版给宝塔 48 个实例（2 翎 + 低段数）。
- **`roof_ridge_line`**：叠瓦正脊/垂脊/戗脊通用 — 底座梁 + 束腰层 + 间隔铜钉 + 逐段搭接半圆筒脊瓦 + 端头瓦当；可沿任意 3D 线段摆放（用于宝塔戗脊、廊棚侧脊）。
- **`eave_corner_up` + `roof_ridge_line` + `gable_roof`** 合成完整双坡顶：两坡、四角翘角、四条垂脊、正脊 + 吻兽/卷尾、博风板、山墙三角填充（沿屋面下皮折线，避免缝隙）、檐下椽。

### 2.2 部件层 `arch_parts.py` / `arch_props.py` / `arch_kit.py`

- 60 个 builder 每个返回独立局部坐标的 MB（原点/朝向按 MANIFEST 约定），`arch_kit.KIT` 统一注册（key、中文名、类别、说明、轴心、拼装备注、builder）；`build_architecture.build_kit()` 逐件实例化 → `export_glb` → 写 `build_stats.json`。套件使用 512 贴图集（体积 12 MB）。
- **参数化花格**：`pattern_ice` 用 jitter 点集做 Voronoi 半平面裁剪得到冰裂纹多边形边；`pattern_hui` 3×3 回字套方；`pattern_haitang` 3×3 重叠八边海棠环+菱形节点+格线；`pattern_wan` 3×3 卍字。所有棂条为真实几何木条（bar2d 4 面棱柱，无端盖，8 tris/条）压在纸质背板上。
- **门窗**：`Door_Frame`（门柱+门楣雕花+门罩+石门槛）、`Door_Board`（对开板门：竖板贴图+抹头+铁门钉+铜环）、`Door_Lattice`（对开格子门：4×6 棂格+腰板+铜环，`glow` 可换暖光纸）、`Window_Frame`（抱框/窗楣/窗台/雕花裙板/铜饰）、`Window_Shutter`（38° 斜百叶 + 铜铰链 + 拉环）、`Window_Glow`（1.30×1.26 自发光纸插片）。
- **粉墙**：`wall_plaster_mb` = 板体+四周起线+全幅贴图正面；`wall_face` 取 UV 0..1。贴图 `plaster_base` 由 `white_plaster_02`（底色）与 `worn_mossy_plasterwall`（斑驳/水渍高频）混合提亮，再叠加程序化**竖向雨痕**（顶部 30 条随机宽窄、向下衰减）、**板脚苔斑**、**起皮剥落**（露出灰泥+暗边）、**水平水线**与底部潮湿渐暗 — 每块板因 UV 全幅而各自带「从顶落到脚」的雨痕；奇数板左右翻转做变体。
- **马头墙**：三级叠落墙身（粉墙全幅+石线脚）+ 每级 `_coping_roof` 小双坡瓦帽（叠瓦、筒脊、两端上翘「马头」+ 铜珠）。半幅不对称（低端 −X/高端 +X）→ 两片镜像对拼得到 6 级对称大宅山墙。
- **灯笼**：车削绢面（贴图：提花织纹 × 竖向烛光渐变 × 金箍 × 竖肋暗纹）+ 8 根铜肋 + 车削鎏金上下盖 + 铜珠 + 7 股红穗；自发光 2.6（KHR_materials_emissive_strength）。`lite` 版用于示例重复实例。
- **匾额/旗**：`make_textures.py` 用 `simkai.ttf` 逐字居中排布，做「刻入」阴影 + 金属渐变 + 高光 + 噪声 + 黑漆底 + 双线金边 + 朱印（`枫桥/柳浪/枕河/通济`）+ 四角铜花；旗面用 `cotton_jersey` 织纹底 + 楷书大字 + 竖排小字 + 双线边，燕尾形由旗面几何裁出。都是原创图文内容。
- **石狮**：以椭球组合（后胯/躯干/胸/头/卷鬃 11 球+顶鬃 5 球/耳/眉/眼窝/吻/鼻/下颌/獠牙/前腿/爪/后爪/尾卷）+ 铜铃；须弥座 + 凹带。近看是风格化石狮、远看剪影清晰。
- **乌篷船**：10 站船壳放样（U 形截面、舷弧/龙骨曲线），内壳/甲板/座板/舷缘梁；黑篷半圆拱（10×5 网格 + 双面）+ 5 道竹拱肋 + 2 纵向竹条 + 卷帘；艄橹、舵柄、船头小灯、系缆环。

### 2.3 规则拼装 `assemble_house.py`

- 所有子建筑先在自己局部坐标（底面中心、正面 +Z）`face_matrix(face, W, D, a, y, out)` 定位墙板/门窗/匾/灯，再整块 `MB.add(..., T(cx,0,cz) @ RY(180))` 放进总装 — 南岸的镜像屋就是把同一栋 MB 整体转 180°。
- 4 个民居 archetype 均为参数化函数：`build_house(style, **params)`（`STYLE_DEFAULTS` 给出默认 `W/D/Hp/Hs/pitch`；可覆写做批量变化）。`House_A`、`House_B`、`House_C`、`House_D` 各有独立 builder（`build_house_a` … ），`TeaHouse`/`Pagoda`/`DockGate` 同理；`build_example(key)` 统一入口。
- 7 个示例的骨架都走同一套系统：`add_plinth` → `add_panels`（墙板）→ `add_gable_fill`（山尖）→ `add_corner_posts`/`add_belt` → `add_door`/`add_window`/`add_plaque`/`add_lantern`/`add_meirenkao_run`/`add_arcade` → `gable_roof` → 台阶/挑台/栏杆/道具。宝塔则是循环「八角鼓身 → 八面披檐 → 8 翘角 → 8 戗脊 → 收分下一层」。
- **每个示例的三角面与体积**（GLB 审计）：

| 示例 | 三角面 | 目标 | 结果 | 体积 | 节点（Masonry/Roof/Timber/Joinery/Props 面数） |
| --- | ---: | --- | --- | ---: | --- |
| House_A | 49637 | 25k–80k | ✓ | 4.30 MB | Joinery 9.3k · Masonry 1.2k · Props 3.1k · Roof 20.5k · Timber 15.5k |
| House_B | 68698 | 25k–80k | ✓ | 5.32 MB | Joinery 15.9k · Masonry 1.7k · Props 3.1k · Roof 21.8k · Timber 26.2k |
| House_C | 76134 | 25k–80k | ✓ | 5.81 MB | Joinery 19.6k · Masonry 2.4k · Props 3.1k · Roof 27.4k · Timber 23.7k |
| House_D | 79058 | 25k–80k | ✓ | 5.61 MB | Joinery 15.6k · Masonry 1.7k · Props 9.9k · Roof 34.0k · Timber 17.9k |
| TeaHouse | 74476 | 25k–80k | ✓ | 5.72 MB | Joinery 18.4k · Masonry 2.1k · Props 3.1k · Roof 25.8k · Timber 25.2k |
| Pagoda | 107443 | ≤120k | ✓ | 7.34 MB | Joinery 20.7k · Masonry 7.0k · Props 7.6k · Roof 43.2k · Timber 29.0k |
| DockGate | 52675 | — | ✓ | 3.63 MB | Joinery 13.1k · Masonry 1.6k · Props 10.2k · Roof 20.4k · Timber 7.4k |

> 注：面数为**导出 GLB 实际三角面**（`glb_report.json`）；`build_stats.json` 的 `tris` 是导出前 MB 计数（因 `remove_doubles` 焊接后部分退化面被剔除而略高，例如 House_A 49,797→49637）。

### 2.4 预览 `preview_scene.py` + `label_overlays.py`

- 世界：Poly Haven `canal_afternoon_kloofendal_48d_partly_cloudy_puresky_4k.hdr`（仅预览）；`Light Path → Is Camera Ray` 混合两路 Background（相机射线强度 1.0 保天空细节；照明 0.45–0.50 让太阳作主光）；暖色 Sun（能量 4.2–4.6，2° 角）从「左前上」打来 + 大面暖色补光；AgX Medium High Contrast。
- `street_from_canal`：程序化水（Principled 深青绿 + Wave/Noise 复合凹凸 + Coat）、两岸土地面 + 青石铺地、2×19 段 `QuayWall` 套件实例、北岸 6 栋 + 南岸 7 栋民居实例（House_A/B/C/D、TeaHouse，均用最新（已修屋面）的 MB 缓存）、单孔石拱桥（椭圆拱 + 曲面桥面 + 栏板望柱）、六层宝塔（0.96 缩放、岛岸后方）、9 株小垂柳（只读 `vegetation/willow.glb`：scale 0.40–0.50 → 约 3.5–4.4 m，点在屋间缝隙与桥前，不遮挡立面）、3 只乌篷船（套件）。相机在运河内乌篷船视角：位置 glTF `(-19.5, 2.75, 1.55)`，看向 `(13.0, 3.15, -2.3)`，31 mm。**无远山**：测试过 5 轮程序化地形条带，在此消失点视角始终读作光滑「帐篷/雪峰」；实验后移除，让天空 + 宝塔 + 瓦顶天际线承担背景，更干净可信。
- `roof_detail`：House_A（正面 +Z、不旋转）+ 铺地；相机 `(6.55, 5.40, 10.7)` → `(2.55, 5.85, 1.85)`，41.5 mm —— 从檐口上方斜看屋面：板瓦槽/筒瓦垄的叠瓦阶差、檐口一排浮雕瓦当圆盘、垂脊/正脊与 2 只吻兽、右侧翘角瓦翎与铜珠、檐下木构；背景为 HDRI 云与远处铺地。**无垂柳/远山**（同样在实验中去掉，避免分散对瓦作的注意）。
- `houses_lineup`：按各示例实际宽度自动排布（间隔 1.9 m，DockGate 微前移、Pagoda 后退 3 m）；石铺岸街（z −80..28）+ **前景运河**（水面 y=−1.65，岸沿 30 段 `QuayWall` 驳岸石）；屋后 10 株垂柳（scale 0.94–1.08，z=−25..−29）形成绿带；相机 `(0, 10.8, 80)` → `(0, 3.9, 0)`，31.5 mm；标注位置由 `world_to_camera_view` 投影得到锚点，Pillow 在底部暗色渐变带上写字。**无远山**。
- `kit_overview`：正交相机（`ortho_scale=16`，位于 z=42、y=4.5），60 件各自旋转 `RY(−24°) @ RX(16°)` 成统一 3/4 视角 → 按旋转后包围盒自动缩放适配 158×104 px 的格子 → 逐件实例化；暖纸色背景板 + 左上大面光 + 冷补光；Pillow 在独立透明 overlay 上绘制 10×6 网格线、斑马行、类别色条、编号、中文名（过长自动缩字）、尺寸与面数、标题页眉与资料页脚，再一次 `alpha_composite`；原始渲染 900×506（快速迭代）→ 1600×900 最终。
- 只读复用 `public/models/vegetation/willow.glb`（import 后不写回、不修改其文件）；预览程序化水/地面/桥全在 `preview_scene.py` 内，不导出到任何 GLB。

## 3. 预算与独立审计（`verify_glb.py` → `glb_report.json`）

审计脚本仅用 Python 标准库重新解析每个 GLB 的 JSON/BIN chunk、合成节点矩阵、读 POSITION accessor 的 min/max、统计索引数/贴图字节/材质/节点，不依赖 Blender 的内部统计。

| 指标 | 目标 | 实测 | 结论 |
| --- | --- | --- | --- |
| 套件件数 | ≥ 20–30（做了 60） | 60 | ✓ |
| 套件总面数 | ≤ 150k | 49.6k | ✓ |
| 套件总体积 | 尽量 ≤ 30 MB（含示例） | kit 12.01 MB | 见下 |
| 示例各房屋面数 | 25k–80k | A 49.6k / B 68.7k / C 76.1k / D 79.1k / Tea 74.5k | 全部 ✓（D 79.1k 压线通过） |
| 宝塔 | ≤ 120k | 107.4k | ✓ |
| 单文件 | < 25 MB | 最大 7.34 MB（Pagoda.glb） | ✓ |
| **全部 GLB 合计** | **尽量 ≤ 30 MB** | **49.74 MB**（kit 12.01 + examples 37.73） | **未达软目标（+19.7 MB）** |
| 贴图 | 1K–2K 优先，共享材质 | 1024 源（关键底色/匾额）；套件 512；示例关键 1024+其余 512 | 见 §5 说明 |

**体积构成**（House_A 示例剖析，混合 1024/512 贴图集）：总 4.30 MB = 内嵌 JPEG 贴图 17 张约 1.74 MB + 几何（POSITION/NORMAL/TEXCOORD/索引）约 2.53 MB（≈51 B/tri）。全部 7 个示例共 37.73 MB，60 个套件 12.01 MB。**为守住 30 MB 软目标所做的取舍**：套件用 512 贴图集；示例用 `textures/glb` 混合集（底色 1024，法线/辅助 512）；`remove_doubles` 焊接 + 表面法线共享；`detail=2/3` 屋顶；花格条 4 面棱柱；小椭球/环自动降面；灯笼/宝塔檐角 `lite` 路径；`export_tangents=False`。详见 §3 表。

**进一步压缩建议（如时间允许）**：① 示例贴图全部 512（预计再省 ~5–6 MB）；② 套件改用 256（省 ~3 MB）；③ 把共享贴图改为外部 URI 由 UE 统一导入（GLB 只剩几何，总量可到 ~15 MB 以下）；④ 示例按 LOD/简化再减 30% 瓦片。本次优先保证 4 张预览与套件/示例的完整度，选择了前者。

**体积最大的套件（前 8）**：

| 文件 | 面数 | 体积 | 说明 |
| --- | ---: | ---: | --- |
| ARCH_MaTouQiang.glb | 3396 | 603 KB | 马头墙 |
| ARCH_LanternPost.glb | 2014 | 525 KB | 灯笼柱 |
| ARCH_WupengBoat.glb | 2174 | 516 KB | 乌篷小船 |
| ARCH_Awning_Frame.glb | 1152 | 407 KB | 廊棚架 |
| ARCH_StoneLion.glb | 4050 | 377 KB | 石狮 |
| ARCH_Bracket_Dougong.glb | 232 | 359 KB | 斗拱 |
| ARCH_Door_Frame.glb | 228 | 358 KB | 门框 |
| ARCH_DockSteps.glb | 296 | 353 KB | 码头踏步 |

**示例体积由大到小**： Pagoda.glb 7.34 MB、House_C.glb 5.81 MB、TeaHouse.glb 5.72 MB、House_D.glb 5.61 MB、House_B.glb 5.32 MB、House_A.glb 4.30 MB、DockGate.glb 3.63 MB

**审计结果**：全部检查通过（`checks failed: 0`，`verify_glb.py` 退出码 0）。`House_D` **79058** tris ≤80,000（余量约 1.2%，是 7 个示例中最复杂者）；其余民居 49.6k–76.1k；`Pagoda` 107.4k ≤120k；套件 49.6k ≤150k。审计同时核对 root 节点名、5 分组子节点、单文件上限、套件总量。**注意**：`kit` 60 件中 `ARCH_*` root 节点 = 文件名；示例 root 节点 = 文件名（Empty），子节点恰为 5 个分组（Masonry/Roof/Timber/Joinery/Props）。

## 4. 迭代记录（几何 / 预览 / 终检）

1. **初版套件 + 示例** → 发现 / 修复：`Ridge_Main`/`Ridge_Hip` 的筒脊循环把长度当比例乘了两次（5.78 m 长脊）→ 改为分数比例；`Door_Board`/`Door_Lattice` 左扇 x0 写错 → 门扇只有 0.95 m 宽，修正为 1.46 m；`add_gable_fill` 顶点误用 `(x,z,y)` → 山尖飞到墙外 3 m，重写为沿屋面下皮的正确多边形；`window_lattice_mb(pattern, glow=...)` 形参与 `arch_kit` 调用不一致 → 在 `arch_kit` 传 `glow=False`。
2. **首轮示例超预算 → 降面**（首轮 A 63k、B 90k、C 102k、D 148k、Tea 117k、Pagoda 173k；套件 64k/14.5 MB）：bar2d 去端盖（12→8 tris/条）、花格简化（Haitang 12→8 边、Wan 去角花、Hui 去连接条）、小椭球/环自动降段、灯笼/檐角/马头墙 `lite` 路径、屋顶 `detail` 分级、宝塔仅 16 窗+圆瓦当饰、48 翘角用 lite；House_D 再减 2 抱鼓石、2 檐下灯笼、2 背面窗、2 下层百叶窗、院墙漏窗重型框（改素木边框）、2 上层侧窗（改中央海棠大窗）、1 花盆，并去掉 1 只竹匾缩放；屋顶换 `detail=3`。**终版（屋面临界修复后重新焊接的 GLB 审计）**：A 49,637、B 68,698、C 76,134、D **79,058**、Tea 74,476、Pagoda 107,443、Dock 52,675、套件 49,648 — **全部在预算内**。
3. **体积**：首轮 77 MB → `remove_doubles` 焊接 + `textures/glb` 混合贴图集（底色 1024 / 其余 512）→ 一度降到 ~46.7 MB；屋面归位后焊接保留更多真实瓦面、House_D 两次减面、打包变化后 **终版 49.74 MB**（套件 12.01 + 示例 37.73），仍高于 30 MB 软目标，见 §6。
4. **预览审阅（`read_image` 逐轮，900×506 / 20 spp 快速迭代）**：
   - 派生贴图/匾额 contact sheet：粉墙提亮后带雨痕、竖苔；匾额「枫桥茶肆/柳浪酒家/枕河人家/枫桥码头/通济」描金清晰；旗面小字避开大字。
   - `kit_overview` 首轮：布局成立；发现 Pillow 半透明填充直接写 RGBA 像素把整行变成不透明深褐 → 改独立透明 overlay 一次 `alpha_composite`；标签放大/自动缩字/中文名缩短；类别色条。
   - `street_from_canal` t1：构图成立，但 ①垂柳导入报错（先 unlink 再 select）→ 改为「每次导入后直接变换 root 并移入预览 collection」；②远山像绿色帐篷 → 改 multi-peak；③船篷被底边裁切 → 前移；④翘角偏「鹿角」→ 主屋面 `corner_scale` 0.95/0.92→0.86/0.84、廊棚 0.72→0.68、门楼 0.66→0.60。
   - t2–t5：修 4/5 元组 unpack 兼容；垂柳曾 13 株 × 0.66–0.74 → 遮满立面 → 改 9 株 × 0.40–0.50 点在屋间缝隙；远山尝试 46→54 m→118 m 多峰/侧岭/蓝雾层，仍读作金字塔/白峰 → **最终移除远山**（t6 起），靠 HDRI 天空 + 宝塔 + 瓦顶天际线；第一只船移至 `(-1.6, 0.82)`。
   - `roof_detail`：首版相机仰视太近只见「山尖+脊」——排查发现**屋面瓦片整体缺失**（见第 5 条）；修好后相机改为 `(6.55,5.40,10.7)→(2.55,5.85,1.85)`、41.5 mm，实拍筒瓦/板瓦叠瓦起伏、瓦当圆盘、正脊吻兽、翘角。
   - `houses_lineup`：t5 旧机位（17.5 m 高 / 97 m 远）→ 改 10.8 m / 80 m / 31.5 mm；铺地延伸至相机后方；t7 加前景运河（30 段 QuayWall）+ 岸街，去掉远山/前后「绿柱」状垂柳；t8 垂柳改到屋后 25–29 m 且放大到 0.94–1.08 作绿带 → 定稿。
5. **终检关键缺陷：`roof_patch` 的基准矩阵 `M` 未应用（已修复）**。在 `roof_detail` 近景里发现所有示例主屋面只剩正脊/垂脊/翘角/山尖，瓦面像「消失」；追查 `arch_core.roof_patch(mb, M, ...)` 后确认函数一直在局部坐标（x 横、y 起伏、z 沿坡）里直接把瓦片写进 `mb`，从未乘以 `M` —— 也就是说 gable_roof / 八角塔檐 / 廊棚的瓦坡其实都「平躺」在各自局部原点附近（埋在台基/宝顶里），只有脊、翘角、瓦当饰在正确位置。修复：函数内部先建 `MB('roof_patch_local')` 局部网格，结尾 `_dst.add(mb, M)`（反射基准自动翻面/翻 UV）。套件的 `roof_walung_mb`/`tilebed`/`eaveend` 以 `M=None`、局部即世界，故不受影响、无需重导。修复后**重导全部 7 个示例并重跑审计**：面数变化 A 43,057→49,637、B 61,502→68,698、C 69,856→76,134、D 79,414→**79,058**（再减面后）、Tea 69,054→74,476、Pagoda 82,099→107,443、Dock 47,369→52,675 —— 原因是被正确放置的瓦面在焊接时保留下来；House_D 因此再次超 80k，又做了上面第 2 条的减面回到预算内。视觉：街景/阵列/特写三张图从「骨架屋顶」变为完整青瓦坡面 + 瓦当 + 吻兽。**如后续有外部缓存的 GLB，请以当前磁盘文件为准（重导过）**。
6. **最终 1600×900 / 56 spp 成图**：以 `--views all --samples 56 --res 1600x900` 一次渲染，kit 与 lineup 再经 `label_overlays.py` 加标注/页眉页脚；终版 4 张图已用 `read_image` 复核。

## 5. 素材来源与许可（完整表见 MANIFEST §6）

- **CC0（Poly Haven，1.0 Universal）**：`worn_mossy_plasterwall`（Amal Kumar）、`white_plaster_02`（Rob Tuytel）、`grey_roof_tiles`（Rob Tuytel，仅色板参考）、`brown_planks_03`（Rob Tuytel）、`castle_wall_slates`（Rob Tuytel）、`quatrefoil_jacquard_fabric`（colormass, Rico Cilliers）、`cotton_jersey`（colormass, Rico Cilliers）、`bamboo_wall`（Amal Kumar）— 均取 `assets/external/textures/<slug>/` 的 1K/2K 原图经 `make_textures.py` 重采样/调色/合成；来源 URL 见 MANIFEST §6.1 与 `sources.json`。
- **ambientCG RoofingTiles015A**（Lennart Demes, CC0）：仅色板/材质语义参考，未直接使用其像素。
- **预览专用（不写入 GLB）**：`canal_afternoon_kloofendal_48d_partly_cloudy_puresky_4k.hdr`（Poly Haven CC0）；`monastery_stone_floor`、`cobblestone_pavement`（Poly Haven CC0，预览铺地）；`public/models/vegetation/willow.glb`（本团队 vegetation 交付物，只读）。
- **原创**：所有几何、UV、拼装脚本、预览场景；5 张匾额 + 2 张旗面书法（用系统楷体 `simkai.ttf` 光栅化，交付不含字体文件）。
- **未使用**任何 FAB/第三方付费或无授权模型；未触碰其它 agent 的目录与服务器。

## 6. 已知问题与未完成 / 时间不足项

1. **总体积 49.7 MB > 30 MB 软目标**（单文件均 < 25 MB）；根因与可继续压缩的路径见 §3 末。未采用 Draco/KTX2（UE5 Interchange 默认导入兼容性风险，需项目侧确认扩展支持后再加）。
2. **House_D 压线通过**：经马头墙 lite、屋顶 detail=3、去 2 抱鼓石、2 檐下灯笼、背面 2 窗、2 下层百叶窗、院墙漏窗重型框（改素木边框）、2 上层侧窗（改中央海棠大窗）与 1 花盆后为 **79058 tris**（≤80k，余量约 1.2%）；它包含前院/门楼/六级马头墙/走马楼，是 7 个示例中最复杂者。若后续再加装饰（更多窗/灯笼）请先复用 lite 版或减其它项。
3. **翘角/吻兽为风格化夸张剪影**：在 25 m 追尾与 31–41.5 mm 街景/阵列/特写镜头下辨识度好；极近特写下瓦翎与主脊存在叠压/未布尔合并，`roof_detail.png` 41.5 mm 视角经检查可接受。相邻两栋屋顶翘角在个别角度会视觉重叠（首轮 t1 所见），已把主屋面 corner_scale 由 0.95/0.92 降到 0.84–0.86 缓解。
4. **没有独立 LOD / 碰撞体 / lightmap UV2 / UE 原生资产**：GLB 交给 UE Interchange 自动生成；如需 Nanite/自动 LOD 可直接导入，面数在导入后由引擎简化。`export_tangents=False`，依赖 glTF 导入器按法线/UV 生成切线（Interchange 默认会生成）。
5. **材质在 GLB 内嵌、跨文件重复**：每个文件各自内嵌所需贴图，未做外部引用或二进制去重（glTF 单文件自包含是刻意取舍，便于单文件分发；体积代价见 §3）。
6. **贴图规格**：关键底色/匾额为 1024，其余 512，未达到「全部 1K–2K」；受体积目标与单文件权衡。源 `textures/1024/` 与 CC0 原始 2K 地图均保留，可在 UE 中一键替换为 1K/2K 版本。
7. **预览场景**：`street_from_canal`、`houses_lineup` 的垂柳是只读复用 vegetation 资产（如该资产后续变更，`preview_scene.py` 需同步检查）；`roof_detail` 无垂柳/远山；石拱桥是 `preview_scene.py` 程序化背景，不是交付模型；三张场景图均**不含远山**（5 轮实验后判定该视角下不可用而移除）；`roof_detail` 为 House_A 屋面特写，不是单独套件棚拍。
8. **预览为快照**：最终 1600×900 图由 56 spp + OIDN 单帧渲染；个别瓦翎/小构件的极细阴影在 100% 放大下可能略软，可加 `--samples 96` 重渲（约 +1.5× 时间）。
9. **未做**：完整室内陈设、可进入的塔内楼梯/楼板、水面交互（船行尾迹）、桥的独立可复用 GLB、屋檐雨水特效、UE 蓝图/PCG 图（仅保留 `assemble_house.build_house` 参数化入口供 UE 侧批量生成）。Fab 候选仅评估未采购（需登录、授权不确定）。
10. **字体**：匾额/旗面用 Windows 楷体光栅化后嵌进贴图；如项目需更严格的字体再分发合规，可换开源楷体重新跑 `make_textures.py`（3 分钟）。

## 7. 验证清单（交付前自查）

- [x] `make_textures.py` 可重建 1024/512/glb 三套贴图 + 6 匾 2 旗（约 40 s）。
- [x] `build_architecture.py --only kit,examples --no-render` 可重建 60 kit + 7 examples（约 2 分钟；kit ~2 s + examples ~12–25 s + 材质/加载）。
- [x] `verify_glb.py` 独立解析全部 67 个 GLB，`glb_report.json` 记录节点树、包围盒、面数、贴图字节、预算检查 —— **checks failed: 0，全部通过**（House_D 79,058 ≤ 80k）。
- [x] `roof_patch` 基准矩阵修复后**重导全部 7 个示例**、重跑审计并重渲 4 张预览（旧缓存/旧图已失效）。
- [x] `label_overlays.py` 生成带标签 `kit_overview.png` / `houses_lineup.png`；原始渲染存 `artifacts/arch_raw/`。
- [x] 预览 1600×900、Cycles **CPU**、56 spp + OIDN（`preview_scene.py` 强制 `device='CPU'`，未调用 GPU）。
- [x] 未修改 `src/**`、`unreal/**`、其它模型目录、`tools/blender/ship-exterior/`；未启动/关闭服务器。
- [x] 无预览相机/灯光/地面写入任何交付 GLB（`export_glb` 仅选 root+网格子节点、`export_cameras=False`、`export_lights=False`；预览集合独立的 `PreviewBuild`；场景在导出之后才创建）。
- [x] 所有外部素材为 CC0 或只读/原创；来源 URL/作者/许可记录在 MANIFEST §6 与 `sources.json`。

## 8. 关键交付路径（速查）

| 类型 | 路径 |
| --- | --- |
| 套件（60） | `public/models/architecture/kit/ARCH_*.glb` |
| 示例（7） | `public/models/architecture/examples/{House_A,House_B,House_C,House_D,TeaHouse,Pagoda,DockGate}.glb` |
| 预览（4） | `public/models/architecture/previews/{kit_overview,street_from_canal,roof_detail,houses_lineup}.png` |
| 清单 | `public/models/architecture/MANIFEST.md` |
| 报告 | `tools/blender/architecture/REPORT.md`（本文件） |
| 审计 | `tools/blender/architecture/glb_report.json`、`build_stats.json`、`sources.json` |
| 批量拼装入口 | `tools/blender/architecture/assemble_house.py` → `build_house(style, **params)` / `build_example(key)` |

