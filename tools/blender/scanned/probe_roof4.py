import bpy, os
bpy.ops.wm.read_factory_settings(use_empty=True)
FAB=r"C:/code/driver/artifacts/fab"
for f in ["modular_shrine_roof_bottom_wkkmej0dw_high.glb","modular_shrine_roof_top_wkkmfaodw_high.glb"]:
    bpy.ops.import_scene.gltf(filepath=os.path.join(FAB,f))
for key,suf in [("wkkmej0dw","000"),("wkkmej0dw","001"),("wkkmej0dw","002"),("wkkmfaodw","000"),("wkkmfaodw","003")]:
    o=[x for x in bpy.context.scene.objects if x.type=="MESH" and key in x.name and ("TIER1_"+suf+"_") in x.name][0]
    vs=[o.matrix_world @ v.co for v in o.data.vertices]
    x0=min(v.x for v in vs); x1=max(v.x for v in vs); y0=min(v.y for v in vs); y1=max(v.y for v in vs)
    print("GRID", key, suf, "x", round(x0,2), round(x1,2), "y", round(y0,2), round(y1,2), "z", round(min(v.z for v in vs),2), round(max(v.z for v in vs),2))
    for j in range(5):
        row=[]
        for i in range(5):
            px=x0+(x1-x0)*(i+0.5)/5; py=y0+(y1-y0)*(j+0.5)/5
            b=[v.z for v in vs if abs(v.x-px)<0.12 and abs(v.y-py)<0.12]
            row.append(round(max(b),2) if b else None)
        print("   y=%.2f"% (y0+(y1-y0)*(j+0.5)/5), row)
