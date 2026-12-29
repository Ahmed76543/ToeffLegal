"""Geometry buffers of the model in the calibrated Yamaha frames: visible part, normal and depth per pixel.
Basis of the light estimate (refcal/envmap.py) and of the appearance metric (refcal/appearance.py).

blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/gbuffer.py -- [--cache] [--frames 1,5] [--tag TAG] [--scale .5]
  default: models/MT09_2024_MASTER.blend -> references/cache/gbuf/gXX.npz (id uint16 = index into parts.json, n int8, z float16 mm)
"""
import bpy, sys, json, argparse, time
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent; sys.path[:0] = [str(HERE), str(HERE/'refcal'), str(ROOT)]
import dev, kit
def flat(name, build):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); out = t.nodes.new('ShaderNodeOutputMaterial'); em = t.nodes.new('ShaderNodeEmission'); t.links.new(em.outputs[0], out.inputs['Surface']); build(t, em.inputs['Color']); return m
def _pack(t, col):
    """one float32 RGB sample carries everything: R part index, G bike normal as 3 x 8 bit, B depth in m"""
    N, L = t.nodes, t.links
    def M(op, a, b=None, c=None):
        n = N.new('ShaderNodeMath'); n.operation = op
        for i, v in enumerate((a, b, c)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L.new(v, n.inputs[i])
        return n.outputs[0]
    oi = N.new('ShaderNodeObjectInfo'); sc = N.new('ShaderNodeSeparateColor'); L.new(oi.outputs['Color'], sc.inputs[0]); ident = M('ADD', M('ROUND', M('MULTIPLY', sc.outputs[0], 255)), M('MULTIPLY', M('ROUND', M('MULTIPLY', sc.outputs[1], 255)), 256))
    g = N.new('ShaderNodeNewGeometry'); xyz = N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Normal'], xyz.inputs[0]); q = [M('ROUND', M('MULTIPLY_ADD', o, 127, 127)) for o in xyz.outputs]
    pack = M('ADD', M('ADD', q[0], M('MULTIPLY', q[1], 256)), M('MULTIPLY', q[2], 65536)); cd = N.new('ShaderNodeCameraData'); cb = N.new('ShaderNodeCombineXYZ')
    for i, v in enumerate((ident, pack, cd.outputs['View Z Depth'])): L.new(v, cb.inputs[i])
    L.new(cb.outputs[0], col)
def main():
    p = argparse.ArgumentParser(); p.add_argument('--master', default=str(ROOT/'models/MT09_2024_MASTER.blend')); p.add_argument('--cache', action='store_true'); p.add_argument('--frames', default=''); p.add_argument('--tag', default=''); p.add_argument('--scale', type=float, default=.5)
    a = p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []); lock = dev.slot(); t0 = time.time(); out = ROOT/'references/cache/gbuf'/a.tag; out.mkdir(parents=True, exist_ok=True)
    if a.cache:
        import build; bpy.ops.wm.read_factory_settings(use_empty=True); [dev.append(m) for m in build.MODULES]; dev.unify()
    else: bpy.ops.wm.open_mainfile(filepath=a.master)
    for o in list(bpy.data.objects):
        if o.type in ('LIGHT', 'CAMERA', 'EMPTY') or (o.type == 'MESH' and ('group' not in o or o.get('optional'))): bpy.data.objects.remove(o, do_unlink=True)
    P = sorted((o for o in bpy.data.objects if o.type == 'MESH'), key=lambda o: o.name); clear = {'lens', 'smoke'}
    for i, o in enumerate(P): o.color = ((i+1) % 256/255, (i+1)//256/255, 0, 1)
    (out/'parts.json').write_text(json.dumps([['background', None, None]]+[[o.name, o.data.materials[0].name, o['group']] for o in P]), encoding='utf8')
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 1; s.cycles.use_denoising = False; s.cycles.max_bounces = 0; s.cycles.use_adaptive_sampling = False; s.render.use_persistent_data = True; s.render.film_transparent = True; s.cycles.pixel_filter_type = 'BOX'; s.render.filter_size = .01
    s.render.use_compositing = False; s.view_settings.view_transform = 'Raw'; s.view_settings.look = 'None'; s.view_settings.exposure = 0; s.world = bpy.data.worlds.new('black'); w, h = int(2000*a.scale), int(1125*a.scale); r = s.render; r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100
    r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '32'; cam = dev.camera(); s.view_layers[0].material_override = flat('gbuffer', _pack); frames = [int(x) for x in a.frames.split(',')] if a.frames else range(1, 37)
    for o in P:
        if o.data.materials[0].name in clear: o.hide_render = True                # look through clear covers at the optics behind
    f = out/'tmp.exr'; r.filepath = str(f)
    for k in frames:
        dev.frame_pose(cam, k); bpy.ops.render.render(write_still=True); im = bpy.data.images.load(str(f), check_existing=False); im.colorspace_settings.name = 'Non-Color'; b = np.empty(w*h*4, np.float32); im.pixels.foreach_get(b); bpy.data.images.remove(im); b = b.reshape(h, w, 4)[::-1]; hit = b[..., 3] > .5
        q = np.rint(np.where(hit, b[..., 1], 0)).astype(np.int64); n = np.stack([q & 255, q >> 8 & 255, q >> 16], -1).astype(float)/127-1; n = np.stack([n[..., 0], n[..., 2], -n[..., 1]], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)+1e-9
        np.savez_compressed(out/f'g{k:02d}.npz', id=np.where(hit, np.rint(b[..., 0]), 0).astype(np.uint16), n=np.where(hit[..., None], np.rint(n*127), 0).astype(np.int8), z=np.where(hit, b[..., 2]*1000, 0).astype(np.float32))
    f.unlink(missing_ok=True)
    print('gbuffer', len(frames), 'frames', len(P), 'parts', f'{time.time()-t0:.0f} s')
if __name__ == '__main__': main()
