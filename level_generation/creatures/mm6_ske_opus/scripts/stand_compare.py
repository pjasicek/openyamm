"""stand_compare.py <board png of the clip "stand", views front,side,back,quarter1.. cells 560 x 560> <out.png>: the sprite's five standing views and the stick skeleton's front, side and back at the same scale,
with height lines. Rows: sprite, stick skeleton. Board made with: board.sh Blow stand_raw front,side,back 560 560 stand 0"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; b = Image.open(sys.argv[1]).convert('RGB'); C = 560; L = 14; pm = C / 2.0; o = Image.new('RGB', (3 * C, 2 * C), (30, 30, 30)); d = ImageDraw.Draw(o)
for i, (n, x0) in enumerate((('skesta0', 155), ('skesta2', 147), ('skesta4', 150))):
    s = Image.open(P.parent / f'mm6_ske/native/{n}.png').convert('RGBA'); y0, y1 = s.getbbox()[1::2]; k = pm * 1.546 / (y1 - y0); q = s.resize((round(s.width * k), round(s.height * k)), Image.NEAREST); c = Image.new('RGB', (C, C), (96, 100, 106)); c.paste(q, (round(C / 2 - x0 * k), round(C / 2 + .8 * pm - y1 * k)), q); o.paste(c, (i * C, 0)); o.paste(b.crop((0, i * (C + L) + L, C, (i + 1) * (C + L))), (i * C, C))
for r in (0, 1):
    for h in (0, .5, .8, .9, 1.0, 1.25, 1.546): y = r * C + C / 2 + (.8 - h) * pm; d.line((0, y, 3 * C, y), fill=(200, 170, 40)); d.text((3, y - 11), f'{h} m', fill=(255, 220, 120))
o.save(sys.argv[2]); print(sys.argv[2], o.size)
