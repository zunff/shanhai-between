# 江南水乡建筑与码头 PCG 套件 — MANIFEST

> 《山海之间》UE5 美术重制 · 运河篇「下午的江南水乡」· 建筑美术交付清单（`architecture-kit`）
> 生成日期：2026-12-20 ｜ 数据源：`tools/blender/architecture/build_stats.json` + `glb_report.json`（独立 GLB 审计）

## 0. 交付总览

| 类目 | 位置 | 数量 | 三角面（GLB 审计） | 体积 |
| --- | --- | ---: | ---: | ---: |
| 套件 GLB `ARCH_*` | `public/models/architecture/kit/` | 60 | 49.6k | 12.01 MB |
| 组装示例 GLB | `public/models/architecture/examples/` | 7 | 508.1k | 37.73 MB |
| Cycles 预览（1600×900 PNG） | `public/models/architecture/previews/` | 4 | — | 见 §5 |
| 文档 | `public/models/architecture/MANIFEST.md`、`tools/blender/architecture/REPORT.md` | 2 | — | — |
| 脚本 | `tools/blender/architecture/*.py` | 11 | — | — |

- **合计 GLB**：67 个文件 / 557.8k tris / 49.74 MB（单文件最大 7.34 MB < 25 MB）。套件总计 49.6k tris ≤ 150k ✓。
- **套件**：60 个 `ARCH_*` GLB，覆盖墙体/石作、木构、门窗小木作、屋顶（瓦垄/瓦当滴水/正脊/垂脊/翘角/吻兽/塔刹）、廊棚、灯笼、匾额酒旗、石狮抱鼓、码头与点缀。
- **示例**：7 个 GLB — `House_A`（单层临水）、`House_B`（二层临水）、`House_C`（商住两用带廊棚）、`House_D`（白墙黛瓦马头墙大宅）、`TeaHouse`（枕河茶肆）、`Pagoda`（六层砖木宝塔，约 23 m）、`DockGate`（枫桥码头门楼组合）。全部由同一套部件/规则拼装，不是实心盒子。
- **示例面数（GLB 审计）**：House_A 49.6k ｜ House_B 68.7k ｜ House_C 76.1k ｜ House_D 79.1k ｜ TeaHouse 74.5k ｜ Pagoda 107.4k ｜ DockGate 52.7k — 全部在预算内（民居 ≤80k、宝塔 ≤120k）。
- **预览**：`kit_overview.png`、`street_from_canal.png`、`roof_detail.png`、`houses_lineup.png` — 1600×900，Cycles CPU，56 spp + OIDN 去噪。

---

## 1. 坐标、单位、轴心与朝向约定

| 项 | 约定 |
| --- | --- |
| 单位 | **米（1 unit = 1 m）**；场景 metric、scale 1.0 |
| 文件空间 | **glTF 2.0 Y-up**（+Y 向上）；`+X` = 面向正面时的右手方向；**`+Z` = 正面 / 临水面 / 面向观察者** |
| 制作空间 | Blender Z-up；`realize()` 做 `(x,y,z)_gltf → (x,-z,y)_Blender` 并翻转面序/UV 顺序，glTF 导出（`export_yup=True`）再转回 Y-up，因此 GLB 内的坐标就是本表的 glTF 空间 |
| 示例原点 | **地面中心**：`x=0, y=0, z=0`；建筑正面（临水立面 / 主入口）朝 **+Z**；主屋脊沿 X 向；地面 `y=0` |
| 套件原点 | 见 §2 每行「轴心 / 拼装」列；立面件统一为**底面中心、背面 z=0、+Z 朝外** |
| 正面/背面 | 示例 root 子节点固定为 `Masonry`（粉墙+石作）、`Roof`（瓦/脊/翘角）、`Timber`（梁柱枋椽板）、`Joinery`（门窗纸/铜件/灯笼/匾旗/布穗）、`Props`（石雕/竹木/陶/水/叶/乌篷） |
| UE5 摆放 | 用 Interchange 导入 `.glb`（Y-up→Z-up 自动转换，root 为 Empty、子节点为按材质分组的 Static Mesh，可整体作为蓝图/PCG 实例）。在关卡里把 Actor 放在**驳岸顶面**高度（示例 `y=0` 即岸顶/街面），绕竖轴 Yaw 让「正面」朝向运河；`Pagoda` 的 0 点即塔基中心地面。若批量生成，直接调用 `assemble_house.build_house(style, **params)` 重拼后导出即可 |
| 水面基准 | 示例本身**不含**水面/地面/相机/灯；`House_A` 的临水挑台台面 y=0.72，`DockGate` 平台 y=1.08。街景预览中水面在 y=−1.75、驳岸压顶 y=0、民居台基顶 y=0.72 → 底层室内地坪高于水面 2.47 m（符合 1.5–2.5 m 的心理预期） |

### 1.1 通用拼装规则（`assemble_house.py` 即按此执行）

1. **台基**：`add_plinth(W, D, Hp=0.72)` → 条石台基 0.72 m，顶面 y=0.72；上沿 4 cm 出挑压顶；湿脚 `M_StoneWet` 0–0.16 m。墙体自 `y=Hp` 起。
2. **墙板**：`wall_plaster_mb` 为 0.14 m 厚板 + 0.055 m 起线 + 3.2 cm 凸边，背面 z=0、正面 z≈0.175；`face_matrix(face, W, D, a, y, out)` 将其贴到四个面。装配取 `out=−0.135` → 批荡面凸出墙线 4 cm，板与板之间留 1–3 cm 暗缝。粉墙 UV 全幅 0→1（雨痕从板顶落下、苔斑在板脚），奇数板左右翻转减少重复。
3. **门窗**：`Window_Frame` / `Door_Frame` 原点在墙面 `out=+0.035`；花格窗插入 `frame origin + (0, 0.16, +0.012)`（洞口 1.30×1.26 m）；`Window_Glow` 替换窗纸（`glow=True`）形成暖窗，约占 1/4–1/3。`Door_Lattice` 原点 `y=门槛上沿 0.12`，与 `Door_Frame` 洞口 1.46×2.26 m 对齐；`Door_Board` 同尺寸可替换。门楣立面：`y = Hp + 门槛高`，`T = Hp + 檐下高`。
4. **梁柱**：圆柱 `Column_Round` 3.0 m 收分（底径 0.35→顶 0.25）+ `Column_Base` 0.26 m 高 → 柱顶 y=3.26；`Beam_Main` 梁高 0.34，梁底压柱顶；`Fang_Lintel` 截面 0.15×0.20，叠在梁上或作檐枋；`Purlin` 直径 0.19，沿屋脊/金步；檐下椽由 `roof_patch(rafters=True)` 自动与瓦垄对齐生成（间距 0.34 m，含封檐板与铜椽头）。
5. **屋顶（`gable_roof`，核心）**：两坡 `roof_patch`（宽 `roof_w`、檐口外挑 `overhang`、坡度 `pitch` 26–29°）→ 檐口在 `(cx, eave_y, cz±half_d)`；屋脊高 `ridge_y = eave_y + half_d·tan(pitch)`。`roof_patch` 生成：板瓦槽（叠瓦阶差）→ 筒瓦垄（逐片搭接的半圆筒）→ 檐口**瓦当圆盘**（浮雕纹）+ **垂尖滴水** → 椽尾/封檐板/铜椽头。屋脊：`roof_ridge_line` 叠瓦基座 + 束腰 + 铜钉 + 搭接筒脊；两端可置 `Ridge_Wenshou` 吻兽（`+X` 朝外，左端 X 镜像）或 `Ridge_End` 卷尾。两侧山面沿边加 `垂脊`。
6. **翘角（`Eave_Corner_Up`）**：原点 = 檐口角点（瓦底），向 `+X/+Z` 象限外展（5 片卷曲瓦翎 + 天鹅颈角脊 + 铜珠 + 卷须）；四角由 `S(±scale, scale, ±scale)` 镜像实例化：前右原样、前左镜像 X、后右镜像 Z、后左镜像 XZ。`House_A/B/C/TeaHouse` 主屋面各 4 个；`House_C/TeaHouse` 的廊棚另 4 个 → **8 翘角**；`House_D` 马头墙不设屋面翘角、门楼 4 翘角 + 2 对吻兽；`Pagoda` 每层 8 个 × 6 层 = **48 翘角**；`DockGate` 三座瓦顶 4+4+4 = **12 翘角**。
7. **马头墙（`MaTouQiang`）**：半幅墙（3.2 m 宽，低端 −X / 高端 +X，三级叠落 [6.32, 7.38, 8.58] m，含瓦顶压檐与脊端起翘）。一栋房每侧山墙用**两片镜像对拼**（低—中—高｜高—中—低，共六级），置于 `x=±W/2`、沿 Z 从 `hall_cz∓halfL` 起铺，厚度居中 0.30 m；屋面宽收进为 `W−0.32`，两端藏入马头墙内。
8. **廊棚 / 露台（`add_arcade`）**：每开间 3.0–3.3 m；柱脚在抬高的石廊台 `y=Hp` 上，柱距沿 X 均分；柱列线 `z = D/2+post_z`；檐口 `(base_y+eave_y, z=D/2+eave_z)`，向 −Z 抬坡 12.8°、坡长 2.2 m；4 只小翘角在廊棚檐口两角。`TeaHouse` 柱身穿过廊檐继续上举至 `y=3.83` 承托二层悬挑露台（深 2.42 m），露台边设 3 段美人靠 + 两端木栏杆。
9. **美人靠**：原点在座面下地面中心，靠背位于 **+Z 临水侧**（外翻 S 曲线天鹅颈 + 11 根曲线靠棂 + 扶手 + 座板），座面向 −Z 退 0.30 m；在露台/挑台外缘 `z = 外沿−0.2` 处并排布置。
10. **十字/层高节奏**：`Hp=0.72`；一层层高 2.85–3.0 m；楼层腰枋带 0.26 m；二层层高 2.45–2.85 m；檐口 `eave_y = 墙顶 + 0.32~0.34`；出檐 0.70–0.86 m；屋面坡度 26–29°。
11. **挂落 / 匾额 / 旗 / 灯笼**：`Gualuo` 原点在顶面（y=0）向下悬 0.54 m；`Plaque_*` 原点底面中心、板背 z=0，按顶环悬挂略前倾 −4~−6°，置于门楣/楼层枋前 0.15–0.30 m；`Flag_*` 原点在挂杆中心，旗面垂 1.30 m；`Lantern_Red` 原点在顶环，垂 1.19 m，自檐下/梁下 0.10–0.16 m 处挂。
12. **命名与节点**：套件 GLB 内为**单节点**（root 节点名 = 文件名，如 `ARCH_Eave_Corner_Up`）；示例 GLB root = 文件名（Empty），子节点固定 5 个（`Masonry` / `Roof` / `Timber` / `Joinery` / `Props`，各自按主要材质合并）。无相机/灯/预览地面。

---

## 2. 套件清单（60 × `kit/ARCH_*.glb`）

> 尺寸 = GLB 审计包围盒 X×Y×Z（m，本地空间）；面数 = 实际 GLB 三角面。全部为**单节点**，root 名 = 文件名。材质代码见 §3。

| # | 文件 | 中文名 · 说明 | 尺寸 X×Y×Z (m) | 三角面 | 材质 | 轴心 / 拼装规则 |
| ---: | --- | --- | --- | ---: | --- | --- |
| 01 | `ARCH_Wall_Plaster_Wide.glb` | **粉墙板·宽** — 粉墙板 3.6×3.2 m，带雨痕/水渍/苔斑/剥落，四周起线脚 | 3.60×3.20×0.17 | 64 | Plaster | 底面中心（板背 z=0，正面 +Z）；厚 0.175 m；UV 全幅贴图，v=1 为墙顶；左右翻转可换纹理变体；拼墙时板间留 2–4 cm 暗缝 |
| 02 | `ARCH_Wall_Plaster_Narrow.glb` | **粉墙板·窄** — 粉墙板 2.2×3.0 m，雨痕+墙脚青苔剥落 | 2.20×3.00×0.17 | 64 | Plaster | 底面中心（板背 z=0，正面 +Z）；用于山墙次间、廊下短墙；镜像 UV 变体 |
| 03 | `ARCH_Wall_Plaster_Tall.glb` | **粉墙板·高** — 粉墙板 2.6×4.2 m，二层/楼阁上层用高板 | 2.60×4.20×0.17 | 64 | Plaster | 底面中心（板背 z=0，正面 +Z）；二层墙身：下沿与楼层枋对齐，上沿接檐枋 |
| 04 | `ARCH_Wall_Dado_Wood.glb` | **木护板·墙裙** — 木护板/墙裙 2.8×1.10 m，三开间镶板+铜钉 | 2.80×1.10×0.12 | 398 | Wood, Plank, WoodFlat, Brass | 底面中心（板背 z=0，正面 +Z）；置于粉墙板前，替代墙脚；上沿可压坐槛/窗台 |
| 05 | `ARCH_MaTouQiang.glb` | **马头墙** — 三级叠落马头墙 3.2×4.55 m，瓦顶压檐、脊端起翘、石线脚 | 4.25×4.94×0.69 | 3396 | Plaster, Stone, RoofTile, RoofDark, TileEnd, Brass | 底面中心，板厚居中，低端 −X / 高端 +X；半幅墙：一栋房山墙用两片镜像对拼（低—中—高 | 高—中—低）；置于 x=±W/2 外皮，盖住屋面山面 |
| 06 | `ARCH_Plinth_Stone.glb` | **石基座** — 条石台基段 3.0×0.72 m，压顶石+湿脚+镶板凹槽 | 3.10×0.72×0.56 | 108 | Stone, StoneWet | 底面中心，长沿 X，正面 +Z，厚居中；沿房基四面围合；转角处两根段交叠 0.08 m 即可 |
| 07 | `ARCH_QuayWall.glb` | **石驳岸段** — 石驳岸 4.0×2.3 m：条石墙身、湿苔水位线、压顶石板、系船铁环 | 4.00×2.30×0.83 | 300 | Stone, StoneWet, Iron | 底面中心，长沿 X，正面 +Z = 临水面；岸顶 y=2.30 与街道地面齐；临水面向 +Z 摆放；常水位约 y=0.55–0.75 |
| 08 | `ARCH_Column_Round.glb` | **圆柱** — 圆柱带收分与微鼓（entasis），高 3.0 m，直径 0.35→0.25 m | 0.35×3.00×0.34 | 336 | Wood, WoodFlat | 柱脚底面中心；+Y 向上；立面上柱距 2.6–3.4 m；柱脚坐柱础顶面 y=0.26；柱顶接檐枋/梁底 |
| 09 | `ARCH_Column_Base.glb` | **柱础** — 石柱础：方墩+鼓形莲瓣，0.46×0.46×0.26 m | 0.52×0.26×0.51 | 630 | Stone | 底面中心；柱础顶 y=0.26 = 圆柱原点；可沉入台基面 2 cm |
| 10 | `ARCH_Beam_Main.glb` | **主梁** — 胡桃木主梁 3.0 m，倒角、中央雕花匾心+铜钉 | 3.00×0.34×0.30 | 268 | Wood, WoodFlat, Brass | 底面中心，长沿 X，截面 0.24×0.34；梁底 y 对齐柱顶；梁端各搭 0.15 m 进墙/柱 |
| 11 | `ARCH_Fang_Lintel.glb` | **额枋** — 额枋/穿枋 2.4 m，卷云端头+铜钉 | 2.40×0.20×0.22 | 468 | Wood, WoodFlat, Brass | 底面中心，长沿 X，截面 0.15×0.20；檐下横枋，压在柱头之上；可叠两层 |
| 12 | `ARCH_Purlin.glb` | **檩条** — 圆檩 3.0 m，直径 0.19 m，带铜箍 | 3.00×0.21×0.21 | 144 | Wood, Brass | 轴线底面中心（y=0 为檩底），长沿 X；沿屋脊/金步横贯，置于梁头之上；默认直径 0.19 m |
| 13 | `ARCH_Rafter.glb` | **椽条** — 椽条 1.5 m，方截面 0.075×0.09 收分；+Z 为下坡方向 | 0.07×0.09×1.50 | 28 | Wood | 粗端（上端）中心，沿 +Z 伸出 1.5 m；屋面下密排，间距 0.30–0.34 m；绕 X 轴俯仰匹配屋面坡度 |
| 14 | `ARCH_Eave_Rafter_Set.glb` | **檐下椽木段** — 檐下木构 1.84 m 段：6 根椽尾+封檐板+铜椽头 | 1.84×0.20×0.89 | 368 | Wood, WoodFlat, Brass | 檐口线中心（y=0 为瓦底），木构向下悬于 y<0；挂在瓦面段檐口下；x 对齐瓦垄，z 向上坡延伸 0.66 m |
| 15 | `ARCH_FloorPlank.glb` | **木地板条** — 木地板条 2.4×0.18×0.05 m，倒角+铁钉 | 2.40×0.06×0.18 | 124 | Wood, Iron | 底面中心，长沿 X；并排铺板，板缝 8–12 mm；或直接改用整片 M_Plank 面 |
| 16 | `ARCH_Stair_Wood.glb` | **木楼梯** — 木楼梯 1.2 m 宽，4 级踏面+斜梁，净升高 0.82 m | 1.21×1.13×1.39 | 208 | Wood, Plank, WoodFlat | 地面中心，低端 +Z，向 −Z 上行；楼梯栏杆可另配 Railing_Wood；楼板开洞宽 1.3 m |
| 17 | `ARCH_Steps_Stone.glb` | **石台阶** — 石台阶 3.0 m 宽，5 级，升高 0.95 m，垂带石+踏步鼻 | 3.30×1.21×1.75 | 176 | Stone | 地面中心，低端 +Z，向 −Z 上行；正面接台基/门槛；顶部 y=0.95 与室内地坪齐 |
| 18 | `ARCH_Railing_Wood.glb` | **木栏杆** — 木栏杆 2.4 m 长×0.98 m 高：三道望柱、扶手、裙板竖棂、回纹托角 | 2.44×1.00×0.13 | 600 | Wood, WoodFlat | 地面中心，长沿 X，正面 +Z；临水挑台/露台边；望柱中心距 1.2 m 可无缝续接 |
| 19 | `ARCH_Railing_Meirenkao.glb` | **美人靠** — 美人靠/鹅颈椅 2.2 m：外翻天鹅颈靠背、11 根曲线靠棂、扶手、座板 | 2.15×1.16×0.85 | 1564 | Wood, Plank, WoodFlat, Brass | 地面中心，长沿 X，靠背在 +Z 临水侧，座面向 −Z 退 0.3 m；阳台/廊棚外缘；靠背顶 y≈1.11；从水面看形成标志性外翻剪影 |
| 20 | `ARCH_Bracket_Dougong.glb` | **斗拱** — 简化三层斗拱 0.92×0.92×0.56 m，承檐/挑檐用 | 0.98×0.56×0.92 | 232 | Stone, Wood, WoodFlat | 底面中心；柱头/檐下转角；置于檐枋下，上承挑檐檩 |
| 21 | `ARCH_Door_Frame.glb` | **门框** — 门框 1.72×2.74 m：门柱、门楣雕花、门罩、石门槛 | 1.84×2.74×0.34 | 228 | Stone, Wood, WoodFlat, Brass | 底面中心，墙面 z=0，+Z 朝外；洞口 1.46×2.26 m；门扇/格子门原点放在 (0, 0.12, +0.02)，与其洞口对齐 |
| 22 | `ARCH_Door_Board.glb` | **板门** — 对开板门 1.46×2.26 m：竖板、抹头、铁门钉、黄铜门环 | 1.44×2.26×0.14 | 1924 | Wood, Plank, WoodFlat, Brass, Iron | 底面中心，z=0 为门扇平面，+Z 朝外；嵌入 Door_Frame；可作为侧门/后门关闭状态 |
| 23 | `ARCH_Door_Lattice.glb` | **格子门** — 对开格子门 1.46×2.26 m：上部 4×6 格棂+窗纸、腰板、铜环；可选发光窗纸 | 1.46×2.26×0.15 | 1524 | Wood, Plank, WoodFlat, Brass, WindowPaper | 底面中心，z=0 为门扇平面，+Z 朝外；商家门面；assemble_house 可传 glow=True 替换为暖光窗纸 |
| 24 | `ARCH_Window_Frame.glb` | **窗框** — 木窗框 1.62×1.64 m：抱框、窗楣、窗台、雕花裙板；洞口 1.30×1.26 m | 1.68×1.64×0.37 | 236 | Wood, WoodFlat, Brass | 底面中心，墙面 z=0，+Z 朝外；洞底 y=0.16；花格窗/百叶/发光窗纸原点放在 (0, 0.16, +0.01) |
| 25 | `ARCH_Window_Lattice_Ice.glb` | **花格窗棂·冰裂纹** — 冰裂纹花格窗棂 1.30×1.26 m（Voronoi 几何木条）+窗纸 | 1.30×1.26×0.10 | 842 | Wood, WoodFlat, Brass, WindowPaper | 底面中心，z=0 为窗纸，+Z 朝外；嵌入 Window_Frame 洞口；每扇随机种子不同 |
| 26 | `ARCH_Window_Lattice_Hui.glb` | **花格窗棂·回纹** — 回纹花格窗棂 1.30×1.26 m（3×3 回字套方）+窗纸 | 1.30×1.26×0.10 | 1682 | Wood, WoodFlat, Brass, WindowPaper | 底面中心，z=0 为窗纸，+Z 朝外；堂屋/正立面主窗 |
| 27 | `ARCH_Window_Lattice_Haitang.glb` | **花格窗棂·海棠** — 海棠纹花格窗棂 1.30×1.26 m（3×3 海棠圆环+菱形节点）+窗纸 | 1.30×1.26×0.10 | 1682 | Wood, WoodFlat, Brass, WindowPaper | 底面中心，z=0 为窗纸，+Z 朝外；茶肆/闺阁窗 |
| 28 | `ARCH_Window_Lattice_Wan.glb` | **花格窗棂·万字** — 万字纹花格窗棂 1.30×1.26 m（3×3 卍字+步步锦角花）+窗纸 | 1.30×1.26×0.10 | 1466 | Wood, WoodFlat, Brass, WindowPaper | 底面中心，z=0 为窗纸，+Z 朝外；二层窗/廊窗 |
| 29 | `ARCH_Window_Shutter.glb` | **窗板·百叶** — 对开百叶窗板 1.30×1.26 m，斜面木百叶、铜铰链、拉环 | 1.31×1.26×0.11 | 624 | Wood, Plank, WoodFlat, Brass | 底面中心，z=0 为窗扇平面，+Z 朝外；嵌入 Window_Frame；关闭状态；可临水立面下层使用 |
| 30 | `ARCH_Window_Glow.glb` | **暖光窗纸片** — 暖光窗纸插片 1.30×1.26 m（自发光），叠在花格窗纸前 8 mm | 1.30×1.26×0.03 | 50 | WoodFlat, WindowGlow | 底面中心，+Z 朝外；放在花格窗原点 z+0.008；用于少量亮暖窗（最终场景里约占 1/4） |
| 31 | `ARCH_Gualuo.glb` | **挂落** — 挂落 2.4×0.54 m：回纹镂空木花格、垂珠、铜圆饰 | 2.40×0.69×0.09 | 928 | Wood, WoodFlat, Brass | 顶面中心（y=0），向下悬垂；挂于檐枋/廊梁下；底 y≈−0.54 |
| 32 | `ARCH_Roof_Walung.glb` | **瓦垄单元** — 瓦垄 0.92 m 宽×1.2 m 坡长：2 板瓦槽+3 筒瓦垄+檐口瓦当/滴水 | 1.15×0.40×1.30 | 392 | RoofTile, RoofDark, TileEnd | 檐口中心（z=0 檐口，+Z 上坡，+Y 法向）；沿坡向 z、面宽 x 平铺；每 0.92 m 一节；装配器直接用 roof_patch 生成整坡 |
| 33 | `ARCH_Roof_TileBed.glb` | **板瓦瓦面段** — 板瓦瓦面段 1.84×1.2 m：4 道板瓦槽+叠瓦阶差+檐口滴水 | 1.84×0.19×1.30 | 290 | RoofTile, RoofDark | 檐口中心（z=0 檐口，+Z 上坡，+Y 法向）；筒瓦垄另配；用于低等级屋面/雨棚 |
| 34 | `ARCH_Roof_EaveEnd.glb` | **檐口瓦当滴水段** — 檐口段 0.92 m：3 个浮雕瓦当+2 个垂尖滴水+筒瓦头 | 1.15×0.40×0.34 | 296 | RoofTile, RoofDark, TileEnd | 檐口中心（z=0 檐口，+Z 上坡，+Y 法向）；可独立做檐口修补件；装配器已内置同款 eave_detail |
| 35 | `ARCH_Eave_Corner_Up.glb` | **翘角·飞檐角** — 翘角 1.0×1.1×1.0 m：5 片卷曲瓦翎+天鹅颈脊角+铜珠+卷须；镜像出四角 | 1.11×1.30×1.11 | 942 | RoofTile, RoofDark, Brass | 屋面檐角交点（瓦底），向 +X/+Z 象限外展；四角各一（前右原样；前左镜像 X；后右镜像 Z；后左镜像 XZ）；每栋 4–8 个；宝塔每层 8 个 |
| 36 | `ARCH_Ridge_Main.glb` | **正脊段** — 正脊 2.4 m 段：叠瓦基座+束腰+铜钉+搭接筒脊，可续接 | 2.44×0.31×0.28 | 653 | RoofTile, RoofDark, TileEnd | 底面中心，长沿 X，y=0 落在屋脊瓦面顶；放在两坡交汇脊线，每段 2.4 m；两端配 Ridge_End 或 Ridge_Wenshou |
| 37 | `ARCH_Ridge_Hip.glb` | **垂脊段** — 垂脊 1.6 m 段：叠瓦+筒脊+瓦当端头 | 0.21×0.25×1.62 | 551 | RoofTile, RoofDark, TileEnd | 上端底面中心，沿 +Z 下坡 1.6 m；硬山山面压边 / 歇山、塔檐戗脊；沿坡线俯仰摆放 |
| 38 | `ARCH_Ridge_End.glb` | **脊端起翘** — 脊端起翘 0.95 m：卷尾、三片翼翎、铜珠、小卷须 | 1.06×1.42×0.24 | 338 | RoofDark, Brass | 内端底面中心，+X 为向外挑出方向；正脊两端各一（右端原样、左端镜像 X）；廊棚/小屋顶可用 scale 0.7 |
| 39 | `ARCH_Ridge_Wenshou.glb` | **吻兽·鸱吻** — 吻兽 0.62×0.34×1.36 m：鱼龙身、龙首、铜眼金角、背鳍、卷尾衔珠 | 1.28×1.32×0.45 | 1636 | RoofTile, RoofDark, TileEnd, Brass, Iron | 底面中心，+X 朝屋脊外端，龙首朝 −X（脊心）；大宅/茶肆/门楼正脊两端，压在 Ridge_Main 上；可缩放 0.75–1.0 |
| 40 | `ARCH_Pagoda_Finial.glb` | **宝顶·塔刹** — 塔刹 2.5 m：莲座、6 重相轮、宝珠、火焰尖；铜+青瓦 | 0.86×2.52×0.80 | 2522 | RoofTile, RoofDark, Brass | 底面中心；宝塔顶层屋面中心；Pagoda.glb 已内置 |
| 41 | `ARCH_Awning_Frame.glb` | **廊棚架** — 廊棚架 3.0 m 开间：2 圆柱石础、主梁、檩、斜撑、8 椽、封檐板；上覆瓦坡 | 3.10×3.07×2.38 | 1152 | Stone, Wood, WoodFlat, Brass | 底面中心（墙线 z=0），外挑至 z=2.15；y=0 为街面；临水廊棚/茶肆外摆；每 3.0 m 一开间；瓦坡：檐口 (0, 2.52, 2.15) 向 −Z 上坡 2.2 m、坡度 12.8° |
| 42 | `ARCH_RainBoard.glb` | **挡雨板** — 挡雨板/雨搭 1.8 m 宽：木板坡面、木压条、卷云托、滴水边 | 1.84×0.35×0.71 | 308 | Wood, Plank | 墙顶中心（y=0, z=0），向 +Z 下斜 0.24 m；门窗上方挡雨；挂在墙面 z 前 0.05–0.1 m |
| 43 | `ARCH_Lantern_Red.glb` | **红灯笼** — 红灯笼：灯笼绢花纹+发光、8 根铜肋、鎏金上下盖、红穗，Φ0.48×1.2 m | 0.48×1.21×0.48 | 1746 | Brass, Lantern, FabricRed | 顶部挂环（y=0），向下悬挂至 y≈−1.19；檐下/廊棚梁下；自发光强度 2.6；桥头/码头成串挂 |
| 44 | `ARCH_LanternPost.glb` | **灯笼柱** — 灯笼柱 3.2 m：石础方柱、小瓦顶、卷云挑臂、挂一盏红灯笼 | 0.60×3.23×1.24 | 2014 | Stone, Wood, WoodFlat, RoofDark, Brass, Lantern, FabricRed | 底面中心，挑臂与灯笼朝 +Z；码头/桥头/店前；沿河每 6–8 m 一根 |
| 45 | `ARCH_Plaque_Tea.glb` | **匾额·枫桥茶肆** — 匾额 2.08×0.70 m：黑漆描金楷书「枫桥茶肆」、朱印、木框铜钉 | 2.09×0.77×0.18 | 622 | Wood, WoodFlat, Brass, 匾_Tea | 底面中心、板背 z=0，+Z 朝外；挂于门楣上方，略前倾 6–10°；两端铜环可加挂链 |
| 46 | `ARCH_Plaque_Wine.glb` | **匾额·柳浪酒家** — 匾额 2.08×0.70 m：黑漆描金楷书「柳浪酒家」、朱印 | 2.09×0.77×0.18 | 622 | Wood, WoodFlat, Brass, 匾_Wine | 底面中心、板背 z=0，+Z 朝外；商住楼一层门楣 |
| 47 | `ARCH_Plaque_Zhenhe.glb` | **匾额·枕河人家** — 匾额 2.08×0.70 m：黑漆描金楷书「枕河人家」、朱印 | 2.09×0.77×0.18 | 622 | Wood, WoodFlat, Brass, 匾_Zhenhe | 底面中心、板背 z=0，+Z 朝外；临水民居/大宅门楼 |
| 48 | `ARCH_Plaque_Dock.glb` | **匾额·枫桥码头** — 匾额 2.16×0.72 m：黑漆描金楷书「枫桥码头」、朱印 | 2.17×0.79×0.18 | 622 | Wood, WoodFlat, Brass, 匾_Dock | 底面中心、板背 z=0，+Z 朝外；码头门楼明间檐下 |
| 49 | `ARCH_Plaque_Tongji.glb` | **匾额·通济** — 匾额 1.38×0.74 m：黑漆描金楷书「通济」、朱印 | 1.37×0.83×0.18 | 622 | Wood, WoodFlat, Brass, 匾_Tongji | 底面中心、板背 z=0，+Z 朝外；码头门楼次间/桥亭匾 |
| 50 | `ARCH_Flag_Wine.glb` | **酒旗·柳浪** — 酒旗 0.62×1.24 m：赭红布招、燕尾裁边、大字「酒」+「柳浪」、木挑杆铜头红穗 | 1.02×1.32×0.08 | 472 | Wood, Brass, 旗_Wine, FabricRed | 挂杆中心（y=0），旗面垂至 y≈−1.30；杆沿 X 展 0.88 m；自檐下/廊棚梁外挑挂杆处垂下，略向街心；可在旗杆下系一根斜拉绳 |
| 51 | `ARCH_Flag_Tea.glb` | **布招·枫桥** — 茶旗 0.62×1.24 m：黛绿布招、燕尾裁边、大字「茶」+「枫桥」、木挑杆铜头红穗 | 1.02×1.32×0.08 | 472 | Wood, Brass, 旗_Tea, FabricRed | 挂杆中心（y=0），旗面垂至 y≈−1.30；茶肆侧招；与灯笼错位悬挂 |
| 52 | `ARCH_StoneLion.glb` | **石狮** — 石狮 0.82×1.00×1.36 m：蹲坐守门狮、卷鬃、铜铃、须弥座 | 0.85×1.36×0.97 | 4050 | Stone, RoofDark, Brass, StoneSculpt | 底面中心，面向 +Z；码头门楼/大宅门前成对，左右镜像 X；放在门柱前 0.6 m |
| 53 | `ARCH_StoneDrum.glb` | **抱鼓石** — 抱鼓石 0.60×0.64×0.92 m：鼓面同心环+卷云座 | 0.83×0.82×0.64 | 1136 | Stone, StoneSculpt | 底面中心，鼓面朝 +Z；门框两侧（或门枕石位置）；可镜像 |
| 54 | `ARCH_Bollard.glb` | **系缆桩** — 系缆桩 0.46×0.44×0.86 m：石桩+3 圈麻绳+垂地绳尾 | 0.89×0.86×0.60 | 1272 | StoneSculpt, Rope | 底面中心；码头/驳岸压顶石上，每 3–4 m 一根；绳尾可朝岸内侧 |
| 55 | `ARCH_DockSteps.glb` | **码头踏步** — 码头踏步 2.56×2.3×1.1 m：6 级宽石阶、垂带石、湿苔踢面 | 2.78×1.51×2.35 | 296 | Stone, StoneWet | 地面中心，低端 +Z，向 −Z 上行；低端伸入水中（水线以下可再降 0.3 m）；顶部接驳岸/平台 |
| 56 | `ARCH_WaterVat.glb` | **水缸·睡莲** — 水缸 0.74×0.80 m：酱釉陶缸、水面、3 片荷叶+花苞 | 0.74×1.02×0.73 | 726 | Vat, Leaf, Lotus, Water | 底面中心；墙角/廊下/码头平台；可作门前消防缸 |
| 57 | `ARCH_BambooTray.glb` | **竹匾** — 竹匾 Φ0.78 m，斜倚墙面：编织竹面+竹圈+竹篾筋 | 0.80×0.87×0.39 | 794 | WoodFlat, Bamboo | 底面中心，匾面斜朝 +Z；靠墙斜放（需背靠墙面/台基）；晒茶/晒鱼干用 |
| 58 | `ARCH_FlowerPot.glb` | **花盆·黄杨球** — 陶花盆+修剪黄杨球 0.60×0.60×0.98 m | 0.63×0.96×0.62 | 836 | Wood, Clay, Leaf, Soil | 底面中心；门旁/窗下对称摆放；可随机缩放到 0.8–1.1 |
| 59 | `ARCH_LaundryRack.glb` | **晾衣杆** — 晾衣杆 2.3×0.9×1.8 m：竹 A 字架、竹竿、三幅垂布 | 2.32×1.77×0.86 | 744 | Bamboo, Rope, FabricRed, FabricCream, FabricBlue | 底面中心，竿沿 X；后院/廊棚尽头/二楼窗外；不挡主立面 |
| 60 | `ARCH_WupengBoat.glb` | **乌篷小船** — 乌篷船 4.2×1.2×0.8 m：放样船壳、黑篷+竹肋、艄橹、船头小灯 | 4.98×1.30×1.40 | 2174 | Wood, Plank, WoodFlat, Brass, Iron, Lantern, Bamboo, BlackCanopy | 水线中心（y=0 为水面），船长沿 X，船头 +X；停靠驳岸/码头；水线 y=0 与场景水面齐；也可镜像 |

### 2.1 套件分类速查（60 件覆盖用户点名清单）

| 类别 | 件数 | 部件 |
| --- | ---: | --- |
| 墙体 | 7 | `Wall_Plaster_Wide`、`Wall_Plaster_Narrow`、`Wall_Plaster_Tall`、`Wall_Dado_Wood`、`MaTouQiang`、`Plinth_Stone`、`QuayWall` |
| 木构 | 13 | `Column_Round`、`Column_Base`、`Beam_Main`、`Fang_Lintel`、`Purlin`、`Rafter`、`Eave_Rafter_Set`、`FloorPlank`、`Stair_Wood`、`Steps_Stone`、`Railing_Wood`、`Railing_Meirenkao`、`Bracket_Dougong` |
| 门窗 | 11 | `Door_Frame`、`Door_Board`、`Door_Lattice`、`Window_Frame`、`Window_Lattice_Ice`、`Window_Lattice_Hui`、`Window_Lattice_Haitang`、`Window_Lattice_Wan`、`Window_Shutter`、`Window_Glow`、`Gualuo` |
| 屋顶 | 11 | `Roof_Walung`、`Roof_TileBed`、`Roof_EaveEnd`、`Eave_Corner_Up`、`Ridge_Main`、`Ridge_Hip`、`Ridge_End`、`Ridge_Wenshou`、`Pagoda_Finial`、`Awning_Frame`、`RainBoard` |
| 灯笼 | 2 | `Lantern_Red`、`LanternPost` |
| 招牌 | 7 | `Plaque_Tea`、`Plaque_Wine`、`Plaque_Zhenhe`、`Plaque_Dock`、`Plaque_Tongji`、`Flag_Wine`、`Flag_Tea` |
| 石作 | 2 | `StoneLion`、`StoneDrum` |
| 码头 | 2 | `Bollard`、`DockSteps` |
| 点缀 | 5 | `WaterVat`、`BambooTray`、`FlowerPot`、`LaundryRack`、`WupengBoat` |

- 点名逐项对照：**柱（带收分）/柱础** = `Column_Round` / `Column_Base`；**枋/梁/檩/椽条** = `Fang_Lintel` / `Beam_Main` / `Purlin` / `Rafter`（+`Eave_Rafter_Set`）；**木板条** = `FloorPlank`；**楼梯/台阶** = `Stair_Wood` / `Steps_Stone`；**栏杆含美人靠** = `Railing_Wood` / `Railing_Meirenkao`；**粉墙板多种宽高+雨痕水渍斑驳** = `Wall_Plaster_Wide/Narrow/Tall`；**墙裙/木护板** = `Wall_Dado_Wood`；**马头墙** = `MaTouQiang`；**石基座** = `Plinth_Stone`（+`QuayWall`）；**门框+板门/格子门+铜环** = `Door_Frame` / `Door_Board` / `Door_Lattice`；**窗框** = `Window_Frame`；**花格窗棂 4 种** = `Window_Lattice_Ice/Hui/Haitang/Wan`；**窗板/百叶** = `Window_Shutter`；**挂落** = `Gualuo`；**瓦垄/板瓦/筒瓦** = `Roof_Walung` / `Roof_TileBed`；**正脊/垂脊/檐口瓦当滴水** = `Ridge_Main` / `Ridge_Hip` / `Roof_EaveEnd`；**翘角** = `Eave_Corner_Up`（每栋 4–8 个镜像实例，见 §1 第 6 条）；**吻兽/宝顶** = `Ridge_Wenshou` / `Pagoda_Finial`；**椽子/檐下木构** = `Eave_Rafter_Set`；**挡雨板** = `RainBoard`；**廊棚架** = `Awning_Frame`（装配器 `add_arcade` 以同规则多开间连做）；**石阶/码头踏步** = `DockSteps`；**系缆桩** = `Bollard`；**石狮/石鼓** = `StoneLion` / `StoneDrum`；**花盆/水缸/竹匾/晾衣杆/乌篷小船** = `FlowerPot` / `WaterVat` / `BambooTray` / `LaundryRack` / `WupengBoat`；**灯笼/灯笼柱** = `Lantern_Red` / `LanternPost`；**匾额 5 + 酒旗/布招 2** = `Plaque_Tea(Wine/Zhenhe/Dock/Tongji)` / `Flag_Wine` / `Flag_Tea`；**斗拱** = `Bracket_Dougong`。

---

## 3. 材质与贴图清单（GLB 内嵌 PBR）

| 材质名 | BaseColor | Normal (OpenGL +Y) | Emissive | 用途 | 来源 / 许可 |
| --- | --- | --- | --- | --- | --- |
| `M_Plaster` | `plaster_base.jpg` | `plaster_normal.jpg` | — | 粉墙（雨痕/水渍/苔斑/剥落，全幅非平铺，每板 0→1） | Poly Haven worn_mossy_plasterwall + white_plaster_02（CC0） |
| `M_Wood` | `wood_base.jpg` | `wood_normal.jpg` | — | 胡桃/深栗色梁柱木纹（沿 V 方向顺纹） | Poly Haven brown_planks_03 单板裁切重调色（CC0） |
| `M_Plank` | `plank_base.jpg` | `plank_normal.jpg` | — | 暖褐木板（带板缝）: 门板/地板/百叶/小木作 | Poly Haven brown_planks_03（CC0） |
| `M_Stone` | `stone_base.jpg` | `stone_normal.jpg` | — | 青灰条石/毛石（台基、石阶、石驳岸） | Poly Haven castle_wall_slates（CC0） |
| `M_StoneWet` | `stone_wet_base.jpg` | `stone_normal.jpg` | — | 水线湿苔青石（较暗、粗糙度 0.46） | 同上 stone_base 派生的湿苔版本 |
| `M_RoofTile` | `roof_base.jpg` | `roof_normal.jpg` | — | 青灰陶瓦（微斑驳+苔点，可平铺） | 程序化 FFT 噪声，参照 ambientCG RoofingTiles015A 色板 |
| `M_TileEnd` | `wadang_base.jpg` | `—` | — | 瓦当浮雕圆盘/脊饰/圆饰 | 程序化浮雕纹样 |
| `M_Bamboo` | `bamboo_base.jpg` | `—` | — | 竹编（竹匾/乌篷竹肋/晾衣杆） | Poly Haven bamboo_wall（CC0） |
| `M_Lantern` | `lantern_base.jpg` | `—` | lantern_base.jpg（强度 2.6） | 灯笼绢（提花织纹+烛光渐变+金箍+竖肋） | Poly Haven quatrefoil_jacquard_fabric + 程序化渐变（CC0+原创） |
| `M_WindowGlow` | `window_glow.jpg` | `—` | window_glow.jpg（强度 2.2） | 暖黄窗纸（中心暖、边缘暗） | 程序化宣纸纤维 |
| `M_WindowPaper` | `window_paper.jpg` | `—` | — | 未点亮的米色窗纸 | 程序化宣纸纤维 |
| `M_WoodFlat` | `—（纯色）` | `—` | — | 深胡桃色纯色木（花格、镶边、小构件） | 程序化纯色 |
| `M_RoofDark` | `—（纯色）` | `—` | — | 深青灰（瓦底、脊座、檐下、屋脊基座） | 程序化纯色 |
| `M_StoneSculpt` | `—（纯色）` | `—` | — | 雕石（石狮、系缆桩） | 程序化纯色 |
| `M_Brass` | `—（纯色，金属 0.92）` | `—` | — | 鎏金黄铜（门环、铜钉、宝顶、檐角珠） | 程序化 PBR |
| `M_Iron` | `—（纯色，金属 0.70）` | `—` | — | 熟铁（门钉、铁环、铆钉） | 程序化 PBR |
| `M_FabricRed / M_FabricCream / M_FabricBlue` | `—（纯色）` | `—` | — | 布料（穗子、晾晒布） | 程序化纯色 |
| `M_Rope` | `—（纯色）` | `—` | — | 麻绳 | 程序化纯色 |
| `M_Clay / M_Vat / M_Soil / M_Leaf / M_Lotus / M_Water / M_BlackCanopy` | `—（纯色）` | `—` | — | 花盆陶 / 酱釉水缸 / 盆土 / 黄杨叶 / 荷瓣 / 缸水面 / 乌篷黑布 | 程序化纯色 |
| `M_Plaque_Tea / Wine / Zhenhe / Dock / Tongji` | `plaque_*.jpg` | `—` | — | 黑漆描金楷书匾额（含朱印、金边、漆面纹理） | 原创书法（simkai.ttf 光栅化） |
| `M_Flag_Wine / M_Flag_Tea` | `flag_wine.jpg / flag_tea.jpg` | `—` | — | 酒旗/茶旗布面（燕尾裁边为几何） | 原创书法 + Poly Haven cotton_jersey 织纹（CC0） |

- **贴图规格**：`textures/1024/` 为 Cycles 预览用全尺寸；`textures/glb/` 用于示例 GLB — 关键底色 `plaster_base` / `stone_base` / `wood_base` / `roof_base` 与 5 张匾额保持 1024 级，其余法线/辅助贴图 512，JPEG 质量 86–90（示例单文件 3.3–5.8 MB）。`textures/512/` 用于套件 GLB（全部 ≤512）。
- **法线约定**：glTF/Blender 使用 OpenGL (+Y up)。Poly Haven 的 `nor_dx`（DirectX）在 `make_textures.py` 中翻转 G 通道后写入；程序化法线由高度场求导生成（OpenGL）。**若在 UE 里替换回原始 DX 法线需勾 Flip Green Channel**。
- **共享材质**：套件 60 个 GLB 共用同一套材质名（`M_*`），示例同样；不同 GLB 间可直接用 UE 的材质实例合并/替换（同名的 `M_Plaster` 等）。
- **每件 GLB 的材质/贴图**：见 `glb_report.json` 的 `materials` / `images` 字段（按文件列出内嵌贴图名、字节数、mime）。

---

## 4. 组装示例 GLB 清单（7 × `examples/*.glb`）

| 示例 | 中文名 | 尺寸 X×Y×Z (m) | 三角面 | 体积 | 节点 | 屋脊 / 最高 | 翘角 | 匾额 / 旗 |
| --- | --- | --- | ---: | ---: | --- | --- | ---: | --- |
| **House_A** | 单层临水民居 | 10.94×7.38×10.96 | 49637 | 4.30 MB | Joinery + Masonry + Props + Roof + Timber | 6.09 / 6.64 m | 4 | 枕河人家 |
| **House_B** | 二层临水民居 | 12.14×10.30×9.76 | 68698 | 5.32 MB | Joinery + Masonry + Props + Roof + Timber | 9.01 / 9.91 m | 4 | 枕河人家 |
| **House_C** | 商住两用带廊棚 | 12.91×10.13×11.61 | 76134 | 5.81 MB | Joinery + Masonry + Props + Roof + Timber | 8.87 / 9.77 m | 8 | 柳浪酒家、酒旗 |
| **House_D** | 白墙黛瓦·马头墙大宅 | 11.55×9.77×13.85 | 79058 | 5.61 MB | Joinery + Masonry + Props + Roof + Timber | 8.41 / 9.00 m | 4 | 枕河人家 |
| **TeaHouse** | 枕河茶肆 | 12.74×10.24×11.91 | 74476 | 5.72 MB | Joinery + Masonry + Props + Roof + Timber | 9.03 / 9.93 m | 8 | 枫桥茶肆、茶旗 |
| **Pagoda** | 六层八角砖木宝塔 | 9.50×22.85×11.41 | 107443 | 7.34 MB | Joinery + Masonry + Props + Roof + Timber | 20.69 / 22.79 m | 48 | — |
| **DockGate** | 枫桥码头门楼组合 | 11.70×7.24×6.17 | 52675 | 3.63 MB | Joinery + Masonry + Props + Roof + Timber | 6.10 / 7.05 m | 12 | 枫桥码头、通济 |

> 尺寸为 GLB 全包围盒（含出檐/挑台/石阶/灯笼柱等）。「屋脊 / 最高」= 主屋脊瓦面顶高 / 包含吻兽、脊饰、塔刹等最高点；均以示例地面 y=0 起算。占地尺度（主体）：House_A 8.4×6.2 m；House_B 9.6×6.6 m；House_C 10.4×6.8 m；House_D 10.6×8.1 m（正厅 5.4 m 深 + 前院）；TeaHouse 10.2×7.0 m；Pagoda 底层外径约 8.3 m；DockGate 平台 11.6×3.6 m。

### 4.1 `House_A.glb` — 单层临水民居

- **风格**：single-storey waterside house ｜ **层数**：1 ｜ **翘角**：4 ｜ **root 原点**：地面中心 `(0,0,0)`，正面 +Z
- **说明**：粉墙黛瓦单层临水民居：三开间门面、格子门、木挑台+美人靠、四角起翘+吻兽、临水踏步。
- **拼装备注**：临水挑台自 z=+D/2 外挑 2.35 m，台面 y=0.72；正面朝 +Z；总宽 9.5 m（含屋面出檐），主体 8.4×6.2 m。
- **包围盒**：min `[-5.47, -0.059, -4.538]` → max `[5.47, 7.318, 6.421]`（X×Y×Z = 10.94×7.38×10.96 m）；**面数** 49637；**文件** 4.30 MB；**子节点**：Joinery / Masonry / Props / Roof / Timber。

```text
(root) House_A
  ├─ Joinery — 9.3k tris
  ├─ Masonry — 1.2k tris
  ├─ Props — 3.1k tris
  ├─ Roof — 20.5k tris
  ├─ Timber — 15.5k tris
```

### 4.2 `House_B.glb` — 二层临水民居

- **风格**：two-storey waterside house with overhanging balcony ｜ **层数**：2 ｜ **翘角**：4 ｜ **root 原点**：地面中心 `(0,0,0)`，正面 +Z
- **说明**：二层临水民居：底层退廊+圆柱、二层挑台悬挑、美人靠沿河布置、四角飞檐与吻兽。
- **拼装备注**：底层前墙退进 0.90 m 形成檐廊；二层挑台外挑 0.66 m；上层墙在 z=+D/2；正面朝 +Z。
- **包围盒**：min `[-6.07, -0.062, -4.878]` → max `[6.07, 10.236, 4.878]`（X×Y×Z = 12.14×10.30×9.76 m）；**面数** 68698；**文件** 5.32 MB；**子节点**：Joinery / Masonry / Props / Roof / Timber。

```text
(root) House_B
  ├─ Joinery — 15.9k tris
  ├─ Masonry — 1.7k tris
  ├─ Props — 3.1k tris
  ├─ Roof — 21.8k tris
  ├─ Timber — 26.2k tris
```

### 4.3 `House_C.glb` — 商住两用带廊棚

- **风格**：shop-house with full-width covered arcade (廊棚) ｜ **层数**：2 ｜ **翘角**：8 ｜ **root 原点**：地面中心 `(0,0,0)`，正面 +Z
- **说明**：商住两用楼：一层三开格子门面、抬高石廊台+三开间瓦顶廊棚（4 翘角）、二层花格窗、主屋顶 4 翘角+吻兽、酒旗灯笼。
- **拼装备注**：廊棚台面 y=0.72，外挑至 z=D/2+2.42；廊棚瓦顶檐口 y=3.22；正面 +Z；全宽 11.5 m（含出檐）。
- **包围盒**：min `[-6.453, -0.059, -4.822]` → max `[6.453, 10.074, 6.791]`（X×Y×Z = 12.91×10.13×11.61 m）；**面数** 76134；**文件** 5.81 MB；**子节点**：Joinery / Masonry / Props / Roof / Timber。

```text
(root) House_C
  ├─ Joinery — 19.6k tris
  ├─ Masonry — 2.4k tris
  ├─ Props — 3.1k tris
  ├─ Roof — 27.4k tris
  ├─ Timber — 23.7k tris
```

### 4.4 `House_D.glb` — 白墙黛瓦·马头墙大宅

- **风格**：walled courtyard mansion with stepped 马头墙 and gatehouse ｜ **层数**：2 ｜ **翘角**：4 ｜ **root 原点**：地面中心 `(0,0,0)`，正面 +Z
- **说明**：白墙黛瓦马头墙大宅：前院粉墙+门楼（4 翘角/2 吻兽）+石狮，二层正厅两山六级马头墙、走马楼+美人靠、出檐椽与瓦当。
- **拼装备注**：正厅 W=10.6×D=5.4 m，位于 z=−4.05..+1.35；前院进深约 2.7 m，院墙/门楼在 z=+4.05；总进深 8.3 m。马头墙最高约 9.0 m。上层中央海棠大窗通走马楼；下层 2 窗（回纹/冰裂）+格子门。
- **包围盒**：min `[-5.777, 0.0, -7.943]` → max `[5.777, 9.767, 5.911]`（X×Y×Z = 11.55×9.77×13.85 m）；**面数** 79058；**文件** 5.61 MB；**子节点**：Joinery / Masonry / Props / Roof / Timber。

```text
(root) House_D
  ├─ Joinery — 15.6k tris
  ├─ Masonry — 1.7k tris
  ├─ Props — 9.9k tris
  ├─ Roof — 34.0k tris
  ├─ Timber — 17.9k tris
```

### 4.5 `TeaHouse.glb` — 枕河茶肆

- **风格**：two-storey canal-front tea house with arcade + cantilevered terrace ｜ **层数**：2 ｜ **翘角**：8 ｜ **root 原点**：地面中心 `(0,0,0)`，正面 +Z
- **说明**：枕河茶肆：三开间底层格子门+瓦顶廊棚，二层悬挑露台与美人靠，茶旗灯笼，四角飞檐+吻兽；4+4 翘角。
- **拼装备注**：廊棚台面 y=0.72，外挑 2.46 m；二层露台 y=3.83，外挑 2.42 m；主屋顶 4 翘角 + 廊棚 4 翘角 = 8 翘角。
- **包围盒**：min `[-6.37, -0.059, -4.978]` → max `[6.37, 10.179, 6.931]`（X×Y×Z = 12.74×10.24×11.91 m）；**面数** 74476；**文件** 5.72 MB；**子节点**：Joinery / Masonry / Props / Roof / Timber。

```text
(root) TeaHouse
  ├─ Joinery — 18.4k tris
  ├─ Masonry — 2.1k tris
  ├─ Props — 3.1k tris
  ├─ Roof — 25.8k tris
  ├─ Timber — 25.2k tris
```

### 4.6 `Pagoda.glb` — 六层八角砖木宝塔

- **风格**：six-storey octagonal brick-and-timber pagoda ｜ **层数**：6 ｜ **翘角**：48 ｜ **root 原点**：地面中心 `(0,0,0)`，正面 +Z
- **说明**：六层八角砖木宝塔：每层八面粉墙+木柱+花格窗（部分暖光），八面筒瓦披檐、每层 8 个翘角共 48 个，逐层收分，莲座塔刹 2.5 m。
- **拼装备注**：每层 8 面檐口；塔基八角石台高 0.98 m，正面石阶 4 级；总高约 22.8 m（含塔刹），底层外径约 8.3 m（含出檐）。
- **包围盒**：min `[-4.752, -0.062, -4.752]` → max `[4.752, 22.789, 6.657]`（X×Y×Z = 9.50×22.85×11.41 m）；**面数** 107443；**文件** 7.34 MB；**子节点**：Joinery / Masonry / Props / Roof / Timber。

```text
(root) Pagoda
  ├─ Joinery — 20.7k tris
  ├─ Masonry — 7.0k tris
  ├─ Props — 7.6k tris
  ├─ Roof — 43.2k tris
  ├─ Timber — 29.0k tris
```

### 4.7 `DockGate.glb` — 枫桥码头门楼组合

- **风格**：three-bay waterside 牌楼式 gatehouse on a stone quay platform ｜ **层数**：1 ｜ **翘角**：12 ｜ **root 原点**：地面中心 `(0,0,0)`，正面 +Z
- **说明**：码头门楼组合：抬高石岸平台+六码头石阶，三间四柱牌楼式木构门楼（中高边低、瓦顶 3 座共 12 翘角、吻兽、挂落、匾额），石狮抱鼓、灯笼柱、系缆桩、水缸。
- **拼装备注**：石岸平台顶面 y=1.08；中央石阶 2.6 m 宽 6 级自 +Z 上至平台；门楼正面朝 +Z；平台后沿 z=−1.6。
- **包围盒**：min `[-5.85, -0.062, -1.991]` → max `[5.85, 7.173, 4.18]`（X×Y×Z = 11.70×7.24×6.17 m）；**面数** 52675；**文件** 3.63 MB；**子节点**：Joinery / Masonry / Props / Roof / Timber。

```text
(root) DockGate
  ├─ Joinery — 13.1k tris
  ├─ Masonry — 1.6k tris
  ├─ Props — 10.2k tris
  ├─ Roof — 20.4k tris
  ├─ Timber — 7.4k tris
```

### 4.8 示例拼装规则要点（`assemble_house.py`）

- `House_A` 单层临水：三开间（中间格子门 + 左右回纹/冰裂纹窗、两侧雨搭）；临水木挑台 2.35 m 深、石墩+木梁+地板条，台面 y=0.72，两侧木栏杆 + 3 段美人靠（沿水），右侧 3 级石阶下至地面；山墙 2 窗（海棠/万字）+ 背面 2 窗 + 后门；四角翘角（scale 0.86）+ 吻兽。
- `House_B` 二层临水：底层前墙退进 0.90 m 形成柱廊（4 圆柱+雕花雀替+石础），二层楼板悬挑 1.25 m 形成阳台（三开间美人靠+两端栏杆）；二层三窗（海棠/万字）+中央格子门；主屋面四角翘角+吻兽；正面檐下 2 灯笼 + 柱间 2 小灯笼。
- `House_C` 商住廊棚：三开间格子门面（中、右亮灯），前设**三开间瓦顶廊棚**（3.0 m×3 开间、柱距、瓦坡檐口 y=3.22、檐下 3 灯笼 + 酒旗），廊棚下为抬高石廊台（y=0.72，深 2.42 m），三处 3 级石阶上廊；二层三窗；匾额「柳浪酒家」在楼层枋前；主屋面 4 翘角 + 廊棚 4 翘角 = 8。
- `House_D` 马头墙大宅：前院粉墙+瓦顶门楼（2 扇漏窗：回纹棂+素木边框、石柱门套、板门、匾额「枕河人家」、4 翘角 + 吻兽 2 + 一对石狮 + 2 灯笼）；正厅 10.6×5.4 m 两层，两山 6 级马头墙（高 8.58 m，含压顶约 9.0 m），二层走马楼 + 3 段美人靠；正面下层回纹/冰裂 2 窗（右窗亮灯）+ 中央格子门，上层中央海棠大窗（亮灯）通走马楼；背面仅板门；院中 1 花盆、1 水缸、1 竹匾。
- `TeaHouse` 枕河茶肆：三开间格子门 + 三开间瓦顶廊棚（4 翘角），廊棚柱上举承托**悬挑露台**（y=3.83，外挑 2.42 m，3 段美人靠 + 2 端栏杆）；露台后为二层三窗 + 中央格子门；匾额「枫桥茶肆」+ 茶旗 + 8 只灯笼；主屋面 4 翘角 + 吻兽；4+4 = 8 翘角。
- `Pagoda` 六层八角砖木塔：八角三级石台基（高 0.98 m，正面 4 级石阶 + 2 石狮 + 2 灯笼柱）；六层八面塔身（每层收分 2.70→1.30 m，层高 3.05→2.00 m），每层八面梯形瓦坡（`roof_patch` top_width 收分）、八条戗脊、**8 个翘角（scale 0.86→0.70，共 48 个）**；每层设 2–4 扇花格窗/门（暖光在 1、3 层）与瓦当纹圆饰；塔顶莲座+6 重相轮+宝珠+火焰尖「塔刹」2.5 m；总高 23.07 m。
- `DockGate` 枫桥码头门楼：抬高石岸平台（11.6×3.6 m，顶面 y=1.08，湿脚下水）+ 中央 6 级石阶（2.6 m 宽）；三间四柱牌楼式木构：石础+圆柱（中柱高、边柱低，柱头斗拱+雀替），中央/两侧梁枋、挂落、匾额「枫桥码头」+ 右次间匾「通济」；三座瓦顶（中高边低）共 12 翘角、中央吻兽 2；平台上 2 石狮（镜像）、2 灯笼柱、2 系缆桩、2 水缸、3 只檐下灯笼。

---

## 5. 预览图（`public/models/architecture/previews/`）

| 文件 | 内容 | 画幅 / 渲染 |
| --- | --- | --- |
| `kit_overview.png` | 60 件套件 10×6 正交目录页：每格统一 3/4 视角（`RY −24° / RX 16°`）自动缩放适配，含编号/中文名/尺寸/面数/类别色条；暖纸底 + 标题页眉/资料页脚 | 1600×900，Cycles CPU，56 spp + OIDN，Pillow 标注 |
| `street_from_canal.png` | **主氛围图**：乌篷船视角沿运河望去 — 2×19 段 `QuayWall` 石驳岸+压顶；北岸 6 栋 + 南岸 7 栋民居实例（House_A/B/C/D、TeaHouse）+ 远岸六层宝塔；三开间廊棚/悬挑露台/美人靠、木构翘角（每栋 4–8 个，宝塔 48 个）、灯笼、酒旗茶旗、9 株小垂柳（只读复用 `vegetation/willow.glb`，点在屋间缝隙）、单孔石拱桥、云影与暖下午光 | 1600×900，Cycles CPU，56 spp + OIDN |
| `roof_detail.png` | **屋顶特写**：House_A（正面 +Z、不旋转）近景 — 板瓦槽/筒瓦垄的叠瓦起伏、檐口浮雕瓦当圆盘、垂脊与正脊瓦条、2 只吻兽、右侧翘角瓦翎与铜珠、檐下木构与檐口；41.5 mm 镜头 | 1600×900，Cycles CPU，56 spp + OIDN |
| `houses_lineup.png` | 7 个示例一字排开（House_A→B→C→D→TeaHouse→Pagoda→DockGate），暖下午光、石铺岸街 + 前景运河（30 段 `QuayWall` 驳岸 + 水面倒影）+ 背后 10 株垂柳绿带；底部按投影位置标注名称/尺寸/面数 | 1600×900，Cycles CPU，56 spp + OIDN，Pillow 标注 |

- 原始未标注渲染保存在 `artifacts/arch_raw/<view>.png`；`preview_labels.json` 保存标注锚点。
- 预览场景只使用 `preview_scene.py` 中程序化的水/地面/桥/山 + 只读导入的 `public/models/vegetation/willow.glb`；**都不写入任何 GLB**。

---

## 6. 外部素材来源与许可

### 6.1 CC0 贴图（Poly Haven / ambientCG，1.0 Universal，免署名）

| 资产 | 作者 | 来源 URL | 许可 | 派生用途 |
| --- | --- | --- | --- | --- |
| Worn Mossy Plasterwall | Amal Kumar | https://polyhaven.com/a/worn_mossy_plasterwall | CC0 1.0 | 见 `sources.json` 的 derived_files |
| White Plaster 02 | Rob Tuytel | https://polyhaven.com/a/white_plaster_02 | CC0 1.0 | 见 `sources.json` 的 derived_files |
| Grey Roof Tiles | Rob Tuytel | https://polyhaven.com/a/grey_roof_tiles | CC0 1.0 | 见 `sources.json` 的 derived_files |
| Brown Planks 03 | Rob Tuytel | https://polyhaven.com/a/brown_planks_03 | CC0 1.0 | 见 `sources.json` 的 derived_files |
| Castle Wall Slates | Rob Tuytel | https://polyhaven.com/a/castle_wall_slates | CC0 1.0 | 见 `sources.json` 的 derived_files |
| Quatrefoil Jacquard Fabric | colormass, Rico Cilliers | https://polyhaven.com/a/quatrefoil_jacquard_fabric | CC0 1.0 | 见 `sources.json` 的 derived_files |
| Cotton Jersey | colormass, Rico Cilliers | https://polyhaven.com/a/cotton_jersey | CC0 1.0 | 见 `sources.json` 的 derived_files |
| Bamboo Wall | Amal Kumar | https://polyhaven.com/a/bamboo_wall | CC0 1.0 | 见 `sources.json` 的 derived_files |

- ambientCG **RoofingTiles015A**（Lennart Demes, CC0, https://ambientcg.com/view?id=RoofingTiles015A）仅作青灰瓦色板/质感参照；瓦面贴图为程序化生成，未直接嵌入其像素。本地素材位于 `assets/external/textures/ambientcg_RoofingTiles015A/`。
- 完整派生映射见 `tools/blender/architecture/sources.json`（`derived_files`）。派生贴图随本次交付重新生成，原作者/许可为上述 CC0 来源。

### 6.2 字体与原创图文

- 匾额「枫桥茶肆」「柳浪酒家」「枕河人家」「枫桥码头」「通济」与酒旗「酒/柳浪」、茶旗「茶/枫桥」为**本次原创**内容，用 Windows 系统楷体 `C:/Windows/Fonts/simkai.ttf` 光栅化后做描金/漆面/做旧处理；交付物不含字体文件，只有光栅化后的贴图（`plaque_*.jpg`, `flag_*.jpg`）。如需再分发请确认字体授权或换用开源楷体（如霞鹜文楷/站酷小薇）。
- 套件几何体、UV、拼装脚本、预览场景均为本次从零程序化生成（未复制第三方模型）。

### 6.3 仅预览使用（不写入任何交付 GLB / 套件）

| 资产 | 来源 | 用途 |
| --- | --- | --- |
| `public/models/vegetation/willow.glb` | 本项目 vegetation 组交付物（只读导入） | 预览图垂柳（只读复用）：街景 9 株 + 阵列 10 株 |
| `assets/external/hdr/canal_afternoon_kloofendal_48d_partly_cloudy_puresky_4k.hdr` | Poly Haven · Greg Zaal, Jarod Guest · CC0 | 预览世界环境光/天空 |
| `assets/external/textures/monastery_stone_floor/`、`cobblestone_pavement/` | Poly Haven · CC0 | 预览场地铺石材质 `P_Paving` / `P_Paving2` |

### 6.4 外部模型（Fab 等）评估

未下载/使用任何 FAB 或第三方建筑模型。`docs/asset_catalog_scout.md` 中 FAB 候选需登录且无 CC0 批量授权；本交付的 60 件 PCG 套件 + 规则拼装可满足 UE 侧批量生成，且所有资产来源清晰（CC0 贴图 / 原创几何 / 原创书法），规避授权风险。

---

## 7. 已知问题与限制（详见 REPORT.md §6）

- 总 GLB 体积 **49.7 MB**（套件 12.0 + 示例 37.7），高于「尽量 ≤30 MB」的软目标；单文件均 < 25 MB。压缩最大空间在示例几何（焊点后仍 ~40–55 B/tri）与每文件重复内嵌的共享贴图；若 UE 项目直接使用源贴图，可把 GLB 贴图统一降 256 或改为外部 URI 引用进一步缩到 ~25 MB。
- `House_D` 三角面 **79058**，压线 ≤80k（余量约 0.7%）；7 个示例全部落在预算内，Pagoda 约 107.4k ≤120k。
- 翘角与吻兽采用风格化夸张剪影（在 25 m 追尾与街景距离辨识度高）；若镜头贴得极近，个别瓦翎与主脊接缝可见叠压（非布尔焊接），特写 `roof_detail.png` 为 41.5 mm 近景可接受。
- 未做 LOD0/1/2 独立文件、未做碰撞体、未做 UE `.uasset`（由 UE 侧 Interchange 导入）；UV 为单套，没有 lightmap 专用第二套 UV（需要静态烘焙时请用 UE 自动 lightmap 或 Lumen 动态光）。
- 没有完整室内（门窗后为纸/板面）；塔内不可进入；桥/远山/垂柳只在预览图里，不是交付 GLB。
- `build_stats.json` 的 `tris` 为导出前 MB 计数（含重复顶点、未计焊接后的退化删除），与 GLB 审计的 `tris` 略有差异；本清单以 `glb_report.json` 为准。

---

## 8. 目录结构与重建

```text
public/models/architecture/
├─ kit/          60 × ARCH_*.glb
├─ examples/     House_A/B/C/D.glb, TeaHouse.glb, Pagoda.glb, DockGate.glb
├─ previews/     kit_overview.png, street_from_canal.png, roof_detail.png, houses_lineup.png
└─ MANIFEST.md
tools/blender/architecture/
├─ make_textures.py      CC0 → PBR 派生贴图 + 程序化瓦/纸/灯/匾额/旗（1024 / 512 / glb 三套）
├─ arch_core.py          MB、图元、roof_patch、翘角/屋脊/瓦当滴水、扫掠
├─ arch_parts.py         墙体/木构/门窗/花格/屋顶部件 builder（60 件套件主体）
├─ arch_props.py         廊棚架、塔刹、吻兽、红灯笼、匾额、旗、石狮、鼓、码头/点缀 props
├─ arch_kit.py           KIT 注册表（60 件：key/中文/类别/说明/轴心/备注/builders）
├─ assemble_house.py     build_example()、build_house(style, **params)、7 个示例拼装；可调参数见 STYLE_DEFAULTS
├─ build_architecture.py Blender 入口：材质、焊接、GLB 导出、统计、预览调度（--only kit,examples,previews）
├─ preview_scene.py      四个 Cycles 场景（水/地面/山/桥/只读垂柳/相机/灯光/标注锚点）
├─ label_overlays.py     Pillow 标注（kit_overview、houses_lineup）
├─ verify_glb.py         独立 GLB 审计 → glb_report.json
├─ write_docs.py         由统计生成 MANIFEST.md / REPORT.md
├─ sources.json / build_stats.json / glb_report.json / preview_labels.json
└─ textures/{1024,512,glb}/
```

```powershell
$py = 'C:\Users\zunff\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe'
$bl = 'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe'
& $py tools/blender/architecture/make_textures.py            # 1) 派生贴图 + 书法
& $bl --background --factory-startup --python tools/blender/architecture/build_architecture.py -- --only kit,examples --no-render   # 2) 60 kit + 7 examples GLB
& $bl --background --factory-startup --python tools/blender/architecture/build_architecture.py -- --only previews --samples 56 --res 1600x900   # 3) 4 张 Cycles 原始渲染
& $py tools/blender/architecture/label_overlays.py           # 4) 标注 / 合成最终预览
& $py tools/blender/architecture/verify_glb.py               # 5) 独立审计
& $py tools/blender/architecture/write_docs.py               # 6) 重新生成本文档与 REPORT.md
```

**说明**：第 3 步中 `kit_overview`/`houses_lineup` 会先输出未标注原图到 `artifacts/arch_raw/` 并写锚点 `preview_labels.json`；第 4 步把它们加工为最终 `previews/*.png`（`street_from_canal`、`roof_detail` 由预览脚本直接复制到 `previews/`）。

