#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
build_truck_exterior.py — 《山海之间》重卡外观（牵引车 tractor + 冷藏半挂 trailer）总装 / 导出 / Cycles 预览

用法（先跑 generate_textures.py 生成 tex/）:
  "C:\\Program Files\\Blender Foundation\\Blender 4.5\\blender.exe" --background --factory-startup ^
      --python tools/blender/truck-exterior/build_truck_exterior.py -- [options]

Options (after "--"):
  --no-render           只构建 + 导出 GLB + 统计，不渲染
  --fast                快速 WIP 预览（960x600, 24 spp，输出到 _wip/）
  --shots a,b,c         只渲染指定镜头: tractor, trailer, truck, truck_rear, tractor_rear
  --samples N           最终预览采样数（默认 48）
  --res WxH             最终预览分辨率（默认 1440x900）
  --export-only         等价于 --no-render
  --no-export           只渲染（复用已建场景，仅调试用）

输出:
  public/models/truck/tractor.glb, trailer.glb
  public/models/truck/exterior/{tractor,trailer,truck}_preview.png (+ truck_rear_preview.png)
  tools/blender/truck-exterior/build_stats.json
"""
import os
import sys
import json
import time
import struct
import math
from math import radians, pi

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import bpy
from mathutils import Vector, Matrix

import truck_common as tc
from truck_common import MB, mb_to_object, build_materials, TEX_DIR, OUT_DIR, EXTERIOR_DIR, tri_count, get_mat
from truck_tractor import build_tractor, CAB_STATIONS
from truck_trailer import build_trailer, TRAILER_WHEEL_Y, TRAILER_WHEEL_R, TRAILER_WHEEL_X
from truck_wheels import build_wheel_mb

WIP_DIR = os.path.join(HERE, "_wip")
os.makedirs(WIP_DIR, exist_ok=True)
os.makedirs(EXTERIOR_DIR, exist_ok=True)

T_START = time.time()
ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def arg_flag(name):
    return name in ARGV


def arg_value(name, default=None):
    if name in ARGV:
        i = ARGV.index(name)
        return ARGV[i + 1] if i + 1 < len(ARGV) else default
    return default


NO_RENDER = arg_flag("--no-render") or arg_flag("--export-only")
FAST = arg_flag("--fast")
SAMPLES = int(arg_value("--samples", 24 if FAST else 48))
RES = arg_value("--res", "960x600" if FAST else "1440x900")
RES_X, RES_Y = (int(x) for x in RES.lower().split("x"))
SHOTS = arg_value("--shots", "tractor,trailer,truck,truck_rear" if not FAST else "truck")
SHOT_LIST = [s.strip() for s in SHOTS.split(",") if s.strip()]

# Preview-only world: Poly Haven sunset HDRI (CC0) — not part of the exported GLB
WORLD_HDRI = arg_value("--hdri", "belfast_sunset_puresky_1k.hdr")
WORLD_STRENGTH = float(arg_value("--world-strength", 0.58))
WORLD_ROT_Z = float(arg_value("--world-rot", 3.14))

# ----------------------------------------------------------------------------
# wheel node definitions (Blender coords: x, y, z)  [glTF: x, z, -y]
# ----------------------------------------------------------------------------
TRACTOR_WHEELS = [
    # name, x, y, z, R, tire_w, dual, side, group
    ("WHEEL_steer_L", 1.09, -1.80, 0.52, 0.52, 0.30, False, "L", "steer"),
    ("WHEEL_steer_R", -1.09, -1.80, 0.52, 0.52, 0.30, False, "R", "steer"),
    ("WHEEL_drive_L1", 1.07, 1.00, 0.52, 0.52, 0.265, True, "L", "drive"),
    ("WHEEL_drive_R1", -1.07, 1.00, 0.52, 0.52, 0.265, True, "R", "drive"),
    ("WHEEL_drive_L2", 1.07, 2.10, 0.52, 0.52, 0.265, True, "L", "drive"),
    ("WHEEL_drive_R2", -1.07, 2.10, 0.52, 0.52, 0.265, True, "R", "drive"),
]
TRAILER_WHEELS = []
for i, yy in enumerate(TRAILER_WHEEL_Y):
    TRAILER_WHEELS.append(("WHEEL_trailer_L%d" % (i + 1), TRAILER_WHEEL_X, yy, -0.86, 0.50, 0.265, True, "L", "trailer"))
    TRAILER_WHEELS.append(("WHEEL_trailer_R%d" % (i + 1), -TRAILER_WHEEL_X, yy, -0.86, 0.50, 0.265, True, "R", "trailer"))


# ============================================================================
# scene / build
# ============================================================================
def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1.0
    return scene


def new_collection(name, parent=None):
    c = bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(c)
    return c


def build_all():
    scene = reset_scene()
    build_materials()
    col_tractor = new_collection("Tractor_Export")
    col_trailer = new_collection("Trailer_Export")
    col_preview = new_collection("Preview")

    # roots
    root_t = bpy.data.objects.new("tractor", None)
    root_t.empty_display_type = 'PLAIN_AXES'
    root_t.empty_display_size = 0.6
    col_tractor.objects.link(root_t)
    root_r = bpy.data.objects.new("trailer", None)
    root_r.empty_display_type = 'PLAIN_AXES'
    root_r.empty_display_size = 0.6
    col_trailer.objects.link(root_r)

    # ---------------- static tractor ----------------
    mb_t = {}
    build_tractor(mb_t)
    for name, mb in mb_t.items():
        ob = mb_to_object(mb, col_tractor, sharp_angle=38.0)
        ob.parent = root_t
    # ---------------- static trailer ----------------
    mb_r = {}
    build_trailer(mb_r)
    for name, mb in mb_r.items():
        ob = mb_to_object(mb, col_trailer, sharp_angle=38.0)
        ob.parent = root_r

    # ---------------- wheels (shared mesh data per kind/side) ----------------
    wheel_objs = {}

    def make_wheels(defs, col, root):
        cache = {}
        for (name, x, y, z, R, tw, dual, side, grp) in defs:
            key = (grp, side, R, tw, dual)
            if key not in cache:
                tmpname = "_mesh_" + key[0] + "_" + key[1]
                mb = build_wheel_mb(tmpname, R=R, tire_w=tw, dual=dual, side=side, decal=True)
                ob = mb_to_object(mb, col, sharp_angle=42.0)
                ob.name = name
                ob.data.name = "mesh_" + key[0] + "_" + key[1]
                cache[key] = ob
            else:
                src = cache[key]
                ob = bpy.data.objects.new(name, src.data)
                col.objects.link(ob)
            ob.location = (x, y, z)
            ob.parent = root
            wheel_objs[name] = (ob, (x, y, z))
        return cache

    make_wheels(TRACTOR_WHEELS, col_tractor, root_t)
    make_wheels(TRAILER_WHEELS, col_trailer, root_r)

    return dict(scene=scene, root_t=root_t, root_r=root_r, col_tractor=col_tractor,
                col_trailer=col_trailer, col_preview=col_preview, wheel_objs=wheel_objs)


# ============================================================================
# GLB export + JSON patch (alphaMode MASK) + stats
# ============================================================================
def read_glb(path):
    with open(path, "rb") as f:
        data = f.read()
    magic, version, length = struct.unpack("<III", data[:12])
    assert magic == 0x46546C67, "not a GLB"
    off = 12
    chunks = []
    while off < length:
        clen, ctype = struct.unpack("<II", data[off:off + 8])
        chunks.append((ctype, data[off + 8:off + 8 + clen]))
        off += 8 + clen
    j = json.loads(chunks[0][1].decode("utf-8"))
    bin_chunk = chunks[1][1] if len(chunks) > 1 else b""
    return j, bin_chunk, data


def write_glb(path, j, bin_chunk):
    jb = json.dumps(j, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    jb += b" " * ((4 - len(jb) % 4) % 4)
    bb = bin_chunk + b"\x00" * ((4 - len(bin_chunk) % 4) % 4)
    total = 12 + 8 + len(jb) + (8 + len(bb) if bb else 0)
    with open(path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, total))
        f.write(struct.pack("<II", len(jb), 0x4E4F534A))
        f.write(jb)
        if bb:
            f.write(struct.pack("<II", len(bb), 0x004E4942))
            f.write(bb)


def export_vehicle(root, path, extra_meta):
    objs = [root] + list(root.children_recursive)
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = root
    bpy.ops.export_scene.gltf(
        filepath=path, export_format='GLB', use_selection=True, export_apply=True, export_yup=True,
        export_texcoords=True, export_normals=True, export_tangents=False,
        export_materials='EXPORT', export_image_format='AUTO', export_jpeg_quality=90,
        export_cameras=False, export_lights=False, export_animations=False, export_skins=False,
        export_morph=False, export_extras=False, export_draco_mesh_compression_enable=False,
        export_vertex_color='NONE',
    )
    # patch alpha modes + asset extras
    j, bin_chunk, _ = read_glb(path)
    for m in j.get("materials", []):
        if m.get("name") in tc.MASK_MATERIALS:
            m["alphaMode"] = "MASK"
            m["alphaCutoff"] = 0.35
            m.pop("doubleSided", None)
    j.setdefault("asset", {})["extras"] = extra_meta
    write_glb(path, j, bin_chunk)
    return os.path.getsize(path)


# ============================================================================
# Preview scene: world, ground, lights, camera
# ============================================================================
def make_preview_material(name, base, roughness=0.7, metallic=0.0, noise_scale=1.0, bump=0.0, emission=None):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*base, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if noise_scale > 0:
        tex = nt.nodes.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = noise_scale
        tex.inputs["Detail"].default_value = 6.0
        tex.inputs["Roughness"].default_value = 0.62
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.32
        ramp.color_ramp.elements[1].position = 0.72
        lo = tuple(c * 0.72 for c in base)
        hi = tuple(min(1.0, c * 1.22 + 0.008) for c in base)
        ramp.color_ramp.elements[0].color = (*lo, 1.0)
        ramp.color_ramp.elements[1].color = (*hi, 1.0)
        nt.links.new(tex.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
        if bump > 0:
            bmp = nt.nodes.new("ShaderNodeBump")
            bmp.inputs["Strength"].default_value = bump
            bmp.inputs["Distance"].default_value = 0.02
            tex2 = nt.nodes.new("ShaderNodeTexNoise")
            tex2.inputs["Scale"].default_value = noise_scale * 14.0
            tex2.inputs["Detail"].default_value = 8.0
            nt.links.new(tex2.outputs["Fac"], bmp.inputs["Height"])
            nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def load_tex(path, non_color=False):
    img = bpy.data.images.load(path, check_existing=True)
    if non_color:
        try:
            img.colorspace_settings.name = 'Non-Color'
        except Exception:
            pass
    return img


def make_asphalt_material():
    """Preview-only ground material: ambientCG Asphalt033 (CC0 1.0) colour + roughness maps."""
    mat = bpy.data.materials.new("PV_AsphaltCC0")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tcn = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.30, 0.30, 0.30)
    mp.inputs["Rotation"].default_value = (0.0, 0.0, 0.35)
    nt.links.new(tcn.outputs["Object"], mp.inputs["Vector"])
    cpath = os.path.join(TEX_DIR, "asphalt_cc0.jpg")
    rpath = os.path.join(TEX_DIR, "asphalt_cc0_rough.jpg")
    if not (os.path.exists(cpath) and os.path.exists(rpath)):
        bsdf.inputs["Base Color"].default_value = (0.05, 0.046, 0.042, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.62
        return mat
    ctex = nt.nodes.new("ShaderNodeTexImage")
    ctex.image = load_tex(cpath)
    nt.links.new(mp.outputs["Vector"], ctex.inputs["Vector"])
    rtex = nt.nodes.new("ShaderNodeTexImage")
    rtex.image = load_tex(rpath, non_color=True)
    nt.links.new(mp.outputs["Vector"], rtex.inputs["Vector"])
    nt.links.new(rtex.outputs["Color"], bsdf.inputs["Roughness"])
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.92
    hsv.inputs["Value"].default_value = 0.585
    nt.links.new(ctex.outputs["Color"], hsv.inputs["Color"])
    nt.links.new(hsv.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Specular IOR Level"].default_value = 0.42
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.20
    bmp.inputs["Distance"].default_value = 0.015
    nt.links.new(ctex.outputs["Color"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def build_world(scene, hdri_name="belfast_sunset_puresky_1k.hdr", strength=0.85, rot_z=0.0,
                tint=(1.10, 0.86, 0.72)):
    """HDRI dusk sky (Poly Haven, CC0) + warm tint; falls back to a procedural gradient when missing."""
    hpath = os.path.join(HERE, "tex_cc0", "hdri", hdri_name)
    w = bpy.data.worlds.new("PV_DuskWorld")
    w.use_nodes = True
    scene.world = w
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength
    if os.path.exists(hpath):
        tcn = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.vector_type = 'POINT'
        mp.inputs["Rotation"].default_value = (0.0, 0.0, rot_z)
        nt.links.new(tcn.outputs["Generated"], mp.inputs["Vector"])
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = bpy.data.images.load(hpath, check_existing=True)
        env.projection = 'EQUIRECTANGULAR'
        nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
        mix = nt.nodes.new("ShaderNodeMixRGB")
        mix.blend_type = 'MULTIPLY'
        mix.inputs["Fac"].default_value = 1.0
        mix.inputs["Color2"].default_value = (*tint, 1.0)
        nt.links.new(env.outputs["Color"], mix.inputs["Color1"])
        nt.links.new(mix.outputs["Color"], bg.inputs["Color"])
    else:
        bg.inputs["Color"].default_value = (0.55, 0.30, 0.18, 1.0)
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def build_preview_scene(ctx):
    scene = ctx["scene"]
    pcol = ctx["col_preview"]

    # ---- ground (large asphalt plane, CC0 texture) ---------------------------
    ground = None
    gm = 320.0
    gverts = [(-gm, -gm, 0.0), (gm, -gm, 0.0), (gm, gm, 0.0), (-gm, gm, 0.0)]
    gme = bpy.data.meshes.new("PV_Ground")
    gme.from_pydata(gverts, [], [(0, 1, 2, 3)])
    gme.update()
    gme.materials.append(make_asphalt_material())
    ground = bpy.data.objects.new("PV_Ground", gme)
    pcol.objects.link(ground)
    ctx["ground"] = ground

    # ---- road markings (shown only in the on-road shots) ----------------------
    mk_col = new_collection("Preview_RoadMarks", bpy.context.scene.collection)
    ctx["road_marks"] = []
    mark_mat = make_preview_material("PV_LineWhite", (0.64, 0.60, 0.52), roughness=0.52, noise_scale=2.0, bump=0.05)
    mark_mat2 = make_preview_material("PV_LineYellow", (0.72, 0.45, 0.07), roughness=0.52, noise_scale=2.0, bump=0.05)
    for (x, w, mat, name) in ((2.20, 0.13, mark_mat, "LineL"), (-2.20, 0.13, mark_mat, "LineR"),
                              (2.42, 0.05, mark_mat2, "EdgeL"), (-2.42, 0.05, mark_mat2, "EdgeR")):
        y0, y1 = -70.0, 110.0
        me = bpy.data.meshes.new("PV_" + name)
        me.from_pydata([(x - w / 2, y0, 0.004), (x + w / 2, y0, 0.004), (x + w / 2, y1, 0.004), (x - w / 2, y1, 0.004)], [], [(0, 1, 2, 3)])
        me.update()
        me.materials.append(mat)
        ob = bpy.data.objects.new("PV_" + name, me)
        mk_col.objects.link(ob)
        ctx["road_marks"].append(ob)
    for k in range(24):
        y0 = -70 + k * 7.2
        me = bpy.data.meshes.new("PV_Dash%d" % k)
        me.from_pydata([(-4.42, y0, 0.004), (-4.28, y0, 0.004), (-4.28, y0 + 3.2, 0.004), (-4.42, y0 + 3.2, 0.004)], [], [(0, 1, 2, 3)])
        me.update()
        me.materials.append(mark_mat)
        ob = bpy.data.objects.new("PV_Dash%d" % k, me)
        mk_col.objects.link(ob)
        ctx["road_marks"].append(ob)

    # ---- world: Poly Haven sunset HDRI (CC0) ----------------------------------
    build_world(scene, hdri_name=WORLD_HDRI, strength=WORLD_STRENGTH, rot_z=WORLD_ROT_Z)

    # ---- lights ----------------------------------------------------------------
    lights = {}
    sun_d = bpy.data.lights.new("PV_Sun", 'SUN')
    sun_d.energy = 4.4
    sun_d.color = (1.0, 0.68, 0.44)
    sun_d.angle = radians(4.5)
    sun = bpy.data.objects.new("PV_Sun", sun_d)
    pcol.objects.link(sun)
    sun_src = Vector((9.0, -11.0, 6.2))
    sun.rotation_euler = (-sun_src).to_track_quat('-Z', 'Y').to_euler()
    lights["sun"] = sun

    def area(name, loc, target, energy, color, size, shape='DISK'):
        ld = bpy.data.lights.new(name, 'AREA')
        ld.energy = energy
        ld.color = color
        ld.shape = shape
        ld.size = size
        ob = bpy.data.objects.new(name, ld)
        pcol.objects.link(ob)
        ob.location = loc
        ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        return ob

    lights["fill"] = area("PV_Fill", (16.0, -13.0, 11.0), (0.0, 0.0, 1.6), 900.0, (0.76, 0.84, 1.0), 12.0)
    lights["bounce"] = area("PV_Bounce", (-9.0, -12.0, 2.0), (0.0, -1.0, 1.2), 260.0, (1.0, 0.62, 0.36), 7.0)
    lights["rim"] = area("PV_Rim", (-7.0, 15.0, 9.0), (0.0, 2.0, 2.2), 1300.0, (1.0, 0.78, 0.58), 9.0, 'RECTANGLE')
    ctx["lights"] = lights

    # ---- camera ----------------------------------------------------------------
    cam_d = bpy.data.cameras.new("PV_Camera")
    cam_d.lens = 48
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 1500.0
    cam = bpy.data.objects.new("PV_Camera", cam_d)
    pcol.objects.link(cam)
    scene.camera = cam
    ctx["cam"] = cam

    # ---- render settings -------------------------------------------------------
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = SAMPLES
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.03
    scene.cycles.adaptive_min_samples = 12
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = 'OPENIMAGEDENOISE'
    try:
        scene.cycles.denoising_prefilter = 'ACCURATE'
    except Exception:
        pass
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 4
    scene.cycles.transparent_max_bounces = 12
    scene.cycles.caustics_reflective = False
    scene.cycles.caustics_refractive = False
    scene.cycles.sample_clamp_indirect = 8.0
    scene.cycles.use_light_tree = True
    scene.cycles.film_exposure = 1.0
    scene.render.resolution_x = RES_X
    scene.render.resolution_y = RES_Y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.render.image_settings.color_depth = '8'
    scene.render.image_settings.compression = 30
    scene.render.film_transparent = False
    scene.render.use_persistent_data = False
    scene.render.threads_mode = 'AUTO'
    scene.view_settings.view_transform = 'AgX'
    for cand in ('AgX - Medium High Contrast', 'AgX - Punchy', 'Medium High Contrast'):
        try:
            scene.view_settings.look = cand
            print("[preview] colour look =", cand)
            break
        except Exception:
            continue
    else:
        print("[preview] colour look = default")
    scene.view_settings.exposure = 0.55
    return ctx


SHOT_CFG = {
    # name: cam loc, target, lens, trailer_loc(B), tractor_visible, trailer_visible, road_marks, sun_energy, fill, rim, bounce
    "tractor": dict(cam=(7.35, -10.3, 1.72), target=(-0.05, -0.42, 2.10), lens=53.0,
                    trailer=(0.0, 0.0, -1.36), tvis=True, rvis=False, road=False, sun=4.2, fill=620.0, rim=900.0, bounce=180.0, exposure=0.42),
    "trailer": dict(cam=(8.6, 20.4, 1.25), target=(0.40, 7.1, 1.55), lens=48.0, world_rot=1.57,
                    trailer=(0.0, 0.0, -1.36), tvis=False, rvis=True, road=False, sun=5.4, fill=820.0, rim=1100.0, bounce=220.0, exposure=0.46),
    "truck": dict(cam=(20.4, -15.2, 3.75), target=(0.05, 4.4, 2.32), lens=59.0,
                  trailer=(0.0, 1.05, 1.36), tvis=True, rvis=True, road=True, sun=5.6, fill=900.0, rim=1300.0, bounce=240.0, exposure=0.50),
    "truck_rear": dict(cam=(11.4, 21.8, 3.5), target=(0.0, 4.8, 1.95), lens=44.0,
                       trailer=(0.0, 1.05, 1.36), tvis=True, rvis=True, road=True, sun=5.4, fill=820.0, rim=1100.0, bounce=200.0, exposure=0.50),
    "tractor_rear": dict(cam=(5.6, 9.4, 2.1), target=(0.0, 0.2, 1.55), lens=52.0,
                         trailer=(0.0, 0.0, -1.36), tvis=True, rvis=False, road=False, sun=5.2, fill=700.0, rim=900.0, bounce=200.0, exposure=0.50),
    "tractor_front": dict(cam=(2.5, -9.9, 1.95), target=(0.0, -2.95, 2.12), lens=54.0,
                          trailer=(0.0, 0.0, -1.36), tvis=True, rvis=False, road=False, sun=5.2, fill=700.0, rim=900.0, bounce=200.0, exposure=0.50),
    "trailer_rear": dict(cam=(1.9, 17.4, 1.45), target=(0.0, 12.0, 1.38), lens=50.0, world_rot=1.57,
                         trailer=(0.0, 0.0, -1.36), tvis=False, rvis=True, road=False, sun=5.2, fill=760.0, rim=1000.0, bounce=200.0, exposure=0.46),
    "trailer_front": dict(cam=(4.4, -8.6, 1.78), target=(0.30, -0.35, 1.28), lens=52.0,
                          trailer=(0.0, 0.0, -1.36), tvis=False, rvis=True, road=False, sun=5.2, fill=760.0, rim=1000.0, bounce=200.0, exposure=0.40),
    "tractor_side": dict(cam=(10.8, -0.35, 1.55), target=(0.0, -0.35, 1.95), lens=52.0,
                         trailer=(0.0, 0.0, -1.36), tvis=True, rvis=False, road=False, sun=5.2, fill=700.0, rim=900.0, bounce=200.0, exposure=0.48),
    "tractor_side_R": dict(cam=(-10.8, -0.35, 1.55), target=(0.0, -0.35, 1.95), lens=52.0,
                           trailer=(0.0, 0.0, -1.36), tvis=True, rvis=False, road=False, sun=5.2, fill=700.0, rim=900.0, bounce=200.0, exposure=0.48),
}


def set_visibility(ctx, tvis, rvis, road):
    ctx["root_t"].hide_render = not tvis
    ctx["root_r"].hide_render = not rvis
    for ob in ctx["root_t"].children_recursive:
        ob.hide_render = not tvis
    for ob in ctx["root_r"].children_recursive:
        ob.hide_render = not rvis
    for ob in ctx["road_marks"]:
        ob.hide_render = not road
    ctx["ground"].hide_render = False


def render_shot(ctx, name, out_path):
    cfg = SHOT_CFG[name]
    if arg_value("--override-cam") and name == "trailer":
        cfg = dict(cfg)
        cfg["cam"] = tuple(float(v) for v in arg_value("--override-cam").split(","))
        if arg_value("--override-target"):
            cfg["target"] = tuple(float(v) for v in arg_value("--override-target").split(","))
        if arg_value("--override-lens"):
            cfg["lens"] = float(arg_value("--override-lens"))
    scene = ctx["scene"]
    cam = ctx["cam"]
    cam.location = cfg["cam"]
    cam.rotation_euler = (Vector(cfg["target"]) - Vector(cfg["cam"])).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = cfg["lens"]
    ctx["root_r"].location = cfg["trailer"]
    set_visibility(ctx, cfg["tvis"], cfg["rvis"], cfg["road"])
    lights = ctx["lights"]
    lights["sun"].data.energy = cfg["sun"]
    lights["fill"].data.energy = cfg["fill"]
    lights["rim"].data.energy = cfg["rim"]
    lights["bounce"].data.energy = cfg["bounce"]
    scene.view_settings.exposure = cfg["exposure"]
    # optional per-shot HDRI rotation
    wrot = cfg.get("world_rot", WORLD_ROT_Z)
    if scene.world and scene.world.use_nodes:
        for nd in scene.world.node_tree.nodes:
            if nd.bl_idname == 'ShaderNodeMapping':
                nd.inputs["Rotation"].default_value[2] = wrot
    scene.render.filepath = out_path
    scene.render.resolution_x = RES_X
    scene.render.resolution_y = RES_Y
    scene.cycles.samples = SAMPLES
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print("[render] %-13s %dx%d %dspp -> %s  (%.1fs, %.1f KB)" % (
        name, RES_X, RES_Y, SAMPLES, out_path, time.time() - t0,
        os.path.getsize(out_path) / 1024.0 if os.path.exists(out_path) else 0))


# ============================================================================
# stats
# ============================================================================
def collect_build_stats(ctx):
    stats = {}
    for label, root in (("tractor", ctx["root_t"]), ("trailer", ctx["root_r"])):
        rows = []
        total = 0
        for ob in root.children_recursive:
            if ob.type != 'MESH':
                continue
            t = tri_count(ob)
            rows.append(dict(name=ob.name, tris=t, verts=len(ob.data.vertices), mats=[m.name for m in ob.data.materials if m]))
            total += t
        stats[label] = dict(objects=rows, total_tris=total, node_count=len(rows), wheel_nodes=[c.name for c in root.children if c.name.startswith("WHEEL_")])
    with open(os.path.join(HERE, "build_stats.json"), "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=1)
    return stats


# ============================================================================
def main():
    print("=" * 78)
    print("TRUCK EXTERIOR BUILD  --  SHANHAI LOGISTICS heavy tractor + reefer trailer")
    print("=" * 78)
    ctx = build_all()
    print("[build] objects built: %d (tractor) + %d (trailer) in %.1fs" % (
        len(ctx["col_tractor"].objects), len(ctx["col_trailer"].objects), time.time() - T_START))

    # ---- export GLBs (roots at origin) ----
    ctx["root_t"].location = (0, 0, 0)
    ctx["root_r"].location = (0, 0, 0)
    bpy.context.view_layer.update()
    glb_t = os.path.join(OUT_DIR, "tractor.glb")
    glb_r = os.path.join(OUT_DIR, "trailer.glb")
    size_t = export_vehicle(ctx["root_t"], glb_t, {"project": "山海之间", "asset": "tractor exterior", "brand": "SHANHAI LOGISTICS 山海物流",
                                                    "axes": "glTF Y-up, +Z front, +X left; metres; origin = ground under vehicle centre"})
    size_r = export_vehicle(ctx["root_r"], glb_r, {"project": "山海之间", "asset": "trailer exterior (SH-0427 reefer)",
                                                    "brand": "SHANHAI LOGISTICS 山海物流",
                                                    "axes": "glTF Y-up, +Z front, +X left; metres; origin = kingpin / fifth-wheel coupling point"})
    print("[export] tractor.glb %.2f MB | trailer.glb %.2f MB" % (size_t / 1048576.0, size_r / 1048576.0))
    stats = collect_build_stats(ctx)
    print("[stats] tractor tris=%d | trailer tris=%d" % (stats["tractor"]["total_tris"], stats["trailer"]["total_tris"]))
    for label in ("tractor", "trailer"):
        rows = sorted(stats[label]["objects"], key=lambda r: -r["tris"])
        print("   %s top nodes: %s" % (label, ", ".join("%s:%d" % (r["name"], r["tris"]) for r in rows[:8])))

    # ---- preview renders ----
    if not NO_RENDER:
        build_preview_scene(ctx)
        for name in SHOT_LIST:
            if name not in SHOT_CFG:
                print("!! unknown shot:", name)
                continue
            if FAST:
                out = os.path.join(WIP_DIR, name + "_fast.png")
            else:
                fname = {"tractor": "tractor_preview.png", "trailer": "trailer_preview.png", "truck": "truck_preview.png",
                         "truck_rear": "truck_rear_preview.png", "tractor_rear": "tractor_rear_preview.png",
                         "tractor_front": "tractor_front_preview.png", "trailer_rear": "trailer_rear_preview.png",
                         "trailer_front": "trailer_front_preview.png",
                         "tractor_side": "tractor_side_preview.png", "tractor_side_R": "tractor_side_R_preview.png"}[name]
                out = os.path.join(EXTERIOR_DIR, fname)
            render_shot(ctx, name, out)

    print("[done] total %.1fs" % (time.time() - T_START))


if __name__ == "__main__":
    main()
