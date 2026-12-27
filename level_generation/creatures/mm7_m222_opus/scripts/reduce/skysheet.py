"""skysheet.py <out.png> <L> <px> <scale> <y0,y1 part of the figure> <views> <tags>: figure cut out; above the picture, below the figure alone (outline picture) with enclosed background marked red"""
import sys; from pathlib import Path; from PIL import Image, ImageDraw; import numpy as np; from scipy import ndimage
D = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m222_opus/work/reduce/film'); out, l, px, s, yy, V, T = sys.argv[1:]; s = int(s); y0, y1 = map(float, yy.split(',')); R = []
for v in V.split(','):
    row = []; b = None
    for t in T.split(','):
        a = Image.open(D / t / f'{v}_{px}_L{l}.png').convert('RGB'); q = Image.open(D / t / f'{v}_{px}_L{l}_m.png').convert('RGB'); m = np.asarray(q).astype(int); bg = np.abs(m - m[0, 0]).sum(2) <= 12; lab, n = ndimage.label(bg); big = np.bincount(lab.ravel()); hole = bg & (big[lab] < (40 if l == '1' else 7))
        if b is None: y, x = np.where(~bg); h = y.max() - y.min(); b = (x.min() - 3, int(y.min() + y0 * h) - 2, x.max() + 4, int(y.min() + y1 * h) + 3)
        z = np.asarray(q).copy(); z[hole] = (255, 0, 0); c = [i.crop(b) for i in (a, Image.fromarray(z))]; c = [i.resize((i.width * s, i.height * s), Image.NEAREST) for i in c]; k = Image.new('RGB', (c[0].width + 4, c[0].height * 2 + 16)); k.paste(c[0], (0, 14)); k.paste(c[1], (0, 16 + c[0].height)); ImageDraw.Draw(k).text((2, 1), f'{t} {v} {int(hole.sum())} px', fill=(255, 255, 0)); row.append(k); print(l, v, t, int(hole.sum()))
    R.append(row)
w = sum(k.width for r in R[:4] for k in r); W = max(sum(k.width for r in R[i:i + 4] for k in r) for i in range(0, len(R), 4)); I = Image.new('RGB', (W, sum(max(k.height for r in R[i:i + 4] for k in r) for i in range(0, len(R), 4)))); y = 0
for i in range(0, len(R), 4):
    x = 0
    for r in R[i:i + 4]:
        for k in r: I.paste(k, (x, y)); x += k.width
    y += max(k.height for r in R[i:i + 4] for k in r)
I.save(out); print(out, I.size)
