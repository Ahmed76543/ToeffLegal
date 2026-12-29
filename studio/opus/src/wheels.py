"""Wheels of the MT-09 2024: SpinForged cast rims (cyan), Bridgestone Battlax Hypersport S23 tyres, hubs, axles.

Frame: bike mm, x forward, y up, z rider's right. Every wheel object has its origin on the axle (rotatable).
Measured on the calibrated 360-degree series (Bild = frame number) with the scratch tools wt.py / epi2.py / sil.py:
  * tyre half-profiles: silhouettes in Bild 14 (rear) and 32 (front), closest approach of the silhouette ray to
    the axle, plus the stereo cloud (section through the wheel plane)
  * rim section: features on the horizontal through the axle traced over Bild 1..10 (z from the parallax)
  * spoke plan: median of the five 72-degree sectors of Bild 5 and 23 rectified to the plane z=0
  * tread: tyre surface unrolled in Bild 14 (rear) and 32 (front); rear 7 pitches, front 16 (autocorrelation)
"""
import math
import numpy as np
import bmesh
from sdf import (union, cut, inter, rib, cyl, capsule, tube, polar, lathe as slathe, half, box, mirror_z, torus,
                 spline, frame, prism, _v, _unit)
from mathutils import Vector, Matrix

FRONT = np.array([715., 300., 0.])            # axle centres (DEV_GUIDE)
REAR = np.array([-715., 315., 0.])
BEAD = 218.3                                  # 17 in bead seat radius (436.6 mm)

# ------------------------------------------------------------------------------------------------ tyre profiles
# (z, r) of the outer surface, z>=0 half; crown to bead. Bild 14/32 silhouettes down to r 247 (rear 253),
# below: stereo cloud (sidewall, rim protector) and the rim flange tip found in Bild 1..8 (front r 229.9 z 52.9,
# rear r 229.8 z 76.9). Inside the flange the bead runs to the seat (hidden).
TYRE_F = [(0, 300), (10, 299.2), (20, 296.8), (30, 292.8), (36.7, 288.45), (43.8, 281.6), (49.1, 274.8), (53.1, 268),
          (56.2, 261.2), (58.5, 254.4), (59.7, 249), (60.0, 245), (59.6, 240.5), (58.5, 236.6), (57.9, 234.4),
          (57.9, 232.6), (56.9, 231.2), (54.6, 230.3), (52.4, 229.2), (50.6, 226.5), (47.5, 222.5), (44.6, BEAD)]
TYRE_R = [(0, 315), (20, 312.9), (30, 310.1), (40, 306.2), (50, 301.2), (58.7, 294.5), (67.4, 287.6), (74.4, 280.8),
          (80.6, 273.9), (85.8, 267.1), (89.6, 260.2), (91.4, 253.4), (91.9, 248), (91.4, 243), (89.6, 238.5),
          (86.6, 235), (83.9, 233.2), (83.0, 231.8), (80.8, 230.7), (78.4, 230.0), (76.4, 229.0), (74.6, 226.4),
          (72.2, 222.5), (69.9, BEAD)]

# tread grooves, right half (s>0), relative to the pitch start phi0 (deg), s = arc length from the crown (mm).
# The left half is the mirror image shifted by half a pitch (checked in both unrolls). (phi, s) polylines, width mm.
TREAD_R = dict(n=7, phi0=179.6, depth=3.6, grooves=[                          # Bild 14
    ([(0, 8.5), (9, 15), (18, 21.5), (26.4, 29)], 4.2),                        # long centre groove
    ([(-15.6, 17.5), (-9.6, 30), (-3.2, 50), (6.8, 71)], 3.8),                 # long diagonal
    ([(12.6, 40), (16.5, 63), (20.4, 86.5)], 3.2),                             # short steep grooves
    ([(27, 52.5), (30, 72), (32.8, 91.5)], 3.2),
    ([(36.2, 55), (41.4, 72), (46.6, 89)], 3.4)])
TREAD_F = dict(n=16, phi0=-45.3, depth=3.4, grooves=[                         # Bild 32
    ([(0, 31), (5, 22), (11, 13), (17, 6)], 3.6),
    ([(-12.6, 51), (-9.2, 40), (-5.7, 29)], 3.2),
    ([(-4.8, 58), (-2.4, 50)], 2.8),
    ([(3.3, 55), (6, 42)], 2.8)])

# ------------------------------------------------------------------------------------------------ rim sections
# (r, z) right half of the rim section, from the centre rib on the hub side around the flange back along the
# tyre side. Hub-side points measured (Bild 1..10 parallax, epi2.py), tyre side estimated (hidden).
RIM_F = [(199.0, 0), (199.4, 4.0), (200.6, 7.0), (203.0, 11.5), (206.5, 19), (210.0, 27), (212.2, 32.5), (212.5, 40),
         (212.6, 46.4), (213.6, 47.5), (221.0, 50.1), (228.6, 52.6), (230.8, 53.0), (232.2, 52.2), (232.9, 50.4),
         (232.6, 48.0), (231.4, 46.2), (229.3, 45.0), (226.5, 44.45), (219.0, 44.45), (219.0, 36.5), (219.8, 34.5),
         (219.0, 31.5), (216.5, 27.5), (208.8, 19.5), (207.6, 15), (207.6, 0)]
RIM_R = [(197.0, 0), (197.5, 5), (198.7, 9.5), (200.4, 13), (203.2, 22), (206.6, 35), (209.4, 46), (210.9, 53),
         (211.6, 61), (212.0, 70.6), (213.2, 72.2), (219.5, 74.9), (225.7, 77.6), (228.6, 78.0), (230.7, 77.6),
         (232.3, 76.2), (232.9, 74.2), (232.5, 72.2), (231.1, 70.8), (228.7, 70.0), (226.0, 69.85), (219.0, 69.85),
         (219.0, 61.5), (219.8, 59.5), (219.0, 56.5), (217.0, 51.5), (214.0, 43.5), (211.2, 30), (208.8, 16), (208.8, 0)]

# spoke centre lines in the wheel plane (x, y wheel-centred, z=0), one 72-degree instance: V legs A and B meet in a
# node inside the hub. Median of 10 rectified sectors (comp2.py, Bild 5 + 23). Widths at the outer face.
def _rot(p, deg):
    t = np.deg2rad(deg); return [(x*np.cos(t)-y*np.sin(t), x*np.sin(t)+y*np.cos(t)) for x, y in p]
# B as measured belongs to the node of the neighbouring A: rotate it +72 deg so that A and B share the node
SPOKE_F = dict(A=[(9.7, 85), (13.5, 110), (20.5, 155), (24.5, 183), (26.4, 200)],
               B=_rot([(80.5, 17), (83, 75), (85, 110), (85.5, 130), (86.5, 150), (88, 175), (89.2, 200)], 72), w=9.0, d=13.0,
               start=109)
SPOKE_R = dict(A=[(-16.5, 86), (-20, 125), (-23, 150), (-25, 180), (-27, 200)],
               B=_rot([(77.5, 40.5), (63, 100), (57.5, 120), (52, 140), (46.5, 160), (43, 180), (40.5, 200)], 72), w=9.5, d=13.0,
               start=123)


def _origin(ob, p):
    """move the object origin to p (mm) without moving the mesh"""
    if ob is None: return ob
    import kit
    d = Vector(kit.to_bl(_v(p)).tolist())-ob.location; ob.data.transform(Matrix.Translation(-d)); ob.location += d
    return ob


def _arc(P):
    """profile (z, r) -> cumulative arc length s, z(s), r(s) samplers"""
    P = np.asarray(P, float); P = spline(P, 8); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    return d, P


def _groove_depth(phi, s, R, T):
    """depth (mm) of the tread at (phi deg, s mm); R = local radius per vertex (for the angular metric)"""
    P = 360/T['n']; out = np.zeros_like(phi)
    for side in (1, -1):
        ph0 = T['phi0']+(0 if side > 0 else -P/2)
        loc = (phi-ph0+P/2) % P-P/2                                             # vertex angle in its own pitch
        for k in (-1, 0, 1):
            for pts, w in T['grooves']:
                q = np.array(pts, float); q[:, 0] += k*P; q[:, 1] *= side
                L = np.r_[0, np.cumsum(np.hypot(np.diff(q[:, 0])*np.pi/180*290, np.diff(q[:, 1])))]; tot = L[-1]
                best = np.full(phi.shape, 1e9); tpos = np.zeros_like(phi)
                for i in range(len(q)-1):
                    au, av = np.deg2rad(q[i, 0])*R, q[i, 1]; bu, bv = np.deg2rad(q[i+1, 0])*R, q[i+1, 1]
                    pu, pv = np.deg2rad(loc)*R, s; eu, ev = bu-au, bv-av
                    t = np.clip(((pu-au)*eu+(pv-av)*ev)/(eu*eu+ev*ev+1e-9), 0, 1); dd = np.hypot(pu-au-t*eu, pv-av-t*ev)
                    m = dd < best; best = np.where(m, dd, best); tpos = np.where(m, (L[i]+t*(L[i+1]-L[i]))/tot, tpos)
                taper = np.clip(np.sin(np.pi*tpos), 0, 1)**.45                    # pointed ends
                hw = w/2*taper; dep = T['depth']*np.clip(taper*1.6, 0, 1)
                x = np.clip((hw-best)/.55, 0, 1); x = x*x*(3-2*x)                 # wall with 0.55 mm round
                out = np.maximum(out, dep*x)
    return out


def tyre(K, name, group, centre, prof, T, na, ds_tread, ds_side, s_tread):
    """tyre as one closed surface: outer profile with pressed-in tread grooves, closed over the bead seat.
    The mesh is built in parameter space (phi, s), refined where grooves are, then mapped to 3D."""
    if not K.want(name): return None
    d, P = _arc(prof); S = d[-1]
    sp = np.r_[np.arange(0, s_tread, ds_tread), np.arange(s_tread, S, ds_side), S]; sp = np.unique(np.r_[-sp[::-1], sp])
    ph = np.arange(na)*360/na
    bm = bmesh.new(); V = [[bm.verts.new((a, s, 0)) for s in sp] for a in ph]
    for i in range(na):
        for j in range(len(sp)-1): bm.faces.new((V[i][j], V[(i+1) % na][j], V[(i+1) % na][j+1], V[i][j+1]))
    # closing band over the bead seat (inside the rim): one quad strip from the left bead to the right bead
    for i in range(na): bm.faces.new((V[i][-1], V[(i+1) % na][-1], V[(i+1) % na][0], V[i][0]))
    # refine faces whose centre lies near a groove (param space, wrap the angle seam)
    bm.faces.ensure_lookup_table(); fc = np.array([[np.mean([v.co.x for v in f.verts]), np.mean([v.co.y for v in f.verts])] for f in bm.faces])
    ok = np.array([max(v.co.x for v in f.verts)-min(v.co.x for v in f.verts) < 180 and abs(max(v.co.y for v in f.verts)) < S-1 for f in bm.faces])
    Rf = np.interp(np.abs(fc[:, 1]), d, P[:, 1])
    grow = (_groove_depth(fc[:, 0], fc[:, 1], Rf, dict(T, depth=1, grooves=[(p, w+2.6) for p, w in T['grooves']])) > 0) & ok
    sel = [f for f, g in zip(bm.faces, grow) if g]
    edges = list({e for f in sel for e in f.edges})
    bmesh.ops.subdivide_edges(bm, edges=edges, cuts=2, use_grid_fill=True)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.verts.ensure_lookup_table(); X = np.array([v.co[:2] for v in bm.verts]); F = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free()
    phi, s = X[:, 0], X[:, 1]; sa = np.clip(np.abs(s), 0, S)
    z = np.interp(sa, d, P[:, 0])*np.sign(s); r = np.interp(sa, d, P[:, 1])
    gz = np.interp(sa, d, np.gradient(P[:, 0], d)); gr = np.interp(sa, d, np.gradient(P[:, 1], d))
    nz, nr = -gr*np.sign(s), gz                                                 # outward normal (z, r)
    L = np.hypot(nz, nr)+1e-9; nz, nr = nz/L, nr/L
    dep = np.where(sa < s_tread+8, _groove_depth(phi, s, r, T), 0)
    z, r = z-nz*dep, r-nr*dep
    a = np.deg2rad(phi); c = _v(centre); pts = np.c_[c[0]+r*np.cos(a), c[1]+r*np.sin(a), c[2]+z]
    return K.add(name, pts, F, 'rubber', group, angle=50, origin=centre, recalc=True)


def rim_spokes(K, name, group, centre, rimsec, sp, hub, tris):
    """cast rim star: spokes (two V legs per 72 degrees, polar 5) filleted onto a copy of the rim's centre rib,
    plus the hub. The full rim ring is a separate turned part (rim_ring), identical surface at the rib."""
    c = _v(centre); w, dd = sp['w'], sp['d']
    def leg(path, w0, w1):
        p = np.asarray(path, float); n = len(p); ws = np.linspace(w0, w1, n)
        segs = []
        for i in range(n-1):
            a = (c[0]+p[i, 0], c[1]+p[i, 1]); b = (c[0]+p[i+1, 0], c[1]+p[i+1, 1])
            segs.append(rib([a, b], c[2]-dd/2, c[2]+dd/2, (ws[i]+ws[i+1])/2, edge=2.6))
        return union(*segs)            # (a smooth union made a bump at every joint: wavy spokes)
    one = union(leg(sp['A'], w+1.0, w), leg(sp['B'], w+1.0, w), k=4)
    star = polar(one, c, (0, 0, 1), 5, start=sp['start'])
    sec = np.array(rimsec, float); inner = [(a, b) for a, b in sec if b <= 18 and a < 206]   # the hub-side rib only
    prof = [(inner[0][0]-0.3, 0)]+[(a-0.3, b) for a, b in inner]+[(214, inner[-1][1]), (214, 0)]
    prof = prof+[(a, -b) for a, b in prof[::-1]]
    ribring = slathe(prof, c, (0, 0, 1))
    clip = cyl(c-(0, 0, 40), c+(0, 0, 40), 205)                               # keep the spokes inside the barrel
    body = union(union(inter(star, clip), ribring, k=6), hub, k=4.5)
    body = inter(body, cyl(c-(0, 0, 120), c+(0, 0, 120), 203.6))
    R = 206; lo = c-(R, R, hub.zr); hi = c+(R, R, hub.zr)
    ob = K.cast(name, body, lo, hi, 'rim', group, h=.8, tris=tris)
    return _origin(ob, centre)


class _Hub:
    """callable sdf with its z extent"""
    def __init__(s, f, zr): s.f, s.zr = f, zr
    def __call__(s, x, y, z): return s.f(x, y, z)


def hub_front(c):
    """front hub: bearing tube, web to the five spoke nodes and on each side a cast star: five arms to the disc bolts (r 74.8,
    18+72n deg, faces z +-60.4) and a pentagon frame between them (Bild 5, 2, 35: triangular windows with a view to the ABS ring)."""
    c = _v(c); RB = 74.8; bo = np.deg2rad(90.0); node = np.deg2rad(83.5)
    tubef = slathe([(0, -56), (30, -56), (33, -53), (33, -30), (38, -12), (38, 12), (33, 30), (33, 53), (30, 56), (0, 56)], c, (0, 0, 1), edge=1)
    nd = c+np.array([80*np.cos(node), 80*np.sin(node), 0]); P = lambda r, i=0: (c[0]+r*np.cos(bo+i*1.25664), c[1]+r*np.sin(bo+i*1.25664))
    web = capsule(c+[36*np.cos(node), 36*np.sin(node), 0], nd, 9, 7); bs = np.array([*P(RB), 0.])
    arm = rib([P(22), P(48), P(RB)], 38, 56, 15, edge=3.0); frame_ = union(rib([P(RB-3), P(RB-3, 1)], 44, 56, 11, edge=2.5), rib([P(RB-3), P(RB-3, -1)], 44, 56, 11, edge=2.5)); boss = cyl(bs+(0, 0, 36), bs+(0, 0, 60.4), 11.0, edge=1.2)
    star = union(arm, frame_, boss, k=3.5); both = lambda x, y, z: star(x, y, np.abs(z)); link = union(capsule(nd, bs+(0, 0, 42), 7.5, 8.5), capsule(nd, bs-(0, 0, 42), 7.5, 8.5), k=3)
    f = union(tubef, polar(union(web, link, both, k=4), c, (0, 0, 1), 5, start=90), k=5)
    f = cut(f, cyl(c-(0, 0, 70), c+(0, 0, 70), 15), *[cyl((*P(RB, i), -61), (*P(RB, i), 61), 3.4) for i in range(5)])
    return _Hub(f, 64)


def hub_rear(c):
    """rear hub: tube, disc flange on the right (5 bosses r 72, face z 79, Bild 5), cush-drive drum on the left
    (open towards the sprocket carrier), webs to the spoke nodes."""
    c = _v(c)
    tubef = slathe([(0, -76), (30, -76), (33, -72), (33, -40), (38, -15), (38, 15), (33, 40), (33, 74), (30, 77), (0, 77)], c, (0, 0, 1), edge=1)
    drum = slathe([(40, -78), (79, -78), (81, -76), (81, -52), (74, -36), (50, -22), (40, -22)], c, (0, 0, 1), edge=1.5)
    cavity = slathe([(44, -90), (76, -90), (76, -54), (70, -44), (44, -44)], c, (0, 0, 1), edge=1)
    node = np.deg2rad(100.9); bo = np.deg2rad(112.5)
    nd = c+np.array([84*np.cos(node), 84*np.sin(node), 0]); bs = c+np.array([72*np.cos(bo), 72*np.sin(bo), 0])
    web = capsule(c+[36*np.cos(node), 36*np.sin(node), 0], nd, 9, 7)
    arm = union(capsule(nd, bs+(0, 0, 70), 7.5, 9), capsule(c+[32*np.cos(bo), 32*np.sin(bo), 50], bs+(0, 0, 72), 7, 9), k=3)
    boss = cyl(bs+(0, 0, 55), bs+(0, 0, 79), 11.5, edge=1.2)
    f = union(tubef, drum, polar(union(web, arm, boss, k=4), c, (0, 0, 1), 5, start=90), k=5)
    f = cut(f, cavity, cyl(c-(0, 0, 90), c+(0, 0, 90), 15),
            *[cyl(c+[72*np.cos(bo+i*1.2566), 72*np.sin(bo+i*1.2566), 60], c+[72*np.cos(bo+i*1.2566), 72*np.sin(bo+i*1.2566), 85], 4.2) for i in range(5)])
    return _Hub(f, 92)


def build(K):
    for tag, c, rimsec, sp, prof, T, grp in (('front', FRONT, RIM_F, SPOKE_F, TYRE_F, TREAD_F, 'frontWheel'),
                                             ('rear', REAR, RIM_R, SPOKE_R, TYRE_R, TREAD_R, 'rearWheel')):
        # turned rim ring (closed section, mirrored)
        sec = [(a, b) for a, b in rimsec]+[(a, -b) for a, b in rimsec[::-1]]
        K.lathe(f'{tag}.rim', sec, c, (0, 0, 1), 'rim', grp, sides=360, closed=True, angle=28)
        hub = hub_front(c) if tag == 'front' else hub_rear(c)
        rim_spokes(K, f'{tag}.spokes', grp, c, rimsec, sp, hub, tris=90000)
        if tag == 'front': tyre(K, f'{tag}.tyre', grp, c, prof, T, na=640, ds_tread=2.6, ds_side=4.5, s_tread=82)
        else: tyre(K, f'{tag}.tyre', grp, c, prof, T, na=700, ds_tread=2.6, ds_side=4.5, s_tread=104)
        valve(K, tag, c, grp)
    axles(K)
    sprocket_carrier(K)
    abs_rings(K)
    decals(K)
    sidewall(K)


def valve(K, tag, c, grp):
    """angled valve: stem through the rim barrel, bent towards the right side, black cap.
    Position: Bild 5 rectified, front r 180 at 214 deg, rear r 185 at 109 deg."""
    ang, rb = (214.0, 209.0) if tag == 'front' else (109.0, 207.0)
    t = np.deg2rad(ang); e = np.array([np.cos(t), np.sin(t), 0]); c = _v(c)
    p0 = c+e*(rb+2)+(0, 0, 14); p1 = c+e*(rb-12)+(0, 0, 14); p2 = c+e*(rb-24)+(0, 0, 30)
    K.pipe(f'{tag}.valve', [p0, p1, p2], 4.0, 'machined', grp, smooth=6, sides=20, origin=c)
    K.rod(f'{tag}.valve_cap', p2, p2+(p2-p1)/np.linalg.norm(p2-p1)*11, 4.6, 'black', grp, edge=.8, sides=20, origin=c)
    K.rod(f'{tag}.valve_nut', p0-e*1, p0-e*5, 6.5, 'machined', grp, edge=.4, sides=6, origin=c)


F_FOOT_IN, F_FOOT_OUT = 78.0, 121.0        # fork foot inner face (cache: 76.6..83.5 around the bore), boss face (suspension)
F_HEAD, F_END = 124.3, -130.4               # axle head face right / plain axle end left, picked Bild 5 / 23 (suspension.py)
R_ADJ_IN, R_ADJ_OUT = (118.5, -127.5), (133., -162.5)   # chain adjuster faces right / left (suspension swingarm.adjuster_*)


def axles(K):
    """front axle: hollow 25 mm, round head with 17 mm hex socket right (Bild 5) on the foot boss face, plain end in the
    left fork foot; collars from the hub seals to the fork foot inner faces. Rear axle: hex head left on the chain
    adjuster, zinc flange nut right (Bild 5); collars hub - caliper bracket - adjuster right, carrier - adjuster left."""
    f, r = FRONT, REAR
    K.lathe('front.axle', [(7, F_END), (12.0, F_END), (12.5, F_END+.5), (12.5, 113), (7, 113)], f, (0, 0, 1), 'machined', 'frontAxle', sides=48, closed=True)
    hexs = [(f[0]+9.81*np.cos(np.deg2rad(30+60*i)), f[1]+9.81*np.sin(np.deg2rad(30+60*i))) for i in range(6)]       # 17 mm across flats
    head = cut(union(cyl(f+(0, 0, 112.5), f+(0, 0, F_FOOT_OUT+.5), 12.5), cyl(f+(0, 0, F_FOOT_OUT), f+(0, 0, F_HEAD), 17.5, edge=1.0), k=.6),
               prism(hexs, 114, F_HEAD+3, edge=.4))
    K.cast('front.axle_head', head, f+(-20, -20, 111), f+(20, 20, F_HEAD+2), 'steel', 'frontAxle', h=.35, tris=6000)
    for zs in (1, -1):
        K.lathe(f'front.collar{"R" if zs > 0 else "L"}', [(12.5, zs*56), (19, zs*56), (19, zs*F_FOOT_IN), (12.5, zs*F_FOOT_IN)], f, (0, 0, 1), 'machined', 'frontAxle', sides=48)
        K.lathe(f'front.seal{"R" if zs > 0 else "L"}', [(14, zs*55.5), (28, zs*55.5), (28, zs*57), (14, zs*57)], f, (0, 0, 1), 'black', 'frontWheel', sides=48, fine=True)
        K.lathe(f'rear.seal{"R" if zs > 0 else "L"}', [(14, zs*76.5), (28, zs*76.5), (28, zs*77.6), (14, zs*77.6)], r, (0, 0, 1), 'black', 'rearWheel', sides=48, fine=True)
    zh, zn = R_ADJ_OUT[1], R_ADJ_OUT[0]+2.2          # head on the left adjuster, nut on the washer right
    # hollow axle: bore r 7.8 at the nut, r 11.6 at the head (frames 5 and 23)
    K.lathe('rear.axle', [(11.6, zh-1.2), (12.4, zh-1.2), (12.5, zh-.5), (12.5, zn+7), (12.5, zn+15.2), (11.7, zn+16), (7.8, zn+16), (7.8, zh+70), (11.6, zh+50)], r, (0, 0, 1), 'machined', 'rearAxle', sides=48, closed=True)
    K.lathe('rear.axle_head', [(11.6, zh-3), (16.6, zh-3), (17.4, zh-2.2), (17.4, zh), (12.5, zh)], r, (0, 0, 1), 'zinc', 'rearAxle', sides=64, closed=True)
    K.lathe('rear.collarR_in', [(12.5, 78), (17, 78), (17, 87.5), (12.5, 87.5)], r, (0, 0, 1), 'machined', 'rearAxle', sides=48)        # hub seal - caliper bracket
    K.lathe('rear.collarR', [(12.5, 93.5), (19.5, 93.5), (19.5, R_ADJ_IN[0]), (12.5, R_ADJ_IN[0])], r, (0, 0, 1), 'machined', 'rearAxle', sides=48)
    K.lathe('rear.collarL', [(12.5, -97), (19.5, -97), (19.5, R_ADJ_IN[1]), (12.5, R_ADJ_IN[1])], r, (0, 0, 1), 'machined', 'rearAxle', sides=48)
    K.lathe('rear.axle_nut', [(12.6, zn), (17.4, zn), (17.9, zn+.6), (17.9, zn+12.6), (16.2, zn+14.4), (12.6, zn+14.4)], r, (0, 0, 1), 'zinc', 'rearAxle', sides=6, start=20, closed=True)
    K.lathe('rear.axle_washer', [(12.6, R_ADJ_OUT[0]), (18.6, R_ADJ_OUT[0]), (18.6, zn), (12.6, zn)], r, (0, 0, 1), 'zinc', 'rearAxle', sides=48)
    K.mount('front_axle_head', 'frontSlider', f+(0, 0, F_HEAD), axis=(0, 0, 1), part='front.axle_head', size='axle 25 mm, hex socket 17 mm',
            note='head face picked z 124.3, head seated on the foot boss face z 121')
    zno = zn+14.4                                     # outer face of the flange nut (K.bolt 'axlenut' d 18: height 14.4 without stub)
    K.mount('rear_axle_end_right', 'rearSlider', r+(0, 0, zno), axis=(0, 0, 1), part='rear.axle_nut', size=None,
            note=f'outer face of the zinc flange nut right (nut seen in Bild 5), z {zno:.1f}; threaded end to z {zn+20.5:.1f}. '
                 'Nut sits on a washer on the chain adjuster face z 133 (suspension); nut height and thread estimated')
    K.mount('rear_axle_end_left', 'rearSlider', r+(0, 0, zh-3), axis=(0, 0, -1), part='rear.axle_head', size=None,
            note=f'outer face of the ring of the hollow axle left, z {zh-3:.1f}, bore radius 11.6 mm; seated on the chain adjuster face z -162.5 (suspension, stereo cloud 162)')


def sprocket_carrier(K):
    """cush-drive sprocket carrier, left side, cyan like the wheel (Bild 23: cyan seen through the sprocket windows,
    detail photo hinterrad_schwinge_rechts). Sprocket plane z -113 (stereo cloud), so the carrier flange ends at
    z -108. Five sprocket studs with flange nuts; stud circle r 63 and the inner shape are estimated."""
    c = REAR
    K.lathe('rear.sprocket_carrier', [(20.5, -80), (36, -80), (36, -60), (70, -60), (73, -63), (73, -88), (78, -92), (80.5, -94.5),
                                       (80.5, -106.5), (78.5, -108), (40, -108), (31, -104), (20.5, -104)], c, (0, 0, 1), 'black', 'rearWheel', sides=96, closed=True, angle=30)
    for i in range(5):
        t = np.deg2rad(18+72*i); p = c+np.array([63*np.cos(t), 63*np.sin(t), -116.5])
        K.rod(f'rear.sprocket_stud{i}', p+(0, 0, 9), p-(0, 0, 4.5), 5, 'steel', 'rearWheel', sides=16, origin=c)
        ob = K.bolt(f'rear.sprocket_nut{i}', p, (0, 0, -1), 10, 'nut', 'steel', 'rearWheel')
    K.mount('chain_rear_sprocket', 'chain', c+(0, 0, -113.0), axis=(0, 0, -1), tol=24, part='rear.sprocket_carrier',
            note='rear sprocket centre = rear axle; chain line z -113 from the stereo cloud (sprocket at r 70..95), +-3 mm')
    K.mount('chain_sprocket_studs', 'chain', c+(63*np.cos(np.deg2rad(18)), 63*np.sin(np.deg2rad(18)), -108.0), axis=(0, 0, -1),
            part='rear.sprocket_carrier', size='M10 x5', note='first stud; stud circle r 63 and angle ESTIMATED (hidden behind sprocket)')
    # front sprocket (engine output shaft) is under the engine cover: not measurable here, left to the engine module


def abs_rings(K):
    """ABS pulser rings, 48 slots: front on the LEFT inside the disc carrier (Bild 23, ring r ~40..52 around the
    axle, seen through the hub from the right in Bild 5), rear on the right inside the disc opening (Bild 5, photo)."""
    for tag, c, r0, r1, z0, z1, grp in (('front', FRONT, 40.0, 54.0, -63.8, -61.0, 'frontWheel'), ('rear', REAR, 46.0, 60.0, 80.0, 83.0, 'rearWheel')):
        t = np.deg2rad(np.arange(240)*1.5); outer = list(zip(c[0]+r1*np.cos(t), c[1]+r1*np.sin(t))); inner = list(zip(c[0]+r0*np.cos(t), c[1]+r0*np.sin(t)))[::-1]
        if tag == 'front': K.lathe('front.abs_carrier', [(33, -54.5), (50, -54.5), (50, -61), (38, -61), (33, -58)], c, (0, 0, 1), 'rim', grp, sides=64, closed=True)          # hub collar carrying the ring (estimated)
        slots = []
        for k in range(48):
            a = k*2*np.pi/48; e = np.array([np.cos(a), np.sin(a)]); n = np.array([-np.sin(a), np.cos(a)]); m = c[:2]+e*(r0+r1)/2
            slots.append([tuple(m+e*u*3.6+n*v*1.4) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        K.plate(f'{tag}.abs_ring', [outer, inner]+slots, z0, z1, 'dark_steel', grp, bevel=.2, seg=1, origin=c)


def decals(K):
    """black decal across the rear rim flange (Bild 5 bottom, Bild 23 top), pressed onto the flange face"""
    for zs, a0, a1 in ((1, 258.0, 281.0), (-1, 84.0, 101.0)):
        rr = np.r_[np.linspace(214.5, 229.5, 6)]; ang = np.deg2rad(np.linspace(a0, a1, 40))
        outer = [(REAR[0]+229.5*np.cos(t), REAR[1]+229.5*np.sin(t)) for t in ang]; inner = [(REAR[0]+214.5*np.cos(t), REAR[1]+214.5*np.sin(t)) for t in ang[::-1]]
        v2, f = K.fill2d([outer+inner])
        u = (1, 0, 0) if zs > 0 else (-1, 0, 0)
        v2 = v2 if zs > 0 else v2*[-1, 1]
        K.project(f'rear.decal{"R" if zs > 0 else "L"}', v2, f, ((0, 0, zs*120), u, (0, 1, 0)), ['wheels.rear.rim'], 'ink', 'rearWheel', lift=.08, res=3, origin=REAR)


def _arc_text(K, body, size, centre, r_mid, ang_deg, zs, spacing=1.0, weight=0, shear=0, font=None):
    """glyphs bent onto a circle: tops outward, reading clockwise as seen from the side zs (+1 right, -1 left)"""
    v, f = K.glyphs(body, size, font, spacing, shear, weight)
    t = np.deg2rad(ang_deg)-v[:, 0]/r_mid*zs; rr = r_mid+v[:, 1]
    x = centre[0]+rr*np.cos(t); y = centre[1]+rr*np.sin(t)
    q = np.c_[x, y] if zs > 0 else np.c_[-x, y]
    return q, f


def sidewall(K):
    """raised sidewall lettering (Bild 5 / 23 and the detail photos): BRIDGESTONE, BATTLAX, HYPERSPORT S23,
    size code and rotation arrow. Letter heights and angles from Bild 5 rectified, positions partly estimated."""
    # angles from the sidewall unrolled in Bild 5 / 23 (sw.py): rear BRIDGESTONE 219 R / 322 L, size code 338 R /
    # 186 L, letters r 240..252; front: raised band BATTLAX-B-HYPERSPORT S23 at 280..335 R / 204..260 L, r 235..250.
    # Rear BATTLAX band and the front BRIDGESTONE are not readable in the series: angles estimated (opposite side).
    items = [  # (wheel, side, text, cap height, radius, angle, raise)
        ('rear', 1, 'BRIDGESTONE', 12, 246, 219, .8), ('rear', 1, '180/55ZR17 M/C (73W)', 7.5, 247, 338, .6),
        ('rear', 1, 'BATTLAX', 10, 247, 128, .7), ('rear', 1, 'HYPERSPORT  S23', 5.5, 247, 103, .5),
        ('rear', -1, 'BRIDGESTONE', 12, 246, 322, .8), ('rear', -1, '180/55ZR17 M/C (73W)', 7.5, 247, 186, .6),
        ('rear', -1, 'BATTLAX', 10, 247, 52, .7), ('rear', -1, 'HYPERSPORT  S23', 5.5, 247, 77, .5),
        ('front', 1, 'BATTLAX', 7.5, 242.5, 323, .9), ('front', 1, 'HYPERSPORT S23', 5, 242.5, 292, .8),
        ('front', -1, 'BATTLAX', 7.5, 242.5, 215, .9), ('front', -1, 'HYPERSPORT S23', 5, 242.5, 246, .8),
        ('front', 1, 'BRIDGESTONE', 8, 244, 120, .6), ('front', -1, 'BRIDGESTONE', 8, 244, 60, .6),
        ('front', 1, '120/70ZR17 M/C (58W)', 5.5, 244, 30, .5), ('front', -1, '120/70ZR17 M/C (58W)', 5.5, 244, 150, .5)]
    for zs, a0, a1 in ((1, 279.7, 335.5), (-1, 204.0, 260.0)):          # the raised band under the front lettering
        nm = f'front.band{"R" if zs > 0 else "L"}'
        if not K.want(nm) or K.get('front.tyre') is None: continue
        t = np.deg2rad(np.linspace(a0, a1, 60)); ch = np.deg2rad(2.2)
        out = [(FRONT[0]+250*np.cos(x), FRONT[1]+250*np.sin(x)) for x in np.linspace(t[0]+ch, t[-1]-ch, 60)]
        inn = [(FRONT[0]+235*np.cos(x), FRONT[1]+235*np.sin(x)) for x in t[::-1]]
        v2, f = K.fill2d([out+inn]); v2 = v2 if zs > 0 else v2*[-1, 1]
        K.project(nm, v2, f, ((0, 0, zs*160), (1, 0, 0) if zs > 0 else (-1, 0, 0), (0, 1, 0)), ['wheels.front.tyre'], 'sidewall', 'frontWheel',
                  lift=.05, height=.4, res=3, origin=FRONT)
    for i, (w, zs, body, size, rm, ang, hgt) in enumerate(items):
        c = FRONT if w == 'front' else REAR; nm = f'{w}.text{i:02d}'
        if not K.want(nm) or K.get(f'{w}.tyre') is None: continue
        v2, f = _arc_text(K, body, size, c, rm, ang, zs)
        u = (1, 0, 0) if zs > 0 else (-1, 0, 0)
        K.project(nm, v2, f, ((0, 0, zs*160), u, (0, 1, 0)), [f'wheels.{w}.tyre'], 'sidewall', 'frontWheel' if w == 'front' else 'rearWheel',
                  lift=.05, height=hgt, res=2.5, origin=c, fine=size < 7)
