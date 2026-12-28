"""Plain enlarged crops of native frames in one picture: native_zoom.py <out> <zoom> <frame+view:x0:y0:x1:y1 in height px> ..."""
import sys
from native_sheets import *
z = int(sys.argv[2]); c = []
for q in sys.argv[3:]:
    n, x0, h0, x1, h1 = q.split(':'); a = load('m628' + n); im = Image.fromarray(a).crop((128 + int(x0), 256 - int(h1), 128 + int(x1), 256 - int(h0))); g = Image.new('RGB', im.size, (120, 120, 140)); g.paste(im, (0, 0), im); g = g.resize((im.width * z, im.height * z), Image.LANCZOS if z < 0 else 0); ImageDraw.Draw(g).text((4, 4), n, (255, 255, 0)); c.append(g)
S = Image.new('RGB', (sum(x.width + 6 for x in c), max(x.height for x in c))); X = 0
for x in c: S.paste(x, (X, 0)); X += x.width + 6
S.save(sys.argv[1]); print(S.size)
