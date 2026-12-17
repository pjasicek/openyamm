"""Alpha extents of the body masters: top and bottom rows, and the boot seam row 1118 of 00 as a height fraction."""
from pathlib import Path
import numpy as np
from PIL import Image
C = Path(__file__).resolve().parents[1]
for n in ('00_three_quarter', '01_front', '03_left', '04_right'):
    a = np.array(Image.open(C / 'requests' / 'masters' / f'{n}.png'))[..., 3] > 128
    rows = np.nonzero(a.any(1))[0]
    top, bot = rows[0], rows[-1]
    print(n, 'top', top, 'bottom', bot, 'seam 1118 -> height frac', round((bot - 1118) / (bot - top), 4))
