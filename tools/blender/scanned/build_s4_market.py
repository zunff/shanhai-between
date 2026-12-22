"""S4; run with Pillow-capable Python, not the embedded Blender interpreter.
Python script orchestrates source texture reduction and the isolated Blender pass, then
checks and previews the *exported* GLB. No other scanned output is rebuilt or replaced.
"""
from pathlib import Path
import os, sys, math, subprocess, json, io, random

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TMP = ROOT / 'artifacts/scanned/s4'
DEST = ROOT / 'public/models/scanned'
NAME = 'S4_MarketHouse'
OUT = DEST / (NAME + '.glb')
PREVIEW = DEST / 'previews'
BLENDER = os.environ.get('BLENDER', r'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe')
FILES = {'basket':'historic_bazaar_basket_wicker_old_24_high', 'sack':'historic_bazaar_sack_hemp_old_high',
         'kettle':'historic_bazaar_kettle_clay_old_high', 'wood':'modular_wooden_wall_kit_wcusdaudw_high',
         'eave':'modular_shrine_roof_bottom_wkkmej0dw_high'}


def sign_texture():
    from PIL import Image, ImageDraw, ImageFont
    font = ROOT / 'unreal/ThirdParty/Fonts/LXGWWenKai-Regular.ttf'
    rng = random.Random(407)
    im = Image.new('RGB', (1024, 512), '#271814')
    d = ImageDraw.Draw(im)
    # One shared atlas: horizontal gilt plaque and two loose tea-dyed curtain panels.
    d.rectangle((0,0,1023,245), fill='#133e39')
    d.rectangle((0,252,498,511), fill='#a63821')
    d.rectangle((503,252,1023,511), fill='#c89a58')
    for i in range(3600):
        x,y = rng.randrange(1024),rng.randrange(512)
        c = rng.randrange(-14,14)
        rgb = tuple(max(0,v+c) for v in im.getpixel((x,y)))
        if y<245: d.line((x,y,x+rng.randrange(3,110),y),rgb)
        else: d.line((x,y,x,y+rng.randrange(3,63)),rgb)
    for p,w in [(8,4),(16,1)]:
        d.rounded_rectangle((p,p,1023-p,245-p),radius=18,outline='#d9af68',width=w)
    def label(text,x,y,size,colour):
        d.text((x,y),text,font=ImageFont.truetype(str(font),size),anchor='mm',fill=colour,stroke_width=1)
    for i,ch in enumerate('山海茶铺'):
        label(ch,218+i*190,126,166,'#ffe8ab')
    for x in [82,942]:
        d.ellipse((x-37,85,x+37,159),outline='#cf9757',width=3)
        for j in range(-1,2):
            d.arc((x+j*13-12,99,x+j*13+8,132),start=255,end=95,fill='#daa862',width=3)
        d.chord((x-24,120,x+24,144),0,180,fill='#daa862')
    for i,ch in enumerate('盖碗'):
        label(ch,125+i*245,376,180,'#ffe1a1')
    for i,ch in enumerate('茶座'):
        label(ch,636+i*250,376,180,'#401e16')
    im.save(TMP/'S4_tea.png')


def run_blender(mode):
    subprocess.run([BLENDER,'-b','--factory-startup','-t','4','--python-exit-code','1','-P',str(Path(__file__).resolve()),'--',mode],check=True)


def check(path):
    from downsample_glb import read_glb
    from PIL import Image
    j,b = read_glb(path)
    assert len(j['meshes']) == len(j['nodes']) == 1 and 'matrix' not in j['nodes'][0]
    assert not {'translation','scale','rotation'}.intersection(j['nodes'][0])
    prim = j['meshes'][0]['primitives']
    assert all({'POSITION','NORMAL','TEXCOORD_0'} <= p['attributes'].keys() for p in prim)
    pos = [j['accessors'][p['attributes']['POSITION']] for p in prim]
    mn = [min(a['min'][k] for a in pos) for k in (0,2,1)]
    mx = [max(a['max'][k] for a in pos) for k in (0,2,1)]
    dims = []
    for img in j['images']:
        bv = j['bufferViews'][img['bufferView']]; i = bv.get('byteOffset',0)
        im = Image.open(io.BytesIO(b[i:i+bv['byteLength']]))
        dims.append(im.size); im.verify()
    tri = sum(j['accessors'][p['indices']]['count']//3 for p in prim)
    assert max(map(max,dims))<=1024 and abs(mn[2])<0.0001 and mx[1]<5.05 and tri<285000
    report = dict(min_m=mn,max_m=mx,bbox_m=[x-y for x,y in zip(mx,mn)],triangles=tri,
                  vertices=sum(a['count'] for a in pos),bytes=path.stat().st_size,
                  materials=[m['name'] for m in j['materials']],images=dims)
    print('S4 QC',report,flush=True)
    (TMP/'report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')


def main():
    TMP.mkdir(parents=True, exist_ok=True)
    PREVIEW.mkdir(exist_ok=True)
    if '--preview' not in sys.argv:
        for key,stem in FILES.items():
            source = ROOT/'artifacts'/('fab_m4' if stem.startswith('historic') else 'fab')/(stem+'.glb')
            target = TMP/(key+'.glb')
            if not target.exists() or target.stat().st_mtime < source.stat().st_mtime:
                subprocess.run([sys.executable,str(HERE/'downsample_glb.py'),str(source),str(target),
                                '1024' if key in ('wood','eave') else '512','90'],check=True)
        sign_texture()
        run_blender('assemble')
        check(TMP/OUT.name)
        (TMP/OUT.name).replace(OUT)
    run_blender('preview')


def assemble():
    import bpy
    from mathutils import Vector, Matrix
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    pieces=[]
    def src(path, key, ratio, part=''):
        bpy.ops.import_scene.gltf(filepath=str(path),merge_vertices=True)
        o,=[v for v in bpy.context.selected_objects if v.type=='MESH' and part in v.name]
        mw=o.matrix_world.copy(); o.parent=None; o.matrix_world=Matrix.Identity(4); o.data.transform(mw)
        bpy.context.view_layer.objects.active=o
        m=o.modifiers.new('Silhouette budget','DECIMATE'); m.ratio=ratio; m.use_collapse_triangulate=True
        bpy.ops.object.modifier_apply(modifier=m.name)
        bpy.context.view_layer.update()
        lo=Vector([min(c[k] for c in o.bound_box) for k in range(3)])
        hi=Vector([max(c[k] for c in o.bound_box) for k in range(3)])
        print('S4 SOURCE',key,tuple(hi-lo),len(o.data.polygons),flush=True)
        o.data.transform(Matrix.Translation((-(lo.x+hi.x)*.5,-(lo.y+hi.y)*.5,-lo.z)))
        for i,mat in enumerate(o.data.materials):
            mat.name='S4_'+key+'_'+str(i)
            for n in mat.node_tree.nodes:
                if n.type=='TEX_IMAGE' and n.image and not n.image.name.startswith('S4_'):
                    n.image.name='S4_'+key+'_'+n.image.name[-30:]
        return o,hi-lo

    def put(template,x,depth,z,scale=1,angle=0,size=None):
        o,extent=template
        ob=bpy.data.objects.new('shop_part',o.data.copy()); scene.collection.objects.link(ob)
        ob.scale=tuple(size[k]/extent[k] for k in range(3)) if size else (scale,)*3
        ob.rotation_euler.z=math.radians(angle); ob.location=(x,-depth,z)
        pieces.append(ob)
        return extent.z*scale+z

    shell=src(DEST/'S2_OldShopfront.glb','house',.165)
    put(shell,0,0,0)
    wood=src(TMP/'wood.glb','joinery',.14,'TIER1_003_')
    panel=src(TMP/'wood.glb','screen',.16,'TIER1_001_')
    eave=src(TMP/'eave.glb','canopy',.16,'TIER1_000_')
    # Share S2's existing 1K scanned tile material rather than duplicate the same maps.
    eave[0].data.materials[0]=shell[0].data.materials[3]
    panel[0].data.materials[0]=wood[0].data.materials[0]
    for i in range(3):
        put(eave, (i-1)*2.389,3.83,2.64,size=(2.414,2.0,.88))
    for x in (-3.21,-1.17,1.17,3.21):
        put(wood,x,4.36,0,size=(.166,.166,2.853))
    put(wood,0,4.37,2.61,size=(6.92,.185,.224))
    # Upper lattice screens cut lines of sight straight through the unlit house.
    for x in (-2.27,0,2.27): put(panel,x,2.32,3.18,size=(2.28,.14,2.58))
    for x in (-2.19,2.19):
        put(panel,x,4.08,.015,size=(1.84,.14,.82))
        put(wood,x,3.78,.79,size=(1.91,.81,.085))
        for edge in (-.835,.835): put(wood,x+edge,3.46,0,size=(.135,.135,.82))
    # Natural sizes inferred from world transforms; raise each prop by the counter surface.
    for key,ratio in [('basket',.125),('sack',.21),('kettle',.42)]:
        t=src(TMP/(key+'.glb'),key,ratio)
        if key=='basket':
            for x,y,s,a in [(-2.63,3.81,1.95,9),(-1.97,3.85,1.71,-27),(2.67,3.72,1.92,35)]: put(t,x,y,.869,s,a)
        if key=='sack':
            for x,y,s,a in [(1.48,4.40,1.29,23),(1.91,4.46,.97,-8),(-2.78,4.43,1.11,-28)]: put(t,x,y,0,s,a)
        if key=='kettle':
            put(t,1.75,3.78,.87,1.36,16); put(t,2.20,3.55,.87,.94,-25)
            kettle=t
    for key,ratio in [('Crate',.105),('DecoLantern',.113),('Stove',.27),('ClayPitcher',.095)]:
        t=src(DEST/('P_'+key+'.glb'),key,ratio)
        if key=='DecoLantern':
            for x in (-2.92,-1.5,1.5,2.92): put(t,x,4.36,1.962,.84,10)
        if key=='Crate':
            z=put(t,-1.96,4.48,0,1.4,5); put(t,-1.96,4.48,z-.01,1.29,-4)
        if key=='Stove':
            z=put(t,2.66,4.47,0,.91,-12); put(kettle,2.66,4.47,z-.012,1.06,5)
        if key=='ClayPitcher':
            for x,y,s in [(-1.48,3.7,1.28),(-1.52,4,.95),(2.29,3.98,.93)]: put(t,x,y,.868,s,27)

    # Original lettering only: a shop name inset in the front beam and a pair of service flags.
    mat=bpy.data.materials.new('S4_TeaLettering'); mat.use_nodes=True
    tree=mat.node_tree; img=tree.nodes.new('ShaderNodeTexImage'); img.image=bpy.data.images.load(str(TMP/'S4_tea.png'))
    bs=tree.nodes.get('Principled BSDF'); tree.links.new(img.outputs[0],bs.inputs['Base Color']); bs.inputs['Roughness'].default_value=.74
    def strip(x,d,z,w,h,u0,u1,v0,v1,folds=0):
        vs=[]; uv=[]; faces=[]; count=folds*6 or 1
        for j in range(count+1):
            t=j/count; f=math.sin(t*math.tau*folds)*.033
            for r in range(2):
                vs.append((x+w*(t-.5),-d+f,z+h*r+(1-r)*f*.45))
                uv.append(((u0+t*(u1-u0))/1024,1-(v1 if r==0 else v0)/512))
            if j: faces.append((2*j-2,2*j,2*j+1,2*j-1))
        mesh=bpy.data.meshes.new('TeaFascia'); mesh.from_pydata(vs,[],faces); mesh.materials.append(mat)
        layer=mesh.uv_layers.new(name='UVMap')
        for loop in mesh.loops: layer.data[loop.index].uv=uv[loop.vertex_index]
        obj=bpy.data.objects.new('TeaSign',mesh); scene.collection.objects.link(obj); pieces.append(obj)
    put(panel,0,4.86,2.36,size=(2.71,.135,.69))
    strip(0,4.935,2.389,2.63,.63,1,1022,1,244)
    for i,x in enumerate((-2.21,2.21)):
        strip(x,4.505,2.092,.95,.534,4+504*i,495+520*i,255,509,5)

    bpy.ops.object.select_all(action='DESELECT')
    for o in pieces:o.select_set(True)
    bpy.context.view_layer.objects.active=pieces[0]; bpy.ops.object.join()
    merged=bpy.context.object; merged.name=merged.data.name=NAME
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    bpy.ops.export_scene.gltf(filepath=str(TMP/OUT.name),export_format='GLB',use_selection=True,
                              export_yup=True,export_animations=False,export_image_format='AUTO',export_normals=True,
                              export_texcoords=True,export_cameras=False,export_lights=False)


def preview():
    import bpy
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(OUT))
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=6; sc.cycles.use_denoising=True
    sc.cycles.max_bounces=3; sc.render.resolution_percentage=100; sc.render.image_settings.file_format='PNG'
    sc.world=bpy.data.worlds.new('Open sky'); sc.world.use_nodes=True
    sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.53,.63,.73,1)
    bpy.ops.object.light_add(type='SUN'); light=bpy.context.object; light.data.energy=3.6
    light.rotation_euler=Vector((.55,1,-.79)).to_track_quat('-Z','Y').to_euler()
    light.data.angle=.08; light.data.color=(1,.86,.69)
    bpy.ops.mesh.primitive_plane_add(size=120,location=(0,0,-.002)); mat=bpy.data.materials.new('Paving')
    mat.diffuse_color=(.23,.21,.17,1); bpy.context.object.data.materials.append(mat)
    bpy.ops.object.camera_add(); cam=bpy.context.object; sc.camera=cam
    for key,loc,target,lens,w,h in [('front',(0,-16.5,4.43),(0,-1.7,3.32),46,960,900),
                                   ('stall',(1.45,-10,2.13),(0,-4.2,1.56),28,1200,620),
                                   ('f34',(10,-17,7.3),(0,-.9,3.04),45,1024,860)]:
        cam.location=loc; cam.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); cam.data.lens=lens
        sc.render.resolution_x=w; sc.render.resolution_y=h; sc.render.filepath=str(PREVIEW/(NAME+'_'+key+'.png'))
        bpy.ops.render.render(write_still=True)


if __name__=='__main__':
    if 'bpy' in sys.modules:
        {'assemble':assemble,'preview':preview}[sys.argv[-1]]()
    else: main()
