"""Paint, step 1: the accepted shape -> work/frozen (once): rig.npz (final.npz with the normal of every corner, one part name per face, the bow in its own frame shifted to where it was modelled) and the detailed parts. UVs, bakes, paint and far levels read only from there; clips may still change.
freeze.py go"""
import hashlib, shutil, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; F_ = P / 'work/frozen'
if sys.argv[1:] != ['go']: sys.exit('freezes for good: freeze.py go')
if (F_ / 'rig.npz').exists(): sys.exit('already frozen')
import sets
g = dict(np.load(P / 'work/final.npz', allow_pickle=True)); V, F = g['v'].astype(float), g['f']; old = [str(x) for x in g['mats']]; PN = [str(x) for x in g['parts']]; pn = np.array(PN)[g['part']]
mat = np.array([sets.MATS.index(m) for m in old])[g['m']]; mat[np.char.startswith(pn, 'Teeth')] = sets.MATS.index('teeth')
fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); ar = np.linalg.norm(fn, axis=1); fu = fn / (ar[:, None] + 1e-15); key = np.unique(np.round(np.c_[V, g['w'].argmax(1)], 6), axis=0, return_inverse=True)[1].reshape(-1); at = {}; n = np.zeros((len(F), 3, 3)); SOFT = {sets.MATS.index(x) for x in ('sinew', 'string', 'glove', 'shaft')}
for i, q in enumerate(F):
    for x in q: at.setdefault((key[x], g['part'][i]), []).append(i)
for i, q in enumerate(F):
    thr = -.1 if mat[i] in SOFT else .5
    for k in range(3): j = [a for a in at[key[q[k]], g['part'][i]] if fu[a] @ fu[i] > thr] or [i]; s = (fu[j] * ar[j][:, None]).sum(0); n[i, k] = s / (np.linalg.norm(s) + 1e-12)
bad = np.linalg.norm(n, axis=2) < .5; n[bad] = [0, 0, 1]; b = np.char.startswith(pn, 'Bow.Grip'); F_.mkdir(parents=True, exist_ok=True)
np.savez(F_ / 'rig.npz', **{k: v for k, v in g.items() if k != 'm'}, m=g['m'], mat=mat, n=n, bowmid=V[F[b]].reshape(-1, 3)[:, 2].mean())
for f in ('skull', 'coif', 'trunk', 'coat', 'arm', 'hand', 'glove', 'legs', 'leg', 'foot'): shutil.copy2(P / f'work/s_{f}.npz', F_ / f's_{f}.npz')
s = ''.join(f'{hashlib.sha256(x.read_bytes()).hexdigest()}  {x.name}\n' for x in sorted(F_.glob('*.npz'))); (F_ / 'sums.txt').write_text(s); print(s, len(F), 'triangles, corners without a normal', int(bad.sum()))
