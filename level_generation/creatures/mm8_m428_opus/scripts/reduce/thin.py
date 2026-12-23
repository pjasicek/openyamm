"""thin.py <source.glb> <cfg.json> <thin.glb> <weights.npz>: prepares LOD1 for qem.py. The skirts are a regular grid: whole columns and rows leave ("cols": kept overskirt columns, "rows": heights that go, "ucols": kept underskirt columns),
the same in cloth, lining and shelf, so the layers bend together. A vertex that goes is laid on the kept one of its row; all corners stay LOD0 vertices with their own UV, normal and weights. The rest of the mesh gets its weight per part."""
import json, sys, numpy as np; from pathlib import Path; from glblib import Glb; from scipy.spatial import cKDTree
P = next(p for p in Path(__file__).resolve().parents if p.name.startswith('mm8_m428')); g = Glb(sys.argv[1]); c = json.loads(Path(sys.argv[2]).read_text())['lod1']; r = np.load(P / 'work/rig.npz'); N = [str(x) for x in r['parts']]; part = r['part']; fp = np.array(N)[part[r['f'][:, 0]]]; C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); V = r['v'] @ C.T
nn = lambda t: (lambda n: n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None])(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])); K = cKDTree(np.c_[V[r['f']].mean(1), .02 * nn(V[r['f']])]); Vp = lambda n: V[part == N.index(n)]; near = lambda k, n: int(n[np.abs(np.array(n) - k).argmin()]); src, dst = [], []
if 'cols' in c:
    O = Vp('Overskirt').reshape(-1, 52, 3); hz = O[..., 1].mean(1); goner = [int(np.abs(hz - z).argmin()) for z in c.get('rows', [])]; keepr = [k for k in range(len(O)) if k not in goner]; keepc = c['cols']; assert keepc[0] == 0 and keepc[-1] == 51
    for i in range(len(O)):
        for k in range(52): a, b = near(i, keepr), near(k, keepc); (a, b) != (i, k) and (src.append(O[i, k]), dst.append(O[a, b]))
    Sh = Vp('Overskirt_shelf').reshape(2, 48, 3); ks = sorted({0, 47, *[k - 2 for k in keepc if 2 <= k <= 49]})
    for i in (0, 1):
        for k in range(48): b = near(k, ks); b != k and (src.append(Sh[i, k]), dst.append(Sh[i, b]))
if 'ucols' in c:
    U = np.unique(np.round(Vp('Underskirt'), 5), axis=0); ang = lambda q: np.arctan2(q[:, 0], q[:, 2] - .02)
    for z, d in ((.055, .035), (.195, .02), (.318, .012)):
        h = U[np.abs(U[:, 1] - z) < d]; assert len(h) == 40, (z, len(h)); h = h[np.argsort(ang(h))]
        for k in range(40): d_ = np.abs((np.array(c['ucols']) - k + 20) % 40 - 20); b = c['ucols'][int(d_.argmin())]; b != k and (src.append(h[k]), dst.append(h[b]))
w, lock, drop, free, name = [], [], [], [], []
for p in g.d['meshes'][0]['primitives']:
    X = g.acc(p['attributes']['POSITION']).astype(float); UV = g.acc(p['attributes']['TEXCOORD_0']); F = g.acc(p['indices']).reshape(-1, 3).astype(int); D, i = K.query(np.c_[X[F].mean(1), .02 * nn(X[F])]); assert D.max() < 3e-3, D.max(); lab = fp[i]; m = np.arange(len(X)); skirt = np.char.startswith(lab, 'Overskirt') | np.char.startswith(lab, 'Underskirt')
    if src and skirt.any():
        T = cKDTree(np.array(src))
        for n in np.unique(lab[skirt]):
            u = np.unique(F[lab == n]); d, j = T.query(X[u]); t = cKDTree(X[u])
            for v, k in zip(u[d < 2e-4], j[d < 2e-4]):
                q = [u[x] for x in t.query_ball_point(dst[k], 2e-4)]
                if q: m[v] = min(q, key=lambda x: np.abs(UV[x] - UV[v]).sum())      # a lining without the kept vertex stays as it is
    G = m[F]; ok = (G[:, 0] != G[:, 1]) & (G[:, 1] != G[:, 2]) & (G[:, 0] != G[:, 2]); a0, a1 = nn(X[F]), nn(X[G]); print('turned over by the thinning', int(((a0 * a1).sum(1) < .3)[ok].sum()), {str(n): (int((lab == n).sum()), int((ok & (lab == n)).sum())) for n in np.unique(lab[skirt])}); G, lab = G[ok], lab[ok]; p['indices'] = g.add(G.reshape(-1, 1), 'SCALAR', 5125)
    q = np.ones(len(G)); ce = X[G].mean(1)
    for pre, v in c.get('weights', {}).items(): q[np.char.startswith(lab, pre)] = v
    f = (lab == 'Skin') & (np.abs(ce[:, 0]) < c.get('face_x', .055)) & (ce[:, 2] > c.get('face_z', .05)) & (ce[:, 1] > 1.545) & (ce[:, 1] < 1.70); q[f] *= c.get('face', 4); s_ = lab == 'Skin'; lid = s_ & (np.minimum(*[np.linalg.norm(ce - e, axis=1) for e in ((.032, 1.667, .135), (-.030, 1.666, .134))]) < .019); nk = s_ & (ce[:, 1] > 1.40) & (ce[:, 1] < 1.56); q[nk] = c.get('neck', 1.); f &= np.abs(ce[:, 0]) < .012; q[f] = c.get('mid', q[f]); no = s_ & (np.abs(ce[:, 0]) < .022) & (ce[:, 1] > 1.612) & (ce[:, 1] < 1.655) & (ce[:, 2] > .13); q[no] = c.get('nose', q[no]); q[lid] = c.get('lids', q[lid]); w.append(q); lock.append(((np.char.startswith(lab, 'Overskirt') | np.char.startswith(lab, 'Underskirt')) & (not c.get('loose'))) | np.isin(lab, c.get('lock', [])) | (lid & bool(c.get('lock_lids')))); drop.append(np.zeros(len(G), bool)); free.append(np.zeros(len(G), bool)); name.append(lab)
w, lock, drop, free, name = map(np.concatenate, (w, lock, drop, free, name)); np.savez(sys.argv[4], w=w, lock=lock, drop=drop, free=free, name=name); g.write(sys.argv[3]); print('triangles for qem', len(w), 'locked', int(lock.sum()))
