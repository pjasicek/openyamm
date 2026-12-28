"""Paint of the pieces that came after the painting round. The rising branches of the jaw take the bone of the jaw's own sides (branch height runs along the jaw's length, branch width over its height), with calm normals and
their own shadow; eye(): the round red light of the eyes (work/maps/m270_eye_glow.png)."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def branch(pn, pos, nor, own, col, h, ao, nb, K):
    J = own & (pn == 'Jaw') & (np.abs(nor[..., 0]) > .55)
    for s, k in (('L', 1), ('R', -1)):
        m = pn == f'Jaw.ramus.{s}'; o = m & own; src = np.argwhere(J & (pos[..., 0] * k > .012)); q = pos[tuple(src.T)]; T = cKDTree(q[:, 1:]); y0, y1 = np.percentile(q[:, 1], [6, 94]); z0, z1 = np.percentile(q[:, 2], [12, 88]); a = pos[o]; lo, hi = a.min(0), a.max(0); u = (a[:, 2] - lo[2]) / (hi[2] - lo[2]); w = (a[:, 1] - lo[1]) / (hi[1] - lo[1]); i = src[T.query(np.c_[y1 + (y0 - y1) * u, z0 + (z1 - z0) * w])[1]]
        i = tuple(i.T); c, hh = col[i], h[i]; md = np.median(col[J], 0); lum = c.mean(1, keepdims=True); col[o] = c * np.clip(md.mean() / np.maximum(np.median(lum), .02), .8, 1.25) * (1 - .60 * ss(.05, .55, -nor[o][:, 0] * k))[:, None]; h[o] = hh;          # its inner side stays in the shadow of the mouth
        ao[o] = .93 - .42 * ss(.45, 1., u) - .18 * (1 - ss(0, .20, w)); nb[np.kron(o, np.ones((K, K), bool))] = [0, 0, 1]; print('jaw branch', s, 'texels', int(o.sum()), 'from', len(src))
def eye():
    n = 128; y, x = np.mgrid[0:n, 0:n]; r = np.hypot(x - 63.5, y - 63.5) / 63.5; X = [0, .22, .48, .78, .95, 1.5]; c = np.array([[255, 176, 96], [255, 104, 48], [246, 30, 14], [176, 6, 4], [70, 0, 0], [40, 0, 0]], float); Image.fromarray(np.stack([np.interp(r, X, c[:, j]) for j in range(3)], -1).round().astype('u1')).save(P / 'work/maps/m270_eye_glow.png')
if __name__ == '__main__': eye()
