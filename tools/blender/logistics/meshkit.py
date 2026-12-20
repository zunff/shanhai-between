# -*- coding: utf-8 -*-
"""
meshkit.py — tiny pure-Python geometry accumulator + material/realize helpers shared by
the bridges and logistics Blender build scripts.

Design notes
  * Geometry is authored directly in BLENDER coordinates (X right, Y back, Z up; the
    glTF exporter converts to Y-up, so glTF +Z front == Blender -Y).
  * One Geo == one material-batched mesh. Faces store world-space vertices, material
    slot, smooth flag and (optional) explicit UVs. If UVs are omitted a metric box
    projection (UV_SCALES[mat] metres per tile) is applied at add time, so tiling
    stays world-consistent no matter how a kit part is placed.
  * Sign / plaque faces use `text_quad(...)` with explicit 0..1 UVs so that text reads
    left-to-right for a viewer looking at the face (never mirrored).
"""
import math
import os

import bpy
from mathutils import Euler, Matrix, Vector

UV_SCALES = {}          # material name -> metres per texture tile (box projection)
DEFAULT_UV_SCALE = 1.0

# ---------------------------------------------------------------------------- small math helpers
def V(*a):
    if len(a) == 1:
        return Vector(a[0])
    return Vector(a)


def mat4(loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
    return (Matrix.Translation(Vector(loc)) @
            Euler(rot, "XYZ").to_matrix().to_4x4() @
            Matrix.Diagonal((scale[0], scale[1], scale[2], 1.0)))


def basis(origin, xdir, ydir, zdir, scale=(1, 1, 1)):
    """4x4 from explicit orthonormal-ish column vectors (normalised here)."""
    x = Vector(xdir).normalized(); y = Vector(ydir).normalized(); z = Vector(zdir).normalized()
    m = Matrix(((x.x * scale[0], y.x * scale[1], z.x * scale[2], origin[0]),
                (x.y * scale[0], y.y * scale[1], z.y * scale[2], origin[1]),
                (x.z * scale[0], y.z * scale[1], z.z * scale[2], origin[2]),
                (0, 0, 0, 1)))
    return m


def rot_y(angle):
    return Matrix.Rotation(angle, 4, "Y")


def rot_z(angle):
    return Matrix.Rotation(angle, 4, "Z")


def rot_x(angle):
    return Matrix.Rotation(angle, 4, "X")


# ---------------------------------------------------------------------------- Geo
class Geo:
    def __init__(self, name):
        self.name = name
        self.verts = []
        self.faces = []
        self.fuvs = []
        self.fmat = []
        self.fsmooth = []
        self.mats = []
        self._mi = {}
        self.stack = [Matrix.Identity(4)]

    # ---- material slots
    def mat(self, name):
        if name not in self._mi:
            self._mi[name] = len(self.mats)
            self.mats.append(name)
        return self._mi[name]

    # ---- transform stack
    @property
    def M(self):
        return self.stack[-1]

    def push(self, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
        self.stack.append(self.M @ mat4(loc, rot, scale))
        return self

    def pushm(self, m):
        self.stack.append(self.M @ m)
        return self

    def pop(self):
        self.stack.pop()
        return self

    def _w(self, p):
        v = self.M @ Vector(p)
        return (v.x, v.y, v.z)

    # ---- core
    def add_poly(self, pts, mat, uvs=None, smooth=False, double=False):
        """pts: world/local-space corners in CCW order (normal = right-hand rule)."""
        wp = [self._w(p) for p in pts]
        clean = wp
        if len(clean) < 3:
            return
        mi = self.mat(mat)
        base = len(self.verts)
        self.verts.extend(clean)
        self.faces.append(tuple(range(base, base + len(clean))))
        self.fmat.append(mi)
        self.fsmooth.append(bool(smooth))
        if uvs is not None:
            self.fuvs.append([(float(u), float(v)) for u, v in uvs])
        else:
            # world-space box projection
            p0, p1, p2 = Vector(clean[0]), Vector(clean[1]), Vector(clean[2])
            n = (p1 - p0).cross(p2 - p0)
            if len(clean) >= 4:
                n2 = (Vector(clean[2]) - p0).cross(Vector(clean[3]) - p0)
                if n2.length > n.length:
                    n = n2
            if n.length < 1e-12:
                n = Vector((0, 0, 1))
            ax = max(range(3), key=lambda i: abs(n[i]))
            s = UV_SCALES.get(mat, DEFAULT_UV_SCALE)
            out = []
            for p in clean:
                if ax == 0:
                    out.append((p[1] / s, p[2] / s))
                elif ax == 1:
                    out.append((p[0] / s, p[2] / s))
                else:
                    out.append((p[0] / s, p[1] / s))
            self.fuvs.append(out)
        if double:
            rev = [clean[0]] + list(reversed(clean[1:]))
            ruv = None if uvs is None else [uvs[0]] + list(reversed(uvs[1:]))
            self.add_poly(rev, mat, ruv, smooth)
        return self

    def add_quad(self, a, b, c, d, mat, uvs=None, smooth=False, double=False):
        self.add_poly([a, b, c, d], mat, uvs, smooth, double)
        return self

    def add_tri(self, a, b, c, mat, uvs=None, smooth=False, double=False):
        self.add_poly([a, b, c], mat, uvs, smooth, double)
        return self

    # ---- primitives (local coords inside current stack)
    def box(self, c, s, mat, rot=(0, 0, 0), smooth=False, double=False):
        """Axis-aligned box centred at c with full size s, optional local rotation."""
        R = Euler(rot, "XYZ").to_matrix() if any(abs(v) > 1e-12 for v in rot) else None
        sx, sy, sz = s[0] / 2.0, s[1] / 2.0, s[2] / 2.0
        corners = []
        for dz in (-sz, sz):
            for dy in (-sy, sy):
                for dx in (-sx, sx):
                    p = Vector((dx, dy, dz))
                    if R is not None:
                        p = R @ p
                    corners.append((c[0] + p.x, c[1] + p.y, c[2] + p.z))
        # index: bit0=x, bit1=y, bit2=z
        def P(x, y, z):
            return corners[(2 if z else 0) | (4 if y else 0) | (1 if x else 0)]
        # order corners: corners = [(-,-,-),(+,-,-),(-,+,-),(+,+,-),(-,-,+),(+,-,+),(-,+,+),(+,+,+)]
        # faces CCW from outside
        self.add_quad(corners[0], corners[2], corners[3], corners[1], mat, smooth=smooth, double=double)  # -Z
        self.add_quad(corners[4], corners[5], corners[7], corners[6], mat, smooth=smooth, double=double)  # +Z
        self.add_quad(corners[0], corners[1], corners[5], corners[4], mat, smooth=smooth, double=double)  # -Y
        self.add_quad(corners[2], corners[6], corners[7], corners[3], mat, smooth=smooth, double=double)  # +Y
        self.add_quad(corners[0], corners[4], corners[6], corners[2], mat, smooth=smooth, double=double)  # -X
        self.add_quad(corners[1], corners[3], corners[7], corners[5], mat, smooth=smooth, double=double)  # +X
        return self

    def prism(self, poly, y0, y1, mat, smooth=False, caps=True, double=False):
        """Extrude an XZ polygon (list of (x,z), CCW seen from -Y) along +Y from y0 to y1."""
        n = len(poly)
        # front face at y0 (normal -Y) needs CCW in XZ when viewed from -Y
        if caps:
            self.add_poly([(x, y0, z) for x, z in poly], mat, smooth=smooth, double=double)
            self.add_poly([(x, y1, z) for x, z in reversed(poly)], mat, smooth=smooth, double=double)
        for i in range(n):
            xa, za = poly[i]
            xb, zb = poly[(i + 1) % n]
            self.add_quad((xa, y0, za), (xb, y0, zb), (xb, y1, zb), (xa, y1, za), mat, smooth=smooth, double=double)
        return self

    def quad(self, a, b, c, d, mat, smooth=False, double=False):
        return self.add_quad(a, b, c, d, mat, smooth=smooth, double=double)

    def cyl(self, p0, p1, r, mat, seg=12, caps=True, smooth=True, r2=None, phase=0.0):
        """Tube/cone from p0 to p1 (world/local), radius r at p0 and r2 at p1."""
        a = Vector(p0); b = Vector(p1)
        ax = (b - a)
        L = ax.length
        if L < 1e-9:
            return self
        ax = ax / L
        ref = Vector((0, 0, 1)) if abs(ax.z) < 0.9 else Vector((1, 0, 0))
        u = ax.cross(ref).normalized()
        v = ax.cross(u).normalized()
        r_b = r if r2 is None else r2
        ring_a, ring_b = [], []
        for i in range(seg):
            ang = 2 * math.pi * i / seg + phase
            d = u * math.cos(ang) + v * math.sin(ang)
            # NOTE: ring order u->v may be clockwise around ax; fix orientation below by checking
            ring_a.append((a + d * r, d))
            ring_b.append((b + d * r_b, d))
        # determine winding: (tangent x axis) should point outward (radial)
        test = (ring_a[1][0] - ring_a[0][0]).cross(b - ring_a[0][0])
        sign = 1.0 if test.dot(ring_a[0][1]) > 0 else -1.0
        for i in range(seg):
            j = (i + 1) % seg
            A0, A1, B0, B1 = ring_a[i][0], ring_a[j][0], ring_b[i][0], ring_b[j][0]
            if sign > 0:
                self.add_quad(A0, A1, B1, B0, mat, smooth=smooth)
            else:
                self.add_quad(A0, B0, B1, A1, mat, smooth=smooth)
        if caps:
            # start cap faces -ax
            if sign > 0:
                self.add_poly([ring_a[i][0] for i in range(seg)], mat, smooth=False)
                self.add_poly([ring_b[i][0] for i in reversed(range(seg))], mat, smooth=False)
            else:
                self.add_poly([ring_a[i][0] for i in reversed(range(seg))], mat, smooth=False)
                self.add_poly([ring_b[i][0] for i in range(seg)], mat, smooth=False)
        return self

    def tube(self, pts, r, mat, seg=8, caps=True, smooth=True):
        """Polyline tube through pts (for light strips, curved ribs, railings)."""
        for i in range(len(pts) - 1):
            self.cyl(pts[i], pts[i + 1], r, mat, seg=seg, caps=(caps and (i == 0 or i == len(pts) - 2)), smooth=smooth)
        return self

    def sphere(self, c, r, mat, seg=16, rings=10, scale=(1, 1, 1), smooth=True, rot=(0, 0, 0)):
        R = Euler(rot, "XYZ").to_matrix() if any(abs(v) > 1e-12 for v in rot) else None
        grid = []
        for j in range(rings + 1):
            th = math.pi * j / rings
            row = []
            for i in range(seg):
                ph = 2 * math.pi * i / seg
                p = Vector((math.sin(th) * math.cos(ph) * r * scale[0],
                            math.sin(th) * math.sin(ph) * r * scale[1],
                            math.cos(th) * r * scale[2]))
                if R is not None:
                    p = R @ p
                row.append((c[0] + p.x, c[1] + p.y, c[2] + p.z))
            grid.append(row)
        # poles & body
        for j in range(rings):
            for i in range(seg):
                i2 = (i + 1) % seg
                a, b = grid[j][i], grid[j][i2]
                c2, d = grid[j + 1][i2], grid[j + 1][i]
                # orientation: top -> down, phi increasing. outward normal check:
                if j == 0:
                    self.add_tri(a, d, c2, mat, smooth=True)
                elif j == rings - 1:
                    self.add_tri(a, d, b, mat, smooth=True)
                else:
                    self.add_quad(a, d, c2, b, mat, smooth=True)
        return self

    def torus(self, c, R, r, mat, axis="Z", seg=24, tseg=8, smooth=True, arc=2 * math.pi, start=0.0):
        grid = []
        n = seg
        for i in range(n + 1):
            a = start + arc * i / n
            ca, sa = math.cos(a), math.sin(a)
            row = []
            for j in range(tseg):
                b = 2 * math.pi * j / tseg
                rr = R + r * math.cos(b)
                h = r * math.sin(b)
                if axis == "Z":
                    p = (c[0] + rr * ca, c[1] + rr * sa, c[2] + h)
                elif axis == "Y":
                    p = (c[0] + rr * ca, c[1] + h, c[2] + rr * sa)
                else:
                    p = (c[0] + h, c[1] + rr * ca, c[2] + rr * sa)
                row.append(p)
            grid.append(row)
        for i in range(n):
            for j in range(tseg):
                j2 = (j + 1) % tseg
                self.add_quad(grid[i][j], grid[i + 1][j], grid[i + 1][j2], grid[i][j2], mat, smooth=smooth)
        return self

    def text_quad(self, c, width, height, mat, facing="-Y"):
        """Quad facing a cardinal direction with explicit 0..1 UVs; text reads L->R for viewer."""
        c = Vector(c)
        up = Vector((0, 0, 1))
        table = {
            "-Y": Vector((1, 0, 0)),
            "+Y": Vector((-1, 0, 0)),
            "+X": Vector((0, 1, 0)),
            "-X": Vector((0, -1, 0)),
        }
        u = table[facing]
        bl = c - u * (width / 2) - up * (height / 2)
        br = c + u * (width / 2) - up * (height / 2)
        tr = c + u * (width / 2) + up * (height / 2)
        tl = c - u * (width / 2) + up * (height / 2)
        self.add_quad(bl, br, tr, tl, mat, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
        return self

    def disc(self, c, r, mat, facing="-Y", seg=40, uv=True, double_back=True):
        """Flat disc; UV is planar (full 0..1 across the bounding square) for roundel textures."""
        c = Vector(c)
        up = Vector((0, 0, 1))
        table = {"-Y": Vector((1, 0, 0)), "+Y": Vector((-1, 0, 0)), "+X": Vector((0, 1, 0)), "-X": Vector((0, -1, 0))}
        u = table[facing]
        pts, uvs = [], []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            pts.append(c + u * (r * math.cos(a)) + up * (r * math.sin(a)))
            uvs.append((0.5 + 0.5 * math.cos(a), 0.5 + 0.5 * math.sin(a)))
        self.add_poly(pts, mat, uvs=uvs, smooth=False)
        if double_back:
            self.add_poly(list(reversed(pts)), mat, uvs=list(reversed(uvs)), smooth=False)
        return self

    def tri_count(self):
        return sum(max(0, len(f) - 2) for f in self.faces)

    def bounds(self):
        if not self.verts:
            return None
        lo = [min(v[i] for v in self.verts) for i in range(3)]
        hi = [max(v[i] for v in self.verts) for i in range(3)]
        return lo, hi


# ---------------------------------------------------------------------------- materials
def build_materials(specs, tex_dir):
    """Create Principled materials from MAT_SPECS. Returns dict name->material."""
    mats = {}

    def get_img(fn, cs):
        path = os.path.join(tex_dir, fn)
        img = bpy.data.images.load(path, check_existing=True)
        img.colorspace_settings.name = cs
        return img

    for name, spec in specs.items():
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nt = mat.node_tree
        nodes, links = nt.nodes, nt.links
        bsdf = nodes.get("Principled BSDF")
        out = nodes.get("Material Output")
        bsdf.location = (0, 0)
        out.location = (380, 0)

        def set_in(key, val):
            if key in bsdf.inputs:
                bsdf.inputs[key].default_value = val

        color = spec.get("color", (1.0, 1.0, 1.0))
        set_in("Base Color", (*color, 1.0))
        set_in("Metallic", spec.get("metal", 0.0))
        set_in("Roughness", spec.get("rough", 0.55))
        set_in("IOR", 1.5)
        set_in("Alpha", spec.get("alpha", 1.0))
        if spec.get("coat", 0.0) > 0:
            set_in("Coat Weight", spec["coat"])
            set_in("Coat Roughness", spec.get("coat_rough", 0.06))
        if spec.get("sheen", 0.0) > 0:
            set_in("Sheen Weight", spec["sheen"])
            set_in("Sheen Roughness", 0.5)

        if spec.get("base"):
            ti = nodes.new("ShaderNodeTexImage")
            ti.image = get_img(spec["base"], "sRGB")
            ti.location = (-520, 260)
            ti.label = "BaseColor"
            links.new(ti.outputs["Color"], bsdf.inputs["Base Color"])
            if spec.get("alpha_tex"):
                links.new(ti.outputs["Alpha"], bsdf.inputs["Alpha"])
        if spec.get("normal"):
            ti = nodes.new("ShaderNodeTexImage")
            ti.image = get_img(spec["normal"], "Non-Color")
            ti.location = (-700, -300)
            ti.label = "Normal"
            nm = nodes.new("ShaderNodeNormalMap")
            nm.location = (-340, -300)
            nm.inputs["Strength"].default_value = spec.get("normal_strength", 1.0)
            links.new(ti.outputs["Color"], nm.inputs["Color"])
            links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
        if spec.get("orm"):
            ti = nodes.new("ShaderNodeTexImage")
            ti.image = get_img(spec["orm"], "Non-Color")
            ti.location = (-700, -20)
            ti.label = "ORM"
            sep = nodes.new("ShaderNodeSeparateColor")
            sep.location = (-360, -20)
            links.new(ti.outputs["Color"], sep.inputs["Color"])
            links.new(sep.outputs["Green"], bsdf.inputs["Roughness"])
            links.new(sep.outputs["Blue"], bsdf.inputs["Metallic"])
            try:
                grp = bpy.data.node_groups.get("glTF Material Output")
                if grp is None:
                    grp = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree")
                    grp.interface.new_socket(name="Occlusion", in_out="INPUT", socket_type="NodeSocketFloat")
                gn = nodes.new("ShaderNodeGroup")
                gn.node_tree = grp
                gn.location = (400, -280)
                links.new(sep.outputs["Red"], gn.inputs["Occlusion"])
            except Exception as exc:
                print("[meshkit] occlusion group skipped:", exc)
        if spec.get("emis_tex"):
            et = nodes.new("ShaderNodeTexImage")
            et.image = get_img(spec["emis_tex"], "sRGB")
            et.location = (-520, -40)
            et.label = "Emission"
            links.new(et.outputs["Color"], bsdf.inputs["Emission Color"])
            set_in("Emission Strength", spec.get("emis_strength", 1.0))
        elif spec.get("emis"):
            set_in("Emission Color", (*spec["emis"], 1.0))
            set_in("Emission Strength", spec.get("emis_strength", 1.0))

        mat.use_backface_culling = bool(spec.get("cull", False))
        if spec.get("blend", False):
            try:
                mat.blend_method = "BLEND"
            except Exception:
                pass
            try:
                mat.surface_render_method = "BLENDED"
            except Exception:
                pass
        mat.diffuse_color = (*color, 1.0)
        mats[name] = mat
    return mats


# ---------------------------------------------------------------------------- realize / export
def realize(geo, mats, collection=None, name=None, matrix=None):
    """Create one Blender mesh object from a Geo (shared mesh data is created fresh)."""
    mesh = bpy.data.meshes.new(name or geo.name)
    mesh.from_pydata(geo.verts, [], geo.faces)
    mesh.materials.clear()
    for m in geo.mats:
        mesh.materials.append(mats[m])
    mesh.polygons.foreach_set("material_index", geo.fmat)
    mesh.polygons.foreach_set("use_smooth", [1 if s else 0 for s in geo.fsmooth])
    if geo.faces:
        uv_layer = mesh.uv_layers.new(name="UVMap")
        flat = []
        for fuv in geo.fuvs:
            for (u, v) in fuv:
                flat.append(float(u)); flat.append(float(v))
        uv_layer.data.foreach_set("uv", flat)
    mesh.update()
    mesh.validate(verbose=False)
    obj = bpy.data.objects.new(name or geo.name, mesh)
    (collection or bpy.context.scene.collection).objects.link(obj)
    if matrix is not None:
        obj.matrix_local = matrix
    return obj


def instance(mesh_obj, name, matrix, parent=None, collection=None):
    """Create an object sharing mesh data with mesh_obj, placed by matrix (local to root)."""
    obj = bpy.data.objects.new(name, mesh_obj.data)
    (collection or mesh_obj.users_collection[0]).objects.link(obj)
    if parent is not None:
        obj.parent = parent
    obj.matrix_local = matrix
    return obj


def make_empty(name, collection=None):
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = "ARROWS"
    e.empty_display_size = 1.0
    (collection or bpy.context.scene.collection).objects.link(e)
    return e


def export_glb(root, objs, path):
    """Export root + all descendants (selected) to GLB, Y-up, no cameras/lights."""
    bpy.ops.object.select_all(action="DESELECT")
    root.select_set(True)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = root
    os.makedirs(os.path.dirname(path), exist_ok=True)
    kwargs = dict(
        filepath=path, export_format="GLB", use_selection=True, export_apply=False, export_yup=True,
        export_texcoords=True, export_normals=True, export_tangents=False, export_materials="EXPORT",
        export_image_format="AUTO", export_jpeg_quality=85, export_image_quality=85,
        export_animations=False, export_cameras=False, export_lights=False, export_extras=False,
        export_skins=False, export_morph=False, export_shared_accessors=False,
    )
    bpy.ops.export_scene.gltf(**kwargs)
    return os.path.getsize(path)


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    return scene


def clear_material_cache():
    for m in list(bpy.data.materials):
        bpy.data.materials.remove(m)
    for im in list(bpy.data.images):
        if im.users == 0:
            bpy.data.images.remove(im)
