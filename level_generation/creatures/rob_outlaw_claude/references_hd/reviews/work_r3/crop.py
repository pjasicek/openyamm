"""crop.py <in.png> <out.png> x0 y0 x1 y1 [scale]: crop on grey, optional upscale."""
import sys

from PIL import Image

im = Image.open(sys.argv[1]).convert("RGBA")
x0, y0, x1, y1 = (int(v) for v in sys.argv[3:7])
scale = float(sys.argv[7]) if len(sys.argv) > 7 else 1.0
bg = Image.new("RGBA", im.size, (128, 128, 128, 255))
bg.alpha_composite(im)
c = bg.crop((x0, y0, x1, y1)).convert("RGB")
if scale != 1.0:
    c = c.resize((int(c.width * scale), int(c.height * scale)), Image.LANCZOS)
c.save(sys.argv[2])
