"""Copy a cuff from one arm layer to another, row by row across each arm's own width.

usage: python girld_mm6/band_copy.py <layer.png> <source layer.png> <out.png> --rows d0,d1 --from s0,s1 [--edge 1]

The user wanted girld's cuff on the hip arm (lho, pose A) to look exactly like the one on the hanging arm in B/C
(lhu): rows s0..s1 of the source are resampled into rows d0..d1 of the layer, each row stretched over the layer's own
span at that row (cuff_short.py's profiles). The --edge first and last rows are mixed half and half with the layer's
own, so skin above and below joins. The alpha stays.
"""
import argparse
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, __import__("os").path.dirname(__file__))
from cuff_short import profile, put  # noqa: E402

parser = argparse.ArgumentParser()
parser.add_argument('layer')
parser.add_argument('source')
parser.add_argument('out')
parser.add_argument('--rows', required=True)
parser.add_argument('--from', dest='src_rows', required=True)
parser.add_argument('--edge', type=int, default=1)
args = parser.parse_args()
layer = np.asarray(Image.open(args.layer).convert('RGBA')).astype(float)
source = np.asarray(Image.open(args.source).convert('RGBA')).astype(float)
d0, d1 = (int(v) for v in args.rows.split(','))
s0, s1 = (int(v) for v in args.src_rows.split(','))
out = layer[..., :3].copy()
for row in range(d0, d1 + 1):
    put(out, layer[..., 3], row, profile(source[..., :3], source[..., 3], s0 + (row - d0) * (s1 - s0) / (d1 - d0)))
    if row - d0 < args.edge or d1 - row < args.edge:
        out[row] = (out[row] + layer[row, :, :3]) / 2
layer[..., :3] = out
Image.fromarray(layer.round().clip(0, 255).astype(np.uint8), 'RGBA').save(args.out)
