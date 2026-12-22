# -*- coding: utf-8 -*-
"""
prep_shacman.py — 国产陕汽 X6000（CC BY 4.0, mormphy）→ prepared/shacman_tractor.glb

改动：转轴（raw 前 +X → 前 +Z）、米制缩放（鞍座顶 0.84→1.36m，×1.679）、落地/居中/鞍座对齐 z=-1.05、
      4×2 拆轮（WHEEL_steer_L/R、WHEEL_drive_L/R；后轮双胎按中面分左右）、车身漆改 SHANHAI 藏蓝、
      新增山海门贴（1024×400，双面）+ 前格栅 SHANHAI 徽标（768×256）；导出 GLB、贴图≤1024。

运行：
  "C:\\Program Files\\Blender Foundation\\Blender 4.5\\blender.exe" -b --factory-startup ^
      -P tools/blender/m5_truck/prep_shacman.py
"""
import os, sys, json, math, time
import bpy, bmesh
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
RAW = os.path.join(ROOT, 'artifacts', 'm5_assets', 'raw', 'shacman_x6000_highpoly.glb')
TEX = os.path.join(ROOT, 'artifacts', 'm5_assets', 'textures')
OUT = os.path.join(ROOT, 'artifacts', 'm5_assets', 'prepared')
sys.path.insert(0, HERE)
from glb_tex_patch import downscale_glb_images, read_glb, write_glb
from inspect_glb import analyze

# 原始 Blender 坐标（import 后，动画第 1 帧）实测（见 research/shacman_objects.json）：
Y_CENTER = 2.146      # 横向中心（Blender y = -raw z）
Z_SADDLE_RAW = 0.84   # 鞍座顶（Blender z）
X_SADDLE_RAW = -1.55  # 鞍座中心（Blender x = 前进方向）
S = None              # 由鞍座高 1.36 推得


def make_door_decal():
    """1024x400 RGBA：SHANHAI 山海物流 门贴（中性，不写冷链）。"""
    libs = os.path.join(ROOT, 'artifacts', 'm5_assets', '_pylibs')
    if os.path.isdir(libs) and libs not in sys.path:
        sys.path.insert(0, libs)
    from PIL import Image, ImageDraw, ImageFont
    W, H = 1024, 400
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    FD = r'C:\Windows\Fonts'
    NAVY = (15, 51, 80); CREAM = (242, 234, 217); ORANGE = (240, 106, 40)

    def f(n, s):
        return ImageFont.truetype(os.path.join(FD, n), int(s))

    # 品牌徽标（山+波）
    s = 168
    lg = Image.new('RGBA', (s, s), (0, 0, 0, 0)); ld = ImageDraw.Draw(lg)
    ld.rounded_rectangle((0, 0, s - 1, s - 1), radius=34, fill=ORANGE + (255,))
    c = s
    ld.ellipse((c * .60, c * .19, c * .78, c * .37), fill=CREAM + (255,))
    ld.polygon([(c * .13, c * .70), (c * .40, c * .27), (c * .52, c * .44), (c * .60, c * .36), (c * .88, c * .70)], fill=CREAM + (255,))
    ld.polygon([(c * .40, c * .27), (c * .365, c * .335), (c * .405, c * .345), (c * .425, c * .315), (c * .45, c * .35), (c * .475, c * .325), (c * .52, c * .44)], fill=ORANGE + (255,))
    ld.polygon([(c * .55, c * .70), (c * .68, c * .50), (c * .78, c * .60), (c * .85, c * .54), (c * .93, c * .70)], fill=CREAM + (255,))
    ld.rectangle((c * .10, c * .705, c * .92, c * .92), fill=ORANGE + (255,))
    for k, yy in enumerate((.755, .825, .885)):
        pts = [(c * (.13 + .76 * i / 40), c * (yy + .028 * math.sin(i / 40 * math.pi * 3.0 + k * 0.8) - .035 * i / 40)) for i in range(41)]
        ld.line(pts, fill=CREAM + (255,), width=max(2, int(c * .034)))
    im.alpha_composite(lg, (26, 22))
    d = ImageDraw.Draw(im)
    f_b = f('ariblk.ttf', 82)
    x = 222
    for ch in 'SHANHAI':
        d.text((x, 86), ch, font=f_b, fill=CREAM + (255,), anchor='ls')
        x += d.textlength(ch, font=f_b) + 2
    f_cn = f('msyhbd.ttc', 70)
    x += 14
    for ch in '山海物流':
        d.text((x, 86), ch, font=f_cn, fill=ORANGE + (255,), anchor='ls')
        x += d.textlength(ch, font=f_cn) + 4
    # subline
    f_s = f('ariblk.ttf', 25)
    xs = 226
    for i, item in enumerate(('LOGISTICS', 'LINEHAUL', 'SINCE 2008')):
        for ch in item:
            d.text((xs, 140), ch, font=f_s, fill=CREAM + (255,), anchor='ls')
            xs += d.textlength(ch, font=f_s) + 4
        xs += 8
        if i < 2:
            d.ellipse((xs, 131, xs + 5, 136), fill=ORANGE + (255,))
            xs += 14
    d.text((226, 186), '山海干线 · 准时必达 · 全程可视', font=f('msyhbd.ttc', 24), fill=(232, 224, 208, 240), anchor='ls')
    # bottom band
    d.rectangle((0, 248, W, 262), fill=ORANGE + (255,))
    d.rectangle((0, 274, W, 344), fill=CREAM + (255,))
    d.rectangle((0, 352, W, 362), fill=ORANGE + (255,))
    d.text((42, 309), 'SHANHAI LOGISTICS', font=f('ariblk.ttf', 32), fill=NAVY + (255,), anchor='ls')
    d.text((982, 309), 'SHANHAI · X6000', font=f('ariblk.ttf', 28), fill=NAVY + (255,), anchor='rs')
    out = os.path.join(TEX, 'shacman_door_decal.png')
    im.save(out, optimize=True)
    print('  decal ->', out, im.size, os.path.getsize(out))
    return out


def bbox_world(objs):
    mn = Vector((1e18, 1e18, 1e18)); mx = Vector((-1e18, -1e18, -1e18))
    for o in objs:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            for i in range(3):
                mn[i] = min(mn[i], w[i]); mx[i] = max(mx[i], w[i])
    return mn, mx


def half_object(obj, y_plane, keep_left, new_name):
    """复制 obj 的 mesh，按世界 y=y_plane 切半（keep_left: 保留 y>plane）。"""
    me = obj.data.copy(); ob = bpy.data.objects.new(new_name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.matrix_world = obj.matrix_world.copy()
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.transform(bm, matrix=ob.matrix_world, verts=bm.verts)
    geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
    bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-5, plane_co=(0.0, y_plane, 0.0), plane_no=(0.0, 1.0, 0.0),
                           clear_inner=keep_left, clear_outer=not keep_left)
    bm.to_mesh(me); bm.free()
    me.update()
    ob.matrix_world = Matrix.Identity(4)
    return ob


def join_group(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    # origin -> bbox center
    mn, mx = bbox_world([ob])
    ctr = (mn + mx) * 0.5
    bpy.context.scene.cursor.location = ctr
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    ob.name = name
    ob.data.name = name
    return ob, ctr


def main():
    t0 = time.time()
    print('=== prep shacman ===')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    bpy.ops.import_scene.gltf(filepath=RAW)
    bpy.context.view_layer.update()
    decal_path = make_door_decal()

    O = bpy.data.objects
    # 0) 清动画（raw 带 1 条动画，Blender 会在当前帧移位；统一清掉，保留当前姿态）
    for o in O:
        try:
            o.animation_data_clear()
        except Exception:
            pass
    bpy.context.view_layer.update()
    # 清父级（保留世界变换）+ 删空物体，得到扁平场景
    _ms = [o for o in bpy.data.objects if o.type == 'MESH']
    bpy.ops.object.select_all(action='DESELECT')
    for o in bpy.data.objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = _ms[0]
    bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM')
    for o in list(bpy.data.objects):
        if o.type != 'MESH':
            bpy.data.objects.remove(o, do_unlink=True)
    bpy.context.view_layer.update()

    # 去标：删除原厂字标/车型标几何（SHACMAN 字母、X6000）——前徽标由山海徽标覆盖
    for nm in ('Object_61', 'Object_93', 'Object_95', 'Object_97', 'Object_99'):
        if bpy.data.objects.get(nm) is not None:
            bpy.data.objects.remove(bpy.data.objects[nm], do_unlink=True)
    bpy.context.view_layer.update()
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    mn, mx = bbox_world(meshes)
    print('  raw bbox (Blender):', [round(v, 3) for v in mn], [round(v, 3) for v in mx])
    global S
    S = 1.36 / (Z_SADDLE_RAW - mn.z)
    z_shift = -1.05 - S * X_SADDLE_RAW
    print('  scale=%.6f  z_shift=%.4f  ground=%.4f' % (S, z_shift, mn.z))

    # 1) 拆轮：front L = 184(tire)+192(rim); front R = 197+188; rear L = 206 + 211/214 左半; rear R = 202 + 211/214 右半
    wheels = {}
    try:
        for nm in ('Object_184', 'Object_188', 'Object_192', 'Object_197', 'Object_202', 'Object_206', 'Object_211', 'Object_214'):
            assert O.get(nm) is not None, 'missing ' + nm
        tireL = O['Object_211']; tireR = O['Object_214']
        tL1 = half_object(tireL, Y_CENTER, True, '_half_211_L')
        tL2 = half_object(tireR, Y_CENTER, True, '_half_214_L')
        tR1 = half_object(tireL, Y_CENTER, False, '_half_211_R')
        tR2 = half_object(tireR, Y_CENTER, False, '_half_214_R')
        for nm in ('Object_211', 'Object_214'):
            bpy.data.objects.remove(O[nm], do_unlink=True)
        wheels['WHEEL_steer_L'], h = join_group([O['Object_184'], O['Object_192']], 'WHEEL_steer_L')
        wheels['WHEEL_steer_R'], _ = join_group([O['Object_197'], O['Object_188']], 'WHEEL_steer_R')
        wheels['WHEEL_drive_L'], _ = join_group([tL1, tL2, O['Object_206']], 'WHEEL_drive_L')
        wheels['WHEEL_drive_R'], _ = join_group([tR1, tR2, O['Object_202']], 'WHEEL_drive_R')
        print('  wheels split:', {k: len(v.data.polygons) for k, v in wheels.items()})
    except Exception as e:
        print('  WHEEL SPLIT FAILED:', e)
        wheels = {}

    bpy.context.view_layer.update()
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    wheel_objs = list(wheels.values())

    # 2) 统一变换：Rz(-90°)（raw 前 +X → -Y_bl = glTF +Z）+ 缩放 + 平移
    M = Matrix.Translation((S * (-Y_CENTER), -z_shift, -S * mn.z)) @ Matrix.Rotation(math.radians(-90.0), 4, 'Z') @ Matrix.Scale(S, 4)
    for o in meshes:
        o.matrix_world = M @ o.matrix_world
    bpy.context.view_layer.update()

    # 3) 应用全部变换（含轮组）；再把轮组轴心设为包围盒中心（hub），后轮半径补到与前轮一致
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0] if meshes else None
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for nm, ob in wheels.items():
        bpy.ops.object.select_all(action='DESELECT')
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')
        if True:
            ob.scale = (1.20, 1.20, 1.20)
            bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    bpy.context.view_layer.update()

    # 4) 材质：车身漆 → SHANHAI 藏蓝；保持 chrome/black
    paint = bpy.data.materials.get('Procedural_Car_paint')
    if paint and paint.use_nodes:
        b = paint.node_tree.nodes.get('Principled BSDF')
        b.inputs['Base Color'].default_value = (0.004, 0.024, 0.065, 1.0)
        b.inputs['Metallic'].default_value = 0.25
        b.inputs['Roughness'].default_value = 0.33
        for inp in b.inputs:
            if inp.name in ('Sheen Weight', 'Sheen Tint', 'Sheen Roughness'):
                try: inp.default_value = 0.0 if inp.name == 'Sheen Weight' else ((1.0, 1.0, 1.0, 1.0) if inp.type == 'RGBA' else 0.0)
                except Exception: pass
        for k in ('Coat Weight', 'Clearcoat'):
            if k in b.inputs:
                b.inputs[k].default_value = 0.42
                break
        print('  paint -> SHANHAI navy')
    # 玻璃略压暗
    gl = bpy.data.materials.get('Glass')
    if gl and gl.use_nodes:
        b = gl.node_tree.nodes.get('Principled BSDF')
        b.inputs['Base Color'].default_value = (0.10, 0.16, 0.19, 1.0)
        b.inputs['Roughness'].default_value = 0.08

    # 5) 贴花（门贴 ×2 + 前徽标）
    def mat_decal(name, path):
        m = bpy.data.materials.new(name); m.use_nodes = True
        nt = m.node_tree; bsdf = nt.nodes.get('Principled BSDF')
        bsdf.inputs['Roughness'].default_value = 0.55
        bsdf.inputs['Metallic'].default_value = 0.0
        img = bpy.data.images.load(path, check_existing=False)
        tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = img
        nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
        nt.links.new(tex.outputs['Alpha'], bsdf.inputs['Alpha'])
        m.use_backface_culling = False
        try:
            m.blend_method = 'CLIP'
        except Exception:
            pass
        return m

    root = bpy.data.objects.new('tractor', None)
    sc.collection.objects.link(root)

    def add_plane(name, verts, uvs, mat):
        me = bpy.data.meshes.new(name)
        me.from_pydata(verts, [], [(0, 1, 2, 3)])
        me.update()
        uvl = me.uv_layers.new(name='UVMap')
        for li, uv in enumerate(uvs):
            uvl.data[li].uv = uv
        me.materials.append(mat)
        ob = bpy.data.objects.new(name, me)
        sc.collection.objects.link(ob)
        ob.parent = root
        return ob

    # prepared Blender coords: x=left, y=back(-z_gltf), z=up
    md = mat_decal('M_ShacmanDoorDecal', decal_path)
    xL, xR = 1.128, -1.128
    yF, yR = -2.86, -1.95
    z0, z1 = 0.975, 1.325
    add_plane('shacman_decal_L',
              [(xL, yF, z0), (xL, yR, z0), (xL, yR, z1), (xL, yF, z1)],
              [(0, 0), (1, 0), (1, 1), (0, 1)], md)
    add_plane('shacman_decal_R',
              [(xR, yR, z0), (xR, yF, z0), (xR, yF, z1), (xR, yR, z1)],
              [(0, 0), (1, 0), (1, 1), (0, 1)], md)

    mb = mat_decal('M_ShacmanBadge', os.path.join(ROOT, 'tools', 'blender', 'truck-exterior', 'tex', 'badge_front.png'))
    yb = -3.010
    add_plane('shacman_badge_front',
              [(-0.44, yb, 1.40), (0.44, yb, 1.40), (0.44, yb, 1.72), (-0.44, yb, 1.72)],
              [(0, 0), (1, 0), (1, 1), (0, 1)], mb)

    # 6) 挂到 root（非轮组 mesh + 轮组）
    for o in [x for x in bpy.data.objects if x.type == 'MESH']:
        o.parent = root
        o.matrix_parent_inverse = Matrix.Identity(4)
    # 轮组整体下移，使轮胎触地（前轮底 0.064 → 0；鞍座/车体不动）
    # 轮胎触地修正放到导出后的 GLB 节点平移（脚本内 origin_set 后矩阵缓存不可靠）
    bpy.context.view_layer.update()

    # 7) 导出
    out = os.path.join(OUT, 'shacman_tractor.glb')
    bpy.ops.object.select_all(action='SELECT')
    bpy.context.view_layer.objects.active = root
    bpy.ops.export_scene.gltf(
        filepath=out, export_format='GLB', use_selection=True, export_apply=True, export_yup=True,
        export_texcoords=True, export_normals=True, export_tangents=False,
        export_materials='EXPORT', export_image_format='AUTO', export_jpeg_quality=90,
        export_cameras=False, export_lights=False, export_animations=False, export_skins=False,
        export_morph=False, export_extras=False, export_draco_mesh_compression_enable=False,
        export_vertex_color='NONE',
    )
    print('  exported %.2f MiB' % (os.path.getsize(out) / 1048576))

    # 8) alphaMode MASK + 贴图≤1024
    def patch(j):
        for m in j.get('materials', []):
            if m.get('name') in ('M_ShacmanDoorDecal', 'M_ShacmanBadge'):
                m['alphaMode'] = 'MASK'; m['alphaCutoff'] = 0.5; m['doubleSided'] = True
    jj, bb = read_glb(out)
    patch(jj)
    # 轮组触地：把所有 WHEEL_* 节点平移 Y -= 最低胎底（保证鞍座/车体不动）
    acc = jj['accessors']; meshes_j = jj['meshes']; wnodes = [n for n in jj['nodes'] if n.get('name', '').startswith('WHEEL_')]
    miny = 1e9
    for n in wnodes:
        for p in meshes_j[n['mesh']]['primitives']:
            _amin = acc[p['attributes']['POSITION']]['min']
            miny = min(miny, _amin[1] + (n.get('translation') or [0, 0, 0])[1])
    for n in wnodes:
        t = n.setdefault('translation', [0, 0, 0])
        t[1] -= miny
    print('  wheels lowered via node Y by %.4f m -> touch ground' % miny)
    write_glb(out, jj, bb)
    downscale_glb_images(out, out, max_side=1024, jpg_quality=90, verbose=True)

    # 9) 契约
    info = analyze(out)
    wheel_info = []
    for r in info['nodes_detail']:
        if r['node'].startswith('WHEEL_'):
            wheel_info.append({'name': r['node'], 'tris': r['tris'], 'world_center_gltf': r['world_center'],
                               'min': r['world_min'], 'max': r['world_max']})
    contract = {
        'name': 'shacman', 'source_glb': 'artifacts/m5_assets/raw/shacman_x6000_highpoly.glb',
        'prepared_glb': 'artifacts/m5_assets/prepared/shacman_tractor.glb',
        'bytes': info['bytes'], 'sha256': info['sha256'], 'tris_instanced': info['tris_total_instanced'],
        'nodes': info['nodes'], 'materials': info['materials'], 'images': info['images'],
        'bbox_min_gltf': info['bbox_min'], 'bbox_max_gltf': info['bbox_max'], 'bbox_size_gltf': info['bbox_size'],
        'root': 'tractor', 'mode': 'tractor', 'scale_applied': S, 'yaw_deg': -90,
        'saddle_center_gltf': [0.0, round(S * (Z_SADDLE_RAW - mn.z), 3), -1.05],
        'wheels': wheel_info,
        'gltf_convention': 'X=left, Y=up, Z=front; metres; ground y=0',
        'notes': '4x2; SHANHAI navy paint + door decals + front badge; wheels split to WHEEL_steer_L/R + WHEEL_drive_L/R',
    }
    with open(os.path.join(OUT, 'contract_shacman.json'), 'w', encoding='utf-8') as f:
        json.dump(contract, f, ensure_ascii=False, indent=1)
    print('  contract -> contract_shacman.json')
    print('  bbox', info['bbox_min'], info['bbox_max'], 'size', info['bbox_size'])
    for w in wheel_info:
        print('  ', w['name'], 'center', w['world_center_gltf'], 'min', w['min'], 'max', w['max'])
    print('  done shacman in %.1fs' % (time.time() - t0))


if __name__ == '__main__':
    main()
