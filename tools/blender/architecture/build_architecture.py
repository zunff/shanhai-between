#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_architecture.py - Blender 4.5 headless builder for the Jiangnan architecture PCG kit & examples.

    blender --background --factory-startup --python tools/blender/architecture/build_architecture.py -- [options]

Options:
  --only kit,examples,previews   what to build (default: all)
  --views all,kit_overview,street_from_canal,roof_detail,houses_lineup
  --tex-res 512|1024             texture resolution for kit GLBs (default 512 for kit-only, 1024 otherwise)
  --samples N                    Cycles samples for previews (default 56)
  --res WxH                      preview resolution (default 1600x900)
  --fast                         quick look-dev (900x506, 20 spp)
  --no-render                    build + export only
  --no-export                    previews only (still builds preview geometry)
  --out-tag TAG                  suffix for preview renders (look-dev iterations)

Outputs: public/models/architecture/kit/ARCH_*.glb, examples/*.glb, previews/*.png,
         tools/blender/architecture/build_stats.json
"""
import json
import os
import sys
import time

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from arch_core import MB  # noqa: E402
ROOT_DIR = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
ARCH_DIR = os.path.join(ROOT_DIR, "public", "models", "architecture")
KIT_DIR = os.path.join(ARCH_DIR, "kit")
EX_DIR = os.path.join(ARCH_DIR, "examples")
PREV_DIR = os.path.join(ARCH_DIR, "previews")
TEX_ROOT = os.path.join(HERE, "textures")
STATS_PATH = os.path.join(HERE, "build_stats.json")

T_START = time.time()


def _args():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1:]
    else:
        argv = []
    opt = dict(only="all", views="all", tex_res=None, samples=56, res="1600x900", fast=False,
               no_render=False, no_export=False, out_tag="")
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--only" and i + 1 < len(argv):
            opt["only"] = argv[i + 1]; i += 2
        elif a == "--views" and i + 1 < len(argv):
            opt["views"] = argv[i + 1]; i += 2
        elif a == "--tex-res" and i + 1 < len(argv):
            opt["tex_res"] = argv[i + 1]; i += 2
        elif a == "--samples" and i + 1 < len(argv):
            opt["samples"] = int(argv[i + 1]); i += 2
        elif a == "--res" and i + 1 < len(argv):
            opt["res"] = argv[i + 1]; i += 2
        elif a == "--out-tag" and i + 1 < len(argv):
            opt["out_tag"] = argv[i + 1]; i += 2
        elif a == "--fast":
            opt["fast"] = True; i += 1
        elif a == "--no-render":
            opt["no_render"] = True; i += 1
        elif a == "--no-export":
            opt["no_export"] = True; i += 1
        else:
            i += 1
    return opt


OPT = _args()
ONLY = set(x.strip() for x in OPT["only"].split(",") if x.strip())
if "all" in ONLY:
    ONLY = {"kit", "examples", "previews"}
if OPT["fast"]:
    OPT["samples"] = min(OPT["samples"], 20)
    OPT["res"] = "900x506"
if OPT["tex_res"] is None:
    OPT["tex_res"] = "512" if ONLY == {"kit"} else "glb"
OPT["tex_res"] = str(OPT["tex_res"])
KIT_TEX_RES = "512" if OPT["tex_res"] in ("glb", "512") else OPT["tex_res"]
PREVIEW_TEX_RES = "1024"


# =============================================================================
#  materials
# =============================================================================
MAT_SPECS = {
    # ---- textured architectural surfaces
    "M_Plaster": dict(base="plaster_base.jpg", normal="plaster_normal.jpg", ns=0.80, rough=0.90, metal=0.0),
    "M_Wood": dict(base="wood_base.jpg", normal="wood_normal.jpg", ns=0.70, rough=0.56, metal=0.0, coat=0.10),
    "M_Plank": dict(base="plank_base.jpg", normal="plank_normal.jpg", ns=0.80, rough=0.62, metal=0.0),
    "M_Stone": dict(base="stone_base.jpg", normal="stone_normal.jpg", ns=0.85, rough=0.86, metal=0.0),
    "M_StoneWet": dict(base="stone_wet_base.jpg", normal="stone_normal.jpg", ns=0.85, rough=0.46, metal=0.0, coat=0.18),
    "M_RoofTile": dict(base="roof_base.jpg", normal="roof_normal.jpg", ns=0.75, rough=0.46, metal=0.0, coat=0.16),
    "M_TileEnd": dict(base="wadang_base.jpg", rough=0.48, metal=0.0, coat=0.18),
    "M_Bamboo": dict(base="bamboo_base.jpg", rough=0.58, metal=0.0),
    # ---- emissives / paper
    "M_Lantern": dict(base="lantern_base.jpg", emis="lantern_base.jpg", emis_strength=2.6, rough=0.55, metal=0.0),
    "M_WindowGlow": dict(base="window_glow.jpg", emis="window_glow.jpg", emis_strength=2.2, rough=0.70, metal=0.0),
    "M_WindowPaper": dict(base="window_paper.jpg", rough=0.82, metal=0.0),
    # ---- flat / metal / small props
    "M_WoodFlat": dict(color=(0.135, 0.060, 0.032), rough=0.56, metal=0.0, coat=0.08),
    "M_RoofDark": dict(color=(0.060, 0.075, 0.085), rough=0.50, metal=0.0),
    "M_StoneSculpt": dict(color=(0.50, 0.52, 0.50), rough=0.86, metal=0.0),
    "M_Brass": dict(color=(0.68, 0.48, 0.19), rough=0.28, metal=0.92),
    "M_Iron": dict(color=(0.045, 0.047, 0.05), rough=0.52, metal=0.70),
    "M_FabricRed": dict(color=(0.36, 0.045, 0.030), rough=0.85, metal=0.0),
    "M_FabricCream": dict(color=(0.73, 0.66, 0.52), rough=0.88, metal=0.0),
    "M_FabricBlue": dict(color=(0.075, 0.15, 0.24), rough=0.88, metal=0.0),
    "M_Rope": dict(color=(0.56, 0.45, 0.29), rough=0.92, metal=0.0),
    "M_Clay": dict(color=(0.46, 0.25, 0.14), rough=0.72, metal=0.0),
    "M_Vat": dict(color=(0.075, 0.052, 0.036), rough=0.24, metal=0.0, coat=0.35),
    "M_Leaf": dict(color=(0.075, 0.17, 0.05), rough=0.62, metal=0.0),
    "M_Lotus": dict(color=(0.72, 0.33, 0.37), rough=0.60, metal=0.0),
    "M_Water": dict(color=(0.020, 0.055, 0.050), rough=0.07, metal=0.0),
    "M_Soil": dict(color=(0.085, 0.060, 0.040), rough=0.95, metal=0.0),
    "M_BlackCanopy": dict(color=(0.028, 0.028, 0.032), rough=0.62, metal=0.0),
}
for _key, _fn in (("Tea", "plaque_tea.jpg"), ("Wine", "plaque_wine.jpg"), ("Zhenhe", "plaque_zhenhe.jpg"),
                  ("Dock", "plaque_dock.jpg"), ("Tongji", "plaque_tongji.jpg")):
    MAT_SPECS["M_Plaque_" + _key] = dict(base=_fn, rough=0.34, metal=0.0, coat=0.25)
MAT_SPECS["M_Flag_Wine"] = dict(base="flag_wine.jpg", rough=0.84, metal=0.0)
MAT_SPECS["M_Flag_Tea"] = dict(base="flag_tea.jpg", rough=0.84, metal=0.0)

MATERIAL_GROUPS = [
    ("Masonry", ["M_Plaster", "M_Stone", "M_StoneWet"]),
    ("Roof", ["M_RoofTile", "M_RoofDark", "M_TileEnd"]),
    ("Timber", ["M_Wood", "M_WoodFlat", "M_Plank"]),
    ("Joinery", ["M_WindowPaper", "M_WindowGlow", "M_Lantern", "M_Brass", "M_Iron", "M_Rope", "M_FabricRed",
                 "M_FabricCream", "M_FabricBlue", "M_Plaque_Tea", "M_Plaque_Wine", "M_Plaque_Zhenhe",
                 "M_Plaque_Dock", "M_Plaque_Tongji", "M_Flag_Wine", "M_Flag_Tea"]),
    ("Props", ["M_StoneSculpt", "M_Bamboo", "M_Clay", "M_Vat", "M_Leaf", "M_Lotus", "M_Water", "M_Soil", "M_BlackCanopy"]),
]
MAT_TO_GROUP = {m: g for g, ms in MATERIAL_GROUPS for m in ms}
GROUP_ORDER = [g for g, _ in MATERIAL_GROUPS]


def build_materials(tex_res):
    tdir = os.path.join(TEX_ROOT, str(tex_res))
    mats = {}

    def get_img(fn, cs):
        path = os.path.join(tdir, fn)
        img = bpy.data.images.load(path, check_existing=True)
        img.colorspace_settings.name = cs
        return img

    for name, spec in MAT_SPECS.items():
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nt = mat.node_tree
        nodes, links = nt.nodes, nt.links
        bsdf = nodes.get("Principled BSDF")
        out = nodes.get("Material Output")
        bsdf.location = (0, 0); out.location = (380, 0)

        def set_in(key, val):
            if key in bsdf.inputs:
                bsdf.inputs[key].default_value = val

        col = spec.get("color", (1.0, 1.0, 1.0))
        set_in("Base Color", (*col, 1.0))
        set_in("Metallic", spec.get("metal", 0.0))
        set_in("Roughness", spec.get("rough", 0.55))
        set_in("IOR", 1.5)
        if spec.get("coat", 0.0) > 0:
            set_in("Coat Weight", spec["coat"])
            set_in("Coat Roughness", 0.08)

        if spec.get("base"):
            ti = nodes.new("ShaderNodeTexImage")
            ti.image = get_img(spec["base"], "sRGB")
            ti.location = (-480, 260)
            links.new(ti.outputs["Color"], bsdf.inputs["Base Color"])
        if spec.get("normal"):
            ti = nodes.new("ShaderNodeTexImage")
            ti.image = get_img(spec["normal"], "Non-Color")
            ti.location = (-720, -120)
            nm = nodes.new("ShaderNodeNormalMap")
            nm.location = (-360, -120)
            nm.inputs["Strength"].default_value = spec.get("ns", 0.8)
            links.new(ti.outputs["Color"], nm.inputs["Color"])
            links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
        if spec.get("emis"):
            ti = nodes.new("ShaderNodeTexImage")
            ti.image = get_img(spec["emis"], "sRGB")
            ti.location = (-480, -420)
            links.new(ti.outputs["Color"], bsdf.inputs["Emission Color"])
            set_in("Emission Strength", spec.get("emis_strength", 1.0))
        mats[name] = mat
    return mats


# =============================================================================
#  realize / split / export
# =============================================================================
def split_mb(mb, groups=MATERIAL_GROUPS, order=None):
    """Split an assembled MB into compacted per-material-group MBs (Masonry / Roof / Timber / Joinery / Props)."""
    order = order or GROUP_ORDER
    out = {g: MB(g) for g in order}
    vmap = {g: {} for g in order}

    def gid(mat):
        return MAT_TO_GROUP.get(mat, "Props")

    for fi, face in enumerate(mb.faces):
        g = gid(mb.mats[fi])
        dst = out[g]
        vm = vmap[g]
        ids = []
        for corner, vi in enumerate(face):
            if vi not in vm:
                vm[vi] = dst.vert(mb.verts[vi])
            ids.append(vm[vi])
        dst.face(ids, mb.mats[fi], mb.uvs[fi], mb.smooth[fi])
    return [(g, out[g]) for g in order if not out[g].empty()]


def realize(mb, mats, collection, name=None, parent=None):
    """Create a Blender mesh object from MB (glTF coords -> Blender Z-up: (x, -z, y)); winding + UV flipped."""
    verts_b = [(x, -z, y) for (x, y, z) in mb.verts]
    faces_b = [tuple(reversed(f)) for f in mb.faces]
    mesh = bpy.data.meshes.new(name or mb.name)
    mesh.from_pydata(verts_b, [], faces_b)
    # material slots in first-use order
    order, seen = [], {}
    for m in mb.mats:
        if m not in seen:
            seen[m] = len(order)
            order.append(m)
    for m in order:
        mesh.materials.append(mats[m])
    n_poly = len(mesh.polygons)
    if n_poly:
        mesh.polygons.foreach_set("material_index", [seen[m] for m in mb.mats])
        mesh.polygons.foreach_set("use_smooth", [1 if s else 0 for s in mb.smooth])
        uv_layer = mesh.uv_layers.new(name="UVMap")
        flat = []
        for uvs in mb.uvs:
            for (u, v) in reversed(uvs):
                flat.append(float(u)); flat.append(float(v))
        uv_layer.data.foreach_set("uv", flat)
    mesh.update()
    # Weld coincident vertices (MB stores per-face verts).  Cuts GLB geometry bytes ~45-55% while keeping every
    # UV loop / material / smooth flag intact (bmesh keeps per-loop data; normals are recomputed on export).
    try:
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0008)
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
    except Exception as exc:
        print("[weld] skipped:", exc)
    obj = bpy.data.objects.new(name or mb.name, mesh)
    collection.objects.link(obj)
    if parent is not None:
        obj.parent = parent
    return obj


def export_glb(root, objs, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    root.select_set(True)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = root
    bpy.ops.export_scene.gltf(
        filepath=path, export_format="GLB", use_selection=True, export_apply=False, export_yup=True,
        export_texcoords=True, export_normals=True, export_tangents=False, export_materials="EXPORT",
        export_image_format="AUTO", export_jpeg_quality=88, export_image_quality=88,
        export_animations=False, export_cameras=False, export_lights=False, export_extras=False,
        export_skins=False, export_morph=False, export_shared_accessors=False)
    return os.path.getsize(path)


def delete_objects(objs):
    for o in list(objs):
        try:
            data = o.data
            bpy.data.objects.remove(o, do_unlink=True)
            if data is not None and data.users == 0:
                if isinstance(data, bpy.types.Mesh):
                    bpy.data.meshes.remove(data)
        except Exception:
            pass


def _round(v, n=4):
    return [round(float(x), n) for x in v]


def mb_stats(mb, groups=None):
    lo, hi = mb.bounds()
    mats = sorted(set(mb.mats))
    return dict(verts=len(mb.verts), faces=len(mb.faces), tris=mb.tri_count(),
                bounds=dict(min=_round(lo), max=_round(hi)), dims=_round([hi[k] - lo[k] for k in range(3)]),
                materials=mats)


def load_stats():
    if os.path.exists(STATS_PATH):
        try:
            with open(STATS_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {}


def save_stats(st):
    st["generated_at_epoch"] = int(time.time())
    with open(STATS_PATH, "w", encoding="utf-8") as f:
        json.dump(st, f, ensure_ascii=False, indent=1)


# =============================================================================
#  build kit
# =============================================================================
def build_kit(mats, stats):
    import arch_kit
    os.makedirs(KIT_DIR, exist_ok=True)
    col = bpy.data.collections.new("KitBuild")
    bpy.context.scene.collection.children.link(col)
    entries = []
    for spec in arch_kit.KIT:
        key = spec["key"]
        mb = spec["fn"]()
        mb.name = "ARCH_" + key
        obj = realize(mb, mats, col, name="ARCH_" + key, parent=None)
        path = os.path.join(KIT_DIR, "ARCH_%s.glb" % key)
        size = export_glb(obj, [], path)
        st = mb_stats(mb)
        lo, hi = mb.bounds()
        entries.append(dict(key=key, name="ARCH_" + key, file="kit/ARCH_%s.glb" % key, bytes=size,
                            tris=st["tris"], verts=st["verts"], nodes=["ARCH_" + key],
                            bounds=st["bounds"], dims=st["dims"], materials=st["materials"],
                            category=spec["cat"], zh=spec["zh"], desc=spec["desc"],
                            pivot=spec["pivot"], note=spec["note"]))
        delete_objects([obj])
        print("[kit] %-28s %6d tris  %7.1f KB" % (key, st["tris"], size / 1024.0))
    stats["kit"] = entries
    stats["kit_tex_res"] = OPT["tex_res"]
    stats["kit_totals"] = dict(count=len(entries), tris=sum(e["tris"] for e in entries),
                               bytes=sum(e["bytes"] for e in entries))
    save_stats(stats)
    print("[kit] built %d parts, %.1f k tris, %.2f MB" % (
        len(entries), stats["kit_totals"]["tris"] / 1000.0, stats["kit_totals"]["bytes"] / 1e6))
    return entries


# =============================================================================
#  build examples
# =============================================================================
EXAMPLE_KEYS = ["House_A", "House_B", "House_C", "House_D", "TeaHouse", "Pagoda", "DockGate"]


def build_examples(mats, stats):
    import assemble_house
    os.makedirs(EX_DIR, exist_ok=True)
    col = bpy.data.collections.new("ExampleBuild")
    bpy.context.scene.collection.children.link(col)
    entries = []
    prev_ex = {e["key"]: e for e in stats.get("examples", [])}
    for key in EXAMPLE_KEYS:
        t0 = time.time()
        full_mb, meta = assemble_house.build_example(key)
        full_mb.name = key
        root = bpy.data.objects.new(key, None)
        root.empty_display_type = "ARROWS"
        root.empty_display_size = 0.5
        col.objects.link(root)
        parts = split_mb(full_mb)
        objs = []
        node_info = []
        for gname, gmb in parts:
            gmb.name = gname
            obj = realize(gmb, mats, col, name=gname, parent=root)
            objs.append(obj)
            node_info.append(dict(name=gname, tris=gmb.tri_count(), verts=len(gmb.verts),
                                  materials=sorted(set(gmb.mats))))
        path = os.path.join(EX_DIR, key + ".glb")
        size = export_glb(root, objs, path)
        st = mb_stats(full_mb)
        lo, hi = full_mb.bounds()
        ent = dict(key=key, name=key, file="examples/%s.glb" % key, bytes=size, tris=st["tris"], verts=st["verts"],
                   nodes=[n["name"] for n in node_info], node_info=node_info,
                   bounds=st["bounds"], dims=st["dims"], materials=st["materials"],
                   pivot="ground centre (x=0, y=0, z=0); front +Z", **meta)
        for old in ("zh", "desc", "style", "storeys", "horns", "bays", "note"):
            if old in meta:
                ent[old] = meta[old]
        entries.append(ent)
        delete_objects([root] + objs)
        print("[example] %-9s %6d tris  %.2f MB  dims=%s  %.1fs" % (key, st["tris"], size / 1e6,
              [round(v, 2) for v in st["dims"]], time.time() - t0))
    stats["examples"] = entries
    stats["example_totals"] = dict(count=len(entries), tris=sum(e["tris"] for e in entries),
                                   bytes=sum(e["bytes"] for e in entries))
    save_stats(stats)
    return entries


def main():
    print("=" * 78)
    print("JIANGNAN ARCHITECTURE KIT BUILD  |  only=%s  tex_res=%s  fast=%s" % (sorted(ONLY), OPT["tex_res"], OPT["fast"]))
    print("=" * 78)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    os.makedirs(ARCH_DIR, exist_ok=True)

    stats = load_stats()
    stats["blender"] = bpy.app.version_string
    mats = None

    # kit uses its own (smaller) texture set
    if "kit" in ONLY and not OPT["no_export"]:
        mat_kit = build_materials(KIT_TEX_RES)
        build_kit(mat_kit, stats)
        # free materials before re-building for examples
        for m in list(bpy.data.materials):
            bpy.data.materials.remove(m)

    if "examples" in ONLY and not OPT["no_export"]:
        mat_ex = build_materials(OPT["tex_res"])
        build_examples(mat_ex, stats)
        for m in list(bpy.data.materials):
            bpy.data.materials.remove(m)

    if "previews" in ONLY and not OPT["no_render"]:
        import preview_scene
        mat_prev = build_materials(PREVIEW_TEX_RES)
        views = [v.strip() for v in OPT["views"].split(",") if v.strip()]
        prev = preview_scene.run_previews(mat_prev, views, samples=OPT["samples"], res=OPT["res"],
                                          fast=OPT["fast"], out_tag=OPT["out_tag"])
        stats["previews"] = prev
        save_stats(stats)

    print("=" * 78)
    print("DONE in %.1fs" % (time.time() - T_START))
    print("=" * 78)


if __name__ == "__main__":
    main()
