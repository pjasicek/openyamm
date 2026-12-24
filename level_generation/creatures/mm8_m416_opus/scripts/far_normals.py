"""far_normals.py <lods.glb>: smooth shading normals for head and hair of LOD2 and LOD3, and own normals for everything else (in place). The collapse keeps LOD0's split normals; on so few triangles they draw hard edges across the face.
Each vertex gets the area-weighted mean of the triangles at its place, head and hair apart (code in the UVs, lods.py).
Clothes and limbs: a vertex gets the mean of the triangles at its place that look the same way as its own (within 72 degrees, so rims stay sharp). LOD2-3: all of them; LOD1, which keeps LOD0's normal map: only where a normal
points away from its triangle, which draws black wedges (inner leg, sash end)."""
import json, struct, sys, numpy as np
f = sys.argv[1]; b = bytearray(open(f, 'rb').read()); n = struct.unpack_from('<I', b, 12)[0]; d = json.loads(b[20:20 + n]); o = 28 + n; T = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; K = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)
def arr(i): q = d['accessors'][i]; v = d['bufferViews'][q['bufferView']]; t = np.dtype(T[q['componentType']]); k = K[q['type']]; return np.ndarray((q['count'], k), t, b, o + v.get('byteOffset', 0) + q.get('byteOffset', 0), (v.get('byteStride', t.itemsize * k), t.itemsize))
def put(i, x):                                             # a new accessor like number i, with the data x
    global b
    q = {k: v for k, v in d['accessors'][i].items() if k not in ('byteOffset', 'min', 'max', 'sparse')}; x = x.astype(T[q['componentType']]); b.extend(b'\0' * (-len(b) % 4)); w = K[q['type']] * x.dtype.itemsize; v = dict(buffer=0, byteOffset=len(b) - o)
    if w % 4 and q['type'] != 'SCALAR': raise SystemExit('stride')
    b.extend(x.tobytes()); v['byteLength'] = x.nbytes; d['bufferViews'].append(v); q.update(bufferView=len(d['bufferViews']) - 1, count=len(x))
    if 'min' in d['accessors'][i]: q.update(min=[float(c) if x.dtype.kind == 'f' else int(c) for c in x.min(0)], max=[float(c) if x.dtype.kind == 'f' else int(c) for c in x.max(0)])
    d['accessors'].append(q); return len(d['accessors']) - 1
for m in d['meshes']:
    if m['name'].split('_')[-1] not in ('LOD1', 'LOD2', 'LOD3') or 'hadow' in m['name']: continue
    for p in m['primitives']:
        a = p['attributes']; one = m['name'].endswith('LOD1'); head = 'Head' in d['materials'][p['material']]['name']
        if head and not one:
            a = p['attributes']; X, N, U = (arr(a[k]) for k in ('POSITION', 'NORMAL', 'TEXCOORD_0')); assert N.dtype == '<f4'; F = arr(p['indices']).reshape(-1, 3).astype(int); key = np.c_[np.round(np.array(X), 5), np.floor(np.array(U)[:, :1] * 32)]; _, g = np.unique(key, axis=0, return_inverse=True); g = g.ravel(); fn = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]).astype(float); s = np.zeros((g.max() + 1, 3))
            for c in range(3): np.add.at(s, g[F[:, c]], fn)
            s /= np.maximum(np.linalg.norm(s, axis=1), 1e-12)[:, None]; bad = np.linalg.norm(s, axis=1) < .5; new = s[g]; new[bad[g]] = np.array(N)[bad[g]]; N[:] = new.astype('f4'); print('FAR NORMALS', m['name'], len(X), 'vertices', int(bad.sum()), 'kept')
        X, N = np.array(arr(a['POSITION']), float), np.array(arr(a['NORMAL']), float); F = arr(p['indices']).reshape(-1, 3).astype(int); fa = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); fu = fa / np.maximum(np.linalg.norm(fa, axis=1), 1e-15)[:, None]; _, g = np.unique(np.round(X, 5), axis=0, return_inverse=True); g = g.ravel(); at = [[] for _ in range(g.max() + 1)]; C = N[F].copy(); k = 0
        for t, q in enumerate(F):
            for x in set(g[q]): at[x].append(t)
        for t, q in enumerate(F):
            for c in range(3):
                if ((one or head) and C[t, c] @ fu[t] > .12) or np.linalg.norm(fa[t]) < 1e-15: continue
                r = np.array(at[g[q[c]]]); r = r[fu[r] @ fu[t] > .31]; s_ = fa[r].sum(0); C[t, c] = s_ / np.linalg.norm(s_); k += 1
        key, inv = np.unique(np.c_[F.ravel(), np.round(C.reshape(-1, 3), 3)], axis=0, return_inverse=True); src = key[:, 0].astype(int); nn = np.zeros((len(src), 3)); np.add.at(nn, inv.ravel(), C.reshape(-1, 3)); nn /= np.linalg.norm(nn, axis=1)[:, None]
        for n_, i in list(a.items()): a[n_] = put(i, nn if n_ == 'NORMAL' else np.array(arr(i))[src])
        p['indices'] = put(p['indices'], inv.reshape(-1, 1)); print('OWN NORMALS', m['name'], k, 'corners, vertices', len(X), '->', len(src))
B = bytes(b[o:]); B += b'\0' * (-len(B) % 4); d['buffers'][0]['byteLength'] = len(B); j = json.dumps(d, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); open(f, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(B)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(B), b'BIN\0') + B)
