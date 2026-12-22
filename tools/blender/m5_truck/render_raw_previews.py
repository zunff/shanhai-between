# -*- coding: utf-8 -*-
"""
render_raw_previews.py — 通用 GLB 预览（自动取景；核实候选/下载件内容与朝向；也可指定眼位看内饰）。

用法：
  blender -b --factory-startup -P tools/blender/m5_truck/render_raw_previews.py -- ^
      --glb path.glb --out out.png [--view fl|rl|front|rear|top|side|sideR] [--res 960x540] [--samples 16]
      [--eye x,y,z --target x,y,z --fov 75]   (glTF 坐标, 模型原始单位；给了 eye 就忽略自动取景)

fl = 3/4 front-left（Blender 前=-Y，左=+X）；rl = 3/4 rear-left。
"""
import os, sys, math
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
HDRI = os.path.join(ROOT, 'tools', 'blender', 'truck-exterior', 'tex_cc0', 'belfast_sunset_puresky_1k.hdr')

ARGV = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def arg_value(name, default=None):
    if name in ARGV:
        i = ARGV.index(name)
        if i + 1 < len(ARGV):
            return ARGV[i + 1]
    return default


GLB = os.path.abspath(arg_value('--glb'))
OUT = os.path.abspath(arg_value('--out'))
VIEW = arg_value('--view', 'fl')
RES = [int(v) for v in arg_value('--res', '960x540').lower().split('x')]
SAMPLES = int(arg_value('--samples', '16'))
EYE = arg_value('--eye')
TARGET = arg_value('--target')
FOV = float(arg_value('--fov', '75'))


def gb(p):
    """glTF point -> Blender (x, -z, y)."""
    return Vector((p[0], -p[2], p[1]))


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    bpy.ops.import_scene.gltf(filepath=GLB)
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    mn = Vector((1e18, 1e18, 1e18))
    mx = Vector((-1e18, -1e18, -1e18))
    for o in meshes:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            for i in range(3):
                mn[i] = min(mn[i], w[i])
                mx[i] = max(mx[i], w[i])
    C = (mn + mx) * 0.5
    S = mx - mn
    print('BBOX_BLENDER min=%s max=%s size=%s' % (tuple(round(v, 3) for v in mn), tuple(round(v, 3) for v in mx), tuple(round(v, 3) for v in S)))

    # world
    w = bpy.data.worlds.new('W')
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes.get('Background')
    if os.path.isfile(HDRI):
        env = nt.nodes.new('ShaderNodeTexEnvironment')
        env.image = bpy.data.images.load(HDRI, check_existing=True)
        nt.links.new(env.outputs['Color'], bg.inputs['Color'])
        bg.inputs['Strength'].default_value = 1.0
    else:
        bg.inputs['Color'].default_value = (0.4, 0.45, 0.55, 1)
        bg.inputs['Strength'].default_value = 1.0

    # ground at model floor
    bpy.ops.mesh.primitive_plane_add(size=max(S.x, S.y) * 14 + 20, location=(C.x, C.y, mn.z - 0.002 * max(S)))
    g = bpy.context.object
    gm = bpy.data.materials.new('Ground')
    gm.use_nodes = True
    b = gm.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (0.09, 0.09, 0.095, 1)
    b.inputs['Roughness'].default_value = 0.85
    g.data.materials.append(gm)

    # lights
    sd = bpy.data.lights.new('Sun', 'SUN')
    sd.energy = 4.2
    sd.angle = math.radians(3)
    sd.color = (1.0, 0.92, 0.82)
    so = bpy.data.objects.new('Sun', sd)
    sc.collection.objects.link(so)
    so.rotation_euler = (math.radians(52), 0, math.radians(38))
    ad = bpy.data.lights.new('Fill', 'AREA')
    ad.energy = 1200 * (max(S) / 10.0) ** 2
    ad.size = max(S) * 1.2
    ad.color = (0.75, 0.84, 1.0)
    ao = bpy.data.objects.new('Fill', ad)
    sc.collection.objects.link(ao)
    ao.location = C + Vector((max(S) * 0.8, -max(S) * 0.5, max(S) * 0.8))
    ao.rotation_euler = (Vector(C) - ao.location).to_track_quat('-Z', 'Y').to_euler()

    # camera
    cd = bpy.data.cameras.new('Cam')
    cam = bpy.data.objects.new('Cam', cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    if EYE:
        eye = [float(v) for v in EYE.split(',')]
        tgt = [float(v) for v in TARGET.split(',')] if TARGET else [0, 0, 0]
        cam.location = gb(eye)
        cam.rotation_euler = (gb(tgt) - gb(eye)).to_track_quat('-Z', 'Y').to_euler()
        cd.lens = 18.0 / math.tan(math.radians(FOV * 0.5))
        cd.clip_start = 0.01
        # 内饰补光（相对眼位）
        fills = [((0.0, -0.9, 1.2), 60.0 * (max(S) / 60.0) ** 2, (1.0, 0.86, 0.70), 1.5),
                 ((1.5, -0.4, 0.2), 18.0 * (max(S) / 60.0) ** 2, (0.70, 0.82, 1.0), 1.5),
                 ((-2.0, 0.6, 1.0), 14.0 * (max(S) / 60.0) ** 2, (1.0, 0.78, 0.6), 2.0)]
        for k, (off, en, col, rad) in enumerate(fills):
            ld = bpy.data.lights.new('CabFill%d' % k, 'POINT')
            ld.energy = en
            ld.color = col
            ld.shadow_soft_size = rad
            lo = bpy.data.objects.new('CabFill%d' % k, ld)
            sc.collection.objects.link(lo)
            lo.location = gb((eye[0] + off[0], eye[1] + off[1], eye[2] + off[2]))
    else:
        cd.sensor_width = 36.0
        cd.lens = 46.0
        cd.clip_start = max(S) * 0.005
        hfov = 2 * math.atan(18.0 / cd.lens)
        r = 0.5 * math.sqrt(S.x * S.x + S.y * S.y + S.z * S.z)
        dist = r / math.tan(hfov * 0.5) * 1.10
        dirs = {
            'fl': Vector((0.72, -1.0, 0.36)),
            'rl': Vector((0.72, 1.0, 0.40)),
            'front': Vector((0.0, -1.0, 0.22)),
            'rear': Vector((0.0, 1.0, 0.24)),
            'top': Vector((0.0, -0.25, 1.0)),
            'side': Vector((1.0, 0.0, 0.20)),
            'sideR': Vector((-1.0, 0.0, 0.20)),
        }
        d = dirs.get(VIEW, dirs['fl']).normalized()
        cam.location = C + d * dist
        cam.rotation_euler = (C - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cd.clip_end = max(5000.0, max(S) * 60 + 200)

    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = SAMPLES
    sc.cycles.use_denoising = True
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.04
    sc.render.resolution_x, sc.render.resolution_y = RES
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    sc.render.filepath = OUT
    try:
        sc.view_settings.view_transform = 'AgX'
        sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception:
        pass
    sc.view_settings.exposure = 0.7
    bpy.ops.render.render(write_still=True)
    print('RENDERED', OUT)


if __name__ == '__main__':
    main()
