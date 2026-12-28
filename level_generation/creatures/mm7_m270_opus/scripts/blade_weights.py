"""The shoulder blade moves with the plate above it: every point takes the wing's own weights at the nearest place of the plate (it hung on the collar bone alone and came through the plate when the arm rose).
Run after shape_panel1.py / skirt_shape.py; with the word skirt it also puts the solved weights of the mail back (work/skirt_w.npy, from skirt_weights.py), which shape_panel1.py resets."""
import sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); PN = [str(x) for x in g['parts']]; NM = [str(x) for x in g['names']]; part, V, F, W = g['part'], g['v'], g['f'], g['w'].copy(); fp = part[F[:, 0]]
for s in 'LR':
    i = np.nonzero(part == PN.index(f'Blade.{s}'))[0]; T = F[fp == PN.index(f'Wing.{s}')]; j = NM.index(f'B_{s}_Wing'); r = np.random.default_rng(0).dirichlet([1, 1, 1], 60); q = np.einsum('rk,tka->tra', r, V[T]).reshape(-1, 3); w = np.einsum('rk,tk->tr', r, W[T][:, :, j]).ravel(); d, k = cKDTree(q).query(V[i], k=12); t = (w[k] / (d + 1e-3)).sum(1) / (1 / (d + 1e-3)).sum(1); W[i] = 0; W[i, j] = t; W[i, NM.index('B_Spine1')] = 1 - t
if 'skirt' in sys.argv: n = np.load(P / 'work/skirt_w.npy'); I = lambda x: np.nonzero(part == PN.index(x))[0]; W[I('Skirt')] = n; e = I('SkirtEdge').reshape(60, 2); W[e[:, 0]] = W[e[:, 1]] = n.reshape(60, 10, -1)[:, 9]
for f in ('work/rig.npz', 'work/frozen/rig.npz', 'work/frozen/geo_Head.npz', 'work/frozen/geo_Body.npz'):
    z = dict(np.load(P / f, allow_pickle=True))
    if 'w' in z and z['w'].shape == W.shape: z['w'] = W; t = P / (f + '.new.npz'); np.savez_compressed(t, **z); t.replace(P / f); print('written', f)
