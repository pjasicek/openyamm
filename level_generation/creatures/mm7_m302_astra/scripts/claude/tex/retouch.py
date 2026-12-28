"""retouch.py: after a small change of positions in mesh.py (same faces, same order): carries places and weights of work/claude/shape.npz into the frozen mesh, turns the frozen normals with the surface; UVs and paint stay. Stops if the topology differs."""
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[3]; F = P / 'work/tex/frozen'; C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); s = np.load(P / 'work/claude/shape.npz', allow_pickle=True); r = dict(np.load(F / 'rig.npz', allow_pickle=True)); v = s['v'] / 1000 @ C; o = r['v']; assert v.shape == o.shape and (s['f'] == r['f'][:len(s['f'])]).all(), 'other topology: freeze and UV again'
d = np.linalg.norm(v - o, axis=1); print('moved', int((d > 1e-6).sum()), 'vertices, most', round(d.max() * 1000, 1), 'mm, parts', sorted({str(r['parts'][i]) for i in r['part'][d > 1e-6]}))
_, w = np.unique(np.round(o * 1e5).astype(int), axis=0, return_inverse=True); w = w.ravel(); f = r['f']
def nrm(x): c = x[f]; m = np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]); n = np.stack([np.bincount(w[f].ravel(), m[:, j].repeat(3), minlength=w.max() + 1) for j in range(3)], 1); return (n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None])[w]
a, b = nrm(o), nrm(v)
for k in ('Body', 'Head'):
    q = dict(np.load(F / f'geo_{k}.npz')); i = q['f']; A, B, n = a[i], b[i], q['n']; ax = np.cross(A, B); co = (A * B).sum(-1, keepdims=True); q['n'] = n * co + np.cross(ax, n) + ax * (ax * n).sum(-1, keepdims=True) / np.maximum(1 + co, 1e-3); q['n'] /= np.linalg.norm(q['n'], axis=-1, keepdims=True); q['v'] = v; np.savez(F / f'geo_{k}.npz', **q)
r['v'] = v
if 'w' in s.files and s['w'].shape == r['w'].shape: r['w'] = s['w']
np.savez(F / 'rig.npz', **r)
