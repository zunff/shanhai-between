"""
wh_core.py — mesh builder, primitives and material library for the Fengqiao wheelhouse.
Blender 4.5 LTS.  All modelling is done in Blender coordinates (Z up, bow = -Y, port = +X);
the default glTF exporter converts to Y-up (bow = +Z, port = +X, up = +Y).
"""
import bpy
import bmesh
import math
import random
import os
from math import pi, sin, cos, radians, sqrt, atan2, hypot
from mathutils import Vector, Matrix, Euler
from mathutils.geometry import tessellate_polygon

HERE = os.path.dirname(os.path.abspath(__file__))
TEX_DIR = os.path.join(HERE, "textures")

MATS = {}
MAT_UVK = {}


def srgb(c):
    """sRGB triple (0..255 or 0..1) -> linear RGBA tuple."""
    def f(x):
        x = x / 255.0 if x > 1.0 else x
        return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4
    return (f(c[0]), f(c[1]), f(c[2]), 1.0)


# name: tex (basecolor), emis_tex, color/emis (sRGB 0..255), rough, metal, coat, coat_rough, emis_strength, alpha, uv_k, unit
MAT_SPECS = {
    # ---- woods (CC0: Poly Haven, graded in process_cc0.py; normal maps included) --------------------
    "WH_Teak":         dict(tex="cc0_teak.jpg", normal="cc0_teak_n.jpg", rough=0.42, coat=0.25, coat_rough=0.18, uv_k=0.60),
    "WH_Walnut":       dict(tex="cc0_walnut.jpg", normal="cc0_walnut_n.jpg", rough=0.40, coat=0.28, coat_rough=0.16, uv_k=0.55),
    "WH_Mahogany":     dict(tex="cc0_mahogany.jpg", normal="cc0_mahogany_n.jpg", rough=0.28, coat=0.50, coat_rough=0.09, uv_k=0.66),
    "WH_MahoganyMatte": dict(tex="cc0_mahogany.jpg", normal="cc0_mahogany_n.jpg", rough=0.45, coat=0.16, coat_rough=0.22, uv_k=0.66),
    "WH_LacquerRed":   dict(tex="wood_lacquer.jpg", rough=0.22, coat=0.62, coat_rough=0.07, uv_k=0.60),
    "WH_FloorWood":    dict(tex="cc0_deck.jpg", normal="cc0_deck_n.jpg", rough=0.46, coat=0.24, coat_rough=0.20, uv_k=0.55),
    "WH_CreamFabric":  dict(tex="cc0_linen_cream.jpg", rough=0.88, uv_k=1.8),
    "WH_Brocade":      dict(tex="brocade_gold.jpg", rough=0.68, uv_k=1.30),
    "WH_Carpet":       dict(tex="carpet_red.jpg", rough=0.92, uv_k=1.0),
    "WH_DeskPad":      dict(tex="desk_green.jpg", rough=0.55, coat=0.12, uv_k=1.0, unit=True),
    "WH_CrimsonJacquard": dict(tex="cc0_crimson_jacquard.jpg", rough=0.62, coat=0.10, coat_rough=0.3, uv_k=1.6),
    "WH_LeatherBrown": dict(tex="cc0_leather.jpg", rough=0.52, coat=0.15, coat_rough=0.25, uv_k=1.8),
    # ---- metals (CC0: ambientCG Metal009 / Metal001 recoloured to brass; normal maps included) -------
    "WH_Brass":        dict(tex="cc0_brass_brushed.jpg", normal="cc0_brass_n.jpg", metal=1.0, rough=0.24, uv_k=3.0),
    "WH_BrassBright":  dict(tex="cc0_brass_brushed.jpg", normal="cc0_brass_n.jpg", metal=1.0, rough=0.15, uv_k=3.0),
    "WH_BrassAged":    dict(tex="cc0_brass_aged.jpg", normal="cc0_brass_n.jpg", metal=1.0, rough=0.36, uv_k=3.0),
    "WH_BrassDark":    dict(color=(92, 64, 32), metal=0.95, rough=0.42, uv_k=1.0),
    "WH_IronDark":     dict(color=(44, 40, 36), metal=0.85, rough=0.48, uv_k=1.0),
    # ---- lacquer / glass / lights ------------------------------------------------------
    "WH_BlackLacquer": dict(color=(22, 18, 16), rough=0.16, coat=0.85, coat_rough=0.04, uv_k=1.0),
    "WH_Glass":        dict(color=(196, 220, 226), rough=0.035, alpha=0.14, spec=0.9, metal=0.0, uv_k=1.0),
    "WH_LanternSilk":  dict(tex="lantern_silk.png", emis_tex="lantern_silk.png", emis_strength=1.30, rough=0.55, uv_k=1.0, unit=True),
    "WH_LanternSilkBow": dict(tex="lantern_silk.png", emis_tex="lantern_silk.png", emis_strength=2.3, rough=0.55, uv_k=1.0, unit=True),
    "WH_LampGlow":     dict(color=(255, 204, 144), emis=(255, 176, 102), emis_strength=1.75, rough=0.35, uv_k=1.0),
    "WH_Flame":        dict(color=(255, 176, 92), emis=(255, 128, 46), emis_strength=2.2, rough=0.3, uv_k=1.0),
    "WH_RedGlow":      dict(color=(255, 110, 60), emis=(255, 74, 26), emis_strength=5.0, rough=0.4, uv_k=1.0),
    # ---- emissive dials / printed things (unit UV) -------------------------------------
    "WH_DialCompass":  dict(tex="compass_face.png", emis_tex="compass_face.png", emis_strength=1.45, rough=0.32, unit=True),
    "WH_DialTelegraph": dict(tex="telegraph_face.png", emis_tex="telegraph_face.png", emis_strength=1.25, rough=0.28, unit=True),
    "WH_DialClock":    dict(tex="clock_face.png", emis_tex="clock_face.png", emis_strength=0.75, rough=0.34, unit=True),
    "WH_DialGauge":    dict(tex="gauge_face.png", emis_tex="gauge_face.png", emis_strength=0.95, rough=0.3, unit=True),
    "WH_DialOil":      dict(tex="gauge_oil.png", emis_tex="gauge_oil.png", emis_strength=0.95, rough=0.3, unit=True),
    "WH_HubBadge":     dict(tex="hub_badge.png", rough=0.28, metal=0.9, unit=True),
    "WH_MakerPlate":   dict(tex="maker_plate.png", rough=0.26, metal=0.9, unit=True),
    "WH_PlaqueFengqiao": dict(tex="plaque_fengqiao.png", rough=0.26, coat=0.6, coat_rough=0.08, unit=True),
    "WH_PlaquePoem":   dict(tex="plaque_poem.png", rough=0.26, coat=0.6, coat_rough=0.08, unit=True),
    "WH_Chart":        dict(tex="chart.png", rough=0.86, unit=True),
    "WH_LogCover":     dict(tex="log_cover.jpg", rough=0.62, coat=0.15, unit=True),
    # ---- misc -------------------------------------------------------------------------
    "WH_Celadon":      dict(color=(128, 174, 152), rough=0.10, coat=0.75, coat_rough=0.03, uv_k=1.0),
    "WH_CeladonDeep":  dict(color=(78, 132, 114), rough=0.10, coat=0.75, coat_rough=0.03, uv_k=1.0),
    "WH_Porcelain":    dict(color=(238, 228, 206), rough=0.14, coat=0.6, coat_rough=0.04, uv_k=1.0),
    "WH_Enamel":       dict(color=(236, 228, 212), rough=0.16, coat=0.65, coat_rough=0.04, uv_k=1.0),
    "WH_EnamelBlue":   dict(color=(26, 46, 82), rough=0.2, coat=0.55, coat_rough=0.05, uv_k=1.0),
    "WH_LeatherRed":   dict(color=(112, 26, 20), rough=0.56, coat=0.16, uv_k=1.0),
    "WH_LeatherBrown": dict(color=(70, 38, 20), rough=0.55, coat=0.16, uv_k=1.0),
    "WH_LeatherBlack": dict(color=(24, 20, 18), rough=0.46, coat=0.2, uv_k=1.0),
    "WH_Paper":        dict(color=(226, 206, 168), rough=0.86, uv_k=1.0),
    "WH_PaperEdge":    dict(color=(204, 184, 144), rough=0.9, uv_k=1.0),
    "WH_Rope":         dict(color=(168, 132, 78), rough=0.9, uv_k=1.0),
    "WH_Straw":        dict(tex="cc0_teak.jpg", rough=0.82, uv_k=2.2),
    "WH_RopeRed":      dict(color=(146, 26, 18), rough=0.82, uv_k=1.0),
    "WH_GoldThread":   dict(color=(214, 166, 82), metal=0.75, rough=0.38, uv_k=1.0),
    "WH_PlantGreen":   dict(color=(38, 82, 34), rough=0.46, coat=0.12, uv_k=1.0),
    "WH_LeafLight":    dict(color=(78, 122, 46), rough=0.52, uv_k=1.0),
    "WH_Plum":         dict(color=(214, 62, 78), rough=0.42, emis=(255, 70, 90), emis_strength=0.22, uv_k=1.0),
    "WH_PlumLight":    dict(color=(244, 148, 156), rough=0.45, emis=(255, 150, 150), emis_strength=0.18, uv_k=1.0),
    "WH_Branch":       dict(color=(56, 36, 24), rough=0.72, uv_k=1.0),
    "WH_Tarp":         dict(color=(86, 66, 44), rough=0.80, uv_k=1.0),
    "WH_Mustard":      dict(color=(166, 122, 38), rough=0.72, uv_k=1.0),
    "WH_Navy":         dict(color=(24, 36, 58), rough=0.76, uv_k=1.0),
    "WH_WhiteCloth":   dict(color=(224, 216, 198), rough=0.82, uv_k=1.0),
    "WH_LifeRed":      dict(color=(156, 34, 26), rough=0.5, coat=0.15, uv_k=1.0),
    "WH_LifeWhite":    dict(color=(232, 224, 206), rough=0.5, coat=0.15, uv_k=1.0),
    "WH_Soot":         dict(color=(18, 15, 13), rough=0.85, uv_k=1.0),
    "WH_Tea":          dict(color=(74, 34, 10), rough=0.08, coat=0.6, coat_rough=0.03, uv_k=1.0),
    "WH_Pencil":       dict(color=(198, 150, 46), rough=0.42, coat=0.35, coat_rough=0.2, uv_k=1.0),
    "WH_Wax":          dict(color=(236, 220, 180), rough=0.5, uv_k=1.0),
    "WH_Slate":        dict(color=(52, 56, 62), rough=0.6, uv_k=0.6, tex="wood_floor.jpg"),
    "WH_Stone":        dict(color=(142, 136, 122), rough=0.86, uv_k=1.0),
    "WH_CeramicBrown": dict(color=(84, 46, 26), rough=0.36, coat=0.35, uv_k=1.0),
}


def build_materials():
    MATS.clear(); MAT_UVK.clear()
    for name, sp in MAT_SPECS.items():
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        mat.use_backface_culling = False
        nt = mat.node_tree
        bsdf = nt.nodes.get("Principled BSDF")
        if bsdf is None:
            bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
            out = nt.nodes.get("Material Output") or nt.nodes.new("ShaderNodeOutputMaterial")
            nt.links.new(bsdf.outputs[0], out.inputs[0])

        def setin(key, val):
            s = bsdf.inputs.get(key)
            if s is not None:
                try:
                    s.default_value = val
                    return True
                except Exception:
                    pass
            return False

        col = srgb(sp["color"]) if "color" in sp else (0.8, 0.8, 0.8, 1.0)
        setin("Base Color", col)
        setin("Roughness", float(sp.get("rough", 0.5)))
        setin("Metallic", float(sp.get("metal", 0.0)))
        setin("IOR", 1.5)
        setin("Specular IOR Level", float(sp.get("spec", 0.5)))
        if sp.get("coat", 0) > 0:
            setin("Coat Weight", float(sp["coat"]))
            setin("Coat Roughness", float(sp.get("coat_rough", 0.1)))
            setin("Coat IOR", 1.5)
        if sp.get("alpha", 1.0) < 1.0:
            setin("Alpha", float(sp["alpha"]))
            try:
                mat.blend_method = 'BLEND'
            except Exception:
                pass
            try:
                mat.surface_render_method = 'BLENDED'
            except Exception:
                pass
            try:
                mat.show_transparent_back = False
            except Exception:
                pass
        # base colour texture
        tex_node = None
        if sp.get("tex"):
            p = os.path.join(TEX_DIR, sp["tex"])
            if not os.path.exists(p):
                raise RuntimeError("missing texture: " + p + " (run gen_textures.py first)")
            img = bpy.data.images.load(p, check_existing=True)
            tex_node = nt.nodes.new("ShaderNodeTexImage")
            tex_node.image = img
            tex_node.location = (-420, 260)
            tex_node.label = sp["tex"]
            nt.links.new(tex_node.outputs["Color"], bsdf.inputs["Base Color"])
        # optional tangent-space normal map (glTF normalTexture)
        if sp.get("normal"):
            pn = os.path.join(TEX_DIR, sp["normal"])
            if os.path.exists(pn):
                nimg = bpy.data.images.load(pn, check_existing=True)
                try:
                    nimg.colorspace_settings.name = 'Non-Color'
                except Exception:
                    pass
                ntex = nt.nodes.new("ShaderNodeTexImage")
                ntex.image = nimg
                ntex.location = (-740, -380)
                ntex.label = sp["normal"]
                nmap = nt.nodes.new("ShaderNodeNormalMap")
                nmap.location = (-420, -380)
                nmap.inputs["Strength"].default_value = float(sp.get("normal_strength", 0.85))
                nt.links.new(ntex.outputs["Color"], nmap.inputs["Color"])
                nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
        # emission
        est = float(sp.get("emis_strength", 0.0))
        if est > 0:
            if sp.get("emis_tex"):
                p = os.path.join(TEX_DIR, sp["emis_tex"])
                img = bpy.data.images.load(p, check_existing=True)
                if tex_node is not None and sp.get("emis_tex") == sp.get("tex"):
                    enode = tex_node
                else:
                    enode = nt.nodes.new("ShaderNodeTexImage")
                    enode.image = img
                    enode.location = (-420, -80)
                nt.links.new(enode.outputs["Color"], bsdf.inputs["Emission Color"])
            elif sp.get("emis"):
                setin("Emission Color", srgb(sp["emis"]))
            else:
                setin("Emission Color", col)
            setin("Emission Strength", est)
        MATS[name] = mat
        MAT_UVK[name] = float(sp.get("uv_k", 1.0))
        mat.diffuse_color = col
    return MATS


# ------------------------------------------------------------------ frames ----
def frame_facing(origin, toward, up=(0, 0, 1)):
    """Right-handed frame (origin, u, v, w): w points toward the viewer, u is viewer's right, v is up."""
    w = Vector(toward).normalized()
    v = Vector(up)
    v = (v - w * v.dot(w))
    if v.length < 1e-6:
        v = Vector((1, 0, 0)); v = (v - w * v.dot(w))
    v.normalize()
    u = v.cross(w).normalized()
    return (Vector(origin), u, v, w)


def axis_basis(axis):
    a = Vector(axis).normalized()
    ref = Vector((0, 0, 1)) if abs(a.z) < 0.9 else Vector((1, 0, 0))
    e1 = a.cross(ref).normalized()
    e2 = a.cross(e1).normalized()
    return a, e1, e2


def rot_matrix(rot):
    if rot is None:
        return Matrix.Identity(4)
    if isinstance(rot, Matrix):
        return rot.to_4x4()
    if len(rot) == 4 and hasattr(rot[0], "__len__"):
        return Matrix(rot)
    rx, ry, rz = rot
    return Euler((radians(rx), radians(ry), radians(rz)), 'XYZ').to_matrix().to_4x4()


def catmull(points, per_seg=6, closed=False):
    P = [Vector(p) for p in points]
    out = []
    n = len(P)
    segs = n if closed else n - 1
    for i in range(segs):
        p0 = P[(i - 1) % n] if (closed or i > 0) else P[0] * 2 - P[1]
        p1 = P[i % n]; p2 = P[(i + 1) % n]
        p3 = P[(i + 2) % n] if (closed or i + 2 < n) else P[-1] * 2 - P[-2]
        for s in range(per_seg):
            t = s / per_seg; t2 = t * t; t3 = t2 * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    if not closed:
        out.append(P[-1])
    return out


# ------------------------------------------------------------------ builder ----
class Builder:
    def __init__(self, name, collection, seed=1):
        self.name = name
        self.collection = collection
        self.verts = []
        self.faces = []
        self.fmat = []
        self.fuv = []
        self.fsmooth = []
        self.rng = random.Random(seed)
        self.obj = None
        self.tri_est = 0

    # -- raw add ---------------------------------------------------------------
    def add(self, verts, faces, mat, uvs=None, smooth=True, unit_uv=False, uv_k=None, uv_off=None):
        off = len(self.verts)
        vs = [Vector(v) for v in verts]
        self.verts.extend(vs)
        k = 1.0 if unit_uv else (MAT_UVK.get(mat, 1.0) if uv_k is None else uv_k)
        if uvs is None:
            uvs = [[(0.0, 0.0)] * len(f) for f in faces]
        if unit_uv:
            ox = oy = 0.0
        elif uv_off is not None:
            ox, oy = uv_off
        else:
            ox, oy = self.rng.random() * 7.0, self.rng.random() * 7.0
        for f, uv in zip(faces, uvs):
            self.faces.append(tuple(int(i) + off for i in f))
            self.fmat.append(mat)
            self.fsmooth.append(bool(smooth))
            self.fuv.append([(u * k + ox, v * k + oy) for (u, v) in uv])
            self.tri_est += max(0, len(f) - 2)

    def _planar_uv(self, pts, normal, grain_axis=None):
        ax = max(range(3), key=lambda i: abs(normal[i]))
        others = [i for i in range(3) if i != ax]
        a, b = others
        if grain_axis is not None and grain_axis != ax:
            ua, va = grain_axis, (b if a == grain_axis else a)
        else:
            ea = max(p[a] for p in pts) - min(p[a] for p in pts)
            eb = max(p[b] for p in pts) - min(p[b] for p in pts)
            ua, va = (a, b) if ea >= eb else (b, a)
        return [(p[ua], p[va]) for p in pts]

    # -- quads / discs ---------------------------------------------------------
    def quad(self, p0, p1, p2, p3, mat, uvs=None, smooth=False, unit_uv=False, uv_k=None):
        pts = [Vector(p0), Vector(p1), Vector(p2), Vector(p3)]
        if uvs is None:
            n = (pts[1] - pts[0]).cross(pts[3] - pts[0])
            uvs = self._planar_uv(pts, n)
        self.add(pts, [[0, 1, 2, 3]], mat, [uvs], smooth=smooth, unit_uv=unit_uv, uv_k=uv_k)

    def panel(self, origin, u, v, mat, w=1.0, h=1.0, uv_rect=(0, 0, 1, 1), corner=0.0):
        """Unit-UV textured rectangle; origin = lower-left corner, u/v unit vectors."""
        o = Vector(origin); u = Vector(u); v = Vector(v)
        u0, v0, u1, v1 = uv_rect
        if corner > 0:
            # rounded rectangle via fan
            rr = min(corner, w * 0.45, h * 0.45)
            pts = []; uv = []
            for cx, cy, a0 in ((w - rr, rr, -90), (w - rr, h - rr, 0), (rr, h - rr, 90), (rr, rr, 180)):
                for k in range(5):
                    a = radians(a0 + 90 * k / 4.0)
                    px = cx + rr * cos(a); py = cy + rr * sin(a)
                    pts.append(o + u * px + v * py)
                    uv.append((u0 + (u1 - u0) * px / w, v0 + (v1 - v0) * py / h))
            verts = pts + [o + u * (w / 2) + v * (h / 2)]
            uv += [(u0 + (u1 - u0) * 0.5, v0 + (v1 - v0) * 0.5)]
            c = len(pts)
            faces = [[c, j, (j + 1) % c] for j in range(c)]
            fuv = [[uv[c], uv[j], uv[(j + 1) % c]] for j in range(c)]
            self.add(verts, faces, mat, fuv, unit_uv=True, smooth=False)
        else:
            self.quad(o, o + u * w, o + u * w + v * h, o + v * h, mat,
                      uvs=[(u0, v0), (u1, v0), (u1, v1), (u0, v1)], unit_uv=True)

    def disc(self, center, u, v, radius, mat, seg=36, uv_rect=(0, 0, 1, 1), smooth=False, uv_center=(0.5, 0.5), uv_radius=0.5, inner=0.0):
        """Fan disc facing w = u x v. UV: circle mapped into uv_rect."""
        c = Vector(center); u = Vector(u); v = Vector(v)
        u0, v0, u1, v1 = uv_rect
        cu, cv = uv_center; ru, rv = uv_radius * (u1 - u0), uv_radius * (v1 - v0)

        def uvp(px, py):
            return (cu + ru * px / radius, cv + rv * py / radius)
        verts = [c]
        uvs = [uvp(0, 0)]
        for j in range(seg):
            a = 2 * pi * j / seg
            verts.append(c + (u * cos(a) + v * sin(a)) * radius)
            uvs.append(uvp(radius * cos(a), radius * sin(a)))
        faces = []; fuv = []
        for j in range(seg):
            a = 1 + j; b = 1 + (j + 1) % seg
            faces.append([0, a, b]); fuv.append([uvs[0], uvs[a], uvs[b]])
        self.add(verts, faces, mat, fuv, unit_uv=True, smooth=smooth)

    # -- boxes -----------------------------------------------------------------
    def box(self, center, size, mat, bevel=0.0, rot=None, grain=None, smooth=False, uv_k=None, unit_uv=False):
        sx, sy, sz = size
        hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
        b = min(max(bevel, 0.0), hx * 0.45, hy * 0.45, hz * 0.45)
        M = Matrix.Translation(Vector(center)) @ rot_matrix(rot)
        grain_idx = None
        if grain in ("x", "y", "z"):
            grain_idx = "xyz".index(grain)
        faces_l = []
        if b <= 1e-6:
            local = []
            for k in (0, 1):
                for j in (0, 1):
                    for i in (0, 1):
                        local.append(Vector(((i * 2 - 1) * hx, (j * 2 - 1) * hy, (k * 2 - 1) * hz)))
            def ix(i, j, k):
                return i + 2 * j + 4 * k
            faces_l = [
                [ix(0, 0, 0), ix(0, 1, 0), ix(0, 1, 1), ix(0, 0, 1)],
                [ix(1, 0, 0), ix(1, 0, 1), ix(1, 1, 1), ix(1, 1, 0)],
                [ix(0, 0, 0), ix(0, 0, 1), ix(1, 0, 1), ix(1, 0, 0)],
                [ix(0, 1, 0), ix(1, 1, 0), ix(1, 1, 1), ix(0, 1, 1)],
                [ix(0, 0, 0), ix(1, 0, 0), ix(1, 1, 0), ix(0, 1, 0)],
                [ix(0, 0, 1), ix(0, 1, 1), ix(1, 1, 1), ix(1, 0, 1)],
            ]
        else:
            local = []
            for k in (0, 1):
                for j in (0, 1):
                    for i in (0, 1):
                        si, sj, sk = (i * 2 - 1), (j * 2 - 1), (k * 2 - 1)
                        local.append(Vector((si * hx, sj * (hy - b), sk * (hz - b))))
                        local.append(Vector((si * (hx - b), sj * hy, sk * (hz - b))))
                        local.append(Vector((si * (hx - b), sj * (hy - b), sk * hz)))
            def ix(i, j, k, t):
                return ((i * 2 + j) * 2 + k) * 3 + t
            for i in (0, 1):
                faces_l.append([ix(i, 0, 0, 0), ix(i, 1, 0, 0), ix(i, 1, 1, 0), ix(i, 0, 1, 0)])
            for j in (0, 1):
                faces_l.append([ix(0, j, 0, 1), ix(1, j, 0, 1), ix(1, j, 1, 1), ix(0, j, 1, 1)])
            for k in (0, 1):
                faces_l.append([ix(0, 0, k, 2), ix(1, 0, k, 2), ix(1, 1, k, 2), ix(0, 1, k, 2)])
            for j in (0, 1):
                for k in (0, 1):
                    faces_l.append([ix(0, j, k, 1), ix(1, j, k, 1), ix(1, j, k, 2), ix(0, j, k, 2)])
            for i in (0, 1):
                for k in (0, 1):
                    faces_l.append([ix(i, 0, k, 0), ix(i, 1, k, 0), ix(i, 1, k, 2), ix(i, 0, k, 2)])
            for i in (0, 1):
                for j in (0, 1):
                    faces_l.append([ix(i, j, 0, 0), ix(i, j, 1, 0), ix(i, j, 1, 1), ix(i, j, 0, 1)])
            for i in (0, 1):
                for j in (0, 1):
                    for k in (0, 1):
                        faces_l.append([ix(i, j, k, 0), ix(i, j, k, 1), ix(i, j, k, 2)])
        world = [M @ p for p in local]
        uvs = []
        for f in faces_l:
            pts = [local[idx] for idx in f]
            n = (pts[1] - pts[0]).cross(pts[2] - pts[0])
            if n.length < 1e-12:
                n = (pts[2] - pts[0]).cross(pts[3] - pts[0])
            uvs.append(self._planar_uv(pts, n, grain_idx))
        self.add(world, faces_l, mat, uvs, smooth=smooth, unit_uv=unit_uv, uv_k=uv_k)

    # -- lathe / revolve -------------------------------------------------------
    def lathe(self, profile, origin, axis, mat, seg=24, smooth=True, caps=True, arc=2 * pi,
              unit_uv=False, uv_k=None, phase=0.0, profile_closed=False, u_off=0.0):
        """Revolve profile [(t, r), ...] around axis at origin. UV in metres (or 0..1 around/along if unit_uv).
        Rows with r < 0.0008 collapse to a single pole vertex (no degenerate faces)."""
        o = Vector(origin); a, e1, e2 = axis_basis(axis)
        n = len(profile)
        L = [0.0]
        for i in range(1, n):
            dt = profile[i][0] - profile[i - 1][0]; dr = profile[i][1] - profile[i - 1][1]
            L.append(L[-1] + hypot(dt, dr))
        if profile_closed:
            dt = profile[0][0] - profile[-1][0]; dr = profile[0][1] - profile[-1][1]
            L.append(L[-1] + hypot(dt, dr))
        total = L[-1] if L[-1] > 1e-9 else 1.0
        rmean = sum(p[1] for p in profile) / n
        full = abs(arc - 2 * pi) < 1e-6
        nj = seg if full else seg + 1
        verts = []; rowinfo = []
        for i in range(n):
            t, r = profile[i]
            if r < 0.0008:
                off = len(verts); verts.append(o + a * t); rowinfo.append(("pole", off, i))
            else:
                off = len(verts)
                for j in range(nj):
                    th = phase + arc * j / seg
                    verts.append(o + a * t + (e1 * cos(th) + e2 * sin(th)) * r)
                rowinfo.append(("ring", off, i))
        def uvp(i, j, r):
            th = phase + arc * j / seg
            if unit_uv:
                return (th / arc + u_off if arc > 1e-9 else u_off, L[i] / total)
            return (th * rmean, L[i])
        pairs = [(i, i + 1) for i in range(n - 1)]
        if profile_closed:
            pairs.append((n - 1, 0))
        faces = []; uvs = []
        for ia, ib in pairs:
            ka, oa, _ = rowinfo[ia]; kb, ob, _ = rowinfo[ib]
            tA, rA = profile[ia]; tB, rB = profile[ib]
            for j in range(seg):
                j2 = (j + 1) % seg if full else j + 1
                if ka == "ring" and kb == "ring":
                    faces.append([oa + j, oa + j2, ob + j2, ob + j])
                    uvs.append([uvp(ia, j, rA), uvp(ia, j + 1, rA), uvp(ib, j + 1, rB), uvp(ib, j, rB)])
                elif ka == "pole" and kb == "ring":
                    faces.append([oa, ob + j, ob + j2])
                    uvs.append([uvp(ia, j, rmean), uvp(ib, j, rB), uvp(ib, j + 1, rB)])
                elif ka == "ring" and kb == "pole":
                    faces.append([oa + j, oa + j2, ob])
                    uvs.append([uvp(ia, j, rA), uvp(ia, j + 1, rA), uvp(ib, j, rmean)])
        if caps and full and not profile_closed and not unit_uv:
            for end, (ia, ib) in ((0, (0, 1)), (1, (n - 2, n - 1))):
                ka, oa, _ = rowinfo[ia]; kb, ob, _ = rowinfo[ib]
                if end == 0 and ka == "ring":
                    c = len(verts); verts.append(o + a * profile[0][0])
                    for j in range(seg):
                        faces.append([c, oa + ((j + 1) % seg), oa + j]); uvs.append([(0, 0), (0, 0), (0, 0)])
                if end == 1 and kb == "ring":
                    c = len(verts); verts.append(o + a * profile[n - 1][0])
                    for j in range(seg):
                        faces.append([c, ob + j, ob + ((j + 1) % seg)]); uvs.append([(0, 0), (0, 0), (0, 0)])
        self.add(verts, faces, mat, uvs, smooth=smooth, unit_uv=unit_uv, uv_k=uv_k)

    def cyl(self, p0, p1, r0, r1=None, mat="WH_Brass", seg=12, caps=True, smooth=True, uv_k=None):
        p0 = Vector(p0); p1 = Vector(p1)
        if r1 is None:
            r1 = r0
        L = (p1 - p0).length
        self.lathe([(0.0, r0), (L, r1)], p0, (p1 - p0), mat, seg=seg, smooth=smooth, caps=caps, uv_k=uv_k)

    def torus(self, center, axis, R, r, mat, major=40, minor=10, arc=2 * pi, phase=0.0, smooth=True, squash=1.0, unit_uv=False):
        prof = []
        for i in range(minor + (0 if abs(arc - 2 * pi) < 1e-6 else 1)):
            a = 2 * pi * i / minor
            prof.append((r * sin(a) * squash, R + r * cos(a)))
        self.lathe(prof, center, axis, mat, seg=major, smooth=smooth, caps=False, arc=arc, phase=phase,
                   profile_closed=abs(arc - 2 * pi) < 1e-6, unit_uv=unit_uv)

    def sphere(self, center, radii, mat, seg_u=24, seg_v=12, lat0=-pi / 2, lat1=pi / 2, rot=None, smooth=True, uv_k=None):
        if isinstance(radii, (int, float)):
            rx = ry = rz = float(radii)
        else:
            rx, ry, rz = radii
        M = Matrix.Translation(Vector(center)) @ rot_matrix(rot)
        rows = []
        for iv in range(seg_v + 1):
            lat = lat0 + (lat1 - lat0) * iv / seg_v
            rr = cos(lat); zz = sin(lat)
            if abs(rr) < 1e-5:
                rows.append(("pole", [M @ Vector((0, 0, zz * rz))], iv))
            else:
                pts = [M @ Vector((rx * rr * cos(2 * pi * j / seg_u), ry * rr * sin(2 * pi * j / seg_u), rz * zz)) for j in range(seg_u)]
                rows.append(("ring", pts, iv))
        verts = []
        for kind, pts, _ in rows:
            verts.extend(pts)
        offs = []; acc = 0
        for kind, pts, _ in rows:
            offs.append(acc); acc += len(pts)
        faces = []; uvs = []
        rmean = (rx + ry + rz) / 3.0
        for iv in range(seg_v):
            ka, A, ia = rows[iv]; kb, B, ib = rows[iv + 1]
            va = rad = 0.0
            if ka == "ring" and kb == "ring":
                for j in range(seg_u):
                    j2 = (j + 1) % seg_u
                    faces.append([offs[iv] + j, offs[iv] + j2, offs[iv + 1] + j2, offs[iv + 1] + j])
                    ua = 2 * pi * j / seg_u * rmean; ub = 2 * pi * (j + 1) / seg_u * rmean
                    uvs.append([(ua, iv / seg_v * rmean * (lat1 - lat0)), (ub, iv / seg_v * rmean * (lat1 - lat0)),
                                (ub, (iv + 1) / seg_v * rmean * (lat1 - lat0)), (ua, (iv + 1) / seg_v * rmean * (lat1 - lat0))])
            elif ka == "pole" and kb == "ring":
                for j in range(seg_u):
                    j2 = (j + 1) % seg_u
                    faces.append([offs[iv], offs[iv + 1] + j, offs[iv + 1] + j2])
                    uvs.append([(pi * rmean, 0), (2 * pi * j / seg_u * rmean, rmean * (lat1 - lat0) / seg_v), (2 * pi * (j + 1) / seg_u * rmean, rmean * (lat1 - lat0) / seg_v)])
            elif ka == "ring" and kb == "pole":
                for j in range(seg_u):
                    j2 = (j + 1) % seg_u
                    faces.append([offs[iv] + j, offs[iv] + j2, offs[iv + 1]])
                    uvs.append([(2 * pi * j / seg_u * rmean, rmean * (lat1 - lat0) * 0.9), (2 * pi * (j + 1) / seg_u * rmean, rmean * (lat1 - lat0) * 0.9), (pi * rmean, rmean * (lat1 - lat0))])
        self.add(verts, faces, mat, uvs, smooth=smooth, uv_k=uv_k)

    # -- tube sweep --------------------------------------------------------------
    def tube(self, points, radius, mat, seg=8, closed=False, caps=True, smooth=True, uv_k=None, up_hint=(0, 0, 1)):
        P = [Vector(p) for p in points]
        n = len(P)
        radii = radius if isinstance(radius, (list, tuple)) else [radius] * n
        # frames via parallel transport
        tangents = []
        for i in range(n):
            if closed:
                t = P[(i + 1) % n] - P[(i - 1) % n]
            elif i == 0:
                t = P[1] - P[0]
            elif i == n - 1:
                t = P[-1] - P[-2]
            else:
                t = P[i + 1] - P[i - 1]
            tangents.append(t.normalized() if t.length > 1e-9 else Vector((0, 0, 1)))
        ref = Vector(up_hint)
        if abs(tangents[0].dot(ref)) > 0.92:
            ref = Vector((1, 0, 0))
        nrm = tangents[0].cross(ref).normalized()
        frames = []
        for i in range(n):
            if i > 0:
                v = tangents[i - 1].cross(tangents[i])
                if v.length > 1e-8:
                    ang = tangents[i - 1].angle(tangents[i])
                    nrm = Matrix.Rotation(ang, 3, v.normalized()) @ nrm
                nrm = (nrm - tangents[i] * nrm.dot(tangents[i]))
                if nrm.length < 1e-7:
                    nrm = tangents[i].cross(Vector((1, 0, 0)))
                nrm.normalize()
            bn = tangents[i].cross(nrm).normalized()
            frames.append((nrm, bn))
        verts = []
        for i in range(n):
            nrm, bn = frames[i]
            for j in range(seg):
                a = 2 * pi * j / seg
                verts.append(P[i] + (nrm * cos(a) + bn * sin(a)) * radii[i])
        L = [0.0]
        for i in range(1, n):
            L.append(L[-1] + (P[i] - P[i - 1]).length)
        faces = []; uvs = []
        rmean = sum(radii) / n
        rings = n if closed else n - 1
        for i in range(rings):
            i2 = (i + 1) % n
            for j in range(seg):
                j2 = (j + 1) % seg
                faces.append([i * seg + j, i * seg + j2, i2 * seg + j2, i2 * seg + j])
                ua = 2 * pi * j / seg * rmean; ub = 2 * pi * (j + 1) / seg * rmean
                va = L[i]; vb = L[i2] if i2 > i else L[-1] + (P[0] - P[-1]).length
                uvs.append([(ua, va), (ub, va), (ub, vb), (ua, vb)])
        if caps and not closed:
            c0 = len(verts); verts.append(P[0])
            c1 = len(verts); verts.append(P[-1])
            for j in range(seg):
                j2 = (j + 1) % seg
                faces.append([c0, j2, j]); uvs.append([(0, 0), (1, 0), (1, 1)])
                faces.append([c1, (n - 1) * seg + j, (n - 1) * seg + j2]); uvs.append([(0, 0), (1, 0), (1, 1)])
        self.add(verts, faces, mat, uvs, smooth=smooth, uv_k=uv_k)

    def arc_tube(self, center, axis, R, a0, a1, r, mat, seg=14, tube_seg=8, phase=0.0, up_hint=(0, 0, 1), radii_scale=1.0):
        a, e1, e2 = axis_basis(axis)
        c = Vector(center)
        pts = []
        for i in range(seg + 1):
            th = phase + radians(a0) + (radians(a1) - radians(a0)) * i / seg
            pts.append(c + a * (r * 0.0) + (e1 * cos(th) + e2 * sin(th)) * R)
        self.tube(pts, r if isinstance(r, (int, float)) else r, mat, seg=tube_seg, up_hint=tuple(a))

    # -- extruded 2D polygon --------------------------------------------------------
    def extrude(self, poly, frame, depth, mat, front_mat=None, smooth=False, unit_uv=False, uv_k=None, bevel=0.0, name_side=None):
        """poly: [(x,y), ...] in frame (u,v); extruded along w from 0 to depth (front at +depth)."""
        origin, u, v, w = frame
        o = Vector(origin); u = Vector(u); v = Vector(v); w = Vector(w)
        P = [Vector((p[0], p[1], 0.0)) for p in poly]
        # ensure CCW
        area = 0.0
        for i in range(len(P)):
            x1, y1 = P[i].x, P[i].y; x2, y2 = P[(i + 1) % len(P)].x, P[(i + 1) % len(P)].y
            area += x1 * y2 - x2 * y1
        if area < 0:
            P = P[::-1]
        tris = tessellate_polygon([P])
        n = len(P)
        xmin = min(p.x for p in P); xmax = max(p.x for p in P)
        ymin = min(p.y for p in P); ymax = max(p.y for p in P)
        bw = max(xmax - xmin, 1e-6); bh = max(ymax - ymin, 1e-6)
        verts = []
        for p in P:
            verts.append(o + u * p.x + v * p.y)
        for p in P:
            verts.append(o + u * p.x + v * p.y + w * depth)
        faces = []; uvs = []

        def puv(p, mode):
            if mode == "unit":
                return ((p[0] - xmin) / bw, (p[1] - ymin) / bh)
            return (p[0], p[1])
        mode = "unit" if unit_uv else "m"
        fm = front_mat or mat
        # front (+depth)
        for t in tris:
            faces.append([n + t[0], n + t[1], n + t[2]])
            uvs.append([puv(P[t[0]], mode if front_mat else mode), puv(P[t[1]], mode), puv(P[t[2]], mode)])
        # back (0)
        for t in tris:
            faces.append([t[2], t[1], t[0]])
            uvs.append([puv(P[t[2]], "m"), puv(P[t[1]], "m"), puv(P[t[0]], "m")])
        # sides
        for i in range(n):
            j = (i + 1) % n
            faces.append([i, j, n + j, n + i])
            uvs.append([(P[i].x, P[i].y), (P[j].x, P[j].y), (P[j].x, P[j].y + depth), (P[i].x, P[i].y + depth)])
        self.add(verts, faces, fm, uvs, smooth=smooth, unit_uv=unit_uv, uv_k=uv_k)

    # -- finish -------------------------------------------------------------------
    def finish(self, recalc=True, pivot=None, parent=None, rot=None):
        """Bake the accumulated geometry into a mesh object.
        pivot: if given, mesh coordinates are stored relative to this world pivot and object.location = pivot.
        parent: optional parent object (e.g. the Wheelhouse root empty). rot: optional Euler XYZ radians."""
        me = bpy.data.meshes.new(self.name)
        pv = Vector(pivot) if pivot is not None else Vector((0, 0, 0))
        if pivot is not None:
            coords = [tuple(v - pv) for v in self.verts]
        else:
            coords = [tuple(v) for v in self.verts]
        me.from_pydata(coords, [], [tuple(f) for f in self.faces])
        me.update()
        if len(me.polygons) != len(self.faces):
            # from_pydata may drop degenerate faces; try to handle gracefully
            print("[Builder] WARN %s: polygon count %d != %d" % (self.name, len(me.polygons), len(self.faces)))
        used = []
        for m in self.fmat:
            if m not in used:
                used.append(m)
        for m in used:
            me.materials.append(MATS[m])
        slot = {m: i for i, m in enumerate(used)}
        uvl = me.uv_layers.new(name="UVMap")
        same_order = len(me.polygons) == len(self.faces)
        if same_order:
            for p, mi, sm, fuv in zip(me.polygons, self.fmat, self.fsmooth, self.fuv):
                p.material_index = slot[mi]
                p.use_smooth = sm
                for k, uv in enumerate(fuv):
                    uvl.data[p.loop_start + k].uv = uv
        else:
            # fallback: assign material by nearest polygon centre matching is unreliable; just assign first
            for p, mi, sm in zip(me.polygons, self.fmat, self.fsmooth):
                p.material_index = slot[mi]; p.use_smooth = sm
        if recalc:
            bm = bmesh.new(); bm.from_mesh(me)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bm.to_mesh(me); bm.free()
            me.update()
        ob = bpy.data.objects.new(self.name, me)
        self.collection.objects.link(ob)
        if pivot is not None:
            ob.location = pv
        if rot is not None:
            ob.rotation_mode = 'XYZ'
            ob.rotation_euler = rot
        if parent is not None:
            ob.parent = parent
            ob.matrix_parent_inverse = Matrix.Identity(4)
        self.obj = ob
        self.verts = []; self.faces = []; self.fmat = []; self.fuv = []; self.fsmooth = []
        return ob
