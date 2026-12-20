# -*- coding: utf-8 -*-
"""
truck_trailer.py — 13.2 m refrigerated semi-trailer ("SH-0427") for 《山海之间》.

Trailer-local Blender coordinates (origin = kingpin / fifth-wheel coupling point):
    +X = truck LEFT, -Y = FRONT, +Z = up.
    glTF trailer-local: (x, y, z) = (X, Z, -Y):  box front z=+1.0, rear z=-12.2,
    box y=+0.10..+2.90, wheel centres y=-0.86, z=-8.95/-10.05/-11.15, ground at y=-1.36.
    When coupled: trailer root is placed at Blender (0, +1.05, +1.36), i.e. glTF (0, 1.36, -1.05).
"""
import math
from math import pi, sin, cos, sqrt, radians
from mathutils import Vector, Matrix
from truck_common import (MB, T, rot_x, rot_y, rot_z, side_plane, front_plane, rear_plane,
                          round_panel_y, rounded_strip_y, arc_fender, uv_cylinder_y)
from truck_wheels import build_wheel_mb

FRONT_Y = -1.00
REAR_Y = 12.20
BOX_BOT = 0.10
BOX_TOP = 2.90
HALF_W = 1.26

TRAILER_WHEEL_Y = (8.95, 10.05, 11.15)
TRAILER_WHEEL_Z = -0.86
TRAILER_WHEEL_R = 0.50
TRAILER_WHEEL_X = 1.08


def build_trailer(mbs):
    def M(n):
        if n not in mbs:
            mbs[n] = MB(n)
        return mbs[n]

    # ================================================================== BODY SHELL
    body = M("trailer_body")
    # rounded box loft (front -> rear, y increasing? loft expects rear->front (decreasing Y) for outward normals;
    # materials are double sided so ordering only affects normals sign - keep rear -> front).
    stations = [
        # (y, zb, zt, a, rt, rb)
        (12.20, 0.165, 2.835, 1.17, 0.085, 0.075),
        (12.15, 0.115, 2.885, 1.225, 0.11, 0.09),
        (12.06, 0.100, 2.900, 1.255, 0.13, 0.10),
        (11.70, BOX_BOT, BOX_TOP, HALF_W, 0.13, 0.10),
        (9.00, BOX_BOT, BOX_TOP, HALF_W, 0.13, 0.10),
        (6.00, BOX_BOT, BOX_TOP, HALF_W, 0.13, 0.10),
        (3.00, BOX_BOT, BOX_TOP, HALF_W, 0.13, 0.10),
        (0.20, BOX_BOT, BOX_TOP, HALF_W, 0.13, 0.10),
        (-0.75, BOX_BOT, BOX_TOP, HALF_W, 0.13, 0.10),
        (-0.93, 0.100, 2.900, 1.255, 0.13, 0.10),
        (-0.975, 0.115, 2.885, 1.225, 0.11, 0.09),
        (-1.00, 0.165, 2.835, 1.17, 0.085, 0.075),
    ]
    rings = []
    from truck_common import rounded_rect_loop
    for (y, zb, zt, a, rt, rb) in stations:
        loop = rounded_rect_loop(a, zb, zt, rt, rb, n_arc=4, n_side=2, n_top=6)
        rings.append([(px, y, pz) for (px, pz) in loop])
    body.loft(rings, lambda c, q: "M_CreamMatte", cap_start="M_CreamMatte", cap_end="M_CreamMatte")

    # roof bows (subtle transverse ribs)
    for k in range(10):
        yy = 0.15 + k * 1.28
        body.box((0, yy, 2.906), (2.16, 0.045, 0.012), "M_Cream", bevel=0.006, segs=1)
    # aluminium top & bottom rails + corner posts
    for s in (1, -1):
        body.box((s * 1.262, 5.60, 2.878), (0.085, 13.04, 0.072), "M_Aluminum", bevel=0.016, segs=2)
        body.box((s * 1.262, 5.60, 0.114), (0.080, 13.10, 0.074), "M_Aluminum", bevel=0.016, segs=2)
        for yy in (-0.955, 12.155):
            body.box((s * 1.264, yy, 1.50), (0.082, 0.15, 2.70), "M_Aluminum", bevel=0.02, segs=2)
        # corner castings
        for (yy, zz) in ((-0.94, 2.855), (12.12, 2.855), (-0.94, 0.155), (12.12, 0.155)):
            body.box((s * 1.255, yy, zz), (0.12, 0.17, 0.15), "M_Aluminum", bevel=0.022, segs=2)
        # side marker lamps (amber front, red mid/rear)
        body.box((s * 1.269, 0.55, 2.70), (0.022, 0.13, 0.045), "M_AmberEmit", bevel=0.008, segs=1)
        body.box((s * 1.269, 11.35, 2.70), (0.022, 0.13, 0.045), "M_RedEmit", bevel=0.008, segs=1)
        # red/white reflective tape along the lower aluminium rail
        side_plane(body, s * 1.3065, 8.50, 11.65, 0.083, 0.145, s, "M_Reflective", uv_rect=(0.0, 0.0, 3.15, 1.0))
    # front header rail
    body.box((0, -0.965, 2.875), (2.52, 0.075, 0.075), "M_Aluminum", bevel=0.016, segs=2)

    # ================================================================== SIDE LIVERY
    for s, nm in ((1, "trailer_livery_L"), (-1, "trailer_livery_R")):
        lv = M(nm)
        side_plane(lv, s * 1.2638, FRONT_Y, REAR_Y, BOX_BOT, BOX_TOP, s, "M_LiverySide")

    # ================================================================== REEFER UNIT (front)
    reef = M("trailer_reefer_unit")
    # housing
    reef.box((0, -1.195, 1.815), (2.14, 0.40, 1.97), "M_ReeferHousing", bevel=0.065, segs=3)
    # front fascia (texture)
    front_plane(reef, 0, -1.3975, 0.845, 2.775, 2.02, "M_ReeferFront")
    # top rain hood + orange accent
    reef.box((0, -1.21, 2.822), (2.22, 0.46, 0.06), "M_ReeferHousing", bevel=0.025, segs=2)
    reef.box((0, -1.445, 2.808), (1.66, 0.018, 0.022), "M_Orange", bevel=0.006, segs=1)
    # bottom support brackets
    for s in (1, -1):
        reef.box((s * 0.86, -1.15, 0.80), (0.16, 0.38, 0.10), "M_Steel", bevel=0.02, segs=2)
        # side louvre panels
        reef.box((s * 1.068, -1.20, 1.22), (0.02, 0.26, 0.40), "M_BlackPlastic", bevel=0.02, segs=2)
        for k in range(6):
            reef.box((s * 1.081, -1.20, 1.06 + k * 0.065), (0.008, 0.21, 0.022), "M_DarkPlastic", bevel=0.004, segs=1)
        # side brand decal
        side_plane(reef, s * 1.0762, -1.375, -1.02, 2.47, 2.565, s, "M_ReeferSide")
    # rear mounting flange against the front wall
    reef.box((0, -1.01, 1.815), (2.20, 0.05, 2.04), "M_BlackPlastic", bevel=0.02, segs=2)

    # ================================================================== UNDERCARRIAGE
    und = M("trailer_undercarriage")
    # floor sheet under box
    und.box((0, 5.60, 0.070), (2.44, 13.04, 0.050), "M_BlackPlastic", bevel=0.015, segs=1)
    for s in (1, -1):
        # I-beam main runners
        und.box((s * 0.52, 5.71, 0.020), (0.075, 12.86, 0.160), "M_DarkSteel", bevel=0.012, segs=2)
        und.box((s * 0.52, 5.71, 0.092), (0.155, 12.86, 0.022), "M_DarkSteel", bevel=0.008, segs=1)
        und.box((s * 0.52, 5.71, -0.052), (0.155, 12.86, 0.022), "M_DarkSteel", bevel=0.008, segs=1)
    for yy in (-0.55, -0.25, 0.60, 1.80, 3.05, 4.30, 5.50, 6.70, 7.90, 8.60, 9.50, 10.60, 11.60):
        und.box((0, yy, 0.005), (1.12, 0.065, 0.095), "M_DarkSteel", bevel=0.012, segs=1)
    # kingpin assembly
    und.cyl((0, 0, -0.105), (0, 0, 0.060), 0.048, 0.048, "M_Steel", segs=24, caps=True)
    und.cyl((0, 0, -0.112), (0, 0, -0.088), 0.062, 0.058, "M_DarkSteel", segs=24, caps=True)
    und.box((0, 0, 0.036), (0.96, 0.54, 0.052), "M_DarkSteel", bevel=0.022, segs=2)
    for s in (1, -1):
        und.box((s * 0.30, 0, 0.066), (0.12, 0.44, 0.020), "M_Steel", bevel=0.008, segs=1)
    # front cross beam / kingpin gusset
    und.box((0, -0.20, 0.055), (0.96, 0.10, 0.11), "M_DarkSteel", bevel=0.015, segs=2)

    # ================================================================== LANDING GEAR
    lg = M("trailer_landing_gear")
    LGY = 2.88
    for s in (1, -1):
        # outboard leg + inboard sliding leg
        lg.box((s * 0.86, LGY, -0.36), (0.135, 0.155, 0.90), "M_DarkSteel", bevel=0.02, segs=2)
        lg.box((s * 0.86, LGY, -0.90), (0.10, 0.115, 0.36), "M_Steel", bevel=0.015, segs=2)
        # sand shoe
        lg.box((s * 0.86, LGY, -1.075), (0.27, 0.32, 0.045), "M_Steel", bevel=0.018, segs=2)
        lg.cyl((s * 0.86, LGY, -1.05), (s * 0.86, LGY, -0.96), 0.055, 0.040, "M_Steel", segs=16)
        # mounting gusset to frame
        lg.box((s * 0.70, LGY, -0.03), (0.38, 0.24, 0.16), "M_DarkSteel", bevel=0.025, segs=2)
        # diagonal brace
        lg.tube([(s * 0.86, LGY, -0.52), (s * 0.72, LGY - 0.42, -0.02)], 0.030, "M_DarkSteel", segs=8)
        lg.tube([(s * 0.86, LGY, -0.52), (s * 0.72, LGY + 0.42, -0.02)], 0.030, "M_DarkSteel", segs=8)
    # cross shaft + crank
    lg.cyl((-0.86, LGY, -0.26), (0.86, LGY, -0.26), 0.038, 0.038, "M_Steel", segs=16)
    lg.cyl((0.92, LGY, 0.02), (1.075, LGY, 0.02), 0.028, 0.028, "M_Steel", segs=14)
    lg.tube([(1.075, LGY, 0.02), (1.075, LGY, -0.15), (1.075, LGY - 0.14, -0.15)], 0.020, "M_Steel", segs=10)
    lg.cyl((1.075, LGY - 0.14, -0.15), (1.075, LGY - 0.20, -0.15), 0.026, 0.026, "M_BlackPlastic", segs=12)

    # ================================================================== SIDE GUARDS, TOOLBOX, REEFER TANK
    sg = M("trailer_side_guards")
    GY0, GY1 = 4.18, 8.30
    for s in (1, -1):
        for zz in (-0.27, -0.67):
            sg.box((s * 1.225, (GY0 + GY1) / 2, zz), (0.040, GY1 - GY0, 0.155), "M_Aluminum", bevel=0.014, segs=2)
        for yy in (4.38, 6.24, 8.08):
            sg.box((s * 1.205, yy, -0.42), (0.075, 0.085, 0.55), "M_Steel", bevel=0.012, segs=2)
            sg.box((s * 0.72, yy, -0.36), (0.46, 0.075, 0.075), "M_DarkSteel", bevel=0.012, segs=2)
            sg.box((s * 1.182, yy, -0.09), (0.12, 0.11, 0.14), "M_DarkSteel", bevel=0.015, segs=2)
        # orange end markers on the guard
        for yy in (GY0 + 0.03, GY1 - 0.03):
            sg.box((s * 1.247, yy, -0.47), (0.022, 0.055, 0.11), "M_ReflectAmber", bevel=0.008, segs=1)

    tb = M("trailer_toolbox")
    # aluminium toolbox on the left side
    tb.box((1.17, 3.54, -0.39), (0.37, 0.88, 0.46), "M_Aluminum", bevel=0.03, segs=2)
    tb.box((1.17, 3.54, -0.155), (0.39, 0.90, 0.035), "M_Aluminum", bevel=0.014, segs=2)
    side_plane(tb, 1.3575, 3.12, 3.96, -0.60, -0.18, 1, "M_Brushed", uv_rect=(0.0, 0.0, 1.6, 0.9))
    # brushed top lid
    tb.add([(0.98, 3.10, -0.138), (1.36, 3.10, -0.138), (1.36, 3.98, -0.138), (0.98, 3.98, -0.138)],
           [(0, 1, 2, 3)], "M_Brushed", [((0, 0), (1.4, 0), (1.4, 0.7), (0, 0.7))])
    for yy in (3.27, 3.81):
        tb.box((1.365, yy, -0.24), (0.025, 0.07, 0.11), "M_Chrome", bevel=0.010, segs=2)
    tb.box((1.365, 3.54, -0.33), (0.022, 0.24, 0.035), "M_Chrome", bevel=0.012, segs=2)
    for yy in (3.20, 3.88):
        tb.box((0.96, yy, -0.39), (0.24, 0.07, 0.08), "M_DarkSteel", bevel=0.012, segs=2)

    # small reefer diesel tank on the right side
    rt = M("trailer_reefer_tank")
    uv_cylinder_y(rt, -1.08, -0.40, 3.12, 3.96, 0.19, "M_Brushed", segs=32, round_frac=0.26, u_tile=0.42, v_tile=2.0)
    for yy in (3.28, 3.80):
        rt.cyl((-1.08, yy - 0.03, -0.40), (-1.08, yy + 0.03, -0.40), 0.197, 0.197, "M_DarkSteel", segs=32, caps=False)
        rt.box((-0.72, yy, -0.36), (0.50, 0.065, 0.09), "M_DarkSteel", bevel=0.014, segs=2)
    rt.cyl((-1.08, 3.60, -0.235), (-1.08, 3.60, -0.17), 0.05, 0.058, "M_BlackPlastic", segs=18, caps=True)
    rt.box((-1.08, 3.54, -0.14), (0.15, 0.30, 0.05), "M_Steel", bevel=0.012, segs=2)

    # ================================================================== SPARE WHEEL (under-floor, horizontal)
    sp = M("trailer_spare_wheel")
    spare_mb = build_wheel_mb("_spare_tmp", R=0.50, tire_w=0.20, dual=False, side="L", decal=False, simple=True)
    spare_mb.transform(T(0.0, 6.05, -0.355) @ rot_y(pi / 2))
    sp.merge(spare_mb)
    # cradle straps
    for yy in (5.74, 6.36):
        sp.box((0, yy, -0.235), (1.02, 0.07, 0.045), "M_DarkSteel", bevel=0.012, segs=2)
        sp.cyl((0, yy, -0.21), (0, yy, 0.00), 0.022, 0.022, "M_Steel", segs=10)
    sp.box((0, 6.05, -0.10), (0.42, 0.30, 0.10), "M_DarkSteel", bevel=0.02, segs=2)

    # ================================================================== FENDERS + MUDFLAPS
    fen = M("trailer_fenders")
    for s in (1, -1):
        for yy in TRAILER_WHEEL_Y:
            arc_fender(fen, s * TRAILER_WHEEL_X, yy, TRAILER_WHEEL_Z, 0.575, 105, 0.70, 0.028, "M_Fender",
                       segs=24, nw=6, crown=0.020, z_edge_drop=0.008)
            fen.box((s * 0.70, yy, -0.16), (0.22, 0.075, 0.055), "M_DarkSteel", bevel=0.012, segs=2)
        # two hanger links from chassis
        for yy in (8.95, 11.15):
            fen.box((s * 0.76, yy, -0.20), (0.05, 0.09, 0.22), "M_DarkSteel", bevel=0.012, segs=2)
        # rear mud flap
        fen.box((s * 1.08, 11.80, -0.76), (0.62, 0.032, 0.70), "M_RubberTrim", bevel=0.008, segs=1)
        rear_plane(fen, s * 1.08, 11.819, -1.11, -0.41, 0.62, "M_Mudflap")
        fen.box((s * 1.08, 11.72, -0.43), (0.56, 0.10, 0.05), "M_DarkSteel", bevel=0.012, segs=2)
        # white reflective strip on the fender skirt (small amber marker on the last fender)
        fen.box((s * 1.455, 11.28, -0.78), (0.025, 0.11, 0.045), "M_AmberEmit", bevel=0.008, segs=1)

    # ================================================================== REAR FRAME + DOORS
    rf = M("trailer_rear_frame")
    # outer frame (aluminium)
    rf.box((0, 12.205, 2.875), (2.56, 0.115, 0.13), "M_Aluminum", bevel=0.022, segs=2)
    rf.box((0, 12.215, 0.145), (2.56, 0.13, 0.13), "M_Aluminum", bevel=0.022, segs=2)
    for s in (1, -1):
        rf.box((s * 1.225, 12.205, 1.51), (0.115, 0.115, 2.62), "M_Aluminum", bevel=0.022, segs=2)
        # corner castings
        for zz in (2.84, 0.17):
            rf.box((s * 1.215, 12.16, zz), (0.17, 0.17, 0.17), "M_Aluminum", bevel=0.028, segs=2)
            rf.cyl((s * 1.215, 12.243, zz), (s * 1.215, 12.252, zz), 0.042, 0.042, "M_BlackPlastic", segs=16)
    # rubber perimeter seal
    rf.box((0, 12.276, 2.812), (2.30, 0.022, 0.042), "M_RubberTrim", bevel=0.01, segs=1)
    rf.box((0, 12.276, 0.206), (2.30, 0.022, 0.042), "M_RubberTrim", bevel=0.01, segs=1)
    for s in (1, -1):
        rf.box((s * 1.162, 12.276, 1.51), (0.042, 0.022, 2.60), "M_RubberTrim", bevel=0.01, segs=1)

    for s in (1, -1):
        doors = M("trailer_rear_door_L" if s > 0 else "trailer_rear_door_R")
        xc = s * 0.585
        # door slab
        doors.box((xc, 12.245, 1.52), (1.155, 0.055, 2.60), "M_Cream", bevel=0.022, segs=2)
        # embossed stiffening ribs
        for dx in (-0.28, 0.28):
            doors.box((xc + dx, 12.279, 1.42), (0.06, 0.022, 2.12), "M_CreamMatte", bevel=0.018, segs=2)
        # hinges (3 per side)
        for zz in (0.52, 1.52, 2.52):
            doors.box((s * 1.155, 12.272, zz), (0.11, 0.065, 0.21), "M_Steel", bevel=0.02, segs=2)
            doors.cyl((s * 1.185, 12.312, zz - 0.11), (s * 1.185, 12.312, zz + 0.11), 0.021, 0.021, "M_Chrome", segs=12)
        # two locking rods per door
        for dx in (-0.30, 0.30):
            rx = xc + dx
            doors.cyl((rx, 12.318, 0.26), (rx, 12.318, 2.79), 0.019, 0.019, "M_Chrome", segs=14, caps=True)
            # rod keepers / brackets
            for zz in (0.28, 1.46, 2.76):
                doors.box((rx, 12.302, zz), (0.085, 0.052, 0.060), "M_Steel", bevel=0.014, segs=2)
            # cam foot
            doors.box((rx, 12.326, 0.245), (0.10, 0.035, 0.035), "M_Steel", bevel=0.010, segs=2)
        # handle lever on the inner rod
        hx = xc + s * 0.30
        doors.box((hx, 12.335, 1.20), (0.30, 0.055, 0.055), "M_Chrome", bevel=0.02, segs=2)
        doors.box((hx - s * 0.13, 12.335, 1.20), (0.11, 0.075, 0.10), "M_Steel", bevel=0.02, segs=2)
        # small orange reflector on the door lower corner
        doors.box((s * 1.05, 12.292, 0.42), (0.10, 0.02, 0.055), "M_ReflectAmber", bevel=0.01, segs=1)
    # centre rubber seam belongs to the rear frame (not to either door leaf)
    rf.box((0, 12.285, 1.52), (0.030, 0.028, 2.56), "M_RubberTrim", bevel=0.008, segs=1)

    # rear brand decal on the upper doors
    rb = M("trailer_rear_brand")
    rear_plane(rb, 0, 12.287, 2.34, 2.712, 1.98, "M_RearBrand")

    # ================================================================== REAR UNDERRUN (separate kit part) + REAR LIGHTS
    undr = M("trailer_rear_underrun")
    undr.box((0, 12.355, -0.585), (2.36, 0.115, 0.145), "M_Aluminum", bevel=0.022, segs=2)
    rear_plane(undr, 0, 12.416, -0.642, -0.528, 2.22, "M_Reflective", uv_rect=(0.0, 0.0, 2.0, 1.0))
    for s in (1, -1):
        undr.box((s * 0.80, 12.30, -0.32), (0.075, 0.09, 0.44), "M_DarkSteel", bevel=0.018, segs=2)
        undr.box((s * 1.14, 12.30, -0.32), (0.075, 0.09, 0.44), "M_DarkSteel", bevel=0.018, segs=2)
        undr.box((s * 1.285, 12.12, 0.44), (0.02, 0.10, 0.06), "M_ReflectRed", bevel=0.008, segs=1)

    rl = M("trailer_rear_lights")
    for s in (1, -1):
        # tail-light cluster (hangs under the rear sill)
        rl.box((s * 1.02, 12.245, -0.12), (0.42, 0.075, 0.22), "M_BlackPlastic", bevel=0.03, segs=2)
        rl.box((s * 1.04, 12.286, -0.085), (0.24, 0.02, 0.075), "M_RedEmit", bevel=0.018, segs=2)
        rl.box((s * 1.195, 12.286, -0.085), (0.065, 0.02, 0.075), "M_AmberEmit", bevel=0.016, segs=2)
        rl.box((s * 0.87, 12.286, -0.085), (0.065, 0.02, 0.075), "M_WhiteEmit", bevel=0.016, segs=2)
    # licence plate on the rear sill
    rl.box((0, 12.302, 0.20), (0.64, 0.032, 0.225), "M_BlackPlastic", bevel=0.02, segs=2)
    rear_plane(rl, 0, 12.320, 0.111, 0.290, 0.56, "M_PlateTrailer")
    for (bx, bz) in ((-0.285, 0.133), (0.285, 0.133), (-0.285, 0.268), (0.285, 0.268)):
        rl.cyl((bx, 12.323, bz), (bx, 12.331, bz), 0.011, 0.011, "M_Chrome", segs=10)
    # plate lamps
    for s in (1, -1):
        rl.box((s * 0.20, 12.31, 0.335), (0.13, 0.045, 0.032), "M_BlackPlastic", bevel=0.010, segs=2)
        rl.box((s * 0.20, 12.336, 0.332), (0.09, 0.012, 0.018), "M_WhiteEmit", bevel=0.005, segs=1)

    return list(mbs.keys())
