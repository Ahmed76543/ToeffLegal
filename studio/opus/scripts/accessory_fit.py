"""Measures how far every visible accessory of the website stands off the bike, for the current website model and the new GLB.
  python -I scripts/accessory_fit.py [models/MT09_2024_WEB.glb]        -> reports/accessory_fit.json, table on stdout
Each accessory is split into its separate clusters (left, right, …); the gap of a cluster is the smallest distance between its surface and the visible
bike nodes. A gap above 3 mm means: this cluster floats. Reads the website, changes nothing there."""
import json, shutil, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
R = Path(__file__).resolve().parents[1]; SITE = R.parents[1]; JOIN = 10.; TOL = 3.0
def sample(v, f, step=2.5):
    """points on the triangles about every step mm (vertices included)"""
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; area = np.linalg.norm(np.cross(b-a, c-a), axis=1)/2; n = np.minimum(np.ceil(area/step**2*2).astype(int), 4000); i = np.repeat(np.arange(len(f)), n)
    rng = np.random.default_rng(1); r = rng.random((len(i), 2)); s = np.sqrt(r[:, :1]); return np.vstack([v[np.unique(f)], a[i]*(1-s)+b[i]*s*(1-r[:, 1:])+c[i]*s*r[:, 1:]])
def clusters(v, f, join=2.3):
    q, inv = np.unique(np.round(v), axis=0, return_inverse=True); inv = inv.ravel(); g = inv[f]; e = np.vstack([g[:, :2], g[:, 1:]]); p = cKDTree(q).query_pairs(join, output_type='ndarray'); e = np.vstack([e, p])
    return connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(q), len(q))), directed=False)[1][inv]
def measure(glb):
    with tempfile.TemporaryDirectory() as d:
        r = subprocess.run([shutil.which('node') or 'node', str(R/'scripts/accessory_fit.mjs'), str(glb), d+'/fit', str(SITE).replace('\\', '/')], capture_output=True, text=True, encoding='utf8')
        if r.returncode: raise SystemExit(r.stderr[-1500:])
        J = json.loads(Path(d+'/fit.json').read_text(encoding='utf8')); B = Path(d+'/fit.bin').read_bytes()
    arr = lambda p: (np.frombuffer(B, np.float32, p['v'][1], p['v'][0]).reshape(-1, 3).astype(float), np.frombuffer(B, np.uint32, p['f'][1], p['f'][0]).reshape(-1, 3).astype(int))
    never = set(J['nodes'])-{n for it in J['items'] for n in it['hidden']}; fam = {}          # one tree for everything that is never hidden, one per exchangeable group
    for n in J['nodes']: fam.setdefault('' if n in never else n.split('__')[0]+('' if n.count('__') < 2 else '__'+n.split('__')[1]), []).append(n)
    T = {}
    for g, L in fam.items(): P = [sample(*arr(J['nodes'][n])) for n in L]; T[g] = (cKDTree(np.vstack(P)), np.repeat(np.arange(len(L)), [len(p) for p in P]), L)
    out = {}
    for it in J['items']:
        V, F, o = [], [], 0
        for p in it['parts']: v, f = arr(p); V.append(v); F.append(f+o); o += len(v)
        V, F = np.vstack(V), np.vstack(F); lab = clusters(V, F); S = []; hid = set(it['hidden'])
        for k in np.unique(lab):
            f = F[lab[F[:, 0]] == k]
            if not len(f): continue
            s = sample(V, f, 4.); best = (1e9, None, None)
            for g, (t, own, L) in T.items():
                if L[0] in hid: continue
                dist, j = t.query(s, distance_upper_bound=min(best[0], 400.), workers=4); i = int(np.argmin(dist))
                if dist[i] < best[0]: best = (float(dist[i]), L[own[j[i]]], s[i].round(1).tolist())
                if best[0] < .8: break
            S.append(dict(gap_mm=round(best[0], 1), node=best[1], at_mm=best[2], pts=s))
        own = list(range(len(S))); tr = [cKDTree(c['pts']) for c in S]                     # parts of one accessory closer than JOIN count as fixed to each other (a rod inside a sleeve does not touch it)
        def root(i):
            while own[i] != i: i = own[i]
            return i
        for i in range(len(S)):
            for j in range(i):
                if root(i) != root(j) and np.isfinite(tr[i].query(S[j]['pts'], distance_upper_bound=JOIN)[0]).any(): own[root(i)] = root(j)
        Q = {}
        for i, c in enumerate(S): Q.setdefault(root(i), []).append(c)
        S = []
        for q in Q.values(): c = min(q, key=lambda c: c['gap_mm']); P = np.vstack([c['pts'] for c in q]); S.append(dict(gap_mm=c['gap_mm'], node=c['node'], at_mm=c['at_mm'], centre_mm=P.mean(0).round(1).tolist(), size_mm=np.ptp(P, axis=0).round(1).tolist()))
        out[it['key']] = dict(slot=it['slot'], label=it['label'], variant=it['variant'], clusters=sorted(S, key=lambda c: -c['gap_mm']))
    return out
def main():
    new = Path(sys.argv[1]) if len(sys.argv) > 1 else R/'models/MT09_2024_WEB.glb'; old = SITE/'toeffcheck/img/studio/mt09.glb'; A, N = measure(old), measure(new); G = {}
    for k, n in N.items(): G.setdefault((n['slot'], n['variant']), []).append((n, A.get(k)))
    rows = []
    for (slot, var), L in sorted(G.items(), key=lambda q: -max(c['gap_mm'] for c in q[1][0][0]['clusters'])):
        n, a = L[0]; w = n['clusters'][0]; rows.append(dict(slot=slot, variant=var, articles=len(L), example=n['label'], worst_gap_new_mm=w['gap_mm'], worst_gap_old_mm=a['clusters'][0]['gap_mm'] if a else None, floating_clusters_new=sum(c['gap_mm'] > TOL for c in n['clusters']), floating_clusters_old=sum(c['gap_mm'] > TOL for c in a['clusters']) if a else None, where=w))
    (R/'reports/accessory_fit.json').write_text(json.dumps(dict(tolerance_mm=TOL, model=new.name, compared_with='toeffcheck/img/studio/mt09.glb', groups=rows, articles=N), indent=1, ensure_ascii=False), encoding='utf8')
    bad = [r for r in rows if r['worst_gap_new_mm'] > TOL]; print(f'{len(N)} accessories, {len(rows)} variants, floating more than {TOL} mm: new {len(bad)}, old {sum((r["worst_gap_old_mm"] or 0) > TOL for r in rows)}')
    for r in bad: print(f"{r['slot']:16s} {str(r['variant']):14s} new {r['worst_gap_new_mm']:6.1f} ({r['floating_clusters_new']})  old {r['worst_gap_old_mm']:6.1f} ({r['floating_clusters_old']})  at {r['where']['at_mm']} -> {r['where']['node']}")
if __name__ == '__main__': main()
