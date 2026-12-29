"""Inverse lighting, part 1 (Blender): what does every light contribute to every pixel of the reference frames?

blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/refcal/lightfit.py -- OUT.npz [--rig] [--frames 2,5,...] [--samples 96] [--mat name:key=value]
  default   the sphere round the bike is tiled with area lights (left and right switched together), one light group per tile
  --rig     one light group per softbox of studio.RIG, plus ambient, side glow, matt ambient and floor
Light is additive: picture = sum of weight x light group. Part 2 (lightsolve.py) finds the weights that explain the press
frames best on paint and gloss black. A measurement of the light in the studio; no picture content enters the model.
"""
import bpy, sys, argparse, math, time
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent.parent; sys.path[:0] = [str(HERE.parent), str(HERE), str(ROOT)]
import dev, kit, materials, studio, look
W, H = 500, 281
MATS = ('graphite', 'cowl', 'fairing', 'ink', 'rim', 'frame', 'trim', 'plastic', 'satin', 'tread', 'sidewall', 'saddle', 'chrome', 'stainless', 'casting')
def tiles():
    """(name, azimuth, elevation, width, height) in degrees; bands of the sphere"""
    T = [('cap', 0, 90, 24, 24)]
    for el, h, step in ((69, 18, 45), (52, 16, 30), (36, 16, 30), (20, 16, 30), (4, 16, 30), (-12, 16, 30), (-32, 24, 30), (-62, 36, 60)):
        T += [(f'e{el}_a{az}', az, el, step*math.cos(math.radians(el))*1.02, h) for az in range(0, 181, step)]
    return T
def world(ambient, fill, diffuse, group):
    w = studio._world(ambient, fill, diffuse); return w
def main():
    p = argparse.ArgumentParser(); p.add_argument('out'); p.add_argument('--rig', action='store_true'); p.add_argument('--frames', default='2,5,8,11,14,17,23,26,29,32,35'); p.add_argument('--samples', type=int, default=96); p.add_argument('--per', type=int, default=2500); p.add_argument('--mat', action='append', default=[]); p.add_argument('--boxes', default='', help='name,az,el,w,h,radiance,distance,both;...  instead of studio.RIG')
    a = p.parse_args(sys.argv[sys.argv.index('--')+1:]); lock = dev.slot(); t0 = time.time(); import OpenImageIO as oiio
    for q in a.mat: n, kv = q.split(':'); k, v = kv.split('='); materials.SPEC[n][k] = v if k == 'color' or not v.replace('.', '').replace('-', '').isdigit() else float(v)
    if a.boxes: studio.RIG[:] = [(q[0], *map(float, q[1:7]), q[7] == '1') for q in (z.split(',') for z in a.boxes.split(';'))]; a.rig = True
    bpy.ops.wm.read_factory_settings(use_empty=True); [dev.append(m) for m in look.MODULES]; dev.unify(); look.remat(); O = [o for o in bpy.data.objects if o.type == 'MESH' and 'group' in o]
    for o in O:
        if o.get('optional'): o.hide_render = True
    O = [o for o in O if not o.hide_render]; s = studio.setup('white'); L = bpy.context.view_layer; names = []
    def group(o, n): o.lightgroup = n; (names.append(n) if n not in names else None)
    if a.rig:
        for o in list(bpy.data.objects):
            if o.get('studio') and o.type == 'LIGHT': n = o.name.replace('studio.', ''); n = n[:-2] if n[-2:] in ('_l', '_r') else n; group(o, n)
        group(bpy.data.objects['studio.floorcard'], 'floorcard')
    else:
        for o in list(bpy.data.objects):
            if o.get('studio') and o.type != 'CAMERA': bpy.data.objects.remove(o, do_unlink=True)
        for n, az, el, w, h in tiles():
            for sg in ((1, -1) if az % 180 and el < 90 else (1,)):
                o = studio._box(n+('r' if sg > 0 else 'l'), sg*az, el, w, h, 1., 3.0, .001); group(o, n)
        studio._world(0, 0, 1.)
    wd = s.world; wd.lightgroup = 'world'; names.append('world'); bpy.ops.scene.view_layer_add_used_lightgroups()
    look.device('cpu'); c = s.cycles; c.samples = a.samples; c.use_adaptive_sampling = False; c.use_denoising = False; s.render.use_persistent_data = True; cam = dev.camera(); tmp = Path(a.out).with_suffix('.tmp.exr'); F = [int(x) for x in a.frames.split(',')]; r = s.render; r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100
    i = r.image_settings; img = {}
    for k in F:
        dev.frame_pose(cam, k); i.media_type = 'MULTI_LAYER_IMAGE'; i.file_format = 'OPEN_EXR_MULTILAYER'; i.color_depth = '16'; r.filepath = str(tmp); bpy.ops.render.render(write_still=True)
        q = oiio.ImageInput.open(str(tmp)); C = {}; j = 0; G = []
        while q.seek_subimage(j, 0):          # one part per pass
            A = q.read_image(j, 0, 0, 99, 'float'); C.update({x: A[..., z] for z, x in enumerate(q.spec().channelnames)}); j += 1
        q.close()
        for n in names: b = next(x[:-1] for x in C if f'Combined_{n}.' in x); G.append(.2126*C[b+'R']+.7152*C[b+'G']+.0722*C[b+'B'])
        img[k] = np.stack(G, -1).astype(np.float32); print('LF frame', k, img[k].shape, f'{time.time()-t0:.0f} s', flush=True)
    M = sorted({o.data.materials[0].name for o in O})
    for o in O: o.color = ((M.index(o.data.materials[0].name)+1)/255, 0, 0, 1)
    m = bpy.data.materials.new('idx'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); out = t.nodes.new('ShaderNodeOutputMaterial'); em = t.nodes.new('ShaderNodeEmission'); oi = t.nodes.new('ShaderNodeObjectInfo'); t.links.new(oi.outputs['Color'], em.inputs['Color']); t.links.new(em.outputs[0], out.inputs['Surface'])
    for o in O:
        if o.data.materials[0].name in ('lens', 'smoke'): o.hide_render = True
    for o in bpy.data.objects:
        if o.get('studio') and o.type != 'CAMERA': o.hide_render = True
    s.view_layers[0].material_override = m; s.view_settings.view_transform = 'Raw'; c.samples = 1; r.filter_size = .01; c.pixel_filter_type = 'BOX'; i.media_type = 'IMAGE'; i.color_depth = '8'; r.dither_intensity = 0; rng = np.random.default_rng(1); X, Y, D = [], [], []
    for k in F:
        dev.frame_pose(cam, k); q = dev.render(tmp.with_suffix('.png'), 2*W, 2*H, None, 1); ix = np.where(q[..., 3] > .5, np.rint(q[..., 0]*255), 0).astype(int); e = ix == 0
        for d in ((0, 2), (2, 0), (0, -2), (-2, 0)): e |= np.roll(ix, d, (0, 1)) != ix
        e = e.reshape(H, 2, W, 2).any((1, 3)); ix = ix[::2, ::2]; ref = look.resize(dev.ref(k)[..., :3], 2*W, 2*H).reshape(H, 2, W, 2, 3).mean((1, 3)); ok = ~e & (ref.min(-1) < .985)
        for n in MATS:
            if n not in M: continue
            v, u = np.nonzero(ok & (ix == M.index(n)+1))
            if len(v) > a.per: z = rng.choice(len(v), a.per, replace=False); v, u = v[z], u[z]
            X.append(img[k][v, u]); Y.append(ref[v, u]); D.append(np.stack([np.full(len(v), k), np.full(len(v), MATS.index(n)), u, v], 1))
    np.savez_compressed(a.out, A=np.concatenate(X), y=np.concatenate(Y), d=np.concatenate(D), names=np.array(names), mats=np.array(MATS)); [x.unlink(missing_ok=True) for x in (tmp, tmp.with_suffix('.png'))]; print('LF saved', sum(map(len, X)), 'pixels', f'{time.time()-t0:.0f} s')
if __name__ == '__main__': main()
