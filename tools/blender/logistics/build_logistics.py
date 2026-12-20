#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_logistics.py — 公路篇物流园 PCG 套件 + 组装示例 + 黄昏 Cycles 预览.

    blender --background --factory-startup --python tools/blender/logistics/build_logistics.py -- [args]

Args:
    --mode all|kit|build        all = kit + assemblies (default)
    --render none|look|final    preview renders (default none)
    --views hero,overview       which preview scenes (hero = cold_chain / yunling_depot)
    --only coldchain,yunling,gantry,containers
    --res 1600x900 --samples 48 --tag NAME
"""
import json
import os
import sys
import time

import bpy
from math import pi, cos, sin
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
TEX_DIR = os.path.join(HERE, "textures")
TEX_KIT = os.path.join(HERE, "textures_kit")
OUT_DIR = os.path.join(ROOT, "public", "models", "logistics")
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
VIEWS = [s.strip() for s in str(_arg("--views", "hero,overview")).split(",") if s.strip()]
ONLY = [s.strip() for s in str(_arg("--only", "coldchain,yunling,gantry,containers")).split(",") if s.strip()]
RES = _arg("--res", "960x540" if RENDER == "look" else "1600x900")
SAMPLES = int(_arg("--samples", 14 if RENDER == "look" else 48))
TAG = _arg("--tag", "")

import meshkit as mk
import logistics_kit as lk
import logistics_preview as lp

KINDS = {
    "coldchain": {"name": "ColdChainWarehouse", "cam": (-34.5, -47.0, 12.2), "target": (-2.0, -6.5, 5.7), "lens": 28.5,
                  "file": "cold_chain.png"},
    "yunling": {"name": "YunlingDepot", "cam": (30.0, -38.5, 7.0), "target": (1.5, -5.0, 4.35), "lens": 29.0,
                "file": "yunling_depot.png"},
    "gantry": {"name": "GantryCrane", "cam": (30.0, -34.0, 14.0), "target": (0.0, 0.0, 11.0), "lens": 30.0, "file": "gantry_crane.png"},
    "containers": {"name": "Containers", "cam": (26.0, -24.0, 9.0), "target": (0.0, 0.0, 3.0), "lens": 30.0, "file": "containers.png"},
}
OVERVIEW_CAM = {"cam": (-3.0, -88.0, 29.0), "target": (0.0, 4.0, 8.5), "lens": 25.0}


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
    lo = [1e9, 1e9, 1e9]; hi = [-1e9, -1e9, -1e9]
    for o in objs:
        if o.type != "MESH":
            continue
        mw = o.matrix_local if o.parent is not None else o.matrix_world
        for v in o.data.vertices:
            p = mw @ v.co
            for k in range(3):
                lo[k] = min(lo[k], p[k]); hi[k] = max(hi[k], p[k])
    return [round(v, 3) for v in lo], [round(v, 3) for v in hi]


# ============================================================================ kit
def build_kit_glbs():
    print("=" * 78)
    print("[logistics] KIT export (512px maps) — %d components" % len(lk.KIT_BUILDERS))
    scene = mk.reset_scene()
    mats = mk.build_materials(lk.MAT_SPECS, TEX_KIT)
    index = []; total = 0
    os.makedirs(KIT_DIR, exist_ok=True)
    for name, fn in lk.KIT_BUILDERS:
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
        pivot, use, mats_used = lk.KIT_NOTES.get(name, ("origin", "", ""))
        index.append({"name": name, "file": "kit/" + name + ".glb", "glb_bytes": size, "tris": geo.tri_count(),
                      "verts": len(geo.verts), "bounds_blender_min": [round(v, 3) for v in lo],
                      "bounds_blender_max": [round(v, 3) for v in hi], "pivot": pivot, "usage": use,
                      "materials": geo.mats, "material_note": mats_used, "root_node": name})
        total += size
        print("  %-24s %6d tris %7.1f KB" % (name, geo.tri_count(), size / 1024.0))
        rm_collection(col)
    kit_stats = {"count": len(index), "total_bytes": total, "components": index}
    with open(KIT_INDEX, "w", encoding="utf-8") as fh:
        json.dump(kit_stats, fh, ensure_ascii=False, indent=2)
    print("[logistics] kit exported: %d files, %.2f MB" % (len(index), total / 1048576.0))
    return kit_stats


# ============================================================================ assemblies
def build_assembly(kind):
    cfg = KINDS[kind]; name = cfg["name"]
    print("=" * 78); print("[logistics] assembling", name)
    scene = mk.reset_scene()
    mats = mk.build_materials(lk.MAT_SPECS, TEX_DIR)
    col = bpy.data.collections.new("Col_" + name); scene.collection.children.link(col)
    t0 = time.time()
    asm, meta = lk.build_logistics(kind, mats, col)
    bpy.context.view_layer.update()
    children = [o for o in col.objects if o is not asm.root]
    tris = sum(obj_tris(o) for o in children)
    lo, hi = mesh_bounds_world(children)
    path = os.path.join(OUT_DIR, name + ".glb")
    size = mk.export_glb(asm.root, children, path)
    print("[logistics] %s built in %.1fs: %d objects, %d tris, %.2f MB" % (name, time.time() - t0, len(children), tris, size / 1048576.0))
    print("[logistics] bounds (blender x,y,z) min=%s max=%s" % (lo, hi))
    return {"kind": kind, "name": name, "glb": path, "glb_bytes": size, "tris": tris, "objects": len(children),
            "unique_meshes": asm.mesh_count, "bounds_blender_min": lo, "bounds_blender_max": hi,
            "dims_blender_xyz": [round(hi[i] - lo[i], 3) for i in range(3)], "meta": meta}


# ============================================================================ dusk preview environment
def make_preview_mats():
    mats = {}
    t = TEX_DIR
    mats["PV_Asphalt"] = lp.pbr_mat("PV_Asphalt2", base=os.path.join(t, "asphalt_base.jpg"), normal=os.path.join(t, "asphalt_normal.jpg"), rough=0.62)
    mats["PV_Concrete"] = lp.pbr_mat("PV_Concrete2", base=os.path.join(t, "concrete_base.jpg"), normal=os.path.join(t, "concrete_normal.jpg"), rough=0.75)
    mats["PV_Hill"] = lp.pbr_mat("PV_Hill", color=(0.022, 0.036, 0.034), rough=0.95)
    mats["PV_Hill2"] = lp.pbr_mat("PV_Hill2", color=(0.035, 0.042, 0.04), rough=0.95)
    mats["PV_Sea"] = lp.pbr_mat("PV_Sea", color=(0.010, 0.022, 0.034), rough=0.07, metal=0.35, coat=0.6, ior=1.333)
    mats["PV_TreeTrunk"] = lp.pbr_mat("PV_TreeTrunk", color=(0.025, 0.018, 0.012), rough=0.88)
    mats["PV_TreeLeaf"] = lp.pbr_mat("PV_TreeLeaf", color=(0.012, 0.024, 0.012), rough=0.8)
    mats["PV_TreeLeaf2"] = lp.pbr_mat("PV_TreeLeaf2", color=(0.020, 0.030, 0.014), rough=0.8)
    mats["PV_LampWarm"] = lp.pbr_mat("PV_LampWarm", color=(1.0, 0.72, 0.42), rough=0.4, emis=(1.0, 0.62, 0.32), emis_strength=18.0)
    mats["PV_White"] = lp.pbr_mat("PV_White", color=(0.55, 0.56, 0.57), rough=0.6)
    mats["PV_Red"] = lp.pbr_mat("PV_Red", color=(0.75, 0.05, 0.03), rough=0.4, emis=(1.0, 0.06, 0.03), emis_strength=10.0)
    return mats


def add_ground_and_hills(col, mats):
    g = lp.Geo("PV_Ground")
    # main harbour yard ground
    g.box((0, 10, -0.06), (420.0, 300.0, 0.10), "PV_Asphalt")
    # concrete strip along the quay/yard front
    g.box((0, -34.0, 0.006), (150.0, 5.4, 0.012), "PV_Concrete")
    # far harbour sea strip
    g.box((0, 168.0, -1.2), (700.0, 130.0, 0.5), "PV_Sea")
    # low hills across the bay (dark silhouettes against the dusk sky)
    hills = [(-150, 150, 62, 0.62), (-98, 140, 52, 0.58), (-42, 152, 60, 0.6), (16, 146, 54, 0.56), (66, 154, 66, 0.62),
             (122, 148, 56, 0.58), (176, 158, 70, 0.6), (232, 150, 60, 0.58)]
    for i, (hx, hy, hr, hs) in enumerate(hills):
        g.sphere((hx, hy, -hr * hs * 0.42), hr, "PV_Hill" if i % 2 else "PV_Hill2", seg=22, rings=12, scale=(1.55, 0.55, hs))
    obj = mk.realize(g, mats, col, name="PV_GroundHills")
    # trees: simple dark canopies along the back/sides (preview-only)
    gt = lp.Geo("PV_Trees")
    trees = [(-74, 12, 8.0, 2.8), (-70, 30, 9.2, 3.2), (-62, 40, 8.4, 2.9), (74, 10, 8.6, 3.0), (78, 26, 9.4, 3.2), (66, 44, 8.8, 3.1),
             (-24, 48, 10.0, 3.4), (24, 56, 9.6, 3.3), (-48, 46, 9.0, 3.0), (52, 54, 9.6, 3.2), (92, 40, 8.4, 2.8), (-88, 28, 8.2, 2.8)]
    for i, (tx, ty, th, tr) in enumerate(trees):
        gt.cyl((tx, ty, 0.0), (tx, ty, th * 0.55), 0.28, "PV_TreeTrunk", seg=8, r2=0.14)
        mat = "PV_TreeLeaf" if i % 2 else "PV_TreeLeaf2"
        for k in range(7):
            a = 2 * pi * k / 7 + i * 0.6
            rr = tr * (0.35 + 0.25 * ((k * 3 + i) % 3) / 2.0)
            gt.sphere((tx + cos(a) * rr, ty + sin(a) * rr, th * (0.68 + 0.12 * ((k + i) % 3) / 2.0)), tr * (0.62 + 0.1 * (k % 2)), mat, seg=10, rings=7, scale=(0.95, 0.95, 0.9))
        gt.sphere((tx, ty, th * 0.86), tr * 0.7, mat, seg=10, rings=7, scale=(1.0, 1.0, 0.85))
    mk.realize(gt, mats, col, name="PV_Trees")


def setup_dusk(scene, sun_energy=5.4, world_strength=0.40, exposure=0.56, sun_toward=(-0.78, -0.40, 0.20)):
    lp.setup_world(lp.HDR_DUSK, strength=world_strength, rot_z=1.15)
    lp.add_sun(toward_sun=sun_toward, energy=sun_energy, color=(1.0, 0.565, 0.30), angle_deg=2.8)
    # cool soft fill from the open sky side (right/front) so shadowed facades keep detail
    l = bpy.data.lights.new("SkyFill", "AREA"); l.energy = 7500.0; l.size = 34.0; l.color = (0.40, 0.54, 0.94)
    lo = bpy.data.objects.new("SkyFill", l); scene.collection.objects.link(lo)
    lo.location = (48.0, -46.0, 34.0)
    lo.rotation_euler = (Vector((0, 0, 6)) - Vector(lo.location)).to_track_quat("-Z", "Y").to_euler()


def add_warm_points(col, positions, energy=1800.0, color=(1.0, 0.64, 0.34), radius=0.35):
    """Preview-only point lights at the apron light-pole heads (warm pools on the yard/facades)."""
    for i, p in enumerate(positions):
        l = bpy.data.lights.new("WarmPool_%d" % i, "POINT")
        l.energy = energy; l.color = color; l.shadow_soft_size = radius
        o = bpy.data.objects.new("WarmPool_%d" % i, l)
        col.objects.link(o)
        o.location = p
        # small visible glowing bulb (emissive sphere)
        g = lp.Geo("PV_Bulb_%d" % i)
        g.sphere((0, 0, 0), 0.20, "PV_LampWarm", seg=10, rings=6)
        import meshkit as _mk
        o2 = _mk.realize(g, {"PV_LampWarm": bpy.data.materials.get("PV_LampWarm")} if bpy.data.materials.get("PV_LampWarm") else bpy.data.materials, col, name="PV_BulbObj_%d" % i)
        o2.location = p


def apply_preview(scene, col, mats):
    """Add preview ground/hills; set UV scales for preview Geo box-projection."""
    mk.UV_SCALES.update({"PV_Asphalt": 4.0, "PV_Concrete": 2.2, "PV_Hill": 1.0, "PV_Hill2": 1.0, "PV_Sea": 1.0,
                         "PV_TreeTrunk": 1.0, "PV_TreeLeaf": 1.0, "PV_TreeLeaf2": 1.0})
    add_ground_and_hills(col, mats)


def render_hero(kind, scene, col):
    cfg = KINDS[kind]
    mats = make_preview_mats()
    pv = bpy.data.collections.new("PV_env"); scene.collection.children.link(pv)
    setup_dusk(scene, sun_energy=5.4, world_strength=0.40, exposure=0.56)
    apply_preview(scene, pv, mats)
    if kind == "coldchain":
        add_warm_points(pv, [(-28.6, -26.4, 9.0), (28.6, -26.4, 9.0), (-14.0, -21.5, 5.0), (14.0, -21.5, 5.0)], energy=2300.0)
    else:
        add_warm_points(pv, [(-24.2, -22.6, 9.0), (-1.5, -23.0, 9.0), (21.8, -22.4, 9.0), (-11.6, -17.5, 5.0), (12.7, -17.8, 5.0)], energy=2100.0)
    cam = lp.add_camera(pv, "Cam_" + kind, cfg["cam"], cfg["target"], lens=cfg["lens"])
    if RENDER == "look":
        fn = os.path.join(HERE, "_wip", "look_%s%s.png" % (kind, ("_" + TAG) if TAG else ""))
        lp.setup_render(scene, res=parse_res(_arg("--res", "960x540")), samples=SAMPLES, denoise=True, exposure=0.56)
    else:
        fn = os.path.join(PREV_DIR, cfg["file"])
        lp.setup_render(scene, res=parse_res(RES), samples=SAMPLES, denoise=True, exposure=0.56)
    lp.add_glare(scene, threshold=2.0, strength=0.42, size=7)
    t = time.time(); lp.render_to(scene, cam, fn)
    print("[logistics] rendered %s in %.0fs" % (fn, time.time() - t))
    return {"file": fn, "kind": "hero", "seconds": round(time.time() - t, 1)}


def render_overview(scene, bench_tris=None):
    """Build all four assemblies into one scene (kit instances reused, not exported)."""
    mats = mk.build_materials(lk.MAT_SPECS, TEX_DIR)
    col = bpy.data.collections.new("OverviewModels"); scene.collection.children.link(col)
    placements = [("coldchain", (-36.0, 0.0, 0.0)), ("yunling", (35.0, 4.0, 0.0)),
                  ("containers", (2.0, 30.0, 0.0)), ("gantry", (20.0, 44.0, 0.0))]
    for kind, loc in placements:
        asm, meta = lk.build_logistics(kind, mats, col)
        asm.root.location = loc
        asm.root["ov_kind"] = kind
    bpy.context.view_layer.update()
    print("[logistics] overview scene built: %d objects" % len(col.objects))
    pv = bpy.data.collections.new("PV_overview"); scene.collection.children.link(pv)
    pm = make_preview_mats()
    setup_dusk(scene, sun_energy=5.2, world_strength=0.40, exposure=0.60)
    apply_preview(scene, pv, pm)
    add_warm_points(pv, [(-64.6, -26.4, 9.2), (-7.4, -26.4, 9.2), (10.8, -18.6, 9.2), (33.5, -19.0, 9.2), (56.8, -18.4, 9.2), (3.0, 14.0, 8.0)], energy=2600.0)
    cam = lp.add_camera(pv, "Cam_overview", OVERVIEW_CAM["cam"], OVERVIEW_CAM["target"], lens=OVERVIEW_CAM["lens"])
    if RENDER == "look":
        fn = os.path.join(HERE, "_wip", "look_overview%s.png" % (("_" + TAG) if TAG else ""))
        lp.setup_render(scene, res=parse_res(_arg("--res", "960x540")), samples=SAMPLES, denoise=True, exposure=0.60)
    else:
        fn = os.path.join(PREV_DIR, "logistics_overview.png")
        lp.setup_render(scene, res=parse_res(RES), samples=SAMPLES, denoise=True, exposure=0.60)
    lp.add_glare(scene, threshold=2.0, strength=0.45, size=7)
    t = time.time(); lp.render_to(scene, cam, fn)
    print("[logistics] rendered %s in %.0fs" % (fn, time.time() - t))
    return {"file": fn, "kind": "overview", "seconds": round(time.time() - t, 1)}


# ============================================================================ main
def main():
    print("=" * 78)
    print("山海之间 · 公路物流园 PCG kit build | Blender %s | mode=%s render=%s views=%s only=%s" % (bpy.app.version_string, MODE, RENDER, VIEWS, ONLY))
    os.makedirs(OUT_DIR, exist_ok=True); os.makedirs(PREV_DIR, exist_ok=True)
    stats = {"generated": time.strftime("%Y-%m-%d %H:%M:%S"), "blender": bpy.app.version_string}
    if MODE in ("all", "kit"):
        stats["kit"] = build_kit_glbs()
    assemblies = {}; renders = []
    if MODE in ("all", "build") and RENDER not in ("look",):
        for kind in ONLY:
            assemblies[kind] = build_assembly(kind)
    if RENDER in ("look", "final"):
        if "hero" in VIEWS:
            for kind in ONLY:
                if kind not in ("coldchain", "yunling"):
                    continue
                scene = mk.reset_scene()
                cmats = mk.build_materials(lk.MAT_SPECS, TEX_DIR)
                col = bpy.data.collections.new("Col_" + KINDS[kind]["name"]); scene.collection.children.link(col)
                lk.build_logistics(kind, cmats, col)
                renders.append(render_hero(kind, scene, col))
        if "overview" in VIEWS:
            scene = mk.reset_scene()
            renders.append(render_overview(scene))
    old = {}
    if os.path.exists(STATS_PATH):
        try:
            old = json.load(open(STATS_PATH, encoding="utf-8"))
        except Exception:
            old = {}
    all_asm = dict(old.get("assemblies") or {}); all_asm.update(assemblies)
    if all_asm:
        stats["assemblies"] = all_asm
    if "kit" not in stats and old.get("kit"):
        stats["kit"] = old["kit"]
    if RENDER in ("look", "final"):
        stats["renders"] = (old.get("renders") or []) + renders if RENDER == "look" else renders
    else:
        stats["renders"] = old.get("renders") or []
    stats["build_seconds"] = round(time.time() - T0, 1)
    with open(STATS_PATH, "w", encoding="utf-8") as fh:
        json.dump(stats, fh, ensure_ascii=False, indent=2)
    print("[logistics] DONE in %.1fs -> %s" % (time.time() - T0, STATS_PATH))


if __name__ == "__main__":
    main()
