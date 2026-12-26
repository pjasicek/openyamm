"""Head crop of a padded pose-A frame for the head pass: box from the face ellipse, enlarged 3x.

usage: python men_mm6/head_box.py <letter> <frame.png> <out.png>      # prints the box x0,y0,x1,y1
"""
import json
import sys
from PIL import Image

m, src, out = sys.argv[1:4]
cx, cy, rx, ry = json.load(open('work/men_mm6/face_rigid.json'))[m]
box = (cx - 170, 40, cx + 170, cy + 200)
im = Image.open(src).convert('RGB').crop(box)
im.resize((im.width * 3, im.height * 3), Image.LANCZOS).save(out)
print(','.join(map(str, box)))
