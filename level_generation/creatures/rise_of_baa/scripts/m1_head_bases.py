#!/usr/bin/env python3
"""Lane M1 (T2R, 2026-12-12): the base head views in the four directions the head retexture uses, as l1_head17_prep.py
did for item 17: rise_of_baa/work_l1/head_bases/<name>/ 01_front, 02_back, 03_left (faces IMAGE LEFT), 04_right
(faces IMAGE RIGHT). Where the base has one profile only, the other side is that profile mirrored (the head mesh is
near symmetric; the paint follows the mirrored outline).

    python3 m1_head_bases.py <name>          (a key of BASES below)
"""
import sys
from pathlib import Path

from PIL import Image, ImageOps

C = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures")
HB = C / "rise_of_baa/work_l1/head_bases"

# name: (source dir, {view: (file, mirrored)})
BASES = {
    # mm7_m150 v2 head (the installed mesh's head set, retextured from references_head/v2); profile faces IMAGE RIGHT
    "mm7_m150_v2": (C / "mm7_m150_claude/references_head/v2",
                    {"01_front": ("00_front.png", False), "02_back": ("03_back.png", False),
                     "03_left": ("02_profile.png", True), "04_right": ("02_profile.png", False)}),
    # mm7_m414 head (helmet, crest and collar are on the head set); profile faces IMAGE RIGHT
    "mm7_m414_claude": (C / "mm7_m414_claude/references_head",
                        {"01_front": ("01_front.png", False), "02_back": ("03_back.png", False),
                         "03_left": ("02_profile.png", True), "04_right": ("02_profile.png", False)}),
    # mm7_m262 head: profile faces IMAGE RIGHT (drawn smaller than the front, as the base's head retexture got it)
    "mm7_m262_claude": (C / "mm7_m262_claude/references_head",
                        {"01_front": ("00_front.png", False), "02_back": ("03_back.png", False),
                         "03_left": ("02_profile.png", True), "04_right": ("02_profile.png", False)}),
    # mm6_djn head: its only profile, 02_left.png, faces IMAGE RIGHT (so it is 04_right; mirrored for 03_left)
    "mm6_djn_claude": (C / "mm6_djn_claude/references_head",
                       {"01_front": ("00_front.png", False), "02_back": ("03_back.png", False),
                        "03_left": ("02_left.png", True), "04_right": ("02_left.png", False)}),
    # mm7_m398 (skull and helmet) and mm7_m438 heads: both profiles, as mm7_m470
    "mm7_m398_claude": (C / "mm7_m398_claude/references_head",
                        {"01_front": ("01_front.png", False), "02_back": ("03_back.png", False),
                         "03_left": ("02_left.png", False), "04_right": ("04_right.png", False)}),
    "mm7_m438_claude": (C / "mm7_m438_claude/references_head",
                        {"01_front": ("01_front.png", False), "02_back": ("03_back.png", False),
                         "03_left": ("02_left.png", False), "04_right": ("04_right.png", False)}),
    # the monk (mm6_mnk1): B1's renders of the hood with the recessed face grafted inside (2026-12-12; clay, no paint);
    # 03_left faces IMAGE LEFT (yaw +90), 04_right IMAGE RIGHT
    "rob_monk_hood": (C / "rob_monk_claude/references_hd/head_renders",
                      {"01_front": ("01_front.png", False), "02_back": ("02_back.png", False),
                       "03_left": ("03_left.png", False), "04_right": ("04_right.png", False)}),
    # mm7_m470 head: both profiles exist (02_left faces IMAGE LEFT, 04_right IMAGE RIGHT)
    "mm7_m470_claude": (C / "mm7_m470_claude/references_head",
                        {"01_front": ("01_front.png", False), "02_back": ("03_back.png", False),
                         "03_left": ("02_left.png", False), "04_right": ("04_right.png", False)}),
}


def main() -> None:
    name = sys.argv[1]
    src, views = BASES[name]
    d = HB / name
    d.mkdir(parents=True, exist_ok=True)
    for v, (f, mirror) in views.items():
        im = Image.open(src / f)
        (ImageOps.mirror(im) if mirror else im).save(d / f"{v}.png")
        print(d / f"{v}.png", im.size)


main()
