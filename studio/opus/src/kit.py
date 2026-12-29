"""Mesh toolkit for the MT-09 model. Runs inside Blender 5.3 (numpy, no add-ons).

All coordinates passed in are the bike frame in mm: x forward, y up, z rider's right, origin on the ground midway
between the axles. Blender stores metres, Z up: (x,y,z)mm -> (x,-z,y)/1000. glTF export turns that into the web frame.

Every object has a custom property `group` (node name for the website, e.g. 'stock_exhaust') and one material.
fine=True marks detail that only the MASTER model gets.
"""
import time
import bpy, bmesh, fnmatch, math, os
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
import sdf, shade
from sdf import spline, round_poly, frame, _unit, _v

def to_bl(p): p = np.asarray(p, float); return np.stack([p[..., 0], -p[..., 2], p[..., 1]], -1)/1000
def from_bl(p): p = np.asarray(p, float); return np.stack([p[..., 0], p[..., 2], -p[..., 1]], -1)*1000
def mz(p): q = np.array(p, float); q[..., 2] *= -1; return q          # mirror to the other side
def circle(c, axis, r, n=32, start=0, up=(0, 1, 0)):
    u, v, w = frame(axis, up); t = np.deg2rad(start)+np.arange(n)*2*np.pi/n
    return _v(c)+np.outer(np.cos(t), u)*r+np.outer(np.sin(t), v)*r
def hexrad(af, t): return af/2/np.cos((t+np.pi/6) % (np.pi/3)-np.pi/6)

def _corners(me):
    """vertex index and face index of every face corner"""
    li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); lt = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_total', lt); return li, np.repeat(np.arange(len(lt)), lt)

class Kit:
    def __init__(s, module, only=None, h=1.0):
        s.module, s.only, s.h = module, only, h; s.made = []; s._mesh = {}; s.texts = {}; s.mounts = []
        s.col = bpy.data.collections.get(module) or bpy.data.collections.new(module)
        if s.col.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(s.col)
    # -- registry ------------------------------------------------------------------------------------
    def want(s, name): return s.only is None or any(fnmatch.fnmatch(name, p) for p in s.only.split(','))
    def _obj(s, name, me, mat, group, fine=False, origin=None):
        full = f'{s.module}.{name}'; old = bpy.data.objects.get(full)
        if old: bpy.data.objects.remove(old, do_unlink=True)
        ob = bpy.data.objects.new(full, me); s.col.objects.link(ob); ob['group'] = group; ob['fine'] = bool(fine)
        if origin is not None: ob.location = to_bl(origin)
        if mat and not len(me.materials): me.materials.append(material(mat))
        s.made.append(ob); return ob
    def get(s, name): return bpy.data.objects.get(f'{s.module}.{name}')
    def mount(s, id, slot, pos, axis=(0, 1, 0), forward=(1, 0, 0), part=None, size=None, note='', tol=None):
        """accessory anchor in the bike frame (mm). axis: main direction (thread, pivot, axle), forward: second direction.
        slot: accessories.js slot (mirror, riderPegs, exhaust, plate, ...). part: object it sits on. size: e.g. 'M10x1.25'.
        Call it unconditionally (also with --only); collected into data/mount_points.json by build.py."""
        s.mounts.append(dict(id=id, slot=slot, module=s.module, part=f'{s.module}.{part}' if part else None, position_mm=[round(float(q), 2) for q in pos],
                             axis=[round(float(q), 4) for q in _unit(axis)], forward=[round(float(q), 4) for q in _unit(forward)], size=size, note=note, **(dict(tolerance_mm=tol) if tol else {})))          # tol: anchors on an axis lie one radius away from the surface
    def add(s, name, verts, faces, mat, group, angle=35, bevel=0, seg=2, subsurf=0, crease=None, thick=0, fine=False, origin=None,
            normals=None, flip=False, recalc=False):
        """generic mesh. angle: smooth shading limit. bevel: edge radius mm on edges sharper than `angle`.
        subsurf levels with crease {(i,j):0..1}. thick: solidify inwards (mm). origin: object origin (mm)."""
        if not s.want(name): return None
        v = np.asarray(verts, float); v = v-_v(origin) if origin is not None else v
        me = bpy.data.meshes.new(name); fs = [tuple(int(i) for i in (f[::-1] if flip else f)) for f in faces]
        me.from_pydata(to_bl(v).tolist(), [], fs); me.validate()
        if recalc:
            bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        me.update(); s._shade(me, angle)
        if crease:
            a = me.attributes.new('crease_edge', 'FLOAT', 'EDGE'); look = {tuple(sorted(e.vertices)): e.index for e in me.edges}
            for k, c in crease.items():
                i = look.get(tuple(sorted(k)))
                if i is None: raise KeyError(f'{name}: crease {k} is not an edge')
                a.data[i].value = c
        if normals is not None: me.normals_split_custom_set_from_vertices(to_bl(normals).__mul__(1000).tolist())
        ob = s._obj(name, me, mat, group, fine, origin)
        if thick:
            m = ob.modifiers.new('thickness', 'SOLIDIFY'); m.thickness = thick/1000; m.offset = -1; m.use_even_offset = True
        if subsurf:
            m = ob.modifiers.new('subdivision', 'SUBSURF'); m.levels = m.render_levels = subsurf
        if bevel:
            m = ob.modifiers.new('edge radius', 'BEVEL'); m.width = bevel/1000; m.segments = seg; m.limit_method = 'ANGLE'; m.angle_limit = math.radians(angle); m.harden_normals = False
            m.use_clamp_overlap = True; w = ob.modifiers.new('weighted normals', 'WEIGHTED_NORMAL'); w.keep_sharp = True; w.weight = 60
            s._shade(me, 180)
        return ob
    @staticmethod
    def _shade(me, angle):
        me.shade_smooth()
        if angle < 180: me.set_sharp_from_angle(angle=math.radians(angle))
    # -- implicit castings ---------------------------------------------------------------------------
    def cast(s, name, f, lo, hi, mat, group, h=1.0, tris=40000, fine=False, mirror=False):
        """mesh an sdf shape (see sdf.py) and reduce it to about `tris` triangles, keeping exact normals.
        mirror=True also makes `<name>.L` from the right-hand part."""
        if not s.want(name): return None
        t_ = time.time(); v, q, n = sdf.mesh(f, lo, hi, h*s.h); me = bpy.data.meshes.new(name)
        if time.time()-t_ > 10: print(f'SLOW {s.module}.{name}: {time.time()-t_:.0f} s')
        if (v <= _v(lo)+1.5*h*s.h).any() or (v >= _v(hi)-1.5*h*s.h).any(): print(f'WARNING {s.module}.{name}: surface reaches the bounds lo/hi, part is cut open there')
        me.from_pydata(to_bl(v).tolist(), [], q.tolist()); me.update()
        ob = s._obj(name, me, mat, group, fine)
        if tris and 2*len(q) > tris:
            m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = tris/(2*len(q)); m.use_collapse_triangulate = True
            dg = bpy.context.evaluated_depsgraph_get(); new = bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); ob.modifiers.clear(); ob.data = new; bpy.data.meshes.remove(me); me = new; me.name = name
        c = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', c); p = from_bl(c.reshape(-1, 3)); me.shade_smooth()
        li, pid = _corners(me); fn = np.empty(len(me.polygons)*3, np.float32); me.polygons.foreach_get('normal', fn); fn = from_bl(fn.reshape(-1, 3)); fn /= np.linalg.norm(fn, axis=1, keepdims=True)+1e-12
        if len(li) == 3*len(me.polygons) and (np.diff(pid) >= 0).all(): N = shade.fitted(p.astype(float), li.reshape(-1, 3), lambda q, n: sdf.gradient(f, q, .06)).reshape(-1, 3)          # reduced mesh: large and small triangles side by side
        else: N = sdf.corner_normals(f, p, li, pid, fn, h*s.h)
        me.normals_split_custom_set((to_bl(N)*1000).tolist()); ob['sdf'] = True
        if mirror: s.mirror(name)
        return ob
    def mirror(s, name, new=None, group=None):
        """copy of an object mirrored to the left side (z -> -z), normals kept correct"""
        ob = s.get(name); new = new or name+'.L'
        if ob is None or not s.want(name): return None
        me = ob.data.copy(); me.name = new; M = Matrix.Diagonal((1, -1, 1, 1)); N = None
        if me.has_custom_normals: li, pid = _corners(me); N = np.array([c.vector for c in me.corner_normals], np.float32); o = np.lexsort((li, pid))
        me.transform(M); me.flip_normals()
        if N is not None: li, pid = _corners(me); n = np.empty_like(N); n[np.lexsort((li, pid))] = N[o]; n[:, 1] *= -1; me.normals_split_custom_set(n.tolist())          # flipping reorders the corners of a face
        o2 = s._obj(new, me, None, group or ob['group'], ob['fine']); o2.location = M@ob.location
        for m in ob.modifiers:
            k = o2.modifiers.new(m.name, m.type)
            for p in m.bl_rna.properties:
                if not p.is_readonly and p.identifier not in ('name', 'type'):
                    try: setattr(k, p.identifier, getattr(m, p.identifier))
                    except Exception: pass
        return o2
    # -- surfaces ------------------------------------------------------------------------------------
    def loft(s, name, rings, mat, group, loop=True, cap=True, close=False, **kw):
        """skin over rings of equal point count. loop: each ring closed. close: last ring joins the first."""
        r = np.asarray(rings, float); m, n = r.shape[:2]; f = []
        for j in range(m if close else m-1):
            a, b = j*n, (j+1) % m*n
            f += [(a+i, a+(i+1) % n, b+(i+1) % n, b+i) for i in range(n if loop else n-1)]
        if loop and cap and not close: f += [tuple(range(n))[::-1], tuple(range((m-1)*n, m*n))]
        return s.add(name, r.reshape(-1, 3), f, mat, group, recalc=kw.pop('recalc', loop), **kw)
    def grid(s, name, rows, mat, group, u=6, v=6, sharp_rows=(), sharp_cols=(), **kw):
        """smooth panel THROUGH a measured grid of points (rows x cols x 3). Catmull-Rom both ways; tangents break
        at sharp_rows / sharp_cols (feature lines). u = subdivisions along a row, v = between rows."""
        p = np.asarray(rows, float)
        def dens(p, n, sharp):
            cut = [0]+sorted(sharp)+[len(p)-1]; out = []
            for a, b in zip(cut[:-1], cut[1:]):
                if b > a: q = spline(p[a:b+1], n); out.append(q[:-1])
            return np.concatenate(out+[p[-1:]])
        p = dens(p, v, sharp_rows); p = np.swapaxes(dens(np.swapaxes(p, 0, 1), u, sharp_cols), 0, 1); m, n = p.shape[:2]
        f = [(j*n+i, j*n+i+1, (j+1)*n+i+1, (j+1)*n+i) for j in range(m-1) for i in range(n-1)]
        return s.add(name, p.reshape(-1, 3), f, mat, group, **kw)
    def pipe(s, name, path, r, mat, group, smooth=6, sides=24, cap=True, section=None, **kw):
        """tube along points (Catmull-Rom when smooth>1). r scalar or per given point. section: closed 2D profile
        [(a,b)] scaled by r instead of a circle (a along the path's 'up')."""
        p = np.asarray(path, float); r = np.broadcast_to(np.asarray(r, float), len(p)); q = np.c_[p, r]
        q = spline(q, smooth) if smooth > 1 and len(p) > 2 else q; p, r = q[:, :3], q[:, 3]
        t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); up = frame(t[0])[0]; rings = []
        sec = np.array([(np.cos(a), np.sin(a)) for a in np.arange(sides)*2*np.pi/sides]) if section is None else np.asarray(section, float)
        for i in range(len(p)):
            up = _unit(up-t[i]*(up@t[i])); w = np.cross(t[i], up); rings.append(p[i]+r[i]*(sec[:, :1]*up+sec[:, 1:]*w))
        return s.loft(name, rings, mat, group, cap=cap, **kw)
    def hose(s, name, path, r, mat, group, ribs=0, depth=.8, smooth=8, sides=24, **kw):
        """rubber hose; ribs = pitch in mm for a corrugated sleeve"""
        p = spline(path, smooth)
        if not ribs: return s.pipe(name, p, r, mat, group, smooth=1, sides=sides, **kw)
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; t = np.arange(0, L[-1], ribs/6)
        q = np.stack([np.interp(t, L, p[:, i]) for i in range(3)], 1); rr = r+depth*(np.cos(2*np.pi*t/ribs) > -.2)
        return s.pipe(name, q, rr, mat, group, smooth=1, sides=sides, **kw)
    def lathe(s, name, profile, centre, axis, mat, group, sides=64, closed=False, start=0, rfun=None, **kw):
        """revolve [(radius, height)] about axis through centre. closed: profile is a loop (rings, tyres).
        rfun(theta, i) optional radius multiplier."""
        u, v, w = frame(axis); t = np.deg2rad(start)+np.arange(sides)*2*np.pi/sides; c = _v(centre); R = []
        for i, (r, h) in enumerate(profile):
            k = r*(rfun(t, i) if rfun else np.ones(sides)); R.append(c+np.outer(k*np.cos(t), u)+np.outer(k*np.sin(t), v)+h*w)
        kw.setdefault('origin', centre)
        ends = not closed and (profile[0][0] > 1e-6 or profile[-1][0] > 1e-6)
        ob = s.loft(name, R, mat, group, cap=ends, close=closed, **kw)
        if ob is not None and not closed and (profile[0][0] <= 1e-6 or profile[-1][0] <= 1e-6):    # weld the pole rings into one vertex
            bm = bmesh.new(); bm.from_mesh(ob.data); n = len(profile); groups = []
            for j in [i for i in (0, n-1) if profile[i][0] <= 1e-6]:
                P = Vector(to_bl(c+profile[j][1]*w-_v(kw['origin'])).tolist()); groups.append([q for q in bm.verts if (q.co-P).length < 1e-6])
            for vs in groups:
                if len(vs) > 1: bmesh.ops.pointmerge(bm, verts=vs, merge_co=vs[0].co.copy())
            bm.to_mesh(ob.data); bm.free(); ob.data.update()
        return ob
    def rod(s, name, a, b, r, mat, group, r2=None, edge=.6, sides=32, **kw):
        a, b = _v(a), _v(b); L = np.linalg.norm(b-a); r2 = r if r2 is None else r2; e = min(edge, L*.4, r*.9, r2*.9)
        return s.lathe(name, [(r-e, 0), (r-.3*e, .3*e), (r, e), (r2, L-e), (r2-.3*e, L-.3*e), (r2-e, L)] if e > 0 else [(r, 0), (r2, L)], a, b-a, mat, group, sides=sides, **kw)
    def outline(s, polys, h0, h1, bevel=0, seg=3, res=None):
        """mesh from outer outline + holes: polys=[outer, hole, hole...] in 2D mm, extruded h0..h1, rims bevelled"""
        cu = bpy.data.curves.new('o', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = max((abs(h1-h0))/2-bevel, 0); cu.bevel_depth = bevel; cu.bevel_resolution = seg; cu.offset = -bevel
        for p in polys:
            sp = cu.splines.new('POLY'); sp.points.add(len(p)-1); sp.use_cyclic_u = True
            for q, a in zip(sp.points, p): q.co = (a[0], a[1], 0, 1)
        ob = bpy.data.objects.new('o', cu); bpy.context.scene.collection.objects.link(ob); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        bpy.data.objects.remove(ob); bpy.data.curves.remove(cu); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-4)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        v = np.array([a.co for a in me.vertices]).reshape(-1, 3); v[:, 2] += (h0+h1)/2; f = [tuple(a.vertices) for a in me.polygons]; bpy.data.meshes.remove(me); return v, f
    def plate(s, name, polys, h0, h1, mat, group, plane=None, bevel=.8, seg=2, **kw):
        """flat part from 2D outlines (first outer, rest holes). Default plane: side view (x,y), extruded along z.
        plane=(origin,u,v) like sdf.prism."""
        if not s.want(name): return None
        if np.ndim(polys[0][0]) == 0: polys = [polys]
        v, f = s.outline(polys, h0, h1, bevel, seg)
        if plane is not None:
            o, a, b = map(_v, plane); a = _unit(a); b = _unit(b-a*(a@b)); v = o+v[:, :1]*a+v[:, 1:2]*b+v[:, 2:]*np.cross(a, b)
        kw.setdefault('angle', 30); ob = s.add(name, v, f, mat, group, **kw)
        if ob: w = ob.modifiers.new('weighted normals', 'WEIGHTED_NORMAL'); w.keep_sharp = True; w.weight = 70
        return ob
    # -- fasteners: meshes are shared between copies -----------------------------------------------------
    def bolt(s, name, p, n, d=6, kind='flange', mat='steel', group='chassis', head=None, stub=0, **kw):
        """head of a screw sitting ON point p, pointing out along n. d = thread size (M6 -> 6).
        kind: flange | hex | socket | button | torx | nut | axlenut | cap. stub: thread protruding through a nut (mm)."""
        if not s.want(name): return None
        key = (kind, d, stub)
        if key not in s._mesh:
            t = np.arange(48)*2*np.pi/48; one = np.ones(48); af = {6: 10, 5: 8, 8: 12, 10: 14, 12: 17}.get(d, 1.6*d) if kind != 'hex' else 1.6*d; H = []
            def c(r, h): H.append((r*one, h))
            def x(a, h, lim=9e9): H.append((np.minimum(hexrad(a, t), lim), h))
            if kind in ('flange', 'hex', 'nut', 'axlenut'):
                k = .8*d; fl = kind in ('flange', 'nut'); rf = 1.12*d if d < 8 else 1.05*d
                if fl: c(rf-.2, 0); c(rf, .25); c(rf, .9); c(rf-.15, 1.1); x(af*1.02, 1.1+.16*d); x(af, 1.5+.16*d)
                else: x(af, 0)
                x(af, k*.9, af*.56); x(af*.985, k, af*.53); c(af*.46, k+.12)
                if kind == 'flange' or kind == 'hex': c(af*.36, k+.1); c(af*.30, k-.5); c(0, k-.55)
                else:
                    r = d/2; c(r+.5, k-.1); c(r+.1, k-.5); 
                    if stub: c(r, k-.4); c(r, stub+k-.6); c(r-.7, stub+k)
                    c(0, (stub if stub else -.6)+k)
            elif kind in ('socket', 'button', 'cap'):
                R = .78*d if kind == 'socket' else .95*d; k = d if kind == 'socket' else .6*d; a = {5: 4, 6: 5, 8: 6, 10: 8, 4: 3}.get(d, .8*d)
                if kind == 'button': c(R, 0); c(R, .12*d); c(.93*R, .33*d); c(.78*R, .5*d); c(.66*R, .58*d); c(a*.62, k)
                else: c(R-.1, 0); c(R, .15); c(R, k-.5); c(R-.15, k-.2); c(R-.45, k); c(a*.63, k)
                x(a, k-.25); x(a, k-.55*d); c(0, k-.6*d)
            elif kind == 'torx':
                R = .95*d; tr = lambda q: q*(1+.12*np.cos(6*t)); c(R, 0); c(R, .2*d); c(.9*R, .42*d); c(.7*R, .55*d); H.append((tr(.48*d), .56*d)); H.append((tr(.45*d), .2*d)); c(0, .18*d)
            V = []; F = []
            for r, h in H: V += [(a*math.cos(b), a*math.sin(b), h) for a, b in zip(r, t)]
            for j in range(len(H)-1): F += [(j*48+i, j*48+(i+1) % 48, (j+1)*48+(i+1) % 48, (j+1)*48+i) for i in range(48)]
            me = bpy.data.meshes.new(f'{kind}_M{d}'); me.from_pydata((np.array(V)/1000).tolist(), [], F); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7); bm.to_mesh(me); bm.free(); s._shade(me, 30); s._mesh[key] = me
        me = s._mesh[key]; mk = (key, mat)
        if mk not in s._mesh: m2 = me.copy(); m2.materials.append(material(mat)); s._mesh[mk] = m2
        ob = s._obj(name, s._mesh[mk], None, group, kw.get('fine', False)); n = Vector(to_bl(_unit(n))*1000)
        q = n.to_track_quat('Z', 'Y'); ob.matrix_world = Matrix.Translation(to_bl(p))@q.to_matrix().to_4x4()@Matrix.Rotation(math.radians(kw.get('turn', hash(name) % 60)), 4, 'Z'); return ob
    def clamp(s, name, c, axis, r, mat='steel', group='chassis', w=9, screw=90):
        """worm-drive hose clamp"""
        s.lathe(name, [(r, -w/2), (r+.9, -w/2), (r+.9, w/2), (r, w/2)], c, axis, mat, group, sides=48, closed=True)
        u, v, n = frame(axis); a = np.deg2rad(screw); o = np.cos(a)*u+np.sin(a)*v; t = np.cross(n, o); q = _v(c)+o*(r+4)
        s.rod(name+'.screw', q-t*7, q+t*7, 3.2, mat, group, sides=16); s.bolt(name+'.head', q+t*7, t, 4, 'hex', mat, group)
    # -- lettering and decals ---------------------------------------------------------------------------
    def glyphs(s, text, size, font=None, spacing=1.0, shear=0, weight=0):
        """triangulated text in 2D mm, centred on (0,0); size = cap height. -> verts(n,2), faces"""
        cu = bpy.data.curves.new('t', 'FONT'); cu.body = text; cu.space_character = spacing; cu.shear = shear; cu.offset = weight; cu.resolution_u = 4
        if font: cu.font = bpy.data.fonts.load(font, check_existing=True)
        ob = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(ob); me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(ob); bpy.data.curves.remove(cu); v = np.array([a.co[:2] for a in me.vertices]); f = [tuple(a.vertices) for a in me.polygons]; bpy.data.meshes.remove(me)
        lo, hi = v.min(0), v.max(0); return (v-(lo+hi)/2)*size/(hi-lo)[1], f
    def bvh(s, names):
        """ray target from object names (any module) or objects"""
        dg = bpy.context.evaluated_depsgraph_get(); V, F = [], []
        for o in names:
            o = bpy.data.objects.get(o) or s.get(o) if isinstance(o, str) else o; e = o.evaluated_get(dg); me = e.to_mesh(); b = len(V); V += [o.matrix_world@a.co for a in me.vertices]; F += [tuple(b+i for i in q.vertices) for q in me.polygons]; e.to_mesh_clear()
        return BVHTree.FromPolygons(V, F)
    def project(s, name, verts2d, faces, plane, onto, mat, group, lift=.12, height=0, res=4, reach=200, **kw):
        """press a flat graphic onto a surface. plane=(origin,u,v): graphic axes, projection along cross(u,v) inwards.
        height>0 gives a raised badge. res: max edge length mm (bends with the surface)."""
        if not s.want(name): return None
        bm = bmesh.new(); vs = [bm.verts.new((a[0], a[1], 0)) for a in verts2d]
        for f in faces:
            try: bm.faces.new([vs[i] for i in f])
            except ValueError: pass
        bmesh.ops.triangulate(bm, faces=bm.faces)
        for _ in range(6):
            E = [e for e in bm.edges if e.calc_length() > res]
            if not E: break
            bmesh.ops.subdivide_edges(bm, edges=E, cuts=1); bmesh.ops.triangulate(bm, faces=bm.faces)
        bm.verts.ensure_lookup_table(); P = np.array([a.co[:2] for a in bm.verts]); T = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free()
        o, a, b = map(_v, plane); a = _unit(a); b = _unit(b-a*(a@b)); n = np.cross(a, b); t = s.bvh(onto) if not isinstance(onto, BVHTree) else onto; Q = []; N = []; miss = 0
        for p in P:
            q = o+p[0]*a+p[1]*b; hit, nr, _, _ = t.ray_cast(Vector(to_bl(q+n*reach)), Vector(to_bl(-n)*1000))
            if hit is None: miss += 1; Q.append(q); N.append(n); continue
            nr = from_bl(np.array(nr))/1000; nr = nr if nr@n > 0 else -nr; Q.append(from_bl(np.array(hit))+nr*lift); N.append(nr)
        if miss: print(f'  {name}: {miss}/{len(P)} points missed the surface')
        Q, N = np.array(Q), np.array(N); i = np.array(T)
        if (np.cross(Q[i[:, 1]]-Q[i[:, 0]], Q[i[:, 2]]-Q[i[:, 0]])*N[i[:, 0]]).sum() < 0: T = [f[::-1] for f in T]          # mirrored graphics: turn the faces outward, the viewer shows one side only
        if not height: return s.add(name, Q, T, mat, group, angle=180, **kw)
        e = {}
        for f in T:
            for i in range(3): k = (f[i], f[(i+1) % 3]); e[k] = e.get(k, 0)+1
        rim = [k for k in e if (k[1], k[0]) not in e]; m = len(Q)
        low = sorted({i for k in rim for i in k}); at = {i: m+j for j, i in enumerate(low)}          # only the points of the rim are needed below
        return s.add(name, np.r_[Q+N*height, (Q-N*lift*2)[low]], T+[(b_, a_, at[a_], at[b_]) for a_, b_ in rim], mat, group, angle=40, **kw)
    def fill2d(s, polys): v, f = s.outline(polys, 0, 0); return v[:, :2], f
    def text(s, name, body, size, plane, onto, mat, group, font=None, spacing=1.0, shear=0, weight=0, **kw):
        if not s.want(name): return None
        v, f = s.glyphs(body, size, font, spacing, shear, weight); return s.project(name, v, f, plane, onto, mat, group, **kw)
    def boolean(s, name, cutter, op='DIFFERENCE', solver='EXACT'):
        """apply a boolean of object `cutter` (name or object, gets deleted) to object `name`"""
        ob = s.get(name); c = s.get(cutter) if isinstance(cutter, str) else cutter
        if ob is None or c is None: return ob
        m = ob.modifiers.new('cut', 'BOOLEAN'); m.object = c; m.operation = op; m.solver = solver; bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); ob.modifiers.clear(); ob.data = me; bpy.data.objects.remove(c, do_unlink=True); s._shade(me, 35); return ob

def material(name):
    m = bpy.data.materials.get(name)
    if m: return m
    import materials
    if name not in materials.SPEC: raise KeyError(f'material {name!r} is not in materials.SPEC: '+' '.join(sorted(materials.SPEC)))
    return materials.make(name)
