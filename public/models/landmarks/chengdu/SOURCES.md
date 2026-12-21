# 山海之间 · 成都地标（public/models/landmarks/chengdu/）素材来源与拼装说明 · 第 2 轮（R2）

> 任务：M4 多城市 · `landmark-chengdu`。成都 8 个真实地标。**第 1 轮（commit `d26e2d0`）经 lead 复审 8/8 FAIL**（空广场/玩具陈列感、无围合/密植/做旧、霓虹赛博、缺红橙 LED 主立面、廊桥瓦顶暗），本目录为**第 2 轮重做版**：重写空间结构（宽窄=9.8 m 窄巷、锦里=牌坊+古街、熊猫/草堂=密林溪畔近景）、重做素材密度与做旧、重画红橙金 LED 媒体幕墙（天府/环球）、鎏金泛光瓦顶+三层重檐楼阁（安澜）、去霓虹改日景/蓝调、换 Poly Haven CC0 HDRI 天空 + 参考同构图机位；并按 world-core 要求导出前按材质桶合并（unique mesh ≤ 26，原 200–1200）。逐件「R1 FAIL → 整改 → R2 逐项」见 `docs/landmark_refs/chengdu/<slug>_review.md`。

## 1. 成品清单（`manifest.json` 为准；R2）
| slug | 地标 | bbox W×D×H (m) | 唯一网格三角 / 实例三角 | unique mesh / 节点 | GLB | 贴图 | 说明（R2） |
|---|---|---|---|---|---|---|---|
| `cd_kuanzhai` | 宽窄巷子（hero） | 56.0 × 152.0 × 23.2 | 361,130 / 1,516,315 | 21 / 111 | 27.0 MB | 96 | **9.8 m 宽 × ~112 m 窄巷**：两侧 15 开间 ×2 连续 2 层立面（S2×8/S1×8/machiya×4/木屋×3/院落×3/餐馆+塔）；连续木构檐廊（灰瓦挑檐+红柱 24+椽枋）；36 块悬挂店招/立面匾；巷道灯串 15 道+红灯笼 46；左侧溪沟+青石阶拱桥+木桥；16 株叶云树冠+11 竹丛；巷口「宽窄巷子」牌坊、巷尾绿瓦茶馆+23 m 塔 |
| `cd_panda` | 熊猫基地（hero） | 108.0 × 88.0 × 15.8 | 397,934 / 2,345,606 | 19 / 149 | 26.5 MB | 88 | 3 只 hero 近景（平台侧背进食成体 2.20 m + 幼崽 + 高栖台成体；米白做旧+roughen+侧背姿态），另 2 只藏竹后+小熊猫；竹丛 60+ 新竹 8（132 片/丛叶簇）+9 叶云树冠；粗圆木平台 13.4×8 m + 二层高栖台 7.2×6.2 m；苔土+苔斑+蕨 26/灌木 12/苔石 14/倒木 11/芦苇 8；B2 扫描木棚游客中心、牌坊、石碑、导览牌；镜头围栏内近景（距成体 ~6 m） |
| `cd_jinli` | 锦里 / 武侯祠 | 54.0 × 128.0 × 23.5 | 461,338 / 1,403,642 | 26 / 98 | 32.1 MB | 110 | 以 14.3 m 宽 × 10.5 m「锦里」重檐牌坊为主体近景（大匾 4.5 m+「西蜀第一街」6.4 m+梁下/两侧灯笼）；两侧红墙 3.55 m+「三国圣地/西蜀第一街」壁匾+石狮 2+石灯 2+竹丛；牌坊后 9.6 m 古街 20 开间（S2/S1/木屋/院落）+连续檐廊+戏台+店招；街尾 14.2 m 绿瓦武侯祠大殿+红墙+23.5 m 塔；12 叶云树+8 竹丛；前场 8 名 CC0 行人+盆栽（镜头距牌坊 ~15 m） |
| `cd_chunxi` | 春熙路 / IFS·太古里 | 156.7 × 114.9 × 101.4 | 390,678 / 1,111,820 | 17 / 54 | 23.3 MB | 72 | 去霓虹改白天/蓝调仰拍：IFS 21×21×102 m 蓝玻璃幕墙塔（两向玻璃+银竖梃 11/横梃 22/面+60 处随机暖窗+银冠）；16.5 m 巨型爬墙熊猫趴跨塔角 z≈33–50 m（侧背/仰拍，占画面 ~45%）；深蓝玻璃裙楼 48 m 宽（银梃/暖大堂带/雨棚/IFS 金匾）；太古里黑金匾+牌坊+川西院落；叶云树+8 名 CC0 行人；7 座靛蓝背景塔（收拢至 ±78 m） |
| `cd_tianfu` | 天府广场 / 双子塔 | 170.4 × 164.1 × 241.1 | 230,245 / 1,088,251 | 19 / 78 | 16.9 MB | 56 | 双塔 28×28×220 m（加粗）+ 收分冠/金尖顶至 241 m；**红→橙→金 LED 媒体幕墙**（自绘 `led_tianfu.png`：3 层金波+太阳神鸟环×2+川剧脸谱×2+竖条光栅）铺满正/左/右三面+金/银横带；圆形广场 r 44 m + 金环太阳神鸟（四鸟/十二芒/发光环）+ 12 根铜金文化柱 + 16+6 束金/红发光喷泉 + 环形金灯带；科技馆/艺术宫红瓦展馆+暖窗；11 座外环亮窗楼+2 座 40–52 m 玻璃塔作灯海；12 叶云树+暖球路灯+花箱/长椅 |
| `cd_dufu` | 杜甫草堂 / 浣花溪 | 88.0 × 76.0 × 15.0 | 286,876 / 1,405,944 | 18 / 131 | 21.5 MB | 66 | 溪南岸近景（距主屋 ~24 m）：做旧茅屋群（主屋 5.0 m+两翼 4.35/4.5 m+后仓，做旧 tint+roughen+木门廊/茅草檐披/暖窗 3 处+檐下灯笼 7）+「杜甫草堂」匾；浣花溪 10.4 m 宽低粗糙反射水面（地面按溪切开，前景水面+倒影）+ 石驳岸/芦苇/苔石 + 七段青石拱桥 2.6 m 宽 + 木园桥；厚茅草「少陵草堂」碑亭+石碑；红墙 3.35 m+月洞门「花径」+石环+暗绿洞景；柴门（西侧，2.75 m）+ 竹篱 13 扇分列中轴两侧（中轴敞开直通主屋门廊）+ 盆栽 4 + 灯笼 2；园亭+茶座；19 叶云树（n≈440 细叶 0.48）+30 竹丛（126 片/丛）+蕨 26+灌木 14+苔石 18+花 12+苔斑 15 |
| `cd_anlan_bridge` | 安顺廊桥 / 九眼桥 | 148.0 × 127.3 × 48.3 | 347,549 / 1,085,866 | 18 / 68 | 20.5 MB | 70 | 96 m 三孔石拱桥身 + 3 段廊屋**鎏金泛光瓦顶**（深琥珀金瓦自发光 0.50+金脊/檐口灯带 3.6+瓦垄肋+山花）+**三层重檐主楼**（3×重檐四角亭叠置+4 道金裙檐+金宝顶/塔刹，总高 ≈48 m）+两端鎏金小亭+桥头牌坊/石狮；江面 rough 0.055 水面 + 水线金灯 31 颗+沿岸/桥面灯串 → 金色倒影；右岸九眼桥酒吧街木栈道/伞座/摊车/灯串；镜头退至水面（距桥 ~40 m、lens 19–21）纳全桥+倒影；**修复 EXT_texture_webp**（唯一触发件，见 §2.6） |
| `cd_global_center` | 新世纪环球中心 | 230.7 × 206.9 × 105.3 | 251,224 / 853,534 | 13 / 44 | 14.4 MB | 48 | 主楼 170×88×90 m+两翼 32×76×68 m（总宽 ≈208 m，较 R1 400 m 收 48%）；**整面 162×79 m 红橙 LED 媒体幕墙**（自绘 `led_global.png`：竖条光栅+5 道金波+太阳神鸟×4+川剧脸谱×5+火花，自发光 2.15）+细银格栅（竖梃 29/横梃 10）+两侧 LED 包边；蓝色正弦波浪冠 56 段+第二道蓝带+金线+36 肋玻璃穹顶；金匾「环球中心 GLOBAL CENTER」50 m（黑底金字 2.9）+「新世纪环球中心」30 m+8 组金/暖入口+银雨棚；暖红金喷泉（16+6 束发光水柱+24 池灯）+红金旗幡 4+暖球路灯 8+树池/长椅/摊车+8 名 CC0 行人；背景 7 座暗蓝办公楼（暖窗带/金冠） |

- 预算：单件 14–32 MB（限 80 MB）✓；贴图全部 ≤1024²（内嵌 JPEG，`cd_optimize.py` 去重）✓；唯一网格面数 230k–461k：**锦里 461k 超 400k 目标 +15%**（30 开间扫描立面+8 行人；已在 review/SOURCES 如实标注，如需可再降 Decimate/减行人），其余 ≤398k。
- **最终 GLB 落盘（world-core 按此重导）**：`cd_kuanzhai` 03:49:55, 27.0MB、`cd_panda` 03:56:47, 26.5MB、`cd_jinli` 04:00:47, 32.1MB、`cd_chunxi` 03:55:00, 23.3MB（4 hero 已 PASS，不再改）；`cd_tianfu` 04:20:31, 16.9MB、`cd_global_center` 04:17:51, 14.4MB（world-core 已导版未再改）；**`cd_anlan_bridge` 04:29:40, 20.5MB（EXT_texture_webp 修复+深琥珀金瓦版，需重导）**、**`cd_dufu` 04:29:35, 21.5MB（中轴开敞+细叶+溪流可见版，需重导）**。
- 预览：`previews/<slug>_{front,f34,night}.png`（1000×800，Cycles 16–18 spp + OIDN，Poly Haven HDRI 日景/蓝调 + 参考同构图 CUSTOM 机位）；hero 及 草堂 另有 `_closeup.png`；对比图 `docs/landmark_refs/chengdu/<slug>_compare.png`（1900×940，左参考右 R2 预览）。

## 2. 素材来源与许可
### 2.1 Megascans 扫描件（Fab Free · Fab Standard License；原始不入库，成品 `public/models/scanned/`）
`S1_OldPlasterHouse`、`S2_OldShopfront`、`C1_MountainTeaShed`、`B2_FishingShed`（各含 Modular Building Wall/Window/Door、Shrine Roof 等；详见 `public/models/scanned/SOURCES.md` / `docs/FAB_SCANS.md`）。R2 用法：宽窄（S2×8、S1×8；C1 本轮未用）、锦里（S2×8、S1×8）、熊猫（B2 游客中心 Decimate 0.14）。S1/S2 Decimate **0.05**、实例共享（GLB 仅存 2 个扫描网格）；做旧 tint/roughen。
### 2.2 mint.gg CC0 1.0 模型（原始下载不入库：`artifacts/m4_pool/mint_cd/`、`mint_xian/`；成品同款亦见 `public/models/city_assets`）
- 通用：`chinese-paifang-archway`（宽窄牌坊、熊猫门头、锦里牌坊、安澜桥头、太古里牌坊）、`chinese-restaurant`（宽窄巷尾茶馆、锦里武侯祠大殿）、`chinese-pagoda`（宽窄/锦里塔）、`chinese-courtyard-house`（宽窄后排/锦里/太古里）、`chinese-temple-pavilion`（安澜主楼×3+端亭×2、锦里戏台）、`chinese-buddhist-temple`（锦里远殿）、`chinese-garden-pavilion`（熊猫休息亭、草堂园亭）、`chinese-tea-table`/`chinese-wooden-stool`/`chinese-wooden-armchair`、`street-food-cart`、`wooden-market-stall`、`patio-umbrella`、`wooden-park-bench`、`potted-chinese-evergreen`、`concrete-street-planter`、`topiary-ball-tree-planter`、`stone-pagoda-lantern`、`stone-lion-garden-statue`、`modern-led-street-light`、`cast-iron-street-lamp`、`hanging-basket-planter`、`bamboo-fence-panel`、`wooden-garden-gate`、`wooden-garden-bridge`、`stone-arch-bridge`、`covered-wooden-bridge`、`japanese-black-pine-tree`、`pine-tree`、`keto...`（未用项略）。
- 熊猫：`giant-panda`×6（1 平台 hero、1 高栖台、2 竹后/草地、1 后排）、`giant-panda-cub`×1、`red-panda`×1；`bamboo-grove-cluster`×60+、`green-bamboo-stalks`×8；`bamboo-hut`（草堂两翼×3/后仓、熊猫科普屋）。
- 宽窄：`kyoto-machiya-townhouse`、`japanese-wooden-house`、`ancient-chinese-house`（未用）。
- 锦里：`kyoto-machiya-townhouse`、`japanese-wooden-house`。
- 春熙：`glass-skyscraper-tower`（IFS 核）、`modern-shopping-mall`、`shopping-mall-building`、`glass-office-building`、`modern-office-skyscraper`、`futuristic-skyscraper`、`hong-kong-apartment-tower`。
- 天府：`glass-skyscraper-tower`×2（双塔核）、`glass-office-building`、`modern-office-skyscraper`、`mid-rise-office-building`、`hong-kong-apartment-tower`（外环楼群）。
- 草堂：`japanese-tea-house`（主屋）、`bamboo-hut`×3、`wooden-garden-gate`、`wooden-garden-bridge`。
- 安澜：`stone-arch-bridge`、`covered-wooden-bridge`×3、`chinese-temple-pavilion`×5、`chinese-paifang-archway`×2、`glass-skyscraper-tower`/`modern-office-building`/`mid-rise-office-building`、酒吧街家具。
- 环球：`modern-shopping-mall`、`shopping-mall-building`×2、`glass-office-building`/`modern-office-building`（背景）。
- 行人：`public/models/people/`（mint.gg CC0）：`chinese-man-in-casual-clothes`、`chinese-woman-in-casual-clothes`、`couple-holding-hands`（锦里 8、春熙 8、环球 8）。
- 公共 vegetation 旧套件（`public/models/vegetation/`，CC0/自建）：`rock`（苔石）、`shrub`、`reeds`、`flowers`（R1 的 camphor/ginkgo/maple/willow 叶卡树在近景呈硬片，R2 已全部改用程序化叶云树冠，不再使用其树形）。
### 2.3 Poly Haven CC0 1.0 PBR 贴图（`artifacts/m4_pool/tex/`；1k diff/nor/rough，另用 `artifacts/m4_pool/ph` 补充）
`cobblestone_floor_08`、`stone_tiles_02`、`granite_tile`、`wood_floor_deck`、`dark_wooden_planks`、`dark_wood`、`brick_wall_001`、`brick_wall_13`、`red_plaster_weathered`、`thatch_roof_angled`、`grey_roof_tiles`、`roof_tiles_14`、`brown_mud_leaves_01`、`brown_mud_02`、`clay_plaster`、`brick_pavement_02`、`stone_wall_04`、`grass_medium_01`（备用）。
### 2.4 Poly Haven CC0 HDRI（R2 新增；`artifacts/m4_pool/hdri/`，2k .hdr）
`kloppenheim_06_puresky_2k.hdr`（日景天空）、`qwantani_dusk_2_puresky_2k.hdr`（黄昏/蓝调），另有 `kloofendal_48d_partly_cloudy_puresky_2k.hdr` 备用。`cd_render.py` 按视图（day/dusk）切换，取代 R1 的纯色世界背景。
### 2.5 程序化结构件与自绘贴图（允许范围：道路/地面/桥面/栏杆/柱/檐廊木构/灯/灯串/灯笼/招牌底板/幕墙分格/波浪屋顶/穹顶肋/叶云/叶簇/喷泉水柱等；不充当建筑体量）
- 共享库 `cd_common.py`：PBR 材质/招牌材质/Asset 导入（含清理源文件 Empty 父节点）/clone/place/box/cylinder/sphere/plane/ring/disc/torus_xz/**foliage_cloud/canopy_tree（程序化叶云树冠）**/leaf_spray（竹叶/蕨叶簇）/lantern/string_lights/sign_box/sign_auto/post_sign/water_plane/glow_mat/roughen_asset/**led_panel**。
- 自绘 PNG（`cd_signs.py` → `artifacts/m4_pool/signs/`）：85 张中文匾额/店招/导览/霓虹（宽窄 17+、锦里 14+、熊猫 8+、草堂 6+、安澜 9+、春熙 5+、天府 5+、环球 7+）＋R2 新增 2 张 **LED 媒体幕墙图集**：`led_tianfu.png`（512×1024：红橙金渐变/竖条光栅/3 层金波/太阳神鸟环×2/川剧脸谱×2/火花）、`led_global.png`（1024×256：竖条光栅/5 道金波/太阳神鸟×4/川剧脸谱×5/火花）。均为风格化自绘纹样（非真实屏内容逐像素复刻）。
- 程序化清单（按件）：宽窄=巷道/溪沟水面/两桥/檐廊（挑檐/柱/椽/枋）/36 招牌底板/46 灯笼/15 灯串/16 叶云树冠/11 竹丛叶簇；熊猫=苔土/苔斑/木平台/高栖台/圆木/栈道/竹篱/栏杆/石碑/39 灯笼+5 灯串+uplight/蕨 26/叶云 9/竹叶簇；锦里=街面/红墙/檐廊/戏台基座/两桥?无/36+ 灯笼/12 灯串/12 叶云+8 竹丛/戏台/摊车灯；春熙=IFS 幕墙玻璃/竖梃横梃/60 亮窗/塔冠/裙楼玻璃幕墙/银梃/大堂暖带/雨棚/IFS 匾/叶云树 10/蕨 6/暖球路灯；天府=广场盘/环带/金环太阳神鸟/文化柱/喷泉/水柱/金圈/叶云树 10/花箱/长椅/红瓦展馆/名石/地铁口；草堂=苔土/溪水/石拱桥/石栏/茅草碑亭顶/红墙/月洞门/柴门灯笼/竹篱木桩/园亭灯/19 叶云树/30 竹丛叶簇/蕨 26/花盆/溪上灯串 2/灯 13+；安澜=鎏金披檐/裙顶/塔刹/金脊/瓦垄肋/水线金灯/灯笼/灯串 10/木栈道/栏杆/驳岸/水面/叶云树 9/竹丛；环球=LED 幕墙/蓝波冠 56 段/金线/穹顶 36 肋/金匾/入口雨棚/门洞/旗幡/喷泉水柱 22/金线铺地/树池/叶云树 4。
### 2.6 兼容性修复：`EXT_texture_webp`
- 症状：world-core 导入 `cd_anlan_bridge.glb` 得 `meshes=0`（`glTF` 解析直接拒绝，0.2 s）。
- 定位：`glb_check/glb_webp.py` 检查确认仅安澜含 `extensionsRequired:["EXT_texture_webp"]` —— `cast-iron-street-lamp` 的 `street_lamp_01_diff` 源为 WebP，Blender 导出写成 `EXT_texture_webp`（其他 7 件无此扩展，均正常导入）。
- 修复：`cd_optimize.py` 在把全部贴图重编码为 JPEG 后，将 `textures[].extensions.EXT_texture_webp.source` 提升为 `texture.source`，删除该扩展并同步清理 `extensionsUsed/extensionsRequired`。重导后校验：`cd_anlan_bridge.glb` ext=`[KHR_materials_emissive_strength, KHR_materials_specular]`、req=None；Blender 重开 68 mesh 节点 / 18 unique meshes / 347,549 tris 正常；R2 起该修复对所有 8 件生效。

## 3. 拼装/导出/渲染/文档工具链（`tools/blender/landmarks/`）
| 文件 | 作用 |
|---|---|
| `cd_common.py` | 共享 Blender 4.5 拼装库（见 §2.5）；`finish()` 居中 X/Y、底 z=0、记录 `shift` 到 `<slug>_build.json`（相机按 shift 对齐）；叶簇/蕨向地平面以下裁切（修复 R2 初版整件被蕨叶抬高 0.8 m 的 bug） |
| `cd_signs.py` | 生成 85 张中文店招/匾额 + 2 张 LED 图集（`make_led_assets()`）；workspace python 运行 |
| `cd_kuanzhai.py` / `cd_panda.py` / `cd_jinli.py` / `cd_chunxi.py` / `cd_tianfu.py` / `cd_dufu.py` / `cd_anlan_bridge.py` / `cd_global_center.py` | R2 拼装脚本：`blender -b --factory-startup -P tools/blender/landmarks/<slug>.py` → `artifacts/landmarks_cd/raw/<slug>_raw.glb` + `_build.json` |
| `cd_merge.py` **（R2 新增）** | world-core 导入要求：把每个 raw GLB 中数百个程序化单件按材质桶合并为 6 个 mesh（Foliage/Wood/Ground/Roof/Lights/Props），**保留共享网格实例**（扫描楼/竹丛/重复道具等真实 glTF 实例）；结果 unique mesh：宽窄 21、熊猫 19、锦里 26、春熙 17、天府 19、草堂 18、安澜 18、环球 13（R1 为 200–1200） |
| `cd_optimize.py` | 内嵌贴图重编码 JPEG ≤1024² q84 + 去重 + 重写 bufferView；**R2 增加剥离 `EXT_texture_webp`**；输出 `public/models/landmarks/chengdu/<slug>.glb` + `<slug>.stats.json` |
| `cd_render.py` **（R2 重写）** | Poly Haven HDRI 世界（day/dusk）+ 每件参考同构图 `CUSTOM` 相机（含 `CD_OFF` 来自 build.json shift）+ Cycles 1000×800 / 16–18 spp / OIDN / Filmic + 夜景 Glare；输出 front/f34/night(+closeup) |
| `cd_docs.py` / `cd_docs_r2.py` | R1 文档生成；**R2 文档生成器 `cd_docs_r2.py`**：R2 plan（含 R1 FAIL + 整改 + 实测）、R2 review（R1 FAIL 原因 → 整改清单 → R2 七维逐项 PASS）、compare（参考 vs R2 预览，自动标题字号）、manifest（round=2/status/bbox/tris/meshes/nodes/...） |

复现（每件，绝对路径）：
```powershell
$py = '<workspace python + Pillow>'; $b = 'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe'
& $py tools/blender/landmarks/cd_signs.py        # 85 招牌 + led_tianfu/led_global
foreach ($s in 'cd_kuanzhai','cd_panda','cd_jinli','cd_chunxi','cd_tianfu','cd_dufu','cd_anlan_bridge','cd_global_center') {
  & $b -b --factory-startup -P "tools/blender/landmarks/$s.py"
  & $b -b --factory-startup -P tools/blender/landmarks/cd_merge.py -- "artifacts/landmarks_cd/raw/${s}_raw.glb" "artifacts/landmarks_cd/raw/${s}_merged.glb"
  & $py tools/blender/landmarks/cd_optimize.py "artifacts/landmarks_cd/raw/${s}_merged.glb" "public/models/landmarks/chengdu/$s.glb" 1024 84
  & $b -b --factory-startup -P tools/blender/landmarks/cd_render.py -- "C:\code\driver\public\models\landmarks\chengdu\previews" $s "C:\code\driver\public\models\landmarks\chengdu\$s.glb" "front,f34,night" 16
}
& $py tools/blender/landmarks/cd_docs_r2.py all
```
> 依赖：Blender 4.5、Pillow；`artifacts/m4_pool/{mint_cd,mint_xian,tex,ph,signs,hdri}` 可由 `artifacts/m4_pool/cd_dl.py`、`cd_tex.py`、`cd_signs.py` 与 Poly Haven CC0 下载重建（artifacts 不入库）。

## 4. R2 验收与已知局限（如实登记）
- 每件 `docs/landmark_refs/chengdu/<slug>_review.md`：**第 1 轮 lead 复审 FAIL（原因）→ R2 整改内容 → 七维逐项 PASS（自检，待 lead 终裁）**；`_plan.md` 已同步 R2 实测；`_compare.png` 为参考 vs R2 预览。
- 参考图：27 张 `cd_*_ref*.jpg`（来源见 `docs/landmark_refs/chengdu/SOURCES.md`；公开网页图片仅内部造型参考，部分带水印）；熊猫基地为日间景区，无典型夜景公开图，`cd_panda_ref_night.jpg` 以竹林图替代并注明夜景为设计推演。
- 局限：① 游戏尺度复刻（环球中心主楼 170 m、总宽 ~208 m；IFS 塔 ~102 m；双子塔 241 m（含冠/尖顶））；② 熊猫/行人等为 mint.gg CC0 低模写实资产（非扫描），熊猫以做旧 tint+roughen+侧背/远观姿态弱化玩具感；③ 叶云树冠/竹叶簇/新城叶为程序化小叶片（近景可见多边形叶，非照片级植被）；④ 天府/环球 LED 幕墙为自绘风格化纹样（太阳神鸟/川剧脸谱/金波/竖条），非真实屏内容；⑤ 重型重复道具（竹丛 60×19.6k 面等）以共享网格实例导出，GLB 体积小但场景实例面数高（1.1–2.3M），world-core/Nanite 按实际布置评估；⑥ 锦里唯一网格 461k 超 400k 目标 +15%；⑦ 安澜鎏金披檐为在 CC0 廊屋上另建的程序化屋顶（已抬高避让），三层主楼为同一亭资产缩放叠置+金裙檐遮缝；⑧ 参考图/人物/建筑版权：项目暂不售卖；商业发行前复核素材与参考图许可、商标。
