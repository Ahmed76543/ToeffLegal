"""Farbabgleich: rendert das MASTER-Modell im Studio-Licht (studio.py, AgX) mit der kalibrierten Kamera einzelner
Yamaha-Bilder und vergleicht die Farbtöne in festen Messfeldern (Tank, Felge, Sitz, Auspuff ...).

1. blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/refcal/colourcal.py -- [--frames 1,5] [--samples 64] [--scale .5] [--style white]
2. python -I src/refcal/colourcal.py [--frames 1,5] [--scale .5]      (Auswertung mit PIL; Blender hat kein PIL)

Schreibt renders/qa/colour_XX.png (Referenz | Modell, Messfelder markiert) und reports/colour_calibration.json.
Die Yamaha-Bilder sind CG-Renderings mit unbekanntem Licht: der Vergleich zeigt relative Abweichungen
(Farbton, Sättigung, Helligkeit gegenüber den Nachbarflächen), keine absoluten Albedo-Werte.
"""
import sys, json, argparse, colorsys, time
try:
    import bpy
except ImportError:
    bpy = None
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT/'src'), str(ROOT/'src/refcal')]
if bpy: import dev, studio
REF = ROOT/'references/yamaha_press/2024-Yamaha-MT09-EU-Midnight_Cyan-360-Degrees-%03d-03.jpg'
# Messfelder in Pixeln des 2000 x 1125-Bildes: (x0, y0, x1, y1), material
BOX = {5: dict(tank_mid=((1030, 405, 1060, 435), 'graphite'), tank_side=((1075, 450, 1110, 470), 'graphite'), seat=((760, 430, 820, 455), 'seat'),
               tyre=((335, 700, 350, 760), 'rubber'), rim=((374, 745, 384, 790), 'rim'), rim_front=((1325, 740, 1336, 800), 'rim'),
               disc=((1570, 745, 1590, 790), 'disc'), engine_cover=((940, 670, 965, 700), 'cover'), exhaust_mid=((1050, 850, 1100, 865), 'exhaust'),
               exhaust_bronze=((1170, 845, 1200, 865), 'bronze'), stripe=((1210, 425, 1222, 440), 'stripe'), fork=((1340, 440, 1350, 460), 'fork'),
               frame=((985, 515, 1020, 535), 'frame'), swingarm=((690, 720, 730, 750), 'swingarm')),
       1: dict(tank_mid=((945, 400, 965, 420), 'graphite'), tank_top=((985, 340, 1010, 352), 'graphite'), rim=((528, 740, 536, 790), 'rim'),
               bronze=((1120, 850, 1150, 870), 'bronze'), seat=((790, 420, 830, 440), 'seat'), radiator=((1060, 580, 1080, 620), 'radiator'))}


# fields where the geometry of the current model differs from the reference (no colour information)
SUSPECT = {1: ('tank_mid', 'tank_top'), 5: ('exhaust_mid', 'rim_front')}


def stats(a):
    m = np.median(a.reshape(-1, 3), 0); h, l, s = colorsys.rgb_to_hls(*(m/255)); return dict(rgb=[int(round(v)) for v in m], hue=round(h*360, 1), light=round(l, 3), sat=round(s, 3))


def main():
    p = argparse.ArgumentParser(); p.add_argument('--master', default=str(ROOT/'models/MT09_2024_MASTER.blend')); p.add_argument('--frames', default='1,5')
    p.add_argument('--samples', type=int, default=64); p.add_argument('--scale', type=float, default=.5); p.add_argument('--style', default='white')
    for k in ('exposure', 'key', 'hdri', 'rim'): p.add_argument('--'+k, type=float)
    p.add_argument('--look'); p.add_argument('--remat', default='', help='rebuild these materials from materials.SPEC (comma list, all = every material)'); p.add_argument('--tag', default='')
    a = p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ([] if bpy else sys.argv[1:]))
    frames = list(map(int, a.frames.split(','))); w, h = int(2000*a.scale), int(1125*a.scale)
    if bpy:
        lock = dev.slot(); bpy.ops.wm.open_mainfile(filepath=a.master)
        for k in ('exposure', 'key', 'hdri', 'rim', 'look'):
            if getattr(a, k) is not None: studio.STYLE[a.style][k] = getattr(a, k)
        if a.remat:
            import materials
            for name in (list(materials.SPEC) if a.remat == 'all' else a.remat.split(',')):
                old = bpy.data.materials.get(name)
                if old: new = materials.make(name); old.user_remap(new); bpy.data.materials.remove(old); new.name = name
        s = studio.setup(a.style)
        s.cycles.samples = a.samples; s.cycles.device = 'CPU'; s.cycles.use_denoising = True; c = dev.camera()
        for k in frames:
            dev.frame_pose(c, k); out = ROOT/f'renders/qa/colour_{k:02d}{a.tag}_model.png'
            r = s.render; r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100; r.image_settings.file_format = 'PNG'; r.filepath = str(out)
            t0 = time.time(); bpy.ops.render.render(write_still=True); print(f'frame {k}: {time.time()-t0:.0f} s', flush=True)
        return
    from PIL import Image, ImageDraw
    res = {}
    for k in frames:
        out = ROOT/f'renders/qa/colour_{k:02d}{a.tag}_model.png'
        ref = Image.open(str(REF) % k).convert('RGB').resize((w, h), Image.LANCZOS); mod = Image.open(out).convert('RGB')
        A, M = np.asarray(ref).astype(float), np.asarray(mod).astype(float); rows = {}
        for name, ((x0, y0, x1, y1), mat) in BOX.get(k, {}).items():
            q = [int(round(v*a.scale)) for v in (x0, y0, x1, y1)]; q[2] = max(q[2], q[0]+2); q[3] = max(q[3], q[1]+2)
            ra, ma = stats(A[q[1]:q[3], q[0]:q[2]]), stats(M[q[1]:q[3], q[0]:q[2]])
            rows[name] = dict(material=mat, reference=ra, model=ma, light_ratio=round(ma['light']/max(ra['light'], 1e-3), 3), hue_diff=round((ma['hue']-ra['hue']+180) % 360-180, 1), sat_diff=round(ma['sat']-ra['sat'], 3))
            print(f"  {name:15s} ref {ra['rgb']} H{ra['hue']:5.0f} S{ra['sat']:.2f} L{ra['light']:.2f} | model {ma['rgb']} H{ma['hue']:5.0f} S{ma['sat']:.2f} L{ma['light']:.2f}", flush=True)
        dl = [abs(r['model']['light']-r['reference']['light']) for n, r in rows.items() if n not in SUSPECT.get(k, ())]; ds = [r['sat_diff'] for r in rows.values() if r['material'] in ('rim', 'stripe')]
        print(f"  frame {k}: mean |dL| {np.mean(dl):.3f} over {len(dl)} fields, cyan saturation diff {np.mean(ds) if ds else 0:+.3f}", flush=True)
        sheet = Image.new('RGB', (2*w, h)); sheet.paste(ref, (0, 0)); sheet.paste(mod, (w, 0)); d = ImageDraw.Draw(sheet)
        for name, ((x0, y0, x1, y1), mat) in BOX.get(k, {}).items():
            for off in (0, w): d.rectangle([x0*a.scale+off, y0*a.scale, x1*a.scale+off, y1*a.scale], outline=(255, 0, 0))
        sheet.save(ROOT/f'renders/qa/colour_{k:02d}{a.tag}.png'); res[k] = rows
    (ROOT/f'reports/colour_calibration{a.tag}.json').write_text(json.dumps(dict(generated=time.strftime('%Y-%m-%d %H:%M'), style=a.style, samples=a.samples, frames=res), indent=1, ensure_ascii=False), encoding='utf-8')


if __name__ == '__main__':
    main()
