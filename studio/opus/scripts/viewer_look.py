"""Calibrates the material factors of the web model in the real viewer of the website against the press photos.

The viewer lights the bike with its own HDR room, lamps and tone mapping. Values that match the photos in Blender's studio are too dark or
too blue there. This tool measures the median display colour of every material in the viewer (8 directions) and in the photos (12 frames)
and writes corrected glTF factors to data/web_look.json. Exports, finished GLBs (pack_glb.py --retune) and data/color_variants.json use them.

  python -I scripts/viewer_look.py prepare       writes L_ID.glb (one flat colour per material) and L_<colour>.glb to .bench/models
  python -I scripts/viewer_bench.py              then open in a browser (90 s, stores 32 pictures in .bench/shots):
      http://127.0.0.1:8123/bench.html?glb=L_ID.glb&still=1&views=8&save=L_ID&queue=L_midnight_cyan,L_icon_blue,L_tech_black
  python -I scripts/viewer_look.py fit           compares, writes better factors and new test files; repeat until nothing changes
  python -I scripts/viewer_look.py report        compares only and stores reports/viewer_look.json
"""
import sys, json, itertools
from pathlib import Path
import numpy as np
from PIL import Image
R = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(R), str(R/'src/refcal')]
import pack_glb
B = R/'.bench'; LOOK = R/'data/web_look.json'; BASE = R/'data/web_base.json'; SRC = R/'models/MT09_2024_WEB.glb'; COL = dict(midnight_cyan='Midnight_Cyan', icon_blue='Icon_Blue', tech_black='Tech_Black'); EXPOSURE = 1.21; VIEWS = 8; TINT = .06; FIRST = (VIEWS-1, 0, 1)          # the opening view of the website and its neighbours count twice
KEEP = {'mirror', 'led', 'lens', 'optic', 'smoke', 'reflector', 'amber', 'red', 'print', 'white', 'oil', 'silver', 'chrome', 'weld'}      # mirror images, lamps and very small areas: values of materials.py stay
lin = lambda v: np.where(v <= .04045, v/12.92, ((v+.055)/1.055)**2.4); enc = lambda v: np.where(v <= .0031308, v*12.92, 1.055*np.maximum(v, 1e-9)**(1/2.4)-.055)
def lab(rgb):
    x = lin(np.asarray(rgb, float)/255)@np.array([[.4124, .3576, .1805], [.2126, .7152, .0722], [.0193, .1192, .9505]]).T/[.9505, 1, 1.089]; f = np.where(x > .008856, np.cbrt(x), 7.787*x+16/116); return np.stack([116*f[..., 1]-16, 500*(f[..., 0]-f[..., 1]), 200*(f[..., 1]-f[..., 2])], -1)
def tone(c):
    c = np.asarray(c, float)*EXPOSURE; x = c.min(-1, keepdims=True); return 255*enc(c-np.where(x < .08, x-6.25*x*x, .04))          # neutral tone mapping of three.js below its shoulder
def palette(n):
    C = np.array([c for c in itertools.product((0, .12, .32, .6), repeat=3) if max(c) > .2 and max(c)-min(c) > .1]); D = tone(C); pick = [int(np.argmax(D.sum(1)))]
    while len(pick) < n: pick.append(int(np.argmax([min(np.linalg.norm(D[i]-D[p]) for p in pick) for i in range(len(C))])))
    return C[pick], D[pick]
def start():
    """first values: those of materials.py and variants.py (data/web_base.json); metallic paint less mirror-like, because the viewer's room is dark where the photo studio is white"""
    out = json.loads(BASE.read_text('utf8')); out['midnight_cyan'] = {n: s for n, s in out['midnight_cyan'].items() if n not in KEEP}
    for c in out:
        for n in ('graphite', 'cowl'):
            if out[c][n]['metallicFactor'] > .5: out[c][n].update(metallicFactor=.75, roughnessFactor=.42)
    return out
def save(T): LOOK.write_text(json.dumps(dict(schemaVersion=1, note='glTF factors per colour and material, calibrated in the viewer of the website against the press photos (scripts/viewer_look.py). Written into every GLB by pack_glb.py; the other two colours are in color_variants.json.', colours={c: {n: {k: [round(x, 5) for x in v] if isinstance(v, list) else round(v, 4) for k, v in s.items()} for n, s in sorted(t.items())} for c, t in T.items()}), indent=1), encoding='utf8')
def table(): return json.loads(LOOK.read_text('utf8'))['colours']
def prepare():
    if not LOOK.exists(): save(start())
    T = table(); (B/'models').mkdir(parents=True, exist_ok=True)
    for c in COL: pack_glb.retune(SRC, B/f'models/L_{c}.glb', table={**T['midnight_cyan'], **T[c]})
    j, blob = pack_glb.read(SRC); C, _ = palette(len(j['materials']))
    for m, e in zip(j['materials'], C):
        for k in [k for k in m if k not in ('name', 'doubleSided')]: del m[k]
        m['pbrMetallicRoughness'] = dict(baseColorFactor=[0, 0, 0, 1], metallicFactor=1, roughnessFactor=1); m['emissiveFactor'] = e.tolist()
    for m in j['meshes']:
        for p in m['primitives']: p['attributes'].pop('COLOR_0', None)
    pack_glb.write(B/'models/L_ID.glb', j, blob)
def shot(n, k): return np.asarray(Image.open(B/f'shots/{n}_{k}.png').convert('RGBA')).astype(float)
def labels():
    j, _ = pack_glb.read(SRC); names = [m['name'] for m in j['materials']]; Z = B/'labels.npz'; last = B/f'shots/L_ID_{VIEWS-1}.png'
    if Z.exists() and Z.stat().st_mtime > last.stat().st_mtime: z = np.load(Z); return z['names'].tolist(), z['labels']
    _, D = palette(len(names)); out = []
    for k in range(VIEWS):
        a = shot('L_ID', k); d = np.stack([np.abs(a[..., :3]-p).max(-1) for p in D]); i = d.argmin(0); i[(np.take_along_axis(d, i[None], 0)[0] > 16) | (a[..., 3] < 254)] = -1; e = i.copy()
        for s in ((0, 1), (1, 0), (0, -1), (-1, 0)): e[np.roll(i, s, (0, 1)) != i] = -1
        out.append(e)
    np.savez_compressed(Z, names=names, labels=np.stack(out).astype(np.int8)); return names, np.stack(out)
def measure():
    import variantcal
    names, L = labels(); P = variantcal.collect(); print('labelled pixels', int((L >= 0).sum())); res = {}
    for c, ref in COL.items():
        S = np.stack([shot('L_'+c, k)[..., :3] for k in range(VIEWS)])
        for i, n in enumerate(names):
            v = np.concatenate([S[k][L[k] == i] for k in (*range(VIEWS), *FIRST)]); r = P.get((n, ref))
            if r is None or len(r) < 150 or len(v) < 600: continue
            res[c, n] = dict(px=len(v), view=np.percentile(v, (10, 50, 90), 0), ref=np.percentile(r, (10, 50, 90), 0))
    return res
def show(res, only=None):
    T = table()
    for c in COL:
        X = [(n, r) for (q, n), r in res.items() if q == c and (c == 'midnight_cyan' or n in T[c])]; w = np.array([r['px'] for _, r in X], float); d = np.array([lab(r['view'][1])-lab(r['ref'][1]) for _, r in X]); print(f"{c}: weighted median error dL {(w*abs(d[:, 0])).sum()/w.sum():.1f}  dC {(w*np.hypot(d[:, 1], d[:, 2])).sum()/w.sum():.1f}")
        for (n, r), e in sorted(zip(X, d), key=lambda t: -t[0][1]['px']): print(f"  {n:11s} {r['px']:7d}  photo {str(r['ref'][1].round().astype(int)):16s} L {' '.join('%3.0f' % x for x in lab(r['ref'])[:, 0])}   viewer {str(r['view'][1].round().astype(int)):16s} L {' '.join('%3.0f' % x for x in lab(r['view'])[:, 0])}   dL {e[0]:+5.1f}  dC {np.hypot(e[1], e[2]):4.1f}")
def fit(res):
    T = table(); O = start(); H = B/'look_history.json'; old = json.loads(H.read_text('utf8')) if H.exists() else {}; new = {}
    for (c, n), r in res.items():
        if n not in T[c]: continue
        s = T[c][n]; b = np.array(s['baseColorFactor'][:3]); v = lin(r['view'][1]/255); t = lin(r['ref'][1]/255); o = old.get(c+'/'+n)
        if n == 'ink' or n in KEEP: continue
        g = np.ones(3)*v                                                    # display value that comes from the base colour; the rest is gloss
        if o:
            db = b-np.array(o['b']); dv = v-np.array(o['v']); k = np.where(abs(db) > .002, dv/np.where(abs(db) > .002, db, 1), 0); g = np.where(k > 0, np.clip(k*b, .25*v, v), g)
        Y = lambda L: ((L+16)/116)**3; hi, top = lab(r['view'][2])[0], lab(r['ref'][2])[0]; f = np.clip(1+(t-v)/np.maximum(g, 1e-4), .4, 2.2)
        if hi > top+5: f = .5*f+.5*Y(top)/Y(hi)*np.ones(3) if (f > Y(top)/Y(hi)).all() else f                            # highlights brighter than in any photo: meet half way
        x = b*f; W = np.array([.2126, .7152, .0722]); h0 = np.array(O[c].get(n, s)['baseColorFactor'][:3]); h0 = h0/max(h0@W, 1e-6); h = x/(x@W)
        if np.ptp(h0) < .5: x = (x@W)*h0*np.clip(h/h0, 1-TINT, 1+TINT)                                                        # greys keep their hue: a full correction of the viewer's blue light turns them brown in the shade
        s['baseColorFactor'] = [*np.clip(x, .0015, .95).tolist(), s['baseColorFactor'][3]]; new[c+'/'+n] = dict(b=b.tolist(), v=v.tolist())
    save(T); H.write_text(json.dumps(new), encoding='utf8'); prepare()
if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'report'
    if mode == 'prepare': prepare(); print('written to', B/'models')
    else:
        res = measure(); show(res)
        if mode == 'fit': fit(res)
        else:
            (R/'reports/viewer_look.json').write_text(json.dumps({c: {n: dict(pixels=r['px'], photo=r['ref'].round().astype(int).tolist(), viewer=r['view'].round().astype(int).tolist(), dL=round(float(lab(r['view'][1])[0]-lab(r['ref'][1])[0]), 1)) for (q, n), r in res.items() if q == c} for c in COL}, indent=1), encoding='utf8')
