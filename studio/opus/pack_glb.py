"""Quantise a GLB from Blender's exporter with KHR_mesh_quantization (no decoder needed, supported by three.js
GLTFLoader). Positions int16 (about 0.04 mm steps), normals int8, UV int16 with KHR_texture_transform, colours uint8."""
import json, struct
from pathlib import Path
import numpy as np
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)
def read(p):
    b = Path(p).read_bytes()
    if b[:4] != b'glTF': raise ValueError('no GLB')
    n = struct.unpack_from('<I', b, 12)[0]; return json.loads(b[20:20+n]), memoryview(b)[28+n:]
def acc(j, raw, i):
    a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = np.dtype(CT[a['componentType']]); k = NC[a['type']]; o = v.get('byteOffset', 0)+a.get('byteOffset', 0); st = v.get('byteStride', 0)
    if st and st != t.itemsize*k: return np.stack([np.frombuffer(raw, t, k, o+q*st) for q in range(a['count'])])
    return np.frombuffer(raw, t, a['count']*k, o).reshape(a['count'], k)
def write(path, j, blob):
    blob = bytes(blob)+bytes(-len(blob) % 4); j['buffers'] = [dict(byteLength=len(blob))]; m = json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode(); m += b' '*(-len(m) % 4)
    Path(path).write_bytes(struct.pack('<4sII', b'glTF', 2, 28+len(m)+len(blob))+struct.pack('<I4s', len(m), b'JSON')+m+struct.pack('<I4s', len(blob), b'BIN\0')+blob)
def tipsify(f, nv, k=20):
    """triangle order for the vertex cache of the graphics chip (Sander, Nehab, Barczak 2007): neighbours follow each other, about half the points to compute"""
    F = f.tolist(); cnt = np.bincount(f.ravel(), minlength=nv); off = np.r_[0, np.cumsum(cnt)].tolist(); adj = (np.argsort(f.ravel(), kind='stable')//3).tolist(); live = cnt.tolist(); C = [0]*nv; dead = []; done = bytearray(len(F)); out = []; s = k+1; cur = fan = 0
    while fan >= 0:
        cand = []
        for t in adj[off[fan]:off[fan+1]]:
            if done[t]: continue
            done[t] = 1; out.append(t)
            for v in F[t]:
                dead.append(v); cand.append(v); live[v] -= 1
                if s-C[v] > k: C[v] = s; s += 1
        best = m = -1
        for v in cand:
            if live[v] > 0:
                p = s-C[v] if s-C[v]+2*live[v] <= k else 0
                if p > m: m = p; best = v
        while best < 0 and dead:
            v = dead.pop(); best = v if live[v] > 0 else -1
        while best < 0 and cur < nv:
            if live[cur] > 0: best = cur
            else: cur += 1
        fan = best
    return np.array(out, np.int64)
SMOOTH = {'graphite': 14, 'cowl': 14, 'fairing': 14}          # degrees; other materials 8
def tidy(P, N, U, C, x, limit=8.):
    """P positions, U uv, C colour (stored integers), N normals, x corners. Corners of one point whose normals differ by less than limit degrees get their common
    mean, weighted by area: the small step between them costs a point and is seen as a facet in gloss. Then equal points are stored once, in the order of their first use."""
    _, g = np.unique(P, axis=0, return_inverse=True); g = g.ravel(); t = x.reshape(-1, 3); Q = P.astype(float); w = np.bincount(t.ravel(), np.repeat(np.linalg.norm(np.cross(Q[t[:, 1]]-Q[t[:, 0]], Q[t[:, 2]]-Q[t[:, 0]]), axis=1), 3), len(P))+1e-9
    N = N.astype(float); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); free = np.lexsort((-w, g)); M = np.zeros_like(N); c = np.cos(np.radians(limit))
    while len(free):          # largest corner of every point first, everything that points nearly the same way joins it
        u, first = np.unique(g[free], return_index=True); s = N[free[first]]; k = np.searchsorted(u, g[free]); near = (N[free]*s[k]).sum(1) >= c; near[first] = True; i = free[near]; m = np.zeros((len(u), 3)); np.add.at(m, k[near], N[i]*w[i, None]); M[i] = (m/np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-12))[k[near]]; free = free[~near]
    n = np.rint(M*127).astype(np.int8); rec = np.concatenate([a.reshape(len(P), -1).astype(np.int64) for a in (P, n, U, C) if a is not None], 1); _, first, inv = np.unique(rec, axis=0, return_index=True, return_inverse=True); f = first[inv.ravel()][x].reshape(-1, 3); f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])]; f = f[tipsify(f, len(P))].ravel()          # corner -> representative point
    o, pos = np.unique(f, return_index=True); o = o[np.argsort(pos)]; new = np.zeros(len(P), np.int64); new[o] = np.arange(len(o)); return o, n[o], new[f]
def pack(src, dst):
    j, raw = read(src); blob = bytearray(); views = []; accs = []; scale = 1.4; parts = dict(position=0, normal=0, uv=0, color=0, index=0, images=0); used = {'KHR_mesh_quantization'}; cache = {}
    def view(data, stride=None, target=None):
        blob.extend(bytes(-len(blob) % 4)); v = dict(buffer=0, byteOffset=len(blob), byteLength=len(data))
        if stride: v['byteStride'] = stride
        if target: v['target'] = target
        blob.extend(data); views.append(v); return len(views)-1
    def put(a, pad, typ, ct, norm, kind, **kw):
        k = a.shape[1]; w = np.zeros((len(a), k+pad), a.dtype); w[:, :k] = a; d = w.tobytes(); parts[kind] += len(d); x = dict(bufferView=view(d, w.shape[1]*a.itemsize, 34962), componentType=ct, count=len(a), type=typ, **kw)
        if norm: x['normalized'] = True
        accs.append(x); return len(accs)-1
    mats = j.get('materials', []); textured = {i for i, m in enumerate(mats) if 'Texture"' in json.dumps(m)}; uvr = {}
    for me in j['meshes']:      # one UV range per material, because the transform sits on the material
        for p in me['primitives']:
            if p.get('material') in textured and 'TEXCOORD_0' in p['attributes']: uvr[p['material']] = max(uvr.get(p['material'], 0), float(np.abs(acc(j, raw, p['attributes']['TEXCOORD_0'])).max()))
    tri = before = after = 0
    for me in j['meshes']:
        for p in me['primitives']:
            A = p['attributes']; P = acc(j, raw, A['POSITION']); q = np.rint(P/scale*32767); assert np.abs(q).max() <= 32767, 'geometry larger than the quantisation range'; q = q.astype(np.int16); N = {}; n = acc(j, raw, A['NORMAL']); u = np.rint(acc(j, raw, A['TEXCOORD_0'])/uvr[p['material']]*32767).astype(np.int16) if p.get('material') in uvr else None; c = next((A[k] for k in A if k.startswith('COLOR_')), None)
            if c is not None: v = acc(j, raw, c); m = {np.dtype(np.uint16): 65535, np.dtype(np.uint8): 255}.get(v.dtype, 1); c = np.rint(v.astype(float)/m*255).astype(np.uint8); c = np.c_[c[:, :3], np.full(len(c), 255, np.uint8)]
            x = acc(j, raw, p['indices']).ravel().astype(np.int64); before += len(q); o, n, x = tidy(q, n, u, c, x, SMOOTH.get(mats[p['material']]['name'] if 'material' in p else '', 8)); q = q[o]; after += len(q)
            N['POSITION'] = put(q, 1, 'VEC3', 5122, True, 'position', min=[int(v) for v in q.min(0)], max=[int(v) for v in q.max(0)]); N['NORMAL'] = put(n, 1, 'VEC3', 5120, True, 'normal')
            if u is not None: N['TEXCOORD_0'] = put(u[o], 0, 'VEC2', 5122, True, 'uv')
            if c is not None: N['COLOR_0'] = put(c[o], 0, 'VEC4', 5121, True, 'color')
            x = x.astype(np.uint16 if len(q) < 65535 else np.uint32); parts['index'] += x.nbytes; tri += len(x)//3; accs.append(dict(bufferView=view(x.tobytes(), None, 34963), componentType=5123 if x.dtype == np.uint16 else 5125, count=len(x), type='SCALAR')); p['attributes'] = N; p['indices'] = len(accs)-1
    for im in j.get('images', []):
        v = j['bufferViews'][im['bufferView']]; d = bytes(raw[v.get('byteOffset', 0):v.get('byteOffset', 0)+v['byteLength']]); parts['images'] += len(d); im['bufferView'] = view(d)
    def walk(o, s):
        if isinstance(o, dict):
            for k, v in o.items():
                if k.endswith('Texture') and isinstance(v, dict) and 'index' in v: v.setdefault('extensions', {})['KHR_texture_transform'] = dict(scale=[s, s], offset=[0, 0]); used.add('KHR_texture_transform')
                else: walk(v, s)
    for i, s in uvr.items(): walk(mats[i], s)
    for n in j['nodes']:
        if 'mesh' in n:
            if any(k in n for k in ('matrix', 'rotation', 'translation', 'scale', 'children')): raise ValueError('expected flat nodes without transform: '+n['name'])
            n['scale'] = [scale]*3
    j['accessors'] = accs; j['bufferViews'] = views; j['extensionsUsed'] = sorted(set(j.get('extensionsUsed', []))|used); j['extensionsRequired'] = sorted(set(j.get('extensionsRequired', []))|{'KHR_mesh_quantization'}); write(dst, j, blob)
    return dict(file=Path(dst).name, bytes=Path(dst).stat().st_size, raw_bytes=Path(src).stat().st_size, draw_calls=sum(len(m['primitives']) for m in j['meshes']), glb_triangles=tri, points=after, points_before=before, materials=len(mats), textures=len(j.get('textures', [])), byte_parts=parts, extensions=j['extensionsUsed'])
def factors(m):
    """the five factors of a glTF material that the look may change"""
    p = m.get('pbrMetallicRoughness', {}); c = m.get('extensions', {}).get('KHR_materials_clearcoat', {}); return dict(baseColorFactor=list(p.get('baseColorFactor', [1, 1, 1, 1])), metallicFactor=min(p.get('metallicFactor', 1), 1), roughnessFactor=min(p.get('roughnessFactor', 1), 1), clearcoatFactor=c.get('clearcoatFactor', 0), clearcoatRoughnessFactor=c.get('clearcoatRoughnessFactor', 0))
def set_look(j, look):
    """glTF factors per material name (data/web_look.json); all factors are kept in the range 0 to 1 that glTF allows"""
    for m in j['materials']:
        p = m.setdefault('pbrMetallicRoughness', {}); s = look.get(m['name'], {}); c = m.get('extensions', {}).get('KHR_materials_clearcoat')
        for k in ('baseColorFactor', 'metallicFactor', 'roughnessFactor'):
            if k in s: p[k] = s[k]
        if c is not None: c.update({k: s[k] for k in ('clearcoatFactor', 'clearcoatRoughnessFactor') if k in s}); c.update({k: min(max(c[k], 0), 1) for k in ('clearcoatFactor', 'clearcoatRoughnessFactor') if k in c})
        for k in ('metallicFactor', 'roughnessFactor'):
            if k in p: p[k] = min(max(p[k], 0), 1)
        if 'specularFactor' in s: m.setdefault('extensions', {})['KHR_materials_specular'] = dict(specularFactor=s['specularFactor']); j['extensionsUsed'] = sorted(set(j.get('extensionsUsed', []))|{'KHR_materials_specular'})      # display glass with anti-glare layer
LOOK = Path(__file__).resolve().parent/'data/web_look.json'
def look(colour='midnight_cyan'): return json.loads(LOOK.read_text('utf8'))['colours'].get(colour, {}) if LOOK.exists() else {}
def retune(path, dst=None, colour='midnight_cyan', table=None):
    """writes the calibrated factors into a finished GLB; geometry, nodes, names and textures stay byte for byte"""
    j, blob = read(path); set_look(j, look(colour) if table is None else table); write(dst or path, j, blob); return Path(dst or path).stat().st_size
if __name__ == '__main__':
    import sys                       # python -I pack_glb.py --retune models/A.glb models/B.glb
    for p in sys.argv[2:]: print(Path(p).name, retune(p))
