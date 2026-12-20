"""
render_previews.py — Cycles preview renders of the exported vegetation GLBs (Blender 4.5 LTS, CPU).

Run:
    "C:\\Program Files\\Blender Foundation\\Blender 4.5\\blender.exe" --background --factory-startup --python tools/blender/vegetation/render_previews.py -- --scene all
    ... -- --scene lineup --fast --out tools/blender/vegetation/_wip/lineup_fast.png --samples 20 --scale 0.5
    ... -- --scene forest|canal ... --res 1600x900 --samples 64

Scenes:
    lineup   all 12 species in a row (back: pine fir maple ginkgo camphor willow bamboo; front: shrub reeds flowers grass rock)
    forest   chase-camera (7.6 m high) forest road with a mixed Jiangnan лес belt, golden hour
    canal    boat-level canal with leaning willow curtains, bamboo, reeds, moss rocks, arch bridge, white-wall houses

Assets are the *exported* GLBs (public/models/vegetation/*.glb), imported through Blender's glTF importer; for the
preview only, the imported MASK alpha chain is softened (image alpha -> Principled Alpha) so Cycles renders
anti-aliased leaf edges and transparent shadows.  Nothing here is part of the GLB deliverables.
Preview-only textures are CC0 Poly Haven ground photos (textures/cc0/).
"""
import bpy
import bmesh
import os
import sys
import math
import time
import random
from math import pi, sin, cos, radians, sqrt, atan2, exp
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))  # project root (HERE = tools/blender/vegetation)
MODELS = os.path.join(ROOT, "public", "models", "vegetation")
PREV_DIR = os.path.join(MODELS, "previews")
CC0_DIR = os.path.join(HERE, "textures", "cc0")
WIP_DIR = os.path.join(HERE, "_wip")
os.makedirs(PREV_DIR, exist_ok=True)
os.makedirs(WIP_DIR, exist_ok=True)

ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def arg_val(name, default=None):
    if name in ARGV:
        i = ARGV.index(name)
        return ARGV[i + 1] if i + 1 < len(ARGV) else default
    return default


SCENE_NAME = arg_val("--scene", "all")
FAST = "--fast" in ARGV
SAMPLES = int(arg_val("--samples", 18 if FAST else 72))
RES = arg_val("--res", "960x540" if FAST else "1600x900")
RES_X, RES_Y = [int(v) for v in RES.lower().split("x")]
OUT_OVERRIDE = arg_val("--out", None)
EXPOSURE = float(arg_val("--exposure", 0.0))
LOOK = arg_val("--look", "AgX - Medium High Contrast")
SKYROT_OVERRIDE = arg_val("--skyrot", None)
FILL_OVERRIDE = arg_val("--fill", None)

ASSETS = {}
SCENE = None


# ============================================================================
#  basics
# ============================================================================
def reset():
    global SCENE
    bpy.ops.wm.read_factory_settings(use_empty=True)
    SCENE = bpy.context.scene
    ASSETS.clear()


def link(ob):
    SCENE.collection.objects.link(ob)
    return ob


def principled(name, color, rough=0.9, spec=0.25, metallic=0.0, coat=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    b = mat.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = spec
    b.inputs["Metallic"].default_value = metallic
    if coat > 0:
        try:
            b.inputs["Coat Weight"].default_value = coat
        except Exception:
            pass
    return mat


def tex_mat(name, jpg, tint=(1, 1, 1), rough=0.9, spec=0.2, bump=0.0, bump_scale=28.0, bump_detail=4.0):
    """preview-only tiling photo material; mesh UVs are already in tile units."""
    img = bpy.data.images.load(os.path.join(CC0_DIR, jpg), check_existing=True)
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    b = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.extension = "REPEAT"
    tex.location = (-620, 200)
    mix = nt.nodes.new("ShaderNodeMixRGB")
    mix.blend_type = "MULTIPLY"
    mix.inputs["Fac"].default_value = 1.0
    mix.inputs["Color2"].default_value = (*tint, 1.0)
    mix.location = (-320, 200)
    nt.links.new(tex.outputs["Color"], mix.inputs["Color1"])
    nt.links.new(mix.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = spec
    if bump > 0:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        tc.location = (-820, -200)
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = bump_scale
        noise.inputs["Detail"].default_value = bump_detail
        noise.location = (-620, -200)
        bn = nt.nodes.new("ShaderNodeBump")
        bn.inputs["Strength"].default_value = bump
        bn.inputs["Distance"].default_value = 0.04
        bn.location = (-320, -200)
        nt.links.new(tc.outputs["UV"], noise.inputs["Vector"])
        nt.links.new(noise.outputs["Fac"], bn.inputs["Height"])
        nt.links.new(bn.outputs["Normal"], b.inputs["Normal"])
    return mat


def grid_mesh(name, verts, faces, uvs, mat=None, smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    uv = me.uv_layers.new(name="UVMap")
    flat = []
    for fu in uvs:
        for (a, b) in fu:
            flat.append(a)
            flat.append(b)
    uv.data.foreach_set("uv", flat)
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.update()
    ob = bpy.data.objects.new(name, me)
    if mat is not None:
        me.materials.append(mat)
    link(ob)
    return ob


def add_plane(name, x0, x1, y0, y1, z, tile, mat, res=1):
    verts = []
    faces = []
    uvs = []
    nx = max(1, int(round((x1 - x0) / tile * res)))
    ny = max(1, int(round((y1 - y0) / tile * res)))
    for j in range(ny + 1):
        for i in range(nx + 1):
            x = x0 + (x1 - x0) * i / nx
            y = y0 + (y1 - y0) * j / ny
            verts.append((x, y, z))

    def uvk(ii, jj):
        return ((x0 + (x1 - x0) * ii / nx) / tile, (y0 + (y1 - y0) * jj / ny) / tile)

    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            faces.append((a, a + 1, a + nx + 2, a + nx + 1))
            uvs.append([uvk(i, j), uvk(i + 1, j), uvk(i + 1, j + 1), uvk(i, j + 1)])
    return grid_mesh(name, verts, faces, uvs, mat=mat)


def add_strip(name, center_fn, y0, y1, width, z, tile_w, tile_l, mat, step=1.5, shoulder=0.0):
    """ribbon following x = center_fn(y)."""
    verts, faces, uvs = [], [], []
    ys = []
    y = y0
    while y > y1:
        ys.append(y)
        y -= step
    ys.append(y1)
    n = len(ys)
    for yi, y in enumerate(ys):
        xc = center_fn(y)
        verts.append((xc - width / 2, y, z))
        verts.append((xc + width / 2, y, z))
    for k in range(n - 1):
        a = k * 2
        faces.append((a, a + 2, a + 3, a + 1))
        v0 = (y0 - ys[k]) / tile_l
        v1 = (y0 - ys[k + 1]) / tile_l
        # one quad of uvs (tile across -> width/tile_w, repeated v)
        quad = [(0.0, v0), (0.0, v1), (width / tile_w, v1), (width / tile_w, v0)]
        uvs.append(quad[:1] + quad[1:2] + quad[2:3] + quad[3:4])
    return grid_mesh(name, verts, faces, uvs, mat=mat)


def add_box(name, cx, cy, z0, sx, sy, sz, mat, rot_z=0.0, tile=2.0, uv_off=(0.0, 0.0)):
    """axis-aligned (optionally z-rotated) box with tiling UVs."""
    hx, hy = sx / 2, sy / 2
    corners = [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]
    R = Matrix.Rotation(rot_z, 2)
    cs = [R @ Vector(c) + Vector((cx, cy)) for c in corners]
    verts = []
    for z in (z0, z0 + sz):
        for c in cs:
            verts.append((c.x, c.y, z))
    faces = []
    uvs = []
    # sides
    for i in range(4):
        j = (i + 1) % 4
        faces.append((i, j, j + 4, i + 4))
        w = (cs[j] - cs[i]).length
        uv = [(0.0, 0.0), (w / tile, 0.0), (w / tile, sz / tile), (0.0, sz / tile)]
        uvs.append([(u + uv_off[0], v + uv_off[1]) for (u, v) in uv])
    faces.append((4, 5, 6, 7))
    uvs.append([(0, 0), (sx / tile, 0), (sx / tile, sy / tile), (0, sy / tile)])
    faces.append((3, 2, 1, 0))
    uvs.append([(0, 0), (sx / tile, 0), (sx / tile, sy / tile), (0, sy / tile)])
    return grid_mesh(name, verts, faces, uvs, mat=mat)


def add_quad(name, pts, mat, uv=((0, 0), (1, 0), (1, 1), (0, 1))):
    faces = [(0, 1, 2, 3)]
    return grid_mesh(name, [tuple(p) for p in pts], faces, [[uv[0], uv[1], uv[2], uv[3]]], mat=mat)


def add_cam(loc, target, lens=30.0, fstop=None, focus=None):
    cd = bpy.data.cameras.new("Cam")
    cd.lens = lens
    cd.sensor_width = 36.0
    cd.clip_start = 0.1
    cd.clip_end = 600.0
    cam = bpy.data.objects.new("Cam", cd)
    link(cam)
    cam.location = Vector(loc)
    d = Vector(target) - Vector(loc)
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = d.to_track_quat("-Z", "Y")
    if fstop:
        cd.dof.use_dof = True
        cd.dof.aperture_fstop = fstop
        cd.dof.focus_distance = focus if focus else d.length
    SCENE.camera = cam
    return cam


def setup_render(samples, res_x, res_y, exposure=0.0, look="AgX - Medium High Contrast", time_limit=0):
    sc = SCENE
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.035
    sc.cycles.adaptive_min_samples = max(8, samples // 4)
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
        sc.cycles.denoising_prefilter = "ACCURATE"
        sc.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    except Exception as e:
        print("[render] denoise cfg:", e)
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = 4
    sc.cycles.transparent_max_bounces = 64
    sc.cycles.volume_bounces = 0
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.sample_clamp_indirect = 5.0
    sc.cycles.sample_clamp_direct = 0.0
    sc.cycles.blur_glossy = 0.5
    sc.cycles.use_light_tree = True
    if time_limit:
        sc.cycles.time_limit = float(time_limit)
    sc.render.resolution_x = res_x
    sc.render.resolution_y = res_y
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.color_depth = "8"
    sc.render.image_settings.compression = 30
    sc.render.threads_mode = "AUTO"
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = look
    except Exception:
        try:
            sc.view_settings.look = "AgX - Punchy"
        except Exception:
            pass
    sc.view_settings.exposure = exposure
    sc.view_settings.gamma = 1.0


def setup_world(sun_dir, sky_strength=0.55, sun_energy=4.5, sun_color=(1.0, 0.78, 0.56), sun_angle=1.4,
                sky_elev=16.0, sky_rot=120.0, dust=2.5, ozone=1.0, sky_alt=40.0):
    """Nishita sky (ambient) + separate warm sun lamp along sun_dir (direction TO the sun)."""
    if SKYROT_OVERRIDE is not None:
        sky_rot = float(SKYROT_OVERRIDE)
    world = bpy.data.worlds.new("PreviewSky")
    SCENE.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "NISHITA"
    sky.sun_disc = False
    sky.sun_elevation = radians(sky_elev)
    sky.sun_rotation = radians(sky_rot)
    sky.altitude = sky_alt
    sky.air_density = 1.0
    sky.dust_density = dust
    sky.ozone_density = ozone
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = sky_strength
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    # sun lamp
    ld = bpy.data.lights.new("Sun", "SUN")
    ld.energy = sun_energy
    ld.color = sun_color
    ld.angle = radians(sun_angle)
    sun = bpy.data.objects.new("Sun", ld)
    link(sun)
    d = Vector(sun_dir).normalized()
    sun.rotation_mode = "QUATERNION"
    sun.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)


def add_fill(name, loc, target, energy, color=(1.0, 0.86, 0.72), size=8.0):
    """large soft area fill (bounce light from camera side) — preview only."""
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = energy
    ld.color = color
    ld.shape = "DISK"
    ld.size = size
    ob = bpy.data.objects.new(name, ld)
    link(ob)
    ob.location = Vector(loc)
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y")
    return ob


def add_emitter_plane(name, pts, color, strength):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1.0)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return add_quad(name, pts, mat)


# ============================================================================
#  GLB assets -> linked instances
# ============================================================================
def load_asset(key):
    if key in ASSETS:
        return ASSETS[key]
    path = os.path.join(MODELS, key + ".glb")
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    meshes = []
    for o in new:
        if o.type == "MESH":
            o.data.use_fake_user = True
            meshes.append((o.data, o.matrix_world.copy()))
    for o in new:
        bpy.data.objects.remove(o, do_unlink=True)
    ASSETS[key] = meshes
    return meshes


def place(asset, loc, rot_z=0.0, scale=1.0, tilt_x=0.0, tilt_y=0.0, nonuniform=None):
    if nonuniform:
        scl = Matrix.Diagonal((nonuniform[0], nonuniform[1], nonuniform[2], 1.0))
    else:
        scl = Matrix.Diagonal((scale, scale, scale, 1.0))
    M = Matrix.Translation(Vector(loc)) @ Matrix.Rotation(rot_z, 4, "Z") @ Matrix.Rotation(tilt_x, 4, "X") @ Matrix.Rotation(tilt_y, 4, "Y") @ scl
    for me, local in asset:
        ob = bpy.data.objects.new(me.name + "_i", me)
        link(ob)
        ob.matrix_world = M @ local


def soften_imported_alpha():
    """For Cycles previews: feed the leaf texture's own alpha (soft) into Principled instead of the MASK math node."""
    n = 0
    for mat in bpy.data.materials:
        if not mat.use_nodes:
            continue
        nt = mat.node_tree
        for node in list(nt.nodes):
            if node.type != "BSDF_PRINCIPLED":
                continue
            inp = node.inputs.get("Alpha")
            if inp is None or not inp.is_linked:
                continue
            cur = inp.links[0].from_socket
            start = cur
            for _ in range(5):
                nd = cur.node
                if nd.type == "MATH" and nd.operation in ("GREATER_THAN", "LESS_THAN", "ROUND", "SUBTRACT", "MULTIPLY"):
                    cand = None
                    for i in nd.inputs[:2]:
                        if i.is_linked:
                            cand = i.links[0].from_socket
                            break
                    if cand is None:
                        break
                    cur = cand
                else:
                    break
            if cur != start:
                nt.links.new(cur, inp)
                n += 1
    print("[render] softened alpha on %d imported materials" % n)


def scatter(asset, rng, count, sampler, scale=(0.8, 1.2), rot=True, tilt=0.0):
    for _ in range(count):
        x, y, z = sampler(rng)
        place(asset, (x, y, z), rot_z=(rng.uniform(0, 2 * pi) if rot else 0.0), scale=rng.uniform(*scale),
              tilt_x=rng.uniform(-tilt, tilt), tilt_y=rng.uniform(-tilt, tilt))


# ============================================================================
#  SCENE: LINEUP
# ============================================================================
def scene_lineup(render=True, out_path=None):
    reset()
    rng = random.Random(20261)
    # ---- ground: soft lawn ----
    lawn = tex_mat("Preview_Lawn", "../preview/preview_lawn.jpg", tint=(1.0, 1.0, 1.0), rough=0.95, spec=0.10, bump=0.22, bump_scale=38.0)
    add_plane("Lawn", -46, 50, -24, 22, 0.0, 6.5, lawn)
    # ---- far hills (silhouette curtains) ----
    add_ridge("Hill_Far", y=34.0, base=2.2, amp=5.5, freq=0.055, phase=1.3, color=(0.115, 0.17, 0.16), x0=-70, x1=78)
    add_ridge("Hill_Mid", y=24.0, base=1.0, amp=3.6, freq=0.085, phase=4.1, color=(0.07, 0.115, 0.085), x0=-60, x1=66)
    # ---- species placement: back row (Y=-4.0), front row (Y=+3.6) ----
    back = [("bamboo", -18.9, -2.4, 0.6, 1.04), ("pine", -13.4, -4.8, 0.35, 1.0), ("fir", -8.6, -5.0, 1.0, 1.0),
            ("maple", -3.7, -4.3, 2.2, 1.0), ("ginkgo", 1.1, -4.8, 0.4, 1.0), ("camphor", 6.0, -4.3, 3.1, 1.02),
            ("willow", 11.2, -4.2, -0.25, 1.0)]
    front = [("shrub", -14.6, 3.2, 0.3, 1.02), ("reeds", -10.6, 3.6, 0.2, 1.0), ("flowers", -6.9, 3.9, 0.5, 1.05),
             ("grass", -3.9, 3.8, 0.0, 1.25), ("rock", -0.9, 3.2, 0.25, 1.05), ("flowers", 2.1, 3.9, 2.1, 1.0),
             ("grass", 4.7, 3.5, 1.1, 1.2), ("reeds", 7.3, 3.7, 1.4, 0.94), ("rock", 10.0, 3.0, 1.1, 0.62),
             ("shrub", 12.2, 3.1, 1.7, 0.94), ("grass", 14.6, 3.6, 0.3, 1.2), ("flowers", 16.3, 3.9, 0.8, 1.0)]
    for (key, x, y, rz, sc) in back + front:
        place(load_asset(key), (x, y, 0.0), rot_z=rz, scale=sc)
    # scattered ground cover (grass + flowers) — kept clear of the immediate front strip
    def lawn_pt(r):
        return (r.uniform(-20.0, 19.5), r.uniform(-8.0, 7.6), 0.0)
    scatter(load_asset("grass"), rng, 380, lawn_pt, scale=(0.9, 1.70), tilt=0.05)
    scatter(load_asset("flowers"), rng, 80, lawn_pt, scale=(0.9, 1.35), tilt=0.04)
    scatter(load_asset("rock"), rng, 3, lambda r: (r.choice([-8.2, 5.8, 15.0]), r.uniform(0.2, 1.8), 0.0), scale=(0.34, 0.46))
    # ---- lighting: warm late-afternoon sun from front-right ----
    sun_dir = (-0.62, 0.55, 0.38)
    setup_world(sun_dir, sky_strength=0.36, sun_energy=5.6, sun_color=(1.0, 0.77, 0.54), sun_angle=1.5, sky_elev=22.0, sky_rot=220.0, dust=1.4, ozone=1.4)
    add_fill("Fill", (-5.0, 22.0, 9.0), (0.0, -2.0, 4.5), energy=220.0, color=(0.78, 0.87, 1.0), size=14.0)
    add_cam((0.2, 25.2, 5.7), (0.2, -1.2, 5.05), lens=23.0)
    setup_render(SAMPLES, RES_X, RES_Y, exposure=EXPOSURE, look=LOOK)
    if render:
        out = out_path or (os.path.join(WIP_DIR, "lineup_fast.png") if FAST else os.path.join(PREV_DIR, "lineup.png"))
        render_to(out)


def add_ridge(name, y, base, amp, freq, phase, color, x0=-70, x1=70, seed=1):
    rng = random.Random(seed)
    n = 80
    verts, faces, uvs = [], [], []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        h = base + amp * (0.5 + 0.5 * sin(x * freq + phase)) + 0.35 * amp * sin(x * freq * 2.7 + phase * 2.3) + 0.16 * amp * sin(x * freq * 6.1 + phase)
        verts.append((x, y, -2.0))
        verts.append((x, y + 0.4, h))
    for i in range(n):
        a = i * 2
        faces.append((a, a + 2, a + 3, a + 1))
        uvs.append([(0, 0), (0, 0), (1, 1), (1, 1)])
    mat = principled("Mat_" + name, color, rough=1.0, spec=0.0)
    return grid_mesh(name, verts, faces, uvs, mat=mat, smooth=True)


# ============================================================================
#  SCENE: FOREST ROAD (chase-camera at ~7.6 m, golden hour)
# ============================================================================
def road_x(y):
    return 1.45 * sin((y + 4.0) * 0.105) + 0.012 * (y - 10.0)


def scene_forest(render=True, out_path=None):
    reset()
    rng = random.Random(77123)
    floor = tex_mat("Preview_ForestFloor", "forest_ground_04_diff_1k.jpg", tint=(0.70, 0.80, 0.48), rough=0.96, spec=0.12, bump=0.35, bump_scale=22.0)
    pathm = tex_mat("Preview_Road", "grass_path_2_diff_1k.jpg", tint=(0.70, 0.58, 0.42), rough=0.93, spec=0.15, bump=0.3, bump_scale=30.0)
    shoulder_m = tex_mat("Preview_Shoulder", "brown_mud_leaves_01_diff_1k.jpg", tint=(0.66, 0.60, 0.42), rough=0.96, spec=0.10, bump=0.3, bump_scale=26.0)
    add_plane("ForestFloor", -75, 75, -95, 22, 0.0, 5.0, floor, res=1)
    add_strip("Road", road_x, 19.0, -66.0, 4.6, 0.035, 2.30, 3.2, pathm, step=2.0)
    # soft dirt shoulders
    add_strip("ShoulderL", lambda y: road_x(y) - 3.35, 19.0, -66.0, 1.9, 0.026, 1.6, 3.0, shoulder_m, step=2.4)
    add_strip("ShoulderR", lambda y: road_x(y) + 3.35, 19.0, -66.0, 1.9, 0.026, 1.6, 3.0, shoulder_m, step=2.4)
    # far hills, layered for aerial perspective
    add_ridge("HillFar", y=-128.0, base=7.0, amp=11.0, freq=0.040, phase=2.1, color=(0.135, 0.175, 0.190), x0=-120, x1=120, seed=5)
    add_ridge("HillMid", y=-94.0, base=3.5, amp=8.0, freq=0.060, phase=0.4, color=(0.070, 0.100, 0.080), x0=-105, x1=105, seed=6)
    add_ridge("HillNear", y=-72.0, base=1.5, amp=5.0, freq=0.090, phase=3.7, color=(0.044, 0.070, 0.046), x0=-90, x1=90, seed=7)
    # ---- trees (key, x, y, rot_z, scale) ----
    trees = [
        ("fir", -9.6, -0.8, 0.4, 0.96), ("pine", -7.9, -7.4, 2.1, 1.0), ("maple", -7.3, -13.6, 3.3, 1.0),
        ("camphor", -9.9, -19.8, 1.2, 0.97), ("ginkgo", -7.4, -26.2, 0.3, 1.0), ("fir", -11.6, -32.0, 2.9, 1.06),
        ("pine", -8.6, -37.6, 4.0, 1.02), ("maple", -12.2, -43.0, 0.9, 1.04), ("camphor", -9.2, -49.5, 2.2, 1.0),
        ("fir", -14.2, -55.5, 1.0, 1.1), ("fir", -16.0, -12.5, 2.2, 1.04), ("ginkgo", -15.2, -29.0, 1.4, 1.0),
        ("camphor", 10.3, 2.2, 4.0, 1.0), ("pine", 8.8, -4.8, 1.2, 1.02), ("maple", 7.5, -11.0, 0.2, 0.98),
        ("ginkgo", 9.6, -17.2, 2.6, 0.95), ("fir", 10.8, -23.6, 0.8, 1.05), ("pine", 8.4, -30.2, 3.1, 1.03),
        ("camphor", 12.0, -36.6, 1.9, 1.05), ("maple", 8.8, -42.8, 2.7, 1.05), ("fir", 13.4, -48.6, 0.1, 1.1),
        ("camphor", 16.2, -15.5, 0.6, 1.0), ("fir", 15.4, -30.0, 2.2, 1.04),
        ("pine", 10.4, -54.6, 4.4, 1.08),
    ]
    for (key, x, y, rz, sc) in trees:
        place(load_asset(key), (x, y, 0.0), rot_z=rz, scale=sc)
    # understory shrubs / reeds / rocks along the road
    for (key, x, y, rz, sc) in [
        ("shrub", -4.6, 4.6, 0.4, 1.0), ("shrub", -5.0, -3.6, 1.6, 0.92), ("shrub", -4.8, -14.2, 2.1, 1.0), ("shrub", -5.4, -23.5, 0.7, 1.06),
        ("shrub", 5.0, -0.2, 2.8, 1.0), ("shrub", 4.9, -8.6, 0.3, 0.94), ("shrub", 5.6, -18.8, 1.2, 1.05), ("shrub", 5.2, -27.0, 2.2, 1.0),
        ("shrub", -5.1, 8.2, 1.1, 1.08), ("shrub", 5.4, 7.0, 0.2, 1.05), ("shrub", -5.8, -10.2, 2.4, 1.0),
        ("shrub", 6.2, -23.6, 0.9, 1.0), ("shrub", 5.4, 10.6, 1.7, 0.95), ("shrub", -5.2, 12.2, 0.2, 1.0),
        ("reeds", -4.7, -5.6, 0.3, 0.96), ("reeds", 5.0, -14.6, 1.1, 0.9), ("reeds", -4.9, 1.6, 2.0, 0.85),
        ("rock", 4.3, 4.8, 0.5, 1.0), ("rock", -4.4, -1.8, 2.0, 0.82), ("rock", 4.7, -6.6, 1.0, 0.72),
        ("rock", -4.3, -10.8, 3.0, 0.95), ("rock", 5.1, -21.5, 4.0, 0.85), ("rock", -4.7, -28.5, 0.0, 0.75),
    ]:
        place(load_asset(key), (x, y, 0.0), rot_z=rz, scale=sc)
    # grass & flowers along the road verges
    def verge_pt(r):
        y = r.uniform(-34.0, 12.0)
        side = r.choice((-1, 1))
        d = r.uniform(2.55, 9.5) ** 1.0
        return (road_x(y) + side * d, y, 0.02)
    scatter(load_asset("grass"), rng, 880, verge_pt, scale=(1.05, 2.0), tilt=0.06)
    scatter(load_asset("flowers"), rng, 110, verge_pt, scale=(1.0, 1.45), tilt=0.04)
    # ---- golden-hour lighting: low sun ahead-left in image (world +X, -Y): backlit canopy, warm rim, long shadows across road ----
    sun_dir = (0.55, -0.72, 0.24)
    setup_world(sun_dir, sky_strength=0.42, sun_energy=8.2, sun_color=(1.0, 0.58, 0.32), sun_angle=2.0, sky_elev=10.0, sky_rot=214.0, dust=3.8, ozone=1.4)
    add_fill("Fill", (2.0, 15.0, 7.5), (0.5, -8.0, 3.5), energy=float(FILL_OVERRIDE) if FILL_OVERRIDE is not None else 430.0, color=(0.74, 0.82, 1.0), size=15.0)
    cam_x = road_x(15.2) + 0.55
    add_cam((cam_x, 15.2, 7.8), (road_x(-9.0) + 0.0, -9.0, 2.95), lens=26.0)
    setup_render(SAMPLES, RES_X, RES_Y, exposure=EXPOSURE, look=LOOK)
    if render:
        out = out_path or (os.path.join(WIP_DIR, "forest_fast.png") if FAST else os.path.join(PREV_DIR, "forest_truck.png"))
        render_to(out)


# ============================================================================
#  SCENE: CANAL WITH WILLOW CURTAINS (boat-level camera ~2.8 m)
# ============================================================================
def add_house(name, x, y, w, d, h, roof_h, rot_z, wall_mat, roof_mat, wood_mat, tile=2.0, roof_tile=1.6):
    """Simple Jiangnan house: white plaster body, dark tiled gable roof (ridge along local Y), dark windows/door on the canal-facing wall."""
    z0 = 0.38
    # body
    add_box(name + "_Body", x, y, z0, w, d, h, wall_mat, rot_z=rot_z, tile=tile, uv_off=(x * 0.13, y * 0.17))
    R = Matrix.Rotation(rot_z, 2)
    C = Vector((x, y))

    def W(lx, ly, lz):
        p = R @ Vector((lx, ly)) + C
        return Vector((p.x, p.y, lz))

    # roof: eaves at x = +-(w/2+0.55), z = z0+h-0.08 ; ridge at x=0, z = z0+h+roof_h
    for sd in (-1, 1):
        e0 = W(sd * (w / 2 + 0.55), -d / 2 - 0.5, z0 + h - 0.10)
        e1 = W(sd * (w / 2 + 0.55), d / 2 + 0.5, z0 + h - 0.10)
        r0 = W(0.0, -d / 2 - 0.5, z0 + h + roof_h)
        r1 = W(0.0, d / 2 + 0.5, z0 + h + roof_h)
        if sd == 1:
            add_quad(name + "_RoofR", [e0, e1, r1, r0], roof_mat, uv=((0, 0), (d / roof_tile + 1, 0), (d / roof_tile + 1, 3.2), (0, 3.2)))
        else:
            add_quad(name + "_RoofL", [e1, e0, r0, r1], roof_mat, uv=((0, 0), (d / roof_tile + 1, 0), (d / roof_tile + 1, 3.2), (0, 3.2)))
    # gable triangles
    for sd in (-1, 1):
        a = W(-w / 2, sd * d / 2, z0 + h)
        b = W(w / 2, sd * d / 2, z0 + h)
        c = W(0.0, sd * d / 2, z0 + h + roof_h - 0.04)
        mat = wall_mat
        if sd == 1:
            grid_mesh(name + "_GableA", [tuple(a), tuple(b), tuple(c)], [(0, 1, 2)], [[(0, 0), (1, 0), (0.5, 0.6)]], mat=mat)
        else:
            grid_mesh(name + "_GableB", [tuple(b), tuple(a), tuple(c)], [(0, 1, 2)], [[(0, 0), (1, 0), (0.5, 0.6)]], mat=mat)
    # ridge beam
    add_box(name + "_Ridge", *((W(0, 0, z0 + h + roof_h - 0.02)).xy), 0.0 + (z0 + h + roof_h - 0.02), 0.30, d + 1.05, 0.16, roof_mat, rot_z=rot_z, tile=roof_tile)
    # windows & door on the canal-facing side (local -x if house is left of canal? we pass side=-1/1)
    return R, C


def window_panel(name, house_R, house_C, lx, ly, z0, w, h, depth, mat, facing_lx):
    """thin dark panel slightly proud of the wall plane at local x = facing_lx."""
    R = house_R
    C = house_C

    def W(lx_, ly_, lz_):
        p = R @ Vector((lx_, ly_)) + C
        return (p.x, p.y, lz_)

    sx = facing_lx
    a = W(sx, ly - w / 2, z0)
    b = W(sx, ly + w / 2, z0)
    c = W(sx, ly + w / 2, z0 + h)
    d = W(sx, ly - w / 2, z0 + h)
    off = Vector((cos(0) * 0, 0, 0))
    return add_quad(name, [a, b, c, d], mat, uv=((0, 0), (1, 0), (1, 1), (0, 1)))


def panel_y(name, house_R, house_C, lx, ly, z0, w, h, mat):
    """flat panel on a wall plane facing local +Y (the gable end that faces the approaching camera)."""
    R, C = house_R, house_C

    def W(lx_, ly_, lz_):
        p = R @ Vector((lx_, ly_)) + C
        return (p.x, p.y, lz_)

    a = W(lx - w / 2, ly, z0)
    b = W(lx + w / 2, ly, z0)
    c = W(lx + w / 2, ly, z0 + h)
    d = W(lx - w / 2, ly, z0 + h)
    return add_quad(name, [a, b, c, d], mat, uv=((0, 0), (1, 0), (1, 1), (0, 1)))


def add_bridge(name, yc, stone_mat, deck_mat=None, width=3.2, arch_r=2.35, deck_z=2.95, span=10.0):
    z0 = 0.38
    deck_mat = deck_mat or stone_mat
    # abutments
    for sd in (-1, 1):
        cx = sd * (arch_r + (span - arch_r) / 2 + 0.05)
        add_box(name + "_Abut%d" % sd, cx, yc, z0 - 0.3, span - arch_r + 0.2, width, deck_z - z0 + 0.3, stone_mat, tile=1.5, uv_off=(0.3 + sd * 0.2, 0.1))
    # arch ring (segmental semicircle, slightly elliptical)
    n = 22
    verts, faces, uvs = [], [], []
    for i in range(n + 1):
        th = pi * i / n
        for rr, yy in ((arch_r, -width / 2), (arch_r + 0.42, -width / 2), (arch_r, width / 2), (arch_r + 0.42, width / 2)):
            x = cos(th) * rr * 1.0
            z = z0 + sin(th) * rr * 0.94
            verts.append((x, yc + yy, z))
    # ring faces: front (y-), back (y+), intrados, extrados
    for i in range(n):
        a = i * 4
        b = (i + 1) * 4
        # front face (y = -width/2): indices 0,1
        faces.append((a + 0, b + 0, b + 1, a + 1)); uvs.append([(i * 0.25, 0), ((i + 1) * 0.25, 0), ((i + 1) * 0.25, 0.3), (i * 0.25, 0.3)])
        # back face
        faces.append((a + 3, b + 3, b + 2, a + 2)); uvs.append([(i * 0.25, 0), ((i + 1) * 0.25, 0), ((i + 1) * 0.25, 0.3), (i * 0.25, 0.3)])
        # intrados (underside, indices 0,2)
        faces.append((a + 2, b + 2, b + 0, a + 0)); uvs.append([(i * 0.25, 0), ((i + 1) * 0.25, 0), ((i + 1) * 0.25, 2.0), (i * 0.25, 2.0)])
        # extrados (top, indices 1,3)
        faces.append((a + 1, b + 1, b + 3, a + 3)); uvs.append([(i * 0.25, 0), ((i + 1) * 0.25, 0), ((i + 1) * 0.25, 2.0), (i * 0.25, 2.0)])
    grid_mesh(name + "_Arch", verts, faces, uvs, mat=stone_mat, smooth=True)
    # deck slab
    add_box(name + "_Deck", 0.0, yc, deck_z - 0.28, 2 * span, width + 0.5, 0.32, deck_mat, tile=1.6)
    # parapets
    for sd in (-1, 1):
        add_box(name + "_Parapet%d" % sd, 0.0, yc + sd * (width / 2 + 0.08), deck_z + 0.04, 2 * span, 0.22, 0.62, stone_mat, tile=1.3, uv_off=(0.2 * sd, 0.1))
    # parapet posts
    for sd in (-1, 1):
        for k in range(-2, 3):
            add_box(name + "_Post%d_%d" % (sd, k + 2), k * 2.5, yc + sd * (width / 2 + 0.08), deck_z + 0.62, 0.34, 0.30, 0.24, stone_mat, tile=1.0)


def add_water(name, x0, x1, y0, y1, z=0.0, nx=28, ny=220, amp=0.012):
    mat = bpy.data.materials.new(name + "_Mat")
    mat.use_nodes = True
    nt = mat.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.012, 0.032, 0.028, 1.0)
    b.inputs["Roughness"].default_value = 0.035
    b.inputs["IOR"].default_value = 1.333
    b.inputs["Specular IOR Level"].default_value = 0.55
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 1.0, 1.0)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3.2
    noise.inputs["Detail"].default_value = 3.0
    noise.inputs["Roughness"].default_value = 0.55
    bn = nt.nodes.new("ShaderNodeBump")
    bn.inputs["Strength"].default_value = 0.10
    bn.inputs["Distance"].default_value = 0.05
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], bn.inputs["Height"])
    nt.links.new(bn.outputs["Normal"], b.inputs["Normal"])
    verts, faces, uvs = [], [], []
    for j in range(ny + 1):
        y = y0 + (y1 - y0) * j / ny
        for i in range(nx + 1):
            x = x0 + (x1 - x0) * i / nx
            zz = z + amp * (sin(x * 2.1 + y * 0.9) + 0.6 * sin(y * 2.3 - x * 1.3 + 1.2) + 0.4 * sin(y * 4.1 + x * 3.3))
            verts.append((x, y, zz))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            faces.append((a, a + 1, a + nx + 2, a + nx + 1))
            uvs.append([(0, 0)] * 4)
    return grid_mesh(name, verts, faces, uvs, mat=mat, smooth=True)


def scene_canal(render=True, out_path=None):
    reset()
    rng = random.Random(31415)
    bank_z = 0.38
    earth = tex_mat("Preview_BankEarth", "brown_mud_leaves_01_diff_1k.jpg", tint=(0.74, 0.80, 0.62), rough=0.95, spec=0.12, bump=0.35, bump_scale=24.0)
    stone = tex_mat("Preview_QuayStone", "mossy_rock_diff_1k.jpg", tint=(0.80, 0.83, 0.80), rough=0.86, spec=0.25, bump=0.45, bump_scale=18.0)
    capstone = tex_mat("Preview_CapStone", "mossy_rock_diff_1k.jpg", tint=(0.92, 0.92, 0.88), rough=0.80, spec=0.3, bump=0.35, bump_scale=14.0)
    wall_plaster = principled("Preview_WhiteWall", (0.72, 0.71, 0.66), rough=0.90, spec=0.2)
    roof_tile = principled("Preview_RoofTile", (0.048, 0.050, 0.055), rough=0.62, spec=0.35)
    wood_dark = principled("Preview_WoodDark", (0.035, 0.026, 0.020), rough=0.7, spec=0.25)
    # add subtle plaster/roof bump
    for m, sc_, st_ in ((wall_plaster, 6.0, 0.18), (roof_tile, 22.0, 0.5)):
        nt = m.node_tree
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = sc_
        nz.inputs["Detail"].default_value = 5.0
        bn = nt.nodes.new("ShaderNodeBump")
        bn.inputs["Strength"].default_value = st_
        bn.inputs["Distance"].default_value = 0.04
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        nt.links.new(nz.outputs["Fac"], bn.inputs["Height"])
        nt.links.new(bn.outputs["Normal"], nt.nodes["Principled BSDF"].inputs["Normal"])
    # ---- water & banks ----
    add_water("CanalWater", -3.2, 2.8, -66.0, 24.0, z=0.0)
    add_plane("BankL", -34.0, -2.85, -62.0, 24.0, bank_z, 4.0, earth, res=2)
    add_plane("BankR", 2.30, 34.0, -62.0, 24.0, bank_z, 4.0, earth, res=2)
    # quay walls
    add_box("QuayL", -2.78, -19.0, -1.2, 0.46, 86.0, bank_z + 1.2, stone, tile=2.2, uv_off=(0.2, 0.1))
    add_box("QuayR", 2.20, -19.0, -1.2, 0.46, 86.0, bank_z + 1.2, stone, tile=2.2, uv_off=(0.7, 0.4))
    # cap stones on quay tops
    add_box("CapL", -2.78, -19.0, bank_z - 0.02, 0.60, 86.0, 0.12, capstone, tile=1.4, uv_off=(0.1, 0.2))
    add_box("CapR", 2.20, -19.0, bank_z - 0.02, 0.60, 86.0, 0.12, capstone, tile=1.4, uv_off=(0.5, 0.3))
    # ---- bridge (stone arch, close enough to read clearly) ----
    add_bridge("Bridge", yc=-10.8, stone_mat=capstone, deck_mat=stone, width=3.4, arch_r=2.5, deck_z=3.15, span=12.0)
    # ---- houses: white plaster, dark tile roofs, timber-framed dark windows; two rows per bank ----
    wood_frame = principled("Preview_WoodFrame", (0.12, 0.080, 0.052), rough=0.75, spec=0.2)
    wall_cream = principled("Preview_CreamWall", (0.64, 0.60, 0.52), rough=0.92, spec=0.18)
    damp = principled("Preview_DampBand", (0.20, 0.21, 0.18), rough=0.92, spec=0.15)
    for m, sc_, st_ in ((wall_cream, 6.0, 0.18), (wood_frame, 14.0, 0.25), (damp, 8.0, 0.2)):
        nt = m.node_tree
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = sc_
        nz.inputs["Detail"].default_value = 5.0
        bn = nt.nodes.new("ShaderNodeBump")
        bn.inputs["Strength"].default_value = st_
        bn.inputs["Distance"].default_value = 0.04
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        nt.links.new(nz.outputs["Fac"], bn.inputs["Height"])
        nt.links.new(bn.outputs["Normal"], nt.nodes["Principled BSDF"].inputs["Normal"])
    house_defs = [
        # side, x, y, w, d, h, roof_h, wall material, windows
        ("L", -9.2, -5.6, 4.6, 7.6, 3.3, 1.8, wall_plaster, True),
        ("L", -13.2, -11.8, 5.2, 8.4, 5.0, 2.1, wall_cream, False),
        ("L", -9.8, -17.0, 5.0, 8.6, 3.9, 2.0, wall_plaster, True),
        ("L", -13.6, -24.5, 5.0, 8.4, 4.7, 2.0, wall_cream, False),
        ("L", -9.4, -29.0, 4.6, 8.0, 3.4, 1.8, wall_plaster, True),
        ("R", 9.3, -6.0, 4.8, 7.8, 3.5, 1.8, wall_plaster, True),
        ("R", 13.3, -12.4, 5.2, 8.4, 5.1, 2.1, wall_cream, False),
        ("R", 10.0, -17.6, 5.0, 8.6, 4.1, 2.0, wall_plaster, True),
        ("R", 13.6, -25.0, 5.0, 8.4, 4.8, 2.0, wall_cream, False),
        ("R", 9.8, -29.6, 4.4, 8.0, 3.5, 1.8, wall_cream, True),
    ]
    for hi, (side, x, y, w, d, h, rh, wmat, wins) in enumerate(house_defs):
        R, C = add_house("House%s_%d" % (side, hi), x, y, w, d, h, rh, 0.0, wmat, roof_tile, wood_dark)
        sgn = 1 if side == "L" else -1   # canal-facing wall local x
        wx = sgn * (w / 2 + 0.02)
        # dark timber eave band + damp/moss band near the water line
        window_panel("Band%s_%d" % (side, hi), R, C, sgn * (w / 2 + 0.03), 0.0, bank_z + h - 0.66, d + 0.04, 0.22, 0.0, wood_dark, wx)
        window_panel("Damp%s_%d" % (side, hi), R, C, sgn * (w / 2 + 0.03), 0.0, bank_z, d + 0.04, 0.52, 0.0, damp, wx)
        # gable end facing the approaching camera (+Y): timber bands + two shuttered windows
        ey = d / 2 + 0.02
        panel_y("BandY%s_%d" % (side, hi), R, C, 0.0, ey + 0.012, bank_z + h - 0.66, w + 0.04, 0.22, wood_dark)
        panel_y("DampY%s_%d" % (side, hi), R, C, 0.0, ey + 0.012, bank_z, w + 0.04, 0.52, damp)
        for k, lxw in enumerate((-w * 0.22, w * 0.22)):
            if h < 3.3 and k == 0 and side == "R":
                continue
            panel_y("WinYF%s_%d_%d" % (side, hi, k), R, C, lxw, ey + 0.016, bank_z + 1.26, 1.16, 1.36, wood_frame)
            panel_y("WinY%s_%d_%d" % (side, hi, k), R, C, lxw, ey + 0.03, bank_z + 1.32, 0.88, 1.24, wood_dark)
        if wins:
            for k, ly in enumerate((-d * 0.27, 0.0, d * 0.27)):
                if k == 1:
                    window_panel("WinF%s_%d" % (side, hi), R, C, sgn * (w / 2 + 0.035), ly, bank_z + 1.08, 1.18, 1.42, 0.0, wood_frame, wx)
                    window_panel("Win%s_%d" % (side, hi), R, C, sgn * (w / 2 + 0.05), ly, bank_z + 1.14, 0.92, 1.28, 0.0, wood_dark, wx)
                else:
                    window_panel("WinF%s_%d_%d" % (side, hi, k), R, C, sgn * (w / 2 + 0.035), ly, bank_z + 1.28, 1.12, 1.34, 0.0, wood_frame, wx)
                    window_panel("Win%s_%d_%d" % (side, hi, k), R, C, sgn * (w / 2 + 0.05), ly, bank_z + 1.34, 0.88, 1.22, 0.0, wood_dark, wx)
            ly_door = -d * 0.36 if side == "L" else d * 0.36
            window_panel("DoorF%s_%d" % (side, hi), R, C, sgn * (w / 2 + 0.035), ly_door, bank_z, 1.22, 2.18, 0.0, wood_frame, wx)
            window_panel("Door%s_%d" % (side, hi), R, C, sgn * (w / 2 + 0.05), ly_door, bank_z, 0.96, 2.02, 0.0, wood_dark, wx)
    # ---- distant hills ----
    add_ridge("HillFarC", y=-86.0, base=8.5, amp=10.0, freq=0.040, phase=0.8, color=(0.125, 0.165, 0.175), x0=-110, x1=110, seed=15)
    add_ridge("HillMidC", y=-62.0, base=2.5, amp=6.5, freq=0.070, phase=3.0, color=(0.052, 0.080, 0.070), x0=-90, x1=90, seed=16)
    # ---- vegetation ----
    BZ = bank_z
    # (key, x, y, z, rot_z, scale, nonuniform)
    big = [
        ("willow", -5.05, 1.9, BZ, -0.08, 1.04, None),     # hero willow, left bank, leaning over the canal (+x)
        ("willow", -6.3, -17.2, BZ, 0.16, 1.0, None),      # left bank behind the bridge
        ("willow", 5.6, -2.9, BZ, pi + 0.10, 0.98, None),  # right bank near, leaning toward -x
        ("willow", 5.5, -25.2, BZ, pi - 0.12, 1.0, None),  # right bank far
        ("willow", -6.0, -34.5, BZ, 0.05, 1.02, None),
        ("camphor", 11.6, -4.8, BZ, 1.1, 0.96, None),
        ("camphor", -12.0, -13.4, BZ, 2.4, 1.0, None),
        ("bamboo", 6.0, 2.3, BZ, 0.9, 0.95, None),
        ("bamboo", -7.2, -24.0, BZ, 2.1, 0.92, None),
        ("bamboo", 7.2, -14.8, BZ, 0.4, 0.86, None),
        ("ginkgo", 11.2, -20.6, BZ, 0.5, 0.92, None),
        ("maple", -11.2, -29.2, BZ, 1.7, 0.95, None),
    ]
    for (key, x, y, z, rz, sc, nonu) in big:
        place(load_asset(key), (x, y, z), rot_z=rz, scale=sc, nonuniform=nonu)
    # shrubs on the bank tops
    for (x, y, z, rz, sc) in [(-3.9, 5.6, BZ, 0.3, 0.9), (-4.2, -2.8, BZ, 1.4, 0.86), (-4.1, -13.4, BZ, 2.2, 0.92), (-4.4, -20.0, BZ, 0.8, 0.9),
                              (-4.0, -29.5, BZ, 1.9, 0.95), (3.5, -0.4, BZ, 2.7, 0.86), (3.7, -7.8, BZ, 0.5, 0.92), (3.8, -16.0, BZ, 1.2, 0.86),
                              (3.9, -28.0, BZ, 0.2, 0.95), (4.0, -34.0, BZ, 1.5, 0.9), (-3.6, 9.0, BZ, 1.0, 0.8)]:
        place(load_asset("shrub"), (x, y, z), rot_z=rz, scale=sc)
    # reeds at the water's edge (clumps emerge from shallow water beside the quay)
    for (x, y, z, rz, sc) in [(-2.25, 4.6, -0.05, 0.3, 0.86), (-2.15, -1.6, -0.05, 1.2, 1.0), (-2.25, -6.4, -0.05, 2.1, 0.92),
                              (-2.2, -14.6, -0.05, 0.7, 0.95), (1.86, 2.6, -0.05, 2.6, 0.9), (1.82, -3.0, -0.05, 0.2, 1.02),
                              (1.86, -9.6, -0.05, 1.5, 0.95), (1.86, -19.4, -0.05, 0.9, 0.9), (-2.2, -27.0, -0.05, 0.4, 0.9)]:
        place(load_asset("reeds"), (x, y, z), rot_z=rz, scale=sc)
    # moss rocks at the water edge and on the bank
    for (x, y, z, rz, sc) in [(-2.35, 1.0, -0.14, 0.4, 0.72), (1.95, -13.2, -0.12, 2.0, 0.62), (-2.25, -8.6, -0.10, 1.0, 0.5),
                              (-3.7, 7.0, BZ, 0.6, 0.82), (4.0, 4.6, BZ, 2.2, 0.75), (-4.3, -15.8, BZ, 1.4, 0.68), (4.2, -23.0, BZ, 0.3, 0.72)]:
        place(load_asset("rock"), (x, y, z), rot_z=rz, scale=sc)
    # grass + flowers on both bank tops
    def bank_pt(r):
        side = r.choice((-1, 1))
        if side < 0:
            x = r.uniform(-8.8, -3.0)
        else:
            x = r.uniform(2.55, 8.8)
        y = r.uniform(-30.0, 12.5)
        return (x, y, BZ - 0.01)
    scatter(load_asset("grass"), rng, 340, bank_pt, scale=(1.0, 1.8), tilt=0.06)
    scatter(load_asset("flowers"), rng, 76, bank_pt, scale=(0.95, 1.4), tilt=0.04)
    # ---- lighting: warm low sun ahead-left in image (world +X): hero willow front-lit, bridge & water glowing ----
    sun_dir = (0.60, -0.62, 0.27)
    setup_world(sun_dir, sky_strength=0.42, sun_energy=7.4, sun_color=(1.0, 0.62, 0.36), sun_angle=1.7, sky_elev=10.5, sky_rot=214.0, dust=3.4, ozone=1.4)
    add_fill("Fill", (-2.5, 12.5, 7.5), (-0.3, -6.0, 3.0), energy=float(FILL_OVERRIDE) if FILL_OVERRIDE is not None else 330.0, color=(0.78, 0.86, 1.0), size=13.0)
    add_cam((0.75, 12.4, 2.72), (-0.25, -5.5, 3.35), lens=25.0)
    setup_render(SAMPLES, RES_X, RES_Y, exposure=EXPOSURE, look=LOOK)
    if render:
        out = out_path or (os.path.join(WIP_DIR, "canal_fast.png") if FAST else os.path.join(PREV_DIR, "canal_willow.png"))
        render_to(out)


# ============================================================================
#  SCENE: KIT OVERVIEW (modular PCG pieces: trunks, branches, culm, leaf-card sets, rocks)
# ============================================================================
def scene_kit(render=True, out_path=None):
    reset()
    rng = random.Random(5150)
    lawn = tex_mat("Preview_KitLawn", "../preview/preview_lawn.jpg", tint=(0.97, 0.98, 0.95), rough=0.95, spec=0.10, bump=0.22, bump_scale=38.0)
    add_plane("KitFloor", -38, 38, -26, 32, 0.0, 7.5, lawn)
    add_ridge("KitHillFar", y=42.0, base=5.5, amp=6.0, freq=0.05, phase=1.2, color=(0.125, 0.165, 0.175), x0=-70, x1=70, seed=21)
    add_ridge("KitHillMid", y=30.0, base=2.0, amp=3.4, freq=0.08, phase=3.9, color=(0.07, 0.10, 0.08), x0=-60, x1=60, seed=22)
    # back row: 6 trunk modules (3.0 m), a 2-module bamboo culm stack (shown at 0.92 -> 5.5 m), 4 branch modules standing upright
    for i, key in enumerate(["pine", "fir", "maple", "ginkgo", "camphor", "willow"]):
        place(load_asset("kit/trunk_" + key), (-4.9 + i * 0.74, 0.3, 0.0), rot_z=0.3 + i * 0.5)
    place(load_asset("kit/bamboo_culm"), (0.15, 0.3, 0.0), rot_z=0.3, scale=0.92)
    place(load_asset("kit/bamboo_culm"), (0.22, 0.3, 2.76), rot_z=1.7, scale=0.92)
    for key, x, y, rz in [("pine", 1.45, 0.6, 0.35), ("fir", 2.55, 0.3, 2.6), ("broadleaf", 3.65, 0.6, 0.9), ("willow", 4.75, 0.3, 2.2)]:
        place(load_asset("kit/branch_" + key), (x, y, 0.08), rot_z=rz, scale=1.05)
    place(load_asset("kit/rock_moss_medium"), (-5.9, 2.0, 0.0), rot_z=0.7, scale=0.92)
    place(load_asset("kit/rock_moss_small"), (5.85, 2.1, 0.0), rot_z=2.0, scale=0.95)
    # leaf-card sets: 2 rows x 4 types at 0.68 scale (1 m cards -> 0.68 m; willow strands 3 m -> 2.04 m hanging)
    rows = [((-3.35, -1.12, 1.12, 3.35), 2.75, ["pine", "fir", "maple", "ginkgo"]),
            ((-3.35, -1.12, 1.12, 3.35), 4.45, ["camphor", "willow", "bamboo", "shrub"])]
    for xs, y, keys in rows:
        for x, key in zip(xs, keys):
            if key == "willow":
                place(load_asset("kit/leafcard_willow"), (x, y, 2.35), rot_z=0.0, scale=0.68)
            else:
                place(load_asset("kit/leafcard_" + key), (x, y, 0.22), rot_z=0.0, scale=0.68)
    for (x, y, s) in [(-5.4, 3.6, 1.1), (-4.6, 5.1, 1.1), (4.6, 5.0, 1.15), (5.5, 3.6, 1.1), (6.2, 0.9, 1.05), (-6.4, 1.0, 1.0)]:
        place(load_asset("grass"), (x, y, 0.0), rot_z=rng.uniform(0, 6.28), scale=s)
    sun_dir = (-0.62, 0.55, 0.38)
    setup_world(sun_dir, sky_strength=0.36, sun_energy=5.8, sun_color=(1.0, 0.77, 0.54), sun_angle=1.5, sky_elev=22.0, sky_rot=220.0, dust=1.4, ozone=1.4)
    add_fill("Fill", (-5.0, 14.0, 9.0), (0.0, 2.0, 2.0), energy=260.0, color=(0.78, 0.87, 1.0), size=14.0)
    add_cam((0.15, 11.2, 4.9), (0.15, 1.9, 1.45), lens=20.5)
    setup_render(SAMPLES, RES_X, RES_Y, exposure=EXPOSURE, look=LOOK)
    if render:
        out = out_path or (os.path.join(WIP_DIR, "kit_fast.png") if FAST else os.path.join(PREV_DIR, "kit_overview.png"))
        render_to(out)


def render_to(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    SCENE.render.filepath = path
    SCENE.render.use_file_extension = False
    t0 = time.time()
    print("[render] rendering %dx%d @ %d samples -> %s" % (RES_X, RES_Y, SAMPLES, path))
    bpy.ops.render.render(write_still=True)
    print("[render] done in %.1fs -> %s (%.0f KB)" % (time.time() - t0, path, os.path.getsize(path) / 1024.0))


def run_scene(name, out_path=None):
    if name == "lineup":
        scene_lineup(out_path=out_path)
    elif name == "forest":
        scene_forest(out_path=out_path)
    elif name == "canal":
        scene_canal(out_path=out_path)
    elif name == "kit":
        scene_kit(out_path=out_path)
    else:
        raise SystemExit("unknown scene: " + name)


def main():
    t0 = time.time()
    names = ["lineup", "forest", "canal"] if SCENE_NAME == "all" else SCENE_NAME.split(",")
    for nm in names:
        outp = None
        if OUT_OVERRIDE:
            if len(names) == 1:
                outp = os.path.abspath(OUT_OVERRIDE)
            else:
                outp = os.path.abspath(OUT_OVERRIDE)
        print("=" * 78)
        print("[preview] scene:", nm, "| fast:", FAST, "| samples:", SAMPLES, "| res:", RES_X, "x", RES_Y)
        print("=" * 78)
        run_scene(nm, out_path=outp)
    print("[preview] all done in %.1fs" % (time.time() - t0))


if __name__ == "__main__":
    main()
