import sys

import numpy as np
from PIL import Image

# alphadiff.py base pre dst [scale]: grey = both, red = base only (filled by conform), blue = pre only (dropped)
base, pre, dst = sys.argv[1:4]
scale = float(sys.argv[4]) if len(sys.argv) > 4 else 0.5
ab = np.array(Image.open(base).convert('RGBA'))[..., 3] > 128
ap = np.array(Image.open(pre).convert('RGBA'))[..., 3] > 128
out = np.zeros(ab.shape + (3,), np.uint8)
out[ab & ap] = (110, 110, 110)
out[ab & ~ap] = (255, 40, 40)
out[~ab & ap] = (60, 120, 255)
print('base', int(ab.sum()), 'pre', int(ap.sum()), 'base only', int((ab & ~ap).sum()), 'pre only', int((~ab & ap).sum()))
im = Image.fromarray(out)
im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
im.save(dst)
