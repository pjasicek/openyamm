"""Before/after sheet: images stacked vertically, each with a label bar. Args: <out png> <label>=<png> ..."""
import sys
from PIL import Image, ImageDraw
items = [a.split('=', 1) for a in sys.argv[2:]]
ims = [Image.open(p).convert('RGB') for _, p in items]
w = max(i.width for i in ims); bar = 44
out = Image.new('RGB', (w, sum(i.height + bar for i in ims)), (24, 26, 30))
d = ImageDraw.Draw(out); y = 0
for (label, _), im in zip(items, ims):
    d.text((14, y + 12), label, fill=(240, 240, 240), font_size=26)
    out.paste(im, (0, y + bar)); y += im.height + bar
out.save(sys.argv[1]); print('SHEET', sys.argv[1], out.size)
