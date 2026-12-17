"""Base-only / master-only pixel counts and max horizontal gap in a row band. Usage: r3_band_gap.py <base_dir> <y0> <y1> <tier_dir>..."""
import sys

import numpy as np
from PIL import Image

VIEWS = ['00_three_quarter.png', '01_front.png', '02_back.png', '03_left.png', '04_right.png']
base, y0, y1 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
for t in sys.argv[4:]:
    out = []
    for v in VIEWS:
        m = np.array(Image.open(f'{t}/{v}').convert('RGBA'))[y0:y1, :, 3] > 127
        b = np.array(Image.open(f'{base}/{v}').convert('RGBA'))[y0:y1, :, 3] > 127
        bo = b & ~m
        mo = m & ~b
        # widest base-only run per row
        w = 0
        for row in bo:
            xs = np.nonzero(row)[0]
            if len(xs):
                runs = np.split(xs, np.nonzero(np.diff(xs) != 1)[0] + 1)
                w = max(w, max(len(r) for r in runs))
        out.append(f'{v[:2]}: base-only {int(bo.sum())} (widest {w}px) new-only {int(mo.sum())}')
    print(t.split('creatures/')[-1], ' | '.join(out))
