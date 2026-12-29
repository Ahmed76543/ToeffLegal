"""Additional geometry checks used by validate.py (Blender side, bike mm).

degenerate()      zero-area or zero-length triangles per part
scales()          objects with non-unit or non-uniform scale (mirroring with |det| = 1 is reported separately)
textures()        images that are neither packed nor on disk, image nodes without an image
zfight()          coincident, parallel faces of different parts (z-fighting in the viewer)
SceneTree         one BVH over all parts: nearest part, ray casts
cameras()         the 36 calibrated cameras of the Yamaha turntable plus a high ring of 12 configurator views
visible()         is a surface point seen from at least one camera
overlaps()        intended mechanical overlaps from data/intended_overlaps.json
model_points()    surface points per module for the silhouette attribution in compare.py
"""
import json, fnmatch
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]


def tris(q):
    return np.array([(p[0], p[i], p[i+1]) for p in q.f for i in range(1, len(p)-1)], dtype=np.int64).reshape(-1, 3)


def degenerate(P, min_area=1e-3, min_edge=1e-4):
    res = {}
    for q in P:
        t = tris(q)
        if not len(t): continue
        a, b, c = (q.v[t[:, i]].astype(float) for i in range(3))
        area = .5*np.linalg.norm(np.cross(b-a, c-a), axis=1)
        e = np.minimum(np.minimum(np.linalg.norm(b-a, axis=1), np.linalg.norm(c-b, axis=1)), np.linalg.norm(a-c, axis=1))
        n = int(((area < min_area) | (e < min_edge)).sum())
        if n: res[q.name] = n
    return res


def scales(P):
    bad, mirrored = [], []
    for q in P:
        M = np.array(q.o.matrix_world)[:3, :3]; s = np.linalg.norm(M, axis=0); d = np.linalg.det(M)
        if np.abs(s-1).max() > 1e-3: bad.append([q.name, [round(float(x), 4) for x in s]])
        elif d < 0: mirrored.append(q.name)
    return bad, mirrored


def textures():
    import bpy
    miss = []
    for img in bpy.data.images:
        if img.source in ('VIEWER', 'GENERATED') or img.type != 'IMAGE': continue
        if img.packed_file is None and not (img.filepath and Path(bpy.path.abspath(img.filepath)).exists()): miss.append(img.name)
    for m in bpy.data.materials:
        if m.node_tree:
            for n in m.node_tree.nodes:
                if n.type in ('TEX_IMAGE', 'TEX_ENVIRONMENT') and n.image is None and n.outputs[0].is_linked: miss.append(f'{m.name}:{n.name}')
    return miss


def faces(q):
    if getattr(q, '_fc', None) is None:
        f = np.array([p[:3] for p in q.f], dtype=np.int64).reshape(-1, 3)
        a, b, c = (q.v[f[:, i]].astype(float) for i in range(3)); n = np.cross(b-a, c-a); L = np.linalg.norm(n, axis=1); ok = L > 1e-9
        q._fc = ((a+b+c)/3)[ok], (n[ok]/L[ok, None])
    return q._fc


def zfight(P, pairs, tol=.04, n0=48, n1=200):
    """pairs of parts with coincident parallel faces closer than tol (mm): the depth buffer cannot separate them"""
    out = []
    for i, k in pairs:
        a, b = (P[i], P[k]) if len(P[i].f) <= len(P[k].f) else (P[k], P[i])
        c, nr = faces(a); m = np.nonzero(((c > b.lo-tol) & (c < b.hi+tol)).all(1))[0]
        if len(m) < 4: continue
        for n in (n0, n1):
            sel = m[np.linspace(0, len(m)-1, min(n, len(m))).astype(int)]; hit = 0
            for j in sel:
                h = b.tree.find_nearest(Vector(c[j].tolist()), tol)
                if h[0] is None: continue
                d = h[1].dot(Vector(nr[j].tolist()))
                if d > .995 or (d < -.995 and (a.open or b.open)): hit += 1
            if hit < 2: break
        if hit >= 4 and hit/len(sel) > .03: out.append([round(hit/len(sel), 3), a.name, b.name])
    return sorted(out, reverse=True)


class SceneTree:
    def __init__(s, P):
        V, F, own, b = [], [], [], 0
        for i, q in enumerate(P): V.append(q.v); F += [tuple(int(k)+b for k in f) for f in q.f]; own += [i]*len(q.f); b += len(q.v)
        s.tree = BVHTree.FromPolygons([Vector(v) for v in np.concatenate(V).tolist()], F); s.own = np.array(own)

    def first_hit(s, origin, target):
        o = Vector(origin.tolist()); d = Vector((target-origin).tolist()); L = d.length; d.normalize(); h = s.tree.ray_cast(o, d, L+5)
        return (None, None) if h[0] is None else (np.array(h[0]), int(s.own[h[2]]))


def cameras():
    import views, cam
    C = [cam.centre(views.P, k) for k in range(1, 37)]
    C += [np.array([3000*np.cos(a), 2200., 3000*np.sin(a)]) for a in np.linspace(0, 2*np.pi, 12, endpoint=False)]
    return np.array(C)


def visible(S, p, C, tol=1.5):
    p = np.asarray(p, float)
    for c in C:
        h, _ = S.first_hit(c, p)
        if h is not None and np.linalg.norm(h-p) < tol: return True
    return False


def overlaps():
    f = ROOT/'data/intended_overlaps.json'
    return json.loads(f.read_text(encoding='utf-8'))['overlaps'] if f.exists() else []


def intended(rules, a, b, depth):
    for r in rules:
        for x, y in ((a, b), (b, a)):
            if fnmatch.fnmatch(x, r['a']) and fnmatch.fnmatch(y, r['b']) and depth <= r['max_mm']: return r['reason']
    return None


def model_points(P, per_part=600, cap=400000):
    """vertex samples of every part with its module, for compare.py (silhouette error per module)"""
    pts, mod, part = [], [], []
    for q in P:
        k = np.linspace(0, len(q.v)-1, min(per_part, len(q.v))).astype(int); pts.append(q.v[k]); mod += [q.name.split('.')[0]]*len(k); part += [q.name]*len(k)
    p = np.concatenate(pts); m = np.array(mod); part = np.array(part)
    if len(p) > cap: s = np.random.default_rng(3).choice(len(p), cap, replace=False); p, m, part = p[s], m[s], part[s]
    return p.astype(np.float32), m, part
