"""bag.py: triangles of the head skin that hardly any ray from outside reaches (inside of the mouth, sockets) -> work/frozen/bag_fid.npy (rig triangles), for uv.py"""
from geo import *
g = np.load(P / 'work/frozen/rig.npz'); V, F = g['v'].astype(float), g['f']; T = Tree(V, F); c = V[F].mean(1); n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
k = np.flatnonzero((g['part'][F[:, 0]] == [str(x) for x in g['parts']].index('Skin')) & (np.abs(c[:, 0]) < .09) & (c[:, 2] > 1.42) & (c[:, 1] < -.03)); i = np.arange(120) + .5; ph = np.arccos(1 - 2 * i / 120); th = np.pi * (1 + 5 ** .5) * i; D = np.c_[np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)]; seen = np.zeros(len(k)); up = np.zeros(len(k))
for d in D: f = n[k] @ d > .05; t, _, _ = T.ray(c[k] + n[k] * 5e-4, d, .6); seen += f & ~np.isfinite(t); up += f
b = k[seen / np.maximum(up, 1) < .16]; np.save(P / 'work/frozen/bag_fid.npy', b); print('bag', len(b), 'of', len(k), c[b].min(0).round(3), c[b].max(0).round(3))
