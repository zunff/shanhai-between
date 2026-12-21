# 天府广场 / 双子塔 复刻规划（cd_tianfu）

- **真实对象**：天府广场位于成都市中心，圆形/太极云图布局：中央金色太阳神鸟雕塑（金沙遗址意象）+ 音乐喷泉 + 12 根文化柱；北侧四川科技馆；天府国际金融中心双子塔（约 220 m，LED 幕墙灯光秀）为城南新地标。
- **参考图**：`cd_tianfu_ref_1.jpg`（双子塔夜景 LED 灯光秀（湖面倒影））；`cd_tianfu_ref_2.jpg`（天府广场太阳神鸟金色雕塑 + 文化柱）；`cd_tianfu_ref_3.jpg`（广场北侧四川科技馆（苏式立面））；`cd_tianfu_ref_4.jpg`（双子塔黄昏街景（双塔对称、玻璃幕墙））。来源/许可见 `SOURCES.md`。
- **真实尺寸**：见上（依据：公开资料/参考图估算，游戏尺度做取舍）。
- **复刻目标 bbox**：约 151 × 160 × 220 m（圆形广场直径约 96 m（含外环 108 m）+ 双子塔 220 m 置于广场后方；两翼苏式科技馆/艺术宫 19–21 m；8 根背景塔楼）。
- **关键识别特征（验收逐条对）**：
  1. 中央金色太阳神鸟雕塑（圆环+四鸟+十二芒，发光）/ 基座与太极图案地坪
  2. 音乐喷泉池与环形水景（冷暖灯光）
  3. 12 根文化柱（顶部球形灯）环绕广场
  4. 双子玻璃塔（对称两座，LED 幕墙灯带/窗灯，夜景灯光秀）
  5. 圆形/同心圆铺装广场、花坛、灯柱、地铁出入口与导览牌
  6. 四川科技馆式苏式立面建筑作背景（白/红/柱廊）

## 结构拆分 & 素材映射

| 部件 | 用到的扫描件/CC0/套件 | 来源 | 处理（缩放/复制/减面/换贴图） |
|---|---|---|---|
| 圆形广场铺装 | 程序化同心圆地坪 + stone_tiles_02 PBR | Poly Haven CC0 | 直径 96 m 圆盘 + 外环 120 m；同心环带与放射线用 PBR 贴图 |
| 太阳神鸟雕塑 | 程序化金铜圆环/四鸟/十二芒 + 基座（大理石）+ 灯光 | 程序化 + simple PBR metal | 雕塑高约 9 m、圆环径 7 m，金铜金属度 0.9，太阳神鸟纹样自发光描边 |
| 音乐喷泉 | 程序化水池 + 8–12 束水柱（半透明亮白/冰蓝）+ 池壁灯 | 程序化 | 圆形池径 12 m，水柱高 6–10 m；池面反射 |
| 双子塔 ×2 | glass-skyscraper-tower ×2 + modern-office-skyscraper（塔冠/副塔） | mint.gg CC0 | 每座 target_h 220 m、底 28 × 28 m；间距 40 m；LED 竖向灯带 + 窗灯 |
| 12 文化柱 | 程序化石柱/铜柱 + 顶部发光球（自发光） | 程序化 + 自发光 | 高 12 m、径 1.0 m，环形布置 r=34 m；顶部球灯径 1.1 m |
| 科技馆/艺术宫背景楼 | chinese-palace-hall?（不用）→ 程序化苏式立面? 用 mid-rise-office-building ×2 + 柱廊程序化 | mint.gg CC0 + 程序化 | 科技馆风格：米白立面 + 红顶 + 柱廊/毛像位（简化剪影），target_w 52 m |
| 花坛/灯柱/地铁口 | concrete-street-planter、topiary-ball-tree-planter、hanging-basket-planter、modern-led-street-light、cast-iron-street-lamp、程序化地铁入口玻璃棚 | mint.gg CC0 + Poly Haven/程序化 | 花坛 12 组沿环；地铁口 9 × 4 × 3.6 m 玻璃棚 + 标识 |
| 招牌/导览/霓虹 | cd_signs.py：tf_plaza/tf_sunbird/tf_chengdu/tf_towers/tf_metro/tf_dadao/tf_science/tf_art/tf_exit | 自绘 PNG 图集 | 「天府广场」石牌 5.2 × 1.6 m；「天府国际金融中心」霓虹 12 m；地铁白牌 3.6 m |

- **程序化部分声明**：广场地坪/同心圆纹/喷泉水柱/文化柱/太阳神鸟雕塑/地铁口/塔楼 LED 灯带/招牌骨架为程序化（PBR/自发光）；双子塔与背景楼、花坛、灯柱、长椅为 mint.gg CC0。
- **朝向/原点/尺度**：米制 1 unit = 1 m；正面 **+Y**（Blender 中为 -Y，glTF 导出后 +Z→UE +Y）；底 **z = 0**；X/Y 以整体 bbox 居中。
- **贴图/体积预算**：全部贴图 ≤1024²（内嵌 JPEG，`cd_optimize.py` 去重/降采样）；单件 ≤80 MB；三角面目标 ≤400k（扫描件 Decimate + 实例共享；manifest 同时记录唯一网格面数与实例面数）。
- **夜景设计**：深蓝夜空；双子塔 LED 幕墙灯光秀（青/蓝/品红/金渐变灯带 + 窗灯）、太阳神鸟金铜雕塑发光描边、喷泉水柱冷白/暖金照明、12 文化柱顶球灯、广场环路暖色地灯与花坛洗墙灯；水面倒影。
- **风险/替代方案**：无天府广场实拍级扫描件 → 以大理石/花岗岩 PBR + 程序化太阳神鸟/文化柱/喷泉重现识别特征；双子塔用 mint 玻璃塔楼放大并加 LED 灯带。

> 流程：参考图 → 本规划 → `blender -b --factory-startup -P tools/blender/landmarks/cd_tianfu.py`（拼装 → `artifacts/landmarks_cd/raw/`）→ `python tools/blender/landmarks/cd_optimize.py`（1024 JPEG 去重）→ `cd_render.py`（front/f34/night）→ `cd_docs.py`（review/compare/manifest）。本规划先于拼装写入。
