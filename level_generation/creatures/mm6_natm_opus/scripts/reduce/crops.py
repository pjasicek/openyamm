"""crops.py <new tag> <level> <out.png> [views] [part: head|back|all]: old and new side by side, cut to the head or the cape and enlarged (nearest pixel, so nothing is smoothed away)"""
import sys; from pathlib import Path; import numpy as np; from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[2]; D = P / 'work/reduce/film'; tag, l, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]; vs = sys.argv[4].split(','); part = sys.argv[5]; px = {1: 550, 2: 220, 3: 88, 0: 1000}[l]; T = []
for v in vs:
    for t in ('old', tag):
        a = Image.open(D / t / f'{v}_{px}_L{l}.png').convert('RGB'); m = np.asarray(Image.open(D / 'old' / f'{v}_{px}_L{l}_m.png').convert('RGB')).astype(int); bg = np.median(m.reshape(-1, 3)[:3000], 0); u = (np.abs(m - bg).max(2) > 12) & (m.max(2) > 0); y = np.flatnonzero(u.sum(1) > 3); y0 = y[0]; h = y[-1] - y0; x = np.flatnonzero(u[y0:y0 + int(.12 * h)].any(0)); c = int(np.median(np.nonzero(u[y0:y0 + max(int(.08 * h), 2)])[1]))
        b = dict(head=(c - .13 * h, y0 - .02 * h, c + .13 * h, y0 + .24 * h), back=(c - .24 * h, y0 + .08 * h, c + .24 * h, y0 + .56 * h), all=(c - .4 * h, y0 - .02 * h, c + .4 * h, y0 + 1.02 * h))[part]; q = a.crop(tuple(int(i) for i in b)); k = 480 / q.height; q = q.resize((int(q.width * k), 480), Image.NEAREST); ImageDraw.Draw(q).text((4, 4), f'{v} {t}', fill='yellow'); T.append(q)
W = 4; o = Image.new('RGB', (sum(t.width + 6 for t in T[:W]), 486 * ((len(T) + W - 1) // W)))
for i, t in enumerate(T): o.paste(t, (i % W * (T[0].width + 6), i // W * 486))
o.save(out); print(out, o.size)
