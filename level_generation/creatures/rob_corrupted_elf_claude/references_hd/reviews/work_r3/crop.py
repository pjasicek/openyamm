"""crop.py <in> <out> x0 y0 x1 y1 [scale]: crop on grey at native or scaled resolution."""
import sys

from PIL import Image

src, dst = sys.argv[1], sys.argv[2]
x0, y0, x1, y1 = (int(v) for v in sys.argv[3:7])
scale = float(sys.argv[7]) if len(sys.argv) > 7 else 1.0
im = Image.open(src).convert("RGBA")
bg = Image.new("RGBA", im.size, (128, 128, 128, 255))
bg.alpha_composite(im)
c = bg.convert("RGB").crop((x0, y0, x1, y1))
if scale != 1.0:
    c = c.resize((int(c.width * scale), int(c.height * scale)), Image.LANCZOS)
c.save(dst)
