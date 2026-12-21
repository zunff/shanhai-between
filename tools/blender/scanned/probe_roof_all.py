import bpy, os, math, mathutils
bpy.ops.wm.read_factory_settings(use_empty=True)
FAB=r"C:/code/driver/artifacts/fab"
for f in ["modular_shrine_roof_bottom_wkkmej0dw_high.glb","modular_shrine_roof_top_wkkmfaodw_high.glb"]:
    bpy.ops.import_scene.gltf(filepath=os.path.join(FAB,f))
objs=[o for o in bpy.context.scene.objects if o.type=="MESH"]
sc=bpy.context.scene
sc.render.engine="CYCLES"; sc.cycles.samples=12; sc.cycles.use_denoising=False
sc.render.resolution_x=520; sc.render.resolution_y=440; sc.render.image_settings.file_format="PNG"
w=bpy.data.worlds.new("W"); w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(0.55,0.6,0.68,1); w.node_tree.nodes["Background"].inputs[1].default_value=1.0; sc.world=w
sd=bpy.data.lights.new("Sun","SUN"); sd.energy=3.0; so=bpy.data.objects.new("Sun",sd); sc.collection.objects.link(so); so.rotation_euler=(math.radians(50),0,math.radians(25))
gm=bpy.data.materials.new("G"); gm.use_nodes=True; gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(0.32,0.33,0.35,1)
bpy.ops.mesh.primitive_plane_add(size=30, location=(1.1,0.9,-0.36)); gp=bpy.context.active_object; gp.data.materials.append(gm)
cd=bpy.data.cameras.new("C"); cam=bpy.data.objects.new("C",cd); sc.collection.objects.link(cam); sc.camera=cam; cd.lens=50
ctr=mathutils.Vector((1.1,0.9,0.35))
for nm,loc in [("front",(1.1,-8,3.2)),("f34",(6,-6,4.5)),("right",(9,0.9,3.2)),("top",(1.1,-5,9))]:
    cam.location=mathutils.Vector(loc); cam.rotation_euler=(ctr-cam.location).to_track_quat("-Z","Y").to_euler()
    sc.render.filepath="C:/code/driver/artifacts/scanned/roofprobe/all_"+nm+".png"
    bpy.ops.render.render(write_still=True); print("RENDERED",nm)
