#!/usr/bin/env python3
"""Contact sheet: sheet.py out.jpg a.png b.png ...  (3 columns, 640 px cells)"""
import sys
from PIL import Image
out, files = sys.argv[1], sys.argv[2:]
W = 640
ims = []
for f in files:
    im = Image.open(f).convert('RGB')
    im = im.resize((W, round(im.height * W / im.width)))
    ims.append(im)
cols = 3 if len(ims) > 4 else 2
rows = (len(ims) + cols - 1) // cols
H = max(i.height for i in ims)
sheet = Image.new('RGB', (cols * W, rows * H), (20, 20, 20))
for n, im in enumerate(ims):
    sheet.paste(im, ((n % cols) * W, (n // cols) * H))
sheet.save(out, quality=82)
