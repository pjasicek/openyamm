#!/usr/bin/env python3
"""Lane L6: Meshy thumbnails of a family's jobs side by side. Usage: l6_thumbs.py <family> <out png> <job> [<job> ...]"""
import sys
from pathlib import Path

from PIL import Image

CREATURES = Path(__file__).resolve().parents[2]
fam, out = sys.argv[1], sys.argv[2]
ims = [Image.open(CREATURES / f'rob_{fam}_claude' / 'meshy' / j / 'thumbnail_url.png').convert('RGB') for j in sys.argv[3:]]
s = Image.new('RGB', (sum(i.width for i in ims), max(i.height for i in ims)), (255, 255, 255))
x = 0
for i in ims:
    s.paste(i, (x, 0))
    x += i.width
s.save(out)
print('WROTE', out)
