"""Resumable 360-degree series of the MT-09: constant camera, focal length and bike position, lights fixed to the bike, one picture per degree.

  blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P turntable.py -- [--colours midnight_cyan,icon_blue,tech_black] [--step 1 | --angles 0,45,90]
          [--style white|grey|dark] [--size 2000x1125] [--samples 96] [--transparent] [--out renders/360] [--minutes 0] [--force] [--list]

Angle: 0 = front, 90 = rider's right side, 180 = rear, 270 = left side. The camera is the calibrated one of the manufacturer's turntable (src/refcal/views.py): angle 90 lies
exactly over frame 5, every tenth degree over one of the 36 frames. Every picture is a full rendering, nothing is interpolated.
The batch can be stopped at any time: a picture gets its final name only when it is complete, finished pictures with the same model, materials, light and settings are
skipped on the next start, outdated ones are rendered again. --minutes N stops by itself after N minutes (exit code 0). Pictures come in the order 45, 15, 5, 1 degree, so an
unfinished series is already evenly spread. <out>/<colour>_<style>[_alpha]/series.json: angle, file, seconds and the fingerprint of the state.
"""
import argparse, datetime, hashlib, json, os, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent; sys.path[:0] = [str(ROOT), str(ROOT/'src'), str(ROOT/'src/refcal')]
import bpy
import dev, render, studio, variants
def order(angles): return sorted({int(q) % 360 for q in angles}, key=lambda q: (next(i for i, n in enumerate((45, 15, 5, 1)) if q % n == 0), q))
def fingerprint(master, a):
    h = hashlib.sha256()
    for f in (master, ROOT/'src/studio.py', ROOT/'src/materials.py', ROOT/'src/variants.py'): h.update(hashlib.sha256(Path(f).read_bytes()).digest())
    h.update(json.dumps([a.style, a.size, a.samples, a.transparent]).encode()); return h.hexdigest()[:16]
def main():
    p = argparse.ArgumentParser(); p.add_argument('--colours', default='midnight_cyan'); p.add_argument('--step', type=int, default=1); p.add_argument('--angles', default=''); p.add_argument('--style', default='white', choices=list(studio.STYLE)); p.add_argument('--size', default='2000x1125'); p.add_argument('--samples', type=int, default=96)
    p.add_argument('--transparent', action='store_true'); p.add_argument('--out', default=str(ROOT/'renders/360')); p.add_argument('--minutes', type=float, default=0); p.add_argument('--force', action='store_true'); p.add_argument('--list', action='store_true'); p.add_argument('--master', default=str(ROOT/'models/MT09_2024_MASTER.blend'))
    a = p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []); colours = a.colours.split(','); bad = [c for c in colours if c not in variants.VARIANTS]
    if bad: sys.exit('unknown colour '+', '.join(bad)+': '+' '.join(variants.VARIANTS))
    w, h = map(int, a.size.split('x')); assert abs(w/h-16/9) < .01, 'the calibrated camera needs 16:9'; F = order(a.angles.split(',') if a.angles else range(0, 360, a.step)); state = fingerprint(a.master, a); todo = []; t0 = time.time()
    for c in colours:
        d = Path(a.out).resolve()/f'{c}_{a.style}{"_alpha" if a.transparent else ""}'; d.mkdir(parents=True, exist_ok=True); J = d/'series.json'; S = json.loads(J.read_text('utf8')) if J.exists() else dict(bike='yamaha-mt-09-2024', colour=c, style=a.style, pictures={})
        todo += [(c, d, k) for k in F if a.force or S['pictures'].get(str(k), {}).get('state') != state or not (d/S['pictures'][str(k)]['file']).exists()]
    print(f'360: {len(F)*len(colours)-len(todo)} pictures ready, {len(todo)} to render, state {state}', flush=True)
    if a.list or not todo: return
    lock = dev.slot(); bpy.ops.wm.open_mainfile(filepath=a.master); s = studio.setup(a.style); render.device('cpu'); render.settings(a.samples, w, h, a.transparent); cam = dev.camera(); s.camera = cam; s.render.resolution_x, s.render.resolution_y = w, h; now = 'midnight_cyan'
    for n, (c, d, k) in enumerate(todo):
        if a.minutes and time.time()-t0 > a.minutes*60: print(f'360: time limit, {len(todo)-n} pictures left; start the same command again', flush=True); return
        if c != now: variants.apply(c); now = c
        dev.frame_pose(cam, 32+k/10); f = d/f'MT09_2024_{c}_{k:03d}.png'; sec, _ = render.render_one(f, 'CPU', a.style, a.transparent); J = d/'series.json'
        S = json.loads(J.read_text('utf8')) if J.exists() else dict(bike='yamaha-mt-09-2024', colour=c, style=a.style, pictures={}); S.update(size=a.size, samples=a.samples, transparent=a.transparent, direction='angle 0 = front, 90 = right side of the rider, 180 = rear, 270 = left side')
        S['pictures'][str(k)] = dict(file=f.name, seconds=round(sec, 1), state=state, date=datetime.datetime.now().isoformat(timespec='seconds')); S['pictures'] = dict(sorted(S['pictures'].items(), key=lambda q: int(q[0]))); T = J.with_suffix('.tmp'); T.write_text(json.dumps(S, indent=1), 'utf8'); os.replace(T, J)
        print(f'360: {n+1}/{len(todo)} {c} {k} deg {sec:.0f} s', flush=True)
if __name__ == '__main__': main()
