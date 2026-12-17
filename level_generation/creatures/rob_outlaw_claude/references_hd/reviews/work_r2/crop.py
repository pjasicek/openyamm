#!/usr/bin/env python3
"""Side-by-side crops of base and tier masters at a given box, enlarged (reviewer 2).

    crop.py <view> <x0> <y0> <x1> <y1> <scale> <out name> [tiers...]
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

P = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_outlaw_claude/references_hd")
B = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_thf_rebuild_claude/references_hd")
DIRS = {"base": B, "A": P, "B": P / "tier_b", "C": P / "tier_c"}
v, x0, y0, x1, y1, s, out = sys.argv[1], *map(int, sys.argv[2:6]), float(sys.argv[6]), sys.argv[7]
tiers = ["base"] + (sys.argv[8:] or ["A", "B", "C"])
w, h = int((x1 - x0) * s), int((y1 - y0) * s)
sheet = Image.new("RGB", (w * len(tiers) + 4 * len(tiers), h), "white")
bmask = np.array(Image.open(B / v).convert("RGBA"))[y0:y1, x0:x1, 3] >= 128
edge = bmask ^ np.roll(bmask, 1, 0) | bmask ^ np.roll(bmask, 1, 1)
for i, t in enumerate(tiers):
    im = np.array(Image.open(DIRS[t] / v).convert("RGBA"))[y0:y1, x0:x1].astype(float)
    al = im[..., 3:4] / 255
    bg = np.full(im[..., :3].shape, (120, 160, 120), float)
    rgb = (im[..., :3] * al + bg * (1 - al)).astype(np.uint8)
    if t != "base":
        rgb[edge] = (255, 0, 255)
    sheet.paste(Image.fromarray(rgb).resize((w, h), Image.LANCZOS), (i * (w + 4), 0))
sheet.save(Path(__file__).resolve().parent / out)
print(out, sheet.size)
