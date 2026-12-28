"""inside.py role:frame ... : does the helmet really stand in the body? Winding number of the closed skin at every helmet corner (no nearest-point sign that can flip), and how deep"""
import sys; args = sys.argv[1:]; sys.argv = sys.argv[:1]
from posed import *
from scipy.spatial import cKDTree
d = dict(np.load(P / 'work/c/skin.npz')); q = d['f']; T = np.vstack([q[:, [0, 1, 2]], q[:, [2, 3, 0]]]); m = dict(np.load(P / 'work/c/M440.npz')); gp = m['parts'].astype(str); hm = np.isin(gp, ['Helmet', 'Horn', 'Horn base', 'Crest', 'Cross band']); body = d['hk'] < .5
def wn(x, v):
    a, b, c = (v[T[:, k]][None] - x[:, None] for k in range(3)); la, lb, lc = (np.linalg.norm(k, axis=2) for k in (a, b, c)); return 2 * np.arctan2(np.einsum('ijk,ijk->ij', a, np.cross(b, c)), la * lb * lc + (a * b).sum(2) * lc + (b * c).sum(2) * la + (c * a).sum(2) * lb).sum(1) / (4 * np.pi)
rest = None                                                                         # the hidden lining of the helmet lies in the skull at all times: corners inside in Standing do not count
for a in ['Standing:0'] + [q for q in args if q != 'Standing:0']:
    r_, i = a.split(':'); i = int(i); v = pose(d, r_, i); g = pose(m, r_, i)[hm]; D, k = cKDTree(v[body]).query(g); c = D < 90; w = np.zeros(len(g)); w[np.nonzero(c)[0]] = np.concatenate([wn(x, v) for x in np.array_split(g[c], max(1, c.sum() // 40))]); s = (np.abs(w) > .5) & (cKDTree(v[~body]).query(g)[0] > D); rest = s if rest is None else rest; print(a, 'in all', int(s.sum()), end='; new against Standing: '); s = s & ~rest if a != 'Standing:0' else s; s_ = np.where(s, D, 0); j = s_.argmax(); print(a, 'helmet corners in the body', int(s.sum()), 'deepest %.0f mm' % s_.max(), 'on', gp[hm][j], 'at', g[j].round())
