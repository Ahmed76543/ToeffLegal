"""Cooling system and front-of-engine ancillaries of the MT-09 2024 (group chassis).

Radiator with real flat tubes and corrugated fins (fine) plus a flat web core behind them, side tanks, filler cap,
fan with shroud on the back, brackets; large black side shrouds L/R with wall thickness, inner louvred webs, screws and
the front indicator holders (the indicators themselves are in lighting.py); coolant hoses with ribbed sleeves and
clamps; horn, regulator/rectifier and leads in front of the engine.
Measured on the calibrated 360 series (refcal): ray/plane cuts of frames 2, 5, 23, 32, 35, tri, cloud sections z=+-160.
"""
import numpy as np
from sdf import spline, round_poly, frame, _unit, _v
from kit import to_bl, from_bl
from mathutils import Vector
G = 'chassis'

# ---- radiator (frame 32 core extents cut at x=390: y 440..662, z -187..170; frames 2/35 corner reprojection;
#      inclination from the shroud front edge tri (427,458,240)->(473,649,221) and cloud lines z=+-160) ----------
CORE_B = np.array([370., 445.])            # front face, bottom edge (x, y)
CORE_T = np.array([420., 660.])            # front face, top edge (x, y)
Z_R, Z_L = 170.0, -187.0                   # finned width
DEPTH = 30.0                               # core depth (typ. MT-09 core 30 mm, GESCHÄTZT)
UP = _unit(np.r_[CORE_T-CORE_B, 0]); FWD = np.array([UP[1], -UP[0], 0.])    # in-plane up, face normal (forward)
H_CORE = float(np.linalg.norm(CORE_T-CORE_B))
TUBE_PITCH, TUBE_T, FIN_PITCH = 7.6, 1.8, 1.7   # frame 32/35 stripe pitch ~5.4 px at 1.41 mm/px
TANK_W = 26.0
def P(s, z, d=0.):
    """point on the core: s mm up the face from the bottom edge, z, d mm behind the front face"""
    b = np.r_[CORE_B, 0]; return b+UP*s-FWD*d+np.array([0, 0, z])
# ---- shrouds (frame 5 at z=228 / frame 23 at z=-228 ray-plane cuts, frame 32 px 820..900) ----------------------
SHR = dict(top_rear=(346, 684), top_front=(490, 690), bot_front=(405, 447), bot_rear=(322, 438))
SHR_Z = dict(lip=158, front=196, edge=234, mid=246, rear=238)     # cross-section (frame 32: inner edge px 885-900)
WEB_Z = 223.5                              # louvred web centre: outside chassis.frame_R (max z 222 at x 295-347, y 540-690), inside the shroud
SIG_BASE = np.array([412.1, 719.3, 200.5])                         # indicator stalk base (lighting.py, tri 29/32)
# ---- engine stubs (interfaces_engine.txt, GESCHÄTZT by the engine agent) ---------------------------------------
PUMP_IN = (np.array([212., 451., -213.]), _unit((1, 0, 0)), 17.)    # engine stub end, axis, HOSE outer radius (stub OD 27, interfaces_engine.txt 2nd ed.)
THERMO_OUT = (np.array([215., 455., 125.]), _unit((.3, .3, .9)), 13.)

def build(K):
    s_rows = np.arange(4, H_CORE-4, TUBE_PITCH)
    zs = (Z_L, Z_R)
    # ------------------------------------------------------------------ core: flat tubes + corrugated fins (fine)
    V, F = [], []
    def box(c0, a, b, c):     # box from corner c0 spanned by vectors a, b, c
        o = len(V); V.extend([c0, c0+a, c0+a+b, c0+b, c0+c, c0+a+c, c0+a+b+c, c0+b+c])
        F.extend([(o, o+3, o+2, o+1), (o+4, o+5, o+6, o+7), (o, o+1, o+5, o+4), (o+1, o+2, o+6, o+5), (o+2, o+3, o+7, o+6), (o+3, o+0, o+4, o+7)])
    for s in s_rows:
        box(P(s-TUBE_T/2, Z_L, DEPTH), np.array([0, 0, Z_R-Z_L]), UP*TUBE_T, FWD*DEPTH)
    K.add('radiator.tubes', np.array(V), F, 'alloy', G, angle=30, fine=True, flip=True)
    V, F = [], []
    nz = int((Z_R-Z_L)/FIN_PITCH*2)
    for a, b in zip(s_rows[:-1], s_rows[1:]):
        lo, hi = a+TUBE_T/2, b-TUBE_T/2; z = np.linspace(Z_L, Z_R, nz+1); s = np.where(np.arange(nz+1) % 2, hi, lo)
        o = len(V); front = [P(si, zi, .6) for si, zi in zip(s, z)]; back = [P(si, zi, DEPTH-.6) for si, zi in zip(s, z)]
        V += front+back; m = nz+1; F += [(o+i, o+i+1, o+m+i+1, o+m+i) for i in range(nz)]
    K.add('radiator.fins', np.array(V), F, 'core', G, angle=180, fine=True)
    # web variant: one flat dark core 2 mm behind the fins' front edges
    c0 = P(0, Z_L, 2.5)
    K.add('radiator.core_web', [c0, c0+np.array([0, 0, Z_R-Z_L]), c0+np.array([0, 0, Z_R-Z_L])+UP*H_CORE, c0+UP*H_CORE], [(0, 1, 2, 3)],
          'core', G, angle=180)
    # header / footer plates, side tanks
    for nm, s0 in (('radiator.plate_low', -6), ('radiator.plate_top', H_CORE)):
        V, F = [], []; box(P(s0, Z_L-TANK_W, DEPTH+3), np.array([0, 0, Z_R-Z_L+2*TANK_W]), UP*6, FWD*(DEPTH+3)); K.add(nm, np.array(V), F, 'black', G, bevel=1.2, flip=True)
    for nm, za, zb in (('radiator.tank_R', Z_R, Z_R+TANK_W), ('radiator.tank_L', Z_L-TANK_W, Z_L)):
        V, F = [], []; box(P(-10, za, DEPTH+6), np.array([0, 0, zb-za]), UP*(H_CORE+20), FWD*(DEPTH+8)); K.add(nm, np.array(V), F, 'satin', G, bevel=4, seg=3, flip=True)
    # filler neck and cap on the left tank (frame 32 px 1110-1133 / 560-580 -> y ~650, z ~-175..-190)
    cap = P(H_CORE+10, Z_L-TANK_W/2, DEPTH/2)
    K.rod('radiator.filler_neck', cap-UP*4, cap+UP*14, 11, 'alloy', G)
    K.lathe('radiator.cap', [(0, 0), (19, 0), (19.5, 1.5), (19.5, 5), (17, 9), (9, 11), (0, 11)], cap+UP*14, UP, 'iron', G, sides=48,
            rfun=lambda t, i: 1+.05*(np.cos(16*t) > 0)*(i in (2, 3)))
    # fan shroud (Zarge) and fan on the back of the core, left of centre (GESCHÄTZT: hidden in all frames)
    fc = P(H_CORE*.48, -40, DEPTH+2)
    K.lathe('radiator.fan_shroud', [(118, 0), (121, 0), (121, 4), (109, 7), (105, 25), (101, 25), (104, 7), (116, 3)], fc, -FWD, 'black', G,
            sides=64, closed=True)
    K.lathe('radiator.fan_motor', [(0, 26), (34, 26), (36, 30), (36, 52), (33, 56), (0, 56)], fc, -FWD, 'iron', G, sides=48)
    K.lathe('radiator.fan_hub', [(0, 11), (36, 11), (39, 13), (39, 25), (35, 27), (0, 27)], fc, -FWD, 'black', G, sides=48)   # carries the blades
    for i in range(7):    # blades
        a = i*2*np.pi/7; u, v, n = frame(-FWD)
        d = np.cos(a)*u+np.sin(a)*v; e = np.cross(n, d)
        pts = [fc+n*(14+k*2)+d*r+e*(r*.35-k*6) for k in (0, 1) for r in (36, 92)]
        K.add(f'radiator.fan_blade{i+1}', [pts[0], pts[1], pts[3], pts[2]], [(0, 1, 2, 3)], 'black', G, thick=1.5, angle=180)
    for i, (a, b) in enumerate(((-30, 80), (210, 80), (90, 104))):     # struts to the shroud ring
        u, v, n = frame(-FWD); d = np.cos(np.deg2rad(a))*u+np.sin(np.deg2rad(a))*v
        K.rod(f'radiator.fan_strut{i+1}', fc+n*40+d*34, fc+n*20+d*b, 3, 'black', G, sides=12)
    # brackets: upper rubber-mounted lugs on both tanks to the frame (GESCHÄTZT), lower pins to the crankcase lugs
    for sfx, z in (('R', Z_R+TANK_W/2), ('L', Z_L-TANK_W/2)):
        top = P(H_CORE-30, z, DEPTH+6)
        lug = [top, top-FWD*30+UP*8]
        K.rod(f'radiator.lug_{sfx}', lug[0], lug[1], 7, 'black', G, sides=24)
        K.lathe(f'radiator.grommet_{sfx}', [(4, -6), (10, -6), (11, -4), (11, 4), (10, 6), (4, 6)], lug[1], (0, 0, 1), 'hose', G, sides=32)
        K.bolt(f'radiator.bolt_{sfx}', lug[1]+np.array([0, 0, 6 if z > 0 else -6]), (0, 0, 1 if z > 0 else -1), 6, 'flange', 'dark_steel', G)
        K.mount(f'radiator_mount_{sfx}', 'radiatorGuard', lug[1], axis=(0, 0, 1 if z > 0 else -1), forward=FWD, part=f'radiator.lug_{sfx}', size='M6',
                note='upper radiator mount (rubber), GESCHÄTZT ±10 mm: tank edge measured, lug hidden behind the shroud')
        low = P(8, z, DEPTH/2)
        K.rod(f'radiator.pin_{sfx}', low, low-UP*22-FWD*6, 5, 'black', G, sides=20)
    K.mount('radiator_front_centre', 'radiatorGuard', P(H_CORE/2, (Z_L+Z_R)/2, 0), axis=FWD, forward=UP, part='radiator.core_web',
            note=f'centre of the finned front face; face {Z_R-Z_L:.0f} x {H_CORE:.0f} mm, inclined {np.degrees(np.arctan2(UP[0], UP[1])):.0f} deg top forward')
    # ------------------------------------------------------------------ side shrouds
    for sgn in (1, -1):
        sfx = 'R' if sgn > 0 else 'L'; rows = []
        tr, tf, bf, br = (np.array(SHR[k], float) for k in ('top_rear', 'top_front', 'bot_front', 'bot_rear'))
        for t in np.linspace(0, 1, 7):
            f_ = tf+(bf-tf)*t; r_ = tr+(br-tr)*t; bulge = 4*np.sin(np.pi*t)        # outer face slightly convex
            row = [(f_[0]-26, f_[1], SHR_Z['lip']), (f_[0]-6, f_[1], SHR_Z['front']), (f_[0]-14, f_[1], SHR_Z['edge']+bulge*.5),
                   (f_[0]*.55+r_[0]*.45, f_[1]*.55+r_[1]*.45, SHR_Z['mid']+bulge), (r_[0]+10, r_[1], SHR_Z['rear']+bulge*.5), (r_[0], r_[1], SHR_Z['rear']-10)]
            rows.append([(x, y, z*sgn) for x, y, z in row])
        K.grid(f'shroud_{sfx}', rows, 'trim', G, u=4, v=4, sharp_cols=(2,), thick=3.0, flip=sgn < 0, angle=40, subsurf=1)
        # inner louvred web between panel and frame (frame 5 px 1222-1250, black slotted part)
        web = round_poly([(300, 450), (330, 452), (352, 676), (322, 672)], 4, 4)
        slots = [round_poly([(xo+4, y0), (xo+20, y0), (xo+21, y0+8), (xo+5, y0+8)], 2, 3)
                 for y0 in np.arange(472, 650, 18) for xo in [304+(y0-450)*.105]]
        K.plate(f'shroud_web_{sfx}', [web]+slots, sgn*WEB_Z-1.5, sgn*WEB_Z+1.5, 'satin', G, bevel=.5)
        sh = K.get(f'shroud_{sfx}'); T = K.bvh([sh]) if sh else None
        def hit(x, y, z0, dz):                     # first shroud surface along z from z0 (bike mm), None if missed
            if T is None: return None
            r = T.ray_cast(Vector(to_bl((x, y, z0)).tolist()), Vector((0, -dz, 0)))
            return None if r[0] is None else (from_bl(np.array(r[0][:])), np.array([r[1][0], r[1][2], -r[1][1]]))
        for k, (x, y) in enumerate(((330, 470), (350, 668), (426, 560))):   # est.; 3rd on the front flank
            o = hit(x, y, sgn*320, -sgn)            # outer face from outside
            p, n = (o[0], _unit(o[1])) if o else (np.array([x, y, sgn*(SHR_Z['rear']+(SHR_Z['mid']-SHR_Z['rear'])*.5+3.5)]), np.array([0, 0, sgn]))
            K.bolt(f'shroud_{sfx}.screw{k+1}', p, n, 5, 'button', 'dark_steel', G)
            i = hit(x, y, sgn*(WEB_Z+2), sgn) if k < 2 else None   # screws 1/2 go through a standoff into the louvred web
            if i is not None and abs(i[0][2]) < abs(p[2]):
                K.rod(f'shroud_{sfx}.standoff{k+1}', (x, y, sgn*(WEB_Z+1)), i[0]+np.array([0, 0, sgn*.8]), 5, 'satin', G, sides=20)
        # indicator holder on the shroud top (stalk base from lighting.py; holder shape GESCHÄTZT)
        b = SIG_BASE*np.array([1, 1, sgn])
        hold = round_poly([(b[0]-26, b[1]-44), (b[0]+18, b[1]-44), (b[0]+14, b[1]), (b[0]-14, b[1])], [3, 3, 8, 8], 5)   # foot on the tank top
        K.plate(f'signal_holder_{sfx}', [hold], b[2]-11, b[2]+11, 'satin', G, bevel=2)
        K.bolt(f'signal_holder_{sfx}.screw', (b[0]-12, b[1]-20, b[2]+11*sgn), (0, 0, sgn), 5, 'socket', 'dark_steel', G)
    # ------------------------------------------------------------------ coolant hoses
    # right: thermostat -> lower right tank, ribbed sleeve (frame 5 px 1160..1243 / 690..745 at z=165)
    p0, d0, r0 = THERMO_OUT
    right = [p0, p0+d0*18, (226, 430, 168), (234, 398, 168), (258, 378, 168), (290, 380, 170), (320, 402, 172), (334, 430, 176), P(20, Z_R+TANK_W/2, DEPTH/2)+FWD*-6]
    K.hose('hose_right', right, r0, 'hose', G, sides=20)
    q = spline(right, 8); K.hose('hose_right.sleeve', q[12:-10], r0+2.2, 'hose', G, ribs=4.5, depth=.9, smooth=1, sides=20)
    K.clamp('hose_right.clamp1', p0+d0*8, d0, r0+.6, group=G)
    # left lower: radiator outlet -> water pump (frame 23 px 802..838 / 688..704 smooth hose, 754..838 ribbed)
    p1, d1, r1 = PUMP_IN
    left = [P(40, Z_L-TANK_W/2, DEPTH/2), (330, 470, -207), (298, 464, -211), (262, 455, -213), p1+d1*24, p1, p1-d1*14]
    K.hose('hose_left', left, r1, 'hose', G, sides=20)
    K.clamp('hose_left.clamp1', p1-d1*10, d1, r1+.6, group=G)
    ribbed = [P(6, Z_L-TANK_W/2, DEPTH/2), (335, 428, -192), (306, 344, -186), (283, 321, -182), (248, 315, -172), (213, 327, -150), (196, 340, -128)]
    K.hose('hose_oilcooler', ribbed, 10, 'hose', G, ribs=4.5, depth=.8, sides=20)
    K.clamp('hose_oilcooler.clamp1', np.array(ribbed[-1])+(8, -4, -10), _unit(np.array(ribbed[-2])-np.array(ribbed[-1])), 10.6, group=G)
    # ------------------------------------------------------------------ horn, regulator, leads (GESCHÄTZT positions)
    hc = np.array([450., 600., -110.]); hn = _unit((1, -.35, .2))      # GESCHÄTZT; left of brakes.line_frontL (z -79..-10 here)
    ob = hc-hn*25; Lb = ob[0]-(CORE_B[0]+(ob[1]-CORE_B[1])*UP[0]/UP[1])+1.5              # bracket reaches 1.5 mm into the core face
    K.lathe('horn', [(0, 0), (40, 0), (42, 3), (42, 14), (36, 20), (14, 22), (14, 28), (0, 28)], hc, hn, 'black', G, sides=48)
    K.lathe('horn.grille', [(0, -1), (30, -1), (30, 0), (0, 0)], hc, hn, 'iron', G, sides=48)
    K.plate('horn.bracket', [round_poly([(-8, -Lb), (8, -Lb), (8, 30), (-8, 30)], 3, 3)], -1, 1, 'dark_steel', G, plane=(hc-hn*25, (0, 1, 0), (1, 0, 0)))
    rc = np.array([444., 657., 68.])          # GESCHÄTZT; box x 420-468, y 617-697, z 40-60: >= 2 mm below suspension.fork.lower_clamp (bottom y 700 at x 460), in front of the radiator (x <= 417.6), above brakes.line_frontR
    K.add('regulator', *(lambda c: ([c+np.array(v) for v in [(-24, -40, -28), (24, -40, -28), (24, 40, -28), (-24, 40, -28), (-24, -40, -8), (24, -40, -8), (24, 40, -8), (-24, 40, -8)]],
          [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]))(rc), 'alloy', G, bevel=2)
    for k in range(9):
        z0 = rc[2]-8; x0 = rc[0]-20+k*5
        V = [(x0, rc[1]-38, z0), (x0+1.6, rc[1]-38, z0), (x0+1.6, rc[1]+38, z0), (x0, rc[1]+38, z0)]
        K.add(f'regulator.fin{k+1}', V, [(0, 1, 2, 3)], 'alloy', G, thick=-7, angle=180, fine=True)
    for nm, path in (('lead_horn', [hc+hn*3+(0, 0, 12), hc-hn*12+(0, 0, 12), (440, 640, -30), (420, 690, -10), (404, 724, 16)]),
                     ('lead_regulator', [rc+(12, -34, -18), (456, 600, 40), (446, 585, 30)]),     # down beside lead_loom (old route ran into chassis.frame_R)
                     ('lead_loom', [rc+(0, -36, -20), P(190, 30, -9), P(150, 10, -2.8), P(100, -15, -2.8), P(40, -35, -2.8)])):
        K.hose(nm, path, 3.2, 'hose', G, sides=10)
