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
    K.mount('handlebar_clamp_centre', 'handlebar', BAR_C, axis=(0, 0, 1), forward=(1, 0, 0), part='handlebar', size='26.6 mm (gemessen 26-27 mm)', tol=15)
    for s, n in ((1, 'right'), (-1, 'left')):
        e = at(END[2], s); K.mount(f'handlebar_end_{n}', 'handlebar', e, axis=axis(s), forward=fwd(s), part=f'bar_end.{n}', size='22.2 mm', tol=15)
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

def _rmax(a, b, r):
    """intersection of two fields with edge radius r"""
    return np.minimum(np.maximum(a, b)+r, 0)+np.sqrt(np.maximum(a+r, 0)**2+np.maximum(b+r, 0)**2)-r
def _outline2(uv, wv, r, ra=7):
    a, b = poly2d(round_poly(uv, ra, n=4)), poly2d(round_poly(wv, ra, n=4)); return lambda u, v, w: _rmax(a(u, v), b(w, v), r)
def _box2(c, s, e=1.):
    """rounded rectangle field: centre, size; None = unlimited"""
    def f(*q):
        d = None
        for x, m, h in zip(q, c, s):
            if h is None: continue
            t = np.abs(x-m)-h/2; d = t if d is None else _rmax(d, t, e)
        return d
    return f
def _button(K, name, body, O, s, reg, out, mat, lo, hi, base=None, rear=None, depth=3., h=.35, tris=2500, r=1., fine=False):
    """push button: part of the housing skin inside the region reg(u, v, w), raised by `out`"""
    f = lambda u, v, w: _rmax(np.maximum(body(u, v, w)-out, -(body(u, v, w)+depth)), reg(u, v, w), r)
    return K.cast(name, local(f, O, s), *lbounds(O, s, lo, hi), mat, 'controls', h=h, tris=tris, fine=fine)

def switch_right(K):
    """right switch box: MODE button behind, red start/stop rocker on top"""
    O = at(231.0)
    base = _outline2([(-19, 37.5), (-33, 25), (-41.5, 11), (-38, -15), (-27, -32), (-14, -46), (8, -48), (24, -37), (35, -12), (37, 12), (34, 30), (20, 38), (0, 41)],
                     [(-19, 41), (-25, 34), (-26, -10), (-23, -33), (-17, -47.5), (17, -47.5), (25, -34), (27.5, -10), (27.5, 36), (21, 41)], 7.)
    block = base; base = lambda u, v, w: _smin2(_rmax(block(u, v, w), (w+.2818*u-30.5)*.96, 5.), _rmax(np.hypot(u-1.5, v+1)-25, np.maximum(-31.5-w, w), 6.), 3)          # outer end parallel to x, round end inboard
    pent = poly2d(round_poly([(0, 20), (1, 27.5), (19, 28.5), (21.5, 21), (15.5, 10.5), (5.5, 10.5)], 2, n=3)); pt = lambda u, v, w: np.maximum(pent(w, v), u+8)
    r1, r2 = _box2((-12, 0, 2.9), (36, None, 17), 1.5), _box2((-4, 0, 7.8), (36, None, 21), 1.5); red1 = lambda u, v, w: np.maximum(r1(u, v, w), 5-v); red2 = lambda u, v, w: np.maximum(r2(u, v, w), 5-v)
    def body(u, v, w):
        b = base(u, v, w); g = np.maximum(np.minimum(np.abs(u-13)-.45, np.maximum(np.abs(v+20-.25*u)-.4, u+6)), -(b+1.)); d = np.maximum(b, -g)          # split line and lower panel line
        d = np.maximum(d, -np.maximum(np.maximum(np.abs(v-19.5+.35*np.maximum(w-6, 0))-.5, 15-u), -(b+1.1)))          # step across the front (frames 32, 35)
        d = np.maximum(d, -np.maximum(np.hypot(v-32, w+17.5)-4.6, 25.-u))
        return np.maximum(d, -np.maximum(np.minimum(pt(u, v, w)-1.1, np.minimum(red1(u, v, w), red2(u, v, w))-.8), -(b+2.)))
    K.cast('switch_right', local(body, O), *lbounds(O, 1, (-45, -52, -36), (41, 45, 33)), 'plastic', 'controls', h=.6, tris=30000)
    _button(K, 'switch_right_mode', base, O, 1, pt, 1.2, 'satin', (-46, 8, -3), (-15, 31, 24))
    # start/stop rocker: one part with a step (two separate parts shared a face and flickered)
    raised = lambda u, v, w, reg, out: _rmax(np.maximum(base(u, v, w)-out, -(base(u, v, w)+3.)), reg, 1.)
    rocker = lambda u, v, w: np.minimum(raised(u, v, w, np.minimum(red1(u, v, w), red2(u, v, w)), 3.6), raised(u, v, w, red2(u, v, w)+.9, 6.))
    K.cast('switch_right_start', local(rocker, O, 1), *lbounds(O, 1, (-34, 8, -8), (18, 50, 22)), 'red', 'controls', h=.35, tris=7000)
    K.text('switch_right_glyph', 'MODE', 2.5, (lp(O, 1, -60, 20.5, 11), A, Y), ['switch_right_mode'], 'print', 'controls', lift=.05)
    for v0, w0 in ((32, -17.5),): K.bolt('switch_right_screw.2', lp(O, 1, 25., v0, w0), F, 5, 'button', 'zinc', 'controls', fine=True)
    for j, (w, v_) in enumerate(((-15, -47.6), (12, -45.4))): K.bolt(f'switch_right_screw.{j}', lp(O, 1, 2, v_, w), -Y, 5, 'socket', 'dark_steel', 'controls', fine=True)
    jb = lambda u, v, w: _rmax(_rmax(np.abs(u)-17, np.abs(v)-10.5, 3), np.abs(w)-26, 3); Oj = at(187.0)+F*74-Y*41          # connector block of the brake light switch under the lever (z range from frame 32, x from frame 5)
    K.cast('junction_right', local(lambda u, v, w: union(jb, _box2((-2, -12, 6), (21, 8, 18), 2.5), _box2((8, 12, -10), (10, 10, 14), 2), k=2)(u, v, w), Oj), *lbounds(Oj, 1, (-25, -22, -30), (25, 24, 30)), 'black', 'controls', h=.7, tris=6000)

def _smin2(a, b, k): h = np.maximum(k-np.abs(a-b), 0)/k; return np.minimum(a, b)-h*h*k*.25

def switch_left(K):
    """left switch box (photo schalter_links_01, frames 14, 20, 23, 29, 32): round pad with centre button, HOME key, SET rocker and
    cruise button on top, turn signals, horn and hazard below, flasher lever in front"""
    O = at(231.0); s = -1; g = 'controls'
    base = _outline2([(24, 34), (10, 49), (-4, 52), (-19, 42), (-34, 28), (-41, 16), (-42, -20), (-39, -38), (-22, -47), (15, -47), (36, -44), (38, 3), (28, 13)],
                     [(21, 50), (-23, 52), (-25.5, 30), (-27.5, 19), (-27.5, -15), (-21, -46.5), (26, -46.5), (29.5, -32), (29.5, 20), (25, 33)], 6., 5)
    block = base; base = lambda u, v, w: _rmax(block(u, v, w), (w+.2818*u-27.5)*.96, 5.)          # outer end parallel to x
    rear = lambda f: (lambda u, v, w: np.maximum(f(u, v, w), u+10)); R = lambda c, q, e=1.5: rear(_box2((0, *c), (None, *q), e)); P = lambda q, r=2: (lambda u, v, w, p=poly2d(round_poly(q, r, n=3)): np.maximum(p(w, v), u+10))
    turn = [P([(27.5, -9.5), (6.6, -9.5), (6.6, -23), (25.5, -23)]), P([(5.8, -9.5), (-15.5, -9.5), (-12.5, -23), (5.8, -23)])]; horn, haz = P([(24, -27.6), (4, -27.6), (4, -39.6), (20, -39.6)]), P([(3, -27), (-17.5, -26.5), (-15, -39.6), (3, -39.6)])
    home = P([(2.5, 16), (-9, 19.5), (-15, 12.5), (-8.5, 5.5), (1.5, 8)], 1.5); tops = [_box2((-17, None, 13.5), (17, None, 13), 2.5), _box2((-16, None, -11), (16, None, 14), 5)]; tops = [(lambda u, v, w, f=f: np.maximum(f(u, v, w), 36-v)) for f in tops]
    q = lp(O, s, -33.8, 28.2, 11.2); n = unit(-.70*fwd(s)+.72*Y); pad = cyl(q-n*30, q+n*30, 17.2)
    regs = turn+[horn, haz, home]+tops
    def body(u, v, w):
        b = base(u, v, w); g_ = np.maximum(np.minimum(np.abs(u-12)-.45, np.maximum(np.abs(v-7.2)-.5, 14-u)), -(b+1.1)); d = np.maximum(b, -g_)          # split line, groove across the front
        for f in regs: d = np.maximum(d, -np.maximum(f(u, v, w)-.8, -(b+2.)))
        for (v0, w0, u0) in ((-11, -10, 34), (23, -23, 24)): d = np.maximum(d, -np.maximum(np.hypot(v-v0, w-w0)-4.6, u0-u))          # screw seats in front
        return d
    f = local(body, O, s); K.cast('switch_left', cut(f, inter(pad, lambda x, y, z: -(local(base, O, s)(x, y, z)+1.6)), k=.3), *lbounds(O, s, (-46, -51, -42), (42, 56, 38)), 'plastic', g, h=.6, tris=32000)
    for j, (v0, w0, u0) in enumerate(((-11, -10, 34), (23, -23, 24))): K.bolt(f'switch_left_screw.{j}', lp(O, s, u0, v0, w0), fwd(s), 5, 'button', 'zinc', g, fine=True)
    for i, f in enumerate(turn): _button(K, f'switch_left_turn.{i}', base, O, s, f, 2.2, 'satin', (-49, -26, (4, -18)[i]), (-15, -6, (30, 8)[i]))
    _button(K, 'switch_left_horn', base, O, s, horn, 2.4, 'satin', (-49, -43, 1), (-10, -24, 27)); _button(K, 'switch_left_hazard', base, O, s, haz, 3., 'red', (-49, -43, -20), (-10, -23, 6)); _button(K, 'switch_left_home', base, O, s, home, 1.5, 'satin', (-49, 2, -18), (-10, 23, 5))
    _button(K, 'switch_left_set', base, O, s, tops[0], 2.6, 'satin', (-30, 34, 4), (-5, 58, 23)); _button(K, 'switch_left_cruise', base, O, s, tops[1], 2.4, 'satin', (-28, 34, -21), (-5, 58, -1))
    K.lathe('switch_left_pad', [(0, -7), (16.4, -7), (16.4, -.6), (15.4, .5), (8.6, .1), (8.2, -.8), (0, -.8)], q, n, 'satin', g, sides=64)
    K.lathe('switch_left_joystick', [(0, -4), (7.4, -4), (7.6, 1.6), (6.9, 2.5), (4, 1.9), (0, 1.7)], q, n, 'black', g, sides=6, start=0, fine=True)
    uu = -axis(s); vv = unit(np.cross(n, uu)); rot = lambda a: [(12.1*np.cos(a)+x*np.cos(a)-y*np.sin(a), 12.1*np.sin(a)+x*np.sin(a)+y*np.cos(a)) for x, y in ((-.9, 1.7), (-.1, 1.7), (1, 0), (-.1, -1.7), (-.9, -1.7), (.2, 0))]
    K.plate('switch_left_arrows', [rot(k*np.pi/2) for k in range(4)], .2, .42, 'print', g, plane=(q, uu, vv), bevel=0)
    ar = [(4.6, 0), (1.2, 3), (1.2, 1.2), (-3.6, 1.2), (-3.6, -1.2), (1.2, -1.2), (1.2, -3)]; lab = [[(16.8+a, -16.2+b) for a, b in ar], [(-4.6-a, -16.2+b) for a, b in ar]]
    for i, p in enumerate(lab): _button(K, f'switch_left_glyph.{i}', base, O, s, P(p, .1), 2.32, 'print', (-50, -21, (11, -11)[i]), (-20, -11, (23, 1)[i]), h=.25, tris=300, depth=-1.6, r=.05, fine=True)
    tr = poly2d([(-10.4, -36), (-3.2, -36), (-6.8, -30)]); _button(K, 'switch_left_glyph.2', base, O, s, lambda u, v, w: np.maximum(np.abs(tr(w, v))-.4, u+10), 3.12, 'print', (-50, -38, -12), (-20, -28, -1), h=.22, tris=700, depth=-2.4, r=.05, fine=True)
    q0, q1 = np.array([-8., 22.5]), np.array([27., 33.5]); t_ = unit(q1-q0); L_ = float(np.linalg.norm(q1-q0))          # diagonal lever in front (frame 32: 1161/262 .. 1187/251)
    fl = lambda u, v, w: _rmax(_rmax(np.abs((w-q0[0])*t_[0]+(v-q0[1])*t_[1]-L_/2)-L_/2, np.abs(-(w-q0[0])*t_[1]+(v-q0[1])*t_[0])-4.6, 1.8), np.abs(u-30.5+.10*w)-2.6, 1.4)
    K.cast('switch_left_flash', local(fl, O, s), *lbounds(O, s, (20, 12, -14), (40, 44, 34)), 'black', g, h=.45, tris=3000)
    # connector boxes under the bar (frames 14, 29, 32 and cloud)
    for n_, c, z in (('junction_left', (345., 1020.5, -182.), (38, 25, 44)), ('junction_left_2', (333., 1015.5, -233.), (34, 16, 46))):
        c = np.array(c); f = union(box(c, z, edge=3), box(c+(6, -z[1]*.3, 4), (z[0]-6, z[1]*.55, z[2]+5), edge=2), k=1.5); f = cut(f, box(c+(z[0]/2, 3, 0), (3, 1.2, z[2]*.7)), k=.4); K.cast(n_, f, c-(26, 20, 34), c+(26, 20, 34), 'black', g, h=.7, tris=5000)

# levers: x, y, |z|, half width fore and aft, half height. Fore and aft from the stereo cloud (front and rear faces per 10 mm), heights from frames 5, 29, 32, 35
LEVER_R = [(387, 1025, 196, 14, 8), (389, 1025, 211, 13, 9), (380, 1026.5, 228, 10.5, 9), (370.5, 1028.7, 245, 9.6, 8.4), (364, 1031, 262, 9.2, 7.6), (362.5, 1033, 280, 9.6, 7), (357, 1034, 298, 10, 6.7), (351.5, 1034.5, 312, 10.2, 6.5), (347.5, 1034.4, 324, 9, 6.2),
           (344, 1034.1, 338, 7.4, 5.8), (341.5, 1032.3, 352, 6, 5.2), (340.2, 1030, 366, 5, 4.6), (339.2, 1028.2, 380, 4.3, 4.1), (338.8, 1027.5, 390, 3.9, 3.7)]
LEVER_L = [(341, 1036, 206, 13, 8), (349, 1035.2, 220, 12, 9), (353.5, 1035, 236, 10, 8.5), (351.5, 1035.5, 252, 9.2, 7.4), (350.5, 1036.5, 268, 9, 6.8), (352.5, 1036.5, 284, 9.4, 6.6), (351, 1036, 299, 9.4, 6.5), (346.5, 1035.6, 314, 8.2, 6.2), (345, 1035, 328, 7.6, 5.9),
           (346.5, 1033.8, 341, 6.8, 5.4), (351, 1031.6, 353, 5.8, 4.8), (358, 1029, 365, 4.8, 4.3), (366.5, 1027.3, 376, 4.2, 3.9), (371, 1026.7, 381, 3.9, 3.7)]
PIVOT_R, PIVOT_L = np.array([385.0, 1025.0, 196.5]), np.array([340.0, 1036.0, 205.5])
def levers(K):
    """polished levers with ball ends (chrome), pivot bolt; span adjuster of the brake lever in front (tri 5/35, 2 px)"""
    for s, n, ball, T, P in ((1, 'right', LEVER_BALL_R, LEVER_R, PIVOT_R), (-1, 'left', LEVER_BALL_L, LEVER_L, PIVOT_L)):
        g = 'stock_levers__right' if s > 0 else 'stock_levers__left'; q = spline(np.array(T, float), 7); C = q[:, :3]*(1, 1, s); w, h = q[:, 3], q[:, 4]; t = np.gradient(C, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]
        e = np.sin(np.linspace(np.pi/2*.97, 0, 9))[:-1]; C = np.concatenate([C[0]-t[0]*np.outer(e, [w[0]])*[1, 1, 1], C]); w = np.r_[w[0]*np.sqrt(1-e*e), w]; h = np.r_[h[0]*(1-e*e)**.3, h]; t = np.concatenate([np.repeat(t[:1], len(e), 0), t])          # rounded root
        n_ = np.cross(np.tile(Y, (len(t), 1)), t); n_ /= np.linalg.norm(n_, axis=1)[:, None]; b_ = np.cross(t, n_); a = np.arange(48)*np.pi/24; ca, sa = (np.sign(f(a))*np.abs(f(a))**.78 for f in (np.cos, np.sin))
        K.loft(f'lever.{n}', [c0+np.outer(ca*w0, u0)+np.outer(sa*h0, v0) for c0, u0, v0, w0, h0 in zip(C, n_, b_, w, h)], 'titan', g, angle=70)
        K.cast(f'lever_ball.{n}', sphere(ball, 7.2), ball-9, ball+9, 'titan', g, h=.3, tris=1500)
        piv = P*(1, 1, s); t, u = (22.1, 16.2) if s > 0 else (15.1, 15.2)
        K.lathe(f'lever_pivot.{n}', [(0, -u), (4.2, -u), (4.2, t-.2), (7., t-.2), (7.2, t+.2), (6.6, t+1.8), (4.6, t+2.7), (2.9, t+2.9), (2.7, t+1.2), (0, t+1.2)], piv, Y, 'dark_steel', g, sides=32)
        K.mount(f'lever_pivot_{n}', 'levers', piv, axis=(0, 1, 0), forward=fwd(s), part=f'lever_pivot.{n}', note='Drehpunkt aus Hebelwurzel in der Punktwolke und Bild 2, 5, 35 (rechts) bzw. 26, 29, 32 (links), +-4 mm')
    K.lathe('lever_adjuster.right', [(0, -10), (3.2, -10), (3.4, 2), (4.4, 3), (6.9, 9.6), (6.9, 11), (5.8, 11.6), (0, 11.6)], (403.5, 1023, 212.5), F, 'black', 'stock_levers__right', sides=30, rfun=lambda t, i: 1+.05*(np.cos(10*t) > 0)*(i in (4, 5)))

MB = {1: np.array([303.2, 1091.2, 171.4]), -1: np.array([297.5, 1089.6, 171.6])}          # foot of the mirror boots (tri 14/35 and 14/20/26/29, 1.4 px)
BOLT_V = (16.2, -14.6)
def _clamp(O, s, w0=8.8):
    """bar clamp with mirror neck in the local frame at(184): u forward, v up, w outward; pill-shaped cap behind with both screws (photo schalter_links_01)"""
    prof = poly2d(round_poly([(-17.5, -22), (15, -20), (18, 0), (16, 23), (-14, 26), (-17.5, 23)], 6, n=4)); un, wn = [float((MB[s]-O)@e) for e in (F, A)]
    def f(u, v, w):
        d = _rmax(prof(u, v), np.abs(w)-w0, 1.8); pill = np.hypot(w, np.maximum(np.abs(v-.8)-13.6, 0))-9.; d = np.maximum(d, np.minimum(pill, 1.2-u))
        nk = _rmax(np.hypot(u-un, w-wn)-9.3, np.maximum(v-23, 6-v), 1.); d = _smin2(d, nk, 7)
        for vb in BOLT_V: d = np.maximum(d, -np.maximum(np.hypot(v-vb, w)-6., u+15.6))
        return np.maximum(d, -np.maximum(np.maximum(np.abs(u-1)-.45, np.abs(w)-12), -(d+1.4)))          # parting line
    return local(f, O, s)
def _plan(pts, y0, y1, r, s=1, e=2.):
    """prism in the plan view: polygon (x, |z|), y0..y1"""
    p = poly2d(round_poly([(x, z*s) for x, z in pts][::s], r, n=4)); return lambda x, y, z: _rmax(p(x, z), np.maximum(y-y1, y0-y), e)
def master_cylinder(K):
    """right: radial brake pump on the bar, separate reservoir with strap, bracket and hose (frames 2, 5, 14, 32, 35 and cloud)"""
    O = at(188.7); g = 'stock_levers__right'; Pv = PIVOT_R          # clamp centre from the screw heads (tri 14/5 and 14/20: |z| 184.8 / 184.1 at the back)
    side = poly2d(round_poly([(306, 1078), (326, 1077), (341, 1071.5), (364.5, 1061.5), (362.5, 1053.8), (376, 1053.4), (378, 1046.5), (400, 1046.5), (400, 1038.4), (372, 1037.6), (366, 1015), (344, 1019), (322, 1027), (306, 1038)], [3, 4, 4, 2.5, 2, 2, 2, 3, 3, 5, 6, 8, 8, 6], n=4))
    top = lambda x, y, z: _rmax(side(x, y), np.maximum(176.5-z, z-(204-.10*(x-341))), 3.)                         # clamp half with the inlet, above the bore
    ear = _plan([(352, 178), (352, 211), (376, 212), (396, 206), (401.5, 196), (396, 183), (378, 178)], 1038.4, 1047, [4, 4, 14, 9, 9, 10, 14]); low = _plan([(352, 182), (352, 211), (376, 212), (394, 206), (399.5, 196), (394, 185), (378, 181)], 1008.8, 1014.6, [4, 4, 14, 9, 9, 10, 14])
    bore = cyl((316, 1040, 192), (367, 1030.5, 205.5), 15.5, edge=3); web = _plan([(346, 183), (346, 211), (368, 211), (368, 183)], 1009, 1047, 4)
    f = union(_clamp(O, 1), top, bore, web, k=6); f = union(f, ear, low, k=2.5)
    arch = cyl((387, 1033.5, 178), (387, 1033.5, 215), 9)          # arched underside of the upper ear (frames 2, 35)
    f = cut(f, arch, lambda x, y, z: vmax(np.hypot(x-385, z-196.5)-18.2, np.abs(y-1025)-10.6), lambda x, y, z: vmax(np.abs(np.hypot(x-385, z-196.5)-.0)-18.2, y-1035.6, 1014.5-y), k=1.2)
    f = cut(f, cyl(Pv-(0, 40, 0), Pv+(0, 40, 0), 4.5), local(lambda u, v, w: np.maximum(np.hypot(u, v)-11.35, np.abs(w)-30), O), cyl((334, 1080, 193), (347, 1047, 193.4), 1.2), k=.8)
    f = union(f, cyl((340, 1044, 184), (339, 1044, 166.5), 9.2, edge=1.5), k=4)          # outlet, banjo inboard (tri 32/35)
    K.cast('master_cylinder', f, (262, 1002, 156), (408, 1096, 224), 'casting', g, h=.6, tris=26000)
    for j, v in enumerate(BOLT_V): K.bolt(f'master_cylinder_bolt.{j}', lp(O, 1, -15.6, v, 0), -F, 6, 'socket', 'zinc', g)
    K.bolt('master_cylinder_bolt.2', (338.4, 1073.2, 188), (.42, .9, 0), 6, 'socket', 'black', g)
    c = np.array([339.5, 0, 133.3]); ax_ = (0, 1, 0)
    K.lathe('reservoir', [(0, 1093.8), (22.2, 1093.8), (24.4, 1095.8), (24.4, 1122), (0, 1122)], c, ax_, 'oil', g, sides=64)
    K.lathe('reservoir_top', [(0, 1122), (24.4, 1122), (24.8, 1122.4), (24.8, 1131), (0, 1131)], c, ax_, 'smoke', g, sides=64)
    K.lathe('reservoir_cap', [(0, 1130), (28.8, 1130), (29.6, 1131), (29.6, 1145.6), (28.6, 1147.3), (22.4, 1147.3), (21.4, 1146.5), (0, 1146.5)], c, ax_, 'plastic', g, sides=144, rfun=lambda t, i: 1+.018*(np.cos(36*t) > .2)*(i in (2, 3)))
    K.rod('reservoir_nipple', (361, 1099.6, 137.2), (369.5, 1098.8, 138.6), 4.2, 'black', g, sides=20)
    H = [(365, 1099.4, 138), (376, 1097.2, 140.5), (387, 1092.6, 146.5), (396.5, 1086.4, 156), (397, 1079.5, 166), (390, 1073.5, 174.5), (378, 1068.8, 180.5), (366, 1064.4, 184.5), (358, 1061, 186.5)]; K.hose('reservoir_hose', H, 4.8, 'hose', g, sides=18)
    K.rod('reservoir_hose_nipple', (350, 1057.6, 188.4), (362, 1062.7, 185.5), 4.4, 'casting', g, sides=20)
    for i, (p, t) in enumerate(((np.array(H[1], float), unit((13, -2.8, 3.6))), (np.array(H[7], float), unit((-14, -5, 3))))):
        K.lathe(f'reservoir_hose_clip.{i}', [(4.9, -3), (5.7, -3), (5.7, 3), (4.9, 3)], p, t, 'zinc', g, sides=28, closed=True); n = unit(np.cross(np.cross(t, Y), t))
        for j in (-1, 1): K.rod(f'reservoir_hose_ear.{i}{j}', p+n*5.2+t*2.2*j, p+n*11+t*3.4*j, .9, 'zinc', g, sides=10)
    n = unit((1, 0, .12)); v = np.cross(n, Y); o = np.array([339.5, 1121, 133.3])+n*26.1; strap = round_poly([(-6.5, -17), (6.5, -17), (6.5, 13), (3, 17), (-3, 17), (-6.5, 13)], 3, n=3)
    K.plate('reservoir_strap', [[(a, b) for a, b in strap]], 0, 2.2, 'zinc', g, plane=(o, v, Y), bevel=.5); K.bolt('reservoir_strap_bolt', o+n*2.2+Y*3, n, 6, 'flange', 'zinc', g)
    # steel plate under the mirror nut carries the rubber block of the reservoir (frames 2, 5, 35)
    plate = _plan([(289, 163), (289, 180), (299, 184), (312, 181), (352, 150), (353, 124), (328, 122), (300, 158)], 1089.2, 1091.2, [6, 8, 8, 8, 6, 5, 5, 8], e=.6)
    K.cast('reservoir_bracket', cut(plate, cyl((303.2, 1080, 171.4), (303.2, 1100, 171.4), 5.4), k=.2), (284, 1086, 118), (358, 1094, 188), 'zinc', g, h=.45, tris=2500, fine=True)
    K.cast('reservoir_rubber', union(box((341, 1080, 134), (24, 18, 22), edge=2.5), cyl((341, 1080, 140), (341, 1080, 149), 6.5, edge=1.5), cyl((341, 1088, 134), (341, 1094, 134), 8), k=2), (324, 1066, 120), (358, 1096, 152), 'black', g, h=.6, tris=4000); K.bolt('reservoir_bracket_bolt', (341, 1080, 149), (0, 0, 1), 6, 'flange', 'dark_steel', g)
    K.lathe('brake_banjo', [(4, -5), (8.6, -5), (9, -4.4), (9, 4.4), (8.6, 5), (4, 5)], (339, 1044, 161), (0, 0, 1), 'machined', g, sides=32, closed=True); K.bolt('brake_banjo_bolt', (339, 1044, 156), (0, 0, -1), 10, 'flange', 'zinc', g)
    K.mount('reservoir_cap_centre', 'reservoir', (339.5, 1147.3, 133.3), axis=(0, 1, 0), forward=(1, 0, 0), part='reservoir_cap')
    for s, n_ in ((1, 'right'), (-1, 'left')):       # collar of the mirror stem with two flats, on the neck of the clamp
        b = MB[s]*(1, 1, s); t = 2. if s > 0 else 0.
        K.lathe(f'mirror_boss.{n_}', [(0, -14), (9.6, -14), (9.6, -t-.8), (8.8, -t), (0, -t)], b, (0, 1, 0), 'titan', 'controls', sides=60, rfun=lambda t_, i: np.minimum(1, .92/np.maximum(np.abs(np.cos(t_)), 1e-3)))
        K.mount(f'mirror_thread_{n_}', 'mirror', b, axis=(0, 1, 0), forward=(1, 0, 0), part=f'mirror_boss.{n_}', size='M10x1.25', note='rechts Linksgewinde (Yamaha-ueblich, nicht gemessen)' if s > 0 else 'Rechtsgewinde')

def clutch_perch(K):
    """left: clamp, long arm with a slot to the cable adjuster in front, two ears around the lever (frames 23, 26, 29, 32 and cloud)"""
    O = at(188.7); s = -1; g = 'stock_levers__left'; P = PIVOT_L*(1, 1, s); E = np.array([358., 1047.2, -178.]); d = unit((.62, -.1, .78)); c = np.array([368., 1046., -171.])
    up = lambda p, q, r0, r1: capsule(np.array(p, float), np.array(q, float), r0, r1)
    f = union(_clamp(O, s), up((308, 1062, -190), (330, 1057.6, -186), 6.6, 4.4), k=6); f = union(f, up((330, 1057.6, -185), E, 4.4, 5), up((312, 1050, -193), (338, 1046.5, -192), 7, 5), up((338, 1046.5, -192), E, 5, 5.4), k=2.5)          # two ribs, open between them (frame 29)
    ear = lambda y0, y1: _plan([(306, 184), (306, 201), (330, 217), (345, 217), (352, 206), (346, 194), (326, 190)], y0, y1, [3, 4, 8, 9, 8, 8, 8], s)
    f = union(f, ear(1045.4, 1051), ear(1021, 1026.6), k=2); f = union(f, _plan([(306, 184), (306, 201), (318, 208), (322, 190)], 1021, 1051, 3, s), k=2.5)
    f = union(f, cyl(c-d*15, c-d*.1, 8.2, edge=1.2), k=2)
    f = cut(f, cyl(P-(0, 40, 0), P+(0, 40, 0), 4.5), local(lambda u, v, w: np.maximum(np.hypot(u, v)-11.35, np.abs(w)-30), O, s), k=.8)
    K.cast('clutch_perch', f, (262, 1012, -228), (384, 1096, -152), 'titan', g, h=.6, tris=24000)
    for j, v in enumerate(BOLT_V): K.bolt(f'clutch_perch_bolt.{j}', lp(O, s, -15.6, v, 0), -fwd(s), 6, 'socket', 'zinc', g)
    K.lathe('clutch_adjuster', [(3, 0), (9.6, 0), (10.2, .6), (10.2, 3.6), (9.6, 4.2), (6.4, 4.4), (6.4, 9), (5.6, 10), (5.6, 20), (3, 20)], c, d, 'titan', g, sides=36, closed=True, rfun=lambda t, i: 1+.035*(np.cos(18*t) > 0)*(i in (1, 2, 3, 4)))
    K.rod('clutch_inner_cable', (351, 1043, -207), c-d*14, 4.2, 'hose', g, sides=20)
    b = np.array([362., 1035.6, -181.]); K.cast('clutch_switch', union(box(b, (15, 9, 18), edge=1.5), cyl(b+(0, 3, -6), b+(0, 9, -6), 5), k=1), b-(12, 10, 14), b+(12, 14, 14), 'black', g, h=.5, tris=2000); K.bolt('clutch_switch_screw', b+(7.5, 0, 4), (1, 0, 0), 5, 'button', 'zinc', g, fine=True)

MIRROR_R = [(273.3, 1240.9), (277, 1246.3), (293, 1258.6), (309.7, 1270.3), (330, 1282), (349.6, 1291.1), (368.7, 1295.8), (382.6, 1297), (399.9, 1294.6), (413, 1290), (424.2, 1284.2), (432.6, 1276), (435.7, 1267), (431.2, 1251.3), (420.9, 1230.5),
            (412.2, 1216.6), (403.5, 1209.9), (386.2, 1207.2), (351.5, 1207.6), (316.8, 1210.2), (294.2, 1213.1), (286.5, 1218.3), (280, 1228.7)]
MIRROR_L = [(272.9, 1238.4), (278.1, 1243), (291, 1252.2), (304.1, 1261.6), (331.8, 1277.2), (349, 1285), (366.5, 1291.1), (383.9, 1293.5), (404.7, 1290.1), (416, 1286.4), (425.5, 1281.3), (433.6, 1272.6), (434.9, 1263.4), (429.1, 1246.1), (420.4, 1228.7),
            (411.8, 1214.9), (403.1, 1207.3), (390, 1204.8), (370.1, 1204.1), (331.9, 1205.3), (292, 1209.7), (283.3, 1217.5), (277.1, 1231)]
def mirrors(K):
    """stem with rubber boot, cone at the ball joint, housing and glass (outlines and stems read in frame 14, boots 14/20/26/29/35)"""
    for s, n, Q, b, corner, e0, e1 in ((1, 'right', MIRROR_R, MB[1], 1149.4, (297, 1211, 258.9), (296, 1224, 279.5)), (-1, 'left', MIRROR_L, MB[-1], 1147.5, (295.5, 1208.8, 259.4), (295, 1222, 279))):
        g = 'stock_mirror'; m = np.array([1, 1, s]); b, e0, e1 = np.array(b)*m, np.array(e0, float)*m, np.array(e1, float)*m; o = np.array([b[0], corner, b[2]])
        K.lathe(f'mirror_boot.{n}', [(0, .05), (10.4, .05), (11, .8), (11, 33), (10.2, 34.2), (5.2, 34.2), (0, 34.2)], b, (0, 1, 0), 'hose', g, sides=48, rfun=lambda t, i: 1+.02*np.cos(6*t)*(i in (1, 2, 3, 4)))
        p = np.concatenate([np.linspace(b+(0, 30, 0), o-(0, 16, 0), 4)[:-1], fillet(b+(0, 30, 0), o, e0, 24), np.linspace(o, e0, 6)[2:]]); K.pipe(f'mirror_stem.{n}', p, 4.7, 'satin', g, smooth=2, sides=24)
        t = unit(e1-e0); K.lathe(f'mirror_joint.{n}', [(0, -1.5), (5, -1.5), (5.6, 0), (7, 8), (9.6, 19), (10.4, 27.5), (0, 30.5)], e0, t, 'satin', g, sides=40)
        out = spline(np.array(Q+Q[:1], float), 4)[:-1]; ctr = np.array([353., 1250.])
        rings = []      # recess floor, inner lip, rounded rim, outer shell to the front tip
        for x, k in ((278.5, .925), (276.2, .94), (275.7, .965), (276.2, .988), (278, 1.0), (284, 1.0), (291, .96), (297.5, .85), (302.5, .67), (305.3, .42), (306.4, .15)): q = ctr+(out-ctr)*k; rings.append(np.c_[np.full(len(q), x), q[:, 1], q[:, 0]*s])
        K.loft(f'mirror_housing.{n}', rings, 'satin', g, angle=60); inner = ctr+(out-ctr)*.93      # glass seated on the recess floor, 1.3 mm below the rim
        pts = np.c_[np.full(len(inner), 277.1), inner[:, 1], inner[:, 0]*s]; K.loft(f'mirror_glass.{n}', [pts, pts+(1.4, 0, 0)], 'mirror', g, angle=30)

def tft(K):
    """5 inch TFT: housing, bezel, cover glass, screen rectangle (UV 0..1) for a later display texture"""
    d = unit(TFT_BOT-TFT_TOP); up = -d; nrm = np.cross((0, 0, 1), up)    # face looks up and back
    L = np.linalg.norm(TFT_BOT-TFT_TOP); W = 85.0
    o = TFT_TOP
    # housing from frames 5, 2, 35, 32: face frame, two stepped rear shells, holder block with two screwed legs (screws tri 530.1/994.6/+-46.9, 1.4 px)
    from sdf import prism as PR, cyl as CY, union as UN, cut as CU, capsule as CA, box as BX
    pl = (o, (0, 0, 1), up); sym = lambda P: P+[(-q, r) for q, r in P[::-1]]
    face = PR(round_poly(sym([(88, -L), (96, -L+13), (85, -1.6), (79, 4.4)]), 3, n=3), -9, 0, edge=1.3, plane=pl); mid = PR(round_poly(sym([(82, -L+4), (91, -L+15), (81, -4.6), (75, .4)]), 3, n=3), -18, -8, edge=1.5, plane=pl)
    rear = PR(round_poly(sym([(69, -L+11), (80, -L+22), (72, -12.6), (67, -8.6)]), 4, n=3), -27, -17, edge=3, plane=pl); ZP = ((0, 0, 0), (0, 0, 1), (0, 1, 0))
    hold = PR(round_poly(sym([(33, 996), (36, 982.5), (57, 982.5), (60, 997), (66, 1014)])[::-1], 2.5, n=3), -531, -474, edge=2.5, plane=ZP); web = PR(round_poly([(-40, 1012), (40, 1012), (36, 1000), (-36, 1000)], 2, n=3), -524, -474, edge=2, plane=ZP)
    legs = UN(*[CY((523.5, 994.6, s*46.9), (545, 994.6, s*46.9), 8.2) for s in (1, -1)]); rec = PR(round_poly(sym([(83, -L+5), (90, -L+15), (80, -2.6), (75, -.6)]), 2, n=3), -.6, 3, edge=0, plane=pl)
    f = CU(UN(UN(face, mid, rear, k=1.2), hold, web, k=2.5), legs, rec, k=.6)
    K.cast('tft_housing', f, (410, 955, -101), (540, 1072, 101), 'satin', 'controls', h=.6, tris=34000)
    for s, n_ in ((1, 'right'), (-1, 'left')): K.bolt(f'tft_screw.{n_}', (523.5, 994.6, 46.9*s), (1, 0, 0), 6, 'button', 'dark_steel', 'controls')
    # cover glass, octagon like the bezel, flush with the rim
    poly = round_poly([(-82.6, -L+5.4), (82.6, -L+5.4), (89.4, -L+15), (79.6, -2.8), (74.8, -1.0), (-74.8, -1.0), (-79.6, -2.8), (-89.4, -L+15)], 2, n=3)
    plane = (o, (0, 0, 1), up)
    K.plate('tft_glass', [poly], -.5, -.1, 'lcd', 'controls', plane=plane, bevel=.2, seg=1)
    # screen: flat rectangle 108 x 64 mm on the glass, UV 0..1 (u along +z = rider's right... seen from the rider: left->right is -z->+z)
    cx, cy, w2, h2 = 0, -3-L/2+1, 54, 32
    q = [np.asarray(o)+np.array((0, 0, 1))*a+up*b+nrm*.06 for a, b in ((-w2, cy-h2), (w2, cy-h2), (w2, cy+h2), (-w2, cy+h2))]
    ob = K.add('tft_screen', q, [(0, 1, 2, 3)], 'lcd', 'controls', angle=180)
    if ob:
        uvl = ob.data.uv_layers.new(name='UVMap')
        for li, l in enumerate(ob.data.loops): uvl.data[li].uv = [(0, 0), (1, 0), (1, 1), (0, 1)][l.vertex_index]
    # cross tube in front of the top clamp, one rubber ring and screw at each end (tri 466.5/961.5/+-107..112), stems up to the holder behind the headlight cover
    for s, n_ in ((1, 'right'), (-1, 'left')):
        st = union(cyl((466.5, 961.5, s*42), (466.5, 961.5, s*104), 7.8, edge=1), capsule(np.array([468., 961, 46*s]), np.array([486., 988, 46*s]), 6.5, 6.5), box((473.5, 954, 54*s), (29, 70, 22), edge=2), k=5)          # holder block between cross tube and headlight: closed in frames 5 and 23
        K.cast(f'tft_bracket.{n_}', st, (454, 914, min(s*34, s*108)), (500, 997, max(s*34, s*108)), 'black', 'controls', h=.8, tris=3000)
        K.lathe(f'tft_bracket_ring.{n_}', [(0, 0), (10.6, 0), (11.4, 1), (11.4, 4), (10.6, 5), (0, 5)], (466.5, 961.5, 104*s), (0, 0, s), 'hose', 'controls', sides=48); K.bolt(f'tft_bracket_bolt.{n_}', (466.5, 961.5, s*109), (0, 0, s), 8, 'flange', 'dark_steel', 'controls')

def cables(K):
    """clutch cable and switch lead, brake hose (master cylinder -> top yoke), switch harnesses (estimated routes)"""
    O = at(231.0)
    # ride by wire: the twist grip has no cables. Clutch cable and switch lead traced in frames 26 and 29 (0.3 px), brake hose from the banjo in 32 and 35
    K.hose('clutch_cable', [(379.5, 1044.2, -156.5), (383.5, 1043.2, -148), (384.5, 1037.5, -134), (382.5, 1023.5, -121), (388.5, 1006.5, -105.5), (409, 991, -98), (430, 979, -95), (447, 962, -92), (457, 940, -88), (462, 915, -84)], 3.6, 'hose', 'controls', sides=16)
    K.hose('clutch_lead', [(362, 1032.6, -190), (369, 1032, -172), (376, 1030.5, -152), (377.5, 1025, -135), (376.5, 1012, -118), (384.5, 997.5, -106), (405, 983.5, -100), (425, 971.5, -97.5), (441, 955, -95), (450, 935, -91)], 2.2, 'hose', 'controls', sides=12)
    K.hose('brake_hose', [(339, 1036.5, 161), (340.5, 1027, 162), (346, 1012, 159.5), (354, 1005, 153.5), (362.5, 1000, 144.6), (369, 995.5, 134.6), (381, 990, 121), (398, 983, 95), (417, 974, 66.5), (438, 960, 47), (456, 941, 37), (466, 918, 32), (470, 896, 30)], 3.8, 'hose', 'controls', sides=16)
    K.hose('harness_box_left', [(326, 1028, -165), (331, 1025, -150), (345, 1017, -134), (368, 1002, -112), (392, 985, -84), (409, 975, -52)], 3.6, 'hose', 'controls', sides=12)
    K.hose('harness_right', [lp(O, 1, -4, -47, -18), np.array([300, 1010, 186]), np.array([345, 1000, 130]), np.array([385, 993, 82]), np.array([402, 988, 52]), np.array([410, 975, 25])], 4.2, 'hose', 'controls', sides=12)
    K.hose('harness_left', [lp(at(231.0), -1, -2, -46, -22), np.array([303, 1012, -188]), np.array([345, 1000, -130]), np.array([385, 993, -82]), np.array([402, 988, -52]), np.array([410, 975, -25])], 4.2, 'hose', 'controls', sides=12)
    # main harness sleeve in front of the lower clamp and the clutch cable over the radiator (centre lines triangulated in frames 32, 35; ends estimated)
    K.hose('harness_main', [(566, 800, -56), (558, 776, -49), (551, 753, -40), (546, 743, -35), (542, 735, -30), (541, 727, -24), (539, 720, -16.5), (534, 713, -9), (527, 706, -3), (518, 697, 2), (502, 687, 6), (478, 681, 9)], 8.5, 'hose', 'controls', sides=22)
    K.hose('clutch_cable.low', [(466, 728, -46), (444, 723, -45), (429, 710, -48), (422, 692, -59), (421, 678, -68), (405, 680, -82), (380, 673, -94), (352, 650, -100)], 3.8, 'hose', 'controls', sides=14)
    for z in (115, -118):     # rubber straps holding the harness to the bar (photo schalter_rechts)
        p, r = bar_path(); i = np.argmin(np.abs(p[:, 2]-abs(z))); c = p[i]*(1, 1, np.sign(z)); t = unit(p[min(i+1, len(p)-1)]-p[i-1])*(1, 1, np.sign(z))
        K.lathe(f'cable_strap.{"right" if z > 0 else "left"}', [(14.2, -5), (16.2, -5), (16.2, 5), (14.2, 5)], c, t, 'hose', 'controls', sides=40, closed=True)

def ignition(K):
    """main switch in the tank cover (manual drawing, item 3); position estimated"""
    # position from three detail photos solved with the turntable cameras (+-4 mm): in front of the lip of the tank cover, square to the steering axis (orientation estimated)
    c = np.array([289.0, 964.0, 0.0]); a = unit((-.4175, .9087, 0)); u = unit((.9087, .4175, 0)); w = np.array([0, 0, 1.0])
    pl = prism(round_poly([(35, -15), (35, 15), (19, 37), (-6, 41), (-31, 41), (-31, -41), (-6, -41), (19, -37)], 6, 6), 0, 6, edge=.8, plane=(c, u, w))
    pl = cut(pl, lambda x, y, z: np.maximum(np.abs(np.sqrt(np.maximum((x-c[0])**2+(y-c[1])**2+z*z-((x-c[0])*a[0]+(y-c[1])*a[1])**2, 0))-27.6)-1.0, np.abs((x-c[0])*a[0]+(y-c[1])*a[1])-1.6), cyl(c-a*9, c+a*5, 21.8), k=.3)
    K.cast('ignition_plate', pl, c-50, c+50, 'alloy', 'controls', h=.5, tris=7000)
    K.lathe('ignition_lock', [(0, -24), (21.4, -24), (21.4, .6), (20.6, 1.6), (17.8, 1.9), (17.2, 1.2), (12.5, 1.2), (12.0, 2.4), (6.5, 2.4), (6.5, .4), (0, .4)], c, a, 'satin', 'controls', sides=64, angle=30)
    key = union(box(c+a*13, (3, 14, 22), edge=1.2, R=np.array([w, u, a])), box(c+a*1.5, (2.2, 6, 6), edge=.3, R=np.array([w, u, a])), k=1)
    K.cast('ignition_key', key, c-30, c+40, 'black', 'controls', h=.4, tris=1500, fine=True)
    K.cast('ignition_bracket', hull([(268, 948, 17), (268, 948, -17), (306, 966, 17), (306, 966, -17), (384, 876, 15), (384, 876, -15), (372, 862, 15), (372, 862, -15), (268, 940, 15), (268, 940, -15)], k=2), (255, 850, -30), (398, 975, 30), 'casting', 'controls', h=.9, tris=2500)

def build(K):
    handlebar(K); bar_ends(K); grips(K); risers(K)
    switch_right(K); switch_left(K); levers(K); master_cylinder(K); clutch_perch(K)
    mirrors(K); tft(K); cables(K); ignition(K)
