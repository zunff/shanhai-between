# -*- coding: utf-8 -*-
"""Preview renderer v2 for Chengdu landmarks (round 2): HDRI skies (Poly Haven CC0), reference-matched cameras,
Cycles 1000x800, front / f34 / night (+ closeup). No flat grey studio background.
Run: blender -b --factory-startup -P tools/blender/landmarks/cd_render.py -- <abs outdir> <slug> <abs glb> [views] [samples]
"""
import bpy, sys, os, math, json, mathutils

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
HDRIDIR = os.path.join(ROOT, 'artifacts', 'm4_pool', 'hdri')

argv = sys.argv[sys.argv.index('--') + 1:]
outdir = os.path.abspath(argv[0]); slug = argv[1]; glb = os.path.abspath(argv[2])
views = (argv[3] if len(argv) > 3 else 'front,f34,night').split(',')
samples = int(argv[4]) if len(argv) > 4 else 22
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
sc.cycles.glossy_bounces = 3
sc.cycles.transmission_bounces = 2
sc.cycles.sample_clamp_indirect = 8.0
sc.render.resolution_x = 1000; sc.render.resolution_y = 800; sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'
sc.render.threads_mode = 'AUTO'
sc.view_settings.view_transform = 'Filmic'; sc.view_settings.look = 'Medium High Contrast'

# fallback far ground (heavy scenes carry their own terrain/paving; this only fills the outer horizon)
gm = bpy.data.materials.new('PreviewGround'); gm.use_nodes = True
gs = gm.node_tree.nodes['Principled BSDF']
gs.inputs['Base Color'].default_value = (0.075, 0.075, 0.062, 1); gs.inputs['Roughness'].default_value = 0.95
bpy.ops.mesh.primitive_plane_add(size=3000, location=(ctr.x, ctr.y, mn.z - 0.03))
gp = bpy.context.active_object; gp.name = 'PreviewGround'; gp.data.materials.append(gm)

sd = bpy.data.lights.new('Sun', 'SUN'); sd.angle = math.radians(3.0)
so = bpy.data.objects.new('Sun', sd); sc.collection.objects.link(so)
cd = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', cd); sc.collection.objects.link(cam); sc.camera = cam
cd.clip_start = 0.1; cd.clip_end = 6000

# default auto-fit views (used when a slug has no explicit camera for that view)
VIEWS = {
    'front': dict(dir=(0.0, -1.0, 0.10), w=0.70, tz=0.46),
    'f34':   dict(dir=(0.52, -1.0, 0.20), w=0.72, tz=0.42),
    'night': dict(dir=(0.40, -1.0, 0.15), w=0.74, tz=0.44),
    'closeup': dict(dir=(0.30, -1.0, 0.085), w=0.44, tz=0.42),
}

# Reference-matched cameras (round 2): loc = camera xyz (Blender, m), tgt = look-at point, lens = mm, mode = day|dusk
CUSTOM = {
    'cd_kuanzhai': {
        'front':  dict(loc=(0.2, -46.5, 1.72), tgt=(0.2, 10.0, 3.9), lens=22, mode='day'),
        'f34':    dict(loc=(1.35, -45.2, 1.95), tgt=(-0.5, 12.0, 4.2), lens=22, mode='day'),
        'night':  dict(loc=(0.9, -45.8, 1.78), tgt=(-0.2, 12.0, 4.0), lens=22, mode='dusk'),
        'closeup': dict(loc=(1.5, -41.0, 1.95), tgt=(-0.6, 9.0, 4.5), lens=24, mode='day'),
    },
    'cd_panda': {
        'front':  dict(loc=(-1.9, -2.6, 1.58), tgt=(-2.25, 4.4, 1.78), lens=30, mode='day'),
        'f34':    dict(loc=(2.2, -3.2, 1.62), tgt=(-2.1, 4.4, 1.78), lens=29, mode='day'),
        'night':  dict(loc=(1.2, -2.8, 1.55), tgt=(-2.0, 4.4, 1.80), lens=28, mode='dusk'),
        'closeup': dict(loc=(1.5, -3.9, 1.64), tgt=(-2.2, 4.5, 1.78), lens=35, mode='day'),
    },
    'cd_jinli': {
        'front':  dict(loc=(0.4, -37.6, 2.2), tgt=(0.0, -22.4, 5.0), lens=24, mode='day'),
        'f34':    dict(loc=(6.2, -36.8, 2.5), tgt=(-0.6, -22.2, 5.0), lens=25, mode='day'),
        'night':  dict(loc=(4.4, -37.0, 2.1), tgt=(-0.4, -22.2, 5.0), lens=24, mode='dusk'),
        'closeup': dict(loc=(4.2, -32.4, 2.6), tgt=(-0.5, -22.4, 5.2), lens=27, mode='day'),
    },
    'cd_chunxi': {
        'front':  dict(loc=(2.4, -21.5, 2.0), tgt=(2.6, 6.0, 36.0), lens=23, mode='day'),
        'f34':    dict(loc=(13.0, -19.0, 2.3), tgt=(2.2, 6.0, 33.0), lens=23, mode='day'),
        'night':  dict(loc=(11.0, -19.5, 2.2), tgt=(2.2, 6.0, 33.0), lens=23, mode='dusk'),
        'closeup': dict(loc=(10.0, -15.5, 2.2), tgt=(1.6, 5.0, 36.0), lens=25, mode='day'),
    },
    'cd_tianfu': {
        'front':  dict(loc=(5.0, -43.0, 2.2), tgt=(0.0, 38.0, 68.0), lens=19, mode='day'),
        'f34':    dict(loc=(27.0, -39.0, 2.8), tgt=(-2.0, 38.0, 66.0), lens=19, mode='dusk'),
        'night':  dict(loc=(20.0, -40.0, 2.2), tgt=(0.0, 38.0, 68.0), lens=19, mode='dusk'),
    },
    'cd_dufu': {
        'front':  dict(loc=(1.0, -19.0, 2.0), tgt=(-2.8, 6.6, 2.45), lens=27, mode='day'),
        'f34':    dict(loc=(8.6, -18.0, 2.2), tgt=(-2.8, 6.6, 2.4), lens=27, mode='day'),
        'night':  dict(loc=(3.6, -18.5, 1.95), tgt=(-2.8, 6.6, 2.45), lens=26, mode='dusk'),
        'closeup': dict(loc=(4.4, -16.8, 2.05), tgt=(-2.8, 6.6, 2.45), lens=29, mode='day'),
    },
    'cd_global_center': {
        'front':  dict(loc=(0.0, -128.0, 2.4), tgt=(0.0, -14.0, 48.0), lens=21, mode='day'),
        'f34':    dict(loc=(58.0, -112.0, 3.4), tgt=(-4.0, -14.0, 46.0), lens=22, mode='day'),
        'night':  dict(loc=(34.0, -118.0, 3.0), tgt=(-2.0, -14.0, 48.0), lens=20, mode='dusk'),
    },
    'cd_anlan_bridge': {
        'front':  dict(loc=(0.0, -48.0, 3.0), tgt=(0.0, 8.0, 16.0), lens=20, mode='day'),
        'f34':    dict(loc=(26.0, -45.0, 3.4), tgt=(-2.0, 8.0, 15.5), lens=21, mode='day'),
        'night':  dict(loc=(8.0, -47.0, 2.7), tgt=(0.0, 8.0, 15.5), lens=19, mode='dusk'),
    },
}

# build-time authored coords -> final (finish() centers X/Y, ground at z=0): recover the applied shift from <slug>_build.json
CD_FALLBACK = {'cd_kuanzhai': (0.0, -4.0, 0.02), 'cd_panda': (0.0, -2.0, 0.02), 'cd_jinli': (0.0, -14.0, 0.02)}
CD_OFF = CD_FALLBACK.get(slug, (0.0, 0.0, 0.02))
_bj = os.path.join(ROOT, 'artifacts', 'landmarks_cd', 'raw', slug + '_build.json')
if os.path.exists(_bj):
    try:
        _st = json.load(open(_bj, encoding='utf-8'))
        if 'shift' in _st:
            CD_OFF = tuple(_st['shift'])
    except Exception as _e:
        print('no build.json offset', _e)
print('CD_OFF', slug, [round(v, 2) for v in CD_OFF])

def set_world(kind):
    w = bpy.data.worlds.get('W2_' + kind) or bpy.data.worlds.new('W2_' + kind)
    w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputWorld'); bg = nt.nodes.new('ShaderNodeBackground')
    env = nt.nodes.new('ShaderNodeTexEnvironment'); tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    hdr = 'kloppenheim_06_puresky_2k.hdr' if kind == 'day' else 'qwantani_dusk_2_puresky_2k.hdr'
    env.image = bpy.data.images.load(os.path.join(HDRIDIR, hdr), check_existing=True)
    mp.inputs['Rotation'].default_value = (0, 0, math.radians(35 if kind == 'day' else 150))
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], env.inputs['Vector'])
    if kind == 'day':
        nt.links.new(env.outputs['Color'], bg.inputs['Color'])
        bg.inputs['Strength'].default_value = 1.15
        sd.energy = 3.6; sd.color = (1.0, 0.86, 0.68)
        so.rotation_euler = (math.radians(52), 0, math.radians(-38))
        sc.view_settings.exposure = 0.05
    else:
        mix = nt.nodes.new('ShaderNodeMixRGB'); mix.blend_type = 'MULTIPLY'; mix.inputs[0].default_value = 1.0
        nt.links.new(env.outputs['Color'], mix.inputs[1]); mix.inputs[2].default_value = (0.50, 0.58, 0.95, 1.0)
        nt.links.new(mix.outputs['Color'], bg.inputs['Color'])
        bg.inputs['Strength'].default_value = 0.42
        sd.energy = 0.55; sd.color = (0.58, 0.68, 1.0)
        so.rotation_euler = (math.radians(58), 0, math.radians(140))
        sc.view_settings.exposure = 0.75
    nt.links.new(bg.outputs['Background'], out.inputs['Surface'])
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
            try: gl.threshold = 1.1
            except Exception: pass
            try: gl.size = 8
            except Exception: pass
            try: gl.mix = -0.35
            except Exception: pass
            nt.links.new(rl.outputs['Image'], gl.inputs['Image']); nt.links.new(gl.outputs['Image'], comp.inputs['Image'])
    except Exception as e:
        print('GLARE skip', e); sc.use_nodes = False

hf = 2 * math.atan(18.0 / 38.0)
for vn in views:
    cu = CUSTOM.get(slug, {}).get(vn)
    kind = 'dusk' if vn == 'night' else 'day'
    clear = False
    if cu:
        cd.lens = cu['lens']; loc = mathutils.Vector(cu['loc']) + mathutils.Vector(CD_OFF); tgt = mathutils.Vector(cu['tgt']) + mathutils.Vector(CD_OFF); kind = cu.get('mode', 'day')
    else:
        v = dict(VIEWS.get(vn, VIEWS['f34']))
        d = mathutils.Vector(v['dir']).normalized()
        th = math.tan(hf / 2); tv = th * 0.8
        wproj = (abs(ext.x * d.y) + abs(ext.y * d.x)) * 0.92 + 0.35 * ext.z * abs(d.x)
        dist = max(wproj * 0.5 * v['w'] / th, ext.z * 0.5 * 1.30 / tv) + 0.16 * ext.y
        cd.lens = 38
        tgt = mathutils.Vector((ctr.x, ctr.y + ext.y * 0.08, mn.z + ext.z * v['tz']))
        loc = tgt + d * dist
    set_world(kind)
    setup_glare(vn == 'night')
    cam.location = loc
    cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(outdir, '%s_%s.png' % (slug, vn))
    bpy.ops.render.render(write_still=True)
    print('RENDERED', slug, vn, 'lens', cd.lens)
