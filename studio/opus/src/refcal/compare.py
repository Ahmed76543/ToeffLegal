"""Silhouette comparison model <-> Yamaha frames and the accuracy report. Needs validate.py first.

  python -I src/refcal/compare.py [--tag TAG]     --tag: masks of `validate.py --cache TAG`; prints now vs. MASTER per module"""
import json, sys, numpy as np, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from PIL import Image
from scipy.ndimage import distance_transform_edt, label, binary_fill_holes, binary_closing
from crop import path
import views
ROOT = Path(__file__).resolve().parents[2]; C = ROOT/'references/cache'
def reference_mask(k):
    a = np.asarray(Image.open(path(k)).convert('RGB').resize((1000, 562), Image.BOX), float); lum = a.min(2); m = lum < 236
    g = views.project(k, np.array([[x, 0, z] for x in (-1100, 1100) for z in (-300, 300)]))[0][:, 1].min()/2       # ground shadow: grey and soft, below the nearest ground line
    yy = np.arange(562)[:, None]; sh = (yy > g-12) & (a.max(2)-a.min(2) < 12) & (lum > 60); m &= ~sh; l, n = label(~m); s = np.bincount(l.ravel()); small = s < 25; small[0] = False; m |= small[l]; l, n = label(m); s = np.bincount(l.ravel()); s[0] = 0; return l == s.argmax()
def attribute(k, r, m, P, err, f):
    """assign every silhouette error pixel to a module: model-only pixels by the nearest projected model point (z-buffer),
    reference-only pixels (missing geometry) by the nearest model pixel"""
    uv, z = views.project(k, P['p']); uv = np.round(uv/2).astype(int); ok = (uv[:, 0] >= 0) & (uv[:, 0] < 1000) & (uv[:, 1] >= 0) & (uv[:, 1] < 562)
    uv, z, mod = uv[ok], z[ok], P['m'][ok]; o = np.argsort(-z); lab = np.full((562, 1000), -1, np.int32); lab[uv[o, 1], uv[o, 0]] = mod[o]      # nearest point written last
    known = (lab >= 0) & m
    if not known.any(): return
    idx = distance_transform_edt(~known, return_indices=True)[1]; full = lab[idx[0], idx[1]]
    for name, sel in (('model_only', m & ~r), ('ref_only', r & ~m)):
        cnt = np.bincount(full[sel], minlength=len(P['names']))
        for i in np.nonzero(cnt)[0]: e = err.setdefault(P['names'][i], {}); e.setdefault(k, [0, 0])[0 if name == 'model_only' else 1] += round(float(cnt[i]*f*f))
def main():
    tag = sys.argv[sys.argv.index('--tag')+1] if '--tag' in sys.argv else ''; D = C/'quick'/tag if tag else C; REP = D/'validation.json' if tag else ROOT/'reports/validation.json'
    M = np.load(D/'model_masks.npz'); rows = []; V = ROOT/'renders/qa'; V.mkdir(parents=True, exist_ok=True); err = {}; P = None
    if (D/'model_points.npz').exists():
        q = np.load(D/'model_points.npz'); names = sorted(set(q['module'].tolist())); P = dict(p=q['p'].astype(float), m=np.searchsorted(names, q['module']), names=names)
    for k in sorted(int(x[1:]) for x in M.files):      # all 36 for the official figures, a subset in quick tests
        r, m = reference_mask(k), M[f'm{k}'] > 127; iou = (r & m).sum()/(r | m).sum(); edge = lambda q: q & ~(np.roll(q, 1, 0) & np.roll(q, -1, 0) & np.roll(q, 1, 1) & np.roll(q, -1, 1)); er, em = edge(r), edge(m); f = 2*views.P[3]/views.P[0]
        d1, d2 = distance_transform_edt(~er)[em]*f, distance_transform_edt(~em)[er]*f; d = np.r_[d1, d2]; rows.append(dict(frame=k, iou=round(float(iou), 4), mean_mm=round(float(d.mean()), 2), p95_mm=round(float(np.percentile(d, 95)), 1), max_mm=round(float(d.max()), 1)))
        if P is not None: attribute(k, r, m, P, err, f)
        o = np.full(r.shape+(3,), 255, np.uint8); o[r & m] = (205, 210, 214); o[r & ~m] = (220, 40, 40); o[m & ~r] = (40, 80, 230); Image.fromarray(o).save((D if tag else V)/f'silhouette_{k:02d}.png')
    rep = json.loads(REP.read_text(encoding='utf8')); rep['silhouettes'] = rows; s = {q: round(float(np.mean([r[q] for r in rows])), 4) for q in ('iou', 'mean_mm', 'p95_mm')}; rep['silhouette_mean'] = s; rep['silhouette_error_by_module_mm2'] = dict(columns=['model_only', 'ref_only'], note='area per frame at the bike, mm2; model_only = surplus geometry, ref_only = missing geometry', modules={mo: dict(total=[sum(v[0] for v in fr.values()), sum(v[1] for v in fr.values())], frames={str(kk): v for kk, v in sorted(fr.items())}) for mo, fr in sorted(err.items())}); REP.write_text(json.dumps(rep, indent=1, ensure_ascii=False), encoding='utf8'); print(s)
    if not tag: print('worst', sorted(rows, key=lambda r: r['iou'])[:5]); return rep
    base = json.loads((ROOT/'reports/validation.json').read_text(encoding='utf8')); print(f'MASTER, same {len(rows)} frames', {q: round(float(np.mean([r[q] for r in base.get("silhouettes", []) if f"m{r['frame']}" in M.files])), 4) for q in ('iou', 'mean_mm', 'p95_mm')}); b0 = base.get('silhouette_error_by_module_mm2', {}).get('modules', {})
    for mo, e in rep['silhouette_error_by_module_mm2']['modules'].items(): o = [sum(v[i] for kk, v in b0.get(mo, {}).get('frames', {}).items() if f'm{kk}' in M.files) for i in (0, 1)]; print(f"  {mo:12s} surplus {o[0]:8d} -> {e['total'][0]:8d}   missing {o[1]:8d} -> {e['total'][1]:8d} mm2")
    f0 = {r['frame']: r['iou'] for r in base.get('silhouettes', [])}; print('  frames worse by > .002:', [(r['frame'], round(r['iou']-f0[r['frame']], 4)) for r in rows if r['frame'] in f0 and r['iou'] < f0[r['frame']]-.002]); return rep
if __name__ == '__main__': main()
