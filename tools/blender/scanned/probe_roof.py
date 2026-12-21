# Quick roof combination test. Renders selected meshes from the shrine roof top/bottom GLBs.
import bpy, sys, os, math, mathutils
argv = sys.argv[sys.argv.index('--') + 1:]
outdir = argv[0]
os.makedirs(outdir, exist_ok=True)
FAB = r'C:/code/driver/artifacts/fab'
sc = bpy.context.scene

def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 12; sc.cycles.use_denoising = False
    sc.render.resolution_x = 520; sc.render.resolution_y = 440
    sc.render.image_settings.file_format = 'PNG'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 4
    w = bpy.data.worlds.new('W'); w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.55, 0.60, 0.68, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = 1.0; sc.world = w
    sd = bpy.data.lights.new('Sun', 'SUN'); sd.energy = 3.0
    so = bpy.data.objects.new('Sun', sd); sc.collection.objects.link(so)
    so.rotation_euler = (math.radians(50), 0, math.radians(25))
    return sc

def render(name, objs):
    sc = bpy.context.scene
    mn = mathutils.Vector((1e9, 1e9, 1e9)); mx = mathutils.Vector((-1e9, -1e9, -1e9))
    for o in objs:
        for c in o.bound_box:
            v = o.matrix_world @ mathutils.Vector(c)
            for k in range(3):
                mn[k] = min(mn[k], v[k]); mx[k] = max(mx[k], v[k])
    ctr = (mn + mx) * 0.5; ext = mx - mn; rad = max(ext.x, ext.y, ext.z) * 0.5
    gm = bpy.data.materials.new('G'); gm.use_nodes = True
    gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.32, 0.33, 0.35, 1)
    bpy.ops.mesh.primitive_plane_add(size=rad * 18, location=(ctr.x, ctr.y, mn.z - 0.002))
    gp = bpy.context.active_object; gp.data.materials.append(gm)
    cd = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', cd); sc.collection.objects.link(cam); sc.camera = cam
    cd.lens = 50; cd.clip_end = rad * 40
    d = rad * 3.1
    cam.location = ctr + mathutils.Vector((d * 0.62, -d * 0.62, d * 0.42))
    cam.rotation_euler = (ctr - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(outdir, name + '.png')
    bpy.ops.render.render(write_still=True)
    print('RENDERED', name, [round(v, 3) for v in ext])

def load(file, keep):
    before = set(bpy.context.scene.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(FAB, file))
    out = []
    for o in [x for x in bpy.context.scene.objects if x not in before]:
        if o.type == 'MESH':
            if any(('TIER1_' + k + '_') in o.name for k in keep):
                out.append(o)
            else:
                bpy.data.objects.remove(o, do_unlink=True)
    return out

# bottom_003 (full lower) + top_001 (full upper)
for tag, bot, top, dz in [
    ('A_b003_t001_up084', '003', '001', 0.84),
    ('B_b003_t001_same', '003', '001', 0.0),
    ('C_b001_t001_up084', '001', '001', 0.84),
    ('D_b001_t000_up084', '001', '000', 0.84),
    ('E_b000_t002_up082', '000', '002', 0.82),
]:
    setup()
    b = load('modular_shrine_roof_bottom_wkkmej0dw_high.glb', [bot])
    t = load('modular_shrine_roof_top_wkkmfaodw_high.glb', [top])
    for o in t:
        o.location.z += dz
    bpy.context.view_layer.update()
    render(tag, b + t)

# single pieces for reference
for tag, file, keep in [
    ('S_bottom003', 'modular_shrine_roof_bottom_wkkmej0dw_high.glb', ['003']),
    ('S_bottom001', 'modular_shrine_roof_bottom_wkkmej0dw_high.glb', ['001']),
    ('S_top001', 'modular_shrine_roof_top_wkkmfaodw_high.glb', ['001']),
    ('S_top000', 'modular_shrine_roof_top_wkkmfaodw_high.glb', ['000']),
]:
    setup()
    b = load(file, keep)
    render(tag, b)

