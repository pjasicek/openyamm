import sys
from pathlib import Path
import numpy as np
from PIL import Image

HEAD = Path(sys.argv[1])
for n in ["00_three_quarter", "01_front", "02_back", "03_left", "04_right"]:
    al = np.array(Image.open(HEAD / f"{n}.png"))[..., 3]
    vals, counts = np.unique(al, return_counts=True)
    top = sorted(zip(counts, vals), reverse=True)[:6]
    inner = al[al > 0]
    print(n, "top alpha values", [(int(v), int(c)) for c, v in top],
          "pct>=250", round(float((inner >= 250).mean()) * 100, 2),
          "pct<200 of nonzero", round(float((inner < 200).mean()) * 100, 2))
    # interior low-alpha holes: pixels with alpha<200 that have all 8 neighbours alpha>=200 at distance 3
    a = al.astype(int)
    low = (a > 0) & (a < 200)
    k = 6
    pad = np.pad(a, k)
    ok = np.ones_like(low)
    for dy in (-k, 0, k):
        for dx in (-k, 0, k):
            if dy == 0 and dx == 0:
                continue
            ok &= pad[k + dy:k + dy + a.shape[0], k + dx:k + dx + a.shape[1]] >= 240
    print("   interior low-alpha px (holes)", int((low & ok).sum()))
