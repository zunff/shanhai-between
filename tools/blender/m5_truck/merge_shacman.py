# -*- coding: utf-8 -*-
"""
merge_shacman.py — 可选性能版：把 prepared/shacman_tractor.glb 的 93 个车身网格合并成 1 个 body
（保留 4 个 WHEEL_* 独立节点 + 2 个贴花），输出 prepared/shacman_tractor_merged.glb。

静态外观没有模块化需求；合并后 UE 静态网格组件 98→8（1 body + 4 wheels + 2 decals + root），
材质槽仍在（~24 段），但只 1 个 StaticMeshComponent，降低组件/场景代理开销。几何/坐标/轮毂不变。

运行：blender -b --factory-startup -P tools/blender/m5_truck/merge_shacman.py
"""
import os, sys, math
import bpy
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
src = os.path.join(ROOT, 'artifacts', 'm5_assets', 'prepared', 'shacman_tractor.glb')
out = os.path.join(ROOT, 'artifacts', 'm5_assets', 'prepared', 'shacman_tractor_merged.glb')
sys.path.insert(0, HERE)
from glb_tex_patch import read_glb, write_glb
from inspect_glb import analyze

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
bpy.context.view_layer.update()
KEEP = ('WHEEL_steer_L', 'WHEEL_steer_R', 'WHEEL_drive_L', 'WHEEL_drive_R', 'shacman_decal_L', 'shacman_decal_R', 'shacman_badge_front')
body = [o for o in bpy.data.objects if o.type == 'MESH' and o.name not in KEEP]
print('body parts:', len(body))
bpy.ops.object.select_all(action='DESELECT')
for o in body:
    o.select_set(True)
bpy.context.view_layer.objects.active = body[0]
bpy.ops.object.join()
ob = bpy.context.view_layer.objects.active
ob.name = 'shacman_body'
ob.data.name = 'shacman_body'
print('joined ->', ob.name, 'verts', len(ob.data.vertices), 'polys', len(ob.data.polygons))
root = bpy.data.objects.get('tractor')
if root is None:
    root = bpy.data.objects.new('tractor', None)
    bpy.context.scene.collection.objects.link(root)
for o in bpy.data.objects:
    if o.type == 'MESH' and o.parent is None:
        o.parent = root
bpy.context.view_layer.update()
bpy.ops.object.select_all(action='SELECT')
bpy.context.view_layer.objects.active = root
bpy.ops.export_scene.gltf(
    filepath=out, export_format='GLB', use_selection=True, export_apply=True, export_yup=True,
    export_texcoords=True, export_normals=True, export_tangents=False,
    export_materials='EXPORT', export_image_format='AUTO', export_jpeg_quality=90,
    export_cameras=False, export_lights=False, export_animations=False, export_skins=False,
    export_morph=False, export_extras=False, export_draco_mesh_compression_enable=False,
    export_vertex_color='NONE',
)
j, b = read_glb(out)
for m in j.get('materials', []):
    if m.get('name') in ('M_ShacmanDoorDecal', 'M_ShacmanBadge'):
        m['alphaMode'] = 'MASK'; m['alphaCutoff'] = 0.5; m['doubleSided'] = True
write_glb(out, j, b)
info = analyze(out)
print('MERGED', info['bytes'], 'tris', info['tris_total_instanced'], 'nodes', info['nodes'], 'mats', info['materials'], 'bbox', info['bbox_min'], info['bbox_max'])
for r in info['nodes_detail']:
    print(' ', r['node'], 'tris', r['tris'], 'center', r['world_center'])
