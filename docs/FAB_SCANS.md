# Fab / Quixel Megascans 免费扫描件 — 下载台账（2026-12-21 22:31–23:29，两批共 19 个 GLB）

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
