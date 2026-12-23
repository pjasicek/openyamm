"""After the freeze: from the belt down to where the overskirt opens, a light line of underskirt showed between the two halves. Her left half's edge now laps 4 mm over the right one, 2.5 mm in front of it, and runs out into the opening.
Vertex moves only, in work/rig.npz and work/geo_Body.npz; run after rig_mesh.py (does nothing when already there)."""
from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[1]; g = dict(np.load(P / 'work/rig.npz')); q = dict(np.load(P / 'work/geo_Body.npz')); N = [str(x) for x in g['parts']]; v = g['v']
k = np.flatnonzero(np.isin(g['part'], [N.index('Overskirt'), N.index('Overskirt_in')]) & (v[:, 0] > .0005) & (v[:, 0] < .0015) & (v[:, 1] < -.1) & (v[:, 2] > .96)); print('edge vertices moved', len(k), 'z', v[k, 2].round(3).tolist())
if len(k):
    v[k, 0] = -.005; v[k, 1] -= .0025; c = q['f'].ravel(); r = q['ri'].ravel(); m = np.isin(r, k); q['v'][c[m]] = v[r[m]]; np.savez(P / 'work/rig.npz', **g); np.savez(P / 'work/geo_Body.npz', **q); print('corners in the UV set', int(m.sum()))
