"""Quantize the static, untextured meshes exported by mt09.py. No runtime decoder."""
import json
import struct
from pathlib import Path

def chunk(kind, payload, fill):
    payload += fill * (-len(payload) % 4)
    return struct.pack('<I4s', len(payload), kind) + payload

def pack(source):
    if source[:4] != b'glTF' or source[16:20] != b'JSON':
        raise ValueError('Kein GLB-Modell')
    size = struct.unpack_from('<I', source, 12)[0]
    model = json.loads(source[20:20+size])
    raw = memoryview(source)[28+size:]
    if model.get('extensionsRequired') or len(model['buffers']) != 1:
        raise ValueError('Geändertes Exportformat oder bereits komprimiert')
    if any('matrix' in n or 'scale' in n or 'children' in n for n in model['nodes']):
        raise ValueError('Erwartet werden unabhängige Mesh-Objekte ohne Skalierung')
    views = model['bufferViews']
    accessors = model['accessors']
    if len(views) != len(accessors):
        raise ValueError('Geteilte BufferViews werden nicht unterstützt')
    out = bytearray()
    mapping = {}
    for mesh in model['meshes']:
        for primitive in mesh['primitives']:
            for key, i in primitive['attributes'].items():
                mapping[i] = key
    scale = 1.4
    for n in model['nodes']:
        n['scale'] = [scale] * 3
    for idx, a in enumerate(accessors):
        v = views[a['bufferView']]
        start = v.get('byteOffset',0)
        values = raw[start:start+v['byteLength']]
        if a.get('byteOffset',0) or 'byteStride' in v:
            raise ValueError('Unerwartete Anordnung der Attribute')
        pos = len(out)
        if mapping.get(idx) == 'POSITION':
            # Normalized shorts with four-byte alignment. Error at most 0.022 mm per axis.
            def quantize(x):
                v = round(x * 32767 / scale)
                if abs(v)>32767:
                    raise ValueError('Geometrie ausserhalb des Arbeitsbereichs')
                return v
            for point in struct.iter_unpack('<3f',values):
                out.extend(struct.pack('<3h2x',*map(quantize,point)))
            for k in ('min','max'):
                a[k]=list(map(quantize,a[k]))
            a.update(componentType=5122,normalized=True)
            v['byteStride']=8
        elif mapping.get(idx) == 'NORMAL':
            for xyz in struct.iter_unpack('<3f',values):
                out.extend(struct.pack('<3bx',*(round(127*x) for x in xyz)))
            a.update(componentType=5120,normalized=True)
            v['byteStride']=4
        elif mapping.get(idx) == 'COLOR_0' and a['componentType']==5123:
            out.extend(round(c/257) for (c,) in struct.iter_unpack('<H',values))
            a['componentType']=5121
        else:
            out.extend(values)
        v.update(byteOffset=pos,byteLength=len(out)-pos)
        out.extend(bytes(-len(out)%4))
    model['buffers'][0]['byteLength']=len(out)
    model['extensionsRequired']=['KHR_mesh_quantization']
    model['extensionsUsed'].append('KHR_mesh_quantization')
    meta=json.dumps(model,separators=(',',':')).encode()
    payload=chunk(b'JSON',meta,b' ')+chunk(b'BIN\0',out,b'\0')
    return struct.pack('<4sII',b'glTF',2,len(payload)+12)+payload

if __name__=='__main__':
    site=Path(__file__).resolve().parents[1]/'toeffcheck/img/studio'
    raw=(Path(__file__).parent/'mt09-source.glb').read_bytes()
    glb=pack(raw)
    (site/'mt09.glb').write_bytes(glb)
    print(f'{len(raw)} → {len(glb)} Byte')
