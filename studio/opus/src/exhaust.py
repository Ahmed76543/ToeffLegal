"""Stock 3-into-1 exhaust of the MT-09 2024 (group stock_exhaust).

Measured on the calibrated 360 series with refcal (tri / ray-plane cuts / curve triangulation, see constants).
Frames: 2, 5, 8, 11 right, 17, 20, 23, 26 left, 13-15 rear. Bike frame mm: x forward, y up, z right.
Parts: header flanges + studs + nuts, three header tubes, 3-1 merge collector, downpipe bend with slip-joint band,
two lambda sensors with leads, catalyst can (round -> box transition), under-engine silencer box (lower tray with
facets + upper hump, side shells joined by a lap seam), stamped hanger plates, outlet covers with louvred dishes,
twin tailpipes, screws, weld beads (scaled ellipsoids) on every seam.
"""
import numpy as np, re
from pathlib import Path
import sdf
from sdf import spline, round_poly, frame, _unit, _v, union, inter, cut, tube, cyl, half, prism

G = 'stock_exhaust'
HERE = Path(__file__).resolve().parent

# ---- engine interface (src/interfaces_engine.txt, ESTIMATED by the engine agent +-10 mm) --------------------------
PORTS = [np.array([245., 518., z]) for z in (87., 0., -87.)]
PORT_DIR = _unit((0.64, -0.77, 0))
def _read_ports():
    global PORTS, PORT_DIR
    f = HERE/'interfaces_engine.txt'
    if not f.exists(): return
    t = f.read_text(encoding='utf8'); m = re.findall(r'Zyl\.[^\n]*?Mitte \(([-\d. ,]+)\)\s+Richtung \(([-\d. ,]+)\)', t)
    if len(m) == 3:
        PORTS = [np.array([float(a) for a in p.split(',')]) for p, _ in m]; PORT_DIR = _unit([float(a) for a in m[0][1].split(',')])
_read_ports()

R_HDR = 19.0                     # header OD 38 (frame 5 px 1199-1224 at y=437 -> 36 mm + glare; detail photos)
# header centres where they become visible under the radiator: cloud sections y=440 / 380 / 330
HDR_440 = [(290, 440, 80), (290, 440, 8), (288, 440, -55)]
HDR_380 = [(303, 380, 50), (304, 380, 6), (303, 380, -30)]
MERGE = np.array([304., 322., -9.])   # crotch of the 3-1 collector; front edge x 334 from y 320 to 375 (frames 4, 5, 23, 24)
# downpipe elbow: centre line and radius fitted to 871 outline points in 15 frames (1-7, 20-27; median residual 0.46 mm, 22.12.2026).
# It widens from OD 65 at the joint ring to OD 79 at the catalyst ring.
DOWN = [(292.2, 300.7, -18.4), (286.5, 280.9, -31.7), (277.7, 256.6, -43.7), (261.3, 234.5, -48.3), (236.7, 215.5, -46.7), (206.8, 207.2, -29.2), (174.8, 203.4, -8.8), (144.2, 199.6, 13.9)]
R_DOWN = [34.6, 32.7, 34.4, 38.6, 40.5, 39.6, 39.6, 39.6]
RING_A, T_A = np.array([284.8, 275.5, -34.]), np.array([-.25, -.9, -.36])/np.linalg.norm((-.25, -.9, -.36))     # joint collector -> elbow (frames 2, 5, 23)
RING_B, R_B = np.array(DOWN[-1]), R_DOWN[-1]                # weld ring elbow -> catalyst
# silencer box section (ring traces x=-32 / -152 in frames 2, 8, 20, 26, ray-plane cuts)
ZR, ZL = 104.0, -86.0            # side walls (seam tri: z 105 / -82 on the bead)
Y_BOT = 143.0                    # flat bottom in front (A ring trace 2/8)
Y_TOP = 238.0                    # tray top (frame 5 silhouette 234 at z 85)
X_FRONT = -19.5                  # front face of the box = second weld ring A2 (tri x -19.5 / -32)
X_A1, X_C = -32.0, -152.0
# side outline of the box (frame 5 silhouettes, ray/plane z=100 and z=0): hump front edge (-244,221)->(-297,306),
# rear edge (-388,221)->(-354,328), rear bottom (-392,212)->(-306,149)
SIDE = [(X_FRONT, 120), (X_FRONT, Y_TOP), (-238, Y_TOP), (-300, 326), (-352, 334), (-383, 280), (-394, 214), (-386, 197),
        (-362, 172), (-332, 152), (-300, 146), (-240, 120)]
SIDE_R = [3, 6, 30, 26, 30, 26, 12, 30, 45, 40, 30, 0]
# lap seam of the upper/lower shells (curve triangulation frames 2/5/8/11 and 17/20/23, err < 1.5 px)
SEAM_XY = [(-150, 201), (-175, 200), (-200, 200.5), (-230, 202), (-245, 204.5), (-260, 206.6), (-275, 209), (-290, 212.3),
           (-305, 216.3), (-320, 220.6), (-334, 226), (-349, 231.3), (-363, 238.5), (-374, 244)]
# outlet covers: top edge (curve tri 5/8/11 resp. 17/20/23), screws and tailpipe mouths (tri, rms < .6 px)
COVER_TOP_R = [(-207, 150, 55), (-230, 160, 70), (-258, 171, 85), (-295, 180, 99), (-332, 189, 104), (-366, 194, 104)]
COVER_TOP_L = [(-210, 151, -57), (-226, 159, -64), (-257, 175, -71), (-292, 184, -79), (-325, 191, -84), (-366, 196, -85)]
SCREWS_R = [(-221.3, 152.5, 48.3), (-327.1, 162.9, 26.2)]
SCREWS_L = [(-216.3, 152.8, -45.4), (-326.5, 162.4, -20.6)]
TAIL_R, TAIL_L = np.array([-288.7, 153.7, 46.8]), np.array([-292.8, 153.7, -49.0])
R_TAIL = 17.0                    # tailpipe OD 34 (end ellipse 11.7 px half axis in frame 8 / 20)
SENSOR_R = np.array([24., 213., 101.])   # lambda boss on the catalyst (tri 5/2/8 rms 1.1)
N_L = np.array([-.193, .463, -.865])/np.linalg.norm((-.193, .463, -.865))     # axis of the front lambda sensor = normal of its flat pocket
SENSOR_L = np.array([260.6, 225.9, -67.9])  # foot of the front lambda sensor on the pocket (tri 23/26, 1.9 px)
HANGER = np.array([-123.8, 254.5, 134.6])  # bolt through the right footrest bracket into the hanger (tri 5/2 rms .6)
BOLT2 = np.array([-229.7, 253.9, 124.5])   # second footrest-bracket bolt above the hump (tri 5/2 rms .8)

def lerp(xs, ys, x): return np.interp(x, xs, ys)
def sump_clear(p):
    """keep the catalyst right of the engine's oil sump (engine.py: deep sump on the left, x -16..103, right wall z -6 at
    y 162 .. +20 at y 247; cloud x 20-70 and frame 23 show the sump outboard of the can) with 3 mm gap: soft max on z"""
    p = np.array(p, float); x, y, z = p[:, 0], p[:, 1], p[:, 2]
    zl = -3.0+0.306*(y-162); w = np.clip((122-x)/16, 0, 1); k = 4.0
    p[:, 2] = z+(zl+k*np.logaddexp(0, (z-zl)/k)-z)*w; return p
def smax(a, b, k):
    if k <= 0: return np.maximum(a, b)
    h = np.maximum(k-np.abs(a-b), 0)/k; return np.maximum(a, b)+h*h*k*.25

# ---- silencer box as a distance field -----------------------------------------------------------------------
def _cover_plane(pts):
    p = np.asarray(pts, float); c = p.mean(0); n = np.linalg.svd(p-c)[2][2]
    return c, n if n[1] < 0 else -n       # outward = downward-ish
def box_field():
    cR, nR = _cover_plane(COVER_TOP_R+SCREWS_R); cL, nL = _cover_plane(COVER_TOP_L+SCREWS_L)
    def chamfer(x, y, z, side):
        # front facet (ring traces): wall corner (zw, 188 R / 178 L) to bottom corner (+-48, 143);
        # rear facet = cover plane. Linear blend between x=-165 and x=-215.
        s = np.clip((-x-165)/50, 0, 1)
        if side > 0: zw, yc, zb = ZR, 188.0, 50.0; c, n = cR, nR
        else: zw, yc, zb = ZL, 178.0, -48.0; c, n = cL, nL
        dz, dy = zb-zw, Y_BOT-yc; nz, ny = (-dy, dz) if side > 0 else (dy, -dz); L = np.hypot(nz, ny)
        front = ((z-zw)*nz+(y-yc)*ny)/L
        rear = (x-c[0])*n[0]+(y-c[1])*n[1]+(z-c[2])*n[2]+2.0       # box skin 2 mm under the cover
        return front*(1-s)+rear*s
    def sec(x, y, z):
        d = smax(z-ZR, ZL-z, 10)
        d = smax(d, Y_BOT-y, 6)
        d = smax(d, chamfer(x, y, z, 1), 9); d = smax(d, chamfer(x, y, z, -1), 9)
        return d
    side = prism(round_poly(SIDE, SIDE_R, 6), -200, 200)
    rear = prism(round_poly([(X_FRONT+40, -ZR), (X_FRONT+40, -ZL), (-400, -ZL), (-400, -ZR)], [0, 0, 42, 42], 8), 0, 600,
                 plane=((0, 0, 0), (1, 0, 0), (0, 0, -1)))
    def f(x, y, z):
        return smax(smax(sec(x, y, z), side(x, y, z), 14), rear(x, y, z), 10)
    return f, (cR, nR), (cL, nL)

# ---- helpers ----------------------------------------------------------------------------------------------
def to_surface(f, p, it=6):
    p = np.array(p, float)
    for _ in range(it): g = sdf.gradient(f, p, .2); p = p-g*f(*p.T)[:, None]
    return p
def loop_on(f, centre, u, v, n=96, R=260):
    """closed curve where the plane (centre,u,v) cuts the surface of f: bisection along rays from the centre"""
    c, u, v = _v(centre), _unit(u), _unit(v); t = np.arange(n)*2*np.pi/n; d = np.outer(np.cos(t), u)+np.outer(np.sin(t), v)
    lo, hi = np.zeros(n), np.full(n, float(R))
    for _ in range(40):
        m = (lo+hi)/2; q = c+d*m[:, None]; inside = f(*q.T) < 0; lo = np.where(inside, m, lo); hi = np.where(inside, hi, m)
    return c+d*lo[:, None]
def resample(p, step, closed=False):
    p = np.asarray(p, float); p = np.vstack([p, p[:1]]) if closed else p
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; t = np.arange(0, s[-1]-(step*.5 if closed else 0), step)
    return np.stack([np.interp(t, s, p[:, i]) for i in range(3)], 1)
_SPH = None
def weld(K, name, pts, nrm, w=6.0, h=1.0, pitch=2.2, closed=False, fine=True, mat='weld'):
    """TIG/MIG bead: overlapping flattened ellipsoids ('ripples') along a curve lying on a surface with normals nrm"""
    global _SPH
    if not K.want(name): return None
    p = resample(pts, pitch, closed)
    if len(p) < 3: print('  weld', name, 'too short'); return None
    q = np.asarray(pts, float); j = np.argmin(((p[:, None]-q[None])**2).sum(-1), 1)
    N = np.asarray(nrm, float)[j]; N /= np.linalg.norm(N, axis=1, keepdims=True)
    T = np.gradient(p, axis=0); T[0], T[-1] = (p[1]-p[0]), (p[-1]-p[-2])
    if closed: T = np.roll(p, -1, 0)-np.roll(p, 1, 0)
    T = T-N*(T*N).sum(1, keepdims=True); T /= np.linalg.norm(T, axis=1, keepdims=True)+1e-9; B = np.cross(N, T)
    if _SPH is None:
        a = np.linspace(-np.pi/2, np.pi/2, 6)[1:-1]; b = np.arange(8)*2*np.pi/8
        V = [(0, 0, -1)]+[(np.cos(x)*np.cos(y), np.cos(x)*np.sin(y), np.sin(x)) for x in a for y in b]+[(0, 0, 1)]; F = []
        for i in range(8): F.append((0, 1+(i+1) % 8, 1+i))
        for r in range(len(a)-1):
            for i in range(8): o = 1+r*8; F.append((o+i, o+(i+1) % 8, o+8+(i+1) % 8, o+8+i))
        o = 1+(len(a)-1)*8; top = len(V)-1
        for i in range(8): F.append((o+i, o+(i+1) % 8, top))
        _SPH = (np.array(V, float), F)
    V0, F0 = _SPH; V, F = [], []; rng = np.random.default_rng(len(p))
    for i in range(len(p)):
        s = 1+.08*rng.standard_normal()
        V.append(p[i]+N[i]*h*.15+np.outer(V0[:, 0], T[i]*pitch*.95)+np.outer(V0[:, 1], B[i]*w/2*s)+np.outer(V0[:, 2], N[i]*h))
        F += [tuple(k+i*len(V0) for k in f) for f in F0]
    return K.add(name, np.concatenate(V), F, mat, G, angle=180, fine=fine)
def flat_bead(K, name, pts, nrm, w=4.5, h=1.0, closed=False):
    """smooth low-poly bead under the ripples (web model)"""
    p = resample(pts, 3, closed); src = np.asarray(pts, float); j = np.argmin(((p[:, None]-src[None])**2).sum(-1), 1)
    N = np.asarray(nrm, float)[j]; N /= np.linalg.norm(N, axis=1, keepdims=True); q = p+N*h*.2
    if closed: q = np.vstack([q, q[:1]])
    return K.pipe(name, q, w*.46, 'weld', G, smooth=1, sides=6, cap=not closed, section=[(np.cos(a)*.45, np.sin(a)) for a in np.arange(6)*np.pi/3])

def build(K):
    f_box, (cR, nR), (cL, nL) = box_field()
    # -------------------------------------------------------------------------------- headers + flanges
    paths = []
    for i, (P, a, b) in enumerate(zip(PORTS, HDR_440, HDR_380)):
        d = PORT_DIR; c = [P, P+d*22, a, b, MERGE+(np.array(b)-MERGE)*.35]
        p = spline(c, 10); paths.append(p)
        up = p[p[:, 1] >= 368]                # tube part above the cast merge
        K.pipe(f'header_{i+1}', up, R_HDR, 'bronze', G, smooth=1, sides=32, cap=False)
        # spigot collar + flange plate with two M8 studs (upper-inner / lower-outer per interface file)
        u, v, n = frame(d, (0, 1, 0))
        K.rod(f'header_{i+1}.collar', P-d*1.0, P+d*14, 23.5, 'bronze', G, r2=21, edge=1.5)
        # two-stud plate round the collar (hole 48 needs a 58 mm wide centre), same footprint as the head pad in engine.py
        fl = round_poly([(-46, -10), (-46, 10), (-24, 29), (24, 29), (46, 10), (46, -10), (24, -29), (-24, -29)], [10, 10, 14, 14, 10, 10, 14, 14], 6)
        rot = np.deg2rad(35); ax = np.cos(rot)*u+np.sin(rot)*v; bx = np.cross(d, ax)
        K.plate(f'header_{i+1}.flange', [fl, [(np.cos(t)*24, np.sin(t)*24) for t in np.arange(24)*np.pi/12]], 0, 8, 'iron', G,
                plane=(P-d*1, ax, bx), bevel=1.2)
        for k, sgn in enumerate((-1, 1)):
            s = P+ax*36*sgn+d*8
            K.rod(f'header_{i+1}.stud{k+1}', s-d*10, s+d*14, 4, 'steel', G, sides=16)
            K.bolt(f'header_{i+1}.nut{k+1}', s, d, 8, 'nut', 'steel', G, stub=5)
        K.mount(f'exhaust_port_{i+1}', 'exhaust', P, axis=d, forward=(0, 0, 1), part=f'header_{i+1}.flange', size='2x M8 stud',
                note='flange face centre, axis = gas flow; GESCHÄTZT ±10 mm (Kopf verdeckt, interfaces_engine.txt)')
    # -------------------------------------------------------------------------------- 3-1 collector (cast)
    segs = [tube(p[(p[:, 1] <= 372) & (p[:, 1] >= MERGE[1]-4)], R_HDR) for p in paths]
    cc = spline([(305, 372, 4), (303, 352, -2), (299, 328, -9.5), DOWN[0], RING_A+T_A*4], 8)          # one smooth cone, so that no rings show in the reflections
    body = union(union(*segs, k=5), tube(cc, np.interp(np.linspace(0, 4, len(cc)), range(5), [25, 32, 34.8, 34.2, 33.3])), k=7)
    K.cast('collector', inter(body, half(RING_A, T_A)), (225, 250, -90), (360, 420, 100), 'bronze', G, h=.8, tris=30000)
    # -------------------------------------------------------------------------------- elbow of two pressed half shells, joint ring
    dp = spline(DOWN, 10); rad = np.interp(np.linspace(0, len(DOWN)-1, len(dp)), np.arange(len(DOWN)), R_DOWN); tB = _unit(dp[-1]-dp[-2])
    pocket = inter(half(SENSOR_L, -N_L), half(RING_A+T_A*13, -T_A))                # flat pressed into the left shell for the lambda sensor
    K.cast('downpipe', cut(inter(tube(dp, rad), half(RING_A-T_A*2, -T_A), half(RING_B+tB*.5, tB)), pocket, k=2.2), (90, 145, -100), (325, 310, 70), 'bronze', G, h=.8, tris=42000)
    K.lathe('downpipe.band', [(33.3, -7.5), (34.6, -7), (34.6, -2.5), (33.3, -2)], RING_A, T_A, 'bronze', G, sides=64)
    for nm, c, t, rr in (('weld.band', RING_A, T_A, 33.2), ('weld.ring_b', RING_B, tB, R_B)):
        u, v, _ = frame(t); ang = np.arange(160)*2*np.pi/160; q = c+np.outer(np.cos(ang), u)*rr+np.outer(np.sin(ang), v)*rr
        nr = (q-c)/rr; weld(K, nm, q, nr, w=7., h=1.6, pitch=2.6, closed=True); flat_bead(K, nm+'.web', q, nr, w=6., h=1.4, closed=True)
    # seams of the two half shells: 32-46 degrees beside the outer contour on the left (frames 23, 26), opposite on the right (frames 2, 5)
    tt = np.gradient(dp, axis=0); tt /= np.linalg.norm(tt, axis=1)[:, None]; on = ((dp-RING_A)@T_A > 5) & ((dp-RING_B)@tB < -4); eo = np.array((.707, -.707, 0.))-tt*(tt@np.array((.707, -.707, 0.)))[:, None]
    eo /= np.linalg.norm(eo, axis=1)[:, None]; el = np.cross(tt, eo); el *= -np.sign(el[:, 2:3]); th = np.radians(np.interp(np.arange(len(dp)), [6, 30, len(dp)-1], [32, 42, 46]))[:, None]; m1 = eo*np.cos(th)+el*np.sin(th)
    for nm, m in (('weld.seam_out', m1), ('weld.seam_in', -m1)):
        weld(K, nm, (dp+m*rad[:, None])[on], m[on], w=6., h=1.5, pitch=2.6); flat_bead(K, nm+'.web', (dp+m*rad[:, None])[on], m[on], w=5., h=1.3)
    # -------------------------------------------------------------------------------- catalyst can (round -> box)
    uB, vB, _ = frame(tB)
    ang = np.arange(64)*2*np.pi/64
    ringB = RING_B+np.outer(np.cos(ang), uB)*R_B+np.outer(np.sin(ang), vB)*R_B
    box0 = loop_on(f_box, (X_FRONT-6, 190, 9), (0, 0, 1), (0, 1, 0), 64)       # box section just behind its front face
    box0[:, 0] = X_FRONT+.5
    rings = []
    for j, s in enumerate(np.linspace(0, 1, 11)):
        w = s*s*(3-2*s); ring = box0*(1-w)+ringB*w
        c = ring.mean(0); ring = c+(ring-c)*(1-.05*np.sin(np.pi*s))       # slight waist between the rings
        rings.append(sump_clear(ring))
    K.loft('catalyst', rings[::-1], 'stainless', G, cap=False, subsurf=1, angle=60)
    # -------------------------------------------------------------------------------- silencer box
    pk = []
    for T, sgn in ((TAIL_R, 1), (TAIL_L, -1)):     # pockets behind the outlet slots
        pk.append(sdf.ellipsoid(T+(4, 8, -7*sgn), (34, 20, 20)))
    K.cast('silencer', cut(f_box, *pk, k=3), (-405, 130, -100), (X_FRONT+2, 345, 118), 'stainless', G, h=1.0, tris=60000)
    nrm = lambda p: sdf.gradient(f_box, np.asarray(p, float), .3)
    # lap seam upper/lower shell, both sides plus round the rear (Falznaht + bead)
    xs = np.array([a for a, _ in SEAM_XY]); ys = np.array([b for _, b in SEAM_XY])
    sideR = np.c_[xs, ys, np.full(len(xs), ZR)]; sideL = np.c_[xs, ys, np.full(len(xs), ZL)]
    rear = loop_on(f_box, (-300, 250, 9), (0, 0, 1), (-1, 0, 0), 256)
    rear = rear[(rear[:, 0] < -374)]; rear = rear[np.argsort(-rear[:, 2])]
    seam = to_surface(f_box, np.vstack([sideR, rear[1:-1], sideL[::-1]])); seam = resample(seam, 2.5)
    seam = to_surface(f_box, seam); n_s = nrm(seam)
    weld(K, 'weld.shell_seam', seam, n_s, w=5, h=1.9); flat_bead(K, 'weld.shell_seam.web', seam, n_s)
    lip = seam+n_s*.6
    K.pipe('silencer.lap', lip, 1, 'stainless', G, smooth=1, sides=4, cap=True, section=[(-1.2, -3.6), (1.2, -3.6), (1.2, 3.6), (-1.2, 3.6)])
    # transverse rings A1, A2 (double seam at the front) and C, on the lower tray only (below the lap seam)
    for nm, x0 in (('weld.ring_a1', X_A1), ('weld.ring_a2', X_FRONT-2.5), ('weld.ring_c', X_C)):
        q = loop_on(f_box, (x0, 190, 9), (0, 0, 1), (0, 1, 0), 220)
        if nm == 'weld.ring_c': q = q[q[:, 1] < 200]
        else: q = q[q[:, 1] < 232]
        o = np.argsort((np.arctan2(q[:, 1]-190, q[:, 2]-9)-np.pi/2) % (2*np.pi)); q = q[o]
        weld(K, nm, q, nrm(q)); flat_bead(K, nm+'.web', q, nrm(q))
    # stamped hanger plates on the side walls with embossed slot (frame 5 px 895-960 / 838-848; left estimated)
    for sgn, zw in ((1, ZR), (-1, ZL)):
        pl = round_poly([(-158, 201), (-158, 226), (-112, 236), (-84, 236), (-80, 214), (-100, 201)], 6, 5)
        h0, h1 = (0, 1.6) if sgn > 0 else (-1.6, 0); e0, e1 = (1.6, 3.0) if sgn > 0 else (-3.0, -1.6); sfx = '' if sgn > 0 else '.L'
        K.plate('hanger_plate'+sfx, [pl], zw+h0, zw+h1, 'stainless', G, bevel=.6)
        em = round_poly([(-145, 215), (-145, 221), (-105, 225), (-105, 219)], 3, 4)
        K.plate('hanger_plate.emboss'+sfx, [em], zw+e0, zw+e1, 'stainless', G, bevel=.8)
        wl = np.array([(x, 201.5, zw+sgn*.8) for x in np.linspace(-156, -102, 28)])
        weld(K, f'weld.hanger{"" if sgn > 0 else ".L"}', wl, np.tile((0, -.3, sgn), (len(wl), 1)), w=4, h=1.6)
    # hanger tab up to the footrest-bracket bolt, rubber grommet, bolt
    zt = ZR+3
    tab = round_poly([(-146, 226), (-102, 226), (-106, 262), (-142, 262)], [4, 4, 16, 16], 6)
    K.plate('hanger_tab', [tab, [(HANGER[0]+np.cos(t)*7, HANGER[1]+np.sin(t)*7) for t in np.arange(20)*np.pi/10]], zt, zt+3, 'stainless', G, bevel=.8)
    K.lathe('hanger_tab.grommet', [(6.5, 0), (13, 0), (14, 2), (14, 9), (13, 11), (6.5, 11)], (HANGER[0], HANGER[1], zt+3), (0, 0, 1), 'hose', G, sides=32)
    K.lathe('hanger_tab.washer', [(4.5, 0), (13.5, 0), (13.5, 2), (4.5, 2)], (HANGER[0], HANGER[1], 125.05), (0, 0, 1), 'zinc', G, sides=48, closed=True)          # sits on the boss of chassis.low_bracket_R
    K.bolt('hanger_tab.bolt', (HANGER[0], HANGER[1], 127), (0, 0, 1), 10, 'flange', 'zinc', G, stub=17)
    K.mount('exhaust_hanger', 'exhaust', (HANGER[0], HANGER[1], zt+3), axis=(0, 0, 1), forward=(1, 0, 0), part='hanger_tab', size='M8',
            note='silencer hanger bolt through the lower right footrest bracket (tri 5/2 rms .6 px)')
    # -------------------------------------------------------------------------------- outlet covers, dishes, tailpipes
    for side, (top, scr, T, c, n) in {'R': (COVER_TOP_R, SCREWS_R, TAIL_R, cR, nR), 'L': (COVER_TOP_L, SCREWS_L, TAIL_L, cL, nL)}.items():
        sgn = 1 if side == 'R' else -1; sfx = '' if side == 'R' else '.L'
        u = _unit(np.array((-1., 0, 0))+n*n[0]); v = np.cross(n, u)
        if v[1] < 0: v = -v
        sn = 1 if np.cross(u, v)@n > 0 else -1          # extrusion direction along +-n
        P2 = lambda p: np.array([((np.asarray(q)-c)@u, (np.asarray(q)-c)@v) for q in p])
        tp = P2(top); s2 = P2(scr); t2 = P2([T])[0]
        # outline: measured top edge, rounded rear around the rear screw, straight bottom 9 mm below the screws
        bot = min(s2[:, 1].min(), t2[1]-20)-4          # bottom edge 4 mm below the lower screw (box fold)
        ol = np.r_[tp, [(tp[-1, 0]+6, tp[-1, 1]-22), (s2[1, 0]+14, bot+6), (s2[1, 0]-10, bot), (s2[0, 0]+12, bot), (tp[0, 0]-4, bot+8)]]
        ol = round_poly(ol, [10]*len(tp)+[20, 14, 6, 10, 10], 5)
        slot = round_poly([(t2[0]+28, t2[1]+12), (t2[0]-30, t2[1]+12), (t2[0]-30, t2[1]-14), (t2[0]+28, t2[1]-14)], 12, 6)
        K.plate('cover'+sfx, [ol, slot], .3*sn, 1.8*sn, 'stainless', G, plane=(c, u, v), bevel=.7, fine=False)
        # louvred dish inside the slot (perforated ring)
        holes = [[(t2[0]+a*np.cos(b)+np.cos(q)*1.6, t2[1]+a*.55*np.sin(b)+np.sin(q)*1.6) for q in np.arange(10)*np.pi/5]
                 for a in (24, 28) for b in np.arange(0, 2*np.pi, np.pi/11)]
        dish = [(t2[0]+31*np.cos(q), t2[1]+18*np.sin(q)) for q in np.arange(48)*np.pi/24]
        K.plate('cover.louvre'+sfx, [dish, [(t2[0]+20*np.cos(q), t2[1]+11*np.sin(q)) for q in np.arange(36)*np.pi/18]]+holes,
                -7*sn, -6*sn, 'stainless', G, plane=(c, u, v), bevel=.25, fine=True)
        for k, s in enumerate(scr):
            K.bolt(f'cover.screw{k+1}{sfx}', np.asarray(s)+n*1.8, n, 6, 'button', 'stainless', G)
        # tailpipe: OD 34, wall 1.2, axis down / out / back (end ellipses in 8, 11, 17, 20)
        ax = _unit((-.30, -1, .38*sgn)); a0 = T-ax*55
        K.lathe('tailpipe'+sfx, [(R_TAIL, 0), (R_TAIL, 55), (R_TAIL-.6, 55.4), (R_TAIL-1.2, 55), (R_TAIL-1.2, 0)], a0, ax, 'stainless', G, sides=48)
        K.lathe('tailpipe.baffle'+sfx, [(0, 0), (R_TAIL-1.3, 0), (R_TAIL-1.3, 1.5), (0, 1.5)], a0+ax*30, ax, 'black', G, sides=32)
        K.mount(f'exhaust_outlet_{side}', 'exhaust', T, tol=18, axis=ax, forward=(1, 0, 0), part='tailpipe'+sfx, size='OD 34',
                note='tailpipe mouth centre, axis = gas flow (tri rms .2 px)')
    # -------------------------------------------------------------------------------- lambda sensors and leads
    for nm, B, lead in (('lambda_cat', SENSOR_R, [(27.4, 231.3, 156), (39.8, 248.6, 150), (62, 272.4, 144), (81.8, 296.2, 150), (96.6, 311.5, 164), (128.7, 321, 181), (178.1, 339.8, 192), (217.7, 359.6, 186), (240, 367, 174), (256, 376, 150)]),   # beside the pickup cable (frame 5), z from the parts below
                        ('lambda_down', SENSOR_L+N_L*5, [(241.9, 263.6, -135.4), (237.3, 273.3, -144.3), (233, 283.8, -148.1), (232.5, 294.5, -150.8), (234, 304, -150), (237, 320, -138), (240, 346, -114), (240, 395, -84)])):
        n = _unit(B-(B[0], 200, 9)) if nm == 'lambda_cat' else N_L
        b0 = B-n*14
        if nm == 'lambda_down':                                                        # boss welded into the pocket
            K.lathe(nm+'.boss', [(0, 0), (12, 0), (12, 3.2), (10, 5), (0, 5)], SENSOR_L-n*2, n, 'stainless', G, sides=40)
        else:
            K.lathe(nm+'.boss', [(0, 0), (11, 0), (11, 9), (9.5, 12), (0, 12)], b0, n, 'stainless', G, sides=32)
        K.lathe(nm, [(0, 0), (9, 0), (9, 1), (11.5, 1.5), (11.5, 9), (10, 10), (8, 10), (8, 22), (6.5, 26), (5.5, 40), (3.8, 44), (0, 44)],
                b0+n*12, n, 'stainless', G, sides=6*4, rfun=lambda t, i: (1/np.cos((t+np.pi/6) % (np.pi/3)-np.pi/6)) if i in (3, 4) else np.ones_like(t))
        tip = b0+n*12+n*44
        K.hose(nm+'.lead', [tip, tip+n*14]+[np.asarray(q, float) for q in lead], 2.6, 'hose', G, sides=12)
    K.mount('exhaust_link_joint', 'exhaust', RING_B, tol=34, axis=tB, forward=(0, 1, 0), part='downpipe', size='OD 79',
            note='weld ring elbow -> catalyst/silencer; tube OD 79 mm, axis points rearward (outline fit over 15 frames)')
