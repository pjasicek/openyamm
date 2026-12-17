"""Mean absolute difference (0-255) of two RGB images over the pixels where they differ from either's border fill;
also writes a side-by-side crop. Args: <a png> <b png> <out png> [x0 y0 x1 y1]"""
import sys
import numpy as np
from PIL import Image

A = Image.open(sys.argv[1]).convert('RGB'); B = Image.open(sys.argv[2]).convert('RGB').resize(A.size)
a = np.asarray(A).astype(float); b = np.asarray(B).astype(float)
d = np.abs(a - b).mean(2)
print('DIFF mean', round(float(d.mean()), 2), 'p90', round(float(np.percentile(d, 90)), 2), 'share > 20:', round(float((d > 20).mean()), 4))
box = tuple(int(x) for x in sys.argv[4:8]) if len(sys.argv) > 7 else (0, 0) + A.size
ca, cb = A.crop(box), B.crop(box)
out = Image.new('RGB', (ca.width * 2, ca.height)); out.paste(ca, (0, 0)); out.paste(cb, (ca.width, 0))
out.save(sys.argv[3])
