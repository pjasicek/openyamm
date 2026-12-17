"""Top and bottom opaque rows (alpha >= 128) and the left/right columns at given rows, per view.

Orthographic views from cameras at one height: the top of the head must be at the same row in every view, and the
width of the head at a row must agree between front and back (and between left and right).

Usage: l1_extent_rows.py [--rows 200,300,400] png...
"""
import sys

import numpy as np
from PIL import Image

args = sys.argv[1:]
rows = [200, 300, 400, 500]
if args[0] == "--rows":
    rows = [int(r) for r in args[1].split(",")]
    args = args[2:]
for path in args:
    m = np.asarray(Image.open(path).convert("RGBA"))[..., 3] >= 128
    ys = np.where(m.any(axis=1))[0]
    spans = []
    for r in rows:
        xs = np.where(m[r])[0]
        spans.append(f"y{r}: {xs.min()}-{xs.max()} ({xs.max() - xs.min()})" if len(xs) else f"y{r}: -")
    print(f"{'/'.join(path.split('/')[-2:])}: top {ys[0]} bottom {ys[-1]}; " + "; ".join(spans))
