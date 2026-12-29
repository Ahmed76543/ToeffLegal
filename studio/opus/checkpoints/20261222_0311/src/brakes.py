"""Brakes of the MT-09 2024: floating 298 mm front discs, 245 mm rear disc, radial 4-piston front calipers,
single-piston rear caliper with bracket, brake lines, ABS sensors, rear master cylinder with reservoir.

Frame: bike mm, x forward, y up, z right. Disc objects have their origin on the axle (they turn with the wheel).
Measured on the calibrated series (Bild = frame): disc planes from the stereo cloud, hole patterns by blob detection
in Bild 5 / 23 rectified onto the disc plane (holes.py), caliper caps and rear piston cover with measure.py pick.
"""
import numpy as np
from sdf import union, cut, inter, prism, cyl, capsule, round_poly, box, rib, _v, _unit
from wheels import FRONT, REAR
from chassis import HEEL_BOLTS

# ---- front discs (Bild 5 / 23): 64 holes d 6, 8-hole sequence per 45 deg, mirrored on the left disc
F_DISC = dict(r_out=149.0, r_in=113.0, z=(60.0, 65.0), holes=[124, 140.6, 130.9, 120.7, 137.3, 120.9, 130.9, 140.8],
              phase_R=39.8, phase_L=50.6, bobbins=[30+60*i for i in range(6)], r_bob=102.0)
F_BOLTS = [90+72*i for i in range(5)]            # hub bolts r 69 (Bild 5 rectified: 231.6 / 308 deg)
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
    co = _contour(c, D['r_in']-1.8, D['bobbins'], D['r_bob'], 7.5, inward=True)
    ci = _contour(c, 84.0, F_BOLTS, 69.0, 11.5, inward=True)[::-1]
    bolt = [_circ((c[0]+69*np.cos(np.deg2rad(a)), c[1]+69*np.sin(np.deg2rad(a))), 4.3, 16) for a in F_BOLTS]
    K.plate(f'front_disc{side}.carrier', [co]+[ci]+bolt, min(zs*60.6, zs*64.4), max(zs*60.6, zs*64.4), 'anodised', 'stock_frontDisc', bevel=.4, seg=1, origin=c)
    for i, a in enumerate(D['bobbins']):            # bobbins: rivet with washers both sides
        t = np.deg2rad(a); p = c+np.array([D['r_bob']*np.cos(t), D['r_bob']*np.sin(t), 0])
        K.lathe(f'front_disc{side}.bobbin{i}', [(0, zs*58.0), (8.2, zs*58.0), (9.0, zs*58.6), (9.0, zs*59.8), (5.0, zs*60.0), (5.0, zs*65.0),
                                                (8.8, zs*65.2), (8.8, zs*66.4), (8.0, zs*67.2), (3.0, zs*67.2), (2.4, zs*66.4), (0, zs*66.4)],
                p, (0, 0, 1), 'machined', 'stock_frontDisc', sides=32, origin=c)
    for i, a in enumerate(F_BOLTS):                 # hub bolts, black socket heads (detail photo: blue thread lock)
        t = np.deg2rad(a); p = c+np.array([69*np.cos(t), 69*np.sin(t), zs*64.4])
        ob = K.bolt(f'front_disc{side}.bolt{i}', p, (0, 0, zs), 8, 'socket', 'dark_steel', 'stock_frontDisc')
    K.mount(f'front_disc_{side}_centre', 'frontDisc', c+(0, 0, zs*62.5), axis=(0, 0, zs), part=f'front_disc{side}.ring',
            note='disc mid-plane; outer face z=%+.1f (stereo cloud), 298 mm, 5 bolts on r 69 (Bild 5)' % (zs*65))
    K.mount(f'front_disc_{side}_boltcircle', 'frontDisc', c+(69*np.cos(np.deg2rad(F_BOLTS[0])), 69*np.sin(np.deg2rad(F_BOLTS[0])), zs*60.5),
            axis=(0, 0, zs), part=f'front_disc{side}.carrier', size='M8 x5 on PCD 138', note='first bolt; PCD and angle from Bild 5 rectified, hub face z estimated')


def rear_disc(K):
    c = REAR; D = R_DISC
    outer = _circ(c, D['r_out'], 300)
    inner = _contour(c, D['r_in'], D['bolts'], D['r_bolt'], 9.5, inward=True)[::-1]
    bolt = [_circ((c[0]+72*np.cos(np.deg2rad(a)), c[1]+72*np.sin(np.deg2rad(a))), 4.3, 16) for a in D['bolts']]
    K.plate('rear_disc.ring', [outer, inner]+_holes(c, D['holes'], D['phase'], 1)+bolt, D['z'][0], D['z'][1], 'disc', 'stock_rearDisc', bevel=.35, seg=1, origin=c)
    for i, a in enumerate(D['bolts']):
        t = np.deg2rad(a); K.bolt(f'rear_disc.bolt{i}', c+np.array([72*np.cos(t), 72*np.sin(t), 84.0]), (0, 0, 1), 8, 'button', 'steel', 'stock_rearDisc')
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
CAL_OUT = [(553, 380), (662, 380), (662, 275), (543, 275), (535.5, 292), (535.5, 326), (546, 362)]
CAL_A = 169.5                                   # caliper centre line between the piston caps (160.5 / 177.7 deg)
CAL_U = np.array([np.cos(np.deg2rad(CAL_A)), np.sin(np.deg2rad(CAL_A)), 0.]); CAL_W = np.array([CAL_U[1], -CAL_U[0], 0.])
CAL_Z, CAL_FACE = 88.0, 104.0                   # ear plane |z| (fork lugs z 76..100), mount face distance along CAL_U


def _ear(j, a, zs):
    """point on the radial mounting bolt axis j (0 upper, 1 lower; 100 mm apart), a mm from the axle along CAL_U"""
    return FRONT+(50 if j == 0 else -50)*CAL_W+a*CAL_U+(0, 0, zs*CAL_Z)


def front_caliper(K, side):
    """radial 4-piston monoblock. Piston caps (Bild 5 pick): r 129.7 at 160.5 / 177.7 deg, cap face z 110.
    Outline CAL_OUT (Bild 5), halves z 16..59 and 66..108 joined by the bridge, pad window on the trailing side.
    Radial mount 100 mm (estimated from the visible lower ear / fork lug under the caliper, Bild 5): two ears along CAL_U,
    mount faces 104 mm from the axle, socket bolts from behind into the fork lugs."""
    zs = 1 if side == 'R' else -1; c = FRONT; ang = (160.5, 177.7)
    rin = lambda x, y, z: 106-np.sqrt((x-c[0])**2+(y-c[1])**2)
    body = inter(prism(round_poly(CAL_OUT, [9, 2, 2, 9, 12, 14, 12]), 16, 108, edge=5), rin, k=4)
    slot = prism(_sector(c, 125, 215, 60, 157.5, 2), 58.4, 66.6, edge=0)
    window = prism(_sector(c, 161, 178, 152, 200, 4), 52, 73, edge=1.5)          # pad window, open to the back
    bump = union(*[cyl(c+(129.7*np.cos(np.deg2rad(a)), 129.7*np.sin(np.deg2rad(a)), 60), c+(129.7*np.cos(np.deg2rad(a)), 129.7*np.sin(np.deg2rad(a)), 110.5), 17.5, edge=3) for a in ang])
    ears = union(*[cyl(_ear(j, CAL_FACE, 1), _ear(j, CAL_FACE+22, 1), 10.5, edge=1.5) for j in (0, 1)])
    pockets = [cyl(_ear(j, CAL_FACE+22, 1), _ear(j, CAL_FACE+37, 1), 9) for j in (0, 1)]          # bolt head recesses
    pin = np.array([*(c[:2]+162*CAL_U[:2]), 0.])
    f = cut(union(body, bump, k=4), slot, window, k=1.5)
    def lugs(x, y, z):                       # fork lug zone (suspension.fork.foot): |w - ear| < 14, z 74..101, nearer the axle than the ear face
        u = (x-c[0])*CAL_U[0]+(y-c[1])*CAL_U[1]; w = (x-c[0])*CAL_W[0]+(y-c[1])*CAL_W[1]
        return np.maximum(np.maximum(u-CAL_FACE, np.minimum(np.abs(w-50), np.abs(w+50))-14), np.maximum(74-z, z-101))
    f = cut(union(f, ears, k=3), lugs, *pockets, cyl(_ear(0, CAL_FACE-2, 1), _ear(0, CAL_FACE+24, 1), 5.1), cyl(_ear(1, CAL_FACE-2, 1), _ear(1, CAL_FACE+24, 1), 5.1),
            cyl(pin+(0, 0, 44), pin+(0, 0, 112), 3.05), k=.6)
    lo = (c[0]-185, c[1]-50, 10); hi = (c[0]-48, c[1]+86, 116)
    if zs < 0:
        g = f; f = lambda x, y, z: g(x, y, -z); lo, hi = (lo[0], lo[1], -hi[2]), (hi[0], hi[1], -lo[2])
    K.cast(f'front_caliper{side}.body', f, lo, hi, 'cover', 'fork', h=.8, tris=26000)
    for i, a in enumerate(ang):
        t = np.deg2rad(a); K.bolt(f'front_caliper{side}.cap{i}', c+(129.7*np.cos(t), 129.7*np.sin(t), zs*110.2), (0, 0, zs), 12, 'torx', 'machined', 'fork')
        K.lathe(f'front_caliper{side}.pad{i}', [(0, -4.6), (21, -4.6), (21, 4.6), (0, 4.6)], c+(130*np.cos(t), 130*np.sin(t), zs*(58.4-4.6)), (0, 0, 1), 'iron', 'fork', sides=24, fine=True)
        K.lathe(f'front_caliper{side}.padi{i}', [(0, -4.6), (21, -4.6), (21, 4.6), (0, 4.6)], c+(130*np.cos(t), 130*np.sin(t), zs*(66.6+4.6)), (0, 0, 1), 'iron', 'fork', sides=24, fine=True)
    for j in (0, 1):                                 # radial mounting bolts from behind through the ears into the fork lugs
        K.bolt(f'front_caliper{side}.mount{j}', _ear(j, CAL_FACE+22, zs), CAL_U, 10, 'socket', 'dark_steel', 'fork')
        K.mount(f'front_caliper_{side}_ear_{"upper" if j == 0 else "lower"}', 'frontCaliper', _ear(j, CAL_FACE, zs), axis=-CAL_U, forward=(0, 0, zs),
                part=f'front_caliper{side}.body', size='M10 radial, 100 mm (estimated)',
                note='caliper ear mount face; the fork lug must end here (lug bore along axis, z +-76..100)')
    # pad pin through both halves across the pad window (bores r 3.05), head on the outer face
    K.rod(f'front_caliper{side}.pin', pin+(0, 0, zs*45), pin+(0, 0, zs*108.6), 3, 'steel', 'fork', sides=16)
    K.lathe(f'front_caliper{side}.pin_head', [(0, 107.6), (5, 107.6), (5.4, 108.2), (5.4, 109.6), (4.6, 110.4), (0, 110.4)], pin*(1, 1, 0)*(1, 1, zs), (0, 0, zs),
            'steel', 'fork', sides=24)
    # bleeder with rubber cap on top of the outer half (Bild 5: small part at the top trailing corner)
    pb = np.array([566., 378.5, zs*100]); n = np.array([-.17, .985, 0])
    K.rod(f'front_caliper{side}.bleeder', pb, pb+n*12, 3.5, 'steel', 'fork', sides=6)
    K.rod(f'front_caliper{side}.bleeder_cap', pb+n*10, pb+n*17, 4.8, 'hose', 'fork', sides=20, edge=1.5)
    # banjo inlet on top of the outer half, between bleeder and upper ear
    pe = np.array([575., 379.0, zs*80])
    K.rod(f'front_caliper{side}.banjo_eye', pe, pe+(0, 11, 0), 8, 'steel', 'fork', sides=32, edge=1)
    K.bolt(f'front_caliper{side}.banjo', pe+(0, 11, 0), (0, 1, 0), 10, 'hex', 'steel', 'fork')
    return pe+(0, 5.5, 0)


def rear_caliper(K):
    """single-piston floating caliper on top of the disc, piston cover (NISSIN) picked in Bild 5 at
    (-660.7, 422.1, 129): r 120, 63 deg. Bracket from the axle to the caliper, torque arm to the swingarm."""
    c = REAR; a0 = 63.1; t = np.deg2rad(a0)
    body = prism(_sector(c, a0-24, a0+22, 92, 140, 9), 68, 126, edge=4)
    cover = cyl(c+(120*np.cos(t), 120*np.sin(t), 100), c+(120*np.cos(t), 120*np.sin(t), 129), 21, edge=3)
    slot = prism(_sector(c, a0-40, a0+40, 60, 126, 1), 77.4, 85.6)
    f = cut(union(body, cover, k=4), slot, k=1)
    K.cast('rear_caliper.body', f, (c[0]-30, c[1]+40, 60), (c[0]+110, c[1]+150, 134), 'cover', 'stock_rearDisc', h=.8, tris=16000)
    # bracket (outside the disc, z 87.5..93.5): axle boss, arm up to the caliper slide pins (outline estimated)
    ol = [(c[0]+x, c[1]+y) for x, y in ((-20, -16), (18, -20), (62, 28), (100, 58), (78, 120), (42, 106), (6, 40), (-24, 12))]
    brf = cut(prism(round_poly(ol, 9, 6), 87.5, 93.5, edge=1.2), cyl(c+(0, 0, 80), c+(0, 0, 100), 13))
    K.cast('rear_caliper.bracket', brf, (c[0]-30, c[1]-30, 85), (c[0]+110, c[1]+130, 96), 'casting', 'stock_rearDisc', h=.6, tris=6000)
    for i, a in enumerate((a0-22, a0+20)):
        tt = np.deg2rad(a); K.bolt(f'rear_caliper.pin{i}', c+(108*np.cos(tt), 108*np.sin(tt), 126), (0, 0, 1), 8, 'hex', 'steel', 'stock_rearDisc')
    for i, zz in enumerate((81.0-4.2, 81.0+4.2+0.4)):
        K.lathe(f'rear_caliper.pad{i}', [(0, -3.8), (17, -3.8), (17, 3.8), (0, 3.8)], c+(108*np.cos(t), 108*np.sin(t), zz+(-3.8 if i == 0 else 3.8)), (0, 0, 1), 'iron', 'stock_rearDisc', sides=24, fine=True)
    tb = np.deg2rad(a0+18); pb = c+(136*np.cos(tb), 136*np.sin(tb), 110)
    K.rod('rear_caliper.bleeder', pb, pb+(np.cos(tb)*10, np.sin(tb)*10, 0), 3.5, 'steel', 'stock_rearDisc', sides=6)
    K.rod('rear_caliper.bleeder_cap', pb+(np.cos(tb)*8, np.sin(tb)*8, 0), pb+(np.cos(tb)*14, np.sin(tb)*14, 0), 4.6, 'hose', 'stock_rearDisc', sides=20, edge=1.5)
    ti = np.deg2rad(a0-14); pi = c+(140*np.cos(ti), 140*np.sin(ti), 112)
    K.bolt('rear_caliper.banjo', pi, (np.cos(ti), np.sin(ti), 0), 10, 'hex', 'steel', 'stock_rearDisc')
    return pi


def abs_parts(K):
    """ABS sensors (sensor rings are in wheels.py): front on the right fork foot, rear on the caliper bracket.
    Positions estimated from Bild 5 (sensor heads hidden behind carrier / swingarm), cables follow the brake lines."""
    f = FRONT; p = f+(np.cos(np.deg2rad(70))*54, np.sin(np.deg2rad(70))*54, -70)      # left fork foot (Bild 23)
    K.cast('abs_front.sensor', union(box(p, (14, 26, 10), edge=2), cyl(p+(0, 0, -12), p+(0, 0, 4), 6, edge=1), k=2), p-(18, 22, 18), p+(18, 22, 10), 'trim', 'fork', h=.5, tris=3000)
    # cable along the inner side of the foot to the back of the left fork leg, then with the brake hose (clear of leg and fender)
    K.hose('abs_front.cable', [p+(0, 12, -2), (722, 392, -74), (690, 416, -75), (640, 424, -76), (590, 428, -78), (552, 440, -84), (540, 505, -82),
                               (521, 590, -80), (492, 655, -62), (455, 690, -45), (440, 705, -48)], 2.4, 'hose', 'fork')
    r = REAR; q = r+(np.cos(np.deg2rad(40))*54, np.sin(np.deg2rad(40))*54, 92)     # on the bracket (detail photo)
    K.cast('abs_rear.sensor', union(box(q, (12, 22, 10), edge=2), cyl(q+(0, 0, -9), q+(0, 0, 4), 5.5, edge=1), k=2), q-(16, 18, 14), q+(16, 18, 10), 'trim', 'stock_rearDisc', h=.5, tris=3000)
    # cable beside line_rear over the hose clips, then on the arm top towards the pivot (end estimated, harness not modelled)
    K.hose('abs_rear.cable', [q+(0, 10, 4), q+(30, 40, 14), r+(120, 120, 118), (-560, 445.6, 132), (-450, 477.6, 132), (-380, 474, 130), (-300, 461, 127)],
           2.4, 'hose', 'stock_rearDisc')


def lines(K, piR, piL, pir):
    """brake hoses: both front calipers up behind the fork legs to the splitter under the lower triple clamp
    (estimated, x 452 y 688 z 0, hidden in all frames; clear of cooling.regulator) the master hose leaves forwards (clear of cooling.regulator and
    chassis.frame_head), passes behind the right fork leg to z 158 and rises to the end of cockpit.brake_hose (460, 925, 140); rear from the master cylinder
    along the swingarm top to the caliper (Bild 8: hose over the swingarm)."""
    sp = np.array([452., 688., 0.])
    for side, pi in (('R', piR), ('L', piL)):
        zs = 1 if side == 'R' else -1
        f0 = pi+(-17, 5, 0)                      # banjo fitting leaves the eye backwards, hose up behind the fork leg
        path = [f0, f0+(-10, 8, 0), (548, 430, zs*86), (534, 505, zs*92), (515, 590, zs*90), (495, 651, zs*62), (472, 676, zs*32), sp+(3, -4, zs*13)]
        K.hose(f'line_front{side}', path, 4.6, 'hose', 'fork')
        K.rod(f'line_front{side}.fitting', pi+(-6, 1.5, 0), f0+(-2, .6, 0), 5.2, 'steel', 'fork', sides=6)
    tab = box(sp+(-1, 8.5, 0), (10, 9, 14), edge=2)                  # mounting tab up to the lower clamp (bottom y ~700..707 at x 456..446)
    K.cast('line_front.splitter', union(box(sp, (22, 14, 30), edge=3), tab, k=2), sp-(14, 10, 18), sp+(14, 22, 18), 'anodised', 'fork', h=.5, tris=2500)
    K.hose('line_front.master', [sp+(9, -4, 6), (478, 671, 20), (498, 655, 44), (514, 642, 100), (506, 668, 148), (474, 700, 158), (464, 730, 158), (450, 790, 156), (442, 850, 152), (452, 900, 145), (460, 925, 140)], 4.6, 'hose', 'fork')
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
    rv = np.array([-482., 592., 142.])          # reservoir: picked in Bild 23 (-486, 611, 145), seen in Bild 5
    K.lathe('rear_master.reservoir', [(0, -18), (14, -18), (16, -14), (16, 12), (0, 12)], rv, (0, 1, 0), 'oil', 'chassis', sides=32)
    K.lathe('rear_master.reservoir_cap', [(0, 12), (17.5, 12), (17.5, 19), (15.5, 21), (0, 21)], rv, (0, 1, 0), 'trim', 'chassis', sides=32)
    # feed behind/below chassis.pass_bracket_R, feed and line outside the arm (top crest z 125: y 460 at x -340, 450 at -420, 430 at -480, 402 at -560); line_rear rests on the
    # two swingarm.hose_clip rings (centre y 466 / 434, r 6.5, z 118..132)
    K.hose('rear_master.feed', [rv+(0, -18, 0), (-493, 545, 140), (-490, 505, 146), (-420, 474, 170), (-350, 450, 178), (-332, 425, 178), mc+(-7, 22, 0)], 4.0, 'hose', 'chassis')
    K.hose('line_rear', [mc+(0, 31, 0), (-322, 446, 176), (-345, 474, 160), (-395, 481, 132), (-450, 477.4, 125), (-560, 445.4, 125), pir+(-30, 10, 0), pir],
           4.4, 'hose', 'stock_rearDisc')


def build(K):
    for s in ('R', 'L'): front_disc(K, s)
    rear_disc(K)
    piR = front_caliper(K, 'R'); piL = front_caliper(K, 'L')
    piL = np.array(piL); pir = rear_caliper(K)
    abs_parts(K)
    lines(K, np.array(piR), piL, np.array(pir))
    # chain mount points: wheels.py (sprocket carrier)
