"""Openings as the game shows them (front faces only), on the bare mesh and clips before there is a GLB; same rule as see_through.py: a back
face seen first with no front face within 25 mm behind it is a hole. see.py [clip ...]: 14 directions, 4 frames per clip, 7 mm grid.
line=<n>: writes work/lining.npz, the triangles whose back is seen in at least n pixels (more views); they get a reversed twin with the same
UVs, so an opening shows the inside of the cloth or plate. Without line= the twins are taken into account."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0]); from geo import *
from PIL import Image
c = np.load(P / 'work/clips.npz'); A = [a for a in sys.argv[1:] if '=' not in a]; K = dict(a.split('=') for a in sys.argv[1:] if '=' in a); clips = A or sorted({k.split('|')[0] for k in c.files}); G = [(r, e) for e in (-25, 15) for r in range(0, 360, 60)] + [(0, -60), (0, 60)]; tot, wh, views, rays = {}, {}, [], 0; S = 330; size = 2.6; LINE = int(K.get('line', 0)); T0 = T; LF = P / 'work/lining.npz'; seen = np.zeros(len(T), int)
if LINE: G = [(r, e) for e in (-30, 10, 45) for r in range(0, 360, 40)] + [(0, -65), (90, -65), (0, 70)]
elif LF.exists(): tw = np.load(LF)['tri']; T = np.concatenate([T, T[tw][:, ::-1]]); PF = np.concatenate([PF, PF[tw]])
def zbuf(X, F, r, u, d, at):
    q = X - at; s = F32(np.c_[S / 2 + q @ r * S / size, S / 2 - q @ u * S / size, -(q @ d)]); img = np.zeros((S, S, 3), 'f4'); zb = np.full((S, S), 1e9, 'f4'); ids = np.arange(len(F)); lo, hi = ids & 255, ids >> 8; L.raster(s, F32(np.zeros_like(X)), I32(F), F32(np.c_[lo, hi, ids * 0] / .30), len(F), img, zb, S, S); return zb, np.rint(img[..., 0]).astype(int) + 256 * np.rint(img[..., 1]).astype(int)
for k in clips:
    R, p = c[k + '|R'], c[k + '|p']
    for f in np.unique(np.linspace(0, len(R) - 1, 10 if LINE else 5).round().astype(int))[:9 if LINE else 4]:
        b, s = skin(R[f], p[f]); fn = np.cross(b[T[:, 1]] - b[T[:, 0]], b[T[:, 2]] - b[T[:, 0]]); at = (b.min(0) + b.max(0)) / 2
        for az, el in G:
            z, e = np.radians(az), np.radians(el); d = np.array([np.sin(z) * np.cos(e), -np.cos(z) * np.cos(e), np.sin(e)]); r = np.array([np.cos(z), np.sin(z), 0]); u = np.cross(r, d); u = u if u[2] >= 0 else -u; fr = fn @ d > 0; zf, _ = zbuf(b, T[fr], r, u, d, at); zb, ib = zbuf(b, T[~fr], r, u, d, at); hole = (zb < 1e8) & (zb < zf - .025) & (zf - zb > .025); hole &= zb < zf; rays += int((np.minimum(zf, zb) < 1e8).sum()); n = int(hole.sum())
            if n:
                if LINE: np.add.at(seen, np.flatnonzero(~fr)[ib[hole]], 1)
                nm, ct = np.unique(PF[~fr][ib[hole]], return_counts=True); views.append((n, k, f, az, el))
                for a, q in zip(nm, ct): tot[a] = tot.get(a, 0) + int(q); w = wh.setdefault(a, {}); w[k] = w.get(k, 0) + int(q)
print('SEE pixels', rays, 'holes', sum(tot.values()), f'({100 * sum(tot.values()) / rays:.3f} %)'); [print(f'   {a:18s} {n:6d}', dict(sorted(wh[a].items(), key=lambda x: -x[1])[:4])) for a, n in sorted(tot.items(), key=lambda x: -x[1])]
print('worst views', sorted(views, reverse=True)[:6])

if LINE:                                                   # no single gaps in a lining
    soft = np.isin(PF, ['Vest', 'Hair', 'Belt', 'Sleeve']) | np.char.startswith(PF, 'Trim'); on = seen >= np.where(soft, LINE * .5, LINE)
    k = np.round(V * 1e5).astype(np.int64); _, vi = np.unique(k, axis=0, return_inverse=True); tv = vi.ravel()[T]; E = {}
    for i, t in enumerate(tv): [E.setdefault((PF[i], *sorted((int(t[a]), int(t[a - 1])))), []).append(i) for a in range(3)]
    for _ in range(3):
        nb = np.zeros(len(T), int)
        for l in E.values():
            for i in l: nb[i] += any(on[j] for j in l if j != i)
        on |= nb >= 2
    tw = np.flatnonzero(on); np.savez(LF, tri=tw, n=len(T)); q, n = np.unique(PF[tw], return_counts=True); print('LINING', len(tw), 'twins', dict(zip(q.tolist(), n.tolist())))
