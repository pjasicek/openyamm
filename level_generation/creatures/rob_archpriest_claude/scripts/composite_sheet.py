"""Composite clean masters over grey + alpha view, one sheet. Args: <clean dir> <out png>"""
import sys
from pathlib import Path
from PIL import Image
d = Path(sys.argv[1]); names = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
ims = [Image.open(d / f'{n}.png') for n in names]
w, h = ims[0].size; s = 0.5
sheet = Image.new('RGB', (int(w * s) * 5, int(h * s) * 2), (128, 128, 128))
for i, im in enumerate(ims):
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255)); bg.alpha_composite(im)
    sheet.paste(bg.convert('RGB').resize((int(w * s), int(h * s))), (int(w * s) * i, 0))
    a = im.split()[3].point(lambda v: 0 if v == 0 else (255 if v == 255 else 120))
    sheet.paste(a.convert('RGB').resize((int(w * s), int(h * s))), (int(w * s) * i, int(h * s)))
sheet.save(sys.argv[2])
