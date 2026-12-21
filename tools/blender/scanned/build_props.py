# Prepare the 9 small scanned props (batch 2) as standalone 1024-texture GLBs for UE / scene dressing (task-28).
#   P_Boat, P_Barrel, P_Crate, P_RopeCoil, P_SmokedFish, P_StoneLantern, P_DecoLantern, P_Stove, P_ClayPitcher
# Each: metric, bottom z=0, X/Y centred, material renamed Mat_Scan_<Name>; the two "raw" scans (552k / 504k verts)
# are decimated to ~10-14k tris before export. Output raw -> artifacts/scene_scans/raw/P_*.glb (then downsample_glb.py).
# Run: blender -b --factory-startup -P tools/blender/scanned/build_props.py -- [P_Boat ...]
import sys, os, math, json, mathutils
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import bpy
import scene_asm as S

PROPS = [
    # out name, source glb, material-name substring, decimate ratio (0 = keep)
    ('P_Boat', 'wooden_boat_vemgdcmbw_high.glb', 'Wooden_Boat', 0.0),
    ('P_Barrel', 'wooden_barrel_tmgpcg2fa_high.glb', 'Wooden_Barrel', 0.0),
    ('P_Crate', 'old_wooden_crate_xchoej3_high.glb', 'Old_Wooden_Crate', 0.0),
    ('P_RopeCoil', 'rope_coil_vcsoddfs_high.glb', 'Rope_Coil', 0.0),
    ('P_SmokedFish', 'smoked_fish_weflciqaa_high.glb', 'Smoked_Fish', 0.0),
    ('P_StoneLantern', 'japanese_stone_lantern_vkubdbv_high.glb', 'Japanese_Stone_Lantern', 0.0),
    ('P_DecoLantern', 'japanese_decorative_lantern_veplchiqx_raw.glb', 'Japanese_Decorative_Lantern', 0.020),
    ('P_Stove', 'old_stove_ueppbilga_high.glb', 'Old_Stove', 0.0),
    ('P_ClayPitcher', 'clay_pitcher_tl0vfhxfa_raw.glb', 'Clay_Pitcher', 0.025),
]

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ONLY = set(argv)
report = {}
rp = os.path.join(S.SCENE, 'build_report.json')
old = {}
if os.path.exists(rp):
    try:
        old = json.load(open(rp, encoding='utf-8'))
    except Exception:
        old = {}

for name, fn, matkey, ratio in PROPS:
    if ONLY and name not in ONLY:
        continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(S.FAB, fn))
    meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    # unparent keeping transform, then join
    for o in meshes:
        mw = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = mw
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1:
        bpy.ops.object.join()
    obj = bpy.context.view_layer.objects.active
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    obj.name = name; obj.data.name = name
    # material names
    for i, m in enumerate(obj.data.materials):
        if m:
            m.name = 'Mat_Scan_' + name[2:]
            m.use_backface_culling = False
    for m in bpy.data.materials:
        if m.name.startswith('Mat_Scan'):
            m.use_backface_culling = False

    tris_before = sum(len(p.vertices) - 2 for p in obj.data.polygons)
    if ratio > 0:
        mod = obj.modifiers.new('dec', 'DECIMATE')
        mod.ratio = ratio
        try:
            mod.use_collapse_triangulate = True
        except Exception:
            pass
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=mod.name)
    # recentre X/Y, bottom z=0
    vs = [v.co.copy() for v in obj.data.vertices]
    mn = mathutils.Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
    mx = mathutils.Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
    dx = -0.5 * (mn.x + mx.x); dy = -0.5 * (mn.y + mx.y); dz = -mn.z
    for v in obj.data.vertices:
        v.co.x += dx; v.co.y += dy; v.co.z += dz
    obj.data.update()
    bpy.context.view_layer.update()

    out = os.path.join(S.RAW, name + '.glb')
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True, export_apply=True,
                              export_yup=True, export_texcoords=True, export_normals=True, export_tangents=False,
                              export_materials='EXPORT', export_image_format='AUTO', export_animations=False,
                              export_cameras=False, export_lights=False, export_extras=False)
    tris = sum(len(p.vertices) - 2 for p in obj.data.polygons)
    rec = dict(name=name, source=fn, bbox=[round(mx.x - mn.x, 3), round(mx.y - mn.y, 3), round(mx.z - mn.z, 3)],
               verts=len(obj.data.vertices), tris=tris, tris_before=tris_before,
               materials=[m.name for m in obj.data.materials if m], raw_bytes=os.path.getsize(out))
    report[name] = rec
    old[name] = rec
    print('PROP', json.dumps(rec, ensure_ascii=False))

json.dump(old, open(rp, 'w', encoding='utf-8'), indent=1)
print('REPORT', rp)
