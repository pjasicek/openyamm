"""buckle_backs.py go: closes the open undersides of the six boot buckles (two triangles each, on corners that exist already), seen from behind they looked torn off the boot. Run once, after collar_lid.py; the UVs of the rest stay frozen."""
import numpy as np, sys
from pathlib import Path
P = Path(__file__).resolve().parents[1] / 'work/frozen'
q = dict(np.load(P / 'geo_Body.npz')); g = dict(np.load(P / 'rig.npz')); pn = [str(x) for x in g['parts']]; c = [i for i, n in enumerate(pn) if n.split('.')[0] == 'LimbStuds']; print(c, [pn[i] for i in c])
k = np.flatnonzero(np.isin(q['part'], c)); F = q['ri'][k]; V = g['v']; pos, idx = np.unique(V.round(6), axis=0, return_inverse=True); W = idx[F]      # corners at one place count as one
par = np.arange(len(pos))
def find(a):
    while par[a] != a: a = par[a]
    return a
for t in W: par[find(t[1])] = find(t[0]); par[find(t[2])] = find(t[0])
comp = np.array([find(t[0]) for t in W]); T, src = [], []
for u in np.unique(comp):
    m = comp == u; f = W[m]; e = {}
    for t, r in zip(f, F[m]):
        for a in range(3): e[(t[a], t[(a + 1) % 3])] = (r[a], r[(a + 1) % 3])
    b = {a: d for a, d in e if (d, a) not in e}; print('piece', m.sum(), 'faces, open edges', len(b), pos[list(b)].mean(0).round(3) if b else '')
    if not b: continue
    s = next(iter(b)); L = [s]
    while b[L[-1]] != s: L.append(b[L[-1]])
    assert len(L) == len(b), 'more than one opening'; r = [next(x for (a, d), x in ((k_, v_[0]) for k_, v_ in e.items()) if a == p) for p in L]; r = r[::-1]
    i, j = 0, len(r)
    while j - i > 2:
        T.append((r[i], r[i + 1], r[j - 1])); i += 1; src.append(k[m][0])
        if j - i > 2: T.append((r[i], r[j - 2], r[j - 1])); j -= 1; src.append(k[m][0])
T = np.array(T); src = np.array(src); n = len(T); print(n, 'triangles')
if 'go' in sys.argv:
    assert len(q['f']) == 7671; N = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); N /= np.linalg.norm(N, axis=1)[:, None]; uv = q['uv'][src]; uv = uv.mean(1, keepdims=True) + (uv - uv.mean(1, keepdims=True)) * .3
    add = dict(f=T, uv=uv, n=np.repeat(N[:, None], 3, 1), part=q['part'][src], mat=q['mat'][src], lin=q['lin'][src], inner=q['inner'][src], ri=T, fid=np.arange(len(g['f']), len(g['f']) + n))
    q = {a: (np.concatenate([v, add[a].astype(v.dtype)]) if a in add else v) for a, v in q.items()}; g['f'] = np.concatenate([g['f'], T]); g['mat'] = np.concatenate([g['mat'], q['mat'][-n:].astype(g['mat'].dtype)]); np.savez(P / 'geo_Body.npz', **q); np.savez(P / 'rig.npz', **g); print(q['f'].shape, g['f'].shape)
