"""The bone groups as distance fields, posed: F = Bones(); F.pose(R, p) for one frame, F.depth(a, b) = how deep the two groups go into each other (m, 0 = apart), F.dist(g, x) = distance of world points to group g."""
from pathlib import Path
import numpy as np
from scipy.ndimage import map_coordinates
import rig
P = Path(__file__).resolve().parents[1]
class Bones:
    def __init__(s, only=None):
        z = np.load(P / 'work/fields.npz'); s.h = float(z['h']); s.g = [str(x) for x in z['groups'] if only is None or str(x) in only]; s.lo, s.d, s.p, s.w = ({g: z[f'{g}|{k}'] for g in s.g} for k in ('lo', 'd', 'p', 'w')); s.hi = {g: s.lo[g] + (np.array(s.d[g].shape) - 1) * s.h for g in s.g}; s.rad = {g: np.linalg.norm(s.p[g] - s.p[g].mean(0), axis=1).max() for g in s.g}
    def frame(s, g, R, p):
        """affine of group g: x -> A x + t (bind -> world)"""
        if g == 'Cutlass': i = rig.JI['Sword']; return R[i], p[i]
        k = np.flatnonzero(s.w[g]); w = s.w[g][k]; return np.einsum('k,kab->ab', w, R[k]), sum(a * (p[i] - R[i] @ rig.JX[i]) for a, i in zip(w, k))
    def pose(s, R, p): s.T = {g: s.frame(g, R, p) for g in s.g}; s.x = {g: s.p[g] @ s.T[g][0].T + s.T[g][1] for g in s.g}; s.c = {g: (s.x[g].min(0), s.x[g].max(0)) for g in s.g}; return s
    def dist(s, g, x):
        A, t = s.T[g]; y = np.linalg.solve(A, (x - t).T).T; q = (y - s.lo[g]) / s.h; return map_coordinates(s.d[g], q.T, order=1, mode='constant', cval=.016)
    def near(s, a, b, m=.0): (l0, h0), (l1, h1) = s.c[a], s.c[b]; return np.all(l0 - m <= h1) and np.all(l1 - m <= h0)
    def depth(s, a, b):
        if not s.near(a, b): return 0.
        return max(0., -min(s.dist(b, s.x[a]).min(), s.dist(a, s.x[b]).min()))
    def gap(s, a, b): return min(s.dist(b, s.x[a]).min(), s.dist(a, s.x[b]).min())
