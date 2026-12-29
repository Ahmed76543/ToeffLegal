"""Implicit modelling for cast and forged parts (numpy only, runs inside Blender).

A shape is a function f(x,y,z) -> signed distance in mm (negative inside). Inputs broadcast: the mesher
passes open grids, so keep to numpy ufuncs and never index or reshape the arguments.
Coordinates are the bike frame in mm: x forward, y up, z rider's right.

    from sdf import *
    body = union(prism(round_poly(pts, 12), z0, z1, edge=4, draft=2), cyl(a, b, 30, edge=3), k=8)   # k = fillet radius
    body = cut(body, cyl(a, b, 12), k=1.5)
    verts, faces, normals = mesh(body, lo, hi, h=1.0)
"""
import numpy as np
F = np.float32
def _v(p): return np.asarray(p, float)
def _unit(a): a = _v(a); return a/np.linalg.norm(a)
def _len(*c):
    s = c[0]*c[0]
    for a in c[1:]: s = s + a*a
    return np.sqrt(s)
def frame(n, up=(0, 1, 0)):
    """orthonormal u,v,n with v as close to `up` as possible"""
    n = _unit(n); up = _v(up)
    if abs(n@_unit(up)) > .98: up = _v((1, 0, 0))
    u = _unit(np.cross(up, n)); return u, np.cross(n, u), n

# ---- booleans. k is the blend (fillet) radius in mm ---------------------------------------------------
def _smin(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.maximum(k-np.abs(a-b), 0)/k
    return np.minimum(a, b)-h*h*k*.25
def union(*fs, k=0):
    def f(x, y, z):
        d = fs[0](x, y, z)
        for g in fs[1:]: d = _smin(d, g(x, y, z), k*2)
        return d
    return f
def inter(*fs, k=0):
    def f(x, y, z):
        d = -fs[0](x, y, z)
        for g in fs[1:]: d = _smin(d, -g(x, y, z), k*2)
        return -d
    return f
def cut(a, *bs, k=0):
    def f(x, y, z):
        d = -a(x, y, z)
        for g in bs: d = _smin(d, g(x, y, z), k*2)
        return -d
    return f
def offset(a, r): return lambda x, y, z: a(x, y, z)-r
def shell(a, t):
    """hollow: keep the outer skin with wall thickness t"""
    def f(x, y, z): d = a(x, y, z); return np.maximum(d, -(d+t))
    return f
def mirror_z(a): return lambda x, y, z: a(x, y, np.abs(z))          # model the right side, get both
def move(a, p): p = _v(p); return lambda x, y, z: a(x-p[0], y-p[1], z-p[2])
def rot(a, centre, axis, deg):
    """rotate shape a by deg about an axis through centre"""
    k = _unit(axis); t = np.deg2rad(-deg); c, s = np.cos(t), np.sin(t)
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); R = np.eye(3)+s*K+(1-c)*K@K; q = _v(centre)
    def f(x, y, z):
        X, Y, Z = x-q[0], y-q[1], z-q[2]
        return a(R[0, 0]*X+R[0, 1]*Y+R[0, 2]*Z+q[0], R[1, 0]*X+R[1, 1]*Y+R[1, 2]*Z+q[1], R[2, 0]*X+R[2, 1]*Y+R[2, 2]*Z+q[2])
    return f
def polar(a, centre, axis, n, start=0):
    """repeat a shape n times about an axis. Model ONE instance, centred on the angle `start` measured from the
    reference direction frame(axis)[0] towards frame(axis)[1]."""
    u, v, w = frame(axis); q = _v(centre); st = 2*np.pi/n; s0 = np.deg2rad(start)
    def f(x, y, z):
        X, Y, Z = x-q[0], y-q[1], z-q[2]
        a1 = X*u[0]+Y*u[1]+Z*u[2]; b1 = X*v[0]+Y*v[1]+Z*v[2]; h = X*w[0]+Y*w[1]+Z*w[2]
        r = np.sqrt(a1*a1+b1*b1); t = np.arctan2(b1, a1)-s0; t = t-st*np.round(t/st)+s0
        c, s = r*np.cos(t), r*np.sin(t)
        return a(c*u[0]+s*v[0]+h*w[0]+q[0], c*u[1]+s*v[1]+h*w[1]+q[1], c*u[2]+s*v[2]+h*w[2]+q[2])
    return f

# ---- primitives ---------------------------------------------------------------------------------------
def _edge(a, b, r):
    """intersection of two half-spaces-like distances with an outer edge radius r"""
    if r <= 0: return np.maximum(a, b)
    return np.minimum(np.maximum(a, b)+r, 0)+np.sqrt(np.maximum(a+r, 0)**2+np.maximum(b+r, 0)**2)-r
def sphere(c, r): c = _v(c); return lambda x, y, z: _len(x-c[0], y-c[1], z-c[2])-r
def ellipsoid(c, r, R=None):
    c, r = _v(c), _v(r); R = np.eye(3) if R is None else np.asarray(R, float)   # rows of R: local axes
    def f(x, y, z):
        X, Y, Z = x-c[0], y-c[1], z-c[2]; q = [R[i, 0]*X+R[i, 1]*Y+R[i, 2]*Z for i in range(3)]
        k0 = _len(*(a/b for a, b in zip(q, r))); k1 = _len(*(a/b**2 for a, b in zip(q, r)))+1e-9
        return k0*(k0-1)/k1
    return f
def box(c, size, edge=0, R=None):
    """full sizes; R rows = local axes (use frame())"""
    c, h = _v(c), _v(size)/2; R = np.eye(3) if R is None else np.asarray(R, float)
    def f(x, y, z):
        X, Y, Z = x-c[0], y-c[1], z-c[2]
        q = [np.abs(R[i, 0]*X+R[i, 1]*Y+R[i, 2]*Z)-h[i]+edge for i in range(3)]
        return _len(*(np.maximum(a, 0) for a in q))+np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0)-edge
    return f
def cyl(a, b, r, r2=None, edge=0):
    """capped cylinder or cone from a to b with edge radius"""
    a, b = _v(a), _v(b); L = np.linalg.norm(b-a); n = (b-a)/L; r2 = r if r2 is None else r2; cs = L/np.hypot(L, r2-r)
    def f(x, y, z):
        X, Y, Z = x-a[0], y-a[1], z-a[2]; t = X*n[0]+Y*n[1]+Z*n[2]
        q = np.sqrt(np.maximum(X*X+Y*Y+Z*Z-t*t, 0))
        return _edge((q-(r+(r2-r)*np.clip(t/L, 0, 1)))*cs, np.abs(t-L/2)-L/2, edge)
    return f
def ring(c, axis, R, w, h, edge=0):
    """flat ring: mean radius R, radial width w, axial height h"""
    c, n = _v(c), _unit(axis)
    def f(x, y, z):
        X, Y, Z = x-c[0], y-c[1], z-c[2]; t = X*n[0]+Y*n[1]+Z*n[2]; q = np.sqrt(np.maximum(X*X+Y*Y+Z*Z-t*t, 0))
        return _edge(np.abs(q-R)-w/2, np.abs(t)-h/2, edge)
    return f
def torus(c, axis, R, r):
    c, n = _v(c), _unit(axis)
    def f(x, y, z):
        X, Y, Z = x-c[0], y-c[1], z-c[2]; t = X*n[0]+Y*n[1]+Z*n[2]; q = np.sqrt(np.maximum(X*X+Y*Y+Z*Z-t*t, 0))
        return np.sqrt((q-R)**2+t*t)-r
    return f
def capsule(a, b, r, r2=None):
    """round-ended strut, radius r -> r2"""
    a, b = _v(a), _v(b); d = b-a; L2 = d@d; r2 = r if r2 is None else r2
    def f(x, y, z):
        X, Y, Z = x-a[0], y-a[1], z-a[2]; t = np.clip((X*d[0]+Y*d[1]+Z*d[2])/L2, 0, 1)
        return _len(X-t*d[0], Y-t*d[1], Z-t*d[2])-(r+(r2-r)*t)
    return f
def tube(path, r):
    """round bar along a polyline (use spline() first for a smooth path); r scalar or one radius per point"""
    p = np.asarray(path, float); r = np.broadcast_to(np.asarray(r, float), len(p))
    fs = [capsule(p[i], p[i+1], r[i], r[i+1]) for i in range(len(p)-1)]
    return lambda x, y, z: np.minimum.reduce([np.broadcast_to(g(x, y, z), np.broadcast_shapes(np.shape(x), np.shape(y), np.shape(z))) for g in fs])
def half(p, n):
    """half space: solid on the side opposite to normal n"""
    p, n = _v(p), _unit(n); c = p@n
    return lambda x, y, z: x*n[0]+y*n[1]+z*n[2]-c

# ---- 2D outlines --------------------------------------------------------------------------------------
def spline(pts, n=8, closed=False):
    """Catmull-Rom through the points (any dimension)"""
    p = np.asarray(pts, float); m = len(p); out = []
    for i in range(m if closed else m-1):
        a, b, c, d = (p[(i+j) % m] if closed else p[min(max(i+j, 0), m-1)] for j in (-1, 0, 1, 2))
        for t in np.arange(n)/n: out.append(b+.5*t*((c-a)+t*((2*a-5*b+4*c-d)+t*(3*b-a-3*c+d))))
    if not closed: out.append(p[-1])
    return np.array(out)
def round_poly(pts, r, n=8):
    """polygon with tangent-arc corners. r scalar or one radius per corner"""
    p = np.asarray(pts, float); m = len(p); r = np.broadcast_to(np.asarray(r, float), m); out = []
    for i in range(m):
        a, b, c = p[i-1], p[i], p[(i+1) % m]; u, v = a-b, c-b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); u, v = u/lu, v/lv
        ang = np.arccos(np.clip(u@v, -1, 1))
        if r[i] <= 0 or ang > 3.1 or ang < .05: out.append(b); continue
        t = min(r[i]/np.tan(ang/2), lu*.49, lv*.49); rr = t*np.tan(ang/2); o = b+_unit(u+v)*rr/np.sin(ang/2)
        s, e = b+u*t-o, b+v*t-o; w = np.arccos(np.clip(s@e/rr**2, -1, 1))
        for k in np.linspace(0, 1, n+1): out.append(o+(np.sin((1-k)*w)*s+np.sin(k*w)*e)/max(np.sin(w), 1e-9))
    return np.array(out)
def poly2d(pts):
    """signed distance to a closed polygon in its own plane"""
    p = np.asarray(pts, float); q = np.roll(p, -1, 0)
    def f(u, v):
        d = None; s = None
        for (ax, ay), (bx, by) in zip(p, q):
            ex, ey = bx-ax, by-ay; wx, wy = u-ax, v-ay; t = np.clip((wx*ex+wy*ey)/(ex*ex+ey*ey+1e-12), 0, 1)
            dd = (wx-ex*t)**2+(wy-ey*t)**2; d = dd if d is None else np.minimum(d, dd)
            c1, c2, c3 = v >= ay, v < by, ex*wy > ey*wx
            flip = (c1 & c2 & c3) | (~c1 & ~c2 & ~c3); s = flip if s is None else s ^ flip
        return np.where(s, -1, 1)*np.sqrt(d)
    return f
def prism(pts, h0, h1, edge=0, draft=0, plane=None, holes=()):
    """extruded outline. Default plane is the side view: pts=(x,y), extruded along z from h0 to h1.
    edge: rounding radius of both rims. draft: degrees, outline shrinks with growing |h| away from h0.
    plane=(origin,u,v): outline axes u,v; extrusion along cross(u,v), h measured from origin."""
    d2 = poly2d(pts); hs = [poly2d(h) for h in holes]; lo, hi = min(h0, h1), max(h0, h1); tg = np.tan(np.deg2rad(draft))
    def f2(u, v, w):
        d = d2(u, v)
        for h in hs: d = np.maximum(d, -h(u, v))
        if draft: d = (d+np.abs(w-h0)*tg)*np.cos(np.deg2rad(draft))
        return _edge(d, np.abs(w-(lo+hi)/2)-(hi-lo)/2, edge)
    if plane is None: return f2
    o, u, v = map(_v, plane); u = _unit(u); v = _unit(v-u*(u@v)); n = np.cross(u, v)
    def f(x, y, z):
        X, Y, Z = x-o[0], y-o[1], z-o[2]
        return f2(X*u[0]+Y*u[1]+Z*u[2], X*v[0]+Y*v[1]+Z*v[2], X*n[0]+Y*n[1]+Z*n[2])
    return f
def lathe(profile, centre, axis, edge=0):
    """revolve a closed (radius, height) polygon about axis through centre"""
    d2 = poly2d(profile); c, n = _v(centre), _unit(axis)
    def f(x, y, z):
        X, Y, Z = x-c[0], y-c[1], z-c[2]; t = X*n[0]+Y*n[1]+Z*n[2]
        return d2(np.sqrt(np.maximum(X*X+Y*Y+Z*Z-t*t, 0)), t)-edge
    return f
def rib(path, h0, h1, w, edge=1, plane=None):
    """raised web: polyline path in the plane, width w, extruded from h0 to h1"""
    p = np.asarray(path, float)
    def d2(u, v):
        d = None
        for (ax, ay), (bx, by) in zip(p[:-1], p[1:]):
            ex, ey = bx-ax, by-ay; wx, wy = u-ax, v-ay; t = np.clip((wx*ex+wy*ey)/(ex*ex+ey*ey+1e-12), 0, 1)
            dd = (wx-ex*t)**2+(wy-ey*t)**2; d = dd if d is None else np.minimum(d, dd)
        return np.sqrt(d)-w/2
    lo, hi = min(h0, h1), max(h0, h1); f2 = lambda u, v, t: _edge(d2(u, v), np.abs(t-(lo+hi)/2)-(hi-lo)/2, edge)
    if plane is None: return f2
    o, u, v = map(_v, plane); u = _unit(u); v = _unit(v-u*(u@v)); n = np.cross(u, v)
    return lambda x, y, z: f2((x-o[0])*u[0]+(y-o[1])*u[1]+(z-o[2])*u[2], (x-o[0])*v[0]+(y-o[1])*v[1]+(z-o[2])*v[2], (x-o[0])*n[0]+(y-o[1])*n[1]+(z-o[2])*n[2])

# ---- mesher: sparse naive surface nets, projected back onto the true surface --------------------------
def gradient(f, p, e=.05):
    x, y, z = p.T
    g = np.stack([f(x+e, y, z)-f(x-e, y, z), f(x, y+e, z)-f(x, y-e, z), f(x, y, z+e)-f(x, y, z-e)], 1)
    return g/(np.linalg.norm(g, axis=1, keepdims=True)+1e-12)
def mesh(f, lo, hi, h=1.0, block=32, project=2):
    """-> vertices (mm), quads, vertex normals. h = voxel size; details thinner than 2h get lost."""
    lo, hi = _v(lo), _v(hi); n = np.ceil((hi-lo)/h).astype(int)+1; nb = -(-n//block); m = block
    c = [lo[i]+h*(np.arange(nb[i])+.5)*m for i in range(3)]
    D = np.broadcast_to(f(c[0][:, None, None], c[1][None, :, None], c[2][None, None, :]), nb)
    act = np.argwhere(np.abs(D) < h*m*.5*1.7321*1.2+2*h)
    ids, pos, quads = [], [], []; N = (nb*m+2).astype(np.int64); key = lambda i, j, k: (i*N[1]+j)*N[2]+k
    A, B = slice(0, m), slice(1, m+1)
    for b in act:
        o = b*m; ax = [lo[i]+h*(o[i]+np.arange(m+1)) for i in range(3)]
        d = np.broadcast_to(f(ax[0][:, None, None], ax[1][None, :, None], ax[2][None, None, :]), (m+1,)*3).astype(F)
        s = d < 0
        if s.all() or not s.any(): continue
        cnt = np.zeros((m,)*3, np.int8); P = np.zeros((m,)*3+(3,), F)
        for a in range(3):
            b1, b2 = (a+1) % 3, (a+2) % 3
            for u in (A, B):
                for v in (A, B):
                    s0 = [None]*3; s0[b1] = u; s0[b2] = v; s1 = list(s0); s0[a] = A; s1[a] = B
                    p0, p1 = d[tuple(s0)], d[tuple(s1)]; x = (p0 < 0) != (p1 < 0)
                    t = np.where(x, p0/np.where(x, p0-p1, 1), 0); cnt += x
                    P[..., a] += t; P[..., b1] += x*(u is B); P[..., b2] += x*(v is B)
            s1 = [A]*3; s1[a] = B; s0 = s[A, A, A]; E = np.argwhere(s0 != s[tuple(s1)])
            if len(E):
                w = s0[tuple(E.T)]; g = E+o; q = []
                for du, dv in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    r = g.copy(); r[:, b1] -= du; r[:, b2] -= dv; q.append(np.where((r < 0).any(1), -1, key(*r.T)))
                q = np.stack(q, 1); q[~w] = q[~w][:, ::-1]; quads.append(q)
        I = np.argwhere(cnt > 0); ids.append(key(*(I+o).T)); t = tuple(I.T); pos.append(lo+h*(I+o+P[t]/cnt[t][:, None]))
    if not ids: raise ValueError('empty shape: check bounds')
    ids = np.concatenate(ids); pos = np.concatenate(pos); o = np.argsort(ids); ids, pos = ids[o], pos[o]
    q = np.concatenate(quads); j = np.searchsorted(ids, q).clip(0, len(ids)-1); q = j[(ids[j] == q).all(1)]
    for _ in range(project):
        g = gradient(f, pos); pos = pos-g*np.clip(f(*pos.T), -h, h)[:, None]*.9
    used = np.zeros(len(pos), bool); used[q] = True; re = np.cumsum(used)-1; pos = pos[used]
    return pos, re[q], gradient(f, pos)
