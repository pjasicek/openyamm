"""Which triangles of the game mesh nobody sees: open share within 40 cm of seven points per triangle, in the bind and in eight poses, below 1 %. -> work/pt/hidden.npy"""
from common import *
import bvh
g = rig(); c = np.load(F_ / 'clips.npz'); v0, f, w = g['v'].astype(float), g['f'], g['w'].astype(float); best = np.zeros(len(f)); B = np.array([[1, 1, 1], [4, 1, 1], [1, 4, 1], [1, 1, 4], [3, 3, .3], [.3, 3, 3], [3, .3, 3]], float); B /= B.sum(1)[:, None]
arrow = g['PN'][g['part']][f[:, 0]] == 'Arrow.live'
def test(v):
    n = nrm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])); T = bvh.Tree(v, f[~arrow])
    for b in B: best[:] = np.maximum(best, T.open((v[f] * b[None, :, None]).sum(1) + n * 3e-4, n, .4, 128, 2e-4))
test(v0)
for k, i in (('Standing', 0), ('Walking', 8), ('Running', 5), ('Attack', 10), ('Attack', 20), ('Attack', 32), ('Death', 14), ('Dead', 0)): A = c[k + '|R'][i] @ g['R'].transpose(0, 2, 1); t = c[k + '|p'][i] - np.einsum('jab,jb->ja', A, g['pos']); test(np.einsum('vj,jab,vb->va', w, A, v0) + w @ t)
h = (best < .01) & ~arrow; np.save(P / 'work/pt/hidden.npy', h); m = g['MT'][g['mat']]; a = np.linalg.norm(np.cross(v0[f[:, 1]] - v0[f[:, 0]], v0[f[:, 2]] - v0[f[:, 0]]), axis=1) / 2; print('hidden', int(h.sum()), 'triangles, area', round(float(a[h].sum()), 3), 'of', round(float(a.sum()), 3), {x: int((h & (m == x)).sum()) for x in np.unique(m) if (h & (m == x)).any()})
