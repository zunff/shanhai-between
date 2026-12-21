# 山海城建筑素材来源（city_assets）

山海城临街地块与天际线使用的真实建筑模型，来自 **mint.gg**（CC0 1.0 公共领域），2026-12-21 下载入库。
原始研究副本：`artifacts/ue/asset_research/bld/`（49 个候选 GLB）；预览：`artifacts/ue/asset_research/bld_prev_all/`。
全部为单个 GLB、单 PBR 材质（内嵌 diffuse / ORM / normal JPEG），原始 bbox 最长边归一化约 1.9 m、原点居中。
导入：`unreal/scripts/import_assets.py`（`EXTRA_GLOBS` 增 `("bld", "city_assets")`，`SHANHAI_IMPORT_ONLY=bld`）→ `/Game/Shanhai/bld/<slug>/`，键 `bld/<slug>`。

## 选用清单（24 个）

| slug | 来源 | 许可 | 入库日期 | 用途 |
|---|---|---|---|---|
| `asian-shophouse-row` | https://mint.gg/free-3d-models/asian-shophouse-row | CC0 1.0 | 2026-12-21 | 临街骑楼排屋（低层旧街，2 层） |
| `japanese-convenience-store` | https://mint.gg/free-3d-models/japanese-convenience-store | CC0 1.0 | 2026-12-21 | 街角砖楼便利店（橱窗+店招，多层） |
| `brick-apartment-building` | https://mint.gg/free-3d-models/brick-apartment-building | CC0 1.0 | 2026-12-21 | 米砖 6 层阳台公寓（临街住宅） |
| `small-apartment-building` | https://mint.gg/free-3d-models/small-apartment-building | CC0 1.0 | 2026-12-21 | 白墙陶瓦 5 层公寓 |
| `korean-villa-apartment-building` | https://mint.gg/free-3d-models/korean-villa-apartment-building | CC0 1.0 | 2026-12-21 | 现代砖白公寓（绿顶） |
| `modern-apartment-building` | https://mint.gg/free-3d-models/modern-apartment-building | CC0 1.0 | 2026-12-21 | 白黑阳台 5 层公寓 |
| `three-storey-house` | https://mint.gg/free-3d-models/three-storey-house | CC0 1.0 | 2026-12-21 | 现代黑白 3 层住宅 |
| `modern-townhouse` | https://mint.gg/free-3d-models/modern-townhouse | CC0 1.0 | 2026-12-21 | 现代窄面宽联排住宅 |
| `kyoto-machiya-townhouse` | https://mint.gg/free-3d-models/kyoto-machiya-townhouse | CC0 1.0 | 2026-12-21 | 日式木格子町屋（低层旧街） |
| `chinese-restaurant` | https://mint.gg/free-3d-models/chinese-restaurant | CC0 1.0 | 2026-12-21 | 绿瓦中式酒楼（转角地标） |
| `japanese-ramen-shop` | https://mint.gg/free-3d-models/japanese-ramen-shop | CC0 1.0 | 2026-12-21 | 深木拉面小店（低层） |
| `japanese-wooden-house` | https://mint.gg/free-3d-models/japanese-wooden-house | CC0 1.0 | 2026-12-21 | 日式木屋（低层） |
| `korean-hanok-house` | https://mint.gg/free-3d-models/korean-hanok-house | CC0 1.0 | 2026-12-21 | 韩式青瓦韩屋（低层） |
| `chinese-courtyard-house` | https://mint.gg/free-3d-models/chinese-courtyard-house | CC0 1.0 | 2026-12-21 | 中式四合院（低层院落） |
| `residential-building` | https://mint.gg/free-3d-models/residential-building | CC0 1.0 | 2026-12-21 | 白/橙阳台 8 层住宅楼 |
| `hong-kong-apartment-tower` | https://mint.gg/free-3d-models/hong-kong-apartment-tower | CC0 1.0 | 2026-12-21 | 港式高密塔楼（天际线） |
| `apartment-tower-block` | https://mint.gg/free-3d-models/apartment-tower-block | CC0 1.0 | 2026-12-21 | 蓝窗板式塔楼（天际线） |
| `glass-office-building` | https://mint.gg/free-3d-models/glass-office-building | CC0 1.0 | 2026-12-21 | 玻璃幕墙办公楼（天际线） |
| `modern-office-building` | https://mint.gg/free-3d-models/modern-office-building | CC0 1.0 | 2026-12-21 | 现代蓝玻办公楼（天际线） |
| `mid-rise-office-building` | https://mint.gg/free-3d-models/mid-rise-office-building | CC0 1.0 | 2026-12-21 | 中高层办公楼（天际线/街区） |
| `japanese-apartment-building` | https://mint.gg/free-3d-models/japanese-apartment-building | CC0 1.0 | 2026-12-21 | 日式公寓楼（街区/天际线） |
| `supermarket-building` | https://mint.gg/free-3d-models/supermarket-building | CC0 1.0 | 2026-12-21 | 低层超市/生鲜卖场 |
| `street-food-kiosk` | https://mint.gg/free-3d-models/street-food-kiosk | CC0 1.0 | 2026-12-21 | 街边小吃亭（市集点缀） |
| `chinese-garden-pavilion` | https://mint.gg/free-3d-models/chinese-garden-pavilion | CC0 1.0 | 2026-12-21 | 中式攒尖亭（江边/广场点缀） |

### 未选用但已调研（同在 `artifacts/ue/asset_research/bld/`）
`brick-bakery-shop` / `townhouse-row` / `hardware-store-building` / `department-store` / `laundromat-building` / `pharmacy-store-building` /
`convenience-store-building` / `fast-food-restaurant` / `two-storey-house` / `restaurant-building` / `modern-house` / `modern-two-story-house` /
`modern-wooden-house` / `garden-apartment-complex` / `brick-bakery-shop` 等西式独立屋 — 风格与山海城（东亚街景）不符，未采用。
`shopping-mall-building` / `wooden-market-stall` / `corner-cafe-building` / `corner-grocery-store` / `antique-shop-storefront` / `tailor-shop-storefront` / `small-retail-shop-building` / `butcher-shop-building` / `chinese-paifang-archway` 备选未入库（体积/时间考虑）。

## 许可

mint.gg 免费模型标注为 **CC0 1.0 Universal**（公共领域贡献，可商用、可修改、无需署名；来源登记用于可追溯）。
登记与预览图见 `artifacts/ue/asset_research/`（研究材料，不入 git）。
