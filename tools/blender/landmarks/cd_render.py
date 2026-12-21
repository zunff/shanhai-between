# -*- coding: utf-8 -*-
"""Preview renderer for Chengdu landmarks: front / f34 / night (1000x800, Cycles).
Run: blender -b --factory-startup -P tools/blender/landmarks/cd_render.py -- <abs outdir> <slug> <abs glb> [views=front,f34,night] [samples=24]
"""
import bpy, sys, os, math, mathutils
argv = sys.argv[sys.argv.index('--') + 1:]
outdir = os.path.abspath(argv[0]); slug = argv[1]; glb = os.path.abspath(argv[2])
views = (argv[3] if len(argv) > 3 else 'front,f34,night').split(',')
samples = int(argv[4]) if len(argv) > 4 else 24
os.makedirs(outdir, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
objs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
mn = mathutils.Vector((1e9, 1e9, 1e9)); mx = mathutils.Vector((-1e9, -1e9, -1e9))
for o in objs:
    for c in o.bound_box:
        w = o.matrix_world @ mathutils.Vector(c)
        for i in range(3):
            mn[i] = min(mn[i], w[i]); mx[i] = max(mx[i], w[i])
ctr = (mn + mx) * 0.5; ext = mx - mn
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.samples = samples
sc.cycles.use_denoising = True
try:
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception:
    pass
sc.cycles.max_bounces = 4
sc.cycles.diffuse_bounces = 2
sc.cycles.glossy_bounces = 2
sc.cycles.transmission_bounces = 2
sc.render.resolution_x = 1000; sc.render.resolution_y = 800; sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'
sc.render.threads_mode = 'AUTO'
sc.view_settings.view_transform = 'Filmic'; sc.view_settings.look = 'Medium High Contrast'
sc.view_settings.exposure = 0.35

# ground plane (fallback under scenes without their own base)
gm = bpy.data.materials.new('PreviewGround'); gm.use_nodes = True
gs = gm.node_tree.nodes['Principled BSDF']
gs.inputs['Base Color'].default_value = (0.13, 0.13, 0.13, 1); gs.inputs['Roughness'].default_value = 0.92
bpy.ops.mesh.primitive_plane_add(size=1800, location=(ctr.x, ctr.y, mn.z - 0.02))
gp = bpy.context.active_object; gp.name = 'PreviewGround'; gp.data.materials.append(gm)

# sun
sd = bpy.data.lights.new('Sun', 'SUN'); sd.angle = math.radians(2.5)
so = bpy.data.objects.new('Sun', sd); sc.collection.objects.link(so)
# camera
cd = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', cd); sc.collection.objects.link(cam); sc.camera = cam
cd.lens = 38; cd.clip_start = 0.1; cd.clip_end = 5000
hf = 2 * math.atan(18.0 / cd.lens); vf = 2 * math.atan(18.0 * 800 / 1000 / cd.lens)
th = math.tan(hf / 2); tv = math.tan(vf / 2)

VIEWS = {
    'front': dict(dir=(0.0, -1.0, 0.10), w=0.70, tz=0.46, off=0.0),
    'f34':   dict(dir=(0.52, -1.0, 0.20), w=0.72, tz=0.42, off=0.0),
    'night': dict(dir=(0.40, -1.0, 0.15), w=0.74, tz=0.44, off=0.0),
    'back34': dict(dir=(-0.7, 1.0, 0.45), w=1.1, tz=0.40, off=0.0),
    'closeup': dict(dir=(0.30, -1.0, 0.085), w=0.44, tz=0.42, off=0.0),
}
# per-landmark camera overrides (closer framing for hero close-ups; taller subjects keep default)
OVERRIDES = {
    'cd_panda': {'front': dict(w=0.54, tz=0.46), 'f34': dict(dir=(0.50, -1.0, 0.155), w=0.52, tz=0.36), 'night': dict(dir=(0.38, -1.0, 0.13), w=0.54, tz=0.38), 'closeup': dict(dir=(0.30, -1.0, 0.065), w=0.21, tz=0.30)},
    'cd_chunxi': {'front': dict(w=0.80, tz=0.40), 'f34': dict(dir=(0.52, -1.0, 0.16), w=0.80, tz=0.38), 'night': dict(dir=(0.42, -1.0, 0.13), w=0.82, tz=0.40)},
    'cd_tianfu': {'front': dict(w=0.86, tz=0.40), 'f34': dict(dir=(0.52, -1.0, 0.16), w=0.84, tz=0.40), 'night': dict(dir=(0.44, -1.0, 0.13), w=0.86, tz=0.40)},
    'cd_global_center': {'front': dict(w=0.82, tz=0.42), 'f34': dict(dir=(0.50, -1.0, 0.20), w=0.80, tz=0.42), 'night': dict(dir=(0.42, -1.0, 0.16), w=0.82, tz=0.42)},
    'cd_anlan_bridge': {'front': dict(w=0.66, tz=0.40), 'f34': dict(dir=(0.40, -1.0, 0.16), w=0.64, tz=0.38), 'night': dict(dir=(0.34, -1.0, 0.11), w=0.66, tz=0.40)},
    'cd_kuanzhai': {'closeup': dict(dir=(0.24, -1.0, 0.075), w=0.40, tz=0.42)},
    'cd_jinli': {'closeup': dict(dir=(0.26, -1.0, 0.08), w=0.40, tz=0.42)},
    'cd_dufu': {'closeup': dict(dir=(0.24, -1.0, 0.10), w=0.46, tz=0.42)},
}

def set_world(kind):
    w = bpy.data.worlds.get('W_' + kind) or bpy.data.worlds.new('W_' + kind)
    w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    if kind == 'day':
        bg.inputs[0].default_value = (0.50, 0.63, 0.82, 1); bg.inputs[1].default_value = 0.85
        sd.energy = 4.4; sd.color = (1.0, 0.88, 0.72)
        so.rotation_euler = (math.radians(54), 0, math.radians(-34))
        sc.view_settings.exposure = 0.35
    else:
        bg.inputs[0].default_value = (0.012, 0.022, 0.05, 1); bg.inputs[1].default_value = 1.6
        sd.energy = 1.35; sd.color = (0.55, 0.66, 1.0)
        so.rotation_euler = (math.radians(58), 0, math.radians(150))
        sc.view_settings.exposure = 0.55
    sc.world = w

def setup_glare(on):
    try:
        sc.use_nodes = on
        if on:
            nt = sc.node_tree
            for n in list(nt.nodes):
                nt.nodes.remove(n)
            rl = nt.nodes.new('CompositorNodeRLayers'); comp = nt.nodes.new('CompositorNodeComposite'); gl = nt.nodes.new('CompositorNodeGlare')
            gl.glare_type = 'FOG_GLOW'
            try: gl.quality = 'MEDIUM'
            except Exception: pass
            try: gl.threshold = 1.0
            except Exception: pass
            try: gl.size = 7
            except Exception: pass
            nt.links.new(rl.outputs['Image'], gl.inputs['Image']); nt.links.new(gl.outputs['Image'], comp.inputs['Image'])
    except Exception as e:
        print('GLARE skip', e); sc.use_nodes = False

for vn in views:
    v = dict(VIEWS[vn]); v.update(OVERRIDES.get(slug, {}).get(vn, {}))
    set_world('night' if vn == 'night' else 'day')
    setup_glare(vn == 'night')
    d = mathutils.Vector(v['dir']).normalized()
    # camera-right vector for width fit (horizontal projection of right)
    wproj = abs(ext.x * d.y) + abs(ext.y * d.x)
    wproj = wproj * 0.92 + 0.35 * ext.z * abs(d.x)
    dist = max(wproj * 0.5 * v['w'] / th, ext.z * 0.5 * 1.30 / tv) + 0.16 * ext.y
    tgt = mathutils.Vector((ctr.x, ctr.y + ext.y * 0.08, mn.z + ext.z * v['tz']))
    cam.location = tgt + d * dist
    cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(outdir, '%s_%s.png' % (slug, vn))
    bpy.ops.render.render(write_still=True)
    print('RENDERED', slug, vn, 'dist', round(dist, 1))
