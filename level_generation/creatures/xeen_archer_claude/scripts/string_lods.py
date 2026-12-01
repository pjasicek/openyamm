#!/usr/bin/env python3
"""The bowstring in every colour LOD (X2 check 2026-12-01: no string seen in game). The string is a thin tube in the body
mesh on the bones Bow/StringNock (export_runtime.py; after split_attachment.py nothing else in the body uses them);
the LOD builders reduce it to nothing (LOD1-3 had 0 string vertices) and from a few metres the game draws LOD1.
This copies the LOD0 string triangles (all three vertices weighted > 0.99 to Bow + StringNock) out of the LOD0 colour
mesh into a new primitive of each colour LOD mesh <mesh>_LOD1..3 (not the shadows), with LOD0's material (the merged
body material: the string samples a pale fletching texel, outside every tier region, so it needs no variant mapping).
New accessors and buffer views are appended to the binary chunk; nothing else changes.
Usage: string_lods.py <in.glb> <out.glb> [--mesh Archer]"""
import json, struct, sys
import numpy as np

src, out = sys.argv[1], sys.argv[2]
base = sys.argv[sys.argv.index('--mesh') + 1] if '--mesh' in sys.argv else 'Archer'
raw = open(src, 'rb').read()
jl = struct.unpack('<I', raw[12:16])[0]
doc = json.loads(raw[20:20 + jl])
bl = struct.unpack('<I', raw[20 + jl:24 + jl])[0]
binary = bytearray(raw[28 + jl:28 + jl + bl])
CT = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}


def read(i):
    a = doc['accessors'][i]; v = doc['bufferViews'][a['bufferView']]
    dt = np.dtype(CT[a['componentType']]); n = NC[a['type']]
    stride = v.get('byteStride') or dt.itemsize * n
    start = v.get('byteOffset', 0) + a.get('byteOffset', 0)
    rows = np.frombuffer(bytes(binary[start:start + stride * (a['count'] - 1) + dt.itemsize * n]).ljust(stride * a['count'], b'\0'),
                         np.uint8).reshape(a['count'], stride)[:, :dt.itemsize * n]
    return np.ascontiguousarray(rows).view(dt).reshape(a['count'], n), a


def append(arr, like, target=None):
    while len(binary) % 4:
        binary.append(0)
    off = len(binary); data = np.ascontiguousarray(arr).tobytes(); binary.extend(data)
    view = {'buffer': 0, 'byteOffset': off, 'byteLength': len(data)}
    if target:
        view['target'] = target
    doc['bufferViews'].append(view)
    acc = {'bufferView': len(doc['bufferViews']) - 1, 'componentType': like['componentType'], 'count': int(arr.shape[0]),
           'type': like['type']}
    if like.get('normalized'):
        acc['normalized'] = True
    if like['type'] == 'VEC3' and like['componentType'] == 5126 and 'min' in like:
        acc['min'] = arr.min(0).tolist(); acc['max'] = arr.max(0).tolist()
    doc['accessors'].append(acc)
    return len(doc['accessors']) - 1


skin = doc['skins'][0]; names = [doc['nodes'][j]['name'] for j in skin['joints']]
sj = [names.index('Bow'), names.index('StringNock')]
lod0 = next(m for m in doc['meshes'] if m['name'] == base)
picked = None
for p in lod0['primitives']:
    J, _ = read(p['attributes']['JOINTS_0']); Wt, wa = read(p['attributes']['WEIGHTS_0'])
    W = Wt.astype(np.float64)
    if wa['componentType'] == 5121: W /= 255
    elif wa['componentType'] == 5123: W /= 65535
    sw = (W * np.isin(J, sj)).sum(1)
    idx, ia = read(p['indices']); tri = idx.reshape(-1, 3)
    keep = (sw[tri] > 0.99).all(1)
    if keep.any():
        picked = (p, tri[keep]); break
assert picked, 'no string triangles in LOD0'
p, tri = picked
verts = np.unique(tri); remap = {int(v): i for i, v in enumerate(verts)}
new_tri = np.vectorize(remap.get)(tri).astype(np.uint32)
attrs = {}
for name, ai in p['attributes'].items():
    arr, like = read(ai)
    attrs[name] = append(arr[verts], like, 34962)
ind = append(new_tri.reshape(-1, 1), {'componentType': 5125, 'type': 'SCALAR'}, 34963)
prim = {'attributes': attrs, 'indices': ind, 'material': p['material'], 'mode': 4}
done = []
for m in doc['meshes']:
    if m['name'].startswith(base + '_LOD') and 'Shadow' not in m['name']:
        m['primitives'].append(json.loads(json.dumps(prim))); done.append(m['name'])
while len(binary) % 4:
    binary.append(0)
doc['buffers'][0]['byteLength'] = len(binary)
js = json.dumps(doc, separators=(',', ':')).encode(); js += b' ' * ((4 - len(js) % 4) % 4)
chunks = struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(binary), 0x004E4942) + bytes(binary)
open(out, 'wb').write(struct.pack('<III', 0x46546C67, 2, 12 + len(chunks)) + chunks)
print('STRINGLODS', len(tri), 'string triangles,', len(verts), 'vertices copied into', done)
