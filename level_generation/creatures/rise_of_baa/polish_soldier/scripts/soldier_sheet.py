#!/usr/bin/env python3
"""Soldier emblem before/after sheet (rob_POLISH): per tier (A, B) the installed v3 and the candidate in the viewer at
the chest front and three-quarter cameras, then Maestro's front stand frame (chest crop, scaled up).
Usage: soldier_sheet.py <tag> <out png>"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

R = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa')
W_ = R / 'polish_soldier/work'
tag, out = sys.argv[1], Path(sys.argv[2])
H = 440
MAESTRO = {'a': ('xm1205', 'Soldier of Baa 703', (55, 55, 190, 180)),
           'b': ('xm1206', 'Guard of Baa 704', (45, 55, 180, 180))}


def tile(im, cap):
    im = im.convert('RGB')
    im = im.resize((round(im.width * H / im.height), H), Image.LANCZOS)
    t = Image.new('RGB', (im.width, H + 22), (24, 24, 24))
    t.paste(im, (0, 22))
    ImageDraw.Draw(t).text((4, 5), cap, fill=(235, 235, 235))
    return t


rows = []
for t in 'ab':
    tiles = []
    for cam in ('chest_f', 'chest_q'):
        for name, lab in (('v3', 'installed v3'), (tag, 'polish ' + tag)):
            tiles.append(tile(Image.open(W_ / f'shots_{name}/{t}/{cam}.png'), f'{t.upper()} {cam}: {lab}'))
    xm, title, box = MAESTRO[t]
    fr = Image.open(R / f'native/{xm}/stand/{xm}sa0.png').convert('RGBA')
    bg = Image.new('RGBA', fr.size, (0, 0, 0, 255))
    fr = Image.alpha_composite(bg, fr).crop(box)
    fr = fr.resize((fr.width * 3, fr.height * 3), Image.NEAREST)
    tiles.append(tile(fr, f'Maestro {xm} ({title}), front stand frame'))
    row = Image.new('RGB', (sum(x.width + 6 for x in tiles), H + 22), (24, 24, 24))
    x = 0
    for im in tiles:
        row.paste(im, (x, 0)); x += im.width + 6
    rows.append(row)
sheet = Image.new('RGB', (max(r.width for r in rows), sum(r.height + 8 for r in rows)), (24, 24, 24))
y = 0
for r in rows:
    sheet.paste(r, (0, y)); y += r.height + 8
sheet.save(out)
print('SHEET', out, sheet.size)
