"""sheet.py <out.png> <cols> <tile width> <picture[@x0,y0,x1,y1 as shares]>... : pictures side by side."""
import sys
from PIL import Image
out, cols, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); T = []
for a in sys.argv[4:]:
    f, _, b = a.partition('@'); im = Image.open(f).convert('RGB')
    if b: b = [float(x) for x in b.split(',')]; im = im.crop((round(b[0] * im.width), round(b[1] * im.height), round(b[2] * im.width), round(b[3] * im.height)))
    T.append(im.resize((w, round(im.height * w / im.width)), Image.LANCZOS))
h = max(t.height for t in T); o = Image.new('RGB', (cols * w, h * -(-len(T) // cols)))
for i, t in enumerate(T): o.paste(t, (i % cols * w, i // cols * h))
o.save(out)
