"""Small JPEG for the fix log: fixpic.py out.jpg in.png x0,y0,x1,y1 [max width]"""
import sys
from PIL import Image
o, i, b = sys.argv[1:4]; w = int(sys.argv[4]) if len(sys.argv) > 4 else 1000; im = Image.open(i).convert('RGB'); b = tuple(int(x) for x in b.split(',')) if b != 'all' else (0, 0, *im.size); im = im.crop(b); im.thumbnail((w, w)); im.save(o, quality=82); print(o, im.size)
