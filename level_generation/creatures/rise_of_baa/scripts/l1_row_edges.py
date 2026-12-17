"""Leftmost and rightmost opaque x (alpha >= 128) at given rows, for several images; or with --cols, the topmost and
bottommost opaque y at given columns.

    l1_row_edges.py --rows 340,380,420 a.png b.png ...
    l1_row_edges.py --cols 900,950 [--ymin 700] a.png ...
"""
import argparse

import numpy as np
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("--rows", default="")
ap.add_argument("--cols", default="")
ap.add_argument("--ymin", type=int, default=0)
ap.add_argument("images", nargs="+")
args = ap.parse_args()
alphas = [np.asarray(Image.open(p).convert("RGBA"))[..., 3] >= 128 for p in args.images]
names = [p.rsplit("/", 3)[-3] + "/" + p.rsplit("/", 1)[-1] for p in args.images]
if args.rows:
    for r in (int(v) for v in args.rows.split(",")):
        cells = []
        for a in alphas:
            xs = np.nonzero(a[r])[0]
            cells.append(f"{xs.min():5d}-{xs.max():5d}" if len(xs) else "    empty  ")
        print(f"row {r:5d}: " + "  ".join(cells))
if args.cols:
    for c in (int(v) for v in args.cols.split(",")):
        cells = []
        for a in alphas:
            ys = np.nonzero(a[args.ymin:, c])[0] + args.ymin
            cells.append(f"{ys.min():5d}-{ys.max():5d}" if len(ys) else "    empty  ")
        print(f"col {c:5d}: " + "  ".join(cells))
print("images: " + ", ".join(names))
