#!/usr/bin/env python3
"""Enlarge Maestro standing views (nearest x3, two halves) and attack frames (x1) on grey for reviewing."""
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
NATIVE = HERE.parents[3] / "rise_of_baa" / "native"


def on_grey(im):
    bg = Image.new("RGBA", im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    return bg.convert("RGB")


for xm in ["xm1049", "xm1050", "xm1051"]:
    sv = Image.open(NATIVE / xm / "standing_views.png").convert("RGBA")
    half = sv.width // 2
    for i, box in enumerate([(0, 0, half + 40, sv.height), (half - 40, 0, sv.width, sv.height)]):
        c = sv.crop(box)
        on_grey(c.resize((c.width * 3, c.height * 3), Image.NEAREST)).save(HERE / f"maestro_{xm}_sv{i}.png")
    on_grey(Image.open(NATIVE / xm / "attack_front.png").convert("RGBA")).save(HERE / f"maestro_{xm}_attack.png")
