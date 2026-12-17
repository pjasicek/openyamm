#!/usr/bin/env python3
"""Head crops (sprigs, face, hair) for every view of each tier, on grey, one row per tier; base row first."""
from pathlib import Path

import numpy as np
from PIL import Image

P = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_druid_claude/references_hd")
B = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m218_claude/references_hd")
W = P / "reviews" / "work_r1"
V = ["00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"]
rows = []
for folder in (B, P, P / "tier_b", P / "tier_c"):
    tiles = []
    for v in V:
        im = Image.open(folder / v).convert("RGBA")
        b = np.array(Image.open(B / v).convert("RGBA"))[..., 3] >= 128
        ys, xs = np.where(b[:360])
        cx = int(xs.mean())
        box = (cx - 170, 0, cx + 170, 340)
        bg = Image.new("RGBA", (340, 340), (120, 120, 120, 255))
        bg.alpha_composite(im.crop(box))
        tiles.append(bg.convert("RGB"))
    r = Image.new("RGB", (len(tiles) * 346, 340), (255, 255, 255))
    for i, t in enumerate(tiles):
        r.paste(t, (i * 346, 0))
    rows.append(r)
s = Image.new("RGB", (rows[0].width, len(rows) * 346), (255, 255, 255))
for i, r in enumerate(rows):
    s.paste(r, (0, i * 346))
s.save(W / "heads_base_A_B_C.png")
