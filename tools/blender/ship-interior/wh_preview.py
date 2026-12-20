"""
wh_preview.py — PREVIEW-ONLY canal world, cameras and lighting (never exported to GLB).
Simulates the afternoon sun streaming through the three front windows of the wheelhouse,
the Jiangnan canal with a stone arch bridge, white-wall / dark-tile houses, willows and a
moored sampan, plus the warm interior lamp / red lantern ambiance.
"""
import bpy
import math
import random
from math import pi, sin, cos, radians, sqrt
from mathutils import Vector, Matrix, Euler

from wh_core import Builder, MATS, MAT_UVK, srgb, rot_matrix, catmull, frame_facing
from wh_cabin_mod import module

# Blender coordinates (Z up): bow = -Y, port = +X.  Eye / target mirrored from glTF.
EYE = Vector((0.0, 4.25, 4.13))
TARGET = Vector((0.0, -28.0, 2.55))

PV_SPEC = {}


def pv_mat(name, color, rough=0.6, metal=0.0, emis=None, emis_strength=0.0, bump=None, brick=None, coat=0.0, uv_k=1.0):
    PV_SPEC[name] = dict(color=color, rough=rough, metal=metal, emis=emis, emis_strength=emis_strength, bump=bump, brick=brick, coat=coat, uv_k=uv_k)


def define_pv_materials():
    pv_mat("PV_Water", (32, 88, 82), rough=0.04, bump=(0.55, 0.30, 0.022))
    pv_mat("PV_QuayStone", (134, 124, 106), rough=0.88, brick=dict(c1=(132, 122, 104), c2=(104, 96, 82), mortar=(66, 60, 50), scale=2.1, bw=0.62, rh=0.28))
    pv_mat("PV_Pavement", (136, 128, 112), rough=0.9, brick=dict(c1=(146, 138, 122), c2=(120, 114, 100), mortar=(82, 76, 64), scale=1.7, bw=0.72, rh=0.44))
    pv_mat("PV_BridgeStone", (170, 156, 132), rough=0.86, brick=dict(c1=(176, 160, 134), c2=(148, 134, 112), mortar=(98, 88, 72), scale=1.45, bw=0.60, rh=0.26))
    pv_mat("PV_BridgeTrim", (188, 176, 152), rough=0.82)
    pv_mat("PV_Plaster", (234, 224, 204), rough=0.9, bump=(1.6, 0.25, 0.008))
    pv_mat("PV_PlasterGrey", (206, 198, 182), rough=0.92)
    pv_mat("PV_RoofTile", (58, 57, 55), rough=0.46, bump=(0.9, 0.5, 0.012))
    pv_mat("PV_RoofRidge", (40, 40, 40), rough=0.42, coat=0.2)
    pv_mat("PV_DarkWood", (52, 28, 16), rough=0.62)
    pv_mat("PV_WarmWindow", (250, 190, 110), rough=0.6, emis=(255, 150, 68), emis_strength=3.2)
    pv_mat("PV_PaperWindow", (200, 180, 140), rough=0.7, emis=(255, 176, 96), emis_strength=0.25)
    pv_mat("PV_RedLantern", (220, 40, 20), rough=0.5, emis=(255, 46, 16), emis_strength=7.0)
    pv_mat("PV_Willow", (86, 122, 46), rough=0.82, bump=(3.0, 0.3, 0.015))
    pv_mat("PV_WillowLight", (132, 162, 64), rough=0.8)
    pv_mat("PV_Trunk", (58, 44, 30), rough=0.9)
    pv_mat("PV_FarHill", (122, 150, 146), rough=0.95)
    pv_mat("PV_FarTree", (64, 96, 78), rough=0.9)
    pv_mat("PV_Land", (122, 128, 86), rough=0.9)
    pv_mat("PV_FlagCloth", (130, 42, 30), rough=0.85, emis=(150, 36, 20), emis_strength=0.15)
    pv_mat("PV_SampanCanopy", (40, 38, 34), rough=0.8, bump=(4.0, 0.3, 0.010))


def build_pv_materials():
    define_pv_materials()
    for name, sp in PV_SPEC.items():
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nt = mat.node_tree
        bsdf = nt.nodes.get("Principled BSDF")
        col = srgb(sp["color"])
        bsdf.inputs["Base Color"].default_value = col
        bsdf.inputs["Roughness"].default_value = sp["rough"]
        bsdf.inputs["Metallic"].default_value = sp["metal"]
        if sp["coat"] > 0:
            bsdf.inputs["Coat Weight"].default_value = sp["coat"]
        if sp.get("emis"):
            bsdf.inputs["Emission Color"].default_value = srgb(sp["emis"])
            bsdf.inputs["Emission Strength"].default_value = sp["emis_strength"]
        tc = nt.nodes.new("ShaderNodeTexCoord")
        if sp.get("brick"):
            b = sp["brick"]
            br = nt.nodes.new("ShaderNodeTexBrick")
            br.inputs["Color1"].default_value = srgb(b["c1"])
            br.inputs["Color2"].default_value = srgb(b["c2"])
            br.inputs["Mortar"].default_value = srgb(b["mortar"])
            br.inputs["Scale"].default_value = b["scale"]
            br.inputs["Mortar Size"].default_value = 0.018
            br.inputs["Brick Width"].default_value = b["bw"]
            br.inputs["Row Height"].default_value = b["rh"]
            br.offset = 0.5
            nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
            nt.links.new(br.outputs["Color"], bsdf.inputs["Base Color"])
        if sp.get("bump"):
            scale, strength, dist = sp["bump"]
            nz = nt.nodes.new("ShaderNodeTexNoise")
            nz.inputs["Scale"].default_value = scale
            nz.inputs["Detail"].default_value = 5.0
            nz.inputs["Roughness"].default_value = 0.6
            nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
            bp = nt.nodes.new("ShaderNodeBump")
            bp.inputs["Strength"].default_value = strength
            bp.inputs["Distance"].default_value = dist
            nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
            # only wire bump to Water (reflection ripples); other bump-maps stay subtle on roughness
            if name == "PV_Water":
                nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
            else:
                # mix a little bump into the colour via noise multiply for plaster / tiles / willow
                mix = nt.nodes.new("ShaderNodeMixRGB")
                mix.blend_type = 'MULTIPLY'
                mix.inputs["Fac"].default_value = strength * 0.55
                prev = None
                for l in list(nt.links):
                    if l.to_node == bsdf and l.to_socket.name == "Base Color":
                        prev = l.from_socket
                if prev is not None:
                    nt.links.new(prev, mix.inputs["Color1"])
                    ramp = nt.nodes.new("ShaderNodeValToRGB")
                    ramp.color_ramp.elements[0].color = (0.55, 0.55, 0.55, 1); ramp.color_ramp.elements[1].color = (1.18, 1.18, 1.18, 1)
                    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
                    nt.links.new(ramp.outputs["Color"], mix.inputs["Color2"])
                    nt.links.new(mix.outputs["Color"], bsdf.inputs["Base Color"])
        MATS[name] = mat
        MAT_UVK[name] = sp.get("uv_k", 1.0)


# ------------------------------------------------------------------ world -----
def setup_world(rt=False):
    world = bpy.data.worlds.new("PV_Sky")
    bpy.context.scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    # vertical gradient: warm hazy horizon -> clear sky blue
    cr = ramp.color_ramp
    cr.elements[0].position = 0.0
    cr.elements[0].color = (1.0, 0.70, 0.46, 1)
    cr.elements[1].position = 0.62
    cr.elements[1].color = (0.22, 0.42, 0.78, 1)
    e = cr.elements.new(0.055); e.color = (1.0, 0.86, 0.66, 1.0)
    e = cr.elements.new(0.15); e.color = (0.74, 0.86, 1.0, 1.0)
    e = cr.elements.new(0.34); e.color = (0.40, 0.64, 0.96, 1.0)
    # remap Z (-1..1) -> 0..1
    mp = nt.nodes.new("ShaderNodeMapRange")
    mp.inputs["From Min"].default_value = -0.04; mp.inputs["From Max"].default_value = 1.0
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], mp.inputs["Value"])
    nt.links.new(mp.outputs["Result"], ramp.inputs["Fac"])
    # warm glow around the sun direction
    sun_dir = Vector((5.2, -10.5, 9.0)).normalized()
    dot = nt.nodes.new("ShaderNodeVectorMath"); dot.operation = 'DOT_PRODUCT'
    dot.inputs[1].default_value = sun_dir
    nt.links.new(tc.outputs["Generated"], dot.inputs[0])
    glow = nt.nodes.new("ShaderNodeValToRGB")
    gc = glow.color_ramp
    gc.elements[0].position = 0.55; gc.elements[0].color = (0, 0, 0, 1)
    gc.elements[1].position = 1.0; gc.elements[1].color = (1.0, 0.62, 0.32, 1)
    nt.links.new(dot.outputs["Value"], glow.inputs["Fac"])
    add = nt.nodes.new("ShaderNodeMixRGB"); add.blend_type = 'ADD'; add.inputs["Fac"].default_value = 0.62
    nt.links.new(ramp.outputs["Color"], add.inputs["Color1"])
    nt.links.new(glow.outputs["Color"], add.inputs["Color2"])
    nt.links.new(add.outputs["Color"], bg.inputs["Color"])
    # the visible sky is exposed brighter than the sky's lighting contribution (keeps the exterior sunlit
    # while the cabin keeps its warm low-key exposure)
    lp = nt.nodes.new("ShaderNodeLightPath")
    mixs = nt.nodes.new("ShaderNodeMix")
    mixs.data_type = 'FLOAT'
    mixs.inputs[2].default_value = 1.05 if not rt else 2.05
    mixs.inputs[3].default_value = 2.65 if not rt else 1.75
    nt.links.new(lp.outputs["Is Camera Ray"], mixs.inputs[0])
    nt.links.new(mixs.outputs[0], bg.inputs["Strength"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    return world


# ---------------------------------------------------------------- helpers -----
def B_(name, coll, seed=1):
    return Builder(name, coll, seed)


def add_house(B, s, cx_abs, y, w, d, wall_h, roof_h, rng, wall="PV_Plaster", lit=True, lantern=False, balcony=False, base_z=1.40, face_offset=0.0):
    """Simple Jiangnan house: plaster walls, dark tile gable roof with overhang, timber windows, warm lights."""
    cx = s * cx_abs
    x_face = s * (cx_abs - d * 0.5)
    # walls
    B.box((cx, y, base_z + wall_h * 0.5), (d, w, wall_h), wall, bevel=0.02)
    # dark damp / stone base course
    B.box((cx, y, base_z + 0.24), (d + 0.05, w + 0.05, 0.48), "PV_QuayStone")
    # timber lintel band
    B.box((cx, y, base_z + wall_h - 0.10), (d + 0.07, w + 0.07, 0.14), "PV_DarkWood")
    # gable roof: ridge parallel to the canal (along Y), slopes toward canal & land
    fr = frame_facing((cx, y - w * 0.5 - 0.28, base_z + wall_h), (0, 1, 0))
    poly = [(d * 0.5 + 0.34, 0.0), (0.0, roof_h), (-d * 0.5 - 0.34, 0.0)]
    B.extrude(poly, fr, w + 0.56, "PV_RoofTile")
    # tile ridges (瓦垄) running down both roof slopes + eave fascia + ridge
    nt = max(8, int((w + 0.34) / 0.27))
    for k in range(nt + 1):
        yy = y - w * 0.5 - 0.20 + k * ((w + 0.40) / nt)
        for sx in (-1, 1):
            B.cyl((cx, yy, base_z + wall_h + roof_h + 0.006), (cx + sx * (d * 0.5 + 0.345), yy, base_z + wall_h + 0.03), 0.032, 0.038, "PV_RoofRidge", seg=6)
    for sx in (-1, 1):
        B.box((cx + sx * (d * 0.5 + 0.32), y, base_z + wall_h - 0.02), (0.085, w + 0.62, 0.085), "PV_RoofRidge", bevel=0.018)
    B.cyl((cx, y - w * 0.5 - 0.36, base_z + wall_h + roof_h + 0.055), (cx, y + w * 0.5 + 0.36, base_z + wall_h + roof_h + 0.055), 0.115, 0.115, "PV_RoofRidge", seg=8)
    for sy in (-1, 1):
        B.sphere((cx, y + sy * (w * 0.5 + 0.38), base_z + wall_h + roof_h + 0.10), (0.11, 0.15, 0.13), "PV_RoofRidge", seg_u=10, seg_v=6)
    # gable-end walls (triangle) on both Y ends, slightly inset
    for sy in (-1, 1):
        yy = y + sy * (w * 0.5 - 0.01)
        B.extrude([(d * 0.5, 0.0), (0.0, roof_h - 0.02), (-d * 0.5, 0.0)], frame_facing((cx, yy - sy * 0.04, base_z + wall_h), (0, sy, 0)), 0.08, wall)
    # canal-facing façade: windows, door, balconies
    nx = 2 if w < 5.6 else 3
    for k in range(nx):
        wy = y - w * 0.32 + k * (w * 0.64 / max(1, nx - 1))
        wz = base_z + wall_h * (0.48 if not balcony else 0.42)
        is_lit = lit and rng.random() < 0.75
        mat = "PV_WarmWindow" if is_lit else "PV_DarkWood"
        ww = 0.72 if not balcony else 0.60
        wh = 0.92 if not balcony else 0.78
        fx = x_face - s * (0.035 + face_offset)
        B.box((fx, wy, wz), (0.07, ww + 0.14, wh + 0.14), "PV_DarkWood", bevel=0.014)
        B.box((fx - s * 0.025, wy, wz), (0.05, ww, wh), mat, bevel=0.01)
        # window lattice muntins
        B.box((fx - s * 0.055, wy, wz), (0.018, 0.035, wh), "PV_DarkWood")
        B.box((fx - s * 0.055, wy, wz + 0.10), (0.018, ww, 0.035), "PV_DarkWood")
    if balcony:
        bz = base_z + wall_h * 0.78
        bx = s * (cx_abs - d * 0.5 - 0.38)
        B.box((bx, y, bz), (0.78, w * 0.78, 0.07), "PV_DarkWood", bevel=0.012)
        B.box((bx - s * 0.36, y, bz + 0.30), (0.045, w * 0.78, 0.045), "PV_DarkWood")
        for k in range(9):
            yy = y - w * 0.39 + k * (w * 0.78 / 8)
            B.box((bx - s * 0.36, yy, bz + 0.17), (0.032, 0.032, 0.30), "PV_DarkWood")
    # door on the ground floor
    dy = y + w * 0.34 * rng.choice((-1, 1))
    dx = x_face - s * 0.03
    B.box((dx, dy, base_z + 0.98), (0.08, 0.86, 1.96), "PV_DarkWood", bevel=0.02)
    B.box((dx - s * 0.03, dy, base_z + 1.02), (0.05, 0.70, 1.82), "PV_DarkWood", bevel=0.01)
    B.box((dx - s * 0.05, dy - s * 0.0, base_z + 1.98), (0.10, 1.02, 0.10), "PV_DarkWood")
    if lantern:
        lx = s * (cx_abs - d * 0.5 - 0.42)
        for ly in (y - w * 0.36, y + w * 0.36):
            B.sphere((lx, ly, base_z + wall_h * 0.86), (0.15, 0.15, 0.19), "PV_RedLantern", seg_u=14, seg_v=10)
            B.cyl((lx, ly, base_z + wall_h * 0.86 + 0.17), (lx, ly, base_z + wall_h * 0.92), 0.018, 0.018, "PV_DarkWood", seg=6)
            B.cyl((lx, ly, base_z + wall_h * 0.86 - 0.25), (lx, ly, base_z + wall_h * 0.86 - 0.17), 0.014, 0.014, "PV_DarkWood", seg=6)
    # flag / shop banner on a pole (optional)
    if rng.random() < 0.45:
        py = y + w * 0.42
        py = y - w * 0.42
        B.cyl((s * (cx_abs - d * 0.5 - 0.12), py, base_z + 1.8), (s * (cx_abs - d * 0.5 - 0.72), py, base_z + 3.4), 0.022, 0.016, "PV_DarkWood", seg=6)
        B.box((s * (cx_abs - d * 0.5 - 0.50), py + 0.02, base_z + 2.95), (0.36, 0.022, 0.72), "PV_FlagCloth", bevel=0.008, rot=(0, 0, 0))
        B.box((s * (cx_abs - d * 0.5 - 0.50), py - 0.002, base_z + 2.95), (0.16, 0.016, 0.16), "PV_PaperWindow", bevel=0.004)


def add_willow(B, x, y, base_z, height, rng, lean=0.0):
    # trunk
    pts = catmull([(x, y, base_z), (x + lean * 0.25, y + 0.05, base_z + height * 0.35), (x + lean * 0.6, y, base_z + height * 0.72)], 6)
    B.tube(pts, [0.16, 0.13, 0.11, 0.10, 0.09, 0.08, 0.08, 0.07, 0.065, 0.06, 0.055, 0.05, 0.045], "PV_Trunk", seg=9)
    # main crown
    cx = x + lean * 0.65; cz = base_z + height * 0.88
    for k in range(5):
        a = k * 2 * pi / 5 + rng.uniform(-0.3, 0.3)
        dx = cos(a) * rng.uniform(0.45, 0.9); dy = sin(a) * rng.uniform(0.45, 0.9); dz = rng.uniform(-0.15, 0.35)
        B.sphere((cx + dx, y + dy, cz + dz), (rng.uniform(0.8, 1.15), rng.uniform(0.8, 1.15), rng.uniform(0.6, 0.9)), rng.choice(("PV_Willow", "PV_Willow", "PV_WillowLight")), seg_u=14, seg_v=9)
    # weeping fronds hanging over the water
    for k in range(11):
        a = rng.uniform(-0.4, pi + 0.4)      # bias toward -X for port-side willows (over the canal)
        for _ in range(1):
            pass
        fx = cx - abs(cos(a)) * rng.uniform(0.6, 1.25) + rng.uniform(-0.35, 0.35)
        fy = y + rng.uniform(-1.0, 1.0)
        fz = cz - rng.uniform(0.35, 1.15)
        B.sphere((fx, fy, fz), (rng.uniform(0.28, 0.42), rng.uniform(0.28, 0.42), rng.uniform(1.05, 1.65)), rng.choice(("PV_Willow", "PV_Willow", "PV_WillowLight")), seg_u=10, seg_v=10)


def add_sampan(B, x, y, yaw=0.0, sc=1.0):
    # hull as a lofted canoe
    L = 3.4 * sc; W = 0.56 * sc; D = 0.42 * sc
    rings = []
    n = 13
    for i in range(n):
        t = i / (n - 1)
        yy = y + (t - 0.5) * L
        hw = W * (sin(pi * t) ** 0.62)
        hw = max(hw, 0.02)
        # ring: port gunwale, port chine, keel, stbd chine, stbd gunwale
        rings.append([(x + hw, yy, 0.46 * sc), (x + hw * 0.82, yy, 0.10 * sc), (x, yy, -0.05 * sc), (x - hw * 0.82, yy, 0.10 * sc), (x - hw, yy, 0.46 * sc)])
    verts = []; faces = []; uvs = []
    for r in rings:
        verts.extend([Vector(p) for p in r])
    for i in range(n - 1):
        for j in range(4):
            a = i * 5 + j; b = a + 1; c = a + 5; d = c + 1
            faces.append([a, c, d, b]); uvs.append([(j * 0.3, i * 0.3), (j * 0.3, (i + 1) * 0.3), ((j + 1) * 0.3, (i + 1) * 0.3), ((j + 1) * 0.3, i * 0.3)])
    B.add(verts, faces, "PV_DarkWood", uvs, smooth=True, uv_k=1.0)
    # gunwale strips
    for s in (-1, 1):
        pts = [Vector((x + s * max(0.03, W * (sin(pi * i / (n - 1)) ** 0.62)), y + (i / (n - 1) - 0.5) * L, 0.48 * sc)) for i in range(n)]
        B.tube(pts, 0.038 * sc, "PV_DarkWood", seg=7)
    # woven canopy (half cylinder along Y)
    cy = y - 0.15 * sc
    cl = 1.25 * sc; cr = 0.50 * sc; cz = 0.40 * sc
    for i in range(7):
        a = pi * i / 6
        B.cyl((x + cos(a) * cr, cy - cl * 0.5, cz + sin(a) * cr * 0.95), (x + cos(a) * cr, cy + cl * 0.5, cz + sin(a) * cr * 0.95), 0.02 * sc, 0.02 * sc, "PV_RoofRidge", seg=6)
    # canopy sheet
    seg = 10
    verts = []; faces = []; uvs = []
    for i in range(seg + 1):
        a = pi * i / seg
        for j in range(2):
            yy = cy + (j - 0.5) * cl
            verts.append(Vector((x + cos(a) * cr, yy, cz + sin(a) * cr * 0.95)))
    for i in range(seg):
        faces.append([i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2]); uvs.append([(i * 0.2, 0), (i * 0.2, 0.5), ((i + 1) * 0.2, 0.5), ((i + 1) * 0.2, 0)])
    B.add(verts, faces, "PV_SampanCanopy", uvs, smooth=True, uv_k=1.0)
    # warm lantern at the bow
    B.sphere((x, y + L * 0.40, 0.95 * sc), (0.12, 0.12, 0.16), "PV_RedLantern", seg_u=12, seg_v=8)
    B.cyl((x, y + L * 0.40, 0.5), (x, y + L * 0.40, 0.82), 0.022, 0.018, "PV_DarkWood", seg=6)


def add_bridge(pv_coll, y_near=-15.5, thick=2.9):
    B = Builder("PV_ArchBridge", pv_coll, seed=801)
    half = 11.0
    def deck(x):
        return 4.36 + 0.56 * cos(pi * x / 22.0) if abs(x) <= 11 else 4.36
    poly = [(-half, -0.7), (-half, deck(-half))]
    for i in range(1, 31):
        x = -half + 2 * half * i / 30
        poly.append((x, deck(x)))
    poly += [(half, -0.7), (5.0, -0.7), (5.0, 1.15)]
    for i in range(0, 25):
        x = 4.5 - 9.0 * i / 24
        poly.append((x, 1.15 + 2.30 * sqrt(max(0.0, 1 - (x / 4.5) ** 2))))
    poly += [(-5.0, 1.15), (-5.0, -0.7)]
    # frame: u=+X, v=+Z, w=-Y  (extrude depth along -Y)
    o = Vector((0, y_near, 0)); u = Vector((1, 0, 0)); v = Vector((0, 0, 1)); w = Vector((0, -1, 0))
    B.extrude(poly, (o, u, v, w), thick, "PV_BridgeStone", smooth=False)
    # arch ring voussoir trim (lighter stone band around the arch face)
    for yy, sgn in ((y_near + 0.02, 1), (y_near - thick - 0.02, -1)):
        pts = [Vector((4.5 - 9.0 * i / 24, yy, 1.15 + 2.30 * sqrt(max(0.0, 1 - ((4.5 - 9.0 * i / 24) / 4.5) ** 2)) + 0.02)) for i in range(25)]
        B.tube(pts, 0.13, "PV_BridgeTrim", seg=8)
        # deck cornice strip
        B.box((0, yy + sgn * 0.03, deck(0) - 0.35), (half * 2, 0.16, 0.22), "PV_BridgeTrim", bevel=0.04)
        # balustrade
        for i in range(15):
            x = -9.5 + i * 19.0 / 14
            zt = deck(x)
            B.box((x, yy + sgn * 0.04, zt + 0.42), (0.15, 0.15, 0.84), "PV_BridgeTrim", bevel=0.03)
            B.sphere((x, yy + sgn * 0.04, zt + 0.88), (0.10, 0.10, 0.12), "PV_BridgeTrim", seg_u=10, seg_v=6)
        rail = [Vector((-9.5 + i * 19.0 / 28, yy + sgn * 0.04, deck(-9.5 + i * 19.0 / 28) + 0.74)) for i in range(29)]
        B.tube(rail, 0.065, "PV_BridgeTrim", seg=7)
        lower = [Vector((-9.5 + i * 19.0 / 28, yy + sgn * 0.04, deck(-9.5 + i * 19.0 / 28) + 0.34)) for i in range(29)]
        B.tube(lower, 0.045, "PV_BridgeTrim", seg=7)
        # little red lanterns along the bridge balustrade
        for lx in (-6.4, -3.2, 0.0, 3.2, 6.4):
            zt = deck(lx)
            B.sphere((lx, yy + sgn * 0.28, zt + 0.62), (0.13, 0.13, 0.16), "PV_RedLantern", seg_u=12, seg_v=8)
    ob = B.finish()
    return ob


def build_preview_world(pv_coll):
    build_pv_materials()
    rng = random.Random(2026)

    # ---- water ------------------------------------------------------------
    B = Builder("PV_CanalWater", pv_coll, seed=800)
    B.box((0, -45, -0.06), (300, 340, 0.10), "PV_Water")
    B.finish()

    # ---- quays, banks, steps, far land -------------------------------------
    B = Builder("PV_Quays", pv_coll, seed=802)
    for s in (-1, 1):
        B.box((s * 6.30, -38, 0.55), (0.34, 150, 1.78), "PV_QuayStone")
        B.box((s * 6.34, -38, 1.44), (0.52, 150, 0.10), "PV_BridgeTrim")
        B.box((s * 8.10, -38, 1.36), (3.2, 150, 0.12), "PV_Pavement")
        B.box((s * 26.0, -38, 1.18), (32.0, 150, 0.42), "PV_Land")
        # landing steps down to the water
        for sy in (-7.2, -13.0, -24.5, -36.0):
            for k in range(5):
                B.box((s * (5.95 - k * 0.20), sy, 1.38 - k * 0.29), (0.32, 1.55, 0.30), "PV_QuayStone", bevel=0.02)
        # mooring posts along the quay
        for sy in (-4.5, -9.6, -12.4, -19.5, -27.0, -33.0):
            B.cyl((s * 6.10, sy, 1.48), (s * 6.10, sy, 2.12), 0.085, 0.075, "PV_DarkWood", seg=10)
            B.sphere((s * 6.10, sy, 2.17), 0.11, "PV_BridgeTrim", seg_u=12, seg_v=8)
        # far land beyond the visible reach
        B.box((s * 18.0, -95, 3.2), (60, 16, 7.0), "PV_FarHill")
    # far bank across a bend (closes the horizon below the sky)
    B.box((-6.0, -82, 1.6), (26, 5, 3.4), "PV_FarHill", bevel=2.0)
    B.finish()

    # ---- houses: near row + hazy second row ---------------------------------
    B = Builder("PV_Houses_Near", pv_coll, seed=803)
    # port bank (x>0) and starboard bank (x<0); leave gaps for trees & stairs
    layout_port = [(-10.8, 5.6, 4.0, 3.2, 1.5, False, False, True), (-17.8, 6.0, 4.2, 3.5, 1.6, True, False, True),
                   (-24.6, 5.6, 4.0, 3.0, 1.5, False, True, False), (-31.0, 6.0, 4.4, 4.7, 1.8, True, True, False),
                   (-38.0, 5.4, 4.0, 3.0, 1.4, True, False, False), (-44.6, 6.4, 4.2, 3.4, 1.6, False, True, False),
                   (-52.0, 6.0, 4.2, 4.2, 1.7, True, False, False)]
    layout_stbd = [(-11.4, 5.4, 3.9, 3.0, 1.4, True, True, False), (-18.2, 6.0, 4.3, 4.0, 1.7, False, True, False),
                   (-25.0, 6.2, 4.2, 3.1, 1.5, False, False, True), (-31.6, 5.8, 4.2, 3.3, 1.5, True, True, True),
                   (-38.4, 6.2, 4.2, 4.8, 1.9, False, False, False), (-45.2, 5.8, 4.0, 3.2, 1.4, True, True, False),
                   (-52.4, 6.0, 4.0, 3.8, 1.6, True, False, False)]
    for s, layout in ((1, layout_port), (-1, layout_stbd)):
        for i, (y, w, d, wh, rh, balc, lit, lant) in enumerate(layout):
            setback = 1.15 if i in (1, 4) else 0.92
            cx_abs = 7.4 + d * 0.5 + setback + rng.uniform(-0.15, 0.25)
            add_house(B, s, cx_abs, y, w, d, wh, rh, rng, wall=("PV_Plaster" if i % 3 else "PV_PlasterGrey"), lit=lit, lantern=lant, balcony=balc)
    # surroundings beside / behind the wheelhouse (visible through the side & rear windows)
    for s in (-1, 1):
        for (yy, ww, dd, wh, rh, balc, lit, lant) in ((1.8, 6.0, 4.2, 3.4, 1.55, True, True, True), (8.6, 6.2, 4.3, 4.0, 1.7, False, True, True), (15.6, 5.8, 4.1, 3.2, 1.5, False, False, False)):
            add_house(B, s, 8.3 + dd * 0.5 + 0.92 + rng.uniform(-0.1, 0.2), yy, ww, dd, wh, rh, rng, wall=("PV_Plaster" if (yy > 2 or s > 0) else "PV_PlasterGrey"), lit=lit, lantern=lant, balcony=balc)
    B.finish()

    B = Builder("PV_Houses_Far", pv_coll, seed=804)
    for s in (-1, 1):
        for i, yy in enumerate((-13.0, -25.0, -40.0, -53.0, -63.0, -73.0)):
            cx_abs = 15.8 + rng.uniform(0.0, 1.4)
            add_house(B, s, cx_abs, yy + rng.uniform(-1.2, 1.2), 6.8 + rng.uniform(-0.6, 1.2), 5.0, 3.0 + rng.uniform(0.0, 1.3), 1.55 + rng.uniform(0.0, 0.35), rng,
                      wall=("PV_Plaster" if i % 2 else "PV_PlasterGrey"), lit=False, lantern=False, balcony=False, base_z=1.40)
    B.finish()

    # ---- willows ------------------------------------------------------------
    B = Builder("PV_Willows", pv_coll, seed=805)
    add_willow(B, 6.85, -5.4, 1.42, 4.25, rng, lean=0.42)
    add_willow(B, -6.85, -6.3, 1.42, 4.05, rng, lean=-0.42)
    add_willow(B, 7.25, -22.5, 1.42, 3.15, rng, lean=0.36)
    add_willow(B, -7.25, -30.5, 1.42, 3.10, rng, lean=-0.36)
    add_willow(B, 7.3, -39.5, 1.42, 3.30, rng, lean=0.36)
    add_willow(B, -7.25, -48.0, 1.42, 3.20, rng, lean=-0.36)
    add_willow(B, 7.3, -57.0, 1.42, 3.40, rng, lean=0.36)
    B.finish()

    # ---- bridge -------------------------------------------------------------
    add_bridge(pv_coll)

    # ---- moored sampan & a little traffic beyond the bridge ------------------
    B = Builder("PV_Sampans", pv_coll, seed=806)
    add_sampan(B, 5.05, -9.0, sc=0.95)
    add_sampan(B, 0.85, -27.5, sc=1.0)
    add_sampan(B, -3.4, -21.5, sc=0.86)
    add_sampan(B, 2.3, -37.0, sc=1.0)
    B.finish()

    # ---- distant tree line / hills ------------------------------------------
    B = Builder("PV_DistantHills", pv_coll, seed=807)
    for (x, y, rx, rz) in ((-28, -88, 34, 9.0), (8, -96, 40, 11.0), (36, -86, 26, 7.0), (-52, -80, 22, 8.0)):
        B.sphere((x, y, 1.0), (rx, 12.0, rz), "PV_FarHill", seg_u=24, seg_v=10, lat0=0.0, lat1=pi / 2)
    for k in range(30):
        x = -34 + k * 2.3 + rng.uniform(-0.8, 0.8); y = -84 + rng.uniform(-4, 3)
        h = rng.uniform(2.6, 4.6)
        B.sphere((x, y, 2.2 + h * 0.5), (rng.uniform(1.7, 2.8), rng.uniform(1.4, 2.0), h * 0.55), "PV_FarTree", seg_u=12, seg_v=8)
    B.finish()


# ---------------------------------------------------------------- lights ------
def add_area_light(name, coll, loc, target, size, energy, color=(1.0, 0.72, 0.42), size_y=None, shape='RECTANGLE', spread=180):
    ld = bpy.data.lights.new(name, 'AREA')
    ld.energy = energy
    ld.color = color
    if size_y is None:
        ld.shape = 'DISK'; ld.size = size
    else:
        ld.shape = 'RECTANGLE'; ld.size = size; ld.size_y = size_y
    ob = bpy.data.objects.new(name, ld)
    coll.objects.link(ob)
    ob.location = Vector(loc)
    d = Vector(target) - Vector(loc)
    ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return ob


def add_point_light(name, coll, loc, energy, color=(1.0, 0.5, 0.25), radius=0.05):
    ld = bpy.data.lights.new(name, 'POINT')
    ld.energy = energy; ld.color = color; ld.shadow_soft_size = radius
    ob = bpy.data.objects.new(name, ld)
    coll.objects.link(ob)
    ob.location = Vector(loc)
    return ob


def add_sun(coll, energy=4.2, rt=False):
    ld = bpy.data.lights.new("PV_Sun", 'SUN')
    ld.energy = energy if not rt else 5.2
    ld.color = (1.0, 0.78, 0.56)
    ld.angle = radians(1.8)
    ob = bpy.data.objects.new("PV_Sun", ld)
    coll.objects.link(ob)
    ob.location = Vector((5.2, -10.5, 9.0))
    d = Vector((0.0, 3.2, 3.6)) - ob.location
    ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return ob


def add_fill_sun(coll, energy=2.3):
    """Soft warm sky-bounce / façade fill for the exterior: lights the camera-facing bridge & house façades
    (the roof slab keeps it from flattening the cabin interior)."""
    ld = bpy.data.lights.new("PV_Sun_ExteriorFill", 'SUN')
    ld.energy = energy
    ld.color = (1.0, 0.88, 0.76)
    ld.angle = radians(14.0)
    ob = bpy.data.objects.new("PV_Sun_ExteriorFill", ld)
    coll.objects.link(ob)
    ob.location = Vector((-7.0, 9.0, 8.0))
    d = Vector((0.0, -20.0, 2.4)) - ob.location
    ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return ob


def setup_lighting(preview_coll, rt=False):
    lights = []
    lights.append(add_sun(preview_coll, rt=rt))
    lights.append(add_fill_sun(preview_coll, 1.7 if rt else 2.3))
    if not rt:
        # warm ceiling lamp pools (under the four flush domes)
        for (lx, ly, pw) in ((0.43, 2.62, 8.5), (-0.43, 2.62, 8.5), (0.43, 4.36, 3.0), (-0.43, 4.36, 3.0)):
            lights.append(add_area_light("PV_CeilingLamp_%.2f_%.2f" % (lx, ly), preview_coll, (lx, ly, 4.365), (lx, ly - 0.02, 3.2), 0.145, pw, color=(1.0, 0.76, 0.52)))
        # red lantern glow (placed just in front of the silk so it is not shadowed by its own shell)
        lights.append(add_point_light("PV_LanternSpill_Front", preview_coll, (-1.085, 2.44, 4.11), 7.5, color=(1.0, 0.27, 0.12), radius=0.11))
        lights.append(add_point_light("PV_LanternSpill_Under", preview_coll, (-1.085, 2.72, 3.92), 4.5, color=(1.0, 0.30, 0.12), radius=0.08))
        # soft bounce from the helmsman's side (simulates hemisphere + environment fill, never a hard key)
        lights.append(add_area_light("PV_Bounce_Cabin", preview_coll, (0.0, 4.88, 4.26), (0.0, 2.6, 3.78), 2.2, 25.0, color=(0.96, 0.93, 0.89), size_y=1.0))
        # gentle lift for the console props from above
        lights.append(add_area_light("PV_DeskFill", preview_coll, (-0.15, 3.45, 4.34), (-0.10, 2.58, 3.78), 0.85, 8.5, color=(1.0, 0.80, 0.62), size_y=0.6))
        # faint warm kicker on the right wall / door for the inside overview
        lights.append(add_area_light("PV_InteriorRearFill", preview_coll, (0.0, 3.60, 4.40), (0.0, 4.72, 3.95), 1.2, 22.0, color=(1.0, 0.74, 0.52), size_y=0.5))
    else:
        # "in-engine" approximation: sun + sky + one warm point light at the lantern & two at the lamps
        lights.append(add_point_light("PV_RT_Lantern", preview_coll, (-1.07, 2.46, 4.10), 24.0, color=(1.0, 0.40, 0.18), radius=0.12))
        lights.append(add_point_light("PV_RT_Lamp_L", preview_coll, (0.43, 2.62, 4.36), 14.0, color=(1.0, 0.70, 0.42), radius=0.12))
        lights.append(add_point_light("PV_RT_Lamp_R", preview_coll, (-0.43, 2.62, 4.36), 14.0, color=(1.0, 0.70, 0.42), radius=0.12))
        # the extra warm cabin fill that the game adds behind the helmsman
        lights.append(add_point_light("PV_RT_CabinFill", preview_coll, (0.0, 3.55, 4.05), 20.0, color=(1.0, 0.68, 0.44), radius=0.22))
    return lights


# ---------------------------------------------------------------- cameras -----
def add_camera(name, coll, loc, target, vfov_deg, up_tilt=0.0):
    cd = bpy.data.cameras.new(name)
    cd.sensor_fit = 'VERTICAL'
    cd.sensor_height = 24.0
    cd.lens = 12.0 / math.tan(radians(vfov_deg * 0.5))
    cd.clip_start = 0.03
    cd.clip_end = 600.0
    ob = bpy.data.objects.new(name, cd)
    coll.objects.link(ob)
    ob.location = Vector(loc)
    d = (Vector(target) - Vector(loc)).normalized()
    ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return ob


def setup_cameras(preview_coll):
    cams = {}
    cams["main"] = add_camera("PV_Cam_Main_1440x900", preview_coll, EYE, TARGET, 66.0)
    # interior overview from the rear starboard quarter (structure / materials check)
    cams["inside"] = add_camera("PV_Cam_Inside", preview_coll, (-1.04, 4.80, 4.26), (0.14, 2.45, 3.93), 74.0)
    # rear view toward the door & benches (for the interior overview render)
    cams["rear"] = add_camera("PV_Cam_Rear", preview_coll, (0.30, 3.15, 4.22), (-0.08, 4.98, 3.92), 68.0)
    # tight hero detail for inspection (not a required deliverable)
    cams["detail"] = add_camera("PV_Cam_Detail", preview_coll, (0.22, 3.86, 4.14), (0.10, 2.58, 3.88), 44.0)
    cams["up"] = add_camera("PV_Cam_Up", preview_coll, (0.0, 4.20, 4.13), (0.0, 3.45, 4.62), 78.0)
    cams["topthing"] = add_camera("PV_Cam_TopThing", preview_coll, (0.0, 4.24, 4.13), (0.0, 3.63, 4.47), 34.0)
    return cams


def configure_render(res_x, res_y, samples, exposure=0.30, look="AgX - Medium High Contrast"):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = int(samples)
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.03
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    sc.cycles.max_bounces = 10
    sc.cycles.diffuse_bounces = 5
    sc.cycles.glossy_bounces = 5
    sc.cycles.transmission_bounces = 6
    sc.cycles.transparent_max_bounces = 12
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.sample_clamp_indirect = 12.0
    sc.cycles.blur_glossy = 0.6
    sc.render.resolution_x = int(res_x)
    sc.render.resolution_y = int(res_y)
    sc.render.resolution_percentage = 100
    sc.render.pixel_aspect_x = 1.0
    sc.render.pixel_aspect_y = 1.0
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    sc.render.image_settings.color_depth = '8'
    sc.render.image_settings.compression = 20
    sc.render.use_persistent_data = True
    sc.render.threads_mode = 'AUTO'
    sc.view_settings.view_transform = 'AgX'
    try:
        sc.view_settings.look = look
    except Exception as e:
        print("[preview] look not set:", e)
    sc.view_settings.exposure = float(exposure)
    sc.view_settings.gamma = 1.0
    try:
        sc.cycles.use_light_tree = True
    except Exception:
        pass
