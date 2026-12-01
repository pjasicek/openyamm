#!/usr/bin/env python3
"""Join review/<prefix>_<view>.png into review/<prefix>_sheet.png. Usage: sheet.py <prefix> [views...]"""
import sys, os
from PIL import Image
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pre = sys.argv[1]; views = sys.argv[2:] or ['front', 'quarter', 'side', 'top', 'gun', 'leg']
ims = [Image.open(os.path.join(here, 'review', f'{pre}_{v}.png')).convert('RGB') for v in views]
w, h = ims[0].size; cols = 3 if len(ims) > 4 else 2
s = Image.new('RGB', (w * cols, h * ((len(ims) + cols - 1) // cols)), 'white')
for k, im in enumerate(ims):
    s.paste(im.resize((w, h)), ((k % cols) * w, (k // cols) * h))
s.save(os.path.join(here, 'review', f'{pre}_sheet.png')); print(os.path.join(here, 'review', f'{pre}_sheet.png'))
