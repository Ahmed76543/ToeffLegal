"""Contact sheet of silhouette error regions: reference crop | same crop with missing (red) and surplus (blue) tint.
  python -I src/refcal/regionsheet.py out.png "19:1196,586" "5:1278,258" ... [--size 240] [--tag TAG]   (TAG = quick test, frames 2,5,8,...,35)"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from PIL import Image, ImageDraw
from crop import path
from compare import reference_mask, C
a = sys.argv[1:]; S = 240
if '--size' in a: i = a.index('--size'); S = int(a[i+1]); del a[i:i+2]
D = C
if '--tag' in a: i = a.index('--tag'); D = C/'quick'/a[i+1]; del a[i:i+2]
out, regs = a[0], a[1:]; M = np.load(D/'model_masks.npz'); cols = 3 if len(regs) > 4 else 2; W, H = 2*S+8, S+22; rows = -(-len(regs)//cols)
sheet = Image.new('RGB', (cols*W, rows*H), 'white'); d = ImageDraw.Draw(sheet)
for i, t in enumerate(regs):
    k, p = t.split(':'); k = int(k); x, y = (int(v) for v in p.split(',')); im = Image.open(path(k)).convert('RGB'); r = np.asarray(im, float)
    rm, m = reference_mask(k), M[f'm{k}'] > 127; up = lambda q: np.asarray(Image.fromarray((q*255).astype(np.uint8)).resize(im.size, Image.NEAREST)) > 127
    o = r.copy(); mi, su = up(rm & ~m), up(m & ~rm); o[mi] = o[mi]*.45+np.array((255, 30, 30))*.55; o[su] = o[su]*.45+np.array((30, 70, 255))*.55
    h = S//2; box = (x-h, y-h, x+h, y+h); X, Y = (i % cols)*W, (i//cols)*H
    sheet.paste(im.crop(box), (X, Y+18)); sheet.paste(Image.fromarray(o.astype(np.uint8)).crop(box), (X+S, Y+18)); d.text((X+3, Y+3), f'frame {k}  px {x},{y}', fill=(0, 0, 0))
sheet.save(out); print(sheet.size)
