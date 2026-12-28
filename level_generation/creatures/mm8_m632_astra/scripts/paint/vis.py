"""Which triangles are ever seen, in any clip, from any side a player can stand on (also from below knee height and from above): work/uv2/vis.npy, share of the pictures in which a triangle shows, by its own area. vis.py"""
from mesh import *
from rast import view
U.mkdir(exist_ok=True); hit = np.zeros(len(f)); area = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1) / 2; RES = 820; n_ = 0
for c, T in lengths.items():
    for t in np.linspace(0, T, dict(Attack=16, Death=9, Dead=1, Standing=2, Fidget=7, Hit=5).get(c, 6), endpoint=c in ('Death', 'Attack')):
        m = pose(c, t); q = np.vstack([skin_pose(m), bow @ m['Crossbow'][:3, :3].T + m['Crossbow'][:3, 3]]) * M; lo, hi = q.min(0), q.max(0); at = (lo + hi) / 2; size = max(np.linalg.norm((hi - lo)[:2]), hi[2] - lo[2]) * 1.02
        for el, k in ((0, 8), (25, 8), (-20, 8), (60, 4), (85, 1)):
            for a in range(k):
                i = view(q, f, (1, 1, 1), a * 360 / k + (22 if el else 0), el, at, size, RES, ss=1, buffers=True)[1].ravel(); i = i[i >= 0]; hit += np.bincount(i, minlength=len(f)) * (size / RES) ** 2 / area; n_ += 1
    print(c, 'never seen so far', int((hit == 0).sum()), flush=True)
hit /= n_; np.save(U / 'vis.npy', hit); w = hit < .004
for s in ('Head', 'Body', 'Bow'):
    k = SET == s; print(s, 'area', round(area[k].sum(), 3), 'never seen', round(area[k & (hit == 0)].sum(), 3), 'hardly seen', round(area[k & w].sum(), 3))
for x in dict.fromkeys(name): k = name == x; print(f'{x:11s} area {area[k].sum():.4f} hidden {area[k & w].sum() / area[k].sum():.2f}')
