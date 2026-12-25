"""Which way every part of work/rig.npz faces: signed volume of each connected piece (negative = inside out) and open borders. python3 winding.py; exit 1 if one is inside out, open shells included. Only the skin may have one: the hollow of the mouth."""
import numpy as np, sys
from pathlib import Path
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); V, F = g['v'].astype(float), g['f']; pn = np.array([str(x) for x in g['parts']])[g['part']][F[:, 0]]; bad = 0
_, ix = np.unique(np.round(V, 5), axis=0, return_inverse=True); ix = ix.ravel()
for n in sorted(set(pn)):
    f = F[pn == n]; w = ix[f]; p = np.arange(w.max() + 1)
    def r(i):
        while p[i] != i: p[i] = p[p[i]]; i = p[i]
        return i
    for t in w: a, b, c = map(r, t); p[b] = a; p[r(c)] = a
    root = np.array([r(t[0]) for t in w]); out = []
    for q in np.unique(root):
        k = root == q; T = V[f[k]]; T = T - T.mean((0, 1)); vol = np.einsum('ij,ij->', T[:, 0], np.cross(T[:, 1], T[:, 2])) / 6 * 1e6; e = {}
        for t in w[k]:
            for i in range(3): a = (t[i], t[i - 1]); e[a] = e.get(a, 0) + 1
        op = sum((b, a) not in e for a, b in e); out.append((round(vol, 1), op)); bad += vol < 0 and n != 'Skin'
    neg = [x for x in out if x[0] < 0]
    if neg: print(n, 'pieces', len(out), 'negative (cm3, open edges):', neg[:8])
print('WINDING pieces inside out:', bad); sys.exit(bool(bad))
