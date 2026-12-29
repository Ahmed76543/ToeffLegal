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
    tri = 0
    for me in j['meshes']:
        for p in me['primitives']:
            A = p['attributes']; P = acc(j, raw, A['POSITION']); q = np.rint(P/scale*32767); assert np.abs(q).max() <= 32767, 'geometry larger than the quantisation range'; q = q.astype(np.int16); N = {}
            N['POSITION'] = put(q, 1, 'VEC3', 5122, True, 'position', min=[int(v) for v in q.min(0)], max=[int(v) for v in q.max(0)]); n = acc(j, raw, A['NORMAL']); N['NORMAL'] = put(np.rint(n*127).astype(np.int8), 1, 'VEC3', 5120, True, 'normal')
            if p.get('material') in uvr: N['TEXCOORD_0'] = put(np.rint(acc(j, raw, A['TEXCOORD_0'])/uvr[p['material']]*32767).astype(np.int16), 0, 'VEC2', 5122, True, 'uv')
            c = next((A[k] for k in A if k.startswith('COLOR_')), None)
            if c is not None:
                v = acc(j, raw, c); m = {np.dtype(np.uint16): 65535, np.dtype(np.uint8): 255}.get(v.dtype, 1); v = np.rint(v.astype(float)/m*255).astype(np.uint8); v = np.c_[v[:, :3], np.full(len(v), 255, np.uint8)]; N['COLOR_0'] = put(v, 0, 'VEC4', 5121, True, 'color')
            x = acc(j, raw, p['indices']).ravel(); x = x.astype(np.uint16 if len(P) < 65535 else np.uint32); parts['index'] += x.nbytes; tri += len(x)//3; accs.append(dict(bufferView=view(x.tobytes(), None, 34963), componentType=5123 if x.dtype == np.uint16 else 5125, count=len(x), type='SCALAR')); p['attributes'] = N; p['indices'] = len(accs)-1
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
    return dict(file=Path(dst).name, bytes=Path(dst).stat().st_size, raw_bytes=Path(src).stat().st_size, draw_calls=sum(len(m['primitives']) for m in j['meshes']), glb_triangles=tri, materials=len(mats), textures=len(j.get('textures', [])), byte_parts=parts, extensions=j['extensionsUsed'])
