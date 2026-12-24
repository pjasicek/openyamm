"""gearsheet.py <film folder> <out.png> <builds> <zoom> <pose:view:x0,y0,x1,y1> ...: crops (parts of the figure's box in all builds) beside each other"""
import json, os, sys, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw
D, out, B, z = Path(sys.argv[1]), sys.argv[2], sys.argv[3].split(','), float(sys.argv[4]); S = json.loads((D / 'shots.json').read_text()); rows = []
def get(b, p, v, bare): return Image.open(D / next(s['file'] for s in S if s['build'] == b and s['pose'] == p and s['view'] == (v or None) and s['tier'] == 0 and s['bare'] == bare)).convert('RGB')
for a in sys.argv[5:]:
    p, v, c = a.split(':'); c = list(map(float, c.split(','))); bx = []
    for b in B: x = np.asarray(get(b, p, v, 1)).astype(int); r, q = np.nonzero(np.abs(x - x[2, 2]).max(2) > 4); bx.append((q.min(), r.min(), q.max() + 1, r.max() + 1))
    bx = np.array(bx); X0, Y0, X1, Y1 = *bx[:, :2].min(0), *bx[:, 2:].max(0); w, h = X1 - X0, Y1 - Y0; box = [int(X0 + c[0] * w), int(Y0 + c[1] * h), int(X0 + c[2] * w), int(Y0 + c[3] * h)]; t = [get(b, p, v, int(os.environ.get('BARE', 0))).crop(box) for b in B]; t = [x.resize((int(x.width * z), int(x.height * z)), 0) for x in t]
    o = Image.new('RGB', (sum(x.width + 6 for x in t), t[0].height + 16), (20, 20, 20)); k = 0; d = ImageDraw.Draw(o)
    for b, x in zip(B, t): o.paste(x, (k, 16)); d.text((k + 2, 2), f'{b} {p}{v}', fill=(255, 220, 120)); k += x.width + 6
    rows.append(o)
o = Image.new('RGB', (max(r.width for r in rows), sum(r.height + 4 for r in rows)), (20, 20, 20)); y = 0
for r in rows: o.paste(r, (0, y)); y += r.height + 4
o.save(out); print(out, o.size)
