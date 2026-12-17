#!/usr/bin/env python3
"""Close-up crops of the spider polish at full viewer resolution: per tier, r5 and the new shot side by side for the
abdomen (abd_r) and a leg and the head (head_q). Usage: spider_zoom.py <new tag> <out png>"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

N = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_spider_claude/n')
tag, out = sys.argv[1], Path(sys.argv[2])
# (camera, crop box in fractions)
CROPS = [('abd_r', (0.10, 0.0, 0.60, 0.55)), ('head_q', (0.30, 0.25, 0.80, 0.80)), ('abd_r', (0.55, 0.15, 1.0, 0.85))]
rows = []
for model in ('spider_a', 'spider_b', 'spider_c'):
    tiles = []
    for cam, (x0, y0, x1, y1) in CROPS:
        for t in ('r5', tag):
            im = Image.open(N / f'review/shots_{t}/{model}/{cam}.png').convert('RGB')
            w, h = im.size
            c = im.crop((int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h)))
            c = c.resize((round(c.width * 330 / c.height), 330), Image.LANCZOS)
            tiles.append((c, f'{model} {cam} {"installed r5" if t == "r5" else "polish"}'))
    row = Image.new('RGB', (sum(c.width + 6 for c, _ in tiles), 352), (24, 24, 24))
    d = ImageDraw.Draw(row)
    x = 0
    for c, cap in tiles:
        row.paste(c, (x, 20)); d.text((x + 4, 4), cap, fill=(230, 230, 230)); x += c.width + 6
    rows.append(row)
W = max(r.width for r in rows)
sheet = Image.new('RGB', (W, sum(r.height + 8 for r in rows)), (24, 24, 24))
y = 0
for r in rows:
    sheet.paste(r, (0, y)); y += r.height + 8
sheet.save(out)
print('ZOOM', out, sheet.size)
