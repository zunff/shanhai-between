# -*- coding: utf-8 -*-
"""
render_cab_eyecheck.py — 驾驶室眼位对照（只读现有 public/models/truck/cab_interior.glb）。

比较：
  A) authored 眼位（MANIFEST §2）   glTF (0.58, 2.76, 1.72)，HFOV≈93.3°
  B) M5 WIP 眼位（当前 ShanhaiTruck.cpp:372 LocalEye(40,150,290) cm → 根局部，UE→glTF）
     glTF (0.40, 2.90, 1.50)，HFOV 92°，pitch -2.5°，16:10
  C) M4 眼位（1eef35d，旧）        glTF (0.58, 3.06, 2.22)，HFOV 92°，pitch -2.5°

坐标：UE 卡车局部 (X=左, Y=前, Z=上) cm → glTF (X, Y_up, Z_fwd) m = (X, Z, Y)/100。
本脚本用只读导入 + 现成背景卡/灯光复刻原 preview 观感。输出到 artifacts/m5_assets/previews/cabcheck_*.png。
"""
import os, sys, math
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
CAB = os.path.join(ROOT, 'public', 'models', 'truck', 'cab_interior.glb')
TEX = os.path.join(ROOT, 'tools', 'blender', 'truck-interior', 'tex')
OUT = os.path.join(ROOT, 'artifacts', 'm5_assets', 'previews')
os.makedirs(OUT, exist_ok=True)

ARGV = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
FAST = '--fast' in ARGV
RES = (960, 600) if FAST else (1280, 800)
SAMPLES = 10 if FAST else 28

# (name, eye glTF m, target glTF m, HFOV deg)
SHOTS = [
    ('cabcheck_A_authored', (0.58, 2.76, 1.72), (0.58, 2.36, 31.72), 93.3),
    ('cabcheck_B_m5wip', (0.40, 2.90, 1.50), (0.40, 2.90 - 2.4 * math.tan(math.radians(2.5)), 1.50 + 2.4), 92.0),
    ('cabcheck_C_m4', (0.58, 3.06, 2.22), (0.58, 3.06 - 2.4 * math.tan(math.radians(2.5)), 2.22 + 2.4), 92.0),
]


def gb(p):
    return Vector((p[0], -p[2], p[1]))


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=CAB)
    sc = bpy.context.scene

    # world gradient (same as original preview)
    world = bpy.data.worlds.new('W')
    sc.world = world
    world.use_nodes = True
    nt = world.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputWorld')
    bg = nt.nodes.new('ShaderNodeBackground')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = -0.15
    mr.inputs['From Max'].default_value = 0.85
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    cr = ramp.color_ramp
    cr.elements[0].position = 0.0; cr.elements[0].color = (0.55, 0.30, 0.16, 1)
    cr.elements[1].position = 1.0; cr.elements[1].color = (0.035, 0.07, 0.19, 1)
    e = cr.elements.new(0.18); e.color = (0.50, 0.30, 0.24, 1)
    e = cr.elements.new(0.42); e.color = (0.16, 0.17, 0.32, 1)
    bg.inputs['Strength'].default_value = 0.55
    nt.links.new(tc.outputs['Generated'], sep.inputs['Vector'])
    nt.links.new(sep.outputs['Z'], mr.inputs['Value'])
    nt.links.new(mr.outputs['Result'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bg.inputs['Color'])
    nt.links.new(bg.outputs['Background'], out.inputs['Surface'])

    # emissive backdrop card 40 m ahead (preview-only)
    m = bpy.data.materials.new('Backdrop')
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    em = nt.nodes.new('ShaderNodeEmission')
    tx = nt.nodes.new('ShaderNodeTexImage')
    im = bpy.data.images.load(os.path.join(TEX, 'preview_backdrop.png'))
    im.colorspace_settings.name = 'sRGB'
    tx.image = im
    em.inputs['Strength'].default_value = 0.95
    nt.links.new(tx.outputs['Color'], em.inputs['Color'])
    nt.links.new(em.outputs['Emission'], o.inputs['Surface'])
    zc, xc = 41.72, 0.58
    W, H = 150.0, 75.0
    top = 3.3 + 0.635 * H
    bot = top - H
    vs = [tuple(gb(p)) for p in ((xc + W / 2, bot, zc), (xc - W / 2, bot, zc), (xc - W / 2, top, zc), (xc + W / 2, top, zc))]
    me = bpy.data.meshes.new('Card')
    me.from_pydata(vs, [], [(0, 1, 2, 3)])
    me.update()
    uvl = me.uv_layers.new(name='UVMap')
    for li, uv in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uvl.data[li].uv = uv
    me.materials.append(m)
    ob = bpy.data.objects.new('Card', me)
    sc.collection.objects.link(ob)
    ob.visible_shadow = False

    def add_light(name, kind, loc, target=None, energy=100.0, color=(1, 1, 1), size=(1, 1), radius=0.1, sun_angle=0.04):
        ld = bpy.data.lights.new(name, kind)
        ld.energy = energy
        ld.color = color
        ob = bpy.data.objects.new(name, ld)
        ob.location = gb(loc)
        if kind == 'AREA':
            ld.shape = 'RECTANGLE'
            ld.size = size[0]
            ld.size_y = size[1]
            if target:
                ob.rotation_euler = (gb(target) - gb(loc)).to_track_quat('-Z', 'Y').to_euler()
        elif kind == 'POINT':
            ld.shadow_soft_size = radius
        elif kind == 'SUN':
            ob.rotation_euler = (gb(target) - gb(loc)).to_track_quat('-Z', 'Y').to_euler()
            ld.angle = sun_angle
        sc.collection.objects.link(ob)

    add_light('Sun', 'SUN', (-4.0, 7.3, 12.0), (0.3, 2.0, 2.0), energy=3.4, color=(1.0, 0.63, 0.36), sun_angle=0.045)
    add_light('FillWin', 'AREA', (0.50, 3.02, 4.25), (0.58, 2.42, 2.3), energy=80.0, color=(1.0, 0.80, 0.62), size=(2.4, 1.2))
    add_light('FillSide', 'AREA', (1.42, 2.92, 2.20), (0.55, 2.55, 2.55), energy=42.0, color=(0.62, 0.76, 1.0), size=(0.9, 0.7))
    add_light('FillBounce', 'AREA', (0.55, 3.02, 0.95), (0.42, 2.35, 2.8), energy=26.0, color=(1.0, 0.86, 0.74), size=(1.2, 0.6))
    add_light('P_Foot', 'POINT', (0.58, 2.14, 2.64), energy=5.5, color=(1.0, 0.60, 0.30), radius=0.20)
    add_light('P_Console', 'POINT', (-0.16, 2.22, 2.84), energy=3.6, color=(1.0, 0.58, 0.28), radius=0.14)
    add_light('P_Header', 'POINT', (0.05, 3.02, 2.56), energy=2.6, color=(1.0, 0.74, 0.50), radius=0.18)
    add_light('P_Door', 'POINT', (1.06, 2.36, 2.48), energy=2.2, color=(1.0, 0.60, 0.32), radius=0.15)

    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = SAMPLES
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.04
    sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = RES
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    try:
        sc.view_settings.view_transform = 'AgX'
        sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception:
        pass

    for name, eye, target, hfov in SHOTS:
        lens = 18.0 / math.tan(math.radians(hfov * 0.5))
        cd = bpy.data.cameras.new(name)
        cd.sensor_fit = 'HORIZONTAL'
        cd.sensor_width = 36.0
        cd.lens = lens
        cd.clip_start = 0.02
        cd.clip_end = 600.0
        cam = bpy.data.objects.new(name, cd)
        cam.location = gb(eye)
        cam.rotation_euler = (gb(target) - gb(eye)).to_track_quat('-Z', 'Y').to_euler()
        sc.collection.objects.link(cam)
        sc.camera = cam
        sc.render.filepath = os.path.join(OUT, name + '.png')
        bpy.ops.render.render(write_still=True)
        print('RENDERED', sc.render.filepath)


if __name__ == '__main__':
    main()
