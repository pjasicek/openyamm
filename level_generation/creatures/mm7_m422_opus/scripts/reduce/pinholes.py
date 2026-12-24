"""pinholes.py <tag> <tag>: small specks (1 to 25 px) of another colour, enclosed by the green cloth, in every live_film picture; counts per clip, and the clearest ones enlarged -> sheets/pinholes_<tag>.png"""
import sys; from pathlib import Path; import numpy as np; from PIL import Image; from scipy import ndimage
D = Path(__file__).resolve().parents[2] / 'work/reduce'
for t in sys.argv[1:]:
    tot = {}; found = []
    for f in sorted((D / 'film' / t).glob('*.png')):
        a = np.asarray(Image.open(f).convert('RGB')).astype(int); r, g, b = a[..., 0], a[..., 1], a[..., 2]; green = (g > 1.12 * r + 4) & (g > 1.12 * b + 4); big = ndimage.binary_opening(green, iterations=2)
        lab, n = ndimage.label(~green, np.ones((3, 3))); sz = np.bincount(lab.ravel()); c = f.stem.split('_')[0]; tot.setdefault(c, [0, 0, 0]); tot[c][0] += 1
        for k, s in enumerate(ndimage.find_objects(lab), 1):
            if sz[k] > 25: continue
            y0, y1, x0, x1 = max(s[0].start - 4, 0), s[0].stop + 4, max(s[1].start - 4, 0), s[1].stop + 4
            if green[y0:y1, x0:x1].mean() < .7 or big[y0:y1, x0:x1].mean() < .3: continue
            m = lab[s] == k; q = a[s][m]; around = a[y0:y1, x0:x1][green[y0:y1, x0:x1]].mean(0); d = np.abs(q.mean(0) - around).max()
            if d < 30: continue      # dark fold lines and noise
            tot[c][1] += 1; tot[c][2] += int(sz[k]); found.append((d * sz[k] ** .5, f, (y0 + y1) // 2, (x0 + x1) // 2, int(sz[k])))
    print(t, {c: f'{v[0]} pictures, {v[1]} specks, {v[2]} px' for c, v in tot.items()}); found.sort(key=lambda x: -x[0]); o = Image.new('RGB', (8 * 244, 4 * 244), (255, 0, 255))
    for i, (d, f, y, x, n) in enumerate(found[:32]):
        q = Image.open(f).convert('RGB').crop((x - 30, y - 30, x + 30, y + 30)).resize((240, 240), 0); o.paste(q, (i % 8 * 244, i // 8 * 244)); print('  %s y%d x%d %d px %.0f' % (f.stem, y, x, n, d)) if i < 14 else None
    o.save(D / f'sheets/pinholes_{t}.png')
