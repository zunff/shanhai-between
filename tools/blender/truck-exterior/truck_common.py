# -*- coding: utf-8 -*-
"""
truck_common.py — geometry / material helpers for the 《山海之间》 heavy-truck exterior.

Coordinate contract
-------------------
glTF (delivered):  Y up, +Z = truck front, +X = truck LEFT (LHD driver side), metres.
Blender (modelling): Z up, -Y = truck front, +X = truck LEFT.
Default glTF export (+Y up) maps:  glTF X = Blender X, glTF Y = Blender Z, glTF Z = -Blender Y.
Helper g2b(gx, gy, gz) -> (gx, -gz, gy) if you want to think in glTF coords.
"""
import os
import math
import bpy
import bmesh
from math import pi, sin, cos, radians, sqrt, atan2, tan
from mathutils import Vector, Matrix, Euler
from mathutils.geometry import tessellate_polygon

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
TEX_DIR = os.path.join(HERE, "tex")
OUT_DIR = os.path.join(ROOT_DIR, "public", "models", "truck")
EXTERIOR_DIR = os.path.join(OUT_DIR, "exterior")

# ----------------------------------------------------------------------------
# basic utils
# ----------------------------------------------------------------------------


def srgb_to_lin(c):
    c = c / 255.0 if c > 1.0 else c
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_lin(h):
    h = h.lstrip("#")
    return tuple(srgb_to_lin(int(h[i:i + 2], 16)) for i in (0, 2, 4))


def g2b(gx, gy, gz):
    return (gx, -gz, gy)


def rot_x(a):
    return Matrix.Rotation(a, 4, 'X')


def rot_y(a):
    return Matrix.Rotation(a, 4, 'Y')


def rot_z(a):
    return Matrix.Rotation(a, 4, 'Z')


def T(x, y, z):
    return Matrix.Translation((x, y, z))


def smoothstep(a, b, x):
    if a == b:
        return 0.0
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


# ----------------------------------------------------------------------------
# Materials
# ----------------------------------------------------------------------------
# spec kinds:
#   ("plain", hex, metallic, roughness, coat, coat_rough, alpha, emission_hex, emission_strength)
#   ("tex",  file,  metallic, roughness, coat, coat_rough, alpha_mode[, emission_hex, emission_strength])
# alpha_mode: None | "BLEND" | "MASK"
MATS = {}
MASK_MATERIALS = set()

_TEX_SPECS = {
    # name: (texture file, metallic, roughness, coat, coat_rough, alpha_mode)
    "M_GrilleMesh": ("grille_mesh.jpg", 0.75, 0.36, 0.3, 0.10, None),
    "M_PlateTractor": ("plate_tractor.png", 0.10, 0.42, 0.5, 0.08, None),
    "M_PlateTrailer": ("plate_trailer.png", 0.10, 0.42, 0.5, 0.08, None),
    "M_LiverySide": ("livery_side.jpg", 0.06, 0.36, 0.55, 0.08, None),
    "M_CabDecal": ("cab_decal.png", 0.25, 0.34, 0.7, 0.06, "MASK"),
    "M_Badge": ("badge_front.png", 0.55, 0.28, 0.7, 0.08, "MASK"),
    "M_ReeferFront": ("reefer_front.jpg", 0.18, 0.40, 0.45, 0.10, None),
    "M_ReeferSide": ("reefer_side.png", 0.15, 0.42, 0.3, 0.10, "MASK"),
    "M_RimFace": ("rim_face.jpg", 0.92, 0.30, 0.2, 0.08, None),
    "M_TireDecal": ("tire_decal.png", 0.0, 0.62, 0.0, 0.10, "MASK"),
    "M_DieselLabel": ("diesel_label.png", 0.05, 0.42, 0.3, 0.10, "MASK"),
    "M_RearBrand": ("trailer_rear_brand.png", 0.05, 0.45, 0.2, 0.10, "MASK"),
    "M_Reflective": ("reflective.jpg", 0.20, 0.30, 0.5, 0.06, None),
    "M_Brushed": ("brushed_cc0.jpg", 1.0, 0.29, 0.15, 0.10, None),
    "M_GrilleBrushed": ("brushed.jpg", 1.0, 0.30, 0.15, 0.10, None),
    "M_TireRubber": ("rubber_cc0.jpg", 0.0, 0.80, 0.0, 0.20, None),
    "M_Perf": ("perf.jpg", 0.62, 0.48, 0.2, 0.10, None),
    "M_Mudflap": ("mudflap.jpg", 0.0, 0.82, 0.0, 0.10, None),
    "M_HubCap": ("hubcap.png", 0.65, 0.24, 0.4, 0.08, "MASK"),
}

_PLAIN_SPECS = {
    # name: (hex, metallic, roughness, coat, coat_rough, alpha, emission_hex, emission_strength)
    "M_PaintSeaBlue": ("#0E3D68", 0.62, 0.285, 1.0, 0.045, 1.0, None, 0.0),
    "M_PaintDeep": ("#0A2A45", 0.58, 0.31, 0.9, 0.06, 1.0, None, 0.0),
    "M_Cream": ("#EFE6D2", 0.18, 0.32, 0.7, 0.08, 1.0, None, 0.0),
    "M_CreamMatte": ("#E7DFCE", 0.05, 0.50, 0.25, 0.12, 1.0, None, 0.0),
    "M_Orange": ("#EE6A28", 0.25, 0.33, 0.8, 0.07, 1.0, None, 0.0),
    "M_RedPaint": ("#B7261C", 0.20, 0.38, 0.6, 0.08, 1.0, None, 0.0),
    "M_BlackPlastic": ("#111418", 0.05, 0.52, 0.15, 0.15, 1.0, None, 0.0),
    "M_DarkPlastic": ("#1B1F25", 0.10, 0.60, 0.1, 0.15, 1.0, None, 0.0),
    "M_Rubber": ("#0B0C0E", 0.0, 0.86, 0.0, 0.2, 1.0, None, 0.0),
    "M_RubberTrim": ("#141619", 0.0, 0.68, 0.0, 0.2, 1.0, None, 0.0),
    "M_Fender": ("#1A1D22", 0.10, 0.52, 0.25, 0.13, 1.0, None, 0.0),
    "M_Chrome": ("#E3E7EB", 1.0, 0.065, 0.0, 0.05, 1.0, None, 0.0),
    "M_Stainless": ("#B9C0C6", 1.0, 0.19, 0.0, 0.05, 1.0, None, 0.0),
    "M_Aluminum": ("#C5CACF", 1.0, 0.27, 0.1, 0.10, 1.0, None, 0.0),
    "M_Steel": ("#6B7279", 0.88, 0.42, 0.0, 0.1, 1.0, None, 0.0),
    "M_DarkSteel": ("#34383D", 0.80, 0.52, 0.0, 0.1, 1.0, None, 0.0),
    "M_CastSteel": ("#474C52", 0.72, 0.60, 0.0, 0.1, 1.0, None, 0.0),
    "M_Glass": ("#0C1823", 0.55, 0.035, 1.0, 0.02, 1.0, None, 0.0),
    "M_Mirror": ("#C8D3DA", 1.0, 0.02, 0.4, 0.02, 1.0, None, 0.0),
    "M_Lens": ("#2E3C46", 0.0, 0.02, 0.85, 0.02, 0.16, None, 0.0),
    "M_HeadEmit": ("#FFF0D2", 0.0, 0.20, 0.3, 0.05, 1.0, "#FFE2B0", 3.0),
    "M_DRLEmit": ("#EAF3FF", 0.0, 0.20, 0.3, 0.05, 1.0, "#D2E4FF", 3.8),
    "M_AmberEmit": ("#FF8A24", 0.0, 0.25, 0.3, 0.06, 1.0, "#FF6A0E", 2.1),
    "M_RedEmit": ("#E8281A", 0.0, 0.25, 0.3, 0.06, 1.0, "#FF1408", 2.3),
    "M_WhiteEmit": ("#FFF6E6", 0.0, 0.25, 0.3, 0.06, 1.0, "#FFEBC8", 1.8),
    "M_ReflectRed": ("#D22822", 0.35, 0.22, 0.5, 0.06, 1.0, "#FF2218", 0.35),
    "M_ReflectAmber": ("#F0A020", 0.35, 0.22, 0.5, 0.06, 1.0, "#FF8A10", 0.35),
    "M_CoolantBlue": ("#1D63B4", 0.15, 0.36, 0.5, 0.08, 1.0, None, 0.0),
    "M_ReeferHousing": ("#E4E0D6", 0.10, 0.42, 0.35, 0.10, 1.0, None, 0.0),
    "M_DisplayGreen": ("#0C2A22", 0.0, 0.25, 0.4, 0.06, 1.0, "#64F0BC", 2.0),
    "M_LogoOrange": ("#F0702C", 0.15, 0.40, 0.3, 0.1, 1.0, None, 0.0),
}


def _base_principled(name):
    mat = bpy.data.materials.get(name)
    if mat is not None:
        return mat, None
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    return mat, bsdf


def build_materials():
    MATS.clear()
    MASK_MATERIALS.clear()
    for name, spec in _PLAIN_SPECS.items():
        hx, metallic, roughness, coat, coat_rough, alpha, emis, emis_s = spec
        mat, bsdf = _base_principled(name)
        bsdf.inputs["Base Color"].default_value = (*hex_lin(hx), 1.0)
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = coat_rough
        if alpha < 1.0:
            bsdf.inputs["Alpha"].default_value = alpha
            mat.blend_method = 'BLEND'
            mat.surface_render_method = 'BLENDED'
        if emis is not None:
            bsdf.inputs["Emission Color"].default_value = (*hex_lin(emis), 1.0)
            bsdf.inputs["Emission Strength"].default_value = emis_s
        MATS[name] = mat
    for name, (fn, metallic, roughness, coat, coat_rough, alpha_mode) in _TEX_SPECS.items():
        path = os.path.join(TEX_DIR, fn)
        if not os.path.exists(path):
            raise RuntimeError("missing texture " + path + " — run generate_textures.py first")
        mat, bsdf = _base_principled(name)
        nt = mat.node_tree
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(path, check_existing=True)
        tex.image.alpha_mode = 'STRAIGHT'
        tex.location = (-420, 260)
        tex.interpolation = 'Linear'
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        if alpha_mode:
            nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
            mat.blend_method = 'BLEND'
            mat.surface_render_method = 'DITHERED' if alpha_mode == "MASK" else 'BLENDED'
            if alpha_mode == "MASK":
                MASK_MATERIALS.add(name)
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = coat_rough
        MATS[name] = mat
    return MATS


def get_mat(name):
    if name not in MATS:
        raise KeyError("unknown material: " + name)
    return MATS[name]


# ----------------------------------------------------------------------------
# Mesh builder
# ----------------------------------------------------------------------------
class MB:
    """Accumulates polygons (with per-face material + per-corner UV) for one named GLB node."""

    def __init__(self, name):
        self.name = name
        self.verts = []
        self.faces = []  # (indices tuple, mat name, uv tuple or None)

    # -- low level -----------------------------------------------------------
    def add(self, verts, faces, mat, uvs=None):
        base = len(self.verts)
        self.verts.extend((float(v[0]), float(v[1]), float(v[2])) for v in verts)
        for k, f in enumerate(faces):
            uv = uvs[k] if uvs is not None else None
            self.faces.append((tuple(base + i for i in f), mat, uv))
        return base

    def add_raw(self, mult, verts, faces, mat, uvs=None):
        """Append a chunk; if mult<0 mirror X and flip winding (for mirrored copies)."""
        base = len(self.verts)
        if mult > 0:
            self.verts.extend((float(v[0]), float(v[1]), float(v[2])) for v in verts)
        else:
            self.verts.extend((-float(v[0]), float(v[1]), float(v[2])) for v in verts)
        for k, f in enumerate(faces):
            uv = uvs[k] if uvs is not None else None
            if mult > 0:
                self.faces.append((tuple(base + i for i in f), mat, uv))
            else:
                self.faces.append((tuple(base + i for i in reversed(f)), mat, tuple(reversed(uv)) if uv is not None else None))
        return base

    def transform(self, matrix):
        self.verts = [tuple(matrix @ Vector(v)) for v in self.verts]

    def merge(self, other):
        """Append all geometry of another MB (same local space) into this one."""
        base = len(self.verts)
        self.verts.extend(other.verts)
        for (idx, m, uv) in other.faces:
            self.faces.append((tuple(base + i for i in idx), m, uv))

    # -- primitives ----------------------------------------------------------
    def quad(self, p0, p1, p2, p3, mat, uv=None):
        """Quad p0..p3 (CCW from outside). uv optional 4-tuple."""
        self.add([p0, p1, p2, p3], [(0, 1, 2, 3)], mat, [uv] if uv is not None else None)

    def tri(self, p0, p1, p2, mat, uv=None):
        self.add([p0, p1, p2], [(0, 1, 2)], mat, [uv] if uv is not None else None)

    def poly(self, pts, mat, uv=None):
        """Convex planar polygon, fan triangulated."""
        n = len(pts)
        if n < 3:
            return
        faces = [(0, i, i + 1) for i in range(1, n - 1)]
        uvs = None
        if uv is not None:
            uvs = [tuple(uv[k] for k in f) for f in faces]
        self.add(pts, faces, mat, uvs)

    def plane_uv(self, corners, uvs, mat):
        """Textured quad: corners p0..p3, uvs 4-tuple."""
        self.add(list(corners), [(0, 1, 2, 3)], mat, [tuple(uvs)])

    def box(self, center, size, mat, bevel=0.0, segs=2, rot=None, matrix=None):
        """Axis-aligned (or transformed) bevelled box."""
        sx, sy, sz = size
        if bevel > 0:
            bevel = min(bevel, 0.45 * min(sx, sy, sz))
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
        if bevel > 0:
            bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, offset_type='OFFSET',
                            segments=segs, profile=0.5, affect='EDGES', clamp_overlap=True)
        if matrix is None:
            matrix = T(*center)
            if rot is not None:
                matrix = matrix @ Euler(rot, 'XYZ').to_matrix().to_4x4()
        bmesh.ops.transform(bm, matrix=matrix, verts=bm.verts)
        bm.verts.index_update()
        bm.faces.ensure_lookup_table()
        verts = [tuple(v.co) for v in bm.verts]
        faces = [tuple(v.index for v in f.verts) for f in bm.faces]
        bm.free()
        self.add(verts, faces, mat)

    def prism(self, poly_xy, z0, z1, mat, bevel=0.0, segs=2, matrix=None):
        """Extrude a 2D polygon (local XY) from z0 to z1 along local Z, optionally transformed."""
        bm = bmesh.new()
        vs = [bm.verts.new((p[0], p[1], z0)) for p in poly_xy]
        try:
            f = bm.faces.new(vs)
        except ValueError:
            # remove duplicate consecutive points
            clean = []
            for p in poly_xy:
                if not clean or (abs(p[0] - clean[-1][0]) + abs(p[1] - clean[-1][1])) > 1e-6:
                    clean.append(p)
            vs = [bm.verts.new((p[0], p[1], z0)) for p in clean]
            f = bm.faces.new(vs)
        ret = bmesh.ops.extrude_face_region(bm, geom=[f])
        newv = [e for e in ret["geom"] if isinstance(e, bmesh.types.BMVert)]
        bmesh.ops.translate(bm, vec=(0, 0, z1 - z0), verts=newv)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        if bevel > 0:
            bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, offset_type='OFFSET',
                            segments=segs, profile=0.5, affect='EDGES', clamp_overlap=True)
        if matrix is not None:
            bmesh.ops.transform(bm, matrix=matrix, verts=bm.verts)
        bm.verts.index_update()
        bm.faces.ensure_lookup_table()
        verts = [tuple(v.co) for v in bm.verts]
        faces = [tuple(v.index for v in f.verts) for f in bm.faces]
        bm.free()
        self.add(verts, faces, mat)

    def cyl(self, p0, p1, r0, r1=None, mat="M_Steel", segs=20, caps=True, cap_mat=None):
        """Generalised cylinder/frustum between two points."""
        if r1 is None:
            r1 = r0
        a = Vector(p0)
        b = Vector(p1)
        w = b - a
        L = w.length
        if L < 1e-9:
            return
        w.normalize()
        # orthonormal basis u,v with u x v = w
        ref = Vector((0, 0, 1)) if abs(w.z) < 0.9 else Vector((1, 0, 0))
        u = w.cross(ref).normalized()
        v = w.cross(u).normalized()
        # want u x v = w:  (w x ref) x (w x u) ... verify: if u ⟂ w, v = w x u => u x v = u x (w x u) = w*(u.u) - u*(u.w) = w
        verts = []
        for j in range(segs):
            th = 2 * pi * j / segs
            d = u * cos(th) + v * sin(th)
            verts.append(tuple(a + d * r0))
        for j in range(segs):
            th = 2 * pi * j / segs
            d = u * cos(th) + v * sin(th)
            verts.append(tuple(b + d * r1))
        faces = []
        for j in range(segs):
            j2 = (j + 1) % segs
            faces.append((j, j2, segs + j2, segs + j))
        self.add(verts, faces, mat)
        if caps:
            cm = cap_mat or mat
            c0 = tuple(a)
            c1 = tuple(b)
            f0 = [(0, 1 + j, j) for j in range(0, 0)]  # placeholder
            verts2 = [c0, c1] + verts
            f2 = []
            for j in range(segs):
                j2 = (j + 1) % segs
                f2.append((0, 2 + j2, 2 + j))          # bottom cap (normal -w)
                f2.append((1, 2 + segs + j, 2 + segs + j2))  # top cap (normal +w)
            self.add(verts2, f2, cm)

    def sphere(self, c, r, mat="M_Steel", segs=16, rings=10, scale=(1, 1, 1)):
        cx, cy, cz = c
        verts = []
        for i in range(rings + 1):
            phi = pi * i / rings
            for j in range(segs):
                th = 2 * pi * j / segs
                verts.append((cx + r * scale[0] * sin(phi) * cos(th),
                              cy + r * scale[1] * sin(phi) * sin(th),
                              cz + r * scale[2] * cos(phi)))
        faces = []
        for i in range(rings):
            for j in range(segs):
                j2 = (j + 1) % segs
                a0 = i * segs + j
                a1 = i * segs + j2
                b0 = (i + 1) * segs + j
                b1 = (i + 1) * segs + j2
                if i == 0:
                    faces.append((a0, b1, b0))
                elif i == rings - 1:
                    faces.append((a0, a1, b0))
                else:
                    faces.append((a0, a1, b1, b0))
        self.add(verts, faces, mat)

    def revolve_x(self, profile, mat, cx=0.0, cy=0.0, cz=0.0, segs=36, cap_ends=False, cap_mat=None, uv_tile=None):
        """Revolve a profile [(x, radius), ...] (ordered by increasing x) around the X axis.
        center (cx,cy,cz) is the wheel/axis centre."""
        ys, zs = [], []
        # build ring per profile point
        rings = []
        for (px, pr) in profile:
            ring = []
            for j in range(segs):
                th = 2 * pi * j / segs
                ring.append((cx + px, cy + pr * cos(th), cz + pr * sin(th)))
            rings.append(ring)
        # flatten
        verts = [p for ring in rings for p in ring]
        faces = []
        for i in range(len(profile) - 1):
            for j in range(segs):
                j2 = (j + 1) % segs
                a = i * segs + j
                a2 = i * segs + j2
                b = (i + 1) * segs + j
                b2 = (i + 1) * segs + j2
                faces.append((a, a2, b2, b))
        if uv_tile is not None:
            ut, vt = uv_tile
            uvs = []
            nprof = len(profile) - 1
            for i in range(len(profile) - 1):
                for j in range(segs):
                    u0 = j / segs * ut
                    u1 = (j + 1) / segs * ut
                    v0 = i / nprof * vt
                    v1 = (i + 1) / nprof * vt
                    uvs.append(((u0, v0), (u1, v0), (u1, v1), (u0, v1)))
            self.add(verts, faces, mat, uvs)
        else:
            self.add(verts, faces, mat)
        if cap_ends:
            cm = cap_mat or mat
            for (idx, flip) in ((0, True), (len(profile) - 1, False)):
                px, pr = profile[idx]
                ring = rings[idx]
                if pr < 1e-6:
                    continue
                c = (cx + px, cy, cz)
                vv = [c] + ring
                ff = []
                for j in range(segs):
                    j2 = (j + 1) % segs
                    ff.append((0, 1 + j2, 1 + j) if flip else (0, 1 + j, 1 + j2))
                self.add(vv, ff, cm)

    def tube(self, pts, r, mat, segs=10, caps=True):
        """Round tube along a polyline (smoothed corners approximated with spheres)."""
        for i in range(len(pts) - 1):
            self.cyl(pts[i], pts[i + 1], r, r, mat, segs=segs, caps=caps)
        for p in pts[1:-1]:
            self.sphere(p, r * 1.02, mat, segs=segs, rings=6)

    def disc_uv(self, center, radius, facing, mat, u_radius=None, segs=48, uv_center=(0.5, 0.5), u_fill=0.5):
        """Textured flat disc facing +X (facing=+1) or -X (facing=-1); UVs stay non-mirrored."""
        cx, cy, cz = center
        if u_radius is None:
            u_radius = radius
        verts = [(cx, cy, cz)]
        uvs = [tuple(uv_center)]
        for j in range(segs):
            th = 2 * pi * j / segs
            y = cy + radius * cos(th)
            z = cz + radius * sin(th)
            verts.append((cx, y, z))
            u = uv_center[0] + facing * (y - cy) / u_radius * u_fill
            v = uv_center[1] + (z - cz) / u_radius * u_fill
            uvs.append((u, v))
        faces = []
        fuvs = []
        for j in range(segs):
            j2 = (j + 1) % segs
            if facing > 0:
                faces.append((0, 1 + j, 1 + j2))
                fuvs.append((uvs[0], uvs[1 + j], uvs[1 + j2]))
            else:
                faces.append((0, 1 + j2, 1 + j))
                fuvs.append((uvs[0], uvs[1 + j2], uvs[1 + j]))
        self.add(verts, faces, mat, fuvs)

    def loft(self, rings, mat_fn, cap_start=None, cap_end=None, cap_mat_start=None, cap_mat_end=None):
        """Loft closed cross-section rings ordered rear->front (decreasing Y).
        rings: list of list of (x,y,z); all rings same length, CCW in XZ viewed from +Z.
        mat_fn(center, corners) -> material name."""
        n = len(rings[0])
        nr = len(rings)
        verts = [p for ring in rings for p in ring]
        faces = []
        mats = []
        for i in range(nr - 1):
            for j in range(n):
                j2 = (j + 1) % n
                a = i * n + j
                a2 = i * n + j2
                b = (i + 1) * n + j
                b2 = (i + 1) * n + j2
                quad = (verts[a], verts[a2], verts[b2], verts[b])
                ctr = tuple(sum(p[k] for p in quad) / 4.0 for k in range(3))
                faces.append((a, a2, b2, b))
                mats.append(mat_fn(ctr, quad))
        # group faces by material for add()
        by_mat = {}
        for f, m in zip(faces, mats):
            by_mat.setdefault(m, []).append(f)
        for m, fl in by_mat.items():
            self.add(verts, fl, m)
        # caps (tri fan)
        if cap_start is not None:
            ring = rings[0]
            ctr = tuple(sum(p[k] for p in ring) / n for k in range(3))
            vv = [ctr] + [tuple(p) for p in ring]
            ff = [(0, 1 + ((j + 1) % n), 1 + j) for j in range(n)]
            self.add(vv, ff, cap_start)
        if cap_end is not None:
            ring = rings[-1]
            ctr = tuple(sum(p[k] for p in ring) / n for k in range(3))
            vv = [ctr] + [tuple(p) for p in ring]
            ff = [(0, 1 + j, 1 + ((j + 1) % n)) for j in range(n)]
            self.add(vv, ff, cap_end)


# ----------------------------------------------------------------------------
# section helper: rounded rectangle loop in (x,z)
# ----------------------------------------------------------------------------
def rounded_rect_loop(a, zb, zt, rt, rb, n_arc=4, n_side=3, n_top=6):
    """Closed CCW loop (viewed from +Z) around a rounded rectangle: half-width a, z from zb..zt."""
    rt = min(rt, a - 1e-3, (zt - zb) * 0.45)
    rb = min(rb, a - 1e-3, (zt - zb) * 0.45)
    pts = []
    # bottom-right arc: centre (a-rb, zb+rb), -90deg -> 0deg
    for i in range(n_arc + 1):
        th = -pi / 2 + i * (pi / 2) / n_arc
        pts.append((a - rb + rb * cos(th), zb + rb + rb * sin(th)))
    # right side up
    z0, z1 = zb + rb, zt - rt
    for i in range(1, n_side + 1):
        pts.append((a, z0 + (z1 - z0) * i / n_side))
    # top-right arc: centre (a-rt, zt-rt), 0 -> 90
    for i in range(1, n_arc + 1):
        th = i * (pi / 2) / n_arc
        pts.append((a - rt + rt * cos(th), zt - rt + rt * sin(th)))
    # top edge right -> left
    for i in range(1, n_top + 1):
        pts.append(((a - rt) * (1 - 2 * i / n_top), zt))
    # top-left arc: centre (-(a-rt), zt-rt), 90 -> 180
    for i in range(1, n_arc + 1):
        th = pi / 2 + i * (pi / 2) / n_arc
        pts.append((-(a - rt) + rt * cos(th), zt - rt + rt * sin(th)))
    # left side down
    for i in range(1, n_side + 1):
        pts.append((-a, z1 - (z1 - z0) * i / n_side))
    # bottom-left arc: centre (-(a-rb), zb+rb), 180 -> 270
    for i in range(1, n_arc + 1):
        th = pi + i * (pi / 2) / n_arc
        pts.append((-(a - rb) + rb * cos(th), zb + rb + rb * sin(th)))
    # bottom edge left -> right (exclude final duplicate point)
    for i in range(1, n_top):
        pts.append((-(a - rb) + 2 * (a - rb) * i / n_top, zb))
    return pts


# ----------------------------------------------------------------------------
# Blender object assembly
# ----------------------------------------------------------------------------
def mb_to_object(mb, collection, sharp_angle=38.0, smooth=True, visible_shadow=True):
    mesh = bpy.data.meshes.new(mb.name)
    mesh.from_pydata(mb.verts, [], [f[0] for f in mb.faces])
    mesh.update(calc_edges=True)
    mat_names = []
    mat_index = {}
    for (_, mname, _) in mb.faces:
        if mname not in mat_index:
            mat_index[mname] = len(mat_names)
            mat_names.append(mname)
    for mname in mat_names:
        mesh.materials.append(get_mat(mname))
    for p, (idx, mname, uv) in zip(mesh.polygons, mb.faces):
        p.material_index = mat_index[mname]
        p.use_smooth = smooth
    # UV layer
    uvl = mesh.uv_layers.new(name="UVMap")
    k = 0
    for (idx, mname, uv) in mb.faces:
        n = len(idx)
        if uv is not None:
            for j in range(n):
                uvl.data[k + j].uv = uv[j]
        k += n
    mesh.update()
    try:
        mesh.set_sharp_from_angle(angle=radians(sharp_angle))
    except Exception as e:  # pragma: no cover
        print("set_sharp_from_angle failed:", e)
    mesh.update()
    obj = bpy.data.objects.new(mb.name, mesh)
    collection.objects.link(obj)
    obj.visible_shadow = visible_shadow
    return obj


def tri_count(obj):
    me = obj.data
    return sum(len(p.vertices) - 2 for p in me.polygons)


def world_bounds(objs):
    lo = Vector((1e9, 1e9, 1e9))
    hi = Vector((-1e9, -1e9, -1e9))
    for ob in objs:
        if ob.type != 'MESH':
            continue
        mw = ob.matrix_world
        for v in ob.data.vertices:
            p = mw @ v.co
            for k in range(3):
                lo[k] = min(lo[k], p[k])
                hi[k] = max(hi[k], p[k])
    return lo, hi


# ----------------------------------------------------------------------------
# orientation-aware textured planes & decorative helpers
# ----------------------------------------------------------------------------
def side_plane(mb, x, y0, y1, z0, z1, facing, mat, uv_rect=(0.0, 0.0, 1.0, 1.0)):
    """Vertical plane at x. facing=+1 => normal +X (left side of truck); -1 => right side.
    Left side: U=0 at y0 (front), U=1 at y1 (rear). Right side: U=0 at y1 (rear), U=1 at y0 (front)."""
    u0, v0, u1, v1 = uv_rect
    if facing > 0:
        corners = [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)]
    else:
        corners = [(x, y1, z0), (x, y0, z0), (x, y0, z1), (x, y1, z1)]
    mb.plane_uv(corners, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], mat)


def front_plane(mb, xc, y, z0, z1, w, mat, uv_rect=(0.0, 0.0, 1.0, 1.0)):
    """Vertical plane facing -Y (front of truck, seen head-on). U=0 at -X (viewer's left)."""
    u0, v0, u1, v1 = uv_rect
    corners = [(xc - w / 2, y, z0), (xc + w / 2, y, z0), (xc + w / 2, y, z1), (xc - w / 2, y, z1)]
    mb.plane_uv(corners, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], mat)


def rear_plane(mb, xc, y, z0, z1, w, mat, uv_rect=(0.0, 0.0, 1.0, 1.0)):
    """Vertical plane facing +Y (rear of truck, seen from behind). U=0 at +X (viewer's left)."""
    u0, v0, u1, v1 = uv_rect
    corners = [(xc + w / 2, y, z0), (xc - w / 2, y, z0), (xc - w / 2, y, z1), (xc + w / 2, y, z1)]
    mb.plane_uv(corners, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], mat)


def frame_matrix(origin, xaxis, yaxis, zaxis):
    """4x4 matrix from an origin and three (orthonormal-ish) axis vectors."""
    m = Matrix.Identity(4)
    for i in range(3):
        m[i][0] = xaxis[i]
        m[i][1] = yaxis[i]
        m[i][2] = zaxis[i]
        m[i][3] = origin[i]
    return m


def round_panel_y(mb, xc, zc, w, h, r, y, mat, facing=-1):
    """Flat rounded-corner panel in the XZ plane at given y."""
    loop = rounded_rect_loop(w / 2, zc - h / 2, zc + h / 2, r, r, n_arc=4, n_side=1, n_top=4)
    pts = [(xc + p[0], y, p[1]) for p in loop]
    n = len(pts)
    c = (xc, y, zc)
    verts = [c] + pts
    faces = []
    for j in range(n):
        j2 = (j + 1) % n
        if facing < 0:
            faces.append((0, 1 + j, 1 + j2))
        else:
            faces.append((0, 1 + j2, 1 + j))
    mb.add(verts, faces, mat)


def rounded_strip_y(mb, x0, x1, y, z0, z1, r, mat, facing=1):
    """Flat rounded panel in the XZ plane at y, facing +Y (mirror glass etc.)."""
    loop = rounded_rect_loop((x1 - x0) / 2, z0, z1, r, r, n_arc=4, n_side=1, n_top=4)
    xc = (x0 + x1) / 2
    pts = [(xc + p[0], y, p[1]) for p in loop]
    n = len(pts)
    c = (xc, y, (z0 + z1) / 2)
    verts = [c] + pts
    faces = []
    for j in range(n):
        j2 = (j + 1) % n
        if facing > 0:
            faces.append((0, 1 + j2, 1 + j))
        else:
            faces.append((0, 1 + j, 1 + j2))
    mb.add(verts, faces, mat)


def strip_yz(mb, x, y0, z0, y1, z1, width, thick, mat, bevel=0.0):
    """Thin strip on a cab flank following the segment (y0,z0)->(y1,z1) at given x."""
    dy, dz = y1 - y0, z1 - z0
    length = sqrt(dy * dy + dz * dz)
    ang = atan2(dz, dy)
    c = (x, (y0 + y1) / 2, (z0 + z1) / 2)
    mb.box(c, (thick, length, width), mat, bevel=bevel, segs=2, rot=(ang, 0, 0))


def arc_fender(mb, xc, yc, zc, R, half_angle_deg, width, thick, mat, segs=26, nw=6, crown=0.022, z_edge_drop=0.0):
    """Curved mudguard shell over a wheel (axis along X). Arc in the Y-Z plane centred at (yc,zc).
    half_angle_deg: arc from -half to +half measured from +Y (rear) through top (+Z) to -Y (front)."""
    half = radians(half_angle_deg)
    x0 = xc - width / 2
    grid = []
    for i in range(segs + 1):
        t = i / segs
        th = pi / 2 - half + 2 * half * t
        row = []
        for k in range(nw + 1):
            u = k / nw
            xx = x0 + width * u
            drop = crown * (2 * u - 1) ** 2 + z_edge_drop * (2 * t - 1) ** 4
            rr = R - drop
            row.append((xx, yc + rr * cos(th), zc + rr * sin(th)))
        grid.append(row)
    verts = [p for row in grid for p in row]
    faces = []
    nrow = nw + 1
    for i in range(segs):
        for k in range(nw):
            a = i * nrow + k
            b = i * nrow + k + 1
            c = (i + 1) * nrow + k + 1
            d = (i + 1) * nrow + k
            faces.append((a, b, c, d))
    mb.add(verts, faces, mat)
    inner = []
    for i in range(segs + 1):
        t = i / segs
        th = pi / 2 - half + 2 * half * t
        row = []
        for k in range(nw + 1):
            u = k / nw
            xx = x0 + width * u
            drop = crown * (2 * u - 1) ** 2 + z_edge_drop * (2 * t - 1) ** 4
            rr = R - drop - thick
            row.append((xx, yc + rr * cos(th), zc + rr * sin(th)))
        inner.append(row)
    base = len(verts)
    verts2 = verts + [p for row in inner for p in row]
    for i in range(segs):
        for k in range(nw):
            a = base + i * nrow + k
            b = base + i * nrow + k + 1
            c = base + (i + 1) * nrow + k + 1
            d = base + (i + 1) * nrow + k
            faces.append((a, d, c, b))
    for i in range(segs):
        a = i * nrow
        b = (i + 1) * nrow
        faces.append((a, base + a, base + b, b))
        a = i * nrow + nw
        b = (i + 1) * nrow + nw
        faces.append((a, b, base + b, base + a))
    for k in range(nw):
        a = k
        b = k + 1
        faces.append((a, b, base + b, base + a))
        a = segs * nrow + k
        b = segs * nrow + k + 1
        faces.append((a, base + a, base + b, b))
    mb.add(verts2, faces, mat)


def uv_cylinder_y(mb, x, z, y0, y1, r, mat, segs=32, round_frac=0.18, u_tile=0.5, v_tile=2.0):
    """Horizontal tank along Y with rounded ends and tiled UV (u along length, v around)."""
    cap = round_frac * r
    stations = []
    n = 6
    for i in range(n + 1):
        a = i / n
        stations.append((y0 + cap * (1 - sqrt(max(0.0, 1 - (1 - a) ** 2))), r * (0.42 + 0.58 * a)))
    for i in range(n + 1):
        a = i / n
        stations.append((y1 - cap * (1 - sqrt(max(0.0, 1 - (1 - a) ** 2))), r * (1.0 - 0.58 * a)))
    rings = []
    for (yy, rr) in stations:
        ring = []
        for j in range(segs):
            th = 2 * pi * j / segs
            ring.append((x + rr * cos(th), yy, z + rr * sin(th)))
        rings.append(ring)
    verts = [p for ring in rings for p in ring]
    faces = []
    uvs = []
    for i in range(len(stations) - 1):
        for j in range(segs):
            j2 = (j + 1) % segs
            a = i * segs + j
            a2 = i * segs + j2
            b = (i + 1) * segs + j
            b2 = (i + 1) * segs + j2
            faces.append((a, a2, b2, b))
            ua = (stations[i][0] - y0) / u_tile
            ub = (stations[i + 1][0] - y0) / u_tile
            va = (j / segs) * v_tile
            vb = ((j + 1) / segs) * v_tile
            uvs.append(((ua, va), (ua, vb), (ub, vb), (ub, va)))
    mb.add(verts, faces, mat, uvs)
    for idx, flip in ((0, True), (len(stations) - 1, False)):
        yy = stations[idx][0]
        ring = rings[idx]
        c = (x, yy, z)
        vv = [c] + ring
        ff = []
        for j in range(segs):
            j2 = (j + 1) % segs
            ff.append((0, 1 + j2, 1 + j) if flip else (0, 1 + j, 1 + j2))
        mb.add(vv, ff, mat)
