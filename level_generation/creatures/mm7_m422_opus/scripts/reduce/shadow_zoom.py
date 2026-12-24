"""shadow_zoom.py <out.png>: enlarges the place of the largest difference, installed | candidate, in the shore films."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

D = Path(__file__).resolve().parents[2] / 'work/reduce/film'
SHOTS = (('nold_16', 'nb_16', 'sf_1200_L0'), ('nold_16', 'nb_16', 'wk_1200_L0'), ('nold_16', 'nb_16', 'sf_550_L0'),
         ('nold_16', 'nb_16', 'wk_550_L0'), ('nold_f2', 'nb_f2', 'ab_550_L0'), ('nold_f2', 'nb_f2', 'dh_550_L0'),
         ('nold_f3', 'nb_f3', 'sf_550_L0'), ('nold_f3', 'nb_f3', 'ab_550_L0'))
R = 75
cells = []

for a, b, n in SHOTS:
    p, q = (Image.open(D / t / f'{n}.png').convert('RGB') for t in (a, b))
    d = abs(np.asarray(p).astype(int) - np.asarray(q).astype(int)).mean(2)
    h, w = d.shape
    d[:int(h * .1)] = 0
    d[int(h * .95):] = 0
    d[:, :int(w * .25)] = 0
    d[:, int(w * .75):] = 0
    y, x = np.unravel_index(ndimage.uniform_filter(d, 25).argmax(), d.shape)
    x0, y0 = min(max(x - R, 0), w - 2 * R), min(max(y - R, 0), h - 2 * R)
    print(a, n, 'at', int(x), int(y), 'max %.0f' % d.max())
    cell = Image.new('RGB', (4 * R * 3 + 4, 2 * R * 3))

    for i, s in enumerate((p, q)):
        crop = s.crop((x0, y0, x0 + 2 * R, y0 + 2 * R)).resize((6 * R, 6 * R), 0)
        cell.paste(crop, (i * (6 * R + 4), 0))

    cells.append(cell)

W, H = cells[0].size
sheet = Image.new('RGB', (2 * W + 12, 4 * (H + 8)), (255, 0, 255))

for i, c in enumerate(cells):
    sheet.paste(c, ((i % 2) * (W + 12), i // 2 * (H + 8)))

sheet.save(sys.argv[1])
