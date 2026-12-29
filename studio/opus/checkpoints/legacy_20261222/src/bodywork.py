"""Bodywork of the MT-09 2024 (Midnight Cyan): painted fuel tank, black tank cover with filler cap, grilles and
intakes, side intake wings with decals, Yamaha emblems, MT logo, front fender.

Method: the character lines of the tank were measured as 3D curves with a multi-view curve fit on the calibrated
Yamaha 360-degree frames (refcal views, 4-5 frames per curve, rms 0.3-1.3 px = 0.5-2 mm). Smooth bicubic height
fields are fitted through those curves (least squares + bending energy, so measurement noise is smoothed, not
interpolated). The painted body is the intersection of the top, side and emblem-panel fields with blended
(rounded) creases, meshed implicitly (sdf) so the normals are exact: calm reflections, no facets.
Frame numbers in comments: 5 right side, 14 rear, 23 left, 32 front, +10 degrees per frame.
"""
import numpy as np
from sdf import *
from sdf import _len, _edge, _unit
import time

# ---- measured feature lines of the right tank side (mm, bike frame) ------------------------------------------
C = {
    # shoulder edge: seat junction J0 -> emblem-panel corner K1 (frames 2,5,8,11,14)
    'S': [[-161.2, 831.2, 42.1], [-162.1, 857.0, 52.4], [-141.1, 881.4, 58.8], [-115.3, 896.9, 73.5], [-91.8, 911.8, 92.2],
          [-67.6, 925.9, 110.7], [-40.6, 937.7, 126.7], [-12.3, 945.9, 142.6], [17.9, 944.9, 157.0], [47.7, 938.4, 170.9],
          [76.7, 931.9, 186.4], [105.2, 925.6, 203.1], [133.3, 919.4, 220.3], [161.2, 913.1, 237.9], [188.5, 907.3, 256.6],
          [205.6, 900.6, 271.8]],
    # upper light edge of the emblem panel K1 -> K2 (2,5,8,35)
    'T': [[205.8, 901.4, 271.8], [237.0, 897.9, 261.8], [268.3, 895.5, 251.7], [299.6, 894.2, 241.3], [330.8, 893.9, 230.7],
          [362.0, 894.6, 220.0]],
    # vertical crease behind the emblem K1 -> K4 (2,5,8,11)
    'E': [[206.5, 901.7, 272.1], [201.7, 885.8, 268.9], [196.6, 870.2, 264.8], [191.1, 854.9, 260.0], [185.3, 840.1, 254.4],
          [179.2, 825.7, 247.9], [172.8, 811.8, 240.5], [170.5, 803.1, 236.7]],
    # lower edge of the emblem panel K4 -> K5 (2,5,8,11,35)
    'H': [[170.0, 802.8, 236.4], [182.3, 800.2, 232.0], [201.7, 800.6, 230.0], [221.1, 801.4, 229.5], [240.4, 802.4, 229.4],
          [259.7, 803.7, 230.0], [279.1, 805.2, 230.5]],
    # front edge of the painted panel K5 -> K2, gap to the black wing (2,5,8,11,35)
    'G': [[279.0, 806.5, 230.3], [293.1, 817.4, 229.1], [305.7, 830.1, 228.8], [317.6, 843.4, 229.0], [329.3, 856.9, 229.5],
          [341.2, 870.3, 229.8], [353.0, 883.5, 228.6], [362.1, 895.1, 220.0]],
    # lower edge of the tank (fold): tail tip -> K4 (2,5,8,11)
    'L': [[-154.4, 711.1, 89.5], [-127.4, 701.8, 98.1], [-99.8, 697.8, 109.2], [-72.8, 696.5, 122.2], [-47.4, 704.2, 134.5],
          [-23.6, 716.1, 143.3], [-2.0, 729.4, 155.3], [24.6, 741.9, 161.7], [50.6, 755.5, 168.1], [76.6, 769.1, 174.5],
          [101.9, 781.1, 185.4], [123.6, 790.9, 203.6], [142.9, 799.1, 225.0], [170.0, 802.9, 236.4]],
    # seat notch, outer edge on the tank side: upper J0 -> nose, lower nose -> tail tip (2,5,8,11)
    'NU': [[-160.5, 831.9, 42.5], [-149.7, 825.1, 66.7], [-133.1, 818.3, 87.5], [-114.1, 810.9, 105.9], [-93.0, 802.2, 121.2],
           [-69.7, 792.2, 131.6], [-45.0, 781.7, 137.9], [-27.4, 767.3, 146.0]],
    'NL': [[-26.8, 767.6, 146.0], [-38.0, 749.3, 135.2], [-54.4, 736.5, 121.4], [-72.2, 725.2, 108.0], [-89.1, 715.6, 92.6],
           [-107.8, 709.9, 83.7], [-130.2, 707.1, 92.6], [-154.5, 711.2, 89.5]],
    # seat notch, inner edge of the chamfer = seat line (2,5,8,11)
    'MU': [[-163.0, 828.0, 36.0], [-163.8, 818.1, 46.4], [-141.6, 812.5, 63.4], [-120.0, 805.1, 80.6], [-98.3, 796.7, 97.1],
           [-75.4, 788.1, 111.9], [-53.1, 776.1, 124.8], [-33.0, 766.0, 138.0]],
    'ML': [[-33.0, 766.0, 138.0], [-47.5, 758.5, 135.3], [-66.7, 745.2, 129.9], [-87.8, 736.2, 122.1], [-109.6, 728.5, 114.9],
           [-132.1, 721.8, 109.0], [-154.9, 716.3, 103.5], [-158.0, 712.0, 84.0]],
    # lower edge of the light strip below the cover arm = intake rim (5,8)
    'ST': [[248.0, 946.7, 123.2], [276.7, 934.0, 140.6], [305.0, 921.4, 158.8], [332.5, 909.2, 178.2], [357.2, 897.2, 201.1]],
}
# centre line of the painted tank top behind the cover: frame-5 silhouette (50 % edge, 3 colours, -0.5 mm), was 2-9 mm low
CENTRE = [[-141.1, 892.7, 0], [-129.3, 904.5, 0], [-117.5, 916.2, 0], [-105.7, 927.3, 0], [-93.9, 938.6, 0], [-82.1, 949.5, 0],
          [-70.3, 959.7, 0], [-58.5, 969.0, 0], [-46.7, 977.7, 0], [-34.9, 985.8, 0], [-23.1, 992.5, 0], [-11.3, 998.0, 0],
          [0.5, 1001.5, 0], [330, 950, 0]]          # (330, 950): front end between the arms, estimated
# raised cover ducts: frame-5 top silhouette x 12..201 (crest |z| ~45 from the stereo cloud), top of the cover
TOP_SIL = [(12.3, 1012.1), (24.1, 1010.7), (35.9, 1010.4), (47.7, 1009.0), (59.5, 1007.8), (71.3, 1007.5), (83.1, 1007.5),
           (94.9, 1008.4), (106.7, 1009.9), (118.5, 1011.3), (130.3, 1012.8), (142.1, 1012.6), (153.9, 1012.8), (165.7, 1012.5),
           (177.5, 1012.3), (189.3, 1011.9), (201.1, 1010.7)]
# visible top in front of the cap: stereo-cloud medians (x, y, |z|) in 20 x 10 mm cells, score > 0.85, n >= 6
TOP_CLOUD = [(10, 1001.3, 25), (10, 992.4, 35), (10, 989.7, 45), (10, 1007.0, 55), (10, 995.7, 65), (10, 983.6, 75), (30, 1010.2, 25),
             (30, 1007.3, 35), (30, 1001.1, 45), (30, 1001.1, 55), (30, 992.8, 65), (30, 987.0, 75), (50, 1007.1, 25), (50, 1005.7, 35),
             (50, 1001.4, 45), (50, 1010.2, 55), (50, 998.6, 65), (50, 990.0, 75), (70, 995.7, 75), (90, 1007.3, 35), (90, 995.5, 75),
             (110, 1014.7, 45), (110, 1004.6, 55), (110, 1017.7, 65), (110, 1001.6, 75), (130, 1016.2, 35), (130, 1016.2, 45),
             (130, 1007.5, 55), (130, 1015.9, 65), (130, 1004.5, 75), (150, 1013.3, 35), (150, 1013.3, 45), (150, 1010.4, 55),
             (210, 998.3, 55), (230, 995.2, 45), (230, 995.1, 55), (230, 989.3, 65), (230, 983.5, 75), (250, 995.2, 45), (250, 992.3, 55),
             (250, 990.9, 65), (250, 983.8, 75), (270, 995.2, 45), (270, 983.9, 55), (270, 989.6, 65), (270, 983.7, 75), (290, 979.2, 55),
             (290, 972.2, 65), (290, 956.2, 75)]
def cover_thick(x):
    """cover plate thickness over the painted top; the rear tip (x -15) runs out as a wedge (silhouette shows no step)"""
    x = np.asarray(x, float); return np.where(x < 10, 2.0+4.0*np.clip((x+20)/30, 0, 1), 6.0+np.clip((x-100)/250, 0, 1)*4.0)
J0, K1, K2, K4, K5 = (-160.6, 831.5, 42.4), (205.8, 901.5, 271.8), (362.0, 895.2, 220.0), (170.0, 802.9, 236.4), (279.0, 806.5, 230.4)
NOSE, TAIL = (-27.1, 767.3, 146.0), (-154.1, 711.0, 89.6)       # notch nose (2,5,8,11 rms 1.4 px), tail tip (rms 1.8 px)
K3, FIN_TIP, FIN_REAR = (424.7, 882.7, 178.0), (401.0, 834.8, 171.7), (133.2, 790.4, 250.6)   # wing tip (5,8), fin tips (2,5,8,35)
EMBLEM = (238.5, 857.7)                                                    # emblem centre x,y (2,5,8,11), z on the panel
MT_LOGO = (-51.0, 966.0)                                                   # MT logo centre on the top (8,11,14 rms 3 px)
STRIPE = [[185.9, 805.5], [190.2, 809.2], [265.1, 817.6], [319.0, 887.5], [337.7, 885.1], [278.3, 807.9]]   # cyan decal (5)
CAP = (70.0, 0.0)                         # filler cap centre x,z: estimated from cover proportions (detail photos)
AXLE = (715.0, 300.0)                     # front axle (DEV_GUIDE)
# front fender (remeasured): painted shell (body colour: blue in the Icon Blue frames) + black stays to the fork feet
FENDER_RC = [(64.0, 318.0), (67.4, 322.0), (68.8, 324.6), (70.5, 325.0), (72.2, 325.4), (75.4, 325.6), (80.2, 325.5),
             (85.0, 324.8), (90.0, 323.9), (95.0, 323.2), (100.0, 322.7), (106.0, 322.7), (112.0, 322.0), (120.0, 318.5),
             (132.0, 314.0)]              # outer crown radius about the axle at z=0 (phi deg): frame-5 silhouette on z=0
                                          # (40 columns, tyre crown check 299 mm); behind the fork (>110 deg) estimated
FENDER_W = [(560, 97), (735, 97), (745, 94), (755, 86), (765, 78), (775, 72), (790, 67), (810, 63),
            (850, 62)]                    # half width over x: stereo-cloud sections x 700/715/760, y 490..600 (+-3 mm)
FENDER_YLOW = [(470, 585), (560, 562), (625, 546.4), (742, 546.4), (752, 560), (764, 577), (781, 589), (810, 591), (850, 594)]
                                          # lower edge of the side skirt (5, 2 gamma crops; tip 838.2/596.1 from 5)
FENDER_BOLTS = ((689.2, 474.5), (708.3, 423.3))   # fork-foot ear bosses (suspension, Bild 5/23); boss face z +-119
FORK_X600, FORK_DXDY = 574.97, -0.4175/0.9087     # fork leg axis (suspension.py): x at y=600 and slope dx/dy, |z| 105.2
# top clamp (suspension.py): steering axis, lower face along the axis (leg y 912), rear outline depth behind the axis
DSTEER = np.array([-0.4175, 0.9087]); HEAD_B = np.array([418.9, 880.0])
H_CLAMP = float(np.array([FORK_X600+(912-600)*FORK_DXDY, 912.0])@DSTEER)
CLAMP_REAR = [(0, 40), (46, 34), (104, 14), (132, -2)]


# ---- smooth height fields ----------------------------------------------------------------------------------
def _b(t):
    m = 1-t; t2 = t*t; t3 = t2*t
    return (m*m*m/6, (3*t3-6*t2+4)/6, (-3*t3+3*t2+3*t+1)/6, t3/6)
def _db(t):
    m = 1-t
    return (-m*m/2, (3*t*t-4*t)/2, (-3*t*t+2*t+1)/2, t*t/2)

class HField:
    """v = F(a, b): uniform bicubic B-spline through scattered points (least squares + bending energy).
    ax = (a, b, v) coordinate indices of the points, box = (a0, a1, b0, b1), sym: mirror points in b."""
    def __init__(s, pts, ax, box, step=20.0, lam=0.3, sym=False, w=None):
        P = np.asarray(pts, float); wt = np.ones(len(P)) if w is None else np.asarray(w, float)
        ia, ib, iv = ax
        if sym: Q = P.copy(); Q[:, ib] *= -1; P = np.r_[P, Q]; wt = np.r_[wt, wt]
        a0, a1, b0, b1 = box; s.h = step; s.a0, s.b0 = a0-step, b0-step
        s.na, s.nb = int(np.ceil((a1-a0)/step))+2, int(np.ceil((b1-b0)/step))+2
        na, nb = s.na+3, s.nb+3; A = np.zeros((len(P), na*nb))
        i, t = s._cell(P[:, ia], s.a0, s.na); j, u = s._cell(P[:, ib], s.b0, s.nb); Ba, Bb = _b(t), _b(u)
        for p in range(4):
            for q in range(4): np.add.at(A, (np.arange(len(P)), (i+p)*nb+j+q), Ba[p]*Bb[q])
        I = np.arange(na*nb).reshape(na, nb); R = []
        def rows(idx, c):
            M = np.zeros((idx[0].size, na*nb))
            for k, cc in zip(idx, c): M[np.arange(k.size), k.ravel()] += cc
            R.append(M)
        rows([I[:-2], I[1:-1], I[2:]], (1, -2, 1)); rows([I[:, :-2], I[:, 1:-1], I[:, 2:]], (1, -2, 1))
        rows([I[:-1, :-1], I[1:, :-1], I[:-1, 1:], I[1:, 1:]], (1.41, -1.41, -1.41, 1.41))
        R = np.concatenate(R); W = A*wt[:, None]
        s.c = np.linalg.solve(W.T@A+lam*R.T@R+1e-9*np.eye(na*nb), W.T@P[:, iv]).reshape(na, nb)
        s.res = A@s.c.ravel()-P[:, iv]
    def _cell(s, a, a0, n):
        u = (np.asarray(a, float)-a0)/s.h; i = np.clip(np.floor(u), 0, n-1).astype(int); return i, u-i
    def __call__(s, a, b, grad=False):
        i, t = s._cell(a, s.a0, s.na); j, u = s._cell(b, s.b0, s.nb); Ba, Bb = _b(t), _b(u); v = 0
        if grad: dA, dB = _db(t), _db(u); ga = gb = 0
        for p in range(4):
            for q in range(4):
                c = s.c[i+p, j+q]; v = v+c*Ba[p]*Bb[q]
                if grad: ga = ga+c*dA[p]*Bb[q]; gb = gb+c*Ba[p]*dB[q]
        return (v, ga/s.h, gb/s.h) if grad else v

def _pts(*names): return np.concatenate([np.asarray(C[n], float) for n in names])
def _xy(curve): return [(p[0], p[1]) for p in curve]
def _surfaces():
    """fit the side (z=Zv(x,y)), top (y=Yu(x,z)) and emblem panel (z=Zw(x,y)) fields"""
    # horizontal stretches of L and NL lie in the epipolar planes of the turntable: their depth z is weak -> low weight
    side = _pts('S', 'E', 'L', 'NU', 'NL'); w = np.ones(len(side)); n = np.cumsum([0]+[len(C[k]) for k in ('S', 'E', 'L', 'NU', 'NL')])
    w[[n[0], n[0]+1, n[3]]] = 0.3; w[n[2]+1:n[2]+6] = 0.15; w[n[4]+3:n[4]+7] = 0.1
    V = HField(side, (0, 1, 2), (-200, 450, 640, 1020), step=20, lam=0.15, w=w)
    sil = np.array([(x, y-float(cover_thick(x)), zz) for x, y in TOP_SIL for zz in (0.0, 35.0)])   # smooth crown, no separate ducts
    out = poly2d(cover_outline())
    cl = np.array([(x, y-(float(cover_thick(x)) if out(x, z) < 0 else 0.0), z) for x, y, z in TOP_CLOUD])
    base = np.r_[_pts('S', 'T')[2:], np.asarray(CENTRE, float), np.asarray(C['ST'])-(0, 4, 0)]
    top = np.r_[base, sil, cl]; w = np.r_[np.ones(len(base)+len(sil)), np.full(len(cl), 0.4)]
    U = HField(top, (0, 2, 1), (-200, 450, -320, 320), step=20, lam=0.25, sym=True, w=w)
    pan = _pts('E', 'T', 'G', 'H')
    W = HField(pan, (0, 1, 2), (100, 440, 740, 960), step=30, lam=0.05)
    return U, V, W

def _height_sdf(F, ia, ib, iv, sign=1):
    """approx. signed distance of the solid on the side v < F(a,b) (sign=1) of a height field"""
    def f(x, y, z):
        c = (x, y, np.abs(z)); v, ga, gb = F(c[ia], c[ib], grad=True)
        return sign*(c[iv]-v)/np.sqrt(1+ga*ga+gb*gb)
    return f

def _lerp_poly(outer, inner, V, depth):
    """seat notch with chamfer: removed region is polygon `outer` at the paint surface, `inner` at `depth` below it"""
    po, pi = poly2d(outer), poly2d(inner)
    def f(x, y, z):
        t = np.clip((V(x, y)-np.abs(z))/depth, 0, 1); return po(x, y)*(1-t)+pi(x, y)*t
    return f

def tank_body(U, V, W, front=True):
    fU = _height_sdf(U, 0, 2, 1); fV = _height_sdf(V, 0, 1, 2); fW = _height_sdf(W, 0, 1, 2)
    rear = lambda x, y, z: (-166+0.12*(y-830)-x)/1.007          # rear face above the seat (5: silhouette, 8, 11)
    L = np.asarray(C['L']+C['H'][1:]); Lx, Ly = L[:, 0], L[:, 1]
    bottom = lambda x, y, z: (np.interp(x, Lx, Ly)-1.0-y)*0.9   # fold along L/H
    front_f = lambda x, y, z: (x-x_front(y))/1.37
    back = [(-170, 700), (-420, 700), (-420, 1060), (-200, 1060), (-200, 845)]
    notch = _lerp_poly(_xy(C['NU'])+_xy(C['NL'])[1:]+back, _xy(C['MU'])+_xy(C['ML'])[1:]+back, V, 13.0)
    body = inter(fU, rear, k=14)
    body = inter(body, fV, k=3.5)
    body = inter(body, fW, k=2.2)
    body = inter(body, bottom, k=2.5)
    if front: body = inter(body, front_f, k=1.2)             # (front=False used to be ignored: name clash)
    Zc, Dc = np.asarray(CLAMP_REAR, float).T
    def clamp(x, y, z):                    # clear the top clamp by 3-4 mm: below its lower face or behind its rear edge
        hh = x*DSTEER[0]+y*DSTEER[1]; fw = (x-HEAD_B[0])*DSTEER[1]-(y-HEAD_B[1])*DSTEER[0]
        return np.minimum(hh-(H_CLAMP-4), fw+np.interp(np.abs(z), Zc, Dc)+3)
    body = inter(body, clamp, k=3)
    # pocket for the hidden front of the rider seat under the lip: 10 mm below the seat line, >= 16 mm inside the side
    ml = [(px, py-10*np.clip((-60-px)/40, 0, 1)) for px, py in _xy(C['ML'])[1:]]
    pocket_p = poly2d(_xy(C['MU'])+ml+[(-172, 690), (-420, 690), (-420, 1060), (-200, 1060), (-200, 845)])
    # keep the core in front of the seat (|z| < 60, x > -112): the seat flanks fill the notch at the sides only,
    # without it the side view is open at x -110..-45, y 734..800 (reference closed)
    core = lambda x, y, z: np.maximum(np.abs(z)-60, -112-x)
    notch_side = lambda x, y, z: np.maximum(notch(x, y, z), -core(x, y, z))
    pocket = lambda x, y, z: np.maximum(np.maximum(pocket_p(x, y), np.abs(z)-(V(x, y)-16)), -core(x, y, z))
    return cut(body, notch_side, pocket, k=1.5)
def x_front(y): return 279+0.938*(y-806.5)                     # front edge plane of the paint along G (2,5,8,11,35)


# ---- black parts ----------------------------------------------------------------------------------------------
def cover_outline():
    """plan outline (x, z) of the black tank cover, right half, rear centre -> front arm -> inner front.
    Rear width +-88 (14), rear tip x=-15 (2,8,14 rms 1.2 px), arm along the intake rim ST (5,8); rest estimated
    from the detail photos (tankdeckel_schallgitter, cockpit_tank_oben)."""
    a = np.deg2rad(np.linspace(180, 95, 12)); rear = np.c_[CAP[0]+86*np.cos(a), 86*np.sin(a)]
    arm = [(150, 87), (200, 84), (240, 108), (285, 140), (330, 172), (356, 195), (372, 186), (352, 150), (300, 104), (250, 62), (232, 40), (226, 0)]
    half = np.r_[rear, arm]
    return np.r_[half, (half*(1, -1))[::-1][1:-1]]

# ---- frame clearance (chassis.frame_half): the Deltabox beams run into the tank's lower flanks at x 212..360, y 794..845,
# |z| 140..232. The tank, its trim and fins are hollowed out around the beams with 1.5 mm gap below a skin of t mm; in the
# skin (and in the thin wing sheets) only the beam itself + 0.2 mm is removed, so no visible outer surface moves.
FRAME_BOX = ((200, 378), (785, 862), (128, 244))           # x, y, |z| ranges where the beams meet the tank parts (+8 mm margin)
def _local(f, lo, hi, m=8.0):
    """evaluate f only within m mm of the box [lo, hi]; elsewhere the box distance (>= m)"""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    def g(x, y, z):
        X, Y, Z = np.broadcast_arrays(x, y, z)
        d = np.sqrt(sum(np.maximum(np.maximum(lo[i]-A, A-hi[i]), 0)**2 for i, A in enumerate((X, Y, Z))))
        out = np.maximum(d, m); i = d < m
        if i.any(): out[i] = f(X[i], Y[i], Z[i])
        return out
    return g
def frame_local(s):
    """chassis frame half s (1 right, -1 left), evaluated only near the tank"""
    from chassis import frame_half
    (x0, x1), (y0, y1), (z0, z1) = FRAME_BOX
    lo, hi = (x0, y0, z0 if s > 0 else -z1), (x1, y1, z1 if s > 0 else -z0)
    return _local(frame_half(s), lo, hi)
def frame_clear(part, sides, t, g0=0.2, g1=1.5):
    """part minus (frame + g0) minus (frame + g1 where deeper than t inside the part); frame evaluated once per point"""
    def f(x, y, z):
        d = np.minimum.reduce([np.broadcast_to(fr(x, y, z), np.broadcast(x, y, z).shape) for fr in sides]) if len(sides) > 1 else sides[0](x, y, z)
        p = part(x, y, z)
        return np.maximum(p, -np.minimum(d-g0, np.maximum(d-g1, p+t)))
    return f

def build(K):
    U, V, W = _surfaces()
    FR = {s: frame_local(s) for s in (1, -1)}; both = [FR[1], FR[-1]]
    print('  bodywork fit rms mm: side %.2f top %.2f panel %.2f' % tuple(np.sqrt((F.res**2).mean()) for F in (V, U, W)))
    zU = lambda x, z: U(np.asarray(x, float), np.abs(np.asarray(z, float)))
    def nU(x, z):
        v, gx, gz = U(np.asarray(x, float), np.asarray(z, float), grad=True); n = np.array([-gx, 1, -gz]); return n/np.linalg.norm(n)
    def nW(x, y):
        v, gx, gy = W(np.asarray(x, float), np.asarray(y, float), grad=True); n = np.array([-gx, -gy, 1]); return n/np.linalg.norm(n)

    # ---- painted tank ------------------------------------------------------------------------------------------
    body = frame_clear(tank_body(U, V, W), both, 3.0)
    t0 = time.time(); K.cast('tank.body', body, (-185, 688, -304.8), (432, 1030, 304.8), 'graphite', 'tank', h=1.2, tris=110000); print('  tank.body %.0f s' % (time.time()-t0))

    # black front panel between the wings = face of the intake ducts behind the wings (35: black, 1000-1060 px)
    plate = inter(tank_body(U, V, W, front=False), lambda x, y, z: np.abs(x-x_front(y)-1.4)/1.37-1.4, lambda x, y, z: np.abs(z)-205, k=0.6)
    plate = frame_clear(plate, both, 1.2)
    K.cast('tank.front_panel', plate, (270, 690, -215.6), (440, 1030, 215.6), 'trim', 'tank', h=0.7, tris=8000)

    # black lower trim below the fold (2,5,8: dark band 8-10 px under L)
    L = np.asarray(C['L']+C['H'][1:]); Lx, Ly = L[:, 0], L[:, 1]
    SW = lambda x, y: np.minimum(V(x, y), W(x, y))             # tank side: side field, emblem panel at the front
    trim = inter(lambda x, y, z: np.abs(z)-(SW(x, y)-3.0), lambda x, y, z: (SW(x, y)-14)-np.abs(z),
                 lambda x, y, z: np.maximum(y-(np.interp(x, Lx, Ly)-0.5), np.interp(x, Lx, Ly)-11-y),
                 lambda x, y, z: np.maximum(x-283, -150-x), k=1.0)
    trim = frame_clear(trim, both, 2.0)
    K.cast('tank.lower_trim', trim, (-166, 672, -280), (296, 822, 280), 'trim', 'tank', h=1.0, tris=16000)

    # ---- cover with filler cap, grilles, intakes ----------------------------------------------------------------
    out = poly2d(cover_outline())
    thick = cover_thick
    cover = inter(lambda x, y, z: out(x, z), lambda x, y, z: y-(U(x, np.abs(z))+thick(x)), lambda x, y, z: (U(x, np.abs(z))-5)-y, k=2.0)
    # pockets for the two grilles (detail photo: elongated mesh fields on the arms)
    gr = round_poly([(178, 46), (222, 52), (288, 111), (270, 118), (210, 70)], 3)     # front corner >= 4 mm from the cover edge
    def slope(x, z):                                           # |grad| of the top: depths measured along the normal
        e, az = 0.5, np.abs(z)
        return np.sqrt(1+((U(x+e, az)-U(x-e, az))/(2*e))**2+((U(x, az+e)-U(x, np.abs(az-e)))/(2*e))**2)
    grille = lambda x, y, z: np.maximum(poly2d(gr)(x, np.abs(z)), (U(x, np.abs(z))+thick(x)-3.0)-y)
    K.cast('tank.cover', cut(cover, grille, k=0.8), (-25, 880, -204.8), (385, 1040, 204.8), 'satin', 'tank', h=0.8, tris=60000)
    def mesh(x, y, z):
        m = slope(x, z); yt = U(x, np.abs(z))+thick(x)-2.4*m     # sheet 2.4 mm normal, top 1.2 below the cover (thinner sheets tear)
        return np.maximum(poly2d(gr)(x, np.abs(z))+0.9, np.abs(y-yt)/m-1.2)
    K.cast('tank.grille_mesh', mesh, (170, 920, -135), (298, 1040, 135), 'core', 'tank', h=0.6, tris=8000)

    # filler cap: bead-blasted aluminium ring, 5 socket screws, black lid with key flap (detail photos)
    cy = float(zU(CAP[0], 0)+thick(CAP[0])); n = nU(CAP[0], 0); c0 = np.array([CAP[0], cy, 0.0])
    K.lathe('tank.cap_ring', [(48, -0.5), (48, 2.6), (49.2, 3.4), (71, 3.4), (72.5, 2.4), (73, -0.5)], c0, n, 'alloy', 'tank', sides=96, angle=40)
    K.lathe('tank.cap_lid', [(0, 4.8), (36, 4.8), (44, 4.2), (46.5, 2.8), (47, 0.0)], c0, n, 'satin', 'tank', sides=96, angle=40)
    w2 = _unit(np.cross(n, (1, 0, 0))); u = np.cross(w2, n)        # in-plane axes of the cap: u forward, w2 sideways
    K.cast('tank.cap_flap', prism(round_poly([(-12, -20), (12, -20), (16, 22), (-16, 22)], 3), 4.6, 7.2, edge=1.0, plane=(c0, (0, 0, 1), (1, 0, 0))),
           c0-50, c0+50, 'satin', 'tank', h=0.4, tris=3000)
    for i in range(5):
        a = np.deg2rad(90+72*i); p = c0+62*(np.cos(a)*u+np.sin(a)*w2)+n*3.4
        K.bolt(f'tank.cap_screw{i}', p, n, 5, 'socket', 'steel', 'tank')
    K.mount('tank_filler_centre', 'tankRing', c0+n*4.8, axis=n, forward=(1, 0, 0), part='tank.cap_ring', size='5x M5 on PCD 124',
            note='cap centre x estimated from cover proportions (+-15 mm); height on the fitted top surface')
    p = np.array([-40.0, float(zU(-40, 0)), 0.0]); K.mount('tank_top_centre', 'tankBag', p, axis=nU(-40, 0), part='tank.body',
            note='centre of the painted tank top between cover and MT logo, magnetic/strap tank bag')

    # side intakes at the front of the cover arms: light rim (ST, 5/8) and dark duct behind
    st = np.asarray(C['ST'])
    for d in (1, -1):
        sfx = '' if d > 0 else '.L'
        rim = [st[0]+(0, 12, -10), st[-1]+(4, 13, -8), st[-1]+(4, 0, 0), st[0]]
        rim = [np.array(p)*(1, 1, d) for p in rim]
        K.loft(f'tank.intake_rim{sfx}', [[rim[0], rim[1]], [rim[3], rim[2]]], 'trim', 'tank', loop=False, cap=False, thick=2.5, recalc=False, flip=d < 0)

    # ---- wing (gloss black) with MT-09 print, winglet fin, cyan decal, emblem ------------------------------------
    for d in (1, -1):
        sfx = '' if d > 0 else '.L'; m = np.array([1, 1, d])
        quad = np.array([[K5[0]+1.5, K5[1]+1, K5[2]-1.5], [K2[0]+1.5, K2[1]-1, K2[2]-1.5], [K3[0], K3[1]-3, K3[2]], [FIN_TIP[0]-6, FIN_TIP[1]+10, FIN_TIP[2]+2]])*m
        K.grid(f'tank.wing{sfx}', [[quad[0], quad[3]], [quad[1], quad[2]]], 'fairing', 'tank', u=6, v=6, thick=3.0, flip=d > 0, angle=40)
        # fin: wedge blade from the rear tip under the panel to the front tip (5,8,2,35)
        P = np.array([FIN_REAR, (279, 798, 233), FIN_TIP, (360, 812, 205), (250, 787, 228)])
        o = P[0]; uu = _unit(P[2]-P[0]); nn = _unit(np.cross(P[1]-P[0], P[2]-P[0])); nn = nn if nn[2] > 0 else -nn; vv = np.cross(nn, uu)
        loc = [((p-o)@uu, (p-o)@vv) for p in P]
        loc = [loc[i] for i in (0, 4, 1, 3, 2)]          # outline order rear tip -> lower edge -> front tip (was a bow-tie)
        fin = prism(round_poly(loc, [2, 6, 4, 6, 2]), -12, 0, edge=1.5, plane=(o, uu, vv))
        if d > 0:                                        # each side clears its own frame half (frame_L is not a mirror of frame_R)
            K.cast('tank.fin', frame_clear(fin, [FR[1]], 2.0), (120, 770, 150), (415, 850, 270), 'fairing', 'tank', h=0.7, tris=6000)
            finL = lambda x, y, z, f=fin: f(x, y, -z)
            K.cast('tank.fin.L', frame_clear(finL, [FR[-1]], 2.0), (120, 770, -270), (415, 850, -150), 'fairing', 'tank', h=0.7, tris=6000)
        # wing sheet (3 mm): boolean with the frame half + 0.2 mm, cutter limited to the wing's front end (beam crossing x 314..346)
        K.cast(f'tank.cut_wing{sfx}', inter(offset(FR[d], 0.2), box((335, 830, 205*d), (90, 70, 60))), (285, 790, 170 if d > 0 else -240), (385, 870, 240 if d > 0 else -170),
               'ink', 'tank', h=0.6, tris=0)
        K.boolean(f'tank.wing{sfx}', f'tank.cut_wing{sfx}')
    K.mount('wing_right_front_screw', 'sideWing', (FIN_TIP[0]-25, FIN_TIP[1]-2, FIN_TIP[2]+3), axis=(0.1, 0, 1), part='tank.fin', size='M5',
            note='screw on the fin nose, position from frames 5/11 (+-5 mm)')
    K.mount('wing_left_front_screw', 'sideWing', (FIN_TIP[0]-25, FIN_TIP[1]-2, -FIN_TIP[2]-3), axis=(0.1, 0, -1), part='tank.fin.L', size='M5',
            note='mirror of the right side')

    onto = ['tank.body'] if K.get('tank.body') else []
    if onto:
        for d in (1, -1):
            sfx = '' if d > 0 else '.L'; ez = float(W(EMBLEM[0], EMBLEM[1])); nE = nW(*EMBLEM)
            v2, f2 = _stripe2d(K, d)
            K.project(f'tank.stripe{sfx}', v2, f2, ((0, 0, 300*d), (d, 0, 0), (0, 1, 0)), onto, 'stripe', 'tank', lift=0.08, height=0.05)
            emblem(K, f'tank.emblem{sfx}', np.array([EMBLEM[0], EMBLEM[1], ez*d]), nE*np.array([1, 1, d]))
            # MT-09 print on the wing, running up the diagonal (5: 1188,447 -> 1290,402; cap height 12 px)
            wq = np.array([K5, K2, K3, FIN_TIP], float); nw = _unit(np.cross(wq[1]-wq[3], wq[2]-wq[0])); nw = nw if nw[2] > 0 else -nw
            tu = _unit(np.array([0.93, 0.40, -0.12])); tu = _unit(tu-nw*(tu@nw)); tv = np.cross(nw, tu); c = np.array([350.0, 850.0, 210.0])
            if K.get('tank.wing'):
                pv, pf = K.fill2d(lettering('MT-09', 15.0, wide=1.55))
                m3 = np.array([1, 1, d]); pl = (c*m3+nw*m3*40, tu*m3*d, tv*m3)      # left side: mirrored, but reads normally
                K.project(f'tank.wing_print{sfx}', pv, pf, pl, [f'tank.wing{sfx}'], 'print', 'tank', lift=0.06, height=0.04)
                K.cast(f'tank.cut_print{sfx}', inter(offset(FR[d], 0.2), box((335, 830, 205*d), (90, 70, 60))), (285, 790, 170 if d > 0 else -240), (385, 870, 240 if d > 0 else -170),
                       'ink', 'tank', h=0.6, tris=0)
                K.boolean(f'tank.wing_print{sfx}', f'tank.cut_print{sfx}')
        # MT logo on the top rear (11, 14): flat print, projected straight down
        v2, f2 = K.fill2d(MT_POLYS)
        K.project('tank.mt_logo', v2, f2, ((MT_LOGO[0], 1100, 0), (0, 0, 1), (1, 0, 0)), onto, 'stripe', 'tank', lift=0.08, height=0.05)

    fender(K)


def _stripe2d(K, d):
    p = np.asarray(STRIPE, float)*(d, 1)          # plane u axis = d*x
    return K.fill2d([p if d > 0 else p[::-1]])

# MT logo outline (mm, centred), drawn after frames 8/11/14: three slanted bars and a wedge, 46 x 36 mm
MT_POLYS = [
    [(-23, 18), (-16, 18), (-7, -17), (-11, -18)],
    [(-13, 18), (-6, 18), (-2, 3), (-6, -6)],
    [(-3, 18), (4, 18), (2, 9), (-1, 9)],
    [(6, 18), (23, 18), (-4, -18), (-6, -14), (4, 10)],
]
# own MT-09 lettering, angular sports style (letter cells 10 mm high, italic by shear)
GLYPH = {
    'M': [[(0, 0), (2.4, 0), (2.4, 6.2), (4.2, 2.2), (5.8, 2.2), (7.6, 6.2), (7.6, 0), (10, 0), (10, 10), (7.4, 10), (5, 4.8), (2.6, 10), (0, 10)]],
    'T': [[(0, 7.8), (3.8, 7.8), (3.8, 0), (6.2, 0), (6.2, 7.8), (10, 7.8), (10, 10), (0, 10)]],
    '-': [[(0.5, 4), (5, 4), (5, 6), (0.5, 6)]],
    '0': [[(0, 1.6), (1.6, 0), (8.4, 0), (10, 1.6), (10, 8.4), (8.4, 10), (1.6, 10), (0, 8.4)], [(2.4, 2.3), (2.4, 7.7), (7.6, 7.7), (7.6, 2.3)]],
    '9': [[(0, 0), (8.4, 0), (10, 1.6), (10, 8.4), (8.4, 10), (1.6, 10), (0, 8.4), (0, 5.6), (1.6, 4), (7.6, 4), (7.6, 2.2), (0, 2.2)], [(2.4, 5.9), (2.4, 7.8), (7.6, 7.8), (7.6, 5.9)]],
}
def lettering(text, size, gap=0.18, shear=0.25, wide=1.0):
    polys, x = [], 0.0
    for ch in text:
        g = GLYPH[ch]; w = max(p[0] for p in g[0])
        for ring in g:
            polys.append([((px*wide+x+py*shear)*size/10, py*size/10) for px, py in ring])
        x += w*wide+gap*10
    allp = np.concatenate([np.asarray(p) for p in polys]); c = (allp.min(0)+allp.max(0))/2
    return [[(px-c[0], py-c[1]) for px, py in p] for p in polys]

def emblem(K, name, c, n):
    """Yamaha tuning-fork emblem: chrome ring, three crossed tuning forks, recessed dark ground (5: 40 px = 50 mm)"""
    R = 25.0; u, v, w = frame(n, (0, 1, 0)); c = np.asarray(c, float)
    pl = (c, u, v)
    ring = prism(round_poly([(R*np.cos(a), R*np.sin(a)) for a in np.linspace(0, 2*np.pi, 64, endpoint=False)], 0), -1.0, 3.2, edge=1.0, plane=pl)
    ground = cut(ring, prism([(0.86*R*np.cos(a), 0.86*R*np.sin(a)) for a in np.linspace(0, 2*np.pi, 64, endpoint=False)], 1.6, 5, plane=pl), k=0.4)
    forks = []
    for k in range(3):
        a = np.deg2rad(90+120*k); e = np.array([np.cos(a), np.sin(a)]); q = np.array([-e[1], e[0]])
        tines = [[tuple(0.30*R*e+s*0.16*R*q), tuple(0.93*R*e+s*0.16*R*q)] for s in (-1, 1)]     # ends run into the ring
        bow = [tuple(0.30*R*e+0.16*R*q*np.cos(t)-0.12*R*e*np.sin(t)) for t in np.linspace(0, np.pi, 9)]
        stem = [tuple(-0.93*R*e), tuple(0.18*R*e)]
        for path in tines+[bow, stem]: forks.append(rib(path, 0.9, 3.2, 0.10*R, edge=0.5, plane=pl))
    shape = union(ground, *forks, k=1.2)
    K.cast(name+'_body', shape, c-R-6, c+R+6, 'chrome', 'tank', h=0.25, tris=24000)
    K.cast(name+'_ground', prism([(0.85*R*np.cos(a), 0.85*R*np.sin(a)) for a in np.linspace(0, 2*np.pi, 180, endpoint=False)], 0.2, 1.75, edge=0.4, plane=pl), c-R-4, c+R+4, 'black', 'tank', h=0.3, tris=2000)


# ---- front fender ---------------------------------------------------------------------------------------------
def _seg_interp(x, tab):
    """piecewise linear y(x) and its slope (for distance normalisation of the cut functions)"""
    X, Y = np.asarray(tab, float).T; s = np.diff(Y)/np.diff(X); i = np.clip(np.searchsorted(X, x)-1, 0, len(s)-1)
    return np.interp(x, X, Y), s[i]

def fender_shapes():
    """-> (shell, stay): painted shell (crown + side skirts, wall 3 mm) and the right stay (left = mirror).
    Section of the shell about the axle: superellipse cap (n 2.4, depth 44) on vertical skirts, |z| <= W(x).
    Measured: crown radius (5), width (cloud), skirt edge (5, 2), tip (5), stays (5, 2, cloud y 490/530/560)."""
    ax, ay = AXLE; Pr, Rr = np.asarray(FENDER_RC, float).T; Xw, Ww = np.asarray(FENDER_W, float).T
    n, DP, T = 2.4, 44.0, 3.0
    def pol(x, y): return np.hypot(x-ax, y-ay), np.degrees(np.arctan2(y-ay, x-ax))
    def width(x, y):                         # skirts turn in to |z| 74 just in front of the fork tubes (axis |z| 105.2)
        fw = (x-(FORK_X600+(np.maximum(y, 562)-600)*FORK_DXDY))*0.9087; b = np.clip((fw-19)/24, 0, 1); b = b*b*(3-2*b)
        return 74+(np.interp(x, Xw, Ww)-74)*b
    def se(x, y, z):
        r, ph = pol(x, y); W = width(x, y); Rc = np.interp(ph, Pr, Rr)
        a = np.abs(z)/W; s = np.maximum(r-(Rc-DP), 0)/DP; q = (a**n+s**n)**(1/n)+1e-9
        return q-1
    def outer(x, y, z):                      # normalised by the numerical gradient: true 3 mm wall everywhere
        e = 0.3; d = se(x, y, z); gx = se(x+e, y, z)-se(x-e, y, z); gy = se(x, y+e, z)-se(x, y-e, z); gz = se(x, y, z+e)-se(x, y, z-e)
        return d*2*e/(np.sqrt(gx*gx+gy*gy+gz*gz)+1e-9)
    wall = shell(outer, T)
    def bottom(x, y, z):
        yl, sl = _seg_interp(x, FENDER_YLOW); return (yl-y)/np.sqrt(1+sl*sl)
    def front(x, y, z):                      # tip on z=0 at 67.4 deg, the edge sweeps back ~20 mm to the corners
        r, ph = pol(x, y); return (67.4+5.0*(np.abs(z)/62)**2-ph)*np.pi/180*r
    def rear(x, y, z):                       # rear end between the fork legs (estimated, hidden)
        r, ph = pol(x, y); return (ph-129.0)*np.pi/180*r
    shell_f = inter(wall, bottom, front, rear, k=1.2)

    def zm(x, y):                            # mid surface of the stay (4 mm): flange z 120.5..124.5 (cloud 124), flush with the skirt
        b = np.clip((y-484)/60, 0, 1); b = b*b*(3-2*b); base = 122.5+(95.0-122.5)*b        # flare as in 32 (z 122 -> 97)
        c = np.clip((y-544)/8, 0, 1); c = c*c*(3-2*c); base = base-3.2*c                   # tucked behind the skirt edge
        w = np.clip((x-712)/26, 0, 1); w = w*w*(3-2*w); return base-(base-91.8)*w          # front wing bends in to z 91.8
    outline = poly2d(round_poly([(652, 565), (650, 549), (676, 486), (680, 433), (690, 411), (708, 406), (724, 410),
                                 (737, 431), (736, 565)], [2, 8, 10, 8, 10, 12, 10, 6, 2]))
    def stay_f(x, y, z):
        e = 0.5; m = zm(x, y); gx = (zm(x+e, y)-zm(x-e, y))/(2*e); gy = (zm(x, y+e)-zm(x, y-e))/(2*e)
        plate = (np.abs(z-m)-2.0)/np.sqrt(1+gx*gx+gy*gy)
        return _edge(plate, outline(x, y), 1.2)
    holes = [cyl((bx, by, 122.0), (bx, by, 131), 8.0) for bx, by in FENDER_BOLTS]+[cyl((bx, by, 110), (bx, by, 131), 3.3) for bx, by in FENDER_BOLTS]
    return shell_f, cut(stay_f, *holes, k=0.5)

def fender(K):
    """painted shell close over the tyre (crown 23-25 mm above the tread) with a short pointed beak, black stays
    bolted to the outside of the fork-foot ears (2 x M6 per side in counterbores)"""
    ax, ay = AXLE; shell_f, stay_f = fender_shapes()
    for old in ('fender.rear', 'fender.rear.L'):          # parts of the former fender (stale in the cache with --only)
        o = K.get(old)
        if o is not None: import bpy; bpy.data.objects.remove(o, do_unlink=True)
    K.cast('fender.shell', shell_f, (520, 535, -104), (848, 632, 104), 'fairing', 'stock_frontFender', h=0.8, tris=36000)
    K.cast('fender.stay', stay_f, (640, 398, 84), (746, 572, 128), 'satin', 'stock_frontFender', h=0.6, tris=9000, mirror=True)
    for d in (1, -1):
        sfx = '' if d > 0 else '.L'
        for j, (bx, by) in enumerate(FENDER_BOLTS):
            K.bolt(f'fender.bolt{j}{sfx}', (bx, by, 122.0*d), (0, 0, d), 6, 'flange', 'dark_steel', 'stock_frontFender')
            K.mount(f'front_fender_bolt{j}_{"right" if d > 0 else "left"}', 'frontFender', (bx, by, 120.5*d), axis=(0, 0, d), part=f'fender.stay{sfx}',
                    size='M6', note='inner stay face on the fork-foot boss (boss z +-119, blend of the forging); bolt head picked z +-124.7 (Bild 5/23), modelled head top +-126.9 in a counterbore')
    onto = ['fender.shell'] if K.get('fender.shell') else []
    if onto and K.want('fender.yamaha'):
        # YAMAHA on the front of the crown (32: u 970-1032, v 599-606 -> 84 mm wide; centre/height matched in 32: phi 77.5, 19)
        a = np.deg2rad(77.5); Rc = float(np.interp(77.5, *np.asarray(FENDER_RC).T)); nrm = np.array([np.cos(a), np.sin(a), 0])
        p = np.array([ax, ay, 0])+Rc*nrm; v2, f2 = K.glyphs('YAMAHA', 19.0, spacing=1.15)
        v2 = v2*np.array([84.0/np.ptp(v2[:, 0]), 1.0])
        K.project('fender.yamaha', v2, f2, (p+nrm*40, (0, 0, -1), (-np.sin(a), np.cos(a), 0)), onto, 'lettering', 'stock_frontFender', lift=0.08, height=0.05)
