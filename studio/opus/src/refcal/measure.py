"""Measuring bench on the calibrated Yamaha 360-degree frames. All results: bike frame in mm (x fwd, y up, z right).

 measure.py crop  OUT.png FRAME x0 y0 x1 y1 [zoom] [colour] [grid] [gamma]     zoomed crop with pixel ticks
 measure.py multi OUT.png COLS ZOOM GRID HALF  f:u:v f:u:v ...                  contact sheet around points
 measure.py pick  FRAME u v [u v ...]      automatic 3D point per pixel (needs texture or edges; score>0.85 good)
 measure.py tri   f:u:v f:u:v [...]        3D point from the same feature seen in 2+ frames (rms<1 px good)
 measure.py proj  x y z [x y z ...]        pixel of 3D points in all frames where they are inside the image
 measure.py epi   OUT.png A:u:v B [zoom]   frame B with the line on which feature A:u:v must lie (ticks = depth in mm)
 measure.py section OUT.png x|y|z VALUE [thick=6] [a0 a1 b0 b1]   cut through the stereo cloud, 10/50 mm grid
 measure.py near  x y z [r=10]             cloud statistics around a point
frames: 5 right side, 14 rear, 23 left side, 32 front; +10 degrees per frame. colours Midnight_Cyan Icon_Blue Tech_Black
"""
import sys, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw
from functools import lru_cache
sys.path.insert(0, str(Path(__file__).parent))
import views
from views import project, ray, triangulate
from crop import crop, path
CL = Path(__file__).resolve().parents[2]/'references/cache/cloud.npz'
wrap = lambda k: (k-1) % 36+1
@lru_cache(None)
def img(k, c): return np.asarray(Image.open(path(wrap(k), c)).convert('L'), float)
def bil(I, q):
    x = np.clip(q[..., 0], 0, 1998.9); y = np.clip(q[..., 1], 0, 1123.9); i, j = x.astype(int), y.astype(int); a, b = x-i, y-j
    return (I[j, i]*(1-a)+I[j, i+1]*a)*(1-b)+(I[j+1, i]*(1-a)+I[j+1, i+1]*a)*b
def pick(k, uv):
    """plane sweep with planes facing the reference camera, 3 paint colours, 3 patch sizes"""
    uv = np.asarray(uv, float); o, d = ray(k, uv); res = []
    fwd = ray(k, (1000, 562.5))[1]; base = np.linalg.norm(o-np.array([0, 600, 0])); S = base+np.arange(-1150, 1150, 1.5)
    X = o+d*S[:, None]; ok = (abs(X[:, 0]) < 1130) & (abs(X[:, 2]) < 480) & (X[:, 1] > -5) & (X[:, 1] < 1290); S = S[ok]
    for W in (4, 8, 14):
        g = np.arange(-W, W+1, 1 if W < 14 else 2); off = np.stack(np.meshgrid(g, g), -1).reshape(-1, 2); q = uv+off; oo, dd = ray(k, q)
        depth = S*(d@fwd); P = oo+dd*(depth[:, None]/(dd@fwd))[..., None]; tot = np.zeros((len(S), 4))
        for c in ('Midnight_Cyan', 'Icon_Blue', 'Tech_Black'):
            T = bil(img(k, c), q); sd = T.std(); T = (T-T.mean())/(np.linalg.norm(T-T.mean())+3*len(T)**.5*.4)
            for n, j in enumerate((-1, 1, -2, 2)):
                v = bil(img(k+j, c), project(k+j, P)[0]); v = v-v.mean(1, keepdims=True); tot[:, n] += (v/(np.linalg.norm(v, axis=1, keepdims=True)+3*len(T)**.5*.4))@T/3
        s = np.max([(tot[:, 0]+tot[:, 2])/2, (tot[:, 1]+tot[:, 3])/2, tot.mean(1)], 0); i = s.argmax(); far = abs(S-S[i]) > 12; r = s[far].max()
        res.append((s[i], s[i]-r, X[ok][i], sd, W))
    return res
def main(a):
    c = a[0]
    if c == 'crop': crop(a[1], a[2], *map(int, a[3:7]), z=float(a[7]) if len(a) > 7 else 3, c=a[8] if len(a) > 8 else 'Midnight_Cyan', grid=int(a[9]) if len(a) > 9 else 50, gamma=float(a[10]) if len(a) > 10 else 1)
    elif c == 'multi':
        out, cols, z, g, h = a[1], int(a[2]), float(a[3]), int(a[4]), int(a[5]); ims = []
        for j in a[6:]:
            f, x, y = j.split(':')[:3]; x, y = int(float(x)), int(float(y)); crop(out, f, x-h, y-h, x+h, y+h, z, grid=g); m = Image.open(out).copy(); ImageDraw.Draw(m).text((4, m.height-12), 'frame '+f, fill=(0, 0, 255)); ims.append(m)
        w = ims[0].width+6; W = Image.new('RGB', (cols*w, -(-len(ims)//cols)*w), 'white')
        for i, m in enumerate(ims): W.paste(m, (i % cols*w, i//cols*w))
        W.save(out)
    elif c == 'pick':
        k = int(a[1]); v = list(map(float, a[2:]))
        for u in zip(v[::2], v[1::2]):
            r = pick(k, u); b = max(r, key=lambda t: t[0]+.5*min(t[1], .3)); alt = ' | '.join(f'{np.round(t[2], 1)} {t[0]:.2f}' for t in r)
            print(f'{u} -> {np.round(b[2], 1)} score {b[0]:.2f} margin {b[1]:.2f} contrast {b[3]:.0f}   [small|mid|large patch: {alt}]')
    elif c == 'tri':
        o = {}
        for j in a[1:]: f, u, v = j.split(':'); o[int(f)] = (float(u), float(v))
        X, e = triangulate(o); print(np.round(X, 1), 'rms px', round(e, 2))
    elif c == 'proj':
        v = np.array(list(map(float, a[1:]))).reshape(-1, 3)
        for X in v: print(X, ' '.join(f'{k}:{p[0]:.0f}:{p[1]:.0f}' for k in range(1, 37) for p in [project(k, X)[0]]))
    elif c == 'epi':
        A, u, v = a[2].split(':'); B = int(a[3]); z = float(a[4]) if len(a) > 4 else 2; o, d = ray(int(A), (float(u), float(v))); base = np.linalg.norm(o-np.array([0, 600, 0])); P = []
        for s in np.arange(base-1150, base+1150, 10):
            X = o+d*s
            if abs(X[0]) < 1130 and abs(X[2]) < 480 and -5 < X[1] < 1290: P.append((X, project(B, X)[0]))
        uv = np.array([p[1] for p in P]); x0, y0 = np.floor(uv.min(0)-40).astype(int); x1, y1 = np.ceil(uv.max(0)+40).astype(int); crop(a[1], B, int(x0), int(y0), int(x1), int(y1), z); im = Image.open(a[1]); D = ImageDraw.Draw(im)
        for i, (X, q) in enumerate(P):
            x, y = (q[0]-x0)*z, (q[1]-y0)*z; D.ellipse([x-1, y-1, x+1, y+1], fill=(255, 0, 255))
            if i % 10 == 0: D.line([x, y-8, x, y+8], fill=(0, 0, 255)); D.text((x+2, y+8), f'{X[0]:.0f},{X[1]:.0f},{X[2]:.0f}', fill=(0, 0, 255))
        im.save(a[1])
    elif c == 'section':
        ax = 'xyz'.index(a[2]); val = float(a[3]); t = float(a[4]) if len(a) > 4 else 6; C = np.load(CL); p = C['p']; m = abs(p[:, ax]-val) < t/2; i, j = {0: (2, 1), 1: (0, 2), 2: (0, 1)}[ax]; q = p[m]; col = C['rgb'][m]
        b = list(map(float, a[5:9])) if len(a) > 8 else [q[:, i].min()-10, q[:, i].max()+10, q[:, j].min()-10, q[:, j].max()+10]; z = min(1500/(b[1]-b[0]), 1200/(b[3]-b[2])); im = Image.new('RGB', (int((b[1]-b[0])*z), int((b[3]-b[2])*z)), 'white'); D = ImageDraw.Draw(im)
        for g in range(int(b[0]//10*10), int(b[1])+1, 10): D.line([((g-b[0])*z, 0), ((g-b[0])*z, im.height)], fill=(170, 170, 200) if g % 50 == 0 else (232, 232, 240)); g % 50 or D.text(((g-b[0])*z+2, 2), str(g), fill=(0, 0, 200))
        for g in range(int(b[2]//10*10), int(b[3])+1, 10): D.line([(0, (b[3]-g)*z), (im.width, (b[3]-g)*z)], fill=(170, 170, 200) if g % 50 == 0 else (232, 232, 240)); g % 50 or D.text((2, (b[3]-g)*z+1), str(g), fill=(0, 0, 200))
        for r, k in zip(q, col): x, y = (r[i]-b[0])*z, (b[3]-r[j])*z; D.ellipse([x-1.5, y-1.5, x+1.5, y+1.5], fill=tuple(int(v) for v in k*.8))
        im.save(a[1]); print(m.sum(), 'points; axes', 'xyz'[i], 'right,', 'xyz'[j], 'up')
    elif c == 'near':
        C = np.load(CL); X = np.array(list(map(float, a[1:4]))); r = float(a[4]) if len(a) > 4 else 10; m = np.linalg.norm(C['p']-X, axis=1) < r; q = C['p'][m]; print(m.sum(), 'points', 'median', np.round(np.median(q, 0), 1), 'normal', np.round(C['n'][m].mean(0), 2), 'spread', np.round(q.std(0), 1)) if m.any() else print('none')
if __name__ == '__main__': main(sys.argv[1:]) if len(sys.argv) > 1 else print(__doc__)
