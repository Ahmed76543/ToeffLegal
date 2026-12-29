"""Where do the findings of validate.py lie? Reads reports/validation.json and prints for every floating group the nearest other part with gap and points (mm),
for every interpenetration the deepest point and its depth direction. --edges name* : open edges, edges used twice, tiny triangles of these parts;
--ray x,y,z,dx,dy,dz : all parts along a line (mm from the start).
  blender -b --factory-startup -P src/where.py -- [--cache] [--only name*] [--edges name*] [--ray 186,371,-260,0,0,1]"""
import argparse, fnmatch, json, sys
from pathlib import Path
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT/'src'), str(ROOT)]
import dev, kit
class P:
    def __init__(s, o, dg):
        e = o.evaluated_get(dg); me = e.to_mesh(); v = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', v); M = np.array(o.matrix_world); s.name = o.name
        s.v = kit.from_bl(v.reshape(-1, 3)@M[:3, :3].T+M[:3, 3]); s.f = [tuple(p.vertices) for p in me.polygons]; e.to_mesh_clear(); s.lo, s.hi = s.v.min(0), s.v.max(0); s._t = None
    @property
    def tree(s):
        if s._t is None: s._t = BVHTree.FromPolygons([Vector(a) for a in s.v.tolist()], s.f)
        return s._t
def main():
    p = argparse.ArgumentParser(); p.add_argument('--master', default=str(ROOT/'models/MT09_2024_MASTER.blend')); p.add_argument('--cache', action='store_true'); p.add_argument('--only', default='*'); p.add_argument('--edges'); p.add_argument('--ray', action='append')
    a = p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []); lock = dev.slot()
    if a.cache:
        import look; bpy.ops.wm.read_factory_settings(use_empty=True); [dev.append(m) for m in look.MODULES]; dev.unify()
    else: bpy.ops.wm.open_mainfile(filepath=a.master)
    dg = bpy.context.evaluated_depsgraph_get(); Q = {o.name: P(o, dg) for o in bpy.data.objects if o.type == 'MESH' and 'group' in o and not o.get('studio')}; r = lambda x: [round(float(q), 1) for q in x]
    if a.edges:                               # where are open edges, edges used twice in the same direction and tiny triangles?
        from collections import defaultdict
        for n, q in Q.items():
            if not fnmatch.fnmatch(n, a.edges): continue
            E = defaultdict(int); deg = []
            for f in q.f:
                for i in range(len(f)): E[(f[i], f[(i+1) % len(f)])] += 1
                for i in range(1, len(f)-1):
                    ar = np.linalg.norm(np.cross(q.v[f[i]]-q.v[f[0]], q.v[f[i+1]]-q.v[f[0]]))/2
                    if ar < 1e-3: deg.append(f[0])
            for what, I_ in (('open', [k[0] for k in E if (k[1], k[0]) not in E]), ('winding', [k[0] for k, c in E.items() if c > 1]), ('tiny', deg)):
                if not I_: continue
                X = q.v[I_]; left = list(range(len(X))); out = []
                while left and len(out) < 8:          # clusters of 12 mm
                    d = np.linalg.norm(X[left]-X[left[0]], axis=1) < 12; g = [left[i] for i in np.flatnonzero(d)]; left = [left[i] for i in np.flatnonzero(~d)]; out.append((len(g), r(X[g].mean(0))))
                print('EDGE', n, what, len(I_), 'box', r(X.min(0)), r(X.max(0)), 'e.g.', out[:6])
        return
    if a.ray:                                 # x,y,z,dx,dy,dz: all parts along a line
        for ray in a.ray:
            v = [float(x) for x in ray.split(',')]; org0 = Vector(v[:3]); d = Vector(v[3:]).normalized(); H = []
            for n, q in Q.items():
                if not fnmatch.fnmatch(n, a.only): continue
                org = org0.copy(); t = 0
                for _ in range(40):
                    h = q.tree.ray_cast(org, d)
                    if h[0] is None: break
                    t += h[3]; H.append((round(t, 1), n)); org = h[0]+d*1e-2; t += 1e-2
            print('RAY', sorted(H)[:60])
        return
    V = json.loads((ROOT/'reports/validation.json').read_text(encoding='utf8')); C = {c['check']: c['value'] for c in V['checks']}
    F = next((v for k, v in C.items() if k.startswith('floating')), {}); I = next((v for k, v in C.items() if k.startswith('unintended interpenetrations')), {})
    for g in (F.get('groups', []) if isinstance(F, dict) else []):
        if not any(fnmatch.fnmatch(n, a.only) for n in g): continue
        best = []
        for n in g:
            if n not in Q: continue
            q = Q[n]; X = q.v[::max(1, len(q.v)//400)]
            for m, o in Q.items():
                if m in g or (o.lo > q.hi+40).any() or (o.hi < q.lo-40).any(): continue
                for x in X:
                    c, _, _, d = o.tree.find_nearest(Vector(x), 40)
                    if d is not None: best.append((d, n, m, r(x), r(c)))
        best.sort(key=lambda t: t[0]); seen = set(); out = []
        for b in best:
            if b[2] in seen: continue
            seen.add(b[2]); out.append(b)
            if len(out) == 3: break
        print('FLOAT', g[0], f'(+{len(g)-1})' if len(g) > 1 else '', 'box', r(np.min([Q[n].lo for n in g if n in Q], 0)), r(np.max([Q[n].hi for n in g if n in Q], 0))); [print(f'    gap {d:5.1f}  {n} {x} -> {m} {c}') for d, n, m, x, c in out]
    for d, A, B_, vis in (I.get('list', []) if isinstance(I, dict) else []):
        if A not in Q or B_ not in Q or not (fnmatch.fnmatch(A, a.only) or fnmatch.fnmatch(B_, a.only)): continue
        for x, y in ((A, B_), (B_, A)):
            X = Q[x].v; o = Q[y]; X = X[((X > o.lo) & (X < o.hi)).all(1)]; H = []
            for q in X:
                c, n, _, dd = o.tree.find_nearest(Vector(q))
                if n is None or (Vector(q)-c).dot(n) >= 0: continue
                hits, org = 0, Vector(q)
                for _ in range(24):          # parity along +x decides inside / outside
                    h = o.tree.ray_cast(org, Vector((1, .0137, .0071)))
                    if h[0] is None: break
                    hits += 1; org = h[0]+Vector((1, .0137, .0071))*1e-3
                if hits % 2: H.append((dd, r(q), r(c)))
            H.sort(key=lambda t: -t[0]); print('PEN', d, x, 'in', y, vis, f'{len(H)} points', H[:2], 'box', (r(np.min([h[1] for h in H], 0)), r(np.max([h[1] for h in H], 0))) if H else '')
main()
