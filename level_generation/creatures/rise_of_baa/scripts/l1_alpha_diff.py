#!/usr/bin/env python3
"""Lane L1: inside a polygon, count pixels opaque in the view but transparent in the edit and the reverse (does a
Codex edit change the outline there?), with their bounding boxes.

    l1_alpha_diff.py <view.png> <edit.png> "x,y;..."
"""
import sys

import numpy as np
from PIL import Image, ImageDraw

v = np.asarray(Image.open(sys.argv[1]).convert("RGBA"))[..., 3] > 127
e = np.asarray(Image.open(sys.argv[2]).convert("RGBA"))[..., 3] > 127
pm = Image.new("L", (v.shape[1], v.shape[0]), 0)
ImageDraw.Draw(pm).polygon([tuple(map(float, q.split(","))) for q in sys.argv[3].split(";")], fill=255)
ins = np.asarray(pm) > 0
for name, m in (("view-only", v & ~e & ins), ("edit-only", e & ~v & ins)):
    ys, xs = np.where(m)
    print(name, int(m.sum()), (xs.min(), ys.min(), xs.max(), ys.max()) if m.any() else "")
