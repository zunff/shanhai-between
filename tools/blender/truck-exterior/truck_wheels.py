# -*- coding: utf-8 -*-
"""
truck_wheels.py — procedural heavy-truck wheels (tire + lugs + rim + lug nuts + hubcap + sidewall decal).
All geometry is generated around the local origin (wheel centre); the X axis is the spin axis.
A wheel MB is then attached to an object whose origin = wheel centre, rotation identity, scale 1.
"""
import math
from math import pi, sin, cos, radians
from mathutils import Vector, Matrix
from truck_common import MB, T, rot_x, rot_y, rot_z

# tyre cross-section fractions: (x / half_width, radius / R) from inboard to outboard
TIRE_PROFILE = [
    (-1.020, 0.585), (-1.025, 0.700), (-1.000, 0.820), (-0.970, 0.900),
    (-0.900, 0.952), (-0.820, 0.973), (-0.750, 0.975),
    (0.750, 0.975), (0.820, 0.973), (0.900, 0.952),
    (0.970, 0.900), (1.000, 0.820), (1.025, 0.700), (1.020, 0.585),
]

# tread lug rows: (x offset as fraction of half width, skew rad, axial width frac, tangential length, count, phase)
LUG_ROWS = [
    (-0.55, +0.26, 0.50, 0.074, 38, 0.0),
    (0.00, 0.00, 0.30, 0.066, 38, 0.5),
    (+0.55, -0.26, 0.50, 0.074, 38, 0.0),
]


def build_wheel_mb(name, R=0.52, tire_w=0.15, dual=False, side="L", decal=True, simple=False):
    """Return MB centred at the wheel centre. side='L' => outer face toward +X, 'R' => -X."""
    mb = MB(name)
    sgn = 1.0 if side == "L" else -1.0
    h = tire_w / 2.0
    raw_centers = [-0.145, 0.145] if dual else [0.0]
    centers = [c * sgn for c in raw_centers]
    outer_tc = centers[-1]

    # ---- tyres ---------------------------------------------------------------
    for tc in centers:
        profile = [(tc + fx * h, fr * R) for (fx, fr) in TIRE_PROFILE]
        mb.revolve_x(profile, "M_TireRubber", segs=36, uv_tile=(4.0, 1.0))
        # rim barrel inside the tyre
        mb.revolve_x([(tc - 0.97 * h, 0.296), (tc - 0.90 * h, 0.301),
                      (tc + 0.90 * h, 0.301), (tc + 0.97 * h, 0.296)], "M_Steel", segs=28)

    # ---- tread lugs ----------------------------------------------------------
    # outer lug radius R-0.001; the corner radius of a lug stays just inside R so the tyre rests on y=0
    lug_r = R - 0.011
    lug_h = 0.020
    for (xf, skew, wfrac, tlen, count, phase) in LUG_ROWS:
        for k in range(count):
            a = 2 * pi * (k + phase) / count
            pos = (outer_tc + xf * h * sgn, lug_r * cos(a), lug_r * sin(a))
            M = T(*pos) @ rot_x(a) @ rot_y(skew)
            mb.box((0, 0, 0), (wfrac * h, lug_h, tlen), "M_Rubber", bevel=0.0, matrix=M)

    # ---- outer rim -----------------------------------------------------------
    outmax = outer_tc + 1.025 * h * sgn        # outermost sidewall x of the outer tyre
    xf = outmax - 0.048 * sgn                   # recessed rim face plane
    # bead flange ring
    fl = [
        (outmax - 0.010 * sgn, 0.284), (outmax - 0.010 * sgn, 0.316),
        (outmax + 0.002 * sgn, 0.336), (outmax + 0.014 * sgn, 0.332),
        (outmax + 0.016 * sgn, 0.300), (outmax + 0.004 * sgn, 0.293),
    ]
    mb.revolve_x(fl, "M_Chrome", segs=40)
    # deep dish wall between flange and face
    mb.revolve_x([(xf, 0.298), (outmax - 0.020 * sgn, 0.300)], "M_Stainless", segs=36)
    # textured face
    mb.disc_uv((xf, 0.0, 0.0), 0.300, sgn, "M_RimFace", u_radius=0.300, u_fill=0.5, segs=48)

    if not simple:
        # 10 lug nuts on the bolt circle
        for k in range(10):
            a = 2 * pi * (k + 0.5) / 10
            y, z = 0.158 * cos(a), 0.158 * sin(a)
            mb.cyl((xf + 0.001 * sgn, y, z), (xf + 0.050 * sgn, y, z), 0.0235, 0.0225, "M_Chrome", segs=6, caps=True)
            mb.cyl((xf + 0.050 * sgn, y, z), (xf + 0.058 * sgn, y, z), 0.0125, 0.0125, "M_Stainless", segs=8, caps=True)
        # hub + hubcap badge
        mb.cyl((xf + 0.001 * sgn, 0, 0), (xf + 0.062 * sgn, 0, 0), 0.086, 0.076, "M_Chrome", segs=32, caps=True)
        mb.revolve_x([(xf + 0.062 * sgn, 0.076), (xf + 0.066 * sgn, 0.076),
                      (xf + 0.066 * sgn, 0.064)], "M_Stainless", segs=32)
        mb.disc_uv((xf + 0.0675 * sgn, 0.0, 0.0), 0.062, sgn, "M_HubCap", u_radius=0.062, u_fill=0.5, segs=32)

    # ---- inboard side --------------------------------------------------------
    if dual:
        inner_tc = centers[0]
        inmax = inner_tc - 1.025 * h * sgn
        xf_in = inmax + 0.046 * sgn
        mb.revolve_x([(inmax - 0.004 * sgn, 0.293), (inmax + 0.010 * sgn, 0.330),
                      (inmax - 0.012 * sgn, 0.300), (inmax - 0.012 * sgn, 0.284)], "M_Stainless", segs=32)
        if not simple:
            mb.disc_uv((xf_in, 0.0, 0.0), 0.300, -sgn, "M_RimFace", u_radius=0.300, u_fill=0.5, segs=40)
            for k in range(10):
                a = 2 * pi * (k + 0.5) / 10
                y, z = 0.158 * cos(a), 0.158 * sin(a)
                mb.cyl((xf_in - 0.001 * sgn, y, z), (xf_in - 0.042 * sgn, y, z), 0.0235, 0.0225, "M_Chrome", segs=6, caps=True)
            mb.cyl((xf_in - 0.001 * sgn, 0, 0), (xf_in - 0.050 * sgn, 0, 0), 0.082, 0.072, "M_Chrome", segs=24, caps=True)
        else:
            mb.disc_uv((xf_in, 0.0, 0.0), 0.300, -sgn, "M_Stainless", u_radius=0.300, u_fill=0.5, segs=28)
    else:
        # close the inboard opening of a single wheel with a dark steel cover
        xin = -1.00 * h * sgn
        mb.revolve_x([(xin, 0.296), (xin + 0.012 * sgn, 0.280)], "M_Steel", segs=24)
        mb.disc_uv((xin - 0.001 * sgn, 0.0, 0.0), 0.280, -sgn, "M_Steel", u_radius=0.280, u_fill=0.5, segs=24)

    # ---- sidewall lettering decal (non-mirrored on both sides, rotates with the wheel)
    if decal:
        xdec = outmax + 0.0025 * sgn
        hs = R  # decal square half-size = tyre radius
        if sgn > 0:
            corners = [(xdec, -hs, -hs), (xdec, hs, -hs), (xdec, hs, hs), (xdec, -hs, hs)]
        else:
            corners = [(xdec, hs, -hs), (xdec, -hs, -hs), (xdec, -hs, hs), (xdec, hs, hs)]
        mb.plane_uv(corners, [(0, 0), (1, 0), (1, 1), (0, 1)], "M_TireDecal")
    return mb


def wheel_object(mb, location, collection, sharp=42.0):
    from truck_common import mb_to_object
    ob = mb_to_object(mb, collection, sharp_angle=sharp)
    ob.location = location
    return ob
