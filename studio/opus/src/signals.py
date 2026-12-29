"""Turn signal of the MT-09 2024 (EU version). Front and rear use the same part: 70 x 23 mm clear lens, pointed at the inner end, silver insert with two
bulb-like domes at the inner end and a light guide towards the outer end (frames 5, 8, 11, 13, 14, 26, 32, 35)."""
import numpy as np
from sdf import _unit, box, union, frame, vmax

# half height over the length (mm from the lens centre, inner end negative): straight flanks to the point, rounder outer end
LEN = [(-34.9, 1.9), (-33.3, 3.0), (-29, 6.6), (-24, 9.9), (-19, 11.3), (-12, 11.6), (14, 11.5), (23, 10.9), (29, 9.0), (32.6, 6.2), (34.3, 3.6), (35.0, 1.9)]

def signal(K, name, inner, outer, face, group, flat=1.12):
    """name(part) -> object name; inner / outer: ends of the lens; face: light direction (front +x, rear -x)"""
    a, b = np.asarray(inner, float), np.asarray(outer, float); ax = _unit(b-a); c = (a+b)/2; f = np.asarray(face, float); f = _unit(f-ax*(f@ax)); u = np.cross(ax, f)
    fu, fv, _ = frame(ax); aa = lambda t: np.cos(t)*(fu@f)+np.sin(t)*(fv@f); ell = lambda t, i: 1/np.sqrt((aa(t)/flat)**2+(1-aa(t)**2))          # a little deeper than high (frame 5: end view)
    K.lathe(name('lens'), [(0, -34.6)]+[(r*.965, h*.975) for h, r in LEN]+[(0, 34.6)], c, ax, 'lens', group, sides=48, rfun=ell, thick=1.5)
    R = np.stack([ax, u, f]); P = lambda t, h, d: c+ax*t+u*h+f*d
    # black housing: rear half and rim round the lens, seen as the dark outline of the lens (frames 29, 32)
    h_ = np.array(LEN); hs = lambda t: np.interp(t, h_[:, 0], h_[:, 1])
    def shell_(x, y, z):
        p, q, r = x-c[0], y-c[1], z-c[2]; t, v, d = (p*e[0]+q*e[1]+r*e[2] for e in R); w = hs(t); rr = np.sqrt((d/flat)**2+v*v)
        return np.maximum(np.maximum(np.maximum(rr-w, np.abs(t)-35.1), -np.maximum(rr-w+1.7, np.abs(t)-33.3)), d-2.2)
    K.cast(name('shell'), shell_, c-40, c+40, 'satin', group, h=.5, tris=3400)
    # silver insert: tray with a raised border, two domes, light guide with a dark centre line
    h = np.array(LEN); hh = lambda t: np.interp(t, h[:, 0], h[:, 1])
    def tray(x, y, z):
        p, q, r = x-c[0], y-c[1], z-c[2]; t, v, d = (p*e[0]+q*e[1]+r*e[2] for e in R); w = hh(t)-2.6
        o = vmax(*[np.abs(v)-w, np.abs(t)-31, d-1.5, -d-w*.75]); return np.maximum(o, -vmax(*[np.abs(v)-w+1.3, np.abs(t)-29, -d-1.0]))
    K.cast(name('body'), tray, c-40, c+40, 'reflector', group, h=.5, tris=3000)
    for i, (t, r) in enumerate(((-21.5, 4.6), (-12.0, 5.6))):
        K.lathe(name(f'cup{i}'), [(r, -.6), (r, 0), (r*.92, 1.6), (r*.62, 3.0), (0, 3.6)], P(t, 0, -.4), f, 'reflector', group, sides=24)
        K.lathe(name(f'led{i}'), [(1.9, -.3), (1.9, 0), (1.3, .7), (0, .9)], P(t, 0, 3.0), f, 'reflector', group, sides=14, fine=True)
    K.cast(name('guide'), union(box(P(8.5, 0, 1.4), (33, 6.2, 3.4), edge=1.5, R=R), box(P(8.5, 0, 3.0), (31, 1.2, 1.4), edge=.3, R=R), k=.4), c-40, c+40, 'reflector', group, h=.4, tris=1600)
    for s in (1, -1): K.rod(name(f'line{"a" if s > 0 else "b"}'), P(-6, 1.75*s, 3.1), P(23, 1.75*s, 3.1), .45, 'core', group, sides=8, edge=.1, fine=True)
    return ax
