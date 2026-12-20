#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_bridges.py — 运河三桥 PCG 套件 + 组装示例 + Cycles 预览.

    blender --background --factory-startup --python tools/blender/bridges/build_bridges.py -- [args]

Args (after --):
    --mode all|kit|build     all = kit GLBs + assembly GLBs (default)
    --render none|look|hero|detail   preview renders (default none)
    --only tongji,yanyu,hongqiao     limit assembly/render to these bridges
    --res 1600x900 --samples 48      final quality; look mode defaults 960x540 / 16spp
    --tag NAME                       suffix for look-dev preview files (kept out of previews/)

Outputs:
    public/models/bridges/kit/BR_*.glb
    public/models/bridges/{TongjiBridge,YanyuBridge,Hongqiao}.glb
    public/models/bridges/previews/*.png
    tools/blender/bridges/build_stats.json, kit_index.json
"""
import json
import os
import sys
import time

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
TEX_DIR = os.path.join(HERE, "textures")
TEX_KIT = os.path.join(HERE, "textures_kit")
OUT_DIR = os.path.join(ROOT, "public", "models", "bridges")
KIT_DIR = os.path.join(OUT_DIR, "kit")
PREV_DIR = os.path.join(OUT_DIR, "previews")
STATS_PATH = os.path.join(HERE, "build_stats.json")
KIT_INDEX = os.path.join(HERE, "kit_index.json")

T0 = time.time()


def _arg(flag, default=None):
    argv = sys.argv
    if flag in argv:
        i = argv.index(flag)
        if i + 1 < len(argv) and not argv[i + 1].startswith("--"):
            return argv[i + 1]
        return True
    return default


MODE = _arg("--mode", "all")
RENDER = _arg("--render", "none")
ONLY = [s.strip() for s in str(_arg("--only", "tongji,yanyu,hongqiao")).split(",") if s.strip()]
RES = _arg("--res", "960x540" if RENDER == "look" else "1600x900")
SAMPLES = int(_arg("--samples", 14 if RENDER == "look" else 48))
TAG = _arg("--tag", "")
NOKIT = bool(_arg("--no-kit", False))

import meshkit as mk
import bridge_kit as bk
import bridge_preview as bp

KINDS = {
    "tongji": {"name": "TongjiBridge", "chan_half": 10.2,
               "cam": (-5.8, -29.6, 4.30), "target": (0.35, 0.0, 5.25), "lens": 30.0,
               "detail_cam": (-3.8, -16.2, 2.35), "detail_target": (0.2, 0.0, 4.3), "detail_lens": 23.0},
    "yanyu": {"name": "YanyuBridge", "chan_half": 11.2,
              "cam": (-6.2, -31.5, 5.0), "target": (0.3, 0.0, 6.45), "lens": 25.0,
              "detail_cam": (-3.2, -20.0, 2.65), "detail_target": (0.2, 0.0, 4.9), "detail_lens": 24.0},
    "hongqiao": {"name": "Hongqiao", "chan_half": 16.2,
                 "cam": (-7.8, -37.6, 5.4), "target": (0.3, 0.0, 7.75), "lens": 26.5,
                 "detail_cam": (-4.6, -24.5, 2.9), "detail_target": (0.2, 0.0, 6.4), "detail_lens": 23.0},
}


def parse_res(s):
    w, h = s.lower().split("x")
    return int(w), int(h)


def rm_collection(col):
    for o in list(col.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(col)


def obj_tris(o):
    if o.type != "MESH":
        return 0
    return sum(max(0, len(p.vertices) - 2) for p in o.data.polygons)


def mesh_bounds_world(objs):
    lo = [1e9, 1e9, 1e9]
    hi = [-1e9, -1e9, -1e9]
    for o in objs:
        if o.type != "MESH":
            continue
        mw = o.matrix_local if o.parent is not None else o.matrix_world
        for v in o.data.vertices:
            p = mw @ v.co
            for k in range(3):
                lo[k] = min(lo[k], p[k]); hi[k] = max(hi[k], p[k])
    return [round(v, 3) for v in lo], [round(v, 3) for v in hi]


def build_kit_glbs():
    print("=" * 78)
    print("[bridges] KIT export (512px maps) — %d components" % len(bk.KIT_BUILDERS))
    scene = mk.reset_scene()
    mats = mk.build_materials(bk.MAT_SPECS, TEX_KIT)
    index = []
    total_bytes = 0
    os.makedirs(KIT_DIR, exist_ok=True)
    for name, fn in bk.KIT_BUILDERS:
        geo = fn()
        col = bpy.data.collections.new("Kit_" + name)
        scene.collection.children.link(col)
        root = mk.make_empty(name, col)
        obj = mk.realize(geo, mats, col, name=name + "_mesh")
        obj.parent = root
        bpy.context.view_layer.update()
        path = os.path.join(KIT_DIR, name + ".glb")
        size = mk.export_glb(root, [obj], path)
        lo, hi = geo.bounds()
        pivot, use, mats_used = bk.KIT_NOTES.get(name, ("origin", "", ""))
        index.append({
            "name": name, "file": "kit/" + name + ".glb", "glb_bytes": size,
            "tris": geo.tri_count(), "verts": len(geo.verts),
            "bounds_blender_min": [round(v, 3) for v in lo], "bounds_blender_max": [round(v, 3) for v in hi],
            "pivot": pivot, "usage": use, "materials": geo.mats, "material_note": mats_used,
            "root_node": name,
        })
        total_bytes += size
        print("  %-24s %6d tris %7.1f KB" % (name, geo.tri_count(), size / 1024.0))
        rm_collection(col)
    kit_stats = {"count": len(index), "total_bytes": total_bytes, "components": index}
    with open(KIT_INDEX, "w", encoding="utf-8") as fh:
        json.dump(kit_stats, fh, ensure_ascii=False, indent=2)
    print("[bridges] kit exported: %d files, %.2f MB" % (len(index), total_bytes / 1048576.0))
    return kit_stats


def build_assembly(kind):
    cfg = KINDS[kind]
    name = cfg["name"]
    print("=" * 78)
    print("[bridges] assembling", name)
    scene = mk.reset_scene()
    mats = mk.build_materials(bk.MAT_SPECS, TEX_DIR)
    col = bpy.data.collections.new("Col_" + name)
    scene.collection.children.link(col)
    t0 = time.time()
    asm, meta = bk.build_bridge(kind, mats, col)
    bpy.context.view_layer.update()
    tris = obj_tris(asm.root) + sum(obj_tris(o) for o in col.objects if o.parent == asm.root and o is not asm.root)
    # obj_tris(root) is 0 for an empty root; children include shared instances
    children = [o for o in col.objects if o is not asm.root]
    tris = sum(obj_tris(o) for o in children)
    lo, hi = mesh_bounds_world(children)
    path = os.path.join(OUT_DIR, name + ".glb")
    size = mk.export_glb(asm.root, children, path)
    print("[bridges] %s built in %.1fs: %d objects, %d tris, %.2f MB" % (name, time.time() - t0, len(children), tris, size / 1048576.0))
    print("[bridges] bounds (blender x,y,z) min=%s max=%s" % (lo, hi))
    return {"kind": kind, "name": name, "glb": path, "glb_bytes": size, "tris": tris,
            "objects": len(children), "unique_meshes": asm.mesh_count,
            "bounds_blender_min": lo, "bounds_blender_max": hi,
            "dims_blender_xyz": [round(hi[i] - lo[i], 3) for i in range(3)], "meta": meta}


def setup_preview(kind, scene, col):
    cfg = KINDS[kind]
    pv = bpy.data.collections.new("PV_" + kind)
    scene.collection.children.link(pv)
    mats = bp.make_preview_mats()
    mk.UV_SCALES.update({"PV_Quay": 2.2, "PV_Paving": 2.0, "PV_Trim": 1.0, "PV_Wood": 1.3, "PV_WoodDark": 1.0,
                         "PV_Plaster": 2.0, "PV_PlasterWhite": 1.6, "PV_Roof": 2.3, "PV_Window": 1.0,
                         "PV_Warm": 1.0, "PV_Leaf": 1.0, "PV_Leaf2": 1.0, "PV_Bark": 1.0, "PV_Water": 1.0, "PV_Lantern": 1.0})
    bp.add_water(pv, mats, size=420.0, z=0.0)
    bp.add_banks(pv, mats, cfg["chan_half"])
    bp.add_town(pv, mats, cfg["chan_half"], variant=0)
    return pv, mats


def render_views(kind, scene, col):
    cfg = KINDS[kind]
    name = cfg["name"]
    pv, _ = setup_preview(kind, scene, col)
    bp.setup_world(bp.HDR_CANAL, strength=0.46, rot_z=0.9)
    bp.add_sun(toward_sun=(-0.62, -0.52, 0.585), energy=5.2, color=(1.0, 0.76, 0.52), angle_deg=2.4)
    # gentle cool fill from the right so the shaded flank still reads at 1600 px
    l = bpy.data.lights.new("FillArea", "AREA"); l.energy = 1800.0; l.size = 18.0; l.color = (0.62, 0.76, 1.0)
    lo = bpy.data.objects.new("FillArea", l); pv.objects.link(lo)
    lo.location = (26, -24, 14)
    lo.rotation_euler = (Vector((0, 0, 6)) - Vector(lo.location)).to_track_quat("-Z", "Y").to_euler()
    # low, warm "bounce" light inside the opening so the barrel / ring stones stay readable (洞内不太黑)
    b = bpy.data.lights.new("ArchBounce", "AREA"); b.energy = 520.0; b.size = 7.0; b.color = (1.0, 0.83, 0.66)
    bo = bpy.data.objects.new("ArchBounce", b); pv.objects.link(bo)
    bo.location = (0.5, -9.0, 0.9)
    bo.rotation_euler = (Vector((0, 0, 6.6)) - Vector(bo.location)).to_track_quat("-Z", "Y").to_euler()
    res = parse_res(RES)
    bp.setup_render(scene, res=res, samples=SAMPLES, denoise=True, exposure=0.24)
    bp.add_glare(scene, threshold=1.8, strength=0.3, size=7)
    # hero camera
    cam = bp.add_camera(pv, "Cam_" + kind, cfg["cam"], cfg["target"], lens=cfg["lens"])
    out = []
    if RENDER in ("look", "hero"):
        if RENDER == "look":
            fn = os.path.join(HERE, "_wip", "look_%s%s.png" % (kind, ("_" + TAG) if TAG else ""))
            r = parse_res(_arg("--res", "960x540"))
            bp.setup_render(scene, res=r, samples=SAMPLES, denoise=True, exposure=0.24)
            bp.add_glare(scene, threshold=1.8, strength=0.3, size=7)
        else:
            fn = os.path.join(PREV_DIR, "%s_from_canal.png" % kind)
        t = time.time()
        bp.render_to(scene, cam, fn)
        out.append({"file": fn, "kind": "hero", "seconds": round(time.time() - t, 1)})
        print("[bridges] rendered %s in %.0fs" % (fn, time.time() - t))
    if RENDER == "detail":
        dcam = bp.add_camera(pv, "CamDetail_" + kind, cfg["detail_cam"], cfg["detail_target"], lens=cfg["detail_lens"])
        r = parse_res(_arg("--res", "800x800"))
        bp.setup_render(scene, res=r, samples=SAMPLES, denoise=True, exposure=0.32)
        bp.add_glare(scene, threshold=1.8, strength=0.3, size=7)
        fn = os.path.join(HERE, "_wip", "detail_%s.png" % kind)
        t = time.time()
        bp.render_to(scene, dcam, fn)
        out.append({"file": fn, "kind": "detail", "seconds": round(time.time() - t, 1)})
        print("[bridges] rendered %s in %.0fs" % (fn, time.time() - t))
    return out


def main():
    print("=" * 78)
    print("山海之间 · 运河三桥 PCG kit build | Blender %s | mode=%s render=%s only=%s" % (bpy.app.version_string, MODE, RENDER, ONLY))
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(PREV_DIR, exist_ok=True)
    stats = {"generated": time.strftime("%Y-%m-%d %H:%M:%S"), "blender": bpy.app.version_string}
    if MODE in ("all", "kit") and not NOKIT:
        stats["kit"] = build_kit_glbs()
    assemblies = {}
    renders = []
    if MODE in ("all", "build"):
        for kind in ONLY:
            a = build_assembly(kind)
            assemblies[kind] = a
            if RENDER in ("look", "hero", "detail"):
                scene = bpy.context.scene
                col = bpy.data.collections.get("Col_" + a["name"])
                renders += render_views(kind, scene, col)
    stats["assemblies"] = assemblies
    stats["renders"] = renders
    stats["build_seconds"] = round(time.time() - T0, 1)
    old = {}
    if os.path.exists(STATS_PATH):
        try:
            old = json.load(open(STATS_PATH, encoding="utf-8"))
        except Exception:
            old = {}
    # merge: keep previously built assemblies when --only was used
    all_asm = dict(old.get("assemblies") or {}); all_asm.update(assemblies)
    if all_asm:
        stats["assemblies"] = all_asm
    if old.get("kit") and "kit" not in stats:
        stats["kit"] = old["kit"]
    if not renders and old.get("renders"):
        stats["renders"] = old["renders"]
    with open(STATS_PATH, "w", encoding="utf-8") as fh:
        json.dump(stats, fh, ensure_ascii=False, indent=2)
    print("[bridges] DONE in %.1fs -> %s" % (time.time() - T0, STATS_PATH))


if __name__ == "__main__":
    main()
