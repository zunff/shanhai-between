# -*- coding: utf-8 -*-
"""
preview_scene.py - Cycles CPU preview scenes for the Jiangnan architecture kit.

Views:
  kit_overview        orthographic 10x6 catalog sheet of all 60 ARCH_* parts (labels added by label_overlays.py)
  street_from_canal   hero canal view: quay walls, 13 assembled houses, TeaHouse, 3-arch bridge, willow trees, pagoda
  roof_detail         close-up of the hero roof corner: 瓦当/滴水, 筒瓦垄, 翘角, 吻兽, 椽头 & 匾额
  houses_lineup       House_A..D + TeaHouse + Pagoda + DockGate on a stone plaza (labels added by label_overlays.py)

All preview-only geometry (water, ground, hills, bridge, willows) is built here or imported read-only from
public/models/vegetation/willow.glb; none of it is exported into the architecture GLBs.
"""
import json
import math
import os
import shutil
import sys
import time

import bpy
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
ROOT_DIR = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
ARCH_DIR = os.path.join(ROOT_DIR, "public", "models", "architecture")
PREV_DIR = os.path.join(ARCH_DIR, "previews")
RAW_DIR = os.path.join(ROOT_DIR, "artifacts", "arch_raw")
EXT_TEX = os.path.join(ROOT_DIR, "assets", "external", "textures")
HDRI = os.path.join(ROOT_DIR, "assets", "external", "hdr", "canal_afternoon_kloofendal_48d_partly_cloudy_puresky_4k.hdr")
WILLOW_GLB = os.path.join(ROOT_DIR, "public", "models", "vegetation", "willow.glb")
LABELS_JSON = os.path.join(HERE, "preview_labels.json")

from arch_core import (MB, V, T, RX, RY, RZ, S, basis, clamp, lerp, smoothstep, _n,
                       add_quad, add_box, add_box_local, add_beam, add_cylinder, add_lathe, add_ellipsoid,
                       add_torus, add_disc, sweep_path, roof_patch, roof_ridge_line, ridge_end_tail, eave_corner_up)
import arch_kit
import assemble_house as ah
from arch_parts import wall_plaster_mb, _coping_roof
from arch_props import wupeng_boat_mb, water_vat_mb, flower_pot_mb, bamboo_tray_mb, lantern_red_mb

TAU = math.tau
PI = math.pi


def gv(p):
    """glTF (x, y, z) -> Blender (x, -z, y)."""
    return Vector((p[0], -p[2], p[1]))


# =============================================================================
#  scene / render setup
# =============================================================================
def setup_cycles(scene, samples, res):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
        scene.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
        scene.cycles.denoising_prefilter = "ACCURATE"
    except Exception as exc:
        print("[preview] denoiser setup:", exc)
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.03
    scene.cycles.adaptive_min_samples = max(8, samples // 4)
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 4
    scene.cycles.transparent_max_bounces = 8
    scene.cycles.caustics_reflective = False
    scene.cycles.caustics_refractive = False
    rw, rh = [int(x) for x in res.lower().split("x")]
    scene.render.resolution_x = rw
    scene.render.resolution_y = rh
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.compression = 25
    scene.render.film_transparent = False
    scene.render.use_file_extension = True
    scene.render.threads_mode = "AUTO"
    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception as exc:
        print("[preview] color management fallback:", exc)
        try:
            scene.view_settings.view_transform = "Filmic"
        except Exception:
            pass
    scene.view_settings.exposure = 0.0
    return rw, rh


def setup_world(scene, rot_deg=0.0, light_strength=0.45, sky_strength=1.05):
    world = bpy.data.worlds.new("PreviewWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nodes, links = nt.nodes, nt.links
    bg = nodes.get("Background")
    out = nodes.get("World Output")
    env = nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(HDRI, check_existing=True)
    tc = nodes.new("ShaderNodeTexCoord")
    mp = nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value[2] = math.radians(rot_deg)
    links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    links.new(mp.outputs["Vector"], env.inputs["Vector"])
    bg.inputs["Strength"].default_value = light_strength
    links.new(env.outputs["Color"], bg.inputs["Color"])
    bg2 = nodes.new("ShaderNodeBackground")
    bg2.inputs["Strength"].default_value = sky_strength
    links.new(env.outputs["Color"], bg2.inputs["Color"])
    lp = nodes.new("ShaderNodeLightPath")
    mx = nodes.new("ShaderNodeMixShader")
    links.new(lp.outputs["Is Camera Ray"], mx.inputs["Fac"])
    links.new(bg.outputs["Background"], mx.inputs[1])
    links.new(bg2.outputs["Background"], mx.inputs[2])
    links.new(mx.outputs["Shader"], out.inputs["Surface"])
    return world


def add_sun(col, to_sun=(0.45, 0.55, 0.70), energy=4.2, color=(1.0, 0.80, 0.60), angle_deg=2.2, name="SunKey"):
    ld = bpy.data.lights.new(name, "SUN")
    ld.energy = energy
    ld.color = color
    ld.angle = math.radians(angle_deg)
    ob = bpy.data.objects.new(name, ld)
    col.objects.link(ob)
    ob.location = gv((to_sun[0] * 30, 2.0, to_sun[2] * 30))
    d = Vector((to_sun[0], to_sun[1], to_sun[2])).normalized()
    ob.rotation_euler = gv(d).to_track_quat("Z", "Y").to_euler()
    return ob


def add_area(col, pos, target, energy, size, color=(1.0, 0.95, 0.9), name="Fill"):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = energy
    ld.color = color
    ld.shape = "DISK"
    ld.size = size
    ob = bpy.data.objects.new(name, ld)
    col.objects.link(ob)
    ob.location = gv(pos)
    d = gv(target) - ob.location
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return ob


def make_camera(col, pos, target, lens=35.0, ortho_scale=None, name="PreviewCam"):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_width = 36.0
    cd.clip_start = 0.05
    cd.clip_end = 800.0
    ob = bpy.data.objects.new(name, cd)
    col.objects.link(ob)
    ob.location = gv(pos)
    d = gv(target) - ob.location
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cd.type = "ORTHO"
        cd.ortho_scale = ortho_scale
    bpy.context.scene.camera = ob
    return ob


# =============================================================================
#  realize helpers (preview copies; no welding needed)
# =============================================================================
def realize_mb(mb, mats, col, name=None):
    name = name or mb.name
    verts = [(x, -z, y) for (x, y, z) in mb.verts]
    faces = [tuple(reversed(f)) for f in mb.faces]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    order, seen = [], {}
    for m in mb.mats:
        if m not in seen:
            seen[m] = len(order)
            order.append(m)
    for m in order:
        mesh.materials.append(mats[m])
    if len(mesh.polygons):
        mesh.polygons.foreach_set("material_index", [seen[m] for m in mb.mats])
        mesh.polygons.foreach_set("use_smooth", [1 if s else 0 for s in mb.smooth])
        uvl = mesh.uv_layers.new(name="UVMap")
        flat = []
        for uvs in mb.uvs:
            for (u, v) in reversed(uvs):
                flat.append(float(u)); flat.append(float(v))
        uvl.data.foreach_set("uv", flat)
    mesh.update()
    ob = bpy.data.objects.new(name, mesh)
    col.objects.link(ob)
    return ob


def purge_collection(col):
    for ob in list(col.objects):
        data = ob.data
        bpy.data.objects.remove(ob, do_unlink=True)
        if data is not None and getattr(data, "users", 1) == 0:
            try:
                if isinstance(data, bpy.types.Mesh):
                    bpy.data.meshes.remove(data)
            except Exception:
                pass


# =============================================================================
#  preview-only materials
# =============================================================================
def tex_world_mat(name, img_rel, scale=0.35, rough=0.85, tint=(1, 1, 1), emission=None, noise_mix=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nodes, links = nt.nodes, nt.links
    b = nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    b.inputs["Base Color"].default_value = (*tint, 1.0)
    imgpath = img_rel if os.path.isabs(img_rel) else os.path.join(EXT_TEX, img_rel)
    ti = nodes.new("ShaderNodeTexImage")
    ti.image = bpy.data.images.load(imgpath, check_existing=True)
    geo = nodes.new("ShaderNodeNewGeometry")
    mp = nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    links.new(geo.outputs["Position"], mp.inputs["Vector"])
    links.new(mp.outputs["Vector"], ti.inputs["Vector"])
    if not emission and noise_mix <= 0:
        links.new(ti.outputs["Color"], b.inputs["Base Color"])
    else:
        mix = nodes.new("ShaderNodeMixRGB")
        mix.blend_type = "MULTIPLY"
        mix.inputs["Fac"].default_value = 1.0
        links.new(ti.outputs["Color"], mix.inputs["Color1"])
        mix.inputs["Color2"].default_value = (*tint, 1.0)
        links.new(mix.outputs["Color"], b.inputs["Base Color"])
    return mat


def flat_mat(name, color, rough=0.8, metal=0.0, noise=False, noise_scale=0.3, noise_col=(0.5, 0.5, 0.5), emission=None, emis_strength=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nodes, links = nt.nodes, nt.links
    b = nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if noise:
        geo = nodes.new("ShaderNodeNewGeometry")
        nz = nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = noise_scale
        nz.inputs["Detail"].default_value = 5.0
        nz.inputs["Roughness"].default_value = 0.6
        links.new(geo.outputs["Position"], nz.inputs["Vector"])
        ramp = nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.35
        ramp.color_ramp.elements[0].color = (*color, 1.0)
        ramp.color_ramp.elements[1].position = 0.68
        ramp.color_ramp.elements[1].color = (*noise_col, 1.0)
        links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
        links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    if emission:
        b.inputs["Emission Color"].default_value = (*emission, 1.0)
        b.inputs["Emission Strength"].default_value = emis_strength
    return mat


def make_water_mat():
    mat = bpy.data.materials.new("P_Water")
    mat.use_nodes = True
    nt = mat.node_tree
    nodes, links = nt.nodes, nt.links
    b = nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.010, 0.040, 0.037, 1.0)
    b.inputs["Roughness"].default_value = 0.045
    b.inputs["IOR"].default_value = 1.333
    b.inputs["Coat Weight"].default_value = 0.45
    b.inputs["Coat Roughness"].default_value = 0.035
    geo = nodes.new("ShaderNodeNewGeometry")
    wave = nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"; wave.bands_direction = "DIAGONAL"; wave.wave_profile = "SIN"
    wave.inputs["Scale"].default_value = 0.42
    wave.inputs["Distortion"].default_value = 9.0
    wave.inputs["Detail"].default_value = 3.0
    wave.inputs["Detail Scale"].default_value = 0.75
    n1 = nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 1.4; n1.inputs["Detail"].default_value = 5.0; n1.inputs["Roughness"].default_value = 0.58
    n2 = nodes.new("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = 5.5; n2.inputs["Detail"].default_value = 2.5; n2.inputs["Roughness"].default_value = 0.5
    for n in (wave, n1, n2):
        links.new(geo.outputs["Position"], n.inputs["Vector"])
    m1 = nodes.new("ShaderNodeMath"); m1.operation = "MULTIPLY"; m1.inputs[1].default_value = 0.5
    m2 = nodes.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; m2.inputs[1].default_value = 0.9
    m3 = nodes.new("ShaderNodeMath"); m3.operation = "MULTIPLY"; m3.inputs[1].default_value = 0.22
    a1 = nodes.new("ShaderNodeMath"); a1.operation = "ADD"
    a2 = nodes.new("ShaderNodeMath"); a2.operation = "ADD"
    links.new(wave.outputs["Fac"], m1.inputs[0]); links.new(n1.outputs["Fac"], m2.inputs[0]); links.new(n2.outputs["Fac"], m3.inputs[0])
    links.new(m1.outputs[0], a1.inputs[0]); links.new(m2.outputs[0], a1.inputs[1])
    links.new(a1.outputs[0], a2.inputs[0]); links.new(m3.outputs[0], a2.inputs[1])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.32
    bump.inputs["Distance"].default_value = 0.16
    links.new(a2.outputs[0], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return mat


def add_preview_materials(mats):
    """Create the P_* preview materials and return a merged dict (copies mats keys)."""
    out = dict(mats)
    out["P_Water"] = make_water_mat()
    out["P_Paving"] = tex_world_mat("P_Paving", "monastery_stone_floor/monastery_stone_floor_diff_1k.jpg", scale=0.32, rough=0.86, tint=(0.92, 0.88, 0.82))
    out["P_Paving2"] = tex_world_mat("P_Paving2", "cobblestone_pavement/cobblestone_pavement_diff_2k.jpg", scale=0.30, rough=0.88, tint=(0.88, 0.86, 0.82))
    out["P_Land"] = flat_mat("P_Land", (0.115, 0.135, 0.085), rough=0.95, noise=True, noise_scale=0.16, noise_col=(0.21, 0.22, 0.14))
    out["P_Hills"] = flat_mat("P_Hills", (0.165, 0.215, 0.225), rough=0.98, noise=True, noise_scale=0.035, noise_col=(0.27, 0.31, 0.32))
    out["P_HillsFar"] = flat_mat("P_HillsFar", (0.265, 0.315, 0.335), rough=0.98, noise=True, noise_scale=0.02, noise_col=(0.36, 0.40, 0.42))
    out["P_Backdrop"] = flat_mat("P_Backdrop", (0.80, 0.755, 0.675), rough=0.95)
    out["P_FarHouse"] = flat_mat("P_FarHouse", (0.62, 0.60, 0.55), rough=0.9)
    out["P_FarRoof"] = flat_mat("P_FarRoof", (0.10, 0.12, 0.13), rough=0.7)
    out["P_SkyHaze"] = flat_mat("P_SkyHaze", (0.72, 0.74, 0.72), rough=0.95)
    return out


# =============================================================================
#  simple preview-only landscape helpers
# =============================================================================
def add_ground_quad(mb, x0, x1, z0, z1, y, mat):
    add_quad(mb, (x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0), mat)  # upward normal (+Y)


def add_hill_strip(mb, axis, a0, a1, b0, b1, hmax, seed=0, n=30, mat="P_Hills", base_y=-0.5, profile="ridge"):
    """Terrain ridge strip. axis='x': strip spans x a0..a1 (rising toward a1), z from b0..b1 (cols).
    Multi-peak silhouette with rolling secondary ridges so it reads as distant Jiangnan hills, not a tent."""
    import random as _r
    rng = _r.Random(seed)
    rows = 10
    ph = [rng.uniform(0, 6.28) for _ in range(6)]
    cols = []
    for c in range(n + 1):
        t = c / n
        b = b0 + (b1 - b0) * t
        # peaks along the ridge measured in metres (wavelengths ~ 85 / 48 / 25 m → several distinct summits in frame)
        peak = 0.44 + 0.27 * math.sin(b * 0.024 + ph[0]) + 0.20 * math.sin(b * 0.047 + ph[1]) + 0.11 * math.sin(b * 0.089 + ph[2]) + 0.06 * math.sin(b * 0.17 + ph[3])
        peak = max(0.07, min(1.0, peak))
        col = []
        for r in range(rows + 1):
            u = r / rows
            along = a0 + (a1 - a0) * u
            # rise from the base, crest around u~0.6, fall away behind
            prof = math.sin(min(1.0, u * 1.05) * PI * 0.62) ** 0.85 * (1.0 - 0.25 * u)
            ripple = 0.90 + 0.10 * math.sin(u * 9.0 + t * 12.0 + ph[4])
            h = hmax * prof * peak * ripple
            if axis == "x":
                p = (along, base_y + max(0.0, h), b + 4.0 * math.sin(u * 3.0 + ph[5]) * u)
            else:
                p = (b + 4.0 * math.sin(u * 3.0 + ph[5]) * u, base_y + max(0.0, h), along)
            col.append(p)
        cols.append(col)
    for c in range(n):
        for r in range(rows):
            p00 = cols[c][r]; p10 = cols[c + 1][r]; p11 = cols[c + 1][r + 1]; p01 = cols[c][r + 1]
            if axis == "x":
                mb.poly([p01, p00, p10, p11], mat, None, smooth=True)
            else:
                mb.poly([p10, p00, p01, p11], mat, None, smooth=True)


def add_arch_bridge(mb, xc=48.6, half_span=4.9, deck_half_d=8.8, width=3.5, top_y=2.35, water_y=-1.75, mat="M_Stone", pave="P_Paving2"):
    """A small Jiangnan stone arch bridge across the canal (preview backdrop): elliptical arch + curved deck + parapets."""
    xs0 = xc - width / 2; xs1 = xc + width / 2
    nz = 28
    zs = [deck_half_d * (-1 + 2 * i / nz) for i in range(nz + 1)]

    def deck_y(z):
        return 0.14 + top_y * (math.cos(PI * z / (2 * deck_half_d)) ** 1.15)

    def arch_y(z):
        if abs(z) >= half_span:
            return None
        return water_y + 3.05 * math.sqrt(max(0.0, 1.0 - (z / half_span) ** 2))

    # deck top surface
    for i in range(nz):
        z0, z1 = zs[i], zs[i + 1]
        add_quad(mb, (xs0, deck_y(z1) + 0.04, z1), (xs1, deck_y(z1) + 0.04, z1), (xs1, deck_y(z0) + 0.04, z0), (xs0, deck_y(z0) + 0.04, z0), pave, None, smooth=True)
    # side spandrel walls
    for xs in (xs0, xs1):
        for i in range(nz):
            z0, z1 = zs[i], zs[i + 1]
            yt0, yt1 = deck_y(z0) + 0.04, deck_y(z1) + 0.04
            ya0 = arch_y(z0); ya1 = arch_y(z1)
            if ya0 is None:
                yb0 = water_y
            else:
                yb0 = ya0
            if ya1 is None:
                yb1 = water_y
            else:
                yb1 = ya1
            pts = [(xs, yb0, z0), (xs, yb1, z1), (xs, yt1, z1), (xs, yt0, z0)]
            if xs > xc:
                mb.poly([pts[1], pts[0], pts[3], pts[2]], mat, None, smooth=True)
            else:
                mb.poly(pts, mat, None, smooth=True)
    # arch soffit (underside)
    for i in range(nz):
        z0, z1 = zs[i], zs[i + 1]
        if abs(z0) > half_span or abs(z1) > half_span:
            continue
        y0 = arch_y(z0); y1 = arch_y(z1)
        mb.poly([(xs0, y0, z0), (xs1, y0, z0), (xs1, y1, z1), (xs0, y1, z1)], mat, None, smooth=True)
    # parapets + posts
    for xs in (xs0 + 0.12, xs1 - 0.12):
        for i in range(nz):
            z0, z1 = zs[i], zs[i + 1]
            y0 = deck_y(z0) + 0.04; y1 = deck_y(z1) + 0.04
            a = (xs, y0 + 0.42, z0); b = (xs, y1 + 0.42, z1)
            add_beam(mb, a, b, 0.20, 0.84, mat, up_hint=(0, 1, 0), chamfer=0.03, uvmode="unit")
            add_beam(mb, (xs - 0.15 if xs > xc else xs - 0.02, y0 + 0.86, z0), (xs - 0.15 if xs > xc else xs - 0.02, y1 + 0.86, z1), 0.30, 0.10, mat, up_hint=(0, 1, 0), chamfer=0.025, uvmode="unit")
        for zc in (-deck_half_d, -half_span, 0.0, half_span, deck_half_d):
            yc = deck_y(zc)
            add_box_local(mb, None, xs - 0.16, xs + 0.16, yc - 0.02, yc + 1.05, zc - 0.17, zc + 0.17, mat, uvscale=0.8)
            add_ellipsoid(mb, (xs, yc + 1.14, zc), (0.15, 0.14, 0.15), mat, seg=10, rings=6)


def add_tree_silhouettes(mb, items, mats, col, name="WillowTree"):
    """Read-only reuse of the vegetation teammate's willow.glb for preview trees. Returns list of created objects."""
    out = []
    if not os.path.exists(WILLOW_GLB):
        print("[preview] willow.glb not found; skipping trees")
        return out
    if getattr(add_tree_silhouettes, "_failed", False):
        return out
    try:
        # read-only reuse of the vegetation teammate's willow.glb: import once per tree, transform its root(s),
        # then move all imported objects into our preview collection so they are cleaned up with the view.
        for i, it in enumerate(items):
            x, z, sc, rot = it[0], it[1], it[2], it[3]
            y = it[4] if len(it) > 4 else 0.0
            before = set(bpy.data.objects)
            bpy.ops.import_scene.gltf(filepath=WILLOW_GLB)
            new = [o for o in bpy.data.objects if o not in before]
            if not new:
                continue
            for o in new:
                for c in list(o.users_collection):
                    c.objects.unlink(o)
                col.objects.link(o)
            roots = [o for o in new if o.parent is None]
            for rt in roots:
                rt.name = "%s_%d" % (name, i)
                rt.location = gv((x, y, z))
                rt.rotation_euler = (0.0, 0.0, math.radians(rot))
                rt.scale = (sc, sc, sc)
            out.append(roots[0] if roots else new[0])
        return out
    except Exception as exc:
        print("[preview] willow import failed:", repr(exc))
        add_tree_silhouettes._failed = True
        return out


# =============================================================================
#  VIEW 1 — kit overview (orthographic 10 x 6 catalog)
# =============================================================================
KIT_GRID = dict(cols=10, rows=6, x_margin=0.10, y_top_margin=0.66, y_bottom_margin=0.10, label_h=0.30, cam_y=4.5, ortho=16.0)


def view_kit_overview(mats, col, anchors_out):
    scene = bpy.context.scene
    setup_world(scene, rot_deg=115.0, light_strength=0.35, sky_strength=0.9)
    add_sun(col, to_sun=(-0.55, 0.62, 0.55), energy=2.6, color=(1.0, 0.86, 0.70), angle_deg=7.0)
    add_area(col, (-5.5, 9.5, 13), (0, 4.5, 0), 700.0, 9.0, color=(1.0, 0.93, 0.82), name="KitKey")
    add_area(col, (6.5, 4.0, 11), (0, 4.5, 0), 220.0, 8.0, color=(0.82, 0.88, 1.0), name="KitFill")
    # backdrop card at z = -0.35, spanning the full 16 x 9 view
    bd = MB("KitBackdrop")
    add_quad(bd, (-9.2, -0.8, -0.35), (9.2, -0.8, -0.35), (9.2, 9.8, -0.35), (-9.2, 9.8, -0.35), "P_Backdrop")
    realize_mb(bd, mats, col, "KitBackdrop")
    # grid geometry
    G = KIT_GRID
    xm = G["x_margin"]; top_m = G["y_top_margin"]; bot_m = G["y_bottom_margin"]
    cellW = (G["ortho"] - 2 * xm) / G["cols"]
    cellH = (9.0 - top_m - bot_m) / G["rows"]
    cell_y0 = 9.0 - top_m          # top of first row in glTF y
    R = RY(-24.0) @ RX(16.0)
    cells = []
    for idx, spec in enumerate(arch_kit.KIT):
        r = idx // G["cols"]; c = idx % G["cols"]
        mb = spec["fn"]()
        cx0 = -G["ortho"] / 2 + xm + (c + 0.5) * cellW
        ctop = cell_y0 - r * cellH
        cbot = ctop - cellH
        avail_w = cellW * 0.86
        avail_h = (cellH - G["label_h"]) * 0.84
        pts = [R @ Vector(v) for v in mb.verts]
        lo = [min(p[k] for p in pts) for k in range(3)]; hi = [max(p[k] for p in pts) for k in range(3)]
        dx = max(0.05, hi[0] - lo[0]); dy = max(0.05, hi[1] - lo[1])
        sc = min(avail_w / dx, avail_h / dy)
        if sc > 4.0:
            sc = 4.0
        ccx = cx0; ccy = ctop - 0.06 - avail_h / 2.0
        tx = ccx - (lo[0] + hi[0]) / 2 * sc
        ty = ccy - (lo[1] + hi[1]) / 2 * sc
        M = T(tx, ty, 0.75 + (idx % 3) * 0.04) @ S(sc) @ R
        mbt = MB("kit_%02d_%s" % (idx, spec["key"]))
        mbt.add(mb, M)
        realize_mb(mbt, mats, col, "kit_%02d_%s" % (idx, spec["key"]))
        cells.append(dict(idx=idx, key=spec["key"], name="ARCH_" + spec["key"], zh=spec["zh"], cat=spec["cat"],
                          col=c, row=r,
                          x_px=round((cx0 - cellW / 2 + G["ortho"] / 2) / G["ortho"] * 1600.0, 2),
                          y_px=round((9.0 - ctop) / 9.0 * 900.0, 2),
                          w_px=round(cellW / G["ortho"] * 1600.0, 2),
                          h_px=round(cellH / 9.0 * 900.0, 2)))
    cam = make_camera(col, (0, G["cam_y"], 42.0), (0, G["cam_y"], 0), lens=50.0, ortho_scale=G["ortho"], name="KitCam")
    anchors_out["kind"] = "kit"
    anchors_out["cells"] = cells
    anchors_out["grid_px"] = [1600, 900]
    return cam


# =============================================================================
#  shared: build all examples cache, place with transforms
# =============================================================================
_EX_CACHE = {}


def get_example_mb(key, col=None, mats=None):
    """Build (or fetch) the example MB. For preview use we import builders directly."""
    if key in _EX_CACHE:
        return _EX_CACHE[key]
    mb, meta = ah.build_example(key)
    _EX_CACHE[key] = (mb, meta)
    return mb, meta


def place_example(col, mats, key, M, name=None, cache=None):
    if cache is not None and key in cache:
        mb, meta = cache[key]
    else:
        mb, meta = get_example_mb(key)
        if cache is not None:
            cache[key] = (mb, meta)
    mbt = MB(name or key)
    mbt.add(mb, M)
    realize_mb(mbt, mats, col, name or key)
    return meta


def body_dims(meta, key):
    b = meta.get("body", {})
    if key == "DockGate":
        return 11.6, 3.6
    if key == "Pagoda":
        return 8.0, 8.0
    return b.get("W", 9.0), b.get("D", 7.0)


# =============================================================================
#  VIEW 2 — street from the canal (hero)
# =============================================================================
def view_street_from_canal(mats, col, anchors_out):
    scene = bpy.context.scene
    setup_world(scene, rot_deg=128.0, light_strength=0.50, sky_strength=1.0)
    add_sun(col, to_sun=(-0.46, 0.50, 0.74), energy=4.3, color=(1.0, 0.80, 0.58), angle_deg=2.2, name="SunKey")
    add_area(col, (-12, 16, 12), (6, 2, -4), 420.0, 18.0, color=(1.0, 0.86, 0.68), name="CanalBounce")

    WATER_Y = -1.75
    QUAY_Z = 4.55
    # ---------------- land, paving, water
    land = MB("Land")
    add_ground_quad(land, -70, 220, -200, -QUAY_Z - 0.02, -0.03, "P_Land")
    add_ground_quad(land, -70, 220, QUAY_Z + 0.02, 200, -0.03, "P_Land")
    add_ground_quad(land, -40, 110, -11.5, -QUAY_Z - 0.01, 0.002, "P_Paving")
    add_ground_quad(land, -40, 110, QUAY_Z + 0.01, 11.5, 0.002, "P_Paving")
    realize_mb(land, mats, col, "Land")
    water = MB("Water")
    add_ground_quad(water, -80, 230, -QUAY_Z - 0.3, QUAY_Z + 0.3, WATER_Y, "P_Water")
    realize_mb(water, mats, col, "Water")
    # ---------------- quay walls (kit modules, 4 m each) both banks
    qmb = MB("QuayWalls")
    for i in range(38):
        x = -18 + i * 4.0 + 2.0
        qmb.add(arch_kit.KIT_BY_KEY["QuayWall"]["fn"](), T(x, -2.30, -QUAY_Z - 0.35))
        qmb.add(arch_kit.KIT_BY_KEY["QuayWall"]["fn"](), T(x, -2.30, QUAY_Z + 0.35) @ RY(180))
    realize_mb(qmb, mats, col, "QuayWalls")
    # ---------------- houses: both banks, fronts facing the canal
    placements_north = [("House_C", -10.0, -8.02), ("House_B", 3.5, -8.0), ("TeaHouse", 16.6, -8.05),
                        ("House_D", 29.4, -6.55), ("House_A", 41.9, -8.04), ("House_C", 57.2, -8.02)]
    placements_south = [("House_B", -8.4, 8.0), ("House_A", 3.58, 8.04), ("House_C", 15.8, 8.02),
                        ("House_D", 28.0, 6.55), ("House_B", 40.1, 8.0), ("House_A", 53.6, 8.04), ("House_C", 66.0, 8.02)]
    caches = {}
    for key, x, fz in placements_north:
        meta = ah.build_example(key)[1] if key not in caches else caches[key][1]
        W, D = body_dims(meta, key)
        cz = fz - D / 2.0
        mb, _ = get_example_mb(key)
        caches[key] = (mb, meta)
        mbt = MB("N_" + key); mbt.add(mb, T(x, 0, cz)); realize_mb(mbt, mats, col, "N_" + key)
    for key, x, fz in placements_south:
        meta = ah.build_example(key)[1] if key not in caches else caches[key][1]
        W, D = body_dims(meta, key)
        cz = fz + D / 2.0
        mb, _ = get_example_mb(key)
        caches[key] = (mb, meta)
        mbt = MB("S_" + key); mbt.add(mb, T(x, 0, cz) @ RY(180)); realize_mb(mbt, mats, col, "S_" + key)
        # simplest: reuse same vertical y (ground at y=0)
    # ---------------- arch bridge + pagoda backdrop
    br = MB("ArchBridge"); add_arch_bridge(br, xc=48.7); realize_mb(br, mats, col, "ArchBridge")
    pg, pgmeta = get_example_mb("Pagoda")
    pgt = MB("PagodaFar"); pgt.add(pg, T(66.5, 0.0, 13.8) @ RY(-16) @ S(0.96)); realize_mb(pgt, mats, col, "PagodaFar")
    # ---------------- willows along the quay (read-only vegetation asset)
    # a few small willows at the gaps between houses (the vegetation willow.glb is ~8.8 m tall / ~8 m wide:
    # scale 0.44–0.50 -> 4–4.4 m tall so they frame rather than hide the facades)
    willows = [(-17.6, -5.5, 0.46, 30), (8.9, -5.3, 0.40, 80), (23.5, -5.4, 0.44, 140), (35.9, -5.4, 0.46, 250), (64.6, -5.4, 0.50, 60),
               (9.8, 5.35, 0.45, 200), (21.6, 5.4, 0.44, 320), (33.9, 5.35, 0.46, 90), (46.8, 5.4, 0.44, 160)]
    add_tree_silhouettes(col, willows, mats, col)
    # ---------------- boats (our kit WupengBoat)
    boat = wupeng_boat_mb()
    for (bx, bz, yaw, sc) in ((-1.6, 0.82, 8, 1.0), (26.0, -1.9, 170, 0.95), (37.5, 2.2, 4, 0.86)):
        bm = MB("Boat"); bm.add(boat, T(bx, WATER_Y, bz) @ RY(yaw) @ S(sc)); realize_mb(bm, mats, col, "Boat")
    # (distant hill strips were evaluated in t3–t5 but read as smooth "tents" from this vanishing-point view, so the
    #  canal composition is left with the HDRI sky + pagoda + roofline skyline — cleaner and more believable.)
    # ---------------- camera: on a boat in the canal, eye ~2.8 m above the quay top, looking slightly down the canal
    cam = make_camera(col, (-19.5, 2.75, 1.55), (13.0, 3.15, -2.3), lens=31.0)
    anchors_out["kind"] = "art"
    return cam


# =============================================================================
#  VIEW 3 — roof detail
# =============================================================================
def view_roof_detail(mats, col, anchors_out):
    scene = bpy.context.scene
    setup_world(scene, rot_deg=120.0, light_strength=0.45, sky_strength=1.0)
    add_sun(col, to_sun=(-0.58, 0.50, 0.64), energy=4.6, color=(1.0, 0.79, 0.56), angle_deg=2.0, name="SunKey")
    add_area(col, (8, 5, 12), (2, 5, 2), 300.0, 9.0, color=(1.0, 0.86, 0.68), name="RimFill")
    # ground
    gm = MB("RoofGround")
    add_ground_quad(gm, -20, 30, -30, 30, 0.0, "P_Paving")
    realize_mb(gm, mats, col, "RoofGround")
    # hero house (House_A) at the origin, unrotated (front +Z) so the roof corner / tile rows read cleanly
    mb, meta = get_example_mb("House_A")
    mbt = MB("RoofHouse"); mbt.add(mb, T(0, 0, 0))
    realize_mb(mbt, mats, col, "RoofHouse")
    print("[preview] roof house MB tris", mbt.tri_count(), "bounds", [[round(v, 2) for v in b] for b in mbt.bounds()])
    cam_ov = os.environ.get("ARCH_ROOF_CAM")
    if cam_ov:
        vals = [float(v) for v in cam_ov.split(",")]
        cam = make_camera(col, (vals[0], vals[1], vals[2]), (vals[3], vals[4], vals[5]), lens=vals[6] if len(vals) > 6 else 46.0)
    else:
        cam = make_camera(col, (6.55, 5.40, 10.7), (2.55, 5.85, 1.85), lens=41.5)
    anchors_out["kind"] = "art"
    return cam


# =============================================================================
#  VIEW 4 — houses lineup
# =============================================================================
LINEUP_ORDER = ["House_A", "House_B", "House_C", "House_D", "TeaHouse", "Pagoda", "DockGate"]
LINEUP_LABELS = {"House_A": "House_A · 单层临水", "House_B": "House_B · 二层临水", "House_C": "House_C · 商住廊棚",
                 "House_D": "House_D · 马头墙大宅", "TeaHouse": "TeaHouse · 枕河茶肆",
                 "Pagoda": "Pagoda · 六层宝塔", "DockGate": "DockGate · 码头门楼"}


def view_houses_lineup(mats, col, anchors_out):
    scene = bpy.context.scene
    setup_world(scene, rot_deg=108.0, light_strength=0.5, sky_strength=1.0)
    add_sun(col, to_sun=(-0.44, 0.56, 0.70), energy=4.2, color=(1.0, 0.80, 0.59), angle_deg=2.4, name="SunKey")
    add_area(col, (0, 22, 26), (0, 4, 0), 1600.0, 26.0, color=(1.0, 0.88, 0.72), name="LineupFill")
    # ground: paved quay plaza + a real canal strip in the foreground (with reflections & a stone quay edge)
    gr = MB("LineupGround")
    add_ground_quad(gr, -110, 110, -80, 28.0, 0.0, "P_Paving")
    add_ground_quad(gr, -110, 110, 28.6, 190, -1.65, "P_Water")          # foreground canal
    # quay wall along z=28 (facing +Z/camera)
    for i in range(30):
        x = -58 + i * 4.0 + 2.0
        gr.add(arch_kit.KIT_BY_KEY["QuayWall"]["fn"](), T(x, -2.30, 28.0 + 0.35))
    add_ground_quad(gr, -200, 200, -220, -80, -0.02, "P_Land")
    realize_mb(gr, mats, col, "LineupGround")
    # measure widths, place left->right
    cache = {}
    widths = []
    for key in LINEUP_ORDER:
        mb, meta = get_example_mb(key)
        lo, hi = mb.bounds()
        widths.append(hi[0] - lo[0])
    gap = 1.9
    total = sum(widths) + gap * (len(widths) - 1)
    cursor = -total / 2.0
    items = []
    for i, key in enumerate(LINEUP_ORDER):
        mb, meta = get_example_mb(key)
        lo, hi = mb.bounds()
        w = hi[0] - lo[0]
        cx = cursor + w / 2.0 - (lo[0] + hi[0]) / 2.0
        cursor += w + gap
        zoff = 0.0
        if key == "Pagoda":
            zoff = -3.0
        if key == "DockGate":
            zoff = 0.8
        M = T(cx, 0.0, zoff)
        mbt = MB("L_" + key); mbt.add(mb, M); realize_mb(mbt, mats, col, "L_" + key)
        items.append(dict(key=key, cx=cx, w=w, zoff=zoff, lo=lo, hi=hi))
    # a soft belt of willows behind the row (backdrop between roofline and sky); no hill cut-outs
    wl = [-50.0, -38.0, -26.0, -14.0, -2.0, 10.0, 22.0, 34.0, 46.0, 56.0]
    back_w = [(x, -25.0 - (i % 2) * 4.0, 0.94 + 0.07 * (i % 3), (i * 47) % 360) for i, x in enumerate(wl)]
    add_tree_silhouettes(col, back_w, mats, col, name="LineupWillow")
    # camera: low-ish hero angle over the foreground canal
    cam = make_camera(col, (0.0, 10.8, 86.0), (0.0, 3.9, 0.0), lens=29.5)
    # labels: project anchor world points (glTF coords) -> pixels
    from bpy_extras.object_utils import world_to_camera_view
    scn = bpy.context.scene
    scn.camera = cam
    bpy.context.view_layer.update()
    rw = scn.render.resolution_x; rh = scn.render.resolution_y
    labels = []
    for it in items:
        key = it["key"]
        if key == "DockGate":
            wy = 1.2; wz = it["zoff"] + 3.0
        elif key == "Pagoda":
            wy = 0.6; wz = it["zoff"] + 5.0
        else:
            wy = 0.5; wz = it["zoff"] + 4.6
        p = gv((it["cx"], wy, wz))
        co = world_to_camera_view(scn, cam, p)
        labels.append(dict(key=key, label=LINEUP_LABELS[key], x_px=round(co.x * rw, 1), y_px=round((1.0 - co.y) * rh, 1)))
    anchors_out["kind"] = "lineup"
    anchors_out["items"] = labels
    anchors_out["grid_px"] = [1600, 900]
    return cam


VIEW_FUNCS = {
    "kit_overview": view_kit_overview,
    "street_from_canal": view_street_from_canal,
    "roof_detail": view_roof_detail,
    "houses_lineup": view_houses_lineup,
}


# =============================================================================
#  driver
# =============================================================================
def run_previews(mats, views, samples=56, res="1600x900", fast=False, out_tag=""):
    os.makedirs(PREV_DIR, exist_ok=True)
    os.makedirs(RAW_DIR, exist_ok=True)
    if not views or views == ["all"]:
        views = list(VIEW_FUNCS.keys())
    scene = bpy.context.scene
    rw, rh = setup_cycles(scene, samples, res)
    pmats = add_preview_materials(mats)
    col = bpy.data.collections.new("PreviewBuild")
    scene.collection.children.link(col)
    labels_path = LABELS_JSON
    try:
        with open(labels_path, "r", encoding="utf-8") as f:
            labels_doc = json.load(f)
    except Exception:
        labels_doc = {}
    labels_doc.setdefault("views", {})
    stats = {}
    for vname in views:
        if vname not in VIEW_FUNCS:
            print("[preview] unknown view", vname)
            continue
        t0 = time.time()
        purge_collection(col)
        anchors = {}
        sys.stdout.flush()
        cam = VIEW_FUNCS[vname](pmats, col, anchors)
        scene.camera = cam
        bpy.context.view_layer.update()
        suffix = ("_" + out_tag) if out_tag else ""
        raw_path = os.path.join(RAW_DIR, vname + suffix + ".png")
        scene.render.filepath = raw_path
        print("[preview] rendering %-18s %dx%d @ %d spp -> %s" % (vname, rw, rh, samples, raw_path))
        bpy.ops.render.render(write_still=True)
        dt = time.time() - t0
        final_path = os.path.join(PREV_DIR, vname + ".png")
        entry = dict(file="previews/%s.png" % vname, raw=raw_path, seconds=round(dt, 1), resolution=[rw, rh], samples=samples)
        if anchors.get("kind") in ("kit", "lineup") and not out_tag:
            anchors["raw"] = raw_path
            anchors["out"] = final_path
            anchors["view"] = vname
            labels_doc["views"][vname] = anchors
        else:
            # art views (or tagged look-dev renders) are copied directly to previews/
            if not out_tag:
                shutil.copyfile(raw_path, final_path)
            else:
                shutil.copyfile(raw_path, os.path.join(PREV_DIR, vname + suffix + ".png"))
        stats[vname] = entry
        print("[preview] %s done in %.1fs" % (vname, dt))
    with open(labels_path, "w", encoding="utf-8") as f:
        json.dump(labels_doc, f, ensure_ascii=False, indent=1)
    return stats
