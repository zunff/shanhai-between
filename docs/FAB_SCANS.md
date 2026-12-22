# Fab / Quixel Megascans 免费扫描件 — 下载台账（M3 两批 19 件 + M4 批次 11 件）

> **M4 更新（2026-12-22 03:47 HKT）**：M4 三城地标另下 **11 件** Fab 素材（`artifacts/fab_m4/`，约 701.9 MiB），见文末 **「M4 批次」**。以下为 M3 两批（19 件）历史台账，保留；旧 19 件在 M4 三城老街 / 地标道具中继续复用（见 M4 批次末）。

> 用户指示：用 Edge 已登录的 Fab（Epic Games）账号下载**免费**扫描件、不买付费包（「用免费的就行，不用付费的」）；lead 负责选素材与拼装规划，agent 负责 Blender 拼装/落位/重拍（见 [`SCAN_SCENE_PLAN.md`](SCAN_SCENE_PLAN.md)）。
> 下载方式：真实登录 Edge 窗口 → 素材页 **Download** → 弹窗 `converted files → glb → High quality`（个别素材无 M 档/行位不同，落到 `_raw.glb`，见下）→ 文件落 `%USERPROFILE%\Downloads` → 复制到 `artifacts/fab/`（gitignore，**约 1.0 GB**；不入库）+ `previews/*.png`（Blender Cycles 预览）。成品拼装 GLB 入库 `public/models/scanned/`。
> 所有素材均为 **Quixel Megascans**，页面标注 **Free · Fab Standard License（Personal + Professional）· Generated with AI: No**（摄影测量扫描，不是生成式模型）；可作游戏资产，**不得单独转售/再分发原始素材**；成品拼装件内注明来源，接入时在 `docs/ASSET_SOURCES.md` §2e / §2f 保留出处。公开搜索接口 `GET /i/listings/search?seller=Quixel+Megascans&q=…` 仅用于筛候选；下载无匿名 API，需登录窗口点 Download。

## 批次 1 — 老街/民居扫描件（6 个，208.05 MiB；详见 `artifacts/fab/manifest.json`）

| # | 素材（Fab 标题 / listing uid） | 文件（`artifacts/fab/`） | 字节 | 实测（米） | 拼接用途 |
|---|---|---|---|---|---|
| 1 | **Modular Building Wall Kit** · `88e47d34-b536-4149-81cc-39820764e630` | `modular_building_wall_kit_vjtadajdw_high.glb` | 36,679,116 | 5 mesh；整组 4.00×3.008×1.00 | 灰泥墙+旧木窗 5 件套：老街扫描楼墙身 |
| 2 | **Roof Tile** · `d2d20427-ce69-4e41-bc55-55fcb9fe11fe` | `roof_tile_tmsmfdviw_high.glb` | 21,891,816 | 0.220×0.062×0.152 | 红陶单瓦：屋脊/檐口/混铺细节 |
| 3 | **Old Wooden Door** · `80e384cb-a50a-4721-8304-71903945ff69` | `old_wooden_door_wbdjciudw_high.glb` | 34,919,224 | 1.406×2.331×0.092 | 做旧木格玻璃双开门：铺面/民居门 |
| 4 | **Old Wooden Window** · `a093a890-4f09-4575-adde-e316f16d7bb5` | `old_wooden_window_vmfwcabdw_high.glb` | 41,401,212 | 1.275×2.032×0.104 | 旧木窗 12 格：二层/临街窗 |
| 5 | **Modular Shrine Roof Top** · `a8e5e86e-e87d-42f7-9ea4-66c22d1250be` | `modular_shrine_roof_top_wkkmfaodw_high.glb` | 39,247,340 | 2.377×0.844×2.334（4 mesh） | 瓦屋面+屋脊/瓦当/滴水：扫描坡屋顶 |
| 6 | **Modular Shrine Roof Bottom** · `81ee97bf-979a-447d-8fd4-ea76a6ae9dff` | `modular_shrine_roof_bottom_wkkmej0dw_high.glb` | 44,019,712 | 2.377×1.194×2.334（5 mesh） | 下层瓦面+檐口/檐下木构；与 #5 叠合完整屋顶 |

完整 SHA-256 / 节点 / 贴图数：`artifacts/fab/manifest.json`；预览 `previews/<同名>.png`。

## 批次 2 — 海岸渔村 / 码头 + 山道茶驿 / 市集（13 个，795.6 MiB；详见 `artifacts/fab/manifest2.json`）

| # | 素材（Fab 标题 / listing uid） | 文件（`artifacts/fab/`） | 质量 | 字节 | 实测（米） | 规划用途（场景 → 用法） |
|---|---|---|---|---|---|---|
| 7 | **Painted Wooden Door** · `d2f56968-9535-4d2e-985d-816e718b74b5` | `painted_wooden_door_vmqifgedw_high.glb` | High | 37,889,700 | 3 mesh；1.542×3.32×0.165 | **海岸渔村**：淡绿掉漆木格玻璃双开门+门框 → 渔村小屋/海边铺面正门 |
| 8 | **Framed Wooden Window** · `cf797310-6aa8-4ab5-9000-cef2a6f5dbf7` | `framed_wooden_window_vmgjfabdw_high.glb` | High | 42,320,560 | 1.61×2.536×0.326 | 海岸渔村：带厚木框旧窗（大窗，可做石屋/木屋朝海窗） |
| 9 | **Modular Building Base Kit** · `e010baca-d79c-4615-9470-b025da2bbfaf` | `modular_building_base_kit_wdetbjudw_high.glb` | High | 40,778,900 | 4 mesh；4.00×4.00×0.355 | 海岸渔村：墙基/石基/踢脚（先量各片再排布）→ 石屋下半截/临水墙脚 |
| 10 | **Wooden Boat** · `44ddaeb1-fe4c-4db5-bdec-fa58d5e82622` | `wooden_boat_vemgdcmbw_high.glb` | High | 43,747,360 | 0.988×0.396×4.016 | 海岸/码头：做旧木划艇（拖上岸/靠泊/屋旁） |
| 11 | **Rope Coil** · `8ec7aab4-8be8-442e-95ab-840a8fa32932` | `rope_coil_vcsoddfs_high.glb` | High | 52,306,660 | 0.179×0.236×0.181 | 码头/船边小件：缆绳盘 |
| 12 | **Wooden Barrel** · `a9d0d237-ef5b-47f3-b153-f6b4ab9733f1` | `wooden_barrel_tmgpcg2fa_high.glb` | High | 42,502,000 | 0.695×0.967×0.694 | 码头/渔村/茶驿：木桶（鱼桶/水桶/茶桶） |
| 13 | **Old Wooden Crate** · `c94e4a8b-cef5-4890-88db-974705a840a3` | `old_wooden_crate_xchoej3_high.glb` | High | 38,133,420 | 0.482×0.227×0.259 | 码头/渔村/夜市：旧木箱（渔获箱/茶箱/货箱） |
| 14 | **Smoked Fish** · `e0b85907-6447-4538-a4b7-6bd2a82d3e22` | `smoked_fish_weflciqaa_high.glb` | High | 47,603,388 | 0.302×0.039×0.05 | 海岸渔村：单条熏鱼（晒鱼架/渔获摊/木箱上） |
| 15 | **Modular Wooden Wall Kit** · `6f7b244d-a497-427b-8cc2-e98524579346` | `modular_wooden_wall_kit_wcusdaudw_high.glb` | High | 37,538,496 | 5 mesh；2.25×2.25×0.75 | **山道茶驿/山神庙**：木墙板套件 → 木构茶棚/神龛墙身 |
| 16 | **Japanese Stone Lantern** · `df421cf4-2482-40f9-bb05-9bbe89632325` | `japanese_stone_lantern_vkubdbv_high.glb` | High | 50,409,724 | 0.577×1.522×0.602 | 山道/茶驿入口：苔石灯笼（1.52 m，夜景点光） |
| 17 | **Japanese Decorative Lantern** · `07f8fd7d-514f-48f3-943e-c422d9b87ba9` | `japanese_decorative_lantern_veplchiqx_raw.glb` | raw | 212,668,676 | 0.295×0.792×0.294 | 茶驿檐下/夜市/渔村店前：装饰灯笼（拼装时贴图降 1024） |
| 18 | **Old Stove** · `dc16c790-18db-41db-9631-4774ee20a4ab` | `old_stove_ueppbilga_high.glb` | High | 38,902,164 | 0.353×0.832×0.373 | 茶驿：旧炉/茶炉（可加暖光点光） |
| 19 | **Clay Pitcher** · `bfce80f1-f5aa-4a72-b330-db794f6e0c1c` | `clay_pitcher_tl0vfhxfa_raw.glb` | raw | 149,457,984 | 0.192×0.319×0.193 | 茶驿/渔村/夜市：陶壶（桌上/炉边/摊前） |

> 说明：`japanese_decorative_lantern`、`clay_pitcher` 两件因弹窗行位不同下到了 `_raw.glb`（全分辨率、文件较大）；拼装时降采样到 1024 即可，不必重下。`Slate Roof`（769066c4-…）经核为**材质贴图集**不是 3D 扫描模型，**未下**；屋顶统一用 Shrine Roof Top/Bottom + Roof Tile。
> 预览：`artifacts/fab/previews/`（19 张，420×360 Cycles；已看过：淡绿旧木门、苔石灯笼、4 m 木划艇、Shrine 瓦顶、灰泥墙+旧窗、旧木窗——质感很好）。全量 SHA-256 / 文件清单：`artifacts/fab/manifest2.json`（批次 2）。

## 已在库中（用户此前保存，未下载）
- `Industrial Miscellaneous Plank Bar Wood Weathered 04`（Quixel Megascans，库内 1 件；Downloads 未取）。

## 拼装规划 / 场景分配
见 [`docs/SCAN_SCENE_PLAN.md`](SCAN_SCENE_PLAN.md)：
- **山海城老街 · 扫描临街楼**（task-27，`scan-facades` 进行中）——用批次 1 的墙 kit / 旧木门 / 旧木窗 / Shrine 瓦屋顶 + Roof Tile。
- **海岸渔村 / 码头**（下一棒 `scene-scans`）——Painted Wooden Door + Framed Wooden Window + Base Kit + Wall Kit + Shrine 瓦顶 / Roof Tile；木船、木桶、绳圈、旧木箱、熏鱼。
- **山道茶驿 / 山神庙**（下一棒）——Modular Wooden Wall Kit + Shrine 瓦顶 + Roof Tile；Stone Lantern、Decorative Lantern、Old Stove、Clay Pitcher、Wooden Barrel、Old Wooden Crate。
- **夜市 / 集市摊（可选）**——灯笼 + 木桶/木箱/熏鱼/陶壶 + 现有摊棚。

## 说明 / 未做
- 候选但未下：Modular Building 1st/4th Floor Kit、Wooden Wheel、Old Wooden Bucket、Large Clay Jug、Cabbage、Historic Bazaar Kettle/Basket/Sack/Lamp 系列、KHS/KCISA 韩国宫阙（CC-BY，1–14 GB）、Freepoly `Scan Door Brick Wall Building`（免费档）、`Asian Canal Environment`（免费）。付费中国古镇包**未买**。
- 当前游戏内（main `a425b9b`）仍是 21 车 + 24 建筑 + 23 行人 + 6 Poly Haven 道具；扫描件拼装成品由 task-27 / 下一棒落地后更新。

---

## M4 批次 — 三城地标新下 Fab 素材（2026-12-22 02:00–02:35，11 件 / 735,955,685 B ≈ 701.9 MiB）

> **用途**：M4 三城真实地标复刻（重庆/西安/成都）与夜市/兵马俑小件。文件落 `artifacts/fab_m4/`（gitignore，**原始下载不入库**；只有 Blender 拼装成品进 `public/models/landmarks/`，成品内嵌降采样贴图）。下载方式同 M3：lead 用已登录 Edge → Fab 素材页 **Download** → `converted files → glb → High`（个别为 raw）；清单见 `artifacts/m4_pool/fab_wishlist.txt`（35 行 P0/P1/P2）与 `docs/ASSET_CANDIDATES_M4.md` §1.2/§1.4/§4；下表字节/文件名按 2026-12-22 03:34 `artifacts/fab_m4/` 实测。
> **口径说明**：任务口述为「新下 Fab 10 件」，但 `artifacts/fab_m4/` 实际有 **11 个文件 / 11 项素材**（其中 Stone Carved Lion 为 zip、Bamboo Stick 为 raw 大件）；本台账按实际 11 件记录。
> **许可**：两件为 **CC-BY**（Terracotta Warrior · Pixol3d；Qianlong Emporer Incense Burner · artfletch）——公开分发必须署名；其余为 **Fab Standard License（免费；Personal/Professional 以素材页为准）** 或 Megascans 免费 Standard；均为免费素材，未购买任何付费包。**商业发行前需逐件复核 Fab 页面最新许可与署名要求**。

| # | 素材（Fab 标题 / listing uid） | 文件（`artifacts/fab_m4/`） | 字节 | 作者 / 许可 | 最终采用（2026-12-22 05:40 HKT） |
|---|---|---|---|---|---|
| 1 | **Terracotta Warrior** · `8144601b-65aa-43d1-a7e5-1f8a29acb3c9` | `terracotta_warrior_pixol3d.glb` | 47,783,020 | **Pixol3d · CC-BY**（需署名） | **✅ 采用**：西安兵马俑 1 尊主俑原模（148,080 tris，不减面；`xa_bingmayong.glb` R2 `d985ac4`，坑道左前景） |
| 2 | **Chinese Kneeling Archer Qin Dynasty Raw Scan** · `2c37d9ff-06bc-4389-9b40-815dfec43bcd` | `chinese_kneeling_archer_qin_raw_scan.glb` | 25,486,988 | **JordanFry3D · Fab Standard（免费，Personal）** | **✅ 采用**：西安兵马俑 2 尊跪射俑（减面 ~12k tris；`xa_bingmayong.glb` R2 坑道内） |
| 3 | **Stone Carved Lion** · `3069f7ed-b542-4d36-a18e-7e5206fde73a` | `stone_carved_lion_tingtingyang_glb.zip`（zip） | 143,761,169 | **tingting Yang · Fab Standard（免费，Personal）** | **✅ 采用**：石狮（`xa_bingmayong`/馆入口等；按 lead 确认与西安 `SOURCES.md`「石狮（城墙/钟鼓楼/博物院入口）」）；旧自建 `ARCH_StoneLion` 仍在其他件复用 |
| 4 | **Qianlong Emporer Incense Burner** · `53ff3567-32b9-4869-9751-3ac12d547bb8` | `qianlong_incense_burner_artfletch.glb` | 68,230,264 | **artfletch · CC-BY**（需署名） | ⬜ **未采用/仅备选**（已下载入候选池；各城 SOURCES 未登记为最终 GLB 使用） |
| 5 | **Japanese Arched Wooden Bridge** · `b52a182a-d18b-4287-858e-e7c140483ae9` | `japanese_arched_wooden_bridge_high.glb`（High 大件） | 44,388,928 | Quixel Megascans · Fab Standard（免费） | ⬜ **未采用/仅备选**（已下载入候选池；SOURCES 未登记） |
| 6 | **Japanese Komainu Statue** · `d2a0a9bf-017e-467e-ad81-d3832aa728fd` | `japanese_komainu_statue_high.glb`（High 大件） | 49,528,412 | Quixel Megascans · Fab Standard（免费） | ⬜ **未采用/仅备选**（已下载入候选池；SOURCES 未登记） |
| 7 | **Historic Bazaar Kettle Clay Old** · `268f5b0b-195b-49f8-bba8-abd71207a064` | `historic_bazaar_kettle_clay_old_high.glb` | 25,157,424 | Quixel Megascans · Fab Standard（免费） | ⬜ **未采用/仅备选**（已下载入候选池；SOURCES 未登记） |
| 8 | **Historic Bazaar Basket Wicker Old 24** · `bdbc2f00-ea8d-48f8-b999-c6019d23fbb0` | `historic_bazaar_basket_wicker_old_24_high.glb`（High 大件） | 44,917,056 | Quixel Megascans · Fab Standard（免费） | ⬜ **未采用/仅备选**（已下载入候选池；SOURCES 未登记） |
| 9 | **Historic Bazaar Sack Hemp Old** · `c8885ad5-cd6a-4268-a1da-e6d7a95344a9` | `historic_bazaar_sack_hemp_old_high.glb`（High 大件） | 64,318,508 | Quixel Megascans · Fab Standard（免费） | ⬜ **未采用/仅备选**（已下载入候选池；SOURCES 未登记） |
| 10 | **Bamboo Stick** · `c87e5220-c070-4eaf-a2ac-06bfc1654aa7` | `bamboo_stick_raw.glb`（**raw 大件**，220.5 MB） | 220,507,372 | Quixel Megascans · Fab Standard（免费） | ⬜ **未采用/仅备选**（已下载入候选池；SOURCES 未登记；raw 需减面） |
| 11 | **Bamboo Plant** · `61c87d49-a691-4b1e-bae4-346eab8182f0` | `bamboo_plant_projectdot.glb` | 1,876,544 | **ProjectDot · Fab Standard（免费，Personal）** | ⬜ **未采用/仅备选**（已下载入候选池；SOURCES 未登记） |

**实际采用状态（最终，2026-12-22 05:40 HKT）**
- **最终用于 GLB 的 3 件**（以各城 `SOURCES.md` 为准，lead 确认）：① `terracotta_warrior_pixol3d` → 兵马俑 1 尊主俑原模（Pixol3d，CC-BY）；② `chinese_kneeling_archer_qin_raw_scan` → 兵马俑 2 尊跪射俑（JordanFry3D）；③ `stone_carved_lion_tingtingyang` → 石狮（tingting Yang）。对应最终成品 `public/models/landmarks/xian/xa_bingmayong.glb`（别名 `xa_terracotta.glb`，48.7 MB / 382,591 tris / 118 尊陶俑：Fab 立俑 1 + Fab 跪射俑 2 + 115 mint 陶土重着色）。
- **其余 8 件**（#4–#11：Qianlong 香炉、Arched Wooden Bridge、Komainu、Bazaar Kettle/Basket/Sack、Bamboo Stick、Bamboo Plant）已下载入 `artifacts/fab_m4/` **候选池，最终未采用/仅备选**（各城 `SOURCES.md` 未登记为最终 GLB 使用）。**不得写「11 件全部采用」。**
- `artifacts/fab_m4/` 全部文件**不入库**（`artifacts/` gitignore）；拼装成品内嵌降采样贴图（≤1024²）到 `public/models/landmarks/<city>/*.glb`，原始件不得单独转售/再分发（Fab Standard）；**CC-BY 两件中，已采用的 `terracotta_warrior_pixol3d`（Pixol3d）在公开发行前必须署名**（建议进 `NOTICES.txt` + 游戏 Credits + Press Kit）；`Qianlong`（artfletch，CC-BY）未采用、仅候选。
- 未下载（wishlist 其余 P1/P2，未取用）：Bamboo Chair、Yanmen Pass、Rock Cliff、Stone Lantern、Chinese Censer 118、Chinese Ding 48、Dragon Chiwen、Chinese Bridge Ornament、Scan Door Brick Wall Building 7、Second Komainu、Historic Bazaar Pot/Jug/Lamp/Cabinet/Container/Fan、Japanese Stone Bridge、Japanese Bridge Railing、Wooden Bench/Stool 等——未购付费包。

### M4 其它素材池（同批在线下载，非 Fab）

| 池 | 位置（均 gitignore） | 来源 / 许可 | 使用口径 |
|---|---|---|---|
| **mint.gg CC0 池** | `artifacts/m4_pool/mint*`：`mint/`（48 文件）、`mint_cd/`（61）、`mint_xian/`（20）、`mint_scout/`（29）+ `mint_prev/`、`mint_cd_thumbs/`、`mint_scout_manifest.json`、`mint_manifest.json` | mint.gg，**公开 CC0 1.0**（模型页标注） | **模型多为低模**（风格化/干净），**只作拼装材 / 远景 / 补位**，不单独充当写实 hero；已用：成都 `giant-panda`/`bamboo-grove-cluster`/`chinese-paifang-archway`/`chinese-palace-hall` 等（见成都 SOURCES）；西安 `chinese-palace-hall`/`chinese-paifang-archway`/`red-paper-lantern` 等重着色；重庆来福士/解放碑/李子坝/索道等。逐项见各城 `SOURCES.md` |
| **Poly Haven CC0 PBR** | `artifacts/m4_pool/ph/`（40 个 1k diff/nor/rough 文件）+ `ph_thumbs/`；旧 `assets/external/textures`、`assets/cc0_used/` | Poly Haven，**CC0 1.0**（https://polyhaven.com） | 真实扫描 PBR：灰砖/石板/瓦/木/黄土/花岗岩/抹灰/茅草等；用于三城地标砖石/木构/广场/河岸/地面（不是色块） |
| **参考图** | `docs/landmark_refs/<city>/*_ref*.jpg|png` + `SOURCES.md` | 公开可访问照片/网页图（Wikimedia Commons / Pexels / Pixabay / Unsplash / Trip.com CDN / 旅游媒体等；部分带水印图仅内部） | **仅内部造型对照，不入 GLB、不随游戏或 Press Kit 分发**；逐张来源/作者/许可见各城 SOURCES |
| **旧自建套件** | `public/models/architecture/kit/`、`bridges/`、`logistics/`、`truck/`、`vegetation/` 等（仓库内，项目原创） | 项目自建 | M4 地标继续复用 `ARCH_Pagoda_Finial`、`ARCH_StoneLion`、`ARCH_Lantern_Red`、`ARCH_LanternPost` 等 |
| **程序化结构** | 各城 `tools/blender/landmarks/{cq,xa,cd}_*.py` | 项目原创（Pillow 文字/贴图除外） | 仅道路/桥缆/桁架/幕墙分格/栏杆/灯带/喷泉/雕塑/地面/结构件与招牌文字；不充当建筑体量 |

### 旧 19 件在 M4 的复用（不重复下载）

- `S1_OldPlasterHouse` / `S2_OldShopfront` / `S3_NarrowTownhouse`（`public/models/scanned/`）：三城 `old` 老街连排扫描楼（重庆洪崖洞/磁器口带、西安回民街/书院门带、成都宽窄/锦里/九眼桥/草堂带）；成都宽窄/锦里另用 S1/S2 作主景深楼。
- `C1_MountainTeaShed` → 成都宽窄巷子茶馆木棚；`B2_FishingShed` → 成都熊猫基地游客中心（减面/缩放到 7.6 m / 11 m）。
- `P_Barrel / P_Crate / P_ClayPitcher / P_DecoLantern / P_Stove / P_StoneLantern / P_SmokedFish / P_RopeCoil` → 西安回民街/钟鼓楼/城墙、成都宽窄/锦里/草堂、重庆洪崖洞等道具；`P_StoneLantern` 用于大雁塔唐灯广场等。
- 旧扫描件原始文件仍在 `artifacts/fab/`（本机，不入库）；成品在 `public/models/scanned/` + `SOURCES.md`（见 `ASSET_SOURCES.md` §2e–§2g，M3 历史段落保留）。

> 以上 M4 素材台账与 `docs/ASSET_SOURCES.md` 顶部「M4 概览」配套；新素材登记规则见 `AGENTS.md` §2 与 `docs/LANDMARK_SOP.md` §2。

## 反馈优化轮（2026-12-22 11:35 HKT）— S4_MarketHouse（由既有 M3/M4 扫描件拼装）

> 本轮**没有新下载外部素材**（浏览器仅用于 Fab 页面检索/许可核对；Bamboo Chair 等页面已出现付费档，未购买）。新增成品 `public/models/scanned/S4_MarketHouse.glb`（“山海茶铺”）复用以下 5 个已在本机 `artifacts/` 的 Quixel Megascans 免费件 + 4 个既有扫描小道具：

| 用途 | 源文件（本机，不入库） | 来源/许可 |
|---|---|---|
| 茶铺主墙身/窗/门框 | `artifacts/fab/modular_wooden_wall_kit_wcusdaudw_high.glb` | Modular Wooden Wall Kit · Quixel Megascans · Fab Standard（Free） |
| 坡屋顶/檐下木构 | `artifacts/fab/modular_shrine_roof_bottom_wkkmej0dw_high.glb` | Modular Shrine Roof Bottom · Quixel Megascans · Fab Standard（Free） |
| 茶摊藤篮 | `artifacts/fab_m4/historic_bazaar_basket_wicker_old_24_high.glb` | Historic Bazaar Basket Wicker Old 24 · Quixel Megascans · Fab Standard（Free） |
| 茶摊麻袋 | `artifacts/fab_m4/historic_bazaar_sack_hemp_old_high.glb` | Historic Bazaar Sack Hemp Old · Quixel Megascans · Fab Standard（Free） |
| 茶壶/陶器 | `artifacts/fab_m4/historic_bazaar_kettle_clay_old_high.glb` | Historic Bazaar Kettle Clay Old · Quixel Megascans · Fab Standard（Free） |
| 木箱/纸灯/旧炉/陶壶 4 小件 | `public/models/scanned/P_{Crate,DecoLantern,Stove,ClayPitcher}.glb`（原始：`artifacts/fab/old_wooden_crate…` / `japanese_decorative_lantern…` / `old_stove…` / `clay_pitcher…`） | 既有扫描拼装件；Fab Standard（Free） |
| 招牌/幌子文字 | `tools/blender/scanned/build_s4_market.py`（Pillow + 项目字体，`S4_tea.png` 1024×512） | 项目原创贴图 |

**成品**：`S4_MarketHouse.glb` 13,153,976 B / 单 mesh / 210,572 tris / 168,182 顶点 / 7.35×8.26×7.30 m / 13 材质 / 37 贴图（≤1024²）；正面 +Y、底 z=0、原点同 S2。拼装脚本 `tools/blender/scanned/build_s4_market.py`（先 `downsample_glb.py` 1024/512 降采样，再 Blender 4.5 合并导出；检查报告 `artifacts/scanned/s4/report.json`，不入库）。预览 `public/models/scanned/previews/S4_MarketHouse_{front,f34,stall}.png`，归档 `docs/screenshots/177-scanned-s4-teahouse.png`。

**导入**：`SHANHAI_IMPORT_ONLY=scan/S4_MarketHouse` 局部导入（`artifacts/ue/feedback-import-s4.log`）；`imported_assets.json` / `ShanhaiAssets.generated.inl` 各新增 1 条（`scan/S4_MarketHouse`）。商业发行前按项目口径复核许可；不得单独转售/再分发原始件。
