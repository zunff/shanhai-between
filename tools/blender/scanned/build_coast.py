# Assemble the coastal fishing-village scan buildings (task-28) from Quixel Megascans Fab GLBs.
#   B1_FishingCottage : 5.6w x 5.4d, 1 storey + tall hip tile roof; stone plinth + brick chimney (base kit),
#                       plaster wall kit, pale-green Painted Wooden Door (in the kit's plaster casing, left),
#                       Framed Wooden Window (right), complete Shrine hip roof (bottom_003 + top_001).
#   B2_FishingShed    : 4.4w x 3.8d wooden storehouse; carved wood wall kit (left half of the front closed,
#                       right half open to show the store), stone plinth, wooden plank floor, hip tile roof.
# Run: blender -b --factory-startup -P tools/blender/scanned/build_coast.py -- [B1] [B2]
# Output: artifacts/scene_scans/raw/<Name>.glb (downsample_glb.py -> public/models/scanned/<Name>.glb)
import sys, os, math, json, mathutils
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import bpy, bmesh
import scene_asm as S
from scene_asm import Asm, M_at, cut_shell, add_hip_roof, finish, save_report, find_kit

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ONLY = set(argv)
report = {}


def load(file_keys):
    files = [S.WALL, S.BASE, S.PDOOR, S.FWIN, S.RTOP, S.RBOT, S.WOOD]
    by = S.load_sources(files)
    src = {}
    # plaster wall kit
    def pick(key, num):
        for n, objs in by.items():
            if key in n and ('TIER1_%03d_' % num) in n:
                return objs[0]
        raise KeyError((key, num))
    src['wall'] = {i: pick('vjtadajdw', i) for i in range(5)}
    src['base'] = {i: pick('wdetbjudw', i) for i in range(4)}
    src['pdoor'] = {i: pick('vmqifgedw', i) for i in range(3)}
    src['fwin'] = pick('vmgjfabdw', 0)
    src['roof_top'] = pick('wkkmfaodw', 1)
    src['roof_bot'] = pick('wkkmej0dw', 3)
    src['wood'] = {i: pick('wcusdaudw', i) for i in range(5)}
    S.rename_materials({
        'Wooden_Wall_Kit': 'Mat_Scan_CarvedWood', 'Wall_Kit': 'Mat_Scan_PlasterWall', 'Base_Kit': 'Mat_Scan_StoneBase',
        'Painted_Wooden_Door': 'Mat_Scan_PaintedDoor', 'Framed_Wooden_Window': 'Mat_Scan_FramedWindow',
        'Roof_Top': 'Mat_Scan_RoofTop', 'Roof_Bottom': 'Mat_Scan_RoofBottom',
    })
    return src


# =====================================================================================================================
#  B1 �?渔村灰泥石屋 (fishing cottage)
# =====================================================================================================================
def build_B1(src):
    A = Asm()
    W, D = 5.6, 5.4
    FRONT = -D / 2.0
    x_side = 2.7 / S.PW           # two panels per side wall -> proper window proportions
    x_front = 2.8 / S.PW          # two panels on the front
    w4 = src['wall'][4]           # deep-framed plaster panel 3.5 x 3.0

    # ---- plaster walls: front 2 + sides 2+2 + back 2 (all deep-framed panels, casings on the outside)
    for k in (0, 1):
        A.copy(w4, M_at(-2.8 + k * 2.8, FRONT + S.PDEEP, 0.0, x_front, 1.0, 1.0), 'front_%d' % k)
    for k in (0, 1):
        # right side (+X): rot +90 -> local front (-Y) faces +X
        A.copy(w4, M_at(W / 2 - S.PDEEP, -2.7 + k * 2.7, 0.0, x_side, 1.0, 1.0, 90), 'sideR_%d' % k)
        # left side (-X): rot -90
        A.copy(w4, M_at(-W / 2 + S.PDEEP, 2.7 - k * 2.7, 0.0, x_side, 1.0, 1.0, -90), 'sideL_%d' % k)
        # back (+Y): rot 180
        A.copy(w4, M_at(2.8 - k * 2.8, D / 2 - S.PDEEP, 0.0, x_front, 1.0, 1.0, 180), 'back_%d' % k)

    # ---- Painted Wooden Door in the left front casing (the kit window opening 1.13w x 1.49h at z 0.58..2.07
    #      is fully covered by the 1.54w x 2.30h door; leaves 001/002 are lifted +1.0883 from their source origin)
    DCX = -1.387
    DY = FRONT - 0.09
    A.copy(src['pdoor'][0], M_at(DCX, DY, 0.0, 1.0, 1.0, 1.03), 'door_frame')
    A.copy(src['pdoor'][1], M_at(DCX, DY, 1.0883 * 1.03, 1.0, 1.0, 1.03), 'door_leafR')
    A.copy(src['pdoor'][2], M_at(DCX, DY, 1.0883 * 1.03, 1.0, 1.0, 1.03), 'door_leafL')

    # ---- Framed Wooden Window over the right front casing (1.385w x 2.18h, thick rough frame proud of wall)
    WCX = 1.387
    A.copy(src['fwin'], M_at(WCX, FRONT + 0.005, 0.598, 0.86, 0.86, 0.86), 'framed_window')

    # ---- stone plinth from the base kit (front face shell, z 0..0.46): 3 cut front pieces + stretched sides/back
    zc = 0.46
    yb = -0.06
    b0 = src['base'][0]
    # front segments between the door and the framed window (real-scale cuts, no stretching); they run right
    # out to the corners (x +-2.845) so the front band meets the side bands flush
    for i, (a, b, x0) in enumerate([(-2.845, -2.158, 0.25), (-0.615, 0.705, 1.30), (2.079, 2.845, 2.86)]):
        piece = cut_shell(b0, 'plinth_front_%d' % i, x0=x0, x1=x0 + (b - a), y_back=yb, zmax=zc)
        A.copy(piece, M_at(a - x0, FRONT - 0.045 + 0.153, 0.0), piece.name)
        bpy.data.objects.remove(piece, do_unlink=True)
    # sides (stretched along the 5.49 m plinth length incl. corners) and back (5.69 m)
    side = cut_shell(b0, 'plinth_side_src', x0=0.0, x1=4.0, y_back=yb, zmax=zc)
    A.copy(side, M_at(W / 2 + 0.045 - 0.153, -2.745, 0.0, 5.49 / 4.0, 1.0, 1.0, 90), 'plinth_sideR')
    A.copy(side, M_at(-W / 2 - 0.045 + 0.153, 2.745, 0.0, 5.49 / 4.0, 1.0, 1.0, -90), 'plinth_sideL')
    back = cut_shell(b0, 'plinth_back_src', x0=0.0, x1=4.0, y_back=yb, zmax=zc)
    A.copy(back, M_at(2.845, D / 2 - 0.108, 0.0, 5.69 / 4.0, 1.0, 1.0, 180), 'plinth_back')
    for o in (side, back):
        bpy.data.objects.remove(o, do_unlink=True)

    # ---- brick chimney from base kit 001 pillar (0.5 x 0.34 x 1.7) on the back-right roof slope
    ch = cut_shell(src['base'][1], 'chimney_src', x0=0.0, x1=0.5, zmax=1.70)
    A.copy(ch, M_at(1.20, 1.15 - 0.031, 3.52), 'chimney')
    bpy.data.objects.remove(ch, do_unlink=True)

    # ---- complete shrine hip roof (bottom_003 + top_001), 6.6 x 6.4 footprint => 0.5 m overhang all round
    top = add_hip_roof(A, src, 0.0, 0.0, 6.6, 6.4, 2.50, 2.30, 'roof')

    rec = finish(A, 'B1_FishingCottage', report,
                '5.6x5.4 footprint; eave 2.50, ridge %.2f; 0.5 m overhang; stone plinth 0.46; brick chimney' % top)
    return rec


# =====================================================================================================================
#  B2 �?渔村木棚/货栈 (wooden fishing storehouse; left half of the front closed, right half open)
# =====================================================================================================================
def build_B2(src):
    A = Asm()
    W, D = 4.4, 3.8
    Z0 = 0.32                                # top of the stone plinth / wooden floor level
    FRONT = -D / 2.0
    wood = src['wood']                       # 0 pilaster .5w, 1 panel 2.25w, 2 jamb .62w, 3 column .4526, 4 half .25w

    # ---- stone plinth (base kit shell, z 0..0.32) around 4.5 x 3.9 (front face 4.5 x 3.9 at +-0.045 proud)
    zc = 0.32; yb = -0.06
    b0 = src['base'][0]
    pw = cut_shell(b0, 'pl2_front_src', x0=0.2, x1=4.2, y_back=yb, zmax=zc)     # 4.0 m -> 4.5
    A.copy(pw, M_at(-2.475, FRONT - 0.045 + 0.153, 0.0, 4.5 / 4.0, 1.0, 1.0), 'plinth_front')
    A.copy(pw, M_at(2.475, D / 2 - 0.108, 0.0, 4.5 / 4.0, 1.0, 1.0, 180), 'plinth_back')
    bpy.data.objects.remove(pw, do_unlink=True)
    sw = cut_shell(b0, 'pl2_side_src', x0=0.2, x1=3.6, y_back=yb, zmax=zc)      # 3.4 -> 3.9
    A.copy(sw, M_at(W / 2 + 0.045 - 0.153, -1.95 - 0.2 * (3.9 / 3.4), 0.0, 3.9 / 3.4, 1.0, 1.0, 90), 'plinth_sideR')
    A.copy(sw, M_at(-W / 2 - 0.045 + 0.153, 1.95 + 0.2 * (3.9 / 3.4), 0.0, 3.9 / 3.4, 1.0, 1.0, -90), 'plinth_sideL')
    bpy.data.objects.remove(sw, do_unlink=True)

    # ---- wooden plank floor: 4 carved panels laid flat, top at z = Z0
    fl = wood[1]
    for ix in (0, 1):
        for iy in (0, 1):
            A.copy(fl, M_at(-2.2 + ix * 2.2, -1.9 + iy * 1.9, 0.158, 2.2 / 2.25, 1.9 / 2.25, 1.9 / 2.25, 0, -90),
                   'floor_%d%d' % (ix, iy))

    # ---- walls (carved wood panels) on the plinth, z Z0 .. Z0+2.25 = 2.57
    wp = wood[1]
    xs_back = 2.2 / 2.25
    for k in (0, 1):
        # back (+Y), rot 180: outer face lands on y = +D/2
        A.copy(wp, M_at(2.2 - k * 2.2, D / 2 - 0.204, Z0, xs_back, 1.0, 1.0, 180), 'back_%d' % k)
    xs_side = 3.6 / 2.25
    A.copy(wp, M_at(W / 2 - 0.204, -1.8, Z0, xs_side, 1.0, 1.0, 90), 'sideR')
    A.copy(wp, M_at(-W / 2 + 0.204, 1.8, Z0, xs_side, 1.0, 1.0, -90), 'sideL')
    # front: left half closed (2.25 -> 1.74 wide), right half open
    xs_f = 1.74 / 2.25
    A.copy(wp, M_at(-1.74, FRONT + 0.204, Z0, xs_f, 1.0, 1.0), 'frontL')
    # --- corner / centre columns (0.4526 sq, 2.25 tall), 4 corners + 1 centre front post
    col = wood[3]
    for sx_ in (-1, 1):
        for sy_, ty in ((-1, FRONT - 0.03 + 0.2025), (1, D / 2 + 0.03 - 0.25)):
            A.copy(col, M_at(sx_ * 2.19 - (0.4526 if sx_ > 0 else 0.0), ty, Z0), 'col_%d_%d' % (sx_, sy_))
    A.copy(col, M_at(-0.226, FRONT - 0.03 + 0.2025, Z0), 'col_frontC')

    # ---- hip tile roof 5.4 x 4.8 (0.5 overhang)
    top = add_hip_roof(A, src, 0.0, 0.0, 5.4, 4.8, 2.24, 1.08, 'roof')

    rec = finish(A, 'B2_FishingShed', report,
                '4.4x3.8 footprint; eave 2.24, ridge %.2f; 0.5 m overhang; carved wood kit; front right half open' % top)
    return rec


if __name__ == '__main__':
    src = load(None)
    if not ONLY or 'B1' in ONLY or 'B1_FishingCottage' in ONLY:
        build_B1(src)
    if not ONLY or 'B2' in ONLY or 'B2_FishingShed' in ONLY:
        try:
            build_B2(src)
        except Exception as ex:
            import traceback; traceback.print_exc()
            print('B2 FAILED', ex)
    save_report(report, 'coast')
    print('REPORT', os.path.join(S.SCENE, 'build_report.json'))
