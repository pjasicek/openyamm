#!/usr/bin/env python3
"""Lane L1 helper: mean, min and max RGB (and luminance, b/r) of boxes in one PNG, for colour classification.

    python3 l1_px_boxes.py <png> "x0,y0,x1,y1;..."
"""
import sys

import numpy as np
from PIL import Image

im = np.asarray(Image.open(sys.argv[1]).convert("RGBA")).astype(np.float32)
for box in sys.argv[2].split(";"):
    x0, y0, x1, y1 = (int(v) for v in box.split(","))
    a = im[y0:y1, x0:x1]
    a = a[a[..., 3] > 127][:, :3]
    if not len(a):
        print(box, "empty")
        continue
    lum = a.mean(1)
    br = a[:, 2] / np.maximum(a[:, 0], 1)
    print(f"{box}: mean {a.mean(0).round()} lum {lum.mean():.0f} [{np.percentile(lum, 5):.0f}..{np.percentile(lum, 95):.0f}]"
          f" b/r {br.mean():.2f} [{np.percentile(br, 5):.2f}..{np.percentile(br, 95):.2f}]")
