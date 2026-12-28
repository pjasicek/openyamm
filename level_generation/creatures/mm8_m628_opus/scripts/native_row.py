"""One view of several native frames with the 10 px grid in one row: native_row.py <view> <frames comma> <out>; x from column 128, y height."""
import sys
from native_sheets import *
v, fr, out = sys.argv[1:4]; c = []; z = 5
for f in fr.split(','):
    a = load(f'm628{f}{v}'); b = [int(q) for q in box(a)]; r = (b[0] - 3, 10, b[2] + 3, 256); im = Image.fromarray(a).crop(r); g = Image.new('RGB', im.size, (120, 120, 140)); g.paste(im, (0, 0), im); g = g.resize((im.width * z, im.height * z), 0); d = ImageDraw.Draw(g)
    for x in range((r[0] - 128) // 10 * 10 + 10, r[2] - 128, 10): X = (x + 128 - r[0]) * z; d.line([(X, 0), (X, g.height)], (255, 0, 255) if x == 0 else (90, 170, 200)); d.text((X + 2, 1), str(x), (255, 255, 0))
    for h in range(0, 256 - r[1], 10): Y = (256 - h - r[1]) * z; d.line([(0, Y), (g.width, Y)], (255, 0, 255) if h % 50 == 0 else (90, 170, 200)); d.text((1, Y - 11), str(h), (255, 255, 0))
    c.append(g)
S = Image.new('RGB', (sum(x.width + 8 for x in c), c[0].height)); X = 0
for x in c: S.paste(x, (X, 0)); X += x.width + 8
S.save(out); print(S.size)
