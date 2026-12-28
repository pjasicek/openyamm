"""native_grid.py <out.png> <scale> <frame> [frame ...] : native frames enlarged, with a 10 px grid; row and column numbers are pixels of the frame's own bounding box."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np
P = Path(__file__).resolve().parents[1]; out, k, fr = sys.argv[1], int(sys.argv[2]), sys.argv[3:]; C = []
for n in fr:
    im = Image.open(P / f'work/native_png/{n}.png').convert('RGBA'); a = np.array(im); print(n, im.size, 'alpha box', im.getbbox())
    b = im.getbbox(); im = im.crop(b); w, h = im.size; o = Image.new('RGB', (w * k + 40, h * k + 24), (60, 66, 78)); q = im.resize((w * k, h * k), Image.NEAREST); o.paste(q, (40, 0), q); d = ImageDraw.Draw(o)
    for y in range(0, h, 10): d.line([(40, y * k), (w * k + 40, y * k)], fill=(120, 130, 150) if y % 50 else (240, 200, 60)); d.text((2, y * k - 5), str(y), fill='white')
    for x in range(0, w, 10): d.line([(40 + x * k, 0), (40 + x * k, h * k)], fill=(120, 130, 150) if x % 50 else (240, 200, 60)); d.text((40 + x * k - 5, h * k + 8), str(x), fill='white')
    q2 = q.copy(); q2.putalpha(q.split()[3].point(lambda v: int(v * .75))); o.paste(q2, (40, 0), q2); C.append(o)
W = sum(c.width for c in C); H = max(c.height for c in C); S = Image.new('RGB', (W, H), (60, 66, 78)); x = 0
for c in C: S.paste(c, (x, H - c.height)); x += c.width
S.save(out); print(S.size)
