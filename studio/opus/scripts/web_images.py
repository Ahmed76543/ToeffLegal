"""WebP copies of the renderings for the website; the PNG masters stay untouched, finished copies are skipped.
  python -I scripts/web_images.py renders/360 [--width 1600] [--quality 84] [--out renders/360_web]"""
import argparse, json, sys
from pathlib import Path
from PIL import Image
p = argparse.ArgumentParser(); p.add_argument('src'); p.add_argument('--width', type=int, default=1600); p.add_argument('--quality', type=int, default=84); p.add_argument('--out', default='')
a = p.parse_args(); src = Path(a.src); out = Path(a.out or str(src)+'_web'); n = size = png = 0
for f in sorted(src.rglob('*.png')):
    if '.part' in f.name or '.raw' in f.name or 'qa' in f.parts: continue
    g = out/f.relative_to(src).with_suffix('.webp'); png += f.stat().st_size
    if not g.exists() or g.stat().st_mtime < f.stat().st_mtime:
        g.parent.mkdir(parents=True, exist_ok=True); im = Image.open(f); im = im.convert('RGBA' if im.mode in ('RGBA', 'LA') else 'RGB')
        if im.width > a.width: im = im.resize((a.width, round(im.height*a.width/im.width)), Image.LANCZOS)
        t = g.with_suffix('.tmp'); im.save(t, 'WEBP', quality=a.quality, method=6); t.replace(g)
    n += 1; size += g.stat().st_size
print(json.dumps(dict(pictures=n, png_mb=round(png/1e6, 1), webp_mb=round(size/1e6, 2), webp_kb_each=round(size/1e3/max(n, 1), 1), folder=str(out))))
