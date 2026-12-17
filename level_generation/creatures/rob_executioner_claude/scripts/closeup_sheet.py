#!/usr/bin/env python3
"""Sheet of hand close-ups (<tag>_<view>.png): one row per tag in the order the shots were made, columns front /
side / top. Args: <dir> <out png>"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
d = Path(sys.argv[1]); cols = ('front', 'side', 'top')
files = sorted(d.glob('*_front.png'), key=lambda p: p.stat().st_mtime)
rows = [p.name[:-len('_front.png')] for p in files]
W, H = 518, 382
sheet = Image.new('RGB', (W * 3, H * len(rows)), (30, 30, 30)); dr = ImageDraw.Draw(sheet)
for r, rn in enumerate(rows):
    for c, cn in enumerate(cols):
        p = d / f'{rn}_{cn}.png'
        if p.exists():
            sheet.paste(Image.open(p).convert('RGB').resize((W, H)), (c * W, r * H))
        dr.rectangle((c * W, r * H, c * W + 210, r * H + 18), fill=(0, 0, 0)); dr.text((c * W + 4, r * H + 3), f'{rn} / {cn}', fill=(255, 255, 255))
sheet.save(sys.argv[2]); print('SHEET', sys.argv[2])
