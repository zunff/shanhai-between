#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_glb.py — independent GLB audit for boat.glb (no Blender needed).

Parses the GLB container + JSON chunk + BIN chunk and reports:
  * file size, glTF version, extensions used/required
  * node hierarchy, pivots and names (RADAR / FLAG / HELM contract check)
  * per-node mesh stats (vertices, triangles, materials, bounds) and total bounds (glTF Y-up space)
  * material list with PBR factors + texture references (baseColor / normal / emissive / ORM)
  * embedded image table (mime, bytes, which material uses it)
  * alpha modes / double-sided flags
Writes tools/blender/ship-exterior/glb_report.json and prints a compact summary.

Run:  python tools/blender/ship-exterior/verify_glb.py
"""
import json
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
GLB = ROOT / "public" / "models" / "ship" / "boat.glb"
OUT = HERE / "glb_report.json"


def load_glb(path):
    data = path.read_bytes()
    magic, version, length = struct.unpack_from("<4sII", data, 0)
    assert magic == b"glTF" and version == 2, "not a glTF 2.0 binary"
    off = 12
    js, binchunk = None, b""
    while off < length:
        clen, ctype = struct.unpack_from("<II", data, off)
        chunk = data[off + 8: off + 8 + clen]
        if ctype == 0x4E4F534A:
            js = json.loads(chunk.decode("utf-8"))
        elif ctype == 0x004E4942:
            binchunk = chunk
        off += 8 + clen
        off += (4 - off % 4) % 4
    return js, binchunk


def main():
    js, binchunk = load_glb(GLB)
    nodes = js.get("nodes", [])
    meshes = js.get("meshes", [])
    accessors = js.get("accessors", [])
    mats = js.get("materials", [])
    textures = js.get("textures", [])
    images = js.get("images", [])
    views = js.get("bufferViews", [])
    parent = {}
    for i, n in enumerate(nodes):
        for c in n.get("children", []):
            parent[c] = i

    def path_of(i):
        parts = []
        while i is not None:
            parts.append(nodes[i].get("name", f"node{i}"))
            i = parent.get(i)
        return "/".join(reversed(parts))

    # ---- embedded images
    img_info = []
    for i, im in enumerate(images):
        bv = views[im["bufferView"]]
        blob = binchunk[bv.get("byteOffset", 0): bv.get("byteOffset", 0) + bv["byteLength"]]
        sig = "JPEG" if blob[:2] == b"\xff\xd8" else ("PNG" if blob[:8] == b"\x89PNG\r\n\x1a\n" else "?")
        dims = None
        if sig == "JPEG":
            j = 2
            while j < len(blob) - 9:
                if blob[j] != 0xFF:
                    j += 1
                    continue
                marker = blob[j + 1]
                if marker in (0xC0, 0xC1, 0xC2):
                    h, w = struct.unpack_from(">HH", blob, j + 5)
                    dims = (w, h)
                    break
                seglen = struct.unpack_from(">H", blob, j + 2)[0]
                j += 2 + seglen
        elif sig == "PNG":
            w, h = struct.unpack_from(">II", blob, 16)
            dims = (w, h)
        img_info.append({"index": i, "name": im.get("name", ""), "mime": im.get("mimeType", ""), "bytes": len(blob), "dims": dims, "sig": sig, "sha": __import__("hashlib").sha1(blob).hexdigest()[:10]})

    def tex_info(ti):
        if ti is None:
            return None
        t = textures[ti["index"]]
        return img_info[t["source"]]["index"]

    mat_info = []
    for i, m in enumerate(mats):
        pbr = m.get("pbrMetallicRoughness", {})
        info = {
            "index": i, "name": m.get("name", ""),
            "baseColorFactor": [round(v, 4) for v in pbr.get("baseColorFactor", [1, 1, 1, 1])],
            "metallicFactor": pbr.get("metallicFactor", 1.0), "roughnessFactor": pbr.get("roughnessFactor", 1.0),
            "baseColorTex": tex_info(pbr.get("baseColorTexture")),
            "metalRoughTex": tex_info(pbr.get("metallicRoughnessTexture")),
            "normalTex": tex_info(m.get("normalTexture")),
            "occlusionTex": tex_info(m.get("occlusionTexture")),
            "emissiveFactor": m.get("emissiveFactor"), "emissiveTex": tex_info(m.get("emissiveTexture")),
            "emissiveStrength": m.get("extensions", {}).get("KHR_materials_emissive_strength", {}).get("emissiveStrength"),
            "alphaMode": m.get("alphaMode", "OPAQUE"), "doubleSided": m.get("doubleSided", False),
            "extensions": list(m.get("extensions", {}).keys()),
        }
        mat_info.append(info)

    # ---- mesh bounds per node
    def acc_minmax(ai):
        a = accessors[ai]
        return a.get("min"), a.get("max"), a["count"], a["componentType"], a["type"]

    node_rows = []
    total_tris = 0
    total_verts = 0
    gmin = [1e9] * 3
    gmax = [-1e9] * 3
    mesh_usage = {}
    for ni, n in enumerate(nodes):
        if "mesh" not in n:
            continue
        me = meshes[n["mesh"]]
        t = n.get("translation", [0, 0, 0])
        tris = verts = 0
        lo = [1e9] * 3
        hi = [-1e9] * 3
        mt = []
        for pr in me["primitives"]:
            pa = pr["attributes"]["POSITION"]
            mn, mx, cnt, ct, ty = acc_minmax(pa)
            verts += cnt
            if "indices" in pr:
                idx = accessors[pr["indices"]]
                tris += idx["count"] // 3
            else:
                tris += cnt // 3
            for k in range(3):
                lo[k] = min(lo[k], mn[k] + t[k])
                hi[k] = max(hi[k], mx[k] + t[k])
                gmin[k] = min(gmin[k], mn[k] + t[k])
                gmax[k] = max(gmax[k], mx[k] + t[k])
            mi = pr.get("material")
            if mi is not None and mat_info[mi]["name"] not in mt:
                mt.append(mat_info[mi]["name"])
        total_tris += tris
        total_verts += verts
        node_rows.append({"name": n.get("name", ""), "path": path_of(ni), "translation": [round(v, 4) for v in t], "tris": tris, "verts": verts,
                          "min": [round(v, 3) for v in lo], "max": [round(v, 3) for v in hi], "materials": mt,
                          "rotation": n.get("rotation"), "scale": n.get("scale")})
        for mname in mt:
            mesh_usage.setdefault(mname, 0)
            mesh_usage[mname] += tris

    # nodes without mesh (root etc.)
    empties = [{"name": n.get("name", ""), "path": path_of(i), "children": [nodes[c].get("name", "") for c in n.get("children", [])]} for i, n in enumerate(nodes) if "mesh" not in n and n.get("children")]

    report = {
        "glb": str(GLB), "bytes": GLB.stat().st_size, "mb": round(GLB.stat().st_size / 1048576.0, 2),
        "asset": js.get("asset"), "extensionsUsed": js.get("extensionsUsed", []), "extensionsRequired": js.get("extensionsRequired", []),
        "counts": {"nodes": len(nodes), "meshes": len(meshes), "materials": len(mats), "textures": len(textures), "images": len(images),
                   "mesh_nodes": len(node_rows), "total_tris": total_tris, "total_verts": total_verts,
                   "embedded_image_bytes": sum(i["bytes"] for i in img_info)},
        "bounds_gltf": {"min": [round(v, 3) for v in gmin], "max": [round(v, 3) for v in gmax], "dims": [round(gmax[k] - gmin[k], 3) for k in range(3)]},
        "contract": {},
        "empties": empties, "nodes": node_rows, "materials": mat_info, "images": img_info,
        "texture_bytes_by_material": {},
    }
    for mat in mat_info:
        for key in ("baseColorTex", "normalTex", "metalRoughTex", "emissiveTex", "occlusionTex"):
            if mat[key] is not None:
                report["texture_bytes_by_material"][mat["name"]] = report["texture_bytes_by_material"].get(mat["name"], 0) + img_info[mat[key]]["bytes"]
    used_imgs = set()
    for mat in mat_info:
        for key in ("baseColorTex", "normalTex", "metalRoughTex", "emissiveTex", "occlusionTex"):
            if mat[key] is not None:
                used_imgs.add(mat[key])
    report["unused_images"] = [im["name"] for im in img_info if im["index"] not in used_imgs]

    # contract checks
    by_name = {r["name"]: r for r in node_rows}
    for nm in ("RADAR", "FLAG", "HELM"):
        r = by_name.get(nm)
        report["contract"][nm] = None if r is None else {"path": r["path"], "origin_gltf": r["translation"], "tris": r["tris"], "min": r["min"], "max": r["max"]}
    report["has_root_FengqiaoHao"] = any(n.get("name") == "FengqiaoHao" for n in nodes)
    report["root_children"] = [nodes[c].get("name", "") for c in nodes[[n.get("name") for n in nodes].index("FengqiaoHao")].get("children", [])] if report["has_root_FengqiaoHao"] else []

    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2)

    print("=" * 78)
    print("GLB AUDIT  %s" % report["glb"])
    print("  size: %.2f MB | nodes %d (mesh nodes %d) | materials %d | images %d | tris %d | verts %d" % (
        report["mb"], len(nodes), len(node_rows), len(mats), len(images), total_tris, total_verts))
    print("  embedded images: %.2f MB | extensions: %s" % (sum(i["bytes"] for i in img_info) / 1048576.0, ", ".join(report["extensionsUsed"])))
    print("  bounds glTF (x port, y up, z bow): min=%s max=%s dims=%s" % (report["bounds_gltf"]["min"], report["bounds_gltf"]["max"], report["bounds_gltf"]["dims"]))
    print("  root 'FengqiaoHao' present: %s | direct children: %d" % (report["has_root_FengqiaoHao"], len(report["root_children"])))
    for nm, r in report["contract"].items():
        print("  contract %-6s -> %s" % (nm, "MISSING" if r is None else "origin=%s tris=%d path=%s" % (r["origin_gltf"], r["tris"], r["path"])))
    print("  materials:")
    for m in mat_info:
        t = []
        if m["baseColorTex"] is not None:
            t.append("base=" + img_info[m["baseColorTex"]]["name"])
        if m["normalTex"] is not None:
            t.append("nrm=" + img_info[m["normalTex"]]["name"])
        if m["metalRoughTex"] is not None:
            t.append("orm=" + img_info[m["metalRoughTex"]]["name"])
        if m["emissiveTex"] is not None:
            t.append("emis=" + img_info[m["emissiveTex"]]["name"])
        print("    %-18s tris=%7d alpha=%-6s ds=%-5s %s" % (m["name"], mesh_usage.get(m["name"], 0), m["alphaMode"], m["doubleSided"], " ".join(t)))
    print("  images:")
    for im in sorted(img_info, key=lambda x: -x["bytes"]):
        print("    #%02d %-26s %-4s %s %6.1f KB" % (im["index"], im["name"], im["sig"], im["dims"], im["bytes"] / 1024.0))
    print("  table -> %s" % OUT)
    return report


if __name__ == "__main__":
    main()
