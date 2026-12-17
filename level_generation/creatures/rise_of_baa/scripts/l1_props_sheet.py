#!/usr/bin/env python3
"""Lane L1, 2026-12-11: review sheet of the Blender prop masters (dwarf hammer, goblin flail) beside the Maestro
attack frames they follow, over grey 128.

    l1_props_sheet.py <out.png>
"""
import sys

from PIL import Image, ImageDraw

C = "/home/pjasicek/github/OpenYAMM/level_generation/creatures"
H = f"{C}/rob_dwarf_claude/references_hd/prop_hammer"
F = f"{C}/rob_brute_goblin_claude/references_hd/prop_flail"
N = f"{C}/rise_of_baa/work_l1/fix"
tiles = [(f"{H}/01_profile.png", "hammer 01_profile"), (f"{H}/02_front.png", "hammer 02_front"),
         (f"{F}/01_profile.png", "flail 01_profile"), (f"{F}/02_front.png", "flail 02_front")]
TH = 900
sheet = Image.new("RGBA", (4 * 450 + 2 * 470, TH + 40 + 520), (128, 128, 128, 255))
d = ImageDraw.Draw(sheet)
for k, (p, label) in enumerate(tiles):
    im = Image.open(p).convert("RGBA").resize((450, TH))
    sheet.alpha_composite(im, (k * 450, 30))
    d.text((k * 450 + 8, 8), label, fill=(255, 255, 255, 255))
x = 4 * 450 + 20
for p, label in ((f"{F}/03_link.png", "flail 03_link"), (f"{F}/04_ball.png", "flail 04_ball")):
    im = Image.open(p).convert("RGBA").resize((440, 440))
    sheet.alpha_composite(im, (x, 30))
    d.text((x + 8, 8), label, fill=(255, 255, 255, 255))
    x += 470
y = TH + 60
x = 0
for p, label in ((f"{N}/xm1031_frames.png", "Maestro xm1031 (dwarf)"), (f"{N}/xm1073_frames.png", "Maestro xm1073/74 (goblin)")):
    im = Image.open(p).convert("RGBA")
    s = min(480 / im.height, (sheet.width / 2 - 20) / im.width)
    im = im.resize((int(im.width * s), int(im.height * s)))
    sheet.alpha_composite(im, (x, y + 20))
    d.text((x + 8, y), label, fill=(255, 255, 255, 255))
    x += sheet.width // 2
sheet.save(sys.argv[1])
print(sys.argv[1], sheet.size)
