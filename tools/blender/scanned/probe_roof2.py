import bpy, math, mathutils, os
bpy.ops.wm.read_factory_settings(use_empty=True)
FAB=r"C:/code/driver/artifacts/fab"
for f in ["modular_shrine_roof_bottom_wkkmej0dw_high.glb","modular_shrine_roof_top_wkkmfaodw_high.glb"]:
    bpy.ops.import_scene.gltf(filepath=os.path.join(FAB,f))
for suf in ["003","001"]:
    for o in bpy.context.scene.objects:
        if o.type=="MESH" and ("TIER1_"+suf+"_") in o.name and ("wkkmej0dw" in o.name or "wkkmfaodw" in o.name):
            vs=[o.matrix_world @ v.co for v in o.data.vertices]
            best=None
            for a in range(0,91,5):
                c=math.cos(math.radians(a)); s=math.sin(math.radians(a))
                xs=[v.x*c - v.y*s for v in vs]; ys=[v.x*s + v.y*c for v in vs]
                area=(max(xs)-min(xs))*(max(ys)-min(ys))
                if best is None or area<best[0]: best=(area,a,min(xs),max(xs),min(ys),max(ys))
            area,a,x0,x1,y0,y1=best
            zs=[v.z for v in vs]
            print("ROT", o.name, "best angle", a, "ext", round(x1-x0,3), round(y1-y0,3), "z", round(min(zs),3), round(max(zs),3), "ctr", round((x0+x1)/2,3), round((y0+y1)/2,3))
            # at a=0 and 45
            for aa in (0,45,-45):
                c=math.cos(math.radians(aa)); s=math.sin(math.radians(aa))
                xs=[v.x*c - v.y*s for v in vs]; ys=[v.x*s + v.y*c for v in vs]
                print("   a=",aa,"ext", round(max(xs)-min(xs),3), round(max(ys)-min(ys),3))
