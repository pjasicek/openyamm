"""native_colours.py: median colours of the native standing and walking frames per material and tier. The bitmaps' indices are classed once on tier A's palette, then read with the palettes of B and C. Prints sRGB."""
import sys, glob, numpy as np
from PIL import Image
from pathlib import Path
R = Path('/home/pjasicek/github/OpenYAMM'); f = [x for k in ('aa', 'wa', 'wc', 'we') for v in '01234' for x in glob.glob(str(R / f'assets_legacy/*/assets_dev/engine/sprites/m410{k}{v}.bmp'))[:1]]; pal = {}
for t, n in zip('ABC', (84, 85, 86)): q = [x for x in glob.glob(str(R / 'assets_dev/worlds/mm7/textures/*.act')) if Path(x).stem.lower() in (f'pal{n:03d}', f'pal{n}')]; pal[t] = np.frombuffer(open(q[0], 'rb').read()[:768], 'u1').reshape(256, 3).astype(float)
S = {}
for x in f:
    a = np.array(Image.open(x)); y, c = np.nonzero(a); top, h = y.min(), y.max() - y.min(); rel = (np.arange(a.shape[0]) - top)[:, None] / h * np.ones_like(a); rgb = pal['A'][a]; mx, mn = rgb.max(2), rgb.min(2); sat = (mx - mn) / np.maximum(mx, 1); r, g, b = rgb.transpose(2, 0, 1); m = a > 0
    cls = dict(hat=(rel < .10) & (b > g), vest=(rel > .17) & (rel < .47) & (b > r) & (r > g) & (sat > .3), trousers=(rel > .47) & (rel < .78) & (g > r) & (g > b) & (sat > .3), skin=(rel > .2) & (rel < .56) & (r > g) & (g >= b * .98) & (sat < .35) & (mx > 60), mask=(rel < .18) & (r > 3 * g) & (r > 25), boot=(rel > .8) & (rel < .97) & (r > b * 1.3) & (sat > .3) & (sat < .85))
    for k, z in cls.items(): S.setdefault(k, []).append(a[m & z])
for k, z in S.items():
    i = np.concatenate(z)
    for t in 'ABC': c = pal[t][i]; l = c @ [.2126, .7152, .0722]; q = lambda p: np.median(c[np.abs(l - np.percentile(l, p)) <= max(2, l.std() * .15)], 0).round().astype(int).tolist(); print(f'{k:9s} {t} n {len(i):6d} dark {q(15)} median {q(50)} lit {q(85)}')
