# 山海之间 · 成都地标（public/models/landmarks/chengdu/）素材来源与拼装说明

> 任务：M4 多城市 · `landmark-chengdu`。成都 8 个真实地标（`cd_kuanzhai` 宽窄巷子、`cd_panda` 熊猫基地为 hero；`cd_anlan_bridge` 安顺廊桥/九眼桥、`cd_jinli` 锦里/武侯祠、`cd_chunxi` 春熙路/太古里、`cd_tianfu` 天府广场/双子塔、`cd_dufu` 杜甫草堂/浣花溪、`cd_global_center` 环球中心）。
> 原则：**能用扫描件 / CC0 真实资产拼装就用拼装**；无整件代码盒楼。所有贴图 ≤1024²（内嵌 JPEG，`cd_optimize.py` 降采样并去重）；米制、底 z=0、X/Y 按整体 bbox 居中、正面 +Y。SOP 流程（参考图 → 选材 → plan → 拼装 → review → compare）见 `docs/LANDMARK_SOP.md`；参考图与来源见 `docs/landmark_refs/chengdu/SOURCES.md`，各件规划/验收/对比图同目录 `cd_*_plan.md`、`cd_*_review.md`、`cd_*_compare.png`。

## 1. 成品清单（`manifest.json` 为准）

| 文件 | 地标 | bbox W×D×H (m) | 唯一网格三角 / 实例三角 | GLB | 贴图 | 说明 |
|---|---|---|---|---|---|---|
| `cd_kuanzhai.glb` | 宽窄巷子（hero） | 140.0 × 58.0 × 9.0 | 371,521 / 1,150,186 | 26.7 MB | 96 张 | 扫描 S1/S2 灰泥瓦顶楼 ×5（Decimate 0.065/0.07）+ C1 扫描茶棚 + mint 川西院落/绿瓦茶馆/牌坊/茶座/摊车 + 青石板 PBR + 20 张店招 + 红灯笼/灯串 |
| `cd_panda.glb` | 成都大熊猫繁育研究基地（hero） | 116.0 × 82.0 × 12.3 | 383,956 / 1,800,590 | 24.9 MB | 83 张 | CC0 大熊猫 ×5 + 幼崽 + 小熊猫、30 丛竹林（含程序化叶簇）、木栈道/栖架/围栏、扫描 B2 木棚（游客中心）、牌坊门头、石碑/导览牌 |
| `cd_anlan_bridge.glb` | 安顺廊桥 / 九眼桥 | 148.0 × 111.3 × 40.6 | 342,199 / 1,042,404 | 20.5 MB | 70 张 | CC0 石拱桥（拉长到 96 m）跨锦江 + 3 段木廊屋 + 中央重檐亭 + 桥头牌坊 + 右岸九眼桥酒吧街木栈道 + 程序化水面/灯带/红柱/远岸塔楼 |
| `cd_jinli.glb` | 锦里 / 武侯祠 | 117.7 × 60.0 × 19.5 | 416,326 / 1,169,958 | 27.6 MB | 85 张 | 扫描 S1/S2 铺面 ×5 + 「锦里」牌坊 + 绿瓦重檐武侯祠门楼 + 红墙/月洞门/花径 + 黄瓦后殿 + 19.5 m 塔 + 古戏台 + 小吃摊/灯串/匾额 |
| `cd_chunxi.glb` | 春熙路 / 太古里 | 142.0 × 113.7 × 96.6 | 318,618 / 903,802 | 19.7 MB | 62 张 | IFS 玻璃塔（96 m）+ 16.5 m 爬墙大熊猫（giant-panda 放大倾斜贴墙）+ 弧形商场裙楼 + L 形裸眼 3D 屏 + 太古里川西低层/牌坊 + 春熙路霓虹门架 + 次高层 |
| `cd_tianfu.glb` | 天府广场 / 双子塔 | 151.4 × 160.2 × 220.0 | 171,012 / 829,810 | 12.3 MB | 39 张 | 圆形广场 + 程序化太阳神鸟金环雕塑/音乐喷泉/文化柱 + glass-skyscraper-tower ×2（220 m、LED 立面条）+ 苏式科技馆/艺术宫 + 地铁口 + 名石 |
| `cd_dufu.glb` | 杜甫草堂 / 浣花溪 | 104.0 × 74.0 × 11.9 | 274,414 / 1,230,430 | 19.8 MB | 72 张 | CC0 茅草屋 ×3（bamboo-hut/japanese-tea-house）+ 茅草碑亭「少陵草堂」+ 石拱桥/木桥跨浣花溪 + 红墙「花径」月洞门 + 柴门 + 竹林/垂柳/黑松 + 园亭/茶座 |
| `cd_global_center.glb` | 新世纪环球中心 | 400.0 × 255.7 × 110.1 | 211,242 / 716,848 | 13.9 MB | 50 张 | modern-shopping-mall 放大为 360×120×88 m 主楼 + 两翼商场 + 程序化蓝灰幕墙分格/正弦波浪屋顶/56×36×23 m 肋条发光穹顶 + 62 m 金字牌「环球中心 GLOBAL CENTER」+ 喷泉广场/雨棚/棕榈/路灯 |

- 全部 GLB 单件 ≤ 28 MB（限 80 MB）、贴图全部 ≤ 1024²；唯一网格三角面 171k–416k（Jinli 416k 略高于 400k 目标 4%，已记录待后续减面；其余 ≤ 384k）。实例三角为共享网格被重复摆放后的场景渲染量（竹林/围栏/灯笼/铺面实例），不是 GLB 体积。
- 预览：`previews/<slug>_{front,f34,night}.png`（1000×800，Blender 4.5 Cycles 18–20 spp，OIDN 降噪，Filmic）＋ `_closeup.png`（宽窄/熊猫/锦里/草堂 近景，用于对比图）。

## 2. 素材来源与许可

### 2.1 Megascans 扫描件（Fab Free · Fab Standard License，原始 GLB 不入库，`artifacts/fab/`；已拼装件入库 `public/models/scanned/`）
| 使用件 | 源件（`artifacts/fab/`） | 在成都地标中的用途 |
|---|---|---|
| `S1_OldPlasterHouse.glb` / `S2_OldShopfront.glb` | Modular Building Wall Kit + Old Wooden Window + Old Wooden Door + Modular Shrine Roof Bottom（详见 `public/models/scanned/SOURCES.md` §2、`docs/FAB_SCANS.md`） | 宽窄巷子、锦里：沿街灰泥/旧木窗/瓦顶临街楼。原始 56–65 万面/栋 → 脚本内 Decimate 0.065–0.07 保留轮廓与 UV，实例共享；1024² JPEG 贴图沿用 scanned 成品 |
| `C1_MountainTeaShed.glb` | 同上木墙 kit / 屋顶 / 石基 | 宽窄巷子：茶馆木棚（Decimate 0.13，target_w 7.6 m） |
| `B2_FishingShed.glb` | 同上雕刻木墙 + 屋顶 + 石基 | 熊猫基地：游客中心（Decimate 0.14，target_w 11.0 m） |

### 2.2 mint.gg CC0 1.0 模型（免费 CC0；下载到 `artifacts/m4_pool/mint_cd/`，原始不入库）
| 模型 slug | 用途（地标） |
|---|---|
| `giant-panda`、`giant-panda-cub`、`red-panda` | 熊猫基地（6 只熊猫：木平台进食成体+幼崽、围栏前、草地、高栖台、竹丛、小熊猫）；春熙路 IFS 爬墙大熊猫（放大 16.5 m，倾斜贴附塔楼） |
| `bamboo-grove-cluster`、`green-bamboo-stalks`、`bamboo-fence-panel`、`bamboo-hut`、`drooping-willow-tree` | 熊猫基地/杜甫草堂/锦里/宽窄巷子/安澜廊桥：竹林（tint 深绿 + 程序化叶片簇）、竹篱、茅草屋、垂柳 |
| `chinese-paifang-archway` | 宽窄巷子牌坊、熊猫基地入口、安顺廊桥桥头 ×2、锦里入口、太古里牌坊 |
| `chinese-courtyard-house`、`chinese-restaurant`、`chinese-buddhist-temple`、`chinese-pagoda`、`chinese-palace-hall`、`chinese-temple-pavilion`、`chinese-garden-pavilion`、`ancient-chinese-house`、`japanese-tea-house` | 宽窄巷子/锦里/杜甫草堂/春熙路/安澜廊桥：川西院落、绿瓦茶馆/武侯祠门楼、祠庙、塔、黄瓦殿、重檐亭/楼阁、园亭、老成都生活馆、茅草厢房 |
| `stone-arch-bridge`、`wooden-garden-bridge`、`covered-wooden-bridge` | 安顺廊桥（石拱桥身拉长、廊屋、桥头）、杜甫草堂（溪上石拱桥与木桥） |
| `chinese-tea-table`、`chinese-wooden-stool`、`chinese-wooden-armchair`、`patio-umbrella`、`wooden-park-bench`、`wooden-market-stall`、`street-food-cart`、`potted-chinese-evergreen`、`concrete-street-planter`、`topiary-ball-tree-planter`、`hanging-basket-planter`、`stone-garden-bench`、`stone-pagoda-lantern`、`stone-lion-garden-statue`、`potted-chinese-evergreen`、`modern-led-street-light`、`cast-iron-street-lamp` | 各件：茶馆桌/凳/椅、遮阳伞、长椅、小吃摊/摊车、花箱/盆栽、石灯、石狮、路灯、串灯支点等 |
| `glass-skyscraper-tower`、`modern-office-skyscraper`、`futuristic-skyscraper`、`glass-office-building`、`modern-office-building`、`mid-rise-office-building`、`hong-kong-apartment-tower`、`modern-shopping-mall`、`shopping-mall-building` | 春熙路 IFS 塔楼/背景塔楼、天府广场双子塔与背景楼、环球中心主楼/两翼、安澜廊桥远岸塔楼（来自 mint.gg 与 `public/models/city_assets/`，同源 CC0） |
| `japanese-black-pine-tree`、`pine-tree` | 杜甫草堂、宽窄/锦里/安澜廊桥点缀 |

slug 与许可：https://mint.gg/free-3d-models/<slug> （CC0 1.0 Universal；页面 2026-12-21/22 抓取）。本地已入库同款：`public/models/city_assets/`（24 件写实楼，来源见其 `SOURCES.md`）。

### 2.3 Poly Haven CC0 1.0 PBR 贴图（`artifacts/m4_pool/tex/`，1k diff/nor/rough；CC0）
| 资产 | 用途 |
|---|---|
| `cobblestone_floor_08` | 宽窄/锦里/草堂 青石板与鹅卵石巷面、路灯基座石、环球中心外圈深色铺地、天府广场外环 |
| `stone_tiles_02` | 巷面石板、驳岸/桥头石、广场花岗岩、石碑/碑亭、环球中心广场、名石 |
| `wood_floor_deck` | 木栈道/木平台/廊内地面/桥面（熊猫基地、安澜廊桥、宽窄茶棚、春熙） |
| `dark_wooden_planks` | 木栏杆/木柱/栈道收边/竹篱压条/棕榈树干 |
| `brick_wall_001` | 宽窄巷子 照壁/砖文化墙 灰砖 |
| `red_plaster_weathered` | 锦里/杜甫草堂 红墙（施加暖红 tint） |
| `thatch_roof_angled` | 杜甫草堂 碑亭/柴门茅草顶（mint 茅屋覆盖）
| `brown_mud_leaves_01` | 熊猫基地 活动场泥地（`forest_ground`/`grass_medium_01` 亦已下载；后者未采用，改用素色草坪材质避免噪点） |
| `grey_roof_tiles` | 红墙/照壁瓦顶压边、宽窄/锦里墙帽、天府广场 苏式展馆红瓦顶（tint 红） |

### 2.4 程序化结构（允许范围：道路/地面/桥面/栏杆/柱/灯带/灯串/灯笼/招牌/石碑/幕墙分格/波浪屋顶/穹顶肋条等；均带真实 PBR 贴图或自发光图集，不充当建筑体量）
- **地面/巷道/驳岸/水池/台阶/栏杆/木栈道/桥面/照壁/红墙/碑亭/柴门门檐/竹篱桩/文化柱/喷泉/太阳神鸟雕塑/地铁口/雨棚/字体牌底板**：`cd_common.py` 的 `add_mesh/box/plane/cylinder/sphere/water_plane/pool_water` 等，以 Poly Haven PBR 或简单金属/玻璃/自发光材质。
- **红灯笼、灯串灯泡、墙脚洗墙灯带、檐下暖光条、喷泉水柱**：程序化低面网格 + 自发光材质（`lantern/string_lights/glow_mat`），夜景主要光源；另在宽窄/锦里/熊猫/草堂少量摆放 mint `red-paper-lantern` 资产。
- **招牌/匾额/霓虹字牌**：`tools/blender/landmarks/cd_signs.py`（PIL，用系统楷体/黑体/雅黑绘制；85 张：红木/黑漆/石质匾额、红底白字导览牌、霓虹店招）→ 嵌入 GLB 作为自发光贴图；匾额边框/立柱为程序化。
- **环球中心玻璃幕墙分格/波浪屋顶**：mint 商场模型放大 + 程序化银色竖梃/横带（PBR 金属）与正弦波浪女儿墙、金色 LED 檐线；**穹顶**：程序化半椭球玻璃 + 发光经向肋条。**天府广场太阳神鸟/文化柱/喷泉**：程序化金属雕塑与自发光构件 + 大理石/花岗岩 PBR。**春熙路 L 形裸眼 3D 大屏**：程序化屏体 + `cx_3d`/`cx_china` 自发光图集；**IFS 爬墙熊猫**为 mint CC0 熊猫放大倾斜贴墙。
- **未做**：未使用任何纯代码盒楼、纯色块体充当建筑/地标；未改 UE 源码、未跑 UE/构建。

## 3. 拼装脚本与复现（`tools/blender/landmarks/`）
| 文件 | 作用 |
|---|---|
| `cd_common.py` | 公用：PBR 材质（`tex_mat`）、招牌/贴图材质（`sign_mat`）、Asset 导入/归一化（底心原点/米制/可选 Decimate）、`clone/place_center/place_front`、程序化网格/灯笼/灯串/水面/叶片、`finish` 导出 raw GLB + build 统计 |
| `cd_signs.py` | 生成 85 张中文店招/匾额/霓虹 PNG → `artifacts/m4_pool/signs/`（PIL，workspace python） |
| `cd_kuanzhai.py` / `cd_panda.py` / `cd_anlan_bridge.py` / `cd_jinli.py` / `cd_chunxi.py` / `cd_tianfu.py` / `cd_dufu.py` / `cd_global_center.py` | 8 件拼装脚本（Blender 4.5）：`blender -b --factory-startup -P tools/blender/landmarks/cd_<slug>.py` → `artifacts/landmarks_cd/raw/<slug>_raw.glb` + `_build.json` |
| `cd_optimize.py` | 内嵌贴图重编码为 JPEG（≤1024²，q84）并按内容哈希去重、重写 bufferView → `public/models/landmarks/chengdu/<slug>.glb` + `<slug>.stats.json`（workspace python + Pillow） |
| `cd_render.py` | Cycles 预览：front / f34 / night / closeup，1000×800，18–20 spp + OIDN + 夜景 Fog Glow 合成；按 slug 覆盖机位 |
| `cd_docs.py` | 从脚本内 DATA + 实测 stats 生成 8 份 `_plan.md`、`_review.md`、`_compare.png`（Pillow，左参考右预览，标题自适配）与 `manifest.json` |

复现顺序（每件）：
```powershell
$py = '<workspace python with Pillow>'
& $py tools/blender/landmarks/cd_signs.py
$b = 'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe'
foreach ($s in 'cd_kuanzhai','cd_panda','cd_anlan_bridge','cd_jinli','cd_chunxi','cd_tianfu','cd_dufu','cd_global_center') {
  & $b -b --factory-startup -P "tools/blender/landmarks/$s.py"
  & $py tools/blender/landmarks/cd_optimize.py "artifacts/landmarks_cd/raw/${s}_raw.glb" "public/models/landmarks/chengdu/$s.glb" 1024 84
  & $b -b --factory-startup -P tools/blender/landmarks/cd_render.py -- "C:\code\driver\public\models\landmarks\chengdu\previews" $s "C:\code\driver\public\models\landmarks\chengdu\$s.glb" "front,f34,night" 18
}
& $py tools/blender/landmarks/cd_docs.py all
```
> 依赖：Blender 4.5（内置 glTF 导入/导出）、Pillow（workspace python）、`artifacts/m4_pool/{mint_cd,tex,signs}`（由 `artifacts/m4_pool/cd_dl.py`、`cd_tex.py`、`cd_signs.py` 重新生成；artifacts 不入库）。

## 4. 参考图与验收
- 参考图 27 张 → `docs/landmark_refs/chengdu/<slug>_ref*.jpg`（来源/作者/许可逐张登记于 `docs/landmark_refs/chengdu/SOURCES.md`；本机 Wikimedia 不可达，改用 Tavily 图片搜索 + 可达公开 CDN，Alamy/Dreamstime 水印图仅内部参考）。
- 每件：`<slug>_plan.md`（真实 vs 复刻尺寸、≥5 识别特征、部件→素材映射、程序化声明、夜景、风险）→ 拼装 → `<slug>_review.md`（7 维逐项 PASS + 实测 bbox/面数/体积）→ `<slug>_compare.png`（左参考 / 右复刻，1900×940，标题含来源/口径）。
- 局限与说明（诚实记录）：① 本批为 **游戏尺度复刻** 而非测绘级：现代巨构按可玩性收比（环球中心进深 400→256 m；IFS 塔 200+→96 m；双子塔保留 220 m）；川西街区以 100–140 m 巷段概括 70 余院落。② mint.gg 资产为 CC0 写实低模（每件 ~19.5k 面、1024 PBR），与 Megascans 扫描楼并置时风格略偏干净；通过比例、扫描件/真 PBR 地面、灯光与配景补足。③ 熊猫基地为日间自然景区，无典型夜景参考，夜景为“竹林暮色 + 暖灯栈道”设计推演；熊猫成体放大到 1.8–2.15 m 便于地标视角识别。④ 宽窄巷子参考含部分老街/水巷实拍，复刻以青瓦灰砖院落+茶座+小吃店招为主，未复刻水系（井巷子砖文化墙以照壁/砖墙示意）。⑤ 锦里唯一网格面数 416k（+4% 目标）待后续减面；实例面数不计入 GLB 体积。⑥ 参考图来源为公开网页图（部分带水印），仅作造型参考；项目暂不售卖，商业发行前需复核图像与建筑版权。
