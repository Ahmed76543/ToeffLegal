"""What can be seen of the master: surface points of the geometry buffers (src/gbuffer.py) of the 36 calibrated views. numpy only, runs in Blender and in Python."""
import json, sys
from pathlib import Path
import numpy as np
R = Path(__file__).resolve().parents[1]; G = R/'references/cache/gbuf'; sys.path.insert(0, str(R/'src/refcal')) if str(R/'src/refcal') not in sys.path else None
def names(): return json.loads((G/'parts.json').read_text('utf8'))
def points(frames=range(1, 37), step=2):
    """position mm in the bike frame, surface direction and part number of every step-th pixel"""
    import views; X, N, I = [], [], []
    for k in frames:
        z = np.load(G/f'g{k:02d}.npz'); i = z['id'][::step, ::step]; v, u = np.nonzero(i); c, d = views.ray(k, np.stack([u*step*2+1., v*step*2+1.], 1)); R3 = views.pose(k)[0]; D = z['z'][::step, ::step][v, u]
        X.append(c+d*(D/(d@-R3[2]))[:, None]); N.append(z['n'][::step, ::step][v, u]/127.); I.append(i[v, u])
    return np.concatenate(X), np.concatenate(N), np.concatenate(I)
def by_part(materials, least=60):
    """{part: (points m, directions)} in Blender axes for the parts of these materials; empty without the buffers"""
    if not (G/'parts.json').exists(): return {}
    P = names(); X, N, I = points(); n = np.bincount(I, minlength=len(P)); X = np.stack([X[:, 0], -X[:, 2], X[:, 1]], 1)/1000; N = np.stack([N[:, 0], -N[:, 2], N[:, 1]], 1); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    return {p[0]: (X[I == i], N[I == i]) for i, p in enumerate(P) if p and p[1] in materials and n[i] >= least}
