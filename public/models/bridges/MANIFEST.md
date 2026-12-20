# 运河三桥 · 美术套件交付清单（MANIFEST）

> 《山海之间》UE 5.9 美术重制 · 运河篇桥梁套件 + 三座整桥组装示例 + Cycles 预览
> 生成环境：Blender 4.5.10 LTS（`--background --factory-startup`，Cycles CPU + OIDN）；单位：米（1 Blender unit = 1 m）；生成日期：2026-12-20
> 工具与构建记录：`tools/blender/bridges/`（`REPORT.md`、`build_stats.json`、`kit_index.json`、`glb_report.json`）

---

## 0. 交付总览

| 交付物 | 路径 | 根节点 | 三角面 | GLB 大小 | 说明 |
|---|---|---|---:|---:|---|
| 通济桥（单孔高拱石桥） | `public/models/bridges/TongjiBridge.glb` | `TongjiBridge` | 38,790 | 3.68 MB | 主桥，拱洞 16 m，桥面最高 9.95 m |
| 烟雨廊桥（石墩木构廊桥） | `public/models/bridges/YanyuBridge.glb` | `YanyuBridge` | 74,108 | 4.76 MB | 2 石墩 + 11 开间廊屋 + 32 级石阶 |
| 虹桥（朱红钢拱人行桥） | `public/models/bridges/Hongqiao.glb` | `Hongqiao` | 67,016 | 3.61 MB | 34 m 系杆拱，16 段铆接箱形拱肋/侧 |
| 部件套件（30 个） | `public/models/bridges/kit/BR_*.glb` | 与文件名同名的空节点 | 合计 15,828 | 3.11 MB | 可复用部件，统一轴心/材质槽，512 px 贴图版 |
| Cycles 预览（船视角 3 张） | `public/models/bridges/previews/tongji_from_canal.png` 等 | — | — | — | 1600×900，48 spp，OIDN |
| 三桥桥洞特写拼图 | `public/models/bridges/previews/bridge_arches_detail.png` | — | — | — | 3 张 800×800 特写 + 净空标注 |

合计 33 个 GLB：**15,898,568 B ≈ 15.16 MB**（组装 12,637,648 B ≈ 12.05 MB + 套件 3,260,920 B ≈ 3.11 MB），**195,742 tris**（组装 179,914 + 套件 15,828）；无相机/灯光/动画；全部贴图内嵌（见文末校验摘要）。
桥梁单文件 3.6–4.8 MB，远低于 25 MB 上限；套件均为 512 px 贴图版，便于当零件库使用。

**运行期三桥共用同一套坐标约定**：桥沿 **X** 方向横跨运河，船行方向为 **Y**（Blender）/ glTF **+Z**；**水面 z=0**，桥跨中心/航道中心线在 `x=0, y=0`。根节点原点 = 跨中水线处（x=0,y=0,z=0）。glTF 为 Y-up（`+X` 右、`+Z` 前），Blender 为 Z-up（前面 = −Y）；根节点只做坐标转换，不带额外旋转/缩放。
> 换算：glTF 位置 = (Blender X, Blender Z, −Blender Y)。下文的长度/宽度/高度均指 Blender 轴（X 跨向、Y 船行向、Z 向上）。

---

## 1. 三桥净空包络（可通过性，核心数据）

船型约束（来自任务）：**船宽约 5.5 m（含护舷），水线以上最高点约 6.9 m（烟囱/桅杆顶）**。
三桥均为“高桥”：桥面以下通航区域没有横梁/吊杆/栏杆侵入；桥洞跨中均在航道中心线 `x=0, y=0`。下表为**最保守的净空**（以水线以上 z=6.9 m 的船顶平面截取，并取跨中最低结构底）：

| 桥 | 通航孔/净宽 | 跨中位置 | 拱顶（内弧）或桥底净高 | 船顶 z=6.9 m 处净宽 | 竖向余量 | 每舷横向余量 | 结论 |
|---|---|---|---|---|---|---|---|
| **通济桥** | 单孔椭圆石拱，拱脚净跨 **16.00 m**（x=−8.0…+8.0，拱脚 z=0.90 m）；桥台内缘即拱脚 | **x=0, y=0**（拱顶内弧 z=7.90 m） | **7.90 m**（内弧顶点） | **8.24 m** | **+1.00 m** | +1.37 m | ✅ 可通过；拱洞内空腔 16 m 宽×7.9 m 高，船在中心线附近通过 |
| **烟雨廊桥** | 中间大跨：两石墩内缘之间 **11.36 m**（墩中心 x=±6.6，墩宽 1.84 m，内缘 x=±5.68）；两侧小跨 3.63 m 不用于通航 | **x=0, y=0**（中央石墩之间） | **7.90 m**（桥面板底；边缘纵梁底 7.90 m，x∈[−3.5,+3.5] ≥7.86 m） | **11.36 m**（全跨等宽，最小净高 ≥7.86 m） | **+1.00 m**（最保守 +0.96 m） | +2.93 m | ✅ 可通过；船走中跨，桥墩不落航道中心 |
| **虹桥** | 系杆拱（拱肋在桥面之上）：两岸桥台/驳岸之间水位处净宽 **≥32.0 m**（x=−16.0…+16.0；34 m 拱跨 x=±17.0 全程无水中墩） | **x=0, y=0**（桥面正下方） | **8.96 m**（桥面结构底；x=±3.5 处 8.55 m，x=±4.5 处 8.29 m） | **≥32.0 m** | **+2.06 m**（x=±4.5 处仍 +1.39 m） | 充裕 | ✅ 可通过；拱肋拱脚 z=3.0 起于岸上锚座，桥面以下无任何构件 |

**计算依据（可复算）**

- 通济桥：内弧为半椭圆 `x = 8.0·cosθ, z = 0.90 + 7.0·sinθ`（θ∈[0,π]）。拱顶内弧 `z=7.90`；船顶平面 `z=6.90` 代入得 `x=±4.12` → 净宽 `8.24 m`。桥台内缘取 x=±8.0，最小净跨 16.0 m。Crown 处外弧 `z=8.64`（拱券厚 0.74 m），桥面最高点 `z=9.95`（步级铺面以下 0.42 m 为桥面填层底）。
- 烟雨廊桥：桥面顶面二次抛物线 `z=8.02+0.44·(1−(x/12.15)²)`（跨中 8.46，端部 8.02）；桥面板厚 0.24 m，边缘纵梁/横梁再下挂 0.32/0.30 m → 跨中最低木结构底 `8.46−0.56=7.90`。墩内缘 x=±5.68，通航净宽 11.36 m。桥面以下在 x∈[−5.68,+5.68] 无任何横向支撑落到水中（石墩只在 x=±6.6）。
- 虹桥：桥面顶面 `z=2.50+6.90·cos(πx/34)^1.15`（跨中 9.40，端部 2.50）；桥面结构最深 0.44 m（横梁底），故跨中桥底 8.96。两片箱形拱肋中心 y=±3.0，z 从拱脚 3.0 升到跨中 15.80，**全部在桥面之上**，吊杆仅连接拱肋与桥面边梁（y≈±3.0，位于甲板外侧），不进入桥下通航空间。水中无墩。

**画面合理性与“洞内不太黑”**：通济桥拱洞净空 16×7.9 m，仅船顶余量就有 1 m；烟雨廊桥中跨 11.36 m 宽，两侧石墩带分水尖；虹桥为单跨 34 m 过桥式拱。三桥在预览中均以“船后上方 20–30 m、略俯视、暖下午光”机位检查。桥洞内壁使用浅色花岗岩券石（`M_StoneBlock/Warm`）+ 石砌拱腹，并在预览中加一盏低位暖色补光（`ArchBounce`，仅预览，不导出），保证拱腹券石纹理可读。

---

## 2. 各桥尺寸 / 构图 / 拼装规则

### 2.1 通济桥 `TongjiBridge`（单孔高拱石桥）
- **规模**：全长 **32.48 m**（x=±16.24，含两端 4 级桥头石阶）；桥面步道宽 **6.4 m**（y=±3.2），栏板/望柱外缘约 6.62 m；桥头平台宽 **8.6 m**（x=12.8…15.0，顶 z=1.72）；最高点 **11.48 m**（望柱宝珠顶），桥面拱顶 **9.95 m**（z=9.95），桥面两端 1.65 m。石券厚 0.74 m、每环 **19 块券石**（两侧共 38 块，交替凸出 0.035–0.09 m，中央龙门石凸出 0.27 m）。石阶每侧 **45 级**（踏步高自 0.18 m 渐变，近顶为长条缓步），全部为 `BR_StoneStep` 实例按轮廓线 `z(x)=1.65+8.30·cos(π|x|/25.6)^1.13` 自动排布。
- **构件拼装**：`BR_StoneStep`×弧形/桥头台阶（106 实例） · `BR_ArchVoussoir`×38（19/环×2 面，3 种石色交替） · `BR_Post`×26 · `BR_BalusterPanel`×24（沿台阶踏面取高、随坡弦向旋转，菱形抱鼓/云纹浮雕在两侧面） · `BR_Cutwater` 造型的桥台分水尖由石砌桥台体 + 低水位苔石基座（`M_StoneMossy`，水线带 0.9 m）呈现（桥台体 8.0→12.8 m，内侧为通航面） · `BR_StoneLion`×4（桥头四角，朝外 35°） · `BR_StoneLantern`×4（四角，四向暖光石窗） · `BR_Plaque_Tongji`×2（拱顶上方龙门石位置，正反两面，2.52×0.82 m「通济桥」） · `BR_Stele_Tongji`×1（东桥头南侧，碑文「通济桥」+ 篆刻小字，赑屃座）。
- **苔藓水渍**：石阶/望柱/栏板用花岗岩 `stone_block`（暖/冷两版）；拱腹与券石用同一套石纹；桥台、分水尖、水线带用 `stone_mossy`（绿苔砌块）与苔石基座；拱腹为 7 条纵向券石带（交替内凹 0.022 m，呈现砌缝）+ 18 道横向石缝压条。
- **拼装脚本**：`tools/blender/bridges/bridge_kit.py::build_tongji()`（轮廓函数 `tongji_profile`、拱券极坐标布石、按 `tread_z()` 取踏步顶面、弦向 `basis()` 放栏板）。

### 2.2 烟雨廊桥 `YanyuBridge`（石墩木构廊桥）
- **规模**：全长 **39.34 m**（x=±19.67，含两端石阶）；廊屋柱列 x=−11…+11（**12 柱位 / 11 开间**，开间 2.0 m，柱距 y=±2.85），屋面 **12 个瓦跨**=24 m 长、檐口宽 **9.1 m**（y=±4.55），屋脊顶 **13.52 m**，脊饰翘角最高 **14.52 m**；桥面木甲板长 24.3 m、宽 **7.0 m**（y=±3.5）；桥面中 8.46 m、端 8.02 m。石墩 2 座：中心 x=±6.6，平面 1.84×3.30 m + 两端分水尖（`BR_Cutwater` 实例，伸入水中 2.2 m，尖高 1.1 m、背高 2.95 m）；墩帽、叠涩挑梁；石墩基座至 z=−1.15（水下），水线苔石。**石阶 32 级/侧**（级高 0.2194 m、踏面 0.21 m，宽 3.2 m），两侧带斜石栏墙、望柱、抱鼓石（`BR_Post` 实例）与落地灯笼柱（`BR_LanternPost`×4，在两岸桥头）。
- **构件拼装**：`BR_CorridorColumn`×24（12 柱位×2 侧，柱高按桥面弧度统一到 z=11.20 的柱顶线）· `BR_TimberFrame`×12（抬梁+穿枋混合排架：额枋、脊檩、金檩、檐檩、瓜柱、蜀柱）· `BR_RoofTileBay`×12（每跨 2.0 m，凹曲灰瓦坡面、筒瓦肋、瓦当、封檐板、木望板）· `BR_RoofRidge`×12（正脊滚瓦+金色脊钉）· `BR_RoofFinial`×10（两端脊饰 + 四角翘角）· `BR_GablePanel`×2（山花板+木条）· `BR_Meirenkao`×22（11 开间×2 侧，美人靠，外倾 0.56 rad 靠背 + 9 根靠条）· `BR_Lantern`×24（檐下红绸灯笼，每柱位/侧 1 只，金口/流苏/8 道灯骨）· `BR_Plaque_Yanyu`×4（长边檐下正反 3.10×0.86 m「烟雨廊桥」，山花面各 1 块 0.72×）· 侧木栏杆（`YanyuSideRails`，每开间 8 根小柱 + 扶手，位于美人靠外侧）。
- **拼装脚本**：`bridge_kit.py::build_yanyu()`（`yanyu_profile` 决定柱高/梁底；屋顶基线统一为 z=11.53，柱顶 11.20 → 屋面水平不随桥面起伏；桥面以下木纵梁/横梁按每跨弦向排布）。

### 2.3 虹桥 `Hongqiao`（朱红钢拱人行桥）
- **规模**：全长 **42.64 m**（x=±21.32，含桥头 7 级石阶与平台）；桥面宽 **5.2 m**、外包（两片拱肋中心 y=±3.0，肋宽 0.58）**6.82 m**；拱肋半跨 17.0 m（**34 m 跨**），拱脚中心 z=3.0，跨中中心 z=15.80，肋顶 **16.25 m**，含横撑/节点总高 **16.55 m**；桥面中 9.40 m、端 2.50 m（二次余弦微拱）；桥头平台/石阶落在 z=2.50→1.0 的岸上，混凝土锚座 + 红色钢锚板 + 地脚螺栓。
- **构件拼装**：`BR_SteelRibSegment`×32（16 段/侧，随抛物线 `z=3.0+12.8·(1−(x/17)²)` 弦向定位；箱形截面 0.58×0.80 m，翼缘、腹板、拼接盖板、螺栓、铆钉）· `BR_HangerRod`×24（12 对吊杆，y=±3.0，带上下叉耳、销轴、花篮螺栓；按实际弦长沿 Z 缩放）· `BR_SteelNode`×48（肋下吊点 + 桥面吊点，每处 1 个节点板）· `BR_CrossBrace`×5（x=−13.5/−8.2/0/+8.2/+13.5 的横撑，X 形圆管 + 黄铜环）· `BR_DeckSegment_Steel`×17（2.0 m 长/段：柚木桥面板、红色边纵梁、横梁、拼接钢条）· `BR_RailBay`×34（17 跨×2 侧，97 根 φ32 栏杆 + 暖白 LED 灯带）· `BR_RailPost`×36（18 个栏杆立柱位置×2 侧，黄铜球头）· `BR_LightTube`×66（拱肋外缘随拱弧的暖色 LED 线条 ×32 + 桥面边梁下沿 ×34）· `BR_Plaque_Hongqiao`×1（2.1 m 直径双面圆牌「虹桥 HONGQIAO」，悬于拱顶横撑之下，正反可读）· `BR_LanternPost`×4（桥头四角红灯笼柱，双灯笼）· 吊杆外伸牛腿（`HongqiaoOutriggers`，连接桥面边梁与吊杆脚）。
- **拼装脚本**：`bridge_kit.py::build_hongqiao()`（`hongqiao_rib()` / `hongqiao_rib_slope()` 控制拱肋弦向变换；`hongqiao_deck()` 控制桥面分段；`basis()` 保证局部 X 始终为切线）。

---

## 3. 套件清单（`public/models/bridges/kit/`，30 件）

每个套件 GLB 为**单一部件**（根空节点 = 部件名，原点按下方轴心约定），可直接在 UE 中重复摆放，也可由 `bridge_kit.py` 的生成函数带参数重建（组装示例中重复件均由这些生成函数实例化；单件 GLB 为默认参数的规范版本）。所有尺寸单位米，Z 向上（Blender 坐标）。

| 套件 GLB | 轴心 | 尺寸 / 用途 | 三角面 | 大小 |
|---|---|---|---:|---:|
| `BR_StoneStep` | bottom centre of tread | 1.0 x 6.4 x 0.30 m tread, nosing lip; scale X/Y per stair run | 24 | 109 KB |
| `BR_ArchVoussoir` | centre of intrados face | chord 1.0, radial 0.74, ring depth 0.70; +X tangent, +Z radial | 12 | 55 KB |
| `BR_PierBlock` | bottom centre | 1.8 x 3.2 x 0.68 m ashlar course | 24 | 56 KB |
| `BR_AbutmentBlock` | bottom centre | 2.0 x 0.8 x 0.70 m abutment/quay block | 12 | 223 KB |
| `BR_Cutwater` | bottom centre of back face; nose +Y | L 2.2, W 1.8, H 2.9, tip H 1.1 | 64 | 215 KB |
| `BR_BalusterPanel` | bottom centre | 2.0 x 0.82 m panel between posts, diamond boss both faces | 244 | 71 KB |
| `BR_Post` | bottom centre | 0.38 sq x 1.46 m, lotus-bud finial | 292 | 75 KB |
| `BR_StoneLion` | bottom centre; faces -Y | 1.04 x 1.30 x ~2.45 m guardian lion on pedestal | 4,056 | 409 KB |
| `BR_StoneLantern` | bottom centre | 0.62 sq x 2.22 m, four warm emissive windows | 312 | 77 KB |
| `BR_CorridorColumn` | bottom centre of plinth | 2.9 m timber post on stone drum plinth, 雀替 brackets | 180 | 70 KB |
| `BR_TimberFrame` | column-top line centre (z=0) | 2.0 m bay bent, 7.36 m wide, rafters + king post + purlins; ridge +1.62 | 168 | 69 KB |
| `BR_RoofTileBay` | z=0 at top-plate; x centred | 2.0 m wide bay, 9.1 m across eaves, concave grey-tile slope, 筒瓦 rows, 瓦当 ends | 1,376 | 281 KB |
| `BR_RoofRidge` | centre line, z=0 at roof apex | 2.0 m ridge roll with crest and gold studs | 252 | 21 KB |
| `BR_RoofFinial` | base centre, curls +X | ~1.1 m upturned horn (翘角) | 268 | 21 KB |
| `BR_GablePanel` | bottom centre; faces +/-X | 6.6 m x 1.62 m timber gable infill | 158 | 164 KB |
| `BR_Meirenkao` | bottom centre; seat faces -Y | 1.64 m bench, leaning spindle backrest | 416 | 183 KB |
| `BR_Lantern` | hanging point at top (z=0) | 0.49 m dia x 1.12 m drop red silk lantern | 720 | 54 KB |
| `BR_LanternPost` | bottom centre | 0.56 sq x 3.46 m red steel post with two lanterns | 2,212 | 212 KB |
| `BR_SteelRibSegment` | segment centre (x tangent, z depth) | 2.0 x 0.58 x 0.80 m box rib, flanges, splice plates, riveted | 508 | 35 KB |
| `BR_HangerRod` | top pin centre (z=0); hangs -Z | 3.0 m hanger, clevises, turnbuckle, pins; scale Z for chord | 284 | 20 KB |
| `BR_SteelNode` | centre; plates face +/-Y | 0.76 x 0.68 m bolted gusset with 6 bolts + knuckle pin | 196 | 17 KB |
| `BR_CrossBrace` | midpoint between ribs at rib centreline | 6.0 m wide X-brace with brass ring; spans Y | 692 | 50 KB |
| `BR_RailBay` | bottom centre; spans X | 2.0 m bay: handrail, 2 rails, 7 balusters, warm LED strip | 192 | 16 KB |
| `BR_RailPost` | bottom centre | 0.22 sq x 1.40 m newel with brass ball | 136 | 13 KB |
| `BR_DeckSegment_Steel` | deck TOP centre; structure below | 2.0 x 5.2 m teak plank deck on red steel stringers | 192 | 112 KB |
| `BR_LightTube` | centre; runs X | 2.0 m linear warm LED tube with clips | 52 | 6 KB |
| `BR_Plaque_Tongji` | centre; face -Y | 2.52 x 0.82 m plaque 「通济桥」 | 318 | 103 KB |
| `BR_Plaque_Yanyu` | centre; face -Y | 3.10 x 0.86 m plaque 「烟雨廊桥」 | 318 | 101 KB |
| `BR_Plaque_Hongqiao` | centre; double sided | 2.1 m dia roundel 「虹桥」 | 1,028 | 129 KB |
| `BR_Stele_Tongji` | bottom centre; face -Y | 1.55 x 1.18 x 2.86 m inscribed stele on bixi plinth | 1,122 | 217 KB |

> 每个部件的精确包围盒、材质槽、顶点数见 `tools/blender/bridges/kit_index.json`。套件 GLB 用 512 px 贴图（匾额/石碑 512 px 长边），组装 GLB 用 1024 px 贴图；两者材质槽**同名同结构**（`M_*`），可互换。

---

## 4. 材质、贴图与来源许可

**材质槽（28 个，全部 Principled BSDF → glTF PBR metallic-roughness）**：
- CC0 石/木/瓦：`M_StoneAshlar`（山石乱砌，桥台/桥身）· `M_StoneMossy`（苔石，分水尖/水线）· `M_StoneBlock` / `M_StoneBlockWarm`（规范条石，券石/栏板/台阶）· `M_Paving`（青石铺地）· `M_RoofTile`（黛瓦）· `M_WoodTeak`（柚木/美人靠/钢桥面）· `M_WoodDark`（深色梁柱/廊架）
- 素色 PBR 金属/石/木：`M_StoneTrim` · `M_GraniteDark` · `M_Moss` · `M_RedPaint`（朱红钢，带清漆层）· `M_RedPaintDark` · `M_RedGloss` · `M_SteelDark` · `M_SteelGalv` · `M_Brass` · `M_Gold` · `M_CeramicDark`（脊瓦/翘角）· `M_Tassel` · `M_DarkIron` · `M_BronzePatina`
- 自发光：`M_LanternRed`（红绸灯笼，强度 2.2）· `M_GlowWarm`（石灯笼窗/灯带，强度 9.0）· `M_GlowSoft`（备用柔光）
- 文字/图像：`M_PlaqueTongji` · `M_PlaqueYanyu` · `M_RoundelHongqiao` · `M_SteleTongji`（均为 0–1 显式 UV；正面朝 −Y，文字不镜像；背面实例绕 Z 旋转 180° 复读）

**贴图**（`tools/blender/bridges/textures/`，29 张；`textures_kit/` 为其 512 px 精简版）：每套 PBR 为 `base`(sRGB 1024², JPEG q86) + `normal`(OpenGL 法线 1024²，已由 DirectX 翻绿) + `orm`(512²，R=AO/G=Roughness/B=Metallic)；文字匾额为 1280×400 / 1536×420 / 1024² / 640×1024。GLB 内所有贴图内嵌（JPEG），`glb_report.json` 记录每张图的尺寸/字节。

**CC0 来源（Poly Haven，CC0 1.0，读自 `assets/external/textures/`，未改原始文件）**

| 材质/贴图 | 来源 set | 作者 | 许可 | 处理 |
|---|---|---|---|---|
| `stone_ashlar_*`（桥台/桥身） | [Castle Wall Slates](https://polyhaven.com/a/castle_wall_slates) | Rob Tuytel | CC0 1.0 | 2K→1024²，暖灰调，去饱和 0.18，法线翻绿，AO/Rough→ORM 512² |
| `stone_mossy_*`（苔石/分水尖/水线） | [Mossy Stone Wall](https://polyhaven.com/a/mossy_stone_wall) | Amal Kumar | CC0 1.0 | 1K，微暖调，法线翻绿，ORM 512² |
| `paving_*`（桥面/平台铺地） | [Cobblestone Pavement](https://polyhaven.com/a/cobblestone_pavement) | Charlotte Baglioni | CC0 1.0 | 2K→1024²，微冷调，ORM 512² |
| `rooftile_*`（廊桥黛瓦） | [Grey Roof Tiles](https://polyhaven.com/a/grey_roof_tiles) | Rob Tuytel | CC0 1.0 | 2K→1024²，偏蓝灰去黄，法线翻绿 |
| `wood_teak_*`（美人靠/桥面板） | [Brown Planks 03](https://polyhaven.com/a/brown_planks_03) | Rob Tuytel | CC0 1.0 | 2K→1024²，柚木蜜色，法线翻绿 |
| `wood_dark_*`（梁架/廊柱/木基层） | [Dark Planks](https://polyhaven.com/a/dark_planks) | Rob Tuytel | CC0 1.0 | 2K→1024²，栗壳红棕，法线翻绿 |

**自绘/程序化（项目原创，非第三方素材）**：`stone_block_*`、`stone_block_warm_*`（条石砌块，numpy 生成：错缝砌筑、砂浆缝、色差、苔斑；法线由高度场求导、ORM 打包）、`hazard.jpg`（黄黑警示斜纹）、`plaque_tongji.jpg`「通济桥」、`plaque_yanyu.jpg`「烟雨廊桥」、`roundel_hongqiao.jpg`「虹桥 HONGQIAO」、`stele_tongji.jpg` 碑文。字体为 Windows 系统字体（`simkai.ttf` 楷体、`msyhbd.ttc` 微软雅黑 Bold、`impact.ttf`），仅栅格化为贴图、不随项目分发字体文件。来源与许可见 `tools/blender/bridges/texture_sources.json` 与 `make_textures.py` 头部说明。**未使用任何无授权/付费素材；未访问 Fab 下载付费包（本套件全为项目内 CC0 + 自建）**。

---

## 5. 预览（`public/models/bridges/previews/`，1600×900 / Cycles CPU / 48 spp + OIDN，AgX）

| 文件 | 视角 | 内容 |
|---|---|---|
| `tongji_from_canal.png` | 船后上方，机位 (−5.8, −29.6, 4.30)，lens 30 mm，看向 (0.35, 0, 5.25) | 通济桥正面偏左 3/4 + 水面倒影；可见匾额、券石拱圈、望柱栏板、桥头石狮/石灯笼/石碑、岸边石岸与江南民居 |
| `yanyu_from_canal.png` | 机位 (−6.2, −31.5, 5.0)，lens 25 mm | 烟雨廊桥：两石墩+分水尖、11 开间廊屋、灰瓦屋面/脊饰、美人靠、檐下 24 只红灯笼、长边匾额、石阶与桥头灯笼柱 |
| `hongqiao_from_canal.png` | 机位 (−7.8, −37.6, 5.4)，lens 26.5 mm | 虹桥：朱红拱肋+吊杆+横撑、圆牌「虹桥」、木甲板+红栏+LED 灯带、桥头灯笼柱、岸上锚座、水面倒影 |
| `bridge_arches_detail.png` | 三张 800×800 低机位桥洞特写（lens 23–24 mm，船高约 2.4–2.9 m）拼合，附净空标注 | 桥洞/通航净空特写：通济桥拱腹与券石、烟雨廊桥中跨梁底与石墩内缘、虹桥桥底与吊杆节点 |

预览环境（水面、驳岸、江南民居、柳树、HDRI 天空、太阳/补光）为 **preview-only**，在 GLB 导出之后才创建，**不包含在交付 GLB 中**。三桥预览均使用 `assets/external/hdr/canal_afternoon_kloofendal_48d_partly_cloudy_puresky_4k.hdr`（Poly Haven，CC0 1.0）；灯光为暖下午太阳（`toward_sun=(-0.62,-0.52,0.585)`，能量 5.2，色温偏暖）+ 冷色天光补光 + 低位暖色 `ArchBounce`。
自检迭代：每桥先 960×540 / 12 spp 看光（`tools/blender/bridges/_wip/look_*`），再 1600×900 / 48 spp 出图；详细记录见 `tools/blender/bridges/REPORT.md`。

---

## 6. 重建、校验与复现

```powershell
# 0) 贴图（需要 Pillow + numpy；用仓库自带运行时 python）
& $py tools/blender/bridges/make_textures.py
# 1) 套件 + 组装 GLB
& 'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe' --background --factory-startup `
    --python tools/blender/bridges/build_bridges.py -- --mode all --render none
# 2) 预览（hero = 船视角 1600×900，detail = 800×800 特写；或 --render look 出低分辨率定位图）
& '...blender.exe' --background --factory-startup --python tools/blender/bridges/build_bridges.py -- `
    --mode build --render hero --only tongji,yanyu,hongqiao --res 1600x900 --samples 48
& '...blender.exe' --background --factory-startup --python tools/blender/bridges/build_bridges.py -- `
    --mode build --render detail --only tongji,yanyu,hongqiao --res 800x800 --samples 44
# 3) 桥洞特写拼图（用自带 python + Pillow 把 _wip/detail_*.png 合成并加标注）
# 4) 独立 GLB 校验
& $py tools/blender/bridges/verify_glb.py
```

**校验摘要（`tools/blender/bridges/glb_report.json`，由 `verify_glb.py` 解析 GLB 二进制得到）**：
- 文件 33（组装 3 + 套件 30）；总大小 **15,898,568 B ≈ 15.16 MB**（组装 12,637,648 B ≈ 12.05 MB / 套件 3,260,920 B ≈ 3.11 MB）；总三角面 **195,742**（组装 179,914 / 套件 15,828）。
- 每个文件**单一根节点**且节点名 = 文件名（`TongjiBridge` / `YanyuBridge` / `Hongqiao` / `BR_*`）；无相机、无灯光（`KHR_lights_punctual` 不在 `extensionsUsed`）、无动画/蒙皮。
- 所有图片内嵌（JPEG，bufferView）；PBR 贴图为 1024² base/normal + 512² ORM，匾额/石碑为 1280×400、1536×420、1024²、640×1024（组装）与对应 512 px 长边（套件）；所有材质均为 PBR（baseColor/normal/metallicRoughness/emissive 绑定按设计）；文件均 < 25 MB。
- `issues = {}`（0 个问题）。`YanyuBridge`、`Hongqiao` 的 root 下节点全部为 `asm` 生成并父子挂在根元空节点下，局部矩阵 = 世界矩阵（根为单位矩阵）。

---

## 7. 建议 UE 摆放与已知事项

1. **导入**：以 glTF 2.0 导入 Interchange（或 Datasmith），勾选 Y-up 转换、材质/贴图导入；导入后根节点 `TongjiBridge`/`YanyuBridge`/`Hongqiao` 放在运河水面处（根原点 = 跨中水线 z=0）。桥沿 X 横跨，船沿 +Y（UE 里的前向若为 +X，请将桥绕 Z 旋转 90° 使桥沿 Y 横跨，保持一致即可）。
2. **航道**：三桥中心线在 x=0；船（宽 5.5 m、水线以上高 6.9 m）沿 x≈0 中线行驶。通济桥建议保持 |x|≤2.5 m 的横向偏差（净宽 8.24 m 的包络在 z=6.9 m 处）；烟雨廊桥保持 |x|≤2.5 m（净宽 11.36 m）；虹桥余量最大。GLB 本身不含碰撞体：请在 UE 里对桥体/石墩/桥台加简单碰撞（桥洞可留空），并在水下设置“船不触底”的通行区域。
3. **水线/岸线**：三桥 GLB 的 Z 最低点约 −1.2…−1.9 m 为桥台/墩/分水尖的水下部分，需要水面材质/水体遮住；岸顶基准为 z=1.0 m（预览中的驳岸即按此放置）。通济桥桥台占 x=±(8.0…12.8)，烟雨廊桥桥台占 x=±(11.15…12.65)，虹桥锚座在 x=±17.05。若项目的运河河床/驳岸与此不同，请保持“水面 z=0、岸顶 z≈1.0–1.2”的局部基准或整体缩放桥体（但需重新核对净空）。
4. **烟雨廊桥/虹桥的全长**：任务建议廊桥 28–34 m、虹桥 32–40 m；为了保证“廊屋/桥面在 6.9 m 船顶之上且两端落到 z≈1 m 的岸面”，本套件把 **廊桥主跨两墩间距 11.36 m、廊屋 22 m、屋面 24 m** 做主体，另加了两端石阶（每侧 6.72 m，32 级）使总长达 39.34 m；虹桥拱 34 m、桥面 34 m，另加 7 级桥头台阶达 42.64 m。若关卡通道宽度必须控制在 34 m 内，可隐藏/不导出两端石阶对象（`StairStep_*` / `StairCheek*` / `Approach*`）并改用自建坡道，或整体缩放到目标宽度后按上表重新核算净空（**不建议缩放，因船高是硬约束**）。
5. **两套材质槽是分开的**：`M_*`（桥梁）与 `LOG_*` 所属的 `M_*`（物流）命名空间独立，避免冲突；同名套件部件均以 `BR_` / `LOG_` 前缀区分。
6. **贴图尺寸**：组装 GLB 使用 1024² base/normal + 512² ORM；如需更小内存，可在 UE 里把非招牌贴图压到 512；招牌/匾额请保持 1024 以上以保清晰。
7. **自发光**：灯笼/石灯/灯带/红绸等使用 `KHR_materials_emissive_strength`；在下午场景中强度适中（灯笼 2.2、石灯窗 9.0、灯带 9.0）。UE 里可按 Lumen 曝光再调（建议 Emissive 乘数 0.5–2×）。
8. **预览非交付内容**：预览里的水面、岸、民居、树、天空、人物/船均不在 GLB 内；`previews/` 为 Cycles 渲染图，仅用于看型/看净空，不可当贴图使用。
9. **未做 LOD / 碰撞 / UV 打包**：三桥为“组装示例”级别，单一 LOD；如需 LOD，可对套件实例分组减面（石狮、灯笼、屋顶筒瓦为面数大头）。
10. **许可**：贴图 CC0（Poly Haven）+ 项目自绘文字/程序化石纹；字体为系统字体仅栅格化使用。详见 `tools/blender/bridges/texture_sources.json` 与 `REPORT.md`。
