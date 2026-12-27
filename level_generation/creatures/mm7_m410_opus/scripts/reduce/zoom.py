"""zoom.py <level> <out.png> <view,view> <y0,y1 share of the figure's height> <scale> <tag> ...: the same cut of each tag side by side, enlarged"""
import sys; from pathlib import Path; import numpy as np; from PIL import Image, ImageDraw
l, out, vs, yy, k, *tags = sys.argv[1:]; l, k = int(l), int(k); a, b = map(float, yy.split(',')); D = Path(__file__).resolve().parents[2] / 'work/reduce/film'; rows = []
for v in vs.split(','):
    px = {1: (550, 825), 2: (220, 330), 3: (88, 132)}[l][v == 'dd']; n = f'{v}_{px}_L{l}'; m = np.asarray(Image.open(D / tags[0] / (n + '_m.png')).convert('RGB')).astype(float); w = np.argwhere((np.abs(m - np.median(m[m.max(2) > 0], 0)).max(2) > 12) & (m.max(2) > 0)); y0, y1 = w[:, 0].min() - 3, w[:, 0].max() + 4; c0, c1 = int(y0 + a * (y1 - y0)), int(y0 + b * (y1 - y0)); s = w[(w[:, 0] >= c0) & (w[:, 0] < c1)]; x0, x1 = max(s[:, 1].min() - 4, 0), s[:, 1].max() + 5; r = []
    for t in tags: q = Image.open(D / t / (n + '.png')).convert('RGB').crop((x0, c0, x1, c1)); q = q.resize((q.width * k, q.height * k), Image.LANCZOS); ImageDraw.Draw(q).text((3, 3), f'{t} {v}', fill='yellow'); r.append(np.pad(np.asarray(q), ((0, 4), (0, 4), (0, 0))))
    rows.append(np.hstack(r))
W = max(r.shape[1] for r in rows); Image.fromarray(np.vstack([np.pad(r, ((0, 0), (0, W - r.shape[1]), (0, 0))) for r in rows])).save(out); print(out)
