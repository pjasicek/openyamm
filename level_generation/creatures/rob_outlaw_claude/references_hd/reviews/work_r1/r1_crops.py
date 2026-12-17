#!/usr/bin/env python3
"""Reviewer 1: full-res crops on grey for rob_outlaw (C hands in the back view, and the side hands)."""
from pathlib import Path

from PIL import Image

HD = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_outlaw_claude/references_hd")
W = HD / "reviews" / "work_r1"
JOBS = [("tier_c/02_back.png", (220, 580, 820, 820), "c02_hands.png"),
        ("tier_c/01_front.png", (260, 580, 780, 820), "c01_hands.png"),
        ("tier_c/03_left.png", (360, 600, 520, 860), "c03_hand.png"),
        ("tier_c/04_right.png", (540, 580, 680, 820), "c04_hand.png"),
        ("02_back.png", (220, 580, 820, 820), "a02_hands.png"),
        ("tier_c/01_front.png", (380, 60, 660, 320), "c01_head.png")]
tiles = []
for src, box, name in JOBS:
    im = Image.open(HD / src).convert("RGBA").crop(box)
    bg = Image.new("RGBA", im.size, (150, 150, 150, 255))
    bg.alpha_composite(im)
    bg.convert("RGB").save(W / name)
