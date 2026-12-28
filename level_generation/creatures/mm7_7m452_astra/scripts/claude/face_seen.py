"""face_seen.py <rig> <bill> <clips.npz>: share of the face (front of the head, eyes to chin, pixels) that the victim sees in Attack; straight view from the front at eye height"""
import sys; a = sys.argv[1:]
from kit import *
import fast, numpy as np
b, w = Rig(a[0]), Rig(a[1]); r, p = clips(a[2])['Attack']; I = b.i; h, s = I['B_Head'], I['Sword']; r0, p0 = clips(a[2])['Standing']; v0 = (b.skin(r0[0], p0[0]) - p0[0][h]) ; c = v0[b.f].mean(1); tag = np.asarray(b.tag)
top = v0[np.unique(b.f[tag == 'Skin'])][:, 2].max(); n = np.cross(v0[b.f[:, 1]] - v0[b.f[:, 0]], v0[b.f[:, 2]] - v0[b.f[:, 0]]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
face = np.isin(tag, ['Skin', 'Eye']) & (b.w[:, h][b.f].mean(1) > .6) & (c[:, 2] < top - .07) & (c[:, 2] > top - .235) & (np.abs(c[:, 0]) < .075) & (n[:, 1] < -.15); print('face triangles', face.sum())
F = np.vstack([b.f, w.f + len(b.v)]); col = np.zeros((len(F), 3)); col[:len(b.f)][face] = (1, 0, 0); col[:, 2] = np.where(col[:, 0] > 0, 0, 1.)
red = lambda V, f, c_, at: ((lambda q: (q[..., 0] > .12) & (q[..., 2] < .5 * q[..., 0]))(np.asarray(fast.draw(V, f, c_, 0, 0, list(at), .5, 400, 1), float))).sum()
for i in range(12, 28): V = np.vstack([b.skin(r[i], p[i]), w.v @ r[i, s].T + p[i, s]]); at = p[i, h] + [0, 0, .08]; hd = np.isin(tag, ['Skin', 'Eye']) & (b.w[:, h][b.f].mean(1) > .6); full = red(V, b.f[hd], col[:len(b.f)][hd], at); print(f'{i / 30:.2f} s  {100 * red(V, F, col, at) / max(full, 1):.0f} %', end=' | ')
print()
