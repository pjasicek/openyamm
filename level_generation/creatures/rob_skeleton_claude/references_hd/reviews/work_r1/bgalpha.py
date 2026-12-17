#!/usr/bin/env python3
"""bgalpha.py <png> [<png> ...]: alpha outside the figure (alpha>=128 dilated 12 px): counts and max, and the
premultiplied colour visible there; also writes <png stem>_bgboost.png next to out dir arg via env-free naming."""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

for p in sys.argv[1:]:
    a = np.asarray(Image.open(p).convert("RGBA")).astype(np.float32)
    al = a[..., 3]
    fig = ndimage.binary_dilation(al >= 128, iterations=12)
    out = ~fig
    bg = al[out]
    vis = (a[..., :3] * (al[..., None] / 255.0))[out]
    print(f"{p.split('creatures/')[-1]}: bg px {out.sum()} alpha>0 {(bg > 0).sum()} >8 {(bg > 8).sum()} "
          f">32 {(bg > 32).sum()} max {bg.max():.0f} visible premult max {vis.max():.1f} "
          f"p99.9 {np.percentile(vis.max(axis=1), 99.9):.1f}")
