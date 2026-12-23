"""Small GLB editor for lod1_thin.py and line.py: read, accessors, new accessors, which part a triangle belongs to, save."""
import json, struct, sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
P = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(P / 'scripts'), str(P.parents[2] / 'tools')]
import shell
from build_actor_lods import read_glb
f = Path(sys.argv[1]); d, b = read_glb(f); b = bytearray(b); T = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; K = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)
def acc(i):
    q = d['accessors'][i]; v = d['bufferViews'][q['bufferView']]; t = np.dtype(T[q['componentType']]); k = K[q['type']]; return np.ndarray((q['count'], k), t, bytes(b), v.get('byteOffset', 0) + q.get('byteOffset', 0), (v.get('byteStride', t.itemsize * k), t.itemsize)).copy()
def put(a, like, target):
    b.extend(b'\0' * (-len(b) % 4)); d['bufferViews'].append(dict(buffer=0, byteOffset=len(b), byteLength=a.nbytes, target=target)); b.extend(a.tobytes()); q = {k: v for k, v in like.items() if k in ('type', 'normalized')}; q.update(bufferView=len(d['bufferViews']) - 1, componentType={'u1': 5121, 'u2': 5123, 'u4': 5125, 'f4': 5126}[a.dtype.str[1:]], count=len(a))
    if like['type'] == 'VEC3': q.update(min=a.min(0).tolist(), max=a.max(0).tolist())
    d['accessors'].append(q); return len(d['accessors']) - 1
X = shell.V @ shell.C.T; vp = np.empty(len(X), object); vp[shell.F.ravel()] = np.repeat(shell.PN, 3); tree = cKDTree(X); M = {m['name']: m for m in d['meshes']}
def parts(pos, F):      # one part per connected piece, by vote
    _, w = np.unique(pos.round(6), axis=0, return_inverse=True); w = w.ravel(); g = w[F]; n = w.max() + 1; _, c = connected_components(coo_matrix((np.ones(len(g) * 2), (np.r_[g[:, 0], g[:, 1]], np.r_[g[:, 1], g[:, 2]])), (n, n)), False); c = c[g[:, 0]]; q = vp[tree.query(pos[F].reshape(-1, 3))[1]].reshape(-1, 3); out = np.empty(len(F), object)
    for i in np.unique(c): u, k = np.unique(q[c == i].ravel().astype(str), return_counts=True); out[c == i] = u[k.argmax()]
    return out.astype(str)
def save():
    d['buffers'][0]['byteLength'] = len(b); b.extend(b'\0' * (-len(b) % 4)); j = json.dumps(d, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); t = f.with_suffix('.tmp'); t.write_bytes(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(b)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(b), b'BIN\0') + bytes(b)); t.replace(f)
