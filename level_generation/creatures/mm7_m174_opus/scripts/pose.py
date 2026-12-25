"""Posed game mesh for pictures and gates, without Blender: Fig().mesh(clip, frame) -> vertices; at() adds faces, colours and part names."""
import os; os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]
class Fig:
    def __init__(s, rig='rig', clips='clips'):
        g = np.load(P / f'work/{rig}.npz'); s.g = g; q = np.load(P / f'work/{clips}.npz'); s.c = {k: q[k] for k in q.files}; s.N = [str(x) for x in g['names']]; s.ix = {n: i for i, n in enumerate(s.N)}; s.V, s.W, s.F = g['v'], g['w'], g['f']; s.B = g['R']; s.p0 = g['pos']; s.PT = np.array([str(x) for x in g['parts']]); s.vp = s.PT[g['part']]; s.fp = s.vp[s.F[:, 0]]; s.col = np.clip(g['col'], 0, 1); s.nz = [(np.flatnonzero(s.W[:, j]), j) for j in range(len(s.N))]; s.names = sorted({k.split('|')[0] for k in s.c}); s.c['Rest|R'], s.c['Rest|p'] = s.B[None], s.p0[None]
    def n(s, clip): return len(s.c[clip + '|R'])
    def sec(s, clip): return float(s.c[clip + '|s']) if clip + '|s' in s.c else (s.n(clip) - 1) / 30
    def turned(s, clip, f, look=None):
        R, p = s.c[clip + '|R'][f].copy(), s.c[clip + '|p'][f].copy()
        if look:                                           # the engine turns neck and head by half each; what hangs on the head rides along
            a, b = (np.radians(x) / 2 for x in (look if isinstance(look, tuple) else (look, 0))); q = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]]); par = s.g['ride']
            for top in (s.ix['B_Neck'], s.ix['B_Head']):
                o = p[top].copy(); k = [i for i in range(len(par)) if s.under(i, top)]; p[k] = o + (p[k] - o) @ q.T; R[k] = q @ R[k]
        return R, p
    def under(s, i, a):
        while i >= 0:
            if i == a: return True
            i = s.g['ride'][i]
        return False
    def mesh(s, clip, f, look=None):
        R, p = s.turned(clip, f, look); X = np.zeros_like(s.V)
        for v, j in s.nz:
            if len(v): X[v] += s.W[v, j][:, None] * ((s.V[v] - s.p0[j]) @ (R[j] @ s.B[j].T).T + p[j])
        return X
    def at(s, clip, f, look=None): return s.mesh(clip, f, look), s.F, s.col, s.fp
    def joint(s, clip, n): return s.c[clip + '|p'][:, s.ix[n]]
