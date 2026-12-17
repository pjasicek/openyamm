"""Crop one row of a grip sheet at full size: crop_row.py <sheet png> <y0> <y1> <out png>."""
import sys

from PIL import Image

src, y0, y1, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
Image.open(src).crop((0, y0, 1600, y1)).save(out)
print(out)
