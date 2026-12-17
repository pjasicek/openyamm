#!/usr/bin/env python3
"""Lane L1: clear a Codex background haze: alpha below --below that lies farther than --dist px from the alpha>=128
figure becomes 0 (RGB zeroed). The original goes to raw/prehaze/. The figure and its own soft edge are untouched.

    l1_dehaze.py <png> [--below 64] [--dist 6]
"""
import argparse
import shutil
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ap = argparse.ArgumentParser()
ap.add_argument("png")
ap.add_argument("--below", type=int, default=64)
ap.add_argument("--dist", type=float, default=6)
args = ap.parse_args()
p = Path(args.png)
keep = p.parent / "raw" / "prehaze"
keep.mkdir(parents=True, exist_ok=True)
if not (keep / p.name).exists():
    shutil.copy2(p, keep / p.name)
im = np.asarray(Image.open(p).convert("RGBA")).copy()
a = im[:, :, 3]
dist = ndimage.distance_transform_edt(~(a >= 128))
clear = (a > 0) & (a < args.below) & (dist > args.dist)
im[clear] = 0
Image.fromarray(im).save(p)
print(f"{p.name}: cleared {int(clear.sum())} px")
