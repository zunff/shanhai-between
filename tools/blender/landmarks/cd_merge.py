# -*- coding: utf-8 -*-
"""cd_merge.py (round 2, world-core import requirement) — collapse the hundreds of procedural singles in a raw GLB
into ~6 material-bucket meshes (Foliage / Wood / Ground / Roof / Lights / Props) while KEEPING shared-mesh instances
(scanned houses, bamboo clumps, repeated props) as real glTF instances. Result: <= ~30 unique meshes (Nanite builds),
same look, node count still small.
Run: blender -b --factory-startup -P tools/blender/landmarks/cd_merge.py -- <raw.glb> <merged.glb>
"""
import bpy, sys, os, re

argv = sys.argv[sys.argv.index('--') + 1:]
src, dst = os.path.abspath(argv[0]), os.path.abspath(argv[1])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
objs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
bpy.context.view_layer.update()

BUCKETS = [
    ('Foliage', ['leaf', 'bamboo', 'fern', 'canopy', 'foliage', 'moss', 'flower', 'reed', 'shrub']),
    ('Wood', ['wood', 'bark', 'trunk', 'stem', 'timber', 'log']),
    ('Ground', ['stone', 'pave', 'cobble', 'slab', 'brick', 'plaster', 'granite', 'rock', 'earth', 'mud', 'path', 'stele', 'water', 'creek', 'pool']),
    ('Roof', ['roof', 'tile', 'thatch']),
    ('Lights', ['glow', 'warm', 'led', 'lamp', 'lantern', 'light', 'neon', 'sign', 'gold', 'blue', 'red', 'jet', 'window', 'win', 'screen', 'banner', 'porcelain']),
]


def bucket_of(name):
    n = (name or '').lower()
    for b, keys in BUCKETS:
        for k in keys:
            if k in n:
                return b
    return 'Props'


def mat_names(o):
    return [s.material.name if s.material else '' for s in o.material_slots]


groups = {}
keep = []
for o in objs:
    if o.data.users > 1:
        keep.append(o)
        continue
    ms = mat_names(o)
    nm = o.name.lower()
    # single-use assets / props: multi-material single-mesh assets -> Props bucket
    if any(x.startswith('Mat_') for x in ms):
        b = bucket_of(ms[0]) if len(ms) == 1 else 'Props'
    else:
        b = bucket_of(ms[0] if ms else '')
        # non-Mat_ names (imported assets e.g. camphor, leaves_camphor): use object/material words too
        if b == 'Props':
            b = bucket_of(ms[0] + ' ' + nm)
    groups.setdefault(b, []).append(o)

out = []
for b, lst in groups.items():
    bpy.ops.object.select_all(action='DESELECT')
    for o in lst:
        o.select_set(True)
    a = lst[0]
    bpy.context.view_layer.objects.active = a
    if len(lst) > 1:
        bpy.ops.object.join()
    a.name = 'Merged_' + b
    a.data.name = 'Merged_' + b
    out.append(a)

allout = keep + out
for o in objs:
    if o not in allout:
        try:
            bpy.data.objects.remove(o, do_unlink=True)
        except Exception:
            pass
bpy.context.view_layer.update()
print('MERGE %s: %d objs -> %d (instances %d + merged %d) | unique meshes %d | grouped objs %d' % (
    os.path.basename(src), len(objs), len(allout), len(keep), len(out), len(set(o.data.name for o in allout)), sum(len(v) for v in groups.values())))

bpy.ops.object.select_all(action='DESELECT')
bpy.ops.export_scene.gltf(filepath=dst, export_format='GLB', use_selection=False, export_apply=True, export_yup=True,
                          export_texcoords=True, export_normals=True, export_materials='EXPORT', export_image_format='JPEG',
                          export_jpeg_quality=90, export_cameras=False, export_lights=False, export_extras=False, export_animations=False)
print('MERGED GLB', os.path.basename(dst), round(os.path.getsize(dst) / 1e6, 1), 'MB')
