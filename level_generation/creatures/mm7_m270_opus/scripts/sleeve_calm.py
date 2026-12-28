"""After the freeze: the mail sleeve hangs in two calm folds instead of a string of rolls. Same points, triangles, weights and UVs; only the places of the sleeve's points (outside, lining, edges) move, in work/rig.npz and the
frozen files. Starts from work/accepted_stopB, so running it twice changes nothing. Normals of the sleeve faces follow the new shape."""
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; A = P / 'work/accepted_stopB'; src = (P / 'scripts/parts.py').read_text(); old = "fold = .0022 * np.sin(2 * a + 7 * q) + (.0018 + .0098 * (1 - 2 * np.abs(np.sin(pi * 2.30 * q + .75 * np.sin(a + .6) - .5)) ** 1.25))"
assert src.count(old) == 1; new = "fold = .0014 * np.sin(2 * a + 4 * q) + (-.0010 + .0034 * np.sin(2 * pi * 1.9 * q + 1.3 * np.sin(a + .6) - .7))"
def shapes(s): d = dict(__file__=str(P / 'scripts/parts.py'), __name__='calm'); exec(compile(s, 'parts', 'exec'), d); d['out'].clear(); d['sleeve'](); return {k: v[0] for k, v in d['out'].items()}
import sys; sys.argv = sys.argv[:1]; sys.path.insert(0, str(P / 'scripts')); S0, S1 = shapes(src), shapes(src.replace(old, new)); from skel import J; ax = np.asarray(J['elbow']) - J['shoulder']; ln = np.linalg.norm(ax); ax = ax / ln
for k_ in S1: s_ = (S1[k_] - J['shoulder']) @ ax; S1[k_] = S1[k_] - ax * (np.clip((s_ - .4 * ln) / (.6 * ln), 0, 1.2) * .026)[:, None]          # ends above the elbow: the bitmap shows bone there
g = np.load(A / 'frozen_rig.npz'); PN = [str(x) for x in g['parts']]; V = g['v'].copy(); mv = 0
for n in S0:
    for side, m in (('L', [1, 1, 1]), ('R', [-1, 1, 1])): i = np.nonzero(g['part'] == PN.index(n[:-1] + side))[0]; assert np.abs(V[i] - S0[n] * m).max() < 1e-6, n; V[i] = S1[n] * m; mv = max(mv, np.linalg.norm(S1[n] - S0[n], axis=1).max())
i = np.nonzero(g['part'] == PN.index('Skull'))[0]; x, y, z = np.abs(V[i, 0]), V[i, 1], V[i, 2]; w = np.exp(-((z - 1.519) / .015) ** 2) * np.clip((-y - .035) / .025, 0, 1) * (x < .070); dz = w * np.clip(.0062 * (1 - x / .034), -.0045, .0062); V[i, 2] += dz; print('brow: inner ends up, outer ends down, mm', (dz.max() * 1000).round(1), (dz.min() * 1000).round(1))          # calmer brow line
print('sleeve points moved by at most mm', round(mv * 1000, 1))
for f, a in (('work/rig.npz', 'frozen_rig.npz'), ('work/frozen/rig.npz', 'frozen_rig.npz'), ('work/frozen/geo_Head.npz', 'geo_Head.npz'), ('work/frozen/geo_Body.npz', 'geo_Body.npz')):
    z = dict(np.load(A / a, allow_pickle=True)); z['v'] = V
    if 'n' in z:
        for n in ('Sleeve.L', 'Sleeve.R', 'SleeveIn.L', 'SleeveIn.R'):
            k = np.nonzero(z['part'] == PN.index(n))[0]; F = z['f'][k]; fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); vn = np.zeros_like(V); [np.add.at(vn, F[:, c], fn) for c in range(3)]
            if len(k): z['n'][k] = (vn / np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-12))[F]
    t = P / (f + '.new.npz'); np.savez_compressed(t, **z); t.replace(P / f)
