#!/usr/bin/env python3
"""Print the size and mode of the five masters in each given directory.

    l1_sizes.py <dir> ...
"""
import sys
from pathlib import Path

from PIL import Image

VIEWS = ["00_three_quarter", "01_front", "02_back", "03_left", "04_right"]
for d in sys.argv[1:]:
    row = []
    for v in VIEWS:
        p = Path(d) / f"{v}.png"
        if p.exists():
            im = Image.open(p)
            row.append(f"{v[:2]} {im.size[0]}x{im.size[1]} {im.mode}")
        else:
            row.append(f"{v[:2]} missing")
    print(f"{Path(d).parent.name}/{Path(d).name}: " + "; ".join(row))
