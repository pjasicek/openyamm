"""compose.py <out.png> <height> <picture>[@x0,y0,x1,y1] ... : pictures side by side at one height (fractions crop)."""
import sys
from PIL import Image
out, H = sys.argv[1], int(sys.argv[2]); ims = []
for a in sys.argv[3:]:
    f, _, c = a.partition('@'); im = Image.open(f).convert('RGB')
    if c: x0, y0, x1, y1 = (float(x) for x in c.split(',')); im = im.crop((int(x0 * im.width), int(y0 * im.height), int(x1 * im.width), int(y1 * im.height)))
    ims.append(im.resize((round(im.width * H / im.height), H), Image.LANCZOS))
o = Image.new('RGB', (sum(i.width for i in ims), H)); x = 0
for i in ims: o.paste(i, (x, 0)); x += i.width
o.save(out); print(out, o.size)
