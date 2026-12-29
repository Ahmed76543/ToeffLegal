"""Appearance metric: does the model look like the reference inside the silhouette? Brightness and colour per material, inner edges.

blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/appearance.py -- [--cache] [--frames 2,5,14,23,32,35] [--samples 24]
     [--objects 30 [--only 'cockpit.*,brakes.*']]   (table per object, sorted by pixels x |dL|)
     [--colour icon_blue|tech_black] [--set key=value ...] [--mat name:key=value ...] [--sheet out.png] [--json reports/appearance.json]
Method (fixed): the model is rendered at 1000 x 562 in the studio light of studio.py ('white') with the calibrated camera. Compared are only
pixels that belong to the bike in both pictures (reference < 236/255), CIE Lab (D65) of the display values.
  (from 22.12.2026, 18:00 on the index picture is rendered without dithering; before, noise removed about nine tenths of the inner pixels)
  dL, dC   median absolute difference of lightness / of the colour vector (a, b) over all pixels
  edges    correlation of the inner edge maps (gradient of L, blurred with sigma 1.5 px): 1 = every inner edge at its place
  table    per material: number of pixels, median L a b of reference and model
"""
import bpy, sys, json, argparse, time
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent; sys.path[:0] = [str(HERE), str(HERE/'refcal'), str(ROOT)]
import dev, kit, materials, studio, look
W, H = 1000, 562
def lab(c):
    c = np.clip(c, 0, 1); l = np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4); x = l@np.array([[.4124, .2126, .0193], [.3576, .7152, .1192], [.1805, .0722, .9505]])/(.9505, 1, 1.089)
    f = np.where(x > .008856, np.cbrt(x), 7.787*x+16/116); return np.stack([116*f[..., 1]-16, 500*(f[..., 0]-f[..., 1]), 200*(f[..., 1]-f[..., 2])], -1)
def blur(a, s):
    r = int(3*s+.5); k = np.exp(-(np.arange(-r, r+1)/s)**2/2); k /= k.sum(); a = np.pad(a, r, mode='edge'); a = sum(w*np.roll(a, i-r, 0) for i, w in enumerate(k)); a = sum(w*np.roll(a, i-r, 1) for i, w in enumerate(k)); return a[r:-r, r:-r]
def main():
    p = argparse.ArgumentParser(); p.add_argument('--cache', action='store_true'); p.add_argument('--master', default=str(ROOT/'models/MT09_2024_MASTER.blend')); p.add_argument('--frames', default='2,5,14,23,32,35'); p.add_argument('--samples', type=int, default=24); p.add_argument('--colour', default=''); p.add_argument('--set', action='append', default=[]); p.add_argument('--mat', action='append', default=[]); p.add_argument('--sheet'); p.add_argument('--json'); p.add_argument('--top', type=int, default=26)
    p.add_argument('--objects', type=int, default=0); p.add_argument('--only', default='*')
    a = p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []); lock = dev.slot(); t0 = time.time()
    for q in a.mat: n, kv = q.split(':'); k, v = kv.split('='); materials.SPEC[n][k] = v if k == 'color' or not v.replace('.', '').replace('-', '').isdigit() else float(v)
    for q in a.set: k, v = q.split('='); studio.STYLE['white'][k] = float(v)
    if a.cache: bpy.ops.wm.read_factory_settings(use_empty=True); [dev.append(m) for m in look.MODULES]; dev.unify()
    else: bpy.ops.wm.open_mainfile(filepath=a.master)
    look.remat(); O = [o for o in bpy.data.objects if o.type == 'MESH' and 'group' in o and not o.get('studio')]
    for o in O:
        if o.get('optional'): o.hide_render = True
    O = [o for o in O if not o.hide_render]; M = sorted({o.data.materials[0].name for o in O}); s = studio.setup('white'); ref = 'Midnight_Cyan'
    if a.colour: import variants; variants.apply(a.colour); ref = {'icon_blue': 'Icon_Blue', 'tech_black': 'Tech_Black'}[a.colour]
    look.device('cpu'); look.quality(a.samples); cam = dev.camera(); tmp = Path(a.sheet or ROOT/'references/cache/appearance.png').with_suffix('.tmp.png'); F = [int(x) for x in a.frames.split(',')]; img = {}
    for k in F: dev.frame_pose(cam, k); img[k] = studio.composite(dev.render(tmp, W, H, None, a.samples), 'white')
    # material index: flat colours, one sample, no lights
    for j, o in enumerate(O): i = M.index(o.data.materials[0].name)+1; o.color = (i/255, (j+1) % 256/255, (j+1)//256/255, 1)
    per = {}
    m = bpy.data.materials.new('idx'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); out = t.nodes.new('ShaderNodeOutputMaterial'); em = t.nodes.new('ShaderNodeEmission'); oi = t.nodes.new('ShaderNodeObjectInfo'); t.links.new(oi.outputs['Color'], em.inputs['Color']); t.links.new(em.outputs[0], out.inputs['Surface'])
    for o in O:
        if o.data.materials[0].name in ('lens', 'smoke'): o.hide_render = True
    for o in bpy.data.objects:
        if o.get('studio') and o.type != 'CAMERA': o.hide_render = True
    s.view_layers[0].material_override = m; s.view_settings.view_transform = 'Raw'; s.cycles.samples = 1; s.cycles.use_denoising = False; s.cycles.use_adaptive_sampling = False; s.render.filter_size = .01; s.cycles.pixel_filter_type = 'BOX'; s.render.dither_intensity = 0; res = []; acc = {}; sheet = []
    for k in F:
        dev.frame_pose(cam, k); q = dev.render(tmp, W, H, None, 1); idx = np.where(q[..., 3] > .5, np.rint(q[..., 0]*255), 0).astype(int); r = look.resize(dev.ref(k, ref)[..., :3], W, H); g = img[k]; R, G = lab(r), lab(g); fg = (idx > 0) & (r.min(-1) < .925); e = idx == 0
        for d in ((0, 1), (1, 0), (0, -1), (-1, 0)): e |= np.roll(idx, d, (0, 1)) != idx
        fg[:4] = fg[-4:] = False; inn = fg & ~e; D = G-R; gr = lambda a: np.hypot(*np.gradient(blur(a[..., 0], .8))); er, eg = blur(gr(R), 1.5), blur(gr(G), 1.5); er, eg = np.sqrt(er[fg]), np.sqrt(eg[fg]); c = np.corrcoef(er, eg)[0, 1]
        res.append(dict(frame=k, dL=round(float(np.median(np.abs(D[..., 0][inn]))), 2), dC=round(float(np.median(np.hypot(D[..., 1], D[..., 2])[inn])), 2), edges=round(float(c), 4), L_ref=round(float(np.median(R[..., 0][inn])), 1), L_model=round(float(np.median(G[..., 0][inn])), 1)))
        for i in np.unique(idx[inn]): z = inn & (idx == i); acc.setdefault(M[i-1], []).append((R[z], G[z]))
        if a.objects:
            ob = (np.rint(q[..., 1]*255)+256*np.rint(q[..., 2]*255)).astype(int)*(idx > 0)
            for j in np.unique(ob[inn]):
                if j: z = inn & (ob == j); per.setdefault(O[j-1].name, []).append((k, R[z], G[z]))
        if a.sheet: sheet.append(np.concatenate([r, g], 0))
    mean = {q: round(float(np.mean([x[q] for x in res])), 3) for q in ('dL', 'dC', 'edges')}; rows = []
    for n, v in acc.items(): A, B = (np.concatenate([x[i] for x in v]) for i in (0, 1)); rows.append(dict(material=n, pixels=len(A), ref=np.round(np.median(A, 0), 1).tolist(), model=np.round(np.median(B, 0), 1).tolist(), ref_L_10_90=np.round(np.percentile(A[:, 0], (10, 90)), 0).tolist(), model_L_10_90=np.round(np.percentile(B[:, 0], (10, 90)), 0).tolist()))
    rows.sort(key=lambda r: -r['pixels']); tmp.unlink(missing_ok=True)
    for r in res: print('APP', r)
    print('APP mean', mean, f'{time.time()-t0:.0f} s')
    for r in rows[:a.top]: print(f"APP {r['material']:14s} {r['pixels']:7d} px  ref {r['ref']} {r['ref_L_10_90']}  model {r['model']} {r['model_L_10_90']}")
    if a.objects:
        import fnmatch; T = []
        for n, v in per.items():
            if not any(fnmatch.fnmatch(n, w) for w in a.only.split(',')): continue
            A, B = (np.concatenate([x[i] for x in v]) for i in (1, 2)); d = float(np.median(B[:, 0]-A[:, 0])); T.append((len(A)*abs(d), n, len(A), np.round(np.median(A, 0), 0).tolist(), np.round(np.median(B, 0), 0).tolist(), round(d, 1), ' '.join(f'{x[0]}:{np.median(x[2][:, 0]-x[1][:, 0]):+.0f}' for x in v if len(x[1]) > 15)))
        for _, n, c, A, B, d, w in sorted(T, reverse=True)[:a.objects]: print(f"APP {n:34s} {bpy.data.objects[n].data.materials[0].name:10s} {c:6d} px  ref {A}  model {B}  dL {d:+.1f} | {w}")
    if a.json: Path(a.json).write_text(json.dumps(dict(generated=time.strftime('%Y-%m-%d %H:%M'), colour=ref, method=__doc__.split('Method (fixed): ')[1], mean=mean, frames=res, materials=rows), indent=1), encoding='utf8')
    if a.sheet: dev.write(a.sheet, np.concatenate(sheet, 1))
if __name__ == '__main__': main()
