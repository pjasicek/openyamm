#!/usr/bin/env python3
"""Lane L1, 2026-12-10: copy a box of an earlier version of a view back into the view (RGBA, feathered edge), e.g.
the banner-crescent prop's mounting block from before the rod mask (review round 3: the coordinator settled that L5
builds the rods and block on the plain face, so 01 keeps them as drawn, without the repaint smears).

    l1_restore_box.py <view.png> <earlier.png> x0,y0,x1,y1 [--feather 4]
"""
import argparse

import numpy as np
from PIL import Image
from scipy import ndimage

ap = argparse.ArgumentParser()
ap.add_argument("view")
ap.add_argument("earlier")
ap.add_argument("box")
ap.add_argument("--feather", type=float, default=4)
a = ap.parse_args()
v = np.array(Image.open(a.view).convert("RGBA")).astype(np.float64)
e = np.array(Image.open(a.earlier).convert("RGBA")).astype(np.float64)
x0, y0, x1, y1 = (int(t) for t in a.box.split(","))
m = np.zeros(v.shape[:2])
m[y0:y1, x0:x1] = 1
m = ndimage.gaussian_filter(m, a.feather) * (ndimage.gaussian_filter(m, a.feather) > 0.01)
m[y0 + 2 * int(a.feather):y1 - 2 * int(a.feather), x0 + 2 * int(a.feather):x1 - 2 * int(a.feather)] = 1
out = v * (1 - m[..., None]) + e * m[..., None]
Image.fromarray(out.clip(0, 255).astype(np.uint8), "RGBA").save(a.view)
print(f"{a.view}: restored {a.box} from {a.earlier}")
