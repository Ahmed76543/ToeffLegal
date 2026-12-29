"""Chassis of the MT-09 2024: Deltabox main frame (cast aluminium), subframe, side covers, rider and passenger
footrests, brake pedal (master cylinder in brakes.py), shift lever with quickshifter rod, side stand, visible harness. Bike frame mm (x fwd, y up, z right).

Measured on the calibrated 360 series with refcal (rectified side views of frame 5 / 23 at the part's z plane,
stereo cloud z maps and sections). Sources per constant: R = frame 5 rectified, L = frame 23 rectified, zR/zL = cloud.
"""
from functools import lru_cache
import numpy as np
from sdf import *
from sdf import _edge, _v, _unit

G = 'chassis'
# ---------------------------------------------------------------------------------------------------------------
# measured landmarks (mm)
PIVOT = (-188.5, 396.5)                 # swingarm pivot, R_low and L_low agree to 0.5 mm
ENG_REAR_UP = (-166.8, 515.2)           # engine upper rear mount cap bolt (5, 8: 0.2 px)
BEAM_BOLT = (-10.8, 642.4)              # round cap bolt on the beam (5, 8: 0.1 px)
SUB_BOLT = (-114, 663)                  # subframe upper rail to main frame, R_beam (z 110 zR)
STRUT_BOLT = (-263, 524)                # subframe lower strut to swingarm plate, R_rear
ARM_BOLT = {1: (266.8, 512.8, 220), -1: (268, 526.4, -186)}     # front down-arm to cylinder head: R a2 / L b2, z sections x=260
HEAD_A, HEAD_B = (506.2, 690, 0), (418.9, 880, 0)           # steering head axis (rake 24.7 deg, trail 108 -> ground x 823)
HEAD_D = _unit(np.subtract(HEAD_B, HEAD_A))
HEAD_BOT = np.array(HEAD_B, float)-137*HEAD_D               # tube bottom (476, 755.5): 3 mm above the lower clamp (suspension H_LOW 484.5)
CROSS = (-82, 652)                                          # upper rear cross member carrying the shock mount (estimated, hidden)
RAIL = [(-114, 664), (-381, 735.5), (-640, 801)]            # subframe upper rail centre line (R_rear, 36 mm high)
# forged lower strut (22.12.2026): seat, crease and edges in frames 3, 5, 7, 8 (rms 1-5 px), outer face above y 580 from the stereo cloud
STRUT = [(-262.7, 524.2), (-292.5, 575), (-317, 607), (-352, 632), (-432, 684), (-492, 746)]      # centre line in the side view, 29 mm wide
STRUT_OUT = ([-505, -440, -330, -262], [99, 104, 121, 152])                                    # outer face z over x above the crease
PEG = (-300, 340)                       # rider peg pivot (R_low -297.5/338.8, L_low -293/337)
PEG_BOLTS = [(-234, 386), (-215, 318)]  # rider peg bracket to frame plate (R_low, L_low -235/386, -213/318)
HEEL_BOLTS = [(-267.5, 410), (-296, 388)]
LOW_BOLTS = [(-230, 260), (-125, 260)]  # lower bracket plate (R_low)
PEDAL_PIVOT, PEDAL_TIP = (-292, 318), (-163, 285)           # R_low
PPEG = (-464, 529)                      # passenger peg pivot (R_rear), folded peg points to (-520, 610)
STAND_PIVOT, STAND_FOOT = (-107, 233), (-335, 252)          # side stand folded (L_low), bracket bolt (-50, 222)
SHIFT_PIVOT = (-75, 278)                # L_low

# ---------------------------------------------------------------------------------------------------------------
def table(x, y, xs, ys, Z):
    """bilinear look-up, Z[row j at ys[j]][col i at xs[i]]; broadcast-safe"""
    t = np.interp(y, ys, np.arange(len(ys), dtype=float)); out = 0
    for j, row in enumerate(Z): out = out + np.maximum(1-np.abs(t-j), 0)*np.interp(x, xs, row)
    return out
def smooth01(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
def softplus(t, k): return k*np.logaddexp(0, t/k)

# ---- main frame, measured 22.12.2026 in the turntable frames: edges traced in 5/8/2 (right) and 23/26 (left, same outline within
# 1-2 px), front lower edge in 1/2/36, window in the front face in 1/2/35/36, faces from the stereo cloud (medians of 30 x 20 mm cells)
F_TOP = [(420, 886), (330, 846), (260, 824), (200, 806), (150, 787), (120, 770.5), (47, 737), (-26, 698.7), (-60, 677)]     # x > 120: under the tank (estimated)
F_REAR = [(-102, 643.6), (-150, 617), (-187.4, 587), (-228.6, 546), (-249, 508), (-251.6, 490), (-247, 456), (-228.4, 425), (-216.4, 391),
          (-206, 360), (-206, 304), (-190, 292), (-168, 291), (-153, 300), (-142, 322), (-141, 357), (-151.5, 367), (-160, 394), (-170.3, 428.6),
          (-180, 463), (-176, 481), (-152, 505), (-148.8, 528)]                                                    # seat side, pivot plate, clutch side
F_LOW = [(-135, 543.5), (-122, 555), (-97, 572.6), (-77, 581), (-36, 601), (-3.4, 613), (17, 623), (53, 641), (93.5, 656), (136, 674), (175, 688.6),
         (203, 697.5), (214, 695.5), (222, 685.5)]                                                                 # lower edge of the beam up to the arch
F_LEG = {1: [(229, 671), (235, 625), (239, 565), (243, 530)], -1: [(229, 671), (235, 625), (239, 575), (243, 545)]}
F_FRONT = [(305, 552), (316.4, 598.5), (328.4, 647), (340, 680), (362, 706), (395, 723), (430, 728.5), (470, 742), (512, 744), (470, 850)]
F_CREASE = [(-60, 683), (-55, 670), (-45, 662), (-22, 661), (1, 664), (23, 671), (45, 679), (67, 687), (88, 695), (110, 703), (131, 712), (149, 727),
            (163, 745), (173, 766), (178, 790), (180, 830), (-60, 830)]                                            # upper facet of the beam
F_PLATE = [(-229.2, 528), (-188.6, 516.4), (-187, 502), (-177, 494.6), (-190, 475.7), (-195, 445), (-216, 433.5), (-238, 475.7), (-236.5, 507.7)]   # recess above the pivot
F_PAD = [(268, 706.5), (280, 709), (323.5, 686), (326, 676), (316.3, 647), (281, 541.5), (271.5, 536.6), (266, 545)]  # raised pad on the front leg
F_SIDE = [(-240, 640, 60), (-190, 640, 80), (-205, 578, 148), (-206, 535, 172), (-230, 541, 171), (-182, 529, 171), (-165, 548, 163), (-160, 575, 146), (-165, 600, 125),
  (-125, 550, 149), (-125, 570, 141), (-125, 590, 131), (-125, 610, 113), (-95, 590, 131), (-95, 610, 128), (-95, 630, 118), (-65, 600, 130), (-65, 630, 132), (-65, 650, 126),
  (-35, 612, 134), (-35, 630, 135), (-35, 650, 134), (-5, 630, 140), (-5, 650, 140), (-5, 668, 142), (25, 635, 148), (25, 650, 153), (25, 672, 152), (55, 650, 157), (55, 670, 160),
  (55, 685, 162), (85, 660, 166), (85, 675, 168), (85, 695, 171), (115, 675, 177), (115, 690, 178), (115, 705, 182), (145, 690, 185), (145, 710, 190), (145, 725, 191), (175, 700, 199),
  (175, 730, 197), (175, 755, 194), (205, 705, 206), (205, 730, 204), (205, 750, 199), (235, 690, 209), (235, 710, 210), (235, 730, 206), (235, 750, 197), (265, 690, 214), (265, 710, 210),
  (265, 730, 202), (265, 750, 191), (240, 650, 205), (240, 600, 206), (245, 560, 208), (262, 650, 218), (262, 600, 219), (262, 550, 219), (266, 515, 219), (295, 690, 216), (295, 712, 208),
  (295, 743, 195), (295, 771, 181), (325, 690, 212), (325, 710, 205), (325, 735, 192), (290, 600, 219), (290, 550, 219), (300, 650, 219), (322, 650, 213), (310, 600, 211), (355, 690, 205), (355, 710, 197),
  (355, 735, 184), (355, 771, 163), (395, 722, 187), (395, 742, 174), (430, 728, 172), (430, 748, 158), (470, 742, 150), (120, 800, 170), (200, 800, 165), (300, 800, 164), (380, 800, 140),
  (200, 850, 130), (300, 850, 130), (400, 850, 105), (440, 850, 90), (500, 742, 135)]                               # outer face (x, y, z) without facet, pad and recess
F_FACE = [(441, 728, 167), (431, 728, 145), (419, 728, 121), (416, 731, 104), (419, 736, 92), (428, 741, 84), (358.7, 812.8, 104.8), (369.6, 836, 55.9), (401.8, 799, 65.2),
  (403.6, 778, 74.9), (383.7, 780.8, 111.8), (480, 730, 34), (455, 780, 34), (428, 836, 34), (405, 880, 34), (490, 735, 0), (466, 780, 0), (440, 836, 0), (416, 880, 0), (452, 728, 200), (400, 780, 170), (345, 850, 110), (372, 812, 150), (330, 880, 100)]
F_WINDOW = [(358.7, 812.8, 104.8), (369.6, 836, 55.9), (401.8, 799, 65.2), (403.6, 778, 74.9), (383.7, 780.8, 111.8)]
XT = [-260, -150, -110, 0, 200, 228, 300, 340, 380, 430]
YT = [280, 560, 620, 690, 710, 900]
TT = [[26, 26, 40, 45, 45, 28, 28, 40, 180, 195],                                  # wall thickness (estimated)
      [26, 30, 45, 45, 45, 28, 28, 40, 180, 195],
      [30, 40, 45, 45, 45, 30, 30, 45, 180, 195],
      [40, 45, 45, 45, 45, 30, 30, 50, 180, 195],
      [40, 45, 45, 45, 45, 45, 45, 60, 180, 195],
      [40, 45, 45, 45, 45, 45, 45, 60, 180, 200]]
@lru_cache(None)
def frame_fields():
    from bodywork import HField
    side = HField(np.array(F_SIDE, float), (0, 1, 2), (-270, 520, 480, 900), step=26, lam=.12)
    face = HField(np.array(F_FACE, float), (1, 2, 0), (690, 900, -20, 230), step=26, lam=.1)
    return side, face
def left_offset(x, y): return 32.5*smooth01((np.asarray(x)-165)/100)*smooth01((750-np.asarray(y))/110)     # left leg sits further in: pad corner z 222.9 / -191.4, bolt 221.1 / -186 (triangulated, < 0.5 px)
def frame_outline(s):
    """side view of one frame half: +1 right, -1 left"""
    bx, by = ARM_BOLT[s][:2]; end = [(bx+21.3*np.cos(a), by+21.3*np.sin(a)) for a in np.deg2rad(np.arange(185, 352, 15))]
    return round_poly(F_TOP+F_REAR+F_LOW+F_LEG[s]+end+F_FRONT, 4)
def frame_half(s):
    """one cast side of the Deltabox. s=1 right, -1 left"""
    side, face = frame_fields(); d2 = poly2d(frame_outline(s)); facet = poly2d(F_CREASE); pad = poly2d(round_poly(F_PAD, 5)); rec = poly2d(round_poly(F_PLATE, 5))
    oval = poly2d([(-64.7+5.5*np.sign(np.cos(a))+17.3*np.cos(a), 622.8+17.3*np.sin(a)) for a in np.linspace(.01, 2*np.pi+.01, 40, endpoint=False)]); race = poly2d(round_poly([(-216, 424), (-176, 434), (-158, 361), (-198, 351)], 19))
    dz = (lambda x, y: 0) if s > 0 else left_offset; bx, by, bz = ARM_BOLT[s]
    def zout(x, y):
        plate = 176-.016*(y-280)                                                   # flat pivot plate, creased against the neck (frames 5, 8)
        z = np.where((y < 500) & (x < -60), 400, side(x, np.maximum(y, 484))); z = np.where(x < -100, np.minimum(z, plate), z)
        z = z-.34*np.maximum(-facet(x, y), 0)                                      # upper facet leans inwards from its crease
        top = np.where(y < 720, 222.0, 0.0)
        p = pad(x, y); z = np.where(p < 5, np.maximum(z, top-1.1*smooth01((p+4)/9)*9), z)      # raised pad with a 45-60 degree flank
        for f, d, w in ((rec, 7, 4), (oval, 2, 2.5), (race, 5, 3)): z = z-d*smooth01(-f(x, y)/w)
        return z-dz(x, y)
    box = (-272, 532, 268, 904); Z = grid2(zout, box, .6); D = grid2(d2, box, .6)
    def slope(x, y): e = .6; return np.sqrt(1+np.minimum(((Z(x+e, y)-Z(x-e, y))/(2*e))**2+((Z(x, y+e)-Z(x, y-e))/(2*e))**2, 3))
    G = grid2(slope, box, 1.5); W = grid2(lambda x, y: table(x, y, XT, YT, TT)+(24*smooth01((366-np.asarray(y))/16) if s > 0 else 0), box, 3); xface = grid2(face, (690, 900, -20, 230), 1.5)
    def f(x, y, z):
        zz = s*z; zo = Z(x, y); g = G(x, y); d = D(x, y); h = (zz-zo)/g
        ch = np.where((y > 560) & (x > -160) & (x < 225), (d*.55+h*.83+7.5*smooth01((x+160)/60)), -99)         # bevel along the lower edge of the beam and the arch
        r = 4+12*smooth01((x-215)/20)*smooth01((700-y)/25)                          # the leg is rounded, the beam has crisp edges
        a = np.minimum(np.maximum(d, h)+r, 0)+np.sqrt(np.maximum(d+r, 0)**2+np.maximum(h+r, 0)**2)-r
        return np.maximum(np.maximum(a, ch), np.maximum((zo-W(x, y)-zz)/g, 19-zz))
    xf = lambda x, y, z: (x-xface(y, s*z))*.72
    body = inter(f, lambda x, y, z: np.where((x > 330) & (y > 690), xf(x, y, z), np.minimum(xf(x, y, z), -30)), k=14)
    boss = [cyl((ENG_REAR_UP[0], ENG_REAR_UP[1], 150*s), (ENG_REAR_UP[0], ENG_REAR_UP[1], (172+3)*s), 17.5, edge=2),
            cyl((BEAM_BOLT[0], BEAM_BOLT[1], 110*s), (BEAM_BOLT[0], BEAM_BOLT[1], (138+3)*s), 15, edge=2),
            cyl((bx, by, bz-30*s), (bx, by, bz+1*s), 21.3, edge=2.5),
            cyl((STRUT_BOLT[0], STRUT_BOLT[1], 150*s), (STRUT_BOLT[0], STRUT_BOLT[1], 170*s), 15, edge=2),
            cyl((*PEG_BOLTS[1], 148*s), (*PEG_BOLTS[1], 174.8*s), 13.5, edge=2),              # lower screw of the footrest bracket
            cut(prism(round_poly([(-127, 634), (-127, 679), (-111, 682.5), (-52, 682.5), (-62, 664), (-96, 640)], 4), min(66*s, 85.4*s), max(66*s, 85.4*s), edge=1.2),
                prism(round_poly([(-101, 671), (-70, 669.5), (-101, 650)], 2), min(82.6*s, 95*s), max(82.6*s, 95*s), edge=0), k=.8)]     # lug behind the rail end with a shallow triangular recess (frame 5)
    body = union(body, *boss, k=4)
    # window in the front face (frames 1, 2, 35, 36)
    wq = np.array(F_WINDOW)*(1, 1, s); c = wq.mean(0); n = np.linalg.svd(wq-c)[2][2]; n = n if n[0] > 0 else -n; u, v, _ = frame(n)
    win = prism(round_poly([((p-c)@u, (p-c)@v) for p in wq], 4), -34, 40, edge=0, plane=(c, u, v))
    # bolt bores (recessed seats, 1.2 mm around the heads); the steering head tube (frame_head) replaces the inside
    bores = [cyl((ENG_REAR_UP[0], ENG_REAR_UP[1], 160*s), (ENG_REAR_UP[0], ENG_REAR_UP[1], 190*s), 10.6),
             cyl((BEAM_BOLT[0], BEAM_BOLT[1], 128*s), (BEAM_BOLT[0], BEAM_BOLT[1], 160*s), 10.6),
             cyl((PIVOT[0], PIVOT[1], 140*s), (PIVOT[0], PIVOT[1], 200*s), 13),
             cyl(HEAD_BOT-40*HEAD_D, np.array(HEAD_B)+40*HEAD_D, 31), win,
             cyl((bx, by, bz-12*s), (bx, by, bz+10*s), 13.8)]          # arm bolt counterbore: head top 219-220.5 (cloud)
    if s < 0: bores.append(lambda x, y, z: vmax(np.abs(x+216)-18, np.abs(y-396)-39, np.abs(z+142.4)-8.5))          # clearance to the pivot boss of the swingarm (outer face z -147.5 .. -150)
    z0, zr = (141.5, 1.08) if s > 0 else (158., .6)          # lower end behind the footrest bracket: step back to the face of the bolt (-165, 308) (frames 5, 23)
    low = lambda x, y, z: vmax(-203.-x, y-356., z0+np.maximum(0., y-(325. if s > 0 else 330.))*zr-z*s)
    hidden = lambda x, y, z: vmax(784.5+.2*(x-190)-y, 84-np.abs(z), 172-x, x-316)          # top rail under the tank shell (hidden): 1.5 mm below its underside
    foot = [cyl((-187.2, 302.8, 131), (-187.2, 302.8, 150), 4.6)] if s > 0 else []          # blind bore beside the lower screw (frames 5, 8)
    return cut(body, *bores, *foot, hidden, low, k=1.2)

RAIL_Z = (86, 110)                      # rail inner/outer face at x > -450 (cloud 109-114 at x -160..-370)
RAIL_TAPER = (-450, -640, 24)           # rail moves inwards from x -450 to -640 by 24 mm (cloud: rail end at z 75-90, x -610..-670)
def rail_shift(x): return RAIL_TAPER[2]*smooth01((RAIL_TAPER[0]-x)/(RAIL_TAPER[0]-RAIL_TAPER[1]))
def strut_sdf():
    """right strut: flat forged bar, bolt lug, creased where it turns inwards"""
    c = spline(np.array(STRUT, float), 5); t = np.gradient(c, axis=0); n = np.stack([-t[:, 1], t[:, 0]], 1); n /= np.linalg.norm(n, axis=1)[:, None]
    out = poly2d(np.r_[c+n*14.6, (c-n*14.6)[::-1]]); bx, by = STRUT[0]
    face = lambda x, y: np.minimum(168.5, np.maximum(168.5-.8*((x+287)*.42+(y-563)*.908), np.interp(x, *STRUT_OUT)))
    body = inter(lambda x, y, z: np.minimum(out(x, y), np.hypot(x-bx, y-by)-15.6), lambda x, y, z: (z-face(x, y))*.8, lambda x, y, z: (face(x, y)-17-z)*.8, k=3.5)
    return cut(body, inter(half((-281, 535, 164), (-.577, .817, 0)), lambda x, y, z: 164.5-z), k=1.5)                 # lug 4 mm lower than the facet above it

def subframe_sdf():
    """subframe, both sides in one casting (tail.py can use this directly instead of its replica)"""
    def sub_side():
        r0 = rib(RAIL, *RAIL_Z, 36, edge=4); rail = lambda x, y, z: r0(x, y, z+rail_shift(x))
        st = strut_sdf()
        return union(rail, st, k=8)
    r = sub_side(); zc = RAIL_Z[1]-rail_shift(-600)-6
    sub = union(r, lambda x, y, z: r(x, y, -z), cyl((-300, 702, -98), (-300, 702, 98), 11), cyl((-600, 792, -zc), (-600, 792, zc), 11),
                cyl((-150, 676, -98), (-150, 676, 98), 10), box((-420, 632, 0), (8, 20, 218), edge=2), k=4)      # flat cross member in front of the under-tray (frames 11, 14)
    cb = [cyl((*SUB_BOLT, s*104), (*SUB_BOLT, s*125), 9) for s in (1, -1)]              # counterbore, head top 114 (cloud 114.9)
    return cut(sub, *cb, k=1)

# ---------------------------------------------------------------------------------------------------------------
def build(K):
    # ---- main frame -----------------------------------------------------------------------------------------
    K.cast('frame_R', frame_half(1), (-282, 278, 0), (522, 894, 232), 'frame', G, h=1.0, tris=90000)
    K.cast('frame_L', frame_half(-1), (-282, 278, -232), (522, 894, 0), 'frame', G, h=1.0, tris=90000)
    # rear end of the battery tray and the cables beside the spring: close the view between tray, rail end and frame (frames 5, 8; depth estimated)
    K.cast('battery_tray_end', union(box((-152, 637, 0), (58, 24, 118), edge=4), box((-187.5, 623, 0), (21, 22, 104), edge=3), k=3), (-206, 604, -64), (-116, 656, 64), 'black', G, h=1.2, tris=4000)
    for i, (p, r) in enumerate((([(-172, 634, 63), (-181, 622, 66), (-197, 604, 68), (-216, 578, 70), (-226, 556, 70)], 2.6), ([(-166, 634, 58), (-167.5, 618, 61), (-168.5, 602, 64), (-172, 584, 66)], 4.2), ([(-184, 634, 50), (-190, 614, 58), (-203, 590, 64), (-214, 562, 66)], 3.4))):
        K.hose(f'loom_rear.{i}', p, r, 'hose', G)
    # steering head tube between the clamps (lower clamp top h 484.5, top clamp bottom h 648.5 along the axis), bore for
    # the stem (r 15) and the bearings; the frame halves are bored r 31 around it (3 mm overlap)
    hb = np.array(HEAD_B, float)
    head = cut(cyl(HEAD_BOT, hb, 34, edge=3), cyl(HEAD_BOT-5*HEAD_D, hb+5*HEAD_D, 17.5), k=1)
    K.cast('frame_head', head, (370, 725, -40), (520, 905, 40), 'frame', G, h=.8, tris=12000)
    # upper rear cross member between the beams (CROSS, both inner faces z +-92), shock mount bracket (suspension) hangs
    # behind it; the earlier estimate at (-215, 578) sat in the shock spring (stereo cloud z=0: shock top surface there)
    K.cast('frame_cross', cyl((*CROSS, -77), (*CROSS, 77), 13, edge=2), (CROSS[0]-16, CROSS[1]-16, -80), (CROSS[0]+16, CROSS[1]+16, 80),
           'frame', G, h=.8, tris=4000)
    # engine brackets at the cylinder head (22.12.2026: bolts triangulated in 1, 2, 5, 8 / 20, 23, 26: 0.2-0.9 px; outlines frames 5, 23).
    # right: flat plate turned 10 deg outwards to the front; left: larger plate with a fold. Top edges hidden behind the beam (estimated)
    BB = {1: [(75.3, 638.1, 164.6), (114.6, 638.0, 169.9), (131.9, 659.5, 175.0)], -1: [(50.3, 624.9, -149.6), (110.9, 647.4, -149.6), (130.5, 606.2, -157.2)]}      # bolt seats
    nr = _unit((-.18, 0, 1)); ur = _unit((1, 0, .18)); brk = round_poly([(60.1, 641.2), (64.3, 634.3), (83.8, 627.3), (114.5, 621.7), (128.4, 632.9), (139.5, 653.8), (138.1, 667), (127, 673), (100, 668), (64, 653)], 5, 3)
    K.plate('engine_bracket_R', [((x-75.3)/ur[0], y) for x, y in brk], -8, 0, 'frame', G, plane=((75.3, 0, 164.6), ur, (0, 1, 0)), bevel=1.5)
    lp = poly2d(round_poly([(133, 601.5), (127, 635), (108, 664), (76, 660), (39, 645), (36.6, 611), (78.4, 599.4), (110.6, 591.6), (128.7, 594.3)], 5, 3))
    lz = lambda x, y: -149.6-7.6*np.clip((636-(126-x)*.32-y)/13, 0, 1)                       # fold: the lower strip stands 7.6 mm further out
    K.cast('engine_bracket_L', cut(lambda x, y, z: np.maximum(lp(x, y), np.maximum(lz(x, y)-z, z-lz(x, y)-7)*.86)), (28, 584, -166), (142, 672, -134), 'frame', G, h=.7, tris=6000)
    for s, t in ((1, 'R'), (-1, 'L')):
        for i, p in enumerate((BB[s][0], BB[s][1]) if s > 0 else (BB[s][1], BB[s][2])):
            K.rod(f'engine_bracket_spacer_{t}{i}', (p[0], p[1], s*(140 if s > 0 else 132)), (p[0], p[1], p[2]-s*7), 9, 'frame', G, sides=24)
    # ---- bolts on the main frame ---------------------------------------------------------------------------
    for s, t in ((1, 'R'), (-1, 'L')):
        bx, by, bz = ARM_BOLT[s]
        # head tops checked against the stereo cloud (measure.py near): cap 170/-171.5, beam 136, rail 114, pivot -172.6
        K.bolt(f'bolt_arm_{t}', (bx, by, bz-12*s), (0, 0, s), 12, 'socket', 'zinc')       # bright screw with hex socket in the counterbore
        K.bolt(f'bolt_engine_rear_{t}', (*ENG_REAR_UP, 160*s), (0, 0, s), 12, 'socket', 'dark_steel')
        K.bolt(f'bolt_beam_{t}', (*BEAM_BOLT, 124*s), (0, 0, s), 12, 'socket', 'dark_steel')
        K.bolt(f'bolt_subframe_{t}', (*SUB_BOLT, 104*s), (0, 0, s), 10, 'socket', 'steel')
        K.bolt(f'bolt_strut_{t}', (*STRUT[0], 164.5*s), (0, 0, s), 10, 'flange', 'steel')      # on the lug of the strut
        K.bolt(f'pivot_nut_{t}', (*PIVOT, (156 if s > 0 else 152)*s), (0, 0, s), 18 if s > 0 else 21, 'socket', 'zinc')          # bright ring with hex socket (frames 5, 23)
        for i, p in enumerate(BB[s]):
            K.bolt(f'bolt_bracket_{t}{i}', p, nr if s > 0 else (0, 0, -1), 8, 'flange', 'dark_steel')
            K.mount(f'engine_bracket_bolt_{t.lower()}{i}', 'frameSlider', p, nr if s > 0 else (0, 0, -1), part=f'engine_bracket_{t}',
                    size='M8 (estimated)', note='head plate bolt, outer face of the plate')
        K.mount(f'frame_arm_bolt_{t.lower()}', 'frameSlider', (bx, by, bz), (0, 0, s), part=f'frame_{t}', size='M12x1.25',
                note='front engine mount at the down-arm; also crashBar')
        K.mount(f'frame_rear_upper_bolt_{t.lower()}', 'crashBar', (*ENG_REAR_UP, 172*s), (0, 0, s), part=f'frame_{t}', size='M12x1.25',
                note='upper rear engine mount; thread size estimated')
        K.mount(f'pivot_{t.lower()}', 'frameSlider', (*PIVOT, 172*s), (0, 0, s), part=f'frame_{t}', note='swingarm pivot shaft end')

    # ---- subframe (both sides in one casting) ---------------------------------------------------------------
    sub = subframe_sdf()
    K.cast('subframe', sub, (-664, 498, -188), (-90, 824, 188), 'frame', G, h=1.0, tris=40000)
    for s, t in ((1, 'R'), (-1, 'L')):
        K.mount(f'subframe_rail_bolt_{t.lower()}', 'sideRack', (*SUB_BOLT, 110*s), (0, 0, s), part='subframe', size='M10x1.25',
                note='front of upper rail; rear rack points are under the tail cowl (not measurable)')
        K.mount(f'subframe_strut_bolt_{t.lower()}', 'sideBag', (*STRUT[0], 164.5*s), (0, 0, s), part='subframe', size='M10x1.25')

    # ---- side covers under the seat (black grained plastic), tilted: top z 98, bottom z 70 (zR rear) -------------
    # top edge ends 1.5 mm below the rail (it ran inside the rail at x < -230); the front part stays inboard of the rail
    cov = [(-138, 684), (-131, 650), (-168, 627), (-290, 627), (-304, 613.5), (-330, 622), (-370, 646), (-425, 682), (-425, 727), (-300, 694), (-230, 677), (-140, 676)]
    for s, t in ((1, 'R'), (-1, 'L')):
        o = (0, 640, 72*s); u = (1, 0, 0); v = (0, 1, .29*s); c = np.cos(np.arctan(.29))
        pts = [(x, (y-640)/c) for x, y in cov]
        K.plate(f'side_cover_{t}', [pts], -1.5, 1.5, 'trim', G, plane=(o, u, v), bevel=1)
        K.bolt(f'side_cover_screw_{t}', (-200, 651.6, 76.9*s), (0, -.29, s), 5, 'button', 'dark_steel')   # on the outer face
    # inner liners so the bike is not see-through (estimated: battery box under the seat, airbox walls under the tank)
    K.plate('liner_seat', [(-165, 678), (-420, 640), (-420, 693), (-165, 693)], -70, 70, 'plastic', G, bevel=2)     # above the shock, on the subframe tube
    for s, t in ((1, 'R'), (-1, 'L')):
        K.plate(f'liner_airbox_{t}', [(-95, 640), (40, 662), (180, 712), (240, 722), (300, 760), (296, 806), (-88, 698)], 84*s-2, 84*s+2, 'black', G, bevel=1)   # above the throttle bodies

    # ---- rider footrests ------------------------------------------------------------------------------------
    def peg_body(o, u, v, L=95, w=12, teeth=True):
        """riffled aluminium peg: profile in (u along peg, v up), extruded +-w across"""
        prof = [(0, -8), (L-8, -8), (L, -3), (L, 3)]
        top = []
        for k, a in enumerate(np.arange(L-8, 10, -6.0)):
            top += [(a, 9), (a-2, 9), (a-3, 6.5), (a-5, 6.5)] if teeth else [(a, 8)]
        prof += [(L-4, 8)]+top+[(8, 8), (0, 8)]
        n = np.cross(u, v); return union(prism(prof, -w, w, edge=1.2, plane=(o, u, v)), cyl(_v(o)-n*w, _v(o)+n*w, 9, edge=1), k=2)
    # hanger plate z 175..185 (R): inner face on the frame plate (cloud 174.5), clear of the swingarm (outer 168-172) and of the
    # swingarm covers; clevis with two ears for the folding peg (pin along x, z 186), bridge below the return spring
    Z0, Z1 = 175, 185
    def hanger(lugs):
        bracket = union(rib([(PEG[0], PEG[1]+2), PEG_BOLTS[0]], Z0, Z1, 27), rib([(PEG[0], PEG[1]-6), (-250, 319), PEG_BOLTS[1]], Z0, Z1, 27), rib([(-303, 361), (-241, 399)], Z0+2, Z1+2.5, 6), *lugs,          # two arms and the raised upper edge (frames 5, 23)
                        box((PEG[0], PEG[1]-17, 180), (44, 9, 10), edge=2), k=4)
        bracket = cut(bracket, box((PEG[0], PEG[1]+6, 186), (26, 36, 32)), *[cyl((*p, 179), (*p, 195), 7.2) for p in PEG_BOLTS],
                      cyl((*PEDAL_PIVOT, 168), (*PEDAL_PIVOT, 192), 6.9), k=1)
        ears = [cyl((PEG[0]+e-4.5, PEG[1], 186), (PEG[0]+e+4.5, PEG[1], 186), 12, edge=1.5) for e in (-17.5, 17.5)]
        bracket = cut(union(bracket, *ears, k=3), cyl((PEG[0]-30, PEG[1], 186), (PEG[0]+30, PEG[1], 186), 4.2), k=.5)
        return bracket
    K.cast('peg_bracket_R', hanger([]), (-330, 230, 168), (-100, 420, 202), 'anodised', 'stock_riderPegs', h=.8, tris=14000)
    left = hanger([rib([a, b_], Z0+1, Z1, 17) for a, b_ in (((-252, 374), HEEL_BOLTS[0]), ((-279, 356), HEEL_BOLTS[1]))])          # on the right the rear master cylinder takes the two screws
    K.cast('peg_bracket_L', lambda x, y, z: left(x, y, -z), (-330, 230, -202), (-100, 420, -168), 'anodised', 'stock_riderPegs', h=.8, tris=14000)
    heel = round_poly([(-338, 392), (-292, 447), (-250, 428), (-254, 402), (-298, 368), (-334, 372)], 6)
    slot = round_poly([(-322, 395), (-298, 425), (-292, 420), (-316, 391)], 3)
    hg = lambda x, y: 183.-np.maximum(0., -.30*(x+300)-.125*(y-425))          # folded plate, corners triangulated in frames 5 and 8 (rms 0.5-2.5 px); left side: suspension.guard.chain_front
    hp = prism(round_poly([(-383, 462.7), (-336, 473.7), (-256.3, 421.7), (-253.6, 410), (-290, 375.6), (-303, 375.6)], [3, 4, 9, 9, 9, 9], n=4), 140, 190, edge=0)
    K.cast('heel_guard_R', inter(hp, lambda x, y, z: np.maximum(z-hg(x, y), hg(x, y)-3.2-z)*.94, k=1.4), (-390, 370, 145), (-247, 480, 187), 'frame', 'stock_riderPegs', h=.6, tris=5000)
    K.cast('rider_peg_R', peg_body((PEG[0], PEG[1], 186), (0, 0, 1), (0, 1, 0)), (-320, 322, 170), (-280, 360, 290), 'machined',
           'stock_riderPegs', h=.5, tris=12000); K.mirror('rider_peg_R', 'rider_peg_L')
    for s, t in ((1, 'R'), (-1, 'L')):
        # return spring around the pivot pin (axis x) and bank-angle feeler under the tip
        ang = np.linspace(0, 7*2*np.pi, 160); hx = np.linspace(-11, 11, 160)
        K.pipe(f'peg_spring_{t}', np.c_[PEG[0]+hx, PEG[1]+10.5*np.cos(ang), (186+10.5*np.sin(ang))*s], 1.1, 'dark_steel', 'stock_riderPegs', smooth=1, sides=8)
        K.rod(f'peg_feeler_{t}', (PEG[0], PEG[1]-6, 262*s), (PEG[0]-4, PEG[1]-42, 266*s), 2.6, 'steel', 'stock_riderPegs')
        K.lathe(f'peg_feeler_ball_{t}', [(0, -5), (4, -3), (5, 0), (4, 3), (0, 5)], (PEG[0]-4, PEG[1]-44, 266*s), (0, 1, 0), 'steel', 'stock_riderPegs', sides=24)
        K.rod(f'peg_pin_{t}', (PEG[0]-23, PEG[1], 186*s), (PEG[0]+23, PEG[1], 186*s), 4, 'steel', 'stock_riderPegs')
        for i, p in enumerate(PEG_BOLTS): K.bolt(f'peg_bracket_bolt_{t}{i}', (*p, 179.5*s), (0, 0, s), 8, 'flange', 'zinc', 'stock_riderPegs')   # counterbored, top 187 (cloud 184.8)
        for i, p in enumerate(HEEL_BOLTS): K.bolt(f'heel_bolt_{t}{i}', (*p, (183.2 if s > 0 else 188.)*s), (0, 0, s), 6, 'button', 'zinc', 'stock_riderPegs')
        K.mount(f'rider_peg_pivot_{t.lower()}', 'riderPegs', (*PEG, 186*s), (1, 0, 0), (0, 0, s), part=f'rider_peg_{t}', note='peg folding axis')
        for i, p in enumerate(PEG_BOLTS):
            K.mount(f'rider_peg_bracket_bolt_{["upper", "lower"][i]}_{t.lower()}', 'riderPegs', (*p, Z0*s), (0, 0, s), part=f'peg_bracket_{t}', size='M8x1.25',
                    note='thread size estimated; mount face = frame plate')
    # lower bracket (22.12.2026, triangulated in frames 2, 5, 8 / 20, 23, 26: rms 0.2-1.7 px): right a ribbed black casting with a loop round the hanger
    # bolt of the silencer, left a curved arm; both hang on the lower end of the frame
    P1, P2, P6 = (-229.2, 252.3), (-125.1, 255.4), (-129.6, 294.3)
    lb = union(rib([P1, (-196.6, 217), (-155, 216.5), (-143, 232), P2], 105, 118, 9.5, edge=2), rib([(-218, 249), (-140, 249)], 105, 117, 7, edge=1.5), rib([(-216, 252), (-150, 278)], 105, 115.5, 6.5, edge=1.5),
               prism(round_poly([(-222, 246), (-136, 246), (-120, 300), (-152, 312), (-160, 284)], 6), 104, 108, edge=.8), rib([P2, P6], 104, 121, 27, edge=3), rib([P6, (-168, 309)], 106, 126, 25, edge=3),
               cyl((*P1, 100), (*P1, 120), 12.5, edge=2), cyl((*P2, 113), (*P2, 125), 19.5, edge=2), cyl((*P6, 104), (*P6, 127), 11.5, edge=2), k=2.5)
    K.cast('low_bracket_R', cut(lb, lambda x, y, z: vmax(np.abs(x+137.5)-11, np.abs(y-241)-17, z-110.7), lambda x, y, z: vmax(np.abs(x+157)-10, np.abs(y-248)-10, z-109.6), cyl((*P2, 90), (*P2, 121), 15), cyl((*P2, 90), (*P2, 130), 5.4), k=.6), (-250, 200, 96), (-98, 330, 132), 'casting', G, h=.6, tris=16000)
    K.bolt('lower_bolt_R0', (*P1, 120), (0, 0, 1), 8, 'button', 'zinc'); K.bolt('low_bracket_bolt_R', (*P6, 127), (0, 0, 1), 8, 'flange', 'dark_steel')
    PL = (-224.9, 250.1); la = union(rib([(-195, 301), (-212, 298), (-234, 286), (-240, 270), (-234, 257), PL], -104, -90, 17, edge=3), cyl((*PL, -88), (*PL, -106), 13, edge=2), rib([(-212, 298), (-207.7, 283.9)], -100, -86, 15, edge=2), k=4)
    K.cast('low_bracket_L', la, (-262, 226, -114), (-156, 322, -80), 'casting', G, h=.6, tris=9000)
    K.bolt('lower_bolt_L0', (*PL, -106), (0, 0, -1), 8, 'button', 'zinc'); K.bolt('low_bracket_bolt_L', (-207.7, 283.9, -100), (0, 0, -1), 6, 'flange', 'dark_steel')
    for s, t, z in ((1, 'R', 141.3), (-1, 'L', 157.8)): K.bolt(f'frame_low_bolt_{t}', (-165.3, 308, z*s), (0, 0, s), 8, 'flange', 'dark_steel')
    # brake pedal (right, bare cast aluminium): lever swinging outwards from the pivot behind the peg bracket to the toe pad (frames 2, 5, 8; rms 1-3 px). The master
    # cylinder, pushrod and reservoir are built by brakes.py (rear_master.*): the pivot shaft carries an inner arm to its pushrod
    st = [((-298, 317, 156), 15), ((-272, 312, 154.5), 17), ((-250, 303, 154), 20), ((-228, 293, 159), 18.5), ((-206, 286.5, 168), 14), ((-188, 285.5, 180), 12.5), ((-178, 288, 188), 15), ((-160, 287.5, 200), 13)]
    ped = [hull(np.array([(x+dx, y+dy*h/2, z+dz) for (x, y, z), h in (a, b) for dx, dz in ((-3, 3.6), (3, -3.6)) for dy in (-1, 1)]), 2.) for a, b in zip(st[:-1], st[1:])]
    pad = hull(np.array([(x, y, z) for x, y, z in ((-181, 282, 184), (-181, 297, 184), (-160, 294, 184), (-157, 282, 184), (-178, 282, 207), (-177, 296, 207), (-160, 293, 207), (-157, 282, 207))], float), 3.)
    pedal = cut(union(union(*ped, k=2), pad, cyl((*PEDAL_PIVOT, 149), (*PEDAL_PIVOT, 164), 11.5, edge=1.5), k=3), *[box((-168+a, 297, 196), (2.2, 4, 40)) for a in (-7.5, -2.5, 2.5, 7.5)], k=.5)
    K.cast('brake_pedal', pedal, (-318, 268, 138), (-146, 336, 216), 'machined', 'stock_riderPegs', h=.5, tris=12000)
    arm = union(cyl((*PEDAL_PIVOT, 144), (*PEDAL_PIVOT, 183), 6.5, edge=1), rib([PEDAL_PIVOT, (-316, 315)], 145, 155, 13, edge=2), k=2)
    K.cast('brake_pedal_arm', arm, (-326, 302, 141), (-282, 330, 186), 'alloy', 'stock_riderPegs', h=.5, tris=3000)
    # shift lever (left) with toe peg and quickshifter rod to the shift shaft arm (L_low, photos motor_links_01/02)
    sl = round_poly([(-86, 286), (-66, 292), (-52, 302), (-46, 296), (-62, 280), (-66, 268), (-128, 256), (-136, 266), (-84, 274)], 5)
    K.cast('shift_lever', union(prism(sl, -196, -188, edge=2), cyl((*SHIFT_PIVOT, -182), (*SHIFT_PIVOT, -200), 10, edge=1.5), k=3),
           (-140, 248, -202), (-40, 310, -178), 'anodised', 'stock_riderPegs', h=.5, tris=6000)
    K.lathe('shift_toe_peg', [(0, 0), (8, 0), (9, 2), (9, 34), (7, 38), (0, 38)], (-130, 261, -192), (0, 0, -1), 'grip', 'stock_riderPegs', sides=28)
    # quickshifter rod (22.12.2026: triangulated in 20, 23, 26: sensor (-48.7, 383, -179)-(-51.5, 463, -175), rod down to (-38, 278, -167))
    K.rod('qs_rod_low', (-39, 287, -178), (-48.5, 382, -178.5), 4.4, 'machined', 'stock_riderPegs')
    K.lathe('qs_rod_nut', [(0, 0), (6.6, 0), (6.6, 6), (0, 6)], (-48.3, 380, -178.5), (-.035, 1, 0), 'machined', 'stock_riderPegs', sides=6)
    K.lathe('qs_sensor', [(0, 0), (8.4, 0), (9.2, 2), (9.2, 12), (8.4, 13), (8.4, 18), (9.2, 19), (9.2, 27), (0, 27)], (-48.7, 386, -178.4), (-.035, 1, .03), 'satin', 'stock_riderPegs', sides=36)
    K.cast('qs_sensor_block', union(box((-50.6, 434, -177), (18, 44, 17), edge=2.5), box((-51.2, 456, -176), (12, 14, 12), edge=2), k=1), (-64, 408, -190), (-38, 468, -164), 'satin', 'stock_riderPegs', h=.5, tris=4000)
    K.rod('qs_rod_up', (-51.5, 460, -175), (-62, 503, -170), 4.2, 'steel', 'stock_riderPegs')
    K.lathe('qs_joint', [(0, -8), (8.5, -8), (9, -6), (9, 6), (8.5, 8), (0, 8)], (-62.5, 505, -166), (0, 0, 1), 'satin', 'stock_riderPegs', sides=32)
    K.hose('qs_cable', [(-58, 438, -176), (-72, 452, -172), (-74, 480, -160), (-60, 520, -150), (-46, 546, -138), (-40, 572, -120), (-44, 598, -100)], 2.4, 'hose', 'stock_riderPegs')
    K.bolt('shift_pivot_bolt', (*SHIFT_PIVOT, -200), (0, 0, -1), 8, 'flange', 'steel', 'stock_riderPegs')
    K.mount('shift_lever_pivot', 'riderPegs', (*SHIFT_PIVOT, -190), (0, 0, -1), part='shift_lever', note='lever pivot')

    # ---- passenger footrests ----------------------------------------------------------------------------------
    # hanger: flat A-shaped arm in an inclined plane from the strut out to the hinge, hinge / peg / arm triangulated in frames 5-8, 11, 22, 23 (rms 2-6 px)
    ho, hu, hv = np.array((-454., 549.5, 222.)), _unit((.6384, .3092, -.7049)), _unit((-.6587, .6932, -.2925))
    pb = prism(round_poly([(124, 71), (156, 64), (152, 47), (161, 15), (154, 0), (136, -8), (15, -9.5), (-5, -8), (-11, 0), (-3, 9), (41, 17), (90, 45)], 4, 3), -7, 7, edge=2.5, plane=(ho, hu, hv),
               holes=[round_poly([(131, 43), (137, 27), (112, 17), (82, 13), (100, 27)], 2.5, 3)])
    pb = union(pb, cyl((-452, 534, 206), (-452, 534, 234), 9.5, edge=1.5), k=4)
    K.cast('pass_bracket_R', pb, (-476, 520, 80), (-330, 666, 238), 'frame', 'stock_passengerPegs', h=.8, tris=12000); K.mirror('pass_bracket_R', 'pass_bracket_L')
    pa, pf = np.array((-452., 541., 221.)), np.array((-513.5, 602.1, 212.)); U = _unit(pf-pa); W = _unit(np.array((0, 0, 1.))-U*U[2]); V = np.cross(U, W); L = 88.; ce = (pa+pf)/2
    q = lambda x, y, z, a, o: (x-o[0])*a[0]+(y-o[1])*a[1]+(z-o[2])*a[2]
    peg = lambda x, y, z: vmax(np.abs(q(x, y, z, U, ce))-L/2-7, np.abs(q(x, y, z, V, ce))-7.5, np.abs(q(x, y, z, W, ce))-12+.05*np.maximum(q(x, y, z, U, pa), 0))
    peg = inter(peg, lambda x, y, z: np.hypot(np.maximum(q(x, y, z, U, pa)-L+1, 0), q(x, y, z, V, pa))-8.2, k=2.5)
    teeth = lambda x, y, z: vmax(5.2-q(x, y, z, V, ce), np.abs((q(x, y, z, U, pa)+2.6) % 5.2-2.6)-1.1, 6-q(x, y, z, U, pa), q(x, y, z, U, pa)-L-1)
    face = lambda x, y, z: vmax(np.abs(q(x, y, z, V, ce)+1.3)-3.4, np.abs(q(x, y, z, U, ce))-38, 9.6-.045*q(x, y, z, U, pa)-q(x, y, z, W, ce))
    K.cast('pass_peg_R', cut(peg, teeth, face, k=.7), (-532, 524, 192), (-436, 620, 240), 'silver', 'stock_passengerPegs', h=.5, tris=14000); K.mirror('pass_peg_R', 'pass_peg_L')
    for s, t in ((1, 'R'), (-1, 'L')):
        K.rod(f'pass_pin_{t}', (-452, 534, 204*s), (-452, 534, 247*s), 4, 'steel', 'stock_passengerPegs')
        K.bolt(f'pass_bracket_bolt_{t}0', (-452, 534, 241.2*s), (0, 0, s), 8, 'nut', 'zinc', 'stock_passengerPegs')
        K.mount(f'passenger_peg_pivot_{t.lower()}', 'passengerPegs', (-452, 534, 222*s), (1, 0, 0), (0, 0, s), part=f'pass_peg_{t}', note='hinge of the peg, peg shown folded up')
        K.mount(f'passenger_bracket_bolt_{t.lower()}', 'passengerPegs', (-404, 642, 98*s), (0, 0, s), part=f'pass_bracket_{t}', size='M8x1.25', note='upper end of the arm at the strut (welded on the original, no screw visible)')
    # luggage strap hook under each passenger peg: bar from the hinge, bent, parallel to the folded peg, thicker rounded end (tri 6, 7, 8, 20; rms 0.2-1 px)
    hk = spline(np.array([(-458, 530.5, 234), (-466, 531.5, 230), (-481, 536, 217.5), (-493.5, 545.5, 208), (-508, 569, 203.5), (-520, 588.5, 200.8), (-528, 600.5, 199.3)]), 8)
    K.cast('pass_arm_R', tube(hk, np.interp(np.arange(len(hk)), [0, 24, 38, len(hk)-1], [6.0, 5.4, 6.0, 7.0])), (-542, 516, 184), (-444, 614, 248), 'frame', 'stock_passengerPegs', h=.7, tris=5000); K.mirror('pass_arm_R', 'pass_arm_L')
    # rear end of the underseat tray between the struts: dark rounded block, lowest point (-300, 581, 0) triangulated in frames 7, 20, 21
    K.cast('tray_rear', box((-303, 620.5, 0), (42, 79, 62), edge=9), (-330, 576, -36), (-276, 664, 36), 'black', G, h=1.0, tris=3000)
    K.plate('splash_plate', [(-88, 588), (88, 588), (98, 626), (-98, 626)], -1.5, 4.8, 'trim', G, plane=((-412, 0, 0), (0, 0, 1), (0, 1, 0)), bevel=.8)
    # rear brake reservoir: built by brakes.py (rear_master.reservoir, picked in Bild 23); the chassis copy was a duplicate

    # ---- side stand (left, folded backwards along the exhaust: L_low, photo motor_links_02) ------------------------
    sp = (*STAND_PIVOT, -192); ft = (*STAND_FOOT, -196)
    K.plate('stand_bracket', round_poly([(-128, 248), (-104, 252), (-44, 238), (-38, 212), (-60, 205), (-120, 214), (-132, 230)], 8), -184, -174, 'casting', G, bevel=2)
    K.rod('stand_leg', sp, ft, 10, 'anodised', G, r2=8.5)
    K.cast('stand_foot', box(ft, (44, 10, 30), edge=3), (-362, 240, -214), (-310, 264, -178), 'anodised', G, h=.6, tris=2000)
    K.rod('stand_tab', (-150, 238, -194), (-150, 262, -194), 4, 'anodised', G)
    ang = np.linspace(0, 16*2*np.pi, 320); L = np.linspace(0, 1, 320); a, b = np.array((-150, 262, -200)), np.array((-80, 258, -186))
    d = _unit(b-a); u_, v_, _ = frame(d)
    K.pipe('stand_spring', a+np.outer(L, b-a)+np.outer(4.5*np.cos(ang), u_)+np.outer(4.5*np.sin(ang), v_), 1.3, 'dark_steel', G, smooth=1, sides=8)
    K.bolt('stand_pivot_bolt', (*STAND_PIVOT, -200), (0, 0, -1), 10, 'hex', 'steel')
    K.bolt('stand_bracket_bolt', (-50, 222, -184), (0, 0, -1), 10, 'flange', 'steel')
    K.cast('stand_switch', box((-80, 238, -202), (22, 16, 14), edge=3), (-95, 226, -212), (-65, 250, -192), 'black', G, h=.6, tris=1500)
    K.hose('stand_switch_wire', [(-80, 246, -200), (-70, 270, -185), (-60, 320, -165), (-55, 380, -150)], 2.5, 'hose', G)
    K.mount('stand_pivot', 'stand', sp, (0, 0, -1), (1, 0, 0), part='stand_leg', size='M10x1.25')
    K.mount('stand_foot', 'standFoot', ft, (0, -1, 0), (1, 0, 0), part='stand_foot', note='folded position')

    # ---- harness behind the engine and under the tank (estimated routing, R_rear, photos) ----------------------------
    K.hose('harness_rear_R', [(-490, 610, 120), (-420, 575, 135), (-360, 525, 140), (-310, 492, 138), (-262, 482, 140)], 4.5, 'hose', G)   # ends behind the plate, above the swingarm
    # main loom: inboard of the airbox liner to x 30, then over the right throttle body (outer z 97) inside the beam (estimated)
    K.hose('harness_main', [(-150, 612, 60), (-60, 628, 72), (30, 646, 80), (70, 656, 104), (120, 676, 124), (175, 696, 118), (240, 716, 74)], 7, 'hose', G)
    for i, p in enumerate([(-60, 628, 72), (30, 646, 80)]):
        K.lathe(f'cable_tie_{i}', [(8, -2), (9, -2), (9, 2), (8, 2)], p, (1, .18, 0), 'black', G, sides=20, closed=True)
