#!/usr/bin/env python3
"""Join review/_<prefix>_*.png tiles (views.py) into review/<prefix>_sheet.png and delete the tiles."""
import sys, glob, os
from PIL import Image
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pre = sys.argv[1]
order = ['front', 'quarter', 'side', 'top', 'back']
paths = [os.path.join(here, 'review', f'_{pre}_{n}.png') for n in order]
ims = [Image.open(p) for p in paths]
w, h = ims[0].size
S = Image.new('RGB', (w * 3, h * 2), 'white')
for i, im in enumerate(ims):
    S.paste(im, ((i % 3) * w, (i // 3) * h))
S.save(os.path.join(here, 'review', f'{pre}_sheet.png'))
for p in paths:
    os.remove(p)
