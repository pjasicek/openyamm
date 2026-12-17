"""Side-by-side crop of two images (each cropped by its own box, scaled to the same height).
Args: <out> <img1> <x0,y0,x1,y1> <img2> <x0,y0,x1,y1> [height]"""
import sys
from PIL import Image

out = sys.argv[1]
h = int(sys.argv[6]) if len(sys.argv) > 6 else 700
tiles = []
for path, box in ((sys.argv[2], sys.argv[3]), (sys.argv[4], sys.argv[5])):
    im = Image.open(path).convert('RGB')
    b = [int(v) for v in box.split(',')] if box != 'all' else [0, 0, im.width, im.height]
    c = im.crop(b)
    tiles.append(c.resize((max(1, c.width * h // c.height), h), Image.LANCZOS))
sheet = Image.new('RGB', (sum(t.width for t in tiles) + 10, h), (40, 40, 40))
x = 0
for t in tiles:
    sheet.paste(t, (x, 0)); x += t.width + 10
sheet.save(out)
print('CROP', out, sheet.size)
