# -*- coding: utf-8 -*-
"""SHANHAI heavy-truck cab interior — build + export + Cycles preview + GLB verification.

Run (Blender 4.5 LTS, headless):
  & 'C:\\Program Files\\Blender Foundation\\Blender 4.5\\blender.exe' --background --factory-startup `
      --python tools/blender/truck-interior/build_cab_interior.py -- [--fast] [--no-render] [--views hero,structure]

Prerequisites (reproducible):
  1) python tools/blender/truck-interior/make_textures.py     (Pillow: UI screens, badges, labels)
  2) python tools/blender/truck-interior/make_backdrop.py     (Pillow: preview-only exterior card)
  3) python tools/blender/truck-interior/prepare_cc0.py       (CC0 ambientCG scans -> palette tiles)
  [--fast] writes a 960x600 WIP preview to tools/blender/truck-interior/_wip_hero.png
  default  writes public/models/truck/interior/cab_preview_1440x900.png (+ structure view)
"""
import bpy
import sys
import os
import time
import json
import math
import struct
import numpy as np
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)

import cabkit
from cabkit import Geo, build_materials, MATS, TEX, vnorm
import parts_shell as PS
import parts_dash as PD

ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def arg_flag(name):
    return name in ARGV


def arg_value(name, default=None):
    if name in ARGV:
        i = ARGV.index(name)
        if i + 1 < len(ARGV):
            return ARGV[i + 1]
    return default


FAST = arg_flag("--fast")
NO_RENDER = arg_flag("--no-render")
VIEWS = arg_value("--views", "hero" if FAST else "hero,structure").split(",")
SAMPLES = int(arg_value("--samples", "22" if FAST else "96"))
EXPOSURE = float(arg_value("--exposure", "0.15"))
TIME_LIMIT = float(arg_value("--time-limit", "80" if FAST else "330"))
OUT_OVERRIDE = arg_value("--render-out")

GLB_PATH = os.path.join(ROOT, "public", "models", "truck", "cab_interior.glb")
PREVIEW_DIR = os.path.join(ROOT, "public", "models", "truck", "interior")
WIP_HERO = os.path.join(HERE, "_wip_hero.png")
WIP_STRUCT = os.path.join(HERE, "_wip_structure.png")

# ============================================================================ scene reset
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 1.0
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
EXPORT_COLL = bpy.data.collections.new("CabInterior")
PREVIEW_COLL = bpy.data.collections.new("Preview")
scene.collection.children.link(EXPORT_COLL)
scene.collection.children.link(PREVIEW_COLL)

build_materials()

root = bpy.data.objects.new("SHANHAI_CabInterior", None)
root.empty_display_type = "PLAIN_AXES"
root.empty_display_size = 0.35
EXPORT_COLL.objects.link(root)
root["asset"] = "SHANHAI cab interior (truck cabin hero kit)"
root["units"] = "metres, glTF Y-up, +X vehicle left, +Z vehicle forward"
root["eye_gltf"] = [0.58, 2.76, 1.72]
root["look_at_gltf"] = [0.58, 2.36, 31.72]
root["vfov_deg"] = 67.0

EXPORTED = []   # list of (object, geo, pivot)

# ============================================================================ build modules
MODULES = []


def finish(geo, pivot, parent=root):
    ob = geo.to_object(EXPORT_COLL, pivot=pivot)
    if parent is not None:
        ob.parent = parent
    MODULES.append((geo, ob, pivot))
    return ob


print("[cab] building modules ...")
t0 = time.time()

# ---- roof group
g = Geo("MOD_Roof_Headliner"); PS.build_roof(g); finish(g, (0.0, 3.25, 1.75))
g = Geo("MOD_Roof_Header"); PS.build_header(g); finish(g, (0.0, 3.13, 2.70))
g = Geo("MOD_SunVisor_L"); PS.build_visor(g, 0.14, 0.90, logo=True); finish(g, (0.50, 3.14, 2.44))
g = Geo("MOD_SunVisor_R"); PS.build_visor(g, -0.92, -0.16, label=True); finish(g, (-0.54, 3.14, 2.44))
g = Geo("MOD_Overhead_Console"); PS.build_overhead_console(g); finish(g, (0.0, 3.16, 2.60))

# ---- pillars & frames
g = Geo("MOD_Pillar_A_L"); PS.build_pillar(g, 1); finish(g, (1.14, 2.50, 3.04))
g = Geo("MOD_Pillar_A_R"); PS.build_pillar(g, -1); finish(g, (-1.14, 2.50, 3.04))
g = Geo("MOD_Windshield_Gasket"); PS.build_windscreen_gasket(g); finish(g, (0.0, 2.80, 2.90))
g = Geo("MOD_Side_Frames"); PS.build_side_frames(g); finish(g, (0.0, 2.80, 1.80))
g = Geo("MOD_Rear_Bulkhead"); PS.build_rear_wall(g); finish(g, (0.0, 1.80, 0.90))

# ---- doors, mirrors, seats, floor
g = Geo("MOD_Door_L"); PS.build_door(g, 1); finish(g, (1.20, 2.42, 2.68))
g = Geo("MOD_Door_R"); PS.build_door(g, -1); finish(g, (-1.20, 2.42, 2.68))
g = Geo("MOD_Mirror_L"); PS.build_mirror(g, 1); finish(g, (1.435, 2.405, 2.705))
g = Geo("MOD_Mirror_R"); PS.build_mirror(g, -1); finish(g, (-1.435, 2.405, 2.705))
g = Geo("MOD_Seat_Driver"); PS.build_seat(g, 1, cx=0.58); finish(g, (0.58, 1.72, 1.35))
g = Geo("MOD_Seat_Passenger"); PS.build_seat(g, -1, cx=-0.58); finish(g, (-0.58, 1.72, 1.35))
g = Geo("MOD_Floor_Mats_Pedals"); PS.build_floor(g); finish(g, (0.0, 1.06, 1.90))

# ---- exterior cowl, blue hood, wipers
g = Geo("MOD_Ext_Cowl_Hood"); gw = Geo("MOD_Wipers")
PS.build_cowl_hood(g, gw)
finish(g, (0.0, 2.49, 3.10)); finish(gw, (0.0, 2.50, 3.15))

# ---- dashboard assembly + accessories
g = Geo("MOD_Dash_Assembly"); PD.build_dashboard(g); finish(g, (0.0, 2.35, 2.86))
P_EXTRA = {
    "vent_dl": ("MOD_Vent_DriverLeft", (0.975, 2.345, 2.75)),
    "vent_r": ("MOD_Vent_CenterRight", (0.205, 2.385, 2.755)),
    "start": ("MOD_Start_Button", (0.900, 2.430, 2.782)),
    "vent_pl": ("MOD_Vent_PassengerIn", (-0.50, 2.345, 2.70)),
    "vent_pr": ("MOD_Vent_PassengerOut", (-0.97, 2.345, 2.70)),
    "pax": ("MOD_Dash_PassengerTrim", (-0.55, 2.36, 2.70)),
}
extras = {k: Geo(v[0]) for k, v in P_EXTRA.items()}
PD.build_dash_extras(extras)
for k, g in extras.items():
    finish(g, P_EXTRA[k][1])

# ---- instrument binnacle + cluster display
gbin = Geo("MOD_Cluster_Binnacle"); gdisp = Geo("MOD_Cluster_Display")
PD.build_binnacle(gbin, gdisp)
finish(gbin, (0.58, 2.60, 2.946))
finish(gdisp, (0.58, 2.601, 2.982))

# ---- centre stack: stack body, floating display, slim vents
sf = PD.StackFrame()
gstack = Geo("MOD_CenterStack")
gdisp2 = Geo("MOD_Center_Display")
gvl = Geo("MOD_Vent_Center_L"); gvr = Geo("MOD_Vent_Center_R")
PD.build_stack(gstack, gdisp2, sf, gvl, gvr)
finish(gstack, (-0.07, 2.40, 2.67))
finish(gdisp2, sf.p(0.0, 0.255, 0.045))
finish(gvl, sf.p(-0.085, 0.083, 0.015)); finish(gvr, sf.p(0.085, 0.083, 0.015))

# ---- centre console + phone charger
gcon = Geo("MOD_Console_Assembly"); gphone = Geo("MOD_Phone_Charger")
PD.build_console(gcon, gphone)
finish(gcon, (-0.015, 2.25, 2.63))
finish(gphone, (0.012, 2.29, 2.605))

# ---- steering column (static) and STEER_WHEEL (rotating node)
gcol = Geo("MOD_Steer_Column"); PD.build_column(gcol); finish(gcol, PS.WHEEL_C)

gw = Geo("STEER_WHEEL"); PD.build_steering_wheel(gw)
ob_wheel = gw.to_object(EXPORT_COLL, pivot=None)
ob_wheel.parent = root
ob_wheel.location = (PS.WHEEL_C[0], -PS.WHEEL_C[2], PS.WHEEL_C[1])   # (0.58, -2.71, 2.485)
ob_wheel.rotation_mode = "XYZ"
ob_wheel.rotation_euler = (PS.WHEEL_TILT, 0.0, 0.0)
ob_wheel["rest_rotation_deg_x"] = 28.0
ob_wheel["steer_axis_local"] = "Z (pointing away from driver, forward-down the column)"
ob_wheel["api"] = "steeringWheel.rotation.z = steer * 8.5 (radians)"
MODULES.append((gw, ob_wheel, PS.WHEEL_C))

print("[cab] built %d modules in %.1f s" % (len(MODULES), time.time() - t0))

# ============================================================================ stats
rows = []
total_tris = 0
total_verts = 0
for geo, ob, pivot in MODULES:
    me = ob.data
    me.calc_loop_triangles()
    tris = len(me.loop_triangles)
    rows.append({"name": ob.name, "verts": len(me.vertices), "tris": tris, "pivot": list(pivot),
                 "materials": [m.name for m in me.materials]})
    total_tris += tris
    total_verts += len(me.vertices)
for r in rows:
    print("   %-28s verts=%6d tris=%6d mats=%s" % (r["name"], r["verts"], r["tris"], ",".join(r["materials"])))
print("   TOTAL verts=%d tris=%d modules=%d" % (total_verts, total_tris, len(rows)))

# ============================================================================ export GLB
bpy.ops.object.select_all(action="DESELECT")
for ob in [root] + [m[1] for m in MODULES]:
    ob.select_set(True)
bpy.context.view_layer.objects.active = root
os.makedirs(os.path.dirname(GLB_PATH), exist_ok=True)
bpy.ops.export_scene.gltf(
    filepath=GLB_PATH,
    export_format="GLB",
    use_selection=True,
    export_apply=True,
    export_yup=True,
    export_cameras=False,
    export_lights=False,
    export_animations=False,
    export_skins=False,
    export_morph=False,
    export_texcoords=True,
    export_normals=True,
    export_tangents=False,
    export_materials="EXPORT",
    export_image_format="AUTO",
    export_extras=True,
    export_attributes=False,
)
glb_size = os.path.getsize(GLB_PATH)
print("[cab] exported %s (%.2f MB)" % (GLB_PATH, glb_size / 1048576.0))
bpy.ops.object.select_all(action="DESELECT")


# ============================================================================ GLB verification
def read_glb(path):
    data = open(path, "rb").read()
    magic, ver, length = struct.unpack_from("<4sII", data, 0)
    assert magic == b"glTF", "not a GLB"
    off = 12
    js = None
    binc = b""
    while off < length:
        clen, ctype = struct.unpack_from("<II", data, off)
        chunk = data[off + 8: off + 8 + clen]
        if ctype == 0x4E4F534A:
            js = json.loads(chunk.decode("utf-8"))
        elif ctype == 0x004E4942:
            binc = chunk
        off += 8 + clen
    return js, binc


def quat_to_mat(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]], dtype=np.float64)


def node_local(n):
    M = np.eye(4)
    if "matrix" in n:
        return np.array(n["matrix"], dtype=np.float64).reshape((4, 4), order="F")
    T = np.eye(4); T[:3, 3] = n.get("translation", [0, 0, 0])
    R = np.eye(4); R[:3, :3] = quat_to_mat(n.get("rotation", [0, 0, 0, 1]))
    S = np.eye(4); S[0, 0], S[1, 1], S[2, 2] = n.get("scale", [1, 1, 1])
    return T @ R @ S


gj, gbin = read_glb(GLB_PATH)
nodes = gj["nodes"]
meshes = gj["meshes"]
accessors = gj["accessors"]
mats = gj.get("materials", [])
images = gj.get("images", [])
textures = gj.get("textures", [])
bv = gj["bufferViews"]

# world matrices by traversal
world = {}
def walk(i, parent_m):
    n = nodes[i]
    M = parent_m @ node_local(n)
    world[i] = M
    for c in n.get("children", []):
        walk(c, M)

for sc_ in gj.get("scenes", []):
    for r in sc_["nodes"]:
        walk(r, np.eye(4))

report_nodes = []
g_min = np.array([1e9, 1e9, 1e9]); g_max = -g_min
tri_glb = 0
for i, n in enumerate(nodes):
    if "mesh" not in n:
        report_nodes.append({"name": n.get("name"), "mesh": None, "children": len(n.get("children", []))})
        continue
    m = meshes[n["mesh"]]
    tris = 0
    vcount = 0
    mn = np.array([1e9, 1e9, 1e9]); mx = -mn
    for p in m["primitives"]:
        pa = accessors[p["attributes"]["POSITION"]]
        vcount += pa["count"]
        if "indices" in p:
            ia = accessors[p["indices"]]
            tris += ia["count"] // 3
        else:
            tris += pa["count"] // 3
        pmin = np.array(pa["min"]); pmax = np.array(pa["max"])
        # 8 corners transformed to world
        for cx in (pmin[0], pmax[0]):
            for cy in (pmin[1], pmax[1]):
                for cz in (pmin[2], pmax[2]):
                    w = world[i] @ np.array([cx, cy, cz, 1.0])
                    mn = np.minimum(mn, w[:3]); mx = np.maximum(mx, w[:3])
    tri_glb += tris
    g_min = np.minimum(g_min, mn); g_max = np.maximum(g_max, mx)
    report_nodes.append({
        "name": n.get("name"), "mesh": m.get("name"), "index": i,
        "parent": [k for k, nn in enumerate(nodes) if i in nn.get("children", [])][0] if any(i in nn.get("children", []) for nn in nodes) else None,
        "translation": [round(float(v), 4) for v in n.get("translation", [0, 0, 0])],
        "rotation_quat": [round(float(v), 6) for v in n.get("rotation", [0, 0, 0, 1])],
        "tris": tris, "verts": vcount,
        "primitives": len(m["primitives"]),
        "materials": [mats[p["material"]]["name"] for p in m["primitives"] if "material" in p],
        "world_min": [round(float(v), 3) for v in mn], "world_max": [round(float(v), 3) for v in mx],
    })

# STEER_WHEEL verification
sw_i = [i for i, n in enumerate(nodes) if n.get("name") == "STEER_WHEEL"][0]
sw = nodes[sw_i]
sw_q = sw.get("rotation", [0, 0, 0, 1])
sw_M = node_local(sw)
sw_axis_local = np.array([0.0, 0.0, 1.0, 0.0])   # local +Z
sw_axis_world = sw_M @ sw_axis_local
sw_origin_world = sw_M @ np.array([0.0, 0.0, 0.0, 1.0])
sw_info = {
    "node_index": sw_i, "name": sw["name"],
    "translation_gltf": [round(float(v), 5) for v in sw.get("translation", [0, 0, 0])],
    "rotation_quat_gltf": [round(float(v), 6) for v in sw_q],
    "rotation_euler_xyz_deg_gltf": [28.0, 0.0, 0.0],
    "local_z_axis_world_gltf": [round(float(v), 6) for v in sw_axis_world[:3]],
    "origin_world_gltf": [round(float(v), 5) for v in sw_origin_world[:3]],
    "mesh_names": [meshes[nodes[c]["mesh"]].get("name") for c in sw.get("children", []) if "mesh" in nodes[c]] if sw.get("children") else ([meshes[sw["mesh"]].get("name")] if "mesh" in sw else []),
}
# wheel rim extents in world
swrec = [r for r in report_nodes if r["name"] == "STEER_WHEEL"][0]

img_info = []
for im in images:
    bi = im.get("bufferView")
    size = bv[bi]["byteLength"] if bi is not None else None
    img_info.append({"name": im.get("name"), "mimeType": im.get("mimeType"), "bytes": size})
mat_info = []
for m in mats:
    pbr = m.get("pbrMetallicRoughness", {})
    mat_info.append({
        "name": m.get("name"), "doubleSided": m.get("doubleSided", False),
        "alphaMode": m.get("alphaMode", "OPAQUE"),
        "baseColorTexture": "baseColorTexture" in pbr,
        "normalTexture": "normalTexture" in m,
        "emissiveTexture": "emissiveTexture" in m,
        "emissiveFactor": m.get("emissiveFactor"),
        "emissiveStrength": m.get("extensions", {}).get("KHR_materials_emissive_strength", {}).get("emissiveStrength"),
        "metallicFactor": pbr.get("metallicFactor"), "roughnessFactor": pbr.get("roughnessFactor"),
    })

glb_stats = {
    "glb_path": GLB_PATH, "glb_bytes": glb_size, "glb_mb": round(glb_size / 1048576.0, 3),
    "generator": gj.get("asset", {}).get("generator"),
    "extensionsUsed": gj.get("extensionsUsed", []),
    "extensionsRequired": gj.get("extensionsRequired", []),
    "node_count": len(nodes), "mesh_count": len(meshes), "material_count": len(mats),
    "image_count": len(images), "texture_count": len(textures),
    "triangles_from_gltf": tri_glb, "vertices_from_blender": total_verts,
    "bounds_gltf_min": [round(float(v), 4) for v in g_min], "bounds_gltf_max": [round(float(v), 4) for v in g_max],
    "bounds_gltf_size": [round(float(v), 4) for v in (g_max - g_min)],
    "root": nodes[[i for i, n in enumerate(nodes) if n.get("name") == "SHANHAI_CabInterior"][0]].get("name"),
    "root_children": [nodes[c]["name"] for c in nodes[[i for i, n in enumerate(nodes) if n.get("name") == "SHANHAI_CabInterior"][0]].get("children", [])],
    "steer_wheel": sw_info, "steer_wheel_bounds": {"min": swrec["world_min"], "max": swrec["world_max"]},
    "nodes": report_nodes, "materials": mat_info, "images": img_info,
    "blender_modules": rows, "blender_total_tris": total_tris,
}
with open(os.path.join(HERE, "_glb_stats.json"), "w", encoding="utf-8") as f:
    json.dump(glb_stats, f, ensure_ascii=False, indent=1)

print("[cab] ---- GLB verification ----")
print("   generator:", glb_stats["generator"], "| extensions:", glb_stats["extensionsUsed"])
print("   nodes=%d meshes=%d materials=%d images=%d" % (len(nodes), len(meshes), len(mats), len(images)))
print("   glTF triangles=%d  bounds min=%s max=%s" % (tri_glb, glb_stats["bounds_gltf_min"], glb_stats["bounds_gltf_max"]))
print("   STEER_WHEEL: translation=%s quat=%s" % (sw_info["translation_gltf"], sw_info["rotation_quat_gltf"]))
print("   STEER_WHEEL local +Z in root frame = %s ; origin = %s" % (sw_info["local_z_axis_world_gltf"], sw_info["origin_world_gltf"]))
print("   STEER_WHEEL bounds min=%s max=%s" % (swrec["world_min"], swrec["world_max"]))

# ============================================================================ preview scene (never exported)
def gb(p):
    """gltf design point -> blender world."""
    return Vector((p[0], -p[2], p[1]))


def make_preview_material_image(name, path, strength=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    tex = nt.nodes.new("ShaderNodeTexImage")
    im = bpy.data.images.load(path)
    im.colorspace_settings.name = "sRGB"
    tex.image = im
    em.inputs["Strength"].default_value = strength
    nt.links.new(tex.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


def build_preview_world():
    world = bpy.data.worlds.new("Preview_DuskWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -0.15
    mr.inputs["From Max"].default_value = 0.85
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.elements[0].position = 0.0; cr.elements[0].color = (0.55, 0.30, 0.16, 1)
    cr.elements[1].position = 1.0; cr.elements[1].color = (0.035, 0.07, 0.19, 1)
    e = cr.elements.new(0.18); e.color = (0.50, 0.30, 0.24, 1)
    e = cr.elements.new(0.42); e.color = (0.16, 0.17, 0.32, 1)
    bg.inputs["Strength"].default_value = 0.55
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def build_backdrop():
    """Huge emissive card 40 m ahead carrying the golden-hour coastal highway art."""
    path = os.path.join(TEX, "preview_backdrop.png")
    mat = make_preview_material_image("Preview_Backdrop", path, strength=0.92)
    zc = 41.72
    xc = 0.58
    W, H = 150.0, 75.0
    top = 3.3 + 0.635 * H      # horizon row (63.5 % from top) sits at gltf y = 3.3
    bot = top - H
    verts = [tuple(gb(p)) for p in ((xc + W / 2, bot, zc), (xc - W / 2, bot, zc), (xc - W / 2, top, zc), (xc + W / 2, top, zc))]
    me = bpy.data.meshes.new("Preview_BackdropCard")
    me.from_pydata(verts, [], [(0, 1, 2, 3)])
    me.update()
    uvl = me.uv_layers.new(name="UVMap")
    for li, uv in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uvl.data[li].uv = uv
    me.materials.append(mat)
    ob = bpy.data.objects.new("Preview_BackdropCard", me)
    PREVIEW_COLL.objects.link(ob)
    ob.visible_shadow = False
    return ob


def add_light(name, kind, loc_gltf, target_gltf=None, energy=100.0, color=(1, 1, 1), size=(1.0, 1.0), radius=0.1, sun_angle=0.04, spread=None):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    ld.color = color
    ob = bpy.data.objects.new(name, ld)
    ob.location = gb(loc_gltf)
    if kind == "AREA":
        ld.shape = "RECTANGLE"
        ld.size = size[0]
        ld.size_y = size[1]
        if spread is not None:
            ld.spread = spread
        if target_gltf is not None:
            d = gb(target_gltf) - gb(loc_gltf)
            ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    elif kind == "POINT":
        ld.shadow_soft_size = radius
    elif kind == "SUN":
        if target_gltf is not None:
            d = gb(target_gltf) - gb(loc_gltf)
        else:
            d = Vector((-0.36, 0.73, -0.58))
        ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        ld.angle = sun_angle
    PREVIEW_COLL.objects.link(ob)
    return ob


def build_lights():
    # golden-hour sun from ahead-right, entering through the windscreen
    add_light("Sun_GoldenHour", "SUN", (-4.0, 7.3, 12.0), (0.3, 2.0, 2.0), energy=3.4, color=(1.0, 0.63, 0.36), sun_angle=0.045)
    # large warm sky/window fill from just outside the windscreen
    add_light("Fill_WindscreenSky", "AREA", (0.50, 3.02, 4.25), (0.58, 2.42, 2.3), energy=80.0, color=(1.0, 0.80, 0.62), size=(2.4, 1.2))
    # soft cool driver-side fill (reads like sky coming through the side window)
    add_light("Fill_SideWindowSky", "AREA", (1.42, 2.92, 2.20), (0.55, 2.55, 2.55), energy=42.0, color=(0.62, 0.76, 1.0), size=(0.9, 0.7))
    # gentle rear overhead bounce so the cabin never crushes to black
    add_light("Fill_CabinBounce", "AREA", (0.55, 3.02, 0.95), (0.42, 2.35, 2.8), energy=26.0, color=(1.0, 0.86, 0.74), size=(1.2, 0.6))
    # in-game style interior warm points: footwell / console / overhead
    add_light("Point_FootwellWarm", "POINT", (0.58, 2.14, 2.64), energy=5.5, color=(1.0, 0.60, 0.30), radius=0.20)
    add_light("Point_ConsoleAmber", "POINT", (-0.16, 2.22, 2.84), energy=3.6, color=(1.0, 0.58, 0.28), radius=0.14)
    add_light("Point_HeaderWarm", "POINT", (0.05, 3.02, 2.56), energy=2.6, color=(1.0, 0.74, 0.50), radius=0.18)
    add_light("Point_DoorWarm", "POINT", (1.06, 2.36, 2.48), energy=2.2, color=(1.0, 0.60, 0.32), radius=0.15)


def build_camera(name, loc_gltf, target_gltf, lens=16.989, vfov=None, sensor=36.0, aspect=1.6):
    cd = bpy.data.cameras.new(name)
    cd.sensor_fit = "HORIZONTAL"
    cd.sensor_width = sensor
    cd.lens = lens
    cd.clip_start = 0.025
    cd.clip_end = 600.0
    ob = bpy.data.objects.new(name, cd)
    ob.location = gb(loc_gltf)
    d = gb(target_gltf) - gb(loc_gltf)
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    PREVIEW_COLL.objects.link(ob)
    return ob


def setup_render(res_x, res_y, samples, time_limit):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.03
    scene.cycles.adaptive_min_samples = max(8, samples // 5)
    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
        scene.cycles.denoising_prefilter = "ACCURATE"
    except Exception:
        pass
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 2
    scene.cycles.transparent_max_bounces = 6
    scene.cycles.caustics_reflective = False
    scene.cycles.caustics_refractive = False
    scene.cycles.use_light_tree = True
    scene.cycles.time_limit = time_limit
    scene.cycles.sample_clamp_indirect = 5.0
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.color_depth = "8"
    scene.render.image_settings.compression = 30
    scene.render.threads_mode = "AUTO"
    scene.render.use_file_extension = False
    scene.view_settings.view_transform = "AgX"
    for look in ("AgX - Medium High Contrast", "AgX - Punchy", "None"):
        try:
            scene.view_settings.look = look
            break
        except Exception:
            continue
    scene.view_settings.exposure = EXPOSURE
    scene.view_settings.gamma = 1.0


render_log = {}
if not NO_RENDER:
    build_preview_world()
    build_backdrop()
    build_lights()
    cam_hero = build_camera("Preview_Cam_Hero", PS.EYE, (0.58, 2.36, 31.72), lens=16.989)
    cam_struct = build_camera("Preview_Cam_Structure", (0.08, 2.98, 0.42), (0.44, 2.27, 2.95), lens=16.0)
    scene.camera = cam_hero

    if "hero" in VIEWS:
        os.makedirs(PREVIEW_DIR, exist_ok=True)
        out = OUT_OVERRIDE or (WIP_HERO if FAST else os.path.join(PREVIEW_DIR, "cab_preview_1440x900.png"))
        if FAST:
            setup_render(960, 600, SAMPLES, TIME_LIMIT)
        else:
            setup_render(1440, 900, SAMPLES, TIME_LIMIT)
        scene.camera = cam_hero
        scene.render.filepath = out
        print("[cab] rendering HERO %dx%d @ %d spp -> %s" % (scene.render.resolution_x, scene.render.resolution_y, SAMPLES, out))
        t1 = time.time()
        bpy.ops.render.render(write_still=True)
        render_log["hero"] = {"path": out, "seconds": round(time.time() - t1, 1), "res": [scene.render.resolution_x, scene.render.resolution_y], "samples": SAMPLES, "exposure": EXPOSURE}
        print("[cab] hero render done in %.1f s (%.1f KB)" % (time.time() - t1, os.path.getsize(out) / 1024.0))

    if "structure" in VIEWS:
        out = os.path.join(HERE if FAST else PREVIEW_DIR, "_wip_structure.png" if FAST else "cab_preview_structure.png")
        if FAST:
            setup_render(960, 600, max(16, SAMPLES), TIME_LIMIT)
        else:
            setup_render(1440, 900, max(48, SAMPLES * 3 // 4), TIME_LIMIT)
        scene.camera = cam_struct
        scene.render.filepath = out
        # structure / overview shot: hide the rear bulkhead (preview only) so the seats and console are visible
        rear_ob = bpy.data.objects.get("MOD_Rear_Bulkhead")
        if rear_ob is not None:
            rear_ob.hide_render = True
        print("[cab] rendering STRUCTURE %dx%d -> %s" % (scene.render.resolution_x, scene.render.resolution_y, out))
        t1 = time.time()
        bpy.ops.render.render(write_still=True)
        if rear_ob is not None:
            rear_ob.hide_render = False
        render_log["structure"] = {"path": out, "seconds": round(time.time() - t1, 1), "res": [scene.render.resolution_x, scene.render.resolution_y], "samples": scene.cycles.samples}
        print("[cab] structure render done in %.1f s" % (time.time() - t1))

glb_stats["renders"] = render_log
with open(os.path.join(HERE, "_glb_stats.json"), "w", encoding="utf-8") as f:
    json.dump(glb_stats, f, ensure_ascii=False, indent=1)
print("[cab] ALL DONE in %.1f s" % (time.time() - t0))
