"""seam_paint.py: the finished colours on both sides of every UV seam of the skin (points 0.6 mm inside each side), those on vines counted apart: difference in 8-bit steps, and the worst places."""
import numpy as np
from tv import *
g = np.load(P / 'work/frozen/rig.npz'); sk = [str(x) for x in g['parts']].index('skin'); M = maps(); E = {}
for s in ('Body', 'Head'):
    q = np.load(P / f'work/frozen/geo_{s}.npz')
    for f, u in zip(q['f'][q['part'] == sk], (q['uv'] * [1, -1] + [0, 1])[q['part'] == sk]):
        for k in range(3): a, b, c = k, (k + 1) % 3, (k + 2) % 3; i, j = f[a], f[b]; key = tuple(sorted((tuple(g['V'][i].round(6)), tuple(g['V'][j].round(6))))); sw = tuple(g['V'][i].round(6)) != key[0]; E.setdefault(key, []).append((s, *((u[b], u[a]) if sw else (u[a], u[b])), u[c], g['V'][f[c]]))
R = []
for (p, q), v in E.items():
    if len(v) != 2 or (v[0][0] == v[1][0] and np.abs(v[0][1] - v[1][1]).max() < 1e-6 and np.abs(v[0][2] - v[1][2]).max() < 1e-6): continue
    p, q = np.array(p), np.array(q); L = np.linalg.norm(q - p); t = np.linspace(.1, .9, max(2, int(L / .001)))[:, None]; c = []
    for s, a, b, o, x in v: h = np.linalg.norm(np.cross(x - p, q - p)) / max(L, 1e-9); w = min(.3, .0006 / max(h, 1e-6)); c.append(look(M[s]['col'], (a * (1 - t) + b * t) * (1 - w) + o * w))
    green = [(k[:, 1] > k[:, 0] * 1.02) for k in c]; R += [(*(p * (1 - tt) + q * tt), d, gr) for tt, d, gr in zip(t[:, 0], np.abs(c[0] - c[1]).max(1) * 255, green[0] | green[1])]
R = np.array(R); vine = R[:, 4] > 0
for n, m in (('plain skin', ~vine), ('on a vine', vine)): print(f'{n:10s} {m.sum()} points about 1 mm apart, difference median {np.median(R[m, 3]):.1f}, 90 % {np.percentile(R[m, 3], 90):.1f}, over 60: {int((R[m, 3] > 60).sum())}')
w = R[vine]; w = w[np.argsort(-w[:, 3])][:8]; print(w.round(3).tolist())
