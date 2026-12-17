#!/usr/bin/env python3
"""Reviewer 2: Maestro standing views (views 0-2 and 3-4) and attack frames, x2 nearest on grey, per tier."""
from pathlib import Path

from PIL import Image

NATIVE = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native")
WORK = Path(__file__).resolve().parent


def save(im, path, k):
    im = im.crop(im.getbbox())
    im = im.resize((im.width * k, im.height * k), Image.NEAREST)
    bg = Image.new("RGBA", im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    bg.convert("RGB").save(path)


for tier, xm in (("A", "xm1250"), ("B", "xm1251"), ("C", "xm1252")):
    sv = Image.open(NATIVE / xm / "standing_views.png").convert("RGBA")
    w = sv.width
    save(sv.crop((0, 0, w * 3 // 5, sv.height)), WORK / f"maestro_{tier}_v012.png", 2)
    save(sv.crop((w * 3 // 5, 0, w, sv.height)), WORK / f"maestro_{tier}_v34.png", 2)
    at = Image.open(NATIVE / xm / "attack_front.png").convert("RGBA")
    save(at, WORK / f"maestro_{tier}_attack.png", 1)
