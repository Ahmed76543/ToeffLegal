"""Whole-bike renders of the MASTER in the calibrated frames with the studio light, next to the reference.
  blender -b --factory-startup -P src/refcal/fullview.py -- --frames 5,14,23,32 --out DIR [--size 1400] [--samples 32] [--style white|grey|dark] [--colour midnight_cyan]
  python  -I src/refcal/fullview.py --sheet DIR 5,23 out.png [Midnight_Cyan]        reference above model"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path[:0] = [str(HERE.parent), str(HERE), str(ROOT)]
try: import bpy
except ImportError: bpy = None
if bpy:
    import argparse, dev, studio, look
    p = argparse.ArgumentParser(); p.add_argument('--frames', default='5,14,23,32'); p.add_argument('--out', required=True); p.add_argument('--size', type=int, default=1400); p.add_argument('--samples', type=int, default=32); p.add_argument('--style', default='white'); p.add_argument('--colour', default=''); p.add_argument('--master', default=str(ROOT/'models/MT09_2024_MASTER.blend'))
    a = p.parse_args(sys.argv[sys.argv.index('--')+1:]); lock = dev.slot(); bpy.ops.wm.open_mainfile(filepath=a.master); s = studio.setup(a.style)
    if a.colour: import variants; variants.apply(a.colour)
    Path(a.out).mkdir(parents=True, exist_ok=True); cam = dev.camera(); c = s.cycles; c.samples = a.samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.device = 'CPU'
    r = s.render; r.resolution_x, r.resolution_y = a.size, round(a.size*1125/2000); r.resolution_percentage = 100; 
    for k in a.frames.split(','): dev.frame_pose(cam, int(k)); q = Path(a.out).resolve()/f'f{int(k):02d}{("_"+a.colour) if a.colour else ""}.png'; dev.write(q, studio.composite(dev.render(q.with_suffix('.tmp.png'), a.size, round(a.size*1125/2000), None, a.samples), a.style)); q.with_suffix('.tmp.png').unlink(missing_ok=True)
else:
    from PIL import Image
    from crop import path
    d, fr, out = Path(sys.argv[2]), [int(x) for x in sys.argv[3].split(',')], sys.argv[4]; ims = [Image.open(d/f'f{k:02d}.png') for k in fr]; w, h = ims[0].size; S = Image.new('RGB', (w*len(fr), 2*h), 'white')
    for i, (k, im) in enumerate(zip(fr, ims)): S.paste(Image.open(path(k)).convert('RGB').resize((w, h), Image.LANCZOS), (i*w, 0)); S.paste(im, (i*w, h))
    S.save(out); print(S.size)
