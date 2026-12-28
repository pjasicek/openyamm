"""zoom.py <out.png> <scale> <x0,y0,x1,y1> <raw name> ...: raw stand frames enlarged with a grid every 10 px, labels in px from the floor (256)."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; out, k, box, names = sys.argv[1], int(sys.argv[2]), [int(x) for x in sys.argv[3].split(',')], sys.argv[4:]
ims = []
for n in names:
    im = Image.open(P / f'review/lead_native/raw/{n}.png').convert('RGBA'); bg = Image.new('RGBA', im.size, (110, 110, 110, 255)); bg.alpha_composite(im); c = bg.crop(box).resize(((box[2] - box[0]) * k, (box[3] - box[1]) * k), 0).convert('RGB'); d = ImageDraw.Draw(c, 'RGBA')
    for x in range(box[0] // 10 * 10, box[2], 10): d.line([((x - box[0]) * k, 0), ((x - box[0]) * k, c.height)], fill=(255, 255, 0, 120 if x % 50 == 0 else 50)); d.text(((x - box[0]) * k + 1, 1), str(x), fill=(255, 255, 0))
    for y in range(box[1] // 10 * 10, box[3], 10): yy = (y - box[1]) * k; d.line([(0, yy), (c.width, yy)], fill=(0, 255, 255, 120 if y % 50 == 0 else 50)); d.text((1, yy), str(256 - y), fill=(0, 255, 255))
    ims.append(c)
o = Image.new('RGB', (sum(i.width for i in ims) + 6 * len(ims), ims[0].height)); x = 0
for i in ims: o.paste(i, (x, 0)); x += i.width + 6
o.save(out); print(out, o.size)
