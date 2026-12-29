"""Localises the silhouette errors: connected error regions per frame with nearest part and approximate bike position (mm).

  python -I src/refcal/locate.py [--tag TAG] [--module tail] [--frames 5,14,23,32] [--top 40] [--min-thick 6]
  --tag: masks of `validate.py --cache TAG` instead of the MASTER

Same masks as compare.py (nothing is re-tuned here). 'missing' = the reference shows material, the model does not;
'surplus' = the model shows material, the reference does not. thick = largest inscribed width of the region in mm.
Position: 3D point of the nearest visible model sample, i.e. a hint where to look, not a measurement.
"""
import argparse, json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from scipy.ndimage import distance_transform_edt, label, find_objects
import views
from compare import reference_mask, C, ROOT


def regions(k, r, m, Q, f, min_thick):
    uv, z = views.project(k, Q['p'].astype(float)); uv = np.round(uv/2).astype(int)
    ok = np.nonzero((uv[:, 0] >= 0) & (uv[:, 0] < 1000) & (uv[:, 1] >= 0) & (uv[:, 1] < 562))[0]; o = ok[np.argsort(-z[ok])]
    idx = np.full((562, 1000), -1, np.int64); idx[uv[o, 1], uv[o, 0]] = o; known = (idx >= 0) & m
    near = distance_transform_edt(~known, return_indices=True)[1]; full = idx[near[0], near[1]]; out = []
    for kind, sel in (('missing', r & ~m), ('surplus', m & ~r)):
        l, n = label(sel, np.ones((3, 3)))
        for i, sl in enumerate(find_objects(l), 1):
            c = np.pad(l[sl] == i, 1); d = distance_transform_edt(c); t = 2*d.max()*f
            if t < min_thick: continue
            yx = np.unravel_index(d.argmax(), d.shape); y, x = yx[0]-1+sl[0].start, yx[1]-1+sl[1].start; q = full[y, x]
            part = str(Q['part'][q]) if 'part' in Q else str(Q['module'][q])
            out.append(dict(frame=k, kind=kind, part=part, area_mm2=int(c.sum()*f*f), thick_mm=round(float(t), 1), px=[int(2*x), int(2*y)], box_px=[int(2*v) for v in (sl[1].start, sl[0].start, sl[1].stop, sl[0].stop)], xyz=[int(v) for v in Q['p'][q]]))
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--module', default=''); ap.add_argument('--frames', default=''); ap.add_argument('--top', type=int, default=40); ap.add_argument('--min-thick', type=float, default=6.); ap.add_argument('--tag', default=''); a = ap.parse_args(); D = C/'quick'/a.tag if a.tag else C
    M = np.load(D/'model_masks.npz'); Q = dict(np.load(D/'model_points.npz')); f = 2*views.P[3]/views.P[0]; R = []
    for k in ([int(x) for x in a.frames.split(',')] if a.frames else sorted(int(x[1:]) for x in M.files)): R += regions(k, reference_mask(k), M[f'm{k}'] > 127, Q, f, a.min_thick)
    if not a.frames and not a.module and not a.tag: (ROOT/'reports/silhouette_regions.json').write_text(json.dumps(R), encoding='utf-8')
    for mod in a.module.split(','):
      if mod: print('==', mod)
      G = {}
      for r in R:
          if r['part'].startswith(mod): G.setdefault((r['part'], r['kind']), []).append(r)
      rows = sorted(G.items(), key=lambda t: -sum(q['area_mm2']*q['thick_mm'] for q in t[1]))
      for (part, kind), q in rows[:a.top]:
        b = max(q, key=lambda r: r['area_mm2']*r['thick_mm']); print(f"{part:36s} {kind:8s} {len({r['frame'] for r in q}):2d} views {sum(r['area_mm2'] for r in q):7d} mm2  worst f{b['frame']:02d} {b['thick_mm']:5.1f} mm px {b['px']} near {b['xyz']}")


if __name__ == '__main__':
    main()
