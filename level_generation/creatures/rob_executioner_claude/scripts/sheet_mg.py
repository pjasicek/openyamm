"""Contact sheet of viewer shots, cropped to the middle. Args: <shots dir> <out png> <names...>"""
import sys
from PIL import Image
d, out, names = sys.argv[1], sys.argv[2], sys.argv[3:]
ims = []
for n in names:
    im = Image.open(f'{d}/{n}.png').convert('RGB'); w, h = im.size
    im = im.crop((int(w * 0.22), int(h * 0.12), int(w * 0.78), int(h * 0.97))); ims.append(im.resize((int(im.width * 560 / im.height), 560)))
cols = 4; rows = (len(ims) + cols - 1) // cols; W = max(i.width for i in ims)
c = Image.new('RGB', (W * cols, 560 * rows), (60, 60, 60))
for k, im in enumerate(ims):
    c.paste(im, ((k % cols) * W, (k // cols) * 560))
c.save(out); print(out, c.size)
