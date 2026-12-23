"""red_fit.py <lods.glb> <baked.glb> <out.glb>: common points of LOD2 and LOD3 back onto LOD0's surface, family by family (the family is the code in the UVs of lods.glb), after mm8_m424_opus/scripts/reduce/fit.py. Only what lies open:
points that lods.py put under another layer, the held face and what stands on the floor stay. Shadow meshes stay. env RED: "fit": "23", "nofit": families, "stiff", "fitcap" (metres)."""
import json, os, sys, shutil; from pathlib import Path; import numpy as np; from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[2]; cfg = json.loads(Path(os.environ['RED']).read_text()); src, bak, out = sys.argv[1:4]
if not cfg.get('fit'): shutil.copy(bak, out); print('no fit'); sys.exit()
import fit; from glblib import Glb; un = fit.un; CODE = ['Face', 'Hair', 'Eye', 'Skin', 'Bodice', 'Trim', 'Cap', 'Sleeve', 'Frill', 'Trousers', 'Boot', 'Sole', 'Strap', 'Buckle', 'Quiver', 'Bracer', 'Choker', 'String', 'Shaft', 'Nock', 'Vane']
r = np.load(P / 'work/rig_split.npz'); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); V = r['v'] @ C.T; T0 = V[r['f']]; fam = r['fam'].astype(str); inn = r['inner'].astype(bool); o = np.load(Path(src).parent / 'open.npz'); op = o['open'][cKDTree(o['centre'] @ C.T).query(T0.mean(1))[1]]; ct = cKDTree(T0.mean(1)); L, D = Glb(src), Glb(bak)
for lv in cfg['fit']:
    ml, md = (next(m for m in g.d['meshes'] if m['name'] == f'Archer_LOD{lv}') for g in (L, D)); tri = lambda g, p: g.acc(p['attributes']['POSITION']).astype(float)[g.acc(p['indices']).reshape(-1, 3)]
    A = np.concatenate([tri(L, p) for p in ml['primitives']]); code = np.concatenate([(L.acc(p['attributes']['TEXCOORD_0'])[L.acc(p['indices']).reshape(-1, 3)][:, :, 0].mean(1) * 32).astype(int) for p in ml['primitives']]); X = np.concatenate([D.acc(p['attributes']['POSITION']).astype(float) for p in md['primitives']]); k = np.cumsum([0] + [D.d['accessors'][p['attributes']['POSITION']]['count'] for p in md['primitives']]); I = np.concatenate([D.acc(p['indices']).reshape(-1, 3).astype(int) + k[i] for i, p in enumerate(md['primitives'])])
    nn = lambda t: un(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])); d, j = cKDTree(np.c_[A.mean(1), .02 * nn(A)]).query(np.c_[X[I].mean(1), .02 * nn(X[I])]); assert d.max() < 1e-3, d.max(); lab = np.array(CODE)[code[j]]
    U, inv = np.unique(np.round(X, 5), axis=0, return_inverse=True); inv = inv.ravel(); M = np.zeros_like(U); N = np.zeros(len(U)); say = []
    for q in np.unique(lab):
        if q in ('Eye', 'String', 'Shaft', 'Nock', 'Vane', *cfg.get('nofit', [])): continue
        f = I[lab == q]; s = np.isin(fam, ['Boot', 'Sole'] if q == 'Boot' else ['Sleeve', 'Trim'] if q == 'Sleeve' else [q]) & ~inn & (op > .12)
        if len(f) < 4 or s.sum() < 4: continue
        x0, x, a, b = fit.fit(X, f, T0[s], stiff=cfg.get('stiff', .15), cap=cfg.get('fitcap', .02)); u = np.unique(inv[f]); dd, i = cKDTree(x0).query(U[u]); M[u] += (x - x0)[i]; N[u] += 1; say.append('%s %.1f->%.1f' % (q, 1000 * a, 1000 * b))
    M /= np.maximum(N, 1)[:, None]; _, c = ct.query(U, k=6); hidden = (op[c] < .12).mean(1) > .5; M[hidden] = 0; M[U[:, 1] < .03, 1] = 0; e = cfg.get('hold_face', True) & (np.abs(U[:, 0]) < .055) & (U[:, 2] > .07) & (U[:, 1] > 1.50) & (U[:, 1] < 1.66); M[e] = 0; mv = M[inv]; fn = lambda Y: np.cross(Y[I[:, 1]] - Y[I[:, 0]], Y[I[:, 2]] - Y[I[:, 0]])
    def vn(Y): z = np.zeros_like(Y); [np.add.at(z, I[:, i], fn(Y)) for i in range(3)]; return un(z)
    dn = vn(X + mv) - vn(X); print(f'FIT LOD{lv} hidden points kept {int(hidden.sum())}, face {int(e.sum())}, moved mm mean {1000 * np.linalg.norm(M, axis=1).mean():.1f} max {1000 * np.linalg.norm(M, axis=1).max():.1f}:', '; '.join(say))
    for i, p in enumerate(md['primitives']):
        s = slice(k[i], k[i + 1])
        for a, dx in (('POSITION', mv[s]), ('NORMAL', dn[s])): Y = D.acc(p['attributes'][a]).astype(float) + dx; p['attributes'][a] = D.add(un(Y) if a == 'NORMAL' else Y, 'VEC3', 5126, a == 'POSITION')
D.write(out)
