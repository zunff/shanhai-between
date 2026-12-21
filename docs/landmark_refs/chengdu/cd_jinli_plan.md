# 锦里 / 武侯祠 复刻规划（cd_jinli）

- **真实对象**：锦里位于武侯祠东侧，为明清川西民俗风格仿古步行街，以三国文化为魂：入口牌坊「锦里」、红灯笼、青石板、古戏台、小吃街；武侯祠为红墙黛瓦祠庙建筑群。
- **参考图**：`cd_jinli_ref_1.jpg`（锦里牌坊：黑底金字「锦里」匾 + 红灯笼）；`cd_jinli_ref_2.jpg`（锦里夜景古街：红灯笼、木构铺面、青石板）；`cd_jinli_ref_night.jpg`（锦里匾额与成串红灯笼夜景）；`cd_jinli_ref_4.jpg`（红灯笼巷（福寿巷式））。来源/许可见 `SOURCES.md`。
- **真实尺寸**：见上（依据：公开资料/参考图估算，游戏尺度做取舍）。
- **复刻目标 bbox**：约 118 × 60 × 19.5 m（牌坊—古街—武侯祠门楼—红墙院落纵深；两侧铺面 + 古戏台 + 远景 19.5 m 塔）。
- **关键识别特征（验收逐条对）**：
  1. 「锦里」牌坊/西蜀第一街牌楼（黑底金字匾、红灯笼）
  2. 红墙黛瓦祠庙门楼/殿宇：「武侯祠」「汉昭烈庙」匾额 + 红墙夹道
  3. 古街铺面连绵：青瓦木构、红灯笼高挂、店招旗幌、小吃摊
  4. 成都小吃：三大炮/钵钵鸡/伤心凉粉/张飞牛肉/糖油果子 + 蒸笼/陶壶/木桶/熏鱼
  5. 古戏台/茶馆 + 灯串、幡旗、青石板上暖光倒影
  6. 远景塔/楼阁压轴 + 竹木点缀

## 结构拆分 & 素材映射

| 部件 | 用到的扫描件/CC0/套件 | 来源 | 处理（缩放/复制/减面/换贴图） |
|---|---|---|---|
| 「锦里」入口牌坊 | chinese-paifang-archway + 石狮/抱鼓石 | mint.gg CC0 | 牌坊 10 m 宽 × 7.5 m 高，挂「锦里」匾与「西蜀第一街」额 |
| 武侯祠门楼/殿宇 | chinese-restaurant（绿瓦重檐）+ chinese-buddhist-temple + chinese-palace-hall | mint.gg CC0（city_assets/mint_cd） | 门楼 target_w 14 m、高 12 m，挂「武侯祠」「汉昭烈庙」匾；黄瓦殿置后 |
| 红墙黛瓦院墙/夹道 | 程序化墙体 + red_plaster_weathered PBR + grey_roof_tiles 压顶瓦 | Poly Haven CC0 | 红墙高 3.2 m、长 40 m 两段夹道，瓦顶压边，形成“红墙竹影” |
| 古街铺面 | S2_OldShopfront/S1_OldPlasterHouse（Decimate 0.085）+ chinese-courtyard-house | scanned + mint.gg CC0 | 沿街 6 栋；高 6.5–7.0 m；挂店招与灯笼 |
| 小吃摊/茶馆 | wooden-market-stall ×2、street-food-cart ×2、P_Stove/P_ClayPitcher/P_Crate/P_SmokedFish（扫描小件）、chinese-tea-table/stool/armchair、bamboo-steamer?（改用程序化蒸笼） | mint.gg CC0 + scanned P_* | 摊车 2.1 m、木摊 2.6 m、老灶 0.83 m＋蒸笼叠放、熏鱼/陶壶/木箱 |
| 古戏台 | chinese-temple-pavilion + 程序化台基/红柱/帷幔 | mint.gg CC0 + 程序化 | 戏台 9 × 6 × 8 m，挂「古戏台」匾 |
| 灯笼/灯串/幡旗 | 程序化红灯笼 ×36、灯串 ×8、酒旗/幌子 + red-paper-lantern ×4 | 程序化 + mint.gg CC0 | 沿街两排灯笼 + 红墙夹道灯笼串 + 跨街灯串 |
| 匾额店招/导览 | cd_signs.py：jl_jinli/jl_wuhou/jl_xishu/jl_hanzhao/jl_sanguo/jl_zhangfei/jl_bobo/jl_liangfen/jl_sandapao/jl_tangyou/jl_chaguan/jl_xitai/jl_fushou | 自绘 PNG 图集 | 牌坊匾/门楼匾 2.8–4.2 m；店招 2.2–3.2 m 自发光 2.2 |

- **程序化部分声明**：红墙/台基/戏台/灯笼/灯串/蒸笼/幡旗/牌匾底板为程序化（PBR 或自发光贴图）；牌坊、祠庙门楼/殿、铺面、摊位、茶具均为扫描件或 mint.gg CC0。
- **朝向/原点/尺度**：米制 1 unit = 1 m；正面 **+Y**（Blender 中为 -Y，glTF 导出后 +Z→UE +Y）；底 **z = 0**；X/Y 以整体 bbox 居中。
- **贴图/体积预算**：全部贴图 ≤1024²（内嵌 JPEG，`cd_optimize.py` 去重/降采样）；单件 ≤80 MB；三角面目标 ≤400k（扫描件 Decimate + 实例共享；manifest 同时记录唯一网格面数与实例面数）。
- **夜景设计**：红灯笼成排通亮（自发光 5–6）+ 跨街暖光灯串 + 店招/匾额自发光 + 红墙洗墙暖光 + 戏台暖光；深蓝夜空；青石板反射暖光，营造“红灯笼夜景”。
- **风险/替代方案**：武侯祠红墙无现成扫描件 → red_plaster_weathered PBR 程序化墙体 + 灰瓦压顶 + 竹丛/灯笼补足；祠庙门楼用 mint 绿瓦重檐建筑改造挂匾。

> 流程：参考图 → 本规划 → `blender -b --factory-startup -P tools/blender/landmarks/cd_jinli.py`（拼装 → `artifacts/landmarks_cd/raw/`）→ `python tools/blender/landmarks/cd_optimize.py`（1024 JPEG 去重）→ `cd_render.py`（front/f34/night）→ `cd_docs.py`（review/compare/manifest）。本规划先于拼装写入。
