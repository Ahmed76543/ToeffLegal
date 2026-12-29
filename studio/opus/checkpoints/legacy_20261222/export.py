"""MASTER -> web model.

blender -b --factory-startup --python-exit-code 1 -P export.py -- [--level low,web,high] [--master file.blend]

Steps: evaluated meshes without master-only detail -> error-bounded reduction with the normals of the original ->
one mesh per website node `<group>__<material>` -> vertex ambient occlusion (COLOR_0) -> hidden faces removed ->
tiling PBR maps -> Blender glTF exporter (+Y up) -> KHR_mesh_quantization. Writes models/MT09_2024_WEB*.glb/.blend
and reports/performance.json.
"""
import bpy, sys, json, argparse, time, gzip
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent; SRC = ROOT/'src'; sys.path[:0] = [str(SRC), str(SRC/'refcal'), str(ROOT)]
import dev, kit, materials, webmesh as W, pack_glb
#          tolerance mm (95 % of the original points), texture edge, node decal lift mm
LEVELS = dict(low=dict(tol=1.1, tex=256, suffix='_LOW'), web=dict(tol=.38, tex=512, suffix=''), high=dict(tol=.14, tex=1024, suffix='_HIGH'))
DECAL = {'stripe', 'print', 'white', 'sidewall'}
TEX = ROOT/'textures'
ALPHA = {'lens': .20, 'smoke': .72, 'stop': .88, 'oil': .88}      # blended instead of transmissive: no extra render pass

def web_material(name, size):
    s = materials.SPEC[name]; m = bpy.data.materials.new(name+'_web'); m.use_nodes = True; t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); i = b.inputs; c = materials.lin(s['color'])+(1,)
    i['Base Color'].default_value = c; i['Metallic'].default_value = s.get('metal', 0); i['Roughness'].default_value = s.get('rough', .5); i['Coat Weight'].default_value = s.get('coat', 0); i['Coat Roughness'].default_value = s.get('coat_rough', .05)
    if s.get('emit'): i['Emission Color'].default_value = c; i['Emission Strength'].default_value = s['emit']
    if name in ALPHA: i['Alpha'].default_value = ALPHA[name]; m.surface_render_method = 'BLENDED'
    g = s.get('grain'); m.use_backface_culling = name not in ALPHA and not s.get('two_sided')
    if g:
        for kind in ('normal', 'orm'):
            f = TEX/f'{g[0]}_{kind}.png'
            if not f.exists(): continue
            key = f'{g[0]}_{kind}_{size}'; im = bpy.data.images.get(key)
            if im is None:
                im = bpy.data.images.load(str(f)); im.name = key; im.colorspace_settings.name = 'Non-Color'
                if im.size[0] > size: im.scale(size, size)
                im.pack()
            n = t.nodes.new('ShaderNodeTexImage'); n.image = im
            if kind == 'normal':
                k = t.nodes.new('ShaderNodeNormalMap'); k.inputs['Strength'].default_value = s.get('web_bump', 1.0); t.links.new(n.outputs['Color'], k.inputs['Color']); t.links.new(k.outputs['Normal'], i['Normal'])
            else:       # roughness map is stored around 0.5: factor keeps the SPEC value as mean
                q = t.nodes.new('ShaderNodeSeparateColor'); t.links.new(n.outputs['Color'], q.inputs['Color']); u = t.nodes.new('ShaderNodeMath'); u.operation = 'MULTIPLY'; u.inputs[1].default_value = min(s.get('rough', .5)/.5, 2.0); t.links.new(q.outputs['Green'], u.inputs[0]); t.links.new(u.outputs[0], i['Roughness'])
    return m
def convert(level, master):
    L = LEVELS[level]; t0 = time.time(); bpy.ops.wm.open_mainfile(filepath=str(master)); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); groups = {}; seen = {}; n_in = n_out = 0
    src = [o for o in bpy.data.objects if o.type == 'MESH' and 'group' in o and not o.get('fine') and not o.get('optional') and not o.get('master_only')]
    for k, o in enumerate(src):
        mat = o.data.materials[0].name; tol = min(L['tol'], .1) if mat in DECAL else L['tol']*float(o.get('web_tol', 1)); key = (o.data.name, round(tol, 3)) if o.data.users > 1 and not o.modifiers else None
        if key and key in seen: r = seen[key][0].copy(); nt = seen[key][1]; r.transform(o.matrix_world)
        else:
            if key: Mi = o.matrix_world.copy(); me = W.baked(o, dg); me.transform(Mi.inverted())
            else: me = W.baked(o, dg)
            nt = W.tris(me); r = W.reduce(me, tol); bpy.data.meshes.remove(me)
            if key: seen[key] = (r.copy(), nt); r.transform(Mi)
        n_in += nt; n_out += W.tris(r)
        if mat in DECAL and level != 'high':        # keep flat graphics clear of the reduced surface below
            v = W.coords(r); a = np.zeros_like(v); li = np.empty(len(r.loops), np.int32); r.loops.foreach_get('vertex_index', li); np.add.at(a, li, np.array([c.vector for c in r.corner_normals], np.float32)); a /= np.linalg.norm(a, axis=1, keepdims=True)+1e-9; r.vertices.foreach_set('co', (v+a*L['tol']*1.1e-3).astype(np.float32).ravel())
        W.box_uv(r, mat); groups.setdefault((o['group'], mat), []).append(r)
    print(f'{level}: {len(src)} objects {n_in} -> {n_out} triangles, {time.time()-t0:.0f} s', flush=True)
    joined = [(g, m, W.join(ms, f'{g}__{m}')) for (g, m), ms in sorted(groups.items())]; wm = {}
    bpy.ops.wm.read_factory_settings(use_empty=True) if False else None
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for c in list(bpy.data.collections): bpy.data.collections.remove(c)
    bpy.ops.outliner.orphans_purge(do_recursive=True) if False else None
    col = bpy.data.collections.new('MT09_2024_WEB'); bpy.context.scene.collection.children.link(col); objs = []
    for g, m, me in joined:
        me.materials.clear()
        if m not in wm: wm[m] = web_material(m, L['tex'])
        me.materials.append(wm[m]); o = bpy.data.objects.new(f'{g}__{m}', me); o['group'] = g; col.objects.link(o); objs.append(o)
    clear = [o for o in objs if o.name.rsplit('__', 1)[1] in ALPHA]; solid = [o for o in objs if o not in clear]
    stock = [o for o in solid if o['group'].startswith('stock_')]; fixed = [o for o in solid if o not in stock]
    vis = W.bake_ao(fixed, hide=clear+stock, samples=32); vis.update(W.bake_ao(stock, hide=clear, samples=32)); gone = sum(W.drop_hidden(o, vis[o.name]) for o in solid)
    for o in [o for o in objs if not len(o.data.polygons)]: objs.remove(o); solid.remove(o); bpy.data.objects.remove(o)
    ao = W.bake_ao(solid, hide=clear, samples=96)
    for o in objs:
        me = o.data; a = me.color_attributes.get('ao') or me.color_attributes.new('ao', 'FLOAT_COLOR', 'POINT'); v = np.ones(len(me.vertices)) if o in clear else np.clip(ao[o.name], .03, 1)
        a.data.foreach_set('color', np.stack([v, v, v, np.ones_like(v)], 1).astype(np.float32).ravel()); me.color_attributes.active_color = a
    final = sum(W.tris(o.data) for o in objs); print(f'  hidden faces removed {gone}, final {final} triangles in {len(objs)} nodes, {time.time()-t0:.0f} s', flush=True)
    for o in objs: o.name = o.name
    for k, m in wm.items():
        x = bpy.data.materials.get(k)
        if x: x.name = k+'_old'
        m.name = k
    out = ROOT/f"models/MT09_2024_WEB{L['suffix']}.glb"; raw = out.with_suffix('.raw.glb')
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    if level == 'web':
        for i in bpy.data.images:
            if not i.packed_file and i.source == 'FILE' and i.users: i.pack()
        bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'models/MT09_2024_WEB.blend'), compress=True)
    bpy.ops.export_scene.gltf(filepath=str(raw), export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_normals=True, export_tangents=False, export_texcoords=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True, export_materials='EXPORT', export_image_format='WEBP', export_image_quality=88, export_animations=False, export_skins=False, export_morph=False, export_cameras=False, export_lights=False, export_extras=False)
    info = pack_glb.pack(raw, out); raw.unlink(); info.update(level=level, tolerance_mm=L['tol'], triangles=final, nodes=len(objs), gzip_bytes=len(gzip.compress(out.read_bytes(), 6)), seconds=round(time.time()-t0)); print('  ', json.dumps(info), flush=True); return info
def main():
    p = argparse.ArgumentParser(); p.add_argument('--level', default='web'); p.add_argument('--master', default=str(ROOT/'models/MT09_2024_MASTER.blend')); a = p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    lock = dev.slot(); f = ROOT/'reports/performance.json'; rep = json.loads(f.read_text(encoding='utf8')) if f.exists() else {}
    for l in a.level.split(','): rep.setdefault('export', {})[l] = convert(l, Path(a.master))
    f.parent.mkdir(exist_ok=True); f.write_text(json.dumps(rep, indent=1, ensure_ascii=False), encoding='utf8')
if __name__ == '__main__': main()
