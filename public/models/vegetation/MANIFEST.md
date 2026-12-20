# 江南植被资产包 · MANIFEST（《山海之间》美术重制）

> 目录：`public/models/vegetation/`（GLB 与预览）；源脚本与报告：`tools/blender/vegetation/`
> 生成环境：Blender 4.5.10 LTS（headless，Cycles CPU 预览）+ Pillow/numpy 程序化贴图 + Poly Haven CC0 贴图
> 最后更新：2026-12-20 · 全部 GLB 经 `validate_glb.py` 独立解析校验：**33 / 33 通过**（见文末）

## 0. 一眼看懂

| 交付 | 位置 | 数量 | 体量 |
|---|---|---|---|
| 完整植株 / 地被 GLB（12 品种） | `public/models/vegetation/*.glb` | 12 | 52,693 tris · 10.66 MB |
| 可复用 PCG 套件 GLB | `public/models/vegetation/kit/*.glb` | 21 | 4,387 tris · 2.50 MB |
| 合计 | — | **33 GLB** | **57,080 tris · 13.16 MB**（预算 14 MB，达标） |
| 预览（Cycles 1600×900） | `public/models/vegetation/previews/` | 4 张：3 张必需 + 套件总览 | 见 §5 |
| 贴图源文件（PNG/JPG，已全部内嵌 GLB） | `tools/blender/vegetation/textures/` | 11 张 RGBA 叶片图集 + 7 张树皮/石/竹竿 + CC0 原图 10 张 | — |
| 复现脚本 | `tools/blender/vegetation/*.py` | 7 个 | — |
| 机器可读校验 | `tools/blender/vegetation/validation.json`、`build_stats.json`、`kit_stats.json`、`cc0_sources.json` | — | — |

**坐标与单位（全部 GLB 一致）**：glTF 2.0 二进制，**Y-up**，**1 unit = 1 m**；**原点在植株地面中心**（y=0 为树干落地处，树皮/根部允许下沉 ≤ 6.6 cm 以防悬空，实测 minY 见 §2）；树干沿 +Y 生长，朝向无固定正面（可任意绕 Y 旋转）。根节点为清晰命名的空节点（`Pine`、`Willow` … 套件为 `Kit_*`），其下挂 1–4 个网格对象。

**材质与 alpha（全部 GLB 已做 JSON 级强制 + 校验）**
- 叶片/针叶/竹叶/草/芦苇/野花均为 **RGBA 叶片簇卡片**：`alphaMode: "MASK"`、`alphaCutoff` 0.38–0.42、`doubleSided: true`、`baseColorTexture` 指向内嵌 PNG，Principled BSDF（metallic 0，roughness 0.62–0.78，specular 低，避免逆光白斑）；RGB 在透明区用同色系叶色填充（无色边/黑边，可安全生成 mipmap）。
- 树皮/竹竿/苔石为不透明 `OPAQUE`、单面（`doubleSided: false`）、内嵌 JPEG（树皮/石 512²，竹竿 256²，灌木树皮 256²）。树皮/岩石底纹采用 Poly Haven **CC0** 照片重调色 + 自绘程序化裂纹/苔藓/地衣层（见 §6）。
- 所有 sampler 为 REPEAT，全部图片内嵌于 GLB 二进制块（无外部 URI）；GLB 中 `images[].mimeType` 为 `image/png`（叶片）或 `image/jpeg`（树皮/石/竹竿）。
- 树叶不做次表面散射/透射；无 normal/ORM 贴图（只带 baseColor），材质参数（roughness / specular）已写入 glTF PBR。

**Three.js 用法**：`GLTFLoader` 直接加载即可——因 GLB 内已写 `alphaMode:"MASK"`，加载器会自动得到 `alphaTest≈0.4 / transparent=false / side=DoubleSide / depthWrite=true`；建议再显式设 `material.shadowSide = THREE.DoubleSide` 并开启 `mesh.castShadow`（alphaTest 深度材质用于镂空阴影）。实例化：对每个根节点的子网格建 `InstancedMesh`（同一 GLB 的 1–2 个 primitive 各建一个实例网格），按材质分桶即可。
**UE5 用法**：glTF 经 Interchange 导入（FBX 亦可由 Blender 转）；叶片材质把 `alphaMode=MASK` 转成 Masked 混合模式 + `Two Sided`，BaseColor 贴图接 RGB、Alpha 接 Opacity Mask（cutoff 0.38–0.42）；树皮/石用 Opaque；HISM/PCG 用完整树 GLB 或 `kit/` 模块自由拼装（§4）。

---

## 1. 目录结构

```
public/models/vegetation/
├─ MANIFEST.md                     ← 本文件
├─ pine.glb  fir.glb  maple.glb  ginkgo.glb  camphor.glb  willow.glb
├─ bamboo.glb  shrub.glb  grass.glb  reeds.glb  flowers.glb  rock.glb
├─ kit/                            ← 可复用 PCG 套件（21 个 GLB）
│  ├─ trunk_{pine,fir,maple,ginkgo,camphor,willow}.glb      6 × 3.0 m 叠放树干模块
│  ├─ branch_{pine,fir,broadleaf,willow}.glb                4 个分枝模块
│  ├─ bamboo_culm.glb                                       3.0 m 带节竹竿模块
│  ├─ leafcard_{pine,fir,maple,ginkgo,camphor,willow,bamboo,shrub}.glb   8 组叶片簇卡片组
│  └─ rock_moss_{small,medium}.glb                          2 个苔石散件
└─ previews/
   ├─ lineup.png                   ← 12 品种阵容（1600×900，带底注）
   ├─ forest_truck.png             ← 追尾视角林带（机位高 7.8 m，1600×900）
   ├─ canal_willow.png             ← 运河船视角（水面以上 2.72 m，1600×900）
   └─ kit_overview.png             ← PCG 套件总览（树干/竹竿/分枝/卡片组/苔石）
tools/blender/vegetation/
├─ texlib.py  gen_textures.py  fetch_cc0.py
├─ build_vegetation.py  build_kit.py  render_previews.py  label_lineup.py  validate_glb.py
├─ REPORT.md  cc0_sources.json  validation.json  build_stats.json  kit_stats.json
└─ textures/ (叶片图集、bark_*.jpg、rock_moss.jpg、bamboo_culm.jpg、preview/preview_lawn.jpg、cc0/、kit384/)
```

---

## 2. 品种清单（完整植株，12 个 GLB）

| 文件 | 根节点 | 高度 H | 冠幅 W×D | 三角面 | 叶片卡 | 树干/枝管 | 材质（alphaMode） | 内嵌贴图 | 体积 | 建议用途 · 实例量 · 缩放 |
|---|---|---|---|---|---|---|---|---|---|---|
| `pine.glb` 马尾松/黄山松 | `Pine` | **10.13 m** | 9.89 × 10.04 m | 9,811 | 469 | 117 | `Pine_Bark`(OPAQUE) + `Pine_Needles`(MASK 0.42, 2s) | bark_pine 512² JPEG 66 KB；leaves_pine 1024² PNG 898 KB | 1302.9 KB | 公路两侧/山坡林带骨干；60–220 株/场景；缩放 0.80–1.15（0.86–1.0 远树更轻） |
| `fir.glb` 杉木/柳杉 | `Fir` | **12.48 m** | 6.52 × 6.21 m | 6,186 | 632 | 83 | `Fir_Bark`(OPAQUE) + `Fir_Fronds`(MASK 0.42, 2s) | bark_fir 512² JPEG 55 KB；leaves_fir 1024² PNG 1309 KB | 1608.4 KB | 林带背景/远景山脚/寺庙侧；50–180 株；缩放 0.85–1.10 |
| `maple.glb` 秋枫/红枫 | `Maple` | **8.01 m** | 7.89 × 7.63 m | 5,316 | 324 | 53 | `Maple_Bark`(OPAQUE) + `Maple_Leaves`(MASK 0.40, 2s) | bark_maple 512² JPEG 58 KB；leaves_maple 1024² PNG 693 KB | 939.6 KB | 村口/运河岸/路侧点景秋色；6–24 株；缩放 0.88–1.12 |
| `ginkgo.glb` 银杏 | `Ginkgo` | **9.89 m** | 6.25 × 6.17 m | 6,600 | 405 | 102 | `Ginkgo_Bark`(OPAQUE) + `Ginkgo_Leaves`(MASK 0.40, 2s) | bark_ginkgo 512² JPEG 47 KB；leaves_ginkgo 1024² PNG 623 KB | 909.7 KB | 寺庙/祠堂/广场焦点树，公路远景点缀；3–10 株；缩放 0.9–1.1 |
| `camphor.glb` 香樟 | `Camphor` | **8.65 m** | 8.41 × 8.81 m | 7,225 | 430 | 75 | `Camphor_Bark`(OPAQUE) + `Camphor_Leaves`(MASK 0.40, 2s) | bark_camphor 512² JPEG 43 KB；leaves_camphor 1024² PNG 398 KB | 696.6 KB | 公路/村镇/运河主力常绿阔叶树；30–90 株；缩放 0.85–1.12 |
| `willow.glb` 垂柳 | `Willow` | **8.88 m** | 8.39 × 8.76 m | 7,373 | 326 | 52 | `Willow_Bark`(OPAQUE) + `Willow_Strands`(MASK 0.38, 2s) | bark_willow 512² JPEG 60 KB；leaves_willow 1023×1024 PNG 1476 KB | 1781.5 KB | 运河/河埠/池塘岸线（岸顶放置、倾斜朝水）；12–40 株；缩放 0.90–1.06；垂条离地 1.0–2.2 m |
| `bamboo.glb` 竹丛 | `BambooClump` | **7.58 m** | 3.48 × 3.39 m | 6,498 | 243 | 93 | `Bamboo_Culm`(OPAQUE) + `Bamboo_Leaves`(MASK 0.40, 2s) | bamboo_culm 256² JPEG 13 KB；leaves_bamboo 1024² PNG 467 KB | 692.5 KB | 白墙边/院角/河岸；10–34 丛；缩放 0.82–1.10；可 2–3 丛成组错落 |
| `shrub.glb` 灌木丛（绿篱球） | `Shrub` | **1.37 m** | 1.83 × 1.99 m | 1,236 | 114 | 9 | `Shrub_Bark`(OPAQUE) + `Shrub_Leaves`(MASK 0.40, 2s) | bark_shrub 256² JPEG 15 KB；leaves_shrub 1024² PNG 1024 KB | 1088.9 KB | 路缘/院墙/树下绿篱球；60–220 株；缩放 0.62–1.15；可 XZ 非均匀 0.9–1.3 拉成绿篱段 |
| `grass.glb` 草丛 | `GrassTuft` | **0.49 m** | 0.59 × 0.56 m | **96** | 6 卡 | — | `Grass_Blades`(MASK 0.38, 2s) | leaves_grass 1024² PNG 749 KB | 754.5 KB | 路边/草地/树下散点，HISM 800–3000 丛；缩放 0.65–1.6（0.32–0.78 m） |
| `reeds.glb` 芦苇/菖蒲 | `ReedClump` | **1.80 m** | 1.41 × 1.69 m | 324 | 15 卡 | — | `Reed_Leaves`(MASK 0.38, 2s) | leaves_reeds 1024² PNG 370 KB | 381.9 KB | 水岸/河埠浅水处（原点可沉入水面下 5–10 cm）；20–70 丛；缩放 0.75–1.15 |
| `flowers.glb` 野花小丛（黄/白/紫/混色） | `Wildflowers` | **0.40 m** | 0.55 × 0.54 m | 108 | 6 卡 | — | `Wildflower_Clump`(MASK 0.38, 2s) | leaves_flowers 1024² PNG 613 KB | 618.7 KB | 草甸/路缘/岸边花境；80–300 丛；缩放 0.8–1.35 |
| `rock.glb` 苔石组（1 主 2 伴） | `MossBoulder` | **1.14 m** | 1.88 × 1.30 m | 1,920 | — | — | `Rock_Moss`(OPAQUE) | rock_moss 512² JPEG 100 KB | 143.1 KB | 河岸/水边/树下/路旁；8–30 组；缩放 0.42–1.2；随机绕 Y 旋转、轻微下沉 0–8 cm 更自然 |

> 精致尺度：高度含叶片卡外沿（±0.3 m）；冠幅为 X 向最大宽度（glTF X），D 为 glTF Z；各地被品种的实物高度见 `validation.json`（minY：树 −0.066…−0.027 m，地被 −0.026…0 m，均满足"原点=地面中心"，下沉量用于防悬空）。`pine` 为最大面数品种（9,811 tris，仍 < 12k/棵）；全部树 5,316–9,811 tris，在 4k–12k 预算内。

### 2.1 造型说明（对应原始需求）
1. **马尾松**：S 形微弯红褐树干 + 9 根主枝分层（下长上短，先上扬后平展微垂），每主枝 3–4 侧枝再抽 2 小枝；枝端 3–5 张近水平/外倾的松针簇卡组成"云片"，层间露枝干；针叶贴图为 8 条小枝 + 数百根成束松针（深绿→黄绿渐变）。
2. **杉木/柳杉**：通直主干 + 尖塔形；14 层不规则轮生枝（每轮 5–6 枝），枝叶沿枝呈羽状两列下垂，632 张羽片卡层层叠压；深冷绿 + 梢头黄绿。
3. **秋枫/红枫**：短主干 2.6 m 后 5 大主枝呈杯状张开；三级分枝；橙红/赤红/琥珀/绯红 4 套掌状 5–7 裂叶色系混合；冠形疏朗、外缘饱满。
4. **银杏**：中央领导干 + 17 层斜上短枝（短枝孢子叶球习性），扇形叶带中裂与二叉叶脉，金黄/琥珀/黄绿/亮金 4 色；椭圆-圆锥冠，内外层均有填充卡。
5. **香樟**：粗短主干（基部凹槽/板根感）+ 5 大主枝 + 内膛直立枝 + 三级分枝；430 张油亮椭圆叶簇卡（深绿/橄榄/嫩黄绿），外加椭球壳层补卡，俯视/侧视均圆润浓密。
6. **垂柳**：树干向水侧倾斜 12°（原点在根部，树冠中心偏 +X ~1 m），5 根大枝上扬后拱垂 + 10 根上升枝 + 侧生下垂枝；326 张长条垂帘卡（宽 0.66–0.98 m × 长 0.9–4.6 m，`sway` 横摆 + `arch` 弯垂），外圈垂条末端离地 1.0–2.2 m，顶部 16 张"垂帘盖"补冠顶。
7. **竹丛**：7 竿自然散生（基径 5–48 cm 簇内偏置），每竿 9–11 节带节环鼓包与白粉带贴图，竿高 6.3–7.5 m，上部 45% 抽枝（每枝含侧小枝）着生 243 张竹叶扇面卡，朝上外展。
8. **灌木丛**：9 根基部丛生枝 + 椭球壳层 78 张 + 枝上 36 张小叶簇卡，形成 1.37 m 高的圆润绿篱球。
9. **草丛**：6 张弯曲卡片（4 大 2 小，96 tris），每张一个独立草丛（含穗/枯叶变体），十字+交错朝向。
10. **芦苇**：12 张高卡围合 + 3 张内芯卡，含香蒲棒、芦花穗、纯叶、混合 4 种图集格，高 1.3–1.8 m。
11. **野花**：6 张放射状花丛卡，黄/白/淡紫/混色 4 组，花茎、基生叶与小花均为手绘。
12. **苔石**：主石 1,280 tris + 2 伴石各 320 tris，icosphere 多频位移 + 平底切地；UV 三向投影贴合 `rock_moss.jpg`（CC0 苔石照片 + 程序化裂缝/苔藓/地衣）；顶面与侧面苔藓分布自然。

---

## 3. GLB 校验结果（独立解析，`tools/blender/vegetation/validate_glb.py`）

- **12 / 12 品种**：根节点命名 ✓；minY −0.066…0.000 ✓；4k–12k 三角面（树）✓；叶片材质 `alphaMode=MASK` + `alphaCutoff` 0.38–0.42 + `doubleSided=true` + `baseColorTexture` ✓；不透明材质 `alphaMode=OPAQUE`、`doubleSided=false` ✓；所有图片内嵌（PNG/JPEG，尺寸/字节数校验）✓；sampler REPEAT ✓；单文件 ≤ 1.8 MB ✓。
- **21 / 21 套件**：叶片卡组 `Kit_Leaf_*` 为 `MASK + doubleSided` ✓；树皮/竹竿/石为 `OPAQUE` ✓；套件树干/竹竿/石 minY≥0（0.00–0.02 m 内）✓；分枝/垂柳卡按设计不在地面（轴心=着生点/挂点）。
- **合计**：**33 GLB，57,080 tris，13.16 MB**（≤ 14 MB 预算）；`validation.json` 中 `all_ok_including_kit: true`。
- 导出后用导入器回读（预览渲染流程）验证：GLB 可被 Blender glTF 导入器无损读回，材质/透明/贴图正常（三张预览即用导入后的 GLB 渲染）。

### 3.1 验收对照（原始任务 → 现状）
| 要求 | 现状 |
|---|---|
| 12 品种单独 GLB、根节点命名、原点地面中心 | ✓ 12 个；根节点 `Pine`…；minY ≥ −0.066 m |
| 真实尺度（米），每棵树 4k–12k tris；标高范围 | ✓ 5,316–9,811 tris；H 7.58–12.48 m（地被/灌木另见 §2） |
| 叶片 alpha-mask 卡片（立体分布，非纯广告牌球） | ✓ 每树 132–469 张微弯折卡片（2–3 列 × 1–3 行网格，8–12 tris/卡），3D 分布于真实枝梢/冠层，非单一十字广告牌；材质 MASK+DoubleSide |
| 树干有树皮、非光滑圆柱 | ✓ 9 侧纵向棱脊/凹槽 + 2.0 圈 u 向树皮贴图（CC0 照片 + 程序化裂纹/苔藓/地衣）+ 根部裙边板根 |
| 贴图内嵌，共 ≤ 14 MB；单文件 ≤ 3 MB | ✓ 13.16 MB；最大单文件 `willow.glb` 1.78 MB |
| 预览：阵容图 + 追尾林带 + 运河垂柳，Cycles 光照 | ✓ 见 §5（Cycles CPU，AgX，Nishita 天空 + 太阳灯 + 补光，1600×900） |
| **方向更新**：外部 CC0 调研与采用；套件化（trunk/branch/leafcard…） | ✓ §4、§6、REPORT §1–2 |

---

## 4. 可复用 PCG 套件（`kit/`，21 个 GLB）

设计原则：**统一单位（m）、统一轴向（glTF +Y 为上）、统一轴心语义、统一材质槽命名**；树皮/竹竿/石材质名与完整树完全一致（`Pine_Bark`、`Fir_Bark`、`Maple_Bark`、`Ginkgo_Bark`、`Camphor_Bark`、`Willow_Bark`、`Bamboo_Culm`、`Rock_Moss`），在 UE 中与完整树自动共用同一材质/贴图。

### 4.1 树干模块（叠放式，每段 3.0 m）
| 文件 | 根节点 | 高 | 底/顶半径 | 三角面 | 材质 | 轴心/生长 | 体积 |
|---|---|---|---|---|---|---|---|
| `trunk_pine.glb` | `Kit_Trunk_Pine` | 3.00 m | 0.230 → 0.205 m | 152 | `Pine_Bark`（同 pine.glb） | 底部中心；沿 +Y；绕 Y 旋转 | 71.8 KB |
| `trunk_fir.glb` | `Kit_Trunk_Fir` | 3.00 m | 0.205 → 0.180 m | 152 | `Fir_Bark` | 同上 | 60.7 KB |
| `trunk_maple.glb` | `Kit_Trunk_Maple` | 3.00 m | 0.220 → 0.198 m | 152 | `Maple_Bark` | 同上 | 64.3 KB |
| `trunk_ginkgo.glb` | `Kit_Trunk_Ginkgo` | 3.00 m | 0.205 → 0.188 m | 152 | `Ginkgo_Bark` | 同上 | 53.0 KB |
| `trunk_camphor.glb` | `Kit_Trunk_Camphor` | 3.00 m | 0.262 → 0.232 m | 152 | `Camphor_Bark` | 同上 | 49.2 KB |
| `trunk_willow.glb` | `Kit_Trunk_Willow` | 3.01 m | 0.268 → 0.236 m（更大 S 弯） | 152 | `Willow_Bark` | 同上 | 66.3 KB |

用法：沿 +Y 每 3.0 m 叠一段（每段绕 Y 随机转 0–360°，弯向不同即得自然扭曲干）；缩放 XY 0.7–1.25 得不同胸径；轴向分枝请用 `branch_*` 或直接实例化完整树。顶/底为平口封闭，可无缝对接。树皮 v 沿 +Y 每 3.0 m ≈ 2.73 个贴图周期，u 方向 2 圈包裹。

### 4.2 分枝模块（轴心 = 枝干着生点，沿 +Y 生长）
| 文件 | 根节点 | 包络（H×W×D） | 三角面 | 材质 | 组成 | 体积 |
|---|---|---|---|---|---|---|
| `branch_pine.glb` | `Kit_Branch_Pine` | 0.58 × 2.12 × 1.8 m | 486 | `Pine_Bark` | 1.55 m 近水平主枝 + 4 侧枝 + 4 细枝 + 8 梢端小枝 | 83.1 KB |
| `branch_fir.glb` | `Kit_Branch_Fir` | 0.26 × 1.34 m（梢端可低于着生点 0.21 m） | 202 | `Fir_Bark` | 1.25 m 下垂主枝 + 7 羽状小枝 | 63.1 KB |
| `branch_broadleaf.glb` | `Kit_Branch_Broadleaf` | 1.41 × 1.91 m | 381 | `Camphor_Bark`（阔叶通用） | 1.85 m 上扬主枝 + 4 侧枝 + 7 小枝 | 57.0 KB |
| `branch_willow.glb` | `Kit_Branch_Willow` | 1.38 × 2.19 m | 360 | `Willow_Bark` | 2.1 m 拱形主枝 + 3 下垂侧枝 + 6 小枝 | 73.1 KB |

用法建议：`branch_*` 的枝梢/小枝端点挂 `kit/leafcard_*.glb` 或直接在 UE 里用 `leafcard_*` 对应网格做 PCG 附着（松/杉用对应簇卡；阔叶用 maple/ginkgo/camphor 卡；柳枝挂 `leafcard_willow` 垂条）；旋转/缩放 0.7–1.3 即可拼出不同树形。也可不用完整树，纯用 trunk 叠段 + 若干 branch + leafcard 做"程序化生成树"。

### 4.3 竹竿模块
| 文件 | 根节点 | 尺寸 | 三角面 | 材质 | 说明 | 体积 |
|---|---|---|---|---|---|---|
| `bamboo_culm.glb` | `Kit_BambooCulm` | 3.0 m 高，底径 0.092 m → 顶径 0.076 m，5 节 | 186 | `Bamboo_Culm`（同 bamboo.glb） | 轴心=底中心，沿 +Y；节环鼓包 + 竹节暗环/白粉带贴图（v 按节重复） | 19.7 KB |

用法：每 3.0 m 叠一节（绕 Y 微转、逐节给 1–4° 倾斜即可得弯曲竹竿），3 节 ≈ 9 m 成竿；竹叶用 `leafcard_bamboo.glb` 或用 `bamboo.glb` 整丛（7 竿 + 243 卡）。

### 4.4 叶片簇卡片组（8 组；每组 3–4 张独立卡片网格）
| 文件 | 根节点 | 网格对象（各自轴心） | 卡片尺寸 | 三角面 | 材质（384² RGBA，MASK） | 体积 |
|---|---|---|---|---|---|---|
| `leafcard_pine.glb` | `Kit_LeafCards_Pine` | `LeafCard_Pine_A…D` | 1.0 × 1.0 m | 4 × 8 = 32 | `Kit_Leaf_Pine`（cut 0.42） | 227.8 KB |
| `leafcard_fir.glb` | `Kit_LeafCards_Fir` | `LeafCard_Fir_A…D` | 1.0 × 1.0 m | 32 | `Kit_Leaf_Fir`（0.42） | 307.5 KB |
| `leafcard_maple.glb` | `Kit_LeafCards_Maple` | `LeafCard_Maple_A…D` | 1.0 × 1.0 m | 32 | `Kit_Leaf_Maple`（0.40） | 156.6 KB |
| `leafcard_ginkgo.glb` | `Kit_LeafCards_Ginkgo` | `LeafCard_Ginkgo_A…D` | 1.0 × 1.0 m | 32 | `Kit_Leaf_Ginkgo`（0.40） | 151.0 KB |
| `leafcard_camphor.glb` | `Kit_LeafCards_Camphor` | `LeafCard_Camphor_A…D` | 1.0 × 1.0 m | 32 | `Kit_Leaf_Camphor`（0.40） | 119.2 KB |
| `leafcard_willow.glb` | `Kit_LeafCards_Willow` | `LeafCard_Willow_A…C`（顶挂，向下垂 3.0 m） | 1.0 × 3.0 m | 3 × 12 = 36 | `Kit_Leaf_Willow`（0.38） | 292.9 KB |
| `leafcard_bamboo.glb` | `Kit_LeafCards_Bamboo` | `LeafCard_Bamboo_A…D` | 1.0 × 1.0 m | 32 | `Kit_Leaf_Bamboo`（0.40） | 148.8 KB |
| `leafcard_shrub.glb` | `Kit_LeafCards_Shrub` | `LeafCard_Shrub_A…D` | 1.0 × 1.0 m | 32 | `Kit_Leaf_Shrub`（0.40） | 258.9 KB |

统一约定：
- 每组内卡片沿 X 方向一字排开（间距 1.22 × 宽），每个卡片对象**自身原点即其轴心**：除垂柳外为**底边中心**，卡面位于 XY 平面（X 宽、Y/Z 高？——glTF 中为 X 宽 × Y 高、法线朝 +Z、向上 +Y）；垂柳为**顶部挂点**，整条向下垂 3.0 m（沿 −Y；卡面法线朝 +Z）。UE 导入后可按对象拆成 4 个 Static Mesh（每张 1 m 基准，按需缩放 0.5–1.6）。
- 图集：2×2 四变体（垂柳为 3 列变体），与完整树共用同一套 UV 布局；贴图为 384² 降采样版（完整树为 1024²），材质名 `Kit_Leaf_*` 与完整树区分，避免 UE 合并材质时被低分辨率覆盖。若需要最高画质，可把 `Kit_Leaf_*` 的贴图替换为 `tools/blender/vegetation/textures/leaves_*.png`（1024²）。

### 4.5 苔石散件
| 文件 | 根节点 | 尺寸（H × W） | 三角面 | 材质 | 轴心 | 体积 |
|---|---|---|---|---|---|---|
| `rock_moss_small.glb` | `Kit_Rock_Moss_Small` | 0.44 × 0.61 m | 320 | `Rock_Moss`（同 rock.glb） | 地面中心，minY=0 | 108.7 KB |
| `rock_moss_medium.glb` | `Kit_Rock_Moss_Medium` | 0.73 × 1.17 m | 1,280 | `Rock_Moss` | 地面中心，minY=0 | 129.3 KB |

---

## 5. 预览（Cycles CPU，1600×900；脚本 `render_previews.py`）

| 文件 | 内容与机位 | 用到的品种 | 生成参数 |
|---|---|---|---|
| `previews/lineup.png` | 12 品种阵容；相机 (0.2, 25.2, 5.7) 看向 (0.2, −1.2, 5.05)，24 mm 镜头、俯角约 3°；暖午后侧逆光（太阳仰角 22°）+ Nishita 天空；底部中文图注说明前后排 | 后排（左→右）：垂柳、香樟、银杏、秋枫、杉木、马尾松、竹丛；前排：灌木丛、芦苇、野花、草丛、苔石（另含 2 丛花、2 丛草、1 石点缀） | 56 spp + OIDN，AgX Medium High Contrast，曝光 0.20，约 110 s |
| `previews/forest_truck.png` | 追尾/车载镜头高度 **7.8 m** 俯视林间土路（视线俯角约 12°）；晨昏金色侧逆光（太阳仰角约 13°）+ 远山三层剪影；路两侧松/杉/枫/银杏/樟混交林带 + 灌木/芦苇/野花/草丛/苔石 | 22 棵乔木（松 6、杉 6、枫 4、银杏 3、樟 3）+ 灌木 14 + 芦苇 3 + 苔石 6 + 草丛 880 + 野花 110（全部为 GLB 实例） | 56 spp + OIDN，曝光 0.22，约 3 min |
| `previews/canal_willow.png` | 运河船头视角（水面以上 **2.72 m**，俯角约 5°）；5 株垂柳分列两岸、垂帘探向水面；竹丛 3、香樟 2、枫/银杏、灌木 11、芦苇 9、苔石 7、草丛 340、野花 76；配石拱桥、白墙黛瓦民居、条石驳岸、倒影水面与远山 | 垂柳 5、竹丛 3、香樟 2、银杏 1、枫 1 + 地被/石 | 56 spp + OIDN，曝光 0.22，约 5.4 min |
| `previews/kit_overview.png` | PCG 套件总览：6 段树干模块（3 m）、2 节竹竿叠放（0.92 缩放展示 5.5 m）、4 个分枝模块立放、8 组叶片簇卡片（0.68 缩放）、苔石 ×2，加草丛作尺度参照；底部中文图注说明轴心/材质约定 | `kit/**.glb` 21 件中的 20 件（`leafcard_*` ×8、`trunk_*` ×6、`branch_*` ×4、`bamboo_culm`、`rock_moss_*` ×2） | 48 spp + OIDN，曝光 0.15，约 32 s |

- 预览中乔木/地被/岩石全部来自 `public/models/vegetation/**.glb`（经 Blender glTF 导入回读，导入后仅把 MASK 数学节点换回纹理软 alpha 以让 Cycles 得到抗锯齿边缘与透明阴影；**不改动 GLB**）。
- 预览-only 元素（不进入任何 GLB）：草坪/林地/土路/驳岸/民居/石桥/水面/远山由 `render_previews.py` 现场生成；地表贴图使用 CC0 Poly Haven 照片（`textures/cc0/`）与程序化 `preview/preview_lawn.jpg`。
- 迭代记录见 `REPORT.md §4`（3 轮：① 初版 → 修相机；② 调色/加密 → 修垂柳图集巨叶 bug 与高光白斑；③ 修地面 UV 错位、重排阵容/运河构图 → 终版）。

---

## 6. 外部 CC0 资产（调研 + 实际采用）

完整清单/URL/SHA-256/许可见 `tools/blender/vegetation/cc0_sources.json` 与 `REPORT.md §1`。摘要：
- **实际采用（贴图，Poly Haven，CC0 1.0）**：`chinese_cedar_bark`（杉/松/银杏树皮底纹）、`bark_willow`（垂柳）、`chinese_hackberry_bark`（香樟）、`bark_brown_02`（枫/银杏/灌木）、`bark_platanus`（马尾松鳞片状树皮）、`mossy_rock` + `lichen_rock`（苔石）；预览地面：`forest_ground_04`、`brown_mud_leaves_01`、`grass_path_2`。全部 **1K JPG 源文件仅作底纹**，与自绘程序化裂纹/苔藓/地衣/调色合成后降采样 512²（或 256²）内嵌 GLB；属改编使用，非原图直出。
- **已评估未直接采用**：Poly Haven 的扫描树/石模型（`fir_tree_01` 7.85M tris、`jacaranda_tree` 312k、`island_tree_01~03` 1.7–4.8M、`boulder_01` 124k、`moss_01` 246k 等）——面数远超游戏预算（单棵 4k–12k）、风格为南半球/地中海/温带树种，与江南垂柳/香樟/秋枫/银杏/马尾松不对题；ambientCG 的 Bark001–016 / Rock064 / Moss002（CC0，可作后备树皮/石贴图）；FAB/Quixel Megascans（需 Epic 账号、无公开直链、许可绑定 Unreal/Fab 生态，不适合把资产本体打包进仓库；后续 UE 端如需可自行从 Fab 免费区补 Megascans 近景植被，本包不依赖）。
- **未使用任何付费/无授权资源**；所有非 CC0 的几何与叶片图集均为本项目脚本原创生成。

---

## 7. 已知限制与注意事项

1. **无 LOD / 无碰撞 / 无骨骼动画**：面向静态 HISM/InstancedMesh；远树建议实例端做距离剔除/降密度（或仅远景区用杉/松的 0.8 缩放实例）。风动（垂柳、竹、草）未烘焙，建议在 UE/Three.js 材质端加 WPO/顶点风吹（垂柳卡顶部固定、底部权重 1；草同理）。
2. **树叶为绘制风格化写实**（手绘叶片 + 照片树皮/苔石），近景 1–2 m 内为插画质感而非扫描级 PBR；在追尾/俯视/岸上 6–20 m 游戏镜头下效果最佳。
3. **体积偏紧**：叶片图集为 1024² RGBA PNG（共约 8.3 MB），已接近 14 MB 总预算；若后续加入更多品种，建议将老图集转 WebP/KTX2 或 768²。
4. **部分树 minY 为负**（−0.027…−0.066 m）：为树干根裙/根部下沉，避免斜坡/岸边悬空；如引擎要求严格 y≥0 可整体上移该量。
5. **垂柳/竹/草大量重叠透明卡片**：Three.js 用 `alphaTest` 而非 `transparent=true`（无排序问题，depthWrite 保持 true）；UE 用 Masked + Two Sided，若有 TSR/阴影瑕疵可开 "Output Velocity/Shadow passthrough"。
6. **套件 leafcard 贴图为 384²**（完整树 1024²）；套件分枝的树皮材质 `branch_broadleaf` 共用 `Camphor_Bark`（枫/银杏的树皮色差在远景不可辨，如需严格区分可在 UE 里换 `Maple_Bark`/`Ginkgo_Bark`，UV 相同）。
7. **`branch_fir`** 梢端可低于着生点约 0.21 m（下垂枝，属设计）；挂载时请把着生点放在主干/侧枝上方足够高度。
8. **朝向**：树无固定"正面"；垂柳默认向 +X（Blender X；glTF X）倾斜——放在左岸朝水时 rotY≈0，放右岸请 rotY≈π；运河预览即如此摆放。
9. 预览 `forest_truck.png`/`canal_willow.png` 是 Blender Cycles 结果，不是 Three.js/UE 实时截图；实时端光照/后处理不同会有差异。
10. `tools/blender/vegetation/_wip/` 仅保留 `lineup_raw.png` / `kit_raw.png`（加注前的渲染原图，可删）；`public/models/vegetation/previews/` 以 §5 列出的四张为准。

---

## 8. 复现命令（PowerShell，工作目录 `C:\code\driver`）

```powershell
$PY = 'C:\Users\zunff\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe'   # 带 Pillow + numpy
$BL = 'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe'

& $PY tools/blender/vegetation/fetch_cc0.py                 # 下载 Poly Haven CC0 底纹到 textures/cc0/（可跳过：文件已随包）
& $PY tools/blender/vegetation/gen_textures.py all          # 生成 11 张叶片图集 + 树皮/苔石/竹竿 + kit384 + preview_lawn
& $BL --background --factory-startup --python tools/blender/vegetation/build_vegetation.py   # 12 个品种 GLB + alpha MASK 补丁 + build_stats.json
& $BL --background --factory-startup --python tools/blender/vegetation/build_kit.py          # 21 个套件 GLB + kit_stats.json
& $PY tools/blender/vegetation/validate_glb.py              # 校验 → validation.json（33 个 GLB）
# 预览（可选；每张 1–4 分钟 CPU 渲染）
& $BL --background --factory-startup --python tools/blender/vegetation/render_previews.py -- --scene lineup --res 1600x900 --samples 56 --out tools/blender/vegetation/_wip/lineup_raw.png --exposure 0.2
& $PY tools/blender/vegetation/label_lineup.py tools/blender/vegetation/_wip/lineup_raw.png public/models/vegetation/previews/lineup.png
& $BL --background --factory-startup --python tools/blender/vegetation/render_previews.py -- --scene forest --res 1600x900 --samples 56 --out public/models/vegetation/previews/forest_truck.png --exposure 0.22
& $BL --background --factory-startup --python tools/blender/vegetation/render_previews.py -- --scene canal  --res 1600x900 --samples 56 --out public/models/vegetation/previews/canal_willow.png --exposure 0.22
```

脚本依赖关系：`texlib.py` → `gen_textures.py`；`build_vegetation.py`（被 `build_kit.py` 复用网格/材质/导出函数）；`render_previews.py` 只读 `public/models/vegetation/**.glb`；`validate_glb.py` 只读 GLB 与 `build_stats.json`。

---

*资产作者：vegetation（subagent）· 任务 task-5 · 相关：`tools/blender/vegetation/REPORT.md`*
