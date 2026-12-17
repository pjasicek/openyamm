#!/usr/bin/env python3
"""T -> R phase, lane B1: debug aid: paint the texels of LOD0 pieces (or of triangles on one x side in a height band)
flat magenta in a paint image, to see in a render where they are. Writes <out>; the input is not changed.
Usage: t2r_piece_flag.py <family> <in png> <out png> (--piece N [N ...] | --side -1|1 --y lo hi)"""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import sparse
from scipy.sparse.csgraph import connected_components

CREATURES = Path(__file__).resolve().parents[2]
ap = argparse.ArgumentParser()
ap.add_argument('family')
ap.add_argument('inp')
ap.add_argument('out')
ap.add_argument('--piece', type=int, nargs='+')
ap.add_argument('--side', type=float)
ap.add_argument('--y', type=float, nargs=2)
a = ap.parse_args()
P = CREATURES / f'rob_{a.family}_claude'
d = np.load(P / 'work' / 'lod0_before.npz', allow_pickle=True)
xyz = np.load(P / 'work' / 'uv_rob1.npz')['xyz']
col = np.asarray(Image.open(a.inp).convert('RGB')).copy()
tri_id = np.load(P / 'work' / f'raster{col.shape[0]}.npz')['tri_id']
if a.piece:
    wt = d['weld'][d['tri']]
    n = int(d['weld'].max()) + 1
    rr = np.concatenate([wt[:, 0], wt[:, 1], wt[:, 2]])
    cc = np.concatenate([wt[:, 1], wt[:, 2], wt[:, 0]])
    _, lab = connected_components(sparse.coo_matrix((np.ones(len(rr)), (rr, cc)), shape=(n, n)), directed=False)
    sel = np.isin(lab[wt[:, 0]], a.piece)
else:
    cen = xyz.mean(1)
    sel = (np.sign(cen[:, 0]) == np.sign(a.side)) & (cen[:, 1] >= a.y[0]) & (cen[:, 1] <= a.y[1])
cov = tri_id >= 0
m = np.zeros(tri_id.shape, bool)
m[cov] = sel[tri_id[cov]]
col[m] = (255, 0, 255)
Image.fromarray(col).save(a.out)
print('flagged texels', int(m.sum()))
