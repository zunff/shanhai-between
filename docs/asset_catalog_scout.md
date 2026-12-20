# 《山海之间》开源资产侦察报告（先搜再建 · Phase 1）

> 任务：`task-6` 开源资产侦察（Poly Haven / ambientCG / Fab 等） · 侦察员：`asset-scout` · 生成日期：2026-12-20
> 面向：Unreal Engine 5 原生 PC 版双模式 —— **(A) 中国沿海/云岭山区黄昏公路 · 冷链重卡**；**(B) 江南水乡下午运河 · 内河木船「枫桥号」过三座桥**。
> 纯 HTTP/API + 网页检索完成；**未使用浏览器 / CUA / 登录态**（lead 可继续在浏览器里登录 Epic 领取 Fab 免费资产）。

## 0. 结论摘要（TL;DR）

- **已下载 52 项 CC0 资产 / 242 个文件 / 408.75 MB**，全部来自 **Poly Haven** 与 **ambientCG**，全部 **CC0 1.0**，逐文件 MD5 与上游 API 核对通过（校验问题 0 个）。
  - 贴图 **31 套**（Poly Haven 28 套 + ambientCG 3 套），231.37 MB（预算 250 MB，✅ 未超）。
  - HDRI **3 张 4K Pure Sky**（公路日落 ×2、运河午后 ×1，含 1 张备选），55.48 MB（预算 60 MB，✅ 未超）。
  - CC0 模型 **18 个**（Poly Haven，2K glTF 包，全部可直接用于 UE 场景），121.9 MB（预算 150 MB，✅ 未超）。
- **每个材质包都含 BaseColor + DirectX 法线（Poly Haven `nor_dx` / ambientCG `NormalDX`）+ Roughness**，绝大部分另含 AO 与 Displacement；2K 为主，次要材质 1K。**可直接导入 UE，无需翻转绿通道**（模型 glTF 包例外，见 §3.3）。
- **Fab**：用公开 JSON 接口扫了 36 条检索词 → **202 条去重免费 listing**；对 40 条免费 + 23 条付费参考逐条取详情，给出 **Top 20 免费模型候选**（全部 `$0`，几乎全是 **CC-BY，需署名**）和 **付费/免费 UE 整包短名单**。
- **最值得 lead 登录后优先看的**：
  1. **Water Materials**（tharlevfx，UE 水材质，CC-BY，4.6★/341）→ 运河水面直接可用；
  2. **Warehouse Loading Dock Kit**（BEL1UM）＋ **Industrial Warehouse Free Starter Pack**（BrayanV2702）→ 冷链仓库/月台免费套件；
  3. **Wooden Boat 1 JFG**（JamyzGenius，2K PBR 木船）＋ **Dock Pier**（Pixol3d）＋ **Chinese lantern**（lennajd）→ 运河/码头/灯笼免费件；
  4. **Semi Truck**（SpatialNeglect，免费里唯一像样的半挂拖头，FBX 63 MB，写实但老式美卡）；
  5. **KCISA - House Of Changwon**（韩国文化财厅免费 UE 原生传统院落，4.7★/43）与 **KHS - JoseonTongsinsaseon**（免费 UE 传统木船）→ 东方古建/木船的高质量免费参考/替身；
  6. **Fab 上最贴合运河篇的整包**：**Asian Canal Environment**（Leartes，API 显示 **$0**、Fab Standard 许可、UE、5★/11，需登录核实是否仍免费）与 **Jiangnan Ancient Water Town, Arch Bridge & Tea House 3D Kit**（IAMPOPO，**$34.99**，UE 5.4–5.8，含马头墙民居、石拱桥、篷船、茶楼、红灯笼、2K PBR）——**免费池里没有江南建筑套件**，要么买这个，要么用我们已下好的贴图自建。
  7. **重卡**：免费池没有现代冷链半挂整车；整车建议**自建主角车**（已备好拉丝铝、镀锌铁、皮革、沥青等贴图），或考虑 **Commercial Semi Freight Hauler**（IAMPOPO，$19.99，UE 5.4–5.8 原生）＋ **Semi Truck Refrigerated Trailer**（MSWoodvine，$59.99）。
- **需要自建的方向**（免费池无可靠现成件）：冷链重卡/冷藏半挂、江南水乡模块化建筑（粉墙+马头墙+青瓦+木构）、石拱桥/廊桥/牌坊、带篷画舫「枫桥号」、垂柳/竹丛/海岸松、缆绳/渔网/酒坛、道路标线与护栏。详见 §5。

---

## 1. 方法与可复现性

### 1.1 工作流

1. **建目录 / 缓存**：`tools/asset-scout/{selection.json, download_assets.py, build_manifest.py, fab_search.py, fab_details.py, write_report.py, README.md}`。
2. **检索与选型**：拉取 Poly Haven 全量目录（877 textures / 1004 HDRIs / 522 models）与 ambientCG 搜索；对 80+ 候选贴图、10 张 HDRI、63 个 Fab listing 下载缩略图/详情，**实际看预览拼图**后人工定稿 `selection.json`（预览拼图保留在 `tools/asset-scout/cache/*_previews/_contact.jpg`）。
3. **预算先行**：`download_assets.py --dry-run` 先只读 API 计算精确大小，确认贴图/HDRI/模型分别 ≤ 250 / 60 / 150 MB 后再下载（最终为 231.37 / 55.48 / 121.9 MB）。
4. **下载与校验**：`download_assets.py` 通过 API 给的文件 URL 下载（`curl.exe`，失败重试），逐文件核对 size + MD5；写 `tools/asset-scout/logs/download_log.json`。
5. **登记**：`build_manifest.py` 合并元数据 → `assets/external/manifest.json` + `assets/external/SOURCES.md`，并逐文件重算 MD5、校验预算。
6. **Fab 候选**：`fab_search.py`（36 词）→ `fab_details.py`（63 条详情）→ 人工筛选 Top 20 与付费备选；**只登记，不下载**。

### 1.2 使用到的公开接口

| 来源 | 接口 | 说明 |
|---|---|---|
| Poly Haven 目录 | `GET https://api.polyhaven.com/assets?t=<type>`（type = textures / hdris / models） | 877 / 1004 / 522 条；含作者、标签、面数、物理尺寸 |
| Poly Haven 文件 | `GET https://api.polyhaven.com/files/<slug>` | 8k/4k/2k/1k 的 jpg/png/exr URL + md5 + size；贴图取 `nor_dx`，HDRI 取 `hdri.4k.hdr`，模型取 `gltf.2k`（含 include 清单） |
| ambientCG | `GET https://ambientcg.com/api/v2/full_json?id=<AssetID>&include=downloadData,imageData` | 取 `2K-JPG` / `1K-JPG` zip 下载链接；解压到 `assets/external/textures/ambientcg_<id>/` |
| Fab 搜索 | `GET https://www.fab.com/i/listings/search?q=<q>&limit=24&is_free=true` | 公开 JSON；`is_free=true` **过滤是模糊的**（返回 24 条里仅约 16 条 `isFree==true`），脚本二次过滤；共 36 词 |
| Fab 详情 | `GET https://www.fab.com/i/listings/<uid>` | 公开 JSON：描述、作者、licenses、formats、FAQ；价格由 `priceTierId`（`USD_xxxx`）换算 |
| 网页检索 | Tavily（mcp__tavily__tavily_search） | 用于发现 Fab listing 候选与交叉验证（如 `site:fab.com/listings ...`）；不用于下载 |

> **HTTP 细节**：Poly Haven API 对默认 Python UA 返回 **403**，统一加桌面浏览器 UA 后正常；本机 Python `urllib` 对 Poly Haven CDN 出现连接挂起（0 字节），已改为 `curl.exe` 子进程下载（见 §6）。全程无浏览器、无 CUA、无登录态。

### 1.3 许可与取舍原则

- 只下载 **明确 CC0** 的 Poly Haven / ambientCG 资产；Fab 只列候选不下载（需 Epic 登录）。
- 优先 **写实、可无缝平铺、可用于 UE PBR** 的 2K 材质；风格化低模、卡通、低分辨率一概不下载。
- 每套贴图至少含 BaseColor + **DirectX 法线** + Roughness；AO / Displacement 视体积取舍。
- 贴图/HDRI/模型均控制在预算内，**宁精勿滥**（未下载的候选与落选原因见 §4.2 / §5）。

---

## 2. 已下载资产 · 总览

```text
assets/external/
├── manifest.json                    # 机读清单（52 项 / 242 文件 / 408.75 MB）
├── SOURCES.md                       # 人读来源/作者/许可/文件表（自动生成）
├── textures/                        # 28 套 Poly Haven + 3 套 ambientCG  = 31 套 / 231.37 MB
│   ├── asphalt_02/  ...  (28 个 Poly Haven 材质目录，文件名保留下载原名：*_diff_2k.jpg, *_nor_dx_2k.jpg, *_rough_2k.jpg, *_ao_2k.jpg, *_disp_2k.jpg)
│   └── ambientcg_RoofingTiles015A/  ambientcg_Metal048A/  ambientcg_Metal050A/   (Color / NormalDX / NormalGL / Roughness / AO / Displacement / Metalness ...)
├── hdr/                             # 3 张 4K Pure Sky .hdr  = 55.48 MB
└── models/                          # Poly Haven CC0 glTF 2K 包 = 18 个 / 121.9 MB
    ├── modular_wooden_pier/  concrete_road_barrier/  wooden_crate_01/  wooden_crate_02/  barrel_03/  street_lamp_01/  old_tyre/
    ├── rock_moss_set_01/  rock_moss_set_02/  rock_07/  wine_barrel_01/  wicker_basket_01/  Lantern_01/  shrub_03/  fern_02/
    └── chinese_stool/  chinese_tea_table/  chinese_cabinet/
```

| 类别 | 项数 | 文件数 | 体积 | 预算 | 结果 |
|---|---:|---:|---:|---:|---|
| 贴图材质（PBR） | 31 | 146 | 231.37 MB | 250 MB | ✅ |
| HDRI 4K | 3 | 3 | 55.48 MB | 60 MB | ✅ |
| CC0 模型（glTF 2K） | 18 | 93 | 121.9 MB | 150 MB | ✅ |
| **合计** | **52** | **242** | **408.75 MB** | 460 MB | ✅ |

> 说明：`assets/external` 之外，`tools/asset-scout/cache/` 保存了上游 API 原始 JSON、缩略图/预览拼图、Fab 原始检索 JSON（审计用，**不计入**上表预算）；`tools/asset-scout/cache/zips/` 中的 ambientCG zip 解压后已删除（`--keep-zips` 可保留）。

---

## 3. 已下载资产 · 明细

### 3.1 贴图材质（PBR，CC0，全部 tileable）

**选材预览拼图**（下载前实际看的 256–300 px 缩略图，仅用于复核选型；最终以 2K 文件为准）：

- 公路篇：[A_road](../tools/asset-scout/cache/tex_previews/_A_road.jpg) · [B_bark_metal_conc](../tools/asset-scout/cache/tex_previews/_B_bark_metal_conc.jpg)
- 运河篇/木石：[C_wood_paving](../tools/asset-scout/cache/tex_previews/_C_wood_paving.jpg) · [D_wall_roof](../tools/asset-scout/cache/tex_previews/_D_wall_roof.jpg)
- ambientCG 备选：[acg_previews/_contact.jpg](../tools/asset-scout/cache/acg_previews/_contact.jpg)

**先看这 12 套（每场景 6 套主材质）**：

- 公路：`asphalt_02`（龟裂主路）、`gravel_floor_02`（碎石路肩）、`leafy_grass`（黄绿草甸）、`pine_bark`（松干）、`corrugated_iron_02`（仓库镀锌瓦楞）、`concrete_wall_007`（挡土墙/冷库基座）。
- 运河：`cobblestone_pavement`（青石板街）、`castle_wall_slates`（青石驳岸）、`worn_mossy_plasterwall`（水渍粉墙）、`grey_roof_tiles`（青灰瓦）、`brown_planks_03`（船木）、`bark_willow_02`（垂柳干）。

#### 3.1.1 Poly Haven 贴图（28 套；BaseColor + `nor_dx` + Roughness，多数含 AO / Displacement）

| # | 材质（slug）· 本地目录 | 作者 | 许可 | 分辨率 | 含贴图 | 物理尺寸 | 大小 | 场景 | 用途建议 / 备注 |
|---:|---|---|---|---|---|---:|---:|---|---|
| 1 | **[Asphalt 02](https://polyhaven.com/a/asphalt_02)** (`asphalt_02`) · [asphalt_02/](../assets/external/textures/asphalt_02/) | Rob Tuytel | CC0 | 2K | BC, N-DX, R, AO, Disp | 3.0×3.0 m | 13.5 MB | highway | 公路篇：主干沥青路面（带龟裂、粗粒）主材质。2K JPG；连续无缝；米制物理尺寸约 3m x 3m |
| 2 | **[Asphalt 04](https://polyhaven.com/a/asphalt_04)** (`asphalt_04`) · [asphalt_04/](../assets/external/textures/asphalt_04/) | Jenelle van Heerden, Sergej Majboroda | CC0 | 2K | BC, N-DX, R, AO | 4.04×4.04 m | 13.0 MB | highway | 公路篇：较细/较干净的沥青（修补段、路肩停车带、与 asphalt_02 混铺）。2K JPG；连续无缝 |
| 3 | **[Gravel Floor 02](https://polyhaven.com/a/gravel_floor_02)** (`gravel_floor_02`) · [gravel_floor_02/](../assets/external/textures/gravel_floor_02/) | Jenelle van Heerden, Dimitrios Savva | CC0 | 2K | BC, N-DX, R, AO | 2.0×2.0 m | 17.6 MB | highway | 公路篇：路肩细碎石/砂砾。2K JPG；连续无缝；画面偏亮灰，可乘色调整 |
| 4 | **[Gravel Road](https://polyhaven.com/a/gravel_road)** (`gravel_road`) · [gravel_road/](../assets/external/textures/gravel_road/) | Amal Kumar | CC0 | 1K | BC, N-DX, R, AO | 2.0×2.0 m | 2.5 MB | highway | 公路篇：土/碎石施工便道、路肩泥土过渡。1K JPG；连续无缝；用于次近景 |
| 5 | **[Leafy Grass](https://polyhaven.com/a/leafy_grass)** (`leafy_grass`) · [leafy_grass/](../assets/external/textures/leafy_grass/) | Charlotte Baglioni | CC0 | 2K | BC, N-DX, R, AO, Disp | 2.0×2.0 m | 19.8 MB | highway | 公路篇：黄绿相间的草甸/路堤草坡（主草地）。2K JPG；连续无缝；自带枯叶，正好呼应黄昏海岸 |
| 6 | **[Withered Grass](https://polyhaven.com/a/withered_grass)** (`withered_grass`) · [withered_grass/](../assets/external/textures/withered_grass/) | Charlotte Baglioni | CC0 | 1K | BC, N-DX, R, AO | 2.0×2.0 m | 4.4 MB | highway | 公路篇：干草/枯黄草带、草垛与荒草坡。1K JPG；连续无缝 |
| 7 | **[Dry Mud Field 001](https://polyhaven.com/a/dry_mud_field_001)** (`dry_mud_field_001`) · [dry_mud_field_001/](../assets/external/textures/dry_mud_field_001/) | Rob Tuytel, Rico Cilliers | CC0 | 2K | BC, N-DX, R, AO | 3.0×3.0 m | 6.4 MB | highway | 公路篇：田埂/干裂农田/裸土过渡。2K JPG；连续无缝；体积小 |
| 8 | **[Pine Bark](https://polyhaven.com/a/pine_bark)** (`pine_bark`) · [pine_bark/](../assets/external/textures/pine_bark/) | Dimitrios Savva | CC0 | 2K | BC, N-DX, R, AO | 2.0×2.0 m | 12.7 MB | highway | 公路篇：松树树干（海岸松/山地松）。2K JPG；连续无缝；适合圆柱 UV |
| 9 | **[Japanese Camphor Bark](https://polyhaven.com/a/japanese_camphor_bark)** (`japanese_camphor_bark`) · [japanese_camphor_bark/](../assets/external/textures/japanese_camphor_bark/) | Charlotte Baglioni | CC0 | 1K | BC, N-DX, R, AO | 1.8×1.8 m | 3.8 MB | highway, canal | 公路篇/运河篇：阔叶树（香樟）树干、岸边杂木。1K JPG；连续无缝；香樟是江南常见树种 |
| 10 | **[Corrugated Iron 02](https://polyhaven.com/a/corrugated_iron_02)** (`corrugated_iron_02`) · [corrugated_iron_02/](../assets/external/textures/corrugated_iron_02/) | Jenelle van Heerden, Sergej Majboroda | CC0 | 2K | BC, N-DX, R, AO | 2.7×2.7 m | 9.3 MB | highway | 公路篇：仓库/冷库外墙镀锌波纹铁皮、集装箱侧板。2K JPG；连续无缝；法线带波纹，适合平铺 |
| 11 | **[Concrete Wall 007](https://polyhaven.com/a/concrete_wall_007)** (`concrete_wall_007`) · [concrete_wall_007/](../assets/external/textures/concrete_wall_007/) | Dario Barresi, Rico Cilliers, Charlotte Baglioni | CC0 | 2K | BC, N-DX, R, AO | 2.16×2.16 m | 10.3 MB | highway | 公路篇：混凝土挡土墙、冷库月台、桥墩。2K JPG；连续无缝；带模板接缝 |
| 12 | **[Weathered Brown Planks](https://polyhaven.com/a/weathered_brown_planks)** (`weathered_brown_planks`) · [weathered_brown_planks/](../assets/external/textures/weathered_brown_planks/) | Dimitrios Savva, Rico Cilliers | CC0 | 2K | BC, N-DX, R, AO | 1.8×1.8 m | 3.5 MB | highway, canal | 公路篇/运河篇：货箱、托盘、木板箱、临时围挡。2K JPG；连续无缝；横向木板 |
| 13 | **[Cobblestone Pavement](https://polyhaven.com/a/cobblestone_pavement)** (`cobblestone_pavement`) · [cobblestone_pavement/](../assets/external/textures/cobblestone_pavement/) | Charlotte Baglioni | CC0 | 2K | BC, N-DX, R, AO | 2.5×2.5 m | 9.3 MB | canal | 运河篇：青石板主街/巷道路面（规整石板）。2K JPG；连续无缝；偏暖灰，可降饱和成青色 |
| 14 | **[Monastery Stone Floor](https://polyhaven.com/a/monastery_stone_floor)** (`monastery_stone_floor`) · [monastery_stone_floor/](../assets/external/textures/monastery_stone_floor/) | Amal Kumar | CC0 | 1K | BC, N-DX, R, AO | 1.8×1.8 m | 2.9 MB | canal | 运河篇：大块不规则青石板、码头/桥头铺地。1K JPG；连续无缝；次近景 |
| 15 | **[Mossy Cobblestone](https://polyhaven.com/a/mossy_cobblestone)** (`mossy_cobblestone`) · [mossy_cobblestone/](../assets/external/textures/mossy_cobblestone/) | Sơn Nguyễn | CC0 | 2K | BC, N-DX, R, AO | 2.0×2.0 m | 14.0 MB | canal | 运河篇：湿滑苔藓卵石巷、水埠头、桥下小路。2K JPG；连续无缝；自带苔藓 |
| 16 | **[Castle Wall Slates](https://polyhaven.com/a/castle_wall_slates)** (`castle_wall_slates`) · [castle_wall_slates/](../assets/external/textures/castle_wall_slates/) | Rob Tuytel | CC0 | 2K | BC, N-DX, R, AO | 2.5×2.5 m | 10.2 MB | canal | 运河篇：青石砌驳岸/河埠石墙（块石 ashlar）。2K JPG；连续无缝；灰青石色 |
| 17 | **[Mossy Stone Wall](https://polyhaven.com/a/mossy_stone_wall)** (`mossy_stone_wall`) · [mossy_stone_wall/](../assets/external/textures/mossy_stone_wall/) | Amal Kumar | CC0 | 1K | BC, N-DX, R, AO | 2.0×2.0 m | 3.4 MB | canal | 运河篇：老墙基、水渍石墙、驳岸水位线以下。1K JPG；连续无缝；深色苔石 |
| 18 | **[Worn Mossy Plasterwall](https://polyhaven.com/a/worn_mossy_plasterwall)** (`worn_mossy_plasterwall`) · [worn_mossy_plasterwall/](../assets/external/textures/worn_mossy_plasterwall/) | Amal Kumar | CC0 | 2K | BC, N-DX, R, AO | 1.8×1.8 m | 12.5 MB | canal | 运河篇：江南粉墙（带水渍、霉斑、苔痕）——重点材质。2K JPG；连续无缝；灰白偏冷，可乘浅暖色 |
| 19 | **[White Plaster 02](https://polyhaven.com/a/white_plaster_02)** (`white_plaster_02`) · [white_plaster_02/](../assets/external/textures/white_plaster_02/) | Rob Tuytel | CC0 | 1K | BC, N-DX, R, AO | 1.0×1.0 m | 2.0 MB | canal | 运河篇：较干净的白粉墙/山墙内侧、马头墙。1K JPG；连续无缝 |
| 20 | **[Grey Roof Tiles](https://polyhaven.com/a/grey_roof_tiles)** (`grey_roof_tiles`) · [grey_roof_tiles/](../assets/external/textures/grey_roof_tiles/) | Rob Tuytel | CC0 | 2K | BC, N-DX, R, AO | 3.0×3.0 m | 5.5 MB | canal | 运河篇：青灰瓦屋面（主屋顶材质，带潮湿苔藓）。2K JPG；连续无缝；小瓦叠铺近似中国青瓦 |
| 21 | **[Brown Planks 03](https://polyhaven.com/a/brown_planks_03)** (`brown_planks_03`) · [brown_planks_03/](../assets/external/textures/brown_planks_03/) | Rob Tuytel | CC0 | 2K | BC, N-DX, R, AO | 1.0×1.0 m | 7.4 MB | canal | 运河篇：船体木板、船篷、码头木桩（旧船木）。2K JPG；连续无缝；Poly Haven 标签含 boat |
| 22 | **[Dark Planks](https://polyhaven.com/a/dark_planks)** (`dark_planks`) · [dark_planks/](../assets/external/textures/dark_planks/) | Rob Tuytel | CC0 | 2K | BC, N-DX, R, AO | 2.0×2.0 m | 5.8 MB | canal | 运河篇：深色旧木板、船舱/檐下木作、老门板。2K JPG；连续无缝；横向深色旧板 |
| 23 | **[Bamboo Wall](https://polyhaven.com/a/bamboo_wall)** (`bamboo_wall`) · [bamboo_wall/](../assets/external/textures/bamboo_wall/) | Amal Kumar | CC0 | 1K | BC, N-DX, R, AO | 2.0×2.0 m | 2.4 MB | canal | 运河篇：竹竿/竹篱/竹棚、船篷骨架、竹制招牌。1K JPG；连续无缝；竖向竹秆 |
| 24 | **[Quatrefoil Jacquard Fabric](https://polyhaven.com/a/quatrefoil_jacquard_fabric)** (`quatrefoil_jacquard_fabric`) · [quatrefoil_jacquard_fabric/](../assets/external/textures/quatrefoil_jacquard_fabric/) | colormass, Rico Cilliers | CC0 | 1K | BC, N-DX, R | 0.28×0.28 m | 2.5 MB | canal | 运河篇：红灯笼绢布/红绸、节庆布幔、船头红绸。1K JPG；连续无缝；暗纹红提花，做灯笼纸可加自发光与透光 |
| 25 | **[Cotton Jersey](https://polyhaven.com/a/cotton_jersey)** (`cotton_jersey`) · [cotton_jersey/](../assets/external/textures/cotton_jersey/) | colormass, Rico Cilliers | CC0 | 1K | BC, N-DX, R | 0.26×0.26 m | 2.1 MB | canal | 运河篇：米色帆布/船篷布/遮阳篷/麻袋。1K JPG；连续无缝；素色棉织，可调成土黄帆布色 |
| 26 | **[Bark Willow 02](https://polyhaven.com/a/bark_willow_02)** (`bark_willow_02`) · [bark_willow_02/](../assets/external/textures/bark_willow_02/) | Charlotte Baglioni | CC0 | 1K | BC, N-DX, R, AO | 2.15×2.15 m | 3.8 MB | canal | 运河篇：垂柳树干/老柳树（河岸主角树）。1K JPG；连续无缝；深裂树皮 |
| 27 | **[Mossy Rock](https://polyhaven.com/a/mossy_rock)** (`mossy_rock`) · [mossy_rock/](../assets/external/textures/mossy_rock/) | Rob Tuytel | CC0 | 1K | BC, N-DX, R, AO | 3.0×3.0 m | 3.4 MB | canal, highway | 运河篇/公路篇：长苔石块、驳岸压顶石、山涧石。1K JPG；连续无缝；苔藓+岩石 |
| 28 | **[Brown Leather](https://polyhaven.com/a/brown_leather)** (`brown_leather`) · [brown_leather/](../assets/external/textures/brown_leather/) | Rob Tuytel | CC0 | 1K | BC, N-DX, R, AO | 0.4×0.4 m | 2.5 MB | highway, canal | 公路篇：重卡座椅/方向盘包覆、皮箱；运河篇：船工皮具。1K JPG；连续无缝；细纹棕皮 |

> 图例：**BC**=BaseColor(sRGB) · **N-DX**=DirectX 法线（UE 直接用，绿通道向下） · **R**=Roughness(线性) · **AO**=Ambient Occlusion(线性) · **Disp**=Displacement/Height(线性，JPG 8-bit)。全部为 JPG、无缝平铺、**物理尺寸来自 Poly Haven 元数据**（可据此设 UV 缩放，例如沥青 3 m × 3 m 一格）。

#### 3.1.2 ambientCG 贴图（3 套，补 Poly Haven 没有的金属/瓦面；含 `NormalDX`）

| # | 材质（assetId）· 本地目录 | 来源 · 作者 | 许可 | 分辨率 | 含贴图 | 大小 | 场景 | 用途建议 / 备注 |
|---:|---|---|---|---|---|---:|---|---|
| 1 | **[Roofing Tiles 015 A](https://ambientcg.com/a/RoofingTiles015A)** (`RoofingTiles015A`) · [RoofingTiles015A/](../assets/external/textures/ambientcg_RoofingTiles015A/) | ambientCG · ambientCG (Lennart Demes) | CC0 | 2K | BC, N-DX, N-GL, R, AO, Disp, Opacity, Other, Other, Other, Other, Other（含 N-GL 备用） | 11.5 MB | canal | 运河篇：灰瓦/石板瓦屋面备选（规整方瓦，与 Poly Haven grey_roof_tiles 二选一或混用）。ambientCG 2K-JPG zip；含 Color/NormalDX/NormalGL/Roughness/AO/Displacement；连续无缝 |
| 2 | **[Metal 048 A](https://ambientcg.com/a/Metal048A)** (`Metal048A`) · [Metal048A/](../assets/external/textures/ambientcg_Metal048A/) | ambientCG · ambientCG (Lennart Demes) | CC0 | 2K | BC, N-DX, N-GL, R, Disp, M, Other, Other, Other, Other, Other（含 N-GL 备用） | 6.4 MB | canal, highway | 运河篇：黄铜灯笼骨架/门环/船钉；公路篇：铜管件、装饰金属。ambientCG 2K-JPG zip；光洁黄铜；含 Metalness |
| 3 | **[Metal 050 A](https://ambientcg.com/a/Metal050A)** (`Metal050A`) · [Metal050A/](../assets/external/textures/ambientcg_Metal050A/) | ambientCG · ambientCG (Lennart Demes) | CC0 | 2K | BC, N-DX, N-GL, R, Disp, M, Other, Other, Other, Other, Other（含 N-GL 备用） | 6.8 MB | highway | 公路篇：拉丝铝板（冷藏车厢体/侧裙/油箱/栏杆）。ambientCG 2K-JPG zip；干净铝；含 Metalness |

> ambientCG zip 同时给了 `NormalDX` 与 `NormalGL`：**UE 只导入 `NormalDX`**；`NormalGL` 仅留作备份/给 Blender。`Roughness`、`AmbientOcclusion`、`Metalness` 均为灰度线性图（导入 UE 关闭 sRGB）。`Metal048A` 为光洁黄铜、`Metal050A` 为干净拉丝铝，金属度靠 `Metalness` 贴图，BaseColor 应作为金属底色而非纯色。

#### 3.1.3 UE 导入参数速查

| 贴图 | Compression / sRGB | 备注 |
|---|---|---|
| `*_diff_*` / `*_Color`（BaseColor） | sRGB **On**；Default (DXT1/5) 或 BC7 | 若做 Nanite/高保真可 BC7 |
| `*_nor_dx_*` / `*_NormalDX` | sRGB **Off**；Normalmap (BC5) | **DirectX，直接可用**；不要勾 Flip Green |
| `*_rough_*` / `*_Roughness` | sRGB **Off**；Masks / Grayscale | 可打包进 ORM |
| `*_ao_*` / `*_AmbientOcclusion` | sRGB **Off**；Masks | 也可塞进 ORM 的 R 通道 |
| `*_disp_*` / `*_Displacement` | sRGB **Off**；Grayscale / BC4 | 8-bit JPG，仅作视差/置换辅助；要 16-bit 请回 API 取 PNG/EXR |
| `*_NormalGL`（ambientCG） | — | **不要导入 UE**；如需给 Blender 用才保留 |

材质实例建议：草地/粉墙/瓦面用 `Lerp` + 噪声/顶点色叠加第二套贴图做色差与污渍；`worn_mossy_plasterwall` 上沿压暗、下沿偏绿可模拟江南水汽；`grey_roof_tiles` 与 `ambientcg_RoofingTiles015A` 可做干/湿两套。

### 3.2 HDRI（Poly Haven Pure Sky，4K Radiance `.hdr`，CC0）

选材时看过的 10 张 HDRI 预览拼图（第一列为日落地平线，后几行为蓝天白云候选）：

![HDRI 候选预览拼图](../tools/asset-scout/cache/hdri_previews/_contact.jpg)

| # | 角色 | 名称（slug）· 文件 | 作者 | 许可 | 分辨率 / 格式 | 大小 | 场景 | 用途建议 / 备注 |
|---:|---|---|---|---|---|---:|---|---|
| 1 | `highway_sunset_primary` | **[Kloppenheim 06 (Pure Sky)](https://polyhaven.com/a/kloppenheim_06_puresky)** (`kloppenheim_06_puresky`) · [highway_dusk_kloppenheim_06_puresky_4k.hdr](../assets/external/hdr/highway_dusk_kloppenheim_06_puresky_4k.hdr) | Greg Zaal, Jarod Guest | CC0 | 4K 4096×2048 · Radiance RGBE `.hdr` · EV 12 | 17.4 MB | highway | 公路篇主用：金色低角度黄昏/日落 + 戏剧性云层，暖橙地平线，适合冷链重卡剪影。Poly Haven pure sky，无地面/现代地标；4K Radiance .hdr；EV 约 12 |
| 2 | `highway_sunset_alternate` | **[Belfast Sunset (Pure Sky)](https://polyhaven.com/a/belfast_sunset_puresky)** (`belfast_sunset_puresky`) · [highway_sunset_belfast_sunset_puresky_4k.hdr](../assets/external/hdr/highway_sunset_belfast_sunset_puresky_4k.hdr) | Greg Zaal, Dimitrios Savva, Jarod Guest | CC0 | 4K 4096×2048 · Radiance RGBE `.hdr` · EV 12 | 17.4 MB | highway | 公路篇备选：太阳贴地平线的暖色日落，云层更薄、对比柔和，适合长直公路逆光。Poly Haven pure sky；4K .hdr；EV 约 12 |
| 3 | `canal_afternoon_primary` | **[Kloofendal 48d Partly Cloudy (Pure Sky)](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky)** (`kloofendal_48d_partly_cloudy_puresky`) · [canal_afternoon_kloofendal_48d_partly_cloudy_puresky_4k.hdr](../assets/external/hdr/canal_afternoon_kloofendal_48d_partly_cloudy_puresky_4k.hdr) | Greg Zaal, Jarod Guest | CC0 | 4K 4096×2048 · Radiance RGBE `.hdr` · EV 21 | 20.7 MB | canal | 运河篇主用：午后明亮蓝天 + 大朵白云，高对比阳光，水面反光与白墙高光都好看。Poly Haven pure sky；4K .hdr；EV 约 21 |

- **公路篇主用**：`highway_dusk_kloppenheim_06_puresky_4k.hdr` —— 金色低角度夕阳 + 戏剧性云层，暖橙地平线（预览拼图左下最暖的一张），适合冷链重卡逆光剪影与云岭山道。
- **公路篇备选**：`highway_sunset_belfast_sunset_puresky_4k.hdr` —— 太阳贴在云带后、低对比柔暖，适合长直海岸公路；两张同 17.4 MB，若严格只要 2 张可删这张备选（删后 HDRI 共 38.1 MB）。
- **运河篇主用**：`canal_afternoon_kloofendal_48d_partly_cloudy_puresky_4k.hdr` —— 明亮午后蓝天 + 大朵积云，高对比（EV 21），白墙高光、青瓦反光与水面倒影都合适。
- 三张都是 **pure sky**（无地面、无现代地标），可直接做 UE SkyLight Cubemap / HDRIBackdrop；导入时 Texture 关闭 sRGB、用 HDR 压缩（或转 EXR 后导入）。

### 3.3 可直接复用的 CC0 模型（Poly Haven，18 个，glTF 2K 包）

| # | 模型（slug）· 本地目录 | 作者 | 面数 | 尺寸 (m) | 场景 | 大小 | 用途建议 / 备注 |
|---:|---|---|---:|---|---|---:|---|
| 1 | **[Modular Wooden Pier](https://polyhaven.com/a/modular_wooden_pier)** (`modular_wooden_pier`) · [modular_wooden_pier/](../assets/external/models/modular_wooden_pier/) | Rico Cilliers | 84780 | 3.1×19.03×7.52 m | canal | 23.1 MB | 运河篇：模块化木栈桥/码头（船靠岸、水埠头）——最优先复用。CC0；glTF 2K 包（贴图含 OpenGL 法线，UE 导入需翻绿通道）；84k tris |
| 2 | **[Concrete Road Barrier](https://polyhaven.com/a/concrete_road_barrier)** (`concrete_road_barrier`) · [concrete_road_barrier/](../assets/external/models/concrete_road_barrier/) | Amal Kumar | 80776 | 1.55×0.64×0.84 m | highway | 11.0 MB | 公路篇：混凝土防撞墩/施工围挡，放在冷链车检查站或服务区入口。CC0；glTF 2K 包；约 80k tris；含位移贴图 |
| 3 | **[Wooden Crate 01](https://polyhaven.com/a/wooden_crate_01)** (`wooden_crate_01`) · [wooden_crate_01/](../assets/external/models/wooden_crate_01/) | James Ray Cock | 6576 | 0.83×0.41×0.35 m | highway, canal | 8.3 MB | 公路篇/运河篇：木货箱（冷链车尾/仓库月台/码头堆货）。CC0；glTF 2K 包；约 6.6k tris |
| 4 | **[Wooden Crate 02](https://polyhaven.com/a/wooden_crate_02)** (`wooden_crate_02`) · [wooden_crate_02/](../assets/external/models/wooden_crate_02/) | James Ray Cock, Jurita Burger | 5176 | 1.17×0.53×0.46 m | highway, canal | 8.2 MB | 公路篇/运河篇：木货箱变体（不同磨损，成组堆叠）。CC0；glTF 2K 包；约 5.2k tris |
| 5 | **[Barrel 03](https://polyhaven.com/a/barrel_03)** (`barrel_03`) · [barrel_03/](../assets/external/models/barrel_03/) | Serhii Khromov | 1473 | 0.63×0.64×0.93 m | highway | 2.1 MB | 公路篇：金属油桶/柴油桶（重卡服务区、维修点）。CC0；glTF 2K 包；约 1.5k tris |
| 6 | **[Street Lamp 01](https://polyhaven.com/a/street_lamp_01)** (`street_lamp_01`) · [street_lamp_01/](../assets/external/models/street_lamp_01/) | Josh Dean | 30610 | 0.7×0.39×3.87 m | highway | 5.9 MB | 公路篇：路灯（服务区/检查站/码头道路；现代工业风，视风格取舍）。CC0；glTF 2K 包；约 30.6k tris；透明灯罩贴图 |
| 7 | **[Old Tyre](https://polyhaven.com/a/old_tyre)** (`old_tyre`) · [old_tyre/](../assets/external/models/old_tyre/) | MP | 2880 | 0.6×0.16×0.6 m | highway, canal | 8.7 MB | 公路篇/运河篇：废旧轮胎（修车点、码头防撞护舷）。CC0；glTF 2K 包；约 2.9k tris |
| 8 | **[Rock Moss Set 01](https://polyhaven.com/a/rock_moss_set_01)** (`rock_moss_set_01`) · [rock_moss_set_01/](../assets/external/models/rock_moss_set_01/) | Kless Gyzen | 63127 | 8.0×6.95×1.77 m | canal, highway | 3.3 MB | 运河篇/公路篇：长苔岩石组（河岸、驳岸缝隙、山道边）。CC0；glTF 2K 包；约 63k tris；含多块石头 |
| 9 | **[Rock Moss Set 02](https://polyhaven.com/a/rock_moss_set_02)** (`rock_moss_set_02`) · [rock_moss_set_02/](../assets/external/models/rock_moss_set_02/) | Kless Gyzen | 57647 | 8.28×3.41×1.37 m | canal, highway | 3.6 MB | 运河篇/公路篇：长苔岩石组变体（与 set_01 混摆防重复）。CC0；glTF 2K 包；约 57.6k tris |
| 10 | **[Rock 07](https://polyhaven.com/a/rock_07)** (`rock_07`) · [rock_07/](../assets/external/models/rock_07/) | Jenelle van Heerden | 27830 | 0.17×0.32×0.14 m | highway | 6.3 MB | 公路篇：路侧大块风化山石/云岭山道落石。CC0；glTF 2K 包；约 27.8k tris |
| 11 | **[Wine Barrel 01](https://polyhaven.com/a/wine_barrel_01)** (`wine_barrel_01`) · [wine_barrel_01/](../assets/external/models/wine_barrel_01/) | James Ray Cock | 10820 | 0.74×0.76×0.87 m | canal | 2.2 MB | 运河篇：旧木桶（酒肆/码头/船舱货物）。CC0；glTF 2K 包；约 10.8k tris |
| 12 | **[Wicker Basket 01](https://polyhaven.com/a/wicker_basket_01)** (`wicker_basket_01`) · [wicker_basket_01/](../assets/external/models/wicker_basket_01/) | Kuutti Siitonen | 22276 | 0.38×0.3×0.12 m | canal | 8.4 MB | 运河篇：竹/藤编篮（船头货篮、岸边摊位；补充无真正竹编模型的缺口）。CC0；glTF 2K 包；约 22.3k tris |
| 13 | **[Lantern 01](https://polyhaven.com/a/Lantern_01)** (`Lantern_01`) · [Lantern_01/](../assets/external/models/Lantern_01/) | Rajil Jose Macatangay | 33902 | 0.12×0.1×0.29 m | canal, highway | 3.0 MB | 运河篇：复古金属提灯/风灯（船头、码头、仓库门口）；非中式红灯笼，可改造。CC0；glTF 2K 包；约 33.9k tris；含玻璃材质 |
| 14 | **[Shrub 03](https://polyhaven.com/a/shrub_03)** (`shrub_03`) · [shrub_03/](../assets/external/models/shrub_03/) | Rico Cilliers | 16955 | 1.37×0.15×0.4 m | highway, canal | 4.5 MB | 公路篇/运河篇：草甸/田埂灌木（点缀草坡与河岸）。CC0；glTF 2K 包；约 17k tris；带 Alpha |
| 15 | **[Fern 02](https://polyhaven.com/a/fern_02)** (`fern_02`) · [fern_02/](../assets/external/models/fern_02/) | Rob Tuytel, Rico Cilliers | 6232 | 1.97×1.72×0.43 m | canal | 3.4 MB | 运河篇：林下蕨类/阴湿河边地被。CC0；glTF 2K 包；约 6.2k tris；带 Alpha |
| 16 | **[Chinese Stool](https://polyhaven.com/a/chinese_stool)** (`chinese_stool`) · [chinese_stool/](../assets/external/models/chinese_stool/) | Kirill Sannikov | 1090 | 0.6×0.51×0.63 m | canal | 6.8 MB | 运河篇：中式方凳（船舱/茶肆/廊下）。CC0；glTF 2K 包；约 1.1k tris；中式家具系列 |
| 17 | **[Chinese Tea Table](https://polyhaven.com/a/chinese_tea_table)** (`chinese_tea_table`) · [chinese_tea_table/](../assets/external/models/chinese_tea_table/) | Kirill Sannikov | 2508 | 0.84×0.84×0.5 m | canal | 6.0 MB | 运河篇：中式茶几（船舱/茶肆）。CC0；glTF 2K 包；约 2.5k tris；中式家具系列 |
| 18 | **[Chinese Cabinet](https://polyhaven.com/a/chinese_cabinet)** (`chinese_cabinet`) · [chinese_cabinet/](../assets/external/models/chinese_cabinet/) | Kirill Sannikov | 15668 | 1.26×0.55×2.87 m | canal | 7.2 MB | 运河篇：中式旧木柜（船舱/茶肆/民居室内）。CC0；glTF 2K 包；约 15.7k tris；中式家具系列 |

**模型导入 UE 的注意点（重要）**

- 这些是 Poly Haven 官方 **glTF 2.0 2K 包**：`*.gltf` + `*.bin` + `textures/*_diff_2k.jpg` / `*_nor_gl_2k.jpg` / `*_arm_2k.jpg`（部分含 alpha/mask/opacity）。
- ⚠️ **glTF 包内法线是 `nor_gl`（OpenGL，绿通道向上）**，与 UE 的 DirectX 法线相反：导入后对法线贴图勾选 **Flip Green Channel**（或在 Blender 里 Normal Map 节点前翻绿后重导），否则凹凸方向反了。
- `*_arm_2k.jpg` 是打包图：**R=AO，G=Roughness，B=Metallic**；可在 UE 里用通道拆分/打包成 ORM，或直接改为三张灰度图。
- 贴图是 2K JPG；`modular_wooden_pier`（84k tris）、`concrete_road_barrier`（~80k tris）面数偏高但 UE5 无压力；`wooden_crate_01/02` 可堆叠当货箱；`rock_moss_set_01/02` 可拆成多块单石；`chinese_stool / chinese_tea_table / chinese_cabinet` 是 1k–16k tris 的中式家具，适合船舱/茶肆。
- 模型没有动画/绑定；`Lantern_01` 含玻璃材质；`ferrules/shrub_03` 带 Alpha 贴图，需设 Masked/Two-sided 叶片材质。

---

## 4. Fab 免费模型候选（Top 20）与付费备选

### 4.0 检索口径与可信度

- **检索时间**：2026-12-20（UTC+8）。已保存原始 JSON 在 `tools/asset-scout/cache/fab/`，可复查。
- **方法**：`fab_search.py` 用 36 条词（重卡/挂车、木船/画舫、江南/中式建筑、瓦屋顶/石桥、垂柳/竹/松、灯笼/木箱/码头/仓库/路灯等）请求公开搜索 API，参数 `is_free=true`（该过滤偏松，返回的 24 条里只有约 16 条真是 `isFree==true`，脚本二次过滤），去重后 **202 条免费 listing**；随后用 `fab_details.py` 拉取 **40 条免费 + 23 条付费参考** 的详情（价格、许可、格式、描述、FAQ）。
- **价格 / 许可**：Fab 详情 API 的价格以 CNY 返回（本机地区），表中美元为 `priceTierId` 里 `USD_xxxx` 换算值；免费项为 `$0`。免费候选几乎全部是 **CC-BY**（卖家上传、需署名，**不是 CC0**），少数是 Fab Standard（Personal/Professional）的免费包。**下载前请在 listing 页再核对许可、作者与是否为原创/AI 内容。**
- **未下载**：Fab 下载需要 Epic 登录，本任务遵守约定不用浏览器、不下载 Fab 文件；以下为「登录后值得领取」清单。
- **表内体积**来自搜索 API 的 `fileSizesRange`（最大包体，未标注则写「未标注」）；`★` 为平均评分（评价数）。

### 4.1 免费候选 Top 20（全部 `$0`，均可先登录领取）

| # | 资产（Fab 链接） | 作者 | 价格 / 许可 | 格式 · 体积 | 适用 | 推荐理由 / UE 与风格提示 |
|---:|---|---|---|---|---|---|
| 1 | **[Water Materials](https://www.fab.com/listings/063155ea-d9d2-4f29-b09f-33270b0bc861)** | tharlevfx | $0 · CC-BY · 4.6★/341 | Unreal Engine · 未标注 | 运河水面 | **免费池最直接可用的一项**：12 种水材质（海洋/河流/瀑布/泳池等）+ 8 种轻量变体，顶点色+材质参数控制水位/颜色/泡沫；4.6★/341 评价，长期免费。UE 原生。注意是 UE4 时代材质包，UE5 需检查着色模型/迁移；未标体积。 |
| 2 | **[Warehouse Loading Dock Kit - Dock Levelers, Roll-Up Doors & Props (Game-Ready, P](https://www.fab.com/listings/70b4b133-5f7e-47c6-bb75-2b3b3bb983c6)** | BEL1UM | $0 · CC-BY | Blender · 52.9 MB | 冷链仓库月台 | 月台调节板（带唇板/护角/橡胶缓冲）、卷帘门（关/半开/全开）、托盘、周转箱、护栏、锥桶、配电箱共 12 件；608–2,952 tris、1K PBR、带 LOD、真实尺度（米）。直接搭冷库装卸口/仓库外景。**仅 .blend**，需 Blender 转 FBX/GLB；约 52.9 MB。 |
| 3 | **[Industrial Warehouse Free Starter Pack – 5 Game-Ready Props](https://www.fab.com/listings/8974cf6e-b770-4666-a9b7-70a86f5e6b24)** | BrayanV2702 | $0 · CC-BY | Additional files, GLB, Blender, FBX, OBJ · ≤ 304.1 MB | 仓库/月台道具 | 5 件成品：手动托盘车、抽屉柜、托盘、果蔬筐、防撞护栏；2K PBR、LOD0/LOD1、含碰撞、真实尺度、每件两种新旧变体；BLEND/FBX/OBJ/GLB 全格式。304 MB 偏大但规格最高。 |
| 4 | **[Wooden Boat 1 JFG [Free Download]](https://www.fab.com/listings/2716fe7a-ce60-4007-b4d2-4d599f3131b8)** | JamyzGenius | $0 · CC-BY · 5.0★/1 | FBX, Converted Files · ≤ 202.7 MB | 木船底模（枫桥号候选） | **免费池最完整的写实木船**：2K PBR × 30 张贴图、6 材质、UV 分岛，5★(1)；FBX。可做「枫桥号」船体改造底模或码头停船。202.7 MB 偏大；**不是中式篷船**，篷/舱/橹/灯笼需自建。 |
| 5 | **[Semi Truck](https://www.fab.com/listings/f6458393-c1c8-42f5-98e0-d7ec71c76b1b)** | SpatialNeglect | $0 · CC-BY | FBX, Converted Files · ≤ 63.4 MB | 半挂拖头（重卡候选） | **免费池唯一像样的半挂拖头**：美式军卡民用版，FBX 63.4 MB；0 评价、无现代欧系造型、无冷藏挂车。适合远景/占位或改造为冷链拖头；导入后需重建 UE 材质并自建冷柜半挂。 |
| 6 | **[HighPoly Tree Model](https://www.fab.com/listings/2f1f43fe-fd59-42ff-967d-c8eb1a0785e7)** | Next Spring | $0 · CC-BY · 4.3★/6 | Unreal Engine, FBX · 25.7 MB | 公路主树（针叶/阔叶） | 单棵约 50 万三角面、支持 Nanite/Lumen、单叶材质+单树干材质可换，UE+FBX 25.7 MB，4.3★(6)。适合山道近景主树（非松/柳专用，需看形态）；配合 #7 做远景。 |
| 7 | **[Pine Tree Pack (Imposter)](https://www.fab.com/listings/1be6afff-f5db-4a8b-9fa3-ba554b9fe3f6)** | Next Spring | $0 · CC-BY · 5.0★/3 | Unreal Engine · 未标注 | 远景松林 | 15 张 billboard 贴图 + 3D imposter 模型，烘 AO/环境光，5★(3)，UE 原生；给云岭公路做低成本松林背景/林线。需 SM6；仅适合远景。 |
| 8 | **[Dock Pier](https://www.fab.com/listings/1c5a08b3-008e-4090-aa89-6902914ba895)** | Pixol3d | $0 · CC-BY · 5.0★/1 | FBX, Converted Files · ≤ 33.7 MB | 运河码头 | 渔码头组合体（低模 + 中分辨率贴图，FBX 33.7 MB，5★/1）；可与已下 PH `modular_wooden_pier` 组合/替换做河埠头/系船点；非江南样式，需换木纹。 |
| 9 | **[Old/Dry Bamboo Bridge](https://www.fab.com/listings/4a996a76-311d-4511-848d-23a6245e3dca)** | Pikas | $0 · CC-BY | FBX, Converted Files · ≤ 34.1 MB | 水巷竹桥/引桥 | 旧竹桥（2K 贴图，FBX 34.1 MB）；做小河汊便桥、码头引桥或竹脚手架细节，很贴水乡气质。作者 Pikas。 |
| 10 | **[Chinese lantern](https://www.fab.com/listings/26361467-9883-47d3-ac86-0db2824df6c0)** | lennajd | $0 · CC-BY | FBX · 7.4 MB | 红灯笼/灯串 | 中式灯笼串（数量可调、贴图可换），FBX 7.4 MB；配已下 `quatrefoil_jacquard_fabric` 红提花 + AGC 黄铜做近景灯笼/灯串。0 评价，需看面数贴图质量。 |
| 11 | **[KCISA -House Of Changwon](https://www.fab.com/listings/f663f513-e7ef-4bd3-b612-2f83ffb9cd9f)** | kcisa | $0 · CC-BY · 4.7★/43 | Unreal Engine · 未标注 | 东方古建参考/替身 | 韩国文化财厅免费 UE 原生传统韩屋院落，**4.7★/43**，质量与完成度高；不是江南民居（韩式木构+瓦顶），可作远景街角、建筑结构参考或改造底模。同类 KCISA 包 1.6–3.8 GB，下载前看体积。 |
| 12 | **[KHS - JoseonTongsinsaseon](https://www.fab.com/listings/af685d17-36bc-42d9-8ddc-887332ea3be8)** | KOREA HERITAGE SERVICE | $0 · CC-BY · 5.0★/2 | Unreal Engine · 未标注 | 传统木船参考 | 朝鲜通信使船（官方使船）UE 原生包，5★(2)；大型传统东亚木构船，可参考船壳/桅/缆/甲板做法。非小型内河篷船；主角「枫桥号」仍建议自建。 |
| 13 | **[Industrial Warehouse – Animated Sectional Doors & Control Panel (Blender)](https://www.fab.com/listings/e27b7526-a1a1-470a-b807-fe01871deae2)** | Daonware | $0 · CC-BY | FBX, Blender, Additional files · ≤ 198.8 MB | 冷库/仓库内景 | 完整现代仓库内外：2 樘可动画分段门+控制面板、工业吊灯、木屋架、混凝土柱、金属墙板、地砖；FBX/Blender 198.8 MB。做冷库内部/月台镜头；动画需在 Blender/UE 重放。 |
| 14 | **[Free - Warehouse Wooden Pallet](https://www.fab.com/listings/c1a98c17-5379-48b7-b129-216e21b6f423)** | AshenCut | $0 · CC-BY | FBX, Blender, GLB, Unreal Engine · ≤ 23.3 MB | 木托盘 | 写实木托盘：Blender 1,120 顶点 / UE 1,928 顶点，2K Base/Normal/Height/ORM，真实尺度，FBX/GLB/Blender/UE 23.3 MB；冷链货物托盘、堆垛、散落道具。 |
| 15 | **[Wooden Box 1v3](https://www.fab.com/listings/140fb9a2-74dd-4b1d-8f2d-5d83b581bb35)** | Simple Assets Store | $0 · CC-BY · 5.0★/1 | FBX, Converted Files · ≤ 43.7 MB | 货箱（高模 LOD） | 4K PBR（BaseColor/Normal/AO-Rough-Metal）、带 LOD，5★(1)，FBX 43.7 MB；近景冷链货物/码头货堆。同系列 1v1–1v9 可扩展。 |
| 16 | **[Road Street Light](https://www.fab.com/listings/96b43178-7ec2-4d70-b44a-03dfa0fbe77d)** | Ngooi Wong | $0 · CC-BY | GLTF · 27.6 MB | 路灯（服务区/检查站） | 写实单臂路灯，高模烘焙 + Substance 贴图，GLTF 27.6 MB；高速服务区/检查站/码头道路照明。0 评价，需看灯臂高度/比例是否合国标高速路灯（可缩放）。 |
| 17 | **[street lamps set - 90 items](https://www.fab.com/listings/0bd06834-021b-4746-8265-b282beff2888)** | Z-TR-ZTR | $0 · CC-BY · 5.0★/4 | FBX, 3ds Max · ≤ 52.9 MB | 路灯库（90 款） | 90 款路灯合集，FBX/3ds Max 52.9 MB，5★(4)；服务区/货场/桥头可快速取用；需逐款筛选风格（可能含欧式）。 |
| 18 | **[Small Wooden Boat](https://www.fab.com/listings/36cdede3-2dcf-4971-b29e-0137aeb795a2)** | artfletch | $0 · CC-BY | FBX, Converted Files · 53.4 MB | 写实小船扫描 | 英国 Chatham 船厂 346 张照片 RealityCapture 摄影测量小船（搁架），FBX 53.4 MB；真实感强，做码头停靠小船/船坞维修场景。带扫描底座，非中式船型。 |
| 19 | **[Asian Lanterns – Free Low Poly 3D Asset Pack ／ 3 Lanterns](https://www.fab.com/listings/ee03e56d-99e8-4fdb-893d-3396e76f6627)** | MXRblend | $0 · CC-BY | GLB · 5.5 MB | 背景红灯笼 | 3 只红灯笼，低模、UV 干净、贴图质量高，GLB 5.5 MB；适合成串挂满巷子的中远景实例化（配自发光）；近景建议 #10 或自建。 |
| 20 | **[Detailed Willow Tree 3D Model - Nature Asset for Games, VR/AR - FBX](https://www.fab.com/listings/f08679d9-b20d-46c3-8e26-594f3c2a08f5)** | Montaha | $0 · CC-BY · 3.0★/2 | FBX · 69.4 MB | 垂柳候选 | 免费池里唯一写实垂柳类模型（FBX 69.4 MB，宣称多枝、树皮贴图、可动画，3★/2 评价）；下载前看页面预览判断枝叶质量。不行则用 `bark_willow_02` 自建垂柳，或买 Alihadi（$12.99 起）。 |

### 4.2 备选 / 看过但不推荐的免费项

**备选（可顺手领，按需使用）**

- [Dock Pier](https://www.fab.com/listings/1c5a08b3-008e-4090-aa89-6902914ba895)：渔码头组合体，低模+中分辨率贴图，FBX 33.7 MB，5★(1)；可与已下 `modular_wooden_pier` 组合/替换做河埠头；非江南样式，需换木纹。
- [Boat](https://www.fab.com/listings/e9b313f4-e0ba-489c-97bc-e92947e6bb6f)：Blender+Substance 小船，FBX 24.7 MB，5★(1)；比 #4/#18 更轻的替代。
- [Pallet+Boxes+Forklift  .::RAWscan::.](https://www.fab.com/listings/68c9148c-67b5-44a4-8e26-94db61ed94b3)：摄影测量托盘+纸箱+叉车，OBJ 45.9 MB；月台/仓库一景（raw scan，无 LOD，需清理）。
- [Simple Water Puddles (Free)](https://www.fab.com/listings/5718b8ac-27f7-4741-85ba-2cff7bf2f77d)：UE 8 个水洼贴花，5★(4)；水巷雨后湿润地面。
- [Wooden Crate](https://www.fab.com/listings/b38793e5-2eb0-4fc7-a04c-f54c27689096)：约 8k tris、2K PBR，FBX 19.9 MB；货箱。
- [Warehouse Building](https://www.fab.com/listings/1876bb93-5a5f-486e-9ba9-82f299b6b05e)：简易工业厂房壳体，FBX 17.8 MB（作者自述“cheap mesh for fast processing”）；白模级，只适合远景/blockout。
- [Wooden Sign With Roof](https://www.fab.com/listings/04aa4e3e-e739-4cd0-8c1d-34f2567508cd)：带顶木牌，GLB 68.4 MB；水乡路标/码头指示牌。
- [Concrete Girder Beam Bridges/Tunnels [Free]](https://www.fab.com/listings/b88147cb-3008-4077-96c5-a83d0730b542)：带铁轨的混凝土梁桥/窄隧道，Blender 26.4 MB；可改作公路下穿/涵洞/桥洞。

**看过但不推荐（免费 ≠ 适合写实 UE5）**：

- `Cube Truck`（nheitzman）—— 悬浮式未来回收车概念，不是现实重卡。
- `Pine Tree Trio`（Unreality3D）—— 卡通/低模松树，风格不符。
- `Gazebo`（Hellz）—— 西式木亭，仅 856 tris，风格不符。
- `River Rocks Scan`（commonspence）—— 手机扫描 1★，仅 8k diffuse、无完整 PBR。
- `Globular Willow tree`（Malovsky Store）—— 球状柳 141.9 MB，非垂柳。
- `Free Stylized Chinese Windows Set`（LapaModels）—— 871.6 MB、仅 Blender、风格化，过重且不写实。
- `Wooden crate`（Krag Studio）—— 1,946.4 MB 的 2K 巨型包，性价比低。
- 各种 `Low Poly Truck / Truck LowPoly / Lowpoly Pine Tree` —— 0.1–3.8 MB 卡通低模，明确不下载。
- `Pine Tree Fallen Trunk Scan 02`（PersScans）—— 可作路边倒木/障碍物，18.2 MB，按需。

### 4.3 付费 / Fab Standard 整包短名单（供 lead 决策；未下载）

> 许可列：除标注外均为卖家自设的 **Fab Standard（Personal/Professional）**，不是 CC；价格由 API 的 `USD_xxxx` 换算。

| 资产（Fab 链接） | 作者 | 价格 | 许可 | 格式 / UE | 适用与备注 |
|---|---|---:|---|---|---|
| **[Asian Canal Environment](https://www.fab.com/listings/2238bb32-b440-48fe-85c1-9ee02f5ccdcd)** | Leartes Studios | $0（免费） | Fab Standard（Personal/Professional） | Unreal Engine | **API 显示 $0.00（强烈建议登录核实）**；Fab Standard（Personal/Professional）；UE 原生；5★/11。Leartes 的亚洲运河环境整包（含示例场景、建筑与道具），若确认仍免费 = 运河篇最高性价比。 |
| **[Jiangnan Ancient Water Town, Arch Bridge & Tea House 3D Kit](https://www.fab.com/listings/64379e35-9de4-4be4-a5a0-d944521f761c)** | IAMPOPO Studio | $34.99 | Fab Standard（Personal/Professional） | Unreal Engine, Unity, Blender, FBX, GLB | **$34.99**；Fab Standard；UE 5.4–5.8 + Unity 6 + Blender 4.5 + FBX + GLB；43 StaticMeshes、8 材质、LOD0–LOD2、UCX 碰撞、无缝 2K PBR。**与运河篇需求几乎逐项对位**：白墙马头墙水巷民居、多层临水茶楼、青瓦屋面、半圆石拱桥、带篷木船（sampan）、石驳岸、红丝绸灯笼。2026-12-15 新上架、0 评价——登录后先看预览；若美术达标，可省下自建套件的大量工时。 |
| **[Modular Chinese Canal Town](https://www.fab.com/listings/6f261e27-265b-43b7-91c5-457a50d5425e)** | BillCrate | $54.99 | Fab Standard（Personal/Professional） | Unreal Engine | **$54.99**；Fab Standard；UE 原生；5★/2。写实风模块化中国水乡：147 个静态网格（88 模块化构件 + 52 个高细节中式物件 + 7 种植物）。适合做整条水街；比 $34.99 套件贵，但体量与评价更稳。 |
| **[Chinese Lakeside Town Environment](https://www.fab.com/listings/41055d1e-ff46-4cad-8013-384c9d146ceb)** | Leartes Studios | $69.99 | Fab Standard（Personal/Professional） | Unreal Engine | **$69.99**；Fab Standard；UE 原生；Leartes 出品；208 个独特网格、含预组装场景与可玩 Demo 地图、全手工无生成式 AI。偏“湖畔古镇”而非纯江南，但建筑/植被密度高；预算充足时的稳妥选择。 |
| **[Ancient Chinese City Environment Asset Pack Vol. 1.07](https://www.fab.com/listings/cf760130-1048-4208-9f8d-cdb91e19726f)** | kaseng lui | $24.99 | Fab Standard（Personal/Professional） | Unreal Engine | **$24.99**；Fab Standard；UE 原生。中国古代城市包：PCG 程序化造房系统、22 个 Blueprint 民居、2 种城墙、12 个街道资产、门窗蓝图；2026-07 更新至 v1.07（含 UE5.7 兼容）。偏古城/北方官式，可作街景扩展。 |
| **[Modular Chinese Traditional Architectural](https://www.fab.com/listings/1f7bf050-0e26-46bd-a58a-b03c81ab5fee)** | YIN ZHE | $19.99 | Fab Standard（Personal/Professional） | Unreal Engine | **$19.99**；Fab Standard；UE 原生。受苏州园林启发的模块化中式建筑（栏/庙/塔等构件），0 评价；可作为折中方案，规模小于 Jiangnan kit。 |
| **[Jiangnan Water Garden ／ Pavilion, Moon Gate, Corridor and Planting](https://www.fab.com/listings/eece62d9-6774-4b18-ba31-f7a4b2d329c6)** | TianTong | $11.99 | Fab Standard（Personal/Professional） | — | **$11.99**；Fab Standard；5 个产品合集：水边亭、月洞门、22 段木廊、梅树、兰花/竹笋/荷花等 6 种小植物。适合做运河边园林节点。 |
| **[Jiangnan Limewash ／ Rain and Salt Weathering Decals](https://www.fab.com/listings/a082ec03-811a-49f3-bb88-2dfe65b68a62)** | TianTong | $0.99 | Fab Standard（Personal/Professional） | Unreal Engine, Additional files | **$0.99**；Fab Standard；UE + 附加文件。12 张江南石灰墙“返潮/盐析/雨痕”风化贴花（每类 3 变体、可调色/透明度/粗糙度）——极便宜的细节增强，可与我们的 `worn_mossy_plasterwall` 叠加。 |
| **[Stylized Chinese Town: Lantern Night Market & Temple ／ Modular Environment Kit](https://www.fab.com/listings/5369f533-c27d-4f1b-961f-39f776496179)** | DZENDOR | $29.99 | Fab Standard（Personal/Professional） | Unreal Engine, UEFN Source | **$29.99**；Fab Standard；UE + UEFN。**风格化**中国古镇夜市/庙宇：257 个静态网格，2 m/4 m 模块，含运河 8 件（水面、驳岸、系船环、洗衣埠、6 m 涵洞、系船桩、舢板、月桥）、祖先祠、灯笼。若项目美术偏风格化可选；写实向不适用。 |
| **[Asian Chinese Wooden Boat With Canopy](https://www.fab.com/listings/54532610-4dd5-4d8a-95ad-4a187f670834)** | Philip Storm | $14.99 | Fab Standard（Personal/Professional） | Blender, Additional files, Converted Files | **$14.99**；Fab Standard；Blender/FBX/OBJ/GLB 等；24 objects、18,013 verts / 16,774 faces。**亚洲中式带篷木船**——免费池没有的「画舫/篷船」形态，最适合做枫桥号改造底模；贴图/精细度需看页面。 |
| **[Chinese Traditional Wooden Houseboat](https://www.fab.com/listings/f38823ad-f6f4-4917-8c87-6ed2d4fe4ebf)** | Alex cat | $8.99 | Fab Standard（Personal/Professional） | FBX, OBJ, 3ds Max, Blender | **$8.99**；Fab Standard；3ds Max 2016 / FBX / Blender 4.3。两版中式带篷木船（绿帘+茶具 / 纱帘+油纸伞），**带茶席和帘子**，画舫氛围最对；预算最低的船体起点。 |
| **[Traditional Wooden Chinese Boat](https://www.fab.com/listings/ead622de-5db9-4f06-990b-c254b336c2ca)** | Wikoding | $6.99 | Fab Standard（Personal/Professional） | Blender, GLB, FBX, OBJ, Additional files | **$6.99**；Fab Standard；Blender/GLB/FBX/OBJ。传统中式木船，带栏杆、坐凳、弧形顶棚；廉价参考/底模。 |
| **[Wooden skiff or row boat with oars](https://www.fab.com/listings/5432a3e7-d97f-4f34-a682-8e88d19f7d29)** | Digital Set Dressing | $14.99 | Fab Standard（Personal/Professional） | FBX, OBJ, Blender, Additional files | **$14.99**；Fab Standard；FBX/OBJ/Blender；4K PBR、约 22k tris。西式平底木划艇+桨，非中式；可作码头小船。 |
| **[Chinese Junk Boat](https://www.fab.com/listings/2242fcdf-e0f0-4c10-bc65-1c737b43236b)** | imagedesignshih | $49.99 | Fab Standard（Personal/Professional） | GLB, FBX, USDZ, 3ds Max | **$49.99**；Fab Standard；GLB/FBX/USDZ/3ds Max。中国帆船（junk），多幅硬帆、弧形船壳；比内河小篷船大得多，偏海船；可作远景/参考。 |
| **[Drivable Cars SEMI TRUCK II](https://www.fab.com/listings/08b78947-ddca-479a-a6f9-8c4c20958274)** | 3Dvice Studio | $64.99 | Fab Standard（Personal/Professional） | Unreal Engine | **$64.99**；Fab Standard；**UE 原生 5.2–5.6**；18 个 Blueprint、可驾驶半挂+货柜、内饰、角色、5 种车身/轮毂颜色、可改件。功能最全，但是“可玩载具”偏游戏化，写实度需看预览；适合要可驾驶镜头的方案。 |
| **[Commercial Semi Freight Hauler Truck & Articulated Box Trailer 3D Model](https://www.fab.com/listings/414702b3-b46c-462f-83a1-b96a5b721cf3)** | IAMPOPO Studio | $19.99 | Fab Standard（Personal/Professional） | Unreal Engine, Blender, FBX, GLB | **$19.99**；Fab Standard；**UE 5.4–5.8 原生** + Blender/FBX/GLB；长头商业半挂 + 53 英尺箱式挂车，13 个分离部件（鞍座旋转/轮组）、LOD0–LOD2、UCX 碰撞、内饰、PBR 材质实例。**写实向最值得考虑的 UE 原生牵引车**，但非冷藏箱体，需换冷机/冷柜。 |
| **[Semi Truck Refrigerated Trailer - Low Poly](https://www.fab.com/listings/e6e10313-c071-4218-a3c2-1e3a6971d0a5)** | MSWoodvine | $59.99 | Fab Standard（Personal/Professional） | FBX, Converted Files, OBJ, 3ds Max, Blender | **$59.99**；Fab Standard；FBX/Converted/OBJ/3ds Max/Blender；53 英尺**冷藏半挂**，6 种拖头颜色、内饰/挂车内饰、门/轮/支腿分离、PBR、第二 UV 通道（Lightmap）。**唯一直接对位的冷藏挂车**；价格高，可只买挂车与自建牵引车组合。 |
| **[Modern White Refrigerated Semi Truck](https://www.fab.com/listings/1eb354fe-c85e-4108-b2d1-833e8e3777c2)** | CRAZYYZEDEX | $7.99 | Fab Standard（Personal/Professional） | GLB | **$7.99**；Fab Standard；GLB；约 40,000 tris、单合并网格、PBR。现代白色**冷藏半挂卡车**（带冷机）——最便宜的整车占位/远景，单网格不便动画。 |
| **[Realistic American Semi Truck + Box Trailer ／ 11 Truck + 8 Trailer Colors ／ PBR](https://www.fab.com/listings/315a0e22-1c45-4cd6-8dfb-490ef5ba155a)** | Premisul | $9.99 | Fab Standard（Personal/Professional） | Blender, Converted Files, Unity, FBX | **$9.99**；Fab Standard；Blender/FBX/Converted/Unity；11 种拖头色 + 8 种挂车色，可贴自定义 logo。美式长头 + 箱式挂车，性价比高；需自加冷机。 |
| **[European Semi Truck + Container Trailer ／ Custom Logo, Openable Doors, Interior](https://www.fab.com/listings/b9922d0a-4ac1-455f-be7d-dff5b74fcab9)** | Premisul | $14.99 | Fab Standard（Personal/Professional） | Blender, FBX, Converted Files | **$14.99**；Fab Standard；Blender/FBX/Converted。欧系半挂 + 集装箱挂车，可换 logo、开门、灯组、内饰；描述提到 “AI & game-ready”，购买前确认非生成式粗模。 |
| **[Semi Truck 3D Pack – 18 Wheeler with Tanker, Box & Container Trailers ／ PBR](https://www.fab.com/listings/30849046-f9f6-47fc-95bd-814fadaf17b6)** | Premisul | $11.99 | Fab Standard（Personal/Professional） | Blender, Converted Files, Unity | **$11.99**；Fab Standard；Blender/Converted/Unity。9 色拖头 + 3 种挂车（厢式/集装箱/罐式）；无 UE 原生，需转换。 |
| **[Weeping Willow Tree-S1](https://www.fab.com/listings/4fa47f50-bc97-41d7-92db-96129fc9efdb)** | Alihadi | $12.99 | Fab Standard（Personal/Professional） | FBX, Converted Files | **$12.99**（单棵）/ **$24.99**（Pack-P1，5 棵低模垂柳，`b8e0c388-848a-4ef6-8c4f-ecaa3b1f2d3e`）；Fab Standard；FBX/Converted。垂柳（*Salix babylonica*）——若免费 Detailed Willow 质量不行，这是垂柳的付费备选；0 评价，先看预览。 |

> 备注：上表中 **Asian Canal Environment** 的价格是详情 API 返回的 `price=0.0 / USD_0`，但许可仍是 Fab Standard 而非 CC；这类「每月限免/活动免费」的 UE 整包需要登录后在 listing 页确认是否仍免费、是否绑定账号，故标 **需核实**。其余价格会随促销变动。

---

## 5. 缺口与自建套件建议（供 lead 决策）

| 方向 | 现有可复用（已下载 / 免费 Fab） | 缺口结论 | 建议（自建 or 采购） |
|---|---|---|---|
| **冷链重卡整车（6×4 牵引车 + 冷藏半挂 + 冷机）** | 已下：拉丝铝 `Metal050A`、镀锌瓦楞 `corrugated_iron_02`、混凝土、棕色皮革、沥青/碎石/草甸贴图；免费 Fab：老式 `Semi Truck`、货箱/托盘/仓库套件。 | **免费池无现代冷链半挂整车**；免费 Semi Truck 为老式美卡且无冷柜。 | **自建主角车**（Blender，建议 120–180k tris：牵引车+冷柜+冷机+独立轮/门），贴图已备；预算允许可加 IAMPOPO $19.99（UE 原生牵引车）或 MSWoodvine $59.99（53' 冷藏挂车）；$7.99 GLB 白车适合远景。 |
| **江南水乡建筑模块（粉墙、马头墙、青瓦、木构、廊棚、茶楼）** | 贴图齐全：`worn_mossy_plasterwall`、`white_plaster_02`、`grey_roof_tiles`、`ambientcg_RoofingTiles015A`、`brown_planks_03`、`dark_planks`、`bamboo_wall`、`quatrefoil_jacquard_fabric`；免费 Fab：KCISA 韩屋（UE，参考）。 | **免费池无江南建筑套件**；免费中式多为风格化/局部构件/低模；KCISA 是韩式不是江南。 | 自建 6–8 个模块：粉墙（带水渍）、马头墙压顶、青瓦硬山/悬山顶、木门窗/美人靠、廊柱、河埠头；或直接买 **$34.99 Jiangnan kit**（43 meshes，含石拱桥/篷船/灯笼，UE5.4–5.8）；先核实 $0 的 Asian Canal Environment。 |
| **三座桥（石拱桥 / 廊桥 / 平板石桥）** | `castle_wall_slates`（青石驳岸）、`cobblestone_pavement`、`monastery_stone_floor`、`brown_planks_03`、`dark_planks`；免费 Fab 的 Wood Bridge / Rustic wooden bridge / Medieval bridge 都是西式木石桥。 | **无江南石拱桥**；免费桥不贴题。 | 自建：主桥 = 石拱（青石贴图 + 拱券分段）+ 石栏板；廊桥 = 木构廊屋 + 青瓦；平板桥 = 石板 + 木梁。或直接用 Jiangnan kit 的石拱桥。 |
| **内河木船「枫桥号」（带篷画舫 / 货船）** | 贴图：`brown_planks_03`（船木）、`dark_planks`、`weathered_brown_planks`、`cotton_jersey`（帆布篷）、`quatrefoil_jacquard_fabric`（红绸）、`bamboo_wall`、`bark_willow_02`；免费 Fab：Wooden Boat 1 JFG（2K PBR）、Small Wooden Boat、Pikas Boat。 | **免费均为西式/通用小船，无中式带篷画舫**。 | **主角船自建**（船体三段式、拱形竹/布篷、木格窗、灯笼、橹、缆绳、货筐），贴图已覆盖；追求速度可买 **$8.99 Chinese Traditional Wooden Houseboat**（两版带帘篷船+茶具）或 **$14.99 Asian Chinese Wooden Boat With Canopy**（18k verts）改模。免费木船可做码头停船/远景。 |
| **垂柳、竹丛、海岸松等标志性植被** | 已下：`pine_bark`、`bark_willow_02`、`japanese_camphor_bark`、`shrub_03`、`fern_02`、`mossy_rock`；免费 Fab：HighPoly Tree、Pine Imposter、Detailed Willow。 | **无高置信免费写实垂柳/竹/海岸松**；免费树多为通用树或低模。 | 垂柳：自建树干 + 垂枝 alpha card（或买 Alihadi $12.99 垂柳）；竹：自建竹秆 + 叶卡（`bamboo_wall` 贴图）；松：Pine Imposter 做远景 + 自建 2–3 棵近景。 |
| **牌坊、石狮子、砖雕门楼、脊兽/翘角** | 无现成。 | 免费池未找到。 | 自建低模剪影 + 贴图；作为桥头/巷口地标，面数可控（5–15k tris/座）。 |
| **缆绳、渔网、酒坛、陶罐、竹篮等小道具** | 已下：`wicker_basket_01`、`wine_barrel_01`、`wooden_crate_01/02`、`barrel_03`、`Lantern_01`、`chinese_stool/tea_table/cabinet`；免费 Fab：红灯笼、木桶、木箱。 | 缆绳、渔网、酒坛/陶罐无现成。 | 缆绳用 Blender 曲线+扭曲（配 `cotton_jersey`/`brown_leather` 调色）；酒坛自建旋转体 + 红布封口；渔网用 alpha 卡片。 |
| **水面 / 水岸细节** | UE5 Water 插件；免费 Fab：Water Materials（tharlevfx）、Simple Water Puddles；已下 `mossy_rock`、`castle_wall_slates`、`mossy_cobblestone`、`bark_willow_02`。 | **Poly Haven / ambientCG 都没有 CC0 水面法线材质**（只有河床/卵石）；水材质靠 Fab 免费或插件。 | 用 UE5 Water 或 tharlevfx 材质；倒影用 Lumen/SSR/平面反射；水线用 `mossy_stone_wall` 单独做湿痕遮罩。 |
| **仓库 / 冷库 / 月台** | 已下：`corrugated_iron_02`、`concrete_wall_007`、`weathered_brown_planks`、`wooden_crate_01/02`、`barrel_03`、`concrete_road_barrier`、`street_lamp_01`；免费 Fab：#2/#3/#13/#14/#15 仓库套件。 | 基本满足；**冷藏车冷机/冷柜箱体**仍需自建。 | 组合使用：PH 贴图 + Fab 免费道具；冷库内景可用 Daonware 的仓库 + 自发光冷机。 |
| **道路标线、波形护栏、路牌 / 招牌** | 已下：`asphalt_02`、`asphalt_04`、`gravel_floor_02`、`gravel_road`、`concrete_wall_007`、`concrete_road_barrier`；Fab 免费路灯/路牌木牌。 | 标线、护栏、交通标志无现成免费写实件。 | 标线用贴花/材质自建；护栏用 Spline Mesh；招牌文字用 Windows 楷体/雅黑烘焙成贴花（系统字体不随工程分发，注意许可）。 |

---

## 6. 已知问题与注意事项

1. **下载稳定性（本环境实测）**：Python `urllib` 对 Poly Haven CDN 首次下载正常、随后连接挂起（socket 打开 0 字节）；手动 `curl.exe` 同一 URL 3.3 s 完成。已把 `download_assets.py` 的下载改为 `curl.exe --fail --connect-timeout 20 --max-time 900` 子进程 + 重试，并清理残留 `.part`。全量 408 MB 顺序下载耗时约 15 分钟（实测 892 s，CDN 单连接约 1–1.5 MB/s，未并发）。
2. **Poly Haven API 403**：默认 Python UA 被拒；所有请求统一加桌面浏览器 UA 后正常（见脚本 `UA`）。
3. **预算调整**：原计划多选了一套 ambientCG `Fabric061`（1K 帆布）；dry-run 显示贴图将逼近 250 MB，已删去，由 Poly Haven `cotton_jersey`（1K 米色棉布，2.1 MB）顶替帆布/篷布用途。贴图最终 231.37 MB（≤250），HDRI 55.48 MB（3 张，含 1 张备选，≤60），模型 121.9 MB（≤150）。
4. **法线方向**：贴图全部 **DirectX**（PH `nor_dx`、ACG `NormalDX`），UE 直接可用；ambientCG 包内另有 `NormalGL`，**勿导入 UE**。**Poly Haven 模型 glTF 包只有 `nor_gl`（OpenGL）**，导入 UE 请对法线贴图勾选 **Flip Green Channel**，或 Blender 重烘 DX；`ARM` 贴图通道 = R:AO / G:Roughness / B:Metallic。
5. **贴图格式**：全部为 **JPG**（2K 或 1K）；Displacement 为 8-bit JPG（视差/置换够用，Nanite Tessellation 若需 16-bit 可从 API 再取 PNG/EXR）。Roughness / AO / Metallic / Displacement 导入 UE 记得 **关 sRGB**，BaseColor 开 sRGB；法线用 Normalmap 压缩。
6. **无缝平铺**：Poly Haven / ambientCG 材质均为 seamless tileable；**物理尺寸**见表（如沥青 3 m、混凝土 2 m、青瓦 3 m），铺 UV 时按物理尺度缩放。
7. **HDRI 数量**：需求为 2 张；实际下了 3 张（两张日落候选 + 一张午后），总计 55.5 MB，仍在 60 MB 内；若严格 2 张，删 `hdr/highway_sunset_belfast_sunset_puresky_4k.hdr` 即可（→ 38.1 MB），其余不动。
8. **Fab 数据时效与许可**：检索/价格/许可是 2026-12-20 的公开 API 快照，会变动；免费候选**几乎全是卖家自设 CC-BY**（需署名；Fab 详情里 `isCc=True`，同时 `isCc0=True` 字段是 Fab 的标注方式，不能据此当 CC0 用），**不是统一 CC0**。部分免费项 0 评价、可能是 AI 生成或新人作品；下载前看页面预览并在项目致谢中署名。
9. **Fab `is_free=true` 过滤偏松**：如 `semi truck` 查询 24 条里仅 16 条真免费；脚本已二次过滤，但免费池中仍混有切题度低的结果（如手枪、食物）；人工筛选后 Top 20 已剔除。
10. **Fab 价格显示**：详情 API 返回 CNY（本机地区），美元按 `priceTierId` 的 `USD_xxxx` 换算（如 USD_3499→$34.99）；`Asian Canal Environment` 的 `$0` 为 API 实值但属 Fab Standard 免费活动包，**需登录核实**，不要当 CC 资产。
11. **无 CC0 水面贴图**：Poly Haven / ambientCG 均无独立 water normal/roughness 材质；运河水面需用 UE5 Water / Fab 免费 `Water Materials` / 程序化法线，报告中已标注。
12. **未下项**：`river_small_rocks`（河滩卵石，14.9 MB）、`ceramic_roof_01`（老瓦，6.7 MB）、`rusty_corrugated_iron`、`roof_07` 等候选因预算与覆盖度未入选，已在预览拼图中，可按需从 API 补下（改 `selection.json` 重跑）。
13. **模型面数/纹理**：Poly Haven 模型为写实扫描/建模资产，`modular_wooden_pier` 84k tris、`concrete_road_barrier` ~80k tris 可直接 Nanite；`chinese_cabinet` 15.7k、`Lantern_01` 33.9k 等为普通静态网格。没有骨骼/动画。
14. **缓存与体积**：`tools/asset-scout/cache/` 含 API JSON 与预览图（约 10 MB 级），不计入 460 MB 预算；`assets/external` 之外未向 `src/`、`public/models/` 等目录写入任何内容。
15. **未做 UE 导入实测**：本机无 UE 工程编辑器；法线/导入参数按官方约定与文件命名核对（并实测文件头/MD5），建议 lead 在 UE 中抽查 1 套贴图（如 `asphalt_02`）与 1 个模型（如 `wooden_crate_01`）确认材质与法线表现。

---

## 7. 复现与文件索引

```powershell
$py = "C:\Users\zunff\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe"
& $py tools/asset-scout/download_assets.py --dry-run    # 预算/体积预检
& $py tools/asset-scout/download_assets.py              # 下载 + MD5 校验（可重复执行）
& $py tools/asset-scout/build_manifest.py               # manifest.json + SOURCES.md + 校验
& $py tools/asset-scout/fab_search.py                   # Fab 免费候选检索（36 词）
& $py tools/asset-scout/fab_details.py                  # Fab 详情（63 条）
& $py tools/asset-scout/write_report.py                 # 重新生成本报告
```

| 文件 | 说明 |
|---|---|
| [`assets/external/manifest.json`](../assets/external/manifest.json) | 机读清单：52 项资产、每项作者/许可/URL/文件/MD5/大小/UE 导入映射/预算校验 |
| [`assets/external/SOURCES.md`](../assets/external/SOURCES.md) | 人读来源表（自动生成） |
| [`tools/asset-scout/selection.json`](../tools/asset-scout/selection.json) | 人工策展配置（改这里重跑） |
| [`tools/asset-scout/README.md`](../tools/asset-scout/README.md) | 工具说明与 API 清单 |
| [`tools/asset-scout/logs/download_log.json`](../tools/asset-scout/logs/download_log.json) | 逐文件下载日志 |
| `tools/asset-scout/cache/fab/shortlist_details.json` | 63 条 Fab 候选详情（含本报告引用的价格/许可/描述） |
| `tools/asset-scout/cache/fab/free_candidates.json` | 202 条 Fab 免费 listing 原始汇总 |
| `tools/asset-scout/cache/fab/search_*.json`、`cache/fab/top/top_*.json` | Fab 搜索原始响应（审计） |
| `tools/asset-scout/cache/hdri_previews/_contact.jpg` | 10 张 HDRI 候选预览拼图 |
| `tools/asset-scout/cache/tex_previews/_*.jpg`、`cache/acg_previews/_contact.jpg` | 贴图候选预览拼图 |

---

## 8. 署名与致谢建议

**已下载 CC0 资产**（不强制署名，建议在交付致谢列出）：

- **Poly Haven**（https://polyhaven.com）— Amal Kumar、Charlotte Baglioni、Dario Barresi、Dimitrios Savva、Greg Zaal、James Ray Cock、Jarod Guest、Jenelle van Heerden、Josh Dean、Jurita Burger、Kirill Sannikov、Kless Gyzen、Kuutti Siitonen、MP、Rajil Jose Macatangay、Rico Cilliers、Rob Tuytel、Sergej Majboroda、Serhii Khromov、Sơn Nguyễn、ambientCG (Lennart Demes)、colormass。
- **ambientCG**（https://ambientcg.com）— Lennart Demes / ambientCG。

**若采用 Fab 免费候选**（绝大多数 CC-BY）：请按各 listing 的署名要求列出卖家名与资产标题，例如 tharlevfx、BEL1UM、BrayanV2702、JamyzGenius、SpatialNeglect、Next Spring、Pixol3d、Pikas、lennajd、KCISA、KOREA HERITAGE SERVICE、Daonware、AshenCut、Simple Assets Store、Ngooi Wong、Z-TR-ZTR、artfletch、MXRblend、Montaha 等；CC-BY 允许商用/改作，但须署名并保留许可说明。

**若采购付费包**：按 Fab Standard（Personal/Professional）许可使用，不得转售/再分发源文件；致谢非强制但建议列出 IAMPOPO Studio / Leartes Studios / BillCrate 等作者。

---

*报告由 `tools/asset-scout/write_report.py` 于 2026-12-20T11:04:19Z 自动生成；数据源：`assets/external/manifest.json`、`tools/asset-scout/cache/fab/shortlist_details.json`、`free_candidates.json`。*
