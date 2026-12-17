import sys

import numpy as np
from PIL import Image

for p in sys.argv[1:]:
    a = np.asarray(Image.open(p).convert("RGBA"))[..., 3]
    vals, counts = np.unique(a, return_counts=True)
    top = sorted(zip(counts, vals), reverse=True)[:5]
    print(p.split("creatures/")[-1], "max", a.max(), "n>=250", int((a >= 250).sum()), "1..249", int(((a > 0) & (a < 250)).sum()),
          "top", [(int(v), int(c)) for c, v in top])
