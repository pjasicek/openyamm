"""Max alpha on the canvas border and count of stray opaque specks (alpha>127 components under 50 px) away from the body."""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

for p in sys.argv[1:]:
    a = np.array(Image.open(p).convert("RGBA"))[..., 3]
    border = {"top": a[0], "bottom": a[-1], "left": a[:, 0], "right": a[:, -1]}
    mx = {k: int(v.max()) for k, v in border.items()}
    lab, n = ndimage.label(a > 127)
    sizes = ndimage.sum(np.ones_like(a), lab, range(1, n + 1))
    small = int((sizes < 50).sum())
    lab2, n2 = ndimage.label(a > 8)
    sizes2 = ndimage.sum(np.ones_like(a), lab2, range(1, n2 + 1))
    faint = int((sizes2 < 200).sum())
    print(p.split("creatures/")[-1], "border_max", mx, "specks>127", small, "faint_specks>8", faint)
