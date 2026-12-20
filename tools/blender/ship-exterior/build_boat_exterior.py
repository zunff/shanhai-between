#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_boat_exterior.py — Blender 4.5 headless build of the canal flagship 「枫桥号」 exterior.

    blender --background --factory-startup --python tools/blender/ship-exterior/build_boat_exterior.py -- [options]

Options:
    --no-render             build + export GLB only
    --no-export             skip GLB export (preview only)
    --only rear,side,...    render only these views (default: rear,side,top_rear,front,detail)
    --fast                  half resolution / fewer samples for look-dev
    --samples N             Cycles samples (default 96)
    --res WxH               preview resolution (default 1440x900)
    --device GPU|CPU        Cycles device (default GPU = OptiX if available, else CPU)
    --out-tag TAG           suffix for preview files (look-dev iterations)
    --threads N             CPU render threads

Geometry lives in boat_geo.py, the Cycles preview scene in preview_scene.py.
Outputs: public/models/ship/boat.glb, public/models/ship/exterior/*.png,
         tools/blender/ship-exterior/build_stats.json
"""
import json
import os
import sys
import time

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
ROOT_DIR = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
TEX_DIR = os.path.join(HERE, "textures")
GLB_PATH = os.path.join(ROOT_DIR, "public", "models", "ship", "boat.glb")
PREVIEW_DIR = os.path.join(ROOT_DIR, "public", "models", "ship", "exterior")
STATS_PATH = os.path.join(HERE, "build_stats.json")

T_START = time.time()


# ---------------------------------------------------------------------------- args
def _arg(flag, default=None):
    argv = sys.argv
    if flag in argv:
        i = argv.index(flag)
        if i + 1 < len(argv) and not argv[i + 1].startswith("--"):
            return argv[i + 1]
        return True
    return default


NO_RENDER = bool(_arg("--no-render", False))
NO_EXPORT = bool(_arg("--no-export", False))
FAST = bool(_arg("--fast", False))
ONLY = _arg("--only", None)
SAMPLES = int(_arg("--samples", 40 if FAST else 96))
RES = _arg("--res", "960x600" if FAST else "1440x900")
DEVICE = _arg("--device", "GPU")
OUT_TAG = _arg("--out-tag", "")
THREADS = int(_arg("--threads", 0))
ALL_VIEWS = ["rear", "side", "top_rear", "front", "detail"]
VIEWS = ALL_VIEWS if ONLY in (None, "all") else [v.strip() for v in ONLY.split(",") if v.strip()]


# ---------------------------------------------------------------------------- materials
MAT_SPECS = {
    # ---- hull & paints
    "M_HullTeal": dict(base="hull_teal_base.jpg", normal="hull_teal_normal.jpg", orm="hull_teal_orm.jpg", normal_strength=1.0),
    "M_HullRed": dict(base="hull_red_base.jpg", normal="hull_red_normal.jpg", orm="hull_red_orm.jpg", normal_strength=1.0),
    "M_Cream": dict(color=(0.80, 0.725, 0.575), rough=0.40, metal=0.02, coat=0.2, coat_rough=0.15),
    "M_CreamDark": dict(color=(0.62, 0.55, 0.42), rough=0.48, metal=0.02, coat=0.1),
    "M_BrassTrim": dict(color=(0.70, 0.49, 0.17), rough=0.30, metal=0.95),
    "M_Brass": dict(color=(0.84, 0.60, 0.23), rough=0.24, metal=1.0),
    "M_BrassAged": dict(color=(0.56, 0.41, 0.18), rough=0.42, metal=0.92),
    "M_Iron": dict(color=(0.038, 0.040, 0.044), rough=0.48, metal=0.85),
    "M_Steel": dict(color=(0.30, 0.31, 0.32), rough=0.36, metal=0.9),
    "M_Tire": dict(color=(0.016, 0.016, 0.018), rough=0.82, metal=0.0),
    # ---- woods
    "M_Deck": dict(base="deck_base.jpg", normal="deck_normal.jpg", orm="deck_orm.jpg", normal_strength=1.0),
    # CC0-derived PBR sets (Poly Haven): rosewood_veneer1, dark_wood, lacquered_cherry_wood, white_plaster_02
    "M_Teak": dict(base="cc_teak_base.jpg", normal="cc_teak_normal.jpg", orm="cc_teak_orm.jpg", normal_strength=0.75, rough_scale=0.82),
    "M_DarkWood": dict(base="cc_darkwood_base.jpg", normal="cc_darkwood_normal.jpg", orm="cc_darkwood_orm.jpg", normal_strength=0.9),
    "M_RedLacquer": dict(base="cc_redlacquer_base.jpg", normal="cc_redlacquer_normal.jpg", orm="cc_redlacquer_orm.jpg", normal_strength=0.7),
    "M_Plaster": dict(base="cc_plaster_base.jpg", normal="cc_plaster_normal.jpg", orm="cc_plaster_orm.jpg", normal_strength=0.9),
    # ---- roof ceramics
    # CC0 Poly Haven grey_roof_tiles_02 for the pan-tile bed; tube/ridge ceramic is hand-made
    "M_RoofTile": dict(base="cc_rooftile_base.jpg", normal="cc_rooftile_normal.jpg", orm="cc_rooftile_orm.jpg", normal_strength=1.0),
    "M_TileGlaze": dict(base="tileglaze_base.jpg", normal="tileglaze_normal.jpg", orm="tileglaze_orm.jpg", normal_strength=0.9),
    "M_TileEnd": dict(base="tileend_base.jpg", rough=0.34, metal=0.35, coat=0.4),
    # ---- fabrics / rope
    "M_TarpOlive": dict(base="tarp_olive_base.jpg", normal="tarp_normal.jpg", orm="tarp_orm.jpg", normal_strength=1.0),
    "M_TarpBrown": dict(base="tarp_brown_base.jpg", normal="tarp_normal.jpg", orm="tarp_orm.jpg", normal_strength=1.0),
    # CC0 ambientCG Rope001
    "M_Rope": dict(base="cc_rope_base.jpg", normal="cc_rope_normal.jpg", orm="cc_rope_orm.jpg", normal_strength=1.0),
    "M_CanvasCream": dict(color=(0.62, 0.56, 0.42), rough=0.88, metal=0.0),
    "M_Bamboo": dict(base="bamboo_base.jpg", rough=0.46, metal=0.0, coat=0.25),
    # ---- emissives
    "M_WindowGlow": dict(base="window_glow.jpg", emis_tex="window_glow.jpg", emis_strength=2.3, rough=0.62, metal=0.0),
    "M_Lantern": dict(base="lantern_base.jpg", emis_tex="lantern_base.jpg", emis_strength=2.4, rough=0.58, metal=0.0),
    "M_LampGlow": dict(color=(1.0, 0.72, 0.40), emis=(1.0, 0.62, 0.28), emis_strength=5.0, rough=0.5, metal=0.0),
    "M_Beacon": dict(color=(0.9, 0.1, 0.04), emis=(1.0, 0.12, 0.04), emis_strength=4.0, rough=0.3, metal=0.0),
    # ---- glass & interior
    "M_Glass": dict(color=(0.030, 0.085, 0.105), rough=0.035, metal=0.25, alpha=0.34, coat=0.5, coat_rough=0.02, blend=True),
    "M_InteriorWarm": dict(color=(0.74, 0.62, 0.45), emis=(1.0, 0.60, 0.28), emis_strength=1.05, rough=0.72, metal=0.0),
    "M_InteriorFloor": dict(base="deck_base.jpg", normal="deck_normal.jpg", orm="deck_orm.jpg", normal_strength=1.0),
    # ---- graphics / decals
    "M_Flag": dict(base="flag_base.jpg", rough=0.72, metal=0.0),
    "M_Plaque": dict(base="plaque_fengqiao.jpg", rough=0.42, metal=0.08, coat=0.35),
    "M_TransomName": dict(base="transom_name.jpg", rough=0.40, metal=0.08, coat=0.35),
    "M_SideName": dict(base="side_name.png", rough=0.5, metal=0.0, alpha_tex=True, blend=True),
    "M_Draft": dict(base="draftmarks.png", rough=0.55, metal=0.0, alpha_tex=True, blend=True),
    "M_Eye": dict(base="eye.png", rough=0.35, metal=0.05, coat=0.4, alpha_tex=True, blend=True),
    "M_WindowPaper": dict(color=(0.92, 0.85, 0.7), rough=0.7, metal=0.0),
    # ---- daily-life props
    "M_LifeOrange": dict(color=(0.80, 0.20, 0.045), rough=0.52, metal=0.0, coat=0.25),
    "M_LifeCream": dict(color=(0.86, 0.82, 0.70), rough=0.52, metal=0.0, coat=0.25),
    "M_CeramicBrown": dict(color=(0.19, 0.075, 0.032), rough=0.20, metal=0.0, coat=0.55, coat_rough=0.06),
    "M_CeramicCream": dict(color=(0.62, 0.55, 0.43), rough=0.24, metal=0.0, coat=0.5, coat_rough=0.08),
    "M_CeramicTeal": dict(color=(0.035, 0.13, 0.14), rough=0.20, metal=0.0, coat=0.55, coat_rough=0.06),
    "M_Cork": dict(color=(0.34, 0.22, 0.12), rough=0.85, metal=0.0),
    "M_ClothRed": dict(color=(0.50, 0.065, 0.045), rough=0.82, metal=0.0),
    "M_ClothBlue": dict(color=(0.055, 0.13, 0.21), rough=0.84, metal=0.0),
    "M_Leaf": dict(color=(0.08, 0.19, 0.065), rough=0.62, metal=0.0),
    "M_CeramicDark": dict(color=(0.052, 0.062, 0.074), rough=0.30, metal=0.18, coat=0.45, coat_rough=0.08),
    "M_Soot": dict(color=(0.016, 0.016, 0.018), rough=0.62, metal=0.25),
    "M_TealPaint": dict(color=(0.018, 0.125, 0.145), rough=0.30, metal=0.10, coat=0.45, coat_rough=0.08),
}


def build_materials():
    mats = {}

    def get_img(fn, cs):
        path = os.path.join(TEX_DIR, fn)
        img = bpy.data.images.load(path, check_existing=True)
        img.colorspace_settings.name = cs
        return img

    def make(name, spec):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nt = mat.node_tree
        nodes, links = nt.nodes, nt.links
        bsdf = nodes.get("Principled BSDF")
        out = nodes.get("Material Output")
        bsdf.location = (0, 0)
        out.location = (360, 0)

        def set_in(key, val):
            if key in bsdf.inputs:
                bsdf.inputs[key].default_value = val

        color = spec.get("color", (1.0, 1.0, 1.0))
        set_in("Base Color", (*color, 1.0))
        set_in("Metallic", spec.get("metal", 0.0))
        set_in("Roughness", spec.get("rough", 0.5))
        set_in("IOR", 1.5)
        set_in("Alpha", spec.get("alpha", 1.0))
        if spec.get("coat", 0.0) > 0:
            set_in("Coat Weight", spec["coat"])
            set_in("Coat Roughness", spec.get("coat_rough", 0.05))
        if spec.get("sheen", 0.0) > 0:
            set_in("Sheen Weight", spec["sheen"])
            set_in("Sheen Roughness", 0.5)

        tex_base = None
        if spec.get("base"):
            is_rgba = spec["base"].lower().endswith(".png") and spec.get("alpha_tex")
            ti = nodes.new("ShaderNodeTexImage")
            ti.image = get_img(spec["base"], "sRGB")
            ti.location = (-460, 260)
            ti.label = "BaseColor"
            links.new(ti.outputs["Color"], bsdf.inputs["Base Color"])
            if spec.get("alpha_tex"):
                links.new(ti.outputs["Alpha"], bsdf.inputs["Alpha"])
            tex_base = ti
        if spec.get("normal"):
            ti = nodes.new("ShaderNodeTexImage")
            ti.image = get_img(spec["normal"], "Non-Color")
            ti.location = (-640, -300)
            ti.label = "Normal"
            nm = nodes.new("ShaderNodeNormalMap")
            nm.location = (-300, -300)
            nm.inputs["Strength"].default_value = spec.get("normal_strength", 1.0)
            links.new(ti.outputs["Color"], nm.inputs["Color"])
            links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
        if spec.get("orm"):
            ti = nodes.new("ShaderNodeTexImage")
            ti.image = get_img(spec["orm"], "Non-Color")
            ti.location = (-640, -40)
            ti.label = "ORM"
            sep = nodes.new("ShaderNodeSeparateColor")
            sep.location = (-330, -40)
            links.new(ti.outputs["Color"], sep.inputs["Color"])
            links.new(sep.outputs["Green"], bsdf.inputs["Roughness"])
            links.new(sep.outputs["Blue"], bsdf.inputs["Metallic"])
            # glTF occlusion
            try:
                grp = bpy.data.node_groups.get("glTF Material Output")
                if grp is None:
                    grp = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree")
                    grp.interface.new_socket(name="Occlusion", in_out="INPUT", socket_type="NodeSocketFloat")
                gn = nodes.new("ShaderNodeGroup")
                gn.node_tree = grp
                gn.location = (360, -260)
                links.new(sep.outputs["Red"], gn.inputs["Occlusion"])
            except Exception as exc:  # pragma: no cover
                print("[boat] occlusion group skipped:", exc)
        # emission
        if spec.get("emis_tex"):
            et = nodes.new("ShaderNodeTexImage")
            et.image = get_img(spec["emis_tex"], "sRGB")
            et.location = (-460, -40)
            et.label = "Emission"
            links.new(et.outputs["Color"], bsdf.inputs["Emission Color"])
            set_in("Emission Strength", spec.get("emis_strength", 1.0))
        elif spec.get("emis"):
            set_in("Emission Color", (*spec["emis"], 1.0))
            set_in("Emission Strength", spec.get("emis_strength", 1.0))

        # double sided everywhere (thin sheets, lattice, decals, cloth)
        mat.use_backface_culling = False
        if spec.get("blend", False):
            try:
                mat.blend_method = "BLEND"
            except Exception:
                pass
            try:
                mat.surface_render_method = "BLENDED"
            except Exception:
                pass
            mat.use_transparent_shadow = True
        else:
            try:
                mat.blend_method = "OPAQUE"
            except Exception:
                pass
        # viewport display colour (nice in Blender solid view)
        mat.diffuse_color = (*color, 1.0)
        mats[name] = mat

    for name, spec in MAT_SPECS.items():
        make(name, spec)
    return mats


# ---------------------------------------------------------------------------- realize geometry
def realize(mb, mats, collection, pivot=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0), parent=None):
    """Create one Blender mesh object from a MB (glTF coords -> Blender Z-up)."""
    from mathutils import Euler, Vector
    px, py, pz = pivot
    R = Euler(rot, "XYZ").to_matrix() if rot and any(abs(v) > 1e-9 for v in rot) else None
    if R is not None:
        rv = []
        for (x, y, z) in mb.verts:
            v = R @ Vector((x, y, z))
            rv.append((v.x, -v.z, v.y))
        verts_b = rv
    else:
        verts_b = [(x, -z, y) for (x, y, z) in mb.verts]
    faces_b = [tuple(reversed(f)) for f in mb.faces]
    mesh = bpy.data.meshes.new(mb.name)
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
            for (u, v) in reversed(uvs):  # face order was reversed for the Z-up mirror, so must the per-corner UVs
                flat.append(float(u))
                flat.append(float(v))
        uv_layer.data.foreach_set("uv", flat)
    mesh.update()
    obj = bpy.data.objects.new(mb.name, mesh)
    collection.objects.link(obj)
    obj.location = (px, -pz, py)
    if parent is not None:
        obj.parent = parent
    return obj


def export_glb(root, objs, path):
    bpy.ops.object.select_all(action="DESELECT")
    root.select_set(True)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = root
    os.makedirs(os.path.dirname(path), exist_ok=True)
    kwargs = dict(
        filepath=path, export_format="GLB", use_selection=True, export_apply=False, export_yup=True,
        export_texcoords=True, export_normals=True, export_tangents=False, export_materials="EXPORT",
        export_image_format="AUTO", export_jpeg_quality=88, export_image_quality=88,
        export_animations=False, export_cameras=False, export_lights=False, export_extras=False,
        export_skins=False, export_morph=False, export_shared_accessors=False,
    )
    bpy.ops.export_scene.gltf(**kwargs)


def main():
    print("=" * 78)
    print("FENGQIAO HAO — canal flagship exterior build (Blender %s)" % bpy.app.version_string)
    print("=" * 78)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0

    mats = build_materials()
    print("[boat] materials built:", len(mats))

    import boat_geo
    t0 = time.time()
    root_mb, parts, meta = boat_geo.build_boat()
    print("[boat] geometry generated in %.1fs — %d parts" % (time.time() - t0, len(parts)))

    col_boat = bpy.data.collections.new("Boat")
    scene.collection.children.link(col_boat)
    root = bpy.data.objects.new("FengqiaoHao", None)
    root.empty_display_type = "ARROWS"
    root.empty_display_size = 1.0
    col_boat.objects.link(root)

    objs = []
    part_stats = []
    for part in parts:
        name = part["name"]
        mb = part["mb"]
        pivot = part.get("pivot", (0.0, 0.0, 0.0))
        obj = realize(mb, mats, col_boat, pivot=pivot, rot=part.get("rot", (0.0, 0.0, 0.0)), parent=root)
        if part.get("translucent_props"):
            pass
        objs.append(obj)
        tris = sum(len(f) - 2 for f in mb.faces)
        part_stats.append({"name": name, "verts": len(mb.verts), "faces": len(mb.faces), "tris": tris,
                           "pivot": [round(float(v), 4) for v in pivot],
                           "rot": [round(float(v), 4) for v in part.get("rot", (0.0, 0.0, 0.0))],
                           "materials": sorted(set(mb.mats)),
                           "parent": "FengqiaoHao"})
    total_verts = sum(p["verts"] for p in part_stats)
    total_tris = sum(p["tris"] for p in part_stats)
    print("[boat] parts=%d verts=%d tris=%d" % (len(part_stats), total_verts, total_tris))

    # bounds in glTF space from MB data
    lo = [1e9, 1e9, 1e9]
    hi = [-1e9, -1e9, -1e9]
    from mathutils import Euler as _Euler, Vector as _Vector
    for part in parts:
        px, py, pz = part.get("pivot", (0.0, 0.0, 0.0))
        rt = part.get("rot", (0.0, 0.0, 0.0))
        Rm = _Euler(rt, "XYZ").to_matrix() if rt and any(abs(v) > 1e-9 for v in rt) else None
        for (x, y, z) in part["mb"].verts:
            if Rm is not None:
                q = Rm @ _Vector((x, y, z))
                x, y, z = q.x, q.y, q.z
            p = (x + px, y + py, z + pz)
            for k in range(3):
                lo[k] = min(lo[k], p[k])
                hi[k] = max(hi[k], p[k])
    print("[boat] bounds glTF (x,y,z) min=%s max=%s" % ([round(v, 3) for v in lo], [round(v, 3) for v in hi]))

    # view layer update before export
    bpy.context.view_layer.update()

    glb_size = 0
    if not NO_EXPORT:
        t_exp = time.time()
        export_glb(root, objs, GLB_PATH)
        glb_size = os.path.getsize(GLB_PATH) if os.path.exists(GLB_PATH) else 0
        print("[boat] GLB exported in %.1fs -> %s (%.2f MB)" % (time.time() - t_exp, GLB_PATH, glb_size / 1048576.0))

    stats = {
        "generated": time.strftime("%Y-%m-%d %H:%M:%S"),
        "blender": bpy.app.version_string,
        "glb": GLB_PATH, "glb_bytes": glb_size,
        "bounds_gltf": {"min": [round(v, 4) for v in lo], "max": [round(v, 4) for v in hi]},
        "dims_gltf": [round(hi[k] - lo[k], 4) for k in range(3)],
        "total_verts": total_verts, "total_tris": total_tris,
        "nodes": meta.get("nodes", {}), "parts": part_stats,
        "materials": sorted(mats.keys()),
    }

    render_stats = {}
    if not NO_RENDER:
        import preview_scene
        t_prev = time.time()
        render_stats = preview_scene.run_preview(
            col_boat, root, mats, out_dir=PREVIEW_DIR, views=VIEWS, samples=SAMPLES, res=RES,
            device=DEVICE, fast=FAST, out_tag=OUT_TAG, threads=THREADS)
        print("[boat] preview pass finished in %.1fs" % (time.time() - t_prev))

    stats["renders"] = render_stats
    stats["build_seconds"] = round(time.time() - T_START, 1)
    with open(STATS_PATH, "w", encoding="utf-8") as fh:
        json.dump(stats, fh, ensure_ascii=False, indent=2)
    print("[boat] DONE in %.1fs | stats -> %s" % (time.time() - T_START, STATS_PATH))


if __name__ == "__main__":
    main()
