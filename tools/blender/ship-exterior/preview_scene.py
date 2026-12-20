# -*- coding: utf-8 -*-
"""
preview_scene.py — Cycles look-dev / hero preview for 「枫桥号」.

Everything created here lives in the Blender "Preview" collection and is NEVER exported to the GLB:
water, sunset sky, sun/fill lamps, Jiangnan canal backdrop (white-wall houses, stone arch bridge,
willows) and cameras.  Call run_preview(...) from build_boat_exterior.py.
"""
import math
import os
import time

import bpy
from mathutils import Vector, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
import sys
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import boat_geo as BG
from boat_geo import MB, flat_box, bevel_box, tube, lathe, disc, add_grid, catmull, lerp, clamp, TAU, PI


def G(x, y, z):
    """glTF (x port, y up, z bow) -> Blender (x, -z, y)."""
    return Vector((x, -z, y))


# ---------------------------------------------------------------------------- preview materials
def _principled(name, color, rough=0.6, metal=0.0, emis=None, emis_strength=0.0):
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*color, 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emis is not None:
        b.inputs["Emission Color"].default_value = (*emis, 1.0)
        b.inputs["Emission Strength"].default_value = emis_strength
    return m


def preview_mats():
    return {
        "stone": _principled("P_Stone", (0.30, 0.285, 0.25), 0.92),
        "stone_light": _principled("P_StoneLight", (0.46, 0.43, 0.37), 0.9),
        "stone_dark": _principled("P_StoneDark", (0.16, 0.155, 0.14), 0.92),
        "whitewash": _principled("P_Whitewash", (0.72, 0.68, 0.58), 0.88),
        "whitewash2": _principled("P_Whitewash2", (0.62, 0.58, 0.49), 0.90),
        "roof": _principled("P_RoofSlate", (0.028, 0.033, 0.038), 0.88),
        "roof2": _principled("P_RoofSlate2", (0.040, 0.045, 0.048), 0.90),
        "wood": _principled("P_WoodDark", (0.075, 0.045, 0.028), 0.7),
        "window_dark": _principled("P_WindowDark", (0.03, 0.028, 0.026), 0.5),
        "glow": _principled("P_WindowGlow", (1.0, 0.62, 0.3), 0.6, emis=(1.0, 0.55, 0.22), emis_strength=3.0),
        "ground": _principled("P_Ground", (0.10, 0.115, 0.065), 0.95),
        "leaf_a": _principled("P_LeafDark", (0.055, 0.105, 0.04), 0.82),
        "leaf_b": _principled("P_LeafLight", (0.11, 0.155, 0.05), 0.82),
        "leaf_c": _principled("P_LeafWarm", (0.20, 0.17, 0.055), 0.82),
        "trunk": _principled("P_Trunk", (0.085, 0.058, 0.04), 0.9),
        "bridge": _principled("P_BridgeStone", (0.29, 0.27, 0.235), 0.92),
        "bridge_dark": _principled("P_BridgeDark", (0.12, 0.115, 0.10), 0.92),
        "hill": _principled("P_Hill", (0.16, 0.22, 0.25), 0.98),
        "hill_far": _principled("P_HillFar", (0.30, 0.38, 0.46), 0.98),
    }


def realize_preview(mb, mats, coll, name):
    verts = [(x, -z, y) for (x, y, z) in mb.verts]
    faces = [tuple(reversed(f)) for f in mb.faces]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    order, seen = [], {}
    for m in mb.mats:
        if m not in seen:
            seen[m] = len(order)
            order.append(m)
    for m in order:
        mesh.materials.append(mats[m] if isinstance(m, str) else m)
    mesh.polygons.foreach_set("material_index", [seen[m] for m in mb.mats])
    mesh.polygons.foreach_set("use_smooth", [1 if s else 0 for s in mb.smooth])
    uv = mesh.uv_layers.new(name="UVMap")
    flat = []
    for uvs in mb.uvs:
        for (u, v) in reversed(uvs):
            flat.extend((u, v))
    uv.data.foreach_set("uv", flat)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    coll.objects.link(obj)
    return obj


# ---------------------------------------------------------------------------- world + water + lamps
def build_world(scene):
    world = bpy.data.worlds.new("PreviewWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nodes, links = nt.nodes, nt.links
    bg = nodes["Background"]
    tc = nodes.new("ShaderNodeTexCoord")
    sep = nodes.new("ShaderNodeSeparateXYZ")
    mr = nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -0.06
    mr.inputs["From Max"].default_value = 0.72
    ramp = nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.interpolation = "EASE"
    stops = [
        (0.00, (1.00, 0.40, 0.14)),
        (0.06, (1.00, 0.55, 0.26)),
        (0.18, (0.93, 0.69, 0.57)),
        (0.34, (0.52, 0.64, 0.86)),
        (0.60, (0.21, 0.41, 0.75)),
        (1.00, (0.08, 0.18, 0.46)),
    ]
    cr.elements[0].position = stops[0][0]
    cr.elements[0].color = (*stops[0][1], 1.0)
    cr.elements[1].position = stops[-1][0]
    cr.elements[1].color = (*stops[-1][1], 1.0)
    for pos, col in stops[1:-1]:
        el = cr.elements.new(pos)
        el.color = (*col, 1.0)
    links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    links.new(sep.outputs["Z"], mr.inputs["Value"])
    links.new(mr.outputs["Result"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 1.0
    # a slightly warm glow lobe near the sun azimuth for atmosphere
    try:
        bg.inputs["Strength"].default_value = 1.28
    except Exception:
        pass


def make_water(coll):
    mat = bpy.data.materials.new("P_Water")
    mat.use_nodes = True
    nt = mat.node_tree
    nodes, links = nt.nodes, nt.links
    b = nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.010, 0.046, 0.044, 1.0)
    b.inputs["Roughness"].default_value = 0.045
    b.inputs["IOR"].default_value = 1.333
    b.inputs["Coat Weight"].default_value = 0.42
    b.inputs["Coat Roughness"].default_value = 0.03
    try:
        b.inputs["Specular IOR Level"].default_value = 0.62
    except Exception:
        pass
    geo = nodes.new("ShaderNodeNewGeometry")
    wave = nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "X"
    wave.wave_profile = "SIN"
    wave.inputs["Scale"].default_value = 0.20
    wave.inputs["Distortion"].default_value = 8.5
    wave.inputs["Detail"].default_value = 3.0
    wave.inputs["Detail Scale"].default_value = 0.85
    n1 = nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 0.85
    n1.inputs["Detail"].default_value = 5.0
    n1.inputs["Roughness"].default_value = 0.58
    n2 = nodes.new("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = 3.6
    n2.inputs["Detail"].default_value = 2.5
    n2.inputs["Roughness"].default_value = 0.5
    for n in (wave, n1, n2):
        links.new(geo.outputs["Position"], n.inputs["Vector"])
    m1 = nodes.new("ShaderNodeMath")
    m1.operation = "MULTIPLY"
    m1.inputs[1].default_value = 0.55
    links.new(wave.outputs["Fac"], m1.inputs[0])
    m2 = nodes.new("ShaderNodeMath")
    m2.operation = "MULTIPLY"
    m2.inputs[1].default_value = 1.0
    links.new(n1.outputs["Fac"], m2.inputs[0])
    m3 = nodes.new("ShaderNodeMath")
    m3.operation = "MULTIPLY"
    m3.inputs[1].default_value = 0.20
    links.new(n2.outputs["Fac"], m3.inputs[0])
    a1 = nodes.new("ShaderNodeMath")
    a1.operation = "ADD"
    links.new(m1.outputs[0], a1.inputs[0])
    links.new(m2.outputs[0], a1.inputs[1])
    a2 = nodes.new("ShaderNodeMath")
    a2.operation = "ADD"
    links.new(a1.outputs[0], a2.inputs[0])
    links.new(m3.outputs[0], a2.inputs[1])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.38
    bump.inputs["Distance"].default_value = 0.28
    links.new(a2.outputs[0], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], b.inputs["Normal"])
    bpy.ops.mesh.primitive_plane_add(size=700.0, location=(0, 0, 0))
    obj = bpy.context.active_object
    obj.name = "Preview_Water"
    obj.data.materials.append(mat)
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    coll.objects.link(obj)
    return obj


def add_light(name, kind, coll, energy, color, loc=None, target=None, angle=None, size=None):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    ld.color = color
    if kind == "SUN" and angle is not None:
        ld.angle = angle
    if kind == "AREA" and size is not None:
        ld.size = size
    ob = bpy.data.objects.new(name, ld)
    coll.objects.link(ob)
    if loc is not None:
        ob.location = loc
    if target is not None:
        d = Vector(target) - Vector(loc)
        ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return ob


def build_lights(coll):
    lights = {}
    # key sun from port-aft, ~31 deg elevation, warm afternoon
    sun_dir = Vector((0.62, 0.50, -0.42)).normalized()
    sun = add_light("Preview_Sun", "SUN", coll, 8.8, (1.0, 0.65, 0.39), loc=sun_dir * 30.0, target=(0, 0, 0), angle=math.radians(2.6))
    sun.rotation_euler = sun_dir.to_track_quat("Z", "Y").to_euler()
    lights["sun"] = sun
    # cool sky fill from the opposite side (no shadow)
    fill_dir = Vector((-0.55, 0.38, 0.74)).normalized()
    fill = add_light("Preview_SkyFill", "SUN", coll, 0.85, (0.58, 0.72, 1.0), loc=fill_dir * 28.0, target=(0, 0, 0), angle=math.radians(18.0))
    fill.rotation_euler = fill_dir.to_track_quat("Z", "Y").to_euler()
    fill.data.use_shadow = False
    lights["fill"] = fill
    # soft warm bounce/fill for the camera side, re-aimed per view
    lights["soft"] = add_light("Preview_SoftFill", "AREA", coll, 900.0, (1.0, 0.86, 0.72), loc=(10, 14, 9), target=(0, 4, 0), size=10.0)
    # warm practical interior lights (preview only)
    lights["prac"] = [
        add_light("Preview_PracBridge", "POINT", coll, 55.0, (1.0, 0.63, 0.32), loc=G(0.0, 4.02, -3.35)),
        add_light("Preview_PracBridge2", "POINT", coll, 22.0, (1.0, 0.60, 0.30), loc=G(0.0, 3.85, -2.55)),
        add_light("Preview_PracBridge3", "POINT", coll, 26.0, (1.0, 0.58, 0.28), loc=G(0.0, 3.95, -4.05)),
        add_light("Preview_PracAftL", "POINT", coll, 14.0, (1.0, 0.46, 0.20), loc=G(1.94, 2.42, -9.05)),
        add_light("Preview_PracAftR", "POINT", coll, 14.0, (1.0, 0.46, 0.20), loc=G(-1.94, 2.42, -9.05)),
        add_light("Preview_PracBow", "POINT", coll, 12.0, (1.0, 0.50, 0.24), loc=G(0.0, 2.92, 11.02)),
    ]
    for l in lights["prac"]:
        l.data.shadow_soft_size = 0.12
    return lights


# ---------------------------------------------------------------------------- Jiangnan canal backdrop
def _house(mb, M, x, z, w, d, h, ridge_along="z", roof_h=2.2, yaw=0.0, storeys=1, y0=0.72, warm_windows=(0,)):
    """Simple white-wall, dark-tile Jiangnan house (preview backdrop; ridge along Z by default)."""
    def R(p):
        c, s = math.cos(yaw), math.sin(yaw)
        return Vector((x + p[0] * c + p[2] * s, y0 + p[1], z - p[0] * s + p[2] * c))
    # body + dark plinth
    hw, hd, hh = w / 2, d / 2, h
    faces = [
        ([(hw, 0, -hd), (hw, 0, hd), (hw, hh, hd), (hw, hh, -hd)], M["whitewash"]),
        ([(-hw, 0, hd), (-hw, 0, -hd), (-hw, hh, -hd), (-hw, hh, hd)], M["whitewash"]),
        ([(hw, 0, hd), (-hw, 0, hd), (-hw, hh, hd), (hw, hh, hd)], M["whitewash2"]),
        ([(-hw, 0, -hd), (hw, 0, -hd), (hw, hh, -hd), (-hw, hh, -hd)], M["whitewash"]),
        ([(-hw, hh, -hd), (hw, hh, -hd), (hw, hh, hd), (-hw, hh, hd)], M["whitewash"]),
    ]
    for pts, mat in faces:
        mb.poly([R(p) for p in pts], mat)
    # plinth band
    for sgn, ax in ((1, "x"), (-1, "x"), (1, "z"), (-1, "z")):
        if ax == "x":
            c = (sgn * (hw + 0.03), 0.45, 0)
            sz = (0.06, 0.9, d + 0.06)
        else:
            c = (0, 0.45, sgn * (hd + 0.03))
            sz = (w + 0.06, 0.9, 0.06)
        bevel_box(mb, R(c), sz, M["stone_dark"], bevel=0.02, seg=1, rot=(0, yaw, 0)) if False else None
    # tiled gable roof: ridge along the longer side (default Z)
    rh = roof_h
    ov = 0.55
    if ridge_along == "z":
        # ridge line along Z from -hd-ov..hd+ov at x=0, height h+rh
        for sgn in (-1, 1):
            ridge = R((0, hh + rh, -hd - ov)), R((0, hh + rh, hd + ov))
            e1 = R((sgn * (hw + ov), hh - 0.12, -hd - ov))
            e2 = R((sgn * (hw + ov), hh - 0.12, hd + ov))
            r0, r1 = ridge
            # two triangles + quad (ridge shorter than eave for subtle hip)
            if sgn:
                pts = [e1, e2, r1, r0]
                if sgn < 0:
                    pts = [e2, e1, r0, r1]
                mb.poly(pts, M["roof"] if sgn > 0 else M["roof2"])
            # gable triangles at z ends
            for zz, sz_ in ((-hd, -1), (hd, 1)):
                tip = R((0, hh + rh, zz + sz_ * ov))
                b1 = R((sgn * hw, hh, zz))
                b2 = R((0, hh, zz))
                tri = [b1, b2, tip] if sgn > 0 else [b2, b1, tip]
                mb.poly(tri, M["whitewash"])
        # ridge cap
        tube(mb, [R((0, hh + rh + 0.06, -hd - ov)), R((0, hh + rh + 0.06, hd + ov))], 0.13, M["roof"], seg=6, caps=True, up_hint=(0, 1, 0), frames=None)
    else:
        for sgn in (-1, 1):
            r0, r1 = R((-hw - ov, hh + rh, 0)), R((hw + ov, hh + rh, 0))
            e1, e2 = R((-hw - ov, hh - 0.12, sgn * (hd + ov))), R((hw + ov, hh - 0.12, sgn * (hd + ov)))
            pts = [e1, e2, r1, r0] if sgn > 0 else [e2, e1, r0, r1]
            mb.poly(pts, M["roof"] if sgn > 0 else M["roof2"])
    # windows on the canal-facing facade (local -X or +X) and gable ends
    nwin = max(2, int(d / 2.4))
    for k in range(nwin):
        t = (k + 0.5) / nwin
        zz = lerp(-hd + 0.9, hd - 0.9, t)
        for sgnx in (-1, 1):
            wx = sgnx * (hw + 0.03)
            for row in range(storeys):
                yy = 1.9 + row * 2.6
                if yy + 0.7 > hh - 0.3:
                    continue
                mat = M["glow"] if (sgnx == -1 and k == warm_windows[0] % nwin and row == 0) else M["window_dark"]
                mb.poly([R((wx, yy - 0.62, zz - 0.42)), R((wx, yy - 0.62, zz + 0.42)), R((wx, yy + 0.62, zz + 0.42)), R((wx, yy + 0.62, zz - 0.42))], mat)
                # timber frame
                for dy, dz in ((0.68, 0.48), (0.68, -0.48), (-0.68, 0.48), (-0.68, -0.48)):
                    pass
                mb.poly([R((wx + sgnx * 0.012, yy - 0.70, zz - 0.48)), R((wx + sgnx * 0.012, yy - 0.70, zz - 0.40)), R((wx + sgnx * 0.012, yy + 0.70, zz - 0.40)), R((wx + sgnx * 0.012, yy + 0.70, zz - 0.48))], M["wood"])
                mb.poly([R((wx + sgnx * 0.012, yy - 0.70, zz + 0.40)), R((wx + sgnx * 0.012, yy - 0.70, zz + 0.48)), R((wx + sgnx * 0.012, yy + 0.70, zz + 0.48)), R((wx + sgnx * 0.012, yy + 0.70, zz + 0.40))], M["wood"])
                mb.poly([R((wx + sgnx * 0.012, yy + 0.62, zz - 0.48)), R((wx + sgnx * 0.012, yy + 0.62, zz + 0.48)), R((wx + sgnx * 0.012, yy + 0.70, zz + 0.48)), R((wx + sgnx * 0.012, yy + 0.70, zz - 0.48))], M["wood"])
                mb.poly([R((wx + sgnx * 0.012, yy - 0.70, zz - 0.48)), R((wx + sgnx * 0.012, yy - 0.70, zz + 0.48)), R((wx + sgnx * 0.012, yy - 0.62, zz + 0.48)), R((wx + sgnx * 0.012, yy - 0.62, zz - 0.48))], M["wood"])


def _tree(mb, M, x, z, h=5.5, r=2.4, kind="round", seed=0, y0=0.7):
    rnd = BG.random.Random(seed)
    # trunk
    pts = [(x + 0.25 * math.sin(i * 0.6 + seed), y0 + h * i / 5.0, z + 0.15 * math.cos(i * 0.5 + seed)) for i in range(6)]
    tube(mb, pts, [0.30 - 0.035 * i for i in range(6)], M["trunk"], seg=7, caps=True, up_hint=(0, 1, 0))
    if kind == "round":
        for k in range(7):
            a = rnd.uniform(0, TAU)
            rr = rnd.uniform(0.0, r * 0.72)
            cx, cz = x + rr * math.cos(a), z + rr * math.sin(a)
            cy = y0 + h * rnd.uniform(0.58, 1.0)
            rad = r * rnd.uniform(0.55, 0.9)
            mat = M[rnd.choice(["leaf_a", "leaf_a", "leaf_b", "leaf_b", "leaf_c"])]
            prof = [(0.0, -rad * 0.7), (rad * 0.55, -rad * 0.55), (rad * 0.9, -rad * 0.1), (rad * 0.85, rad * 0.35), (rad * 0.5, rad * 0.62), (0.0, rad * 0.72)]
            lathe(mb, prof, origin=(cx, cy, cz), axis=(0, 1, 0), seg=10, mat=mat, smooth=True, cap_top=False, cap_bottom=False)
    else:  # willow: arching crown + drooping fronds
        top = Vector((x, y0 + h, z))
        for k in range(5):
            a = rnd.uniform(0, TAU)
            rr = rnd.uniform(0.3, 1.0) * r
            p = Vector((x + rr * math.cos(a), y0 + h * rnd.uniform(0.75, 0.98), z + rr * math.sin(a)))
            rad = rnd.uniform(1.1, 1.7)
            prof = [(0.0, -rad * 0.5), (rad * 0.6, -rad * 0.38), (rad * 0.95, -rad * 0.05), (rad * 0.85, rad * 0.32), (rad * 0.4, rad * 0.55), (0.0, rad * 0.62)]
            lathe(mb, prof, origin=p, axis=(0, 1, 0), seg=10, mat=M[rnd.choice(["leaf_a", "leaf_b", "leaf_b"])], smooth=True, cap_top=False, cap_bottom=False)
            for j in range(7):
                aa = rnd.uniform(0, TAU)
                rr2 = rnd.uniform(0.4, 1.25) * r
                st = Vector((x + rr2 * math.cos(aa), y0 + h * rnd.uniform(0.72, 0.9), z + rr2 * math.sin(aa)))
                strand = [st, st + Vector((0.15 * math.cos(aa), -0.9, 0.15 * math.sin(aa))), st + Vector((0.35 * math.cos(aa), -1.9 - 0.8 * rnd.random(), 0.35 * math.sin(aa)))]
                tube(mb, strand, 0.055, M["leaf_b" if j % 2 else "leaf_c"], seg=5, caps=True, up_hint=(0, 1, 0))


def _bridge(mb, M, zc=36.0):
    """Stone arch bridge crossing the canal (preview backdrop)."""
    half_w = 18.8      # half length across canal (canal half-width ~18.6)
    width = 4.6        # along canal
    a = 8.2            # arch half-span
    rise = 4.6

    def deck_y(x):
        return 0.95 + 5.4 * math.exp(-(abs(x) / 8.8) ** 2.1)

    def arch_y(x):
        t = clamp(1.0 - (x / a) ** 2)
        return 0.02 + rise * (t ** 0.62)

    xs = [lerp(-half_w, half_w, i / 56) for i in range(57)]
    zf, zb = zc - width / 2, zc + width / 2
    # spandrel walls (front/back) + soffit
    for zz, sgn in ((zf, -1), (zb, 1)):
        for i in range(len(xs) - 1):
            x0, x1 = xs[i], xs[i + 1]
            yt0, yt1 = deck_y(x0), deck_y(x1)
            yb0, yb1 = (arch_y(x0), arch_y(x1)) if abs(x0) < a else (0.0, 0.0)
            if abs(x1) < a:
                pass
            pts = [(x0, max(0.0, yb0), zz), (x1, max(0.0, yb1), zz), (x1, yt1, zz), (x0, yt0, zz)]
            if sgn > 0:
                pts = pts[::-1]
            mb.poly(pts, M["bridge"] if abs(x0) < a else M["stone"])
        # parapet wall, following the deck
        for i in range(len(xs) - 1):
            x0, x1 = xs[i], xs[i + 1]
            y0, y1 = deck_y(x0) + 0.02, deck_y(x1) + 0.02
            zo = zz + sgn * 0.16
            pts = [(x0, y0, zo), (x1, y1, zo), (x1, y1 + 0.92, zo), (x0, y0 + 0.92, zo)]
            if sgn < 0:
                pts = pts[::-1]
            mb.poly(pts, M["bridge"])
            # inner face
            pts2 = [(x0, y0, zz), (x0, y0 + 0.92, zz), (x1, y1 + 0.92, zz), (x1, y1, zz)]
            if sgn > 0:
                pts2 = pts2[::-1]
            mb.poly(pts2, M["bridge_dark"])
            # parapet cap
            mb.poly([(x0, y0 + 0.92, zz), (x0, y0 + 0.92, zo), (x1, y1 + 0.92, zo), (x1, y1 + 0.92, zz)] if sgn > 0 else
                    [(x0, y0 + 0.92, zo), (x0, y0 + 0.92, zz), (x1, y1 + 0.92, zz), (x1, y1 + 0.92, zo)], M["stone_light"])
    # deck top surface
    for i in range(len(xs) - 1):
        x0, x1 = xs[i], xs[i + 1]
        mb.poly([(x0, deck_y(x0), zf), (x1, deck_y(x1), zf), (x1, deck_y(x1), zb), (x0, deck_y(x0), zb)], M["stone_light"])
    # arch soffit (intrados) and its stone ring on both faces
    ring_w = 0.42
    for i in range(len(xs) - 1):
        x0, x1 = xs[i], xs[i + 1]
        if abs(x0) > a - 0.05 and abs(x1) > a - 0.05:
            continue
        y0, y1 = arch_y(clamp(x0, -a + 0.01, a - 0.01)), arch_y(clamp(x1, -a + 0.01, a - 0.01))
        mb.poly([(x0, y0, zf), (x0, y0, zb), (x1, y1, zb), (x1, y1, zf)], M["bridge_dark"])
        for zz, sgn in ((zf, -1), (zb, 1)):
            dz = sgn * 0.07
            pts = [(x0, y0, zz + dz), (x1, y1, zz + dz), (x1, y1 + ring_w, zz + dz), (x0, y0 + ring_w, zz + dz)]
            mb.poly(pts if sgn < 0 else pts[::-1], M["stone_light"])
    # abutments
    for sgn in (-1, 1):
        xa, xb = sgn * a * 0.98, sgn * half_w
        x0, x1 = min(xa, xb), max(xa, xb)
        for zz, sgnz in ((zf, -1), (zb, 1)):
            pts = [(x0, 0.0, zz), (x1, 0.0, zz), (x1, deck_y(xb if sgn > 0 else xa), zz), (x0, deck_y(xb if sgn > 0 else xa), zz)]
            mb.poly(pts if sgnz < 0 else pts[::-1], M["stone"])
    # a few tiny parapet posts
    for k in range(9):
        xx = lerp(-16.0, 16.0, k / 8)
        for zz in (zf - 0.16, zb + 0.16):
            bevel_box(mb, (xx, deck_y(xx) + 1.06, zz), (0.26, 0.36, 0.26), M["stone_light"], bevel=0.04, seg=1)
            lathe(mb, [(0.0, 0.0), (0.13, 0.0), (0.15, 0.07), (0.11, 0.16), (0.0, 0.22)], origin=(xx, deck_y(xx) + 1.24, zz), axis=(0, 1, 0), seg=10, mat=M["stone_light"], smooth=True,
                  cap_top=False, cap_bottom=False)


def build_backdrop(coll):
    M = preview_mats()
    # ---------------- banks
    mb = MB("Preview_Banks")
    for side in (1, -1):
        zs = [lerp(-70, 95, i / 40) for i in range(41)]
        edge = 11.6 + 0.9 * math.sin(0.07 * 1.0) * 0
        # bank line gently curves
        def bx(z, off):
            return side * (18.6 + off + 1.4 * math.sin(z * 0.045 + 0.6) + 0.6 * math.sin(z * 0.11 + 1.7))
        rows = []
        for z in zs:
            rows.append([Vector((bx(z, 0.0), -0.35, z)), Vector((bx(z, 0.85), 0.78, z)), Vector((bx(z, 2.6), 0.78, z)), Vector((bx(z, 12.0), 0.70, z)),
                         Vector((bx(z, 45.0), 0.62, z))])
        for k in range(4):
            pts = [[r[k], r[k + 1]] for r in rows]
            uvs = [[(0.0, 0.0), (1.0, 0.0)] for _ in rows]
            add_grid(mb, pts, uvs, M["stone"] if k == 0 else (M["stone_light"] if k == 1 else M["ground"]), flip=(side > 0), smooth=False)
        # quay kerb stones
        for z in [lerp(-60, 85, i / 28) for i in range(29)]:
            x = bx(z, 1.05)
            flat_box(mb, (x, 0.82, z), (0.42, 0.16, 4.6), M["stone_light"] if side > 0 else M["stone"])
    realize_preview(mb, M, coll, "Preview_Banks")

    # ---------------- houses on both banks
    mh = MB("Preview_Houses")
    specs_port = [(-6.0, 28.4, 9.0, 8.0, 5.2, 1), (7.0, 29.8, 10.5, 8.4, 6.0, 2), (20.0, 28.5, 8.5, 7.6, 4.8, 1), (34.0, 30.2, 11.0, 8.8, 6.4, 2),
                 (48.0, 29.0, 9.5, 8.0, 5.4, 1), (-20.0, 29.8, 10.0, 8.5, 5.8, 2), (-34.5, 29.0, 9.0, 8.0, 5.0, 1), (62.0, 30.8, 10.0, 8.0, 5.6, 1)]
    specs_stbd = [(-2.0, 32.6, 10.0, 8.2, 5.8, 2), (12.0, 33.0, 8.8, 7.6, 5.0, 1), (26.0, 32.6, 10.6, 8.6, 6.2, 2), (41.0, 33.6, 9.2, 8.0, 5.1, 1),
                  (-17.0, 33.0, 9.4, 8.0, 5.4, 1), (-31.0, 34.0, 10.8, 8.8, 6.0, 2), (-46.0, 32.6, 9.6, 8.0, 5.2, 1)]
    for (z, x, w, d, h, st) in specs_port:
        _house(mh, M, x, z, w, d, h, ridge_along="z", roof_h=2.3, yaw=0.04, storeys=st, warm_windows=(0, 1))
    for (z, x, w, d, h, st) in specs_stbd:
        _house(mh, M, -x, z, w, d, h, ridge_along="z", roof_h=2.3, yaw=-0.05, storeys=st, warm_windows=(1,))
    # far second row silhouettes
    for (x, z, w, d, h) in ((41, 0, 11, 9, 6.8), (43, 17, 9, 8, 5.6), (-43, 8, 11, 9, 6.6), (-45, 34, 10, 8, 6.0), (45, 58, 10, 8, 5.8), (-47, -28, 10, 8, 6.0)):
        _house(mh, M, x, z, w, d, h, ridge_along="z", roof_h=2.2, storeys=2, warm_windows=(0,))
    realize_preview(mh, M, coll, "Preview_Houses")

    # ---------------- trees (round + willows near the water)
    mt = MB("Preview_Trees")
    trees = []
    near_z = [-38, -31, -24, -17, -10, -3.0, 4.0, 11.0, 18.0, 25.0, 32.0, 39.0, 46.0, 53.0, 60.0, 67.0, 74.0, 82.0]
    for side in (1, -1):
        for i, z in enumerate(near_z):
            sd = i * 2 + (0 if side > 0 else 1)
            x = side * (21.4 + 0.9 * math.sin(i * 2.3 + side) + (i % 3) * 0.55)
            kind = "willow" if (i + (0 if side > 0 else 1)) % 3 == 0 else "round"
            h = 6.4 + 1.9 * abs(math.sin(i * 1.7 + side))
            r = 2.8 + 0.9 * abs(math.cos(i * 1.3 + side * 0.5))
            trees.append((x, z + 0.6 * math.sin(i * 1.1 + side), h, r, kind, sd))
        for i, z in enumerate([-33, -15, 3, 21, 39, 57, 75]):
            trees.append((side * (39.0 + 2.2 * math.sin(i * 1.9 + side)), z + 1.5 * math.cos(i + side), 8.6 + 1.8 * abs(math.sin(i + side)), 3.7 + 0.8 * abs(math.cos(i * 2.1)), "round", 200 + i * 3 + (0 if side > 0 else 1)))
    # make sure the side-view camera slot (port, z ~ 15) stays clear of big foreground trees
    trees = [t for t in trees if not (t[0] > 0 and 9.0 < t[1] < 21.0 and t[0] > 18.0)]
    for (x, z, h, r, kind, sd) in trees:
        _tree(mt, M, x, z, h, r, kind=kind, seed=sd)
    realize_preview(mt, M, coll, "Preview_Trees")

    # ---------------- stone arch bridge ahead
    mb = MB("Preview_Bridge")
    _bridge(mb, M, zc=37.0)
    realize_preview(mb, M, coll, "Preview_Bridge")

    # ---------------- misty distant hills
    mhills = MB("Preview_Hills")
    hills = [(-62, 150, 55, 20, 45, "hill"), (10, 175, 70, 26, 55, "hill_far"), (72, 160, 55, 19, 48, "hill"), (-140, 60, 50, 22, 45, "hill_far"),
             (120, 30, 55, 20, 50, "hill_far"), (-120, -40, 50, 18, 42, "hill"), (100, -50, 60, 24, 48, "hill_far")]
    for (x, z, rx, ry, rz, mat) in hills:
        prof = [(0.0, -1.0), (0.55, -0.86), (0.85, -0.42), (1.0, 0.05), (0.86, 0.5), (0.55, 0.82), (0.0, 1.0)]
        # generic ellipsoid via lathe + non-uniform scale baked by transforming profile
        pts = []
        org = Vector((x, -2.0, z))
        seg = 18
        rings = []
        for (r, h) in prof:
            ring = []
            for k in range(seg):
                a = TAU * k / seg
                ring.append(org + Vector((rx * r * math.cos(a), ry * h + ry, rz * r * math.sin(a))))
            rings.append(ring)
        for i in range(len(prof) - 1):
            for k in range(seg):
                k2 = (k + 1) % seg
                mb.poly([rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]], M[mat])
    realize_preview(mhills, M, coll, "Preview_Hills")


# ---------------------------------------------------------------------------- views
VIEWS = {
    "rear": dict(file="boat_rear_34.png", cam=(8.6, 7.9, -21.4), target=(0.15, 2.02, -0.8), lens=38.0, fstop=3.8, soft=(-1.0, 1.0, 0.9)),
    "side": dict(file="boat_side.png", cam=(19.8, 5.7, 17.2), target=(-0.1, 2.0, 1.0), lens=41.0, fstop=3.6, soft=(-0.6, 1.0, 0.7)),
    "top_rear": dict(file="boat_top_rear.png", cam=(5.8, 22.4, -27.8), target=(0.0, 0.85, 0.75), lens=35.0, fstop=8.0, soft=(-0.8, 1.0, 0.8)),
    "front": dict(file="boat_front.png", cam=(-12.9, 4.6, 16.0), target=(0.1, 2.35, 1.2), lens=43.0, fstop=4.0, soft=(-0.5, 1.0, 0.8)),
    "detail": dict(file="boat_detail_rear.png", cam=(6.0, 5.7, -14.8), target=(0.15, 2.55, -6.5), lens=52.0, fstop=4.0, soft=(-0.8, 1.0, 0.8)),
}


def setup_render(scene, samples, res, device):
    rx, ry = [int(v) for v in res.lower().split("x")]
    scene.render.engine = "CYCLES"
    cyc = scene.cycles
    cyc.samples = samples
    cyc.use_adaptive_sampling = True
    cyc.adaptive_threshold = 0.02
    cyc.adaptive_min_samples = max(8, samples // 5)
    cyc.use_denoising = True
    try:
        cyc.denoiser = "OPENIMAGEDENOISE"
        cyc.denoising_prefilter = "ACCURATE"
    except Exception as exc:
        print("[preview] denoiser setup:", exc)
    cyc.max_bounces = 7
    cyc.diffuse_bounces = 3
    cyc.glossy_bounces = 4
    cyc.transmission_bounces = 3
    cyc.transparent_max_bounces = 8
    cyc.volume_bounces = 0
    cyc.caustics_reflective = False
    cyc.caustics_refractive = False
    cyc.use_light_tree = True
    cyc.blur_glossy = 0.5
    scene.render.resolution_x = rx
    scene.render.resolution_y = ry
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.color_depth = "8"
    scene.render.image_settings.compression = 20
    scene.render.use_file_extension = True
    scene.view_settings.view_transform = "AgX"
    for look in ("AgX - Medium High Contrast", "AgX - Punchy", "Medium High Contrast"):
        try:
            scene.view_settings.look = look
            break
        except Exception:
            continue
    scene.view_settings.exposure = 0.55
    scene.view_settings.gamma = 1.0
    # device
    use_gpu = False
    if device.upper() == "GPU":
        try:
            prefs = bpy.context.preferences.addons["cycles"].preferences
            prefs.compute_device_type = "OPTIX"
            prefs.get_devices()
            found = False
            for d in prefs.devices:
                d.use = (d.type == "OPTIX")
                found = found or d.use
            if found:
                cyc.device = "GPU"
                use_gpu = True
                print("[preview] Cycles device: GPU (OptiX)")
        except Exception as exc:
            print("[preview] GPU unavailable:", exc)
    if not use_gpu:
        cyc.device = "CPU"
        print("[preview] Cycles device: CPU")
    rx, ry = [int(v) for v in res.lower().split("x")]
    return rx, ry, use_gpu


def run_preview(col_boat, root, mats, out_dir, views, samples=96, res="1440x900", device="GPU", fast=False, out_tag="", threads=0):
    scene = bpy.context.scene
    col_prev = bpy.data.collections.new("Preview")
    scene.collection.children.link(col_prev)
    t0 = time.time()
    build_world(scene)
    make_water(col_prev)
    lights = build_lights(col_prev)
    build_backdrop(col_prev)
    print("[preview] scene built in %.1fs" % (time.time() - t0))
    rx, ry, use_gpu = setup_render(scene, samples, res, device)
    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_data.sensor_width = 36.0
    cam_data.clip_start = 0.1
    cam_data.clip_end = 1500.0
    cam = bpy.data.objects.new("PreviewCam", cam_data)
    col_prev.objects.link(cam)
    scene.camera = cam
    soft = lights["soft"]
    soft_target = Vector((0, 4, 0))
    only = os.environ.get("BOAT_PREVIEW_ONLY", "").strip()
    if only:
        keep = [t.strip() for t in only.split(",") if t.strip()]
        for ob in col_boat.objects:
            if ob.type == "MESH" and not any(k in ob.name for k in keep):
                ob.hide_render = True
        print("[preview] debug: only rendering boat parts matching", keep)
    cam_override = os.environ.get("BOAT_CAM_OVERRIDE", "").strip()
    stats = {}
    os.makedirs(out_dir, exist_ok=True)
    for vname in views:
        if vname not in VIEWS:
            print("[preview] unknown view", vname)
            continue
        v = VIEWS[vname]
        if cam_override:
            try:
                a = [float(x) for x in cam_override.split(",")]
                v = dict(v)
                v["cam"] = (a[0], a[1], a[2])
                v["target"] = (a[3], a[4], a[5])
                v["lens"] = a[6] if len(a) > 6 else v["lens"]
                v["fstop"] = 16.0
            except Exception as exc:
                print("[preview] bad BOAT_CAM_OVERRIDE", exc)
        cam_pos = G(*v["cam"])
        tgt = G(*v["target"])
        cam.location = cam_pos
        cam.rotation_euler = (tgt - cam_pos).to_track_quat("-Z", "Y").to_euler()
        cam_data.lens = v["lens"]
        focus_pt = Vector((0, -0.5, 1.5))  # roughly boat mid
        cam_data.dof.use_dof = True
        cam_data.dof.focus_distance = (Vector((0, 1.5, 0.5)) - cam_pos).length
        cam_data.dof.aperture_fstop = v["fstop"]
        cam_data.dof.aperture_blades = 7
        # soft fill light on the camera side
        sx, sy, sz = v.get("soft", (-1.0, 1.0, 0.9))
        soft.location = (cam_pos.x + sx * 7.0, cam_pos.y + sy * 7.0, cam_pos.z + sz * 3.5 + 2.0)
        d = soft_target - soft.location
        soft.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        soft.data.energy = 700.0
        suffix = ("_" + out_tag) if out_tag else ""
        out_path = os.path.join(out_dir, v["file"].replace(".png", suffix + ".png"))
        scene.render.filepath = out_path
        t_r = time.time()
        print("[preview] rendering %-9s %dx%d @ %d spp -> %s" % (vname, rx, ry, samples, out_path))
        try:
            bpy.ops.render.render(write_still=True)
        except Exception as exc:
            print("[preview] render failed (%s); retrying on CPU" % exc)
            try:
                scene.cycles.device = "CPU"
                bpy.ops.render.render(write_still=True)
            except Exception as exc2:
                print("[preview] CPU retry failed:", exc2)
        dt = time.time() - t_r
        stats[vname] = {"file": out_path, "seconds": round(dt, 1), "bytes": os.path.getsize(out_path) if os.path.exists(out_path) else 0, "resolution": [rx, ry], "samples": samples}
        print("[preview] %-9s done in %.1fs (%s)" % (vname, dt, "ok" if os.path.exists(out_path) else "MISSING"))
    return stats
