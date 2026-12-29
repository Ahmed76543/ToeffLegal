"""Chassis of the MT-09 2024: Deltabox main frame (cast aluminium), subframe, side covers, rider and passenger
footrests, brake pedal (master cylinder in brakes.py), shift lever with quickshifter rod, side stand, visible harness. Bike frame mm (x fwd, y up, z right).

Measured on the calibrated 360 series with refcal (rectified side views of frame 5 / 23 at the part's z plane,
stereo cloud z maps and sections). Sources per constant: R = frame 5 rectified, L = frame 23 rectified, zR/zL = cloud.
"""
import numpy as np
from sdf import *
from sdf import _edge, _v, _unit

G = 'chassis'
# ---------------------------------------------------------------------------------------------------------------
# measured landmarks (mm)
PIVOT = (-188.5, 396.5)                 # swingarm pivot, R_low and L_low agree to 0.5 mm
ENG_REAR_UP = (-168, 518)               # engine upper rear mount cap bolt, R a3 (z plate 172)
BEAM_BOLT = (-13, 647)                  # round cap bolt on the beam, R a1/R_beam
SUB_BOLT = (-114, 663)                  # subframe upper rail to main frame, R_beam (z 110 zR)
STRUT_BOLT = (-263, 524)                # subframe lower strut to swingarm plate, R_rear
ARM_BOLT = {1: (266, 515, 222), -1: (267.5, 529, -210)}     # front down-arm to cylinder head: R a2 / L b2, z sections x=260
HEAD_A, HEAD_B = (506.2, 690, 0), (418.9, 880, 0)           # steering head axis (rake 24.7 deg, trail 108 -> ground x 823)
HEAD_D = _unit(np.subtract(HEAD_B, HEAD_A))
HEAD_BOT = np.array(HEAD_B, float)-137*HEAD_D               # tube bottom (476, 755.5): 3 mm above the lower clamp (suspension H_LOW 484.5)
CROSS = (-82, 652)                                          # upper rear cross member carrying the shock mount (estimated, hidden)
RAIL = [(-114, 664), (-381, 735.5), (-640, 801)]            # subframe upper rail centre line (R_rear, 36 mm high)
STRUT = [(-263, 524, 168), (-330, 580, 140), (-440, 668, 122), (-505, 750, 112)]   # lower strut, z from zR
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

TOP = [(420, 886), (330, 851), (230, 807), (150, 777), (60, 742), (-10, 711), (-50, 692), (-85, 670), (-110, 652),
       (-150, 626), (-185, 601), (-215, 581), (-233, 566), (-247, 550)]       # frame top edge: under tank / R_rear beam top edge
# main frame side outline (side view), right side; left differs at the arm boss (see ARM_BOLT)
def frame_outline(s):
    bx, by = ARM_BOLT[s][:2]; dy = by-515
    top = TOP
    plate = [(-251, 520), (-250, 420), (-244, 393), (-233, 362), (-219, 330), (-206, 304), (-190, 292), (-168, 291),
             (-153, 300), (-146, 325), (-146, 380), (-149, 390), (-155, 400), (-165, 420), (-170, 440), (-171, 455), (-170, 470),
             (-166, 490), (-161, 510), (-158, 528), (-152, 545), (-133, 570), (-112, 597)]   # a3, R_low; front edge follows the
             # clutch cover (r 100 about (-66, 455), 5 mm gap; cloud: outer face ends at x -170 +-5 for y 440-470)
    beam = [(-90, 613), (-23, 630), (43, 646), (110, 664), (170, 680), (210, 691), (226, 695)]                      # R_beam
    arm = [(233, 682), (236, 640), (241, 580), (244, 548+dy), (247, 520+dy), (254, 502+dy), (266, 492+dy), (280, 496+dy),
           (289, 508+dy), (292, 525+dy), (296, 552), (306, 584), (321, 630), (340, 680)]                            # R a2
    head = [(365, 712), (420, 728), (470, 714), (506, 690)]
    return round_poly(top+plate+beam+arm+head, 3)

XS = [-260, -200, -150, -110, -60, 0, 50, 100, 150, 200, 250, 300, 350, 430]
YS = [280, 420, 520, 600, 660, 720, 800, 900]
ZR = [[176, 176, 176, 172, 165, 160, 160, 170, 190, 205, 220, 222, 222, 214],     # outer face z, zR / sections
      [174, 174, 174, 170, 160, 155, 160, 170, 190, 205, 222, 224, 222, 214],
      [171, 171, 169, 160, 150, 145, 150, 170, 190, 205, 222, 224, 222, 214],
      [168, 167, 158, 147, 140, 140, 150, 170, 190, 205, 216, 220, 220, 210],
      [164, 160, 150, 136, 132, 136, 155, 177, 193, 205, 212, 218, 218, 206],
      [160, 155, 140, 128, 128, 134, 156, 176, 195, 207, 212, 216, 216, 200],
      [150, 150, 135, 125, 125, 130, 150, 172, 195, 207, 212, 216, 216, 196],
      [150, 150, 135, 125, 125, 130, 150, 172, 195, 207, 212, 216, 216, 196]]
ZL = (np.array(ZR, float)+np.array([[2, 2, 2, 4, 2, 1, 0, -2, -5, -6, -12, -12, -12, -10]])).tolist()   # zL: front -200; plates x<-150
# were +7: cloud shows the left pivot plate like the right (-174.9 / 174.3 at (-230, 470), bolts -184 / 184.8)
XT = [-260, -150, -110, 0, 200, 228, 300, 340, 380, 430]
YT = [280, 560, 620, 690, 710, 900]
TT = [[26, 26, 40, 45, 45, 28, 28, 40, 180, 195],                                  # wall thickness (estimated)
      [26, 30, 45, 45, 45, 28, 28, 40, 180, 195],
      [30, 40, 45, 45, 45, 30, 30, 45, 180, 195],
      [40, 45, 45, 45, 45, 30, 30, 50, 180, 195],
      [40, 45, 45, 45, 45, 45, 45, 60, 180, 195],
      [40, 45, 45, 45, 45, 45, 45, 60, 180, 200]]
POCKETS = [  # (outline, depth, wall width) recessed panels, R
    (round_poly([(-92, 641), (-48, 641), (-48, 615), (-92, 615)], 12), 2.5, 2),                       # oval recess on beam (R a1)
    (round_poly([(-236, 540), (-196, 527), (-191, 456), (-222, 441), (-238, 470)], 6), 6, 3),         # plate pocket above pivot (a3)
    (round_poly([(-207, 427), (-170, 427), (-170, 360), (-207, 360)], 18), 4, 3),                     # racetrack around pivot (R_low)
    (round_poly([(262, 700), (318, 690), (300, 600), (282, 556), (268, 560), (258, 620)], 6), 5, 3),  # front arm panel (a2)
]
def frame_half(s):
    """one cast side of the Deltabox. s=1 right, -1 left"""
    Z = ZR if s > 0 else ZL; d2 = poly2d(frame_outline(s)); topx, topy = np.array(TOP[:9][::-1], float).T
    pk = [(poly2d(p), d, w) for p, d, w in POCKETS]
    def zout(x, y):
        z = table(x, y, XS, YS, Z)
        # upper facet: the beam top turns inwards 24 mm below its top edge (R_beam light band)
        yc = np.interp(x, topx, topy)-24; act = smooth01((x+120)/30)*smooth01((330-x)/30)
        z = z-.8*softplus(y-yc, 3)*act
        for f, d, w in pk: z = z-d*smooth01(-f(x, y)/w)
        return z
    def f(x, y, z):
        zz = s*z; zo = zout(x, y); e = .6
        gx = (zout(x+e, y)-zout(x-e, y))/(2*e); gy = (zout(x, y+e)-zout(x, y-e))/(2*e); g = np.sqrt(1+gx*gx+gy*gy)
        t = table(x, y, XT, YT, TT)
        return _edge(d2(x, y), np.maximum(zz-zo, zo-t-zz)/g, 4)
    # front face of the head panel: plane through (345, z 215) and (410, z 60), frames 1/2/27/28
    n = np.array([155, 0, 65*s], float); face = half((345, 0, 215*s), n)
    body = inter(f, face, k=6)
    bx, by, bz = ARM_BOLT[s]
    boss = [cyl((ENG_REAR_UP[0], ENG_REAR_UP[1], 150*s), (ENG_REAR_UP[0], ENG_REAR_UP[1], (172+3)*s), 19, edge=2),
            cyl((BEAM_BOLT[0], BEAM_BOLT[1], 110*s), (BEAM_BOLT[0], BEAM_BOLT[1], (138+3)*s), 17, edge=2),
            cyl((bx, by, bz-30*s), (bx, by, bz+1*s), 25, edge=2.5),
            cyl((STRUT_BOLT[0], STRUT_BOLT[1], 150*s), (STRUT_BOLT[0], STRUT_BOLT[1], 170*s), 15, edge=2),
            cyl((SUB_BOLT[0], SUB_BOLT[1], 66*s), (SUB_BOLT[0], SUB_BOLT[1], 89*s), 16, edge=2)]     # inboard of the rail (z 86..110)
    body = union(body, *boss, k=4)
    # bolt bores (recessed seats, 1.2 mm around the heads); the steering head tube (frame_head) replaces the inside
    bores = [cyl((ENG_REAR_UP[0], ENG_REAR_UP[1], 160*s), (ENG_REAR_UP[0], ENG_REAR_UP[1], 190*s), 10.6),
             cyl((BEAM_BOLT[0], BEAM_BOLT[1], 128*s), (BEAM_BOLT[0], BEAM_BOLT[1], 160*s), 10.6),
             cyl((PIVOT[0], PIVOT[1], 140*s), (PIVOT[0], PIVOT[1], 200*s), 13),
             cyl(HEAD_BOT-40*HEAD_D, np.array(HEAD_B)+40*HEAD_D, 31),
             cyl((bx, by, bz-12*s), (bx, by, bz+10*s), 13.8)]          # arm bolt counterbore: head top 219-220.5 (cloud)
    return cut(body, *bores, k=1.2)

RAIL_Z = (86, 110)                      # rail inner/outer face at x > -450 (cloud 109-114 at x -160..-370)
RAIL_TAPER = (-450, -640, 24)           # rail moves inwards from x -450 to -640 by 24 mm (cloud: rail end at z 75-90, x -610..-670)
def rail_shift(x): return RAIL_TAPER[2]*smooth01((RAIL_TAPER[0]-x)/(RAIL_TAPER[0]-RAIL_TAPER[1]))
def subframe_sdf():
    """subframe, both sides in one casting (tail.py can use this directly instead of its replica)"""
    def sub_side():
        r0 = rib(RAIL, *RAIL_Z, 36, edge=4); rail = lambda x, y, z: r0(x, y, z+rail_shift(x))
        st = tube(spline(np.array(STRUT, float), 6), 13)
        return union(rail, st, k=8)
    r = sub_side(); zc = RAIL_Z[1]-rail_shift(-600)-6
    sub = union(r, lambda x, y, z: r(x, y, -z), cyl((-300, 702, -98), (-300, 702, 98), 11), cyl((-600, 792, -zc), (-600, 792, zc), 11),
                cyl((-150, 676, -98), (-150, 676, 98), 10), k=4)
    flat = [cyl((*STRUT_BOLT, s*177), (*STRUT_BOLT, s*200), 22) for s in (1, -1)]     # flat seat for the strut bolt
    cb = [cyl((*SUB_BOLT, s*104), (*SUB_BOLT, s*125), 9) for s in (1, -1)]              # counterbore, head top 114 (cloud 114.9)
    return cut(sub, *flat, *cb, k=1)

# ---------------------------------------------------------------------------------------------------------------
def build(K):
    # ---- main frame -----------------------------------------------------------------------------------------
    K.cast('frame_R', frame_half(1), (-262, 278, 0), (522, 894, 232), 'frame', G, h=1.0, tris=90000)
    K.cast('frame_L', frame_half(-1), (-262, 278, -232), (522, 894, 0), 'frame', G, h=1.0, tris=90000)
    # steering head tube between the clamps (lower clamp top h 484.5, top clamp bottom h 648.5 along the axis), bore for
    # the stem (r 15) and the bearings; the frame halves are bored r 31 around it (3 mm overlap)
    hb = np.array(HEAD_B, float)
    head = cut(cyl(HEAD_BOT, hb, 34, edge=3), cyl(HEAD_BOT-5*HEAD_D, hb+5*HEAD_D, 17.5), k=1)
    K.cast('frame_head', head, (370, 725, -40), (520, 905, 40), 'frame', G, h=.8, tris=12000)
    # upper rear cross member between the beams (CROSS, both inner faces z +-92), shock mount bracket (suspension) hangs
    # behind it; the earlier estimate at (-215, 578) sat in the shock spring (stereo cloud z=0: shock top surface there)
    K.cast('frame_cross', cyl((*CROSS, -77), (*CROSS, 77), 13, edge=2), (CROSS[0]-16, CROSS[1]-16, -80), (CROSS[0]+16, CROSS[1]+16, 80),
           'frame', G, h=.8, tris=4000)
    # engine bracket at the right cylinder head (3 bolts, R_beam) and its twin on the left (L b1)
    # outer faces from the cloud: right plate 169.6 at (100, 652), bolt heads 173-180; left surface -155.6 at (101, 641).
    # Top edge 1-2 mm below the beam's lower edge; spacer bosses at the two head bolts reach the cylinder head (estimated)
    br = round_poly([(62, 628), (122, 626), (140, 655), (137, 667), (124, 665), (100, 659), (66, 650)], 8)
    BZ = {1: (162, 170), -1: (-156, -148)}
    K.plate('engine_bracket_R', br, *BZ[1], 'frame', G, bevel=1.5)
    K.plate('engine_bracket_L', br, *BZ[-1], 'frame', G, bevel=1.5)
    for s, t in ((1, 'R'), (-1, 'L')):
        for i, p in enumerate([(73, 637), (112, 637)]):
            K.rod(f'engine_bracket_spacer_{t}{i}', (*p, s*(140 if s > 0 else 132)), (*p, s*(162.5 if s > 0 else 148.5)), 9, 'frame', G, sides=24)
    # ---- bolts on the main frame ---------------------------------------------------------------------------
    for s, t in ((1, 'R'), (-1, 'L')):
        bx, by, bz = ARM_BOLT[s]
        # head tops checked against the stereo cloud (measure.py near): cap 170/-171.5, beam 136, rail 114, pivot -172.6
        K.bolt(f'bolt_arm_{t}', (bx, by, bz-12*s), (0, 0, s), 12, 'flange', 'steel')       # in the counterbore
        K.bolt(f'bolt_engine_rear_{t}', (*ENG_REAR_UP, 160*s), (0, 0, s), 12, 'socket', 'dark_steel')
        K.bolt(f'bolt_beam_{t}', (*BEAM_BOLT, 124*s), (0, 0, s), 12, 'socket', 'dark_steel')
        K.bolt(f'bolt_subframe_{t}', (*SUB_BOLT, 104*s), (0, 0, s), 10, 'socket', 'steel')
        K.bolt(f'bolt_strut_{t}', (*STRUT_BOLT, 177*s), (0, 0, s), 10, 'flange', 'steel')      # on the flat strut end
        K.bolt(f'pivot_nut_{t}', (*PIVOT, (158 if s > 0 else 162)*s), (0, 0, s), 18, 'nut', 'steel', stub=6)
        for i, p in enumerate([(73, 637), (112, 637), (130, 663)]):
            K.bolt(f'bolt_bracket_{t}{i}', (*p, BZ[s][1] if s > 0 else BZ[s][0]), (0, 0, s), 8, 'flange', 'steel')
        for i, p in enumerate([(73, 637), (112, 637), (130, 663)]):
            K.mount(f'engine_bracket_bolt_{t.lower()}{i}', 'frameSlider', (*p, BZ[s][1] if s > 0 else BZ[s][0]), (0, 0, s), part=f'engine_bracket_{t}',
                    size='M8 (estimated)', note='head plate bolt, outer face of the plate')
        K.mount(f'frame_arm_bolt_{t.lower()}', 'frameSlider', (bx, by, bz), (0, 0, s), part=f'frame_{t}', size='M12x1.25',
                note='front engine mount at the down-arm; also crashBar')
        K.mount(f'frame_rear_upper_bolt_{t.lower()}', 'crashBar', (*ENG_REAR_UP, 172*s), (0, 0, s), part=f'frame_{t}', size='M12x1.25',
                note='upper rear engine mount; thread size estimated')
        K.mount(f'pivot_{t.lower()}', 'frameSlider', (*PIVOT, 172*s), (0, 0, s), part=f'frame_{t}', note='swingarm pivot shaft end')

    # ---- subframe (both sides in one casting) ---------------------------------------------------------------
    sub = subframe_sdf()
    K.cast('subframe', sub, (-660, 500, -185), (-92, 820, 185), 'frame', G, h=1.0, tris=40000)
    for s, t in ((1, 'R'), (-1, 'L')):
        K.mount(f'subframe_rail_bolt_{t.lower()}', 'sideRack', (*SUB_BOLT, 110*s), (0, 0, s), part='subframe', size='M10x1.25',
                note='front of upper rail; rear rack points are under the tail cowl (not measurable)')
        K.mount(f'subframe_strut_bolt_{t.lower()}', 'sideBag', (*STRUT_BOLT, 171*s), (0, 0, s), part='subframe', size='M10x1.25')

    # ---- side covers under the seat (black grained plastic), tilted: top z 98, bottom z 70 (zR rear) -------------
    # top edge ends 1.5 mm below the rail (it ran inside the rail at x < -230); the front part stays inboard of the rail
    cov = [(-138, 684), (-138, 657), (-200, 643), (-297, 626), (-362, 646), (-425, 682), (-425, 727), (-300, 694), (-230, 677), (-140, 676)]
    for s, t in ((1, 'R'), (-1, 'L')):
        o = (0, 640, 72*s); u = (1, 0, 0); v = (0, 1, .29*s); c = np.cos(np.arctan(.29))
        pts = [(x, (y-640)/c) for x, y in cov]
        K.plate(f'side_cover_{t}', [pts], -1.5, 1.5, 'trim', G, plane=(o, u, v), bevel=1)
        K.bolt(f'side_cover_screw_{t}', (-200, 651.6, 76.9*s), (0, -.29, s), 5, 'button', 'dark_steel')   # on the outer face
    # inner liners so the bike is not see-through (estimated: battery box under the seat, airbox walls under the tank)
    K.plate('liner_seat', [(-165, 678), (-420, 640), (-420, 693), (-165, 693)], -70, 70, 'black', G, bevel=2)     # above the shock, on the subframe tube
    for s, t in ((1, 'R'), (-1, 'L')):
        K.plate(f'liner_airbox_{t}', [(-95, 640), (40, 662), (180, 712), (240, 722), (300, 760), (300, 820), (-95, 720)], 84*s-2, 84*s+2, 'black', G, bevel=1)   # above the throttle bodies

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
    bracket = union(rib([PEG, PEG_BOLTS[0]], Z0, Z1, 24), rib([(PEG[0], PEG[1]-6), PEG_BOLTS[1]], Z0, Z1, 22),
                    rib([PEG_BOLTS[0], PEG_BOLTS[1]], Z0, Z1, 18), rib([PEG_BOLTS[1], (-205, 262), (-125, 262)], Z0, Z1, 30),
                    box((PEG[0], PEG[1]-17, 180), (44, 9, 10), edge=2), k=4)
    bracket = cut(bracket, box((PEG[0], PEG[1]+6, 186), (26, 36, 32)), *[cyl((*p, 179), (*p, 195), 7.2) for p in PEG_BOLTS],
                  cyl((*PEDAL_PIVOT, 168), (*PEDAL_PIVOT, 192), 6.9), k=1)
    ears = [cyl((PEG[0]+e-4.5, PEG[1], 186), (PEG[0]+e+4.5, PEG[1], 186), 12, edge=1.5) for e in (-17.5, 17.5)]
    bracket = cut(union(bracket, *ears, k=3), cyl((PEG[0]-30, PEG[1], 186), (PEG[0]+30, PEG[1], 186), 4.2), k=.5)
    K.cast('peg_bracket_R', bracket, (-330, 230, 168), (-100, 420, 202), 'anodised', 'stock_riderPegs', h=.8, tris=14000); K.mirror('peg_bracket_R', 'peg_bracket_L')
    heel = round_poly([(-338, 392), (-292, 447), (-250, 428), (-254, 402), (-298, 368), (-334, 372)], 6)
    slot = round_poly([(-322, 395), (-298, 425), (-292, 420), (-316, 391)], 3)
    K.plate('heel_guard_R', [heel, slot[::-1]], Z1, Z1+3, 'anodised', 'stock_riderPegs', bevel=.8); K.mirror('heel_guard_R', 'heel_guard_L')
    K.cast('rider_peg_R', peg_body((PEG[0], PEG[1], 186), (0, 0, 1), (0, 1, 0)), (-320, 322, 170), (-280, 360, 290), 'machined',
           'stock_riderPegs', h=.5, tris=12000); K.mirror('rider_peg_R', 'rider_peg_L')
    for s, t in ((1, 'R'), (-1, 'L')):
        # return spring around the pivot pin (axis x) and bank-angle feeler under the tip
        ang = np.linspace(0, 7*2*np.pi, 160); hx = np.linspace(-11, 11, 160)
        K.pipe(f'peg_spring_{t}', np.c_[PEG[0]+hx, PEG[1]+10.5*np.cos(ang), (186+10.5*np.sin(ang))*s], 1.1, 'dark_steel', 'stock_riderPegs', smooth=1, sides=8)
        K.rod(f'peg_feeler_{t}', (PEG[0], PEG[1]-6, 262*s), (PEG[0]-4, PEG[1]-42, 266*s), 2.6, 'steel', 'stock_riderPegs')
        K.lathe(f'peg_feeler_ball_{t}', [(0, -5), (4, -3), (5, 0), (4, 3), (0, 5)], (PEG[0]-4, PEG[1]-44, 266*s), (0, 1, 0), 'steel', 'stock_riderPegs', sides=24)
        K.rod(f'peg_pin_{t}', (PEG[0]-23, PEG[1], 186*s), (PEG[0]+23, PEG[1], 186*s), 4, 'steel', 'stock_riderPegs')
        for i, p in enumerate(PEG_BOLTS): K.bolt(f'peg_bracket_bolt_{t}{i}', (*p, 179*s), (0, 0, s), 8, 'socket', 'steel', 'stock_riderPegs')   # counterbored, top 187 (cloud 184.8)
        for i, p in enumerate(HEEL_BOLTS): K.bolt(f'heel_bolt_{t}{i}', (*p, (Z1+3)*s), (0, 0, s), 6, 'socket', 'steel', 'stock_riderPegs')
        for i, p in enumerate(LOW_BOLTS): K.bolt(f'lower_bolt_{t}{i}', (*p, Z1*s), (0, 0, s), 10, 'flange', 'steel', 'stock_riderPegs')
        K.mount(f'rider_peg_pivot_{t.lower()}', 'riderPegs', (*PEG, 186*s), (1, 0, 0), (0, 0, s), part=f'rider_peg_{t}', note='peg folding axis')
        for i, p in enumerate(PEG_BOLTS):
            K.mount(f'rider_peg_bracket_bolt_{["upper", "lower"][i]}_{t.lower()}', 'riderPegs', (*p, Z0*s), (0, 0, s), part=f'peg_bracket_{t}', size='M8x1.25',
                    note='thread size estimated; mount face = frame plate')
    # brake pedal (right, bare cast aluminium) pivoting on the peg bracket, toe pad pointing out (R_low, zR 208-234). The master
    # cylinder, pushrod and reservoir are built by brakes.py (rear_master.*): the pivot shaft carries an inner arm to its pushrod
    ped = round_poly([(-303, 318), (-292, 330), (-280, 324), (-220, 307), (-180, 299), (-158, 293), (-154, 284), (-160, 276), (-185, 281),
                      (-238, 293), (-246, 272), (-256, 274), (-262, 296), (-284, 305)], [5, 8, 6, 10, 10, 4, 3, 4, 10, 4, 3, 3, 4, 6])
    pedal = union(prism(ped, 194, 203, edge=2.5), cyl((*PEDAL_PIVOT, 182), (*PEDAL_PIVOT, 205), 11, edge=1.5),
                  box((-166, 285, 222), (20, 14, 40), edge=4), k=4)
    pedal = cut(pedal, *[box((-166+a, 292, 222), (2.2, 3, 44)) for a in (-6, -2, 2, 6)], k=.5)
    K.cast('brake_pedal', pedal, (-310, 262, 175), (-148, 340, 246), 'alloy', 'stock_riderPegs', h=.5, tris=10000)
    arm = union(cyl((*PEDAL_PIVOT, 144), (*PEDAL_PIVOT, 183), 6.5, edge=1), rib([PEDAL_PIVOT, (-316, 315)], 145, 155, 13, edge=2), k=2)
    K.cast('brake_pedal_arm', arm, (-326, 302, 141), (-282, 330, 186), 'alloy', 'stock_riderPegs', h=.5, tris=3000)
    # shift lever (left) with toe peg and quickshifter rod to the shift shaft arm (L_low, photos motor_links_01/02)
    sl = round_poly([(-86, 286), (-66, 292), (-52, 302), (-46, 296), (-62, 280), (-66, 268), (-128, 256), (-136, 266), (-84, 274)], 5)
    K.cast('shift_lever', union(prism(sl, -196, -188, edge=2), cyl((*SHIFT_PIVOT, -182), (*SHIFT_PIVOT, -200), 10, edge=1.5), k=3),
           (-140, 248, -202), (-40, 310, -178), 'anodised', 'stock_riderPegs', h=.5, tris=6000)
    K.lathe('shift_toe_peg', [(0, 0), (8, 0), (9, 2), (9, 34), (7, 38), (0, 38)], (-130, 261, -192), (0, 0, -1), 'grip', 'stock_riderPegs', sides=28)
    K.rod('qs_rod_low', (-48, 298, -192), (-46, 330, -194), 3.2, 'steel', 'stock_riderPegs')
    K.lathe('qs_sensor', [(0, 0), (6, 0), (7.5, 4), (7.5, 40), (6, 44), (0, 44)], (-46, 330, -194), (0, 1, 0), 'satin', 'stock_riderPegs', sides=28)
    K.rod('qs_rod_up', (-46, 374, -194), (-40, 452, -190), 3.2, 'steel', 'stock_riderPegs')
    # sensor lead: outside the alternator and sprocket covers, in front of the frame plate edge, up to the loom (estimated)
    K.hose('qs_cable', [(-52, 360, -196), (-68, 384, -197), (-105, 402, -185), (-138, 425, -172), (-142, 470, -166), (-136, 540, -160),
                        (-110, 585, -145), (-95, 600, -112)], 2.2, 'hose', 'stock_riderPegs')
    K.bolt('shift_pivot_bolt', (*SHIFT_PIVOT, -200), (0, 0, -1), 8, 'flange', 'steel', 'stock_riderPegs')
    K.mount('shift_lever_pivot', 'riderPegs', (*SHIFT_PIVOT, -190), (0, 0, -1), part='shift_lever', note='lever pivot')

    # ---- passenger footrests ----------------------------------------------------------------------------------
    pb = union(prism(round_poly([(-440, 662), (-392, 650), (-350, 606), (-362, 592), (-420, 600), (-470, 545), (-482, 528), (-470, 516),
                                 (-452, 524), (-428, 566), (-398, 590)], 5), 138, 152, edge=3),
               box((*PPEG, 178), (34, 26, 52), edge=5), k=6)
    pb = cut(pb, prism(round_poly([(-402, 627), (-386, 602), (-408, 600)], 3), 100, 200), k=1)
    K.cast('pass_bracket_R', pb, (-490, 505, 125), (-340, 670, 206), 'frame', 'stock_passengerPegs', h=.8, tris=9000); K.mirror('pass_bracket_R', 'pass_bracket_L')
    up = _unit((-56, 81, 0))
    K.cast('pass_peg_R', peg_body((PPEG[0], PPEG[1], 214), up, (0, 0, 1), L=88, w=11), (-535, 515, 190), (-450, 625, 236), 'machined',
           'stock_passengerPegs', h=.5, tris=9000); K.mirror('pass_peg_R', 'pass_peg_L')
    for s, t in ((1, 'R'), (-1, 'L')):
        K.rod(f'pass_pin_{t}', (PPEG[0]-18, PPEG[1], 214*s), (PPEG[0]+18, PPEG[1], 214*s), 4, 'steel', 'stock_passengerPegs')
        K.bolt(f'pass_bracket_bolt_{t}0', (-418, 645, 152*s), (0, 0, s), 8, 'socket', 'dark_steel', 'stock_passengerPegs')
        K.bolt(f'pass_bracket_bolt_{t}1', (-372, 606, 152*s), (0, 0, s), 8, 'socket', 'dark_steel', 'stock_passengerPegs')
        K.mount(f'passenger_peg_pivot_{t.lower()}', 'passengerPegs', (*PPEG, 214*s), (1, 0, 0), (0, 0, s), part=f'pass_peg_{t}', note='folding axis, peg shown folded up')
        K.mount(f'passenger_bracket_bolt_{t.lower()}', 'passengerPegs', (-418, 645, 145*s), (0, 0, s), part=f'pass_bracket_{t}', size='M8x1.25', note='position estimated from R_rear')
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
    K.cast('relay_box', box((-314, 533, 128), (40, 40, 22), edge=3), (-340, 508, 112), (-290, 558, 144), 'black', G, h=.8, tris=2000)
    for i, p in enumerate([(-60, 628, 72), (30, 646, 80)]):
        K.lathe(f'cable_tie_{i}', [(8, -2), (9, -2), (9, 2), (8, 2)], p, (1, .18, 0), 'black', G, sides=20, closed=True)
