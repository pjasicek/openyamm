#!/usr/bin/env python3
"""Lane L1, 2026-12-11 (item 16): review sheet of the outlaw's dagger masters beside Maestro's xm1208 attack frames.

    l1_dagger_sheet.py <out.png>
"""
import sys

from PIL import Image, ImageDraw

C = "/home/pjasicek/github/OpenYAMM/level_generation/creatures"
D = f"{C}/rob_outlaw_claude/references_hd/prop_dagger"
N = f"{C}/rise_of_baa/work_l1/fix/xm1208_dagger_frames.png"
TH = 1000
nat = Image.open(N).convert("RGBA")
nat = nat.resize((int(nat.width * TH / nat.height), TH))
sheet = Image.new("RGBA", (2 * 500 + 20 + nat.width, TH + 30), (128, 128, 128, 255))
d = ImageDraw.Draw(sheet)
for k, (name, label) in enumerate((("01_profile.png", "dagger 01_profile"), ("02_front.png", "dagger 02_front"))):
    im = Image.open(f"{D}/{name}").convert("RGBA").resize((500, TH))
    sheet.alpha_composite(im, (k * 500, 30))
    d.text((k * 500 + 8, 8), label + " (4096 px/m)", fill=(255, 255, 255, 255))
sheet.alpha_composite(nat, (1020, 30))
d.text((1028, 8), "Maestro xm1208 attack frames", fill=(255, 255, 255, 255))
sheet.save(sys.argv[1])
print(sys.argv[1], sheet.size)
