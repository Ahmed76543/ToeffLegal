"""Brakes of the MT-09 2024: floating 298 mm front discs, 245 mm rear disc, radial 4-piston front calipers,
single-piston rear caliper with bracket, brake lines, ABS sensors, rear master cylinder with reservoir.

Frame: bike mm, x forward, y up, z right. Disc objects have their origin on the axle (they turn with the wheel).
Measured on the calibrated series (Bild = frame): disc planes from the stereo cloud, hole patterns by blob detection
in Bild 5 / 23 rectified onto the disc plane (holes.py), caliper caps and rear piston cover with measure.py pick.
"""
import numpy as np
from sdf import union, cut, inter, prism, cyl, capsule, round_poly, box, rib, _v, _unit, ring, poly2d
from wheels import FRONT, REAR
from chassis import HEEL_BOLTS

# ---- front discs (Bild 5 / 23): 64 holes d 6, 8-hole sequence per 45 deg, mirrored on the left disc
F_DISC = dict(r_out=149.0, r_in=113.0, z=(60.0, 65.0), holes=[124, 140.6, 130.9, 120.7, 137.3, 120.9, 130.9, 140.8],
              phase_R=39.8, phase_L=50.6, bobbins=[30+60*i for i in range(6)], r_bob=99.0)
F_BOLTS = [90+72*i for i in range(5)]            # hub bolts
F_RB = 74.8                                     # their radius: 7 bolts picked in Bild 5 and 2 at z 62 (73.9..76.1, angles 17.6+72n) -> PCD 150
# ---- rear disc (Bild 5): one piece, 64 holes, inner edge r 78 with five bolt lobes to r 63
R_DISC = dict(r_out=122.5, r_in=78.0, z=(79.0, 84.0), holes=[113.3, 96.6, 113.1, 103.4, 93.8, 109.8, 93.5, 103.4],
              phase=22.9, bolts=[40.5+72*i for i in range(5)], r_bolt=72.0)
STEP = 360/64


def _circ(c, r, n=16, a0=0.0):
    t = np.deg2rad(a0)+np.arange(n)*2*np.pi/n; return [(c[0]+r*np.cos(a), c[1]+r*np.sin(a)) for a in t]


def _contour(c, base, lobes, R, rho, inward=True, n=720):
    """circle `base` with round lobes (centre radius R, lobe radius rho) at angles `lobes`; inward lobes reach
    towards the centre (inner edge), outward ones away from it"""
    t = np.arange(n)*360/n; r = np.full(n, float(base))
    for a in lobes:
        d = np.deg2rad((t-a+180) % 360-180); s = R*np.sin(d); m = (np.abs(s) < rho) & (np.cos(d) > 0)
        q = np.sqrt(np.maximum(rho*rho-s*s, 0)); near = R*np.cos(d)-q; far = R*np.cos(d)+q
        r = np.where(m, np.minimum(r, near) if inward else np.maximum(r, far), r)
    tt = np.deg2rad(t); return [(c[0]+a*np.cos(b), c[1]+a*np.sin(b)) for a, b in zip(r, tt)]


def _holes(c, seq, phase, sign):
    out = []
    for k in range(64):
        a = np.deg2rad(phase+sign*k*STEP); r = seq[k % 8]; out.append(_circ((c[0]+r*np.cos(a), c[1]+r*np.sin(a)), 3.0, 14, np.rad2deg(a)))
    return out


def front_disc(K, side):
    zs = 1 if side == 'R' else -1; c = FRONT; D = F_DISC
    z0, z1 = (D['z'][0]*zs, D['z'][1]*zs)
    outer = _circ(c, D['r_out'], 360)
    inner = _contour(c, D['r_in'], D['bobbins'], D['r_bob'], 6.0, inward=True)[::-1]
    holes = _holes(c, D['holes'], D['phase_R'] if zs > 0 else D['phase_L'], 1 if zs > 0 else -1)
    K.plate(f'front_disc{side}.ring', [outer]+[inner]+holes, min(z0, z1), max(z0, z1), 'disc', 'stock_frontDisc', bevel=.35, seg=1, origin=c)
    # carrier: inside the ring with 1.5 mm gap, notches round the ring tabs, lobes to the five hub bolts
    # narrow ring 78.5..89.5 with lobes out to the six bobbins and in to the five hub bolts (Bild 5 and 2: gap of 23 mm to the friction ring)
    co = _contour(c, 89.5, D['bobbins'], D['r_bob'], 9.4, inward=False)
    ci = _contour(c, 78.5, F_BOLTS, F_RB, 9.6, inward=True)[::-1]
    bolt = [_circ((c[0]+F_RB*np.cos(np.deg2rad(a)), c[1]+F_RB*np.sin(np.deg2rad(a))), 4.3, 16) for a in F_BOLTS]+[_circ((c[0]+D['r_bob']*np.cos(np.deg2rad(a)), c[1]+D['r_bob']*np.sin(np.deg2rad(a))), 5.1, 20) for a in D['bobbins']]
    K.plate(f'front_disc{side}.carrier', [co]+[ci]+bolt, min(zs*60.6, zs*64.4), max(zs*60.6, zs*64.4), 'anodised', 'stock_frontDisc', bevel=.4, seg=1, origin=c)
    for i, a in enumerate(D['bobbins']):            # bobbins: rivet with washers both sides
        t = np.deg2rad(a); p = c+np.array([D['r_bob']*np.cos(t), D['r_bob']*np.sin(t), 0])
        K.lathe(f'front_disc{side}.bobbin{i}', [(0, zs*58.0), (8.2, zs*58.0), (9.0, zs*58.6), (9.0, zs*59.8), (5.0, zs*60.0), (5.0, zs*65.0),
                                                (8.8, zs*65.2), (8.8, zs*66.4), (8.0, zs*67.2), (3.0, zs*67.2), (2.4, zs*66.4), (0, zs*66.4)],
                p, (0, 0, 1), 'machined', 'stock_frontDisc', sides=32, origin=c)
    for i, a in enumerate(F_BOLTS):                 # hub bolts, black socket heads (detail photo: blue thread lock)
        t = np.deg2rad(a); p = c+np.array([F_RB*np.cos(t), F_RB*np.sin(t), zs*64.4])
        ob = K.bolt(f'front_disc{side}.bolt{i}', p, (0, 0, zs), 8, 'socket', 'dark_steel', 'stock_frontDisc')
    K.mount(f'front_disc_{side}_centre', 'frontDisc', c+(0, 0, zs*62.5), axis=(0, 0, zs), part=f'front_disc{side}.ring',
            note='disc mid-plane; outer face z=%+.1f (stereo cloud), 298 mm, 5 bolts on r 74.8 (Bild 5, 2)' % (zs*65))
    K.mount(f'front_disc_{side}_boltcircle', 'frontDisc', c+(F_RB*np.cos(np.deg2rad(F_BOLTS[0])), F_RB*np.sin(np.deg2rad(F_BOLTS[0])), zs*60.5),
            axis=(0, 0, zs), part=f'front_disc{side}.carrier', size='M8 x5 on PCD 150', note='first bolt; PCD and angle from Bild 5 rectified, hub face z estimated')


def rear_disc(K):
    c = REAR; D = R_DISC
    outer = _circ(c, D['r_out'], 300)
    inner = _contour(c, D['r_in'], D['bolts'], D['r_bolt'], 9.5, inward=True)[::-1]
    bolt = [_circ((c[0]+72*np.cos(np.deg2rad(a)), c[1]+72*np.sin(np.deg2rad(a))), 4.3, 16) for a in D['bolts']]
    K.plate('rear_disc.ring', [outer, inner]+_holes(c, D['holes'], D['phase'], 1)+bolt, D['z'][0], D['z'][1], 'disc', 'stock_rearDisc', bevel=.35, seg=1, origin=c)
    for i, a in enumerate(D['bolts']):
        t = np.deg2rad(a); K.bolt(f'rear_disc.bolt{i}', c+np.array([72*np.cos(t), 72*np.sin(t), 84.0]), (0, 0, 1), 8, 'button', 'zinc', 'stock_rearDisc')
    K.mount('rear_disc_centre', 'rearDisc', c+(0, 0, 81.5), axis=(0, 0, 1), part='rear_disc.ring', note='disc mid-plane (outer face z 84, stereo cloud), 245 mm')
    K.mount('rear_disc_boltcircle', 'rearDisc', c+(72*np.cos(np.deg2rad(40.5)), 72*np.sin(np.deg2rad(40.5)), 79.0), axis=(0, 0, 1), part='rear_disc.ring',
            size='M8 x5 on PCD 144', note='first bolt; PCD and angles from Bild 5 rectified')


def _sector(c, a0, a1, r0, r1, rr=10):
    """side-view outline of a ring sector a0..a1 deg, r0..r1, rounded corners"""
    A = np.linspace(a0, a1, 14); pts = [(c[0]+r1*np.cos(np.deg2rad(a)), c[1]+r1*np.sin(np.deg2rad(a))) for a in A]
    pts += [(c[0]+r0*np.cos(np.deg2rad(a)), c[1]+r0*np.sin(np.deg2rad(a))) for a in A[::-1]]
    return round_poly(pts, rr, 6)


# front caliper outline in the side view, read in Bild 5 (Tech_Black, gamma 2.5) on the outer face z 108: top edge y 380,
# bottom edge y 275, trailing edge x 535.5 (y 292..326); the front edge follows r 106 behind the disc carrier.
# front caliper, rebuilt 22.12.2026 from frames 2, 5, 8 (triangulated, 0.3-2 px). Same mount numbers as in suspension.py
CAL_U = np.array([-.9755, .2201, 0.]); CAL_W = np.array([.2201, .9755, 0.])              # from the axle outwards / upwards along the two mounting bolts
EARS = (np.array([619.7, 373.3, 0.]), np.array([597.5, 275.7, 0.])); EAR_Z = 95.0        # joints to the fork lugs, 100 mm apart
CAPS = ((592.8, 347.1, 15.7, 111.6), (583.5, 308.2, 14.3, 110.6))                         # piston caps: centre, radius, face z
CAL_BODY = [(573, 384), (563, 377), (561.6, 355.5), (557, 345), (556, 323), (540, 316), (536.5, 308), (536.5, 290), (541, 284), (546, 276), (566, 274.5), (590, 281.5), (602, 291), (603, 318), (612, 336), (612, 362), (600, 374), (588, 380)]
CAL_WINDOW = [(530, 344), (565, 344), (572, 336), (572, 322), (565, 317), (530, 317)]     # open back between the two bridges: pads, pin and spring visible
BANJO = np.array([578.2, 372.3, 0.])                                                      # banjo bolt, axis z (2, 5: 0.0 px), head z 123


def front_caliper(K, side):
    """radial 4-piston monoblock: two peanut-shaped cylinder housings joined by an upper and a lower bridge outside the disc, bright piston caps with
    a five-lobe socket on the outer half, tapered ears with the long mounting screws from behind, pads with backing plates, retaining pin and spring in the open back"""
    zs = 1 if side == 'R' else -1; c = FRONT; S3 = np.array([1, 1, zs]); G = 'fork'
    body = poly2d(round_poly(CAL_BODY, [4, 6, 5, 4, 4, 5, 3, 3, 3, 6, 5, 6, 6, 8, 8, 8, 6, 4])); win = poly2d(round_poly(CAL_WINDOW, [0, 4, 4, 4, 4, 0]))
    rad = lambda x, y: np.sqrt((x-c[0])**2+(y-c[1])**2)
    def halves(x, y, z):
        """plate of both halves: chamfered towards the outside, thinner at the trailing edge"""
        b = body(x, y); top = 97-.17*np.clip(566-x, 0, 40)-.10*np.clip(x-606, 0, 20); q = np.maximum(b, np.maximum(z-top, 21-z)); return np.maximum(q, (b+(z-top)+4.5)*.7071)
    cyls = union(*[cyl((x, y, 74), (x, y, zf-2.6), r+3.0, edge=1.3) for x, y, r, zf in CAPS], k=7); cyls_in = union(*[cyl((x, y, 52), (x, y, 15), r+3.0, edge=2.5) for x, y, r, _ in CAPS], k=9)
    f = union(halves, cyls, cyls_in, k=2.5)
    # upper arm to the banjo boss and web to the upper ear
    f = union(f, cyl(BANJO+(0, 0, 80), BANJO+(0, 0, 111.6), 7.6, edge=1), k=3)
    ears = [cyl(p+(0, 0, EAR_Z), p+(0, 0, EAR_Z)+CAL_U*(37.5 if m == 0 else 36.5), 10.4, r2=8.8, edge=1.4) for m, p in enumerate(EARS)]
    f = cut(f, *[cyl(p+(0, 0, EAR_Z)-CAL_U*30, p+(0, 0, EAR_Z)+CAL_U*70, 11.4) for p in EARS[1:]], k=1)          # shadow gap above the lower ear
    f = union(f, *ears, k=1.8)
    f = union(f, prism([(556, 268), (566, 268), (574, 279), (570, 290), (552, 288)], 70, 90, edge=2), k=2.5)              # foot of the lower ear on the bridge
    # disc slot, open back, bore of the housing towards the axle, cooling grooves round the cylinder flank
    disc = lambda x, y, z: np.maximum(np.maximum(rad(x, y)-152.0, 57.6-z), z-67.4)
    pads = lambda x, y, z: np.maximum(np.maximum(np.maximum(rad(x, y)-152.5, 111.5-rad(x, y)), np.abs(z-62.5)-13.2), np.abs((x-c[0])*CAL_W[0]+(y-c[1])*CAL_W[1]-4)-41)      # pad pocket
    window = lambda x, y, z: np.maximum(np.maximum(win(x, y), z-79.5), 45.5-z)
    f = cut(f, disc, pads, window, k=.8)
    skin = union(lambda x, y, z: body(x, y), *[cyl((x, y, -500), (x, y, 500), r+3.0) for x, y, r, _ in CAPS], k=7)
    f = cut(f, *[(lambda z0: (lambda x, y, z: np.maximum(np.maximum(-(skin(x, y, z)+2.6), np.abs(z-z0)-1.5), 585-x+.0*y)))(z0) for z0 in (76.5, 83.5, 90.5, 97.5, 35, 42, 28)], k=.4)
    f = cut(f, *[cyl(p+(0, 0, EAR_Z)-CAL_U*3, p+(0, 0, EAR_Z)+CAL_U*45, 5.1) for p in EARS], cyl((567, 334.2, 40), (567, 334.2, 120), 3.05), *[cyl((x, y, zf-7.3), (x, y, zf+6), r+.25) for x, y, r, zf in CAPS], k=.4)          # caps sit in their bores
    f = union(f, cut(cyl((567, 334.2, 74), (567, 334.2, 85), 7.2, edge=1.2), cyl((567, 334.2, 60), (567, 334.2, 120), 3.05)), k=1.5)                                    # boss of the pad pin
    lo, hi = (530, 256, 11), (628, 394, 115)
    if zs < 0:
        g = f; f = lambda x, y, z: g(x, y, -z); lo, hi = (lo[0], lo[1], -hi[2]), (hi[0], hi[1], -lo[2])
    K.cast(f'front_caliper{side}.body', f, lo, hi, 'cover', G, h=.7, tris=30000)
    for i, (x, y, r, zf) in enumerate(CAPS):
        o = np.array([x, y, 0.])                          # bright cap with a raised rim and a five-lobe socket, one lobe up (2, 5, 8, 23, 26)
        star = [((7.9+1.15*np.cos(5*w))*np.cos(w+np.pi/2), (7.9+1.15*np.cos(5*w))*np.sin(w+np.pi/2)) for w in np.linspace(0, 2*np.pi, 90, endpoint=False)]
        cap = cut(cyl(o+(0, 0, zf-7), o+(0, 0, zf), r, edge=1.1), prism([(x+a, y+b) for a, b in star], zf-2.6, zf+5, edge=0), k=.7)
        cz = (lambda q: (lambda X, Y, Z: q(X, Y, Z*zs)))(cap); a, b = sorted((zs*(zf-7.5), zs*(zf+.8)))
        K.cast(f'front_caliper{side}.cap{i}', cz, (x-r-2, y-r-2, a-1), (x+r+2, y+r+2, b+1), 'zinc', G, h=.4, tris=5000)
    # pads: friction block and steel backing plate, following the disc edge
    for i, (z0, sg) in enumerate(((67.2, 1), (57.8, -1))):
        P = [(c[0]+q*np.cos(np.deg2rad(a)), c[1]+q*np.sin(np.deg2rad(a))) for q, A in ((148.5, np.linspace(155, 181, 12)), (116, np.linspace(181, 155, 12))) for a in A]
        a, b = sorted((zs*z0, zs*(z0+sg*4.6))); K.plate(f'front_caliper{side}.pad{"i" if i else ""}0', [round_poly(P, 3, 3)], a, b, 'trim', G, bevel=.6)
        P = [(c[0]+q*np.cos(np.deg2rad(a)), c[1]+q*np.sin(np.deg2rad(a))) for q, A in ((150.5, np.linspace(154, 164.5, 5)), (160, np.linspace(165.5, 171.5, 3)), (150.5, np.linspace(172.5, 182, 5)), (114, np.linspace(182, 154, 12))) for a in A]
        a, b = sorted((zs*(z0+sg*4.6), zs*(z0+sg*8.7))); K.plate(f'front_caliper{side}.pad{"i" if i else ""}1', [round_poly(P, 2, 3)], a, b, 'iron', G, bevel=.5)
    # pad spring: thin sheet bent over the pads in the open back
    K.pipe(f'front_caliper{side}.pad_spring', [np.array(p)*S3 for p in ((556, 349, 48), (551.5, 350.5, 55), (549, 348, 62.5), (551.5, 350.5, 70), (556, 349, 77))], 1.5, 'steel', G)
    K.pipe(f'front_caliper{side}.pad_spring2', [np.array(p)*S3 for p in ((557.4, 343.4, 49.6), (550.6, 344.6, 57), (550.6, 344.6, 68), (557.4, 343.4, 75.4))], 1.2, 'steel', G)
    for m, p in enumerate(EARS):                        # long mounting screws from behind through the ears into the fork lugs
        L = 37.5 if m == 0 else 36.5; q = p+(0, 0, zs*EAR_Z)
        K.bolt(f'front_caliper{side}.mount{m}', q+CAL_U*L, CAL_U, 10, 'socket', 'dark_steel', G)
        K.mount(f'front_caliper_{side}_ear_{"upper" if m == 0 else "lower"}', 'frontCaliper', q, axis=-CAL_U, forward=(0, 0, zs),
                part=f'front_caliper{side}.body', size='M10 radial, 100 mm', note='caliper ear mount face, triangulated in frames 2, 5, 8 (rms 1-2 px)')
    pin = np.array([567., 334.2, 0.])                    # retaining pin with a rounded head (5, 8: (567, 334.2, 86) 0.5 px)
    K.rod(f'front_caliper{side}.pin', pin+(0, 0, zs*45), pin+(0, 0, zs*85), 3, 'steel', G, sides=16)
    K.lathe(f'front_caliper{side}.pin_head', [(0, 84.8), (5.2, 84.8), (5.4, 85.4), (5.2, 87.2), (3.6, 88.6), (0, 89)], pin, (0, 0, zs), 'steel', G, sides=28)
    pb = np.array([565., 376.5, zs*84]); n = np.array([-.17, .985, 0])          # bleeder with rubber cap at the top trailing corner
    K.rod(f'front_caliper{side}.bleeder', pb-n*2, pb+n*10, 3.5, 'steel', G, sides=6)
    K.rod(f'front_caliper{side}.bleeder_cap', pb+n*8, pb+n*15, 4.8, 'hose', G, sides=20, edge=1.5)
    # banjo: eye ring round a bolt along z, bright rim in frames 2, 5, 23
    b = BANJO*1.; eyes = 2 if side == 'L' else 1
    for e in range(eyes): K.lathe(f'front_caliper{side}.banjo_eye{e or ""}', [(4.9, 112.2+e*7.6-(7.6 if side == 'L' else 0)), (7.6, 112.2+e*7.6-(7.6 if side == 'L' else 0)), (7.9, 112.8+e*7.6-(7.6 if side == 'L' else 0)), (7.9, 118.4+e*7.6-(7.6 if side == 'L' else 0)), (7.6, 119+e*7.6-(7.6 if side == 'L' else 0)), (4.9, 119+e*7.6-(7.6 if side == 'L' else 0))], b, (0, 0, zs), 'zinc', G, sides=40, closed=True)
    K.bolt(f'front_caliper{side}.banjo', b+(0, 0, zs*119.4), (0, 0, zs), 8, 'hex', 'steel', G); K.rod(f'front_caliper{side}.banjo_shank', b+(0, 0, zs*108), b+(0, 0, zs*119.6), 4.9, 'steel', G, sides=20)
    return b+(0, 0, zs*115.6)


def rear_caliper(K):
    """single-piston floating caliper on top of the disc, measured 22.12.2026 in frames 2, 5, 8 (0.4-0.8 px): piston cover (-670.9, 410.5, 132.2) d 43.8, right guide pin (-617.8, 408.5, 118.8),
    left pin (-707, 402.6), banjo (-631.2, 444.9, 124.6), outline of the housing in frame 5; light alloy bracket: right end (-605.7, 393.6, 108.7), step (-670.5, 367.6, 102.6).
    Inner half of the caliper and the part of the bracket behind the swingarm are estimated."""
    G = 'stock_rearDisc'; c = REAR; P = np.array([-670.9, 410.5, 0.]); zz = lambda x, y, z: (P+(0, 0, 0))*0+np.array([x, y, z], float)
    out = round_poly([(-694, 425), (-697, 441), (-690, 449), (-681, 450), (-678.5, 459.5), (-671, 463.5), (-661, 460), (-643.7, 451), (-634, 452), (-623.5, 445), (-624, 436), (-628, 428), (-613.5, 420), (-607, 410), (-609.5, 399),
                      (-618, 396.5), (-630, 401), (-637, 393), (-648, 385.6), (-661, 383.4), (-678.5, 386.7), (-690.5, 393), (-696, 405)], [3, 4, 4, 2, 5, 6, 5, 4, 5, 5, 4, 5, 6, 8, 6, 6, 5, 8, 12, 14, 12, 8, 6], 4)
    rad = lambda x, y, z: np.hypot(x-c[0], y-c[1])
    house = prism(out, 89, 119.5, edge=4); bridge = inter(prism(out, 54, 118, edge=4), lambda x, y, z: 127.5-rad(x, y, z), k=1.5); claw = inter(prism(out, 54, 73.5, edge=3), lambda x, y, z: 88-rad(x, y, z), k=2)
    f = union(union(house, bridge, claw, k=2), cyl(P+(0, 0, 90), P+(0, 0, 127.5), 25.4, r2=23.8, edge=1.6), k=3)
    ribs_ = [rib([(-655, 428), (-640, 444)], 112, 123, 5, edge=1.5), rib([(-686, 430), (-690, 444)], 112, 122, 5, edge=1.5), cyl((-641, 428, 112), (-641, 428, 124), 6.5, edge=1.5), cyl((-631.2, 444.9, 108), (-631.2, 444.9, 121), 8.6, edge=1), cyl((-703, 446, 98), (-703, 446, 117.2), 7.6, edge=1.6)]
    f = cut(union(f, *ribs_, k=2.5), cyl(P+(0, 0, 126), P+(0, 0, 140), 22.3), k=.5)
    K.cast('rear_caliper.body', f, (-716, 378, 50), (-602, 468, 132), 'cover', G, h=.7, tris=26000)
    K.lathe('rear_caliper.cover', [(0, 125.5), (22, 125.5), (22, 131.2), (21, 132.2), (0, 132.2)], P, (0, 0, 1), 'casting', G, sides=72)
    K.lathe('rear_caliper.boot_left', [(5, 95), (11.4, 95), (11.4, 104), (10.4, 105), (10.4, 107), (11.2, 108), (11.2, 115.5), (9.6, 118.5), (5, 118.5)], (-706.8, 402.6, 0), (0, 0, 1), 'hose', G, sides=56, closed=True)
    K.bolt('rear_caliper.pin0', (-706.8, 402.6, 118.4), (0, 0, 1), 8, 'flange', 'steel', G)
    K.lathe('rear_caliper.pin1', [(0, 118.8), (4.5, 118.2), (8, 116), (10, 112), (10.6, 107), (10.6, 95), (0, 95)], (-617.8, 408.5, 0), (0, 0, 1), 'satin', G, sides=56)
    # bracket of bright cast aluminium: under both pins, step above the swingarm, down to the axle (hidden part estimated)
    pl = round_poly([(-719, 402), (-711, 412), (-700, 410), (-695, 397), (-688, 388), (-662, 379), (-637, 383), (-629, 396), (-619, 402), (-605.5, 397), (-603.5, 389), (-640, 362), (-676, 338), (-693, 300), (-718, 291), (-737, 310), (-735, 340), (-747, 352), (-744, 366), (-729, 372), (-719, 384)],
                    [6, 6, 6, 5, 8, 14, 8, 5, 5, 4, 3, 20, 20, 16, 16, 16, 6, 5, 5, 5, 6], 4)
    br = union(prism(pl, 91, 102.6, edge=1.4), prism(round_poly([(-664, 383), (-637, 386), (-627, 397.5), (-606, 397), (-604, 389), (-634, 376), (-664, 373)], 2.5, 3), 98, 108.7, edge=1.2), cyl(c+(0, 0, 87.5), c+(0, 0, 97), 24, edge=.8), k=1.2)
    br = cut(br, cyl(c+(0, 0, 80), c+(0, 0, 120), 13), cyl(c+(0, 0, 93.5), c+(0, 0, 120), 22.5), prism(round_poly([(-705, 379), (-688, 377), (-676, 362), (-690, 352), (-709, 360)], 4, 3), 98.5, 110), k=.6)
    K.cast('rear_caliper.bracket', br, (-752, 286, 85), (-600, 416, 112), 'alloy', G, h=.6, tris=14000)
    for i, z0 in enumerate((81.0-4.2, 81.0+4.6)):
        K.lathe(f'rear_caliper.pad{i}', [(0, -3.6), (17, -3.6), (17, 3.6), (0, 3.6)], P+(0, 1, z0+(-3.8 if i == 0 else 3.8)), (0, 0, 1), 'iron', G, sides=24, fine=True)
    b0, b1 = np.array([-686., 446., 106.]), np.array([-691.5, 458.5, 106.]); u = (b1-b0)/np.linalg.norm(b1-b0)
    K.rod('rear_caliper.bleeder', b0, b1, 3.5, 'steel', G, sides=6); K.rod('rear_caliper.bleeder_cap', b1-2*u, b1+5*u, 4.6, 'hose', G, sides=20, edge=1.5)
    pi = np.array([-631.2, 444.9, 121.]); K.bolt('rear_caliper.banjo', pi+(0, 0, 5.2), (0, 0, 1), 10, 'hex', 'steel', G)
    K.lathe('rear_caliper.banjo_eye', [(5.1, 0), (8.3, 0), (8.3, 5.2), (5.1, 5.2)], pi, (0, 0, 1), 'steel', G, sides=40, closed=True)
    return pi+(0, 0, 2.6)

def abs_parts(K):
    """ABS sensors (sensor rings are in wheels.py): front on the right fork foot, rear on the caliper bracket.
    Positions estimated from Bild 5 (sensor heads hidden behind carrier / swingarm), cables follow the brake lines."""
    # front: sensor body and stay belong to the fork foot (suspension.py); cable traced in 23, 26, 20 (0.8 px): loop round the lower ear, up in front of the
    # caliper, behind the reflector, to the clip beside the brake hose; from there in a sleeve with the hose to the steering head
    K.hose('abs_front.cable', [(677.5, 278, -98), (666, 271, -100), (653, 266, -101), (640, 264.5, -106), (628, 269, -110), (619, 280, -111), (612, 292, -110), (608.5, 304, -110), (610, 317, -110), (613, 330, -110), (616.5, 343, -112), (616, 356, -117), (611, 368, -121),
                               (607, 382, -121), (603, 398, -119), (596, 420, -114), (590, 441, -109), (584, 458, -107), (580, 473, -108), (573, 486, -110), (562, 497, -113), (549, 504, -114), (534, 509, -112), (521, 516, -110), (511, 526, -107), (506.5, 540, -102.5)], 1.9, 'hose', 'fork')
    K.hose('abs_front.sleeve', [(506.5, 539, -102.5), (507, 551, -101), (509.5, 566, -96.5), (516, 584, -91.5), (523.5, 599, -85.5), (531.5, 615, -75), (532.5, 633, -55), (518, 654, -23), (488, 671, 20), (460, 687, 19.5), (428, 700, 20), (398, 707, 22)], 3.6, 'hose', 'fork')
    # rear sensor and its cable loop over the caliper: tri in frames 2, 5, 8 (0.2-2 px; first two points 5 px)
    q = np.array([-735.8, 360.0, 105.5]); K.cast('abs_rear.sensor', union(box(q, (17, 14, 6), edge=1.5), cyl(q+(5, 4, -20), q+(5, 4, 3), 5.6, edge=1), cyl(q+(9, 6, 0), q+(13, 14, 2), 4, edge=1), k=2), q-(16, 16, 24), q+(22, 22, 8), 'trim', 'stock_rearDisc', h=.5, tris=3500)
    K.bolt('abs_rear.screw', q+(-4, -2, 3), (0, 0, 1), 6, 'button', 'dark_steel', 'stock_rearDisc')
    K.hose('abs_rear.cable', [q+(12, 12, 2), (-721.5, 383, 110.5), (-722.8, 397, 113), (-721, 411, 116), (-714.3, 424.1, 119.5), (-704, 434.5, 124), (-689, 442, 129.5), (-671.1, 445.6, 132.5), (-656, 442.5, 131), (-643.4, 438.6, 129.1), (-627, 432.6, 127.5), (-612, 427.4, 126.6),
                              (-595, 424.2, 125.5), (-577.9, 424.2, 125.5), (-556, 433, 130), (-520, 455, 132), (-450, 477.6, 132), (-380, 474, 130), (-300, 461, 127)], 2.2, 'hose', 'stock_rearDisc')

def lines(K, piR, piL, pir):
    """brake hoses. Front, traced 22.12.2026 in 5, 2 / 23, 26, 20 / 32, 34, 35, 1 (0.2-0.9 px): one hose from the ABS unit to the left caliper, a crossover hose from the
    left caliper over the rear end of the fender to the right caliper, the master cylinder hose in front of the lower clamp to the ABS unit (ends above the radiator estimated).
    Rear: from the master cylinder along the swingarm top to the caliper (Bild 8)."""
    off = np.array([0, 0, 7.6]); a, b = piL+off, piL                            # two eyes on the left banjo bolt, z -108 / -115.6
    K.hose('line_front.main', [(398, 700, 32), (426, 693, 28.5), (455, 680, 27), (482, 665, 26), (512, 650, -17), (525, 631, -48), (524.5, 614, -67), (517, 599, -77), (509, 584, -83), (503, 566, -88), (500.5, 549, -93), (500.5, 533, -96),
                               (501.5, 517, -98), (506, 502, -99), (514, 489, -101), (524, 476, -101), (535, 464, -100), (545, 451, -99), (552, 438, -99), (557, 424, -100), (562, 408, -103), (568, 394, -106.5), a+(-3, 9, 0), a+(-1.5, 4, 0)], 4.4, 'hose', 'fork')
    K.hose('line_front.crossover', [b+(-2.5, 4, 0), b+(-7, 12, 0), (563, 398, -115), (555, 413, -113), (547, 430, -113), (536, 445, -111), (521, 456, -107), (505, 464, -103), (489, 473, -100), (476, 484, -94), (464, 497, -82), (457, 512, -64), (455.5, 529, -42), (460, 543, -24), (467, 550, -6), (474, 552, 11),
                                    (489, 544, 42), (501, 531, 66), (511, 517, 82), (520, 501, 91), (529, 484, 95), (536, 467, 95), (543, 449, 96), (550, 432, 99), (556, 414, 104), (562, 397, 110), piR+(-7, 12, 0), piR+(-2.5, 4, 0)], 4.4, 'hose', 'fork')
    for n, q, d in (('L0', a, (-.32, .947, 0)), ('L1', b, (-.52, .854, 0)), ('R0', piR, (-.52, .854, 0))): d = _unit(d); K.rod(f'line_front.fitting_{n}', q+d*6.5, q+d*20, 5.4, 'steel', 'fork', sides=20, edge=.8)
    # clips: white holder of the hose pair, rubber saddle of the crossover on the fender, two P-clips on its rear flanks (5, 23)
    K.cast('line_front.clip', cut(box((503.5, 545, -98), (19, 13, 22), edge=2, R=np.array([[.99, .10, 0], [-.10, .99, 0], [0, 0, 1]])), capsule((500.4, 535, -95.5), (500.5, 556, -91.5), 4.3), capsule((506.6, 530, -102.6), (507.6, 556, -99.5), 3.3), k=.4), (490, 536, -112), (517, 555, -84), 'trim', 'fork', h=.5, tris=3000)
    K.cast('line_front.saddle', cut(union(capsule((462.5, 546.5, -17), (471, 551.3, 3), 8.2), box((468, 540, -7), (15, 15, 20), edge=3), k=3), capsule((459.5, 542, -25), (474.2, 552.2, 11.5), 4.3), k=.4), (448, 528, -32), (486, 562, 16), 'hose', 'fork', h=.6, tris=3500)
    for n, q, d, o in (('R', (523.7, 494, 93.4), (.47, -.87, .2), (-.5, -.3, -.6)), ('L', (490.5, 472.2, -100.3), (.8, .55, -.1), (.35, -.55, .6))):
        K.lathe(f'line_front.pclip_{n}', [(4.5, -5), (6.0, -5), (6.0, 5), (4.5, 5)], q, d, 'steel', 'fork', sides=32, closed=True); w = _unit(o); K.bolt(f'line_front.pclip_bolt_{n}', np.asarray(q)+w*11, -w if n == 'x' else (0, 0, 1 if n == 'R' else -1), 6, 'flange', 'zinc', 'fork')
    K.hose('line_front.master', [(398, 712, 78), (430, 694, 80), (462, 672, 77), (492, 657, 66), (514, 652.5, 57.5), (528, 658, 55), (534.5, 669, 54.8), (539, 681, 54.5), (543, 693.6, 54.3), (545, 706, 54.1), (545.3, 718.3, 54.1), (544, 730.6, 54.4), (541.4, 742.7, 55.4),
                                 (537, 757, 57), (528, 785, 55), (513, 818, 51), (496, 850, 44), (480, 878, 35), (470, 896, 30)], 3.8, 'hose', 'fork')      # upper end between the tubes: hose tri (417, 974, 66) in frames 2, 35
    # rear master cylinder: behind the heel guard, outboard of the right swingarm arm (photo fussraste_auspuff_rechts_01: pushrod
    # visible below the heel guard, line leaves at its top edge). Free space between the arm's outer face (suspension.swingarm.body,
    # raycast: z 168.2-169.4 at x -290..-330, y 364-410) and chassis.heel_guard_R (z 185): body r 7 at z 177 (real body is thicker; estimated).
    mc = np.array([-318., 392., 177.])          # body y 364..420 (estimated, hidden behind the heel guard)
    body = union(cyl(mc+(0, -28, 0), mc+(0, 28, 0), 7, edge=1.5), cyl(mc+(0, 26, 0), mc+(0, 31, 0), 5.5, edge=1),
                 rib([(mc[0], mc[1]+8), HEEL_BOLTS[1]], 179.5, 183.5, 11, edge=1.5), rib([HEEL_BOLTS[1], HEEL_BOLTS[0]], 179.5, 183.5, 10, edge=1.5),
                 *[cyl((*p, 179.5), (*p, 183.5), 7, edge=1) for p in HEEL_BOLTS], k=2)     # flange on the two heel guard bolts (estimated)
    K.cast('rear_master.body', cut(body, *[cyl((*p, 170), (*p, 190), 3.3) for p in HEEL_BOLTS], k=.5),
           (mc[0]-12, mc[1]-34, 166), (-255, mc[1]+36, 188), 'cover', 'chassis', h=.5, tris=9000)
    tip = np.array([-316., 323., 151.])         # top of chassis.brake_pedal_arm at its end (-316, 315), z 145..155
    b0 = mc+(0, -28, 0); u = (tip-b0)/np.linalg.norm(tip-b0)     # pushrod inclined inwards to the pedal arm
    K.rod('rear_master.pushrod', b0+2*u, tip, 4, 'steel', 'chassis', sides=16)
    K.hose('rear_master.boot', [b0+.5*u, b0+14*u], 6.5, 'hose', 'chassis', ribs=2.5, depth=.8)
    # reservoir: flat ribbed cap over a dark box with a level window (corners tri 6-8, 11, rms 1.5-3 px); thick feed hose traced in frames 4-7 (median 0.8 px)
    rv = np.array([-471., 590., 115.]); cap = box(rv+(0, 18, 0), (46, 19, 29), edge=3); ribs = [box(rv+(dx, 27.5, 0), (3., 5, 23), edge=.6) for dx in np.arange(-16, 17, 6.4)]
    K.cast('rear_master.reservoir_cap', cut(cap, *ribs, k=.5), rv-(32, -4, 22), rv+(32, 31, 22), 'trim', 'chassis', h=.6, tris=6000)
    win = [box(rv+(3, -14, 13), (22, 10, 3), edge=1), box(rv+(-21, -14, 0), (3, 10, 14), edge=1)]
    K.cast('rear_master.reservoir', cut(box(rv+(0, -8.5, 0), (42, 35, 25), edge=4), *win, k=.4), rv-(30, 30, 19), rv+(30, 12, 19), 'black', 'chassis', h=.6, tris=5000)
    K.cast('rear_master.reservoir_window', union(box(rv+(3, -14, 11.7), (21, 9, 1.6), edge=.5), box(rv+(-20, -14, 0), (1.6, 9, 13), edge=.5)), rv-(23, 21, 9), rv+(16, -7, 15), 'oil', 'chassis', h=.4, tris=1500)
    K.hose('rear_master.feed', [rv+(12, -26, 6), (-450, 554, 138), (-430, 553, 158), (-408, 550.5, 163), (-395, 546, 161), (-381, 540, 156), (-368.5, 532, 148), (-356.5, 522, 140), (-345, 510.5, 134), (-335, 497, 132),
                                (-326, 482, 137), (-319, 466, 152), (-316, 448, 170), (-317, 432, 178), mc+(-2, 23, 0)], 6.0, 'hose', 'chassis')
    K.hose('line_rear', [mc+(0, 31, 0), (-322, 446, 176), (-345, 474, 160), (-395, 481, 132), (-450, 477.4, 125), (-520, 455, 124.5), (-556, 431, 122.5), (-577.7, 419.4, 121.5), (-594, 415.6, 121.5), (-608.6, 419, 121.4), (-619, 428, 122), pir+(5, -8.5, 0), pir+(1.5, -2.5, 0)],
           4.4, 'hose', 'stock_rearDisc')


def build(K):
    for s in ('R', 'L'): front_disc(K, s)
    rear_disc(K)
    piR = front_caliper(K, 'R'); piL = front_caliper(K, 'L')
    piL = np.array(piL); pir = rear_caliper(K)
    abs_parts(K)
    lines(K, np.array(piR), piL, np.array(pir))
    # chain mount points: wheels.py (sprocket carrier)
