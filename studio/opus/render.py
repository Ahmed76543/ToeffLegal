"""Studio renders of the MT-09 with Cycles.

  blender -b models/MT09_2024_MASTER.blend -P render.py -- --view front_right,side_right --size 3840x2160 --samples 256
          [--transparent] [--style white|grey|dark] [--out renders/] [--preview] [--force] [--device auto|gpu|cpu] [--modules ...]

--view      comma list or 'all' (full views: front_left front_right rear_left rear_right side_right side_left front rear;
            details: cockpit engine exhaust tank front_brake rear_drive)
--preview   quarter size, 32 samples, file suffix _preview (quick check)
--transparent  alpha background with the soft ground shadow (cut-outs for the website); otherwise pure white / even grey behind the bike
--colour    icon_blue | tech_black (src/variants.py; default midnight_cyan)
--device    cpu is the default: the six cores are three times faster than the integrated GPU of this computer
--modules   without a master file: append these cached modules (models/cache/<name>.blend), 'all' = every cache
Existing files are skipped unless --force. Times are appended to reports/render_times.json.
"""
import bpy, sys, os, json, time, argparse, datetime
import numpy as np
from pathlib import Path
ROOT = Path(__file__).resolve().parent; sys.path[:0] = [str(ROOT/'src')]
import studio
def device(kind):
    """GPU (HIP/OptiX/CUDA/oneAPI/Metal) when present and wanted, else CPU. Returns a label."""
    s = bpy.context.scene; s.cycles.device = 'CPU'
    if kind == 'cpu': return 'CPU'
    pr = bpy.context.preferences.addons['cycles'].preferences
    for t in ('HIP', 'OPTIX', 'CUDA', 'ONEAPI', 'METAL'):
        try: pr.compute_device_type = t; pr.get_devices()
        except Exception: continue
        g = [d for d in pr.devices if d.type == t]
        if g:
            for d in pr.devices: d.use = d.type == t           # GPU only: the 6 CPU cores stay free for the system
            s.cycles.device = 'GPU'; return f'GPU {t} '+', '.join(d.name for d in g)
    return 'CPU'
def settings(samples, w, h, transparent):
    s = bpy.context.scene; c = s.cycles; r = s.render
    c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .01 if samples >= 128 else .03; c.adaptive_min_samples = min(32, samples//4)
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'ACCURATE'; c.denoising_quality = 'HIGH'
    c.use_auto_tile = True; c.tile_size = 1024 if w*h > 2.5e6 else 2048; r.use_persistent_data = True; r.resolution_percentage = 100
    r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '16'; r.image_settings.compression = 40
def read_rgba(path):
    """display values 0..1, straight alpha, top row first. OpenImageIO, not bpy.data.images: Blender turns 16-bit PNGs into linear values on loading, the pictures came out far too dark"""
    import OpenImageIO as oiio
    c = oiio.ImageSpec(); c['oiio:UnassociatedAlpha'] = 1; q = oiio.ImageInput.open(str(path), c); a = np.asarray(q.read_image('float'), np.float32); q.close(); return a
def write_png(path, a):
    """8 bit per channel, RGB or RGBA (straight alpha)"""
    import OpenImageIO as oiio
    h, w, n = a.shape; s = oiio.ImageSpec(w, h, n, 'uint8'); s['oiio:UnassociatedAlpha'] = 1; s['oiio:ColorSpace'] = 'sRGB'; s['png:compressionLevel'] = 7; o = oiio.ImageOutput.create(str(path)); o.open(str(path), s)
    o.write_image(np.ascontiguousarray((np.clip(a, 0, 1)*255+.5).astype(np.uint8))); o.close()
def render_one(path, dev, style='white', transparent=False):
    """render the scene camera, compose over the background of the style (or keep the alpha channel with the light ground shadow), write under a temporary name and rename when complete"""
    tmp = path.with_name(path.stem+'.raw.png'); part = path.with_name(path.stem+'.part.png'); bpy.context.scene.render.filepath = str(tmp); t = time.time()
    try: bpy.ops.render.render(write_still=True)
    except RuntimeError as e:
        if not dev.startswith('GPU'): raise
        print('GPU render failed, falling back to CPU:', e); dev = device('cpu'); t = time.time(); bpy.ops.render.render(write_still=True)
    q = read_rgba(tmp); write_png(part, studio.shadow(q) if transparent else studio.composite(q, style)); tmp.unlink(); os.replace(part, path); return time.time()-t, dev
def log(entry):
    f = ROOT/'reports/render_times.json'; f.parent.mkdir(exist_ok=True); J = json.loads(f.read_text('utf8')) if f.exists() else []
    J.append(entry); f.write_text(json.dumps(J, indent=1), 'utf8')
if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--view', default='front_right'); p.add_argument('--size', default='3840x2160'); p.add_argument('--samples', type=int, default=256)
    p.add_argument('--transparent', action='store_true'); p.add_argument('--style', default='white', choices=list(studio.STYLE)); p.add_argument('--out', default=str(ROOT/'renders'))
    p.add_argument('--preview', action='store_true'); p.add_argument('--force', action='store_true'); p.add_argument('--device', default='cpu', choices=('auto', 'gpu', 'cpu')); p.add_argument('--modules', default='')
    p.add_argument('--dof', type=float, help='f-stop for depth of field also on full views'); p.add_argument('--exposure', type=float); p.add_argument('--colour', default='')
    a = p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    if a.modules:
        import dev as _dev
        bpy.ops.wm.read_factory_settings(use_empty=True)              # no default cube, camera or lamp
        names = sorted(f.stem for f in (ROOT/'models/cache').glob('*.blend') if f.stem != 'matball') if a.modules == 'all' else a.modules.split(',')
        for m in names: _dev.append(m)
        _dev.unify()
    views = studio.VIEWS if a.view == 'all' else a.view.split(','); w, h = map(int, a.size.split('x')); samples = a.samples
    if a.preview: w, h, samples = w//4, h//4, min(samples, 32)
    for v in views:
        if v not in studio.VIEWS: sys.exit(f'unknown view {v}: '+' '.join(studio.VIEWS))
    s = studio.setup(a.style)
    if a.colour: import variants; variants.apply(a.colour)
    if a.exposure is not None: s.view_settings.exposure = a.exposure
    dv = device('cpu' if a.device == 'cpu' else 'gpu'); settings(samples, w, h, a.transparent); out = Path(a.out).resolve(); out.mkdir(parents=True, exist_ok=True)
    for v in views:
        f = out/f'MT09_2024_{a.colour or "midnight_cyan"}_{v}_{a.style}{"_alpha" if a.transparent else ""}_{w}x{h}{"_preview" if a.preview else ""}.png'
        if f.exists() and not a.force and (not bpy.data.filepath or f.stat().st_mtime > Path(bpy.data.filepath).stat().st_mtime): print('skip (newer than the MASTER)', f.name); continue
        studio.camera(v, w, h, a.dof); sec, dv = render_one(f, dv, a.style, a.transparent)
        print(f'RENDERED {f.name} {sec:.1f} s on {dv}')
        log(dict(file=f.name, view=v, size=f'{w}x{h}', samples=samples, style=a.style, transparent=a.transparent, device=dv, seconds=round(sec, 1), blender=bpy.app.version_string, date=datetime.datetime.now().isoformat(timespec='seconds')))
