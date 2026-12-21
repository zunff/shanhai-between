# 杜甫草堂 / 浣花溪 复刻规划（cd_dufu）

- **真实对象**：杜甫草堂位于成都西郊浣花溪畔，唐代诗人杜甫 760 年营建茅屋居所；今为祠宇园林：茅屋故居（茅草顶、竹木墙、柴门）、少陵草堂碑亭、花径红墙、浣花溪水系、竹林与梅/银杏。
- **参考图**：`cd_dufu_ref_1.jpg`（茅草屋正立面（茅草顶、木格窗、石阶））；`cd_dufu_ref_2.jpg`（茅草屋+柴门+溪水倒影+竹林）；`cd_dufu_ref_3.jpg`（草堂水系、茅屋、竹木掩映）。来源/许可见 `SOURCES.md`。
- **真实尺寸**：见上（依据：公开资料/参考图估算，游戏尺度做取舍）。
- **复刻目标 bbox**：约 104 × 74 × 11.9 m（茅屋院落 24 × 16 m + 浣花溪 14 m 宽/88 m 长 + 石拱桥/木桥 + 碑亭/柴门 + 竹林与红墙夹道）。
- **关键识别特征（验收逐条对）**：
  1. 茅草顶茅屋：厚茅草屋顶、竹木/泥墙、木格窗、柴门、石阶
  2. 溪流（浣花溪）+ 石拱桥/木桥 + 溪石驳岸，水面倒影
  3. 红墙夹道「花径」+ 竹影，灰瓦压顶
  4. 少陵草堂碑亭/茅草碑亭 + 「杜甫草堂」「茅屋故居」「少陵草堂」碑刻/匾额
  5. 竹林/垂柳/黑松/银杏/花木环抱，竹篱围院
  6. 喜雨亭/园亭、石灯、石凳、茶座点缀

## 结构拆分 & 素材映射

| 部件 | 用到的扫描件/CC0/套件 | 来源 | 处理（缩放/复制/减面/换贴图） |
|---|---|---|---|
| 茅屋故居 | bamboo-hut（mint.gg CC0，茅草顶+竹木墙）×2 + japanese-tea-house（茅草顶木屋） | mint.gg CC0 | bamboo-hut target_w 7.2 m、japanese-tea-house target_w 7.8 m 构成正屋/厢房；前设石阶与柴门 |
| 茅草碑亭 / 少陵草堂碑 | 程序化茅草四坡亭顶（thatch_roof_angled PBR）+ 木柱 + 石碑（stone_tiles_02 PBR） | Poly Haven CC0 + 程序化 | 亭 4.2 × 4.2 × 4.6 m；碑 1.8 × 0.35 × 2.6 m，刻「少陵草堂」 |
| 溪流与桥 | 程序化溪流水面（低粗糙度反射）+ stone_tiles_02 驳岸/溪石 + stone-arch-bridge ×1 + wooden-garden-bridge | mint.gg CC0 + Poly Haven CC0 | 溪宽 5–7 m、长 40 m、z=-0.25 水面；石拱桥 span 7 m；木桥 5 m 跨溪 |
| 红墙夹道「花径」 | 程序化红墙（red_plaster_weathered PBR）+ grey_roof_tiles 瓦顶 + 圆洞门 | Poly Haven CC0 | 红墙高 2.8 m、长 26 m 两段；月洞门 2.2 m；挂「花径」匾 |
| 柴门/院门 | wooden-garden-gate + 程序化茅草门檐 + 竹篱 | mint.gg CC0 + 程序化 | 柴门 3.4 m 宽；竹篱沿院 40 m |
| 园林植物 | bamboo-grove-cluster ×14、drooping-willow-tree ×2、japanese-black-pine-tree ×2、pine-tree、potted-chinese-evergreen、topiary-ball-tree-planter | mint.gg CC0 | 竹林 7–10 m 高环绕；垂柳临溪；松/花木点景 |
| 园亭/石灯/茶座 | chinese-garden-pavilion（六角/四角园亭）+ stone-pagoda-lantern ×3 + stone-garden-bench ×2 + chinese-tea-table/stool | mint.gg CC0 | 园亭 target_h 5.6 m 置于溪畔；石灯 2.2 m；茶座于茅屋前 |
| 匾额/碑刻 | cd_signs.py：df_caotang/df_maowu/df_shaoling/df_huajing/df_huanhua/df_chaimen/df_shishi/df_gongbu/df_daya/df_ting | 自绘 PNG 图集 | 「杜甫草堂」木匾 4.2 m；「茅屋故居」2.8 m；碑刻为石刻风格 |
| 暖光/灯笼 | 程序化红灯笼 ×12 + 地灯/檐下暖光条 + 灯串（茅屋廊下） | 程序化 | 茅屋/碑亭/柴门檐下红灯笼，溪畔地灯，夜景静谧暖光 |

- **程序化部分声明**：溪流/溪石驳岸/红墙/月洞门/碑亭/石碑/柴门门檐/竹篱木桩/灯笼/地灯/草顶（茅草 PBR 铺面）为程序化或 PBR 贴图结构件；茅屋/木屋/桥/园亭/植物/茶座均为 mint.gg CC0 模型，无盒楼。
- **朝向/原点/尺度**：米制 1 unit = 1 m；正面 **+Y**（Blender 中为 -Y，glTF 导出后 +Z→UE +Y）；底 **z = 0**；X/Y 以整体 bbox 居中。
- **贴图/体积预算**：全部贴图 ≤1024²（内嵌 JPEG，`cd_optimize.py` 去重/降采样）；单件 ≤80 MB；三角面目标 ≤400k（扫描件 Decimate + 实例共享；manifest 同时记录唯一网格面数与实例面数）。
- **夜景设计**：暮色蓝绿夜空 + 月光；茅屋檐下红灯笼与窗内暖光、碑亭/柴门暖光条、溪畔石灯与地灯、红墙洗墙暖光、溪面灯影倒影；竹林剪影与静谧园林氛围。
- **风险/替代方案**：bamboo-hut/japanese-tea-house 为较简化的茅草屋 CC0 → 通过真实尺度、石阶/柴门/竹篱/院墙/溪流与丰富植被提升园林写实感；茅草材质用 Poly Haven thatch PBR 补充碑亭/门檐。

> 流程：参考图 → 本规划 → `blender -b --factory-startup -P tools/blender/landmarks/cd_dufu.py`（拼装 → `artifacts/landmarks_cd/raw/`）→ `python tools/blender/landmarks/cd_optimize.py`（1024 JPEG 去重）→ `cd_render.py`（front/f34/night）→ `cd_docs.py`（review/compare/manifest）。本规划先于拼装写入。
