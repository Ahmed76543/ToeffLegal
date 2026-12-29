"""Headlight unit and front indicators of the MT-09 2024.

Painted cowl: intersection of three smooth fields (flank, top, nose) fitted through feature lines that were measured as 3D
curves in up to five calibrated frames; the creases are the lines where the fields meet. Black upper cover with recessed
panel and two screws, projector window with one silver twin-lens module under black brows (photo scheinwerfer_front_01),
running lights as faceted guides in a black frame, lower wings, indicators. Frame mm: x forward, y up, z rider's right.
"""
import numpy as np
from sdf import *
from kit import mz
from bodywork import HField, _height_sdf

def unit(a): a = np.asarray(a, float); return a/np.linalg.norm(a)
# ---- measured with refcal/curves.py (multi-view snake, frames 32-35, 2, 5; median 0.25 px = 0.4 mm on the edges) --------
CREASE = np.array([[461.7, 902.7, 141.6], [522.2, 896.3, 108.9], [569.9, 887.4, 77.9], [582.5, 875.5, 65.0], [595.5, 855.0, 50.9], [610.5, 817.0, 40.5], [621.0, 784.5, 31.0]])
TOP = np.array([[452.0, 906.3, 141.1], [488.3, 927.4, 90.1], [505.9, 945.1, 69.5]])          # free upper edge of the painted shell
COVER = np.array([[505.9, 945.1, 69.5], [537.2, 931.4, 56.4], [572.1, 913.6, 49.5]])         # joint paint / black cover
REAR = np.array([[450.5, 901.3, 141.9], [472.7, 873.4, 138.2], [489.3, 842.7, 129.9]])       # rear edge of the flank
LOW = np.array([[491.7, 843.7, 129.5], [508.0, 841.8, 122.6], [525.0, 838.4, 116.3], [549.2, 832.6, 101.9], [555.7, 822.7, 95.8], [574.6, 815.4, 77.6], [589.5, 808.4, 57.0], [609.5, 802.8, 39.0], [624.0, 783.0, 30.4]])   # lower paint edge with the step above the running light: corners tri 33/35/2/4/5/1 (1.5 px), straight parts by snake (.25 px)
FOLD = np.array([[487.6, 925.4, 88.4], [533.0, 911.3, 76.2], [578.5, 897.5, 62.8]])          # hollow between the shoulder and the steeper face below the cover: line checked in frames 34-36 and 1-3 (1-2 px)
LIP = 1.5                                                                                     # height of the raised edge around window and cover (dark line in frames 34, 35 is 1-1.5 px wide)
HOLE = [(0, 865.3), (41.5, 869.0), (48.9, 912.6), (56.8, 931.4), (69.9, 945.1), (82, 958), (82, 1010)]   # inner edge of the paint around window and black cover (z, y), from WIN and COVER
CENTRE = np.array([[598.5, 867.9, 0], [607.0, 845.7, 0], [617.5, 816.2, 0], [625.2, 792.6, 0], [628.0, 782.2, 0]])      # nose at z = 0: silhouette of frame 5
WIN = np.array([[569.4, 911.6, 48.3], [588.4, 871.3, 41.5]])                                 # window: upper and lower outer corner (tri .1-.6 px)
QC = np.array([[529.5, 975.0, 0], [543.0, 961.0, 0], [557.5, 946.5, 0], [569.0, 935.0, 0], [580.0, 923.0, 0], [584.3, 912.4, 0]])          # black cover at z = 0: outline of frames 5 and 23 (they agree within 2 mm)
QS = np.array([[520.0, 980.5, 24.1], [523.4, 979.9, 36.2], [507.1, 951.2, 66.6], [536.0, 951.3, 44.1], [571.8, 909.0, 47.8]])
SCREW = np.array([533.1, 951.3, 44.1])   # cover screws (tri 32/35/2/5, 1.2 px)
FRAME_LOW = [(0, 772), (28.2, 774.0), (60, 785.5), (95, 799), (101.2, 802), (108, 812), (124, 834)]                     # lower edge of the black running-light frame (z, y)
LAMP = [(114.0, 836.2), (100.9, 830.9), (94.6, 821.0), (77.0, 813.7), (56.6, 806.4), (39.9, 801.0), (31.6, 786.0), (97.8, 804.6), (104.3, 813.5)]   # light opening (z, y): tri 33/35/1/2 (1 px), 1.5 mm inside the paint edge
FIN = np.array([[531.9, 789.6, 95.6], [566.0, 782.0, 64.0], [602.0, 771.3, 27.2], [579.3, 754.5, 70.2]])                # lower wing: outer, middle, inner, tip
SIG_ROOT = np.array([431.6, 719.7, 225.4])   # indicator lens root (tri 29/32, .5 px): lens points straight outwards
SIG_TIP = np.array([433.2, 720.3, 299.1])    # indicator tip (tri 5/29/32, .8 px)
SIG_BASE = np.array([412.1, 719.3, 200.5])   # rubber stalk at the radiator shroud (tri 29/32, .7 px)
# fork outer tubes (suspension.py): axis x 574.97 at y 600, z +-105.2, direction D, r 26 above the lower clamp
FD = unit((-0.4175, 0.9087, 0))
def fax(y): return np.array([574.97+(y-600)*FD[0]/FD[1], y, 105.2])
# top clamp front (suspension.clamp_shape): steering axis point at clamp mid height + 52 mm forward, z 0
CLAMP_FRONT = np.array([447.3, 942.8, 0.0])
ZX = ((0, 0, 0), (0, 0, 1), (0, 1, 0))   # prism plane: outline (z, y), extruded along -x (h = -x)

def fields():
    """smooth height fields through the measured edges: flank z(x, y), top y(x, z), nose x(y, z), black cover x(y, z)"""
    D = lambda c: spline(c, 6)
    L = np.concatenate([LOW[i]+(LOW[i+1]-LOW[i])*np.linspace(0, 1, 6, endpoint=False)[:, None] for i in range(len(LOW)-1)]+[LOW[-1:]])       # straight between the corners
    V = HField(np.r_[D(CREASE), D(REAR), L], (0, 1, 2), (430, 660, 760, 930), step=22, lam=.5)
    A = HField(np.r_[D(CREASE[:3]), D(TOP[:2]), D(FOLD)], (0, 2, 1), (430, 640, -160, 160), step=22, lam=.08, sym=True)       # shoulder
    B = HField(np.r_[D(FOLD), TOP[1:2], D(COVER)-(0, LIP/.65, 0)], (0, 2, 1), (430, 640, -160, 160), step=22, lam=.04, sym=True)            # steeper face up to the cover
    N = HField(np.r_[D(CREASE[3:]), D(CENTRE), WIN-(LIP, 0, 0), WIN*(1, 1, .5)+(3.2-LIP, 0, 0)], (1, 2, 0), (750, 960, -160, 160), step=22, lam=.08, sym=True)
    Q = HField(np.r_[D(QC), D(QC)*(1, 1, 0)+(-.6, 0, 16), QS], (1, 2, 0), (880, 1000, -80, 80), step=14, lam=.02, sym=True)
    return V, (A, B), N, Q
def window(grow=0.):
    hw, lw = 48.3+grow, 41.5+grow; return round_poly([(-hw-3, 935), (hw+3, 935), (hw, 911.6), (lw, 869.0-grow), (0, 865.3-grow), (-lw, 869.0-grow), (-hw, 911.6)], [0, 0, 3, 7, 60, 7, 3], n=5)
def paint_low():
    """region above the lower paint edge, true distance in the front view (the step is too steep for a height function)"""
    h = [(0, 781.5), (27, 782.2)]+[(z, y) for _, y, z in LOW[::-1]]+[(175, 862), (175, 1100)]; r = [0, 3, 1, 3, 8, 8, 2.5, 3, 8, 8, 2, 0, 0]; n = len(h)
    return prism(round_poly(np.array(h+[(-z, y) for z, y in h[:0:-1]], float), r+r[:0:-1], n=4), -720, -400, plane=ZX)
def paint_hole():
    h = HOLE; r = [60, 7, 14, 8, 6, 0, 0]; return prism(round_poly(np.array(h+[(-z, y) for z, y in h[:0:-1]], float), r+r[:0:-1], n=5), -720, -400, plane=ZX)
def mask_shape(V, U, N):
    fV, fA, fB, fN = _height_sdf(V, 0, 1, 2), _height_sdf(U[0], 0, 2, 1), _height_sdf(U[1], 0, 2, 1), _height_sdf(N, 1, 2, 0)
    solid = inter(inter(union(fA, fB, k=.8), fN, k=5), fV, k=1.4); hole, low_ = paint_hole(), paint_low()
    def lip(x, y, z): t = np.clip((5.8-hole(x, y, z))/1.7, 0, 1); return solid(x, y, z)-LIP*np.interp(y, [868, 902], [.35, 1])*t*t*(3-2*t)          # raised rolled edge around cover and window (frames 34, 35: bright strip behind a thin dark line)
    skin = shell(cut(lip, hole, k=2.0), 2.6)                          # the edge turns inwards ...
    flange = lambda x, y, z: -9-solid(x, y, z)                         # ... by 9 mm
    rear = lambda x, y, z: (np.interp(y, REAR[::-1, 1], REAR[::-1, 0])-x)*.86
    top = lambda x, y, z: np.where(np.abs(z) > 66, (np.interp(np.abs(z), [69.5, 90.1, 141.1, 150], [505.9, 488.3, 452, 446])-x)*.8, -9.)      # plan view
    fork = cyl(fax(700), fax(1000), 26+3)
    return cut(inter(skin, flange, offset(low_, -.6), rear, top, k=.9), lambda x, y, z: fork(x, y, np.abs(z)), k=.9)
def build(K):
    g = 'head'; V, U, N, Q = fields(); fN = _height_sdf(N, 1, 2, 0); fQ = _height_sdf(Q, 1, 2, 0)
    K.cast('mask', mask_shape(V, U, N), (432, 768, -152), (640, 956, 152), 'cowl', g, h=.7, tris=90000)
    # ---- projector window: black sleeve behind the painted rim, clear cover, one silver module with two lenses under black brows
    outer, inner = prism(window(-.5), -700, -500, plane=ZX), prism(window(-4.2), -700, -500, plane=ZX)
    K.cast('projector_bezel', inter(cut(outer, inner), lambda x, y, z: fN(x, y, z)+2.0, lambda x, y, z: -30-fN(x, y, z), lambda x, y, z: y-913, k=.5), (530, 858, -56), (612, 916, 56), 'plastic', g, h=.6, tris=14000)
    K.cast('projector_cover', inter(prism(window(-3.6), -700, -500, plane=ZX), lambda x, y, z: np.abs(fN(x, y, z)+7.5)-.8, lambda x, y, z: y-911), (540, 858, -56), (612, 914, 56), 'lens', g, h=.6, tris=6000)
    K.cast('projector_housing', inter(cut(prism(window(-.5), -700, -500, plane=ZX), prism(window(-3), -700, -500, plane=ZX)), lambda x, y, z: fN(x, y, z)+29, lambda x, y, z: 505-x, lambda x, y, z: y-913), (500, 855, -56), (590, 916, 56), 'black', g, h=1.2, tris=5000)
    K.cast('projector_back', box((508, 888, 0), (6, 58, 104), edge=2), (500, 852, -56), (516, 924, 56), 'black', g, h=1.4, tris=1200)
    LY, LZ, LR = 886.0, 19.5, 11.5; cx = 566.0
    bores = [cyl((cx-20, LY, s*LZ), (cx+20, LY, s*LZ), LR+1.2) for s in (1, -1)]
    cup = union(*[cyl((cx-26, LY-1, s*LZ), (cx, LY-1, s*LZ), 15.2, edge=3) for s in (1, -1)], box((cx-14, LY-6, 0), (26, 15, 68), edge=4), k=2.5)
    K.cast('projector_module', inter(cut(cup, *[cyl((cx-7, LY, s*LZ), (cx+9, LY, s*LZ), LR) for s in (1, -1)], k=.8), half((0, LY+.8, 0), (0, 1, 0)), k=.4), (cx-30, LY-20, -38), (cx+4, LY+18, 38), 'optic', g, h=.5, tris=22000)
    brow = lambda s: inter(cut(cyl((cx-22, LY+2, s*LZ), (cx+3.5, LY+2, s*LZ), 17.6, edge=1), cyl((cx-30, LY+2, s*LZ), (cx+9, LY+2, s*LZ), 14.6)), half((0, LY+5, 0), (0, -1, 0)), k=.6)
    lip = lambda s: inter(cut(cyl((cx+1.2, LY, s*LZ), (cx+3.5, LY, s*LZ), 17), cyl((cx-3, LY, s*LZ), (cx+9, LY, s*LZ), LR+.6)), half((0, LY+1.5, 0), (0, -1, 0)), k=.4)          # dark upper half of the bezel (frame 32)
    K.cast('projector_brows', union(brow(1), brow(-1), lip(1), lip(-1), box((cx-14, LY+17, 0), (22, 4, 82), edge=1.2)), (cx-34, LY-2, -44), (cx+8, LY+24, 44), 'satin', g, h=.5, tris=9000)
    for s, n in ((1, 'right'), (-1, 'left')):
        c = np.array([cx+1.5, LY, LZ*s]); prof = [(0, 0), (LR*.4, -.4), (LR*.75, -1.7), (LR*.96, -3.6), (LR-.2, -5.2), (LR-.2, -6.8), (0, -6.8)]      # aspheric lens, axis +x
        K.lathe(f'projector_lens.{n}', prof, c, (1, 0, 0), 'lens', g, sides=48)
        up_ = np.radians(np.linspace(6, 174, 25)); K.plate(f'projector_shutter.{n}', [[((LR+.5)*np.cos(a), (LR+.5)*np.sin(a)) for a in up_]], -.4, .4, 'black', g, plane=((c[0]-8.2, LY, LZ*s), (0, 0, 1), (0, 1, 0)))          # dark upper half of both lenses (frame 32)
    # ---- running light: black frame along the lower edge of the paint, faceted light guide, clear cover, lower wing
    fV = _height_sdf(V, 0, 1, 2); skinL = inter(fN, fV, k=1.5)
    up = [(z, y) for _, y, z in LOW[::-1]]; ring = [(0, 781.5)]+up+FRAME_LOW[::-1][:-1]+[(0, 772)]
    half_poly = np.array(ring, float); full = np.r_[half_poly, (half_poly[1:-1]*(-1, 1))[::-1]]
    band = prism(full, -700, -440, plane=ZX); lz, ly = np.array(LAMP, float).T
    (uz, uy), (oz, oy) = np.array(LAMP[:7][::-1], float).T, np.array([LAMP[6], LAMP[7], LAMP[8], LAMP[0]], float).T          # upper and lower edge of the light
    lamp2 = {s: prism([(q[0]*s, q[1]) for q in (LAMP if s > 0 else LAMP[::-1])], -700, -440, plane=ZX) for s in (1, -1)}; lamps = union(lamp2[1], lamp2[-1])
    rearF = lambda x, y, z: (np.interp(y, [772, 800, 830, 846], [545, 520, 494, 488])-x)*.9
    tongue = inter(offset(band, 5), paint_low(), lambda x, y, z: skinL(x, y, z)+3.1, lambda x, y, z: -7-skinL(x, y, z), rearF, k=.5)          # goes up behind the paint, closes the joint
    K.cast('drl_frame', cut(union(inter(band, lambda x, y, z: skinL(x, y, z)+.8, lambda x, y, z: -26-skinL(x, y, z), rearF, k=1.2), tongue), inter(offset(lamps, 0), lambda x, y, z: -20-skinL(x, y, z)), k=.7), (478, 766, -134), (632, 850, 134), 'trim', g, h=.6, tris=40000)
    for s, n in ((1, 'right'), (-1, 'left')):
        lo, hi = (480, 774, min(14*s, 124*s)), (636, 848, max(14*s, 124*s))
        def roof(x, y, z):                       # two facets meeting in a ridge: the upper one catches the light
            a = np.abs(z); u, l = np.interp(a, uz, uy), np.interp(a, oz, oy); t = np.clip((y-l)/np.maximum(u-l, 1), 0, 1); return 1.2+np.where(t > .48, (t-.48)*9.5, (.48-t)*12)
        K.cast(f'drl_guide.{n}', inter(offset(lamp2[s], -1.3), lambda x, y, z: (skinL(x, y, z)+roof(x, y, z)+.9)*.8, lambda x, y, z: -19-skinL(x, y, z), lambda x, y, z: 28.5-np.hypot((x-509.1)*.9087+(y-743.4)*.4175, np.abs(z)-105.2), k=.4), lo, hi, 'led', g, h=.4, tris=12000)          # clear of the fork tubes
        K.cast(f'drl_lens.{n}', inter(offset(lamp2[s], -.3), lambda x, y, z: np.abs(skinL(x, y, z)+1.6)-.6), lo, hi, 'lens', g, h=.4, tris=8000)
        zz = 72.0*s; q = 804.0; c = np.array([float(N(q, 0.))-30, q, zz]); x0 = np.linspace(520, 625, 400); c[0] = x0[np.argmin(np.abs(skinL(x0, np.full(400, q), np.full(400, zz))))]; e = .5
        nn = unit([float(skinL(*(np.array(c)+np.eye(3)[i]*e))-skinL(*(np.array(c)-np.eye(3)[i]*e))) for i in range(3)])
        K.mount(f'daylight_{n}', 'dayLight', c-nn*1.5, axis=nn, forward=(0, 0, s), part=f'drl_lens.{n}')
        A, B, C_, T = FIN*(1, 1, s); up_ = np.array([0, 5.5, 0]); W = [A+up_*1.6, B+up_*.9, C_+up_*.8, A, B, C_, T]
        K.add(f'fin.{n}', W, [(0, 3, 4, 1), (1, 4, 5, 2), (3, 6, 4), (4, 6, 5)], 'trim', g, thick=2.4, bevel=.7, flip=s < 0, angle=20)
    # ---- black cover between the paint and the display: recessed centre panel, screw pockets, lip above the window
    half_c = [(0, 977), (24, 980.5), (36.2, 980), (57, 966), (66.6, 951), (49.0, 911.5), (47.6, 905.5), (0, 904.0)]; pc = np.array(half_c+[(-z, y) for z, y in half_c[::-1][1:-1]], float)
    plate = inter(prism(round_poly(pc, [0, 2, 5, 6, 3, 1.5, 1.5, 0, 1.5, 1.5, 3, 6, 5, 2], n=3), -700, -440, plane=ZX), fQ, lambda x, y, z: -15-fQ(x, y, z), k=1.4)
    panel = inter(prism(round_poly([(-22, 990), (22, 990), (15.5, 917), (-15.5, 917)], 2, n=3), -700, -440, plane=ZX), lambda x, y, z: -2.6-fQ(x, y, z))
    lip = inter(prism([(-47.6, 904.4), (47.6, 904.4), (49, 911), (-49, 911)], -700, -440, plane=ZX), lambda x, y, z: fQ(x, y, z)-2.0, lambda x, y, z: -14-fQ(x, y, z), k=1)
    e = .5; nQ = lambda y, z: unit((1, -(float(Q(y+e, abs(z)))-float(Q(y-e, abs(z))))/(2*e), -np.sign(z)*(float(Q(y, abs(z)+e))-float(Q(y, abs(z)-e)))/(2*e)))
    seat = {}; pockets = []; bosses = []
    for s in (1, -1): q = np.array([float(Q(SCREW[1], SCREW[2])), SCREW[1], SCREW[2]*s]); n_ = nQ(q[1], q[2]); seat[s] = (q-n_*3.4, n_); pockets.append(cyl(q-n_*3.4, q+n_*12, 8.2)); bosses.append(rib([(44.1*s, 951.3), (30*s, 934), (19*s, 918)], -700, -440, 3.0, edge=.5, plane=ZX))
    ribs = inter(union(*bosses), lambda x, y, z: fQ(x, y, z)-1.0, lambda x, y, z: -6-fQ(x, y, z), k=.6)
    K.cast('upper_cover', cut(union(cut(plate, panel, k=.6), lip, ribs, k=.8), *pockets, k=.8), (466, 894, -74), (600, 990, 74), 'plastic', g, h=.5, tris=40000)
    for s, n in ((1, 'right'), (-1, 'left')):
        q, ns = seat[s]; K.bolt(f'upper_cover_screw.{n}', q, ns, 5, 'button', 'dark_steel', g)
        K.mount(f'screen_mount_{n}', 'screen', q, axis=ns, forward=(1, 0, 0), part='upper_cover', size='M5', note='Schraube gemessen (tri 32/35/2/5), Gewinde geschaetzt')
    K.rod('headlight_stay', np.array([507.0, 893, 0]), CLAMP_FRONT+(3.0, -1.2, 0), 8, 'black', g)      # hidden stay to the front face of the top clamp, estimated
    indicators(K)

def indicators(K):
    """front indicators: same signal unit as at the rear (signals.py), rubber stalk and boot on the radiator shroud (root and tip tri 29/32)"""
    from signals import signal
    for s, n in ((1, 'right'), (-1, 'left')):
        g = 'stock_frontSignal'; m = np.array((1, 1, s)); a, b, base = np.array((431.6, 719.7, 229.))*m, np.array((433.2, 720.3, 299.))*m, SIG_BASE*m
        names = dict(lens=f'signal_lens.{n}', body=f'signal_housing.{n}', guide=f'signal_prism.{n}', led0=f'signal_led.{n}')
        ax = signal(K, lambda p: names.get(p, f'signal_{p}.{n}'), a, b, (1, 0, 0), g)
        K.pipe(f'signal_stalk.{n}', [base-(2, 0, 6*s), base+(8, .2, 10*s), a-ax*6, a+ax*3.5], [6.8, 6.6, 6.4, 5.6], 'hose', g, sides=22)
        boot = union(hull(np.array([(x, y, z*s) for x, y, z in ((381, 733, 176), (381, 697, 176), (449, 734, 168), (466, 697, 172), (381, 733, 209), (379, 697, 211), (444, 733, 208), (454, 697, 211))]), 9), cyl(base+(-3, 0, -8*s), base+(3, 0, 12*s), 12.5, edge=3), k=5)
        K.cast(f'signal_boot.{n}', boot, np.minimum((372, 690, 160*s), (476, 742, 220*s)), np.maximum((372, 690, 160*s), (476, 742, 220*s)), 'trim', g, h=.7, tris=6000)          # rounded box on the shroud (frames 2, 5, 35: x 380-452, y 697-734)
        K.mount(f'front_signal_{n}', 'frontSignal', base, axis=-ax, forward=(1, 0, 0), part=f'signal_stalk.{n}', size='M10',
                note='Stielende an der Kuehlerverkleidung trianguliert (29/32); Gewinde geschaetzt')
