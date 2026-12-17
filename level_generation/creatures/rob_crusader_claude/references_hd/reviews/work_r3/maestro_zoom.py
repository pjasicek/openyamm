"""Reviewer 3: enlarge a Maestro standing_views sheet 3x (nearest) on grey; also stray-alpha component count per master.

usage: maestro_zoom.py <maestro_dir> <out_png> [tier_dir]
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

VIEWS = ["00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"]

src = Image.open(f"{sys.argv[1]}/standing_views.png").convert("RGBA")
bg = Image.new("RGBA", src.size, (128, 128, 128, 255))
im = Image.alpha_composite(bg, src).convert("RGB")
im.resize((im.width * 3, im.height * 3), Image.NEAREST).save(sys.argv[2])
if len(sys.argv) > 3:
    for v in VIEWS:
        a = np.array(Image.open(f"{sys.argv[3]}/{v}").convert("RGBA"))[:, :, 3]
        lab, n = ndimage.label(a > 8)
        sizes = ndimage.sum(np.ones_like(a), lab, range(1, n + 1))
        main = sizes.max() if n else 0
        stray = sizes[sizes < main]
        holes = ndimage.binary_fill_holes(a > 128) & ~(a > 128)
        print(v, "components", n, "stray px", int(stray.sum()), "largest stray", int(stray.max()) if len(stray) else 0,
              "interior holes px", int(holes.sum()))
