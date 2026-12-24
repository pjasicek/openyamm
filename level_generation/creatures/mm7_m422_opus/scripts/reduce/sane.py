"""sane.py <glb>: every mesh: finite values, weights sum to one, unit normals, joints in range, zero-area triangles, winding against the vertex normals."""
import json, struct, sys
import numpy as np
b = open(sys.argv[1], 'rb').read(); n = struct.unpack_from('<I', b, 12)[0]; d = json.loads(b[20:20 + n]); B = b[28 + n:]
K = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}; T = {5126: 'f4', 5123: 'u2', 5121: 'u1', 5125: 'u4'}
def acc(i):
    a = d['accessors'][i]; v = d['bufferViews'][a['bufferView']]; k = K[a['type']]; t = np.dtype(T[a['componentType']]); o = v.get('byteOffset', 0) + a.get('byteOffset', 0); s = v.get('byteStride', k * t.itemsize)
    r = np.ndarray((a['count'], k), t, B, o, (s, t.itemsize)).copy()
    return r / np.iinfo(t).max if a.get('normalized') else r
J = len(d['skins'][0]['joints'])
for m in d['meshes']:
    for q in m['primitives']:
        a = q['attributes']; p = acc(a['POSITION']).astype(float); w = acc(a['WEIGHTS_0']).astype(float); j = acc(a['JOINTS_0']); f = acc(q['indices']).reshape(-1, 3); c = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]); ar = np.linalg.norm(c, axis=1) / 2
        s = '%-20s tris %5d finite %s weight sum err %.4f joints ok %s zero area %d' % (m['name'], len(f), bool(np.isfinite(p).all() and np.isfinite(w).all()), abs(w.sum(1) - 1).max(), bool(j.max() < J), (ar < 1e-10).sum())
        if 'NORMAL' in a:
            N = acc(a['NORMAL']).astype(float); s += ' normal len err %.4f against winding %d' % (abs(np.linalg.norm(N, axis=1) - 1).max(), ((c * N[f].sum(1)).sum(1) < 0).sum())
        print(s)
