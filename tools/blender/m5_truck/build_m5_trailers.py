# -*- coding: utf-8 -*-
"""
build_m5_trailers.py — M5 Plan B：基于现有 public/models/truck/trailer.glb 派生三款可区分半挂。

  box     厢式半挂  = 现冷藏半挂去掉冷机/冷机油箱 + 青绿「BOX EXPRESS 厢式快运」侧板/尾标
  reefer  冷藏半挂  = 现冷藏半挂（保留冷机/冷机油箱）+ 侧板/尾标降采样到 ≤1024
  flatbed 平板半挂  = 保留底盘/三轴/支腿/侧防护/工具箱/备胎/尾灯/后防钻，去掉箱体/车门/冷机，
                      新增木地板 + 深蓝边梁 + 前挡板(含字标) + 栏栅立柱/横杆 + 绳钩 + 反光带

所有输出：root 节点仍为 `trailer`，原点 = 鞍座牵引销（glTF 0,0,0），正面 +Z，地面 y=-1.36，
与现 trailer.glb 完全同一挂接契约；WHEEL_trailer_L1..R3 节点名、位置、半径不变。
输出目录：artifacts/m5_assets/variants/（lead 确认后再进 public/models/truck/）。

运行：
  "C:\\Program Files\\Blender Foundation\\Blender 4.5\\blender.exe" -b --factory-startup ^
      -P tools/blender/m5_truck/build_m5_trailers.py -- [--only box,reefer,flatbed]

依赖：tools/blender/m5_truck/make_m5_textures.py 生成的 artifacts/m5_assets/textures/*。
"""
import os, sys, json, struct, math, time
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
SRC_GLB = os.path.join(ROOT, 'public', 'models', 'truck', 'trailer.glb')
TEX = os.path.join(ROOT, 'artifacts', 'm5_assets', 'textures')
OUT_DIR = os.path.join(ROOT, 'artifacts', 'm5_assets', 'variants')
os.makedirs(OUT_DIR, exist_ok=True)

ARGV = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def arg_value(name, default=None):
    if name in ARGV:
        i = ARGV.index(name)
        if i + 1 < len(ARGV):
            return ARGV[i + 1]
    return default


ONLY = [s.strip() for s in (arg_value('--only', 'box,reefer,flatbed')).split(',') if s.strip()]


# ----------------------------------------------------------------------------
# GLB helpers (read/write/patch)
# ----------------------------------------------------------------------------
def read_glb(path):
    with open(path, 'rb') as f:
        data = f.read()
    magic, ver, length = struct.unpack_from('<III', data, 0)
    assert magic == 0x46546C67, 'not a GLB: ' + path
    off = 12
    j = None
    binc = b''
    while off < length:
        clen, ctype = struct.unpack_from('<II', data, off)
        chunk = data[off + 8: off + 8 + clen]
        if ctype == 0x4E4F534A:
            j = json.loads(chunk.decode('utf-8'))
        elif ctype == 0x004E4942:
            binc = chunk
        off += 8 + clen
    return j, binc


def write_glb(path, j, binc):
    js = json.dumps(j, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    while len(js) % 4:
        js += b' '
    while len(binc) % 4:
        binc += b'\x00'
    total = 12 + 8 + len(js) + 8 + len(binc)
    with open(path, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, total))
        f.write(struct.pack('<II', len(js), 0x4E4F534A))
        f.write(js)
        f.write(struct.pack('<II', len(binc), 0x004E4942))
        f.write(binc)


def patch_glb(path, fn):
    j, binc = read_glb(path)
    fn(j)
    write_glb(path, j, binc)


def post_patch(path):
    """强制字标材质 alphaMode=MASK + 双面（与现 trailer.glb 的 M_RearBrand 一致）。"""
    def fn(j):
        n = 0
        for m in j.get('materials', []):
            nm = m.get('name', '')
            if nm in ('M_RearBrand', 'M_FlatbedSideDecal', 'M_FlatbedHeadDecal'):
                m['alphaMode'] = 'MASK'
                m['alphaCutoff'] = 0.5
                m['doubleSided'] = True
                n += 1
        print('  patch alpha MASK materials:', n)
    patch_glb(path, fn)


# ----------------------------------------------------------------------------
# Blender helpers
# ----------------------------------------------------------------------------
def clean_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def import_base():
    bpy.ops.import_scene.gltf(filepath=SRC_GLB)
    root = bpy.data.objects.get('trailer')
    assert root is not None, 'root trailer missing'
    return root


def del_objects(names):
    for n in names:
        o = bpy.data.objects.get(n)
        if o is not None:
            bpy.data.objects.remove(o, do_unlink=True)


def replace_tex(mat_name, img_path):
    mat = bpy.data.materials.get(mat_name)
    assert mat is not None, 'material missing: ' + mat_name
    assert os.path.isfile(img_path), 'texture missing: ' + img_path
    img = bpy.data.images.load(img_path, check_existing=False)
    try:
        img.colorspace_settings.name = 'sRGB'
    except Exception:
        pass
    hit = 0
    for nd in mat.node_tree.nodes:
        if nd.type == 'TEX_IMAGE':
            nd.image = img
            hit += 1
    assert hit >= 1, 'no image node in ' + mat_name
    print('  tex %-14s <- %s' % (mat_name, os.path.basename(img_path)))


def export_glb(out_path, root):
    for o in bpy.data.objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = root
    bpy.ops.export_scene.gltf(
        filepath=out_path, export_format='GLB', use_selection=True, export_apply=True, export_yup=True,
        export_texcoords=True, export_normals=True, export_tangents=False,
        export_materials='EXPORT', export_image_format='AUTO', export_jpeg_quality=90,
        export_cameras=False, export_lights=False, export_animations=False, export_skins=False,
        export_morph=False, export_extras=False, export_draco_mesh_compression_enable=False,
        export_vertex_color='NONE',
    )
    post_patch(out_path)
    print('  exported %s  %.2f MiB' % (out_path, os.path.getsize(out_path) / 1048576))


def make_mat(name, base, metallic=0.0, roughness=0.5, coat=0.0):
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = (base[0], base[1], base[2], 1.0)
    bsdf.inputs['Metallic'].default_value = metallic
    bsdf.inputs['Roughness'].default_value = roughness
    for key in ('Coat Weight', 'Clearcoat'):
        if key in bsdf.inputs:
            bsdf.inputs[key].default_value = coat
            break
    m.use_backface_culling = False
    return m


def make_tex_mat(name, img_path, normal_path=None, roughness=0.6, alpha=False, base=(1, 1, 1), normal_strength=0.55):
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = (base[0], base[1], base[2], 1.0)
    bsdf.inputs['Roughness'].default_value = roughness
    bsdf.inputs['Metallic'].default_value = 0.0
    img = bpy.data.images.load(img_path, check_existing=False)
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = img
    tex.location = (-420, 240)
    nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    if alpha:
        nt.links.new(tex.outputs['Alpha'], bsdf.inputs['Alpha'])
    if normal_path:
        nimg = bpy.data.images.load(normal_path, check_existing=False)
        try:
            nimg.colorspace_settings.name = 'Non-Color'
        except Exception:
            pass
        ntex = nt.nodes.new('ShaderNodeTexImage')
        ntex.image = nimg
        ntex.location = (-620, -180)
        nm = nt.nodes.new('ShaderNodeNormalMap')
        nm.location = (-260, -180)
        nm.inputs['Strength'].default_value = normal_strength
        nt.links.new(ntex.outputs['Color'], nm.inputs['Color'])
        nt.links.new(nm.outputs['Normal'], bsdf.inputs['Normal'])
    m.use_backface_culling = False
    if alpha:
        try:
            m.blend_method = 'CLIP'
        except Exception:
            pass
    return m


# --- mesh assembly helpers ---------------------------------------------------
class MeshBuilder:
    """Collects quads/boxes with per-face material index + UVs, then makes one mesh object."""

    def __init__(self, name, origin=(0, 0, 0)):
        self.name = name
        self.origin = origin
        self.verts = []
        self.faces = []
        self.fmat = []
        self.uvs = []          # per loop (flattened in face order)
        self.mats = []
        self.has_uv = False

    def mat(self, name):
        if name not in self.mats:
            self.mats.append(name)
        return self.mats.index(name)

    def add_quad(self, corners, matname, uvs=None):
        """corners: 4 tuples CCW seen from outside; uvs: 4 (u,v) or None."""
        b = len(self.verts)
        self.verts.extend([tuple(c) for c in corners])
        self.faces.append((b, b + 1, b + 2, b + 3))
        self.fmat.append(self.mat(matname))
        if uvs is None:
            self.has_uv = True
            uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
        elif uvs is not False:
            self.has_uv = True
        if uvs is not False:
            self.uvs.extend(uvs)
        else:
            self.uvs.extend([(0, 0)] * 4)

    def add_box(self, center, size, matname, rot_z=0.0):
        cx, cy, cz = center
        hx, hy, hz = size[0] * 0.5, size[1] * 0.5, size[2] * 0.5
        # local corner offsets (CCW winding as in the layout below)
        base = [(-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz),
                (-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz)]
        if rot_z:
            cr, sr = math.cos(rot_z), math.sin(rot_z)
            base = [(x * cr - y * sr, x * sr + y * cr, z) for (x, y, z) in base]
        vs = [(cx + x, cy + y, cz + z) for (x, y, z) in base]
        b = len(self.verts)
        self.verts.extend(vs)
        quads = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        mi = self.mat(matname)
        self.has_uv = True
        for q in quads:
            self.faces.append(tuple(b + i for i in q))
            self.fmat.append(mi)
            # simple planar UV from local coords; good enough for plain mats
            self.uvs.extend([(0, 0), (1, 0), (1, 1), (0, 1)])

    def add_box_uv(self, center, size, matname, uv_rect=(0, 0, 1, 1)):
        """Box whose +X/-X/+Y/-Y faces get a planar tiled UV (for M_Reflective strips)."""
        self.add_box(center, size, matname)
        # override the last 6 faces' UVs: only the two largest side faces matter
        u0, v0, u1, v1 = uv_rect
        # indices of the last 6 faces: bottom, top, front(-Y), right(+X), back(+Y), left(-X)
        base = len(self.verts) - 8
        vs = self.verts[base:base + 8]
        start = len(self.faces) - 6
        for fi, q in enumerate([(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]):
            pts = [vs[i] for i in q]
            # choose axes by face normal roughly
            xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; zs = [p[2] for p in pts]
            dx, dy, dz = max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs)
            if dz <= dx and dz <= dy:
                uv = [((p[0] - xs[0]) / max(1e-6, dx), (p[1] - ys[0]) / max(1e-6, dy)) for p in pts]
            elif dy <= dx:
                uv = [((p[0] - xs[0]) / max(1e-6, dx), (p[2] - zs[0]) / max(1e-6, dz)) for p in pts]
            else:
                uv = [((p[1] - ys[0]) / max(1e-6, dy), (p[2] - zs[0]) / max(1e-6, dz)) for p in pts]
            self.uvs[(start + fi) * 4:(start + fi) * 4 + 4] = [(u0 + u * (u1 - u0), v0 + v * (v1 - v0)) for (u, v) in uv]

    def build(self, parent, materials):
        me = bpy.data.meshes.new(self.name)
        me.from_pydata(self.verts, [], self.faces)
        me.update()
        for mn in self.mats:
            mat = materials.get(mn) or bpy.data.materials.get(mn)
            assert mat is not None, 'mesh %s: material missing %s' % (self.name, mn)
            me.materials.append(mat)
        for p, mi in zip(me.polygons, self.fmat):
            p.material_index = mi
        if self.has_uv and self.uvs:
            uvl = me.uv_layers.new(name='UVMap')
            if len(self.uvs) == len(me.loops):
                for li, uv in enumerate(self.uvs):
                    uvl.data[li].uv = (uv[0], uv[1])
            else:
                print('  WARN %s: uv count %d != loops %d -> box-projected fallback' % (self.name, len(self.uvs), len(me.loops)))
        ob = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = parent
        ob.location = self.origin
        return ob


# ----------------------------------------------------------------------------
# Variant builders
# ----------------------------------------------------------------------------
def build_box():
    clean_scene()
    root = import_base()
    del_objects(['trailer_reefer_unit', 'trailer_reefer_tank'])
    print('  box: removed reefer_unit + reefer_tank')
    replace_tex('M_LiverySide', os.path.join(TEX, 'livery_box_side.jpg'))
    replace_tex('M_RearBrand', os.path.join(TEX, 'rear_brand_box.png'))
    out = os.path.join(OUT_DIR, 'trailer_box.glb')
    export_glb(out, root)
    return out


def build_reefer():
    clean_scene()
    root = import_base()
    replace_tex('M_LiverySide', os.path.join(TEX, 'livery_reefer_side.jpg'))
    replace_tex('M_RearBrand', os.path.join(TEX, 'rear_brand_reefer.png'))
    out = os.path.join(OUT_DIR, 'trailer_reefer.glb')
    export_glb(out, root)
    return out


def build_flatbed():
    clean_scene()
    root = import_base()
    del_objects([
        'trailer_body', 'trailer_livery_L', 'trailer_livery_R', 'trailer_reefer_unit', 'trailer_reefer_tank',
        'trailer_rear_brand', 'trailer_rear_door_L', 'trailer_rear_door_R', 'trailer_rear_frame',
    ])
    print('  flatbed: removed box shell / livery / doors / rear frame / reefer')

    # materials: reuse imported ones + new deck/decal/navy
    mats = {m.name: m for m in bpy.data.materials}
    mats['M_FlatbedNavy'] = make_mat('M_FlatbedNavy', (0.0055, 0.032, 0.082), metallic=0.35, roughness=0.32, coat=0.5)
    mats['M_DeckWood'] = make_tex_mat('M_DeckWood', os.path.join(TEX, 'wood_deck.jpg'),
                                      normal_path=os.path.join(TEX, 'wood_deck_normal.jpg'), roughness=0.82)
    mats['M_FlatbedSideDecal'] = make_tex_mat('M_FlatbedSideDecal', os.path.join(TEX, 'flatbed_side_decal.png'), roughness=0.55, alpha=True)
    mats['M_FlatbedHeadDecal'] = make_tex_mat('M_FlatbedHeadDecal', os.path.join(TEX, 'flatbed_headboard.png'), roughness=0.55, alpha=True)

    Y_FRONT, Y_REAR = -1.05, 12.10
    X_HALF = 1.22
    Z_TOP = 0.205          # deck top -> 1.565 m above ground
    Z_RAIL_TOP = 0.345

    # ---------------- 1) structural steel: side rails, rear beam, cross members, corner castings
    fr = MeshBuilder('trailer_flatbed_frame')
    for s in (1, -1):
        fr.add_box((s * 1.255, 0.5 * (Y_FRONT + Y_REAR), 0.20), (0.075, Y_REAR - Y_FRONT, 0.28), 'M_FlatbedNavy')
        fr.add_box((s * 1.255, 0.5 * (Y_FRONT + Y_REAR), 0.352), (0.105, Y_REAR - Y_FRONT + 0.04, 0.022), 'M_Aluminum')
        # corner castings + twist-lock nubs
        for cy in (Y_FRONT + 0.03, Y_REAR - 0.03):
            fr.add_box((s * 1.255, cy, 0.365), (0.14, 0.14, 0.075), 'M_DarkSteel')
            fr.add_box((s * 1.255, cy, 0.415), (0.055, 0.055, 0.035), 'M_Steel')
    fr.add_box((0, Y_REAR + 0.03, 0.20), (2.56, 0.10, 0.30), 'M_FlatbedNavy')
    fr.add_box((0, Y_FRONT - 0.00, 0.16), (2.56, 0.10, 0.22), 'M_DarkSteel')
    y = -0.62
    while y < Y_REAR - 0.2:
        fr.add_box((0, y, 0.135), (2.40, 0.07, 0.07), 'M_DarkSteel')
        y += 0.66
    # rear end reflective tape strip (red/white) on the rear beam, facing +Y
    fr.add_quad([(-1.24, Y_REAR + 0.085, 0.165), (1.24, Y_REAR + 0.085, 0.165),
                 (1.24, Y_REAR + 0.085, 0.255), (-1.24, Y_REAR + 0.085, 0.255)],
                'M_Reflective', uvs=[(0, 0), (3.2, 0), (3.2, 1), (0, 1)])
    # side reflective tape on both rails (outer faces), y 4.55..11.95, z 0.145..0.255
    for s in (1, -1):
        if s > 0:
            cs = [(1.294, 4.55, 0.145), (1.294, 11.95, 0.145), (1.294, 11.95, 0.255), (1.294, 4.55, 0.255)]
            uv = [(0, 0), (3.0, 0), (3.0, 1), (0, 1)]
        else:
            cs = [(-1.294, 11.95, 0.145), (-1.294, 4.55, 0.145), (-1.294, 4.55, 0.255), (-1.294, 11.95, 0.255)]
            uv = [(0, 0), (3.0, 0), (3.0, 1), (0, 1)]
        fr.add_quad(cs, 'M_Reflective', uvs=uv)
    # side marker lamps: amber front, red rear (both sides)
    for s in (1, -1):
        fr.add_box((s * 1.292, -0.70, 0.30), (0.026, 0.13, 0.045), 'M_AmberEmit')
        fr.add_box((s * 1.292, 11.60, 0.30), (0.026, 0.13, 0.045), 'M_RedEmit')
    fr.build(root, mats)

    # ---------------- 2) wood deck (transverse boards; UV tile 1 m = 8 boards)
    dk = MeshBuilder('trailer_flatbed_deck')
    x0, x1 = -X_HALF, X_HALF
    y0 = Y_FRONT + 0.015
    pitch, gap = 0.125, 0.008
    n = int(math.ceil((Y_REAR - 0.02 - y0) / pitch))
    for i in range(n):
        ya = y0 + i * pitch + gap * 0.5
        yb = y0 + (i + 1) * pitch - gap * 0.5
        if yb > Y_REAR - 0.01:
            yb = Y_REAR - 0.01
        # board top
        dk.add_quad([(x0, ya, Z_TOP), (x1, ya, Z_TOP), (x1, yb, Z_TOP), (x0, yb, Z_TOP)], 'M_DeckWood',
                    uvs=[((ya - y0), 0.0), ((ya - y0), 1.0), ((yb - y0), 1.0), ((yb - y0), 0.0)])
        # groove between this board and next (9 mm lower)
        if i < n - 1:
            yn0 = yb
            yn1 = y0 + (i + 1) * pitch + gap * 0.5
            dk.add_quad([(x0, yn0, Z_TOP - 0.009), (x1, yn0, Z_TOP - 0.009), (x1, yn1, Z_TOP - 0.009), (x0, yn1, Z_TOP - 0.009)],
                        'M_DeckWood', uvs=[((yn0 - y0), 0.0), ((yn0 - y0), 1.0), ((yn1 - y0), 1.0), ((yn1 - y0), 0.0)])
    dk.build(root, mats)

    # ---------------- 3) headboard (front bulkhead) + sign board + marker lamps
    hb = MeshBuilder('trailer_flatbed_headboard')
    HY = -1.04
    for s in (1, -1):
        hb.add_box((s * 1.185, HY, 1.01), (0.09, 0.095, 1.58), 'M_FlatbedNavy')      # posts z 0.22..1.80
    hb.add_box((0, HY, 1.765), (2.46, 0.10, 0.095), 'M_FlatbedNavy')                # top rail
    hb.add_box((0, HY, 1.58), (2.37, 0.075, 0.055), 'M_Steel')                       # upper crossbar
    hb.add_box((0, HY, 0.30), (2.37, 0.085, 0.085), 'M_DarkSteel')                  # bottom rail
    for i in range(11):
        x = -1.0 + i * 0.2
        hb.add_box((x, HY, 1.02), (0.045, 0.045, 1.44), 'M_Steel')                   # bars z 0.30..1.74
    # sign plate on the rear face (towards +Y) + decal plane
    hb.add_box((0, -0.985, 0.98), (2.20, 0.040, 0.42), 'M_FlatbedNavy')
    # amber marker lamps at the top corners of the headboard
    for s in (1, -1):
        hb.add_box((s * 0.92, -0.975, 1.68), (0.14, 0.035, 0.045), 'M_AmberEmit')
    hb.build(root, mats)

    hd = MeshBuilder('trailer_flatbed_head_decal')
    # rear-facing plane: U=0 at +X (viewer's left when looking from behind)
    xc, z0, z1, w, yq = 0.0, 0.815, 1.145, 2.10, -0.958
    hd.add_quad([(xc + w / 2, yq, z0), (xc - w / 2, yq, z0), (xc - w / 2, yq, z1), (xc + w / 2, yq, z1)],
                'M_FlatbedHeadDecal', uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    hd.build(root, mats)

    # ---------------- 4) side stake racks (栏栅) + pockets + rope hooks
    st = MeshBuilder('trailer_flatbed_stakes')
    stake_y = [-0.35, 1.10, 2.55, 4.00, 5.45, 6.90, 8.35, 9.80, 11.25]
    for s in (1, -1):
        for sy in stake_y:
            st.add_box((s * 1.300, sy, 0.69), (0.055, 0.055, 0.70), 'M_FlatbedNavy')      # post z 0.34..1.04
            st.add_box((s * 1.300, sy, 0.365), (0.105, 0.105, 0.13), 'M_DarkSteel')       # pocket
            st.add_box((s * 1.300, sy, 0.435), (0.075, 0.075, 0.03), 'M_Steel')
        # two horizontal rails per side
        for zz in (0.66, 0.985):
            st.add_box((s * 1.322, 5.45, zz), (0.038, 11.86, 0.055), 'M_Steel')
        # rope hooks along the side rail (below deck top, outside)
        for hy in (0.35, 1.90, 3.45, 5.00, 6.55, 8.10, 9.65, 11.20):
            st.add_box((s * 1.300, hy, 0.275), (0.035, 0.085, 0.055), 'M_Steel')
    st.build(root, mats)

    # ---------------- 5) side text decals on rails (both sides) + small rear plate frame
    dc = MeshBuilder('trailer_flatbed_side_decals')
    z0, z1 = 0.112, 0.328
    for s in (1, -1):
        ya, yb = 0.55, 2.85
        if s > 0:   # left side: U=0 at front(y0), U=1 at rear(y1)
            cs = [(1.2955, ya, z0), (1.2955, yb, z0), (1.2955, yb, z1), (1.2955, ya, z1)]
        else:       # right side: U=0 at rear, U=1 at front
            cs = [(-1.2955, yb, z0), (-1.2955, ya, z0), (-1.2955, ya, z1), (-1.2955, yb, z1)]
        dc.add_quad(cs, 'M_FlatbedSideDecal', uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    dc.build(root, mats)

    # stats
    tris = 0
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name not in ('trailer_body',):
            o.data.calc_loop_triangles()
            tris += len(o.data.loop_triangles)
    print('  flatbed scene tris =', tris)
    out = os.path.join(OUT_DIR, 'trailer_flatbed.glb')
    export_glb(out, root)
    return out


BUILDERS = {'box': build_box, 'reefer': build_reefer, 'flatbed': build_flatbed}


def main():
    t0 = time.time()
    outs = []
    for k in ONLY:
        print('=== build %s ===' % k)
        outs.append(BUILDERS[k]())
    print('done in %.1fs ->' % (time.time() - t0), outs)


if __name__ == '__main__':
    main()
