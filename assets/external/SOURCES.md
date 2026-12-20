# 外部资产来源 / External Asset Sources (Downloaded)

> 本文件由 `tools/asset-scout/build_manifest.py` 自动生成；机读版见 [manifest.json](manifest.json)。
> 侦察报告（含 Fab 候选、缺口与 UE 导入建议）见 [docs/asset_catalog_scout.md](../../docs/asset_catalog_scout.md)。

- 生成时间 (UTC)：2026-12-20T11:01:35Z
- 已下载资产：**52** 项 / **242** 个文件 / **408.75 MB**
- 贴图 31 套 231.4 MB（预算 250 MB）；HDRI 3 张 55.5 MB（预算 60 MB）；模型 18 个 121.9 MB（预算 150 MB）
- 许可：全部为 **CC0 1.0**（Poly Haven / ambientCG 官方许可）。无需署名；此处仍完整列出作者以便致谢。
- 法线：贴图全部自带 **DirectX** 法线（Poly Haven `nor_dx` / ambientCG `NormalDX`），UE 可直接导入。
  **例外**：Poly Haven 模型 glTF 包内的法线是 `nor_gl`（OpenGL），导入 UE 时请勾选 Flip Green Channel 或重烘焙。
- 复现：`python tools/asset-scout/download_assets.py`（下载/校验）→ `python tools/asset-scout/build_manifest.py`（重建本清单）。
- 校验：逐文件 MD5 与上游 API 比对；缺失/不一致条目数 = 0（详见 manifest.summary.verification_problems）。

## 1. 贴图材质（PBR，CC0）

| # | 名称 / slug | 来源 · 作者 | 许可 | 分辨率 · 像素 · 物理尺寸 | 本地目录 | 已含贴图 | 大小 | 适用场景 | 用途建议 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | **Asphalt 02** (`asphalt_02`) | Poly Haven · Rob Tuytel | CC0 | 2K · 2048² · 3.0×3.0 m | [textures/asphalt_02/](textures/asphalt_02/) | BaseColor, Normal_DirectX, Roughness, AmbientOcclusion, Displacement | 13.5 MB | highway | 公路篇：主干沥青路面（带龟裂、粗粒）主材质 |
| 2 | **Asphalt 04** (`asphalt_04`) | Poly Haven · Jenelle van Heerden, Sergej Majboroda | CC0 | 2K · 2048² · 4.04×4.04 m | [textures/asphalt_04/](textures/asphalt_04/) | BaseColor, Normal_DirectX, Roughness, AmbientOcclusion | 13.0 MB | highway | 公路篇：较细/较干净的沥青（修补段、路肩停车带、与 asphalt_02 混铺） |
| 3 | **Gravel Floor 02** (`gravel_floor_02`) | Poly Haven · Jenelle van Heerden, Dimitrios Savva | CC0 | 2K · 2048² · 2.0×2.0 m | [textures/gravel_floor_02/](textures/gravel_floor_02/) | BaseColor, Normal_DirectX, Roughness, AmbientOcclusion | 17.6 MB | highway | 公路篇：路肩细碎石/砂砾 |
| 4 | **Gravel Road** (`gravel_road`) | Poly Haven · Amal Kumar | CC0 | 1K · 1024² · 2.0×2.0 m | [textures/gravel_road/](textures/gravel_road/) | BaseColor, Normal_DirectX, Roughness, AmbientOcclusion | 2.5 MB | highway | 公路篇：土/碎石施工便道、路肩泥土过渡 |
| 5 | **Leafy Grass** (`leafy_grass`) | Poly Haven · Charlotte Baglioni | CC0 | 2K · 2048² · 2.0×2.0 m | [textures/leafy_grass/](textures/leafy_grass/) | BaseColor, Normal_DirectX, Roughness, AmbientOcclusion, Displacement | 19.8 MB | highway | 公路篇：黄绿相间的草甸/路堤草坡（主草地） |
| 6 | **Withered Grass** (`withered_grass`) | Poly Haven · Charlotte Baglioni | CC0 | 1K · 1024² · 2.0×2.0 m | [textures/withered_grass/](textures/withered_grass/) | BaseColor, Normal_DirectX, Roughness, AmbientOcclusion | 4.4 MB | highway | 公路篇：干草/枯黄草带、草垛与荒草坡 |
| 7 | **Dry Mud Field 001** (`dry_mud_field_001`) | Poly Haven · Rob Tuytel, Rico Cilliers | CC0 | 2K · 2048² · 3.0×3.0 m | [textures/dry_mud_field_001/](textures/dry_mud_field_001/) | BaseColor, Normal_DirectX, Roughness, AmbientOcclusion | 6.4 MB | highway | 公路篇：田埂/干裂农田/裸土过渡 |
| 8 | **Pine Bark** (`pine_bark`) | Poly Haven · Dimitrios Savva | CC0 | 2K · 2048² · 2.0×2.0 m | [textures/pine_bark/](textures/pine_bark/) | BaseColor, Normal_DirectX, Roughness, AmbientOcclusion | 12.7 MB | highway | 公路篇：松树树干（海岸松/山地松） |
| 9 | **Japanese Camphor Bark** (`japanese_camphor_bark`) | Poly Haven · Charlotte Baglioni | CC0 | 1K · 1024² · 1.8×1.8 m | [textures/japanese_camphor_bark/](textures/japanese_camphor_bark/) | BaseColor, Normal_DirectX, Roughness, AmbientOcclusion | 3.8 MB | highway, canal | 公路篇/运河篇：阔叶树（香樟）树干、岸边杂木 |
| 10 | **Corrugated Iron 02** (`corrugated_iron_02`) | Poly Haven · Jenelle van Heerden, Sergej Majboroda | CC0 | 2K · 2048² · 2.7×2.7 m | [textures/corrugated_iron_02/](textures/corrugated_iron_02/) | BaseColor, Normal_DirectX, Roughness, AmbientOcclusion | 9.3 MB | highway | 公路篇：仓库/冷库外墙镀锌波纹铁皮、集装箱侧板 |
| 11 | **Concrete Wall 007** (`concrete_wall_007`) | Poly Haven · Dario Barresi, Rico Cilliers, Charlotte Baglioni | CC0 | 2K · 2048² · 2.16×2.16 m | [textures/concrete_wall_007/](textures/concrete_wall_007/) | BaseColor, Normal_DirectX, Roughness, AmbientOcclusion | 10.3 MB | highway | 公路篇：混凝土挡土墙、冷库月台、桥墩 |
| 12 | **Weathered Brown Planks** (`weathered_brown_planks`) | Poly Haven · Dimitrios Savva, Rico Cilliers | CC0 | 2K · 2048² · 1.8×1.8 m | [textures/weathered_brown_planks/](textures/weathered_brown_planks/) | BaseColor, Normal_DirectX, Roughness, AmbientOcclusion | 3.5 MB | highway, canal | 公路篇/运河篇：货箱、托盘、木板箱、临时围挡 |
| 13 | **Cobblestone Pavement** (`cobblestone_pavement`) | Poly Haven · Charlotte Baglioni | CC0 | 2K · 2048² · 2.5×2.5 m | [textures/cobblestone_pavement/](textures/cobblestone_pavement/) | BaseColor, Normal_DirectX, Roughness, AmbientOcclusion | 9.3 MB | canal | 运河篇：青石板主街/巷道路面（规整石板） |
| 14 | **Monastery Stone Floor** (`monastery_stone_floor`) | Poly Haven · Amal Kumar | CC0 | 1K · 1024² · 1.8×1.8 m | [textures/monastery_stone_floor/](textures/monastery_stone_floor/) | BaseColor, Normal_DirectX, Roughness, AmbientOcclusion | 2.9 MB | canal | 运河篇：大块不规则青石板、码头/桥头铺地 |
| 15 | **Mossy Cobblestone** (`mossy_cobblestone`) | Poly Haven · Sơn Nguyễn | CC0 | 2K · 2048² · 2.0×2.0 m | [textures/mossy_cobblestone/](textures/mossy_cobblestone/) | BaseColor, Normal_DirectX, Roughness, AmbientOcclusion | 14.0 MB | canal | 运河篇：湿滑苔藓卵石巷、水埠头、桥下小路 |
| 16 | **Castle Wall Slates** (`castle_wall_slates`) | Poly Haven · Rob Tuytel | CC0 | 2K · 2048² · 2.5×2.5 m | [textures/castle_wall_slates/](textures/castle_wall_slates/) | BaseColor, Normal_DirectX, Roughness, AmbientOcclusion | 10.2 MB | canal | 运河篇：青石砌驳岸/河埠石墙（块石 ashlar） |
| 17 | **Mossy Stone Wall** (`mossy_stone_wall`) | Poly Haven · Amal Kumar | CC0 | 1K · 1024² · 2.0×2.0 m | [textures/mossy_stone_wall/](textures/mossy_stone_wall/) | BaseColor, Normal_DirectX, Roughness, AmbientOcclusion | 3.4 MB | canal | 运河篇：老墙基、水渍石墙、驳岸水位线以下 |
| 18 | **Worn Mossy Plasterwall** (`worn_mossy_plasterwall`) | Poly Haven · Amal Kumar | CC0 | 2K · 2048² · 1.8×1.8 m | [textures/worn_mossy_plasterwall/](textures/worn_mossy_plasterwall/) | BaseColor, Normal_DirectX, Roughness, AmbientOcclusion | 12.5 MB | canal | 运河篇：江南粉墙（带水渍、霉斑、苔痕）——重点材质 |
| 19 | **White Plaster 02** (`white_plaster_02`) | Poly Haven · Rob Tuytel | CC0 | 1K · 1024² · 1.0×1.0 m | [textures/white_plaster_02/](textures/white_plaster_02/) | BaseColor, Normal_DirectX, Roughness, AmbientOcclusion | 2.0 MB | canal | 运河篇：较干净的白粉墙/山墙内侧、马头墙 |
| 20 | **Grey Roof Tiles** (`grey_roof_tiles`) | Poly Haven · Rob Tuytel | CC0 | 2K · 2048² · 3.0×3.0 m | [textures/grey_roof_tiles/](textures/grey_roof_tiles/) | BaseColor, Normal_DirectX, Roughness, AmbientOcclusion | 5.5 MB | canal | 运河篇：青灰瓦屋面（主屋顶材质，带潮湿苔藓） |
| 21 | **Brown Planks 03** (`brown_planks_03`) | Poly Haven · Rob Tuytel | CC0 | 2K · 2048² · 1.0×1.0 m | [textures/brown_planks_03/](textures/brown_planks_03/) | BaseColor, Normal_DirectX, Roughness, AmbientOcclusion | 7.4 MB | canal | 运河篇：船体木板、船篷、码头木桩（旧船木） |
| 22 | **Dark Planks** (`dark_planks`) | Poly Haven · Rob Tuytel | CC0 | 2K · 2048² · 2.0×2.0 m | [textures/dark_planks/](textures/dark_planks/) | BaseColor, Normal_DirectX, Roughness, AmbientOcclusion | 5.8 MB | canal | 运河篇：深色旧木板、船舱/檐下木作、老门板 |
| 23 | **Bamboo Wall** (`bamboo_wall`) | Poly Haven · Amal Kumar | CC0 | 1K · 1024² · 2.0×2.0 m | [textures/bamboo_wall/](textures/bamboo_wall/) | BaseColor, Normal_DirectX, Roughness, AmbientOcclusion | 2.4 MB | canal | 运河篇：竹竿/竹篱/竹棚、船篷骨架、竹制招牌 |
| 24 | **Quatrefoil Jacquard Fabric** (`quatrefoil_jacquard_fabric`) | Poly Haven · colormass, Rico Cilliers | CC0 | 1K · 1024² · 0.28×0.28 m | [textures/quatrefoil_jacquard_fabric/](textures/quatrefoil_jacquard_fabric/) | BaseColor, Normal_DirectX, Roughness | 2.5 MB | canal | 运河篇：红灯笼绢布/红绸、节庆布幔、船头红绸 |
| 25 | **Cotton Jersey** (`cotton_jersey`) | Poly Haven · colormass, Rico Cilliers | CC0 | 1K · 1024² · 0.26×0.26 m | [textures/cotton_jersey/](textures/cotton_jersey/) | BaseColor, Normal_DirectX, Roughness | 2.1 MB | canal | 运河篇：米色帆布/船篷布/遮阳篷/麻袋 |
| 26 | **Bark Willow 02** (`bark_willow_02`) | Poly Haven · Charlotte Baglioni | CC0 | 1K · 1024² · 2.15×2.15 m | [textures/bark_willow_02/](textures/bark_willow_02/) | BaseColor, Normal_DirectX, Roughness, AmbientOcclusion | 3.8 MB | canal | 运河篇：垂柳树干/老柳树（河岸主角树） |
| 27 | **Mossy Rock** (`mossy_rock`) | Poly Haven · Rob Tuytel | CC0 | 1K · 1024² · 3.0×3.0 m | [textures/mossy_rock/](textures/mossy_rock/) | BaseColor, Normal_DirectX, Roughness, AmbientOcclusion | 3.4 MB | canal, highway | 运河篇/公路篇：长苔石块、驳岸压顶石、山涧石 |
| 28 | **Brown Leather** (`brown_leather`) | Poly Haven · Rob Tuytel | CC0 | 1K · 1024² · 0.4×0.4 m | [textures/brown_leather/](textures/brown_leather/) | BaseColor, Normal_DirectX, Roughness, AmbientOcclusion | 2.5 MB | highway, canal | 公路篇：重卡座椅/方向盘包覆、皮箱；运河篇：船工皮具 |
| 29 | **Roofing Tiles 015 A** (`RoofingTiles015A`) | ambientCG · ambientCG (Lennart Demes) | CC0 | 2K · 2048² · 290×290 cm | [textures/ambientcg_RoofingTiles015A/](textures/ambientcg_RoofingTiles015A/) | BaseColor, Normal_DirectX, Normal_OpenGL, Roughness, AmbientOcclusion, Displacement, Opacity, Other, Other, Other, Other, Other | 11.5 MB | canal | 运河篇：灰瓦/石板瓦屋面备选（规整方瓦，与 Poly Haven grey_roof_tiles 二选一或混用） |
| 30 | **Metal 048 A** (`Metal048A`) | ambientCG · ambientCG (Lennart Demes) | CC0 | 2K · 2048² · — | [textures/ambientcg_Metal048A/](textures/ambientcg_Metal048A/) | BaseColor, Normal_DirectX, Normal_OpenGL, Roughness, Displacement, Metalness, Other, Other, Other, Other, Other | 6.4 MB | canal, highway | 运河篇：黄铜灯笼骨架/门环/船钉；公路篇：铜管件、装饰金属 |
| 31 | **Metal 050 A** (`Metal050A`) | ambientCG · ambientCG (Lennart Demes) | CC0 | 2K · 2048² · — | [textures/ambientcg_Metal050A/](textures/ambientcg_Metal050A/) | BaseColor, Normal_DirectX, Normal_OpenGL, Roughness, Displacement, Metalness, Other, Other, Other, Other, Other | 6.8 MB | highway | 公路篇：拉丝铝板（冷藏车厢体/侧裙/油箱/栏杆） |

## 2. HDRI（Pure Sky，4K Radiance .hdr，CC0）

| # | 名称 / slug | 角色 | 来源 · 作者 | 许可 | 文件 | 大小 | 适用场景 | 用途建议 | 备注 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | **Kloppenheim 06 (Pure Sky)** (`kloppenheim_06_puresky`) | `highway_sunset_primary` | Poly Haven · Greg Zaal, Jarod Guest | CC0 | [`hdr/highway_dusk_kloppenheim_06_puresky_4k.hdr`](hdr/highway_dusk_kloppenheim_06_puresky_4k.hdr) | 17.4 MB | highway | 公路篇主用：金色低角度黄昏/日落 + 戏剧性云层，暖橙地平线，适合冷链重卡剪影 | Poly Haven pure sky，无地面/现代地标；4K Radiance .hdr；EV 约 12 |
| 2 | **Belfast Sunset (Pure Sky)** (`belfast_sunset_puresky`) | `highway_sunset_alternate` | Poly Haven · Greg Zaal, Dimitrios Savva, Jarod Guest | CC0 | [`hdr/highway_sunset_belfast_sunset_puresky_4k.hdr`](hdr/highway_sunset_belfast_sunset_puresky_4k.hdr) | 17.4 MB | highway | 公路篇备选：太阳贴地平线的暖色日落，云层更薄、对比柔和，适合长直公路逆光 | Poly Haven pure sky；4K .hdr；EV 约 12 |
| 3 | **Kloofendal 48d Partly Cloudy (Pure Sky)** (`kloofendal_48d_partly_cloudy_puresky`) | `canal_afternoon_primary` | Poly Haven · Greg Zaal, Jarod Guest | CC0 | [`hdr/canal_afternoon_kloofendal_48d_partly_cloudy_puresky_4k.hdr`](hdr/canal_afternoon_kloofendal_48d_partly_cloudy_puresky_4k.hdr) | 20.7 MB | canal | 运河篇主用：午后明亮蓝天 + 大朵白云，高对比阳光，水面反光与白墙高光都好看 | Poly Haven pure sky；4K .hdr；EV 约 21 |

## 3. 可直接复用的 CC0 模型（Poly Haven，2K glTF 包）

| # | 名称 / slug | 来源 · 作者 | 许可 | 面数 | 尺寸 (m) | 本地目录 | 格式 · 贴图 | 大小 | 适用场景 | 用途建议 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | **Modular Wooden Pier** (`modular_wooden_pier`) | Poly Haven · Rico Cilliers | CC0 | 84780 | 3.1×19.03×7.52 m | [models/modular_wooden_pier/](models/modular_wooden_pier/) | glTF 2.0 + 2K JPG | 23.1 MB | canal | 运河篇：模块化木栈桥/码头（船靠岸、水埠头）——最优先复用 |
| 2 | **Concrete Road Barrier** (`concrete_road_barrier`) | Poly Haven · Amal Kumar | CC0 | 80776 | 1.55×0.64×0.84 m | [models/concrete_road_barrier/](models/concrete_road_barrier/) | glTF 2.0 + 2K JPG | 11.0 MB | highway | 公路篇：混凝土防撞墩/施工围挡，放在冷链车检查站或服务区入口 |
| 3 | **Wooden Crate 01** (`wooden_crate_01`) | Poly Haven · James Ray Cock | CC0 | 6576 | 0.83×0.41×0.35 m | [models/wooden_crate_01/](models/wooden_crate_01/) | glTF 2.0 + 2K JPG | 8.3 MB | highway, canal | 公路篇/运河篇：木货箱（冷链车尾/仓库月台/码头堆货） |
| 4 | **Wooden Crate 02** (`wooden_crate_02`) | Poly Haven · James Ray Cock, Jurita Burger | CC0 | 5176 | 1.17×0.53×0.46 m | [models/wooden_crate_02/](models/wooden_crate_02/) | glTF 2.0 + 2K JPG | 8.2 MB | highway, canal | 公路篇/运河篇：木货箱变体（不同磨损，成组堆叠） |
| 5 | **Barrel 03** (`barrel_03`) | Poly Haven · Serhii Khromov | CC0 | 1473 | 0.63×0.64×0.93 m | [models/barrel_03/](models/barrel_03/) | glTF 2.0 + 2K JPG | 2.1 MB | highway | 公路篇：金属油桶/柴油桶（重卡服务区、维修点） |
| 6 | **Street Lamp 01** (`street_lamp_01`) | Poly Haven · Josh Dean | CC0 | 30610 | 0.7×0.39×3.87 m | [models/street_lamp_01/](models/street_lamp_01/) | glTF 2.0 + 2K JPG | 5.9 MB | highway | 公路篇：路灯（服务区/检查站/码头道路；现代工业风，视风格取舍） |
| 7 | **Old Tyre** (`old_tyre`) | Poly Haven · MP | CC0 | 2880 | 0.6×0.16×0.6 m | [models/old_tyre/](models/old_tyre/) | glTF 2.0 + 2K JPG | 8.7 MB | highway, canal | 公路篇/运河篇：废旧轮胎（修车点、码头防撞护舷） |
| 8 | **Rock Moss Set 01** (`rock_moss_set_01`) | Poly Haven · Kless Gyzen | CC0 | 63127 | 8.0×6.95×1.77 m | [models/rock_moss_set_01/](models/rock_moss_set_01/) | glTF 2.0 + 2K JPG | 3.3 MB | canal, highway | 运河篇/公路篇：长苔岩石组（河岸、驳岸缝隙、山道边） |
| 9 | **Rock Moss Set 02** (`rock_moss_set_02`) | Poly Haven · Kless Gyzen | CC0 | 57647 | 8.28×3.41×1.37 m | [models/rock_moss_set_02/](models/rock_moss_set_02/) | glTF 2.0 + 2K JPG | 3.6 MB | canal, highway | 运河篇/公路篇：长苔岩石组变体（与 set_01 混摆防重复） |
| 10 | **Rock 07** (`rock_07`) | Poly Haven · Jenelle van Heerden | CC0 | 27830 | 0.17×0.32×0.14 m | [models/rock_07/](models/rock_07/) | glTF 2.0 + 2K JPG | 6.3 MB | highway | 公路篇：路侧大块风化山石/云岭山道落石 |
| 11 | **Wine Barrel 01** (`wine_barrel_01`) | Poly Haven · James Ray Cock | CC0 | 10820 | 0.74×0.76×0.87 m | [models/wine_barrel_01/](models/wine_barrel_01/) | glTF 2.0 + 2K JPG | 2.2 MB | canal | 运河篇：旧木桶（酒肆/码头/船舱货物） |
| 12 | **Wicker Basket 01** (`wicker_basket_01`) | Poly Haven · Kuutti Siitonen | CC0 | 22276 | 0.38×0.3×0.12 m | [models/wicker_basket_01/](models/wicker_basket_01/) | glTF 2.0 + 2K JPG | 8.4 MB | canal | 运河篇：竹/藤编篮（船头货篮、岸边摊位；补充无真正竹编模型的缺口） |
| 13 | **Lantern 01** (`Lantern_01`) | Poly Haven · Rajil Jose Macatangay | CC0 | 33902 | 0.12×0.1×0.29 m | [models/Lantern_01/](models/Lantern_01/) | glTF 2.0 + 2K JPG | 3.0 MB | canal, highway | 运河篇：复古金属提灯/风灯（船头、码头、仓库门口）；非中式红灯笼，可改造 |
| 14 | **Shrub 03** (`shrub_03`) | Poly Haven · Rico Cilliers | CC0 | 16955 | 1.37×0.15×0.4 m | [models/shrub_03/](models/shrub_03/) | glTF 2.0 + 2K JPG | 4.5 MB | highway, canal | 公路篇/运河篇：草甸/田埂灌木（点缀草坡与河岸） |
| 15 | **Fern 02** (`fern_02`) | Poly Haven · Rob Tuytel, Rico Cilliers | CC0 | 6232 | 1.97×1.72×0.43 m | [models/fern_02/](models/fern_02/) | glTF 2.0 + 2K JPG | 3.4 MB | canal | 运河篇：林下蕨类/阴湿河边地被 |
| 16 | **Chinese Stool** (`chinese_stool`) | Poly Haven · Kirill Sannikov | CC0 | 1090 | 0.6×0.51×0.63 m | [models/chinese_stool/](models/chinese_stool/) | glTF 2.0 + 2K JPG | 6.8 MB | canal | 运河篇：中式方凳（船舱/茶肆/廊下） |
| 17 | **Chinese Tea Table** (`chinese_tea_table`) | Poly Haven · Kirill Sannikov | CC0 | 2508 | 0.84×0.84×0.5 m | [models/chinese_tea_table/](models/chinese_tea_table/) | glTF 2.0 + 2K JPG | 6.0 MB | canal | 运河篇：中式茶几（船舱/茶肆） |
| 18 | **Chinese Cabinet** (`chinese_cabinet`) | Poly Haven · Kirill Sannikov | CC0 | 15668 | 1.26×0.55×2.87 m | [models/chinese_cabinet/](models/chinese_cabinet/) | glTF 2.0 + 2K JPG | 7.2 MB | canal | 运河篇：中式旧木柜（船舱/茶肆/民居室内） |

> ⚠️ 模型贴图自带 `*_nor_gl_*`（OpenGL 法线）；UE 导入时对法线贴图勾选 **Flip Green Channel**，或直接使用 `ARM` 打包图（R=AO, G=Roughness, B=Metallic）另建 Roughness/AO。

## 4. 未下载的 Fab 免费候选

Fab 下载需要 Epic 登录。免费候选 Top 20、付费备选、来源 URL、作者、许可与推荐理由见报告：
[docs/asset_catalog_scout.md](../../docs/asset_catalog_scout.md)。原始检索数据：`tools/asset-scout/cache/fab/`。

## 5. 许可与署名

- **Poly Haven**：所有资产 CC0 1.0 Universal（Public Domain Dedication），https://polyhaven.com/license 。作者姓名来自 API `authors` 字段。
- **ambientCG**：所有资产 CC0 1.0 Universal，https://docs.ambientcg.com/license/ ；发布者 Lennart Demes / ambientCG。
- CC0 不要求署名；交付致谢中建议列出：Poly Haven（Rob Tuytel 等作者）、ambientCG（Lennart Demes）。
- 本目录未放入任何需付费、来源不明或需破解的资产。
