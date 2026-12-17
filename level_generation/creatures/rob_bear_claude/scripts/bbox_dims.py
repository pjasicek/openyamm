#!/usr/bin/env python3
"""Alpha bbox width, height and width/height of each PNG (alpha > 128).

    bbox_dims.py <png>...
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

for p in sys.argv[1:]:
    a = np.array(Image.open(p).convert("RGBA").getchannel("A")) > 128
    ys, xs = np.nonzero(a)
    w, h = xs.max() - xs.min() + 1, ys.max() - ys.min() + 1
    print(f"{Path(p).name:32s} w {w:4d} h {h:4d} w/h {w / h:.3f}")
