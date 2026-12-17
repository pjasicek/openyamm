#!/usr/bin/env python3
"""T -> R phase, lane B1: a UV-space view of one LOD0 piece in a paint (other texels dimmed to 15 %), cropped to the
piece's texels, to see what Meshy painted on it.
Usage: t2r_piece_uv_view.py <family> <image (2K, new layout)> <piece> <out png>"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import sparse
from scipy.sparse.csgraph import connected_components

CREATURES = Path(__file__).resolve().parents[2]
family, image, piece, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
P = CREATURES / f'rob_{family}_claude'
d = np.load(P / 'work' / 'lod0_before.npz', allow_pickle=True)
wt = d['weld'][d['tri']]
n = int(d['weld'].max()) + 1
rr = np.concatenate([wt[:, 0], wt[:, 1], wt[:, 2]])
cc = np.concatenate([wt[:, 1], wt[:, 2], wt[:, 0]])
_, lab = connected_components(sparse.coo_matrix((np.ones(len(rr)), (rr, cc)), shape=(n, n)), directed=False)
tl = lab[wt[:, 0]]
col = np.asarray(Image.open(image).convert('RGB'), np.float32)
S = col.shape[0]
tri_id = np.load(P / 'work' / f'raster{S}.npz')['tri_id']
m = np.zeros(tri_id.shape, bool)
cov = tri_id >= 0
m[cov] = tl[tri_id[cov]] == piece
ys, xs = np.nonzero(m)
y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
view = np.where(m[..., None], col, col * 0.15)[y0:y1, x0:x1]
Image.fromarray(view.astype(np.uint8)).save(out)
print('piece', piece, 'texels', int(m.sum()), 'crop', (x0, y0, x1, y1))
