"""uv_*.npz + base.npz -> work/t/mesh.npz, the frozen mesh of all paint steps"""
from base import *
b = dict(np.load(WD / 'base.npz')); UV = np.zeros((len(b['F']), 3, 2))
for w in ATL: d = np.load(WD / f'uv_{w}.npz'); UV[d['fid']] = d['uv']
np.savez(WD / 'mesh.npz', UV=UV, **b)
for w, s in ATL.items():
    k = b['atlas'] == w; t = b['V'][b['F'][k]]; a3 = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2; q = UV[k]; a2 = abs(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])) / 2; r = np.sqrt(a2 / np.maximum(a3, 1e-12)) * s; vis = b['seen'][k] > .02; o = np.argsort(r[vis]); c = np.cumsum(a3[vis][o]); med = r[vis][o][np.searchsorted(c, c[-1] / 2)]; fam = np.array([x.split('.')[0] for x in b['part'][k].astype(str)]); print(f'{w}: fill {a2.sum():.3f}, seen surface {a3[vis].sum():.2f} m2, median {med:.0f} px/m;', ', '.join(f'{x} {np.median(r[(fam == x) & vis]):.0f}' for x in np.unique(fam) if ((fam == x) & vis).any()))
