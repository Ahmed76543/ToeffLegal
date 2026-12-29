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
    'NU': [[-160.5, 831.9, 42.5], [-149.7, 825.1, 66.7], [-133.1, 818.3, 87.5], [-114.1, 810.9, 105.9], [-93.0, 802.5, 120.6],
           [-69.7, 792.6, 131.0], [-50.0, 783.2, 138.2], [-36.0, 775.8, 143.0], [-27.4, 767.3, 146.0]],
    # lower outer edge, traced again 22.12.2026 (2,5,8,11; the depth used to be a guess 15 mm too low): soft round-over, runs out at the tail tip
    'NL': [[-26.8, 767.6, 146.0], [-31.7, 757.2, 145.0], [-42.0, 749.3, 142.5], [-53.0, 741.0, 139.0], [-66.0, 733.3, 134.0], [-80.0, 726.0, 128.5], [-95.0, 719.3, 122.0],
           [-110.0, 713.6, 114.5], [-126.0, 709.4, 107.0], [-142.0, 709.4, 101.5], [-160.0, 711.4, 97.0]],
    # lower edge of the light strip below the cover arm = intake rim (5,8)
    'ST': [[248.0, 946.7, 123.2], [276.7, 934.0, 140.6], [305.0, 921.4, 158.8], [332.5, 909.2, 178.2], [357.2, 897.2, 201.1]],
}
# outline of the rider seat flank in the notch, upper rear -> rounded tip -> lower rear: mean of frames 2, 5, 8, 11, 23 on the flank surface
# (22.12.2026, spread +-3 mm). tail.py shapes the seat with the same line; the notch keeps SEAT_GAP around it
SEAT_LINE = np.array([(-164, 822.3, 52), (-150, 817.2, 75), (-138, 812.6, 90), (-124, 807.8, 98.5), (-110, 803.4, 106), (-97, 799.1, 112.5), (-83, 794.4, 119), (-69, 788.9, 125), (-57, 782.4, 129.5), (-49.5, 775.0, 131.5),
                      (-46.2, 767.2, 132.5), (-48, 760.0, 131), (-54, 754.6, 128.5), (-66, 748.0, 123), (-80, 741.4, 117), (-95, 735.8, 111.5), (-108, 731.2, 107.5), (-122, 726.4, 104), (-136, 721.6, 102), (-150, 716.8, 101), (-162, 712.8, 101)])
SEAT_GAP = 1.4
def _seat_notch():
    """MU / ML: seat line moved outwards by the gap, as smooth curves that meet at the tip"""
    p = spline(SEAT_LINE, 4); t = np.gradient(p[:, :2], axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; q = p.copy(); q[:, :2] += SEAT_GAP*np.stack([-t[:, 1], t[:, 0]], 1); i = int(np.argmax(q[:, 0]))
    return np.concatenate([[(-163.0, 829.0, 36.0)], q[1:i+1]]).tolist(), np.concatenate([q[i:], [(-166.0, 710.0, 84.0)]]).tolist()
C['MU'], C['ML'] = _seat_notch()
# centre line of the painted tank top behind the cover: frame-5 silhouette (50 % edge, 3 colours, -0.5 mm), was 2-9 mm low
CENTRE = [[-141.1, 892.7, 0], [-129.3, 904.5, 0], [-117.5, 916.2, 0], [-105.7, 927.3, 0], [-93.9, 938.6, 0], [-82.1, 949.5, 0],
          [-70.3, 959.7, 0], [-58.5, 969.0, 0], [-46.7, 977.7, 0], [-34.9, 985.8, 0], [-23.1, 992.5, 0], [-11.3, 998.0, 0],
          [0.5, 1001.5, 0], [330, 950, 0]]          # (330, 950): front end between the arms, estimated
# ---- hollow in the tank shoulder (22.12.2026). Stereo points on the high gloss paint were up to 15 mm wrong, so the hollow is built from edges: foot of its inner wall, crest of
# the wall and ridge on the outer side, read in the rider and top views (cameras solved, 1-3 mm) and in frames 2, 5, 23; the ridge also agrees with the front/rear silhouettes
FOOT = [(262, 942.5, 129), (245, 939, 127.6), (236, 938, 128.6), (217, 936, 130.4), (192, 934, 134.5), (164, 933.5, 138.4), (139, 933.5, 142.4), (112, 935, 145.8), (88.5, 938.5, 148.3), (71, 942, 150),
        (67, 943.5, 155), (72, 944.3, 162), (88, 944, 170)]                             # inner wall -> round the nose
CREST = [(141, 992.3, 98.2), (119, 994.3, 100), (101, 994.8, 102.3), (75.3, 992.8, 107.5), (59.5, 989.3, 112.2), (46, 984.8, 117), (36.2, 980.3, 122), (29.9, 974.8, 127.2), (27, 967.8, 135.8), (29.3, 964.8, 140), (36.9, 959.8, 149), (50, 956.6, 159), (76, 954, 175)]
RIDGE = np.array([(60, 957, 163), (83, 953, 177), (99, 949.5, 189), (113, 945.8, 199), (127, 942, 208.5), (140, 938.8, 217), (150, 936, 223.5), (160, 933.4, 230), (170, 931, 236), (180, 928.3, 242),
         (190, 925.5, 248.5), (200, 922.5, 256), (208, 920.5, 261)], float)      # sharp edge, 18-28 deg inside the vertical flank; the rounding takes 2-3 mm off
RIDGE_T = np.array([(213, 919.5, 261.5), (225, 918, 256), (253, 916, 244.5), (282, 914.2, 234.5), (311, 912, 224.8), (340, 909.5, 215), (362, 907, 208)], float)      # above the emblem panel, 45 deg band
LABEL = np.array([(234.3, 934.3, 141), (241.5, 918.6, 206.5), (206.1, 933.7, 141.3), (217.6, 916.5, 207.3)])           # corners of the warning label on the floor of the hollow (+-1 mm)
HULL = np.array([(22, 976.5, 124), (30, 972, 131.5), (36, 967.5, 138), (46, 961.5, 148), (52, 959, 155), (57, 957, 162), (-5, 970.5, 119), (-32, 970, 97), (-8, 960.5, 127), (-20, 960.5, 120), (-49, 960, 87), (-19, 950.5, 137),
                 (-70, 949.5, 76)], float)      # rear shoulder: silhouettes of 20 frames (+-2 mm)
# ---- black tank cover, measured 22.12.2026: border to the paint row by row in eight turntable frames (left and right agree within 3 mm); corners from the turntable
# and from three detail photos whose cameras were solved together (residual 2-5 px). x, y, |z|
PB = np.array([(-12.5, 1000, 0), (-12, 1000.3, 26), (2, 1002, 45), (25.8, 1003.2, 66), (50, 1001.8, 83.5), (63.3, 1000.8, 87.5), (80, 999.4, 92.5), (96, 998, 96), (118, 995.1, 97.6), (135.7, 992.2, 98.6), (153, 989.3, 100), (165.8, 986.4, 100.5),
      (177.3, 983.5, 101), (185.6, 980.6, 101.6), (191.3, 977.7, 102.7), (197.5, 974.8, 104.2), (202.3, 971.9, 105.7), (208.7, 969.1, 107.2), (214.2, 966.2, 108.5), (219.9, 963.3, 110), (224.1, 960.4, 111.8), (230.3, 957.5, 113.6), (235, 954.6, 115),
      (241, 951.6, 117), (246.5, 948.9, 119), (254, 946, 122.8), (264.7, 943.2, 129.2), (273, 940.5, 135), (281, 937.8, 140.6), (289, 935, 146), (297, 932, 151.5), (305, 929, 157.2), (317.4, 924.9, 165.8), (325.4, 922.1, 171), (331.7, 919.4, 175),
      (340, 916.7, 180.3), (346.6, 913.9, 185), (354.2, 911.2, 190.2), (361, 907.5, 195.2), (368, 902.5, 200)], float)
CV = {k: np.array(v, float) for k, v in dict(A=(271.8, 990.6, 61.5), A1=(203.5, 1010.3, 36.3), V1=(166.5, 1012.3, 48), V2=(130, 1012.3, 55.6), V3=(75.6, 1006.4, 80), B=(242.4, 986.6, 95), B2=(168, 994.5, 89), C=(253.5, 962.9, 111.6),
      D=(299.1, 951.7, 93.1), E=(319.7, 959.7, 72), F=(240, 980, 27), S=(270.9, 973.8, 87.9)).items()}
GRILLE = [(249, 64.2), (209, 50.9), (129.7, 66.5), (121.5, 78.6), (231, 82)]       # sound grille in the arm (x, |z|)
J0, K1, K2, K4, K5 = (-160.6, 831.5, 42.4), (205.8, 901.5, 271.8), (362.0, 895.2, 220.0), (170.0, 802.9, 236.4), (279.0, 806.5, 230.4)
NOSE, TAIL = (-27.1, 767.3, 146.0), (-154.1, 711.0, 89.6)       # notch nose (2,5,8,11 rms 1.4 px), tail tip (rms 1.8 px)
DUCT = dict(OT=(432.6, 874.2, 192.1), OB=(384.8, 837.8, 197.8), IB=(365.9, 823.2, 171.0), IT=(410.9, 867.9, 172.1))      # rim of the intake duct in the wing (32, 33, 35)
FIN = [(384.5, 828, 198.5), (299.8, 782.8, 235), (295.5, 766, 219.5), (293.7, 765.1, 196.2), (163.8, 780.9, 222), (173, 772, 212), (139, 789, 206), (168, 801.5, 227),
       (280, 804.8, 224.5), (384, 835.5, 196.5), (378, 833, 187), (280, 805, 194), (170, 801, 196), (173, 773, 196)]     # winglet fin (2, 5, 32-36, 1); inner points estimated
FIN_SCREW = (312.7, 782.8, 214.9); FIN_N = np.cross(np.subtract(FIN[3], FIN[0]), np.subtract(FIN[1], FIN[0])); FIN_N = FIN_N/np.linalg.norm(FIN_N)*np.sign(FIN_N[0])
EMBLEM = (238.5, 857.7)                                                    # emblem centre x,y (2,5,8,11), z on the panel
MT_LOGO = (-51.0, 966.0)                                                   # MT logo centre on the top (8,11,14 rms 3 px)
STRIPE = [[185.9, 805.5], [190.2, 809.2], [265.1, 817.6], [319.0, 887.5], [337.7, 885.1], [278.3, 807.9]]   # cyan decal (5)
CAP = (81.8, 998.0)                       # filler cap: centre x, top of the ring y (three photos, +-2 mm); ring radius 54.7, lid 36.6, five screws on radius 46.4
AXLE = (715.0, 300.0)                     # front axle (DEV_GUIDE)
# front fender: one gloss shell with two wide side blades in front of the fork (body colour in the Icon Blue frames).
# Edges measured with refcal/curves.py in frames 5, 2, 35, 32 (median 0.25 px = 0.4 mm), rear end in 5 and 2, z of the rear skirt estimated.
FENDER_RC = [(64.0, 325.0), (67.4, 325.2), (68.8, 325.3), (72.2, 325.4), (75.4, 325.6), (80.2, 325.5), (85.0, 324.8), (90.0, 323.9), (95.0, 323.2),
             (100.0, 322.7), (106.0, 322.7), (112.0, 322.4), (122.9, 322.6), (129.3, 323.2), (135.9, 325.8), (141.2, 328.7), (146.7, 329.4), (151.7, 327.9), (158.0, 324.1)]   # crown radius about the axle at z=0 (phi deg)
FENDER_FE = np.array([[838.8, 596.7, 0], [837.0, 596.7, 9], [832.0, 596.6, 20], [826.0, 596.3, 30], [820.0, 595.9, 38], [811.0, 595.2, 46], [799.5, 594.0, 54], [787.0, 592.0, 60.5], [776.1, 588.6, 66.0], [764.4, 581.9, 72.5], [753.1, 572.9, 79.0], [743.9, 562.1, 86.4], [738.4, 548.8, 93.6]])      # front edge, beak to blade; tip arc from the tangents of the outline in 5, 2 and 35
FENDER_K1 = np.array([[738.4, 550.5, 94.5], [729.9, 552.2, 99.8], [710.0, 550.0, 109.2], [690.0, 549.0, 119.0], [669.1, 547.1, 122.3], [648.1, 544.2, 122.8]])      # crease crown / blade
FENDER_BF = np.array([[738.4, 550.5, 93.1], [736.9, 531.2, 93.0], [738.1, 511.8, 95.1], [739.9, 492.7, 96.2], [741.6, 473.5, 97.4], [741.6, 454.0, 98.6], [742.4, 434.7, 99.9], [743.5, 416.1, 100.8], [739.2, 399.4, 108.4], [723.5, 385.8, 114.1]])      # front edge of the blade
FENDER_E = np.array([[650.0, 520.0, 122.5], [663.0, 500.0, 122.5], [675.5, 480.7, 125.1], [682.9, 447.9, 127.3], [696.0, 420.3, 126.8], [700.0, 392.0, 125.8]])      # rear edge of the blade in front of the fork tube
FENDER_SEC = [(56, 620), (70, 609), (77, 602), (84, 593), (91, 581), (105, 569)]      # crown section at x 690 from the outline in frame 32 (z, y)
FENDER_REAR = [(115, 236), (122, 242), (127, 250), (133, 263), (139, 278), (144, 293), (150, 301), (155, 307), (157.5, 318)]      # lower edge of the rear skirt (phi, r)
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
    w[[n[0], n[0]+1, n[3]]] = 0.3; w[n[2]+1:n[2]+6] = 0.15; w[n[4]+3:] = 0.6
    V = HField(side, (0, 1, 2), (-200, 450, 640, 1020), step=20, lam=0.15, w=w)
    # top shell: cover border, centre line, rear shoulder; in front it only has to stay above the hollow
    Sx = np.array(C['S'], float); far = np.r_[RIDGE[4::2]+(0, 13, 0), RIDGE_T[1::2]+(0, 18, 0)]; b = PB[PB[:, 0] < 250]
    top = np.r_[b, np.asarray(CENTRE[:-2], float), Sx[2:][Sx[2:, 0] < 40], HULL, RIDGE[:4]+(0, 1.5, 0), far]; w = np.r_[np.ones(len(b)+len(CENTRE)-2+(Sx[2:, 0] < 40).sum()), np.full(len(HULL), 3.), np.full(4, 2.), np.full(len(far), .5)]
    U = HField(top, (0, 2, 1), (-200, 450, -320, 320), step=22, lam=0.09, sym=True, w=w)
    print('  tank top residual mm: border', np.abs(U.res[:len(b)]).max().round(1), 'rear shoulder', np.abs(U.res[len(top)-len(HULL)-4-len(far):len(top)-4-len(far)]).max().round(1))
    pan = _pts('E', 'T', 'G', 'H')
    W = HField(pan, (0, 1, 2), (100, 440, 740, 960), step=30, lam=0.05)
    # floor of the hollow, its inner wall (ruled from crest / cover border to the foot) and the bands from the shoulder edges S and T up to the ridge
    q = PB[PB[:, 0] > 268]; ft = np.array(FOOT, float); fl = np.r_[LABEL, RIDGE[3:]+(0, 1, 0), RIDGE_T-(0, .5, 0), q, ft[1:10]]
    F = HField(fl, (0, 2, 1), (20, 450, 90, 330), step=30, lam=.15, w=np.r_[np.full(4, 3.), np.ones(len(RIDGE)-3+len(RIDGE_T)), np.full(len(q), 1.5), np.full(9, 1.2)]); print('  hollow floor residual mm', np.round(F.res, 1).tolist())
    i = np.interp(np.arange(248, 142, -8), PB[:, 0], np.arange(len(PB))); cr = np.r_[np.stack([np.interp(i, np.arange(len(PB)), PB[:, k]) for k in range(3)], 1), np.array(CREST, float)]
    def along(P, n): P = spline(P, 8); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; return P, s
    pc, sc = along(cr, 8); pf, sf = along(ft, 8); xm = 78; ic, jf = int(np.argmin(np.abs(pc[:len(pc)*2//3, 0]-xm))), int(np.argmin(np.abs(pf[:len(pf)*2//3, 0]-xm))); R = []
    for x in np.arange(250, xm-1, -8.): R.append((np.array([np.interp(-x, -pc[:ic+2, 0], pc[:ic+2, k]) for k in range(3)]), np.array([np.interp(-x, -pf[:jf+2, 0], pf[:jf+2, k]) for k in range(3)])))
    for t in np.linspace(.06, 1, 16): R.append((np.array([np.interp(sc[ic]+t*(sc[-1]-sc[ic]), sc, pc[:, k]) for k in range(3)]), np.array([np.interp(sf[jf]+t*(sf[-1]-sf[jf]), sf, pf[:, k]) for k in range(3)])))
    # the wall has two facets: 47 deg from the crest, then 65 deg down to the floor; their edge is the straight reflection line in frames 2, 5, 8, 23, 26 (y 956 -> 950)
    up, dn = [], []; nm = len(np.arange(250, xm-1, -8.))
    for i, (a, b_) in enumerate(R):
        if i < nm: ym = min(np.interp(a[0], [78, 100, 150, 190, 220, 245], [955.5, 954, 952, 950.5, 949.5, 947]), a[1]-1.5); m = np.array([a[0], ym, max(b_[2]-(ym-b_[1]-1.5)/2.14, a[2]+1)])
        else: d = (b_-a)*(1, 0, 1); d /= np.linalg.norm(d)+1e-9; m = a+.7*(b_-a)+d*6.5*np.clip(1-(i-nm+1)/11, 0, 1)
        up += [a+(m-a)*t for t in (-.8, -.4, 0, .33, .67, 1, 1.3)]; dn += [m+(b_-m)*t for t in (-1, -.5, 0, .5, 1, 1.25)]
    fit = lambda P: HField(np.array(P), (0, 2, 1), (-10, 300, 70, 215), step=14, lam=.03); Wa = fit(up), fit(dn); print('  hollow wall residual mm', *[np.abs(q.res).max().round(1) for q in Wa])
    def band(lo, hi, box): p = np.array([a+(b_-a)*t for a, b_ in zip(lo, hi) for t in (-.6, 0, .5, 1, 1.6)]); return HField(p, (0, 1, 2), box, step=30, lam=.03)
    at = lambda P, x: np.stack([np.interp(x, P[:, 0], P[:, k]) for k in range(3)], 1); T = np.array(C['T'], float)
    r0 = np.r_[[(20, 962, 149), (40, 959, 157)], RIDGE+(0, 1.2, 1.4)]; Bs = band(at(Sx, r0[:, 0]), r0, (-10, 330, 860, 1000)); Bt = band(at(T, RIDGE_T[:, 0]), RIDGE_T, (150, 420, 860, 1000)); print('  bands residual mm', np.abs(Bs.res).max().round(1), np.abs(Bt.res).max().round(1))
    return U, V, W, F, Wa, Bs, Bt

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

def tank_body(U, V, W, F, Wa, Bs, Bt, front=True):
    fF = _height_sdf(F, 0, 2, 1, -1); hw = union(*[_height_sdf(q, 0, 2, 1, -1) for q in Wa], k=3); fBs = _height_sdf(Bs, 0, 1, 2); fBt = _height_sdf(Bt, 0, 1, 2)
    def fWa(x, y, z): return hw(np.clip(x, -8, 298), y, np.clip(np.abs(z), 72, 213))
    hollow = lambda x, y, z: inter(fF, fWa, k=8)(x, y, z)                     # space above the floor and in front of the inner wall
    fU = _height_sdf(U, 0, 2, 1); fV = _height_sdf(V, 0, 1, 2); fW = _height_sdf(W, 0, 1, 2)
    rear = lambda x, y, z: (-166+0.12*(y-830)-x)/1.007          # rear face above the seat (5: silhouette, 8, 11)
    L = np.asarray(C['L']+C['H'][1:]); Lx, Ly = L[:, 0], L[:, 1]
    bottom = lambda x, y, z: (np.interp(x, Lx, Ly)-1.0-y)*0.9   # fold along L/H
    front_f = lambda x, y, z: (x-x_front(y))/1.37
    back = [(-170, 700), (-420, 700), (-420, 1060), (-200, 1060), (-200, 845)]
    box2 = (-215, -10, 690, 850); sm = lambda k: _xy(spline(np.array(C[k], float), 4))
    po = grid2(poly2d(sm('NU')+sm('NL')[1:]+back), box2, 1.2); pi = grid2(poly2d(_xy(C['MU'])+_xy(C['ML'])[1:]+back), box2, 1.2)
    def floor(x, y):                                          # chamfer between outer edge (paint surface) and seat line: depth from the four traces
        a, b = po(x, y), pi(x, y); t = np.clip(-a/np.maximum(b-a, .3), 0, 1); up = np.interp(x, [-150, -130, -80, -60, -46], [3, 4, 5.5, 8, 13]); lo = np.interp(x, [-160, -145, -126, -110, -80, -50], [1, 2, 6, 10, 14, 14])
        return V(x, y)-np.where(y > 767.4, up, lo)*t
    zc = grid2(floor, box2, 1.2)
    def notch(x, y, z): return np.maximum(po(x, y), (zc(x, y)-np.abs(z))*.8)
    body = cut(inter(fU, rear, k=14), lambda x, y, z: np.maximum(hollow(x, y, z), 12-x), k=3.5)
    body = inter(inter(body, fBs, k=5), fBt, k=5)
    body = inter(body, fV, k=2.2)
    body = inter(body, fW, k=2.2)
    body = inter(body, bottom, k=2.5)
    if front:                                                 # flat 45 degree lip along the front edge: the bright line beside the wing (frame 5)
        shell_ = body
        def body(x, y, z): b, q = shell_(x, y, z), front_f(x, y, z); return np.maximum(np.maximum(b, q), (b+q)*.7071+1.5)
    Zc, Dc = np.asarray(CLAMP_REAR, float).T
    def clamp(x, y, z):                    # clear the top clamp by 3-4 mm: below its lower face or behind its rear edge
        hh = x*DSTEER[0]+y*DSTEER[1]; fw = (x-HEAD_B[0])*DSTEER[1]-(y-HEAD_B[1])*DSTEER[0]
        return np.minimum(hh-(H_CLAMP-4), fw+np.interp(np.abs(z), Zc, Dc)+3)
    body = inter(body, clamp, k=3)
    # keep the core in front of the seat (|z| < 60, x > -112): the seat flanks fill the notch at the sides only,
    # without it the side view is open at x -110..-45, y 734..800 (reference closed)
    core = lambda x, y, z: np.maximum(np.abs(z)-60, -112-x)
    notch_side = lambda x, y, z: np.maximum(notch(x, y, z), -core(x, y, z))
    def f(x, y, z):                                           # lower chamfer edge: soft round-over like in the photos, upper edge and tip crisp
        k = 2.5+12*np.clip((764-y)/8, 0, 1)*np.clip((-36-x)/12, 0, 1)*np.clip((x+150)/25, 0, 1); a, b = body(x, y, z), -notch_side(x, y, z); h = np.clip(.5+.5*(a-b)/k, 0, 1); d = b*(1-h)+a*h+k*h*(1-h)
        return np.maximum(d, np.minimum(-pi(x, y), core(x, y, z)))           # inside the seat line everything but the core is open
    return f
def x_front(y): return 279+0.938*(y-806.5)                     # front edge plane of the paint along G (2,5,8,11,35)


# ---- black parts ----------------------------------------------------------------------------------------------
PB_PLAN = np.r_[PB[:, [0, 2]], [(374, 204.5), (440, 204.5), (440, 0)]]           # everything in front of / inside the border (x, |z|) is no paint
def pb_y(x): return np.interp(x, PB[:, 0], PB[:, 1])
def rim_y(x):
    """top of the cover: rim around the cap (4.3 deg forward, silhouette of frame 5), then the hollow between the arms down to the lip at the ignition lock"""
    P = spline(np.array([(118, 1003.9, 0), (141, 1001.6, 0), (165, 998, 0), (190, 992.6, 0), (215, 986.3, 0), (238, 980, 0), (252, 976, 0)], float), 6); return np.where(x < 118, 1006.6-.0746*(x-81.8), np.interp(x, P[:, 0], P[:, 1]))
def paint_cut():
    """space of the black cover, removed from the painted tank"""
    d = grid2(poly2d(PB_PLAN), (-60, 450, -10, 330), 1.0); X = np.array([-60, 60, 120, 190, 205, 232, 246, 460.]); Y = np.array([986, 988, 982, 965, 925, 925, 880, 880.])
    return lambda x, y, z: np.maximum(d(x, np.abs(z))-.35, (np.interp(x, X, Y)-y)*.8)
def _plane(n, p): n = np.asarray(n, float)/np.linalg.norm(n); d = float(n@np.asarray(p, float)); return lambda x, y, z: n[0]*x+n[1]*y+n[2]*np.abs(z)-d
def _sym(g): return lambda x, y, z: g(x, y, np.abs(z))
def cover_shapes():
    """black tank cover (both sides): rim and hollow, arms with grille, screw facet, column behind the fork; returns (cover, front arm, plateau height, facet normal)"""
    A, A1, V1, V2, V3, B, B2, C_, D_, E_, F_, S_ = (CV[k] for k in ('A', 'A1', 'V1', 'V2', 'V3', 'B', 'B2', 'C', 'D', 'E', 'F', 'S'))
    # plateau of the arms: quadratic through the measured corners and the grille corners
    q = np.array([A, A1, B, V1, V2, V3, B2, (249, 995.5, 64.2), (209, 1007.5, 50.9), (129.7, 1009.5, 66.5), (122, 1003.2, 78.6), (231, 992.4, 82), (201, 1010.7, 37), (152, 1012.7, 51)], float)
    basis = lambda x, z: [np.ones_like(x*z), (x-170)/60, (z-65)/25, ((x-170)/60)**2, (x-170)*(z-65)/1500, ((z-65)/25)**2]
    wq = np.array([3, 3, 3, 2, 2, 2, 2, 1, 1, 1, 1, 1, 2, 2.]); co = np.linalg.lstsq(np.stack(basis(q[:, 0], q[:, 2]), 1)*wq[:, None], q[:, 1]*wq, rcond=None)[0]; print('  cover plateau residual mm', np.round(np.stack(basis(q[:, 0], q[:, 2]), 1)@co-q[:, 1], 1).tolist())
    P = lambda x, az: sum(c*b for c, b in zip(co, basis(x, az)))
    plan = grid2(poly2d(np.r_[PB[:25, [0, 2]], [(253.5, 111.6), (299.1, 93.1), (319.7, 72), (323, 60), (323, 0)]]), (-40, 340, -10, 140), .8)
    sl = lambda x: np.interp(x, [-12, 25, 50, 75, 120, 168, 200, 242], [.72, .66, .62, .6, .52, .78, 1.15, 1.6])
    def bevel(x, y, z): k = sl(x); return (y-pb_y(x)-.4+k*(plan(x, np.abs(z))+.6))/np.sqrt(1+k*k)
    top = lambda x, y, z: (y-rim_y(x))*.985
    lip = lambda x, y, z: (x-239.5)*.99+(y-980)*.12
    slab = inter(top, bevel, lip, lambda x, y, z: plan(x, np.abs(z))+.6, lambda x, y, z: np.where(x < 208, pb_y(x)-6, 931)-y, k=2.2)
    # arms: inner slope between the crest V and the foot line, in front the wall beside the ignition lock
    cx, cz, cy = np.array([75.6, 130, 166.5, 203.5, 240, 300]), np.array([80, 55.6, 48, 36.3, 27.2, 27]), np.array([1007.4, 1012.3, 1012.3, 1010.3, 981, 981.]); fx, fz = np.array([75.6, 105, 130, 166.5, 203.5, 240, 300]), np.array([79, 58, 43.5, 33, 27.5, 27, 27.])
    def inner(x, y, z):
        zf = np.interp(x, fx, fz); yf = rim_y(np.minimum(x, 240)); zc = np.maximum(np.interp(x, cx, cz), zf+.3); yc = np.maximum(np.interp(x, cx, cy), yf+1); t = (y-yf)/(yc-yf); g = (zc-zf)/(yc-yf); return (zf+(zc-zf)*t-np.abs(z))/np.sqrt(1+g*g)
    nw = np.cross(A1-A, E_-A); nw = nw/np.linalg.norm(nw)*np.sign(-nw[2]); nf = np.cross(F_-A1, np.array([300, 950, 60.])-A1); nf = nf/np.linalg.norm(nf)*np.sign(nf[1])
    wall = lambda x, y, z: np.minimum(_plane(nw, A)(x, y, z), _plane(nf, A1)(x, y, z))
    s0 = np.array([A, E_, D_, C_, B]); cs = s0.mean(0); ns = np.linalg.svd(s0-cs)[2][2]; ns = ns*np.sign(ns[1]); facet = _plane(ns, cs)
    plate = lambda x, y, z: (y-P(x, np.abs(z)))*.93
    arm = inter(plate, bevel, inner, wall, facet, lambda x, y, z: plan(x, np.abs(z))+.6, lambda x, y, z: 66-x, lambda x, y, z: np.maximum(np.where(x < 208, pb_y(x)-6, 931)-y, x-247), k=1.6)
    cap = inter(plate, facet, wall, lambda x, y, z: plan(x, np.abs(z))+.4, lambda x, y, z: -facet(x, y, z)-6, lambda x, y, z: 215-x, k=1.3)          # screw facet with its rim over the recess
    # column behind the fork and the stepped recess between column and front arm (its three inner facets read in frames 2, 26, 29, 35; depth estimated)
    core = _sym(hull([E_-3*ns, (301, 948, 93.5), (306, 936, 93.5), (312, 922, 93), (326, 887, 94.5), (353, 887, 66), (340, 887, 51), (285, 958, 57), (275, 900, 45), (270, 940, 90), (275, 900, 90)], k=.8))
    # faceted insert in the recess, 3-4 mm gap to the column (corners tri 2, 5, 29, 35: (256.4, 956.2, 117), (299, 947.2, 97.8), (300, 938.6, 119), 0.1-1.3 px)
    insert = hull([(299.5, 947.2, 97.8), (259, 954, 114.5), (300, 938.6, 119), (305, 919, 110), (318, 888, 111), (309, 921, 98), (320, 888, 98), (262, 900, 104), (285, 900, 90), (266, 942, 102)], k=.8)
    body = union(union(slab, arm, k=2.5), cap, core, k=.6)
    ax = np.array([.0744, .9972, 0]); c0 = np.array([CAP[0], CAP[1], 0]); body = cut(body, cyl(c0-ax*7, c0+ax*40, 58.7), k=2.4)          # recess of the filler cap with a rounded lip
    body = cut(body, _sym(cyl(S_-ns*3.2, S_+ns*14, 9.9)), k=1.2)
    # front arm: bar from the screw facet to the wing, flat top 12 mm wide, 10 mm high outer side; its end carries a small triangular recess
    bar = hull([(246.8, 947.6, 119.4), (252, 953.4, 121), (255.4, 958, 117.2), (264, 947, 114), (366.4, 901.5, 199.6), (357.4, 919.5, 194), (361, 918.8, 182), (406, 894.2, 183.7), (371, 896.5, 201.2), (362, 906, 177), (300, 912, 128)], k=1.4)
    nt = np.cross(np.array([361, 918.8, 182])-(371, 896.5, 201.2), np.array([406, 894.2, 183.7])-(371, 896.5, 201.2)); nt = nt/np.linalg.norm(nt)*np.sign(nt[0]+nt[1]); tri = np.array([(361, 918.8, 182), (371, 896.5, 201.2), (406, 894.2, 183.7)]); ct = tri.mean(0); tr = ct+(tri-ct)*.68
    bar = cut(bar, hull(np.r_[tr-nt*1.6, tr+nt*9], k=.3), k=.4)
    back = hull([(259, 944, 113), (361, 905, 180), (366, 886, 180), (264, 886, 113), (255, 944, 118), (357, 905, 185), (362, 886, 185), (260, 886, 118)], k=.5)
    return body, union(bar, back, k=.6), insert, P, ns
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
    SF = _surfaces(); U, V, W = SF[:3]
    FR = {s: frame_local(s) for s in (1, -1)}; both = [FR[1], FR[-1]]
    print('  bodywork fit rms mm: side %.2f top %.2f panel %.2f' % tuple(np.sqrt((F.res**2).mean()) for F in (V, U, W)))
    zU = lambda x, z: U(np.asarray(x, float), np.abs(np.asarray(z, float)))
    def nU(x, z):
        v, gx, gz = U(np.asarray(x, float), np.asarray(z, float), grad=True); n = np.array([-gx, 1, -gz]); return n/np.linalg.norm(n)
    def nW(x, y):
        v, gx, gy = W(np.asarray(x, float), np.asarray(y, float), grad=True); n = np.array([-gx, -gy, 1]); return n/np.linalg.norm(n)

    # ---- painted tank ------------------------------------------------------------------------------------------
    body = frame_clear(cut(tank_body(*SF), paint_cut(), k=.5), both, 3.0)
    t0 = time.time(); K.cast('tank.body', body, (-185, 688, -304.8), (432, 1030, 304.8), 'graphite', 'tank', h=1.2, tris=110000); print('  tank.body %.0f s' % (time.time()-t0))

    # black front panel between the wings = face of the intake ducts behind the wings (35: black, 1000-1060 px)
    plate = inter(tank_body(*SF, front=False), lambda x, y, z: np.abs(x-x_front(y)-1.4)/1.37-1.4, lambda x, y, z: np.maximum(np.abs(z)-181, y-905+np.maximum(np.abs(z)-145, 0)*.27), k=0.6)
    plate = frame_clear(plate, both, 1.2)
    K.cast('tank.front_panel', plate, (270, 690, -215.6), (440, 1030, 215.6), 'trim', 'tank', h=0.7, tris=8000)

    # black lower trim below the fold: strip 13-16 mm high, set back under the paint edge and leaning inwards (lower edge read in frame 5, set-back tri 2/5/8, +-4 mm)
    L = np.asarray(C['L']+C['H'][1:]); Lx, Ly = L[:, 0], L[:, 1]; SW = lambda x, y: np.minimum(V(x, y), W(x, y))             # tank side: side field, emblem panel at the front
    tx = np.linspace(-165, 290, 92); ty = np.interp(tx, Lx, Ly); tz = np.convolve(np.pad(SW(tx, ty)-np.interp(tx, [-155, -100, -64, -44, 40, 283], [3, 3, 5, 9, 8, 5]), 4, 'edge'), np.ones(9)/9, 'valid')
    tl = np.interp(tx, [-161, -150, -124, -102, -60, -36, -26, 47, 120, 160, 283], [705, 696.5, 685, 682, 681.5, 692.5, 700.2, 738.5, 768, 784, 811])
    zs = lambda x, y: np.interp(x, tx, tz)-.35*(np.interp(x, tx, ty)-y)
    trim = inter(lambda x, y, z: (np.abs(z)-zs(x, y))*.93, lambda x, y, z: (zs(x, y)-3.2-np.abs(z))*.93, lambda x, y, z: np.maximum(y-np.interp(x, tx, ty)-1.2, np.interp(x, tx, tl)-y)*.88, lambda x, y, z: np.maximum(x-283, -160-x), k=.7)
    clear = lambda x, y, z: np.maximum(trim(x, y, z), 1.0-np.minimum(both[0](x, y, z), both[1](x, y, z)))
    K.cast('tank.lower_trim', clear, (-168, 676, -280), (296, 824, 280), 'plastic', 'tank', h=.8, tris=20000)

    # ---- black cover with filler cap, grilles, screw facets and front arms -----------------------------------------
    cover, farm, insert, P, ns = cover_shapes(); gr = poly2d(round_poly(GRILLE, 4)); slope = lambda x, az: np.sqrt(1+((P(x+.5, az)-P(x-.5, az)))**2+((P(x, az+.5)-P(x, az-.5)))**2)
    grille = lambda x, y, z: np.maximum(gr(x, np.abs(z)), P(x, np.abs(z))-2.6*slope(x, np.abs(z))-y)
    K.cast('tank.cover', cut(cover, grille, k=0.8), (-20, 878, -126.8), (364, 1022, 126.8), 'plastic', 'tank', h=0.8, tris=60000)
    def mesh(x, y, z): az = np.abs(z); m = slope(x, az); return np.maximum(gr(x, az)+.7, np.abs(y-P(x, az)+2.4*m)/m-1.2)          # fine wire mesh, top 1.2 mm below the plateau
    K.cast('tank.grille_mesh', mesh, (110, 960, -95), (262, 1022, 95), 'core', 'tank', h=0.6, tris=8000)
    K.cast('tank.front_arm', farm, (240, 878, 105), (414, 966, 210), 'trim', 'tank', h=.7, tris=9000); K.mirror('tank.front_arm', 'tank.front_arm.L')
    K.cast('tank.front_insert', insert, (250, 880, 84), (328, 962, 126), 'trim', 'tank', h=.6, tris=5000); K.mirror('tank.front_insert', 'tank.front_insert.L')
    for d, t in ((1, 'right'), (-1, 'left')):
        m = np.array([1, 1, d]); K.bolt(f'tank.cover_screw.{t}', (CV['S']-ns*3.2)*m, ns*m, 6, 'button', 'dark_steel', 'tank')

    # filler cap (three detail photos): bead-blasted ring with five countersunk screws at 0, +-65, +-130 deg, black lid, key flap, tongue to the rear
    n = np.array([.0744, .9972, 0]); u = np.array([.9972, -.0744, 0]); w2 = np.array([0, 0, 1.]); c0 = np.array([CAP[0], CAP[1], 0.0]); cp = lambda x, h, z: c0+u*x+n*h+w2*z
    bx = lambda x0, x1, h0, h1, zz, e=.4: box(cp((x0+x1)/2, (h0+h1)/2, 0), (x1-x0, h1-h0, 2*zz), edge=e, R=np.array([u, n, w2]))
    an = np.radians([0, 65.1, 130.2, -130.2, -65.1]); sc = [cp(46.4*np.cos(a), 0, 46.4*np.sin(a)) for a in an]
    ring = cut(cyl(cp(0, -5.5, 0), c0, 54.7, edge=.8), cyl(cp(0, -9, 0), cp(0, 4, 0), 36.9), bx(-60, -26.6, -9, 4, 14.9), *[cyl(p-n*2.8, p+n*4, 6.6, edge=.3) for p in sc], k=.35)
    K.cast('tank.cap_ring', ring, c0-60, c0+60, 'alloy', 'tank', h=.5, tris=9000)
    K.cast('tank.filler_neck', cut(cyl(cp(0, -13.5, 0), cp(0, -5.1, 0), 50.5, edge=.6), cyl(cp(0, -20, 0), cp(0, 4, 0), 37.6)), c0-56, c0+56, 'black', 'tank', h=1.2, tris=1500)          # carries the cap ring on the tank shell, hidden below it
    lid = cut(cyl(cp(0, -8, 0), cp(0, -.5, 0), 36.4, edge=1.0), bx(-40, 20.6, -2.6, 4, 14.5), bx(-26.8, -11.2, -7, 4, 13.4), k=.35)
    K.cast('tank.cap_lid', lid, c0-45, c0+45, 'plastic', 'tank', h=.5, tris=8000)
    flap = inter(bx(-14.5, 20.1, -2.2, -.6, 13.9, .3), cyl(cp(24, -5, 0), cp(24, 5, 0), 38.6), k=.3); tongue = inter(bx(-52, -27, -5, 1.4, 14.5, .9), cyl(cp(0, -9, 0), cp(0, 9, 0), 50.2), k=.8)
    K.cast('tank.cap_flap', union(flap, tongue), c0-58, c0+40, 'plastic', 'tank', h=.4, tris=3500)
    for i, p in enumerate(sc): K.bolt(f'tank.cap_screw{i}', p-n*2.8, n, 5, 'button', 'steel', 'tank')
    K.mount('tank_filler_centre', 'tankRing', c0, axis=n, forward=(1, 0, 0), part='tank.cap_ring', size='5x M5 on radius 46.4 at 0, +-65, +-130 deg, ring diameter 109',
            note='measured in three detail photos solved with the turntable cameras (+-2 mm); recess 8 mm below the rim of the cover')
    p = np.array([-40.0, float(zU(-40, 0)), 0.0]); K.mount('tank_top_centre', 'tankBag', p, axis=nU(-40, 0), part='tank.body',
            note='centre of the painted tank top between cover and MT logo, magnetic/strap tank bag')

    # ---- wing with MT-09 print and intake duct, winglet fin (22.12.2026: corners triangulated in 2, 5, 32, 33, 35, mostly < 1.5 px;
    # the shape was read in the Icon Blue frames, where these parts are matt blue-grey) -----------------------------------------
    rd = _unit((.689, .725, 0)); rn = np.array([.725, -.689, 0]); s0 = np.array([279.6, 806.1])@rn[:2]           # rear edge of the wing: direction, normal
    def zwing(x, y): t = np.maximum(x*rn[0]+y*rn[1]-s0-10, 0); return 225.3-.0135*t*t-.0035*np.maximum(812-y, 0)**2
    side = poly2d([(275.5, 811.4), (281, 806.2), (300, 806), (386, 826), (470, 850), (470, 874.5), (431, 883.5), (392, 892.5), (366, 897.4), (358, 899.6)]); topn = _unit((.225, .974, 0))
    A = np.array([DUCT[k] for k in ('OT', 'OB', 'IB', 'IT')], float); fc = A.mean(0); fn = np.linalg.svd(A-fc)[2][2]; fn = fn if fn[0] > 0 else -fn
    front = half(fc, fn); top = lambda x, y, z: topn[0]*(x-431)+topn[1]*(y-883.5)
    def shell_out(x, y, z):
        q = np.maximum(side(x, y), 168.5-z); r = 7.0; a_, b_ = top(x, y, z), (z-zwing(x, y))*.86
        e = np.minimum(np.maximum(a_, b_)+r, 0)+np.sqrt(np.maximum(a_+r, 0)**2+np.maximum(b_+r, 0)**2)-r
        return np.maximum(q, e)
    cav = lambda x, y, z: np.maximum.reduce(np.broadcast_arrays(171.5-z, (z-zwing(x, y))*.86+3.4, top(x, y, z)+6.5, 40-(x*rn[0]+y*rn[1]-s0+24), side(x, y)+2.5))
    wing = cut(inter(shell_out, front, k=1.1), cav, k=1.0)
    fin = cut(hull(FIN, k=1.1), cyl(np.array(FIN_SCREW)+FIN_N*2, np.array(FIN_SCREW)-FIN_N*1.2, 6.2), k=.5)
    K.cast('tank.wing', wing, (270, 795, 160), (445, 905, 236), 'fairing', 'tank', h=.7, tris=26000); K.mirror('tank.wing', 'tank.wing.L')
    K.cast('tank.fin', fin, (120, 755, 175), (400, 842, 245), 'fairing', 'tank', h=.7, tris=9000); K.mirror('tank.fin', 'tank.fin.L')
    for d, t in ((1, 'right'), (-1, 'left')):
        m = np.array([1, 1, d]); p = np.array(FIN_SCREW)*m
        K.bolt(f'tank.fin_screw.{t}', p-FIN_N*m*1.2, FIN_N*m, 5, 'button', 'dark_steel', 'tank')
        K.mount(f'wing_{t}_front_screw', 'sideWing', p, axis=FIN_N*m, part='tank.fin' if d > 0 else 'tank.fin.L', size='M5',
                note='screw in the front face of the fin, triangulated in eight frames (0.9 px)' if d > 0 else 'mirror of the right side')

    onto = ['tank.body'] if K.get('tank.body') else []
    if onto:
        for d in (1, -1):
            sfx = '' if d > 0 else '.L'; ez = float(W(EMBLEM[0], EMBLEM[1])); nE = nW(*EMBLEM)
            v2, f2 = _stripe2d(K, d)
            K.project(f'tank.stripe{sfx}', v2, f2, ((0, 0, 300*d), (d, 0, 0), (0, 1, 0)), onto, 'stripe', 'tank', lift=0.08, height=0.05)
            emblem(K, f'tank.emblem{sfx}', np.array([EMBLEM[0], EMBLEM[1], ez*d]), nE*np.array([1, 1, d]))
            # MT-09 print along the rear edge of the wing: cap height 6.3 mm, strongly sheared, overlaid on the Icon Blue frames 5, 2, 35, 8 (< 1 px)
            if K.get('tank.wing'):
                pv, pf = K.fill2d(lettering('MT-09', 6.3, gap=.36, shear=.84, wide=2.4)); m3 = np.array([1, 1, d])
                tu = np.array([.6717, .7408, 0]); tv = np.array([-.7408, .6717, 0]); pl = (np.array([333.7, 847.5, 262.])*m3, tu*d, tv)      # left side reads from the front down
                K.project(f'tank.wing_print{sfx}', pv, pf, pl, [f'tank.wing{sfx}'], 'model_print', 'tank', lift=0.06, height=0.04)
        # MT logo on the top rear (11, 14): flat print, projected straight down
        v2, f2 = K.fill2d(MT_POLYS)
        K.project('tank.mt_logo', v2, f2, ((MT_LOGO[0], 1100, 0), (0, 0, 1), (1, 0, 0)), onto, 'stripe', 'tank', lift=0.08, height=0.05)

    fender(K)


def _stripe2d(K, d):
    p = np.asarray(round_poly(STRIPE, [0, 0, 7, 0, 0, 13], 6), float)*(d, 1)          # plane u axis = d*x; both corners of the bend rounded (frame 5)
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
    """Yamaha tuning-fork emblem: half-round chrome ring and three crossed tuning forks (tines down, upper left, upper right) on black ground.
    Outer diameter 49 mm (35 px in frame 5), line widths read in frames 5, 2, 35"""
    R = 24.5; u, v, w = frame(n, (0, 1, 0)); c = np.asarray(c, float); pl = (c, u, v); forks = []; t = 2.8
    for k in range(3):
        a = np.deg2rad(-90+120*k); e = np.array([np.cos(a), np.sin(a)]); q = np.array([-e[1], e[0]])
        tines = [[tuple(.24*R*e+s*t*q), tuple(.9*R*e+s*t*q)] for s in (-1, 1)]                       # ends run into the ring
        bow = [tuple(.24*R*e+t*q*np.cos(i)-t*e*np.sin(i)) for i in np.linspace(0, np.pi, 11)]
        stem = [tuple(-.9*R*e), tuple(.12*R*e)]
        for path in tines+[bow, stem]: forks.append(rib(path, 1.2, 3.7, 2.3, edge=1.05, plane=pl))
    K.cast(name+'_body', union(*forks, k=.5), c-R-6, c+R+6, 'chrome', 'tank', h=.25, tris=24000)
    K.lathe(name+'_ring', [(R-4.3, 1.2), (R-4.2, 2.4), (R-3.6, 3.5), (R-2.8, 4), (R-2, 3.8), (R-1.3, 2.9), (R-1, 1.2)], c, n, 'chrome', 'tank', sides=96, closed=True, angle=50)
    K.lathe(name+'_ground', [(0, 2), (R-1.2, 2), (R-.3, 1.5), (R, .4), (R, -2.5), (0, -2.5)], c, n, 'black', 'tank', sides=96)


# ---- front fender ---------------------------------------------------------------------------------------------
def fender_shapes():
    """-> (shell, boss): one shell 3 mm (crown r = R(phi, |z|), side |z| = W(x, y), crisp crease where they meet) and the right mounting bosses"""
    ax, ay = AXLE; pol = lambda x, y: (np.hypot(x-ax, y-ay), np.degrees(np.arctan2(y-ay, x-ax))); G = 5.6                      # mm of arc per degree at the crown
    dens = lambda c, n=5: spline(c, n); P = []
    for ph, r in FENDER_RC: P += [(ph*G, r, 0.), (ph*G, r-.4, 14.)]
    for x, y, z in dens(FENDER_FE): r, ph = pol(x, y); P.append((ph*G, r+2.8*np.clip((72-z)/20, 0, 1), z))          # measured is the lower edge of the 3 mm lip; the skin runs straight on above it (frame 32: narrow highlight)
    for x, y, z in dens(FENDER_K1): r, ph = pol(x, y); P.append((ph*G, r, z))
    SEC = list(range(len(P), len(P)+len(FENDER_SEC)))
    for z, y in FENDER_SEC: r, ph = pol(690., y); P.append((ph*G, r, z))
    for ph in range(120, 159, 6): r0 = float(np.interp(ph, *np.array(FENDER_RC).T)); P += [(ph*G, r0-d, z) for z, d in ((30, 1.5), (48, 6), (62, 13), (74, 22), (90, 34))]
    wt = np.where(np.isin(np.arange(len(P)), SEC), .25, 1.); R = HField(np.array(P, float), (0, 2, 1), (60*G, 165*G, -135, 135), step=30, lam=.25, sym=True, w=wt)
    B = HField(np.r_[dens(FENDER_K1), dens(FENDER_BF), dens(FENDER_E)], (0, 1, 2), (600, 800, 340, 640), step=26, lam=.1)
    def crown(x, y, z): r, ph = pol(x, y); return (r-R(ph*G, np.abs(z)))*.78
    def side(x, y, z):                       # blade in front of the fork tube (axis |z| 105.2), 78 mm between the tubes
        d = (x-(FORK_X600+(np.maximum(y, 380)-600)*FORK_DXDY))*0.9087; b = np.clip((d-31)/7, 0, 1); b = b*b*(3-2*b); w = 78+(B(np.clip(x, 640, 770), np.clip(y, 380, 600))-78)*b
        return (np.abs(z)-w)*np.where((d > 30) & (d < 39), .2, .9)
    skin = shell(inter(crown, side, k=1.6), 3.0)
    F = np.array(spline([(x, 0., z) for x, _, z in FENDER_FE], 6))[:, [0, 2]]; plan = poly2d(np.r_[[(380, -140)], [(738.4, -140)], F[:0:-1]*(1, -1), F, [(738.4, 140), (380, 140)]])
    blade = poly2d(np.r_[[(738.4, 640)], FENDER_BF[:, :2], [(712, 382.5), (699, 387)], FENDER_E[::-1, :2], [(641, 540), (620, 552), (560, 560), (560, 640)]])
    def trim(x, y, z):                       # crown: plan outline and the rear end; below the crease: side outline of the blade
        r, ph = pol(x, y); edge = np.interp(ph, *np.array(FENDER_REAR).T); a = np.abs(z); rearend = np.maximum((edge-r)*.8, (ph-158.2)*np.pi/180*r); up = np.maximum(plan(x, z), np.where(ph > 108, rearend, -99.)); lo = np.maximum(blade(x, y), np.where(a < 86, 9., -99.))
        return np.where((y > 549) | (x < 640), up, np.where(a > 84, lo, np.maximum(549-y, 1.)))
    tube = lambda x, y, z: cyl((FORK_X600+400*FORK_DXDY, 1000, 105.2), (FORK_X600-240*FORK_DXDY, 360, 105.2), 31.5)(x, y, np.abs(z))      # clearance to the outer fork tube
    holes = [cyl((bx, by, 100.), (bx, by, 140.), 7.5) for bx, by in FENDER_BOLTS]; hole = lambda x, y, z: np.minimum(holes[0](x, y, np.abs(z)), holes[1](x, y, np.abs(z)))
    ear = offset(prism(round_poly([(690, 372), (712, 366), (724, 404), (722, 432), (704, 488), (682, 488), (670, 450), (676, 404)], 9), 70, 107.6), 2.4); earcl = lambda x, y, z: ear(x, y, np.abs(z))          # room for the ear of the fork foot behind the blade (suspension.foot, z <= 109.6)
    boss = []
    for bx, by in FENDER_BOLTS: zb = float(B(bx, by)); boss += [cut(cyl((bx, by, zb-5.), (bx, by, zb+1.8), 11.2, edge=1.2), cyl((bx, by, zb-1.4), (bx, by, zb+9), 8.2, edge=.4), cyl((bx, by, zb-9), (bx, by, zb+9), 3.3), k=.4)]
    return cut(inter(skin, trim, k=.8), tube, hole, earcl, k=.8), union(*boss), B

def fender(K):
    """gloss shell close over the tyre (crown 18-29 mm above the tread) with a short beak and two side blades that are bolted to the
    fork-foot ears (2 x M6 per side in rubber bushes)"""
    ax, ay = AXLE; shell_f, boss_f, B = fender_shapes()
    K.cast('fender.shell', shell_f, (406, 378, -132), (846, 634, 132), 'fairing', 'stock_frontFender', h=1.0, tris=70000)
    K.cast('fender.stay', boss_f, (670, 405, 95), (728, 494, 136), 'satin', 'stock_frontFender', h=0.5, tris=9000, mirror=True)
    for d in (1, -1):
        sfx = '' if d > 0 else '.L'
        for j, (bx, by) in enumerate(FENDER_BOLTS):
            zb = float(B(bx, by)); K.bolt(f'fender.bolt{j}{sfx}', (bx, by, (zb-1.4)*d), (0, 0, d), 6, 'flange', 'dark_steel', 'stock_frontFender')
            K.mount(f'front_fender_bolt{j}_{"right" if d > 0 else "left"}', 'frontFender', (bx, by, 109.6*d), axis=(0, 0, d), part=f'fender.stay{sfx}', size='M6', note='face of the fork-foot ear behind the blade (z +-109.6, estimated), screw axis picked in Bild 5/23, head in 5/2/35')
    onto = ['fender.shell'] if K.get('fender.shell') else []
    if onto and K.want('fender.yamaha'):
        # YAMAHA on the front of the crown (32: u 970-1032, v 599-606 -> 84 mm wide; centre/height matched in 32: phi 77.5, 19)
        a = np.deg2rad(76.5); Rc = float(np.interp(76.5, *np.asarray(FENDER_RC).T)); nrm = np.array([np.cos(a), np.sin(a), 0])
        p = np.array([ax, ay, 0])+Rc*nrm; v2, f2 = K.glyphs('YAMAHA', 19.0, spacing=1.08, weight=.028)          # bold letters as in frames 32, 35
        v2 = v2*np.array([79.0/np.ptp(v2[:, 0]), 1.0])
        K.project('fender.yamaha', v2, f2, (p+nrm*40, (0, 0, -1), (-np.sin(a), np.cos(a), 0)), onto, 'lettering', 'stock_frontFender', lift=0.08, height=0.05)
