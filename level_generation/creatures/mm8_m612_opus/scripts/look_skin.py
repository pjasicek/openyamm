"""look_skin.py <npz in work/> <out> <set> ...: quick clay pictures of the bare skin (no horns), sets of pic.py"""
import sys
from geo import *; from pic import SETS
d = np.load(P / f'work/{sys.argv[1]}.npz'); v, f = d['v'], d['f']; J = dict(zip([str(x) for x in d['bn']], d['J'])); b = Mesh.load(P / 'work/body.npz'); vv, ff, cc_ = [v], [f], [np.tile((.5, .58, .46), (len(f), 1))]; o = len(v)
for e in ('Eye.L', 'Eye.R'): a, q, c = b.p[e]; q = tri(q); vv.append(a); ff.append(np.asarray(q) + o); cc_.append(np.tile((.95, .78, .1), (len(q), 1))); o += len(a)
v, f, c = np.vstack(vv), np.vstack(ff), np.vstack(cc_)
for s in sys.argv[3:]:
    at, size, res, vs, pe = SETS[s]; at = at if not isinstance(at, str) else J['wrist.L'] + [.03, -.02, -.10] if at == 'wrist' else J['foot.L'] * [1, 1, 0] + [.02, -.06, .13]; k = np.linalg.norm(v[f].mean(1) - at, axis=1) < size * (1.1 if s != 'body' else 2); sheet([view(v, f[k], c[k], a, e, at, size, res, persp=pe) for a, e in vs], len(vs) if len(vs) < 5 else 3, P / f'work/tmp/{sys.argv[2]}_{s}.png')
