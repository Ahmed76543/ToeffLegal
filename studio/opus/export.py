"""MASTER -> web model.

blender -b --factory-startup --python-exit-code 1 -P export.py -- [--level mobile,web,ultra] [--master file.blend]

Levels: MASTER = models/MT09_2024_MASTER.blend (Cycles), ULTRA = _ULTRA.glb (close-ups, fast desktop), HIGH = level web, MT09_2024_WEB.glb without suffix
(the file the website loads), MOBILE = _MOBILE.glb. All three have the same nodes, materials and mount points.

Steps: evaluated meshes without master-only detail -> error-bounded reduction with the normals of the original ->
one mesh per website node `<group>__<material>` -> vertex ambient occlusion (COLOR_0) -> hidden faces removed ->
tiling PBR maps -> Blender glTF exporter (+Y up) -> KHR_mesh_quantization. Writes models/MT09_2024_WEB*.glb/.blend
and reports/performance.json.
"""
import bpy, sys, json, argparse, time, gzip, re
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent; SRC = ROOT/'src'; sys.path[:0] = [str(SRC), str(SRC/'refcal'), str(ROOT)]
import dev, kit, materials, webmesh as W, pack_glb, seen as visible
#          tolerance mm (95 % of the original points), direction error of the visible paint in degrees and the most triangles a panel may get for it, longest edge m of faces that come out of another part, 'fine' parts of the master up to this number of triangles, texture edge
LEVELS = dict(mobile=dict(tol=1.1, angle=3, most=8000, split=.03, fine=2600, tex=256, suffix='_MOBILE'), web=dict(tol=.38, angle=1.6, most=20000, split=.02, fine=20000, tex=512, suffix=''), ultra=dict(tol=.14, angle=1, most=50000, split=.014, fine=20000, tex=1024, suffix='_ULTRA'))
SWAP = {'cooling.radiator.core_web': 'core', 'suspension.shock.bump_rubber': 'trim'}          # radiator: the fins (27'000 triangles) are one surface behind the real tubes, the MASTER alone has them as geometry; bump rubber: material that its group already has
PAINT = {'graphite', 'cowl', 'fairing'}          # gloss shows every facet: these panels must also keep the surface direction
LOOSE = {'weld': 2.2, 'chain': 1.5, 'hose': 1.3, 'sidewall': 1.5}          # many small round parts that nobody sees up close
DECAL = {'stripe', 'print', 'white', 'sidewall', 'lettering', 'model_print'}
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
def convert(level, master, only=None):
    L = LEVELS[level]; t0 = time.time(); bpy.ops.wm.open_mainfile(filepath=str(master)); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); groups = {}; seen = {}; n_in = n_out = 0
    use = [o for o in bpy.data.objects if o.type == 'MESH' and 'group' in o and not o.get('optional') and not o.get('master_only')]; mat_of = lambda o: SWAP.get(o.name, o.data.materials[0].name)
    src = [o for o in use if not o.get('fine')]; pairs = {(o['group'], mat_of(o)) for o in src}; add = [o for o in use if o.get('fine') and W.tris(o.data) <= L['fine'] and (level == 'ultra' or '.text' not in o.name and (o['group'], mat_of(o)) in pairs)]          # small parts, as long as they need no extra draw call
    src += add; left = sorted(o.name for o in use if o not in src); f = ROOT/'data/web_left_out.json'; old = json.loads(f.read_text(encoding='utf8')) if f.exists() else {}; f.write_text(json.dumps({**(old if isinstance(old, dict) else {}), level: left}, indent=1), encoding='utf8') if not only else None; spots = visible.by_part(PAINT); print(f'{len(add)} fine parts taken along, {len(left)} left out', flush=True)
    if only: src = [o for o in src if re.search(only, o.name)]           # quick test of a few parts
    for k, o in enumerate(src):
        mat = mat_of(o); tol = min(L['tol'], .1) if mat in DECAL else L['tol']*float(o.get('web_tol', LOOSE.get(mat, 1))); key = (o.data.name, round(tol, 3)) if o.data.users > 1 and not o.modifiers else None
        if key and key in seen: r = seen[key][0].copy(); nt = seen[key][1]; r.transform(o.matrix_world)
        else:
            if key: Mi = o.matrix_world.copy(); me = W.baked(o, dg); me.transform(Mi.inverted())
            else: me = W.baked(o, dg)
            nt = W.tris(me); r = W.reduce(me, tol, angle=L['angle'] if mat in PAINT else None, most=L['most'], name=o.name, seen=spots.get(o.name)); bpy.data.meshes.remove(me)
            if key: seen[key] = (r.copy(), nt); r.transform(Mi)
        n_in += nt; n_out += W.tris(r)
        if mat in DECAL:        # keep flat graphics clear of the reduced surface below, otherwise both hide each other and vanish
            v = W.coords(r); a = np.zeros_like(v); li = np.empty(len(r.loops), np.int32); r.loops.foreach_get('vertex_index', li); np.add.at(a, li, np.array([c.vector for c in r.corner_normals], np.float32)); a /= np.linalg.norm(a, axis=1, keepdims=True)+1e-9; r.vertices.foreach_set('co', (v+a*max(L['tol']*1.1, .3)*1e-3).astype(np.float32).ravel())
        W.box_uv(r, mat); groups.setdefault((o['group'], mat), []).append(r)
    print(f'{level}: {len(src)} objects {n_in} -> {n_out} triangles, {time.time()-t0:.0f} s', flush=True)
    joined = [(g, m, W.join(ms, f'{g}__{m}')) for (g, m), ms in sorted(groups.items())]; wm = {}
    bpy.ops.wm.read_factory_settings(use_empty=True) if False else None
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for c in list(bpy.data.collections): bpy.data.collections.remove(c)
    bpy.ops.outliner.orphans_purge(do_recursive=True) if False else None
    col = bpy.data.collections.new('MT09_2024_WEB'); bpy.context.scene.collection.children.link(col); objs = []
    for g, m, me in joined:
        W.triangulate(me); me.validate(clean_customdata=False); me.materials.clear()
        if m not in wm: wm[m] = web_material(m, L['tex'])
        me.materials.append(wm[m]); o = bpy.data.objects.new(f'{g}__{m}', me); o['group'] = g; col.objects.link(o); objs.append(o)
    clear = [o for o in objs if o.name.rsplit('__', 1)[1] in ALPHA]; solid = [o for o in objs if o not in clear]
    stock = [o for o in solid if o['group'].startswith('stock_')]; fixed = [o for o in solid if o not in stock]
    vis = W.bake_ao(fixed, hide=clear+stock, samples=32); vis.update(W.bake_ao(stock, hide=clear, samples=32)); Bf, Bs = W.scene_bvh(fixed), W.scene_bvh(solid); cut = [W.drop_hidden(o, vis[o.name], Bf if o in fixed else Bs) for o in solid]; gone = sum(c[0] for c in cut); print(f'  seen only between hidden corners, kept: {sum(c[1] for c in cut)} faces, {time.time()-t0:.0f} s', flush=True)
    for o in [o for o in objs if not len(o.data.polygons)]: objs.remove(o); solid.remove(o); bpy.data.objects.remove(o)
    vis = W.bake_ao(solid, hide=clear, samples=32); print(f'  long faces split where they leave another part: +{sum(W.open_edges(o, vis[o.name], L["split"]) for o in solid)} faces', flush=True)
    for o in solid: o.data.validate(clean_customdata=False)
    ao = W.bake_ao(solid, hide=clear, samples=96); more = [W.drop_hidden(o, ao[o.name], Bf if o in fixed else Bs) for o in solid]; print(f'  hidden pieces of split faces removed {sum(c[0] for c in more)}', flush=True)
    for o in solid: c = np.empty(len(o.data.vertices)*4, np.float32); o.data.color_attributes['ao'].data.foreach_get('color', c); ao[o.name] = c.reshape(-1, 4)[:, 0]
    for o in objs:
        me = o.data; a = me.color_attributes.get('ao') or me.color_attributes.new('ao', 'FLOAT_COLOR', 'POINT'); v = np.ones(len(me.vertices)) if o in clear else np.clip(ao[o.name], .03, 1)
        a.data.foreach_set('color', np.stack([v, v, v, np.ones_like(v)], 1).astype(np.float32).ravel()); me.color_attributes.active_color = a
    final = sum(W.tris(o.data) for o in objs); print(f'  hidden faces removed {gone}, final {final} triangles in {len(objs)} nodes, {time.time()-t0:.0f} s', flush=True)
    for o in objs: o.name = o.name
    for k, m in wm.items():
        x = bpy.data.materials.get(k)
        if x: x.name = k+'_old'
        m.name = k
    out = ROOT/('.bench/MT09_2024_WEB_TEST.glb' if only else f"models/MT09_2024_WEB{L['suffix']}.glb"); out.parent.mkdir(exist_ok=True); raw = out.with_suffix('.raw.glb')
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    if level == 'web':
        for i in bpy.data.images:
            if not i.packed_file and i.source == 'FILE' and i.users: i.pack()
        bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'models/MT09_2024_WEB.blend'), compress=True)
    bpy.ops.export_scene.gltf(filepath=str(raw), export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_normals=True, export_tangents=False, export_texcoords=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True, export_materials='EXPORT', export_image_format='WEBP', export_image_quality=88, export_animations=False, export_skins=False, export_morph=False, export_cameras=False, export_lights=False, export_extras=False)
    info = pack_glb.pack(raw, out); raw.unlink(); 
    if level == 'web' and not only:          # factors as materials.py and variants.py define them: starting point of scripts/viewer_look.py
        import variants; V = variants.web(look=False)['variants']; (ROOT/'data/web_base.json').write_text(json.dumps(dict(midnight_cyan={m['name']: pack_glb.factors(m) for m in pack_glb.read(out)[0]['materials']}, **{c: {n: {k: v for k, v in s.items() if k != 'baseColorHex'} for n, s in V[c]['materials'].items()} for c in V if c != 'midnight_cyan'}), indent=1), encoding='utf8')
    info['bytes'] = pack_glb.retune(out); info.update(level=level, tolerance_mm=L['tol'], triangles=final, nodes=len(objs), gzip_bytes=len(gzip.compress(out.read_bytes(), 6)), seconds=round(time.time()-t0)); print('  ', json.dumps(info), flush=True); return info
def main():
    p = argparse.ArgumentParser(); p.add_argument('--level', default='web'); p.add_argument('--only', help='regular expression of part names: writes .bench/MT09_2024_WEB_TEST.glb and no report'); p.add_argument('--master', default=str(ROOT/'models/MT09_2024_MASTER.blend')); a = p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    lock = dev.slot(); f = ROOT/'reports/performance.json'; rep = json.loads(f.read_text(encoding='utf8')) if f.exists() else {}
    for l in a.level.split(','): rep.setdefault('export', {})[l] = convert(l, Path(a.master), a.only); [rep['export'].pop(o, None) for o in ('low', 'high')]          # names before 22.12.2026
    if a.only: return
    f.parent.mkdir(exist_ok=True); f.write_text(json.dumps(rep, indent=1, ensure_ascii=False), encoding='utf8')
if __name__ == '__main__': main()
