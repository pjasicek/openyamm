#!/usr/bin/env python3
"""Lane L1: find alpha holes (transparent pixels enclosed by the figure, not connected to the canvas border).

    python3 alpha_holes.py <png> [<png> ...] [--show <out.png>]

Prints hole pixel count and the bounding boxes of the larger holes. With --show, writes the last image over magenta
with holes outlined in green.
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

args = sys.argv[1:]
show = None
if "--show" in args:
    i = args.index("--show")
    show = args[i + 1]
    args = args[:i] + args[i + 2:]

for path in args:
    im = Image.open(path).convert("RGBA")
    a = np.asarray(im)[:, :, 3]
    clear = a < 128
    labels, n = ndimage.label(clear)
    border = set(np.unique(np.concatenate([labels[0], labels[-1], labels[:, 0], labels[:, -1]]))) - {0}
    holes = np.isin(labels, [i for i in range(1, n + 1) if i not in border])
    hl, hn = ndimage.label(holes)
    sizes = ndimage.sum(holes, hl, range(1, hn + 1)) if hn else []
    big = [(int(s), sl) for s, sl in zip(sizes, ndimage.find_objects(hl)) if s >= 50]
    big.sort(key=lambda t: -t[0])
    print(f"{path}: hole pixels {int(holes.sum())}, holes>=50px {len(big)}")
    for s, sl in big[:8]:
        print(f"   {s:6d} px at x {sl[1].start}-{sl[1].stop} y {sl[0].start}-{sl[0].stop}")
    if show:
        bg = Image.new("RGBA", im.size, (255, 0, 255, 255))
        bg.alpha_composite(im)
        rgb = np.asarray(bg.convert("RGB")).copy()
        edge = holes ^ ndimage.binary_erosion(holes)
        edge = ndimage.binary_dilation(edge, iterations=2)
        rgb[edge] = (0, 255, 0)
        Image.fromarray(rgb).save(show)
