"""edges.py <out.png> <x0,y0,x1,y1> <scale> <base.png> <master.png>: master in grey, base's luminance edges in magenta."""
import sys
import numpy as np
from PIL import Image, ImageFilter

out, box, sc, bp, mp = sys.argv[1], [int(v) for v in sys.argv[2].split(',')], float(sys.argv[3]), sys.argv[4], sys.argv[5]
b = Image.open(bp).convert('RGBA').crop(box)
m = Image.open(mp).convert('RGBA').crop(box)
bg = Image.new('RGBA', m.size, (128, 128, 128, 255))
bg.alpha_composite(m)
mg = np.asarray(bg.convert('L').convert('RGB')).astype(np.float32)
bl = Image.new('RGBA', b.size, (0, 0, 0, 255))
bl.alpha_composite(b)
e = np.asarray(bl.convert('L').filter(ImageFilter.FIND_EDGES)).astype(np.float32)
mask = e > 40
mg[mask] = (255, 0, 255)
o = Image.fromarray(mg.astype(np.uint8))
o = o.resize((int(o.width * sc), int(o.height * sc)), Image.LANCZOS)
o.save(out)
