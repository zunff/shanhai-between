# -*- coding: utf-8 -*-
"""
render_prepared_previews.py — prepared/*.glb 的预览（Scania 外观+内饰探测、CC-BY 三挂车、Scania×挂车合体）。

运行：
  blender -b --factory-startup -P tools/blender/m5_truck/render_prepared_previews.py -- [--only name1,name2] [--fast]
输出：artifacts/m5_assets/previews/prep_<name>.png
"""
import os, sys, math, time
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
PREP = os.path.join(ROOT, 'artifacts', 'm5_assets', 'prepared')
OUT = os.path.join(ROOT, 'artifacts', 'm5_assets', 'previews')
HDRI = os.path.join(ROOT, 'tools', 'blender', 'truck-exterior', 'tex_cc0', 'belfast_sunset_puresky_1k.hdr')
ASPHALT = os.path.join(ROOT, 'tools', 'blender', 'truck-exterior', 'tex', 'asphalt_cc0.jpg')

ARGV = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
FAST = '--fast' in ARGV
ONLY = [s.strip() for s in (ARGV[ARGV.index('--only') + 1] if '--only' in ARGV else '').split(',') if s.strip()]
RES = (960, 540) if FAST else (1280, 720)
SAMPLES = 12 if FAST else 28

# name -> (tractor(bool), trailer file or None, view dir, target_shift)
JOBS = {
    'scania_fl': ('scania', None, (0.72, -1.0, 0.34)),
    'scania_rl': ('scania', None, (0.72, 1.0, 0.38)),
    'scania_side': ('scania', None, (1.0, 0.0, 0.16)),
    'scania_interior': ('scania', 'INTERIOR', None),
    'reefer_fl': (None, 'trailer_reefer.glb', (0.80, -1.0, 0.34)),
    'reefer_rl': (None, 'trailer_reefer.glb', (0.80, 1.0, 0.40)),
    'flatbed_rl': (None, 'trailer_flatbed.glb', (0.66, 0.95, 0.62)),
    'flatbed_fl': (None, 'trailer_flatbed.glb', (0.72, -0.95, 0.46)),
    'box_fl': (None, 'trailer_box.glb', (0.80, -1.0, 0.34)),
    'box_rl': (None, 'trailer_box.glb', (0.80, 1.0, 0.40)),
    'combo_reefer': ('scania', 'trailer_reefer.glb', (0.68, -0.92, 0.36)),
    'combo_flatbed': ('scania', 'trailer_flatbed.glb', (0.68, -0.92, 0.38)),
    'combo_box': ('scania', 'trailer_box.glb', (0.68, -0.92, 0.36)),
    'combo_flatbed_rl': ('scania', 'trailer_flatbed.glb', (0.68, 0.92, 0.44)),
    'shacman_fl': ('shacman', None, (0.72, -1.0, 0.34)),
    'shacman_rl': ('shacman', None, (0.72, 1.0, 0.38)),
    'shacman_side': ('shacman', None, (1.0, -0.05, 0.14)),
    'combo_shacman_box': ('shacman', 'trailer_box.glb', (0.68, -0.92, 0.36)),
    'combo_shacman_flatbed': ('shacman', 'trailer_flatbed.glb', (0.68, -0.92, 0.38)),
    'combo_shacman_reefer': ('shacman', 'trailer_reefer.glb', (0.68, -0.92, 0.36)),
}


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def import_glb(path):
    before = set(o.name for o in bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    return [o for o in bpy.data.objects if o.name not in before]


def bbox_meshes(objs):
    mn = Vector((1e18, 1e18, 1e18))
    mx = Vector((-1e18, -1e18, -1e18))
    for o in objs:
        if o.type != 'MESH':
            continue
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            for i in range(3):
                mn[i] = min(mn[i], w[i])
                mx[i] = max(mx[i], w[i])
    return mn, mx


def build_world():
    w = bpy.data.worlds.new('W')
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes.get('Background')
    if os.path.isfile(HDRI):
        env = nt.nodes.new('ShaderNodeTexEnvironment')
        env.image = bpy.data.images.load(HDRI, check_existing=True)
        nt.links.new(env.outputs['Color'], bg.inputs['Color'])
        bg.inputs['Strength'].default_value = 1.15


def build_ground(z=0.0, size=220.0):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 6, z))
    g = bpy.context.object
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
        mix = nt.nodes.new('ShaderNodeMixRGB')
        mix.blend_type = 'MULTIPLY'
        mix.inputs['Fac'].default_value = 1.0
        mix.inputs['Color2'].default_value = (0.46, 0.47, 0.5, 1.0)
        nt.links.new(tex.outputs['Color'], mix.inputs['Color1'])
        nt.links.new(mix.outputs['Color'], bsdf.inputs['Base Color'])
    else:
        bsdf.inputs['Base Color'].default_value = (0.045, 0.047, 0.05, 1.0)
    g.data.materials.append(m)


def build_lights(scale=1.0):
    sd = bpy.data.lights.new('Sun', 'SUN')
    sd.energy = 5.2
    sd.angle = math.radians(2.5)
    sd.color = (1.0, 0.90, 0.78)
    so = bpy.data.objects.new('Sun', sd)
    bpy.context.scene.collection.objects.link(so)
    so.rotation_euler = (math.radians(52), 0, math.radians(38))
    ad = bpy.data.lights.new('Fill', 'AREA')
    ad.energy = 1900.0 * scale * scale
    ad.shape = 'RECTANGLE'
    ad.size = 9.0 * scale
    ad.size_y = 6.0 * scale
    ad.color = (0.72, 0.82, 1.0)
    ao = bpy.data.objects.new('Fill', ad)
    bpy.context.scene.collection.objects.link(ao)
    ao.location = (13.0 * scale, -6.0, 8.5 * scale)
    ao.rotation_euler = (math.radians(58), 0, math.radians(62))
    rd = bpy.data.lights.new('Rim', 'AREA')
    rd.energy = 1400.0 * scale * scale
    rd.size = 7.0 * scale
    rd.color = (1.0, 0.78, 0.58)
    ro = bpy.data.objects.new('Rim', rd)
    bpy.context.scene.collection.objects.link(ro)
    ro.location = (-8.0 * scale, 15.0 * scale, 7.0 * scale)
    ro.rotation_euler = (math.radians(62), 0, math.radians(-140))


def build_camera(loc, target, lens, clip_start=0.1):
    cd = bpy.data.cameras.new('Cam')
    cd.lens = lens
    cd.sensor_width = 36.0
    cd.clip_start = clip_start
    cd.clip_end = 5000.0
    cam = bpy.data.objects.new('Cam', cd)
    bpy.context.scene.collection.objects.link(cam)
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = cam
    return cam


def setup_render(out):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = SAMPLES
    sc.cycles.use_denoising = True
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.03
    sc.render.resolution_x, sc.render.resolution_y = RES
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    sc.render.image_settings.compression = 40
    sc.render.filepath = out
    try:
        sc.view_settings.view_transform = 'AgX'
        sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception:
        pass
    sc.view_settings.exposure = 0.72


def render_job(name):
    tractor, trailer, view = JOBS[name]
    t0 = time.time()
    reset()
    build_world()
    all_objs = []
    if tractor:
        _tfile = 'scania_tractor.glb' if tractor == 'scania' else 'shacman_tractor.glb'
        if trailer == 'INTERIOR':
            # Scania interior probe in prepared coords: glTF eye (0.666, 3.20, 2.54) -> target (0.666, 2.535, 3.29)
            all_objs += import_glb(os.path.join(PREP, _tfile))
            build_ground(0.0)
            build_lights(0.75)
            eye, target = (0.666, -2.54, 3.20), (0.666, -3.29, 2.535)
            build_camera(eye, target, 18.0 / math.tan(math.radians(39.0)), 0.02)
            # interior fill lights in Blender coords near eye
            for k, (dx, dy, dz, en, col) in enumerate(((0.0, 0.35, 0.10, 22.0, (1.0, 0.86, 0.70)),
                                                        (0.22, 0.30, 0.02, 6.0, (0.70, 0.82, 1.0)),
                                                        (-0.25, 0.42, 0.12, 5.0, (1.0, 0.78, 0.6)))):
                ld = bpy.data.lights.new('CabFill%d' % k, 'POINT')
                ld.energy = en
                ld.color = col
                ld.shadow_soft_size = 0.08
                lo = bpy.data.objects.new('CabFill%d' % k, ld)
                bpy.context.scene.collection.objects.link(lo)
                lo.location = (eye[0] + dx, eye[1] + dy, eye[2] + dz)
            setup_render(os.path.join(OUT, 'prep_' + name.replace('scania_interior', 'scania_interior') + '.png'))
            bpy.ops.render.render(write_still=True)
            print('RENDERED', sc_name(name), '(%.1fs)' % (time.time() - t0))
            return
        _tfile = 'scania_tractor.glb' if tractor == 'scania' else 'shacman_tractor.glb'
        all_objs += import_glb(os.path.join(PREP, _tfile))
    if trailer and trailer != 'INTERIOR':
        tobjs = import_glb(os.path.join(PREP, trailer))
        root = bpy.data.objects.get('trailer')
        if tractor:
            root.location = (0.0, 1.05, 1.36)   # Scania saddle at z_glTF=-1.05, height 1.36 -> Blender (0, +1.05, +1.36)
        else:
            root.location = (0.0, 0.0, 1.36)    # solo: lift kingpin-root so ground sits at z=0
        all_objs += tobjs
        build_ground(0.0)
    else:
        build_ground(0.0)
    bpy.context.view_layer.update()
    mn, mx = bbox_meshes(all_objs)
    C = (mn + mx) * 0.5
    S = mx - mn
    scale = max(1.0, max(S.x, S.y) / 12.0)
    build_lights(scale)

    lens = 46.0
    hfov = 2 * math.atan(18.0 / lens)
    r = 0.5 * math.sqrt(S.x * S.x + S.y * S.y + S.z * S.z)
    dist = r / math.tan(hfov * 0.5) * 1.02
    d = Vector(view).normalized()
    cam_loc = C + d * dist
    build_camera(cam_loc, C, lens)
    setup_render(os.path.join(OUT, 'prep_' + name + '.png'))
    bpy.ops.render.render(write_still=True)
    print('RENDERED', os.path.join(OUT, 'prep_' + name + '.png'), '(%.1fs)' % (time.time() - t0))


def sc_name(name):
    return os.path.join(OUT, 'prep_' + name + '.png')


def main():
    names = ONLY if ONLY else list(JOBS.keys())
    for n in names:
        render_job(n)
    print('all done')


if __name__ == '__main__':
    main()
