#!/usr/bin/env python3
"""Lane L1, 2026-12-11 (reviews): clear a faint background haze (Codex's near-transparent rectangle or rainbow mist
around a figure): pixels with alpha below the threshold become fully transparent with zero RGB. The previous file goes
to <dir>/raw/pre_haze/<name>. Prints the pixels cleared.

    l1_haze_clear.py [--below N] <png> ...      (default N 16)
"""
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

args = sys.argv[1:]
below = 16
if args[0] == "--below":
    below, args = int(args[1]), args[2:]
for p in map(Path, args):
    keep = p.parent / "raw/pre_haze" / p.name
    keep.parent.mkdir(parents=True, exist_ok=True)
    if not keep.exists():
        shutil.copy2(p, keep)
    im = np.asarray(Image.open(keep).convert("RGBA")).copy()
    m = (im[..., 3] < below) & ((im[..., 3] > 0) | (im[..., :3].max(2) > 0))
    im[im[..., 3] < below] = 0
    Image.fromarray(im).save(p)
    print(f"{p}: {int(m.sum())} px cleared (alpha < {below})")
