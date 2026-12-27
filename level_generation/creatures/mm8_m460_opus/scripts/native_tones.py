"""Native tones per material from the standing sprites in the palettes of the three tiers, split by height in the figure and hue: p10, median, p90, and how far the tiers' palettes differ. The paint's targets."""
from pathlib import Path
import numpy as np
from PIL import Image
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; L = np.array([.2126, .7152, .0722]); N = R / 'assets_legacy/sprites_mm8_monsters_20261019/assets_dev/engine/sprites'; acc = {}
PAL = dict(a=461, b=462, c=463)
def pal(n): return np.frombuffer((R / f'assets_dev/worlds/mm8/textures/Pal{n}.act').read_bytes()[:768], 'u1').reshape(256, 3).astype(float)
A = pal(PAL['a']); D = np.zeros(256)
for t, n in PAL.items():
    Q = pal(n); print(t, 'palette entries that differ from A', int((np.abs(Q - A).max(1) > 6).sum()))
    for f in sorted(N.glob('m460Sa[0-4].bmp')) or sorted(N.glob('m460*0.bmp')):
        a = np.array(Image.open(f)); m = a != 0; rr, cc = np.nonzero(m); z = 1 - (rr - rr.min()) / (rr.max() - rr.min()); g = A[a[m]]; c = Q[a[m]]; lum = g @ L; mx, mn = g.max(1), g.min(1); sat = (mx - mn) / np.maximum(mx, 1)
        put = lambda n_, k: acc.setdefault(f'{n_} {t}', []).append(c[k]); shaft = (g[:, 1] > 1.12 * g[:, 0]) & (g[:, 1] > 1.05 * g[:, 2]); hair = (z > .80) & (lum < 60) & (sat < .45)
        put('shaft', shaft); put('hair', hair); put('robe low', (z < .25) & ~shaft & (g[:, 0] > 1.3 * g[:, 2])); put('robe high', (z > .30) & (z < .52) & ~shaft & (g[:, 0] > 1.3 * g[:, 2])); put('skin', (z > .55) & (z < .74) & (g[:, 0] > 1.2 * g[:, 2]) & (lum > 95) & (sat < .55)); put('red', (g[:, 0] > 2.4 * g[:, 1]) & (g[:, 0] > 90)); put('yellow', (z > .85) & (g[:, 0] > 180) & (g[:, 1] > 150) & (g[:, 2] < 120))
for n, x in sorted(acc.items()):
    x = np.concatenate(x)
    if len(x) < 5: print(n, 'n', len(x)); continue
    l = x @ L; print(f'{n:12s} n {len(x):5d}', *[np.median(x[(l >= np.percentile(l, max(p - 6, 0))) & (l <= np.percentile(l, min(p + 6, 100)))], 0).round().astype(int).tolist() for p in (10, 50, 90)], 'luma median', round(float(np.median(l)) / 255, 3))
