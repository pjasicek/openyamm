"""Forearm fix: the connected parts (vertices welded by position, 0.1 mm) of a GLB's LOD0 body primitive that lie on
one arm's forearm, with their t range (fraction of elbow -> hand), radius range, open boundary edges and the boundary
loops' t and radius. Tells a separate bracer shell from the arm's own surface.
Usage: arm_parts.py <glb> [--side R]"""
import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402
from forearm_probe import kind_of, side_of  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('glb')
ap.add_argument('--side', default='R')
a = ap.parse_args()
G = Glb(a.glb)
doc = G.doc
names = [n.get('name', '') for n in doc['nodes']]
skin = doc['skins'][0]
jn = [names[j] for j in skin['joints']]
ibm = G.accessor(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
bind = {jn[k]: np.linalg.inv(ibm[k])[:3, 3] for k in range(len(jn))}
node = next(n for n in doc['nodes'] if 'mesh' in n and 'skin' in n)
prim = doc['meshes'][node['mesh']]['primitives'][0]
P = G.accessor(prim['attributes']['POSITION']).astype(np.float64)
J = G.accessor(prim['attributes']['JOINTS_0'])
W = G.accessor(prim['attributes']['WEIGHTS_0'])
T = G.accessor(prim['indices']).reshape(-1, 3)
key = np.round(P / 1e-4).astype(np.int64)
_, weld = np.unique(key, axis=0, return_inverse=True)
weld = weld.ravel()
TW = weld[T]
nv = weld.max() + 1
rows = np.concatenate([TW[:, 0], TW[:, 1], TW[:, 2]])
cols = np.concatenate([TW[:, 1], TW[:, 2], TW[:, 0]])
ncomp, comp = connected_components(coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(nv, nv)), directed=False)
side = a.side
fa = sorted([n for n in jn if side_of(n) == side and kind_of(n) == 'forearm'], key=len)[0]
hand = sorted([n for n in jn if side_of(n) == side and kind_of(n) == 'hand'], key=len)[0]
e, w = bind[fa], bind[hand]
L = np.linalg.norm(w - e)
ax = (w - e) / L
d = P - e
t = d @ ax / L
r = np.linalg.norm(d - np.outer(d @ ax, ax), axis=1) * 100
chain = [jn.index(n) for n in jn if side_of(n) == side and re.search(r'arm|hand|finger|thumb', n, re.I)]
armw = (W * np.isin(J, chain)).sum(1)
on = (armw > 0.5) & (t > -0.2) & (t < 1.2) & (r < 10)
vcomp = comp[weld]
# boundary edges (welded): edges used by one triangle only
ecount = defaultdict(int)
for tri in TW:
    for i in range(3):
        u, v = tri[i], tri[(i + 1) % 3]
        ecount[(min(u, v), max(u, v))] += 1
bverts = set()
for (u, v), c in ecount.items():
    if c == 1:
        bverts.add(u)
        bverts.add(v)
rep = np.zeros(nv, int)
rep[weld] = np.arange(len(P))
isb = np.zeros(nv, bool)
isb[list(bverts)] = True
print(f'{side} {fa} -> {hand} L {L:.3f}; components on the forearm:')
for c in np.unique(vcomp[on]):
    m = on & (vcomp == c)
    whole = vcomp == c
    wv = np.unique(weld[whole])
    bw = wv[isb[wv]]
    bi = rep[bw]
    print(f'  comp {c}: {m.sum()} verts here of {whole.sum()} total; t {t[m].min():+.2f}..{t[m].max():+.2f}, '
          f'r {r[m].min():.2f}..{r[m].max():.2f} cm; boundary welded verts {len(bw)}')
    if len(bi):
        sel = bi[(t[bi] > -0.2) & (t[bi] < 1.2) & (r[bi] < 10)]
        for s in np.unique(np.round(t[sel], 1)):
            q = sel[np.round(t[sel], 1) == s]
            print(f'     boundary near t {s:+.1f}: {len(q)} verts, r {r[q].min():.2f}..{r[q].max():.2f}')
