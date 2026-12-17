#!/usr/bin/env python3
"""Alpha histogram buckets per master and base (reviewer 2)."""
from pathlib import Path

import numpy as np
from PIL import Image

P = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_outlaw_claude/references_hd")
B = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_thf_rebuild_claude/references_hd")
V = ["00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"]
edges = [0, 1, 32, 128, 224, 255, 256]
for name, d in (("base", B), ("A", P), ("B", P / "tier_b"), ("C", P / "tier_c")):
    for v in V:
        im = np.array(Image.open(d / v).convert("RGBA"))
        a = im[..., 3]
        h, _ = np.histogram(a, bins=edges)
        rgb0 = int((im[..., :3][a == 0].max(axis=1) > 8).sum())
        print(f"{name:4s} {v:22s} 0:{h[0]} 1-31:{h[1]} 32-127:{h[2]} 128-223:{h[3]} 224-254:{h[4]} 255:{h[5]} rgb_under_a0:{rgb0}")
