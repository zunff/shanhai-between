"""
verify_glb.py — standalone GLB contract verifier for public/models/ship/wheelhouse.glb
Usage:  python tools/blender/ship-interior/verify_glb.py [path-to-glb]
Writes tools/blender/ship-interior/verify_report.json and prints a readable summary.
Pure Python (struct/json/math only).
"""
import os, sys, json, struct, math

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
GLB = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "public", "models", "ship", "wheelhouse.glb")
OUT_JSON = os.path.join(HERE, "verify_report.json")

EXPECTED_HELM_T = [0.0, 3.90, -3.06]
EXPECTED_HELM_Q = [math.sin(math.radians(5.0)), 0.0, 0.0, math.cos(math.radians(5.0))]


def load_glb(path):
    data = open(path, "rb").read()
    magic, ver, length = struct.unpack_from("<4sII", data, 0)
    assert magic == b"glTF" and ver == 2
    off = 12
    js = None; binc = b""
    while off < len(data):
        clen, ctype = struct.unpack_from("<II", data, off); off += 8
        chunk = data[off:off + clen]; off += clen
        if ctype == 0x4E4F534A:
            js = json.loads(chunk.decode("utf-8"))
        elif ctype == 0x004E4942:
            binc = chunk
    return js, binc, len(data)


def mat_mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def trs_matrix(n):
    if "matrix" in n:
        m = n["matrix"]
        return [[m[c * 4 + r] for c in range(4)] for r in range(4)]
    t = n.get("translation", [0, 0, 0]); q = n.get("rotation", [0, 0, 0, 1]); s = n.get("scale", [1, 1, 1])
    x, y, z, w = q
    R = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
         [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
         [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
    return [[R[r][c] * s[c] for c in range(3)] + [t[r]] for r in range(3)] + [[0, 0, 0, 1]]


def apply_m(m, p):
    return [sum(m[r][c] * p[c] for c in range(3)) + m[r][3] for r in range(3)]


def transform_dir(m, d):
    return [sum(m[r][c] * d[c] for c in range(3)) for r in range(3)]


def rnd(v, n=4):
    return [round(float(x), n) for x in v]


def read_accessor_vec3(js, binc, idx):
    acc = js["accessors"][idx]; bv = js["bufferViews"][acc["bufferView"]]
    base = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
    stride = bv.get("byteStride", 12); cnt = acc["count"]
    out = []
    for i in range(cnt):
        out.append(struct.unpack_from("<fff", binc, base + i * stride))
    return out


def main():
    js, binc, size = load_glb(GLB)
    nodes = js.get("nodes", []); meshes = js.get("meshes", []); mats = js.get("materials", [])
    accs = js.get("accessors", []); images = js.get("images", []); texs = js.get("textures", [])
    bvs = js.get("bufferViews", [])
    checks = []

    def chk(name, ok, detail):
        checks.append({"name": name, "pass": bool(ok), "detail": detail})
        return ok

    # ---------------- traversal ----------------
    scenes = js.get("scenes", [])
    roots = scenes[js.get("scene", 0)].get("nodes", [])
    parent = {}; world = {}; order = []
    def walk(ni, pm, par):
        n = nodes[ni]
        wm = mat_mul(pm, trs_matrix(n))
        world[ni] = wm; parent[ni] = par; order.append(ni)
        for c in n.get("children", []):
            walk(c, wm, ni)
    I4 = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
    for r in roots:
        walk(r, I4, None)

    def node_local_bbox(ni):
        n = nodes[ni]; mi = n.get("mesh")
        if mi is None:
            return None
        lo = [1e9] * 3; hi = [-1e9] * 3; tris = 0; matnames = []
        for p in meshes[mi]["primitives"]:
            pa = accs[p["attributes"]["POSITION"]]
            for k in range(3):
                lo[k] = min(lo[k], pa["min"][k]); hi[k] = max(hi[k], pa["max"][k])
            if "indices" in p:
                tris += accs[p["indices"]]["count"] // 3
            else:
                tris += pa["count"] // 3
            if "material" in p:
                matnames.append(mats[p["material"]].get("name", "?"))
        return lo, hi, tris, matnames

    def world_bbox(ni):
        lb = node_local_bbox(ni)
        if lb is None:
            return None
        lo, hi, _, _ = lb
        wlo = [1e9] * 3; whi = [-1e9] * 3
        for cx in (lo[0], hi[0]):
            for cy in (lo[1], hi[1]):
                for cz in (lo[2], hi[2]):
                    p = apply_m(world[ni], [cx, cy, cz])
                    for k in range(3):
                        wlo[k] = min(wlo[k], p[k]); whi[k] = max(whi[k], p[k])
        return wlo, whi

    # ---------------- summary ----------------
    total_tris = 0; total_verts = 0; wlo = [1e9] * 3; whi = [-1e9] * 3
    module_rows = []
    for ni in order:
        n = nodes[ni]
        if "mesh" not in n:
            continue
        lo, hi, tris, matnames = node_local_bbox(ni)
        b = world_bbox(ni)
        total_tris += tris
        pset = set()
        for p in meshes[n["mesh"]]["primitives"]:
            total_verts += accs[p["attributes"]["POSITION"]]["count"]
            pset.add(mats[p["material"]]["name"] if "material" in p else "?")
        for k in range(3):
            wlo[k] = min(wlo[k], b[0][k]); whi[k] = max(whi[k], b[1][k])
        module_rows.append({
            "name": n.get("name", "?"), "parent": nodes[parent[ni]].get("name") if parent[ni] is not None else None,
            "pivot": rnd(n.get("translation", [0, 0, 0])), "tris": tris, "local_verts": sum(accs[p["attributes"]["POSITION"]]["count"] for p in meshes[n["mesh"]]["primitives"]),
            "bbox_min": rnd(b[0]), "bbox_max": rnd(b[1]), "materials": sorted(pset),
        })

    chk("glb_size_under_18MB", size <= 18 * 1024 * 1024, "%d bytes (%.2f MB); target 14-18 MB" % (size, size / 1e6))
    chk("triangle_budget_80k_250k", 80000 <= total_tris <= 250000, "%d triangles, %d vertices" % (total_tris, total_verts))

    # ---------------- root structure / HELM ----------------
    scene_roots = [nodes[r].get("name") for r in roots]
    chk("single_root_empty_Wheelhouse", scene_roots == ["Wheelhouse"] and "mesh" not in nodes[roots[0]], "scene root nodes: %s" % scene_roots)
    helm_idx = next((i for i, n in enumerate(nodes) if n.get("name") == "HELM"), None)
    ok_helm = helm_idx is not None
    chk("HELM_node_exists", ok_helm, "node index %s" % helm_idx)
    helm_info = {}
    if ok_helm:
        hn = nodes[helm_idx]
        t = hn.get("translation", [0, 0, 0]); q = hn.get("rotation", [0, 0, 0, 1]); s = hn.get("scale", [1, 1, 1])
        pname = nodes[parent[helm_idx]].get("name") if parent[helm_idx] is not None else None
        chk("HELM_direct_child_of_identity_root", pname == "Wheelhouse" and nodes[parent[helm_idx]].get("rotation") is None and nodes[parent[helm_idx]].get("translation") is None, "parent=%s (identity, no rotation)" % pname)
        chk("HELM_origin_at_hub_center", all(abs(t[i] - EXPECTED_HELM_T[i]) < 2e-3 for i in range(3)), "translation=%s expected=%s (glTF: x=port, y=up, z=bow)" % (rnd(t), EXPECTED_HELM_T))
        qt = [math.sin(math.radians(5.0)), 0.0, 0.0, math.cos(math.radians(5.0))]
        dot = abs(sum(q[i] * qt[i] for i in range(4)))
        chk("HELM_rest_rotation_is_10deg_about_local_X", dot > 0.99999, "quaternion xyzw=%s expected=%s (10 deg tilt: top leans toward bow, face normal tilts 10 deg up toward the eye)" % (rnd(q, 5), rnd(qt, 5)))
        chk("HELM_unit_scale", all(abs(x - 1.0) < 1e-5 for x in s), "scale=%s" % s)
        lo, hi, tris, matnames = node_local_bbox(helm_idx)
        lb = node_local_bbox(helm_idx)
        chk("HELM_single_mesh_with_multiple_materials", len(meshes[hn["mesh"]]["primitives"]) >= 3, "primitives=%d, materials=%s, tris=%d" % (len(meshes[hn["mesh"]]["primitives"]), matnames, tris))
        # read vertices (local frame) for the rim-plane test
        prim = meshes[hn["mesh"]]["primitives"][0]
        verts = []
        # union of all primitives' vertices in local frame: need each primitive's accessor; use POSITION accessor for each primitive offsetting is unnecessary for radial metric
        for p in meshes[hn["mesh"]]["primitives"]:
            verts += read_accessor_vec3(js, binc, p["attributes"]["POSITION"])
        rmax = max(math.hypot(v[0], v[1]) for v in verts)
        rim = [v for v in verts if 0.345 <= math.hypot(v[0], v[1]) <= 0.425]
        spoke = [v for v in verts if 0.15 <= math.hypot(v[0], v[1]) <= 0.34]
        grip = [v for v in verts if math.hypot(v[0], v[1]) >= 0.43]
        rim_z = max(abs(v[2]) for v in rim) if rim else 99
        sp_z = max(abs(v[2]) for v in spoke) if spoke else 99
        chk("HELM_wheel_plane_is_local_XY_axis_is_local_Z", lb[1][2] - lb[0][2] < 0.40 and lb[1][0] - lb[0][0] > 0.99 and lb[1][1] - lb[0][1] > 0.98 and rim_z < 0.04,
            "local bbox x[%.3f,%.3f] y[%.3f,%.3f] z[%.3f,%.3f]; rim max|z|=%.4f, spokes max|z|=%.4f; outer handle radius=%.3f m (rim R~0.417 m, overall dia ~%.2f m)" % (lb[0][0], lb[1][0], lb[0][1], lb[1][1], lb[0][2], lb[1][2], rim_z, sp_z, rmax, rmax * 2))
        # world axis & bbox
        z_axis_w = transform_dir(world[helm_idx], [0, 0, 1])
        face_w = [-z_axis_w[0], -z_axis_w[1], -z_axis_w[2]]
        b = world_bbox(helm_idx)
        hm = world[helm_idx]
        chk("HELM_local_Z_is_the_spin_axle", abs(z_axis_w[0]) < 1e-4 and z_axis_w[2] > 0.95 and z_axis_w[1] < 0,
            "world direction of local +Z = %s (mostly up, slightly toward bow); visible face normal = local -Z = %s (toward helmsman & up 10 deg). Applying Rz(beta) in local space rotates every vertex in the local XY wheel plane and leaves local Z unchanged." % (rnd(z_axis_w, 5), rnd(face_w, 5)))
        helm_info = {
            "node_index": helm_idx, "parent": pname, "translation": rnd(t), "rotation_xyzw": rnd(q, 6), "scale": s,
            "rest_euler_xyz_deg": [10.0, 0.0, 0.0],
            "local_bbox": {"min": rnd(lb[0]), "max": rnd(lb[1])},
            "world_bbox": {"min": rnd(b[0]), "max": rnd(b[1])},
            "local_axis_Z_in_world": rnd(z_axis_w, 5), "face_normal_local_minusZ_in_world": rnd(face_w, 5),
            "rim_radius_m": 0.417, "rim_diameter_m": 0.834, "outer_handle_radius_m": round(rmax, 4), "overall_diameter_m": round(rmax * 2, 4),
            "hub_origin_gltf": EXPECTED_HELM_T, "triangles": tris, "materials": matnames,
            "js_contract": "helm.rotation.z = steer * 4.6  (Three.js XYZ Euler = Rx(10deg) * Rz(beta)); positive -> clockwise seen from helmsman",
        }

    # ---------------- materials / textures / extensions ----------------
    ext_used = js.get("extensionsUsed", [])
    ext_req = js.get("extensionsRequired", [])
    mat_rows = []
    n_tex_mat = 0; n_emissive = 0; n_normal = 0
    for m in mats:
        pbr = m.get("pbrMetallicRoughness", {})
        row = {"name": m.get("name"), "alphaMode": m.get("alphaMode", "OPAQUE"), "doubleSided": m.get("doubleSided", False),
               "baseColorTexture": "baseColorTexture" in pbr, "baseColorFactor": rnd(pbr.get("baseColorFactor", [1, 1, 1, 1])),
               "metallic": pbr.get("metallicFactor", 1.0), "roughness": pbr.get("roughnessFactor", 1.0),
               "normalTexture": "normalTexture" in m, "emissiveTexture": "emissiveTexture" in m,
               "emissiveFactor": rnd(m.get("emissiveFactor", [0, 0, 0])), "extensions": list(m.get("extensions", {}).keys())}
        if row["baseColorTexture"]:
            n_tex_mat += 1
        if row["normalTexture"]:
            n_normal += 1
        if row["emissiveTexture"] or any(x > 0 for x in row["emissiveFactor"]):
            n_emissive += 1
            es = m.get("extensions", {}).get("KHR_materials_emissive_strength", {})
            row["emissive_strength"] = es.get("emissiveStrength", 1.0)
        mat_rows.append(row)

    img_rows = []
    for im in images:
        bv = bvs[im["bufferView"]] if "bufferView" in im else None
        img_rows.append({"name": im.get("name", ""), "mimeType": im.get("mimeType"), "bytes": bv["byteLength"] if bv else None, "embedded": "bufferView" in im})
    embedded = all(r["embedded"] for r in img_rows) and len(img_rows) > 0
    chk("all_images_embedded_in_glb", embedded, "%d embedded images, total %.2f MB (JPEG/PNG); %d textures, %d materials" % (len(img_rows), sum(r["bytes"] or 0 for r in img_rows) / 1e6, len(texs), len(mats)))
    need_tex = ["WH_Teak", "WH_Walnut", "WH_Mahogany", "WH_FloorWood", "WH_Brass", "WH_BrassAged", "WH_DialCompass", "WH_DialTelegraph", "WH_Chart", "WH_LanternSilk"]
    byname = {m["name"]: m for m in mats}
    missing = [n for n in need_tex if n not in byname or not (("baseColorTexture" in byname[n].get("pbrMetallicRoughness", {})))]
    chk("pbr_textures_present_on_key_materials", not missing, "textured materials=%d, normal-mapped=%d, emissive=%d; missing=%s" % (n_tex_mat, n_normal, n_emissive, missing))
    em_ok = True; em_details = []
    for nm in ("WH_LanternSilk", "WH_LampGlow", "WH_DialCompass", "WH_DialTelegraph", "WH_DialClock", "WH_DialGauge", "WH_LanternSilkBow"):
        m = byname.get(nm)
        if not m:
            em_ok = False; em_details.append(nm + ":MISSING"); continue
        has = ("emissiveTexture" in m) or any(x > 0 for x in m.get("emissiveFactor", [0, 0, 0]))
        em_ok = em_ok and has
        es = m.get("extensions", {}).get("KHR_materials_emissive_strength", {}).get("emissiveStrength", 1.0)
        em_details.append("%s:%.2f" % (nm, es))
    chk("emissive_maps_and_strength_exported", em_ok, "emissive strengths: " + ", ".join(em_details))
    glass = byname.get("WH_Glass", {})
    chk("glass_is_alpha_blended", glass.get("alphaMode") == "BLEND", "WH_Glass alphaMode=%s baseColorFactor=%s" % (glass.get("alphaMode", "OPAQUE"), rnd(glass.get("pbrMetallicRoughness", {}).get("baseColorFactor", [1, 1, 1, 1]))))
    # no cameras / lights / animations exported
    chk("no_cameras_lights_animations", "cameras" not in js and "animations" not in js and len(js.get("extensions", {}).get("KHR_lights_punctual", {}).get("lights", [])) == 0, "cameras=%s animations=%s lights=%s" % ("cameras" in js, "animations" in js, "KHR_lights_punctual" in ext_used))
    # count module nodes by prefix
    names = [n.get("name", "") for n in nodes]
    chk("unique_node_names", len(names) == len(set(names)), "%d nodes (%d mesh modules + root empty)" % (len(names), sum(1 for n in nodes if "mesh" in n)))

    report = {
        "glb": os.path.relpath(GLB, ROOT), "glb_bytes": size, "glb_mb": round(size / 1e6, 2),
        "generator": js.get("asset", {}).get("generator"), "extensionsUsed": ext_used, "extensionsRequired": ext_req,
        "scene_roots": scene_roots, "node_count": len(nodes), "mesh_node_count": sum(1 for n in nodes if "mesh" in n),
        "mesh_count": len(meshes), "material_count": len(mats), "texture_count": len(texs), "image_count": len(images),
        "triangles": total_tris, "vertices_sum_over_primitives": total_verts,
        "world_bbox_gltf": {"min": rnd(wlo), "max": rnd(whi)},
        "Helm": helm_info, "checks": checks,
        "modules": sorted(module_rows, key=lambda r: (-r["tris"], r["name"])),
        "materials": mat_rows, "images": sorted(img_rows, key=lambda r: -(r["bytes"] or 0)),
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=1)

    print("GLB: %s  %.2f MB  nodes=%d (mesh modules=%d)  triangles=%d  materials=%d  images=%d  textures=%d" % (
        report["glb"], report["glb_mb"], len(nodes), report["mesh_node_count"], total_tris, len(mats), len(images), len(texs)))
    print("extensionsUsed:", ext_used)
    print("world bbox (glTF):", report["world_bbox_gltf"])
    if helm_info:
        print("HELM:", json.dumps({k: helm_info[k] for k in ("parent", "translation", "rotation_xyzw", "rest_euler_xyz_deg", "local_bbox", "world_bbox", "local_axis_Z_in_world", "outer_handle_radius_m", "triangles")}, ensure_ascii=False))
    npass = 0
    for c in checks:
        if c["pass"]:
            npass += 1
        print("  [%s] %s — %s" % ("PASS" if c["pass"] else "FAIL", c["name"], c["detail"]))
    print("CHECKS: %d/%d passed" % (npass, len(checks)))
    print("report ->", OUT_JSON)
    if npass != len(checks):
        sys.exit(2)


if __name__ == "__main__":
    main()
