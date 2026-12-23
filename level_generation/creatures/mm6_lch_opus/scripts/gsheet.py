"""gsheet.py <out.png> <picture:x0,y0,x1,y1> ... : crops of game pictures under one another"""
import sys
from PIL import Image
I = []
for a in sys.argv[2:]: f, b = a.rsplit(':', 1); I.append(Image.open(f).convert('RGB').crop(tuple(map(int, b.split(',')))))
S = Image.new('RGB', (max(i.width for i in I), sum(i.height for i in I))); y = 0
for i in I: S.paste(i, (0, y)); y += i.height
S.save(sys.argv[1])
