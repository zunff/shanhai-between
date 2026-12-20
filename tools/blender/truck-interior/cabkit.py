# -*- coding: utf-8 -*-
"""cabkit — tiny procedural modelling kit for the SHANHAI truck cab interior.
All design coordinates are in the glTF frame: +X = vehicle left, +Y = up, +Z = forward.
Geo vertices are converted to Blender at add() time: (x, y, z)_gltf -> (x, -z, y)_blender.
Preview-only helpers (lights, camera) live in build_cab_interior.py.
"""
import bpy
import bmesh
import math
import os
import random
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "tex")
FONTS = r"C:\Windows\Fonts"

# ============================================================================ material library
MATS = {}


def srgb(hexstr):
    h = hexstr.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (out[0], out[1], out[2], 1.0)


def _img(fn, srgb_space=True):
    path = os.path.join(TEX, fn)
    im = bpy.data.images.load(path, check_existing=True)
    im.colorspace_settings.name = "sRGB" if srgb_space else "Non-Color"
    return im


def make_pbr(name, base="#808080", rough=0.5, metal=0.0, spec=0.5,
             albedo=None, normal=None, normal_strength=1.0, nscale=1.0,
             emit=None, emit_strength=0.0, emit_tex=None, tex=None,
             rough_tex=None, alpha=1.0, use_backface=False, coat=0.0,
             uv_scale=1.0, sheen=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = srgb(base) if isinstance(base, str) else base
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    if coat > 0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.05
    if sheen > 0 and "Sheen Weight" in bsdf.inputs:
        bsdf.inputs["Sheen Weight"].default_value = sheen
    if emit is not None:
        bsdf.inputs["Emission Color"].default_value = srgb(emit) if isinstance(emit, str) else emit
        bsdf.inputs["Emission Strength"].default_value = emit_strength

    # base colour: texture or tinted texture
    tex_node = None
    if albedo:
        tn = nt.nodes.new("ShaderNodeTexImage")
        tn.image = _img(albedo, True)
        tn.location = (-620, 260)
        tn.label = "albedo"
        tex_node = tn
        if isinstance(base, str) and base != "#ffffff":
            # multiply texture by base tint via MixRGB
            mix = nt.nodes.new("ShaderNodeMixRGB")
            mix.blend_type = "MULTIPLY"
            mix.inputs["Fac"].default_value = 1.0
            mix.inputs["Color2"].default_value = srgb(base)
            mix.location = (-340, 260)
            nt.links.new(tn.outputs["Color"], mix.inputs["Color1"])
            nt.links.new(mix.outputs["Color"], bsdf.inputs["Base Color"])
        else:
            nt.links.new(tn.outputs["Color"], bsdf.inputs["Base Color"])
    elif tex:
        tn = nt.nodes.new("ShaderNodeTexImage")
        tn.image = _img(tex, True)
        tn.location = (-620, 260)
        tn.label = "ui"
        tex_node = tn
        nt.links.new(tn.outputs["Color"], bsdf.inputs["Base Color"])

    if normal:
        nn = nt.nodes.new("ShaderNodeTexImage")
        nn.image = _img(normal, False)
        nn.location = (-620, -140)
        nn.label = "normal"
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = normal_strength
        nm.location = (-300, -140)
        nt.links.new(nn.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])

    if emit_tex:
        et = nt.nodes.new("ShaderNodeTexImage")
        et.image = _img(emit_tex, True)
        et.location = (-620, 520)
        et.label = "emissive"
        nt.links.new(et.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit_strength
    elif emit is not None:
        bsdf.inputs["Emission Strength"].default_value = emit_strength

    # All materials are exported doubleSided: thin interior ribbons, shells built from grids and
    # the mirrored right-hand door all stay safe in Three.js regardless of winding. Three.js flips
    # the shading normal on back faces, and Cycles handles back faces of double-sided BSDFs too.
    m.use_backface_culling = False
    MATS[name] = {
        "name": name, "uv_scale": uv_scale, "double": True,
        "rough": rough, "metal": metal,
        "tex": tex or albedo or emit_tex or "",
    }
    return m


def build_materials():
    # ---- leathers & soft trim (albedo + grain normal from ambientCG CC0 scans, recoloured)
    make_pbr("Leather_Navy", base="#ffffff", rough=0.47, albedo="leather_color_navy.png",
             normal="leather_normal.png", normal_strength=1.0, uv_scale=6.5, spec=0.46)
    make_pbr("Leather_Cream", base="#ffffff", rough=0.50, albedo="leather_color_cream.png",
             normal="leather_normal.png", normal_strength=0.9, uv_scale=7.5, spec=0.42)
    make_pbr("Leather_Charcoal", base="#ffffff", rough=0.50, albedo="leather_color_charcoal.png",
             normal="coarse_normal.png", normal_strength=0.75, uv_scale=7.0, spec=0.45)
    make_pbr("SoftTouch", base="#ffffff", rough=0.72, albedo="leather_color_softtouch.png",
             normal="coarse_normal.png", normal_strength=0.55, uv_scale=8.5, spec=0.36)
    make_pbr("Accent_Orange", base="#ffffff", rough=0.46, albedo="leather_color_orange.png",
             normal="leather_normal.png", normal_strength=0.9, uv_scale=7.0, spec=0.45)
    make_pbr("Alcantara_Dark", base="#ffffff", rough=0.86, albedo="alcantara_color.png",
             normal="coarse_normal.png", normal_strength=0.45, uv_scale=14.0, spec=0.28)
    make_pbr("Fabric_Headliner", base="#ffffff", rough=0.90, albedo="fabric_color_headliner.png",
             normal="fabric_normal.png", normal_strength=1.0, uv_scale=9.0, spec=0.25)
    make_pbr("Fabric_Visor", base="#ffffff", rough=0.86, albedo="fabric_color_visor.png",
             normal="fabric_normal.png", normal_strength=0.8, uv_scale=10.5, spec=0.25)
    make_pbr("Fabric_Pillow", base="#ffffff", rough=0.85, albedo="fabric_color_pillow.png",
             normal="fabric_normal.png", normal_strength=0.8, uv_scale=10.5, spec=0.25)
    make_pbr("Carpet", base="#ffffff", rough=0.95, albedo="carpet_color.png",
             normal="carpet_normal.png", normal_strength=0.9, uv_scale=9.0, spec=0.2)
    make_pbr("Carpet_Floor", base="#ffffff", rough=0.94, albedo="carpet_color.png",
             normal="carpet_normal.png", normal_strength=0.8, uv_scale=6.0, spec=0.2)

    # ---- metals & hard plastics
    make_pbr("Alu_Brushed", base="#ffffff", rough=0.30, metal=1.0, albedo="alu_color.png",
             normal="alu_normal.png", normal_strength=0.50, uv_scale=5.0, spec=0.5)
    make_pbr("Alu_Satin", base="#b6bcc5", rough=0.27, metal=1.0, spec=0.5)
    make_pbr("Chrome", base="#d6dbe1", rough=0.10, metal=1.0, spec=0.5)
    make_pbr("Chrome_Dark", base="#6d747d", rough=0.20, metal=1.0, spec=0.5)
    make_pbr("Plastic_Satin", base="#262b33", rough=0.42, spec=0.45)
    make_pbr("Plastic_Charcoal", base="#1d2229", rough=0.55, spec=0.4)
    make_pbr("Piano_Black", base="#0d1014", rough=0.085, spec=0.6, coat=0.6)
    make_pbr("Piano_Navy", base="#0e1a29", rough=0.11, spec=0.55, coat=0.5)
    make_pbr("Rubber", base="#14161a", rough=0.82, spec=0.35)
    make_pbr("Rubber_Soft", base="#1b1e22", rough=0.9, spec=0.3)
    make_pbr("Paint_Blue", base="#123657", rough=0.50, metal=0.12, spec=0.35, coat=0.15)
    make_pbr("Paint_DeepNavy", base="#122c49", rough=0.3, metal=0.4, spec=0.5, coat=0.5)
    make_pbr("Knurl_Dark", base="#2d333c", rough=0.38, metal=0.8, spec=0.5)
    make_pbr("Thread_Cream", base="#f2e2c2", rough=0.72, spec=0.3)
    make_pbr("Thread_Orange", base="#ff8a3a", rough=0.66, spec=0.3)
    make_pbr("Lens_Amber", base="#ff9a3a", rough=0.22, emit="#ff8a28", emit_strength=1.4, spec=0.5)

    # ---- emissive details
    make_pbr("Em_Amber", base="#ff9a3c", rough=0.35, emit="#ff8f30", emit_strength=3.4)
    make_pbr("Em_AmberDim", base="#c97732", rough=0.4, emit="#ff8a2a", emit_strength=1.25)
    make_pbr("Em_WarmWhite", base="#fff0d8", rough=0.35, emit="#ffe3bd", emit_strength=2.8)
    make_pbr("Em_Orange", base="#ff7a2a", rough=0.35, emit="#ff6a1a", emit_strength=3.0)
    make_pbr("Em_Green", base="#6cf0a0", rough=0.35, emit="#50e890", emit_strength=2.2)
    make_pbr("Em_Blue", base="#7cc8f0", rough=0.35, emit="#58b8f0", emit_strength=1.9)
    make_pbr("Em_Red", base="#ff5a4a", rough=0.35, emit="#ff3020", emit_strength=2.6)
    make_pbr("Em_White", base="#f5f7fa", rough=0.35, emit="#fff4e4", emit_strength=2.4)

    # ---- UI textures (emissive screens / atlases)
    make_pbr("UI_Cluster", base="#05080d", rough=0.16, tex="cluster_ui.png", emit_tex="cluster_ui.png",
             emit_strength=2.35, spec=0.5, use_backface=True)
    make_pbr("UI_Center", base="#05080d", rough=0.14, tex="center_ui.png", emit_tex="center_ui.png",
             emit_strength=1.85, spec=0.5, use_backface=True)
    make_pbr("UI_Climate", base="#05080d", rough=0.2, tex="climate_ui.png", emit_tex="climate_ui.png",
             emit_strength=2.0, spec=0.4, use_backface=True)
    make_pbr("UI_Switches", base="#05080d", rough=0.3, tex="switches_ui.png", emit_tex="switches_ui.png",
             emit_strength=1.75, spec=0.4, use_backface=True)
    make_pbr("UI_WheelIcons", base="#05080d", rough=0.3, tex="wheel_icons.png", emit_tex="wheel_icons.png",
             emit_strength=1.9, spec=0.4, use_backface=True)
    make_pbr("UI_Phone", base="#05080d", rough=0.12, tex="phone_ui.png", emit_tex="phone_ui.png",
             emit_strength=1.1, spec=0.5, use_backface=True)
    make_pbr("Badge_Steer", base="#0e1a28", rough=0.3, tex="steer_badge.png", emit_tex="steer_badge.png",
             emit_strength=0.42, spec=0.45, use_backface=True)
    make_pbr("Mirror_Glass", base="#2a3644", rough=0.07, tex="mirror_reflect.png", emit_tex="mirror_reflect.png",
             emit_strength=1.15, spec=0.7, use_backface=True)
    make_pbr("Label_Visor", base="#e2dccf", rough=0.72, tex="visor_label.png", spec=0.3, use_backface=True)
    # double-sided thin trims
    return MATS


# ============================================================================ small math helpers
def clamp(x, a=0.0, b=1.0):
    return a if x < a else (b if x > b else x)


def lerp(a, b, t):
    return a + (b - a) * t


def vlerp(a, b, t):
    return tuple(lerp(a[i], b[i], t) for i in range(3))


def vadd(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def vsub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def vmul(a, s):
    return (a[0] * s, a[1] * s, a[2] * s)


def vdot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def vcross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def vlen(a):
    return math.sqrt(vdot(a, a))


def vnorm(a):
    l = vlen(a)
    return (a[0] / l, a[1] / l, a[2] / l) if l > 1e-12 else (0.0, 0.0, 1.0)


def vrot(v, axis, ang):
    """Rodrigues rotate vector v about unit axis by ang (radians)."""
    c, s = math.cos(ang), math.sin(ang)
    ax = vnorm(axis)
    d = vdot(ax, v)
    cr = vcross(ax, v)
    return (v[0] * c + cr[0] * s + ax[0] * d * (1 - c),
            v[1] * c + cr[1] * s + ax[1] * d * (1 - c),
            v[2] * c + cr[2] * s + ax[2] * d * (1 - c))


def smoothstep(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def rrect_pts(hw, hh, r, nc=5, n=None):
    """CCW rounded-rectangle outline in 2D (x right, y up), starting from right edge midpoint-ish."""
    if n is not None:
        nc = n
    r = min(r, hw, hh)
    pts = []
    corners = [(hw - r, hh - r, 0), (-(hw - r), hh - r, 90), (-(hw - r), -(hh - r), 180), (hw - r, -(hh - r), 270)]
    for cx, cy, a0 in corners:
        for k in range(nc + 1):
            a = math.radians(a0 + 90.0 * k / nc)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def superellipse_pts(a, b, n=40, e=3.2):
    """CCW (x = a*cos.., y = b*sin..) rounded rectangle-ish ring with exponent e."""
    pts = []
    for k in range(n):
        t = 2 * math.pi * k / n
        c, s = math.cos(t), math.sin(t)
        x = a * (1 if c >= 0 else -1) * abs(c) ** (2.0 / e)
        y = b * (1 if s >= 0 else -1) * abs(s) ** (2.0 / e)
        pts.append((x, y))
    return pts


def frame_pts(origin, right, up, pts2d):
    return [vadd(origin, vadd(vmul(right, p[0]), vmul(up, p[1]))) for p in pts2d]


def catmull(points, per_seg=6, closed=False):
    """Catmull-Rom interpolation of a 3D point list."""
    pts = [tuple(p) for p in points]
    n = len(pts)
    out = []
    rng = range(n) if closed else range(n - 1)
    for i in rng:
        p0 = pts[(i - 1) % n] if (closed or i > 0) else pts[i]
        p1 = pts[i]
        p2 = pts[(i + 1) % n]
        p3 = pts[(i + 2) % n] if (closed or i + 2 < n) else pts[(i + 1) % n]
        for k in range(per_seg):
            t = k / per_seg
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                     + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in range(3)))
    if not closed:
        out.append(pts[-1])
    return out


# ============================================================================ text meshes
_TEXT_CACHE = {}
_FONT_FILES = {
    "bold": os.path.join(FONTS, "segoeuib.ttf"),
    "impact": os.path.join(FONTS, "impact.ttf"),
    "cn": os.path.join(FONTS, "msyhbd.ttc"),
    "cnreg": os.path.join(FONTS, "msyh.ttc"),
    "bahn": os.path.join(FONTS, "bahnschrift.ttf"),
    "arialbd": os.path.join(FONTS, "arialbd.ttf"),
}


def get_text_mesh(text, font="bold", size=0.02, spacing=1.0, extrude=0.0012, bold_offset=0.0):
    key = (text, font, size, spacing, extrude, bold_offset)
    if key in _TEXT_CACHE:
        return _TEXT_CACHE[key]
    cu = bpy.data.curves.new("_tmp_txt", "FONT")
    cu.body = text
    try:
        cu.font = bpy.data.fonts.load(_FONT_FILES[font], check_existing=True)
    except Exception:
        pass
    cu.size = size
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    cu.space_character = spacing
    cu.extrude = extrude
    cu.offset = bold_offset
    cu.resolution_u = 3
    ob = bpy.data.objects.new("_tmp_txt", cu)
    bpy.context.scene.collection.objects.link(ob)
    deps = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(deps)
    try:
        me = bpy.data.meshes.new_from_object(ev)
    except Exception:
        me = None
    verts = [tuple(v.co) for v in me.vertices] if me else []
    faces = [tuple(p.vertices) for p in me.polygons] if me else []
    # cleanup
    bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.curves.remove(cu)
    if me:
        bpy.data.meshes.remove(me)
    _TEXT_CACHE[key] = (verts, faces)
    return _TEXT_CACHE[key]


# ============================================================================ Geo builder
class Geo:
    """Collects faces for one exported mesh object."""

    def __init__(self, name, uv_scale_default=4.0):
        self.name = name
        self.dv = []       # gltf design verts
        self.v = []        # blender verts
        self.f = []        # face tuples
        self.fm = []       # material name per face
        self.fuv = []      # explicit uv list per face or None
        self.fs = []       # smooth flag per face
        self.slots = []    # material names in slot order

    def _slot(self, mat):
        if mat not in self.slots:
            self.slots.append(mat)
        return self.slots.index(mat)

    def add(self, verts, faces, mat, uvs=None, smooth=True):
        base = len(self.dv)
        for p in verts:
            self.dv.append((p[0], p[1], p[2]))
            self.v.append((p[0], -p[2], p[1]))
        si = self._slot(mat)
        for k, fc in enumerate(faces):
            self.f.append(tuple(base + i for i in fc))
            self.fm.append(si)
            self.fuv.append(uvs[k] if uvs else None)
            self.fs.append(smooth)
        return base

    # ---------------------------------------------------------------- primitives
    def quad(self, p0, p1, p2, p3, mat, uv=None, smooth=False):
        self.add([p0, p1, p2, p3], [(0, 1, 2, 3)], mat, [uv] if uv else None, smooth)

    def tri(self, p0, p1, p2, mat, uv=None, smooth=False):
        self.add([p0, p1, p2], [(0, 1, 2)], mat, [uv] if uv else None, smooth)

    def uvplane(self, p0, p1, p2, p3, mat, uv=((0, 0), (1, 0), (1, 1), (0, 1))):
        """p0 bottom-left, p1 bottom-right, p2 top-right, p3 top-left; uv per corner."""
        self.add([p0, p1, p2, p3], [(0, 1, 2, 3)], mat, [list(uv)], False)

    def sub_uv(self, x0, y0, x1, y1, W, H, margin=0.0):
        """Return uv quad for a pixel rect in a WxH atlas."""
        u0, u1 = x0 / W + margin, x1 / W - margin
        v0, v1 = y0 / H + margin, y1 / H - margin
        # image rows: PIL y=0 is top -> Blender v=1 top
        return [(u0, 1 - v0), (u1, 1 - v0), (u1, 1 - v1), (u0, 1 - v1)]

    def box(self, center, size, mat, rot=None, bevel=0.0, seg=2, smooth=None, taper=None):
        """Axis-aligned or rotated box. rot: 3x3 row-major matrix (columns = local axes) or None.
        taper: (sx_top, sz_top) scale of the +Y face (for wedge shapes)."""
        sx, sy, sz = size[0] * 0.5, size[1] * 0.5, size[2] * 0.5
        if bevel > 0:
            bm = bmesh.new()
            bmesh.ops.create_cube(bm, size=1.0)
            if taper:
                for v in bm.verts:
                    if v.co.y > 0:
                        v.co.x *= taper[0]
                        v.co.z *= taper[1]
            bmesh.ops.scale(bm, vec=(2 * sx, 2 * sy, 2 * sz), verts=bm.verts)
            if bevel > 0:
                bmesh.ops.bevel(bm, geom=list(bm.edges) + list(bm.verts), offset=min(bevel, 0.45 * min(sx, sy, sz)),
                                segments=seg, profile=0.5, affect="EDGES", clamp_overlap=True)
            bm.verts.ensure_lookup_table()
            bm.faces.ensure_lookup_table()
            vs = []
            for v in bm.verts:
                p = (v.co.x, v.co.y, v.co.z)
                if rot is not None:
                    p = (rot[0][0] * p[0] + rot[0][1] * p[1] + rot[0][2] * p[2],
                         rot[1][0] * p[0] + rot[1][1] * p[1] + rot[1][2] * p[2],
                         rot[2][0] * p[0] + rot[2][1] * p[1] + rot[2][2] * p[2])
                vs.append((center[0] + p[0], center[1] + p[1], center[2] + p[2]))
            fs = [tuple(v.index for v in f.verts) for f in bm.faces]
            bm.free()
            self.add(vs, fs, mat, smooth=(True if smooth is None else smooth))
            return
        vs = []
        for dx in (-1, 1):
            for dy in (-1, 1):
                for dz in (-1, 1):
                    tx = 1.0
                    tz = 1.0
                    if taper and dy > 0:
                        tx, tz = taper
                    p = (dx * sx * tx, dy * sy, dz * sz * tz)
                    if rot is not None:
                        p = (rot[0][0] * p[0] + rot[0][1] * p[1] + rot[0][2] * p[2],
                             rot[1][0] * p[0] + rot[1][1] * p[1] + rot[1][2] * p[2],
                             rot[2][0] * p[0] + rot[2][1] * p[1] + rot[2][2] * p[2])
                    vs.append((center[0] + p[0], center[1] + p[1], center[2] + p[2]))
        # vertex index = dx*4 + dy*2 + dz with -1 -> 0
        def vi(ix, iy, iz):
            return ix * 4 + iy * 2 + iz
        fs = [
            (vi(0, 0, 0), vi(0, 1, 0), vi(0, 1, 1), vi(0, 0, 1)),  # -X
            (vi(1, 0, 0), vi(1, 0, 1), vi(1, 1, 1), vi(1, 1, 0)),  # +X
            (vi(0, 0, 0), vi(0, 0, 1), vi(1, 0, 1), vi(1, 0, 0)),  # -Y
            (vi(0, 1, 0), vi(1, 1, 0), vi(1, 1, 1), vi(0, 1, 1)),  # +Y
            (vi(0, 0, 0), vi(1, 0, 0), vi(1, 1, 0), vi(0, 1, 0)),  # -Z
            (vi(0, 0, 1), vi(0, 1, 1), vi(1, 1, 1), vi(1, 0, 1)),  # +Z
        ]
        self.add(vs, fs, mat, smooth=(False if smooth is None else smooth))

    def rbox(self, center, size, mat, rot=None, bevel=0.006, seg=2, smooth=None, taper=None):
        self.box(center, size, mat, rot=rot, bevel=bevel, seg=seg, smooth=smooth, taper=taper)

    def cyl(self, p0, p1, r0, r1, mat, seg=16, caps=True, cap_mat=None, smooth=True, phase=0.0):
        ax = vnorm(vsub(p1, p0))
        ref = (0, 1, 0) if abs(ax[1]) < 0.9 else (1, 0, 0)
        u = vnorm(vcross(ref, ax))
        v = vcross(ax, u)
        ring0, ring1 = [], []
        for k in range(seg):
            a = 2 * math.pi * k / seg + phase
            d = vadd(vmul(u, math.cos(a)), vmul(v, math.sin(a)))
            ring0.append(vadd(p0, vmul(d, r0)))
            ring1.append(vadd(p1, vmul(d, r1)))
        fs = []
        for k in range(seg):
            k2 = (k + 1) % seg
            fs.append((k, k2, seg + k2, seg + k))
        self.add(ring0 + ring1, fs, mat, smooth=smooth)
        if caps:
            cm = cap_mat or mat
            c0 = [vadd(p0, vmul(u, r0 * math.cos(2 * math.pi * k / seg + phase))) for k in range(seg)]
            c1 = [vadd(p1, vmul(u, r1 * math.cos(2 * math.pi * k / seg + phase))) for k in range(seg)]
            # fan via centroid
            cen0 = p0
            cen1 = p1
            vv = ring0 + ring1 + [cen0, cen1]
            i0, i1 = 2 * seg, 2 * seg + 1
            f0 = [(i0, (k + 1) % seg, k) for k in range(seg)]
            f1 = [(i1, seg + k, seg + (k + 1) % seg) for k in range(seg)]
            self.add(vv, f0 + f1, cm, smooth=False)

    def disc(self, center, normal, r, mat, seg=24, up=None, uv_ring=None):
        n = vnorm(normal)
        ref = up or ((0, 1, 0) if abs(n[1]) < 0.9 else (1, 0, 0))
        u = vnorm(vsub(ref, vmul(n, vdot(ref, n))))
        v = vcross(n, u)
        pts = [vadd(center, vadd(vmul(u, r * math.cos(2 * math.pi * k / seg)), vmul(v, r * math.sin(2 * math.pi * k / seg)))) for k in range(seg)]
        fs = [(0, k + 1, (k + 1) % seg + 1) for k in range(seg - 1)]
        self.add([center] + pts, fs, mat, smooth=False)

    def loft(self, rings, mat, closed=True, caps=(False, False), smooth=True, mat_caps=None):
        n = len(rings[0])
        verts = [p for r in rings for p in r]
        fs = []
        for i in range(len(rings) - 1):
            for k in range(n if closed else n - 1):
                a = i * n + k
                b = i * n + (k + 1) % n
                c = (i + 1) * n + (k + 1) % n
                d = (i + 1) * n + k
                fs.append((a, b, c, d))
        self.add(verts, fs, mat, smooth=smooth)
        cm = mat_caps or mat
        if caps[0]:
            ring = rings[0]
            c = tuple(sum(p[j] for p in ring) / n for j in range(3))
            idx0 = len(self.dv)
            self.add([c] + list(ring), [(0, (k + 1) % n + 1, k + 1) for k in range(n)], cm, smooth=False)
        if caps[1]:
            ring = rings[-1]
            c = tuple(sum(p[j] for p in ring) / n for j in range(3))
            self.add([c] + list(ring), [(0, k + 1, (k + 1) % n + 1) for k in range(n)], cm, smooth=False)

    def tube(self, path, radii, mat, seg=10, caps=True, closed=False, smooth=True, uv_flat=False):
        """Sweep circular cross-section along path. radii: float or list."""
        pts = [tuple(p) for p in path]
        n = len(pts)
        if not isinstance(radii, (list, tuple)):
            radii = [radii] * n
        tans = []
        for i in range(n):
            if closed:
                t = vsub(pts[(i + 1) % n], pts[(i - 1) % n])
            elif i == 0:
                t = vsub(pts[1], pts[0])
            elif i == n - 1:
                t = vsub(pts[-1], pts[-2])
            else:
                t = vsub(pts[i + 1], pts[i - 1])
            tans.append(vnorm(t))
        # rotation-minimising frames
        ref = (0, 0, 1) if abs(tans[0][2]) < 0.9 else (0, 1, 0)
        nrm = vnorm(vcross(tans[0], ref))
        frames = []
        for i in range(n):
            if i > 0:
                nrm = vsub(nrm, vmul(tans[i], vdot(nrm, tans[i])))
                if vlen(nrm) < 1e-6:
                    nrm = vcross(tans[i], (0, 1, 0))
                nrm = vnorm(nrm)
            b = vcross(tans[i], nrm)
            frames.append((nrm, b))
        rings = []
        for i in range(n):
            nrm, b = frames[i]
            ring = []
            for k in range(seg):
                a = 2 * math.pi * k / seg
                ring.append(vadd(pts[i], vadd(vmul(nrm, radii[i] * math.cos(a)), vmul(b, radii[i] * math.sin(a)))))
            rings.append(ring)
        if closed:
            rings.append(rings[0])
        self.loft(rings, mat, closed=True, caps=(caps and not closed, caps and not closed), smooth=smooth)

    def grid(self, pts, mat, smooth=True, close_u=False):
        """pts: 2D list [u][v] of 3D points."""
        nu, nv = len(pts), len(pts[0])
        verts = [pts[i][j] for i in range(nu) for j in range(nv)]
        fs = []
        ru = nu if close_u else nu - 1
        for i in range(ru):
            i2 = (i + 1) % nu
            for j in range(nv - 1):
                fs.append((i * nv + j, i2 * nv + j, i2 * nv + j + 1, i * nv + j + 1))
        self.add(verts, fs, mat, smooth=smooth)

    def text(self, text, origin, right, up, mat, size=0.02, font="bold", spacing=1.0,
             extrude=0.0012, normal=None, bold_offset=0.0, align=(0, 0)):
        """Extruded 3D lettering. origin is the centre of the text block; right/up unit axes."""
        verts, faces = get_text_mesh(text, font=font, size=size, spacing=spacing, extrude=extrude, bold_offset=bold_offset)
        if not verts:
            return
        r = vnorm(right)
        u = vnorm(up)
        n = vnorm(normal) if normal else vnorm(vcross(r, u))
        # recenter: text mesh is centred in x, y by Blender align; z spans -extrude..+extrude
        dv = []
        for (x, y, z) in verts:
            dv.append((origin[0] + r[0] * x + u[0] * y + n[0] * (z + extrude),
                       origin[1] + r[1] * x + u[1] * y + n[1] * (z + extrude),
                       origin[2] + r[2] * x + u[2] * y + n[2] * (z + extrude)))
        # ensure winding faces +normal: test first polygon
        if faces:
            f0 = faces[0]
            a, b, c = dv[f0[0]], dv[f0[1]], dv[f0[2]]
            if vdot(vcross(vsub(b, a), vsub(c, a)), n) < 0:
                faces = [tuple(reversed(f)) for f in faces]
        self.add(dv, faces, mat, smooth=False)

    # ---------------------------------------------------------------- finalize
    def face_uv_auto(self, p, n, mat):
        sc = MATS[mat]["uv_scale"] if mat in MATS else 4.0
        ax = max(range(3), key=lambda i: abs(n[i]))
        if ax == 0:
            return (p[2] * sc, p[1] * sc)
        if ax == 1:
            return (p[0] * sc, p[2] * sc)
        return (p[0] * sc, p[1] * sc)

    def to_object(self, collection, pivot=None):
        """Create the Blender object. pivot: optional glTF-space pivot; mesh data is re-based so
        the object's origin sits on the pivot (modules keep natural assembly pivots)."""
        me = bpy.data.meshes.new(self.name)
        if pivot is not None:
            pv = (pivot[0], -pivot[2], pivot[1])  # gltf -> blender
            local_v = [(v[0] - pv[0], v[1] - pv[1], v[2] - pv[2]) for v in self.v]
        else:
            local_v = self.v
        me.from_pydata(local_v, [], self.f)
        me.update()
        for mname in self.slots:
            me.materials.append(bpy.data.materials[mname])
        uvl = me.uv_layers.new(name="UVMap")
        # per-loop uv
        li = 0
        for fi, poly in enumerate(me.polygons):
            poly.material_index = self.fm[fi]
            poly.use_smooth = bool(self.fs[fi])
            vi = list(poly.vertices)
            n = None
            if self.fuv[fi] is None:
                # Newell normal in design space
                n = [0.0, 0.0, 0.0]
                for a in range(len(vi)):
                    p = self.dv[vi[a]]
                    q = self.dv[vi[(a + 1) % len(vi)]]
                    n[0] += (p[1] - q[1]) * (p[2] + q[2])
                    n[1] += (p[2] - q[2]) * (p[0] + q[0])
                    n[2] += (p[0] - q[0]) * (p[1] + q[1])
            mname = self.slots[self.fm[fi]]
            for a, v_idx in enumerate(vi):
                if self.fuv[fi] is not None:
                    uv = self.fuv[fi][a]
                else:
                    uv = self.face_uv_auto(self.dv[v_idx], n, mname)
                uvl.data[li].uv = uv
                li += 1
        me.validate(verbose=False)
        me.update()
        ob = bpy.data.objects.new(self.name, me)
        if pivot is not None:
            ob.location = (pivot[0], -pivot[2], pivot[1])
        collection.objects.link(ob)
        return ob


# ============================================================================ stitch / trim helpers
def polyline_param(pts):
    """Return dense-ish list of (point, cumulative length) for a polyline."""
    cum = [0.0]
    for i in range(1, len(pts)):
        cum.append(cum[-1] + vlen(vsub(pts[i], pts[i - 1])))
    return cum


def polyline_at(pts, cum, s):
    s = clamp(s, 0.0, cum[-1])
    lo, hi = 0, len(cum) - 1
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if cum[mid] <= s:
            lo = mid
        else:
            hi = mid
    seg = cum[hi] - cum[lo]
    t = 0.0 if seg < 1e-9 else (s - cum[lo]) / seg
    return vlerp(pts[lo], pts[hi], t)


def stitch_polyline(g, pts, mat="Thread_Cream", radius=0.0016, dash=0.011, gap=0.007, seg=5, lift=0.0012, normal=None):
    """Dashed saddle stitches along a polyline (points lie on the surface)."""
    if len(pts) < 2:
        return
    cum = polyline_param(pts)
    total = cum[-1]
    s = dash * 0.4
    while s + dash <= total + 1e-6:
        p0 = polyline_at(pts, cum, s)
        pm = polyline_at(pts, cum, s + dash * 0.5)
        p1 = polyline_at(pts, cum, s + dash)
        if normal is not None:
            off = vmul(vnorm(normal), lift)
            # normal may be callable
        else:
            off = (0, 0, 0)
        if normal is not None and callable(normal):
            off0 = vmul(vnorm(normal(p0)), lift)
            offm = vmul(vnorm(normal(pm)), lift)
            off1 = vmul(vnorm(normal(p1)), lift)
            g.tube([vadd(p0, off0), vadd(pm, offm), vadd(p1, off1)], radius, mat, seg=seg, caps=True)
        else:
            g.tube([vadd(p0, off), vadd(pm, off), vadd(p1, off)], radius, mat, seg=seg, caps=True)
        s += dash + gap


def decal(g, center, right, up, w, h, mat, uv=None):
    """Textured quad, p0 bottom-left (u=0,v=0) ... text reads along +right, up along +up."""
    r = vnorm(right)
    u = vnorm(up)
    p0 = vadd(center, vadd(vmul(r, -w * 0.5), vmul(u, -h * 0.5)))
    p1 = vadd(center, vadd(vmul(r, w * 0.5), vmul(u, -h * 0.5)))
    p2 = vadd(center, vadd(vmul(r, w * 0.5), vmul(u, h * 0.5)))
    p3 = vadd(center, vadd(vmul(r, -w * 0.5), vmul(u, h * 0.5)))
    g.uvplane(p0, p1, p2, p3, mat, uv or ((0, 0), (1, 0), (1, 1), (0, 1)))


def torus_ring(g, center, ax_u, ax_v, ax_n, R, r_minor, mat, seg_major=32, seg_minor=8, arc=(0.0, 2 * math.pi), uvscale=1.0):
    """Torus-like ring in the plane spanned by ax_u/ax_v, tube circular radius r_minor."""
    a0, a1 = arc
    full = abs((a1 - a0) - 2 * math.pi) < 1e-6
    nmaj = seg_major if full else seg_major + 1
    rings = []
    for i in range(nmaj):
        a = a0 + (a1 - a0) * (i / seg_major)
        radial = vadd(vmul(ax_u, math.cos(a)), vmul(ax_v, math.sin(a)))
        c = vadd(center, vmul(radial, R))
        ring = []
        for k in range(seg_minor):
            b = 2 * math.pi * k / seg_minor
            ring.append(vadd(c, vadd(vmul(radial, r_minor * math.cos(b)), vmul(ax_n, r_minor * math.sin(b)))))
        rings.append(ring)
    if full:
        rings.append(rings[0])
        g.loft(rings, mat, closed=True, caps=(False, False), smooth=True)
    else:
        g.loft(rings, mat, closed=True, caps=(True, True), smooth=True)


# ============================================================================ sweep helpers for parts
def sweep_profile(g, path, tangents, profile_fn, mat, closed_path=False, smooth=True, caps=True, up_hint=(0, 1, 0)):
    """Sweep a 2D profile around a path. profile_fn(i, t, tangent, nrm, binorm) -> list of 2D points (u,v)."""
    n = len(path)
    pts = [tuple(p) for p in path]
    rings = []
    prev_n = None
    for i in range(n):
        if closed_path:
            t = vsub(pts[(i + 1) % n], pts[(i - 1) % n])
        elif i == 0:
            t = vsub(pts[1], pts[0])
        elif i == n - 1:
            t = vsub(pts[-1], pts[-2])
        else:
            t = vsub(pts[i + 1], pts[i - 1])
        t = vnorm(t)
        if prev_n is None:
            ref = up_hint
            nn = vsub(ref, vmul(t, vdot(ref, t)))
            if vlen(nn) < 1e-5:
                nn = vcross(t, (1, 0, 0))
            nn = vnorm(nn)
        else:
            nn = vsub(prev_n, vmul(t, vdot(prev_n, t)))
            if vlen(nn) < 1e-5:
                nn = vcross(t, (1, 0, 0))
            nn = vnorm(nn)
        prev_n = nn
        bb = vcross(t, nn)
        prof = profile_fn(i, i / max(1, n - 1), t, nn, bb)
        rings.append([vadd(pts[i], vadd(vmul(nn, p[1]), vmul(bb, p[0]))) for p in prof])
    if closed_path:
        rings.append(rings[0])
    g.loft(rings, mat, closed=True, caps=(caps and not closed_path, caps and not closed_path), smooth=smooth)
