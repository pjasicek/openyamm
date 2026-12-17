#!/usr/bin/env python3
"""Montage of the haze maps (rows A, B, C; columns views) plus the base's own haze count per view."""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

W = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_druid_claude/references_hd/reviews/work_r1")
B = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m218_claude/references_hd")
V = ["00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"]
rows = []
for t in "ABC":
    tiles = [Image.open(W / f"haze_{t}_{v}").convert("RGB") for v in V]
    row = Image.new("RGB", (sum(x.width for x in tiles) + 40, tiles[0].height), (255, 255, 255))
    x = 0
    for tl in tiles:
        row.paste(tl, (x, 0))
        x += tl.width + 10
    rows.append(row)
s = Image.new("RGB", (rows[0].width, sum(r.height for r in rows) + 20), (255, 255, 255))
y = 0
for r in rows:
    s.paste(r, (0, y))
    y += r.height + 10
s.save(W / "haze_montage.png")
for v in V:
    a = np.array(Image.open(B / v).convert("RGBA"))[..., 3]
    m = a >= 128
    far = ndimage.distance_transform_edt(~ndimage.binary_dilation(m, iterations=3)) > 0
    h = (a > 0) & far
    print(v, "base hazepx", int(h.sum()), "max", int(a[h].max()) if h.any() else 0)
