# Assemble the mountain-road tea shed + hillside shrine (task-28) from Quixel Megascans Fab GLBs.
#   C1_MountainTeaShed : 4.6w x 3.8d open-front wooden tea shed on a stone plinth; carved wood wall kit (3 walls,
#                        two carved jambs flanking a 2.45 m opening), wooden plank floor, Shrine hip roof (0.55 overhang).
#   C2_MountainShrine  : 1.6w x 1.4d stone-based roadside shrine (carved wood body ~1.0x0.8x1.15 + small hip roof).
# Run: blender -b --factory-startup -P tools/blender/scanned/build_mountain.py -- [C1] [C2]
import sys, os, math, json
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import bpy
import scene_asm as S
from scene_asm import Asm, M_at, cut_shell, add_hip_roof, finish, save_report

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ONLY = set(argv)
report = {}


def load():
    by = S.load_sources([S.WOOD, S.BASE, S.RTOP, S.RBOT])
    def pick(key, num):
        for n, objs in by.items():
            if key in n and ('TIER1_%03d_' % num) in n:
                return objs[0]
        raise KeyError((key, num))
    src = {'wood': {i: pick('wcusdaudw', i) for i in range(5)},
           'base': {i: pick('wdetbjudw', i) for i in range(4)},
           'roof_top': pick('wkkmfaodw', 1), 'roof_bot': pick('wkkmej0dw', 3)}
    S.rename_materials({'Wooden_Wall_Kit': 'Mat_Scan_CarvedWood', 'Base_Kit': 'Mat_Scan_StoneBase',
                        'Roof_Top': 'Mat_Scan_RoofTop', 'Roof_Bottom': 'Mat_Scan_RoofBottom'})
    return src


def add_plinth(A, src, W, D, zc, front_cut=(0.2, 4.0), side_cut=(0.2, 3.6)):
    """Stone plinth ring from the base-kit face shell: outer footprint W x D, top at zc, 4.5 cm proud of the walls."""
    b0 = src['base'][0]
    yb = -0.06
    hw, hd = W / 2.0, D / 2.0
    fx0, fx1 = front_cut; sw = fx1 - fx0
    scx = W / sw
    p = cut_shell(b0, 'plinth_front_src', x0=fx0, x1=fx1, y_back=yb, zmax=zc)
    A.copy(p, M_at(-hw - fx0 * scx, -hd - 0.045 + 0.153, 0.0, scx, 1.0, 1.0), 'plinth_front')
    A.copy(p, M_at(hw + fx0 * scx, hd - 0.108, 0.0, scx, 1.0, 1.0, 180), 'plinth_back')
    bpy.data.objects.remove(p, do_unlink=True)
    sx0, sx1 = side_cut; ss = sx1 - sx0
    scy = D / ss
    s = cut_shell(b0, 'plinth_side_src', x0=sx0, x1=sx1, y_back=yb, zmax=zc)
    A.copy(s, M_at(hw + 0.045 - 0.153, -hd - sx0 * scy, 0.0, scy, 1.0, 1.0, 90), 'plinth_sideR')
    A.copy(s, M_at(-hw - 0.045 + 0.153, hd + sx0 * scy, 0.0, scy, 1.0, 1.0, -90), 'plinth_sideL')
    bpy.data.objects.remove(s, do_unlink=True)


def add_floor(A, wood_panel, x0, x1, y0, y1, ztop, name='floor'):
    """Lay carved wood panels flat as a plank floor covering [x0,x1]x[y0,y1], top surface at ztop."""
    w = x1 - x0; d = y1 - y0
    sx = w / 2.25; sy = d / 2.25
    # rot X -90: local y -> +Z (front up), local z -> +Y, local x -> +X
    # scaled: z' = -local y*sy in [-0.1235*sy .. +0.204*sy] -> top at tz + 0.204*sy
    tz = ztop - 0.204 * sy
    A.copy(wood_panel, M_at(x0, y0, tz, sx, sy, sy, 0.0, -90), name)


# =====================================================================================================================
#  C1 �?山道茶棚 (open-front wooden tea shed)
# =====================================================================================================================
def build_C1(src):
    A = Asm()
    W, D = 4.6, 3.8
    Z0 = 0.365                       # floor top / wall base
    FRONT = -D / 2.0
    wood = src['wood']
    add_plinth(A, src, W + 0.1, D + 0.1, 0.38)     # 4.7 x 3.9 stone plinth, top 0.38
    add_floor(A, wood[1], -2.3, 2.3, -1.9, 1.9, Z0, 'floor')   # 2 x 2 carved panels as the plank floor

    wp = wood[1]
    # ---- back wall: two 2.3 m panels (rot 180)
    for k in (0, 1):
        A.copy(wp, M_at(2.3 - k * 2.3, D / 2 - 0.204, Z0, 2.3 / 2.25, 1.0, 1.0, 180), 'back_%d' % k)
    # ---- side walls: one 3.6 m panel each
    xs = 3.6 / 2.25
    A.copy(wp, M_at(W / 2 - 0.204, -1.8, Z0, xs, 1.0, 1.0, 90), 'sideR')
    A.copy(wp, M_at(-W / 2 + 0.204, 1.8, Z0, xs, 1.0, 1.0, -90), 'sideL')

    # ---- front: 2 corner columns (003) + 2 deep carved jambs (002) -> 2.45 m open bay in the middle
    col = wood[3]
    for sx_ in (-1, 1):
        xcol = sx_ * (W / 2 - 0.226)
        A.copy(col, M_at(xcol - 0.226, FRONT - 0.04 + 0.2025, Z0), 'colF_%d' % sx_)
        A.copy(col, M_at(xcol - 0.226, D / 2 + 0.04 - 0.25, Z0), 'colB_%d' % sx_)
    jamb = wood[2]
    for sx_ in (-1, 1):
        tx = 1.225 if sx_ > 0 else -1.8485
        A.copy(jamb, M_at(tx, FRONT - 0.42 + 0.5, Z0), 'jamb_%d' % sx_)     # proud 0.42 m carved jamb

    # ---- complete Shrine hip roof 5.7 x 4.9 (0.55 m overhang)
    top = add_hip_roof(A, src, 0.0, 0.0, 5.7, 4.9, 2.26, 1.15, 'roof')
    rec = finish(A, 'C1_MountainTeaShed', report,
                 '4.6x3.8 footprint; eave 2.26, ridge %.2f; 5.7x4.9 roof (0.55 overhang); open front bay 2.45 m' % top)
    return rec


# =====================================================================================================================
#  C2 �?山神小龛 (small hillside shrine on a stone base)
# =====================================================================================================================
def build_C2(src):
    A = Asm()
    W, D = 1.6, 1.4                 # stone base footprint
    Z0 = 0.335                       # base top / body base
    FRONT = -D / 2.0
    wood = src['wood']
    add_plinth(A, src, W, D, 0.32, front_cut=(0.6, 2.2), side_cut=(1.0, 2.4))
    add_floor(A, wood[1], -0.75, 0.75, -0.65, 0.65, Z0, 'base_top')

    bw, bd, bh = 1.0, 0.8, 1.15     # body
    wp = wood[1]
    sx = bw / 2.25; sy = 0.7; sz = bh / 2.2515
    # front / back
    A.copy(wp, M_at(-bw / 2, -bd / 2 + 0.204 * sy, Z0, sx, sy, sz), 's_front')
    A.copy(wp, M_at(bw / 2, bd / 2 - 0.204 * sy, Z0, sx, sy, sz, 180), 's_back')
    # sides
    sx2 = bd / 2.25
    A.copy(wp, M_at(bw / 2 - 0.204 * sy, -bd / 2, Z0, sx2, sy, sz, 90), 's_right')
    A.copy(wp, M_at(-bw / 2 + 0.204 * sy, bd / 2, Z0, sx2, sy, sz, -90), 's_left')

    top = add_hip_roof(A, src, 0.0, 0.0, 1.72, 1.62, 1.20, 0.52, 'roof')
    rec = finish(A, 'C2_MountainShrine', report,
                 '1.6x1.4 stone base; 1.0x0.8x1.15 carved body; 1.72x1.62 hip roof; ridge %.2f' % top)
    return rec


if __name__ == '__main__':
    src = load()
    if not ONLY or 'C1' in ONLY or 'C1_MountainTeaShed' in ONLY:
        try:
            build_C1(src)
        except Exception:
            import traceback; traceback.print_exc(); print('C1 FAILED')
    if not ONLY or 'C2' in ONLY or 'C2_MountainShrine' in ONLY:
        try:
            build_C2(src)
        except Exception:
            import traceback; traceback.print_exc(); print('C2 FAILED')
    save_report(report, 'mountain')
    print('REPORT', os.path.join(S.SCENE, 'build_report.json'))
