"""Side by side crops: master | base | fill map. Usage: pair.py <master> <base> <fillmap or -> <out> x0 y0 x1 y1 scale"""
import sys
from PIL import Image


def flat(path, box, s):
    src = Image.open(path).convert("RGBA")
    bg = Image.new("RGBA", src.size, (128, 128, 128, 255))
    bg.alpha_composite(src)
    img = bg.convert("RGB").crop(box)
    return img.resize((int(img.width * s), int(img.height * s)), Image.LANCZOS)


box = tuple(int(v) for v in sys.argv[5:9])
s = float(sys.argv[9])
paths = [p for p in sys.argv[1:4] if p != "-"]
tiles = [flat(p, box, s) for p in paths]
out = Image.new("RGB", (sum(t.width for t in tiles) + 10 * (len(tiles) - 1), tiles[0].height), (255, 255, 255))
x = 0
for t in tiles:
    out.paste(t, (x, 0))
    x += t.width + 10
out.save(sys.argv[4])
