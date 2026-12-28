"""What uv.py (Blender) needs from the mesh: work/uv2/in_<set>.npz. Groups with their texel share by how often the camera sees a triangle (vis.py). The hidden surface is cut off along its border,
so that it gets small charts of its own instead of sharing the size of the seen ones; nothing is left out."""
from mesh import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
hit = np.load(U / 'vis.npy'); CUT = .016
for s in ('Head', 'Body', 'Bow'):
    k = np.flatnonzero(SET == s); p, pi = np.unique(np.round(v[f[k]].reshape(-1, 3), 6), axis=0, return_inverse=True); t = pi.reshape(-1, 3); pt = name[k]; n = len(k); x = v[f[k]]; area = np.linalg.norm(np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]), axis=1) / 2 + 1e-9; c = x.mean(1); r = hit[k].copy()
    e = np.sort(np.vstack([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), axis=1); own = np.tile(np.arange(n), 3); u, ei = np.unique(e, axis=0, return_inverse=True); o = np.argsort(ei.ravel()); a_, b_ = o[:-1], o[1:]; same = ei.ravel()[a_] == ei.ravel()[b_]; A, B = own[a_[same]], own[b_[same]]; q = pt[A] == pt[B]; A, B = A[q], B[q]
    hid = r < CUT; vote = np.zeros(n); np.add.at(vote, A, np.where(hid[B], 1, -1)); np.add.at(vote, B, np.where(hid[A], 1, -1)); hid = np.where(vote >= 2, True, np.where((vote <= -2) & (r > CUT / 4), False, hid)) & (r < .03); small = np.isin(pt, ('Eye', 'Iris', 'Pupil')); hid[small] = False
    for _ in range(3):      # no crumbs on either side
        same = hid[A] == hid[B]; m, l = connected_components(coo_matrix((np.ones(same.sum()), (A[same], B[same])), shape=(n, n)), directed=False); cnt = np.bincount(l)[l]; whole = np.bincount(connected_components(coo_matrix((np.ones(len(A)), (A, B)), shape=(n, n)), directed=False)[1])[connected_components(coo_matrix((np.ones(len(A)), (A, B)), shape=(n, n)), directed=False)[1]]; hid = np.where((cnt < 14) & (cnt < whole), ~hid, hid); hid[small] = False
    g = np.zeros(n, int)
    if s == 'Head': g[pt == 'Skin'] = 1; g[small] = 2; g[np.isin(pt, ('BrowL', 'BrowR'))] = 1; g[np.isin(pt, ('Horn', 'Socket', 'Helm'))] = 4
    if s == 'Body': g[np.isin(pt, ('PalmL', 'PalmR'))] = 1; g[np.isin(pt, ('Ring', 'RimR', 'RimL', 'StudR', 'StudL', 'BeltStud', 'Point', 'Flight'))] = 2; g[np.isin(pt, ('Yoke', 'Mantle'))] = 4
    g[hid] = 5; g[hid & (hit[k] < .004)] = 3; w, i = np.unique(t.ravel() * 2 + np.repeat(hid, 3), return_inverse=True); np.savez(U / f'in_{s}.npz', v=p[w // 2], f=i.reshape(-1, 3), src=k, part=pt.astype('U12'), group=g, vis=np.clip(hit[k] * 4, 0, 1)); print(s, n, 'triangles', np.bincount(g), 'hidden area', round(area[hid].sum() / area.sum(), 3), 'lost to the cut: seen area in hidden charts', round(area[hid & (hit[k] > .03)].sum(), 4))
