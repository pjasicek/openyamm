"""Background haze: pixels away from the body (>12 px from alpha>127) that have alpha>0 or RGB under alpha 0.
usage: r1_haze.py <png>..."""
import sys

import numpy as np
from PIL import Image, ImageFilter

for p in sys.argv[1:]:
    im = np.array(Image.open(p).convert("RGBA"))
    a = im[:, :, 3]
    body = Image.fromarray(((a > 127) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(25))
    far = np.array(body) == 0
    rgb_nz = im[:, :, :3].max(axis=2) > 8
    haze = far & (a > 0)
    haze_vis = far & (a > 2) & rgb_nz
    rgb0 = (a == 0) & rgb_nz
    print(f"{p.split('creatures/')[-1]:60s} far_a>0 {haze.mean()*100:5.2f}%  far_a>2_coloured {haze_vis.mean()*100:5.2f}%"
          f"  max_far_alpha {int(a[far].max())}  rgb_under_a0 {rgb0.mean()*100:5.2f}%")
