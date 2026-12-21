# 成都大熊猫繁育研究基地 复刻规划（cd_panda）

- **真实对象**：基地位于成都成华区熊猫大道北段 1375 号，占地约 3570 亩；大熊猫别墅为半开放活动场（木栖架/栖床 + 竹林/乔木 + 围栏），另有游客中心、导览牌、熊猫塔（69.8 m 竹笋形观景塔）。
- **参考图**：`cd_panda_ref_1.jpg`（木平台上群熊猫吃竹（近景，Alamy 水印仅内部参考轮廓））；`cd_panda_ref_2.jpg`（竹林木架上的熊猫与竹丛（环境全景））；`cd_panda_ref_3.jpg`（基地入口拱形门头与导览牌（游客中心/标识））；`cd_panda_ref_4.jpg`（爬树熊猫（树杈、竹叶））；`cd_panda_ref_night.jpg`（夜景替代参考：基地为日间自然景区，无典型夜景公开图，用竹林木架图推演暮色氛围）。来源/许可见 `SOURCES.md`。
- **真实尺寸**：见上（依据：公开资料/参考图估算，游戏尺度做取舍）。
- **复刻目标 bbox**：约 116 × 74 × 17 m（核心活动场 50 × 34 m + 游客中心/入口前场 + 环形竹林背景；熊猫按 1.6–1.9 m 真实体长）。
- **关键识别特征（验收逐条对）**：
  1. 6 只大熊猫：木栖架上进食/坐姿/幼崽/小熊猫，真实比例游戏化略放大（成体 1.8–2.15 m）
  2. 成片真竹丛（竹竿+竹叶几何模型）围合活动场，背景竹林天际线
  3. 木栈道/木平台 + 木栖架（圆木横梁/斜撑/栖床）+ 竹篱围栏
  4. 游客中心/入口：木构瓦顶建筑 + 石碑「成都大熊猫繁育研究基地」+ 导览牌 + 入口标识
  5. 熊猫别墅标识牌（大熊猫别墅/小熊猫馆/竹韵/熊猫塔）、红灯笼/暖光点
  6. 游客/饲养员道具：木桶、木箱、竹筐、陶壶、竹笋/竹竿、长椅、垃圾桶

## 结构拆分 & 素材映射

| 部件 | 用到的扫描件/CC0/套件 | 来源 | 处理（缩放/复制/减面/换贴图） |
|---|---|---|---|
| 大熊猫 ×5 + 幼崽 ×1 + 小熊猫 ×1 | giant-panda / giant-panda-cub / red-panda | mint.gg CC0（artifacts/m4_pool/mint_cd） | 成体 1.8–2.15 m（游戏化略放大便于地标视角识别）；幼崽 1.24 m、小熊猫 0.98 m；分别置于木平台/栏前/草地/高栖台/竹丛 |
| 竹林（30 丛 + 散竹 + 程序化竹叶） | bamboo-grove-cluster ×30、green-bamboo-stalks ×6、drooping-willow-tree ×2 + 程序化竹叶簇（每丛 96 片）/食竹束 | mint.gg CC0 + 程序化 | 每丛 6.5–10 m 高、2.8–4 m 宽，tint 深绿 + 叶片簇补足冠层；实例共享网格；沿场地边缘与背景成林 |
| 活动场木栈道/木平台/栖架 | 程序化木板/圆木 + wood_floor_deck / dark_wooden_planks / stone_tiles PBR | Poly Haven CC0 | 木栈道 2.2 m 宽沿场边；熊猫木栖台 14 × 6 m、高 1.2–2.4 m；圆木栖架横梁/立柱 |
| 游客中心 / 入口门头 | B2_FishingShed（扫描木棚，Decimate 0.14）+ chinese-paifang-archway + bamboo-hut + chinese-garden-pavilion | public/models/scanned + mint.gg CC0 | B2 target_w 11.0 m 作游客中心；牌坊 target_h 7.3 m 作入口门头挂「熊猫基地」；bamboo-hut 4.2 m 科普竹屋；园亭 5.4 m 休息亭 |
| 石碑与导览牌 | 程序化石碑（stone_tiles_02 PBR）+ cd_signs.py 的 pd_stele/pd_base/pd_guide/pd_villa/pd_red/pd_in/pd_out/pd_tower | 程序化 + 自绘 PNG | 石碑 8.5 × 2.6 m 正面刻「成都大熊猫繁育研究基地」；导览牌 2.2 × 1.5 m |
| 竹篱围栏 | bamboo-fence-panel ×10 + 程序化木桩 | mint.gg CC0 | 1.9 m 宽竹篱板拼接成 34 m 围栏；木桩 0.12 m |
| 游客道具/小品 | wooden-park-bench ×4、street-food-cart、bamboo-hut、wooden-lantern、red-paper-lantern、程序化竹笋/竹竿 | mint.gg CC0 + 程序化 | 长椅 1.85 m、竹笋/竹竿喂食点、陶壶/木桶等 |
| 红灯笼/灯串/暖光条 | 程序化低面灯笼 + 灯串 + 自发光暖光条 | 程序化 | 游客中心/入口檐下 14 盏红灯笼 + 4 条暖光灯串 + 引导地灯 |

- **程序化部分声明**：木栈道/木平台/木栖架/竹篱木桩/石碑/导览牌/灯笼/灯串/暖光条/竹笋竹竿为程序化结构件（带 PBR 或自发光贴图）；熊猫/竹丛/木棚/牌坊/木屋/长椅/花箱均为 mint.gg CC0 或扫描件，无盒楼。
- **朝向/原点/尺度**：米制 1 unit = 1 m；正面 **+Y**（Blender 中为 -Y，glTF 导出后 +Z→UE +Y）；底 **z = 0**；X/Y 以整体 bbox 居中。
- **贴图/体积预算**：全部贴图 ≤1024²（内嵌 JPEG，`cd_optimize.py` 去重/降采样）；单件 ≤80 MB；三角面目标 ≤400k（扫描件 Decimate + 实例共享；manifest 同时记录唯一网格面数与实例面数）。
- **夜景设计**：暮色蓝紫天空 + 冷月光；熊猫活动场暖色投光（木平台暖光条+地灯）、游客中心/入口檐下红灯笼与暖光灯串、导览牌/石碑洗墙灯、竹林轮廓被暖光勾亮；竹影与熊猫仍清晰可辨。
- **风险/替代方案**：mint.gg 熊猫/竹丛为低模写实 PBR 资产而非扫描 → 通过真实比例、群组摆位、木平台/竹篱/环境补足与夜景灯光提升写实感；竹丛实例多（每丛 ~19.6k 面）→ 实例共享控制 GLB 体积。

> 流程：参考图 → 本规划 → `blender -b --factory-startup -P tools/blender/landmarks/cd_panda.py`（拼装 → `artifacts/landmarks_cd/raw/`）→ `python tools/blender/landmarks/cd_optimize.py`（1024 JPEG 去重）→ `cd_render.py`（front/f34/night）→ `cd_docs.py`（review/compare/manifest）。本规划先于拼装写入。
