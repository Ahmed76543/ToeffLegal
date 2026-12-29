"""Colours of the three factory paints per material, read from the 36 reference frames through the G-buffer (gbuffer.py).

  python -I src/refcal/variantcal.py [--frames 1,2,...]     prints 10/50/90 % of the display values (sRGB) per material and colour
"""
import sys, json
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from PIL import Image
from crop import path
G = Path(__file__).resolve().parents[2]/'references/cache/gbuf'; COL = ('Midnight_Cyan', 'Icon_Blue', 'Tech_Black'); FR = [2, 5, 8, 11, 14, 17, 20, 23, 26, 29, 32, 35]
def collect(frames=FR):
    """{(material, colour): display values n x 3} of the press photos; pixels within 2 px of a part edge and the background are left out"""
    P = json.loads((G/'parts.json').read_text('utf8')); mats = sorted({p[1] for p in P if p[1]}); mi = np.array([mats.index(p[1]) if p[1] else -1 for p in P]); acc = {}
    for k in frames:
        i = np.load(G/f'g{k:02d}.npz')['id']; m = mi[i]; e = np.zeros(i.shape, bool)
        for d in ((0, 1), (1, 0), (0, -1), (-1, 0), (0, 2), (2, 0), (0, -2), (-2, 0)): e |= np.roll(i, d, (0, 1)) != i
        m = np.where(e, -1, m)[:562]
        for c in COL:
            im = np.asarray(Image.open(path(k, c)).convert('RGB').resize((1000, 562), Image.BOX)).astype(float); bg = im.min(-1) > 236
            for j in np.unique(m[m >= 0]): acc.setdefault((mats[j], c), []).append(im[(m == j) & ~bg])
    return {k: np.concatenate(v) for k, v in acc.items()}
if __name__ == '__main__':
    acc = collect([int(k) for k in sys.argv[sys.argv.index('--frames')+1].split(',')] if '--frames' in sys.argv else FR); rows = []
    for n in sorted({k[0] for k in acc}):
        A = {c: acc[n, c] for c in COL if (n, c) in acc}
        if len(A) < 3 or min(map(len, A.values())) < 40: continue
        q = {c: np.percentile(a, (10, 50, 90), axis=0).round().astype(int) for c, a in A.items()}; d = max(np.abs(q[c][1]-q['Midnight_Cyan'][1]).max() for c in COL[1:]); rows.append((d, n, q, len(A['Icon_Blue'])))
    for d, n, q, k in sorted(rows, key=lambda t: -t[0]):
        if d >= 3: print(f'{n:11s} {k:6d} px  '+'  |  '.join(f'{c[:4]} '+' '.join(','.join(map(str, v)) for v in q[c]) for c in COL))
