"""Fast silhouette check from the G-buffer (gbuffer.py, all 36 frames in 25 s) - same reference masks and measure as compare.py.
Clear covers are transparent in the G-buffer, so the figures differ by about .001 from the official ones (validate.py + compare.py).

  python -I src/refcal/silhouette.py [--tag TAG] [--top 30] [--part 'pattern'] [--sheet out.png --frames 5,14,23,32 [--zoom x0:y0:x1:y1]] [--base TAG2]
"""
import argparse, json, sys, fnmatch
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from PIL import Image
from scipy.ndimage import distance_transform_edt, label, find_objects
import views
from compare import reference_mask, C
F = 2*views.P[3]/views.P[0]                                   # mm per mask pixel at the bike
def refmasks():
    f = C/'refmasks.npz'
    if not f.exists(): np.savez_compressed(f, **{f'r{k}': np.packbits(reference_mask(k)) for k in range(1, 37)})
    M = np.load(f); return {k: np.unpackbits(M[f'r{k}'])[:562*1000].reshape(562, 1000).astype(bool) for k in range(1, 37)}
def load(tag):
    D = C/'gbuf'/tag; P = json.loads((D/'parts.json').read_text(encoding='utf8')); return P, {int(f.stem[1:]): np.load(f)['id'] for f in sorted(D.glob('g*.npz'))}
def score(r, m):
    edge = lambda q: q & ~(np.roll(q, 1, 0) & np.roll(q, -1, 0) & np.roll(q, 1, 1) & np.roll(q, -1, 1)); er, em = edge(r), edge(m); d = np.r_[distance_transform_edt(~er)[em], distance_transform_edt(~em)[er]]*F
    return (r & m).sum()/(r | m).sum(), d.mean(), np.percentile(d, 95)
def main():
    p = argparse.ArgumentParser(); p.add_argument('--tag', default=''); p.add_argument('--base', default=''); p.add_argument('--top', type=int, default=30); p.add_argument('--part', default='*'); p.add_argument('--min-thick', type=float, default=8); p.add_argument('--sheet'); p.add_argument('--frames', default='5,14,23,32'); p.add_argument('--zoom'); p.add_argument('--cols', type=int, default=2)
    a = p.parse_args(); R = refmasks(); P, G = load(a.tag); fit = lambda q: q[:562] if q.shape[0] >= 562 else np.pad(q, ((0, 562-q.shape[0]), (0, 0))); G = {k: fit(q) for k, q in G.items()}; S = {k: score(R[k], q > 0) for k, q in G.items()}; m = np.mean(list(S.values()), 0)
    print(f'IoU {m[0]:.4f}  edge mean {m[1]:.2f} mm  p95 {m[2]:.1f} mm   worst', ' '.join(f'f{k}:{S[k][0]:.3f}' for k in sorted(S, key=lambda k: S[k][0])[:8])); H = {}
    for k, g in G.items():
        r, q = R[k], g > 0; near = distance_transform_edt(~q, return_indices=True)[1]; idx = g[near[0], near[1]]
        for kind, sel in (('missing', r & ~q), ('surplus', q & ~r)):
            l, n = label(sel, np.ones((3, 3)))
            for i, sl in enumerate(find_objects(l), 1):
                c = np.pad(l[sl] == i, 1); d = distance_transform_edt(c); t = 2*d.max()*F
                if t < a.min_thick: continue
                y, x = np.unravel_index(d.argmax(), d.shape); y, x = y-1+sl[0].start, x-1+sl[1].start; H.setdefault((P[idx[y, x]][0], kind), []).append((int(c.sum()*F*F), t, k, 2*x, 2*y))
    rows = sorted(((n, kd, q) for (n, kd), q in H.items() if fnmatch.fnmatch(n, a.part)), key=lambda t: -sum(q[0]*q[1] for q in t[2]))
    for n, kd, q in rows[:a.top]: b = max(q, key=lambda t: t[0]*t[1]); print(f'{n:34s} {kd:8s} {len({t[2] for t in q}):2d} views {sum(t[0] for t in q):7d} mm2  worst f{b[2]:02d} {b[1]:5.1f} mm at px ({b[3]},{b[4]})')
    if a.sheet:
        ims = []
        for k in map(int, a.frames.split(',')):
            r, q = R[k], G[k] > 0; o = np.full(r.shape+(3,), 255, np.uint8); o[r & q] = (205, 210, 214); o[r & ~q] = (220, 40, 40); o[q & ~r] = (40, 80, 230); o = o[90:560, 180:860]
            if a.zoom: z = [int(v)//2 for v in a.zoom.split(':')]; o = o[z[1]-90:z[3]-90, z[0]-180:z[2]-180]
            ims.append(o)
        w = max(i.shape[1] for i in ims); h = max(i.shape[0] for i in ims); ims += [np.full((h, w, 3), 255, np.uint8)]*(-len(ims) % a.cols); Image.fromarray(np.concatenate([np.concatenate(ims[i:i+a.cols], 1) for i in range(0, len(ims), a.cols)], 0)).save(a.sheet)
if __name__ == '__main__': main()
