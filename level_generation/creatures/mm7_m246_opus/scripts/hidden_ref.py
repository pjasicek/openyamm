"""After hidden.py: writes work/hidden_ref.npz, the skin triangles nobody ever sees (and whose neighbours nobody sees), for low.py."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0]); from geo import *
seen = np.load(P / 'work/hidden.npz')['seen']; m = PF == 'Skin'; ce = V[T].mean(1); f = T[m]; hid = seen[m] < 1; _, vi = np.unique(np.round(V * 1e5).astype(np.int64), axis=0, return_inverse=True); q = vi.ravel()[f]; vis = np.zeros(q.max() + 1, bool); vis[q[~hid].ravel()] = 1
drop = hid & ~vis[q].any(1) & (ce[m][:, 0] > -.3); print('hidden', hid.sum(), 'safe to drop', drop.sum(), 'trunk', (drop & (ce[m][:, 2] < 1.6)).sum()); np.savez(P / 'work/hidden_ref.npz', v=V, f=f, drop=drop)
