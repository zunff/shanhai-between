#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
verify_glb.py — parse the exported tractor.glb & trailer.glb, validate the integration contract,
dump dimensions / tris / materials / textures and build the modular kit index.

Run with any Python 3 (no third-party deps required; numpy optional):
    python tools/blender/truck-exterior/verify_glb.py
Outputs:
    tools/blender/truck-exterior/glb_report.json
    tools/blender/truck-exterior/kit_index.json
    public/models/truck/exterior/kit_index.json
"""
import os
import sys
import json
import struct
import math

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
MODEL_DIR = os.path.join(ROOT, "public", "models", "truck")
EXTERIOR_DIR = os.path.join(MODEL_DIR, "exterior")

# ----------------------------------------------------------------------------
# expected wheel nodes: glTF translation (x, y, z), radius, dual, axis notes
# ----------------------------------------------------------------------------
EXPECTED_WHEELS = {
    "tractor": {
        "WHEEL_steer_L": ((1.09, 0.52, 1.80), 0.52, False),
        "WHEEL_steer_R": ((-1.09, 0.52, 1.80), 0.52, False),
        "WHEEL_drive_L1": ((1.07, 0.52, -1.00), 0.52, True),
        "WHEEL_drive_R1": ((-1.07, 0.52, -1.00), 0.52, True),
        "WHEEL_drive_L2": ((1.07, 0.52, -2.10), 0.52, True),
        "WHEEL_drive_R2": ((-1.07, 0.52, -2.10), 0.52, True),
    },
    "trailer": {
        "WHEEL_trailer_L1": ((1.08, -0.86, -8.95), 0.50, True),
        "WHEEL_trailer_R1": ((-1.08, -0.86, -8.95), 0.50, True),
        "WHEEL_trailer_L2": ((1.08, -0.86, -10.05), 0.50, True),
        "WHEEL_trailer_R2": ((-1.08, -0.86, -10.05), 0.50, True),
        "WHEEL_trailer_L3": ((1.08, -0.86, -11.15), 0.50, True),
        "WHEEL_trailer_R3": ((-1.08, -0.86, -11.15), 0.50, True),
    },
}

# ----------------------------------------------------------------------------
# modular kit metadata (UE5 assembly guide) — node -> (kit_group, category, reusable, notes)
# ----------------------------------------------------------------------------
KIT = {
    "tractor": {
        "tractor_cab": ("Cab_Shell", "body", False, "Cab-over high-roof shell (single loft, includes integrated roof fairing, windscreen + A-pillar glass; doors are part of the shell)"),
        "tractor_cab_trim": ("Cab_Trim", "trim", True, "Side window glass/gaskets, door seams, handles, grab bars, arch lips, wipers/cowl, rear cab wall hatch/louvres/rear window"),
        "tractor_cab_decals": ("Cab_Decal", "decal", True, "Left/right door livery decal planes (alpha MASK, M_CabDecal)"),
        "tractor_front_grille": ("Grille_Assembly", "front", True, "Diamond grille mesh + 5 chrome slats + chrome frame + SHANHAI badge"),
        "tractor_front_bumper": ("Front_Bumper", "front", True, "Deep-blue bumper, black valance, aluminium skid lip, chrome strip, tow hooks"),
        "tractor_headlights": ("Headlamp_Assembly", "light", True, "2 LED headlamp clusters (housing, chrome projector bowls, DRL, amber indicators, lens) + 2 fog lamps"),
        "tractor_plates": ("Plates", "decal", True, "Front + rear licence plates 鲁B·8K521 with chrome bolts"),
        "tractor_mirrors": ("Mirror_Assembly", "mirror", True, "Main mirror + wide-angle mirror + front under-view mirror, arms & mounts (L/R pair)"),
        "tractor_roof_equipment": ("Roof_Kit", "roof", True, "Sun visor + amber clearance lamps, roof markers, twin air horns, beacon, antenna, roof stripes, rear roof side fins"),
        "tractor_steps": ("Cab_Steps", "body", True, "2-step aluminium treads + hangers (L/R)"),
        "tractor_chassis": ("Chassis", "chassis", True, "Frame rails, cross members, under-cab engine mass, gearbox, rear light-bar housing, rear underrun bar"),
        "tractor_fifth_wheel": ("Fifth_Wheel", "chassis", True, "Slotted cast fifth wheel, polished steel top plate, rear ramps, pivot boss, cross tube — origin at kingpin (0,1.35,-1.05)"),
        "tractor_fuel_tank_L": ("Fuel_Tank_L", "chassis", True, "Brushed aluminium fuel tank (approx. 480 L), 2 straps + tensioners, filler, DIESEL decal — left side"),
        "tractor_side_gear_R": ("Side_Gear_R", "chassis", True, "Battery box + chrome latches, AdBlue/urea tank (blue cap), 2 air tanks on rear cross-member — right side"),
        "tractor_exhaust_stack_R": ("Exhaust_Stack_R", "exhaust", True, "Chrome exhaust stack, angled tip, perforated heat shield, clamps, under-floor pipe — right side"),
        "tractor_air_intake_L": ("Air_Intake_L", "intake", True, "Chrome air-intake stack, mushroom cap, clamps, under-floor pipe — left side"),
        "tractor_fenders": ("Drive_Fenders", "fender", True, "Tandem drive-axle fender arcs, support brackets, mudflaps (M_Mudflap), reflective strips"),
        "tractor_rear_lights": ("Rear_Lights", "light", True, "LED tail clusters (red/amber/white), round reflectors, reverse lamps"),
    },
    "trailer": {
        "trailer_body": ("Box_Shell", "body", False, "13.2 m insulated box shell (rounded loft), roof bows, aluminium top/bottom rails, corner posts/castings, side markers, reflective tape"),
        "trailer_livery_L": ("Livery_Side_L", "decal", True, "Left side livery skin — 4096x880 M_LiverySide on a quad (x=+1.2638)"),
        "trailer_livery_R": ("Livery_Side_R", "decal", True, "Right side livery skin — same texture, non-mirrored via flipped U (x=-1.2638)"),
        "trailer_reefer_unit": ("Reefer_Unit", "reefer", True, "COLD KING CR-450 reefer housing, 1024² fascia, side louvres, side brand decals, rain hood, brackets"),
        "trailer_undercarriage": ("Undercarriage", "chassis", True, "Floor sheet, 2 I-beam runners, cross members, kingpin + bolster plate (origin at kingpin)"),
        "trailer_landing_gear": ("Landing_Gear", "chassis", True, "2 landing legs with sand shoes, braces, cross shaft, crank handle"),
        "trailer_side_guards": ("Side_Guards", "chassis", True, "Aluminium underrun guard rails (2 heights) + posts + brackets + amber end markers"),
        "trailer_toolbox": ("Toolbox", "chassis", True, "Brushed aluminium toolbox with lid, latches, handle, brackets"),
        "trailer_reefer_tank": ("Reefer_Fuel_Tank", "chassis", True, "Small brushed aluminium fuel tank for reefer unit, straps, filler"),
        "trailer_spare_wheel": ("Spare_Wheel", "spare", True, "Horizontal spare wheel in cradle (uses the single-wheel kit at R=0.50)"),
        "trailer_fenders": ("Trailer_Fenders", "fender", True, "3-axle fender arcs, hangers, mudflaps (M_Mudflap), amber markers"),
        "trailer_rear_frame": ("Rear_Frame", "body", True, "Aluminium rear frame, corner castings, rubber perimeter seal, centre seam"),
        "trailer_rear_door_L": ("Rear_Door_L", "door", True, "Left rear door assembly: leaf, ribs, 3 hinges, 2 lock rods + keepers + handle, amber reflector (hinge axis x=+1.185)"),
        "trailer_rear_door_R": ("Rear_Door_R", "door", True, "Right rear door assembly: leaf, ribs, 3 hinges, 2 lock rods + keepers + handle, amber reflector (hinge axis x=-1.185)"),
        "trailer_rear_brand": ("Rear_Brand_Decal", "decal", True, "Rear brand decal plate on the upper doors (M_RearBrand)"),
        "trailer_rear_underrun": ("Rear_Underrun", "chassis", True, "Aluminium rear underrun bar + red/white reflective tape + 4 brackets + corner reflectors"),
        "trailer_rear_lights": ("Trailer_Rear_Lights", "light", True, "LED tail clusters, licence plate 鲁B·8K5挂 + plate lamps"),
    },
}

WHEEL_KIT = ("Wheel_Kit", "wheel", True, "Shared wheel mesh; origin at wheel centre, spin axis = local X; 38-lug tread + lathe carcass + textured rim + 10 lug nuts + hubcap + sidewall decal")


def read_glb(path):
    with open(path, "rb") as f:
        data = f.read()
    magic, version, length = struct.unpack("<III", data[:12])
    assert magic == 0x46546C67 and version == 2
    off = 12
    j = None
    binc = b""
    while off < length:
        clen, ctype = struct.unpack("<II", data[off:off + 8])
        chunk = data[off + 8:off + 8 + clen]
        if ctype == 0x4E4F534A:
            j = json.loads(chunk.decode("utf-8"))
        elif ctype == 0x004E4942:
            binc = chunk
        off += 8 + clen
    return j, binc, len(data)


def image_dims(b, mime):
    if b[:8] == b"\x89PNG\r\n\x1a\n":
        w, h = struct.unpack(">II", b[16:24])
        return w, h, "PNG"
    if b[:2] == b"\xff\xd8":
        i = 2
        while i < len(b) - 9:
            if b[i] != 0xFF:
                i += 1
                continue
            mk = b[i + 1]
            if mk in (0xC0, 0xC1, 0xC2):
                h, w = struct.unpack(">HH", b[i + 5:i + 9])
                return w, h, "JPEG"
            if mk in (0xD8, 0xD9) or 0xD0 <= mk <= 0xD7:
                i += 2
                continue
            seg = struct.unpack(">H", b[i + 2:i + 4])[0]
            i += 2 + seg
        return 0, 0, "JPEG?"
    return 0, 0, "?"


def trs_matrix(n):
    """Return 4x4 (row-major) matrix for a node's local TRS (glTF column-major semantics handled)."""
    import numpy as np
    t = n.get("translation", [0, 0, 0])
    q = n.get("rotation", [0, 0, 0, 1])
    s = n.get("scale", [1, 1, 1])
    x, y, z, w = q
    R = np.array([
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
    ], dtype=float)
    M = np.eye(4)
    M[:3, :3] = R * np.array(s)[None, :]
    M[:3, 3] = t
    return M, t, q, s


def analyze(name):
    path = os.path.join(MODEL_DIR, name + ".glb")
    j, binc, size = read_glb(path)
    nodes = j["nodes"]
    meshes = j["meshes"]
    acc = j["accessors"]
    bvs = j["bufferViews"]
    mat_defs = j.get("materials", [])
    tex_defs = j.get("textures", [])
    img_defs = j.get("images", [])
    samplers = j.get("samplers", [])

    # ---- images
    images = []
    for im in img_defs:
        bv = bvs[im["bufferView"]]
        b = binc[bv.get("byteOffset", 0):bv.get("byteOffset", 0) + bv["byteLength"]]
        w, h, fmt = image_dims(b, im.get("mimeType", ""))
        images.append(dict(name=im.get("name", ""), mime=im.get("mimeType", ""), format=fmt, width=w, height=h,
                           bytes=bv["byteLength"], embedded=("uri" not in im)))
    texture_info = []
    for t in tex_defs:
        src = t.get("source")
        texture_info.append(dict(source=src, name=images[src]["name"] if src is not None and src < len(images) else "?",
                                  sampler=t.get("sampler")))
    materials = []
    for m in mat_defs:
        pbr = m.get("pbrMetallicRoughness", {})
        bt = pbr.get("baseColorTexture", {}).get("index")
        materials.append(dict(
            name=m.get("name"), alphaMode=m.get("alphaMode", "OPAQUE"), alphaCutoff=m.get("alphaCutoff"),
            doubleSided=m.get("doubleSided", False),
            baseColorFactor=pbr.get("baseColorFactor"), metallic=pbr.get("metallicFactor", 1.0),
            roughness=pbr.get("roughnessFactor", 1.0), baseColorTexture=texture_info[bt]["name"] if bt is not None else None,
            extensions=list(m.get("extensions", {}).keys()),
            emissiveFactor=m.get("emissiveFactor"),
        ))

    # ---- node tree & per-node stats
    import numpy as np
    parent = {}
    for i, n in enumerate(nodes):
        for c in n.get("children", []):
            parent[c] = i
    roots = j["scenes"][0]["nodes"]
    world = {}

    def walk(i, M):
        wm = M @ trs_matrix(nodes[i])[0]
        world[i] = wm
        for c in nodes[i].get("children", []):
            walk(c, wm)

    for r in roots:
        walk(r, np.eye(4))

    # per-mesh stats
    mesh_stats = []
    for mi, mesh in enumerate(meshes):
        tris = 0
        verts = 0
        lo = np.array([1e9] * 3)
        hi = np.array([-1e9] * 3)
        mats_used = []
        for p in mesh["primitives"]:
            pa = acc[p["attributes"]["POSITION"]]
            mn = np.array(pa["min"])
            mx = np.array(pa["max"])
            lo = np.minimum(lo, mn)
            hi = np.maximum(hi, mx)
            verts += pa["count"]
            if "indices" in p:
                tris += acc[p["indices"]]["count"] // 3
            else:
                tris += pa["count"] // 3
            if "material" in p:
                mname = mat_defs[p["material"]]["name"] if p["material"] < len(mat_defs) else "?"
                if mname not in mats_used:
                    mats_used.append(mname)
        mesh_stats.append(dict(name=mesh.get("name", ""), tris=tris, verts=verts, bounds_min=lo.tolist(), bounds_max=hi.tolist(),
                               materials=mats_used, primitives=len(mesh["primitives"])))

    def mat_assign(mi):
        ms = mesh_stats[mi]
        return ms

    all_mesh_nodes = []
    node_info = []
    # world bounds of whole asset & per node
    g_lo = np.array([1e9] * 3)
    g_hi = np.array([-1e9] * 3)
    total_tris_instanced = 0
    for i, n in enumerate(nodes):
        wm = world[i]
        info = dict(name=n.get("name", ""), index=i, mesh=n.get("mesh"), children=[nodes[c].get("name", "") for c in n.get("children", [])],
                    translation=n.get("translation"), rotation=n.get("rotation"), scale=n.get("scale"))
        if "mesh" in n:
            ms = mesh_stats[n["mesh"]]
            info["tris"] = ms["tris"]
            info["verts"] = ms["verts"]
            info["materials"] = ms["materials"]
            mn = np.array(ms["bounds_min"])
            mx = np.array(ms["bounds_max"])
            corners = np.array([[x, y, z, 1.0] for x in (mn[0], mx[0]) for y in (mn[1], mx[1]) for z in (mn[2], mx[2])])
            wc = (wm @ corners.T).T[:, :3]
            wlo = wc.min(axis=0)
            whi = wc.max(axis=0)
            info["world_min"] = [round(float(v), 4) for v in wlo]
            info["world_max"] = [round(float(v), 4) for v in whi]
            info["local_min"] = [round(float(v), 4) for v in mn]
            info["local_max"] = [round(float(v), 4) for v in mx]
            g_lo = np.minimum(g_lo, wlo)
            g_hi = np.maximum(g_hi, whi)
            total_tris_instanced += ms["tris"]
            all_mesh_nodes.append(info)
        node_info.append(info)

    # root checks
    root_i = roots[0]
    root = nodes[root_i]
    checks = []
    def chk(ok, msg):
        checks.append(dict(ok=bool(ok), msg=msg))

    chk(len(roots) == 1 and root.get("name") == name, "single scene root node named '%s' (got %s)" % (name, [nodes[r].get("name") for r in roots]))
    chk(not root.get("rotation") and not root.get("scale") and not root.get("translation"), "root '%s' has identity transform (origin at contract point)" % name)

    direct = [nodes[c].get("name", "") for c in root.get("children", [])]
    wheels = EXPECTED_WHEELS[name]
    wheel_rows = []
    for wn, (exp, rad, dual) in wheels.items():
        chk(wn in direct, "wheel node %s is a direct child of root" % wn)
        idx = next((k for k, n in enumerate(nodes) if n.get("name") == wn), None)
        if idx is None:
            continue
        n = nodes[idx]
        t = n.get("translation", [0, 0, 0])
        err = max(abs(t[k] - exp[k]) for k in range(3))
        chk(err < 0.005, "%s origin at glTF (%.2f, %.2f, %.2f) (err %.4f m)" % (wn, t[0], t[1], t[2], err))
        chk(not n.get("rotation") and not n.get("scale"), "%s has no rotation/scale (identity local axes, spin = X)" % wn)
        ms = mesh_stats[n["mesh"]]
        mn = np.array(ms["bounds_min"]); mx = np.array(ms["bounds_max"])
        cy = (mn[1] + mx[1]) / 2; cz = (mn[2] + mx[2]) / 2
        chk(abs(cy) < 0.004 and abs(cz) < 0.004, "%s mesh centred on its origin in Y/Z (cy=%.4f, cz=%.4f)" % (wn, cy, cz))
        chk(abs(mn[1] + rad) < 0.008, "%s tyre bottom local y=%.3f ≈ -R (R=%.2f)" % (wn, mn[1], rad))
        wheel_rows.append(dict(name=wn, origin_gltf=[round(v, 3) for v in t], radius=rad, dual=dual,
                               mesh=n["mesh"], mesh_name=meshes[n["mesh"]].get("name"),
                               local_min=[round(float(v), 4) for v in mn], local_max=[round(float(v), 4) for v in mx],
                               width=round(float(mx[0] - mn[0]), 3), outer_x=round(float(mx[0] if t[0] > 0 else -mn[0]), 3),
                               tris=ms["tris"]))

    # shared meshes for wheels?
    wheel_mesh_ids = [n.get("mesh") for n in nodes if n.get("name", "").startswith("WHEEL_")]
    exp_unique = 4 if name == "tractor" else 2
    chk(len(set(wheel_mesh_ids)) == exp_unique and len(wheel_mesh_ids) > exp_unique,
        "%s wheels reuse shared meshes (%d nodes -> %d meshes; expected %d)" % (name, len(wheel_mesh_ids), len(set(wheel_mesh_ids)), exp_unique))

    # grounding
    if name == "tractor":
        chk(abs(g_lo[1]) < 0.006, "tractor lowest point y=%.4f (tyres touch ground y=0)" % g_lo[1])
    else:
        chk(abs(g_lo[1] + 1.36) < 0.006, "trailer local ground y=%.3f = -1.36 (hitch height 1.36)" % g_lo[1])
        for wr in wheel_rows:
            chk(abs(wr["origin_gltf"][1] - 0.50 + 1.36) < 0.006, "%s world bottom y=%.3f (y=-0.86 centre + 0.50)" % (wr["name"], wr["origin_gltf"][1] - 0.50))
    # no cameras/lights/animations/skins
    chk(not j.get("cameras"), "no cameras exported")
    chk("KHR_lights_punctual" not in j.get("extensionsUsed", []), "no lights exported")
    chk(not j.get("animations"), "no animations exported")
    chk(not j.get("skins"), "no skins exported")
    # embedded images
    chk(all(im["embedded"] for im in images), "all %d textures embedded (no external URI)" % len(images))
    chk(len(j.get("scenes", [])) == 1, "single glTF scene")

    # forward axis sanity: front-most geometry should be +Z
    if name == "tractor":
        chk(g_hi[2] > 3.0, "tractor front extends toward +Z (max z=%.3f)" % g_hi[2])
        chk(abs((g_lo[0] + g_hi[0]) / 2) < 0.08, "tractor X centred (min %.3f, max %.3f)" % (g_lo[0], g_hi[0]))
    else:
        chk(g_lo[2] < -12.0 and g_hi[2] > 1.2, "trailer spans rear z=%.3f .. front z=%.3f (kingpin at 0)" % (g_lo[2], g_hi[2]))

    # kit index
    kit = []
    for info in all_mesh_nodes:
        nm = info["name"]
        if nm.startswith("WHEEL_"):
            g, cat, reuse, note = WHEEL_KIT
        else:
            g, cat, reuse, note = KIT.get(name, {}).get(nm, ("Misc", "misc", False, ""))
        kit.append(dict(node=nm, glb=name + ".glb", kit_group=g, category=cat, reusable=reuse, notes=note,
                        pivot_gltf=[round(float(v), 3) for v in world[info["index"]][:3, 3]],
                        origin="wheel centre" if nm.startswith("WHEEL_") else ("kingpin" if name == "trailer" else "ground under vehicle centre"),
                        tris=info["tris"], materials=info["materials"],
                        bbox_min=[round(v, 3) for v in info["world_min"]], bbox_max=[round(v, 3) for v in info["world_max"]],
                        size=[round(info["world_max"][k] - info["world_min"][k], 3) for k in range(3)]))

    # material -> nodes
    mat_usage = {}
    for info in all_mesh_nodes:
        for m in info.get("materials", []):
            mat_usage.setdefault(m, []).append(info["name"])

    report = dict(
        file=name + ".glb", bytes=size, mib=round(size / 1048576.0, 2),
        generator=j["asset"].get("generator", ""), gltf_version=j["asset"].get("version", ""),
        extensions_used=j.get("extensionsUsed", []),
        scene_roots=[nodes[r].get("name", "") for r in roots],
        root_children=direct,
        counts=dict(nodes=len(nodes), mesh_nodes=len(all_mesh_nodes), unique_meshes=len(meshes), materials=len(mat_defs),
                    textures=len(tex_defs), images=len(img_defs), triangles_instanced=total_tris_instanced,
                    triangles_unique=sum(m["tris"] for m in mesh_stats), vertices_unique=sum(m["verts"] for m in mesh_stats)),
        bounds_gltf=dict(min=[round(float(v), 4) for v in g_lo], max=[round(float(v), 4) for v in g_hi],
                         size=[round(float(g_hi[k] - g_lo[k]), 4) for k in range(3)]),
        checks=checks, all_checks_ok=all(c["ok"] for c in checks),
        wheels=wheel_rows, images=images, textures=texture_info, materials=materials,
        nodes=[dict(name=x["name"], tris=x.get("tris"), verts=x.get("verts"), materials=x.get("materials", []),
                    pivot_gltf=[round(float(v), 3) for v in world[x["index"]][:3, 3]],
                    bbox_min=[round(v, 3) for v in x["world_min"]] if "world_min" in x else None,
                    bbox_max=[round(v, 3) for v in x["world_max"]] if "world_max" in x else None,
                    local_min=x.get("local_min"), local_max=x.get("local_max")) for x in all_mesh_nodes],
        mesh_stats=mesh_stats, material_usage=mat_usage, kit=kit,
    )
    return report


def main():
    out = {}
    ok_all = True
    for name in ("tractor", "trailer"):
        rep = analyze(name)
        out[name] = rep
        print("=" * 78)
        print("%s.glb  %.2f MiB | nodes %d | mesh nodes %d | unique meshes %d | tris(instanced) %d | materials %d | images %d" % (
            name, rep["mib"], rep["counts"]["nodes"], rep["counts"]["mesh_nodes"], rep["counts"]["unique_meshes"],
            rep["counts"]["triangles_instanced"], rep["counts"]["materials"], rep["counts"]["images"]))
        print(" bounds glTF min %s  max %s  size %s" % (rep["bounds_gltf"]["min"], rep["bounds_gltf"]["max"], rep["bounds_gltf"]["size"]))
        print(" root:", rep["scene_roots"], "| children:", len(rep["root_children"]))
        print(" extensions:", rep["extensions_used"])
        print(" wheels:")
        for w in rep["wheels"]:
            print("   %-20s origin %-24s local y[%.3f,%.3f] x[%.3f,%.3f] width %.3f tris %d mesh %s" % (
                w["name"], w["origin_gltf"], w["local_min"][1], w["local_max"][1], w["local_min"][0], w["local_max"][0],
                w["width"], w["tris"], w["mesh_name"]))
        print(" images:")
        for im in rep["images"]:
            print("   %-28s %-5s %4dx%-4d %7.1f KB %s" % (im["name"], im["format"], im["width"], im["height"], im["bytes"] / 1024.0, im["mime"]))
        bad = [c for c in rep["checks"] if not c["ok"]]
        print(" checks: %d passed, %d failed" % (len(rep["checks"]) - len(bad), len(bad)))
        for c in bad:
            print("   FAIL:", c["msg"])
        ok_all = ok_all and (not bad)
    with open(os.path.join(HERE, "glb_report.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    kit_out = dict(project="山海之间 — SHANHAI LOGISTICS heavy truck exterior kit", units="metres",
                   axes="glTF Y-up, +Z front, +X truck-left; Blender Z-up, -Y front, +X truck-left",
                   coupling="glTF trailer root at (0, 1.36, -1.05) relative to tractor root (Blender: (0, 1.05, 1.36))",
                   wheel_contract="Each WHEEL_* node is a direct child of its root, origin = wheel centre, no rotation/scale; spin & steer around local X.",
                   parts=out["tractor"]["kit"] + out["trailer"]["kit"])
    with open(os.path.join(HERE, "kit_index.json"), "w", encoding="utf-8") as f:
        json.dump(kit_out, f, ensure_ascii=False, indent=1)
    os.makedirs(EXTERIOR_DIR, exist_ok=True)
    with open(os.path.join(EXTERIOR_DIR, "kit_index.json"), "w", encoding="utf-8") as f:
        json.dump(kit_out, f, ensure_ascii=False, indent=1)
    print("=" * 78)
    print("ALL CHECKS PASSED" if ok_all else "SOME CHECKS FAILED — see above")


if __name__ == "__main__":
    main()
