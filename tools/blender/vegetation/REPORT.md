# 江南植被资产包 · 制作报告（REPORT）

> 项目：《山海之间》美术重制 · 任务：task-5 江南植被 Blender 资产包（含方向更新：外部 CC0 调研 + PCG 套件化）
> 作者：vegetation（subagent） · 日期：2026-12-20 · 环境：Windows / Blender 4.5.10 LTS / Pillow 12.3 + numpy 2.3
> 交付目录：`public/models/vegetation/`（资产与预览） · 源与报告：`tools/blender/vegetation/`
> 配套文档：`public/models/vegetation/MANIFEST.md`（清单、用法、实例量、校验）

---

## 0. 交付摘要

| 项 | 结果 |
|---|---|
| 完整植株/地被 GLB | **12 / 12**：`pine fir maple ginkgo camphor willow bamboo shrub grass reeds flowers rock` |
| 可复用 PCG 套件 GLB | **21 个**（`kit/`）：树干模块 ×6、分枝模块 ×4、竹竿模块 ×1、叶片簇卡片组 ×8、苔石散件 ×2 |
| 三角面 | 品种合计 **52,693**（树 5,316–9,811 / 棵，均在 4k–12k）；套件合计 4,387；**总计 57,080** |
| 体积 | 品种 **10.66 MB** + 套件 **2.50 MB** = **13.16 MB**（≤ 14 MB 预算；最大单文件 willow.glb 1.78 MB） |
| 贴图 | 全部内嵌 GLB：叶片 RGBA PNG 1024²（willow 1023×1024）×11；树皮 512² JPEG ×6 + 灌木 256²；苔石 512² JPEG；竹竿 256² JPEG；套件卡片 384² RGBA PNG ×8 |
| 外部素材 | Poly Haven **CC0** 10 张 1K JPG（其中 7 张参与树皮/苔石合成并内嵌 GLB，3 张仅预览地面）；模型类外部资产经评估未直接采用（理由见 §1）；无付费/无授权素材 |
| 校验 | `validate_glb.py` 独立解析 33 个 GLB：**全部 PASS**（`validation.json`） |
| 预览 | `previews/lineup.png`、`previews/forest_truck.png`、`previews/canal_willow.png`（Cycles CPU、1600×900、56 spp + OIDN，由**导出的 GLB 重新导入**渲染）+ 附赠 `previews/kit_overview.png`（套件总览，48 spp） |

---

## 1. 外部资产调研（先查可复用资源，再决定自建/采用）

调研方式：直接请求各站公开 API 与下载地址（`api.polyhaven.com/assets?t=models|textures`、`api.polyhaven.com/files/<id>`、`api.polyhaven.com/info/<id>`、`ambientcg.com/api/v2/full_json`），并实际下载所用贴图（脚本 `fetch_cc0.py`，结果 `cc0_sources.json`）。

### 1.1 实际采用的 CC0 贴图（Poly Haven，许可 CC0 1.0 Universal）
来源页格式 `https://polyhaven.com/a/<id>`；下载地址格式 `https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/<id>/<id>_diff_1k.jpg`。

| 资产 id | 名称 | 1K 大小 | 在资产包中的用途 |
|---|---|---|---|
| `chinese_cedar_bark` | Chinese Cedar Bark | 718 KB | 杉木树皮 `bark_fir.jpg` 底纹（纤维状红褐树皮，最贴题）；银杏 `bark_ginkgo.jpg` 的细节层（低权重） |
| `bark_willow` | Bark Willow | 761 KB | 垂柳树皮 `bark_willow.jpg`（深纵裂） |
| `chinese_hackberry_bark` | Chinese Hackberry Bark | 1432 KB | 香樟树皮 `bark_camphor.jpg`（灰褐 + 地衣斑） |
| `bark_brown_02` | Bark Brown 02 | 644 KB | 秋枫 `bark_maple.jpg`、灌木 `bark_shrub.jpg` 底纹 |
| `bark_platanus` | Bark Platanus | 885 KB | 马尾松 `bark_pine.jpg` 鳞片状底纹（旋转 90° 后合成） |
| `mossy_rock` | Mossy Rock | 1098 KB | 苔石 `rock_moss.jpg` 主底纹（悬铃木/苔石照片取青灰+苔绿） |
| `lichen_rock` | Lichen Rock | 1045 KB | 苔石地衣亮斑调色层、驳岸/桥石（仅预览） |
| `forest_ground_04` | Forest Ground 04 | 1087 KB | **仅预览** `forest_truck.png` 林地地表 |
| `brown_mud_leaves_01` | Brown Mud Leaves 01 | 1178 KB | **仅预览** `canal_willow.png` 河岸泥土 |
| `grass_path_2` | Grass Path 2 | 699 KB | **仅预览** 林间土路（`forest_truck.png`） |

- 采用方式：**不直接贴图**；`gen_textures.py::make_bark/gen_rock` 把 CC0 照片亮度/色度重映射到本包自定色板，混入自绘程序化裂纹（ridged fbm）、细纹、地衣、苔藓斑块，再降采样 512²（灌木 256²）以 JPEG q86–88 写入 GLB。源文件与合成结果均在 `textures/cc0/`、`textures/bark_*.jpg`、`textures/rock_moss.jpg`，可复现。
- 校验和（SHA-256 前 16 位，完整值见 `cc0_sources.json`）：chinese_cedar_bark `…`、bark_willow `…`、chinese_hackberry_bark `dea0ece8e153a614`、bark_brown_02 `920fa0bed0c9d78c`、bark_platanus `4e302eeb6a66d508`、mossy_rock `4dbf37f1b0465c9c`、lichen_rock `780128a5757920a7`、forest_ground_04 `50a4dda30875020c`、brown_mud_leaves_01 `c598c555f13cd532`、grass_path_2 `7f30b163739435c1`（其余见 JSON）。

### 1.2 评估后**未直接采用**的模型/贴图

| 来源 | 候选 | 实测数据 | 许可 | 结论 |
|---|---|---|---|---|
| Poly Haven 模型 | `fir_tree_01` | **7,853,731 tris**，尺寸约 26.7×19.3×6.5 m | CC0 | 面数超单棵预算（4k–12k）约 650 倍；非杉木/江南形态 → 不采用；其树皮照片（chinese_cedar_bark）已用 |
| Poly Haven 模型 | `island_tree_01 / 02 / 03` | 3.73M / 1.76M / 4.76M tris | CC0 | 海岛阔叶扫描树，面数过高、非江南树种 → 不采用 |
| Poly Haven 模型 | `jacaranda_tree` | 312,356 tris，约 24×20×18 m | CC0 | 蓝花楹，体量与季相不符；312k tris 仍高于整棵预算 → 不采用 |
| Poly Haven 模型 | `boulder_01` | 123,976 tris | CC0 | 面数过高；本包自建 1,920 tris 苔石 + CC0 苔石贴图 → 不采用 |
| Poly Haven 模型 | `moss_01`（246k）、`grass_medium_01`（1.6M）、`fern_02`（6k）、`fir_sapling` | 见 info API | CC0 | 与已建草丛/灌木功能重叠或面数过高 → 不采用 |
| ambientCG | Bark001–016、Rock064、Moss002、Ground037 等（CC0） | API 查询有 16 个树皮、多个苔石/苔藓材质 | CC0 | 优质后备；Poly Haven 有中国杉/柳/朴树皮更贴题，故树皮选 Poly Haven；未额外下载 ambientCG 文件 |
| FAB / Quixel Megascans | 免费区树木（如 Megascans Trees 等） | `fab.com/channels/quixel-megascans` 返回 404；需 Epic 账号交互登录，无公开直链可脚本化获取 | Fab Standard License / Epic 生态（非 CC0，非全用途自由再分发） | 不适合把资产本体打包进仓库；也不兼容非 UE 引擎用途；本包不依赖。**建议**：UE 端如需 Megascans 近景植被可在 Fab 免费区自行领取（用户/项目级授权），与本案 kit 并用；REPORT 仅记录、不纳入交付 |
| Poly Haven 贴图 其他 | `bark_willow_02`、`bark_brown_01`、`bark_bluegum`、`eucalyptus_bark`、`fever_tree_bark` 等 | API 可下载 | CC0 | 备选未用（bark_willow 已够用） |

**结论**：外部模型（无论 CC0 扫描还是 Fab 免费）在面数/风格/许可分发上与"单棵 4k–12k tris、江南树种、可控体积"的目标不匹配；因此**几何全部自建**，**树皮/苔石底纹改用 CC0 照片**，叶片图集（无合适 CC0 江南叶簇 alpha 素材）保持原创手绘。所有非 CC0 资产零使用。

---

## 2. 自建管线（可复现）

```
fetch_cc0.py        → textures/cc0/*.jpg（Poly Haven CC0 1K 底纹，10 张）
texlib.py           → Cell（超采样 RGBA 画布/多边形/线/叶形/叶片/草叶）、tileable value-noise/fbm/smoothstep
gen_textures.py     → 11 张叶片图集(PNG RGBA 1024²) + 7 张 bark/rock/culm(JPEG) + kit384/ + preview_lawn.jpg + _contact_sheet.png
build_vegetation.py → 12 个品种 GLB：MB 网格构建器（tube/card/boulder）→ Principled 材质（Alpha = Image.Alpha → Math GREATER_THAN cutoff）
                      → glTF 导出（GLB、Y-up、仅选中对象）→ patch_glb() 强制 alphaMode=MASK/alphaCutoff/doubleSided/REPEAT → build_stats.json
build_kit.py        → 复用 build_vegetation 的 MB/材质/导出，生成 kind/ 21 个模块 → kit_stats.json
validate_glb.py     → 纯 Python 独立解析 GLB（JSON+BIN chunk、accessor min/max、图片头尺寸、mime、material…）→ validation.json
render_previews.py  → 仅作预览的 Blender 场景：导入 public/models/vegetation/**.glb，实例化摆放，Cycles CPU 渲染（软 alpha、Nishita+太阳+补光）
label_lineup.py     → Pillow 给 lineup 加中文图注
```

### 2.1 网格构建（`build_vegetation.py`）
- **`add_tube`**：沿折线做平行输运标架扫掠；每圈 `sides` 顶点；支持变半径、u 向重复圈数、v 向实际长度比例、径向棱脊/凹槽 `lobe·cos(nθ+φ+0.9v)`（板根/老干感）、末端封口；返回 UV：u 环绕树干、v 沿枝长，使 512² 树皮自然贴附。
- **`add_trunk`**：Catmull-Rom 控制点 → 中心线；半径 `r_top+(r_base-r_top)(1-t)^p` × 根部裙边 `1+flare·e^(-s/0.5)`。
- **`add_roots`**：4–6 条根从干基斜插入土（端点 z≈0.03），防"插在土上"感；有些树根可见于地面（松/樟/柳更明显）。
- **`add_card` / `leaf_card`**：弯曲/折叠叶片卡——`cols×rows` 网格（多数 `2×2`=8 tris；松/柳/草/芦苇等按枝/帘长度用 `2×1`、`2×3`、`3×2`、`2×4`）；沿法线方向 `cup`（横向 V 折）与 `arch`（纵向拱弯）+ 柳条 `sway·sin(...)` 横摆，顶点法线平滑 → 叶片受光有起伏；UV 精确映射到图集 cell。
- **`add_boulder`**：bmesh icosphere（subdiv 3/4）+ `mathutils.noise` 多频位移（1.35/3.1/7.3 频），底部裁平贴地（minY=0）；三向（cube）UV 投影对齐 1.45–1.5 m 铺贴的苔石贴图。
- **`grow`**：以仰角关键帧 + 方位角 + 微扰积分出枝条折线（先上扬后平展/下垂、拱形垂柳枝等）；`sample_path` 按弧长取样供着叶。
- **`MB`**：累积顶点/面/逐 loop UV/材质索引/平滑标记，一次 `from_pydata` + `foreach_set` 构建 mesh；记录 tris/cards/tubes。

### 2.2 叶片图集（`gen_textures.py` + `texlib.py`）
- 每张图集 2×2 格（垂柳 3 列 × 1024 高）各为独立变体；每格 2× 超采样（1024/2048px 画布）绘制后用 LANCZOS 下采样，alpha 边缘柔化并截断灰度 <12 的杂边；**RGB 在所有透明区填为该格背景叶色** → mipmap/过滤不产生黑边。
- 叶形：椭圆/卵形（樟、灌木）、披针（竹）、细长柳叶、羽状杉叶（主轴 + 两侧前倾针叶 + 4 亚枝）、松针小枝（主枝 + 8 侧枝 + 每节 3–5 根成束针叶、两层明暗）、掌状枫叶（极坐标 7 裂 + 锯齿 + 5 主脉 + 侧脉）、银杏扇叶（±54° 扇、中央缺口、二歧叶脉）。
- 每叶两色面（受光半叶亮色/背光半叶暗色）+ 叶脉 + 深色描边 + 叶面高光条（樟/灌木）；每叶随机微色差；每格按图集配色方案（如枫 4 套：橙红/赤红/琥珀/绯红；银杏 4 套：金/琥珀/黄绿/亮金）绘制，均带暗叶在后、亮叶在前的层次。
- 草丛/芦苇/野花为整丛图集格（4 变体）：草叶分段渐变（根暗→中绿→梢黄绿/枯黄）+ 叶脉 + 高光；芦苇含香蒲棒（旋转椭圆 + 高光条 + 尖刺）、芦花（54 束贝塞尔细丝）、纯叶与混生；野花为基生叶 + 茎 + 9/12/5/6 瓣花冠（黄/白/淡紫/粉，花心与瓣脉）。
- 树皮/苔石：见 §1.1；`bamboo_culm.jpg` 为单节可重复条带（上下节环暗带 + 白粉环 + 纵向色差 + 斑点）。

### 2.3 材质与导出
- 叶片：Principled BSDF；BaseColor ← 图集 RGB；Alpha ← `Math(GREATER_THAN, cutoff)` ← 图集 Alpha（该节点图正是 Blender glTF 导出器识别 `alphaMode=MASK/alphaCutoff` 的模式）；Roughness 0.62–0.78（樟 0.62、草/芦苇 0.78），Specular 0.12–0.22；`use_backface_culling=False`。
- 树皮/石/竹竿：Principled + 贴图；Roughness 0.86–0.92（竹竿 0.45、苔石 0.88），Specular ≈0.22；`use_backface_culling=True`。
- 导出后 `patch_glb()` 直接重写 GLB JSON：叶片材质强制 `alphaMode:"MASK"`、`alphaCutoff`、`doubleSided:true`；非叶片 `doubleSided:false`；sampler `REPEAT` + 线性 mip 过滤；使结果不依赖导出器版本行为。

### 2.4 套件（`build_kit.py`）
统一约定见 `MANIFEST.md §4`：树干/竹竿/苔石轴心=底部中心、沿 +Y；分枝轴心=着生点、沿 +Y；叶片卡轴心=底边中心（垂柳=顶部挂点、向下 3 m）；树皮/竹竿/石材质名与完整树一致以便 UE 自动合并；卡片组材质 `Kit_Leaf_*` 用 384² 降采样图集，避免与完整树 1024² 材质冲突。每张卡是独立 mesh 对象（`LeafCard_<Type>_A…D`），便于拆成 UE Static Mesh。

---

## 3. 品种设计与面数/贴图/尺度

详细数值表见 `MANIFEST.md §2`，本文只摘设计要点与取舍：

| 品种 | 高度×冠幅(m) | tris / 卡数 / 管数 | 关键设计 | 贴图 |
|---|---|---|---|---|
| 马尾松 | 10.13 × 9.89 | 9,811 / 469 / 117 | 9 主枝由低到高渐短、上扬→平展，3–4 侧枝 + 2 小枝，梢端 3–5 卡成云片；5 条板根 | bark_pine CC0 鳞皮；pine 1024²（8 侧枝、成束针叶） |
| 杉木/柳杉 | 12.48 × 6.52 | 6,186 / 632 / 83 | 14 层不规则轮生（每层 5–6 枝），每枝 4–10 张羽状卡绕枝轴展开并随枝下垂；顶梢 12 卡 | bark_fir CC0 杉皮；fir 1024²（羽状小枝 4 亚枝） |
| 秋枫/红枫 | 8.01 × 7.89 | 5,316 / 324 / 53 | 短干 2.6 m → 5 大主枝杯状；三级枝；外层/内层径向偏置朝外，324 卡；四套秋色混合 | bark_maple CC0；maple 1024²（掌状 5–7 裂，4 色套） |
| 银杏 | 9.89 × 6.25 | 6,600 / 405 / 102 | 中央干 17 层斜上短枝，短枝簇生扇形叶卡 + 30 张椭球壳层补卡，椭圆-圆锥金冠 | bark_ginkgo CC0；ginkgo 1024²（扇形叶 4 色套） |
| 香樟 | 8.65 × 8.41 | 7,225 / 430 / 75 | 粗干（r≈0.36 m 基部）+ 5 大主枝 + 3 内膛直立枝 + 三级枝；62 张壳层补卡使俯视圆润无洞 | bark_camphor CC0 灰皮地衣；camphor 1024²（油亮椭圆叶 4 套） |
| 垂柳 | 8.88 × 8.39 | 7,373 / 326 / 52 | 斜干 12°，5 拱垂大枝 + 10 上升枝（每枝带 1 垂侧枝）+ 4 垂侧枝/大枝；326 张长帘卡（0.66–0.98 m 宽 × 0.9–4.6 m 长，横摆/拱弯），外圈垂条离地 1.0–2.2 m，顶部 16 张"垂帘盖" | bark_willow CC0 深裂；willow 1023×1024（3 条垂帘变体，每格 250+ 叶） |
| 竹丛 | 7.58 × 3.48 | 6,498 / 243 / 93 | 7 竿（5–36 cm 基位散布，3 节环/节间 ×9–11 节）；竿上部 45% 抽 1–2 枝 + 侧小枝；243 张朝上外展的扇叶卡；可见竿节 | bamboo_culm 256² 条带；bamboo 1024²（叶扇 4 格） |
| 灌木丛 | 1.37 × 1.83 | 1,236 / 114 / 9 | 9 丛生枝 + 36 枝上卡 + 78 壳层卡；1.37 m 绿篱球 | bark_shrub 256²；shrub 1024²（小卵叶密簇 4 套） |
| 草丛 | 0.49 × 0.59 | 96 / 6 / 0 | 6 张 2×4 弯折卡（4 大 2 小）构成草丛；含穗/枯叶变体 | grass 1024²（4 丛：素/穗/茂/疏） |
| 芦苇/菖蒲 | 1.80 × 1.41 | 324 / 15 / 0 | 12 张围合高卡 + 3 内芯卡；香蒲棒/芦花/纯叶/混生 4 格 | reeds 1024² |
| 野花小丛 | 0.40 × 0.55 | 108 / 6 / 0 | 6 张放射卡（朝外），黄/白/淡紫/混色 | flowers 1024² |
| 苔石组 | 1.14 × 1.88 | 1,920 / 0 / 0 | 主石 4 级细分 1,280 tris + 两伴石各 320；多频位移；平底 | rock_moss 512²（CC0 mossy_rock+lichen_rock 重调 + 裂/苔/地衣） |

预算权衡：松/樟/柳为近景主力给足 7–10k tris；杉 6.2k（卡片多但单卡 4 tris）；枫/银杏 5.3–6.6k；竹 6.5k；地被 96–324 tris 以便大规模实例。总 tris 57,080（含套件），略高于方向更新前的 ~35k 估计，但符合"每棵树 4k–12k + 总计 ≤14 MB"的最新约束；如需压缩，优先减半 `fir` 与 `pine` 的卡片数（−2–3k tris / −0.2 MB）。

---

## 4. 预览迭代记录（自查 + 修复）

预览均用导出后的 GLB 回读渲染；3 轮 WIP（`_wip/*_fast.png`，960×540/16 spp）→ 终版 1600×900/56 spp。

**第 1 轮（发现结构问题）**
- 相机坐标轴写错（把高度写进 Y）：看到的是俯视地面的错误画面 → 修正三场景相机/补光坐标为 Blender Z-up 语义。
- 垂柳/杉木/白斑等问题的初判：垂柳整树发灰白（后查明是 alpha 贴图 × 高光叠加）。松/枫/银杏偏稀、偏粉；竹丛几乎不可见（与垂柳合并）；地面出现大块矩形色斑。

**第 2 轮（bake 与材质）**
- **垂柳图集 bug**：叶片越界收缩公式在近竖直方向把长度放大（`abs((mx-bx)/cos)` 分母趋 0）→ 生成数米长的"巨叶"，图集被大色块覆盖；改为沿 x/y 双向取 min 的夹紧（永不放大）。重生成后垂柳在运河场景呈细密垂帘。
- **逆光白斑**：低角度阳光下，叶材质高 specular（0.28–0.45）+ 低粗糙度使整张卡镜面反白；将叶 Roughness 提到 0.62–0.78、Specular 降到 0.12–0.22（樟保留 0.62/0.22 的微光泽），并把樟"高光条"调暗。
- **配色**：加深松针/樟/柳绿；枫改更饱和橙红/赤红/琥珀并降低琥珀权重；银杏提金；竹叶改深绿、竹竿底纹压绿。
- **密度/轮廓**：松云片 290→469 卡；杉 438→632 卡（4 tris/卡、更宽、穗状重叠）；枫 253→324；银杏 294→405 + 30 壳层补卡；柳 170→326（双帘 + 顶盖）；竹重写为"可见竿 + 朝上外展扇叶"（243 卡）；草丛叶片 54→66；调整灌木球径/株高至 1.37×1.83 m。

**第 3 轮（场景与地面）**
- **地面矩形色块 bug**：`add_plane` 每面误写 16 组 UV（循环里重复 append）导致 UV 错位；修为 4 组后，林带/运河/阵容地面贴图连续。并去掉草坪程序纹理中非周期的正弦条纹（改为周期噪声），消除规则织纹。
- **阵容**：按 1600×900 重排 7 棵背景树（垂柳·香樟·银杏·秋枫·杉木·马尾松·竹丛 从左到右），竹丛移至松树外侧独立成丛；前排 12 个地被/石；灯改为暖侧逆光（太阳仰角 22°，Nishita 22°、strength 0.36，补光 220 W 冷白）；Pillow 底部中文图注。
- **forest_truck**：改为金色时刻逆光（太阳仰角约 13°，能量 8.2，暖橙 1.0/0.58/0.32；天光 0.42；补光 430 W）；林地/土路换暖棕调；草丛 560→880、野花 110、灌木 14、树 24 棵；远山三层剪影调亮一档。
- **canal_willow**：太阳改从前方左侧（世界 +X）低位（仰角约 14.5°，能量 7.4），水面波光/金色倒影；石桥移近至 y=−10.8（拱半径 2.5 m、桥面 3.15 m）；民居增补山墙端（面向来船方向）木腰线/墙裙/木框窗 + 临水侧腰线、木窗、门；增加二进房屋与远景；垂柳 5 株（左近主柳 + 左后 + 右近 + 右远 + 左远）、竹 3、樟 2、银杏/枫各 1；岸边苔石 7、芦苇 9、灌木 11、草丛 340、野花 76。
- **套件总览**（`previews/kit_overview.png`）：经 4 版机位调整（从"陈列柜"平视改为 3/4 俯视 + 卡片放大到 0.68 倍 + 双排布置），最终可同时看清 6 段树干模块（树皮差异）、双节竹竿、立放分枝、8 组叶片簇卡片与苔石；图注说明轴心与材质约定。套件本身经 `validate_glb.py` 逐个校验，可按 `MANIFEST §4` 直接使用。

终版预览自查: 垂柳帘细密、离地 1–2 m；竹竿竹节可见；桥/房屋/水面倒影成立；林带从 7.8 m 追尾高度有纵深与金色轮廓光；阵容 12 品种齐全、命名图注清晰；无方形卡片硬边（软 alpha 预览 + MASK 导出）、无明显黑面/交叉面、无棒棒糖树、树干均接地。

---

## 5. 校验结果摘录（`validation.json`）

- 独立解析器不依赖 Blender：读 GLB 头/chunks → JSON → accessor min/max 计算 glTF Y-up 包围盒 → 图片字节头解 PNG/JPEG 尺寸 → 检验内嵌。
- **33 / 33 通过**：品种 `all_ok: true`；套件 `kit_ok: true`；`all_ok_including_kit: true`。
- 叶片材质：pine/fir `MASK 0.42`；maple/ginkgo/camphor/bamboo/shrub `MASK 0.40`；willow/grass/reeds/flowers `MASK 0.38`；全部 `doubleSided: true`、`baseColorTexture` 存在、`metallicFactor 0`。套件 `Kit_Leaf_*` 同样 MASK + doubleSided。
- 树皮/石/竹竿：`OPAQUE`、`doubleSided:false`、贴图内嵌。
- 尺度：树 H 8.01–12.48 m（冠幅 3.48–9.89 m，杉/银杏较窄）；minY −0.066…0.000 m；竹/草/芦苇/野花/石 minY −0.026…+0.018 m。
- 体量：品种 10.66 MB + 套件 2.50 MB = 13.16 MB；单品种最大 1.78 MB（willow，1023×1024 RGBA PNG 1.48 MB）；套件最大 `leafcard_fir` 0.31 MB。

---

## 6. 已知问题 / 后续建议

1. **无 LOD、无碰撞体、无风动烘焙**：静态卡组适合 HISM/InstancedMesh；垂柳/竹/草可在材质端加简单顶点风摆（垂柳顶固定、底摆幅大）。如需 LOD，可基于现有脚本参数生成 50% 卡数版本。
2. **贴图体积集中**：叶片图集占 8.4 MB（willow 1.48、fir 1.31、shrub 1.02、pine 0.90 MB）；若后续还要加品种或 2K 贴图，建议 WebP/KTX2 或 768²，或把 kit 卡片改为外链共享贴图（当前为独立内嵌 384²，2.50 MB）。
3. **近景风格化**：1–2 m 近看叶片为手绘插画感；建议核心镜头 ≥ 4–6 m（追尾 7.8 m、船视 2.7 m 但主体在 6–15 m 外）。
4. **透明重叠**：Three.js 必须保持 `transparent=false / alphaTest>0 / depthWrite=true`；勿改成 transparent=true（会出现排序问题）。UE 用 Masked；若 TSR 对细叶有鬼影，材质勾选 "Output Velocity" 或改用 TSR 兼容设置。
5. **套件 leafcard 与完整树共用 UV 布局但贴图分辨率不同（384² vs 1024²）**，材质名区分（`Kit_Leaf_*` vs 树种材质），避免误合并。
6. **树皮贴图为重调色合成**，不等于 CC0 原图直出；如项目需要"纯 CC0 素材"原始出处，源文件在 `textures/cc0/`。CC0 不要求署名，但本报告与 `cc0_sources.json` 已记录来源以便追溯。
7. **FAB/Megascans** 未纳入（许可/分发原因）；如需增强，可在 UE 项目内单独领取 Megascans 免费植被并与本包混用。
8. 预览场景含预览专用地面/建筑/桥/水，不是资产包的一部分；`_wip/` 为过程图（可删）。

---

## 7. 文件清单

`public/models/vegetation/`
- `MANIFEST.md`
- 12 品种 GLB：`pine.glb fir.glb maple.glb ginkgo.glb camphor.glb willow.glb bamboo.glb shrub.glb grass.glb reeds.glb flowers.glb rock.glb`
- `kit/` 21 GLB：`trunk_{pine,fir,maple,ginkgo,camphor,willow}.glb`、`branch_{pine,fir,broadleaf,willow}.glb`、`bamboo_culm.glb`、`leafcard_{pine,fir,maple,ginkgo,camphor,willow,bamboo,shrub}.glb`、`rock_moss_{small,medium}.glb`
- `previews/`：`lineup.png`、`forest_truck.png`、`canal_willow.png`、`kit_overview.png`（1600×900）

`tools/blender/vegetation/`
- 脚本：`texlib.py`、`fetch_cc0.py`、`gen_textures.py`、`build_vegetation.py`、`build_kit.py`、`render_previews.py`、`label_lineup.py`、`validate_glb.py`
- 数据：`cc0_sources.json`（10 张 CC0 来源/许可/SHA-256）、`build_stats.json`、`kit_stats.json`、`validation.json`（33 GLB 全字段）
- 贴图源：`textures/leaves_*.png`（11）、`textures/bark_*.jpg`（7）、`textures/rock_moss.jpg`、`textures/bamboo_culm.jpg`、`textures/cc0/*_diff_1k.jpg`（10）、`textures/kit384/*.png`（8）、`textures/preview/preview_lawn.jpg`、`textures/_contact_sheet.png`
- 本报告：`REPORT.md`

复现命令见 `MANIFEST.md §8`。
