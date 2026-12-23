"""The vest's lower armhole stays with the trunk: its teeth hung on the arm and were pulled out into spikes when it rose (5.9 times their length in Death). Caps the arm's share
of every vest vertex by height, the rest goes to the chest. Reads the *_before_armpit.npz copies, writes rig.npz and rig_split.npz; topology and UVs untouched. Run after mouth.py."""
import numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[1] / 'work'; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
for f in ('rig', 'rig_split'):
    g = dict(np.load(P / f'{f}_before_armpit.npz')); N = [str(x) for x in g['names']]; W, V = g['w'].copy(), g['v']; vest = np.array([str(x) for x in g['parts']])[g['part']] == 'Vest'; cap = .06 + .64 * ss(1.285, 1.385, V[:, 2]); n = 0
    for s in 'LR':
        k = [i for i, x in enumerate(N) if x.startswith(f'B_{s}_') and any(q in x for q in ('UpperArm', 'Elbow', 'Forearm'))]; a = W[:, k].sum(1); m = vest & (a > cap); q = np.where(m, cap / np.maximum(a, 1e-9), 1); W[:, k] *= q[:, None]; W[:, N.index('B_Spine2')] += a * (1 - q); n += m.sum()
    top = np.argsort(W, 1)[:, :-4]; np.put_along_axis(W, top, 0, 1); W /= W.sum(1)[:, None]; g['w'] = W.astype(g['w'].dtype); np.savez_compressed(P / f'{f}.npz', **g); print(f, 'vest vertices changed', int(n))
