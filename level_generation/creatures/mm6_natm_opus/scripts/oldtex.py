"""The installed head with its own texture, for pictures beside the new one: paint() for rast.portrait. oldtex.py: work/tmp/oldhead.png, the mouth and eyes close."""
import sys
from geo import *
from headfit import old_frame
o = np.load(P / 'work/old/old.npz'); OV, OF, UV, TEX = old_frame(o['v']), tri(o['f']), o['uv'], o['tex'].astype(float) / (255. if o['tex'].max() > 1 else 1.)
def paint(p, i, c):
    a, b, d = (OV[OF[i][:, k]] for k in range(3)); u, w, q = b - a, d - a, p - a; uu, ww, uw, qu, qw = ((x * y).sum(1) for x, y in ((u, u), (w, w), (u, w), (q, u), (q, w))); D_ = uu * ww - uw * uw + 1e-20; s, t = (ww * qu - uw * qw) / D_, (uu * qw - uw * qu) / D_; uv = UV[OF[i][:, 0]] * (1 - s - t)[:, None] + UV[OF[i][:, 1]] * s[:, None] + UV[OF[i][:, 2]] * t[:, None]; H, W = TEX.shape[:2]
    return np.clip(TEX[(np.clip(uv[:, 1], 0, .9999) * H).astype(int), (np.clip(uv[:, 0], 0, .9999) * W).astype(int), :3] * GAIN, 0, 1)
GAIN = .85                                                    # about the brightness of the preview colours beside it
if __name__ == '__main__':
    from rast import portrait
    from PIL import Image
    from paint import paint as NEW
    L = Mesh.load(P / 'work/low.npz'); H = Mesh.load(P / 'work/skin.npz'); g = np.ones((len(OF), 3)) * .6; rows = []; K = ('Skin', 'Eye.L', 'Eye.R')
    def new(M): V, F, C = M.tris(K); return V, F, C, NEW(np.concatenate([np.full(len(tri(M.p[n][1])), n) for n in K]))
    A = ((0, 0, (0, 0, 1.55), .24), (35, 0, (0, 0, 1.55), .24), (0, 0, (0, 0, 1.522), .09), (0, 0, (0, 0, 1.583), .11), (20, 35, (0, 0, 1.55), .22), (90, 0, (0, -.09, 1.55), .20)); cl = lambda q: (q[0], q[1], np.ones((len(q[1]), 3)) * .6, None)
    for v, f, c, pn in ((OV, OF, g, paint), new(L), (OV, OF, g, None), cl(new(H)), cl(new(L))): rows.append(np.concatenate([portrait(v, f, c, a, e, at, s, 480, paint=pn) for a, e, at, s in A], 1))
    Image.fromarray((np.concatenate(rows) * 255).astype('u1')).save(P / 'work/tmp/oldhead.png')
