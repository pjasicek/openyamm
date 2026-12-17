#!/usr/bin/env python3
"""Before/after sheet of the spider texture polish: per tier (A rob_spider, B and C rob_spider_widow), the installed
r5 viewer shot and the new one for three cameras (three-quarter, abdomen from behind, head), then Maestro's standing
views of the tier. Usage: spider_sheet.py <new tag, e.g. s5> <out png> [cameras, default st_q,abd_r,head_q]"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

N = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_spider_claude/n')
NATIVE = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native')
tag, out = sys.argv[1], Path(sys.argv[2])
cams = (sys.argv[3] if len(sys.argv) > 3 else 'st_q,abd_r,head_q').split(',')
TIERS = [('spider_a', 'A Wolf Spider (rob_spider)', 'xm1202'), ('spider_b', 'B Dread Spider (widow)', 'xm1203'),
         ('spider_c', 'C Black Widow (widow)', 'xm1204')]
H = 300


def fit(im, h):
    return im.resize((max(1, round(im.width * h / im.height)), h), Image.LANCZOS)


blocks = []
for model, label, xm in TIERS:
    tiles = []
    for cam in cams:
        for t, cap in (('r5', 'installed r5'), (tag, 'polish')):
            im = fit(Image.open(N / f'review/shots_{t}/{model}/{cam}.png').convert('RGB'), H)
            tiles.append((im, f'{label}: {cap}, {cam}'))
    W = sum(im.width + 8 for im, _ in tiles)
    m = Image.open(NATIVE / xm / 'standing_views.png').convert('RGB')
    m = m.resize((W, round(m.height * W / m.width)), Image.LANCZOS)
    blk = Image.new('RGB', (W, H + 22 + m.height + 8), (24, 24, 24))
    d = ImageDraw.Draw(blk)
    x = 0
    for im, cap in tiles:
        blk.paste(im, (x, 22)); d.text((x + 4, 5), cap, fill=(230, 230, 230)); x += im.width + 8
    blk.paste(m, (0, H + 22 + 4))
    blocks.append(blk)
W = max(b.width for b in blocks)
sheet = Image.new('RGB', (W, sum(b.height + 12 for b in blocks)), (24, 24, 24))
y = 0
for b in blocks:
    sheet.paste(b, (0, y)); y += b.height + 12
sheet.save(out)
print('SHEET', out, sheet.size)
