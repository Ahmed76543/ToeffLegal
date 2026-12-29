"""Inverse lighting, part 2: non-negative weights of the light groups that explain the press frames best.

python -I src/refcal/lightsolve.py FIT.npz [--mats graphite,cowl,fairing,ink] [--smooth .02] [--frames 2,5] [--fix name=weight ...]
       ... FIT.npz --spread graphite,cowl,... [name=weight ...]   (match the spread of brightness instead of single pixels)
Display values of the photo are taken back to linear light (inverse of Khronos PBR Neutral). The residual is measured in L*
(perceived lightness), outliers (misaligned edges, wrong parts) are damped (Huber, 6 L*). Prints the weights and, per
material, the median |dL| and the median L* of photo and model.
"""
import sys, argparse, numpy as np
from scipy.optimize import lsq_linear
lin = lambda c: np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)
S0, DD = .76, .24
def inverse_neutral(c):
    """display linear rgb -> scene linear rgb"""
    pk = np.minimum(c.max(1), .985); hi = pk > S0; p = np.where(hi, DD*DD/(1-pk)-DD+S0, pk); c = c*(p/np.maximum(c.max(1), 1e-6))[:, None]; m = c.min(1); mi = np.where(m < .04, np.sqrt(np.maximum(m, 0)/6.25), m+.04); return c+(mi-m)[:, None]
def neutral(y):
    """scene linear luminance (grey) -> display linear"""
    o = np.where(y < .08, y-6.25*y*y, .04); c = np.maximum(y-o, 0); return np.where(c < S0, c, 1-DD*DD/(c+DD-S0))
Ls = lambda y: np.where(y > .008856, 116*np.cbrt(np.maximum(y, 0))-16, 903.3*y)
def main():
    p = argparse.ArgumentParser(); p.add_argument('npz'); p.add_argument('--mats', default='graphite,cowl,fairing,ink'); p.add_argument('--smooth', type=float, default=.02); p.add_argument('--frames', default=''); p.add_argument('--fix', action='append', default=[]); p.add_argument('--start', default=''); a = p.parse_args()
    Z = np.load(a.npz); A, y, d, names, mats = Z['A'].astype(float), Z['y'].astype(float), Z['d'], [str(n) for n in Z['names']], [str(n) for n in Z['mats']]; use = np.isin(d[:, 1], [mats.index(m) for m in a.mats.split(',')])
    if a.frames: use &= np.isin(d[:, 0], [int(f) for f in a.frames.split(',')])
    disp = lin(y); b = inverse_neutral(disp)@[.2126, .7152, .0722]; Lr = Ls(disp@[.2126, .7152, .0722]); n = len(names); x = np.ones(n) if a.start != 'zero' else np.full(n, .5); lo, hi = np.zeros(n), np.full(n, 40.)
    for q in a.fix: k, v = q.split('='); i = names.index(k); lo[i] = float(v)-1e-6; hi[i] = float(v)+1e-6; x[i] = float(v)
    cnt = np.zeros(len(d)); key = d[:, 0]*100+d[:, 1]
    for k in np.unique(key): z = key == k; cnt[z] = 1/np.sqrt(z.sum())
    def report(x, t):
        Lm = Ls(neutral(A@x)); print(t, 'all fitted: median |dL| %.2f' % np.median(np.abs(Lm-Lr)[use]), '  '.join('%s %.1f (%.0f>%.0f)' % (m, np.median(np.abs(Lm-Lr)[z]), np.median(Lr[z]), np.median(Lm[z])) for i, m in enumerate(mats) if (z := d[:, 1] == i).any()))
    report(x, 'start '); R = []
    pos = {q: (float(q.split('_a')[0][1:]), float(q.split('_a')[1])) for q in names if '_a' in q}
    for i, q in enumerate(names):                      # smoothness between neighbouring tiles
        nb = [j for j, r in enumerate(names) if q in pos and r in pos and r != q and abs(pos[r][0]-pos[q][0]) < 32 and abs(pos[r][1]-pos[q][1]) < 46]
        if nb: v = np.zeros(n); v[i] = 1; v[nb] = -1/len(nb); R.append(v)
    R = np.array(R) if R else np.zeros((0, n)); Au, bu, cu, Lu = A[use], b[use], cnt[use], Lr[use]
    for it in range(14):
        Y = np.maximum(Au@x, 1e-4); D = np.maximum(neutral(Y), 1e-4); slope = 38.67*np.maximum(D, .0089)**(-2/3)*np.where(Y > .8, DD*DD/(Y-.04+DD-S0)**2, np.where(Y < .08, 12.5*Y, 1.)); r = Ls(D)-Lu; w = cu*np.minimum(1, 6/np.maximum(np.abs(r), 1e-6))**.5          # Gauss-Newton in L*
        J = Au*(slope*w)[:, None]; t = J@x-r*w; s = a.smooth*np.sqrt((J**2).sum()/n)
        x = .5*x+.5*lsq_linear(np.r_[J, R*s], np.r_[t, np.zeros(len(R))], (lo, hi), method='bvls' if n < 90 else 'trf').x
    report(x, 'fitted')
    if pos:
        E = sorted({p[0] for p in pos.values()}, reverse=True); Zs = sorted({p[1] for p in pos.values()}); print('radiance; rows elevation, columns azimuth', [int(z) for z in Zs]); print('cap', round(x[names.index('cap')], 2), ' matt ambient', round(x[names.index('world')], 2))
        for e in E: print('%4d ' % e, ' '.join('%6.2f' % x[names.index(k)] if (k := f'e{int(e)}_a{int(z)}') in names else '      ' for z in Zs))
    else: print('weights', {q: round(float(v), 3) for q, v in zip(names, x)})
def spread(npz, mats, reg=.15, fix={}):
    """weights that match the spread of brightness per material and frame (10, 30, 50, 70, 90 % of L*) instead of pixel by pixel:
    a reflection a few pixels off does not pull the lights down. Pixelwise |dL| enters with weight reg."""
    from scipy.optimize import minimize
    Z = np.load(npz); A, y, d, names, ms = Z['A'].astype(float), Z['y'].astype(float), Z['d'], [str(n) for n in Z['names']], [str(n) for n in Z['mats']]; Lr = Ls(lin(y)@[.2126, .7152, .0722]); q = (10, 30, 50, 70, 90); G = []
    for m in mats:
        for k in np.unique(d[:, 0]):
            z = np.nonzero((d[:, 1] == ms.index(m)) & (d[:, 0] == k))[0]
            if len(z) > 60: G.append((m, k, z, np.percentile(Lr[z], q), np.sqrt(len(z))))
    W = sum(g[4] for g in G)
    def cost(lw, full=False):
        x = np.exp(lw); [x.__setitem__(names.index(n), v) for n, v in fix.items()]; Lm = Ls(np.maximum(neutral(A@x), 0)); Q = [np.abs(np.percentile(Lm[g[2]], q)-g[3]).mean() for g in G]; e = np.median(np.abs(Lm-Lr)); c = sum(g[4]*v for g, v in zip(G, Q))/W+reg*e+.05*np.abs(lw).mean(); return (c, sum(g[4]*v for g, v in zip(G, Q))/W, e, Lm, Q) if full else c
    x0 = np.zeros(len(names)); r0 = cost(x0, True); best = None
    for s in (x0, np.log(np.array([.6 if n in ('top', 'front_top') else 1.5 for n in names]))):
        r = minimize(cost, s, method='Powell', bounds=[(-2.3, 2.)]*len(names), options=dict(maxiter=6, xtol=.02, ftol=.002)); best = r if best is None or r.fun < best.fun else best
    r1 = cost(best.x, True); x = np.exp(best.x); [x.__setitem__(names.index(n), v) for n, v in fix.items()]
    print('spread error %.2f -> %.2f   pixel |dL| %.2f -> %.2f' % (r0[1], r1[1], r0[2], r1[2])); print('weights', {n: round(float(v), 2) for n, v in zip(names, x)})
    for m in mats:
        z = d[:, 1] == ms.index(m); print('%-10s photo %s  before %s  after %s' % (m, *[np.round(np.percentile(v[z], q)).astype(int).tolist() for v in (Lr, r0[3], r1[3])]))
if __name__ == '__main__':
    if '--spread' in sys.argv: i = sys.argv.index('--spread'); spread(sys.argv[1], sys.argv[i+1].split(','), fix={k: float(v) for k, v in (q.split('=') for q in sys.argv[i+2:])})
    else: main()
