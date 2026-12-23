"""red_fit.py <baked.glb> <finished.glb> <out.glb>: every part's outer vertices of LOD2/LOD3 onto LOD0's surface of the same part (fit.py). The move is measured on the unsunk positions and added to the finished file; linings follow by place. Shadows stay as they are."""
import json, os, sys, shutil; from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(P / 'scripts'), str(Path(__file__).resolve().parent)]; cfg = json.loads(Path(os.environ['RED']).read_text()); a, b, out = sys.argv[1:4]
if not cfg.get('fit'): shutil.copy(b, out); print('no fit'); sys.exit()
import build_far as B, fit; from glblib import Glb; from scipy.spatial import cKDTree
A, D = Glb(a), Glb(b); un = fit.un; at = {}
for tri, n in zip(B.g['f'], B.fp):
    for k in map(tuple, np.round(B.V[tri], 4).tolist()): at.setdefault(k, set()).add(n)
def parts(T):
    n = un(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])); i = B.ft.query(T.mean(1), k=200)[1]; out = []
    for k in range(len(T)):
        s = set.intersection(*[at.get(tuple(x), set()) for x in np.round(T[k], 4).tolist()]) or {B.fp[i[k][0]]}; j = [m for m in i[k] if B.fp[m] in s and B.FN[m] @ n[k] > 0]; out.append((B.fp[j[0]] if j else sorted(s)[0], not j or B.fp[j[0]].endswith(('_in', '_shelf'))))
    return np.array([x[0] for x in out]), np.array([x[1] for x in out])
for lv in cfg['fit']:
    ma, md = (next(m for m in g.d['meshes'] if m['name'] == f'M428_LOD{lv}') for g in (A, D)); X = np.concatenate([A.acc(p['attributes']['POSITION']).astype(float) for p in ma['primitives']]); o = np.cumsum([0] + [A.d['accessors'][p['attributes']['POSITION']]['count'] for p in ma['primitives']]); I = np.concatenate([A.acc(p['indices']).reshape(-1, 3).astype(int) + o[i] for i, p in enumerate(ma['primitives'])]); lab, back = parts(X[I]); U, inv = np.unique(np.round(X, 5), axis=0, return_inverse=True); inv = inv.ravel(); M = np.zeros_like(U); N = np.zeros(len(U)); say = []
    for q in np.unique(lab):
        if q.startswith('Eye') or q in cfg.get('nofit' + lv, []) or q.split('.')[0] in cfg.get('nofit' + lv, []): continue
        f = I[(lab == q) & ~back]; k = B.fp == q
        if len(f) < 4 or k.sum() < 4: continue
        T = B.T3[k]; d = cKDTree(X[f].reshape(-1, 3)).query(T.mean(1))[0]; hid = B.shown(sorted(set(B.fp)))[1][k] < .1 if q == 'Skin' else np.zeros(len(T), bool); x0, x, e0, e1 = fit.fit(X, f, T[~(hid & (d > .06))], stiff=cfg.get('stiff', .15)); u = np.unique(inv[f]); dd, j = cKDTree(x0).query(U[u]); assert dd.max() < 2e-5, dd.max(); M[u] += (x - x0)[j]; N[u] += 1; say.append('%s %.1f->%.1f' % (q, 1000 * e0, 1000 * e1))
    M /= np.maximum(N, 1)[:, None]; low = U[:, 1] < .022; M[low, 1] = 0
    for nm, box in cfg.get('hold', {}).items(): c = np.all((U > np.array(box[0])) & (U < np.array(box[1])), 1); M[c] = 0; print('held', nm, int(c.sum()))
    if N.min() == 0: z = np.flatnonzero(N == 0); w = np.flatnonzero(N > 0); d, j = cKDTree(U[w]).query(U[z]); k = d < .012; M[z[k]] = M[w[j[k]]]
    mv = M[inv]; fn = lambda Y: np.cross(Y[I[:, 1]] - Y[I[:, 0]], Y[I[:, 2]] - Y[I[:, 0]])
    def vn(Y): z = np.zeros_like(Y); [np.add.at(z, I[:, k], fn(Y)) for k in range(3)]; return un(z)
    dn = vn(X + mv) - vn(X); print(f'FIT LOD{lv} moved mm mean {1000 * np.linalg.norm(mv, axis=1).mean():.1f} max {1000 * np.linalg.norm(mv, axis=1).max():.1f}; distance to LOD0 mm:', '; '.join(say))
    for i, p in enumerate(md['primitives']):
        s = slice(o[i], o[i + 1]); n = o[i + 1] - o[i]
        for k, dx in (('POSITION', mv[s]), ('NORMAL', dn[s])):
            acc = p['attributes'][k]; Y = D.acc(acc).astype(float); Y[:n] += dx; Y = un(Y) if k == 'NORMAL' else Y; p['attributes'][k] = D.add(Y, 'VEC3', 5126, k == 'POSITION')
sys.path[:0] = [str(P.parent / 'lod_repair_claude/scripts'), str(P.parents[2] / 'tools')]; from splice_lods import compact; from build_actor_lods import write_glb; z = compact(D.d, D.B); write_glb(Path(out), D.d, bytes(z))
