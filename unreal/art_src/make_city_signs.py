# -*- coding: utf-8 -*-
# M2.3 山海城 sign atlas generator (run with a Python that has Pillow: python unreal/art_src/make_city_signs.py).
# Produces:
#   unreal/art_src/city_signs.png                 4096x2048 unlit sign atlas (shops, billboards, road banners, vertical blades)
#   unreal/Source/Shanhai/ShanhaiCitySigns.generated.inl   enum + UV rect table consumed by ShanhaiCity.cpp
# Text is rendered with locally installed Windows fonts (msyhbd / simhei / arialbd / impact); the font files are NOT committed.
import os
import sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT_PNG = os.path.join(HERE, "city_signs.png")
OUT_INL = os.path.join(ROOT, "unreal", "Source", "Shanhai", "ShanhaiCitySigns.generated.inl")
AW, AH = 4096, 2560

F_BOLD = r"C:/Windows/Fonts/msyhbd.ttc"
F_BLACK = r"C:/Windows/Fonts/simhei.ttf"
F_IMPACT = r"C:/Windows/Fonts/impact.ttf"
F_ARIAL = r"C:/Windows/Fonts/arialbd.ttf"


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        try:
            return ImageFont.truetype(F_BLACK, size)
        except Exception:
            return ImageFont.load_default()


def hx(s):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (AW, AH), (10, 12, 18))
        self.d = ImageDraw.Draw(self.img)
        self.rects = []  # (name, x, y, w, h)

    def place(self, name, w, h):
        return name, w, h


def text_w(d, s, f):
    b = d.textbbox((0, 0), s, font=f)
    return b[2] - b[0], b[3] - b[1], b[0], b[1]


def draw_center(d, cx, cy, s, f, fill, spacing=0):
    if spacing:
        total = sum(text_w(d, ch, f)[0] for ch in s) + spacing * (len(s) - 1)
        x = cx - total / 2
        wmax = 0
        hmax = 0
        for ch in s:
            cw, chh, bx, by = text_w(d, ch, f)
            hmax = max(hmax, chh)
            wmax = max(wmax, chh)
        for ch in s:
            cw, chh, bx, by = text_w(d, ch, f)
            d.text((x - bx, cy - chh / 2 - by), ch, font=f, fill=fill)
            x += cw + spacing
        return total
    tw, th, bx, by = text_w(d, s, f)
    d.text((cx - tw / 2 - bx, cy - th / 2 - by), s, font=f, fill=fill)
    return tw


def draw_left(d, x, cy, s, f, fill, spacing=0):
    tw, th, bx, by = text_w(d, s, f)
    d.text((x - bx, cy - th / 2 - by), s, font=f, fill=fill)
    return tw


def logo(d, x, y, s, c1, c2):
    """small mountain + sun mark"""
    d.rectangle([x, y, x + s, y + s], fill=c1)
    d.polygon([(x + s * 0.16, y + s * 0.78), (x + s * 0.46, y + s * 0.26), (x + s * 0.62, y + s * 0.52),
               (x + s * 0.74, y + s * 0.36), (x + s * 0.88, y + s * 0.78)], fill=c2)
    d.ellipse([x + s * 0.60, y + s * 0.13, x + s * 0.82, y + s * 0.35], fill=c2)


def horizontal(cv, name, w, h, bg, fg, accent, title, sub, logo_on=True, tsize=None, bg2=None):
    d = cv.d
    x, y = cv.x, cv.y
    if bg2:
        for i in range(h):
            c = mix(hx(bg), hx(bg2), i / max(1, h - 1))
            d.line([(x, y + i), (x + w, y + i)], fill=c)
    else:
        d.rectangle([x, y, x + w - 1, y + h - 1], fill=hx(bg))
    # edge accents
    d.rectangle([x, y, x + w - 1, y + 5], fill=hx(accent))
    d.rectangle([x, y + h - 6, x + w - 1, y + h - 1], fill=hx(accent))
    lx = x + int(w * 0.032)
    tw_total = w - (int(w * 0.14) if logo_on else int(w * 0.07))
    if logo_on:
        s = int(h * 0.56)
        logo(cv.d, lx, y + (h - s) // 2, s, hx(accent), hx(bg))
        tx = lx + s + int(w * 0.028)
        tcx = tx + (x + w - int(w * 0.03) - tx) / 2
    else:
        tcx = x + w / 2
    ts = tsize or int(h * 0.47)
    ft = font(F_BOLD, ts)
    if sub:
        draw_center(d, tcx, y + h * 0.42, title, ft, hx(fg), spacing=int(ts * 0.06))
        fs = max(14, int(h * 0.155))
        draw_center(d, tcx, y + h * 0.775, sub, font(F_BOLD, fs), hx(accent), spacing=int(fs * 0.06))
    else:
        draw_center(d, tcx, y + h * 0.5, title, ft, hx(fg), spacing=int(ts * 0.06))
    return name, x, y, w, h


def billboard(cv, name, w, h, c1, c2, fg, accent, title, sub, tag="SHANHAI CITY"):
    d = cv.d
    x, y = cv.x, cv.y
    for i in range(h):
        c = mix(hx(c1), hx(c2), i / max(1, h - 1))
        d.line([(x, y + i), (x + w, y + i)], fill=c)
    # decorative sun & hills on the right
    r = int(h * 0.56)
    d.ellipse([x + w - int(h * 1.05), y + int(h * 0.12), x + w - int(h * 1.05) + r, y + int(h * 0.12) + r], fill=hx(accent))
    d.polygon([(x + w - int(h * 2.1), y + h), (x + w - int(h * 1.15), y + int(h * 0.52)), (x + w - int(h * 0.55), y + int(h * 0.78)),
               (x + w - int(h * 0.22), y + int(h * 0.62)), (x + w, y + h)], fill=mix(hx(c2), (0, 0, 0), 0.30))
    d.rectangle([x, y, x + w - 1, y + 10], fill=hx(accent))
    d.rectangle([x, y + h - 10, x + w - 1, y + h - 1], fill=hx(accent))
    ts = int(h * 0.36)
    ft = None
    while ts > 24:
        ft = font(F_BOLD, ts)
        if text_w(d, title, ft)[0] <= w - int(h * 1.42) - int(w * 0.055):
            break
        ts -= 4
    draw_left(d, x + int(w * 0.055), y + h * 0.43, title, ft, hx(fg))
    draw_left(d, x + int(w * 0.058), y + h * 0.74, sub, font(F_BOLD, int(h * 0.145)), hx(accent))
    draw_left(d, x + int(w * 0.058), y + h * 0.145, tag, font(F_ARIAL, int(h * 0.105)), hx(fg), spacing=6)
    # thin frame
    d.rectangle([x, y, x + w - 1, y + h - 1], outline=hx(accent), width=4)
    return name, x, y, w, h


def vertical(cv, name, w, h, bg, fg, accent, text, sub=""):
    d = cv.d
    x, y = cv.x, cv.y
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=hx(bg))
    d.rectangle([x, y, x + w - 1, y + 12], fill=hx(accent))
    d.rectangle([x, y + h - 13, x + w - 1, y + h - 1], fill=hx(accent))
    d.rectangle([x + 5, y + 10, x + w - 6, y + h - 11], outline=mix(hx(accent), hx(bg), 0.35), width=3)
    n = len(text)
    top = y + 34
    bottom = y + h - (58 if sub else 32)
    cell = (bottom - top) / n
    fs = int(min(w * 0.68, cell * 0.86))
    f = font(F_BOLD, fs)
    for i, ch in enumerate(text):
        draw_center(d, x + w / 2, top + cell * (i + 0.5), ch, f, hx(fg))
    if sub:
        d.rectangle([x + w * 0.24, y + h - 46, x + w * 0.76, y + h - 44], fill=hx(accent))
        draw_center(d, x + w / 2, y + h - 27, sub, font(F_ARIAL, max(12, int(w * 0.15))), hx(accent), spacing=3)
    return name, x, y, w, h


def roadsign(cv, name, w, h, text, sub, arrow=True, bg="#0d5a9e", accent="#ffffff"):
    d = cv.d
    x, y = cv.x, cv.y
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=hx(bg))
    d.rectangle([x + 5, y + 5, x + w - 6, y + h - 6], outline=hx(accent), width=5)
    ts = int(h * 0.40)
    draw_left(d, x + int(w * 0.09), y + h * 0.43, text, font(F_BOLD, ts), hx(accent))
    draw_left(d, x + int(w * 0.095), y + h * 0.745, sub, font(F_ARIAL, int(h * 0.17)), mix(hx(accent), hx(bg), 0.25), spacing=3)
    return name, x, y, w, h


# ---------------------------------------------------------------------------------------------------------------------
#  Tile list (order defines the enum order in ShanhaiCitySigns.generated.inl — names become CS_<Name>).
# ---------------------------------------------------------------------------------------------------------------------
SPECS = [
    # kind, name, w, h, args
    ("h", "Hub", 980, 180, dict(bg="#0b243c", bg2="#123657", fg="#f6ecd8", accent="#ff9e4e", title="山海城中心仓", sub="SHANHAI CITY CENTRAL HUB · CITY DISTRIBUTION")),
    ("h", "Fresh", 900, 180, dict(bg="#0c4a3a", bg2="#11624c", fg="#fbf3df", accent="#ffd27a", title="滨江生鲜", sub="BINJIANG FRESH MARKET · 城配月台")),
    ("h", "Dock", 620, 148, dict(bg="#143c35", fg="#f8e9c8", accent="#ffc857", title="城配月台", sub="CITY DELIVERY DOCK · 01", logo_on=False)),
    ("h", "Gate", 900, 200, dict(bg="#2a1512", bg2="#4a2420", fg="#ffe2a8", accent="#ffb356", title="山海城", sub="SHANHAI CITY · WELCOME", tsize=108)),
    ("h", "Welcome", 860, 148, dict(bg="#3a1c1c", fg="#ffe8c4", accent="#ffb356", title="山海城欢迎您", sub="WELCOME TO SHANHAI CITY", logo_on=False)),
    ("h", "Logistics", 700, 148, dict(bg="#0b243c", fg="#f6ecd8", accent="#ff9e4e", title="山海物流", sub="SHANHAI LOGISTICS · 城市配送")),
    ("h", "Convenience", 640, 140, dict(bg="#f09a3e", fg="#1b1206", accent="#fff3dc", title="山海便利店", sub="24H CONVENIENCE STORE", logo_on=False)),
    ("h", "Noodles", 600, 140, dict(bg="#9f2b22", fg="#ffe9c9", accent="#ffcf8a", title="老街面馆", sub="OLD STREET NOODLES")),
    ("h", "Coffee", 600, 140, dict(bg="#4a2d1e", fg="#f4e3c8", accent="#e6b980", title="云岭咖啡", sub="YUNLING COFFEE · ROASTERY")),
    ("h", "Bookstore", 600, 140, dict(bg="#1d3a54", fg="#f4ecd9", accent="#9fd3e8", title="城市书屋", sub="CITY BOOKS & READING ROOM")),
    ("h", "Pharmacy", 640, 140, dict(bg="#0e6b4c", fg="#ffffff", accent="#c8f4dd", title="山海药房", sub="SHANHAI PHARMACY · 24H")),
    ("h", "Fruit", 600, 140, dict(bg="#c8641a", fg="#fff3d6", accent="#ffe08a", title="鲜果时光", sub="FRESH FRUIT & JUICE")),
    ("h", "Bank", 640, 140, dict(bg="#12283f", fg="#f6e7c2", accent="#f2c66d", title="山海银行", sub="SHANHAI BANK · 城市支行")),
    ("h", "Hotel", 600, 140, dict(bg="#1b3e6b", fg="#ffffff", accent="#ffd27a", title="快捷酒店", sub="CITY INN · 24H")),
    ("h", "Hotpot", 700, 140, dict(bg="#a01f1f", fg="#ffe1b0", accent="#ffd27a", title="潮汕牛肉火锅", sub="CHAOSHAN BEEF HOTPOT")),
    ("h", "Cinema", 600, 140, dict(bg="#2a1b3d", fg="#ffe2a8", accent="#ff7fa8", title="山海影城", sub="SHANHAI CINEMA · IMAX")),
    ("h", "Flower", 600, 140, dict(bg="#27604a", fg="#ffe6c4", accent="#ffb8c8", title="花艺 · 绿植", sub="FLOWER & PLANT STUDIO")),
    ("h", "Tea", 580, 140, dict(bg="#22402a", fg="#ecd9a8", accent="#e6c777", title="山海茶铺", sub="SHANHAI TEA HOUSE")),
    ("h", "Supermarket", 760, 148, dict(bg="#b02a20", fg="#fff0c8", accent="#ffd24a", title="惠民生鲜超市", sub="FRESH SUPERMARKET · 社区店")),
    ("h", "Bakery", 580, 140, dict(bg="#6b4526", fg="#ffe7bd", accent="#f4c98a", title="麦香烘焙", sub="BAKERY & CAKE")),
    ("h", "Mobile", 580, 140, dict(bg="#164a7c", fg="#ffffff", accent="#9fd3ff", title="山海通讯", sub="SHANHAI MOBILE · 5G")),
    ("h", "StreetA", 600, 132, dict(bg="#0d5a9e", fg="#ffffff", accent="#ffffff", title="中心大道", sub="CENTRAL AVENUE", logo_on=False)),
    ("h", "StreetB", 640, 132, dict(bg="#0d5a9e", fg="#ffffff", accent="#ffffff", title="滨江大道 →", sub="RIVERSIDE AVENUE", logo_on=False)),
    ("h", "StreetC", 600, 132, dict(bg="#0d5a9e", fg="#ffffff", accent="#ffffff", title="山海城 ↑", sub="SHANHAI CITY", logo_on=False)),
    ("h", "BusStop", 640, 136, dict(bg="#0d5a9e", fg="#ffffff", accent="#ffd24a", title="公交站 · 中心大道", sub="SHANHAI BUS · CENTRAL AVENUE", logo_on=False)),
    ("h", "Plaza", 720, 144, dict(bg="#234e3a", fg="#f6ecd8", accent="#ffd27a", title="山海城 · 市民广场", sub="CITIZEN PLAZA · SHANHAI CITY")),
    ("h", "Pier", 640, 144, dict(bg="#14464f", fg="#fff1d0", accent="#9fe0e0", title="滨江码头", sub="RIVERSIDE PIER · CRUISE DOCK")),
    ("h", "MarketHall", 740, 148, dict(bg="#0e4a3a", fg="#fbf3df", accent="#ffd27a", title="滨江生鲜市场", sub="BINJIANG FRESH MARKET HALL")),
    ("h", "CentralTower", 780, 148, dict(bg="#12283f", fg="#ffe9bf", accent="#f2c66d", title="山海中心", sub="SHANHAI CENTER · 36F")),    # billboards
    ("b", "AdShanhai", 1020, 320, dict(c1="#ff8a3d", c2="#5b2b4a", fg="#fff4de", accent="#ffd27a", title="山海之间", sub="一路向前 · SHANHAI BETWEEN", tag="SHANHAI CITY · 2026")),
    ("b", "AdSpring", 860, 280, dict(c1="#1f6fa8", c2="#0d3558", fg="#ffffff", accent="#a8e2ff", title="云岭山泉", sub="每一程，都清冽", tag="YUNLING SPRING WATER")),
    ("b", "AdFresh", 900, 300, dict(c1="#0f5e45", c2="#063126", fg="#fff6df", accent="#ffc857", title="早班鲜达", sub="滨江生鲜 · 每日凌晨直采", tag="FRESH BY DAWN · EVERY DAY")),
    ("b", "AdCBD", 880, 280, dict(c1="#132a45", c2="#0a1728", fg="#ffe9bf", accent="#f2c66d", title="山海城 · 中央商务区", sub="CENTRAL BUSINESS DISTRICT", tag="SHANHAI CITY")),
    ("b", "AdWeekend", 860, 280, dict(c1="#e06a48", c2="#3f2b55", fg="#fff3df", accent="#ffe08a", title="周末去滨江", sub="RIVERSIDE WEEKEND MARKET", tag="BINJIANG RIVERSIDE")),
    ("b", "AdCinema", 840, 280, dict(c1="#3a2158", c2="#150d26", fg="#ffe9c0", accent="#ff8fb0", title="山海影城 · 新片上映", sub="NOW SHOWING · IMAX", tag="SHANHAI CINEMA")),
    # vertical blades
    ("v", "VFresh", 190, 440, dict(bg="#0c4a3a", fg="#fbf3df", accent="#ffd27a", text="滨江生鲜", sub="FRESH")),
    ("v", "VHotel", 180, 420, dict(bg="#1b3e6b", fg="#ffffff", accent="#ffd27a", text="山海酒店", sub="HOTEL")),
    ("v", "VCinema", 180, 420, dict(bg="#2a1b3d", fg="#ffe2a8", accent="#ff7fa8", text="山海影城", sub="CINEMA")),
    ("v", "VHotpot", 180, 420, dict(bg="#a01f1f", fg="#ffe1b0", accent="#ffd27a", text="牛肉火锅", sub="HOTPOT")),
    ("v", "VTea", 170, 380, dict(bg="#22402a", fg="#ecd9a8", accent="#e6c777", text="山海茶", sub="TEA")),
    ("v", "VBook", 170, 380, dict(bg="#1d3a54", fg="#f4ecd9", accent="#9fd3e8", text="城市书屋", sub="BOOKS")),
    ("v", "VCoffee", 170, 400, dict(bg="#4a2d1e", fg="#f4e3c8", accent="#e6b980", text="云岭咖啡", sub="COFFEE")),
    ("v", "VMarket", 190, 440, dict(bg="#0e5a43", fg="#fff3d6", accent="#ffc857", text="生鲜市场", sub="MARKET")),
    ("v", "VCity", 190, 430, dict(bg="#0b243c", fg="#ffe2a8", accent="#ff9e4e", text="山海城", sub="CITY")),
]


def main():
    cv = Canvas()
    cv.x = 20
    cv.y = 20
    row_h = 0
    for spec in SPECS:
        kind, name, w, h, args = spec
        if cv.x + w > AW - 16:
            cv.x = 20
            cv.y += row_h + 18
            row_h = 0
        if cv.y + h > AH - 12:
            print("ATLAS OVERFLOW at", name, cv.y, h)
            sys.exit(1)
        if kind == "h":
            r = horizontal(cv, name, w, h, **args)
        elif kind == "b":
            r = billboard(cv, name, w, h, **args)
        elif kind == "v":
            r = vertical(cv, name, w, h, **args)
        elif kind == "r":
            r = roadsign(cv, name, w, h, **args)
        else:
            raise ValueError(kind)
        cv.rects.append(r)
        cv.x += w + 18
        row_h = max(row_h, h)
    used_h = cv.y + row_h + 20
    print("atlas used height:", used_h, "of", AH)
    cv.img.save(OUT_PNG)
    print("wrote", OUT_PNG)

    lines = []
    lines.append("// GENERATED by unreal/art_src/make_city_signs.py — do not edit by hand.")
    lines.append("// M2.3 山海城 sign atlas UV table (atlas: city_signs.png, %dx%d, origin top-left)." % (AW, AH))
    lines.append("#pragma once")
    lines.append("")
    lines.append("enum ECitySign : int32")
    lines.append("{")
    for i, (name, x, y, w, h) in enumerate(cv.rects):
        lines.append("\tCS_%s%s" % (name, "," if i < len(cv.rects) - 1 else ""))
    lines.append("};")
    lines.append("")
    lines.append("struct FCitySignDef { float U0, V0, U1, V1, Aspect; };")
    lines.append("static const FCitySignDef GCitySignDefs[] = {")
    for name, x, y, w, h in cv.rects:
        lines.append("\t{ %.6ff, %.6ff, %.6ff, %.6ff, %.4ff }, // CS_%s  (%d,%d %dx%d)" % (x / AW, y / AH, (x + w) / AW, (y + h) / AH, w / float(h), name, x, y, w, h))
    lines.append("};")
    lines.append("static const int32 GCitySignCount = %d;" % len(cv.rects))
    lines.append("")
    with open(OUT_INL, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))
    print("wrote", OUT_INL, "tiles:", len(cv.rects))


if __name__ == "__main__":
    main()
