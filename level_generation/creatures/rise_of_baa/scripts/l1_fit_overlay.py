"""Full-size outline comparison: grey where both are opaque (alpha >= 128), red base only, blue master only.

Usage: l1_fit_overlay.py <master.png> <base.png> <out.png>
"""
import sys

import numpy as np
from PIL import Image

m = np.asarray(Image.open(sys.argv[1]).convert("RGBA"))[..., 3] >= 128
b = np.asarray(Image.open(sys.argv[2]).convert("RGBA"))[..., 3] >= 128
out = np.full(m.shape + (3,), 255, np.uint8)
out[m & b] = (150, 150, 150)
out[b & ~m] = (220, 30, 30)
out[m & ~b] = (30, 60, 220)
Image.fromarray(out).save(sys.argv[3])
print(f"{sys.argv[3]}: base only {int((b & ~m).sum())} px, master only {int((m & ~b).sum())} px")
