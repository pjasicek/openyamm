"""Reviewer 3: base pixels not covered by the master (alpha>128) above y=420 (helm and plume), per view and tier."""
import sys

import numpy as np
from PIL import Image

VIEWS = ["00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"]
base = sys.argv[1]
for tier in sys.argv[2:]:
    row = []
    for v in VIEWS:
        m = np.array(Image.open(f"{tier}/{v}").convert("RGBA"))[:420, :, 3] > 128
        b = np.array(Image.open(f"{base}/{v}").convert("RGBA"))[:420, :, 3] > 128
        row.append(f"{v[:2]} uncov {int((b & ~m).sum())} out {int((m & ~b).sum())}")
    print(tier.split("references_hd")[1] or "/A", " | ".join(row))
