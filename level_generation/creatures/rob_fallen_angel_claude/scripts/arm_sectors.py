"""Forearm fix: radius table (cm) per t station x angular sector for the forearm tube component and for the other
components inside it (upper arm end, hand), rest pose. Columns: 8 sectors (0 = +ref direction, counter-clockwise).
Usage: arm_sectors.py <glb> <side> <tube component id> [<other component id> ...]"""
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402
from forearm_probe import kind_of, side_of  # noqa: E402

path, side = sys.argv[1], sys.argv[2]
comps = [int(c) for c in sys.argv[3:]]
G = Glb(path)
doc = G.doc
names = [n.get('name', '') for n in doc['nodes']]
skin = doc['skins'][0]
jn = [names[j] for j in skin['joints']]
ibm = G.accessor(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
bind = {jn[k]: np.linalg.inv(ibm[k])[:3, 3] for k in range(len(jn))}
node = next(n for n in doc['nodes'] if 'mesh' in n and 'skin' in n)
prim = doc['meshes'][node['mesh']]['primitives'][0]
P = G.accessor(prim['attributes']['POSITION']).astype(np.float64)
T = G.accessor(prim['indices']).reshape(-1, 3)
key = np.round(P / 1e-4).astype(np.int64)
_, weld = np.unique(key, axis=0, return_inverse=True)
weld = weld.ravel()
TW = weld[T]
nv = weld.max() + 1
rows = np.concatenate([TW[:, 0], TW[:, 1], TW[:, 2]])
cols = np.concatenate([TW[:, 1], TW[:, 2], TW[:, 0]])
_, comp = connected_components(coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(nv, nv)), directed=False)
vc = comp[weld]
fa = sorted([n for n in jn if side_of(n) == side and kind_of(n) == 'forearm'], key=len)[0]
hand = sorted([n for n in jn if side_of(n) == side and kind_of(n) == 'hand'], key=len)[0]
e, w = bind[fa], bind[hand]
L = np.linalg.norm(w - e)
ax = (w - e) / L
ref = np.cross(ax, [0.0, 0.0, 1.0])
ref /= np.linalg.norm(ref)
ref2 = np.cross(ax, ref)
d = P - e
al = d @ ax
t = al / L
rv = d - np.outer(al, ax)
r = np.linalg.norm(rv, axis=1) * 100
ang = np.arctan2(rv @ ref2, rv @ ref)
sec = ((ang + np.pi) / (2 * np.pi) * 8).astype(int) % 8
print('ref dir (world)', np.round(ref, 2), 'ref2', np.round(ref2, 2))
for c in comps:
    print('component', c)
    for s in np.arange(-0.2, 1.25, 0.05):
        m = (vc == c) & (t >= s) & (t < s + 0.05) & (r < 12)
        if not m.any():
            continue
        row = []
        for k in range(8):
            q = m & (sec == k)
            row.append(f'{r[q].max():5.2f}' if q.any() else '   - ')
        print(f'  t {s:+.2f} n {m.sum():3d} | ' + ' '.join(row))
