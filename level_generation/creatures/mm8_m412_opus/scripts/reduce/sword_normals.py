"""sword_normals.py <in.glb> <out.glb> [angle] [levels, default 23]: new normals for the far levels of the cutlass. After the collapse they were blends of far apart places (LOD3: on average 70 degrees off the faces, the blade
went dark). Per piece: face normals weighted by area over neighbours within the angle (default 50 degrees); points split where needed."""
import sys; from pathlib import Path; import numpy as np; C = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(C / 'mm7_m246_opus/scripts/reduce')); import glb
src, out = sys.argv[1:3]; lim = np.cos(np.radians(float(sys.argv[3]) if len(sys.argv) > 3 else 50)); d, B = glb.load(src)
for m in d['meshes'][1:]:
    if m['name'][-1] not in (sys.argv[4] if len(sys.argv) > 4 else '23'): continue
    p = m['primitives'][0]; at = p['attributes']; X, U = glb.acc(d, B, at['POSITION']).astype(float), glb.acc(d, B, at['TEXCOORD_0']); F = glb.acc(d, B, p['indices']).reshape(-1, 3).astype(int); _, w = np.unique(X.round(6), axis=0, return_inverse=True); T = w.reshape(-1)[F]; t = X[F]; fn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n = fn / np.maximum(np.linalg.norm(fn, axis=1), 1e-15)[:, None]; at_ = {}
    for i, q in enumerate(T.tolist()): [at_.setdefault(v, []).append(i) for v in q]
    N = np.zeros((len(F), 3, 3))
    for i, q in enumerate(T.tolist()):
        for k, v in enumerate(q): r = np.array(at_[v]); r = r[n[r] @ n[i] > lim]; s = fn[r].sum(0); N[i, k] = s / np.linalg.norm(s)
    A = np.c_[X[F].reshape(-1, 3), N.reshape(-1, 3), U[F].reshape(-1, 2)].astype('<f4'); o, i = np.unique(A.round(5), axis=0, return_inverse=True); p['attributes'] = {'POSITION': glb.add(d, B, o[:, :3], 5126, 'VEC3', True), 'NORMAL': glb.add(d, B, o[:, 3:6], 5126, 'VEC3'), 'TEXCOORD_0': glb.add(d, B, o[:, 6:], 5126, 'VEC2')}; p['indices'] = glb.add(d, B, i.reshape(-1)[:, None], 5123, 'SCALAR'); print(m['name'], len(F), 'triangles', len(o), 'vertices')
glb.save(out, d, B)
