# -*- coding: utf-8 -*-
"""Turn the ambientCG CC0 PBR scans into the recoloured SHANHAI palette tiles.
Sources (CC0 1.0, ambientCG.com):
  Leather037, Leather030, Fabric036, Metal009, Carpet016, Plastic010, Fabric061
Raw downloads live in tex/cc0/<id>/ ; outputs are written next to make_textures.py outputs in tex/.
Run: python tools/blender/truck-interior/prepare_cc0.py
"""
import os
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "tex")
RAW = os.path.join(TEX, "cc0")


def load_gray_lin(path, size):
    im = Image.open(path).convert("L").resize((size, size), Image.LANCZOS)
    a = np.asarray(im, dtype=np.float32) / 255.0
    return a


def remap(v, lo_p=1.5, hi_p=98.5):
    lo, hi = np.percentile(v, lo_p), np.percentile(v, hi_p)
    return np.clip((v - lo) / max(1e-6, hi - lo), 0, 1)


def gradient_map(lum, stops):
    """stops: list of (t, (r,g,b)) in 0..255. lum in 0..1."""
    out = np.zeros(lum.shape + (3,), dtype=np.float32)
    ts = [s[0] for s in stops]
    for c in range(3):
        cs = [s[1][c] for s in stops]
        out[..., c] = np.interp(lum, ts, cs)
    return np.clip(out, 0, 255).astype(np.uint8)


def make_color(set_id, out_name, stops, size=512, contrast=1.0, src=None, detail=0.0, low=0.055):
    col = Image.open(os.path.join(RAW, set_id, src or (set_id + "_1K-JPG_Color.jpg"))).convert("L").resize((size, size), Image.LANCZOS)
    c = np.asarray(col, dtype=np.float32) / 255.0
    # normalize low-frequency luminance, keep a fraction of the original detail
    blur = np.asarray(col.filter(ImageFilter.GaussianBlur(size / 24.0)), dtype=np.float32) / 255.0
    fine = c - blur
    # z-score normalise: some ambientCG colour maps are deliberately low-contrast,
    # so drive the gradient map from luminance deviation instead of raw 0..1 range
    z = (c - c.mean()) / (c.std() + 1e-6)
    zb = (blur - blur.mean()) / (blur.std() + 1e-6)
    lum = np.clip(0.56 + (0.135 * z + low * zb) * contrast, 0, 1)
    rgb = gradient_map(lum, stops)
    Image.fromarray(rgb, "RGB").save(os.path.join(TEX, out_name), optimize=True)
    return rgb


def make_normal(set_id, out_name, size=512):
    im = Image.open(os.path.join(RAW, set_id, set_id + "_1K-JPG_NormalGL.jpg")).convert("RGB").resize((size, size), Image.LANCZOS)
    im.save(os.path.join(TEX, out_name), optimize=True)


def main():
    # fine automotive leather (Leather037) -> navy / cream / orange
    make_normal("Leather037", "leather_normal.png", 512)
    navy = [(0.0, (7, 15, 27)), (0.35, (16, 31, 52)), (0.62, (28, 49, 78)), (0.86, (48, 73, 105)), (1.0, (88, 112, 142))]
    cream = [(0.0, (138, 124, 103)), (0.35, (190, 175, 150)), (0.62, (218, 204, 178)), (0.86, (240, 229, 208)), (1.0, (252, 245, 230))]
    orange = [(0.0, (112, 40, 12)), (0.35, (178, 70, 22)), (0.62, (222, 98, 32)), (0.86, (246, 132, 58)), (1.0, (255, 176, 112))]
    make_color("Leather037", "leather_color_navy.png", navy, 512, contrast=1.05)
    make_color("Leather037", "leather_color_cream.png", cream, 512, contrast=1.0)
    make_color("Leather037", "leather_color_orange.png", orange, 512, contrast=1.05)

    # coarse natural grain (Leather030) -> charcoal leather + soft-touch graphite
    make_normal("Leather030", "coarse_normal.png", 512)
    charcoal = [(0.0, (12, 15, 19)), (0.35, (29, 33, 40)), (0.62, (46, 52, 62)), (0.86, (72, 80, 93)), (1.0, (112, 122, 138))]
    soft = [(0.0, (18, 21, 26)), (0.35, (37, 41, 48)), (0.62, (55, 60, 70)), (0.86, (82, 89, 101)), (1.0, (120, 128, 141))]
    make_color("Leather030", "leather_color_charcoal.png", charcoal, 512, contrast=1.1)
    make_color("Leather030", "leather_color_softtouch.png", soft, 512, contrast=0.9)

    # woven fabric (Fabric036) -> headliner / visor / pillow
    make_normal("Fabric036", "fabric_normal.png", 512)
    head = [(0.0, (124, 120, 114)), (0.35, (160, 155, 146)), (0.62, (186, 180, 169)), (0.86, (212, 206, 194)), (1.0, (236, 231, 220))]
    visor = [(0.0, (52, 52, 55)), (0.35, (82, 80, 80)), (0.62, (106, 103, 99)), (0.86, (136, 131, 123)), (1.0, (172, 166, 155))]
    pillow = [(0.0, (96, 88, 78)), (0.35, (140, 129, 114)), (0.62, (170, 158, 140)), (0.86, (202, 190, 170)), (1.0, (228, 218, 200))]
    make_color("Fabric036", "fabric_color_headliner.png", head, 512, contrast=0.9, low=0.012)
    make_color("Fabric036", "fabric_color_visor.png", visor, 512, contrast=0.95, low=0.012)
    make_color("Fabric036", "fabric_color_pillow.png", pillow, 512, contrast=0.9, low=0.012)

    # alcantara-ish dark suede -> reuse coarse leather with very low contrast
    alc = [(0.0, (13, 15, 19)), (0.45, (24, 28, 35)), (0.75, (36, 40, 48)), (1.0, (60, 66, 78))]
    make_color("Leather030", "alcantara_color.png", alc, 256, contrast=0.55)

    # brushed metal (Metal009)
    make_normal("Metal009", "alu_normal.png", 512)
    make_color("Metal009", "alu_color.png", [(0.0, (96, 100, 106)), (0.35, (150, 154, 162)), (0.62, (188, 192, 199)), (0.86, (220, 224, 230)), (1.0, (248, 250, 252))],
               256, contrast=0.8, src="Metal009_1K-JPG_Color.jpg")

    # looped carpet (Carpet016) -> charcoal automotive carpet
    make_normal("Carpet016", "carpet_normal.png", 512)
    carp = [(0.0, (14, 16, 21)), (0.35, (32, 36, 44)), (0.62, (48, 54, 64)), (0.86, (72, 79, 92)), (1.0, (104, 112, 126))]
    make_color("Carpet016", "carpet_color.png", carp, 512, contrast=1.15)

    print("CC0-derived tiles:")
    for fn in sorted(os.listdir(TEX)):
        if fn.endswith(".png") and os.path.getsize(os.path.join(TEX, fn)) < 2_000_000:
            pass
    for fn in ["leather_normal.png", "leather_color_navy.png", "leather_color_cream.png", "leather_color_orange.png",
               "coarse_normal.png", "leather_color_charcoal.png", "leather_color_softtouch.png", "fabric_normal.png",
               "fabric_color_headliner.png", "fabric_color_visor.png", "fabric_color_pillow.png", "alcantara_color.png",
               "alu_normal.png", "alu_color.png", "carpet_normal.png", "carpet_color.png"]:
        p = os.path.join(TEX, fn)
        print("  %-30s %7.1f KB" % (fn, os.path.getsize(p) / 1024.0))


if __name__ == "__main__":
    main()
