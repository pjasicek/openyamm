"""Contact sheet: sheet.py <out.png> <cols> <img...>"""
import sys
from PIL import Image
out, cols, paths = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
ims = [Image.open(p).convert('RGB') for p in paths]
w, h = ims[0].size
s = Image.new('RGB', (w * cols, h * ((len(ims) + cols - 1) // cols)), (40, 42, 48))
for i, im in enumerate(ims):
    s.paste(im.resize((w, h)), ((i % cols) * w, (i // cols) * h))
s.save(out)
