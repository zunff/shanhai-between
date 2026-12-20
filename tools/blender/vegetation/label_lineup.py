"""
label_lineup.py — add a clean caption strip to the rendered lineup image (Pillow, plain Python).
Run: <deps python> tools/blender/vegetation/label_lineup.py <raw.png> <out.png>
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def find_font(size, bold=False):
    cands = [r"C:\Windows\Fonts\msyhbd.ttc" if bold else r"C:\Windows\Fonts\msyh.ttc",
             r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\simhei.ttf", r"C:\Windows\Fonts\simsun.ttc",
             r"C:\Windows\Fonts\arial.ttf"]
    for c in cands:
        if os.path.exists(c):
            try:
                return ImageFont.truetype(c, size)
            except Exception:
                pass
    return ImageFont.load_default()


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "public", "models", "vegetation", "previews", "_lineup_raw.png")
    dst = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "public", "models", "vegetation", "previews", "lineup.png")
    im = Image.open(src).convert("RGB")
    W, H = im.size
    band_h = int(H * 0.135)
    # soft dark gradient strip at the bottom
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for y in range(H - band_h, H):
        t = (y - (H - band_h)) / max(1, band_h - 1)
        a = int(round(185 * (t ** 0.8)))
        od.line([(0, y), (W, y)], fill=(14, 18, 14, a))
    im = Image.alpha_composite(im.convert("RGBA"), overlay).convert("RGB")
    d = ImageDraw.Draw(im)
    s = W / 1920.0
    f_title = find_font(int(34 * s), bold=True)
    f_body = find_font(int(25 * s), bold=False)
    x = int(48 * s)
    y0 = H - band_h + int(16 * s)
    if "kit" in os.path.basename(dst).lower():
        title = "《山海之间》江南植被资产 · 可组合套件 Kit 总览"
        line1 = "后排：树干模块 ×6（3 m 可叠放）· 竹竿模块 ×2 叠放 · 分枝模块 ×4（松/杉/阔叶/柳）· 苔石模块 ×2     前排：叶片簇卡片组 ×8（A–D 变体，1 m 基准，此处 0.68 缩放展示）"
        line2 = "轴心：树干/竹竿/岩石=底部中心；分枝=着生点，沿 +Y 生长；叶片卡=底边中心（垂柳条=顶部挂点，向下垂 3 m）；统一米制、统一材质槽命名（树皮材质与完整树同名）"
    else:
        title = "《山海之间》江南植被资产 · 阵容总览"
        line1 = "后排（左→右）：垂柳 · 香樟 · 银杏 · 秋枫 · 杉木 · 马尾松 · 竹丛     前排：灌木丛 · 芦苇 · 野花 · 草丛 · 苔石"
        line2 = "Blender 4.5 程序化建模 + Cycles 预览（每树 130–470 张立体叶片簇卡片，alpha-mask 贴图内嵌 GLB；单位：米，原点位于地面中心）"
    d.text((x, y0), title, font=f_title, fill=(246, 240, 222))
    d.text((x, y0 + int(46 * s)), line1, font=f_body, fill=(228, 224, 208))
    d.text((x, y0 + int(80 * s)), line2, font=f_body, fill=(186, 190, 176))
    im.save(dst, optimize=True)
    print("labeled ->", dst, im.size)


if __name__ == "__main__":
    main()
