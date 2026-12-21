# 安顺廊桥 / 九眼桥 复刻规划（cd_anlan_bridge）

- **真实对象**：安顺廊桥位于成都锦江区，横跨锦江，2003 年重建；全长 81 m、宽 6 m，三孔青石拱桥 + 重檐廊屋（红柱黑瓦、飞檐翘角），紧邻合江亭与九眼桥酒吧街。
- **参考图**：`cd_anlan_bridge_ref_1.jpg`（傍晚安顺廊桥全景：三孔石拱 + 重檐廊屋 + 倒影）；`cd_anlan_bridge_ref_2.jpg`（夜景全景：廊桥+合江亭+城市天际线）；`cd_anlan_bridge_ref_night.jpg`（蓝调时刻廊桥暖金灯光与江面倒影）。来源/许可见 `SOURCES.md`。
- **真实尺寸**：见上（依据：公开资料/参考图估算，游戏尺度做取舍）。
- **复刻目标 bbox**：约 148 × 111 × 40.6 m（桥长 96 m、桥宽 13.6 m、石拱高 8.6 m；中央重檐四角亭顶约 27 m；含两岸驳岸/酒吧街木栈道/148 m 河段与 3 座远岸塔楼 26–38 m）。
- **关键识别特征（验收逐条对）**：
  1. 三孔石拱桥身横跨锦江，桥墩/拱券可辨，石栏板栏柱
  2. 桥面重檐廊屋：红柱、灰瓦歇山/攒尖顶、飞檐翘角，中央 2–3 层楼阁
  3. 桥头牌坊/匾额「安顺廊桥」「九眼桥」，红灯与檐下灯带
  4. 江面倒影：蓝调/夜色下暖金灯光倒映于水面
  5. 两岸石驳岸 + 九眼桥酒吧街：木栈道、遮阳伞、酒馆/茶舍、摊车、灯串
  6. 远处城市天际线/合江亭意象与城市灯火

## 结构拆分 & 素材映射

| 部件 | 用到的扫描件/CC0/套件 | 来源 | 处理（缩放/复制/减面/换贴图） |
|---|---|---|---|
| 三孔石拱桥身 | stone-arch-bridge（mint.gg CC0）+ stone_tiles_02 PBR 桥墩/驳岸 | mint.gg CC0 + Poly Haven CC0 | sx 约 50、sy 约 8、sz 约 14 拉长至 96 m、拱高 9 m；石栏板由桥身自带 |
| 廊屋（3 段 + 中央重檐楼阁） | covered-wooden-bridge ×3 + chinese-temple-pavilion（中央楼阁）+ 程序化红柱连廊 | mint.gg CC0 + 程序化 | 廊屋每段 ~30 m 长 × 7 m 宽 × 8 m 高；中央四角重檐亭 11 × 9 × 12 m 叠在桥面 |
| 桥头牌坊/亭 | chinese-paifang-archway ×2 + chinese-pagoda（远景） | mint.gg CC0 | 牌坊 9.5 m 宽、7 m 高，分列两端桥头；挂「安顺廊桥」「九眼桥」匾 |
| 桥面步道/廊内地面 | wood_floor_deck PBR + stone_tiles_02 | Poly Haven CC0 | 程序化桥面 96 × 10 m，廊内木地板，栏杆扶手红漆木 |
| 江面与驳岸 | 程序化水面（低粗糙度反射+噪声凹凸）+ 石砌驳岸 | 程序化 + PBR | 水面 150 × 70 m，z=0；驳岸高 2.2 m 沿两岸 |
| 九眼桥酒吧街 | 程序化木栈道 + patio-umbrella ×4 + wooden-market-stall ×2 + street-food-cart + wooden-park-bench + cast-iron-street-lamp ×4 + chinese-tea-table/stool | mint.gg CC0 + Poly Haven PBR | 南岸木栈道 100 × 8 m；伞座/酒馆幌子/灯串；暖光橱窗 |
| 灯光系统 | 程序化红灯笼 ×20、灯串 ×10、桥拱/檐口轮廓暖光条、水面倒影由 Cycles 反射 | 程序化 | 拱圈/桥面沿边金色灯带（自发光 6）；廊下红灯笼；酒吧街灯串 |
| 招牌/匾额 | cd_signs.py：an_bridge/an_bridge2/an_jiuyan/an_hejiang/an_bar/an_tea/an_wine/an_cruise/an_lantern | 自绘 PNG 图集 | 匾额 2.2–4.0 m；霓虹店招 2.6–3.6 m 自发光 2.6 |

- **程序化部分声明**：桥面/栏杆/红柱连廊/灯带/灯笼/灯串/木栈道/驳岸/水面/伞座基座为程序化结构件（PBR 或自发光贴图）；桥身石拱、廊屋、楼阁、牌坊、塔、酒吧街家具均为 mint.gg CC0 模型。
- **朝向/原点/尺度**：米制 1 unit = 1 m；正面 **+Y**（Blender 中为 -Y，glTF 导出后 +Z→UE +Y）；底 **z = 0**；X/Y 以整体 bbox 居中。
- **贴图/体积预算**：全部贴图 ≤1024²（内嵌 JPEG，`cd_optimize.py` 去重/降采样）；单件 ≤80 MB；三角面目标 ≤400k（扫描件 Decimate + 实例共享；manifest 同时记录唯一网格面数与实例面数）。
- **夜景设计**：深蓝夜空+月光；桥身三拱金色轮廓灯、廊屋檐口暖金灯带、桥面两侧红灯、中央楼阁重檐通体暖光、两岸酒吧街暖黄灯串/橱窗、匾额与霓虹「锦江酒吧街/夜游锦江」自发光；水面镜面倒影。
- **风险/替代方案**：mint 的 covered-wooden-bridge 体量小（1.9 m）且为单孔带顶木桥 → 用石拱桥资产做桥身、木廊屋缩放到 30 m 段并由红柱连廊衔接；若比例失真则减小廊屋高度/改用中央楼阁为主视觉。

> 流程：参考图 → 本规划 → `blender -b --factory-startup -P tools/blender/landmarks/cd_anlan_bridge.py`（拼装 → `artifacts/landmarks_cd/raw/`）→ `python tools/blender/landmarks/cd_optimize.py`（1024 JPEG 去重）→ `cd_render.py`（front/f34/night）→ `cd_docs.py`（review/compare/manifest）。本规划先于拼装写入。
