"""Alpha histogram of each master: inside the base mask vs outside, and canvas edge values."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

for d in sys.argv[2:]:
    d = Path(d)
    base = Path(sys.argv[1]) if sys.argv[1] != "-" else None
    for v in ["00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"]:
        a = np.asarray(Image.open(d / v).convert("RGBA"))[..., 3].astype(int)
        inside = a[a >= 128]
        outside = a[a < 128]
        edge = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
        print(f"{d.name}/{v[:2]} in: min {inside.min()} p1 {np.percentile(inside, 1):.0f} med {np.median(inside):.0f} "
              f"<250 {int((inside < 250).sum())}  out: >0 {int((outside > 0).sum())} >16 {int((outside > 16).sum())} "
              f"med_nonzero {np.median(outside[outside > 0]) if (outside > 0).any() else 0:.0f}  edge max {edge.max()}")
