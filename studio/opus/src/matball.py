"""Material test bench: the SPEC shaders on bike-like shapes at their real places, lit by studio.py.

blender -b --factory-startup -P src/matball.py -- [--mats graphite,rim,...] [--view side_right] [--cam ex:ey:ez:tx:ty:tz:lens]
        [--size 960x540] [--samples 32] [--style white|grey|dark] [--device CPU|GPU] [--out file.png] [--with tank,wheels]
Without --mats: tank-like paint body, wheel rim and tyre, brake disc, header bend, collector, seat, castings, reflector and a
row of spheres with every other material. --with appends cached modules (models/cache) instead of / next to the props.
"""
import bpy, sys, math, argparse, time
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE)]
import materials, studio
from studio import bl
from mathutils import Vector, Matrix
def mat(n):
    return bpy.data.materials.get(n) or materials.make(n)
def put(me, name, m, loc=(0, 0, 0), rot=None, smooth=True):
    if smooth:
        for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.location = bl(loc); me.materials.append(mat(m))
    if rot: o.rotation_euler = rot
    return o
def lathe(name, prof, m, loc, n=96, axis='Y'):
    """profile [(r, h)] revolved about Blender Y (= bike z, the wheel axle) through loc"""
    V, F = [], []
    for r, h in prof: V += [(r*math.cos(2*math.pi*k/n)/1000, h/1000, r*math.sin(2*math.pi*k/n)/1000) for k in range(n)]
    for j in range(len(prof)-1): F += [(j*n+k, (j+1)*n+k, (j+1)*n+(k+1) % n, j*n+(k+1) % n) for k in range(n)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.validate(); return put(me, name, m, loc)
def torus(name, R, r, m, loc, n=128, k=32):
    th = np.linspace(0, 2*math.pi, k, endpoint=False); return lathe(name, [(R+r*math.cos(t), r*math.sin(t)) for t in th]+[(R+r, 0)], m, loc, n)
def tube(name, path, r, m, sides=32):
    p = np.array(path, float); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; up = np.array([0, 0, 1.]); V = []; F = []
    for i in range(len(p)):
        u = up-t[i]*(up@t[i]); u /= np.linalg.norm(u); w = np.cross(t[i], u); up = u; V += [tuple(bl(p[i]+r*(math.cos(a)*u+math.sin(a)*w))) for a in np.linspace(0, 2*math.pi, sides, endpoint=False)]
    F = [(j*sides+k, j*sides+(k+1) % sides, (j+1)*sides+(k+1) % sides, (j+1)*sides+k) for j in range(len(p)-1) for k in range(sides)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.validate(); return put(me, name, m)
def blob(name, m, loc, size, exp=2.6, n=96):
    """superellipsoid: rounded tank / seat / casting shapes (bike mm)"""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=n, ring_count=n//2); o = bpy.context.object; me = o.data; bpy.data.objects.remove(o)
    v = np.array([a.co for a in me.vertices]); q = np.sign(v)*np.abs(v)**(2/exp); q *= np.array([size[0], size[2], size[1]])/2000
    for a, c in zip(me.vertices, q): a.co = c
    me.name = name; return put(me, name, m, loc)
def spline(P, n=12):
    P = np.array(P, float); out = []
    for i in range(len(P)-1):
        p0, p1, p2, p3 = P[max(i-1, 0)], P[i], P[i+1], P[min(i+2, len(P)-1)]
        for t in np.linspace(0, 1, n, endpoint=False): out.append(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3))
    return np.array(out+[P[-1]])
def props():
    blob('tank', 'graphite', (-20, 905, 0), (560, 300, 380), 2.4)                                  # tank-like body
    blob('tail', 'graphite', (-720, 800, 0), (420, 120, 200), 2.2)
    blob('seat', 'saddle', (-380, 840, 0), (460, 80, 290), 3.)
    blob('crankcase', 'casting', (60, 430, 0), (420, 260, 300), 3.2); blob('cover', 'cover', (40, 420, 155), (210, 210, 40), 2.4)
    blob('radiator_side', 'trim', (420, 620, 210), (120, 260, 26), 3.5)
    for x, rr, dz in ((715, 300, 0), (-715, 315, 0)):          # wheels: tyre, rim, disc
        tw = 60 if x > 0 else 90; th = np.linspace(-math.pi/2, math.pi/2, 24)
        lathe(f'tyre{x}', [(rr-75+75*math.cos(t)*1.0, tw*math.sin(t)) for t in th[::-1]]+[(rr-75, -tw)] if False else [(215, -tw*.8)]+[(rr-62+62*math.cos(t), tw*math.sin(t)) for t in np.linspace(-math.pi/2, math.pi/2, 24)]+[(215, tw*.8)], 'rubber', (x, rr, 0))
        lathe(f'rim{x}', [(205, -tw*.8), (217, -tw*.8), (217, -tw*.7), (205, -tw*.6), (205, tw*.6), (217, tw*.7), (217, tw*.8), (205, tw*.8)], 'rim', (x, rr, 0))
        for k in range(10 if x > 0 else 10):
            a = 2*math.pi*k/10; tube(f'spoke{x}.{k}', [(x+40*math.cos(a), rr+40*math.sin(a), 0), (x+205*math.cos(a+.08), rr+205*math.sin(a+.08), 0)], 9, 'rim', 16)
        lathe(f'hub{x}', [(0, -55), (40, -55), (40, 55), (0, 55)], 'rim', (x, rr, 0))
        R = 149 if x > 0 else 122.5; z0 = 70 if x > 0 else -60
        lathe(f'disc{x}', [(66, z0-2.25), (R, z0-2.25), (R, z0+2.25), (66, z0+2.25), (66, z0-2.25)], 'disc', (x, rr, 0))
    hp = spline([(330, 540, 30), (325, 420, 30), (310, 260, 30), (280, 190, 30), (210, 165, 30), (130, 160, 30)]); tube('header', hp, 19, 'bronze')
    tube('collector', spline([(130, 160, 30), (0, 155, 40), (-150, 150, 60), (-240, 160, 80)]), 30, 'stainless')
    lathe('reflector', [(0, 0), (24, 0), (25, 1.5), (25, 5), (0, 5)], 'amber', (720, 520, 95), 64)
    for k, n in enumerate(['frame', 'anodised', 'alloy', 'machined', 'steel', 'dark_steel', 'chrome', 'iron', 'satin', 'ink', 'stripe', 'chain', 'weld', 'hose', 'grip', 'lens', 'smoke', 'stop', 'mirror', 'lcd', 'core', 'oil', 'carbon', 'reflex']):
        if n in materials.SPEC: blob(f'ball.{n}', n, (-900+k*80, 1180, 0), (60, 60, 60), 2.0, 48)
def bench(mats):
    for k, n in enumerate(mats): blob(f'ball.{n}', n, (-600+(k % 8)*170, 700-(k//8)*170, 0), (140, 140, 140), 2.0, 64)
def device(kind):
    s = bpy.context.scene; s.cycles.device = 'CPU'
    if kind == 'CPU': return 'CPU'
    pr = bpy.context.preferences.addons['cycles'].preferences
    for t in ('HIP', 'OPTIX', 'CUDA', 'ONEAPI', 'METAL'):
        try: pr.compute_device_type = t; pr.get_devices()
        except Exception: continue
        g = [d for d in pr.devices if d.type == t]
        if g:
            for d in pr.devices: d.use = d.type == t
            s.cycles.device = 'GPU'; return f'GPU:{t}:'+','.join(d.name for d in g)
    return 'CPU'
if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--mats'); p.add_argument('--view', default='side_right'); p.add_argument('--cam'); p.add_argument('--size', default='960x540'); p.add_argument('--samples', type=int, default=32)
    p.add_argument('--style', default='white'); p.add_argument('--device', default='CPU'); p.add_argument('--out', default=str(HERE.parent/'models/cache/matball.png')); p.add_argument('--with', dest='ctx', default=''); p.add_argument('--noprops', action='store_true')
    p.add_argument('--transparent', action='store_true'); p.add_argument('--look'); p.add_argument('--exposure', type=float)
    a = p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []); bpy.ops.wm.read_factory_settings(use_empty=True)
    if a.ctx:
        import dev
        for m in a.ctx.split(','): dev.append(m)
        dev.unify()
    if a.mats: bench(a.mats.split(','))
    elif not a.noprops: props()
    studio.setup(a.style, a.transparent); w, h = map(int, a.size.split('x'))
    if a.look: bpy.context.scene.view_settings.look = a.look
    if a.exposure is not None: bpy.context.scene.view_settings.exposure = a.exposure
    if a.cam:
        q = list(map(float, a.cam.split(':'))); cam = studio.camera('front', w, h); cam.data.dof.use_dof = False; studio._look(cam, bl(q[:3]), bl(q[3:6])); cam.data.lens = q[6]
    else: studio.camera(a.view, w, h)
    s = bpy.context.scene; dv = device(a.device); s.cycles.samples = a.samples; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .02; s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'
    s.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; s.cycles.denoising_prefilter = 'ACCURATE'; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA' if a.transparent else 'RGB'; s.render.filepath = a.out
    t = time.time(); bpy.ops.render.render(write_still=True); print(f'MATBALL {a.out} {w}x{h} {a.samples} spp {dv} {time.time()-t:.1f} s')
