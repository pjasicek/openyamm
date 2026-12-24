"""Native tones per material from the standing sprites, tier A (views 0-4, native_variants for the others): places given as height and hue; p10, median, p90. The paint's targets. Run with gltf_venv."""
from pathlib import Path
import numpy as np
from PIL import Image
P = Path(__file__).resolve().parents[1]; N = P.parent / 'mm6_thf/native'; L = np.array([.2126, .7152, .0722]); acc = {}
for v in range(5):
    a = np.asarray(Image.open(N / f'thfstaa{v}.png').convert('RGBA')).astype(float); m = a[..., 3] > 128; rr, cc = np.nonzero(m); z = 1 - (rr - rr.min()) / (rr.max() - rr.min()); xm = (cc.min() + cc.max()) / 2; x = (cc - xm) / (rr.max() - rr.min()); g = a[m][:, :3]; r_, g_, b_ = g.T; lum = g @ L; put = lambda n, k: acc.setdefault(n, []).append(g[k]); green = (g_ > 1.12 * r_) & (g_ > 1.1 * b_)
    if v in (0, 1): put('skin face', (z > .86) & (z < .955) & (r_ > 1.12 * g_) & (lum > 70)); put('skin hand', (z > .43) & (z < .52) & (r_ > 1.12 * g_) & (np.abs(x) > .13) & (lum > 60)); put('jerkin', (z > .455) & (z < .66) & (np.abs(x) < .09) & (r_ > 1.2 * g_) & (lum < 110)); put('green shirt', (z > .41) & (z < .62) & (g_ > 1.18 * r_) & (b_ > .95 * r_) & (lum > 45)); put('trousers', (z > .17) & (z < .40) & (np.abs(x) < .15) & ~green & (b_ > .9 * r_)); put('belt', (z > .5) & (z < .63) & (r_ > 1.15 * g_) & (g_ > 2.2 * b_)); put('pouch', (z > .50) & (z < .585) & (x < -.02) & (x > -.10) & (r_ > 1.25 * g_) & (lum > 80))
    put('cloak lit', (z > .16) & green & (g_ > 1.25 * b_) & (lum > 30)); put('cloak all', (z > .16) & (v >= 2)); put('boots', (z < .13) & (r_ > 1.3 * g_))
for n, x in acc.items():
    x = np.concatenate(x); l = x @ L; q = lambda p: np.median(x[(l >= np.percentile(l, max(p - 6, 0))) & (l <= np.percentile(l, min(p + 6, 100)))], 0).round().astype(int).tolist(); print(f'{n:12s} n {len(x):5d}', q(10), q(50), q(90), 'luma median', round(float(np.median(l)) / 255, 3))
