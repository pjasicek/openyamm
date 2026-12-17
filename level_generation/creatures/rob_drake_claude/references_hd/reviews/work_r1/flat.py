"""Composite masters on grey; optional crop. Usage: flat.py <in.png> <out.png> [x0 y0 x1 y1 scale]"""
import sys
from PIL import Image

src = Image.open(sys.argv[1]).convert("RGBA")
print(sys.argv[1], src.size)
bg = Image.new("RGBA", src.size, (128, 128, 128, 255))
bg.alpha_composite(src)
img = bg.convert("RGB")
if len(sys.argv) > 3:
    x0, y0, x1, y1 = (int(v) for v in sys.argv[3:7])
    img = img.crop((x0, y0, x1, y1))
    s = float(sys.argv[7]) if len(sys.argv) > 7 else 1.0
    if s != 1.0:
        img = img.resize((int(img.width * s), int(img.height * s)), Image.LANCZOS)
img.save(sys.argv[2])
# alpha stats
a = src.getchannel("A")
hist = a.histogram()
partial = sum(hist[1:255])
print("alpha0", hist[0], "alpha255", hist[255], "partial", partial)
