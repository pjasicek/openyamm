"""After body.py: the left hip, corrected in the STANDING pose and carried back into the bind pose. He stands with the left thigh bent and turned out, so a hip that is right in the bind pose
makes a shelf under the belt. Outline by height measured on the sprite (sa0, fc0, nd0) less the skirt's 18 mm. Writes work/c/skin.npz again; idempotent (skin that is inside already stays)."""
import sys; sys.argv = ['x']
from posed import *
import geo; from geo import c1, smooth, X
from scipy.sparse import coo_matrix
LIM = c1([(545, 330), (580, 280), (610, 262), (635, 248), (660, 230), (685, 209), (710, 189), (735, 176), (765, 184)]); SOFT = 10.
f = P / 'work/c/skin.npz'; d = dict(np.load(f)); p, r = clip('Standing', False); v = pose(d, 'Standing', 0); n = len(v); q = d['f']; i, j = q.ravel(), np.roll(q, 1, 1).ravel(); i, j = np.r_[i, j], np.r_[j, i]; M = coo_matrix((1 / np.bincount(i, minlength=n)[i], (i, j)), shape=(n, n)).tocsr()
on = (d['arm'] < .05) * smooth(545, 590, v[:, 1]) * smooth(772, 748, v[:, 1]) * smooth(60, 120, v[:, 0]); over = np.maximum(v[:, 0] - LIM(v[:, 1]) + SOFT, 0); dx = -on * (over - SOFT * (1 - np.exp(-over / SOFT)))
for _ in range(12): dx = .4 * dx + .6 * (M @ dx)
w = np.zeros((n, len(J))); np.add.at(w, (np.arange(n)[:, None], d['j']), d['w']); a = np.einsum("ij,jab->iab", w, r[0] @ fit.BINDR.transpose(0, 2, 1)); D = np.linalg.solve(a, (dx[:, None] * X)[:, :, None])[:, :, 0]
d['vb'] = d['vb'] + D
d['v'] = geo.to_neutral(d['vb'], d['j'], d['w']); np.savez(f, **d); print('left hip moved in by at most %.0f mm, %d points' % (-dx.min(), (dx < -.5).sum()))
