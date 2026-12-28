"""spikes.py: parts whose vertices lie just above or below the belt band (game mesh)."""
import numpy as np
P = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m628_opus/work/'
G = np.load(P + 'final.npz', allow_pickle=True); V, F, pt = G['v'], G['f'], G['part']; names = list(map(str, G['parts'])); b = V[np.unique(F[pt == names.index('Belt.band')])]; print('belt z', b[:, 2].min(), b[:, 2].max())
for i, n in enumerate(names):
    q = V[np.unique(F[pt == i])]; k = (q[:, 2] > 1.10) & (q[:, 2] < 1.215) & (np.hypot(q[:, 0], q[:, 1]) < .20)
    if k.any() and i != names.index('Belt.band'): print(n, k.sum(), 'z', np.unique(np.round(q[k, 2], 3)).tolist()[:14])
