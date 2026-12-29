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
PUMP_IN = (np.array([212.0, 451.0, -213.0]), np.array([1.0, 0.0, 0.0]), 13.5)     # stub end, axis, outer radius (clamp frame 23 845,693 -> y 453)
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
             g5=(10.4, 306.1, -180.7), g6=(75.7, 304.6, -179.8), g7=(126.5, 343.9, -180.6), g9=(93.0, 490.8, -181.3))  # frame 23
L_GEN_FACE = (109.8, 388.1, -232.9)                                                                # g8: screw on the dome
L_PUMP = dict(w1=(111.7, 503.2, -195.9), w2=(161.0, 475.6, -195.2), w3=(191.3, 465.7, -199.4), w5=(113.1, 439.5, -198.1),
              w6=(155.2, 383.0, -199.4))
L_PUMP_MOUNT = [(207.7, 463.1, -180.4), (186.0, 371.6, -181.2)]                                    # w4, g10
L_SPROCKET = dict(s1=(-90.1, 463.8, -141.9), s2=(-79.9, 326.3, -138.8))
L_PAN = [(41.1, 252.8, -151.9), (-5.5, 253.7, -144.1)]
HEAD_BOLTS = dict(r1=(147.9, 559.6, 192.0), r2=(194.3, 523.3, 191.8), l1=(147.0, 559.6, -162.0), l2=(190.6, 526.2, -163.0))
CLUTCH_C = np.array([-66.0, 455.0])            # clutch cover dome / insert disc centre, frame 5 cs (-64.8, 454.3, 252)
PICKUP_C = np.array([88.0, 404.0])             # 'YAMAHA' disc, photo ortho + frame 5 pick (88.3, 403, 216.6)
PUMP_C = np.array([152.0, 428.0])              # water pump cover centre (circle through w2, w5, w6)

FL_PTS = [(-46, -10), (-46, 10), (-24, 29), (24, 29), (46, 10), (46, -10), (24, -29), (-24, -29)]   # header flange plate
FL_R = [10, 10, 14, 14, 10, 10, 14, 14]                                                                 # (same in exhaust.py)
SW_PIVOT = np.array([-188.5, 396.5])          # swingarm pivot axis (suspension.py, measured)
HANGER_NOTCH = box((-124, 236, 152), (68, 68, 100), edge=6)    # room for exhaust.hanger_tab (z 107-110) up to the bracket bolt
SPROCKET = np.array([-93.5, 396.0, -113.0])   # front sprocket centre (suspension.chain.sprocket_front: x -139.8..-47.2, y 349.7..442.3, z -117..-103)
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
def lcyl(a, b, r, r2=None, edge=0):
    a, b = np.asarray(a, float), np.asarray(b, float); e = max(r, r2 or 0)
    return loc(cyl(a, b, r, r2, edge=edge), np.minimum(a, b)-e, np.maximum(a, b)+e)
def lrib(path, h0, h1, w, edge=1):
    p = np.asarray(path, float); return loc(rib(p, h0, h1, w, edge), np.r_[p.min(0)-w, min(h0, h1)], np.r_[p.max(0)+w, max(h0, h1)])

def build(K):
    cast = lambda name, f, lo, hi, mat, h=0.9, tris=40000, **kw: K.cast(name, f, lo, hi, mat, G, h=h, tris=tris, **kw)
    bolt = lambda name, p, n, d=6, kind='flange', mat='steel', **kw: K.bolt(name, p, n, d, kind, mat, G, **kw)

    # =========================================== crankcase (upper + lower half) ======================================
    # side outline, frames 5/23 + section cuts y=320/400/454 (front of lower case x~130 behind filter, rear x~-200)
    case_xy = rp([(-182, 262), (-188, 340), (-190, 470), (-184, 528), (-160, 544), (-40, 550), (40, 538),
                          (cf(108, S_IN)[0], cf(108, S_IN)[1]), (cf(100, S_EX+4)[0], cf(100, S_EX+4)[1]),
                          (170, 405), (140, 384), (128, 340), (128, 280), (118, 255), (-150, 250), (-186, 254)],
                         [14, 20, 20, 18, 16, 30, 30, 10, 10, 14, 10, 8, 12, 10, 12, 12])
    case = prism(case_xy, -176, 182, edge=6)
    case = cut(case, lambda x, y, z: np.minimum(182, 182+0.22*(x+20))-z, k=6)                 # right wall recedes behind the clutch (bolt depths)
    case = cut(case, lambda x, y, z: np.where(x < -50, z+138, z+176), k=4)      # narrow left rear (sprocket)
    # parting line ridge (upper/lower case), through the crank and the gearbox shafts
    seam = prism([(-200, 389), (170, 389), (170, 394), (-200, 394)], -178, 184, edge=1)
    case = union(case, loc(inter(seam, offset(case, 1.2)), (-200, 389, -178), (170, 394, 184), 6), k=0.8)
    # crankcase breather / starter bay on top behind the cylinders, est. from the FIA rear photo
    case = union(case, box((-40, 548, -70), (120, 24, 150), edge=8), k=10)
    # swingarm pivot tube (-188.5, 396.5, measured) passes behind the case: relief R 34 = tube R 31.5 (suspension) + gap
    case = cut(case, cyl((SW_PIVOT[0], SW_PIVOT[1], -200), (SW_PIVOT[0], SW_PIVOT[1], 200), 34.0), k=6)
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
    for p in (R_CLUTCH['c2'],):                                                                 # bolt c2 seats below the old wall
        q = seat(p, (0, 0, 1)); case = cut(case, lcyl(q, q+np.r_[0, 0, 40], 9.5), k=1.5)
    cast('crankcase', case, (-212, 244, -186), (214, 600, 192), 'casting', h=1.1, tris=70000)

    # ================================================ oil pan ======================================================
    # shallow pan over the whole case (floor y 241: exhaust box / catalyst top y 238 below) plus a deep sump on the LEFT
    # front: cloud sections x 20-70 / y 160-225 (left face z -86 at y 150 -> -150 at y 210, bottom y ~150, front face x ~102),
    # frame 23 (ribbed sump u 915-1000 -> x 103..-22, bottom v 893), FIA front photo (sump z +20..-130, drain plug z -43).
    # The right sump wall (z -6 bottom .. +20 top) is hidden behind the catalyst everywhere: est. from the FIA photo.
    pan_xy = rp([(-165, 252), (182, 252), (176, 241), (-160, 241)], [6, 6, 4, 4])
    pan = prism(pan_xy, -150, 134, edge=4)
    sump_zy = rp([(-6, 150), (20, 247), (-150, 247), (-150, 224), (-140, 206), (-112, 186), (-86, 150)], [10, 4, 4, 8, 14, 12, 12])
    sump = prism(sump_zy, -103, 16, edge=5, plane=((0, 0, 0), (0, 0, 1), (0, 1, 0)))           # outline (z, y), h = -x: x -16..103
    pan = union(pan, sump, k=6)
    for x in (-5, 35, 74):                                                                       # ribs on the sloped left face (frame 23)
        pan = union(pan, loc(inter(rib([(x, 152), (x, 222)], -160, -60, 5.0, edge=1.5), offset(sump, 3.0)), (x-4, 148, -156), (x+4, 226, -80), 6), k=2)
    pan = union(pan, lcyl((85, 147, -43), (85, 156, -43), 13, edge=2), k=4)                         # drain boss (FIA photo: front, z -43)
    pan = cut(pan, HANGER_NOTCH, k=4)
    cast('oil_pan', pan, (-172, 140, -158), (190, 256, 140), 'casting', h=0.9, tris=35000)
    bolt('drain_plug', (85, 147, -43), (0, -1, 0), 12, 'hex')
    K.mount('oil_drain_plug', 'drainPlug', (85, 147, -43), axis=(0, -1, 0), part='oil_pan', size='M14x1.5',
            note='sump bottom y 147-150 (cloud), x/z from the FIA front photo, est. ±8 mm')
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
    blk = union(blk, prism(rp([(-44, 60), (44, 60), (44, DECK), (-44, DECK)], 10), 150, 186, edge=5, plane=cyl_plane()), k=8)   # cam chain tunnel (right)
    for z in (-PITCH/2, PITCH/2):                                                               # vertical stiffening ribs between bores (front)
        blk = union(blk, loc(prism([(S_EX-2, 100), (S_EX+4, 100), (S_EX+4, DECK-6), (S_EX-2, DECK-6)], z-3, z+3, edge=1.5, plane=cyl_plane()), (150, 400, z-3), (240, 500, z+3)), k=3)
    for nm, p in HEAD_BOLTS.items():                                                             # cast tubes of the long head studs (frames 5/23, photo)
        sgn = 1 if nm[0] == 'r' else -1; q = np.asarray(p)-sgn*np.r_[0, 0, 5]
        blk = union(blk, loc(capsule(q-A3*70, q-A3*4, 7.5), np.minimum(q-A3*70, q)-8, np.maximum(q-A3*70, q)+8), k=5)
    for z in ZC:                                                                                  # block face set back under the flange plates
        d = dirn(*PORT); b = cf(FLANGE_T, FLANGE_S, z); bx = np.cross(d, STUD_AX)
        face = prism(round_poly([(x*1.055, y*1.09) for x, y in FL_PTS], FL_R, 6), -1.2, 40, edge=0, plane=(b, STUD_AX, bx))
        blk = cut(blk, loc(face, b-60, b+60, 6), k=1)
    cast('cylinder_block', blk, (36, 388, -172), (246, 606, 202), 'casting', h=0.9, tris=60000)

    # ============================================== cylinder head ==================================================
    hd2 = rp([(S_IN, DECK), (S_EX, DECK), (S_EX-2, HEAD_TOP), (S_IN+4, HEAD_TOP)], [3, 3, 4, 4])
    head = prism(hd2, -152, 152, edge=4, plane=cyl_plane())
    head = union(head, prism(rp([(-48, DECK), (48, DECK), (44, HEAD_TOP), (-44, HEAD_TOP)], 10), 150, 186, edge=5, plane=cyl_plane()), k=8)
    head = union(head, prism(rp([(S_IN-2, HEAD_TOP-14), (S_EX+2, HEAD_TOP-14), (S_EX+2, HEAD_TOP), (S_IN-2, HEAD_TOP)], 2), -155, 189, edge=2, plane=cyl_plane()), k=2)  # cover joint flange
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
        bolt(f'head_cover_bolt.{i}', cf(t-3, s, z), A3, 6, 'flange', 'steel')

    # ============================ clutch cover with insert disc and swept crease (right) ============================
    cc = CLUTCH_C
    # conical flank from the cloud: z 236 at r 62, 220 at r 72, 204 at r 80, ~190 at r 90-96 (front y 455 and rear y 440-470)
    dome = lathe(rp([(0, 130), (100, 130), (100, 184), (92, 195), (82, 206), (72, 222), (62, 236), (52, 245), (0, 249)],
                            [0, 0, 2, 6, 6, 6, 8, 16, 0]), (cc[0], cc[1], 0), (0, 0, 1))
    disc = cyl((-64.8, 454.3, 244), (-64.8, 454.3, 253.5), 43, edge=2.5)                     # insert disc, frame 5 cs (970,695)
    clutch = union(dome, disc, k=2)
    crease = lrib([(-22, 548), (-40, 505), (-50, 462), (-58, 420), (-75, 376), (-98, 356)], 230, 262, 3.0, edge=1)   # photo R
    clutch = cut(clutch, crease, k=1.2)
    for nm, p in R_CLUTCH.items():                                                              # bolt bosses down to the tilted flange
        q = seat(p, (0, 0, 1), 4.5); clutch = union(clutch, lcyl((q[0], q[1], 130), q, 8, edge=1.5), k=4)
    wall = lambda x, y, z: (np.minimum(182, 182+0.22*(x+20))-2)-z                             # crankcase right wall (see crankcase)
    for nm in ('c2', 'c3', 'c4'):                                                              # bolts seat below the flank: scallops
        q = seat(R_CLUTCH[nm], (0, 0, 1)); clutch = cut(clutch, lcyl(q, q+np.r_[0, 0, 60], 9.5), k=1.5)
    clutch = inter(clutch, wall)
    cast('clutch_cover', clutch, (-175, 345, 140), (42, 565, 258), 'cover', h=0.75, tris=60000)
    # lower cover: oil pump / filler housing with raised bead, its face tilts like the bolts (z = 187.5 + 0.236 x)
    low_xy = rp([(-152, 352), (-153, 305), (-126, 282), (-30, 274), (4, 290), (12, 345), (-8, 372), (-40, 366), (-120, 372)], [10, 18, 18, 18, 12, 12, 10, 20, 10])
    lowf = lambda x, y, z: z-(195.5+0.236*x+0.044*(y-330))
    lower = inter(prism(low_xy, 120, 230, edge=0), lowf, k=4)
    bead = rp([(-140, 345), (-140, 310), (-120, 292), (-38, 286), (-6, 298), (-2, 340), (-20, 356)], 12)
    lower = union(lower, loc(inter(rib(np.r_[bead, bead[:1]], 120, 240, 4.0, edge=0), lambda x, y, z: lowf(x, y, z)-1.6), (-146, 280, 140), (4, 362, 210), 6), k=1.2)
    for nm, p in R_LOWER.items():
        q = seat(p, (0, 0, 1), 4.5); lower = union(lower, lcyl((q[0], q[1], 140), q, 8, edge=1.5), k=3)
    lower = union(lower, lcyl((-38, 338, 150), (-38, 338, 200), 21, edge=2), k=4)                 # filler neck boss
    lower = inter(lower, wall)
    lower = inter(lower, lambda x, y, z: z-(146.0+6.0*np.maximum(0, x+149)), k=2)   # rear end behind chassis.frame_R (inner face z 147-148 at x -152)
    cast('clutch_cover_lower', lower, (-162, 266, 128), (22, 380, 212), 'cover', h=0.75, tris=30000)
    for nm, p in {**R_CLUTCH, **R_LOWER}.items(): bolt(f'clutch_bolt.{nm}', seat(p, (0, 0, 1)), (0, 0, 1))
    K.lathe('oil_filler_cap', [(0, 199.5), (16, 199.5), (16.5, 202), (15.5, 212), (0, 212.5)], (-38, 338, 0), (0, 0, 1), 'satin', G, sides=48)
    K.cast('oil_filler_grip', box((-38, 338, 216), (28, 7, 9), edge=3, R=np.array([[0.6, 0.8, 0], [-0.8, 0.6, 0], [0, 0, 1]])), (-58, 318, 208), (-18, 358, 224), 'satin', G, h=0.5, tris=3000)
    K.mount('clutch_cover_centre', 'engineCover', (-64.8, 454.3, 253.5), axis=(0, 0, 1), part='clutch_cover', note='insert disc centre, frame 5 pick 970,695')

    # =========================================== pickup cover 'YAMAHA' (right) =====================================
    pk = np.array([v[:2] for v in R_PICKUP.values()])
    pk_out = rp([(24, 462), (126, 468), (172, 420), (173, 360), (112, 334), (40, 322), (8, 372)], [14, 14, 14, 14, 14, 14, 14])
    pkf = prism(pk_out, 150, 196, edge=3)
    pkf = union(pkf, cyl((PICKUP_C[0], PICKUP_C[1], 150), (PICKUP_C[0], PICKUP_C[1], 205), 44, edge=4), k=6)
    pkf = union(pkf, cyl((PICKUP_C[0], PICKUP_C[1], 200), (PICKUP_C[0], PICKUP_C[1], 214.5), 31, 30, edge=2.5), k=2.5)
    for p in pk:                                                                               # spokes from the hub to each boss (photo R)
        pkf = union(pkf, lrib([tuple(PICKUP_C), tuple(p)], 150, 198.5, 6, edge=1.5), k=2)
        pkf = union(pkf, lcyl((p[0], p[1], 150), (p[0], p[1], 193), 8.5, edge=1.5), k=3)
    pkf = union(pkf, rib(np.r_[pk_out[::3], pk_out[:1]], 150, 198, 5, edge=1.5), k=2)          # raised rim bead
    pkf = inter(pkf, wall)
    cast('pickup_cover', pkf, (0, 315, 150), (182, 476, 218), 'cover', h=0.6, tris=40000)
    for nm, p in R_PICKUP.items(): bolt(f'pickup_bolt.{nm}', seat(p, (0, 0, 1)), (0, 0, 1), 6, 'socket')
    K.text('pickup_logo', 'YAMAHA', 8.0, ((PICKUP_C[0]-1, PICKUP_C[1]+1, 230), (1, 0, 0), (0, 1, 0)), ['pickup_cover'], 'cover', G, height=0.7, spacing=1.05, weight=0.02)
    # sight glass and plugs below the pickup cover (frame 5 1060,803 / 1043,803)
    K.lathe('sight_glass_ring', [(0, 178), (14, 178), (14, 183), (11, 184), (10, 183)], (65.5, 293.1, 0), (0, 0, 1), 'machined', G, sides=40)
    K.lathe('sight_glass', [(0, 181.5), (10.2, 181.5), (10.2, 182.6), (0, 183.1)], (65.5, 293.1, 0), (0, 0, 1), 'oil', G, sides=40)
    bolt('oil_gallery_plug', (41.0, 291.6, 178.5), (0, 0, 1), 10, 'hex')                      # x,y frame 5 pick; z on the wall (est.)
    K.lathe('crank_sensor', [(0, 175), (12, 175), (12, 186), (10, 190), (0, 190.5)], (40, 312, 0), (0, 0, 1), 'satin', G, sides=32)

    # ================================ alternator cover with segment ribs (left) =====================================
    gc = C
    gen = lathe(rp([(0, -130), (99, -130), (99, -184), (96, -196), (88, -226), (78, -234), (60, -240), (0, -241)],
                           [0, 0, 3, 8, 8, 8, 20, 0]), (gc[0], gc[1], 0), (0, 0, 1))
    up_xy = rp([(-30, 400), (-28, 505), (-8, 532), (55, 550), (98, 524), (128, 462), (100, 400)], [8, 18, 22, 22, 18, 12, 8])
    up = inter(prism(up_xy, -230, -130, edge=6), lambda x, y, z: (-222+0.25*np.clip(np.hypot(x-gc[0], y-gc[1])-70, 0, 80))-z, k=6)   # face slopes outwards from the dome
    gen = union(gen, up, k=8); gen0 = gen
    for ang in (64, 82, 100, 118, 136, 154):                                                    # segment ribs (frame 23 952,735; photos)
        u = np.array([np.cos(np.deg2rad(ang)), np.sin(np.deg2rad(ang))])
        p0, p1 = gc+u*62, gc+u*128
        r = rib([tuple(p0), tuple(p1)], -250, -130, 5.0, edge=1.8)
        gen = union(gen, loc(inter(r, offset(gen0, 3.0)), np.r_[np.minimum(p0, p1)-6, -250], np.r_[np.maximum(p0, p1)+6, -170], 6), k=2)
    gen = union(gen, lcyl((gc[0], gc[1], -240), (gc[0], gc[1], -243), 36, edge=1), k=1.5)       # cap seat ring
    def rear_flank(x, y, z):
        r = np.hypot(x-gc[0], y-gc[1]); sp = lambda t: 6*np.logaddexp(0, t/6)                  # smooth ramps (no crease)
        return ((-222+1.55*(r-68.5)-3*sp(x-10)-3*sp(y-470))-z)/3.6        # /3.6: keep |grad| <= 1 (block skipping in sdf.mesh)
    gen = inter(gen, rear_flank, k=1.5)
    for nm, p in L_GEN.items():
        q = seat(p, (0, 0, -1)); gen = union(gen, lcyl((q[0], q[1], -170), q, 8, edge=1.5), k=3)
    for q in [seat(L_GEN['g3'], (0, 0, -1)), seat(L_GEN['g4'], (0, 0, -1)), seat(L_GEN_FACE, (0, 0, -1))]:
        gen = cut(gen, lcyl(q, q-np.r_[0, 0, 40], 9.5), k=1.5)                                 # heads sit in scallops (cloud)
    gen = inter(gen, lambda x, y, z: z+177, k=0)
    cast('alternator_cover', gen, (-58, 285, -248), (156, 560, -170), 'cover', h=0.75, tris=60000)
    K.lathe('alternator_cap', [(0, -241), (30, -241), (31, -243.5), (29, -245), (0, -245)], (gc[0], gc[1], 0), (0, 0, 1), 'cover', G, sides=64)
    K.cast('alternator_cap_hex', prism(round_poly([tuple(gc+np.array([np.cos(a), np.sin(a)])*9.2) for a in np.arange(6)*np.pi/3+np.pi/6], 1), -251, -244, edge=1), (gc[0]-14, gc[1]-14, -253), (gc[0]+14, gc[1]+14, -241), 'cover', G, h=0.4, tris=3000)
    for nm, p in L_GEN.items(): bolt(f'alternator_bolt.{nm}', seat(p, (0, 0, -1)), (0, 0, -1))
    bolt('alternator_bolt.g8', seat(L_GEN_FACE, (0, 0, -1)), (0, 0, -1))
    K.text('cp3_logo', 'CP3', 10.0, ((77, 463, -260), (-1, 0, 0), (0, 1, 0)), ['alternator_cover'], 'cover', G, height=0.8, spacing=1.1)
    K.mount('alternator_cover_centre', 'engineCover', (49.1, 391.7, -245), axis=(0, 0, -1), part='alternator_cover', note='cap centre, frame 23 pick 951,738')

    # ========================================= water pump with inlet stub (left front) ===============================
    pc = PUMP_C
    pump = cyl((pc[0], pc[1], -176), (pc[0], pc[1], -201), 50, edge=3)
    pump = union(pump, capsule((pc[0], pc[1], -188), (112, 500, -188), 15), k=10); pump0 = pump   # outlet channel up to w1
    for ang in range(0, 360, 36):                                                               # radial fins on the cover
        u = np.array([np.cos(np.deg2rad(ang)), np.sin(np.deg2rad(ang))])
        pump = union(pump, loc(inter(rib([tuple(pc+u*26), tuple(pc+u*47)], -205, -176, 3.5, edge=1.2), offset(pump0, 2.5)), np.r_[np.minimum(pc+u*26, pc+u*47)-4, -206], np.r_[np.maximum(pc+u*26, pc+u*47)+4, -176], 5), k=1.5)
    for nm, p in L_PUMP.items():
        q = seat(p, (0, 0, -1)); pump = union(pump, lcyl((q[0], q[1], -176), q, 8, edge=1.5), k=3)
    for p in L_PUMP_MOUNT:                                                                      # mounting ears w4 / g10 (est. shape)
        q = seat(p, (0, 0, -1)); pump = union(pump, lcyl((q[0], q[1], -162), q, 8.5, edge=1.5), capsule((pc[0], pc[1], -170), (q[0], q[1], -170), 6), k=5)
    q = seat(L_PUMP['w5'], (0, 0, -1)); pump = cut(pump, lcyl(q, q-np.r_[0, 0, 30], 9.5), k=1.5)
    inlet = union(tube(spline([(158, 436, -199), (164, 442, -210), (178, 448, -213), (190, 451, -213)], 6), 16.5), cyl((186, 451, -213), PUMP_IN[0], PUMP_IN[2], edge=1), k=2)   # elbow + hose stub
    pump = union(pump, inlet, k=5)
    pump = cut(pump, tube([(185, 451, -213), (216, 451, -213)], 10), k=0.8)
    pump = union(pump, ring((206, 451, -213), (1, 0, 0), 14.3, 3, 2.5, edge=1), k=1)                    # hose bead
    cast('water_pump', pump, (86, 354, -242), (240, 528, -158), 'casting', h=0.7, tris=40000)
    for nm, p in L_PUMP.items(): bolt(f'pump_bolt.{nm}', seat(p, (0, 0, -1)), (0, 0, -1))
    for i, p in enumerate(L_PUMP_MOUNT): bolt(f'pump_mount_bolt.{i}', seat(p, (0, 0, -1)), (0, 0, -1))

    # ======================================== sprocket cover (left rear) ===========================================
    sc = np.array([-94.4, 397.0])                                                            # window disc centre, frame 23 pick 1050,730
    sp_xy = rp([(-56, 474), (-60, 322), (-100, 306), (-160, 318), (-168, 448), (-132, 490), (-80, 484)], [14, 14, 20, 20, 20, 20, 14])
    spr = prism(sp_xy, -150, -128, edge=3)
    for ang in range(0, 360, 60):                                                               # window pattern: sectors around a disc
        a0 = np.deg2rad(ang+8); a1 = np.deg2rad(ang+50)
        win = [tuple(sc+np.array([np.cos(a), np.sin(a)])*r) for r, a in [(32, a0), (60, a0), (60, (a0+a1)/2), (60, a1), (32, a1)]]
        spr = cut(spr, loc(prism(win, -155, -146, edge=0), np.r_[np.min(win, 0), -155], np.r_[np.max(win, 0), -146], 5), k=1.2)
    for nm, p in L_SPROCKET.items():
        q = seat(p, (0, 0, -1)); spr = union(spr, lcyl((q[0], q[1], -128), q, 8, edge=1.5), k=3)
    spr = cut(spr, lcyl((SPROCKET[0], SPROCKET[1], -140), (SPROCKET[0], SPROCKET[1], -110), 30), k=2)   # inner recess for the sprocket nut
    cast('sprocket_cover', spr, (-184, 296, -156), (-48, 512, -120), 'cover', h=0.75, tris=25000)
    for nm, p in L_SPROCKET.items(): bolt(f'sprocket_bolt.{nm}', seat(p, (0, 0, -1)), (0, 0, -1))
    K.mount('front_sprocket', 'chain', SPROCKET, axis=(0, 0, -1), forward=(1, 0, 0), part='sprocket_cover', size='countershaft',
            note='front sprocket centre on the countershaft (suspension.chain.sprocket_front); cover window disc centre (-94.4, 397)')

    # ====================================== shift shaft and arm (left, upper rear) ==================================
    ss = np.array([-98.8, 510.3, -139.3])                                                       # frame 23 pick 1053,652
    K.rod('shift_shaft', ss+np.r_[0, 0, 12], ss-np.r_[0, 0, 8], 7, 'steel', G)
    K.plate('shift_arm', [round_poly([(-8, -9), (8, -9), (8, 40), (-8, 40)], [8, 8, 7, 7])], -133, -127, 'satin', G,
            plane=((ss[0], ss[1], 0), (np.cos(np.deg2rad(-75)), np.sin(np.deg2rad(-75)), 0), (np.cos(np.deg2rad(15)), np.sin(np.deg2rad(15)), 0)))
    bolt('shift_arm_bolt', ss-np.r_[0, 0, 6], (0, 0, -1), 6, 'socket')

    # =================================== starter motor (top rear, est. FIA rear photo) ===============================
    K.lathe('starter_motor', [(0, -150), (26, -150), (28, -146), (28, -62), (26, -58), (20, -58), (20, -50), (0, -50)], (-40, 572, 0), (0, 0, 1), 'machined', G, sides=48)
    K.lathe('starter_cap', [(0, -158), (24, -158), (27, -154), (27, -148), (0, -148)], (-40, 572, 0), (0, 0, 1), 'satin', G, sides=48)

    # ================================ oil filter, oil cooler, thermostat (front, FIA front photo) =====================
    K.lathe('oil_filter', [(0, 0), (33, 0), (37, 4), (37.5, 60), (35, 66), (0, 67)], (130, 315, -66), (1, 0, 0), 'satin', G, sides=64)
    K.lathe('oil_filter_base', [(0, -10), (34, -10), (34, 0), (0, 0)], (130, 315, -66), (1, 0, 0), 'casting', G, sides=48)
    cool = box((178, 318, 38), (40, 104, 100), edge=6)
    for k in range(5): cool = union(cool, box((199, 280+k*19, 38), (4, 9, 86), edge=2), k=1)      # plate fins
    K.cast('oil_cooler', cool, (150, 260, -16), (206, 376, 92), 'alloy', G, h=0.7, tris=15000)
    K.cast('oil_cooler_base', box((143, 318, 38), (36, 70, 70), edge=5), (120, 278, -2), (166, 358, 78), 'casting', G, h=0.8, tris=6000)   # est.
    for i, (yy, zz) in enumerate([(272, -8), (272, 84), (364, -8), (364, 84)]): bolt(f'oil_cooler_bolt.{i}', (199, yy, zz), (1, 0, 0))
    for i, zz in enumerate((0, 72)):
        K.pipe(f'oil_cooler_pipe.{i}', [(190, 360, zz), (196, 382, zz), (200, 400, zz+4)], 7.5, 'alloy', G, sides=20)
    p0, d0, r0 = THERMO_OUT; th = p0-d0*34                                                    # housing on the block front, outlet as interface
    K.cast('thermostat_housing', union(box(th, (44, 40, 40), edge=8), cyl(th, p0, r0, edge=1.5), ring(p0-d0*6, d0, r0+0.6, 2, 2.5, edge=0.8), k=5),
           th-36, np.maximum(th, p0)+36, 'alloy', G, h=0.6, tris=12000)

    # ===================== throttle bodies, injectors, tensioner (intake side, mostly hidden under tank) =================
    for i, z in enumerate(ZC):
        a = cf(242, S_IN+6, z)+dirn(0.5, -0.87)*22; d = np.r_[-0.38, 0.925, 0]
        K.lathe(f'throttle_body.{i}', [(0, 0), (29, 0), (29, 6), (26, 8), (26, 58), (29, 60), (29, 68), (0, 68)], a, d, 'alloy', G, sides=40)
        K.rod(f'injector.{i}', a+d*30-B3*24, a+d*44-B3*52, 7, 'satin', G, fine=True)
    tc = cf(205, -87, 138)
    K.cast('cam_chain_tensioner', union(box(tc, (34, 26, 24), edge=5, R=np.array([A3, B3, [0, 0, 1]])), cyl(tc, tc+np.r_[0, 0, 16], 11, edge=1.5), k=3),
           tc-36, tc+36, 'alloy', G, h=0.5, tris=8000)
    bolt('tensioner_bolt.a', tc+np.r_[13.4, 11.9, 11], (0, 0, 1), 6, 'socket')
    for nm, p in HEAD_BOLTS.items():
        n = (0, 0, 1) if nm[0] == 'r' else (0, 0, -1); bolt(f'head_bolt.{nm}', seat(p, n), n, 8, 'flange')

    # ================================ wiring: harness strands, sensor cables, connectors ============================
    K.hose('harness.top', [(-60, 600, 20), (20, 640, 40), (120, 680, 40), (220, 700, 30)], 9, 'hose', G, ribs=3.2, depth=0.7)   # corrugated sleeve over the head
    K.hose('cable.pickup', [(120, 335, 199), (175, 320, 200), (240, 300, 205), (285, 280, 150)], 2.6, 'hose', G)             # frame 5 1090-1240,770-850
    K.hose('cable.alternator', [(60, 545, -182), (20, 580, -175), (-30, 600, -160), (-70, 610, -130)], 3.0, 'hose', G)       # frame 23 937-1000,625-640
    K.hose('cable.neutral', [(-60, 300, -150), (-40, 350, -170), (-35, 420, -172), (-45, 520, -165)], 2.4, 'hose', G)
    K.cast('connector.alternator', box((-30, 600, -160), (22, 12, 14), edge=2), (-45, 590, -170), (-15, 610, -150), 'satin', G, h=0.5, tris=2000)
    for i, (p, d) in enumerate([((60, 545, -182), (0, 1, 0)), ((120, 335, 199), (1, 0, 0))]):
        K.rod(f'grommet.{i}', p, np.asarray(p)+np.asarray(d)*8, 5.5, 'hose', G, sides=20)
