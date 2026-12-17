import sys

import numpy as np
from PIL import Image, ImageFilter

# edges.py base master dst [scale]: base edges in red, master edges in green, overlap yellow
base, master, dst = sys.argv[1:4]
scale = float(sys.argv[4]) if len(sys.argv) > 4 else 0.5


def edges(p):
    im = Image.open(p).convert('RGBA')
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    g = bg.convert('L').filter(ImageFilter.GaussianBlur(1.5)).filter(ImageFilter.FIND_EDGES)
    a = np.array(g).astype(float)
    return a > np.percentile(a, 92)


eb = edges(base)
em = edges(master)
out = np.zeros(eb.shape + (3,), np.uint8)
out[eb, 0] = 255
out[em, 1] = 255
im = Image.fromarray(out)
im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
im.save(dst)
both = (eb & em).sum()
print('base edge px', int(eb.sum()), 'master edge px', int(em.sum()), 'shared', int(both),
      'shared/base', round(both / max(1, eb.sum()), 3))
