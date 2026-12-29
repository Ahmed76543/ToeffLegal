"""Cockpit of the MT-09 2024: handlebar, grips, bar ends, risers, switch gear, levers, front brake master cylinder with
reservoir, clutch perch, mirrors, TFT, cables, ignition lock.

Frame: mm, x forward, y up, z rider's right. Measured on the calibrated Yamaha 360 series (frame numbers in comments,
5 = right side, 14 = rear, 23 = left side, 32 = front). Triangulation with refcal/measure.py and silhouette fits.
"""
import numpy as np
import bpy
from sdf import *
from sdf import _unit
from kit import mz

def unit(a): a = np.asarray(a, float); return a/np.linalg.norm(a)
Y = np.array([0., 1., 0.])
# ---- measured anchors --------------------------------------------------------------------------------------------
END = np.array([235.0, 1055.7, 409.0])      # outer face of the right bar-end weight (tri 5/14/32, rms .3 px); left -408.2
FLANGE = np.array([276.5, 1055.7, 261.7])   # throttle-tube flange on the grip axis (tri 7/12/14/16/32/34)
A = unit(END-FLANGE)                         # right grip axis, outward: 15.7 deg sweep back, horizontal (all frames)
F = np.array([A[2], 0., -A[0]])              # forward, perpendicular to the grip axis
BAR_C = np.array([369.0, 1007.0, 0.0])       # centre section axis (silhouette fit frames 11-35, 1 px rms)
SLOPE_LO = np.array([369.0, 1007.0, 101.0])  # virtual corner centre section / rising section (fit)
SLOPE_HI_Z = 153.0                           # rising section meets the grip axis (fit)
STEER = unit((-0.4226, 0.9063, 0.0))         # steering axis (25 deg caster), risers stand on it
BAR_ENDW = 36.0                              # bar-end weight length along the axis (14: 25 px)
MIRROR_BASE = np.array([299.0, 1078.0, 171.0])   # mirror thread on the master-cylinder clamp; stem x = 299 (5, 14)
RES_C = np.array([337.6, 1122.3, 134.0])     # brake fluid reservoir centre (tri 5/14/32)
LEVER_BALL_R = np.array([338.8, 1027.5, 392.3])  # brake lever ball (tri 3/5/7/9/14/32, rms 1.1 px)
LEVER_BALL_L = np.array([371.2, 1026.7, -382.5]) # clutch lever ball (tri 14/23/32, rms .5 px)
TFT_TOP = np.array([512.0, 1059.3, 0.0])     # top front edge of the TFT face, corners z = +-85 (tri 5/14, 23/14)
TFT_BOT = np.array([436.6, 981.4, 0.0])      # bottom rear edge (5: 1313,328 at z 85)
TOP_CLAMP = np.array([430.0, 956.4, 0.0])    # 3 mm below the top face of the top clamp, 42 mm ahead of the steering axis (suspension.py)

def at(z, s=1):
    """point on the grip axis at lateral position |z| (s = side)"""
    p = END+A*((abs(z)-END[2])/A[2]); p[2] *= s; return p
def axis(s): a = A.copy(); a[2] *= s; return a
def fwd(s): f = F.copy(); f[2] *= s; return f
def lp(O, s, u, v, w):
    """local (u forward, v up, w outward along the bar) -> world, O on the right-side axis"""
    p = np.asarray(O, float)+u*F+v*Y+w*A; p = p.copy(); p[2] *= s; return p
def local(fl, O, s=1):
    """sdf given in the local bar frame of side s"""
    O = np.asarray(O, float)
    def g(x, y, z):
        X, Yy, Z = x-O[0], y-O[1], s*z-O[2]
        return fl(X*F[0]+Z*F[2], Yy, X*A[0]+Z*A[2])
    return g
def lbounds(O, s, lo, hi, m=3):
    c = np.array([lp(O, s, u, v, w) for u in (lo[0], hi[0]) for v in (lo[1], hi[1]) for w in (lo[2], hi[2])]); return c.min(0)-m, c.max(0)+m
def fillet(a, b, c, R, n=12):
    u, v = unit(a-b), unit(c-b); ang = np.arccos(np.clip(u@v, -1, 1)); t = R/np.tan(ang/2); o = b+unit(u+v)*R/np.sin(ang/2)
    s0, e0 = b+u*t-o, b+v*t-o; w = np.pi-ang
    return np.array([o+(np.sin((1-k)*w)*s0+np.sin(k*w)*e0)/np.sin(w) for k in np.linspace(0, 1, n)])

def bar_path():
    """right half of the bar centre line from z = 0 to the bar-end weight, with radii (conical bar)"""
    P1 = SLOPE_LO; P2 = at(SLOPE_HI_Z); tube_end = END-A*BAR_ENDW
    c = np.array([P1[0], P1[1], 0.]); f1 = fillet(c, P1, P2, 45); f2 = fillet(P1, P2, END, 50)
    p = np.concatenate([np.linspace(c, f1[0], 5)[:-1], f1, np.linspace(f1[-1], f2[0], 5)[1:-1], f2, np.linspace(f2[-1], tube_end, 12)[1:]])
    r = np.interp(p[:, 2], [0, 120, 165, 205, 500], [13.3, 13.6, 13.6, 11.1, 11.1])     # 26.6 mm centre (18: 17.5 px), 22.2 grips
    return p, r

def handlebar(K):
    p, r = bar_path(); P = np.concatenate([mz(p[::-1]), p[1:]]); R = np.concatenate([r[::-1], r[1:]])
    K.pipe('handlebar', P, R, 'anodised', 'stock_handlebar', smooth=1, sides=40)
    K.mount('handlebar_clamp_centre', 'handlebar', BAR_C, axis=(0, 0, 1), forward=(1, 0, 0), part='handlebar', size='26.6 mm (gemessen 26-27 mm)')
    for s, n in ((1, 'right'), (-1, 'left')):
        e = at(END[2], s); K.mount(f'handlebar_end_{n}', 'handlebar', e, axis=axis(s), forward=fwd(s), part='handlebar', size='22.2 mm')
        K.mount(f'bar_end_thread_{n}', 'handGuard', e, axis=axis(s), forward=fwd(s), part=f'bar_end.{n}', size='M6', note='Gewinde geschaetzt, Position gemessen')

def bar_ends(K):
    for s, n in ((1, 'right'), (-1, 'left')):
        e = at(END[2], s); a = axis(s); b = e-a*BAR_ENDW
        prof = [(9, 0), (13.6, 0), (15.0, 1.2), (15.3, 2.5), (15.3, 9), (14.5, 9.8), (14.5, 11.2), (15.3, 12), (15.3, 19), (14.5, 19.8), (14.5, 21.2),
                (15.3, 22), (15.3, 33.2), (14.6, 35.2), (13.6, 36), (6.5, 36)]
        K.lathe(f'bar_end.{n}', prof, b, a, 'anodised', 'stock_handlebar', sides=56)
        K.lathe(f'bar_end_ring.{n}', [(13.0, 34.6), (14.7, 34.6), (14.1, 36.1), (12.4, 36.1)], b, a, 'machined', 'stock_handlebar', sides=56, closed=True, fine=True)
        K.bolt(f'bar_end_bolt.{n}', e-a*.3, a, 6, 'socket', 'dark_steel', 'stock_handlebar')

def grips(K):
    """rubber grips: waffle zone at the inner end, smooth body with moulded lines, end collar (photos schalter_*)"""
    for s, n, z0 in ((1, 'right', 266.0), (-1, 'left', 277.0)):
        g0 = at(z0, s); a = axis(s); L = (END[2]-BAR_ENDW*A[2]-z0)/A[2]-.5
        H = np.arange(0, L+.01, .8); prof = []
        for h in H:
            r = 15.2 if h < 30 else 15.2+.9*np.sin(np.clip((h-30)/(L-38), 0, 1)*np.pi)**.7
            if h < 3: r = 16.6
            elif h < 4.5: r = 15.0
            if h > L-9: r = 16.6 if h > L-7.5 else 15.6
            prof.append((r, h))
        prof = [(11.3, 0)]+prof+[(11.3, H[-1])]
        Hs = np.array([0]+list(H)+[H[-1]])
        def rf(t, i, Hs=Hs):
            h = Hs[i]
            if 5 < h < 30:      # diamond knurl: two crossing helices, 1.0 mm deep (photo schalter_links/rechts)
                k = np.cos(16*t+h*1.1)*np.cos(16*t-h*1.1); return 1+.035*(k > .2)
            if 34 < h < L-12:   # moulded diagonal lines (shallow)
                return 1-.012*(np.abs(np.sin(3*t+h*.06)) < .05)
            return np.ones_like(t)
        K.lathe(f'grip.{n}', prof, g0, a, 'grip', 'stock_grip', sides=96, rfun=rf)
        K.mount(f'grip_start_{n}', 'grip', g0, axis=a, forward=fwd(s), part=f'grip.{n}')
        K.mount(f'grip_end_{n}', 'grip', g0+a*H[-1], axis=a, forward=fwd(s), part=f'grip.{n}')
    # throttle tube flange (right) (7, 12, 14: r 24)
    K.lathe('throttle_flange', [(11.2, 0), (21, 0), (24, 1.2), (24, 3.0), (22, 4.2), (15.5, 4.6), (11.2, 4.6)], at(260.2), A, 'satin', 'stock_grip', sides=64)

def risers(K):
    """bar clamps on the top yoke: post along the steering axis, split cap, two bolts per cap (bolt heads 10/12/14/16/18)"""
    up = STEER; fw = unit(np.cross(up, (0, 0, 1)))       # forward perpendicular to the steering axis
    fw = fw if fw[0] > 0 else -fw
    for s, n in ((1, 'right'), (-1, 'left')):
        c = BAR_C+np.array([0, 0, 50.5*s])
        R = np.array([fw, up, (0, 0, 1)])
        cap = box(c+up*8, (62, 26, 30), edge=6, R=R)
        base = union(box(c-up*14, (52, 30, 30), edge=6, R=R), cyl(c-up*20, c-up*56, 16, edge=2), k=6)
        body = cut(union(cap, base, k=2), cyl(c-(0, 0, 30), c+(0, 0, 30), 13.6))
        gap = box(c, (80, 1.2, 40), R=R)                                             # cap split line
        body = cut(body, gap)
        lo = c-(60, 80, 26); hi = c+(60, 50, 26)
        K.cast(f'riser.{n}', body, lo, hi, 'anodised', 'stock_handlebar', h=.6, tris=14000)
        for j, d in ((0, -25), (1, 25)):                                              # bolt heads on the cap (M8 socket)
            q = c+fw*d+up*21
            K.bolt(f'riser_bolt.{n}.{j}', q, up, 8, 'socket', 'dark_steel', 'stock_handlebar')
            K.mount(f'riser_bolt_{n}_{"rear" if d < 0 else "front"}', 'riser', q, axis=up, forward=fw, part=f'riser.{n}', size='M8',
                    note='Kopf gemessen (hinten, Bild 10-18), vorne symmetrisch geschaetzt')

def switch_right(K):
    """right switch box (14: z 203..272, y 1001..1098; 5: x 245..315): MODE button, red start/stop rocker"""
    O = at(231.0)
    def body(u, v, w):
        top = box((0, 12, 0), (66, 58, 54), edge=12)(u, v, w)
        low = box((-3, -30, 0), (58, 48, 50), edge=10)(u, v, w)
        d = _smin2(top, low, 8)
        d = np.maximum(d, -(box((-36, 10, 0), (6, 22, 24), edge=3)(u, v, w)))       # recess for MODE
        groove = np.maximum(np.abs(v+2)-.45, -(d+.9))                                  # split line
        return np.maximum(d, -groove)
    lo, hi = lbounds(O, 1, (-38, -58, -30), (38, 44, 30))
    K.cast('switch_right', local(body, O), lo, hi, 'trim', 'controls', h=.6, tris=24000)
    K.cast('switch_right_mode', local(box((-33.5, 10, 0), (3.5, 17, 19), edge=1.4), O), *lbounds(O, 1, (-37, 0, -12), (-30, 20, 12)), 'satin', 'controls', h=.35, tris=2500)
    K.cast('switch_right_start', local(union(box((2, 41.5, 7), (24, 7, 18), edge=2.2), box((-8, 43.5, 7), (6, 5, 18), edge=1.5), k=1), O),
           *lbounds(O, 1, (-14, 35, -5), (17, 49, 19)), 'red', 'controls', h=.35, tris=4000)
    for j, (v, w) in enumerate(((-38, -15), (-38, 15))):                               # housing screws underneath
        K.bolt(f'switch_right_screw.{j}', lp(O, 1, 4, v-14, w), -Y, 5, 'socket', 'dark_steel', 'controls', fine=True)
def _smin2(a, b, k): h = np.maximum(k-np.abs(a-b), 0)/k; return np.minimum(a, b)-h*h*k*.25

def switch_left(K):
    """left switch box (14: z -209..-274, y 1014..1113): 4-way pad, home, indicator, horn, red hazard, SET/- rocker, cruise"""
    O = at(241.0); s = -1
    def body(u, v, w):
        top = box((0, 16, 0), (70, 60, 62), edge=12)(u, v, w)
        low = box((-2, -28, 0), (62, 46, 58), edge=10)(u, v, w)
        tower = box((-4, 46, -6), (40, 22, 40), edge=7)(u, v, w)                        # top button tower (SET, cruise)
        d = _smin2(_smin2(top, low, 8), tower, 6)
        groove = np.maximum(np.abs(v+2)-.45, -(d+.9)); return np.maximum(d, -groove)
    K.cast('switch_left', local(body, O, s), *lbounds(O, s, (-40, -56, -34), (40, 60, 34)), 'trim', 'controls', h=.6, tris=26000)
    btn = lambda c, sz, e: box(c, sz, edge=e)
    K.cast('switch_left_pad', local(union(cyl((-35.5, 14, 5), (-37.5, 14, 5), 15, edge=.8), cyl((-36, 14, 5), (-43, 14, 5), 6.5, edge=1.5), k=1), O, s),
           *lbounds(O, s, (-45, -3, -12), (-33, 31, 22)), 'satin', 'controls', h=.35, tris=6000)
    parts = {'switch_left_home': ((-35.8, -4, -18), (4, 11, 13), 1.5, 'satin'), 'switch_left_turn': ((-34.5, -24, 2), (5, 10, 30), 1.8, 'satin'),
             'switch_left_horn': ((-33.5, -39, 10), (5, 8, 14), 1.5, 'satin'), 'switch_left_hazard': ((-33.5, -39, -8), (5, 8, 14), 1.5, 'red'),
             'switch_left_set': ((-10, 58.5, 2), (12, 5, 13), 1.5, 'satin'), 'switch_left_cruise': ((8, 58, -12), (10, 4, 10), 2, 'satin'),
             'switch_left_pass': ((38, 30, -6), (10, 7, 16), 2, 'satin')}
    for nm, (c, sz, e, m) in parts.items():
        c = np.array(c, float); hs = np.array(sz)/2+2
        K.cast(nm, local(btn(c, sz, e), O, s), *lbounds(O, s, c-hs, c+hs), m, 'controls', h=.35, tris=2000)

def levers(K):
    """polished levers with ball ends (chrome), pivot boss with span adjuster"""
    for s, n, ball, piv in ((1, 'right', LEVER_BALL_R, np.array([392.0, 1032.0, 222.0])), (-1, 'left', LEVER_BALL_L, np.array([388.0, 1034.0, -224.0]))):
        g = 'stock_levers__right' if s > 0 else 'stock_levers__left'
        mid1 = piv+np.array([-4, -2, 26*s]); mid2 = piv+np.array([-26, -4, 62*s]); mid3 = ball+np.array([4, 1, -48*s])
        path = np.array([piv, mid1, mid2, mid3, ball-np.array([0, 0, 7*s])])
        sec = np.array([(.55*np.cos(t), np.sin(t)) for t in np.linspace(0, 2*np.pi, 20, endpoint=False)])   # blade 7.7 wide, 14 tall (32)
        K.pipe(f'lever.{n}', path, [7.6, 8, 7.4, 6.4, 5.2], 'chrome', g, smooth=8, sides=20, section=sec)
        K.cast(f'lever_ball.{n}', sphere(ball, 7.2), ball-9, ball+9, 'chrome', g, h=.3, tris=1500)
        K.lathe(f'lever_pivot.{n}', [(0, -12), (7.5, -12), (8, -10), (8, 9), (7, 10.5), (0, 10.5)], piv, (0, 1, 0), 'alloy', g, sides=32)
        K.lathe(f'lever_adjuster.{n}', [(0, 0), (6.5, 0), (7, 1), (7, 6), (6.5, 7), (0, 7)], piv+np.array([-14, -10, 6*s]), (0, -1, 0), 'black', g, sides=24,
                rfun=lambda t, i: 1+.05*(np.cos(10*t) > 0))
        K.mount(f'lever_pivot_{n}', 'levers', piv, axis=(0, 1, 0), forward=fwd(s), part=f'lever.{n}', note='Drehpunkt aus Hebelverlauf (Bild 5/14/32) abgeleitet, +-5 mm')

def master_cylinder(K):
    """right: radial front brake pump on the bar, separate reservoir with bracket and hose (5: 1248,235)"""
    O = at(171.0)
    def body(u, v, w):
        clamp = np.maximum(np.sqrt(u*u+v*v)-20, np.abs(w)-14)
        bore = capsule((6, -12, 8), (86, -18, 34), 12)(u, v, w)
        boss = cyl((98, -6, 50), (98, -40, 50), 10, edge=2)(u, v, w)
        d = _smin2(_smin2(clamp, bore, 6), boss, 5)
        return np.maximum(d, -(np.sqrt(u*u+v*v)-11.4))
    K.cast('master_cylinder', local(body, O), *lbounds(O, 1, (-24, -42, -16), (112, 24, 62)), 'casting', 'stock_levers__right', h=.6, tris=16000)
    K.cast('master_cylinder_cap', local(box((-17, 0, 0), (8, 36, 26), edge=3), O), *lbounds(O, 1, (-24, -22, -16), (-10, 22, 16)), 'casting', 'stock_levers__right', h=.6, tris=3000)
    for j, v in enumerate((12, -12)):     # two clamp bolts towards the rider (silver heads 14: 1112,272/292)
        K.bolt(f'master_cylinder_bolt.{j}', lp(O, 1, -21, v, 0), -F, 6, 'flange', 'steel', 'stock_levers__right')
    # reservoir: amber body, black ribbed cap, bracket to the clamp, feed hose (5, 14, 32)
    c = RES_C
    K.lathe('reservoir', [(0, -21), (14, -21), (19, -18), (22.5, -13), (23, -6), (23, 8.5), (0, 8.5)], c, (0, 1, 0), 'oil', 'stock_levers__right', sides=64)
    K.lathe('reservoir_cap', [(0, 8.5), (24.5, 8.5), (25.2, 10), (25.2, 19), (24, 21.5), (0, 22.5)], c, (0, 1, 0), 'black', 'stock_levers__right', sides=96,
            rfun=lambda t, i: 1+.025*(np.cos(24*t) > .3)*(i in (2, 3)))
    K.lathe('reservoir_nipple', [(0, -27), (4.5, -27), (4.5, -19), (0, -19)], c, (0, 1, 0), 'black', 'stock_levers__right', sides=20)
    K.pipe('reservoir_bracket', [c+(-14, -20, 4), c+(-22, -32, 14), lp(O, 1, -12, 24, -6)], 3, 'dark_steel', 'stock_levers__right', smooth=6, sides=12,
           section=[(np.cos(t), .35*np.sin(t)) for t in np.linspace(0, 2*np.pi, 12, endpoint=False)])
    K.hose('reservoir_hose', [c+(0, -26, 0), c+(14, -36, 4), c+(30, -48, 18), c+(26, -66, 38), lp(O, 1, 30, 8, 10)], 4.4, 'hose', 'stock_levers__right', sides=14)
    K.mount('reservoir_cap_centre', 'reservoir', c+(0, 22.5, 0), axis=(0, 1, 0), forward=(1, 0, 0), part='reservoir_cap')
    for s, n in ((1, 'right'), (-1, 'left')):       # mirror bosses on the clamps
        b = MIRROR_BASE*(1, 1, s)
        K.lathe(f'mirror_boss.{n}', [(0, -14), (9, -14), (9, -2), (7, 0), (0, 0)], b, (0, 1, 0), 'casting', 'controls', sides=6, start=30)
        K.mount(f'mirror_thread_{n}', 'mirror', b, axis=(0, 1, 0), forward=(1, 0, 0), part=f'mirror_boss.{n}', size='M10x1.25',
                note='rechts Linksgewinde (Yamaha-ueblich, nicht gemessen)' if s > 0 else 'Rechtsgewinde')

def clutch_perch(K):
    O = at(184.0); s = -1
    def body(u, v, w):
        clamp = np.maximum(np.sqrt(u*u+v*v)-19, np.abs(w)-13)
        arm = capsule((6, -10, 6), (78, -18, 32), 10)(u, v, w)
        boss = cyl((92, -8, 44), (92, -38, 44), 9.5, edge=2)(u, v, w)
        adj = cyl((40, 4, 14), (70, 10, 22), 6.5, edge=1)(u, v, w)                   # cable adjuster barrel
        d = _smin2(_smin2(_smin2(clamp, arm, 6), boss, 5), adj, 3)
        return np.maximum(d, -(np.sqrt(u*u+v*v)-11.4))
    K.cast('clutch_perch', local(body, O, s), *lbounds(O, s, (-22, -42, -16), (104, 24, 56)), 'casting', 'stock_levers__left', h=.6, tris=14000)
    for j, v in enumerate((11, -11)):
        K.bolt(f'clutch_perch_bolt.{j}', lp(O, s, -19, v, 0), -fwd(s), 6, 'flange', 'steel', 'stock_levers__left')

def mirrors(K):
    """stem with rubber boot, joint, tear-drop housing, mirror glass (14: outline, 5: depth x 279..320)"""
    # head outline in the rear view (14), z/y at x = 299: u -> z = 273.9+1.52(u-1180), v -> y = 1227.6-1.517(v-165)
    uv = np.array([(1185, 155), (1200, 140), (1222, 128), (1250, 120), (1262, 121), (1283, 133), (1287, 145), (1280, 162), (1268, 175),
                   (1250, 178), (1200, 175), (1186, 172), (1180, 160)], float)
    zy = np.c_[273.9+1.52*(uv[:, 0]-1180), 1227.6-1.517*(uv[:, 1]-165)]
    out = round_poly(zy, [6, 10, 20, 20, 10, 10, 12, 14, 14, 20, 16, 6, 4], n=5)
    ctr = out.mean(0)
    for s, n in ((1, 'right'), (-1, 'left')):
        b = MIRROR_BASE*(1, 1, s); g = 'stock_mirror'
        K.lathe(f'mirror_boot.{n}', [(0, 0), (8.6, 0), (8.6, 30), (7.4, 44), (6.0, 52), (5.0, 60), (0, 60)], b, (0, 1, 0), 'hose', g, sides=32,
                rfun=lambda t, i: np.ones_like(t))
        bend = np.array([299, 1156.3, 172.0*s]); joint = np.array([299, 1222.0, 266.0*s])
        K.pipe(f'mirror_stem.{n}', [b+(0, 50, 0), bend-(0, 12, 0), bend+(0, 6, 4*s), bend+(0, 12, 14*s), joint], 4.6, 'satin', g, smooth=8, sides=20)
        j0, j1 = joint-(0, 3, 4*s), joint+(0, 9, 13*s)
        K.cast(f'mirror_joint.{n}', capsule(j0, j1, 7.5), np.minimum(j0, j1)-10, np.maximum(j0, j1)+10, 'satin', g, h=.4, tris=2000)
        rings = []      # recess floor, inner lip, rounded rim, outer shell to the front tip
        for x, k in ((281.0, .90), (278.7, .92), (278.3, .955), (278.8, .985), (280.5, 1.0), (290, 1.0), (302, .95), (311, .82), (317, .62), (320.5, .3)):
            q = ctr+(out-ctr)*k; rings.append(np.c_[np.full(len(q), x), q[:, 1], q[:, 0]*s])
        K.loft(f'mirror_housing.{n}', rings, 'satin', g, angle=60)
        inner = ctr+(out-ctr)*.905      # glass seated on the recess floor, 1.3 mm below the rim
        pts = np.c_[np.full(len(inner), 279.6), inner[:, 1], inner[:, 0]*s]
        K.loft(f'mirror_glass.{n}', [pts, pts+(1.4, 0, 0)], 'mirror', g, angle=30)

def tft(K):
    """5 inch TFT: housing, bezel, cover glass, screen rectangle (UV 0..1) for a later display texture"""
    d = unit(TFT_BOT-TFT_TOP); up = -d; nrm = np.cross((0, 0, 1), up)    # face looks up and back
    L = np.linalg.norm(TFT_BOT-TFT_TOP); W = 85.0
    o = TFT_TOP
    def f(x, y, z):
        X, Yy, Z = x-o[0], y-o[1], z-o[2]; a = Z; b = X*up[0]+Yy*up[1]; c = X*nrm[0]+Yy*nrm[1]
        body = box((0, -L/2, -13), (2*W, L, 26), edge=5)(a, b, c)
        back = box((0, -L/2-6, -30), (2*W-40, L-26, 20), edge=6)(a, b, c)           # rear shell
        chamf = (np.abs(a)+(b+L)*.9-(W+L*.9-9))/1.35                                   # bottom corners chamfered (tft photo)
        chamf2 = (np.abs(a)-b*.9-(W-14))/1.35                                           # top corners
        d0 = np.maximum(np.maximum(_smin2(body, back, 6), chamf), chamf2)
        rec = box((0, -L/2, 1), (2*W-10, L-10, 3), edge=1.2)(a, b, c)                  # glass recess
        return np.maximum(d0, -rec)
    lo = np.array([o[0]-L*.75-40, o[1]-L-40, -W-4]); hi = np.array([o[0]+40, o[1]+12, W+4])
    K.cast('tft_housing', f, lo, hi, 'satin', 'controls', h=.6, tris=24000)
    # cover glass, octagon like the bezel, flush with the rim
    gw, gl = W-6, L-6
    poly = round_poly([(-gw+12, 0), (gw-12, 0), (gw, -12), (gw, -gl+18), (gw-18, -gl), (-gw+18, -gl), (-gw, -gl+18), (-gw, -12)], 2.5, n=3)
    plane = (o+up*-3, (0, 0, 1), up)
    K.plate('tft_glass', [poly], -.5, -.1, 'lcd', 'controls', plane=plane, bevel=.2, seg=1)
    # screen: flat rectangle 108 x 64 mm on the glass, UV 0..1 (u along +z = rider's right... seen from the rider: left->right is -z->+z)
    cx, cy, w2, h2 = 0, -3-L/2+1, 54, 32
    q = [np.asarray(o)+np.array((0, 0, 1))*a+up*b+nrm*.06 for a, b in ((-w2, cy-h2), (w2, cy-h2), (w2, cy+h2), (-w2, cy+h2))]
    ob = K.add('tft_screen', q, [(0, 1, 2, 3)], 'lcd', 'controls', angle=180)
    if ob:
        uvl = ob.data.uv_layers.new(name='UVMap')
        for li, l in enumerate(ob.data.loops): uvl.data[li].uv = [(0, 0), (1, 0), (1, 1), (0, 1)][l.vertex_index]
    # meter stay: two struts from the rear shell to the front of the top clamp (suspension fork.top_clamp; hidden, estimated)
    for s in (1, -1):
        p0 = o+up*(-80)+nrm*(-30)+np.array([0, 0, 30*s])
        K.rod(f'tft_bracket.{"right" if s > 0 else "left"}', p0, TOP_CLAMP+np.array([0, 0, 30*s]), 6, 'black', 'controls')

def cables(K):
    """throttle cables (behind the right fork tube), clutch cable, brake hose (master cylinder -> top yoke), switch harnesses (estimated routes)"""
    O = at(231.0)
    K.hose('throttle_cable.0', [lp(O, 1, 20, -40, 20), lp(O, 1, 38, -50, 10), np.array([350, 985, 170]), np.array([368, 972, 124]), np.array([352, 960, 92]), np.array([340, 950, 72])], 3.4, 'hose', 'controls', sides=12)
    K.hose('throttle_cable.1', [lp(O, 1, 12, -42, 22), lp(O, 1, 28, -54, 12), np.array([342, 980, 166]), np.array([362, 968, 120]), np.array([346, 956, 88]), np.array([334, 946, 68])], 3.4, 'hose', 'controls', sides=12)
    K.hose('clutch_cable', [lp(at(184.0), -1, 70, 10, 22), lp(at(184.0), -1, 92, 6, 18), np.array([425, 1000, -170]), np.array([455, 960, -140]), np.array([470, 915, -120])], 3.6, 'hose', 'controls', sides=12)
    K.hose('brake_hose', [lp(at(171.0), 1, 98, -42, 50), lp(at(171.0), 1, 102, -60, 46), np.array([430, 990, 175]), np.array([452, 955, 150]), np.array([460, 925, 140])], 4.6, 'hose', 'controls', sides=14)
    K.hose('harness_right', [lp(O, 1, -6, -50, -20), np.array([300, 1015, 180]), np.array([345, 1000, 130]), np.array([385, 993, 82]), np.array([402, 988, 52]), np.array([410, 975, 25])], 4.2, 'hose', 'controls', sides=12)
    K.hose('harness_left', [lp(at(241.0), -1, -6, -52, -20), np.array([300, 1015, -180]), np.array([345, 1000, -130]), np.array([385, 993, -82]), np.array([402, 988, -52]), np.array([410, 975, -25])], 4.2, 'hose', 'controls', sides=12)
    for z in (115, -118):     # rubber straps holding the harness to the bar (photo schalter_rechts)
        p, r = bar_path(); i = np.argmin(np.abs(p[:, 2]-abs(z))); c = p[i]*(1, 1, np.sign(z)); t = unit(p[min(i+1, len(p)-1)]-p[i-1])*(1, 1, np.sign(z))
        K.lathe(f'cable_strap.{"right" if z > 0 else "left"}', [(14.2, -5), (16.2, -5), (16.2, 5), (14.2, 5)], c, t, 'hose', 'controls', sides=40, closed=True)

def ignition(K):
    """main switch in the tank cover (manual drawing, item 3); position estimated"""
    # estimated: behind the steering stem; flange flush on the tank cover top (model y ~1006 at x 250, cloud 992-995 at |z| 45-60)
    c = np.array([250.0, 1004.5, 0.0]); a = unit((-.35, .94, 0))
    K.lathe('ignition_lock', [(0, -12), (14, -12), (14, -2), (16.5, -1), (16.5, 1.5), (15, 3), (5, 3), (5, 1.5), (0, 1.5)], c, a, 'machined', 'controls', sides=48, fine=True)
    K.cast('ignition_key', box(c+a*14, (3, 22, 14), edge=1.2, R=np.array([(0, 0, 1), a, np.cross((0, 0, 1), a)])), c-30, c+40, 'black', 'controls', h=.4, tris=1500, fine=True)

def build(K):
    handlebar(K); bar_ends(K); grips(K); risers(K)
    switch_right(K); switch_left(K); levers(K); master_cylinder(K); clutch_perch(K)
    mirrors(K); tft(K); cables(K); ignition(K)
