"""worst.py <level> <scale> <out.png> <views...>: old | new, the figure cut out by its outline picture"""
import sys; from pathlib import Path; from PIL import Image, ImageDraw; import numpy as np
D = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m222_opus/work/reduce/film'); l, s, out, *V = sys.argv[1:]; s = int(s); R = []
for v in V:
    f = sorted((D / 'wold').glob(f'{v}_*_L{l}.png'))
    f = max((x for x in f if not x.stem.endswith('_m')), key=lambda x: int(x.stem.split('_')[1])); m = np.asarray(Image.open(f.with_name(f.stem + '_m.png')).convert('RGB')).astype(int); d = np.abs(m - m[0, 0]).sum(2) > 24; y, x = np.where(d); b = (x.min() - 3, y.min() - 3, x.max() + 4, y.max() + 4); p = [Image.open(D / t / f.name).convert('RGB').crop(b) for t in ('wold', 'wnew')]; p = [q.resize((q.width * s, q.height * s), Image.NEAREST) for q in p]; c = Image.new('RGB', (p[0].width * 2 + 6, p[0].height + 14)); [c.paste(q, (i * (q.width + 6), 14)) for i, q in enumerate(p)]; ImageDraw.Draw(c).text((2, 1), f'{f.stem} old | new', fill=(255, 255, 0)); R.append(c)
rows, row, w = [], [], 0
for c in R:
    if row and w + c.width > 2000: rows.append(row); row, w = [], 0
    row.append(c); w += c.width + 8
rows.append(row); I = Image.new('RGB', (max(sum(c.width + 8 for c in r) for r in rows), sum(max(c.height for c in r) + 8 for r in rows))); y = 0
for r in rows:
    x = 0
    for c in r: I.paste(c, (x, y)); x += c.width + 8
    y += max(c.height for c in r) + 8
I.save(out); print(out, I.size)
