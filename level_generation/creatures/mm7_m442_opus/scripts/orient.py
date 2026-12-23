"""Which way each part faces: share of triangles whose normal looks away from the part's own axis (rig.npz)."""
import numpy as np
from pathlib import Path
g = np.load(Path(__file__).resolve().parents[1] / 'work/rig.npz'); V, F = g['v'], g['f']; P = [str(x) for x in g['parts']]; fp = g['part'][F[:, 0]]
for i, n in enumerate(P):
    f = F[fp == i]; a, b, c = V[f[:, 0]], V[f[:, 1]], V[f[:, 2]]; m = V[np.unique(f)].mean(0); print(n, len(f), 'volume cm3', round(float(np.einsum('ij,ij->i', a - m, np.cross(b - m, c - m)).sum() / 6 * 1e6), 1), end=' | ')
