"""hairpoke.py <level 1..3> <name=glb> ...: dress in front of the long hair, seen from behind (turned -30, 0, 30 degrees), in every frame (15 a second) of every clip. Points on every dress triangle against the outside of all her hair: a hit is a point
nearer to the camera than the hair by 0 to 25 mm. Prints hits per clip, the greatest depth and the dress and hair triangles most often met."""
import sys, numpy as np; from pathlib import Path; from collections import Counter; sys.path.insert(0, str(Path(__file__).resolve().parent)); from glblib import Glb; from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[2]; r = np.load(P / 'work/rig.npz'); lab = np.array([str(x) for x in r['parts']])[r['part'][r['f'][:, 0]]]; C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); T = (r['v'] @ C.T)[r['f']]
un = lambda n: n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-12); nn = lambda t: un(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])); K = cKDTree(np.c_[T.mean(1), .05 * nn(T)]); q = 7; B = np.array([(i, j, q - i - j) for i in range(q + 1) for j in range(q + 1 - i)], float) / q
CL = ('Attack', 'Dead', 'Death', 'Fidget', 'Hit', 'Running', 'Standing', 'Walk2'); l = sys.argv[1] if len(sys.argv) > 1 else "1"
_g = Glb(P / 'work/reduce/before/source_mm8_m428.glb'); KP = []      # labels per material: where hair lies on the dress the nearest face alone would name the wrong one
for _p in _g.d['meshes'][0]['primitives']: _x = _g.acc(_p['attributes']['POSITION']).astype(float); _t = _x[_g.acc(_p['indices']).reshape(-1, 3).astype(int)]; _i = np.unique(K.query(np.c_[_t.mean(1), .05 * nn(_t)])[1]); KP.append((cKDTree(np.c_[T[_i].mean(1), .05 * nn(T[_i])]), lab[_i]))
def prep(f):
    g = Glb(f); k = next(i for i, m in enumerate(g.d['meshes']) if m['name'] == f'M428_LOD{l}'); F = []; X = []; n = 0; L = []
    for p in g.d['meshes'][k]['primitives']: x = g.acc(p['attributes']['POSITION']).astype(float); F.append(g.acc(p['indices']).reshape(-1, 3).astype(int) + n); t = x[F[-1] - n]; k2, l2 = KP[len(X)]; L.append(l2[k2.query(np.c_[t.mean(1), .05 * nn(t)])[1]]); X.append(x); n += len(x)
    F = np.concatenate(F); X = np.concatenate(X); return g, k, F, X, np.concatenate(L)
def hits(g, k, H, Dr, names=CL):
    for c in names:
        e = g.end(c)
        for s in np.arange(0, e + 1e-6, 1 / 15):
            S, _ = g.pose(g.frame(c, s)); V = g.verts(k, S)
            for a in (-30, 0, 30):
                w = np.radians(180 + a); d = np.array([np.sin(w), 0, np.cos(w)]); u = np.array([d[2], 0, -d[0]]); q2 = np.stack([V @ u, V[:, 1]], 1); z = V @ d; ht = H[nn(V[H]) @ d > .05]; dt = Dr[nn(V[Dr]) @ d > 0]
                pt = (B @ q2[dt]).reshape(-1, 2); pz = (B @ z[dt][..., None])[..., 0].reshape(-1); A = q2[ht]; e1 = A[:, 1] - A[:, 0]; e2 = A[:, 2] - A[:, 0]; de = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]; de = np.where(abs(de) < 1e-12, 1e-12, de); v = pt[:, None] - A[None, :, 0]
                b1 = (v[..., 0] * e2[:, 1] - v[..., 1] * e2[:, 0]) / de; b2 = (e1[:, 0] * v[..., 1] - e1[:, 1] * v[..., 0]) / de; ins = (b1 >= 0) & (b2 >= 0) & (b1 + b2 <= 1); hz = np.where(ins, z[ht][:, 0] + b1 * (z[ht][:, 1] - z[ht][:, 0]) + b2 * (z[ht][:, 2] - z[ht][:, 0]), -9); top = hz.max(1); j = hz.argmax(1); dd = pz - top; ok = (top > -8) & (dd > 0) & (dd < .025)
                for i in np.flatnonzero(ok): yield c, round(float(s), 3), a, float(dd[i]), dt[i // len(B)], B[i % len(B)], ht[j[i]]
def parts(L): return np.char.startswith(L, 'Hair'), np.char.startswith(L, 'Bodice') | np.char.startswith(L, 'Chemise') | np.char.startswith(L, 'Overskirt') | np.isin(L, ['Belt', 'Skin'])
if __name__ == '__main__':
    for x in sys.argv[2:]:
        n, f = x.split('='); g, k, F, X, L = prep(f); h, d = parts(L); R = list(hits(g, k, F[h], F[d & (X[F].mean(1)[:, 2] < .03)])); by = Counter(q[0] for q in R); key = {tuple(a): b for a, b in zip(F, L)}; dep = {c: round(1000 * max(q[3] for q in R if q[0] == c), 1) for c in by}
        print(f'LOD{l} {n}: hair {h.sum()} triangles; hits {len(R)}', dict(by), 'deepest mm', dep); o = Counter((key[tuple(q[4])], tuple(int(v) for v in q[4])) for q in R).most_common(6); print('   dress', [(a, b, np.round(X[list(a[1])].mean(0), 3).tolist()) for a, b in o])
        print('   hair', [(a, b, np.round(X[list(a)].mean(0), 3).tolist()) for a, b in Counter(tuple(int(v) for v in q[6]) for q in R).most_common(6)])
