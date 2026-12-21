# 宽窄巷子 复刻规划（cd_kuanzhai）

- **真实对象**：清康熙五十七年（1718）满城少城遗存；宽巷子约 7 m、窄巷子约 5 m 宽；沿街院落 1–2 层、檐高 5–8 m；核心保护区约 80 亩，由宽巷子/窄巷子/井巷子三条平行青石板巷与 70 余座川西四合院组成。
- **参考图**：`cd_kuanzhai_ref_1.jpg`（宽巷子青石板巷、川西民居街景（日景全景））；`cd_kuanzhai_ref_2.jpg`（青砖墙窄巷、石板路（近景材质））；`cd_kuanzhai_ref_night.jpg`（老街夜景：红灯笼、暖光店面与木构楼阁（夜景氛围））。来源/许可见 `SOURCES.md`。
- **真实尺寸**：见上（依据：公开资料/参考图估算，游戏尺度做取舍）。
- **复刻目标 bbox**：约 140 × 58 × 9.0 m（140 m 巷段 + 20 m 前景茶座/小吃摊；S1/S2 扫描楼 6.7–7.0 m、绿瓦茶馆 8.8 m、院落/牌坊 5–7 m，总高 9.0 m）。
- **关键识别特征（验收逐条对）**：
  1. 青灰砖墙 + 小青瓦坡屋顶的 1–2 层川西院落连续界面，屋脊错落
  2. 多组院落门头与匾额：宽巷子/窄巷子/井巷子路牌、恺庐式黑底金字匾、宽窄巷子牌坊
  3. 青石板巷面 + 路缘石，茶馆前木桌竹椅摆到巷边
  4. 茶馆：C1 雕木茶棚（扫描件）+ 方桌/竹椅/盖碗茶/陶壶 + 遮阳伞
  5. 成都小吃店招与摊车：钟水饺/赖汤圆/担担面/三大炮/串串香/老成都火锅/龙抄手/掏耳朵
  6. 红灯笼成排 + 跨巷暖光灯串；石狮、石灯、拴马石、砖文化墙/照壁

## 结构拆分 & 素材映射

| 部件 | 用到的扫描件/CC0/套件 | 来源 | 处理（缩放/复制/减面/换贴图） |
|---|---|---|---|
| 青石板巷面、院落地坪、路缘石 | cobblestone_floor_08 / stone_tiles_02 PBR | Poly Haven CC0 | 程序化平面/盒体，UV 按 2.0–2.6 m 平铺 |
| 沿街民居（S2×3、S1×3） | S2_OldShopfront / S1_OldPlasterHouse | public/models/scanned（Megascans 扫描件拼装） | Decimate 0.085/0.09 控面，实例共享；高 6.7–7.0 m，正面朝 -Y |
| 茶馆主屋（绿瓦重檐） | chinese-restaurant | mint.gg CC0 | target_h 8.8 m 置于巷中段 |
| 川西院落（前排 3 + 后排 6） | chinese-courtyard-house | mint.gg CC0（city_assets 已入库同款） | target_w 10.4–11.2 m，z 向 1.42–1.5 倍加高形成 1–2 层/后排屋脊 |
| 牌坊门楼 | chinese-paifang-archway | mint.gg CC0 | target_h 7.2 m，跨巷口；挂「宽窄巷子」匾 |
| 茶棚 + 茶具 | C1_MountainTeaShed（扫描）+ chinese-tea-table/wooden-stool/wooden-armchair + 程序化盖碗/陶壶/茶壶 | scanned + mint.gg CC0 + 程序化 | C1 Decimate 0.13、target_w 7.6 m；茶桌 s=1.22、竹椅 s=0.56–0.70、盖碗/陶壶为低面程序化道具 |
| 小吃摊/老成都生活馆 | street-food-cart、wooden-market-stall、ancient-chinese-house、patio-umbrella、wooden-park-bench、potted-chinese-evergreen、stone-lion-garden-statue、stone-pagoda-lantern | mint.gg CC0 | 按实物尺度摆放；石狮 1.95 m、石灯 2.2–2.4 m |
| 红灯笼、灯串、暖光条、招牌 | 程序化低面灯笼/灯串/发光条 + cd_signs.py 生成的 20 张匾额店招（红木/黑漆/石质） | 程序化 + 自绘 PNG 图集 | 灯笼 r=0.20–0.25、26 盏檐下 + 7 盏茶棚 + 灯串 100 颗；店招 1.8–4.2 m 自发光 1.6–2.6 |
| 拴马石、照壁/砖文化墙 | 程序化石柱/砖墙 + brick_wall_001 / grey_roof_tiles PBR | Poly Haven CC0 | 照壁高 2.5 m + 瓦顶压边，挂「宽窄巷子」「少城」石匾 |

- **程序化部分声明**：地坪、路缘石、拴马石、照壁/砖墙、灯笼、灯串、暖光条、招牌底板与文字贴图（招牌图集由 PIL 绘制，属允许的标识文字）；所有建筑体量均为扫描件或 mint.gg CC0 模型，无盒楼充数。
- **朝向/原点/尺度**：米制 1 unit = 1 m；正面 **+Y**（Blender 中为 -Y，glTF 导出后 +Z→UE +Y）；底 **z = 0**；X/Y 以整体 bbox 居中。
- **贴图/体积预算**：全部贴图 ≤1024²（内嵌 JPEG，`cd_optimize.py` 去重/降采样）；单件 ≤80 MB；三角面目标 ≤400k（扫描件 Decimate + 实例共享；manifest 同时记录唯一网格面数与实例面数）。
- **夜景设计**：深蓝夜空 + 冷月光；26 盏檐下红灯笼、5 盏茶棚灯笼、牌坊双灯笼、4 盏 mint 纸灯笼（自发光 5–6）、约 100 颗暖光灯泡（1.0,0.66,0.32 / 强度 8）、店招（自发光 2.2）、檐下/墙脚暖光条（强度 6）；青石板反射暖光。
- **风险/替代方案**：S1/S2 原始 56–65 万面/栋 → Decimate 0.085–0.09 并实例共享（唯一网格统计）；若面数仍高则减少 S1/S2 实例、以院落补位。

> 流程：参考图 → 本规划 → `blender -b --factory-startup -P tools/blender/landmarks/cd_kuanzhai.py`（拼装 → `artifacts/landmarks_cd/raw/`）→ `python tools/blender/landmarks/cd_optimize.py`（1024 JPEG 去重）→ `cd_render.py`（front/f34/night）→ `cd_docs.py`（review/compare/manifest）。本规划先于拼装写入。
