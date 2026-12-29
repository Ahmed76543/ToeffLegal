"""Tail section of the MT-09 2024: rider and pillion seat, graphite tail panels, black tail cover, under-tray (inner fender),
tail light, plate holder with reflector and rear turn signals, optional blank Swiss plate, wiring.

Bike frame in mm (x forward, y up, z right). Points marked 'tri' were triangulated with refcal/measure.py tri from the
frames named (rms in px), 'sil' are silhouettes intersected with a plane, 'est' are estimates (not measurable).
"""
import numpy as np
from sdf import spline, _unit, frame, box, cyl, prism, union, cut, round_poly, capsule, inter, half, poly2d, _edge, grid2, hull, offset, mirror_z, vmax, ellipsoid
from bodywork import SEAT_LINE                    # seat outline in the tank notch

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
LOCK = (-516.8, 898.7, 0.0)                                          # pillion seat lock, face centre (tri 2/35 rms 1.1 px, z -0.9)
# seat crowns from the side silhouette (frame 5, plane z=0): x, y
RIDER_TOP = [(-478, 871.4), (-449, 860.3), (-419, 851.3), (-390, 844.8), (-360, 839.2), (-331, 835.2), (-301, 831.9), (-272, 829.5), (-242, 827.6), (-209, 827.2), (-174, 827)]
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
# graphite side panel: corner points of the facets (22.12.2026, frames 2, 5, 8, 11: rms 0.5-2.3 px; lines of the edges median 0.4-1.8 px)
SP = dict(p1=(-738.5, 920.5, 97.2), q=(-609.5, 893, 124.5), p8=(-518.2, 873.3, 144.5), p2=(-727.5, 908.7, 119), p3=(-604.6, 882.7, 169.8), p9=(-520, 859.9, 165.5),
          r=(-702, 875.4, 121.5), p5=(-664, 837, 116), c=(-648, 809, 118), a=(-639, 832, 110.5), p4=(-596.5, 827.4, 178.7), ft=(-570, 859, 168.5), fb=(-456.5, 754.5, 160.5),
          p10=(-451.6, 772, 160), p11=(-435.5, 747, 155), p12=(-376.5, 676.5, 123), p13=(-382.5, 672, 126.5))
SP_CREASE = [(-596.5, 827.4, 178.7), (-574.9, 808.4, 173), (-552.4, 785.3, 169), (-529.2, 762.8, 163.5), (-506, 740.4, 158), (-482.5, 718.2, 151.5), (-459.3, 696, 145)]     # long crease P4 - P14
SP_LOW = [(-648, 809, 118), (-624.7, 791.5, 128.5), (-600, 774.5, 133), (-573, 757, 137.5), (-543, 737, 142), (-500, 709, 145), (-457.5, 683, 141.5)]                          # lower edge
SP_OUT = ['p1', 'q', 'p8', (-519.5, 862), (-500.7, 847.2), (-483.9, 822.4), (-467.4, 797.4), 'p10', 'p11', (-415.8, 724.3), (-396.9, 701), 'p12', 'p13']                     # outline, front edge from frames 2, 5, 8

def side_panel(K):
    """graphite tail panel, 2.5 mm wall: height field over the measured facets, creases rounded 2-3 mm, the upper front edge 8 mm"""
    v = {k: np.array(p) for k, p in SP.items()}; C, E = np.array(SP_CREASE), np.array(SP_LOW); tri = lambda s: [tuple(v[k] for k in w.split()) for w in s.split(',')]
    n = np.cross(np.gradient(C, axis=0), E-C); n /= np.linalg.norm(n, axis=1)[:, None]; n *= np.sign(n[:, 2:]); D = (C+E)/2+n*np.array([4, 5.5, 6, 6, 5, 3.5, 1])[:, None]        # rolled lower face
    low = [(v['a'], C[0], D[0]), (v['a'], D[0], E[0])]; front = tri('p3 ft p4,ft fb p4,p3 p9 ft,p9 p10 ft,p10 fb ft,p10 p11 fb,fb p11 p12')+[(v['fb'], v['p12'], C[-1]), (C[-1], v['p12'], v['p13']), (C[-1], v['p13'], E[-1])]
    for i in range(len(C)-1): low += [(C[i], C[i+1], D[i]), (C[i+1], D[i+1], D[i]), (D[i], D[i+1], E[i]), (D[i+1], E[i+1], E[i])]; front.append((v['fb'], C[i], C[i+1]))
    h = 1.; x0, x1, y0, y1 = -752, -362, 656, 936; U, W = np.meshgrid(np.arange(x0, x1+h, h), np.arange(y0, y1+h, h), indexing='ij')
    def blur(A, s):
        m = int(4*s/h)+1; g = np.exp(-.5*(np.arange(-m, m+1)*h/s)**2); g /= g.sum()
        for ax in (0, 1): A = np.apply_along_axis(lambda r: np.convolve(np.pad(r, m, 'edge'), g, 'valid'), ax, A)
        return A
    def patch(T, s):                                                                    # one face: linear over its triangles, outside continued from the nearest one, then smoothed
        best = np.full(U.shape, -1e9); Z = np.zeros(U.shape)
        for a, b, c in T:
            L = np.linalg.inv(np.array([[a[0], b[0], c[0]], [a[1], b[1], c[1]], [1, 1, 1]])); l = [L[i, 0]*U+L[i, 1]*W+L[i, 2] for i in range(3)]
            m = np.minimum(np.minimum(l[0]/np.hypot(*L[0, :2]), l[1]/np.hypot(*L[1, :2])), l[2]/np.hypot(*L[2, :2])); q = m > best; best[q] = m[q]; Z[q] = (l[0]*a[2]+l[1]*b[2]+l[2]*c[2])[q]
        return blur(Z, s)
    smin = lambda a, b, k: -_smaxk(-a, -b, k)
    body = smin(patch(tri('p2 p3 a,p2 a r,r a p5,p5 a c,p3 p4 a')+low, 2.4), patch(front, 11.), 2.2)
    k = np.clip((U+600)/40, 0, 1); Z = smin(body, patch(tri('p1 q p2,q p3 p2,q p8 p3,p8 p9 p3'), 4.), 2.5+11*k*k*(3-2*k)); Z = blur(Z, 1.)
    gx, gy = np.gradient(Z, h); N = blur(1/np.sqrt(1+gx**2+gy**2), 2.); tab = lambda A: grid2(lambda u, w: A[np.clip(np.rint((u-x0)/h), 0, A.shape[0]-1).astype(int), np.clip(np.rint((w-y0)/h), 0, A.shape[1]-1).astype(int)], (x0, x1, y0, y1), h)
    z_, n_ = tab(Z), tab(N); out = poly2d(np.array([v[p][:2] if isinstance(p, str) else p for p in SP_OUT]+[tuple(p[:2]) for p in E[::-1]]+[v[p][:2] for p in ('p5', 'r', 'p2')]))
    d = lambda x, y, z: (z-z_(x, y))*n_(x, y)
    K.cast('side_panel', inter(lambda x, y, z: out(x, y), d, lambda x, y, z: -d(x, y, z)-2.5, k=.9), (-744, 664, 88), (-368, 928, 188), 'graphite', 'tail', h=1., tris=60000)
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


def _hs(p, q, r, inside, off=0.):
    """half space through three points, solid on the side of `inside`, moved outwards by `off`"""
    p, q, r = (np.asarray(v, float) for v in (p, q, r)); n = _unit(np.cross(q-p, r-p)); n = -n if (np.asarray(inside, float)-p)@n > 0 else n
    return half(p+n*off, n)
def _solid(P, k=0.):
    """symmetrical convex part from its right-hand corners"""
    P = np.asarray(P, float); return hull(np.r_[P, P[P[:, 2] > 0]*(1, 1, -1)], k)

# tail light and cover, measured 22.12.2026. Side profile at z = 0: silhouette frame 5; corners: tri 5/8/11/12/14 (rms 1-2 px)
LT0, LT1, LT2, LT3, LT4 = (-860.7, 921.2), (-851.7, 907.9), (-824.1, 897.2), (-819.9, 890.4), (-785.4, 855.7)   # tip, underside of the red bar, step, clear face
CV_IN = (-760., 885., 0.)                                             # a point inside the cover
CV_V1, CV_LC, CV_BE, CV_BU = (-833.5, 935.2, 45.5), (-806., 914.8, 76.3), (-726.7, 903.7, 114.1), (-738.3, 919.8, 95.9)   # visor corner, crease of the side band
CV_K1, CV_K2, CV_K4 = (-778.6, 869.5, 70.7), (-666.9, 837.2, 107.9), (-753.4, 839.3, 43.7)          # corners of the lower facet
W1 = ((-858, 921.3, 46.5), (-805, 913.5, 76), (-794.6, 894.3, 72)); W2 = ((-824, 894, 43), (-786, 857, 38), (-794.6, 894.3, 72))     # slanted outer faces of the lens
LED_POS = [(19.2, 876), (23.3, 884.7), (29, 878), (33.4, 886.8), (38.3, 880.4), (42.6, 888.5), (47.5, 881.8)]                      # z, y in the lens face (frame 14)

def lamp_sdf(part, g=0., deep=False):
    """body of the red (upper) or clear (lower) lens, grown by g: flat middle, slanted outer faces"""
    c = (-730, 885, 0)
    if part == 'red': pr = poly2d([LT0, LT1, LT2, (-818, 895.6), (-760, 890), (-760, 907.3)]); f = [_hs(*W1, c, g)]
    else: pr = poly2d([(-823, 896.6), LT3, LT4, (-783, 853.2), (-745, 846), (-745, 893)]); f = [_hs(*W2, c, g+.6), _hs((-794.6, 894.3, 72), (-784.4, 876.1, 66.8), (-760, 890, 73), c, g), _hs((-784.4, 876.1, 66.8), (-786, 857, 38), (-760, 868, 52), c, g)]
    f.append(_hs(CV_LC, CV_BE, CV_K1, CV_IN, g-4.) if deep else half((-805+g*.877, 913.5+g*.481, 0), (.877, .481, 0))); return mirror_z(inter(lambda x, y, z: pr(x, y)-g, *f, k=1.))

def cover_sdf():
    """closed outer body of the black tail cover: flat cap, slanted visor face, side band, side face with a soft fold, lower facet, box under the lamp"""
    c = CV_IN; e = np.array((-.709, -.705))*1.2; pr = poly2d([(-854.6, 926.2), np.array(LT3)+e, np.array(LT4)+e, (-782.4, 845.9), (-755.3, 834.6), (-744, 786), (-560, 786), (-560, 936.1), (-831, 936.1)])
    f = [lambda x, y, z: pr(x, y), _hs(CV_V1, CV_BE, CV_BU, c, .6), _hs(CV_LC, CV_BE, CV_K1, c, 1.), _hs(CV_BE, CV_K1, CV_K2, c, 1.), _hs(CV_K1, CV_K2, CV_K4, c, .4)]
    f += [_hs(*W1, c, 1.6), _hs(*W2, c, 1.4)]                                                                                    # rim around the lens
    return mirror_z(inter(*f, k=2.2))

_CH = np.array([(-757, 50.5)]+[(p[0], p[2]) for p in S1[1:4]]+[(-560, 95)])
def _channel(x, y, z): return vmax(*[np.abs(z)-np.interp(x, _CH[:, 0], _CH[:, 1]), -757-x, y-862])                    # opening between the lower seams S1

def cover(K):
    """black tail cover, 2.6 mm wall, open underneath and towards the seat rails; the pillion seat sits in its top"""
    o = cover_sdf(); shell_ = lambda x, y, z: np.maximum(o(x, y, z), -(o(x, y, z)+2.6)); sub = subframe_sdf()
    roof = inter(half((-854, 924.0, 0), (.19, .982, 0)), lambda x, y, z: x+770, half((0, 905, 0), (0, -1, 0)), lambda x, y, z: np.abs(z)-68)     # air gap under the visor
    c = (-730, 885, 0); zone = mirror_z(inter(half((-804, 913.9, 0), (.877, .481, 0)), _hs((-784.4, 876.1, 66.8), (-786, 857, 38), (-760, 868, 52), c, 1.), half((-854, 922.4, 0), (.16, .987, 0)), lambda x, y, z: 858-y))      # nothing in front of the lens faces
    front = lambda x, y, z: -(.752*(x+717)+.66*(y-902))                                                                                  # 10 mm under the rear edge of the graphite panel
    f = cut(shell_, lamp_sdf('red', 1.), lamp_sdf('clear', 1.), roof, zone, pillion_sdf(1.2), _channel, front, lambda x, y, z: sub(x, y, z)-1.5, k=.4)
    K.cast('cover', f, (-864, 782, -124), (-618, 946, 124), 'satin', 'tail', h=1.0, tris=30000)
    for s in (1, -1): K.bolt(f'cover.screw{"r" if s > 0 else "l"}', np.array(M(C1) if s < 0 else C1)+np.array((.39, .773, -.5*s))*2.6, (-.39, -.773, .5*s), 5, 'button', 'dark_steel', 'tail')


def tail_light(K):
    """red bar with a slanted underside, clear lower lens, LED fields left and right of a dark wedge, closed black housing"""
    G = 'stock_tailLight'; red, clr = lamp_sdf('red'), lamp_sdf('clear'); lo, hi = (-866, 850, -84), (-740, 928, 84)
    sh = lambda f, a, b, x1: (lambda x, y, z: np.maximum(np.maximum(f(x, y, z)-a, -(f(x, y, z)-b)), x-x1))                              # skin between the offsets b < a, open to the front
    K.cast('tail_light.lens_red', sh(red, 0, -2.2, -793), lo, hi, 'stop', G, h=.7, tris=9000)
    K.cast('tail_light.lens_clear', sh(clr, 0, -2.2, -776), lo, hi, 'lens', G, h=.7, tris=7000)
    # stepped silver insert behind the red bar, bright strip along the split, dark side blocks (frames 11-14)
    step = lambda x, y, z: red(x, y, z)+7.5+1.1*np.abs((y/5.2) % 1-.5)
    u = _unit((LT2[0]-LT1[0], LT2[1]-LT1[1], 0)); m = np.array([-u[1], u[0], 0]); under = box(((LT1[0]+LT2[0])/2+4, (LT1[1]+LT2[1])/2, 0)+m*4.6, (25, 1.6, 92), edge=.3, R=np.stack([u, m, (0, 0, 1.)]))      # plate above the slanted underside
    K.cast('tail_light.reflector', union(lambda x, y, z: np.maximum(np.maximum(step(x, y, z), -(step(x, y, z)+2)), np.maximum(x+792, np.abs(z)-49)), under), lo, hi, 'reflector', G, h=.7, tris=9000)
    side = lambda x, y, z: np.maximum(np.maximum(red(x, y, z)+3.2, -(red(x, y, z)+6)), 49.6-np.abs(z))
    K.cast('tail_light.side_block', side, lo, hi, 'satin', G, h=.8, tris=3000)
    n = _unit((LT4[1]-LT3[1], LT3[0]-LT4[0], 0)); t = _unit((LT4[0]-LT3[0], LT4[1]-LT3[1], 0)); n = n*np.sign(-n[0]); R = np.stack([(0, 0, 1.), t, n]); o3 = np.array((*LT3, 0.))
    at = lambda z, y, d=0.: o3+t*((y-LT3[1]-n[1]*d)/t[1])+(0, 0, z)+n*d                                                                            # point behind (d < 0) the clear face at height y
    w2 = _hs(*W2, (-730, 885, 0), 0); c2 = lambda x, y, z: vmax((x-o3[0])*n[0]+(y-o3[1])*n[1], w2(x, y, z), clr(x, y, z)-2)
    K.cast('tail_light.split', mirror_z(lambda x, y, z: vmax(np.abs(y-893.2)-1.0, c2(x, y, z)+2.6, -(c2(x, y, z)+4.6), clr(x, y, z)+.6)), lo, hi, 'reflector', G, h=.4, tris=1500)
    def field(x, y, z):                                                                                                                      # LED fields follow the face, 6 mm behind it
        d = (x-o3[0])*n[0]+(y-o3[1])*n[1]; q = poly_pad(np.abs(z), y); return np.maximum(np.maximum(q, d+6), -d-8)
    poly_pad = grid2(poly2d([(14.5, 892.4), (52, 892.4), (52, 877), (41, 871), (14, 864.5), (8, 864.5)]), (0, 90, 845, 905), .5)
    holes = [cyl(at(s*z, y, -12), at(s*z, y, 0), 2.3, r2=3.3) for z, y in LED_POS for s in (1, -1)]
    K.cast('tail_light.reflector_low', cut(field, *holes, k=.3), lo, hi, 'reflector', G, h=.45, tris=9000)
    for i, (z, y) in enumerate(LED_POS):
        for s in (1, -1):
            k = f'tail_light.cell{i}{"r" if s > 0 else "l"}'; K.lathe(k, [(3.4, -1), (3.4, 0), (0, .1)], at(z*s, y, -8.4), n, 'core', G, sides=16); K.lathe(k+'.led', [(1.3, 0), (1.1, .7), (0, .9)], at(z*s, y, -8.3), n, 'led_red', G, sides=12, fine=True)
    # silver faces behind the slanted outer parts, dark lower band, wedge in the middle
    w2b = _hs(*W2, (-730, 885, 0), -2.9)
    K.cast('tail_light.corner', mirror_z(lambda x, y, z: vmax(w2b(x, y, z), -(w2b(x, y, z)+1.4), clr(x, y, z)+.8, 46-z)), lo, hi, 'reflector', G, h=.7, tris=2500)
    band = lambda x, y, z: vmax(*[(x-o3[0])*n[0]+(y-o3[1])*n[1]+5, -((x-o3[0])*n[0]+(y-o3[1])*n[1]+7), y-np.interp(np.abs(z), [8, 14, 41, 52], [863.6, 863.6, 870, 876]), clr(x, y, z)+3])
    K.cast('tail_light.band', band, lo, hi, 'satin', G, h=.7, tris=2500)
    wedge = hull([at(-13.5, 892.2, -4), at(13.5, 892.2, -4), at(-3, 860, -4), at(3, 860, -4), at(-12, 892.2, -10), at(12, 892.2, -10), at(-2, 860, -10), at(2, 860, -10)], .4)
    K.cast('tail_light.divider', wedge, lo, hi, 'satin', G, h=.6, tris=800)
    body = union(offset(lamp_sdf('red', 0., True), -10.5), offset(lamp_sdf('clear', 0., True), -10.), k=1)
    K.cast('tail_light.housing', body, (-864, 842, -84), (-738, 926, 84), 'black', G, h=1.2, tris=6000)
    # bracket under the lamp with its two screws (frames 13 / 14)
    K.cast('tail_light.bracket', _solid([(-768, 843.5, 37), (-766, 838, 36), (-762, 833, 29), (-742, 829.5, 29), (-742, 843.5, 38)], .8), (-776, 822, -44), (-734, 850, 44), 'black', G, h=.8, tris=2500)
    for s in (1, -1): K.bolt(f'tail_light.bracket_screw{"r" if s > 0 else "l"}', (-765.2, 837.2, 18*s), (-.8, -.6, 0), 5, 'button', 'dark_steel', G)
    K.mount('tail_light_center', 'tailLight', at(0, 877), axis=n, forward=(0, 1, 0), part='tail_light.lens_clear', note='lens centre, tri frames 5/8/11/14')
    for s in (1, -1):
        K.mount(f'tail_light_mount_{"right" if s > 0 else "left"}', 'tailLight', (-757, 872, 40*s), axis=(1, 0, 0), part='tail_light.housing', size='M5',
                note='estimated: housing screws behind the cover, not visible')


# under-tray: lower face in the side view (screws and seams S1 / S2), pocket and dome measured in frames 10-12 (22.12.2026)
TR_LOW = [(-661.5, 797.5), (-650.8, 793), (-615.2, 783), (-588.8, 770.6), (-563.5, 755.2), (-538.7, 736), (-510.6, 716.5), (-486, 695.5), (-470.4, 681), (-445.8, 660.6), (-424, 645.5)]
TR_W = ([-662, -642.3, -602.4, -567.6, -534.2, -501.4, -470, -445, -424], [54, 74.5, 80.5, 91.5, 102.5, 116, 119, 116, 104])
TR_POCKET = ([-562, -519, -437, -420], [63, 67, 76.5, 78])                         # half width of the pocket over x
def tray_sdf():
    """inner fender: solid side rails, a 9 mm deep pocket between them that runs out at the front, flat dome above the tyre"""
    low = spline(np.array(TR_LOW), 5); t = np.gradient(low, axis=0); n = np.stack([-t[:, 1], t[:, 0]], 1); n /= np.linalg.norm(n, axis=1)[:, None]; pr = grid2(poly2d(np.r_[low, (low+n*14)[::-1]]), (-690, -400, 620, 830), 1.)
    top = lambda x, d: np.interp(x, low[:, 0], low[:, 1]+d*np.interp(low[:, 0], [-562, -445, -426], [1, 1, .15])*np.hypot(1, t[:, 1]/t[:, 0]))
    drop = lambda x, z: 8*np.clip((np.abs(z)-64)/16, 0, 1)*np.clip((x+640)/50, 0, 1)*np.clip((-452-x)/30, 0, 1)       # the outer edge of the rails hangs lower (screw seats)
    body = lambda x, y, z: _smaxk(pr(x, y+drop(x, z))*.92, np.abs(z)-np.interp(x, *TR_W), 5.)
    pocket = lambda x, y, z: _smaxk(_smaxk((y-top(x, 9.))*.74, (np.abs(z)-np.interp(x, *TR_POCKET))*.98, 5.), (-560.5-x)*.8+(np.abs(z)/40)**2*.6, 5.)
    c = np.array((-470, 689.5, 4)); u = _unit((.77, -.64, 0)); m = np.array([-u[1], u[0], 0]); R = np.stack([u, m, (0, 0, 1.)]); dome = ellipsoid(c+m*2, (25, 7.5, 50), R)
    lip = [box((-436, 657.5, 59.5*q), (9, 14, 25), edge=2.) for q in (1, -1)]
    return cut(union(cut(body, pocket, k=1.5), dome, k=3.), *lip, k=.8)

def under_tray(K):
    """inner fender / under-tray between the seams S1, from the arm of the plate holder to the front tabs"""
    f, sub = tray_sdf(), subframe_sdf(); K.cast('under_tray', cut(f, lambda x, y, z: sub(x, y, z)-1.5), (-668, 634, -126), (-410, 818, 126), 'trim', 'tail', h=1.3, tris=22000)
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
# two bolts that hold the seat support on each rail (tri 2,5,8,11, .5 / 1.1 px)
SEAT_BOLT_A, SEAT_BOLT_B = (-273.2, 735.4, 98.2), (-215.4, 717.0, 99.1)

def rider_base(K):
    """pan of the rider seat: closes the cover underneath (3 mm visible), rests on a flat bracket that is screwed to each rail with two bolts"""
    lx, ly = _smooth_table(RS_LOW, 2., 9.); fx, fw = _smooth_table(RS_FLANK, 2., 9.)[:2]; G = 'stock_seat'; B = []
    for x in np.arange(-528, -171, 8.):
        y, z = np.interp(x, lx, ly), np.interp(x, fx, fw)-9; B.append([(x, y+4, -z), (x, y-2.2, -z+3), (x, y-2.2, -z/2), (x, y-2.2, 0), (x, y-2.2, z/2), (x, y-2.2, z-3), (x, y+4, z)])
    B = clear_subframe(np.array(B, float), (0, -1, 0), 3, fixed=(0, 1, 0)); gridobj(K, 'rider_seat.base', B, 'trim', G, (0, -1, 0), thick=2.5)
    # stiffening boxes under the pan: they close the view through everywhere but at the two windows seen in frames 5 / 23 (x -345..-300 and -245..-205)
    for i, (x0, x1) in enumerate(((-470, -313), (-266, -202))):
        xm = (x0+x1)/2; ym = float(np.interp(xm, lx, ly)); sl = float(np.interp(x1, lx, ly)-np.interp(x0, lx, ly))/(x1-x0); u0 = _unit((1, sl, 0)); n0 = np.array([-u0[1], u0[0], 0])
        K.cast(f'rider_seat.rib{i}', box((xm, ym-13, 0), ((x1-x0)/u0[0], 24, 136), edge=4, R=np.stack([u0, n0, (0, 0, 1.)])), (x0-25, ym-60, -72), (x1+25, ym+40, 72), 'trim', G, h=1.5, tris=1500)
    A0, B0 = np.array(SEAT_BOLT_A), np.array(SEAT_BOLT_B); u = _unit(B0-A0); n = _unit(np.cross((0, 0, 1), u)); n = n*np.sign(n[1])
    for sg, t in ((1, 'R'), (-1, 'L')):
        m = np.array([1, 1, sg]); a, b = (A0-n*5.5)*m, (B0-n*5.5)*m; o = (a+b)/2; L = np.linalg.norm(b-a); v = np.array([0, 0, 1.])
        P = round_poly([(-L/2-9, -9), (L/2+9, -9), (L/2+9, 9), (-L/2-9, 9)], 5); K.plate(f'rider_seat.bracket_{t}', [P], -1.5, 1.5, 'satin', G, plane=(o, u, v), bevel=.5)
        for i, p in enumerate((a, b)): K.bolt(f'rider_seat.bolt_{t}{i}', p+n*1.5, n, 6, 'flange', 'steel', G); K.rod(f'rider_seat.spacer_{t}{i}', p-n*1.5, p-n*4.5, 7, 'rubber', G, sides=20)
        K.cast(f'rider_seat.damper_{t}', box(o+n*7.2, (L*.62, 11.4, 11), edge=2.5, R=np.stack([u, n, np.cross(u, n)])), o-(40, 40, 40), o+(40, 40, 40), 'rubber', G, h=.8, tris=1200, fine=True)

# crown: silhouette frame 5. flank: x, half width at the lower edge, lean to the ridge, rounding between top and flank. Half width: seat line in the notch (traces),
# frames 2/5/8 crossed with 11 (+-6 mm) behind it; lean from the contours in 11 / 17; rounding by eye (large hump behind the tank, tighter towards the rear)
RS_CROWN = [(-541, 870.5), (-500, 869.5), (-488, 870), (-478, 871.4), (-449, 860.3), (-419, 851.3), (-390, 844.8), (-360, 839.2), (-331, 835.2), (-301, 831.9), (-272, 829.5), (-242, 827.6), (-209, 827.2), (-164, 827.3), (-150, 823), (-138, 820), (-124, 818), (-100, 814), (-46, 790)]
RS_FLANK = [(-541, 150, 6, 14), (-500, 156, 12, 16), (-455, 156, 22, 22), (-415, 151.5, 26, 27), (-389, 146.5, 27, 31), (-362, 141, 27, 35), (-336, 135, 26, 39), (-310, 129, 25, 43), (-283, 122.5, 23, 47), (-257, 116.5, 20, 51), (-231, 111, 17, 55),
            (-205, 106, 14, 58), (-185, 103, 12, 60), (-164, 101, 9, 60), (-150, 100.5, 5, 45), (-138, 101.5, 2, 25), (-124, 104, 0, 12), (-110, 107.5, 0, 8), (-97, 112.5, 0, 8), (-83, 118.5, 0, 8), (-69, 124.5, 0, 8), (-57, 129.5, 0, 8), (-46, 132.5, 0, 8)]
RS_LOW = [(-541, 836), (-480, 800), (-455, 772), (-442, 764.6), (-415, 762.6), (-389, 762.8), (-362, 762.1), (-336, 759.3), (-310, 755.4), (-283, 750.5), (-257, 744.8), (-231, 737.6), (-205, 729.0), (-185, 721.2), (-172, 716.4)]
def _smooth_table(T, step=4., sigma=14.):
    T = np.array(T, float); x = np.arange(T[0, 0], T[-1, 0]+step, step); g = np.exp(-.5*(np.arange(-40, 41)*step/sigma)**2); g /= g.sum(); out = [x]
    for i in range(1, T.shape[1]):
        a = (T[1, i]-T[0, i])/(T[1, 0]-T[0, 0]); b = (T[-1, i]-T[-2, i])/(T[-1, 0]-T[-2, 0]); e = np.arange(1, 41)*step
        y = np.r_[(T[0, i]-a*e)[::-1], np.interp(x, T[:, 0], T[:, i]), T[-1, i]+b*e]; out.append(np.convolve(y, g, 'valid'))
    return out
def _smaxk(a, b, k): h = np.clip(.5+.5*(a-b)/k, 0, 1); return b*(1-h)+a*h+k*h*(1-h)              # k may vary over the points

def rider_sdf():
    """one-piece cover without seams (detail photos): crown and flank with a wide rounding, cut to the side view outline (lower edge, notch of the tank)"""
    cx, cy = _smooth_table(RS_CROWN, 2., 6.); fx, fw, fl, fk = _smooth_table(RS_FLANK, 2., 9.); lx, ly = _smooth_table(RS_LOW, 2., 9.); box2 = (-560, -20, 690, 910); b = lx < -170
    out = np.concatenate([[(-541, 905), (-168.5, 905), (-168.5, 829)], spline(SEAT_LINE, 4)[:, :2], np.c_[lx[b], ly[b]][::-1]]); pad = grid2(poly2d(out), box2, 1.5)
    def body(x, y, z):
        c, w0, ln, k, yl = np.interp(x, cx, cy), np.interp(x, fx, fw), np.interp(x, fx, fl), np.interp(x, fx, fk), np.interp(x, lx, ly); s = (y-yl)/np.maximum(c-yl, 20); q = np.clip(s, 0, 1); az = np.abs(z)
        w = w0-ln*np.clip(s, -.2, 1.3)-3.2*np.clip((-x-190)/60, 0, 1)*np.clip((x+470)/60, 0, 1)*6.75*q*q*(1-q)+np.clip((x+215)/50, 0, 1)*1.6*4*q*(1-q)      # shallow groove below the ridge
        f = _smaxk((y-c+4.5*(az/w)**2)*.99, (az-w)*np.where(x < -170, .95, .93), k)
        return np.maximum(_smaxk(f, pad(x, y), np.where(x < -170, 9, 5.5)), np.where(x > -118, 64-az, -60.))         # open towards the core of the tank
    return body

# pillion seat, measured 22.12.2026: crown (frame 5), half width at the side crease (tri 5/35), slope of the shoulders (strap line, tri 2/5/35 .4 px), bottom = seat line P1-P8
PS_CROWN = [(-815, 951), (-793, 952), (-760, 947), (-730, 943), (-671, 938), (-612, 934), (-572, 932.5), (-538, 930.5), (-480, 930)]
PS_SIDE = [(-815, 54), (-800, 66), (-784, 73.5), (-750, 82), (-713, 93), (-677, 102), (-641, 110), (-605, 118), (-569, 125.5), (-552, 128.5), (-544, 127.5), (-533, 118), (-520, 106), (-506, 95), (-495, 91), (-480, 89)]
PS_SLOPE = [(-815, .10), (-784, .125), (-750, .165), (-713, .19), (-677, .21), (-641, .225), (-605, .245), (-569, .27), (-540, .28), (-521, .31), (-510, .4), (-500, .48), (-480, .5)]
PS_LOW = [(-815, 927), (-790, 924), (-760, 922), (-730, 917.5), (-690, 909), (-650, 900.5), (-610, 892), (-575, 885), (-545, 879), (-520, 873), (-487, 868.5), (-470, 867)]
NOSE_N, NOSE_D = np.array([.797, .604, 0]), 141.7                        # front plane of the nose: silhouette frame 5 (-527, 930) -> (-483, 872)
STRAP = (-566.0, -541.0)

def pillion_sdf(grow=0.):
    """pillion seat as cut faces with rounded edges: flat crown, sloping shoulders, side band, tapered cheeks, slanted front"""
    cx, cy = _smooth_table(PS_CROWN, 2., 8.); wx, wz = _smooth_table(PS_SIDE, 2., 4.); sx, ss = _smooth_table(PS_SLOPE, 2., 6.); lx, ly = _smooth_table(PS_LOW, 2., 6.)
    def f(x, y, z):
        az = np.abs(z); m = np.interp(x, sx, ss); top = (y-np.interp(x, cx, cy)+m*(np.sqrt(az*az+400)-20))/np.sqrt(1+m*m)-grow
        side = (az-np.interp(x, wx, wz)-.06*(y-900))*np.where(x > -545, .84, .97)-grow
        g = _smaxk(top, side, 7.); g = _smaxk(g, x*NOSE_N[0]+y*NOSE_N[1]-NOSE_D-grow, 7.); g = _smaxk(g, -791.5-x-grow, 5.)
        return _smaxk(g, np.interp(x, lx, ly)-y-grow, 6.)
    return f

def pillion(K):
    G = 'stock_passengerSeat'; lk = np.array(LOCK); f = pillion_sdf()
    # lock pocket: round hole along the horizontal key axis, runs out downwards along the slanted front (frames 2 / 35)
    pocket = union(cyl(lk-(3, 0, 0), lk+(60, 0, 0), 12.4, edge=1), capsule(lk+(10, -3, 0), (-470, 862, 0), 12.0), k=4)
    K.cast('pillion_seat', cut(f, pocket, k=1.6), (-818, 860, -136), (-466, 958, 136), 'saddle', G, h=1.2, tris=26000)
    lx, ly = _smooth_table(PS_LOW, 2., 6.); wx, wz = _smooth_table(PS_SIDE, 2., 4.); B = []
    for x in np.arange(-784, -497, 8.):
        y, z = np.interp(x, lx, ly), np.interp(x, wx, wz)-7; B.append([(x, y+4, -z), (x, y-2, -z+3), (x, y-2, -z/2), (x, y-2, 0), (x, y-2, z/2), (x, y-2, z-3), (x, y+4, z)])
    gridobj(K, 'pillion_seat.base', clear_subframe(np.array(B, float), (0, -1, 0), 3, fixed=(0, 1, 0)), 'trim', G, (0, -1, 0), thick=2.5)
    # strap: 25 mm wide, 2.2 mm proud, double row of stitches along both edges (detail photos)
    band = inter(pillion_sdf(2.2), lambda x, y, z: np.abs(x-(STRAP[0]+STRAP[1])/2)-(STRAP[1]-STRAP[0])/2, k=.7)
    K.cast('pillion_seat.strap', cut(band, pillion_sdf(-.6)), (-570, 868, -136), (-537, 942, 136), 'saddle', G, h=.7, tris=9000)
    t = np.linspace(-1, 1, 121); g = pillion_sdf(2.2)
    for i, x in enumerate((STRAP[0]+3.2, STRAP[1]-3.2)):
        c = np.array([x, 890., 0]); th = t*np.radians(82); d = np.stack([0*th, np.cos(th), np.sin(th)], 1); r = np.linspace(0, 180, 721); P = []
        for q in d:
            v = g(*(c+q*r[:, None]).T); j = np.where(v > 0)[0][0]; P.append(c+q*(r[j-1]+(r[j]-r[j-1])*(-v[j-1])/(v[j]-v[j-1])))
        P = np.array(P); e = .5; N = np.stack([g(P[:, 0]+e*(k == 0), P[:, 1]+e*(k == 1), P[:, 2]+e*(k == 2))-g(P[:, 0]-e*(k == 0), P[:, 1]-e*(k == 1), P[:, 2]-e*(k == 2)) for k in range(3)], 1); N /= np.linalg.norm(N, axis=1)[:, None]
        V, F = stitches(P, N, np.tile([1., 0, 0], (len(P), 1)), 0, pitch=4.6, length=3.2, wid=.7, hgt=.4); K.add(f'pillion_seat.stitch_{i}', V, F, 'stitch', G, angle=20, fine=True)
    # lock: black ring, bright face with key slot
    K.lathe('pillion_seat.lock_recess', [(8.4, -3), (11.6, -3), (11.6, -1), (9.2, .4), (8.4, .2)], lk, (1, 0, 0), 'black', G, sides=40, closed=True)
    K.lathe('pillion_seat.lock', [(0, 0), (6.6, 0), (8.2, -.8), (8.2, -4), (0, -4)], lk, (1, 0, 0), 'alloy', G, sides=40)
    K.cast('pillion_seat.keyway', box(lk+(.05, 0, 0), (.5, 7.5, 1.7), edge=.2), lk-(3, 7, 4), lk+(3, 7, 4), 'black', G, h=.25, tris=200, fine=True)
    K.mount('pillion_seat_center', 'seatCover', (-680, 939, 0), axis=(0, 1, 0), part='pillion_seat', note='crown from silhouette frame 5')
    K.mount('pillion_seat_lock', 'seatCover', LOCK, axis=(1, 0, 0), part='pillion_seat.lock', note='key cylinder face, tri frames 2/35')

def seats(K):
    ytop = lambda x, T: np.interp(x, [p[0] for p in T], [p[1] for p in T])
    rider_base(K); K.cast('rider_seat', cut(rider_sdf(), pillion_sdf(1.), k=1.2), (-545, 700, -170), (-36, 884, 170), 'saddle', 'stock_seat', h=1.6, tris=30000)
    pillion(K)
    K.mount('rider_seat_center', 'seat', (-310, ytop(-310, RIDER_TOP), 0), axis=(0, 1, 0), part='rider_seat',
            note='seat crown from silhouette frame 5; seat height 826-828 mm (official 825)')
    K.mount('rider_seat_front_hook', 'seat', (-175.6, 717, 0), axis=(1, 0, 0), part='rider_seat.base', note='estimated: tongue at the front edge of the seat pan, not visible')
    K.mount('pillion_seat_rear_hook', 'seatCover', (-790, 918, 0), axis=(1, 0, 0), part='pillion_seat', note='estimated: hook under the seat rear')


# ---------------------------------------------------------------------------------------------------------------
def _tab(xs, ys):
    xs, ys = np.asarray(xs, float), np.asarray(ys, float); o = np.argsort(xs); return lambda x: np.interp(x, xs[o], ys[o])
def _smax(a, b, k): return -_smin(-a, -b, 2*k)
def _smin(a, b, k):
    h = np.maximum(k-np.abs(a-b), 0)/k; return np.minimum(a, b)-h*h*k*.25

STAY_BOLTS = [(-672, 797.2, 26.0), (-735, 793.2, 30.0)]
# plate holder, measured 22.12.2026: side view from the silhouettes of frame 5 (z = 0 / 45 / 90), widths from frame 14, corners tri 5/8/11/13/14.
# Parts of the moulding: arm out of the under-tray, faceted housing with the signal bosses, two skirts, two fins, lamp cap behind the seam, reflector box, panel.
ARM = [(-905, 807, 18), (-900, 801, 45), (-900, 789, 45), (-765, 828.5, 18), (-765, 822.5, 46), (-758, 829, 48.5), (-715, 834, 49.5), (-664, 812, 51.5), (-664, 798, 51.5), (-744, 792.8, 45)]
FIN = [(-744, 794.5, 43), (-764.3, 779.3, 76), (-835, 778.5, 71), (-872, 790, 43)]
HOUSE = [(-1003.4, 811.5, 12.3), (-1003.4, 801.5, 24), (-1003.4, 796, 43.5), (-1003.4, 783, 47.5), (-1003.4, 767, 50), (-966, 812, 12), (-949, 806.8, 14), (-903, 808.3, 10), (-891, 805, 32), (-870, 797, 41), (-955, 799, 47), (-955, 790, 56), (-955, 764, 68), (-905, 763, 68), (-845, 776, 52), (-845, 783, 45)]
# skirt: plan outline (x, z), height of the top face and of the lower edge over x (traces 5/8/11, frame 14: top face hidden behind its rear edge)
SK_PLAN = [(-985, 40), (-985, 79), (-951, 98), (-914, 104), (-888, 104), (-862, 101.5), (-850, 95), (-838, 87), (-825.5, 72), (-826.5, 55), (-840, 40)]
SK_TOP = ([-1000, -950, -905, -880, -862, -838, -826], [766.5, 764.5, 763.5, 766.5, 771.5, 778.6, 779.4]); SK_LOW = ([-1000, -949, -927, -914, -888, -862, -838, -826], [735, 742.4, 750.8, 754.3, 761.0, 767.6, 773.8, 776.2])
WING_R = [(-1009, 766.5, 51.5), (-1009, 721.5, 52.3), (-987.4, 706.2, 61.5), (-968.6, 723, 84), (-949.5, 741.5, 109.6), (-950, 764.5, 97.5), (-985, 766.5, 78), (-985, 707, 48), (-945, 765, 44), (-955, 735, 44)]
CAP_SIDE = [(-1004.6, 810.7), (-1052.2, 804.5), (-1062.5, 796.3), (-1066.1, 789.3), (-1066.2, 781.5), (-1004.6, 781.5)]
BAR_SEC = [(-1016.6, 707), (-1028.4, 685), (-1005, 667.6), (-999.2, 671.8), (-983, 695.2)]                       # cross-section of the slotted bar (frame 5, z = 90)
BAR_V = _unit((-11.8, -22, 0)); BAR_N = np.array([BAR_V[1], -BAR_V[0], 0])                                        # down the rear face, outward normal of the rear face
FLAP_R = [(-1016, 706), (-1027.1, 680.5), (-1033.4, 656.8), (-1038.3, 643.4), (-1041.5, 631.5), (-1046.4, 613.7), (-1051.3, 601.7), (-1057.5, 594.2), (-1066.2, 585.1)]
FLAP_F = [(-1057.9, 587.8), (-1047.1, 595.2), (-1037.8, 606.2), (-1026.9, 624.1), (-1013.1, 646.4), (-999.3, 667.2), (-987.5, 679), (-984, 700)]

def holder_sdf():
    a, h, wr = _solid(ARM), _solid(HOUSE), hull(WING_R); pl = grid2(poly2d(round_poly(SK_PLAN, [0, 6, 8, 12, 12, 12, 12, 10, 5, 3, 0])), (-1010, -800, 20, 130), .8)
    f = np.array(FIN, float); nf = _unit(np.cross(f[1]-f[0], f[3]-f[0])); nf = nf*np.sign(nf[1]); fin = hull(np.r_[f+nf*1.3, f-nf*1.3])
    # skirts: 3.5 mm top wall and a flange down to the measured lower edge, hollow from below; the rear face has a shallow pocket that leaves the flange along its edge
    top, low = (lambda x: np.interp(x, *SK_TOP)), (lambda x: np.interp(x, *SK_LOW)); out = lambda x, y, z: pl(x, z-.58*np.clip(top(x)-y, 0, 30)*np.clip((-900-x)/45, 0, 1))
    wf = lambda x, y, z: _smaxk(_smaxk((y-top(x))*.96, out(x, y, z), 2.2), (low(x)-y)*.94, 1.2); dig = lambda x, y, z: vmax(*[out(x, y, z)+3.2, y-top(x)+3.6, -952-x])
    p = np.array([(-1003, 761, 58), (-962, 759.5, 92), (-958, 744, 101), (-985, 718, 68), (-1002, 727, 58)], float); e = _unit((.62, .25, -.74)); pocket = hull(np.r_[p+e*4.5, p-e*30])
    wing = union(cut(wf, dig, k=.5), cut(wr, pocket, k=.8), k=1.)
    boss = cyl((-956, 775.5, 48), (-961, 773, 73.5), 17, r2=12.8, edge=1.5)
    side = union(wing, fin, k=1.5); one = union(a, h, mirror_z(union(side, boss, k=3.)), k=2.2)
    box_ = box((-998.5, 744.3, 0), (29, 45.5, 104), edge=2.2); panel = _solid([(-1009.5, 722.5, 52.5), (-1016.6, 705.5, 33.5), (-984, 722.5, 50), (-992, 705.5, 33)], .5)
    refl = box((-1013, 742.8, 0), (9, 32, 87), edge=1)
    return cut(union(one, box_, panel, k=1.), refl, k=.6)

def cap_sdf():
    """rear cap over the plate lamp: raised middle, lower shoulders, side chamfers, projecting lip, hollow and open downwards"""
    sd = poly2d(CAP_SIDE); hz = prism([(-15.6, 801), (-13.7, 812), (13.7, 812), (15.6, 801), (16, 780), (-16, 780)], 990, 1090, plane=((0, 0, 0), (0, 0, 1), (0, 1, 0)))
    zy = prism([(-45.2, 783.2), (-42.6, 796), (-20, 801.8), (20, 801.8), (42.6, 796), (45.2, 783.2), (46, 779), (-46, 779)], 990, 1090, plane=((0, 0, 0), (0, 0, 1), (0, 1, 0)))
    plan = prism(round_poly([(-1067, -23), (-1067, 23), (-1050, 40), (-1036, 46.5), (-1004.6, 47.5), (-1004.6, -47.5), (-1036, -46.5), (-1050, -40)], 5), 700, 900, plane=((0, 0, 0), (1, 0, 0), (0, 0, 1)))
    P2 = lambda x, y, z: plan(x, -y, z)
    hump = inter(lambda x, y, z: sd(x, y), hz, k=1.2); low = inter(lambda x, y, z: sd(x, y), zy, lambda x, y, z: (x*-.6+y*.8)-(1060*.6+787.5*.8), k=1.2)
    body = inter(union(hump, low, k=1.), P2, k=1.5); lip = inter(offset(P2, 2.2), lambda x, y, z: np.abs(y-778.3)-3.0, lambda x, y, z: x+1004.6, k=.8); full = union(body, lip, k=.8)
    inner = inter(offset(full, -2.6), lambda x, y, z: x+1007, lambda x, y, z: 770-y)
    return cut(full, inner, inter(offset(P2, -2.8), lambda x, y, z: np.abs(y-776)-7, lambda x, y, z: x+1007), k=.4)

def flap_sdf():
    pr = poly2d(np.r_[FLAP_R, FLAP_F]); wy = lambda y: np.interp(y, [583, 590, 597, 668, 706], [16.5, 22, 25.5, 47.5, 50.])
    rx = np.array(FLAP_R)[::-1]; iw = lambda y: np.interp(y, [598, 604, 677, 706], [8, 14.5, 31, 33]); xr = lambda y: np.interp(y, rx[:, 1], rx[:, 0])
    f = lambda x, y, z: _edge(pr(x, y), (np.abs(z)-wy(y))*.95, 1.6)
    recess = lambda x, y, z: vmax(*[(x-xr(y)-5.2)*.96, (np.abs(z)-iw(y)+.55*(x-xr(y)))*.85, 599-y, y-703])
    hollow = inter(offset(f, -3.2), lambda x, y, z: xr(y)+9-x); open_ = lambda x, y, z: vmax(*[np.abs(z)-wy(y)+4, xr(y)+10-x, y-697, 612-y])     # open towards the wheel
    win = lambda x, y, z: _winp(z, y)
    clip = _solid([(-1032, 645, 8), (-1047.5, 644, 7), (-1050, 639.5, 7), (-1045, 628.5, 8), (-1032, 628.5, 8)], .6)
    return union(cut(f, recess, hollow, open_, win, k=.8), clip, k=.6)
_winp = poly2d(round_poly([(-14, 643), (14, 643), (15, 667.5), (-15, 667.5)], [2, 2, 4.5, 4.5]))

def bar_sdf():
    """slotted bar: sheared block with round ends; the holes go through at the measured slot centres"""
    sec = poly2d(BAR_SEC); o = np.array((-1016.6, 707, 0.)); d = -BAR_N                                              # depth direction into the bar
    pl = poly2d(round_poly([(0, -96.4), (35, -96.4), (35, 96.4), (0, 96.4)], [13, 16.5, 16.5, 13])); f = lambda x, y, z: _edge(sec(x, y), pl((x-o[0])*d[0]+(y-o[1])*d[1], z), 1.4)
    v = lambda x, y: (x-o[0])*BAR_V[0]+(y-o[1])*BAR_V[1]; depth = lambda x, y: (x-o[0])*d[0]+(y-o[1])*d[1]; vc = 14.4                # slot centres (x -1023.5, y 694.2)
    g = lambda pts, r, h: (lambda x, y, z, p=poly2d(round_poly(pts, r)): np.maximum(p(np.abs(z), v(x, y)), depth(x, y)-h))
    r1, h1, h2 = g([(38.5, vc-4.4), (80, vc-4.4), (80, vc+4.4), (38.5, vc+4.4)], 1.2, 1.6), g([(41.3, vc-3.2), (47.9, vc-3.2), (47.9, vc+3.2), (41.3, vc+3.2)], 3.1, 60), g([(56.2, vc-3.1), (65.2, vc-3.1), (65.2, vc+3.1), (56.2, vc+3.1)], 3.0, 60)
    return cut(f, r1, h1, h2, k=.5)


def plate_holder(K):
    G = 'stock_plate'
    K.cast('holder', holder_sdf(), (-1024, 698, -118), (-656, 846, 118), 'plastic', G, h=1.1, tris=42000)
    K.cast('holder.cap', cap_sdf(), (-1078, 766, -54), (-1000, 818, 54), 'plastic', G, h=.8, tris=14000)
    for i, p in enumerate(STAY_BOLTS):
        for s in (1, -1): K.bolt(f'holder.bolt{i}{"r" if s > 0 else "l"}', (p[0], p[1], p[2]*s), (0, -1, 0), 6, 'flange', 'dark_steel', G)
    # red reflex reflector (REF_* tri rms < .2): 84 x 29 mm, black frame
    zr = REF_TR[2]; yr0, yr1 = REF_BR[1], REF_TR[1]
    K.plate('reflex', round_poly([(-zr, yr0), (zr, yr0), (zr, yr1), (-zr, yr1)], 2.5), 0, 5.5, 'reflex', G, plane=((-1010.5, 0, 0), (0, 0, -1), (0, 1, 0)), bevel=.6)
    # plate lamp in the cap, shines down onto the plate (est., only the dark gap under the lip is visible)
    K.plate('license_lamp', round_poly([(-18, -5), (18, -5), (18, 5), (-18, 5)], 3), 0, 3, 'lens', G, plane=((-1030, 776, 0), (0, 0, 1), (1, 0, 0)), bevel=.8)
    K.plate('license_lamp.led', round_poly([(-12, -2.5), (12, -2.5), (12, 2.5), (-12, 2.5)], 1), 0, 1, 'led', G, plane=((-1030, 779.5, 0), (0, 0, 1), (1, 0, 0)), bevel=.3, fine=True)
    K.cast('license_lamp.housing', box((-1030, 784.5, 0), (18, 8, 46), edge=1.5), (-1045, 775, -28), (-1015, 795, 28), 'black', G, h=.8, tris=900)
    fl = flap_sdf(); bar = bar_sdf()
    K.cast('splash_flap', fl, (-1072, 578, -56), (-978, 712, 56), 'trim', G, h=.8, tris=16000)
    K.cast('plate_bar', cut(bar, lambda x, y, z: np.abs(z)-np.interp(y, [583, 590, 597, 668, 706], [16.5, 22, 25.5, 47.5, 50.])-.2), (-1036, 660, -100), (-976, 714, 100), 'plastic', G, h=.8, tris=14000)
    # blank Swiss motorcycle plate 180 x 140 mm, optional, hidden by default (Yamaha frames show none): lies on the rear face of the slotted bar
    o = np.array((-1023.6, 694., 0.)); up = -BAR_V; pb = o+BAR_V*129+BAR_N*.3
    ob = K.plate('plate_blank', round_poly([(-90, 0), (90, 0), (90, 140), (-90, 140)], 5), 0, 1.2, 'white', 'tail', plane=(pb, (0, 0, -1), up), bevel=.4)
    if ob is not None: ob['optional'] = True; ob.hide_render = True; ob.hide_viewport = True
    K.mount('plate_center', 'plate', o+BAR_V*59+BAR_N*.3, axis=BAR_N, forward=up, part='plate_bar', tol=75, note='centre of a 180x140 plate on the rear face of the slotted bar (est.)')
    for s, nm in ((1, 'right'), (-1, 'left')):
        for zc, kind in ((SLOT_I[2], 'inner'), (SLOT_O[2], 'outer')):
            K.mount(f'plate_slot_{kind}_{nm}', 'plate', (-1023.5, 694.2, zc*s), axis=BAR_N, part='plate_bar', size='M6', note='slot centre tri 11/14')
        for i, p in enumerate(STAY_BOLTS):
            K.mount(f'plate_holder_bolt{i}_{nm}', 'plate', (p[0], p[1], p[2]*s), axis=(0, -1, 0), part='holder', size='M6', note='estimated: arm screwed up into the under-tray, screws hidden')


def rear_signals(K):
    from signals import signal
    G = 'stock_rearSignal'; c = np.array(SIG_C); root = np.array((-961.0, 773.0, 73.5)); d = _unit(c-root)                       # lens centre tri 8/11/13/14; axis swept 9 degrees forward
    for s, nm in ((1, 'r'), (-1, 'l')):
        m = np.array([1, 1, s]); ax = signal(K, lambda q: f'signal_{nm}.{q}', (c-d*35)*m, (c+d*35)*m, (-1, 0, 0), G); r0 = root*m
        K.lathe(f'signal_{nm}.stalk', [(0, -1), (11.4, -1), (11.8, 0), (11.8, 3.2), (10.6, 4.4), (7.4, 5.4), (5.6, 7.5), (5.1, 12), (5.0, 26), (4.2, 28.6), (0, 28.6)], r0, ax, 'hose', G, sides=32)
        K.rod(f'signal_{nm}.nut', r0-ax*15, r0-ax*.8, 8.5, 'dark_steel', G, sides=6, fine=True)
        K.mount(f'rear_signal_{"right" if s > 0 else "left"}', 'rearSignal', r0, axis=ax, forward=(1, 0, 0), part=f'signal_{nm}.stalk', size='M10 (est.)', note='rubber flange on the boss of the plate holder; lens centre tri rms 1.1 px')


def wiring(K):
    """loom from the tail light over the arm and the tray to the subframe (est.); the leads of the signals and of the plate lamp run inside the closed housing and are not modelled"""
    K.hose('wire.tail', [(-768, 872, 8), (-745, 851, 14), (-705, 842, 18), (-660, 824, 20), (-620, 806, 20), (-580, 786, 22), (-520, 752, 30), (-470, 717, 40)], 3.2, 'hose', 'tail', sides=12)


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
