"""
wh_helm.py — the hero: an 8-spoke turned-mahogany ship's wheel with polished brass
handles, brass rim inlays, a turned hub and an engraved '枫桥' brass badge.

Coordinate contract (verified by verify_glb.py):
  * Object HELM is a child of the identity root empty "Wheelhouse".
  * Origin = hub centre = Blender (0, 3.06, 3.90) -> glTF (0, 3.90, -3.06).
  * Rest rotation = +10 deg about local X (top of the wheel leans toward the bow / away
    from the helmsman, face normal tilted 10 deg upward toward the eye).
    -> glTF node quaternion = (sin 5deg, 0, 0, cos 5deg) = (0.08716, 0, 0, 0.99619).
  * Geometry is authored in the object's local frame: x = port(+)/starboard(-),
    y = local FRONT (toward the helmsman / +Z glTF-local), z = wheel-plane up.
    Spinning about local Z therefore rotates the wheel exactly in its own plane
    (three.js: helm.rotation.z = steer * 4.6  -> XYZ Euler = Rx(10deg) * Rz(steer)).
"""
import math
from math import pi, sin, cos, radians
from mathutils import Vector
from wh_core import Builder

HUB = Vector((0.0, 3.06, 3.90))
TILT = radians(10.0)
R_RIM = 0.386


def _spoke_profiles():
    wood = [(0.048, 0.0), (0.048, 0.030), (0.060, 0.034), (0.074, 0.034), (0.084, 0.028), (0.100, 0.023), (0.120, 0.019),
            (0.150, 0.0165), (0.175, 0.0185), (0.192, 0.0225), (0.208, 0.0205), (0.222, 0.0175), (0.260, 0.0165),
            (0.310, 0.0175), (0.345, 0.0205), (0.368, 0.0245), (0.395, 0.0270), (0.420, 0.0270), (0.428, 0.0230), (0.428, 0.0)]
    collar = [(0.058, 0.0), (0.058, 0.031), (0.061, 0.0355), (0.068, 0.0365), (0.076, 0.0365), (0.080, 0.0315), (0.086, 0.0305),
              (0.090, 0.0345), (0.097, 0.0345), (0.100, 0.0300), (0.104, 0.0250), (0.104, 0.0)]
    grip = [(0.418, 0.0), (0.418, 0.0265), (0.426, 0.0315), (0.434, 0.0345), (0.442, 0.0335), (0.449, 0.0285), (0.455, 0.0242),
            (0.463, 0.0232), (0.471, 0.0250), (0.479, 0.0286), (0.487, 0.0302), (0.495, 0.0292), (0.502, 0.0257), (0.508, 0.0232),
            (0.514, 0.0246), (0.520, 0.0252), (0.526, 0.0222), (0.531, 0.0168), (0.535, 0.0102), (0.537, 0.0050), (0.538, 0.0)]
    return wood, collar, grip


def build_helm(coll, root, out):
    B = Builder("HELM", coll, seed=201)
    AX = Vector((0, 1, 0))          # local front (+Y local = toward helmsman)

    # ---- rim: turned ring (revolved closed profile, 72 segments) ----
    rim = [(-0.019, 0.3620), (-0.026, 0.3675), (-0.029, 0.3800), (-0.0265, 0.3960), (-0.0185, 0.4090), (-0.0075, 0.4158),
           (0.0, 0.4170), (0.0075, 0.4158), (0.0185, 0.4090), (0.0265, 0.3960), (0.029, 0.3800), (0.026, 0.3675),
           (0.019, 0.3620), (0.0115, 0.3570), (0.0, 0.3552), (-0.0115, 0.3570)]
    B.lathe(rim, (0, 0, 0), AX, "WH_Mahogany", seg=72, caps=False, profile_closed=True, uv_k=0.70)
    # brass inlay rings on the rim
    B.torus((0, 0.0, 0), AX, 0.4125, 0.0072, "WH_BrassBright", major=72, minor=10)
    B.torus((0, 0.0, 0), AX, 0.3775, 0.0042, "WH_Brass", major=72, minor=8)
    B.torus((0, 0.0266, 0), AX, 0.4020, 0.0038, "WH_BrassAged", major=72, minor=8)
    B.torus((0, -0.0266, 0), AX, 0.4020, 0.0038, "WH_BrassAged", major=72, minor=8)
    # delicate carved rope bead running inside the inner rim
    B.torus((0, 0.0, 0), AX, 0.3520, 0.0050, "WH_BrassAged", major=72, minor=8)

    # ---- 8 spokes (offset 22.5 deg so no handle sits dead-centre vertically) ----
    wood, collar, grip = _spoke_profiles()
    for k in range(8):
        phi = k * pi / 4.0 + radians(22.5)
        rd = Vector((cos(phi), 0.0, sin(phi)))
        # carved wooden spoke
        B.lathe(wood, (0, 0, 0), rd, "WH_Mahogany", seg=16, caps=True, uv_k=0.80)
        # brass collar where the spoke leaves the hub
        B.lathe(collar, (0, 0, 0), rd, "WH_Brass", seg=18, caps=True)
        # polished brass turned handle / grip beyond the rim
        B.lathe(grip, (0, 0, 0), rd, "WH_BrassBright", seg=20, caps=True)
        # small brass rosette where the spoke meets the rim on the front side
        c = rd * 0.386 + AX * 0.0275
        B.lathe([(0.0, 0.0), (0.0, 0.024), (0.004, 0.025), (0.007, 0.019), (0.010, 0.012), (0.012, 0.0)], c, AX, "WH_Brass", seg=14, caps=False)

    # ---- hub: turned mahogany drum + brass bands + stepped brass boss + badge ----
    hub = [(-0.078, 0.0), (-0.078, 0.040), (-0.071, 0.064), (-0.058, 0.076), (-0.036, 0.0805), (0.0, 0.082), (0.030, 0.0805),
           (0.050, 0.073), (0.060, 0.062), (0.064, 0.050), (0.064, 0.0)]
    B.lathe(hub, (0, 0, 0), AX, "WH_Mahogany", seg=40, caps=False, uv_k=0.85)
    B.torus((0, -0.060, 0), AX, 0.0775, 0.0070, "WH_Brass", major=40, minor=10)
    B.torus((0, 0.050, 0), AX, 0.0745, 0.0065, "WH_Brass", major=40, minor=10)
    # stepped brass front boss
    boss = [(0.058, 0.0), (0.058, 0.061), (0.061, 0.066), (0.067, 0.066), (0.071, 0.060), (0.075, 0.059), (0.078, 0.056), (0.078, 0.050), (0.078, 0.0)]
    B.lathe(boss, (0, 0, 0), AX, "WH_Brass", seg=40, caps=True)
    B.torus((0, 0.0765, 0), AX, 0.0545, 0.0042, "WH_BrassBright", major=40, minor=8)
    # 12 small rivets around the boss
    for k in range(12):
        a = k * pi / 6.0
        p = Vector((cos(a) * 0.0585, 0.0785, sin(a) * 0.0585))
        B.sphere(p, (0.0042, 0.0030, 0.0042), "WH_BrassBright", seg_u=10, seg_v=6)
    # engraved '枫桥' badge disc (unit UV)
    B.disc(Vector((0, 0.0788, 0)), Vector((-1, 0, 0)), Vector((0, 0, 1)), 0.0535, "WH_HubBadge", seg=48)

    # ---- rear axle shaft reaching into the pedestal ----
    axle = [(-0.300, 0.0), (-0.300, 0.023), (-0.286, 0.030), (-0.240, 0.030), (-0.222, 0.037), (-0.120, 0.041), (-0.090, 0.050), (-0.074, 0.060), (-0.074, 0.0)]
    B.lathe(axle, (0, 0, 0), AX, "WH_BrassAged", seg=24, caps=True)
    B.torus((0, -0.238, 0), AX, 0.031, 0.006, "WH_Brass", major=24, minor=8)

    ob = B.finish(parent=root, rot=(TILT, 0.0, 0.0))
    ob.location = HUB
    out.append(ob)
    return ob
