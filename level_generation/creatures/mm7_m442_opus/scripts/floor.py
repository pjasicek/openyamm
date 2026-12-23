"""Lowest point of the body per frame and, for the corpse, of every part and joint group (mm above the floor). Plain numpy: floor.py"""
import numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); V, W = g['v'], g['w']; PT = [str(x) for x in g['parts']]; part = g['part']; N = [str(x) for x in g['names']]; own = W.argmax(1)
def skin(k, f): R, p = c[k + '|R'], c[k + '|p']; A = R[f] @ g['R'].transpose(0, 2, 1); t = p[f] - np.einsum('jab,jb->ja', A, g['pos']); return np.einsum('vj,jab,vb->va', W, A, V, optimize=True) + W @ t
print('Death lowest per frame mm', [round(1000 * skin('Death', f)[:, 2].min()) for f in range(len(c['Death|R']))]); X = skin('Death', len(c['Death|R']) - 1); print('corpse by part mm', {n: round(1000 * X[part == i][:, 2].min()) for i, n in enumerate(PT) if not n.startswith('Toggle')}); print('corpse by joint mm', {n: round(1000 * X[own == i][:, 2].min()) for i, n in enumerate(N) if (own == i).any() and '_F' not in n})
s = np.load(P / 'work/sickle_low.npz')['v']; i = N.index('Sword'); print('sickle mm', [round(1000 * (s @ c['Death|R'][f, i].T + c['Death|p'][f, i])[:, 2].min()) for f in range(len(c['Death|R']))])
