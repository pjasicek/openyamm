"""After the freeze: the bodice's lining ended at |x| = .09 below the bust; from three-quarter one looked past the blouse and through her. Adds the bodice's own lower side triangles turned round, as lining (UVs of the nearest
existing lining triangle). Also draws in the two lowest
corners of the blouse, which came out above the belt in Death. Changes work/rig.npz and work/geo_Body.npz; run after rig_mesh.py (does nothing when already there)."""
from pathlib import Path; import numpy as np; from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; g = dict(np.load(P / 'work/rig.npz')); q = dict(np.load(P / 'work/geo_Body.npz')); N = [str(x) for x in g['parts']]; B, I = N.index('Bodice'), N.index('Bodice_in'); v = g['v']; ZT, X0 = 1.25, .083
def pick(c, p): return (p == B) & (c[:, 2] < ZT) & (np.abs(c[:, 0]) > X0) & (c[:, 1] < -.03)
key = lambda t: {tuple(sorted(tuple(x) for x in np.round(a, 4).tolist())) for a in t}
c = np.flatnonzero((g['part'] == N.index('Chemise')) & (v[:, 2] < 1.13) & (v[:, 1] < -.05) & (np.abs(v[:, 0]) > .035)); v[c, 0] = np.sign(v[c, 0]) * .031; v[c, 1] = -.104; q['v'][q['f'].ravel()] = v[q['ri'].ravel()] if len(c) else q['v'][q['f'].ravel()]; print('blouse corners drawn in', len(c)); [np.savez(P / 'work/rig.npz', **g), np.savez(P / 'work/geo_Body.npz', **q)] if len(c) else None
f = g['f']; fp = g['part'][f[:, 0]]; T = v[f]; have = key(T[fp == I]); k = [i for i in np.flatnonzero(pick(T.mean(1), fp)) if tuple(sorted(tuple(x) for x in np.round(T[i], 4).tolist())) not in have]; print('lining triangles to add', len(k))
if k:
    u, inv = np.unique(f[k], return_inverse=True); new = inv.reshape(-1, 3)[:, ::-1] + len(v); same = len(v)
    for n in ('v', 'w', 'nh'): g[n] = np.concatenate([g[n], g[n][u] * (-1 if n == 'nh' else 1)])
    g['part'] = np.concatenate([g['part'], np.full(len(u), I)]).astype(g['part'].dtype); g['f'] = np.concatenate([f, new]).astype(f.dtype); g['mat'] = np.concatenate([g['mat'], g['mat'][k]])
    for n in g:
        if n in ('skirt_a',) and len(g[n]) == same: raise SystemExit('per-vertex array ' + n)
    np.savez(P / 'work/rig.npz', **g)
v = g['v']; f = g['f']; fp = g['part'][f[:, 0]]; add = np.flatnonzero(fp == I); hv = key(q['v'][q['f'][q['part'] == I]]); add = [i for i in add if tuple(sorted(tuple(x) for x in np.round(v[f[i]], 4).tolist())) not in hv]; print('to add to the UV set', len(add))
if add:
    L = np.flatnonzero(q['part'] == I); near = L[cKDTree(q['v'][q['f'][L]].mean(1)).query(v[f[add]].mean(1))[1]]; base = len(q['v']); t = v[f[add]]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; n = np.repeat(n[:, None], 3, 1)
    q['v'] = np.concatenate([q['v'], t.reshape(-1, 3)]); q['f'] = np.concatenate([q['f'], np.arange(3 * len(add)).reshape(-1, 3) + base]); q['uv'] = np.concatenate([q['uv'], q['uv'][near]]); q['n'] = np.concatenate([q['n'], n]); q['part'] = np.concatenate([q['part'], np.full(len(add), I)]).astype(q['part'].dtype); q['ri'] = np.concatenate([q['ri'], f[add]]); q['fid'] = np.concatenate([q['fid'], add])
    if 'n0' in q: q['n0'] = np.concatenate([q['n0'], n])
    np.savez(P / 'work/geo_Body.npz', **q)
print('triangles', len(g['f']))
