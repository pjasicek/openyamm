"""rim.py role:frame ...: how deep the lower rim of the helmet stands in the DRAWN nape and shoulders. Only the outer corners of the rim behind the ears; signed distance to the nearest drawn skin triangle sample."""
import sys; args = sys.argv[1:]; sys.argv = sys.argv[:1]
from posed import *
from scipy.spatial import cKDTree
m = dict(np.load(P / 'work/c/M440.npz')); f = m['f']; pt = m['parts'].astype(str); v0 = m['vb']; hv = np.isin(pt, ['Helmet', 'Crest', 'Cross band']); zc = v0[hv].mean(0)[2]; low = hv & (v0[:, 2] < zc + 40) & (v0[:, 1] < v0[hv][:, 1].min() + 75) & ((v0[:, [0, 2]] - [0, zc]) * m['n'][:, [0, 2]]).sum(1).__ge__(0)
sk = np.isin(pt[f[:, 0]], ['Nape', 'Barrel', 'ArmL', 'ArmR']); n = 6; bc = A([((x + 1 / 3) / n, (y + 1 / 3) / n) for x in range(n) for y in range(n - x)]); bc = np.c_[1 - bc.sum(1), bc]
def depth(role, i):
    v = pose(m, role, i); t = v[f[sk]]; nn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9); s = np.einsum('kj,ijc->ikc', bc, t).reshape(-1, 3); q = np.repeat(nn, len(bc), 0); d, k = cKDTree(s).query(v[low], 3); h = np.median(((v[low][:, None] - s[k]) * q[k]).sum(-1), 1); h = np.where(d[:, 0] < 70, h, 99); j = h.argmin(); return h[j], v0[low][j].round().tolist(), int((h < 0).sum())
if __name__ == '__main__':
    for a in args or [f'Hit:{i}' for i in range(0, 31, 2)]: r_, i = a.split(':'); print(a, 'rim nearest to the skin %.1f mm at bind %s, corners inside %d of %d' % (*depth(r_, int(i)), low.sum()))
