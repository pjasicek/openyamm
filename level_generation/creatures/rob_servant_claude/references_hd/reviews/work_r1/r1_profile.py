"""Front-most / rear-most alpha column per row band: base vs master. usage: r1_profile.py base.png master.png y0 y1 step side
side: right = the profile faces image right (max x), left = faces image left (min x)."""
import sys

import numpy as np
from PIL import Image

b = np.array(Image.open(sys.argv[1]).convert("RGBA"))[:, :, 3] > 127
m = np.array(Image.open(sys.argv[2]).convert("RGBA"))[:, :, 3] > 127
y0, y1, step = int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
side = sys.argv[6]
for y in range(y0, y1, step):
    def front(mask):
        xs = np.nonzero(mask[y])[0]
        if not len(xs):
            return None
        return int(xs.max()) if side == "right" else int(xs.min())
    fb, fm = front(b), front(m)
    d = None if fb is None or fm is None else (fm - fb if side == "right" else fb - fm)
    print(f"y {y:5d} base {fb} master {fm} master_ahead_px {d}")
