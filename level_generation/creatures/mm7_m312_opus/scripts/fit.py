"""Step 1c: the skin under the clothes is pulled inside them (its displacement fades out over the open neckline): work/skin2.npz; 'hidden' marks what the clothes cover."""
import parts as p
from geo import *
def covered(v, m=0.):
    x, y, z = v.T; c = np.clip(x, -p.XN, p.XN); fr = y < -.03; e = np.where(fr, p.nz(c), p.bz(c)); return ((z < e - m) | (np.abs(x) > p.XN + m)) & (z < 1.345 - np.where(np.abs(x) < .125, m, 0))
if __name__ == '__main__':
    M = Mesh.load(P / 'work/skin.npz'); v, f, c = M.p['Skin']; low = v[:, 2] < 1.36; cov = covered(v) & low; d, _, q, _, n = p.HT.near(v); s = np.where(((v - q) * n).sum(1) < 0, -d, d); g = np.where(cov, np.minimum(-.0065 - s, 0), 0)[:, None] * n
    free = low & ~cov; ed = edges(f); k = np.maximum(np.bincount(ed.ravel(), minlength=len(v)), 1)[:, None]
    for _ in range(400): a = np.zeros_like(g); np.add.at(a, ed[:, 0], g[ed[:, 1]]); np.add.at(a, ed[:, 1], g[ed[:, 0]]); g[free] = (a / k)[free]
    v = v + g; print('pulled in mm max', (np.linalg.norm(g, axis=1).max() * 1000).round(1), 'open', (np.linalg.norm(g[free], axis=1).max() * 1000).round(1)); M.p['Skin'] = (v, f, c); M.save(P / 'work/skin2.npz')
