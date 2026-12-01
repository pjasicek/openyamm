#!/usr/bin/env python3
"""Join review/_<prefix>_*.png tiles (sorted by creation order in the shots list) into review/<prefix>_sheet.png."""
import sys, glob, os
from PIL import Image
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pre = sys.argv[1]; cols = int(sys.argv[2]) if len(sys.argv) > 2 else 4
paths = sorted(glob.glob(os.path.join(here, 'review', f'_{pre}_*.png')), key=os.path.getmtime)
ims = [Image.open(p).convert('RGB') for p in paths]
w, h = ims[0].size
rows = (len(ims) + cols - 1) // cols
S = Image.new('RGB', (w * cols, h * rows), 'white')
for i, im in enumerate(ims):
    S.paste(im, ((i % cols) * w, (i // cols) * h))
S.save(os.path.join(here, 'review', f'{pre}_sheet.jpg'), quality=90)
for p in paths:
    os.remove(p)
print('SHEET', pre, len(ims))
