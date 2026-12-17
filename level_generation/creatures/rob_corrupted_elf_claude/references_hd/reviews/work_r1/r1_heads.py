#!/usr/bin/env python3
"""Head crops (2x, on grey, base outline in red) for given view across base and tiers A/B/C of the corrupted elf."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

C = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures")
HD = C / "rob_corrupted_elf_claude/references_hd"
BASE = C / "mm7_m154_claude/references_hd"
view = sys.argv[1]
x0, y0, x1, y1 = (int(v) for v in sys.argv[2:6])
b = np.array(Image.open(BASE / view).convert("RGBA"))[..., 3] >= 128
edge = b & ~ndimage.binary_erosion(b, iterations=2)
tiles = []
for p in (BASE / view, HD / view, HD / "tier_b" / view, HD / "tier_c" / view):
    a = np.array(Image.open(p).convert("RGBA")).astype(np.float32)
    al = a[..., 3:4] / 255
    out = (a[..., :3] * al + 120 * (1 - al)).astype(np.uint8)
    out[edge] = (255, 0, 0)
    t = Image.fromarray(out[y0:y1, x0:x1])
    tiles.append(t.resize((t.width * 2, t.height * 2), Image.LANCZOS))
s = Image.new("RGB", (sum(t.width for t in tiles) + 24, tiles[0].height), (255, 255, 255))
x = 0
for t in tiles:
    s.paste(t, (x, 0))
    x += t.width + 8
s.save(HD / "reviews" / "work_r1" / f"heads_{view}")
