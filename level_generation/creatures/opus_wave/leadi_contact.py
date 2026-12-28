"""Contact sheet: leadi_contact.py OUT.png HEIGHT COLUMNS picture... (labels with file names)."""
import sys
from PIL import Image, ImageDraw
out, h, cols = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
ims = []
for p in sys.argv[4:]:
    im = Image.open(p).convert('RGB')
    im = im.resize((max(1, round(im.width * h / im.height)), h), Image.LANCZOS)
    ImageDraw.Draw(im).text((4, 4), '/'.join(p.split('/')[-2:]), fill=(255, 40, 40))
    ims.append(im)
rows = [ims[i:i + cols] for i in range(0, len(ims), cols)]
w = max(sum(i.width + 4 for i in r) for r in rows)
sheet = Image.new('RGB', (w, (h + 4) * len(rows)))
for y, r in enumerate(rows):
    x = 0
    for i in r:
        sheet.paste(i, (x, y * (h + 4)))
        x += i.width + 4
sheet.save(out)
print(out, sheet.size)
