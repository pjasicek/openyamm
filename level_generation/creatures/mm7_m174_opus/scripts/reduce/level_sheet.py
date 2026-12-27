"""level_sheet.py <out.png> <level> <px> <zoom> [old tag] [new tag]: old left, new right, at the size the game shows and enlarged: front, side, back, the blow from two sides, the spell, the run, and tiers B and C"""
import sys, numpy as np; from pathlib import Path; from PIL import Image, ImageDraw
D = Path(__file__).resolve().parents[2] / 'work/reduce/film'; out, l, px, z, *t = sys.argv[1:]; px, z = int(px), float(z); t = t or ['old', 'final']; V = dict(sf='front', ss='side', sb='back', at='blow, front', ab='blow, side', ct='spell', rn='run', bf='tier B', cb='tier C, back'); cells = []
for v, n in V.items():
    m = np.asarray(Image.open(D / f'{t[0]}/{v}_{px}_L{l}_m.png').convert('RGB')).astype(int); q = m.reshape(-1, 3); q = q[q.max(1) > 0]; on = (np.abs(m - np.median(np.r_[q[:3000], q[-3000:]], 0)).max(2) > 12) & (m.max(2) > 0) & (np.abs(np.arange(m.shape[1]) - m.shape[1] / 2) < px * .36); Y, X = np.where(on); c = (X.min() - 4, Y.min() - 4, X.max() + 5, Y.max() + 5)
    a = [Image.open(D / f'{k}/{v}_{px}_L{l}.png').convert('RGB').crop(c) for k in t]; w, h = a[0].size; W, H = round(w * z), round(h * z); o = Image.new('RGB', (2 * W + 2 * w + 16, H + 16), (24, 24, 27)); d = ImageDraw.Draw(o); d.text((2, 2), n + ': old | new at %d px, then x%g' % (px, z), fill='yellow')
    for i, p in enumerate(a): o.paste(p, (i * (w + 3), 16)); o.paste(p.resize((W, H), Image.NEAREST if z >= 2 else Image.LANCZOS), (2 * w + 8 + i * (W + 3), 16))
    cells.append(o)
n = 3; rows = [cells[i:i + n] for i in range(0, len(cells), n)]; S = Image.new('RGB', (max(sum(c.width + 8 for c in r) for r in rows), sum(max(c.height for c in r) + 6 for r in rows)), (24, 24, 27)); y = 0
for r in rows:
    x = 0
    for c in r: S.paste(c, (x, y)); x += c.width + 8
    y += max(c.height for c in r) + 6
S.save(out); print(out, S.size)
