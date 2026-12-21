# -*- coding: utf-8 -*-
"""Preview renderer for the Chongqing landmarks (front / f34 / night, 1000x800, Cycles CPU).
Run: blender -b --factory-startup -P tools/blender/landmarks/cq_render.py -- <slug> [front f34 night]
Outputs -> public/models/landmarks/chongqing/previews/<slug>_<view>.png
The GLB itself is never modified; water/ground/lighting here are preview-only.
"""
import bpy, sys, os, math, json
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cq_kit as K

argv = sys.argv[sys.argv.index('--') + 1:]
slug = argv[0]
views_wanted = argv[1:] or ['front', 'f34', 'night']
night = 'night' in views_wanted

# camera: (cam xyz, target xyz, lens); water = (y0, y1, z) preview-only river in front
CFG = {
    'cq_hongyadong': dict(
        front=((0, -56, 15.5), (0, 0, 17.5), 34),
        f34=((42, -48, 24), (0, 0, 16.5), 36),
        night=((-8, -63, 9.5), (0, 0, 15.5), 34),
        water=(-120, -12.9, 0.03), ground=True,
        lights_night=[((-24, -30, 20), (0, 2, 14), 5200, (1.0, 0.52, 0.22), 18),
                      ((26, -26, 12), (8, 0, 11), 2800, (1.0, 0.58, 0.28), 14),
                      ((0, -10, 36), (0, 4, 22), 2800, (1.0, 0.66, 0.36), 14)],
        exp_night=1.05, backdrop=True),
    'cq_raffles': dict(
        front=((0, -392, 112), (0, 0, 112), 46),
        f34=((162, -300, 135), (0, 0, 106), 41),
        night=((-28, -362, 54), (0, 0, 101), 38),
        water=(-600, -39.3, 0.04), ground=False,
        lights_night=[((-80, -80, 30), (0, 0, 118), 85000, (1.0, 0.58, 0.28), 70),
                      ((85, -55, 160), (0, 0, 160), 12000, (0.86, 0.90, 1.0), 60),
                      ((0, -30, 14), (0, -14, 10), 65000, (1.0, 0.68, 0.36), 40)],
        exp_night=0.95),
    'cq_jiefangbei': dict(
        front=((0, -95, 22), (0, 0, 33), 28),
        f34=((56, -80, 30), (0, 0, 26), 30),
        night=((8, -90, 14), (0, 0, 28), 27),
        water=None, ground=True,
        lights_night=[((-20, -26, 18), (0, 0, 22), 12000, (1.0, 0.64, 0.34), 16),
                      ((24, -22, 12), (0, 0, 12), 6500, (1.0, 0.74, 0.46), 12),
                      ((0, -42, 22), (0, 0, 22), 4200, (0.75, 0.85, 1.0), 18)],
        exp_night=1.35),
    'cq_liziba': dict(
        front=((2, -55, 10), (0, 0, 12), 35),
        f34=((38, -48, 15), (0, 0, 11), 35),
        night=((-12, -51, 8), (0, 0, 12), 33),
        water=None, ground=True,
        lights_night=[((-14, -26, 15), (0, 0, 12), 7000, (0.82, 0.88, 1.0), 16),
                      ((10, -22, 6), (0, 0, 8), 3500, (1.0, 0.74, 0.46), 10),
                      ((0, 4, 24), (0, 0, 23), 2500, (0.85, 0.9, 1.0), 10)],
        exp_night=1.65),
    'cq_cablecar_bridge': dict(
        front=((0, -198, 25), (0, 0, 27), 35),
        f34=((142, -142, 52), (0, 0, 24), 35),
        night=((-34, -190, 18), (0, 0, 28), 33),
        water=(-400, 400, 0.05), ground=False,
        lights_night=[((-48, -50, 30), (-36, 0, 38), 90000, (1.0, 0.66, 0.36), 28),
                      ((48, -50, 30), (36, 0, 38), 90000, (1.0, 0.66, 0.36), 28),
                      ((0, -70, 46), (0, 0, 20), 45000, (1.0, 0.72, 0.44), 40)],
        exp_night=1.35),
    'cq_panlong_interchange': dict(
        front=((0, -196, 100), (0, 0, 9), 34),
        f34=((152, -162, 118), (0, 0, 8), 36),
        night=((58, -180, 92), (0, 0, 8), 34),
        water=None, ground=True,
        lights_night=[((-40, -70, 85), (0, 0, 6), 65000, (0.88, 0.92, 1.0), 50),
                      ((60, 50, 70), (0, 0, 6), 50000, (1.0, 0.86, 0.68), 45),
                      ((0, -30, 20), (0, 0, 4), 6000, (1.0, 0.72, 0.42), 20)],
        exp_night=1.75),
}
cfg = CFG[slug]
outdir = os.path.join(K.OUTDIR, 'previews')
os.makedirs(outdir, exist_ok=True)
glb = os.path.join(K.OUTDIR, slug + '.glb')

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
objs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
for o in objs:
    for c in o.bound_box:
        w = o.matrix_world @ Vector(c)
        for i in range(3):
            mn[i] = min(mn[i], w[i]); mx[i] = max(mx[i], w[i])
ctr = (mn + mx) * 0.5; ext = mx - mn
W, D, H = ext.x, ext.y, ext.z
print('PREVIEW', slug, 'bbox', [round(v, 1) for v in ext])

sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.use_denoising = True
sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 4
sc.cycles.diffuse_bounces = 2
sc.cycles.glossy_bounces = 2
sc.cycles.transmission_bounces = 2
sc.cycles.transparent_max_bounces = 4
sc.cycles.caustics_reflective = False
sc.cycles.caustics_refractive = False
sc.render.resolution_x = 1000
sc.render.resolution_y = 800
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGB'
sc.render.film_transparent = False
sc.view_settings.view_transform = 'Filmic'
sc.view_settings.look = 'Medium High Contrast'
sc.view_settings.exposure = 0.0
sc.render.threads_mode = 'AUTO'

# ------------------------------------------------------------------------- materials for preview ground / water
def simple_mat(name, col, rough=0.85, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1.0)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    return m


def water_mat():
    m = bpy.data.materials.new('PreviewWater'); m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.006, 0.020, 0.026, 1.0)
    b.inputs['Roughness'].default_value = 0.035
    b.inputs['Metallic'].default_value = 0.35
    b.inputs['IOR'].default_value = 1.33
    # ripples: noise -> bump
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.22, 0.55, 0.3)
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.6; nz.inputs['Detail'].default_value = 3.0; nz.inputs['Roughness'].default_value = 0.62
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.28; bp.inputs['Distance'].default_value = 0.5
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    nt.links.new(nz.outputs['Fac'], bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


# ------------------------------------------------------------------------- ground / water planes
wd = cfg.get('water')
if wd:
    y0, y1, wz = wd
    bpy.ops.mesh.primitive_plane_add(size=1, location=((mn.x + mx.x) / 2, (y0 + y1) / 2, wz))
    wp = bpy.context.active_object; wp.name = 'PreviewWater'
    wp.scale = (max(240, W * 3.2), abs(y1 - y0), 1)
    wp.data.materials.append(water_mat())
if cfg.get('ground'):
    gy = mn.y - 0.02
    size = max(W, D) * 5 + 120
    bpy.ops.mesh.primitive_plane_add(size=size, location=(ctr.x, ctr.y - (12 if wd else 0), mn.z - 0.02))
    gp = bpy.context.active_object; gp.name = 'PreviewGround'
    gp.data.materials.append(simple_mat('PreviewGroundMat', (0.028, 0.028, 0.030), 0.55))
elif not wd:
    pass

# ------------------------------------------------------------------------- preview-only night skyline backdrop
def add_backdrop():
    import random
    rng = random.Random(99)
    bm = simple_mat('PreviewBackdropMat', (0.010, 0.013, 0.020), 0.55, 0.2)
    ew = bpy.data.materials.new('PreviewBackWinWarm'); ew.use_nodes = True
    b = ew.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.4, 0.22, 0.08, 1); b.inputs['Emission Color'].default_value = (1.0, 0.56, 0.22, 1); b.inputs['Emission Strength'].default_value = 1.0
    ec = bpy.data.materials.new('PreviewBackWinCool'); ec.use_nodes = True
    b = ec.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.2, 0.28, 0.4, 1); b.inputs['Emission Color'].default_value = (0.66, 0.82, 1.0, 1); b.inputs['Emission Strength'].default_value = 0.85
    towers = [(-55, 76, 17, 14, 36), (-35, 70, 13, 14, 52), (-19, 78, 12, 14, 43), (0, 76, 15, 15, 62),
              (19, 70, 12, 13, 48), (37, 74, 15, 14, 58), (57, 78, 16, 14, 40),
              (-46, 50, 13, 12, 28), (46, 52, 13, 12, 31)]
    V = []; F = []; wV = []; wF = []; wM = []; cV = []; cF = []
    for (x, y, w, d, h) in towers:
        base = len(V)
        x0, x1 = x - w / 2, x + w / 2; y0, y1 = y - d / 2, y + d / 2
        V += [(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0), (x0, y0, h), (x1, y0, h), (x1, y1, h), (x0, y1, h)]
        F += [(base, base + 1, base + 2, base + 3), (base + 4, base + 5, base + 6, base + 7), (base, base + 1, base + 5, base + 4),
              (base + 2, base + 3, base + 7, base + 6), (base + 1, base + 2, base + 6, base + 5), (base + 3, base, base + 4, base + 7)]
        # sparse lit windows on the front face
        cols = max(3, int(w / 2.2)); rows = max(4, int(h / 3.2))
        for r in range(rows):
            for c in range(cols):
                if rng.random() > 0.17:
                    continue
                wx = x0 + (c + 0.28) * w / cols; wz = 2.0 + r * (h - 3.0) / rows
                q = [(wx, y0 - 0.06, wz), (wx + w / cols * 0.40, y0 - 0.06, wz), (wx + w / cols * 0.40, y0 - 0.06, wz + 1.15), (wx, y0 - 0.06, wz + 1.15)]
                tgt = (wV, wF) if rng.random() < 0.72 else (cV, cF)
                b0 = len(tgt[0]); tgt[0].extend(q); tgt[1].append((b0, b0 + 1, b0 + 2, b0 + 3))
        # roof crown light bar
        q = [(x0 + 0.6, y0 - 0.08, h - 0.7), (x1 - 0.6, y0 - 0.08, h - 0.7), (x1 - 0.6, y0 - 0.08, h - 0.3), (x0 + 0.6, y0 - 0.08, h - 0.3)]
        b0 = len(cV); cV.extend(q); cF.append((b0, b0 + 1, b0 + 2, b0 + 3))
    me = bpy.data.meshes.new('PreviewBackdrop'); me.from_pydata(V, [], F); me.update(); me.materials.append(bm)
    o = bpy.data.objects.new('PreviewBackdrop', me); sc.collection.objects.link(o)
    for (vv, ff, mat, nm) in [(wV, wF, ew, 'PreviewBackWinWarmMesh'), (cV, cF, ec, 'PreviewBackWinCoolMesh')]:
        if not vv:
            continue
        m2 = bpy.data.meshes.new(nm); m2.from_pydata(vv, [], ff); m2.update(); m2.materials.append(mat)
        o2 = bpy.data.objects.new(nm, m2); sc.collection.objects.link(o2)


if night and cfg.get('backdrop'):
    add_backdrop()

# ------------------------------------------------------------------------- world + lights
world = bpy.data.worlds.new('PreviewWorld'); world.use_nodes = True
bg = world.node_tree.nodes['Background']
sc.world = world
sun_d = bpy.data.lights.new('Sun', 'SUN'); sun_o = bpy.data.objects.new('Sun', sun_d); sc.collection.objects.link(sun_o)
area_objs = []


def add_area(loc, target, energy, color, size):
    ld = bpy.data.lights.new('Area', 'AREA'); ld.energy = energy; ld.color = color; ld.size = size
    lo = bpy.data.objects.new('Area', ld); sc.collection.objects.link(lo)
    lo.location = loc
    lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    area_objs.append(lo)
    return lo


if night:
    bg.inputs[0].default_value = (0.006, 0.010, 0.026, 1.0)
    bg.inputs[1].default_value = 1.1
    sun_d.energy = 0.10; sun_d.color = (0.55, 0.68, 1.0); sun_d.angle = math.radians(2.5)
    sun_o.rotation_euler = (math.radians(62), 0, math.radians(160))
    for (loc, tgt, en, col, sz) in cfg['lights_night']:
        add_area(loc, tgt, en, col, sz)
else:
    bg.inputs[0].default_value = (0.46, 0.59, 0.80, 1.0)
    bg.inputs[1].default_value = 0.95
    sun_d.energy = 3.8; sun_d.color = (1.0, 0.88, 0.72); sun_d.angle = math.radians(3.0)
    sun_o.rotation_euler = (math.radians(54), 0, math.radians(-36))
    # soft sky fill from the camera side
    add_area((ctr.x - W * 0.4, mn.y - max(D, 20) * 1.8, H * 0.55), (ctr.x, ctr.y, H * 0.45), max(1200, W * D * 1.2), (0.78, 0.86, 1.0), max(10, W * 0.6))

cam_d = bpy.data.cameras.new('Cam'); cam_o = bpy.data.objects.new('Cam', cam_d); sc.collection.objects.link(cam_o)
sc.camera = cam_o
cam_d.sensor_width = 36
cam_d.clip_start = 0.2
cam_d.clip_end = 2500

for vn in views_wanted:
    loc, tgt, lens = cfg[vn]
    cam_o.location = loc
    cam_o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    cam_d.lens = lens
    sc.view_settings.exposure = cfg.get('exp_night', 1.5) if vn == 'night' else 0.0
    sc.cycles.samples = 30 if vn == 'night' else 20
    sc.render.filepath = os.path.join(outdir, '%s_%s.png' % (slug, vn))
    bpy.ops.render.render(write_still=True)
    print('RENDERED', slug, vn, flush=True)
