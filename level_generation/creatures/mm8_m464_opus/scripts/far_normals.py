"""far_normals.py <lods.glb>: smooth shading normals for head and hair of LOD2 and LOD3 (in place). The collapse keeps LOD0's split normals; on so few triangles they draw hard edges across the face.
Each vertex gets the area-weighted mean of the triangles at its place, head and hair apart (code in the UVs, lods.py)."""
import json, struct, sys, numpy as np
f = sys.argv[1]; b = bytearray(open(f, 'rb').read()); n = struct.unpack_from('<I', b, 12)[0]; d = json.loads(b[20:20 + n]); o = 28 + n; T = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; K = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)
def arr(i): q = d['accessors'][i]; v = d['bufferViews'][q['bufferView']]; t = np.dtype(T[q['componentType']]); k = K[q['type']]; return np.ndarray((q['count'], k), t, b, o + v.get('byteOffset', 0) + q.get('byteOffset', 0), (v.get('byteStride', t.itemsize * k), t.itemsize))
for m in d['meshes']:
    if m['name'].split('_')[-1] not in ('LOD2', 'LOD3') or 'hadow' in m['name']: continue
    for p in m['primitives']:
        if 'Head' not in d['materials'][p['material']]['name']: continue
        a = p['attributes']; X, N, U = (arr(a[k]) for k in ('POSITION', 'NORMAL', 'TEXCOORD_0')); assert N.dtype == '<f4'; F = arr(p['indices']).reshape(-1, 3).astype(int); key = np.c_[np.round(np.array(X), 5), np.floor(np.array(U)[:, :1] * 32)]; _, g = np.unique(key, axis=0, return_inverse=True); g = g.ravel(); fn = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]).astype(float); s = np.zeros((g.max() + 1, 3))
        for c in range(3): np.add.at(s, g[F[:, c]], fn)
        s /= np.maximum(np.linalg.norm(s, axis=1), 1e-12)[:, None]; bad = np.linalg.norm(s, axis=1) < .5; new = s[g]; new[bad[g]] = np.array(N)[bad[g]]; N[:] = new.astype('f4'); print('FAR NORMALS', m['name'], len(X), 'vertices', int(bad.sum()), 'kept')
open(f, 'wb').write(b)
