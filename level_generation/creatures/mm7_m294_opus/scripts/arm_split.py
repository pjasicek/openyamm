"""work/arm.npz: which faces of the detailed tunic and of the game mesh belong to a sleeve, and panel mask points; needs numpy with bvh (py), read by the Blender steps."""
from suit import *
m = Mesh.load(P / 'work/suit.npz').p; o = {}
for n in ('Tunic', 'Tunic.black'): v, f, _ = m[n]; w = armshare(v); f = tri(np.asarray(f)); c = v[f].mean(1); o[n] = np.where(w[f].mean(1) > .5, np.where(c[:, 0] > 0, 1, 2), 0).astype('i1')
g = np.load(P / 'work/final.npz'); c = g['v'][g['f']].mean(1); PT = np.array([str(x) for x in g['parts']])[g['part'][g['f'][:, 0]]]; w = armshare(c); o['low'] = np.where((PT == 'Tunic') & (w > .5), np.where(c[:, 0] > 0, 1, 2), 0).astype('i1'); np.savez(P / 'work/arm.npz', **o); print({k: np.bincount(x) for k, x in o.items()})
