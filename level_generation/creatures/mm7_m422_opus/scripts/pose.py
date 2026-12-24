"""Posed game mesh for pictures and gates: Fig().at(clip, frame) -> vertices, faces, face colours, face part names. CLIPS=clips_raw takes the clips before the cloth."""
from pathlib import Path
import os; os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
import numpy as np
P = Path(__file__).resolve().parents[1]
class Fig:
    def __init__(s, rig='rig', clips=None):
        g = np.load(P / f'work/{rig}.npz'); s.g = g; s.c = np.load(P / f'work/{clips or os.environ.get("CLIPS", "clips")}.npz'); s.N = [str(x) for x in g['names']]; s.ix = {n: i for i, n in enumerate(s.N)}; s.V, s.W, s.F = g['v'], g['w'], g['f']; s.B = g['R']; s.p0 = g['pos']; s.PT = np.array([str(x) for x in g['parts']]); s.vp = s.PT[g['part']]; s.fp = s.vp[s.F[:, 0]]; s.col = np.clip(g['col'], 0, 1); s.nz = [(np.flatnonzero(s.W[:, j]), j) for j in range(len(s.N))]; s.names = sorted({k.split('|')[0] for k in s.c.files})
    def n(s, clip): return len(s.c[clip + '|R'])
    def mesh(s, clip, f, look=None):
        R, p = s.c[clip + '|R'][f].copy(), s.c[clip + '|p'][f].copy()
        if look:                                           # the engine turns neck and head by half each (the jaw rides on the head)
            a = np.radians(look) / 2; q = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]]); n, h, j = s.ix['B_Neck'], s.ix['B_Head'], s.ix['B_Jaw']; q2 = q @ q; h0 = p[h].copy(); p[h] = p[n] + q @ (p[h] - p[n]); p[j] = p[h] + q2 @ (p[j] - h0); R[n] = q @ R[n]; R[h] = q2 @ R[h]; R[j] = q2 @ R[j]
        X = np.zeros_like(s.V)
        for v, j in s.nz:
            if len(v): X[v] += s.W[v, j][:, None] * ((s.V[v] - s.p0[j]) @ (R[j] @ s.B[j].T).T + p[j])
        return X
    def at(s, clip, f, look=None): return s.mesh(clip, f, look), s.F, s.col, s.fp
    def joint(s, clip, n): return s.c[clip + '|p'][:, s.ix[n]]
