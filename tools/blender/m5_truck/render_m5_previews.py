# -*- coding: utf-8 -*-
"""
render_m5_previews.py — M5 挂车 Plan B 预览渲染（Cycles CPU + Poly Haven CC0 HDRI）。

用法：
  "C:\\Program Files\\Blender Foundation\\Blender 4.5\\blender.exe" -b --factory-startup ^
      -P tools/blender/m5_truck/render_m5_previews.py -- [--only name1,name2] [--fast]

输出：artifacts/m5_assets/previews/<name>.png（默认 1280x720，32 spp + OIDN 降噪）
"""
import os, sys, math, time
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
VAR = os.path.join(ROOT, 'artifacts', 'm5_assets', 'variants')
OUT = os.path.join(ROOT, 'artifacts', 'm5_assets', 'previews')
HDRI = os.path.join(ROOT, 'tools', 'blender', 'truck-exterior', 'tex_cc0', 'belfast_sunset_puresky_1k.hdr')
ASPHALT = os.path.join(ROOT, 'tools', 'blender', 'truck-exterior', 'tex', 'asphalt_cc0.jpg')
TRACTOR = os.path.join(ROOT, 'public', 'models', 'truck', 'tractor.glb')
os.makedirs(OUT, exist_ok=True)

ARGV = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def arg_value(name, default=None):
    if name in ARGV:
        i = ARGV.index(name)
        if i + 1 < len(ARGV):
            return ARGV[i + 1]
    return default


FAST = '--fast' in ARGV
ONLY = [s.strip() for s in arg_value('--only', '').split(',') if s.strip()]
RES = arg_value('--res', '960x540' if FAST else '1280x720')
SAMPLES = int(arg_value('--samples', '12' if FAST else '32'))
RES_X, RES_Y = [int(v) for v in RES.lower().split('x')]

# name -> (glb, shot, with_tractor)
JOBS = {
    'box_front': ('trailer_box.glb', 'front', False),
    'box_rear': ('trailer_box.glb', 'rear', False),
    'box_combo': ('trailer_box.glb', 'front', True),
    'reefer_front': ('trailer_reefer.glb', 'front', False),
    'reefer_rear': ('trailer_reefer.glb', 'rear', False),
    'reefer_combo': ('trailer_reefer.glb', 'front', True),
    'flatbed_front': ('trailer_flatbed.glb', 'front', False),
    'flatbed_rear': ('trailer_flatbed.glb', 'rear', False),
    'flatbed_side': ('trailer_flatbed.glb', 'side', False),
    'flatbed_combo': ('trailer_flatbed.glb', 'front', True),
    'flatbed_combo_rear': ('trailer_flatbed.glb', 'rear', True),
}

# camera setups (Blender world coords; ground z=0; trailer root at (0, 1.05, 1.36) when with tractor)
SHOTS = {
    # name: (target, cam_pos, lens, fov_response)
    'trailer_front': ((0.0, 5.2, 0.95), (10.6, -10.4, 4.7), 44),
    'trailer_rear': ((0.0, 5.9, 0.85), (8.6, 19.2, 4.9), 44),
    'trailer_side': ((0.0, 5.6, 0.85), (18.6, 5.8, 3.4), 42),
    'flatbed_front': ((0.0, 2.6, 1.15), (8.6, -8.4, 4.5), 44),
    'combo_front': ((0.0, 4.4, 1.25), (15.0, -13.4, 6.0), 46),
    'combo_rear': ((0.0, 5.2, 1.15), (14.0, 21.6, 7.0), 44),
}


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def import_glb(path):
    before = set(o.name for o in bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    return [o for o in bpy.data.objects if o.name not in before]


def make_ground():
    bpy.ops.mesh.primitive_plane_add(size=220, location=(0, 6, 0))
    g = bpy.context.object
    g.name = 'PreviewGround'
    m = bpy.data.materials.new('PreviewAsphalt')
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get('Principled BSDF')
    bsdf.inputs['Roughness'].default_value = 0.88
    if os.path.isfile(ASPHALT):
        img = bpy.data.images.load(ASPHALT, check_existing=True)
        tex = nt.nodes.new('ShaderNodeTexImage')
        tex.image = img
        mp = nt.nodes.new('ShaderNodeMapping')
        tc = nt.nodes.new('ShaderNodeTexCoord')
        mp.inputs['Scale'].default_value = (28.0, 28.0, 1.0)
        nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
        nt.links.new(mp.outputs['Vector'], tex.inputs['Vector'])
        nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
        # darken asphalt
        mix = nt.nodes.new('ShaderNodeMixRGB')
        mix.blend_type = 'MULTIPLY'
        mix.inputs['Fac'].default_value = 1.0
        mix.inputs['Color2'].default_value = (0.46, 0.47, 0.5, 1.0)
        nt.links.new(tex.outputs['Color'], mix.inputs['Color1'])
        nt.links.new(mix.outputs['Color'], bsdf.inputs['Base Color'])
    else:
        bsdf.inputs['Base Color'].default_value = (0.045, 0.047, 0.05, 1.0)
    g.data.materials.append(m)
    return g


def make_world():
    w = bpy.data.worlds.new('PreviewWorld')
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes.get('Background')
    if os.path.isfile(HDRI):
        env = nt.nodes.new('ShaderNodeTexEnvironment')
        env.image = bpy.data.images.load(HDRI, check_existing=True)
        nt.links.new(env.outputs['Color'], bg.inputs['Color'])
        bg.inputs['Strength'].default_value = 1.15
        mp = nt.nodes.new('ShaderNodeMapping')
        tc = nt.nodes.new('ShaderNodeTexCoord')
        mp.inputs['Rotation'].default_value = (0.0, 0.0, math.radians(100))
        nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
        nt.links.new(mp.outputs['Vector'], env.inputs['Vector'])
    else:
        bg.inputs['Color'].default_value = (0.35, 0.4, 0.5, 1.0)
        bg.inputs['Strength'].default_value = 1.0


def make_lights():
    # warm key sun from front-left high
    sun_d = bpy.data.lights.new('KeySun', 'SUN')
    sun_d.energy = 5.2
    sun_d.angle = math.radians(2.5)
    sun_d.color = (1.0, 0.90, 0.78)
    sun = bpy.data.objects.new('KeySun', sun_d)
    bpy.context.scene.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(52), 0.0, math.radians(38))
    # cool area fill from the camera side/right high
    ad = bpy.data.lights.new('Fill', 'AREA')
    ad.energy = 1900.0
    ad.shape = 'RECTANGLE'
    ad.size = 9.0
    ad.size_y = 6.0
    ad.color = (0.72, 0.82, 1.0)
    a = bpy.data.objects.new('Fill', ad)
    bpy.context.scene.collection.objects.link(a)
    a.location = (13.0, -6.0, 8.5)
    a.rotation_euler = (math.radians(58), 0.0, math.radians(62))
    # warm rim from behind-right
    rd = bpy.data.lights.new('Rim', 'AREA')
    rd.energy = 1400.0
    rd.size = 7.0
    rd.color = (1.0, 0.78, 0.58)
    r = bpy.data.objects.new('Rim', rd)
    bpy.context.scene.collection.objects.link(r)
    r.location = (-8.0, 15.0, 7.0)
    r.rotation_euler = (math.radians(62), 0.0, math.radians(-140))


def make_camera(target, pos, lens):
    cd = bpy.data.cameras.new('PreviewCam')
    cd.lens = lens
    cd.sensor_width = 36.0
    cd.clip_start = 0.1
    cd.clip_end = 500.0
    cam = bpy.data.objects.new('PreviewCam', cd)
    bpy.context.scene.collection.objects.link(cam)
    cam.location = Vector(pos)
    d = Vector(target) - Vector(pos)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = cam
    return cam


def configure_render(out_path):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = SAMPLES
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = 4
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.03
    sc.render.resolution_x = RES_X
    sc.render.resolution_y = RES_Y
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    sc.render.image_settings.compression = 40
    sc.render.filepath = out_path
    try:
        sc.view_settings.view_transform = 'AgX'
        sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception:
        pass
    sc.view_settings.exposure = 1.0


def render_job(name):
    glb, shot, with_tractor = JOBS[name]
    t0 = time.time()
    reset()
    make_world()
    make_ground()
    make_lights()
    objs = import_glb(os.path.join(VAR, glb))
    root = bpy.data.objects.get('trailer')
    if with_tractor:
        tobj = import_glb(TRACTOR)
        root = bpy.data.objects.get('trailer')
        root.location = (0.0, 1.05, 1.36)   # 与现 trailer.glb 相同合体姿态（Blender）
        key = 'combo_' + ('rear' if shot == 'rear' else 'front')
        target, pos, lens = SHOTS[key]
        if shot == 'rear':
            target = (0.0, 5.6, 0.9)
            pos = (12.5, 22.0, 7.0)
    else:
        key = 'trailer_' + ('rear' if shot == 'rear' else ('side' if shot == 'side' else 'front'))
        if glb == 'trailer_flatbed.glb' and shot == 'front':
            key = 'flatbed_front'
        target, pos, lens = SHOTS[key]
    make_camera(target, pos, lens)
    out = os.path.join(OUT, name + '.png')
    configure_render(out)
    bpy.ops.render.render(write_still=True)
    print('RENDERED %s  (%.1fs)' % (out, time.time() - t0))


def main():
    names = ONLY if ONLY else list(JOBS.keys())
    for n in names:
        if n not in JOBS:
            print('unknown job', n)
            continue
        render_job(n)
    print('all done')


if __name__ == '__main__':
    main()
