"""lod_normals.py <lods.glb>: shading normals of LOD1-3 (in place). Thin sheets, nails, bands and jewels get normals per corner with a hard edge where outside and inside meet, as LOD0 has them
(normals.py corners); the rest of LOD2-3 gets the area-weighted mean of its triangles, the rest of LOD1 keeps LOD0's. Replaces far_normals.py."""
import json, struct, sys, numpy as np; from pathlib import Path; from scipy.spatial import cKDTree
sys.path.insert(0, str(Path(__file__).resolve().parent)); from geo import *; import normals
f = sys.argv[1]; b = open(f, 'rb').read(); n = struct.unpack_from('<I', b, 12)[0]; d = json.loads(b[20:20 + n]); B = bytearray(b[28 + n:]); TY = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; K = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)
CODE = ['Tunic', 'Leggings', 'Boot', 'Heel', 'Capelet', 'Cape', 'Hand', 'Head', 'Hair', 'Locks', 'Strap', 'Jewel', 'Band']
g = np.load(P / 'work/final.npz'); V, F0 = g['v'], g['f']; FP = np.array([str(x) for x in g['parts']])[g['part'][F0[:, 0]]]; C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); T0 = V[F0] @ C.T; tree = cKDTree(np.concatenate([T0.mean(1), *(np.einsum('fkc,k->fc', T0, w) for w in ((.7, .15, .15), (.15, .7, .15), (.15, .15, .7)))]))
def arr(i): q = d['accessors'][i]; v = d['bufferViews'][q['bufferView']]; t = np.dtype(TY[q['componentType']]); k = K[q['type']]; return np.ndarray((q['count'], k), t, bytes(B), v.get('byteOffset', 0) + q.get('byteOffset', 0), (v.get('byteStride', t.itemsize * k), t.itemsize)).copy()
def put(i, x):
    q = {k: v for k, v in d['accessors'][i].items() if k not in ('byteOffset', 'min', 'max')}
    if q['type'] == 'SCALAR': q['componentType'] = 5123 if x.max() < 65536 else 5125
    x = x.astype(TY[q['componentType']]); B.extend(b'\0' * (-len(B) % 4)); v = dict(buffer=0, byteOffset=len(B)); w = K[q['type']] * x.dtype.itemsize; q.update(bufferView=len(d['bufferViews']), count=len(x)); mn, mx = x.min(0).tolist(), x.max(0).tolist()
    if w % 4 and q['type'] != 'SCALAR': x = np.concatenate([x, np.zeros((len(x), (4 - w % 4) // x.dtype.itemsize), x.dtype)], 1); v['byteStride'] = w + 4 - w % 4
    B.extend(x.tobytes()); v['byteLength'] = x.nbytes; d['bufferViews'].append(v)
    if 'min' in d['accessors'][i]: q.update(min=mn, max=mx)
    d['accessors'].append(q); return len(d['accessors']) - 1
for m in d['meshes']:
    lod = m['name'].split('_')[-1]
    if lod not in ('LOD1', 'LOD2', 'LOD3') or 'hadow' in m['name']: continue
    for p in m['primitives']:
        a = p['attributes']; X, N, U = (arr(a[k]).astype(float) for k in ('POSITION', 'NORMAL', 'TEXCOORD_0')); F = arr(p['indices']).reshape(-1, 3).astype(int); out = N[F].copy()
        lab = FP[tree.query(X[F].mean(1))[1] % len(F0)] if lod == 'LOD1' else np.array(CODE)[np.clip((U[F][:, :, 0].mean(1) * 32).astype(int), 0, len(CODE) - 1)]
        for n_ in np.unique(lab):
            k = np.flatnonzero(lab == n_); hard = any(n_.startswith(h) for h in normals.HARD)
            if lod == 'LOD1' and not hard: continue
            q = np.unique(np.round(X[F[k]].reshape(-1, 3), 5), axis=0, return_inverse=True)[1].reshape(-1, 3); vv = np.zeros((q.max() + 1, 3)); vv[q.ravel()] = X[F[k]].reshape(-1, 3); fn = np.cross(vv[q[:, 1]] - vv[q[:, 0]], vv[q[:, 2]] - vv[q[:, 0]]); s = np.zeros_like(vv)
            for c in range(3): np.add.at(s, q[:, c], fn)
            c = normals.corners(n_, vv, q, un(s)); bad = np.linalg.norm(c, axis=2) < .5; out[k] = np.where(bad[..., None], out[k], c)
            if n_ == 'Hair': h0 = FP == 'Hair'; out[k] = normals.crown(out[k] @ C, X[F[k]] @ C, V, F0[h0]) @ C.T
        key, inv = np.unique(np.c_[F.ravel(), np.round(out.reshape(-1, 3), 3)], axis=0, return_inverse=True); vi = key[:, 0].astype(int); p['attributes'] = {s: put(i, key[:, 1:] / np.maximum(np.linalg.norm(key[:, 1:], axis=1), 1e-9)[:, None] if s == 'NORMAL' else arr(i)[vi]) for s, i in a.items()}; p['indices'] = put(p['indices'], inv.reshape(-1, 1)); print('LOD NORMALS', m['name'], len(X), '->', len(vi), 'vertices')
B.extend(b'\0' * (-len(B) % 4)); d['buffers'][0]['byteLength'] = len(B); j = json.dumps(d, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
open(f, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(B)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(B), b'BIN\0') + B)
