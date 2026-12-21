# 街景道具模型来源 / Street Prop Model Sources（`public/models/props/`）

本目录是 M3.2「街景生活」体验升级（任务 task-26，2026-12-21）入库的 **6 个 Poly Haven CC0 实拍/扫描 PBR 道具 GLB**（共摆放 **44 件 / 78 个 StaticMeshComponent**：单人椅凳/花箱/配电箱/防撞墩 34 件 + 垃圾桶 6 件×4 部件 + 消防栓 4 件×5 部件）。全部来自 **Poly Haven**（`polyhaven.com`，**CC0 1.0 Universal**：可商用、可修改、无需署名，作者仍在此登记）。

- **原始资产**：Poly Haven 官方 API 下载 `gltf` + 2k 贴图（`artifacts/dl_ph_model.py`，缓存 `artifacts/ue/asset_research/ph/<name>/<name>.gltf` + `.bin` + `textures/*_2k.jpg`，不入 git）
- **处理（gltf → GLB）**：用 **Blender 4.5** 后台脚本 `artifacts/ue/sl_blender_prep.py -- convert`：`bpy.ops.import_scene.gltf()` → 保留原材质/贴图/节点 → `bpy.ops.export_scene.gltf(export_format='GLB', export_yup=True, export_apply=True, export_image_format='AUTO')` 把 diffuse / normal(GL) / ARM(roughness) 2K JPEG 内嵌进单文件 `public/models/props/<name>.glb`；**不改网格/UV/材质参数/贴图内容**，仅封装格式与打包贴图（原始 glTF 留存在 `artifacts/ue/asset_research/ph/` 可追溯）。转换后预览 `artifacts/ue/sl_props_prev/*.png`（Blender Cycles 实拍核对贴图保留，见 README）。
- **导入**：`unreal/scripts/import_assets.py`（`EXTRA_GLOBS` 增 `("prop", "props")`；自动发现 `props/*.glb`）→ `/Game/Shanhai/prop/<name>/`；`SHANHAI_IMPORT_ONLY=prop` 局部导入；共 6 组 / 22 StaticMesh + 27 Texture2D + 9 Material（`artifacts/ue/sl-bounds.txt` 实测）。
- **规格**：真实扫描尺寸（米→UE cm，原点/底点按各扫描件实测：多数底点在原点 z=0，防撞墩最低点低于原点 0.8 cm）；`ShanhaiCity.cpp` 的 `FCityGeo::AddProp()` 以 `RawDrop` 抬升、按 `(Cx, Cy)` 把真实 bbox 中心对到目标 `(S, lat)`，等比缩放；`-HALF_PI/+HALF_PI` 朝向路/江。`BuildCityDistrict()` 生成并记日志 `City props: spawned=44/44 (78 mesh components …)` 与逐件 `[CityProp]` 行。

## 选用清单（6 种 · 44 件）

| # | 名称 / slug（`public/models/props/<name>.glb`） | Poly Haven 作者 | 来源页 | 许可 | 入库日期 | 文件大小 (B) | 实测尺寸 长×深×高 (cm) | 游戏缩放 | 摆放件数 | 处理 | 游戏内用途 / 落位 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | **Painted Wooden Bench** / `painted_wooden_bench.glb` | Kirill Sannikov | https://polyhaven.com/a/painted_wooden_bench | CC0 1.0 | 2026-12-21 | 7,993,796 | 116.5 × 49.7 × 88.9 | ×1.05 | 20 | glTF(2k) → GLB（Blender 内嵌贴图） | 实木彩漆长椅（做旧深红），座面≈0.47 m、靠背朝局部 -Y / 座面朝 +Y。中心大道两侧路缘 9 张（右 204/336/478/660/742，左 126/300/470/620，面向马路）+ 市民广场喷泉四周 4 张（226.6/236.4 × lat 14.55/24.75，面向喷泉）+ 滨江步道 7 张（S=600/654/708/762/816/870/924，lat -15.0，面向江面）；替换原 13 张程序化木长椅 |
| 2 | **Metal Trash Can** / `metal_trash_can.glb` | GurJas Studios | https://polyhaven.com/a/metal_trash_can | CC0 1.0 | 2026-12-21 | 17,480,348 | 184.7 × 55.6 × 90.6（整组两只）；单只 61.3 × 55.2 × 90.6 | ×0.92 | 6 | glTF(2k) → GLB（Blender 内嵌贴图） | 镀锌铁皮垃圾桶（含盖+把手+侧挂盖），仅生成正常款（跳过 rust 锈蚀款部件；单只中心 x=43.6 cm）。公交站台旁 S=303.6、长椅旁 S=205.55、广场 kiosk 旁 242.4、广场入口 220.7、江边步道 S=575.6、中心仓 apron S=18.3（lat 约 ±11.3–13.0）；替换原挂在新长椅旁的程序化蓝铁皮桶 |
| 3 | **Fire Hydrant** / `fire_hydrant.glb` | Gonçalo Felício | https://polyhaven.com/a/fire_hydrant | CC0 1.0 | 2026-12-21 | 14,703,780 | 87.5 × 31.8 × 79.9（整组红+旧两只）；单只 27.5 × 31.8 × 79.9 | ×1.00 | 4 | glTF(2k) → GLB（Blender 内嵌贴图） | 红色地上消防栓（仅生成正常款，跳过 aged 旧漆款；单只中心 x=-30.45 cm）。路缘人行道边：老街道 S=115.5（lat 9.28）、广场入口 S=234.0 / lat 9.30、月台前 S=866.0 / lat 9.26、滨江步道 S=593.0 / lat -9.40；均面向马路、离路缘 0.1 m 以上 |
| 4 | **Concrete Road Barrier** / `concrete_road_barrier.glb` | Amal Kumar | https://polyhaven.com/a/concrete_road_barrier | CC0 1.0 | 2026-12-21 | 10,970,196 | 154.5 × 63.9 × 83.1 | ×1.00 | 3 | glTF(2k) → GLB（Blender 内嵌贴图） | 混凝土防撞墩（泽西墩），长轴局部 X、正面局部 +Y，底点低于原点 0.8 cm。中心仓 apron 养护区 2 件（S=27.4 / lat 10.30，S=28.0 / lat 11.82；错位成一道围挡，留出 0.8 m 通道；施工工人在其内侧 S=29.6）+ 城配月台西角 1 件（S=869.3 / lat 10.35）；均不占车道/不挡月台 |
| 5 | **Planter Box 01** / `planter_box_01.glb` | James Ray Cock | https://polyhaven.com/a/planter_box_01 | CC0 1.0 | 2026-12-21 | 7,989,496 | 91.3 × 41.4 × 42.5 | ×1.00 | 7 | glTF(2k) → GLB（Blender 内嵌贴图） | 做旧木花箱（扫描件本体为空箱，游戏内叠加程序化低矮绿篱团 C_Hedge 形成「店前花箱」）。老街道店前 3 个（184.4/186.6/188.8，lat 12.62，替换原 4 个程序化花箱）；山海中心大厦门前 2 个（262.8/271.2，lat 13.05，入口两侧）；滨江生鲜橱窗前 2 个（906.0/908.2，lat 13.02） |
| 6 | **Utility Box 02** / `utility_box_02.glb` | James Ray Cock | https://polyhaven.com/a/utility_box_02 | CC0 1.0 | 2026-12-21 | 7,096,668 | 92.0 × 43.2 × 112.0 | ×1.00 | 4 | glTF(2k) → GLB（Blender 内嵌贴图） | 绿色路边配电箱（单 mesh），靠墙/巷口摆放。老街道右侧 S=147.8 / lat 13.10、路口前右侧 S=412.5 / lat 13.08、生鲜店西巷口 S=850.9 / lat 13.12、老街道左侧 S=96.2 / lat -13.08；均贴建筑一侧、留出 ≥2.4 m 人行通道 |

- **合计**：6 种、44 件、**66,234,284 B（63.2 MiB）**入库；摆放 44 件 = 78 个 StaticMeshComponent（长椅 20 + 花箱 7 + 防撞墩 3 + 配电箱 4 = 34 个单件；垃圾桶 6 件 × 4 部件 = 24；消防栓 4 件 × 5 部件 = 20）。
- **多部件扫描件的取舍**：`fire_hydrant.gltf` 含红/旧漆两只消防栓（各 5 部件），`metal_trash_can.gltf` 含镀锌/锈蚀两只垃圾桶（各 4 部件）；在 UE 内用 `AddGroupTo(..., SkipParts)` 只生成正常款（`Skip="aged"` / `"rust"`），按单只实测中心（消防栓 x=-30.45 cm；垃圾桶 x=+43.6 cm）对中落位；原 glTF/GLB 仍完整保留两只（便于后续做旧款摆件）。
- **替换的原程序化家具**：旧 `BuildFurniture` 的 9 张木长椅（及挂在其旁的 5 个蓝铁皮桶）+ 4 个店前花箱、`BuildRiverside` 的江边长椅（每 54 m）已从源码移除，改为上述真实扫描件（同槽位 1:1 替换长椅/花箱；垃圾桶改为独立落位）；路灯/标牌/护栏/树/候车亭/喷泉/花坛/kiosk/月台/游船/楼体/车辆/UI 未动。
- **性能**：2K 贴图 27 张（其中 `metal_trash_can_rust_*` 3 张为导入时的重复副本，锈蚀材质本轮未用于场景）、静态网格低面数扫描件；每件均 `bCastShadow=true`、无碰撞/无交互、无 LOD；实测 bench 见 README「性能基准」与 `artifacts/ue/sl-bench.csv`。
- **其它已下载未选用的 Poly Haven 候选（未入库）**：`exterior_aircon_unit`（多材质/带透明贴图 25 MB，新楼已有空调位本轮未用）、`street_lamp_01`（保留现有 83 盏路灯/点光体系）、`modular_factory_facade` / `modular_urban_apartments_facade`（大套件，未用）。

