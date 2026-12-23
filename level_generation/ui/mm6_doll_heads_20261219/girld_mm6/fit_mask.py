"""A fitting target with the legs' gap closed under the skirt, so fit_warp.py does not bend Qwen's hem into the gap.

usage: python girld_mm6/fit_mask.py <mask_A.png> <out.png> [--rows 955,1045] [--cols 370,450]

In each row of --rows, background runs that lie between two figure runs and inside --cols become figure. The hem is
lifted into an arch above the gap afterwards (girld_mm6/hem_wave.py), the real mask cuts the rest.
"""
import argparse

import numpy as np
from PIL import Image

parser = argparse.ArgumentParser()
parser.add_argument('mask')
parser.add_argument('out')
parser.add_argument('--rows', default='955,1045')
parser.add_argument('--cols', default='370,450')
args = parser.parse_args()
y0, y1 = (int(v) for v in args.rows.split(','))
c0, c1 = (int(v) for v in args.cols.split(','))
mask = np.asarray(Image.open(args.mask).convert('L')) > 127
out = mask.copy()
for y in range(y0, y1):
    row = mask[y, c0:c1]
    figure = np.flatnonzero(row)
    if len(figure) < 2:
        continue
    out[y, c0 + figure[0]:c0 + figure[-1] + 1] = True
Image.fromarray(out.astype(np.uint8) * 255).save(args.out)
print('closed', int((out & ~mask).sum()))
