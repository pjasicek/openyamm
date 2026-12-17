#!/usr/bin/env python3
"""Lane L6: crop rows of a grip_sheet.py PNG (24 px header, rows of <h> px) and upscale them, for a close look.
Usage: l6_sheet_rows.py <sheet png> <out png> <row index> [...] [--h 240] [--scale 2]"""
import sys

from PIL import Image

args = [a for a in sys.argv[1:] if not a.startswith('--')]
opts = dict(a[2:].split('=') for a in sys.argv[1:] if a.startswith('--'))
h, sc = int(opts.get('h', 240)), float(opts.get('scale', 2))
im = Image.open(args[0])
rows = [int(x) for x in args[2:]]
out = Image.new('RGB', (im.width, h * len(rows)))
for i, r in enumerate(rows):
    out.paste(im.crop((0, 24 + r * h, im.width, 24 + (r + 1) * h)), (0, i * h))
out = out.resize((int(out.width * sc), int(out.height * sc)), Image.Resampling.LANCZOS)
out.save(args[1])
print('wrote', args[1], out.size)
