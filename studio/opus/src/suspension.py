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
SHOCK_REAR = np.array([-357.0, 516.2, 0.0])  # rear eye in the round head of the relay arm: frames 3, 5-7, 22, 23, 25 (rms 2.8 px)
SHOCK_FRONT = np.array([-112.5, 610.6, 0.0]) # on the shock axis (21 deg, frames 5 and 23); length estimated, hidden
CROSS = np.array([-82.0, 652.0, 0.0])        # frame cross member carrying the shock mount (= chassis.CROSS, estimated)
RELAY_A = np.array([-352.0, 450.0, 0.0])     # relay arm pivot on the swingarm bracket (estimated)
RELAY_C = np.array([-312.0, 482.0, 0.0])     # tie rod eye on the relay arm (estimated)
TIE_D = np.array([-262.0, 497.0, 0.0])       # tie rod eye on the frame lug (estimated)
REFLECTOR = np.array([594.0, 415.3, 137.7])  # amber reflector face centre (right; left z -138.5)

def fax(y, s=1):
    """point on the fork leg axis at height y (s=1 right, -1 left)"""
    return np.array([FX600+(y-600)*D[0]/D[1], y, s*FZ])
def fh(y): return (y-300)/D[1]               # distance along the fork axis from axle height
def hh(p): return float(np.asarray(p, float)@D)   # height along the steering axis
def steer(h): return HEAD_B+(h-hh(HEAD_B))*D       # steering axis point at height h
H_TOP = (hh(fax(928.5)), hh(fax(949)))       # top clamp along the steering axis: ring 22 mm thick, lower face 928.5 +-2 on the leg axis (frames 2, 5, 26, 29, 35)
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
        prof += [(r(y), fh(y)) for y in (560, 600, 650, 700)] + [(25.9, fh(724)), (26.0, fh(782)), (24.2, fh(800)), (23.2, fh(830)), (23.2, fh(906)), (24.4, fh(916)), (26.0, fh(925)), (26.0, fh(957)), (25.2, fh(959)), (20.0, fh(959))]      # butted: slimmer between the clamps (frames 2, 26, 29, 35)
        K.lathe(f'fork.outer_{n}', prof, base, D, 'anodised', G, sides=64, angle=30)
        K.lathe(f'fork.dust_seal_{n}', [(20.55, fh(495.5)), (21.6, fh(495.8)), (22.4, fh(497.5)), (22.6, fh(499))], base, D, 'hose', G, sides=64)
        K.lathe(f'fork.stanchion_{n}', [(0, fh(360)), (20.5, fh(360)), (20.5, fh(700)), (0, fh(700))], base, D, 'chrome', G, sides=64)
        # top cap (hex, machined) with gold preload adjuster (cockpit photo)
        T = fh(959)            # conical cap with the preload adjuster, bright (frames 23, 26, 29, 35: 17 mm above the tube; photo schalter_rechts_01)
        K.lathe(f'fork.cap_{n}', [(0, T-3), (22.4, T-3), (22.4, T-.4), (22.9, T), (22.9, T+.9), (22.2, T+1.5), (19, T+1.9), (18.6, T+1.5), (18, T+1.5), (17.6, T+2), (11.2, T+3.4), (10.6, T+3.9), (10.6, T+4.6), (10, T+5), (0, T+5)], base, D, 'satin', G, sides=72)
        K.lathe(f'fork.adjuster_{n}', [(0, T+4.6), (8.4, T+4.6), (8.4, T+12.6), (7.6, T+13.8), (5.6, T+14.1), (5.3, T+14.3), (5.3, T+16.6), (4.7, T+17.4), (1.2, T+17.4), (1, T+16.4), (0, T+16.4)], base, D, 'machined', G, sides=72, rfun=lambda t, i: 1+.045*np.cos(6*t)*(i in (1, 2, 3)))
        K.mount(f'fork_seal_{"right" if s > 0 else "left"}', 'forkSeal', fax(497, s), axis=D, forward=FW, part=f'fork.dust_seal_{n}',
                size='41 mm stanchion', note='lower edge of the outer tube / dust seal (Bild 5/23, y 497), axis = fork axis')
    foot(K)
    reflectors(K)
    clamps(K)

# radial caliper mount, triangulated 22.12.2026 in frames 2, 5, 8 (rms 1-2 px): joints caliper / lug, 100 mm apart, axis through the axle. Same numbers in brakes.py
LUG_UP = np.array([597.5, 406.9, 0])         # reflector stay
CAL_U = np.array([-.9755, .2201, 0.])         # from the axle outwards
EAR_UP, EAR_LO, EAR_Z = np.array([619.7, 373.3, 0.]), np.array([597.5, 275.7, 0.]), 95.0
def ax_h(h): return np.array([712.8, 300., FZ])+D*h      # fork axis, h = distance along it from axle height

def _slab4(P, t):
    """flat plate through four (nearly coplanar) points, thickness t"""
    P = np.asarray(P, float); n = _unit(np.cross(P[2]-P[0], P[3]-P[1])); return hull(np.concatenate([P-n*t/2, P+n*t/2]))

def foot(K):
    """forged fork foot (22.12.2026, frames 2, 5, 8, 32, 35 right / 23, 26, 29 left, 0.1-1.2 px): collar d 44 on the stanchion, oval neck 30 x 34
    along the fork axis through the axle boss down to a stub with the damper bolt hole, triangular bracket (plate, gusset, inner flange) carrying the
    radial caliper lugs. Right: one pinch bolt from the front below the axle; left: recess round the axle end, wheel speed sensor. Fender ear: picked bolts"""
    G = 'fork'; u = lambda x, y: (x-712.8)*FW[0]+(y-300)*FW[1]; h = lambda x, y: (x-712.8)*D[0]+(y-300)*D[1]
    def build(right):
        neck = inter(lambda x, y, z: (np.sqrt((u(x, y)/15.2)**2+((z-FZ)/17.0)**2)-1)*15.2, lambda x, y, z: np.abs(h(x, y)-19.5)-51.5, k=2.5)
        collar = cyl(ax_h(59.7), ax_h(105.5), 22.4, edge=1.4); boss = cyl(AXLE_F+(0, 0, 87), AXLE_F+(0, 0, 122.5), 21.9, edge=1.6)
        z0 = np.array([0, 0, EAR_Z]); lug_up = cyl(EAR_UP+z0, EAR_UP+z0-CAL_U*48, 10.6, r2=13.6, edge=1.2); lug_lo = cyl(EAR_LO+z0, EAR_LO+z0-CAL_U*24.5, 10.6, edge=1.6)
        plate = prism(round_poly([(630, 366), (668, 358), (624, 273.5), (607.5, 278)], 3), 82, 93.4, edge=1)
        gusset = _slab4([(660, 356, 90), (623.5, 276, 90), (623.5, 273.6, 101), (675, 350, 119)], 4.6)
        inner = cut(_slab4([(634, 364, 92), (609.5, 279, 92), (611.5, 283, 74.5), (637, 361, 74.5)], 4.6), capsule((621, 341, 82.5), (614, 306, 82.5), 4.2) if False else _slot((629.5, 338, 82.5), (618.5, 303, 82.5), 4.4), k=.8)
        ear = prism(round_poly([(690, 372), (712, 366), (724, 404), (722, 432), (704, 488), (682, 488), (670, 450), (676, 404)], [6, 6, 9, 9, 9, 9, 9, 9]), 95, 108.6, edge=2.5)
        ear_boss = union(*[cyl((x, y, 98), (x, y, 109.6), 8.5, edge=1.2) for x, y in ((689.2, 474.5), (708.3, 423.3))])
        f = union(neck, collar, k=1.2); f = union(f, boss, k=3); f = union(f, plate, gusset, inner, k=1.6); f = union(f, lug_up, lug_lo, k=2.2); f = union(f, ear, ear_boss, k=4)
        f = cut(f, cyl(ax_h(63), ax_h(230), 20.62), cyl(AXLE_F+(0, 0, 60), AXLE_F+(0, 0, 140), 12.6), cyl(ax_h(-36), ax_h(-26), 6.3, edge=.6),
                *[cyl((x, y, 101), (x, y, 122), 2.6) for x, y in ((689.2, 474.5), (708.3, 423.3))], *[cyl(p+z0+CAL_U*5, p+z0-CAL_U*20, 5.2) for p in (EAR_UP, EAR_LO)], k=.5)
        f = cut(f, prism([(690, 330.6), (690, 332.2), (707, 339.9), (707, 338.3)], 119.5, 130), k=.4)              # step line on the outer face of the neck
        if right:
            p = ax_h(-22.7); f = union(f, cyl(p+FW*8, p+FW*17, 8.2, edge=1), k=2); f = cut(f, cyl(p-FW*30, p+FW*30, 4.1), box(ax_h(-27)+FW*7.5, (2.0, 24, 44), R=np.array([FW, D, (0, 0, 1)])), cyl(p+FW*17, p+FW*40, 9), k=.4)
            f = cut(f, cyl(AXLE_F+(0, 0, 121), AXLE_F+(0, 0, 140), 17.6), k=.5)                                       # spot face of the axle head
        else: f = cut(f, ring(AXLE_F+(0, 0, 124), (0, 0, 1), 12.8, 3.6, 14), k=.6)                                   # recess round the axle end
        f = cut(f, cyl(AXLE_F+(0, 0, 40), AXLE_F+(0, 0, 87), 30), k=.6)
        return f
    lo, hi = (582, 256, 70), (752, 500, 129)
    K.cast('fork.foot', build(True), lo, hi, 'anodised', G, h=.75, tris=20000)
    fl = build(False); K.cast('fork.foot.L', lambda x, y, z: fl(x, y, -z), (582, 256, -129), (752, 500, -70), 'anodised', G, h=.75, tris=20000)
    K.bolt('fork.pinch_R0', ax_h(-22.7)+FW*17, FW, 8, 'socket', 'zinc', G)
    # wheel speed sensor on the left foot (23, 26: cable outlet (678, 276.9, -96.9) 0.4 px), aimed at the encoder ring of the hub; stay to the neck with its screw (679, 309)
    q = np.array([677.5, 288.0, 0]); K.cast('fork.abs_sensor', union(cyl(q+(0, 0, -74.5), q+(0, 0, -104), 8.2, edge=1.2), box(q+(1, -5, -98), (15, 16, 13), edge=2), box(q+(2, 14, -91), (18, 30, 5), edge=1.5), k=2), (660, 268, -108), (694, 322, -72), 'trim', G, h=.5, tris=5000)
    K.cast('fork.abs_stay', prism(round_poly([(668, 300), (690, 300), (708, 318), (706, 334), (690, 330), (668, 318)], 4), -89.6, -86, edge=.6), (662, 294, -92), (714, 340, -84), 'anodised', G, h=.6, tris=2500)
    K.bolt('fork.abs_screw', (679, 309.5, -93.5), (0, 0, -1), 6, 'button', 'zinc', G)
    for s, n in ((1, 'R'), (-1, 'L')):
        part = 'fork.foot' if s > 0 else 'fork.foot.L'
        K.mount(f'front_axle_{"right" if s > 0 else "left"}', 'frontSlider', AXLE_F+(0, 0, s*121), axis=(0, 0, s), part=part,
                size='axle 25 mm, hex socket right', note='outer face of the foot boss; axle ends picked z +124.3 / -130.4 (Bild 5/23)')
        for j, (x, y) in enumerate(((689.2, 474.5), (708.3, 423.3))):
            K.mount(f'fork_fender_boss_{"upper" if j == 0 else "lower"}_{"right" if s > 0 else "left"}', 'frontFender', (x, y, s*112.5), axis=(0, 0, s),
                    part=part, size='M6', note='ear face behind the fender blade (estimated from the blade surface); bolt head picked at z +-124.7 (Bild 5/23)')
        for j, p in enumerate((EAR_UP, EAR_LO)):
            K.mount(f'front_caliper_lug_{"upper" if j == 0 else "lower"}_{"right" if s > 0 else "left"}', 'frontCaliper', p+(0, 0, s*EAR_Z), axis=-CAL_U, forward=(0, 0, s),
                    part=part, size='M10, radial 100 mm', note='caliper contact face, triangulated in frames 2, 5, 8 (rms 1-2 px)')

def _slot(a, b, r):
    """slot through a plate standing in the line a-b, normal in the xy plane"""
    a, b = np.asarray(a, float), np.asarray(b, float); d = _unit(b-a); n = np.array([d[1], -d[0], 0.]); L = np.linalg.norm(b-a)
    def f(x, y, z):
        t = np.clip((x-a[0])*d[0]+(y-a[1])*d[1], 0, L); q = np.sqrt(((x-a[0])*d[0]+(y-a[1])*d[1]-t)**2+(z-a[2])**2)-r; return np.maximum(q, np.abs((x-a[0])*n[0]+(y-a[1])*n[1])-9)
    return f

def reflectors(K):
    """amber round reflectors (Bild 5: 1422,717; Bild 23: 577,717), d 45, black rim, bracket to the upper caliper lug"""
    G = 'fork'
    for s, n in ((1, 'R'), (-1, 'L')):
        c = REFLECTOR*np.array([1, 1, s]); ax = (0, 0, s)
        # six wedges tilted alternately: each catches the light differently (Bild 5, 23)
        w = np.linspace(0, 2*np.pi, 61); hw = 1.1*(1-np.abs((w/(np.pi/3)) % 2-1)); R_ = 22.2; V = [c+np.array([0, 0, .7*s])]; F = []
        for t_, h_ in zip(w[:-1], hw[:-1]): V.append(c+np.array([R_*np.cos(t_), R_*np.sin(t_), (h_-.3)*s]))
        for t_ in w[:-1]: V.append(c+np.array([R_*np.cos(t_), R_*np.sin(t_), -4.*s]))
        V.append(c+np.array([0, 0, -4.*s])); m_ = 60
        for i_ in range(m_): j_ = (i_+1) % m_; F += [(0, 1+i_, 1+j_), (1+i_, 1+m_+i_, 1+m_+j_, 1+j_), (1+2*m_, 1+m_+j_, 1+m_+i_)]
        K.add(f'fork.reflector_{n}', V, F, 'amber', G, angle=3, flip=s < 0)
        K.lathe(f'fork.reflector_rim_{n}', [(0, -4.3), (22.4, -4.3), (22.4, .9), (24.2, .5), (24.6, -2), (24.6, -7), (16, -8.5), (0, -8.5)], c, ax, 'trim', G, sides=48)
        br = round_poly([(c[0]-9, c[1]+8), (c[0]+10, c[1]+8), (606, 402), (600, 396), (591, 400)], 4)
        K.plate(f'fork.reflector_bracket_{n}', [[tuple(p) for p in br]], s*123.5, s*129.4, 'anodised', G, bevel=.6)
        # strap from the back of the reflector down to the front of the caliper (frames 2, 26: dark curved strap)
        K.cast(f'fork.reflector_strap_{n}', (lambda g: (lambda x, y, z: g(x, y, z*s)))(union(prism(round_poly([(588, 412), (604, 412), (606, 396), (616, 384), (620, 372), (612, 368), (606, 378), (594, 390)], 4), 111, 114.2, edge=.6), cyl((615, 375.5, 104), (615, 375.5, 117.5), 5.2, edge=.8), k=.8)),
               (582, 362, 102 if s > 0 else -120), (626, 418, 120 if s > 0 else -102), 'anodised', G, h=.6, tris=2500)
        K.rod(f'fork.reflector_spacer_{n}', (LUG_UP[0], LUG_UP[1], s*114), (LUG_UP[0], LUG_UP[1], s*124), 5.5, 'anodised', G, sides=20)

def top_clamp_shape():
    """top clamp (22.12.2026): slim rings r 29 round the tubes, 22 mm thick, tongue in front with the pinch screw in a counterbore (axis tri (448.4, 953.6), outer face |z| 126); arms and stem
    boss are hidden behind the display bracket and estimated. Front edge recessed between the tubes: headlight stay, hoses and stem stay visible there"""
    h0, h1 = H_TOP; o = steer(h0); pl = (o, (0, 0, 1), FW); R = np.array([FW, D, (0, 0, 1)]); hm = (h0+h1)/2
    f = prism(round_poly([(-100, OFFSET+12), (-84, OFFSET+12), (-58, OFFSET+2), (58, OFFSET+2), (84, OFFSET+12), (100, OFFSET+12), (112, OFFSET-12), (104, -4), (46, -34), (0, -40), (-46, -34), (-104, -4), (-112, OFFSET-12)],
                         [6, 12, 14, 14, 12, 6, 6, 12, 16, 16, 16, 12, 6]), 0, h1-h0, edge=3, plane=pl)
    f = union(f, cyl(steer(h0-18), steer(h1), 27, edge=3), k=8); cuts = [cyl(steer(h0-30), steer(h1+5), 15)]
    for s in (1, -1):
        ring_ = cyl(clamp_pt(h0, OFFSET, s*FZ), clamp_pt(h1, OFFSET, s*FZ), 29.2, edge=2.2); tongue = hull([clamp_pt(hm+dh, OFFSET+f_, s*(FZ+dz)) for f_, q in ((16, 10.6), (31.5, 8.2)) for dh in (q, -q) for dz in (-17, 20.5)], k=1.2)
        lug = cyl(clamp_pt(hm, OFFSET+31.5, s*(FZ-17)), clamp_pt(hm, OFFSET+31.5, s*(FZ+20.8)), 9.0, edge=1.2); f = union(f, ring_, k=5); f = union(f, union(tongue, lug, k=1), k=2)
        cuts += [cyl(clamp_pt(h0-5, OFFSET, s*FZ), clamp_pt(h1+5, OFFSET, s*FZ), 26.05), box(clamp_pt(hm, OFFSET+38, s*(FZ-3)), (30, h1-h0+10, 1.6), R=R), cyl(clamp_pt(hm, OFFSET+31.5, s*(FZ+16.2)), clamp_pt(hm, OFFSET+31.5, s*(FZ+30)), 7.0)]
    return cut(f, *cuts, k=.8)

LOW_BOLTS = np.array([(539.2, 768.8, 91.8), (549.2, 749.8, 90.9)])      # heads of the lower pinch bolts (frames 32, 35, 2: rms 0.3-0.5 px)
def low_bolt(j, s): return LOW_BOLTS[j]*(1, 1, s), _unit(FW+np.array([0, 0, s]))
def lower_clamp():
    """lower triple clamp (22.12.2026): stepped rings r 31.2 / 29.8 round the tubes (radius from the gradients in frames 32, 35, 5, 8), two lugs in front of the inner side with
    the pinch bolts, slim arms with an opening back to the stem boss (arms: photographically reconstructed, boss estimated)"""
    h0, h1 = hh(fax(727)), hh(fax(757)); pl = (steer(h0), (0, 0, 1), FW); R = np.array([FW, D, (0, 0, 1)]); parts = []; cuts = [cyl(steer(h0-30), steer(h1+20), 15)]
    for s in (1, -1):
        arm = prism(round_poly([(s*z, f) for z, f in ((92, OFFSET+12), (62, OFFSET-1), (28, 17), (-6, 22), (-6, -26), (24, -25), (70, OFFSET-27), (98, OFFSET-20))][::s], [6, 12, 10, 2, 2, 8, 10, 8]), 0, h1-h0, edge=3.5, plane=pl)
        cuts.append(prism(round_poly([(s*z, f) for z, f in ((72, OFFSET-6), (36, 9), (36, -13), (70, OFFSET-20))][::s], 5), -9, h1-h0+9, edge=2, plane=pl))
        lugs = [cyl(p-n*25, p-n*1.2, 9.2, edge=1.5) for p, n in (low_bolt(0, s), low_bolt(1, s))]
        ring = union(cyl(fax(721.5, s), fax(755.5, s), 31.2, edge=1.6), cyl(fax(750, s), fax(766.5, s), 29.8, edge=1.4), k=.8)
        parts.append(union(ring, union(*lugs, k=5), arm, k=4)); cuts.append(cyl(fax(700, s), fax(790, s), 26.05))
        for j in (0, 1):
            p, n = low_bolt(j, s); cuts.append(cyl(p-n*30, p+n*9, 6.8 if j < 0 else 4.4))
        p, n = low_bolt(0, s); q, _ = low_bolt(1, s); m = _unit(np.cross(n, D)); cuts.append(box((p+q)/2-n*13, (26, 60, 1.6), R=np.array([m, D, n])))
    boss = cyl(steer(h0-12), steer(h1+3), 25, edge=3); return cut(union(*parts, boss, k=5), *cuts, k=.8)

def clamps(K):
    G = 'fork'
    top = top_clamp_shape()
    for s in (1, -1):              # riser bosses up to the cockpit risers (post bottom hh 705, 7.7 mm forward, z +-50.5)
        top = union(top, cyl(clamp_pt(H_TOP[1]-4, 7.7, s*50.5), clamp_pt(RISER_H, 7.7, s*50.5), 19, edge=2.5), k=4)
        top = cut(top, cyl(clamp_pt(H_TOP[1]-10, 7.7, s*50.5), clamp_pt(RISER_H+1, 7.7, s*50.5), 5))
        top = cut(union(top, rib([(453, 955), (464, 960)], *sorted((s*86, s*100)), 15, edge=2), k=3), cyl((466.5, 961.5, s*60), (466.5, 961.5, s*120), 8.05))          # cradle for the display bracket
    c = steer(sum(H_TOP)/2)
    K.cast('fork.top_clamp', top, c-(88, 84, 139), c+(88, 84, 139), 'satin', G, h=.7, tris=26000)
    c = steer(sum(H_LOW)/2)
    K.cast('fork.lower_clamp', lower_clamp(), c-(60, 62, 142), c+(80, 66, 142), 'satin', G, h=.7, tris=26000)
    for s, n in ((1, 'R'), (-1, 'L')):
        for nm, hs in (('top', [sum(H_TOP)/2]), ('low', [0, 1])):
            for j, h in enumerate(hs):         # pinch bolts across the outer slit, heads forward
                K.bolt(f'fork.{nm}_pinch_{n}{j}', *((clamp_pt(h, OFFSET+31.5, s*(FZ+16.2)), (0, 0, s)) if nm == 'top' else low_bolt(h, s)), 8, 'socket', 'dark_steel' if nm == 'top' else 'steel', G)
        K.mount(f'riser_{"right" if s > 0 else "left"}', 'riser', clamp_pt(RISER_H, 7.7, s*50.5), axis=D, forward=FW, part='fork.top_clamp', size='M10 (estimated)',
                note='top of the riser boss = underside of the cockpit riser (BAR_C 369/1007, z +-50.5)')
    K.lathe('fork.stem_nut', [(0, H_TOP[1]), (21, H_TOP[1]), (21, H_TOP[1]+11), (19.5, H_TOP[1]+12.5), (0, H_TOP[1]+12.5)],
            steer(0), D, 'steel', G, sides=6, start=30, origin=steer(H_TOP[1]))
    K.rod('fork.stem', steer(hh(fax(727))-11), steer(H_TOP[1]), 14.9, 'steel', G, fine=True)
    # bearing ring nut between the head tube top (chassis HEAD_B, h 624.75) and the top clamp (estimated)
    K.lathe('fork.stem_ring_nut', [(15.2, 626), (22.5, 626), (22.5, 635), (21.5, 636), (15.2, 636)], steer(0), D, 'steel', G, sides=48, closed=True)

# ===================================================================================================== swingarm
def interp(xs, v):
    o = np.argsort(xs); xs = np.asarray(xs, float)[o]; v = np.asarray(v, float)[o]
    return lambda x: np.interp(x, xs, v)

# swingarm arms, measured 22.12.2026: edge lines in frames 5 and 23, relief from the stereo cloud (|z|, median spread 2-6 mm)
#        x     top  z_top crease z_cr  facet z_fac bottom
ARM_R = [(-762, 338, 128, 315, 131.5, 292, 130, 289), (-705, 352, 129, 315, 133, 289, 131, 283), (-667, 362, 128, 316, 135, 291, 130, 284), (-640, 365, 127, 317, 138, 295, 129, 287),
         (-615, 377, 126, 319, 141, 299, 129, 290), (-590, 391, 125, 325, 143, 303, 130, 295), (-565, 404, 124, 331, 145, 308, 132, 302), (-540, 417, 125, 338, 149, 314, 135, 309),
         (-515, 431, 126, 347, 152, 319, 137, 315), (-490, 445, 126, 356, 154, 326, 136, 321), (-465, 454, 124, 366, 155.5, 333, 138, 327), (-440, 463, 120, 377, 155, 340, 138, 333),
         (-415, 470, 119, 390, 150, 349, 137, 340), (-390, 471, 119, 406, 144, 358, 136, 345), (-365, 471, 119, 419, 139, 363, 134, 348), (-335, 468, 119, 425, 135, 365, 131, 351), (-260, 446, 118, 428, 124, 366, 120, 357)]
ARM_L = [(-762, 340, 157, 304, 160.5, 290, 159, 286), (-705, 350, 157, 304, 161.5, 283, 159, 279), (-667, 358, 156, 305, 163, 285, 157, 280), (-640, 366, 157, 307, 167, 290, 152, 284),
         (-615, 373, 157, 310, 170, 292, 146, 286), (-590, 380, 157, 313, 171.5, 293, 140, 287), (-565, 385, 156, 317, 172.5, 293, 136, 288), (-540, 391, 156, 321, 173.5, 294, 135, 289),
         (-515, 396, 155, 323, 175, 295, 136, 290), (-490, 402, 152, 325, 175, 297, 140, 292), (-465, 407, 147, 331, 172, 300, 143, 295), (-440, 411, 142, 345, 168, 305, 138, 300),
         (-415, 413, 139, 366, 162, 310, 131, 305), (-390, 413, 137, 384, 153, 315, 126, 310), (-365, 414, 134, 395, 146, 322, 124, 316), (-335, 414, 131, 398, 140, 332, 124, 324), (-260, 422, 122, 402, 128, 350, 122, 344)]
ADJ_R = np.array([[math.cos(.131), math.sin(.131), 0], [-math.sin(.131), math.cos(.131), 0], [0, 0, 1.]])          # the slot and the adjuster block rise 7.5 degrees to the front
def arm(T, z_in, pu):
    """outer half of one arm for |z|: height field with a crease (upper face falls inwards to the top edge, lower face falls back below the crease), weld ring and adjuster boss"""
    A = np.array(T, float); X = A[:, 0]; o = np.argsort(X); X, A = X[o], A[o]; m = [(A[2:, j]-A[:-2, j])/(X[2:]-X[:-2]) for j in range(8)]; m = [np.r_[(A[1, j]-A[0, j])/(X[1]-X[0]), m[j], (A[-1, j]-A[-2, j])/(X[-1]-X[-2])] for j in range(8)]
    def col(j, x):          # cubic Hermite through the stations
        i = np.clip(np.searchsorted(X, x)-1, 0, len(X)-2); h = X[i+1]-X[i]; t = np.clip((x-X[i])/h, 0, 1); a, b = A[i, j], A[i+1, j]
        return a*(1+2*t)*(1-t)**2+m[j][i]*h*t*(1-t)**2+b*t*t*(3-2*t)+m[j][i+1]*h*t*t*(t-1)
    def f(x, y, z):
        c = [col(j, x) for j in range(1, 8)]; yt, zt, yc, zc, yf, zf, yb = c; u = np.maximum(y-yc, 0)/(yt-yc); d = np.maximum(yc-y, 0)/(yc-yf); u = np.minimum(u, 1.3); d = np.minimum(d, 1.5)
        zo = zc-(zc-zt)*u**pu-(zc-zf)*(.5*d+.5*d*d); w = np.maximum(0., 1-((x+667)/4.8)**2); zo = zo+w*(1.6+.5*np.cos((y-300)*1.35))
        r = 7.; a, b = (z-zo)*.82, np.maximum(y-yt-w*1.4, yb-w*1.2-y)*.9          # outer face, top and bottom edge with 7 mm radius
        q = np.minimum(np.maximum(a, b)+r, 0)+np.sqrt(np.maximum(a+r, 0)**2+np.maximum(b+r, 0)**2)-r
        return np.maximum(q, z_in(x)-z)
    return f
XS = [-150, -250, -268, -300, -470, -630, -700, -760]
R_IN, R_OUT = interp(XS, [100, 100, 118, 120, 116, 117, 119, 119]), interp(XS, [126, 128, 168, 170, 155, 143, 130, 130])
L_IN = interp(XS, [100, 100, 124, 124, 123, 127, 128, 128])

def swingarm(K):
    G = 'swingarm'
    end = lambda g, s: inter(g, lambda x, y, z: np.maximum(-766-x, x+236), k=4)
    boss = lambda y0, z0, r: capsule((-672, y0, z0), (-629, y0, z0), r)          # housing of the chain adjuster bolt behind the weld
    ra, la = union(arm(ARM_R, R_IN, 1.6), inter(boss(326, 132, 12), lambda x, y, z: 121-z), k=2.5), union(arm(ARM_L, L_IN, 1.35), inter(boss(327, 158.5, 12.5), lambda x, y, z: 129-z), k=2.5)
    right = end(ra, 1); left = end(lambda x, y, z: la(x, y, -z), -1)
    pivot = union(cyl(PIVOT+(0, 0, -60), PIVOT+(0, 0, 118), 31, edge=3), cyl(PIVOT+(0, 0, -122), PIVOT+(0, 0, -55), 25, edge=3), k=4)
    cross = box((-262, 398, 0), (100, 64, 236), edge=10)
    bracket = union(*[prism(round_poly([(-318, 418), (-300, 440), (-336, 464), (-364, 464), (-374, 440)], 6), s*14-5, s*14+5, edge=2) for s in (1, -1)])
    stand = [cut(rib([(-666, 275), (-668, 292)], a, b, 17.4, edge=1.2), cyl((-666, 275, c), (-666, 275, d), 4.2), k=.4) for a, b, c, d in ((119, 131.5, 117, 134), (-157, -140, -160, -138))]          # bosses for the paddock stand bobbins (frames 5, 23)
    body = union(union(right, left, pivot, cross, bracket, k=8), *stand, k=2)
    tyre = lambda x, y, z: np.maximum(np.sqrt((x-AXLE_R[0])**2+(y-AXLE_R[1])**2)-335, np.abs(z)-104)    # only between the arms (inner z +119/-128)
    body = cut(body, tyre, k=1.5)
    body = cut(body, cyl(PIVOT-(0, 0, 130), PIVOT+(0, 0, 130), 12.5), cyl(RELAY_A-(0, 0, 25), RELAY_A+(0, 0, 25), 5.5),
               *[box((-712, 315.4, s*143), (76, 46.6, 70), edge=1, R=ADJ_R) for s in (1, -1)])        # pivot bore, relay bolt, axle slots
    K.cast('swingarm.body', body, (-772, 262, -186), (-150, 480, 182), 'frame', G, h=1.0, tris=70000)
    # chain adjusters (square block, adjusting bolt with lock nut) and scale notches, both sides
    for s, n in ((1, 'R'), (-1, 'L')):
        zo_, zi_ = (133., 119) if s > 0 else (-162.5, -128); zm = (zo_+zi_)/2; zb = 128. if s > 0 else -156.; at_ = lambda t: (-715+t*ADJ_R[0, 0], 315+t*ADJ_R[0, 1]+2., zb)
        K.cast(f'swingarm.adjuster_{n}', cut(box((-715, 315, zm), (47.5, 44.6, abs(zo_-zi_)), edge=1.2, R=ADJ_R), cyl((-715, 315, zm-40), (-715, 315, zm+40), 12.6)),
               (-745, 286, min(zo_, zi_)-3), (-685, 344, max(zo_, zi_)+3), 'casting', G, h=.5, tris=2500)
        K.rod(f'swingarm.adjust_bolt_{n}', at_(22), at_(47), 4, 'zinc', G, sides=16)
        K.bolt(f'swingarm.adjust_nut_{n}', at_(36), (-ADJ_R[0, 0], -ADJ_R[0, 1], 0), 8, 'hex', 'zinc', G)
    # chain slider on the left pivot area (black plastic), brake hose clips on the right arm
    slider = inter(shell(union(cyl(PIVOT+(0, 0, -128), PIVOT+(0, 0, -98), 29), prism([(-190, 400), (-330, 404), (-330, 422), (-190, 430)], -128, -98), k=5), 4.5),
                   lambda x, y, z: 390-y)
    K.cast('swingarm.chain_slider', slider, (-340, 386, -134), (-150, 438, -92), 'trim', G, h=.6, tris=6000)
    for i, (x, y) in enumerate(((-450, 440), (-560, 408))):
        K.cast(f'swingarm.hose_clip{i}', union(box((x, y+12, 124), (14, 24, 4), edge=1.2), cyl((x, y+26, 118), (x, y+26, 132), 6.5, edge=1.5), k=2),
               (x-12, y-2, 116), (x+12, y+36, 134), 'trim', G, h=.4, tris=2500)
    K.mount('swingarm_pivot', 'lowering', PIVOT, axis=(0, 0, 1), tol=16, part='swingarm.body', size='pivot shaft', note='= chassis PIVOT, nut face z 160.7 (pick Bild 5)')

# ======================================================================================================= shock
def shock(K):
    G = 'swingarm'
    a = SHOCK_REAR; b = SHOCK_FRONT; L = np.linalg.norm(b-a); u = (b-a)/L; e1, e2 = frame(u)[:2]
    P = lambda s: a+u*s; up = _unit(np.array([-u[1], u[0], 0.])); ez = np.array([0., 0., 1.])
    # measured 22.12.2026 in frames 3, 5, 7, 8, 23: black body r 21.7 with a chamfered end, bright notched preload ring, light spring (wire 11, mean r 29, pitch 22-28)
    K.lathe('shock.body', [(0, 15), (11, 15), (21.7, 26), (21.7, 88), (0, 88)], a, u, 'black', G, sides=64)
    K.lathe('shock.shaft', [(0, 86), (6.5, 86), (6.5, 228), (0, 228)], a, u, 'steel', G, sides=32)
    K.lathe('shock.bump_rubber', [(0, 166), (11, 166), (12.5, 170), (12.5, 214), (0, 214)], a, u, 'hose', G, sides=32, fine=True)
    K.lathe('shock.lock_ring', [(21, 87.5), (29.5, 87.5), (29.5, 94), (21, 94)], a, u, 'zinc', G, sides=12)
    slots = [box(P(97)+30.5*(np.cos(w)*up+np.sin(w)*ez), (9, 6, 9), edge=.6, R=np.stack([u, np.cos(w)*up+np.sin(w)*ez, np.cross(u, np.cos(w)*up+np.sin(w)*ez)])) for w in np.arange(9)*2*np.pi/9]
    K.cast('shock.preload_collar', cut(cyl(P(94.6), P(110.5), 33, edge=1.2), cyl(P(90), P(115), 21.2), *slots, k=.4), P(102)-(36, 38, 36), P(102)+(36, 38, 36), 'zinc', G, h=.6, tris=7000)
    K.lathe('shock.spring_seat', [(9, 217), (34.5, 217), (34.5, 222), (14, 227), (9, 227)], a, u, 'anodised', G, sides=48)
    turn = np.linspace(-.35, 4.35, 160); st = np.interp(turn, [-.35, 0, 1, 2, 3, 4, 4.35], [114.5, 116.3, 134, 160.5, 186, 209, 211])
    K.pipe('shock.spring', [P(q)+29*(np.cos(2*np.pi*w)*up+np.sin(2*np.pi*w)*ez) for q, w in zip(st, turn)], 5.5, 'alloy', G, smooth=1, sides=16)
    rear = cut(union(cyl(a-(0, 0, 11), a+(0, 0, 11), 13, edge=2), cyl(a, a+u*22, 10), k=3), cyl(a-(0, 0, 15), a+(0, 0, 15), 5.3))
    rear = inter(rear, lambda x, y, z: np.abs(z)-10.6)          # play in the clevis of the relay arm
    K.cast('shock.eye_rear', rear, a-(32, 32, 18), a+(40, 40, 18), 'anodised', G, h=.5, tris=5000)
    front = cut(union(cyl(b-(0, 0, 11), b+(0, 0, 11), 13, edge=2), cyl(b, b-u*30, 11), cyl(b-u*32, b-u*18, 15, edge=2), k=3), cyl(b-(0, 0, 15), b+(0, 0, 15), 5))
    K.cast('shock.eye_front', front, b-(40, 40, 16), b+(32, 32, 16), 'anodised', G, h=.5, tris=5000)
    for p, n, w in ((a, 'rear', 19), (b, 'front', 26)):          # w = outer face of the clevis (relay arm / shock mount)
        K.rod(f'shock.bolt_{n}', p-(0, 0, w+2), p+(0, 0, w+5), 5, 'steel', G, sides=16)
        K.bolt(f'shock.nut_{n}', p+(0, 0, w), (0, 0, 1), 10, 'nut', 'steel', G)
        K.mount(f'shock_eye_{n}', 'lowering', p, axis=(0, 0, 1), forward=u, part=f'shock.eye_{n}', tol=20, size='M10',
                note='rear eye triangulated, front eye estimated on the measured axis (21 deg)')

def linkage(K):
    """relay arm on the swingarm bracket and two tie rods to a frame lug (positions estimated, hidden in all frames)"""
    G = 'swingarm'; A, B, C, Dd = RELAY_A, SHOCK_REAR, RELAY_C, TIE_D
    tri = union(*[capsule(p, q, 11) for p, q in ((A, B), (B, C), (C, A))])
    plate = inter(union(tri, prism([tuple(A[:2]), tuple(B[:2]), tuple(C[:2])], -1, 1), k=4), slab(-8.5, 8.5), k=1.5)
    clevis = cut(union(cyl(B-(0, 0, 19), B+(0, 0, 19), 17, edge=2.5), inter(capsule(B, (A+C)/2, 11), slab(-19, 19)), k=2), box(B, (34, 34, 22.5)))
    arm = union(plate, clevis, cyl(A-(0, 0, 8.5), A+(0, 0, 8.5), 13, edge=1.5), cyl(C-(0, 0, 15), C+(0, 0, 15), 11, edge=1.5), k=2)
    us = _unit(SHOCK_FRONT-SHOCK_REAR)
    arm = cut(arm, *[cyl(p-(0, 0, 25), p+(0, 0, 25), 5) for p in (A, B, C)], cyl(B+us*14.2, B+us*120, 25))     # clear of the shock body
    K.cast('link.relay_arm', arm, np.minimum(np.minimum(A, B), C)-(20, 20, 21), np.maximum(np.maximum(A, B), C)+(20, 20, 21), 'casting', G, h=.5, tris=8000)
    for s, n in ((1, 'R'), (-1, 'L')):
        z0 = s*20.0
        rod = union(capsule(C+(0, 0, z0), Dd+(0, 0, z0), 7), cyl(C+(0, 0, z0-3.5), C+(0, 0, z0+3.5), 11, edge=1), cyl(Dd+(0, 0, z0-3.5), Dd+(0, 0, z0+3.5), 11, edge=1), k=3)
        rod = cut(inter(rod, slab(z0-3.5, z0+3.5)), *[cyl(p+(0, 0, z0-6), p+(0, 0, z0+6), 5) for p in (C, Dd)])
        K.cast(f'link.tie_rod_{n}', rod, np.minimum(C, Dd)+(-14, -14, z0-5), np.maximum(C, Dd)+(14, 14, z0+5), 'casting', G, h=.4, tris=4000)
    # frame lug below the shock (spring bottom y ~532 at x -250) on a cross tube between the pivot plates (inner faces
    # z +140.4 / -140.5 at (-236, 507)); all estimated, hidden in every frame
    lug = cut(union(box((-255, 501, 0), (20, 30, 30), edge=4), cyl(TIE_D-(0, 0, 15), TIE_D+(0, 0, 15), 13, edge=2), k=4), cyl(TIE_D-(0, 0, 20), TIE_D+(0, 0, 20), 5.4))
    K.cast('link.frame_lug', lug, (-280, 480, -20), (-240, 520, 20), 'frame', 'chassis', h=.6, tris=4000)
    K.cast('link.frame_tube', cyl((-236, 507, -140.6), (-236, 507, 140.6), 11, edge=1.5), (-250, 493, -145), (-222, 521, 145), 'frame', 'chassis', h=.8, tris=3000)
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
    K.mount('chain_front_sprocket', 'chain', (*cf, CHAIN_Z), axis=(0, 0, -1), tol=16, part='chain.sprocket_front', size='16T 525',
            note='y from the upper run (Bild 23), x from the 108-link loop (taut), +-8 mm')
    K.mount('chain_rear_sprocket_face', 'chain', (*AXLE_R[:2], CHAIN_Z-3.5), axis=(0, 0, -1), part='chain.sprocket_rear', size='45T 525, 5x M10 on r 66')
    return cf, P

# ================================================================================================== guards, hugger
def guards(K, cf, P):
    G = 'stock_rearFender'
    # upper chain guard (Bild 23): front plate (bolts picked z -184), long bar over the chain, diagonal stay to the
    # arm end; plate corners read on plane z -182, bar on plane z -140
    gp = lambda x, y: -188.2+np.maximum(0., (y-411)*.42+(-262-x)*.045)          # front face: flat round the two bolts, leaning inwards towards the bar
    out = [(-340, 474.5), (-387, 464.5), (-311, 380), (-299, 372.5), (-284, 374), (-258.5, 400), (-257.5, 424)]
    pf = prism(round_poly(out, [5, 5, 9, 9, 9, 9, 9], n=4), -192, -120, edge=0); fr = lambda x, y, z: smax_(gp(x, y)-z, z-gp(x, y)-3.2)
    smax_ = lambda a, b: np.maximum(a, b)
    K.cast('guard.chain_front', inter(pf, fr, k=1.6), (-394, 366, -190), (-250, 481, -140), 'frame', G, h=.6, tris=9000)
    # bar with the forked stay down to the bolt on the swingarm tab, traced 22.12.2026 in frame 23 (0.5 px) on the plane z -134; the rear part of the bar lies 1.5 mm deeper
    out = [(-329, 490.4), (-594, 490.2), (-606.2, 489.6), (-606.2, 486.2), (-645.4, 452.7), (-675.1, 421), (-700.5, 399.8), (-708, 386), (-709.5, 373), (-704, 363), (-695, 360.5), (-685.5, 364), (-681.5, 372), (-690, 377),
           (-641.3, 397.7), (-594.7, 419.9), (-554.5, 442.2), (-531.2, 455.9), (-510.1, 466.3), (-444.4, 469.2), (-371, 470), (-352, 464), (-318, 465)]
    out[11:14] = [(-687, 365.5), (-683.5, 374.5), (-672, 383)]
    hole = [(-573.5, 465), (-578.5, 469), (-596.5, 469.3), (-609.4, 460.2), (-645.4, 431.6), (-675.1, 406.1), (-670.5, 402), (-598.9, 446)]
    K.plate('guard.chain_upper', [[tuple(p) for p in round_poly(out, [3, 1, 1, 1, 20, 20, 14, 8, 8, 6, 6, 6, 6, 8, 60, 60, 60, 30, 20, 20, 8, 8, 3])], [tuple(p) for p in round_poly(hole, [3, 3, 4, 14, 40, 2.5, 2.5, 40])][::-1]], -134.6, -130, 'trim', G, bevel=.9)
    K.plate('guard.chain_upper_rear', [[tuple(p) for p in round_poly([(-588, 490), (-707, 487), (-752, 476), (-752, 466), (-721, 475), (-640, 472.8), (-588, 472)], [1, 6, 4, 4, 8, 8, 1])]], -133.1, -130.2, 'trim', G, bevel=.8)
    top = prism(round_poly([(-329, 491.4), (-594, 491.2), (-707, 488), (-753, 476.8), (-753, 472.2), (-707, 483.6), (-594, 487), (-329, 487.2)], 1), -135.3, -104, edge=.8)
    K.cast('guard.chain_upper_top', top, (-758, 466, -138), (-325, 496, -102), 'trim', G, h=.7, tris=7000)
    K.cast('guard.chain_bridge', box((-350, 463, -148), (26, 9, 33), edge=2), (-365, 456, -166), (-335, 470, -130), 'trim', G, h=.7, tris=2000)
    b = np.array([-696.4, 373.3, -134.6]); K.lathe('guard.chain_washer', [(0, 0), (11.6, 0), (11.6, 2.4), (10.4, 3.4), (0, 3.4)], b, (0, 0, -1), 'black', G, sides=56); K.bolt('guard.chain_bolt_rear', b-(0, 0, 3.4), (0, 0, -1), 8, 'button', 'dark_steel', G)
    K.cast('swingarm.guard_tab', prism(round_poly([(-711, 344), (-680, 344), (-685, 372), (-696.4, 384), (-708, 372)], [1, 1, 8, 9, 8]), -130, -127.2, edge=.6), (-716, 340, -132), (-676, 388, -125), 'frame', 'swingarm', h=.6, tris=1500)      # welded tab carrying the stay
    # lower chain guide around the lower run near the swingarm front (estimated)
    low = np.array([p for p in P if p[1] < 360 and -400 < p[0] < -200])
    yl = float(np.interp(-300, low[:, 0][np.argsort(low[:, 0])], low[:, 1][np.argsort(low[:, 0])])) if len(low) > 1 else 305.0
    a = math.atan2(low[-1][1]-low[0][1], low[-1][0]-low[0][0]) if len(low) > 1 else .257
    Rg = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])
    g = cut(box((-300, yl, CHAIN_Z), (70, 28, 38), edge=4, R=Rg), box((-300, yl, CHAIN_Z), (90, 18, 29), R=Rg))
    ya = float(np.interp(-300, [-312, -240], [337, 350]))      # left arm underside at x -300 (L_ARM)
    g = union(g, box((-299, (yl+10+355)/2, CHAIN_Z+16.8), (60, 355-yl-10, 4.4), edge=1), k=2)      # inner wall runs up to the underside of the arm (dark plate above the chain in frame 20)
    K.cast('guard.chain_lower', g, (-345, yl-30, CHAIN_Z-25), (-255, 362, CHAIN_Z+21), 'trim', G, h=.6, tris=5000)
    # hugger (22.12.2026): rim triangulated as a space curve in frames 7, 8, 11 and 18, 20 (rms 0.2 px); crown measured against the background in frames 3-10 and 18-25 (z -65, -40, 15, 85). Crown radius over the angle around the axle, cross-section
    # over z (further forward on the chain side), upper edge with rounded corners; the right wall follows the shoulder of the tyre
    zz = np.linspace(-114, 114, 229); w = np.exp(-.5*(np.arange(-9, 10)/3.)**2); w /= w.sum()
    pp = np.convolve(np.pad(np.interp(zz, [-104, -99, -92, -82, -76, -70, -40, -12, 16, 36, 60, 75, 85, 92, 97, 104, 108], [-51, -41, -31.5, -20.5, -14, -10, -2, 0, -1.5, -7, -12, -15, -19, -27, -32.5, -45, -62]), 9, 'edge'), w, 'valid'); cz = 1/np.sqrt(1+np.gradient(pp, zz)**2)
    rim = lambda z: np.interp(z, [-85, -81.5, -76.5, -70.8, -55, -30, 30, 45, 57.8, 73.1, 82, 86], [95, 49.9, 53.8, 56.2, 58.2, 59.2, 59.4, 59.2, 58, 54, 51.4, 95]); dpp = np.gradient(pp, zz)
    def wall_end(r, R, t, z, s, Tk, Zk):      # end of the side walls: cut square to the sheet (a cut at constant z leaves a ragged knife edge)
        zl = np.interp(t, Tk, Zk)*s; return s*((z-zl)+(r-R-np.interp(zl, zz, pp))*np.interp(zl, zz, dpp))*np.interp(zl, zz, cz)
    def hug(x, y, z):
        dx, dy = x-AXLE_R[0], y-AXLE_R[1]; r = np.sqrt(dx*dx+dy*dy); t = np.degrees(np.arctan2(dy, dx)); R = np.interp(t, [12, 28, 30, 33, 41, 49, 63], [384, 375, 368, 352, 345.5, 343, 344])
        e = (rim(z)-t)*5.9; q = (r-R-np.interp(z, zz, pp))*np.interp(z, zz, cz)
        sheet = vmax(np.abs(q)-1.7-.7*np.exp(-(e/3.5)**2), -e, (24-t)*5.9, wall_end(r, R, t, z, 1, [36, 36.9, 41.4, 45.7, 50.1, 54, 58.3], [108, 104.8, 97, 92.2, 86.2, 73.1, 57.8]), wall_end(r, R, t, z, -1, [39, 39.3, 43.8, 49.9, 54.3, 58.3], [101.5, 97.6, 88.7, 81.5, 76.5, 70.8]))
        side = vmax(np.abs(z-105.)-1.7, 262-r, r-R+37, (24-t)*5.9, (t-36)*5.9, 452-y)
        return np.minimum(sheet, side)
    legs = [union(capsule((-398, 470, s*74), (-430, 420, s*96), 7), box((-430, 420 if s > 0 else 412, s*98), (30, 14, 50), edge=2), k=3) for s in (1, -1)]
    K.cast('hugger', union(hug, *legs, k=3), (-660, 398, -130), (-352, 640, 126), 'trim', G, h=1.0, tris=26000)

# ======================================================================================================== build
def build(K):
    fork(K)
    swingarm(K)
    shock(K)
    linkage(K)
    cf, P = chain(K)
    guards(K, cf, P)
