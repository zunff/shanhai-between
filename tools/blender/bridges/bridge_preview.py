# -*- coding: utf-8 -*-
"""
bridge_preview.py — look-dev environment + Cycles camera rigs for the three canal bridges.
Preview-only objects (water, quay walls, town houses, trees, sun, sky) are created AFTER
the GLB export and are never written into the deliverable models.
"""
import math
import os
from math import pi, sin, cos, atan2, sqrt

import bpy
from mathutils import Vector, Euler, Matrix

import meshkit as mk
from meshkit import Geo, mat4, basis

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
EXT = os.path.join(ROOT, "assets", "external")
TEX = os.path.join(EXT, "textures")
HDR = os.path.join(EXT, "hdr")
HDR_CANAL = os.path.join(HDR, "canal_afternoon_kloofendal_48d_partly_cloudy_puresky_4k.hdr")
HDR_DUSK = os.path.join(HDR, "highway_dusk_kloppenheim_06_puresky_4k.hdr")


# ---------------------------------------------------------------------------- preview materials
def _img_node(nodes, path, cs="sRGB"):
    ti = nodes.new("ShaderNodeTexImage")
    ti.image = bpy.data.images.load(path, check_existing=True)
    ti.image.colorspace_settings.name = cs
    return ti


def pbr_mat(name, base=None, color=(0.7, 0.7, 0.7), rough=0.6, metal=0.0, normal=None, emis=None, emis_strength=0.0,
            scale=None, coat=0.0, ior=1.5, spec=0.5):
    """Simple preview-only material with optional image base/normal and object-space UV."""
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Base Color"].default_value = (*color, 1.0)
    try:
        b.inputs["Coat Weight"].default_value = coat
    except Exception:
        pass
    try:
        b.inputs["IOR"].default_value = ior
    except Exception:
        pass
    if base:
        ti = _img_node(nt.nodes, base, "sRGB")
        ti.location = (-520, 220)
        uvn = nt.nodes.new("ShaderNodeUVMap")
        uvn.uv_map = "UVMap"
        uvn.location = (-940, 100)
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.location = (-740, 100)
        sc = scale if scale else 1.32
        mp.inputs["Scale"].default_value = (sc, sc, sc)
        nt.links.new(uvn.outputs["UV"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], ti.inputs["Vector"])
        nt.links.new(ti.outputs["Color"], b.inputs["Base Color"])
    if normal:
        tn = _img_node(nt.nodes, normal, "Non-Color")
        tn.location = (-520, -260)
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = 1.0
        nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    if emis is not None:
        b.inputs["Emission Color"].default_value = (*emis, 1.0)
        b.inputs["Emission Strength"].default_value = emis_strength
    return m


def make_preview_mats():
    mats = {}
    mats["PV_Quay"] = pbr_mat("PV_Quay", base=os.path.join(TEX, "mossy_stone_wall", "mossy_stone_wall_diff_1k.jpg"),
                              normal=os.path.join(TEX, "mossy_stone_wall", "mossy_stone_wall_nor_dx_1k.jpg"), rough=0.82)
    mats["PV_Paving"] = pbr_mat("PV_Paving", base=os.path.join(TEX, "cobblestone_pavement", "cobblestone_pavement_diff_2k.jpg"),
                                normal=os.path.join(TEX, "cobblestone_pavement", "cobblestone_pavement_nor_dx_2k.jpg"), rough=0.72)
    mats["PV_Plaster"] = pbr_mat("PV_Plaster", base=os.path.join(TEX, "worn_mossy_plasterwall", "worn_mossy_plasterwall_diff_2k.jpg"),
                                 normal=os.path.join(TEX, "worn_mossy_plasterwall", "worn_mossy_plasterwall_nor_dx_2k.jpg"), rough=0.82)
    mats["PV_PlasterWhite"] = pbr_mat("PV_PlasterWhite", base=os.path.join(TEX, "white_plaster_02", "white_plaster_02_diff_1k.jpg"),
                                      normal=os.path.join(TEX, "white_plaster_02", "white_plaster_02_nor_dx_1k.jpg"), rough=0.82)
    mats["PV_Roof"] = pbr_mat("PV_Roof", base=os.path.join(TEX, "grey_roof_tiles", "grey_roof_tiles_diff_2k.jpg"),
                              normal=os.path.join(TEX, "grey_roof_tiles", "grey_roof_tiles_nor_dx_2k.jpg"), rough=0.7, color=(0.82, 0.88, 0.95))
    mats["PV_Wood"] = pbr_mat("PV_Wood", base=os.path.join(TEX, "brown_planks_03", "brown_planks_03_diff_2k.jpg"), rough=0.72, color=(0.42, 0.26, 0.16))
    mats["PV_WoodDark"] = pbr_mat("PV_WoodDark", color=(0.055, 0.032, 0.022), rough=0.66)
    mats["PV_Window"] = pbr_mat("PV_Window", color=(0.025, 0.035, 0.045), rough=0.18, metal=0.2)
    mats["PV_Warm"] = pbr_mat("PV_Warm", color=(0.95, 0.62, 0.30), rough=0.5, emis=(1.0, 0.55, 0.24), emis_strength=4.5)
    mats["PV_Leaf"] = pbr_mat("PV_Leaf", color=(0.036, 0.072, 0.024), rough=0.62, coat=0.15)
    mats["PV_Leaf2"] = pbr_mat("PV_Leaf2", color=(0.058, 0.094, 0.030), rough=0.62, coat=0.15)
    mats["PV_Bark"] = pbr_mat("PV_Bark", color=(0.07, 0.05, 0.035), rough=0.86)
    mats["PV_Water"] = pbr_mat("PV_Water", color=(0.012, 0.030, 0.026), rough=0.045, metal=0.0, coat=0.9, ior=1.333)
    mats["PV_Trim"] = pbr_mat("PV_Trim", color=(0.42, 0.41, 0.38), rough=0.68)
    mats["PV_Lantern"] = pbr_mat("PV_Lantern", color=(0.8, 0.08, 0.04), rough=0.5, emis=(1.0, 0.18, 0.07), emis_strength=5.0)
    return mats


# ---------------------------------------------------------------------------- preview helpers
def add_preview_geo(geo, mats, collection, name=None):
    obj = mk.realize(geo, mats, collection, name=name or geo.name)
    return obj


def add_water(collection, mats, size=400.0, z=0.0):
    m = bpy.data.materials.get("PV_Water")
    # add noise bump to the water material (procedural; preview only)
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    if not nt.nodes.get("PV_WaterNoise"):
        tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-900, -200)
        mp = nt.nodes.new("ShaderNodeMapping"); mp.location = (-720, -200); mp.name = "PV_WaterMap"
        mp.inputs["Scale"].default_value = (1.0, 1.0, 1.0)
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.location = (-520, -200); nz.name = "PV_WaterNoise"
        nz.inputs["Scale"].default_value = 0.55
        nz.inputs["Detail"].default_value = 4.0
        nz.inputs["Roughness"].default_value = 0.55
        bump = nt.nodes.new("ShaderNodeBump"); bump.location = (-260, -220)
        bump.inputs["Strength"].default_value = 0.16
        bump.inputs["Distance"].default_value = 0.12
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
        nt.links.new(nz.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    g = Geo("PV_WaterPlane")
    s = size / 2.0
    g.add_quad((-s, -s, z), (-s, s, z), (s, s, z), (s, -s, z), "PV_Water")
    obj = add_preview_geo(g, mats, collection, "PV_Water")
    return obj


def add_banks(collection, mats, chan_half, name="Banks"):
    ch = chan_half
    far = 85.0
    g = Geo("PV_"+name)
    for sx in (-1, 1):
        x0, x1 = sx * ch, sx * far
        xc = (x0 + x1) / 2
        # quay body
        g.box((xc, 0, -0.55), (far - ch, 170.0, 3.1), "PV_Quay")
        # top paving
        g.box((xc, 0, 1.055), (far - ch, 170.0, 0.11), "PV_Paving")
        # stone coping along the canal edge
        g.box((sx * (ch + 0.30), 0, 1.14), (0.62, 170.0, 0.20), "PV_Trim")
        g.box((sx * (ch + 0.34), 0, 0.94), (0.74, 170.0, 0.22), "PV_Trim")
        # a few mooring posts / steps on the quay
        for yy in (-22, -11, 2, 15, 30):
            g.cyl((sx * (ch + 1.0), yy, 1.10), (sx * (ch + 1.0), yy, 1.75), 0.16, "PV_Trim", seg=10, r2=0.13)
    return add_preview_geo(g, mats, collection, "PV_"+name)


def _house(g, w, d, h, roof_h=1.7, ov=0.55, storey2=False, seed=0):
    """Simple Jiangnan town house in local coords: front faces -Y, base z=0."""
    g.box((0, 0, h / 2.0), (w, d, h), "PV_Plaster")
    # stone base
    g.box((0, 0, 0.35), (w + 0.14, d + 0.14, 0.70), "PV_Quay")
    # timber beams on front & back
    for yy in (-d / 2 - 0.03, d / 2 + 0.03):
        for zz in (h * 0.52, h - 0.18, 0.85):
            g.box((0, yy, zz), (w + 0.10, 0.10, 0.16), "PV_WoodDark")
        for xx in (-w / 2 + 0.16, w / 2 - 0.16):
            g.box((xx, yy, h / 2.0), (0.16, 0.10, h), "PV_WoodDark")
    # gable roof, ridge along X
    hw = w / 2.0 + ov
    hd = d / 2.0 + ov
    for sy in (-1, 1):
        for i in range(4):
            t0, t1 = i / 4.0, (i + 1) / 4.0
            y0, y1 = sy * hd * t0, sy * hd * t1
            z0, z1 = h + roof_h * (1 - t0), h + roof_h * (1 - t1)
            if sy > 0:
                g.add_quad((-hw, y0, z0), (hw, y0, z0), (hw, y1, z1), (-hw, y1, z1), "PV_Roof")
            else:
                g.add_quad((hw, y0, z0), (-hw, y0, z0), (-hw, y1, z1), (hw, y1, z1), "PV_Roof")
    # gable end triangles
    for sx in (-1, 1):
        x = sx * (w / 2.0)
        tri = [(x, -d / 2.0, h), (x, d / 2.0, h), (x, 0, h + roof_h - 0.06)]
        if sx < 0:
            tri = [tri[0], tri[2], tri[1]]
        g.add_poly(tri, "PV_Plaster")
    # ridge
    g.box((0, 0, h + roof_h + 0.03), (2 * hw + 0.1, 0.22, 0.22), "PV_Roof")
    # eave fascia
    for sy in (-1, 1):
        g.box((0, sy * hd, h + 0.02), (2 * hw, 0.10, 0.14), "PV_WoodDark")
    # windows on front and back
    nw = max(2, int(w / 2.6))
    for yy, sy in [(-d / 2.0 - 0.06, -1), (d / 2.0 + 0.06, 1)]:
        for k in range(nw):
            xx = -w / 2.0 + (k + 0.5) * w / nw
            for j, zz in enumerate([1.85, 3.55] if h > 5.2 else [1.9]):
                if zz > h - 0.5:
                    continue
                g.box((xx, yy, zz), (1.06, 0.05, 1.18), "PV_WoodDark")
                warm = ((k * 3 + j + seed) % 4 == 0)
                g.box((xx, yy + sy * 0.032, zz), (0.86, 0.035, 0.96), "PV_Warm" if warm else "PV_Window")
                # lattice bars
                g.box((xx, yy + sy * 0.055, zz), (0.055, 0.02, 0.98), "PV_WoodDark")
                g.box((xx, yy + sy * 0.055, zz), (0.88, 0.02, 0.05), "PV_WoodDark")
    # door
    g.box((0.0 if nw % 2 == 0 else w * 0.18, -d / 2.0 - 0.055, 1.25), (1.15, 0.07, 2.25), "PV_WoodDark")
    g.box((0.0 if nw % 2 == 0 else w * 0.18, -d / 2.0 - 0.095, 1.25), (0.92, 0.04, 2.0), "PV_Wood")
    # red lanterns by the door
    for sx in (-1, 1):
        g.sphere(((0.0 if nw % 2 == 0 else w * 0.18) + sx * 0.86, -d / 2.0 - 0.35, 2.45), 0.20, "PV_Lantern", seg=10, rings=7, scale=(1, 1, 1.15))


def add_town(collection, mats, chan_half, variant=0):
    """Background Jiangnan houses + willows behind the bridge (preview only)."""
    g = Geo("PV_Town")
    specs = []
    # (side, y, w, d, h, x_offset, seed)
    for sx in (-1, 1):
        for k, (yy, w, d, h, xo) in enumerate([
            (12.5 + 1.5 * (sx > 0), 11.0, 6.4, 6.6, 8.6),
            (24.0, 9.0, 6.0, 8.2, 9.3),
            (35.0, 12.5, 7.0, 7.0, 9.8),
            (47.5, 10.0, 6.6, 7.6, 10.5),
            (60.0, 12.0, 7.0, 7.0, 11.0),
            (73.0, 11.0, 7.0, 8.2, 12.0),
        ]):
            if variant == 1 and k >= 5:
                continue
            specs.append((sx, yy, w, d, h, xo))
        for k, (yy, w, d, h, xo) in enumerate([
            (19.0, 10.0, 6.6, 8.0, 18.0),
            (41.0, 12.5, 7.0, 8.6, 20.0),
            (65.0, 11.0, 7.0, 8.8, 20.5),
        ]):
            specs.append((sx, yy + 0.8, w, d, h, xo, 1))
    for i, s in enumerate(specs):
        sx, yy, w, d, h, xo = s[:6]
        row2 = len(s) > 6
        cx = sx * (chan_half + (16.5 if row2 else 6.5) + xo + d / 2.0)
        g.pushm(mat4((cx, yy, 1.0), (0, 0, -sx * pi / 2.0)))
        _house(g, w, d, h, seed=i)
        g.pop()
    # neighbouring houses along the near bank sides (behind the camera flanks, for reflections)
    for sx in (-1, 1):
        for k, yy in enumerate([-16.0, -27.0, -40.0, -54.0]):
            cx = sx * (chan_half + 9.0 + (k % 2) * 2.5)
            g.pushm(mat4((cx, yy, 1.0), (0, 0, -sx * pi / 2.0)))
            _house(g, 9.5 + (k % 2) * 1.5, 6.2, 6.8 + (k % 2) * 0.9, seed=20 + i + k)
            g.pop()
    obj = add_preview_geo(g, mats, collection, "PV_Town")

    # trees: willows along the quay
    gt = Geo("PV_Trunks")
    gl = Geo("PV_Leaves")
    trees = []
    for sx in (-1, 1):
        for k, yy in enumerate([10.5, 21.5, 32.5, 44.5, 58.0, 72.0]):
            trees.append((sx * (chan_half + 4.4 + 1.0 * (k % 2)), yy + 1.0 * (k % 2), 5.6 + (k % 3) * 0.7, 2.1 + (k % 2) * 0.3))
        for k, yy in enumerate([-9.0, -25.0, -41.0]):
            trees.append((sx * (chan_half + 6.0), yy, 5.2 + k * 0.4, 2.0))
    for ti, (tx, ty, th, tr) in enumerate(trees):
        base_z = 1.06
        gt.cyl((tx, ty, base_z), (tx + 0.25 * ((ti % 3) - 1), ty, base_z + th * 0.62), 0.24, "PV_Bark", seg=8, r2=0.13)
        gt.cyl((tx + 0.1, ty, base_z + th * 0.42), (tx - tr * 0.55, ty + tr * 0.4, base_z + th * 0.78), 0.12, "PV_Bark", seg=7, r2=0.06)
        gt.cyl((tx + 0.1, ty, base_z + th * 0.48), (tx + tr * 0.62, ty - tr * 0.25, base_z + th * 0.82), 0.11, "PV_Bark", seg=7, r2=0.055)
        # drooping willow canopy: elongated ellipsoids
        mat = "PV_Leaf" if ti % 2 == 0 else "PV_Leaf2"
        for k in range(12):
            a = 2 * pi * k / 12 + ti * 0.7
            rr = tr * (0.38 + 0.42 * ((k * 7 + ti) % 5) / 4.0)
            fx = tx + cos(a) * rr
            fy = ty + sin(a) * rr
            fz = base_z + th * (0.66 + 0.24 * ((k * 3 + ti) % 5) / 4.0)
            gl.sphere((fx, fy, fz), tr * (0.30 + 0.10 * (k % 3)), mat, seg=10, rings=7,
                      scale=(0.90, 0.90, 1.55 + 0.3 * (k % 3)))
        gl.sphere((tx, ty, base_z + th * 0.90), tr * 0.52, mat, seg=12, rings=8, scale=(1.0, 1.0, 0.85))
    add_preview_geo(gt, mats, collection, "PV_Trunks")
    add_preview_geo(gl, mats, collection, "PV_Leaves")
    return obj, gt, gl


# ---------------------------------------------------------------------------- lighting / camera
def setup_world(hdri, strength=0.65, rot_z=0.0):
    scene = bpy.context.scene
    world = bpy.data.worlds.get("BridgeWorld") or bpy.data.worlds.new("BridgeWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(hdri, check_existing=True)
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0, 0, rot_z)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
    nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    return bg


def add_sun(toward_sun, energy=4.2, color=(1.0, 0.80, 0.60), angle_deg=2.2, name="KeySun"):
    scene = bpy.context.scene
    light = bpy.data.lights.new(name, "SUN")
    light.energy = energy
    light.color = color
    light.angle = math.radians(angle_deg)
    obj = bpy.data.objects.new(name, light)
    scene.collection.objects.link(obj)
    v = Vector(toward_sun).normalized()
    obj.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler()
    return obj


def add_camera(collection, name, pos, target, lens=32.0):
    cam = bpy.data.cameras.new(name)
    cam.lens = lens
    cam.sensor_width = 36.0
    cam.sensor_fit = "HORIZONTAL"
    cam.dof.use_dof = False
    obj = bpy.data.objects.new(name, cam)
    collection.objects.link(obj)
    obj.location = pos
    d = Vector(target) - Vector(pos)
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return obj


def setup_render(scene, res=(1600, 900), samples=48, denoise=True, look="AgX - Medium High Contrast", exposure=0.25):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.035
    scene.cycles.use_denoising = denoise
    if denoise:
        try:
            scene.cycles.denoiser = "OPENIMAGEDENOISE"
            scene.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
        except Exception as e:
            print("[preview] denoiser:", e)
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 4
    scene.cycles.transparent_max_bounces = 6
    scene.cycles.caustics_reflective = False
    scene.cycles.caustics_refractive = False
    scene.cycles.use_light_tree = True
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.color_depth = "8"
    scene.render.image_settings.compression = 35
    scene.render.film_transparent = False
    scene.render.use_persistent_data = True
    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = look
        scene.view_settings.exposure = exposure
    except Exception as e:
        print("[preview] view settings:", e)
    return scene


def add_glare(scene, threshold=1.6, strength=0.35, size=7):
    """Soft bloom for lanterns / LEDs (compositor)."""
    try:
        scene.use_nodes = True
        nt = scene.node_tree
        nt.nodes.clear()
        rl = nt.nodes.new("CompositorNodeRLayers")
        gl = nt.nodes.new("CompositorNodeGlare")
        comp = nt.nodes.new("CompositorNodeComposite")
        # Blender 4.5 Glare node exposes settings as properties or inputs; try both
        for attr, val in [("glare_type", "FOG_GLOW"), ("quality", "MEDIUM"), ("threshold", threshold),
                          ("size", size), ("mix", -0.55)]:
            try:
                setattr(gl, attr, val)
            except Exception:
                pass
        for key, val in [("Threshold", threshold), ("Strength", strength), ("Size", float(size))]:
            if key in gl.inputs:
                try:
                    gl.inputs[key].default_value = val
                except Exception:
                    pass
        nt.links.new(rl.outputs["Image"], gl.inputs["Image"])
        nt.links.new(gl.outputs["Image"], comp.inputs["Image"])
        return True
    except Exception as e:
        print("[preview] glare skipped:", e)
        try:
            scene.use_nodes = False
        except Exception:
            pass
        return False


def render_to(scene, cam, path, res=None):
    scene.camera = cam
    if res:
        scene.render.resolution_x, scene.render.resolution_y = res
    os.makedirs(os.path.dirname(path), exist_ok=True)
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return path
