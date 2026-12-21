# 新世纪环球中心 复刻规划（cd_global_center）

- **真实对象**：新世纪环球中心位于成都天府新区，主体约 500 × 400 m、高约 100 m，建筑面积约 170 万 m²；蓝灰玻璃幕墙 + 白色水平带，屋面呈波浪起伏、中央穹顶/条纹穹顶凸起；正面金色「环球中心 GLOBAL CENTER」字牌；前有广场/水景。
- **参考图**：`cd_global_center_ref_1.jpg`（环球中心夜景外观：曲面玻璃幕墙 + 「环球中心」字牌 + 蓝紫灯光）；`cd_global_center_ref_2.jpg`（环球中心夜景入口广场与水面倒影）。来源/许可见 `SOURCES.md`。
- **真实尺寸**：见上（依据：公开资料/参考图估算，游戏尺度做取舍）。
- **复刻目标 bbox**：约 400 × 256 × 110 m（游戏化收比：主楼 360 × 120 × 88 m + 两翼各 150 × 118 × 72 m + 56 × 36 × 23 m 肋条玻璃穹顶 + 入口广场/喷泉 + 62 m 宽金字牌）。
- **关键识别特征（验收逐条对）**：
  1. 巨型曲面玻璃幕墙盒体（蓝灰玻璃+白色水平带），体量 400 m 级
  2. 波浪形屋顶轮廓 + 中央隆起穹顶（条纹/玻璃穹顶）
  3. 正面金色大字牌「环球中心 GLOBAL CENTER」（自发光）
  4. 入口广场：喷泉水池、地灯、旗杆/棕榈/花坛、落客雨棚
  5. 玻璃幕墙夜景：蓝紫/青/金 LED 洗墙灯 + 窗格亮带
  6. 广场上少量游客/车辆尺度参照、路牌/停车场标识

## 结构拆分 & 素材映射

| 部件 | 用到的扫描件/CC0/套件 | 来源 | 处理（缩放/复制/减面/换贴图） |
|---|---|---|---|
| 主楼巨型体量 | modern-shopping-mall（mint.gg CC0，放大） | mint.gg CC0 | target_w 360 m × d 200 m × h 90 m，白壳曲面+玻璃带；作为主立面 |
| 两翼/侧楼 | shopping-mall-building ×2 + strip-mall | mint.gg CC0 | 两翼各 150 × 110 × 70 m；strip-mall 作入口商业带 |
| 玻璃幕墙 / 波纹立面 | 程序化玻璃幕墙肋条（PBR 玻璃/金属）+ 自发光窗带，贴附主楼立面 | 程序化 + simple glass | 横向白色带 + 蓝灰玻璃分格，8 m 模数；主立面 LED 灯带 |
| 波浪屋顶 + 穹顶 | 程序化波浪屋脊（沿 X 的正弦曲面）+ 半椭球玻璃穹顶（条纹肋） | 程序化 + glass/metal | 屋脊波高 8 m；穹顶 90 × 60 × 22 m 凸起于主楼中部偏右 |
| 字牌 / 标识 | cd_signs.py：gc_global（金色「环球中心 GLOBAL CENTER」）、gc_new、gc_mall、gc_water、gc_in、gc_park + 程序化金属字架 | 自绘 PNG + 程序化 | 主字牌 64 × 16 m 自发光 3.2 置于主立面 z≈58 m；入口/停车场标识 4–8 m |
| 入口广场/喷泉 | 程序化花岗岩广场 + 水池 + 喷泉水柱 + 地灯；topiary-ball-tree-planter、concrete-street-planter、modern-led-street-light、wooden-park-bench、street-food-cart | mint.gg CC0 + Poly Haven PBR | 广场 360 × 80 m；喷泉池 60 × 14 m、水柱 6–9 m；棕榈/花箱/路灯 |
| 雨棚/落客区 | 程序化白色膜结构雨棚 + 玻璃门厅 + 暖光橱窗 | 程序化 | 入口雨棚 40 × 10 × 8 m，3 处入口 |
| LED 夜景 | 程序化自发光灯带（蓝/青/品红/金）+ 窗格亮带 + 字牌 + 穹顶条纹灯 | 程序化 + 自发光 | 波浪屋檐灯带、立面竖向灯带、穹顶肋灯、广场地灯与喷泉灯 |

- **程序化部分声明**：主楼/两翼为 mint.gg CC0 商场模型放大改造；玻璃幕墙肋条、波浪屋脊、穹顶、字牌、雨棚、广场/喷泉/灯带为程序化（玻璃/金属/石材 PBR 与自发光贴图）；无纯色盒楼。
- **朝向/原点/尺度**：米制 1 unit = 1 m；正面 **+Y**（Blender 中为 -Y，glTF 导出后 +Z→UE +Y）；底 **z = 0**；X/Y 以整体 bbox 居中。
- **贴图/体积预算**：全部贴图 ≤1024²（内嵌 JPEG，`cd_optimize.py` 去重/降采样）；单件 ≤80 MB；三角面目标 ≤400k（扫描件 Decimate + 实例共享；manifest 同时记录唯一网格面数与实例面数）。
- **夜景设计**：深蓝夜空；主楼玻璃幕墙被蓝紫/青/金 LED 洗亮 + 窗格亮带、波浪屋檐金色灯带、穹顶肋灯、60 m 宽金色「环球中心 GLOBAL CENTER」字牌发光、入口雨棚暖光、广场喷泉冷白+暖金、水池倒影与远处城市灯火。
- **风险/替代方案**：无环球中心扫描件 → 以 mint modern-shopping-mall/shopping-mall-building 放大做主楼并叠加程序化玻璃分格/波浪屋顶/穹顶/字牌，重点保证 400 m 级体量、波浪屋顶、金色字牌、蓝紫夜景四要素。

> 流程：参考图 → 本规划 → `blender -b --factory-startup -P tools/blender/landmarks/cd_global_center.py`（拼装 → `artifacts/landmarks_cd/raw/`）→ `python tools/blender/landmarks/cd_optimize.py`（1024 JPEG 去重）→ `cd_render.py`（front/f34/night）→ `cd_docs.py`（review/compare/manifest）。本规划先于拼装写入。
