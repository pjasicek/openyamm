#!/usr/bin/env python3
"""Side-by-side sheet from glb_close.py renders: one row per spot, one column per label and mode (labels on top).
Usage: pair_sheet.py <label,label,...> <mode,mode> <out file> [spot,...] [--scale S]"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parents[1]; R = HERE / 'review' / 'glbclose'
labels, modes, out = sys.argv[1].split(','), sys.argv[2].split(','), sys.argv[3]
spots = sys.argv[4].split(',') if len(sys.argv) > 4 and sys.argv[4] else sorted({p.name[len(labels[0]) + 1:-8] for p in R.glob(f'{labels[0]}_*_tex.png')})
cols = [(lab, m) for m in modes for lab in labels]
S = Image.open(R / f'{labels[0]}_{spots[0]}_{modes[0]}.png').size[0]
sheet = Image.new('RGB', (S * len(cols), (S + 22) * len(spots)), (20, 20, 20)); d = ImageDraw.Draw(sheet)
for i, s in enumerate(spots):
    for j, (lab, mode) in enumerate(cols):
        sheet.paste(Image.open(R / f'{lab}_{s}_{mode}.png').convert('RGB'), (j * S, i * (S + 22) + 22))
        d.text((j * S + 6, i * (S + 22) + 5), f'{s}  {lab} {mode}', fill=(240, 230, 140))
sheet.save(HERE / 'review' / out, quality=88); print('SHEET', out, sheet.size)
