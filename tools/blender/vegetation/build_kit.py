"""
build_kit.py — modular PCG kit for the Jiangnan vegetation pack (Blender 4.5 LTS, headless).

Run:
    "C:\\Program Files\\Blender Foundation\\Blender 4.5\\blender.exe" --background --factory-startup --python tools/blender/vegetation/build_kit.py

Outputs (public/models/vegetation/kit/):
    trunk_pine.glb trunk_fir.glb trunk_maple.glb trunk_ginkgo.glb trunk_camphor.glb trunk_willow.glb
        3.0 m stackable trunk modules, pivot = base centre, grows +Y (glTF), r ~0.18–0.27 m; bark material names are
        identical to the full trees (Pine_Bark ... Willow_Bark) so UE can share materials.
    branch_pine.glb branch_fir.glb branch_broadleaf.glb branch_willow.glb
        reusable limb + twig modules, pivot = attachment point at origin, grows +Y, tip pads for leaf-card shells.
    bamboo_culm.glb
        single 3.0 m jointed bamboo culm module (5 internodes), pivot = base centre, material Bamboo_Culm.
    leafcard_<type>.glb  (pine, fir, maple, ginkgo, camphor, willow, bamboo, shrub)
        leaf-cluster alpha-card sets: 4 curved cards A–D (3 hanging strands for willow) laid out along X;
        each card object's own pivot = bottom-centre (willow: top attach point), card lies in XY... faces +Z,
        canonical size 1.0 x 1.0 m (willow 1.0 x 3.0 m).  Materials: Kit_Leaf_<Type> (384 px atlas).
    rock_moss_small.glb  rock_moss_medium.glb
        extra mossy boulders (0.7 m / 1.1 m), pivot = ground centre, material Rock_Moss.

Kit stats -> tools/blender/vegetation/kit_stats.json
"""
import bpy
import os
import sys
import json
import time
import random
from math import pi, sin, cos, radians, sqrt
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_vegetation as bv  # noqa: E402  (reuse MeshBuilder / tube / card / material / GLB patch / boulder)

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
KIT_DIR = os.path.join(ROOT, "public", "models", "vegetation", "kit")
KIT_STATS = os.path.join(HERE, "kit_stats.json")
os.makedirs(KIT_DIR, exist_ok=True)


# ----------------------------------------------------------------------------
#  export helper
# ----------------------------------------------------------------------------
def export_group(root_name, items, out_path, leaf_cutoffs, extras=None):
    """items: list of (object_name, MB, materials, location). Root empty + child mesh objects -> one GLB.
    NOTE: caller must bv.reset_scene() *before* creating the materials referenced by items."""
    root = bpy.data.objects.new(root_name, None)
    bpy.context.scene.collection.objects.link(root)
    root["asset"] = "vegetation/kit/" + root_name
    root["units"] = "metres"
    root["up"] = "+Y (glTF)"
    if extras:
        for k, v in extras.items():
            root[k] = v
    obs = [root]
    tris = 0
    verts = 0
    lo = Vector((1e9, 1e9, 1e9))
    hi = Vector((-1e9, -1e9, -1e9))
    for (nm, mb, mats, loc) in items:
        me = mb.build(nm, mats)
        ob = bpy.data.objects.new(nm, me)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = root
        ob.location = Vector(loc)
        obs.append(ob)
        tris += mb.tris
        verts += len(mb.verts)
        for v in mb.verts:
            p = Vector(v) + Vector(loc)
            for k in range(3):
                lo[k] = min(lo[k], p[k])
                hi[k] = max(hi[k], p[k])
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = root
    bpy.ops.export_scene.gltf(
        filepath=out_path, export_format="GLB", use_selection=True, export_apply=True, export_yup=True,
        export_cameras=False, export_lights=False, export_animations=False, export_skins=False, export_morph=False,
        export_texcoords=True, export_normals=True, export_tangents=False, export_materials="EXPORT",
        export_image_format="AUTO", export_extras=True, export_attributes=False, export_vertex_color="NONE",
    )
    bpy.ops.object.select_all(action="DESELECT")
    patched = bv.patch_glb(out_path, leaf_cutoffs or {})
    return dict(root=root_name, objects=[it[0] for it in items], tris=tris, verts=verts, bytes=os.path.getsize(out_path),
                bbox_blender=[[round(c, 3) for c in lo], [round(c, 3) for c in hi]], leaf_mats=patched)


# ----------------------------------------------------------------------------
#  trunk modules
# ----------------------------------------------------------------------------
TRUNKS = [
    # key, root, bark material, bark tex, r_base, r_top, bend x, bend y, lobe, u_tiles
    ("pine", "Kit_Trunk_Pine", "Pine_Bark", "bark_pine.jpg", 0.230, 0.205, 0.032, 0.014, 0.040, 2.0),
    ("fir", "Kit_Trunk_Fir", "Fir_Bark", "bark_fir.jpg", 0.205, 0.180, 0.018, -0.010, 0.020, 2.0),
    ("maple", "Kit_Trunk_Maple", "Maple_Bark", "bark_maple.jpg", 0.220, 0.198, 0.030, 0.016, 0.035, 2.0),
    ("ginkgo", "Kit_Trunk_Ginkgo", "Ginkgo_Bark", "bark_ginkgo.jpg", 0.205, 0.188, 0.022, -0.014, 0.025, 2.0),
    ("camphor", "Kit_Trunk_Camphor", "Camphor_Bark", "bark_camphor.jpg", 0.262, 0.232, 0.036, 0.018, 0.050, 2.0),
    ("willow", "Kit_Trunk_Willow", "Willow_Bark", "bark_willow.jpg", 0.268, 0.236, 0.075, -0.030, 0.060, 2.0),
]


def flat_cap(mb, pts, sides, mat=0, up=True):
    """flat fan cap exactly at pts[-1] (no extra tip extension)"""
    p_end = Vector(pts[-1])
    base = len(mb.verts) - sides
    cidx = len(mb.verts)
    mb.verts.append(p_end.copy())
    last = [Vector(mb.verts[base + j]) for j in range(sides)]
    for j in range(sides):
        j2 = (j + 1) % sides
        if up:
            mb.add_face([base + j, base + j2, cidx], [(j / sides, 0.0), ((j + 1) / sides, 0.0), ((j + 0.5) / sides, 0.05)], mat=mat, smooth=True)
        else:
            mb.add_face([base + j2, base + j, cidx], [((j + 1) / sides, 0.0), (j / sides, 0.0), ((j + 0.5) / sides, 0.05)], mat=mat, smooth=True)


def make_trunk(rng, r_base, r_top, cx, cy, lobe, u_tiles, length=3.0, sides=8, rings=9, phase=0.0):
    mb = bv.MB()
    ctrl = [(0, 0, 0.0), (0.0, 0.0, 0.45), (cx * 0.40, cy * 0.40, 1.45), (cx * 0.88, cy * 0.88, 2.45), (cx, cy, length)]
    pts = bv.catmull([Vector(c) for c in ctrl], rings)
    pts[0].z = 0.0
    pts[-1].z = length
    radii = [r_top + (r_base - r_top) * (1.0 - i / rings) ** 0.92 for i in range(rings + 1)]
    bv.add_tube(mb, pts, radii, sides=sides, mat=0, u_tiles=u_tiles, v_scale=1.10, cap_end=False, cap_start=False,
                lobe=lobe, lobe_n=3, lobe_phase=phase)
    flat_cap(mb, pts, sides, up=True)
    return mb


# ----------------------------------------------------------------------------
#  branch modules
# ----------------------------------------------------------------------------
def build_branch_pine(rng):
    mb = bv.MB()
    az0 = radians(20)
    main = bv.grow((0, 0, 0), az0, [(0, 34), (0.5, 14), (1, -4)], 1.55, segs=7, wiggle=0.05, rng=rng)
    bv.add_tube(mb, main, bv.taper(0.072, 0.022, 8), sides=6, mat=0, u_tiles=1.0, v_scale=1.0, cap_end=True, tip_len=0.04, lobe=0.04, lobe_n=3)
    for s, sd in ((0.30, 1), (0.48, -1), (0.66, 1), (0.84, -1)):
        p, tg = bv.sample_path(main, s)
        az = az0 + sd * radians(rng.uniform(38, 62))
        sp = bv.grow(p, az, [(0, rng.uniform(14, 30)), (0.5, rng.uniform(2, 14)), (1, rng.uniform(-12, 2))], rng.uniform(0.55, 0.82), segs=4, wiggle=0.06, rng=rng)
        bv.add_tube(mb, sp, bv.taper(0.020, 0.007, 5), sides=4, mat=0, u_tiles=1.0, v_scale=0.9, cap_end=True, tip_len=0.025)
        p2, _ = bv.sample_path(sp, 0.55)
        tp = bv.grow(p2, az + sd * radians(rng.uniform(25, 50)), [(0, rng.uniform(8, 22)), (1, rng.uniform(-14, 0))], rng.uniform(0.33, 0.50), segs=3, wiggle=0.06, rng=rng)
        bv.add_tube(mb, tp, bv.taper(0.011, 0.004, 4), sides=3, mat=0, u_tiles=1.0, v_scale=0.7, cap_end=True, tip_len=0.02)
        # tip cluster: 2 short twigs
        for k in range(2):
            tp2 = bv.grow(sp[-1], az + (k * 2 - 1) * radians(rng.uniform(24, 46)), [(0, rng.uniform(6, 20)), (1, rng.uniform(-16, -2))], rng.uniform(0.32, 0.46), segs=3, wiggle=0.07, rng=rng)
            bv.add_tube(mb, tp2, bv.taper(0.010, 0.004, 4), sides=3, mat=0, u_tiles=1.0, v_scale=0.7, cap_end=True, tip_len=0.02)
    return mb


def build_branch_fir(rng):
    mb = bv.MB()
    az0 = radians(-15)
    main = bv.grow((0, 0, 0), az0, [(0, 8), (0.5, -6), (1, -26)], 1.25, segs=5, wiggle=0.04, rng=rng)
    bv.add_tube(mb, main, bv.taper(0.036, 0.010, 6), sides=5, mat=0, u_tiles=1.0, v_scale=0.9, cap_end=True, tip_len=0.025, lobe=0.03)
    for s, sd in ((0.22, 1), (0.34, -1), (0.46, 1), (0.58, -1), (0.70, 1), (0.82, -1), (0.94, 1)):
        p, tg = bv.sample_path(main, s)
        az = az0 + sd * radians(rng.uniform(40, 66))
        L = rng.uniform(0.42, 0.64) * (1.0 - 0.45 * s)
        sp = bv.grow(p, az, [(0, rng.uniform(-2, 10)), (0.5, rng.uniform(-10, 2)), (1, rng.uniform(-30, -14))], L, segs=3, wiggle=0.06, rng=rng)
        bv.add_tube(mb, sp, bv.taper(0.012, 0.0045, 4), sides=3, mat=0, u_tiles=1.0, v_scale=0.6, cap_end=True, tip_len=0.018)
    return mb


def build_branch_broadleaf(rng):
    mb = bv.MB()
    az0 = radians(15)
    main = bv.grow((0, 0, 0), az0, [(0, 56), (0.5, 41), (1, 24)], 1.85, segs=7, wiggle=0.06, rng=rng)
    bv.add_tube(mb, main, bv.taper(0.078, 0.026, 8), sides=6, mat=0, u_tiles=1.0, v_scale=1.0, cap_end=True, tip_len=0.04, lobe=0.045, lobe_n=3)
    for s, sd in ((0.32, 1), (0.52, -1), (0.72, 1), (0.92, -1)):
        p, tg = bv.sample_path(main, s)
        az = az0 + sd * radians(rng.uniform(32, 56))
        e0 = rng.uniform(24, 38)
        sp = bv.grow(p, az, [(0, e0), (0.5, e0 - 12), (1, rng.uniform(0, 12))], rng.uniform(0.78, 1.05) * (0.75 + 0.3 * sin(pi * s)), segs=4, wiggle=0.07, rng=rng)
        bv.add_tube(mb, sp, bv.taper(0.026, 0.010, 5), sides=4, mat=0, u_tiles=1.0, v_scale=0.85, cap_end=True, tip_len=0.025)
        for w, sd2 in ((0, 1), (1, -1)):
            if s > 0.8 and w == 1:
                continue
            p2, _ = bv.sample_path(sp, 0.42 + 0.34 * w)
            tp = bv.grow(p2, az + sd * sd2 * radians(rng.uniform(28, 54)), [(0, rng.uniform(12, 28)), (1, rng.uniform(-10, 6))], rng.uniform(0.34, 0.52), segs=3, wiggle=0.07, rng=rng)
            bv.add_tube(mb, tp, bv.taper(0.011, 0.004, 4), sides=3, mat=0, u_tiles=1.0, v_scale=0.7, cap_end=True, tip_len=0.02)
    return mb


def build_branch_willow(rng):
    mb = bv.MB()
    az0 = radians(10)
    main = bv.grow((0, 0, 0), az0, [(0, 66), (0.45, 54), (0.75, 18), (1, -30)], 2.10, segs=8, wiggle=0.055, rng=rng)
    bv.add_tube(mb, main, bv.taper(0.085, 0.026, 9), sides=6, mat=0, u_tiles=1.0, v_scale=1.0, cap_end=True, tip_len=0.04, lobe=0.05, lobe_n=3)
    for s, sd in ((0.36, 1), (0.58, -1), (0.80, 1)):
        p, tg = bv.sample_path(main, s)
        az = az0 + sd * radians(rng.uniform(32, 58))
        sp = bv.grow(p, az, [(0, rng.uniform(16, 28)), (0.5, rng.uniform(0, 8)), (1, rng.uniform(-42, -28))], rng.uniform(1.05, 1.35), segs=5, wiggle=0.06, rng=rng)
        bv.add_tube(mb, sp, bv.taper(0.030, 0.011, 6), sides=4, mat=0, u_tiles=1.0, v_scale=0.9, cap_end=True, tip_len=0.03)
        for w in range(2):
            p2, _ = bv.sample_path(sp, 0.42 + 0.3 * w)
            tp = bv.grow(p2, az + (w * 2 - 1) * radians(rng.uniform(26, 50)), [(0, rng.uniform(4, 16)), (1, rng.uniform(-48, -30))], rng.uniform(0.55, 0.85), segs=3, wiggle=0.06, rng=rng)
            bv.add_tube(mb, tp, bv.taper(0.012, 0.005, 4), sides=3, mat=0, u_tiles=1.0, v_scale=0.7, cap_end=True, tip_len=0.02)
    return mb


# ----------------------------------------------------------------------------
#  bamboo culm module
# ----------------------------------------------------------------------------
def make_culm(rng, n_int=5, length=3.0, r0=0.046, r1=0.038, sides=6, lean=0.06, phase=0.0):
    mb = bv.MB()
    wts = [0.80 + 0.35 * sin(pi * (j + 0.5) / n_int) for j in range(n_int)]
    cum = [0.0]
    for w in wts:
        cum.append(cum[-1] + w)
    tf = [c / cum[-1] for c in cum]

    def center_at(t):
        return Vector((lean * (t ** 1.9) + 0.012 * sin(t * 5.0 + phase) * t, 0.012 * cos(t * 4.2 + phase) * t, length * t))

    pts, radii, vs = [], [], []
    for j in range(n_int):
        t0, t1 = tf[j], tf[j + 1]
        for fr, rf in ((0.04, 1.16), (0.45, 0.985), (0.955, 1.01)):
            tt = t0 + (t1 - t0) * fr
            pts.append(center_at(tt))
            vs.append(j + fr)
            radii.append((r0 + (r1 - r0) * tt) * rf)
    pts.append(center_at(1.0))
    vs.append(float(n_int))
    radii.append(r1 * 0.92)
    bv.add_tube(mb, pts, radii, sides=sides, mat=0, u_tiles=1.0, v_list=vs, cap_end=False)
    flat_cap(mb, pts, sides, up=True)
    return mb


# ----------------------------------------------------------------------------
#  leaf-card sets
# ----------------------------------------------------------------------------
LEAFCARDS = [
    # key, Type, 512 atlas, cutoff, rough, spec, variants, w, h, pivot
    ("pine", "Pine", "leaves_pine_384.png", 0.42, 0.62, 0.28, 4, 1.0, 1.0, "bottom"),
    ("fir", "Fir", "leaves_fir_384.png", 0.42, 0.58, 0.32, 4, 1.0, 1.0, "bottom"),
    ("maple", "Maple", "leaves_maple_384.png", 0.40, 0.64, 0.26, 4, 1.0, 1.0, "bottom"),
    ("ginkgo", "Ginkgo", "leaves_ginkgo_384.png", 0.40, 0.62, 0.28, 4, 1.0, 1.0, "bottom"),
    ("camphor", "Camphor", "leaves_camphor_384.png", 0.40, 0.46, 0.45, 4, 1.0, 1.0, "bottom"),
    ("willow", "Willow", "leaves_willow_384.png", 0.38, 0.58, 0.32, 3, 1.0, 3.0, "top"),
    ("bamboo", "Bamboo", "leaves_bamboo_384.png", 0.40, 0.48, 0.42, 4, 1.0, 1.0, "bottom"),
    ("shrub", "Shrub", "leaves_shrub_384.png", 0.40, 0.52, 0.36, 4, 1.0, 1.0, "bottom"),
]


def build_leafcard_set(key, Type, atlas_file, cutoff, rough, spec, nvar, w, h, pivot):
    mat = bv.new_leaf_mat("Kit_Leaf_" + Type, "kit384/" + atlas_file, cutoff=cutoff, rough=rough, spec=spec)
    atlas = bv.Atlas(3, 1, 1023, 1024) if key == "willow" else bv.Atlas(2, 2)
    items = []
    spacing = w * 1.22
    for i in range(nvar):
        mb = bv.MB()
        cell = atlas.cell(i)
        letter = "ABCD"[i]
        if pivot == "bottom":
            right = Vector((1, 0, 0))
            up = Vector((0, 0, 1))
            ctr = Vector((0, 0, h * 0.5))
            bv.add_card(mb, ctr, right, up, w, h, cell, mat=0, cols=2, rows=2, cup=0.10, arch=0.06)
        else:  # top attach, hangs down (-Z Blender -> -Y glTF); faces +Z in glTF
            right = Vector((-1, 0, 0))
            up = Vector((0, 0, -1))
            ctr = Vector((0, 0, -h * 0.5))
            bv.add_card(mb, ctr, right, up, w, h, cell, mat=0, cols=2, rows=3, cup=0.08, arch=0.05)
        xoff = (i - (nvar - 1) / 2.0) * spacing
        items.append(("LeafCard_%s_%s" % (Type, letter), mb, [mat], (xoff, 0.0, 0.0)))
    return items, {"Kit_Leaf_" + Type: cutoff}


# ----------------------------------------------------------------------------
#  main
# ----------------------------------------------------------------------------
def main():
    t0 = time.time()
    stats = {}
    rng = random.Random(4242)

    # 1) trunk modules
    for (key, root, mat_name, tex, rb, rt, cx, cy, lobe, ut) in TRUNKS:
        bv.reset_scene()
        mat = bv.new_bark_mat(mat_name, tex, rough=0.90, spec=0.22)
        mb = make_trunk(rng, rb, rt, cx, cy, lobe, ut, phase=rng.uniform(0, 6.28))
        out = os.path.join(KIT_DIR, "trunk_%s.glb" % key)
        st = export_group(root, [("Trunk_%s" % key.capitalize(), mb, [mat], (0, 0, 0))], out, {},
                          extras={"module": "trunk 3.0 m", "pivot": "base centre (0,0,0)", "grows": "+Y", "stack_hint": "stack every 3.0 m along +Y, rotate around Y"})
        st["note"] = "3.0 m stackable trunk module, r %.3f->%.3f m, pivot base centre, grows +Y" % (rb, rt)
        stats["trunk_%s" % key] = st
        print("[kit] %-20s tris=%4d  %6.1f KB" % ("trunk_%s.glb" % key, st["tris"], st["bytes"] / 1024.0))

    # 2) branch modules
    branches = [
        ("pine", "Kit_Branch_Pine", "Pine_Bark", "bark_pine.jpg", build_branch_pine, "pine limb 1.55 m + 4 secondary + twigs"),
        ("fir", "Kit_Branch_Fir", "Fir_Bark", "bark_fir.jpg", build_branch_fir, "fir branch 1.25 m + 7 drooping branchlets"),
        ("broadleaf", "Kit_Branch_Broadleaf", "Camphor_Bark", "bark_camphor.jpg", build_branch_broadleaf, "broadleaf limb 1.85 m + 4 secondaries + twigs"),
        ("willow", "Kit_Branch_Willow", "Willow_Bark", "bark_willow.jpg", build_branch_willow, "willow arching limb 2.1 m + 3 drooping secondaries + twigs"),
    ]
    for (key, root, mat_name, tex, fn, note) in branches:
        bv.reset_scene()
        mat = bv.new_bark_mat(mat_name, tex, rough=0.90, spec=0.22)
        mb = fn(random.Random(900 + len(stats)))
        out = os.path.join(KIT_DIR, "branch_%s.glb" % key)
        st = export_group(root, [("Branch_%s" % key.capitalize(), mb, [mat], (0, 0, 0))], out, {},
                          extras={"module": note, "pivot": "attachment point (0,0,0)", "grows": "+Y", "leaf_shell": "attach leafcard_*.glb cards at twig tips"})
        st["note"] = note + "; pivot at attachment, grows +Y"
        stats["branch_%s" % key] = st
        print("[kit] %-20s tris=%4d  %6.1f KB" % ("branch_%s.glb" % key, st["tris"], st["bytes"] / 1024.0))

    # 3) bamboo culm module
    bv.reset_scene()
    mat = bv.new_bark_mat("Bamboo_Culm", "bamboo_culm.jpg", rough=0.45, spec=0.45)
    mb = make_culm(random.Random(77))
    out = os.path.join(KIT_DIR, "bamboo_culm.glb")
    st = export_group("Kit_BambooCulm", [("BambooCulm", mb, [mat], (0, 0, 0))], out, {},
                      extras={"module": "3.0 m jointed culm (5 internodes)", "pivot": "base centre (0,0,0)", "grows": "+Y", "stack_hint": "stack every 3.0 m, lean slightly for clumps"})
    st["note"] = "3.0 m jointed bamboo culm (5 internodes), pivot base centre, grows +Y"
    stats["bamboo_culm"] = st
    print("[kit] %-20s tris=%4d  %6.1f KB" % ("bamboo_culm.glb", st["tris"], st["bytes"] / 1024.0))

    # 4) leaf-card sets
    for (key, Type, atlas_file, cutoff, rough, spec, nvar, w, h, pivot) in LEAFCARDS:
        bv.reset_scene()
        items, cuts = build_leafcard_set(key, Type, atlas_file, cutoff, rough, spec, nvar, w, h, pivot)
        out = os.path.join(KIT_DIR, "leafcard_%s.glb" % key)
        st = export_group("Kit_LeafCards_" + Type, items, out, cuts,
                          extras={"module": "leaf-cluster alpha cards (%d variants)" % nvar,
                                  "pivot": ("bottom-centre of each card" if pivot == "bottom" else "top attach point of each strand"),
                                  "card_size_m": [w, h], "axis": "faces +Z, up +Y", "atlas": "384 px RGBA (kit384)", "alpha": "MASK cutoff %.2f" % cutoff})
        st["note"] = "%d curved leaf-cluster cards (%.1f x %.1f m, pivot %s)" % (nvar, w, h, pivot)
        st["card_size_m"] = [w, h]
        st["pivot"] = pivot
        stats["leafcard_%s" % key] = st
        print("[kit] %-20s tris=%4d  %6.1f KB  objs=%d" % ("leafcard_%s.glb" % key, st["tris"], st["bytes"] / 1024.0, len(st["objects"])))

    # 5) extra moss rocks
    for (key, root, radii, seed, subdiv, uv_scale) in [
        ("rock_moss_small", "Kit_Rock_Moss_Small", (0.30, 0.27, 0.22), 301, 3, 1.0),
        ("rock_moss_medium", "Kit_Rock_Moss_Medium", (0.52, 0.46, 0.36), 302, 4, 1.25),
    ]:
        bv.reset_scene()
        mat = bv.new_bark_mat("Rock_Moss", "rock_moss.jpg", rough=0.88, spec=0.28)
        mb = bv.MB()
        bv.add_boulder(mb, Vector((0, 0, 0)), radii, seed=seed, subdiv=subdiv, uv_scale=uv_scale, uv_off=(0.2, 0.3))
        out = os.path.join(KIT_DIR, key + ".glb")
        st = export_group(root, [("Rock_" + key.split("_")[-1].capitalize(), mb, [mat], (0, 0, 0))], out, {},
                          extras={"module": "mossy boulder scatter piece", "pivot": "ground centre (0,0,0)", "approx_size_m": [round(2 * radii[0] * 1.15, 2), round(radii[2] * 1.9, 2)]})
        st["note"] = "mossy boulder, pivot ground centre, ~%.1f m wide" % (2 * radii[0] * 1.15)
        stats[key] = st
        print("[kit] %-20s tris=%4d  %6.1f KB" % (key + ".glb", st["tris"], st["bytes"] / 1024.0))

    with open(KIT_STATS, "w", encoding="utf-8") as f:
        json.dump(stats, f, indent=1)
    tot_tris = sum(v["tris"] for v in stats.values())
    tot_bytes = sum(v["bytes"] for v in stats.values())
    print("[kit] TOTAL %d GLBs  tris=%d  %.2f MB  (%.1fs)" % (len(stats), tot_tris, tot_bytes / 1048576.0, time.time() - t0))


if __name__ == "__main__":
    main()
