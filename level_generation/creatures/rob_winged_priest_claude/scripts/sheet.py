"""Contact sheet: python3 sheet.py <out.png> <columns> <height> <img> [<img> ...] (each scaled to <height>)."""
import sys
from PIL import Image

out, cols, hgt = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
ims = []
for p in sys.argv[4:]:
    im = Image.open(p).convert('RGB')
    ims.append(im.resize((max(1, round(im.width * hgt / im.height)), hgt)))
rows = [ims[i:i + cols] for i in range(0, len(ims), cols)]
W = max(sum(i.width for i in r) for r in rows)
s = Image.new('RGB', (W, hgt * len(rows)), (60, 60, 60))
for ri, r in enumerate(rows):
    x = 0
    for im in r:
        s.paste(im, (x, ri * hgt)); x += im.width
s.save(out)
print(out, s.size)
