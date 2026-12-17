import sys
import numpy as np
from PIL import Image

# usage: view.py in.png out.png [bg r g b] [crop x0 y0 x1 y1] [scale]
src = sys.argv[1]
out = sys.argv[2]
bg = (128, 128, 128)
if len(sys.argv) > 5:
    bg = tuple(int(v) for v in sys.argv[3:6])
a = np.array(Image.open(src).convert('RGBA')).astype(float)
al = a[..., 3:4] / 255.0
img = a[..., :3] * al + np.array(bg) * (1 - al)
im = Image.fromarray(img.astype(np.uint8))
if len(sys.argv) > 9:
    box = tuple(int(v) for v in sys.argv[6:10])
    im = im.crop(box)
if len(sys.argv) > 10:
    s = float(sys.argv[10])
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
im.save(out)
