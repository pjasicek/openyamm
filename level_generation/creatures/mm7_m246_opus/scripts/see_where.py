"""Where the remaining holes lie on the rest mesh: clusters per part, and front-face-only pictures of the worst views (review/see_<n>.png)."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0]); from geo import *
from PIL import Image
c = np.load(P / 'work/clips.npz'); tw = np.load(P / 'work/lining.npz')['tri'] if (P / 'work/lining.npz').exists() and 'bare' not in sys.argv else np.zeros(0, int)
F = np.concatenate([T, T[tw][:, ::-1]]); src = np.r_[np.arange(len(T)), tw]; pf = PF[src]; H = np.zeros(len(F)); S = 330; size = 2.6; V_ = []
def zb_(X, F_, ids, r, u, d, at, S=S, size=size):
    q = X - at; s = F32(np.c_[S / 2 + q @ r * S / size, S / 2 - q @ u * S / size, -(q @ d)]); img = np.zeros((S, S, 3), 'f4'); zb = np.full((S, S), 1e9, 'f4'); L.raster(s, F32(np.zeros_like(X)), I32(F_), F32(np.c_[ids & 255, ids >> 8, ids * 0] / .30), len(F_), img, zb, S, S); return zb, np.rint(img[..., 0]).astype(int) + 256 * np.rint(img[..., 1]).astype(int)
for k in ('Standing', 'Hit', 'Dead', 'Sprint', 'Attack', 'Walking'):
    for f in np.unique(np.linspace(0, len(c[k + '|R']) - 1, 4).round().astype(int))[:3]:
        b, s = skin(c[k + '|R'][f], c[k + '|p'][f]); fn = np.cross(b[F[:, 1]] - b[F[:, 0]], b[F[:, 2]] - b[F[:, 0]]); at = (b.min(0) + b.max(0)) / 2
        for az in range(0, 360, 45):
            for el in (-25, 15, 50):
                z, e = np.radians(az), np.radians(el); d = np.array([np.sin(z) * np.cos(e), -np.cos(z) * np.cos(e), np.sin(e)]); r = np.array([np.cos(z), np.sin(z), 0]); u = np.cross(r, d); u = u if u[2] >= 0 else -u; fr = fn @ d > 0; ids = np.arange(len(F)); zf, _ = zb_(b, F[fr], ids[fr], r, u, d, at); zb, ib = zb_(b, F[~fr], ids[~fr], r, u, d, at); h = (zb < 1e8) & (zb < zf - .025); np.add.at(H, ib[h], 1)
cen = V[F].mean(1)
for a in sorted(set(pf), key=lambda a: -H[pf == a].sum())[:9]:
    m = (pf == a) & (H > 0); o = np.argsort(-H * m)[:400]; o = o[(H * m)[o] > 0]; left = set(o.tolist()); print(a, int(H[m].sum())); n = 0
    for i in o:
        if i in left and n < 6: near = [j for j in left if np.linalg.norm(cen[j] - cen[i]) < .06]; left -= set(near); print('    at', cen[i].round(3), 'hits', int(H[near].sum()), 'faces', len(near)); n += 1
