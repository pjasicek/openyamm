import numpy as np, collections
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
m = np.load('work/mesh_in.npz'); fi = np.load('work/faces_info.npz')
v, f = m['verts'], m['faces']; dom = fi['dom'].astype(str)
n = len(v)
e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
A = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n))
k, lab = connected_components(A, directed=False)
flab = lab[f[:, 0]]
cnt = collections.Counter(flab)
print('components', k, 'face counts', sorted(cnt.values(), reverse=True)[:30])
for c, num in sorted(cnt.items(), key=lambda x: -x[1])[:12]:
    sel = flab == c
    print(c, num, collections.Counter(dom[sel]).most_common(4), v[f[sel]].reshape(-1, 3).min(0).round(2), v[f[sel]].reshape(-1, 3).max(0).round(2))
small = [c for c, num in cnt.items() if num <= 80]
print('small pieces', len(small), 'faces', sum(cnt[c] for c in small), collections.Counter(dom[np.isin(flab, small)]).most_common(10))
u = m['wuv'].reshape(-1, 3, 2)
print('uv range', u.reshape(-1, 2).min(0), u.reshape(-1, 2).max(0))
np.save('work/face_piece.npy', flab)
