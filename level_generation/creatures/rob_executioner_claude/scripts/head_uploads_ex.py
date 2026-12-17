#!/usr/bin/env python3
"""Provisional head-set retexture views for the Executioner (no head turnaround masters yet: L1 makes them later):
the head of each prepared body upload (01 front, 02 back, 03 left, 04 right; HD masters, never native art), cropped
from the top of the figure's alpha box down to FRAC of its height, the band's own alpha box squared with a margin,
resized to 1024. Args: <uploads dir> <out dir> [FRAC, default 0.2] -> <out>/0N_*.png and a sheet"""
import sys
from pathlib import Path
from PIL import Image
U, O = Path(sys.argv[1]), Path(sys.argv[2]); O.mkdir(parents=True, exist_ok=True)
FRAC = float(sys.argv[3]) if len(sys.argv) > 3 else 0.2
names = ('01_front', '02_back', '03_left', '04_right'); outs = []
for n in names:
    im = Image.open(U / f'{n}.png').convert('RGBA')
    b = im.getchannel('A').point(lambda v: 255 if v >= 16 else 0).getbbox()
    yb = b[1] + round((b[3] - b[1]) * FRAC)
    band = im.crop((0, b[1], im.size[0], yb))
    bb = band.getchannel('A').point(lambda v: 255 if v >= 16 else 0).getbbox()
    cx = (bb[0] + bb[2]) / 2; side = max(bb[2] - bb[0], yb - b[1]) * 1.08
    y0 = b[1] - 0.04 * side
    crop = im.crop((round(cx - side / 2), round(y0), round(cx + side / 2), round(y0 + side)))
    crop = crop.resize((1024, 1024), Image.LANCZOS)
    crop.save(O / f'{n}.png'); outs.append(crop)
sheet = Image.new('RGBA', (1024 * 4, 1024), (70, 70, 70, 255))
for i, c in enumerate(outs):
    sheet.paste(c, (1024 * i, 0), c)
sheet.resize((1024, 256)).save(O / 'sheet.png')
print('HEADUP', FRAC, [str(O / f'{n}.png') for n in names])
