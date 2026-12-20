"""
build_wheelhouse.py — 《山海之间》运河货船「枫桥号」第一人称驾驶舱 (modular kit)
================================================================================
Reproducible Blender 4.5 LTS build script.

Prerequisites (one-off, network):
    pwsh tools/blender/ship-interior/fetch_cc0.ps1              # downloads CC0 sources (Poly Haven / ambientCG)
    python tools/blender/ship-interior/gen_textures.py          # procedural wood lacquer / dials / plaques / chart / silk
    python tools/blender/ship-interior/process_cc0.py           # grades CC0 maps to game-ready base colour + normals

Build + export + previews:
    "C:\\Program Files\\Blender Foundation\\Blender 4.5\\blender.exe" --background --factory-startup ^
        --python tools/blender/ship-interior/build_wheelhouse.py -- [options]

Options (after "--"):
    --no-render             build + export only
    --fast                  720x450 / 24 spp WIP main view -> tools/blender/ship-interior/_wip_main.png
    --samples N             Cycles samples for the main preview (default 112)
    --view main|inside|both|all   which previews to render (default 'all' for final, 'main' with --fast)
    --rt                    render the in-engine (sun + sky + point lights) approximation to _wip_rt.png
    --skip-export           skip the GLB export
    --render-out PATH       override main output path

Coordinates: Blender +Z up, bow = -Y, port = +X. glTF export converts to Y-up:
    glTF X = Blender X, glTF Y = Blender Z, glTF Z = -Blender Y  (bow = +Z, port = +X, up = +Y).
Helmsman eye: Blender (0, 4.25, 4.13) -> glTF (0, 4.13, -4.25); look target Blender (0,-28,2.55) -> glTF (0, 2.55, 28).
"""
import bpy
import os
import sys
import time
import math

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import wh_core
from wh_core import Builder, build_materials, MATS
from wh_cabin_mod import build_cabin
from wh_console import build_console
from wh_props import build_props
from wh_helm import build_helm, HUB, TILT
from wh_bow import build_bow
import wh_preview as PV

ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def arg_flag(name):
    return name in ARGV


def arg_value(name, default=None):
    if name in ARGV:
        i = ARGV.index(name)
        return ARGV[i + 1] if i + 1 < len(ARGV) else default
    return default


NO_RENDER = arg_flag("--no-render")
FAST = arg_flag("--fast")
RT = arg_flag("--rt")
SKIP_EXPORT = arg_flag("--skip-export")
SAMPLES = int(arg_value("--samples", 22 if FAST else 112))
VIEW = arg_value("--view", "main" if (FAST or RT) else "all")

MODEL_DIR = os.path.join(ROOT, "public", "models", "ship")
INTERIOR_DIR = os.path.join(MODEL_DIR, "interior")
os.makedirs(INTERIOR_DIR, exist_ok=True)
GLB_PATH = os.path.join(MODEL_DIR, "wheelhouse.glb")
MAIN_OUT = arg_value("--render-out", None) or (os.path.join(HERE, "_wip_main.png") if FAST else os.path.join(INTERIOR_DIR, "wheelhouse_preview_1440x900.png"))
if not os.path.isabs(MAIN_OUT):
    MAIN_OUT = os.path.join(ROOT, MAIN_OUT)
INSIDE_OUT = os.path.join(INTERIOR_DIR, "wheelhouse_preview_inside.png")
REAR_OUT = os.path.join(HERE, "_wip_rear.png") if FAST else os.path.join(INTERIOR_DIR, "wheelhouse_preview_rear.png")
RT_OUT = os.path.join(HERE, "_wip_rt.png") if FAST else os.path.join(INTERIOR_DIR, "wheelhouse_preview_rt.png")
if RT and arg_value("--render-out", None):
    RT_OUT = os.path.abspath(MAIN_OUT)


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'
    sc.unit_settings.scale_length = 1.0
    wh = bpy.data.collections.new("Wheelhouse")
    pv = bpy.data.collections.new("Preview")
    sc.collection.children.link(wh)
    sc.collection.children.link(pv)
    return sc, wh, pv


def tri_count(objs):
    n = 0
    for ob in objs:
        if ob.type != 'MESH' or ob.data is None:
            continue
        for p in ob.data.polygons:
            n += max(0, len(p.vertices) - 2)
    return n


def export_glb(coll):
    bpy.ops.object.select_all(action='DESELECT')
    sel = [ob for ob in coll.objects]
    for ob in sel:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = sel[0] if sel else None
    bpy.ops.export_scene.gltf(
        filepath=GLB_PATH,
        export_format='GLB',
        use_selection=True,
        export_apply=False,
        export_yup=True,
        export_cameras=False,
        export_lights=False,
        export_extras=False,
        export_animations=False,
        export_skins=False,
        export_morph=False,
        export_texcoords=True,
        export_normals=True,
        export_tangents=False,
        export_materials='EXPORT',
        export_image_format='AUTO',
        export_vertex_color='NONE',
        export_all_vertex_colors=False,
        export_attributes=False,
    )


def main():
    t0 = time.time()
    sc, wh_coll, pv_coll = reset_scene()
    build_materials()
    root = bpy.data.objects.new("Wheelhouse", None)
    root.empty_display_type = 'PLAIN_AXES'
    root.empty_display_size = 0.25
    wh_coll.objects.link(root)

    objs = []
    objs += build_cabin(wh_coll, root)
    objs += build_console(wh_coll, root)
    objs += build_props(wh_coll, root)
    helm_ob = build_helm(wh_coll, root, objs)
    objs += build_bow(wh_coll, root)
    # de-duplicate while keeping order
    seen = set(); all_objs = []
    for ob in objs:
        if ob.name not in seen:
            seen.add(ob.name); all_objs.append(ob)

    tris = tri_count(all_objs)
    print("[build] modules: %d  (mesh tris: %d)  materials: %d" % (len(all_objs), tris, len(MATS)))
    print("[build] HELM: loc=%s rot_euler(rad)=%s parent=%s" % (tuple(round(v, 4) for v in helm_ob.location), tuple(round(v, 5) for v in helm_ob.rotation_euler), helm_ob.parent.name if helm_ob.parent else None))
    # quick local bounds of HELM geometry
    xs = [v.co.x for v in helm_ob.data.vertices]; ys = [v.co.y for v in helm_ob.data.vertices]; zs = [v.co.z for v in helm_ob.data.vertices]
    print("[build] HELM local bbox: x %.3f..%.3f  y %.3f..%.3f  z %.3f..%.3f" % (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)))

    if not SKIP_EXPORT:
        export_glb(wh_coll)
        print("[build] exported %s (%.2f MB) in %.1fs" % (GLB_PATH, os.path.getsize(GLB_PATH) / 1e6, time.time() - t0))

    if NO_RENDER:
        print("[build] --no-render: done in %.1fs" % (time.time() - t0))
        return

    if arg_value("--dbg-hide", None):
        for pref in arg_value("--dbg-hide").split(","):
            for ob in bpy.data.objects:
                if ob.name.startswith(pref):
                    ob.hide_render = True
                    print("[dbg] hidden", ob.name)
    # ---------------------------------------------------------------- previews ----
    PV.setup_world(rt=RT)
    if not arg_flag("--dbg-no-pv"):
        PV.build_preview_world(pv_coll)
    if not arg_flag("--dbg-no-lights"):
        PV.setup_lighting(pv_coll, rt=RT)
    cams = PV.setup_cameras(pv_coll)

    def render_view(cam_key, out_path, rx, ry, samples, exposure=0.30, look="AgX - Medium High Contrast"):
        PV.configure_render(rx, ry, samples, exposure=exposure, look=look)
        sc.camera = cams[cam_key]
        sc.render.filepath = out_path
        t1 = time.time()
        bpy.ops.render.render(write_still=True)
        print("[render] %s -> %s (%dx%d, %d spp) in %.1fs" % (cam_key, out_path, rx, ry, samples, time.time() - t1))

    if VIEW == "debug_topthing":
        render_view("topthing", os.path.join(HERE, "_wip_topthing.png"), 720, 450, 12, exposure=0.12)
        return
    if VIEW == "debug_up":
        render_view("up", os.path.join(HERE, "_wip_up.png"), 800, 500, 16, exposure=0.12)
        return
    if RT:
        render_view("main", RT_OUT, 1440, 900, 36, exposure=0.30)
    elif FAST:
        render_view("main", MAIN_OUT, 720, 450, SAMPLES, exposure=0.12)
        if VIEW in ("inside", "both", "all"):
            render_view("inside", os.path.join(HERE, "_wip_inside.png"), 900, 600, 20, exposure=0.20)
            render_view("rear", REAR_OUT, 800, 520, 20, exposure=0.20)
    else:
        if VIEW in ("main", "all"):
            render_view("main", MAIN_OUT, 1440, 900, SAMPLES, exposure=0.12)
        if VIEW in ("inside", "all"):
            render_view("inside", INSIDE_OUT, 1200, 800, 48, exposure=0.20)
            render_view("rear", REAR_OUT, 1000, 660, 40, exposure=0.20)
    print("[build] all done in %.1fs" % (time.time() - t0))


if __name__ == "__main__":
    main()
