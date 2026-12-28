"""The detailed skin with the eyelids of lids.py, for the bake -> work/frozen/skinlid.npz"""
from geo import *
from lids import socket
S = Mesh.load(P / 'work/frozen/skin.npz'); v, f, col = S.p['Skin']; f = np.asarray(f)
# the rough lumps on neck and nape are calmed (the sinews stay): they baked as gravel
from scipy.sparse import coo_matrix, diags
e = np.vstack([f[:, [i, (i + 1) % 4]] for i in range(4)]); A = coo_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (len(v), len(v))).tocsr(); A.data[:] = 1; A = diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); w = (ss(1.50, 1.54, v[:, 2]) * (1 - ss(1.68, 1.73, v[:, 2])) * (np.abs(v[:, 0]) < .13) * ss(-.150, -.120, v[:, 1]))[:, None] * .75
for k in range(24): v = v * (1 - w) + (A @ v) * w
f = np.vstack([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]) if f.shape[1] == 4 else f
for s, g in (('L', 1), ('R', -1)): e = S.p['Eye.' + s][0]; v, f = socket(v, f, (e.min(0) + e.max(0)) / 2, g, 40)
np.savez(P / 'work/frozen/skinlid.npz', **{'Skin|v': v, 'Skin|f': f}); print('skinlid', len(f))
