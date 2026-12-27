"""zoom.py <out.png> <level> <px> <zoom> <view,view,..> <tag>...: the same crop (round the figure in the film "old") of every tag in one row per view"""
import sys, numpy as np; from pathlib import Path; from PIL import Image, ImageDraw
D = Path(__file__).resolve().parents[2] / 'work/reduce/film'; out, l, px, z, views, *tags = sys.argv[1:]; z = float(z); rows = []
for v in views.split(','):
    v, _, part = v.partition('@'); m = np.asarray(Image.open(D / f'old/{v}_{px}_L{l}_m.png').convert('RGB')).astype(int); q = m.reshape(-1, 3); q = q[q.max(1) > 0]; on = (np.abs(m - np.median(np.r_[q[:3000], q[-3000:]], 0)).max(2) > 12) & (m.max(2) > 0); on &= np.abs(np.arange(m.shape[1]) - m.shape[1] / 2) < int(px) * .36; y, x = np.where(on); a, b, c, d = x.min() - 3, y.min() - 3, x.max() + 4, y.max() + 4
    if part: f = [float(q) for q in part.split('/')]; w, h = c - a, d - b; a, b, c, d = a + int(f[0] * w), b + int(f[1] * h), a + int(f[2] * w), b + int(f[3] * h)
    rows.append([(f'{v} {t}', Image.open(D / f'{t}/{v}_{px}_L{l}.png').convert('RGB').crop((a, b, c, d))) for t in tags])
W = sum(int(i.width * z) + 6 for _, i in max(rows, key=lambda r: sum(i.width for _, i in r))); H = sum(int(r[0][1].height * z) + 16 for r in rows); o = Image.new('RGB', (W, H), (25, 25, 28)); y = 0
for r in rows:
    x = 0
    for n, i in r: q = i.resize((int(i.width * z), int(i.height * z)), Image.LANCZOS if z < 3 else Image.BICUBIC); o.paste(q, (x, y + 14)); ImageDraw.Draw(o).text((x + 3, y + 1), n, fill='yellow'); x += q.width + 6
    y += int(r[0][1].height * z) + 16
o.save(out); print(out, o.size)
