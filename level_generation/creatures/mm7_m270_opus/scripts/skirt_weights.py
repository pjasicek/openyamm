"""Solves the mail's own skin weights from the cloth of all clips (work/tmp/cloth_<clip>.npz, written by clips.py) and writes them into rig and frozen files, with the hem strip and the lining taking the mail's.
Run: clips.py (all) -> skirt_weights.py -> clips.py (all) -> lining_in.py. It says what the stretch would be."""
import sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts'))
import mailskirt as MS, skirtfit as SF
m = MS.MODEL; sets = []
for c in ('Jog', 'Walking', 'Attack', 'Death', 'Hit', 'Fidget'): z = np.load(P / f'work/tmp/cloth_{c}.npz'); n = len(z['X']); k = np.arange(0, n, 1 if c in ('Jog', 'Walking') else 3 if c == 'Fidget' else 2); sets.append([c, z['X'][k], z['A'][k], z['T'][k], z['Ap'][k], z['Tp'][k], z['cap'][k]])
W0 = m.W.copy()
for r in range(3):
    m.W = SF.weights(m, [(s[1], s[2], s[3], s[4], s[5]) for s in sets])
    for s in sets: s[2], s[3], S = SF.solve(m, s[1], s[4], s[5], s[6], False, sweeps=1, tell=False, init=(s[2], s[3])); q = np.array([m.sv(x)[0] for x in S]); print(r, s[0], 'off the cloth mm', round(np.linalg.norm(S - s[1], axis=2).mean() * 1000, 1), 'over 1.5x %', round(float((m.a * (q > 1.5)).sum(1).max() / m.a.sum() * 100), 2), 'most', round(float(q.max()), 2), flush=True)
def full(w, J): o = np.zeros(J); o[MS.PEL] = w[0]; o[MS.SJ] = w[1:]; return o
if '--dry' not in sys.argv:
    for f in ('work/rig.npz', 'work/frozen/rig.npz', 'work/frozen/geo_Head.npz', 'work/frozen/geo_Body.npz'):
        z = dict(np.load(P / f, allow_pickle=True))
        if 'w' not in z or len(z['w']) != len(MS.part): continue
        w = z['w']; N = np.array([full(x, w.shape[1]) for x in m.W]).reshape(60, 10, -1); I = lambda n: np.nonzero(MS.part == MS.PARTS.index(n))[0]; w[I('Skirt')] = N.reshape(600, -1); np.save(P / 'work/skirt_w.npy', N.reshape(600, -1)); e = I('SkirtEdge').reshape(60, 2); w[e[:, 0]] = N[:, 9]; w[e[:, 1]] = N[:, 9]; t = P / (f + '.new.npz'); np.savez_compressed(t, **z); t.replace(P / f); print('written', f)
