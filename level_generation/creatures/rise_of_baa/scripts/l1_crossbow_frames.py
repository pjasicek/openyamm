#!/usr/bin/env python3
"""Lane L1, 2026-12-11 (crossbowman crossbow prop masters): an enlarged sheet of the crossbow as Maestro's frames show
it (xm1004 standing views 0-4 and attack frames, xm1006 standing view 2), boxes read off the frames, x4 nearest, on
grey 128, labelled. Writes rob_crossbowman_claude/references_hd/prop_crossbow/raw/native_crossbow_frames.png.

    python3 l1_crossbow_frames.py
"""
from pathlib import Path

from PIL import Image, ImageDraw

C = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures")
N = C / "rise_of_baa/native"
OUT = C / "rob_crossbowman_claude/references_hd/prop_crossbow/raw"
OUT.mkdir(parents=True, exist_ok=True)
CROPS = [
    ("xm1004 view 0", N / "xm1004/standing_views.png", (90, 120, 200, 260)),
    ("xm1004 view 1", N / "xm1004/standing_views.png", (280, 130, 420, 260)),
    ("xm1004 view 2", N / "xm1004/standing_views.png", (480, 140, 610, 260)),
    ("xm1004 view 3", N / "xm1004/standing_views.png", (610, 160, 720, 260)),
    ("xm1006 view 2", N / "xm1006/standing_views.png", (420, 150, 600, 270)),
    ("xm1004 attack 3", N / "xm1004/attack_front.png", (380, 50, 540, 140)),
    ("xm1004 attack 4", N / "xm1004/attack_front.png", (550, 70, 700, 140)),
    ("xm1004 attack 1", N / "xm1004/attack_front.png", (230, 50, 360, 170)),
]
S = 4
tiles = []
for label, f, box in CROPS:
    im = Image.open(f).convert("RGBA").crop(box)
    bg = Image.new("RGBA", im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    t = bg.resize((im.width * S, im.height * S), Image.NEAREST).convert("RGB")
    lab = Image.new("RGB", (t.width, t.height + 24), (30, 30, 30))
    lab.paste(t, (0, 24))
    ImageDraw.Draw(lab).text((4, 4), label, fill=(240, 240, 240))
    tiles.append(lab)
cols = 4
rows = [tiles[i:i + cols] for i in range(0, len(tiles), cols)]
W = max(sum(t.width for t in r) + 8 * (len(r) - 1) for r in rows)
H = sum(max(t.height for t in r) for r in rows) + 8 * (len(rows) - 1)
sheet = Image.new("RGB", (W, H), (20, 20, 20))
y = 0
for r in rows:
    x = 0
    for t in r:
        sheet.paste(t, (x, y))
        x += t.width + 8
    y += max(t.height for t in r) + 8
sheet.save(OUT / "native_crossbow_frames.png")
print(OUT / "native_crossbow_frames.png", sheet.size)
