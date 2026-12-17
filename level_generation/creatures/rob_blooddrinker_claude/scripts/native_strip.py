"""Strip of one native sprite group's frames in one view direction (on grey, bottom-aligned, x2).
Usage: native_strip.py <set dir> <group> <view digit> <out png>"""
import sys
import glob
import os
from PIL import Image

d, group, view, out = sys.argv[1:5]
files = sorted(glob.glob(f'{d}/{group}/*{view}.png'))
ims = [Image.open(f).convert('RGBA') for f in files]
H = max(i.height for i in ims)
W = sum(i.width for i in ims) + 8 * len(ims)
sheet = Image.new('RGBA', (W, H), (110, 115, 125, 255))
x = 0
for i in ims:
    sheet.alpha_composite(i, (x, H - i.height))
    x += i.width + 8
sheet = sheet.resize((W * 2, H * 2), Image.NEAREST)
sheet.convert('RGB').save(out)
print([os.path.basename(f) for f in files])
