"""closeup.py <out.png> <px> <cell width> <view:x0,y0,x1,y1 (0..1)> ... -- <tag:level> ...: the same piece of the film pictures of several candidates, side by side, enlarged"""
import sys; from pathlib import Path; from PIL import Image, ImageDraw
D = Path(__file__).resolve().parents[2] / 'work/reduce/film'; a = sys.argv[1:]; k = a.index('--'); out, px, cw, *V = a[:k]; cw = int(cw); rows = []
for v in V:
    v, b = v.split(':'); b = [float(x) for x in b.split(',')]; r = []
    for t in a[k + 1:]: t, l = t.split(':'); i = Image.open(D / t / f'{v}_{px}_L{l}.png').convert('RGB'); w, h = i.size; c = i.crop((int(b[0] * w), int(b[1] * h), int(b[2] * w), int(b[3] * h))); c = c.resize((cw, cw * c.height // c.width), Image.LANCZOS); ImageDraw.Draw(c).text((4, 4), f'{v} {t} LOD{l}', fill='yellow'); r.append(c)
    o = Image.new('RGB', (sum(c.width + 4 for c in r), r[0].height + 4)); [o.paste(c, (i * (cw + 4), 0)) for i, c in enumerate(r)]; rows.append(o)
s = Image.new('RGB', (max(o.width for o in rows), sum(o.height for o in rows))); y = 0
for o in rows: s.paste(o, (0, y)); y += o.height
s.save(out); print(out, s.size)
