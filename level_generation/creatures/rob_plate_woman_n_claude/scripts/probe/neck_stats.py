"""Part 1 faces around tier C's neck: thinness (min altitude / longest edge), height, distance from the neck axis, and
whether the helm (part 21) covers them radially. Args: <npz> [z0 z1]"""
import sys
import numpy as np

d = np.load(sys.argv[1]); co, tri, lab = d['co'], d['tri'], d['lab']
z0, z1 = (float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 3 else (0.66, 0.9)
fl = lab[tri[:, 0]]
P = co[tri]; cen = P.mean(1)
e = np.linalg.norm(P[:, [1, 2, 0]] - P, axis=2)
area = 0.5 * np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1)
alt = 2 * area / e.max(1)
axis = np.array([0.0, 0.07])
hz = co[np.unique(tri[fl == 21])]
print('helm z range', hz[:, 2].min().round(3), hz[:, 2].max().round(3))
for zz in np.arange(0.70, 0.86, 0.01):
    band = hz[np.abs(hz[:, 2] - zz) < 0.005]
    bb = co[np.unique(tri[fl == 1])]; bb = bb[np.abs(bb[:, 2] - zz) < 0.005]
    r = lambda q: np.linalg.norm(q[:, :2] - axis, axis=1) if len(q) else np.array([np.nan])
    print(f'z {zz:.2f}: helm n {len(band):3d} r {np.nanmedian(r(band)):.3f} max {np.nanmax(r(band)):.3f} | body n {len(bb):3d}'
          f' r {np.nanmedian(r(bb)):.3f} max {np.nanmax(r(bb)):.3f}')
m = (fl == 1) & (cen[:, 2] > z0) & (cen[:, 2] < z1)
idx = np.where(m)[0]
thin = idx[(alt[idx] / e[idx].max(1)) < 0.12]
print('part1 faces in band', len(idx), 'thin (<0.12)', len(thin))
for i in thin[np.argsort(-cen[thin, 2])][:40]:
    rr = np.linalg.norm(cen[i, :2] - axis)
    print(i, 'z', cen[i, 2].round(3), 'r', rr.round(3), 'y', cen[i, 1].round(3), 'long', e[i].max().round(3),
          'alt', alt[i].round(4))
