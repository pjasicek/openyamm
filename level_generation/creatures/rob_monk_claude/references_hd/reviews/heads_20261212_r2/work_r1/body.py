import numpy as np
from PIL import Image

R = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/'
OUT = R + 'reviews/heads_20261212_r2/work_r1/'
tiles = []
for tier, body, head in (('A', R, R + 'head/'), ('C', R + 'tier_c/', R + 'head/tier_c/')):
    row = []
    for v in ('01_front', '03_left'):
        im = Image.open(body + v + '.png').convert('RGBA')
        a = np.array(im)[:, :, 3]
        ys, xs = np.where(a > 127)
        top = ys.min()
        # hood: top 30% of the figure height
        h = int((ys.max() - top) * 0.28)
        cols = np.where((a[top:top + h] > 127).any(axis=0))[0]
        crop = im.crop((cols.min() - 10, top - 10, cols.max() + 10, top + h))
        crop = crop.resize((int(crop.size[0] * 600 / crop.size[1]), 600), Image.LANCZOS)
        row.append(crop)
        hd = Image.open(head + v + '.png').convert('RGBA')
        hd = hd.crop(hd.getbbox())
        hd = hd.resize((int(hd.size[0] * 600 / hd.size[1]), 600), Image.LANCZOS)
        row.append(hd)
        # mean colours of hood outside in bands (body crop): print top/middle
        arr = np.array(crop).astype(float)
        m = arr[:, :, 3] > 200
        for frac in (0.15, 0.4, 0.7):
            y = int(600 * frac)
            band = arr[y - 10:y + 10][m[y - 10:y + 10]][:, :3]
            print(tier, v, 'body band', frac, band.mean(axis=0).round())
        arr = np.array(hd).astype(float)
        m = arr[:, :, 3] > 200
        for frac in (0.15, 0.4, 0.7):
            y = int(600 * frac)
            band = arr[y - 10:y + 10][m[y - 10:y + 10]][:, :3]
            print(tier, v, 'head band', frac, band.mean(axis=0).round())
    tiles.append(row)
W = sum(t.size[0] for t in tiles[0]) + 40
W = max(W, sum(t.size[0] for t in tiles[1]) + 40)
s = Image.new('RGBA', (W, 1220), (128, 128, 128, 255))
for r, row in enumerate(tiles):
    x = 0
    for t in row:
        s.alpha_composite(t, (x, r * 610))
        x += t.size[0] + 10
s.convert('RGB').save(OUT + 'body_vs_head.png')
