#!/usr/bin/env python3
"""Lane M2, 2026-12-12: lava share of a figure (earth elemental tier C, Magma): pixels that glow red-orange-yellow
(r > 150, r - b > 90, value well above the basalt) in % of the alpha silhouette, per image.

    m2_lava_cover.py <png> [<png> ...]
"""
import sys

import numpy as np
from PIL import Image

for p in sys.argv[1:]:
    a = np.asarray(Image.open(p).convert("RGBA")).astype(np.int32)
    fig = a[..., 3] >= 128
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lava = fig & (r > 150) & (r - b > 90) & (r > g + 20)
    print(f"{p.rsplit('/', 1)[-1]}: lava {100.0 * lava.sum() / max(1, fig.sum()):.1f} %")
