#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
label_overlays.py - Pillow post-pass: turns raw Cycles renders into the labelled deliverables
(kit_overview.png, houses_lineup.png).  Art views are copied by preview_scene directly.

    python tools/blender/architecture/label_overlays.py

Reads preview_labels.json (written by preview_scene.run_previews) + build_stats.json.
"""
import json
import os
import shutil

from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
PREV = os.path.join(ROOT, "public", "models", "architecture", "previews")
STATS = os.path.join(HERE, "build_stats.json")
LABELS = os.path.join(HERE, "preview_labels.json")

F_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"
F_REG = r"C:\Windows\Fonts\msyh.ttc"
F_KAI = r"C:\Windows\Fonts\simkai.ttf"
F_MONO = r"C:\Windows\Fonts\consola.ttf"

INK = (46, 36, 26)
INK_SOFT = (104, 86, 66)
INK_FAINT = (150, 132, 108)
PAPER = (238, 231, 216)
ACCENT = (150, 58, 36)
CAT_COLORS = {
    "墙体": (112, 104, 92), "木构": (116, 72, 42), "门窗": (80, 100, 96), "屋顶": (58, 74, 86),
    "灯笼": (170, 62, 38), "招牌": (152, 96, 34), "石作": (110, 112, 104), "码头": (68, 86, 90), "点缀": (86, 108, 62),
}


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.truetype(F_REG, size)


def load_rgb(path):
    return Image.open(path).convert("RGB")


def add_gradient_top(img, height=92, color=(24, 18, 12), alpha=168):
    w, h = img.size
    ov = Image.new("RGBA", (w, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for y in range(height):
        a = int(alpha * (1.0 - y / height) ** 1.6)
        d.line([(0, y), (w, y)], fill=(*color, a))
    img.paste(ov, (0, 0), ov)


def add_gradient_bottom(img, height=108, color=(22, 17, 12), alpha=205):
    w, h = img.size
    ov = Image.new("RGBA", (w, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for y in range(height):
        a = int(alpha * (y / height) ** 1.35)
        d.line([(0, y), (w, y)], fill=(*color, a))
    img.paste(ov, (0, h - height), ov)


def draw_text(d, xy, text, fnt, fill, anchor="la", shadow=None):
    if shadow:
        d.text((xy[0] + shadow[0], xy[1] + shadow[1]), text, font=fnt, fill=shadow[2], anchor=anchor)
    d.text(xy, text, font=fnt, fill=fill, anchor=anchor)


def fmt_dims(dims):
    return "×".join(("%.2f" % v).rstrip("0").rstrip(".") for v in dims) + " m"


SHORT_ZH = {
    "Wall_Dado_Wood": "木护板·墙裙", "Window_Lattice_Ice": "窗棂·冰裂纹", "Window_Lattice_Hui": "窗棂·回纹",
    "Window_Lattice_Haitang": "窗棂·海棠", "Window_Lattice_Wan": "窗棂·万字", "Roof_EaveEnd": "檐口·瓦当滴水",
    "Plaque_Tea": "匾额·茶肆", "Plaque_Wine": "匾额·酒家", "Plaque_Zhenhe": "匾额·枕河", "Plaque_Dock": "匾额·码头",
    "Plaque_Tongji": "匾额·通济", "Flag_Wine": "酒旗·柳浪", "Flag_Tea": "布招·枫桥", "FlowerPot": "花盆·黄杨",
    "Railing_Meirenkao": "美人靠", "Window_Glow": "暖光窗纸片", "Ridge_Wenshou": "吻兽·鸱吻", "Pagoda_Finial": "宝顶·塔刹",
    "Eave_Rafter_Set": "檐下椽木段", "Window_Shutter": "窗板·百叶", "Door_Lattice": "格子门", "Stair_Wood": "木楼梯",
}


def label_kit(entry, stats):
    raw = entry["raw"]
    base = load_rgb(raw).convert("RGBA")
    W, H = base.size
    sx = W / 1600.0; sy = H / 900.0
    cells = entry["cells"]
    kit_by_key = {e["key"]: e for e in stats.get("kit", [])}
    fig = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(fig)

    # ---- subtle row tints + cell rules (drawn on a transparent overlay, composited once below)
    for row in range(6):
        if row % 2 == 1:
            x0 = cells[0]["x_px"] * sx; x1 = (cells[row * 10 + 9]["x_px"] + cells[row * 10 + 9]["w_px"]) * sx
            y0 = cells[row * 10]["y_px"] * sy; y1 = (cells[row * 10]["y_px"] + cells[row * 10]["h_px"]) * sy
            d.rectangle([x0, y0, x1, y1], fill=(92, 70, 46, 15))
    for c in cells:
        x = c["x_px"] * sx; y = c["y_px"] * sy; w = c["w_px"] * sx; h = c["h_px"] * sy
        d.line([(x, y), (x, y + h)], fill=(86, 66, 44, 36), width=1)
    for row in range(7):
        if row < 6:
            y = cells[row * 10]["y_px"] * sy
        else:
            y = (cells[59]["y_px"] + cells[59]["h_px"]) * sy
        x0 = cells[0]["x_px"] * sx; x1 = (cells[59]["x_px"] + cells[59]["w_px"]) * sx
        d.line([(x0, y), (x1, y)], fill=(86, 66, 44, 46), width=int(round(max(1, sx))))

    # ---- labels
    for c in cells:
        x = c["x_px"] * sx; y = c["y_px"] * sy; w = c["w_px"] * sx; h = c["h_px"] * sy
        st = kit_by_key.get(c["key"], {})
        dims = st.get("dims", [0, 0, 0]); tris = st.get("tris", 0)
        col = CAT_COLORS.get(c["cat"], INK_SOFT)
        base_y = y + h - 29.0 * sy
        d.rounded_rectangle([x + 8 * sx, base_y + 2.5 * sy, x + 11.5 * sx, base_y + 15 * sy], radius=2 * sx, fill=(*col, 255))
        d.text((x + 16 * sx, base_y + 0.2 * sy), "%02d" % (c["idx"] + 1), font=font(F_MONO, int(round(11.5 * sx))), fill=(*INK_FAINT, 255))
        text = SHORT_ZH.get(c["key"], c["zh"])
        fz = 15.0
        while fz > 9.5 and d.textlength(text, font=font(F_BOLD, int(round(fz * sx)))) > (w - 56 * sx):
            fz -= 0.5
        d.text((x + 34 * sx, base_y - 2.4 * sy), text, font=font(F_BOLD, int(round(fz * sx))), fill=(*INK, 255))
        sub = "%s  ·  %s tris" % (fmt_dims(dims), ("%.1fk" % (tris / 1000.0)) if tris >= 1000 else str(tris))
        d.text((x + 16 * sx, base_y + 16.5 * sy), sub, font=font(F_REG, int(round(9.6 * sx))), fill=(*INK_SOFT, 255))

    # ---- header & footer bands (opaque paper strips) + text
    hh = int(66 * sy)
    d.rectangle([0, 0, W, hh], fill=(238, 231, 216, 252))
    d.line([(int(18 * sx), hh), (W - int(18 * sx), hh)], fill=(*INK, 120), width=max(1, int(round(1.2 * sy))))
    tt = font(F_KAI, int(round(30 * sx)))
    d.text((int(24 * sx), int(8 * sy)), "山海之间", font=tt, fill=(*INK, 255))
    tw = d.textlength("山海之间", font=tt)
    d.text((int(24 * sx + tw + 18 * sx), int(12 * sy)), "江南水乡建筑 PCG 套件", font=font(F_BOLD, int(round(22 * sx))), fill=(*INK, 255))
    d.text((int(24 * sx + tw + 20 * sx), int(41 * sy)), "JIANGNAN ARCHITECTURE KIT  ·  60 reusable ARCH_* parts  ·  kit + rule-based assembly  ·  1 unit = 1 m",
           font=font(F_REG, int(round(11.0 * sx))), fill=(*INK_SOFT, 255))
    d.text((W - int(24 * sx), int(15 * sy)), "glTF 2.0 · Y-up · front +Z", font=font(F_MONO, int(round(11.5 * sx))), fill=(*INK_SOFT, 255), anchor="ra")
    d.text((W - int(24 * sx), int(34 * sy)), "Cycles CPU · 1600×900 · CC0 PBR + original calligraphy", font=font(F_REG, int(round(10.5 * sx))), fill=(*INK_SOFT, 255), anchor="ra")
    fy = H - int(26 * sy)
    d.rectangle([0, fy, W, H], fill=(238, 231, 216, 252))
    d.line([(int(18 * sx), fy), (W - int(18 * sx), fy)], fill=(*INK, 100), width=1)
    kt = stats.get("kit_totals", {})
    ft = "public/models/architecture/kit/ARCH_*.glb   ·   %d parts  ·  %s tris  ·  %.1f MB   ·   pivots, bounds, materials, assembly rules → MANIFEST.md" % (
        kt.get("count", 60), ("%.1fk" % (kt.get("tris", 0) / 1000.0)), kt.get("bytes", 0) / 1e6)
    d.text((int(24 * sx), fy + int(7 * sy)), ft, font=font(F_REG, int(round(10.2 * sx))), fill=(*INK_SOFT, 255))

    img = Image.alpha_composite(base, fig)
    out = entry["out"]
    img.convert("RGB").save(out, optimize=True)
    print("[label] kit_overview ->", out, img.size)


def label_lineup(entry, stats):
    raw = entry["raw"]
    img = load_rgb(raw).convert("RGBA")
    W, H = img.size
    sx = W / 1600.0; sy = H / 900.0
    by_key = {e["key"]: e for e in stats.get("examples", [])}
    try:
        with open(os.path.join(HERE, "glb_report.json"), "r", encoding="utf-8") as f:
            gr = json.load(f)
        for e in gr.get("examples", []):
            k = e["file"][:-4]
            if k in by_key:
                by_key[k] = dict(by_key[k]); by_key[k]["tris"] = e["tris"]; by_key[k]["dims"] = e["dims"]
    except Exception:
        pass
    add_gradient_bottom(img, int(112 * sy), color=(20, 15, 11), alpha=214)
    add_gradient_top(img, int(74 * sy), color=(20, 15, 11), alpha=130)
    d = ImageDraw.Draw(img, "RGBA")
    # title
    d.text((int(26 * sx), int(12 * sy)), "江南水乡建筑套件 · 组装示例阵列", font=font(F_KAI, int(round(28 * sx))), fill=(250, 242, 226, 255), shadow=(2, 2, (0, 0, 0, 160)))
    d.text((int(28 * sx), int(46 * sy)), "HOUSES LINEUP  —  House_A / House_B / House_C / House_D  ·  TeaHouse  ·  Pagoda  ·  DockGate",
           font=font(F_REG, int(round(11 * sx))), fill=(236, 224, 204, 245), shadow=(1, 1, (0, 0, 0, 150)))
    d.text((W - int(28 * sx), int(16 * sy)), "W × D × H in metres · 1 unit = 1 m · ground y = 0 · front +Z", font=font(F_MONO, int(round(10.3 * sx))), fill=(236, 224, 204, 235), anchor="ra")

    items = entry["items"]
    # two staggered caption rows (even / odd) so the 7 captions never collide even at the tight right-hand end
    for i, it in enumerate(items):
        st = by_key.get(it["key"], {})
        dims = st.get("dims", [0, 0, 0]); tris = st.get("tris", 0)
        y = H - int((50 if i % 2 == 0 else 94) * sy)
        name = it["label"].replace(" · ", "  ·  ")
        f1 = font(F_BOLD, int(round(15.5 * sx)))
        f2 = font(F_REG, int(round(10.2 * sx)))
        tw = d.textlength(name, font=f1)
        # dims from audit are [X, Y(up), Z(depth)] -> caption order W × D × H (legend top-right)
        sub = "%s  ·  %s tris" % (fmt_dims([dims[0], dims[2], dims[1]]), ("%.1fk" % (tris / 1000.0)) if tris >= 1000 else str(tris))
        tw2 = d.textlength(sub, font=f2)
        half = max(tw / 2.0, tw2 / 2.0)
        x = it["x_px"] * sx
        x = min(max(x, half + 30 * sx), W - half - 18 * sx)
        # small accent bar
        d.rounded_rectangle([x - half - 15 * sx, y + 2 * sy, x - half - 10 * sx, y + 17 * sy], radius=2 * sx, fill=(214, 164, 96, 240))
        d.text((x, y), name, font=f1, fill=(252, 246, 234, 255), anchor="ma", shadow=(1.5, 1.5, (0, 0, 0, 190)))
        d.text((x, y + 23 * sy), sub, font=f2, fill=(224, 210, 188, 240), anchor="ma", shadow=(1, 1, (0, 0, 0, 170)))

    out = entry["out"]
    img.convert("RGB").save(out, optimize=True)
    print("[label] houses_lineup ->", out, img.size)


def main():
    with open(LABELS, "r", encoding="utf-8") as f:
        doc = json.load(f)
    with open(STATS, "r", encoding="utf-8") as f:
        stats = json.load(f)
    views = doc.get("views", {})
    done = 0
    for vname, entry in views.items():
        if entry.get("kind") == "kit":
            label_kit(entry, stats); done += 1
        elif entry.get("kind") == "lineup":
            label_lineup(entry, stats); done += 1
    print("[label] processed", done, "labelled views")
    # any art view without label: if raw newer than final, copy
    for vname in ("street_from_canal", "roof_detail"):
        raw = os.path.join(ROOT, "artifacts", "arch_raw", vname + ".png")
        out = os.path.join(PREV, vname + ".png")
        if os.path.exists(raw) and (not os.path.exists(out) or os.path.getmtime(raw) > os.path.getmtime(out)):
            shutil.copyfile(raw, out)
            print("[label] copied", out)


if __name__ == "__main__":
    main()
