"""crop.py <in> <out> x0 y0 x1 y1 [scale]"""
import sys
from PIL import Image
a = sys.argv; b = tuple(map(int, a[3:7])); k = float(a[7]) if len(a) > 7 else 1; i = Image.open(a[1]).convert('RGB').crop(b); i.resize((int(i.width * k), int(i.height * k)), Image.LANCZOS).save(a[2])
