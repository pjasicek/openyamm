"""Native tones per material from the standing sprites (views 0-4), palettes of the three tiers, split by height in the figure and hue: p10, median, p90. The paint's targets."""
from pathlib import Path
import numpy as np, re, sys
from PIL import Image
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; L = np.array([.2126, .7152, .0722]); N = R / 'assets_legacy/sprites_mm8_monsters_20261019/assets_dev/engine/sprites'; acc = {}
PAL = dict(a=445, b=446, c=447)
def pal(n): return np.frombuffer((R / f'assets_dev/worlds/mm8/textures/pal{n}.act').read_bytes()[:768], 'u1').reshape(256, 3).astype(float)
A = pal(445)
for t, n in PAL.items():
    Q = pal(n)
    for f in sorted(N.glob('m444Sa[0-4].bmp')):
        a = np.array(Image.open(f)); m = a != 0; rr, cc = np.nonzero(m); z = 1 - (rr - rr.min()) / (rr.max() - rr.min()); g = A[a[m]]; c = Q[a[m]]; lum = g @ L; mx, mn = g.max(1), g.min(1); sat = (mx - mn) / np.maximum(mx, 1)
        put = lambda n_, k: acc.setdefault(n_, []).append(c[k]); dye = (g[:, 1] > 1.3 * g[:, 0]) & (g[:, 1] > 1.3 * g[:, 2]); put('dye ' + t, dye)
        if t == 'a':
            put('scalp', (z > .93) & (g[:, 0] > 1.15 * g[:, 2])); put('face', (z > .86) & (z < .93) & (g[:, 0] > 1.2 * g[:, 2]) & (lum > 70)); put('beard', (z > .70) & (z < .86) & (g[:, 0] > 1.35 * g[:, 2]) & (lum < 110) & ~dye); put('jumper', (z > .55) & (z < .83) & (sat < .22) & (lum > 40)); put('boots', (z < .24) & (g[:, 0] > 1.2 * g[:, 2])); put('leather', (z > .5) & (z < .62) & (g[:, 0] > 1.4 * g[:, 2]) & ~dye)
for n, x in acc.items(): x = np.concatenate(x); l = x @ L; print(f'{n:9s} n {len(x):5d}', *[np.median(x[(l >= np.percentile(l, max(p - 6, 0))) & (l <= np.percentile(l, min(p + 6, 100)))], 0).round().astype(int).tolist() for p in (10, 50, 90)], 'luma median', round(float(np.median(l)) / 255, 3))
