"""The chosen seed 8 (source/portrait_s8.png) in the game frame's framing at six times its size: work/master_in.png.

The eyes stand where girla's stand, the crown gets its missing rows on top; prompts/crown.md then paints the crown.
`python master_in.py join` takes only the crown from work/crown.png: work/master.png is the woman the user chose.
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

SCALE, EYES, AT = 0.985 * 708 / 704, (350.0, 379.0), (351.6, 438.0)
if len(sys.argv) < 2:
    a = np.asarray(Image.open('source/portrait_s8.png').convert('RGB')).astype(float)
    yy, xx = np.mgrid[:948, :708].astype(float)
    py, px = EYES[1] + (yy - AT[1]) / SCALE, EYES[0] + (xx - AT[0]) / SCALE
    out = np.dstack([ndimage.map_coordinates(a[..., c], [np.abs(py), px], order=1, mode='nearest') for c in range(3)])
    grey = np.median(a[:40, :60].reshape(-1, 3), 0)
    crown = np.hypot((xx - 351) / 262, (yy - 330) / 300) > 1  # above this arch there is only backdrop
    out = np.where((crown & (py < 6))[..., None], grey, out)
    Image.fromarray(out.round().clip(0, 255).astype(np.uint8)).save('work/master_in.png')
else:
    base = np.asarray(Image.open('work/master_in.png')).astype(float)
    new = np.asarray(Image.open('work/crown.png').convert('RGB').resize((708, 948), Image.LANCZOS)).astype(float)
    share = np.clip((150 - np.arange(948)) / 50, 0, 1)[:, None, None]
    Image.fromarray((base * (1 - share) + new * share).round().astype(np.uint8)).save('work/master.png')
