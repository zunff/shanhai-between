# Probe candidate GLBs for Xi'an landmarks: bbox (m), tris, materials, images; optional quick preview render.
# Run: blender -b --factory-startup -P tools/blender/landmarks/xa_probe.py -- <outdir> <glb...>
import bpy, sys, os, math, mathutils, json
argv = sys.argv[sys.argv.index('--') + 1:]
outdir = argv[0]; files = argv[1:]
os.makedirs(outdir, exist_ok=True)

def world_bbox(objs):
    mn = mathutils.Vector((1e18, 1e18, 1e18)); mx = mathutils.Vector((-1e18, -1e18, -1e18))
    for o in objs:
        for c in o.bound_box:
            w = o.matrix_world @ mathutils.Vector(c)
            for i in range(3):
                mn[i] = min(mn[i], w[i]); mx[i] = max(mx[i], w[i])
    return mn, mx

for path in files:
    name = os.path.splitext(os.path.basename(path))[0]
    try:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=path)
        sc = bpy.context.scene
        objs = [o for o in sc.objects if o.type == 'MESH']
        mn, mx = world_bbox(objs)
        ext = mx - mn
        tris = 0
        for o in objs:
            o.data.calc_loop_triangles(); tris += len(o.data.loop_triangles)
        mats = sorted({m.name for o in objs for m in o.data.materials if m})
        imgs = [(im.name, im.size[0], im.size[1]) for im in bpy.data.images if im.size[0] > 0]
        print('PROBE', json.dumps(dict(name=name, objects=len(objs), tris=tris, size=[round(ext[i], 2) for i in range(3)],
              min=[round(mn[i], 2) for i in range(3)], mats=mats[:8], nimg=len(imgs), imgs=imgs[:6]), ensure_ascii=False), flush=True)
        if '--norender' in argv:
            continue
        sc.render.engine = 'CYCLES'; sc.cycles.samples = 10; sc.cycles.use_denoising = False
        sc.render.resolution_x = 560; sc.render.resolution_y = 440
        sc.render.image_settings.file_format = 'PNG'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 8
        sc.view_settings.view_transform = 'Filmic'
        w = bpy.data.worlds.new('W'); w.use_nodes = True
        w.node_tree.nodes['Background'].inputs[0].default_value = (0.55, 0.65, 0.8, 1)
        w.node_tree.nodes['Background'].inputs[1].default_value = 1.0
        sc.world = w
        sd = bpy.data.lights.new('Sun', 'SUN'); sd.energy = 3.5; sd.angle = math.radians(3)
        so = bpy.data.objects.new('Sun', sd); sc.collection.objects.link(so)
        so.rotation_euler = (math.radians(52), 0, math.radians(-35))
        # ground
        bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, mn.z - 0.01))
        gp = bpy.context.active_object; gp.scale = (max(ext.x, ext.y) * 4, max(ext.x, ext.y) * 4, 1)
        gm = bpy.data.materials.new('G'); gm.use_nodes = True
        gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.22, 0.21, 0.2, 1)
        gp.data.materials.append(gm)
        ctr = (mn + mx) * 0.5
        r = max(ext.x, ext.y, ext.z)
        cd = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', cd); sc.collection.objects.link(cam); sc.camera = cam
        cd.lens = 40; cd.clip_end = 4000
        # front (Blender -Y side)
        loc = ctr + mathutils.Vector((0.75 * r, -1.55 * r, 0.35 * r))
        cam.location = loc; cam.rotation_euler = (ctr - loc).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(outdir, name + '.png')
        bpy.ops.render.render(write_still=True)
        print('RENDERED', name, flush=True)
    except Exception as ex:
        print('PROBE_FAIL', name, repr(ex), flush=True)
