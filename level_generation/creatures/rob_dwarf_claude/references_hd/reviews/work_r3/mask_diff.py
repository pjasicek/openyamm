"""Pure mask diff: grey both, red tier only, blue base only. Usage: mask_diff.py tier(A|B|C) view out.png [x0 y0 x1 y1]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

REF = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_dwarf_claude/references_hd")
BASE = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m190_claude/references_hd")
t, view, out = sys.argv[1:4]
d = REF if t == "A" else REF / ("tier_" + t.lower())
a = np.asarray(Image.open(d / view).convert("RGBA"))[..., 3] > 127
b = np.asarray(Image.open(BASE / view).convert("RGBA"))[..., 3] > 127
img = np.zeros(a.shape + (3,), np.uint8) + 20
img[a & b] = (150, 150, 150)
img[a & ~b] = (255, 40, 40)
img[b & ~a] = (40, 120, 255)
im = Image.fromarray(img)
if len(sys.argv) > 4:
    im = im.crop(tuple(int(v) for v in sys.argv[4:8]))
im.save(REF / "reviews" / "work_r3" / out)
