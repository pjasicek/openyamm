"""Signed distance field of every rigid bone group in its bind pose (and of the cutlass in its own frame) -> work/fields.npz; read by panel2.py, armfit.py and glide.py.
Run with the environment that has igl: ../claude_shared/partuv_venv/bin/python scripts/fields.py (about 20 s), again after every change of vertices."""
import sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np, igl, cutlass
from rig import *
H = .0018; M = .016
def group(name, j):
    k = name.split('.')[0]
    if np.ndim(j): return name                                  # neck and low back vertebrae: each for itself
    return J[j]
def dense(v, f, d=.0032):
    a, b, c = (v[f[:, i]] for i in range(3)); w = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2; n = int(max(w.sum() / d ** 2 * 1.6, 40)); g = np.random.default_rng(1); t = g.choice(len(f), n, p=w / w.sum()); r = g.random((n, 2)); s = np.sqrt(r[:, :1]); return np.vstack([v, a[t] * (1 - s) + b[t] * s * (1 - r[:, 1:]) + c[t] * s * r[:, 1:]])
parts, names = body(); G = {}
for (v, f, m, j, a), n in zip(parts, names):
    if m != 0: continue
    g = group(n, j); q = G.setdefault(g, dict(v=[], f=[], n=0, w=None, pts=[])); q['f'].append(np.asarray(f) + q['n']); q['v'].append(v); q['n'] += len(v); q['w'] = np.eye(len(J))[j] if np.ndim(j) == 0 else j[0]; q['pts'].append(dense(v, np.asarray(f)))
v = np.vstack([p[0] for p in cutlass.parts]); n0 = np.cumsum([0] + [len(p[0]) for p in cutlass.parts]); G['Cutlass'] = dict(v=[v], f=[p[1] + o for p, o in zip(cutlass.parts, n0)], w=np.eye(len(J))[JI['Sword']], pts=[dense(v, np.vstack([p[1] + o for p, o in zip(cutlass.parts, n0)]))])
def field(q):
    v, f = np.vstack(q['v']), np.vstack(q['f']); lo = v.min(0) - M; n = np.ceil((v.max(0) + M - lo) / H).astype(int) + 1; x = np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing='ij'), -1).reshape(-1, 3) * H + lo; d = igl.signed_distance(x, v, f.astype(np.int64), igl.SIGNED_DISTANCE_TYPE_FAST_WINDING_NUMBER)[0]; return lo, d.reshape(n).astype(np.float32), np.vstack(q['pts']).astype(np.float32)
o = {}
with ThreadPoolExecutor(6) as ex:
    for (g, q), (lo, d, p) in zip(G.items(), ex.map(field, G.values())): o[g + '|lo'], o[g + '|d'], o[g + '|p'], o[g + '|w'] = lo, d, p, q['w']
np.savez(P / 'work/fields.npz', groups=np.array(list(G)), h=H, **o); print(len(G), 'groups', sum(len(o[g + '|p']) for g in G), 'points', round(sum(o[g + '|d'].nbytes for g in G) / 1e6), 'MB')
