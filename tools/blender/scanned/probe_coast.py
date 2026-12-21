# Probe the Fab/Megascans batch-2 source GLBs (coast + mountain): per-object bbox / origin / material / image sizes.
# Run: blender -b --factory-startup -P tools/blender/scanned/probe_coast.py -- artifacts/fab artifacts/scene_scans/probe
import bpy, sys, os, json, math, mathutils

argv = sys.argv[sys.argv.index('--') + 1:]
src_dir = argv[0]
out_dir = argv[1]
os.makedirs(out_dir, exist_ok=True)
report = {}

FILES = [
    'painted_wooden_door_vmqifgedw_high.glb',
    'framed_wooden_window_vmgjfabdw_high.glb',
    'modular_building_base_kit_wdetbjudw_high.glb',
    'modular_wooden_wall_kit_wcusdaudw_high.glb',
    'wooden_boat_vemgdcmbw_high.glb',
    'rope_coil_vcsoddfs_high.glb',
    'wooden_barrel_tmgpcg2fa_high.glb',
    'old_wooden_crate_xchoej3_high.glb',
    'smoked_fish_weflciqaa_high.glb',
    'japanese_stone_lantern_vkubdbv_high.glb',
    'japanese_decorative_lantern_veplchiqx_raw.glb',
    'old_stove_ueppbilga_high.glb',
    'clay_pitcher_tl0vfhxfa_raw.glb',
]

for fn in FILES:
    path = os.path.join(src_dir, fn)
    if not os.path.exists(path):
        print('MISSING', fn); continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    rec = {'file': fn, 'objects': [], 'images': [], 'materials': [], 'bytes': os.path.getsize(path)}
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
        rec['images'].append({'name': im.name, 'size': list(im.size), 'packed': bool(im.packed_file)})
    for m in bpy.data.materials:
        rec['materials'].append({'name': m.name, 'use_nodes': m.use_nodes})
    report[fn] = rec
    print('=====', fn)
    for o in rec['objects']:
        if o['type'] == 'MESH':
            print('  MESH %-44s size=%s min=%s max=%s loc=%s verts=%d mats=%s' % (o['name'], o['size'], o['min'], o['max'], o['loc'], o['verts'], o['mats']))
        else:
            print('  %s %-40s loc=%s parent=%s' % (o['type'], o['name'], o['loc'], o['parent']))
    print('  IMAGES', [(i['name'], i['size'], i['packed']) for i in rec['images']])

with open(os.path.join(out_dir, 'probe_coast.json'), 'w', encoding='utf-8') as f:
    json.dump(report, f, indent=1)
print('WROTE', os.path.join(out_dir, 'probe_coast.json'))
