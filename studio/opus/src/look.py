"""Visual loop: crops of the calibrated Yamaha frames next to the model in the real studio light (not the flat dev light).

blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/look.py -- --out x.png --shot 5:880:320:1400:640 [--shot ...]
  --build lighting,cooling   rebuild these modules first (cache is updated); --only 'mask*' limits the rebuild, --h 2 coarse voxels
  --modules all|a,b          modules to show (default all, from models/cache); --master f.blend instead of the caches
  --studio white|grey|dark   lighting preset of studio.py;  --colour icon_blue|tech_black  paint variant (reference of the same colour)
  --width 640                width of one picture in the sheet, --cols 2 pairs per row, --samples 48, --device cpu|gpu (6 CPU cores are 3x faster than the integrated GPU here)
  --clay                     neutral grey, shows only shape;  --alone  model without the reference
  --cam ex:ey:ez:tx:ty:tz:lens[:w:h]   free camera in bike mm (added after the shots, without reference)
"""
import bpy, sys, time, argparse
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent; sys.path[:0] = [str(HERE), str(HERE/'refcal'), str(ROOT)]
import dev, kit, materials, studio
from mathutils import Matrix, Vector
MODULES = ['chassis', 'suspension', 'wheels', 'brakes', 'engine', 'exhaust', 'cooling', 'bodywork', 'tail', 'cockpit', 'lighting']
def remat():
    """rebuild every material from the current SPEC (caches carry the state of their build date)"""
    for name in list(materials.SPEC):
        old = bpy.data.materials.get(name)
        if old: new = materials.make(name); old.user_remap(new); bpy.data.materials.remove(old); new.name = name
def device(kind='gpu'):
    s = bpy.context.scene; s.cycles.device = 'CPU'
    if kind != 'gpu': return 'CPU'
    pr = bpy.context.preferences.addons['cycles'].preferences
    try: pr.compute_device_type = 'HIP'; pr.get_devices()
    except Exception: return 'CPU'
    g = [d for d in pr.devices if d.type == 'HIP']
    if not g: return 'CPU'
    for d in pr.devices: d.use = d.type == 'HIP'
    s.cycles.device = 'GPU'; return 'GPU '+g[0].name
def quality(samples):
    c = bpy.context.scene.cycles; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    c.denoising_use_gpu = False; c.max_bounces = 8; bpy.context.scene.render.use_persistent_data = True
def resize(a, w, h):
    """area/bilinear resize with numpy (Blender has no PIL)"""
    H, W = a.shape[:2]; y = (np.arange(h)+.5)*H/h-.5; x = (np.arange(w)+.5)*W/w-.5; y0 = np.clip(np.floor(y).astype(int), 0, H-1); x0 = np.clip(np.floor(x).astype(int), 0, W-1); y1, x1 = np.minimum(y0+1, H-1), np.minimum(x0+1, W-1)
    fy, fx = np.clip(y-y0, 0, 1)[:, None, None], np.clip(x-x0, 0, 1)[None, :, None]; return (a[y0][:, x0]*(1-fx)+a[y0][:, x1]*fx)*(1-fy)+(a[y1][:, x0]*(1-fx)+a[y1][:, x1]*fx)*fy
def main():
    p = argparse.ArgumentParser(); p.add_argument('--out', required=True); p.add_argument('--shot', action='append', default=[]); p.add_argument('--cam', action='append', default=[]); p.add_argument('--build', default=''); p.add_argument('--only'); p.add_argument('--h', type=float, default=1)
    p.add_argument('--modules', default='all'); p.add_argument('--master', default=''); p.add_argument('--studio', default='white'); p.add_argument('--colour', default=''); p.add_argument('--width', type=int, default=640); p.add_argument('--cols', type=int, default=1); p.add_argument('--samples', type=int, default=48); p.add_argument('--device', default='cpu'); p.add_argument('--clay', action='store_true'); p.add_argument('--alone', action='store_true'); p.add_argument('--set', action='append', default=[], help='studio.STYLE override key=value')
    a = p.parse_args(sys.argv[sys.argv.index('--')+1:]); lock = dev.slot(); t0 = time.time()
    if a.master: bpy.ops.wm.open_mainfile(filepath=a.master)
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True); todo = [m for m in a.build.split(',') if m]
        for m in todo: dev.build(m, a.only, a.h)
        for m in (MODULES if a.modules == 'all' else a.modules.split(',')):
            if m not in todo: dev.append(m)
        dev.unify()
    remat()
    for o in bpy.data.objects:
        if o.get('optional'): o.hide_render = True
    for kv in a.set: k, v = kv.split('='); studio.STYLE[a.studio][k] = float(v) if v.replace('.', '').replace('-', '').isdigit() else v
    s = studio.setup(a.studio); ref_colour = 'Midnight_Cyan'
    if a.colour: import variants; variants.apply(a.colour); ref_colour = {'icon_blue': 'Icon_Blue', 'tech_black': 'Tech_Black'}.get(a.colour, ref_colour)
    if a.clay: m = bpy.data.materials.new('clay'); m.use_nodes = True; next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (.4, .4, .4, 1); bpy.context.view_layer.material_override = m
    d = device(a.device); quality(a.samples); c = dev.camera(); tmp = Path(a.out).resolve().with_suffix('.tmp.png'); rows = []; print(f'scene ready {time.time()-t0:.0f} s, {d}')
    for q in a.shot:
        q = q.split(':'); k, x0, y0, x1, y1 = map(int, q[:5]); z = a.width/(x1-x0); w, h = a.width, round((y1-y0)*z); dev.frame_pose(c, k); t1 = time.time()
        m = dev.render(tmp, round(2000*z), round(1125*z), (x0/2000, x1/2000, 1-y1/1125, 1-y0/1125), a.samples); m = studio.composite(m, a.studio); m = resize(m, w, h) if m.shape[:2] != (h, w) else m
        if a.alone: rows.append(m)
        else: rows.append(np.concatenate([resize(dev.ref(k, ref_colour)[y0:y1, x0:x1, :3], w, h), np.zeros((h, 3, 3)), m], 1))
        print(f'shot {":".join(q)} {time.time()-t1:.0f} s')
    for q in a.cam:
        q = list(map(float, q.split(':'))); e, t = Vector(kit.to_bl(q[:3])), Vector(kit.to_bl(q[3:6])); c.matrix_world = Matrix.Translation(e)@(t-e).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); c.data.lens = q[6]; w, h = (int(q[7]), int(q[8])) if len(q) > 8 else (a.width*2, a.width*2*9//16)
        rows.append(studio.composite(dev.render(tmp, w, h, None, a.samples), a.studio))
    W = max(r.shape[1] for r in rows); g = []
    for i in range(0, len(rows), a.cols):
        r = rows[i:i+a.cols]; h = max(q.shape[0] for q in r); r = [np.pad(q, ((0, h-q.shape[0]), (0, W-q.shape[1]+4), (0, 0)), constant_values=1) for q in r]+[np.ones((h, W+4, 3))]*(a.cols-len(r)); g.append(np.concatenate(r, 1))
    g = np.concatenate(g, 0); dev.write(a.out, g); tmp.unlink(missing_ok=True); print('wrote', a.out, g.shape[:2], f'{time.time()-t0:.0f} s')
if __name__ == '__main__': main()
