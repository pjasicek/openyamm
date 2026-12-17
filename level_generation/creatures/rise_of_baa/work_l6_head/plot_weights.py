"""L6 head route probe: front / left / back / right plots of the given LOD0 pieces (dump piece ids, l6_head_shells.py
numbering), triangles coloured by the mean B_Head weight of their corners (blue 0 -> orange 1), depth sorted.
Usage: plot_weights.py <family> <out.png> <ymin> <piece> [<piece> ...]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import sparse
from scipy.sparse.csgraph import connected_components

C = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')
family, out, ymin = sys.argv[1], sys.argv[2], float(sys.argv[3])
pieces = [int(x) for x in sys.argv[4:]]
d = np.load(C / f'rob_{family}_claude' / 'work' / 'lod0_before.npz', allow_pickle=True)
tri, pos, weld = d['tri'], d['pos'], d['weld']
names = list(d['joint_names'])
hw = np.where(d['joints'] == names.index('B_Head'), d['weights'], 0).sum(1)
wt = weld[tri]
n = int(weld.max()) + 1
rows = np.concatenate([wt[:, 0], wt[:, 1], wt[:, 2]])
cols = np.concatenate([wt[:, 1], wt[:, 2], wt[:, 0]])
_, lab = connected_components(sparse.coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(n, n)), directed=False)
tl = lab[wt[:, 0]]
cen = pos[tri].mean(1)
sel = np.isin(tl, pieces) & (cen[:, 1] > ymin)
T0 = np.nonzero(sel)[0]
th = hw[tri].mean(1)
# view: (horizontal axis, depth axis, horizontal sign, depth sign) ; glTF +z is the front
views = (('front', 0, 2, 1, 1), ('left (+x)', 2, 0, -1, 1), ('back', 0, 2, -1, -1), ('right (-x)', 2, 0, 1, -1))
SZ = 560
sheet = Image.new('RGB', (SZ * 4, SZ), (40, 40, 40))
dr = ImageDraw.Draw(sheet)
lo, hi = pos[tri[T0]].reshape(-1, 3).min(0), pos[tri[T0]].reshape(-1, 3).max(0)
span = float((hi - lo).max()) * 1.08
mid = (lo + hi) / 2
for k, (label, h, dep, hs, ds) in enumerate(views):
    T = T0[np.argsort(ds * cen[T0, dep])]
    for t in T:
        q = pos[tri[t]]
        xs = (q[:, h] - mid[h]) * hs
        ys = q[:, 1] - mid[1]
        pts = [(k * SZ + SZ / 2 + x / span * SZ, SZ / 2 - y / span * SZ) for x, y in zip(xs, ys)]
        w = float(th[t])
        dr.polygon(pts, fill=(int(48 + 192 * w), int(112 + 48 * w), int(208 - 160 * w)), outline=(0, 0, 0))
    dr.text((k * SZ + 8, 8), f'{label} pieces {pieces} y>{ymin}', fill=(255, 255, 255))
sheet.save(out)
print('WROTE', out)
