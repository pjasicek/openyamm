"""belly_same.py <old glb> <new glb>: what stayed the same in the file: per mesh the triangles, UVs, joints, weights, and per clip every key; positions and normals only where the belly moved; textures by name."""
import json, struct, sys, hashlib
import numpy as np
def load(f):
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + n]), b[20 + n + 8:]
T = {5120: 'i1', 5121: 'u1', 5122: 'i2', 5123: 'u2', 5125: 'u4', 5126: 'f4'}; K = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
def acc(g, i):
    j, b = g; a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); t = np.dtype(T[a['componentType']]); k = K[a['type']]; s = v.get('byteStride') or t.itemsize * k
    return np.ndarray((a['count'], k), t, b, o, (s, t.itemsize)).copy()
if __name__ == '__main__':
    A, B = load(sys.argv[1]), load(sys.argv[2]); ok = True
    print('meshes', len(A[0]['meshes']), len(B[0]['meshes']), 'joints', [len(s['joints']) for s in A[0]['skins']], [len(s['joints']) for s in B[0]['skins']], 'nodes the same', A[0]['nodes'] == B[0]['nodes'])
    for m, n in zip(A[0]['meshes'], B[0]['meshes']):
        for i, (p, q) in enumerate(zip(m['primitives'], n['primitives'])):
            r = [f"{m['name']}[{i}]", f"{A[0]['accessors'][p['indices']]['count'] // 3} tris", 'indices ' + ('same' if np.array_equal(acc(A, p['indices']), acc(B, q['indices'])) else 'DIFFER')]
            for k in p['attributes']:
                x, y = acc(A, p['attributes'][k]), acc(B, q['attributes'][k]); r.append(k + ' ' + ('same' if np.array_equal(x, y) else 'DIFFER in shape' if x.shape != y.shape else f'{int((x != y).any(1).sum())} differ, max {np.abs(x.astype(float) - y).max():.4g}'))
            print('  '.join(r))
    for a, b in zip(A[0]['animations'], B[0]['animations']):
        s = a['name'] == b['name'] and a['channels'] == b['channels'] and all(np.array_equal(acc(A, x[k]), acc(B, y[k])) for x, y in zip(a['samplers'], b['samplers']) for k in ('input', 'output')); ok &= s; print('clip', a['name'], 'same' if s else 'DIFFERS')
    def img(g): return {i.get('name', str(k)) + f'#{k}': hashlib.sha256(g[1][g[0]['bufferViews'][i['bufferView']].get('byteOffset', 0):][:g[0]['bufferViews'][i['bufferView']]['byteLength']]).hexdigest() for k, i in enumerate(g[0].get('images', [])) if 'bufferView' in i}
    x, y = img(A), img(B); print('images', {k: 'same' if y.get(k) == v else 'new' for k, v in x.items()}); print('images only in one file', set(x) ^ set(y))
