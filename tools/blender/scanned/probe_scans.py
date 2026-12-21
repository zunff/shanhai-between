# Probe the 6 Fab/Megascans source GLBs: per-object bbox / origin / material / image sizes.
# Run: blender -b --factory-startup -P tools/blender/scanned/probe_scans.py -- artifacts/fab artifacts/scanned/probe
import bpy, sys, os, json, math, mathutils

argv = sys.argv[sys.argv.index('--') + 1:]
src_dir = argv[0]
out_dir = argv[1]
os.makedirs(out_dir, exist_ok=True)
report = {}

for fn in sorted(os.listdir(src_dir)):
    if not fn.lower().endswith('.glb'):
        continue
    path = os.path.join(src_dir, fn)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    rec = {'file': fn, 'objects': [], 'images': [], 'materials': []}
    for o in bpy.context.scene.objects:
        if o.type != 'MESH':
            rec['objects'].append({'name': o.name, 'type': o.type, 'parent': o.parent.name if o.parent else None,
                                   'loc': [round(v, 4) for v in o.matrix_world.translation]})
            continue
        mn = mathutils.Vector((1e9, 1e9, 1e9)); mx = mathutils.Vector((-1e9, -1e9, -1e9))
        for c in o.bound_box:
            w = o.matrix_world @ mathutils.Vector(c)
            for i in range(3):
                mn[i] = min(mn[i], w[i]); mx[i] = max(mx[i], w[i])
        rec['objects'].append({
            'name': o.name, 'type': 'MESH', 'parent': o.parent.name if o.parent else None,
            'loc': [round(v, 4) for v in o.matrix_world.translation],
            'scale': [round(v, 4) for v in o.matrix_world.to_scale()],
            'rot': [round(math.degrees(v), 2) for v in o.matrix_world.to_euler()],
            'min': [round(v, 4) for v in mn], 'max': [round(v, 4) for v in mx],
            'size': [round(mx[i] - mn[i], 4) for i in range(3)],
            'verts': len(o.data.vertices), 'polys': len(o.data.polygons),
            'mats': [m.name if m else None for m in o.data.materials],
            'uv': [u.name for u in o.data.uv_layers],
        })
    for im in bpy.data.images:
        rec['images'].append({'name': im.name, 'size': list(im.size), 'filepath': im.filepath,
                              'packed': bool(im.packed_file), 'colorspace': im.colorspace_settings.name})
    for m in bpy.data.materials:
        rec['materials'].append({'name': m.name, 'use_nodes': m.use_nodes})
    report[fn] = rec
    print('=====', fn)
    for o in rec['objects']:
        if o['type'] == 'MESH':
            print('  MESH %-40s size=%s min=%s max=%s loc=%s verts=%d mats=%s' % (o['name'], o['size'], o['min'], o['max'], o['loc'], o['verts'], o['mats']))
        else:
            print('  %s %-40s loc=%s parent=%s' % (o['type'], o['name'], o['loc'], o['parent']))
    print('  IMAGES', [(i['name'], i['size'], i['packed']) for i in rec['images']])

with open(os.path.join(out_dir, 'probe.json'), 'w', encoding='utf-8') as f:
    json.dump(report, f, indent=1)
print('WROTE', os.path.join(out_dir, 'probe.json'))
