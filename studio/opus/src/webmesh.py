"""Web conversion helpers: error-bounded decimation, normal transfer, box UVs, vertex AO, hidden-face removal."""
import bpy, bmesh, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import materials, shade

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
def surface(me):
    """true(points, face normals) -> direction of the surface of me there, interpolated from its corner normals; on thin parts the side that faces the same way"""
    me.calc_loop_triangles(); n = len(me.loop_triangles); v = np.empty(n*3, np.int32); me.loop_triangles.foreach_get('vertices', v); l = np.empty(n*3, np.int32); me.loop_triangles.foreach_get('loops', l); v, l = v.reshape(-1, 3), l.reshape(-1, 3)
    V = coords(me).astype(float); C = np.empty(len(me.loops)*3, np.float32); me.corner_normals.foreach_get('vector', C); C = C.reshape(-1, 3); t = BVHTree.FromPolygons(V.tolist(), v.tolist()); G = shade.unit(np.cross(V[v[:, 1]]-V[v[:, 0]], V[v[:, 2]]-V[v[:, 0]]))
    def true(Q, F, reach=.002):
        f = np.empty(len(Q), np.int64); H = np.empty((len(Q), 3))
        for i, q in enumerate(Q.tolist()): p, _, f[i], _ = t.find_nearest(q); H[i] = p
        lost = (G[f]*F).sum(1) < .25; none = []
        for i in np.flatnonzero(lost):
            h = [(float(G[r[2]]@F[i])-r[3]/reach*.3, r[2], r[0]) for r in t.find_nearest_range(Q[i].tolist(), reach) if G[r[2]]@F[i] > .25]
            if h: _, f[i], H[i] = max(h, key=lambda r: r[0])
            else: none.append(i)
        A, B, D = V[v[f, 0]], V[v[f, 1]]-V[v[f, 0]], V[v[f, 2]]-V[v[f, 0]]; x = H-A; a, b, c, d, e = (B*B).sum(1), (B*D).sum(1), (D*D).sum(1), (x*B).sum(1), (x*D).sum(1); k = np.maximum(a*c-b*b, 1e-30); s = np.clip((c*d-b*e)/k, 0, 1); r = np.clip((a*e-b*d)/k, 0, 1-s)
        N = shade.unit(C[l[f, 0]]*(1-s-r)[:, None]+C[l[f, 1]]*s[:, None]+C[l[f, 2]]*r[:, None]); N[none] = F[none]; return N
    return true
def fit_normals(me, true):
    """corner normals of the triangle mesh me after the surface true (src/shade.py)"""
    if len(me.loops) != 3*len(me.polygons): bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    me.shade_smooth(); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); me.normals_split_custom_set(shade.fitted(coords(me).astype(float), li.reshape(-1, 3), true).reshape(-1, 3).tolist()); return me
def bend(me, out, seen=None, n=2000):
    """80th percentile of the angle (degrees) between the true surface direction and the interpolated normal of the reduced mesh: what gloss paint shows as facets.
    seen = (points, directions) of the visible surface (src/seen.py); without it samples by area, those on edges and on the far side of a thin shell do not count"""
    if seen is None:
        m = len(me.polygons); a = np.empty(m); me.polygons.foreach_get('area', a); c = np.empty(m*3); me.polygons.foreach_get('center', c); q = np.empty(m*3); me.polygons.foreach_get('normal', q); c, q = c.reshape(-1, 3), q.reshape(-1, 3)
        if a.sum() <= 0: return 0.
        i = np.random.default_rng(3).choice(m, min(n, m), p=a/a.sum()); c, q, wide = c[i], q[i], 60
    else: i = np.random.default_rng(3).permutation(len(seen[0]))[:n]; c, q, wide = seen[0][i].astype(float), seen[1][i].astype(float), 78
    V = coords(out).astype(float); t = BVHTree.FromPolygons(V.tolist(), [tuple(p.vertices) for p in out.polygons]); N = np.array([x.vector for x in out.corner_normals]); e = []
    for x, y in zip(c, q):
        p, _, f, d = t.find_nearest(Vector(x))
        if f is None or d > .004: continue
        P = out.polygons[f]; w = list(P.vertices)
        if len(w) != 3: continue
        A, B, C = V[w]; u, v, x = B-A, C-A, np.array(p)-A; d00, d01, d11, d20, d21 = u@u, u@v, v@v, x@u, x@v; d = d00*d11-d01*d01
        if d < 1e-20: continue
        b, g = (d11*d20-d01*d21)/d, (d00*d21-d01*d20)/d; s = N[P.loop_start]*(1-b-g)+N[P.loop_start+1]*b+N[P.loop_start+2]*g; e.append(math.degrees(math.acos(max(-1, min(1, float(s@y)/(np.linalg.norm(s)+1e-9))))))
    e = [x for x in e if x < wide]; return float(np.percentile(e, 80)) if e else 0.
def reduce(me, tol, floor=8, angle=None, most=30000, name='', seen=None):
    """collapse until the 95th percentile deviation reaches tol mm (and, for gloss paint, the surface direction angle degrees, with at most `most` triangles). Returns a new mesh with normals of the original."""
    n0 = tris(me); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); hi = coords(me)[np.unique(li)]          # points without a face do not count
    if n0 <= 24: return me.copy()
    lo, hit, best = math.log(max(floor/n0, 1e-3)), 0.0, None; true = surface(me)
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
    if best is None: best = dec(1.0); hit = 0.0
    out = fit_normals(best, true)
    if angle:          # finer until the reflections run smoothly
        e0 = e = bend(me, out, seen); n1, r = tris(out), hit; top = min(0., math.log(max(most, n1)/n0)); H = [(r, e)]
        while e > angle and r < top-1e-3:
            r = min(r+math.log(1.25), top); bpy.data.meshes.remove(out); out = fit_normals(dec(math.exp(r)), true); e = bend(me, out, seen); H.append((r, e))
            if len(H) > 4 and e > .88*H[-5][1]: r, e = H[-5]; bpy.data.meshes.remove(out); out = fit_normals(dec(math.exp(r)), true); break          # 2.4 times the triangles for less than an eighth: what is left is the master itself
        print(f'  gloss {name}: {n0} -> {n1} -> {tris(out)} triangles, direction error {e0:.1f} -> {e:.1f} degrees'+('' if seen else ' (not visible)'), flush=True)
    return out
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
    if not objs: return {}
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
def seen_between(ob, dead, bvh, step=.005, reach=.35):
    """faces of the list whose corners are all hidden but whose middle can be seen (a pin with both ends inside other parts)"""
    V = coords(ob.data).astype(float); k = np.arange(24)+.5; th = np.arccos(1-.97*k/24); ph = k*2.399963; D = np.stack([np.sin(th)*np.cos(ph), np.sin(th)*np.sin(ph), np.cos(th)], 1); D = D[np.argsort(-D[:, 2])]; out = []
    for i in dead:
        p = V[list(ob.data.polygons[i].vertices)]; e = [np.linalg.norm(p[(j+1) % 3]-p[j]) for j in range(3)]; j = int(np.argmax(e))
        if e[j] < .003: continue
        a, b, c = p[j], p[(j+1) % 3], p[(j+2) % 3]; n = np.cross(b-a, c-a); l = np.linalg.norm(n)
        if l < 1e-12: continue
        n /= l; u = (b-a)/e[j]; w = np.cross(n, u); R = np.stack([u, w, n], 1); T = [Vector(R@d) for d in D]; s = float(np.dot(c-a, u))/e[j]; m = min(int(np.ceil(e[j]/step)), 14); hit = False
        for q in (np.arange(m)+.5)/m:
            far = a+(c-a)*(q/s) if q < s and s > 1e-6 else b+(c-b)*((1-q)/max(1-s, 1e-6)); o = Vector((a+(b-a)*q)*.5+far*.5+n*6e-5)
            if any(bvh.ray_cast(o, d, reach)[0] is None for d in T): hit = True; break
        if hit: out.append(i)
    return out
def drop_hidden(ob, ao, bvh=None, limit=.004):
    """delete faces that are never seen from outside: no corner is, and neither is the face between them (bvh = all parts that can cover it)"""
    A = np.array([ao[v] for p in ob.data.polygons for v in p.vertices]).reshape(-1, 3); dead = np.flatnonzero((A < limit).all(1)).tolist(); keep = set(seen_between(ob, dead, bvh)) if bvh else set(); dead = [i for i in dead if i not in keep]
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in dead], context='FACES'); bm.to_mesh(ob.data); bm.free(); return len(dead), len(keep)
def scene_bvh(objs):
    v = []; f = []; n = 0
    for o in objs: c = coords(o.data); v.append(c); a = np.empty(len(o.data.polygons)*3, np.int64); o.data.polygons.foreach_get('vertices', a); f.append(a.reshape(-1, 3)+n); n += len(c)
    return BVHTree.FromPolygons(np.concatenate(v).tolist(), np.concatenate(f).tolist())
def edit(me, change):
    """change(bm) edits the mesh; every corner keeps its normal, new corners get the interpolated one. Returns the number of added faces"""
    N = np.array([c.vector for c in me.corner_normals], np.float32); me.attributes.new('nrm', 'FLOAT_VECTOR', 'CORNER').data.foreach_set('vector', N.ravel()); n0 = len(me.polygons); bm = bmesh.new(); bm.from_mesh(me); change(bm); n1 = len(bm.faces)
    if n1 != n0: bm.to_mesh(me)
    bm.free(); a = me.attributes['nrm']; M = np.empty(len(a.data)*3, np.float32); a.data.foreach_get('vector', M); M = M.reshape(-1, 3); me.attributes.remove(a)
    if n1 != n0: me.normals_split_custom_set((M/np.maximum(np.linalg.norm(M, axis=1, keepdims=True), 1e-9)).tolist())
    return n1-n0
def triangulate(me): return edit(me, lambda bm: bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3]))
def open_edges(ob, ao, step):
    """Shade is stored per corner. A long face that starts inside another part would be dark along its whole length: split such edges."""
    A = np.asarray(ao)
    def change(bm):
        fl = bm.faces.layers.int.new('mark'); bm.verts.ensure_lookup_table(); shut = {v for v in bm.verts if A[v.index] < .02}; light = {v: A[v.index] for v in bm.verts}
        lim = bm.faces.layers.float.new('limit')          # no edge below a quarter of the original one: the number of faces grows with the square
        for f in bm.faces: f[fl] = int(all(v in shut for v in f.verts)); f[lim] = max(step, .26*max(e.calc_length() for e in f.edges))
        mixed = [e for e in bm.edges if (e.verts[0] in shut) != (e.verts[1] in shut) and max(light[v] for v in e.verts) > .25 and e.calc_length() > 2.4*step]
        if mixed: bmesh.ops.subdivide_edges(bm, edges=mixed, cuts=1, use_grid_fill=False)
        for _ in range(3):
            E = list({e for f in bm.faces if f[fl] for e in f.edges if e.calc_length() > f[lim]})
            if not E: break
            bmesh.ops.subdivide_edges(bm, edges=E, cuts=1, use_grid_fill=False)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3]); bm.faces.layers.int.remove(bm.faces.layers.int['mark']); bm.faces.layers.float.remove(bm.faces.layers.float['limit'])
    return edit(ob.data, change)
