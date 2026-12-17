"""Orthographic outline consistency of a head master set: 02 alpha vs 01 mirrored, 04 vs 03 mirrored (pixels whose
alpha >= 128 differs), and the top row of every view.

    l1_mirror_check.py <dir with 0*_*.png>
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

d = Path(sys.argv[1])
a = {p.stem: np.asarray(Image.open(p).convert("RGBA"))[..., 3] for p in sorted(d.glob("0*_*.png"))}
for x, y in (("01_front", "02_back"), ("03_left", "04_right")):
    m = (a[x][:, ::-1] >= 128) != (a[y] >= 128)
    print(f"{y} vs {x} mirrored: {int(m.sum())} px differ")
for k, v in a.items():
    rows = np.nonzero((v >= 128).any(axis=1))[0]
    print(f"{k}: top row {rows.min()}, bottom row {rows.max()}")
