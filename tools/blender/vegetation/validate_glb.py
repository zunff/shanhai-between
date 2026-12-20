"""
validate_glb.py — parse the exported GLBs independently of Blender and report / check:
  * root node name, nodes, mesh primitives, triangle count
  * accessor POSITION min/max -> Y-up height, crown width, origin at ground (min y ~ 0)
  * materials: alphaMode / alphaCutoff / doubleSided / baseColorTexture presence
  * images: mimeType, embedded bufferView, byte size, pixel dimensions, sampler wrap
  * file size, total triangles / bytes across the pack
Run with plain Python 3 (stdlib only):
    <deps python> tools/blender/vegetation/validate_glb.py
Writes tools/blender/vegetation/validation.json and prints a summary table.
"""
import os
import sys
import json
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))  # project root (HERE = tools/blender/vegetation)
OUT_DIR = os.path.join(ROOT, "public", "models", "vegetation")
KIT_DIR = os.path.join(OUT_DIR, "kit")
VALIDATION_PATH = os.path.join(HERE, "validation.json")

ORDER = ["pine", "fir", "maple", "ginkgo", "camphor", "willow", "bamboo", "shrub", "grass", "reeds", "flowers", "rock"]
EXPECT_TREES = {"pine", "fir", "maple", "ginkgo", "camphor", "willow"}


def img_dims(data):
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        w, h = struct.unpack(">II", data[16:24])
        return w, h, "PNG"
    if data[:2] == b"\xff\xd8":
        i = 2
        while i < len(data) - 9:
            if data[i] != 0xFF:
                i += 1
                continue
            marker = data[i + 1]
            if marker in (0xC0, 0xC1, 0xC2):
                h, w = struct.unpack(">HH", data[i + 5:i + 9])
                return w, h, "JPEG"
            seglen = struct.unpack(">H", data[i + 2:i + 4])[0]
            i += 2 + seglen
        return 0, 0, "JPEG"
    return 0, 0, "?"


def parse_glb(path):
    with open(path, "rb") as f:
        data = f.read()
    magic, ver, total = struct.unpack_from("<4sII", data, 0)
    assert magic == b"glTF" and ver == 2, "bad GLB header"
    off = 12
    chunks = []
    while off < total:
        clen, ctype = struct.unpack_from("<II", data, off)
        chunks.append((ctype, data[off + 8:off + 8 + clen]))
        off += 8 + clen
    js = json.loads(chunks[0][1].decode("utf-8"))
    bin_chunk = b""
    for ctype, cdata in chunks[1:]:
        if ctype == 0x004E4942:
            bin_chunk = cdata
    return js, bin_chunk, len(data)


def check(key, path, stats):
    js, binc, size = parse_glb(path)
    issues = []
    # ---- nodes / roots ----
    scene = js["scenes"][js.get("scene", 0)]
    roots = scene["nodes"]
    root_names = [js["nodes"][i].get("name", "") for i in roots]
    nodes = js.get("nodes", [])
    # ---- meshes ----
    tris = 0
    prims = []
    mn = [1e9, 1e9, 1e9]
    mx = [-1e9, -1e9, -1e9]
    for ni in roots:
        for ci in nodes[ni].get("children", []):
            node = nodes[ci]
            if "mesh" not in node:
                continue
            mesh = js["meshes"][node["mesh"]]
            for p in mesh["primitives"]:
                acc = js["accessors"][p["attributes"]["POSITION"]]
                for k in range(3):
                    mn[k] = min(mn[k], acc["min"][k])
                    mx[k] = max(mx[k], acc["max"][k])
                ia = js["accessors"][p["indices"]]
                tris += ia["count"] // 3
                matname = js["materials"][p["material"]]["name"] if "material" in p else None
                prims.append(dict(material=matname, tris=ia["count"] // 3, verts=acc["count"],
                                  attrs=sorted(p["attributes"].keys())))
    # ---- materials ----
    mats = []
    for m in js.get("materials", []):
        pbr = m.get("pbrMetallicRoughness", {})
        tex = pbr.get("baseColorTexture")
        info = dict(name=m.get("name"), alphaMode=m.get("alphaMode", "OPAQUE"), alphaCutoff=m.get("alphaCutoff", None),
                    doubleSided=m.get("doubleSided", False), hasBaseColorTex=tex is not None,
                    baseColorFactor=pbr.get("baseColorFactor"), metallic=pbr.get("metallicFactor", 1.0),
                    roughness=pbr.get("roughnessFactor", 1.0))
        mats.append(info)
    # ---- images / textures / samplers ----
    imgs = []
    for im in js.get("images", []):
        bv = js["bufferViews"][im["bufferView"]]
        raw = binc[bv.get("byteOffset", 0): bv.get("byteOffset", 0) + bv["byteLength"]]
        w, h, fmt = img_dims(raw)
        imgs.append(dict(name=im.get("name"), mime=im.get("mimeType"), bytes=bv["byteLength"], w=w, h=h, fmt=fmt,
                         embedded=True, bufferView=im["bufferView"]))
    samplers = js.get("samplers", [])
    leaf_names = set(stats.get("leaf_mats", []))
    for m in mats:
        if (m["name"] or "").startswith("Kit_Leaf_"):
            leaf_names.add(m["name"])
    # ---- checks ----
    if not root_names or not root_names[0]:
        issues.append("missing root node name")
    ground = mn[1]
    ground_pivot = (key in ORDER) or key.startswith("trunk") or key.startswith("bamboo_culm") or key.startswith("rock_")
    if ground_pivot and (ground < -0.08 or ground > 0.08):
        issues.append("origin not at ground: min y = %.3f" % ground)
    if key.startswith("branch_") and abs(mn[0]) > 0.02 and abs(mn[1]) > 0.02:
        pass
    if key in EXPECT_TREES and not (4000 <= tris <= 12000):
        issues.append("tree tris out of 4k-12k: %d" % tris)
    leaf_mats = [m for m in mats if m["name"] in leaf_names]
    for m in leaf_mats:
        if m["alphaMode"] != "MASK":
            issues.append("leaf material %s alphaMode=%s" % (m["name"], m["alphaMode"]))
        if not m["doubleSided"]:
            issues.append("leaf material %s not doubleSided" % m["name"])
        if not m["hasBaseColorTex"]:
            issues.append("leaf material %s has no baseColorTexture" % m["name"])
    for m in mats:
        if m["name"] not in leaf_names and m["alphaMode"] != "OPAQUE":
            issues.append("opaque material %s has alphaMode=%s" % (m["name"], m["alphaMode"]))
    for m in mats:
        if not m["hasBaseColorTex"]:
            issues.append("material %s has no texture" % m["name"])
    for s in imgs:
        if s["bytes"] < 1000 or s["w"] == 0:
            issues.append("bad embedded image %s" % s["name"])
    for sm in samplers:
        if sm.get("wrapS", 10497) != 10497 or sm.get("wrapT", 10497) != 10497:
            issues.append("non-REPEAT sampler: %s" % sm)
    if key in ORDER and size > 2 * 1024 * 1024:
        issues.append("species GLB larger than 2 MB: %.2f MB" % (size / 1048576.0))
    # alphaMode list
    alpha_modes = {m["name"]: m["alphaMode"] for m in mats}
    rec = dict(
        key=key, file=key + ".glb", bytes=size, kb=round(size / 1024.0, 1),
        root_node=root_names[0] if root_names else None, node_count=len(nodes), prims=prims, tris=tris,
        bbox_gltf=dict(min=[round(v, 3) for v in mn], max=[round(v, 3) for v in mx]),
        height=round(mx[1] - mn[1], 2), crown_width=round(mx[0] - mn[0], 2), depth=round(mx[2] - mn[2], 2),
        min_y=round(mn[1], 3),
        materials=mats, images=imgs, samplers=samplers, alpha_modes=alpha_modes,
        generator=js.get("asset", {}).get("generator"),
        issues=issues,
    )
    return rec


def main():
    stats = {}
    sp = os.path.join(HERE, "build_stats.json")
    if os.path.exists(sp):
        with open(sp, "r", encoding="utf-8") as f:
            stats = json.load(f)
    out = {}
    tot_tris = 0
    tot_bytes = 0
    ok = True
    for key in ORDER:
        path = os.path.join(OUT_DIR, key + ".glb")
        if not os.path.exists(path):
            print("MISSING", key)
            ok = False
            continue
        rec = check(key, path, stats.get(key, {}))
        out[key] = rec
        tot_tris += rec["tris"]
        tot_bytes += rec["bytes"]
        flag = "OK" if not rec["issues"] else "ISSUES: " + "; ".join(rec["issues"])
        if rec["issues"]:
            ok = False
        print("%-8s %-16s H=%5.2f W=%5.2f D=%5.2f minY=%6.3f tris=%5d prims=%d  %6.0f KB  %s" % (
            key, rec["root_node"], rec["height"], rec["crown_width"], rec["depth"], rec["min_y"], rec["tris"],
            len(rec["prims"]), rec["kb"], flag))
        for m in rec["materials"]:
            print("           mat %-18s alpha=%-6s cutoff=%-4s double=%s tex=%s rough=%.2f metal=%.2f" % (
                m["name"], m["alphaMode"], m["alphaCutoff"], m["doubleSided"], m["hasBaseColorTex"], m["roughness"], m["metallic"]))
        for im in rec["images"]:
            print("           img %-18s %s %dx%d  %.0f KB embedded=%s" % (im["name"], im["fmt"], im["w"], im["h"], im["bytes"] / 1024.0, im["embedded"]))
    print("-" * 100)
    print("TOTAL: %d tris, %.2f MB across %d GLBs | all checks: %s" % (tot_tris, tot_bytes / 1048576.0, len(out), "PASS" if ok else "FAIL"))
    # ---- kit GLBs ----
    kit = {}
    kit_bytes = 0
    kit_tris = 0
    kit_ok = True
    if os.path.isdir(KIT_DIR):
        print("-" * 100)
        print("KIT (public/models/vegetation/kit):")
        for fn in sorted(os.listdir(KIT_DIR)):
            if not fn.endswith(".glb"):
                continue
            rec = check(fn[:-4], os.path.join(KIT_DIR, fn), {})
            kit[fn[:-4]] = rec
            kit_bytes += rec["bytes"]
            kit_tris += rec["tris"]
            flag = "OK" if not rec["issues"] else "ISSUES: " + "; ".join(rec["issues"])
            if rec["issues"]:
                kit_ok = False
            am = " ".join("%s=%s%s" % (m["name"], m["alphaMode"], "/2s" if m["doubleSided"] else "") for m in rec["materials"])
            print("%-20s %-22s H=%5.2f W=%5.2f tris=%5d prims=%d %6.1f KB  [%s]  %s" % (
                fn, rec["root_node"], rec["height"], rec["crown_width"], rec["tris"], len(rec["prims"]), rec["kb"], am, flag))
        print("KIT TOTAL: %d GLBs, %d tris, %.2f MB | checks: %s" % (len(kit), kit_tris, kit_bytes / 1048576.0, "PASS" if kit_ok else "FAIL"))
    grand_bytes = tot_bytes + kit_bytes
    grand_tris = tot_tris + kit_tris
    ok_all = ok and kit_ok
    print("GRAND TOTAL: %d GLBs, %d tris, %.2f MB (limit 14 MB) | all checks: %s" % (len(out) + len(kit), grand_tris, grand_bytes / 1048576.0, "PASS" if ok_all else "FAIL"))
    summary = dict(total_tris=tot_tris, total_bytes=tot_bytes, total_mb=round(tot_bytes / 1048576.0, 2),
                   glb_count=len(out), all_ok=ok, species=out,
                   kit=kit, kit_total_tris=kit_tris, kit_total_bytes=kit_bytes, kit_mb=round(kit_bytes / 1048576.0, 2),
                   kit_count=len(kit), kit_ok=kit_ok, grand_total_bytes=grand_bytes, grand_total_tris=grand_tris,
                   grand_total_mb=round(grand_bytes / 1048576.0, 2), all_ok_including_kit=ok_all)
    with open(VALIDATION_PATH, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=1)
    print("written", VALIDATION_PATH)
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
