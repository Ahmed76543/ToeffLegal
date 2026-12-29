"""Estimates Yamaha's studio light from the 36 reference frames: glossy parts act as mirror balls.

  python -I src/refcal/envmap.py OUT.png        needs src/gbuffer.py; lights are assumed fixed to the bike and symmetric (z -> -z)

For every visible pixel of a glossy part the mirror direction r is known (model normal, calibrated camera). Gloss black
(material ink, fairing): pixel = coat Fresnel * L(r). Metallic paint: pixel = base * blurred L. The robust median per
direction gives L(azimuth, elevation) in relative linear units. A measurement of the light, never used as a texture.
"""
import sys, json
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from PIL import Image
from crop import path
import views, cam
ROOT = Path(__file__).resolve().parents[2]; G = ROOT/'references/cache/gbuf'
lin = lambda c: np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)
def samples(mats, frames=range(1, 37), colour='Midnight_Cyan'):
    P = json.loads((G/'parts.json').read_text('utf8')); ok = np.array([p[1] in mats for p in P]); R, L, C = [], [], []
    for k in frames:
        g = np.load(G/f'g{k:02d}.npz'); m = ok[g['id']]; e = np.zeros_like(m)          # keep away from part borders: 2 px
        for d in ((0, 2), (2, 0), (0, -2), (-2, 0)): e |= np.roll(g['id'], d, (0, 1)) != g['id']
        m &= ~e; v, u = np.nonzero(m)
        if not len(v): continue
        im = lin(np.asarray(Image.open(path(k, colour)).convert('RGB').resize((1000, 562), Image.BOX), float)/255); n = g['n'][v, u].astype(float); n /= np.linalg.norm(n, axis=1, keepdims=True)+1e-9
        d = views.ray(k, np.stack([u*2+1, v*2+1], 1))[1]; c = -(d*n).sum(1); s = c > .15; n, d, c = n[s], d[s], c[s]; R.append(d+2*c[:, None]*n); L.append(im[v[s], u[s]]); C.append(c)
    return np.concatenate(R), np.concatenate(L), np.concatenate(C)
def grid(r, val, na=36, ne=18, sym=True):
    az = np.degrees(np.arctan2(np.abs(r[:, 2]) if sym else r[:, 2], r[:, 0])); el = np.degrees(np.arcsin(np.clip(r[:, 1], -1, 1))); i = np.clip(((az+(0 if sym else 180))/(180 if sym else 360)*na).astype(int), 0, na-1); j = np.clip(((90-el)/180*ne).astype(int), 0, ne-1); M = np.full((ne, na), np.nan); N = np.zeros((ne, na), int); o = np.argsort(j*na+i); key = (j*na+i)[o]; V = val[o]; b = np.r_[0, np.nonzero(np.diff(key))[0]+1, len(key)]
    for s, e in zip(b[:-1], b[1:]): M[key[s]//na, key[s] % na] = np.median(V[s:e]) if e-s >= 12 else np.nan; N[key[s]//na, key[s] % na] = e-s
    return M, N
if __name__ == '__main__':
    np.set_printoptions(linewidth=230, precision=2, suppress=True)
    r, l, c = samples(('ink', 'fairing')); F = .04+.96*(1-c)**5; lum = l@[.2126, .7152, .0722]; good = c > .35; M, N = grid(r[good], (lum/F)[good], 18, 18); print('gloss black: rows = elevation +85..-85, columns = azimuth 5..175 from the front (0) over the side (90) to the rear (180)'); print(M)
    r, l, c = samples(('graphite', 'cowl')); lum = l@[.2126, .7152, .0722]; M2, N2 = grid(r, lum, 18, 18); print('metallic paint, luminance'); print(M2)
    r, l, c = samples(('graphite', 'cowl')); t = np.median(l/lum[:, None], 0); print('paint tint (rgb / luminance)', t)
