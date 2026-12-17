#!/usr/bin/env python3
"""Lane L1, 2026-12-11 (crossbowman helmet paint masters, item 4): for each of L6's render folders (a_head, b_head,
c_head, c_bust in rob_crossbowman_claude/work/l6b/renders_v2/) copies the renders, ID masks and cameras.json into
rob_crossbowman_claude/references_hd/helmets/<folder>/base_views/ and writes grey_<view>.png (render over flat grey
128, no alpha: Codex's inputs). Also writes helmets/maestro_<x>_heads.png: the top band of Maestro's standing views
(the heads and helmets), x3 nearest, for xm1004, xm1005, xm1006.

    python3 l1_xbow_helm_prep.py
"""
import shutil
from pathlib import Path

from PIL import Image

C = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures")
R = C / "rob_crossbowman_claude/work/l6b/renders_v2"
T = C / "rob_crossbowman_claude/references_hd/helmets"
VIEWS = ("00_three_quarter", "01_front", "02_back", "03_left", "04_right")
for folder in ("a_head", "b_head", "c_head", "c_bust"):
    out = T / folder / "base_views"
    out.mkdir(parents=True, exist_ok=True)
    (T / folder / "raw").mkdir(exist_ok=True)
    shutil.copy(R / folder / "cameras.json", out / "cameras.json")
    for v in VIEWS:
        for suffix in ("", "_id"):
            shutil.copy(R / folder / f"{v}{suffix}.png", out / f"{v}{suffix}.png")
        im = Image.open(R / folder / f"{v}.png").convert("RGBA")
        bg = Image.new("RGBA", im.size, (128, 128, 128, 255))
        bg.alpha_composite(im)
        bg.convert("RGB").save(out / f"grey_{v}.png")
    print(out)
for x, band in (("xm1004", 120), ("xm1005", 120), ("xm1006", 140)):
    im = Image.open(C / "rise_of_baa/native" / x / "standing_views.png").convert("RGBA")
    im = im.crop((0, 0, im.width, band))
    bg = Image.new("RGBA", im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    bg = bg.resize((im.width * 3, im.height * 3), Image.NEAREST)
    bg.convert("RGB").save(T / f"maestro_{x}_heads.png")
    print(T / f"maestro_{x}_heads.png", bg.size)
