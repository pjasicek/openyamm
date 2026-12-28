"""cut.py <png> <x0> <y0> <x1> <y1> <out>: part of a board, in fractions of its size."""
import sys
from PIL import Image
i=Image.open(sys.argv[1]).convert('RGB'); a=[float(x) for x in sys.argv[2:6]]
i.crop((int(a[0]*i.width),int(a[1]*i.height),int(a[2]*i.width),int(a[3]*i.height))).save(sys.argv[6]); print(i.size)
