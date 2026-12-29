"""Build one module and compare it with the calibrated Yamaha frames.

blender -b --factory-startup --python-exit-code 1 -P dev.py -- MODULE [options]
  --only 'clutch*,bolt.c*'  rebuild only matching objects, take the rest from the module cache
  --with wheels,engine      also show these cached modules (context)
  --shot FRAME:x0:y0:x1:y1[:scale]   crop of a 2000x1125 reference frame; repeatable. FRAME 1..36 (5 right side,
                            14 rear, 23 left side, 32 front). Output = reference | model | 50:50 blend
  --cam ex:ey:ez:tx:ty:tz:lens[:w:h]  free camera in bike mm (eye, target, focal length mm on 36 mm film)
  --out file.png  --samples 24  --h 1.0 (voxel factor, 2 = fast preview)  --nobuild (only render cache)  --clay
"""
import bpy, sys, time, argparse, importlib, math
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE/'refcal')]
import kit, views
from mathutils import Matrix, Vector
CACHE = HERE.parent/'models/cache'; CACHE.mkdir(parents=True, exist_ok=True); REF = HERE.parent/'references/yamaha_press'
def slot(n=2):
    """at most n Blender processes of this project at a time (RAM). Lock is released when the process ends."""
    import msvcrt
    for _ in range(3600):
        for i in range(n):
            f = open(CACHE/f'slot{i}.lock', 'a+')
            try: f.seek(0); msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1); return f
            except OSError: f.close()
        time.sleep(1)
def append(module):
    f = CACHE/f'{module}.blend'
    if not f.exists(): print('no cache for', module); return
    with bpy.data.libraries.load(str(f)) as (a, b): b.collections = [c for c in a.collections if c == module]
    for c in b.collections: bpy.context.scene.collection.children.link(c)
def unify():
    """appended files bring copies (steel.001): map them to one datablock and rebuild it from SPEC"""
    import materials
    for m in list(bpy.data.materials):
        base = m.name.split('.')[0]
        if base != m.name and base in materials.SPEC: m.user_remap(kit.material(base)); bpy.data.materials.remove(m)
def save(module):
    bpy.data.libraries.write(str(CACHE/f'{module}.blend'), {bpy.data.collections[module]}, fake_user=False)
def build(module, only=None, h=1.0):
    t = time.time()
    if only and (CACHE/f'{module}.blend').exists(): append(module)
    else:
        c = bpy.data.collections.get(module)
        if c:
            for o in list(c.objects): bpy.data.objects.remove(o)
    K = kit.Kit(module, only, h); importlib.import_module(module).build(K); unify()
    tri = 0
    dg = bpy.context.evaluated_depsgraph_get()
    for o in bpy.data.collections[module].objects:
        if o.type != 'MESH': continue
        e = o.evaluated_get(dg); me = e.to_mesh(); tri += sum(len(p.vertices)-2 for p in me.polygons); e.to_mesh_clear()
    import json; (CACHE/f'{module}.mounts.json').write_text(json.dumps(K.mounts, indent=1), encoding='utf8')
    save(module); print(f'{module}: {len(bpy.data.collections[module].objects)} objects, {tri} triangles, {time.time()-t:.1f} s')
def studio(clay=False):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.62, .64, .68, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .42
    def area(p, t, sx, sy, e):
        l = bpy.data.lights.new('a', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y, l.energy = sx, sy, e; o = bpy.data.objects.new('a', l); s.collection.objects.link(o); o.location = p; o.rotation_euler = (Vector(t)-Vector(p)).to_track_quat('-Z', 'Y').to_euler()
    area((0, 0, 3.2), (0, 0, 0), 3.4, 1.2, 95); area((.8, -3.2, 1.7), (0, 0, .5), 3, 1.2, 70); area((.8, 3.2, 1.7), (0, 0, .5), 3, 1.2, 70); area((3.6, 0, 1.5), (0, 0, .6), 1.8, 1.4, 40); area((-3.6, 0, 1.5), (0, 0, .6), 1.8, 1.4, 40)
    if clay:
        m = bpy.data.materials.new('clay'); m.use_nodes = True; next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (.45, .45, .45, 1); bpy.context.view_layer.material_override = m
    s.view_settings.view_transform = 'Standard'; s.render.film_transparent = True; s.cycles.max_bounces = 6; s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.render.use_persistent_data = True
    s.cycles.device = 'CPU'
def camera():
    c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); bpy.context.scene.collection.objects.link(c); bpy.context.scene.camera = c; c.data.sensor_width = 36; c.data.clip_start = .01; c.data.clip_end = 100; return c
def frame_pose(c, k):
    R, t = views.pose(k); A = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]]); W = A@R.T; e = kit.to_bl(-R.T@t)
    M = np.eye(4); M[:3, :3] = W; M[:3, 3] = e; c.matrix_world = Matrix(M.tolist()); c.data.lens = views.P[0]/2000*36
def render(path, rx, ry, crop=None, samples=24):
    r = bpy.context.scene.render; r.resolution_x, r.resolution_y, r.resolution_percentage = rx, ry, 100; r.use_border = bool(crop); r.use_crop_to_border = bool(crop)
    if crop: r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = crop
    bpy.context.scene.cycles.samples = samples; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.filepath = str(path); bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(str(path), check_existing=False); w, h = im.size; a = np.empty(w*h*4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h, w, 4)[::-1]
def ref(k, colour='Midnight_Cyan'):
    im = bpy.data.images.load(str(REF/f'2024-Yamaha-MT09-EU-{colour}-360-Degrees-{k:03d}-03.jpg')); a = np.empty(2000*1125*4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(1125, 2000, 4)[::-1]
def write(path, a):
    h, w = a.shape[:2]; im = bpy.data.images.new('o', w, h, alpha=False); b = np.ones((h, w, 4), np.float32); b[..., :3] = a[..., :3]; im.pixels.foreach_set(b[::-1].ravel()); im.filepath_raw = str(path); im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im)
def shot(c, spec, samples, tmp):
    q = spec.split(':'); k, x0, y0, x1, y1 = map(int, q[:5]); z = float(q[5]) if len(q) > 5 else 1; frame_pose(c, k); rx, ry = int(2000*z), int(1125*z)
    a = render(tmp, rx, ry, (x0/2000, x1/2000, 1-y1/1125, 1-y0/1125), samples); h, w = a.shape[:2]; R = ref(k)
    yy = np.clip(((np.arange(h)+.5)/z+y0-.5), 0, 1124); xx = np.clip(((np.arange(w)+.5)/z+x0-.5), 0, 1999); yi, xi = yy.astype(int), xx.astype(int); fy, fx = (yy-yi)[:, None, None], (xx-xi)[None, :, None]; y2, x2 = np.minimum(yi+1, 1124), np.minimum(xi+1, 1999)
    r = (R[yi][:, xi]*(1-fx)+R[yi][:, x2]*fx)*(1-fy)+(R[y2][:, xi]*(1-fx)+R[y2][:, x2]*fx)*fy; r = r[..., :3]
    al = a[..., 3:]; m = a[..., :3]*al+(1-al); return np.concatenate([r, np.zeros((h, 4, 3)), m, np.zeros((h, 4, 3)), .5*r+.5*m], 1 if h >= w*.55 else 0) if h >= w*.55 else np.concatenate([r, np.zeros((4, w, 3)), m, np.zeros((4, w, 3)), .5*r+.5*m], 0)
if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('module'); p.add_argument('--only'); p.add_argument('--with', dest='ctx', default=''); p.add_argument('--shot', action='append', default=[]); p.add_argument('--cam', action='append', default=[]); p.add_argument('--out', default=str(CACHE/'shot.png')); p.add_argument('--samples', type=int, default=24); p.add_argument('--h', type=float, default=1); p.add_argument('--nobuild', action='store_true'); p.add_argument('--clay', action='store_true')
    a = p.parse_args(sys.argv[sys.argv.index('--')+1:]); LOCK = slot(); bpy.ops.wm.read_factory_settings(use_empty=True)
    if a.nobuild: append(a.module)
    else: build(a.module, a.only, a.h)
    for m in filter(None, a.ctx.split(',')): append(m)
    unify(); studio(a.clay); c = camera(); out = Path(a.out); n = 0
    for s in a.shot: im = shot(c, s, a.samples, out.with_suffix('.tmp.png')); f = out if n == 0 else out.with_stem(f'{out.stem}_{n}'); write(f, im); print('wrote', f, im.shape[:2]); n += 1
    for s in a.cam:
        q = list(map(float, s.split(':'))); e, t = Vector(kit.to_bl(q[:3])), Vector(kit.to_bl(q[3:6])); c.matrix_world = Matrix.Translation(e)@(t-e).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); c.data.lens = q[6]; w, h = (int(q[7]), int(q[8])) if len(q) > 8 else (1000, 700)
        m = render(out.with_suffix('.tmp.png'), w, h, None, a.samples); f = out if n == 0 else out.with_stem(f'{out.stem}_{n}'); write(f, m[..., :3]*m[..., 3:]+(1-m[..., 3:])); print('wrote', f); n += 1
    out.with_suffix('.tmp.png').unlink(missing_ok=True)
