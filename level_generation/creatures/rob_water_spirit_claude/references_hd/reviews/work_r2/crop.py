import sys
import numpy as np
from PIL import Image

# usage: crop.py src out x0 y0 x1 y1 scale [bg]
src, out = sys.argv[1], sys.argv[2]
x0, y0, x1, y1 = (int(v) for v in sys.argv[3:7])
s = float(sys.argv[7])
bg = sys.argv[8] if len(sys.argv) > 8 else 'magenta'
im = Image.open(src).convert('RGBA').crop((x0, y0, x1, y1))
col = {'magenta': (255, 0, 255, 255), 'grey': (128, 128, 128, 255), 'white': (255, 255, 255, 255)}[bg]
base = Image.new('RGBA', im.size, col)
base.alpha_composite(im)
base = base.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
base.convert('RGB').save(out)
