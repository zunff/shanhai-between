#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
fetch_cc0.py — download CC0 source materials and derive game-ready PBR sets for 「枫桥号」.

Sources (all CC0 1.0 Universal, no attribution required; credits recorded anyway):
  * Poly Haven  https://polyhaven.com  (API https://api.polyhaven.com)
  * ambientCG   https://ambientcg.com  (API https://ambientcg.com/api/v2)
Raw downloads are kept in tools/blender/ship-exterior/external/ for audit;
derived, tinted, re-packed textures are written to tools/blender/ship-exterior/textures/cc_*.
The provenance list is written to tools/blender/ship-exterior/external/sources.json.

Run:  python tools/blender/ship-exterior/fetch_cc0.py
"""
import io
import json
import os
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).resolve().parent
EXT = HERE / "external"
TEX = HERE / "textures"
EXT.mkdir(exist_ok=True)
TEX.mkdir(exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (fengqiao-ship-asset-pipeline)"}


def fetch(url, timeout=90):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout).read()


def get_json(url):
    return json.loads(fetch(url))


SOURCES = []

# ----------------------------------------------------------------------------- Poly Haven
PH_ASSETS = {
    # output prefix : (polyhaven id, resolution, tint rgb, brightness, saturation, out size)
    "teak":        ("rosewood_veneer1",      "2k", (1.10, 1.00, 0.86), 1.06, 0.92, 1024),
    "darkwood":    ("dark_wood",             "2k", (1.04, 0.94, 0.86), 0.94, 1.00, 1024),
    "redlacquer":  ("lacquered_cherry_wood", "1k", (1.16, 0.80, 0.70), 1.12, 1.08, 1024),
    "rooftile":    ("grey_roof_tiles_02",    "2k", (0.86, 0.96, 1.10), 0.98, 1.05, 1024),
    "plaster":     ("white_plaster_02",      "2k", (1.16, 1.07, 0.90), 1.05, 1.00, 1024),
}


def tint_rgb(a, mul, bright, sat):
    lum = (0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2])[..., None]
    a = lum + (a - lum) * sat
    a = a * np.array(mul, np.float32)[None, None, :] * bright
    return np.clip(a, 0.0, 1.0)


def load_rgb(path):
    im = Image.open(path).convert("RGB")
    return np.asarray(im, np.float32) / 255.0


def save_jpg(arr, path, q=88):
    Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB").save(path, quality=q, subsampling=0, optimize=True)


def ph_process(prefix, pid, res, mul, bright, sat, size):
    info = get_json(f"https://api.polyhaven.com/info/{pid}")
    files = get_json(f"https://api.polyhaven.com/files/{pid}")
    raw_dir = EXT / "polyhaven" / pid
    raw_dir.mkdir(parents=True, exist_ok=True)
    urls = {}
    for key, out in (("Diffuse", "diff"), ("nor_gl", "nor_gl"), ("arm", "arm")):
        if key not in files:
            print("  missing map", pid, key)
            continue
        r = res if res in files[key] else list(files[key].keys())[0]
        url = files[key][r]["jpg"]["url"]
        urls[out] = url
        p = raw_dir / f"{out}.jpg"
        if not p.exists():
            p.write_bytes(fetch(url))
    # diffuse
    diff = load_rgb(raw_dir / "diff.jpg")
    # average colour before tint for the record
    avg = diff.reshape(-1, 3).mean(axis=0)
    diff = tint_rgb(diff, mul, bright, sat)
    Image.fromarray((diff * 255 + 0.5).astype(np.uint8)).resize((size, size), Image.LANCZOS).save(TEX / f"cc_{prefix}_base.jpg", quality=88, subsampling=0, optimize=True)
    if (raw_dir / "nor_gl.jpg").exists():
        n = Image.open(raw_dir / "nor_gl.jpg").convert("RGB").resize((size, size) if size >= 1024 else (1024, 1024), Image.LANCZOS)
        n.save(TEX / f"cc_{prefix}_normal.jpg", quality=90, subsampling=0, optimize=True)
    if (raw_dir / "arm.jpg").exists():
        arm = Image.open(raw_dir / "arm.jpg").convert("RGB").resize((min(size, 1024), min(size, 1024)), Image.LANCZOS)
        arm.save(TEX / f"cc_{prefix}_orm.jpg", quality=86, subsampling=0, optimize=True)
    SOURCES.append({
        "id": f"polyhaven:{pid}", "provider": "Poly Haven", "type": "PBR texture (diffuse / normal GL / ARM)",
        "title": info.get("name", pid), "authors": list((info.get("authors") or {}).keys()),
        "url": f"https://polyhaven.com/a/{pid}", "license": "CC0 1.0 Universal (public domain)",
        "license_url": "https://polyhaven.com/license",
        "download_urls": urls, "derived": [f"textures/cc_{prefix}_base.jpg", f"textures/cc_{prefix}_normal.jpg", f"textures/cc_{prefix}_orm.jpg"],
        "modifications": f"resized, colour-tinted (mul={mul}, bright={bright}, sat={sat}); mean raw sRGB=({avg[0]:.2f},{avg[1]:.2f},{avg[2]:.2f})",
    })
    print(f"[PH] {pid:24s} -> cc_{prefix}_*  ({info.get('name')}, by {', '.join((info.get('authors') or {}).keys())})")


# ----------------------------------------------------------------------------- ambientCG
ACG_ASSETS = {
    # prefix : (asset id, resolution, mode)
    "rope":   ("Rope001", "1K", "rope"),
    "canvas": ("Fabric028", "1K", "canvas"),
}


def acg_process(prefix, aid, res, mode):
    raw_dir = EXT / "ambientcg" / aid
    raw_dir.mkdir(parents=True, exist_ok=True)
    zip_url = f"https://ambientcg.com/get?file={aid}_{res}-JPG.zip"
    zp = raw_dir / f"{aid}_{res}-JPG.zip"
    if not zp.exists():
        zp.write_bytes(fetch(zip_url, timeout=120))
    with zipfile.ZipFile(zp) as z:
        names = z.namelist()
        for n in names:
            if n.lower().endswith((".jpg", ".png")):
                target = raw_dir / Path(n).name
                if not target.exists():
                    target.write_bytes(z.read(n))
    def find(tag):
        for p in raw_dir.iterdir():
            if tag in p.name and p.suffix.lower() in (".jpg", ".png"):
                return p
        return None
    color = find("Color")
    nor = find("NormalGL")
    rough = find("Roughness")
    ao = find("AmbientOcclusion")
    disp = find("Displacement")
    diff = load_rgb(color)
    print(f"[ACG] {aid}: {[p.name for p in raw_dir.iterdir() if p.suffix.lower() in ('.jpg', '.png')]}")
    if mode == "rope":
        # 512 tiling rope: keep natural fibres, slight warm lightening
        diff = tint_rgb(diff, (1.08, 1.00, 0.86), 1.08, 0.95)
        size = 512
        Image.fromarray((diff * 255 + 0.5).astype(np.uint8)).resize((size, size), Image.LANCZOS).save(TEX / "cc_rope_base.jpg", quality=89, subsampling=0, optimize=True)
        if nor is not None:
            Image.open(nor).convert("RGB").resize((size, size), Image.LANCZOS).save(TEX / "cc_rope_normal.jpg", quality=90, subsampling=0, optimize=True)
        if rough is not None:
            r = np.asarray(Image.open(rough).convert("L").resize((size, size), Image.LANCZOS), np.float32) / 255.0
            ao_a = np.asarray(Image.open(ao).convert("L").resize((size, size), Image.LANCZOS), np.float32) / 255.0 if ao is not None else np.ones((size, size), np.float32)
            orm = np.stack([ao_a, np.clip(r * 1.02, 0, 1), np.zeros_like(r)], axis=-1)
            save_jpg(orm, TEX / "cc_rope_orm.jpg", 86)
    elif mode == "canvas":
        # neutral, slightly aged heavy canvas (kept near-neutral; tinting + stains + stencils happen in make_textures.py)
        diff = tint_rgb(diff, (1.05, 1.02, 0.92), 1.10, 0.9)
        size = 1024
        Image.fromarray((diff * 255 + 0.5).astype(np.uint8)).resize((size, size), Image.LANCZOS).save(TEX / "cc_canvas_base.jpg", quality=88, subsampling=0, optimize=True)
        if nor is not None:
            Image.open(nor).convert("RGB").resize((size, size), Image.LANCZOS).save(TEX / "cc_canvas_normal.jpg", quality=90, subsampling=0, optimize=True)
        if rough is not None:
            r = np.asarray(Image.open(rough).convert("L").resize((size, size), Image.LANCZOS), np.float32) / 255.0
            ao_a = np.asarray(Image.open(ao).convert("L").resize((size, size), Image.LANCZOS), np.float32) / 255.0 if ao is not None else np.ones((size, size), np.float32)
            orm = np.stack([ao_a, np.clip(r * 0.98 + 0.06, 0, 1), np.zeros_like(r)], axis=-1)
            save_jpg(orm, TEX / "cc_canvas_orm.jpg", 86)
        if disp is not None:
            Image.open(disp).convert("L").resize((size, size), Image.LANCZOS).save(TEX / "cc_canvas_height.jpg", quality=88)

    info_url = f"https://ambientcg.com/api/v2/full_json?id={aid}&include=displayData,statisticsData"
    title, author = aid, "ambientCG"
    try:
        j = get_json(info_url)
        a = (j.get("foundAssets") or [{}])[0]
        title = a.get("name") or a.get("displayName") or aid
        author = a.get("author") or a.get("creator") or "ambientCG"
    except Exception as exc:
        print("  (info lookup failed)", exc)
    SOURCES.append({
        "id": f"ambientcg:{aid}", "provider": "ambientCG", "type": "PBR texture (color / normal GL / roughness / AO / displacement)",
        "title": title, "authors": [author] if isinstance(author, str) else author,
        "url": f"https://ambientcg.com/view?id={aid}", "license": "CC0 1.0 Universal (public domain)",
        "license_url": "https://docs.ambientcg.com/license/",
        "download_url": zip_url, "derived": [f"textures/cc_{prefix}_base.jpg", f"textures/cc_{prefix}_normal.jpg", f"textures/cc_{prefix}_orm.jpg"],
        "modifications": "resized, colour-tinted, roughness/AO packed into ORM (R=AO, G=roughness, B=metal=0)",
    })
    print(f"[ACG] {aid:16s} -> cc_{prefix}_*  ({title})")


def main():
    print("== Poly Haven (CC0) ==")
    for prefix, (pid, res, mul, bright, sat, size) in PH_ASSETS.items():
        try:
            ph_process(prefix, pid, res, mul, bright, sat, size)
        except Exception as exc:
            print("  FAILED", prefix, pid, exc)
    print("== ambientCG (CC0) ==")
    for prefix, (aid, res, mode) in ACG_ASSETS.items():
        try:
            acg_process(prefix, aid, res, mode)
        except Exception as exc:
            print("  FAILED", prefix, aid, exc)
    with open(EXT / "sources.json", "w", encoding="utf-8") as fh:
        json.dump({"license_note": "All external source materials are CC0 1.0 Universal (public domain).", "sources": SOURCES}, fh, ensure_ascii=False, indent=2)
    print("sources ->", EXT / "sources.json")


if __name__ == "__main__":
    main()
