"""Native tones per material from the standing sprites (views 0-4, palettes 425/426/427), split by height in the figure and hue: p10, median, p90. The paint's targets."""
from pathlib import Path
import colorsys, numpy as np
from PIL import Image
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; L = np.array([.2126, .7152, .0722]); acc = {}
for t, pal in zip('abc', (425, 426, 427)):
    act = np.frombuffer((R / f'assets_dev/worlds/mm8/textures/Pal{pal}.act').read_bytes()[:768], 'u1').reshape(256, 3).astype(float)
    for f in sorted((P / 'work/native').glob('m424Aa[0-4].bmp')):
        a = np.array(Image.open(f)); m = a != 0; rr, cc = np.nonzero(m); z = 1 - (rr - rr.min()) / (rr.max() - rr.min()); c = act[a[m]]; mx, mn = c.max(1), c.min(1); sat = (mx - mn) / np.maximum(mx, 1); lum = c @ L; red = (c[:, 0] > 1.45 * c[:, 1]) & (c[:, 0] > 40)
        put = lambda n, k: acc.setdefault(n, []).append(c[k]); da = act[a[m]]; ga = np.frombuffer((R / 'assets_dev/worlds/mm8/textures/Pal425.act').read_bytes()[:768], 'u1').reshape(256, 3).astype(float)[a[m]]; dye = (ga[:, 1] > 1.6 * ga[:, 0]) & (ga[:, 1] > 1.6 * ga[:, 2]) & (z < .86) & (z > .45); put('vest ' + t, dye)
        if t == 'a': put('face', red & (z > .87)); put('hands', red & (z > .55) & (z < .75)); put('hair', (z > .80) & (sat < .22) & (lum > 60) & (np.abs(c[:, 2] - c[:, 0]) < 40) & (c[:, 2] >= c[:, 0])); put('shirt', (z > .6) & (z < .84) & (c[:, 0] > c[:, 2] * 1.12) & (sat < .45) & (lum > 50) & ~red); put('white', (z > .45) & (z < .87) & (lum > 200)); put('trousers', (z > .33) & (z < .46) & ~dye); put('boots', z < .24); put('belt', (z > .57) & (z < .62) & (sat < .4) & (c[:, 2] >= c[:, 0]))
for n, x in acc.items(): x = np.concatenate(x); l = x @ L; print(f'{n:9s} n {len(x):5d}', *[np.median(x[(l >= np.percentile(l, max(p - 6, 0))) & (l <= np.percentile(l, min(p + 6, 100)))], 0).round().astype(int).tolist() for p in (10, 50, 90)], 'luma median', round(float(np.median(l)) / 255, 3))
def zone(im, box): a = np.asarray(Image.open(im).convert('RGB'), float); x0, y0, x1, y1 = box; return a[y0:y1, x0:x1].reshape(-1, 3)
for n, f, b in (('master cheek', 'references_head/00_front.png', (500, 450, 590, 590)), ('master brow', 'references_head/00_front.png', (520, 230, 760, 330)), ('master hair', 'references_head/00_front.png', (520, 60, 760, 170)), ('master vest', 'references_hd/01_front.png', (400, 350, 470, 480)), ('master shirt', 'references_hd/01_front.png', (240, 400, 310, 520)), ('master white', 'references_hd/01_front.png', (440, 280, 455, 330)), ('master trous', 'references_hd/01_front.png', (400, 800, 480, 950)), ('master boot', 'references_hd/01_front.png', (365, 1150, 430, 1300)), ('master belt', 'references_hd/01_front.png', (430, 520, 590, 570))):
    x = zone(P / f, b); l = x @ L; print(f'{n:13s}', *[np.median(x[np.abs(l - np.percentile(l, p)) < 6], 0).round().astype(int).tolist() for p in (10, 50, 90)])
