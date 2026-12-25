"""specks.py <glb> [levels=1,2,3] [clips=...] [step=1] [top=8] [save=<npz>]: what a far level shows wrong, on every frame of every clip from 12 sides and two heights. Pixels of 6 mm whose nearest part is of another kind than on LOD0, inside LOD0's own area of its kind by about half a pixel of the shown size (6, 12, 24 mm):
skin through cloth or hair (feet, legs, trunk), cloth or scalp through the hair, back faces with nothing behind them (holes). Per 1,000 pixels of figure and the worst places."""
import sys; from pathlib import Path; import numpy as np, collections, multiprocessing
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); from glblib import Glb; from fast import C, view_axes, pf, pi; from scipy.ndimage import minimum_filter; from scipy.spatial import cKDTree
o = dict(a.split('=', 1) for a in sys.argv[2:] if '=' in a); W = Path(__file__).resolve().parents[2] / 'work'; g = Glb(sys.argv[1]); LV = [int(x) for x in o.get('levels', '1,2,3').split(',')]; PX = .006; ER = {1: 3, 2: 5, 3: 9}; CV = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]])
KIND = {**dict.fromkeys(('Skin', 'Foot', 'Hand', 'Eye', 'Brow'), 0), **dict.fromkeys(('Skirt', 'SkirtIn', 'Belt', 'Stones', 'Band', 'LongCream', 'ShortCream', 'ShortRed', 'Tab'), 1), **dict.fromkeys(('Top', 'TopIn', 'Collar', 'CollarRim'), 2), 'Hair': 3, 'Cuff': 0}
PN = [str(x) for x in np.load(W / 'frozen/rig.npz')['parts']]; ref, rk = [], []
for w in ('Body', 'Head'): q = np.load(W / f'geo_{w}.npz'); f = q['f']; ref.append(q['v'][f].reshape(-1, 3) @ CV.T); rk.append(np.repeat([PN[p].split('.')[0] for p in q['part']], 3))
LAB = [(cKDTree(r), k) for r, k in zip(ref, rk)]; base = next(m for m in g.d['meshes'] if m['name'] == 'Cleric')
def load(m):
    X, J, Wt, F, K, n = [], [], [], [], [], 0
    for i, p in enumerate(m['primitives']):
        a = p['attributes']; x = g.acc(a['POSITION']).astype(float); X.append(x); J.append(g.acc(a['JOINTS_0']).astype(int)); Wt.append(g.acc(a['WEIGHTS_0']).astype(float)); f = g.acc(p['indices']).reshape(-1, 3).astype(int); t, k = LAB[i]; F.append(f + n); K.append(k[t.query(x[f].mean(1) * .1 + x[f[:, 0]] * .9)[1]]); n += len(x)
    return np.concatenate(X), np.concatenate(J), np.concatenate(Wt), np.concatenate(F), np.concatenate(K)
M = {0: load(base), **{l: load(next(m for m in g.d['meshes'] if m['name'] == f'Cleric_LOD{l}')) for l in LV}}; KD = {l: np.array([KIND[k] for k in m[4]]) for l, m in M.items()}
def world(c):
    a = g.clip(c); T = {(q['target']['node'], q['target']['path']): g.acc(a['samplers'][q['sampler']]['output']).astype(float) for q in a['channels']}; return T, max(len(v) for v in T.values())
def frames(c):
    T, n = world(c); out = []
    for f in range(0, n, int(o.get('step', 1))):
        fr = {}; [fr.setdefault(i, {}).__setitem__(p, v[min(f, len(v) - 1)]) for (i, p), v in T.items()]; out.append((f, g.pose(fr)[0]))
    return out
def skin(m, S): X, J, w, *_ = m; return np.einsum('vk,vkab,vb->va', w, S[J][:, :, :3], np.c_[X, np.ones(len(X))])
def ids(X, F, r, u, d, at, R, cull=1):
    q = X - at; P = np.c_[R / 2 + q @ r / PX, R / 2 - q @ u / PX, -(q @ d)].astype('f4'); t = P[F[:, [0, 2, 1]]].reshape(-1, 9).copy(order='C'); n = np.zeros_like(t); c = np.ones((len(F), 3), 'f4'); z = np.full(R * R, 1e9, 'f4'); im = np.zeros((R * R, 3), 'f4'); i = np.full(R * R, -1, 'i4'); L = np.ones(9, 'f4'); C.raster(len(F), pf(t), pf(n), pf(c), R, R, pf(z), pf(im), pi(i), pf(L), cull); return i.reshape(R, R)
def one(j):
    c, f, S = j; Y = {l: skin(m, S) @ CV for l, m in M.items()}; out = []; tot = collections.Counter(); lo, hi = Y[0].min(0), Y[0].max(0); at = (lo + hi) / 2; R = int(np.linalg.norm(hi - lo) / PX) + 12
    for el in (3, 30):
        for az in range(0, 360, 30):
            v = view_axes(az, el); i0 = ids(Y[0], M[0][3], *v, at, R); k0 = np.where(i0 >= 0, KD[0][np.maximum(i0, 0)], -1); inner = {l: ({k: minimum_filter(k0 == k, ER[l]) for k in (1, 2, 3)}, minimum_filter(k0 >= 0, ER[l])) for l in LV}
            for l in LV:
                pure, full = inner[l]; i1 = ids(Y[l], M[l][3], *v, at, R); k1 = np.where(i1 >= 0, KD[l][np.maximum(i1, 0)], -1); tot[l] += int((k0 >= 0).sum())
                for name, m in (('skin in skirt', pure[1] & (k1 == 0)), ('skin in top', pure[2] & (k1 == 0)), ('skin in hair', pure[3] & (k1 == 0)), ('cloth in hair', pure[3] & (k1 == 2)), ('hole', full & (k1 < 0))):
                    s = int(m.sum())
                    if s: h = np.bincount(i1[m][i1[m] >= 0]).argmax() if name != 'hole' else -1; h0 = np.bincount(i0[m]).argmax(); out.append((l, name, s, c, f, az, el, str(M[l][4][h]) if h >= 0 else '', M[l][0][M[l][3][h]].mean(0).round(2).tolist() if h >= 0 else M[0][0][M[0][3][h0]].mean(0).round(2).tolist(), str(M[0][4][h0])))
    return out, tot
if __name__ == '__main__':
    J = [(c, f, S) for c in (o['clips'].split(',') if 'clips' in o else [a['name'] for a in g.d['animations'] if a['name'] not in ('Dead',)]) for f, S in frames(c)]
    with multiprocessing.get_context('fork').Pool(6) as pool: R = pool.map(one, J, chunksize=4)
    A = [x for r in R for x in r[0]]; T = sum((r[1] for r in R), collections.Counter())
    for l in LV:
        for name in ('skin in skirt', 'skin in top', 'skin in hair', 'cloth in hair', 'hole'):
            q = [x for x in A if x[0] == l and x[1] == name]; by = collections.Counter(); [by.update({x[3]: x[2]}) for x in q]; print(f'LOD{l} {name:14s} {1000 * sum(x[2] for x in q) / T[l]:7.3f} per 1,000, pictures {len(q)}, worst', max((x[2] for x in q), default=0), dict(by.most_common(4)))
            for x in sorted(q, key=lambda x: -x[2])[:int(o.get('top', 2))]: print('      ', *x[2:])
