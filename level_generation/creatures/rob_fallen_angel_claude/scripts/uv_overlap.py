"""Forearm fix: does the forearm tube share texels with other triangles (overlapping UVs)? Rasterises the LOD0 body's
triangles into a <size> UV grid by part (welded connected component) and reports, per tube, the texels also covered
by other parts and those parts' rest-position centres. Writes a PNG: tube texels white, shared ones red.
Usage: uv_overlap.py <body glb> <out png> [size 1024]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

G = Glb(sys.argv[1])
size = int(sys.argv[3]) if len(sys.argv) > 3 else 1024
doc = G.doc
node = next(n for n in doc['nodes'] if 'mesh' in n and 'skin' in n)
prim = doc['meshes'][node['mesh']]['primitives'][0]
P = G.accessor(prim['attributes']['POSITION']).astype(np.float64)
UV = G.accessor(prim['attributes']['TEXCOORD_0']).astype(np.float64)
T = G.accessor(prim['indices']).reshape(-1, 3)
key = np.round(P / 1e-4).astype(np.int64)
_, weld = np.unique(key, axis=0, return_inverse=True)
weld = weld.ravel()
TW = weld[T]
n = weld.max() + 1
rows = np.concatenate([TW[:, 0], TW[:, 1], TW[:, 2]])
cols = np.concatenate([TW[:, 1], TW[:, 2], TW[:, 0]])
_, comp = connected_components(coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(n, n)), directed=False)
tc = comp[TW[:, 0]]
owner = np.full((size, size), -1, np.int64)
count = np.zeros((size, size), np.int64)
layers = {}
for c in np.unique(tc):
    im = Image.new('L', (size, size), 0)
    dr = ImageDraw.Draw(im)
    for k in np.nonzero(tc == c)[0]:
        dr.polygon([(UV[v, 0] * size, UV[v, 1] * size) for v in T[k]], fill=255)
    m = np.asarray(im) > 0
    layers[c] = m
    count += m
for tube in (16, 122):
    m = layers[tube]
    shared = m & (count > 1)
    others = [(c, int((layers[c] & m).sum())) for c in layers if c != tube and (layers[c] & m).any()]
    print(f'TUBE part {tube}: {int(m.sum())} texels, shared {int(shared.sum())}; with parts {others}')
    for c, cnt in others:
        cen = P[np.unique(T[tc == c])].mean(0)
        print(f'   part {c}: {cnt} shared texels, centre {np.round(cen, 3).tolist()}, '
              f'{int((tc == c).sum())} triangles')
vis = np.zeros((size, size, 3), np.uint8)
vis[layers[16] | layers[122]] = 255
vis[(layers[16] | layers[122]) & (count > 1)] = (255, 0, 0)
Image.fromarray(vis).save(sys.argv[2])
print('OVERLAP MAP', sys.argv[2])
