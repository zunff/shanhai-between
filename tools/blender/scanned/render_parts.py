# Render every mesh piece of a source GLB on its own (front = Blender -Y = glTF +Z = UE +Y).
# Run: blender -b --factory-startup -P tools/blender/scanned/render_parts.py -- <glb> <outdir> [views]
import bpy, sys, os, math, mathutils

argv = sys.argv[sys.argv.index('--') + 1:]
src = argv[0]
outdir = argv[1]
views = (argv[2] if len(argv) > 2 else 'fy,f45').split(',')
os.makedirs(outdir, exist_ok=True)
name = os.path.splitext(os.path.basename(src))[0]

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']

sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.samples = 10
sc.cycles.use_denoising = False
sc.render.resolution_x = 440; sc.render.resolution_y = 400
sc.render.image_settings.file_format = 'PNG'
sc.render.threads_mode = 'FIXED'; sc.render.threads = 4
w = bpy.data.worlds.new('W'); w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.55, 0.60, 0.68, 1)
w.node_tree.nodes['Background'].inputs[1].default_value = 1.0
sc.world = w
sd = bpy.data.lights.new('Sun', 'SUN'); sd.energy = 3.0
so = bpy.data.objects.new('Sun', sd); sc.collection.objects.link(so)
so.rotation_euler = (math.radians(50), 0, math.radians(25))
gm = bpy.data.materials.new('Ground'); gm.use_nodes = True
gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.32, 0.33, 0.35, 1)

for i, o in enumerate(meshes):
    for m in meshes:
        m.hide_render = (m != o)
    mn = mathutils.Vector((1e9, 1e9, 1e9)); mx = mathutils.Vector((-1e9, -1e9, -1e9))
    for c in o.bound_box:
        v = o.matrix_world @ mathutils.Vector(c)
        for k in range(3):
            mn[k] = min(mn[k], v[k]); mx[k] = max(mx[k], v[k])
    ctr = (mn + mx) * 0.5
    ext = mx - mn
    rad = max(ext.x, ext.y, ext.z) * 0.5
    # ground
    for g in [x for x in bpy.data.objects if x.name.startswith('PG_')]:
        bpy.data.objects.remove(g, do_unlink=True)
    bpy.ops.mesh.primitive_plane_add(size=rad * 18, location=(ctr.x, ctr.y, mn.z - 0.002))
    gp = bpy.context.active_object; gp.name = 'PG_ground'; gp.data.materials.append(gm)
    cam_data = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', cam_data)
    sc.collection.objects.link(cam); sc.camera = cam
    cam_data.lens = 50; cam_data.clip_end = rad * 40
    for vw in views:
        if vw == 'fy':      # camera on -Y side looking toward +Y (front view; glTF +Z)
            d = rad * 3.0
            cam.location = ctr + mathutils.Vector((0.0, -d, 0.05 * rad))
        elif vw == 'by':    # camera on +Y side (back view)
            d = rad * 3.0
            cam.location = ctr + mathutils.Vector((0.0, d, 0.05 * rad))
        elif vw == 'fx':    # camera on +X side
            d = rad * 3.0
            cam.location = ctr + mathutils.Vector((d, 0.0, 0.05 * rad))
        elif vw == 'f45':   # front-right 3/4
            d = rad * 3.1
            cam.location = ctr + mathutils.Vector((d * 0.62, -d * 0.62, d * 0.40))
        else:               # b45
            d = rad * 3.1
            cam.location = ctr + mathutils.Vector((d * 0.62, d * 0.62, d * 0.40))
        cam.rotation_euler = (ctr - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(outdir, '%s_%02d_%s.png' % (name, i, vw))
        bpy.ops.render.render(write_still=True)
        print('RENDERED', o.name, vw, [round(x, 3) for x in ext])
    bpy.data.objects.remove(cam, do_unlink=True)
    bpy.data.objects.remove(gp, do_unlink=True)
