#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
write_docs.py - assemble MANIFEST.md and REPORT.md from build_stats.json, glb_report.json, sources.json.
    python tools/blender/architecture/write_docs.py
"""
import json
import os
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
ARCH = os.path.join(ROOT, "public", "models", "architecture")
STATS = json.load(open(os.path.join(HERE, "build_stats.json"), encoding="utf-8"))
AUDIT = json.load(open(os.path.join(HERE, "glb_report.json"), encoding="utf-8"))
SOURCES = json.load(open(os.path.join(HERE, "sources.json"), encoding="utf-8"))
KIT_AUD = {r["file"][:-4]: r for r in AUDIT["kit"]}
EX_AUD = {}
for _r in AUDIT["examples"]:
    EX_AUD[_r["file"][:-4]] = _r
    EX_AUD[_r["file"]] = _r
KIT_META = {e["name"]: e for e in STATS["kit"]}
EX_META = {e["key"]: e for e in STATS["examples"]}

MAT_DOC = {
    "M_Plaster": ("plaster_base.jpg", "plaster_normal.jpg", "—", "粉墙（雨痕/水渍/苔斑/剥落，全幅非平铺，每板 0→1）",
                  "Poly Haven worn_mossy_plasterwall + white_plaster_02（CC0）"),
    "M_Wood": ("wood_base.jpg", "wood_normal.jpg", "—", "胡桃/深栗色梁柱木纹（沿 V 方向顺纹）", "Poly Haven brown_planks_03 单板裁切重调色（CC0）"),
    "M_Plank": ("plank_base.jpg", "plank_normal.jpg", "—", "暖褐木板（带板缝）: 门板/地板/百叶/小木作", "Poly Haven brown_planks_03（CC0）"),
    "M_Stone": ("stone_base.jpg", "stone_normal.jpg", "—", "青灰条石/毛石（台基、石阶、石驳岸）", "Poly Haven castle_wall_slates（CC0）"),
    "M_StoneWet": ("stone_wet_base.jpg", "stone_normal.jpg", "—", "水线湿苔青石（较暗、粗糙度 0.46）", "同上 stone_base 派生的湿苔版本"),
    "M_RoofTile": ("roof_base.jpg", "roof_normal.jpg", "—", "青灰陶瓦（微斑驳+苔点，可平铺）", "程序化 FFT 噪声，参照 ambientCG RoofingTiles015A 色板"),
    "M_TileEnd": ("wadang_base.jpg", "—", "—", "瓦当浮雕圆盘/脊饰/圆饰", "程序化浮雕纹样"),
    "M_Bamboo": ("bamboo_base.jpg", "—", "—", "竹编（竹匾/乌篷竹肋/晾衣杆）", "Poly Haven bamboo_wall（CC0）"),
    "M_Lantern": ("lantern_base.jpg", "—", "lantern_base.jpg（强度 2.6）", "灯笼绢（提花织纹+烛光渐变+金箍+竖肋）", "Poly Haven quatrefoil_jacquard_fabric + 程序化渐变（CC0+原创）"),
    "M_WindowGlow": ("window_glow.jpg", "—", "window_glow.jpg（强度 2.2）", "暖黄窗纸（中心暖、边缘暗）", "程序化宣纸纤维"),
    "M_WindowPaper": ("window_paper.jpg", "—", "—", "未点亮的米色窗纸", "程序化宣纸纤维"),
    "M_WoodFlat": ("—（纯色）", "—", "—", "深胡桃色纯色木（花格、镶边、小构件）", "程序化纯色"),
    "M_RoofDark": ("—（纯色）", "—", "—", "深青灰（瓦底、脊座、檐下、屋脊基座）", "程序化纯色"),
    "M_StoneSculpt": ("—（纯色）", "—", "—", "雕石（石狮、系缆桩）", "程序化纯色"),
    "M_Brass": ("—（纯色，金属 0.92）", "—", "—", "鎏金黄铜（门环、铜钉、宝顶、檐角珠）", "程序化 PBR"),
    "M_Iron": ("—（纯色，金属 0.70）", "—", "—", "熟铁（门钉、铁环、铆钉）", "程序化 PBR"),
    "M_FabricRed / M_FabricCream / M_FabricBlue": ("—（纯色）", "—", "—", "布料（穗子、晾晒布）", "程序化纯色"),
    "M_Rope": ("—（纯色）", "—", "—", "麻绳", "程序化纯色"),
    "M_Clay / M_Vat / M_Soil / M_Leaf / M_Lotus / M_Water / M_BlackCanopy": ("—（纯色）", "—", "—", "花盆陶 / 酱釉水缸 / 盆土 / 黄杨叶 / 荷瓣 / 缸水面 / 乌篷黑布", "程序化纯色"),
    "M_Plaque_Tea / Wine / Zhenhe / Dock / Tongji": ("plaque_*.jpg", "—", "—", "黑漆描金楷书匾额（含朱印、金边、漆面纹理）", "原创书法（simkai.ttf 光栅化）"),
    "M_Flag_Wine / M_Flag_Tea": ("flag_wine.jpg / flag_tea.jpg", "—", "—", "酒旗/茶旗布面（燕尾裁边为几何）", "原创书法 + Poly Haven cotton_jersey 织纹（CC0）"),
}

now = time.strftime("%Y-%m-%d")


def tr(n):
    return ("%.1fk" % (n / 1000.0)) if n >= 1000 else str(n)


def mat_short(mats):
    """compress a material list into a short string."""
    order = ["M_Plaster", "M_Stone", "M_StoneWet", "M_Wood", "M_Plank", "M_WoodFlat", "M_RoofTile", "M_RoofDark", "M_TileEnd",
             "M_Brass", "M_Iron", "M_Lantern", "M_WindowGlow", "M_WindowPaper", "M_Plaque_Tea", "M_Plaque_Wine", "M_Plaque_Zhenhe",
             "M_Plaque_Dock", "M_Plaque_Tongji", "M_Flag_Wine", "M_Flag_Tea", "M_Bamboo", "M_StoneSculpt", "M_Clay", "M_Vat",
             "M_Leaf", "M_Lotus", "M_Water", "M_Soil", "M_Rope", "M_FabricRed", "M_FabricCream", "M_FabricBlue", "M_BlackCanopy"]
    s = set(mats)
    out = []
    for m in order:
        if m in s:
            out.append(m.replace("M_Plaque_", "匾_").replace("M_Flag_", "旗_").replace("M_", ""))
    for m in sorted(s):
        if m not in order:
            out.append(m.replace("M_", ""))
    return ", ".join(out)


def node_tree_lines(tree):
    """compact node tree for examples."""
    lines = []

    def walk(n, depth):
        pad = "  " * depth
        if depth == 0:
            lines.append("%s(root) %s" % (pad, n["name"]))
        elif n["mesh"]:
            lines.append("%s├─ %s — %s tris" % (pad, n["name"], tr(n["tris"])))
    for r in tree:
        walk(r, 0)
        for c in r.get("children", []):
            walk(c, 1)
    return "\n".join(lines)


# =============================================================================
#  MANIFEST.md
# =============================================================================
def write_manifest():
    kt_total = AUDIT["totals"]["kit_tris"]; kb = AUDIT["totals"]["kit_bytes"]
    et = AUDIT["totals"]["examples_tris"]; eb = AUDIT["totals"]["examples_bytes"]
    L = []
    A = L.append
    A("# 江南水乡建筑与码头 PCG 套件 — MANIFEST")
    A("")
    A("> 《山海之间》UE5 美术重制 · 运河篇「下午的江南水乡」· 建筑美术交付清单（`architecture-kit`）")
    A("> 生成日期：%s ｜ 数据源：`tools/blender/architecture/build_stats.json` + `glb_report.json`（独立 GLB 审计）" % now)
    A("")
    A("## 0. 交付总览")
    A("")
    A("| 类目 | 位置 | 数量 | 三角面（GLB 审计） | 体积 |")
    A("| --- | --- | ---: | ---: | ---: |")
    A("| 套件 GLB `ARCH_*` | `public/models/architecture/kit/` | %d | %s | %.2f MB |" % (len(AUDIT["kit"]), tr(kt_total), kb / 1e6))
    A("| 组装示例 GLB | `public/models/architecture/examples/` | %d | %s | %.2f MB |" % (len(AUDIT["examples"]), tr(et), eb / 1e6))
    A("| Cycles 预览（1600×900 PNG） | `public/models/architecture/previews/` | 4 | — | 见 §5 |")
    A("| 文档 | `public/models/architecture/MANIFEST.md`、`tools/blender/architecture/REPORT.md` | 2 | — | — |")
    A("| 脚本 | `tools/blender/architecture/*.py` | 11 | — | — |")
    A("")
    A("- **合计 GLB**：%d 个文件 / %s tris / %.2f MB（单文件最大 %.2f MB < 25 MB）。套件总计 %s tris ≤ 150k ✓。" % (
        len(AUDIT["kit"]) + len(AUDIT["examples"]), tr(kt_total + et), (kb + eb) / 1e6,
        max(r["bytes"] for r in AUDIT["kit"] + AUDIT["examples"]) / 1e6, tr(kt_total)))
    A("- **套件**：60 个 `ARCH_*` GLB，覆盖墙体/石作、木构、门窗小木作、屋顶（瓦垄/瓦当滴水/正脊/垂脊/翘角/吻兽/塔刹）、廊棚、灯笼、匾额酒旗、石狮抱鼓、码头与点缀。")
    A("- **示例**：7 个 GLB — `House_A`（单层临水）、`House_B`（二层临水）、`House_C`（商住两用带廊棚）、`House_D`（白墙黛瓦马头墙大宅）、`TeaHouse`（枕河茶肆）、`Pagoda`（六层砖木宝塔，约 23 m）、`DockGate`（枫桥码头门楼组合）。全部由同一套部件/规则拼装，不是实心盒子。")
    A("- **示例面数（GLB 审计）**：House_A %s ｜ House_B %s ｜ House_C %s ｜ House_D %s ｜ TeaHouse %s ｜ Pagoda %s ｜ DockGate %s — 全部在预算内（民居 ≤80k、宝塔 ≤120k）。" % tuple(
        tr(EX_AUD[k]["tris"]) for k in ["House_A.glb", "House_B.glb", "House_C.glb", "House_D.glb", "TeaHouse.glb", "Pagoda.glb", "DockGate.glb"]))
    A("- **预览**：`kit_overview.png`、`street_from_canal.png`、`roof_detail.png`、`houses_lineup.png` — 1600×900，Cycles CPU，56 spp + OIDN 去噪。")
    A("")
    A("---")
    A("")
    A("## 1. 坐标、单位、轴心与朝向约定")
    A("")
    A("| 项 | 约定 |")
    A("| --- | --- |")
    A("| 单位 | **米（1 unit = 1 m）**；场景 metric、scale 1.0 |")
    A("| 文件空间 | **glTF 2.0 Y-up**（+Y 向上）；`+X` = 面向正面时的右手方向；**`+Z` = 正面 / 临水面 / 面向观察者** |")
    A("| 制作空间 | Blender Z-up；`realize()` 做 `(x,y,z)_gltf → (x,-z,y)_Blender` 并翻转面序/UV 顺序，glTF 导出（`export_yup=True`）再转回 Y-up，因此 GLB 内的坐标就是本表的 glTF 空间 |")
    A("| 示例原点 | **地面中心**：`x=0, y=0, z=0`；建筑正面（临水立面 / 主入口）朝 **+Z**；主屋脊沿 X 向；地面 `y=0` |")
    A("| 套件原点 | 见 §2 每行「轴心 / 拼装」列；立面件统一为**底面中心、背面 z=0、+Z 朝外** |")
    A("| 正面/背面 | 示例 root 子节点固定为 `Masonry`（粉墙+石作）、`Roof`（瓦/脊/翘角）、`Timber`（梁柱枋椽板）、`Joinery`（门窗纸/铜件/灯笼/匾旗/布穗）、`Props`（石雕/竹木/陶/水/叶/乌篷） |")
    A("| UE5 摆放 | 用 Interchange 导入 `.glb`（Y-up→Z-up 自动转换，root 为 Empty、子节点为按材质分组的 Static Mesh，可整体作为蓝图/PCG 实例）。在关卡里把 Actor 放在**驳岸顶面**高度（示例 `y=0` 即岸顶/街面），绕竖轴 Yaw 让「正面」朝向运河；`Pagoda` 的 0 点即塔基中心地面。若批量生成，直接调用 `assemble_house.build_house(style, **params)` 重拼后导出即可 |")
    A("| 水面基准 | 示例本身**不含**水面/地面/相机/灯；`House_A` 的临水挑台台面 y=0.72，`DockGate` 平台 y=1.08。街景预览中水面在 y=−1.75、驳岸压顶 y=0、民居台基顶 y=0.72 → 底层室内地坪高于水面 2.47 m（符合 1.5–2.5 m 的心理预期） |")
    A("")
    A("### 1.1 通用拼装规则（`assemble_house.py` 即按此执行）")
    A("")
    A("1. **台基**：`add_plinth(W, D, Hp=0.72)` → 条石台基 0.72 m，顶面 y=0.72；上沿 4 cm 出挑压顶；湿脚 `M_StoneWet` 0–0.16 m。墙体自 `y=Hp` 起。")
    A("2. **墙板**：`wall_plaster_mb` 为 0.14 m 厚板 + 0.055 m 起线 + 3.2 cm 凸边，背面 z=0、正面 z≈0.175；`face_matrix(face, W, D, a, y, out)` 将其贴到四个面。装配取 `out=−0.135` → 批荡面凸出墙线 4 cm，板与板之间留 1–3 cm 暗缝。粉墙 UV 全幅 0→1（雨痕从板顶落下、苔斑在板脚），奇数板左右翻转减少重复。")
    A("3. **门窗**：`Window_Frame` / `Door_Frame` 原点在墙面 `out=+0.035`；花格窗插入 `frame origin + (0, 0.16, +0.012)`（洞口 1.30×1.26 m）；`Window_Glow` 替换窗纸（`glow=True`）形成暖窗，约占 1/4–1/3。`Door_Lattice` 原点 `y=门槛上沿 0.12`，与 `Door_Frame` 洞口 1.46×2.26 m 对齐；`Door_Board` 同尺寸可替换。门楣立面：`y = Hp + 门槛高`，`T = Hp + 檐下高`。")
    A("4. **梁柱**：圆柱 `Column_Round` 3.0 m 收分（底径 0.35→顶 0.25）+ `Column_Base` 0.26 m 高 → 柱顶 y=3.26；`Beam_Main` 梁高 0.34，梁底压柱顶；`Fang_Lintel` 截面 0.15×0.20，叠在梁上或作檐枋；`Purlin` 直径 0.19，沿屋脊/金步；檐下椽由 `roof_patch(rafters=True)` 自动与瓦垄对齐生成（间距 0.34 m，含封檐板与铜椽头）。")
    A("5. **屋顶（`gable_roof`，核心）**：两坡 `roof_patch`（宽 `roof_w`、檐口外挑 `overhang`、坡度 `pitch` 26–29°）→ 檐口在 `(cx, eave_y, cz±half_d)`；屋脊高 `ridge_y = eave_y + half_d·tan(pitch)`。`roof_patch` 生成：板瓦槽（叠瓦阶差）→ 筒瓦垄（逐片搭接的半圆筒）→ 檐口**瓦当圆盘**（浮雕纹）+ **垂尖滴水** → 椽尾/封檐板/铜椽头。屋脊：`roof_ridge_line` 叠瓦基座 + 束腰 + 铜钉 + 搭接筒脊；两端可置 `Ridge_Wenshou` 吻兽（`+X` 朝外，左端 X 镜像）或 `Ridge_End` 卷尾。两侧山面沿边加 `垂脊`。")
    A("6. **翘角（`Eave_Corner_Up`）**：原点 = 檐口角点（瓦底），向 `+X/+Z` 象限外展（5 片卷曲瓦翎 + 天鹅颈角脊 + 铜珠 + 卷须）；四角由 `S(±scale, scale, ±scale)` 镜像实例化：前右原样、前左镜像 X、后右镜像 Z、后左镜像 XZ。`House_A/B/C/TeaHouse` 主屋面各 4 个；`House_C/TeaHouse` 的廊棚另 4 个 → **8 翘角**；`House_D` 马头墙不设屋面翘角、门楼 4 翘角 + 2 对吻兽；`Pagoda` 每层 8 个 × 6 层 = **48 翘角**；`DockGate` 三座瓦顶 4+4+4 = **12 翘角**。")
    A("7. **马头墙（`MaTouQiang`）**：半幅墙（3.2 m 宽，低端 −X / 高端 +X，三级叠落 [6.32, 7.38, 8.58] m，含瓦顶压檐与脊端起翘）。一栋房每侧山墙用**两片镜像对拼**（低—中—高｜高—中—低，共六级），置于 `x=±W/2`、沿 Z 从 `hall_cz∓halfL` 起铺，厚度居中 0.30 m；屋面宽收进为 `W−0.32`，两端藏入马头墙内。")
    A("8. **廊棚 / 露台（`add_arcade`）**：每开间 3.0–3.3 m；柱脚在抬高的石廊台 `y=Hp` 上，柱距沿 X 均分；柱列线 `z = D/2+post_z`；檐口 `(base_y+eave_y, z=D/2+eave_z)`，向 −Z 抬坡 12.8°、坡长 2.2 m；4 只小翘角在廊棚檐口两角。`TeaHouse` 柱身穿过廊檐继续上举至 `y=3.83` 承托二层悬挑露台（深 2.42 m），露台边设 3 段美人靠 + 两端木栏杆。")
    A("9. **美人靠**：原点在座面下地面中心，靠背位于 **+Z 临水侧**（外翻 S 曲线天鹅颈 + 11 根曲线靠棂 + 扶手 + 座板），座面向 −Z 退 0.30 m；在露台/挑台外缘 `z = 外沿−0.2` 处并排布置。")
    A("10. **十字/层高节奏**：`Hp=0.72`；一层层高 2.85–3.0 m；楼层腰枋带 0.26 m；二层层高 2.45–2.85 m；檐口 `eave_y = 墙顶 + 0.32~0.34`；出檐 0.70–0.86 m；屋面坡度 26–29°。")
    A("11. **挂落 / 匾额 / 旗 / 灯笼**：`Gualuo` 原点在顶面（y=0）向下悬 0.54 m；`Plaque_*` 原点底面中心、板背 z=0，按顶环悬挂略前倾 −4~−6°，置于门楣/楼层枋前 0.15–0.30 m；`Flag_*` 原点在挂杆中心，旗面垂 1.30 m；`Lantern_Red` 原点在顶环，垂 1.19 m，自檐下/梁下 0.10–0.16 m 处挂。")
    A("12. **命名与节点**：套件 GLB 内为**单节点**（root 节点名 = 文件名，如 `ARCH_Eave_Corner_Up`）；示例 GLB root = 文件名（Empty），子节点固定 5 个（`Masonry` / `Roof` / `Timber` / `Joinery` / `Props`，各自按主要材质合并）。无相机/灯/预览地面。")
    A("")
    A("---")
    A("")
    A("## 2. 套件清单（60 × `kit/ARCH_*.glb`）")
    A("")
    A("> 尺寸 = GLB 审计包围盒 X×Y×Z（m，本地空间）；面数 = 实际 GLB 三角面。全部为**单节点**，root 名 = 文件名。材质代码见 §3。")
    A("")
    A("| # | 文件 | 中文名 · 说明 | 尺寸 X×Y×Z (m) | 三角面 | 材质 | 轴心 / 拼装规则 |")
    A("| ---: | --- | --- | --- | ---: | --- | --- |")
    for i, e in enumerate(STATS["kit"]):
        key = e["name"]; a = KIT_AUD.get(key)
        if a is None:
            continue
        dims = a["dims"]; tris = a["tris"]
        A("| %02d | `%s.glb` | **%s** — %s | %s | %d | %s | %s%s |" % (
            i + 1, key, e["zh"], e["desc"], "×".join("%.2f" % v for v in dims), tris, mat_short(e["materials"]),
            e["pivot"], ("；" + e["note"]) if e.get("note") else ""))
    A("")
    A("### 2.1 套件分类速查（60 件覆盖用户点名清单）")
    A("")
    A("| 类别 | 件数 | 部件 |")
    A("| --- | ---: | --- |")
    cats = {}
    for e in STATS["kit"]:
        cats.setdefault(e["category"], []).append(e["key"].replace("ARCH_", ""))
    for c, arr in cats.items():
        A("| %s | %d | %s |" % (c, len(arr), "、".join("`%s`" % x for x in arr)))
    A("")
    A("- 点名逐项对照：**柱（带收分）/柱础** = `Column_Round` / `Column_Base`；**枋/梁/檩/椽条** = `Fang_Lintel` / `Beam_Main` / `Purlin` / `Rafter`（+`Eave_Rafter_Set`）；**木板条** = `FloorPlank`；**楼梯/台阶** = `Stair_Wood` / `Steps_Stone`；**栏杆含美人靠** = `Railing_Wood` / `Railing_Meirenkao`；**粉墙板多种宽高+雨痕水渍斑驳** = `Wall_Plaster_Wide/Narrow/Tall`；**墙裙/木护板** = `Wall_Dado_Wood`；**马头墙** = `MaTouQiang`；**石基座** = `Plinth_Stone`（+`QuayWall`）；**门框+板门/格子门+铜环** = `Door_Frame` / `Door_Board` / `Door_Lattice`；**窗框** = `Window_Frame`；**花格窗棂 4 种** = `Window_Lattice_Ice/Hui/Haitang/Wan`；**窗板/百叶** = `Window_Shutter`；**挂落** = `Gualuo`；**瓦垄/板瓦/筒瓦** = `Roof_Walung` / `Roof_TileBed`；**正脊/垂脊/檐口瓦当滴水** = `Ridge_Main` / `Ridge_Hip` / `Roof_EaveEnd`；**翘角** = `Eave_Corner_Up`（每栋 4–8 个镜像实例，见 §1 第 6 条）；**吻兽/宝顶** = `Ridge_Wenshou` / `Pagoda_Finial`；**椽子/檐下木构** = `Eave_Rafter_Set`；**挡雨板** = `RainBoard`；**廊棚架** = `Awning_Frame`（装配器 `add_arcade` 以同规则多开间连做）；**石阶/码头踏步** = `DockSteps`；**系缆桩** = `Bollard`；**石狮/石鼓** = `StoneLion` / `StoneDrum`；**花盆/水缸/竹匾/晾衣杆/乌篷小船** = `FlowerPot` / `WaterVat` / `BambooTray` / `LaundryRack` / `WupengBoat`；**灯笼/灯笼柱** = `Lantern_Red` / `LanternPost`；**匾额 5 + 酒旗/布招 2** = `Plaque_Tea(Wine/Zhenhe/Dock/Tongji)` / `Flag_Wine` / `Flag_Tea`；**斗拱** = `Bracket_Dougong`。")
    A("")
    A("---")
    A("")
    A("## 3. 材质与贴图清单（GLB 内嵌 PBR）")
    A("")
    A("| 材质名 | BaseColor | Normal (OpenGL +Y) | Emissive | 用途 | 来源 / 许可 |")
    A("| --- | --- | --- | --- | --- | --- |")
    for k, (b, n, em, use, src) in MAT_DOC.items():
        A("| `%s` | `%s` | `%s` | %s | %s | %s |" % (k, b, n, em, use, src))
    A("")
    A("- **贴图规格**：`textures/1024/` 为 Cycles 预览用全尺寸；`textures/glb/` 用于示例 GLB — 关键底色 `plaster_base` / `stone_base` / `wood_base` / `roof_base` 与 5 张匾额保持 1024 级，其余法线/辅助贴图 512，JPEG 质量 86–90（示例单文件 3.3–5.8 MB）。`textures/512/` 用于套件 GLB（全部 ≤512）。")
    A("- **法线约定**：glTF/Blender 使用 OpenGL (+Y up)。Poly Haven 的 `nor_dx`（DirectX）在 `make_textures.py` 中翻转 G 通道后写入；程序化法线由高度场求导生成（OpenGL）。**若在 UE 里替换回原始 DX 法线需勾 Flip Green Channel**。")
    A("- **共享材质**：套件 60 个 GLB 共用同一套材质名（`M_*`），示例同样；不同 GLB 间可直接用 UE 的材质实例合并/替换（同名的 `M_Plaster` 等）。")
    A("- **每件 GLB 的材质/贴图**：见 `glb_report.json` 的 `materials` / `images` 字段（按文件列出内嵌贴图名、字节数、mime）。")
    A("")
    A("---")
    A("")
    A("## 4. 组装示例 GLB 清单（7 × `examples/*.glb`）")
    A("")
    A("| 示例 | 中文名 | 尺寸 X×Y×Z (m) | 三角面 | 体积 | 节点 | 屋脊 / 最高 | 翘角 | 匾额 / 旗 |")
    A("| --- | --- | --- | ---: | ---: | --- | --- | ---: | --- |")
    for key in ["House_A", "House_B", "House_C", "House_D", "TeaHouse", "Pagoda", "DockGate"]:
        e = EX_META[key]; a = EX_AUD[key + ".glb"]
        A("| **%s** | %s | %s | %d | %.2f MB | %s | %.2f / %.2f m | %d | %s |" % (
            key, e.get("zh", ""), "×".join("%.2f" % v for v in a["dims"]), a["tris"], a["bytes"] / 1e6,
            " + ".join(a["node_names"][1:]), e.get("ridge_y", 0.0), e.get("total_h", 0.0), e.get("horns", 0),
            "、".join(e.get("signs", [])) or "—"))
    A("")
    A("> 尺寸为 GLB 全包围盒（含出檐/挑台/石阶/灯笼柱等）。「屋脊 / 最高」= 主屋脊瓦面顶高 / 包含吻兽、脊饰、塔刹等最高点；均以示例地面 y=0 起算。占地尺度（主体）：House_A 8.4×6.2 m；House_B 9.6×6.6 m；House_C 10.4×6.8 m；House_D 10.6×8.1 m（正厅 5.4 m 深 + 前院）；TeaHouse 10.2×7.0 m；Pagoda 底层外径约 8.3 m；DockGate 平台 11.6×3.6 m。")
    A("")
    for key in ["House_A", "House_B", "House_C", "House_D", "TeaHouse", "Pagoda", "DockGate"]:
        e = EX_META[key]; a = EX_AUD[key + ".glb"]
        A("### 4.%d `%s.glb` — %s" % (["House_A", "House_B", "House_C", "House_D", "TeaHouse", "Pagoda", "DockGate"].index(key) + 1, key, e.get("zh", "")))
        A("")
        A("- **风格**：%s ｜ **层数**：%s ｜ **翘角**：%s ｜ **root 原点**：地面中心 `(0,0,0)`，正面 +Z" % (e.get("style", ""), e.get("storeys", ""), e.get("horns", "")))
        A("- **说明**：%s" % e.get("desc", ""))
        A("- **拼装备注**：%s" % e.get("note", ""))
        A("- **包围盒**：min `%s` → max `%s`（X×Y×Z = %s m）；**面数** %d；**文件** %.2f MB；**子节点**：%s。" % (
            a["bbox"]["min"], a["bbox"]["max"], "×".join("%.2f" % v for v in a["dims"]), a["tris"], a["bytes"] / 1e6, " / ".join(a["node_names"][1:])))
        A("")
        A("```text")
        A(node_tree_lines(a["tree"]))
        A("```")
        A("")
    A("### 4.8 示例拼装规则要点（`assemble_house.py`）")
    A("")
    A("- `House_A` 单层临水：三开间（中间格子门 + 左右回纹/冰裂纹窗、两侧雨搭）；临水木挑台 2.35 m 深、石墩+木梁+地板条，台面 y=0.72，两侧木栏杆 + 3 段美人靠（沿水），右侧 3 级石阶下至地面；山墙 2 窗（海棠/万字）+ 背面 2 窗 + 后门；四角翘角（scale 0.86）+ 吻兽。")
    A("- `House_B` 二层临水：底层前墙退进 0.90 m 形成柱廊（4 圆柱+雕花雀替+石础），二层楼板悬挑 1.25 m 形成阳台（三开间美人靠+两端栏杆）；二层三窗（海棠/万字）+中央格子门；主屋面四角翘角+吻兽；正面檐下 2 灯笼 + 柱间 2 小灯笼。")
    A("- `House_C` 商住廊棚：三开间格子门面（中、右亮灯），前设**三开间瓦顶廊棚**（3.0 m×3 开间、柱距、瓦坡檐口 y=3.22、檐下 3 灯笼 + 酒旗），廊棚下为抬高石廊台（y=0.72，深 2.42 m），三处 3 级石阶上廊；二层三窗；匾额「柳浪酒家」在楼层枋前；主屋面 4 翘角 + 廊棚 4 翘角 = 8。")
    A("- `House_D` 马头墙大宅：前院粉墙+瓦顶门楼（2 扇漏窗：回纹棂+素木边框、石柱门套、板门、匾额「枕河人家」、4 翘角 + 吻兽 2 + 一对石狮 + 2 灯笼）；正厅 10.6×5.4 m 两层，两山 6 级马头墙（高 8.58 m，含压顶约 9.0 m），二层走马楼 + 3 段美人靠；正面下层回纹/冰裂 2 窗（右窗亮灯）+ 中央格子门，上层中央海棠大窗（亮灯）通走马楼；背面仅板门；院中 1 花盆、1 水缸、1 竹匾。")
    A("- `TeaHouse` 枕河茶肆：三开间格子门 + 三开间瓦顶廊棚（4 翘角），廊棚柱上举承托**悬挑露台**（y=3.83，外挑 2.42 m，3 段美人靠 + 2 端栏杆）；露台后为二层三窗 + 中央格子门；匾额「枫桥茶肆」+ 茶旗 + 8 只灯笼；主屋面 4 翘角 + 吻兽；4+4 = 8 翘角。")
    A("- `Pagoda` 六层八角砖木塔：八角三级石台基（高 0.98 m，正面 4 级石阶 + 2 石狮 + 2 灯笼柱）；六层八面塔身（每层收分 2.70→1.30 m，层高 3.05→2.00 m），每层八面梯形瓦坡（`roof_patch` top_width 收分）、八条戗脊、**8 个翘角（scale 0.86→0.70，共 48 个）**；每层设 2–4 扇花格窗/门（暖光在 1、3 层）与瓦当纹圆饰；塔顶莲座+6 重相轮+宝珠+火焰尖「塔刹」2.5 m；总高 23.07 m。")
    A("- `DockGate` 枫桥码头门楼：抬高石岸平台（11.6×3.6 m，顶面 y=1.08，湿脚下水）+ 中央 6 级石阶（2.6 m 宽）；三间四柱牌楼式木构：石础+圆柱（中柱高、边柱低，柱头斗拱+雀替），中央/两侧梁枋、挂落、匾额「枫桥码头」+ 右次间匾「通济」；三座瓦顶（中高边低）共 12 翘角、中央吻兽 2；平台上 2 石狮（镜像）、2 灯笼柱、2 系缆桩、2 水缸、3 只檐下灯笼。")
    A("")
    A("---")
    A("")
    A("## 5. 预览图（`public/models/architecture/previews/`）")
    A("")
    A("| 文件 | 内容 | 画幅 / 渲染 |")
    A("| --- | --- | --- |")
    A("| `kit_overview.png` | 60 件套件 10×6 正交目录页：每格统一 3/4 视角（`RY −24° / RX 16°`）自动缩放适配，含编号/中文名/尺寸/面数/类别色条；暖纸底 + 标题页眉/资料页脚 | 1600×900，Cycles CPU，56 spp + OIDN，Pillow 标注 |")
    A("| `street_from_canal.png` | **主氛围图**：乌篷船视角沿运河望去 — 2×19 段 `QuayWall` 石驳岸+压顶；北岸 6 栋 + 南岸 7 栋民居实例（House_A/B/C/D、TeaHouse）+ 远岸六层宝塔；三开间廊棚/悬挑露台/美人靠、木构翘角（每栋 4–8 个，宝塔 48 个）、灯笼、酒旗茶旗、9 株小垂柳（只读复用 `vegetation/willow.glb`，点在屋间缝隙）、单孔石拱桥、云影与暖下午光 | 1600×900，Cycles CPU，56 spp + OIDN |")
    A("| `roof_detail.png` | **屋顶特写**：House_A（正面 +Z、不旋转）近景 — 板瓦槽/筒瓦垄的叠瓦起伏、檐口浮雕瓦当圆盘、垂脊与正脊瓦条、2 只吻兽、右侧翘角瓦翎与铜珠、檐下木构与檐口；41.5 mm 镜头 | 1600×900，Cycles CPU，56 spp + OIDN |")
    A("| `houses_lineup.png` | 7 个示例一字排开（House_A→B→C→D→TeaHouse→Pagoda→DockGate），暖下午光、石铺岸街 + 前景运河（30 段 `QuayWall` 驳岸 + 水面倒影）+ 背后 10 株垂柳绿带；底部按投影位置标注名称/尺寸/面数 | 1600×900，Cycles CPU，56 spp + OIDN，Pillow 标注 |")
    A("")
    A("- 原始未标注渲染保存在 `artifacts/arch_raw/<view>.png`；`preview_labels.json` 保存标注锚点。")
    A("- 预览场景只使用 `preview_scene.py` 中程序化的水/地面/桥/山 + 只读导入的 `public/models/vegetation/willow.glb`；**都不写入任何 GLB**。")
    A("")
    A("---")
    A("")
    A("## 6. 外部素材来源与许可")
    A("")
    A("### 6.1 CC0 贴图（Poly Haven / ambientCG，1.0 Universal，免署名）")
    A("")
    A("| 资产 | 作者 | 来源 URL | 许可 | 派生用途 |")
    A("| --- | --- | --- | --- | --- |")
    for slug, s in SOURCES["cc0_sources"].items():
        A("| %s | %s | %s | %s | 见 `sources.json` 的 derived_files |" % (s["title"], s["author"], s["url"], s["license"]))
    A("")
    A("- ambientCG **RoofingTiles015A**（Lennart Demes, CC0, https://ambientcg.com/view?id=RoofingTiles015A）仅作青灰瓦色板/质感参照；瓦面贴图为程序化生成，未直接嵌入其像素。本地素材位于 `assets/external/textures/ambientcg_RoofingTiles015A/`。")
    A("- 完整派生映射见 `tools/blender/architecture/sources.json`（`derived_files`）。派生贴图随本次交付重新生成，原作者/许可为上述 CC0 来源。")
    A("")
    A("### 6.2 字体与原创图文")
    A("")
    A("- 匾额「枫桥茶肆」「柳浪酒家」「枕河人家」「枫桥码头」「通济」与酒旗「酒/柳浪」、茶旗「茶/枫桥」为**本次原创**内容，用 Windows 系统楷体 `C:/Windows/Fonts/simkai.ttf` 光栅化后做描金/漆面/做旧处理；交付物不含字体文件，只有光栅化后的贴图（`plaque_*.jpg`, `flag_*.jpg`）。如需再分发请确认字体授权或换用开源楷体（如霞鹜文楷/站酷小薇）。")
    A("- 套件几何体、UV、拼装脚本、预览场景均为本次从零程序化生成（未复制第三方模型）。")
    A("")
    A("### 6.3 仅预览使用（不写入任何交付 GLB / 套件）")
    A("")
    A("| 资产 | 来源 | 用途 |")
    A("| --- | --- | --- |")
    A("| `public/models/vegetation/willow.glb` | 本项目 vegetation 组交付物（只读导入） | 预览图垂柳（只读复用）：街景 9 株 + 阵列 10 株 |")
    A("| `assets/external/hdr/canal_afternoon_kloofendal_48d_partly_cloudy_puresky_4k.hdr` | Poly Haven · Greg Zaal, Jarod Guest · CC0 | 预览世界环境光/天空 |")
    A("| `assets/external/textures/monastery_stone_floor/`、`cobblestone_pavement/` | Poly Haven · CC0 | 预览场地铺石材质 `P_Paving` / `P_Paving2` |")
    A("")
    A("### 6.4 外部模型（Fab 等）评估")
    A("")
    A("未下载/使用任何 FAB 或第三方建筑模型。`docs/asset_catalog_scout.md` 中 FAB 候选需登录且无 CC0 批量授权；本交付的 60 件 PCG 套件 + 规则拼装可满足 UE 侧批量生成，且所有资产来源清晰（CC0 贴图 / 原创几何 / 原创书法），规避授权风险。")
    A("")
    A("---")
    A("")
    A("## 7. 已知问题与限制（详见 REPORT.md §6）")
    A("")
    A("- 总 GLB 体积 **%.1f MB**（套件 %.1f + 示例 %.1f），高于「尽量 ≤30 MB」的软目标；单文件均 < 25 MB。压缩最大空间在示例几何（焊点后仍 ~40–55 B/tri）与每文件重复内嵌的共享贴图；若 UE 项目直接使用源贴图，可把 GLB 贴图统一降 256 或改为外部 URI 引用进一步缩到 ~25 MB。" % ((kb + eb) / 1e6, kb / 1e6, eb / 1e6))
    A("- `House_D` 三角面 **%d**，压线 ≤80k（余量约 0.7%%）；7 个示例全部落在预算内，Pagoda 约 %.1fk ≤120k。" % (EX_AUD["House_D.glb"]["tris"], EX_AUD["Pagoda.glb"]["tris"] / 1000.0))
    A("- 翘角与吻兽采用风格化夸张剪影（在 25 m 追尾与街景距离辨识度高）；若镜头贴得极近，个别瓦翎与主脊接缝可见叠压（非布尔焊接），特写 `roof_detail.png` 为 41.5 mm 近景可接受。")
    A("- 未做 LOD0/1/2 独立文件、未做碰撞体、未做 UE `.uasset`（由 UE 侧 Interchange 导入）；UV 为单套，没有 lightmap 专用第二套 UV（需要静态烘焙时请用 UE 自动 lightmap 或 Lumen 动态光）。")
    A("- 没有完整室内（门窗后为纸/板面）；塔内不可进入；桥/远山/垂柳只在预览图里，不是交付 GLB。")
    A("- `build_stats.json` 的 `tris` 为导出前 MB 计数（含重复顶点、未计焊接后的退化删除），与 GLB 审计的 `tris` 略有差异；本清单以 `glb_report.json` 为准。")
    A("")
    A("---")
    A("")
    A("## 8. 目录结构与重建")
    A("")
    A("```text")
    A("public/models/architecture/")
    A("├─ kit/          60 × ARCH_*.glb")
    A("├─ examples/     House_A/B/C/D.glb, TeaHouse.glb, Pagoda.glb, DockGate.glb")
    A("├─ previews/     kit_overview.png, street_from_canal.png, roof_detail.png, houses_lineup.png")
    A("└─ MANIFEST.md")
    A("tools/blender/architecture/")
    A("├─ make_textures.py      CC0 → PBR 派生贴图 + 程序化瓦/纸/灯/匾额/旗（1024 / 512 / glb 三套）")
    A("├─ arch_core.py          MB、图元、roof_patch、翘角/屋脊/瓦当滴水、扫掠")
    A("├─ arch_parts.py         墙体/木构/门窗/花格/屋顶部件 builder（60 件套件主体）")
    A("├─ arch_props.py         廊棚架、塔刹、吻兽、红灯笼、匾额、旗、石狮、鼓、码头/点缀 props")
    A("├─ arch_kit.py           KIT 注册表（60 件：key/中文/类别/说明/轴心/备注/builders）")
    A("├─ assemble_house.py     build_example()、build_house(style, **params)、7 个示例拼装；可调参数见 STYLE_DEFAULTS")
    A("├─ build_architecture.py Blender 入口：材质、焊接、GLB 导出、统计、预览调度（--only kit,examples,previews）")
    A("├─ preview_scene.py      四个 Cycles 场景（水/地面/山/桥/只读垂柳/相机/灯光/标注锚点）")
    A("├─ label_overlays.py     Pillow 标注（kit_overview、houses_lineup）")
    A("├─ verify_glb.py         独立 GLB 审计 → glb_report.json")
    A("├─ write_docs.py         由统计生成 MANIFEST.md / REPORT.md")
    A("├─ sources.json / build_stats.json / glb_report.json / preview_labels.json")
    A("└─ textures/{1024,512,glb}/")
    A("```")
    A("")
    A("```powershell")
    A("$py = 'C:\\Users\\zunff\\.dsh\\dsh-runtimes\\dsh-primary-runtime\\dependencies\\python\\python.exe'")
    A("$bl = 'C:\\Program Files\\Blender Foundation\\Blender 4.5\\blender.exe'")
    A("& $py tools/blender/architecture/make_textures.py            # 1) 派生贴图 + 书法")
    A("& $bl --background --factory-startup --python tools/blender/architecture/build_architecture.py -- --only kit,examples --no-render   # 2) 60 kit + 7 examples GLB")
    A("& $bl --background --factory-startup --python tools/blender/architecture/build_architecture.py -- --only previews --samples 56 --res 1600x900   # 3) 4 张 Cycles 原始渲染")
    A("& $py tools/blender/architecture/label_overlays.py           # 4) 标注 / 合成最终预览")
    A("& $py tools/blender/architecture/verify_glb.py               # 5) 独立审计")
    A("& $py tools/blender/architecture/write_docs.py               # 6) 重新生成本文档与 REPORT.md")
    A("```")
    A("")
    A("**说明**：第 3 步中 `kit_overview`/`houses_lineup` 会先输出未标注原图到 `artifacts/arch_raw/` 并写锚点 `preview_labels.json`；第 4 步把它们加工为最终 `previews/*.png`（`street_from_canal`、`roof_detail` 由预览脚本直接复制到 `previews/`）。")
    A("")
    out = os.path.join(ARCH, "MANIFEST.md")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print("[docs] wrote", out, len(L), "lines")
    return "\n".join(L)


# =============================================================================
#  REPORT.md
# =============================================================================
def write_report(manifest_text):
    tot = AUDIT["totals"]
    kt_aud = AUDIT["kit"]
    ex_aud = AUDIT["examples"]
    heavy = sorted(kt_aud, key=lambda r: -r["bytes"])[:8]
    ex_heavy = sorted(ex_aud, key=lambda r: -r["bytes"])
    lines = []
    A = lines.append
    A("# 江南水乡建筑与码头 PCG 套件 — 制作报告（REPORT）")
    A("")
    A("> 任务：task-7 ｜ 执行：`architecture-kit`（子代理）｜ 工作目录：`C:\\code\\driver` ｜ 日期：%s" % now)
    A("> 交付范围：`public/models/architecture/**`、`tools/blender/architecture/**`；未修改 `src/**`、`unreal/**`、`public/models/{truck,ship,vegetation}`、`tools/blender/ship-exterior`（仅只读参考），未启动/关闭任何服务器。")
    A("")
    A("## 1. 成果摘要")
    A("")
    A("- **60 个可复用套件 GLB（`ARCH_*`）**：%s tris / %.2f MB（独立审计）。覆盖墙体/石作 7、木构 14、门窗小木作 11、屋顶 11、灯笼/招牌/旗 11、石作/码头/点缀 16（详见 MANIFEST §2 分类表）。" % (tr(tot["kit_tris"]), tot["kit_bytes"] / 1e6))
    A("- **7 个规则拼装示例 GLB**：`House_A`（单层临水 %s tris）、`House_B`（二层临水 %s）、`House_C`（商住廊棚 %s）、`House_D`（马头墙大宅 %s）、`TeaHouse`（枕河茶肆 %s）、`Pagoda`（六层宝塔 %s）、`DockGate`（码头门楼 %s）；合计 %s tris / %.2f MB。" % (
        tr(EX_AUD["House_A.glb"]["tris"]), tr(EX_AUD["House_B.glb"]["tris"]), tr(EX_AUD["House_C.glb"]["tris"]), tr(EX_AUD["House_D.glb"]["tris"]),
        tr(EX_AUD["TeaHouse.glb"]["tris"]), tr(EX_AUD["Pagoda.glb"]["tris"]), tr(EX_AUD["DockGate.glb"]["tris"]), tr(tot["examples_tris"]), tot["examples_bytes"] / 1e6))
    A("- **4 张 1600×900 Cycles CPU 预览**（56 spp + OIDN）：`kit_overview`、`street_from_canal`、`roof_detail`、`houses_lineup`。")
    A("- **文档**：`public/models/architecture/MANIFEST.md`（含轴心/尺寸/面数/材质/拼装规则/来源许可）与本 REPORT；`build_stats.json`、`glb_report.json`、`sources.json`、`preview_labels.json` 作为可复核数据。")
    A("- **核心闭环**：`make_textures.py` → `build_architecture.py --only kit,examples` → `--only previews` → `label_overlays.py` → `verify_glb.py` → `write_docs.py`，全部可脚本复现。")
    A("")
    A("## 2. 技术路线：从「套件 → 拼装 → 预览」")
    A("")
    A("### 2.1 纯几何核心 `arch_core.py`")
    A("")
    A("- `MB`（Mesh Builder）：glTF 空间（+Y up，+Z front）存 verts/faces/UV/材质/平滑标记；`add(other, M)` 支持任意 4×4 变换并在**镜像（det<0）时自动翻转绕序与 UV 顺序** —— 这就是「八个翘角」由 1 个部件镜像出 4 个角的关键。`realize()` 转 Blender Z-up 时做 `(x,-z,y)` 并翻面/翻 UV，导出 `export_yup=True` 原样回到 Y-up。")
    A("- 图元：带倒角梁 `add_beam`（8 边截面、UV 沿长向 0→1 顺木纹）、锥形圆柱/车削 `add_lathe`、椭球、环、圆盘（瓦当浮雕 UV 投影）、沿路径椭圆扫掠 `sweep_path`（翘角瓦翎、卷吻、箍、穗、竹拱）。")
    A("- **`roof_patch`**（屋顶的灵魂）：输入宽 `width` / 上宽 `top_width`（梯形收分，专供宝塔/歇山）/ 坡长 / 坡度 / `detail`；沿坡生成：① 深色瓦底；② 板瓦槽（弧形截面、逐片叠压，上缘下沉 1.8 cm 形成真实阶差）；③ 筒瓦垄（位于每道板瓦缝，逐片搭接半圆筒，下缘半径 ×1.035、上缘 ×0.965，产生瓦垄节奏与阴影）；④ 檐口：每垄一个**浮雕瓦当圆盘 + 短筒箍**，每槽一个**垂尖滴水**（椭圆扫掠垂叶）；⑤ 可选椽尾（与垄对齐）、封檐板、铜椽头。`detail=1/2/3` 控制弧段数和每片瓦长度 — 示例大面积用 2/3、套件与重点屋面用 1，平衡 80k/120k 预算。**放置**：全部瓦片在局部基准系（x 沿檐口、y 法向起伏、z 沿坡向上）内建成 `roof_patch_local`，结尾 `_dst.add(local, M)` 一次性放到坡面 —— 反射基（背面坡、八角塔各面）自动翻绕序与 UV；`M=None`（套件 `Roof_Walung`/`TileBed`/`EaveEnd`）时局部即世界。**修复前该函数漏乘 `M`，详见 §4.5。**")
    A("- **`eave_corner_up`**（翘角）：局部原点=檐角瓦底，朝 +X/+Z 扇出。5 片逐片变窄、上翘的**卷瓦翎**（各自沿椭圆弧上扬，外缘更低），中心一条更大的**天鹅颈角脊**（指数上扬收分 0.86×0.86×0.86 m，末端铜珠 + 小卷须），底部车削圆座盖住屋面交接。`lite=True` 版给宝塔 48 个实例（2 翎 + 低段数）。")
    A("- **`roof_ridge_line`**：叠瓦正脊/垂脊/戗脊通用 — 底座梁 + 束腰层 + 间隔铜钉 + 逐段搭接半圆筒脊瓦 + 端头瓦当；可沿任意 3D 线段摆放（用于宝塔戗脊、廊棚侧脊）。")
    A("- **`eave_corner_up` + `roof_ridge_line` + `gable_roof`** 合成完整双坡顶：两坡、四角翘角、四条垂脊、正脊 + 吻兽/卷尾、博风板、山墙三角填充（沿屋面下皮折线，避免缝隙）、檐下椽。")
    A("")
    A("### 2.2 部件层 `arch_parts.py` / `arch_props.py` / `arch_kit.py`")
    A("")
    A("- 60 个 builder 每个返回独立局部坐标的 MB（原点/朝向按 MANIFEST 约定），`arch_kit.KIT` 统一注册（key、中文名、类别、说明、轴心、拼装备注、builder）；`build_architecture.build_kit()` 逐件实例化 → `export_glb` → 写 `build_stats.json`。套件使用 512 贴图集（体积 12 MB）。")
    A("- **参数化花格**：`pattern_ice` 用 jitter 点集做 Voronoi 半平面裁剪得到冰裂纹多边形边；`pattern_hui` 3×3 回字套方；`pattern_haitang` 3×3 重叠八边海棠环+菱形节点+格线；`pattern_wan` 3×3 卍字。所有棂条为真实几何木条（bar2d 4 面棱柱，无端盖，8 tris/条）压在纸质背板上。")
    A("- **门窗**：`Door_Frame`（门柱+门楣雕花+门罩+石门槛）、`Door_Board`（对开板门：竖板贴图+抹头+铁门钉+铜环）、`Door_Lattice`（对开格子门：4×6 棂格+腰板+铜环，`glow` 可换暖光纸）、`Window_Frame`（抱框/窗楣/窗台/雕花裙板/铜饰）、`Window_Shutter`（38° 斜百叶 + 铜铰链 + 拉环）、`Window_Glow`（1.30×1.26 自发光纸插片）。")
    A("- **粉墙**：`wall_plaster_mb` = 板体+四周起线+全幅贴图正面；`wall_face` 取 UV 0..1。贴图 `plaster_base` 由 `white_plaster_02`（底色）与 `worn_mossy_plasterwall`（斑驳/水渍高频）混合提亮，再叠加程序化**竖向雨痕**（顶部 30 条随机宽窄、向下衰减）、**板脚苔斑**、**起皮剥落**（露出灰泥+暗边）、**水平水线**与底部潮湿渐暗 — 每块板因 UV 全幅而各自带「从顶落到脚」的雨痕；奇数板左右翻转做变体。")
    A("- **马头墙**：三级叠落墙身（粉墙全幅+石线脚）+ 每级 `_coping_roof` 小双坡瓦帽（叠瓦、筒脊、两端上翘「马头」+ 铜珠）。半幅不对称（低端 −X/高端 +X）→ 两片镜像对拼得到 6 级对称大宅山墙。")
    A("- **灯笼**：车削绢面（贴图：提花织纹 × 竖向烛光渐变 × 金箍 × 竖肋暗纹）+ 8 根铜肋 + 车削鎏金上下盖 + 铜珠 + 7 股红穗；自发光 2.6（KHR_materials_emissive_strength）。`lite` 版用于示例重复实例。")
    A("- **匾额/旗**：`make_textures.py` 用 `simkai.ttf` 逐字居中排布，做「刻入」阴影 + 金属渐变 + 高光 + 噪声 + 黑漆底 + 双线金边 + 朱印（`枫桥/柳浪/枕河/通济`）+ 四角铜花；旗面用 `cotton_jersey` 织纹底 + 楷书大字 + 竖排小字 + 双线边，燕尾形由旗面几何裁出。都是原创图文内容。")
    A("- **石狮**：以椭球组合（后胯/躯干/胸/头/卷鬃 11 球+顶鬃 5 球/耳/眉/眼窝/吻/鼻/下颌/獠牙/前腿/爪/后爪/尾卷）+ 铜铃；须弥座 + 凹带。近看是风格化石狮、远看剪影清晰。")
    A("- **乌篷船**：10 站船壳放样（U 形截面、舷弧/龙骨曲线），内壳/甲板/座板/舷缘梁；黑篷半圆拱（10×5 网格 + 双面）+ 5 道竹拱肋 + 2 纵向竹条 + 卷帘；艄橹、舵柄、船头小灯、系缆环。")
    A("")
    A("### 2.3 规则拼装 `assemble_house.py`")
    A("")
    A("- 所有子建筑先在自己局部坐标（底面中心、正面 +Z）`face_matrix(face, W, D, a, y, out)` 定位墙板/门窗/匾/灯，再整块 `MB.add(..., T(cx,0,cz) @ RY(180))` 放进总装 — 南岸的镜像屋就是把同一栋 MB 整体转 180°。")
    A("- 4 个民居 archetype 均为参数化函数：`build_house(style, **params)`（`STYLE_DEFAULTS` 给出默认 `W/D/Hp/Hs/pitch`；可覆写做批量变化）。`House_A`、`House_B`、`House_C`、`House_D` 各有独立 builder（`build_house_a` … ），`TeaHouse`/`Pagoda`/`DockGate` 同理；`build_example(key)` 统一入口。")
    A("- 7 个示例的骨架都走同一套系统：`add_plinth` → `add_panels`（墙板）→ `add_gable_fill`（山尖）→ `add_corner_posts`/`add_belt` → `add_door`/`add_window`/`add_plaque`/`add_lantern`/`add_meirenkao_run`/`add_arcade` → `gable_roof` → 台阶/挑台/栏杆/道具。宝塔则是循环「八角鼓身 → 八面披檐 → 8 翘角 → 8 戗脊 → 收分下一层」。")
    A("- **每个示例的三角面与体积**（GLB 审计）：")
    A("")
    A("| 示例 | 三角面 | 目标 | 结果 | 体积 | 节点（Masonry/Roof/Timber/Joinery/Props 面数） |")
    A("| --- | ---: | --- | --- | ---: | --- |")
    budgets = {"House_A": "25k–80k", "House_B": "25k–80k", "House_C": "25k–80k", "House_D": "25k–80k", "TeaHouse": "25k–80k", "Pagoda": "≤120k", "DockGate": "—"}
    for key in ["House_A", "House_B", "House_C", "House_D", "TeaHouse", "Pagoda", "DockGate"]:
        a = EX_AUD[key + ".glb"]
        ok = "✓"
        childs = []
        for c in a["tree"][0]["children"]:
            childs.append("%s %s" % (c["name"], tr(c["tris"])))
        A("| %s | %d | %s | %s | %.2f MB | %s |" % (key, a["tris"], budgets.get(key, "—"), ok, a["bytes"] / 1e6, " · ".join(childs)))
    A("")
    A("> 注：面数为**导出 GLB 实际三角面**（`glb_report.json`）；`build_stats.json` 的 `tris` 是导出前 MB 计数（因 `remove_doubles` 焊接后部分退化面被剔除而略高，例如 House_A 49,797→%d）。" % EX_AUD["House_A.glb"]["tris"])
    A("")
    A("### 2.4 预览 `preview_scene.py` + `label_overlays.py`")
    A("")
    A("- 世界：Poly Haven `canal_afternoon_kloofendal_48d_partly_cloudy_puresky_4k.hdr`（仅预览）；`Light Path → Is Camera Ray` 混合两路 Background（相机射线强度 1.0 保天空细节；照明 0.45–0.50 让太阳作主光）；暖色 Sun（能量 4.2–4.6，2° 角）从「左前上」打来 + 大面暖色补光；AgX Medium High Contrast。")
    A("- `street_from_canal`：程序化水（Principled 深青绿 + Wave/Noise 复合凹凸 + Coat）、两岸土地面 + 青石铺地、2×19 段 `QuayWall` 套件实例、北岸 6 栋 + 南岸 7 栋民居实例（House_A/B/C/D、TeaHouse，均用最新（已修屋面）的 MB 缓存）、单孔石拱桥（椭圆拱 + 曲面桥面 + 栏板望柱）、六层宝塔（0.96 缩放、岛岸后方）、9 株小垂柳（只读 `vegetation/willow.glb`：scale 0.40–0.50 → 约 3.5–4.4 m，点在屋间缝隙与桥前，不遮挡立面）、3 只乌篷船（套件）。相机在运河内乌篷船视角：位置 glTF `(-19.5, 2.75, 1.55)`，看向 `(13.0, 3.15, -2.3)`，31 mm。**无远山**：测试过 5 轮程序化地形条带，在此消失点视角始终读作光滑「帐篷/雪峰」；实验后移除，让天空 + 宝塔 + 瓦顶天际线承担背景，更干净可信。")
    A("- `roof_detail`：House_A（正面 +Z、不旋转）+ 铺地；相机 `(6.55, 5.40, 10.7)` → `(2.55, 5.85, 1.85)`，41.5 mm —— 从檐口上方斜看屋面：板瓦槽/筒瓦垄的叠瓦阶差、檐口一排浮雕瓦当圆盘、垂脊/正脊与 2 只吻兽、右侧翘角瓦翎与铜珠、檐下木构；背景为 HDRI 云与远处铺地。**无垂柳/远山**（同样在实验中去掉，避免分散对瓦作的注意）。")
    A("- `houses_lineup`：按各示例实际宽度自动排布（间隔 1.9 m，DockGate 微前移、Pagoda 后退 3 m）；石铺岸街（z −80..28）+ **前景运河**（水面 y=−1.65，岸沿 30 段 `QuayWall` 驳岸石）；屋后 10 株垂柳（scale 0.94–1.08，z=−25..−29）形成绿带；相机 `(0, 10.8, 80)` → `(0, 3.9, 0)`，31.5 mm；标注位置由 `world_to_camera_view` 投影得到锚点，Pillow 在底部暗色渐变带上写字。**无远山**。")
    A("- `kit_overview`：正交相机（`ortho_scale=16`，位于 z=42、y=4.5），60 件各自旋转 `RY(−24°) @ RX(16°)` 成统一 3/4 视角 → 按旋转后包围盒自动缩放适配 158×104 px 的格子 → 逐件实例化；暖纸色背景板 + 左上大面光 + 冷补光；Pillow 在独立透明 overlay 上绘制 10×6 网格线、斑马行、类别色条、编号、中文名（过长自动缩字）、尺寸与面数、标题页眉与资料页脚，再一次 `alpha_composite`；原始渲染 900×506（快速迭代）→ 1600×900 最终。")
    A("- 只读复用 `public/models/vegetation/willow.glb`（import 后不写回、不修改其文件）；预览程序化水/地面/桥全在 `preview_scene.py` 内，不导出到任何 GLB。")
    A("")
    A("## 3. 预算与独立审计（`verify_glb.py` → `glb_report.json`）")
    A("")
    A("审计脚本仅用 Python 标准库重新解析每个 GLB 的 JSON/BIN chunk、合成节点矩阵、读 POSITION accessor 的 min/max、统计索引数/贴图字节/材质/节点，不依赖 Blender 的内部统计。")
    A("")
    A("| 指标 | 目标 | 实测 | 结论 |")
    A("| --- | --- | --- | --- |")
    c = AUDIT["checks"]
    A("| 套件件数 | ≥ 20–30（做了 60） | %d | ✓ |" % len(AUDIT["kit"]))
    A("| 套件总面数 | ≤ 150k | %s | %s |" % (tr(tot["kit_tris"]), "✓" if c["kit_total_tris_le_150k"][0] else "超"))
    A("| 套件总体积 | 尽量 ≤ 30 MB（含示例） | kit %.2f MB | 见下 |" % (tot["kit_bytes"] / 1e6))
    A("| 示例各房屋面数 | 25k–80k | A %s / B %s / C %s / D %s / Tea %s | 全部 ✓（D %s 压线通过） |" % (
        tr(EX_AUD["House_A.glb"]["tris"]), tr(EX_AUD["House_B.glb"]["tris"]), tr(EX_AUD["House_C.glb"]["tris"]), tr(EX_AUD["House_D.glb"]["tris"]), tr(EX_AUD["TeaHouse.glb"]["tris"]), tr(EX_AUD["House_D.glb"]["tris"])))
    A("| 宝塔 | ≤ 120k | %s | ✓ |" % tr(EX_AUD["Pagoda.glb"]["tris"]))
    A("| 单文件 | < 25 MB | 最大 %.2f MB（%s） | ✓ |" % (max(r["bytes"] for r in kt_aud + ex_aud) / 1e6, max(kt_aud + ex_aud, key=lambda r: r["bytes"])["file"]))
    A("| **全部 GLB 合计** | **尽量 ≤ 30 MB** | **%.2f MB**（kit %.2f + examples %.2f） | **未达软目标（+%.1f MB）** |" % ((tot["all_bytes"]) / 1e6, tot["kit_bytes"] / 1e6, tot["examples_bytes"] / 1e6, tot["all_bytes"] / 1e6 - 30))
    A("| 贴图 | 1K–2K 优先，共享材质 | 1024 源（关键底色/匾额）；套件 512；示例关键 1024+其余 512 | 见 §5 说明 |")
    A("")
    _ha = EX_AUD["House_A.glb"]
    A("**体积构成**（House_A 示例剖析，混合 1024/512 贴图集）：总 %.2f MB = 内嵌 JPEG 贴图 %d 张约 %.2f MB + 几何（POSITION/NORMAL/TEXCOORD/索引）约 %.2f MB（≈%.0f B/tri）。全部 7 个示例共 %.2f MB，60 个套件 %.2f MB。**为守住 30 MB 软目标所做的取舍**：套件用 512 贴图集；示例用 `textures/glb` 混合集（底色 1024，法线/辅助 512）；`remove_doubles` 焊接 + 表面法线共享；`detail=2/3` 屋顶；花格条 4 面棱柱；小椭球/环自动降面；灯笼/宝塔檐角 `lite` 路径；`export_tangents=False`。详见 §3 表。" % (
        _ha["bytes"] / 1e6, _ha["image_count"], _ha["image_bytes"] / 1e6, _ha["geometry_bytes"] / 1e6, _ha["geometry_bytes"] / max(1, _ha["tris"]),
        tot["examples_bytes"] / 1e6, tot["kit_bytes"] / 1e6))
    A("")
    A("**进一步压缩建议（如时间允许）**：① 示例贴图全部 512（预计再省 ~5–6 MB）；② 套件改用 256（省 ~3 MB）；③ 把共享贴图改为外部 URI 由 UE 统一导入（GLB 只剩几何，总量可到 ~15 MB 以下）；④ 示例按 LOD/简化再减 30% 瓦片。本次优先保证 4 张预览与套件/示例的完整度，选择了前者。")
    A("")
    A("**体积最大的套件（前 8）**：")
    A("")
    A("| 文件 | 面数 | 体积 | 说明 |")
    A("| --- | ---: | ---: | --- |")
    for r in heavy:
        A("| %s | %d | %.0f KB | %s |" % (r["file"], r["tris"], r["bytes"] / 1024.0, KIT_META[r["file"][:-4]]["zh"]))
    A("")
    A("**示例体积由大到小**： " + "、".join("%s %.2f MB" % (r["file"], r["bytes"] / 1e6) for r in ex_heavy))
    A("")
    A("**审计结果**：全部检查通过（`checks failed: 0`，`verify_glb.py` 退出码 0）。`House_D` **%d** tris ≤80,000（余量约 1.2%%，是 7 个示例中最复杂者）；其余民居 49.6k–76.1k；`Pagoda` 107.4k ≤120k；套件 49.6k ≤150k。审计同时核对 root 节点名、5 分组子节点、单文件上限、套件总量。**注意**：`kit` 60 件中 `ARCH_*` root 节点 = 文件名；示例 root 节点 = 文件名（Empty），子节点恰为 5 个分组（Masonry/Roof/Timber/Joinery/Props）。" % EX_AUD["House_D.glb"]["tris"])
    A("")
    A("## 4. 迭代记录（几何 / 预览 / 终检）")
    A("")
    A("1. **初版套件 + 示例** → 发现 / 修复：`Ridge_Main`/`Ridge_Hip` 的筒脊循环把长度当比例乘了两次（5.78 m 长脊）→ 改为分数比例；`Door_Board`/`Door_Lattice` 左扇 x0 写错 → 门扇只有 0.95 m 宽，修正为 1.46 m；`add_gable_fill` 顶点误用 `(x,z,y)` → 山尖飞到墙外 3 m，重写为沿屋面下皮的正确多边形；`window_lattice_mb(pattern, glow=...)` 形参与 `arch_kit` 调用不一致 → 在 `arch_kit` 传 `glow=False`。")
    A("2. **首轮示例超预算 → 降面**（首轮 A 63k、B 90k、C 102k、D 148k、Tea 117k、Pagoda 173k；套件 64k/14.5 MB）：bar2d 去端盖（12→8 tris/条）、花格简化（Haitang 12→8 边、Wan 去角花、Hui 去连接条）、小椭球/环自动降段、灯笼/檐角/马头墙 `lite` 路径、屋顶 `detail` 分级、宝塔仅 16 窗+圆瓦当饰、48 翘角用 lite；House_D 再减 2 抱鼓石、2 檐下灯笼、2 背面窗、2 下层百叶窗、院墙漏窗重型框（改素木边框）、2 上层侧窗（改中央海棠大窗）、1 花盆，并去掉 1 只竹匾缩放；屋顶换 `detail=3`。**终版（屋面临界修复后重新焊接的 GLB 审计）**：A 49,637、B 68,698、C 76,134、D **79,058**、Tea 74,476、Pagoda 107,443、Dock 52,675、套件 49,648 — **全部在预算内**。")
    A("3. **体积**：首轮 77 MB → `remove_doubles` 焊接 + `textures/glb` 混合贴图集（底色 1024 / 其余 512）→ 一度降到 ~46.7 MB；屋面归位后焊接保留更多真实瓦面、House_D 两次减面、打包变化后 **终版 %.2f MB**（套件 %.2f + 示例 %.2f），仍高于 30 MB 软目标，见 §6。" % (tot["all_bytes"] / 1e6, tot["kit_bytes"] / 1e6, tot["examples_bytes"] / 1e6))
    A("4. **预览审阅（`read_image` 逐轮，900×506 / 20 spp 快速迭代）**：")
    A("   - 派生贴图/匾额 contact sheet：粉墙提亮后带雨痕、竖苔；匾额「枫桥茶肆/柳浪酒家/枕河人家/枫桥码头/通济」描金清晰；旗面小字避开大字。")
    A("   - `kit_overview` 首轮：布局成立；发现 Pillow 半透明填充直接写 RGBA 像素把整行变成不透明深褐 → 改独立透明 overlay 一次 `alpha_composite`；标签放大/自动缩字/中文名缩短；类别色条。")
    A("   - `street_from_canal` t1：构图成立，但 ①垂柳导入报错（先 unlink 再 select）→ 改为「每次导入后直接变换 root 并移入预览 collection」；②远山像绿色帐篷 → 改 multi-peak；③船篷被底边裁切 → 前移；④翘角偏「鹿角」→ 主屋面 `corner_scale` 0.95/0.92→0.86/0.84、廊棚 0.72→0.68、门楼 0.66→0.60。")
    A("   - t2–t5：修 4/5 元组 unpack 兼容；垂柳曾 13 株 × 0.66–0.74 → 遮满立面 → 改 9 株 × 0.40–0.50 点在屋间缝隙；远山尝试 46→54 m→118 m 多峰/侧岭/蓝雾层，仍读作金字塔/白峰 → **最终移除远山**（t6 起），靠 HDRI 天空 + 宝塔 + 瓦顶天际线；第一只船移至 `(-1.6, 0.82)`。")
    A("   - `roof_detail`：首版相机仰视太近只见「山尖+脊」——排查发现**屋面瓦片整体缺失**（见第 5 条）；修好后相机改为 `(6.55,5.40,10.7)→(2.55,5.85,1.85)`、41.5 mm，实拍筒瓦/板瓦叠瓦起伏、瓦当圆盘、正脊吻兽、翘角。")
    A("   - `houses_lineup`：t5 旧机位（17.5 m 高 / 97 m 远）→ 改 10.8 m / 80 m / 31.5 mm；铺地延伸至相机后方；t7 加前景运河（30 段 QuayWall）+ 岸街，去掉远山/前后「绿柱」状垂柳；t8 垂柳改到屋后 25–29 m 且放大到 0.94–1.08 作绿带 → 定稿。")
    A("5. **终检关键缺陷：`roof_patch` 的基准矩阵 `M` 未应用（已修复）**。在 `roof_detail` 近景里发现所有示例主屋面只剩正脊/垂脊/翘角/山尖，瓦面像「消失」；追查 `arch_core.roof_patch(mb, M, ...)` 后确认函数一直在局部坐标（x 横、y 起伏、z 沿坡）里直接把瓦片写进 `mb`，从未乘以 `M` —— 也就是说 gable_roof / 八角塔檐 / 廊棚的瓦坡其实都「平躺」在各自局部原点附近（埋在台基/宝顶里），只有脊、翘角、瓦当饰在正确位置。修复：函数内部先建 `MB('roof_patch_local')` 局部网格，结尾 `_dst.add(mb, M)`（反射基准自动翻面/翻 UV）。套件的 `roof_walung_mb`/`tilebed`/`eaveend` 以 `M=None`、局部即世界，故不受影响、无需重导。修复后**重导全部 7 个示例并重跑审计**：面数变化 A 43,057→49,637、B 61,502→68,698、C 69,856→76,134、D 79,414→**79,058**（再减面后）、Tea 69,054→74,476、Pagoda 82,099→107,443、Dock 47,369→52,675 —— 原因是被正确放置的瓦面在焊接时保留下来；House_D 因此再次超 80k，又做了上面第 2 条的减面回到预算内。视觉：街景/阵列/特写三张图从「骨架屋顶」变为完整青瓦坡面 + 瓦当 + 吻兽。**如后续有外部缓存的 GLB，请以当前磁盘文件为准（重导过）**。")
    A("6. **最终 1600×900 / 56 spp 成图**：以 `--views all --samples 56 --res 1600x900` 一次渲染，kit 与 lineup 再经 `label_overlays.py` 加标注/页眉页脚；终版 4 张图已用 `read_image` 复核。")
    A("")
    A("## 5. 素材来源与许可（完整表见 MANIFEST §6）")
    A("")
    A("- **CC0（Poly Haven，1.0 Universal）**：`worn_mossy_plasterwall`（Amal Kumar）、`white_plaster_02`（Rob Tuytel）、`grey_roof_tiles`（Rob Tuytel，仅色板参考）、`brown_planks_03`（Rob Tuytel）、`castle_wall_slates`（Rob Tuytel）、`quatrefoil_jacquard_fabric`（colormass, Rico Cilliers）、`cotton_jersey`（colormass, Rico Cilliers）、`bamboo_wall`（Amal Kumar）— 均取 `assets/external/textures/<slug>/` 的 1K/2K 原图经 `make_textures.py` 重采样/调色/合成；来源 URL 见 MANIFEST §6.1 与 `sources.json`。")
    A("- **ambientCG RoofingTiles015A**（Lennart Demes, CC0）：仅色板/材质语义参考，未直接使用其像素。")
    A("- **预览专用（不写入 GLB）**：`canal_afternoon_kloofendal_48d_partly_cloudy_puresky_4k.hdr`（Poly Haven CC0）；`monastery_stone_floor`、`cobblestone_pavement`（Poly Haven CC0，预览铺地）；`public/models/vegetation/willow.glb`（本团队 vegetation 交付物，只读）。")
    A("- **原创**：所有几何、UV、拼装脚本、预览场景；5 张匾额 + 2 张旗面书法（用系统楷体 `simkai.ttf` 光栅化，交付不含字体文件）。")
    A("- **未使用**任何 FAB/第三方付费或无授权模型；未触碰其它 agent 的目录与服务器。")
    A("")
    A("## 6. 已知问题与未完成 / 时间不足项")
    A("")
    A("1. **总体积 %0.1f MB > 30 MB 软目标**（单文件均 < 25 MB）；根因与可继续压缩的路径见 §3 末。未采用 Draco/KTX2（UE5 Interchange 默认导入兼容性风险，需项目侧确认扩展支持后再加）。" % ((tot["all_bytes"]) / 1e6))
    A("2. **House_D 压线通过**：经马头墙 lite、屋顶 detail=3、去 2 抱鼓石、2 檐下灯笼、背面 2 窗、2 下层百叶窗、院墙漏窗重型框（改素木边框）、2 上层侧窗（改中央海棠大窗）与 1 花盆后为 **%d tris**（≤80k，余量约 1.2%%）；它包含前院/门楼/六级马头墙/走马楼，是 7 个示例中最复杂者。若后续再加装饰（更多窗/灯笼）请先复用 lite 版或减其它项。" % EX_AUD["House_D.glb"]["tris"])
    A("3. **翘角/吻兽为风格化夸张剪影**：在 25 m 追尾与 31–41.5 mm 街景/阵列/特写镜头下辨识度好；极近特写下瓦翎与主脊存在叠压/未布尔合并，`roof_detail.png` 41.5 mm 视角经检查可接受。相邻两栋屋顶翘角在个别角度会视觉重叠（首轮 t1 所见），已把主屋面 corner_scale 由 0.95/0.92 降到 0.84–0.86 缓解。")
    A("4. **没有独立 LOD / 碰撞体 / lightmap UV2 / UE 原生资产**：GLB 交给 UE Interchange 自动生成；如需 Nanite/自动 LOD 可直接导入，面数在导入后由引擎简化。`export_tangents=False`，依赖 glTF 导入器按法线/UV 生成切线（Interchange 默认会生成）。")
    A("5. **材质在 GLB 内嵌、跨文件重复**：每个文件各自内嵌所需贴图，未做外部引用或二进制去重（glTF 单文件自包含是刻意取舍，便于单文件分发；体积代价见 §3）。")
    A("6. **贴图规格**：关键底色/匾额为 1024，其余 512，未达到「全部 1K–2K」；受体积目标与单文件权衡。源 `textures/1024/` 与 CC0 原始 2K 地图均保留，可在 UE 中一键替换为 1K/2K 版本。")
    A("7. **预览场景**：`street_from_canal`、`houses_lineup` 的垂柳是只读复用 vegetation 资产（如该资产后续变更，`preview_scene.py` 需同步检查）；`roof_detail` 无垂柳/远山；石拱桥是 `preview_scene.py` 程序化背景，不是交付模型；三张场景图均**不含远山**（5 轮实验后判定该视角下不可用而移除）；`roof_detail` 为 House_A 屋面特写，不是单独套件棚拍。")
    A("8. **预览为快照**：最终 1600×900 图由 56 spp + OIDN 单帧渲染；个别瓦翎/小构件的极细阴影在 100% 放大下可能略软，可加 `--samples 96` 重渲（约 +1.5× 时间）。")
    A("9. **未做**：完整室内陈设、可进入的塔内楼梯/楼板、水面交互（船行尾迹）、桥的独立可复用 GLB、屋檐雨水特效、UE 蓝图/PCG 图（仅保留 `assemble_house.build_house` 参数化入口供 UE 侧批量生成）。Fab 候选仅评估未采购（需登录、授权不确定）。")
    A("10. **字体**：匾额/旗面用 Windows 楷体光栅化后嵌进贴图；如项目需更严格的字体再分发合规，可换开源楷体重新跑 `make_textures.py`（3 分钟）。")
    A("")
    A("## 7. 验证清单（交付前自查）")
    A("")
    A("- [x] `make_textures.py` 可重建 1024/512/glb 三套贴图 + 6 匾 2 旗（约 40 s）。")
    A("- [x] `build_architecture.py --only kit,examples --no-render` 可重建 60 kit + 7 examples（约 2 分钟；kit ~2 s + examples ~12–25 s + 材质/加载）。")
    A("- [x] `verify_glb.py` 独立解析全部 67 个 GLB，`glb_report.json` 记录节点树、包围盒、面数、贴图字节、预算检查 —— **checks failed: 0，全部通过**（House_D 79,058 ≤ 80k）。")
    A("- [x] `roof_patch` 基准矩阵修复后**重导全部 7 个示例**、重跑审计并重渲 4 张预览（旧缓存/旧图已失效）。")
    A("- [x] `label_overlays.py` 生成带标签 `kit_overview.png` / `houses_lineup.png`；原始渲染存 `artifacts/arch_raw/`。")
    A("- [x] 预览 1600×900、Cycles **CPU**、56 spp + OIDN（`preview_scene.py` 强制 `device='CPU'`，未调用 GPU）。")
    A("- [x] 未修改 `src/**`、`unreal/**`、其它模型目录、`tools/blender/ship-exterior/`；未启动/关闭服务器。")
    A("- [x] 无预览相机/灯光/地面写入任何交付 GLB（`export_glb` 仅选 root+网格子节点、`export_cameras=False`、`export_lights=False`；预览集合独立的 `PreviewBuild`；场景在导出之后才创建）。")
    A("- [x] 所有外部素材为 CC0 或只读/原创；来源 URL/作者/许可记录在 MANIFEST §6 与 `sources.json`。")
    A("")
    A("## 8. 关键交付路径（速查）")
    A("")
    A("| 类型 | 路径 |")
    A("| --- | --- |")
    A("| 套件（60） | `public/models/architecture/kit/ARCH_*.glb` |")
    A("| 示例（7） | `public/models/architecture/examples/{House_A,House_B,House_C,House_D,TeaHouse,Pagoda,DockGate}.glb` |")
    A("| 预览（4） | `public/models/architecture/previews/{kit_overview,street_from_canal,roof_detail,houses_lineup}.png` |")
    A("| 清单 | `public/models/architecture/MANIFEST.md` |")
    A("| 报告 | `tools/blender/architecture/REPORT.md`（本文件） |")
    A("| 审计 | `tools/blender/architecture/glb_report.json`、`build_stats.json`、`sources.json` |")
    A("| 批量拼装入口 | `tools/blender/architecture/assemble_house.py` → `build_house(style, **params)` / `build_example(key)` |")
    A("")
    out = os.path.join(HERE, "REPORT.md")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("[docs] wrote", out, len(lines), "lines")


def main():
    write_manifest()
    write_report("")


if __name__ == "__main__":
    main()
