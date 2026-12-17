#!/usr/bin/env python3
"""Lane L1: part ids and their pixel counts inside a box of a part-ID mask (.npy), and the components of one id.

    l1_parts_ids.py <parts.npy> <x0> <y0> <x1> <y1> [<id>]
"""
import sys

import numpy as np
from scipy import ndimage

p = np.load(sys.argv[1])
x0, y0, x1, y1 = (int(v) for v in sys.argv[2:6])
box = p[y0:y1, x0:x1]
ids, counts = np.unique(box, return_counts=True)
print("box ids:", dict(zip(ids.tolist(), counts.tolist())))
if len(sys.argv) > 6:
    k = int(sys.argv[6])
    lab, n = ndimage.label(p == k)
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        size = int((lab[sl] == i).sum())
        if size >= 20:
            print(f"  id {k} piece {i}: {size} px, x {sl[1].start}-{sl[1].stop}, y {sl[0].start}-{sl[0].stop}")
