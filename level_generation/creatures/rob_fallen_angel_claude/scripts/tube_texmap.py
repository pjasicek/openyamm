"""Forearm fix: texel map of the forearm parts on the LOD0 body (prim 0) of a GLB: per texel of a <size> map the rest
position, the part (0 none, 1 tube R, 2 tube L, 3 inner R (upper arm end, hand), 4 inner L, 5 other arm-chain parts),
t along that arm's forearm axis and the distance (cm) to the tube's open boundary. Saved as an npz; also an overlay
PNG on the given base colour and a crop of each tube's UV box. Parts found as in tube_flush.py.
Usage: tube_texmap.py <glb> <basecolor png> <out npz> <overlay png>"""
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402
from forearm_probe import kind_of, side_of  # noqa: E402

glb, bcp, outp, ovp = sys.argv[1:5]
G = Glb(glb)
doc = G.doc
names = [n.get('name', '') for n in doc['nodes']]
skin = doc['skins'][0]
jn = [names[j] for j in skin['joints']]
ibm = G.accessor(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
bind = {jn[k]: np.linalg.inv(ibm[k])[:3, 3] for k in range(len(jn))}
node = next(n for n in doc['nodes'] if 'mesh' in n and 'skin' in n)
prim = doc['meshes'][node['mesh']]['primitives'][0]
P = G.accessor(prim['attributes']['POSITION']).astype(np.float64)
UV = G.accessor(prim['attributes']['TEXCOORD_0']).astype(np.float64)
J = G.accessor(prim['attributes']['JOINTS_0'])
W = G.accessor(prim['attributes']['WEIGHTS_0'])
T = G.accessor(prim['indices']).reshape(-1, 3)
img = np.asarray(Image.open(bcp).convert('RGB'))
size = img.shape[0]
key = np.round(P / 1e-4).astype(np.int64)
_, weld = np.unique(key, axis=0, return_inverse=True)
weld = weld.ravel()
TW = weld[T]
nv = weld.max() + 1
rows = np.concatenate([TW[:, 0], TW[:, 1], TW[:, 2]])
cols = np.concatenate([TW[:, 1], TW[:, 2], TW[:, 0]])
_, comp = connected_components(coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(nv, nv)), directed=False)
vcomp = comp[weld]
tcomp = vcomp[T[:, 0]]
tri_part = np.zeros(len(T), np.uint8)
tri_side = np.full(len(T), -1)
axes = {}
boundary_pts = {}
ecount = defaultdict(int)
for tri in TW:
    for i in range(3):
        u, v = tri[i], tri[(i + 1) % 3]
        ecount[(min(u, v), max(u, v))] += 1
rep = np.zeros(nv, int)
rep[weld] = np.arange(len(P))
for si, side in enumerate(('R', 'L')):
    fa = sorted([n for n in jn if side_of(n) == side and kind_of(n) == 'forearm'], key=len)[0]
    hand = sorted([n for n in jn if side_of(n) == side and kind_of(n) == 'hand'], key=len)[0]
    e, w = bind[fa], bind[hand]
    L = np.linalg.norm(w - e)
    ax = (w - e) / L
    axes[side] = (e, ax, L)
    chain = [jn.index(n) for n in jn if side_of(n) == side and re.search(r'arm|hand|finger|thumb', n, re.I)]
    armw = (W * np.isin(J, chain)).sum(1)
    d = P - e
    t = d @ ax / L
    r = np.linalg.norm(d - np.outer(d @ ax, ax), axis=1)
    near = (armw > 0.5) & (t > -0.2) & (t < 1.3) & (r < 0.10)
    tube, best = None, 0
    for c in np.unique(vcomp[near]):
        allc = vcomp == c
        here = allc & near
        if here.sum() / allc.sum() > 0.9 and t[here].min() < 0.15 and t[here].max() > 0.9 and here.sum() > best:
            tube, best = c, here.sum()
    armtri = (armw[T] > 0.5).all(1)
    tri_part[armtri] = 5
    tri_side[armtri] = si
    inner_c = [c for c in np.unique(vcomp[near]) if c != tube]
    tri_part[armtri & np.isin(tcomp, inner_c)] = 3 + si
    tri_part[tcomp == tube] = 1 + si
    tri_side[tcomp == tube] = si
    bv = sorted({x for (u, v), c in ecount.items() if c == 1 and comp[u] == tube for x in (u, v)})
    boundary_pts[side] = rep[bv]
pos = np.full((size, size, 3), np.nan, np.float32)
part = np.zeros((size, size), np.uint8)
px = UV * size - 0.5
for k in np.nonzero(tri_part > 0)[0]:
    tt = T[k]
    a, b, c = px[tt]
    x0, x1 = int(np.floor(min(a[0], b[0], c[0]))), int(np.ceil(max(a[0], b[0], c[0])))
    y0, y1 = int(np.floor(min(a[1], b[1], c[1]))), int(np.ceil(max(a[1], b[1], c[1])))
    x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, size - 1), min(y1, size - 1)
    if x1 < x0 or y1 < y0:
        continue
    xs, ys = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
    dd = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
    if abs(dd) < 1e-12:
        continue
    l0 = ((b[1] - c[1]) * (xs - c[0]) + (c[0] - b[0]) * (ys - c[1])) / dd
    l1 = ((c[1] - a[1]) * (xs - c[0]) + (a[0] - c[0]) * (ys - c[1])) / dd
    l2 = 1 - l0 - l1
    m = (l0 >= -0.02) & (l1 >= -0.02) & (l2 >= -0.02)
    pos[ys[m], xs[m]] = l0[m, None] * P[tt[0]] + l1[m, None] * P[tt[1]] + l2[m, None] * P[tt[2]]
    part[ys[m], xs[m]] = tri_part[k]
tmap = np.full((size, size), np.nan, np.float32)
bdist = np.full((size, size), np.nan, np.float32)
for si, side in enumerate(('R', 'L')):
    e, ax, L = axes[side]
    m = np.isin(part, [1 + si, 3 + si, 5]) & np.isfinite(pos[..., 0])
    sel = m & (((pos - e) @ ax) / L > -0.6) & (((pos - e) @ ax) / L < 1.6)
    if side == 'R':
        sel &= pos[..., 0] < 0
    else:
        sel &= pos[..., 0] > 0
    tmap[sel] = ((pos[sel] - e) @ ax) / L
    tsel = part == 1 + si
    dist, _ = cKDTree(P[boundary_pts[side]]).query(pos[tsel])
    bdist[tsel] = dist * 100
np.savez_compressed(outp, pos=pos, part=part, t=tmap, bdist=bdist)
ov = (img * 0.35).astype(np.uint8)
colours = {1: (255, 160, 40), 2: (255, 220, 60), 3: (60, 160, 255), 4: (60, 220, 255), 5: (120, 255, 120)}
for k, c in colours.items():
    ov[part == k] = c
Image.fromarray(ov).save(ovp)
for k in (1, 2):
    ys, xs = np.nonzero(part == k)
    if len(ys):
        y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
        Image.fromarray(img[max(y0 - 8, 0):y1 + 8, max(x0 - 8, 0):x1 + 8]).save(ovp.replace('.png', f'_tube{k}.png'))
        print('TUBE', k, 'uv box px', x0, y0, x1, y1, 'texels', len(ys))
print('TEXMAP', outp, {k: int((part == k).sum()) for k in range(1, 6)})
