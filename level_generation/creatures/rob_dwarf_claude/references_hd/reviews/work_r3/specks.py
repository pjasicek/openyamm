"""Count isolated alpha specks (not connected to the main figure) at several alpha thresholds."""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

for p in sys.argv[1:]:
    a = np.asarray(Image.open(p).convert("RGBA"))[..., 3]
    out = []
    for th in (4, 16, 64, 128):
        lab, n = ndimage.label(a >= th)
        if n == 0:
            out.append((th, 0, 0))
            continue
        sizes = ndimage.sum(np.ones_like(a), lab, range(1, n + 1))
        main = np.argmax(sizes)
        others = np.delete(sizes, main)
        out.append((th, int(len(others)), int(others.sum())))
    print(p.split("references_hd/")[-1], "(thr, n specks, px):", out)
