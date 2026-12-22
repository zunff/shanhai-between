# -*- coding: utf-8 -*-
"""
prep_m5_assets.py — 把下载到的 CC-BY 候选规整为游戏可直接评估/导入的 GLB（只读 raw → artifacts/m5_assets/prepared/）。

处理：统一缩放（米制）、朝向（车头/挂车前端 +Z，左 +X，上 +Y）、落地/根轴心、可选减面、贴图 ≤1024、重命名根节点。

  Scania R440 牵引车：s=0.08323（鞍座顶 1.36 m = 现 trailer.glb 牵引销高度）；root 原点=地面、纵向中心线，
      鞍座中心 z=-1.05（与现游戏 Hitch 偏移一致）；front axle z≈+2.17，rear axle z≈-1.98（4×2）。
  trailer_reefer：Noblecat `semi_trailer.glb`，原 2.935 单位长、前端 -Z → 旋转 180°、缩放 4.634 → 13.6 m；
      root=牵引销（高 1.36 m），前端 z=+2.45，后端 -11.15。
  trailer_flatbed：Arsen `flatbed_trailer.glb`，10.93 单位 → ×1.2442 = 13.6 m；前端 z=+2.20，后端 -11.40。
  trailer_box：NLM `truck_trailer_free.glb`，40.68 单位 → ×0.33435 = 13.6 m；前端 z=+2.60，后端 -11.00；
      637k tris → Decimate(collapse, ratio 0.14) ≈ 89k tris。

运行：
  "C:\\Program Files\\Blender Foundation\\Blender 4.5\\blender.exe" -b --factory-startup ^
      -P tools/blender/m5_truck/prep_m5_assets.py -- [--only scania,reefer,flatbed,box]
"""
import os, sys, json, math, time
import bpy
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
RAW = os.path.join(ROOT, 'artifacts', 'm5_assets', 'raw')
OUT = os.path.join(ROOT, 'artifacts', 'm5_assets', 'prepared')
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE)
from glb_tex_patch import downscale_glb_images

ARGV = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def arg_value(name, default=None):
    if name in ARGV:
        i = ARGV.index(name)
        if i + 1 < len(ARGV):
            return ARGV[i + 1]
    return default


ONLY = [s.strip() for s in arg_value('--only', 'scania,reefer,flatbed,box').split(',') if s.strip()]

# 每个资产的规整参数 ----------------------------------------------------------
# mode: 'tractor' (鞍座顶=1.36m, z=-1.05) / 'trailer' (root=牵引销@1.36m, 前端 z=front_z)
ASSETS = {
    'scania': dict(src=os.path.join(RAW, 'scania', 'source', 'scania_r440.glb'), out='scania_tractor.glb',
                   root='tractor', mode='tractor', rot180=False, scale=1.36 / 16.34,
                   saddle_raw=(0.0, 16.34, -18.15), decimate=1.0, max_tex=1024),
    'reefer': dict(src=os.path.join(RAW, 'semi_trailer.glb'), out='trailer_reefer.glb',
                   root='trailer', mode='trailer', rot180=True, scale=13.6 / 2.935, front_z=2.45,
                   decimate=1.0, max_tex=1024),
    'flatbed': dict(src=os.path.join(RAW, 'flatbed_trailer.glb'), out='trailer_flatbed.glb',
                    root='trailer', mode='trailer', rot180=False, scale=13.6 / 10.931, front_z=2.20,
                    decimate=1.0, max_tex=1024),
    'box': dict(src=os.path.join(RAW, 'truck_trailer_free.glb'), out='trailer_box.glb',
                root='trailer', mode='trailer', rot180=False, scale=13.6 / 40.678, front_z=2.60,
                decimate=0.14, max_tex=1024),
}


def mesh_bbox(objs):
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


def prep(name, cfg):
    t0 = time.time()
    print('=== prep %s ===' % name)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    bpy.ops.import_scene.gltf(filepath=cfg['src'])
    bpy.context.view_layer.update()
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    mn0, mx0 = mesh_bbox(meshes)
    print('  raw bbox (Blender): min=%s max=%s' % (tuple(round(v, 3) for v in mn0), tuple(round(v, 3) for v in mx0)))

    # 1) clear parent hierarchy, keep world transforms
    bpy.ops.object.select_all(action='DESELECT')
    for o in bpy.data.objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM')
    # delete empties
    for o in list(bpy.data.objects):
        if o.type != 'MESH':
            bpy.data.objects.remove(o, do_unlink=True)
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    bpy.context.view_layer.update()

    # 2) unified raw -> rotated+scaled about origin (Blender coords; front=-Y, left=+X, up=+Z)
    s = cfg['scale']
    R = Matrix.Rotation(math.radians(180.0), 4, 'Z') if cfg['rot180'] else Matrix.Identity(4)
    S = Matrix.Scale(s, 4)
    M = R @ S
    for o in meshes:
        o.matrix_world = M @ o.matrix_world
    bpy.context.view_layer.update()
    mn, mx = mesh_bbox(meshes)

    # 3) translation targets
    if cfg['mode'] == 'tractor':
        sx, sy, sz = cfg['saddle_raw']  # glTF raw -> Blender (x, -z, y)
        saddle_bl = M @ Vector((sx, -sz, sy))
        tx = -0.5 * (mn.x + mx.x)
        ty = 1.05 - saddle_bl.y            # saddle -> z_glTF = -1.05
        tz = -mn.z                          # lowest point on ground z=0
    else:
        tx = -0.5 * (mn.x + mx.x)
        ty = -cfg['front_z'] - mn.y         # front-most -> z_glTF = +front_z
        tz = -1.36 - mn.z                   # ground at z=-1.36 (kingpin root at 1.36 m)
    T = Matrix.Translation((tx, ty, tz))
    for o in meshes:
        o.matrix_world = T @ o.matrix_world
    bpy.context.view_layer.update()

    # 4) decimate (collapse) if requested
    if cfg['decimate'] < 0.999:
        bpy.ops.object.select_all(action='DESELECT')
        for o in meshes:
            o.select_set(True)
        bpy.context.view_layer.objects.active = meshes[0]
        # apply transforms first so collapse ratios behave & normals consistent
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        print('  decimating %d meshes ratio=%.3f ...' % (len(meshes), cfg['decimate']))
        for o in meshes:
            mod = o.modifiers.new('M5Decimate', 'DECIMATE')
            mod.decimate_type = 'COLLAPSE'
            mod.ratio = cfg['decimate']
            mod.use_collapse_triangulate = True
        for o in meshes:
            bpy.context.view_layer.objects.active = o
            try:
                bpy.ops.object.modifier_apply(modifier='M5Decimate')
            except Exception as e:
                print('  decimate apply fail', o.name, e)
    else:
        bpy.ops.object.select_all(action='DESELECT')
        for o in meshes:
            o.select_set(True)
        bpy.context.view_layer.objects.active = meshes[0]
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    # 5) new clean root + parent
    root = bpy.data.objects.new(cfg['root'], None)
    sc.collection.objects.link(root)
    for o in meshes:
        o.parent = root
        o.matrix_parent_inverse = Matrix.Identity(4)
        o.matrix_world = o.matrix_world  # keep
    bpy.context.view_layer.update()
    for o in bpy.data.objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = root

    # 6) export
    out = os.path.join(OUT, cfg['out'])
    bpy.ops.export_scene.gltf(
        filepath=out, export_format='GLB', use_selection=True, export_apply=True, export_yup=True,
        export_texcoords=True, export_normals=True, export_tangents=False,
        export_materials='EXPORT', export_image_format='AUTO', export_jpeg_quality=90,
        export_cameras=False, export_lights=False, export_animations=False, export_skins=False,
        export_morph=False, export_extras=False, export_draco_mesh_compression_enable=False,
        export_vertex_color='NONE',
    )
    print('  exported %.2f MiB' % (os.path.getsize(out) / 1048576))

    # 7) textures <= max_tex
    downscale_glb_images(out, out, max_side=cfg['max_tex'], jpg_quality=90, verbose=True)

    # 8) contract json (measured)
    from inspect_glb import analyze
    info = analyze(out)
    contract = {
        'name': name,
        'source_glb': os.path.relpath(cfg['src'], ROOT).replace('\\', '/'),
        'prepared_glb': os.path.relpath(out, ROOT).replace('\\', '/'),
        'bytes': info['bytes'], 'sha256': info['sha256'], 'tris_instanced': info['tris_total_instanced'],
        'nodes': info['nodes'], 'materials': info['materials'], 'images': info['images'],
        'bbox_min_gltf': info['bbox_min'], 'bbox_max_gltf': info['bbox_max'], 'bbox_size_gltf': info['bbox_size'],
        'root': cfg['root'], 'mode': cfg['mode'], 'scale_applied': s, 'rot180_yaw': bool(cfg['rot180']),
        'decimate_ratio': cfg['decimate'], 'max_texture': cfg['max_tex'],
        'gltf_convention': 'X=left, Y=up, Z=front; metres; ' + ('ground y=0' if cfg['mode'] == 'tractor' else 'ground y=-1.36 (root = kingpin @1.36 m)'),
        'notes': '',
    }
    with open(os.path.join(OUT, 'contract_%s.json' % name), 'w', encoding='utf-8') as f:
        json.dump(contract, f, ensure_ascii=False, indent=1)
    print('  contract ->', os.path.join(OUT, 'contract_%s.json' % name))
    print('  done %s in %.1fs' % (name, time.time() - t0))


if __name__ == '__main__':
    for k in ONLY:
        prep(k, ASSETS[k])
    print('ALL DONE')
