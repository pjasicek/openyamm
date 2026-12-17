#!/usr/bin/env python3
"""Lane B3: the LOD0 piece (welded connected component) of every layout triangle, numbered as t2r_piece_colour.py and
t2r_piece_plot.py number them, written to work/pieces.npz (key "piece", one int per triangle of work/lod0_before.npz,
the layout's triangle order) for b3_regions.py's "tri" selector.
Usage: b3_pieces.py <family> [<dump npz> <layout npz> <out npz>]   (project-relative; default work/lod0_before.npz,
       work/uv_rob1.npz, work/pieces.npz)"""
import sys
from pathlib import Path

import numpy as np
from scipy import sparse
from scipy.sparse.csgraph import connected_components

CREATURES = Path(__file__).resolve().parents[2]
P = CREATURES / f'rob_{sys.argv[1]}_claude'
dump, lay, out = sys.argv[2:5] if len(sys.argv) > 4 else ('work/lod0_before.npz', 'work/uv_rob1.npz', 'work/pieces.npz')
d = np.load(P / dump, allow_pickle=True)
tri, pos = d['tri'], d['pos']
weld = d['weld'] if 'weld' in d.files else np.arange(len(pos))
wt = weld[tri]
n = int(weld.max()) + 1
rows = np.concatenate([wt[:, 0], wt[:, 1], wt[:, 2]])
cols = np.concatenate([wt[:, 1], wt[:, 2], wt[:, 0]])
_, lab = connected_components(sparse.coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(n, n)), directed=False)
piece = lab[wt[:, 0]]
assert (np.load(P / lay)['tri'] == tri).all(), 'layout triangles differ from the dump'
np.savez_compressed(P / out, piece=piece)
print('WROTE', P / out, len(piece), 'triangles', int(piece.max()) + 1, 'pieces')
