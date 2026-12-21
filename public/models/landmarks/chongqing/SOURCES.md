# 重庆地标 · 拼装来源与许可（public/models/landmarks/chongqing/SOURCES.md）

> 《山海之间》M4 多城市 · 重庆 6 地标（landmark-chongqing）。全部为 **米制、底 z=0、X/Y 居中、主立面朝 Blender -Y（导出 glTF +Z = UE local +Y）**。
> 真实城市名 + 真实地标；项目暂不售卖、仅作原型，商业发行前复核素材/建筑/图像版权与商标。
> 参考图来源与许可见 [`docs/landmark_refs/chongqing/SOURCES.md`](../../../../docs/landmark_refs/chongqing/SOURCES.md)；每件的拼装规划 `_plan.md`、验收 `_review.md`、对比图 `_compare.png` 同目录。

## 许可总表
| 素材 | 来源 | 许可 | 用途 |
|---|---|---|---|
| Megascans 扫描件 S1_OldPlasterHouse / S2_OldShopfront / S3_NarrowTownhouse | `artifacts/fab/`（Quixel Megascans 免费）→ `public/models/scanned/` | Fab Standard License（免费） | 洪崖洞前/中段主体楼（减面） |
| Megascans 扫描 P_Boat（木船）、P_DecoLantern（灯笼） | `public/models/scanned/` | Fab Standard License | 来福士江面游船 / 灯笼 |
| mint.gg 写实楼（chinese-restaurant、asian-shophouse-row、japanese-wooden-house、kyoto-machiya-townhouse、brick-apartment-building、modern-apartment-building、glass-office-building、modern-office-building、modern-office-skyscraper、glass-skyscraper-tower、hong-kong-apartment-tower） | https://mint.gg/free-3d-models/<slug> → `public/models/city_assets/` | **CC0 1.0** | 洪崖洞、来福士、解放碑、李子坝建筑主体 |
| mint.gg CC0 新下载（本轮）：`modern-shopping-mall`、`granite-cliff-rock`、`limestone-boulder`、`red-cable-car-gondola`、`monorail-train`、`park-bench`、`concrete-cube-planter`、`red-paper-lantern` | https://mint.gg/free-3d-models/<slug> → `artifacts/m4_pool/mint/`（原始不入库） | **CC0 1.0** | 来福士裙楼、洪崖洞崖壁、索道缆车、李子坝车头、广场道具 |
| shopping-mall-building（mint.gg） | `artifacts/ue/asset_research/bld/` | CC0 1.0 | 来福士裙楼 / 解放碑商场 |
| 项目植被 kit camphor / ginkgo / maple | `public/models/vegetation/` | 项目 CC0 贴图自建 | 行道树/绿化 |
| 项目车辆 yellow-taxi-sedan、white-crossover-suv、blue-city-bus、white-delivery-van 等 | `public/models/vehicles/` | 既有 CC0 资产 | 立交/桥面点景车流 |
| PBR 贴图 concrete / asphalt / stone / rooftile / wood | `tools/blender/logistics/textures_kit/`、`tools/blender/bridges/textures_kit/` | CC0（ambientCG / 项目 kit） | 桥/道路/堡坎/屋面/木构 |
| 程序化图集（幕墙 glass_base/glass_emit、clock_face、jfb_inscription、sign_*、billboard_*、mural_liziba、road_*） | `tools/blender/landmarks/cq_textures.py` → `tools/blender/landmarks/cq_tex/` | 项目自制 | 玻璃幕墙表皮、钟面/题字、招牌/霓虹/指路牌、车道标线、涂鸦 |

## 逐件拼装说明与程序化部分声明

### 1. 洪崖洞（吊脚楼夜景建筑群）（`cq_hongyadong.glb`）
- 素材：
  - Megascans 扫描 S1_OldPlasterHouse / S2_OldShopfront / S3_NarrowTownhouse（Fab Standard License，来自 artifacts/fab/ 扫描件拼装）
  - mint.gg CC0: chinese-restaurant, asian-shophouse-row, japanese-wooden-house, kyoto-machiya-townhouse（public/models/city_assets/）
  - mint.gg CC0: granite-cliff-rock（artifacts/m4_pool/mint/）
  - 项目 CC0 植被 camphor / ginkgo（public/models/vegetation/）
  - 程序化：翘角瓦顶/金脊金顶（rooftile+wood PBR）、暖窗、红灯笼串、檐下灯带、木吊脚廊/栏杆、条石堡坎、滨江路、招牌图集（Pillow）
- 程序化部分：仅结构/表皮/图集层（见上）；建筑主体来自扫描件或 mint.gg CC0 模型（或来福士玻璃幕墙体量 + 真实幕墙 PBR）。
- 预览：`previews/cq_hongyadong_front.png`、`_f34.png`、`_night.png`；验收：`docs/landmark_refs/chongqing/cq_hongyadong_review.md`；对比：`cq_hongyadong_compare.png`。

### 2. 来福士 / 朝天门（帆形玻璃塔群 + 水晶连廊）（`cq_raffles.glb`）
- 素材：
  - 程序化帆形/透镜平面玻璃塔 ×4 + 副塔 ×2（Loft 体量）+ 自生成幕墙 PBR glass_base.jpg / 夜間自发光 glass_emit.jpg（1024²，cq_textures.py）
  - 程序化水晶连廊（玻璃胶囊体 + 白色肋框 + 暖色内透）
  - mint.gg CC0: modern-shopping-mall（artifacts/m4_pool/mint/）、shopping-mall-building（artifacts/ue/asset_research/bld/）、modern-office-skyscraper、glass-skyscraper-tower
  - Megascans 扫描 P_Boat（public/models/scanned/）作江面游船
  - 项目 CC0 植被 camphor / ginkgo、mint park-bench；程序化广场/栏杆/灯杆/码头/招牌
- 程序化部分：仅结构/表皮/图集层（见上）；建筑主体来自扫描件或 mint.gg CC0 模型（或来福士玻璃幕墙体量 + 真实幕墙 PBR）。
- 预览：`previews/cq_raffles_front.png`、`_f34.png`、`_night.png`；验收：`docs/landmark_refs/chongqing/cq_raffles_review.md`；对比：`cq_raffles_compare.png`。

### 3. 解放碑 / 观音桥商圈（人民解放纪念碑 + 步行广场）（`cq_jiefangbei.glb`）
- 素材：
  - 程序化八角石质纪念碑（三段碑座 + 收分碑身 + 钟楼段 + 顶冠）+ stone_ashlar / stone_block_warm PBR
  - 自生成 clock_face.png（512² 罗马数字钟面）、jfb_inscription.png（竖排金色「人民解放纪念碑」）
  - mint.gg CC0: glass-office-building、modern-office-building、modern-office-skyscraper、hong-kong-apartment-tower、shopping-mall-building
  - mint.gg CC0: concrete-cube-planter、park-bench；项目 CC0 植被 camphor / ginkgo
  - 程序化广场铺装/花坛/球形灯柱/霓虹 LED 大屏/招牌（billboard_jfb_1/2/3.png、sign_jiefangbei.png）
- 程序化部分：仅结构/表皮/图集层（见上）；建筑主体来自扫描件或 mint.gg CC0 模型（或来福士玻璃幕墙体量 + 真实幕墙 PBR）。
- 预览：`previews/cq_jiefangbei_front.png`、`_f34.png`、`_night.png`；验收：`docs/landmark_refs/chongqing/cq_jiefangbei_review.md`；对比：`cq_jiefangbei_compare.png`。

### 4. 李子坝轻轨穿楼（单轨穿楼 + 观景平台）（`cq_liziba.glb`）
- 素材：
  - mint.gg CC0: brick-apartment-building ×2（下段 1–4 层）、modern-apartment-building ×2（上段）
  - mint.gg CC0: monorail-train（车头 ×2）
  - 程序化：轨道梁（混凝土扫掠箱梁）、T 形墩、站体玻璃/金属框架、4 节单轨车身（白漆+绿腰线+深色车窗内透+转向架）、观景平台/栏杆、彩绘堡坎、站牌（sign_liziba*.png）、mural_liziba.jpg
  - 项目 CC0 植被 camphor / ginkgo；mint park-bench（可选）
- 程序化部分：仅结构/表皮/图集层（见上）；建筑主体来自扫描件或 mint.gg CC0 模型（或来福士玻璃幕墙体量 + 真实幕墙 PBR）。
- 预览：`previews/cq_liziba_front.png`、`_f34.png`、`_night.png`；验收：`docs/landmark_refs/chongqing/cq_liziba_review.md`；对比：`cq_liziba_compare.png`。

### 5. 长江索道 / 东水门大桥（斜拉桥段 + 索道缆车）（`cq_cablecar_bridge.glb`）
- 素材：
  - 程序化：白色 A 形桥塔 ×2（56 m）、扇形斜拉索（每塔 2×8 根）、红橙色钢桁梁（180 m 双层）、桥面 4 车道（road_hwy.jpg + concrete PBR）、护栏/人行道、桥墩/承台、索道钢格构塔架 ×2、承重索/牵引索
  - mint.gg CC0: red-cable-car-gondola ×2（artifacts/m4_pool/mint/）
  - 程序化路灯/灯带/红色航空障碍灯；江面仅预览
- 程序化部分：仅结构/表皮/图集层（见上）；建筑主体来自扫描件或 mint.gg CC0 模型（或来福士玻璃幕墙体量 + 真实幕墙 PBR）。
- 预览：`previews/cq_cablecar_bridge_front.png`、`_f34.png`、`_night.png`；验收：`docs/landmark_refs/chongqing/cq_cablecar_bridge_review.md`；对比：`cq_cablecar_bridge_compare.png`。

### 6. 盘龙 / 黄桷湾立交（8D 多层立交模块）（`cq_panlong_interchange.glb`）
- 素材：
  - 程序化：6 条高架匝道 + 2 条地面主干道（Catmull-Rom 样条扫掠箱梁，road_hwy/road_two/road_one/road_arterial 车道贴图 + concrete PBR）、桥墩/盖梁、混凝土护栏、金属栏杆、路灯、指路牌门架
  - 自生成 sign_hjw_1/2/3.png（绿底白字中英文 + 箭头，Pillow）
  - 项目 CC0 植被 camphor / ginkgo / maple；公共车辆 yellow-taxi-sedan、white-crossover-suv、blue-city-bus、white-delivery-van 等点景
  - 程序化草地/土坡/地埋灯；江面仅预览
- 程序化部分：仅结构/表皮/图集层（见上）；建筑主体来自扫描件或 mint.gg CC0 模型（或来福士玻璃幕墙体量 + 真实幕墙 PBR）。
- 预览：`previews/cq_panlong_interchange_front.png`、`_f34.png`、`_night.png`；验收：`docs/landmark_refs/chongqing/cq_panlong_interchange_review.md`；对比：`cq_panlong_interchange_compare.png`。


## 公共脚本（可重跑）
- 贴图：`python tools/blender/landmarks/cq_textures.py`（DSH 自带 Python + Pillow；输出 `tools/blender/landmarks/cq_tex/`）
- 拼装：`blender -b --factory-startup -P tools/blender/landmarks/cq_<slug>.py`（`cq_kit.py` 公共库；每个脚本可独立重建对应 GLB）
- 预览：`blender -b --factory-startup -P tools/blender/landmarks/cq_render.py -- <slug> front f34`（日景）/ `... -- <slug> night`（夜景；`cq_render.py` 内含水/地面/天空/远景剪影/暖光，仅预览场景，不写入 GLB）
- 文档/对比图/bloom/manifest：`python tools/blender/landmarks/cq_docs.py`
- 原始下载：`artifacts/dl_m4_cq.py`（mint.gg 候选 → `artifacts/m4_pool/mint/`，原始不入库）；参考图下载记录见 `docs/landmark_refs/chongqing/SOURCES.md`。
- 朝向：Blender 正面 -Y → glTF +Z → UE local +Y（与 `public/models/scanned`、`city_assets` 约定一致）；要求中的「正面 +Y」即 UE 坐标。
