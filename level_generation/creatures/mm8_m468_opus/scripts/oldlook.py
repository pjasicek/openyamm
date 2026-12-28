"""oldlook.py: the installed model, textured and clay: body in four views, head in four views (the accepted face)."""
from geo import *
from rast import portrait
d = np.load(P / 'work/old/old.npz'); V, F, UV, T = d['v'], d['f'], d['uv'], d['tex'] / 255.
def painter(V, F, UV, T):
    Tt = Tree(V, F); h, w = T.shape[:2]
    def f(p, i, c):
        a, b, q = (V[F[i, k]] for k in range(3)); e0, e1, e2 = b - a, q - a, p - a; d00, d01, d11, d20, d21 = (e0 * e0).sum(1), (e0 * e1).sum(1), (e1 * e1).sum(1), (e2 * e0).sum(1), (e2 * e1).sum(1); dn = d00 * d11 - d01 * d01 + 1e-20; v_, w_ = (d11 * d20 - d01 * d21) / dn, (d00 * d21 - d01 * d20) / dn; uv = UV[F[i, 0]] * (1 - v_ - w_)[:, None] + UV[F[i, 1]] * v_[:, None] + UV[F[i, 2]] * w_[:, None]; return T[np.clip((uv[:, 1] * h).astype(int), 0, h - 1), np.clip((uv[:, 0] * w).astype(int), 0, w - 1)]
    return f
if __name__ == '__main__':
    pt = painter(V, F, UV, T)
    sheet([view(V, F, (.62, .6, .57), a, 0, (0, 0, .85), 1.8, 1000, wh=.62, paint=p, ss=2) for p in (pt, None) for a in (0, 35, 90, 180)], 4, P / 'work/old/body.png')
    sheet([portrait(V, F, np.tile([.62, .6, .57], (len(F), 1)), a, 0, (0, -.03, 1.565), .32, 700, paint=p, bg=(.17, .18, .2)) for p in (pt, None) for a in (0, 38, 90, 180)], 4, P / 'work/old/head.png')
    hd = d['hw'][F].mean(1) > .9; print('head tris', hd.sum())
