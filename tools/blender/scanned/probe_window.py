# Measure the wall panel window opening (where the recessed window geometry sits) for panel 003 / 004.
import bpy, mathutils, os
FAB = r'C:/code/driver/artifacts/fab'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(FAB, 'modular_building_wall_kit_vjtadajdw_high.glb'))
for suffix in ['003', '004']:
    o = [x for x in bpy.context.scene.objects if x.type == 'MESH' and ('TIER1_' + suffix + '_') in x.name][0]
    vs = [o.matrix_world @ v.co for v in o.data.vertices]
    # recessed window: y > 0.07 and x in [0.9, 2.6]
    rec = [v for v in vs if v.y > 0.07 and 0.8 < v.x < 2.7 and 0.2 < v.z < 2.9]
    if rec:
        print(suffix, 'recessed count', len(rec), 'x', round(min(v.x for v in rec), 3), round(max(v.x for v in rec), 3),
              'y', round(min(v.y for v in rec), 3), round(max(v.y for v in rec), 3),
              'z', round(min(v.z for v in rec), 3), round(max(v.z for v in rec), 3))
    # histogram of min y per z band for x near centre
    for z0 in [i * 0.2 for i in range(15)]:
        band = [v for v in vs if z0 <= v.z < z0 + 0.2 and 1.0 < v.x < 2.5]
        if band:
            print('  z %.1f..%.1f miny=%.3f maxy=%.3f n=%d' % (z0, z0 + 0.2, min(v.y for v in band), max(v.y for v in band), len(band)))
    mid = [v for v in vs if 1.1 < v.z < 2.1 and 0.8 < v.x < 2.7]
    if mid:
        for ylo, yhi in [(0.05,0.09),(0.09,0.12),(0.12,0.2),(0.2,0.35)]:
            b = [v for v in mid if ylo <= v.y < yhi]
            if b: print('  MID y %.2f..%.2f x=%.3f..%.3f n=%d' % (ylo,yhi,min(v.x for v in b),max(v.x for v in b),len(b)))
    col = [v for v in vs if 1.5 < v.x < 2.0 and 0.3 < v.z < 2.9]
    for ylo, yhi in [(0.05,0.09),(0.09,0.12),(0.12,0.2),(0.2,0.35)]:
        b = [v for v in col if ylo <= v.y < yhi]
        if b: print('  COL y %.2f..%.2f z=%.3f..%.3f n=%d' % (ylo,yhi,min(v.z for v in b),max(v.z for v in b),len(b)))
    # x histogram of recessed verts
    if rec:
        for x0 in [i * 0.1 + 0.9 for i in range(18)]:
            band = [v for v in rec if x0 <= v.x < x0 + 0.1]
            if band:
                print('  x %.1f..%.1f y=%.3f..%.3f z=%.2f..%.2f n=%d' % (x0, x0 + 0.1, min(v.y for v in band), max(v.y for v in band), min(v.z for v in band), max(v.z for v in band), len(band)))
