"""How close to 1 can the silhouette IoU get with this method? The reference masks take every half-resolution pixel that is not almost white (min channel < 236), so an
edge pixel counts from about 9 % coverage; the model masks count it from 50 %. This script removes from each reference mask only those outline pixels that are less than half
covered (min channel >= 145) and compares the result with the full mask: the value a perfect model would reach.   python -I scripts/mask_ceiling.py -> reports/mask_ceiling.json
The masks and the measure in src/refcal/compare.py stay unchanged; nothing here enters the validation figures."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
R = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(R/'src/refcal'), str(R/'src')]
import compare, views
from crop import path
from scipy.ndimage import distance_transform_edt
edge = lambda q: q & ~(np.roll(q, 1, 0) & np.roll(q, -1, 0) & np.roll(q, 1, 1) & np.roll(q, -1, 1)); I, D = [], []; f = 2*views.P[3]/views.P[0]
for k in range(1, 37):
    m = compare.reference_mask(k); lum = np.asarray(Image.open(path(k)).convert('RGB').resize((1000, 562), Image.BOX), float).min(2); e = m & ~(edge(m) & (lum >= 145)); I.append(e.sum()/m.sum())
    a, b = edge(m), edge(e); D.append(np.r_[distance_transform_edt(~a)[b], distance_transform_edt(~b)[a]].mean()*f)
r = dict(iou_ceiling=round(float(np.mean(I)), 4), edge_floor_mm=round(float(np.mean(D)), 2), pixel_mm=round(float(f), 2), frames=36); (R/'reports/mask_ceiling.json').write_text(json.dumps(r, indent=1), encoding='utf8'); print(r)
