"""The inner robe's sides, hidden behind the robe's fronts, move exactly like the robe in front of them (else they pierce it when the knees bend). Changes weights in work/rig.npz only."""
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; g = dict(np.load(P / 'work/rig.npz')); N = [str(x) for x in g['parts']]; V, F = g['v'], g['f']; W = g['w'].copy(); fp = g['part'][F[:, 0]]; T = F[fp == N.index('Skirt')]
rng = np.random.default_rng(0); a = rng.random((60, 2)); a[a.sum(1) > 1] = 1 - a[a.sum(1) > 1]; b = np.c_[1 - a.sum(1), a]; key = lambda p: np.c_[np.degrees(np.arctan2(p[:, 0], -(p[:, 1] - .005))) / 90 * .4, p[:, 2]]      # the same angle and height
S = np.einsum('kc,tcd->tkd', b, V[T]).reshape(-1, 3); SW = np.einsum('kc,tcd->tkd', b, W[T]).reshape(-1, W.shape[1]); k = np.flatnonzero(g['part'] == N.index('Inner')); d, i = cKDTree(key(S)).query(key(V[k]), k=6); q = 1 / (d + .004); w = (SW[i] * q[..., None]).sum(1) / q.sum(1)[:, None]
half = .045 + .085 * np.clip((.98 - V[k][:, 2]) / .9, 0, 1); t = np.clip((np.abs(V[k][:, 0]) - half + .02) / .05, 0, 1); t = (t * t * (3 - 2 * t))[:, None]; w = W[k] * (1 - t) + w * t; o = np.argsort(-w, 1); [np.put_along_axis(w, o[:, 4:], 0, 1)]; W[k] = w / w.sum(1)[:, None]; g['w'] = W; np.savez(P / 'work/rig.npz', **g); print('inner robe: weights of', int((t > .01).sum()), 'of', len(k), 'vertices follow the robe')
