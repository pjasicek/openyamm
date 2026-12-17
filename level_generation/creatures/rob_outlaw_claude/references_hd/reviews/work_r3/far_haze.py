"""Print far haze (alpha > 0 farther than 6 px from the alpha > 127 figure) and its max alpha, plus where it lies."""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

for p in sys.argv[1:]:
    a = np.asarray(Image.open(p).convert("RGBA"))[..., 3]
    near = ndimage.binary_dilation(a > 127, iterations=6)
    far = (a > 0) & ~near
    ys, xs = np.where(far)
    box = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if len(xs) else None
    print(p.split("creatures/")[-1], "far", int(far.sum()), "far>=16", int((far & (a >= 16)).sum()),
          "max", int(a[far].max()) if far.any() else 0, "box", box)
