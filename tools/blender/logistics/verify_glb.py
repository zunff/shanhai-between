#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_glb.py — independent GLB audit (no Blender needed) for the highway logistics park deliverables.

Parses every *.glb under public/models/logistics (assemblies + kit/), reads the GLB JSON chunk
for nodes, meshes, materials, textures, embedded images, cameras/lights, and checks:
  * single root node named like the file (assemblies) / kit component name (kit)
  * no cameras, no lights (KHR_lights_punctual), no animations/skins
  * all images embedded (bufferView, JPEG/PNG), resolution & byte budget
  * node/mesh/triangle counts and world-space bounds (glTF Y-up)
  * materials with texture bindings (baseColor / normal / metallicRoughness / emissive)
Writes tools/blender/logistics/glb_report.json and prints a compact summary.

Run:  <bundled python> tools/blender/logistics/verify_glb.py
"""
import json
import math
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MODELS = ROOT / "public" / "models" / "logistics"
OUT = HERE / "glb_report.json"


def load_glb(path):
    data = path.read_bytes()
    magic, version, length = struct.unpack_from("<4sII", data, 0)
    assert magic == b"glTF" and version == 2, "not glTF 2.0 binary"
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
    return js, binchunk, data


def img_dims(blob, mime):
    if blob[:2] == b"\xff\xd8":
        j = 2
        while j < len(blob) - 9:
            if blob[j] != 0xFF:
                j += 1
                continue
            m = blob[j + 1]
            if m in (0xC0, 0xC1, 0xC2):
                h, w = struct.unpack_from(">HH", blob, j + 5)
                return w, h
            seg = struct.unpack_from(">H", blob, j + 2)[0]
            j += 2 + seg
    elif blob[:8] == b"\x89PNG\r\n\x1a\n":
        w, h = struct.unpack_from(">II", blob, 16)
        return w, h
    return None


def quat_to_mat(q):
    x, y, z, w = q
    return [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
            [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
            [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]


def mat_mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def node_local(n):
    if "matrix" in n:
        m = n["matrix"]
        return [[m[c * 4 + r] for c in range(4)] for r in range(4)]
    t = n.get("translation", [0, 0, 0]); r = n.get("rotation", [0, 0, 0, 1]); s = n.get("scale", [1, 1, 1])
    R = quat_to_mat(r)
    return [[R[0][0] * s[0], R[0][1] * s[1], R[0][2] * s[2], t[0]],
            [R[1][0] * s[0], R[1][1] * s[1], R[1][2] * s[2], t[1]],
            [R[2][0] * s[0], R[2][1] * s[1], R[2][2] * s[2], t[2]],
            [0, 0, 0, 1]]


def xform(m, p):
    return [m[i][0] * p[0] + m[i][1] * p[1] + m[i][2] * p[2] + m[i][3] for i in range(3)]


def audit(path):
    js, binchunk, data = load_glb(path)
    nodes = js.get("nodes", []); meshes = js.get("meshes", []); accessors = js.get("accessors", [])
    mats = js.get("materials", []); textures = js.get("textures", []); images = js.get("images", [])
    views = js.get("bufferViews", [])
    parent = {}
    for i, n in enumerate(nodes):
        for c in n.get("children", []):
            parent[c] = i
    roots = [i for i in range(len(nodes)) if i not in parent]

    img_info = []
    for i, im in enumerate(images):
        if "bufferView" in im:
            bv = views[im["bufferView"]]
            blob = binchunk[bv.get("byteOffset", 0): bv.get("byteOffset", 0) + bv["byteLength"]]
            sig = "JPEG" if blob[:2] == b"\xff\xd8" else ("PNG" if blob[:8] == b"\x89PNG\r\n\x1a\n" else "?")
            dims = img_dims(blob, im.get("mimeType", ""))
            img_info.append({"index": i, "name": im.get("name", ""), "mime": im.get("mimeType", ""), "bytes": len(blob),
                             "dims": dims, "sig": sig, "embedded": True})
        else:
            img_info.append({"index": i, "name": im.get("name", ""), "embedded": False})

    def tex_img(ti):
        if ti is None:
            return None
        t = textures[ti["index"]]
        src = t.get("source")
        return img_info[src]["index"] if src is not None else None

    mat_info = []
    for i, m in enumerate(mats):
        pbr = m.get("pbrMetallicRoughness", {})
        mat_info.append({
            "index": i, "name": m.get("name", ""),
            "baseColorFactor": [round(v, 4) for v in pbr.get("baseColorFactor", [1, 1, 1, 1])],
            "baseColorTex": tex_img(pbr.get("baseColorTexture")),
            "metalRoughTex": tex_img(pbr.get("metallicRoughnessTexture")),
            "normalTex": tex_img(m.get("normalTexture")),
            "occlusionTex": tex_img(m.get("occlusionTexture")),
            "emissiveFactor": m.get("emissiveFactor"), "emissiveTex": tex_img(m.get("emissiveTexture")),
            "emissiveStrength": m.get("extensions", {}).get("KHR_materials_emissive_strength", {}).get("emissiveStrength"),
            "alphaMode": m.get("alphaMode", "OPAQUE"), "doubleSided": m.get("doubleSided", False),
        })

    def mesh_tris(mi):
        t = 0
        for p in meshes[mi].get("primitives", []):
            if "indices" in p:
                t += accessors[p["indices"]]["count"] // 3
            else:
                t += accessors[p["attributes"]["POSITION"]]["count"] // 3
        return t

    def mesh_bounds(mi):
        lo = [1e9] * 3; hi = [-1e9] * 3
        for p in meshes[mi].get("primitives", []):
            a = accessors[p["attributes"]["POSITION"]]
            mn, mx = a.get("min"), a.get("max")
            if mn is None:
                continue
            for k in range(3):
                lo[k] = min(lo[k], mn[k]); hi[k] = max(hi[k], mx[k])
        return lo, hi

    # world transforms by DFS
    world = {}
    tri_total = 0; vert_total = 0
    node_rows = []

    def visit(i, pm):
        n = nodes[i]
        wm = mat_mul(pm, node_local(n))
        world[i] = wm
        if "mesh" in n:
            mi = n["mesh"]
            node_rows.append({"node": n.get("name", "node%d" % i), "mesh": meshes[mi].get("name", ""), "tris": mesh_tris(mi)})
        for c in n.get("children", []):
            visit(c, wm)

    for r in roots:
        visit(r, [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]])

    lo = [1e9] * 3; hi = [-1e9] * 3
    for i, n in enumerate(nodes):
        if "mesh" not in n or i not in world:
            continue
        mi = n["mesh"]; ml, mh = mesh_bounds(mi)
        tri_total += mesh_tris(mi)
        for p in meshes[mi].get("primitives", []):
            vert_total += accessors[p["attributes"]["POSITION"]]["count"]
        wm = world[i]
        for cx in range(8):
            p = [ml[0] if cx & 1 else mh[0], ml[1] if cx & 2 else mh[1], ml[2] if cx & 4 else mh[2]]
            q = xform(wm, p)
            for k in range(3):
                lo[k] = min(lo[k], q[k]); hi[k] = max(hi[k], q[k])
    if tri_total == 0:
        lo = hi = [0, 0, 0]
    used_mats = sorted({p.get("material") for m in meshes for p in m.get("primitives", []) if p.get("material") is not None})
    ext_used = list(js.get("extensionsUsed", []))
    issues = []
    if len(roots) != 1:
        issues.append("root_count=%d" % len(roots))
    root_name = nodes[roots[0]].get("name", "") if roots else ""
    if root_name != path.stem:
        issues.append("root '%s' != file stem '%s'" % (root_name, path.stem))
    if js.get("cameras"):
        issues.append("cameras present")
    if "KHR_lights_punctual" in ext_used:
        issues.append("lights present")
    if js.get("animations") or js.get("skins"):
        issues.append("animations/skins present")
    if any(not im.get("embedded", False) for im in img_info):
        issues.append("external image")
    if not img_info and tri_total > 0:
        pass  # solid-colour or untextured kit is fine
    for im in img_info:
        if im.get("dims") and max(im["dims"]) > 3072:
            issues.append("image %s too large %s" % (im.get("name"), im["dims"]))
    filesize = len(data)
    if filesize > 25 * 1024 * 1024:
        issues.append("file > 25 MB")
    return {
        "file": str(path.relative_to(MODELS)).replace("\\", "/"), "bytes": filesize,
        "root": root_name, "roots": [nodes[r].get("name", "") for r in roots],
        "nodes": len(nodes), "mesh_nodes": len(node_rows), "meshes": len(meshes),
        "tris": tri_total, "verts": vert_total,
        "bounds_gltf_yup_min": [round(v, 3) for v in lo], "bounds_gltf_yup_max": [round(v, 3) for v in hi],
        "dims_gltf_xyz": [round(hi[k] - lo[k], 3) for k in range(3)],
        "materials": [mat_info[i] for i in used_mats],
        "material_count": len(used_mats), "texture_count": len(textures),
        "images": img_info, "image_bytes": sum(im.get("bytes", 0) for im in img_info),
        "extensionsUsed": ext_used,
        "has_cameras": bool(js.get("cameras")), "has_lights": "KHR_lights_punctual" in ext_used,
        "has_animations": bool(js.get("animations") or js.get("skins")),
        "issues": issues,
    }


def main():
    files = sorted(MODELS.glob("*.glb")) + sorted((MODELS / "kit").glob("*.glb"))
    if not files:
        print("no GLB files found under", MODELS)
        sys.exit(1)
    rows = []
    for f in files:
        try:
            rows.append(audit(f))
        except Exception as e:
            rows.append({"file": str(f.relative_to(MODELS)).replace("\\", "/"), "error": repr(e), "issues": ["audit failed"]})
    asm = [r for r in rows if "/" not in r["file"]]
    kit = [r for r in rows if "/" in r["file"]]
    summary = {
        "generated": __import__("time").strftime("%Y-%m-%d %H:%M:%S"),
        "model_dir": str(MODELS),
        "files": len(rows), "assembly_files": len(asm), "kit_files": len(kit),
        "total_bytes": sum(r.get("bytes", 0) for r in rows),
        "assembly_bytes": sum(r.get("bytes", 0) for r in asm),
        "kit_bytes": sum(r.get("bytes", 0) for r in kit),
        "total_tris": sum(r.get("tris", 0) for r in rows),
        "assembly_tris": sum(r.get("tris", 0) for r in asm),
        "kit_tris": sum(r.get("tris", 0) for r in kit),
        "total_images": sum(len(r.get("images", [])) for r in rows),
        "images_embedded": all(all(im.get("embedded", False) for im in r.get("images", [])) for r in rows),
        "files_with_cameras": [r["file"] for r in rows if r.get("has_cameras")],
        "files_with_lights": [r["file"] for r in rows if r.get("has_lights")],
        "files_with_animations": [r["file"] for r in rows if r.get("has_animations")],
        "issues": {r["file"]: r.get("issues", []) for r in rows if r.get("issues") or "error" in r},
    }
    report = {"summary": summary, "files": rows}
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("=" * 96)
    print("%-28s %8s %8s %7s %7s %5s %5s  %s" % ("file", "KB", "tris", "nodes", "imgs", "mats", "MB?", "bounds dims (gltf x,y,z) / issues"))
    for r in rows:
        if "error" in r:
            print(r["file"], "ERROR", r["error"])
            continue
        print("%-28s %8.1f %8d %7d %7d %5d %5d  %s %s" % (r["file"], r["bytes"] / 1024.0, r["tris"], r["nodes"], len(r["images"]), r["material_count"], 0,
                                                     r["dims_gltf_xyz"], ("ISSUES: " + "; ".join(r["issues"])) if r["issues"] else ""))
    print("-" * 96)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print("report ->", OUT)
    if summary["issues"]:
        sys.exit(2)


if __name__ == "__main__":
    main()
