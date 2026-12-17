#!/usr/bin/env python3
"""Lane L1, 2026-12-11 (item 15): the outlaw's hands as each tier's body masters show them, for L9's hand paint (the
mm6_thf rebuild's MPFB hands take their colour from the body set, toned to the face skin; no head view covers them):
the two hands of 01_front and the near hand of 03_left at 3x, on grey, per tier into head[/tier_x]/hands_ref.png.

    l1_outlaw_hands_ref.py
"""
from pathlib import Path

from PIL import Image

R = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_outlaw_claude/references_hd")
BOXES = [("01_front.png", (255, 685, 365, 815)), ("01_front.png", (675, 685, 785, 815)),
         ("03_left.png", (370, 690, 480, 840))]
for t in (".", "tier_b", "tier_c"):
    src = R if t == "." else R / t
    out = R / "head" if t == "." else R / "head" / t
    out.mkdir(parents=True, exist_ok=True)
    crops = []
    for name, box in BOXES:
        im = Image.open(src / name).convert("RGBA").crop(box)
        crops.append(im.resize((im.width * 3, im.height * 3), Image.LANCZOS))
    sheet = Image.new("RGBA", (sum(c.width for c in crops) + 10 * 4, max(c.height for c in crops) + 20),
                      (128, 128, 128, 255))
    x = 10
    for c in crops:
        sheet.alpha_composite(c, (x, 10))
        x += c.width + 10
    sheet.save(out / "hands_ref.png")
    print(out / "hands_ref.png", sheet.size)
