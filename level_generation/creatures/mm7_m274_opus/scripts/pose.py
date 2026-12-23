"""Posed game mesh with the staff, for pictures and gates: Fig().at(clip, frame) -> vertices, faces, face colours, face part names."""
from pathlib import Path
import numpy as np
import os; os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
P = Path(__file__).resolve().parents[1]
class Fig:
    def __init__(s, rig='rig', clips='clips'):
        g = np.load(P / f'work/{rig}.npz'); s.g = g; s.c = np.load(P / f'work/{clips}.npz'); s.N = [str(x) for x in g['names']]; s.ix = {n: i for i, n in enumerate(s.N)}; s.V, s.W, s.F = g['v'], g['w'], g['f']; s.B = g['R']; s.p0 = g['pos']; s.PT = np.array([str(x) for x in g['parts']]); s.vp = s.PT[g['part']]; s.fp = s.vp[s.F[:, 0]]; s.col = np.clip(g['col'], 0, 1); q = np.load(P / 'work/staff.npz'); s.sv, s.sf, s.sc = q['Staff|v'], q['Staff|f'], q['Staff|c']; s.nz = [(np.flatnonzero(s.W[:, j]), j) for j in range(len(s.N))]; s.names = sorted({k.split('|')[0] for k in s.c.files})
    def n(s, clip): return len(s.c[clip + '|R'])
    def mesh(s, clip, f, look=None):
        R, p = s.c[clip + '|R'][f].copy(), s.c[clip + '|p'][f].copy()
        if look:                                           # the engine turns neck and head by half each
            a = np.radians(look) / 2; q = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]]); n, h = s.ix['B_Neck'], s.ix['B_Head']; p[h] = p[n] + q @ (p[h] - p[n]); R[n] = q @ R[n]; R[h] = q @ q @ R[h]
        X = np.zeros_like(s.V)
        for v, j in s.nz:
            if len(v): X[v] += s.W[v, j][:, None] * ((s.V[v] - s.p0[j]) @ (R[j] @ s.B[j].T).T + p[j])
        j = s.ix['Staff']; return X, s.sv @ R[j].T + p[j]
    def at(s, clip, f, look=None): X, S = s.mesh(clip, f, look); return np.vstack([X, S]), np.vstack([s.F, s.sf + len(X)]), np.vstack([s.col, s.sc]), np.r_[s.fp, ['Staff'] * len(s.sf)]
    def joint(s, clip, n): return s.c[clip + '|p'][:, s.ix[n]]
