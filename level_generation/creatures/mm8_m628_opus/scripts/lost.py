"""lost.py: what the left-out faces cost: every view drawn once with all faces and once without the hidden ones (front sides only, as the game), pixels that differ, per part. 2 mm per pixel. Picture of the worst places: work/tmp/lost.png"""
from pathlib import Path
import sys
import numpy as np
from PIL import Image
P = Path(__file__).resolve().parents[1]; z = np.load(P / 'work/final_all.npz', allow_pickle=True); g = np.load(P / 'work/final.npz', allow_pickle=True); h = np.load(P / 'work/hidden.npz')['hide']; d = np.load(P / 'work/film_final.npz'); F = z['f']; pn = np.array(list(map(str, z['parts'])))[z['part']]
F2 = d['f']; S = .002; assert len(F2) == (~h).sum() and (F2 == F[~h]).all(), 'film_final.npz must be the one with the faces left out'
def draw(v, f, az, el):
    a, e = np.radians(az), np.radians(el); D = np.array([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)]); r = np.array([np.cos(a), np.sin(a), 0]); u = np.cross(D, r); q = np.c_[v @ r, -(v @ u)] / S; o = q.min(0) - 2; W, H = (q.max(0) - o + 3).astype(int); q = q - o; z_ = v @ D; Z = np.full((H, W), -9.); I = np.full((H, W), -1)
    for i in np.flatnonzero(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]) @ D > 0):
        t = q[f[i]]; lo = np.maximum(np.floor(t.min(0)).astype(int), 0); hi = np.minimum(np.ceil(t.max(0)).astype(int) + 1, [W, H]); dd = (t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (t[1, 1] - t[0, 1])
        if abs(dd) < 1e-9: continue
        y, x = np.mgrid[lo[1]:hi[1], lo[0]:hi[0]] + .5; b = ((x - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (y - t[0, 1])) / dd; c = ((t[1, 0] - t[0, 0]) * (y - t[0, 1]) - (x - t[0, 0]) * (t[1, 1] - t[0, 1])) / dd; m = (b >= 0) & (c >= 0) & (b + c <= 1); zz = z_[f[i, 0]] * (1 - b - c) + z_[f[i, 1]] * b + z_[f[i, 2]] * c
        A = Z[lo[1]:hi[1], lo[0]:hi[0]]; J = I[lo[1]:hi[1], lo[0]:hi[0]]; m &= zz > A; A[m] = zz[m]; J[m] = i
    return I
keep = np.flatnonzero(~h); tot = {}; worst = []
for c, f in (('Standing', 0), ('Walk', 9), ('Run', 14), ('Attack', 9), ('Attack', 25), ('Hit', 8), ('Death', 42)):
    v = d[c + '|v'][f].astype(float); n = 0
    for az, el in ((0, 0), (-45, 10), (-90, 0), (-135, 10), (180, 5), (90, 0), (45, 10), (0, -25), (180, 35)):
        A = draw(v, F, az, el); m = (A >= 0) & h[np.maximum(A, 0)]; k = int(m.sum()); n += k; worst.append((k, c, f, az, el))
        for x in pn[A[m]]: tot[x] = tot.get(x, 0) + 1
    print(c, f, 'pixels lost in 9 views', n)
print(dict(sorted(tot.items(), key=lambda x: -x[1])[:14])); print(sorted(worst)[::-1][:5])
