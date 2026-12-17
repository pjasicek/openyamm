"""Stray paint: master pixels with alpha >= 32 more than 12 px outside the base mask, and their largest blob.

Also IoU below a head cut (rows from 15 % of the base figure's height down), for sets whose head outline may change.
usage: stray.py <base dir> <tier dir>...
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

V = ["00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"]
base = Path(sys.argv[1])
for d in sys.argv[2:]:
    d = Path(d)
    for v in V:
        a = np.asarray(Image.open(d / v).convert("RGBA"))[..., 3].astype(int)
        b = np.asarray(Image.open(base / v).convert("RGBA"))[..., 3] >= 128
        dist = ndimage.distance_transform_edt(~b)
        s = (a >= 32) & (dist > 12)
        lab, n = ndimage.label(s)
        big = max(ndimage.sum(s, lab, range(1, n + 1))) if n else 0
        ys = np.nonzero(b.any(axis=1))[0]
        cut = int(ys[0] + 0.15 * (ys[-1] - ys[0]))
        m = a >= 128
        iou_body = (m[cut:] & b[cut:]).sum() / (m[cut:] | b[cut:]).sum()
        print(f"{d.parent.name if d.name.startswith('tier') else d.parent.name}/{d.name}/{v[:2]} stray {int(s.sum())} "
              f"blobs {n} biggest {int(big)}  iou_below_head {iou_body:.4f} (cut y {cut})")
