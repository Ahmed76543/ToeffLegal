"""CP3 engine (890 cc inline triple) of the Yamaha MT-09 2024. Web group 'cp3'.

Bike frame in mm: x forward, y up, z rider's right. All anchors are measured on the calibrated Yamaha 360 frames
(refcal/measure.py pick/tri, frame numbers in the comments) or on the motorcycle.com engine photos, which were
resected against those 3D bolt positions (rms 1.5-2.5 mm). 'est.' marks values that no reference shows.

Engine frame: crank axis C (left alternator cap, frame 23: 951,738), cylinder axis A tilted 38 deg forward
(head bolt pairs, frames 5/23), B = exhaust-side normal. cf(t, s, z) -> bike point t along A, s along B.
"""
import numpy as np
from sdf import *
from kit import circle

G = 'cp3'
C = np.array([49.0, 392.0])                      # crank axis (x, y)        frame 23 cap 951,738 -> (49.1, 391.7, -242.6)
A = np.array([0.613, 0.790])                     # cylinder axis            hb1-hb2 frame 5 (147.9,559.6)-(194.3,523.3)
B = np.array([0.790, -0.613])                    # forward-down, exhaust side
A3, B3 = np.r_[A, 0], np.r_[B, 0]
PITCH = 87.0                                     # bore pitch, est. from the FIA front photo (port spacing / head width)
ZC = (-PITCH, 0.0, PITCH)                        # cylinder centres (left, middle, right)
DECK, HEAD_TOP, COVER_TOP = 192.0, 300.0, 342.0  # along A from the crank: head gasket (bolt row t=193), cam cover joint, cover top
S_EX, S_IN = 74.0, -76.0                         # head front (exhaust) and rear (intake) faces along B
FLANGE_T, FLANGE_S = 220.0, 78.0                 # exhaust spigot face (interface for the exhaust module)
PORT = np.array([-0.216, 0.976])                 # port axis in (t, s): 12.5 deg below B -> bike (0.64, -0.77)
STUD_AX = np.array([0.441, 0.367, -0.819])       # flange stud offset direction (x36 mm), same as exhaust.py (frame(d) rotated 35 deg)
PUMP_IN = (np.array([208.0, 438.5, -214.0]), np.array([0.985, 0.165, -0.05])/np.linalg.norm([0.985, 0.165, -0.05]), 13.5)     # stub end, axis, outer radius (clamp centre 23, 26, 20: (205, 437), 1.3 px)
THERMO_OUT = (np.array([215.0, 455.0, 125.0]), np.array([0.3, 0.3, 0.9])/np.linalg.norm([0.3, 0.3, 0.9]), 13.0)   # est., used by cooling.py

def cf(t, s, z=0.0):
    return np.array([C[0]+t*A[0]+s*B[0], C[1]+t*A[1]+s*B[1], z])
def cyl_plane(z0=0.0):
    """prism plane whose outline is given in (s, t) cylinder coordinates, extruded along +z"""
    return ((C[0], C[1], z0), B3, A3)
def dirn(t, s): v = t*A3+s*B3; return v/np.linalg.norm(v)

# ---- measured fasteners (bolt head tops; seat = top - 4.5 mm along the normal) ----------------------------------
R_CLUTCH = dict(c1=(-72.4, 554.0, 166.9), c2=(-132.2, 524.1, 150.9), c3=(4.5, 517.3, 188.2), c4=(29.1, 458.2, 194.7),
                c5=(8.8, 385.9, 199.1), c6=(-165.8, 455.3, 146.2), c7=(-143.9, 384.0, 148.9))            # frame 5 picks
R_LOWER = dict(l1=(-123.4, 327.9, 160.1), l2=(-81.2, 284.7, 167.5), l3=(-25.9, 278.5, 181.3), l4=(6.0, 332.9, 189.3))
R_PICKUP = dict(p1=(34.9, 443.8, 197.1), p2=(121.9, 456.8, 195.7), p3=(162.5, 411.8, 196.1), p4=(162.5, 365.4, 197.7),
                p5=(106.0, 345.2, 198.2), p6=(45.1, 332.1, 198.6), p7=(17.5, 372.7, 197.1))
R_PAN = [(-72.7, 254.9, 123.1), (-28.9, 253.7, 126.1), (32.5, 250.9, 128.0)]                       # frame 5, heads face down
L_GEN = dict(g1=(48.1, 525.6, -180.5), g2=(-1.3, 508.1, -179.7), g3=(-18.7, 433.5, -194.5), g4=(-24.5, 358.0, -195.0),
             g5=(14.4, 306.0, -180.7), g6=(75.7, 304.6, -179.8), g9=(92.4, 490.6, -180.4))  # frame 23
L_GEN_FACE = (109.8, 388.1, -232.9)                                                                # g8: screw on the dome
L_PUMP = dict(w1=(111.7, 503.2, -195.9), w2=(161.0, 475.6, -195.2), w3=(191.3, 465.7, -199.4), w5=(113.1, 439.5, -198.1),
              w6=(155.2, 383.0, -199.4))
L_PUMP_MOUNT = [(207.7, 463.1, -180.4), (186.0, 371.6, -181.2)]                                    # w4, g10
L_SPROCKET = dict(s1=(-91.1, 462.6, -140.3), s2=(-78.6, 324.9, -138.1))       # triangulated in 20, 23, 26: 0.7-0.8 px
L_PAN = [(41.1, 252.8, -151.9), (-5.5, 253.7, -144.1)]
HEAD_BOLTS = dict(l1=(148.4, 558.0, -156.0), l2=(192.9, 524.6, -156.0))                              # left studs: head ends (axis along the cylinder); right ones: CH_BOSS
CLUTCH_C = np.array([-66.0, 455.0])            # clutch cover dome / insert disc centre, frame 5 cs (-64.8, 454.3, 252)
PICKUP_C = np.array([88.0, 404.0])             # 'YAMAHA' disc, photo ortho + frame 5 pick (88.3, 403, 216.6)
PUMP_C = np.array([152.0, 428.0])              # water pump cover centre (circle through w2, w5, w6)

# cam chain case on the right (22.12.2026: read in frame 5 at z 181-185, depth triangulated in 1, 2, 5, 8: plug z 181, boss heads z 187, top rear corner z 175)
CH_BULGE, CH_PLUG = np.array([189.5, 627.7]), np.array([189.6, 560.8])        # centre of the cam sprocket bulge and of the screw plug with three lugs
CH_BOSS = dict(r1=((151.8, 558.0), (117.5, 514.0)), r2=((198.1, 521.6), (162.0, 476.0)))        # long studs beside the case: head end, lower end
CH_JOINT = 159.5                                                             # head gasket plane along A: strip (110.2,552.4)-(203.6,481.2), frame 5
LOW_OUT = [(-131, 360.3), (-129, 338.5), (-133, 326), (-121, 314), (-111, 316), (-99.9, 303.6), (-89, 292), (-90, 281), (-76, 277), (-68, 286), (-53.5, 281.5), (-36, 277), (-30, 269), (-16, 271), (-13, 284), (-1.3, 298.5),
           (4, 318), (13, 325), (13, 340), (4.5, 348), (5, 372), (-8, 380), (-120, 380)]          # lower clutch cover, frame 5 at z 187
PK_OUT = [(22, 433), (33, 436), (53.8, 446.4), (82.8, 453.6), (113.2, 453), (128, 450), (142, 438), (165.4, 418), (171, 400), (171, 361), (137.9, 345.6), (118, 338), (88.6, 328.7), (56, 322), (36, 324), (24, 338), (12, 363), (10, 382), (19, 390), (21, 414)]      # pickup cover, frame 5 at z 192
GEN_FL = [(117.4, 412.1), (115.2, 429.6), (119.4, 438.3), (114.1, 449.2), (114.1, 461.2), (101.1, 479.7), (97.8, 489.5), (81.5, 504.8), (59.7, 519.0), (55.3, 529.8), (40.1, 530.9), (35.7, 535.3), (24.9, 539.0), (11.8, 536.8), (0.5, 528.1),
          (-7.8, 515.7), (-8.9, 504.8), (-12.6, 479.7), (-15.4, 449.2), (-24.1, 438.3), (-26.3, 429.6), (-21.9, 420.8), (-21.3, 399.0), (-23.5, 366.3), (-32.8, 359.7), (-32.8, 349.9), (-23.0, 345.5), (-16.5, 342.3), (3.1, 317.2), (2.0, 305.2),
          (7.5, 298.6), (16.2, 297.5), (24.9, 299.0), (66.3, 299.0), (70.7, 295.3), (81.6, 297.5), (84.8, 305.2), (101.1, 324.8), (112.0, 348.8), (116.4, 377.2)]        # alternator cover flange, frame 23 at z -178
PUMP_FL = [(111.6, 512.1), (119.9, 507.9), (153.4, 499.6), (157.5, 485.6), (164.5, 481.5), (178.4, 472.3), (189.6, 473.7), (207.7, 471.3), (217.0, 462.9), (214.7, 452.2), (200, 444), (194, 420), (192.4, 379.6), (196.6, 371.2), (189.7, 362.0), (177.1, 367.1),
           (161.8, 374.0), (153.4, 371.2), (143.7, 378.2), (143.0, 392), (125.6, 404.7), (115.8, 429.9), (104.7, 434.0), (104.7, 445.2), (115.8, 449.4), (117, 480), (103.2, 495.0), (103.2, 505)]        # water pump housing, frame 23 at z -186
GEN_PAN = [(81.5, 492.4), (61.9, 502.6), (43.4, 509.8), (37.9, 515.7), (24.9, 520.0), (15.1, 515.7), (9.6, 508.1), (5.3, 494.5), (-5.6, 468.8), (-14.3, 443.7)]                   # recessed triangle panel above the cone, frame 23
FL_PTS = [(-46, -10), (-46, 10), (-24, 29), (24, 29), (46, 10), (46, -10), (24, -29), (-24, -29)]   # header flange plate
FL_R = [10, 10, 14, 14, 10, 10, 14, 14]                                                                 # (same in exhaust.py)
SW_PIVOT = np.array([-188.5, 396.5])          # swingarm pivot axis (suspension.py, measured)
HANGER_NOTCH = box((-124, 236, 152), (68, 68, 100), edge=6)    # room for exhaust.hanger_tab (z 107-110) up to the bracket bolt
SPROCKET = np.array([-93.5, 396.0, -113.0])   # front sprocket centre (suspension.chain.sprocket_front: x -139.8..-47.2, y 349.7..442.3, z -117..-103)
def smooth01(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
def seat(p, n, h=4.5): return np.asarray(p, float)-h*np.asarray(n, float)
def rp(pts, r): return round_poly(pts, r, n=3)          # coarse corner arcs: the cost of poly2d grows with the edge count
def loc(f, lo, hi, m=16.0):
    """evaluate f only within m mm of its box [lo, hi]; elsewhere return the box distance (>= m). Small features in big parts."""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    def g(x, y, z):
        X, Y, Z = np.broadcast_arrays(x, y, z)
        d = np.sqrt(np.maximum(np.maximum(lo[0]-X, X-hi[0]), 0)**2+np.maximum(np.maximum(lo[1]-Y, Y-hi[1]), 0)**2+np.maximum(np.maximum(lo[2]-Z, Z-hi[2]), 0)**2)
        out = np.maximum(d, m); i = d < m
        if i.any(): out[i] = f(X[i], Y[i], Z[i])
        return out
    return g
LOW2, PK2 = poly2d(rp(LOW_OUT, 5)), poly2d(rp(PK_OUT, 5))
def sphere_cap(c, r, z0, z1):
    """flat dome: radius r at z1, apex at z0 (z0 further out)"""
    h = abs(z1-z0); q = (r*r+h*h)/(2*h); sg = np.sign(z1-z0); return lambda x, y, z: np.maximum(np.sqrt((x-c[0])**2+(y-c[1])**2+(z-(z0+sg*q))**2)-q, sg*(z-z1))
def lcyl(a, b, r, r2=None, edge=0):
    a, b = np.asarray(a, float), np.asarray(b, float); e = max(r, r2 or 0)
    return loc(cyl(a, b, r, r2, edge=edge), np.minimum(a, b)-e, np.maximum(a, b)+e)
def lrib(path, h0, h1, w, edge=1):
    p = np.asarray(path, float); return loc(rib(p, h0, h1, w, edge), np.r_[p.min(0)-w, min(h0, h1)], np.r_[p.max(0)+w, max(h0, h1)])

def build(K):
    cast = lambda name, f, lo, hi, mat, h=0.9, tris=40000, **kw: K.cast(name, f, lo, hi, mat, G, h=h, tris=tris, **kw)
    bolt = lambda name, p, n, d=6, kind='socket', mat='zinc', **kw: K.bolt(name, p, n, d, kind, mat, G, **kw)

    # =========================================== crankcase (upper + lower half) ======================================
    # side outline, frames 5/23 + section cuts y=320/400/454 (front of lower case x~130 behind filter, rear x~-200)
    case_xy = rp([(-182, 262), (-188, 340), (-190, 470), (-184, 528), (-160, 544), (-40, 550), (40, 538),
                          (cf(108, S_IN)[0], cf(108, S_IN)[1]), (cf(100, S_EX+4)[0], cf(100, S_EX+4)[1]),
                          (170, 405), (132, 384), (112, 340), (106, 280), (104, 255), (-150, 250), (-186, 254)],
                         [14, 20, 20, 18, 16, 30, 30, 10, 10, 14, 10, 8, 12, 10, 12, 12])
    case = prism(case_xy, -180, 182, edge=6)
    case = cut(case, lambda x, y, z: np.minimum(182, 182+0.22*(x+20))-z, k=6)                 # right wall recedes behind the clutch (bolt depths)
    # left wall: full width (z -174) only under the alternator cover and in front of it; sprocket bay at z -126; behind the cylinders z -84 (frames 23, 26, 20)
    gfl0 = poly2d(rp(GEN_FL, 4)); rim_l = lambda x, y: np.minimum(np.minimum(gfl0(x, y)+2.5, np.maximum(100-x, y-430)), np.maximum(-28-x, y-302))
    case = cut(case, lambda x, y, z: np.maximum(z+126, 1.0-rim_l(x, y)), k=5)
    case = cut(case, lambda x, y, z: np.maximum(np.maximum(z+84, 479-y), 3-gfl0(x, y)), k=6)
    case = cut(case, lambda x, y, z: z+174, k=2)
    # parting line ridge (upper/lower case), through the crank and the gearbox shafts
    seam = prism([(-200, 389), (170, 389), (170, 394), (-200, 394)], -178, 184, edge=1)
    case = union(case, loc(inter(seam, offset(case, 1.2)), (-200, 389, -178), (170, 394, 184), 6), k=0.8)
    # crankcase breather / starter bay on top behind the cylinders, est. from the FIA rear photo
    case = union(case, box((-40, 548, -70), (120, 24, 150), edge=8), k=10)
    # swingarm pivot tube (-188.5, 396.5, measured) passes behind the case: relief R 34 = tube R 31.5 (suspension) + gap
    case = cut(case, cyl((SW_PIVOT[0], SW_PIVOT[1], -200), (SW_PIVOT[0], SW_PIVOT[1], 200), 34.0), k=6)
    for x in (-6, 22, 50, 78): case = union(case, loc(inter(rib([(x, 262), (x, 300)], -182, -120, 5, edge=1.5), offset(case, 3.2)), (x-5, 258, -186), (x+5, 304, -118), 6), k=2)      # ribs below the alternator cover (frame 23)
    # rear right stays inside the frame pivot plate (inner face z ~134; cloud y 440-470: plate front edge x ~ -172)
    case = cut(case, lambda x, y, z: (131.0+1.6*np.maximum(0, x+172))-z, k=5)
    case = cut(case, HANGER_NOTCH, k=4)                                                        # exhaust hanger tab / footrest bracket
    # chamber for the front sprocket (suspension.chain.sprocket_front r 46.3, z -117..-103; chain links r <= 47.8, z -125.9..-100.1)
    # and the chain runs to the rear (top run y <= 443.8, bottom run from (-94, 348.4) to (-232, 314.7)): 2 mm clearance
    case = cut(case, union(cyl((SPROCKET[0], SPROCKET[1], -220), (SPROCKET[0], SPROCKET[1], -98), 49.5),
                           prism([(SPROCKET[0], 346.4), (-240, 310.6), (-240, 446.0), (SPROCKET[0], 446.0)], -220, -98)), k=4)
    # upper rear right ends inside chassis.frame_R (inner face z 147 at x -155, 138.8-140.6 at x -165..-175, y 500-550; hidden)
    case = cut(case, lambda x, y, z: (134.5+3.0*np.maximum(0, x+150)+40*(1-np.clip((y-465)/20, 0, 1)))-z, k=4)
    # and beside the pivot (frame_R inner face z 146.8-148.4 at x -152..-165, y 320-400, front edge x ~ -146; hidden)
    case = cut(case, lambda x, y, z: (145.0+3.0*np.maximum(0, x+148)+40*(1-np.clip((y-262)/8, 0, 1))+40*(1-np.clip((422-y)/8, 0, 1)))-z, k=4)
    rim_r = lambda x, y: np.minimum(np.minimum(np.hypot(x-CLUTCH_C[0], y-CLUTCH_C[1])-98.5, LOW2(x, y)+1.5), PK2(x, y)+1.5)
    case = cut(case, lambda x, y, z: np.maximum(96-z, 1.0-rim_r(x, y)), k=5)
    for p in (R_CLUTCH['c2'],):                                                                 # bolt c2 seats below the old wall
        q = seat(p, (0, 0, 1)); case = cut(case, lcyl(q, q+np.r_[0, 0, 40], 9.5), k=1.5)
    cast('crankcase', case, (-212, 244, -186), (214, 600, 192), 'casting', h=1.1, tris=70000)

    # ================================================ oil pan ======================================================
    # shallow pan over the whole case (floor y 241: exhaust box / catalyst top y 238 below) plus a deep sump on the LEFT
    # front: cloud sections x 20-70 / y 160-225 (left face z -86 at the floor -> -150 at y 210, front face x ~102),
    # frame 23 (ribbed sump u 915-1000 -> x 103..-22, bottom v 893), FIA front photo (sump z +20..-130, drain plug z -43).
    # The right sump wall (z -6 bottom .. +20 top) is hidden behind the catalyst everywhere: est. from the FIA photo.
    pan_xy = rp([(-165, 252), (108, 252), (103, 241), (-160, 241)], [6, 6, 4, 4])          # front edge flush with the lower case: frames 5, 23, 26 show daylight in front of x 106
    pan = prism(pan_xy, -150, 134, edge=4)
    sump_zy = rp([(-6, 162), (20, 247), (-150, 247), (-150, 226), (-141, 210), (-112, 189), (-86, 162)], [10, 4, 4, 8, 12, 14, 9])     # floor y 162: lower edge measured in frames 19-25 (12 mm above the former cloud value, spread 1 mm)
    sump = prism(sump_zy, -103, 16, edge=5, plane=((0, 0, 0), (0, 0, 1), (0, 1, 0)))           # outline (z, y), h = -x: x -16..103
    pan = union(pan, sump, k=6)
    for x in (-5, 35, 74):                                                                       # ribs on the sloped left face (frame 23)
        pan = union(pan, loc(inter(rib([(x, 163), (x, 222)], -160, -60, 5.0, edge=1.5), offset(sump, 3.0)), (x-4, 148, -156), (x+4, 226, -80), 6), k=2)
    pan = union(pan, lcyl((94, 175.1, -58.5), (105, 175.1, -58.5), 12.5, edge=1.5), k=3)                         # drain boss on the front face: tri 27-31, 1.4 px
    pan = cut(pan, HANGER_NOTCH, k=4)
    cast('oil_pan', pan, (-172, 140, -158), (190, 256, 140), 'casting', h=0.9, tris=35000)
    bolt('drain_plug', (105, 175.1, -58.5), (1, 0, 0), 10, 'flange')
    K.mount('oil_drain_plug', 'drainPlug', (105, 175.1, -58.5), axis=(1, 0, 0), part='oil_pan', size='M14x1.5',
            note='flanged bolt low on the front face of the sump, triangulated in frames 27-31 (1.4 px); thread size estimated')
    for i, p in enumerate(R_PAN): bolt(f'pan_bolt.r{i}', np.asarray(p)+(0, 3, 0), (0, -1, 0))
    for i, p in enumerate(L_PAN): bolt(f'pan_bolt.l{i}', np.asarray(p)+(0, 3, 0), (0, -1, 0))
    K.mount('belly_pan_right', 'bellyPan', R_PAN[2], axis=(0, -1, 0), part='oil_pan', size='M6', note='pan rail bolt, frame 5')
    K.mount('belly_pan_left', 'bellyPan', L_PAN[0], axis=(0, -1, 0), part='oil_pan', size='M6', note='pan rail bolt, frame 23')
    K.mount('engine_guard_right', 'engineGuard', R_PAN[0], axis=(0, -1, 0), part='oil_pan', size='M6', note='rear pan rail bolt, frame 5')
    K.mount('engine_guard_left', 'engineGuard', L_PAN[1], axis=(0, -1, 0), part='oil_pan', size='M6', note='rear pan rail bolt, frame 23')

    # ============================================= cylinder block ==================================================
    blk2 = rp([(-70, 92), (S_EX+2, 92), (S_EX, DECK), (S_IN+4, DECK)], [6, 6, 3, 3])
    blk = prism(blk2, -150, 150, edge=4, plane=cyl_plane())
    for z in ZC:                                                                                # liner bulges, front and back
        blk = union(blk, cyl(cf(96, 0, z), cf(DECK-2, 0, z), 52, edge=3), k=6)
    for z in (-PITCH/2, PITCH/2):                                                               # vertical stiffening ribs between bores (front)
        blk = union(blk, loc(prism([(S_EX-2, 100), (S_EX+4, 100), (S_EX+4, DECK-6), (S_EX-2, DECK-6)], z-3, z+3, edge=1.5, plane=cyl_plane()), (150, 400, z-3), (240, 500, z+3)), k=3)
    for nm, p in HEAD_BOLTS.items():                                                             # cast tubes of the long head studs, heads face up along the cylinder (20, 23, 26: 0.6-0.9 px)
        q = np.asarray(p, float); blk = union(blk, loc(capsule(q-A3*50, q-A3*4, 6.4), np.minimum(q-A3*50, q)-8, np.maximum(q-A3*50, q)+8), k=3)
    blk = union(blk, loc(prism(rp([(-62, 153), (62, 153), (62, 166), (-62, 166)], 3), -157, -140, edge=1.5, plane=cyl_plane()), (20, 420, -158), (210, 600, -138)), k=2)
    blk = cut(blk, loc(prism([(-70, 158.6), (70, 158.6), (70, 160.4), (-70, 160.4)], -160, -154.8, plane=cyl_plane()), (20, 420, -160), (210, 600, -152)), k=.4)            # joint between block and head
    for z in ZC:                                                                                  # block face set back under the flange plates
        d = dirn(*PORT); b = cf(FLANGE_T, FLANGE_S, z); bx = np.cross(d, STUD_AX)
        face = prism(round_poly([(x*1.055, y*1.09) for x, y in FL_PTS], FL_R, 6), -1.2, 40, edge=0, plane=(b, STUD_AX, bx))
        blk = cut(blk, loc(face, b-60, b+60, 6), k=1)
    cast('cylinder_block', blk, (36, 388, -172), (246, 606, 202), 'casting', h=0.9, tris=60000)

    # ============================================== cylinder head ==================================================
    hd2 = rp([(S_IN, DECK), (S_EX, DECK), (S_EX-2, HEAD_TOP), (S_IN+4, HEAD_TOP)], [3, 3, 4, 4])
    head = prism(hd2, -152, 152, edge=4, plane=cyl_plane())
    head = union(head, prism(rp([(S_IN-2, HEAD_TOP-14), (S_EX+2, HEAD_TOP-14), (S_EX+2, HEAD_TOP), (S_IN-2, HEAD_TOP)], 2), -155, 150, edge=2, plane=cyl_plane()), k=2)  # cover joint flange
    for z in ZC:
        d = dirn(*PORT); b = cf(FLANGE_T, FLANGE_S, z); a = b-d*26
        head = union(head, lcyl(a, b-d*1.2, 25, edge=1.5), k=5)                                   # exhaust spigot boss
        # port face pad = footprint of exhaust.py's flange plate (92 x 22, r 11, turned 35 deg; plate back face at b-d):
        # the plate rests on it instead of dipping into the head front face (OPEN_ITEMS 8)
        bx = np.cross(d, STUD_AX)
        pad = prism(round_poly(FL_PTS, FL_R, 6), -30, -1.2, edge=1.0, plane=(b, STUD_AX, bx))
        head = union(head, loc(pad, b-60, b+60, 6), k=2)
        face = prism(round_poly([(x*1.055, y*1.09) for x, y in FL_PTS], FL_R, 6), -1.2, 40, edge=0, plane=(b, STUD_AX, bx))
        head = cut(head, loc(face, b-60, b+60, 6), k=1)                                          # head face set back round the plate
        head = cut(head, lcyl(b-d*60, b+d*2, 19), k=1)                                            # port bore 38
        for sg in (1, -1):                                                                       # stud bosses where exhaust.py puts its M8 studs
            st = b+sg*36*STUD_AX
            head = union(head, lcyl(st-d*10, st-d*1.2, 8, edge=1.2), k=3)
        ai = cf(242, S_IN+6, z); bi = ai+dirn(0.5, -0.87)*22                                     # intake port stub
        head = union(head, lcyl(ai, bi, 30, edge=2), k=5)
    # right side under the frame spar (chassis.frame_R inner face z ~183 at x 237-291, y 573-625; head hidden in all frames)
    head = inter(head, lambda x, y, z: z-(180.5+np.clip((225-x)*0.5, 0, 60)), k=2)
    cast('cylinder_head', head, (92, 466, -160), (310, 694, 194), 'casting', h=0.9, tris=70000)

    mani = prism(rp([(143, 430), (152, 446), (190, 473), (216, 490), (231, 478), (236, 456), (223, 424), (190, 408), (160, 412)], 6), 84, 128, edge=6)
    mani = union(mani, lcyl((213, 455, 118), (213, 455, 138), 13, edge=2), rib([(170, 432), (216, 468)], 90, 134, 7, edge=2), k=3)
    cast('water_manifold', mani, (136, 400, 78), (262, 516, 144), 'casting', h=0.8, tris=9000)
    bolt('water_manifold_bolt.a', (181, 424, 129), (0, 0, 1), 6); bolt('water_manifold_bolt.b', (217, 479, 128), (0, 0, 1), 6)

    # =============================== cam chain case (right): face, strap, bulge, plug, long studs =======================
    # outline: rear edge along the cylinder axis, top = arc r 41.6 round the bulge, front edge behind the frame leg (hidden above y 545)
    arc = [tuple(CH_BULGE+41.6*np.array([np.cos(a), np.sin(a)])) for a in np.deg2rad(np.arange(118, -31, -12))]
    ch_xy = [(49, 452), (57.3, 503.5), (103.3, 570.4), (118.6, 610.8), (152.4, 661.5)]+arc+[(240, 580), (241.5, 545.5), (206.5, 519.5), (190, 499), (153.6, 443.3), (120, 420), (60, 420)]
    ch2 = poly2d(ch_xy); n1 = np.array([-.999, .046]); n2 = np.array([-.9990, .0448])
    def ch_face(x, y):                                                                          # flat front part, narrow strip, rear part turned back (two ridges)
        d2 = (x-163.0)*n2[0]+(y-570)*n2[1]; d1 = (x-148.6)*n1[0]+(y-575)*n1[1]
        return 181-.10*np.maximum(d2, 0)-.17*np.maximum(d1, 0)
    def chain(x, y, z):
        a, b = ch2(x, y), z-ch_face(x, y); r = 3.0
        return np.maximum(np.minimum(np.maximum(a, b)+r, 0)+np.sqrt(np.maximum(a+r, 0)**2+np.maximum(b+r, 0)**2)-r, 138-z)
    case_r = chain
    sd = np.array([.777, -.629]); sn = np.array([.629, .777])                                     # strap direction and the side of the arcs
    up_side = lambda x, y, z: -((x-CH_BULGE[0])*sn[0]+(y-CH_BULGE[1])*sn[1])+5
    cb = CH_BULGE
    for r0, r1, h in ((23.5, 31.5, 185.2), (36.0, 41.4, 183.2)):                                  # concentric steps above the strap
        ringb = cut(cyl((cb[0], cb[1], 170), (cb[0], cb[1], h), r1, edge=1.6), cyl((cb[0], cb[1], 170), (cb[0], cb[1], 200), r0), k=1.2)
        case_r = union(case_r, loc(inter(ringb, up_side), (cb[0]-44, cb[1]-44, 170), (cb[0]+44, cb[1]+44, 190)), k=1)
    strap = union(rib([(154.5, 658), tuple(cb-sd*8)], 165, 185.5, 12.5, edge=1.8), rib([tuple(cb+sd*8), (247, 581.5)], 165, 185.5, 12.5, edge=1.8), cyl((cb[0], cb[1], 165), (cb[0], cb[1], 185.8), 20.3, edge=1.8), k=5)
    case_r = union(case_r, inter(strap, lambda x, y, z: ch2(x, y)+.6), k=1.2)
    pg = CH_PLUG                                                                                  # screw plug: collar, countersunk seat, three short ribs
    plug = union(cyl((pg[0], pg[1], 170), (pg[0], pg[1], 185.2), 13.6, edge=2), *[rib([tuple(pg+np.array(u)*10), tuple(pg+np.array(u)*21.5)], 170, 183.6, 2.6, edge=1) for u in ((-.45, .89), (-.61, -.79), (.96, -.28))], k=1.2)
    case_r = union(case_r, loc(plug, (pg[0]-26, pg[1]-26, 170), (pg[0]+26, pg[1]+26, 187)), k=1.2)
    case_r = cut(case_r, loc(union(cyl((pg[0], pg[1], 182.5), (pg[0], pg[1], 190), 8, 9.5), cyl((pg[0], pg[1], 178), (pg[0], pg[1], 190), 3)), (pg[0]-10, pg[1]-10, 178), (pg[0]+10, pg[1]+10, 190)), k=.6)
    for (hx, hy), (lx, ly) in CH_BOSS.values():
        case_r = union(case_r, loc(capsule((hx, hy, 183.0), (lx, ly, 180.0), 5.7), (lx-8, ly-8, 170), (hx+8, hy+8, 190)), k=2.2)
        q = np.r_[hx, hy, 183.0]; case_r = cut(case_r, loc(inter(cyl(q-A3*1.0, q+A3*12, 7.4), lambda x, y, z: 179.6-z), q-16, q+16), k=.8)       # seat of the bolt head
    for a, b in (((110.3, 542.5), (64.3, 481.2)), ((128.4, 509.1), (99.2, 464.4))):               # shallow webs on the rear part
        case_r = union(case_r, loc(inter(rib([a, b], 150, 200, 3.0, edge=0), offset(chain, 1.5)), (min(a[0], b[0])-4, min(a[1], b[1])-4, 150), (max(a[0], b[0])+4, max(a[1], b[1])+4, 186), 6), k=2.5)
    jp = lambda x, y: (x-C[0])*A[0]+(y-C[1])*A[1]-CH_JOINT                                        # head gasket: fine double groove across the case
    case_r = cut(case_r, lambda x, y, z: np.maximum(np.abs(np.abs(jp(x, y))-1.7)-.35, -(chain(x, y, z)+.5)), k=.3)
    cast('cam_chain_case', case_r, (40, 412, 134), (256, 676, 192), 'casting', h=0.7, tris=60000)
    for nm, ((hx, hy), _) in CH_BOSS.items(): bolt(f'head_bolt.{nm}', np.r_[hx, hy, 183.0]-A3*1.0, A3, 7)
    K.lathe('chain_case_plug', [(0, 184.2), (3.2, 184.2), (3.6, 185), (5.6, 185), (6.4, 184.3), (6.4, 180), (0, 180)], (pg[0], pg[1], 0), (0, 0, 1), 'casting', G, sides=32)

    # ============================================== head cover =====================================================
    cv2 = rp([(S_IN+2, HEAD_TOP), (S_EX-4, HEAD_TOP), (S_EX-12, COVER_TOP), (S_IN+12, COVER_TOP)], [3, 3, 12, 12])
    cover = prism(cv2, -150, 168, edge=7, plane=cyl_plane())
    for z in ZC:
        cover = union(cover, lcyl(cf(COVER_TOP-6, -8, z), cf(COVER_TOP+6, -8, z), 23, edge=3), k=5)          # plug-coil towers
    cover = union(cover, prism([(S_EX-14, COVER_TOP-8), (S_EX-6, COVER_TOP-8), (S_EX-6, COVER_TOP-1), (S_EX-14, COVER_TOP-1)], -140, 150, edge=1.5, plane=cyl_plane()), k=3)
    cover = inter(cover, lambda x, y, z: z-(157.5+np.clip((680-y)*0.5, 0, 60)), k=2)      # frame_R inner face z ~160, y 686-696
    cast('head_cover', cover, (150, 570, -158), (318, 722, 178), 'cover', h=0.9, tris=40000)
    for i, z in enumerate(ZC):                                                                    # plug-top coils (FIA front photo)
        top = cf(COVER_TOP+6, -8, z)
        K.lathe(f'coil.{i}', [(0, 0), (19, 0), (19.5, 3), (17, 12), (15, 22), (0, 23)], top, A3, 'satin', G, sides=40)
        c0 = top+A3*14
        K.cast(f'coil_plug.{i}', box(c0-B3*12, (16, 18, 20), edge=2.5, R=np.array([A3, B3, [0, 0, 1]])), c0-32, c0+32, 'satin', G, h=0.6, tris=4000)
    for i, (t, s, z) in enumerate([(COVER_TOP, 40, -120), (COVER_TOP, 40, 0), (COVER_TOP, 40, 120), (COVER_TOP, -50, -120), (COVER_TOP, -50, 120)]):
        bolt(f'head_cover_bolt.{i}', cf(t-3, s, z), A3, 6)

    # ============================ clutch cover: cone, flat disc with swept crease, release-shaft housing (right) ========
    cc = CLUTCH_C
    # conical flank from the cloud: z 236 at r 62, 220 at r 72, 204 at r 80; silhouette r 88 (frame 5); disc r 45.5 at z 255 (crease end triangulated z 256.8)
    cone = lambda r: np.interp(r, [0, 44.6, 50, 62, 72, 82, 88], [256.2, 254.8, 250.5, 236, 221, 205, 193])
    dome = lathe(rp([(0, 130), (88.4, 130), (88.4, 193), (82, 205), (72, 221), (62, 236), (50, 250.5), (44.6, 254.8), (0, 256.2)],
                            [0, 0, 5, 8, 10, 10, 4, 1.2, 0]), (cc[0]+1.5, cc[1]-1, 0), (0, 0, 1))
    flange = lambda x, y, z: np.maximum(np.maximum(np.hypot(x-cc[0], y-cc[1])-98.5, 130-z), (z-(183.0+.236*x))*.97)       # tilted like the seven bolt seats
    CR = spline([(-17.3, 518), (-26.8, 499.3), (-36, 482), (-46.1, 466.1), (-53.3, 453.1), (-59, 440.2), (-62.5, 427.2), (-63.9, 405.5), (-64.5, 380)], 3)       # swept crease, frame 5 at z 256
    cry, crx = CR[::-1, 1], CR[::-1, 0]; crease_x = lambda y: np.interp(y, cry, crx)
    dcr = lambda x, y: (x-crease_x(y))*.87                                                       # distance to the crease, + = front part
    dome = inter(dome, lambda x, y, z: (z-(256.3-.115*np.maximum(dcr(x, y), 0)-.02*np.maximum(-dcr(x, y), 0)))*.95, k=.6)     # the front part of the disc falls away
    clutch = cut(dome, loc(lambda x, y, z: np.maximum(np.abs(dcr(x, y))-.55, 254.6-.115*np.maximum(dcr(x, y), 0)-z), (-66, 404, 240), (-14, 520, 262), 8), k=.4)
    # release-shaft housing: wedge that leaves the disc edge towards the upper front, ends in a round boss (2, 5, 8: 0.9-1.7 px)
    w0, w1 = np.array([4.0, 494.5, 226.0]), np.array([49.5, 510.5, 243.5]); wd = (w1-w0)/np.linalg.norm(w1-w0)
    wedge = union(hull([(-17.5, 473.5, 248), (-24, 505, 244), (-12, 520, 232), (14, 512, 246), (40, 519, 253), (44, 499, 249), (6, 477, 240), (-10, 470, 236), (-20, 480, 205), (20, 505, 205), (34, 497, 226)], k=1.5),
                  cyl(w0-wd*14, w1, 12.6, edge=1.8), k=4)
    clutch = union(clutch, loc(wedge, (-30, 462, 196), (62, 528, 260)), k=3)
    clutch = cut(clutch, loc(cyl(w1-wd*3, w1+wd*9, 8.2, edge=0), w1-14, w1+14), k=.8)
    # facet at the lower rear and the bar below the disc (frame 5: 1420-1555, 780-960 of the enlarged crop; depth est. from 2 and 8)
    sc_ = poly2d([(-117, 424), (-108.2, 408.5), (-93.8, 399.3), (-82.2, 394.1), (-77.9, 388.3), (-77.9, 402), (-79, 411), (-96, 420), (-106, 434)]); rc = lambda x, y: np.hypot(x-cc[0]-1.5, y-cc[1]+1)
    clutch = cut(clutch, loc(lambda x, y, z: np.maximum(sc_(x, y), (cone(rc(x, y))-3.6*smooth01((rc(x, y)-46)/14)-z)*.6), (-120, 384, 200), (-74, 438, 262), 8), k=1.6)
    clutch = union(clutch, loc(inter(rib([(-71.5, 409), (-71.5, 369.5)], 190, 262, 7.5, edge=0), offset(dome, 1.4)), (-77, 366, 190), (-66, 412, 262), 6), k=1.4)
    clutch = union(clutch, flange, k=1.5)
    for nm, p in R_CLUTCH.items():                                                              # bolt bosses down to the tilted flange
        q = seat(p, (0, 0, 1), 4.5); clutch = union(clutch, lcyl((q[0], q[1], 130), q, 8, edge=1.5), k=4)
    wall = lambda x, y, z: (np.minimum(182, 182+0.22*(x+20))-2)-z                             # crankcase right wall (see crankcase)
    for nm in ('c2', 'c3', 'c4'):                                                              # bolts seat below the flank: scallops
        q = seat(R_CLUTCH[nm], (0, 0, 1)); clutch = cut(clutch, lcyl(q, q+np.r_[0, 0, 60], 8.2), k=1.2)
    clutch = inter(clutch, wall)
    cast('clutch_cover', clutch, (-175, 345, 140), (66, 565, 264), 'cover', h=0.75, tris=70000)
    K.lathe('clutch_shaft_cap', [(0, -2.6), (8, -2.6), (8, 2), (6.5, 3.2), (0, 3.6)], w1, wd, 'satin', G, sides=36)
    # lower cover: oil pump / filler housing in the crankcase tone, rim bead, raised neck round the filler cap; its face tilts like the bolts (z = 187.5 + 0.236 x)
    lowf = lambda x, y, z: z-(194.0+0.236*x+0.044*(y-330)); lo2 = LOW2
    lower = inter(lambda x, y, z: np.maximum(np.maximum(lo2(x, y), 120-z), z-240), lambda x, y, z: (lowf(x, y, z)+(8.0-.044*(y-330))*smooth01((lo2(x, y)+7.6)/3.2))*.55, k=1.2)
    bead = lambda x, y, z: np.maximum(np.maximum(np.abs(lo2(x, y)+10.2)-1.8, lowf(x, y, z)-1.8), 140-z)            # bead round the raised field
    lower = union(lower, loc(inter(bead, lambda x, y, z: y-366), (-136, 266, 140), (16, 368, 214), 6), k=1.4)
    neck = poly2d(rp([(-54, 372), (-18, 372), (-14.3, 330), (-17.2, 296), (-72.4, 294.6), (-57.8, 324.2)], 3))
    lower = union(lower, loc(lambda x, y, z: np.maximum(np.maximum(neck(x, y), lowf(x, y, z)-(5.5-.10*np.maximum(320-y, 0))), 150-z), (-74, 292, 150), (-12, 374, 220), 6), k=1.6)
    for nm, p in R_LOWER.items():
        q = seat(p, (0, 0, 1), 4.5); lower = union(lower, lcyl((q[0], q[1], 140), q, 8, edge=1.5), k=3)
    lower = cut(lower, loc(cyl((-36.9, 336.5, 187), (-36.9, 336.5, 230), 17.2), (-56, 317, 187), (-18, 356, 222)), k=1.2)        # recess of the filler cap
    lower = inter(lower, wall)
    lower = inter(lower, lambda x, y, z: z-(146.0+6.0*np.maximum(0, x+149)), k=2)   # rear end behind chassis.frame_R (inner face z 147-148 at x -152)
    cast('clutch_cover_lower', lower, (-162, 262, 128), (22, 386, 212), 'casting', h=0.75, tris=36000)
    for nm, p in {**R_CLUTCH, **R_LOWER}.items(): bolt(f'clutch_bolt.{nm}', seat(p, (0, 0, 1)), (0, 0, 1))
    q = seat(R_CLUTCH['c1'], (0, 0, 1)); K.rod('clutch_boss.c1', (q[0], q[1], 146), (q[0], q[1], q[2]+.2), 7.6, 'casting', G, edge=1, sides=24)          # boss of the upper cover screw next to the flange
    K.lathe('oil_filler_cap', [(0, 184), (15.4, 184), (15.6, 193), (14.6, 194.4), (0, 194.8)], (-36.9, 336.5, 0), (0, 0, 1), 'satin', G, sides=48)
    K.cast('oil_filler_grip', box((-36.9, 336.5, 198), (7.5, 24, 9), edge=2.4), (-46, 320, 190), (-28, 353, 206), 'satin', G, h=0.5, tris=3000)
    K.mount('clutch_cover_centre', 'engineCover', (-64.8, 454.3, 256.0), axis=(0, 0, 1), part='clutch_cover', note='centre of the disc, frame 5 pick 970,695')

    # =========================================== pickup cover 'YAMAHA' (right) =====================================
    pk = np.array([v[:2] for v in R_PICKUP.values()])                                          # outline and rim bead read in frame 5 at z 192
    hub = PICKUP_C
    def pick(x, y, z):
        d = PK2(x, y); top = 191.5+3.0*smooth01((3.8-np.abs(d+4.8))/2.2); a, b, m = d, (z-top)*.6, 1.6            # plate with a rim bead 5 mm wide
        return np.maximum(np.minimum(np.maximum(a, b)+m, 0)+np.sqrt(np.maximum(a+m, 0)**2+np.maximum(b+m, 0)**2)-m, 150-z)
    pick = union(pick, lathe(rp([(0, 150), (41.5, 150), (40.8, 200), (37, 206.5), (27.8, 206.8), (27, 213.6), (25.4, 214.5), (0, 214.5)], [0, 0, 3, 1.5, 1, .8, .6, 0]), (hub[0], hub[1], 0), (0, 0, 1)), k=2.5)
    pkf = pick
    for nm in ('p1', 'p2', 'p4', 'p5', 'p6'):                                                    # webs from the hub to the bosses
        p = np.array(R_PICKUP[nm][:2]); u = (p-hub)/np.linalg.norm(p-hub); pkf = union(pkf, lrib([tuple(hub+u*34), tuple(p)], 150, 195.0, 4.6, edge=1.4), k=1.6)
    for p in pk: pkf = union(pkf, lcyl((p[0], p[1], 150), (p[0], p[1], 192.6), 8.2, edge=1.5), k=2.5)
    pkf = inter(pkf, wall)
    cast('pickup_cover', pkf, (0, 315, 150), (182, 476, 218), 'casting', h=0.6, tris=45000)
    for nm, p in R_PICKUP.items(): bolt(f'pickup_bolt.{nm}', seat(p, (0, 0, 1)), (0, 0, 1))
    K.text('pickup_logo', 'YAMAHA', 7.4, ((PICKUP_C[0], PICKUP_C[1], 230), (1, 0, 0), (0, 1, 0)), ['pickup_cover'], 'casting', G, height=0.8, spacing=1.05, weight=0.02)
    # sight glass (2, 5: z 116, 0.6 px) in the recessed wall, oil pressure switch standing out to z 189 with its cable, plug
    K.lathe('sight_glass_ring', [(9, 94), (13.5, 94), (13.5, 114), (12.5, 115.6), (9.4, 115.6), (9, 114)], (64.5, 288, 0), (0, 0, 1), 'casting', G, sides=40, closed=True)
    K.lathe('sight_glass', [(0, 113.4), (9.2, 113.4), (9.2, 114.4), (5, 115.2), (0, 115.4)], (64.5, 288, 0), (0, 0, 1), 'oil', G, sides=40)
    K.lathe('oil_pressure_switch', [(0, 94), (11, 94), (11, 128), (8.5, 130), (8.5, 168), (10.5, 169), (10.5, 184), (8.5, 188), (0, 188.8)], (44.2, 313, 0), (0, 0, 1), 'satin', G, sides=36)
    bolt('oil_gallery_plug', (41.0, 291.6, 96.0), (0, 0, 1), 10, 'hex')                      # x,y frame 5 pick; z on the recessed wall (est.)

    # ================================ alternator cover (left): cone with cap, block, windows, triangle panel ================
    # corners triangulated in 20, 23, 26 (mostly < 1.5 px), outlines read in frame 23
    gc = np.array([47.3, 390.0]); ang = lambda x, y: np.degrees(np.arctan2(y-gc[1], x-gc[0])); rg = lambda x, y: np.hypot(x-gc[0], y-gc[1]); o3 = (gc[0], gc[1], 0)
    gfl = poly2d(rp(GEN_FL, 4)); r_ = 3.0
    def gen_flange(x, y, z):
        a, b = gfl(x, y), -176-z; return np.maximum(np.minimum(np.maximum(a, b)+r_, 0)+np.sqrt(np.maximum(a+r_, 0)**2+np.maximum(b+r_, 0)**2)-r_, z+130)
    bot = [tuple(gc+79.5*np.array([np.cos(a), np.sin(a)])) for a in np.deg2rad(np.arange(138, 88, -7))]
    pan = poly2d(rp(GEN_PAN+bot+[(47, 470), (55, 489)], 4))
    gen = cut(gen_flange, lambda x, y, z: np.maximum(pan(x, y), z+169.5), k=1.6)
    cn = [(0, -130), (73.5, -130), (73, -200), (69.2, -203), (68.4, -217), (65.5, -225), (61, -230.2), (41, -236.8), (29.2, -240), (28.2, -241.6), (0, -241.6)]
    gen = union(gen, lathe(rp(cn, [0, 0, 1.5, 1, 4, 5, 3, 0, .8, .6, 0]), o3, (0, 0, 1)), k=1.5)
    # sector 43-81 deg: the cone runs out to r 72 at z -233 and breaks into a steep facet up to the flange (block)
    hp = lambda a: (lambda x, y, z, c=np.cos(np.deg2rad(a)), q=np.sin(np.deg2rad(a)): c*(y-gc[1])-q*(x-gc[0]))
    sect = inter(lathe([(0, -150), (71.5, -150), (71.5, -232.8), (29, -240), (0, -240)], o3, (0, 0, 1)), lambda x, y, z: -hp(43)(x, y, z), hp(81), k=.8)
    block = hull([(93.1, 445.4, -233.2), (77, 456, -233), (59, 460, -232.6), (71, 489.3, -181.8), (60.5, 488, -182.5), (112.3, 462.9, -203.8), (113.5, 441, -200), (104, 424, -204), (113.5, 441, -150), (112.3, 463, -150), (71, 490, -150), (56, 487, -150),
                  (46, 464, -186), (46, 460, -150), (64, 446, -231), (92, 430, -222), (100, 422, -150)], k=1.4)
    gen = union(gen, sect, k=1); gen = union(gen, loc(block, (44, 420, -236), (116, 492, -148)), k=1)
    for a0, a1 in ((84.5, 108.5), (113.5, 145.5), (150.5, 169.5)):                                   # recessed windows between the ribs
        win = lambda x, y, z, a0=a0, a1=a1: np.maximum(np.maximum(np.maximum(44.8-rg(x, y), rg(x, y)-64.3), np.maximum(-hp(a0)(x, y, z), hp(a1)(x, y, z))), (z+(233.4-.37*(rg(x, y)-44.8)-7.5))*.94)
        gen = cut(gen, loc(win, (gc[0]-66, gc[1], -245), (gc[0]+12, gc[1]+66, -205), 8), k=1.1)
    for a in (111, 148):                                                                             # the two ribs stand slightly proud
        u = np.array([np.cos(np.deg2rad(a)), np.sin(np.deg2rad(a))]); gen = union(gen, loc(inter(rib([tuple(gc+u*43), tuple(gc+u*66)], -242, -200, 3.4, edge=0), lambda x, y, z: -(z+(238.0-.24*(rg(x, y)-41)))), np.r_[np.minimum(gc+u*43, gc+u*66)-4, -243], np.r_[np.maximum(gc+u*43, gc+u*66)+4, -200], 6), k=1)
    panel_ribs = union(rib([(44.4, 508), (41.4, 466)], -177.8, -140, 5, edge=1.6), rib([(10.7, 499), (29.6, 464)], -179.5, -140, 7.5, edge=1.8), k=1)
    gen = union(gen, loc(panel_ribs, (4, 462, -182), (50, 512, -140)), k=1.6)
    gen = union(gen, loc(inter(ring((gc[0], gc[1], -173), (0, 0, 1), 78, 5, 14, edge=1.6), lambda x, y, z: -hp(86)(x, y, z), hp(141)), (-20, 430, -182), (60, 474, -164)), k=1.5)      # bead under the panel
    for nm, p in L_GEN.items():
        q = seat(p, (0, 0, -1)); gen = union(gen, lcyl((q[0], q[1], -150), q, 8, edge=1.5), k=2.5)
    q = seat(L_GEN_FACE, (0, 0, -1)); gen = cut(union(gen, lcyl((q[0], q[1], -200), q, 8.5, edge=1.2), k=2), lcyl(q, q-np.r_[0, 0, 40], 8.6), k=1)
    gen = cut(gen, cut(cyl((*gc, -260), (*gc, -239.4), 27.4), cyl((*gc, -262), (*gc, -200), 25.4)), k=.3)              # dark joint round the screwed cap
    gen = cut(gen, prism(round_poly([tuple(gc+np.array([np.cos(a), np.sin(a)])*7.6) for a in np.arange(6)*np.pi/3+np.pi/6], .8), -260, -238.2, edge=0), k=.3)    # hexagon socket of the cap
    gen = inter(gen, lambda x, y, z: z+132)
    cast('alternator_cover', gen, (-40, 288, -246), (126, 546, -128), 'casting', h=0.7, tris=80000)
    for nm, p in L_GEN.items(): bolt(f'alternator_bolt.{nm}', seat(p, (0, 0, -1)), (0, 0, -1))
    bolt('alternator_bolt.g8', seat(L_GEN_FACE, (0, 0, -1)), (0, 0, -1))
    K.mount('alternator_cover_centre', 'engineCover', (47.3, 390.0, -241.6), axis=(0, 0, -1), part='alternator_cover', note='cap centre, triangulated in 20, 23, 26 (0.16 px)')

    # ========================================= water pump with inlet stub (left front) ===============================
    pc = PUMP_C
    pfl = poly2d(rp(PUMP_FL, 5)); pump = lambda x, y, z: np.maximum(np.maximum(pfl(x, y), z+150), -(z+188+.10*(x-150)))
    pump = inter(pump, lambda x, y, z: (pfl(x, y)-(z+186+.10*(x-150)))*.7, k=1.5)
    pump = union(pump, sphere_cap(pc, 34, -203, -180), k=9)                                  # volute dome behind the elbow
    pump = union(pump, prism([tuple(np.array([139.0, 489.5])+17.4*np.array([np.cos(a), np.sin(a)])) for a in np.linspace(np.pi, 0, 13)]+[tuple(np.array([136.8, 436])+17.4*np.array([np.cos(a), np.sin(a)])) for a in np.linspace(0, -np.pi, 13)], -194, -150, edge=2.5), k=3)
    pump = union(pump, prism([tuple(np.array([139.0, 489.5])+11.8*np.array([np.cos(a), np.sin(a)])) for a in np.linspace(np.pi, 0, 13)]+[tuple(np.array([136.8, 436])+11.8*np.array([np.cos(a), np.sin(a)])) for a in np.linspace(0, -np.pi, 13)], -199.5, -150, edge=3), k=1.5)       # rising channel with rounded top (frame 23)
    pump0 = pump
    for ang in (236, 262, 288, 314):                                                               # radial fins on the lower half (frame 23)
        u = np.array([np.cos(np.deg2rad(ang)), np.sin(np.deg2rad(ang))])
        pump = union(pump, loc(inter(rib([tuple(pc+u*26), tuple(pc+u*47)], -205, -176, 3.5, edge=1.2), offset(pump0, 2.5)), np.r_[np.minimum(pc+u*26, pc+u*47)-4, -206], np.r_[np.maximum(pc+u*26, pc+u*47)+4, -176], 5), k=1.5)
    for nm, p in L_PUMP.items():
        q = seat(p, (0, 0, -1)); pump = union(pump, lcyl((q[0], q[1], -176), q, 8, edge=1.5), k=3)
    for p in L_PUMP_MOUNT:                                                                      # mounting ears w4 / g10 (est. shape)
        q = seat(p, (0, 0, -1)); pump = union(pump, lcyl((q[0], q[1], -150), q, 8.5, edge=1.5), k=3)
    q = seat(L_PUMP['w5'], (0, 0, -1)); pump = cut(pump, lcyl(q, q-np.r_[0, 0, 30], 9.5), k=1.5)
    pi, pd = PUMP_IN[0], PUMP_IN[1]; inlet = union(tube(spline([(155, 424, -190), (161, 426, -204), (174, 431, -212), pi-pd*22], 6), 15.0), cyl(pi-pd*24, pi, PUMP_IN[2], edge=1), k=2)   # elbow + hose stub
    pump = union(pump, inlet, k=5)
    pump = cut(pump, tube([pi-pd*27, pi+pd*4], 10), k=0.8)
    for p in L_PUMP_MOUNT: q = seat(p, (0, 0, -1)); pump = cut(pump, lcyl(q, q-np.r_[0, 0, 40], 8.8), k=.8)          # the two mounting screws sit deeper than the flange (z -181)
    pump = union(pump, ring(pi-pd*6, pd, 14.3, 3, 2.5, edge=1), k=1)                    # hose bead
    cast('water_pump', pump, (86, 354, -242), (240, 528, -146), 'casting', h=0.7, tris=40000)
    for nm, p in L_PUMP.items(): bolt(f'pump_bolt.{nm}', seat(p, (0, 0, -1)), (0, 0, -1))
    for i, p in enumerate(L_PUMP_MOUNT): bolt(f'pump_mount_bolt.{i}', seat(p, (0, 0, -1)), (0, 0, -1))

    # ======================================== sprocket cover (left rear): black plastic, frame 23 at z -150 ===========
    sc = np.array([-96.8, 397.3])                                                             # disc centre, frame 23 pick 1051.7,730
    sp_xy = rp([(-60, 446), (-68, 463), (-81.5, 474.5), (-99.6, 474.5), (-108, 470), (-152.7, 482), (-165, 476), (-147, 449), (-117.5, 348.2), (-124, 328.6), (-99.7, 324), (-62, 333), (-56, 350)], [6, 6, 8, 8, 6, 6, 6, 14, 8, 8, 10, 12, 8])
    sp2 = poly2d(sp_xy); fold = lambda x, y: np.minimum(0, -(x+142-(y-449)*.29))                  # rear strip folds back
    spr = lambda x, y, z: np.maximum(np.maximum(sp2(x, y), z+128), -(z+150.5+.55*np.minimum(np.maximum(-(x+127-(y-398)*.29), 0), 30))*.88)
    spr = inter(spr, lambda x, y, z: sp2(x, y)-(z+150)*.6+1.6, k=.6)
    for r0, r1, a0, a1 in ((17.6, 19.4, 0, 360), (39.2, 41, 20, 72), (39.2, 41, 104, 168), (39.2, 41, 196, 250), (39.2, 41, 268, 316)):           # disc and arcs as fine grooves
        hx = lambda x, y, z, a0=a0, a1=a1, r0=r0, r1=r1: np.maximum(np.maximum(r0-np.hypot(x-sc[0], y-sc[1]), np.hypot(x-sc[0], y-sc[1])-r1), (np.abs((np.degrees(np.arctan2(y-sc[1], x-sc[0]))-(a0+a1)/2+180) % 360-180)-(a1-a0)/2)*.6)
        spr = cut(spr, loc(lambda x, y, z, hx=hx: np.maximum(hx(x, y, z), z+149.2), (sc[0]-43, sc[1]-43, -153), (sc[0]+43, sc[1]+43, -148), 6), k=.4)
    spr = cut(spr, loc(prism([(-99.5, 434.5), (-121.5, 437.5), (-111.5, 414), (-99.5, 417.5)], -156, -148.6, edge=0), (-124, 410, -156), (-96, 440, -148), 6), k=.5)
    for nm, p in L_SPROCKET.items():
        q = seat(p, (0, 0, -1)); spr = union(spr, lcyl((q[0], q[1], -128), q, 9, edge=1.5), k=2); spr = cut(spr, lcyl(q, q-np.r_[0, 0, 30], 8.4), k=1)
    spr = cut(spr, lcyl((SPROCKET[0], SPROCKET[1], -140), (SPROCKET[0], SPROCKET[1], -110), 30), k=2)   # inner recess for the sprocket nut
    cast('sprocket_cover', spr, (-184, 310, -172), (-46, 496, -118), 'trim', h=0.7, tris=25000)
    for nm, p in L_SPROCKET.items(): bolt(f'sprocket_bolt.{nm}', seat(p, (0, 0, -1)), (0, 0, -1))
    K.mount('front_sprocket', 'chain', SPROCKET, axis=(0, 0, -1), forward=(1, 0, 0), tol=30, part='sprocket_cover', size='countershaft',
            note='front sprocket centre on the countershaft (suspension.chain.sprocket_front); cover disc centre (-96.8, 397.3)')

    # ====================================== shift shaft and arm (left, upper rear) ==================================
    ss = np.array([-98.8, 510.3, -139.3])                                                       # frame 23 pick 1053,652
    K.rod('shift_shaft', ss+np.r_[0, 0, 12], ss-np.r_[0, 0, 8], 7, 'steel', G)
    K.plate('shift_arm', [round_poly([(-8, -9), (8, -9), (8, 40), (-8, 40)], [8, 8, 7, 7])], -133, -127, 'satin', G,
            plane=((ss[0], ss[1], 0), (np.cos(np.deg2rad(-75)), np.sin(np.deg2rad(-75)), 0), (np.cos(np.deg2rad(15)), np.sin(np.deg2rad(15)), 0)))
    bolt('shift_arm_bolt', ss-np.r_[0, 0, 6], (0, 0, -1), 6, 'socket')

    # =================== behind the clutch: starter end cap, dark box, bracket, cables; left: breather disc ==============
    K.lathe('starter_motor', [(0, 92), (23.5, 92), (23.5, 122), (21, 126), (12, 127), (0, 127)], (19.5, 520.5, 0), (0, 0, 1), 'casting', G, sides=48)             # end seen in frame 5 (1029, 645) r 16.5 px
    bolt('starter_bolt', (17, 526, 127), (0, 0, 1), 5)
    K.lathe('starter_cable_boot', [(0, 0), (6.5, 0), (7, 3), (5.5, 16), (4.4, 18), (0, 18)], (28.9, 536, 118), (0, 1, 0), 'hose', G, sides=24)
    K.plate('intake_box', [round_poly([(-39, 584), (24, 622), (47, 597), (43, 556), (8, 553.5)], [4, 6, 6, 6, 5], n=3)], -72, 72, 'satin', G, bevel=3.5)          # dark box between frame arch and head: right side frame 5, left side frame 23
    K.plate('intake_box_strip', [[(-41.5, 581), (-38.8, 584.2), (7.4, 551.4), (4.6, 548)]], -58, 58, 'alloy', G, bevel=.6)
    K.hose('cable.starter', [(28.9, 552, 118), (28.9, 562, 119), (24.3, 571, 119), (2.1, 584, 112), (-27.5, 599, 90)], 3.8, 'hose', G)
    for i, (dx, r) in enumerate(((0, 3.4), (-7, 2.6))): K.hose(f'cable.gap{i}', [(-52+dx, 600, 62), (-50.8+dx, 589.3, 61), (-48+dx, 570.7, 60), (-41+dx, 556, 58), (-30+dx, 548, 52)], r, 'hose', G)
    K.hose('cable.arch', [(61.5, 548.5, -172), (25.6, 548.2, -176), (-11.2, 545, -176), (-33.3, 534.5, -174), (-48, 519.5, -168), (-55, 508, -160)], 2.4, 'hose', G)                       # over the alternator cover, frame 23
    bc = np.array([-77.9, 527.0]); K.lathe('breather_disc', [(0, -127), (28, -127), (32, -124), (33.5, -119), (33.5, -86), (0, -86)], (*bc, 0), (0, 0, 1), 'trim', G, sides=64)          # est. function; shape frame 23 (1038, 638) r 24 px
    arcb = [tuple(bc+r*np.array([np.cos(a), np.sin(a)])) for r, aa in ((35.5, np.linspace(.55, 2.5, 15)), (42, np.linspace(2.5, .55, 15))) for a in aa]
    K.plate('breather_bracket', [arcb], -128, -108, 'casting', G, bevel=1.5); q = bc+41.5*np.array([np.cos(1.57), np.sin(1.57)])
    K.lathe('breather_bracket_eye', [(4, -129.5), (8, -129.5), (8.5, -128.5), (8.5, -107.4), (4, -107.4)], (*q, 0), (0, 0, 1), 'casting', G, sides=32, closed=True)

    # ================================ oil filter, oil cooler, thermostat (front, FIA front photo) =====================
    K.lathe('oil_filter', [(0, 0), (33, 0), (37, 4), (37.5, 60), (35, 66), (0, 67)], (111.5, 315, -66), (1, 0, 0), 'satin', G, sides=64)
    K.lathe('oil_filter_base', [(0, -10), (34, -10), (34, 0), (0, 0)], (111.5, 315, -66), (1, 0, 0), 'casting', G, sides=48)
    # plate cooler, leaning back (corners 34, 35: (127, 252, -15), (158, 302, -28), 0.4-0.9 px), two hose elbows with spring clips
    cu, cv = np.array([.527, .85, 0]), np.array([.85, -.527, 0]); c0 = np.array([157., 300, 24])-cv*17; Rc = np.array([cv, cu, [0, 0, 1]])
    cool = box(c0, (30, 100, 102), edge=9, R=Rc)
    for k in range(5): cool = union(cool, box(c0+cv*(15-5.5*k)-cv*0, (1.6, 103, 105), edge=.8, R=Rc), k=.6)      # stacked plates
    K.cast('oil_cooler', cool, (92, 238, -36), (206, 366, 84), 'alloy', G, h=0.7, tris=15000)
    K.cast('oil_cooler_base', box(c0-cv*22, (16, 62, 62), edge=5, R=Rc), (70, 258, -20), (160, 372, 70), 'casting', G, h=0.8, tris=6000)   # est.
    # two bright water pipes: out of the front face, forward, then round to the right and up into the rubber hoses of cooling.py (lower one tri 23/26, 0.5 px; upper one 23 mm further up the face)
    for i, a in enumerate((0., 22.8)):
        p = np.array([(150, 304, 7), (163, 296, 8), (174, 289.8, 11.5), (184, 287.5, 23), (190, 290, 39), (194.5, 298, 53), (198, 310, 67)], float)+cu*a; K.pipe(f'oil_cooler_pipe.{i}', p, 6.2, 'silver', G, smooth=8, sides=28)
        K.lathe(f'oil_cooler_collar.{i}', [(6.0, -2), (10.5, -2), (10.5, 1.5), (9.5, 2.5), (6.0, 2.5)], np.array([153.6, 301.8, 7.2])+cu*a, cv, 'alloy', G, sides=32, closed=True)
    # black cover in front of the cooler, right side only (corners triangulated in 2, 5, 34, 35: 0.2-2.7 px)
    CV = np.array([(250.4, 406.9, 77.4), (193, 403.2, 99.1), (262, 354, 152), (256, 321, 92), (207.4, 270.1, 84.3), (207.3, 288, 155), (180.3, 260.7, 126.1), (123.2, 263.1, 154.2), (87, 309.5, 178.8), (174, 316, 181), (150, 392, 130)], float)
    cm = CV.mean(0); inn = [cm+(p-cm)*(1-3.2/np.linalg.norm(p-cm)) for p in CV]; back = np.array([-70., 6, -52])
    cov = cut(hull(CV, k=2.5), hull(inn+[p+back for p in inn], k=2), k=.6)
    for t in (0, 13): cov = cut(cov, capsule((236-t*.3, 334, 158-t*1.2), (212-t*.3, 298, 160-t*1.2), 3.0), k=1)          # two louvre slots
    K.cast('oil_cooler_cover', cov, (70, 246, 60), (276, 420, 194), 'trim', G, h=0.9, tris=16000)
    bolt('oil_cooler_cover_screw', (216, 283.8, 104.5), cv, 6, 'button', 'dark_steel')

    p0, d0, r0 = THERMO_OUT; th = p0-d0*34                                                    # housing on the block front, outlet as interface
    K.cast('thermostat_housing', union(box(th, (44, 40, 40), edge=8), cyl(th, p0, r0, edge=1.5), ring(p0-d0*6, d0, r0+0.6, 2, 2.5, edge=0.8), k=5),
           th-36, np.maximum(th, p0)+36, 'alloy', G, h=0.6, tris=12000)

    # ===================== throttle bodies, injectors, tensioner (intake side, mostly hidden under tank) =================
    for i, z in enumerate(ZC):
        a = cf(242, S_IN+6, z)+dirn(0.5, -0.87)*22; d = np.r_[-0.38, 0.925, 0]
        K.lathe(f'throttle_body.{i}', [(0, 0), (29, 0), (29, 6), (26, 8), (26, 58), (29, 60), (29, 68), (0, 68)], a, d, 'alloy', G, sides=40)
        K.rod(f'injector.{i}', a+d*30-B3*24, a+d*44-B3*52, 7, 'satin', G, fine=True)
    # cam chain tensioner on the rear face of the chain case (frame 5: 1066-1100, 580-608): flange 40 mm along A, bright body to the upper rear
    tc = np.array([99.0, 594.5, 164.0]); Rt = np.array([A3, B3, [0, 0, 1]]); k3 = np.array([0., 0, 1])
    K.cast('cam_chain_tensioner', cut(union(box(tc-B3*5, (39, 10, 25), edge=3, R=Rt), cyl(tc-B3*8-A3*5, tc-B3*29-A3*5, 11.4, 10.6, edge=1.8), box(tc-B3*13+A3*13, (13, 13, 18), edge=2.5, R=Rt), k=2), cyl(tc-B3*26-A3*5, tc-B3*40-A3*5, 5.2), k=.6),
           tc-46, tc+46, 'machined', G, h=0.5, tris=12000)
    K.cast('cam_chain_tensioner_seat', hull([tc+A3*a+B3*b+k3*c for a, b, c in ((19, 0, 12), (-19, 0, 12), (19, 0, -12), (-19, 0, -12), (6, 24, 13), (-17, 20, 13), (6, 24, -12), (-17, 20, -12))], k=1.5), tc-46, tc+46, 'casting', G, h=0.6, tris=5000)
    bolt('tensioner_bolt.a', tc-B3*10-A3*14.5+k3*8.5, -B3, 6); bolt('tensioner_bolt.b', tc-B3*19.5+A3*13, -B3, 6)
    for nm, p in HEAD_BOLTS.items(): bolt(f'head_bolt.{nm}', np.asarray(p)-A3*3, A3, 7)
    for i, (t0, t1, s_, r) in enumerate(((150, 232, -82, 7), (158, 232, -95.5, 6))): K.rod(f'intake_tube.{i}', cf(t0, s_, -132), cf(t1, s_, -132), r, 'satin', G, edge=1.5, sides=24)

    # ================================ wiring: harness strands, sensor cables, connectors ============================
    K.hose('harness.top', [(-60, 600, 20), (20, 640, 40), (120, 680, 40), (220, 700, 30)], 9, 'hose', G, ribs=3.2, depth=0.7)   # corrugated sleeve over the head
    K.hose('cable.pickup', [(44.2, 313, 189), (52, 312, 194), (68, 315, 190), (96.6, 318.5, 187), (128.7, 330, 192), (178.1, 347, 192), (217.7, 366, 186), (250, 380, 170)], 2.6, 'hose', G)             # frame 5 1045-1200, 740-790
    for i, (p, d) in enumerate([((61.5, 541, -172), (0, 1, 0)),]):
        K.rod(f'grommet.{i}', p, np.asarray(p)+np.asarray(d)*8, 5.5, 'hose', G, sides=20)
