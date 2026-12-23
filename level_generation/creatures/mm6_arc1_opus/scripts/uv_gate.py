"""uv_gate.py <glb> [lod]: does the texture of a reduced mesh lie in the right place? For points on every triangle that still uses LOD0's textures: the place on the body that texel was painted for
(pos map of compose.py) against the place of the point. Prints the share of the drawn area that is more than 30 mm off, per level and part."""
import sys, json, struct, numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[1]; b = open(sys.argv[1], 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; d = json.loads(b[20:20 + n]); B = b[28 + n:]; T = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; K = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)
def acc(i): q = d['accessors'][i]; v = d['bufferViews'][q['bufferView']]; t = np.dtype(T[q['componentType']]); k = K[q['type']]; return np.ndarray((q['count'], k), t, B, v.get('byteOffset', 0) + q.get('byteOffset', 0), (v.get('byteStride', t.itemsize * k), t.itemsize)).copy()
Z = {w: np.load(P / f'work/maps/{w}_part.npz') for w in ('arc1', 'arc1_head')}; names = [str(x).split('.')[0].split('_')[0] for x in np.load(P / 'work/rig_split.npz')['parts']]; W = np.random.default_rng(1).dirichlet((1, 1, 1), 24); C = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)
for m in d['meshes']:
    if 'hadow' in m['name']: continue
    for p in m['primitives']:
        mat = d['materials'][p['material']]['name']
        if 'Far' in mat: continue
        z = Z['arc1_head' if 'Head' in mat else 'arc1']; X = acc(p['attributes']['POSITION']) @ C.T; U = acc(p['attributes']['TEXCOORD_0']); f = acc(p['indices']).reshape(-1, 3).astype(int); s = z['pos'].shape[0]
        A = np.linalg.norm(np.cross(X[f[:, 1]] - X[f[:, 0]], X[f[:, 2]] - X[f[:, 0]]), axis=1); x = np.einsum('kc,fcd->fkd', W, X[f]); u = np.einsum('kc,fcd->fkd', W, U[f]); i, j = (np.clip((u[..., q] * s).astype(int), 0, s - 1) for q in (1, 0)); scale = 1 if len(sys.argv) < 3 else float(sys.argv[2])
        e = np.linalg.norm(z['pos'][i, j] - x * scale, axis=-1); part = z['part'][i, j][:, 0]; out = {}
        for k in sorted(set(names)): q = np.isin(part, [a for a, y in enumerate(names) if y == k]); out[k] = f'{100 * ((e[q] > .03).mean(1) * A[q]).sum() / max(A[q].sum(), 1e-9):.1f}%' if q.any() else None
        print(m['name'], mat, 'median', round(float(np.median(e)) * 1000, 1), 'mm; off by more than 30 mm:', {k: v for k, v in out.items() if v})
