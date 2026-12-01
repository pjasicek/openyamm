#!/usr/bin/env python3
"""Before/after sheet of the jester rows: original Xeen sprite (Clouds image 10, the standing frame and the attack
frame) | old bestiary capture | new bestiary capture (output/xeen_site_monsters/<id>.png after the recapture).
The Mad Fool (11231) had no capture of its own before (no placed actor): its old body is shown by 11233 (Madman D, the
same MM6 madman model, mm6_pmn2, in the A skin; 11231 wore pmn2_b).
    before_after.py <before dir> <out jpg>"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[4]
SPRITES = ROOT / 'reference/mm4_5_world_of_xeen/unpacked/sprites/xeen/010.mon'
NEW = ROOT / 'output/xeen_site_monsters'
ROWS = [(11231, 'Mad Fool (Madmen B)', '11233.png', 'old body: Madman D capture (same mm6_pmn2)'),
        (11260, 'Polter-Fool (Spirits A)', '11260.png', 'old body: MM6 sheet ghost gst_a')]
CELL = 420


def fit(img, size=CELL):
    img = img.copy(); img.thumbnail((size, size), Image.LANCZOS if img.width > size else Image.NEAREST); return img


def sprite():
    f = Image.open(SPRITES / 'frame_0000.png').convert('RGBA'); f = f.crop(f.getbbox())
    k = max(1, min(CELL // f.width, CELL // f.height)); f = f.resize((f.width * k, f.height * k), Image.NEAREST)
    bg = Image.new('RGBA', f.size, (52, 52, 60, 255)); bg.alpha_composite(f); return fit(bg.convert('RGB'))


before, out = Path(sys.argv[1]), sys.argv[2]
sheet = Image.new('RGB', (CELL * 3 + 40, (CELL + 30) * len(ROWS) + 30), (30, 30, 36)); d = ImageDraw.Draw(sheet)
for x, t in ((10, 'original Xeen sprite (image 10)'), (CELL + 20, 'before (bestiary)'), (2 * CELL + 30, 'after (bestiary)')):
    d.text((x, 8), t, fill=(230, 230, 230))
for r, (mid, label, bfile, note) in enumerate(ROWS):
    y = 30 + r * (CELL + 30)
    cells = [sprite()]
    for p in (before / bfile, NEW / f'{mid}.png'):
        cells.append(fit(Image.open(p).convert('RGB')) if p.exists() else Image.new('RGB', (CELL, CELL), (80, 0, 0)))
    for c, img in enumerate(cells):
        sheet.paste(img, (10 + c * (CELL + 10) + (CELL - img.width) // 2, y + 18 + (CELL - img.height) // 2))
    d.text((10, y + 2), f'{mid} {label}; {note}', fill=(255, 220, 120))
sheet.save(out, quality=88); print('WROTE', out)
