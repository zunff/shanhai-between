import bpy, math, mathutils, os
bpy.ops.wm.read_factory_settings(use_empty=True)
FAB=r"C:/code/driver/artifacts/fab"
bpy.ops.import_scene.gltf(filepath=os.path.join(FAB,"modular_shrine_roof_top_wkkmfaodw_high.glb"))
for suf in ["000","001","002","003"]:
    o=[x for x in bpy.context.scene.objects if x.type=="MESH" and ("TIER1_"+suf+"_") in x.name][0]
    vs=[o.matrix_world @ v.co for v in o.data.vertices]
    top=sorted(vs,key=lambda v:-v.z)[:40]
    print("TOP", suf, "zmax", round(max(v.z for v in vs),3), "top40 xy range", round(min(v.x for v in top),2), round(max(v.x for v in top),2), round(min(v.y for v in top),2), round(max(v.y for v in top),2), "avg", round(sum(v.x for v in top)/len(top),2), round(sum(v.y for v in top)/len(top),2))
    for px,py in [(1.1,0.95),(1.1,0.2),(1.1,1.7),(0.3,0.95),(1.9,0.95),(0.4,0.3),(1.8,1.6)]:
        b=[v.z for v in vs if abs(v.x-px)<0.12 and abs(v.y-py)<0.12]
        print("   sample",px,py,"zmax", round(max(b),2) if b else None, "n", len(b))
