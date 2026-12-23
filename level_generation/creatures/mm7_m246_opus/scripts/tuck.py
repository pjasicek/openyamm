"""tuck.py <in.glb> <out.glb>: LOD2 and LOD3 only. A coarse vest and coarse trousers cut through the band that lies on them. Their vertices under belt and baldric go IN (LOD2 5 mm, LOD3 9 mm, fading out towards
the visible cloth), and the trouser hem inside the boots goes towards the middle of the leg. Vertices, faces, UVs and weights stay the same."""
import json, struct, sys; from pathlib import Path; import numpy as np; from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); b = bytearray(open(sys.argv[1], 'rb').read()); n = struct.unpack_from('<I', b, 12)[0]; d = json.loads(b[20:20 + n]); o = 28 + n; g = np.load(P / 'work/rig.npz'); KS = 92.8 / 110; C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); V = (g['v'] * KS) @ C.T
part = np.array([str(x) for x in g['parts']])[g['part']]; F = g['f']; tree = cKDTree(V); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N = np.zeros_like(V); [np.add.at(N, F[:, k], fn) for k in range(3)]; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
ss = lambda a, c, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (c - a), 0, 1)); W = np.random.default_rng(0).dirichlet([1, 1, 1], 30); near = lambda name: cKDTree(np.einsum('kc,fcx->fkx', W, V[F[part[F[:, 0]] == name]]).reshape(-1, 3)).query(V)[0]
band = np.maximum(1 - ss(.018, .040, near('Belt')), 1 - ss(.012, .030, near('Baldric'))); cloth = np.isin(part, ['Vest', 'Trousers']); MOVE = {}
TU = [float(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else [.005, .08, .009, .15]
for l, depth, hem in (('2', TU[0], TU[1]), ('3', TU[2], TU[3])):
    M = -N * (band * depth * cloth)[:, None]
    for s in 'LR':
        rim = V[part == 'Boot_rim.' + s]; top = rim[:, 1].min(); t = np.flatnonzero((part == 'Trousers') & (V[:, 1] < rim[:, 1].max() + .02) & (np.sign(V[:, 0]) == np.sign(rim[:, 0].mean()))); c = rim.mean(0); k = 1 - ss(top - .012, rim[:, 1].max() + .004, V[t, 1]); M[t] += (c - V[t]) * [1, 0, 1] * (k * hem)[:, None]
    MOVE[l] = M
for m in d['meshes']:
    if m['name'] not in ('M246_LOD2', 'M246_LOD3'): continue
    c = 0
    for p in m['primitives']:
        a = d['accessors'][p['attributes']['POSITION']]; v = d['bufferViews'][a['bufferView']]; X = np.ndarray((a['count'], 3), '<f4', b, o + v.get('byteOffset', 0) + a.get('byteOffset', 0), (v.get('byteStride', 12), 4)); e, i = tree.query(X); assert e.max() < 1e-4, e.max(); D = MOVE[m['name'][-1]][i]; X[:] = X + D; a['min'], a['max'] = X.min(0).tolist(), X.max(0).tolist(); c += int((np.linalg.norm(D, axis=1) > .001).sum())
    print('TUCK', m['name'], c, 'vertices')
j = json.dumps(d, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); B = b[o:]; open(sys.argv[2], 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(B)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(B), 0x004E4942) + bytes(B))
