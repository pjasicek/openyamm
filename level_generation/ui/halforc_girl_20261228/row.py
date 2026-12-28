"""usage: python row.py <out.png> <height> <picture ...>: pictures side by side for a look."""
import sys
from PIL import Image
out, high, *paths = sys.argv[1:]
high = int(high)
ims = [Image.open(p).convert('RGB') for p in paths]
ims = [i.resize((round(i.width * high / i.height), high), Image.LANCZOS) for i in ims]
sheet, x = Image.new('RGB', (sum(i.width + 6 for i in ims), high)), 0
for i in ims:
    sheet.paste(i, (x, 0))
    x += i.width + 6
sheet.save(out)
