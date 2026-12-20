"""
fetch_cc0.py — download the CC0 reference textures used by the vegetation pack (Poly Haven).
Run:  <deps python> tools/blender/vegetation/fetch_cc0.py
Downloads 1K JPG diffuse maps into tools/blender/vegetation/textures/cc0/ and writes cc0_sources.json
with source URLs, license (CC0 1.0 Universal, Poly Haven), authors, byte sizes and SHA-256.

Why 1K?  They are down-sampled / re-graded to 512 px tiling bark & stone maps that are packed inside the GLBs
(see gen_textures.py: make_bark / gen_rock, which composite these CC0 photos with procedural moss, fissures and
our Jiangnan palette).  Poly Haven's own scanned tree models (fir_tree_01 ~7.8M tris, jacaranda_tree ~312k tris,
boulder_01 ~124k tris) were evaluated and NOT vendored: far over the per-asset triangle budget and not
Jiangnan-specific; see REPORT.md §外部资产评估.
"""
import os
import sys
import json
import hashlib
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
CC0_DIR = os.path.join(HERE, "textures", "cc0")
os.makedirs(CC0_DIR, exist_ok=True)

BASE = "https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/{id}/{id}_diff_1k.jpg"
ASSETS = [
    # id, display title, authors, role in this pack
    ("chinese_cedar_bark", "Chinese Cedar Bark", "Poly Haven", "base albedo for bark_fir.jpg (杉木) and bark_pine.jpg (松)"),
    ("bark_willow", "Bark Willow", "Poly Haven", "base albedo for bark_willow.jpg (垂柳)"),
    ("chinese_hackberry_bark", "Chinese Hackberry Bark", "Poly Haven", "base albedo for bark_camphor.jpg (香樟)"),
    ("bark_brown_02", "Bark Brown 02", "Poly Haven", "base albedo for bark_ginkgo.jpg / bark_shrub.jpg"),
    ("bark_platanus", "Bark Platanus", "Poly Haven", "base albedo for bark_maple.jpg (秋枫)"),
    ("mossy_rock", "Mossy Rock", "Poly Haven", "base albedo for rock_moss.jpg (苔石)"),
    ("lichen_rock", "Lichen Rock", "Poly Haven", "accent layer in rock_moss.jpg (地衣)"),
    ("forest_ground_04", "Forest Ground 04", "Poly Haven", "preview-only forest floor (forest_truck.png)"),
    ("brown_mud_leaves_01", "Brown Mud Leaves 01", "Poly Haven", "preview-only canal bank earth (canal_willow.png)"),
    ("grass_path_2", "Grass Path 2", "Poly Haven", "preview-only grass / path in forest scene"),
]


def main():
    meta = []
    for aid, title, authors, role in ASSETS:
        url = BASE.format(id=aid)
        out = os.path.join(CC0_DIR, aid + "_diff_1k.jpg")
        if not os.path.exists(out) or os.path.getsize(out) < 20000:
            print("  downloading", aid, "...")
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (vegetation-pack fetch_cc0)"})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            with open(out, "wb") as f:
                f.write(data)
        with open(out, "rb") as f:
            data = f.read()
        sha = hashlib.sha256(data).hexdigest()
        meta.append(dict(id=aid, title=title, authors=authors, license="CC0 1.0 Universal (Public Domain Dedication)",
                         source_page="https://polyhaven.com/a/" + aid, download_url=url, local="textures/cc0/" + os.path.basename(out),
                         bytes=len(data), sha256=sha, role=role))
        print("  %-24s %6.0f KB  sha256=%s" % (aid, len(data) / 1024.0, sha[:16]))
    with open(os.path.join(HERE, "cc0_sources.json"), "w", encoding="utf-8") as f:
        json.dump(dict(license="CC0 1.0 Universal — Poly Haven (https://polyhaven.com/license)", fetched_for="Jiangnan vegetation pack", assets=meta), f, indent=1, ensure_ascii=False)
    print("wrote cc0_sources.json (%d assets)" % len(meta))


if __name__ == "__main__":
    main()
