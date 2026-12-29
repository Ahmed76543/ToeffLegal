"""Suspension and final drive of the MT-09 2024: KYB 41 mm upside-down fork with triple clamps, aluminium swingarm,
KYB shock with linkage, 525 chain (16/45, 110 links), sprockets, chain guards, rear hugger.

Frame: bike mm, x forward, y up, z rider's right. Measured on the calibrated Yamaha 360 series (Bild = frame number:
5 right side, 14 rear, 23 left side, 32 front) with refcal/measure.py (pick/section) and silhouette fits.
Measured:
  * fork legs: silhouette fit of the outer tubes in Bild 2,3,4,5,7,8,23,26 (14 edges, rms 0.19 px): axis x=574.97 at
    y=600, z=+-105.2, caster 24.78 deg (used parallel to the frame head axis, 24.68 deg), outer tube r 23.5 at y 600,
    taper +0.019 mm/mm upwards. Steps read along the axis in Bild 5/23: dust seal y 497, seal holder 497..526,
    groove 535..546, lower clamp 726..763, top clamp 912..952. Fork offset to the steering axis (chassis HEAD): 24.9.
  * axle head (711.6, 301.8, 124.3) / left end z -130.4, fender bolts on the foot ear (689.2, 474.5) and
    (708.3, 423.3) at z +-124.7, amber reflectors (594, 415.3, +-137.7): pick Bild 5 / 23.
  * swingarm pivot = chassis PIVOT (-188.5, 396.5) (nut pick -188.9, 397.9, 160.7). Arm outlines read in Bild 5
    (right, plane z 155) and Bild 23 (left, plane z -165); widths from stereo-cloud sections x = -270..-710.
    Side covers / chain guard front plate: corners and bolts picked (z +185.4 / -184).
  * chain: upper run y 430..432, lower run slope 14.75 deg (Bild 23 on the chain line z -113 of brakes.py),
    rear sprocket 45T on the axle, front 16T at y 396 (sprocket cover hub, pick Bild 23 (-95.9, 395.6)); x from 110 links (taut, -> x -93).
  * shock: spring and damper body in the stereo cloud (|z|<30) along (-390,500)..(-175,615), 28.6 deg rising forward.
Estimated (hidden in all frames): shock eye positions, linkage (relay arm on a swingarm bracket, tie rods to a frame
lug), steering stem, clamp outlines seen from above, caliper lug webs, pinch bolts, hugger and lower chain guide.
"""
import math
import numpy as np
import bpy
from mathutils import Matrix
from sdf import *
from sdf import _unit, _v
from kit import to_bl

# ---------------------------------------------------------------------------------------------------- constants
D = _unit((-0.4175, 0.9087, 0.0))           # fork and steering axis direction (chassis HEAD_A -> HEAD_B)
FW = np.array([D[1], -D[0], 0.0])           # forward, perpendicular to the steering axis
HEAD_B = np.array([418.9, 880.0, 0.0])      # steering axis point (chassis.py)
FX600, FZ = 574.97, 105.2                    # fork leg axis at y=600 (silhouette fit), half spacing
AXLE_F = np.array([715.0, 300.0, 0.0])
AXLE_R = np.array([-715.0, 315.0, 0.0])
PIVOT = np.array([-188.5, 396.5, 0.0])
CHAIN_Z = -113.0                             # chain line (brakes.py, stereo cloud)
PITCH = 15.875
N_F, N_R, N_LINKS = 16, 45, 110                # 110: front sprocket lands on the cover hub (108 gave x -109, 15 mm off)
RP_F = PITCH/(2*math.sin(math.pi/N_F))       # 40.69 pitch radius
RP_R = PITCH/(2*math.sin(math.pi/N_R))       # 113.79
FRONT_SPROCKET_Y = 396.0                     # sprocket cover hub centre (pick Bild 23, engine cloud -94.4/397); x from the link count
SHOCK_REAR = np.array([-405.0, 490.0, 0.0])  # eyes estimated on the measured shock axis
SHOCK_FRONT = np.array([-140.0, 633.0, 0.0])
CROSS = np.array([-82.0, 652.0, 0.0])        # frame cross member carrying the shock mount (= chassis.CROSS, estimated)
RELAY_A = np.array([-370.0, 452.0, 0.0])     # relay arm pivot on the swingarm bracket (estimated)
RELAY_C = np.array([-346.0, 486.0, 0.0])     # tie rod eye on the relay arm (estimated)
TIE_D = np.array([-262.0, 503.0, 0.0])       # tie rod eye on the frame lug (estimated)
REFLECTOR = np.array([594.0, 415.3, 137.7])  # amber reflector face centre (right; left z -138.5)

def fax(y, s=1):
    """point on the fork leg axis at height y (s=1 right, -1 left)"""
    return np.array([FX600+(y-600)*D[0]/D[1], y, s*FZ])
def fh(y): return (y-300)/D[1]               # distance along the fork axis from axle height
def hh(p): return float(np.asarray(p, float)@D)   # height along the steering axis
def steer(h): return HEAD_B+(h-hh(HEAD_B))*D       # steering axis point at height h
H_TOP = (hh(fax(912)), hh(fax(952)))         # top clamp along the steering axis (Bild 5: 912..952 on the leg)
H_LOW = (hh(fax(726)), hh(fax(763)))         # lower clamp (Bild 5: 726..763)
OFFSET = float((fax(952)-steer(H_TOP[1]))@FW)     # fork offset 24.9
RISER_H = 705.0                              # cockpit riser post bottom (BAR_C - 56 along the steering axis)
def clamp_pt(h, f, z): return steer(h)+f*FW+np.array([0, 0, z])
def slab(z0, z1): return lambda x, y, z: np.maximum(z0-z, z-z1)

def bl_matrix(R, t):
    """bike-frame rotation R (columns = local axes) and translation t (mm) -> Blender matrix_world"""
    A = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)
    M = np.eye(4); M[:3, :3] = A@R@A.T; M[:3, 3] = to_bl(t); return Matrix(M.tolist())

# ======================================================================================================== fork
def fork(K):
    G = 'fork'
    for s, n in ((1, 'R'), (-1, 'L')):
        base = fax(300, s)
        r = lambda y: 23.49+0.019*(y-600)
        prof = [(20.8, fh(497)), (22.6, fh(498.5)), (23.3, fh(504)), (24.7, fh(506)), (24.8, fh(524)), (24.0, fh(527)),
                (23.4, fh(533)), (23.4, fh(546)), (r(552)+.2, fh(549))]
        prof += [(r(y), fh(y)) for y in (560, 600, 650, 700)] + [(25.9, fh(724)), (26.0, fh(780)), (26.0, fh(951)), (25.2, fh(953)), (20.0, fh(953))]
        K.lathe(f'fork.outer_{n}', prof, base, D, 'anodised', G, sides=64, angle=30)
        K.lathe(f'fork.dust_seal_{n}', [(20.55, fh(495.5)), (21.6, fh(495.8)), (22.4, fh(497.5)), (22.6, fh(499))], base, D, 'hose', G, sides=64)
        K.lathe(f'fork.stanchion_{n}', [(0, fh(400)), (20.5, fh(400)), (20.5, fh(700)), (0, fh(700))], base, D, 'chrome', G, sides=64)
        # top cap (hex, machined) with gold preload adjuster (cockpit photo)
        K.lathe(f'fork.cap_{n}', [(0, fh(951)), (18.4, fh(951)), (18.4, fh(962)), (17.4, fh(963.5)), (0, fh(963.5))], base, D, 'machined', G, sides=6, start=30)
        K.lathe(f'fork.adjuster_{n}', [(0, fh(963)), (8.5, fh(963)), (8.5, fh(968)), (7.8, fh(968.8)), (0, fh(968.8))], base, D, 'gold', G, sides=32)
        K.mount(f'fork_seal_{"right" if s > 0 else "left"}', 'forkSeal', fax(497, s), axis=D, forward=FW, part=f'fork.dust_seal_{n}',
                size='41 mm stanchion', note='lower edge of the outer tube / dust seal (Bild 5/23, y 497), axis = fork axis')
    foot(K)
    reflectors(K)
    clamps(K)

LUG_UP = np.array([597.5, 406.9, 0])         # fork lugs beside the caliper ears of brakes.py (r 158, 143.5 / 196 deg)
LUG_LO = np.array([567.5, 241.0, 0])
CAL_DIR = _unit((0.983, -0.182, 0))           # radial caliper bolts (brakes.py), from the caliper face towards the leg, 100 mm apart
CAL_UP = (np.array([621.9, 368.1, 0]), np.array([641.5, 364.5, 0]))      # caliper face -> 20 mm lug, z +-76..100
CAL_LO = (np.array([603.6, 269.8, 0]), np.array([623.3, 266.2, 0]))

def foot(K):
    """forged axle bracket: sleeve around the stanchion (top y 423, Bild 5/23), axle boss, clamp slit with two pinch
    bolts from below (estimated), radial caliper lugs, front ear carrying the two fender bolts (picked Bild 5/23)."""
    G = 'fork'; a0, a1 = fax(282), fax(423)
    sleeve = cyl(a0, a1, 24.5, r2=23.6, edge=3)
    boss = cyl(AXLE_F+(0, 0, 78), AXLE_F+(0, 0, 121), 24, edge=3)
    # radial caliper lugs (faces from brakes.py), reflector boss at LUG_UP; lower web inboard and slim (not seen in Bild 23)
    lugs = [cyl(p0+.5*CAL_DIR+(0, 0, 87), p1+(0, 0, 87), 10, edge=2) for p0, p1 in (CAL_UP, CAL_LO)]+[cyl(LUG_UP+(0, 0, 86), LUG_UP+(0, 0, 100), 8.5, edge=1.5)]
    webs = [rib([(684, 398), (652, 390), tuple(CAL_UP[1][:2])], 80, 100, 17, edge=3), rib([(684, 398), (640, 412), tuple(LUG_UP[:2])], 88, 100, 11, edge=2),
            rib([(700, 285), (652, 270), tuple(CAL_LO[1][:2])], 78, 92, 14, edge=2.5)]
    ear = prism(round_poly([(676, 404), (716, 404), (722, 432), (704, 488), (682, 488), (670, 450)], 9), 104, 118, edge=2.5)
    ear_boss = union(*[cyl((x, y, 104), (x, y, 119), 8.5, edge=1.5) for x, y in ((689.2, 474.5), (708.3, 423.3))])
    pinch = box(AXLE_F+(0, -26, 103), (20, 22, 40), edge=4)
    f = union(sleeve, boss, *webs, *lugs, ear, ear_boss, pinch, k=6)
    f = cut(f, cyl(a0+D*20, a1+D*5, 20.6), cyl(AXLE_F+(0, 0, 60), AXLE_F+(0, 0, 140), 12.6), box(AXLE_F+(0, -30, 103), (2.0, 30, 44)), k=.6)
    # spot face z 121 for the axle head / pinch side, plane inner face z 78 for the wheel spacer
    f = cut(f, cyl(AXLE_F+(0, 0, 121), AXLE_F+(0, 0, 140), 26), cyl(AXLE_F+(0, 0, 40), AXLE_F+(0, 0, 78), 30), k=.8)
    f = cut(f, *[cyl((x, y, 108), (x, y, 122), 2.6) for x, y in ((689.2, 474.5), (708.3, 423.3))],
            *[cyl(p0-5*CAL_DIR+(0, 0, 87), p1+(0, 0, 87), 5.2) for p0, p1 in (CAL_UP, CAL_LO)], cyl(LUG_UP+(0, 0, 90), LUG_UP+(0, 0, 105), 2.6))
    K.cast('fork.foot', f, (540, 222, 72), (752, 500, 133), 'anodised', G, h=.7, tris=20000, mirror=True)
    for s, n in ((1, 'R'), (-1, 'L')):
        part = 'fork.foot' if s > 0 else 'fork.foot.L'
        for j, dz in enumerate((94, 112)):                       # axle pinch bolts from below, across the slit
            K.bolt(f'fork.pinch_{n}{j}', AXLE_F+(9, -37, s*dz), (0, -1, 0), 8, 'socket', 'dark_steel', G)
        K.mount(f'front_axle_{"right" if s > 0 else "left"}', 'frontSlider', AXLE_F+(0, 0, s*121), axis=(0, 0, s), part=part,
                size='axle 25 mm, hex socket right', note='outer face of the foot boss; axle ends picked z +124.3 / -130.4 (Bild 5/23)')
        for j, (x, y) in enumerate(((689.2, 474.5), (708.3, 423.3))):
            K.mount(f'fork_fender_boss_{"upper" if j == 0 else "lower"}_{"right" if s > 0 else "left"}', 'frontFender', (x, y, s*119), axis=(0, 0, s),
                    part=part, size='M6', note='boss face on the foot ear; bolt head picked at z +-124.7 (Bild 5/23)')
        for j, (p0, p1) in enumerate((CAL_UP, CAL_LO)):
            K.mount(f'front_caliper_lug_{"upper" if j == 0 else "lower"}_{"right" if s > 0 else "left"}', 'frontCaliper', p0+(0, 0, s*88), axis=CAL_DIR, forward=(0, 0, s),
                    part=part, size='M10, radial 100 mm', note='caliper contact face (brakes.py); bore 20 mm along axis towards the leg')

def reflectors(K):
    """amber round reflectors (Bild 5: 1422,717; Bild 23: 577,717), d 45, black rim, bracket to the upper caliper lug"""
    G = 'fork'
    for s, n in ((1, 'R'), (-1, 'L')):
        c = REFLECTOR*np.array([1, 1, s]); ax = (0, 0, s)
        K.lathe(f'fork.reflector_{n}', [(0, 0), (21.5, 0), (22.5, -1.2), (22.5, -4)], c, ax, 'amber', G, sides=48)
        K.lathe(f'fork.reflector_rim_{n}', [(22.3, .6), (24.2, .2), (24.6, -2), (24.6, -7), (16, -8.5), (0, -8.5)], c, ax, 'trim', G, sides=48)
        br = round_poly([(c[0]-9, c[1]+8), (c[0]+10, c[1]+8), (606, 402), (600, 396), (591, 400)], 4)
        K.plate(f'fork.reflector_bracket_{n}', [[tuple(p) for p in br]], s*123.5, s*129.4, 'anodised', G, bevel=.6)
        K.rod(f'fork.reflector_spacer_{n}', (LUG_UP[0], LUG_UP[1], s*99), (LUG_UP[0], LUG_UP[1], s*124), 5.5, 'anodised', G, sides=20)

def clamp_shape(h0, h1, depth, low=False):
    """triple clamp in the plane perpendicular to the steering axis: outline (z, forward) extruded h0..h1"""
    o = steer(h0); pl = (o, (0, 0, 1), FW); R = np.array([FW, D, (0, 0, 1)])
    hull = round_poly([(-118, OFFSET+30), (118, OFFSET+30), (132, OFFSET-2), (104, -14), (46, -depth), (0, -depth-6), (-46, -depth), (-104, -14), (-132, OFFSET-2)], 16)
    f = prism(hull, 0, h1-h0, edge=5, plane=pl)
    for s in (1, -1):
        f = union(f, cyl(clamp_pt(h0, OFFSET, s*FZ), clamp_pt(h1, OFFSET, s*FZ), 36, edge=5), k=8)
        f = union(f, box(clamp_pt((h0+h1)/2, OFFSET, s*(FZ+36)), (20, h1-h0-2, 16), edge=3, R=R), k=5)        # pinch boss
    f = union(f, cyl(steer(h0-(26 if low else 0)), steer(h1), 30, edge=4), k=8)
    cuts = [cyl(steer(h0-30), steer(h1+5), 15)]
    for s in (1, -1):
        cuts.append(cyl(clamp_pt(h0-5, OFFSET, s*FZ), clamp_pt(h1+5, OFFSET, s*FZ), 26.05))
        cuts.append(box(clamp_pt((h0+h1)/2, OFFSET, s*(FZ+36)), (1.6, h1-h0+10, 30), R=R))                     # slit
    return cut(f, *cuts, k=1)

def clamps(K):
    G = 'fork'
    top = clamp_shape(*H_TOP, 34)
    for s in (1, -1):              # riser bosses up to the cockpit risers (post bottom hh 705, 7.7 mm forward, z +-50.5)
        top = union(top, cyl(clamp_pt(H_TOP[1]-4, 7.7, s*50.5), clamp_pt(RISER_H, 7.7, s*50.5), 19, edge=2.5), k=4)
        top = cut(top, cyl(clamp_pt(H_TOP[1]-10, 7.7, s*50.5), clamp_pt(RISER_H+1, 7.7, s*50.5), 5))
    c = steer(sum(H_TOP)/2)
    K.cast('fork.top_clamp', top, c-(110, 70, 160), c+(110, 70, 160), 'casting', G, h=.7, tris=22000)
    low = clamp_shape(*H_LOW, 40, low=True)
    c = steer(sum(H_LOW)/2)
    K.cast('fork.lower_clamp', low, c-(110, 90, 160), c+(110, 70, 160), 'casting', G, h=.7, tris=22000)
    for s, n in ((1, 'R'), (-1, 'L')):
        for nm, hs in (('top', [sum(H_TOP)/2]), ('low', [H_LOW[0]+11, H_LOW[1]-11])):
            for j, h in enumerate(hs):         # pinch bolts across the outer slit, heads forward
                K.bolt(f'fork.{nm}_pinch_{n}{j}', clamp_pt(h, OFFSET+10, s*(FZ+36)), FW, 8, 'socket', 'dark_steel', G)
        K.mount(f'riser_{"right" if s > 0 else "left"}', 'riser', clamp_pt(RISER_H, 7.7, s*50.5), axis=D, forward=FW, part='fork.top_clamp', size='M10 (estimated)',
                note='top of the riser boss = underside of the cockpit riser (BAR_C 369/1007, z +-50.5)')
    K.lathe('fork.stem_nut', [(0, H_TOP[1]), (21, H_TOP[1]), (21, H_TOP[1]+11), (19.5, H_TOP[1]+12.5), (0, H_TOP[1]+12.5)],
            steer(0), D, 'steel', G, sides=6, start=30, origin=steer(H_TOP[1]))
    K.rod('fork.stem', steer(H_LOW[0]-26), steer(H_TOP[1]), 15, 'steel', G, fine=True)
    # bearing ring nut between the head tube top (chassis HEAD_B, h 624.75) and the top clamp (estimated)
    K.lathe('fork.stem_ring_nut', [(15.2, 626), (22.5, 626), (22.5, 635), (21.5, 636), (15.2, 636)], steer(0), D, 'steel', G, sides=48, closed=True)

# ===================================================================================================== swingarm
def interp(xs, v):
    o = np.argsort(xs); xs = np.asarray(xs, float)[o]; v = np.asarray(v, float)[o]
    return lambda x: np.interp(x, xs, v)

R_ARM = [(-205, 428), (-262, 440), (-300, 458), (-382, 463), (-458, 437), (-531, 412), (-604, 387), (-662, 368), (-704, 352), (-742, 342), (-750, 318),
         (-742, 288), (-720, 281), (-677, 281), (-648, 287), (-604, 298), (-531, 316), (-458, 335), (-386, 357), (-327, 364), (-262, 366), (-205, 366)]
L_ARM = [(-205, 426), (-262, 424), (-376, 414), (-458, 401), (-528, 386), (-650, 366), (-692, 352), (-742, 342), (-750, 318), (-742, 288),
         (-705, 288), (-650, 312), (-564, 319), (-407, 329), (-312, 337), (-240, 350), (-205, 366)]
XS = [-150, -250, -268, -300, -470, -630, -700, -760]
R_IN, R_OUT = interp(XS, [100, 100, 118, 120, 116, 117, 119, 119]), interp(XS, [126, 128, 168, 170, 155, 143, 130, 130])
L_OUT, L_IN = interp(XS, [-150, -150, -170, -172, -160, -165, -140, -140]), interp(XS, [-100, -100, -128, -128, -127, -128, -128, -128])

def swingarm(K):
    G = 'swingarm'
    right = inter(prism(round_poly(R_ARM, 10), -300, 300), lambda x, y, z: np.maximum(R_IN(x)-z, z-R_OUT(x)), k=3)
    # upper facet above the crease (Bild 5: (540,768)..(700,733) -> (-682,343)..(-453,393)), chamfered inwards 30 deg
    yc = lambda x: 343+(x+682)*(50/229.)
    ca, sa = math.cos(math.radians(30)), math.sin(math.radians(30))
    right = cut(right, lambda x, y, z: -((z-R_OUT(x)+1.5)*ca+(y-yc(x))*sa), k=2)
    left = inter(prism(round_poly(L_ARM, 10), -300, 300), lambda x, y, z: np.maximum(L_OUT(x)-z, z-L_IN(x)), k=3)
    pivot = union(cyl(PIVOT+(0, 0, -60), PIVOT+(0, 0, 118), 31, edge=3), cyl(PIVOT+(0, 0, -122), PIVOT+(0, 0, -55), 25, edge=3), k=4)
    cross = box((-262, 398, 0), (100, 64, 236), edge=10)
    bracket = union(*[prism(round_poly([(-318, 418), (-300, 440), (-352, 468), (-388, 462), (-382, 440)], 6), s*14-5, s*14+5, edge=2) for s in (1, -1)])
    body = union(right, left, pivot, cross, bracket, k=8)
    pocket = inter(prism(round_poly([(-470, 400), (-620, 357), (-620, 332), (-470, 362)], 8), -300, 300), lambda x, y, z: (R_OUT(x)-3)-z)
    tyre = lambda x, y, z: np.maximum(np.sqrt((x-AXLE_R[0])**2+(y-AXLE_R[1])**2)-335, np.abs(z)-104)    # only between the arms (inner z +119/-128)
    body = cut(body, pocket, tyre, k=1.5)
    body = cut(body, cyl(PIVOT-(0, 0, 130), PIVOT+(0, 0, 130), 12.5), cyl(RELAY_A-(0, 0, 25), RELAY_A+(0, 0, 25), 5.5),
               *[box((-722, 315, s*128), (46, 25.6, 40), edge=1) for s in (1, -1)])        # pivot bore, relay bolt, axle slots
    K.cast('swingarm.body', body, (-760, 270, -185), (-150, 478, 180), 'frame', G, h=1.0, tris=70000)
    # chain adjusters (square block, adjusting bolt with lock nut) and scale notches, both sides
    for s, n in ((1, 'R'), (-1, 'L')):
        zo_, zi_ = (130, 119) if s > 0 else (-140, -128); zm = (zo_+zi_)/2
        K.cast(f'swingarm.adjuster_{n}', cut(box((-715, 315, zm), (30, 25, abs(zo_-zi_)+1), edge=1.5), cyl((-715, 315, zm-15), (-715, 315, zm+15), 12.6)),
               (-735, 296, zm-10), (-695, 334, zm+10), 'alloy', G, h=.4, tris=2500)
        K.rod(f'swingarm.adjust_bolt_{n}', (-770, 315, zm), (-730, 315, zm), 4, 'steel', G, sides=16)
        K.bolt(f'swingarm.adjust_head_{n}', (-765, 315, zm), (-1, 0, 0), 8, 'hex', 'steel', G)
        K.bolt(f'swingarm.adjust_nut_{n}', (-752, 315, zm), (-1, 0, 0), 8, 'nut', 'steel', G)
        K.cast(f'swingarm.notches_{n}', union(*[box((-702-5*i, 333, zo_), (.8, 5, 1.2)) for i in range(6)]), (-732, 328, zo_-2), (-698, 338, zo_+2),
               'black', G, h=.25, tris=600, fine=True)
    # chain slider on the left pivot area (black plastic), brake hose clips on the right arm
    slider = inter(shell(union(cyl(PIVOT+(0, 0, -128), PIVOT+(0, 0, -98), 29), prism([(-190, 400), (-330, 404), (-330, 422), (-190, 430)], -128, -98), k=5), 4.5),
                   lambda x, y, z: 390-y)
    K.cast('swingarm.chain_slider', slider, (-340, 386, -134), (-150, 438, -92), 'trim', G, h=.6, tris=6000)
    for i, (x, y) in enumerate(((-450, 440), (-560, 408))):
        K.cast(f'swingarm.hose_clip{i}', union(box((x, y+12, 124), (14, 24, 4), edge=1.2), cyl((x, y+26, 118), (x, y+26, 132), 6.5, edge=1.5), k=2),
               (x-12, y-2, 116), (x+12, y+36, 134), 'trim', G, h=.4, tris=2500)
    # right side cover (black plate over the linkage; Bild 5 corners on plane z 180, bolts picked at z 185.4)
    # lower edge above the footrest hanger arm (chassis peg_bracket z 175..185 overlaps it in side view)
    K.plate('swingarm.cover_R', [[tuple(p) for p in round_poly([(-381, 467), (-248, 425), (-248, 397), (-296, 362), (-312, 363), (-367, 377)], 7)]], 172, 179, 'trim', G, bevel=1.5)
    for j, p in enumerate(((-294.3, 387.9), (-263.9, 411.1))):
        K.bolt(f'swingarm.cover_bolt_R{j}', (*p, 179), (0, 0, 1), 6, 'flange', 'steel', G)
        K.rod(f'swingarm.cover_spacer_R{j}', (*p, R_OUT(p[0])-1.5), (*p, 172), 6, 'black', G, sides=16)
    K.mount('swingarm_pivot', 'lowering', PIVOT, axis=(0, 0, 1), part='swingarm.body', size='pivot shaft', note='= chassis PIVOT, nut face z 160.7 (pick Bild 5)')

# ======================================================================================================= shock
def shock(K):
    G = 'swingarm'
    a = SHOCK_REAR; b = SHOCK_FRONT; L = np.linalg.norm(b-a); u = (b-a)/L; e1, e2 = frame(u)[:2]
    P = lambda s: a+u*s
    K.lathe('shock.body', [(0, 18), (14, 18), (23, 26), (23, 168), (20, 174), (9, 176), (0, 176)], a, u, 'anodised', G, sides=48)
    K.lathe('shock.shaft', [(0, 170), (8, 170), (8, 262), (0, 262)], a, u, 'chrome', G, sides=32)
    K.lathe('shock.bump_rubber', [(0, 182), (13, 182), (14, 196), (9, 200), (0, 200)], a, u, 'hose', G, sides=32, fine=True)
    K.lathe('shock.preload_collar', [(22.5, 96), (34, 96), (35, 99), (35, 108), (22.5, 108)], a, u, 'anodised', G, sides=48)
    K.lathe('shock.lock_ring', [(22.5, 90), (32, 90), (32, 95.5), (22.5, 95.5)], a, u, 'anodised', G, sides=12)
    K.lathe('shock.spring_seat', [(9, 262), (36, 262), (36, 268), (14, 272), (9, 272)], a, u, 'anodised', G, sides=48)
    # spring: dark in all paint versions (Bild 5 pixel ~20-60 grey), 7 coils, wire 9.5, mean diameter 62
    t = np.linspace(0, 1, 7*28+1); f0, f1 = 108+4.75, 262-4.75
    coil = [P(f0+(f1-f0)*tt)+31*(np.cos(2*np.pi*7*tt)*e1+np.sin(2*np.pi*7*tt)*e2) for tt in t]
    K.pipe('shock.spring', coil, 4.75, 'ink', G, smooth=1, sides=12)
    rear = cut(union(cyl(a-(0, 0, 11), a+(0, 0, 11), 13, edge=2), cyl(a, a+u*30, 11), cyl(a+u*12, a+u*26, 16, edge=2), k=3), cyl(a-(0, 0, 15), a+(0, 0, 15), 5))
    K.cast('shock.eye_rear', rear, a-(32, 32, 18), a+(40, 40, 18), 'anodised', G, h=.5, tris=5000)
    front = cut(union(cyl(b-(0, 0, 11), b+(0, 0, 11), 13, edge=2), cyl(b, b-u*30, 11), cyl(b-u*32, b-u*18, 15, edge=2), k=3), cyl(b-(0, 0, 15), b+(0, 0, 15), 5))
    K.cast('shock.eye_front', front, b-(40, 40, 16), b+(32, 32, 16), 'anodised', G, h=.5, tris=5000)
    K.lathe('shock.rebound_knob', [(0, 0), (6.5, 0), (6.5, 7), (0, 7)], a+u*19+np.array([0, 0, 15.5]), (0, 0, 1), 'gold', G, sides=16)
    K.cast('shock.label', box(P(140)+e2*23.3, (34, 1, 18), R=np.array([u, e2, np.cross(u, e2)])), P(140)-(40, 40, 40), P(140)+(40, 40, 40), 'white', G, h=.3, tris=300, fine=True)
    for p, n, w in ((a, 'rear', 19), (b, 'front', 26)):          # w = outer face of the clevis (relay arm / shock mount)
        K.rod(f'shock.bolt_{n}', p-(0, 0, w+2), p+(0, 0, w+5), 5, 'steel', G, sides=16)
        K.bolt(f'shock.nut_{n}', p+(0, 0, w), (0, 0, 1), 10, 'nut', 'steel', G)
        K.mount(f'shock_eye_{n}', 'lowering', p, axis=(0, 0, 1), forward=u, part='shock.body', size='M10',
                note='eye estimated on the measured shock axis (stereo cloud, 28.6 deg)')

def linkage(K):
    """relay arm on the swingarm bracket and two tie rods to a frame lug (positions estimated, hidden in all frames)"""
    G = 'swingarm'; A, B, C, Dd = RELAY_A, SHOCK_REAR, RELAY_C, TIE_D
    tri = union(*[capsule(p, q, 11) for p, q in ((A, B), (B, C), (C, A))])
    plate = inter(union(tri, prism([tuple(A[:2]), tuple(B[:2]), tuple(C[:2])], -1, 1), k=4), slab(-8.5, 8.5), k=1.5)
    clevis = cut(union(cyl(B-(0, 0, 19), B+(0, 0, 19), 13, edge=1.5), inter(capsule(B, (A+C)/2, 11), slab(-19, 19)), k=2), box(B, (34, 34, 22.5)))
    arm = union(plate, clevis, cyl(A-(0, 0, 8.5), A+(0, 0, 8.5), 13, edge=1.5), cyl(C-(0, 0, 15), C+(0, 0, 15), 11, edge=1.5), k=2)
    us = _unit(SHOCK_FRONT-SHOCK_REAR)
    arm = cut(arm, *[cyl(p-(0, 0, 25), p+(0, 0, 25), 5) for p in (A, B, C)], cyl(B+us*22, B+us*120, 25))     # clear of the shock body
    K.cast('link.relay_arm', arm, np.minimum(np.minimum(A, B), C)-(20, 20, 21), np.maximum(np.maximum(A, B), C)+(20, 20, 21), 'casting', G, h=.5, tris=8000)
    for s, n in ((1, 'R'), (-1, 'L')):
        z0 = s*20.0
        rod = union(capsule(C+(0, 0, z0), Dd+(0, 0, z0), 7), cyl(C+(0, 0, z0-3.5), C+(0, 0, z0+3.5), 11, edge=1), cyl(Dd+(0, 0, z0-3.5), Dd+(0, 0, z0+3.5), 11, edge=1), k=3)
        rod = cut(inter(rod, slab(z0-3.5, z0+3.5)), *[cyl(p+(0, 0, z0-6), p+(0, 0, z0+6), 5) for p in (C, Dd)])
        K.cast(f'link.tie_rod_{n}', rod, np.minimum(C, Dd)+(-14, -14, z0-5), np.maximum(C, Dd)+(14, 14, z0+5), 'casting', G, h=.4, tris=4000)
    # frame lug below the shock (spring bottom y ~532 at x -250) on a cross tube between the pivot plates (inner faces
    # z +140.4 / -140.5 at (-236, 507)); all estimated, hidden in every frame
    lug = cut(union(box((-255, 507, 0), (20, 30, 30), edge=4), cyl(TIE_D-(0, 0, 15), TIE_D+(0, 0, 15), 13, edge=2), k=4), cyl(TIE_D-(0, 0, 20), TIE_D+(0, 0, 20), 5))
    K.cast('link.frame_lug', lug, (-280, 486, -20), (-240, 526, 20), 'frame', 'chassis', h=.6, tris=4000)
    K.cast('link.frame_tube', cyl((-236, 507, -142.5), (-236, 507, 142), 11, edge=1.5), (-250, 493, -145), (-222, 521, 145), 'frame', 'chassis', h=.8, tris=3000)
    T = CROSS                                 # frame cross member (chassis.CROSS, r 13): the bracket ends 2.5 mm inside it
    mnt = union(cyl(SHOCK_FRONT-(0, 0, 26), SHOCK_FRONT+(0, 0, 26), 13, edge=2), inter(capsule(SHOCK_FRONT, T, 12), slab(-26, 26), k=3), k=5)
    mnt = cut(mnt, box(SHOCK_FRONT, (60, 60, 23)), cyl(T-(0, 0, 40), T+(0, 0, 40), 10.5), cyl(SHOCK_FRONT-(0, 0, 30), SHOCK_FRONT+(0, 0, 30), 5), k=1)
    K.cast('link.shock_mount', mnt, SHOCK_FRONT-(16, 16, 29), T+(16, 16, 29), 'frame', 'chassis', h=.6, tris=5000)
    for p, n, w in ((A, 'relay_pivot', 19), (C, 'tie_rod_relay', 23.5), (TIE_D, 'tie_rod_frame', 23.5)):   # nut on the outer face
        K.rod(f'link.bolt_{n}', p-(0, 0, w+2), p+(0, 0, w+5), 5, 'steel', G, sides=16)
        K.bolt(f'link.nut_{n}', p+(0, 0, w), (0, 0, 1), 10, 'nut', 'steel', G)
        K.mount(f'link_{n}', 'lowering', p, axis=(0, 0, 1), forward=(1, 0, 0), part='link.relay_arm' if n != 'tie_rod_frame' else 'link.frame_lug',
                size='M10', note='linkage pivot, estimated (hidden in all frames)')

# ========================================================================================================= chain
def tangents(c1, r1, c2, r2):
    """outer tangent lines of two circles: [upper, lower] as (point on c1, point on c2)"""
    d = c2-c1; L = np.linalg.norm(d); e = d/L; n = np.array([-e[1], e[0]]); ca = (r1-r2)/L; sa = math.sqrt(1-ca*ca)
    return [(c1+(ca*e+sg*sa*n)*r1, c2+(ca*e+sg*sa*n)*r2) for sg in (1, -1)]

def loop(cf):
    """closed pitch path: around the back of the rear sprocket, upper run, around the front sprocket, lower run"""
    cr = AXLE_R[:2]; (u1, u2), (l1, l2) = tangents(cr, RP_R, cf, RP_F)
    arc = lambda c, r, a0, a1, n: np.c_[c[0]+r*np.cos(np.linspace(a0, a1, n)), c[1]+r*np.sin(np.linspace(a0, a1, n))]
    ang = lambda c, p: math.atan2(p[1]-c[1], p[0]-c[0])
    ar0, ar1 = ang(cr, l1), ang(cr, u1)
    while ar1 > ar0: ar1 -= 2*np.pi
    af0, af1 = ang(cf, u2), ang(cf, l2)
    while af1 > af0: af1 -= 2*np.pi
    return np.concatenate([arc(cr, RP_R, ar0, ar1, 2400)[:-1], np.linspace(u1, u2, 3000)[:-1], arc(cf, RP_F, af0, af1, 900)[:-1], np.linspace(l2, l1, 3000)[:-1]])

def pins(cf, n=N_LINKS):
    """pins at exact pitch along the loop; returns pins and the closure residual in mm of path length"""
    P = loop(cf); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[P, P[:1]], axis=0), axis=1))]
    P2 = np.r_[P, P, P[:1]]; S = np.r_[L[:-1], L[:-1]+L[-1], 2*L[-1]]; out = [P2[0]]; i = 0
    for _ in range(n):
        q = out[-1]; d = np.linalg.norm(P2[i:i+600]-q, axis=1); j = i+int(np.argmax(d >= PITCH))
        a, b = P2[j-1], P2[j]; da, db = np.linalg.norm(a-q), np.linalg.norm(b-q); t = (PITCH-da)/(db-da)
        out.append(a+(b-a)*t); i = j
    return out, (S[i-1]+(S[i]-S[i-1])*t)-L[-1]

def chain_path():
    """front sprocket x such that N_LINKS links close the loop (taut chain): bisection on the closure residual"""
    lo, hi = -170.0, -60.0
    for _ in range(30):
        m = (lo+hi)/2; e = pins(np.array([m, FRONT_SPROCKET_Y]))[1]
        if e > 0: lo = m
        else: hi = m
    cf = np.array([(lo+hi)/2, FRONT_SPROCKET_Y]); P, e = pins(cf)
    print(f'  chain: front sprocket x {cf[0]:.1f}, closure {e:.2f} mm')
    return cf, P

def link_shape(outer):
    p = PITCH
    if outer:
        plate = prism(round_poly([(-6.4, -6.0), (p+6.4, -6.0), (p+6.4, 6.0), (-6.4, 6.0)], 5.9), 9.9, 11.9, edge=.5)
        plate = cut(plate, cyl((p/2, 9.5, 9), (p/2, 9.5, 13), 4.2), cyl((p/2, -9.5, 9), (p/2, -9.5, 13), 4.2), k=.6)
        pin = union(cyl((0, 0, -12.9), (0, 0, 12.9), 2.6, edge=.6), cyl((p, 0, -12.9), (p, 0, 12.9), 2.6, edge=.6))
        return union(mirror_z(plate), pin)
    plate = prism(round_poly([(-7.4, -7.2), (p+7.4, -7.2), (p+7.4, 7.2), (-7.4, 7.2)], 7), 7.95, 9.85, edge=.5)
    plate = cut(plate, cyl((p/2, 10.6, 7), (p/2, 10.6, 11), 4.6), cyl((p/2, -10.6, 7), (p/2, -10.6, 11), 4.6), k=.6)
    roll = union(cyl((0, 0, -8.0), (0, 0, 8.0), 5.08, edge=.5), cyl((p, 0, -8.0), (p, 0, 8.0), 5.08, edge=.5))
    return union(mirror_z(plate), roll)

def sprocket(n, rp, cxy, half, hub, phase):
    """toothed plate in the chain plane: n teeth, pitch radius rp, thickness 2*half about CHAIN_Z, a tooth gap at
    angle `phase` (where a pin sits)"""
    c = np.array([cxy[0], cxy[1], CHAIN_Z]); ro = rp+5.6
    body = cyl(c-(0, 0, half), c+(0, 0, half), ro, edge=1.0)
    t0 = math.radians(phase); rd = np.array([math.cos(t0), math.sin(t0)]); tg = np.array([-rd[1], rd[0]]); pc = c[:2]+rp*rd
    wedge = prism([tuple(pc+rd*1-tg*5.3), tuple(pc+rd*12-tg*9.6), tuple(pc+rd*12+tg*9.6), tuple(pc+rd*1+tg*5.3)], CHAIN_Z-10, CHAIN_Z+10)
    gap = union(cyl((*pc, CHAIN_Z-10), (*pc, CHAIN_Z+10), 5.35), wedge, k=.8)
    f = cut(body, polar(gap, c, (0, 0, 1), n, start=phase), cyl(c-(0, 0, 10), c+(0, 0, 10), hub), k=.4)
    return inter(f, lambda x, y, z: np.hypot(x-c[0], y-c[1])+np.abs(z-c[2])*1.2-(ro+half*1.2-1.0)), c

def chain(K):
    G = 'stock_chain'
    cf, P = chain_path()
    protos = {}; only = K.only; K.only = None
    for outer in (False, True):                      # prototype meshes, shared by all links
        ob = K.cast(f'chain.proto_{"outer" if outer else "inner"}', link_shape(outer), (-9, -9, -14), (PITCH+9, 9, 14), 'chain', G, h=.3, tris=900)
        protos[outer] = ob
    K.only = only
    for i in range(N_LINKS):
        name = f'chain.link{i:03d}'
        if not K.want(name): continue
        a, b = np.r_[P[i], CHAIN_Z], np.r_[P[i+1], CHAIN_Z]; ex = (b-a)/np.linalg.norm(b-a); ey = np.cross((0, 0, 1), ex)
        pr = protos[i % 2 == 1]; ob = K._obj(name, pr.data, None, G, False); ob.matrix_world = bl_matrix(np.c_[ex, ey, (0, 0, 1)], a)
    for ob in protos.values():
        K.made = [o for o in K.made if o is not ob]; bpy.data.objects.remove(ob, do_unlink=True)
    # rear sprocket 45T: ten windows (Bild 23), five nuts on r 66 (Bild 23)
    on_r = [p for p in P if abs(np.linalg.norm(p-AXLE_R[:2])-RP_R) < .3 and p[0] < AXLE_R[0]]
    ph_r = math.degrees(math.atan2(on_r[0][1]-AXLE_R[1], on_r[0][0]-AXLE_R[0])) if on_r else 0.0
    cr = np.array([AXLE_R[0], AXLE_R[1], CHAIN_Z])
    wpts = [(cr[0]+r*math.cos(math.radians(a)), cr[1]+r*math.sin(math.radians(a))) for r, a in ((78, 79), (97, 77), (97, 90), (97, 103), (78, 101))]
    win = polar(prism(round_poly(wpts, 6), CHAIN_Z-10, CHAIN_Z+10), cr, (0, 0, 1), 10, start=90)
    holes = polar(cyl(cr+(0, 66, -10), cr+(0, 66, 10), 5.3), cr, (0, 0, 1), 5, start=90)
    f, c = sprocket(N_R, RP_R, AXLE_R[:2], 3.5, 54, ph_r)
    f = cut(f, win, holes, k=1.2)
    K.cast('chain.sprocket_rear', f, cr-(122, 122, 5), cr+(122, 122, 5), 'chain', G, h=.5, tris=20000)
    for k in range(5):
        t = math.radians(90+72*k)
        K.bolt(f'chain.sprocket_nut{k}', cr+(66*math.cos(t), 66*math.sin(t), -3.5), (0, 0, -1), 10, 'nut', 'steel', G, stub=3)
    # front sprocket 16T with hub collar and nut (mostly behind the engine sprocket cover)
    on_f = [p for p in P if abs(np.linalg.norm(p-cf)-RP_F) < .3 and p[0] > cf[0]]
    ph_f = math.degrees(math.atan2(on_f[0][1]-cf[1], on_f[0][0]-cf[0])) if on_f else 0.0
    f, c = sprocket(N_F, RP_F, cf, 4.0, 13, ph_f)
    f = union(f, cut(cyl(c+(0, 0, 3), c+(0, 0, 10), 22, edge=1.5), cyl(c, c+(0, 0, 12), 13)), k=1)
    K.cast('chain.sprocket_front', f, c-(48, 48, 6), c+(48, 48, 12), 'chain', G, h=.4, tris=12000)
    K.bolt('chain.sprocket_front_nut', c+(0, 0, -4), (0, 0, -1), 20, 'nut', 'steel', G)
    K.mount('chain_front_sprocket', 'chain', (*cf, CHAIN_Z), axis=(0, 0, -1), part='chain.sprocket_front', size='16T 525',
            note='y from the upper run (Bild 23), x from the 108-link loop (taut), +-8 mm')
    K.mount('chain_rear_sprocket_face', 'chain', (*AXLE_R[:2], CHAIN_Z-3.5), axis=(0, 0, -1), part='chain.sprocket_rear', size='45T 525, 5x M10 on r 66')
    return cf, P

# ================================================================================================== guards, hugger
def guards(K, cf, P):
    G = 'stock_rearFender'
    # upper chain guard (Bild 23): front plate (bolts picked z -184), long bar over the chain, diagonal stay to the
    # arm end; plate corners read on plane z -182, bar on plane z -140
    plate = round_poly([(-254, 457), (-370, 469), (-377, 443), (-312, 367), (-296, 362), (-250, 394), (-238, 404)], 8)   # clear of the peg hanger
    K.plate('guard.chain_front', [[tuple(p) for p in plate]], -186, -179, 'trim', G, bevel=1.5)
    bar = round_poly([(-372, 488), (-560, 484), (-707, 476), (-752, 468), (-752, 458), (-707, 452), (-610, 456), (-695, 370), (-678, 366), (-583, 451),
                      (-372, 461)], 5)
    K.plate('guard.chain_upper', [[tuple(p) for p in bar]], -134, -130, 'trim', G, bevel=1.0)
    top = prism(round_poly([(-372, 488), (-707, 476), (-752, 468), (-752, 464), (-707, 472), (-372, 484)], 1.5), -134, -104, edge=1)
    K.cast('guard.chain_upper_top', top, (-756, 460, -136), (-368, 492, -102), 'trim', G, h=.7, tris=6000)
    K.cast('guard.chain_bridge', box((-374, 470, -156), (14, 34, 50), edge=3), (-384, 450, -183), (-364, 490, -129), 'trim', G, h=.7, tris=2000)
    for j, p in enumerate(((-271.2, 392.1), (-298.8, 377.6))):
        K.bolt(f'guard.chain_bolt{j}', (*p, -186), (0, 0, -1), 6, 'flange', 'steel', G)
        K.rod(f'guard.chain_spacer{j}', (*p, -179), (*p, L_OUT(p[0])+1.5), 6, 'black', G, sides=16)
    K.bolt('guard.chain_bolt_rear', (-686, 368, -134), (0, 0, -1), 6, 'flange', 'steel', G)
    # lower chain guide around the lower run near the swingarm front (estimated)
    low = np.array([p for p in P if p[1] < 360 and -400 < p[0] < -200])
    yl = float(np.interp(-300, low[:, 0][np.argsort(low[:, 0])], low[:, 1][np.argsort(low[:, 0])])) if len(low) > 1 else 305.0
    a = math.atan2(low[-1][1]-low[0][1], low[-1][0]-low[0][0]) if len(low) > 1 else .257
    Rg = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])
    g = cut(box((-300, yl, CHAIN_Z), (70, 28, 38), edge=4, R=Rg), box((-300, yl, CHAIN_Z), (90, 18, 29), R=Rg))
    ya = float(np.interp(-300, [-312, -240], [337, 350]))      # left arm underside at x -300 (L_ARM)
    g = union(g, box((-300, (yl+12+ya+2)/2, -132), (16, ya+2-yl-12, 8), edge=2), k=2)      # tab to the arm (estimated)
    K.cast('guard.chain_lower', g, (-345, yl-30, CHAIN_Z-25), (-255, ya+6, CHAIN_Z+21), 'trim', G, h=.6, tris=5000)
    # hugger in front of the rear tyre (Bild 8: front edge from the tyre top down to the swingarm), r 328..331 about
    # the axle, 18..62 deg (Bild 8 top edge at 55-63 deg), side walls r 300..331 (shape estimated)
    def arc_shell(x, y, z):
        r = np.sqrt((x-AXLE_R[0])**2+(y-AXLE_R[1])**2); t = np.degrees(np.arctan2(y-AXLE_R[1], x-AXLE_R[0]))
        return np.maximum(np.maximum(np.abs(r-331.5)-1.6, np.abs(z)-74), np.maximum(18-t, t-62)*5.7)
    def wall(x, y, z):
        r = np.sqrt((x-AXLE_R[0])**2+(y-AXLE_R[1])**2); t = np.degrees(np.arctan2(y-AXLE_R[1], x-AXLE_R[0]))
        return np.maximum(np.maximum(np.maximum(r-331, 300-r), np.abs(np.abs(z)-73.5)-1.5), np.maximum(18-t, t-62)*5.7)
    tab = union(box((-430, 420, 96), (30, 14, 46), edge=2), box((-430, 412, -100), (30, 14, 54), edge=2))
    K.cast('hugger', union(arc_shell, wall, tab, k=3), (-720, 395, -130), (-375, 652, 122), 'trim', G, h=.8, tris=10000)

# ======================================================================================================== build
def build(K):
    fork(K)
    swingarm(K)
    shock(K)
    linkage(K)
    cf, P = chain(K)
    guards(K, cf, P)
