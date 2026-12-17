"""Paste PNGs side by side (rows of N). Usage: sheet.py <out> <cols> <png...>"""
import sys
from PIL import Image
out, cols, files = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
ims = [Image.open(f).convert('RGB') for f in files]
w, h = max(i.width for i in ims), max(i.height for i in ims)
rows = (len(ims) + cols - 1) // cols
s = Image.new('RGB', (w * cols, h * rows), (40, 40, 40))
for k, im in enumerate(ims):
    s.paste(im, ((k % cols) * w, (k // cols) * h))
s.save(out)
