"""
process_cc0.py — derive game-ready base-colour / normal maps for the wheelhouse from
downloaded CC0 sources (Poly Haven + ambientCG).  Run after fetch_cc0.ps1.
    python tools/blender/ship-interior/process_cc0.py
Sources & licences are listed in textures/CC0_SOURCES.md (all CC0 1.0 Universal).
"""
import os
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
T = os.path.join(HERE, "textures")
PH = os.path.join(T, "ph")
ACG = os.path.join(T, "acg")


def load(path, size=1024):
    im = Image.open(path).convert("RGB")
    if im.size != (size, size):
        im = im.resize((size, size), Image.LANCZOS)
    return np.asarray(im).astype(np.float32)


def save(a, name, q=87):
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB").save(os.path.join(T, name), quality=q, optimize=True, subsampling=1)


def grade(src, dst, target_mean, gamma=1.0, contrast=1.0):
    a = load(src)
    m = a.reshape(-1, 3).mean(0)
    scale = np.array(target_mean, dtype=np.float32) / np.maximum(m, 1.0)
    b = np.clip(a / 255.0, 0, 1) ** gamma
    b = np.clip((b - 0.5) * contrast + 0.5, 0, 1) * 255.0
    b = b * scale[None, None, :]
    save(b, dst)
    print(dst, "mean", b.reshape(-1, 3).mean(0).round(1))


def lum_grade(src, dst, base, gamma=1.0, contrast=1.0, gain=1.0):
    a = load(src)
    L = (0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2])
    m = L.mean()
    r = np.clip(L / m, 0.05, 3.0) ** gamma
    r = np.clip((r - 1.0) * contrast + 1.0, 0.02, 3.0) * gain
    b = r[..., None] * np.array(base, dtype=np.float32)[None, None, :]
    save(b, dst)
    print(dst, "mean", b.reshape(-1, 3).mean(0).round(1))


def metal_grade(src, dst, base, gamma=1.1, contrast=1.1, patina=None):
    a = load(src)
    L = (0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2])
    m = L.mean()
    r = np.clip(L / m, 0.05, 3.0) ** gamma
    r = np.clip((r - 1.0) * contrast + 1.0, 0.05, 3.0)
    b = r[..., None] * np.array(base, dtype=np.float32)[None, None, :]
    if patina is not None:
        dark = np.clip(1.0 - L / m, 0, 1)[..., None]
        b = b * (1 - dark * 0.35) + np.array(patina, dtype=np.float32)[None, None, :] * dark * 0.35
    save(b, dst)
    print(dst, "mean", b.reshape(-1, 3).mean(0).round(1))


def copy_normal(src, dst, size=1024, q=88):
    im = Image.open(src).convert("RGB")
    if im.size != (size, size):
        im = im.resize((size, size), Image.LANCZOS)
    im.save(os.path.join(T, dst), quality=q, optimize=True, subsampling=1)
    print(dst, os.path.getsize(os.path.join(T, dst)) // 1024, "KB")


def main():
    # woods
    grade(os.path.join(PH, "dark_wood_diff_1k.jpg"), "cc0_mahogany.jpg", (122, 58, 32), gamma=0.92, contrast=1.04)
    grade(os.path.join(PH, "rosewood_veneer1_diff_1k.jpg"), "cc0_walnut.jpg", (106, 58, 29), gamma=0.94, contrast=1.02)
    grade(os.path.join(PH, "teak_veneer_diff_1k.jpg"), "cc0_teak.jpg", (162, 108, 58), gamma=0.98, contrast=1.10)
    grade(os.path.join(PH, "wood_floor_deck_diff_1k.jpg"), "cc0_deck.jpg", (118, 68, 36), gamma=0.96, contrast=1.05)
    # leathers / fabrics
    grade(os.path.join(PH, "brown_leather_diff_1k.jpg"), "cc0_leather.jpg", (92, 50, 26), gamma=0.95, contrast=1.04)
    lum_grade(os.path.join(PH, "rough_linen_diff_1k.jpg"), "cc0_linen_cream.jpg", (206, 188, 158), gamma=1.0, contrast=1.15, gain=1.0)
    grade(os.path.join(PH, "quatrefoil_jacquard_fabric_diff_1k.jpg"), "cc0_crimson_jacquard.jpg", (118, 22, 34), gamma=1.0, contrast=1.08)
    # metals (ambientCG)
    metal_grade(os.path.join(ACG, "Metal009", "Metal009_1K-JPG_Color.jpg"), "cc0_brass_brushed.jpg", (214, 166, 86), gamma=1.25, contrast=1.25)
    metal_grade(os.path.join(ACG, "Metal001", "Metal001_1K-JPG_Color.jpg"), "cc0_brass_aged.jpg", (158, 116, 58), gamma=1.15, contrast=1.2, patina=(58, 78, 62))
    # normals (CC0 sources)
    copy_normal(os.path.join(PH, "dark_wood_nor_gl_1k.jpg"), "cc0_mahogany_n.jpg")
    copy_normal(os.path.join(PH, "rosewood_veneer1_nor_gl_1k.jpg"), "cc0_walnut_n.jpg")
    copy_normal(os.path.join(PH, "teak_veneer_nor_gl_1k.jpg"), "cc0_teak_n.jpg")
    copy_normal(os.path.join(PH, "wood_floor_deck_nor_gl_1k.jpg"), "cc0_deck_n.jpg")
    copy_normal(os.path.join(ACG, "Metal009", "Metal009_1K-JPG_NormalGL.jpg"), "cc0_brass_n.jpg", q=86)
    # contact sheet
    names = ["cc0_mahogany.jpg", "cc0_walnut.jpg", "cc0_teak.jpg", "cc0_deck.jpg", "cc0_leather.jpg",
             "cc0_linen_cream.jpg", "cc0_crimson_jacquard.jpg", "cc0_brass_brushed.jpg", "cc0_brass_aged.jpg"]
    cols = 3; cell = 320
    rows = (len(names) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell, rows * cell), (24, 24, 28))
    from PIL import ImageDraw
    for i, n in enumerate(names):
        im = Image.open(os.path.join(T, n)); im.thumbnail((cell - 10, cell - 26), Image.LANCZOS)
        sheet.paste(im, ((i % cols) * cell + 5, (i // cols) * cell + 4))
        ImageDraw.Draw(sheet).text(((i % cols) * cell + 6, (i // cols) * cell + cell - 20), n, fill=(230, 225, 210))
    sheet.save(os.path.join(T, "_cc0_contact.jpg"), quality=88)


if __name__ == "__main__":
    main()
