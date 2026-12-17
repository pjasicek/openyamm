#!/usr/bin/env python3
"""Contact sheet of viewer shots (labelled with their file names), for reading several at once.

    shots_sheet.py <out.png> <columns> <cell width> <png> [<png> ...]"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

out, cols, cw = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
paths = [Path(p) for p in sys.argv[4:]]
ims = [Image.open(p).convert('RGB') for p in paths]
ch = max(int(im.height * cw / im.width) for im in ims)
rows = (len(ims) + cols - 1) // cols
sheet = Image.new('RGB', (cols * cw, rows * (ch + 18)), (30, 30, 30))
d = ImageDraw.Draw(sheet)
for i, (p, im) in enumerate(zip(paths, ims)):
    x, y = (i % cols) * cw, (i // cols) * (ch + 18)
    sheet.paste(im.resize((cw, int(im.height * cw / im.width)), Image.LANCZOS), (x, y + 18))
    d.text((x + 4, y + 3), p.stem, fill=(255, 255, 160))
Path(out).parent.mkdir(parents=True, exist_ok=True)
sheet.save(out)
print('WROTE', out, sheet.size)
