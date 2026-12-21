# Preview renderer for the assembled scanned street houses (front, front 3/4, back 3/4).
# Run: blender -b --factory-startup -P tools/blender/scanned/render_building.py -- <outdir> <glb...>
import bpy, sys, os, math, mathutils
argv = sys.argv[sys.argv.index('--') + 1:]
outdir = argv[0]; files = argv[1:]
os.makedirs(outdir, exist_ok=True)

for path in files:
    name = os.path.splitext(os.path.basename(path))[0]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    objs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    mn = mathutils.Vector((1e9, 1e9, 1e9)); mx = mathutils.Vector((-1e9, -1e9, -1e9))
    for o in objs:
        for c in o.bound_box:
            w = o.matrix_world @ mathutils.Vector(c)
            for i in range(3):
                mn[i] = min(mn[i], w[i]); mx[i] = max(mx[i], w[i])
    ctr = (mn + mx) * 0.5; ext = mx - mn
    W, D, H = ext.x, ext.y, ext.z
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = False
    sc.render.resolution_x = 840; sc.render.resolution_y = 740
    sc.render.image_settings.file_format = 'PNG'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 5
    sc.view_settings.view_transform = 'Filmic'; sc.view_settings.look = 'Medium High Contrast'
    w = bpy.data.worlds.new('W'); w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.52, 0.62, 0.78, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = 1.0
    sc.world = w
    sd = bpy.data.lights.new('Sun', 'SUN'); sd.energy = 4.2; sd.color = (1.0, 0.86, 0.68); sd.angle = math.radians(2.0)
    so = bpy.data.objects.new('Sun', sd); sc.collection.objects.link(so)
    so.rotation_euler = (math.radians(56), 0, math.radians(-38))
    # warm ground + a road strip in front
    gm = bpy.data.materials.new('Ground'); gm.use_nodes = True
    bs = gm.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (0.20, 0.19, 0.17, 1); bs.inputs['Roughness'].default_value = 0.9
    bpy.ops.mesh.primitive_plane_add(size=90, location=(0, 0, mn.z - 0.002)); gp = bpy.context.active_object; gp.data.materials.append(gm)
    rm = bpy.data.materials.new('Road'); rm.use_nodes = True
    rb = rm.node_tree.nodes['Principled BSDF']; rb.inputs['Base Color'].default_value = (0.10, 0.10, 0.11, 1); rb.inputs['Roughness'].default_value = 0.8
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, mn.y - 4.5, mn.z - 0.001)); rp = bpy.context.active_object
    rp.scale = (30, 4.5, 1); rp.data.materials.append(rm)
    cd = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', cd); sc.collection.objects.link(cam); sc.camera = cam
    cd.lens = 42; cd.clip_end = 400
    views = {
        'front': (ctr + mathutils.Vector((0.0, -D * 1.15 - 4.0, 1.0)), ctr + mathutils.Vector((0, 0, 0.2))),
        'f34': (ctr + mathutils.Vector((W * 1.15 + 3.0, -D * 1.25 - 5.0, H * 0.30)), ctr + mathutils.Vector((0, 0, 0.0))),
        'b34': (ctr + mathutils.Vector((-W * 1.0 - 3.0, D * 1.25 + 5.0, H * 0.45)), ctr + mathutils.Vector((0, 0, 0.0))),
    }
    for vn, (loc, tgt) in views.items():
        cam.location = loc
        cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(outdir, name + '_' + vn + '.png')
        bpy.ops.render.render(write_still=True)
        print('RENDERED', name, vn)
