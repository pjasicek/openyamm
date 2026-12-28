"""Longest visible edges at the highest arm (tip 5): stretch.py [clips]. Per part the worst stretch of an edge against the rest length, its clip, frame and place; edges under 6 mm are left out."""
import sys
import rt
from geo import *
r = rt.Rig('work/rig.npz'); d = np.load(P / __import__('os').environ.get('CL', 'work/clips.npz')); V, F = r.g['v'], r.g['f']; pn = [str(x) for x in r.g['parts']]; pt = r.g['part']; E = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); L0 = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1); E = E[L0 > .006]; L0 = L0[L0 > .006]; best = {}
for c in (sys.argv[1:] or sorted({k.split('|')[0] for k in d.files if k.endswith('|R')})):
    X = r.skin(d[c + '|R'], d[c + '|p']); q = np.linalg.norm(X[:, E[:, 0]] - X[:, E[:, 1]], axis=2) / L0; fr = q.argmax(0); m = q.max(0)
    for i, n in enumerate(pn):
        s = np.flatnonzero(pt[E[:, 0]] == i)
        if len(s):
            j = s[m[s].argmax()]; best.setdefault(n, []).append((round(float(m[j]), 2), c, int(fr[j]), (V[E[j]].mean(0) * 1000).round().tolist(), int((m[s] > 2).sum())))
for n, b in best.items(): print(f'{n:16s}', *sorted(b, reverse=True)[:2])
