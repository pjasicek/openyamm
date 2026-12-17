#!/usr/bin/env python3
"""Lane B3: per LOD0 piece of a layout (b3_pieces.py output): triangle count, bind-pose bounds and the mean paint colour
over its triangles' UV centres, to pick pieces for b3_regions.py's "tri" selector.
Usage: b3_piece_table.py <family> <pieces npz> <layout npz> <paint png>   (project-relative paths)"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

CREATURES = Path(__file__).resolve().parents[2]
P = CREATURES / f'rob_{sys.argv[1]}_claude'
piece = np.load(P / sys.argv[2])['piece']
lay = np.load(P / sys.argv[3])
im = np.asarray(Image.open(P / sys.argv[4]).convert('RGB'), np.float64)
H, W = im.shape[:2]
uvc = lay['uv'].mean(1)
px = np.clip((uvc[:, 0] * W).astype(int), 0, W - 1)
py = np.clip((uvc[:, 1] * H).astype(int), 0, H - 1)   # glTF v-down: row = v x height
cols = im[py, px]
xyz = lay['xyz'].reshape(-1, 3, 3).mean(1) if lay['xyz'].ndim == 3 else lay['xyz']
for p in np.unique(piece):
    m = piece == p
    c = xyz[m]
    lo, hi = c.min(0), c.max(0)
    mc = cols[m].mean(0)
    print(f'piece {p:3d} tris {m.sum():5d} x {lo[0]:+.2f}..{hi[0]:+.2f} y {lo[1]:+.2f}..{hi[1]:+.2f} '
          f'z {lo[2]:+.2f}..{hi[2]:+.2f} paint #{int(mc[0]):02x}{int(mc[1]):02x}{int(mc[2]):02x}')
