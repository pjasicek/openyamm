"""strip_views.py <level> <out.png> <views> <enlarge> <tag> ...: per view the figure cut out of each tag side by side (same cut), enlarged; views in rows that fill 2000 px."""
import sys; from pathlib import Path; import numpy as np; from PIL import Image, ImageDraw
l, out, vs, k, *tags = sys.argv[1:]; k = float(k); D = Path(__file__).resolve().parents[2] / 'work/reduce/film'; T = []
for v in vs.split(','):
    v, *yy = v.split(':'); y_ = [float(x) for x in yy[0].split('-')] if yy else [0, 1]; n = next(f'{v}_{p}_L{l}' for p in {'0': (1000,), '1': (550, 825), '2': (220, 330), '3': (88, 132)}[l] if (D / tags[0] / f'{v}_{p}_L{l}_m.png').exists()); b = None
    for t in tags: m = np.asarray(Image.open(D / t / (n + '_m.png')).convert('RGB')).astype(float); w = np.argwhere((np.abs(m - np.median(m[m.max(2) > 0], 0)).max(2) > 12) & (m.max(2) > 0)); q = [*np.percentile(w, .3, axis=0), *np.percentile(w, 99.7, axis=0)]; b = q if b is None else [min(b[0], q[0]), min(b[1], q[1]), max(b[2], q[2]), max(b[3], q[3])]
    h = b[2] - b[0]; y0, y1 = b[0] + y_[0] * h, b[0] + y_[1] * h; s = w[(w[:, 0] >= y0) & (w[:, 0] <= y1)]; x0, x1 = (np.percentile(s[:, 1], .5), np.percentile(s[:, 1], 99.5)) if yy else (b[1], b[3]); c = (int(max(x0 - 4, 0)), int(max(y0 - 4, 0)), int(x1 + 5), int(y1 + 5)); r = [Image.open(D / t / (n + '.png')).convert('RGB').crop(c) for t in tags]; r = [i.resize((int(i.width * k), int(i.height * k)), Image.LANCZOS) for i in r]; o = Image.new('RGB', (sum(i.width + 4 for i in r) + 6, r[0].height + 14), (40, 40, 44)); x = 0
    for i, t in zip(r, tags): o.paste(i, (x, 14)); ImageDraw.Draw(o).text((x + 2, 1), f'{v} {t}', fill='yellow'); x += i.width + 4
    T.append(o)
W = max(2000, max(t.width for t in T)); x = y = h = 0; pl = []
for t in T:
    if x + t.width > W: x = 0; y += h + 6; h = 0
    pl.append((t, x, y)); x += t.width + 8; h = max(h, t.height)
o = Image.new('RGB', (max(x + t.width for t, x, y in pl), y + h), (20, 20, 22)); [o.paste(t, (x, y)) for t, x, y in pl]; o.save(out); print(out, o.size)
