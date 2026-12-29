"""Measures feature lines as 3D curves: rough pixel readings -> triangulated points -> multi-view snake on the image edges.

  from curves import points, refine
  P = points({'A': {32: (950, 350), 5: (1360, 352)}, ...})          # {name: xyz}, prints the reprojection error
  C = refine([P['A'], P['B'], ...], frames=(32, 35, 2, 5))         # control points pulled onto the edges

refine(): the curve (Catmull-Rom through the control points) is projected into every frame; along its image normal the
strongest grey-level edge within +-radius px is searched (mean gradient of the three paint colours, so reflections count
less than real edges); the control points move by least squares with a smoothness term and stay where they are along the curve (tang). Returns points and prints the
median and 90 % distance to the edges in px per frame (1 px = 1.4 mm). fix: indices that stay, plane='z0': keep z = 0.
"""
import sys
from pathlib import Path
from functools import lru_cache
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
import views
from crop import path
COL = ('Midnight_Cyan', 'Icon_Blue', 'Tech_Black')
@lru_cache(None)
def grad(k, c, s): I = np.asarray(Image.open(path(k, c)).convert('L'), float); I = 40*np.log2(1+I/8); return gaussian_filter(I, s, order=(0, 1)), gaussian_filter(I, s, order=(1, 0))      # log: edges in dark plastic count too
def points(obs, quiet=False):
    out = {}
    for n, o in obs.items():
        X, e = views.triangulate({k: tuple(map(float, v)) for k, v in o.items()}); out[n] = X
        if not quiet: print(f'{n:10s} {np.round(X, 1)}  rms {e:.2f} px')
    return out
def basis(n, m, closed=False):
    """matrix m x n of the Catmull-Rom curve through n control points"""
    B = np.zeros((m, n)); T = np.linspace(0, n if closed else n-1, m, endpoint=not closed)
    for r, t in enumerate(T):
        i = min(int(t), n-1 if closed else n-2); f = t-i; w = (-.5*f+f*f-.5*f**3, 1-2.5*f*f+1.5*f**3, .5*f+2*f*f-1.5*f**3, -.5*f*f+.5*f**3)
        for j, q in zip((-1, 0, 1, 2), w): k = (i+j) % n if closed else min(max(i+j, 0), n-1); B[r, k] += q
    return B
def refine(P, frames, radius=6, iters=14, smooth=.15, hold=.02, tang=.4, sigma=1., fix=(), plane=None, colours=COL, closed=False, quiet=False, name='', sign=0):
    """sign=+1/-1: only edges that get brighter / darker along the left-hand normal in the image"""
    P = np.asarray(P, float).copy(); n = len(P); L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); m = max(24, min(160, int(L/2.5))); B = basis(n, m, closed); P0 = P.copy(); offs = np.arange(-radius, radius+.01, .25); stat = {}
    TG = np.gradient(P0, axis=0) if not closed else np.roll(P0, -1, 0)-np.roll(P0, 1, 0); TG /= np.linalg.norm(TG, axis=1, keepdims=True)+1e-9
    D2 = np.zeros((max(n-2, 0), n)); [D2.__setitem__((i, slice(i, i+3)), (1, -2, 1)) for i in range(n-2)]
    for it in range(iters):
        X = B@P; rows, rhs = [], []; r_ = radius*(1 if it < iters//2 else .5); prior = np.exp(-(offs/(r_*.7))**2)
        for k in frames:
            uv = views.project(k, X)[0]; t = np.gradient(uv, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True)+1e-9; nn = np.stack([-t[:, 1], t[:, 0]], 1); q = uv[:, None]+offs[None, :, None]*nn[:, None]; g = 0
            for c in colours: gx, gy = grad(k, c, sigma); a = map_coordinates(gx, [q[..., 1], q[..., 0]], order=1)*nn[:, None, 0]+map_coordinates(gy, [q[..., 1], q[..., 0]], order=1)*nn[:, None, 1]; g = g+(np.abs(a) if not sign else np.maximum(sign*a, 0))
            g = g/len(colours)*prior; j = g.argmax(1); o = offs[j]; w = np.minimum(g[np.arange(m), j]/8, 1); e = .5; J = np.stack([(views.project(k, X+d)[0]-uv) for d in np.eye(3)*e], 2)/e; Jn = np.einsum('mi,mij->mj', nn, J)      # d(offset)/dX
            rows.append((Jn[:, None, :]*B[:, :, None]*w[:, None, None]).reshape(m, -1)); rhs.append(o*w); stat[k] = (np.median(np.abs(o)), np.percentile(np.abs(o), 90), w.mean())
        s = np.sqrt(m)*smooth/10; rows += [np.kron(D2, np.eye(3))*s, np.eye(3*n)*hold*np.sqrt(m)]; rhs += [-(np.kron(D2, np.eye(3))@(P-P0).ravel())*s, np.zeros(3*n)]
        E = np.zeros((n, 3*n)); [E.__setitem__((i, slice(3*i, 3*i+3)), TG[i]*tang*np.sqrt(m)) for i in range(n)]; rows.append(E); rhs.append(-((P-P0)*TG).sum(1)*tang*np.sqrt(m))      # no sliding along the curve
        for i in fix: E = np.zeros((3, 3*n)); E[:, 3*i:3*i+3] = np.eye(3)*1e3; rows.append(E); rhs.append(np.zeros(3))
        if plane == 'z0': E = np.zeros((n, 3*n)); E[np.arange(n), 3*np.arange(n)+2] = 1e3; rows.append(E); rhs.append(-P[:, 2]*1e3)
        d = np.linalg.lstsq(np.concatenate(rows), np.concatenate(rhs), rcond=None)[0].reshape(n, 3); P += np.clip(d, -6, 6)
    if not quiet: print(f'{name:10s} moved {np.linalg.norm(P-P0, axis=1).max():.1f} mm | '+'  '.join(f'f{k}: {a:.2f}/{b:.2f} px w{c:.2f}' for k, (a, b, c) in stat.items()))
    return P
def draw(out, crops, curves, zoom=4, cols=2, gamma=1.6, colour='Midnight_Cyan', labels=True):
    """overlay for checking: crops = [(frame, x0, y0, x1, y1)], curves = {name: points}"""
    from PIL import ImageDraw
    ims = []; C = [(255, 60, 60), (60, 220, 60), (80, 140, 255), (255, 190, 0), (255, 0, 255), (0, 230, 230), (255, 120, 0), (180, 120, 255)]
    for k, x0, y0, x1, y1 in crops:
        im = Image.open(path(k, colour)).convert('RGB').crop((x0, y0, x1, y1)).resize((int((x1-x0)*zoom), int((y1-y0)*zoom)), Image.LANCZOS).point(lambda v: int(255*(v/255)**(1/gamma))); d = ImageDraw.Draw(im)
        for i, (nm, P) in enumerate(curves.items()):
            P = np.asarray(P, float); X = basis(len(P), 12*len(P))@P if len(P) > 1 else P; q = (views.project(k, X)[0]-(x0, y0)+.5)*zoom; c = C[i % 8]; d.line([tuple(a) for a in q], fill=c, width=1); z = (views.project(k, P)[0]-(x0, y0)+.5)*zoom
            for a in z: d.ellipse([a[0]-2, a[1]-2, a[0]+2, a[1]+2], outline=c)
            if labels: d.text(tuple(z[0]+3), nm, fill=c)
        d.text((3, 3), f'f{k}', fill=(255, 0, 0)); ims.append(im)
    W = max(i.width for i in ims); R = [ims[i:i+cols] for i in range(0, len(ims), cols)]; S = Image.new('RGB', (W*cols, sum(max(i.height for i in r) for r in R)), 'white'); y = 0
    for r in R:
        for j, i in enumerate(r): S.paste(i, (j*W, y))
        y += max(i.height for i in r)
    S.save(out); print(out, S.size)
def _polydist(q, L):
    """distance of the points q (n x 2) to the polyline L (m x 2)"""
    a, b = L[:-1], L[1:]; d = b-a; t = np.clip(((q[:, None]-a)*d).sum(-1)/((d*d).sum(-1)+1e-9), 0, 1); return np.linalg.norm(q[:, None]-(a+t[..., None]*d), axis=-1).min(1)
def trace(obs, lo=-5, hi=140, n=12, smooth=3., quiet=False, name=''):
    """polylines of the same edge in several frames -> 3D points: every point of the first polyline moves along its viewing
    ray (z = lo..hi) to where it meets the polylines of the other frames; neighbours are kept smooth (dynamic programming)"""
    ks = list(obs); A = np.asarray(obs[ks[0]], float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]; t = np.linspace(0, s[-1], n); uv = np.stack([np.interp(t, s, A[:, i]) for i in (0, 1)], 1); zs = np.arange(lo, hi+.1, 1.)
    P0 = np.stack([ray_z(ks[0], uv, z) for z in zs], 1); D = np.zeros((n, len(zs)))                  # n x depth x 3
    for k in ks[1:]: D += np.minimum(_polydist(views.project(k, P0.reshape(-1, 3))[0], np.asarray(obs[k], float)).reshape(n, -1), 12)**2
    J = (zs[:, None]-zs[None])**2/(np.maximum(np.diff(t).mean(), 1)*1.4)**2*smooth; cost = D[0]; back = []
    for i in range(1, n): c = cost[:, None]+J; b = c.argmin(0); back.append(b); cost = c[b, np.arange(len(zs))]+D[i]
    j = [int(cost.argmin())]; [j.append(int(b[j[-1]])) for b in back[::-1]]; j = j[::-1]; X = P0[np.arange(n), j]; e = np.sqrt(D[np.arange(n), j]/max(len(ks)-1, 1))
    if not quiet: print(f'{name:10s} trace residual median {np.median(e):.2f} max {e.max():.2f} px'); return X
    return X
def ray_z(k, uv, z):
    """points of the viewing rays of frame k through uv on the plane z = const (bike mm)"""
    X = np.stack([np.zeros(len(uv)), np.full(len(uv), 500.), np.full(len(uv), float(z))], 1)
    for _ in range(6):
        p = views.project(k, X)[0]; e = 1.; Ja = (views.project(k, X+(e, 0, 0))[0]-p)/e; Jb = (views.project(k, X+(0, e, 0))[0]-p)/e; r = uv-p; det = Ja[:, 0]*Jb[:, 1]-Ja[:, 1]*Jb[:, 0]
        X[:, 0] += (r[:, 0]*Jb[:, 1]-r[:, 1]*Jb[:, 0])/det; X[:, 1] += (Ja[:, 0]*r[:, 1]-Ja[:, 1]*r[:, 0])/det
    return X
