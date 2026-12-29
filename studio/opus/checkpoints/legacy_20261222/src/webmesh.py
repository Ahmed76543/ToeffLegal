"""Web conversion helpers: error-bounded decimation, normal transfer, box UVs, vertex AO, hidden-face removal."""
import bpy, bmesh, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import materials

def coords(me):
    a = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', a); return a.reshape(-1, 3)
def tris(me): return sum(len(p.vertices)-2 for p in me.polygons)
def baked(ob, dg):
    """evaluated copy in world space"""
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=False, depsgraph=dg); nrm = None
    if me.has_custom_normals: n = np.array([c.vector for c in me.corner_normals], np.float32)
    else: n = None
    M = ob.matrix_world; me.transform(M)
    if M.determinant() < 0: me.flip_normals()
    if n is not None:
        R = np.array(M.to_3x3().normalized()); me.normals_split_custom_set((n@R.T).tolist())
    for a in [a for a in me.attributes if a.name.startswith('crease')]: me.attributes.remove(a)
    return me
def _apply(me, setup):
    o = bpy.data.objects.new('_w', me); bpy.context.scene.collection.objects.link(o); setup(o); dg = bpy.context.evaluated_depsgraph_get(); new = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); return new
def deviation(hi_co, lo):
    """95th percentile and maximum distance (mm) of original points to the reduced surface"""
    t = BVHTree.FromPolygons([v.co for v in lo.vertices], [tuple(p.vertices) for p in lo.polygons])
    i = np.linspace(0, len(hi_co)-1, min(len(hi_co), 1200)).astype(int); d = np.array([(t.find_nearest(Vector(hi_co[k]))[3] or 0) for k in i])*1000
    return float(np.percentile(d, 95)), float(d.max())
def reduce(me, tol, floor=8):
    """collapse until the 95th percentile deviation reaches tol mm. Returns a new mesh with normals of the original."""
    n0 = tris(me); hi = coords(me)
    if n0 <= 24: return me.copy()
    lo, hit, best = math.log(max(floor/n0, 1e-3)), 0.0, None
    def dec(r):
        def s(o): m = o.modifiers.new('d', 'DECIMATE'); m.ratio = r; m.use_collapse_triangulate = True
        return _apply(me, s)
    for _ in range(6):
        mid = (lo+hit)/2; c = dec(math.exp(mid)); p95, mx = deviation(hi, c) if len(c.polygons) else (9e9, 9e9)
        if p95 <= tol and mx <= 4*tol:
            hit = mid
            if best: bpy.data.meshes.remove(best)
            best = c
        else: lo = mid; bpy.data.meshes.remove(c)
    if best is None: best = dec(1.0)
    src = bpy.data.objects.new('_src', me); bpy.context.scene.collection.objects.link(src); best.shade_smooth()
    def s(o):
        m = o.modifiers.new('n', 'DATA_TRANSFER'); m.object = src; m.use_loop_data = True; m.data_types_loops = {'CUSTOM_NORMAL'}; m.loop_mapping = 'NEAREST_POLYNOR'
    out = _apply(best, s); bpy.data.objects.remove(src); bpy.data.meshes.remove(best); return out
def box_uv(me, mat):
    """planar UVs per dominant axis, scaled so that 1.0 = one texture tile of the material (mm)"""
    g = materials.SPEC[mat].get('grain'); tile = (g[1] if g else 100)/1000; uv = me.uv_layers.get('uv') or me.uv_layers.new(name='uv'); n = len(me.loops)
    co = coords(me); li = np.empty(n, np.int32); me.loops.foreach_get('vertex_index', li); nf = len(me.polygons); fn = np.empty(nf*3, np.float32); me.polygons.foreach_get('normal', fn); lt = np.empty(nf, np.int32); me.polygons.foreach_get('loop_total', lt)
    ax = np.abs(fn.reshape(-1, 3)).argmax(1); sg = np.sign(np.take_along_axis(fn.reshape(-1, 3), ax[:, None], 1))[:, 0]; ax = np.repeat(ax, lt); sg = np.repeat(sg, lt); p = co[li]/tile
    u = np.where(ax == 0, p[:, 1]*sg, np.where(ax == 1, -p[:, 0]*sg, p[:, 0])); v = np.where(ax == 2, p[:, 1]*sg, p[:, 2]); uv.data.foreach_set('uv', np.stack([u, v], 1).astype(np.float32).ravel())
def weld(me, dist=2e-6):
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6); bm.to_mesh(me); bm.free()
def join(meshes, name):
    """one mesh from many, keeping corner normals and uv"""
    V, L, T, N, U = [], [], [], [], []; b = 0
    for me in meshes:
        c = coords(me); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); lt = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_total', lt)
        n = np.array([q.vector for q in me.corner_normals], np.float32).reshape(-1, 3); u = np.zeros(len(me.loops)*2, np.float32)
        if me.uv_layers: me.uv_layers[0].data.foreach_get('uv', u)
        V.append(c); L.append(li+b); T.append(lt); N.append(n); U.append(u.reshape(-1, 2)); b += len(c)
    V, L, T, N, U = map(np.concatenate, (V, L, T, N, U)); me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(len(L)); me.loops.foreach_set('vertex_index', L); me.polygons.add(len(T)); me.polygons.foreach_set('loop_start', np.r_[0, np.cumsum(T)[:-1]].astype(np.int32)); me.polygons.foreach_set('loop_total', T)
    me.update(calc_edges=True); me.shade_smooth(); me.uv_layers.new(name='uv').data.foreach_set('uv', U.ravel()); me.normals_split_custom_set(N.tolist()); return me
def bake_ao(objs, hide=(), samples=48, distance=.35, name='ao'):
    """Cycles ambient occlusion into a corner colour attribute of every object in objs"""
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = samples; s.cycles.use_denoising = False
    if s.world is None: s.world = bpy.data.worlds.new('w')
    s.world.light_settings.distance = distance; old = {}
    for o in hide: old[o] = o.hide_render; o.hide_render = True
    for o in objs:
        me = o.data; a = me.color_attributes.get(name) or me.color_attributes.new(name, 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = a; me.color_attributes.render_color_index = me.color_attributes.active_color_index
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.bake(type='AO', target='VERTEX_COLORS', use_clear=True)
    for o, v in old.items(): o.hide_render = v
    out = {}
    for o in objs:
        a = o.data.color_attributes[name]; c = np.empty(len(a.data)*4, np.float32); a.data.foreach_get('color', c); out[o.name] = c.reshape(-1, 4)[:, 0]
    return out
def drop_hidden(ob, ao, limit=.004):
    """delete faces whose vertices never see the outside"""
    bm = bmesh.new(); bm.from_mesh(ob.data); dead = [f for f in bm.faces if all(ao[v.index] < limit for v in f.verts)]; n = len(dead); bmesh.ops.delete(bm, geom=dead, context='FACES'); bm.to_mesh(ob.data); bm.free(); return n
