#!/usr/bin/env python3
"""Side-by-side sheet of glb_close renders: rows = spots, columns = labels.
Usage: pair_sheet2.py <out.png> <mode tex|clay> <spot,spot,...|all> <label> [label ...]"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
D = Path(__file__).resolve().parents[1] / 'review/glbclose'
out, mode, spots, labels = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
if spots == 'all':
    spots = sorted({p.name[len(labels[0]) + 1:-len(mode) - 5] for p in D.glob(f'{labels[0]}_*_{mode}.png')})
else:
    spots = spots.split(',')
W = 360
sheet = Image.new('RGB', (W * len(labels), (W + 18) * len(spots)), (20, 20, 20)); d = ImageDraw.Draw(sheet)
for r, s in enumerate(spots):
    for c, l in enumerate(labels):
        p = D / f'{l}_{s}_{mode}.png'
        if p.exists():
            sheet.paste(Image.open(p).convert('RGB').resize((W, W)), (c * W, r * (W + 18) + 18))
        d.text((c * W + 4, r * (W + 18) + 3), f'{l}  {s}', fill=(230, 230, 230))
sheet.save(out); print('SHEET', out, len(spots), 'rows')
