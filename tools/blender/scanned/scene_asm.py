# Shared helpers for the coastal fishing-village + mountain tea-shed scan assemblies (task-28, scene-scans).
# Own module: does NOT touch scan-facades' build_scanned.py / S1-S3 outputs.
# Conventions (mirror of the existing street houses): metric 1 unit = 1 m, front = Blender -Y (= glTF +Z = UE local +Y),
# bottom z = 0, X/Y centred on the roof/footprint bbox.
import bpy, bmesh, os, math, json, mathutils

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
FAB = os.path.join(ROOT, 'artifacts', 'fab')
SCENE = os.path.join(ROOT, 'artifacts', 'scene_scans')
RAW = os.path.join(SCENE, 'raw')
os.makedirs(RAW, exist_ok=True)

# ---- source files (batch 2) -------------------------------------------------
WALL = 'modular_building_wall_kit_vjtadajdw_high.glb'      # plaster + old windows (5 mesh)
BASE = 'modular_building_base_kit_wdetbjudw_high.glb'      # brick + stone plinth panels / pillar (4 mesh)
PDOOR = 'painted_wooden_door_vmqifgedw_high.glb'           # pale-green double glass door + frame (3 mesh)
FWIN = 'framed_wooden_window_vmgjfabdw_high.glb'           # thick rough frame old window
WOOD = 'modular_wooden_wall_kit_wcusdaudw_high.glb'        # carved dark wood wall kit (5 mesh)
RTOP = 'modular_shrine_roof_top_wkkmfaodw_high.glb'
RBOT = 'modular_shrine_roof_bottom_wkkmej0dw_high.glb'

# ---- measured source geometry (Blender metres, from probe_coast.py / probe_roof) ----
# plaster wall kit panels: 003 flat / 004 deep-framed, 3.5 x 3.0, local x 0..3.5, front y -0.0855 (004) / -0.0047 (003)
PW, PH, PDEEP, PFLAT = 3.5, 3.0, 0.0855, 0.0047
# painted door: frame 000 z 0..2.2319, leaves 001/002 centred on z=0 (z -1.088..1.088) -> lifted +1.0883 when assembled
# framed window: 1.61 x 2.54 x 0.326, local z -0.1839..2.3516, y -0.274..0.052 (front = -Y)
# base kit: 4 panels 4.0 x 4.0, y -0.153..0.2 (front = -Y), stone plinth at the bottom; 001 = 0.5 m brick pillar
# roof (complete hip roof = bottom_003 + top_001, same source placement):
ROOF_CX, ROOF_CY, ROOF_ZMIN = 1.02965, 0.9629, -0.3528
ROOF_W, ROOF_D, ROOF_H = 2.206, 2.2058, 1.1943
# carved wooden wall kit: 001 panel 2.25w x 2.2515h (x 0..2.25, y -0.204..0.1235);
# 000 pilaster 0.5w; 002 jamb/corner 0.6235w x 0.624d; 003 column 0.4526 sq; 004 half pilaster 0.25w


def M_at(x, y, z, sx=1.0, sy=1.0, sz=1.0, rotz=0.0, rotx=0.0):
    R = mathutils.Matrix.Rotation(math.radians(rotz), 4, 'Z')
    if rotx:
        R = R @ mathutils.Matrix.Rotation(math.radians(rotx), 4, 'X')
    return mathutils.Matrix.Translation((x, y, z)) @ R @ mathutils.Matrix.Diagonal((sx, sy, sz, 1.0))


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
        c.matrix_world = M @ src.matrix_world
        self.parts.append(c)
        return c


def load_sources(files):
    """Import the given Fab GLBs into a fresh empty scene; return dict name->list of mesh objects + material rename map."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for f in files:
        bpy.ops.import_scene.gltf(filepath=os.path.join(FAB, f))
    by = {}
    for o in bpy.context.scene.objects:
        if o.type == 'MESH':
            by.setdefault(o.name, []).append(o)
    return by


def rename_materials(mapping):
    for m in bpy.data.materials:
        for k, v in mapping.items():
            if k in m.name:
                m.name = v
                break
    for m in bpy.data.materials:
        if m.name.startswith('Mat_Scan'):
            m.use_backface_culling = False


def _nearest_uv_fix(me, planes):
    """Give cap faces (created by bmesh fill on the cut planes) a sensible UV: copy the nearest surviving loop's UV."""
    if not me.uv_layers:
        return
    uv = me.uv_layers.active.data
    caps = set()
    for p in me.polygons:
        vs = [me.vertices[i].co for i in p.vertices]
        for (axis, val, n) in planes:
            if all(abs(v[axis] - val) < 2e-3 for v in vs) and abs(p.normal[axis]) > 0.85:
                # only large-ish planar faces lying exactly on a cut plane
                caps.add(p.index)
                break
    if not caps:
        return
    src = []
    for p in me.polygons:
        if p.index in caps:
            continue
        for li in p.loop_indices:
            vi = me.loops[li].vertex_index
            src.append((me.vertices[vi].co.copy(), uv[li].uv.copy()))
    if not src:
        return
    for pi in caps:
        p = me.polygons[pi]
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            best = None; bd = 1e9
            for (sc, suv) in src:
                d = (sc - co).length_squared
                if d < bd:
                    bd = d; best = suv
            uv[li].uv = best


def cut_shell(src, name='shell', x0=None, x1=None, y_back=None, zmax=None, zmin=None):
    """Cut a metric piece out of a source mesh (source placed at its own metric coords): keep x in [x0,x1],
    y <= y_back, z <= zmax (and z >= zmin), cap the cut faces. Returns an object with world-identity transform."""
    c = src.copy()
    c.data = src.data.copy()
    c.parent = None
    c.matrix_parent_inverse.identity()
    c.name = name
    bpy.context.scene.collection.objects.link(c)
    c.matrix_world = src.matrix_world
    bpy.ops.object.select_all(action='DESELECT')
    c.select_set(True)
    bpy.context.view_layer.objects.active = c
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bm = bmesh.new(); bm.from_mesh(c.data)
    planes = []
    def cut(co, no, axis, val):
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-4, plane_co=co, plane_no=no, clear_outer=True, clear_inner=False)
        planes.append((axis, val, 1))
    if x0 is not None:
        cut((x0, 0, 0), (-1, 0, 0), 0, x0)
    if x1 is not None:
        cut((x1, 0, 0), (1, 0, 0), 0, x1)
    if y_back is not None:
        cut((0, y_back, 0), (0, 1, 0), 1, y_back)
    if zmax is not None:
        cut((0, 0, zmax), (0, 0, 1), 2, zmax)
    if zmin is not None:
        cut((0, 0, zmin), (0, 0, -1), 2, zmin)
    # cap ONLY the loops that sit on a cut plane (an n-gon per cross-section). Filling every boundary loop would
    # bridge unrelated open edges of the scan sheet and add big stray faces (they rendered as diagonal smears).
    for (axis, val, _n) in planes:
        sel = [e for e in bm.edges if e.is_boundary and all(abs(v.co[axis] - val) < 2e-3 for v in e.verts)]
        if len(sel) >= 3:
            try:
                bmesh.ops.holes_fill(bm, edges=sel, sides=0)
            except Exception as ex:
                print('holes_fill failed', name, axis, val, ex)
    bm.to_mesh(c.data); bm.free()
    _nearest_uv_fix(c.data, planes)
    c.data.update()
    # bmesh cuts + fills invalidate the imported custom split normals (they render as big dark diagonal smears
    # on the stone) -> drop them and let Blender auto-smooth the cut piece from its face normals.
    try:
        bpy.ops.object.select_all(action='DESELECT')
        c.select_set(True)
        bpy.context.view_layer.objects.active = c
        bpy.ops.mesh.customdata_custom_splitnormals_clear()
    except Exception as ex:
        print('clear custom normals failed', name, ex)
    c.data.update()
    return c


def add_hip_roof(A, src, cx, cy, foot_w, foot_d, eave_z, sz, name='roof'):
    """Add the complete shrine hip roof (bottom_003 + top_001 as one group), scaled to foot_w x foot_d,
    eave underside at eave_z. Returns ridge top z."""
    sx = foot_w / ROOF_W
    sy = foot_d / ROOF_D
    M = (mathutils.Matrix.Translation((cx - ROOF_CX * sx, cy - ROOF_CY * sy, eave_z - ROOF_ZMIN * sz)) @
         mathutils.Matrix.Diagonal((sx, sy, sz, 1.0)))
    A.copy(src['roof_bot'], M, name + '_bot')
    A.copy(src['roof_top'], M, name + '_top')
    return eave_z + ROOF_H * sz


def finish(A, name, report, note=''):
    """Join all parts, apply transforms, recentre X/Y and rest on z=0, export full-res raw GLB + report record."""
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

    vs = [v.co.copy() for v in obj.data.vertices]
    mn = mathutils.Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
    mx = mathutils.Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
    dx = -0.5 * (mn.x + mx.x); dy = -0.5 * (mn.y + mx.y); dz = -mn.z
    for v in obj.data.vertices:
        v.co.x += dx; v.co.y += dy; v.co.z += dz
    obj.data.update()
    bpy.context.view_layer.update()

    out = os.path.join(RAW, name + '.glb')
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True, export_apply=True,
                              export_yup=True, export_texcoords=True, export_normals=True, export_tangents=False,
                              export_materials='EXPORT', export_image_format='AUTO', export_animations=False,
                              export_cameras=False, export_lights=False, export_extras=False)
    tri = sum(len(p.vertices) - 2 for p in obj.data.polygons)
    rec = dict(name=name, bbox=[round(mx.x - mn.x, 3), round(mx.y - mn.y, 3), round(mx.z - mn.z, 3)],
               min=[round(mn.x + dx, 3), round(mn.y + dy, 3), 0.0],
               max=[round(mx.x + dx, 3), round(mx.y + dy, 3), round(mx.z - mn.z, 3)],
               verts=len(obj.data.vertices), tris=tri, polys=len(obj.data.polygons),
               materials=[m.name for m in obj.data.materials], raw_bytes=os.path.getsize(out), note=note)
    report[name] = rec
    print('BUILT', json.dumps(rec, ensure_ascii=False))
    return rec


def save_report(report, tag):
    rp = os.path.join(SCENE, 'build_report.json')
    old = {}
    if os.path.exists(rp):
        try:
            old = json.load(open(rp, encoding='utf-8'))
        except Exception:
            old = {}
    old.update(report)
    json.dump(old, open(rp, 'w', encoding='utf-8'), indent=1)


def find_kit(by, key, suffix):
    """Find an object whose name contains key and ends with suffix (e.g. '003_MatID_1_0' -> ...)."""
    for n, objs in by.items():
        if key in n and n.endswith(suffix):
            return objs[0]
    raise KeyError('missing %s .. %s' % (key, suffix))
