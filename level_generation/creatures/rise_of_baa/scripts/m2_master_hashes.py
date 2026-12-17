#!/usr/bin/env python3
"""Lane M2 (T2R masters): print the sha256 prefix and size of the five master views in each given references_hd
directory, so copies of the same masters across a base's projects can be told apart.

    m2_master_hashes.py <dir> [<dir> ...]      (dirs relative to level_generation/creatures/ or absolute)
"""
import hashlib
import sys
from pathlib import Path

from PIL import Image

C = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures")
VIEWS = ["00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"]

for d in sys.argv[1:]:
    p = Path(d) if d.startswith("/") else C / d
    cells = []
    for v in VIEWS:
        f = p / v
        if f.exists():
            im = Image.open(f)
            cells.append(f"{v[:2]} {hashlib.sha256(f.read_bytes()).hexdigest()[:8]} {im.size[0]}x{im.size[1]} {im.mode}")
        else:
            cells.append(f"{v[:2]} --")
    print(f"{d}: " + " | ".join(cells))
