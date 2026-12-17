"""Alpha facts of PNG masters: size, mode, share of alpha 0 / partial / opaque, opaque bbox, and the mean RGB hidden
under alpha 0. Args: <png> [<png> ...]"""
import sys
import numpy as np
from PIL import Image

for p in sys.argv[1:]:
    im = Image.open(p)
    a = np.array(im.convert('RGBA'))
    al = a[:, :, 3]
    z, part, op = (al == 0).mean(), ((al > 0) & (al < 255)).mean(), (al == 255).mean()
    ys, xs = np.where(al > 10)
    bbox = (xs.min(), ys.min(), xs.max(), ys.max()) if len(xs) else None
    hidden = a[al == 0][:, :3].mean(0) if (al == 0).any() else None
    print(f'{p.split("/")[-1]}: {im.size} {im.mode} a0 {z:.3f} partial {part:.3f} opaque {op:.3f} bbox {bbox} '
          f'hidden rgb {None if hidden is None else hidden.round(1)}')
