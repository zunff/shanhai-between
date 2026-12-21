# Build the scanned street houses for 山海城 from Quixel Megascans Fab GLBs.
#
# Inputs  : artifacts/fab/*.glb  (raw High GLBs, 4096 textures, Blender import = metres)
# Outputs : artifacts/scanned/raw/<Name>.glb  (full-res textures; then downsample_glb.py -> public/models/scanned)
#           artifacts/scanned/build_report.json
#
# Convention: front = Blender -Y  (= glTF +Z = UE local +Y, same as the mint.gg bld / vehicles / people assets).
#             X = street width, Y = depth, Z = up.  Mesh is centred on the WALL footprint in X/Y, bottom at z=0.
#
# Run: blender -b --factory-startup -P tools/blender/scanned/build_scanned.py -- [S1] [S2] [S3]
import bpy, sys, os, math, json, mathutils

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
FAB = os.path.join(ROOT, 'artifacts', 'fab')
RAW = os.path.join(ROOT, 'artifacts', 'scanned', 'raw')
os.makedirs(RAW, exist_ok=True)

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ONLY = set(argv)

WALL_GLB = 'modular_building_wall_kit_vjtadajdw_high.glb'
DOOR_GLB = 'old_wooden_door_wbdjciudw_high.glb'
WIN_GLB = 'old_wooden_window_vmfwcabdw_high.glb'
TOP_GLB = 'modular_shrine_roof_top_wkkmfaodw_high.glb'
BOT_GLB = 'modular_shrine_roof_bottom_wkkmej0dw_high.glb'

# source roof geometry (top_001 + bottom_003, union bbox measured in probe_scans.py)
ROOF_CX, ROOF_CY = 1.11525, 0.8991
ROOF_EXT_X, ROOF_EXT_Y, ROOF_EXT_Z = 2.3769, 2.3336, 1.1943   # after union; z min = -0.3528
ROOF_ZMIN = -0.3528
ROOF_ZTOP = 0.8415
# source wall panel: 3.5 x 3.0, body local y 0..0.4; panel 004 has frame protruding to y=-0.0855, panel 003 to -0.0047
PANEL_W, PANEL_H = 3.5, 3.0
DEEP_FRONT = 0.0855
FLAT_FRONT = 0.0047
# source old window / door bounds
WIN_W, WIN_H = 1.2749, 2.0317
DOOR_W, DOOR_H = 1.4061, 2.3312

MODELS = {
    'S1_OldPlasterHouse': dict(W=5.8, D=5.6, floors=2, storey=3.0, roof_rise=1.35,
                               ground=('window', 'door'), upper=('window', 'window'), roof_over=dict(side=0.5, front=0.7)),
    'S2_OldShopfront': dict(W=6.8, D=5.8, floors=2, storey=3.0, roof_rise=1.35, bays=3,
                            ground=('window', 'door', 'window'), upper=('window', 'window', 'window'), roof_over=dict(side=0.5, front=0.7)),
    'S3_NarrowTownhouse': dict(W=5.0, D=5.6, floors=3, storey=2.82, roof_rise=1.25,
                               ground=('window', 'door'), upper=('window', 'window'), roof_over=dict(side=0.5, front=0.7)),
}

report = {}


def load_all():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for f in (WALL_GLB, DOOR_GLB, WIN_GLB, TOP_GLB, BOT_GLB):
        bpy.ops.import_scene.gltf(filepath=os.path.join(FAB, f))
    src = {}
    for o in bpy.context.scene.objects:
        if o.type != 'MESH':
            continue
        n = o.name
        if 'vjtadajdw' in n:
            for s in ('000', '001', '002', '003', '004'):
                if ('TIER1_' + s + '_') in n:
                    src['pillar' + s] = o
        elif 'wbdjciudw' in n:
            src['door'] = o
        elif 'vmfwcabdw' in n:
            src['window'] = o
        elif 'wkkmfaodw' in n and 'TIER1_002_' in n:
            src['roof_top'] = o
        elif 'wkkmej0dw' in n and 'TIER1_000_' in n:
            src['roof_slope'] = o
    need = ['pillar000', 'pillar002', 'pillar003', 'pillar004', 'door', 'window', 'roof_slope']
    for k in need:
        assert k in src, 'missing source piece ' + k
    # clear material names
    for m in bpy.data.materials:
        n = m.name
        if 'Wall_Kit' in n: m.name = 'Mat_ScanWall'
        elif 'Wooden_Door' in n: m.name = 'Mat_ScanDoor'
        elif 'Wooden_Window' in n: m.name = 'Mat_ScanWindow'
        elif 'Roof_Top' in n: m.name = 'Mat_ScanRoofTop'
        elif 'Roof_Bottom' in n: m.name = 'Mat_ScanRoofBottom'
    for m in bpy.data.materials:
        if m.name.startswith('Mat_Scan'):
            m.use_backface_culling = False
    # stash the source objects in a hidden collection so the exporter only sees our copies
    src_col = bpy.data.collections.new('src'); bpy.context.scene.collection.children.link(src_col)
    all_src = []
    for v in src.values():
        all_src.extend(v if isinstance(v, list) else [v])
    for o in all_src:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        src_col.objects.link(o)
    src_col.hide_render = True
    src_col.hide_viewport = True
    return src


class Asm:
    def __init__(self):
        self.parts = []

    def copy(self, src, M, name):
        c = src.copy()
        c.data = src.data.copy()
        c.parent = None
        c.matrix_parent_inverse.identity()
        c.name = name
        bpy.context.scene.collection.objects.link(c)
        c.matrix_world = M @ src.matrix_world   # source mesh data is in cm-like local units (world scale 0.01)
        self.parts.append(c)
        return c


def M_at(x, y, z, sx=1.0, sy=1.0, sz=1.0, rotz=0.0):
    return (mathutils.Matrix.Translation((x, y, z)) @
            mathutils.Matrix.Rotation(math.radians(rotz), 4, 'Z') @
            mathutils.Matrix.Diagonal((sx, sy, sz, 1.0)))


def build(name, spec):
    src = load_all()
    A = Asm()
    W, D = spec['W'], spec['D']
    storey = spec['storey']
    zsc = storey / PANEL_H
    H_wall = storey * spec['floors']
    FRONT = -D / 2.0

    # ---------------- walls
    # front: deep-framed panels per floor (2 bays, or 3 bays for the wide shopfront), each W/bays wide
    half = W / 2.0
    nfront = spec.get('bays', 2)
    pw = W / float(nfront)
    xs = pw / PANEL_W
    for fl in range(spec['floors']):
        zb = fl * storey
        for k in range(nfront):
            M = M_at(-half + k * pw, FRONT + DEEP_FRONT, zb, xs, 1.0, zsc)
            A.copy(src['pillar004'], M, 'front_%d_%d' % (fl, k))
    # sides: one flat panel per floor (stretched to the wall depth); back: one flat panel per floor
    xs_side = D / PANEL_W
    xs_back = W / PANEL_W
    for fl in range(spec['floors']):
        zb = fl * storey
        # right side (+X): rot +90, local x -> world +Y, front -> +X
        M = M_at(W / 2.0 - FLAT_FRONT, -D / 2.0, zb, xs_side, 1.0, zsc, 90)
        A.copy(src['pillar003'], M, 'sideR_%d' % fl)
        # left side (-X): rot -90
        M = M_at(-W / 2.0 + FLAT_FRONT, D / 2.0, zb, xs_side, 1.0, zsc, -90)
        A.copy(src['pillar003'], M, 'sideL_%d' % fl)
        # back (+Y): rot 180
        M = M_at(W / 2.0, D / 2.0 - FLAT_FRONT, zb, xs_back, 1.0, zsc, 180)
        A.copy(src['pillar003'], M, 'back_%d' % fl)

    # ---------------- pillars: 4 corners + front centre, full wall height
    pz = H_wall / 3.0
    for sx_, label in ((-1, 'L'), (1, 'R')):
        cx = sx_ * (W / 2.0 - 0.2)
        # front corner pillar (proud 4 cm of the facade plane)
        A.copy(src['pillar000'], M_at(cx - 0.25, FRONT - 0.04, 0.0, 1.0, 1.0, pz), 'pF' + label)
        # back corner pillar
        A.copy(src['pillar000'], M_at(cx - 0.25, D / 2.0 + 0.04 - 0.5, 0.0, 1.0, 1.0, pz), 'pB' + label)
    # centre pilaster(s): cover the seams between the front panels (2 bays -> 1 centre pilaster; 3 bays -> 2 pilasters)
    if spec.get('center_pillar', True):
        for px in ((-pw * 0.5, pw * 0.5) if nfront == 3 else (0.0,)):
            A.copy(src['pillar000'], M_at(px - 0.25, FRONT - 0.04, 0.0, 1.0, 1.0, pz), 'pC%+.2f' % px)

    # ---------------- doors / old wooden windows on the front
    def add_window(cx, zb):
        M = M_at(cx, FRONT - 0.06 + 0.0522, zb, 1.0, 1.0, 1.0)
        A.copy(src['window'], M, 'win_%+.2f_%.2f' % (cx, zb))

    def add_door(cx):
        M = M_at(cx, FRONT - 0.10 + 0.0461, 0.0, 1.0, 1.0, 1.0)
        A.copy(src['door'], M, 'door_%+.2f' % cx)

    def slots(n, span):
        if n == 1:
            return [0.0]
        if n == 2:
            return [-span / 4.0, span / 4.0]
        return [-span / 3.0, 0.0, span / 3.0]

    g = spec['ground']
    for i, kind in enumerate(g):
        cx = slots(len(g), W)[i]
        if kind == 'door':
            add_door(cx)
        else:
            add_window(cx, 0.53)
    u = spec['upper']
    for fl in range(1, spec['floors']):
        zb = fl * storey + 0.53
        for i, kind in enumerate(u):
            cx = slots(len(u), W)[i]
            add_window(cx, zb)

    # ---------------- roof: tiled gable roof from the shrine lower-slope sheets (bottom_000, with eave brackets)
    # source bottom_000: clean single slope, x -0.02..2.02, y -0.02..2.02 (eave -> ridge), z -0.3528..0.8131.
    # 3 sheets across the street for the front slope + 3 mirrored for the back slope; the top edges meet at y=0 (ridge).
    RW = W + spec['roof_over']['side']
    RD = D + spec['roof_over']['front']
    rise = spec['roof_rise']
    sx_sheet = RW / 3.0 / 2.039
    over = (RD - D) * 0.5
    sy_sheet = (D / 2.0 + over) / 2.039
    sz_sheet = rise / 0.78
    eaveZ = H_wall - 0.12
    for k in range(3):
        # front slope (facing -Y): eave at y = FRONT - over, ridge at y = 0 (slight 4 cm overlap over the ridge)
        M = (mathutils.Matrix.Translation((-RW / 2.0 + k * RW / 3.0 + 0.02 * sx_sheet, FRONT - over - 0.04, eaveZ)) @
             mathutils.Matrix.Diagonal((sx_sheet, sy_sheet, sz_sheet, 1.0)))
        A.copy(src['roof_slope'], M, 'roofF_%d' % k)
        # back slope: rotated 180 deg, ridge at y = 0.04, eave at y = D/2 + over
        M = (mathutils.Matrix.Translation((RW / 2.0 - k * RW / 3.0 + 0.02 * sx_sheet, D / 2.0 + over + 0.04, eaveZ)) @
             mathutils.Matrix.Rotation(math.radians(180), 4, 'Z') @
             mathutils.Matrix.Diagonal((sx_sheet, sy_sheet, sz_sheet, 1.0)))
        A.copy(src['roof_slope'], M, 'roofB_%d' % k)
    H_top = eaveZ + 0.78 * sz_sheet

    # ---------------- gable-end infill triangles (plaster, sampled from the scanned wall panel's back-face UVs)
    # They close the triangular opening under the pitched roof at both ends, from just under the eave to the ridge.
    src_wall = src['pillar004']
    uvs = []
    mw = src_wall.matrix_world
    for p in src_wall.data.polygons:
        ws = [mw @ src_wall.data.vertices[i].co for i in p.vertices]
        if all(abs(w.y - 0.4) < 0.02 for w in ws) and (max(w.x for w in ws) - min(w.x for w in ws)) > 1.0:
            for li in p.loop_indices:
                uvs.append(tuple(src_wall.data.uv_layers.active.data[li].uv))
    if not uvs:
        uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
    u0, u1 = min(u for u, v in uvs), max(u for u, v in uvs)
    v0, v1 = min(v for u, v in uvs), max(v for u, v in uvs)
    gz0 = eaveZ - 0.02
    gz1 = H_top + 0.03
    gy = D / 2.0 + (RD - D) * 0.5
    for sgn in (1.0, -1.0):
        gx = sgn * (W / 2.0 - 0.05)
        if sgn > 0:
            tri = [(gx, -gy, gz0), (gx, gy, gz0), (gx, 0.0, gz1)]
        else:
            tri = [(gx, gy, gz0), (gx, -gy, gz0), (gx, 0.0, gz1)]
        me = bpy.data.meshes.new('gable_%s' % ('R' if sgn > 0 else 'L'))
        me.from_pydata(tri, [], [(0, 1, 2)])
        me.update()
        uvl = me.uv_layers.new(name='UVMap')
        for li, (vx, vy, vz) in enumerate(tri):
            uu = u0 + (vy + gy) / (2.0 * gy) * (u1 - u0)
            vv = v0 + (vz - gz0) / (gz1 - gz0) * (v1 - v0)
            uvl.data[li].uv = (uu, vv)
        go = bpy.data.objects.new('gable_%s' % ('R' if sgn > 0 else 'L'), me)
        bpy.context.scene.collection.objects.link(go)
        go.data.materials.append(bpy.data.materials['Mat_ScanWall'])
        A.parts.append(go)
    bpy.context.view_layer.update()

    # ---------------- dark glass backing for S2: its centre door + centre upper window sit over the solid wall
    # (the old wooden window/door frames are open frames, no glass), so a dark glass quad sampled from the scanned
    # wall panel's own window-glass UV region sits 2 cm behind them.
    if spec.get('backing', False):
        sw = src['pillar004']; mw2 = sw.matrix_world
        guv = []
        for p in sw.data.polygons:
            ws = [mw2 @ sw.data.vertices[i].co for i in p.vertices]
            if all(w.y > 0.13 for w in ws) and all(1.05 < w.x < 2.45 for w in ws) and all(0.6 < w.z < 2.2 for w in ws):
                for li in p.loop_indices:
                    guv.append(tuple(sw.data.uv_layers.active.data[li].uv))
        if guv:
            print('BACKING glass uv', len(guv), round(min(u for u, v in guv), 3), round(max(u for u, v in guv), 3), round(min(v for u, v in guv), 3), round(max(v for u, v in guv), 3))
            gu0, gu1 = min(u for u, v in guv), max(u for u, v in guv)
            gv0, gv1 = min(v for u, v in guv), max(v for u, v in guv)
            cu, cv = 0.5 * (gu0 + gu1), 0.5 * (gv0 + gv1)
            du, dv = 0.10 * (gu1 - gu0), 0.10 * (gv1 - gv0)
            for qn, x0, x1, z0, z1 in (('door', -0.70, 0.70, 0.02, 2.31), ('win', -0.62, 0.62, 3.55, 5.54)):
                yb = FRONT - 0.022
                qv = [(x0, yb, z0), (x1, yb, z0), (x1, yb, z1), (x0, yb, z1)]
                me = bpy.data.meshes.new('back_' + qn)
                me.from_pydata(qv, [], [(0, 1, 2, 3)])
                me.update()
                uvl = me.uv_layers.new(name='UVMap')
                for li, (vx, vy, vz) in enumerate(qv):
                    uvl.data[li].uv = (cu + (vx / 0.70) * du, cv + ((vz - z0) / (z1 - z0) - 0.5) * 2.0 * dv)
                bo = bpy.data.objects.new('back_' + qn, me)
                bpy.context.scene.collection.objects.link(bo)
                bo.data.materials.append(bpy.data.materials['Mat_ScanWall'])
                A.parts.append(bo)

    # ---------------- join everything into one mesh
    bpy.ops.object.select_all(action='DESELECT')
    for o in A.parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = A.parts[0]
    bpy.ops.object.join()
    obj = bpy.context.view_layer.objects.active
    obj.name = name
    obj.data.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.context.view_layer.update()

    # ---------------- recentre X/Y on the wall footprint, bottom z=0
    vs = [v.co.copy() for v in obj.data.vertices]
    mn = mathutils.Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
    mx = mathutils.Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
    dx = -0.5 * (mn.x + mx.x)
    dy = -0.5 * (mn.y + mx.y)
    dz = -mn.z
    for v in obj.data.vertices:
        v.co.x += dx; v.co.y += dy; v.co.z += dz
    obj.data.update()
    bpy.context.view_layer.update()

    # ---------------- export (full-res textures; downsample_glb.py shrinks to 1024)
    out = os.path.join(RAW, name + '.glb')
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True, export_apply=True,
                              export_yup=True, export_texcoords=True, export_normals=True, export_tangents=False,
                              export_materials='EXPORT', export_image_format='AUTO', export_animations=False,
                              export_cameras=False, export_lights=False, export_extras=False)
    tri = sum(len(p.vertices) - 2 for p in obj.data.polygons)
    rec = dict(name=name, W=W, D=D, H_wall=H_wall, H_total=round(H_top + dz, 3), roof_rise=rise,
               bbox=[round(mx.x - mn.x, 3), round(mx.y - mn.y, 3), round(mx.z - mn.z, 3)],
               verts=len(obj.data.vertices), tris=tri, polys=len(obj.data.polygons),
               materials=[m.name for m in obj.data.materials], raw_bytes=os.path.getsize(out))
    report[name] = rec
    print('BUILT', json.dumps(rec))


for name, spec in MODELS.items():
    if ONLY and name not in ONLY:
        continue
    build(name, spec)

rp = os.path.join(ROOT, 'artifacts', 'scanned', 'build_report.json')
old = {}
if os.path.exists(rp):
    try: old = json.load(open(rp, encoding='utf-8'))
    except Exception: old = {}
old.update(report)
json.dump(old, open(rp, 'w', encoding='utf-8'), indent=1)
print('REPORT', rp)
