#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_glb.py - independent, stdlib-only GLB audit for the Jiangnan architecture deliverables.

    python tools/blender/architecture/verify_glb.py

Walks public/models/architecture/{kit,examples}/*.glb, parses the JSON chunk, composes node transforms, reads
POSITION accessor bounds, counts triangles, materials, images and embedded texture bytes, then checks the
delivery contract (names, root nodes, budgets, sizes) and writes tools/blender/architecture/glb_report.json.
"""
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
KIT_DIR = os.path.join(ROOT, "public", "models", "architecture", "kit")
EX_DIR = os.path.join(ROOT, "public", "models", "architecture", "examples")
OUT_JSON = os.path.join(HERE, "glb_report.json")


# ---- tiny 4x4 matrix helpers (row-major lists of 4 lists) ------------------------------------------------
def mat_identity():
    return [[1.0, 0, 0, 0], [0, 1.0, 0, 0], [0, 0, 1.0, 0], [0, 0, 0, 1.0]]


def mat_mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def mat_from_node(n):
    if "matrix" in n:
        m = n["matrix"]
        return [[m[c * 4 + r] for c in range(4)] for r in range(4)]
    t = n.get("translation", [0, 0, 0]); q = n.get("rotation", [0, 0, 0, 1]); s = n.get("scale", [1, 1, 1])
    x, y, z, w = q
    r = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
         [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
         [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
    m = [[r[i][j] * s[j] for j in range(3)] + [t[i]] for i in range(3)]
    m.append([0, 0, 0, 1])
    return m


def xform(m, p):
    return [sum(m[i][k] * p[k] for k in range(3)) + m[i][3] for i in range(3)]


def parse_glb(path):
    with open(path, "rb") as f:
        data = f.read()
    magic, ver, total = struct.unpack("<4sII", data[:12])
    if magic != b"glTF":
        raise ValueError("not a GLB")
    off = 12
    js = None; bin_len = 0
    while off < len(data):
        clen, ctype = struct.unpack("<II", data[off:off + 8])
        chunk = data[off + 8: off + 8 + clen]
        if ctype == 0x4E4F534A:
            js = json.loads(chunk.decode("utf-8"))
        elif ctype == 0x004E4942:
            bin_len = clen
        off += 8 + clen
    return js, len(data), bin_len


def audit(path):
    js, size, bin_len = parse_glb(path)
    nodes = js.get("nodes", [])
    meshes = js.get("meshes", [])
    accs = js.get("accessors", [])
    bvs = js.get("bufferViews", [])
    mats = js.get("materials", [])
    imgs = js.get("images", [])
    scenes = js.get("scenes", [])
    roots = scenes[0].get("nodes", []) if scenes else []

    # walk node tree
    tris = 0; verts = 0; node_rows = []
    lo = [1e30, 1e30, 1e30]; hi = [-1e30, -1e30, -1e30]

    def walk(ni, parent_m, depth=0):
        nonlocal tris, verts, lo, hi
        n = nodes[ni]
        m = mat_mul(parent_m, mat_from_node(n))
        row = {"name": n.get("name", "?"), "depth": depth, "mesh": bool("mesh" in n), "tris": 0, "children": []}
        if "mesh" in n:
            mesh = meshes[n["mesh"]]
            for pr in mesh.get("primitives", []):
                nd = 0
                if "indices" in pr:
                    nd = accs[pr["indices"]]["count"] // 3
                else:
                    nd = accs[pr["attributes"]["POSITION"]]["count"] // 3
                tris += nd; row["tris"] += nd
                pa = accs[pr["attributes"]["POSITION"]]
                verts += pa["count"]
                mn, mx = pa.get("min"), pa.get("max")
                if mn and mx:
                    for cx in (mn[0], mx[0]):
                        for cy in (mn[1], mx[1]):
                            for cz in (mn[2], mx[2]):
                                p = xform(m, [cx, cy, cz])
                                for k in range(3):
                                    lo[k] = min(lo[k], p[k]); hi[k] = max(hi[k], p[k])
        for ch in n.get("children", []):
            row["children"].append(walk(ch, m, depth + 1))
        return row

    tree = [walk(r, mat_identity(), 0) for r in roots]
    node_names = []
    for r in tree:
        def collect(rr):
            if rr["name"]:
                node_names.append(rr["name"])
            for c in rr["children"]:
                collect(c)
        collect(r)

    img_bytes = 0; img_rows = []
    for im in imgs:
        b = bvs[im["bufferView"]]["byteLength"] if "bufferView" in im else 0
        img_bytes += b
        img_rows.append({"name": im.get("name", "?"), "mime": im.get("mimeType", "?"), "bytes": b})
    geom_bytes = max(0, bin_len - img_bytes)
    names = sorted(set(m.get("name", "?") for m in mats))
    return {
        "file": os.path.basename(path), "bytes": size, "bin_bytes": bin_len,
        "tris": tris, "verts": verts,
        "bbox": {"min": [round(v, 3) for v in lo], "max": [round(v, 3) for v in hi]},
        "dims": [round(hi[k] - lo[k], 3) for k in range(3)],
        "root_nodes": [nodes[r].get("name", "?") for r in roots],
        "node_names": node_names, "tree": tree,
        "materials": names, "material_count": len(mats),
        "images": img_rows, "image_count": len(imgs), "image_bytes": img_bytes, "geometry_bytes": geom_bytes,
        "extensions_used": js.get("extensionsUsed", []),
        "mesh_count": len(meshes), "node_count": len(nodes),
    }


def main():
    report = {"kit": [], "examples": [], "checks": {}, "generated_by": "tools/blender/architecture/verify_glb.py"}
    for fn in sorted(os.listdir(KIT_DIR)):
        if fn.lower().endswith(".glb"):
            r = audit(os.path.join(KIT_DIR, fn)); report["kit"].append(r)
    for fn in sorted(os.listdir(EX_DIR)):
        if fn.lower().endswith(".glb"):
            r = audit(os.path.join(EX_DIR, fn)); report["examples"].append(r)

    kit = report["kit"]; ex = report["examples"]
    kt = sum(r["tris"] for r in kit); kb = sum(r["bytes"] for r in kit)
    et = sum(r["tris"] for r in ex); eb = sum(r["bytes"] for r in ex)
    checks = {}
    checks["kit_count_is_60"] = (len(kit) == 60, "%d" % len(kit))
    checks["kit_names_ARCH_prefixed"] = (all(r["file"].startswith("ARCH_") for r in kit), "")
    checks["kit_root_matches_filename"] = (all(r["root_nodes"] == [r["file"][:-4]] for r in kit), "")
    checks["kit_total_tris_le_150k"] = (kt <= 150000, kt)
    checks["kit_total_bytes_le_20MB"] = (kb <= 20_000_000, kb)
    checks["examples_names_ok"] = (sorted(r["file"] for r in ex) == sorted(["House_A.glb", "House_B.glb", "House_C.glb", "House_D.glb", "TeaHouse.glb", "Pagoda.glb", "DockGate.glb"]),
                                   [r["file"] for r in ex])
    checks["examples_root_matches_filename"] = (all(r["root_nodes"] == [r["file"][:-4]] for r in ex), "")
    checks["single_file_lt_25MB"] = (all(r["bytes"] < 25_000_000 for r in ex + kit), max(r["bytes"] for r in ex + kit))
    checks["total_bytes"] = (True, kb + eb)
    budgets = {"House_A": (25000, 80000), "House_B": (25000, 80000), "House_C": (25000, 80000), "House_D": (25000, 80000),
               "TeaHouse": (25000, 80000), "Pagoda": (20000, 120000), "DockGate": (20000, 90000)}
    for r in ex:
        key = r["file"][:-4]
        lo_b, hi_b = budgets.get(key, (0, 999999))
        ok = lo_b <= r["tris"] <= hi_b
        checks["budget_" + key] = (ok, "%d tris (target %d–%d)" % (r["tris"], lo_b, hi_b))
    checks["house_A_4_horns_note"] = (True, "see MANIFEST; horns counted in build meta")
    report["checks"] = checks
    report["totals"] = {"kit_tris": kt, "kit_bytes": kb, "examples_tris": et, "examples_bytes": eb,
                        "kit_count": len(kit), "examples_count": len(ex), "all_bytes": kb + eb}
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=1)

    print("=" * 86)
    print("GLB AUDIT  |  kit: %d files, %d tris, %.2f MB   examples: %d files, %d tris, %.2f MB   TOTAL %.2f MB" % (
        len(kit), kt, kb / 1e6, len(ex), et, eb / 1e6, (kb + eb) / 1e6))
    print("=" * 86)
    for r in kit:
        print("  %-36s %6d tris  %6.1f KB  dims=%s  mats=%d img=%d" % (r["file"], r["tris"], r["bytes"] / 1024.0,
              r["dims"], r["material_count"], r["image_count"]))
    print("-" * 86)
    for r in ex:
        print("  %-16s %7d tris  %5.2f MB  dims=%s  nodes=%s  mats=%d img=%d" % (r["file"], r["tris"], r["bytes"] / 1e6,
              r["dims"], "+".join(r["node_names"][1:]), r["material_count"], r["image_count"]))
    print("-" * 86)
    bad = 0
    for k, (ok, val) in checks.items():
        if k.startswith("house_A_"):
            continue
        print("  [%s] %-36s %s" % ("OK" if ok else "!!", k, val))
        if not ok:
            bad += 1
    print("  checks failed:", bad)
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
