# 春熙路 / 太古里 复刻规划（cd_chunxi）

- **真实对象**：春熙路为成都核心步行商圈；IFS 国际金融中心 7 层屋顶花园外墙有 15 m 高不锈钢大熊猫雕塑「I Am Here」呈攀爬姿态；太古里为川西青瓦坡顶低层街区与玻璃幕墙商场混搭。
- **参考图**：`cd_chunxi_ref_1.jpg`（IFS 爬墙大熊猫近景（玻璃幕墙/石材墙））；`cd_chunxi_ref_2.jpg`（爬墙熊猫特写）；`cd_chunxi_ref_3.jpg`（IFS 爬墙熊猫 + 春熙商圈拼图）。来源/许可见 `SOURCES.md`。
- **真实尺寸**：见上（依据：公开资料/参考图估算，游戏尺度做取舍）。
- **复刻目标 bbox**：约 142 × 114 × 96.6 m（IFS 玻璃塔楼约 21 × 21 × 96 m + 16.5 m 爬墙熊猫；商场裙楼 46 × 22 m + 右翼商场 30 m；太古里川西低层 3 组 + 后排 3 组；L 形裸眼 3D 大屏约 18 × 19 m）。
- **关键识别特征（验收逐条对）**：
  1. IFS 玻璃幕墙塔楼 + 攀爬其上的 15 m 大熊猫（黑白，头朝上/四肢扒墙）
  2. 裸眼 3D 大屏（发光面片/图集）与春熙路霓虹店招
  3. 现代商场裙楼：玻璃/金属幕墙、入口雨棚、橱窗暖光
  4. 太古里川西风低层：青瓦坡顶、灰砖/木构、院落式街区
  5. 「春熙路」商圈名牌/雕塑 + 街灯、花箱、长椅、观光车/摊位
  6. 夜景霓虹与 LED 大屏、塔楼窗灯、广场人流灯光氛围

## 结构拆分 & 素材映射

| 部件 | 用到的扫描件/CC0/套件 | 来源 | 处理（缩放/复制/减面/换贴图） |
|---|---|---|---|
| IFS 塔楼 + 爬墙熊猫 | glass-skyscraper-tower（mint.gg CC0）+ giant-panda（放大 15 m、贴附幕墙） | mint.gg CC0 | 塔楼 target_h 94 m；熊猫 target_h 15 m 旋转 90° 四肢贴墙、头朝上，置于塔楼正面 28–43 m 高处 |
| 商场裙楼 | modern-shopping-mall + shopping-mall-building + chinese-restaurant 改色? | mint.gg CC0 | modern-shopping-mall target_w 62 m（弧形白壳+玻璃带）作 IFS 裙楼；shopping-mall-building 20 m 高作次楼 |
| 裸眼 3D 大屏 | 程序化发光面片 + 自绘图集（裸眼3D 画面/熊猫/星云） | 程序化 + 自绘 PNG | 24 × 14 m 转角 L 形屏，自发光 3.2；另设 14 × 9 m 副屏 |
| 太古里川西低层 | chinese-courtyard-house ×2 + japanese-tea-house + chinese-paifang-archway + chinese-garden-pavilion | mint.gg CC0 | 青瓦坡顶低层 5–7 m 位于前场左右；牌坊 8 m 高作街区入口「太古里」 |
| 广场/街具 | 程序化石材地坪 + concrete-street-planter、topiary-ball-tree-planter、wooden-park-bench、modern-led-street-light ×6、cast-iron-street-lamp、street-food-cart、patio-umbrella | mint.gg CC0 + Poly Haven PBR | 广场 112 × 60 m；花箱/长椅沿轴线；路灯 6 m |
| 塔楼群/天际线 | modern-office-skyscraper ×2、futuristic-skyscraper ×1、hong-kong-apartment-tower ×2 | mint.gg CC0 | 50–80 m 次高层围合，夜窗自发光 |
| 霓虹店招/标识 | cd_signs.py：cx_chunxi/cx_taikoo/cx_ifs/cx_panda/cx_3d/cx_mall/cx_china/cx_longchaoshou/cx_hotpot/cx_coffee | 自绘 PNG 图集 | 「春熙路」主名牌 6 × 1.8 m 金色霓虹；店招 2.4–3.6 m 自发光 2.6 |

- **程序化部分声明**：广场地坪/水景/大屏 LED 面/塔楼 LED 灯带/灯具/花箱基座/招牌骨架为程序化（PBR/自发光）；塔楼、商场、川西低层、熊猫、街具均为 mint.gg CC0。
- **朝向/原点/尺度**：米制 1 unit = 1 m；正面 **+Y**（Blender 中为 -Y，glTF 导出后 +Z→UE +Y）；底 **z = 0**；X/Y 以整体 bbox 居中。
- **贴图/体积预算**：全部贴图 ≤1024²（内嵌 JPEG，`cd_optimize.py` 去重/降采样）；单件 ≤80 MB；三角面目标 ≤400k（扫描件 Decimate + 实例共享；manifest 同时记录唯一网格面数与实例面数）。
- **夜景设计**：深蓝夜空；IFS 塔楼竖向 LED 灯带与窗灯、熊猫被暖白投光（边缘灯）、裸眼 3D 大屏自发光（青/品红/金）、商场橱窗暖光、霓虹店招（春熙路/IFS/太古里/龙抄手/火锅）、路灯与广场地灯。
- **风险/替代方案**：无 IFS 实拍级扫描件 → 用 mint 玻璃塔楼 + 放大熊猫 + 自绘 3D 屏/霓虹招牌重建识别特征；低层川西街区用 mint courtyard/tea-house 补足。

> 流程：参考图 → 本规划 → `blender -b --factory-startup -P tools/blender/landmarks/cd_chunxi.py`（拼装 → `artifacts/landmarks_cd/raw/`）→ `python tools/blender/landmarks/cd_optimize.py`（1024 JPEG 去重）→ `cd_render.py`（front/f34/night）→ `cd_docs.py`（review/compare/manifest）。本规划先于拼装写入。
