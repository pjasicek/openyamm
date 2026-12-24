"""Native tones per material from the standing sprites (views 0-4, palettes 52/228/229): dark, middle, light tenth. The targets of tune.json."""
from pathlib import Path
import numpy as np
from PIL import Image
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; L = np.array([.2126, .7152, .0722]); A = {t: np.frombuffer((R / f'assets_dev/worlds/mm7/textures/pal{p}.act').read_bytes()[:768], 'u1').reshape(256, 3).astype(float) for t, p in zip('abc', ('052', '228', '229'))}; acc = {}
for f in sorted((P.parent / 'mm7_m226/native').glob('m226sa[0-4].png')):
    im = np.asarray(Image.open(f).convert('RGBA'), int); m = im[..., 3] > 0; rr, cc = np.nonzero(m); z = 1 - (rr - rr.min()) / np.ptp(rr); c = im[m][:, :3]; d = np.abs(c[:, None] - A['a'][None]).sum(2); i = d.argmin(1); c = A['a'][i]; r, g, b = c.T; lum = c @ L; assert d.min(1).max() < 12, d.min(1).max()
    put = lambda n, k, t='a': acc.setdefault(n, []).append(A[t][i[k]]); gr = (g > 1.35 * r) & (g > 1.35 * b)
    for t in 'abc': put('green ' + t, gr, t)
    warm = (r > 1.15 * g) & (g > b); put('skin face', (z > .88) & (r > 110) & warm); put('skin hands', (z > .44) & (z < .60) & (r > 110) & warm & (r < 2.4 * b)); put('hair', (z > .90) & (lum < 60)); put('trousers', (z > .24) & (z < .52) & warm & (r < 150)); put('yoke', (z > .78) & (z < .87) & warm & (r < 120)); put('boots', z < .20); put('steel', (z > .3) & (z < .87) & (np.abs(r - b) < 45) & (b >= g) & (lum > 50)); put('gold', (z > .3) & (z < .5) & (r > 130) & (b < .62 * r))
for n, x in acc.items(): x = np.concatenate(x); l = x @ L; print(f'{n:11s} n {len(x):5d}', *[np.median(x[(l >= np.percentile(l, max(p - 6, 0))) & (l <= np.percentile(l, min(p + 6, 100)))], 0).round().astype(int).tolist() for p in (10, 50, 90)], 'luma median', round(float(np.median(l)) / 255, 3))
