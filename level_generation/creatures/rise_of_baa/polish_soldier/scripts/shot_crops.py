#!/usr/bin/env python3
"""The same pixel box from several viewer shots, scaled up side by side.
Usage: shot_crops.py <out png> <x0,y0,x1,y1> <scale> <png>..."""
import sys

from PIL import Image

out, box, sc = sys.argv[1], [int(v) for v in sys.argv[2].split(',')], int(sys.argv[3])
ims = [Image.open(p).convert('RGB').crop(box) for p in sys.argv[4:]]
ims = [im.resize((im.width * sc, im.height * sc), Image.NEAREST) for im in ims]
sheet = Image.new('RGB', (sum(im.width + 6 for im in ims), ims[0].height), (255, 0, 255))
x = 0
for im in ims:
    sheet.paste(im, (x, 0)); x += im.width + 6
sheet.save(out)
print('CROPS', out, sheet.size)
