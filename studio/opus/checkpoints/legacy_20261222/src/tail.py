"""Tail section of the MT-09 2024: rider and pillion seat, graphite tail panels, black tail cover, under-tray (inner fender),
tail light, plate holder with reflector and rear turn signals, optional blank Swiss plate, wiring.

Bike frame in mm (x forward, y up, z right). Points marked 'tri' were triangulated with refcal/measure.py tri from the
frames named (rms in px), 'sil' are silhouettes intersected with a plane, 'est' are estimates (not measurable).
"""
import numpy as np
from sdf import spline, _unit, frame, box, cyl, prism, union, cut, round_poly, capsule, inter, half, poly2d, _edge

# ---------------------------------------------------------------------------------------------------------------
# measured points, right side (z > 0); the tail is symmetric, the left side is mirrored
# graphite side panel (tri frames 2,5,8,11, rms 0.2-2.8 px)
P1 = (-738.8, 920.4, 96.7)     # rear top corner: seat / panel / black cover
P2 = (-729.5, 910.9, 117.8)    # start of the upper crease at the rear edge
P3 = (-604.9, 882.0, 170.5)    # crease corner (upper crease meets the vertical crease)
P4 = (-595.4, 827.5, 179.9)    # lower end of the vertical crease
P5 = (-652.7, 822.3, 118.0)    # rear edge, end of the short crease from P4
P8 = (-518.4, 874.3, 143.2)    # front top corner at the seat
P9 = (-520.0, 859.9, 165.8)    # front edge below the corner (tri 2,8,11 rms 0.2)
P10 = (-452.0, 772.0, 168.0)   # front edge, middle (tri 2,5,8,11)
P11 = (-428.3, 740.9, 138.5)   # front edge, start of the chamfer
P12 = (-374.6, 675.6, 123.2)   # front lower tip
P13 = (-382.5, 672.0, 127.2)   # lower lip under the tip
P14 = (-455.5, 698.0, 153.8)   # lower end of the long crease
P14c = (-457.5, 685.0, 143.7)  # lower lip edge
# lower edge of the graphite panel (curve tri 5/11)
L_EDGE = [(-646.1, 809.9, 113.9), (-621.2, 789.5, 129.2), (-593.9, 772.3, 133.8), (-567.0, 754.7, 138.2), (-540.3, 737.0, 141.1),
          (-513.9, 718.7, 143.5), (-487.7, 700.4, 144.5), (-461.2, 683.1, 141.5)]
# seams of the under-tray: S1 outer seam to the black strip, S2 inner edge of the side rail (curves tri 8/11)
S1 = [(-756.4, 836.4, 50.5), (-715.0, 820.8, 51.6), (-674.6, 804.2, 54.3), (-642.3, 792.3, 76.3), (-602.4, 777.8, 82.1),
      (-567.6, 758.9, 93.4), (-534.2, 737.1, 104.4), (-501.4, 716.8, 118.3)]
S2 = [(-650.8, 792.5, 41.9), (-615.2, 783.3, 39.4), (-588.8, 770.6, 51.9), (-563.5, 755.2, 63.5), (-538.7, 735.6, 70.6),
      (-510.6, 715.9, 71.8), (-486.0, 695.0, 77.5), (-470.4, 672.7, 96.2)]
# screws (tri 8,11,13 rms < 1.3 px)
E_SCREWS = dict(e1=(-646.0, 794.4, 35.7), e2=(-548.7, 735.2, 88.2), e3=(-494.4, 699.5, 121.0), e4=(-470.4, 680.0, 96.3))
E5 = (-445.8, 670.6, 112.6)    # bright screw at the front end of the rail
C1 = (-757.3, 847.9, 59.8)     # cover screw below the tail light (tri 5,8,11,13,14 rms 0.9)
TAB = (-430.0, 651.8, 55.0)    # front tabs of the under-tray (tri 11/13, 11/17)
# tail light lens (tri 5,8,11,14)
T1 = (-857.5, 921.7, 47.0)     # top edge, inner corner (rms 1.5)
T2 = (-806.9, 914.8, 75.4)     # top edge, outer corner (rms 1.8)
T3 = (-794.9, 894.9, 73.0)     # red / clear split, outer (rms 1.0)
T5 = (-784.2, 874.6, 68.7)     # clear lens, outer lower corner (rms 1.0)
T6 = (-782.0, 857.8, 40.2)     # clear lens, bottom corner (rms 2.1)
# plate holder (tri 11/14 rms < 0.3)
REF_TR = (-1012.8, 757.3, 41.8); REF_BR = (-1012.9, 728.5, 41.8)   # red reflex reflector corners
PLATE_R = (-999.7, 693.7, 93.2)                                      # right end of the slotted bar
SLOT_O = (-1023.6, 693.9, 60.7); SLOT_I = (-1023.4, 694.5, 44.6)    # slot centres
SPITZ = (-1039.1, 583.6, 0.0)                                        # old tri, superseded: silhouettes 5/23 put the tip at (-1059, 588)
HUMP = (-1023.4, 808.0, 0.0)                                         # top of the lamp housing (rms 2.2)
SIG_C = (-952.9, 772.0, 137.5)                                       # rear signal lens centre (tri 8,11,13,14 rms 1.1)
LOCK = (-497.5, 893.7, 9.2)                                          # pillion seat lock (tri 1/2, proj 3,36 ok)
# seat crowns from the side silhouette (frame 5, plane z=0): x, y
RIDER_TOP = [(-523, 865), (-504, 856), (-454, 843), (-405, 836), (-357, 831), (-307, 828), (-258, 827), (-209, 826), (-174, 827)]
RIDER_LOW = [(-445, 764), (-401, 759), (-353, 763), (-304, 758), (-255, 746), (-207, 731), (-158, 722)]   # side edge (z=120)
PILLION_TOP = [(-793, 952), (-730, 943), (-671, 938), (-612, 934), (-572, 933), (-538, 931), (-523, 927), (-501, 901), (-483, 872)]

def M(p): q = np.array(p, float); q[..., 2] *= -1; return q


# ---------------------------------------------------------------------------------------------------------------
# surface helpers
def dense(rows, u=6, v=6, sharp_rows=(), sharp_cols=()):
    """Catmull-Rom through a grid of points (rows x cols x 3), breaking tangents at feature rows/cols"""
    p = np.asarray(rows, float)
    def dens(p, n, sharp):
        cut_ = [0]+sorted(sharp)+[len(p)-1]; out = []
        for a, b in zip(cut_[:-1], cut_[1:]):
            if b > a: out.append(spline(p[a:b+1], n)[:-1])
        return np.concatenate(out+[p[-1:]])
    p = dens(p, v, sharp_rows); return np.swapaxes(dens(np.swapaxes(p, 0, 1), u, sharp_cols), 0, 1)

def relax(P, it=3, w=.5, fix=None):
    """umbrella smoothing of the interior grid points: rounds feature creases to a few mm radius"""
    P = P.copy()
    for _ in range(it):
        q = P.copy(); q[1:-1, 1:-1] = (1-w)*P[1:-1, 1:-1]+w*.25*(P[:-2, 1:-1]+P[2:, 1:-1]+P[1:-1, :-2]+P[1:-1, 2:])
        if fix is not None: q[fix] = P[fix]
        P = q
    return P

def gfaces(m, n, close=False):
    f = [(j*n+i, j*n+i+1, (j+1)*n+i+1, (j+1)*n+i) for j in range(m-1) for i in range(n-1)]
    if close: f += [(j*n+n-1, j*n, (j+1)*n, (j+1)*n+n-1) for j in range(m-1)]
    return f

def outward(V, F, d):
    """flip every face whose normal points against direction d (array or callable on centroids)"""
    V = np.asarray(V); out = []
    for f in F:
        a, b, c = V[f[0]], V[f[1]], V[f[2]]; n = np.cross(b-a, c-a); cc = V[list(f)].mean(0)
        dd = d(cc) if callable(d) else np.asarray(d, float)
        out.append(tuple(f) if n@dd >= 0 else tuple(f[::-1]))
    return out

def gridobj(K, name, P, mat, group, d, close=False, **kw):
    m, n = P.shape[:2]; F = outward(P.reshape(-1, 3), gfaces(m, n, close), d)
    return K.add(name, P.reshape(-1, 3), F, mat, group, **kw)

def normals(P):
    """surface normals of a dense grid (unnormalised orientation: rows x cols)"""
    a = np.gradient(P, axis=0); b = np.gradient(P, axis=1); n = np.cross(a, b)
    return n/(np.linalg.norm(n, axis=-1, keepdims=True)+1e-12)

_SUB = []
def subframe_sdf():
    """chassis.subframe_sdf() itself (rail taper, cross tubes, bolt seats): the tail parts wrap it"""
    if not _SUB:
        import chassis as C
        _SUB.append(C.subframe_sdf())
    return _SUB[0]

def clear_subframe(P, d, thick, gap=1.5, prefer=None, fixed=None, it=6):
    """push the grid surface P (rows x cols x 3, outward d, solidified `thick` inwards) out of the subframe with `gap`.
    The push follows the subframe gradient (or `fixed` direction), the displacement is spread a little so the
    panel bulges smoothly over the tube instead of creasing."""
    f = subframe_sdf(); from sdf import gradient
    P0 = np.asarray(P, float); P = P0.copy(); sh = P.shape
    N = normals(P); N *= np.sign(np.einsum('ijk,k->ij', N, np.asarray(d, float)))[..., None]
    for k in range(it+4):
        q = P.reshape(-1, 3); nn = N.reshape(-1, 3)
        dist = np.minimum(f(*q.T), f(*(q-nn*thick).T)); need = gap-dist; m = need > 0
        if not m.any(): break
        if fixed is not None: g = np.broadcast_to(_unit(fixed), q.shape).copy()
        else:
            g = gradient(f, q, .2)
            if prefer is not None: bad = g@_unit(prefer) < 0; g[bad] = _unit(prefer)
        q = q.copy(); q[m] += g[m]*need[m, None]*1.05; P = q.reshape(sh)
        if k < it:                                                   # spread the bump to the neighbours
            D = P-P0
            for _ in range(2):
                E = D.copy(); E[1:-1, 1:-1] = .5*D[1:-1, 1:-1]+.125*(D[:-2, 1:-1]+D[2:, 1:-1]+D[1:-1, :-2]+D[1:-1, 2:]); D = np.where(np.linalg.norm(E, axis=-1, keepdims=True) > np.linalg.norm(D, axis=-1, keepdims=True), E, D)
            P = P0+D
    return P

def stitches(path, nrm, side, off, pitch=5.0, length=3.4, wid=.8, hgt=.45):
    """row of small stitch blocks along a surface polyline. side: in-surface direction of the offset"""
    p = np.asarray(path, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    V, F = [], []
    for t in np.arange(pitch/2, L[-1]-pitch/2, pitch):
        c = np.array([np.interp(t, L, p[:, i]) for i in range(3)]); n = _unit([np.interp(t, L, nrm[:, i]) for i in range(3)])
        sd = _unit([np.interp(t, L, side[:, i]) for i in range(3)]); tg = _unit(np.cross(sd, n)); sd = np.cross(n, tg)
        c = c+sd*off+n*.05; b = len(V)
        for e in (-1, 1):
            for s in (-1, 1):
                for h in (0, 1): V.append(c+tg*e*length/2+sd*s*wid/2+n*h*hgt*(1 if abs(e) else 1))
        # verts: index = b + (e,s,h) -> 0..7
        F += [(b+0, b+2, b+6, b+4), (b+1, b+5, b+7, b+3), (b+0, b+1, b+3, b+2), (b+4, b+6, b+7, b+5), (b+0, b+4, b+5, b+1), (b+2, b+3, b+7, b+6)]
    return np.array(V), F


# ---------------------------------------------------------------------------------------------------------------
def side_panel(K):
    """graphite tail panel, 2.5 mm wall, creases rounded by relaxation"""
    q = np.array(P1)+(np.array(P8)-np.array(P1))*.584                        # seat line above P3
    lm = L_EDGE[3]; le = L_EDGE[7]; km = (np.array(P4)+np.array(P14))/2
    rows = [[P1, q, P8], [P2, P3, P9], [P5, P4, P10], [lm, km, P11], [le, P14, P12], [np.array(le)+(4, -4, -3), P14c, P13]]
    P = dense(rows, u=26, v=12, sharp_rows=(1, 2, 4), sharp_cols=(1,))
    P = relax(P, 4, .5)
    gridobj(K, 'side_panel', P, 'graphite', 'tail', (0, .15, 1), thick=2.5, bevel=.6, angle=45)
    K.mirror('side_panel')


def black_strip(K):
    """black strip between the lower panel edge and the under-tray seam S1"""
    xs = np.linspace(-645, -470, 12); L = np.array(L_EDGE); S = np.array(S1)
    def at(c, x): return np.array([np.interp(x, c[:, 0], c[:, i]) for i in range(3)])
    rows = []
    for x in xs:
        a = at(L, x)+(0, 1.5, -1.5); b = at(S, x) if x <= S[-1, 0] else S[-1]+(x-S[-1, 0])*np.array([1, -.8, .3])
        mid = (a+b)/2+(0, 0, 4)
        rows.append([a, mid, b])
    P = dense(rows, u=4, v=3); P = clear_subframe(P, (0, -.3, 1), 2, prefer=(0, -1, .2))      # strip wraps the rail underneath
    gridobj(K, 'side_strip', P, 'satin', 'tail', (0, -.3, 1), thick=2)
    K.mirror('side_strip')


def lens_grid():
    t1, t2, t3, t5, t6 = map(np.array, (T1, T2, T3, T5, T6))
    c0 = np.array((-859.0, 922.3, 0.)); s1 = np.array((-826.0, 896.5, 45.)); s0 = np.array((-829.0, 897.0, 0.)); b0 = np.array((-783.0, 856.5, 0.))
    return [[M(t2), M(t1), c0, t1, t2], [M(t3), M(s1), s0, s1, t3], [M(t5), M(t6), b0, t6, t5]]

LENS_N = _unit((-.65, -.75, 0))      # outward normal of the tilted lens face


def tail_light(K):
    g = lens_grid(); G = 'stock_tailLight'
    red = dense(g[:2], u=8, v=8); clear = dense(g[1:], u=8, v=8)
    gridobj(K, 'tail_light.lens_red', red, 'stop', G, LENS_N, thick=2.5, angle=60)
    gridobj(K, 'tail_light.lens_clear', clear, 'lens', G, LENS_N, thick=2.5, angle=60)
    gridobj(K, 'tail_light.reflector_low', clear-LENS_N*10, 'reflector', G, LENS_N)          # silver back plate (frame 14)
    # inner reflector behind the red lens (chrome) and the black housing
    back = dense(g, u=8, v=8)-LENS_N*16
    gridobj(K, 'tail_light.reflector', dense(g[:2], u=8, v=8)-LENS_N*9, 'reflector', G, LENS_N, fine=False)
    border = lambda D: np.concatenate([D[0], D[1:, -1], D[-1, ::-1][1:], D[::-1, 0][1:-1]])
    loop = border(back); front = border(dense(g, u=8, v=8))
    K.loft('tail_light.housing', [front-LENS_N*3, loop, loop+(30, 0, 0)], 'black', G, cap=True)
    # LED reflector cells: two diamond groups in the clear zone (frame 14: 1000,395 / frames 11,12,16)
    s0, s1, b0, t6 = np.array((-829.0, 897.0, 0.)), np.array((-826.0, 896.5, 45.)), np.array((-783.0, 856.5, 0.)), np.array(T6)
    cells = []
    for v_, zs in ((.32, (14, 26, 38, 50, 61)), (.68, (20, 32, 44))):
        for z in zs:
            p = s0+(b0-s0)*v_; p = p+(0, 0, z); cells.append(p-LENS_N*7)
    for i, c in enumerate(cells):
        for s in (1, -1):
            cc = c*(1, 1, s); k = f'tail_light.cell{i}{"r" if s > 0 else "l"}'
            K.lathe(k, [(0.5, -3.5), (2.2, -3.0), (4.6, 0)], cc, LENS_N, 'reflector', G, sides=16, fine=True)
            K.rod(k+'.led', cc-LENS_N*3.3, cc-LENS_N*2.3, 1.3, 'led_red', G, sides=12, fine=True)
    # centre V divider (frame 14: 985..1015 / 394..418)
    v = [s0-LENS_N*4+(0, 0, -11), s0-LENS_N*4+(0, 0, 11), b0-LENS_N*4+(0, 3, 0)]
    K.add('tail_light.divider', np.r_[v, np.array(v)-LENS_N*6], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], 'satin', G, recalc=True)
    K.mount('tail_light_center', 'tailLight', (s0+b0)/2, axis=LENS_N, forward=(0, 1, 0), part='tail_light.lens_clear', note='lens centre, tri frames 5/8/11/14')
    for s in (1, -1):
        K.mount(f'tail_light_mount_{"right" if s > 0 else "left"}', 'tailLight', (-772, 900, 40*s), axis=(1, 0, 0), part='tail_light.housing', size='M5',
                note='estimated: housing screws behind the cover, not visible')


def cover(K):
    """black tail cover around the light: rings from the lens edge outwards and forwards (closed loop, both sides)"""
    g = np.array(lens_grid())
    loop = [g[0, 0], g[0, 1], g[0, 2], g[0, 3], g[0, 4], g[1, 4], g[2, 4], g[2, 3], g[2, 2], g[2, 1], g[2, 0], g[1, 0]]
    loop = np.array(loop); c = loop.mean(0)
    def grow(d, back):
        o = []
        for p in loop:
            r = p-c; r = r-LENS_N*(r@LENS_N); o.append(p+_unit(r)*d+LENS_N*back)
        return np.array(o)
    # right half rings in loop order index: 2 C0, 3 T1R, 4 T2R, 5 T3R, 6 T5R, 7 T6R, 8 B0 (est from frames 5, 8, 14)
    def ring(h):
        r = [M(h[2]), M(h[1]), h[0], h[1], h[2], h[3], h[4], h[5], h[6], M(h[5]), M(h[4]), M(h[3])]
        return np.array(r, float)
    def rh(pts): return [pts[0], pts[1], pts[2], pts[3], pts[4], pts[5], pts[6]]
    R2 = ring(rh([(-852, 932, 0), (-852, 931, 44), (-803, 924, 80), (-790, 902, 82), (-777, 872, 78), (-768, 846, 48), (-768, 844, 0)]))
    R3 = ring(rh([(-765, 940, 0), (-765, 939, 72), (-748, 921, 94), (-733, 902, 106), (-712, 860, 106), (-728, 829, 52), (-728, 826, 0)]))
    R4 = ring(rh([(-700, 936, 0), (-700, 935, 82), (-700, 915, 104), (-690, 895, 112), (-660, 845, 112), (-680, 812, 52), (-680, 810, 0)]))
    rings = [grow(1.2, -1.5), grow(1.4, 2.0), grow(6.0, 2.5), R2, R3, R4]
    R = np.array([spline(r, 6, closed=True) for r in rings])
    R = np.swapaxes(dense(np.swapaxes(R, 0, 1), u=5, v=1), 0, 1)
    m, n = R.shape[:2]; cen = np.array((-790, 880, 0))
    # closed shell, 2 mm wall: inner skin offset along the smoothed normals, both rims joined (no open edges)
    a_ = np.gradient(R, axis=0); b_ = (np.roll(R, -1, 1)-np.roll(R, 1, 1))/2; N = np.cross(a_, b_)
    N /= np.linalg.norm(N, axis=-1, keepdims=True)+1e-12; N *= np.sign(np.einsum('ijk,ijk->ij', N, R-cen))[..., None]
    V = np.r_[R.reshape(-1, 3), (R-N*2.0).reshape(-1, 3)]; o = m*n; G0 = gfaces(m, n, close=True)
    F = G0+[tuple(i+o for i in f[::-1]) for f in G0]
    for j in (0, m-1): F += [(j*n+i, j*n+(i+1) % n, o+j*n+(i+1) % n, o+j*n+i) for i in range(n)]
    K.add('cover', V, F, 'satin', 'tail', angle=40, recalc=True)
    for s in (1, -1):
        K.bolt(f'cover.screw{"r" if s > 0 else "l"}', M(C1) if s < 0 else C1, (-.55, -.3, .78*s), 5, 'button', 'dark_steel', 'tail')


def under_tray(K):
    """inner fender / under-tray: side rails between S1 and S2, recessed centre panel, front tabs"""
    S1a, S2a = np.array(S1), np.array(S2)
    xs = np.linspace(-765, -440, 14)
    def at(c, x, ext, fwd):
        if x < c[0, 0]: return c[0]+(x-c[0, 0])*ext
        if x > c[-1, 0]: return c[-1]+(x-c[-1, 0])*np.array(fwd)               # front end runs down to E5 / TAB
        return np.array([np.interp(x, c[:, 0], c[:, i]) for i in range(3)])
    rows = []
    for x in xs:
        a = at(S1a, x, np.array([1, .38, 0]), (1, -.84, -.1))+(0, -1, -1.5)
        b = at(S2a, x, np.array([1, .3, 0]), (1, -.6, -.3)); b[2] = min(b[2], a[2]-8)
        if x < S2a[0, 0]: b[1] = a[1]-3
        depth = np.clip((x+650)/200, 0, 1)*10                 # recess deepens to the front (frames 8, 11)
        c1 = np.array((x, b[1]+depth+2, b[2]*.75)); c0 = np.array((x, b[1]+depth+4, 0))
        rows.append([M(a), M(b), M(c1), c0, c1, b, a])
    P = dense(rows, u=4, v=3); P = relax(P, 1, .3); P = clear_subframe(P, (0, -1, 0), 2.5, prefer=(0, -1, 0))
    gridobj(K, 'under_tray', P, 'trim', 'tail', (0, -1, 0), thick=2.5, bevel=.5, angle=45)
    for n, p in E_SCREWS.items():
        for s in (1, -1): K.bolt(f'under_tray.{n}{"r" if s > 0 else "l"}', p if s > 0 else M(p), (0, -1, .25*s), 6, 'flange', 'dark_steel', 'tail')
    for s in (1, -1):
        K.bolt(f'under_tray.e5{"r" if s > 0 else "l"}', E5 if s > 0 else M(E5), (.3, -1, .4*s), 6, 'flange', 'steel', 'tail')
        t = np.array(TAB)*(1, 1, s)
        K.plate(f'under_tray.tab{"r" if s > 0 else "l"}', round_poly([(-9, -3), (9, -3), (9, 3), (-9, 3)], 2), -1.5, 1.5, 'trim', 'tail',
                plane=(t, (0, 0, 1), (1, 0, 0)))
    K.mount('rear_fender_front_tab_right', 'rearFender', TAB, axis=(0, -1, 0), part='under_tray', note='tri frames 11/13')
    K.mount('rear_fender_front_tab_left', 'rearFender', M(TAB), axis=(0, -1, 0), part='under_tray', note='tri frames 11/17')
    for n, p in E_SCREWS.items():
        K.mount(f'rear_fender_screw_{n}_right', 'rearFender', p, axis=(0, -1, 0), part='under_tray', size='M6', note='tri frames 8/11/13')
        K.mount(f'rear_fender_screw_{n}_left', 'rearFender', M(p), axis=(0, -1, 0), part='under_tray', size='M6', note='mirrored')


# ---------------------------------------------------------------------------------------------------------------
def seat_section(x, yc, w, yb, n=2.7, k=25, tuck=8, crown=1.0):
    """open cross-section over the top: left bottom edge -> crown -> right bottom edge, tucked under at both ends"""
    a = np.linspace(-np.pi/2, np.pi/2, k); s, c = np.sin(a), np.cos(a)
    z = w*np.sign(s)*np.abs(s)**(2/n); y = yb+(yc-yb)*np.abs(c)**(2/n*crown)
    P = np.stack([np.full(k, x), y, z], 1)
    lo = lambda sg: [(x, yb-3, sg*(w-tuck*.5)), (x, yb-5, sg*(w-tuck))]
    return np.array(lo(-1)[::-1]+P.tolist()+lo(1), float)

def seat(K, name, st, group, n=2.7, seam=.58, piping=True):
    S = np.array([seat_section(*q, n=n) for q in st])        # stations x profile
    P = dense(S, u=3, v=4); m, k = P.shape[:2]
    cen = np.array([P[:, :, 0].mean(), P[:, :, 1].min()-40, 0])
    F = outward(P.reshape(-1, 3), gfaces(m, k), lambda q: q-cen)
    # close both ends with fans
    V = P.reshape(-1, 3).tolist(); ends = []
    for j in (0, m-1):
        c = P[j].mean(0); V.append(c.tolist()); ci = len(V)-1; d = P[j, 0]-P[j-1 if j else 1, 0]
        ends += outward(np.array(V), [(ci, j*k+i, j*k+i+1) for i in range(k-1)]+[(ci, j*k+k-1, j*k)], (d[0], 0, 0))
    K.add(name, np.array(V), F+ends, 'saddle', group, angle=50)
    # plastic seat base, visible as a thin edge under the cover
    base = []
    for q in st:
        x, yc, w, yb = q; c = 12 if x < -170 else 3                 # flat pan over the tank's rear lobe
        base.append([(x, yb-4, -w+9), (x, yb-min(9, c), -w+12), (x, yb-c, 0), (x, yb-min(9, c), w-12), (x, yb-4, w-9)])
    B = dense(base, u=3, v=4); B = clear_subframe(B, (0, -1, 0), 3, fixed=(0, 1, 0))     # seat pan rests on the rails
    gridobj(K, name+'.base', B, 'trim', group, (0, -1, 0), thick=3)
    # seams: piping + double stitch on the top panel (sitzbank photos)
    j = int(round(seam*(k-1)/2+(k-1)/2)); N = normals(P)
    for s, jj in (('r', j), ('l', k-1-j)):
        path = P[1:-1, jj]; nr = N[1:-1, jj]*np.sign(N[m//2, jj]@np.array([0, .3, 1 if s == 'r' else -1])); inward = P[1:-1, k//2]-path
        if piping: K.pipe(f'{name}.piping_{s}', path+nr*.6, 1.5, 'saddle', group, smooth=1, sides=10)
        for o in (5.0, 8.5):
            V2, F2 = stitches(path, nr, inward, o)
            if len(V2): K.add(f'{name}.stitch_{s}{int(o)}', V2, F2, 'stitch', group, angle=20, fine=True)
    return P

def seats(K):
    ytop = lambda x, T: np.interp(x, [p[0] for p in T], [p[1] for p in T])
    # rider seat: crown from the frame 5 silhouette, side edge from frame 5, half widths est. (frames 2, 8)
    # front tongue (x > -178) runs under the tank's rear (silhouettes 5/23: tank rises from x -178), kept low (est.); it fills
    # the side view below the tank flank like the reference
    rx = [-540, -505, -460, -410, -360, -310, -260, -210, -175, -150, -128, -112]
    rw = [112, 132, 142, 142, 138, 132, 123, 110, 96, 86, 70, 44]
    ryb = [800, 788, 767, 761, 762, 759, 748, 732, 724, 722, 724, 732]
    ryc = [866, 857]+[ytop(x, RIDER_TOP) for x in rx[2:9]]+[815, 802, 786]
    P = seat(K, 'rider_seat', list(zip(rx, ryc, rw, ryb)), 'stock_seat')
    # pillion seat: crown from frame 5, bottom edge = seat line P1-P8 (tri)
    px = [-812, -805, -790, -760, -730, -690, -650, -610, -575, -545, -520, -505, -494, -487]
    pyc = [940, 950, 952, 947, 943, 940, 937, 934, 933, 931, 925, 905, 885, 874]
    pw = [52, 72, 80, 89, 99, 109, 118, 127, 133, 139, 142, 128, 108, 66]
    pyb = [926, 925, 924, 922, 918, 910, 901, 891, 884, 879, 874, 872, 870, 868]
    seat(K, 'pillion_seat', list(zip(px, pyc, pw, pyb)), 'stock_passengerSeat', n=3.2, seam=.66, piping=False)
    # strap across the pillion seat (frame 5 u 631-650: x -565..-540) and the lock (tri frames 1/2)
    rings = []
    for x in np.linspace(-563, -541, 4):
        i = np.searchsorted(px, x); f = (x-px[i-1])/(px[i]-px[i-1]); q = [a+(b-a)*f for a, b in zip(*(np.array(list(zip(px, pyc, pw, pyb)))[[i-1, i]]))]
        rings.append(seat_section(x, q[1]+2.2, q[2]+2.2, q[3]+1, n=3.2, k=31)[2:-2])
    K.loft('pillion_seat.strap', rings, 'trim', 'stock_passengerSeat', loop=False, thick=1.6, angle=40)
    lk = np.array(LOCK); nl = _unit((1, .55, .12))
    K.lathe('pillion_seat.lock_recess', [(0, -1), (9, -1), (12, 0), (13.5, .6)], lk, nl, 'black', 'stock_passengerSeat', sides=32, rfun=lambda t, i: 1+.45*np.sin(t)**2)
    K.lathe('pillion_seat.lock', [(0, 4), (6.5, 4), (7, 3.3), (7, -1), (0, -1)], lk, nl, 'chrome', 'stock_passengerSeat', sides=32)
    K.rod('pillion_seat.keyway', lk+nl*3.9-(0, 2.5, 0), lk+nl*4.1+(0, 2.5, 0), .8, 'black', 'stock_passengerSeat', sides=8, fine=True)
    K.mount('rider_seat_center', 'seat', (-310, ytop(-310, RIDER_TOP), 0), axis=(0, 1, 0), part='rider_seat',
            note='seat crown from silhouette frame 5; seat height 826-828 mm (official 825)')
    K.mount('pillion_seat_center', 'seatCover', (-680, 939, 0), axis=(0, 1, 0), part='pillion_seat', note='crown from silhouette frame 5')
    K.mount('pillion_seat_lock', 'seatCover', LOCK, axis=nl, part='pillion_seat.lock', note='key cylinder, tri frames 1/2, checked in 3 and 36')
    K.mount('rider_seat_front_hook', 'seat', (-150, 745, 0), axis=(1, 0, 0), part='rider_seat', note='estimated: tongue under the tank, not visible')
    K.mount('pillion_seat_rear_hook', 'seatCover', (-790, 918, 0), axis=(1, 0, 0), part='pillion_seat', note='estimated: hook under the seat rear')


# ---------------------------------------------------------------------------------------------------------------
def _tab(xs, ys):
    xs, ys = np.asarray(xs, float), np.asarray(ys, float); o = np.argsort(xs); return lambda x: np.interp(x, xs[o], ys[o])
def _smax(a, b, k): return -_smin(-a, -b, 2*k)
def _smin(a, b, k):
    h = np.maximum(k-np.abs(a-b), 0)/k; return np.minimum(a, b)-h*h*k*.25

# plate holder. Side profile = silhouettes of frames 5 and 23 (columns every 10-15 px, both sides agree to 1-2 mm; top on the
# plane z=0, lower edge on z=+-60..100). Widths from the stereo cloud (its y is unreliable on the smooth black plastic: up to
# 12-16 mm off against the silhouettes, the textured reflector / signal points agree to 1 mm).
H_SPINE = [(-752, 834), (-760, 831), (-775, 828), (-790, 825), (-805, 822), (-820, 820), (-835, 817), (-850, 814), (-870, 811), (-890, 808.5),
           (-940, 810), (-975, 814), (-1000, 813), (-1030, 810), (-1048, 808), (-1062, 801), (-1070, 792), (-1071, 783), (-1064, 778),
           (-1040, 776.5), (-1000, 776), (-985, 790), (-900, 790), (-800, 795), (-752, 800)]
H_SPINE_Z = ([-1072, -1060, -1045, -1025, -1005, -985, -965, -940, -760], [20, 36, 50, 56, 58, 54, 42, 34, 34])
H_TOP = ([-760, -790, -820, -850, -890, -940, -975, -1000, -1030], [832, 825, 820, 814, 808.5, 810, 814, 813, 810])
# wing: outer lip half width (cloud) and lower edge (silhouettes 5/23, pointed front at about -835/776)
H_WING_Z = ([-1010, -995, -975, -960, -940, -910, -865, -835, -800, -745], [84, 90, 102, 110, 110, 106, 98, 85, 66, 60])
H_WING_Y = ([-1000, -984, -966, -948, -931, -913, -896, -878, -860, -848, -833, -820, -790, -760, -745],
            [704, 708, 718, 736, 749, 755, 759, 765, 769, 773, 776, 779, 779, 782, 790])          # rear end raised: bar stays free (frame 11)
# stay under the tray (silhouettes 5/23: lower edge 793..796 at x -686..-745; cloud: |z| 20..44) up to the under-tray, est. two M6 screws
H_STAY = [(-650, 793), (-700, 794), (-745, 793), (-772, 795), (-772, 834), (-740, 829.5), (-700, 814), (-675, 803.5), (-650, 797.5)]
STAY_BOLTS = [(-668, 793.3, 26.0), (-735, 793.2, 30.0)]
FLAP_O, FLAP_V = np.array((-1029.0, 697.0, 0.0)), _unit((-32, -100, 0))      # rear face of the flap: top centre, down direction
FLAP_N = np.cross((0, 0, 1), FLAP_V)                                            # flap normal, forward-down
FLAP_SIDE = [(-1031, 703), (-1037, 680), (-1062, 597), (-1059, 588), (-1051, 593), (-1005, 668), (-1002, 692), (-1008, 703)]


def holder_sdf():
    sp = poly2d(H_SPINE); zs = _tab(*H_SPINE_Z); zo = _tab(*H_WING_Z); yl = _tab(*H_WING_Y); yt = _tab(*H_TOP)
    nb = _unit((-104, 64)); st = poly2d(H_STAY)
    def f(x, y, z):
        az = np.abs(z)
        spine = _edge(sp(x, y+.006*az*az*np.clip((y-785)/15, 0, 1)), az-zs(x), 7)          # crowned top, flat nose underside
        w = x+742                                                                  # wing front
        w = _smax(w, ((x+938)*nb[0]+(y-800)*nb[1]), 3)                            # sloped rear edge (-938/800 -> -1002/696)
        w = _smax(w, az-zo(x), 3)                                                 # outer lip
        w = _smax(w, (y-(yt(x)-8-.33*np.maximum(az-35, 0)))/1.05, 4)             # upper surface falls outwards (est. slope)
        w = _smax(w, (yl(x)+np.clip(.5*(zo(x)-az), 0, 30)-y)/1.12, 2.5)          # hollow underside (est.)
        stay = _edge(st(x, y), az-44, 5)
        return _smin(_smin(spine, w, 8), stay, 8)
    return f


def plate_holder(K):
    G = 'stock_plate'
    # one moulded part: spine with the rear nose over the reflector, wide wings with a pointed front tip, stay under the tray
    K.cast('holder', holder_sdf(), (-1090, 690, -120), (-638, 846, 120), 'trim', G, h=1.0, tris=30000)
    for i, p in enumerate(STAY_BOLTS):
        for s in (1, -1):
            K.bolt(f'holder.bolt{i}{"r" if s > 0 else "l"}', (p[0], p[1], p[2]*s), (0, -1, 0), 6, 'flange', 'dark_steel', G)
    # reflector frame under the nose (frames 11, 14: reflector recessed, frame +-47)
    bx = box((-1011.5, 750, 0), (23, 56, 94), edge=4)                              # rear face -1023 (silhouettes 5/23), thin frame (11)
    bx = cut(bx, box((-1016, 742.9, 0), (16, 33, 88), edge=1.5), k=.8)            # pocket for the reflex reflector
    K.cast('lamp_box', bx, (-1028, 716, -52), (-996, 782, 52), 'trim', G, h=.8, tris=8000)
    # red reflex reflector (REF_* tri rms < .2): 84 x 29 mm
    zr = REF_TR[2]; yr0, yr1 = REF_BR[1], REF_TR[1]
    K.plate('reflex', round_poly([(-zr, yr0), (zr, yr0), (zr, yr1), (-zr, yr1)], 2.5), 0, 4, 'reflex', G,
            plane=((-1012.8, 0, 0), (0, 0, -1), (0, 1, 0)), bevel=.6)
    # license lamp under the box, shining down onto the plate (est.)
    K.plate('license_lamp', round_poly([(-18, -5), (18, -5), (18, 5), (-18, 5)], 3), 0, 3, 'lens', G,
            plane=((-1008, 717.5, 0), (0, 0, 1), (1, 0, 0)), bevel=.8)
    K.plate('license_lamp.led', round_poly([(-12, -2.5), (12, -2.5), (12, 2.5), (-12, 2.5)], 1), 0, 1, 'led', G,
            plane=((-1008, 720.5, 0), (0, 0, 1), (1, 0, 0)), bevel=.3, fine=True)
    # slotted bar (PLATE_R, SLOT_*: tri rms < .3)
    bar = prism(round_poly([(-93, -10), (93, -10), (93, 10), (-93, 10)], [9, 9, 6, 6]), 1017, 1031, edge=2.5,
                plane=((0, 694, 0), (0, 0, 1), (0, 1, 0)))
    bend = lambda x, y, z: bar(x-np.maximum(np.abs(z)-45, 0)*.5, y, z)                 # bar ends sweep forward to PLATE_R
    for zc in (SLOT_I[2], SLOT_O[2]):
        for s in (1, -1): bend = cut(bend, prism(round_poly([(zc*s-5, -3.2), (zc*s+5, -3.2), (zc*s+5, 3.2), (zc*s-5, 3.2)], 3.1), 990, 1060, plane=((0, 694, 0), (0, 0, 1), (0, 1, 0))), k=.5)
    K.cast('plate_bar', bend, (-1036, 680, -97), (-990, 708, 97), 'trim', G, h=.8, tris=12000)
    # splash flap: hollow wedge, pointed in side view (silhouettes 5/23: rear edge -1037/680 .. -1062/597, front edge
    # -1005/668 .. -1051/594, tip y 588), 88 -> 60 mm wide (frame 11), slot window in the rear face (frame 11)
    pl = (FLAP_O, (0, 0, 1), FLAP_V); w2 = poly2d(round_poly(FLAP_SIDE, 3))
    wedge = lambda x, y, z: _edge(w2(x, y), np.abs(z)-(30+14*np.clip((y-590)/110, 0, 1)), 2)
    fl = cut(lambda x, y, z: np.maximum(wedge(x, y, z), -(wedge(x, y, z)+2.5)), prism(round_poly([(-14, 14), (14, 14), (0, 55)], 3), -6, 6, plane=pl))
    fl = union(fl, prism(round_poly([(-34, 0), (34, 0), (26, 40), (-26, 40)], 4), 1003, 1020, edge=3, plane=((0, 682, 0), (0, 0, 1), (0, 1, 0))), k=4)   # stem up to the lamp box (frame 14: 950..1050 / 525..540)
    K.cast('splash_flap', fl, (-1068, 580, -48), (-998, 726, 48), 'trim', G, h=.8, tris=10000)
    for s in (1, -1):
        K.bolt(f'plate_bar.bolt{"r" if s > 0 else "l"}', (-1031.5, 694, SLOT_I[2]*s), (-1, 0, 0), 6, 'button', 'dark_steel', G, fine=True)
    # blank Swiss motorcycle plate 180 x 140 mm, optional, hidden by default (Yamaha frames show none): leans on the flap below the bar
    up = -FLAP_V; pb = FLAP_O+FLAP_V*141-FLAP_N*1.7
    ob = K.plate('plate_blank', round_poly([(-90, 0), (90, 0), (90, 140), (-90, 140)], 5), 0, 1.2, 'white', 'tail',
                 plane=(pb, (0, 0, -1), up), bevel=.4)
    if ob is not None:
        ob['optional'] = True; ob.hide_render = True; ob.hide_viewport = True
    K.mount('plate_center', 'plate', FLAP_O+FLAP_V*71-FLAP_N*1.1, axis=-FLAP_N, forward=up, part='splash_flap',
            note='centre of a 180x140 plate leaning on the flap below the slotted bar (est.)')
    for s, nm in ((1, 'right'), (-1, 'left')):
        for zc, kind in ((SLOT_I[2], 'inner'), (SLOT_O[2], 'outer')):
            K.mount(f'plate_slot_{kind}_{nm}', 'plate', (-1023.5, 694.2, zc*s), axis=(-1, 0, 0), part='plate_bar', size='M6', note='slot centre tri 11/14')
        for i, p in enumerate(STAY_BOLTS):
            K.mount(f'plate_holder_bolt{i}_{nm}', 'plate', (p[0], p[1], p[2]*s), axis=(0, -1, 0), part='holder', size='M6',
                    note='estimated: holder stay screwed up into the under-tray (stay measured in the cloud, screws hidden)')


def rear_signals(K):
    G = 'stock_rearSignal'; c = np.array(SIG_C)
    for s, nm in ((1, 'r'), (-1, 'l')):
        cc = c*(1, 1, s); ax = np.array((0, 0, s)); base = cc-ax*80              # stalk root inside the holder wing (z 57)
        K.rod(f'signal_{nm}.stalk', base, cc-ax*30, 6.5, 'rubber', G, r2=5.5, sides=20)
        K.rod(f'signal_{nm}.nut', base-ax*2, base+ax*4, 8.5, 'dark_steel', G, sides=6, fine=True)
        # housing and clear lens, elongated teardrop 64 x 22 mm (frames 8, 11, 14)
        prof = [(0, -32), (6.5, -31), (10, -24), (11, -8), (10.5, 10), (8.5, 24), (5, 31), (0, 32.5)]
        K.lathe(f'signal_{nm}.lens', prof, cc, ax, 'lens', G, sides=40, rfun=lambda t, i: 1-.18*np.cos(t)**2, thick=1.6)
        K.lathe(f'signal_{nm}.body', [(0, -33), (8, -32), (9.5, -26), (9.8, -16), (0, -15)], cc, ax, 'trim', G, sides=40, rfun=lambda t, i: 1-.18*np.cos(t)**2)
        K.rod(f'signal_{nm}.guide', cc-ax*14, cc+ax*24, 2.2, 'reflector', G, sides=12, fine=True)          # light guide, clear lens (frame 14)
        K.lathe(f'signal_{nm}.cup', [(1, -16), (6, -14), (8.2, -9)], cc, ax, 'reflector', G, sides=24, fine=True)
        K.mount(f'rear_signal_{"right" if s > 0 else "left"}', 'rearSignal', base, axis=ax, forward=(1, 0, 0), part=f'signal_{nm}.stalk', size='M10 (est.)',
                note='stalk base on the plate holder wing; lens centre tri rms 1.1 px')


def wiring(K):
    """loom from the tail light along the tray to the subframe, signal leads along the boom (est., seen in frames 11-17)"""
    K.hose('wire.tail', [(-785, 850, 8), (-760, 835, 14), (-700, 812, 18), (-640, 792, 20), (-580, 768, 22), (-520, 735, 30), (-470, 700, 40)], 3.2, 'hose', 'tail', sides=12)
    for s in (1, -1):
        K.hose(f'wire.signal{"r" if s > 0 else "l"}', [(-950, 772, 66*s), (-940, 780, 40*s), (-900, 788, 20*s), (-840, 800, 14*s), (-790, 820, 12*s)], 1.8, 'hose', 'stock_rearSignal', sides=10)
    K.hose('wire.plate', [(-1005, 722, 0), (-995, 760, -8), (-990, 790, -12), (-930, 795, -10)], 1.8, 'hose', 'stock_plate', sides=10)


def build(K):
    side_panel(K); black_strip(K); cover(K); under_tray(K); tail_light(K); seats(K); plate_holder(K); rear_signals(K); wiring(K)
    # accessory anchors on the tail (rack / bag candidates): measured screw positions
    for s, nm in ((1, 'right'), (-1, 'left')):
        K.mount(f'tail_cover_screw_{nm}', 'rearRack', C1 if s > 0 else M(C1), axis=(-.55, -.3, .78*s), part='cover', size='M5',
                note='cover screw below the tail light (tri rms 0.9); rack brackets need subframe points from chassis')
        K.mount(f'side_bag_strap_{nm}', 'sideBag', (np.array(E_SCREWS['e2'])*(1, 1, s)).tolist(), axis=(0, -1, 0), part='under_tray', size='M6',
                note='under-tray rail screw usable as strap / bag anchor (tri), load path est.')
        K.mount(f'side_rack_{nm}', 'sideRack', (np.array(E_SCREWS['e3'])*(1, 1, s)).tolist(), axis=(0, 0, s), part='under_tray', size='M6',
                note='rail screw behind the panel tip (tri); side carriers normally use subframe bosses (chassis)')
