"""Cooling system and front-of-engine ancillaries of the MT-09 2024 (group chassis).

Radiator with real flat tubes and corrugated fins (fine) plus a flat web core behind them, side tanks, filler cap,
fan with shroud on the back, brackets; large black side shrouds L/R with wall thickness, inner louvred webs, screws and
the front indicator holders (the indicators themselves are in lighting.py); coolant hoses with ribbed sleeves and
clamps; horn, regulator/rectifier and leads in front of the engine.
Measured on the calibrated 360 series (refcal): ray/plane cuts of frames 2, 5, 23, 32, 35, tri, cloud sections z=+-160.
"""
import numpy as np
from sdf import spline, round_poly, frame, _unit, _v, inter, cut, union, shell, half, capsule, cyl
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
TUBE_PITCH, TUBE_T, FIN_PITCH = 6.5, 1.8, 1.7   # stripe pitch 4.2 px in the enlarged frame 35 (22.12.2026), 1.5 mm/px
TANK_W = 26.0
def P(s, z, d=0.):
    """point on the core: s mm up the face from the bottom edge, z, d mm behind the front face"""
    b = np.r_[CORE_B, 0]; return b+UP*s-FWD*d+np.array([0, 0, z])
# ---- shrouds: corners triangulated in frames 5, 2, 8, 35, 32 (refcal/curves.points, rms 2-5 px because the edges are rounded) -----
# A, B crease between main face and top facet (rear, front), C, D lower edge (front, rear), E, F upper edge (front, rear)
SHR = {k: np.array(v, float) for k, v in dict(A=(392.4, 651.4, 248.9), B=(476.0, 638.6, 240.1), C=(378.1, 445.4, 206.5), D=(321.8, 448.3, 228.5), E=(514.0, 692.2, 160.0), F=(425.1, 695.1, 232.2)).items()}
SHR_TAB = np.array([352.4, 430.1, 184.0])         # screw in the tab under the lower edge (frames 5, 2, 35, 32)
def shroud_shape():
    """faceted panel: main face and top facet (creases with 4 mm radius), front wall back to the radiator tank, short fold at the rear edge"""
    q = SHR; pl = lambda *pts: (np.mean(pts, 0), np.linalg.svd(np.array(pts)-np.mean(pts, 0))[2][2]*1.)
    def face(pts, out): c, n = pl(*pts); n = n if n@np.array(out, float) > 0 else -n; return half(c, n)
    main = face([q['A'], q['B'], q['C'], q['D']], (0, 0, 1)); top = face([q['A'], q['B'], (q['E']+q['F'])/2, q['A']*.5+q['B']*.5], (0, 1, 1))
    Y, X, Z = np.array([445.4, 638.6, 692.2]), np.array([378.1, 476.0, 514.0]), np.array([206.5, 240.1, 160.0]); xf = lambda y: np.interp(y, Y, X); zf = lambda y: np.interp(y, [445.4, 602.6, 638.6, 692.2], [206.5, 229.0, 240.1, 160.0])
    xr = lambda y: np.interp(y, [448.3, 651.4, 695.1], [321.8, 392.4, 425.1]); front = lambda x, y, z: (x-xf(y)+.42*np.maximum(zf(y)-z, 0))*.82; rear = lambda x, y, z: (xr(y)-x)*.93
    solid = inter(inter(main, top, k=4.), front, k=2.5); solid = inter(solid, rear, k=2.); skin = shell(solid, 2.8); depth = lambda x, y, z: np.maximum(main(x, y, z), top(x, y, z))
    back = lambda x, y, z: np.minimum(np.where(x < xr(y)+4.5, depth(x, y, z)+13, 9.)*-1, 9.)                    # rear fold only 13 mm deep
    inner = lambda x, y, z: np.interp(y, [440, 594, 602, 648, 654, 700], [177., 177., 196., 196., 158., 156.])-z          # inner edge of the front wall, recess in front of the horn (frames 29, 32)
    lo = half((0, 446.5, 0), (0, -1, 0)); hi = half((0, 693.2, 0), (0, 1, 0))
    body = inter(skin, inner, lo, hi, k=.8); fold = lambda x, y, z: np.where(x < xr(y)+3.6, -depth(x, y, z)-13., -9.); body = inter(body, fold)
    m = (q['C']*.55+q['D']*.45); n = np.cross(q['C']-q['D'], SHR_TAB-m); n = n/np.linalg.norm(n); tab = inter(union(capsule(m, SHR_TAB, 15, 9.5), capsule(q['C']*.8+q['D']*.2+(0, 3, 0), q['C']*.2+q['D']*.8+(0, 3, 0), 8, 8), k=8), lambda x, y, z: np.abs((x-SHR_TAB[0])*n[0]+(y-SHR_TAB[1])*n[1]+(z-SHR_TAB[2])*n[2])-1.4)
    return cut(union(body, tab, k=1.5), cyl(SHR_TAB-n*9, SHR_TAB+n*9, 3.2)), n
WEB_Z = 223.5                              # louvred web centre: outside chassis.frame_R (max z 222 at x 295-347, y 540-690), inside the shroud
SIG_BASE = np.array([412.1, 719.3, 200.5])                         # indicator stalk base (lighting.py, tri 29/32)
# ---- engine stubs (interfaces_engine.txt, GESCHÄTZT by the engine agent) ---------------------------------------
PUMP_IN = (np.array([208., 438.5, -214.]), _unit((.985, .165, -.05)), 17.)    # engine stub end, axis, HOSE outer radius (= engine.PUMP_IN, clamp triangulated in 20, 23, 26)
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
    K.add('radiator.tubes', np.array(V), F, 'trim', G, angle=30, fine=True, flip=True)
    V, F = [], []
    nz = int((Z_R-Z_L)/FIN_PITCH*2)
    for a, b in zip(s_rows[:-1], s_rows[1:]):
        lo, hi = a+TUBE_T/2, b-TUBE_T/2; z = np.linspace(Z_L, Z_R, nz+1); s = np.where(np.arange(nz+1) % 2, hi, lo)
        o = len(V); front = [P(si, zi, .6) for si, zi in zip(s, z)]; back = [P(si, zi, DEPTH-.6) for si, zi in zip(s, z)]
        V += front+back; m = nz+1; F += [(o+i, o+i+1, o+m+i+1, o+m+i) for i in range(nz)]
    K.add('radiator.fins', np.array(V), F, 'core', G, angle=180, fine=True)
    # web variant: one flat dark core 2 mm behind the fins' front edges
    c0 = P(0, Z_L, 2.5)
    K.add('radiator.core_web', [c0, c0+np.array([0, 0, Z_R-Z_L]), c0+np.array([0, 0, Z_R-Z_L])+UP*H_CORE, c0+UP*H_CORE], [(3, 2, 1, 0)],
          'black', G, angle=180)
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
        sfx = 'R' if sgn > 0 else 'L'; M = np.array([1, 1, sgn])
        if sgn > 0:
            shape, tn = shroud_shape(); tn = tn if tn[1] < 0 else -tn; K.cast('shroud_R', shape, (312, 416, 150), (524, 698, 260), 'trim', G, h=.8, tris=22000)
            if K.want('shroud_L') and K.get('shroud_R'): K.mirror('shroud_R', 'shroud_L')
        # inner louvred web in the gap between the panel and the frame (frame 5 px 1228-1268, frame 8: ladder with slanted rungs)
        xr = lambda y: float(np.interp(y, [448.3, 651.4, 695.1], [321.8, 392.4, 425.1])); xl = lambda y: 299+(y-450)*.17
        web = round_poly([(xl(452), 452), (xr(452)-4, 452), (xr(676)-4, 676), (xl(676), 676)], 4, 4)
        slots = [round_poly([(xl(y0)+4, y0), (xr(y0+6)-9, y0+6), (xr(y0+19)-9, y0+19), (xl(y0+13)+4, y0+13)], 2, 3) for y0 in np.arange(462, 650, 23)]
        K.plate(f'shroud_web_{sfx}', [web]+slots, sgn*WEB_Z-1.5, sgn*WEB_Z+1.5, 'satin', G, bevel=.5)
        K.plate(f'shroud_web_back_{sfx}', [round_poly([(xl(455)+2, 455), (xr(455)-8, 455), (xr(672)-8, 672), (xl(672)+2, 672)], 4, 4)], sgn*(WEB_Z-7)-.8, sgn*(WEB_Z-7)+.8, 'black', G)          # closes the view through the slots
        # smooth inner panel between the main face and the web (rear edge traced in frames 2, 5, 7, 22.12.2026: median 4 px); runs up to the boot of the indicator
        rows = []
        for y, xa, za, xb, zb in ((449, 324, 215, 302, 217), (482, 336, 219, 316, 222), (517, 348, 222, 325.5, 225), (552, 360, 226, 334, 226.5), (586, 372, 230, 342.6, 228), (621, 384, 234, 351, 230), (651, 395, 237, 358.5, 234), (674, 412, 230, 368, 230), (687, 420, 221, 377, 222), (694, 423, 211, 381, 212)):
            rows.append([(xa+3, y+(y > 660)*2, za), ((xa*2+xb)/3, y, za+2.5), ((xa+xb*2)/3, y, zb+3), (xb+1, y, zb), (xb-3.5, y, zb-6), (xb-4.5, y, zb-20)])
        K.grid(f'shroud_inner_{sfx}', np.array(rows, float)*M, 'satin', G, u=5, v=5, thick=2.5, flip=sgn > 0)
        K.bolt(f'shroud_{sfx}.screw1', (SHR_TAB+tn*1.4)*M, tn*M, 5, 'button', 'dark_steel', G)
        for k, y in enumerate((490, 628)):           # clips in the rear fold, tied to the web
            K.rod(f'shroud_{sfx}.standoff{k+1}', (xr(y)-7, y, sgn*WEB_Z), (xr(y)+2, y, sgn*WEB_Z), 4, 'satin', G, sides=20)
        # indicator holder on the shroud top (stalk base from lighting.py; holder shape GESCHÄTZT)
        b = SIG_BASE*np.array([1, 1, sgn])
        hold = round_poly([(b[0]-26, b[1]-44), (b[0]+18, b[1]-44), (b[0]+14, 698.5), (b[0]-14, 698.5)], [3, 3, 8, 8], 5)   # foot on the tank top
        K.plate(f'signal_holder_{sfx}', [hold], b[2]-11, b[2]+11, 'satin', G, bevel=2)
        K.bolt(f'signal_holder_{sfx}.screw', (b[0]-8, b[1]-32, b[2]+11*sgn), (0, 0, sgn), 5, 'socket', 'dark_steel', G)
    # ------------------------------------------------------------------ coolant hoses
    # right: thermostat -> lower right tank, ribbed sleeve (frame 5 px 1160..1243 / 690..745 at z=165)
    p0, d0, r0 = THERMO_OUT
    right = [p0, p0+d0*18, (226, 430, 168), (234, 398, 168), (258, 378, 168), (290, 380, 170), (320, 402, 172), (334, 430, 176), P(20, Z_R+TANK_W/2, DEPTH/2)+FWD*-6]
    K.hose('hose_right', right, r0, 'hose', G, sides=20)
    q = spline(right, 8); K.hose('hose_right.sleeve', q[12:-10], r0+2.2, 'hose', G, ribs=4.5, depth=.9, smooth=1, sides=20)
    K.clamp('hose_right.clamp1', p0+d0*8, d0, r0+.6, group=G)
    # left lower: radiator outlet -> water pump (frame 23 px 802..838 / 688..704 smooth hose, 754..838 ribbed)
    p1, d1, r1 = PUMP_IN
    left = [P(40, Z_L-TANK_W/2, DEPTH/2), (326, 470, -196), (302, 463, -206), (268, 452, -213), p1+d1*24, p1, p1-d1*14]
    K.hose('hose_left', left, r1, 'hose', G, sides=20)
    K.clamp('hose_left.clamp1', p1-d1*10, d1, r1+.6, group=G)
    # woven sleeve r 13 (frame 23: 764,704 -> 846,792; frames 30, 31: clamp (225, 351, -100), low point (184, 306, -138), 0.3 px)
    ribbed = [P(6, Z_L-TANK_W/2, DEPTH/2), (322, 437, -180), (311, 398, -178), (290, 366, -172), (264, 338, -160), (244, 319, -144)]          # end of the sleeve and elbow triangulated in frames 21, 23, 26 (22.12.)
    K.hose('hose_oilcooler', ribbed, 15.2, 'hose', G, ribs=3.2, depth=.5, sides=28)
    elbow = [(252, 326, -151), (242, 317, -141), (227, 312.5, -119), (218, 326, -96), (216, 352, -87), (215, 368, -86.5)]; K.hose('hose_oilcooler.elbow', elbow, 17.4, 'hose', G, ribs=4.2, depth=.7, sides=32)
    K.rod('hose_oilcooler.neck', (215, 364, -86.6), (166, 404, -88), 13.5, 'casting', G, sides=32)
    # rubber hoses from the two water pipes of the oil cooler (engine.oil_cooler_pipe) up behind the black cover to the block
    for k, a in ((0, 0.), (1, 22.8)):
        o = np.array([.527, .85, 0])*a; K.hose(f'oilcooler_hose.{k}', [np.array(q, float)+o*w for q, w in (((195.5, 301.5, 57), 1), ((198, 310, 67), 1), ((201, 324, 77), 1), ((201, 352, 85), .9), ((184, 398, 87), .6), ((150, 428, 84), .6))], 8.8, 'hose', G, sides=22)
        K.clamp(f'oilcooler_hose.clamp{k}', np.array([197, 306, 62.5])+o, _unit((3.5, 12, 14)), 9.2, group=G)
    K.clamp('hose_oilcooler.clamp1', (216.4, 356, -87), (-.05, 1, .05), 18, group=G); K.clamp('hose_oilcooler.clamp2', (247, 321.5, -146), _unit((-20, -19, 16)), 18, group=G)
    # ------------------------------------------------------------------ horn, regulator, leads (GESCHÄTZT positions)
    # horn behind the recess in the left shroud (rim triangulated in frames 29, 32: left edge (439, 625, -156), r 42 from the visible arc)
    hn = FWD; hc = np.array([CORE_B[0]+(632-CORE_B[1])*UP[0]/UP[1], 632., -198.])+hn*9
    K.lathe('horn', [(0, 0), (39, 0), (41, 1), (42, 3), (42, 6.5), (41, 8.3), (39.3, 8.6), (38, 7.4), (36.5, 6.6), (30, 9), (15, 13), (14, 19), (0, 19.5)], hc, hn, 'black', G, sides=72)
    K.rod('horn.stud', hc-hn*12, hc+hn*1, 6, 'dark_steel', G)
    K.hose('lead_horn', [hc+(1, 30, 26), (437, 676, -166), (438, 694, -146), (430, 708, -110), (414, 716, -70), (402, 722, -34)], 3.2, 'hose', G, sides=10)
