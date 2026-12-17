"""Print RGBA values of PNGs at given points.  l1_px.py "x,y;x,y" a.png b.png ..."""
import sys

import numpy as np
from PIL import Image

pts = [tuple(map(int, p.split(","))) for p in sys.argv[1].split(";")]
for f in sys.argv[2:]:
    im = np.array(Image.open(f).convert("RGBA"))
    print(f.split("/")[-1] if len(f) < 60 else "..." + f[-60:], [tuple(int(v) for v in im[y, x]) for x, y in pts])
