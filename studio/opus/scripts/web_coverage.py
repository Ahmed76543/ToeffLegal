"""Does the web model show everything that the master shows? Every visible point of the master (geometry buffers of the calibrated views, src/gbuffer.py)
must have a web surface close by that faces the same way. Finds parts that the export lost or bent, and measures the gloss of the paint.
  python -I scripts/web_coverage.py [models/MT09_2024_WEB.glb ...]        -> reports/web_coverage.json, list on stdout
Small screws of the master that the web model leaves out on purpose are marked 'fine' (data of the part list)."""
import json, sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
R = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(R), str(R/'src/refcal'), str(R/'scripts')]
import pack_glb
sys.path.insert(0, str(R/'src')); import seen
G = seen.G; PAINT = ('graphite', 'cowl', 'fairing'); TOL = dict(mobile=5., web=3., ultra=2.5)
def surface(glb):
    """world points with normals on every web node, mm in the bike frame"""
    j, raw = pack_glb.read(glb); P, Q = [], []; clear = {m['name'] for m in j['materials'] if m.get('alphaMode') == 'BLEND'}
    for n in j['nodes']:
        if 'mesh' not in n: continue
        for p in j['meshes'][n['mesh']]['primitives']:
            a = j['accessors'][p['attributes']['POSITION']]; v = pack_glb.acc(j, raw, p['attributes']['POSITION'])[:, :3].astype(float)
            if a.get('normalized'): v = v/{5122: 32767., 5120: 127.}[a['componentType']]
            v = v*np.array(n.get('scale', [1, 1, 1]))*1000+np.array(n.get('translation', [0, 0, 0]))*1000; f = pack_glb.acc(j, raw, p['indices']).reshape(-1, 3).astype(int); m = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]); l = np.linalg.norm(m, axis=1); s = l > 1e-9; f, m = f[s], m[s]/l[s, None]
            for e in range(2):          # split long triangles so that the samples lie evenly
                L = np.linalg.norm(v[f[:, [1, 2, 0]]]-v[f], axis=2).max(1)
                if not (L > 40).any(): break
            a3 = l[s]/2; cnt = np.minimum(np.ceil(a3/2.6).astype(int), 6000); i = np.repeat(np.arange(len(f)), cnt); r = np.random.default_rng(2).random((len(i), 2)); q = np.sqrt(r[:, :1]); P.append(v[f[i, 0]]*(1-q)+v[f[i, 1]]*q*(1-r[:, 1:])+v[f[i, 2]]*q*r[:, 1:]); Q.append(m[i]); P.append(v[f].mean(1)); Q.append(m)
    return np.concatenate(P), np.concatenate(Q)
def check(glb, X, N, I, tol):
    S, M = surface(glb); d, i = cKDTree(S).query(X, k=8, workers=4, distance_upper_bound=12); ok = np.zeros(len(X), bool); S = np.vstack([S, [9e9]*3]); M = np.vstack([M, [0]*3])
    for q in range(8):
        e = X-S[i[:, q]]; h = np.abs((e*M[i[:, q]]).sum(1)); ok |= (h < tol) & ((M[i[:, q]]*N).sum(1) > .1) & (d[:, q] < 9)
    return ok
def gloss(glb, X, N):
    """angle in degrees between the true direction of the visible paint and the normal the web model shows there: large values are seen as facets"""
    j, raw = pack_glb.read(glb); A, B = [], []
    for n in j['nodes']:
        if 'mesh' not in n or n['name'].rsplit('__', 1)[-1] not in PAINT: continue
        for p in j['meshes'][n['mesh']]['primitives']:
            T = p['attributes']; v = pack_glb.acc(j, raw, T['POSITION'])[:, :3].astype(float)/32767*np.array(n.get('scale', [1, 1, 1]))*1000; m = pack_glb.acc(j, raw, T['NORMAL'])[:, :3].astype(float); m /= np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-9); f = pack_glb.acc(j, raw, p['indices']).reshape(-1, 3).astype(int)
            a = np.linalg.norm(np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]), axis=1)/2; i = np.repeat(np.arange(len(f)), np.minimum(np.ceil(a/1.2).astype(int), 20000)); r = np.random.default_rng(2).random((len(i), 2)); q = np.sqrt(r[:, :1]); w = (1-q, q*(1-r[:, 1:]), q*r[:, 1:]); A.append(sum(w[k]*v[f[i, k]] for k in range(3))); s = sum(w[k]*m[f[i, k]] for k in range(3)); B.append(s/np.maximum(np.linalg.norm(s, axis=1, keepdims=True), 1e-9))
    A = np.concatenate(A); B = np.vstack([*B, [[0, 0, 0]]]); d, i = cKDTree(A).query(X, k=6, workers=4, distance_upper_bound=4); c = np.einsum('ijk,ik->ij', B[i], N); w = np.where(np.isfinite(d) & (c > .3), 1/(d+.3), 0); s = (B[i]*w[..., None]).sum(1); l = np.linalg.norm(s, axis=1); k = l > 1e-6; return np.degrees(np.arccos(np.clip((s[k]/l[k, None]*N[k]).sum(1), -1, 1)))
def main():
    A = [Path(a) for a in sys.argv[1:]] or [R/'models/MT09_2024_WEB.glb']; P = seen.names(); X, N, I = seen.points(); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); paint = np.isin(np.array([p[1] if p else '' for p in P])[I], PAINT); n = np.bincount(I, minlength=len(P)); print(f'{len(X)} visible points, x {X[:, 0].min():.0f} to {X[:, 0].max():.0f}, y {X[:, 1].min():.0f} to {X[:, 1].max():.0f}, z {X[:, 2].min():.0f} to {X[:, 2].max():.0f} mm'); rep = {}
    f = R/'data/web_left_out.json'; left = json.loads(f.read_text('utf8')) if f.exists() else {}
    for g in A:
        l = 'mobile' if 'MOBILE' in g.name else 'ultra' if 'ULTRA' in g.name else 'web'; fine = set(left.get(l, [])); ok = check(g, X, N, I, TOL[l]); e = np.percentile(gloss(g, X[paint], N[paint]), [50, 80, 90]).round(1).tolist(); b = np.bincount(I[~ok], minlength=len(P)); r = [(int(b[i]), round(b[i]/n[i], 2), P[i][0], P[i][1]) for i in range(1, len(P)) if b[i] >= 6 and b[i] > .25*n[i]]; r.sort(reverse=True)
        rep[g.name] = dict(tolerance_mm=TOL[l], points=len(X), covered=round(float(ok.mean()), 5), paint_direction_error_deg=dict(median=e[0], p80=e[1], p90=e[2]), left_out_on_purpose=[q for q in r if q[2] in fine], missing=[q for q in r if q[2] not in fine]); print(f"{g.name}: {100*ok.mean():.2f} % of the visible points covered, {len(rep[g.name]['missing'])} parts missing or bent, {len(rep[g.name]['left_out_on_purpose'])} left out on purpose; paint direction error median {e[0]}, 80 % {e[1]}, 90 % {e[2]} degrees")
        for q in rep[g.name]['missing'][:60]: print('  %5d px %3.0f %%  %s (%s)' % (q[0]*4, 100*q[1], q[2], q[3]))
    (R/'reports/web_coverage.json').write_text(json.dumps(rep, indent=1), encoding='utf8')
if __name__ == '__main__': main()
