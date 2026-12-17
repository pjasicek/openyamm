"""Largest connected blobs of base-not-tier (missing) and tier-not-base (out) per master, with boxes."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ref = Path(sys.argv[1])
base = Path(sys.argv[2])
for sub in ["", "tier_b", "tier_c"]:
    for v in ["00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"]:
        t = np.asarray(Image.open((ref / sub / v) if sub else ref / v).convert("RGBA"))[..., 3] > 127
        b = np.asarray(Image.open(base / v).convert("RGBA"))[..., 3] > 127
        out = []
        for name, m in (("miss", b & ~t), ("out", t & ~b)):
            m = ndimage.binary_opening(m, iterations=2)
            lab, n = ndimage.label(m)
            if not n:
                continue
            sizes = ndimage.sum(m, lab, range(1, n + 1))
            objs = ndimage.find_objects(lab)
            for i in np.argsort(sizes)[::-1][:3]:
                if sizes[i] < 300:
                    break
                sl = objs[i]
                out.append(f"{name} {int(sizes[i])}px x{sl[1].start}-{sl[1].stop} y{sl[0].start}-{sl[0].stop}")
        print(sub or "A", v, "; ".join(out))
