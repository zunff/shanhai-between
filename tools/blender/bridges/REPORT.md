# 运河三桥 · 构建与校验报告（REPORT）

> 项目：《山海之间》UE5 美术重制 · 运河篇桥梁美术
> 工作目录：`C:\code\driver` · 生成：2026-12-20 · Blender 4.5.10 LTS · Cycles CPU + OIDN
> 交付物见 `public/models/bridges/MANIFEST.md`；本报告记录**怎么做的、怎么验的、迭代改了什么、还剩什么**。

---

## 1. 方法：PCG 套件 → 规则拼装 → 组装示例

**没有直接雕三座“整桥单体”**。流程是：

1. **`make_textures.py`（Pillow + numpy，系统 Python / 自带运行时）**
   - 从 `assets/external/textures/` 的 CC0 PBR 套装（Poly Haven：castle_wall_slates、mossy_stone_wall、cobblestone_pavement、grey_roof_tiles、brown_planks_03、dark_planks）裁切到 1024²，做调色/去饱和、法线 DirectX→OpenGL 翻绿、AO×Roughness→ORM（512²，R/G/B）打包；生成 `textures/`（组装用）与 `textures_kit/`（512 px 套件用）两套。
   - 程序化条石：`stone_block` / `stone_block_warm`（6 层错缝砌筑、随机块宽、倒角接缝、砂浆、色差、局部苔斑；高度场求导生成法线；AO/roughness 打包）。`hazard.jpg` 黄黑警示斜纹。
   - 文字贴图（显式 0–1 UV，左→右正向书写）：`plaque_tongji.jpg`（1280×400「通济桥」+ 江南运河 + 红印）、`plaque_yanyu.jpg`（1536×420「烟雨廊桥」）、`roundel_hongqiao.jpg`（1024² 朱红底金环圆牌「虹桥 HONGQIAO」+「运河人行桥 · STEEL ARCH FOOTBRIDGE」）、`stele_tongji.jpg`（640×1024 竖碑「通济桥」+ 两列小字 + 红印 + TONGJI BRIDGE）。字体：`simkai.ttf`（楷）、`msyhbd.ttc`（雅黑 Bold）、`impact.ttf`。
2. **`meshkit.py`（纯 Python 几何累加器，Blender 内运行）**
   - `Geo`：按材质槽分批累积顶点/面/UV；局部变换栈（`mathutils.Matrix`）；世界空间 UV 盒式投影（`UV_SCALES[mat]` 米/帖，保证不同尺寸部件石纹/瓦纹密度一致）；显式 UV 用于文字面。
   - 图元：`box`（含局部旋转）、`prism`（XZ 多边形沿 Y 挤出，用于券石/翘角/石碑顶）、`cyl`（任意起止点、可锥化、任意分段）、`tube`（折线管，用于筒瓦/灯带/灯骨/钢筋）、`sphere`、`torus`、`disc`（平面 UV 圆牌）、`text_quad`（按朝向自动右手 UV，文字永不镜像）。
   - 材质构建：Principled BSDF ← baseColor(sRGB) / NormalMap(OpenGL) / SeparateColor(ORM→Roughness/Metallic + glTF Occlusion group) / Emission / `KHR_materials_emissive_strength`；全部双面（`use_backface_culling=False` → glTF `doubleSided`），写得像薄壳/栏杆/瓦件不会露背面。
   - `realize` / `instance`（共享 mesh data 的实例）/ `export_glb`（`export_yup=True`、无相机灯光动画、JPEG 质量 85、`export_shared_accessors=False`）。
3. **`bridge_kit.py`（30 个 `BR_*` 部件生成函数 + 3 个拼装函数 + 30 个套件注册）**
   - 每个部件既有 `KIT_BUILDERS` 的默认实例（导出单件 GLB），也有带参生成函数（组装时按尺寸/角度调用并实例化）。
   - `Assembler`：缓存同 key 的部件网格；首次 `realize` 后作为基实例，后续 `mk.instance` 共享 mesh data，只新增节点矩阵 → GLB 小、节点清晰、可编辑（`ArchVoussoir_01_front` 等有语义命名）。
   - 拼装规则写在 `build_tongji / build_yanyu / build_hongqiao` 内（下方第 2 节）。
4. **`build_bridges.py`**：`--mode kit|build|all`；`--render none|look|hero|detail`；`--only`、`--res`、`--samples`、`--tag`；导出 GLB 后再搭预览环境、渲染；写 `build_stats.json` / `kit_index.json`。**预览对象（水、岸、镇、树、天空、灯光）在导出后创建，不进入 GLB。**
5. **`verify_glb.py`（不依赖 Blender）**：解析 GLB 二进制 → 根节点、节点/网格、tris、world bounds、材质/贴图绑定、内嵌图片尺寸/字节、是否含相机/灯光/动画 → `glb_report.json`；`issues` 非空时退出码 2。

---

## 2. 参数化拼装规则（核心几何）

### 2.1 通济桥
| 参数 | 值 | 用法 |
|---|---|---|
| 内弧半跨 A / 矢高 B / 拱脚 z_s | 8.0 / 7.0 / 0.9 | 内弧 `x=A cosθ, z=z_s+B sinθ`；拱顶内弧 7.90 |
| 券厚 T | 0.74 | 外弧径向偏置；外弧顶 8.64 |
| 拱腹 | 7 条纵向券带（θ 0…π 各 64 段，内凹 0.022 交替）+ 18 道石缝压条 | 深色券石带从洞内可读 |
| 券石 | 19 块/环 × 2 面（前/后）；按弧长等分；切线/径向 basis；沿深度 0.80（外凸 0.20，龙门石 0.27）；3 种石色循环 | `BR_ArchVoussoir` 实例（缩放 chord×radial） |
| 桥面轮廓 | `z(x)=1.65+8.30·cos(π|x|/25.6)^1.13`（|x|≤12.8），最高 9.95，端 1.65 | 由 `tongji_profile()` 统一驱动台阶/栏板/墙顶/券顶 |
| 步级 | 从跨中向外按 0.185 m 落差二分求 x；45 级/侧；踏面宽 6.4 | `BR_StoneStep` 实例（X 缩放=踏面长，Z 缩放=1，Y=步道宽/6.4）；顶面 `tread_z(x)` 查表 |
| 桥身拱肩 | 42 段 X 条带盒体：底=拱外弧（椭圆近似 `A+0.5,B+T`），顶=桥面底 `z(x)−0.42`；厚 0.50，在 y=±(2.7…3.2) | `M_StoneAshlar`；x 8.02…12.8 的实心桥台（6 段）+ 水线苔石基座/压顶 |
| 栏板/望柱 | 13 望柱/侧（x=−12.52…12.52），12 栏板/侧；柱脚 = `tread_z(x)+0.02`；栏板沿两柱脚弦向 `basis()`，长度 = 弦长−0.30 | `BR_Post` + `BR_BalusterPanel`；面板底压低 0.02 防悬空 |
| 桥头 | 平台 x±(12.8…15.0)、宽 8.6、顶 1.72；4 级石阶（x 15.0→16.24）；石狮×4、石灯×4、石碑×1、匾×2（z=9.06，y=±3.34） | 见 `build_tongji` 第 5–6 段 |

### 2.2 烟雨廊桥
| 参数 | 值 | 用法 |
|---|---|---|
| 甲板轮廓 | `z(x)=8.02+0.44(1−(x/12.15)²)`；中 8.46，端 8.02 | 12 跨弦向木甲板（柚木面板 + 深色底板/封边/侧板）；甲板下 4 道纵梁（y=±2.72/±3.18）+ 每跨横梁（0.24×6.9×0.32）→ 最低木结构底 7.90 |
| 石墩 | 中心 x=±6.6，11 层条石（1.84→1.72 收分），墩帽 2.16×3.72×0.26 + 2.30×3.90×0.16；0–5 层苔石；y=±1.62 各 1 个分水尖（`BR_Cutwater`，鼻朝外，L=2.2） | 内缘 x=±5.68 → 净宽 11.36；墩下至 z=−1.15 |
| 桥台/翼墙 | x=±(11.15…12.65)，y=±3.5，z −1.2…7.8（苔石基座）；压顶石 | 支承端跨与山花/桥头平台 |
| 柱列/排架 | 12 柱位 x=−11…11（2.0 m 步距），y=±2.85；柱顶统一 z=11.20（柱 Z 缩放 `(11.20−z_d)/2.9`）；12 榀排架 `BR_TimberFrame`（z=11.20） | 11 开间；每榀含额枋/脊檩/金檩/檐檩/瓜柱/蜀柱/椽 |
| 屋面 | 12 个 `BR_RoofTileBay`（2.0 m/跨，x=−11…11 中心；坡面 9.1 m 宽，脊高 1.62，凹曲 `t^0.82`，筒瓦 5 列/坡，瓦当 7 个/坡）；脊 z=11.53+1.62+0.07；`BR_RoofRidge`×12；脊饰×2、翘角×4（`BR_RoofFinial`）；山花 `BR_GablePanel`×2（x=±11.06） | 屋面比柱列长 1 m 悬出两端（-12…12） |
| 美人靠 | 11 跨×2 侧；原点 y=±2.36，靠背外倾 0.56 rad；垫长 1.64（柱净距 1.725） | `BR_Meirenkao`；留出中间净走道 ≈3.98 m |
| 红灯笼 | 12 柱位×2 侧；挂点 (x_col, ±3.28, 11.12)；吊线没入额枋底 | `BR_Lantern`（drop 1.12 m，底 z≈10.0，高于靠背 9.55） |
| 匾额 | 长边正反 2 块 `BR_Plaque_Yanyu`（3.10×0.86，原点 (0, ±3.72, 10.62)）+ 山花面 2 块（缩 0.72，绕 Z ±90°） | 正面朝 −Y / 背面绕 180° 复读 |
| 石阶/桥头 | 平台 x 12.15…12.95，顶 8.02；每侧 32 级（级高 0.2194、踏面 0.21、宽 3.2），x 12.95→19.67；斜石栏墙（沿坡 basis）+ 5 对望柱+宝珠/侧；两端落地红灯笼柱×4 在 (x=±13.10, y=±4.42, z=1.0)，缩 1.12 | 总长 39.34 m（详见 MANIFEST 第 7 节说明） |

### 2.3 虹桥
| 参数 | 值 | 用法 |
|---|---|---|
| 拱肋中线 | `z(x)=3.0+12.8(1−(x/17)²)`；x∈[−17,17]；中心 y=±3.0；截面 0.58×0.80 | 16 段/侧，`basis(origin, tangent, Y, upnormal)`，X 缩放 = 弦长/2.0；4 种实例 key（避免单一大 mesh） |
| 吊杆 | x=−15.4+2.8i（12 对）× y=±3.0；顶 = 肋底−0.04；底 = 桥面顶+0.02；Lh 1.56…5.93 → `BR_HangerRod` Z 缩放 | 顶/底节点 `BR_SteelNode`：肋底 (z_rib−0.66)，桥面 (z_deck−0.24) |
| 吊杆外伸牛腿 | 每吊点 1 根 0.20×0.72×0.28 红钢梁（y=2.56…3.18，z_deck−0.37…−0.09）+ 底板 + 2 螺栓 | 把 5.2 m 桥面边梁与 y=±3.0 吊杆连接 |
| 横撑 | x=−13.5/−8.2/0/8.2/13.5；沿肋切线局部坐标系；`BR_CrossBrace`（6.0 m 宽 Y 向 X 撑 + 黄铜环） | 跨中一根正位于圆牌上方 |
| 桥面 | `z(x)=2.50+6.90·cos(πx/34)^1.15`；17 段（x=−17…17）；`BR_DeckSegment_Steel`（2.0 m/段，柚木 8 条板 + 红边梁 + 横梁），X 缩放 = 弦长/2.0 | 桥面结构最下 = 顶 −0.44（横梁底） |
| 栏杆 | 17 跨×2 侧 `BR_RailBay`（y=±2.67，底 +0.02）；18 柱位×2 侧 `BR_RailPost` | 灯带在扶手下方（`M_GlowWarm`） |
| 灯带 | 拱肋外缘 32 段（`BR_LightTube`，y=±3.02，z=肋顶+0.10，沿弦）+ 桥面边梁底 34 段（y=±2.87，z_deck−0.44） | 暖白发光 + 预览 Glare |
| 拱脚锚座 | 每角：2.0×1.45 苔石基座（z 1.15）+ 1.85×1.25×2.7 深灰混凝土锚块 + 压顶石 + 红钢锚板 + 4 地脚螺栓 | x=±17.05，y=±3.0 |
| 桥头 | 平台/桥台 x 17.0…18.8，顶 2.50；7 级石阶（x 18.8→21.32，宽 5.4，z 2.5→1.0）；四角 `BR_LanternPost`（x=±18.55, y=±3.42, z=1.0）；圆牌 `BR_Plaque_Hongqiao` 在 (0,0,14.18)，双面 | 圆牌 2.1 m dia，顶部 15.29 与横撑底 15.225 略搭，视觉悬挂 |

---

## 3. 校验结果（`glb_report.json`）

- **文件 33**：组装 3（TongjiBridge / YanyuBridge / Hongqiao）+ 套件 30（`kit/BR_*.glb`）。
- **大小**：总 **15,898,568 B ≈ 15.16 MB**；组装 12,637,648 B ≈ 12.05 MB（3.68 / 4.76 / 3.61 MB），套件 3,260,920 B ≈ 3.11 MB。单文件最大 4.76 MB（YanyuBridge）≪ 25 MB；总 GLB 预算 ≤45 MB ✅。
- **三角面**：三桥 38,790 / 74,108 / 67,016（均落在 20k–90k 建议区间）；套件 15,828（合计 195,742）。
- **包围盒**（glTF Y-up：dim = [X 宽, Y 高, Z 深]；括号为 Blender x/y/z 范围）：
  - TongjiBridge：dim [32.66, 12.675, 10.182]（Blender x ±16.33、y −5.684…+4.38 石碑/石狮外挑、z −1.20…+11.475；水面以上最高 11.48 m）。
  - YanyuBridge：dim [39.947, 16.422, 9.681]（Blender x −19.94…+20.01、y ±4.784、z −1.90…+14.522；水下分水尖 −1.90，翘角顶 14.52）。
  - Hongqiao：dim [41.93, 17.745, 7.45]（Blender x ±20.965、y ±3.725、z −1.20…+16.545；水面以上最高 16.545 m，含桥台水下部分总高 17.745）。
- **结构检查**：全部单一根节点且名称 = 文件名；无相机、无灯光、无动画/蒙皮；图片全内嵌；PBR 贴图为 1024² base/normal + 512² ORM，文字匾额最大边 1024–1536（组装）/512–640（套件）；材质均为 PBR。`issues = {}`。
- **图片**：143 个内嵌贴图条目（含同一文件内被多材质复用而分别引用、以及各文件各自内嵌的副本）；每套 PBR 为 base/normal/orm 三张；套件按需只带它用到的材质贴图。

---

## 4. 预览迭代记录（自检 → 改 → 再看）

**R1（960×540 / 12 spp，`_wip/look_tongji_r1.png`、`look_yanyu_r2` 等）**
- 通济桥 r1：轮廓/拱洞/水面倒影成立，匾额可读；但① 栏板/望柱/石灯偏白（`M_StoneTrim` 0.58 与 `stone_block` 0.68 被强光打成近白，与暖黄的山石拱肩脱节）；② 近景柳树是“大切面绿球”，体量抢镜且饱和；③ 桥头石狮/石灯/石碑被树挡住看不见；④ 拱腹偏黑；⑤ 镜头偏近，桥端被裁。
- 处理：`stone_block` 基色压到 0.575/0.60（暖版）、`M_StoneTrim`→(0.385,0.36,0.315)、`M_GraniteDark`→(0.24)；柳树改 12 个小团+顶部 1 团、更瘦长、深绿（0.036/0.058）、树高 5.6→更小、外移 2–4 m、近侧树移远；镜头 (−5.8,−29.6,4.3) lens 30；暖下午太阳 5.2 / 天光 0.46 / 曝光 0.24；新增预览用 `ArchBounce` 低位暖色 Area（520 W，7 m，朝拱腹），砖石券带与拱腹接缝清晰可读；加 `FillArea` 冷补光 1800 W 保留背光面细节；Glare 阈值 1.8（灯笼/灯带柔光）。
- R2 结果：桥头四角石狮、石灯、石碑、两端石阶、远处白墙黛瓦民居入画；石色统一为暖灰花岗岩；拱腹券石带可见；树不再抢戏。**采用为终稿。**

**烟雨廊桥 r1→r2**：r1 已成立（屋顶/券棚/红灯笼/美人靠/匾额/双墩/分水尖/石阶）。r2 修正：屋面/柱顶统一到同一水平基线（避免随桥面起伏）、近景柳树缩小外移、石色处理同通济桥；另将 `geo_lantern` 面数 1,284→720、减少美人靠靠条，使总面数 92k→74k（≤90k）。**终稿采用 r2 机位**（−6.2,−31.5,5.0 / 25 mm）。

**虹桥 r1（960×540 / 12 spp）**：首轮成形即采用——朱红拱肋/铆钉/拼接盖板、吊杆/花篮螺栓、5 道横撑、圆牌「虹桥」正对航道、桥面木甲板+红栏+LED、四角红灯笼柱、锚座均在位。**修正**：初版拱肋节点/铆钉过多（98k tris），将铆钉减半、节点螺栓 8→6、栏杆立柱球/斜撑降段、`geo_rail_bay` 立柱 9→7；总量 98,320→67,016 tris；同时把吊杆从 y=±2.50 修正到肋平面 y=±3.0 并加外伸牛腿与节点（初版吊杆会贴着肋内侧悬空）——该问题在首次 build 后按代码审查发现并修复，r1 渲染已为修复后版本。

**桥洞特写（`--render detail`，800×800 / 44 spp）**：三张低机位（lens 23–24 mm，机位 z 2.35–2.9 m）逐一检查：通济桥可见券石拱圈、拱腹券带、通济桥匾与水面倒影；烟雨廊桥可见中跨梁底、双墩内缘、分水尖与美人靠；虹桥可见桥底净空、吊杆节点与圆牌。三张拼成 `bridge_arches_detail.png`（Pillow 合成 + 标题/净空标注）。

> 迭代中间图保存在 `tools/blender/bridges/_wip/`（`look_*_r1/r2.png` 等），仅作过程留档，不属于交付预览。

---

## 5. 遇到的问题与修复（工程记录）

| 问题 | 原因 | 修复 |
|---|---|---|
| 首版 `Geo.box()` 面绕序错误（−Z 面朝内） | 手工推导角点顺序时把 −Z 写成 0,1,3,2 | 重新推 6 面绕序（−Z:0,2,3,1；−Y:0,1,5,4…），并在 `cyl` 用切向×轴向与径向点积自动定绕序；材质双面作为兜底 |
| 砖石券石/台阶“悬空/露底” | 台阶顶面取外沿高度，而栏板/望柱按连续轮廓取高；桥面填层又被轮廓顶起 | 新增 `tread_z(x)` 查表给柱脚/栏板取踏步顶面；桥面填层顶降到轮廓−0.18，台阶块自 −0.30 嵌入；栏板底压低 0.02 |
| 匾额贴在台阶/券石上悬空 | 拱顶到桥面净高只有 ~0.9 m，放不下 0.82 m 匾 | 把拱矢从 7.1 调到 7.0、桥面从 9.8 调到 9.95，使拱肩条石带净高 0.89 m，匾额嵌在拱顶上方龙门石位置（z=9.06，2.52×0.82），并在 x=0 处让券石不外凸过匾 |
| 通济桥拱腹太黑 | 洞内无直射光，券石反照率低 | 材质（券石暖版）+ 预览 `ArchBounce` 补光 + 拱腹 7 条券带明暗交替 |
| 柳树像“绿球”+ 挡住桥头雕塑 | `sphere` 团块过大（r≈1.6 m）、太亮、离岸太近 | 12 小团（r≈0.7 m）+ 瘦长 scale、深绿、后移；桥头石狮/石灯/碑露出 |
| 虹桥吊杆在肋内侧悬空 | 初版把吊杆放桥面边 y=±2.50，而肋中心在 ±3.0 | 吊杆移入肋平面 y=±3.0，加外伸牛腿+节点+螺栓；节点改挂在肋底/桥面下缘 |
| 面数超 90k（Yanyu 92k、Hongqiao 98k） | 红灯笼 18×11 球+8 灯骨+双重 torus×24；肋段 44 铆钉×32、节点 8 螺栓×48 | 灯笼减到 12×8+6 灯骨+8 段 torus（720 tris）；肋段铆钉 44→20；节点螺栓 8→6、knuckle 14→10 段；栏杆 9→7 柱/更少分段 → 74k / 67k |
| 匾额/文字镜像 | 初版通用 UV 世界投影在背面/旋转变换下会镜像 | 所有文字/圆牌/匾额用显式 0–1 UV；背面实例绕 Z 旋 180°；`text_quad` 按朝向表给右手 UV；截图逐张确认「通济桥」「烟雨廊桥」「虹桥」正向可读 |
| 首版 Yanyu 灯位与额枋打架/廊柱高度随桥面起伏 | 柱高按桥面取而非屋顶基线 | 统一柱顶 z=11.20、屋面基线 z=11.53，柱 Z 缩放适配桥面拱度；灯挂点降到 11.12（没入额枋底） |
| 套件面数/尺寸说明与最终参数不一致 | 压缩面数后 `KIT_NOTES` 旧描述滞后 | 重新生成 `kit_index.json` 并同步 MANIFEST 表（美人靠 1.64、山花 1.62、栏杆 7 柱、6 螺栓等） |

**未做/已知限制**：无 LOD；无碰撞体/导航（见 MANIFEST 第 7 节）；`BR_StoneLion` 为程序化概括造型（4,056 tris，近景可读、非雕刻级）；`BR_ArchVoussoir` 为规则楔块（无手工凿痕法线）；屋檐瓦面以 2D 瓦纹+筒瓦管/瓦当几何为主，未逐片做瓦；水面倒影为 Cycles 预览效果，非游戏内水材质；建筑/树木/岸线为预览占位，不属于桥梁资产。

---

## 6. 复现与文件索引

| 文件 | 作用 |
|---|---|
| `tools/blender/bridges/make_textures.py` | CC0 贴图处理 + 程序化石纹/文字贴图；输出 `textures/`、`textures_kit/`、`texture_sources.json` |
| `tools/blender/bridges/meshkit.py` | 几何累加器 + 图元 + Principled/glTF 材质构建 + 实例 + GLB 导出 |
| `tools/blender/bridges/bridge_kit.py` | 30 个 `BR_*` 部件生成器 + 3 个拼装函数 + 材质表 + 套件说明 |
| `tools/blender/bridges/bridge_preview.py` | 预览用材质/水面/岸/民居/柳树/灯光/相机/渲染设置/Glare |
| `tools/blender/bridges/build_bridges.py` | 总控：kit / build / look / hero / detail 模式；写 `build_stats.json`、`kit_index.json` |
| `tools/blender/bridges/verify_glb.py` | 独立 GLB 审计（无 Blender）→ `glb_report.json` |
| `tools/blender/bridges/texture_sources.json` | 每张贴图的来源/许可/处理 |
| `tools/blender/bridges/glb_report.json` | 33 个 GLB 的节点/包围盒/面数/材质/贴图/问题清单 |
| `tools/blender/bridges/_wip/` | 过程图与临时脚本（非交付） |
| `public/models/bridges/` | `TongjiBridge.glb`、`YanyuBridge.glb`、`Hongqiao.glb`、`kit/BR_*.glb`（30）、`previews/*.png`（4）、`MANIFEST.md` |

**复现命令**（PowerShell）：
```powershell
$py = 'C:\Users\zunff\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe'   # 或任意带 Pillow+numpy 的 Python
$blender = 'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe'
& $py tools\blender\bridges\make_textures.py
& $blender --background --factory-startup --python tools\blender\bridges\build_bridges.py -- --mode all --render none
& $blender --background --factory-startup --python tools\blender\bridges\build_bridges.py -- --mode build --render hero --only tongji,yanyu,hongqiao --res 1600x900 --samples 48
& $blender --background --factory-startup --python tools\blender\bridges\build_bridges.py -- --mode build --render detail --only tongji,yanyu,hongqiao --res 800x800 --samples 44
& $py tools\blender\bridges\verify_glb.py
```
总构建耗时：套件导出 ~20 s；三桥组装+导出 ~6 s；预览渲染：hybrid look（960×540/12spp）每张 7–30 s，终稿 hero（1600×900/48spp）约 1–3 min/张、detail（800×800/44spp）约 1–2 min/张（4 核 CPU 与物流篇并行渲染时的观察值；单跑更快）。

---

## 7. 验收对照（任务要求 → 交付）

- [x] 3 个整桥 GLB，米制、根节点名对、原点跨中水线、桥沿 X、Z 为船行向（Blender Y）。
- [x] 30 件 `BR_*` 套件（桥面、拱券石、桥台/桥墩、分水尖、栏板、望柱、石阶、廊柱、梁架、廊屋顶瓦件、美人靠、红漆拱肋段、吊杆、钢节点、栏杆、灯笼、匾额「通济桥」「烟雨廊桥」「虹桥」、石狮、石碑、灯带等）。
- [x] 三桥净空包络在 MANIFEST 第 1 节：拱洞宽/拱顶高/跨中位置/船顶截面净宽/余量，全部按 5.5×6.9 m 船型验算并留 ≥1 m 竖向余量。
- [x] 通济桥：单孔高拱、青石/花岗岩砌块、栏板望柱、石阶、券石圈、分水尖/桥台、苔藓水渍；桥面 9.95 m；桥头石狮/石灯/石碑。
- [x] 烟雨廊桥：2 石墩（带分水尖）+ 木构廊屋、青瓦屋顶、木柱梁架、美人靠、檐下 24 只红灯笼、匾额；中间大跨 11.36 m 走船。
- [x] 虹桥：朱红拱肋 + 吊杆 + 桥面 + 栏杆 + 钢节点/铆钉 + 灯光，34 m 跨度；桥头红灯笼/灯带。
- [x] 预览：`tongji_from_canal.png`、`yanyu_from_canal.png`、`hongqiao_from_canal.png`（1600×900，48 spp，OIDN，船后上方 20–30 m 略俯视，暖下午光）+ `bridge_arches_detail.png`；read_image 自检 2 轮以上（r1→r2）。预览环境不写入 GLB。
- [x] 预算：三桥 38.8k / 74.1k / 67.0k tris（20–90k）；GLB 总 15.16 MB（≤45 MB）；单文件 ≤4.76 MB（<25 MB）；贴图 1K base/normal + 512 ORM（≤2K 要求）；套件 512 版。
- [x] 校验：`verify_glb.py` 解析 33 个 GLB：节点/根、包围盒、面数、内嵌图尺寸、材质绑定、无相机/灯/动画；`issues {}`。
- [x] 文档：`public/models/bridges/MANIFEST.md` + `tools/blender/bridges/REPORT.md`（尺寸/净空/轴心/面数/材质/CC0 来源/拼装/复现/已知问题）。
