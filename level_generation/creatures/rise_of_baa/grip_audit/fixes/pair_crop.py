#!/usr/bin/env python3
"""Side by side crops of one row of a before/after grip sheet pair at full size, for reading a small change.
Usage: pair_crop.py <before sheet> <after sheet> <row 0..> <out png> [views, default 0,1,2,3]
A sheet row is 368 px (36 px label + 4 views of 400 x 330) below a 62 px title band."""
import sys

from PIL import Image

a, b = Image.open(sys.argv[1]).convert('RGB'), Image.open(sys.argv[2]).convert('RGB')
row = int(sys.argv[3])
views = [int(x) for x in (sys.argv[5] if len(sys.argv) > 5 else '0,1,2,3').split(',')]
y0 = 26 + row * 368
out = Image.new('RGB', (400 * len(views), 2 * 368 + 8), (20, 20, 24))
for k, v in enumerate(views):
    out.paste(a.crop((v * 400, y0, v * 400 + 400, y0 + 368)), (k * 400, 0))
    out.paste(b.crop((v * 400, y0, v * 400 + 400, y0 + 368)), (k * 400, 376))
out.save(sys.argv[4])
print('WROTE', sys.argv[4], out.size)
