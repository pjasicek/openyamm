"""Contact sheet of RGBA views on grey (half size). Usage: views_sheet.py <dir> <out png> [names...]"""
import sys
from PIL import Image

d, out = sys.argv[1:3]
names = sys.argv[3:] or ['01_front.png', '03_left.png', '02_back.png', '04_right.png']
ims = []
for n in names:
    im = Image.open(f'{d}/{n}').convert('RGBA')
    bg = Image.new('RGBA', im.size, (110, 115, 125, 255))
    bg.alpha_composite(im)
    ims.append(bg.convert('RGB').resize((im.width // 2, im.height // 2)))
W = sum(i.width for i in ims)
sheet = Image.new('RGB', (W, ims[0].height))
x = 0
for i in ims:
    sheet.paste(i, (x, 0))
    x += i.width
sheet.save(out)
