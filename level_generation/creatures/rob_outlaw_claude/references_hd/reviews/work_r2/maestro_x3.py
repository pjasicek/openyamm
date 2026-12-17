#!/usr/bin/env python3
"""Nearest x3 enlargements of Maestro standing_views and attack_front on a grey background (reviewer 2)."""
from pathlib import Path

from PIL import Image

N = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native")
W = Path(__file__).resolve().parent
for t, xm in (("A", "xm1208"), ("B", "xm1209"), ("C", "xm1210")):
    for name in ("standing_views", "attack_front"):
        im = Image.open(N / xm / f"{name}.png").convert("RGBA")
        bb = im.getbbox()
        im = im.crop(bb)
        im = im.resize((im.width * 3, im.height * 3), Image.NEAREST)
        bg = Image.new("RGBA", im.size, (170, 190, 170, 255))
        bg.alpha_composite(im)
        bg.convert("RGB").save(W / f"maestro_{t}_{name}.png")
        print(t, name, bg.size)
