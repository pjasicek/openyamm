"""Texel statistics per face group of a body-set colour map (debug for compose_wr.py): coverage, median HSV.
Usage: python3 tex_stats.py <png> [set key wr|wr_head]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

N = Path(__file__).resolve().parents[1]
key = sys.argv[2] if len(sys.argv) > 2 else 'wr'
D = np.load(N / 'work' / 'uv_v7d_uv.npz')
fid = np.load(N / 'work' / f'{key}_fid.npy')
cov = fid > 0
f0 = np.where(cov, fid - 1, 0)
g = np.where(cov, D["group"][f0] * 100 + D["piece"][f0], -1)
im = Image.open(sys.argv[1]).convert('RGB')
if im.size[0] != fid.shape[0]:
    im = im.resize(fid.shape[::-1], Image.LANCZOS)
hsv = np.asarray(im.convert('HSV')).astype(float) / 255
for k in sorted(set(np.unique(g)) - {-1}):
    m = g == k
    if not m.any():
        continue
    h, s, v = (np.percentile(hsv[..., c][m], [10, 50, 90]).round(2).tolist() for c in range(3))
    print('group', k, 'texels', int(m.sum()), 'h', h, 's', s, 'v', v)
