# 车辆模型来源 / Vehicle Model Sources（`public/models/vehicles/`）

本目录是 M3.2「体验升级 · 真实车辆」引入的 **21 个 CC0 写实 PBR 车辆 GLB**，全部来自 **mint.gg**（免费 3D 模型库，模型页标注 **CC0 1.0**：可商用、可修改、无需署名）。
这些模型是**未修改的原始下载文件**（仅重命名为 `<slug>.glb` 并导入 UE：`/Game/Shanhai/veh/<slug>/`；未改网格/贴图/材质）。
游戏内不再有代码绘制的方盒车：高速 12 辆 + 山路/海岸/城市各 8 辆 AI 车流、山海城 39 辆路边平行停车 + 1 辆站台公交 + 1 辆月台冷藏配送车，全部由这 21 个模型实例化。

- 下载页：`https://mint.gg/free-3d-models/<slug>`；直链：`https://mint.gg/free-3d-models/download/<slug>.glb`
- 下载日期：**2026-12-21**（本机 `curl.exe -k -L` 抓取；每个文件头核验为 `glTF` 二进制）
- 许可：**CC0 1.0 Universal**（mint.gg 模型页声明；无需署名。本项目仍在此登记出处，见 `docs/ASSET_SOURCES.md` §2b 与 README「许可与来源」）
- 单体规格：单 mesh（约 18.7k–20.0k tris）、单 PBR 材质 + 3 张内嵌 JPEG（diffuse 2048² / ORM 2048² / normal 2048²）；导入后 bbox 长≈1.90 m 归一、车宽/高按车型不同；车头沿局部 **+Y**（glTF +Z 前向，经 Interchange 导入后实测；`GModelYawOff = 0`，对向车 +PI）
- 运行时：`unreal/Source/Shanhai/ShanhaiVehicles.h`（车型表：实测 bbox + 目标长宽高 + 缩放/落地公式）、`ShanhaiTruck.cpp`（AI 车流）、`ShanhaiCity.cpp`（路边停车/公交/配送车）；导入清单 `unreal/scripts/import_assets.py`（`EXTRA_GLOBS` 增 `("veh", "vehicles")`，清单/inl 改为合并写入，部分导入不再覆盖旧条目）

| # | slug / 文件 | 车型 | 目标尺寸 长×宽×高 (m) | 文件大小 (B) | 游戏内用途 |
|---|---|---|---|---|---|
| 1 | `blue-sedan-car.glb` | 轿车 | 4.58×1.80×1.44 | 1,932,136 | 高速对向内快 / 山路同向首车 / 海岸对向 / 城市同向 / 城市路边停车×2 |
| 2 | `silver-sedan-car.glb` | 轿车 | 4.62×1.82×1.46 | 2,008,392 | 山路对向 / 城市同向 / 城市路边停车×2 |
| 3 | `teal-sedan-car.glb` | 轿车 | 4.60×1.82×1.45 | 2,043,396 | 高速同向内快 / 海岸同向 / 城市路边停车×3 |
| 4 | `red-sedan-car.glb` | 轿车 | 4.55×1.80×1.44 | 1,901,072 | 高速同向内快 / 山路同向+对向 / 海岸对向 / 城市对向 / 城市路边停车×2 |
| 5 | `yellow-sedan-car.glb` | 轿车 | 4.60×1.82×1.46 | 2,021,784 | 城市路边停车×2 |
| 6 | `blue-hatchback-car.glb` | 两厢 | 4.12×1.78×1.52 | 1,681,056 | 高速对向内快 / 海岸对向 / 城市路边停车×2 |
| 7 | `teal-compact-hatchback.glb` | 两厢 | 4.05×1.76×1.50 | 1,728,620 | 山路对向 / 城市路边停车×2 |
| 8 | `yellow-electric-hatchback.glb` | 两厢（电动） | 4.15×1.80×1.54 | 1,868,684 | 海岸同向 / 城市同向 / 城市路边停车×3 |
| 9 | `white-crossover-suv.glb` | SUV | 4.62×1.88×1.66 | 1,917,448 | 高速对向内快 / 海岸同向 / 城市路边停车×2 |
| 10 | `gray-crossover-suv.glb` | SUV | 4.65×1.88×1.68 | 1,996,980 | 高速同向内快 / 山路同向 / 城市对向 / 城市路边停车×2 |
| 11 | `black-crossover-suv.glb` | SUV | 4.60×1.88×1.64 | 1,714,920 | 城市路边停车×3 |
| 12 | `blue-suv.glb` | SUV | 4.68×1.90×1.74 | 2,000,320 | 山路对向 / 城市路边停车×2 |
| 13 | `minivan.glb` | MPV | 4.88×1.86×1.72 | 2,037,336 | 高速对向外慢 / 海岸对向 / 城市路边停车×2 |
| 14 | `yellow-minivan.glb` | MPV | 4.90×1.86×1.74 | 2,026,816 | 高速同向外慢 / 城市路边停车×2 |
| 15 | `white-taxi-sedan.glb` | 出租车 | 4.62×1.80×1.58 | 1,615,008 | 海岸对向 / 城市同向首车+对向 / 城市路边停车×3 |
| 16 | `white-delivery-van.glb` | 厢式货车 | 5.35×1.96×2.28 | 1,778,440 | 高速同向外慢（traffic 自检让行前车）/ 山路同向 / 海岸对向 / 城市路边停车×2 |
| 17 | `refrigerated-delivery-van.glb` | 冷藏配送车 | 5.80×2.20×2.95 | 1,849,972 | 山海城中心仓月台静态配送车（月台雨棚下）/ 城市路边停车×2 |
| 18 | `compact-cargo-van.glb` | 厢式货车 | 5.35×2.05×2.42 | 1,629,200 | 高速对向外慢 / 山路对向 / 城市对向 / 城市路边停车×3 |
| 19 | `blue-city-bus.glb` | 城市公交 | 10.50×2.50×3.15 | 1,616,464 | 山海城公交站（S≈297 路缘站台）静态公交 |
| 20 | `red-city-bus.glb` | 城市公交 | 10.40×2.50×3.12 | 1,765,000 | 高速对向外慢车道行驶（i=11） |
| 21 | `passenger-minibus.glb` | 小巴 | 6.60×2.08×2.68 | 1,854,668 | 高速同向外慢车道行驶（i=5） |

合计 **21 个 GLB / 38,987,712 B（≈37.2 MiB）**。候选 `japanese-kei-car.glb` 曾下载核验，因比例异常（高/长≈0.80，非真实 kei 车）未采用、已从目录与导入清单移除。

## 许可与修改说明
- 未修改：所有 `.glb` 为 mint.gg 原始下载，未重拓扑、未改贴图、未合并/拆分 mesh；游戏内只做实例级统一缩放（按真实车型尺寸，`ShanhaiVehicles.h`）与定位/朝向，不改模型数据。
- 出处核验：模型页 `https://mint.gg/free-3d-models/<slug>` 与下载直链 `https://mint.gg/free-3d-models/download/<slug>.glb`（2026-12-21 抓取成功，HTTP 200，文件头 `glTF`）。
- 若后续替换/新增车型：把 GLB 放进本目录 → 更新本表 → 重跑 `import_assets.py`（可 `SHANHAI_IMPORT_ONLY=veh` 局部导入，脚本会合并清单）→ 在 `ShanhaiVehicles.h` 填实测 bbox 与目标尺寸。
